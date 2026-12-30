"""The storm room behind the welded door, where forty people slept for a hundred years and one of them had the day.

blender --background --factory-startup --python tools/blender/forty_room.py -- <work.blend> [quick]
Its own axes are MillFortyRoom's: x to the right as one comes in, y up, z from the door to the far end. What can be bumped into is in
mill/mill_forty_room.gd, and nothing here stands more than a hand's breadth out of that. The leaves are the commons'; those who lie here are
tools/blender/folk_beds.py's, and their covers fall over the rail that is drawn here.

What it is: see "The same room, as it is made" in docs/superpowers/specs/2026-12-29-the-last-door.md.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import shapes  # noqa: E402
import fit  # noqa: E402
from fit import Raw, mark  # noqa: E402
from parts import FACE, bezel, curve, loft, pod, rounded, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen, round_about  # noqa: E402

PAGES = {
    "floor": (2048, ["FortyFloor"]),
    "shell": (2048, ["FortyWallA", "FortyWallB", "FortyWallC", "FortyWallD", "FortyCeilA", "FortyCeilB", "FortyEnd", "FortyFront", "FortyWay", "FortyRim"]),
    "berth": (2048, ["FortyBerthA", "FortyBerthB", "FortyBerthC", "FortyBerthD", "FortyLast", "FortyLoops"]),
    "things": (2048, ["FortyTable", "FortyOnIt", "FortyLamp", "FortySleeve", "FortyClip", "FortyStoolA", "FortyStoolB", "FortyStoolC", "FortyBootsA", "FortyBootsB", "FortyBootsC", "FortySlippers", "FortyBox", "FortyBag",
                       "FortyPillowA", "FortyPillowB", "FortyCold", "FortyPot", "FortyWash", "FortyLine", "FortyTorch", "FortyRoster", "FortyKept", "FortyOwn", "FortyHung", "FortyTally"]),
}
FOLDS = "things"
AIR = "-3.7,-0.3,-0.6,3.7,3.6,20.8 0.4 512"
LIGHT = "lamps fire"
HALF, HIGH, FROM, TO = 3.5, 3.3, 0.75, 20.6
W, H = 1.38, 3.07  # the way in
FIRST, EACH, IN_ROW, TIERS, BED_X = 0.90, 1.94, 10, (0.52, 1.72), 3.05
START = FIRST - 0.06  # where the first post stands
RAIL = 0.895  # how far out of the wall the rail of a berth is
LINE1, HIGH1 = 2.795, 0.396  # the middle of the first line of strokes, and how high it is
YEAR = 0.5085
TABLE = (1.45, 3.0)
LAMP = (TABLE[0] + 0.18, 0.74, TABLE[1] + 0.55)
STOOLS = [(0.62, 2.6), (0.62, 3.5), (2.26, 3.0), (-1.85, 3.30), (-1.85, 4.02)]
CLIP = (W + 0.03, 2.62, FROM + 0.022)  # the lamp that is moved along as the writing goes


def side(s, z, y=0.0, out=0.0):
    """On the wall at the right, 1, or the left, -1, facing in: x runs along it, to the far end at the right and to the door at the left."""
    return at(s * (HALF - out), y, z, -90 * s)


def flat(p, mat, w, x0, x1, y0, y1, z=0.0, t=0.012, r=0.012, soft=0.003, cut=0):
    """A panel, its face at `z`. Its back is nobody's business."""
    a, b = x1 - x0, y1 - y0
    w = w @ at((x0 + x1) / 2, (y0 + y1) / 2, z)
    rows = [[p.bm.verts.new(w @ Vector((x, y, d))) for x, y in rounded(a - 2 * i, b - 2 * i, r, 1)] for i, d in ((0, -t), (0, -soft), (soft, 0.0))]
    faces = [p.bm.faces.new((f[k], f[(k + 1) % len(f)], g[(k + 1) % len(f)], g[k])) for f, g in zip(rows, rows[1:]) for k in range(len(f))] + [p.bm.faces.new(rows[-1])]
    middle = w @ Vector((0, 0, -t))
    for f in faces:
        f.material_index, f.smooth = p._slot(mat), False
        p.inward.append((f, f.calc_center_median() * 2 - middle if f is not faces[-1] else w @ Vector((0, 0, 1))))


def cap(p, mat, where, size):
    """A plate over a joint, a hand wide: its face and its edges."""
    w, h, d = size
    skin(p, mat, [[where @ Vector((x, y, z)) for x, y in rounded(w - i, h - i, 0.006, 1)] for z, i in ((-d / 2, 0.0), (d / 2, 0.003))])


def backing(p, w, a, b, joints, ups=()):
    """What is dark behind the joints between panels, and only there."""
    for y in joints:
        p.box("shadow", w @ at((a + b) / 2, y, -0.014), (b - a, 0.03, 0.002), 0)
    for x in ups:
        p.box("shadow", w @ at(x, 1.42, -0.0145), (0.03, 2.26, 0.002), 0)


def shell(p, mat, where, size, corner=0.01, soft=0.003):
    """A plate with its edges off, for next to nothing: there are hundreds of them in here."""
    (w, h, d), s = size, min(soft, size[2] * 0.45)
    loft(p, mat, where, [(w - 2 * s, h - 2 * s, corner, -d / 2), (w, h, corner, -d / 2 + s), (w, h, corner, d / 2 - s), (w - 2 * s, h - 2 * s, corner, d / 2)], n=2 if corner > 0.012 else 1)


def nut(p, where, r=0.012, mat="steel"):
    p.lathe(mat, where, [(r * 1.15, 0), (r * 1.15, r), (r * 0.6, r), (r * 0.6, r * 1.7), (0, r * 1.7)], 6)


def stud(p, where, r=0.009, mat="steel"):
    p.lathe(mat, where, [(r, 0), (r * 0.7, r * 0.4), (0, r * 0.5)], 5)


def sheet(p, mat, w, x0, x1, y0, y1, step=0.24, bow=0.0, seed=0):
    """Plain wall, cut up so that light lies on it as it should."""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    vs = [[p.bm.verts.new(w @ Vector((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, bow * noise.noise(Vector((i * 0.61 + seed, j * 0.53, seed * 1.7)))))) for i in range(nx + 1)] for j in range(ny + 1)]
    out = (w.to_3x3() @ Vector((0, 0, 1))).normalized()
    slot = p._slot(mat)
    for j in range(ny):
        for i in range(nx):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + out))


def dot(p, w, r=0.006, mat="crew_alu"):
    c = w @ at(0, 0, 0, 0, FACE)
    p.lathe(mat, c, [(r, 0.0), (0, 0.0022)], 6)


def cloth(p, mat, w, spot, n, m, wide, high, both=True, edge="same"):
    """A thin thing: `spot(u, v)` in w's own metres, u across and v down, laid flat on its page as it was woven."""
    slot = p._slot(mat)
    rows = [[w @ Vector(spot(i / n, j / m)) for i in range(n + 1)] for j in range(m + 1)]
    # Its other side is two threads off, or the two would fight for the same place.
    def out(i, j):
        across, down = rows[j][min(i + 1, n)] - rows[j][max(i - 1, 0)], rows[min(j + 1, m)][i] - rows[max(j - 1, 0)][i]
        return down.cross(across).normalized() * 0.0022
    for s in ((1, -1) if both else (1,)):
        vs = [[p.bm.verts.new(v if s > 0 else v - out(i, j)) for i, v in enumerate(row)] for j, row in enumerate(rows)]
        for j in range(m):
            for i in range(n):
                q = (vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1])
                f = p.bm.faces.new(q if s > 0 else q[::-1])
                f.material_index, f.smooth = slot, True
                uv = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                p.lay(f, [(a / n * wide + (0 if s > 0 else wide + 0.02), -b / m * high) for a, b in (uv if s > 0 else uv[::-1])])
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + f.normal))


# --- floor, walls and roof -----------------------------------------------------------------------------

def floor():
    """Sheet, welded along its seams, worn hollow down the middle and at the table by one pair of feet at a time; and mended there."""
    p = Raw("FortyFloor")
    lengths = [(-3.5, -2.1), (-2.1, -0.7), (-0.7, 0.7), (0.7, 2.1), (2.1, 3.5)]

    def deep(x, z):
        way = math.exp(-((x + 0.10 * math.sin(z * 0.5)) / 0.34) ** 2) * 0.0035
        for sx, sz in STOOLS:
            way += 0.0025 * math.exp(-((x - sx) ** 2 + (z - sz) ** 2) / 0.12)
        return -way
    slot = p._slot("forty_lino")
    zs = [-0.30 + 0.36 * k for k in range(60)]
    zs = [z for z in zs if z < TO - 0.05] + [TO]
    for a, b in lengths:
        xs = [a + 0.004 + (b - a - 0.008) * i / 4 for i in range(5)]
        vs = [[p.bm.verts.new((x, deep(x, z), z)) for x in xs] for z in zs]
        for j in range(len(zs) - 1):
            for i in range(4):
                if zs[j + 1] < FROM + 0.02 and abs((xs[i] + xs[i + 1]) / 2) > W:
                    continue
                f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
    for x in (-2.1, -0.7, 0.7, 2.1):  # the weld between two sheets, a bead that was cut flush
        z0 = FROM if abs(x) > W else -0.3
        skin(p, "forty_seam", [[Vector((x + dx, deep(x, z) + dy, z)) for dx, dy in ((-0.0055, -0.002), (0.0055, -0.002), (0.0035, 0.0007), (-0.0035, 0.0007))] for z in [z0 + (TO - z0) * k / 16 for k in range(17)]])
    # Patches: let in where a heel turned on it once a day, each out of another floor.
    q = random.Random(4)
    for x, z, a, b, turn, mat in ((0.60, 3.02, 0.74, 0.62, 2, "forty_patch"), (-1.02, 3.66, 0.52, 0.86, -3, "forty_patch"), (0.22, 11.35, 0.58, 0.46, 1, "forty_patch"), (-0.2, 19.55, 1.30, 0.70, 0, "forty_patch"), (2.24, 3.02, 0.40, 0.52, -2, "forty_patch2"), (0.05, 1.62, 0.92, 0.50, 1.5, "forty_patch2")):
        w = at(x, 0.0, z, turn, -90)
        n, m = max(2, round(a / 0.15)), max(2, round(b / 0.15))
        rows = [[w @ Vector((-a / 2 + a * i / n, -b / 2 + b * j / m, 0)) for i in range(n + 1)] for j in range(m + 1)]
        vs = [[p.bm.verts.new((v.x, deep(v.x, v.z) + 0.0024, v.z)) for v in row] for row in rows]
        for j in range(m):
            for i in range(n):
                f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
                f.material_index, f.smooth = p._slot(mat), True
                p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
        round_ = [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2), (-a / 2, -b / 2)]
        for (x0, y0), (x1, y1) in zip(round_, round_[1:]):  # run in along its edge with a hot iron, by hand
            c = [w @ Vector((x0 + (x1 - x0) * k / 6, y0 + (y1 - y0) * k / 3, 0)) for k in range(4)]
            skin(p, "forty_seam", [[Vector((v.x, deep(v.x, v.z) + dy, v.z)) + (w.to_3x3() @ Vector((y1 - y0, x0 - x1, 0))).normalized() * (dx + q.uniform(-0.001, 0.001)) for dx, dy in ((-0.007, 0.0), (0.007, 0.0), (0.004, 0.0034), (-0.004, 0.0034))] for v in c])
    return p


def wall(name, s, seed, odd):
    """One berth's length of wall: metal at its foot, a panel behind each berth with felt where a shoulder lies against it, a shelf at the head and a
    lamp that went out; over the upper one a clear band, that the storm room's drawings call the notice panel; and the trunk the air comes along.
    `s`: which wall, for the head is always at the far end."""
    p = Raw(name)
    q, w, a, b = random.Random(seed), at(), -EACH / 2 + 0.0015, EACH / 2 - 0.0015
    backing(p, w, -EACH / 2, EACH / 2, (0.288, 1.443, 2.555), (-EACH / 2, 0.0, EACH / 2))
    flat(p, "forty_green", w, a, b, 0.0, 0.285, 0.0, 0.012, 0.004, 0.002)
    for y0, y1 in ((0.291, 1.44), (1.446, 2.552)):
        n = 2 if (seed + (y0 > 1)) % 2 else 1
        for k in range(n):
            x0, x1 = a + (b - a) * k / n + (0.002 if k else 0), a + (b - a) * (k + 1) / n
            flat(p, "forty_cream", w, x0, x1, y0, y1, 0.0, 0.012, 0.008, 0.0025)
            for x in (x0 + 0.045, x1 - 0.045):
                for y in (y0 + 0.05, y1 - 0.05):
                    dot(p, w @ at(x, y))
    sheet(p, "forty_pale", w, a, b, 2.558, 3.07, 0.24, 0.0010, seed)
    for t in TIERS:
        # Felt, sewn in long pockets and tacked under a strip at its head.
        y0, y1 = t + 0.07, t + 0.40
        rows = []
        n, m = (21, 3) if t < 1 else (14, 3)
        for j in range(m + 1):
            v = j / m
            row = []
            for i in range(n + 1):
                u = i / n
                x = a + 0.05 + (b - a - 0.10) * u
                puff = abs(math.sin(math.pi * u * 7)) ** 0.5 * min(1, 5 * v, 5 * (1 - v))
                flat_ = 0.006 * math.exp(-(((u - (0.80 if s > 0 else 0.20)) / 0.12) ** 2 + ((v - 0.45) / 0.3) ** 2))
                row.append(w @ Vector((x, y0 + (y1 - y0) * v + 0.002 * noise.noise(Vector((u * 9, v * 4, seed))), 0.003 + 0.012 * puff - flat_ * puff)))
            rows.append(row)
        slot, vs = p._slot("forty_felt"), [[p.bm.verts.new(v) for v in row] for row in rows]
        for j in range(m):
            for i in range(n):
                f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + Vector((0, 0, 1))))
        flat(p, "crew_alu", w, a + 0.04, b - 0.04, y1 - 0.004, y1 + 0.016, 0.006, 0.006, 0.002, 0.001)
        for k in range(4):
            dot(p, w @ at(a + 0.12 + (b - a - 0.24) * k / 3, y1 + 0.006, 0.006), 0.0042, "steel")
        # The shelf, at the head, with a lip that keeps a cup on it.
        c, y = s * 0.66, t + 0.60
        p.box("forty_cream", w @ at(c, y, 0.055), (0.42, 0.012, 0.110), 0)
        p.box("crew_bronze", w @ at(c, y + 0.012, 0.111), (0.42, 0.036, 0.002), 0)
        # Its lamp, a ball in a socket: dead, all but nothing in it.
        e = w @ at(c - s * 0.36, t + 0.62, 0.0, 0, FACE)
        p.lathe("crew_bronze", e, [(0.044, 0.0), (0.042, 0.008), (0.030, 0.012)], 12)
        ball = e @ at(0, 0.020, 0, 0, 24)
        p.lathe("forty_green", ball, [(0.022, -0.024), (0.031, 0.0), (0.026, 0.030), (0.019, 0.034)], 10)
        p.lathe("strip_dead", ball, [(0.020, 0.031), (0.0, 0.030)], 10)
    # The trunk along the corner under the roof: pressed sheet, with slots where the air comes out.
    prof = [(3.075, 0.0), (3.082, 0.030), (3.110, 0.150), (3.150, 0.235), (3.215, 0.290), (3.300, 0.312)]
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
        for i in range(3):
            x0, x1 = a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3
            f = p.bm.faces.new([p.bm.verts.new(w @ Vector(v)) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1))])
            f.material_index, f.smooth = p._slot("forty_cream"), False
            p.inward.append((f, w @ Vector((0, 2.5, 1.0))))
    skin(p, "forty_green", [[w @ Vector((x, y + dy, z + 0.004)) for (y, z), dy in zip(prof + prof[::-1], [0] * 6 + [0.01] * 6)] for x in (a, a + 0.045)])
    slope = w @ at(0, 3.096, 0.092, 0, 77)
    for k in range(9):
        if not (odd and k in (3, 4)):
            sheet(p, "shadow", slope @ at((k - 4) * 0.105, 0, 0.0022), -0.039, 0.039, -0.0055, 0.0055)
    if odd:  # two slots stopped with tape, so that it should not blow on somebody
        shell(p, "forty_tape", slope @ at(-0.052, 0.002, 0.0035, 0, 0, 2), (0.23, 0.050, 0.0012), 0.003, 0.0004)
    for x in (a + 0.3, b - 0.3):
        dot(p, w @ at(x, 3.17, 0.2536, 0, 48), 0.006)
    # What is on the shelves, and who drew what where they lay.
    for t, k in ((TIERS[0], seed), (TIERS[1], seed + 5)):
        c, y = s * 0.66, t + 0.606
        if k % 3 != 0:
            cup(p, w @ at(c + 0.10, y, 0.052, q.uniform(-60, 60)), "ceramic" if k % 2 else "tom_enamel")
        if k % 4 in (1, 2):
            for j in range(2 + k % 3):
                h, th = q.uniform(0.13, 0.19), q.uniform(0.012, 0.028)
                p.box(("crew_rust", "crew_slate", "crew_moss", "forty_tape")[(k + j) % 4], w @ at(c - 0.17 + j * 0.031, y + h / 2, 0.052, 0, 0, q.uniform(-4, 1)), (th, h, 0.088), 0)
        if k % 4 == 3:
            p.lathe("crew_glass" if False else "steel", w @ at(c - 0.10, y, 0.05), [(0, 0), (0.026, 0), (0.026, 0.055), (0.024, 0.060), (0.0, 0.060)], 14)
            p.lathe("crew_bronze", w @ at(c - 0.02, y, 0.06), [(0, 0), (0.018, 0), (0.021, 0.010), (0.010, 0.016), (0.0, 0.016)], 12)
        mark(p, w @ at(c - s * (0.78 + 0.1 * (k % 3)), t + 0.66 + 0.08 * (k % 2), 0.0), f"drew{(k * 3) % 10}", 0.17 + 0.03 * (k % 2), q.uniform(-7, 7))
        mark(p, w @ at(c - s * 1.18, t + 0.52 + 0.1 * (k % 2), 0.0), f"note{(k * 7 + 1) % 36}", 0.036, q.uniform(-4, 4))
    return p


def cup(p, c, mat="ceramic", r=0.038, h=0.080, sides=12):
    p.lathe(mat, c, [(0, 0), (r * 0.80, 0), (r * 0.93, 0.004), (r, h * 0.4), (r, h - 0.002), (r - 0.004, h), (r - 0.005, 0.012), (0, 0.009)], sides)
    p.pipe(mat, [c @ Vector(v) for v in ((r - 0.002, h * 0.80, 0), (r + 0.026, h * 0.78, 0), (r + 0.026, h * 0.30, 0), (r - 0.002, h * 0.24, 0))], 0.0045, 0.012, 5)


def ceiling(name, seed, night):
    """Between two ribs: a panel to either side, and down the middle the channel with the room's own lamp in it. `night`: it still burns, turned down."""
    p = Raw(name)
    w = at(0, HIGH, 0, 0, 90)  # its x to the right, its y to the door, facing down
    for s in (-1, 1):
        for x0, x1 in ((0.33, 1.72), (1.726, 3.20)):
            sheet(p, "forty_cream", w, min(s * x0, s * x1), max(s * x0, s * x1), -EACH / 2 + 0.03, EACH / 2 - 0.03, 0.47, 0.004, seed + x0 * 3 + s)
        p.box("shadow", w @ at(s * 1.723, 0, -0.004), (0.006, EACH, 0.002), 0)
        loft(p, "forty_green", w @ at(s * 0.33, -EACH / 2, 0.012, 0, -90), [(0.030, 0.026, 0.004, 0.0), (0.030, 0.026, 0.004, EACH)], n=2)
    # A rib, from trunk to trunk: a flat hat, its feet riveted.
    loft(p, "forty_green", w @ at(-3.2, -EACH / 2, 0.0, 90), [(0.050, 0.085, 0.008, 0.0), (0.050, 0.085, 0.008, 6.4)], n=2)
    for s in (-1, 1):
        loft(p, "forty_green", w @ at(-3.2, -EACH / 2 + s * 0.055, 0.0, 90), [(0.008, 0.034, 0.001, 0.0), (0.008, 0.034, 0.001, 6.4)], n=1)
        for k in range(9):
            dot(p, w @ at(-3.05 + k * 0.7625, -EACH / 2 + s * 0.058, 0.004), 0.0055)
    # The channel, let up into the roof.
    for x, turn in ((-0.32, 90), (0.32, -90)):
        sheet(p, "forty_cream", w @ at(x, 0, -0.05, turn) , -0.05, 0.05, -EACH / 2, EACH / 2, 0.4)
    sheet(p, "forty_cream", w @ at(0, 0, -0.10), -0.32, 0.32, -EACH / 2, EACH / 2, 0.49)
    run_ = [Vector((x, HIGH + 0.075, z)) for x, z in ((-0.22, -EACH / 2), (-0.22, EACH / 2))]
    p.tube("crew_alu", *run_, 0.013, 8)
    p.tube("cable", run_[0] + Vector((0.034, 0.008, 0)), run_[1] + Vector((0.034, 0.008, 0)), 0.006, 6)
    for z in (-0.6, 0.35):
        p.box("crew_alu", at(-0.21, HIGH + 0.075, z), (0.085, 0.034, 0.014), 0.003)
    long = 1.18
    c = at(0.04, HIGH + 0.050, 0.0, 90)
    loft(p, "forty_cream", c @ at(-long / 2, 0, 0, 90), [(0.17, 0.060, 0.014, 0.0), (0.19, 0.078, 0.018, 0.02), (0.19, 0.078, 0.018, long - 0.02), (0.17, 0.060, 0.014, long)], n=3)
    p.box("forty_night" if night else "strip_dead", c @ at(0, -0.0415, 0), (long - 0.10, 0.008, 0.115), 0.003)
    for x in (-long * 0.25, long * 0.25):
        p.box("crew_alu", c @ at(x, -0.041, 0), (0.018, 0.012, 0.150), 0.002)
    return p


def trunk_end(p, c, half):
    """The last of the trunk, between the last length of wall and the wall across."""
    for (y0, z0), (y1, z1) in (((3.075, 0.0), (3.082, 0.030)), ((3.082, 0.030), (3.110, 0.150)), ((3.110, 0.150), (3.150, 0.235)), ((3.150, 0.235), (3.215, 0.290)), ((3.215, 0.290), (3.300, 0.312))):
        f = p.bm.faces.new([p.bm.verts.new(c @ Vector(v)) for v in ((-half, y0, z0), (half, y0, z0), (half, y1, z1), (-half, y1, z1))])
        f.material_index = p._slot("forty_cream")
        p.inward.append((f, c @ Vector((0, 2.5, 1.0))))


def end_wall():
    """At the far end: what the room lives by hangs on it, between the ends of the berths."""
    p = Raw("FortyEnd")
    w = at(0, 0, TO, 180)
    xs = (-3.5, -2.35, -1.18, 0.0, 1.18, 2.35, 3.5)
    backing(p, w, -3.5, 3.5, (0.288, 1.443, 2.555), xs[1:-1])
    for a, b in zip(xs, xs[1:]):
        flat(p, "forty_green", w, a + 0.002, b - 0.002, 0.0, 0.285, 0.0, 0.012, 0.004, 0.002)
        for y0, y1 in ((0.291, 1.44), (1.446, 2.552)):
            flat(p, "forty_cream", w, a + 0.002, b - 0.002, y0, y1, 0.0, 0.012, 0.008, 0.0025)
            for x in (a + 0.05, b - 0.05):
                for y in (y0 + 0.05, y1 - 0.05):
                    dot(p, w @ at(x, y))
        sheet(p, "forty_pale", w, a, b, 2.558, 3.10, 0.24, 0.001, a)
        sheet(p, "forty_cream", w, a, b, 3.10, 3.42, 0.3)
        mark(p, w @ at((a + b) / 2, 0.07, 0.0), "scuff", 0.20, 0) if a in (-1.18, 0.0) else None
    loft(p, "forty_green", w @ at(-3.5, 3.105, 0.006, 90), [(0.014, 0.05, 0.003, 0.0), (0.014, 0.05, 0.003, 7.0)], n=2)
    # What was gone: the two pieces of wall between the last berth and here.
    for s in (-1, 1):
        for y0, y1, mat in ((0.0, 0.285, "forty_green"), (0.291, 2.552, "forty_cream"), (2.558, 3.07, "forty_pale")):
            sheet(p, mat, side(s, (TO + START + EACH * IN_ROW) / 2), -0.18, 0.18, y0, y1, 0.3)
        c = side(s, (TO + START + EACH * IN_ROW) / 2)
        trunk_end(p, c, 0.18)
    sheet(p, "forty_cream", at(0, HIGH, TO - 0.18, 0, 90), -3.2, 3.2, -0.18, 0.18, 0.4)
    mark(p, w @ at(1.72, 1.98, 0.0), "store", 0.120)
    mark(p, w @ at(1.72, 1.86, 0.0), "berths", 0.072)
    return p


def front():
    """The wall with the way in it, from in here."""
    p = Raw("FortyFront")
    w = at(0, 0, FROM)
    for s in (-1, 1):
        a, b = sorted((s * (W + 0.055), s * 3.5))
        backing(p, w, a, b, (0.288, 1.443, 2.555), ((a + b) / 2,))
        flat(p, "forty_green", w, a, b, 0.0, 0.285, 0.0, 0.012, 0.004, 0.002)
        for x0, x1 in ((a, (a + b) / 2 - 0.002), ((a + b) / 2 + 0.002, b)):
            for y0, y1 in ((0.291, 1.44), (1.446, 2.552)):
                flat(p, "forty_cream", w, x0, x1, y0, y1, 0.0, 0.012, 0.008, 0.0025)
                for x in (x0 + 0.05, x1 - 0.05):
                    for y in (y0 + 0.05, y1 - 0.05):
                        dot(p, w @ at(x, y))
        sheet(p, "forty_pale", w, a, b, 2.558, 3.07, 0.24, 0.001, s)
        for y0, y1, mat in ((0.0, 0.285, "forty_green"), (0.291, 2.552, "forty_cream"), (2.558, 3.07, "forty_pale")):
            sheet(p, mat, side(s, (FROM + START) / 2), -0.045, 0.045, y0, y1, 0.3)
        trunk_end(p, side(s, (FROM + START) / 2), 0.05)
        mark(p, w @ at(s * 1.62, 1.18, 0.0), f"grip{s > 0:d}", 0.34)
    sheet(p, "forty_cream", w, -3.5, 3.5, 3.07, 3.42, 0.3, 0.001)
    sheet(p, "forty_cream", at(0, HIGH, (FROM + START) / 2, 0, 90), -3.2, 3.2, -0.05, 0.05, 0.4)
    return p


def way():
    """The way through the thick of the wall: the frame's own lining, the dark that the leaves go back into, and where the weld was. It was cut from
    this side, in forty seconds, by somebody who had thought about it for a hundred years."""
    p = Raw("FortyWay")
    for s in (-1, 1):
        for z0, z1 in ((-0.10, 0.09), (0.38, FROM - 0.03)):
            shell(p, "forty_green", at(s * (W + 0.10), H / 2, (z0 + z1) / 2), (0.20, H, z1 - z0), 0.012, 0.006)
            for y in (0.25, 1.05, 1.85, 2.65):
                dot(p, at(s * W, y, (z0 + z1) / 2, -90 * s), 0.010)
        p.box("shadow", at(s * (W + 0.14), H / 2, 0.235), (0.02, H, 0.32), 0)
        p.box("crew_alu", at(s * (W + 0.02), 0.010, 0.235), (0.03, 0.020, 0.29), 0.003)
        mark(p, at(s * W, 1.6, 0.0, -90 * s), "burn0", 0.10, 90)
    shell(p, "forty_green", at(0, H + 0.03, 0.31), (2 * W + 0.3, 0.06, 0.82), 0.012, 0.006)
    p.box("shadow", at(0, H - 0.002, 0.235), (2 * W, 0.006, 0.27), 0)
    # Where one of them stood to look out, a day at a time: a tread, rubbed hollow; and what was hung over the hole.
    loft(p, "crew_tread", at(0, 0.004, -0.10, 0, -90), [(2 * W, 0.16, 0.004, 0.0), (2 * W, 0.16, 0.004, 0.006)], n=2)
    return p


def rim():
    """Round the way in, facing the room: a rolled frame, bright where hands turned round it."""
    p = Raw("FortyRim")
    r, o = 0.0, 0.055
    path = [Vector((s * (W + o / 2), y, FROM + 0.006)) for s, y in ((-1, 0.0), (-1, H + o / 2), (1, H + o / 2), (1, 0.0))]
    for a, b in zip(path, path[1:]):
        c = aim(a, b)
        long = (b - a).length
        up_ = (b - a).normalized()
        across = up_.cross(Vector((0, 0, 1))).normalized()
        rows = []
        for t in (-(o / 2) / long if a.y > 1 else 0.0, 0.25, 0.5, 0.75, 1 + (o / 2) / long if b.y > 1 else 1.0):
            m = a.lerp(b, t)
            rows.append([m + across * x + Vector((0, 0, z)) for x, z in ((-o / 2, -0.008), (o / 2, -0.008), (o / 2, 0.010), (o * 0.32, 0.018), (-o * 0.32, 0.018), (-o / 2, 0.010))])
        skin(p, "crew_bronze", rows)
        for k in range(8 if long > 3 else 7):
            dot(p, at(*a.lerp(b, (k + 0.5) / 7.5)) @ at(0, 0, 0.018), 0.006, "steel")
    return p


# --- the berths -------------------------------------------------------------------------------------------

def post(p, w, x, foot=True):
    """A square tube from the floor to over the upper berth, and its foot."""
    c = w @ at(x, 0, RAIL - 0.018)
    loft(p, "forty_green", c @ at(0, 0, 0, 0, -90), [(0.052, 0.052, 0.012, 0.006), (0.052, 0.052, 0.012, 1.3), (0.052, 0.052, 0.012, 2.540), (0.040, 0.040, 0.010, 2.550)], n=2)
    if foot:
        cap(p, "forty_green", w @ at(x, 0.005, RAIL - 0.018, 0, -90), (0.120, 0.110, 0.010))
        for a in (-0.043, 0.043):
            stud(p, w @ at(x + a, 0.010, RAIL + 0.020), 0.0100)


def divider(p, w, x, seed):
    """Between one berth and the next: a board with a rounded shoulder, so that who sat up could see who sat up beside them."""
    c = w @ at(x, 0, 0, 90)  # its x points to the wall
    far, near = -0.012, -(RAIL - 0.050)
    for y0, y1, r in ((0.300, 1.455, 0.10), (1.480, 2.550, 0.30)):
        line = [(near, y0), (far, y0), (far, y1)] + [(near + r - r * math.sin(a), y1 - r + r * math.cos(a)) for a in [math.pi / 2 * k / 5 for k in range(6)]]
        p.slab("forty_cream", c, line, 0.020, 0)
        edge = [Vector((a, b, 0)) for a, b in [(near, y0 + 0.01), (near, y1 - r)] + line[4:-1] + [(far - 0.02, y1)]]
        skin(p, "crew_alu", [[c @ (v + Vector(((0.0 if k < 2 else 0), 0, 0)) + o) for o in (Vector((0, 0, -0.014)), Vector((-0.004 if k < 7 else 0, 0.004 if k > 4 else 0, -0.014)), Vector((-0.004 if k < 7 else 0, 0.004 if k > 4 else 0, 0.014)), Vector((0, 0, 0.014)))] for k, v in enumerate(edge)])
    for s in ((1,) if seed % 2 else (-1,)):
        hook(p, c @ at(near + 0.18, 1.32 if s > 0 else 2.28, s * 0.010, 0 if s > 0 else 180))


def hook(p, w):
    p.lathe("crew_bronze", w @ at(0, 0, 0, 0, FACE), [(0.012, 0), (0.0, 0.006)], 8)
    skin(p, "crew_bronze", [[w @ Vector((0.0042 * a, y + 0.0042 * b, z)) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, z in ((0.0, 0.0), (0.0, 0.020), (-0.030, 0.030), (-0.026, 0.046), (0.0, 0.053))])


def berth(name, s, seed):
    """Two berths, one over the other: rails that a blanket falls over, a mattress on a cold mat, and under it the pipe that keeps it cold."""
    p = Raw(name)
    q, w = random.Random(seed), at()
    post(p, w, -EACH / 2)
    divider(p, w, -EACH / 2, seed)
    a, b = -EACH / 2 + 0.028, EACH / 2 - 0.028
    for k, t in enumerate(TIERS):
        # The rail: pressed, with a rolled lip, no higher than the mattress and no further out than 0.895, where a cover goes over it (folk_beds.py). Everybody who ever looked in at who lies there held on to it.
        prof = [(t - 0.160, 0.853), (t - 0.160, 0.877), (t - 0.140, 0.887), (t - 0.034, 0.887), (t - 0.028, 0.890), (t - 0.018, 0.892), (t - 0.009, 0.888), (t - 0.006, 0.880), (t - 0.009, 0.871), (t - 0.018, 0.867), (t - 0.028, 0.868), (t - 0.039, 0.871), (t - 0.130, 0.871)]
        n = 3
        skin(p, "forty_green", [[w @ Vector((a + (b - a) * i / n, y + 0.0012 * math.sin(i * 1.7 + seed), z)) for y, z in prof] for i in range(n + 1)])
        for x in (a, b):
            cap(p, "crew_alu", w @ at(x + (0.030 if x < 0 else -0.030), t - 0.087, 0.890), (0.050, 0.100, 0.006))
            for y in (-0.115, -0.060):
                stud(p, w @ at(x + (0.030 if x < 0 else -0.030), t + y, 0.893, 0, FACE), 0.0080)
        # What it lies in: a pan of thin plate with wadding in it, strapped up from below.
        if k:
            pod(p, "forty_quilt", w @ at(0, t - 0.150, 0.445, 0, 90), (EACH - 0.08, 0.84, 0.086), 0.03, 0.03, n=2, turns=2)
            for x in (-0.62, 0.0, 0.62):
                loft(p, "strap", w @ at(x, t - 0.238, 0.03), [(0.040, 0.003, 0.001, 0.0), (0.040, 0.003, 0.001, 0.40), (0.040, 0.003, 0.001, 0.83)], n=1)
                p.box("steel", w @ at(x, t - 0.240, 0.55), (0.052, 0.005, 0.034), 0)
        else:
            p.box("shadow", w @ at(0, t - 0.20, 0.44), (EACH - 0.08, 0.02, 0.84), 0)
        # The mattress, in its ticking, lower where they lie and lowest at the hip.
        rows = []
        for i in range(9):
            u = (0, 0.02, 0.09, 0.28, 0.5, 0.72, 0.91, 0.98, 1)[i]
            x = a + 0.012 + (b - a - 0.024) * u
            end = min(1.0, 14 * u, 14 * (1 - u)) ** 0.5
            row = []
            for z, y in ((0.030, -0.130), (0.018, -0.060), (0.040, -0.006), (0.20, 0.0), (0.45, 0.0), (0.70, 0.0), (0.832, -0.006), (0.864, -0.046), (0.850, -0.130)):
                dip = 0.010 * math.exp(-(((z - 0.45) / 0.22) ** 2)) * (0.6 + 0.8 * math.exp(-(((u - (0.52 if s > 0 else 0.48)) / 0.16) ** 2)))
                row.append(w @ Vector((x, t - 0.002 + y - 0.030 * (1 - end) - dip + 0.0015 * noise.noise(Vector((u * 14, z * 9, seed + k))), z)))
            rows.append(row)
        skin(p, "forty_tick", rows, smooth=False)
    # Steps that fold, on the post: two, for whoever slept above.
    if seed % 2 == 0:
        for y in (0.92, 1.30):
            c = w @ at(-EACH / 2, y, RAIL + 0.010)
            cap(p, "crew_alu", c @ at(0, 0, 0.004), (0.050, 0.070, 0.008))
            loft(p, "crew_tread", c @ at(0, 0.024, 0.010, 0, 0), [(0.074, 0.012, 0.004, 0.0), (0.082, 0.012, 0.004, 0.012), (0.082, 0.012, 0.004, 0.084)], n=1)
    else:
        c = w @ at(-EACH / 2 + 0.05, 2.12, RAIL - 0.02)
        p.pipe("crew_bronze", [c @ Vector(v) for v in ((-0.028, -0.17, 0.012), (-0.028, -0.16, 0.058), (-0.028, 0.16, 0.058), (-0.028, 0.17, 0.012))], 0.0100, 0.030, 7)
    mark(p, w @ at(-EACH / 2 + 0.36 * (1 if seed % 2 else 2.2), TIERS[1] - 0.085, 0.887), f"grip{seed % 2}", 0.15, 90)
    return p


def loops():
    """Along each side, under the lower rail and under the upper one: the cold, going out and coming back, with a cock at every berth."""
    p = Raw("FortyLoops")
    for s in (-1, 1):
        for t in TIERS:
            y = t - 0.196
            z0, z1 = START + 0.05, TO - 0.05
            w = side(s, 0)
            for dy, out, r in ((0.0, 0.872, 0.0130), (-0.004, 0.836, 0.0130)):
                skin(p, "forty_lag", [[Vector((s * (HALF - out) + r * math.cos(a), y + dy + r * math.sin(a) + 0.0016 * math.sin(k * 2.2 + out * 9), z)) for a in [math.tau * i / 6 for i in range(6)]] for k, z in enumerate([z0 + (z1 - z0) * k / 20 for k in range(21)])], smooth=True)
            for k in range(IN_ROW):
                z = START + EACH * k + 0.30 + 0.05 * ((k * 3) % 4)
                c = side(s, z, y, 0.872)
                # The cock: a tee, a key across it, and whichever way the key points it has pointed for years.
                p.tube("crew_bronze", c @ Vector((-0.026, 0, 0)), c @ Vector((0.026, 0, 0)), 0.0165, 6)
                p.lathe("crew_bronze", c @ at(0, 0, 0.012, 0, FACE), [(0.012, 0), (0.007, 0.012), (0.006, 0.030)], 5)
                p.box("crew_bronze", c @ at(0, 0, 0.036, 0, 0, (k * 37 + s * 20) % 60 - 30), (0.044, 0.009, 0.006), 0)
    return p


def last():
    """What the two rows still want: each berth brings the post at its own left, so on the right that is the last one, and on the left the first."""
    p = Raw("FortyLast")
    for s in (-1, 1):
        w = side(s, START + (EACH * IN_ROW if s > 0 else 0.0))
        post(p, w, 0.0)
        divider(p, w, 0.0, 3)
    return p


def pillow(name, seed):
    """Stuffed by hand with what there was, and beaten square every fortieth day."""
    p = Raw(name)
    q = random.Random(seed)
    a, b, t = 0.50, 0.30, 0.074
    push = Vector((seed * 1.3, 0, 0))
    hx, hz = q.uniform(-0.05, 0.05), q.uniform(-0.02, 0.02)
    slot = p._slot("tom_sheet")
    for s in (1, -1):
        n, m = (10, 7) if s > 0 else (4, 3)
        rows = []
        for i in range(n + 1):
            u = -math.cos(math.pi * i / n)
            row = []
            for j in range(m + 1):
                v = -math.cos(math.pi * j / m)
                h = max(0.0, (1 - abs(u) ** 3.0) * (1 - abs(v) ** 3.2)) ** 0.5
                x, z = u * a / 2 * (1 - 0.05 * (1 - v * v)), v * b / 2 * (1 - 0.05 * (1 - u * u))
                y = 0.012 + (t - 0.012) * h if s > 0 else 0.012 - 0.012 * h
                if s > 0:
                    y -= 0.030 * h * math.exp(-(((x - hx) / 0.11) ** 2 + ((z - hz) / 0.085) ** 2)) - (0.007 * noise.noise(Vector((x * 9, z * 11, 1)) + push) + 0.003 * noise.noise(Vector((x * 25, z * 22, 4)) + push)) * h
                row.append(p.bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(n):
            for j in range(m):
                f = p.bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + Vector((0, s, 0))))
    return p


# --- the table, and what is on it --------------------------------------------------------------------------

def table():
    """The leaf of a locker, on two legs made of bed rail; and round its edge a strip that stops a cup. Where a pair of arms lay it is worn through
    its paint and into the plate, once a day by somebody else."""
    p = Raw("FortyTable")
    x, z = TABLE
    w = at(x, 0, z)
    shell(p, "forty_top", w @ at(0, 0.722, 0, 0, 90), (0.79, 1.89, 0.032), 0.035, 0.006)
    # Its edge: an angle, riveted on, open where one sits.
    for a, b in (((0.388, -0.90), (0.388, 0.90)), ((-0.36, 0.938), (0.36, 0.938)), ((-0.36, -0.938), (0.36, -0.938))):
        m, long = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.hypot(a[0] - b[0], a[1] - b[1])
        p.box("crew_alu", w @ at(m[0], 0.738, m[1], 0 if a[1] != b[1] else 90), (0.004, 0.030, long), 0.0012)
    for zz in (-0.85, 0.85):
        c = w @ at(0, 0, zz)
        loft(p, "forty_green", c @ at(0, 0, 0, 0, -90), [(0.075, 0.055, 0.012, 0.010), (0.075, 0.055, 0.012, 0.35), (0.075, 0.055, 0.012, 0.700)], n=3)
        loft(p, "forty_green", c @ at(-0.30, 0.686, 0, 90), [(0.055, 0.030, 0.008, 0.0), (0.055, 0.030, 0.008, 0.60)], n=2)
        shell(p, "forty_green", c @ at(0, 0.006, 0, 0, 90), (0.40, 0.10, 0.012), 0.02, 0.004)
        for sx in (-0.16, 0.16):
            nut(p, c @ at(sx, 0.012, 0), 0.008)
        p.tube("steel", c @ Vector((0.028, 0.46, 0)), c @ Vector((0.27, 0.675, 0)), 0.008, 8)
        p.tube("steel", c @ Vector((-0.028, 0.46, 0)), c @ Vector((-0.27, 0.675, 0)), 0.008, 8)
    p.tube("forty_green", w @ Vector((0, 0.16, -0.83)), w @ Vector((0, 0.16, 0.83)), 0.016, 10)
    mark(p, w @ at(-0.235, 0.738, 0.44, 90, -90), "worn", 0.62)
    for k, (a, b) in enumerate(((-0.24, 0.10), (0.10, -0.42), (0.02, 0.72), (-0.27, -0.20))):
        mark(p, w @ at(a, 0.738, b, k * 70, -90), f"ring{k % 2}", 0.075)
    # The order of the day, under a bent wire, where whoever sits down cannot help but see it.
    return p


def on_it():
    """The hot plate and its kettle at the near end; a cup turned over and a cup in use; the book; the mending; a jar of meal and a spoon."""
    p = Raw("FortyOnIt")
    x, z = TABLE
    w = at(x, 0.738, z)
    # The plate: a cast slab on four feet, a knob, and a flex down to the floor.
    shell(p, "ceramic", w @ at(0, 0.036, -0.76, 0, 90), (0.30, 0.30, 0.036), 0.03, 0.008)
    for a in (-0.115, 0.115):
        for b in (-0.115, 0.115):
            p.lathe("rubber", w @ at(a, 0, -0.76 + b), [(0, 0), (0.014, 0), (0.012, 0.018), (0, 0.018)], 9)
    p.lathe("crew_tread", w @ at(0, 0.054, -0.76), [(0.105, 0.0), (0.105, 0.006), (0.098, 0.008), (0, 0.007)], 20)
    p.lathe("crew_bronze", w @ at(-0.150, 0.034, -0.70, -90, FACE), [(0.017, 0), (0.017, 0.012), (0.013, 0.015), (0, 0.015)], 14)
    p.pipe("cable", [w @ Vector(v) for v in ((0.15, 0.03, -0.80), (0.30, 0.012, -0.84), (0.405, 0.004, -0.80), (0.418, -0.30, -0.80), (0.40, -0.72, -0.86), (0.62, -0.732, -0.90), (1.10, -0.732, -0.95))], 0.0055, 0.05, 7)
    # The kettle: spun, dented, its handle bound with cord where the grip burnt off it.
    k = w @ at(0.0, 0.062, -0.76, 205)
    p.lathe("forty_kettle", k, [(0, 0), (0.094, 0), (0.101, 0.006), (0.103, 0.030), (0.098, 0.070), (0.080, 0.106), (0.056, 0.124), (0.050, 0.126), (0.050, 0.130)], 22)
    p.lathe("forty_kettle", k, [(0.054, 0.128), (0.054, 0.132), (0.036, 0.141), (0.010, 0.145), (0.006, 0.150), (0, 0.150)], 24)
    p.lathe("crew_bronze", k, [(0, 0.148), (0.006, 0.150), (0.012, 0.158), (0.010, 0.167), (0, 0.170)], 14)
    spout = curve([(0.088, 0.036, 0), (0.122, 0.058, 0), (0.140, 0.092, 0), (0.162, 0.116, 0)], 0.018)
    rows = []
    for i, c in enumerate(spout):
        t = i / (len(spout) - 1)
        n = (Vector(spout[min(i + 1, len(spout) - 1)]) - Vector(spout[max(i - 1, 0)])).normalized()
        sx = n.cross(Vector((0, 0, 1)))
        rows.append([k @ (Vector(c) + (sx * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * (0.020 - 0.010 * t)) for a in [math.tau * j / 12 for j in range(12)]])
    skin(p, "forty_kettle", rows, smooth=True)
    p.pipe("steel", [k @ Vector(v) for v in ((-0.070, 0.112, 0), (-0.084, 0.205, 0), (-0.030, 0.236, 0), (0.040, 0.232, 0), (0.072, 0.196, 0), (0.060, 0.118, 0))], 0.0045, 0.04, 8)
    for i in range(15):
        c = k @ at(-0.052 + i * 0.0068, 0.2325 + 0.0045 * math.sin(i * 0.22), 0, 0, 0, 90)
        p.lathe("forty_cord", c, [(0.0050, -0.0032), (0.0085, 0.0), (0.0050, 0.0032)], 9)
    # Cups. One is out of use: turned over, on a folded cloth, and has been for a long time.
    cup(p, w @ at(-0.23, 0.0, 0.12, 130), "tom_enamel", 0.041, 0.078, 20)
    p.lathe("forty_tea", w @ at(-0.23, 0.052, 0.12), [(0.0355, 0), (0, 0)], 18)
    fold(p, w @ at(0.255, 0.0, 0.05, 6), 0.17, 0.14, 0.014, "crew_moss", 2)
    cup(p, w @ at(0.255, 0.094, 0.05, 200) @ at(0, 0, 0, 0, 180), "ceramic", 0.038, 0.080)
    mark(p, w @ at(0.250, 0.060, 0.05 - 0.0385, 180), "name0", 0.016)
    # The book of days, open where it was last written in, and the pencil in its fold.
    c = w @ at(-0.17, 0.0, 0.47, -82)
    for s, name in ((-1, "page1"), (1, "page2")):
        n = 9
        line = [(s * 0.158 * i / n, 0.006 + 0.012 * math.sin(math.pi * min(1, 0.25 + 0.75 * i / n)) * (1 - 0.5 * i / n) + 0.004) for i in range(n + 1)]
        skin(p, "forty_paper", [[c @ Vector((a, b, z)) for z in (-0.108, 0.108)] + [c @ Vector((a, 0.003, z)) for z in (0.108, -0.108)] for a, b in line])
        i = 5
        d = c @ at(line[i][0], line[i][1], 0, 0, -90) @ at(0, 0, 0, s * 3)
        mark(p, d @ at(0, 0, 0.0012), name, 0.112)
    p.box("crew_rust", c @ at(0, 0.0018, 0), (0.336, 0.0035, 0.230), 0.001)
    p.lathe("crew_ochre", c @ at(0.045, 0.026, 0.058, 74, 90), [(0, -0.052), (0.0036, -0.050), (0.0036, 0.036), (0.0008, 0.050), (0, 0.050)], 6)
    # The mending: a sock over a ball, wool on a card, a cork with needles, and scissors.
    c = w @ at(0.21, 0.0, -0.30, 30)
    p.lathe("crew_ochre", c @ at(0, 0.033, 0, 0, 0, 90), [(0, -0.052), (0.020, -0.044), (0.033, -0.014), (0.031, 0.020), (0.026, 0.042), (0.024, 0.075), (0.026, 0.110), (0.021, 0.111), (0, 0.090)], 18)
    mark(p, c @ at(0.0, 0.066, 0, 20, -90), "grip0", 0.05)
    for k, (dx, dz, r, mat) in enumerate(((-0.03, 0.10, 0.030, "crew_rust"), (0.045, 0.115, 0.024, "tom_navy"), (0.02, 0.165, 0.027, "crew_moss"))):
        d = c @ at(dx, r * 0.92, dz, k * 50, k * 40)
        p.lathe(mat, d, [(0, -r), (r * 0.6, -r * 0.8), (r * 0.95, -r * 0.3), (r, 0.1 * r), (r * 0.75, r * 0.66), (0, r)], 12)
        for j in range(3):
            e = d @ at(0, 0, 0, j * 60, 35 + j * 25)
            p.lathe(mat, e, [(r * 1.00, -0.003), (r * 1.055, 0.0), (r * 1.00, 0.003)], 14)
    p.lathe("strap", c @ at(-0.09, 0, 0.06), [(0, 0), (0.013, 0), (0.015, 0.022), (0, 0.022)], 10)
    for j in range(3):
        p.tube("steel", c @ Vector((-0.09 + 0.005 * j, 0.020, 0.06)), c @ Vector((-0.094 + 0.013 * j, 0.052, 0.066 - 0.007 * j)), 0.0007, 4)
    for s in (-1, 1):
        d = c @ at(-0.13, 0.003, 0.16, 20 + s * 9)
        p.box("steel", d @ at(0, 0.001 * s, 0.050), (0.011, 0.002, 0.090), 0.0006)
        p.pipe("forty_green", [d @ Vector((s * 0.010 + 0.0145 * math.cos(g), 0.003, -0.022 + 0.020 * math.sin(g))) for g in [math.tau * i / 11 for i in range(12)]], 0.0028, 0.0, 5)
    # The jar, and the bowl that everything is eaten out of.
    c = w @ at(0.235, 0.0, 0.33)
    p.lathe("crew_glass", c, [(0, 0), (0.043, 0), (0.047, 0.008), (0.047, 0.100), (0.038, 0.115), (0.038, 0.122)], 22)
    p.lathe("forty_meal", c, [(0, 0.004), (0.042, 0.005), (0.044, 0.010), (0.044, 0.062), (0.020, 0.068), (0, 0.069)], 20)
    p.lathe("crew_alu", c, [(0.041, 0.112), (0.041, 0.128), (0.038, 0.131), (0, 0.131)], 22)
    c = w @ at(-0.06, 0.0, -0.44)
    p.lathe("tom_enamel", c, [(0, 0), (0.034, 0), (0.036, 0.005), (0.062, 0.030), (0.072, 0.052), (0.0705, 0.0535), (0.060, 0.032), (0.030, 0.008), (0, 0.007)], 24)
    p.pipe("steel", [c @ Vector(v) for v in ((-0.020, 0.014, 0.01), (0.040, 0.042, -0.015), (0.105, 0.066, -0.040))], 0.0026, 0.02, 6)
    # The order of the day, under a wire at the back of it.
    c = w @ at(0.386, 0.150, -0.20, -90, -9)
    p.box("forty_paper", c, (0.170, 0.150, 0.0008), 0)
    mark(p, c @ at(0, 0, 0.0004), "day", 0.142)
    for sx in (-0.062, 0.062):
        p.pipe("steel", [c @ Vector(v) for v in ((sx, -0.150, -0.004), (sx, -0.074, -0.004), (sx, 0.080, -0.003), (sx, 0.080, 0.004), (sx, 0.050, 0.003))], 0.0014, 0.004, 5)
    return p


def fold(p, w, a, d, h, mat, n):
    for k in range(n):
        t = h / n
        loft(p, mat, w @ at(0, (k + 0.02) * t, 0, k * 1.6, -90), [(a - t, d - t, t * 0.8, 0.0), (a, d, t, t * 0.5), (a - t * 0.7, d - t * 0.7, t * 0.8, t * 0.97)], n=1)


def lamp():
    """The lamp: a tube out of the roof stood on a flange, with a ring of wire over it. Its foot has a washer the size of a plate on it, for it went over once."""
    p = Raw("FortyLamp")
    w = at(*LAMP)
    p.lathe("crew_bronze", w, [(0, 0), (0.072, 0), (0.074, 0.004), (0.072, 0.009), (0.030, 0.012), (0.020, 0.020), (0.012, 0.030), (0, 0.030)], 26)
    p.tube("crew_bronze", w @ Vector((0, 0.02, 0)), w @ Vector((0, 0.335, 0)), 0.0085, 10)
    p.lathe("crew_alu", w @ at(0, 0.120, 0), [(0.0085, -0.012), (0.0135, -0.010), (0.0135, 0.010), (0.0085, 0.012)], 12)
    p.lathe("ceramic", w @ at(0, 0.330, 0), [(0, 0), (0.017, 0), (0.019, 0.010), (0.017, 0.034), (0, 0.036)], 14)
    p.lathe("forty_bulb", w @ at(0, 0.366, 0), [(0.010, 0.0), (0.015, 0.006), (0.024, 0.026), (0.022, 0.044), (0.010, 0.056), (0, 0.058)], 12)
    for r, y in ((0.054, 0.500), (0.128, 0.300)):
        p.pipe("steel", [w @ Vector((r * math.cos(a), y, r * math.sin(a))) for a in [math.tau * k / 24 for k in range(25)]], 0.0014, 0.0, 3)
    for k in range(3):
        a = math.tau * k / 3 + 0.4
        p.tube("steel", w @ Vector((0.012 * math.cos(a), 0.345, 0.012 * math.sin(a))), w @ Vector((0.054 * math.cos(a), 0.500, 0.054 * math.sin(a))), 0.0012, 4)
        p.tube("steel", w @ Vector((0.054 * math.cos(a), 0.500, 0.054 * math.sin(a))), w @ Vector((0.128 * math.cos(a), 0.300, 0.128 * math.sin(a))), 0.0012, 4)
    p.pipe("cable", [w @ Vector(v) for v in ((0.02, 0.012, 0), (0.09, 0.006, 0.02), (0.205, 0.004, 0.06), (0.222, -0.10, 0.07), (0.23, -0.55, 0.05), (0.30, -0.735, 0.04), (0.72, -0.735, 0.10), (0.98, -0.735, 0.0))], 0.0042, 0.035, 7)
    return p


def sleeve():
    """The sleeve that is pulled over it: ribbed at the cuff, which is the top, and gathered on the wire below. It was somebody's; it still has an elbow."""
    p = Raw("FortySleeve")
    w = at(*LAMP)
    n, m = 51, 9

    def spot(u, v):
        a = math.tau * u
        y = 0.512 - 0.226 * v
        r = 0.050 + 0.004 * math.exp(-v * 30) + 0.079 * max(0.0, v - 0.03) ** 0.92
        r += (0.0016 + 0.0026 * v) * math.sin(a * 17 + 1.2 * math.sin(v * 4)) + 0.0045 * v * math.sin(a * 3 + 1 + v * 3)
        r += 0.010 * math.exp(-(((u - 0.62) / 0.07) ** 2 + ((v - 0.58) / 0.16) ** 2))
        return (r * math.cos(a), y - 0.006 * v * math.sin(a * 5 + 0.5), r * math.sin(a))
    cloth(p, "forty_sleeve", w, spot, n, m, 0.58, 0.26, False)
    return p


def clip():
    """The writing lamp: clipped to a post, bent to the wall, moved on two hand's breadths each autumn. And the pencil, on its string."""
    p = Raw("FortyClip")
    x, y, z = CLIP
    w = at(x, y, z)
    p.box("forty_green", w @ at(0, 0, 0.018), (0.070, 0.055, 0.036), 0.006)
    p.lathe("crew_bronze", w @ at(0, 0, 0.036, 0, FACE), [(0.011, 0), (0.011, 0.010), (0.007, 0.012), (0.007, 0.022), (0, 0.023)], 10)
    arm = curve([(0.0, 0.028, 0.018), (0.02, 0.14, 0.06), (0.10, 0.22, 0.22), (0.24, 0.20, 0.42), (0.36, 0.10, 0.47)], 0.024)
    skin(p, "crew_alu", [[w @ (Vector(c) + Vector((math.cos(a) * 0.8, math.sin(a), math.cos(a) * -0.6)) * (0.0052 if k % 2 else 0.0062)) for a in [math.tau * j / 6 for j in range(6)]] for k, c in enumerate(arm)], smooth=True)
    tip, to = w @ Vector((0.36, 0.10, 0.47)), Vector((2.44, 2.33, FROM))
    head = aim(tip, tip + (tip - to).normalized() * 0.0002)  # its y goes back from where it shines
    p.lathe("forty_green", head, [(0.0, 0.052), (0.014, 0.050), (0.020, 0.036), (0.042, 0.010), (0.050, -0.022), (0.048, -0.022), (0.040, 0.008), (0.016, 0.030), (0, 0.032)], 18)
    p.lathe("forty_low", head, [(0, 0.018), (0.013, 0.012), (0.016, 0.0), (0.011, -0.013), (0, -0.017)], 12)
    # The string goes from a pin to a pencil no longer than a finger.
    k = at(2.78, 0, FROM)
    line = curve([k @ Vector(v) for v in ((0.02, 2.545, 0.008), (0.03, 2.36, 0.010), (0.012, 2.20, 0.012), (0.0, 2.115, 0.012))], 0.03)
    skin(p, "forty_cord", [[c + Vector((math.cos(a), math.sin(a), 0)) * 0.0013 for a in (0, 2.1, 4.2)] for c in line], smooth=True)
    p.lathe("crew_ochre", k @ at(0.0, 2.080, 0.012, 0, 0, 4), [(0, 0.036), (0.0038, 0.035), (0.0038, -0.020), (0.0008, -0.034), (0, -0.034)], 6)
    p.lathe("steel", k @ at(0.02, 2.548, 0.0, 0, FACE), [(0.005, 0), (0.004, 0.010), (0, 0.011)], 8)
    p.pipe("cable", [w @ Vector(v) for v in ((0.0, -0.028, 0.02), (0.040, -0.12, 0.004), (0.046, -0.60, 0.004), (0.046, -1.6, 0.004), (0.046, -2.3, 0.004), (0.046, -2.60, 0.02))], 0.0038, 0.03, 6)
    return p


def stool(name, seed):
    """A plate for a foot, a length of bed post, and a seat sawn out of a locker door with felt under its cover. One edge has a hollow in it, where
    whoever sat there and watched kept their thumb."""
    p = Raw(name)
    q = random.Random(seed)
    shell(p, "forty_green", at(0, 0.007, 0, 0, 90), (0.300, 0.300, 0.012), 0.05, 0.004)
    loft(p, "forty_green" if seed != 2 else "crew_alu", at(0, 0, 0, 0, -90), [(0.052, 0.052, 0.012, 0.010), (0.052, 0.052, 0.012, 0.22), (0.052, 0.052, 0.012, 0.416)], n=3)
    for k in range(4):  # gussets
        c = at(0, 0, 0, 45 + k * 90 if seed == 3 else k * 90)
        p.slab("forty_green", c @ at(0, 0.012, 0), [(0.026, 0), (0.105, 0), (0.030, 0.090), (0.026, 0.090)], 0.005, 0.001)
        stud(p, c @ at(0.118, 0.013, 0.0), 0.0100)
    p.box("steel", at(0, 0.412, 0), (0.20, 0.008, 0.20), 0)
    n, m = 12, 12
    rows = [[None] * (m + 1) for _ in range(n + 1)]
    side_ = 0.36

    def top(u, v):
        x, z = (u - 0.5) * side_, (v - 0.5) * side_
        r = 0.040
        ax, az = abs(x) - (side_ / 2 - r), abs(z) - (side_ / 2 - r)
        if ax > 0 and az > 0 and math.hypot(ax, az) > r:
            k = r / math.hypot(ax, az)
            x, z = math.copysign(side_ / 2 - r + ax * k, x), math.copysign(side_ / 2 - r + az * k, z)
        e = min(1.0, (side_ / 2 - max(abs(x), abs(z))) / 0.030)
        y = 0.4595 - 0.012 * (1 - max(0.0, e)) ** 2
        y -= 0.009 * math.exp(-((x / 0.11) ** 2 + ((z - 0.02) / 0.10) ** 2)) * (0.7 + 0.2 * seed)
        y -= 0.010 * math.exp(-(((x - 0.165) / 0.022) ** 2 + ((z + 0.045) / 0.026) ** 2))
        return x, y, z
    for i in range(n + 1):
        for j in range(m + 1):
            rows[i][j] = p.bm.verts.new(top(i / n, j / m))
    slot = p._slot(("forty_seat", "crew_moss", "forty_seat2")[seed - 1])
    for i in range(n):
        for j in range(m):
            f = p.bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
    shell(p, "forty_top", at(0, 0.431, 0, 0, 90), (side_, side_, 0.030), 0.040, 0.004)
    skin(p, ("forty_seat", "crew_moss", "forty_seat2")[seed - 1], [[Vector((a * s, y, b * s)) for a, b in rounded(side_, side_, 0.040, 5)] for s, y in ((1.004, 0.440), (1.006, 0.444), (1.004, 0.450))], ends=False)
    for k in range(4):
        for j in range(4):
            stud(p, at(0, 0.4415, 0, k * 90) @ at(-0.12 + j * 0.08, 0, side_ / 2 + 0.0005), 0.0042, "crew_bronze")
    mark(p, at(0.165, 0.4475, -0.045, 90, -90), "grip1", 0.12)
    return p


# --- under the beds -------------------------------------------------------------------------------------------

def shoe(p, c, mat, high, q):
    """Its toe to -z. Leather that kept the shape of a foot for as long as nobody wore it."""
    rows = []
    for z, w0, h0, y0 in ((-0.150, 0.030, 0.026, 0.016), (-0.142, 0.064, 0.044, 0.016), (-0.105, 0.094, 0.058, 0.016), (-0.040, 0.096, 0.074, 0.016), (0.030, 0.080, 0.112, 0.018), (0.100, 0.072, 0.098, 0.020), (0.128, 0.040, 0.070, 0.022)):
        rows.append([c @ Vector((x, y0 + h0 / 2 + y * (1.0 if y < 0 else 1.0), z)) for x, y in rounded(w0, h0, min(w0, h0) * 0.42, 2)])
    skin(p, mat, rows, smooth=False)
    if high:
        lean = q.uniform(-0.03, 0.03)
        ring = [(0.082, 0.120, 0.075, 0.045), (0.084, 0.120, 0.125, 0.052), (0.092, 0.126, high, 0.056 + lean), (0.080, 0.114, high + 0.003, 0.056 + lean), (0.070, 0.100, high - 0.05, 0.054 + lean)]
        skin(p, mat, [[c @ Vector((x + lean * 0.4 * (y - 0.07) / 0.1, y + 0.004 * math.sin(x * 60), z0 + z)) for x, z in rounded(w0, d0, min(w0, d0) * 0.45, 2)] for w0, d0, y, z0 in ring], ends=False)
        f = [c @ Vector((x + lean * 0.4, high - 0.055, 0.054 + lean + z)) for x, z in rounded(0.070, 0.100, 0.031, 2)]
        face = p.bm.faces.new([p.bm.verts.new(v) for v in f])
        face.material_index = p._slot("shadow")
        p.inward.append((face, c @ Vector((0, high + 1, 0.05))))
        for k in range(4):  # laces, tied so that they should not be lost
            y, z = 0.082 + k * 0.016, -0.016 + k * 0.008
            p.tube("forty_cord", c @ Vector((-0.024, y, z)), c @ Vector((0.024, y + 0.003, z)), 0.0018, 5)
    loft(p, "rubber", c @ at(0, 0, 0, 0, -90), [(0.104, 0.272, 0.048, 0.0, 0, 0.012), (0.102, 0.270, 0.048, 0.017, 0, 0.012)], n=3)


def boots(name, seed, mat, high):
    p = Raw(name)
    q = random.Random(seed)
    for s in (-1, 1):
        shoe(p, at(s * 0.062 + q.uniform(-0.008, 0.008), 0, q.uniform(-0.02, 0.02), s * q.uniform(-3, 9)), mat, high, q)
    return p


def slippers():
    """Felt, sewn from a blanket's end, with a sole of floor."""
    p = Raw("FortySlippers")
    for s in (-1, 1):
        c = at(s * 0.058, 0, 0.01 * s, s * 5)
        loft(p, "forty_patch", c @ at(0, 0, 0, 0, -90), [(0.092, 0.262, 0.044, 0.0), (0.092, 0.262, 0.044, 0.007)], n=3)
        rows = [[c @ Vector((x, 0.007 + h * max(0.0, 1 - (x / (wd / 2)) ** 2) ** 0.5, z)) for x in [wd / 2 * math.sin(math.pi * (k / 6 - 0.5)) for k in range(7)]] for z, wd, h in ((-0.130, 0.040, 0.012), (-0.120, 0.070, 0.030), (-0.085, 0.092, 0.046), (-0.040, 0.096, 0.058), (0.000, 0.094, 0.064))]
        for a, b in zip(rows, rows[1:]):
            for k in range(6):
                f = p.bm.faces.new([p.bm.verts.new(v) for v in (a[k], a[k + 1], b[k + 1], b[k])])
                f.material_index, f.smooth = p._slot("crew_ochre" if s else "crew_felt"), True
                p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
        p.pipe("crew_rust", [c @ Vector((x, 0.009 + y, 0.001)) for x, y in ((-0.046, 0.0), (-0.034, 0.044), (0.0, 0.064), (0.034, 0.044), (0.046, 0.0))], 0.0035, 0.004, 4)
    return p


def kit_box():
    """What each brought: one box, of the size that goes under a berth, with a strap round it."""
    p = Raw("FortyBox")
    a, d, h = 0.52, 0.40, 0.19
    loft(p, "crew_grey", at(0, 0, 0, 0, -90), [(a - 0.03, d - 0.03, 0.03, 0.0), (a - 0.01, d - 0.01, 0.035, 0.015), (a, d, 0.035, h * 0.72), (a + 0.012, d + 0.012, 0.038, h * 0.72), (a + 0.012, d + 0.012, 0.038, h * 0.80), (a, d, 0.035, h * 0.80), (a - 0.004, d - 0.004, 0.034, h - 0.010), (a - 0.03, d - 0.03, 0.03, h)], n=2)
    for x in (-0.14, 0.14):
        loft(p, "strap", at(x, 0, 0, 0, 0), [(0.030, h * 2 + 0.006, 0.001, -d / 2 - 0.008), (0.030, h * 2 + 0.006, 0.001, d / 2 + 0.008)], n=1)
        p.box("steel", at(x, h * 0.55, -d / 2 - 0.012), (0.044, 0.030, 0.006), 0.002)
    p.pipe("crew_bronze", [(-0.055, h * 0.5, -d / 2 - 0.002), (-0.055, h * 0.5 - 0.012, -d / 2 - 0.022), (0.055, h * 0.5 - 0.012, -d / 2 - 0.022), (0.055, h * 0.5, -d / 2 - 0.002)], 0.0045, 0.0, 4)
    return p


def bag():
    """A roll of what else there was: a coat, tied with cord."""
    p = Raw("FortyBag")
    rows = []
    for i in range(13):
        u = i / 12
        x = (u - 0.5) * 0.50
        tie = max(math.exp(-((x - 0.12) / 0.018) ** 2), math.exp(-((x + 0.13) / 0.018) ** 2))
        r = 0.092 * (1 - 0.30 * abs(2 * u - 1) ** 8) * (1 - 0.13 * tie)
        rows.append([Vector((x + 0.004 * math.sin(a * 3), 0.088 + r * 0.92 * math.sin(a) + 0.004 * math.sin(a * 5 + x * 40), r * math.cos(a) * 1.06 + 0.005 * math.sin(a * 4 + x * 22))) for a in [math.tau * k / 15 for k in range(15)]])
    skin(p, "tom_navy", rows)
    for x in (0.12, -0.13):
        p.pipe("forty_cord", [Vector((x + 0.003 * math.sin(k), 0.088 + 0.080 * math.sin(a), 0.088 * math.cos(a))) for k, a in enumerate([math.tau * k / 7 for k in range(8)])], 0.0034, 0.0, 3)
    return p


# --- what the room lives by, on the end wall ------------------------------------------------------------------------------------

def gauge(p, w, name, r=0.052):
    p.lathe("crew_bronze", w @ at(0, 0, 0, 0, FACE), [(r, 0), (r, 0.026), (r * 0.84, 0.030), (r * 0.84, 0.020)], 18)
    p.lathe("forty_paper", w @ at(0, 0, 0, 0, FACE), [(r * 0.84, 0.0195), (0, 0.0195)], 14)
    mark(p, w @ at(0, 0, 0.0200), name, r * 1.64, 0, 0.0004, True)


def cold():
    """The cold set, in the middle of the wall: two pumps side by side, one turning and one that is a box of parts for it, and between them the
    drum where the cold is made. Its warm side is the grille over it, and the socks hang there."""
    p = Raw("FortyCold")
    w = at(0.0, 0, TO, 180)
    # Its back plate and its frame.
    shell(p, "forty_green", w @ at(0, 0.86, 0.012), (1.12, 1.10, 0.024), 0.03, 0.008)
    for x in (-0.50, 0.50):
        for y in (0.38, 1.34):
            nut(p, w @ at(x, y, 0.024, 0, FACE), 0.010)
    # The drum, lying across, lagged and strapped.
    c = w @ at(-0.36, 0.98, 0.135, 0, 0, -90)
    p.lathe("forty_quilt", c, [(0, 0.0), (0.070, 0.0), (0.100, 0.020), (0.107, 0.050), (0.107, 0.35), (0.107, 0.67), (0.100, 0.700), (0.070, 0.72), (0, 0.72)], 20)
    for y in (0.12, 0.36, 0.60):
        p.lathe("crew_alu", c @ at(0, y, 0), [(0.1095, -0.013), (0.1095, 0.013)], 20)
        p.box("crew_alu", w @ at(-0.36 + y, 0.98, 0.030), (0.030, 0.25, 0.012), 0)
        p.box("steel", w @ at(-0.36 + y, 0.875, 0.150), (0.024, 0.030, 0.014), 0)
    for x, lid in ((-0.30, True), (0.30, False)):
        d = w @ at(x, 0.58, 0.024)
        loft(p, "forty_cream", d, [(0.26, 0.24, 0.03, 0.0), (0.26, 0.24, 0.03, 0.03), (0.22, 0.20, 0.05, 0.05), (0.21, 0.19, 0.06, 0.07)], n=4)
        if lid:  # the one that runs
            p.lathe("forty_green", d @ at(0, 0, 0.07, 0, FACE), [(0.086, 0), (0.090, 0.01), (0.090, 0.085), (0.078, 0.105), (0.030, 0.112), (0, 0.112)], 20)
            for k in range(14):
                p.box("forty_green", d @ at(0, 0, 0.115, 0, 0, k * 360 / 14) @ at(0.093, 0, 0), (0.014, 0.003, 0.070), 0)
            p.lathe("crew_bronze", d @ at(0, 0, 0.182, 0, FACE), [(0.014, 0), (0.012, 0.004), (0, 0.005)], 12)
        else:  # the one that does not: its cap is off, and what it still had to give stands in it
            p.lathe("crew_alu", d @ at(0, 0, 0.07, 0, FACE), [(0.088, 0), (0.088, 0.018), (0.070, 0.018), (0.070, 0.004), (0.022, 0.004), (0.022, 0.030), (0.010, 0.030), (0, 0.030)], 20)
            for k in range(6):
                e = d @ at(0, 0, 0.088, 0, 0, k * 60 + 10) @ at(0.079, 0, 0)
                if k % 3 != 1:
                    nut(p, e @ at(0, 0, 0, 0, FACE), 0.0060)
                else:
                    p.lathe("shadow", e @ at(0, 0, 0, 0, FACE), [(0.0055, 0.0004), (0, 0.0004)], 10)
        for sx in (-0.07, 0.07):  # from it up to the drum
            q = [d @ Vector(v) for v in ((sx, 0.10, 0.045), (sx, 0.18, 0.050), (sx, 0.30, 0.080))]
            p.pipe("crew_bronze", q, 0.014, 0.04, 10)
            p.lathe("crew_alu", aim(q[0], q[1]) @ at(0, 0, 0), [(0.014, 0), (0.021, 0.002), (0.021, 0.022), (0.014, 0.024)], 6)
    # Out to either side, to the two rows, and back; lagged, taped at each bend.
    for s in (-1, 1):
        for k, y in enumerate((0.324, 1.524)):
            for j, o in enumerate((0.0, 0.036)):
                x0 = s * (0.40 + 0.05 * j)
                pts = [w @ Vector(v) for v in ((x0, 0.74 if y < 1 else 1.12, 0.075), (x0, y if y < 1 else 1.40 + o, 0.075), (s * 2.40, y if y < 1 else 1.40 + o, 0.075) if y < 1 else (s * (1.30 - o), 1.40 + o, 0.075))]
                pts += [w @ Vector((s * (2.628 + o), y, 0.10)), w @ Vector((s * (2.628 + o), y, 0.36))] if y < 1 else [w @ Vector((s * (1.30 - o), 2.42 - o, 0.075)), w @ Vector((s * (2.628 + o), 2.42 - o, 0.075)), w @ Vector((s * (2.628 + o), y, 0.075)), w @ Vector((s * (2.628 + o), y, 0.36))]
                p.pipe("forty_lag", pts, 0.0145, 0.035, 6)
                if j == 0:
                    for a, b in zip(pts, pts[1:]):
                        if (b - a).length > 0.5:
                            m = a.lerp(b, 0.5)
                            p.lathe("crew_alu", aim(m, b), [(0.0148, -0.010), (0.0175, -0.009), (0.0175, 0.009), (0.0148, 0.010)], 8)
                            p.box("crew_alu", at(m.x, m.y, TO - 0.036, 0, 0, 0), (0.026, 0.026, 0.072), 0)
    gauge(p, w @ at(-0.10, 1.26, 0.024), "dial0")
    gauge(p, w @ at(0.06, 1.26, 0.024), "dial1")
    mark(p, w @ at(0.34, 1.265, 0.024), "cold", 0.110)
    mark(p, w @ at(0.0, 0.42, 0.024), "left", 0.085, 2)
    # Its warm side: fins, behind a guard of flats.
    bezel(p, "forty_green", w @ at(0, 1.72, 0.0), (1.02, 0.46, 0.03), (0.94, 0.38, 0.02), 0.085, 0.010, n=3)
    p.box("shadow", w @ at(0, 1.72, 0.012), (0.95, 0.39, 0.004), 0)
    for k in range(30):
        p.box("crew_alu", w @ at(-0.46 + k * 0.0317, 1.72, 0.040), (0.0022, 0.376, 0.050), 0)
    for y in (1.60, 1.72, 1.84):
        p.box("forty_green", w @ at(0, y, 0.078), (0.95, 0.012, 0.004), 0)
    for s in (-1, 1):
        p.pipe("crew_bronze", [w @ Vector((s * 0.20, 1.08, 0.10)), w @ Vector((s * 0.20, 1.20, 0.055)), w @ Vector((s * 0.20, 1.50, 0.050))], 0.009, 0.05, 8)
    # The lamp over it: this one is left burning, so that both ends of the room can be seen from either.
    c = at(0, 2.375, TO - 0.30, 0)
    loft(p, "forty_green", c @ at(-0.32, 0, 0, 90), [(0.10, 0.030, 0.012, 0.0), (0.13, 0.055, 0.016, 0.02), (0.13, 0.055, 0.016, 0.62), (0.10, 0.030, 0.012, 0.64)], n=2)
    p.box("forty_low", c @ at(0, -0.030, 0), (0.54, 0.006, 0.075), 0)
    for x in (-0.22, 0.22):
        p.pipe("forty_green", [Vector((x, 2.39, TO - 0.30)), Vector((x, 2.45, TO - 0.24)), Vector((x, 2.45, TO - 0.0))], 0.009, 0.04, 7)
        p.lathe("forty_green", at(x, 2.45, TO, 180, FACE), [(0.026, 0), (0.026, 0.005), (0.009, 0.008)], 10)
    p.pipe("cable", [Vector((0.30, 2.39, TO - 0.30)), Vector((0.36, 2.43, TO - 0.16)), Vector((0.40, 2.40, TO - 0.006)), Vector((0.40, 2.05, TO - 0.006))], 0.0042, 0.04, 6)
    # The jar that catches what cock 14 lost.
    c = w @ at(0.30, 0.0, 0.10)
    p.lathe("crew_glass", c, [(0, 0.0), (0.050, 0.0), (0.054, 0.008), (0.054, 0.130), (0.046, 0.145), (0.046, 0.152)], 22)
    p.lathe("forty_water", c, [(0.0515, 0.052), (0, 0.052)], 18)
    return p


def pot():
    """The pot: a pressed steel vessel with a screwed lid, a window the size of a coin, and the drawer the meal falls into; and beside it the shelf
    with this month's jars."""
    p = Raw("FortyPot")
    w = at(-1.62, 0, TO, 180)
    shell(p, "forty_green", w @ at(0, 1.02, 0.010), (0.78, 1.36, 0.020), 0.03, 0.006)
    for x in (-0.35, 0.35):
        for y in (0.40, 1.64):
            nut(p, w @ at(x, y, 0.020, 0, FACE), 0.009)
    c = w @ at(-0.13, 0.62, 0.135)
    p.lathe("tom_enamel", c, [(0, 0.0), (0.050, 0.004), (0.095, 0.040), (0.112, 0.085), (0.112, 0.30), (0.112, 0.505), (0.120, 0.510), (0.120, 0.522), (0.112, 0.527)], 22)
    p.lathe("tom_enamel", c, [(0.112, 0.527), (0.120, 0.532), (0.120, 0.544), (0.100, 0.562), (0.050, 0.580), (0, 0.584)], 22)
    for k in range(6):  # screws with wings, so that it can be scalded without a spanner
        d = c @ at(0, 0, 0, k * 60 + 20) @ at(0.126, 0.527, 0)
        p.lathe("crew_bronze", d, [(0.008, -0.020), (0.008, 0.024), (0, 0.026)], 8)
        p.box("crew_bronze", d @ at(0, 0.030, 0, 30 * k), (0.034, 0.012, 0.005), 0)
    for y in (0.16, 0.40):
        p.lathe("crew_alu", c @ at(0, y, 0), [(0.1122, -0.013), (0.1150, -0.012), (0.1150, 0.012), (0.1122, 0.013)], 22)
        p.box("crew_alu", w @ at(-0.13, 0.62 + y, 0.026), (0.10, 0.026, 0.022), 0.003)
    e = c @ at(0, 0.285, 0.108, 0, FACE)
    p.lathe("crew_bronze", e, [(0.034, 0), (0.034, 0.012), (0.024, 0.014), (0.024, 0.006)], 18)
    p.lathe("forty_meal", e, [(0.024, 0.006), (0, 0.006)], 14)
    p.pipe("crew_bronze", [c @ Vector((0.0, 0.584, 0)), c @ Vector((0.0, 0.66, 0)), c @ Vector((0.15, 0.70, -0.07)), c @ Vector((0.15, 1.00, -0.085)), c @ Vector((0.15, 1.70, -0.085))], 0.010, 0.04, 9)
    p.pipe("crew_alu", [c @ Vector((-0.06, 0.03, -0.02)), c @ Vector((-0.10, -0.08, -0.04)), c @ Vector((-0.10, -0.42, -0.06)), c @ Vector((-0.10, -0.60, -0.075))], 0.012, 0.05, 9)
    # The drawer under it, and the scoop.
    shell(p, "forty_cream", w @ at(-0.13, 0.50, 0.110), (0.24, 0.12, 0.18), 0.012, 0.005)
    shell(p, "forty_cream", w @ at(-0.13, 0.50, 0.203), (0.225, 0.105, 0.010), 0.010, 0.003)
    p.pipe("crew_bronze", [w @ Vector(v) for v in ((-0.18, 0.505, 0.206), (-0.18, 0.505, 0.230), (-0.08, 0.505, 0.230), (-0.08, 0.505, 0.206))], 0.0048, 0.012, 8)
    mark(p, w @ at(-0.13, 0.33, 0.020), "limed", 0.20)
    mark(p, w @ at(0.19, 1.56, 0.020), "pot", 0.115)
    gauge(p, w @ at(-0.13, 1.56, 0.020), "dial1", 0.046)
    # Two shelves of jars, none of them alike, and what is written on them is what is in them.
    q = random.Random(8)
    for y in (0.70, 1.02):
        p.box("forty_top", w @ at(0.205, y, 0.095), (0.34, 0.012, 0.150), 0.003)
        for x in (0.05, 0.36):
            p.box("crew_alu", w @ at(x, y - 0.035, 0.055), (0.004, 0.060, 0.070), 0)
        p.pipe("crew_alu", [w @ Vector(v) for v in ((0.040, y + 0.01, 0.020), (0.040, y + 0.045, 0.166), (0.370, y + 0.045, 0.166), (0.370, y + 0.01, 0.020))], 0.0032, 0.02, 6)
        for k in range(3):
            r, h, full = q.uniform(0.036, 0.047), q.uniform(0.12, 0.20), q.uniform(0.15, 0.9)
            d = w @ at(0.092 + k * 0.112, y + 0.006, 0.095 + q.uniform(-0.01, 0.01))
            p.lathe("crew_glass", d, [(0, 0), (r * 0.94, 0), (r, 0.008), (r, h * 0.82), (r * 0.80, h * 0.93), (r * 0.80, h * 0.96)], 13)
            p.lathe("forty_meal" if k != 1 else "forty_tea", d, [(0, 0.004), (r * 0.9, 0.005), (r * 0.94, 0.010), (r * 0.94, h * 0.78 * full), (r * 0.4, h * 0.78 * full + 0.006), (0, h * 0.78 * full + 0.007)], 11)
            p.lathe(("crew_alu", "crew_bronze", "forty_green")[(k + (y > 1)) % 3], d, [(r * 0.87, h * 0.90), (r * 0.87, h), (r * 0.80, h * 1.02), (0, h * 1.02)], 13)
    return p


def wash():
    """Where the wall gives its water: a cock over a shallow basin, a glass that shows how much the walls still hold, a towel, a comb and a mirror that
    somebody turned round."""
    p = Raw("FortyWash")
    w = at(1.52, 0, TO, 180)
    # The basin, pressed out of one sheet, on two brackets.
    outer, rows = (0.52, 0.225), []
    for a, d, r, y in ((0.50, 0.215, 0.05, 0.80), (0.52, 0.235, 0.05, 0.86), (0.535, 0.245, 0.05, 0.905), (0.525, 0.235, 0.05, 0.912), (0.505, 0.215, 0.05, 0.905), (0.480, 0.190, 0.05, 0.86), (0.42, 0.150, 0.05, 0.822), (0.10, 0.05, 0.02, 0.816)):
        rows.append([w @ Vector((x, y, 0.125 + z)) for x, z in rounded(a, d, r, 5)])
    skin(p, "tom_enamel", rows)
    p.lathe("crew_bronze", w @ at(0, 0.8165, 0.125), [(0.020, 0), (0.018, 0.002), (0, 0.001)], 14)
    p.pipe("crew_alu", [w @ Vector(v) for v in ((0, 0.80, 0.125), (0, 0.66, 0.125), (0, 0.60, 0.07), (0, 0.30, 0.05), (0, 0.02, 0.05))], 0.018, 0.05, 11)
    for x in (-0.19, 0.19):
        p.slab("forty_green", w @ at(x, 0.80, 0.0, 90), [(0, 0), (0, -0.16), (-0.03, -0.16), (-0.20, -0.02), (-0.20, 0)], 0.005, 0.001)
    # The cock, and over it the sight glass, up the wall; the marks beside it are how high it stood each New Year.
    p.pipe("crew_bronze", [w @ Vector(v) for v in ((0.0, 1.12, 0.0), (0.0, 1.12, 0.075), (0.0, 1.12, 0.150), (0.0, 1.045, 0.150))], 0.0125, 0.03, 11)
    p.lathe("crew_bronze", w @ at(0.0, 1.132, 0.070), [(0.013, 0), (0.013, 0.016), (0.006, 0.020), (0.006, 0.040), (0, 0.040)], 10)
    p.box("crew_bronze", w @ at(0.0, 1.174, 0.070, 20), (0.070, 0.008, 0.012), 0.003)
    p.lathe("crew_bronze", w @ at(0.0, 1.12, 0, 0, FACE), [(0.030, 0), (0.030, 0.004), (0.018, 0.009)], 16)
    for y in (1.10, 1.96):
        p.box("crew_bronze", w @ at(-0.36, y, 0.022), (0.034, 0.030, 0.044), 0.005)
    p.tube("crew_glass", w @ Vector((-0.36, 1.112, 0.028)), w @ Vector((-0.36, 1.948, 0.028)), 0.0090, 10)
    p.tube("forty_water", w @ Vector((-0.36, 1.112, 0.028)), w @ Vector((-0.36, 1.62, 0.028)), 0.0066, 8)
    for k in range(11):
        p.box("shadow", w @ at(-0.325, 1.16 + k * 0.074, 0.0008), (0.030 if k % 5 == 0 else 0.018, 0.0028, 0.0010), 0)
    for k, y in enumerate((1.90, 1.81, 1.755, 1.69, 1.64)):
        mark(p, w @ at(-0.278 + 0.01 * (k % 2), y, 0.0), f"y{(1, 26, 51, 76, 101)[k]}", 0.026)
    mark(p, w @ at(0.20, 1.98, 0.0), "water", 0.100)
    b = w @ at(-0.30, 0, 0.17)
    p.lathe("forty_kettle", b, [(0, 0.006), (0.100, 0.006), (0.102, 0.0), (0.108, 0.020), (0.136, 0.245), (0.141, 0.250), (0.138, 0.255), (0.131, 0.248), (0.104, 0.024), (0, 0.022)], 20)
    p.pipe("steel", [b @ Vector(v) for v in ((-0.139, 0.235, 0.0), (-0.146, 0.200, 0.06), (-0.090, 0.155, 0.135), (0.0, 0.135, 0.158), (0.090, 0.155, 0.135), (0.146, 0.200, 0.06), (0.139, 0.235, 0.0))], 0.0030, 0.05, 5)
    # The mirror: its back to the room.
    c = w @ at(0.02, 1.56, 0.004, 0, 0, 1.5)
    shell(p, "forty_top", c @ at(0, 0, 0.008), (0.26, 0.34, 0.012), 0.012, 0.003)
    p.pipe("steel", [c @ Vector(v) for v in ((-0.08, 0.12, 0.016), (0.0, 0.215, 0.012), (0.08, 0.12, 0.016))], 0.0012, 0.01, 4)
    p.lathe("steel", c @ at(0, 0.213, 0, 0, FACE), [(0.005, 0), (0.004, 0.022), (0, 0.023)], 8)
    mark(p, c @ at(0, -0.03, 0.014), "drew8", 0.13, -2)
    # A towel on a rail, darned; soap in half a tin; a comb.
    p.pipe("crew_bronze", [w @ Vector(v) for v in ((0.36, 1.24, 0.0), (0.36, 1.24, 0.060), (0.74, 1.24, 0.060), (0.74, 1.24, 0.0))], 0.0075, 0.02, 9)
    c = w @ at(0.17, 0.912, 0.20)
    p.lathe("crew_alu", w @ at(-0.17, 0.905, 0.045), [(0, 0), (0.036, 0), (0.038, 0.004), (0.038, 0.020), (0.035, 0.020), (0.034, 0.005), (0, 0.004)], 18)
    pod(p, "forty_soap", w @ at(-0.17, 0.910, 0.045, 25, -90), (0.045, 0.030, 0.016), 0.010, 0.007, n=3, turns=3)
    return p


def line():
    """The drying line, from the last post on one side to the last on the other: what one person washed today."""
    p = Raw("FortyLine")
    z, a, b = START + EACH * IN_ROW - 0.10, Vector((-2.60, 2.44, 0)), Vector((2.60, 2.47, 0))

    def at_line(t):
        c = a.lerp(b, t)
        return Vector((c.x, c.y - 0.13 * 4 * t * (1 - t), z))
    pts = [at_line(k / 30) for k in range(31)]
    skin(p, "forty_cord", [[c + Vector((0, math.sin(g), math.cos(g))) * 0.0022 for g in (0, 1.26, 2.51, 3.77, 5.03)] for c in pts], smooth=True)
    for c in (a, b):
        p.lathe("crew_bronze", at(c.x, c.y, z, 0, 0, 90), [(0.004, -0.012), (0.010, -0.010), (0.010, 0.010), (0.004, 0.012)], 10)
    q = random.Random(3)
    # Socks, by the toe; a vest; a cloth; a pair of long drawers with one new knee.
    for k, (t, mat) in enumerate(((0.16, "crew_ochre"), (0.185, "crew_ochre"), (0.225, "tom_grey"), (0.25, "tom_rust"), (0.80, "crew_moss"), (0.823, "crew_moss"))):
        c = at_line(t)
        rows = []
        for i in range(11):
            u = i / 10
            r = 0.036 + 0.008 * math.sin(u * 5 + k)
            heel, way = 0.026 * math.exp(-((u - 0.52) / 0.10) ** 2), 1 if k % 2 else -1
            r *= 0.86 + 0.14 * min(1, abs(u - 0.62) * 6)
            rows.append([c + Vector((r * math.cos(g) * (0.62 + 0.40 * min(1, u * 7)) + heel * max(0.0, math.cos(g) * way) + 0.010 * u * way + 0.004 * math.sin(u * 6 + k), 0.004 - 0.39 * u, 0.011 * math.sin(g) * (1 + 0.5 * math.sin(g * 3 + u * 6)))) for g in [math.tau * j / 10 for j in range(10)]])
        skin(p, mat, rows)
        peg(p, at(c.x, c.y, z, q.uniform(-8, 8)))
    for t0, t1, long, mat, seed in ((0.30, 0.425, 0.66, "tom_sheet", 2), (0.60, 0.72, 0.52, "tom_stripe", 5)):
        l, r = at_line(t0), at_line(t1)
        wide = (r - l).length

        def spot(u, v, l=l, r=r, long=long, seed=seed, mat=mat):
            c = l.lerp(r, u)
            sag = 0.022 * 4 * u * (1 - u) * (1 if mat == "tom_sheet" else 0.6)
            deep = 0.022 * math.sin(u * 13 + seed + v * 1.5) * (0.3 + v) + 0.02 * noise.noise(Vector((u * 3, v * 2, seed)))
            if mat == "tom_sheet" and v < 0.3:  # the neck of a vest
                sag += 0.15 * math.exp(-((u - 0.5) / 0.20) ** 4) * (1 - v / 0.3)
            x = c.x
            if mat == "tom_sheet":  # and its shoulders
                mid = (l.x + r.x) / 2
                x = mid + (x - mid) * (0.70 + 0.30 * min(1.0, max(0.0, v - 0.20) / 0.10) ** 0.5)
            return (x + 0.010 * math.sin(v * 6 + u * 4), c.y - sag - long * v, z + deep)
        cloth(p, mat, at(), spot, 16, 12, wide, long)
        for t in ((t0 + 0.022, t1 - 0.022) if mat == "tom_sheet" else (t0 + 0.004, t1 - 0.004)):
            c = at_line(t)
            peg(p, at(c.x, c.y, z, q.uniform(-8, 8)))
    return p


def peg(p, w):
    for s in (-1, 1):
        p.box("forty_top", w @ at(0, 0.004, s * 0.006, 0, s * 5), (0.009, 0.062, 0.006), 0)
    p.tube("steel", w @ Vector((-0.006, 0.010, 0)), w @ Vector((0.006, 0.010, 0)), 0.007, 7)


# --- by the door --------------------------------------------------------------------------------------------------------------------

def torch():
    """What the door was opened with, set down where it was finished with: a small cutting set, its hose, and the dark glass."""
    p = Raw("FortyTorch")
    w = at(2.02, 0, FROM + 0.02)
    c = w @ at(0, 0, 0.14)
    shell(p, "forty_green", c @ at(0, 0.20, 0), (0.27, 0.34, 0.19), 0.035, 0.012)
    p.pipe("crew_bronze", [c @ Vector(v) for v in ((-0.09, 0.36, 0), (-0.09, 0.44, 0), (0.09, 0.44, 0), (0.09, 0.36, 0))], 0.009, 0.03, 9)
    for x in (-0.09, 0.09):
        shell(p, "rubber", c @ at(x, 0.017, 0), (0.030, 0.034, 0.17), 0.008, 0.004)
    gauge(p, c @ at(-0.062, 0.27, 0.095), "dial1", 0.036)
    p.lathe("crew_bronze", c @ at(0.066, 0.27, 0.095, 0, FACE), [(0.024, 0), (0.024, 0.014), (0.018, 0.018), (0, 0.018)], 14)
    p.pipe("cable", [c @ Vector(v) for v in ((0.0, 0.12, 0.095), (0.0, 0.10, 0.150), (-0.10, 0.012, 0.24), (-0.26, 0.010, 0.18), (-0.30, 0.010, 0.02), (-0.16, 0.011, -0.03 + 0.25), (0.05, 0.012, 0.30), (0.20, 0.012, 0.22), (0.28, 0.012, 0.30))], 0.0085, 0.05, 8)
    h = c @ at(0.30, 0.018, 0.33, 60)
    p.lathe("rubber", h @ at(0, 0, 0, 0, 90), [(0, -0.075), (0.013, -0.072), (0.014, 0.0), (0.012, 0.060), (0.008, 0.066)], 11)
    p.lathe("steel", h @ at(0, 0, 0, 0, 90), [(0.008, 0.066), (0.0075, 0.120), (0.004, 0.142), (0, 0.142)], 10)
    # Dark glass in a frame of tin, with a cord to go round the head.
    g = w @ at(-0.26, 1.42, -0.018)
    hook(p, g @ at(0, 0.13, 0))
    shell(p, "crew_alu", g @ at(0, -0.02, 0.024, 0, 6), (0.150, 0.105, 0.012), 0.02, 0.004)
    p.box("crew_glass", g @ at(0, -0.02, 0.0312, 0, 6), (0.110, 0.060, 0.002), 0.0005)
    p.pipe("forty_cord", [g @ Vector(v) for v in ((-0.070, -0.01, 0.026), (-0.040, 0.09, 0.040), (0.0, 0.102, 0.044), (0.040, 0.09, 0.040), (0.070, -0.01, 0.026))], 0.0018, 0.02, 5)
    return p


def roster():
    """On the left of the way in: a board with a peg for each of the forty and a tag on it; the one who has the day hangs by itself, underneath."""
    p = Raw("FortyRoster")
    w = at(-1.98, 1.50, FROM + 0.002)
    shell(p, "forty_top", w @ at(0, 0, 0.009), (0.74, 0.80, 0.016), 0.015, 0.004)
    for sx in (-0.345, 0.345):
        for sy in (-0.375, 0.375):
            stud(p, w @ at(sx, sy, 0.017), 0.006)
    q = random.Random(6)
    for k in range(40):
        x, y = -0.27 + (k % 5) * 0.135, 0.335 - (k // 5) * 0.082
        c = w @ at(x, y, 0.017)
        p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.0030, 0), (0.0036, 0.011), (0, 0.012)], 5)
        if k == 0:
            continue
        d = c @ at(0, -0.002, 0.004, 0, -4, q.uniform(-5, 5)) @ at(0, -0.021, 0)
        loft(p, "crew_alu" if k % 7 else "crew_bronze", d, [(0.108, 0.040, 0.006, -0.0008), (0.108, 0.040, 0.006, 0.0008)], n=1)
        shape = fit.MARKS[f"name{k}"][4]
        mark(p, d @ at(0, -0.003, 0.0010), f"name{k}", min(0.022, 0.098 / shape), 0, 0.0004, True)
    c = w @ at(0.0, -0.345, 0.017)
    p.lathe("crew_bronze", c @ at(0, 0.0, 0, 0, FACE), [(0.0045, 0), (0.0045, 0.016), (0.0065, 0.018), (0, 0.019)], 8)
    d = c @ at(0, -0.024, 0.006, 0, -4, 2)
    shell(p, "crew_alu", d, (0.108, 0.040, 0.0016), 0.006, 0.0005)
    mark(p, d @ at(0, -0.003, 0.0010), "name0", 0.022, 0, 0.0004, True)
    return p


def kept():
    """What is somewhere once: a broom, a stool that was given up on, the felt that hung over the hole, two coats, a basket of wool."""
    p = Raw("FortyKept")
    # The broom, by the way in on the left.
    c = at(-1.60, 0, FROM + 0.055, 0, 0, 3)
    p.tube("crew_alu", c @ Vector((0, 0.13, 0)), c @ Vector((0, 1.36, -0.030)), 0.0110, 9)
    p.lathe("rubber", c @ at(0, 1.27, -0.0275), [(0.0115, -0.09), (0.0150, -0.08), (0.0150, 0.08), (0.0115, 0.10), (0, 0.10)], 9)
    p.box("forty_top", c @ at(0, 0.115, 0.004), (0.30, 0.035, 0.050), 0.006)
    q = random.Random(2)
    for k in range(22):
        x, z = -0.138 + (k % 11) * 0.0276, -0.010 + 0.024 * (k // 11)
        skin(p, "forty_bristle", [[c @ Vector((x + a + d * h + q.uniform(-0.003, 0.003), 0.100 - h, z + b)) for a, b in ((-0.012, -0.009), (0.012, -0.009), (0.012, 0.009), (-0.012, 0.009))] for h, d in ((0.0, 0.0), (0.05, x * 0.4), (0.096, x * 0.9))])
    # The plug of felt on its string, that hung over the hole.
    g = at(-1.34 - 0.04, 1.52, 0.56, 90)
    hook(p, g)
    p.pipe("forty_cord", [g @ Vector(v) for v in ((0, -0.02, 0.036), (0.004, -0.12, 0.022), (0, -0.20, 0.018))], 0.0016, 0.03, 5)
    p.lathe("crew_felt", g @ at(0, -0.245, 0.020), [(0, 0.045), (0.014, 0.040), (0.022, 0.010), (0.030, -0.018), (0.028, -0.024), (0, -0.026)], 14)
    # A coat on the first divider's hook on the right, long, and darned at the pocket.
    for x, z, y, long, mat, seed, turn in ((2.42, FROM + 0.004, 1.86, 1.02, "crew_wool", 4, 0),):
        coat(p, at(x, y, z, turn), long, seed, mat)
    # The basket of what can still be unpicked, at the foot of the table.
    b = at(1.86, 0, 4.22, 20)
    rows = []
    for y, r in ((0.0, 0.135), (0.02, 0.145), (0.12, 0.158), (0.225, 0.166), (0.235, 0.168), (0.235, 0.156), (0.12, 0.148), (0.04, 0.138)):
        rows.append([b @ Vector(((r + 0.0035 * (1 if (k + int(y * 60)) % 2 else -1)) * math.cos(a), y, (r * 0.86 + 0.0035 * (1 if (k + int(y * 60)) % 2 else -1)) * math.sin(a))) for k, a in enumerate([math.tau * k / 28 for k in range(28)])])
    skin(p, "forty_cord", rows)
    for k, (dx, dz, r, mat) in enumerate(((0.05, 0.03, 0.062, "tom_grey"), (-0.06, -0.02, 0.058, "crew_rust"), (0.0, -0.075, 0.050, "crew_moss"), (-0.02, 0.075, 0.052, "tom_ochre"), (0.085, -0.055, 0.044, "tom_navy"))):
        d = b @ at(dx, 0.175 + 0.012 * k, dz, k * 50, k * 40)
        p.lathe(mat, d, [(0, -r), (r * 0.6, -r * 0.8), (r * 0.95, -r * 0.3), (r, 0.1 * r), (r * 0.75, r * 0.66), (0, r)], 14)
        for j in range(3):
            p.lathe(mat, d @ at(0, 0, 0, j * 40, 25 + j * 45), [(r * 0.995, -0.006), (r * 1.045, 0.0), (r * 0.995, 0.006)], 12)
    return p


def coat(p, w, long, seed, mat, sleeves=0.60, buttons=True):
    """Hung by its loop: from there it falls in folds, and its sleeves in front of it."""
    q = random.Random(seed)
    def hang(top, half, deep, long_, many, lean, lag, n=26, m=8):
        a0, b0, rows = q.uniform(0, 6), q.uniform(0, 6), []
        for j in range(m + 1):
            t = j / m
            s = min(1.0, t / 0.22) ** 0.6
            f = 0.05 + 0.24 * min(1.0, t / 0.5)
            row = []
            for a in (math.tau * k / n for k in range(n)):
                u = f * math.sin(a * many + a0 + 0.6 * math.sin(a * 2 + b0) + 0.5 * math.sin(t * 3 + a))
                r = 1 + u * (0.45 + 0.55 * abs(math.sin(a)))
                row.append(w @ (top + Vector(((0.016 + (half - 0.016) * s * (1 + 0.12 * t)) * math.cos(a) * r + lean * t, -long_ * t + 0.012 * math.sin(a * 2 + b0) * t, max(-0.014, (0.012 + (deep - 0.012) * s) * math.sin(a) * r + lag * t)))))
            rows.append(row)
        c = sum(rows[-1], Vector()) / n
        rows.append([c + (v - c) * 0.90 + Vector((0, 0.03, 0)) for v in rows[-1]])
        skin(p, mat, rows, smooth=True)
    hook(p, w)
    hang(Vector((0, -0.02, 0.050)), 0.175, 0.058, long, 5, 0.0, 0.0)
    for s in (-1, 1):
        hang(Vector((s * 0.105, -0.085, 0.066)), 0.052, 0.036, sleeves, 2, s * 0.052, 0.020, 11, 6)
    skin(p, mat, [[w @ Vector((x * math.cos(a) * 0.080, -0.030 - y + 0.018 * math.sin(a), 0.056 + z * math.sin(a))) for a in [math.tau * k / 14 for k in range(14)]] for x, y, z in ((0.80, -0.010, 0.030), (1.25, 0.030, 0.052), (1.10, 0.055, 0.046))], smooth=True)
    for k in range(4 if buttons else 0):
        p.lathe("crew_bronze", w @ at(0.018, -0.20 - k * 0.15, 0.112 + 0.004 * k, 0, FACE), [(0.011, 0), (0.011, 0.003), (0.004, 0.0035), (0, 0.003)], 9)


def own():
    """What is somebody's: jumpers on the posts, paper on a pin, birds folded out of forms."""
    p = Raw("FortyOwn")
    for s, k, y, mat, seed in ((1, 4, 2.02, "crew_rust", 3), (-1, 6, 1.98, "tom_grey", 9), (1, 8, 2.05, "crew_moss", 5)):
        w = side(s, START + EACH * k, y, RAIL + 0.010)
        coat(p, w, 0.62, seed, mat, 0.46, False)
    q = random.Random(17)
    for s, k, t in ((1, 0, 0), (-1, 1, 0), (-1, 3, 0), (1, 2, 0), (-1, 4, 1), (1, 6, 0), (-1, 8, 0), (1, 3, 1), (-1, 5, 0), (1, 9, 0)):
        w = side(s, START + EACH * (k + 0.5))
        for j in range(1 + (k + t) % 3):
            c = w @ at(s * (-0.62 + 0.30 * j) + q.uniform(-0.05, 0.05), TIERS[t] + 0.66 + q.uniform(-0.05, 0.12), 0.004, 0, -2, q.uniform(-6, 6))
            a, b = q.choice(((0.17, 0.21), (0.20, 0.15), (0.13, 0.13)))
            p.box(("forty_paper", "tom_sheet", "forty_tape")[(k + j) % 3], c, (a, b, 0.0008), 0)
            mark(p, c @ at(0, 0, 0.0004), f"drew{q.randrange(10)}" if (k + j) % 4 else f"note{q.randrange(36)}", b * 0.78 if (k + j) % 4 else 0.026, 0, 0.0004, True)
            p.lathe("crew_bronze", c @ at(0, b * 0.44, 0.0004, 0, FACE), [(0.0055, 0), (0, 0.005)], 6)
    # Birds, on threads, over the head of the fourth on the right: thirteen berths can see them.
    for j in range(5):
        c = at(2.75 - 0.10 * j, 2.42 - 0.07 * ((j * 2) % 5), START + EACH * 3 + 0.55 + 0.17 * j, j * 47)
        p.tube("forty_cord", c @ Vector((0, 0.01, 0)), Vector((c.translation.x, HIGH - 0.002, c.translation.z)), 0.0007, 3)
        for g in (-1, 1):
            for tri in (((0, 0, -0.055), (0, 0.018, 0.045), (g * 0.075, 0.034, -0.012)), ((0, 0, -0.055), (g * 0.012, -0.022, 0.0), (0, 0.018, 0.045))):
                for turn in (1, -1):
                    f = p.bm.faces.new([p.bm.verts.new(c @ Vector(v)) for v in tri[::turn]])
                    f.material_index = p._slot("forty_paper")
                    f.normal_update()
                    p.inward.append((f, f.calc_center_median() + f.normal))
    return p


def hung():
    """What is as thin as a sheet, and so throws no shadow of its own: towels over the rails of the berths, and the one by the basin."""
    p = Raw("FortyHung")
    for s, k, x0, mat, long in ((-1, 2, 0.35, "tom_tick", 0.62), (1, 5, 1.10, "tom_stripe", 0.50), (-1, 7, 0.75, "crew_moss", 0.56)):
        t = TIERS[1]
        w = side(s, START + EACH * k)

        def spot(u, v, x0=x0, long=long, s=s, k=k):
            a = long * v
            over = long * 0.36
            down = min(1.0, max(0.0, a - over) * 4)  # held flat by the rail, and in folds as it comes away from it
            wave = 0.014 * down * (1 + math.sin(u * 17 + k + 0.9 * math.sin(a * 5)))
            x = s * (x0 + 0.34 * (u - 0.5) * (1 - 0.13 * down) + 0.17 + 0.012 * math.sin(a * 7 + k))
            if a < over:
                return (x, t + 0.007 + 0.3 * wave, 0.880 - (over - a))
            return (x, t + 0.004 - (a - over) + 0.020 * down * (u - 0.4), 0.898 + wave + 0.02 * (a - over))
        cloth(p, mat, w, spot, 16, 10, 0.34, long)
    w = at(1.52, 0, TO, 180)

    def spot(u, v):
        x = 0.40 + 0.29 * u
        long, over = 0.80, 0.44
        s = v * long
        fold_ = 0.007 * math.sin(u * 15 + 1) * min(1, abs(s - over + 0.02) * 6)
        if s < over:
            return (x + 0.008 * math.sin(s * 9), 1.250 - (over - s), 0.071 + fold_ + 0.004)
        return (x, 1.250 - (s - over), 0.048 - 0.4 * fold_)
    cloth(p, "tom_tick", w, spot, 14, 18, 0.31, 0.80)
    return p


def tally():
    """What is written: once round the room by the year, from the left of the way in, and two and a half of a second line over the first bed."""
    p = Raw("FortyTally")
    # As one reads: on every wall its x runs to the reader's right. So it starts at the right of the way in and ends at the left of it.
    front_, end_ = at(0, LINE1, FROM), at(0, LINE1, TO, 180)
    spans = [(front_, W + 0.075, 3.49), (side(1, 0, LINE1), FROM + 0.02, TO - 0.01), (end_, -3.49, 3.49), (side(-1, 0, LINE1), -(TO - 0.01), -(FROM + 0.02)), (front_, -3.49, -W - 0.075)]
    q, year, was = random.Random(9), 0, -1
    order = list(range(24))
    for w, a, b in spans:
        n = int(abs(b - a) / YEAR)
        gap = abs(b - a) / n
        for k in range(n):
            year += 1
            if year > 100:
                break
            x = a + (gap * (k + 0.5)) * (1 if b > a else -1)
            pick = q.choice([o for o in order if o not in (was, was - 1)])
            was = pick
            mark(p, w @ at(x + q.uniform(-0.003, 0.003), q.uniform(-0.006, 0.006), 0.0), f"year{pick}", HIGH1, q.uniform(-0.5, 0.5), 0.0022, True)
            mark(p, w @ at(x - 0.21 + q.uniform(-0.01, 0.02), 0.226, 0.0), f"y{year}", 0.040, q.uniform(-4, 4), 0.0022, True)
            if q.random() < 0.55:
                name = f"note{q.randrange(36)}"
                mark(p, w @ at(x + 0.05 + q.uniform(-0.03, 0.03), 0.228, 0.0), name, 0.032, q.uniform(-2, 2), 0.0022, True)
    # The second line, under where the first began, by the way in.
    w = at(0, 2.340, FROM)
    for k in range(2):
        mark(p, w @ at(1.72 + 0.512 * k, 0, 0.0), f"year{(5, 17)[k]}", HIGH1, 0, 0.0022, True)
        mark(p, w @ at(1.51 + 0.512 * k, 0.226, 0.0), f"y{101 + k}", 0.040, 2 * k, 0.0022, True)
    last_ = HIGH1 * fit.MARKS["yearlast"][4]
    mark(p, w @ at(2.490 + last_ / 2, 0, 0.0), "yearlast", HIGH1, 0, 0.0022, True)
    mark(p, w @ at(2.535, 0.226, 0.0), "y103", 0.040, -3, 0.0022, True)
    mark(p, w @ at(2.82, 0.03, 0.0), "grip1", 0.26, 0, 0.0020, True)
    # And a name to every berth, on a tape round its rail.
    for s in (-1, 1):
        for t in range(2):
            for k in range(IN_ROW):
                n = (0 if s < 0 else 20) + t * 10 + k
                mark(p, side(s, START + EACH * k + 0.62 + q.uniform(-0.12, 0.35), TIERS[t] - 0.082 + q.uniform(-0.012, 0.012), RAIL - 0.0078), f"name{n}", 0.036, q.uniform(-1.5, 1.5), 0.0012, True)
    return p


# --- all of it -----------------------------------------------------------------------------------------------------------

def bay(k):
    return START + EACH * (k + 0.5)


def stands():
    """What is set down more than once, or not drawn where it is: place and turn."""
    out = {n: [] for n in ("FortyWallA", "FortyWallB", "FortyWallC", "FortyWallD", "FortyBerthA", "FortyBerthB", "FortyBerthC", "FortyBerthD", "FortyCeilA", "FortyCeilB", "FortyPillowA", "FortyPillowB",
                           "FortyBootsA", "FortyBootsB", "FortyBootsC", "FortySlippers", "FortyBox", "FortyBag", "FortyStoolA", "FortyStoolB", "FortyStoolC")}
    for s in (-1, 1):
        for k in range(IN_ROW):
            which = (k * 2 + (k // 3)) % 2
            w = side(s, bay(k))
            out[("FortyWallA", "FortyWallB")[which] if s > 0 else ("FortyWallC", "FortyWallD")[which]].append(w)
            which = (k + k // 4) % 2
            # Each has its post at its left: on the right wall that is nearer the door, on the left one further from it.
            out[("FortyBerthA", "FortyBerthB")[which] if s > 0 else ("FortyBerthC", "FortyBerthD")[which]].append(w)
    for k in range(IN_ROW):
        out["FortyCeilB" if k in (2, 5, 8) else "FortyCeilA"].append(at(0, 0, bay(k)))
    q = random.Random(12)
    for s in (-1, 1):
        for t in range(2):
            for k in range(IN_ROW):
                out[f"Forty{'PillowA' if q.random() < 0.5 else 'PillowB'}"].append(at(s * BED_X + q.uniform(-0.015, 0.015), TIERS[t] + 0.001, FIRST + EACH * k + 1.72, q.uniform(-4, 4) + (180 if q.random() < 0.5 else 0)))
    kinds = ["FortyBootsA", "FortySlippers", "FortyBootsB", "FortyBox", "FortyBootsC", "FortyBag"]
    for s in (-1, 1):
        for k in range(IN_ROW):
            z = FIRST + EACH * k
            picks = [kinds[(k * 5 + (s > 0) * 2) % 6], kinds[(k * 5 + 3 + (s > 0)) % 6]]
            if s < 0 and k == 0:
                continue  # nobody's, for a hundred years
            for j, n in enumerate(picks):
                deep = 0.30 if n in ("FortyBox", "FortyBag") else 0.15
                turn = (90 if s < 0 else -90) + (0 if n in ("FortyBox", "FortyBag") else 180) + q.uniform(-9, 9)
                out[n].append(at(s * (HALF - RAIL + deep + q.uniform(-0.02, 0.05)), 0.002, z + 0.50 + 0.75 * j + q.uniform(-0.10, 0.10), turn))
    for k, (x, z) in enumerate(STOOLS):
        out[("FortyStoolA", "FortyStoolB", "FortyStoolC", "FortyStoolB", "FortyStoolA")[k]].append(at(x, 0.0, z, (4, -7, 176, 186, 171)[k]))
    return {n: w for n, w in out.items() if w}


def eyes():
    """Where a head can be: down the middle, bent to what lies in either tier or under it, over the table, at the end wall, and in the way in."""
    out = [(x, y, z) for x in (-2.35, -1.2, 0, 1.2, 2.35) for y in (0.22, 0.9, 1.55, 2.2) for z in [1.1 + 1.3 * k for k in range(15)]]
    out += [(x, y, 20.05) for x in (-2.2, -1, 0, 1, 2.2) for y in (0.5, 1.2, 1.8, 2.4)]
    out += [(x, y, z) for x in (-1.1, 0, 1.1) for y in (0.4, 1.3, 1.8) for z in (-1.5, -0.5, 0.2)]
    out += [(x, y, z) for x in (0.9, 1.5, 2.1) for y in (1.0, 1.25) for z in (2.1, 2.7, 3.3, 3.9)]
    return [(x, -z, y) for x, y, z in out]


SINGLE = ("FortyOnIt", "FortyLamp", "FortySleeve", "FortyClip", "FortyLine", "FortyKept", "FortyTorch", "FortyOwn", "FortyHung", "FortyTally")
LOOSE = ("FortyBoots", "FortySlippers", "FortyBox", "FortyBag", "FortyStool", "FortyPillow")


def draw():
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/forty_room.json").read_text()).items()})
    fit.LIT.clear()
    made = [floor(), wall("FortyWallA", 1, 1, False), wall("FortyWallB", 1, 6, True), wall("FortyWallC", -1, 3, False), wall("FortyWallD", -1, 8, True), ceiling("FortyCeilA", 1, False), ceiling("FortyCeilB", 2, True),
            end_wall(), front(), way(), rim(), berth("FortyBerthA", 1, 2), berth("FortyBerthB", 1, 5), berth("FortyBerthC", -1, 4), berth("FortyBerthD", -1, 7), last(), loops(),
            table(), on_it(), lamp(), sleeve(), clip(), stool("FortyStoolA", 1), stool("FortyStoolB", 2), stool("FortyStoolC", 3), boots("FortyBootsA", 1, "strap", 0.205), boots("FortyBootsB", 2, "crew_pad", 0.17), boots("FortyBootsC", 3, "crew_slate", 0.0),
            slippers(), kit_box(), bag(), pillow("FortyPillowA", 1), pillow("FortyPillowB", 4), cold(), pot(), wash(), line(), torch(), roster(), kept(), own(), hung(), tally()]
    obs = [p.done() for p in made]
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    where, copies = stands(), []
    for ob in obs:
        for k, w in enumerate(where.get(ob.name, [])):
            o = ob
            if k:
                o = bpy.data.objects.new(f"{ob.name}Copy{k}", ob.data)
                bpy.context.scene.collection.objects.link(o)
                copies.append(o)
            o.matrix_world = put @ w @ back
    fit.LIT.append((Vector((0.0, 2.325, TO - 0.30)), Vector((1, 0, 0)), 0.50, "forty_low"))
    bpy.context.view_layer.update()
    return obs, copies, where


def main(out, quick=False):
    obs, copies, where = draw()
    fit.settle_marks(obs, copies)
    if not quick:
        loose = [o for o in obs if o.name.startswith((*LOOSE, *SINGLE))]
        inner = [o for o in obs if o not in loose]
        only_seen(inner, eyes(), also=[*loose, *copies])
        for ob in loose:
            if ob.name != "FortyTally":
                only_seen([ob], [*round_about(ob, 90), *round_about(ob, 20)], keep=("strip", "shadow"))
    total = 0
    for ob in obs:
        n = sum(len(f.vertices) - 2 for f in ob.data.polygons)
        many = max(1, len(where.get(ob.name, [])))
        total += n * many
        print(f"{ob.name}: {n} triangles x {many}; wrote", flush=True)
    print(f"the room as placed: {total} triangles; wrote", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    s["lane"], s["airy"], s["reach"], s["bright"] = [0.0, 0.75], 1, 9.0, 0.25
    s["lit"] = json.dumps([[*(round(v, 4) for v in (*e[0], *e[1])), round(e[2], 3), *e[3:]] for e in fit.LIT])
    s["stands"] = json.dumps({n: [[round(v, 4) for v in (*q.translation, *(c for r in range(3) for c in q.col[r].to_3d()))] for q in places] for n, places in where.items()})
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
