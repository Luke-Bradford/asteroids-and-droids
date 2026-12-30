"""What else the Forty have on or hold: collars, cuffs, socks, felt slippers, boots, and a cup. Each is made on the body as it was first made, and gives
back its corners, faces, where on its stuff each corner is (metres), how shut in it is, what holds it, and what it is made of.

What it is made of (`stuff`): the names in STUFF, which the shader knows by number.
"""
import math

import bpy
import numpy as np

import folk_cut as F

V = lambda *a: np.array(a, float)
STUFF = ["skin", "eye", "lip", "nail", "rib", "felt", "leather", "rubber", "lace", "tin", "cap", "tea", "sleeve"]


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def piece(co, faces, uv, shade, bones, stuff):
    """`bones`: {bone: how much, for each corner or for all}."""
    co = np.asarray(co, float)
    n = len(co)
    return dict(co=co, faces=[list(map(int, f)) for f in faces], uv=np.asarray(uv, float), shade=np.ones(n) * shade, bones={k: np.ones(n) * v for k, v in bones.items()}, stuff=stuff)


def band(ring, up, out, prof, round_=1.0):
    """Something swept round a loop: `prof` is (how far out, how far up, how light) from the inside to the outside; up and out are given for each corner."""
    m = len(ring)
    ang = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([ring, ring[:1]]), axis=0), axis=1))])
    rows = np.array([ring + out * o + up * h for o, h, _ in prof])
    co = np.concatenate([rows, rows[:, :1]], 1).reshape(-1, 3)
    mm = m + 1
    faces = [(j * mm + i, j * mm + i + 1, (j + 1) * mm + i + 1, (j + 1) * mm + i) for j in range(len(prof) - 1) for i in range(m)]
    o2 = np.tile(np.concatenate([out, out[:1]]), (len(prof), 1))
    if (F.normals(co, faces) * o2).sum() < 0:
        faces = [f[::-1] for f in faces]
    d = np.concatenate([[0], np.cumsum([math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)])])
    # So many ribs that they come round.
    whole = max(1, round(ang[-1] / 0.044)) * 0.044
    uv = np.stack([np.tile(ang / ang[-1] * whole, len(prof)), np.repeat(d, mm)], 1)
    return co, faces, uv, np.repeat([p[2] for p in prof], mm)


def even(ring, n):
    """The same loop with its corners evenly far apart, and its small corners rubbed off."""
    q = np.concatenate([ring, ring[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    t = np.linspace(0, d[-1], n, endpoint=False)
    q = np.stack([np.interp(t, d, q[:, i]) for i in range(3)], 1)
    for _ in range(6):
        q = q * 0.5 + (np.roll(q, 1, 0) + np.roll(q, -1, 0)) * 0.25
    return q


def collar(b, top, tall):
    """The jumper's own neck, knitted on to its edge: `top` is the jumper as painted on (Wear), `tall` how high the neck stands."""
    s = b.tall / 1.83
    rims = sorted(top.cut.rims(), key=lambda r: -top.co[r, 2].mean())
    ring = even(top.co[rims[0]], 64)
    n0, h0 = b.head[b.at["neck_01"]], b.head[b.at["head"]]
    mid = ring.mean(0)
    axis = unit(h0 - n0)
    # What stands up follows the neck: found by looking in from outside for the skin of it.
    skin = F.bare(b, "head").on(b.co)
    rows, shade = [], []
    prof = [(-0.004, -0.012, 0.55), (0.004, -0.010, 0.75), (0.0065, 0.0, 0.95)]
    steps = max(2, round(tall / 0.008))
    prof += [(0.0065 - 0.001 * k / steps, tall * k / steps, 1.0) for k in range(1, steps)] + [(0.0045, tall, 1.0), (0.0005, tall - 0.001, 0.6), (-0.001, tall * 0.5, 0.35)]
    out0 = unit((ring - mid) - axis * ((ring - mid) @ axis)[:, None])
    for o, h, sh in prof:
        t = np.clip(h / 0.045, 0, 1)
        up = axis * (h * s)
        q = ring + up
        # Drawn in to the neck as it goes up.
        c = n0 + axis * ((q - n0) @ axis)[:, None]
        r = np.linalg.norm(q - c, axis=1)
        near = []
        for i in range(len(q)):
            d = skin - c[i]
            al = d @ axis
            rad = d - axis * al[:, None]
            rr = np.linalg.norm(rad, axis=1)
            on = (np.abs(al) < 0.012) & ((rad @ out0[i]) > 0.94 * rr) & (rr < 0.12 * s)
            near.append(rr[on].max() if on.any() else r[i] - 0.004)
        near = np.array(near)
        near = near * 0.5 + (np.roll(near, 1) + np.roll(near, -1)) * 0.25
        want = r * (1 - t) + np.maximum(near + 0.004, r * 0.72) * t
        rows.append(c + unit(q - c) * (np.maximum(want, near + 0.0015) + o)[:, None])
        shade.append(sh)
    m = len(ring)
    flat, faces, uv, sh = band(ring, np.tile(axis, (m, 1)), out0, prof)
    co = np.concatenate([np.array(rows), np.array(rows)[:, :1]], 1).reshape(-1, 3)
    neck = np.clip(((co - ring.mean(0)) @ axis) / (0.075 * s), 0, 1) * 0.6
    return piece(co, faces, uv, sh, {"spine_03": 1 - neck, "neck_01": neck}, "rib")


def cuffs(b, out=0.0):
    """The end of a sleeve of what is worn underneath, seen past the jumper's."""
    s = b.tall / 1.83
    got = []
    skin = F._skin(b)
    co, w = skin.on(b.co), b
    for k in "lr":
        a, h, m = (b.head[b.at[n]] for n in (f"lowerarm_{k}", f"hand_{k}", f"middle_01_{k}"))
        axis = unit(h - a)
        arm = b.co[(b.holds(f"lowerarm_{k}") > 0.5)]
        rows, prof = [], [(0.80, 0.0055, 0.4), (0.90, 0.0045, 0.75), (0.965, 0.0040, 1.0), (1.005, 0.0042, 1.0), (1.018, 0.0030, 0.95), (1.016, 0.0008, 0.5), (0.98, 0.0006, 0.3)]
        e1 = unit(np.cross(axis, V(0, 1, 0)))
        e2 = np.cross(axis, e1)
        M = 28
        t = np.arange(M) / M * math.tau
        ray = np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2
        L = np.linalg.norm(h - a)
        for u, o, _ in prof:
            c = a + axis * (u * L)
            d = arm - c
            al = d @ axis
            q = (d - axis * al[:, None])[np.abs(al) < 0.012]
            mid = q.mean(0)
            r = np.array([((q - mid) @ x).max() for x in ray])
            r = r * 0.6 + (np.roll(r, 1) + np.roll(r, -1)) * 0.2
            rows.append(c + mid + ray * (r + o)[:, None])
        rows = np.array(rows)
        _, faces, uv, sh = band(rows[0], np.tile(axis, (M, 1)), ray, [(p[1], (p[0] - prof[0][0]) * L, p[2]) for p in prof])
        co2 = np.concatenate([rows, rows[:, :1]], 1).reshape(-1, 3)
        got.append(piece(co2, faces, uv, sh, {f"hand_{k}": 1.0}, "rib"))
    return got


def _remesh(co, faces, size, smooth, many=1500):
    me = bpy.data.meshes.new("r")
    me.from_pydata(np.asarray(co).tolist(), [], [list(map(int, f)) for f in faces])
    ob = bpy.data.objects.new("r", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", size
    if smooth:
        q = ob.modifiers.new("s", "SMOOTH")
        q.factor, q.iterations = 0.5, smooth
    d = ob.modifiers.new("d", "DECIMATE")
    d.ratio = min(1.0, many / max(1, len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2))
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    c = np.empty(len(ev.vertices) * 3, np.float32)
    ev.vertices.foreach_get("co", c)
    f = [list(p.vertices) for p in ev.polygons]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return c.reshape(-1, 3).astype(float), f


def _foot(b, high, fat, size=0.0065, smooth=6, many=1500):
    """The left foot and shin as something soft would show them: no toes, only where they are."""
    s = b.tall / 1.83
    c = F._skin(b)
    leg = b.holds("calf_l")
    side, _ = c.split(np.where(leg > 0.5, high * s - b.co[:, 2], -1.0))
    c.keep(side > 0)
    c.main()
    co = c.on(b.co)
    n = F.normals(co, c.faces)
    co = F.smoothed(co, c.faces, 3)
    faces = c.faces + [r[::-1] for r in c.rims()]
    # Blown up until the toes are one, and let down again.
    co, faces = _remesh(co + n * 0.007, faces, size, smooth, many)
    n = F.normals(co, faces)
    return co - n * (0.0055 - fat), faces


def _bones(b, co, k):
    ball = b.head[b.at["ball_l"]]
    s = b.tall / 1.83
    t = np.clip((ball[1] + 0.012 * s - co[:, 1]) / (0.030 * s), 0, 1)
    t = t * t * (3 - 2 * t) * (co[:, 2] < 0.12 * s)
    return {f"ball_{k}": t, f"foot_{k}": 1 - t}


def _both(b, co, faces, uv, shade, stuff):
    out = []
    for k in "lr":
        c = np.asarray(co) * (V(1, 1, 1) if k == "l" else V(-1, 1, 1))
        out.append(piece(c, faces if k == "l" else [f[::-1] for f in faces], uv, shade, _bones(b, c, k), stuff))
    return out


def _round_uv(co, faces, ankle):
    """Round the leg, and along it down to the toes: near enough for knitting, felt or hide."""
    a = np.arctan2(co[:, 0] - ankle[0], -(co[:, 1] - ankle[1]))
    shin = co[:, 2] > ankle[2]
    u = np.where(shin, a * 0.045, (co[:, 0] - ankle[0]) + np.abs(co[:, 2]) * np.sign(co[:, 0] - ankle[0]))
    v = np.where(shin, co[:, 2] - ankle[2], co[:, 1] - ankle[1])
    return np.stack([u, v], 1)


def _only(co, faces, keep):
    used = sorted({v for f, k in zip(faces, keep) if k for v in f})
    to = {v: i for i, v in enumerate(used)}
    return co[used], [[to[v] for v in f] for f, k in zip(faces, keep) if k], used


def socks(b, high=0.24):
    s = b.tall / 1.83
    co, faces = _foot(b, high, 0.0030, many=1700)
    ankle = b.head[b.at["foot_l"]]
    # Thick wool goes into rings above the ankle.
    a = np.arctan2(co[:, 0] - ankle[0], co[:, 1] - ankle[1])
    n = F.normals(co, faces)
    ring = np.sin((co[:, 2] / s) * 210 + np.sin(a * 2) * 1.3) * 0.0022 * np.clip((co[:, 2] - 0.085 * s) / 0.03, 0, 1)
    co = co + n * ring[:, None]
    co[:, 2] = np.maximum(co[:, 2], 0.0015)
    return _both(b, co, faces, _round_uv(co, faces, ankle), 0.9 + ring * 60, "rib")


def slippers(b):
    """Cut out of an old blanket, sewn round, with a sole of two more."""
    s = b.tall / 1.83
    co, faces = _foot(b, 0.17, 0.0065, 0.0060, many=2600)
    ankle, ball = b.head[b.at["foot_l"]], b.head[b.at["ball_l"]]
    edge = np.interp(co[:, 1], [ball[1] - 0.01 * s, ball[1] + 0.045 * s, ankle[1], ankle[1] + 0.06 * s], [0.20, 0.052 * s, 0.050 * s, 0.072 * s])
    keep = [(co[f, 2] < edge[f]).all() for f in faces]
    c, f, used = _only(co, faces, keep)
    rim = {}
    count = {}
    for p in f:
        for a, d in zip(p, p[1:] + p[:1]):
            count[(a, d)] = 1
    go = {a: d for (a, d) in count if (d, a) not in count}
    start = max(go, key=lambda i: c[i, 2])
    loop = [start]
    while (q := go.get(loop[-1])) is not None and q != start and len(loop) < 999:
        loop.append(q)
    ring = even(c[loop], 44)
    c[:, 2] = np.where(c[:, 2] < 0.006, 0.006, c[:, 2])
    out = _both(b, c, f, _round_uv(c, f, ankle), 0.95, "felt")
    mid = ring.mean(0)
    ou = unit((ring - mid) * V(1, 1, 0))
    e, ef, eu, es = band(ring, np.tile(V(0, 0, 1), (len(ring), 1)), ou, [(-0.0055, -0.006, 0.4), (-0.005, 0.002, 0.8), (-0.001, 0.0055, 1.0), (0.0035, 0.002, 1.0), (0.0035, -0.006, 0.9), (0.0005, -0.0075, 0.6)])
    out += _both(b, e, ef, eu, es, "felt")
    return out + _sole(b, c, 0.0095, 0.0025, "felt")


def _outline(co, out, n=56, below=0.03):
    """Round the foot as seen from above."""
    q = co[co[:, 2] < below][:, :2]
    mid = V((q[:, 0].min() + q[:, 0].max()) / 2, 0)
    ys = np.linspace(q[:, 1].min(), q[:, 1].max(), 26)
    left, right = [], []
    for y in ys:
        r = q[np.abs(q[:, 1] - y) < 0.007]
        left.append((r[:, 0].max() if len(r) else mid[0], y))
        right.append((r[:, 0].min() if len(r) else mid[0], y))
    p = np.array(left + right[::-1])
    p = np.concatenate([p, np.zeros((len(p), 1))], 1)
    p = even(p, n)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    o = unit(np.stack([t[:, 1], -t[:, 0], 0 * t[:, 0]], 1))
    if (o * (p - p.mean(0))).sum() < 0:
        o = -o
    return p + o * out, o


def _sole(b, co, thick, out, stuff, heel=0.0):
    p, o = _outline(co, out)
    n = len(p)
    y0, y1 = p[:, 1].min(), p[:, 1].max()
    # The toe is lifted, or nobody could walk in them.
    lift = 0.006 * np.clip((y0 + 0.05 - p[:, 1]) / 0.05, 0, 1) ** 2 * (1 if heel else 0.4)
    arch = np.zeros(n) if not heel else heel * np.clip(np.minimum((p[:, 1] - (y1 - 0.115)) * -40, (p[:, 1] - (y0 + 0.125)) * 40), 0, 1)
    rows = [(0.0, thick, 0.9), (0.0, thick * 0.55, 1.0), (-0.001, 0.0015, 0.8), (-0.004, 0.0, 0.5)]
    co2, sh = [], []
    for k, (oo, z, q) in enumerate(rows):
        r = p + o * oo
        r[:, 2] = np.maximum(z + (lift + arch) * (1.0 if k > 1 else 0.35 if k == 1 else 0.0) + (lift if k < 2 else 0), 0)
        co2.append(r)
        sh.append(np.full(n, q))
    co2.append(np.tile((p * V(0.0, 1, 0)) + V(p[:, 0].mean(), 0, 0), (1, 1)) + np.stack([0 * lift, 0 * lift, lift + arch], 1))
    sh.append(np.full(n, 0.3))
    top = p - o * 0.02
    top[:, 2] = thick + 0.002
    co2 = [top] + co2
    sh = [np.full(n, 0.5)] + sh
    rows_ = np.array(co2)
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows_) - 1) for i in range(n)]
    c = rows_.reshape(-1, 3)
    if (F.normals(c, faces)[n * 2:n * 3] * o).sum() < 0:
        faces = [f[::-1] for f in faces]
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    uv = np.stack([np.tile(d, len(rows_)), np.repeat(np.arange(len(rows_)) * thick, n)], 1)
    return _both(b, c, faces, uv, np.concatenate(sh), stuff)


def boots(b):
    """Ankle boots off the crew's rack, laced, and the hide gone soft and cracked across where they bend."""
    s = b.tall / 1.83
    co, faces = _foot(b, 0.185, 0.0095, 0.0055, 9, 3400)
    ankle, ball = b.head[b.at["foot_l"]], b.head[b.at["ball_l"]]
    sole = 0.020
    toe = co[:, 1].min()
    # A toe cap is round and stands up; hide does not follow an instep in.
    lift = 0.014 * np.exp(-((co[:, 1] - toe - 0.030 * s) / (0.032 * s)) ** 2) * np.clip(co[:, 2] / 0.04, 0, 1)
    co[:, 2] += lift
    co[:, 2] = np.where(co[:, 2] < 0.13 * s, sole + np.maximum(co[:, 2], 0.0) * (1 - sole / (0.13 * s)), co[:, 2])
    n = F.normals(co, faces)
    a = np.arctan2(co[:, 0] - ankle[0], -(co[:, 1] - ankle[1]))
    bend = np.exp(-((co[:, 1] - ball[1] - 0.012) / 0.020) ** 2) * (co[:, 2] > sole + 0.012)
    crease = bend * np.sin((co[:, 1] - ball[1]) * 700 + np.sin(co[:, 0] * 90) * 1.2) * 0.0012
    slump = np.clip((co[:, 2] - 0.09 * s) / 0.03, 0, 1) * np.sin(co[:, 2] * 260 + a * 1.5) * 0.0016
    co = co + n * (crease + slump)[:, None]
    keep = [co[f, 2].max() < 0.172 * s for f in faces]
    c, f, used = _only(co, faces, keep)
    shade = 0.95 - 0.25 * np.clip(bend, 0, 1)
    out = _both(b, c, f, _round_uv(c, f, ankle), shade[used], "leather")
    # Its top edge, padded.
    hi = c[c[:, 2] > c[:, 2].max() - 0.012]
    mid = hi.mean(0)
    t = np.arange(32) / 32 * math.tau
    ray = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
    r = np.array([((hi - mid) @ x).max() for x in ray])
    r = r * 0.6 + (np.roll(r, 1) + np.roll(r, -1)) * 0.2
    ring = V(mid[0], mid[1], c[:, 2].max() - 0.008) + ray * r[:, None]
    e, ef, eu, es = band(ring, np.tile(V(0, 0, 1), (32, 1)), ray, [(0.0, -0.010, 0.7), (0.0035, -0.004, 0.95), (0.0040, 0.006, 1.0), (0.0, 0.0125, 1.0), (-0.006, 0.010, 0.7), (-0.008, -0.004, 0.3)])
    out += _both(b, e, ef, eu, es, "leather")
    out += _sole(b, c, sole + 0.003, 0.0045, "rubber", heel=0.006)
    # Laces, over the tongue, from hook to hook.
    front = lambda z, x: c[np.argmin(np.where((np.abs(c[:, 2] - z) < 0.008) & (np.abs(c[:, 0] - ankle[0] - x) < 0.010), c[:, 1], 9))]
    lc, lf = [], []
    zs = np.linspace(0.062, 0.158, 6) * s + 0.008
    pts = [(front(z, -0.017), front(z, 0.017)) for z in zs]
    lines = []
    for i in range(5):
        lines += [(pts[i][0], pts[i + 1][1]), (pts[i][1], pts[i + 1][0])]
    lines.append(pts[5])
    for p, q in lines:
        p, q = p + V(0, -0.003, 0.001), q + V(0, -0.003, 0.001)
        m = (p + q) / 2 + V(0, -0.0035, 0)
        d = unit(q - p)
        e1 = unit(np.cross(d, V(0, 1, 0)))
        e2 = np.cross(d, e1)
        k0 = len(lc) and sum(len(x) for x in lc)
        cc = np.array([x + (e1 * math.cos(w) + e2 * math.sin(w)) * 0.0021 for x in (p, m, q) for w in np.arange(5) / 5 * math.tau])
        lc.append(cc)
        lf += [[k0 + j * 5 + i, k0 + j * 5 + (i + 1) % 5, k0 + (j + 1) * 5 + (i + 1) % 5, k0 + (j + 1) * 5 + i] for j in range(2) for i in range(5)]
    lc = np.concatenate(lc)
    if (F.normals(lc, lf)[0] * (lc[0] - lc[:5].mean(0))).sum() < 0:
        lf = [x[::-1] for x in lf]
    out += _both(b, lc, lf, lc[:, [0, 2]], 0.85, "lace")
    return out


def cup():
    """A crew mug, 82 mm across, standing at nought, its ear to +x. Told in its own axes: up is +z."""
    M = 40
    t = np.arange(M + 1) / M * math.tau
    ray = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
    prof = [(0.0, 0.0, 0.4), (0.036, 0.0, 0.5), (0.0385, 0.002, 0.8), (0.0400, 0.010, 0.9), (0.0405, 0.082, 1.0), (0.0418, 0.0855, 1.0), (0.0405, 0.0875, 1.0), (0.0390, 0.085, 0.8), (0.0385, 0.062, 0.5)]
    co = np.concatenate([ray * r + V(0, 0, z) for r, z, _ in prof])
    mm = M + 1
    faces = [(j * mm + i, j * mm + i + 1, (j + 1) * mm + i + 1, (j + 1) * mm + i) for j in range(len(prof) - 1) for i in range(M)]
    if (F.normals(co, faces)[4 * mm] * ray[0]).sum() < 0:
        faces = [f[::-1] for f in faces]
    uv = np.concatenate([np.stack([t * 0.04, np.full(mm, z + (0.04 - r))], 1) for r, z, _ in prof])
    got = [(co, faces, uv, np.repeat([p[2] for p in prof], mm), "tin")]
    tea = np.concatenate([[V(0, 0, 0.066)], ray[:-1] * 0.0387 + V(0, 0, 0.066)])
    got.append((tea, [(0, 1 + i, 1 + (i + 1) % M) for i in range(M)], tea[:, :2], np.full(M + 1, 0.8), "tea"))
    # The ear: a strap, bent.
    a = np.linspace(-1.45, 1.45, 12)
    line = np.stack([0.040 + 0.024 * np.cos(a), 0 * a, 0.044 + 0.025 * np.sin(a)], 1)
    line[[0, -1], 0] = 0.038
    n = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    sec = [(-0.0055, 0.0), (-0.0045, 0.0022), (0.0045, 0.0022), (0.0055, 0.0), (0.0045, -0.0022), (-0.0045, -0.0022)]
    co = np.concatenate([line + V(0, x, 0) + n * y for x, y in sec])
    k = len(a)
    faces = [(j * k + i, j * k + i + 1, ((j + 1) % 6) * k + i + 1, ((j + 1) % 6) * k + i) for j in range(6) for i in range(k - 1)]
    if (F.normals(co, faces)[k + 5] @ n[5]) < 0:
        faces = [f[::-1] for f in faces]
    got.append((co, faces, co[:, [1, 2]], np.full(len(co), 0.9), "tin"))
    return got
