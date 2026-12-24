"""How the ship feeds itself: the mouth in the hall's wall and the hull round it, the lance over it that cuts the
asteroid, the sorter behind it, the belt from there to the mill, and the sight the lance is laid with.

blender --background --factory-startup --python tools/blender/intake.py -- <out.glb>
Mouth and Sorter are drawn as the hall's wall pieces are: x along the wall, y up, +z into the hall. HullOutMouth is a
bay of the ship's skin as in rock_side.py. LanceFork and Lance turn about the same point, the lance looking along -z.
Feeder starts at its low end and climbs along +z.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from mill_hall import flange, trunk, wall_plate  # noqa: E402
from parts import (FACE, bezel, bolt_head, flex, girder, hatch, hazard, limb, loft, octagon, pierced, pod, rounded,  # noqa: E402
                   shell, soften, sunk, vent, wear_rims)
from rock_side import duct, hull_out, lump, marker, moulded, over, posts, rect, spine, tie  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

KEEP |= {"Mouth": 0.7, "HullOutMouth": 0.85, "Sorter": 0.7, "SorterDrum": 0.6, "Lance": 0.6, "LanceFork": 0.7, "Sight": 0.6, "Feeder": 0.75}
SEAT = (0.0, 10.4, 3.2)  # what the lance turns about, on the hull piece
SPOUT = ((-3.02, 3.60, 0.30), (-3.52, 3.98, 1.24))  # where the waste goes out: root and lip
RUN, RISE = 11.6, 8.95  # the feeder: how far along the floor, and how far up


def gape(grow=0.0, cut=0.85):
    """The outline of the mouth, or of something round it."""
    return soften([(x, y + 3.75) for x, y in octagon(5.4 + grow * 2, 5.0 + grow * 2, cut + grow * 0.41, 0.0001, 1)], 0.16, 4)


def round_gape(n, grow):
    """n places spaced evenly round the mouth, each with the way that points out from it, degrees."""
    line = [Vector((x, y)) for x, y in gape(grow)]
    line.append(line[0])
    whole, out = sum((b - a).length for a, b in zip(line, line[1:])), []
    for k in range(n):
        s = whole * (k + 0.5) / n
        for a, b in zip(line, line[1:]):
            long = (b - a).length
            if s <= long:
                q, w = a.lerp(b, s / long), b - a
                turn = math.degrees(math.atan2(-w.x, w.y))
                if Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)))).dot(q - Vector((0, 3.75))) < 0:
                    turn += 180
                out.append((q.x, q.y, turn))
                break
            s -= long
    return out


def coil(p, z, lit=True):
    """One ring of the ship's pull: a pale casting right round the mouth, held in dark clamps, with a lit line let into it."""
    pierced(p, "bone", at(0, 0, z), gape(0.30), [gape(-0.10)], 0.30, 0.07)
    pierced(p, "copper", at(0, 0, z), gape(0.10), [gape(-0.125)], 0.12, 0.02)
    if lit:
        for d in (-0.105, 0.105):
            pierced(p, "seam", at(0, 0, z + d), gape(0.05), [gape(-0.112)], 0.022, 0)
    for x, y, a in round_gape(14, 0.06):
        pod(p, "frame", at(x, y, z - 0.20, 0, 0, a), (0.50, 0.34, 0.40), 0.07, 0.05, 0.01, 3, 3)
        bolt_head(p, at(x, y, z + 0.20, 0, 0, a) @ at(0.12, 0, 0, 0, FACE), 0.035, "steel", 8)


def mouth():
    """The bay of wall the ship takes its ore in by."""
    p, r = Piece("Mouth"), random.Random(4)
    pierced(p, "iron", at(0, 0, -0.90), rect(-3.96, 3.96, -0.1, 8.0), [gape(0.02)], 1.56, 0.05)
    for z in (-1.34, -0.62):
        coil(p, z)
    # Runners along the bottom, bright where a hundred thousand tons went over them.
    for x in (-1.8, -0.9, 0.0, 0.9, 1.8):
        p.slab("steel", at(x, 1.27, -0.80, 0, 90), rounded(0.34, 1.70, 0.05, 2), 0.09, 0.03)
    # Into the hall: a dark collar and cut plates over it.
    pierced(p, "frame", at(0, 0, -0.02), gape(0.74), [gape(0.0)], 0.30, 0.06)
    for x, y, a in round_gape(12, 0.40):
        wide = 1.18 if abs(math.cos(math.radians(a))) > 0.9 or abs(math.sin(math.radians(a))) > 0.9 else 0.86
        if y < 1.4:
            continue
        moulded(p, "hull", at(x, y, 0.17, 0, 0, a), octagon(0.50, wide, 0.10, 0.03), 0.16, (), 0.04)
        for t in (-1, 1):
            bolt_head(p, at(x, y, 0.25, 0, 0, a) @ at(0, t * wide * 0.36, 0, 0, FACE), 0.036, "steel", 8)
    for x, w, y, h, mat, kind in ((-2.55, 2.3, 7.28, 0.86, "liner", "plain"), (0.0, 2.7, 7.28, 0.86, "liner_dark", "vent"), (2.55, 2.3, 7.28, 0.86, "liner", "ribs"),
                                  (-3.58, 0.30, 2.2, 3.6, "liner", "plain"), (3.58, 0.30, 2.9, 5.0, "liner", "plain"), (-3.58, 0.30, 5.3, 2.4, "liner_dark", "plain")):
        wall_plate(p, r, at(x, y, -0.12), w - 0.06, h - 0.06, mat, kind, 0.14)
    trunk(p, (-3.9, 7.72, 0.42), (3.9, 7.72, 0.42), 0.13, 3)
    for s in (-1, 1):  # what feeds the coils
        flex(p, [(s * 3.45, 7.6, 0.40), (s * 3.52, 7.0, 0.42), (s * 3.46, 6.2, 0.36), (s * 3.30, 5.75, 0.10)], 0.07, "rubber", True, "steel", 12)
        flex(p, [(s * 3.25, 7.6, 0.44), (s * 3.30, 7.1, 0.50), (s * 3.10, 6.7, 0.42), (s * 2.86, 6.40, 0.14)], 0.055, "rubber", True, "copper", 12)
        pod(p, "motor", at(s * 3.52, 0.85, 0.06), (0.62, 1.0, 0.34), 0.10, 0.05, 0.01, 4, 4)
    posts(p)
    wear_rims(p, 0.016, 0.05)
    return lean(p)


# --- the sorter ------------------------------------------------------------------------------

def sorter():
    """What the mouth gives into: bars that the ore slides down, and at the foot of them the ship's teeth. The front is the ship's own armour."""
    p = Piece("Sorter")
    for s in (-1, 1):
        cheek = soften([(-0.05, 0.0), (-2.62, 0.0), (-2.62, 1.55), (-2.36, 1.98), (-1.70, 2.10), (-0.60, 2.86), (-0.05, 2.95)], 0.14, 4)
        p.slab("frame", at(s * 2.70, 0, 0, 90), cheek, 0.24, 0.06)
        p.slab("hull", at(s * 2.84, 0, 0, 90), soften([(-0.30, 0.22), (-2.36, 0.22), (-2.36, 1.10), (-1.1, 1.10), (-0.30, 1.75)], 0.12, 3), 0.12, 0.04)
        sunk(p, at(s * 2.90, 0, 0, 90 * s), [(-s * z, y) for z, y in ((0.5, 0.4), (1.3, 0.4), (2.15, 0.4), (2.15, 0.92), (1.3, 0.92))], 0.035)
        p.lathe("iron", at(s * 2.80, 1.50, 1.98, 0, 0, -90 * s), [(0.46, -0.04), (0.46, 0.12), (0.40, 0.20), (0.22, 0.20), (0.18, 0.30), (0, 0.32)], 34)
        for k in range(8):
            bolt_head(p, at(s * 2.99, 1.50, 1.98, 0, 0, -90 * s) @ at(0, 0, 0, k * 45) @ at(0.33, 0, 0), 0.035, "steel", 8)
    # The bars, worn bright on top, on three dark rods.
    for k in range(13):
        x = -2.40 + k * 0.40
        p.slab("steel", at(x, 0, 0, 90), soften([(1.30, 1.36), (1.30, 1.20), (0.0, 1.20), (-1.62, 1.14), (-1.62, 1.32), (-0.30, 2.18), (0.20, 2.18), (0.36, 1.36)][2:7] + [(0.20, 1.60)], 0.03, 2), 0.085, 0.025)
        p.slab("iron", at(x, 0, 0, 90), soften([(0.0, 1.50), (-1.50, 0.86), (-1.56, 1.24), (-0.30, 2.05), (0.0, 2.05)], 0.03, 2), 0.05, 0.01)
    for z, y in ((0.35, 1.72), (0.95, 1.36), (1.42, 1.08)):
        p.lathe("iron", at(0, y, z, 0, 0, 90), [(0, -2.6), (0.075, -2.6), (0.075, 2.6), (0, 2.6)], 14)
    p.box("shadow", at(0, 0.72, 1.18), (5.2, 0.06, 2.2), 0)
    p.box("shadow", at(0, 1.2, 0.02), (5.2, 2.0, 0.06), 0)
    p.slab("iron", at(0, 0, 0, 90), soften([(-2.46, 0.8), (-1.98, 0.72), (-1.62, 0.98), (-1.60, 0.72), (-2.46, 0.66)], 0.03, 2), 5.2, 0.02)  # the bed the teeth close on
    # The front: three plates, no two alike, a lip of steel, a bumper, and a stripe that says keep your hands out.
    p.box("iron", at(0, 0.66, 2.50), (5.2, 1.32, 0.20), 0.04)
    p.box("shadow", at(0, 0.06, 2.60), (5.3, 0.12, 0.24), 0)
    for x, w, mat in ((-1.78, 1.62, "hull"), (0.02, 1.86, "hull"), (1.84, 1.62, "oxide")):
        moulded(p, mat, at(x, 0.66, 2.66), octagon(w, 1.02, 0.16, 0.05), 0.16, (), 0.05)
        sunk(p, at(x, 0.66, 2.742), [(sx * (w / 2 - 0.22), sy * 0.38) for sx in (-1, 1) for sy in (-1, 1)], 0.034)
    vent(p, at(0.02, 0.62, 2.745), 1.20, 0.46, 4, "iron")
    hatch(p, "liner_dark", at(1.84, 0.64, 2.745), 0.90, 0.62, 0.08, 0.012, 0.025, "bar")
    hazard(p, at(0, 1.245, 2.605), 5.0, 0.13, 0.22, 0.004)
    p.lathe("steel", at(0, 1.36, 2.50, 0, 0, 90), [(0, -2.62), (0.085, -2.62), (0.10, -2.58), (0.10, 2.58), (0.085, 2.62), (0, 2.62)], 20)
    # What turns the teeth, and the way out to the belt.
    p.lathe("motor", at(3.28, 1.50, 1.98, 0, 0, 90), [(0, -0.36), (0.24, -0.36), (0.31, -0.30), (0.31, 0.22), (0.26, 0.30), (0, 0.30)], 28)
    for k in range(5):
        p.lathe("motor", at(3.10 + k * 0.10, 1.50, 1.98, 0, 0, 90), [(0.30, -0.025), (0.345, -0.015), (0.345, 0.015), (0.30, 0.025)], 28)
    pod(p, "frame", at(3.22, 0.0, 1.98, 0, -90), (0.52, 0.52, 1.20), 0.08, 0.05, 0.0, 3, 3)
    flex(p, [(3.30, 1.80, 1.86), (3.34, 2.15, 1.6), (3.40, 2.0, 0.9), (3.45, 1.5, 0.42), (3.50, 1.25, 0.32)], 0.055, "rubber", True, "steel", 12)
    pod(p, "hull", at(-3.10, 0.90, 0.95), (0.78, 0.92, 1.10), 0.10, 0.06, 0.0, 4, 4)
    p.box("shadow", at(-3.50, 0.92, 1.50), (0.03, 0.62, 0.80), 0)
    pierced(p, "frame", at(-3.50, 0.90, 1.50, 90), rounded(1.06, 0.88, 0.10, 3), [rounded(0.80, 0.62, 0.06, 3)], 0.10, 0.025)
    wear_rims(p, 0.014, 0.04)
    return lean(p)


def sorter_drum():
    """The teeth: a roller as long as the mouth is wide. It lies along x and turns about it."""
    p, w = Piece("SorterDrum"), at(0, 0, 0, 0, 0, 90)
    p.lathe("iron", w, [(0, -2.56), (0.14, -2.56), (0.14, -2.48), (0.27, -2.46), (0.30, -2.42), (0.30, 2.42), (0.27, 2.46), (0.14, 2.48), (0.14, 2.56), (0, 2.56)], 32)
    for k in range(12):
        x = -2.2 + k * 0.40
        p.lathe("steel", w @ at(0, -x, 0), [(0.295, -0.12), (0.325, -0.10), (0.325, 0.10), (0.295, 0.12)], 32)
        for j in range(6):
            q = at(x, 0, 0, 0, j * 60 + k * 23)
            loft(p, "steel", q @ at(0, 0.30, 0, 0, -90), [(0.19, 0.20, 0.03, 0.0), (0.17, 0.17, 0.03, 0.06), (0.07, 0.06, 0.015, 0.155)], n=2)
    wear_rims(p, 0.008, 0.02)
    return lean(p)


# --- the lance -------------------------------------------------------------------------------

def fork():
    """What the lance hangs in. It turns about y with it."""
    p = Piece("LanceFork")
    p.lathe("iron", at(0, -1.42, 0), [(0, -0.18), (0.98, -0.18), (1.06, -0.10), (1.06, 0.10), (0.96, 0.20), (0, 0.20)], 44)
    for k in range(12):
        bolt_head(p, at(0, -1.23, 0, k * 30 + 15) @ at(0.90, 0, 0), 0.045, "steel", 8)
    for s in (-1, 1):
        arm = soften([(-0.62, -1.30), (0.62, -1.30), (0.52, -0.6), (0.46, 0.18), (0.28, 0.44), (-0.28, 0.44), (-0.46, 0.18), (-0.52, -0.6)], 0.12, 3)
        p.slab("frame", at(s * 0.98, 0, 0, 90), arm, 0.30, 0.07)
        shell(p, "hull", at(s * 1.13, -0.62, 0, 90 * s), (0.74, 0.82, 0.12), 0.12, 0.04)
        p.lathe("steel", at(s * 1.12, 0, 0, 0, 0, -90 * s), [(0.36, -0.02), (0.36, 0.08), (0.30, 0.13), (0.14, 0.13), (0.11, 0.20), (0, 0.20)], 30)
        for k in range(6):
            bolt_head(p, at(s * 1.25, 0, 0, 0, 0, -90 * s) @ at(0, 0, 0, k * 60) @ at(0.24, 0, 0), 0.032, "steel", 8)
    pod(p, "motor", at(0, -1.02, 0.42), (1.2, 0.5, 0.5), 0.12, 0.06, 0.0, 4, 4)
    wear_rims(p, 0.014, 0.04)
    return lean(p)


def lance():
    """The cutting lance: a breech like a boiler, a long barrel in a cage of cooling rods, and a throat of glass."""
    p, w = Piece("Lance"), at(0, 0, 0, 0, -FACE)  # y of this runs forward
    p.lathe("iron", w, [(0, -1.30), (0.46, -1.30), (0.58, -1.20), (0.62, -1.02), (0.62, 0.62), (0.54, 0.76), (0.38, 0.86), (0, 0.86)], 44)
    for a, b, mat in ((-1.02, -0.52, "oxide"), (-0.47, 0.10, "drum"), (0.15, 0.58, "drum")):
        for k in range(3):  # armour in thirds round it
            q = at(0, 0, 0, 0, 0, k * 120 + 90)
            limb(p, mat, q @ at(0, 0.50, -(a + b) / 2), [(-(b - a) / 2, 0.86, 0.36, 4), (0, 0.90, 0.40, 4), ((b - a) / 2, 0.84, 0.35, 4)], 0.03, 26, 2)
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.84), (0.26, -0.84), (0.26, 0.84), (0, 0.84)], 28)
    p.lathe("motor", w, [(0.40, 0.80), (0.40, 0.98), (0.33, 1.06), (0.25, 1.10), (0.25, 3.05), (0.30, 3.12), (0.36, 3.20), (0.36, 3.52), (0.30, 3.60), (0.20, 3.60), (0.17, 3.44)], 36)
    p.lathe("seam", w, [(0.172, 3.45), (0.10, 3.41), (0, 3.40)], 28)
    for h in (1.35, 1.85, 2.35, 2.85):  # rings that hold the rods
        p.lathe("frame", w, [(0.24, h - 0.06), (0.45, h - 0.06), (0.47, h - 0.03), (0.47, h + 0.03), (0.45, h + 0.06), (0.24, h + 0.06)], 36)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        x, y = 0.385 * math.cos(a), 0.385 * math.sin(a)
        p.lathe(("copper", "steel")[k % 2], w @ at(x, 1.98, -y), [(0, -1.12), (0.052, -1.12), (0.052, 1.06), (0.036, 1.12), (0, 1.12)], 16)
    for k in range(9):  # fins at the root of the barrel
        p.lathe("iron", w, [(0.25, 1.08 + k * 0.024), (0.31, 1.082 + k * 0.024), (0.31, 1.092 + k * 0.024), (0.25, 1.094 + k * 0.024)], 30)
    p.lathe("frame", w, [(0, -1.46), (0.30, -1.46), (0.36, -1.40), (0.36, -1.28), (0, -1.28)], 30)
    for s in (-1, 1):
        flex(p, [(s * 0.16, 0.10, 1.44), (s * 0.24, 0.05, 1.80), (s * 0.52, -0.40, 1.86), (s * 0.60, -1.0, 1.40), (s * 0.45, -1.35, 0.95)], 0.085, "rubber", True, "steel", 14)
    pod(p, "liner_dark", at(0, 0.70, 0.12, 0, -90), (0.36, 0.72, 0.16), 0.07, 0.04, 0.0, 4, 4)  # its own eye rides on top
    p.lathe("frame", w @ at(0, 0.10, -0.90), [(0, -0.42), (0.10, -0.42), (0.13, -0.36), (0.13, 0.24), (0.15, 0.28), (0.15, 0.40), (0.11, 0.42), (0.10, 0.36)], 24)
    p.lathe("lens", w @ at(0, 0.10, -0.90), [(0.10, 0.36), (0.06, 0.39), (0, 0.40)], 20)
    wear_rims(p, 0.014, 0.04)
    return lean(p)


def hull_mouth():
    """The ship's side round the mouth: a collar, the bracket the lance stands on, and the spout the waste goes out by."""
    H, F, O, L = "hull", "frame", "oxide", "liner_dark"

    def fit(p, r):
        pierced(p, "iron", at(0, 0, 0.22), gape(0.62), [gape(0.06)], 0.44, 0.06)
        for x, y, a in round_gape(16, 0.34):
            moulded(p, "hull" if r.random() < 0.8 else "oxide", at(x, y, 0.50, 0, 0, a), octagon(0.52, 1.02, 0.10, 0.03), 0.20, (), 0.05)
            for t in (-1, 1):
                bolt_head(p, at(x, y, 0.60, 0, 0, a) @ at(0, t * 0.34, 0, 0, FACE), 0.05, "steel", 8)
        pierced(p, "seam", at(0, 0, 0.30), gape(0.10), [gape(0.045)], 0.05, 0)
        # The lance's bracket: two deep webs out from a foot, a ring at the end of them.
        x, y, z = SEAT
        p.slab("iron", at(0, y - 1.3, 0.24), octagon(3.0, 3.0, 0.5, 0.1), 0.44, 0.08)
        for sx in (-1, 1):
            for sy in (-1, 0, 1):
                bolt_head(p, at(sx * 1.18, y - 1.3 + sy * 1.0, 0.46, 0, FACE), 0.08, "steel", 9)
            web = soften([(-0.3, y - 0.65), (-0.3, y - 2.75), (-0.8, y - 2.75), (-z - 0.9, y - 1.98), (-z - 0.9, y - 1.62), (-1.0, y - 1.62)], 0.12, 3)
            p.slab(F, at(sx * 0.62, 0, 0, 90), web, 0.24, 0.05)
        p.slab(F, at(0, y - 1.80, 0, 0, 90), octagon(1.4, 1.2, 0.1, 0.03), 0.20, 0.04)
        p.lathe("iron", at(0, y - 1.78, z), [(0, -0.22), (1.06, -0.22), (1.18, -0.12), (1.18, 0.10), (1.08, 0.18), (0, 0.18)], 44)
        flex(p, [(1.35, y + 0.3, 0.3), (1.40, y + 0.15, 1.0), (1.2, y - 0.9, 1.6), (1.05, y - 1.5, 2.2), (0.95, y - 1.75, 2.5)], 0.10, "rubber", True, "steel", 12)
        # The spout, scorched and dented by what has gone through it.
        a, b = (Vector(q) for q in SPOUT)
        w, long = aim(a, b), (b - a).length
        p.slab("iron", at(a.x - 0.08, a.y, 0.24), octagon(1.42, 1.9, 0.3, 0.08), 0.42, 0.07)
        p.lathe("oxide", w, [(0.42, -long / 2 - 0.3), (0.42, long * 0.2), (0.47, long * 0.24), (0.47, long * 0.40), (0.40, long / 2), (0.33, long / 2), (0.31, long * 0.2), (0.31, -long / 2 - 0.2)], 34)
        p.lathe("shadow", w, [(0.32, -long * 0.2), (0, -long * 0.2)], 24)
        for h in (-long * 0.25, 0.02):
            p.lathe("frame", w, [(0.41, h - 0.06), (0.50, h - 0.05), (0.50, h + 0.05), (0.41, h + 0.06)], 34)
        for s in (-1, 1):
            marker(p, at(s * 3.2, 7.35, 0.36))
        tie(p, at(3.35, 2.1, 0.40), 0.24)
        tie(p, at(-2.7, 14.4, 0.40), 0.24)
        spine(p, 2.75, 9.2, 15.4, 0.62, 0.62, F, (0.42,))
        duct(p, -2.0, 9.6, 13.0, 0.18, "pipe", 0.44, (0.5,))
        over(p, 0.2, -4.0, 3.2, 2.7, 0.42, H, 9)
    hull_out("HullOutMouth", 31, [(-4, -1.6, -6.0, -2.2, H, "plain", 0.24), (-1.6, 1.4, -6.0, -3.8, H, "patch", 0.24), (-1.6, 1.4, -3.8, -2.2, H, "ribs", 0.18), (1.4, 4, -6.0, -2.2, H, "step", 0.24),
                                  (-4, 0.3, -1.3, 0.45, H, "plain", 0.20), (0.3, 4, -1.3, 0.45, H, "step", 0.22), (-4, -0.6, 7.08, 8.0, H, "plain", 0.20), (-0.6, 4, 7.08, 8.0, H, "plain", 0.24),
                                  (3.36, 4, 0.5, 3.6, H, "plain", 0.16), (3.36, 4, 3.6, 7.0, O, "plain", 0.18), (-4, -3.36, 0.5, 2.6, H, "plain", 0.16), (-4, -3.36, 4.6, 7.0, H, "plain", 0.18),
                                  (-4, -1.55, 9.1, 12.4, H, "plain", 0.16), (-4, -1.55, 12.4, 15.5, H, "vent", 0.22), (-1.55, 2.2, 12.4, 15.5, H, "step", 0.22), (3.3, 4, 9.1, 15.5, L, "plain", 0.20),
                                  (-4, -1.8, 16.3, 20.0, H, "plain", 0.24), (-1.8, 1.2, 16.3, 20.0, H, "step", 0.20), (1.2, 4, 16.3, 20.0, H, "plain", 0.22)],
             fit, [gape(0.10)], ((-1.9, 0.9), (-2.4, 1.0), (-0.4, 2.2)))


# --- the sight, and the belt -----------------------------------------------------------------

def sight():
    """Look in here and see what the lance sees. The hood is on the +z side."""
    p = Piece("Sight")
    p.lathe("iron", at(), [(0, 0.0), (0.36, 0.0), (0.38, 0.02), (0.38, 0.06), (0.30, 0.09), (0.17, 0.12), (0.15, 0.18), (0, 0.18)], 34)
    for k in range(6):
        bolt_head(p, at(0, 0.062, 0, k * 60 + 30) @ at(0.32, 0, 0), 0.026, "steel", 8)
    limb(p, "frame", at(0, 0.60, 0, 0, -90), [(-0.46, 0.24, 0.24, 3), (-0.2, 0.19, 0.20, 3), (0.42, 0.17, 0.18, 3)], 0.012, 24, 2)
    shell(p, "hull", at(0, 0.56, 0.092), (0.20, 0.46, 0.04), 0.05, 0.015)
    p.lathe("steel", at(0, 1.06, 0), [(0, -0.08), (0.12, -0.08), (0.14, -0.05), (0.14, 0.05), (0.12, 0.08), (0, 0.08)], 26)
    h = at(0, 1.33, 0.02, 0, 4)
    for s in (-1, 1):
        p.slab("frame", at(s * 0.31, 1.20, 0, 90), soften([(-0.09, -0.12), (0.09, -0.12), (0.07, 0.20), (-0.07, 0.20)], 0.03, 3), 0.05, 0.015)
        p.lathe("steel", at(s * 0.33, 1.33, 0.0, 0, 0, -90 * s), [(0.07, 0), (0.07, 0.02), (0.05, 0.035), (0, 0.035)], 20)
        p.pipe("rubber", [h @ Vector(q) for q in ((s * 0.36, -0.05, 0.05), (s * 0.47, -0.06, 0.10), (s * 0.47, -0.20, 0.17), (s * 0.40, -0.22, 0.17))], 0.021, 0.05, 12)  # held here
    p.box("frame", at(0, 1.09, 0), (0.62, 0.06, 0.14), 0.02)
    loft(p, "liner", h, [(0.40, 0.24, 0.07, -0.42), (0.50, 0.32, 0.09, -0.36), (0.56, 0.36, 0.10, -0.10), (0.56, 0.36, 0.10, 0.10), (0.48, 0.30, 0.09, 0.16)], n=5)
    bezel(p, "liner_dark", h @ at(0, 0, 0.15), (0.50, 0.31, 0.10), (0.36, 0.18, 0.06), 0.05, 0.015, n=5)
    for x in (-0.085, 0.085):  # two rubber cups, worn at the rim by whoever stood here
        w = h @ at(x, 0.0, 0.18, 0, FACE)
        p.lathe("rubber", w, [(0.052, -0.03), (0.070, -0.02), (0.066, 0.04), (0.080, 0.085), (0.074, 0.092), (0.056, 0.06), (0.046, 0.0)], 26)
        p.lathe("lens", w, [(0.050, -0.005), (0.03, 0.004), (0, 0.007)], 20)
    for x, r in ((-0.12, 0.075), (0.11, 0.09)):
        w = h @ at(x, 0.02, -0.42, 0, -FACE)
        p.lathe("frame", w, [(0, -0.02), (r + 0.02, -0.02), (r + 0.02, 0.05), (r, 0.06), (r, 0.03)], 26)
        p.lathe("lens", w, [(r, 0.03), (r * 0.6, 0.045), (0, 0.05)], 22)
    pod(p, "grinder", h @ at(0, 0.17, -0.10, 0, -90), (0.22, 0.20, 0.05), 0.03, 0.02, 0.0, 4, 4)
    p.box("screen", h @ at(0, 0.226, -0.10), (0.14, 0.006, 0.10), 0.002)
    flex(p, [(0.10, 1.18, -0.30), (0.20, 1.02, -0.34), (0.20, 0.60, -0.24), (0.14, 0.20, -0.24), (0.10, 0.05, -0.36), (0.10, 0.03, -0.60)], 0.026, "rubber", True, "steel", 12)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def feeder():
    """The belt from the sorter up to the mill's end. Its slats are put in by the game, being what moves."""
    p = Piece("Feeder")
    slope, long = math.atan2(RISE, RUN), math.hypot(RUN, RISE)
    q = at(0, 0.62, 0, 0, -math.degrees(slope))  # z of this runs up the belt
    for s in (-1, 1):
        for k in range(5):
            a, b = long * k / 5 + 0.04, long * (k + 1) / 5 - 0.04
            holes = [soften([(-(a + (b - a) * (j + 0.5) / 3) - d * 0.36, 0.02 - 0.12), (-(a + (b - a) * (j + 0.5) / 3) + d * 0.36, 0.02 - 0.12), (-(a + (b - a) * (j + 0.5) / 3) + d * 0.26, 0.12), (-(a + (b - a) * (j + 0.5) / 3) - d * 0.26, 0.12)], 0.05, 3) for j in range(3) for d in ((b - a) / 3,)]
            pierced(p, "frame" if k != 3 else "oxide", q @ at(s * 0.58, 0, 0, 90), [(-a, -0.26), (-b, -0.26), (-b, 0.26), (-a, 0.26)], holes, 0.09, 0.02)
        p.box("line", q @ at(s * 0.58, 0.30, long / 2), (0.16, 0.05, long), 0.015)
    for k in range(17):
        z = 0.3 + (long - 0.6) * k / 16
        p.lathe("steel", q @ at(0, 0.10, z, 0, 0, 90), [(0, -0.56), (0.07, -0.56), (0.07, 0.56), (0, 0.56)], 14)
    p.slab("rubber", q @ at(0, 0, long / 2), soften([(-0.50, 0.26), (-0.36, 0.19), (0.36, 0.19), (0.50, 0.26), (0.50, 0.235), (0.36, 0.165), (-0.36, 0.165), (-0.50, 0.235)], 0.01, 2), long - 0.1, 0)
    p.slab("rubber", q @ at(0, -0.16, long / 2), rounded(1.0, 0.03, 0.01, 1), long - 0.1, 0)
    for z in (0.06, long - 0.06):
        p.lathe("iron", q @ at(0, 0.01, z, 0, 0, 90), [(0, -0.66), (0.05, -0.66), (0.05, -0.54), (0.175, -0.54), (0.175, 0.54), (0.05, 0.54), (0.05, 0.66), (0, 0.66)], 26)
    # The low end takes what the sorter lets fall.
    for s in (-1, 1):
        p.slab("hull", q @ at(s * 0.60, 0.42, 0.62, 0, 0, -14 * s) @ at(0, 0, 0, 90), octagon(1.5, 0.52, 0.12, 0.03), 0.06, 0.02)
    p.box("iron", at(0, 0.20, 0.35), (1.36, 0.40, 1.0), 0.05)
    # Legs, and stays between them.
    for z in (0.34, 0.62, 0.84):
        x, y = z * RUN, 0.62 + z * RISE - 0.36
        for s in (-1, 1):
            girder(p, "frame", (s * 0.95, 0.06, x), (s * 0.60, y, x), 0.16, 0.20, 0.03)
            pod(p, "iron", at(s * 0.95, 0, x, 0, -90), (0.40, 0.46, 0.09), 0.06, 0.03, 0.0, 3, 3)
            for u in (-1, 1):
                bolt_head(p, at(s * 0.95, 0.088, x + u * 0.16), 0.026, "steel", 8)
        n = max(1, int(y / 2.2))
        for k in range(n):
            t0, t1 = (k + 0.12) / n, (k + 0.94) / n
            a, b = 0.95 - 0.35 * t0, 0.95 - 0.35 * t1
            p.tube("frame", (-a, 0.06 + (y - 0.06) * t0, x), (b, 0.06 + (y - 0.06) * t1, x), 0.035, 10)
            p.tube("frame", (a, 0.06 + (y - 0.06) * t0, x + 0.05), (-b, 0.06 + (y - 0.06) * t1, x + 0.05), 0.035, 10)
    # The high end: a motor, a hood, and a throat down into the mill.
    top = q @ at(0, 0, long)
    p.lathe("motor", top @ at(0.98, 0.0, -0.06, 0, 0, 90), [(0, -0.28), (0.18, -0.28), (0.23, -0.22), (0.23, 0.22), (0.18, 0.28), (0, 0.28)], 26)
    h = Vector((0, 0.62 + RISE, RUN))
    pod(p, "hull", at(0, h.y + 0.10, h.z + 0.02), (1.42, 1.10, 1.05), 0.18, 0.09, 0.0, 4, 4)
    pod(p, "liner_dark", at(0, h.y + 0.18, h.z + 1.05), (0.80, 0.52, 0.06), 0.08, 0.03, 0.0, 4, 3)
    loft(p, "hull", at(0, h.y - 0.40, h.z + 0.62, 0, 90), [(1.26, 0.92, 0.12, -0.1), (1.20, 0.86, 0.12, 0.35), (0.86, 0.74, 0.12, 0.95), (0.80, 0.70, 0.12, 1.55)], n=4)
    flange(p, (0, h.y - 1.45, h.z + 0.62), (0, h.y - 2.0, h.z + 0.62), 0.40, "steel")
    wear_rims(p, 0.010, 0.02)
    return lean(p)


def check():
    for ob in bpy.data.objects:  # one bad face can fling a point a mile off, and the game sorts and lights by the box
        far = max(abs(c) for v in ob.data.vertices for c in v.co)
        print(f"{ob.name:14s} reaches {far:.2f}, {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles")
        assert far < 20.3, ob.name


if __name__ == "__main__":
    start(soft=0.03, grid=1.3, near=0.8)
    mouth(), hull_mouth()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.025, 0.6, 0.45
    sorter(), sorter_drum(), fork(), lance(), feeder()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.014, 0.3, 0.14
    sight()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.012, 0.4, 0.08
    for k in range(3):
        lump("Rubble%d" % k if k else "Rubble", 21 + k * 4, "rubble", "ore", (0.05,), ((1.0, 0.72, 0.84), (0.8, 0.9, 1.05), (1.1, 0.6, 0.8))[k], 0.34)
    check()
    export(sys.argv[sys.argv.index("--") + 1])
