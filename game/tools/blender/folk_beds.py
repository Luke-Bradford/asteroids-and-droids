"""Those of the Forty who are still asleep, as somebody going by would see them: a blanket over whoever it is, let fall on them as cloth, the back of a head,
a hand. And beds with nobody in them: the blanket thrown back as they left it.

FOLK_WORK=<folder> blender -b -P folk_beds.py -- lies0 .. empty0 ..     each to beds/<name>.npz;    -- pack     all of them to covers.folk

A bed here lies along y, feet at nought; its open side is +x and there is a wall at -x.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk_cloth as K  # noqa: E402
import folk_cut as F  # noqa: E402
import folk_hair as H  # noqa: E402
import folk_pack as W  # noqa: E402
import folk_pose as Q  # noqa: E402
import folk_small as S  # noqa: E402

V = Q.V
WORK = F.WORK
LONG, HALF, RAIL, WALL, FOOT = 1.86, 0.40, 0.445, -0.43, -0.045
SPARE, WAVES, LIGHTLY = 1.17, 0.37, 0.45  # how much longer a blanket is than what it covers; how it is held out before it falls; and how hard its top edge is kept where it was put
UNDER_CHIN = dict(hand_r=V(0.02, -0.21, -0.03), point_r=V(0.35, -0.8, 0.5), palm_r=V(1, 0.4, 0), elbow_r=V(-0.15, 0.1, -1), curl_r=V(25, 35, 25), hand_l=V(0.05, -0.22, -0.07), point_l=V(-0.35, -0.8, 0.5), palm_l=V(-1, 0.4, 0), elbow_l=V(0.15, 0.1, -1), curl_l=V(25, 35, 25))
ON_BELLY = dict(hand_r=V(0.05, -0.16, -0.34), point_r=V(0.9, -0.2, -0.1), palm_r=V(0, 1, 0), elbow_r=V(-0.8, 0.2, -1), curl_r=V(12, 18, 12), hand_l=V(-0.03, -0.15, -0.26), point_l=V(-0.9, -0.2, -0.1), palm_l=V(0, 1, 0), elbow_l=V(0.8, 0.2, -1), curl_l=V(12, 18, 12))
# Who lies how: which body and hair; how far over on their side (nought on their back, 90 facing the open side, -90 facing the wall); knees, how far drawn up
# (degrees at the hip, at the knee); the hands; how far up the blanket comes, from the crown down; what of them is out of it.
LIES = {
    "lies0": ("c", "thick", 0, -26, (12, 24), ON_BELLY, 0.31, ()),                   # on his back, a little toward the wall, legs out straight
    "lies1": ("b", "low", 0, -52, (50, 78), UNDER_CHIN, 0.29, ()),                    # face to the wall, thin, grey hair
    "lies2": ("g", "back", 0, 8, (50, 100), ON_BELLY, 0.34, ("hand_l",)),               # on his back, too long for the bed, an arm over
    "lies3": ("f", "nap", 1, -34, (46, 92), ON_BELLY, 0.29, ()),                     # on her back, broad, in a cap, her knees fallen to the wall
    "lies4": ("e", "thin", 0, -140, (18, 40), UNDER_CHIN, 0.32, ()),                 # nearly on his face
    "lies5": ("h", "high", 0, -56, (68, 100), UNDER_CHIN, 0.31, ()),                 # curled up small
}
# The one by the stools, when she is about to wake: on her back, and her hand has come out to the edge of the bed. Knuckles up, fingers over the rail.
WAKES = "lies6"
LIES[WAKES] = ("b", "low", 0, 14, (36, 70), ON_BELLY, 0.27, ("hand_l", "edge"))
EMPTY = {"empty0": dict(to=V(-0.10, 0.45), much=0.95), "empty1": dict(to=V(-0.38, 1.05), much=0.72), "empty2": dict(to=V(0.05, 0.10), much=0.88)}


def laid(k, over, knees, arms, out):
    """The bones of somebody lying down, their feet at nought, not lower than the bed."""
    canon, b = F.Body(F.CANON), F.Body(k)
    rig, s = Q.Rig(b), b.tall / 1.83
    p = Q.but(Q.STAND, spine=V(10, 0, 0), chest=V(9, 0, 0), neck=V(2 if abs(over) > 40 else 8, 0, 0), head=V(-2 if abs(over) > 40 else 4, 0, 0), sink=V(0.01, 0, 0))
    p = Q.but(p, **arms)
    if "hand_l" in out:
        # That arm lies along them, on top of the blanket.
        p = Q.but(p, hand_l=V(0.10, -0.20, -0.36), point_l=V(-0.5, -0.45, -0.75), palm_l=V(-0.35, 0.95, 0.1), elbow_l=V(1, 0.1, -0.5), curl_l=V(14, 22, 15))
    if "edge" in out:
        p = Q.but(p, hand_l=V(0.60, -0.115, -0.165), point_l=V(0.95, 0.12, -0.30), palm_l=V(0.12, 1, 0.05), elbow_l=V(0.5, 0.6, -0.4), curl_l=V(34, 42, 22), thumb_l=V(4, 8, 8))
    if abs(over) < 40:  # nobody's face is turned up to a lamp
        p = Q.but(p, head=V(-2, 0, -58), spine=V(1, 0, 0), chest=V(0, 0, 0), neck=V(3, 0, 0))  # flat, but for the pillow
    P, G = rig.pose(p)
    # The legs by themselves: so far forward at the hip, so far back at the knee, the lower one a little less than the upper.
    for x, more in (("l", 1.0), ("r", 0.82)):
        t, c, f, ball = (b.at[f"{n}_{x}"] for n in ("thigh", "calf", "foot", "ball"))
        a = Q.turn(V(1, 0, 0), -knees[0] * more)
        if abs(over) > 40 and (x == "l") == (over < 0):  # whoever lies on their side has the upper leg down on the lower one
            a = a @ Q.turn(V(0, 1, 0), 15 if x == "l" else -15)
        G[t] = a
        P[c] = P[t] + a @ (b.head[c] - b.head[t])
        a = a @ Q.turn(V(1, 0, 0), knees[1] * more)
        G[c] = a
        P[f] = P[c] + a @ (b.head[f] - b.head[c])
        a = a @ Q.turn(V(1, 0, 0), 32)
        G[f] = G[ball] = a
        P[ball] = P[f] + a @ (b.head[ball] - b.head[f])
    lie = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    lie = Q.turn(V(0, 1, 0), over) @ lie
    P, G = P @ lie.T, np.array([lie @ g for g in G])
    skin = F._skin(b)
    co, w = skin.on(b.co), skin.on(b.w)
    q = rig.skin(co, w, (P, G))
    top = q[:, 1].max()
    move = V(-0.03 - (q[:, 0].min() + q[:, 0].max()) / 2, LONG - 0.05 - top, -np.percentile(q[w[:, [i for i, x in enumerate(b.names) if any(y in x for y in ("hand", "arm_", "index", "middle", "ring", "pinky", "thumb"))]].sum(1) < 0.5, 2], 2.5))
    if abs(over) < 40 and "edge" not in out:
        move[0] += -0.02 - (P[b.at["head"]][0] + move[0])
    if abs(over) > 40:  # so far from the wall that the head can be seen past the shoulder
        move[0] += np.clip(0.04 - (P[b.at["head"]][0] + move[0]), 0, 0.36 - (q[:, 0].max() + move[0]))
    if "edge" in out:  # as near the edge as lets that hand go over it
        move[0] += 0.06
    # The head is on the pillow, and the neck goes up to it; on their side it is higher, level with the back.
    head = [b.at["head"]]
    P = P + move
    hq = rig.skin(co, w, (P, G))
    hd = w[:, b.at["head"]] > 0.6
    up = (0.100 if abs(over) > 40 else 0.055) - np.percentile(hq[hd, 2], 3)
    P[head] += V(0, 0, up)
    return canon, b, rig, P, G, skin, co, w


def bed(o):
    """What cloth lies on besides whoever it is: the bed, its rail and the wall."""
    sides = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    block = lambda x0, x1, y0, y1, z0, z1: np.array([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], np.float32)
    o.append(("slab", sides, block(WALL - 0.02, RAIL, -0.12, LONG + 0.05, -0.12, 0.0), 0.006))
    o.append(("wall", sides, block(WALL - 0.12, WALL, -0.6, 2.6, -0.5, 1.6), 0.006))
    o.append(("foot", sides, block(-1.0, 0.6, -0.14, FOOT, -0.5, 1.6), 0.006))
    pillow = []
    for j in range(7):
        for i in range(9):
            u, v = i / 8 * 2 - 1, j / 6 * 2 - 1
            pillow.append((u * 0.25, 1.70 + v * 0.14, 0.066 * (1 - max(abs(u), abs(v)) ** 6)))
    o.append(("pillow", K.sheet(9, 7), np.array(pillow, np.float32), 0.004))
    return o


def grid():
    m, r = round(K.HIGH / K.CELL) + 1, round(K.WIDE / K.CELL) + 1
    u, v = np.meshgrid(np.linspace(0, K.HIGH, m), np.linspace(0, K.WIDE, r))
    return m, r, u.ravel(), v.ravel()


def within(x, y, z):
    """What of a blanket would go through the wall or the foot of the bed stands up along it, and comes down by itself."""
    a, b = np.maximum(0, WALL + 0.018 - x), np.maximum(0, FOOT + 0.018 - y)
    return np.stack([np.maximum(x, WALL + 0.018 + 0.06 * b), np.maximum(y, FOOT + 0.018 + 0.06 * a), z + a + b], 1)


def asleep(name):
    k, hair, look, over, knees, arms, down, out = LIES[name]
    canon, b, rig, P, G, skin, co, w = laid(k, over, knees, arms, out)
    body = rig.skin(co, w, (P, G))
    n = 170
    m, r, u, v = grid()
    keep = [True] * len(skin.faces)
    if "hand_l" in out and "edge" not in out:
        # The arm that is out is not under it.
        arm = skin.on(b.holds("lowerarm_l"))
        keep = [arm[f].max() < 0.5 for f in skin.faces]
    f, q = K.some(skin.faces, body[None], np.ones(len(body), bool)) if all(keep) else ([p for p, z in zip(skin.faces, keep) if z], body[None])
    o = bed([("body", f, body.astype(np.float32), 0.014)])
    # A foot in thick socks is something round, or the cloth would find its way between the toes.
    for x_ in "lr":
        q_ = rig.skin(b.co, b.w, (P, G))[(b.holds(f"foot_{x_}") > 0.5) & np.isin(np.arange(len(b.co)), b.group["body"])]
        mid = q_.mean(0)
        a_, _, c_ = np.linalg.svd(q_ - mid, full_matrices=False)
        half = np.abs((q_ - mid) @ c_.T).max(0) * V(1.0, 1.06, 1.12) + 0.005
        g_ = [(math.cos(i / 16 * math.tau) * math.cos(j / 8 * math.pi - math.pi / 2), math.sin(i / 16 * math.tau) * math.cos(j / 8 * math.pi - math.pi / 2), math.sin(j / 8 * math.pi - math.pi / 2)) for j in range(9) for i in range(17)]
        ball = np.array(g_) * half @ c_ + mid
        ball[:, 2] = np.maximum(ball[:, 2], 0.004)
        fs = K.sheet(17, 9)
        if (F.normals(ball, fs) * (ball - mid)).sum() < 0:
            fs = [p[::-1] for p in fs]
        o.append((f"foot_{x_}", fs, ball.astype(np.float32), 0.008))
    top = body[:, 1].max() - down
    # Held out flat above them, let down, and drawn in to the neck a little.
    rng = np.random.default_rng(len(name) * 7 + int(name[-1]))
    x = RAIL + 0.13 + rng.uniform(-0.05, 0.05) - u
    if "edge" in out:  # it has gone over toward the wall, and stops short of her wrist
        x = 0.29 - u
    y = top - v * (top + 0.015) / K.WIDE
    skew = rng.uniform(-0.05, 0.05)
    rows = np.zeros((n, len(u), 3), np.float32)
    # Pulled up round them before they slept: its top edge is brought to where it was put, and is hardly held there.
    held = np.zeros(len(u))
    pins = []
    # The last is where it is tucked in under the mattress.
    for row, much in ((0, LIGHTLY), (r - 2, 1.0), (r - 1, 1.0)):
        on = np.nonzero((np.abs(v - row * K.CELL) < 1e-6) & (x < RAIL - 0.03))[0]
        yy = y[on[0]]
        by = body[np.abs(body[:, 1] - yy - 0.10) < 0.03]  # in to the neck, and not up over the shoulder like a hoop
        by = by if row < r - 3 else V(0, 0, -1)[None]
        xs = np.maximum(x[on], WALL + 0.02)
        z = np.array([max(0.012, (by[:, 2] - 1.5 * np.maximum(0, np.abs(by[:, 0] - q) - 0.02)).max() + 0.022) for q in xs])
        # So much of it goes up and over them that it reaches less far across.
        run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(z)))])
        flat = np.interp(np.arange(len(on)) * K.CELL, run, np.arange(len(on)))
        i = np.floor(flat).astype(int).clip(0, len(on) - 2)
        f_ = (flat - i)[:, None]
        path_ = np.stack([xs, np.full(len(xs), yy), z], 1)
        path_ = path_[i] * (1 - f_) + path_[i + 1] * f_
        pins.append((on, path_))
        held[on] = np.where((xs > by[:, 0].min() - 0.02) | (row > 0), much, 0.0)  # nothing holds it up between them and the wall
    # What there is too much of stands in waves over them to begin with.
    wave = WAVES / math.pi * math.sqrt(SPARE - 1)
    for t in range(n):
        a = Q.ease(t / 44)
        z = 0.56 * (1 - a)
        rows[t] = within(x + skew * (v - 1), y, np.full(len(u), z + 0.07) + 0.005 * np.sin(u * 11 + v * 5) + wave * np.sin(y * math.tau / WAVES + u * 1.5))
        for on, path_ in pins:
            rows[t, on] = rows[0, on] * (1 - a) + path_ * a
    # There is more of it than there is of the bed, or it would lie from the shoulder to the hip like a board, and never go down to the waist between them.
    long = np.stack([u, np.zeros(len(u)), -v * (top + 0.015) / K.WIDE * SPARE], 1)
    how = dict(mass=0.55, stiff=0.9, firm=14, thick=0.007, rub=35.0, quality=9, air=1.5, cut=long)
    got = K.hang("wool", name, rows, K.sheet(m, r), [(a_, f_, np.repeat(np.asarray(c_, np.float32)[None], n, 0), t_) for a_, f_, c_, t_ in o], held, n, **how)
    np.savez(f"{WORK}/beds/{name}.npz", at=got[-1], size=np.array([m, r]), P=P, G=G)
    print(f"{name}: laid, {body.min(0).round(2)} {body.max(0).round(2)}, cloth {got[-1].min(0).round(2)} {got[-1].max(0).round(2)}", flush=True)


def left(name):
    """Whoever it was sat up, pushed it off them, and got up."""
    how = EMPTY[name]
    m, r, u, v = grid()
    n = 170
    o = bed([])
    x, y = RAIL + 0.10 - u, LONG - 0.12 - v * 0.90
    rng = np.random.default_rng(int(name[-1]) + 3)
    start = within(x, y, 0.03 + 0.012 * np.sin(u * 13 + v * 7) + 0.010 * np.sin(v * 17 - u * 5))
    rows = np.repeat(start[None], n, 0).astype(np.float32)
    # Taken hold of at the open side near the top, lifted, and thrown over toward the wall and the feet.
    a = np.hypot(u - 0.10, v - 0.16)
    near = a < 0.09
    held = np.where(near, 1.0, 0.0)
    # It is still tucked in at the foot, and lies against the wall.
    tucked = np.where((v > K.WIDE - K.CELL * 1.5) & (x < RAIL - 0.03), 1.0, np.where((x < WALL + 0.05) & (v > 0.9), 0.2, 0.0))
    to = V(how["to"][0], how["to"][1], 0.10)
    c = start[near].mean(0)
    for t in range(n):
        g = Q.ease((t - 12) / 62) * how["much"]
        mid = c * (1 - g) + to * g + V(0, 0, 0.42 * math.sin(math.pi * min(1, g)))
        turn = Q.turn(V(1, 0.6, 0), 150 * g)
        rows[t, near] = mid + (start[near] - c) @ turn.T * 0.8
    free = 92
    first = K.hang("wool", name, rows[:free], K.sheet(m, r), [(a_, f_, np.repeat(np.asarray(c_, np.float32)[None], free, 0), t_) for a_, f_, c_, t_ in o], np.maximum(held, tucked), free, mass=0.50, stiff=2.0, firm=20, thick=0.007, rub=35.0, quality=9, air=1.5)
    n2 = 60
    rest = np.repeat(first[-1:], n2, 0)
    got = K.hang("wool", name, rest, K.sheet(m, r), [(a_, f_, np.repeat(np.asarray(c_, np.float32)[None], n2, 0), t_) for a_, f_, c_, t_ in o], tucked, n2, mass=0.50, stiff=2.0, firm=20, thick=0.007, rub=35.0, quality=9, air=2.0)
    np.savez(f"{WORK}/beds/{name}.npz", at=got[-1], size=np.array([m, r]))
    print(f"{name}: left, cloth {got[-1].min(0).round(2)} {got[-1].max(0).round(2)}", flush=True)


def finer(a, m, r):
    """Twice as many corners each way, on a curve through the old ones."""
    g = a.reshape(r, m, 3)

    def one(g):
        p = np.concatenate([g[:1] * 2 - g[1:2], g, g[-1:] * 2 - g[-2:-1]])
        mid = (-p[:-3] + 9 * p[1:-2] + 9 * p[2:-1] - p[3:]) / 16
        out = np.empty((len(g) * 2 - 1, *g.shape[1:]))
        out[::2], out[1::2] = g, mid
        return out
    return one(one(g).swapaxes(0, 1)).swapaxes(0, 1)


def over_rail(x, up=0.056):
    """The bed's rail stands a hand's breadth proud of it, and what hangs out of the bed goes over that: so far up, and so far out."""
    t = np.clip((x[:, 0] - 0.33) / 0.095, 0, 1)
    t = t * t * (3 - 2 * t)
    return x + t[:, None] * V(0.024, 0, up)


def pack():
    book, more = W.Book(), dict(names=[])
    for name in [*LIES, *EMPTY]:
        path = f"{WORK}/beds/{name}.npz"
        if not os.path.exists(path):
            continue
        z = np.load(path)
        m, r = map(int, z["size"])
        x = F.smoothed(z["at"].astype(float), K.sheet(m, r), 3, 0.5)
        g = finer(x, m, r)
        r2, m2 = g.shape[:2]
        co = over_rail(g.reshape(-1, 3))
        faces = K.sheet(m2, r2)
        t = F.tris(faces)
        n = F.normals(co, t)
        n = n if n[:, 2].sum() > 0 else -n
        wind = F.normals(co, t)[:, 2].sum() > 0
        t = t if wind else t[:, ::-1]
        u, v = np.meshgrid(np.linspace(0, K.HIGH, m2), np.linspace(0, K.WIDE, r2))
        u, v = u.ravel(), v.ravel()
        N = len(co)
        half = lambda q: F.tris([(j * m2 + i, j * m2 + min(i + q, m2 - 1), min(j + q, r2 - 1) * m2 + min(i + q, m2 - 1), min(j + q, r2 - 1) * m2 + i) for j in range(0, r2 - 1, q) for i in range(0, m2 - 1, q)])
        lv = [t] + [half(q) if wind else half(q)[:, ::-1] for q in (2, 4, 8)]
        rim = np.array(list(range(m2)) + [j * m2 + m2 - 1 for j in range(1, r2)] + [(r2 - 1) * m2 + i for i in range(m2 - 2, -1, -1)] + [j * m2 for j in range(r2 - 2, -1, -1)])
        q = len(rim)
        th = 0.0035
        C = np.concatenate([co + n * th, co - n * th, co[rim] + n[rim] * th, co[rim] - n[rim] * th])
        outw = S.unit(co[rim] - (np.roll(co[rim], 3, 0) + np.roll(co[rim], -3, 0)) / 2 + n[rim] * 1e-4)
        NN = np.concatenate([n, -n, n[rim], -n[rim]])
        band = F.tris([(2 * N + i, 2 * N + i + 1, 2 * N + q + i + 1, 2 * N + q + i) for i in range(q - 1)])
        lv = [np.concatenate([a, a[:, ::-1] + N] + ([band] if i < 2 else [])) for i, a in enumerate(lv)]
        # Round its own middle, as the shader expects: u the long way.
        uv0 = np.stack([v, u], 1)
        uv = np.concatenate([uv0, uv0, np.stack([np.arange(q) * K.CELL / 2, np.zeros(q)], 1), np.stack([np.arange(q) * K.CELL / 2, np.full(q, 0.007)], 1)])
        ed = np.minimum(np.minimum(u, K.HIGH - u), np.minimum(v, K.WIDE - v))
        ed = np.concatenate([ed, ed, np.zeros(2 * q)])
        spots = [(0.30, 0.55, 0.11, 0.2), (0.77, 0.30, 0.14, -0.2), (0.55, 0.80, 0.09, 0.6), (0.17, 0.25, 0.10, 0.0)]
        me, idx = np.full((len(C), 2), 9.0), np.zeros(len(C), int)
        for i, (a, bb, size, rot) in enumerate(spots):
            du, dv = uv0[:, 0] - a * K.WIDE, uv0[:, 1] - bb * K.HIGH
            on = np.nonzero(np.maximum(np.abs(du), np.abs(dv)) < size * 1.0)[0]
            for o in (0, N):
                me[on + o] = np.stack([(du * math.cos(rot) + dv * math.sin(rot)) / size, (dv * math.cos(rot) - du * math.sin(rot)) / size], 1)[on]
                idx[on + o] = i + 1
        pieces, hair = [], None
        if name in LIES:
            k, style, look, over, knees, arms, down, out = LIES[name]
            canon, b = F.Body(F.CANON), F.Body(k)
            rig, skull = Q.Rig(b), H.Skull(b, canon)
            P, G = z["P"], z["G"]
            cp = H.cap(skull) if look else None
            ps = W.head(b, skull, cp and cp["under"], lambda h: np.ones(len(h)) * (0.7 if style != "thin" else 0.3))
            if cp:
                c = S.piece(cp["co"], cp["faces"], cp["uv"], cp["shade"][:, 0], {"head": 1.0}, "cap")
                c["n"], c["hair"] = cp["n"], cp["shade"][:, 1]
                ps.append(c)
            if "hand_l" in out:
                hd = [h for h in W.hands(b, rig, (P, G)) if "hand_l" in h["bones"]]
                ps += hd + [c for c in S.cuffs(b) if "hand_l" in c["bones"]]
            # The jumper they have on, as far down as the blanket may let it be seen.
            g_ = K.Wear("top", canon, b)
            low = b.head[b.at["spine_03"], 2] - 0.30
            on = np.array([g_.co[p, 2].min() > low or (("hand_l" in out) and g_.co[p, 0].min() > 0.16) for p in g_.cut.faces])
            c_, f2, used = S._only(g_.co, g_.cut.faces, on)
            wr = np.sin(c_[:, 2] * 95 + np.sin(c_[:, 0] * 30) * 2) * np.sin(c_[:, 0] * 60 + c_[:, 1] * 45)
            c_ = c_ + F.normals(g_.co, g_.cut.faces)[used] * (0.003 * wr)[:, None]
            jw = g_.w[used]
            ps.append(S.collar(b, g_, 0.024))
            ps.append(dict(S.piece(c_, f2, np.stack([np.where(np.abs(c_[:, 0]) > 0.2, c_[:, 1] + c_[:, 2] * 0.4, np.abs(c_[:, 0])), np.where(np.abs(c_[:, 0]) > 0.2, np.abs(c_[:, 0]), c_[:, 2])], 1), 0.95, {}, "sleeve"), whole=jw))
            sh = W.solid_shape(ps)
            M = np.zeros((len(W.BONES), 3, 4))
            for j, nme in enumerate(W.BONES):
                if nme in b.at:
                    i = b.at[nme]
                    M[j, :, :3], M[j, :, 3] = G[i], P[i] - G[i] @ b.head[i]
            pc, pn = W.posed(sh, M)
            # What goes over a shoulder is held by more than two bones, so it is put where it goes corner by corner.
            for i, p in enumerate(ps):
                if "whole" in p:
                    on = sh["part"] == i
                    pc[on] = rig.skin(p["co"], p["whole"], (P, G))
                    pn[on] = F.normals(pc[on], F.tris(p["faces"]))
            under = cp["under"] if cp else None
            hg = H.nap(skull, canon) if style == "nap" else H.grow(skull, style, 5, under)
            i = b.at["head"]
            hair = dict(co=(hg["co"] - b.head[i]) @ G[i].T + P[i], n=hg["n"] @ G[i].T, uv=hg["uv"], shade=hg["shade"], faces=np.asarray(hg["faces"]), nap=style == "nap")
            # Of what is under the blanket only what is seen is kept.
            tri = sh["tris"]
            keep = pc[tri][:, :, 1].max(1) > pc[:, 1].max() - 0.55 * b.tall / 1.83
            keep |= np.isin(sh["part"][tri[:, 0]], [i for i, p in enumerate(ps) if "hand_l" in p["bones"] or "lowerarm_l" in p["bones"] or "whole" in p])
            sh.update(pc=over_rail(pc, 0.022), pn=pn, tri=tri[keep])
        tr, cs = [lv[0]], [C]
        if name in LIES:
            tr.append(sh["tri"] + len(C)), cs.append(sh["pc"])
        slab = np.array([(-0.5, -0.3, 0), (0.45, -0.3, 0), (0.45, 2, 0), (-0.5, 2, 0)], float)
        tr.append(np.array([(0, 1, 2), (0, 2, 3)]) + sum(map(len, cs))), cs.append(slab)
        tree = BVHTree.FromPolygons(np.concatenate(cs).tolist(), np.concatenate(tr).tolist())
        ao = W.shut_in(tree, C + NN * 0.002, NN, many=40)
        byte = lambda *a: (np.clip(np.stack(a, 1), 0, 1) * 255 + 0.5).astype(np.uint8)

        def put(nm, co_, n_, uv_, col_, own_, levels, uv2=None):
            book.put(nm + "_co", W.game(co_), "<f4"), book.put(nm + "_n", W.game(n_), "<f4"), book.put(nm + "_uv", uv_, "<f4"), book.put(nm + "_colour", col_, "u1"), book.put(nm + "_own", own_, "<f4")
            book.put(nm + "_uv2", np.zeros((len(co_), 2)) if uv2 is None else uv2, "<f4")
            more[nm] = W.lods(book, nm, levels)
        put(f"{name}_wool", C, NN, uv, np.concatenate([byte(ao, ao, ed / 0.12), (2 + 4 * idx)[:, None].astype(np.uint8)], 1), np.concatenate([me, np.zeros((len(C), 2))], 1), list(zip((0, 0.002, 0.008, 0.03), lv)))
        if name in LIES:
            a = W.shut_in(tree, sh["pc"], sh["pn"])
            put(f"{name}_solid", sh["pc"], sh["pn"], sh["uv"], byte(a, a, sh["shade"], sh["hair"]), np.concatenate([sh["bones"], sh["stuff"][:, None]], 1), [(0, sh["tri"])])
            near = ((hair["co"][:, None] - sh["pc"][None, ::9]) ** 2).sum(-1).argmin(1) * 9
            t0 = F.tris(hair["faces"])
            some = np.random.default_rng(1).random(len(hair["co"]))
            put(f"{name}_hair", hair["co"], hair["n"], hair["uv"], byte(a[near], a[near], hair["shade"][:, 0], hair["shade"][:, 1]), np.full((len(near), 4), 1.0 if hair["nap"] else 0.0), [(0, t0)])
        more["names"].append(name)
        print(name, "packed", len(C), len(lv[0]), f"open {ao.mean():.2f}", flush=True)
    book.write(f"{WORK}/covers.folk", more)


if __name__ == "__main__":
    os.makedirs(WORK + "/beds", exist_ok=True)
    os.makedirs(WORK + "/tmp", exist_ok=True)
    for a in sys.argv[sys.argv.index("--") + 1:]:
        pack() if a == "pack" else asleep(a) if a in LIES else left(a)
