"""The floors of the weigh house: plates, rails to hook a strap into, and the two pans. Drawn for tools/blender/weigh_house.py, in its axes. What wore them is not
drawn here: that is one picture of the whole floor, tools/weigh_plan.py."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import mark  # noqa: E402
from parts import rounded, up  # noqa: E402
from shapes import at  # noqa: E402
from weigh_walls import band, holed, proud  # noqa: E402

X, Z, G, BARS = 7.0, 8.0, 5.0, 2.0
PANS = [(-2.2, -1.6), (-0.4, 5.4)]
RAILS = [(-4.0, -7.5, 1.7), (4.0, -7.5, 0.9)]  # along the hall: x, from, to
ACROSS = [(3.36, -6.5, 6.5)]                   # and in the pen, across it: z, from, to
WIDE = 0.092


def cut_out(rects, hole):
    """What is left of plates (x0, z0, x1, z1) when a hole is cut in the floor."""
    a, b, c, d = hole
    out = []
    for x0, z0, x1, z1 in rects:
        if x1 <= a or x0 >= c or z1 <= b or z0 >= d:
            out.append((x0, z0, x1, z1))
            continue
        for r in ((x0, z0, x1, min(z1, b)), (x0, max(z0, d), x1, z1), (x0, max(z0, b), min(x1, a), min(z1, d)), (max(x0, c), max(z0, b), x1, min(z1, d))):
            if r[2] - r[0] > 0.02 and r[3] - r[1] > 0.02:
                out.append(r)
    return out


def flat_head(p, w, r=0.013, mat="wh_bolt"):
    """A sunk screw in a floor, facing +y: its cup and its head."""
    first = len(p.bm.faces)
    p.lathe("shadow", w, [(r * 1.40, 0.0005), (r * 0.98, 0.0005)], 8)
    p.lathe(mat, w, [(r * 0.98, 0.0008), (0, 0.0006)], 8)
    proud(p, first, w @ Vector((0, -r, 0)))


def plates(p, rects, y, seed, mat="wh_deck"):
    q = random.Random(seed)
    joints = {tuple(round(v, 3) for v in e) for x0, z0, x1, z1 in rects for e in ((x0, z0, x1, z0), (x0, z0, x0, z1), (x1, z0, x1, z1), (x0, z1, x1, z1))}
    for a, b, c, d in sorted(joints):  # the dark under its joints, and only there
        p.box("gate_kick", at((a + c) / 2, y - 0.012, (b + d) / 2), (c - a + 0.016, 0.006, d - b + 0.016), 0)
    for x0, z0, x1, z1 in rects:
        h = y + q.uniform(-0.0012, 0.0)
        p.box(mat, at((x0 + x1) / 2, h - 0.0045, (z0 + z1) / 2), (x1 - x0 - 0.006, 0.009, z1 - z0 - 0.006), 0.0025)
        if x1 - x0 > 0.35 and z1 - z0 > 0.35:
            nx = max(1, round((x1 - x0 - 0.11) / 0.62))
            for k in range(nx + 1):
                for z in (z0 + 0.050, z1 - 0.050):
                    if q.random() > 0.03:
                        flat_head(p, at(x0 + 0.055 + (x1 - x0 - 0.11) * k / nx, h, z), 0.011)


def eye(p, w):
    """Where a pan is lifted by: a cup, and a bar across it to take a hook."""
    p.lathe("wh_steel", w, [(0.062, 0.0006), (0.050, 0.0006), (0.049, -0.002)], 18)
    p.lathe("shadow", w, [(0.049, -0.0002), (0, -0.0002)], 18)
    p.box("wh_steel", w @ at(0, 0.0008, 0), (0.094, 0.0030, 0.017), 0.001)


def floor(pivot):
    p = fit.Raw("HouseFloor")
    rects = []
    for j in range(16):
        z = -8 + j
        off = 1.0 if j % 2 else 0.0
        xs = [-7.0, *[x for x in (-5 + off + 2 * k for k in range(-1, 7)) if -6.5 < x < 6.5], 7.0]
        rects += [(a, z, b, z + 1) for a, b in zip(xs, xs[1:])]
    for x, z in PANS:
        rects = cut_out(rects, (x - 1.08, z - 1.08, x + 1.08, z + 1.08))
    h = WIDE / 2 + 0.002
    for x, a, b in RAILS:
        rects = cut_out(rects, (x - h, a, x + h, b))
    for z, a, b in ACROSS:
        rects = cut_out(rects, (a, z - h, b, z + h))
    plates(p, rects, 0.0, 3)
    face_up = at(0, 0, 0, 0, -90)  # x along x, y towards the door, facing up
    for x, a, b in RAILS:
        cuts = [a, a + 3.0, a + 6.0, b]
        for c, d in zip(cuts, cuts[1:]):
            if d - c > 0.3:
                holed(p, "wh_rail", at(x, -0.0125, 0, -90) @ face_up, c + 0.004, d - 0.004, 0.0, WIDE - 0.004, 0.012, 0.10, 0.0165, 0.030, 0.014)
    for z, a, b in ACROSS:
        for c, d in zip((a, a + 4.3, a + 8.6), (a + 4.3, a + 8.6, b)):
            holed(p, "wh_rail", at(0, -0.0125, z) @ face_up, c + 0.004, d - 0.004, 0.0, WIDE - 0.004, 0.012, 0.10, 0.0165, 0.030, 0.014)
    for k, (x, z) in enumerate(PANS):
        for a, b, c, d in ((0, -1.04, 2.16, 0.08), (0, 1.04, 2.16, 0.08), (-1.04, 0, 0.08, 2.0), (1.04, 0, 0.08, 2.0)):
            p.box("wh_lip", at(x + a, -0.008, z + b), (c, 0.022, d), 0.003)
        for a, b in ((-1.04, -0.70), (-1.04, 0.0), (-1.04, 0.70), (1.04, -0.70), (1.04, 0.0), (1.04, 0.70), (-0.70, -1.04), (0.0, -1.04), (0.70, -1.04), (-0.70, 1.04), (0.0, 1.04), (0.70, 1.04)):
            flat_head(p, up(x + a, 0.003, z + b), 0.011)
        p.slab("wh_pan", up(x, -0.004, z), rounded(1.968, 1.968, 0.035, 4), 0.020, 0.004)
        for a in (-0.76, 0.76):
            for b in (-0.76, 0.76):
                eye(p, at(x + a, 0.006, z + b, 45 if a * b > 0 else -45))
        for a, b, c, d in ((0, -0.935, 1.93, 0.050), (0, 0.935, 1.93, 0.050), (-0.935, 0, 0.050, 1.82), (0.935, 0, 0.050, 1.82)):  # a line not to stand on
            p.box("wh_line", at(x + a, 0.0063, z + b), (c, 0.0012, d), 0)
        mark(p, up(x - 0.42 * (1 - 2 * k), 0.006, z - 0.60, 180 * (1 - k)), f"pan{k + 1}", 0.17)
        mark(p, up(x + 0.52 * (1 - 2 * k), 0.006, z - 0.60, 180 * (1 - k)), "stand", 0.13)
        mark(p, up(x, 0.006, z, 40 + 90 * k), f"lain{k + 1}", 1.40)
        mark(p, up(x + 0.1, 0.006, z + 0.2, 80), "drag1", 0.42)
        mark(p, up(x - 0.2, 0.006, z - 0.3, 15), "drag2", 0.36)
    # The beam lies under this, from the one to the other.
    (x0, z0), (x1, z1) = PANS
    d = Vector((x1 - x0, 0, z1 - z0)).normalized()
    a, b = Vector((x0, 0, z0)) + d * (1.09 / d.z), Vector((x1, 0, z1)) - d * (1.09 / d.z)
    turn, long = math.degrees(math.atan2(d.x, d.z)), (b - a).length
    for k in range(4):
        c = a + d * (long * (k + 0.5) / 4)
        w = at(c.x, 0.0015, c.z, turn)
        p.box("wh_lid", w, (0.46, 0.010, long / 4 - 0.006), 0.002)
        for x in (-0.19, 0.19):
            for z in (-0.40, 0.0, 0.40):
                flat_head(p, w @ up(x, 0.005, z), 0.011)
    # Two rims let down where they always were, coming in and in the corner by the big lots.
    mark(p, up(0.9, 0.0, -4.0, 20), "lain1", 1.40)
    mark(p, up(-4.6, 0.0, -5.6), "lain2", 1.40)
    # The straps of the last lot, still hooked in where they were let go.
    left_lying(p)
    return p


def left_lying(p):
    for x, z, way, long, seed in ((-3.15, 3.36, 1, 1.5, 3), (-4.45, 3.36, 1, 1.15, 8)):
        q = random.Random(seed)
        a, pts = q.uniform(-0.3, 0.3), [Vector((x, 0.012, z)), Vector((x, 0.020, z + 0.04 * way))]
        for k in range(1, 17):
            a += q.uniform(-0.34, 0.34)
            c = pts[-1]
            pts.append(Vector((c.x + math.sin(a) * long / 16, 0.0060 + 0.012 * max(0.0, math.sin(k * 1.1 + seed)) ** 3, c.z + math.cos(a) * way * long / 16)))
        band(p, "wh_web", pts, (1, 0, 0), 0.046, 0.0045)
        p.box("wh_steel", at(x, 0.010, z), (0.062, 0.016, 0.036), 0.003)
        p.box("wh_steel", at(pts[-1].x, 0.012, pts[-1].z, math.degrees(a)), (0.066, 0.018, 0.052), 0.003)


def gallery():
    """Its deck: the same plates, laid on the girder's floor beams."""
    p = fit.Raw("HouseGallery")
    rects = []
    for j, (z0, z1) in enumerate(((BARS + 0.004, 3.0), (3.0, 4.0), (4.0, 5.0), (5.0, 6.0), (6.0, 7.0), (7.0, 8.0))):
        off = 1.0 if j % 2 else 0.0
        xs = [-7.0, *[x for x in (-5 + off + 2 * k for k in range(-1, 7)) if -6.5 < x < 6.5], 7.0]
        rects += [(a, z0, b, z1) for a, b in zip(xs, xs[1:])]
    plates(p, rects, G, 6)
    mark(p, up(-3.2, G, 4.4, 30), "lain2", 1.40)
    mark(p, up(0.1, G, 6.62, 8), "scuff", 0.34)
    return p
