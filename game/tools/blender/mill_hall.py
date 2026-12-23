"""The mill hall, in pieces the game puts together.

blender --background --factory-startup --python tools/blender/mill_hall.py -- <out.glb>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

BAY = 8.0
# Half the hall's outline, from the floor up the wall, over the shoulder to the crown.
OUTER = [(20.0, 0.0), (20.0, 19.0), (12.0, 30.0), (0.0, 32.5)]
rnd = random.Random(7)


def inset(line, d):
    """The outline moved in by d, for a half profile that starts upright and ends flat."""
    out = []
    for k, (x, y) in enumerate(line):
        ns = []
        for a, b in ((k - 1, k), (k, k + 1)):
            if a >= 0 and b < len(line):
                dx, dy = line[b][0] - line[a][0], line[b][1] - line[a][1]
                n = math.hypot(dx, dy)
                ns.append((-dy / n, dx / n))
        nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns)
        s = d / (nx * ns[0][0] + ny * ns[0][1])
        out.append((x + nx * s, y + ny * s))
    out[-1] = (0.0, out[-1][1] if len(line) < 2 else out[-1][1])
    return out


def along(line, d):
    """The point a distance along a line, and its direction."""
    for a, b in zip(line, line[1:]):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= n:
            return a[0] + (b[0] - a[0]) * d / n, a[1] + (b[1] - a[1]) * d / n, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        d -= n
    return line[-1][0], line[-1][1], 180.0


def frame():
    """A hull ring frame: a deep web with holes cut to lighten it, and a flange down each edge."""
    p = Piece("Frame")
    inner = inset(OUTER, 1.5)
    for s in (-1, 1):
        # The web goes in three lengths, so no outline crosses itself.
        for k in range(3):
            a, b, c, d = OUTER[k], OUTER[k + 1], inner[k + 1], inner[k]
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            holes = []
            for i in range(int((n - 1.6) / 2.0)):
                t = (1.6 + i * 2.0) / n
                holes.append((s * ((a[0] + d[0]) / 2 * (1 - t) + (b[0] + c[0]) / 2 * t), (a[1] + d[1]) / 2 * (1 - t) + (b[1] + c[1]) / 2 * t, 0.42))
            p.slab("frame", at(), [(s * q[0], q[1]) for q in (a, b, c, d)], 0.09, 0.012, holes)
            for q in holes:
                p.lathe("frame", at(q[0], q[1], 0, 0, 90), [(0.42, -0.10), (0.50, -0.10), (0.50, 0.10), (0.42, 0.10), (0.42, -0.10)], 20)
            for line, wide in ((inner, 0.62),):
                x0, y0 = line[k]
                x1, y1 = line[k + 1]
                m = math.hypot(x1 - x0, y1 - y0)
                turn = math.degrees(math.atan2(y1 - y0, s * (x1 - x0)))
                p.box("frame", at(s * (x0 + x1) / 2, (y0 + y1) / 2, 0, 0, 0, turn), (m + 0.12, 0.12, wide), 0.02)
                # Bolted splice plates where one length meets the next.
                if k:
                    p.box("steel", at(s * x0, y0 - 0.02, 0, 0, 0, turn), (1.1, 0.16, 0.66), 0.015)
            # Stiffeners across the web between the holes.
            for i in range(int((n - 1.6) / 2.0) + 1):
                t = (0.6 + i * 2.0) / n
                ax, ay = a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t
                dx, dy = d[0] * (1 - t) + c[0] * t, d[1] * (1 - t) + c[1] * t
                p.box("frame", at(s * (ax + dx) / 2, (ay + dy) / 2, 0, 0, 0, math.degrees(math.atan2(dy - ay, s * (dx - ax)))), (1.4, 0.05, 0.42), 0.008)
        # The foot: a shoe bolted to the deck.
        p.box("steel", at(s * 19.2, 0.16, 0), (2.4, 0.32, 1.1), 0.04)
        p.bolts("steel", [at(s * 19.2 + u, 0.32, v) for u in (-0.95, -0.4, 0.3, 0.95) for v in (-0.42, 0.42)], 0.06, 0.06)
        p.slab("frame", at(s * 18.0, 0.3, 0.0, 0), [(0.35 * s, 0), (-0.75 * s, 0), (0.35 * s, 1.6)], 0.12, 0.015)
    return p.done()


def cut_plate(p, mat, where, w, h, d, c=0.22, bevel=0.025):
    """A plate with its corners cut off. Nothing aboard is a plain rectangle: corners crack."""
    x, y = w / 2, h / 2
    p.slab(mat, where, [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)], d, bevel)


def flange(p, a, b, r, mat="steel"):
    """A bolted pipe joint at a, facing along to b."""
    a, b = Vector(a), Vector(b)
    w = aim(a, a + (b - a).normalized() * 0.02)
    p.lathe(mat, w, [(r, -0.05), (r * 1.38, -0.05), (r * 1.38, 0.05), (r, 0.05)], 24, 0.006)
    p.bolts("steel", [w @ at(0, 0.05, 0, k * 45) @ at(r * 1.2, 0, 0) for k in range(8)], max(0.012, r * 0.09), 0.03)


def valve(p, where, r=0.2, mat="red"):
    """A handwheel on a bonnet, standing along y."""
    p.lathe("motor", where, [(0, -0.05), (r * 0.8, -0.05), (r * 0.8, 0.06), (r * 0.45, 0.14), (r * 0.45, 0.3), (0, 0.3)], 18, 0.008)
    p.tube("steel", where @ Vector((0, 0.3, 0)), where @ Vector((0, 0.5, 0)), 0.018, 8)
    ring = [where @ Vector((r * math.cos(a), 0.48, r * math.sin(a))) for a in [k * math.tau / 16 for k in range(17)]]
    for a, b in zip(ring, ring[1:]):
        p.tube(mat, a, b, 0.018, 6)
    for k in range(3):
        a = k * math.pi / 3
        p.tube(mat, where @ Vector((r * math.cos(a), 0.48, r * math.sin(a))), where @ Vector((-r * math.cos(a), 0.48, -r * math.sin(a))), 0.012, 6)


def gauge(p, where, r=0.09):
    p.lathe("steel", where, [(0, 0), (r, 0), (r, 0.05), (r * 0.86, 0.06), (r * 0.84, 0.045), (0, 0.045)], 20, 0.003)
    p.lathe("ceramic", where, [(r * 0.82, 0.047), (0, 0.047)], 20)


def loom(p, a, b, sag, n, seed, mat="rubber"):
    """A bundle of cables slung from a to b."""
    r = random.Random(seed)
    a, b = Vector(a), Vector(b)
    for k in range(n):
        o = Vector((r.uniform(-0.07, 0.07), r.uniform(-0.05, 0.05), r.uniform(-0.07, 0.07)))
        d = sag * r.uniform(0.75, 1.3)
        p.pipe("line" if r.random() < 0.12 else ("accent" if r.random() < 0.1 else mat), [a.lerp(b, t) + o + Vector((0, -d * 4 * t * (1 - t), 0)) for t in [q / 9 for q in range(10)]], r.uniform(0.012, 0.032), 0.05, 6)


def vessel(p, x, z, y0, y1, r, mat, seed):
    """A pressure vessel on a skirt: domed ends, weld bands, a manway, a ladder of nozzles."""
    q = random.Random(seed)
    h = y1 - y0
    dome = [(r * math.cos(a), math.sin(a) * r * 0.5) for a in [k * math.pi / 2 / 7 for k in range(8)]]
    p.lathe(mat, at(x, y0, z), [(0, -r * 0.3)] + [(u, r * 0.5 - v) for u, v in reversed(dome)][1:] + [(u, h - r * 0.5 + v) for u, v in dome], 36)
    p.lathe("frame", at(x, 0, z), [(r * 0.96, 0), (r * 0.96, y0 + r * 0.5), (r * 0.9, y0 + r * 0.5)], 36, 0.01)
    p.lathe("frame", at(x, 0, z), [(r * 1.12, 0), (r * 1.12, 0.1), (r * 0.9, 0.1)], 36, 0.01)
    for t in (0.28, 0.52, 0.78):
        p.lathe("steel" if t != 0.52 else "line", at(x, y0 + h * t, z), [(r, -0.05), (r + 0.03, -0.05), (r + 0.03, 0.05), (r, 0.05)], 36, 0.004)
    p.lathe("steel", at(x, y0 + h * 0.4, z + r - 0.05, 0, 90), [(0, 0.2), (0.28, 0.2), (0.28, 0.12), (0.36, 0.12), (0.36, 0.02), (0.28, 0.0)], 24, 0.008)
    p.bolts("steel", [at(x, y0 + h * 0.4, z + r - 0.05, 0, 90) @ at(0, 0.12, 0, k * 36) @ at(0.32, 0, 0) for k in range(10)], 0.022, 0.03)
    gauge(p, at(x + r * 0.45, y0 + h * 0.62, z + r * 0.9, 24, 90))
    p.pipe("pipe", [(x, y1, z), (x, y1 + 0.5, z), (x, y1 + 0.5, z - r - 0.3)], 0.13, 0.3)
    flange(p, (x, y1 + 0.18, z), (x, y1 + 1, z), 0.13)
    s = q.choice((-1, 1))
    p.pipe("steel", [(x + s * r * 0.7, y0 + 0.5, z + r * 0.75), (x + s * (r + 0.12), y0 + 0.5, z + r * 0.8), (x + s * (r + 0.12), y1 - 0.4, z + r * 0.3)], 0.035, 0.1, 8)


def wall_lower(name, seed):
    """A bay of side wall to eight metres. Three kinds: vessels, a pipe manifold, an air plant."""
    r = random.Random(seed)
    p = Piece(name)
    kind = seed % 3
    p.box("shadow", at(0, 4.0, -0.35), (BAY, 8.0, 0.1), 0)
    # Behind it all the ship's own skin: cut plates, no two rows alike.
    y = 0.2
    for h, n in ((2.3, 3), (1.2, 4), (2.4, 2), (1.6, 3)):
        w = (BAY - 0.9) / n
        for k in range(n):
            if r.random() < 0.12:
                continue
            cut_plate(p, r.choice(["liner", "liner", "liner_dark"]), at(-3.55 + (k + 0.5) * w, y + h / 2, -0.24 + r.uniform(-0.02, 0.03)), w - 0.06, h - 0.06, 0.12, r.uniform(0.12, 0.3))
            if r.random() < 0.5:
                cut_plate(p, "liner_dark", at(-3.55 + (k + 0.5) * w, y + h / 2, -0.15), w * r.uniform(0.4, 0.75), h * r.uniform(0.4, 0.7), 0.07, 0.1, 0.012)
        y += h + 0.04
    if kind == 0:
        for k, (x, d, top) in enumerate(((-2.35, 0.98, 5.6), (0.05, 0.98, 5.1), (2.4, 0.86, 5.9))):
            vessel(p, x, 0.95, 0.9, top, d, ("pipe", "accent", "liner")[k] if seed % 2 else ("liner", "pipe", "motor")[k], seed + k)
        p.pipe("pipe", [(-3.4, 0.55, 2.0), (3.4, 0.55, 2.0)], 0.14)
        for x in (-2.35, 0.05, 2.4):
            p.pipe("steel", [(x, 0.55, 2.0), (x, 0.95, 2.0), (x, 0.95, 1.6)], 0.09, 0.12)
            valve(p, at(x + 0.45, 0.66, 2.0), 0.16)
            flange(p, (x + 0.75, 0.55, 2.0), (x + 2, 0.55, 2.0), 0.14)
    elif kind == 1:
        # The manifold: risers of every size turning over one another.
        for k in range(9):
            x, d = -3.2 + k * 0.78, r.choice((0.07, 0.11, 0.17, 0.24))
            z, mat, turn = 0.15 + r.uniform(0, 0.5) + d, r.choice(("pipe", "pipe", "steel", "motor", "accent")), r.uniform(1.6, 6.4)
            go = min(3.7, max(-3.7, x + r.choice((-1, 1)) * r.uniform(0.7, 2.4)))
            p.pipe(mat, [(x, 0.0, z), (x, turn, z), (go, turn, z), (go, 7.9, z)], d, d * 2.6)
            for t in (0.5, turn - 0.6):
                if t > 0.3:
                    flange(p, (x, t, z), (x, t + 1, z), d)
            if d > 0.1:
                valve(p, at(x, 1.35 + r.uniform(-0.3, 0.3), z + d, 0, 90), d * 1.4 + 0.05, r.choice(("red", "line", "motor")))
            if r.random() < 0.5:
                gauge(p, at(x + d, 2.0, z + d, 0, 90), 0.08)
        for y in (2.6, 5.2):
            p.box("frame", at(0, y, 0.05), (BAY - 1.0, 0.12, 0.22), 0.012)
        p.pipe("liner", [(-3.9, 6.9, 1.2), (3.9, 6.9, 1.2)], 0.42)
        for x in (-2.6, -0.2, 2.2):
            flange(p, (x, 6.9, 1.2), (x + 1, 6.9, 1.2), 0.42, "frame")
    else:
        # The air plant: a great fan in a round shroud, with its duct curving away overhead.
        c = at(-1.3, 3.0, 0.1, 0, 90)
        p.lathe("frame", c, [(1.55, -0.3), (1.95, -0.3), (1.95, 0.25), (1.82, 0.55), (1.62, 0.55), (1.55, 0.2), (1.55, -0.3)], 56, 0.015)
        p.bolts("steel", [c @ at(0, 0.5, 0, k * 22.5) @ at(1.74, 0.03, 0) for k in range(16)], 0.045, 0.05)
        p.lathe("motor", c, [(0, 0.5), (0.2, 0.48), (0.34, 0.34), (0.36, 0.0), (0, 0.0)], 32)
        for k in range(9):
            p.box("steel", c @ at(0, 0.12, 0, k * 40) @ at(0.95, 0, 0, 0, 32), (1.18, 0.03, 0.46), 0.008)
        for k in range(4):
            p.box("frame", c @ at(0, 0.42, 0, k * 45 + 10), (3.2, 0.05, 0.05), 0.008)
        for k in (0.7, 1.05, 1.4):
            ring = [c @ Vector((k * math.cos(a), 0.45, k * math.sin(a))) for a in [q * math.tau / 28 for q in range(29)]]
            p.pipe("steel", ring, 0.014, 0.01, 6)
        p.pipe("liner", [(2.4, 0.4, 0.75), (2.4, 5.7, 0.75), (-3.9, 6.6, 0.95)], 0.58, 1.5, 24)
        for q in ((2.4, 1.6), (2.4, 3.4)):
            flange(p, (q[0], q[1], 0.75), (q[0], q[1] + 1, 0.75), 0.58, "frame")
        p.box("frame", at(2.4, 0.2, 0.75), (1.5, 0.4, 1.4), 0.05)
        cut_plate(p, "motor", at(0.95, 1.4, 0.2), 0.7, 1.5, 0.45, 0.12)
        for k in range(3):
            gauge(p, at(0.78 + k * 0.18, 1.85, 0.42, 0, 90), 0.065)
        for k in range(5):
            p.lathe("lamp" if k == 1 else "steel", at(0.75 + k * 0.1, 1.55, 0.43, 0, 90), [(0, 0), (0.022, 0), (0.022, 0.025), (0, 0.03)], 10)
    loom(p, (-3.9, 7.5, 0.35), (0.1, 7.45, 0.4), r.uniform(0.2, 0.5), 7, seed)
    loom(p, (0.1, 7.45, 0.4), (3.9, 7.5, 0.35), r.uniform(0.2, 0.7), 7, seed + 5)
    loom(p, (r.uniform(-3, 3), 7.4, 0.3), (r.uniform(-3, 3), 0.1, 0.4), 0.0, 4, seed + 9)
    for x in (-3.9, 3.9):
        p.box("frame", at(x, 4.0, -0.12), (0.2, 8.0, 0.28), 0.02)
    p.box("frame", at(0, 7.95, -0.05), (BAY, 0.24, 0.5), 0.02)
    return p.done()


def wall_upper(name, seed):
    """From eight metres to the shoulder: cut plate hung on rails, ducts that swell and turn."""
    r = random.Random(seed)
    p = Piece(name)
    p.box("shadow", at(0, 13.6, -0.4), (BAY, 11.2, 0.1), 0)
    y = 8.2
    for h, n in ((1.9, 3), (2.8, 2), (1.3, 4), (2.6, 3), (1.7, 2)):
        w = (BAY - 0.9) / n
        for k in range(n):
            if r.random() < 0.08:
                continue
            cut_plate(p, r.choice(["liner_dark", "liner_dark", "liner"]), at(-3.55 + (k + 0.5) * w, y + h / 2, -0.26 + r.uniform(-0.03, 0.05)), w - 0.08, h - 0.08, 0.14, r.uniform(0.2, 0.45), 0.035)
            if r.random() < 0.45:
                for t in range(3):
                    p.box("liner_dark", at(-3.55 + (k + 0.5) * w, y + h * (0.28 + t * 0.22), -0.15), (w * 0.6, 0.08, 0.07), 0.025)
        y += h + 0.05
    if seed % 3 == 0:  # an accumulator lying on brackets, wrapped in pipe
        p.lathe("accent", at(0, 12.6, 0.8, 0, 0, 90), [(0, -2.9), (0.4, -2.85), (0.72, -2.55), (0.8, -2.2), (0.8, 2.2), (0.72, 2.55), (0.4, 2.85), (0, 2.9)], 36)
        for x in (-1.8, -0.6, 0.6, 1.8):
            p.lathe("steel", at(x, 12.6, 0.8, 0, 0, 90), [(0.8, -0.06), (0.85, -0.06), (0.85, 0.06), (0.8, 0.06)], 36, 0.005)
        for x in (-1.8, 1.8):
            p.slab("frame", at(x, 11.4, 0, 90), [(0.3, 0.0), (0.3, 1.2), (-1.5, 1.0), (-1.5, 0.75)], 0.14, 0.015)
        p.pipe("pipe", [(2.8, 12.6, 0.8), (3.5, 12.6, 0.8), (3.5, 18.5, 0.4)], 0.2, 0.5)
        p.pipe("pipe", [(-2.8, 12.6, 0.8), (-3.4, 12.6, 0.8), (-3.4, 8.2, 0.4)], 0.2, 0.5)
    elif seed % 3 == 1:  # the trunk duct dips and carries on
        p.pipe("liner", [(-4, 14.8, 0.9), (-1.6, 14.8, 0.9), (1.2, 12.2, 0.9), (4, 12.2, 0.9)], 0.75, 1.4, 28)
        for q in ((-2.9, 14.8), (2.7, 12.2)):
            flange(p, (q[0], q[1], 0.9), (q[0] + 1, q[1], 0.9), 0.75, "frame")
        for x, y in ((-3.2, 14.8), (3.2, 12.2)):
            p.box("frame", at(x, y, 0.1), (0.16, 1.9, 1.0), 0.015)
    else:
        p.pipe("liner", [(-4, 12.2, 0.9), (-1.2, 12.2, 0.9), (1.6, 14.8, 0.9), (4, 14.8, 0.9)], 0.75, 1.4, 28)
        for k in range(5):
            p.pipe("pipe" if k % 2 else "steel", [(-3.0 + k * 0.28, 8.1, 0.2), (-3.0 + k * 0.28, 10.4 + k * 0.1, 0.2), (1.0 + k * 0.28, 10.8 + k * 0.1, 0.2), (1.0 + k * 0.28, 19, 0.2)], 0.07, 0.3)
    loom(p, (-3.9, 18.2, 0.3), (3.9, 17.6, 0.3), r.uniform(0.5, 1.5), 8, seed + 3)
    return p.done()


def ore():
    """What the hall was for, and what is left of it: heaps, spills and drifts of dust."""
    from mathutils import noise

    def rock(p, w, d, q):
        n = 7
        rings = []
        for i in range(1, 5):
            v = math.pi * i / 5
            rings.append([p.bm.verts.new(w @ (Vector((math.sin(v) * math.cos(a), math.cos(v) * 0.7, math.sin(v) * math.sin(a))) * d * (1 + 0.45 * noise.noise(Vector((math.sin(v) * math.cos(a) * 1.4 + q, math.cos(v) * 1.4, math.sin(v) * math.sin(a) * 1.4)))))) for a in [math.tau * k / n for k in range(n)]])
        top, low = p.bm.verts.new(w @ Vector((0, d * 0.7, 0))), p.bm.verts.new(w @ Vector((0, -d * 0.7, 0)))
        slot = p._slot("ore")
        fs = [p.bm.faces.new([top, rings[0][(k + 1) % n], rings[0][k]]) for k in range(n)] + [p.bm.faces.new([low, rings[-1][k], rings[-1][(k + 1) % n]]) for k in range(n)]
        for a, b in zip(rings, rings[1:]):
            fs += [p.bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]) for k in range(n)]
        for f in fs:
            f.material_index = slot

    def mound(name, wx, wz, high, stones, seed):
        r = random.Random(seed)
        p = Piece(name)
        n = 34

        def top(x, z):
            e = math.hypot(x / wx, z / wz) + 0.18 * noise.noise(Vector((x * 0.7 + seed, z * 0.7, 0)))
            return max(0.0, 1 - e) ** 1.15 * high * (1 + 0.25 * noise.noise(Vector((x * 1.3, z * 1.3, seed)))) + 0.05 * noise.noise(Vector((x * 4, z * 4, seed))) * (e < 0.95) - 0.02
        grid = [[p.bm.verts.new((x, top(x, z), z)) for x in [wx * 1.1 * (2 * i / n - 1) for i in range(n + 1)]] for z in [wz * 1.1 * (2 * k / n - 1) for k in range(n + 1)]]
        slot = p._slot("dust")
        for a, b in zip(grid, grid[1:]):
            for i in range(n):
                f = p.bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
                f.material_index, f.smooth = slot, True
                p.inward.append((f, Vector((0, 1000, 0))))
        for k in range(stones):
            a, e = r.uniform(0, math.tau), r.random() ** 0.6 * 1.25
            x, z, d = math.cos(a) * wx * e, math.sin(a) * wz * e, 0.04 + 0.26 * r.random() ** 3
            rock(p, at(x, max(0, top(x, z)) + d * 0.3, z, r.uniform(0, 360), r.uniform(0, 360), 0), d, k * 1.7)
        p.done()
    mound("Heap0", 2.6, 2.0, 1.5, 130, 1)
    mound("Heap1", 1.5, 1.3, 0.7, 90, 2)
    mound("Drift", 3.6, 0.9, 0.34, 60, 3)
    mound("Spill", 3.0, 2.6, 0.12, 170, 4)


def swag():
    """Cables and chain hung across the hall between frames."""
    for n in range(3):
        p = Piece(f"Swag{n}")
        r = random.Random(40 + n)
        for k in range(3):
            x = r.uniform(-9, 9)
            loom(p, (x, 0, -4), (x + r.uniform(-3, 3), 0, 4), r.uniform(0.8, 2.6), 5, n * 9 + k)
        x, d = r.uniform(-8, 8), r.uniform(4, 9)  # one that came down
        p.pipe("rubber", [(x, 0, -3.9), (x + 0.1, -d * 0.5, -3.7), (x + 0.4, -d, -3.4), (x + 0.5, -d - 0.4, -3.1)], 0.035, 0.4, 8)
        p.done()


def shoulder_window():
    """The sloped bay over the wall: two armoured slots, deep set, so light falls in beams."""
    p = Piece("ShoulderWindow")
    n = math.hypot(8.0, 11.0)
    # Local: x along the hall, y up the slope, z in toward the hall.
    for x, w in ((-3.35, 1.5), (0.0, 1.5), (3.35, 1.5)):
        p.box("frame", at(x, n / 2, -0.1), (w, n + 0.4, 0.7), 0.05)
        p.box("liner_dark", at(x, n / 2, 0.3), (w - 0.5, n - 1.2, 0.12), 0.03)
        p.bolts("steel", [at(x + u * (w / 2 - 0.12), 1.2 + k * 1.1, 0.25, 0, 90) for u in (-1, 1) for k in range(11)], 0.035, 0.03)
    for y, h in ((0.9, 2.0), (n * 0.5, 1.0), (n - 0.9, 2.0)):
        p.box("frame", at(0, y, -0.12), (BAY, h, 0.6), 0.05)
    for x in (-1.68, 1.68):
        for y in (n * 0.28, n * 0.72):
            p.box("glass", at(x, y, -0.2), (1.9, n * 0.4, 0.04), 0)
    return p.done()


def shoulder_solid():
    p = Piece("ShoulderSolid")
    n = math.hypot(8.0, 11.0)
    p.box("shadow", at(0, n / 2, -0.35), (BAY + 0.2, n + 0.6, 0.2), 0)
    for k in range(5):
        for x in (-2.0, 2.0):
            p.box("liner_dark", at(x, 1.4 + k * 2.6, -0.14), (3.8, 2.5, 0.12), 0.03)
            p.box("liner_dark", at(x, 1.4 + k * 2.6, -0.06), (3.0, 0.12, 0.1), 0.03)
    for x in (-1.0, 0.4, 1.0):
        p.pipe("pipe" if x < 0 else "steel", [(x, 0, 0.2), (x, n, 0.2)], 0.16 if x < 0 else 0.07)
    return p.done()


def crown():
    """The roof between frames: plate, longitudinals, trays and a lamp rail."""
    p = Piece("Crown")
    for s in (-1, 1):
        turn = math.degrees(math.atan2(2.5, 12.0))
        w = at(s * 6.0, 31.35, 0, 0, 0, -s * turn)
        p.box("shadow", w @ at(0, 0.2, 0), (12.6, 0.2, BAY + 0.1), 0)
        for k in range(6):
            p.box("liner_dark", w @ at(-5.1 + k * 2.04, 0.02, 0), (1.9, 0.1, BAY - 0.3), 0.03)
            p.box("frame", w @ at(-6.1 + k * 2.04, -0.12, 0), (0.12, 0.4, BAY), 0.015)
        p.box("steel", w @ at(-2.0, -0.55, 0), (0.7, 0.1, BAY), 0.01)
        p.pipe("pipe", [(s * 9.0, 29.9, -4), (s * 9.0, 29.9, 4)], 0.28)
    p.box("frame", at(0, 31.9, 0), (0.8, 0.7, BAY), 0.03)
    return p.done()


def deck():
    """Eight metres of deck: plates, a drain down each side, the ore cart rails."""
    p = Piece("Deck")
    p.box("shadow", at(0, -0.4, 0), (42, 0.2, BAY + 0.1), 0)
    for x in (-20.5, 20.5):
        p.box("shadow", at(x, 0.1, 0), (0.5, 1.2, BAY + 0.1), 0)
    for ix in range(10):
        for iz in range(2):
            x = -18 + ix * 4
            if ix in (1, 8):
                for k in range(26):  # an open grating over the drain
                    p.box("steel", at(x - 1.9 + k * 0.152, -0.05, -2 + iz * 4), (0.03, 0.09, 3.9), 0)
                for k in range(5):
                    p.box("steel", at(x, -0.07, -3.6 + iz * 4 + k * 0.8), (3.9, 0.06, 0.04), 0)
                continue
            p.box("deck", at(x, -0.06 + rnd.uniform(-0.006, 0.004), -2 + iz * 4), (3.96, 0.12, 3.96), 0.018)
            p.bolts("steel", [at(x + u * 1.85, 0.0, -2 + iz * 4 + v * 1.85) for u in (-1, 1) for v in (-1, 1)], 0.04, 0.012)
    for x in (-10.7, -9.3):
        p.box("steel", at(x, 0.03, 0), (0.09, 0.12, BAY), 0.012)
    for x in (-7.6, 11.4):
        p.box("line", at(x, 0.004, 0), (0.16, 0.01, BAY - 0.05), 0)
    return p.done()


def mill():
    """An ore mill: a drum the size of a house, turned by a ring of teeth about its waist."""
    p = Piece("MillDrum")
    r, half = 5.6, 5.5
    w = at(0, 0, 0, 0, 0, 90)  # y of the lathe along x
    p.lathe("drum", w, [(1.7, -half - 2.1), (1.7, -half - 1.5), (2.3, -half - 1.3), (r, -half), (r, half), (2.3, half + 1.3), (1.7, half + 1.5), (1.7, half + 2.1)], 72, 0.05)
    for h in (-half, -1.75, half):
        p.lathe("drum_dark", w, [(r, h - 0.22), (r + 0.32, h - 0.22), (r + 0.32, h + 0.22), (r, h + 0.22)], 72, 0.03)
        p.bolts("steel", [w @ at(0, h, 0) @ at(0, 0, 0, a * 10) @ at(r + 0.32, 0, 0, 0, 0, -90) for a in range(36)], 0.09, 0.09)
    # Rows of liner bolts, the thing everybody remembers about these machines.
    for row in range(24):
        for h in (-4.7, -3.9, -3.1, -2.4, 1.4, 2.4, 3.4, 4.4):
            p.bolts("steel", [w @ at(0, h, 0, row * 15 + 3) @ at(r, 0, 0, 0, 0, -90)], 0.11, 0.12)
        p.box("drum_dark", w @ at(0, 2.6, 0, row * 15 + 10.5) @ at(r + 0.03, 0, 0), (0.1, 4.9, 0.22), 0.02)
    # The rotor: a smooth dark band with magnets let into it. The ring around it does the turning.
    p.lathe("steel", w, [(r, -0.45), (r + 0.28, -0.45), (r + 0.28, 1.75), (r, 1.75)], 96, 0.02)
    for t in range(48):
        p.box("shadow", w @ at(0, 0.65, 0, t * 7.5) @ at(r + 0.29, 0, 0), (0.06, 1.7, 0.42), 0.01)
    # Radial ribs on the cone ends.
    for e in (-1, 1):
        for t in range(12):
            q = w @ at(0, 0, 0, t * 30)
            p.box("drum_dark", q @ aim((2.3, e * (half + 1.3), 0), (r - 0.1, e * (half + 0.05), 0)), (0.22, 3.5, 0.12), 0.02)
    p.done()

    p = Piece("MillBase")
    for e in (-1, 1):
        x = e * (half + 1.95)
        plinth(p, x, 0, 3.4, 8.4)
        p.box("frame", at(x, 0.12, 0), (2.7, 0.24, 7.4), 0.03)
        p.bolts("steel", [at(x + u * 1.2, 0.24, v) for u in (-1, 1) for v in (-3.4, -2.2, 2.2, 3.4)], 0.11, 0.22)
        # The pedestal is plate: two cheeks, ribs between, an opening you could crawl through.
        cheek = [(-3.1, 0), (3.1, 0), (3.0, 0.7), (2.0, 3.9), (-2.0, 3.9), (-3.0, 0.7)]
        for u in (-0.62, 0.62):
            p.slab("frame", at(x + u, 0.24, 0, 90), cheek, 0.12, 0.02, [(0, 1.6, 0.8), (-1.75, 0.9, 0.35), (1.75, 0.9, 0.35)])
        for v in (-2.45, -1.15, 1.15, 2.45):
            p.box("frame", at(x, 1.2 if abs(v) > 2 else 2.1, v), (1.5, 2.0 if abs(v) > 2 else 3.6, 0.10), 0.015)
        p.box("frame", at(x, 4.2, 0), (1.7, 0.22, 4.7), 0.03)
        # The bearing: a split housing, bolted at the ears, with sight glasses and oil lines.
        for a, b in ((8, 172), (188, 352)):
            arc = [math.radians(a + (b - a) * k / 14) for k in range(15)]
            p.slab("motor", at(x, 6.2, 0, 90), [(2.55 * math.cos(q), 2.55 * math.sin(q)) for q in arc] + [(1.75 * math.cos(q), 1.75 * math.sin(q)) for q in reversed(arc)], 1.5, 0.04)
            for u in (-0.6, 0.0, 0.6):
                p.slab("motor", at(x + u, 6.2, 0, 90), [(2.70 * math.cos(q), 2.70 * math.sin(q)) for q in arc] + [(2.5 * math.cos(q), 2.5 * math.sin(q)) for q in reversed(arc)], 0.14, 0.02)
        for v in (-1, 1):
            p.box("motor", at(x, 6.2, v * 2.72), (1.5, 0.62, 0.62), 0.05)
            p.bolts("steel", [at(x + u, 6.51, v * 2.75) for u in (-0.5, 0, 0.5)], 0.11, 0.2)
            p.box("frame", at(x, 5.1, v * 2.3), (1.3, 1.7, 0.3), 0.03)
        for a in range(12):  # the cover plate, open at the middle where the ore goes
            pass
        p.lathe("steel", at(x + e * 0.80, 6.2, 0, 0, 0, 90), [(1.15, -0.10), (1.95, -0.10), (1.95, 0.10), (1.15, 0.10), (1.15, -0.10)], 48, 0.02)
        p.bolts("steel", [at(x + e * 0.90, 6.2, 0) @ at(0, 0, 0, 0, a * 22.5) @ at(0, 1.8, 0) @ at(0, 0, 0, 0, 0, -90 * e) for a in range(16)], 0.06, 0.07)
        p.pipe("line", [(x - 0.4, 0.3, 3.3), (x - 0.4, 4.6, 3.1), (x - 0.4, 5.9, 3.1), (x - 0.4, 5.9, 2.9)], 0.045, 0.15)
        p.pipe("steel", [(x, 0.3, 3.3), (x, 4.4, 3.2), (x, 6.9, 3.2), (x, 6.9, 2.4)], 0.035, 0.15)
        # A ladder and a landing at the bearing, for the man with the oil can.
        ladder(p, x + e * 0.95, -1.6, 0.2, 4.3, e)
        for k in range(12):
            p.box("steel", at(x + e * 1.35, 4.3, -2.2 + k * 0.12), (0.9, 0.05, 0.014), 0)
        p.box("frame", at(x + e * 1.82, 4.26, -1.5), (0.06, 0.14, 1.6), 0.01)
    p.pipe("pipe", [(-7.4, 0.35, 3.6), (-7.4, 0.35, 5.4), (-2.6, 0.35, 5.4), (-2.6, 0.35, 6.6)], 0.11)
    p.pipe("rubber", [(7.4, 0.35, 3.6), (7.4, 0.35, 5.6), (1.6, 0.35, 5.6), (1.6, 0.35, 6.6)], 0.14)
    # The feed chute: plate on a cage of ribs, a hatch to clear a jam, and a cone into the drum.
    side = [(-1.9, 6.2), (0.3, 6.2), (0.9, 1.6), (0.9, 0.9), (-0.1, 0.9), (-1.0, 1.9)]
    p.slab("liner", at(-9.6, 6.4, 0), side, 1.7, 0.03)
    for w in (-0.88, 0.88):
        for a, b in zip(side, side[1:] + side[:1]):
            p.box("frame", aim((-9.6 + a[0], 6.4 + a[1], w), (-9.6 + b[0], 6.4 + b[1], w)), (0.14, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.1, 0.10), 0.012)
    for y, x0, x1 in ((5.0, -1.62, 0.46), (3.6, -1.32, 0.64), (2.4, -1.10, 0.80)):
        for w in (-0.9, 0.9):
            p.box("frame", at(-9.6 + (x0 + x1) / 2, 6.4 + y, w), (x1 - x0, 0.12, 0.10), 0.012)
        for x in (x0, x1):
            p.box("frame", at(-9.6 + x, 6.4 + y, 0), (0.12, 0.12, 1.9), 0.012)
    p.box("liner_dark", at(-9.95, 6.4 + 4.3, 0.9), (0.8, 0.9, 0.06), 0.02)
    p.bolts("steel", [at(-9.95 + u * 0.33, 10.7 + v * 0.38, 0.93, 0, 90) for u in (-1, 1) for v in (-1, 0, 1)], 0.035, 0.03)
    p.lathe("steel", at(-8.75, 6.35, 0, 0, 0, 90), [(1.05, -0.35), (1.25, -0.35), (1.25, -0.2), (0.95, 0.1), (0.75, 0.9)], 40, 0.01)
    p.pipe("liner", [(-9.6, 7.6, 0), (-9.45, 6.35, 0), (-8.8, 6.35, 0)], 0.92, 0.8, 32)
    for w in (-1.0, 1.0):
        p.box("frame", at(-10.3, 3.9, w), (0.24, 7.8, 0.24), 0.02)
        p.box("frame", aim((-10.3, 1.0, w), (-10.3, 6.8, -w)), (0.12, 8.1, 0.12), 0.01)
        p.box("steel", at(-10.3, 0.05, w), (0.6, 0.1, 0.6), 0.02)
        p.box("frame", aim((-10.3, 7.7, w), (-9.8, 10.0, w)), (0.18, 2.4, 0.18), 0.015)
    p.done()


def stator():
    """The ring drive: twenty-four sealed coils round the mill, lit at the seams while they run."""
    p = Piece("Stator")
    n, r0, r1 = 24, 6.02, 7.35
    step = math.tau / n
    for k in range(n):
        q = at(0.65, 0, 0, 0, k * 360 / n)
        lift = 0.22 if k % 6 == 0 else 0.0
        a = step / 2 - 0.018
        wedge = [(r0 * math.sin(-a), r0 * math.cos(a)), (r0 * math.sin(a), r0 * math.cos(a)), ((r1 + lift) * math.sin(a), (r1 + lift) * math.cos(a)), ((r1 + lift) * math.sin(-a), (r1 + lift) * math.cos(a))]
        p.slab("ceramic", q @ at(0, 0, 0, 90), wedge, 2.1, 0.09)
        b = a * 0.62
        for s in (-1, 1):  # raised covers each side, a dark recess, a lit seam
            w0, w1 = r0 + 0.28, r1 - 0.25
            p.slab("liner_dark", q @ at(s * 1.06, 0, 0, 90), [(w0 * math.sin(-b), w0 * math.cos(b)), (w0 * math.sin(b), w0 * math.cos(b)), (w1 * math.sin(b), w1 * math.cos(b)), (w1 * math.sin(-b), w1 * math.cos(b))], 0.10, 0.02)
            p.box("seam", q @ at(s * 1.125, (w0 + w1) / 2, 0), (0.02, 0.62, 0.05), 0.0)
            p.bolts("steel", [q @ at(s * 1.11, y, u, 0, 0, -90 * s) for y in (w0 + 0.12, w1 - 0.12) for u in (-0.36, 0.36)], 0.035, 0.03)
        p.box("shadow", at(0.65, 0, 0, 0, (k + 0.5) * 360 / n) @ at(0, (r0 + r1) / 2, 0), (1.8, r1 - r0 - 0.2, 0.10), 0)
        if k % 2 == 0:
            p.box("seam", at(0.65, 0, 0, 0, (k + 0.5) * 360 / n) @ at(0, r1 - 0.09, 0), (1.5, 0.03, 0.06), 0)
        if lift:
            p.box("accent", q @ at(0, r1 + lift + 0.05, 0), (1.3, 0.12, 0.9), 0.04)
    # Feet that spread the load, and the power coming in.
    for s in (-1, 1):
        p.slab("frame", at(0.65, -7.4, s * 4.4, 90), [(-1.9, 0), (1.9, 0), (1.5 if s < 0 else 1.9, 1.0), (0.4 * -s + 0.9 * (s < 0), 3.4), (-0.9 * (s > 0) + 0.4 * -s, 3.4), (-1.9 if s < 0 else -1.5, 1.0)], 1.7, 0.06)
        p.box("steel", at(0.65, -7.35, s * 4.4), (2.6, 0.14, 4.4), 0.03)
        p.pipe("rubber", [(0.65, -7.1, s * 6.4), (0.65, -6.6, s * 6.4), (0.65, -4.6, s * 6.1), (0.65, -3.6, s * 6.0)], 0.16, 0.5)
    p.box("ceramic", at(3.0, -6.2, 7.4), (3.2, 2.4, 1.5), 0.14)
    p.box("liner_dark", at(3.0, -6.0, 8.17), (2.6, 1.5, 0.06), 0.03)
    for k in range(5):
        p.box("seam", at(2.1 + k * 0.45, -5.6, 8.21), (0.28, 0.03, 0.01), 0)
    for k in range(7):
        p.box("shadow", at(3.0, -6.6 + k * 0.09, 8.21), (2.2, 0.04, 0.02), 0)
    return p.done()


def lightbar():
    """Four metres of light let into a wing-shaped housing."""
    p = Piece("LightBar")
    p.slab("frame", at(), [(-0.55, 0.0), (0.55, 0.0), (0.32, 0.30), (-0.32, 0.30)], 5.0, 0.03)
    p.box("strip", at(0, -0.01, 0), (0.62, 0.03, 4.7), 0)
    for z in (-1.8, 1.8):
        p.tube("steel", (0, 0.3, z), (0, 3.2, z), 0.03, 8)
    return p.done()


def plinth(p, x, z, w, d):
    """A cast block with a steel curb, striped at the corners, grouted to the deck."""
    p.box("plinth", at(x, -0.62, z), (w, 1.16, d), 0.05)
    for s in (-1, 1):
        p.box("frame", at(x + s * w / 2, -0.10, z), (0.12, 0.2, d + 0.12), 0.015)
        p.box("frame", at(x, -0.10, z + s * d / 2), (w + 0.12, 0.2, 0.12), 0.015)
        for t in (-1, 1):
            p.box("line", at(x + s * w / 2, -0.7, z + t * (d / 2)), (0.16, 1.0, 0.16), 0.03)
    n = int(d / 1.4)
    for k in range(n):
        for s in (-1, 1):
            p.box("shadow", at(x + s * (w / 2 + 0.001), -0.62, z - d / 2 + (k + 0.5) * d / n), (0.02, 1.0, 0.03), 0)


def ladder(p, x, z, y0, y1, face):
    for v in (-0.22, 0.22):
        p.tube("line", (x, y0, z + v), (x, y1 + 1.0, z + v), 0.025, 8)
    for k in range(int((y1 - y0) / 0.3)):
        p.tube("line", (x, y0 + 0.2 + k * 0.3, z - 0.22), (x, y0 + 0.2 + k * 0.3, z + 0.22), 0.014, 6)


def catwalk():
    """Four metres of walkway, 1.6 wide, hung from the wall. z 0 is the wall side."""
    p = Piece("Catwalk")
    for x in range(27):
        p.box("steel", at(-1.95 + x * 0.15, -0.03, 0.8), (0.012, 0.05, 1.5), 0)
    for z in range(8):
        p.box("steel", at(0, -0.03, 0.12 + z * 0.2), (4.0, 0.035, 0.012), 0)
    for z in (0.04, 1.58):
        p.box("frame", at(0, -0.1, z), (4.0, 0.24, 0.08), 0.01)
    p.box("line", at(0, 0.09, 1.60), (4.0, 0.16, 0.012), 0)
    for x in (-1.96, 1.96):
        p.box("frame", at(x, -0.18, 0.8), (0.1, 0.16, 1.6), 0.01)
    rail(p, -2, 2, 1.58)
    p.slab("frame", at(0, -0.22, 0.0, 90), [(0.0, 0), (-1.5, 0), (-1.5, -0.14), (0.0, -1.3)], 0.08, 0.01)
    return p.done()


def rail(p, a, b, z):
    """A balustrade at the height a hand expects: blades leaning out, a slatted panel, a flat rail."""
    n = max(1, round((b - a) / 2.0))
    for k in range(n + 1):
        x = a + (b - a) * k / n
        p.slab("frame", at(x, -0.2, z, 90), [(0.05, 0), (-0.07, 0), (-0.13, 1.24), (-0.05, 1.27), (0.0, 1.27), (0.05, 0.3)], 0.045, 0.008)
    for k in range(n):
        x0, x1 = a + (b - a) * k / n + 0.06, a + (b - a) * (k + 1) / n - 0.06
        for y in (0.22, 0.36, 0.50, 0.64, 0.78, 0.92):
            p.box("steel", at((x0 + x1) / 2, y, z + 0.03 + y * 0.05, 0, 30), (x1 - x0, 0.055, 0.008), 0)
    p.box("line", at((a + b) / 2, 1.085, z + 0.07), (b - a, 0.035, 0.13), 0.012)


def platform():
    """A landing, 8 by 5, open grating with a solid border."""
    p = Piece("Platform")
    for k in range(66):
        p.box("steel", at(-3.9 + k * 0.12, -0.03, 0), (0.012, 0.05, 4.8), 0)
    for k in range(9):
        p.box("steel", at(0, -0.04, -2.3 + k * 0.57), (7.9, 0.03, 0.02), 0)
    for z in (-2.45, 2.45):
        p.box("frame", at(0, -0.14, z), (8.0, 0.32, 0.12), 0.015)
    for x in (-3.95, 3.95):
        p.box("frame", at(x, -0.14, 0), (0.12, 0.32, 5.0), 0.015)
    for x in (-2, 0, 2):
        p.box("frame", at(x, -0.2, 0), (0.1, 0.2, 4.9), 0.01)
    return p.done()


def railing():
    p = Piece("Railing")
    rail(p, -2, 2, 0.0)
    p.box("line", at(0, 0.09, 0.02), (4.0, 0.16, 0.012), 0)
    return p.done()


def stairs():
    """Down eight metres in two flights would be kind. This is a ship: one flight, 45 degrees."""
    p = Piece("Stairs")
    n = 36
    for k in range(n):
        y, z = -(k + 1) * 8.0 / (n + 1), 0.1 + k * 8.0 / n
        for j in range(5):
            p.box("steel", at(0, y, z + j * 0.055), (0.98, 0.04, 0.012), 0)
        p.box("line", at(0, y + 0.005, z + 0.25), (0.98, 0.05, 0.02), 0)
    for x in (-0.53, 0.53):
        p.box("frame", aim((x, -0.1, 0), (x, -8.0, 7.9)) , (0.07, 11.3, 0.30), 0.012)
        for h in (0.95, 0.5):
            p.tube("line", (x, h, 0), (x, h - 7.9, 7.9), 0.024, 8)
        for k in range(7):
            p.tube("line", (x, -k * 1.3, k * 1.3), (x, 0.95 - k * 1.3, k * 1.3), 0.022, 8)
    return p.done()


def crane():
    """The bridge crane: two box girders across the hall, a trolley between, a hook on ropes."""
    p = Piece("Crane")
    for z in (-1.5, 1.5):
        p.box("accent", at(0, 0, z), (31.0, 1.5, 0.6), 0.04)
        for k in range(15):
            p.box("accent", at(-14 + k * 2, 0, z), (0.1, 1.42, 0.72), 0.01)
        p.box("steel", at(0, 0.82, z), (31.0, 0.12, 0.14), 0.015)
    for s in (-1, 1):
        p.box("frame", at(s * 15.4, -0.2, 0), (1.0, 1.1, 5.2), 0.06)
        for z in (-1.9, 1.9):
            p.lathe("steel", at(s * 15.4, -0.85, z, 0, 0, 90), [(0, -0.16), (0.4, -0.16), (0.4, 0.16), (0, 0.16)], 24, 0.02)
    p.box("frame", at(-4, 1.35, 0), (3.2, 0.9, 3.4), 0.06)
    p.lathe("motor", at(-4.9, 2.1, 0, 0, 90), [(0, -0.9), (0.55, -0.9), (0.55, 0.9), (0, 0.9)], 24, 0.03)
    p.lathe("steel", at(-3.4, 2.05, 0, 0, 90), [(0, -1.2), (0.6, -1.2), (0.6, -1.05), (0.45, -1.05), (0.45, 1.05), (0.6, 1.05), (0.6, 1.2), (0, 1.2)], 24, 0.02)
    p.box("liner", at(9, -2.1, 2.4), (2.2, 2.4, 1.8), 0.06)
    p.box("glass", at(9, -1.8, 3.32), (1.8, 1.2, 0.03), 0)
    p.done()
    p = Piece("Hook")
    for x in (-0.35, 0.35):
        for z in (-0.12, 0.12):
            p.tube("steel", (x, 0, z), (x * 0.9, -9.0, z), 0.022, 6)
    p.box("accent", at(0, -9.6, 0), (1.3, 1.3, 0.55), 0.08)
    p.lathe("steel", at(0, -9.4, 0, 0, 90), [(0, -0.33), (0.5, -0.33), (0.5, 0.33), (0, 0.33)], 24, 0.02)
    hook = [(0, -10.2, 0), (0, -10.7, 0), (0.42, -11.0, 0), (0.5, -11.5, 0), (0.1, -11.95, 0), (-0.42, -11.75, 0), (-0.5, -11.35, 0)]
    p.pipe("steel", hook, 0.13, 0.25, 12)
    p.done()


def belt():
    """Eight metres of ore belt on its truss, high over the mills."""
    p = Piece("Belt")
    for s in (-1, 1):
        for y in (0.0, 1.5):
            p.box("frame", at(s * 1.3, y, 0), (0.18, 0.18, BAY), 0.015)
        for k in range(4):
            z = -4 + k * 2
            p.box("frame", aim((s * 1.3, 0, z), (s * 1.3, 1.5, z + 1)), (0.09, 1.75, 0.09), 0.01)
            p.box("frame", aim((s * 1.3, 1.5, z + 1), (s * 1.3, 0, z + 2)), (0.09, 1.75, 0.09), 0.01)
    for k in range(8):
        z = -3.5 + k
        p.tube("steel", (-0.45, 1.55, z), (0.45, 1.55, z), 0.08, 12)
        for s in (-1, 1):
            p.tube("steel", (s * 0.45, 1.55, z), (s * 1.1, 1.85, z), 0.08, 12)
    p.box("rubber", at(0, 1.66, 0), (0.95, 0.03, BAY), 0)
    for s in (-1, 1):
        p.box("rubber", at(s * 0.8, 1.81, 0, 0, 0, s * 24.8), (0.76, 0.03, BAY), 0)
    return p.done()


def cabin():
    """The mill operator's cabin: the one place in the hall built to a person's size."""
    p = Piece("Cabin")
    w, h, d = 6.0, 2.9, 3.4
    p.box("liner", at(0, 0.06, d / 2), (w, 0.16, d), 0.02)
    p.box("liner", at(0, h, d / 2), (w + 0.5, 0.22, d + 0.5), 0.04)
    p.box("liner", at(0, 0.6, d), (w, 1.0, 0.14), 0.02)
    p.box("liner_dark", at(0, 0.62, d + 0.05), (w - 0.6, 0.5, 0.08), 0.02)
    p.box("liner", at(0, h - 0.3, d), (w, 0.4, 0.14), 0.02)
    for x in (-3.0, -1.0, 1.0, 3.0):
        p.box("frame", at(x, h / 2, d), (0.14, h, 0.18), 0.02)
    for x in (-2, 0, 2):
        p.box("window", at(x, 1.75, d), (1.86, 1.4, 0.03), 0)
    for s in (-1, 1):
        p.box("liner", at(s * 3.0, 0.6, d / 2), (0.14, 1.0, d), 0.02)
        p.box("liner", at(s * 3.0, h - 0.3, d / 2), (0.14, 0.4, d), 0.02)
        p.box("window", at(s * 3.0, 1.75, d / 2), (0.03, 1.4, d - 0.2), 0)
    for k in range(3):
        p.slab("frame", at(-2.6 + k * 2.6, 0, 0, 90), [(0, 0), (-d, 0), (-d, -0.2), (0, -2.2)], 0.14, 0.015)
    p.box("motor", at(1.6, h + 0.55, 1.4), (1.6, 0.9, 1.3), 0.06)
    p.box("frame", at(0, 0.75, 0.9), (4.6, 0.7, 0.7), 0.04)
    return p.done()


def door():
    """A person's door: 1.1 by 2.2, set in a deep frame, with a lamp over it."""
    p = Piece("Door")
    p.box("shadow", at(0, 1.2, -0.1), (1.5, 2.5, 0.1), 0)
    for s in (-1, 1):
        p.box("frame", at(s * 0.72, 1.2, 0.05), (0.26, 2.7, 0.4), 0.05)
    p.box("frame", at(0, 2.45, 0.05), (1.7, 0.36, 0.4), 0.05)
    p.box("accent", at(0, 1.13, -0.02), (1.14, 2.22, 0.12), 0.03)
    p.box("liner_dark", at(0, 1.55, 0.05), (0.8, 0.9, 0.05), 0.02)
    p.box("window", at(0, 1.7, 0.08), (0.34, 0.34, 0.02), 0)
    p.pipe("steel", [(-0.35, 1.0, 0.04), (-0.35, 1.0, 0.14), (0.35, 1.0, 0.14), (0.35, 1.0, 0.04)], 0.02, 0.04, 8)
    p.box("lamp", at(0, 2.72, 0.16), (0.5, 0.09, 0.12), 0.02)
    return p.done()


def highbay():
    """A high-bay lamp on a drop rod."""
    p = Piece("HighBay")
    p.tube("steel", (0, 2.4, 0), (0, 0.5, 0), 0.03, 8)
    p.lathe("frame", at(), [(0, 0.6), (0.18, 0.6), (0.22, 0.35), (0.62, 0.0), (0.66, -0.12), (0.58, -0.12), (0.2, 0.25)], 28, 0.01)
    p.lathe("bulb", at(), [(0, -0.05), (0.5, -0.05), (0.5, -0.02), (0, -0.02)], 24)
    return p.done()


def grinder():
    """Where scrap goes: a ribbed hopper, two toothed rollers, and a chute out to the bins."""
    p = Piece("Grinder")
    # Legs of channel section, braced, on feet.
    for x in (-1.75, 1.75):
        for z in (-1.1, 1.1):
            p.box("frame", at(x, 0.72, z), (0.06, 1.4, 0.24), 0.01)
            for t in (-0.10, 0.10):
                p.box("frame", at(x, 0.72, z + t), (0.22, 1.4, 0.035), 0.008)
            p.box("steel", at(x, 0.03, z), (0.46, 0.06, 0.46), 0.012)
            p.bolts("steel", [at(x + u, 0.06, z + v) for u in (-0.17, 0.17) for v in (-0.17, 0.17)], 0.03, 0.05)
        p.box("frame", aim((x, 0.15, -1.0), (x, 1.35, 1.0)), (0.07, 2.3, 0.09), 0.01)
        p.box("frame", at(x, 0.3, 0), (0.09, 0.09, 2.1), 0.01)
    # The bed: a rolled-section frame, not a slab.
    for z in (-1.28, 1.28):
        p.box("frame", at(0, 1.55, z), (3.9, 0.30, 0.05), 0.01)
        for y in (1.42, 1.68):
            p.box("frame", at(0, y, z), (3.9, 0.04, 0.18), 0.008)
        p.bolts("steel", [at(-1.7 + k * 0.425, 1.55, z + (0.03 if z > 0 else -0.03), 0, 90 if z > 0 else -90) for k in range(9)], 0.022, 0.02)
    for x in (-1.9, 1.9):
        p.box("frame", at(x, 1.55, 0), (0.10, 0.30, 2.5), 0.012)
    # The hopper: thin plate held out by ribs, a rolled lip all round, liners worn bright.
    lo, hi = [(-1.6, -0.75), (1.6, -0.75), (1.6, 0.75), (-1.6, 0.75)], [(-2.0, -1.55), (2.0, -1.55), (2.0, 1.35), (-2.0, 1.35)]
    tops = [3.2, 3.2, 2.45, 2.45]
    for k in range(4):
        a, b = Vector((lo[k][0], 1.7, lo[k][1])), Vector((lo[(k + 1) % 4][0], 1.7, lo[(k + 1) % 4][1]))
        c, d = Vector((hi[(k + 1) % 4][0], tops[(k + 1) % 4], hi[(k + 1) % 4][1])), Vector((hi[k][0], tops[k], hi[k][1]))
        plate(p, "grinder", (a, b, c, d), 0.03)
        inner = [q + (Vector((0, 2.2, 0)) - q).normalized() * 0.05 for q in (a, b, b.lerp(c, 0.45), a.lerp(d, 0.45))]
        plate(p, "steel", inner, 0.012)
        n = 6 if k % 2 == 0 else 5
        out = (b - a).cross(d - a).normalized()
        if out.dot((a + c) / 2 - Vector((0, 2.2, 0))) < 0:
            out = -out
        for t in range(n):
            u = (t + 0.5) / n
            f, g = a.lerp(b, u) + out * 0.05, d.lerp(c, u) + out * 0.05
            p.box("grinder", aim(f, g), (0.045 if k % 2 == 0 else 0.10, (g - f).length - 0.05, 0.10 if k % 2 == 0 else 0.045), 0.006)
        p.tube("line" if k == 2 else "grinder", d, c, 0.045, 12)
        p.box("grinder", aim(a.lerp(d, 0.55) + out * 0.06, b.lerp(c, 0.55) + out * 0.06), (0.09, (b.lerp(c, 0.55) - a.lerp(d, 0.55)).length, 0.09), 0.01)
    # Drive end: two geared motors, a belt guard with a mesh face, a junction box.
    for z in (-0.42, 0.42):
        p.lathe("motor", at(-2.42, 1.98, z, 0, 0, 90), [(0, -0.42), (0.18, -0.42), (0.24, -0.36), (0.30, -0.34), (0.30, 0.22), (0.34, 0.24), (0.34, 0.42), (0, 0.42)], 32, 0.008)
        for t in range(20):
            p.box("motor", at(-2.36, 1.98, z, 0, t * 18) @ at(0, 0.315, 0), (0.5, 0.05, 0.012), 0)
        p.box("motor", at(-2.36, 2.36, z), (0.22, 0.12, 0.2), 0.02)
    p.slab("line", at(2.16, 1.98, 0, 90), [(-0.80, -0.36), (0.80, -0.36), (0.90, 0.0), (0.80, 0.36), (-0.80, 0.36), (-0.90, 0.0)], 0.30, 0.03)
    for k in range(9):
        p.box("shadow", at(2.315, 1.98, -0.56 + k * 0.14), (0.012, 0.44, 0.07), 0)
    p.bolts("steel", [at(2.31, 1.98 + v, u, 0, 0, -90) for u in (-0.72, 0.72) for v in (-0.24, 0.24)], 0.025, 0.02)
    # The control post: a red mushroom, a green push, a lamp, and a lead to the deck.
    p.tube("frame", (-1.55, 0.0, 1.75), (-1.55, 1.05, 1.75), 0.035, 12)
    p.box("steel", at(-1.55, 0.02, 1.75), (0.26, 0.04, 0.26), 0.01)
    p.box("liner", at(-1.55, 1.18, 1.75, 0, -20), (0.26, 0.34, 0.14), 0.02)
    p.lathe("red", at(-1.55, 1.24, 1.82, 0, 70), [(0, 0.02), (0.02, 0.02), (0.02, 0.05), (0.045, 0.055), (0.045, 0.075), (0, 0.085)], 20)
    p.lathe("motor", at(-1.61, 1.10, 1.79, 0, 70), [(0, 0), (0.022, 0), (0.022, 0.05), (0, 0.052)], 16)
    p.lathe("lamp", at(-1.49, 1.10, 1.79, 0, 70), [(0, 0), (0.018, 0), (0.018, 0.045), (0, 0.05)], 16)
    p.pipe("rubber", [(-1.55, 0.95, 1.70), (-1.55, 0.05, 1.62), (-1.75, 0.05, 1.3), (-2.3, 0.05, 0.9), (-2.4, 1.6, 0.5)], 0.02, 0.15, 8)
    # Out of the bottom: a throat, then a sloped chute with a lip.
    t0, t1 = 1.40, 0.92
    for s in (-1, 1):
        plate(p, "liner_dark", (Vector((s * 1.45, t0, -0.7)), Vector((s * 1.45, t0, 0.7)), Vector((s * 0.55, t1, 0.55)), Vector((s * 0.55, t1, -0.75))), 0.03)
        plate(p, "liner_dark", (Vector((-1.45, t0, s * 0.7)), Vector((1.45, t0, s * 0.7)), Vector((0.55, t1, s * 0.65 - 0.1)), Vector((-0.55, t1, s * 0.65 - 0.1))), 0.03)
        plate(p, "steel", (Vector((s * 0.55, 1.12, -0.2)), Vector((s * 0.55, 0.92, -0.2)), Vector((s * 0.55, 0.92 - 0.32, -1.75)), Vector((s * 0.55, 1.12 - 0.32, -1.75))), 0.02)
    plate(p, "steel", (Vector((-0.55, 0.94, 0.4)), Vector((0.55, 0.94, 0.4)), Vector((0.55, 0.60, -1.75)), Vector((-0.55, 0.60, -1.75))), 0.02)
    p.done()
    p = Piece("Roller")
    w = at(0, 0, 0, 0, 0, 90)
    p.lathe("steel", w, [(0, -1.62), (0.3, -1.62), (0.3, 1.62), (0, 1.62)], 28, 0.01)
    for k in range(9):
        h = -1.4 + k * 0.35
        p.lathe("steel", w, [(0.3, h - 0.09), (0.36, h - 0.09), (0.36, h + 0.09), (0.3, h + 0.09)], 28, 0.01)
        for t in range(6):
            q = w @ at(0, h, 0, t * 60 + k * 21)
            p.slab("steel", q @ at(0, 0, 0, 0, 90), [(0.34, -0.12), (0.52, 0.0), (0.5, 0.07), (0.34, 0.14)], 0.12, 0.008)
    p.done()


def plate(p, mat, corners, thick):
    """A flat plate through four corners."""
    a, b, c, d = corners
    n = (b - a).cross(d - a).normalized() * thick / 2
    f = [p.bm.verts.new(q + n) for q in corners]
    g = [p.bm.verts.new(q - n) for q in corners]
    faces = [p.bm.faces.new(f), p.bm.faces.new(list(reversed(g)))]
    faces += [p.bm.faces.new([f[k], g[k], g[(k + 1) % 4], f[(k + 1) % 4]]) for k in range(4)]
    p._finish(faces, mat, thick * 0.3, "edge")


def flood():
    """A work light on a yoke, clamped to a rail."""
    p = Piece("Flood")
    p.box("frame", at(0, 0.0, 0), (0.10, 0.12, 0.10), 0.01)
    p.pipe("frame", [(-0.24, 0.32, 0), (-0.24, 0.10, 0), (0.24, 0.10, 0), (0.24, 0.32, 0)], 0.016, 0.03, 8)
    p.box("motor", at(0, 0.32, 0, 0, -24), (0.44, 0.32, 0.12), 0.02)
    for k in range(7):
        p.box("motor", at(0, 0.32, 0, 0, -24) @ at(-0.18 + k * 0.06, 0, -0.085), (0.012, 0.28, 0.06), 0)
    p.box("bulb", at(0, 0.32, 0, 0, -24) @ at(0, 0, 0.064), (0.38, 0.26, 0.01), 0)
    return p.done()


def bin_():
    p = Piece("Bin")
    for s in (-1, 1):
        p.box("grinder", at(s * 0.62, 0.55, 0), (0.06, 0.9, 1.2), 0.015)
        p.box("grinder", at(0, 0.55, s * 0.6), (1.24, 0.9, 0.06), 0.015)
        p.box("frame", at(0, 1.0, s * 0.6), (1.36, 0.08, 0.12), 0.015)
        p.box("frame", at(s * 0.62, 1.0, 0), (0.12, 0.08, 1.3), 0.015)
        p.box("frame", at(s * 0.45, 0.06, 0), (0.16, 0.12, 1.2), 0.015)
    p.box("grinder", at(0, 0.14, 0), (1.2, 0.05, 1.2), 0.01)
    p.box("liner", at(0, 0.62, 0.64), (0.6, 0.3, 0.02), 0.005)
    return p.done()


def end_wall():
    """The far end: a bulkhead, and a door the size of a house."""
    p = Piece("EndWall")
    p.slab("shadow", at(0, 0, -0.6), [(-20.3, -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.3, 0)
    for ix in range(-5, 5):
        for iy in range(8):
            x, y = ix * 4 + 2, iy * 4 + 2
            if abs(x) < 8 and y < 15:
                continue
            if y > 19 and abs(x) > 20 - (y + 2 - 19) * 0.75:
                continue
            if y > 28 and abs(x) > 7:
                continue
            p.box("liner_dark", at(x, y, -0.35), (3.9, 3.9, 0.16), 0.03)
            p.box("liner_dark", at(x, y, -0.25), (0.14, 3.4, 0.14), 0.02)
    for x in (-18, -8.4, 8.4, 18):
        p.box("frame", at(x, 14, 0), (0.6, 28 if abs(x) < 10 else 21, 0.8), 0.05)
    p.box("frame", at(0, 15.6, 0.1), (17.6, 1.4, 1.2), 0.08)
    for s in (-1, 1):
        p.box("accent", at(s * 4.0, 7.4, -0.05), (7.9, 14.8, 0.4), 0.08)
        for k in range(4):
            p.box("accent", at(s * 4.0, 1.9 + k * 3.6, 0.22), (7.3, 0.5, 0.3), 0.05)
        for x in (1.0, 4.0, 7.0):
            p.box("accent", at(s * x, 7.4, 0.2), (0.4, 14.2, 0.26), 0.05)
    p.box("steel", at(0, 7.4, 0.2), (0.5, 14.8, 0.3), 0.04)
    return p.done()


def clutter():
    """Things people left: crates, a drum, lockers."""
    p = Piece("Crate")
    p.box("liner_dark", at(0, 0.5, 0), (1.5, 0.86, 1.0), 0.03)
    for x in (-0.6, 0, 0.6):
        for z in (-0.5, 0.5):
            p.box("frame", at(x, 0.5, z), (0.09, 0.96, 0.05), 0.01)
    p.box("frame", at(0, 0.96, 0), (1.56, 0.08, 1.06), 0.02)
    p.box("frame", at(0, 0.05, 0), (1.56, 0.1, 1.06), 0.02)
    p.done()
    p = Piece("Lockers")
    for k in range(4):
        x = -0.9 + k * 0.6
        p.box("liner", at(x, 1.0, 0), (0.58, 1.96, 0.5), 0.02)
        p.box("liner", at(x, 1.02, 0.26), (0.5, 1.8, 0.03), 0.01)
        for j in range(4):
            p.box("shadow", at(x, 1.6 + j * 0.05, 0.28), (0.3, 0.015, 0.01), 0)
        p.box("steel", at(x + 0.17, 1.05, 0.29), (0.03, 0.14, 0.03), 0.005)
    p.done()


if __name__ == "__main__":
    start(soft=0.045, grid=0.5, near=0.9)
    frame()
    for k in range(3):
        wall_lower(f"WallLower{k}", 20 + k)
        wall_upper(f"WallUpper{k}", k)
    shoulder_window(), shoulder_solid(), crown(), deck(), mill(), catwalk(), platform(), railing(), stairs()
    stator(), lightbar(), crane(), belt(), ore(), swag(), cabin(), door(), highbay(), grinder(), flood(), bin_(), end_wall(), clutter()
    export(sys.argv[sys.argv.index("--") + 1])
