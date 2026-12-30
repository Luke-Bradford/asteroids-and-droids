"""The weigh house of the Turnstile, its two hoops and its stones.

blender --background --factory-startup --python tools/blender/weigh_house.py -- <work.blend> [quick]
Its own axes: x to the right as one comes in, y up, z from the door to the window; the middle of the floor is 0. What hands and boots find of it is
in mill/mill_gate_room.gd, and nothing here stands more than a hand's breadth out of that, or a hoop clamped to a wall would hang in the air.

What it is. A balance as big as a room: two pans let into the floor, one each side of the bars, on one beam under the plates, and a reed that stands up
from the middle of that beam to be read against a white on the gallery. Round it a box of frames with thin plate behind, because it held air.
A hoop is a coil wound in a shallow bowl and cased. See docs/superpowers/specs/2026-12-29-the-weigh-house.md.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import shapes  # noqa: E402
import fit  # noqa: E402
from fit import Raw, hung_lamp, mark, nut, plating  # noqa: E402
from parts import FACE, bezel, loft, pod, rounded, shell, skin, stud, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen, round_about  # noqa: E402

PAGES = {
    "wall": (2048, ["HouseLow", "HouseSplit", "HouseOpen", "HouseBay", "HouseBayB", "HouseBayC", "HouseTops", "HouseOver", "HouseRoof", "HouseCrown"]),
    "floor": (2048, ["HouseFloor", "HouseGallery", "HouseUnder", "HouseFront"]),
    "gear": (2048, ["HouseBars", "HouseGate", "HouseBolt", "HouseLever", "HouseRack", "HouseReed", "HouseFoot", "HouseRail", "HouseWindow", "HouseSeat", "HouseDoor", "HouseLamps"]),
    "out": (2048, ["HouseShell", "HouseSkin", "HouseCells", "HousePorch"]),
    "things": (2048, ["Sleeve1", "Sleeve2", "SleeveFoot", "Stone20", "Stone40", "Stone60"]),
}
OUTSIDE = ["out"]
AIR = "-7.2,-0.2,-8.4,7.2,14.4,8.4 0.5 384"
LIGHT = "lamps stair"
SUN = [-0.22, -0.74, -0.60, 6.9, 0.79, 0.89, 1.0]  # as it comes in at the door, in Blender's axes; how strong; its colour
X, Z, LOW, HIGH, LEVEL = 7.0, 8.0, 11.0, 14.0, 3.0  # its walls, and where the roof starts, ends and turns level
LINED, TOP = 2.6, 10.9
G, PEN, BARS = 5.0, 3.0, 2.0
DEEP = 0.13
PANS = [(-2.2, -1.6), (-0.4, 5.4)]
PIVOT = (-1.274, 1.87)  # where the beam turns: half way between the pans, and that is just before the bars
SLOPE = math.hypot(HIGH - LOW, LEVEL + Z)


def frame_of(o, y, z):
    """A place whose y and z point those ways."""
    y, z = Vector(y).normalized(), Vector(z).normalized()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


ROOF = frame_of((0, LOW, -Z), (0, HIGH - LOW, LEVEL + Z), (0, -(LEVEL + Z), HIGH - LOW))
CROWN = frame_of((0, HIGH, LEVEL), (0, 0, 1), (0, -1, 0))
UNDER = frame_of((0, PEN, BARS), (0, 0, 1), (0, -1, 0))


def side(s, z, y=0.0, out=0.0):
    """On the wall at the right, 1, or the left, -1, facing in."""
    return at(s * (X - out), y, z, -90 * s)


def roof_at(z):
    return min(HIGH, LOW + (z + Z) * (HIGH - LOW) / (LEVEL + Z))


# --- walls and roof ------------------------------------------------------------------------------------

def bay(p, w, y0, y1, every=1.15, first=None, plate="gate_plate", rib="gate_frame", fine=2.0, wide=1.0, edge=True):
    """Two metres of the box: thin plate a hand's breadth behind, a frame along its left edge and flats across, all flush where a hoop may be clamped."""
    plating(p, w, -wide, wide, y0, y1, plate, -DEEP, False, (), fine)
    if edge:
        p.box(rib, w @ at(-wide, (y0 + y1) / 2, -0.006), (0.12, y1 - y0, 0.012), 0.003)
        p.box(rib, w @ at(-wide, (y0 + y1) / 2, -DEEP / 2 - 0.006), (0.010, y1 - y0, DEEP - 0.012), 0)
    y = y0 + (every if first is None else first)
    while y < y1 - 0.2:
        p.box(rib, w @ at(0.0, y, -0.006), (wide * 2 - 0.12, 0.065, 0.011), 0.003)
        p.box(rib, w @ at(0.0, y + 0.027, -DEEP / 2 - 0.006), (wide * 2 - 0.02, 0.008, DEEP - 0.012), 0)
        for s in (-1, 1):  # where it is let into the frame, a gusset on each side
            skin(p, rib, [[w @ Vector((s * (wide - 0.007), y + 0.02 + a, -DEEP + b)) for a, b in ((0, 0), (-0.13, 0), (0, 0.11))], [w @ Vector((s * (wide - 0.015), y + 0.02 + a, -DEEP + b)) for a, b in ((0, 0), (-0.13, 0), (0, 0.11))]])
        y += every


def lining(p, y0, y1, w, studs=True, mat="gate_pale", wide=1.988):
    shell(p, mat, w @ at(0, (y0 + y1) / 2, -0.012), (wide, y1 - y0, 0.024), 0.014, 0.004)
    if studs:
        for x in (-wide / 2 + 0.06, wide / 2 - 0.06):
            for y in (y0 + 0.07, y1 - 0.07):
                stud(p, w @ at(x, y, 0), 0.010)


def dot(p, w, r=0.008, mat="steel"):
    """One flush screw, of next to nothing, for what needs hundreds."""
    c = w @ at(0, 0, 0, 0, FACE)
    p.lathe("shadow", c, [(r * 1.7, 0.0004), (r, 0.0004)], 8)
    p.lathe(mat, c, [(r, 0.0010), (0, 0.0014)], 8)


def base(p, w):
    """What every length of lining has: the dark behind its joints, a foot of rubber against what is dragged past, and an angle along its top."""
    for x in (-0.985, 0.985):
        p.box("shadow", w @ at(x, LINED / 2, -0.040), (0.03, LINED, 0.010), 0)
    p.box("shadow", w @ at(0, 1.216, -0.040), (1.94, 0.04, 0.010), 0)
    p.box("shadow", w @ at(0, 0.18, -0.040), (1.94, 0.04, 0.010), 0)
    shell(p, "gate_kick", w @ at(0, 0.088, -0.007), (1.996, 0.164, 0.030), 0.004, 0.004)
    p.box("gate_frame", w @ at(0, LINED - 0.028, -0.020), (2.0, 0.056, 0.064), 0.004)


def low():
    p = Raw("HouseLow")
    w = at()
    base(p, w)
    lining(p, 0.182, 2.535, w)
    return p


def split():
    """The same, made of two, and mended: a stone went into it once."""
    p = Raw("HouseSplit")
    w = at()
    base(p, w)
    lining(p, 0.182, 1.21, w)
    lining(p, 1.222, 2.535, w)
    shell(p, "gate_plate", w @ at(0.36, 0.60, 0.003, 0, 0, 1.5), (0.46, 0.30, 0.006), 0.03, 0.002)
    for x in (-0.19, 0.0, 0.19):
        for y in (-0.115, 0.115):
            stud(p, w @ at(0.36, 0.60, 0.006, 0, 0, 1.5) @ at(x, y, 0), 0.007)
    return p


def opened():
    """One panel off and never put back: wadding in its bags between two frames, and the wires to the lamps."""
    p = Raw("HouseOpen")
    w = at()
    shell(p, "gate_kick", w @ at(0, 0.088, -0.007), (1.996, 0.164, 0.030), 0.004, 0.004)
    p.box("gate_frame", w @ at(0, LINED - 0.028, -0.020), (2.0, 0.056, 0.064), 0.004)
    lining(p, 0.182, 0.86, w)
    p.box("shadow", w @ at(0, 0.5, -0.040), (2.0, 0.72, 0.010), 0)
    plating(p, w, -1.0, 1.0, 0.80, LINED, "gate_plate", -0.17, False, (), 1.4)
    for x in (-0.97, 0.0, 0.97):
        p.box("gate_frame", w @ at(x, 1.70, -0.030), (0.06, 1.72, 0.008), 0.002)
        p.box("gate_frame", w @ at(x, 1.70, -0.100), (0.008, 1.72, 0.136), 0)
        for y in (0.98, 1.75, 2.45):
            p.lathe("shadow", w @ at(x, y, -0.0258, 0, FACE), [(0.012, 0), (0, 0)], 10)
    fit.quilt(p, w, -0.485, 1.33, 0.86, 0.90, 5, tie=0.45, fat=0.05, mat="kettle_bag", z=-0.135, deep=0.17)
    fit.quilt(p, w, 0.485, 1.60, 0.86, 1.42, 8, tie=0.47, fat=0.05, mat="kettle_bag", z=-0.135, deep=0.17, fallen=("tl", 0.40), lining="foil")
    fit.loom(p, [w @ Vector(q) for q in ((-0.97, 2.18, -0.075), (-0.5, 2.14, -0.072), (0.0, 2.17, -0.075), (0.5, 2.13, -0.060), (0.97, 2.18, -0.075))], 5, 3, spread=0.018, sizes=(0.005, 0.010), mats=("cable", "cable", "cable_pale"))
    return p


def high(name, extra=False):
    p = Raw(name)
    w = at()
    bay(p, w, LINED, TOP, first=1.10)
    if extra == 2:  # mended from inside, twice, in two different years
        for x, y, a, b, turn in ((-0.30, 4.35, 0.78, 0.56, 1.2), (0.42, 6.62, 0.52, 0.70, -0.8)):
            c = w @ at(x, y, -DEEP + 0.006, 0, 0, turn)
            shell(p, "gate_pale" if y < 5 else "gate_frame", c, (a, b, 0.006), 0.035, 0.002)
            for i in range(-1, 2):
                for j in (-1, 1):
                    dot(p, c @ at(i * (a / 2 - 0.045), j * (b / 2 - 0.045), 0.003), 0.009)
        fit.loom(p, [w @ Vector(q) for q in ((0.80, LINED + 0.05, -0.100), (0.78, 3.4, -0.098), (0.82, 5.0, -0.098), (0.79, 7.4, -0.098), (0.81, TOP, -0.100))], 4, 7, spread=0.014, sizes=(0.005, 0.009), mats=("cable", "cable_pale", "cable"), tie=1.0, sides=6, step=0.5)
    elif extra:  # wires go up here to the lamps, out of a box somebody could reach from a hoop
        fit.box(p, w @ at(0.35, 3.05, -DEEP + 0.002), 0.30, 0.38, 0.11, "gate_pale", 0, 4)
        for x in (0.28, 0.42):
            p.tube("steel", w @ Vector((x, 3.24, -0.095)), w @ Vector((x, TOP, -0.095)), 0.014, 10)
            for y in range(4, 11):
                p.box("steel", w @ at(x, y + 0.2, -0.085), (0.05, 0.022, 0.012), 0.002)
    return p


def tops():
    """Where the walls go up to meet the roof: no two lengths alike."""
    p = Raw("HouseTops")
    for s in (-1, 1):
        for k in range(8):
            z = -7 + 2 * k
            w = side(s, z)
            a, b = roof_at(z - 1), roof_at(z + 1)  # its height at the end by the door, and at the other
            l, r = (a, b) if s > 0 else (b, a)
            p.slab("gate_plate", w @ at(0, 0, -DEEP - 0.006), [(-1, TOP), (1, TOP), (1, r + 0.02), (-1, l + 0.02)], 0.012, 0)
            if min(a, b) > TOP + 0.25:
                h = l - TOP
                p.box("gate_frame", w @ at(-1, TOP + h / 2, -0.006), (0.12, h, 0.012), 0.003)
                p.box("gate_frame", w @ at(-1, TOP + h / 2, -DEEP / 2 - 0.006), (0.010, h, DEEP - 0.012), 0)
            for y in (TOP + 0.03, TOP + 1.15, TOP + 2.25):
                if y < min(a, b) - 0.1:
                    p.box("gate_frame", w @ at(0, y, -0.006), (1.88, 0.065, 0.011), 0.003)
                    p.box("gate_frame", w @ at(0, y + 0.027, -DEEP / 2 - 0.006), (1.98, 0.008, DEEP - 0.012), 0)
        for a, b in (((s * X, LOW, -Z), (s * X, HIGH, LEVEL)), ((s * X, HIGH, LEVEL), (s * X, HIGH, Z))):
            a, b = Vector(a), Vector(b)
            p.box("gate_frame", aim(a, b) @ at(0, 0, 0), (0.09, (b - a).length, 0.09), 0.006)
    for a, b in (((-X, LOW, -Z), (X, LOW, -Z)), ((-X, HIGH, Z), (X, HIGH, Z)), ((-X, HIGH, LEVEL), (X, HIGH, LEVEL))):
        p.box("gate_frame", aim(Vector(a), Vector(b)), (0.09, 2 * X, 0.09), 0.006)
    return p


def over():
    p = Raw("HouseOver")
    bay(p, at(), 9.2, HIGH, first=0.03)
    return p


def roof(name, where, long):
    p = Raw(name)
    bay(p, where, 0.0, long, fine=2.4)
    return p


# --- the floor, and what weighs -----------------------------------------------------------------------------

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


def plates(p, rects, y, seed, mat="gate_deck"):
    q = random.Random(seed)
    joints = {tuple(round(v, 3) for v in e) for x0, z0, x1, z1 in rects for e in ((x0, z0, x1, z0), (x0, z0, x0, z1), (x1, z0, x1, z1), (x0, z1, x1, z1))}
    for a, b, c, d in sorted(joints):  # the dark under its joints, and only there
        p.box("gate_kick", at((a + c) / 2, y - 0.012, (b + d) / 2), (c - a + 0.016, 0.006, d - b + 0.016), 0)
    for x0, z0, x1, z1 in rects:
        h = y + q.uniform(-0.0012, 0.0)
        p.box(mat, at((x0 + x1) / 2, h - 0.010, (z0 + z1) / 2), (x1 - x0 - 0.006, 0.020, z1 - z0 - 0.006), 0.0025)
        if x1 - x0 > 0.5 and z1 - z0 > 0.4:
            for x in (x0 + 0.055, x1 - 0.055):
                for z in (z0 + 0.055, z1 - 0.055):
                    p.lathe("steel", at(x, h, z), [(0.013, 0.0006), (0, 0.0006)], 8)


def floor():
    p = Raw("HouseFloor")
    rects = []
    for j in range(16):
        z = -8 + j
        off = 1.0 if j % 2 else 0.0
        xs = [-7.0, *[x for x in (-5 + off + 2 * k for k in range(-1, 7)) if -6.5 < x < 6.5], 7.0]
        rects += [(a, z, b, z + 1) for a, b in zip(xs, xs[1:])]
    for x, z in PANS:
        rects = cut_out(rects, (x - 1.08, z - 1.08, x + 1.08, z + 1.08))
    plates(p, rects, 0.0, 3)
    for k, (x, z) in enumerate(PANS):
        for a, b, c, d in ((0, -1.04, 2.16, 0.08), (0, 1.04, 2.16, 0.08), (-1.04, 0, 0.08, 2.0), (1.04, 0, 0.08, 2.0)):
            p.box("gate_lip", at(x + a, -0.008, z + b), (c, 0.022, d), 0.003)
        p.slab("gate_pan", up(x, -0.004, z), rounded(1.968, 1.968, 0.035, 4), 0.020, 0.004)
        for a in (-0.90, 0.0, 0.90):
            for b in (-0.90, 0.0, 0.90):
                if a or b:
                    stud(p, up(x + a, 0.006, z + b), 0.014)
        mark(p, up(x - 0.62 * (1 - 2 * k), 0.006, z - 0.76, 180 * (1 - k)), f"pan{k + 1}", 0.17)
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
        p.box("gate_pan", w, (0.46, 0.010, long / 4 - 0.006), 0.002)
        for x in (-0.19, 0.19):
            for z in (-0.40, 0.0, 0.40):
                stud(p, w @ up(x, 0.005, z), 0.011)
    # What feet, stones and hoops have done: from the door to the pan, from the rack to the pan, and where somebody stood to look up.
    y = 0.0
    for n, x, z, yaw, h in (("scuff", 0.10, -7.1, 4, 0.55), ("lain1", 0.9, -4.0, 20, 1.40), ("scuff", 4.7, -3.7, 92, 0.6), ("drag1", 3.4, -4.4, 200, 0.34), ("drag2", 2.0, -3.6, 208, 0.38), ("drag1", 0.5, -2.8, 212, 0.34),
                            ("scuff", 3.9, 1.35, 0, 0.6), ("drag2", 2.6, 6.2, 170, 0.36), ("scrape1", -5.4, -3.0, 40, 0.30), ("scrape2", 2.6, 0.2, 100, 0.28), ("lain2", -4.6, -5.6, 0, 1.40)):
        mark(p, up(x, y, z, yaw), n, h)
    # And on the walls.
    for s, z, y, n, h, turn_ in ((1, -5.2, 1.52, "sum", 0.26, 1), (1, -3.2, 0.60, "scrape1", 0.22, 4), (1, -4.9, 0.66, "scrape2", 0.20, -3), (-1, -2.4, 0.50, "kick", 0.36, 0), (-1, -5.0, 1.35, "paid", 0.62, 0),
                                 (-1, 4.2, 0.45, "scrape2", 0.26, 8), (1, 5.8, 0.40, "scrape1", 0.24, -6), (1, -3.05, 1.92, "hang", 0.20, 0)):
        mark(p, side(s, z, y), n, h, turn_)
    mark(p, at(1.85, 1.62, -8), "pull", 0.15)
    mark(p, at(-1.75, 1.18, -8), "grease1", 0.42)
    mark(p, at(-4.8, 1.55, 8, 180), "bolt", 0.17)
    mark(p, at(-5.2, 0.95, 8, 180), "grease2", 0.42)
    return p


def gallery():
    p = Raw("HouseGallery")
    plates(p, [(-1, BARS + 0.004, 0, 5), (0, BARS + 0.004, 1, 5), (-1, 5, 1, 6.5), (-1, 6.5, 0, 8), (0, 6.5, 1, 8)], G, 6)
    return p


def under():
    p = Raw("HouseUnder")
    bay(p, UNDER, 0.0, 6.0, every=1.2)
    return p


def front():
    """The face of the gallery: the web of a girder two metres deep, and the white that the reed is read against."""
    p = Raw("HouseFront")
    w = at(0, 0, BARS, 180)
    plating(p, w, -X, X, PEN, G, "gate_plate", -0.07, False, (), 1.5)
    for y, h in ((PEN + 0.07, 0.14), (G - 0.06, 0.12)):
        p.box("gate_frame", w @ at(0, y, -0.012), (14.0, h, 0.024), 0.004)
    p.box("shadow", w @ at(0, PEN + 0.1, -0.075), (14.0, 0.2, 0.002), 0)
    for k in range(15):
        x = -X + k
        p.box("gate_frame", w @ at(x, (G + PEN) / 2, -0.037), (0.012, 1.80, 0.070), 0)
        p.box("gate_frame", w @ at(x, (G + PEN) / 2, -0.005), (0.075, 1.76, 0.010), 0.002)
    c = w @ at(-PIVOT[0], 4.40, 0.004)
    shell(p, "gate_reed", c, (2.56, 0.58, 0.010), 0.02, 0.003)
    for x in (-1.23, 0.0, 1.23):
        for y in (-0.24, 0.24):
            stud(p, c @ at(x, y, 0.005), 0.009)
    mark(p, c @ at(0, 0.0, 0.005), "level", 0.42)
    mark(p, w @ at(-4.0, 3.62, -0.07), "unpaid", 0.20)
    mark(p, w @ at(-PIVOT[0] - 1.72, 4.42, -0.07), "reed", 0.22)
    # A light lane up its middle where a hoop's rim was let slide, many times.
    mark(p, w @ at(2.6, G - 0.06, 0.0), "scrape2", 0.10)
    return p


def reed():
    """It stands on the beam and says which end is heavier. Drawn from where it turns."""
    p = Raw("HouseReed")
    n = 12
    rows = []
    for y, r in ((0.0, 0.020), (0.6, 0.020), (2.2, 0.016), (3.6, 0.012), (4.36, 0.010)):
        rows.append([Vector((r * math.cos(k * math.tau / n), y, r * 0.75 * math.sin(k * math.tau / n))) for k in range(n)])
    skin(p, "gate_reed", rows, smooth=True)
    p.slab("gate_band", at(0, 4.40, 0), [(-0.024, -0.06), (0.024, -0.06), (0.024, 0.02), (0.0, 0.17), (-0.024, 0.02)], 0.008, 0.002)
    p.lathe("gate_lip", at(0, 0.20, 0), [(0, 0), (0.045, 0), (0.050, 0.008), (0.050, 0.10), (0.045, 0.108), (0.021, 0.112)], 20)  # slid up or down until it stood true with nothing on
    p.lathe("steel", at(0.0, 0.254, 0, 0, 0, -90), [(0, 0), (0.012, 0), (0.012, 0.066), (0, 0.066)], 10)
    return p


def foot():
    """What it stands in: a casting over the middle of the beam."""
    p = Raw("HouseFoot")
    w = at(PIVOT[0], 0, PIVOT[1])
    shell(p, "gate_frame", w @ up(0, 0.010, -0.005), (0.52, 0.20, 0.020), 0.03, 0.005)
    for s in (-1, 1):
        nut(p, w @ at(s * 0.225, 0.020, 0.045), 0.012)
        nut(p, w @ at(s * 0.225, 0.020, -0.055), 0.012)
        loft(p, "gate_pale", w @ up(s * 0.13, 0.018, 0), [(0.075, 0.13, 0.02, 0.0), (0.055, 0.11, 0.02, 0.10), (0.050, 0.09, 0.02, 0.17)], n=3)
        p.lathe("gate_lip", w @ at(s * 0.13, 0.125, 0, 0, 0, 90), [(0, -0.036), (0.026, -0.036), (0.026, 0.036), (0, 0.036)], 18)
    p.lathe("steel", w @ at(0, 0.125, 0, 0, 0, 90), [(0, -0.13), (0.012, -0.13), (0.012, 0.13), (0, 0.13)], 12)
    p.lathe("gate_lip", w @ at(0, 0.125, 0, 0, 0, 90), [(0, -0.034), (0.040, -0.034), (0.040, 0.034), (0, 0.034)], 20)
    return p


# --- the pen ---------------------------------------------------------------------------------------------------

def bars():
    p = Raw("HouseBars")
    for k in range(71):
        x = -6.9 + 13.8 * k / 70
        y0 = 2.6 if 3.0 < x < 5.0 else 0.0
        p.tube("gate_bar", (x, y0, BARS), (x, PEN, BARS), 0.0185, 10)
    for a, b, y in ((-X, X, 2.6), (-X, 3.0, 1.3), (5.0, X, 1.3)):
        p.box("gate_frame", at((a + b) / 2, y, BARS), (b - a, 0.070, 0.066), 0.005)
    for a, b in ((-X, 3.0), (5.0, X)):
        p.box("gate_frame", at((a + b) / 2, 0.012, BARS), (b - a, 0.024, 0.090), 0.004)
    p.box("gate_frame", at(0, PEN - 0.03, BARS + 0.005), (14.0, 0.06, 0.08), 0.004)
    for x in (2.985, 5.015):
        p.box("gate_frame", at(x, 1.3, BARS), (0.055, 2.6, 0.075), 0.004)
    # What the gate runs on, over it and behind the bars.
    p.box("steel", at(2.95, 2.655, BARS + 0.125), (4.25, 0.05, 0.012), 0.002)
    for x in (0.95, 1.95, 2.95, 3.95, 4.95):
        p.box("gate_frame", at(x, 2.655, BARS + 0.075), (0.05, 0.05, 0.095), 0.003)
        nut(p, at(x, 2.655, BARS + 0.131, 0, FACE), 0.009)
    # And what the bolt goes into.
    p.box("gate_frame", at(5.10, 1.245, BARS + 0.085), (0.11, 0.13, 0.10), 0.008)
    return p


def gate():
    p = Raw("HouseGate")
    z = BARS + 0.12
    for y in (0.08, 1.3, 2.52):
        p.box("kettle_leaf", at(4.0, y, z), (2.0, 0.075, 0.056), 0.006)
    for x in (3.03, 4.97):
        p.box("kettle_leaf", at(x, 1.3, z), (0.060, 2.50, 0.056), 0.006)
    for k in range(1, 10):
        x = 3.03 + 1.94 * k / 10
        p.tube("gate_bar", (x, 0.1, z), (x, 2.5, z), 0.0165, 10)
    for x in (3.3, 4.7):  # hung from its rail by two wheels
        p.box("gate_frame", at(x, 2.60, z + 0.030), (0.09, 0.16, 0.010), 0.003)
        p.lathe("steel", at(x, 2.705, z + 0.012, 0, FACE), [(0, -0.014), (0.034, -0.014), (0.028, -0.006), (0.028, 0.006), (0.034, 0.014), (0, 0.014)], 18)
        nut(p, at(x, 2.705, z + 0.036, 0, FACE), 0.010)
    loft(p, "steel", at(4.93, 1.245, z + 0.028), [(0.17, 0.20, 0.02, 0.0), (0.17, 0.20, 0.02, 0.018), (0.155, 0.185, 0.015, 0.022)], n=3)
    for y in (-0.07, 0.07):
        stud(p, at(4.93, 1.245 + y, z + 0.050), 0.008)
    return p


def bolt():
    """A lever on the far wall and the rods from there round the corner to the gate."""
    p = Raw("HouseBolt")
    x, y = -5.2, 1.25
    w = at(x, y, Z, 180)
    loft(p, "gate_frame", w, [(0.34, 0.72, 0.035, 0.0), (0.34, 0.72, 0.035, 0.020), (0.27, 0.65, 0.05, 0.034), (0.25, 0.62, 0.05, 0.095), (0.235, 0.605, 0.045, 0.108)], n=4)
    for a in (-0.145, 0.145):
        for b in (-0.33, 0.33):
            nut(p, w @ at(a, b, 0.020, 0, FACE), 0.010)
    loft(p, "shadow", w @ at(0, 0.02, 0.1082), [(0.060, 0.50, 0.028, 0.0), (0.060, 0.50, 0.028, 0.0008)], n=4)
    p.lathe("gate_lip", w @ at(0, -0.2, 0.135, 0, 0, 90), [(0, -0.075), (0.026, -0.075), (0.026, -0.030), (0.034, -0.026), (0.034, 0.026), (0.026, 0.030), (0.026, 0.075), (0, 0.075)], 18)
    for s in (-1, 1):
        p.box("gate_frame", w @ at(s * 0.058, -0.2, 0.120), (0.022, 0.085, 0.060), 0.004)
    z, h = Z - 0.035, 1.245
    p.tube("gate_bar", (x + 0.12, h, z), (6.86, h, z), 0.014, 12)
    p.tube("gate_bar", (6.905, h, Z - 0.10), (6.905, h, BARS + 0.19), 0.014, 12)
    p.tube("gate_bar", (6.86, h, BARS + 0.085), (5.12, h, BARS + 0.085), 0.014, 12)
    for a in (-3.4, -1.4, 0.6, 2.6, 4.6):
        p.box("gate_frame", at(a, h, Z - 0.022), (0.045, 0.085, 0.044), 0.004)
    for a in (6.4, 4.4):
        p.box("gate_frame", at(X - 0.055, h, a), (0.11, 0.085, 0.045), 0.004)
    for a in (6.3, 5.7):
        p.box("gate_frame", at(a, h, BARS + 0.065), (0.045, 0.085, 0.075), 0.004)
    for a, b in ((Z - 0.075, 0), (BARS + 0.13, 0)):  # a crank at each corner
        p.box("gate_frame", at(X - 0.045, h - 0.045, a), (0.09, 0.014, 0.15), 0.004)
        p.lathe("steel", at(X - 0.075, h - 0.045, a), [(0, 0), (0.045, 0), (0.045, 0.016), (0.016, 0.018), (0.016, 0.075), (0, 0.075)], 16)
    return p


def lever():
    """Drawn from where it turns, standing."""
    p = Raw("HouseLever")
    p.box("gate_bar", at(0, 0.10, -0.012), (0.030, 0.24, 0.016), 0.004)
    loft(p, "gate_grip", up(0, 0.20, -0.012), [(0.030, 0.026, 0.010, 0.0), (0.040, 0.034, 0.014, 0.02), (0.038, 0.032, 0.014, 0.11), (0.042, 0.036, 0.015, 0.20), (0.030, 0.026, 0.010, 0.22)], n=4)
    return p


# --- what stands in it --------------------------------------------------------------------------------------------

def rack():
    """A bench as high as a knee, for nobody lifts sixty kilos off a floor all day. Its plate has gone bright where they were slid along it."""
    p = Raw("HouseRack")
    x0, x1, z0, z1 = 5.5, 6.4, -6.1, -1.7
    m = at((x0 + x1) / 2, 0, (z0 + z1) / 2)
    p.box("gate_pan", m @ at(0, 0.493, 0), (0.90, 0.014, 4.40), 0.004)
    for x in (-0.42, 0.42):
        p.box("gate_frame", m @ at(x, 0.448, 0), (0.05, 0.076, 4.36), 0.005)
    for z in (-1.4, -0.7, 0.0, 0.7, 1.4):
        p.box("gate_frame", m @ at(0, 0.452, z), (0.80, 0.06, 0.05), 0.004)
    for q in (-6.0, -3.9, -1.8):
        for x in (5.60, 6.30):
            p.box("gate_frame", at(x, 0.215, q), (0.075, 0.40, 0.075), 0.006)
            p.box("gate_frame", at(x, 0.010, q), (0.15, 0.020, 0.15), 0.004)
            for s in (-1, 1):
                nut(p, at(x + s * 0.055, 0.020, q - s * 0.050), 0.010)
        p.box("gate_frame", at(5.95, 0.12, q), (0.64, 0.045, 0.030), 0.004)
    for n, z in ((20, -5.35), (40, -4.1), (60, -2.6)):
        mark(p, at(x0 + 0.005, 0.448, z, -90), f"rack{n}", 0.062)
    for z, n in ((-5.3, "drag1"), (-4.1, "drag2"), (-2.6, "drag1"), (-3.4, "drag2")):
        mark(p, up(5.93, 0.5, z, 90 if n == "drag1" else 96), n, 0.40)
    return p


def rail():
    p = Raw("HouseRail")
    y, z = G + 0.88, BARS + 0.03
    p.tube("gate_rail", (-6.98, y, z), (6.98, y, z), 0.027, 14)
    for k in range(8):
        x = -6.95 + 13.9 * k / 7
        p.box("gate_frame", at(x, G + 0.42, z), (0.050, 0.86, 0.014), 0.003)
        p.box("gate_frame", at(x, G + 0.006, z + 0.02), (0.13, 0.012, 0.10), 0.003)
        for s in (-1, 1):
            nut(p, at(x + s * 0.045, G + 0.012, z + 0.035), 0.008)
        p.box("gate_frame", at(x, y - 0.024, z), (0.058, 0.016, 0.045), 0.003)
    for x in (-5.4, 0.2, 4.4):  # where one length of it was let into the next
        p.lathe("gate_rail", at(x, y, z, 0, 0, 90), [(0.0275, -0.05), (0.031, -0.048), (0.031, 0.048), (0.0275, 0.05)], 14)
    return p


def window():
    """The wall below the glass, the frames, and four panes as thick as a thumb."""
    p = Raw("HouseWindow")
    w = at(0, 0, Z, 180)
    shell(p, "gate_pale", w @ at(0, G + 0.24, -0.012), (13.99, 0.44, 0.024), 0.01, 0.003)
    # Under the gallery, between the lining and the plates overhead; and behind the foot of the wall, or one saw out by the joint.
    plating(p, w, -X, X, LINED - 0.05, PEN + 0.12, "gate_plate", -0.07, False, (), 2.0)
    p.box("gate_plate", w @ at(0, G, -0.045), (14.2, 0.30, 0.012), 0)
    p.box("gate_frame", w @ at(0, PEN + 0.09, -0.045), (14.0, 0.16, 0.10), 0)
    for k in range(8):
        p.box("gate_frame", w @ at(-X + 2 * k, (LINED + PEN) / 2, -0.006), (0.12, PEN - LINED, 0.012), 0.003)
    p.box("gate_frame", w @ at(0, G + 0.485, -0.12), (14.0, 0.030, 0.30), 0.006)
    p.box("gate_frame", w @ at(0, 9.2 - 0.03, -0.12), (14.0, 0.060, 0.26), 0.006)
    for k in range(5):
        x = -X + 3.5 * k
        c = min(X - 0.08, max(-X + 0.08, x))
        loft(p, "gate_frame", w @ at(c, 7.35, -0.30), [(0.16, 3.72, 0.01, 0.0), (0.16, 3.72, 0.01, 0.23), (0.09, 3.72, 0.01, 0.285), (0.085, 3.72, 0.01, 0.30)], n=2)
    for k in range(4):
        x = -X + 3.5 * (k + 0.5)
        bezel(p, "gate_kick", w @ at(x, 7.33, -0.16), (3.36, 3.64, 0.05), (3.28, 3.56, 0.04), 0.03, 0.006, n=3)
        p.box("gate_glass", w @ at(x, 7.33, -0.150), (3.32, 3.60, 0.004), 0)
        for a in (-1, 1):
            for b in range(5):
                stud(p, w @ at(x + a * 1.69, 5.72 + b * 0.80, -0.070 if False else -0.131), 0.008)
    mark(p, w @ at(3.4, G + 0.30, 0), "glass", 0.075)
    mark(p, w @ at(0.1, G + 0.22, 0), "kick", 0.30)
    return p


def seat():
    """One chair, of two people's making, and a slate propped where whoever sat there saw it against the ring."""
    p = Raw("HouseSeat")
    m = at(0, G, 5.9)
    p.lathe("gate_frame", m, [(0, 0.0), (0.19, 0.0), (0.19, 0.012), (0.17, 0.020), (0.055, 0.030), (0.040, 0.05), (0.036, 0.36), (0.10, 0.39), (0.10, 0.405), (0, 0.405)], 30)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        nut(p, m @ at(0.145 * math.cos(a), 0.020, 0.145 * math.sin(a)), 0.010)
    loft(p, "gate_plate", m @ up(0, 0.405, 0), [(0.46, 0.44, 0.09, 0.0), (0.56, 0.54, 0.10, 0.018), (0.57, 0.55, 0.10, 0.030)], n=6)

    def cushion(where, w, h, d, mat, seed, n=12):
        """Stuffed, sat flat in its middle, and drawn in by a button."""
        slot, push = p._slot(mat), Vector((seed * 3.3, seed, 0))

        def spot(u, v, top):
            a = rounded(w, h, 0.09, 1)
            x, y = (u - 0.5) * w, (v - 0.5) * h
            e = min(u, 1 - u, v, 1 - v)
            r = min(1.0, e / 0.16)
            full = d * (1 - (1 - r) ** 2.4) * (0.80 + 0.20 * min(1.0, math.hypot(u - 0.5, v - 0.5) * 2.4))
            z = full * (1.0 if top else 0.10) + (noise.noise(Vector((x * 9, y * 9, 1)) + push) * 0.006 if top else 0)
            z -= 0.016 * math.exp(-(math.hypot(x, y) / 0.035) ** 2) if top else 0
            sq = 1 - 0.035 * (abs(u - 0.5) * 2) ** 6 * (abs(v - 0.5) * 2) ** 6 * 3
            del a
            return where @ Vector((x * sq, y * sq, z))
        rows = [[p.bm.verts.new(spot(i / n, j / n, True)) for i in range(n + 1)] for j in range(n + 1)]
        for j in range(n):
            for i in range(n):
                f = p.bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
                f.material_index, f.smooth = slot, True
                p.lay(f, [((i + a) * w / n, (j + b) * h / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
                p.inward.append((f, f.calc_center_median() + where.to_3x3() @ Vector((0, 0, 1))))
        line = [rows[0][i] for i in range(n + 1)] + [rows[j][n] for j in range(1, n + 1)] + [rows[n][i] for i in range(n - 1, -1, -1)] + [rows[j][0] for j in range(n - 1, 0, -1)]
        for a, b in zip(line, line[1:] + line[:1]):  # its piping
            pass
        pts = [v.co.copy() for v in line]
        rings = []
        for k, c in enumerate(pts):
            t = (pts[(k + 1) % len(pts)] - pts[k - 1]).normalized()
            o = (where.to_3x3() @ Vector((0, 0, 1))).normalized()
            s = t.cross(o)
            rings.append([c + (s * math.cos(q * math.tau / 6) + o * math.sin(q * math.tau / 6)) * 0.006 for q in range(6)])
        skin(p, "strap", rings, loop=True, smooth=True)
        p.lathe("strap", where @ at(0, 0, d * 0.80 - 0.018, 0, FACE), [(0.014, 0), (0.012, 0.004), (0, 0.006)], 10)
    cushion(m @ up(0, 0.436, 0), 0.54, 0.52, 0.062, "crew_ochre", 3)
    back = m @ at(0, 0, -0.335)
    loft(p, "gate_plate", back @ at(0, 0.86, -0.016), [(0.54, 0.50, 0.09, 0.0), (0.54, 0.50, 0.09, 0.012), (0.52, 0.48, 0.08, 0.016)], n=6)
    cushion(back @ at(0, 0.86, 0.0), 0.50, 0.46, 0.045, "crew_ochre", 9)
    for s in (-1, 1):
        p.pipe("gate_frame", [m @ Vector(q) for q in ((s * 0.17, 0.41, 0.10), (s * 0.17, 0.41, -0.355), (s * 0.17, 0.80, -0.362), (s * 0.17, 1.05, -0.362))], 0.013, 0.05, 10)
        for y in (0.70, 1.02):
            p.box("steel", m @ at(s * 0.17, y, -0.352), (0.05, 0.03, 0.012), 0.003)
    # A blanket folded over the back of it: it was never warm by the glass.
    way = [(-0.050, 0.66), (-0.052, 0.82), (-0.050, 1.00), (-0.040, 1.09), (-0.018, 1.122), (0.012, 1.126), (0.036, 1.105), (0.050, 1.03), (0.054, 0.92), (0.056, 0.80)]
    rows, n = [], 14
    for i in range(n + 1):
        u = i / n
        inner, outer = [], []
        for j, (z, y) in enumerate(way):
            a, b = way[max(0, j - 1)], way[min(len(way) - 1, j + 1)]
            o = Vector((0, b[0] - a[0], a[1] - b[1])).normalized()  # away from the chair, as (x, y, z)
            t, hang = j / (len(way) - 1), abs(j / (len(way) - 1) - 0.5) * 2
            fold = 0.006 * hang * (math.sin(u * 17 + t * 1.5) + 0.6 * math.sin(u * 37 + 2))
            fat = 0.016 * min(1.0, min(u, 1 - u) * 12 + 0.45)
            c = Vector((-0.04 + (u - 0.5) * 0.40 * (1 + 0.04 * math.sin(t * 7)), y + 0.018 * hang ** 3 * math.sin(u * 4 + (0 if t < 0.5 else 2.4)), z)) + o * (fold + 0.007)
            inner.append(m @ (c + Vector((0, 0, -0.335))))
            outer.append(m @ (c + o * fat + Vector((0, 0, -0.335))))
        rows.append(outer + inner[::-1])
    skin(p, "crew_wool", rows, smooth=True)
    # The slate, on two brackets off the wall under the glass.
    w = at(1.85, G + 1.05, 7.735, 180)
    shell(p, "para_slate", w @ at(0, 0, -0.006), (1.27, 1.07, 0.018), 0.006, 0.002)
    for a, b, c, d in ((0, 0.538, 1.30, 0.028), (0, -0.538, 1.30, 0.028), (-0.638, 0, 0.028, 1.076), (0.638, 0, 0.028, 1.076)):
        p.box("alu", w @ at(a, b, -0.002), (c, d, 0.034), 0.003)
    for s in (-1, 1):
        p.pipe("gate_frame", [w @ Vector(q) for q in ((s * 0.42, -0.30, -0.030), (s * 0.42, -0.585, -0.030), (s * 0.42, -0.585, -0.27))], 0.010, 0.03, 10)
    p.box("alu", w @ at(0, -0.560, 0.030), (1.0, 0.006, 0.060), 0.002)
    p.box("alu", w @ at(0, -0.550, 0.058), (1.0, 0.022, 0.005), 0.001)
    for k, (x, long) in enumerate(((-0.21, 0.052), (-0.13, 0.024), (0.30, 0.035))):
        p.lathe("para_chalk", w @ at(x, -0.550, 0.028, 0, 0, 90 + k * 7) @ at(0, 0, 0), [(0, -long / 2), (0.0052, -long / 2), (0.0056, long / 2 - 0.004), (0.002, long / 2), (0, long / 2)], 8)
    mark(p, w @ at(0, 0.0, 0.003), "slate", 1.0)
    # And where they sat, stood and got up from, and where the hoop was that they came up by.
    for q, x, z, yaw, h in (("scuff", 0.1, 6.62, 8, 0.34), ("lain2", -3.2, 4.4, 30, 1.40)):
        mark(p, up(x, G, z, yaw), q, h)
    return p


def door():
    """The way in, as thick as the wall, with the seal it shut against."""
    p = Raw("HouseDoor")
    for s in (-1, 1):
        p.box("gate_frame", at(s * 0.955, 1.17, -8.145), (0.11, 2.34, 0.34), 0.010)
        p.box("rubber", at(s * 0.905, 1.17, -8.255), (0.022, 2.30, 0.045), 0.006)
        for y in (0.35, 1.15, 1.95):
            stud(p, at(s * 0.90, y, -8.10, -90 * s), 0.010)
    p.box("gate_frame", at(0, 2.45, -8.145), (2.02, 0.30, 0.34), 0.010)
    p.box("rubber", at(0, 2.300, -8.255), (1.80, 0.022, 0.045), 0.006)
    p.box("gate_pan", at(0, 0.003, -8.14), (1.80, 0.012, 0.38), 0.003)
    for y in (1.05, 1.32):  # something to hold on by: here one steps from no weight into one's own
        pass
    p.pipe("gate_grip", [(-0.985, 0.95, -7.985), (-0.985, 0.95, -7.925), (-0.985, 1.50, -7.925), (-0.985, 1.50, -7.985)], 0.014, 0.035, 12)
    for y in (0.95, 1.50):
        p.lathe("steel", at(-0.985, y, -7.985, 0, FACE), [(0.030, 0.0), (0.030, 0.006), (0.016, 0.010)], 16)
    p.box("strip_dead", at(0, 2.43, -7.966), (0.60, 0.05, 0.010), 0.003)
    bezel(p, "gate_frame", at(0, 2.43, -7.975), (0.70, 0.13, 0.02), (0.61, 0.06, 0.01), 0.026, 0.005, n=3)
    return p


def lamps():
    """Seven of them. Five still burn."""
    p = Raw("HouseLamps")
    for x, z, lit in ((-3.0, -4.6, True), (3.0, -4.6, True), (0.0, 0.4, False), (0.0, 5.2, True)):
        hung_lamp(p, at(x, roof_at(z) - 0.16, z, 90 if z > 5 else 0), 1.6, lit, "gate_frame", "gate_high")
    for x, lit in ((-4.4, True), (0.0, False), (4.0, True)):
        hung_lamp(p, at(x, PEN - 0.035, 5.0, 90), 1.6, lit, "gate_frame", "gate_low")
    return p


# --- out of doors --------------------------------------------------------------------------------------------------

def bed(p, a, b, y0, y1, out, seed):
    """What pulls, seen in section where the floor stops: dark blocks edge to edge between two plates."""
    a, b, out = Vector(a), Vector(b), Vector(out)
    way, long, q = (b - a).normalized(), (b - a).length, random.Random(seed)
    for y in (y0 + 0.010, y1 - 0.010):
        p.box("hull_plate", frame_of((a + b) / 2 + Vector((0, y, 0)) - out * 0.02, (0, 1, 0), out), (long, 0.020, 0.05), 0.003)
    n = round(long / 0.34)
    for k in range(n):
        c = a + way * (long * (k + 0.5) / n) + Vector((0, (y0 + y1) / 2, 0)) - out * (0.026 + q.uniform(0, 0.006))
        p.box("gate_bed", frame_of(c, (0, 1, 0), out), (long / n - 0.010, y1 - y0 - 0.046, 0.03), 0.004)


def skin_panel():
    """Two metres of her side, from under the floor to where the roof begins."""
    p = Raw("HouseSkin")
    w = at()
    for x in (-0.985, 0.985):
        p.box("shadow", w @ at(x, 5.6, -0.03), (0.03, 10.6, 0.01), 0)
    for y in (3.555, 7.205):
        p.box("shadow", w @ at(0, y, -0.03), (1.94, 0.03, 0.01), 0)
    for a, b in ((0.02, 3.55), (3.56, 7.2), (7.21, TOP)):
        shell(p, "gate_hide", w @ at(0, (a + b) / 2, -0.014), (1.984, b - a, 0.028), 0.02, 0.006)
        for x in (-0.93, 0.93):
            for y in (a + 0.09, (a + b) / 2, b - 0.09):
                dot(p, w @ at(x, y, 0), 0.012)
    loft(p, "gate_hide", w @ at(0, 5.5, -0.002), [(0.15, 10.2, 0.006, 0.0), (0.15, 10.2, 0.006, 0.004), (0.085, 10.14, 0.006, 0.034), (0.075, 10.13, 0.006, 0.036)], n=2)  # pressed in, to keep it from drumming
    p.box("hull_dark", w @ at(0, 0.0, -0.016), (2.0, 0.05, 0.045), 0.004)
    return p


def skins():
    """The rest of what is seen from outside: over the door, up to the roof's edge, the far end, the bed all round and the underside."""
    p = Raw("HouseShell")
    o = X + 0.3
    for s in (-1, 1):
        for k in range(8):
            z = -7 + 2 * k
            w = at(s * o, 0, z, 90 * s)
            a, b = roof_at(z - 1) + 0.31, roof_at(z + 1) + 0.31
            l, r = (b, a) if s > 0 else (a, b)
            p.slab("gate_hide", w @ at(0, 0, -0.014), [(-0.992, TOP + 0.01), (0.992, TOP + 0.01), (0.992, r), (-0.992, l)], 0.028, 0.004)
        p.box("gate_hide", at(s * o, 5.6, -8.15, 90 * s) @ at(0, 0, -0.016), (0.30, 11.4, 0.028), 0.004)
        p.box("gate_hide", at(s * o, 7.0, 8.15, 90 * s) @ at(0, 0, -0.016), (0.30, 14.6, 0.028), 0.004)
        bed(p, (s * (o - 0.0), 0, -8.3), (s * (o - 0.0), 0, 8.3), -0.4, -0.02, (s, 0, 0), 5 + s)
    w = at(0, 0, -8.3, 180)
    for a, b in ((2.42, 5.2), (5.21, 8.0), (8.01, TOP)):
        shell(p, "gate_hide", w @ at(0, (a + b) / 2, -0.014), (1.984, b - a, 0.028), 0.02, 0.006)
    for x in (-0.985, 0.985):
        p.box("shadow", w @ at(x, 6.5, -0.032), (0.03, 8.4, 0.01), 0)
    for y in (5.205, 8.005):
        p.box("shadow", w @ at(0, y, -0.032), (1.94, 0.03, 0.01), 0)
    p.box("gate_hide", w @ at(0, 11.1, -0.016), (14.6, 0.42, 0.028), 0.004)
    for s in (-1, 1):
        p.box("gate_hide", w @ at(s * 7.15, 5.45, -0.016), (0.30, 10.9, 0.028), 0.004)
        p.box("hull_dark", w @ at(s * 1.0, 1.22, -0.005), (0.10, 2.44, 0.035), 0.006)
    p.box("hull_dark", w @ at(0, 2.40, -0.005), (2.1, 0.09, 0.035), 0.006)
    bed(p, (1.6, 0, -8.3), (o, 0, -8.3), -0.4, -0.02, (0, 0, -1), 3)
    f = at(0, 0, 8.3)
    for k in range(7):
        x = -6 + 2 * k
        p.box("gate_hide", f @ at(x, 2.70, -0.014), (1.984, 5.40, 0.028), 0.006)
        p.box("gate_hide", f @ at(x, 11.78, -0.014), (1.984, 5.02, 0.028), 0.006)
    for s in (-1, 1):
        p.box("gate_hide", f @ at(s * 7.15, 7.0, -0.016), (0.30, 14.6, 0.028), 0.004)
    bed(p, (-o, 0, 8.3), (o, 0, 8.3), -0.4, -0.02, (0, 0, 1), 4)
    p.box("hull_plate", at(0, -0.405, 0), (14.6, 0.010, 16.6), 0)
    # Along the top of the walls, where the roof does not reach: without this the sun came in at the corners.
    for s in (-1, 1):
        x = s * (X + 0.16)
        for a, b in ((Vector((x, LOW + 0.20, -Z - 0.30)), Vector((x, HIGH + 0.27, LEVEL))), (Vector((x, HIGH + 0.27, LEVEL - 0.02)), Vector((x, HIGH + 0.27, Z + 0.30)))):
            p.box("hull_dark", aim(a, b), (0.40, (b - a).length, 0.030), 0.004)
    # What feeds the lamp over the door, in a pipe, along where nobody reaches.
    p.tube("steel", w @ Vector((-7.0, 2.86, 0.052)), w @ Vector((7.0, 2.86, 0.052)), 0.016, 10)
    for k in range(15):
        p.box("hull_dark", w @ at(-6.9 + 13.8 * k / 14, 2.86, 0.026), (0.045, 0.075, 0.052), 0.003)
    fit.box(p, w @ at(2.6, 2.86, 0.002), 0.30, 0.24, 0.09, "gate_hide", 0, 4)
    shell(p, "hull_dark", w @ at(0, 2.86, 0.052), (0.62, 0.15, 0.060), 0.03, 0.008)
    p.box("strip_dead", w @ at(0, 2.86, 0.0835), (0.52, 0.06, 0.006), 0.002)
    mark(p, w @ at(0, 4.35, 0), "house", 0.62)
    mark(p, w @ at(0, 3.55, 0), "gate", 0.30)
    # The door, slid along outside on its two rails, and the pin that has kept it there.
    d = at(1.85, 1.15, -8.42, 180)
    shell(p, "hull_dark", d @ at(0, 0, -0.050), (1.80, 2.30, 0.09), 0.05, 0.012)
    shell(p, "gate_hide", d @ at(0, 0, 0.000), (1.62, 2.12, 0.012), 0.05, 0.005)
    for y in (-0.55, 0.55):
        shell(p, "gate_hide", d @ at(0, y, 0.008), (1.30, 0.70, 0.010), 0.08, 0.004)
    for y in (2.40, -0.02):
        p.box("steel", at(1.05, y + 0.02, -8.375), (3.9, 0.045, 0.020), 0.003)
    for x in (1.25, 2.45):
        p.box("hull_dark", at(x, 2.40, -8.405), (0.14, 0.22, 0.020), 0.004)
        p.lathe("steel", at(x, 2.425, -8.375, 0, FACE), [(0, -0.020), (0.045, -0.020), (0.036, -0.008), (0.036, 0.008), (0.045, 0.020), (0, 0.020)], 18)
    p.pipe("gate_grip", [d @ Vector(q) for q in ((0.72, -0.26, 0.006), (0.72, -0.26, 0.070), (0.72, 0.26, 0.070), (0.72, 0.26, 0.006))], 0.015, 0.035, 12)
    p.lathe("steel", at(0.915, 2.42, -8.395), [(0, -0.10), (0.010, -0.09), (0.010, 0.06), (0.026, 0.062), (0.026, 0.074), (0, 0.076)], 12)
    p.pipe("webbing", [(0.915, 2.49, -8.395), (0.93, 2.30, -8.44), (0.90, 2.10, -8.445), (0.925, 1.98, -8.44)], 0.006, 0.05, 6)
    return p


def cells():
    """Two metres of the roof from outside, eave to back: cells in their frames, and it looks the sun in the face."""
    p = Raw("HouseCells")
    out = frame_of((0, LOW, -Z), (0, HIGH - LOW, LEVEL + Z), (0, LEVEL + Z, -(HIGH - LOW)))  # x runs the other way here
    w = out @ at(0, 0, 0.3)
    p.box("hull_plate", w @ at(0, SLOPE / 2, -0.03), (2.0, SLOPE + 0.6, 0.02), 0)
    for k in range(6):
        c = w @ at(0, 0.95 + k * 1.90, 0.0)
        p.box("para_boom", c, (1.94, 1.86, 0.030), 0.004)
        for i in range(2):
            for j in range(2):
                p.box("para_cell", c @ at((i - 0.5) * 0.95, (j - 0.5) * 0.91, 0.016), (0.92, 0.88, 0.004), 0)
    p.box("hull_plate", at(0, HIGH + 0.29, (LEVEL + 8.3) / 2), (2.0, 0.02, 8.3 - LEVEL), 0)
    p.box("gate_hide", at(0, HIGH + 0.305, 5.65), (1.98, 0.02, 5.2), 0.004)
    return p


def porch():
    p = Raw("HousePorch")
    x0, z0, x1, z1 = -9.6, -11.4, 1.6, -8.0
    rects = [(x0 + k * 1.4, z0 + j * 1.55, x0 + (k + 1) * 1.4, min(z0 + (j + 1) * 1.55, -8.3)) for k in range(8) for j in range(2)]
    q = random.Random(8)
    for a, b, c, d in [*rects, (-9.6, -8.3, -7.3, -6.0), (-9.6, -6.0, -7.3, -3.4), (-9.6, -3.4, -7.3, -0.8), (-9.6, -0.8, -7.3, 2.0)]:
        p.box("hull_dark", at((a + c) / 2, -0.010 + q.uniform(-0.001, 0), (b + d) / 2), (c - a - 0.008, 0.020, d - b - 0.008), 0.003)
    p.box("shadow", at((x0 + x1) / 2, -0.03, (z0 + z1) / 2), (x1 - x0 - 0.02, 0.01, z1 - z0), 0)
    p.box("shadow", at(-8.45, -0.03, -3.0), (2.28, 0.01, 10.0), 0)
    bed(p, (x0, 0, z0), (x1, 0, z0), -0.25, -0.02, (0, 0, -1), 1)
    bed(p, (x1, 0, z0), (x1, 0, -8.3), -0.25, -0.02, (1, 0, 0), 2)
    bed(p, (x0, 0, z0), (x0, 0, 2.0), -0.25, -0.02, (-1, 0, 0), 6)
    bed(p, (x0, 0, 2.0), (-7.3, 0, 2.0), -0.25, -0.02, (0, 0, 1), 7)
    p.box("hull_plate", at((x0 + x1) / 2, -0.245, (z0 + z1) / 2), (x1 - x0, 0.010, z1 - z0), 0)
    p.box("hull_plate", at(-8.45, -0.245, -3.15), (2.3, 0.010, 10.3), 0)
    # The post the wire is made fast to.
    m = at(-9.0, 0, -10.2)
    loft(p, "hull_dark", m @ up(), [(0.34, 0.34, 0.03, 0.0), (0.34, 0.34, 0.03, 0.022), (0.20, 0.20, 0.03, 0.03), (0.17, 0.17, 0.03, 0.12), (0.15, 0.15, 0.03, 1.58), (0.13, 0.13, 0.03, 1.60)], n=3)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, m @ at(a * 0.135, 0.022, b * 0.135), 0.013)
    p.lathe("steel", m @ at(0, 1.5, 0), [(0.080, -0.07), (0.108, -0.066), (0.108, 0.066), (0.080, 0.07)], 24)
    # Three stones on a sling, hung by the door for whoever is short of one.
    x, z = 0.95, -10.9
    m = at(x + 0.23, 0, z)
    loft(p, "hull_dark", m @ up(), [(0.32, 0.30, 0.03, 0.0), (0.32, 0.30, 0.03, 0.022), (0.17, 0.17, 0.03, 0.03), (0.14, 0.14, 0.03, 0.10), (0.13, 0.13, 0.03, 1.78), (0.11, 0.11, 0.03, 1.80)], n=3)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, m @ at(a * 0.13, 0.022, b * 0.12), 0.012)
    p.box("steel", at(x - 0.13, 1.68, z), (0.66, 0.070, 0.045), 0.006)
    p.box("steel", aim(Vector((x + 0.17, 1.30, z)), Vector((x - 0.12, 1.66, z))), (0.035, 0.46, 0.030), 0.004)
    p.pipe("gate_grip", [(x - 0.48, 1.67, z), (x - 0.55, 1.67, z), (x - 0.555, 1.80, z), (x - 0.50, 1.86, z)], 0.015, 0.04, 12)
    for s in (-1, 1):
        rows = []
        for y in (1.72, 1.40, 0.95, 0.62, 0.26, 0.17):
            c = Vector((x - 0.27 + s * 0.062, y, z))
            rows.append([c + Vector(q_) for q_ in ((-0.020, 0, -0.152), (0.020, 0, -0.152), (0.020, 0, -0.149), (-0.020, 0, -0.149))])
        skin(p, "webbing", rows)
        skin(p, "webbing", [[Vector((r.x, r.y, 2 * z - r.z)) for r in row] for row in rows])
        for k in range(3):
            p.box("webbing", at(x - 0.27 + s * 0.062, 0.913 - 0.36 * k, z), (0.040, 0.004, 0.300), 0.001)
        p.box("webbing", at(x - 0.27 + s * 0.062, 1.722, z), (0.040, 0.004, 0.300), 0.001)
    for k in range(3):
        cut_stone(p, at(x - 0.27, 1.04 - 0.36 * k, z, 180 * (k % 2)), 60, 40 + k, 7)
    mark(p, at(0.0, 0.0, -8.9) @ up(0, 0, 0, 4), "scuff", 0.6)
    return p


# --- what is carried -------------------------------------------------------------------------------------------------

def cut_stone(p, where, kg, seed, n=11):
    """Sawn out of slag, its corners knocked off by a hundred hands, a hollow in each short end for the fingers, its number in two faces and a plug of lead in its top."""
    wide = (kg / 2800.0) ** (1 / 3)
    size, q, slot = Vector((wide * 1.12, wide * 0.90, wide)), random.Random(seed), p._slot("gate_stone")
    push, knocked = Vector((seed * 2.7, seed * 5.1, seed * 0.9)), [(Vector((sx, sy, sz)), abs(q.gauss(0, 0.5)) ** 1.3) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]

    def spot(u):  # u: on the box from -1 to 1
        c = Vector((u.x * size.x / 2, u.y * size.y / 2, u.z * size.z / 2))
        off = sorted(((1 - abs(u[a])) * size[a] / 2, a) for a in range(3))
        r = 0.0045 + 0.004 * (noise.noise(c * 22 + push) + 0.4)
        for corner, much in knocked:
            r += 0.022 * much * max(0.0, 1 - (u - corner).length / 0.42)
        r = max(r, 0.002)
        a, b = off[0][1], off[1][1]  # rounded along each edge between two faces
        if off[1][0] < r:
            for k in (a, b):
                t = 1 - (off[1][0] if k == a else off[0][0]) / r
                c[k] -= math.copysign(r * (1 - math.sqrt(max(0.0, 1 - t * t))) * 0.9, c[k])
        face = max(range(3), key=lambda k: abs(u[k]))
        if face == 0:  # the hollow
            c.x -= math.copysign(0.012 * math.exp(-((u.z / 0.55) ** 4) - ((u.y - 0.05) / 0.42) ** 4), c.x)
        elif abs(u[face]) > 0.999 and off[1][0] > r:
            c[face] -= math.copysign(0.0011 * (0.5 + noise.noise(Vector((c.x, c.y, c.z)) * 9 + push)), c[face])
        return where @ c
    steps = [-1.0, -0.955, -0.89, *[-0.74 + 1.48 * k / (n - 1) for k in range(n)], 0.89, 0.955, 1.0]
    m = len(steps) - 1
    for axis in range(3):
        for s in (-1, 1):
            grid = []
            for v in steps:
                row = []
                for w in steps:
                    u = [0.0] * 3
                    u[axis], u[(axis + 1) % 3], u[(axis + 2) % 3] = s, w, v
                    row.append(p.bm.verts.new(spot(Vector(u))))
                grid.append(row)
            for j in range(m):
                for i in range(m):
                    f = p.bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]) if s > 0 else (grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]))
                    f.material_index, f.smooth = slot, True
                    p.inward.append((f, f.calc_center_median() * 2 - where.translation))
    for s in (1, -1):
        mark(p, where @ at(0, 0.006, s * size.z / 2, 0 if s > 0 else 180), f"n{kg}", wide * 0.50)
    if kg == 60:
        mark(p, where @ at(size.x * 0.0, -size.y * 0.36, -size.z / 2, 180), "names1", 0.052)
    mark(p, where @ up(size.x * 0.22, size.y / 2, size.z * 0.10, 30), f"lead{kg // 20}", 0.062)
    return size


def stone(kg):
    p = Raw(f"Stone{kg}")
    cut_stone(p, at(), kg, kg, 9)
    return p


def turned(p, mat, rows, n=96, a0=0.0, a1=360.0, up_=1):
    """A line of (radius, z) turned about z from one angle to another."""
    slot, whole = p._slot(mat), abs(a1 - a0) > 359.9
    many = n if whole else n + 1
    vs = [[p.bm.verts.new((r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), z)) for k in range(many)] for r, z in rows]
    mid = Vector((sum(r for r, _ in rows) / len(rows), 0, sum(z for _, z in rows) / len(rows)))
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % many
            f = p.bm.faces.new((a[k], a[j], b[j], b[k]))
            f.material_index, f.smooth = slot, True
    return vs, mid


def arc(p, mat, section, a0, a1, n):
    """A cast segment: a closed section carried round from one angle to the other."""
    rings = []
    for k in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * k / n)
        rings.append([Vector((r * math.cos(t), r * math.sin(t), z)) for r, z in section])
    skin(p, mat, rings)


CASE = [(0.600, 0.000), (0.606, 0.0065), (0.636, 0.0065), (0.647, 0.001), (0.6535, -0.010), (0.655, -0.020), (0.655, -0.112), (0.650, -0.124), (0.640, -0.1305), (0.600, -0.1305)]
CUT = [(0.600, 0.000), (0.606, 0.0065), (0.632, 0.0065), (0.640, 0.001), (0.6425, -0.008), (0.6425, -0.020), (0.612, -0.030), (0.612, -0.100), (0.6425, -0.110), (0.6425, -0.120), (0.636, -0.1305), (0.600, -0.1305)]


def sleeve(k):
    """One of a pair. Its mouth looks along z; its rim, its depth and the width of its mouth are the rules' own."""
    p = Raw(f"Sleeve{k}")
    q = random.Random(70 + k)
    # What is wound, seen when the way has drawn in: turn on turn down the inside of a bowl.
    turns = 12
    p_ = lambda t: (0.584 - 0.536 * t, -0.016 - 0.098 * math.sin(t * math.pi / 2) ** 0.8)
    for i in range(turns):
        a, b = p_(i / turns), p_((i + 1) / turns)
        turned(p, "gate_turns", [a, (a[0] * 0.86 + b[0] * 0.14, a[1] * 0.86 + b[1] * 0.14 + 0.0045), (a[0] * 0.20 + b[0] * 0.80, a[1] * 0.20 + b[1] * 0.80 + 0.0045), (a[0] * 0.10 + b[0] * 0.90, a[1] * 0.10 + b[1] * 0.90)], 44)
        turned(p, "gate_resin", [(a[0] * 0.10 + b[0] * 0.90, a[1] * 0.10 + b[1] * 0.90), b], 44)
    turned(p, "gate_lip", [(0.048, -0.114), (0.046, -0.106), (0.040, -0.104), (0.0004, -0.104)], 36)
    # The lip: the one part meant to be struck.
    turned(p, "gate_lip", [(0.590, -0.020), (0.580, -0.018), (0.5795, 0.004), (0.583, 0.0095), (0.588, 0.0115), (0.595, 0.0115), (0.6000, 0.0085), (0.6015, 0.0)], 96)
    # What the segments are cast round.
    turned(p, "gate_band", [(0.598, 0.0035), (0.634, 0.0035), (0.648, -0.012), (0.648, -0.118), (0.634, -0.128)], 48)
    bands = [90] if k == 1 else [85, 95]
    for i in range(12):
        a0, a1 = i * 30 - 15 + 0.22, i * 30 + 15 - 0.22
        mat = "gate_enamel_new" if k == 2 and i == 4 else "gate_enamel"
        if i in (0, 6):  # let in, for a hand
            for x0, x1, sec, n in ((a0, a0 + 2.0, CASE, 1), (a0 + 2.0, a1 - 2.0, CUT, 8), (a1 - 2.0, a1, CASE, 1)):
                arc(p, mat, sec, x0, x1, n)
        elif i == 3:
            cuts, last = [], a0
            for b in bands:
                cuts += [(last, b - 2.2, mat), (b - 2.2, b + 2.2, "gate_band")]
                last = b + 2.2
            for x0, x1, m in [*cuts, (last, a1, mat)]:
                arc(p, m, CASE, x0, x1, max(1, round((x1 - x0) / 3.4)))
        else:
            arc(p, mat, CASE, a0, a1, 8)
        # A clasp over each joint, and two screws in it.
        t = math.radians(i * 30 + 15)
        w = frame_of((0.6555 * math.cos(t), 0.6555 * math.sin(t), -0.064), (0, 0, 1), (math.cos(t), math.sin(t), 0))
        shell(p, "gate_frame", w @ at(0, 0, 0.0015), (0.052, 0.088, 0.009), 0.010, 0.0025)
        for y in (-0.028, 0.028):
            dot(p, w @ at(0, y, 0.006), 0.006)
    # The grips: red, and let in under the rim, so that it can lie on its side.
    for s in (0, 180):
        rings = []
        for i in range(15):
            t = math.radians(s - 13 + 26 * i / 14)
            fat = 0.0115 + 0.0015 * math.sin(i / 14 * math.pi)
            c, o = Vector((0.6575 * math.cos(t), 0.6575 * math.sin(t), -0.065)), Vector((math.cos(t), math.sin(t), 0))
            rings.append([c + o * math.cos(h * math.tau / 10) * fat + Vector((0, 0, 1)) * math.sin(h * math.tau / 10) * fat * 1.5 for h in range(10)])
        skin(p, "gate_grip", rings)
    # Its back: a pan, four shoes that take hold of steel, and what one ought to know.
    turned(p, "gate_plate", [(0.602, -0.1285), (0.585, -0.1325), (0.40, -0.1325), (0.385, -0.1285), (0.17, -0.1285), (0.155, -0.1325), (0.0004, -0.1325)], 60)
    for i in range(4):
        t = math.radians(45 + 90 * i)
        w = frame_of((0.495 * math.cos(t), 0.495 * math.sin(t), -0.1325), (-math.sin(t), math.cos(t), 0), (0, 0, -1))
        shell(p, "gate_shoe", w @ at(0, 0, 0.0035), (0.115, 0.215, 0.0080), 0.022, 0.003)
        for y in (-0.085, 0.085):
            dot(p, w @ at(0, y, 0.0075), 0.006)
    for i in range(4):
        t = math.radians(90 * i)
        w = frame_of((0.275 * math.cos(t), 0.275 * math.sin(t), -0.1285), (-math.sin(t), math.cos(t), 0), (0, 0, -1))
        shell(p, "gate_plate", w @ at(0, 0, 0.0015), (0.20, 0.040, 0.006), 0.012, 0.002)
    b = at(0, 0, -0.1325, 180)
    mark(p, b @ at(0.004, 0.003, 0), f"back{k}", 0.105)
    mark(p, b @ at(0, 0.49, 0), f"side{k}", 0.085)
    mark(p, b @ at(0, -0.49, 0), "set", 0.034)
    # On its face: its number, and what a hundred years of pushing things in crooked did to the foot of it.
    for t, n, h, r in ((112, f"side{k}", 0.026, 0.622), (263, "nick1", 0.034, 0.6185), (283, "nick2", 0.034, 0.6185), (241, "nick3", 0.030, 0.620), (305, "nick3", 0.030, 0.620), (182 + 9 * k, "nick3", 0.026, 0.622)):
        o = Vector((math.cos(math.radians(t)), math.sin(math.radians(t)), 0))
        mark(p, frame_of(o * r + Vector((0, 0, 0.0065)), -o if n[0] == "n" else o, (0, 0, 1)), n, h, 0, 0.0012, n[0] == "n")
    # What its feet turn on.
    for s in (-1, 1):
        x = s * 0.34
        loft(p, "gate_frame", at(x, 0, -0.06) @ up(0, -0.622, 0), [(0.060, 0.060, 0.012, 0.0), (0.066, 0.070, 0.012, 0.012), (0.090, 0.090, 0.012, 0.052), (0.100, 0.092, 0.012, 0.075)], n=3)
    # Nothing that is seen: how much room it took when it was plain, for all that goes by that.
    for z in (-0.37, 0.25):
        for s in (-1, 1):
            c = Vector((s * 0.67, s * 0.67, z))
            f = p.bm.faces.new([p.bm.verts.new(c - Vector(o) * s) for o in ((0, 0, 0), (0.0002, 0, 0), (0, 0.0002, 0))])
            f.material_index = p._slot("shadow")
            p.inward.append((f, c + Vector((0, 0, 1))))
    q.random()
    return p


def sleeve_foot():
    """Drawn from where it turns: along z to stand it up, or a quarter round to lie under the rim."""
    p = Raw("SleeveFoot")
    n = [(-0.31, 0.030, 0.026), (-0.295, 0.042, 0.040), (-0.05, 0.046, 0.046), (0.05, 0.046, 0.046), (0.295, 0.042, 0.040), (0.31, 0.030, 0.026)]
    loft(p, "gate_frame", at(0, 0.002, 0), [(w, h - 0.004, 0.006, z, 0, (0.046 - h) / -2) for z, w, h in n], n=2)
    for z in (-0.25, 0.25):
        shell(p, "gate_shoe", up(0, -0.0215, z), (0.052, 0.085, 0.007), 0.010, 0.002)
    p.lathe("gate_lip", at(0, 0.0230, 0), [(0.026, -0.002), (0.026, 0.004), (0.0, 0.004)], 18)
    return p


# --- all of it -----------------------------------------------------------------------------------------------------------

def stands():
    """What is set down more than once, or not drawn where it is: place and turn."""
    out = {"HouseLow": [], "HouseSplit": [], "HouseOpen": [], "HouseBay": [], "HouseBayB": [], "HouseBayC": [], "HouseSkin": []}
    lined = [side(1, z) for z in (-7, -5, -3, -1, 1, 3, 5, 7)] + [side(-1, z) for z in (-7, -5, -3, -1, 1, 3, 5, 7)] + [at(x, 0, -8) for x in (-6, -4, -2, 2, 4, 6)] + [at(x, 0, 8, 180) for x in (-6, -4, -2, 0, 2, 4, 6)]
    for k, w in enumerate(lined):
        out["HouseOpen" if k in (11, 21) else "HouseSplit" if k in (2, 6, 9, 13, 18, 24, 27) else "HouseLow"].append(w)
    for k, w in enumerate([side(1, z) for z in (-7, -5, -3, -1, 1, 3, 5, 7)] + [side(-1, z) for z in (-7, -5, -3, -1, 1, 3, 5, 7)] + [at(x, 0, -8) for x in (-6, -4, -2, 0, 2, 4, 6)]):
        out["HouseBayB" if k in (2, 11, 20) else "HouseBayC" if k in (4, 9, 14, 17) else "HouseBay"].append(w)
    seven = [at(x) for x in (-6, -4, -2, 0, 2, 4, 6)]
    for n in ("HouseRoof", "HouseCrown", "HouseGallery", "HouseUnder", "HouseCells"):
        out[n] = seven
    out["HouseOver"] = [at(x, 0, 8, 180) for x in (-6, -4, -2, 0, 2, 4, 6)]
    o = X + 0.3
    out["HouseSkin"] = [at(s * o, 0, z, 90 * s) for s in (-1, 1) for z in (-7, -5, -3, -1, 1, 3, 5, 7)] + [at(x, 0, -8.3, 180) for x in (-6, -4, -2, 2, 4, 6)]
    out["HouseReed"] = [at(PIVOT[0], 0.125, PIVOT[1])]
    out["HouseLever"] = [at(-5.2, 1.05, 7.85)]
    out["Sleeve1"], out["Sleeve2"] = [at(-2.2, 0.67, -1.6, 180)], [at(-0.4, 0.67, 5.4, 180)]
    out["SleeveFoot"] = [at(x + s * 0.34, 0.025, z + 0.06) for x, z in PANS for s in (-1, 1)]
    out["Stone20"] = [at(5.9, 0.5865, z, -90 + a) for z, a in ((-5.6, 5), (-5.1, -8))]
    out["Stone40"] = [at(5.9, 0.609, z, -90 + a) for z, a in ((-4.4, -3), (-3.8, 6))]
    out["Stone60"] = [at(5.9, 0.625, z, -90 + a) for z, a in ((-3.0, 4), (-2.2, -5))]
    return out


THINGS = ("Sleeve1", "Sleeve2", "SleeveFoot", "Stone20", "Stone40", "Stone60")
OUT = ("HouseShell", "HouseSkin", "HouseCells", "HousePorch")


def eyes():
    """Where a head can be: over the floor, up in the hall on the way out of a hoop, in the pen, on the gallery, in the door."""
    out = [(x, y, z) for x in (-6.2, -3.6, -1, 1.6, 4.2, 6.2) for y in (0.3, 1.1, 1.8) for z in (-7.3, -5.4, -3.4, -1.4, 0.4, 1.5)]
    out += [(x, y, z) for x in (-5, 0, 5) for y in (4, 7, 10) for z in (-6.5, -3, 1)]
    out += [(x, y, z) for x in (-6.2, -3, 0, 3, 6.2) for y in (0.3, 1.1, 1.8) for z in (2.7, 4.2, 5.8, 7.3)]
    out += [(x, y, z) for x in (-6.2, -3.5, -1, 1, 3.5, 6.2) for y in (5.4, 6.2, 8.5, 11.5) for z in (2.4, 4, 5.6, 7.3)]
    out += [(0, 1.1, -8.6), (-0.6, 1.1, -10), (0.6, 0.4, -9.2)]
    return [(x, -z, y) for x, y, z in out]


def looks():
    """And from outside: on the porch and along the strip, from the wire, from the ring, and from under."""
    out = [(x, y, z) for x in (-9.2, -7, -4.5, -2, 0, 1.3) for y in (0.4, 1.1, 1.8) for z in (-11.8, -10.4, -9)] + [(-8.4, y, z) for y in (0.4, 1.7) for z in (-7, -4, -1, 1.7)]
    out += [(x, y, z) for x in (-34, -12, 12, 34) for y in (-14, 3, 24) for z in (-34, -6, 14, 60)] + [(0, y, z) for y in (-16, 6, 28) for z in (-30, 45)] + [(0, 1.2, -6), (0.5, 1.6, -7.4), (0, 40, 0), (4, 3, -12), (2.6, 0.8, -10.6)]
    return [(x, -z, y) for x, y, z in out]


def behind(name, mat, n, c):
    """Is this the back of something that is laid down, or hung, with its back to what nobody gets behind? n: the way it faces, c: where it is; both in
    Blender's axes. `only_seen` keeps these, because a ray through a joint finds them."""
    if name in ("HouseFloor", "HouseGallery"):
        return n.z < -0.9 and mat in ("gate_deck", "gate_kick")
    if name == "HousePorch":
        return n.z < -0.9 and mat in ("hull_dark", "shadow") and c.z > -0.04 or n.z > 0.9 and mat == "hull_plate"
    if name == "HouseShell":
        return n.z > 0.9 and mat == "hull_plate" and c.z < 0 or mat == "gate_hide" and (abs(n.x) > 0.9 and abs(c.x) > 7.0 and abs(c.y) < 7.1 and n.x * c.x < 0 or abs(n.y) > 0.9 and abs(c.y) > 8.1 and abs(c.x) < 6.9 and n.y * c.y < 0)
    if name == "HouseCells":
        return n.z < -0.6
    return name == "HouseSkin" and mat == "gate_hide" and n.y > 0.9


def backs(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    names = [m.name for m in ob.data.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if behind(ob.name, names[f.material_index], f.normal, f.calc_center_median())], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def draw():
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/weigh_house.json").read_text()).items()})
    made = [low(), split(), opened(), high("HouseBay"), high("HouseBayB", 1), high("HouseBayC", 2), tops(), over(), roof("HouseRoof", ROOF, SLOPE), roof("HouseCrown", CROWN, Z - LEVEL),
            floor(), gallery(), under(), front(), bars(), gate(), bolt(), lever(), rack(), reed(), foot(), rail(), window(), seat(), door(), lamps(),
            skins(), skin_panel(), cells(), porch(), sleeve(1), sleeve(2), sleeve_foot(), stone(20), stone(40), stone(60)]
    obs = [p.done() for p in made]
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
        backs(ob)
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
    bpy.context.view_layer.update()
    return obs, copies, where


def main(out, quick=False):
    obs, copies, where = draw()
    fit.settle_marks(obs, copies)
    if not quick:
        moves = {"HouseGate", "HouseLever", "HouseReed", *THINGS}
        inner, outer = [o for o in obs if o.name not in moves and o.name not in OUT], [o for o in obs if o.name in OUT]
        still = [o for o in copies if o.name.split("Copy")[0] not in moves]
        only_seen(inner, eyes(), also=[*outer, *still])
        only_seen(outer, looks(), also=[*inner, *still])
        for ob in (o for o in obs if o.name.startswith("Sleeve")):
            only_seen([ob], [*round_about(ob, 90), *round_about(ob, 20)], keep=("strip", "shadow"))
    total = 0
    for ob in obs:
        n = sum(len(f.vertices) - 2 for f in ob.data.polygons)
        many = max(1, len(where.get(ob.name, [])))
        total += n * many * (ob.name not in THINGS)
        print(f"{ob.name}: {n} triangles x {many}; wrote", flush=True)
    print(f"the house as placed: {total} triangles; wrote", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    s["lane"], s["airy"], s["reach"], s["bright"] = [0.0, 4.0], 1, 20.0, 0.24
    s["outside"], s["sun"] = OUTSIDE, SUN
    s["passing"] = json.dumps({"floor": ["Sleeve", "Stone"], "gear": ["Sleeve", "Stone"], "wall": ["Sleeve", "Stone", "HouseRack"], "things": ["House"]})  # what is carried off leaves no shade behind
    s["lit"] = json.dumps([[*(round(v, 4) for v in (*e[0], *e[1])), round(e[2], 3), *e[3:]] for e in fit.LIT])
    s["stands"] = json.dumps({n: [[round(v, 4) for v in (*q.translation, *(c for r in range(3) for c in q.col[r].to_3d()))] for q in places] for n, places in where.items() if n not in THINGS})
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
