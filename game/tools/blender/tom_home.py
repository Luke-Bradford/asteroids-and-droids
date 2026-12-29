"""The homes of Long Tom from outside: what tom.py lays over the plain shell homes.py laid out. Told as the homes are, the deck at y 0 and feet down;
tom.py turns it over and hangs it at the far end of the four ropes.

Its belly is what is furthest out, so it is what a ship sees of it first. Sixty people and their lamps make as much heat as a small car's engine,
and the only way to be rid of it out here is to shine it away: that is what the pale leaves under the floor are, the same as on the furnace's wings.
Between them go the two keels it all hangs from, the window in the floor, and the two wells the boats hung under.
"""
import math
import random

from mathutils import Matrix, Vector

from homes import HALF, PANE, ROOF, STAIR, WELL, WELLS, X0, X1
from hullkit import BIG, SMALL

A, B, H = X0 - 0.75, X1 + 0.75, HALF + 0.75  # its two ends and half its width
BELLY, KEEL = -1.45, -2.42
UP, OUT = Vector((0, 1, 0)), Vector((0, -1, 0))
X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
KEELS = 4.9
LEAF = BELLY - 0.80  # clear of the ribs, and no lower than the keels
RIBS = (-13.3, -9.7, -7.0, -2.7, 0.9, 4.7, 12.35, 17.3)
STOPS = (-15.0, -12.3, -9.0, -6.6, -2.9, 0.4, 2.7, 6.5, 9.8, 12.2, 15.1, 17.4)  # where a frame is behind the plate: the rooms inside are not all as long


def spans(a, b, cut):
    out = [a, *[c for c in cut if a < c < b], b]
    return list(zip(out, out[1:]))


def belly(s, r):
    """The plate itself, in the lengths it was welded up from, with its three holes."""
    px, pz, pw, pd = PANE
    from tom import rounded, steps
    square = lambda x0, x1, z0, z1, mat: s.flat((0, BELLY, 0), X, Z, steps(x0, x1), steps(z0, z1), mat)
    for x0, x1, mat in ((A + 0.9, -7.0, "lid"), (-7.0, 4.9, "lid")):
        square(x0, x1, -H + 0.9, H - 0.9, mat)
    for sz in (-1, 1):
        a, b = sorted((sz * 2.9, sz * (H - 0.9)))
        square(4.9, 11.7, a, b, "lid")
        a, b = sorted((sz * 3.9, sz * (H - 0.9)))
        square(11.7, B - 0.9, a, b, "lid")
        square(11.7, 13.05, *sorted((0, sz * 3.9)), "lid"), square(16.95, B - 0.9, *sorted((0, sz * 3.9)), "lid")
        s.pierced((15.0, BELLY, sz * 1.95), X, Z, 3.9, 3.9, [((WELL + 0.06) * math.cos(k * math.tau / 32), (WELL + 0.06) * math.sin(k * math.tau / 32)) for k in range(32)], "lid", 0.5)
    s.pierced((px, BELLY, pz), X, Z, 6.8, 5.8, rounded(pw + 0.10, pd + 0.10, 0.54, 5), "lid", 0.5)
    s.rim((px, BELLY, pz), X, Z, rounded(pw + 0.12, pd + 0.12, 0.55, 5), 0.24, 0.20, "steel")
    for k in range(26):  # what holds its glass in
        q = rounded(pw + 0.38, pd + 0.38, 0.66, 6)[k]
        s.plug((px + q[0], BELLY - 0.19, pz + q[1]), (px + q[0], BELLY - 0.25, pz + q[1]), 0.035, "frame")
    # Its two shutters, run back along their rails, one not all the way.
    for z in (-2.35, 2.35):
        s.beam((px - 5.0, BELLY - 0.16, z), (px + 3.3, BELLY - 0.16, z), 0.12, 0.20, "girder")
    for x0, x1 in ((3.55, 5.55), (10.35, 11.55)):
        s.slab([(x0, BELLY - 0.30, -2.25), (x1, BELLY - 0.30, -2.25), (x1, BELLY - 0.30, 2.25), (x0, BELLY - 0.30, 2.25)], 0.08, "worn", SMALL)
        for x in (x0 + 0.35, x1 - 0.35):
            s.beam((x, BELLY - 0.37, -2.2), (x, BELLY - 0.37, 2.2), 0.10, 0.08, "frame")


def radiator(s, x0, x1, z0, z1, r, y=None, turn=None):
    """One pale leaf of it, on four short feet: tubes run along it under the skin, from a header at the one end to a header at the other."""
    c = Vector(((x0 + x1) / 2, LEAF if y is None else y, (z0 + z1) / 2))
    turn = turn or Matrix.Rotation(math.radians(r.uniform(-0.5, 0.5)), 3, "Z")
    P = lambda a, b, d: c + turn @ Vector((a, d, b))
    w, d = (x1 - x0) / 2, (z1 - z0) / 2
    from tom import steps
    us, vs = steps(-w, w, 1.8), steps(-d, d, 1.8)
    for f in (-1, 1):
        v = [P(a, b, f * 0.03) for b in vs for a in us]
        n, fa, uv = len(us), [], []
        for j in range(len(vs) - 1):
            for i in range(n - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = q if f < 0 else q[::-1]
                fa.append(tuple(b * n + a for a, b in q))
                uv.append([(us[a], vs[b]) for a, b in q])
        s.put(v, fa, "leaf", BIG, uv, False)
    for e in (-1, 1):
        s.beam(P(-w, e * d, 0), P(w, e * d, 0), 0.05, 0.10, "frame")
        s.tube([P(e * (w - 0.08), -d - 0.02, -0.05), P(e * (w - 0.08), d + 0.02, -0.05)], 0.07, "pipe", 8, SMALL)
        for g in (-1, 1):
            s.wire(P(e * (w - 0.3), g * (d - 0.3), 0), Vector((c.x + e * (w - 0.3), BELLY, c.z + g * (d - 0.3))), 0.04, "steel")
    for q in steps(-w, w, 3.0)[1:-1]:
        s.beam(P(q, -d, -0.045), P(q, d, -0.045), 0.09, 0.05, "frame")


def under(s, r):
    # Two keels, each a box with a flange under it, doubled where a rib crosses, and holes let into its sides to save weight.
    for sz in (-1, 1):
        z = sz * KEELS
        for x0, x1 in spans(A + 0.7, B - 0.7, (-5.2, 6.9)):
            s.box(x0 + 0.02, x1 - 0.02, KEEL + 0.05, BELLY, z - 0.20, z + 0.20, "girder", 0, SMALL)
            s.box(x0 + 0.02, x1 - 0.02, KEEL, KEEL + 0.05, z - 0.34, z + 0.34, "post", 0.01, SMALL)
            for k in range(int((x1 - x0) / 1.35)):
                x = x0 + 0.7 + k * 1.35
                for e in (-1, 1):
                    s.turned((x, (KEEL + BELLY) / 2, z + e * 0.20), (0, 0, e), [(0.27, 0.0), (0.27, 0.035), (0.21, 0.035), (0.21, 0.004), (0.0, 0.004)], "guts", 14, SMALL)
                    s.box(x + 0.62, x + 0.66, KEEL + 0.05, BELLY, z + e * 0.20, z + e * 0.32, "girder", 0, SMALL)
        for x in (-5.2, 6.9):  # where two lengths of it are bolted together
            s.box(x - 0.42, x + 0.42, KEEL - 0.04, KEEL, z - 0.30, z + 0.30, "steel", 0.01, SMALL)
            for u in (-0.3, -0.1, 0.1, 0.3):
                for e in (-0.2, 0.2):
                    s.plug((x + u, KEEL - 0.04, z + e), (x + u, KEEL - 0.09, z + e), 0.04, "frame")
    for k, x in enumerate(RIBS):
        for z0, z1 in ((-H + 0.55, -KEELS - 0.2), (-KEELS + 0.2, KEELS - 0.2), (KEELS + 0.2, H - 0.55)) if x < 10 else ((-H + 0.55, -KEELS - 0.2), (KEELS + 0.2, H - 0.55)):
            s.box(x - 0.05, x + 0.05, BELLY - 0.62, BELLY, z0, z1, "girder", 0, SMALL)
            s.box(x - 0.15, x + 0.15, BELLY - 0.66, BELLY - 0.62, z0, z1, "post", 0, SMALL)
    # The leaves lie over the ribs, in the lengths there was room for. One has been gone since before anybody left, and its two pipes were
    # pinched shut; one hangs by a corner.
    y = LEAF
    for x0, x1, z0, z1 in ((-13.9, -7.9, -4.5, -0.9), (-7.6, -3.4, -4.5, -0.9), (-13.9, -10.6, 0.9, 4.5), (-6.8, 0.6, 0.9, 4.5), (-14.2, -7.4, 5.35, 7.7), (-2.4, 4.4, 5.35, 7.7), (-9.4, -1.0, -7.7, -5.35), (5.2, 11.9, -7.7, -5.35)):
        radiator(s, x0, x1, z0, z1, r)
    radiator(s, -3.1, 0.65, -4.5, -0.9, r, y - 0.45, Matrix.Rotation(math.radians(-13), 3, "Z") @ Matrix.Rotation(math.radians(6), 3, "X"))
    s.quilt((-8.7, BELLY, 2.65), X, Z, OUT, 3.0, 3.4, r)  # what was behind the one that is gone: cloth, laced on, and the two pipes
    for x in (-9.9, -7.4):
        s.tube([(x, y + 0.1, 1.0), (x, y + 0.1, 4.4)], 0.07, "pipe", 8, SMALL)
        s.plug((x, y + 0.1, 4.36), (x, y + 0.1, 4.56), 0.10, "steel", 8)
    stowed(s, r)
    # Drains and air, both sides of the middle, in cloth; held at every rib.
    for sz in (-1, 1):
        z = sz * 0.42
        s.tube([(-14.4, BELLY, z), (-14.4, BELLY - 0.62, z), (4.2, BELLY - 0.62, z), (4.2, BELLY, z)], 0.17, "lagging" if sz > 0 else "pipe", 12, SMALL)
        for x in (-13.8, -11.6, -9.9, -8.4, -6.8, -4.6, -2.9, -0.8, 0.7, 2.4, 3.6):
            s.turned((x - 0.04, BELLY - 0.62, z), X, [(0.17, 0.0), (0.20, 0.0), (0.20, 0.08), (0.17, 0.08)], "steel", 14, SMALL)
            s.beam((x, BELLY - 0.45, z), (x, BELLY, z), 0.05, 0.08, "frame", SMALL, X)
    # What was hung in the odd corners: bottles of air, a pump in its box, a lamp nobody has mended.
    for k in range(4):
        z = 1.35 + k * 0.72
        s.turned((1.4, BELLY - 0.46, z), X, [(0.0, 0.0), (0.18, 0.03), (0.29, 0.16), (0.29, 1.95), (0.20, 2.12), (0.09, 2.18), (0.09, 2.36), (0.0, 2.36)], "steel" if k != 2 else "ochre", 16, SMALL)
    for x in (1.85, 3.0):
        s.beam((x, BELLY - 0.77, 1.0), (x, BELLY - 0.77, 3.9), 0.10, 0.03, "frame")
        for z in (0.98, 3.92):
            s.beam((x, BELLY - 0.77, z), (x, BELLY, z), 0.10, 0.04, "frame", SMALL, X)
    s.box(1.5, 3.1, BELLY - 0.62, BELLY, -3.6, -2.2, "stores", 0.08, SMALL), s.box(1.7, 2.9, BELLY - 0.70, BELLY - 0.62, -3.4, -2.4, "lid", 0.03, SMALL)
    s.box(1.6, 2.5, BELLY - 0.45, BELLY, -1.7, -1.0, "door", 0.06, SMALL)
    for z in (-3.2, -2.6):
        s.tube([(3.1, BELLY - 0.3, z), (4.0, BELLY - 0.3, z), (4.0, BELLY, z)], 0.06, "rubber", 6, SMALL)
    s.flood((12.0, BELLY - 0.9, 3.4), (15.0, BELLY - 6.0, 2.0), lit=False, foot=(12.0, BELLY, 3.4), size=0.6)


def stowed(s, r):
    """What was put away under the floor and never taken out again: the arm that lifted the boats in, folded across its cradles, a drum of water, a bale."""
    y = BELLY - 1.62
    hip, elbow, wrist = Vector((2.4, y, -6.5)), Vector((-8.7, y, 2.8)), Vector((-3.4, y, 6.5))
    s.turned((hip.x, BELLY, hip.z), OUT, [(0.62, 0.0), (0.62, 0.10), (0.42, 0.16), (0.36, 0.30), (0.36, 1.20), (0.46, 1.26), (0.46, 1.95), (0.36, 2.02), (0.0, 2.02)], "frame", 24, SMALL)
    for k in range(10):
        a = k * math.tau / 10
        s.plug((hip.x + 0.53 * math.cos(a), BELLY - 0.10, hip.z + 0.53 * math.sin(a)), (hip.x + 0.53 * math.cos(a), BELLY - 0.16, hip.z + 0.53 * math.sin(a)), 0.04, "steel")
    for a, b, rad in ((hip, elbow, 0.21), (elbow, wrist, 0.17)):
        way = (b - a).normalized()
        long = (b - a).length
        s.tube([a + way * 0.45, b - way * 0.40], rad, "lagging", 16, BIG)
        for q in (0.5, long * 0.22, long * 0.41, long * 0.63, long * 0.80, long - 0.5):
            s.ring(a + way * q, way, rad + 0.01, 0.12, 0.03, "steel", 16)
        side = way.cross(UP)  # its wires, tied along it
        s.tube([a + way * 0.6 + side * (rad + 0.05), a + way * long * 0.5 + side * (rad + 0.07), b - way * 0.6 + side * (rad + 0.05)], 0.035, "rubber", 6, SMALL)
    for c in (elbow, wrist):
        s.turned(c - OUT * 0.34, OUT, [(0.0, 0.0), (0.24, 0.0), (0.33, 0.06), (0.33, 0.62), (0.24, 0.68), (0.0, 0.68)], "frame", 20, SMALL)
    hand = (hip - wrist).normalized()
    for e in (-1, 1):  # its hand, shut on nothing
        o = hand.cross(UP) * e
        s.tube([wrist + hand * 0.25, wrist + hand * 0.55 + o * 0.28, wrist + hand * 0.95 + o * 0.26, wrist + hand * 1.15 + o * 0.06], 0.06, "ochre", 8, SMALL)
    way = (elbow - hip).normalized()
    for z in (-KEELS, KEELS):  # a cradle on each keel it goes over
        a, b = (hip, elbow) if z < 0 else (elbow, wrist)
        q = a.lerp(b, (z - a.z) / (b.z - a.z))
        s.box(q.x - 0.32, q.x + 0.32, KEEL - 0.36, KEEL, z - 0.16, z + 0.16, "girder", 0.03, SMALL)
        s.ring(q, (b - a).normalized(), 0.22 if z < 0 else 0.18, 0.16, 0.06, "worn", 16)
    s.beam((elbow.x, BELLY, elbow.z), (elbow.x, y + 0.3, elbow.z), 0.22, 0.22, "girder", SMALL, X)
    # A drum of water in cloth, in two straps.
    o = Vector((-6.9, BELLY - 0.62, 6.5))
    s.turned(o, X, [(0.0, -0.12), (0.34, -0.06), (0.52, 0.08), (0.52, 1.3), (0.52, 2.6), (0.34, 2.76), (0.0, 2.82)], "lagging", 24, BIG)
    for q in (0.5, 2.1):
        s.ring(o + X * q, X, 0.53, 0.12, 0.03, "steel", 24)
        for e in (-0.5, 0.5):
            s.beam(o + X * q + Z * e, (o.x + q, BELLY, o.z + e), 0.12, 0.05, "frame", SMALL, X)
    # And a bale nobody opened, under a net.
    s.quilt((-11.9, BELLY, -6.55), X, Z, OUT, 3.6, 2.1, r, "lagging", 0.62)
    for k in range(7):
        x = -13.5 + k * 0.53
        s.wire((x, BELLY - 0.66, -7.35), (x, BELLY - 0.66, -5.75), 0.018, "rubber")
    for z in (-7.3, -6.8, -6.3, -5.8):
        s.wire((-13.5, BELLY - 0.66, z), (-10.3, BELLY - 0.66, z), 0.018, "rubber")
    # The dish they talked home by, on a mast in the corner, turned to where home was.
    o, far = Vector((16.4, BELLY - 1.75, -6.6)), Vector((0.55, -0.70, -0.45)).normalized()
    s.tube([(o.x, BELLY, o.z), (o.x, o.y, o.z)], 0.10, "frame", 10, SMALL), s.box(o.x - 0.3, o.x + 0.3, BELLY - 0.12, BELLY, o.z - 0.3, o.z + 0.3, "steel", 0.03, SMALL)
    s.turned(o + far * 0.16, far, [(0.10, -0.10), (0.45, -0.02), (0.90, 0.20), (1.20, 0.42), (1.20, 0.45), (0.88, 0.26), (0.45, 0.05), (0.0, 0.0)], "crew", 32, BIG)
    u = far.cross(UP).normalized()
    for k in range(3):
        d = Matrix.Rotation(k * math.tau / 3, 3, far) @ u
        s.wire(o + far * 0.55 + d * 1.05, o + far * 1.35, 0.022, "steel")
    s.plug(o + far * 1.25, o + far * 1.52, 0.09, "frame")


def wells(s, r):
    """Where the boats hung. Each a collar with a ring of catches, all let go, and four arms that held her off."""
    for n, (x, z) in enumerate(WELLS):
        o = Vector((x, BELLY, z))
        s.turned(o, OUT, [(WELL + 0.04, -0.3), (WELL + 0.02, 0.62), (WELL + 0.08, 0.70), (WELL + 0.22, 0.70), (WELL + 0.27, 0.62), (WELL + 0.27, 0.42), (WELL + 0.42, 0.36), (WELL + 0.46, 0.0)], "steel", 40, SMALL)
        s.ring(o + OUT * 0.52, OUT, WELL + 0.275, 0.05, 0.03, "rubber", 40)
        for k in range(12):
            a = (k + 0.5) * math.tau / 12
            d = Vector((math.cos(a), 0, math.sin(a)))
            s.beam(o + d * (WELL + 0.36) + OUT * 0.34, o + d * (WELL + 0.36) + OUT * 0.74, 0.12, 0.10, "frame", SMALL, d)
            if k % 3:
                s.plug(o + d * (WELL + 0.36) + OUT * 0.70, o + d * (WELL + 0.18) + OUT * 0.78, 0.035, "steel")
        for k in range(4):
            a = math.radians(45 + 90 * k)
            d = Vector((math.cos(a), 0, math.sin(a)))
            foot, knee = o + d * (WELL + 0.55) + OUT * 0.08, o + d * (WELL + 0.98) + OUT * 0.62
            open_ = 0.75 if (k + n) % 4 else 0.15  # one never opened far
            s.box(foot.x - 0.17, foot.x + 0.17, BELLY - 0.12, BELLY, foot.z - 0.17, foot.z + 0.17, "frame", 0.03, SMALL)
            s.tube([foot, knee], 0.085, "ochre", 8, SMALL), s.plug(knee - d * 0.02 + OUT * -0.09, knee + OUT * 0.09, 0.12, "steel", 10)
            s.tube([knee, knee + d * open_ * 0.5 + OUT * 0.55, knee + d * (open_ * 0.5 - 0.28) + OUT * 0.95], 0.07, "ochre", 8, SMALL)
        for e in (-1, 1):  # something to hold while one goes in
            q = o + X * e * 1.72
            s.tube([q - Z * 0.5, q - Z * 0.5 + OUT * 0.22, q + Z * 0.5 + OUT * 0.22, q + Z * 0.5], 0.035, "ochre", 6, SMALL)
        s.sign(str(n + 1), s.place(Vector((13.45, BELLY - 0.02, z + (0.85 if z > 0 else -0.85)))), s.turn @ X, s.turn @ Z, 0.8)


def sides(s, r):
    """Plate stood off the hull on frames, to be holed instead of it; and behind that, cloth. No two lengths alike."""
    for x0, x1, y0, y1, z0, z1 in ((A + 0.36, B - 0.36, BELLY + 0.05, ROOF - 0.05, H - 0.50, H - 0.42), (A + 0.36, B - 0.36, BELLY + 0.05, ROOF - 0.05, -H + 0.42, -H + 0.50),
                                   (A + 0.42, A + 0.50, BELLY + 0.05, ROOF - 0.05, -H + 0.4, H - 0.4), (B - 0.50, B - 0.42, BELLY + 0.05, ROOF - 0.05, -H + 0.4, H - 0.4)):
        s.box(x0, x1, y0, y1, z0, z1, "guts", 0, BIG)
    for sz in (-1, 1):
        n, t = Vector((0, 0, sz)), Vector((sz, 0, 0))
        for k, (a, b) in enumerate(zip(STOPS, STOPS[1:])):
            for low, high in ((BELLY + (0.18 if (k * 5 + sz) % 4 else -0.30), 1.12), (1.16, ROOF - 0.12)):  # some lengths were lapped over the edge
                top = low > 0
                kind = {(1, 3, True): "gone", (-1, 8, True): "gone", (-1, 2, True): "cells", (-1, 3, True): "cells", (-1, 4, True): "cells", (-1, 6, False): "cloth", (1, 1, False): "cloth"}.get((sz, k, top), "")
                o = Vector(((a + b) / 2, (low + high) / 2, sz * H))
                w, h = b - a - 0.05, high - low
                if kind in ("gone", "cloth"):
                    back = -0.42 if kind == "gone" else -0.12
                    s.quilt(o + n * back, t, UP, n, w - 0.12, h - 0.06, r)
                    for y in (low + h * 0.25, low + h * 0.75):
                        s.beam((a + 0.05, y, sz * (H - 0.29 if kind == "gone" else H + 0.01)), (b - 0.05, y, sz * (H - 0.29 if kind == "gone" else H + 0.01)), 0.07, 0.03, "frame")
                    continue
                out = n * r.uniform(-0.03, 0.02)
                s.slab([o + out - t * w / 2 - UP * h / 2, o + out + t * w / 2 - UP * h / 2, o + out + t * w / 2 + UP * h / 2, o + out - t * w / 2 + UP * h / 2], 0.05, "shell", BIG)
                if kind == "cells":
                    s.slab([o + n * 0.07 - t * (w / 2 - 0.15) - UP * (h / 2 - 0.2), o + n * 0.07 + t * (w / 2 - 0.15) - UP * (h / 2 - 0.2), o + n * 0.07 + t * (w / 2 - 0.15) + UP * (h / 2 - 0.2), o + n * 0.07 - t * (w / 2 - 0.15) + UP * (h / 2 - 0.2)], 0.05, "cells", BIG)
                for e in (-1, 1):
                    for f in (-1, 0, 1):
                        q = o + t * e * (w / 2 - 0.09) + UP * f * (h / 2 - 0.10) + n * 0.02
                        s.plug(q, q + n * 0.04, 0.04, "steel")
        for x in STOPS:
            s.beam((x, BELLY + 0.1, sz * (H - 0.10)), (x, ROOF - 0.05, sz * (H - 0.10)), 0.05, 0.62, "girder", SMALL, n)
        # A rail to go along by, and a line of small things where the frames are.
        for x0, x1 in ((-14.6, -9.2), (-8.8, 2.5), (6.7, 15.0)):
            s.wire((x0, 1.14, sz * (H + 0.16)), (x1, 1.14, sz * (H + 0.16)), 0.028, "ochre")
            for k in range(int((x1 - x0) / 1.35) + 1):
                x = x0 + (x1 - x0) * k / int((x1 - x0) / 1.35)
                s.beam((x, 1.14, sz * H), (x, 1.14, sz * (H + 0.17)), 0.05, 0.05, "steel")
        for x, y in ((-12.0, 3.1), (-6.3, 0.4), (0.75, 3.3), (6.85, -0.6), (12.55, 2.6)):
            s.box(x - 0.17, x + 0.17, y - 0.24, y + 0.24, sz * H, sz * (H + 0.20), "stores", 0.03, SMALL)
            s.tube([(x, y - 0.24, sz * (H + 0.08)), (x, BELLY + 0.2, sz * (H + 0.08))], 0.035, "pipe", 6, SMALL)
        # Warm water went round the outside of it in cloth, with a bend in it to let it stretch; and what they kept out of doors.
        y, x0, x1 = (3.05, -14.2, -3.6) if sz > 0 else (0.15, 0.7, 11.4)
        z = sz * (H + 0.30)
        bend_ = x0 + (x1 - x0) * 0.62
        s.tube([(x0, y, sz * (H - 0.1)), (x0, y, z), (bend_, y, z), (bend_, y - 0.75, z), (bend_ + 0.9, y - 0.75, z), (bend_ + 0.9, y, z), (x1, y, z), (x1, y, sz * (H - 0.1))], 0.16, "lagging", 12, SMALL)
        for q in (0.06, 0.20, 0.33, 0.46, 0.58, 0.78, 0.93):
            x = x0 + (x1 - x0) * q
            s.ring((x, y, z), X, 0.17, 0.09, 0.025, "steel", 14), s.beam((x, y, sz * H), (x, y, z), 0.07, 0.07, "frame", SMALL, X)
        for x0, x1, y0, y1, d, mat in ((13.1, 14.9, -0.95, 0.85, 0.62, "stores"), (-11.8, -9.3, -1.0, 0.35, 0.48, "works")) if sz > 0 else ((-14.6, -12.7, 1.35, 3.55, 0.55, "works"), (15.3, 17.0, -1.0, 0.9, 0.42, "door")):
            s.box(x0, x1, y0, y1, sz * H, sz * (H + d), mat, 0.05, SMALL)
            s.box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, sz * (H + d), sz * (H + d + 0.05), "shell", 0.02, SMALL)
            for y in (y0 + 0.3, y1 - 0.3):
                s.beam((x0 + 0.05, y, sz * (H + d + 0.07)), (x0 + 0.42, y, sz * (H + d + 0.07)), 0.09, 0.05, "steel", SMALL, UP)
            s.wire((x1 - 0.28, y0 + 0.5, sz * (H + d + 0.15)), (x1 - 0.28, y1 - 0.5, sz * (H + d + 0.15)), 0.022, "ochre")
        ports(s, sz, n)
        edge(s, sz, n, r)
        for x_ in (x0_ for x0_ in PIPE[sz]):  # it goes in through a plate, with a collar
            s.box(x_ - 0.34, x_ + 0.34, *HIGH[sz], *sorted((sz * (H + 0.03), sz * (H + 0.09))), "frame", 0.02, SMALL)
            s.turned((x_, sum(HIGH[sz]) / 2, sz * (H + 0.08)), n, [(0.27, 0.0), (0.27, 0.05), (0.21, 0.08), (0.155, 0.08)], "girder", 20, SMALL)
            for u in (-0.27, 0.27):
                for v in (HIGH[sz][0] + 0.07, HIGH[sz][1] - 0.07):
                    s.plug((x_ + u, v, sz * (H + 0.08)), (x_ + u, v, sz * (H + 0.13)), 0.035, "steel")
        s.turned((13.6, 2.5, sz * H), n, [(0.0, 0.0), (0.62, 0.0), (0.62, 0.10), (0.50, 0.16), (0.0, 0.19)], "door", 24, SMALL)
        for k in range(10):
            q = Vector((13.6 + 0.56 * math.cos(k * math.tau / 10), 2.5 + 0.56 * math.sin(k * math.tau / 10), sz * (H + 0.10)))
            s.plug(q, q + n * 0.05, 0.035, "steel")
    for x, e in ((A, -1), (B, 1)):  # and the two ends of it
        n, t = Vector((e, 0, 0)), Vector((0, 0, -e))
        cut = (-H + 0.8, -4.3, -1.2, 3.1, H - 0.8) if e < 0 else (-H + 0.8, -2.0, 1.6, H - 0.8)
        for k, (a, b) in enumerate(zip(cut, cut[1:])):
            for low, high in ((BELLY + 0.18, ROOF - 0.12),) if k % 2 == 0 else ((BELLY + 0.18, 1.12), (1.16, ROOF - 0.12)):
                p = [Vector((x, low, a + 0.03)), Vector((x, low, b - 0.03)), Vector((x, high, b - 0.03)), Vector((x, high, a + 0.03))]
                s.slab(p, 0.05, "shell", BIG)
        for z in cut[1:-1]:
            s.beam((x + e * 0.02, BELLY + 0.1, z), (x + e * 0.02, ROOF - 0.05, z), 0.14, 0.14, "girder", SMALL, n)
        for z in (cut[1] + 0.5, cut[2] - 0.5):
            for k in range(6):
                y = -0.9 + k * 0.8
                s.wire((x + e * 0.16, y, z - 0.22), (x + e * 0.16, y, z + 0.22), 0.022, "ochre")
                for q in (-0.22, 0.22):
                    s.wire((x, y, z + q), (x + e * 0.16, y, z + q), 0.022, "ochre")
    for sx, x in ((-1, A), (1, B)):  # the corners: a post in each, that the whole weight of it goes up by
        for sz in (-1, 1):
            c = 0.80
            q = [(x, sz * (H - c)), (x - sx * c, sz * H), (x - sx * (c + 0.16), sz * H), (x - sx * (c + 0.16), sz * (H - 0.2)), (x - sx * 0.2, sz * (H - c - 0.16)), (x, sz * (H - c - 0.16))]
            rows = [BELLY - 0.05, BELLY + 0.35, 1.14, ROOF - 0.3, ROOF + 0.05]
            v = [(a, y, b) for y in rows for a, b in q]
            m = len(q)
            s.put(v, [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(rows) - 1) for k in range(m)], "post", SMALL)
            for y in (BELLY + 0.15, 1.14, ROOF - 0.15):
                s.beam((x + sx * 0.02, y, sz * (H - c - 0.1)), (x - sx * (c + 0.1), y, sz * (H + 0.02)), 0.10, 0.30, "girder", SMALL, UP)
    for y in (BELLY + 0.02, ROOF - 0.02):  # rolled angle, all round its two edges
        for sz in (-1, 1):  # in the lengths it came in, no two quite in line, and gone where a plate was lapped over it
            for k, (a, b) in enumerate(spans(A + 0.8, B - 0.8, STOPS)):
                if y < 0 and (k * 5 + sz) % 4 == 0 or (k, sz, y > 0) in ((7, 1, True), (3, -1, True)):
                    continue
                d, o = r.uniform(-0.035, 0.035), r.uniform(-0.03, 0.03)
                s.beam((a + 0.04, y + d, sz * (H - 0.06 + o)), (b - 0.04, y + d, sz * (H - 0.06 + o)), 0.24, 0.26, "post")
                s.box(b - 0.16, b + 0.16, y - 0.15, y + 0.15, *sorted((sz * (H + 0.06), sz * (H + 0.12))), "girder", 0.02, SMALL)
        for a, b in (((A + 0.06, y, -H + 0.8), (A + 0.06, y, H - 0.8)), ((B - 0.06, y, -H + 0.8), (B - 0.06, y, H - 0.8))):
            s.beam(a, b, 0.24, 0.26, "post")


PIPE = {1: (-14.2, -3.6), -1: (0.7, 11.4)}  # where the warm water goes in, on either side, and how high
HIGH = {1: (2.71, 3.39), -1: (-0.19, 0.49)}
EYE = 1.62
NAME = 1.067  # so high that the two frames it runs over fall between its letters


def ports(s, sz, n):
    """Small round windows at the height of a face, one to a bunk or thereabouts. They have been shut from within since the last of them went."""
    for k, (a, b) in enumerate(zip(STOPS, STOPS[1:])):
        if (sz, k) in ((1, 3), (-1, 8), (-1, 2), (-1, 3), (-1, 4), (1, 10)):
            continue
        for x in ((a + b) / 2 + d * (b - a) for d in ((-0.24, 0.24) if b - a > 2.0 else (0.0,))):
            if sz < 0 and -14.9 < x < -12.4:
                continue
            o = Vector((x, EYE, sz * (H + 0.02)))  # clear of the plate, or that would lie over the glass
            s.turned(o, n, [(0.33, 0.0), (0.33, 0.085), (0.29, 0.115), (0.225, 0.115), (0.205, 0.075)], "frame", 20, SMALL)
            s.turned(o + n * 0.075, n, [(0.215, 0.0), (0.215, 0.010), (0.0, 0.012)], "glass", 20, SMALL)
            for q in range(8):
                c = q * math.tau / 8 + 0.2
                p = o + Vector((0.285 * math.cos(c), 0.285 * math.sin(c), 0)) + n * 0.10
                s.plug(p, p + n * 0.035, 0.02, "steel")
            s.beam((x - 0.30, EYE + 0.40, sz * (H + 0.06)), (x + 0.30, EYE + 0.40, sz * (H + 0.06)), 0.03, 0.16, "girder", SMALL, UP)


def edge(s, sz, n, r):
    """Its lower edge is where the boats came in under, and everything they needed was hung there: pads to take a knock, hoops to swing round by, a hoist, a
    locker let into it, and three pipes led over because there was no room to lead them through."""
    z = sz * (H + 0.02)
    for x0, x1 in ((7.2, 9.4), (10.1, 11.8), (-12.0, -10.3)) if sz > 0 else ((-8.6, -6.9), (6.9, 9.3), (14.0, 15.6)):
        c = Vector((x0, BELLY - 0.18, z + sz * 0.10))
        s.turned(c, X, [(0.0, 0.0), (0.16, 0.0), (0.25, 0.06), (0.25, x1 - x0 - 0.06), (0.16, x1 - x0), (0.0, x1 - x0)], "rubber", 14, SMALL)
        for q in (0.35, x1 - x0 - 0.35):
            s.ring(c + X * q, X, 0.26, 0.12, 0.04, "steel", 14)
            s.beam((x0 + q, BELLY + 0.35, sz * (H + 0.05)), (x0 + q, BELLY - 0.10, sz * (H + 0.05)), 0.14, 0.07, "girder", SMALL, n)
    for x in (-5.4, 5.6) if sz > 0 else (3.6, -10.9):  # two hoops, and rungs between
        for e in (-0.28, 0.28):
            s.tube([(x + e, -0.2, sz * H), (x + e, -0.2, sz * (H + 0.26)), (x + e, BELLY - 0.95, sz * (H + 0.26)), (x + e, BELLY - 0.95, sz * (H - 0.55)), (x + e, BELLY, sz * (H - 0.55))], 0.035, "ochre", 8, SMALL)
        for q in range(5):
            y = -0.45 - q * 0.38
            s.wire((x - 0.28, y, sz * (H + 0.26)), (x + 0.28, y, sz * (H + 0.26)), 0.022, "ochre")
    x = -8.0 if sz > 0 else 12.6  # the hoist: a post in a socket, an arm swung in along the edge, a sheave with no rope on it
    s.box(x - 0.3, x + 0.3, BELLY - 0.10, BELLY + 0.9, *sorted((sz * (H - 0.05), sz * (H + 0.34))), "frame", 0.04, SMALL)
    s.tube([(x, BELLY + 0.6, z + sz * 0.16), (x, BELLY - 1.55, z + sz * 0.16)], 0.10, "ochre", 12, SMALL)
    s.tube([(x, BELLY - 1.45, z + sz * 0.16), (x + sz * 2.5, BELLY - 1.70, z + sz * 0.12)], 0.085, "ochre", 10, SMALL)
    s.tube([(x, BELLY - 0.62, z + sz * 0.16), (x + sz * 1.35, BELLY - 1.55, z + sz * 0.14)], 0.05, "ochre", 8, SMALL)
    s.turned((x + sz * 2.5, BELLY - 1.60, z + sz * 0.06), n, [(0.0, 0.0), (0.20, 0.0), (0.20, 0.03), (0.15, 0.05), (0.15, 0.09), (0.20, 0.11), (0.20, 0.14), (0.0, 0.14)], "steel", 18, SMALL)
    a, b = (13.0, 14.9) if sz > 0 else (-4.2, -1.9)  # the locker
    s.box(a, b, BELLY - 0.42, BELLY + 0.10, *sorted((sz * (H - 0.75), sz * (H + 0.30))), "stores", 0.06, SMALL), s.box(a + 0.08, b - 0.08, BELLY - 0.47, BELLY - 0.42, *sorted((sz * (H - 0.68), sz * (H + 0.23))), "shell", 0.02, SMALL)
    for q in (a + 0.4, b - 0.4):
        s.box(q - 0.09, q + 0.09, BELLY - 0.34, BELLY - 0.16, *sorted((sz * (H + 0.30), sz * (H + 0.36))), "steel", 0.015, SMALL)
    for k in range(3):  # and the pipes
        x, up = (1.0 if sz < 0 else -6.4) + k * 0.27, 0.9 - k * 0.22
        inner = sz * (H - 1.25)
        s.tube([(x, up, sz * H), (x, up, z + sz * 0.15), (x, BELLY - 0.24, z + sz * 0.15), (x, BELLY - 0.24, inner), (x, BELLY, inner)], 0.075, "lagging" if k == 1 else "pipe", 10, SMALL)
        s.turned((x, up, sz * (H + 0.02)), n, [(0.13, 0.0), (0.13, 0.05), (0.08, 0.06)], "steel", 12, SMALL)
    x = 1.0 if sz < 0 else -6.4
    for y in (0.2, -0.75):
        s.beam((x - 0.14, y, z + sz * 0.23), (x + 0.68, y, z + sz * 0.23), 0.08, 0.03, "frame", SMALL, UP)
        for q in (x - 0.12, x + 0.66):
            s.beam((q, y, sz * H), (q, y, z + sz * 0.24), 0.08, 0.04, "frame", SMALL, UP)


def roof(s, r):
    """The water they drank, wrapped against the cold and in the way of the sun; what is left of the shaft; and the way down."""
    from tom import rounded, steps
    x0, x1 = STAIR[0] - 3.0, STAIR[0] + 3.0
    for a, b, za, zb in ((A + 0.8, x0, -H + 0.8, H - 0.8), (x1, B - 0.8, -H + 0.8, H - 0.8), (x0, x1, -H + 0.8, -2.0), (x0, x1, 2.0, H - 0.8)):
        s.flat((0, ROOF, 0), Z, X, steps(za, zb), steps(a, b), "lid")
    s.pierced((STAIR[0], ROOF, 0), Z, X, 4.0, 6.0, [(b, a) for a, b in rounded(STAIR[1] + 0.06, STAIR[2] + 0.06, 0.38, 5)][::-1], "lid", 0.40)
    for y0, y1, mat in ((ROOF, ROOF + 0.18, "steel"),):
        s.rim((STAIR[0], y0, 0), Z, X, [(b, a) for a, b in rounded(STAIR[1] + 0.06, STAIR[2] + 0.06, 0.38, 5)][::-1], 0.18, y1 - y0, mat)
    # Its lid, thrown back on two hinges, ribbed inside.
    c, lean = Vector((STAIR[0], ROOF + 0.95, -STAIR[2] / 2 - 0.50)), Matrix.Rotation(math.radians(-14), 3, "X")
    P = lambda a, b, d: c + lean @ Vector((a, b, d))
    s.slab([P(-2.05, -0.87, 0), P(2.05, -0.87, 0), P(2.05, 0.87, 0), P(-2.05, 0.87, 0)], 0.06, "works", SMALL)
    for x in (-1.4, 0.0, 1.4):
        s.beam(P(x, -0.85, 0.06), P(x, 0.85, 0.06), 0.06, 0.10, "girder", SMALL, lean @ Z)
    for a, b in ((-0.84, -2.05), (0.84, -2.05)):
        s.beam(P(b, a, 0.06), P(-b, a, 0.06), 0.06, 0.10, "girder", SMALL, lean @ Z)
    for x in (-1.2, 1.2):
        s.box(STAIR[0] + x - 0.2, STAIR[0] + x + 0.2, ROOF, ROOF + 0.24, c.z - 0.05, c.z + 0.28, "frame", 0.03, SMALL)
    # Six tanks. Two were changed for others in their time, and one lost its cloth.
    for sx, x in ((-1, -9.6), (1, 11.0)):
        for k, z in enumerate((-5.3, 0.0, 5.3)):
            wide, deep, bare = 8.6, 1.35, (sx, k) in ((-1, 0), (1, 1))
            o = Vector((x, ROOF + 1.55, z))
            s.turned(o - X * wide / 2, X, [(0.0, -0.55), (0.55, -0.50), (1.05, -0.28), (deep, 0.15), *[(deep, 0.15 + (wide - 0.3) * q / 4) for q in range(1, 4)], (deep, wide - 0.15), (1.05, wide + 0.28), (0.55, wide + 0.50), (0.0, wide + 0.55)], "scoured" if bare else "lagging", 40, BIG)
            for q in (-3.6, -2.9, -1.4, 0.0, 1.5, 2.9, 3.7):
                s.ring(o + X * q, X, deep + 0.02, 0.10 if abs(q) not in (2.9, 0.0) else 0.24, 0.05, "steel" if abs(q) not in (2.9, 0.0) else "girder", 36)
            for q in (-2.9, 0.0, 2.9):
                for e in (-1, 1):
                    s.slab([(x + q - 0.16, ROOF, z + e * 1.15), (x + q + 0.16, ROOF, z + e * 1.15), (x + q + 0.12, ROOF + 0.95, z + e * 1.22), (x + q - 0.12, ROOF + 0.95, z + e * 1.22)], 0.06, "girder", SMALL)
                s.box(x + q - 0.17, x + q + 0.17, ROOF, ROOF + 0.24, z - 1.15, z + 1.15, "girder", 0.02, SMALL)
            s.tube([(x - sx * 4.9, ROOF + 0.7, z), (x - sx * 5.35, ROOF + 0.7, z), (x - sx * 5.35, ROOF + 0.12, z), (x - sx * 5.35, ROOF + 0.12, z * 0.55), (x - sx * 5.35, ROOF - 0.2, z * 0.55)], 0.09, "pipe", 10, SMALL)
            # A valve in the leg of it, and the wheel it is shut by.
            v = Vector((x - sx * 5.35, ROOF + 0.42, z))
            s.turned(v - UP * 0.17, UP, [(0.0, 0.0), (0.15, 0.0), (0.15, 0.035), (0.10, 0.05), (0.13, 0.17), (0.10, 0.29), (0.15, 0.305), (0.15, 0.34), (0.0, 0.34)], "door", 14, SMALL)
            s.plug(v, v - X * sx * 0.30, 0.045, "steel"), s.ring(v - X * sx * 0.29, X, 0.15, 0.03, 0.03, "ochre" if k == 1 else "steel", 18)
            for t in (Z, UP):
                s.beam(v - X * sx * 0.29 - t * 0.15, v - X * sx * 0.29 + t * 0.15, 0.025, 0.02, "ochre" if k == 1 else "steel", SMALL, X)
    # The other end of the shaft, pulled off short.
    w, tall = 4.15, random.Random(4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            h = tall.uniform(1.6, 3.4)
            tall.uniform(0, 1), tall.uniform(0, 1)
            x, z = sx * w, sz * w
            s.box(x - 0.8, x + 0.8, ROOF, ROOF + 0.10, z - 0.8, z + 0.8, "post", 0.02, SMALL)
            for ox, oz, much in ((1, 0, 1.0), (-1, 0, 0.8), (0, 1, 0.9), (0, -1, 0.7)):
                s.sheet((x + ox * 0.50, ROOF + 0.05, z + oz * 0.50), Vector((abs(oz), 0, abs(ox))), UP, (ox, 0, oz), 0.96, h * much * 0.62, "post", r, 14, 0.06, 1.15, 0.95, col=0.087, nick=0.13)
    for k, (n, t) in ((k, q) for k, q in enumerate(((X, -Z), (Z, X), (-X, Z), (-Z, -X))) if k):
        a = -w + 0.6
        for wide, h in ((r.uniform(2.2, 3.4), r.uniform(1.0, 2.4)), (None, r.uniform(0.7, 1.6))):
            b = w - 0.6 if wide is None else a + wide
            s.sheet(n * w + UP * ROOF + t * (a + b) / 2, t, UP, n, b - a - 0.02, h, "crew" if k == 2 else "works", r, 7, 0.04, r.uniform(0.6, 1.4), 0.40)
            a = b
        s.beam(n * (w - 0.1) - t * (w - 0.6) + UP * (ROOF + 0.12), n * (w - 0.1) + t * (w - 0.6) + UP * (ROOF + 0.12), 0.16, 0.24, "girder", SMALL, UP)
    for x, z in ((-4.4, 7.0), (0.6, 7.2), (5.0, 7.0), (-4.4, -7.0), (3.4, -7.2)):
        s.box(x - 0.55, x + 0.55, ROOF, ROOF + 0.22, z - 0.4, z + 0.4, "stores", 0.04, SMALL)
    for z in (-H + 0.35, H - 0.35):
        for k in range(15):
            x = A + 1.6 + k * (B - A - 3.2) / 14
            s.beam((x - 0.2, ROOF + 0.16, z), (x + 0.2, ROOF + 0.16, z), 0.06, 0.06, "steel"), s.beam((x, ROOF, z), (x, ROOF + 0.16, z), 0.06, 0.06, "steel", SMALL, X)


def dark(s):
    """What is seen in at the window and the wells while the rooms themselves are not there to be seen."""
    x0, x1, z, y0, y1 = 3.6, 17.2, 4.4, BELLY + 0.02, 3.0
    s.flat((x0, y1, -z), X, Z, [0, 4, 8, 11, x1 - x0], [0, 3, 6, 2 * z], "inner")
    for o, u, w in (((x0, y0, z), Z * -1, 2 * z), ((x1, y0, -z), Z, 2 * z), ((x1, y0, z), X * -1, x1 - x0), ((x0, y0, -z), X, x1 - x0)):
        s.flat(o, u, UP, [0, w / 3, w * 2 / 3, w], [0, (y1 - y0) / 2, y1 - y0], "inner")


def home(s):
    r = random.Random(23)
    s.on("Home")
    belly(s, r), under(s, r), wells(s, r), sides(s, r), roof(s, r)
    # And on both its long sides, the way up a ship coming in sees it, between one frame and the next.
    for sz in (-1, 1):
        s.sign("LONG TOM", s.place(Vector((4.6, 2.55, sz * (H + 0.06)))), Vector((sz, 0, 0)), UP, NAME)
    s.sign("LONG TOM", s.place(Vector((A - 0.05, 2.45, 0.9))), s.turn @ Z, s.turn @ UP, 0.95)
    s.on("Lived")
    dark(s)
