"""The tender on her mooring line, what is aboard her, and as much more of the ship as is seen from out there.

blender --background --factory-startup --python tools/blender/tender.py -- <out.glb>
DrayHull and DrayInside are only what is bumped into: dray.py draws what is seen of her. They lie as she does: x runs outward from the ship, y up, z towards her nose, and the middle of the
floor of her hold is 0. RoofFar is drawn as the ship's own plates are, facing +z. BowFar and HouseFar stand as they are put.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bolt_head, flame, girder, loft, moved, octagon, pierced, pod, rounded, soften, wear_rims  # noqa: E402
from rock_side import moulded, rect  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

UP = -90
X, LOW, TOP = 3.07, -0.57, 3.67  # the box she is built round, outside its skin
HATCH = (1.30, 1.70, 2.30, 0.36)  # where along her, how wide, how high, its corners
PANE = (6.2, 1.62, 1.50, 0.74, 0.26)  # the cabin's window: along, up, wide, high, corners
DOOR = (1.24, 1.98, 0.22)
KEEP |= {"RoofFar0": 0.7, "RoofFar1": 0.7, "RoofFar2": 0.7, "RoofTrunk": 0.8, "RoofTanks": 0.8, "RoofWell": 0.8, "BowFar": 0.8, "HouseFar": 0.8, "Pallet": 0.6, "Ticker": 0.75}


def hatch_hole(grow=0.0):
    z, w, h, c = HATCH
    return moved(rounded(w + grow * 2, h + grow * 2, c + grow, 7), z, h / 2)


def pane_hole(grow=0.0):
    z, y, w, h, c = PANE
    return moved(rounded(w + grow * 2, h + grow * 2, c + grow, 7), z, y)


def left(z=0.0, y=0.0, out=0.0):  # her side that faces the ship: x runs to her nose, z out
    return at(-X - out, y, z, -90)


def right(z=0.0, y=0.0, out=0.0):  # the other: x runs to her tail
    return at(X + out, y, z, 90)


SPLIT = (-6.05, 4.22)  # where the frame that held the load begins and ends: behind it the plant's room, before it the pod


def tube(p, w, y0, y1, r, z0, z1, shut=True, n=4):
    """A body with round corners, open at both ends. Not `shut`: its flat on the hatch's side is left out."""
    x, slot, line = w / 2 - r, p._slot("hull"), []
    for cx, cy, a in ((-x, y1 - r, 180), (x, y1 - r, 90), (x, y0 + r, 0), (-x, y0 + r, -90)):
        line += [(cx + r * math.cos(math.radians(a - 90 * k / n)), cy + r * math.sin(math.radians(a - 90 * k / n))) for k in range(n + 1)]
    a, b = ([p.bm.verts.new((u, v, z)) for u, v in line] for z in (z0, z1))
    for k in range(len(line) if shut else len(line) - 1):
        i = (k + 1) % len(line)
        p.bm.faces.new((a[k], b[k], b[i], a[i])).material_index = slot


def hull():
    """What hands and feet find of her outside, and nothing more: dray.py draws what is seen."""
    p, soft, (a, b) = Piece("DrayHull"), 0.05, SPLIT
    tube(p, X * 2 + soft * 2, LOW - soft, TOP + soft, 0.62, a, b, False)
    tube(p, 6.16, -0.46, 3.16, 0.90, b, 8.6, False)
    tube(p, 4.78, -0.39, 2.99, 0.50, -9.75, a)
    pierced(p, "hull", left(0, 0, -0.04), rect(a, b, LOW + 0.5, TOP - 0.5), [hatch_hole()], 0.18, 0)
    pierced(p, "hull", left(0, 0, -0.06), rect(b, 8.6, 0.4, 2.3), [pane_hole()], 0.14, 0)
    z, w, h, c = HATCH
    pierced(p, "hull", left(0, 0, 0.09), moved(rounded(w + 0.44, h + 0.44, c + 0.2, 4), z, h / 2), [hatch_hole(0.03)], 0.10, 0)
    for z, w, y0, y1 in ((b, 6.1, -0.40, 3.10), (a, 4.7, -0.35, 2.95)):
        pierced(p, "hull", at(0, 0, z), rect(-X, X, LOW, TOP), [rect(-w / 2, w / 2, y0, y1)], 0.03, 0)
    p.box("hull", at(0, 1.3, -9.74), (4.7, 3.3, 0.04), 0)
    loft(p, "hull", at(), [(6.16 - 3.12 * e, 3.62 - 0.58 * e, 0.90 + 0.60 * e, 8.6 + 3.0 * s, 0, 1.35) for e, s in ((0, 0), (0.08, 0.39), (0.29, 0.71), (0.62, 0.92), (1, 1))], n=5)
    p.lathe("hull", at(0, 1.35, 11.55, 0, FACE), [(0, 0), (1.54, 0), (1.42, 0.5), (1.42, 0.74), (1.0, 0.74), (1.0, 0.3), (0, 0.4)], 14)
    for x, z0, z1 in ((1.45, -6.8, 5.5), (-1.45, -6.8, -0.25), (-1.45, 0.25, 5.5)):
        p.lathe("hull", at(x, LOW - 0.98, 0, 0, FACE), [(0, z0), (0.45, z0 + 0.1), (0.73, z0 + 0.5), (0.73, z1 - 0.5), (0.45, z1 - 0.1), (0, z1)], 11)
    for s in (-1, 1):
        p.box("hull", at(s * 1.75, TOP + 0.95, -5.9, 90, 0, 0) @ at(0, 0, 0, 0, 14 * s + (9 if s > 0 else 0)), (5.6, 1.5, 0.08), 0)
        for y in (0.50, 2.18):
            p.lathe("hull", at(s * 1.42, y, -10.85), [(0, -0.6), (0.42, -0.42), (0.6, 0), (0.42, 0.42), (0, 0.6)], 9)
            p.tube("hull", (s * 2.1, y, -9.74), (s * 0.7, 1.45 + (y - 1.3) * 0.8, -12.75), 0.06, 6)
        for z, x in ((7.98, 3.2), (-8.1, 2.85)):
            p.box("hull", at(s * x, 2.2, z), (0.26, 0.42, 0.42), 0)
    p.lathe("hull", at(0, 1.45, -12.75, 180, FACE), [(0, -0.9), (0.42, -0.5), (1.0, -0.07), (1.0, 0.07), (0.42, 0.1), (0.22, 0.45), (0.72, 1.36), (1.2, 2.36), (1.36, 2.95), (1.2, 2.4), (0, 0.6)], 14)
    girder(p, "hull", (-X - 0.20, 3.02, -0.18), (-X - 0.22, 3.05, -3.62), 0.10, 0.16, 0.02, 0)
    p.box("hull", at(-X - 0.18, 2.65, -0.28), (0.20, 1.0, 0.18), 0)
    p.box("hull", left(HATCH[0], -0.40, 0.25), (0.75, 0.5, 0.3), 0)  # what the line is fast to
    return p.done()


def inside():
    """And of the inside of her."""
    p, w = Piece("DrayInside"), 2.84
    p.box("hull", at(0, -0.20, -0.65), (5.86, 0.40, 17.9), 0)
    p.box("hull", at(0, 3.44, -0.9), (5.7, 0.20, 10.2), 0)
    p.box("hull", at(0, 2.60, 6.3), (5.7, 0.12, 4.1), 0)
    p.box("hull", at(w + 0.05, 1.7, 1.15), (0.10, 3.5, 14.4), 0)
    pierced(p, "hull", at(-w - 0.05, 0, 0, -90), rect(-6.0, 8.36, 0, 3.5), [hatch_hole(0.01), pane_hole(0.01)], 0.10, 0)
    p.box("hull", at(0, 1.3, 8.36), (5.8, 2.7, 0.10), 0)
    d, h, c = DOOR
    for z, deep in ((-6.0, 0.24), (4.20, 0.18)):
        way = moved(rounded(d, h, c, 5), 0, h / 2)
        pierced(p, "hull", at(0, 0, z), rect(-2.95, 2.95, -0.02, 3.52), [way], deep, 0.03)
        for s in (-1, 1):  # what stands out round it is what a small droid gets hold of, coming over a load
            moulded(p, "hull", at(0, 0, z + s * (deep / 2 + 0.02)), moved(rounded(d + 0.34, h + 0.19, c + 0.12, 6), 0, (h + 0.19) / 2 - 0.02), 0.07, [way], 0.02)
    for s, ends in ((1, (-5.6, 3.9)), (-1, (-5.6, -1.75))):  # the rails along her sides, and the net on the one of them
        for y in (0.95, 1.95):
            p.pipe("hull", [(s * w, y, ends[0]), (s * 2.60, y, ends[0]), (s * 2.60, y, ends[1]), (s * w, y, ends[1])], 0.026, 0.06, 8)
    for y in (0.03, 2.62):  # the tracks the hatch runs in, and its gear
        p.box("hull", at(-2.86, y, 0.65), (0.17, 0.09, 3.80), 0)
    p.box("hull", at(-2.80, 1.2, 2.65), (0.20, 0.40, 0.30), 0)
    p.box("hull", at(1.86, 0.80, -5.78), (0.24, 1.1, 0.22), 0)
    p.box("hull", at(-1.80, 0.98, -5.80), (0.50, 0.42, 0.18), 0)
    p.box("hull", at(1.80, 1.52, 4.05), (0.36, 0.48, 0.14), 0)
    # The blocks round the plant, and what carries its heat off.
    for s in (-1, 1):
        p.box("hull", at(s * 1.81, 1.3, -7.7), (0.20, 2.7, 3.3), 0)
        p.pipe("hull", [(s * 0.17, 0.42, -8.45), (s * 0.17, 0.42, -8.86), (s * 0.62, 0.42, -8.95), (s * 0.62, 1.72, -8.95), (s * 1.24, 1.98, -8.95), (s * 1.24, 2.5, -8.95)], 0.075, 0.16, 8)
    p.box("hull", at(0, 1.3, -9.26), (3.8, 2.7, 0.20), 0)
    p.box("hull", at(0, 2.56, -7.7), (3.9, 0.12, 3.4), 0)

    def along(rows, turns=10, reach=2.66):
        """The same section carried round the bend of the console, from wall to wall: (deep, high, in, up)."""
        deep, high, into, y = rows
        loft(p, "hull", at(0, 0, 0, 90), [(deep, high, 0.03, x, -(8.28 - 0.34 * (x / reach) ** 2 - 0.10 * (x / reach) ** 6 - into), y) for x in (-reach + 2 * reach * k / turns for k in range(turns + 1))], n=1)
    for rows in ((0.36, 0.84, 0.18, 0.42), (0.78, 0.13, 0.40, 0.90), (0.34, 0.24, 0.20, 1.08), (0.20, 0.24, 0.12, 1.30), (0.12, 0.56, 0.08, 1.70), (0.33, 0.08, 0.17, 1.98)):
        along(rows)
    for s in (-1, 1):
        p.box("hull", at(s * 2.80, 1.01, 7.94), (0.14, 2.02, 1.10), 0)
        x = s * 0.72  # where the two of them stood
        p.box("hull", at(x, 0.01, 6.80), (0.40, 0.02, 0.40), 0)
        girder(p, "hull", (x, 0.02, 6.78), (x, 0.70, 6.82), 0.20, 0.06, 0.01, 0)
        p.box("hull", at(x, 0, 6.95, 0, -8) @ at(0, 1.12, -0.03), (0.46, 0.86, 0.13), 0)
    p.box("hull", at(2.47, 0.26, 6.05), (0.72, 0.53, 2.06), 0)
    p.box("hull", at(2.60, 0.66, 5.19), (0.60, 0.26, 0.26), 0)
    p.box("hull", at(-2.80, 1.55, 4.80), (0.24, 0.86, 0.74), 0)
    p.box("hull", at(-2.75, 0.60, 4.80), (0.22, 0.80, 0.56), 0)
    return p.done()


def plant_seat():
    """What the plant stands in: a ring let into the floor with three jaws on it, and a post beside it for whoever minds it. It faces +z."""
    p = Piece("PlantSeat")
    p.lathe("iron", at(), [(0, 0), (0.66, 0), (0.66, 0.018), (0.652, 0.024), (0.50, 0.026), (0.485, 0.034), (0.475, 0.112), (0.465, 0.121), (0.43, 0.125), (0.0, 0.125)], 60)
    for k in range(12):  # webs in the corner of the casting, and between them the bolts that go down into her floor
        web = at(0, 0, 0, k * 30 + 15)
        p.slab("iron", web @ at(0, 0, 0, 90), [(-0.63, 0.022), (-0.47, 0.022), (-0.47, 0.112), (-0.50, 0.108)], 0.012, 0.003)
        b = at(0, 0, 0, k * 30) @ at(0, 0.0, 0.575)
        p.lathe("steel", b, [(0, 0.024), (0.034, 0.024), (0.034, 0.029), (0, 0.029)], 20)
        bolt_head(p, b @ at(0, 0.029, 0), 0.020, "steel", 6)
    for k in range(3):  # three clamps of steel plate, each two cheeks with a tongue between them and the bolt that draws it down
        q = at(0, 0, 0, k * 120 + 60)
        p.box("steel", q @ at(0, 0.031, 0.545), (0.15, 0.014, 0.19), 0.003)
        for s in (-1, 1):
            p.slab("steel", q @ at(s * 0.036, 0, 0, 90), soften([(-0.625, 0.036), (-0.475, 0.036), (-0.455, 0.20), (-0.475, 0.285), (-0.535, 0.285), (-0.60, 0.16)], 0.014, 2), 0.012, 0.002)
        p.slab("steel", q @ at(0, 0, 0, 90), soften([(-0.585, 0.215), (-0.50, 0.225), (-0.385, 0.108), (-0.345, 0.104), (-0.345, 0.126), (-0.375, 0.135), (-0.47, 0.262), (-0.585, 0.247)], 0.008, 2), 0.052, 0.003)
        p.lathe("steel", q @ at(0, 0.238, 0.500, 0, 0, 90), [(0, -0.056), (0.013, -0.056), (0.013, 0.056), (0, 0.056)], 14)
        p.lathe("steel", q @ at(0, 0.0, 0.566), [(0, 0.03), (0.0095, 0.03), (0.0095, 0.292), (0, 0.292)], 12)
        bolt_head(p, q @ at(0, 0.247, 0.566), 0.019, "steel", 6)
    # The post, and the thick lead that joins the two under a plate.
    p.box("iron", at(0.68, 0.035, 0), (0.42, 0.07, 0.30), 0.02)
    # It is the end of a rib of the ship herself: deep at its foot, running back along the floor to the wall.
    loft(p, "hull", at(0.72, 0.0, 0.0, 0, UP), [(0.47, 1.16, 0.10, 0.0, 0, 0.460), (0.46, 1.14, 0.10, 0.06, 0, 0.455), (0.45, 0.98, 0.10, 0.20, 0, 0.375), (0.44, 0.70, 0.10, 0.38, 0, 0.235), (0.43, 0.46, 0.10, 0.56, 0, 0.115),
                                               (0.42, 0.32, 0.09, 0.74, 0, 0.045), (0.41, 0.26, 0.09, 0.92, 0, 0.015), (0.40, 0.24, 0.09, 1.08, 0, 0.010), (0.37, 0.19, 0.08, 1.16, 0, 0.025), (0.28, 0.10, 0.04, 1.19, 0, 0.04)], n=9)
    for y, back in ((0.30, 0.80), (0.16, 0.98)):
        pod(p, "iron", at(0.72, y, -0.10 - back * 0.5, 90), (0.10, 0.05, 0.236), 0.02, 0.01, 0.004, 3, 3)
    pod(p, "liner_dark", at(0.72, 0.66, 0.108), (0.26, 0.40, 0.040), 0.05, 0.014, 0.003, 4, 3)
    pod(p, "shell_dark", at(0.72, 0.99, 0.115), (0.30, 0.26, 0.05), 0.04, 0.018, 0.004, 4, 3)
    p.pipe("rubber", [(0.72, 0.10, -0.90), (0.72, 0.10, -1.45)], 0.055, 0.12, 16)
    wear_rims(p, 0.007, 0.006)
    return lean(p)


def switch():
    """A handle that is thrown up or down. It turns about x at its foot."""
    p = Piece("SeatSwitch")
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.055), (0.030, -0.055), (0.030, 0.055), (0, 0.055)], 16)
    p.pipe("steel", [(0, 0, 0.01), (0, 0, 0.13)], 0.012, 0.02, 10)
    p.lathe("red", at(0, 0, 0.13, 0, FACE), [(0, -0.03), (0.018, -0.03), (0.026, 0.0), (0.026, 0.05), (0.016, 0.065), (0, 0.066)], 16)
    return lean(p)


def ticker():
    """The plant itself: a squat drum that has been warm for a century, ribbed all round to lose its heat, with two pistons beside it that
    touch nothing, and three hoops to take hold of."""
    p = Piece("Ticker")
    p.lathe("motor", at(), [(0, 0), (0.33, 0), (0.35, 0.02), (0.35, 0.10), (0.27, 0.13), (0.27, 0.62), (0.34, 0.65), (0.34, 0.71), (0.24, 0.76), (0, 0.76)], 44)
    for k in range(12):  # what holds the lid of its case on
        a = (k + 0.5) * math.tau / 12
        bolt_head(p, at(0.292 * math.cos(a), 0.735, 0.292 * math.sin(a)), 0.010, "steel", 6)
    rib = [(0.255, 0.105), (0.318, 0.115), (0.350, 0.20), (0.366, 0.33), (0.362, 0.45), (0.338, 0.56), (0.300, 0.635), (0.255, 0.655)]
    for k in range(40):
        p.slab("shell_dark", at(0, 0, 0, k * 9) @ at(0.005, 0, 0, -90) @ at(0, 0, 0), soften([(a, b) for a, b in rib], 0.012, 2), 0.010, 0.002)
    p.lathe("frame", at(), [(0, 0.74), (0.225, 0.74), (0.235, 0.755), (0.235, 0.80), (0.205, 0.83), (0.205, 0.87), (0.17, 0.89), (0, 0.89)], 40)
    for k in range(9):
        a = k * math.tau / 9
        bolt_head(p, at(0.219 * math.cos(a), 0.812, 0.219 * math.sin(a)), 0.012, "steel", 8)
    flame(p, at(0, 0.67, 0.335), 0.05)
    for s in (-1, 1):  # the pistons, in their bottles
        q = at(s * 0.12, 0.88, 0)
        p.lathe("steel", q, [(0, -0.02), (0.085, -0.02), (0.085, 0.03), (0.060, 0.05), (0.060, 0.11), (0.075, 0.13), (0.075, 0.24), (0.050, 0.275), (0, 0.28)], 26)
        for k in range(6):
            a = k * math.tau / 6
            bolt_head(p, q @ at(0.072 * math.cos(a), 0.03, 0.072 * math.sin(a)), 0.008, "steel", 6)
    p.pipe("copper", [(-0.12, 1.15, 0), (-0.12, 1.21, 0), (0.12, 1.21, 0), (0.12, 1.15, 0)], 0.016, 0.05, 12)
    for k in range(3):
        q = at(0, 0, 0, k * 120)
        p.pipe("red", [q @ shapes.Vector(v) for v in ((-0.17, 0.68, 0.30), (-0.17, 0.72, 0.42), (0.17, 0.72, 0.42), (0.17, 0.68, 0.30))], 0.017, 0.05, 12)
        girder(p, "frame", q @ shapes.Vector((0, 0.06, 0.345)), q @ shapes.Vector((0, 0.68, 0.345)), 0.06, 0.05, 0.012, 0.005)
    wear_rims(p, 0.005, 0.004)
    return lean(p)


def pallet():
    """Metal as it went out: cast pigs, each wide below and narrow above, laid head to tail and chained down on a sledge."""
    p, r = Piece("Pallet"), random.Random(8)
    for x in (-0.42, 0.0, 0.42):
        girder(p, "frame", (x, 0.055, -0.56), (x, 0.055, 0.56), 0.12, 0.10, 0.02, 0.008)
    for z in (-0.40, 0.0, 0.40):
        p.box("iron", at(0, 0.118, z), (1.12, 0.035, 0.14), 0.01)
    for j in range(3):  # each layer across the one below
        turn, n = (0, 90)[j % 2], 6
        for k in range(n):
            if j == 2 and k == 1:  # gone from the top, and its neighbour slewed into the room
                continue
            loose = j == 2 and k == 0
            q = at(0, 0.225 + j * 0.172, 0, turn) @ at(-0.46 + k * 0.184 + r.uniform(-0.006, 0.006) + (0.07 if loose else 0), 0, r.uniform(-0.05, 0.05) - (0.16 if loose else 0), 9 if loose else r.uniform(-1.6, 1.6), 0, 180 * (k % 2))
            p.slab("steel" if r.random() < 0.8 else "iron", q, soften([(-0.106, -0.080), (0.106, -0.080), (0.068, 0.080), (-0.068, 0.080)], 0.022, 3), 1.05, 0.024)
            for z in (-0.36, 0.36):  # the notch it was lifted by
                p.box("shadow", q @ at(0, 0.079, z), (0.07, 0.006, 0.05), 0.002)
    for a, b in (((-0.575, 0.06, 0.30), (-0.575, 0.668, 0.30)), ((0.575, 0.06, 0.30), (0.575, 0.668, 0.30)), ((-0.575, 0.668, 0.30), (0.575, 0.668, 0.30))):
        girder(p, "rubber", a, b, 0.012 if a[0] == b[0] else 0.055, 0.055 if a[0] == b[0] else 0.012, 0.003, 0.002)
    pod(p, "steel", at(0.30, 0.674, 0.30, 0, UP), (0.12, 0.09, 0.03), 0.015, 0.01, 0.002, 3, 2)
    # The other band was cut, and sprang.
    for s, path in ((-1, ((0.575, 0.06), (0.60, 0.26), (0.66, 0.44), (0.76, 0.56), (0.86, 0.58))), (1, ((0.575, 0.06), (0.59, 0.34), (0.60, 0.56), (0.53, 0.72), (0.40, 0.80), (0.27, 0.79)))):
        for a, b in zip(path, path[1:]):  # flat to the way it bends, all along
            run, rise = b[0] - a[0], b[1] - a[1]
            p.box("rubber", at(s * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -0.30 + 0.01 * s, 0, 0, s * math.degrees(math.atan2(rise, run))), (math.hypot(run, rise) + 0.012, 0.012, 0.075), 0.003)
    wear_rims(p, 0.006, 0.004)
    return lean(p)


def bollard():
    """Two stout posts on one foot, and the last turns of the line round them."""
    p, r = Piece("Bollard"), random.Random(3)
    moulded(p, "iron", at(0, 0.04, 0, 0, UP), octagon(0.62, 1.10, 0.14, 0.04), 0.09, (), 0.02)
    for s in (-1, 1):
        p.lathe("frame", at(0, 0, s * 0.27), [(0, 0.05), (0.19, 0.05), (0.155, 0.12), (0.145, 0.95), (0.20, 1.02), (0.20, 1.10), (0.14, 1.15), (0, 1.15)], 30)
        for x in (-1, 1):
            bolt_head(p, at(x * 0.22, 0.086, s * 0.44), 0.032, "steel", 8)
    pts, turns = [], 4.5  # one line, laid in a figure of eight from the foot up, each turn on the last
    for t in range(int(turns * 30) + 1):
        a = t / 30 * math.tau
        pts.append((0.252 * math.sin(a * 2), 0.27 + 0.158 * t / 30 + 0.012 * math.sin(a * 3), 0.505 * math.cos(a)))
    p.pipe("rope", pts, 0.074, 0.05, 16)
    wear_rims(p, 0.008, 0.006)
    return lean(p)


def roof():
    """Broad pieces of the ship as she is seen from a long way off, 32 by 26: three of them, no two plates of a size."""
    for n in range(3):
        p, r = Piece("RoofFar%d" % n), random.Random(77 + n * 13)
        p.box("iron", at(0, 0, 0), (32, 26, 0.5), 0)

        def split(a, b, c, d, deep=0):
            """Cut a field in two again and again, never in the middle, till what is left is a plate."""
            w, h = b - a, d - c
            if deep > 1 and w * h < 150 and (max(w, h) < 9 or r.random() < 0.38) or max(w, h) < 5.5:
                return [(a, b, c, d)]
            f = r.uniform(0.24, 0.44) if r.random() < 0.5 else r.uniform(0.56, 0.76)
            if w > h * r.uniform(0.7, 1.5):
                return split(a, a + w * f, c, d, deep + 1) + split(a + w * f, b, c, d, deep + 1)
            return split(a, b, c, c + h * f, deep + 1) + split(a, b, c + h * f, d, deep + 1)

        for a, b, c, d in split(-16, 16, -13, 13):
            q, w, h = at((a + b) / 2, (c + d) / 2, 0.5), b - a - 0.22, d - c - 0.22
            p.slab(r.choice(("hull", "hull", "hull", "iron", "hull", "frame")), q, octagon(w, h, r.uniform(0.3, 0.9), 0.15), r.uniform(0.35, 0.7), 0.10)
            kind = r.random()
            if kind < 0.16 and min(w, h) > 3.5:
                many = int(h / 1.3)
                for k in range(many):
                    p.box("iron", q @ at(0, (k - (many - 1) / 2) * h * 0.8 / many, 0.35), (w * 0.78, h * 0.34 / many, 0.4), 0.06)
            elif kind < 0.26 and min(w, h) > 4:
                sx, sy = r.choice((-1, 1)), r.choice((-1, 1))
                p.slab("oxide" if r.random() < 0.3 else "hull", q @ at(sx * w * 0.16, sy * h * 0.14, 0.45), octagon(w * 0.58, h * 0.6, 0.5, 0.15), 0.4, 0.10)
            elif kind < 0.34:
                for k in range(r.randint(2, 6)):
                    p.box(r.choice(("frame", "iron")), q @ at(r.uniform(-0.36, 0.36) * w, r.uniform(-0.36, 0.36) * h, 0.5), (r.uniform(0.5, 2.2), r.uniform(0.5, 1.6), r.uniform(0.5, 1.5)), 0.12)
        lean(p)


def roof_gear():
    """What stands on her back and breaks it up, each put down where it is and nowhere else. They lie along z, their foot at 0."""
    # A trunk that carried heat from one end of her to the other, on trestles, with a stretch of its lagging gone.
    p, r = Piece("RoofTrunk"), random.Random(21)
    p.pipe("frame", [(0, 5, -60), (0, 5, 60)], 3.2, 1, 28)
    p.pipe("pipe", [(5.2, 2.6, -60), (5.2, 2.6, 34), (8.5, 2.6, 40), (8.5, -1, 44)], 1.0, 2.5, 16)
    z = -57
    while z < 58:
        p.lathe("iron", at(0, 5, z, 0, FACE), [(3.1, -0.5), (3.65, -0.5), (3.65, 0.5), (3.1, 0.5)], 28)
        p.box("frame", at(0, 1.2, z), (8.5, 2.6, 1.3), 0.2)
        z += r.uniform(6, 15)
    for k in range(13):
        p.lathe("oxide", at(0, 5, 12 + k * 1.15, 0, FACE), [(3.0, -0.2), (3.5, -0.2), (3.5, 0.2), (3.0, 0.2)], 28)
    lean(p)
    # Long tanks in a cradle, one of them split.
    p, r = Piece("RoofTanks"), random.Random(22)
    for k, x in enumerate((-14.5, -4.8, 4.9, 14.6)):
        long = (27, 27, 19, 27)[k]
        dome = [(math.sin(u * math.pi / 16) * 4.3, -long - math.cos(u * math.pi / 16) * 3.0) for u in range(9)]
        p.lathe(("frame", "iron", "oxide", "frame")[k], at(x, 4.6, (0, 0, -8, 0)[k], 0, FACE), dome + [(4.3, long)] + [(math.cos(u * math.pi / 16) * 4.3, long + math.sin(u * math.pi / 16) * 3.0) for u in range(1, 9)], 40)
    for z in (-24, -9, 8, 23):
        p.box("iron", at(0, 1.0, z), (40, 3.0, 1.8), 0.3)
        p.box("frame", at(0, 4.6, z), (40.5, 0.9, 1.0), 0.15)
    for k, x in enumerate((-14.5, -4.8, 4.9, 14.6)):
        z = -25.0
        while z < (26, 26, 10, 26)[k]:
            p.lathe("iron", at(x, 4.6, z, 0, FACE), [(4.25, -0.22), (4.5, -0.22), (4.5, 0.22), (4.25, 0.22)], 40)
            if r.random() < 0.4:
                p.box("hull", at(x + r.uniform(-2, 2), 8.7, z + 2), (r.uniform(1, 2.4), 0.9, r.uniform(1.2, 3)), 0.15)
            z += r.uniform(3.6, 8.0)
    p.pipe("pipe", [(-18, 9.6, -30), (18, 9.6, -30), (21, 6, -30), (21, -1, -30)], 0.7, 1.5, 14)
    lean(p)
    # A well going down into her, its two leaves long since stuck half open, and the arm that reached into it.
    p, r = Piece("RoofWell"), random.Random(23)
    for sx in (-1, 1):
        p.box("frame", at(sx * 17, 1.4, 0), (4.5, 3.4, 52), 0.5)
        p.box("hull", at(sx * 11.4, 2.0, -5 * sx), (9.4, 0.9, 44), 0.25)
        for k in range(6):
            p.box("iron", at(sx * 11.4, 2.6, -5 * sx - 18 + k * 7.2), (8.0, 0.6, 0.9), 0.12)
    for z in (-24.5, 24.5):
        p.box("frame", at(0, 1.4, z), (30, 3.4, 4.0), 0.5)
    p.box("shadow", at(0, 0.6, 0), (30, 0.3, 46), 0)
    p.lathe("iron", at(17, 3, 14), [(0, 0), (3.4, 0), (3.4, 1.6), (2.6, 2.4), (2.6, 5.5), (0, 5.5)], 32)
    girder(p, "hull", (17, 7.5, 14), (5, 18, -4), 2.6, 2.2, 0.4, 0.15)
    girder(p, "hull", (5, 18, -4), (-9, 6.5, -10), 2.0, 1.7, 0.3, 0.12)
    p.lathe("iron", at(5, 18, -4, 90, FACE), [(0, -1.6), (1.9, -1.6), (1.9, 1.6), (0, 1.6)], 28)
    lean(p)


def bow():
    """The end of her: 118 across, 150 high, drawn with its flat back at z = 0 and its nose at +z."""
    p, r = Piece("BowFar"), random.Random(9)
    cuts = []
    for k in range(13):
        e = k / 12
        bulge = 1 - e ** 2.4
        cuts.append((60 + 58 * bulge, 58 + 92 * bulge, 15 + 6 * e, 20 + 48 * e))
    loft(p, "hull", at(), [(118, 150, 14, 0)] + cuts, n=8)
    for y, h in ((-47, 8), (-15, 5), (29, 10), (57, 4)):
        loft(p, "frame", at(0, y, 0), [(121, h, 1.5, 0), (121, h, 1.5, 21), (112, h * 0.8, 1.5, 38)], n=2)
    for x, w in ((-41, 8), (6, 5), (37, 11)):
        loft(p, "iron", at(x, 0, 0), [(w, 152.5, 1.5, 0), (w, 152.5, 1.5, 21.5), (w * 0.8, 136, 1.5, 38)], n=2)
    p.lathe("iron", at(0, 0, 66, 0, FACE), [(0, 0), (24, 0), (24, 7), (20, 9), (16, 4), (0, 4)], 48)
    return lean(p)


def house():
    """Where she was steered from: a long low back that rises out of the hull toward her bow and ends in a head that looks out over it, one
    band of dark windows round its brow. 96 long, 24 high, its foot at 0; it faces +z."""
    p, r = Piece("HouseFar"), random.Random(5)
    # The back: wide, high, corner, along; its middle rises as it goes.
    back = [(10, 2, 0.9, -52), (17, 5, 2.0, -44), (22, 8, 3.2, -30), (24, 10.5, 4.2, -14), (25, 13, 5.0, 2), (25, 15, 5.4, 16), (23, 15.5, 5.6, 26), (19, 14, 5.4, 32), (12, 9, 4.0, 36)]
    loft(p, "hull", at(), [(w, h + 3, c, z, 0, h / 2 - 1.5) for w, h, c, z in back], n=10)
    # Its ribs, each a hoop over the back, and the plates between two of them gone dark.
    for w, h, z in ((21.5, 7.7, -31), (23.6, 10.1, -16), (24.7, 12.6, 0), (25.3, 14.8, 14)):
        loft(p, "iron", at(), [(w + 0.8, h + 3.8, 4.6, z - 0.7, 0, h / 2 - 1.5), (w + 0.8, h + 3.8, 4.6, z + 0.7, 0, h / 2 - 1.5)], n=10)
    # The head, carried forward of its neck and wider than it.
    loft(p, "frame", at(0, 0, 0), [(15, 8, 3.4, 8, 0, 16.5), (20, 9, 4.0, 14, 0, 18.0), (31, 8.6, 4.1, 21, 0, 19.0), (35, 8.0, 3.9, 29, 0, 19.2), (33, 7.4, 3.6, 36, 0, 19.0), (26, 5.6, 2.7, 41, 0, 18.6), (17, 3.4, 1.6, 43.5, 0, 18.3)], n=10)
    loft(p, "shadow", at(0, 0, 0), [(31.3, 1.9, 0.9, 22, 0, 19.9), (35.25, 1.9, 0.9, 29, 0, 20.0), (33.4, 1.9, 0.9, 36, 0, 19.8), (27.0, 1.9, 0.9, 41, 0, 19.4), (18.6, 1.7, 0.8, 43.7, 0, 19.0)], n=6)
    loft(p, "hull", at(0, 0, 0), [(32.5, 1.2, 0.5, 21, 0, 21.9), (36.6, 1.2, 0.5, 29, 0, 22.0), (35.0, 1.2, 0.5, 37, 0, 21.7), (28.5, 1.1, 0.5, 42.4, 0, 21.2), (19.5, 1.0, 0.4, 45.2, 0, 20.8)], n=5)
    # What was hung on her later: a flue each side, a fin that lost its end, masts, and one dish that still faces home.
    for s in (-1, 1):
        p.pipe("pipe", [(s * 13.4, 2, -34), (s * 13.6, 4.5, -10), (s * 13.6, 5.5, 14), (s * 10.5, 11, 22)], 1.1, 6, 16)
    p.slab("iron", at(0, 14, -14, 90), [(-13, -6), (12, -3), (9, 8), (1, 9.5), (-3, 6.2), (-7, 6.8)], 0.9, 0.2)
    for x, z, y, h in ((6, 18, 20, 15), (-9, 24, 21, 9), (3, -4, 12, 11)):
        p.pipe("steel", [(x, y, z), (x, y + h, z)], 0.26, 0.1, 10)
        for k in range(2):
            p.pipe("steel", [(x - 2.4 + k, y + h * (0.55 + 0.3 * k), z), (x + 2.4 - k, y + h * (0.55 + 0.3 * k), z)], 0.15, 0.1, 8)
    p.lathe("bone", at(-3, 23, 14, 40, -50), [(0, 0), (1.0, 0.2), (3.6, 1.4), (4.6, 2.5), (4.4, 2.6), (3.4, 1.7), (0.8, 0.6), (0, 0.5)], 32)
    return lean(p)


if __name__ == "__main__":
    for k, (soft, fine, near, makes) in enumerate(((0.02, 1.0, 0.6, (hull,)), (0.012, 0.6, 0.35, (inside,)), (0.010, 0.3, 0.12, (plant_seat, switch, ticker, pallet, bollard)), (0.1, 6.0, 5.0, (roof, roof_gear, bow, house)))):
        if k == 0:
            start(soft=soft, grid=fine, near=near)
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        for make in makes:
            make()
    export(sys.argv[sys.argv.index("--") + 1])
