"""What the leaving left on the deck of the Parasol: the line from the ward to the lock and the tags on it, the boards that the sick went over on, the
reel they breathed off, lamps on poles, what things were lashed to, chalk; and on the ward's big wall what a wall like that has on it.

    blender --background --python tools/blender/parasol_left.py -- parasol_left.blend

The card is in docs/superpowers/specs/2026-12-27-the-bright.md: What the leaving left on her deck. Nothing falls here: what is slack stands where it was
let go of. Nothing here lies in a way that is walked, and where the line has to cross one it goes down along the deck or stands up overhead.
What is one of a kind is drawn where it stands, in metres from the foot of the mast; mill/mill_parasol_left.gd puts out the rest.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import parasol_deck as deck  # noqa: E402
from fit import Raw, grab_rail, mark  # noqa: E402
from pages import lay_out  # noqa: E402
from parasol_deck import around, cable, flat, tag  # noqa: E402
from parts import FACE, bezel, curve, flex, hoop, loft, lofted, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

HOOK = 1.0  # how high the line goes
WARD, FOLDS = 36.0, 12.66  # the outside of the ward's wall, and of the linen room's west side
DARK_FROM = 20.0  # the light never comes nearer the mast than this
SHEETS = Path(__file__).resolve().parents[2] / "assets/marks"


def ribbon(p, points, side, wide=0.044, mat="webbing", thick=0.003, step=0.08, twist=0.0):
    """Webbing along a line, flat to `side`, which it may turn away from by `twist` degrees by its end."""
    line, side, rows = curve(points, step), Vector(side).normalized(), []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        s = (side - way * side.dot(way)).normalized()
        o = way.cross(s)
        a = math.radians(twist) * k / (len(line) - 1)
        s, o = s * math.cos(a) + o * math.sin(a), o * math.cos(a) - s * math.sin(a)
        rows.append([c + s * x * wide / 2 + o * y * thick for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
    skin(p, mat, rows)


def stud(p, where, r):
    """A bolt's head, out along +y: seen from a stride off at the least, so it has six sides and a top and no more."""
    p.lathe("steel", where, [(r * 1.5, 0), (r * 1.45, r * 0.22), (r, r * 0.24), (r * 0.94, r * 0.95), (0, r)], 6)


def buckle(p, where, wide=0.05):
    """What a strap is drawn tight by, facing +z, the strap along its y."""
    bezel(p, "steel", where, (wide + 0.022, 0.075, 0.010), (wide - 0.004, 0.050, 0.006), 0.010, 0.002, n=2)
    p.tube("steel", where @ Vector((-wide / 2, 0, 0.006)), where @ Vector((wide / 2, 0, 0.006)), 0.005, 6)
    loft(p, "alu", where @ at(0, 0.010, 0.008), [(wide - 0.008, 0.046, 0.006, 0.0), (wide - 0.012, 0.040, 0.006, 0.006)], n=2)


# --- the line -----------------------------------------------------------------------------------------

# Every place where it is held, from the ward's door: a post, or something else that was there already.
POSTS = [(32.6, 13.0), (32.7, 9.8), (32.6, 6.6), (32.7, 2.0), (32.6, -3.2), (31.7, -6.4), (30.6, -9.4), (25.4, -10.2), (18.3, -10.9), (14.2, -11.0), (10.2, -11.9)]
LET_GO = (32.7, 2.0)  # its clip has opened
RAIL_END, LOCK_GRIP = Vector((22.035, 0.955, -10.60)), Vector((8.60, 1.18, -16.27))
WAITS = [Vector((34.585, 1.02, -10.06)), Vector((34.585, 1.02, 4.94))]  # the near post of each alcove
EYES = [(9.95, -13.15), (9.55, -14.95), (10.15, -20.3), (10.75, -25.80)]  # let down along the deck, where people have to go over it


def line_post():
    """A post for the line: a foot that turns into a socket in the deck, a thin tube, a clip like a pig's tail that a glove can work. The line goes by
    its middle, along z."""
    p = Raw("LinePost")
    shell(p, "steel", at(0, 0.020, 0, 45, -90), (0.17, 0.17, 0.016), 0.045, 0.004)
    p.lathe("para_frame", at(0, 0.026, 0), [(0.052, 0), (0.050, 0.030), (0.032, 0.040), (0.028, 0.115), (0.021, 0.122)], 12)
    p.tube("steel", (-0.062, 0.075, 0), (0.062, 0.075, 0), 0.007, 7)
    p.tube("alu", (0, 0.06, 0), (0, HOOK - 0.035, 0), 0.0165, 9)
    p.lathe("strap", at(0, 0.62, 0), [(0.0166, -0.07), (0.0195, -0.066), (0.0195, 0.066), (0.0166, 0.07)], 9)
    p.lathe("alu", at(0, HOOK - 0.045, 0), [(0.0166, -0.03), (0.024, -0.026), (0.024, 0.008), (0.010, 0.016), (0, 0.016)], 9)
    tail = [Vector((0.030 * math.sin(a) * (1 - 0.10 * a / 6), HOOK + 0.004 - 0.032 * math.cos(a), 0.006 * a)) for a in (k * 0.60 for k in range(12))]
    skin(p, "alu", around(tail, 0.0052, 5))
    return p.done()


TAGS = [((32.65, 11.6), 1), ((32.65, 11.2), 2), ((32.65, 8.3), 3), ((32.7, 5.6), 5), ((32.4, -1.0), 4), ((32.0, -5.2), 8), ((28.5, -9.7), 6), ((33.1, -9.8), 9), ((27.3, -9.9), 7), ((23.9, -10.4), 10), ((17.0, -10.93), 11), ((15.4, -10.97), 12)]


def hand_line():
    """The line itself, drawn where it goes, and what is left on it; and a thicker one that is never seen, only its shadow: the line is thinner than a dot
    of what the light keeps its shadows on, and what it threw came out in dashes."""
    p, thick, q = Raw("HandLine"), Raw("HandLineShade"), random.Random(6)
    hold = [Vector((x, HOOK, z)) for x, z in POSTS]
    ways = [[*hold[:3], Vector((32.72, 1.22, 5.3)), Vector((33.0, 1.74, 3.9)), Vector((32.75, 2.05, 2.3)), Vector((32.25, 1.92, 0.7)), Vector((32.45, 1.36, -1.3)), hold[4]],
            hold[4:8] + [RAIL_END], [RAIL_END, *hold[8:]], [hold[10], *(Vector((x, 0.045, z)) for x, z in EYES[:2]), LOCK_GRIP], [Vector((EYES[1][0], 0.045, EYES[1][1])), *(Vector((x, 0.045 + 0.05 * (z < -25), z)) for x, z in EYES[2:])]]
    # And a branch to each of the two places where one waits, tied round the post of it, so that nobody need let go to step in.
    ways += [[hold[6], WAITS[0]], [hold[2], WAITS[1]]]
    all_ = []
    for n, way in enumerate(ways):
        rows = []
        if n:  # drawn tight: straight from hold to hold
            for a, b in zip(way, way[1:]):
                m = max(2, round((b - a).length / 0.55))
                bow = Vector((q.uniform(-1, 1), q.uniform(-0.6, 1), q.uniform(-1, 1))) * 0.020
                rows += [a.lerp(b, k / m) + bow * math.sin(math.pi * k / m) for k in range(m)]
            rows.append(way[-1])
        else:
            rows = curve(way, 0.18)
        all_ += rows
        skin(p, "cord", around(rows, 0.0085, 5))
        if n != 3 and n != 4:  # those lie along the dark deck
            skin(thick, "cord", around(rows if n == 0 else [v for w in zip(way, way[1:]) for v in w][::2] + [way[-1]], 0.027, 4))
    # Where it begins, is made fast, and ends: turns drawn tight, a tail.
    x, z = POSTS[0]
    for k in range(5):
        hoop(p, "cord", at(x, HOOK - 0.11 + k * 0.016, z, 0, 6), 0.026, 0.0082, 12, 5)
    cable(p, [(x, HOOK - 0.11, z + 0.026), (x + 0.02, HOOK - 0.06, z + 0.13), (x - 0.05, HOOK + 0.05, z + 0.24), (x - 0.02, HOOK + 0.02, z + 0.36)], 0.0085, "cord", 7, 0.04)
    for c, r, turn in ((RAIL_END, 0.045, FACE), (LOCK_GRIP, 0.034, 0)):
        for k in range(4):
            hoop(p, "cord", at(*c) @ at(0, 0, 0, 0, turn) @ at(0, -0.03 + k * 0.018, 0, 0, 5), r, 0.0085, 12, 5)
    for c in WAITS:
        for k in range(4):
            y = c.y - 0.03 + k * 0.018
            skin(p, "cord", around([Vector((c.x + a, y + 0.004 * a / 0.05, c.z + b)) for a, b in (*rounded(0.078, 0.162, 0.012, 2), rounded(0.078, 0.162, 0.012, 2)[0])], 0.0085, 6))
        cable(p, [(c.x - 0.045, c.y + 0.02, c.z + 0.03), (c.x - 0.12, c.y + 0.10, c.z + 0.05), (c.x - 0.10, c.y + 0.24, c.z - 0.02), (c.x - 0.19, c.y + 0.30, c.z + 0.05)], 0.0085, "cord", 6, 0.05)
    for x, z in EYES:
        y = 0.075 if z < -25 else 0.022
        shell(p, "steel", at(x, y, z, 20, -90), (0.10, 0.075, 0.012), 0.02, 0.003)
        hoop(p, "steel", at(x, y + 0.026, z, 10, FACE), 0.024, 0.006, 14, 6)
    # A lanyard off it to the trolley, tied round the bow with more turns than it needs, and what was over standing up off it.
    a, b = Vector((25.75, HOOK, -10.14)), Vector((26.25, 1.02, -8.86))
    skin(p, "cord", around(curve([a, Vector((25.80, 1.16, -9.80)), Vector((26.15, 1.20, -9.25)), b + Vector((0, 0, -0.03))], 0.08), 0.0065, 6))
    for k in range(6):
        hoop(p, "cord", at(b.x, b.y - 0.03 + k * 0.0125, b.z, 0, 4), 0.031, 0.0064, 11, 5)
    cable(p, [(b.x + 0.03, b.y, b.z), (b.x + 0.13, b.y + 0.09, b.z + 0.03), (b.x + 0.12, b.y + 0.27, b.z - 0.06), (b.x + 0.24, b.y + 0.38, b.z - 0.02)], 0.0065, "cord", 6, 0.04)
    # The tags: one to a bed, clipped on at the ward and left at the lock, or let go of on the way. They stand out as they were left.
    for (x, z), k in TAGS:
        c = min(all_, key=lambda v: (v.x - x) ** 2 + (v.z - z) ** 2)
        c = Vector((c.x, c.y, c.z))
        hoop(p, "alu", at(*c, q.uniform(0, 180), q.uniform(30, 150)), 0.017, 0.0024, 9, 4)
        w = at(*c, -90 + q.uniform(-24, 24), q.uniform(-18, 30), q.uniform(-70, 25)) @ at(0.088, 0, 0)
        shell(p, "para_sleeve", w, (0.150, 0.050, 0.0016), 0.010, 0)
        for s in (0, 180):
            mark(p, w @ at(0, 0, 0, s) @ at(0, 0, 0.0008), f"tag{k}", 0.040, laid=True)
    for k, z in enumerate((12.6, 9.2, 8.9, -7.4, -8.0)):  # hooks with nobody on them
        c = min(all_, key=lambda v: abs(v.z - z) + (v.x < 30) * 9)
        hoop(p, "alu", at(*c, q.uniform(-30, 30), 90 + q.uniform(-20, 20)) @ at(0, 0, 0.036), 0.040, 0.0045, 12, 5)
        w = c + Vector((q.uniform(-0.02, 0.02), 0.076 if k % 2 else -0.076, 0))
        cable(p, [w, w + Vector((0.05, 0.07 * (1 if k % 2 else -1), 0.04)), w + Vector((q.uniform(-0.05, 0.10), 0.20 * (1 if k % 2 else -1), 0.10)), w + Vector((0.12, 0.27 * (1 if k % 2 else -1), q.uniform(-0.10, 0.20)))], 0.0045, "cord", 6, 0.05)
    return [p.done(), thick.done()]


# --- the boards ----------------------------------------------------------------------------------------

LONG, BROAD = 2.06, 0.60


def over(hw, h, a, out=0.0, base=0.082):
    """A point on a hoop of the hood, `a` from 0 on the one side over to pi on the other: (y, z)."""
    c, s = math.cos(a), math.sin(a)
    return base + (h + out) * abs(s) ** 0.72, (hw + out) * math.copysign(abs(c) ** 0.72, c)


def hood(p, w, hoops, seed, bunched=False, mat="hull_cloth_new"):
    """Coated cloth on hoops: (where along the board, half how wide, how high). Slack between them, for there is no air in it now."""
    push, rows, sides = Vector((seed * 3.3, seed * 1.9, 0)), [], 18
    for (x0, a0, h0), (x1, a1, h1) in zip(hoops, hoops[1:]):
        n = 4 if bunched else max(2, round((x1 - x0) / 0.085))
        for k in range(n + (x1 == hoops[-1][0])):
            t = k / n
            x, hw, h = x0 + (x1 - x0) * t, a0 + (a1 - a0) * t, h0 + (h1 - h0) * t
            deep = math.sin(math.pi * t) * (0.028 if bunched else -min(0.042, 0.13 * (x1 - x0)))
            row = []
            for j in range(sides + 1):
                a = math.pi * j / sides
                fold = noise.noise(Vector((x * 3.0 + a * 0.9, a * 2.2, 0)) + push) * 0.020 + noise.noise(Vector((x * 9 - a * 2.5, a * 5, 4)) + push) * 0.010
                y, z = over(hw, h, a, deep * (0.75 + 0.5 * math.sin(a)) + fold * math.sin(math.pi * t) * abs(math.sin(a)) ** 0.5)
                row.append(w @ Vector((x + (0.012 * noise.noise(Vector((a * 3, x * 7, 8)) + push) if bunched else 0), y, z)))
            rows.append(row)
    lofted(p, mat, rows)
    for x, hw, h in hoops[1:-1]:
        skin(p, "binding", around([w @ Vector((x, *over(hw, h, math.pi * j / 14, 0.003))) for j in range(15)], 0.0085, 5))


HOOPS = [(-0.74, 0.12, 0.10), (-0.66, 0.215, 0.25), (-0.36, 0.250, 0.345), (-0.02, 0.260, 0.385), (0.32, 0.262, 0.405), (0.64, 0.250, 0.395), (0.85, 0.190, 0.290), (0.92, 0.10, 0.12)]


def at_x(x):
    """How wide and how high a shut hood is there."""
    for (x0, a0, h0), (x1, a1, h1) in zip(HOOPS, HOOPS[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return a0 + (a1 - a0) * t, h0 + (h1 - h0) * t


def board(p, w, seed, shut=True, lashed=False):
    """One board, `w` the middle of its foot, its head along +x: a stiff pan with a tube round it, four grips, a bottle at its foot, and the hood, shut and
    strapped or pushed down to its foot like a pram's."""
    q = random.Random(seed)
    loft(p, "para_mast", w @ up(), [(LONG - 0.10, BROAD - 0.10, 0.15, 0.030), (LONG - 0.03, BROAD - 0.03, 0.17, 0.040), (LONG - 0.02, BROAD - 0.02, 0.17, 0.072), (LONG - 0.06, BROAD - 0.06, 0.16, 0.082)], n=5)
    for s in (-1, 1):
        p.box("para_frame", w @ at(0, 0.015, s * 0.18), (1.66, 0.030, 0.045), 0.006)
    ring = [w @ Vector((a, 0.058, b)) for a, b in rounded(LONG + 0.02, BROAD + 0.02, 0.18, 5)]
    skin(p, "alu", around(ring + ring[:2], 0.0125, 6), ends=False)
    for x in (-0.62, 0.62):
        for s in (-1, 1):
            p.pipe("tag_red", [w @ Vector((x + a, y, s * z)) for a, y, z in ((-0.10, 0.058, 0.305), (-0.085, 0.064, 0.375), (0.085, 0.064, 0.375), (0.10, 0.058, 0.305))], 0.0125, 0.03, 6)
    # What it breathed from, its valve, and the tail that went to the reel.
    c = w @ at(-0.885, 0.145, 0, 0, FACE)
    p.lathe("para_mast", c, [(0, -0.175), (0.035, -0.170), (0.054, -0.140), (0.054, 0.120), (0.040, 0.150), (0.018, 0.158), (0.018, 0.176), (0, 0.176)], 18)
    p.lathe("alu", c, [(0.018, 0.160), (0.026, 0.162), (0.026, 0.196), (0, 0.198)], 10)
    for s in (-0.09, 0.07):
        p.lathe("strap", c, [(0.054, s - 0.014), (0.057, s - 0.012), (0.057, s + 0.012), (0.054, s + 0.014)], 18)
    cable(p, [w @ Vector(v) for v in ((-0.885, 0.145, 0.19), (-0.90, 0.17, 0.25), (-0.80, 0.20, 0.27), (-0.68, 0.17, 0.215))], 0.007, "rubber", 7, 0.04)
    p.lathe("steel", w @ at(-0.985, 0.105, -0.12, 0, 0, 90), [(0, -0.01), (0.020, -0.01), (0.020, 0.03), (0.014, 0.036), (0.014, 0.055), (0, 0.055)], 12)
    side = w.to_3x3() @ Vector((1, 0, 0))
    if shut:
        loft(p, "binding", w @ up(0.09, 0.080), [(1.70, 0.545, 0.16, 0.0), (1.70, 0.545, 0.16, 0.012), (1.66, 0.510, 0.15, 0.018)], n=4)
        hood(p, w, HOOPS, seed)
        # The pane one could see a face by.
        hw, h = at_x(0.48)
        pane = w @ at(0.48, 0.082 + h - 0.014, 0, 90, -90)
        bezel(p, "alu", pane, (0.270, 0.200, 0.085), (0.215, 0.145, 0.062), 0.022, 0.004, n=4)
        loft(p, "para_glaze", pane, [(0.222, 0.152, 0.064, 0.0), (0.222, 0.152, 0.064, 0.010)], n=4)
        for k, x in enumerate((-0.50, 0.17, 0.745)):
            x += q.uniform(-0.03, 0.03)
            hw, h = at_x(x)
            low = [(0.34, 0.075), (0.47, 0.028)] if lashed else [(0.315, 0.070)]
            arc = [Vector((x, *over(hw, h, math.pi * j / 12, 0.010))) for j in range(1, 12)]
            pts = [Vector((x + q.uniform(-0.03, 0.03), y, z)) for z, y in reversed(low)] + arc + [Vector((x + q.uniform(-0.03, 0.03), y, -z)) for z, y in low]
            ribbon(p, [w @ v for v in pts], side, 0.046)
            y, z = over(hw, h, math.pi * 0.20, 0.016)
            buckle(p, w @ at(x, y, z, 0, -38))
            t = Vector((x, y, z))  # the end of it, that stands where it was let go of
            ribbon(p, [w @ (t + Vector(v)) for v in ((0, 0.03, 0.0), (0.02, 0.09, 0.06), (0.05 + q.uniform(-0.06, 0.06), 0.13 + q.uniform(-0.04, 0.05), 0.15), (q.uniform(-0.10, 0.12), 0.24 + q.uniform(-0.05, 0.10), 0.17))], side, 0.040, twist=q.uniform(-70, 70), step=0.06)
        if lashed:
            for x in (-0.50, 0.17, 0.745):
                for s in (-1, 1):
                    hoop(p, "steel", w @ at(x, 0.026, s * 0.475, 0, FACE + 40 * s), 0.024, 0.005, 12, 5)
    else:
        loft(p, "para_quilt", w @ up(0.13, 0.082), [(1.70, 0.47, 0.12, 0.0), (1.72, 0.49, 0.13, 0.020), (1.70, 0.47, 0.12, 0.046), (1.60, 0.38, 0.10, 0.054)], n=4)
        for x in (-0.30, 0.10, 0.50):  # sewn across, so that it lies in rolls
            p.box("binding", w @ at(x, 0.1355, 0), (0.010, 0.004, 0.42), 0.001)
        loft(p, "para_sleeve", w @ up(0.80, 0.130), [(0.26, 0.36, 0.08, 0.0), (0.28, 0.39, 0.10, 0.022), (0.26, 0.36, 0.09, 0.052), (0.17, 0.25, 0.06, 0.060)], n=4)
        hood(p, w, [(-0.80 + 0.058 * k + q.uniform(-0.008, 0.008), 0.245 + 0.014 * (k % 2), 0.33 + 0.045 * math.sin(k * 0.7)) for k in range(7)], seed, True)
        for k, x in enumerate((-0.12, 0.46)):
            for s in (-1, 1):
                lift = q.uniform(0.75, 1.15)
                pts = [(x, 0.070, s * 0.30), (x + 0.01, 0.15 * lift, s * 0.34), (x + q.uniform(-0.05, 0.05), 0.30 * lift, s * (0.30 + q.uniform(-0.05, 0.10))), (x + q.uniform(-0.12, 0.12), 0.46 * lift, s * (0.20 + q.uniform(-0.05, 0.16))), (x + q.uniform(-0.16, 0.16), 0.55 * lift, s * (0.06 + q.uniform(-0.05, 0.14)))]
                ribbon(p, [w @ Vector(v) for v in pts], side, 0.044, twist=q.uniform(-90, 90), step=0.075)
    mark(p, w @ flat(0.985, 0.0, 90, 0.086), "head", 0.045, laid=True)


BERTH = [(11.18, -17.25, "b1", 3), (11.98, -17.16, "b2", 8)]  # two side by side, by the lock


def boards_lashed():
    """Two that were done with, strapped down as if they would be wanted tomorrow. Their heads are to the mast."""
    p = Raw("BoardsLashed")
    for x, z, name, seed in BERTH:
        w = at(x, 0.030, z, -90 + (1.2 if seed == 8 else -0.6))
        board(p, w, seed, lashed=True)
        mark(p, w @ at(-0.10, 0.056, -0.2925, 180), name, 0.026, laid=True)
    for z in (-17.25 - 0.50, -17.25 + 0.17, -17.25 + 0.745):  # bars across under them, that the straps hook to
        p.box("para_frame", at(11.58, 0.016, z), (1.90, 0.026, 0.050), 0.004)
        for x in (10.72, 11.58, 12.44):
            stud(p, at(x, 0.029, z), 0.008)
    return p.done()


LOOSE, LOOSE_TO = at(5.0, 1.02, -19.3, -58, 8, 17), Vector((6.02, 0.055, -18.35))


def board_loose():
    """One that was let go of in a hurry, open. It went as far as its strap would let it, and has been there since."""
    p = Raw("BoardLoose")
    board(p, LOOSE, 5, shut=False)
    a = LOOSE @ Vector((0.62, 0.058, 0.375))
    ribbon(p, [a, a.lerp(LOOSE_TO, 0.35) + Vector((0.03, 0.05, 0)), a.lerp(LOOSE_TO, 0.7) + Vector((-0.02, 0.03, 0.02)), LOOSE_TO], (0.4, 0, 0.9), 0.046, twist=150)
    for k in range(2):
        ribbon(p, [a + Vector((0.0, 0.016, 0)), a + Vector((0.024, 0.0, 0.0)), a + Vector((0, -0.016, 0)), a + Vector((-0.024, 0.0, 0)), a + Vector((0, 0.018, 0))], LOOSE.to_3x3() @ Vector((1, 0, 0)), 0.046, step=0.02)
    cleat_at(p, at(LOOSE_TO.x, 0, LOOSE_TO.z, 40))
    return p.done()


STOOD = at(35.775, 1.20, 11.18, 0, 0, 90)


def board_stood():
    """The last one, at the ward's door, on end and open: it was for the last bed. She did not want it."""
    p = Raw("BoardStood")
    board(p, STOOD, 11, shut=False)
    for y in (0.34, 1.04, 1.92):  # to the rail there, and to two eyes in the wall
        ribbon(p, [(35.94, y, 11.18 - 0.40), (35.80, y, 11.18 - 0.345), (35.70, y, 11.18 - 0.300), (35.655, y, 11.18), (35.70, y, 11.18 + 0.300), (35.80, y, 11.18 + 0.345), (35.94, y, 11.18 + 0.40)] if y > 1.5 or y < 0.5 else [(35.85, y, 11.18 - 0.33), (35.73, y, 11.18 - 0.325), (35.76, y, 11.18 - 0.34), (35.88, y, 11.18 - 0.35)], (0, 1, 0), 0.046, step=0.05)
    for y in (0.34, 1.92):
        for s in (-1, 1):
            shell(p, "steel", at(35.944, y, 11.18 + s * 0.415, -90), (0.05, 0.07, 0.010), 0.012, 0.002)
            hoop(p, "steel", at(35.925, y, 11.18 + s * 0.405, 0, 0), 0.022, 0.005, 12, 5)
    return p.done()


# --- what things were lashed to ---------------------------------------------------------------------------

def track():
    """A length of track to tie down to, along z: a flat bar with a slot down it and a hole every hand's breadth where a foot goes in and slides."""
    p, long = Raw("Track"), 2.5
    skin(p, "steel", [[Vector((x, y, z)) for x, y in ((-0.050, 0.0), (-0.040, 0.021), (-0.011, 0.024), (0.011, 0.024), (0.040, 0.021), (0.050, 0.0))] for z in (-long / 2, long / 2)])
    p.box("shadow", at(0, 0.0245, 0), (0.013, 0.0008, long - 0.06), 0)
    for k in range(24):
        p.lathe("shadow", at(0, 0.0250, -long / 2 + 0.10 + k * 0.10), [(0.0165, 0), (0, 0)], 8)
    for k in range(6):
        p.lathe("steel", at((k % 2 - 0.5) * 0.058, 0.0222, -long / 2 + 0.05 + k * 0.48), [(0.0085, 0), (0.0080, 0.003), (0, 0.002)], 8)
    return p.done()


def cleat_at(p, w):
    shell(p, "para_frame", w @ at(0, 0.014, 0, 0, -90), (0.30, 0.13, 0.028), 0.035, 0.005)
    for s in (-1, 1):
        stud(p, w @ at(s * 0.118, 0.028, 0), 0.009)
        p.lathe("steel", w @ at(s * 0.040, 0.026, 0), [(0.024, 0), (0.017, 0.012), (0.016, 0.040)], 12)
    line = [Vector((-0.125, 0.092, 0)), Vector((-0.095, 0.078, 0)), Vector((-0.045, 0.066, 0)), Vector((0.045, 0.066, 0)), Vector((0.095, 0.078, 0)), Vector((0.125, 0.092, 0))]
    skin(p, "steel", around([w @ v for v in line], 0.0135, 9))


def cleat():
    """What a line is made fast to by turns round its two horns, welded to the deck."""
    p = Raw("Cleat")
    cleat_at(p, at())
    for k in range(3):
        hoop(p, "cord", at(0, 0.040 + k * 0.011, 0, 0, 4), 0.062, 0.0066, 14, 5)
    return p.done()


def strap_up():
    """A strap with a hook on its end, still in its cleat: whatever it held was taken away and it was left standing."""
    p = Raw("StrapUp")
    cleat_at(p, at())
    line = [(0.0, 0.055, 0.02), (0.05, 0.16, 0.05), (0.20, 0.34, 0.03), (0.22, 0.58, -0.10), (0.06, 0.80, -0.16), (-0.04, 1.02, -0.06), (0.10, 1.22, 0.05), (0.30, 1.28, 0.10)]
    ribbon(p, line, (0, 0.3, 1), 0.046, twist=110)
    e = Vector(line[-1])
    p.box("steel", at(*e, -20, 0, 15), (0.05, 0.012, 0.058), 0.003)
    hook = [e + Vector(v) for v in ((0.02, 0, 0), (0.06, 0.01, 0.01), (0.105, 0.0, 0.02), (0.115, -0.035, 0.02), (0.085, -0.052, 0.02), (0.060, -0.040, 0.02))]
    skin(p, "steel", around(curve(hook, 0.012), 0.0058, 7))
    return p.done()


def trolley_lash():
    """What holds the trolley where it is: four straps off its pan to the track on either side."""
    p, q = Raw("TrolleyLash"), random.Random(12)
    for s, x in ((-1, 25.60), (1, 28.40)):
        for z, to in ((-7.35, -7.05), (-8.62, -8.95)):
            a, b = Vector((27.0 + s * 0.79, 0.37, z)), Vector((x, 0.045, to))
            ribbon(p, [a + Vector((-s * 0.10, 0.026, 0)), a + Vector((s * 0.015, 0.018, 0)), a.lerp(b, 0.5) + Vector((0, 0.004, 0)), b], (0, 0, 1), 0.044, "webbing")
            c = a.lerp(b, 0.55)
            buckle(p, at(*c, 90 * s, -math.degrees(math.atan2(abs(b.x - a.x), abs(a.y - b.y)))) @ at(0, 0, 0.002))
            ribbon(p, [c, c + Vector((s * 0.06, 0.08, 0.02)), c + Vector((s * 0.05, 0.20, q.uniform(-0.06, 0.08))), c + Vector((s * 0.16, 0.29, q.uniform(-0.10, 0.12)))], (0, 0, 1), 0.040, twist=q.uniform(-80, 80), step=0.04)
            p.lathe("steel", at(b.x, 0.025, b.z), [(0.026, 0), (0.026, 0.008), (0.012, 0.014), (0.012, 0.034), (0, 0.036)], 12)
    return p.done()


def lid(p, w, side, under):
    """The cover of a hatch, `w` the middle of its underside, its top along +y."""
    loft(p, "para_frame", w @ up(), [(side, side, 0.15, 0.0), (side, side, 0.15, 0.040), (side - 0.03, side - 0.03, 0.14, 0.052)], n=5)
    loft(p, "para_dark2", w @ up(0, 0.050), [(side - 0.20, side - 0.20, 0.10, 0.0), (side - 0.22, side - 0.22, 0.09, 0.010)], n=4)
    for a in range(4):
        d = w @ at(yaw=a * 90 + 45) @ at(side * 0.50, 0, 0)
        if not under:
            loft(p, "steel", d @ up(0, 0.044), [(0.12, 0.034, 0.008, 0.0), (0.12, 0.034, 0.008, 0.014)], n=2)
            stud(p, d @ at(-0.02, 0.058, 0), 0.010)
    if under:  # its ribs, the rubber it shuts on, and the grip on the inside
        for s in (-1, 1):
            p.box("para_frame", w @ at(s * 0.18, -0.022, 0), (0.012, 0.044, side - 0.26), 0.002)
            p.box("para_frame", w @ at(0, -0.018, s * 0.18), (side - 0.26, 0.036, 0.012), 0.002)
        ring = [w @ Vector((a, -0.004, b)) for a, b in rounded(side - 0.13, side - 0.13, 0.11, 5)]
        skin(p, "rubber", around(ring + ring[:2], 0.011, 6), ends=False)
        grab_rail(p, w @ at(0, 0, 0.02, 0, 90) @ at(0.0, 0.0, 0.0), 0.34, "tag_red", 0.075)
    else:
        grab_rail(p, w @ at(0.18, 0.058, 0, 90, -90), 0.30, "tag_red", 0.06)


def hatch_shut():
    """A cover over a way down, dogged, with a strap across it that says the same."""
    p = Raw("HatchShut")
    loft(p, "para_frame", up(), [(1.20, 1.20, 0.17, 0.0), (1.20, 1.20, 0.17, 0.016), (1.16, 1.16, 0.16, 0.022)], n=5)
    lid(p, at(0, 0.022, 0), 1.02, False)
    for s in (-0.26, 0.26):
        p.tube("steel", (-0.545, 0.050, s - 0.08), (-0.545, 0.050, s + 0.08), 0.016, 10)
        p.box("para_frame", at(-0.51, 0.050, s), (0.07, 0.020, 0.08), 0.004)
    ribbon(p, [(0.02, 0.012, -0.66), (0.02, 0.050, -0.56), (0.02, 0.088, -0.40), (0.02, 0.089, 0.0), (0.02, 0.088, 0.40), (0.02, 0.050, 0.56), (0.02, 0.012, 0.66)], (1, 0, 0), 0.046, step=0.10)
    buckle(p, at(0.02, 0.092, 0.30, 0, -90))
    return p.done()


def hatch_open():
    """The one that was used: a coaming, its lid thrown back on its hinge and held by a stay, and two rails that come up out of it to go down by."""
    p, side = Raw("HatchOpen"), 1.02
    outer, inner = rounded(side + 0.02, side + 0.02, 0.17, 6), rounded(side - 0.14, side - 0.14, 0.12, 6)
    skin(p, "para_frame", [[Vector((a, y, b)) for a, b in ring] for ring, y in ((outer, 0.0), (outer, 0.19), (rounded(side, side, 0.16, 6), 0.205), (rounded(side - 0.12, side - 0.12, 0.13, 6), 0.205), (inner, 0.19), (inner, 0.02))], ends=False)
    loft(p, "shadow", up(0, 0.016), [(side - 0.10, side - 0.10, 0.12, 0.0), (side - 0.10, side - 0.10, 0.12, 0.004)], n=3)
    p.box("alu", at(0.30, 0.10, 0), (0.030, 0.024, 0.42), 0.004)  # the first rung
    for s in (-1, 1):
        p.pipe("para_rail", [(0.36, 0.03, s * 0.23), (0.36, 0.80, s * 0.23), (0.56, 0.98, s * 0.23), (0.70, 0.86, s * 0.23), (0.70, 0.012, s * 0.23)], 0.016, 0.12, 10)
        shell(p, "steel", at(0.70, 0.012, s * 0.23, 0, -90), (0.10, 0.10, 0.012), 0.02, 0.003)
        p.tube("steel", (-0.565, 0.20, s * 0.26 - 0.07), (-0.565, 0.20, s * 0.26 + 0.07), 0.016, 10)
        p.box("para_frame", at(-0.535, 0.17, s * 0.26), (0.05, 0.07, 0.10), 0.006)
    turn = at(-0.565, 0.21, 0, 0, 0, 112) @ at(0.55, 0.0, 0)
    lid(p, turn, side, True)
    a, b = Vector((-0.30, 0.20, 0.49)), turn @ Vector((-0.10, 0.01, 0.46))
    p.tube("steel", a, b, 0.008, 8)
    for c in (a, b):
        p.lathe("steel", at(*c, 0, FACE), [(0, -0.012), (0.020, -0.012), (0.020, 0.012), (0, 0.012)], 12)
    for k in range(4):
        stud(p, at(yaw=k * 90) @ at(0.0, 0.0, 0.535), 0.010)
    return p.done()


# --- light and air ------------------------------------------------------------------------------------------

def lamp_post():
    """Two lamps on a pole, clamped to the deck, dead. Its cable goes down in turns that nobody drew tight. They look along +z."""
    p = Raw("LampPost")
    shell(p, "steel", at(0, 0.018, 0, 45, -90), (0.30, 0.30, 0.020), 0.06, 0.005)
    for k in range(3):
        stud(p, at(yaw=k * 120 + 90) @ at(0.110, 0.028, 0), 0.011)
    for k in range(3):
        n = at(yaw=k * 120 + 30)
        p.tube("para_frame", n @ Vector((0.115, 0.03, 0)), n @ Vector((0.024, 0.52, 0)), 0.010, 8)
    p.tube("alu", (0, 0.02, 0), (0, 1.32, 0), 0.026, 10)
    p.lathe("para_frame", at(0, 1.30, 0), [(0.026, -0.05), (0.034, -0.046), (0.034, 0.020), (0.021, 0.028)], 14)
    p.tube("alu", (0, 1.30, 0), (0, 2.24, 0), 0.020, 12)
    p.box("para_frame", at(0, 2.24, 0), (0.66, 0.036, 0.036), 0.006)
    for s, tilt, turn in ((-1, 24, -10), (1, 34, 16)):
        w = at(s * 0.23, 2.24, 0.0, turn, tilt)
        p.pipe("steel", [w @ Vector(v) for v in ((-0.165, 0.0, 0.03), (-0.165, 0.10, 0.03), (0.0, 0.10, 0.0)) ], 0.007, 0.03, 7)
        loft(p, "para_frame", w @ at(0, 0.125, 0), [(0.26, 0.14, 0.02, -0.075), (0.30, 0.185, 0.03, -0.045), (0.30, 0.185, 0.03, 0.045)], n=3)
        bezel(p, "para_dark2", w @ at(0, 0.125, 0.043), (0.312, 0.197, 0.030), (0.262, 0.147, 0.020), 0.022, 0.004, n=3)
        shell(p, "strip_dead", w @ at(0, 0.125, 0.050), (0.262, 0.147, 0.006), 0.016, 0)
        for k in range(2):  # fins behind, to lose its heat by
            p.box("para_frame", w @ at((k - 0.5) * 0.11, 0.125, -0.090), (0.006, 0.12, 0.036), 0.001)
        for k in (-1, 1):  # what has kept gloves off the glass
            p.tube("steel", w @ Vector((k * 0.055, 0.035, 0.070)), w @ Vector((k * 0.055, 0.215, 0.070)), 0.0035, 5)
        cable(p, [w @ Vector(v) for v in ((0.05, 0.10, -0.09), (0.02, 0.02, -0.12), (-s * 0.12, -0.02, -0.05))] + [Vector((0.03, 2.02, -0.02)), Vector((0.028, 1.80, -0.01))], 0.006, "cable", 5, 0.09)
    line = [Vector((0.028, 1.80, -0.01)), Vector((0.030, 1.42, 0.0))]
    for k in range(17):  # four turns of what was over, standing off the pole
        a = k * math.tau / 4
        r = 0.15 + 0.03 * math.sin(k * 2.1)
        line.append(Vector((0.05 + r * math.sin(a) * 0.9, 1.10 + 0.012 * k * (1 if k % 3 else -0.5) + r * math.cos(a), 0.03 + 0.010 * k)))
    line += [Vector((0.034, 0.80, 0.02)), Vector((0.05, 0.40, 0.05)), Vector((0.11, 0.06, 0.12)), Vector((0.24, 0.024, 0.22)), Vector((0.42, 0.022, 0.24))]
    cable(p, line, 0.0075, "cable", 5, 0.09)
    hoop(p, "strap", at(0.045, 1.24, 0.06, 0, 0, 90), 0.05, 0.010, 14, 5)
    p.lathe("steel", at(0.44, 0, 0.24), [(0.036, 0), (0.034, 0.016), (0.022, 0.020), (0.022, 0.040), (0, 0.042)], 14)
    return p.done()


LEAD = [(6.81, -9.11), (6.35, -10.1), (5.35, -11.2), (4.85, -12.6), (5.25, -14.1), (5.75, -15.6), (5.35, -17.2), (4.45, -18.6), (4.15, -20.2), (4.55, -21.5), (4.82, -22.18)]
TAPED = [1.3, 3.0, 4.6, 5.3, 7.7, 9.6, 11.7, 13.2]  # how far along it


def lead():
    """The lead from one lamp to the next, put down in a hurry: taped where somebody thought of it, and standing off the plate in bows where not."""
    p, q = Raw("Lead"), random.Random(21)
    line, far = curve([Vector((x, 0, z)) for x, z in LEAD], 0.11), [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + (b - a).length)
    stops, bows = [0.0, *TAPED, far[-1]], [q.uniform(0.02, 0.15) for _ in range(len(TAPED) + 1)]
    rows = []
    for c, d in zip(line, far):
        k = max(i for i in range(len(bows)) if stops[i] <= d + 1e-6)
        t = (d - stops[k]) / (stops[k + 1] - stops[k])
        rows.append(c + Vector((0, 0.011 + bows[k] * math.sin(math.pi * min(1, t)) ** 2, 0)))
    skin(p, "cable_pale", around(rows, 0.0085, 6))
    for d in TAPED:
        k = min(range(1, len(far) - 1), key=lambda i: abs(far[i] - d))
        way = (line[k + 1] - line[k - 1]).normalized()
        out = way.cross(Vector((0, 1, 0)))
        w, lean = Matrix.Translation(line[k]) @ Matrix((out, (0, 1, 0), -way)).transposed().to_4x4(), q.uniform(-0.03, 0.03)
        for s in ((0,) if q.random() < 0.6 else (-0.04, 0.035)):
            ribbon(p, [w @ Vector((x + s, y, s + lean * x * 9)) for x, y in ((-0.15, 0.002), (-0.03, 0.003), (-0.010, 0.0185), (0.010, 0.0185), (0.03, 0.003), (0.15, 0.002))], way, 0.050, "para_sleeve", 0.0012)
    return p.done()


REEL = at(20.2, 0, -4.6, 90)
CLIPS = [-5.9, -7.1, -8.3, -9.5]  # where the hose is held to the foot of the rail


def reel():
    """The half-way post: forty metres of hose for air and heat on a drum between two cheeks. Wound up properly, all but its last turn. Its axle lies along x."""
    p = Raw("Reel")
    for s in (-1, 1):
        x = s * 0.33
        cheek = [(-0.34, 0.03), (0.34, 0.03), (0.13, 0.62), (0.06, 0.70), (-0.06, 0.70), (-0.13, 0.62)]
        pierced(p, "para_frame", at(x, 0, 0, 90), cheek, [[(a, 0.24 + b) for a, b in rounded(0.24, 0.20, 0.06, 4)]], 0.016, 0.004)
        p.box("para_frame", at(x, 0.018, 0), (0.10, 0.030, 0.74), 0.005)
        for z in (-0.31, 0.31):
            stud(p, at(x + s * 0.026, 0.033, z), 0.012)
        p.lathe("steel", at(x, 0.60, 0, 0, 0, 90), [(0, -0.028), (0.052, -0.028), (0.052, 0.028), (0, 0.028)], 18)
        p.lathe("para_pale", at(s * 0.262, 0.60, 0, 0, 0, 90), [(0.05, -0.008), (0.425, -0.008), (0.435, 0.0), (0.425, 0.008), (0.05, 0.008)], 34)
        for k in range(6):
            n = at(s * 0.273, 0.60, 0) @ at(0, 0, 0, 0, k * 60 + 10)
            p.box("para_frame", n @ at(0, 0.24, 0), (0.012, 0.30, 0.034), 0.003)
    p.lathe("para_frame", at(0, 0.60, 0, 0, 0, 90), [(0.19, -0.26), (0.19, 0.26)], 24)
    for k in range(11):
        hoop(p, "rubber", at((k - 5) * 0.0465, 0.60, 0, 0, 0, 90 + 1.5), 0.36, 0.0225, 28, 6)
    # The last turns: laid over the others, and off along the deck.
    p.tube("steel", (0.36, 0.60, 0), (0.44, 0.60, 0), 0.014, 10)
    p.box("steel", at(0.442, 0.50, 0.0), (0.016, 0.26, 0.036), 0.004)
    p.lathe("para_grip", at(0.45, 0.395, 0, 0, 0, -90), [(0, 0), (0.019, 0.004), (0.022, 0.05), (0.019, 0.105), (0.010, 0.112), (0, 0.112)], 14)
    p.box("para_frame", at(0, 0.03, -0.30), (0.66, 0.036, 0.05), 0.005)
    p.box("para_frame", at(0, 0.03, 0.30), (0.66, 0.036, 0.05), 0.005)
    tag(p, at(0.340, 0.115, 0.0, 90), "reel", 0.085)
    return p.done()


def hose():
    """Its last length, drawn where it lies: off the top of the reel in a bow, down, and clipped along the foot of the rail to where the boards stopped."""
    p = Raw("Hose")
    q = lambda *v: REEL @ Vector(v)  # noqa: E731
    top = [q(0.10, 0.60, -0.405), q(0.10, 0.80, -0.36), q(0.11, 0.985, -0.17), q(0.13, 1.07, 0.10), q(0.16, 1.02, 0.42), q(0.16, 0.74, 0.74)]
    line = [*top, Vector((21.33, 0.40, -4.86)), Vector((21.70, 0.10, -5.15)), Vector((21.80, 0.045, -5.55)), *(Vector((21.81, 0.045, z)) for z in CLIPS), Vector((21.80, 0.07, -10.0)), Vector((21.90, 0.36, -10.30)), Vector((21.95, 0.72, -10.38)), Vector((21.90, 0.93, -10.24)), Vector((21.80, 1.08, -10.08))]
    flex(p, line, 0.0225, "rubber", False, "steel", 6)
    e, w = Vector((21.80, 1.08, -10.08)), Vector((-0.55, 0.62, 0.56)).normalized()
    p.lathe("steel", aim(e, e + w * 0.01), [(0.024, 0.0), (0.033, 0.004), (0.033, 0.060), (0.028, 0.066), (0.028, 0.095), (0.034, 0.098), (0.034, 0.112), (0.018, 0.114), (0.018, 0.06)], 16)
    p.lathe("tag_red", aim(e, e + w * 0.01), [(0.0335, 0.020), (0.037, 0.024), (0.037, 0.046), (0.0335, 0.050)], 16)
    for z in CLIPS:
        skin(p, "steel", [[Vector((21.81 + x, y, z + d)) for x, y in ((-0.062, 0.006), (-0.032, 0.010), (-0.027, 0.055), (0.0, 0.073), (0.027, 0.055), (0.032, 0.010), (0.062, 0.006), (0.062, 0.009), (0.034, 0.013), (0.029, 0.057), (0.0, 0.0755), (-0.029, 0.057), (-0.034, 0.013), (-0.062, 0.009))] for d in (-0.014, 0.014)])
        for s in (-1, 1):
            p.lathe("steel", at(21.81 + s * 0.047, 0.008, z), [(0.008, 0), (0.008, 0.007), (0, 0.007)], 6)
    for k in range(4):  # tied to the rail with whatever was in a pocket
        hoop(p, "cord", at(21.985, 0.80 + k * 0.012, -10.44, 90, 8), 0.062, 0.0055, 14, 5)
    return p.done()


# --- on the ward's wall ----------------------------------------------------------------------------------

def duct_wall(name, boxed):
    """Two metres of the duct that the ward's cables go along under the edge of its roof, with a pipe below it. Along x, out along +z, 0 the wall."""
    p, w = Raw(name), 1.98
    loft(p, "para_frame", at(-w / 2 + 0.004, 0, 0.112, 90), [(0.090, 0.120, 0.012, 0.0), (0.090, 0.120, 0.012, w - 0.008)], n=3)
    p.box("shadow", at(-w / 2, 0, 0.110), (0.010, 0.112, 0.082), 0)
    for x in (-0.80, -0.28, 0.28, 0.80):
        p.lathe("steel", at(x, 0.036, 0.157, 0, FACE), [(0.0075, 0), (0.0070, 0.003), (0.003, 0.0035), (0, 0.0015)], 8)
        p.lathe("steel", at(x, -0.036, 0.157, 0, FACE), [(0.0075, 0), (0.0070, 0.003), (0.003, 0.0035), (0, 0.0015)], 8)
    p.tube("alu", (-w / 2, -0.095, 0.105), (w / 2, -0.095, 0.105), 0.020, 12)
    p.tube("cable", (-w / 2, -0.130, 0.098), (w / 2, -0.130, 0.098), 0.010, 8)
    for x in (-0.55, 0.45):
        pierced(p, "para_frame", at(x, 0, 0.04, -90), [(0, 0.075), (0.045, 0.075), (0.085, -0.150), (0.085, -0.165), (0, -0.165)], [], 0.014, 0.003)
        p.box("steel", at(x, -0.108, 0.120), (0.026, 0.085, 0.012), 0.003)
    if boxed:
        fit.box(p, at(0.12, -0.36, 0.049), 0.20, 0.26, 0.10, "para_ward", 0, 9)
        cable(p, [(0.12, -0.235, 0.10), (0.12, -0.19, 0.115), (0.12, -0.15, 0.125), (0.12, -0.06, 0.125)], 0.011, "cable", 8, 0.05)
        cable(p, [(0.08, -0.485, 0.10), (0.08, -0.62, 0.075), (0.05, -0.90, 0.064), (0.06, -1.30, 0.064)], 0.008, "cable", 7, 0.10)
        p.box("steel", at(0.053, -0.86, 0.066), (0.05, 0.018, 0.022), 0.003)
        shell(p, "para_dark2", at(0.06, -1.36, 0.062), (0.11, 0.13, 0.030), 0.015, 0.004)
        p.lathe("rubber", at(0.06, -1.36, 0.078, 0, FACE), [(0.034, 0), (0.034, 0.010), (0.028, 0.014), (0, 0.014)], 14)
    return p.done()


VENTS = [(2.10, -9.35), (2.02, -0.35), (2.10, 7.40)]  # how high and how far along the ward: mill/mill_parasol_left.gd has them too


def vent():
    """Where the ward let go of what it could not use: a stub through the wall with a cap on it like a mushroom, that shuts itself. Out along +z."""
    p = Raw("Vent")
    z = at(0, 0, 0.049, 0, FACE)
    p.lathe("para_frame", z, [(0.215, 0), (0.215, 0.010), (0.205, 0.016), (0.140, 0.018), (0.128, 0.040), (0.128, 0.115), (0.105, 0.115), (0.100, 0.02), (0, 0.02)], 32)
    for k in range(8):
        stud(p, z @ at(yaw=k * 45 + 22) @ at(0.180, 0.014, 0), 0.0095)
    p.lathe("para_frame", z, [(0.0, 0.215), (0.06, 0.212), (0.130, 0.192), (0.172, 0.158), (0.182, 0.138), (0.176, 0.128), (0.160, 0.140), (0.10, 0.165), (0.0, 0.172)], 32)
    p.tube("steel", (0, 0, 0.06), (0, 0, 0.225), 0.016, 8)
    p.lathe("steel", z, [(0.022, 0.205), (0.022, 0.222), (0.012, 0.230), (0, 0.230)], 12)
    return p.done()


def ladder():
    """Up the ward's wall to its roof, where the long light is: two rails that come over the edge, and rungs a boot finds without looking."""
    p, w, out = Raw("Ladder"), 0.42, 0.200
    for s in (-1, 1):
        x = s * w / 2
        p.pipe("para_frame", [(x, 0.36, out), (x, 4.18, out), (x, 4.34, 0.02), (x, 4.20, -0.24), (x, 3.52, -0.26)], 0.018, 0.13, 12)
        p.lathe("para_frame", at(x, 0.36, out), [(0.018, 0), (0.014, -0.010), (0, -0.012)], 12)
        shell(p, "steel", at(x, 3.530, -0.26, 0, -90), (0.10, 0.10, 0.012), 0.02, 0.003)
        for y in (0.62, 1.78, 2.72):
            p.box("para_frame", at(x, y, (0.049 + out) / 2), (0.030, 0.040, out - 0.049), 0.004)
            shell(p, "steel", at(x, y, 0.054), (0.060, 0.12, 0.010), 0.012, 0.002)
            for t in (-1, 1):
                stud(p, at(x, y + t * 0.042, 0.058, 0, FACE), 0.0065)
        p.lathe("strap", at(x, 1.42, out), [(0.0181, -0.13), (0.0215, -0.126), (0.0215, 0.126), (0.0181, 0.13)], 12)
    for k in range(12):
        y = 0.52 + k * 0.30
        p.box("alu", at(0, y, out), (w - 0.02, 0.020, 0.032), 0.004)
    return p.done()


def winder():
    """What drew the blind over the long light in the ward's roof: a red crank in a box, and two lines that go up from it and over the edge."""
    p = Raw("Winder")
    loft(p, "para_frame", at(0, 0, 0.049), [(0.26, 0.34, 0.03, 0.0), (0.26, 0.34, 0.03, 0.085), (0.24, 0.32, 0.025, 0.098)], n=4)
    for a in (-1, 1):
        for b in (-1, 1):
            p.lathe("steel", at(a * 0.103, b * 0.143, 0.146, 0, FACE), [(0.0085, 0), (0.0080, 0.004), (0.004, 0.0045), (0, 0.002)], 8)
    p.lathe("steel", at(0.02, -0.03, 0.146, 0, FACE), [(0.030, 0), (0.030, 0.012), (0.016, 0.018), (0.016, 0.042), (0, 0.044)], 16)
    p.box("steel", at(0.02, -0.03, 0.180, 0, 0, 38) @ at(0.055, 0, 0), (0.150, 0.026, 0.010), 0.003)
    p.lathe("para_grip", at(0.02, -0.03, 0.184, 0, 0, 38) @ at(0.118, 0, 0, 0, FACE), [(0, 0), (0.014, 0.002), (0.017, 0.035), (0.014, 0.072), (0, 0.076)], 12)
    tag(p, at(-0.018, 0.105, 0.147), "blind", 0.060)
    for x in (-0.055, 0.055):
        p.lathe("para_frame", at(x, 0.170, 0.095), [(0.016, 0), (0.016, 0.012), (0.009, 0.020)], 10)
        cable(p, [(x, 0.18, 0.095), (x * 0.96, 0.75, 0.098), (x * 0.92, 1.40, 0.098), (x * 0.90, 1.925, 0.100)], 0.0045, "cord", 6, 0.20)
        p.lathe("steel", at(x * 0.90, 1.93, 0.082, 0, 0, 90), [(0, -0.011), (0.034, -0.011), (0.027, 0.0), (0.034, 0.011), (0, 0.011)], 18)
    p.box("para_frame", at(0, 1.975, 0.080), (0.16, 0.018, 0.060), 0.004)
    for x in (-0.075, 0.075):
        p.box("para_frame", at(x, 1.945, 0.080), (0.008, 0.075, 0.050), 0.002)
    return p.done()


def hooks():
    """By the lock, on the side of the linen room: a rail with the straps that came off the boards, hung up in a row though there is no up. Along x, out +z."""
    p, q = Raw("StrapHooks"), random.Random(9)
    loft(p, "para_frame", at(-0.72, 0, 0.034, 90), [(0.022, 0.075, 0.006, 0.0), (0.022, 0.075, 0.006, 1.44)], n=2)
    for x in (-0.66, -0.02, 0.66):
        stud(p, at(x, 0, 0.045, 0, FACE), 0.009)
    for k in range(6):
        x = -0.55 + k * 0.22
        p.pipe("tag_red" if k == 5 else "steel", [(x, -0.018, 0.045), (x, -0.026, 0.115), (x, 0.030, 0.125)], 0.0065, 0.02, 7)
        if k in (1, 4):
            continue
        for n in range(3 if k != 3 else 2):  # each a strap doubled up, and standing out from the wall as far as it likes
            long, lean, z = q.uniform(0.42, 0.62), q.uniform(-0.30, 0.30), 0.075 + n * 0.016
            a = Vector((x, -0.020, z))
            sway = Vector((lean * long, -long * 0.94, 0.10 + q.uniform(0.0, 0.14)))
            b = a + sway
            o = Vector((0.045 + 0.01 * n, 0, 0))
            ribbon(p, [a + Vector((0, 0.012, 0)), a + o * 0.6 + sway * 0.12, a + o * 1.1 + sway * 0.55, b + o * 0.6, b + Vector((0, -0.030, 0.01)), b - o * 0.6, a - o * 1.1 + sway * 0.50, a - o * 0.6 + sway * 0.12, a + Vector((0, 0.012, 0.002))], (0, 0, 1), 0.034, ("webbing", "strap", "webbing")[n], step=0.09)
    return p.done()


# --- chalk ------------------------------------------------------------------------------------------------

def under():
    """All that chalk can have been put on, as it lies: both decks, the ward's wall and the linen room's side, as one thing to feel for."""
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((SHEETS / "parasol_deck.json").read_text()).items()})
    dark = {"DeckDarkA": (1, None), "DeckDarkB": (2, deck.seamed), "DeckDarkC": (3, deck.manhole), "DeckDarkD": (4, deck.patched), "DeckDarkE": (5, deck.lashed), "DeckDarkF": (6, None)}
    pale = {"DeckPaleA": (1, None), "DeckPaleB": (2, None), "DeckPaleC": (3, None), "DeckPaleD": (4, None), "DeckPaleE": (5, None), "DeckPaleLine": (6, None), "DeckPaleLineB": (7, None)}
    bays = {"WardPlain": (2, deck.bay_plain, None, None), "WardPipes": (1, deck.bay_pipes, None, None), "WardGone": (3, None, (1, 1), None), "WardNew": (4, None, None, (0, 0))}
    verts, faces = [], []

    def lay(ob, w):
        base, names = len(verts), [m.name for m in ob.data.materials]
        verts.extend(w @ Vector((v.co.x, v.co.z, -v.co.y)) for v in ob.data.vertices)
        faces.extend([base + i for i in f.vertices] for f in ob.data.polygons if names[f.material_index] != "mark")

    # As mill/mill_parasol_deck.gd lays them.
    made = {n: deck.dark_plate(n, *a) for n, a in dark.items()}
    for i in range(10):
        for j in range(8):
            n = deck.DECKS[[0, 1, 5, 3, 0, 4, 5, 0, 2, 1, 5][(i * 5 + j * 3 + (i * j) % 4) % 11]]
            lay(made[n], at(-9.0 + (i + 0.5) * deck.DARK[0], 0, -26.0 + (j + 0.5) * deck.DARK[1]))
    made |= {n: deck.pale_plate(n, *a) for n, a in pale.items()}
    for i in range(4):
        for j in range(12):
            n = deck.PALES[[0, 2, 1, 0, 4, 3, 0][(i * 3 + j * 5 + (i * j) % 3) % 7]] if i != 2 else "DeckPaleLine" if j % 3 else "DeckPaleLineB"
            lay(made[n], at(22.0 + (i + 0.5) * deck.PALE[0], 0, -22.0 + (j + 0.5) * deck.PALE[1], 180 if (i + j) % 2 and i != 2 else 0))
    made |= {n: deck.ward_bay(n, *a) for n, a in bays.items()}
    for k, n in enumerate(("WardPlain", "WardPipes", "WardPlain", "WardNew", "WardPlain", "WardPlain", "WardPlain", "WardPlain", "WardGone", "WardPipes")):
        lay(made[n], at(WARD, 0, -20.4 + (k + 0.5) * deck.BAY, -90))
    side = Raw("Side")
    for y0, y1, z in ((-0.02, 1.36, 0.036), (1.32, 2.72, 0.042)):
        deck.pressed_sheet(side, at(12.7, 0, -20.15, -90) @ at(0, 0, z), 12.3, y0, y1, "para_pale", 24)
    made["Side"] = side.done()
    lay(made["Side"], Matrix())
    for ob in made.values():
        bpy.data.objects.remove(ob)
    return BVHTree.FromPolygons(verts, faces)


def chalk(p, tree, where, name, high, fine=0.20):
    """Something chalked, laid over whatever is there, `where` it would lie if that were flat, facing +z."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, n = high * shape, (where.to_3x3() @ Vector((0, 0, 1))).normalized()
    nu, nv, slot, laid = max(1, round(wide / fine)), max(1, round(high / fine)), p._slot("mark"), p.bm.faces.layers.int.get("laid")
    vs = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            c = where @ Vector(((i / nu - 0.5) * wide, (j / nv - 0.5) * high, 0))
            hit = max((h[0].dot(n) for h in (tree.ray_cast(c + o + n * 0.10, -n, 0.22) for o in (Vector(), where.to_3x3() @ Vector((0.02, 0, 0)), where.to_3x3() @ Vector((-0.02, 0, 0)))) if h[0] is not None), default=None)
            if hit is None:
                print(f"{p.name}: {name} has nothing under it at {tuple(round(v, 2) for v in c)}", flush=True)
                hit = c.dot(n)
            row.append(p.bm.verts.new(c + n * (hit - c.dot(n) + 0.0035)))
        vs.append(row)
    for j in range(nv):
        for i in range(nu):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([vs[b][a] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [(a * 0.004, b * 0.004) for a, b in q])  # it is never looked up on the page, and takes no room there
            f[laid] = 1
            p.inward.append((f, f.calc_center_median() + n))
            for l, (a, b) in zip(f.loops, q):
                l[p.marked].uv = (u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv)


def down(x, z, yaw):
    """A place on the deck to write at: the words run the way that +x is turned to."""
    return at(x, 0, z, yaw, -90)


def chalked(tree):
    """All that was written, drawn where it is."""
    p = Raw("Chalk")
    k = 0
    for deg in [-41.0 + 3.6 * n for n in range(21)]:  # where the dark begins
        k += 1
        a = math.radians(deg)
        if abs(deg) < 2.4 or k in (6, 15):  # over the duct it was not worth the trouble; and twice somebody has walked through it
            continue
        chalk(p, tree, down(DARK_FROM * math.cos(a), DARK_FROM * math.sin(a), math.degrees(math.atan2(-math.cos(a), -math.sin(a)))), f"edge{k % 2 + 1}", 0.060)
    for name, x, z, yaw, high in (("dark", 17.75, -9.95, 90, 0.17), ("dark", 18.95, 1.45, 90, 0.16), ("each", 20.6, -12.0, 90, 0.26), ("boats", 9.35, -13.95, 138, 0.50), ("lock", 26.3, -11.75, 180, 0.62), ("ward", 34.0, -8.75, -84, 0.60), ("lock", 33.35, 11.3, 90, 0.42), ("along", 31.0, 3.6, -8, 0.36)):
        chalk(p, tree, down(x, z, yaw), name, high)
    chalk(p, tree, at(FOLDS, 1.42, -15.35, -90), "over", 1.0, 0.03)
    chalk(p, tree, at(35.95, 0.74, 9.85, -90), "last", 0.22, 0.10)
    for y, z in VENTS:
        chalk(p, tree, at(35.95, y - 0.30, z, -90), "air", 0.060, 0.05)
    for name, z in (("stop", -11.5), ("stop2", 3.45)):
        mark(p, at(34.5645, 2.755, z, -90, 0, 1.2 if name == "stop" else -0.8), name, 0.215, laid=True)
    mark(p, flat(8.8 - 0.035, -11.2 + 0.24, 172, 0.0875), "shut", 0.19, laid=True)
    # Places for boards to wait their turn at, as long and as wide as a board, over the track they were lashed to.
    for x, z, m, high in [(2.3, z, "edge1", 0.045) for z in (-15.35, -14.15, -12.95, -11.75)] + [(33.65, z, "edge4", 0.045) for z in (-16.6, -15.4)]:
        long = high * fit.MARKS[m][4]
        for s in (-1, 1):
            for e in (-1, 1):
                chalk(p, tree, down(x + e * (1.10 - long / 2 + 0.03 * s), z + s * 0.36, 1.5 * s * e), m, high, 0.31)
            chalk(p, tree, down(x + s * 1.12, z, 90 + 2 * s), m, high * 0.80, 0.25)
    for name, y, z, high in (("grease1", 1.20, -7.45, 0.36), ("grease2", 1.62, -8.75, 0.30), ("scrape1", 0.62, -5.2, 0.40), ("scrape2", 0.55, 0.9, 0.42)):
        chalk(p, tree, at(35.95, y, z, -90), name, high, 0.10)
    p.box("shadow", at(12.0, -0.12, -12.0), (0.006, 0.006, 0.006), 0)  # bake.py cannot bake paint and nothing else
    return p.done()


# --- all of it ------------------------------------------------------------------------------------------------

PAGES = {
    "left": (2048, ["LinePost", "HandLine", "HandLineShade", "BoardsLashed", "BoardLoose", "BoardStood", "Track", "Cleat", "StrapUp", "TrolleyLash", "HatchShut", "HatchOpen", "LampPost", "Lead", "Reel", "Hose", "DuctWall", "DuctWallB", "Vent", "Ladder", "Winder", "StrapHooks", "Chalk"]),
}


def draw():
    start()
    tree = under()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((SHEETS / "parasol_left.json").read_text()).items()})
    obs = [line_post(), *hand_line(), boards_lashed(), board_loose(), board_stood(), track(), cleat(), strap_up(), trolley_lash(), hatch_shut(), hatch_open(), lamp_post(), lead(), reel(), hose(),
           duct_wall("DuctWall", False), duct_wall("DuctWallB", True), vent(), ladder(), winder(), hooks(), chalked(tree)]
    for k, ob in enumerate(obs):  # each by itself, or one would shade another that it does not stand beside
        ob.location = (100.0 + (k % 5) * 90.0, 100.0 + (k // 5) * 90.0, 0)
    bpy.context.view_layer.update()
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def main(out):
    obs = draw()
    fit.settle_marks(obs)
    for ob in obs:
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.2, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    # Its light is worked out as it goes round: kit/shaft.gdshaderinc.
    s["lane"], s["dark"], s["lit"], s["shaft"] = [0.0, 100.0], 1, "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
