"""The Forty made ready for the game: each of the ten with what they wear, as shapes, and a page that says where every corner of their clothes is in every
picture of what they do.

FOLK_WORK=<folder> blender -b -P folk_pack.py -- a b ...     then, from game/: godot --headless --path . -s tools/folk_make.gd

A page: the corners go along it, 4096 to a line, and the pictures down it. Red, green and blue are where; alpha is which way it faces, in two bytes.
What does not bend (heads, hands, shoes) is held by a few bones, whose places are on a small page of their own.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk_cloth as K  # noqa: E402
import folk_cut as F  # noqa: E402
import folk_hair as H  # noqa: E402
import folk_pose as Q  # noqa: E402
import folk_small as S  # noqa: E402

V = Q.V
WORK, OUT = F.WORK, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models", "folk")
ALONG = 4096
# Of each thing they do so many pictures are kept: a little over three a second, and more where somebody moves faster.
KEYS = {"stand": 24, "walk": 20, "sit": 18, "rise": 24}
ONCE = {"rise": 24, "offers": 14}  # these do not come round
BONES = ["spine_03", "neck_01", "head", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r", "foot_l", "foot_r", "ball_l", "ball_r", "cup", "turns"]
# How much of a turn of the shoulders, and of the head, each part of somebody goes with.
TURNS = {"spine_01": (0.33, 0), "spine_02": (0.66, 0), "neck_01": (1, 0.5), "head": (1, 1), "pelvis": (0, 0), "Root": (0, 0)}
KINDS = ["top", "low", "wool"]
# Two heads each, and what is on their feet: hair, cap, the jumper's neck in metres, shoes.
LOOKS = {
    "a": [("short", 0, 0.024, "boots"), ("short", 1, 0.024, "socks")], "b": [("low", 0, 0.062, "slippers"), ("low", 1, 0.062, "boots")], "c": [("thick", 0, 0.024, "socks"), ("thick", 1, 0.024, "boots")],
    "d": [("jaw", 0, 0.024, "slippers"), ("low", 0, 0.024, "socks")], "e": [("thin", 0, 0.024, "slippers"), ("thin", 1, 0.024, "boots")], "f": [("nap", 0, 0.062, "boots"), ("nap", 1, 0.062, "slippers")],
    "g": [("back", 0, 0.024, "socks"), ("back", 1, 0.024, "boots")], "h": [("high", 0, 0.024, "boots"), ("jaw", 0, 0.024, "slippers")], "i": [("short", 0, 0.024, "boots"), ("thick", 0, 0.024, "socks")],
    "j": [("plait", 1, 0.024, "socks"), ("plait", 0, 0.024, "slippers")],
}


# --- what they do -----------------------------------------------------------------------------------------

def kept(x, part, away, name):
    """The pictures that are kept of one thing, made to come round, or to begin and end where the next thing does."""
    n = KEYS[name]
    if name in ONCE:
        f, m = part[name][0]
        t = f + np.arange(n) / (n - 1) * (m - 1)
    else:
        f, m = part[name][-1]
        t = f + np.arange(n) / n * m
    i = np.floor(t).astype(int)
    q = (t - i).reshape(-1, *[1] * (x.ndim - 1))
    out = x[i] * (1 - q) + x[np.minimum(i + 1, len(x) - 1)] * q
    if name in ("sit", "rise"):
        out = out - away
    if name not in ONCE:
        u = (np.arange(n) / n).reshape(-1, *[1] * (x.ndim - 1))
        out = out - (x[f + m] - x[f]) * u
    return out


def clips(x, part, away):
    got = {n: kept(x, part, away, n) for n in KEYS}
    u = (np.arange(KEYS["rise"]) / (KEYS["rise"] - 1)).reshape(-1, *[1] * (x.ndim - 1))
    e = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    r = got["rise"]
    got["rise"] = r + (got["sit"][0] - r[0]) * (1 - e(u / 0.4)) + (got["stand"][0] - away - r[-1]) * e((u - 0.6) / 0.4)
    return np.concatenate([got[n] for n in KEYS])


def calm(x, faces, times):
    """What shook in the working out is let settle: over three pictures, and with its neighbours."""
    y = x.astype(np.float32)
    y[1:-1] = x[1:-1] * 0.5 + (x[:-2] + x[2:]) * 0.25
    e = np.array(sorted({(min(a, b), max(a, b)) for p in faces for a, b in zip(p, list(p[1:]) + [p[0]])}))
    many = np.maximum(np.bincount(e.ravel(), minlength=x.shape[1]), 1)[None, :, None]
    for _ in range(times):
        s = np.zeros_like(y)
        for k in range(len(y)):
            for c in range(3):
                s[k, :, c] = np.bincount(e[:, 0], y[k, e[:, 1], c], x.shape[1]) + np.bincount(e[:, 1], y[k, e[:, 0], c], x.shape[1])
        y += (s / many - y) * 0.5
    return y


# --- pages -----------------------------------------------------------------------------------------------

def eight(n):
    """Which way something faces, in two numbers from nought to one."""
    p = n[..., :2] / np.maximum(np.abs(n).sum(-1, keepdims=True), 1e-9)
    s = np.where(p >= 0, 1.0, -1.0)
    p = np.where(n[..., 2:3] < 0, (1 - np.abs(p[..., ::-1])) * s, p)
    return p * 0.5 + 0.5


def game(v):
    """Out of Blender's axes, facing -y, into the game's, facing -z."""
    return np.stack([-v[..., 0], v[..., 2], v[..., 1]], -1)


def unwrap(co, faces, seams, grain):
    """Every face laid flat, in metres, with the grain going up. `grain`: for each corner, how far along the grain it is."""
    me = bpy.data.meshes.new("u")
    me.from_pydata(co.tolist(), [], [list(map(int, f)) for f in faces])
    ob = bpy.data.objects.new("u", me)
    bpy.context.scene.collection.objects.link(ob)
    for e in me.edges:
        a, b = e.vertices
        e.use_seam = (min(a, b), max(a, b)) in seams
    me.uv_layers.new()
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    first = np.cumsum([0] + [len(f) for f in faces])
    # Which faces hang together.
    up = list(range(len(faces)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    by = {}
    for i, f in enumerate(faces):
        for a, b in zip(f, list(f[1:]) + [f[0]]):
            k = (min(a, b), max(a, b))
            if k not in seams:
                by.setdefault(k, []).append(i)
    for v in by.values():
        for i in v[1:]:
            up[root(i)] = root(v[0])
    isle = np.array([root(i) for i in range(len(faces))])
    corner = np.concatenate([np.asarray(f) for f in faces])
    of = np.repeat(isle, [len(f) for f in faces])
    t3 = np.array([(f[0], f[1], f[2]) for f in faces])
    a3 = np.linalg.norm(np.cross(co[t3[:, 1]] - co[t3[:, 0]], co[t3[:, 2]] - co[t3[:, 0]]), axis=1)
    p, q, r = uv[first[:-1]], uv[first[:-1] + 1], uv[first[:-1] + 2]
    a2 = np.abs((q - p)[:, 0] * (r - p)[:, 1] - (q - p)[:, 1] * (r - p)[:, 0])
    out = np.zeros_like(uv)
    for x in np.unique(isle):
        on = of == x
        s = math.sqrt(a3[isle == x].sum() / max(a2[isle == x].sum(), 1e-12))
        z = uv[on] * s
        A = np.concatenate([z, np.ones((len(z), 1))], 1)
        g = np.linalg.lstsq(A, grain[corner[on]], rcond=None)[0][:2]
        g /= max(np.linalg.norm(g), 1e-9)
        z = np.stack([z @ V(g[1], -g[0]), z @ g], 1)
        out[on] = z - z.min(0) + (x % 7 * 0.31, 0)
    bpy.data.objects.remove(ob)
    return out, isle, first


def cluster(co, tri, key, size):
    """Fewer faces: all the corners in one small box become the one nearest its middle. `key`: what may not be joined to what."""
    q = np.floor(co / size).astype(int)
    c = {}
    idx = np.empty(len(co), int)
    for i, k in enumerate(zip(key.tolist(), *q.T.tolist())):
        idx[i] = c.setdefault(k, len(c))
    n = len(c)
    mid = np.stack([np.bincount(idx, co[:, j], n) for j in range(3)], 1) / np.bincount(idx, minlength=n)[:, None]
    d = ((co - mid[idx]) ** 2).sum(1)
    order = np.lexsort((d, idx))
    first = np.unique(idx[order], return_index=True)[1]
    pick = order[first]
    t = pick[idx[tri]]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    s = np.sort(t, 1)
    return t[np.unique(s, axis=0, return_index=True)[1]]


RAYS = None


def shut_in(tree, co, n, far=0.40, many=40):
    """How open each corner is to the room, nought to one."""
    global RAYS
    if RAYS is None:
        i = np.arange(many) + 0.5
        r, a = np.sqrt(i / many), i * math.pi * (1 + 5 ** 0.5)
        RAYS = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)
    e = np.where(np.abs(n[:, 2:3]) < 0.9, V(0, 0, 1), V(1, 0, 0))
    x = S.unit(np.cross(e, n))
    y = np.cross(n, x)
    out = np.ones(len(co))
    cast = tree.ray_cast
    for i in range(len(co)):
        o = Vector(co[i] + n[i] * 0.005)
        d = RAYS[:, 0:1] * x[i] + RAYS[:, 1:2] * y[i] + RAYS[:, 2:3] * n[i]
        s = 0.0
        for v in d.tolist():
            h = cast(o, Vector(v), far)[3]
            if h is not None:
                s += 1.0 - (h / far) ** 1.5
        out[i] = 1 - s / many
    return out


# --- clothes ---------------------------------------------------------------------------------------------

def filled(x, g, b, rig, part, away):
    """There is an arm in a sleeve, and wool does not go through it: what the working out let fall flat is put back round it."""
    z = np.load(f"{WORK}/cloth/{b.k}_going.npz")
    arm = g.w @ np.array([1.0 if any(a in n for a in ("lowerarm", "hand", "upperarm")) else 0.0 for n in b.names])
    arm = np.clip((arm - 0.35) / 0.4, 0, 1)
    on = clips(np.array([rig.skin(g.co, g.w, q) for q in zip(z["P"], z["G"])], np.float32), part, away)
    # And its welt stays down over the trousers, where it would have crept up when they sat.
    body = arm < 0.01
    hem = np.where(body, np.clip(1 - (g.co[:, 2] - g.co[body, 2].min()) / 0.17, 0, 1), 0)[None, :, None] * 0.85
    x = x * (1 - hem) + (on + np.array([F.normals(o.astype(float), F.tris(g.cut.faces)) for o in on], np.float32) * 0.010) * hem
    out = x.copy()
    for i in range(len(x)):
        n = F.normals(on[i].astype(float), F.tris(g.cut.faces))
        d = ((x[i] - on[i]) * n).sum(1)
        push = np.clip(0.001 - d, 0, 0.09) * arm
        push = np.maximum(push, F.smoothed(np.repeat(push[:, None], 3, 1), g.cut.faces, 2)[:, 0])
        out[i] = x[i] + n * push[:, None]
    return calm(out, g.cut.faces, 1)


class Clothes:
    def __init__(self, k, canon, b, rig, part, away):
        self.k, self.b = k, b
        self.pages, self.faces, self.w, self.first, at = [], [], [], [], 0
        self.wear = {"top": K.Wear("top", canon, b)}
        self.kinds = []
        for kind in KINDS:
            path = f"{WORK}/cloth/{k}_{kind}.npz"
            if not os.path.exists(path):
                print(k, "has no", kind)
                continue
            z = np.load(path)
            if kind == "wool":
                m, r = map(int, z["size"][:2])
                self.sheet = (m, r, *z["size"][2:])
                faces, x = K.sheet(m, r), z["at"]
                x = np.concatenate([np.repeat(x[:1], int(z["first"]), 0), x])
                times = 1
            else:
                g = K.Wear(kind, canon, b)
                self.wear[kind] = g
                faces, x, times = g.cut.faces, z["at"], 2
            x = clips(calm(x, faces, times), part, away)
            if kind == "top":
                x = filled(x, g, b, rig, part, away)
            self.kinds.append(kind)
            self.pages.append(x)
            self.faces.append(faces)
            self.first.append(at)
            at += x.shape[1]
        self.n = at

    def normals(self):
        return [np.array([F.normals(p.astype(float), F.tris(f)) for p in x], np.float32) for x, f in zip(self.pages, self.faces)]


def elbows(b, kind):
    """Where clothes wear through first: [(place on the body, how wide a mend, how it is turned)]."""
    s = b.tall / 1.83
    j = lambda n: b.head[b.at[n]]
    if kind == "top":
        c = j("spine_02")
        return [(j("lowerarm_l") + V(0, 0.07, -0.01) * s, 0.105, 0.2), (j("lowerarm_r") + V(0, 0.07, -0.01) * s, 0.115, -0.3), (c + V(0.10, -0.16, -0.06) * s, 0.075, 0.5), (c + V(-0.07, 0.16, 0.16) * s, 0.085, -0.15)]
    return [(j("calf_l") + V(0, -0.09, 0.02) * s, 0.13, 0.1), (j("calf_r") + V(0, -0.09, 0.03) * s, 0.12, -0.15), (j("thigh_r") + V(-0.06, -0.10, -0.24) * s, 0.10, 0.4)]


def cloth_shape(c, normals):
    """All the cloth of one of them, as one shape. Each corner says which on the page it is."""
    b, s = c.b, c.b.tall / 1.83
    col, uv, inner, edge, tag, mend, turn, tris, half, isles = [], [], [], [], [], [], [], [], [], []
    at = 0

    def put(cols, u, inn, ed, tg, me, tu, tr, hf, isle):
        nonlocal at
        col.append(cols), uv.append(u), inner.append(inn), edge.append(ed), tag.append(tg), mend.append(me), turn.append(tu), isles.append(isle)
        tris.append(np.asarray(tr) + at), half.append(np.asarray(hf) + at)
        at += len(cols)
    tw = np.array([TURNS.get(n, (0, 0) if n.startswith(("thigh", "calf", "foot", "ball")) else (1, 0)) for n in b.names], float)
    near_co, near_t = [], []
    for page, kind, first, faces in zip(c.pages, c.kinds, c.first, c.faces):
        x0, g = page[0], KINDS.index(kind)
        if kind == "wool":
            m, r, wide, high = c.sheet
            th = 0.0095 if wide < 1 else 0.006 if high < 1 else 0.0035  # folded, it is as thick as its folds
            u, v = np.meshgrid(np.linspace(0, wide, m), np.linspace(0, high, r))
            u, v = u.ravel(), v.ravel()
            nc, nt = np.concatenate(near_co), np.concatenate(near_t)
            t = np.empty((len(u), 2))
            for i in range(len(u)):
                d = ((nc - x0[i]) ** 2).sum(1)
                w = np.exp(-(d - d.min()) / 0.004)
                t[i] = (w[:, None] * nt).sum(0) / w.sum()
            # What hangs below the hips stays with the legs.
            for _ in range(8):
                q = t.reshape(r, m, 2)
                p = np.pad(q, ((1, 1), (1, 1), (0, 0)), "edge")
                t = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4).reshape(-1, 2)
            t[:, 1] = 0
            tr = F.tris(faces)
            hf = F.tris([(j * m + i, j * m + min(i + 2, m - 1), min(j + 2, r - 1) * m + min(i + 2, m - 1), min(j + 2, r - 1) * m + i) for j in range(0, r - 1, 2) for i in range(0, m - 1, 2)])
            ed = np.minimum(np.minimum(u, wide - u), np.minimum(v, high - v))
            none = np.full((len(u), 2), 9.0)
            # Four mends, and the bed's name on a tape at one corner.
            spots = [(0.30, 0.55, 0.11, 0.2), (0.77, 0.30, 0.14, -0.2), (0.55, 0.80, 0.09, 0.6), (0.17, 0.25, 0.10, 0.0)]
            idx, me = np.zeros(len(u), int), none.copy()
            for q, (a, bb, size, rot) in enumerate(spots):
                du, dv = u - a * wide, v - bb * high
                on = np.hypot(du, dv) < size * 1.25
                me[on] = np.stack([(du * math.cos(rot) + dv * math.sin(rot)) / size, (dv * math.cos(rot) - du * math.sin(rot)) / size], 1)[on]
                idx[on] = q + 1
            on = (np.abs(u - 0.90 * wide) < 0.09) & (np.abs(v - 0.945 * high) < 0.06)
            me[on] = np.stack([(u - 0.90 * wide) / 0.10, (v - 0.945 * high) / 0.10], 1)[on]
            idx[on] = 5
            # Told apart by faces, so that a mend is not smeared into the next one.
            for side in (1, -1):
                keys, look, cc, uu, mm, ii = {}, [], [], [], [], []
                # Told from the nearer end, for the stripes there: what is turned in at the edges is not seen, nor where the weave meets behind.
                for f in faces:
                    k = max(idx[list(f)])
                    far = wide >= 1 and u[list(f)].mean() > wide / 2
                    for v_ in f:
                        kk = (v_, k, far)
                        if kk not in keys:
                            keys[kk] = len(cc)
                            cc.append(v_), uu.append(K.WIDE - 0.10 - wide + u[v_] if far else u[v_] + 0.10), mm.append(me[v_] if idx[v_] == k else (9.0, 9.0)), ii.append(k)
                    look.append([keys[(v_, k, far)] for v_ in f])
                cc = np.array(cc)
                base = {}
                for i, v_ in enumerate(cc.tolist()):
                    base.setdefault(v_, i)
                h2 = np.vectorize(base.get)(hf)
                t2 = F.tris(look)
                if side < 0:
                    t2, h2 = t2[:, ::-1], h2[:, ::-1]
                put(cc + first, np.stack([high - v[cc], u[cc]], 1) if wide < 1 else np.stack([np.array(uu), v[cc]], 1), np.full(len(cc), -th * side), ed[cc], np.full(len(cc), 2) + 4 * np.array(ii), np.array(mm), t[cc], t2, h2, np.full(len(cc), 1000 + side))
            # Its edge, turned over and sewn.
            rim = list(range(m)) + [j * m + m - 1 for j in range(1, r)] + [(r - 1) * m + i for i in range(m - 2, -1, -1)] + [j * m for j in range(r - 2, 0, -1)]
            rim = np.array(rim + rim[:1])
            q = len(rim)
            along = np.arange(q) * K.CELL
            for s0, s1 in ((-th, th),):
                cc = np.concatenate([rim, rim])
                f = [(i, i + q, i + 1 + q, i + 1) for i in range(q - 1)]
                put(cc + first, np.stack([np.concatenate([along, along]), np.repeat([0.0, 0.007], q)], 1), np.repeat([s0, s1], q), np.zeros(2 * q), np.full(2 * q, 2), np.full((2 * q, 2), 9.0), t[cc], F.tris(f), F.tris(f), np.full(2 * q, 1003))
            continue
        g_ = c.wear[kind]
        cut = g_.cut
        co = g_.co
        arm = cut.on(b.holds("upperarm_l", "upperarm_r"))
        lean = np.zeros(len(co))
        for k in "lr":
            a, e = b.head[b.at[f"upperarm_{k}"]], b.head[b.at[f"hand_{k}"]]
            d = S.unit(a - e)
            lean = np.where(cut.on(b.holds(f"upperarm_{k}")) > 0.5, (co - e) @ d, lean)
        grain = np.where(arm > 0.5, lean, co[:, 2])
        luv, isle, fst = unwrap(co, faces, cut.seams, grain)
        t = g_.w @ tw
        near_co.append(x0), near_t.append(t)
        rims = K.rows_of(cut, 14)
        rims.sort(key=lambda z: -co[z[0], 2].mean())
        ed = np.full(len(co), 0.12)
        for z, d in rims[1:]:
            on = np.nonzero(d < 99)[0]
            ed[on] = np.minimum(ed[on], np.sqrt(((co[on][:, None] - co[z][None]) ** 2).sum(-1).min(1)))
        fi = np.repeat(np.arange(len(faces)), [len(f) for f in faces])
        corner = np.concatenate([np.asarray(f) for f in faces])
        fmend, me = np.zeros(len(faces), int), np.full((len(corner), 2), 9.0)
        for q, (p, size_, rot) in enumerate(elbows(b, kind)):
            v0 = ((co - p) ** 2).sum(1).argmin()
            l0 = np.nonzero(corner == v0)[0][0]
            d = luv - luv[l0]
            on = (isle[fi] == isle[fi[l0]]) & (np.hypot(d[:, 0], d[:, 1]) < size_ * 1.2)
            hit = np.zeros(len(faces), bool)
            hit[fi[on]] = True
            fmend[hit] = q + 1
            all_ = hit[fi]
            me[all_] = np.stack([(d[:, 0] * math.cos(rot) + d[:, 1] * math.sin(rot)) / size_, (d[:, 1] * math.cos(rot) - d[:, 0] * math.sin(rot)) / size_], 1)[all_]
        keys = np.stack([corner, isle[fi], fmend[fi]], 1)
        _, one, back = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        back = back.ravel()
        look = [back[fst[i]:fst[i + 1]] for i in range(len(faces))]
        cc = corner[one]
        # Half as fine: the faces as they were before each was cut in four.
        _, (edges_, coarse, _) = cut.steps[-1]
        hf, i = [], 0
        for p in coarse:
            hf.append([look[i + q][0] for q in range(len(p))])
            i += len(p)
        put(cc + first, luv[one], np.zeros(len(cc)), ed[cc], np.full(len(cc), g) + 4 * fmend[fi][one], me[one], t[cc], F.tris(look), F.tris(hf), isle[fi][one] + 10000 * g)
        # Hems have a thickness.
        for z, _ in rims[0 if kind == "low" else 1:]:
            z = np.array(z + z[:1])
            q = len(z)
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(co[z], axis=0), axis=1))])
            cc = np.concatenate([z, z])
            f = [(i, i + 1, i + 1 + q, i + q) for i in range(q - 1)]
            put(cc + first, np.stack([np.concatenate([l, l]), np.repeat([0, 0.006], q)], 1), np.repeat([0.0, 0.0055], q), np.zeros(2 * q), np.full(2 * q, g), np.full((2 * q, 2), 9.0), t[cc], F.tris(f), F.tris(f), np.full(2 * q, 20000 + g))
    j = np.concatenate
    col, inner = j(col), j(inner)
    pos, nor = np.concatenate([p[0] for p in c.pages]), np.concatenate([n[0] for n in normals])
    return dict(col=col, uv=j(uv), inner=inner, edge=j(edge), tag=j(tag), mend=j(mend), turn=j(turn), tris=j(tris), half=j(half), isle=j(isles), co=pos[col] - nor[col] * inner[:, None], n=nor[col] * np.where(inner > 0.001, -1, 1)[:, None])


# --- what does not bend ----------------------------------------------------------------------------------

def bones_page(b, rig, way, P, G, part, away):
    """For every picture, where each of BONES takes whatever it holds: three lines of a matrix each."""
    f = len(P)
    M = np.zeros((f, len(BONES), 3, 4))
    for j, n in enumerate(BONES):
        if n == "cup":
            for i in range(f):
                a, c = (K.grip(rig, P[i], G[i], k) for k in "lr")
                M[i, j, :, :3] = np.eye(3)
                M[i, j, :, 3] = (a[0] + c[0]) / 2 + V(0, 0, -0.045)
                if i == 0 or "offers" not in part or i < part["offers"][0][0]:
                    by = G[i][b.at["hand_r"]].T @ (M[i, j, :, 3] - c[0])
                else:  # one hand has it to itself
                    M[i, j, :, 3] = c[0] + G[i][b.at["hand_r"]] @ by
        elif n == "turns":
            M[:, j, :, :3] = np.eye(3)
            M[:, j, :, 3] = P[:, b.at["neck_01"]]
        else:
            i = b.at[n]
            M[:, j, :, :3] = G[:, i]
            M[:, j, :, 3] = P[:, i] - np.einsum("fxy,y->fx", G[:, i], b.head[i])
    # Everything they do is told from where they stand, as the clothes are.
    q = M.copy()
    out = clips_m(q, part, away)
    return out


def clips_m(M, part, away):
    x = M.reshape(len(M), -1)
    off = np.zeros_like(M)
    off[..., :, 3] = away
    got = []
    for n in KEYS:
        if n in ONCE:
            f, m = part[n][0]
            t = f + np.arange(KEYS[n]) / (KEYS[n] - 1) * (m - 1)
        else:
            f, m = part[n][-1]
            t = f + np.arange(KEYS[n]) / KEYS[n] * m
        i = np.floor(t).astype(int)
        q = (t - i)[:, None]
        y = (x[i] * (1 - q) + x[np.minimum(i + 1, len(x) - 1)] * q).reshape(-1, *M.shape[1:])
        if n in ("sit", "rise"):
            y = y - off[:1]
        got.append(y)
    return np.concatenate(got)


def hands(b, rig, posed):
    """Shut as they are when they stand, round whatever it is they hold."""
    c = F.bare(b, "hands")
    co, w = c.on(b.co), c.on(b.w)
    P, G = posed
    done = rig.skin(co, w, posed)
    out = []
    for k in "lr":
        i, low = b.at[f"hand_{k}"], b.at[f"lowerarm_{k}"]
        on = (co[:, 0] > 0) == (k == "l")
        wl = w[:, low] + w[:, b.at[f"upperarm_{k}"]]
        rest = np.where((wl < 0.35)[:, None], (done - P[i]) @ G[i] + b.head[i], co)
        t = np.clip((wl - 0.05) / 0.3, 0, 1)[:, None]
        rest = ((done - P[i]) @ G[i] + b.head[i]) * (1 - t) + co * t
        c2, f, used = S._only(rest, c.faces, [on[p].all() for p in c.faces])
        nail = np.zeros(len(b.co))
        nail[b.group["fingernails"]] = 1
        p = S.piece(c2, f, c2[:, [0, 2]], c.on(nail)[used] * 0.35, {f"lowerarm_{k}": wl[used], f"hand_{k}": 1 - wl[used]}, "skin")
        out.append(p)
    return out


def head(b, skull, under, scalp):
    c = F.bare(b, "head")
    co, w = c.on(b.co), c.on(b.w)
    if under is not None:
        # What is under a cap is pressed flat by it, ears and all.
        d = np.clip((under(co) - 0.002) / 0.012, 0, 1)
        near = ((co[:, None] - skull.co[None]) ** 2).sum(-1).argmin(1)
        r = np.linalg.norm(co - skull.mid, axis=1)
        p = skull.co[skull.ear < 0.02] - skull.mid
        pr = np.linalg.norm(p, axis=1)
        dirs = S.unit(co - skull.mid)
        wt = np.exp(((dirs @ (p / pr[:, None]).T) - 1) / 0.004)
        want = (wt * pr).sum(1) / wt.sum(1) + 0.001
        co = np.where((r > want)[:, None], skull.mid + dirs * (r + (want - r) * d)[:, None], co)
    # What is under the jumper keeps well under it.
    low = np.clip((b.head[b.at["neck_01"], 2] - 0.005 - co[:, 2]) / 0.05, 0, 1)
    co = co - F.normals(co, c.faces) * (0.024 * low)[:, None]
    lip = np.zeros(len(b.co))
    lip[b.group["lips"]] = 1.0
    ear = np.zeros(len(b.co))
    ear[b.group["ears"]] = 0.45
    s = np.zeros(len(b.co))
    s[b.group["scalp"]] = 1.0
    lip = F.spread(c.on(np.maximum(lip, ear)), c.faces, 1)
    hair = F.spread(c.on(s), c.faces, 2) * scalp(((co - skull.mid) / skull.k))
    # Under the hairs of an eyebrow the skin is darker too.
    for g in ("helper-l-eye", "helper-r-eye"):
        eye = b.co[b.group[g]].mean(0)
        x = (co[:, 0] - eye[0]) * np.sign(eye[0]) / skull.k
        up = (co[:, 2] - eye[2]) / skull.k - (0.0195 + 0.0055 * np.sin(np.clip((x + 0.017) / 0.043 * 1.35, 0, 1) * math.pi * 0.62))
        on = np.clip(1.4 - np.abs(up) / 0.0045, 0, 1) * np.clip((x + 0.022) / 0.006, 0, 1) * np.clip((0.031 - x) / 0.010, 0, 1) * (co[:, 1] < eye[1] + 0.012)
        hair = np.maximum(hair, 0.62 * on)
    neck = w[:, b.at["neck_01"]]
    hd = w[:, b.at["head"]]
    p = S.piece(co, c.faces, np.stack([np.arctan2(co[:, 0], co[:, 1] - skull.mid[1]) * 0.08, co[:, 2]], 1), lip, {"spine_03": np.maximum(0, 1 - neck - hd), "neck_01": neck, "head": hd}, "skin")
    p["hair"] = hair
    out = [p]
    for g in ("helper-l-eye", "helper-r-eye"):
        on = np.zeros(len(b.co), bool)
        on[b.group[g]] = True
        co2, f, used = S._only(b.co, b.faces.tolist(), on[b.faces].all(1))
        front = co2[:, 1].min()
        dark = np.clip(1 - np.hypot(co2[:, 0] - co2[:, 0].mean(), co2[:, 2] - co2[:, 2].mean()) / 0.0075, 0, 1) * (co2[:, 1] < co2[:, 1].mean())
        out.append(S.piece(co2, f, co2[:, [0, 2]], dark, {"head": 1.0}, "eye"))
    return out


def solid_shape(pieces):
    """Pieces into one shape."""
    j = lambda n: np.concatenate([p[n] for p in pieces])
    co, uv, shade = j("co"), j("uv"), j("shade")
    hair = np.concatenate([p.get("hair", np.zeros(len(p["co"]))) for p in pieces])
    n = np.concatenate([p["n"] if "n" in p else F.normals(p["co"], F.tris(p["faces"])) for p in pieces])
    stuff = np.concatenate([np.full(len(p["co"]), S.STUFF.index(p["stuff"]) if p["stuff"] in S.STUFF else 0) for p in pieces])
    held = np.zeros((len(co), len(BONES)))
    at, tr, part = 0, [], []
    for q, p in enumerate(pieces):
        m = len(p["co"])
        for b, w in p["bones"].items():
            held[at:at + m, BONES.index(b)] += w
        tr.append(F.tris(p["faces"]) + at)
        part.append(np.full(m, q))
        at += m
    order = np.argsort(-held, 1)[:, :2]
    a, b = np.take_along_axis(held, order, 1).T
    turn = np.array([{"neck_01": (1, 0.5), "head": (1, 1)}.get(x, (0, 0) if x.startswith(("foot", "ball")) else (1, 0)) for x in BONES], float)
    w = held / np.maximum(held.sum(1, keepdims=True), 1e-9)
    return dict(co=co, n=n, uv=uv, shade=shade, hair=hair, stuff=stuff, bones=np.stack([order[:, 0], order[:, 1], b / np.maximum(a + b, 1e-9)], 1), turn=w @ turn, tris=np.concatenate(tr), part=np.concatenate(part))


def posed(shape, M):
    """Where a stiff shape is in one picture."""
    b = shape["bones"]
    out, nn = 0, 0
    for j, w in ((b[:, 0].astype(int), 1 - b[:, 2]), (b[:, 1].astype(int), b[:, 2])):
        out = out + w[:, None] * (np.einsum("nxy,ny->nx", M[j][:, :, :3], shape["co"]) + M[j][:, :, 3])
        nn = nn + w[:, None] * np.einsum("nxy,ny->nx", M[j][:, :, :3], shape["n"])
    return out, S.unit(nn)


# --- writing it ------------------------------------------------------------------------------------------

class Book:
    """Rows of numbers one after another, and a list of where each is."""

    def __init__(self):
        self.at, self.list, self.all = 0, {}, []

    def put(self, name, a, kind):
        a = np.ascontiguousarray(a, kind)
        self.list[name] = [self.at, a.nbytes]
        self.all.append(a.tobytes())
        self.at += a.nbytes

    def write(self, path, more):
        head_ = json.dumps(dict(more, rows=self.list)).encode()
        with open(path, "wb") as f:
            f.write(np.array([len(head_)], "<u4").tobytes() + head_)
            for a in self.all:
                f.write(a)


def lods(book, name, levels):
    """[(how far out it is, in metres, faces)], finest first. The game winds them the other way round, and its x is turned about."""
    for i, (err, t) in enumerate(levels):
        book.put(f"{name}_i{i}", np.asarray(t)[:, ::-1], "<u4")
    return [e for e, _ in levels]


def pack(k):
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way = Q.Rig(b), Q.WAYS[k]
    z = np.load(f"{WORK}/cloth/{k}_going.npz")
    P, G, part = z["P"], z["G"], eval(str(z["part"]))
    away = V(0, way.ahead * rig.s, 0)
    if "offers" in part:
        KEYS["offers"] = ONCE["offers"]
    c = Clothes(k, canon, b, rig, part, away)
    nn = c.normals()
    M = bones_page(b, rig, way, P, G, part, away)
    first = part["stand"][0][0]
    book, more = Book(), dict(tall=b.tall, ahead=float(way.ahead * rig.s), stride=float(2 * way.step * rig.s), keys=KEYS, wool=k in K.WOOLS, kind=K.WOOLS.get(k, {}).get("kind", "none"))
    x = game(np.concatenate(c.pages, 1).astype(np.float32))
    n = game(np.concatenate(nn, 1))
    lo, hi = x.min((0, 1)) - 0.001, x.max((0, 1)) + 0.001
    lines = math.ceil(c.n / ALONG)
    page = np.zeros((len(x), lines * ALONG, 4), np.uint16)
    page[:, :c.n, :3] = ((x - lo) / (hi - lo) * 65535 + 0.5).astype(np.uint16)
    e = (eight(n) * 255 + 0.5).astype(np.uint16)
    page[:, :c.n, 3] = e[..., 0] * 256 + e[..., 1]
    book.put("page", page, "<u2")
    more.update(lines=lines, pictures=len(x), low=lo.tolist(), high=hi.tolist())
    # Out of Blender's axes: C M C^-1.
    C = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    MG = np.einsum("xy,fjyz,zw->fjxw", C, M[..., :3], C.T)
    T = np.einsum("xy,fjy->fjx", C, M[..., 3])
    book.put("bones", np.concatenate([MG, T[..., None]], -1), "<f4")
    more["bones"] = len(BONES)

    shape = cloth_shape(c, nn)
    skull = H.Skull(b, canon)
    stand = Q.V(0, 0, 0)
    posed0 = (P[first], G[first])
    common = hands(b, rig, rig.pose(way.stands(0))) + S.cuffs(b)
    if way.arms == "cup":
        for co, f, uv, sh, st in S.cup():
            common.append(S.piece(co, f, uv, sh, {"cup": 1.0}, st))
    # How open it all is to the room, stood and sat.
    sat = KEYS["stand"] + KEYS["walk"] + 2
    looks = []
    for style, capped, neck, shoes in LOOKS[k]:
        cp = H.cap(skull) if capped else None
        scalp = {"thin": lambda h: np.where(h[:, 2] > 0.045, 0.25, 0.7), "back": lambda h: np.clip((h[:, 1] + 0.055 + 0.35 * np.abs(h[:, 0])) / 0.05, 0, 1), "nap": lambda h: 1.0 + 0 * h[:, 0]}.get(style, lambda h: 1.0 + 0 * h[:, 0])
        ps = list(common) + head(b, skull, cp and cp["under"], scalp) + [S.collar(b, c.wear["top"], neck)]
        ps += getattr(S, shoes)(b) + (S.socks(b) if shoes == "slippers" else S.socks(b, 0.23) if shoes == "boots" else [])
        if cp:
            q = S.piece(cp["co"], cp["faces"], cp["uv"], cp["shade"][:, 0], {"head": 1.0}, "cap")
            q["n"], q["hair"] = cp["n"], cp["shade"][:, 1]
            ps.append(q)
        under = cp["under"] if cp else None
        g = H.nap(skull, canon) if style == "nap" else H.grow(skull, style, 3 + len(looks), under)
        br = H.brows(skull, 1 + len(looks))
        looks.append((solid_shape(ps), g, br, style))
    for q, f in enumerate((0, sat)):
        tr, co_, at = [], [], 0
        for x_, f_ in zip(c.pages, c.faces):
            t = F.tris(f_)
            tr.append(t + at), co_.append(x_[f].astype(float))
            at += x_.shape[1]
        pc, pn = posed(looks[0][0], M[f])
        tr.append(looks[0][0]["tris"] + at), co_.append(pc)
        tree = BVHTree.FromPolygons(np.concatenate(co_).tolist(), np.concatenate(tr).tolist())
        cc, cn = np.concatenate([x_[f] for x_ in c.pages]).astype(float), np.concatenate([n_[f] for n_ in nn]).astype(float)
        front = shut_in(tree, cc, cn)
        wool = c.first[c.kinds.index("wool")] if "wool" in c.kinds else c.n
        back = np.ones(c.n)
        back[wool:] = shut_in(tree, cc[wool:], -cn[wool:])
        shape[f"ao{q}"] = np.where(shape["inner"] > 0.001, np.where(shape["col"] >= wool, back[shape["col"]], 0.4), front[shape["col"]])
        for i, (sh, g, br, style) in enumerate(looks):
            pc, pn = posed(sh, M[f])
            sh[f"ao{q}"] = shut_in(tree, pc, pn)
    print(f"{k}: clothes {len(shape['col'])} corners, {len(shape['tris'])} faces, half {len(shape['half'])}; open {shape['ao0'].mean():.2f} {shape['ao1'].mean():.2f}", flush=True)

    def put(name, sh, lv, extra):
        book.put(name + "_co", game(sh["co"]), "<f4")
        book.put(name + "_n", game(sh["n"]), "<f4")
        book.put(name + "_uv", sh["uv"], "<f4")
        for m, (a, kind) in extra.items():
            book.put(f"{name}_{m}", a, kind)
        return lods(book, name, lv)
    byte = lambda *a: (np.clip(np.stack(a, 1), 0, 1) * 255 + 0.5).astype(np.uint8)
    key = shape["isle"] * 100 + shape["tag"]
    more["cloth"] = put("cloth", shape, [(0, shape["tris"]), (0.0025, shape["half"]), (0.012, cluster(shape["co"], shape["half"], shape["isle"], 0.055)), (0.032, cluster(shape["co"], shape["half"], shape["tag"] % 4 * 3 + np.sign(shape["inner"]), 0.12))], dict(
        uv2=(np.stack([shape["col"], shape["inner"]], 1), "<f4"), colour=(np.concatenate([byte(shape["ao0"], shape["ao1"], shape["edge"] / 0.12), shape["tag"][:, None].astype(np.uint8)], 1), "u1"), own=(np.concatenate([shape["mend"], shape["turn"]], 1), "<f4")))
    for i, (sh, g, br, style) in enumerate(looks):
        t = sh["tris"]
        more[f"solid{i}"] = put(f"solid{i}", sh, [(0, t), (0.0022, cluster(sh["co"], t, sh["part"], 0.0075)), (0.007, cluster(sh["co"], t, sh["part"], 0.020)), (0.02, cluster(sh["co"], t, sh["part"], 0.045))], dict(
            uv2=(sh["turn"], "<f4"), colour=(byte(sh["ao0"], sh["ao1"], sh["shade"], sh["hair"]), "u1"), own=(np.concatenate([sh["bones"], sh["stuff"][:, None]], 1), "<f4")))
        # Hair: whole strips are left out from further off, never half of one.
        m = len(g["co"])
        co, no, uv, sd = np.concatenate([g["co"], br["co"]]), np.concatenate([g["n"], br["n"]]), np.concatenate([g["uv"], br["uv"]]), np.concatenate([g["shade"], br["shade"]])
        faces = np.concatenate([np.asarray(g["faces"]), np.asarray(br["faces"]) + m])
        first_ = np.zeros(len(co), int)
        strip = np.arange(len(co))
        for _ in range(16):
            lo_ = np.minimum.reduceat(strip[faces].ravel(), np.arange(0, faces.size, faces.shape[1]))
            np.minimum.at(strip, faces.ravel(), np.repeat(lo_, faces.shape[1]))
        some = (strip[faces[:, 0]] * 2654435761 % 4294967296) / 4294967296
        f0 = F.tris(faces)
        if style == "nap":
            lv = [(0, f0), (0.004, F.tris(faces[(faces[:, 0] >= m) | (some < 0.6)]))]
        else:
            lv = [(0, f0), (0.0025, F.tris(faces[some < 0.55])), (0.008, F.tris(faces[some < 0.25]))]
        hair = dict(co=co, n=no, uv=uv)
        near = ((co[:, None, :] - sh["co"][None, ::7, :]) ** 2).sum(-1).argmin(1) * 7 if len(co) < 20000 else np.zeros(len(co), int)
        more[f"hair{i}"] = put(f"hair{i}", hair, lv, dict(colour=(byte(sh["ao0"][near], sh["ao1"][near], sd[:, 0], sd[:, 1]), "u1"), own=(np.full((len(co), 4), 1.0 if style == "nap" else 0.0), "<f4")))
        more[f"nap{i}"] = style == "nap"
        print(f"   look {i}: {len(sh['co'])} corners, {[len(x_[1]) for x_ in lv]} of hair, {len(t)} faces", flush=True)
    book.write(f"{WORK}/{k}.folk", more)
    print(f"{k}: {len(x)} pictures, {c.n} corners, {page.nbytes / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    for k in sys.argv[sys.argv.index("--") + 1:]:
        pack(k)
