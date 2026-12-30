"""The clothes of the Forty, and the blanket each has round them, as they hang while somebody stands, walks, sits down and gets up again.

FOLK_WORK=<folder> blender -b -P folk_cloth.py -- a [wear | low | top] [wool]
Each is worked out once, at thirty pictures a second, over one long piece of going about; folk_pack.py takes what the game wants out of that.
"""
import os
import sys
import time

import bpy
import numpy as np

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
    path = f"{WORK}/tmp/{tag}_{ob.name}.pc2"
    points(path, rows)
    m = ob.modifiers.new("goes", "MESH_CACHE")
    m.cache_format, m.filepath, m.interpolation, m.frame_start = "PC2", path, "NONE", 1
    return path


def hang(name, tag, rows, faces, over, held, frames, mass=0.3, stiff=1.0, firm=15.0, loose=0.0, tighter=None, thick=0.004, rub=8.0, own=True, quality=8, air=1.0, folded=None):
    """Let cloth hang. `rows`: where each corner would be, picture by picture, if it were stuck to the body: only the corners that are `held` (0 to 1)
    keep to that. `over`: [(name, faces, its places picture by picture, how thick)]. `loose`: how much more cloth there is than body; `tighter`: where
    (0 to 1) there is less. Gives back every corner in every picture."""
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
    m = ob.modifiers.new("cloth", "CLOTH")
    c, h = m.settings, m.collision_settings
    c.quality, c.mass, c.air_damping = quality, mass, air
    c.tension_stiffness = c.compression_stiffness = firm
    c.shear_stiffness, c.bending_stiffness, c.bending_model = firm / 3, stiff, "ANGULAR"
    c.tension_damping = c.compression_damping = c.shear_damping = 6
    c.bending_damping = 0.5
    c.vertex_group_mass, c.pin_stiffness = "held", 1.0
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


LONG_JOHNS = "bdj"  # these stayed in what they slept in; the rest have trousers over it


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
            ease += np.interp(z, [0.05, 0.25, 0.42, 0.55], [0.002, 0.007, 0.006, 0.003] if b.k in LONG_JOHNS else [0.020, 0.016, 0.010, 0.004]) * s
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
        rows = np.array([rig.skin(g.co, g.w, p) for p in posed], np.float32)
        how = dict(mass=0.30, stiff=1.6, firm=16, loose=0.045) if kind == "top" else dict(mass=0.32, stiff=2.2, firm=18, loose=0.04)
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
            got[kind] = hang(kind, k, rows, g.cut.faces, touch, g.held, n, tighter=g.tight, rub=2.0, own=False, quality=6, **how)
        over.append((kind, g.cut.faces, None, 0.004, g.co))
        got[kind] = np.savez(f"{WORK}/cloth/{k}_{kind}.npz", at=got[kind], stuck=rows[part["hang"][0][0]:part["hang"][0][0] + 1])
    print(f"{k}: dressed in {time.time() - t0:.0f} s, {n} pictures", flush=True)


# --- the blanket ----------------------------------------------------------------------------------------

WIDE, HIGH, CELL = 1.95, 1.30, 0.025
FREE = 64  # pictures in which somebody stands still while it is put round them
# What each does with theirs. `high`: how much of it hangs, if they have folded it first. `grip`: how far from its middle an edge is taken hold of. `slip`: it has gone to one side, and down.
WOOLS = {
    "a": dict(kind="round", grip=0.42), "b": dict(kind="round", grip=0.47), "c": dict(kind="loose", slip=0.10, high=0.65), "d": dict(kind="round", grip=0.40, slip=-0.05, high=0.65),
    "e": dict(kind="round", grip=0.44, slip=0.12, high=0.875), "f": dict(kind="over"), "g": dict(kind="round", grip=0.45), "h": dict(kind="over"), "j": dict(kind="round", grip=0.36, high=0.65),
}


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


def wrap(k):
    t0 = time.time()
    how = WOOLS[k]
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, way, s = Q.Rig(b), Q.WAYS[k], b.tall / 1.83
    z = np.load(f"{WORK}/cloth/{k}_going.npz")
    P, G, part = z["P"], z["G"], eval(str(z["part"]))
    first = part["stand"][0][0] - 1
    order = np.concatenate([np.full(FREE, first), np.arange(first, len(P))])
    n = len(order)
    over = []
    for kind in ("low", "top"):
        c = Wear(kind, canon, b).cut
        over.append((kind, c.faces, np.load(f"{WORK}/cloth/{k}_{kind}.npz")["at"][order], 0.007))
    top = over[1]
    neck = F.bare(b, "head")
    nco, nw = neck.on(b.co), neck.on(b.w)
    neck.keep([nco[f, 2].max() < b.head[b.at["head"], 2] + 0.05 * s for f in neck.faces])
    nco, nw = neck.on(b.co), neck.on(b.w)
    over.append(("neck", neck.faces, np.array([rig.skin(nco, nw, (P[i], G[i])) for i in order], np.float32), 0.006))
    y = way.ahead * s
    seat = [(x, yy, zz) for zz in (0.36, 0.430) for x, yy in ((-0.30, y - 0.19), (0.30, y - 0.19), (0.30, y + 0.21), (-0.30, y + 0.21))]
    box = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    over.append(("seat", box, np.repeat(np.array(seat, np.float32)[None], n, 0), 0.006))
    floor = [(-1.5, -1.5, 0), (1.5, -1.5, 0), (1.5, 1.5, 0), (-1.5, 1.5, 0)]
    over.append(("floor", [(0, 1, 2, 3)], np.repeat(np.array(floor, np.float32)[None], n, 0), 0.004))

    if how["kind"] == "over":
        m, r = 14, 27  # folded three times one way and four the other
        wide, high = 0.32, 0.64
    else:
        m, r = round(WIDE / CELL) + 1, round(HIGH / CELL) + 1
        wide, high = WIDE, HIGH
    if "high" in how:  # folded along its length, like a shawl
        high = how["high"]
        r = round(high / CELL) + 1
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
        slip = how.get("slip", 0.0)
        at0 = top[2][0]
        shoulder = P0[b.at["upperarm_l"]][2] * 0.5 + P0[b.at["upperarm_r"]][2] * 0.5
        gap = how["kind"] == "loose"
        rx, ry = (0.41, 0.40) if gap else (0.335, 0.335)
        ang = u / (rx * 1.0)
        out_ = 1 + 0.10 * u / wide * (0 if gap else 1)
        mid = V(0, P0[sp][1] - 0.075 * s, 0)
        start = np.stack([np.sin(ang) * rx * out_, np.cos(ang) * ry * out_, shoulder + 0.075 * s - v], 1) + mid
        start[:, 2] = np.maximum(start[:, 2], 0.012)
        rows[:] = start

        def hold(near, target, much, late=0, over_=34):
            """These corners go where `target` says, a list of places for each picture, and stay there."""
            held[near] = np.maximum(held[near], much)
            for q in range(n):
                t = Q.ease((q - late) / over_)
                rows[q, near] = start[near] * (1 - t) + target(order[q]) * t
        # At the nape, on the wool of the jumper, and so far to the side as it has slipped.
        back = at0[np.argmax(at0[:, 2] * 1.0 + at0[:, 1] * 0.8 - np.abs(at0[:, 0]) * 1.5)]
        line = lambda q: np.stack([q * 0.92, 0.012 - 0.9 * np.maximum(0, np.abs(q) - 0.045), -0.10 * np.abs(q)], 1)
        near = (np.abs(u) < 0.115) & (v < CELL * 1.5)
        spot = back + line(u[near]) + V(slip * 0.6, 0.012, 0.004 - abs(slip) * 0.35) + np.outer(v[near], V(0, 0.35, -0.9))
        rest = (spot - P0[sp]) @ G0[sp]
        hold(near, lambda f: P[f][sp] + rest @ G[f][sp].T, 0.9)
        if how["kind"] == "round":
            both = way.arms == "both"
            for x in (1, -1):
                hand = ("l" if x > 0 else "r") if both else "r"
                g = how["grip"] * x - slip * 0.5
                near = (np.abs(u - g) < CELL * 1.6) & (v < CELL * 2.6)
                du, dv = u[near] - g, v[near] - CELL

                def at(f, near=near, du=du, dv=dv, hand=hand, x=x):
                    c, fing, little, palm = grip(rig, P[f], G[f], hand)
                    return c + np.outer(du * 0.45 * (-1 if hand == "l" else 1) * (1 if both else x * -1), fing) + np.outer(dv, little) + palm * (0.0 if both else 0.007 * x)
                hold(near, at, 1.0, 0 if x > 0 else 4)
        else:
            # Up beside the neck, over, and down the front of either side: the wool of the jumper says where that is.
            for x in (1, -1):
                away = 0.105 + (0.035 if x * slip > 0 else 0.0)
                strip = at0[np.abs(at0[:, 0] - x * away * s) < 0.02]
                top_ = strip[np.argmax(strip[:, 2])]
                low_ = strip[np.abs(strip[:, 2] - top_[2] + 0.13 * s) < 0.02]
                front = low_[np.argmin(low_[:, 1])]
                one = np.linalg.norm(top_ - back) * 1.04
                two = one + np.linalg.norm(front - top_) * 1.10
                for d, spot_, much in ((one, top_ + V(0, 0, 0.014), 0.8), (two, front + V(0, -0.016, 0), 0.6)):
                    near = (np.abs(u - d * x) < CELL * 1.1) & (v < CELL * 2.6)
                    along = V(0, -0.75, 0.1) if d == one else V(0, -0.1, -0.9)
                    out__ = V(0.85 * x, 0, -0.30) if d == one else V(0.9 * x, 0.15, 0)
                    spot = spot_ + np.outer((u[near] - d * x) * x, along) + np.outer(v[near], out__)
                    rest = (spot - P0[sp]) @ G0[sp]
                    hold(near, lambda f, rest=rest: P[f][sp] + rest @ G[f][sp].T, much)
        move = dict(mass=0.6 if gap else 0.42, stiff=4.0 if gap else 2.6, firm=22)
    got = hang("wool", k + "_round", rows, sheet(m, r), over, held, n, thick=0.007, rub=14.0, quality=10, air=1.5, **move)
    np.savez(f"{WORK}/cloth/{k}_wool.npz", at=got[FREE:], size=np.array([m, r, wide, high]), first=first)
    print(f"{k}: wrapped in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    for d in ("tmp", "cloth"):
        os.makedirs(f"{WORK}/{d}", exist_ok=True)
    if len(a) == 1 or {"wear", "low", "top"} & set(a):
        dress(a[0], [x for x in ("low", "top") if x in a] or ("low", "top"))
    if (len(a) == 1 or "wool" in a) and a[0] in WOOLS:
        wrap(a[0])
