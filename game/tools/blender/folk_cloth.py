"""The clothes of the Forty, and the blanket each has round them, as they hang while somebody stands, walks, sits down and gets up again.

FOLK_WORK=<folder> blender -b -P folk_cloth.py -- a [wear | low | top] [wool]
Each is worked out once, at thirty pictures a second, over one long piece of going about; folk_pack.py takes what the game wants out of that.
"""
import ast
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk_cut as F  # noqa: E402
import folk_pose as Q  # noqa: E402

V = Q.V
WORK = F.WORK
SMOOTH, EASE = 7, 0.013


# --- the piece of going about ---------------------------------------------------------------------------

def going(way, s):
    """Every picture of it: what is being done, how far along, and how far it all has been moved. Then where each part begins and ends."""
    out, part = [], {}
    away = V(0, way.ahead * s, 0)

    def add(name, n, f, off=0.0, open_=True):
        part.setdefault(name, []).append((len(out), n))
        for k in range(n):
            out.append((f(k / n if open_ else k / max(1, n - 1)), away * off))
    pace = max(24, round(30 * 2 * way.step * s / Q.PACE))
    stand, sit = way.stands(0), way.sits(0)
    up1 = {n: v + (V(0, way.ahead, 0) if n in ("hips", "foot_l", "foot_r") else 0) for n, v in way.rises(1).items()}
    add("dress", 34, lambda u: stand)
    add("hang", 36, lambda u: stand)
    add("stand", 120, way.stands)
    add("off", 16, lambda u: Q.between(stand, way.walks(0), Q.ease(u)))
    for _ in range(3):
        add("walk", pace, way.walks)
    add("stop", 20, lambda u: Q.between(way.walks(0), stand, Q.ease(u)))
    add("wait", 14, lambda u: Q.between(stand, up1, Q.ease(u)))
    add("down", 70, lambda u: way.rises(1 - u), 1.0, False)
    add("settle", 26, lambda u: sit, 1.0)
    add("sit", 90, way.sits, 1.0)
    add("rise", 72, way.rises, 1.0, False)
    add("rest", 14, lambda u: Q.between(up1, stand, Q.ease(u)))
    if way.arms == "cup":  # one of them, who has the day when the door opens
        add("offers", 60, way.offers, 0.0, False)
    if way.leans_:
        add("to", 26, lambda u: Q.between(stand, way.leans(0), Q.ease(u)))
        add("leans", 100, way.leans)
    return out, part, pace


def from_rest(rig, posed, t):
    """On the way from the body as it was made, arms out, to this."""
    b = rig.b
    P, G = b.head.copy(), [np.eye(3)] * len(b.names)
    for i in range(len(P)):
        u = b.up[i]
        G[i] = Q.part_turn(posed[1][i], t)
        P[i] = P[u] + G[u] @ (b.head[i] - b.head[u]) if u >= 0 else b.head[i]
    root = b.at["pelvis"]
    move = (posed[0][root] - P[root]) * t
    return P + move, np.array(G)


# --- letting it hang ------------------------------------------------------------------------------------

def points(path, rows):
    rows = np.asarray(rows, "<f4")
    with open(path, "wb") as f:
        f.write(b"POINTCACHE2\0" + np.array([1, rows.shape[1]], "<i4").tobytes() + np.array([1.0, 1.0], "<f4").tobytes() + np.array([len(rows)], "<i4").tobytes())
        rows.tofile(f)


def thing(name, co, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(co).tolist(), [], [list(map(int, f)) for f in faces])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def moving(ob, rows, tag):
    path = f"{WORK}/tmp/{tag}_{ob.name}_{os.getpid()}.pc2"
    points(path, rows)
    m = ob.modifiers.new("goes", "MESH_CACHE")
    m.cache_format, m.filepath, m.interpolation, m.frame_start = "PC2", path, "NONE", 1
    return path


def hang(name, tag, rows, faces, over, held, frames, mass=0.3, stiff=1.0, firm=15.0, loose=0.0, tighter=None, thick=0.004, rub=8.0, own=True, quality=8, air=1.0, cut=None, pin=1.0):
    """Let cloth hang. `rows`: where each corner would be, picture by picture, if it were stuck to the body: only the corners that are `held` (0 to 1)
    keep to that. `over`: [(name, faces, its places picture by picture, how thick)]. `loose`: how much more cloth there is than body; `tighter`: where
    (0 to 1) there is less; `cut`: how it was cut, if that is not how it lies in the first picture. Gives back every corner in every picture."""
    s = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    paths = []
    for n, f, r, t in over:
        o = thing(n, r[0], f)
        paths.append(moving(o, r, tag))
        o.modifiers.new("hit", "COLLISION")
        o.collision.thickness_outer, o.collision.thickness_inner, o.collision.cloth_friction, o.collision.damping, o.collision.use_culling = t, 0.03, rub, 0.5, True
    ob = thing(name, rows[0], faces)
    paths.append(moving(ob, rows, tag))
    g = ob.vertex_groups.new(name="held")
    for i in np.nonzero(held > 0.001)[0]:
        g.add([int(i)], float(held[i]), "REPLACE")
    if cut is not None:
        ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="cut")
        key.data.foreach_set("co", np.asarray(cut, np.float32).ravel())
        key.value = 0.0
    m = ob.modifiers.new("cloth", "CLOTH")
    c, h = m.settings, m.collision_settings
    c.quality, c.mass, c.air_damping = quality, mass, air
    c.tension_stiffness = c.compression_stiffness = firm
    c.shear_stiffness, c.bending_stiffness, c.bending_model = firm / 3, stiff, "ANGULAR"
    c.tension_damping = c.compression_damping = c.shear_damping = 6
    c.bending_damping = 0.5
    c.vertex_group_mass, c.pin_stiffness = "held", pin
    if cut is not None:
        c.rest_shape_key = ob.data.shape_keys.key_blocks["cut"]
    c.shrink_min = -loose
    if tighter is not None:
        t = ob.vertex_groups.new(name="tight")
        for i in np.nonzero(tighter > 0.001)[0]:
            t.add([int(i)], float(tighter[i]), "REPLACE")
        c.vertex_group_shrink, c.shrink_max = "tight", 0.10
    h.use_collision, h.distance_min, h.collision_quality = True, thick, 3
    h.use_self_collision, h.self_distance_min, h.self_friction = own, 0.006, 5
    s.gravity, s.frame_start, s.frame_end = (0, 0, -9.81), 1, frames
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    out, buf, t0 = np.empty((frames, len(rows[0]), 3), np.float32), np.empty(len(rows[0]) * 3, np.float32), time.time()
    for f in range(1, frames + 1):
        s.frame_set(f)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        me.vertices.foreach_get("co", buf)
        out[f - 1] = buf.reshape(-1, 3)
        if f % 50 == 0:
            print(f"{tag} {name}: {f} of {frames}, {time.time() - t0:.0f} s, within {out[f - 1].min(0).round(2)} {out[f - 1].max(0).round(2)}", flush=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for p in paths:
        os.remove(p)
    return out


# --- what they have on ----------------------------------------------------------------------------------

def rows_of(cut, times):
    """How many edges each corner is from the nearest open edge, each rim by itself."""
    near = {}
    nb = [set() for _ in range(cut.n)]
    for p in cut.faces:
        for a, b in zip(p, p[1:] + p[:1]):
            nb[a].add(b)
            nb[b].add(a)
    out = []
    for r in cut.rims():
        d = np.full(cut.n, 99)
        d[r] = 0
        now = set(r)
        for k in range(1, times + 1):
            now = {j for i in now for j in nb[i] if d[j] == 99}
            d[list(now)] = k
        out.append((r, d))
    return out


LONG_JOHNS = "bd"  # these stayed in what they slept in; the rest have trousers over it


class Wear:
    """One garment on one body: as it is cut, how it would lie if it were painted on, and where it is held."""

    def __init__(self, kind, canon, b):
        self.kind = kind
        self.cut = {"top": F.jumper, "low": F.trousers}[kind](canon)
        self.cut.finer()
        co, self.w = self.cut.on(b.co), self.cut.on(b.w)
        rims = rows_of(self.cut, 8)
        rims.sort(key=lambda r: -co[r[0], 2].mean())
        edge = np.min([d for _, d in rims], axis=0)
        s = b.tall / 1.83
        flat = F.smoothed(co, self.cut.faces, SMOOTH)
        # Wool goes straight over a hollow in the body and does not follow it in.
        flat = F.smoothed(flat, self.cut.faces, 10, 0.5, fixed=edge < 2)
        ease = np.full(self.cut.n, EASE * s)
        if kind == "low":
            z = co[:, 2] / b.tall
            ease += np.interp(z, [0.05, 0.25, 0.42, 0.55], [0.002, 0.007, 0.006, 0.003] if b.k in LONG_JOHNS else [0.024, 0.024, 0.021, 0.013]) * s
        self.co = flat + F.normals(flat, self.cut.faces) * ease[:, None]
        self.held, self.tight = np.zeros(self.cut.n), np.zeros(self.cut.n)
        first = rims[0][1]  # the collar, or the waist
        self.held = np.maximum(self.held, np.clip(1 - first / 4.0, 0, 1) if kind == "top" else np.clip(1.0 - np.maximum(0, first - 1) / 3.0, 0, 1))
        for r, d in rims[1:]:
            small = np.ptp(co[r], axis=0).max() < 0.2
            if small and (kind == "top" or b.k in LONG_JOHNS):  # cuffs
                self.held = np.maximum(self.held, np.where(d < 1, 0.55, 0))
                self.tight = np.maximum(self.tight, np.clip(1 - (d - 3) / 2.0, 0, 1) * (d < 6))
            elif not small and kind == "top":  # and the welt round the hips
                self.tight = np.maximum(self.tight, 0.7 * np.clip(1 - (d - 3) / 2.0, 0, 1) * (d < 6))


def legs_cut(g, b, wide=0.10, more=0.085):
    """How trousers were cut, which is not how they lie: straight down from the hip, as wide at the hem as at the knee, and longer than the leg, so that they
    break over the shoe."""
    s, co = b.tall / 1.83, g.co
    hip, q = b.head[b.at["thigh_l"], 2], co.copy()
    d = np.clip((hip - 0.02 * s - co[:, 2]) / (0.22 * s), 0, 1)
    for x, k in ((1, "l"), (-1, "r")):
        on = co[:, 0] * x > 0
        j = np.array([b.head[b.at[f"{n}_{k}"]] for n in ("foot", "calf", "thigh")])
        ax = np.stack([np.interp(co[on, 2], j[:, 2], j[:, i]) for i in (0, 1)], 1)
        q[on, :2] += (co[on, :2] - ax) * (wide * d[on])[:, None]
    q[:, 2] -= more * s * np.clip((hip - 0.05 - co[:, 2]) / (hip - 0.15), 0, 1)
    return q


def coarse(cut):
    """A piece as it was before every face was cut in four, and what makes the one out of the other again."""
    _, (edges, faces, n) = cut.steps[-1]

    def back(x):
        mid = np.stack([x[:, f].mean(1) for f in faces], 1)
        y = np.concatenate([x, (x[:, edges[:, 0]] + x[:, edges[:, 1]]) / 2, mid], 1)
        return np.array([F.smoothed(q.astype(float), cut.faces, 2) for q in y], np.float32)
    return [list(f) for f in faces], n, back


def some(faces, rows, keep):
    """Only what of a thing cloth can touch: the working out is quicker by so much."""
    f = [p for p in faces if keep[p].all()]
    used = sorted({v for p in f for v in p})
    to = {v: i for i, v in enumerate(used)}
    return [[to[v] for v in p] for p in f], rows[:, used]


def dress(k, kinds=("low", "top")):
    t0 = time.time()
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way = Q.Rig(b), Q.WAYS[k]
    out, part, pace = going(way, rig.s)
    n = len(out)
    posed = [rig.pose(p) for p, _ in out]
    last = part["dress"][0][1]
    posed = [from_rest(rig, posed[i], Q.ease(i / (last - 6))) if i < last - 6 else posed[i] for i in range(n)]
    posed = [(P + off, G) for (P, G), (_, off) in zip(posed, out)]
    skin = F._skin(b)
    hands = sum(b.holds(f"hand_{x}") for x in "lr")
    skin.keep([(hands[f] < 0.5).all() and b.co[f, 2].max() < b.head[b.at["head"], 2] + 0.02 for f in skin.faces])
    sco, sw = skin.on(b.co), skin.on(b.w)
    body = np.array([rig.skin(sco, sw, p) for p in posed], np.float32)
    np.savez(f"{WORK}/cloth/{k}_going.npz", P=np.array([p[0] for p in posed]), G=np.array([p[1] for p in posed]), off=np.array([o for _, o in out]), pace=pace, part=np.array(repr(part)))
    # What they sit on stands behind them all the while.
    y = way.ahead * rig.s
    seat = [(x, yy, z) for z in (0.36, 0.435) for x, yy in ((-0.30, y - 0.19), (0.30, y - 0.19), (0.30, y + 0.21), (-0.30, y + 0.21))]
    box = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    seat = np.repeat(np.array(seat, np.float32)[None], n, 0)
    got = {}
    over = [("body", skin.faces, body, 0.004)]
    for kind in ("low", "top"):
        g = Wear(kind, canon, b)
        if kind not in kinds:
            if kind == "low":
                over.append((kind, g.cut.faces, None, 0.004, g.co))
            continue
        if kind == "low" and k not in LONG_JOHNS:
            g.co = g.co + F.normals(g.co, g.cut.faces) * (0.012 * np.clip((b.head[b.at["thigh_l"], 2] - 0.05 - g.co[:, 2]) / 0.2, 0, 1))[:, None]
        rows = np.array([rig.skin(g.co, g.w, p) for p in posed], np.float32)
        how = dict(mass=0.30, stiff=1.6, firm=16, loose=0.045) if kind == "top" else dict(mass=0.32, stiff=2.2, firm=18, loose=0.055)
        hip = b.head[b.at["thigh_l"], 2]
        arms = skin.on(b.holds("lowerarm_l", "lowerarm_r")) > 0.5
        if kind == "low":
            touch = [("body", *some(skin.faces, body, (sco[:, 2] < hip + 0.30 * rig.s) & ~arms), 0.004)]
        else:
            low = np.load(f"{WORK}/cloth/{k}_low.npz")["at"]
            touch = [("body", *some(skin.faces, body, (sco[:, 2] > hip - 0.10 * rig.s) | arms), 0.004), ("low", *some(over[1][1], low, over[1][4][:, 2] > hip - 0.22 * rig.s), 0.004)]
        if kind == "top":
            # Thick knitting hangs in few and big folds, so half as many corners each way will do for it. It is stitched to nothing, but it is held a
            # little to where it would lie by itself, or what is shut between an arm and a chest has nowhere to go.
            f, m, back = coarse(g.cut)
            arm = g.w[:m] @ np.array([1.0 if any(a in x for a in ("lowerarm", "hand", "upperarm")) else 0.0 for x in b.names])
            high = np.clip((g.co[:m, 2] - b.head[b.at["spine_03"], 2] + 0.02 * rig.s) / (0.12 * rig.s), 0, 1)
            held = np.maximum(g.held[:m], 0.10 + 0.22 * high * (1 - arm) + 0.20 * arm)
            got[kind] = back(hang(kind, k, rows[:, :m], f, touch, held, n, tighter=g.tight[:m], rub=3.0, own=False, quality=6, **how))
        else:
            # On legs as thin as hers there is nothing to keep them where they belong.
            held, kept = np.maximum(g.held, 0.15 if k == "j" else 0.0), {}
            if k not in LONG_JOHNS:
                sh, shw, shf = shoes(b)
                feet = [b.at[q] for q in FEET]
                on = np.array([sum(shw[:, q:q + 1] * ((sh - b.head[j]) @ G_[j].T + P_[j]) for q, j in enumerate(feet)) for P_, G_ in posed], np.float32)
                touch.append(("shoes", shf, on, 0.003))
                how.update(stiff=0.7, firm=8, loose=0.0)
                kept = dict(cut=legs_cut(g, b))
            got[kind] = hang(kind, k, rows, g.cut.faces, touch, held, n, tighter=g.tight, rub=2.0, own=False, quality=6, **how, **kept)
        over.append((kind, g.cut.faces, None, 0.004, g.co))
        got[kind] = np.savez(f"{WORK}/cloth/{k}_{kind}.npz", at=got[kind], stuck=rows[part["hang"][0][0]:part["hang"][0][0] + 1])
    print(f"{k}: dressed in {time.time() - t0:.0f} s, {n} pictures", flush=True)


# --- as it is worn ---------------------------------------------------------------------------------------

FEET = ("foot_l", "foot_r", "ball_l", "ball_r")


def shoes(b):
    """Everything any of them may have on their feet, as one thing to go over."""
    import folk_small as S
    co, w, faces, at = [], [], [], 0
    for q in S.boots(b) + S.slippers(b) + S.socks(b, 0.23):
        if q["stuff"] in ("lace", "rubber"):
            continue
        co.append(q["co"]), faces.extend([[v + at for v in f] for f in q["faces"]])
        w.append(np.stack([q["bones"].get(n, np.zeros(len(q["co"]))) for n in FEET], 1))
        at += len(q["co"])
    w = np.concatenate(w)
    return np.concatenate(co), w / w.sum(1, keepdims=True), faces


def _out_of(x, n, idx, tree, by, far):
    """How far each of some corners has to go outward to be clear of a thing."""
    push = np.zeros(len(x))
    for i in idx:
        c, d = Vector(x[i]), Vector(n[i])
        h = tree.ray_cast(c - d * by, d, by + far)[3]
        if h is not None:
            push[i] = max(0.0, h - by)
    return push


def _eased(push, faces, times):
    """The same, with no steps in it: what is beside it goes along."""
    one = lambda p: F.smoothed(p[:, None], faces, 1)[:, 0]
    out = push
    for _ in range(times):
        out = np.maximum(push, one(out))
    return np.maximum(one(one(out)), push * 0.85)


def slack(g, low, b, arm):
    """How far a jumper stands off somebody: from the chest and the shoulder blades it goes straight down, over the small of the back and not into it, and
    gathers at the welt. Told once, for how it is cut; for each corner, in metres."""
    s, co = b.tall / 1.83, g.co
    body = arm < 0.35
    end = co[arm < 0.01, 2].min()
    top = b.head[b.at["upperarm_l"], 2] - 0.03 * s
    mid = b.head[b.at["spine_02"]][:2]
    many, step = 64, 0.012
    down = int((top - end) / step) + 2
    face = np.linspace(-math.pi, math.pi, many, endpoint=False)
    to = np.stack([np.sin(face), np.cos(face)], 1)
    d = (face[:, None] - face[None] + math.pi) % math.tau - math.pi
    c = np.where(np.abs(d) < 1.35, np.cos(d), np.nan)

    def round_(p):
        h = np.full((down, many), 0.02)
        lv = np.floor((top - p[:, 2]) / step).astype(int)
        on = (lv >= 0) & (lv < down)
        np.maximum.at(h, lv[on], (p[on][:, :2] - mid) @ to.T)
        for i in range(1, down):  # where there is nothing at just that height
            h[i] = np.where(h[i] <= 0.021, h[i - 1], h[i])
        return np.nanmin(h[:, None, :] / c[None], 2)
    own, legs = round_(co[body]), round_(low.co)
    far = own.copy()
    for i in range(1, down):
        far[i] = np.maximum(far[i], far[i - 1] - 0.045 * step)
    z = top - (np.arange(down) + 0.5) * step
    welt = np.maximum(own, np.where(z[:, None] < end + 0.14 * s, legs + 0.006, 0)) + 0.002
    t = np.clip((z - end - 0.050) / 0.075, 0, 1)[:, None]
    far = welt + np.maximum(0, far - welt) * t * t * (3 - 2 * t) + 0.012 * np.exp(-((z[:, None] - end - 0.095) / 0.035) ** 2)
    for _ in range(3):
        far = (np.roll(far, 1, 1) + 2 * far + np.roll(far, -1, 1)) / 4
        far[1:-1] = (far[:-2] + 2 * far[1:-1] + far[2:]) / 4
    p = co[:, :2] - mid
    a, lv = np.arctan2(p[:, 0], p[:, 1]), np.clip((top - co[:, 2]) / step - 0.5, 0, down - 1.001)
    i, q = lv.astype(int), lv % 1
    f = (a + math.pi) / math.tau * many
    j, w = f.astype(int) % many, f % 1
    get = lambda i: far[i, j] * (1 - w) + far[i, (j + 1) % many] * w
    out = get(i) * (1 - q) + get(i + 1) * q - np.hypot(p[:, 0], p[:, 1])
    out = np.clip(out, 0, 0.075) * np.clip(1 - arm / 0.35, 0, 1) * np.clip((top - co[:, 2]) / 0.06, 0, 1)
    return F.smoothed(np.repeat(out[:, None], 3, 1), g.cut.faces, 4)[:, 0]


def creases(g, b, arm, seed):
    """Wool that is too long for where it is stands in soft rings: over the welt, in the crook of an elbow and above a cuff."""
    rng = np.random.default_rng(seed)
    s, co, a = b.tall / 1.83, g.co, rng.uniform(0, math.tau, 8)
    end = co[arm < 0.01, 2].min()
    turn = np.arctan2(co[:, 0], co[:, 1])
    h = co[:, 2] - end
    out = 0.0075 * np.sin(h * 88 + 1.5 * np.sin(turn * 2 + a[0]) + 0.8 * np.sin(turn * 5 + a[1])) * np.exp(-((h - 0.13) / 0.075) ** 2) * (arm < 0.2) * (0.55 + 0.45 * np.sin(turn * 3 + a[2]))
    for k, x in (("l", 3), ("r", 4)):
        up, el, ha = (b.head[b.at[f"{n}_{k}"]] for n in ("upperarm", "lowerarm", "hand"))
        d = (el - up) / np.linalg.norm(el - up)
        e = (ha - el) / np.linalg.norm(ha - el)
        mine = (arm > 0.5) & (np.sign(co[:, 0]) == np.sign(up[0]))
        t, w = (co - el) @ ((d + e) / np.linalg.norm(d + e)), (co - ha) @ e
        out += mine * 0.0065 * np.sin(t * 125 + 1.2 * np.sin(co[:, 1] * 60 + a[x])) * np.exp(-(t / 0.065) ** 2)
        out += mine * 0.0060 * np.sin(w * 150 + 1.3 * np.sin(co[:, 1] * 70 + a[x + 2])) * np.exp(-((w + 0.085) / 0.05) ** 2)
    return F.smoothed(np.repeat(out[:, None], 3, 1), g.cut.faces, 2)[:, 0] * 1.25


def bends(g, b, seed, much):
    """What years of wear have left in trousers, over and above how they hang: creases that run out from the crotch, crossing ones behind the knee, and the
    break above the shoe, in front. None goes all the way round. Gives back how far it all stands out for one way of standing."""
    rng = np.random.default_rng(seed)
    s, co = b.tall / 1.83, g.co
    one = lambda x: F.smoothed(np.repeat(x[:, None], 3, 1), g.cut.faces, 1)[:, 0] * 1.15
    ridge = lambda x: 1 - np.abs(np.sin(x)) ** 0.7 * 1.6
    out_ = []
    crotch = b.head[b.at["thigh_l"], 2] - 0.075 * s
    for k, x in (("l", 1), ("r", -1)):
        th, ca, fo = (b.at[f"{n}_{k}"] for n in ("thigh", "calf", "foot"))
        a = rng.uniform(0, math.tau, 8)
        mine, z = np.clip(co[:, 0] * x / 0.012, 0, 1), co[:, 2]
        j = b.head[[fo, ca, th]]
        front = np.clip((np.interp(z, j[:, 2], j[:, 1]) - co[:, 1]) / (0.05 * s), -1, 1)
        side = (co[:, 0] - np.interp(z, j[:, 2], j[:, 0])) * x / (0.07 * s)
        dx, dz = np.abs(co[:, 0]) / s, (z - crotch) / s
        d, way = np.hypot(dx, dz), np.arctan2(dz, dx + 0.01)
        fans = 0.0060 * ridge(way * 3.1 + a[0] + 2.0 * d) * np.exp(-((d - 0.085) / 0.060) ** 2) * np.clip(np.where(front > 0, front, -0.45 * front) * 1.6 - 0.1, 0, 1)
        t = (z - b.head[ca, 2]) / s
        tip = side * rng.uniform(0.045, 0.080) * rng.choice([-1, 1])
        crook = 0.0036 * np.sin((t + tip) * 84 + a[2] + 0.9 * np.sin(side * 3 + a[3])) * np.exp(-((t + 0.6 * tip - 0.01) / 0.045) ** 2) * np.clip(0.15 - front, 0, 1)
        h = (z - b.head[fo, 2]) / s
        lean = side * rng.uniform(0.012, 0.024) * rng.choice([-1, 1])
        brk = 0.0085 * np.sin((h + lean) * 82 + a[4]) * np.exp(-((h - 0.085) / 0.050) ** 2) * np.clip(front * 0.75 + 0.35, 0, 1) * np.clip((h + 0.012) / 0.03, 0, 1)
        out_.append((th, ca, [one(mine * q * much) for q in (fans, crook, brk)]))

    def out(P, G):
        x = 0
        for th, ca, (fans, crook, brk) in out_:
            angle = lambda p, q: math.degrees(math.acos(np.clip((np.trace(p.T @ q) - 1) / 2, -1, 1)))
            x = x + fans + crook * (0.55 + 0.45 * min(1, angle(G[th], G[ca]) / 60)) + brk
        return x
    return out


HEM = 0.055


def neat(g, b):
    """Puts the last of a trouser leg in order, picture by picture: a turned and sewn edge goes round in one easy line, however it was pushed about."""
    ends = []
    for side, x in (("l", 1), ("r", -1)):
        fo = b.head[b.at[f"foot_{side}"]]
        i = np.nonzero((g.co[:, 0] * x > 0) & (g.co[:, 2] < g.co[:, 2].min() + HEM))[0]
        q = g.co[i] - fo
        a, h = np.arctan2(q[:, 0], q[:, 1]), (g.co[i, 2] - g.co[:, 2].min()) / HEM
        ring = [np.ones(len(i)), np.cos(a), np.sin(a), np.cos(2 * a), np.sin(2 * a)]
        A = np.stack(ring + [r * h for r in ring] + [h * h], 1)
        up = np.stack([np.ones(len(i)), np.cos(a), np.sin(a), h], 1)
        ends.append((b.at[f"foot_{side}"], b.at[f"calf_{side}"], i, np.linalg.pinv(A), A, np.linalg.pinv(up), up, np.clip((1 - h) / 0.6, 0, 1)))

    def tidy(x, P, G):
        x = x.copy()
        for fo, ca, i, Ai, A, Ui, U, w in ends:
            ax = (P[ca] - P[fo]) / np.linalg.norm(P[ca] - P[fo])
            e = G[ca] @ V(1, 0, 0)
            e = e - ax * (e @ ax)
            e /= np.linalg.norm(e)
            f = np.cross(ax, e)
            q = x[i] - P[fo]
            flat = np.stack([A @ (Ai @ (q @ e)), A @ (Ai @ (q @ f)), U @ (Ui @ (q @ ax))], 1)
            x[i] += (P[fo] + flat[:, :1] * e + flat[:, 1:2] * f + flat[:, 2:] * ax - x[i]) * w[:, None]
        return x
    return tidy


def finish(k):
    """What the working out does not know: there is an arm in a sleeve, a jumper is wider than whoever is in it, and trousers go over boots."""
    t0 = time.time()
    canon, b = F.Body(F.CANON), F.Body(k)
    rig = Q.Rig(b)
    z = np.load(f"{WORK}/cloth/{k}_going.npz")
    top, low = Wear("top", canon, b), Wear("low", canon, b)
    tf, lf = F.tris(top.cut.faces), F.tris(low.cut.faces)
    s = b.tall / 1.83
    # Trousers, over whatever is on the feet, and in rings above it.
    sco, sw, sf = shoes(b)
    feet = [b.at[n] for n in FEET]
    n = F.normals(low.co, lf)
    near = np.nonzero(low.co[:, 2] < 0.27 * s)[0]
    ease = _out_of(low.co, n, near, BVHTree.FromPolygons(sco.tolist(), sf), 0.012, 0.07)
    ease = _eased(np.where(ease > 0, np.minimum(ease, 0.024) + 0.011, 0), low.cut.faces, 14)
    foot = np.array([b.head[b.at["foot_l"]], b.head[b.at["foot_r"]]])
    c = foot[(low.co[:, 0] < 0).astype(int)]
    h = low.co[:, 2] - low.co[:, 2].min()
    tidy = neat(low, b)
    worn = bends(low, b, ord(k), 0.45 if k in LONG_JOHNS else 1.0)
    # They end above the heel, not on the floor, and a little higher in front, where the shoe holds them up.
    fore = np.clip((c[:, 1] - low.co[:, 1]) / 0.08, 0, 1)
    short = (0.0 if k in LONG_JOHNS else 1.0) * (0.012 + 0.010 * fore) * s * np.clip(1 - h / 0.10, 0, 1)
    raw = np.load(f"{WORK}/cloth/{k}_low.npz")["at"]
    legs = np.empty_like(raw)
    pose = list(zip(z["P"], z["G"]))
    for i, x in enumerate(raw):
        on = rig.skin(low.co, low.w, pose[i])
        n = F.normals(F.smoothed(on, low.cut.faces, 6), lf)
        d = ((x - on) * n).sum(1)
        if k in LONG_JOHNS:
            x = x + n * _eased(np.maximum(0, ease - d) * (ease > 0.001), low.cut.faces, 6)[:, None]
            x = F.smoothed(x, low.cut.faces, 3, 0.5)
        else:
            x = F.smoothed(x.astype(float), low.cut.faces, 1, 0.5)
            x = x + n * _eased(np.maximum(0, 0.004 - ((x - on) * n).sum(1)), low.cut.faces, 2)[:, None]
        x = x + F.normals(F.smoothed(x, low.cut.faces, 3), lf) * worn(*pose[i])[:, None]
        for q, side in enumerate("lr"):
            up_ = pose[i][0][b.at[f"calf_{side}"]] - pose[i][0][b.at[f"foot_{side}"]]
            x = x + (short * ((low.co[:, 0] < 0) == bool(q)))[:, None] * up_ / np.linalg.norm(up_)
        on = sum(sw[:, q:q + 1] * ((sco - b.head[j]) @ pose[i][1][j].T + pose[i][0][j]) for q, j in enumerate(feet))
        more = _out_of(x, n, near, BVHTree.FromPolygons(on.tolist(), sf), 0.035, 0.03)
        x = x + n * _eased(np.where(more > 0, more + 0.008, 0), low.cut.faces, 5)[:, None]
        legs[i] = x if k in LONG_JOHNS else tidy(x, *pose[i])
    np.savez(f"{WORK}/cloth/{k}_low_worn.npz", at=legs)
    # The jumper.
    arm = top.w @ np.array([1.0 if any(a in n for a in ("lowerarm", "hand", "upperarm")) else 0.0 for n in b.names])
    wide, soft = slack(top, low, b, arm), creases(top, b, arm, 3 + ord(k))
    sleeve = np.clip((arm - 0.35) / 0.4, 0, 1)
    body = arm < 0.01
    end = top.co[body, 2].min()
    hem = np.where(body, np.clip(1 - (top.co[:, 2] - end) / 0.17, 0, 1), 0)[:, None] * 0.85
    trunk = F.smoothed((np.clip(1 - arm / 0.30, 0, 1) * np.clip((end + 0.40 * s - top.co[:, 2]) / (0.12 * s), 0, 1))[:, None], top.cut.faces, 4)
    near = np.nonzero((top.co[:, 2] < end + 0.24) & (arm < 0.05))[0]
    swell = np.interp(np.abs(top.co[:, 0]), np.abs([b.head[b.at["upperarm_l"], 0], b.head[b.at["lowerarm_l"], 0], b.head[b.at["hand_l"], 0]]), [0.008, 0.013, 0.020]) * s
    over_ = np.clip(1 - arm / 0.20, 0, 1) * np.clip((b.head[b.at["upperarm_l"], 2] - 0.02 * s - top.co[:, 2]) / (0.10 * s), 0, 1)
    raw = np.load(f"{WORK}/cloth/{k}_top.npz")["at"]
    out = np.empty_like(raw)
    most = 0.0
    for i, x in enumerate(raw):
        on = rig.skin(top.co, top.w, pose[i])
        n, m = (F.normals(F.smoothed(on, top.cut.faces, q), tf) for q in (3, 16))
        n = n * (1 - trunk) + m * trunk
        n /= np.linalg.norm(n, axis=1)[:, None]
        x = x * (1 - hem) + (on + n * 0.006) * hem
        d = ((x - on) * n).sum(1)
        x = x - n * (np.maximum(0, d - swell) * 0.75 * sleeve)[:, None]  # and there is no more in a sleeve than an arm
        d = np.where(sleeve > 0, ((x - on) * n).sum(1), d)
        # Where it had crept up and lay double over the small of the back it is pulled down straight.
        x = on + n * d[:, None] + (x - on - n * d[:, None]) * (1 - 0.88 * trunk)
        push = np.clip(0.001 - d, 0, 0.09) * sleeve
        push = _eased(np.maximum(push, np.clip(wide - d, 0, 0.09) * (1 - sleeve)), top.cut.faces, 3)
        x = x + n * (push + soft)[:, None]
        x = x + (F.smoothed(x, top.cut.faces, 10) - x) * np.minimum(hem, trunk) / 0.85
        tree = BVHTree.FromPolygons(legs[i].tolist(), low.cut.faces)
        more = _out_of(x, n, near, tree, 0.055, 0.05)
        most = max(most, more.max())
        more = _eased(np.where(more > 0, more + 0.006, 0), top.cut.faces, 12)
        x = x + n * more[:, None]
        # Wool goes over a hollow and not into it: whatever lies in one is brought out to where its surroundings would have it.
        for _ in range(3):
            x = x + n * (np.maximum(0, ((F.smoothed(x, top.cut.faces, 14) - x) * n).sum(1)) * over_)[:, None]
        # And over a shoulder it lies in one slope from the neck to the arm: old wool has no corner there.
        cap = np.zeros(len(x))
        for side in "lr":
            c = pose[i][0][b.at[f"upperarm_{side}"]]
            cap = np.maximum(cap, np.exp(-((np.linalg.norm(on - c, axis=1) - 0.03) / (0.105 * s)).clip(0) ** 2))
        x = x + (F.smoothed(x, top.cut.faces, 30) - x) * (0.85 * cap * (1 - hem[:, 0]))[:, None]
        x = x + n * (_eased(np.maximum(0, 0.004 - ((x - on) * n).sum(1)) * (cap > 0.05), top.cut.faces, 3))[:, None]
        out[i] = x
    np.savez(f"{WORK}/cloth/{k}_top_worn.npz", at=out)
    print(f"{k}: worn in {time.time() - t0:.0f} s, {len(raw)} pictures; slack {wide.max():.3f}, over shoes {ease.max():.3f}, over trousers {most:.3f}", flush=True)


# --- the blanket ----------------------------------------------------------------------------------------

WIDE, HIGH, CELL = 1.95, 1.30, 0.025
FREE = 40  # pictures in which somebody stands still while it settles on them
# What each does with theirs. "round": held shut in front; "loose": open, over both shoulders; "over": folded over an arm. `wide`: how much of it goes
# round them, the rest being turned in at the edges; `high`: how far it hangs, folded over once along its length; `slip`: it has gone to one side, and down.
WOOLS = {
    "a": dict(kind="round", wide=1.52, high=0.80, slip=0.03), "b": dict(kind="round", wide=1.32, high=0.86), "c": dict(kind="loose", wide=1.30, high=0.70, slip=0.05),
    "d": dict(kind="round", wide=1.22, high=0.62, slip=-0.05), "e": dict(kind="round", wide=1.46, high=0.74, slip=0.05), "f": dict(kind="over"),
    "g": dict(kind="round", wide=1.42, high=0.92, slip=-0.02), "h": dict(kind="over"), "j": dict(kind="round", wide=1.26, high=0.74),
}


def clear(x, out, things, faces, by):
    """Whatever it lies on that shows outside it is covered again: `out` is which way that is."""
    push = np.zeros(len(x))
    for fs, co in things:
        tree = BVHTree.FromPolygons(co.tolist(), fs)
        for i, (c, n) in enumerate(zip(x.tolist(), out.tolist())):
            c, n = Vector(c), Vector(n)
            d = tree.ray_cast(c - n * by, n, by + 0.075)[3]
            while d is not None and push[i] < d:  # the furthest of them
                push[i] = d
                more = tree.ray_cast(c - n * by + n * (d + 0.002), n, max(0.001, by + 0.073 - d))[3]
                d = None if more is None else d + 0.002 + more
    soft = push
    for _ in range(3):
        soft = np.maximum(push, F.smoothed(np.repeat(soft[:, None], 3, 1), faces, 1)[:, 0])
    return x + out * soft[:, None]


def folds(how, u, v, seed):
    """How far wool stands up off where it lies, for each corner: from the hand that holds it, down from the shoulders, and what years in a heap have left."""
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, math.tau, 12)
    half, high = how["wide"] / 2, how["high"]
    out = np.zeros(len(u))
    ridge = lambda x: 1 - np.abs(np.sin(x)) ** 0.8 * 1.35
    if how["kind"] == "round":
        for x in (-1, 1):
            dx, dy = (half - 0.035) - u * x, v - 0.025
            d, turn = np.hypot(dx, dy), np.arctan2(dy, dx)
            bend = turn + 0.25 * np.sin(d * 9 + a[0] + x)
            out += 0.024 * np.exp(-((d - 0.20) / 0.17) ** 2) * ridge(bend * 3.4 + a[1] + x) * np.clip(d / 0.06, 0, 1)
            out += 0.010 * np.exp(-((d - 0.14) / 0.10) ** 2) * np.sin(bend * 13 + a[2])
    # Slack across the back, in shallow bows from shoulder to shoulder.
    bow = v - 0.16 * (1 - (u / (half * 0.55)) ** 2)
    out += 0.013 * np.exp(-(u / (half * 0.42)) ** 2) * np.sin(bow * 24 + a[3]) * np.exp(-((v - 0.22) / 0.20) ** 2)
    # And from the shoulders down, no two alike, some of them giving out half way.
    for k in range(8):
        c, w = ((k + rng.uniform(0.1, 0.9)) / 4 - 1) * half, rng.uniform(0.022, 0.05)
        way = c + rng.uniform(-0.25, 0.25) * (v - high * 0.5)
        out += rng.uniform(0.014, 0.038) * np.exp(-((u - way) / w) ** 2) * np.clip((v - rng.uniform(0.05, 0.3)) / 0.2, 0, 1)
    for f, much in ((7, 0.006), (17, 0.0035)):
        out += much * np.sin(u * f + a[4] + 2 * np.sin(v * f * 0.7 + a[5])) * np.sin(v * f * 1.2 + a[6] + 1.5 * np.sin(u * f * 0.8 + a[7]))
    # Its upper edge is turned over once.
    return out + 0.010 * np.exp(-(v / 0.035) ** 2)


def drape(how, s, m, r, pts, nape, fist, sat, seat, hips):
    """Where a blanket would lie in one picture: up behind the neck, out over the shoulders and straight down from whatever stands out furthest, and in folds
    where there is more of it than there is to go round. `pts`: what it lies on."""
    many, step, down = 64, 0.02, 60
    face = np.linspace(-math.pi, math.pi, many, endpoint=False)
    to = np.stack([np.sin(face), np.cos(face)], 1)
    top = nape[2] + 0.03 * s
    lv = np.floor((top - pts[:, 2]) / step).astype(int)
    on = (lv >= 0) & (lv < down)
    out = (pts[on][:, :2] - nape[:2]) @ to.T
    h = np.full((down, many), 0.055 * s)
    np.maximum.at(h, lv[on], out)
    h = np.maximum.accumulate(h, 0)
    # From how far it stands out each way to how far off its edge is.
    d = face[:, None] - face[None]
    d = (d + math.pi) % math.tau - math.pi
    c = np.where(np.abs(d) < 1.35, np.cos(d), np.nan)
    far = np.nanmin(h[:, None, :] / c[None], 2) + 0.012
    for _ in range(3):
        far = (np.roll(far, 1, 1) + 2 * far + np.roll(far, -1, 1)) / 4
        far[1:-1] = (far[:-2] + 2 * far[1:-1] + far[2:]) / 4
    u, v = np.linspace(-1, 1, m), np.linspace(0, how["high"], r)
    end = 2.25 if how["kind"] == "loose" else math.pi + 0.10
    # Round the elbows is where it is widest: there each strip of it has as far to go as the next.
    ring = far[min(down - 1, int(0.32 * s / step))]
    fine = np.linspace(-end, end, 241)
    rr = np.interp(fine, face, ring, period=math.tau)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rr * np.sin(fine)), np.diff(rr * np.cos(fine))))])
    turn = np.interp((u + 1) / 2 * run[-1], run, fine)
    turn += how.get("slip", 0.0) * 2.0 * (1 - np.abs(u))
    # Its upper edge: behind the neck, down beside it, and then to the hand, or to the breast.
    low = (fist[2] + 0.025) if fist is not None else nape[2] - 0.17 * s
    side = np.clip((np.abs(turn) - 1.35) / (end - 1.35), 0, 1)
    first = nape[2] + 0.012 - 0.03 * s * np.clip((np.abs(turn) - 0.4) / 0.9, 0, 1) - (nape[2] + 0.012 - 0.03 * s - low) * side ** 1.1 - np.maximum(0, turn * np.sign(how.get("slip", 0.0) or 1)) * abs(how.get("slip", 0.0)) * 0.5
    places = np.empty((r, m, 3))
    z = top - step * (np.arange(down) + 0.5)
    fold = 11 + int(how["wide"] * 3) % 3
    for i in range(m):
        f = (turn[i] + math.pi) % math.tau - math.pi
        q = np.array([np.interp(f, face, far[k], period=math.tau) for k in range(down)])
        zz = np.linspace(first[i], z[-1], 140)
        qq = np.interp(-zz, -z, q)
        long = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zz), np.diff(qq)))])
        at, off = np.interp(v, long, zz), np.interp(v, long, qq)
        past = np.maximum(0, v - long[-1])
        at = at - past
        # What there is too much of stands in folds, more of it further down.
        spare = np.clip((how["wide"] / max(run[-1], 0.1) - 0.70), 0, 0.6)
        deep = 0.100 * math.sqrt(spare) * np.clip(v / 0.30, 0, 1) ** 1.2
        w = math.sin(u[i] * fold * 1.55 + 1.3 * math.sin(u[i] * 4.1 + how["wide"] * 9)) + 0.45 * np.sin(u[i] * fold * 3.3 + v * 2.2 + how["high"] * 20)
        off = off + deep * (1.1 + w)
        if fist is not None:
            off = off + (0.012 if u[i] > 0 else 0.0) * np.clip((abs(turn[i]) - 2.7) / 0.3, 0, 1)
        places[:, i] = np.stack([nape[0] + off * math.sin(f), nape[1] + off * math.cos(f), at], 1)
    if sat > 0:
        # Behind them it lies on whatever they sit on.
        k = places[..., 2]
        over = np.maximum(0, seat + 0.012 - k) * sat * np.clip((places[..., 1] - hips + 0.10) / 0.08, 0, 1)
        places[..., 2] = k + over * 0.97
        places[..., 1] += over * 0.35
    if fist is not None:
        # And gathered into the hand.
        for x in (-1, 1):
            i = np.argmin(np.abs(u * how["wide"] / 2 - x * (how["wide"] / 2 - 0.035)))
            to_ = fist - places[1, i]
            du = (u * how["wide"] / 2 - x * (how["wide"] / 2 - 0.035))[None]
            near = np.exp(-(du ** 2 + (v[:, None] - CELL) ** 2) / 0.085 ** 2)
            places += near[..., None] * to_
    places[..., 2] = np.maximum(places[..., 2], 0.012)
    return places.reshape(-1, 3)


def sheet(m, n):
    return [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n - 1) for i in range(m - 1)]


def grip(rig, P, G, k):
    """The middle of a shut hand: where it is, which way the fingers go, and which way out of the bottom of the fist."""
    b = rig.b
    i = b.at[f"hand_{k}"]
    f, palm = (G[i] @ rig.hinge["hand_" + k][:, j] for j in (0, 1))
    little = G[i] @ (b.head[b.at[f"pinky_01_{k}"]] - b.head[b.at[f"index_01_{k}"]])
    little -= f * (little @ f)
    little /= np.linalg.norm(little)
    return P[i] + (f * 0.088 + palm * 0.034) * rig.s, f, little, palm


def unit(v):
    return v / np.linalg.norm(v)


def before(x, fist, away):
    """A hand that holds wool shut is in front of it: round the fist the wool goes back behind the fingers."""
    d = x - fist
    deep = d @ away
    off = np.linalg.norm(d - deep[:, None] * away, axis=1)
    most = -0.034 + 0.075 * (off / 0.066) ** 2
    return x - away * (np.clip(deep - most, 0, 0.10) * (off < 0.13) * (np.abs(deep) < 0.16))[:, None]


def lies_on(k, how, rows, faces, over, u, v, folded, fists):
    """The same blanket let go of: from where it would hang by itself it falls on to whatever is under it. The hand holds it, and the shoulders keep it
    from going altogether."""
    half, n = how["wide"] / 2, len(rows)
    hand = np.exp(-((np.abs(u) - (half - 0.035)) ** 2 + (v - CELL) ** 2) / 0.045 ** 2) if how["kind"] == "round" else np.zeros(len(u))
    held = np.maximum(np.maximum(np.clip(hand * 1.6, 0, 1), 0.8 * np.clip(1.15 - v / 0.30, 0, 1)), 0.03)
    got = hang("wool", k + "_lies", rows, faces, over, held, n, mass=0.75, stiff=0.6, firm=14, thick=0.007, rub=25.0, quality=7, air=0.8)
    for q in range(FREE - 2, n):
        nn = F.normals(F.smoothed(rows[q].astype(float), faces, 4), F.tris(faces))
        nn *= np.sign((nn * (rows[q] - rows[q].mean(0))).sum())
        x = got[q] + nn * (0.5 * np.clip(folded, -0.012, 0.03) * (1 - hand))[:, None]
        worn = [(o[1], o[2][q]) for o in over if o[0] in ("low", "top")]
        x = clear(x, nn, worn, faces, 0.012)
        x = clear(x, nn, [(o[1], o[2][q]) for o in over if o[0] == "hand"], faces, 0.045)
        if fists[q] and not any(o[0] == "hand" for o in over):  # round this one the wool goes behind the fingers, and is over the sleeve again right after them
            fist, away = fists[q][0]
            x = before(x, fist, away)
            off = np.linalg.norm(x - fist - ((x - fist) @ away)[:, None] * away, axis=1)
            x += (clear(x, nn, worn, faces, 0.010) - x) * np.clip((off - 0.040) / 0.025, 0, 1)[:, None]
        got[q] = x
    return got


# --- the blanket on somebody who is on their feet --------------------------------------------------------

# Told apart from the one above, which is how it lies on those who sit. This one is a flat sheet and stays one: it is held up behind them, brought round
# both shoulders until its edges meet in a hand, and let go of. `slip`: how much further down one side of it is held, so that its hem hangs lower on the
# other. `off`: how far its middle is from the middle of their back.
FINE = 0.021
THROWN = {
    "a": dict(slip=0.13, off=0.05, high=0.94), "b": dict(slip=-0.10, off=-0.03, high=0.92), "c": dict(slip=0.0, off=0.07, high=0.86, slack=0.36), "d": dict(slip=0.11, off=-0.03, high=0.80),
    "e": dict(slip=-0.14, off=0.05, high=0.90), "g": dict(slip=0.10, off=-0.05, high=1.00), "j": dict(slip=-0.12, off=0.03, high=0.84),
}
SWEEP, SETTLES = 64, 70


def what_is_under(k, canon, b, rig, P, G, order):
    over = []
    for kind in ("low", "top"):
        f, m, _ = coarse(Wear(kind, canon, b).cut)  # half as fine will do to lie on, and is four times as quick
        over.append((kind, f, np.load(f"{WORK}/cloth/{k}_{kind}_worn.npz")["at"][order][:, :m], 0.008))
    neck = F.bare(b, "head")
    nco = neck.on(b.co)
    neck.keep([nco[f, 2].max() < b.head[b.at["head"], 2] + 0.05 * rig.s for f in neck.faces])
    nco, nw = neck.on(b.co), neck.on(b.w)
    over.append(("neck", neck.faces, np.array([rig.skin(nco, nw, (P[i], G[i])) for i in order], np.float32), 0.006))
    if WOOLS[k]["kind"] == "round":  # the hand that does not show is under it
        hand = F.bare(b, "hands")
        hco = hand.on(b.co)
        hand.keep([hco[f, 0].mean() > 0 for f in hand.faces])
        hco, hw = hand.on(b.co), hand.on(b.w)
        over.append(("hand", hand.faces, np.array([rig.skin(hco, hw, (P[i], G[i])) for i in order], np.float32), 0.008))
    return over


def form(low, top, hips, spine, s, many=40, step=0.03):
    """A smooth body to lie on, from under the arms to half way down the thighs, for one picture: wool goes over the small of the back and the seat and does not
    catch in them, nor on the edge of a jumper."""
    lo, hi = hips[2] - 0.44 * s, spine[2] + 0.14 * s
    z = np.arange(lo, hi, step)
    face = np.linspace(-math.pi, math.pi, many, endpoint=False)
    to = np.stack([np.sin(face), np.cos(face)], 1)
    d = (face[:, None] - face[None] + math.pi) % math.tau - math.pi
    c = np.where(np.abs(d) < 1.35, np.cos(d), np.nan)
    pts = np.concatenate([low, top])
    out = np.empty((len(z), many, 3))
    for i, h in enumerate(z):
        t = np.clip((h - hips[2]) / (spine[2] - hips[2]), 0, 1)
        mid = hips[:2] * (1 - t) + spine[:2] * t
        q = pts[np.abs(pts[:, 2] - h) < step * 0.8][:, :2] - mid
        far = np.maximum((q @ to.T).max(0), 0.05)
        far = np.nanmin(far[None] / c, 1)
        out[i] = np.concatenate([mid + to * far[:, None], np.full((many, 1), h)], 1)
    return out.reshape(-1, 3), [(i * many + j, (i + 1) * many + j, (i + 1) * many + (j + 1) % many, i * many + (j + 1) % many) for i in range(len(z) - 1) for j in range(many)]


def along(points_, n=400):
    """A smooth line through some points, told by its length: (how far along, where)."""
    p = np.array([2 * points_[0] - points_[1], *points_, 2 * points_[-1] - points_[-2]])
    t = np.linspace(0, len(points_) - 1.0001, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b_, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    x = 0.5 * (2 * b_ + (c - a) * f + (2 * a - 5 * b_ + 4 * c - d) * f ** 2 + (3 * b_ - a - 3 * c + d) * f ** 3)
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]), x


def throw(k, trial=None):
    """Every picture from when they stand to when they stop walking, and what it lay on."""
    how = dict(WOOLS[k], **dict(dict(stiff=0.25, firm=10, mass=0.55, rub=10, air=1.0, slack=0.28, keeps=0.27, pin=8.0), **THROWN[k], **(trial or {})))
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way, s = Q.Rig(b), Q.WAYS[k], b.tall / 1.83
    z = np.load(f"{WORK}/cloth/{k}_going.npz")
    P, G, part = z["P"], z["G"], ast.literal_eval(str(z["part"]))
    first, last = part["stand"][0][0] - 1, sum(part["wait"][0])
    order = np.concatenate([np.full(SETTLES, first), np.arange(first, last)])
    if "offers" in part:
        f, many = part["offers"][0]
        order = np.concatenate([order, np.arange(f, f + many)])
    if trial is not None:
        order = order[:int(how.get("frames", SETTLES))]
    over = what_is_under(k, canon, b, rig, P, G, order)
    knit = Wear("top", canon, b).w[:over[1][2].shape[1]]
    trunk, chest = (knit @ np.array([1.0 if any(q in x for q in arms) else 0.0 for x in b.names]) < 0.15 for arms in (("upperarm", "lowerarm", "hand", "clavicle"), ("upperarm", "lowerarm", "hand")))
    # As many rings in every picture as in the first.
    rings = [form(over[0][2][q], over[1][2][q][trunk], P[f][b.at["pelvis"]], P[f][b.at["pelvis"]] + unit(P[f][b.at["spine_03"]] - P[f][b.at["pelvis"]]) * 0.26 * s, s) for q, f in enumerate(order)]
    fewest = min(len(x) for x, _ in rings)
    over.append(("form", [f for f in rings[0][1] if max(f) < fewest], np.array([x[:fewest] for x, _ in rings], np.float32), 0.010))
    m, r = round(how["wide"] / FINE) + 1, round(how["high"] / FINE) + 1
    u, v = (q.ravel() for q in np.meshgrid(np.linspace(-how["wide"] / 2, how["wide"] / 2, m), np.linspace(0, how["high"], r)))
    faces = sheet(m, r)
    P0, G0, sp, off = P[first], G[first], b.at["spine_03"], how["off"]
    # Where its edge goes: behind the neck, over beside it, down the breast and into a hand; and from there it hangs.
    wool_ = over[1][2][0][chest]
    nape = P0[b.at["neck_01"]] + G0[b.at["neck_01"]] @ V(0, 0.012, -0.012)

    def most(on, way_, by):
        """Of what they have on, the place that is furthest out some way, and a little further."""
        q = wool_[on]
        return q[(q @ np.array(way_, float)).argmax()] + np.array(by, float)
    mid = most((np.abs(wool_[:, 0] - nape[0]) < 0.025) & (wool_[:, 1] > nape[1] + 0.015), (0, 0.35, 1), (0, 0.010, 0.010))
    breast = P0[sp] + G0[sp] @ V(0, -0.15 * s, 0.13 * s)
    ends, ug, lines = {}, {}, {}
    for x in (-1, 1):
        if how["kind"] == "loose":
            end = most((np.abs(wool_[:, 0] - nape[0] - x * 0.135 * s) < 0.02) & (np.abs(wool_[:, 2] - breast[2] + 0.02) < 0.025), (0, -1, 0), (0, -0.014, 0))
        else:
            end = grip(rig, P0, G0, "r")[0]
        beside = lambda d: np.abs(wool_[:, 0] - nape[0] - x * d * s) < 0.018
        top_ = most(beside(0.105) & (wool_[:, 1] > nape[1] - 0.12), (0, 0, 1), (0, 0, 0.012))
        fore = most(beside(0.095) & (np.abs(wool_[:, 2] - (top_[2] * 0.45 + end[2] * 0.55)) < 0.022), (0, -1, 0), (0, -0.014, 0))
        back = most(beside(0.060) & (wool_[:, 1] > nape[1]), (0, 0.35, 1), (0, 0.010, 0.010))
        long, at = along([mid, back, top_, fore, end])
        ug[x], ends[x] = long[-1], end
        d = np.diff(at, axis=0)
        yaw, up = np.unwrap(np.arctan2(-d[:, 1], d[:, 0] * x)), np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))
        lines[x] = (long[:-1], yaw, up, np.array([mid, back, top_, fore, end]))

    # There is more of it than there is of the way round, and that stands in folds from the shoulders down, no two alike.
    rng = np.random.default_rng(5 + ord(k))
    far = np.arange(-how["wide"], how["wide"], 0.004)
    a = rng.uniform(0, math.tau, 4)
    much = np.clip(1 + 0.9 * np.sin(far * 23 + a[0] + 1.2 * np.sin(far * 9 + a[1])) + 0.5 * np.sin(far * 41 + a[2]), 0.1, 3)
    much *= np.interp(np.abs(far), [0, 0.05, 0.12, 0.40, 0.6], [0.5, 0.8, 1.2, 1.2, 0.3])
    more = np.cumsum(much) * 0.004
    more -= np.interp(0, far, more)
    spare = {x: max(0.02, min(how["slack"] / 2, how["wide"] / 2 - 0.04 - off * x - ug[x])) for x in ug}
    ug_ = {x: ug[x] + spare[x] for x in ug}  # where on the sheet the hand has it
    scale = {x: spare[x] / abs(np.interp(x * ug_[x], far, more)) for x in ug}

    def taken(w, t):
        """Where along the way round each place of the edge is, when so much of the slack has been let into folds."""
        e = np.interp(w, far, more)
        return w - t * np.where(w > 0, np.minimum(e * scale[1], spare[1]), np.maximum(e * scale[-1], -spare[-1]))

    if trial is not None:
        print("ends", {x: (round(ug[x], 3), ends[x].round(2).tolist(), lines[x][3].round(2).tolist()) for x in ug}, flush=True)

    def edge(t, w):
        """How far it has been brought round: every place along the edge, from its middle, `w` metres of it."""
        w = taken(w, t)
        out = np.empty((len(w), 3))
        for x in (-1, 1):
            q = np.arange(0, how["wide"], 0.004)
            long, yaw, up, _ = lines[x]
            a, e = np.interp(q, long, yaw), np.interp(q, long, up)
            past = np.clip((q - long[-1]) / 0.05, 0, 1)
            a, e = a + (math.pi * 0.62 - a) * past, e + (-1.25 - e) * past  # past the hand it hangs, and a little outward
            a, e = a * t, e * t
            step = np.stack([np.cos(e) * np.cos(a) * x, -np.cos(e) * np.sin(a), np.sin(e)], 1) * 0.004
            at = mid + np.concatenate([np.zeros((1, 3)), np.cumsum(step, 0)])[:-1]
            on = (w >= 0) == (x > 0)
            out[on] = np.stack([np.interp(np.abs(w[on]), q, at[:, i]) for i in range(3)], 1)
        return out
    w = u - off
    line = np.zeros(len(u))  # how far down the sheet it is held, along that edge
    for x in (-1, 1):
        if how["slip"] * x > 0:
            line = np.where(w * x > 0, abs(how["slip"]) * Q_ease(np.abs(w) / ug_[x] * 1.15 - 0.15), line)
    # Held out behind them far enough to be clear of a bent back.
    back = np.concatenate([o[2][0] for o in over[:2]])
    back = back[(back[:, 2] < mid[2] - 0.04) & (back[:, 2] > mid[2] - 0.8)]
    out_ = max(0.75, ((back[:, 1] - mid[1]) / (mid[2] - back[:, 2])).max() + 0.20)
    lie = unit(V(0, out_, -1))
    flat = mid + V(0, 0.015, 0) + np.stack([w, np.zeros(len(u)), np.zeros(len(u))], 1) + v[:, None] * lie
    cut = np.stack([u, np.zeros(len(u)), -v], 1)
    held = (np.abs(v - line) < FINE * 0.75) * 1.0
    up_ = (v < line)[:, None]
    rows = np.empty((SWEEP + 8, len(u), 3), np.float32)
    for q in range(len(rows)):
        t = Q.ease(q / (SWEEP - 1))
        rows[q] = edge(t, w) + (v - line)[:, None] * np.where(up_, V(0, 0, 1), lie)
    rows[0] = rows[0] * 0 + flat - (line * 0)[:, None] * lie
    still = [(n_, f, np.repeat(x_[:1], len(rows), 0), t_) for n_, f, x_, t_ in over]
    soft = dict(mass=how["mass"], stiff=how["stiff"], firm=how["firm"], thick=0.006, air=how["air"])
    got = hang("wool", k + "_sweep", rows, faces, still, np.where(held > 0, np.where(np.abs(w) < 0.03 + np.where(w > 0, ug_[1], ug_[-1]), 1.0, 0.0), 0), len(rows), rub=3.0, quality=8, cut=cut, **soft)
    x0 = got[-1].astype(float)
    if trial is not None:
        np.save(f"{WORK}/tmp/{k}_sweep.npy", got)
    # And let go of: the hand has it, and it is kept a little where it lies behind the neck and beside it.
    held, who = np.zeros(len(u)), np.zeros(len(u), int)
    near = lambda c, d, size: np.exp(-((w - c) ** 2 + (v - d) ** 2) / size ** 2)
    held = np.maximum(held, 0.75 * np.exp(-((np.abs(w) / how["keeps"]) ** 6 + ((v - line) / 0.040) ** 2)))
    for x in (-1, 1):
        g_ = near(x * ug_[x], abs(how["slip"]) if how["slip"] * x > 0 else 0.0, 0.036)
        if how["kind"] == "loose":
            held = np.maximum(held, 0.30 * np.exp(-(((np.abs(w) - ug_[x] * 0.7) / (ug_[x] * 0.45)) ** 4 + (v / 0.05) ** 2)) * (w * x > 0))
        else:
            held = np.maximum(held, np.clip(g_ * 1.7, 0, 1))
            who[g_ > 0.15] = 1
    n = len(order)
    bone = [sp, b.at["hand_r"]]
    rows = np.empty((n, len(u), 3), np.float32)
    for q, f in enumerate(order):
        for i, j in enumerate(bone):
            on = who == i
            rows[q, on] = P[f][j] + (x0[on] - P0[j]) @ G0[j] @ G[f][j].T
    rows[0] = x0
    got = hang("wool", k + "_thrown", rows, faces, over, held, n, rub=how["rub"], quality=7, cut=cut, pin=how["pin"], **soft)
    if trial is not None:
        return got, over, faces
    # What the working out left rough is smoothed, and the folds that years in a heap have left are put in.
    more = 0.70 * np.maximum(folds(dict(how, kind="loose"), u, v, 7 + ord(k)), -0.006) * np.clip((v - 0.10) / 0.15, 0, 1)
    done = np.empty((n - SETTLES, len(u), 3), np.float32)
    for q in range(SETTLES, n):
        f = order[q]
        x = F.smoothed(got[q].astype(float), faces, 3, 0.5)
        nn = F.normals(F.smoothed(x, faces, 4), F.tris(faces))
        nn *= np.sign((nn * (x - P[f][sp])).sum())
        x = tucked(x + nn * more[:, None], nn, over, q, faces, rig, P[f], G[f], how["kind"])
        done[q - SETTLES] = x
    return done, order[SETTLES:], faces, (m, r, how["wide"], how["high"])


def tucked(x, nn, over, q, faces, rig, P, G, kind):
    """Clear of what is under it; and round a fist it goes behind the fingers, and is over the sleeve again right after them."""
    worn = [(o[1], o[2][q]) for o in over if o[0] in ("low", "top", "hand")]
    x = clear(x, nn, worn, faces, 0.011)
    if kind == "round":
        fist = grip(rig, P, G, "r")[0]
        away = unit((fist - P[rig.b.at["spine_03"]]) * (1, 1, 0.3))
        x = before(x, fist, away)
        off = np.linalg.norm(x - fist - ((x - fist) @ away)[:, None] * away, axis=1)
        x += (clear(x, nn, worn, faces, 0.010) - x) * np.clip((off - 0.040) / 0.025, 0, 1)[:, None]
    return x


def upright(k):
    """Puts the two together: as it lies on them when they sit, from wrap(), and as it hangs when they are up. While they rise the one becomes the other."""
    t0 = time.time()
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way = Q.Rig(b), Q.WAYS[k]
    z, w = np.load(f"{WORK}/cloth/{k}_going.npz"), np.load(f"{WORK}/cloth/{k}_wool_sat.npz")
    P, G, part, first, sp = z["P"], z["G"], ast.literal_eval(str(z["part"])), int(w["first"]), b.at["spine_03"]
    new, at, faces, (m, r, wide, high) = throw(k)
    m0, r0 = map(int, w["size"][:2])
    # The one from sitting, told by as many corners as the other.
    a, c = np.meshgrid(np.linspace(0, m0 - 1.001, m), np.linspace(0, r0 - 1.001, r))
    i, j, e, h = a.ravel().astype(int), c.ravel().astype(int), (a.ravel() % 1)[None, :, None], (c.ravel() % 1)[None, :, None]
    old = w["at"]
    got = (old[:, j * m0 + i] * (1 - e) + old[:, j * m0 + i + 1] * e) * (1 - h) + (old[:, (j + 1) * m0 + i] * (1 - e) + old[:, (j + 1) * m0 + i + 1] * e) * h
    got = got.astype(np.float32)
    got[at - first] = new
    f0, many = part["rise"][0]
    S0 = new[int(np.nonzero(at == part["stand"][0][0])[0][0])]
    g0 = part["stand"][0][0]
    under = what_is_under(k, canon, b, rig, P, G, np.arange(f0, f0 + many))
    for q in range(many):
        t = Q.ease((q / (many - 1) - 0.30) / 0.62)
        if t > 0:
            f = f0 + q
            x = got[f - first] * (1 - t) + t * (P[f][sp] + (S0 - P[g0][sp]) @ G[g0][sp] @ G[f][sp].T)
            nn = F.normals(F.smoothed(x.astype(float), faces, 4), F.tris(faces))
            nn *= np.sign((nn * (x - P[f][sp])).sum())
            got[f - first] = tucked(x.astype(float), nn, under, q, faces, rig, P[f], G[f], WOOLS[k]["kind"])
    np.savez(f"{WORK}/cloth/{k}_wool.npz", at=got, size=np.array([m, r, wide, high]), first=first)
    print(f"{k}: thrown round in {time.time() - t0:.0f} s", flush=True)


def Q_ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def wrap(k):
    t0 = time.time()
    how = WOOLS[k]
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way, s = Q.Rig(b), Q.WAYS[k], b.tall / 1.83
    z = np.load(f"{WORK}/cloth/{k}_going.npz")
    P, G, part = z["P"], z["G"], ast.literal_eval(str(z["part"]))
    first = part["stand"][0][0] - 1
    order = np.concatenate([np.full(FREE, first), np.arange(first, len(P))])
    n = len(order)
    over = []
    for kind in ("low", "top"):
        c = Wear(kind, canon, b).cut
        f, m, _ = coarse(c)  # half as fine will do to lie on, and is four times as quick
        over.append((kind, f, np.load(f"{WORK}/cloth/{k}_{kind}_worn.npz")["at"][order][:, :m], 0.008))
    top = over[1]
    neck = F.bare(b, "head")
    nco, nw = neck.on(b.co), neck.on(b.w)
    neck.keep([nco[f, 2].max() < b.head[b.at["head"], 2] + 0.05 * s for f in neck.faces])
    nco, nw = neck.on(b.co), neck.on(b.w)
    over.append(("neck", neck.faces, np.array([rig.skin(nco, nw, (P[i], G[i])) for i in order], np.float32), 0.006))
    if way.arms == "both":  # these two are both under it
        hand = F.bare(b, "hands")
        hco, hw = hand.on(b.co), hand.on(b.w)
        over.append(("hand", hand.faces, np.array([rig.skin(hco, hw, (P[i], G[i])) for i in order], np.float32), 0.006))
    y = way.ahead * s
    seat = [(x, yy, zz) for zz in (0.36, 0.456) for x, yy in ((-0.60, y - 0.19), (0.60, y - 0.19), (0.60, y + 0.21), (-0.60, y + 0.21))]
    box = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    over.append(("seat", box, np.repeat(np.array(seat, np.float32)[None], n, 0), 0.006))
    floor = [(-1.5, -1.5, 0), (1.5, -1.5, 0), (1.5, 1.5, 0), (-1.5, 1.5, 0)]
    over.append(("floor", [(0, 1, 2, 3)], np.repeat(np.array(floor, np.float32)[None], n, 0), 0.004))

    if how["kind"] == "over":
        m, r = 14, 27  # folded three times one way and four the other
        wide, high = 0.32, 0.64
    else:
        wide, high = how["wide"], how["high"]
        m, r = round(wide / CELL) + 1, round(high / CELL) + 1
    u, v = np.meshgrid(np.linspace(-wide / 2, wide / 2, m), np.linspace(0, high, r))
    u, v = u.ravel(), v.ravel()
    held = np.zeros(len(u))
    rows = np.zeros((n, len(u), 3), np.float32)
    P0, G0 = P[first], G[first]
    sp = b.at["spine_03"]
    if how["kind"] == "over":
        # Laid over the left forearm: a hand's breadth of it goes in between arm and body, the rest hangs outside.
        i = b.at["lowerarm_l"]
        a, w = P0[i], P0[b.at["hand_l"]]
        d = (w - a) / np.linalg.norm(w - a)
        mid = a + (w - a) * 0.50
        side = np.cross(d, Q.UP)
        side *= np.sign(side @ (mid - P0[sp])) / np.linalg.norm(side)
        up = np.cross(side, d)
        up *= np.sign(up[2])
        rad = 0.066 * s
        turn = np.clip((v - 0.085) / rad, -1.3, 1.2)
        more = np.maximum(0, v - 0.085 - 1.2 * rad)
        lie = mid + d * u[:, None] + (np.sin(turn) * rad)[:, None] * side + (np.cos(turn) * rad)[:, None] * up
        start = lie + (side * 0.35 - Q.UP * 0.94) * more[:, None]
        rows[:] = start
        near = v < 0.125
        held[near] = 0.95
        rest = (start[near] - P0[i]) @ G0[i]
        for q in range(n):
            rows[q, near] = P[order[q]][i] + rest @ G[order[q]][i].T
        move = dict(mass=0.7, stiff=5.0, firm=25)
    else:
        # What it lies on: the jumper, the trousers, the neck. Whatever is held out in front of an open one goes between its edges.
        cut = Wear("top", canon, b)
        arm = cut.w[:top[2].shape[1]] @ np.array([1.0 if ("lowerarm" in x or "hand" in x) else 0.0 for x in b.names])
        fists = []
        some_ = arm < (0.25 if how["kind"] == "loose" else 2.0)
        hip = P0[b.at["pelvis"], 2]
        for q in range(n):
            f = order[q]
            fist = None
            if how["kind"] == "round":
                fist = grip(rig, P[f], G[f], "r")[0]
            both = [fist] if way.arms != "both" else [fist, grip(rig, P[f], G[f], "l")[0]]
            fists.append([(h, unit((h - P[f][sp]) * (1, 1, 0.3))) for h in both if h is not None])
            nape = P[f][b.at["neck_01"]] + G[f][b.at["neck_01"]] @ V(0, 0.012, -0.01)
            sat = float(np.clip((hip - P[f][b.at["pelvis"], 2]) / 0.25, 0, 1)) ** 2
            rows[q] = drape(how, s, m, r, np.concatenate([top[2][q][some_], over[0][2][q], over[2][2][q]]), nape, fist, sat, 0.45, P[f][b.at["pelvis"], 1])
        rows[1:-1] = rows[1:-1] * 0.5 + (rows[:-2] + rows[2:]) * 0.25
        # What hangs comes after what carries it.
        soon = (1.0 - 0.80 * np.clip(v / 0.65, 0, 1) ** 0.8)[:, None]
        for q in range(1, n):
            rows[q] = rows[q - 1] + (rows[q] - rows[q - 1]) * soon
        up, faces = folds(how, u, v, 7 + ord(k)), sheet(m, r)
        for q in range(n):
            x = F.smoothed(rows[q].astype(float), faces, 2)
            nn = F.normals(x, F.tris(faces))
            nn *= np.sign((nn * (x - x.mean(0))).sum())
            x = x + nn * np.maximum(up, -0.006)[:, None]
            if how["kind"] == "round":  # the hand keeps what it has
                near = np.exp(-((np.abs(u) - (wide / 2 - 0.035)) ** 2 + (v - CELL) ** 2) / 0.04 ** 2)[:, None]
                x = x * (1 - near) + rows[q] * near
            rows[q] = clear(x, nn, [(over[1][1], over[1][2][q]), (over[0][1], over[0][2][q])], faces, 0.012) if q >= FREE - 2 else x
        rows = lies_on(k, how, rows, faces, over, u, v, up, fists)
    if how["kind"] == "over":
        rows = hang("wool", k + "_round", rows, sheet(m, r), over, held, n, thick=0.007, rub=14.0, quality=10, air=1.5, **move)
    np.savez(f"{WORK}/cloth/{k}_wool{'_sat' if k in THROWN else ''}.npz", at=rows[FREE:], size=np.array([m, r, wide, high]), first=first)
    print(f"{k}: wrapped in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    for d in ("tmp", "cloth"):
        os.makedirs(f"{WORK}/{d}", exist_ok=True)
    if len(a) == 1 or {"wear", "low", "top"} & set(a):
        dress(a[0], [x for x in ("low", "top") if x in a] or ("low", "top"))
    if len(a) == 1 or {"worn", "low", "top"} & set(a):
        finish(a[0])
    if (len(a) == 1 or "wool" in a) and a[0] in WOOLS:
        wrap(a[0])
        if a[0] in THROWN:
            upright(a[0])
