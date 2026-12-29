"""Long Tom's shaft from within: the bay one comes in at, seven bays with a landing in the foot of each, and the floor at the bottom.

blender --background --factory-startup --python tools/blender/shaft.py -- <work.blend>
Made as tools/blender/landing.py is, and with its tools. Everything is drawn round the shaft's own line, y up, the foot of a bay at 0; what is felt
is still tools/blender/yards.py's, and this is only what is seen. STANDS is written out beside the model, and mill/mill_yards.gd puts it up from that.
docs/superpowers/specs/2026-12-26-the-yards.md says what each thing is for.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import Raw, box, cabinet, loom, mark, plating  # noqa: E402
from landing import beam, channel, finish, marks_of  # noqa: E402
from parts import FACE, bezel, loft, moved, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from sides import along, flange, ring_of, strap  # noqa: E402

PAGES = {
    "frames": (4096, ["ShaftBay", "ShaftSunA", "ShaftTray"]),
    "suns": (4096, ["ShaftSunB", "ShaftSunC", "ShaftFoot"]),
    "pipes": (4096, ["ShaftPipesA", "ShaftPipesB", "ShaftCrossA", "ShaftCrossB"]),
    "decks": (4096, ["ShaftDeckA", "ShaftDeckB", "ShaftStill"]),
    "heres": (2048, ["ShaftHere1", "ShaftHere2", "ShaftHere3", "ShaftHere4"]),
    "heres2": (2048, ["ShaftHere5", "ShaftHere6", "ShaftHere7", "ShaftHere8"]),
}
AIR = ""  # none of its own: tools/build_dressed.sh shaft light works it out, sun and lamps
BAY, BAYS, HALF, OUT = 12.0, 8, 4.0, 2.35  # as yards.py has them
IN, DEEP = 4.06, 0.30  # how far off the frames' inner faces are, and how far behind those the plate is
EDGE = 3.80  # a wall runs so far to either side, to the columns
HOLE = (4.5, 7.4, 1.6)
PALE, GREY, FRAME, POST = "yard_pale", "yard_grey", "yard_frame", "yard_post"  # POST: whatever carries the whole weight of it, so that one could tell
DADO = 1.24  # up to here it is grey, for boots
PIPES = ((-0.96, 0.17, "lagging"), (-0.46, 0.19, PALE), (0.02, 0.15, "mill_pipe"))  # water out hot, argon, water back: where in x, how fat, of what. Clear of the hoops at the lip
LINE = 0.22  # how far in from the frames they run
OVER = -1.08  # they cross from the one wall to the other so far under a landing
HOLDS = (1.0, 4.1, 7.9)
TIPPED = {"A": 24, "B": 58, "C": -8}  # how each set of fins was left; and one of C's has gone


def wall(k, y=0.0):
    """Wall k of the shaft, 0 to 3 from +x round, as yards.side has it: its x along the wall, +z into the shaft."""
    a = math.radians(k * 90)
    return at(math.cos(a) * IN, y, math.sin(a) * IN, -90 - k * 90)


HERE = wall(3)  # every wall is drawn here, and stands on its own side by its yaw
YAW = {3: 0, 2: 90, 1: 180, 0: -90}


def nut(p, where, r=0.018, mat="steel"):
    """A nut on its washer, as cheap as it can be: there are two thousand of them."""
    p.lathe(mat, where, [(r * 1.9, 0), (r * 1.9, r * 0.28), (r * 1.1, r * 0.28)], 8)
    p.lathe(mat, where, [(r * 1.12, r * 0.28), (r * 1.12, r * 1.2), (0, r * 1.35)], 6)


def quilt(p, w, *a, **b):
    """Cloth over wadding, tied to the plate; cut coarser than in the ship's own rooms, for nobody works here."""
    fit.quilt(p, w, *a, tie=0.42, z=-DEEP + 0.13, fine=2.4, lining="quilt_old", **b)


# --- what they are all built of ----------------------------------------------------------------------------------

def web(p, w, x, y0, y1, wide=0.15, holes=True, mat=FRAME):
    """A frame standing in off the plate: a web with holes to save weight, and a flange along its inner edge."""
    q = w @ at(x, y0)
    high = y1 - y0
    n = int((high - 0.5) / 0.80) if holes else 0
    cut = [[(-DEEP / 2 - 0.01 + a, high / 2 + (k - (n - 1) / 2) * 0.80 + b) for a, b in rounded(0.13, 0.32, 0.062, 2)] for k in range(n)]
    pierced(p, mat, q @ at(yaw=-90), [(-DEEP, 0), (0, 0), (0, high), (-DEEP, high)], cut, 0.018, 0)
    p.box(mat, q @ at(0, high / 2, -0.009), (wide, high, 0.018), 0.004)


def plate(p, w, x0, x1, y0, y1, longs=True):
    """The wall's own plate, grey where boots get to it and pale above."""
    if y0 < DADO < y1:
        plating(p, w, x0, x1, y0, DADO, GREY, -DEEP, longs, (), 1.4)
        y0 = DADO
    plating(p, w, x0, x1, y0, y1, PALE, -DEEP, longs, (2.9, 6.0, 9.1), 1.4)


def bolts(p, w, places, r=0.018):
    for x, y, z in places:
        nut(p, w @ at(x, y, z, 0, FACE), r)


def bracket(p, w, x, y, out, long=0.16):
    """A small folded bracket off the plate, that something stands out on."""
    p.box("steel", w @ at(x, y, -DEEP + out / 2), (0.05, 0.008, out), 0.002)
    p.box("steel", w @ at(x, y - long / 2, -DEEP + 0.006), (0.05, long, 0.010), 0.002)


# --- the bay itself: four columns, and the sills round its foot and its head --------------------------------------------------

def bay():
    p = Raw("ShaftBay")
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (sx * 4.30, sz * 4.30)
            # A box column welded up out of four plates, its corners standing proud of its sides by a finger, as the weld wants.
            loft(p, POST, up(c[0], 0, c[1]), [(1.00, 1.00, 0.03, 0.10), (1.00, 1.00, 0.03, BAY - 0.10)], n=2)
            for a, b, wide, deep in ((-sx * 0.505, 0, 0.022, 0.84), (0, -sz * 0.505, 0.84, 0.022)):
                p.box(POST, at(c[0] + a, BAY / 2, c[1] + b), (wide, BAY - 0.5, deep), 0.006)
            for y, s in ((0.0, 1), (BAY, -1)):  # bolted to the next through a flange, stiffened back to the column
                p.box(POST, at(c[0], y + s * 0.030, c[1]), (1.46, 0.055, 1.46), 0.008)
                for along_x in (True, False):
                    for t in (-0.30, 0.0, 0.30):
                        n = Vector((0, 0, -sz)) if along_x else Vector((-sx, 0, 0))
                        o = Vector((c[0], y, c[1])) + n * 0.515 + (Vector((t, 0, 0)) if along_x else Vector((0, 0, t)))
                        q = at(*o, 0 if along_x else 90)
                        d = (n.z if along_x else n.x)
                        pierced(p, POST, q @ at(yaw=-90), [(0, s * 0.055), (d * 0.205, s * 0.055), (d * 0.205, s * 0.095), (d * 0.03, s * 0.42), (0, s * 0.42)], [], 0.018, 0.003)
                    for t in (-0.46, -0.15, 0.15, 0.46):
                        o = Vector((c[0], y + s * 0.058, c[1])) + (Vector((t, 0, -sz * 0.62)) if along_x else Vector((-sx * 0.62, 0, t)))
                        nut(p, at(*o, 0, 0 if s > 0 else 180), 0.026)
    # The sills: a box beam across from column to column, with a joint of its own in the middle of the seam and a covered gutter.
    for k in range(4):
        w = wall(k)
        for y0, y1 in ((0.0, 0.40), (BAY - 0.40, BAY)):
            s = 1 if y0 == 0 else -1
            p.box(POST, w @ at(0, (y0 + y1) / 2, -0.09), (EDGE * 2 + 0.1, 0.40, 0.30), 0.008)
            p.box(POST, w @ at(0, y1 - 0.009 if s > 0 else y0 + 0.009, -0.02), (EDGE * 2 - 0.02, 0.018, 0.30), 0.004)
            for x in (-2.85, -1.55, 1.55, 2.85):
                p.box(POST, w @ at(x, (y0 + y1) / 2 + s * 0.02, 0.085), (0.014, 0.34, 0.075), 0.002)
            bolts(p, w, [(x, y0 + s * 0.09 if s > 0 else y1 - 0.09, 0.060) for x in (-3.4, -2.4, -2.05, -1.0, 1.0, 2.05, 2.4, 3.4)], 0.019)
    return p.done()


# --- a side the sun comes in by ---------------------------------------------------------------------------------------------

def fins(p, w, which):
    """Three fins across the hole, tipped as somebody last left them. Each turns on a pin at either end, and one rod ties all three. They are painted
    dead black, so as not to throw the sun in the face of whoever was working by them."""
    for j in range(3) if which != "C" else (1, 2):
        m = w @ at(0, 4.0 + 2.0 * j, IN - 4.76) @ at(pitch=TIPPED[which])
        rows = []
        for x in (-2.30, 2.30):
            rows.append([m @ Vector((x, u, v)) for u, v in ((-0.020, -0.33), (0.0, -0.345), (0.022, -0.33), (0.030, -0.05), (0.045, 0.0), (0.030, 0.05), (0.022, 0.33), (0.0, 0.345), (-0.020, 0.33), (-0.022, 0.05), (-0.037, 0.0), (-0.022, -0.05))])
        skin(p, "yard_matt", rows)
        for x in (-1.38, -0.46, 0.46, 1.38):  # pressed ribs, that keep it from drumming
            p.box("yard_matt", m @ at(x, 0.030, 0), (0.030, 0.016, 0.54), 0.004)
        for s in (-1, 1):
            p.lathe("bronze", m @ at(s * 2.30, 0, 0, 0, 0, -90 * s), [(0, -0.02), (0.075, -0.02), (0.075, 0.05), (0.045, 0.06), (0.045, 0.22), (0, 0.22)], 14)
        p.box("steel", m @ at(2.16, 0.10, 0.0), (0.020, 0.24, 0.07), 0.004)
    p.tube("steel", w @ Vector((2.16, 3.6, IN - 4.70)), w @ Vector((2.16, 8.9, IN - 4.70)), 0.022, 10)


def sun(name, which):
    p, w, r = Raw(name), HERE, random.Random(ord(which))
    a, b = HOLE[0] / 2, HOLE[1] / 2
    lo, hi = 6 - b, 6 + b
    for x0, x1 in ((-EDGE - 0.1, -a - 0.30), (a + 0.30, EDGE + 0.1)):
        plate(p, w, x0, x1, 0.38, BAY - 0.38)
    plate(p, w, -a - 0.30, a + 0.30, 0.38, lo - 0.25)
    plate(p, w, -a - 0.30, a + 0.30, hi + 0.25, BAY - 0.38)
    # Doubled round the hole, and the ring the pane was once clamped by: it was taken down when they gave up the air.
    pierced(p, PALE, w @ at(0, 6, -DEEP + 0.004), rounded(a * 2 + 0.66, b * 2 + 0.56, 0.12, 2), [rounded(HOLE[0] - 0.10, HOLE[1] - 0.10, HOLE[2] - 0.05, 9)], 0.024, 0.006)
    bezel(p, FRAME, w @ at(0, 6, -DEEP - 0.10), (HOLE[0] + 0.36, HOLE[1] + 0.36, HOLE[2] + 0.18), (HOLE[0] - 0.14, HOLE[1] - 0.14, HOLE[2] - 0.07), 0.26, 0.014, n=9)
    line = rounded(HOLE[0] + 0.12, HOLE[1] + 0.12, HOLE[2] + 0.06, 5)
    far = 0.0
    for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):  # its bolts, a hand apart, and where one is gone, its hole
        long = math.dist((x0, y0), (x1, y1))
        while far < long:
            t = far / long
            q = w @ at(x0 + (x1 - x0) * t, 6 + y0 + (y1 - y0) * t, -DEEP + 0.160, 0, FACE)
            if r.random() < 0.94:
                nut(p, q, 0.017)
            else:
                p.lathe("shadow", q, [(0.018, 0.0), (0.018, 0.001), (0, 0.001)], 10)
            far += 0.31
        far -= long
    for x in (-3.36, -2.62, 2.62, 3.36):
        web(p, w, x, 0.40, BAY - 0.40)
    for x in (-1.75, -0.875, 0.0, 0.875, 1.75):
        web(p, w, x, 0.40, lo - 0.16, holes=False), web(p, w, x, hi + 0.16, BAY - 0.40, holes=False)
    for y in (lo - 0.16, hi + 0.16):  # a header above the hole and one below, for the frames that stop there
        p.box(FRAME, w @ at(0, y, -DEEP / 2), (5.10, 0.016, DEEP), 0.003), p.box(FRAME, w @ at(0, y, -0.009), (5.10, 0.14, 0.018), 0.004)
    fins(p, w, which)
    # The crank that tips them, at the height of a hand, and its shaft up to the rod.
    p.box("yard_pale", w @ at(2.98, 1.62, -DEEP + 0.10), (0.20, 0.26, 0.20), 0.012)
    p.lathe("tag_red", w @ at(2.98, 1.62, -DEEP + 0.20, 0, FACE), [(0, 0), (0.030, 0), (0.030, 0.05), (0.020, 0.06), (0.020, 0.10), (0, 0.10)], 14)
    p.tube("tag_red", w @ Vector((2.98, 1.62, -DEEP + 0.285)), w @ Vector((2.98, 1.42, -DEEP + 0.285)), 0.012, 10)
    p.tube("steel", w @ Vector((2.98, 1.75, -DEEP + 0.10)), w @ Vector((2.98, 3.45, -DEEP + 0.10)), 0.014, 10)
    p.box("steel", w @ at(2.98, 3.52, -DEEP + 0.08), (0.12, 0.16, 0.16), 0.010)
    p.tube("steel", w @ Vector((2.98, 3.52, -DEEP + 0.10)), w @ Vector((2.16, 3.52, -DEEP + 0.10)), 0.014, 10)
    for y in (2.1, 3.0):
        bracket(p, w, 2.98, y, 0.09)
    return p.done()


# --- the side the pipes are on ---------------------------------------------------------------------------------------------

def held(p, w, y, sign):
    """A joist across two frames, and each pipe held to it by a bolt bent round."""
    channel(p, w @ Vector((-1.30, y, 0.0)), w @ Vector((1.30, y, 0.0)), 0.20, 0.055, 1, 0.012, FRAME)
    bolts(p, w, [(e, y + v, 0.012) for e in (-1.14, 1.14) for v in (-0.055, 0.055)], 0.014)
    for x, rad, mat in PIPES:
        x *= sign
        hoop = [(x - rad - 0.012, 0.004), (x - rad - 0.012, LINE)] + [(x - (rad + 0.012) * math.cos(t * math.pi / 8), LINE + (rad + 0.012) * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(x + rad + 0.012, LINE), (x + rad + 0.012, 0.004)]
        skin(p, "steel", [[w @ Vector((u + a * 0.010, y + b * 0.028, v)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for u, v in hoop])
        bolts(p, w, [(x + e * (rad + 0.012), y, 0.058) for e in (-1, 1)], 0.013)


def pipes(name, turned):
    """What the furnace drank and breathed by. It cannot be one pipe from end to end: the sun has one side of the shaft and then the other, and
    a hundred metres of steel would grow by a hand's length. So at every landing it crosses to the wall behind, and the bend takes it up."""
    p, w = Raw(name), HERE
    plate(p, w, -EDGE - 0.1, EDGE + 0.1, 0.38, BAY - 0.38)
    for x in (-3.36, -2.62, -1.88, -1.14, 1.14, 1.88, 2.62, 3.36):
        web(p, w, x, 0.40, BAY - 0.40)
    top, sign = BAY + OVER - 0.62, -1 if turned else 1
    for x, rad, mat in PIPES:
        x *= sign
        p.pipe(mat, [w @ Vector((x, 0.0, LINE)), w @ Vector((x, top, LINE))], rad, None, 18)
        for y in ((2.55, 9.45) if mat == PALE else (2.95, 9.05)) if mat != "lagging" else ():
            flange(p, w @ Vector((x, y, LINE)), (0, 1, 0), rad, mat, 8, 18)
        if mat == "lagging":  # wrapped in lengths, and taped where they meet
            for y in (0.55, 1.75, 2.9, 5.1, 6.3, 9.0, 10.0):
                strap(p, w @ Vector((x, y, LINE)), (0, 1, 0), rad + 0.002, 0.07, "strap", 18)
    for y in HOLDS:
        held(p, w, y, sign)
    # What goes where. A tap off the argon, for whoever welded here; the cupboard its lamps were switched from.
    if not turned:
        cabinet(p, w @ at(-2.25, 0.46, -DEEP + 0.01), 0.60, 1.62, 0.34, 6, "skin_case", True, None, 1, 0.0, 2)
        loom(p, [w @ Vector(q) for q in ((-2.25, 2.15, -0.14), (-2.25, 3.4, -0.17), (-2.34, 6.0, -0.17), (-2.25, 9.0, -0.17), (-2.25, BAY - 0.42, -0.17))], 6, 11, 0.030, (0.007, 0.013), sides=6, step=0.3)
    else:
        for x in (2.11, 2.39):  # two bottles of argon, strapped in, for the torch
            p.lathe("yard_pale" if x < 2.2 else "mill_orange", w @ at(x, 0.46, -0.10), [(0, 0.0), (0.105, 0.0), (0.125, 0.03), (0.125, 1.22), (0.105, 1.32), (0.05, 1.40), (0.045, 1.47), (0, 1.47)], 18)
            p.lathe("bronze", w @ at(x, 1.93, -0.10), [(0, 0), (0.022, 0), (0.022, 0.07), (0.034, 0.08), (0.034, 0.11), (0, 0.11)], 12)
            p.pipe("copper", [w @ Vector(q) for q in ((x + 0.02, 1.96, -0.10), (x + 0.09, 1.96, -0.10), (x + 0.09, 2.45, -0.10))], 0.006, 0.04, 6)
        p.pipe("copper", [w @ Vector(q) for q in ((2.52, 2.45, -0.10), (1.34, 2.45, -0.10), (1.34, 2.45, LINE), (-PIPES[1][0] + PIPES[1][1] - 0.01, 2.45, LINE))], 0.013, 0.05, 8)
        for y in (0.95, 1.55):
            p.box("strap", w @ at(2.25, y, 0.028), (0.72, 0.045, 0.006), 0.001)
            for e in (-1, 1):
                p.box("steel", w @ at(2.25 + e * 0.36, y, 0.012), (0.014, 0.06, 0.03), 0.002)
        box(p, w @ at(-2.25, 5.6, -DEEP + 0.13), 0.30, 0.42, 0.13, "skin_case", 2, 14)
        loom(p, [w @ Vector(q) for q in ((-2.25, 5.84, -0.16), (-2.25, 7.4, -0.17), (-2.18, 9.6, -0.17), (-2.25, BAY - 0.42, -0.17))], 4, 13, 0.022, (0.007, 0.012), sides=6, step=0.3)
    return p.done()


def cross(name, turned):
    """Under a landing: down through it on the one side, across, and on down the other. Drawn for a landing at 0."""
    p, sign = Raw(name), -1 if turned else 1
    z = (IN - LINE) * sign
    for x, rad, mat in PIPES:
        p.pipe(mat, [(x, 0.02, z), (x, OVER, z), (x, OVER, -z), (x, OVER - 0.62, -z)], rad, rad * 2.6, 18)
        flange(p, (x, OVER - 0.60, -z), (0, 1, 0), rad, mat if mat != "lagging" else FRAME, 8, 18)
        for q in (-1.9, 0.0, 1.9):  # hung from the joists, so that they can slide
            flange(p, (x, OVER, q + 0.55), (0, 0, 1), rad, mat, 8, 18) if q == 0 and mat != "lagging" else None
            strap(p, (x, OVER, q), (0, 0, 1), rad + 0.004, 0.045, "steel", 18)
            p.tube("steel", (x, OVER + rad, q), (x, -0.24, q), 0.009, 8)
            nut(p, at(x, OVER + rad + 0.012, q), 0.014)
        p.lathe("steel", at(x, 0.0, z), [(rad * 1.5 + 0.03, -0.02), (rad * 1.5 + 0.03, 0.012), (rad * 1.5 + 0.02, 0.016), (rad + 0.012, 0.016), (rad + 0.004, 0.05), (rad - 0.002, 0.05)], 20)
    return p.done()


def tray():
    """The cables, in a ladder up the back wall: power for the lamps, and two lines that went to the homes for as long as there were homes to go to."""
    p, w = Raw("ShaftTray"), HERE @ at(3.02, 0, 0.10)
    for s in (-1, 1):
        skin(p, "alu", [[w @ Vector((s * 0.20 + a, y, b)) for a, b in ((0.0, 0.0), (0.004 * s, 0.0), (0.004 * s, 0.066), (-0.014 * s, 0.070), (-0.014 * s, 0.066), (0.0, 0.062))] for y in (0.0, BAY)])
    for k in range(40):
        p.box("alu", w @ at(0, 0.15 + k * 0.30, 0.008), (0.40, 0.028, 0.014), 0.002)
    for y in (0.7, 2.2, 3.7, 5.2, 6.7, 8.2, 9.7, 11.2):
        p.box("steel", w @ at(0.0, y, -0.030), (0.86, 0.045, 0.05), 0.003)
        for x in (-0.36, 0.36):
            nut(p, w @ at(x, y, -0.005, 0, FACE), 0.010)
    loom(p, [w @ Vector((-0.10 + a, y, 0.048)) for y, a in ((0.0, 0.0), (3.0, 0.02), (6.0, -0.01), (9.0, 0.02), (BAY, 0.0))], 7, 3, 0.036, (0.009, 0.017), sides=7, step=0.3)
    loom(p, [w @ Vector((0.10 + a, y, 0.044)) for y, a in ((0.0, 0.0), (3.4, -0.02), (7.0, 0.02), (BAY, 0.0))], 4, 5, 0.026, (0.012, 0.019), sides=7, step=0.3)
    return p.done()


# --- the landings --------------------------------------------------------------------------------------------------------

def landing(name, second):
    """Two thirds of the way across, and open down the +x side. Tread plate on joists, the joists on two girders between the walls."""
    p, r = Raw(name), random.Random(8 + second)
    x0, x1, z = -3.92, 0.88, 3.90
    xs = (x0, -2.34, -0.72, x1 - 0.10) if not second else (x0, -2.72, -1.12, x1 - 0.10)
    q = at(0, -0.008, 0)
    for a, b in zip(xs, xs[1:]):
        for c, e in zip((-z, -1.95, 0.0, 1.95), (-1.95, 0.0, 1.95, z)):
            pierced(p, "mill_deck", up((a + b) / 2, -0.016, (c + e) / 2), rounded(b - a - 0.008, e - c - 0.008, 0.012, 2), [], 0.012, 0)
            for u in (a + 0.06, (a + b) / 2, b - 0.06):
                for v in (c + 0.06, e - 0.06):
                    if r.random() < 0.95:
                        p.lathe("steel", at(u, -0.010, v), [(0.014, 0.0006), (0.011, 0.0024), (0, 0.0020)], 7)
    p.box("rubber", q @ at((x0 + x1) / 2 - 0.05, -0.018, 0), (x1 - x0 - 0.12, 0.010, z * 2 - 0.02), 0)
    for k in range(7):  # joists along the landing
        x = x0 + 0.12 + k * 0.735
        beam(p, (x, -0.030, -z + 0.02), (x, -0.030, z - 0.02), 0.20, 0.10, 0.010, FRAME)
    for s in (-1, 1):  # the girders, deep at the wall where the load comes
        g = at(0, 0, s * 2.5)
        holes = [moved([(0.10 * math.cos(t * math.tau / 14), 0.10 * math.sin(t * math.tau / 14)) for t in range(14)], u, -0.46) for u in (-2.5, -1.75, -0.4, 0.2)]
        pierced(p, POST, g, [(x0, -0.24), (x1 - 0.04, -0.24), (x1 - 0.04, -0.58), (-1.6, -0.66), (x0, -0.98)], holes, 0.020, 0.003)
        for line in (((x0, -0.24), (x1 - 0.04, -0.24)), ((x0, -0.98), (-1.6, -0.66), (x1 - 0.04, -0.58))):
            skin(p, POST, [[g @ Vector((u, v + a, b)) for a, b in ((-0.009, -0.11), (-0.009, 0.11), (0.009, 0.11), (0.009, -0.11))] for u, v in line])
        p.box(POST, at(x0 + 0.02, -0.62, s * 2.5), (0.03, 0.92, 0.46), 0.004)
        for v in (-0.30, -0.52, -0.74, -0.96):
            for e in (-0.17, 0.17):
                nut(p, at(x0 + 0.035, v, s * 2.5 + e, 0, 0, -90), 0.020)
        for u in (-2.9, -1.1, 0.5):
            for e in (-1, 1):
                p.box(POST, g @ at(u, -0.44, e * 0.058), (0.012, 0.36 if u > -2 else 0.44, 0.095), 0.002)
    # The lip everybody went over: an angle, worn bright, bolted through; a stripe painted back from it.
    skin(p, "steel", [[Vector((x1 + u, v, e)) for u, v in ((0.02, -0.004), (0.02, -0.20), (0.004, -0.20), (0.004, -0.022), (-0.12, -0.022), (-0.12, -0.004))] for e in (-z + 0.06, z - 0.06)])
    for k in range(14):
        p.lathe("steel", at(x1 - 0.075, -0.003, -3.55 + k * 7.1 / 13), [(0.016, 0.0), (0.012, 0.003), (0, 0.0026)], 8)
    for k in range(4):
        w = 1.76
        shell(p, "walkline", up(0.48, -0.0095, -2.68 + k * 1.785), (0.11, w, 0.002), 0.004, 0.0006)
    for s in (-1, 1):  # something to hold at either end of it, for whoever is going over
        c = s * (HALF - 0.35)
        for x in (0.74, 0.20):
            p.box("steel", at(x, 0.002, c), (0.15, 0.014, 0.13), 0.004)
            for e in (-0.05, 0.05):
                nut(p, at(x + e, 0.009, c + 0.035), 0.009)
        p.pipe("mill_yellow", [(0.74, 0.0, c), (0.74, 1.10, c), (0.20, 1.10, c), (0.20, 0.0, c)], 0.030, 0.16, 14)
    # The lamp under it, for the landing below: it lives on what the sun leaves. Between two joists, and clear of the pipes that cross there.
    fit.hung_lamp(p, at(-1.86, -0.325, 0, 90), 4.0)
    for c in (-1.45, 1.45):
        p.box("steel", at(-1.86, -0.27, c), (0.40, 0.012, 0.06), 0.002)
        for x in (-2.025, -1.695):
            p.box("steel", at(x, -0.25, c), (0.02, 0.06, 0.06), 0.002)
    box(p, at(-2.335, -0.27, 1.9, 0, 90) @ at(0, 0, 0), 0.22, 0.30, 0.13, "skin_case", 0, 9)
    p.pipe("cable", [(-2.335, -0.34, 1.76), (-2.335, -0.34, 1.60), (-1.865, -0.34, 1.60), (-1.865, -0.36, 1.90)], 0.011, 0.05, 8)
    p.pipe("cable", [(-2.335, -0.34, 2.04), (-2.335, -0.34, 2.25), (-3.60, -0.34, 2.25), (-3.60, -0.34, 3.02), (-3.92, -0.34, 3.02)], 0.013, 0.06, 8)
    # Where boots went: from the lip to the wall, and to the holds.
    for name_, x, c, high, turn in (("boots1", 0.30, 0.55, 1.5, 84), ("boots2", -1.5, -1.1, 1.7, 40), ("boots3", 0.25, -2.6, 1.3, 95)) if not second else (("boots2", 0.28, -0.3, 1.6, 100), ("boots3", -1.9, 1.4, 1.6, 150), ("boots1", 0.2, 2.7, 1.2, 70)):
        mark(p, up(x, 0.0, c, turn), name_, high)
    return p.done()


# --- the bay one comes in at ----------------------------------------------------------------------------------------------

def still():
    """Nothing weighs anything in the middle of it, so it has no floor: two sides, each with a round hole in it, and two open ends with a ring across
    each, that a boat was hauled in by and people were caught by. The pipes stop here, and are capped."""
    p = Raw("ShaftStill")
    for k in (0, 2):
        w = wall(k)
        hole = [(1.55 * math.cos(t * math.tau / 48), 1.55 * math.sin(t * math.tau / 48)) for t in range(48)]
        for x0, x1 in ((-EDGE - 0.1, -1.95), (1.95, EDGE + 0.1)):
            plating(p, w, x0, x1, 0.38, BAY - 0.38, PALE, -DEEP, True, (2.9, 6.0, 9.1), 1.4)
        for y0, y1 in ((0.38, 4.05), (7.95, BAY - 0.38)):
            plating(p, w, -1.95, 1.95, y0, y1, PALE, -DEEP, True, (2.9, 9.1), 1.4)
        pierced(p, PALE, w @ at(0, 6, -DEEP + 0.004), rounded(4.06, 4.06, 0.10, 2), [hole], 0.024, 0.005)
        # A tube right through the wall, a ring of bolts, and a rolled lip at the height of nobody's shin.
        p.lathe("steel", w @ at(0, 6, 0, 0, FACE), [(1.55, -0.50), (1.55, -0.03), (1.565, -0.008), (1.60, 0.0), (1.78, 0.0), (1.79, -0.012), (1.79, -0.05), (1.62, -0.06), (1.62, -DEEP)], 48)
        for t in range(20):
            c = (t + 0.5) * math.tau / 20
            nut(p, w @ at(1.695 * math.cos(c), 6 + 1.695 * math.sin(c), 0.0, 0, FACE), 0.018)
        for t in range(8):  # webs from the ring out to the frames
            c = t * math.tau / 8 + math.tau / 16
            q = w @ at(0, 6) @ at(0, 0, 0, 0, 0, math.degrees(c))
            pierced(p, FRAME, q @ at(0, 0, 0, 0, FACE), [(1.62, -DEEP), (2.02 if t % 4 in (0, 3) else 2.1, -DEEP), (2.0, -DEEP + 0.03), (1.70, -0.07), (1.62, -0.07)], [], 0.014, 0.002)
        for x in (-3.36, -2.68, 2.68, 3.36):
            web(p, w, x, 0.40, BAY - 0.40)
        for x in (-1.95, 1.95):
            web(p, w, x, 0.40, BAY - 0.40)
        for x in (-1.17, -0.39, 0.39, 1.17):
            web(p, w, x, 0.40, 4.0, holes=x in (-1.17, 1.17)), web(p, w, x, 8.0, BAY - 0.40, holes=x in (-1.17, 1.17))
        for y in (4.0, 8.0):
            p.box(FRAME, w @ at(0, y, -DEEP / 2), (3.88, 0.016, DEEP), 0.003), p.box(FRAME, w @ at(0, y, -0.009), (3.88, 0.14, 0.018), 0.004)
        for x, y, ww, h, seed, corner in ((-2.31, 2.3, 0.52, 2.9, 81 + k, None), (-3.02, 7.6, 0.50, 3.4, 82 + k, ("tr", 0.6) if k else None), (0.78, 2.1, 0.60, 2.4, 83 + k, None), (2.31, 9.75, 0.50, 2.2, 84 + k, None), (-0.78, 9.9, 0.60, 2.4, 85 + k, None), (3.02, 3.1, 0.50, 2.8, 86 + k, None)):
            quilt(p, w, x, y, ww, h, seed, fallen=corner, mat=("quilt_grey", "quilt_grey", "quilt_old")[seed % 3])
        for s in (-1, 1):  # bars to pull oneself along by, from the holes to either end
            fit.grab_rail(p, w @ at(s * 2.98, 6.0, 0.0), 1.30, "mill_yellow")
        fit.grab_rail(p, w @ at(0, 8.6, 0.0), 1.9, "mill_yellow"), fit.grab_rail(p, w @ at(0, 3.4, 0.0), 1.9, "mill_yellow")
        box(p, w @ at(2.31, 5.0, -DEEP + 0.13), 0.30, 0.40, 0.13, "skin_case", 2, 3 + k)
        mark(p, w @ at(-2.31, 4.75, -DEEP + 0.13), "dock" if k == 0 else "back", 0.10 if k == 0 else 0.055, 90)
    # The wheel the works' own rope runs over, where yards.py has it, and what it hangs on: two cheeks, off a plate across two frames.
    q = at(OUT + 0.42, 11.0, 0)
    p.lathe("steel", q @ at(0, 0, 0, 0, 90), [(0.10, -0.09), (0.45, -0.09), (0.46, -0.06), (0.40, -0.02), (0.40, 0.02), (0.46, 0.06), (0.45, 0.09), (0.10, 0.09)], 40)
    for s in (-1, 1):
        cheek = [(-0.52, -0.14), (-0.46, -0.32), (-0.30, -0.47), (-0.08, -0.53), (0.30, -0.53), (1.25, -0.62), (1.25, 0.56), (0.30, 0.53), (-0.08, 0.53), (-0.30, 0.47), (-0.46, 0.32), (-0.52, 0.14)]
        pierced(p, FRAME, q @ at(0, 0, s * 0.17), cheek, [[(0.80 + u, v - 0.03) for u, v in rounded(0.42, 0.62, 0.12, 3)]], 0.020, 0.004)
        p.lathe("steel", q @ at(0, 0, s * 0.18, 0, FACE * s), [(0.17, 0), (0.17, 0.02), (0.11, 0.025), (0.11, 0.06), (0.09, 0.07), (0, 0.07)], 20)
        ring_of(p, q @ at(0, 0, s * 0.18, 0, FACE * s), 6, 0.14, 0.010, 0.02)
        for v in (-0.56, 0.50):
            p.box(FRAME, at(IN - 0.12, 11.0 + v, s * 0.27), (0.18, 0.016, 0.18), 0.003)
        for a, b in ((-0.36, 0.40), (0.42, 0.44), (0.42, -0.44), (-0.36, -0.40)):  # stays between the two, that keep the rope in its groove
            p.lathe("steel", q @ at(a, b, s * 0.18, 0, FACE * s), [(0.030, 0), (0.030, 0.014), (0, 0.016)], 6)
    for a, b in ((-0.36, 0.40), (0.42, 0.44), (0.42, -0.44), (-0.36, -0.40)):
        p.tube("steel", q @ Vector((a, b, -0.16)), q @ Vector((a, b, 0.16)), 0.016, 8)
    p.box(FRAME, at(IN - 0.014, 10.92, 0), (0.028, 1.36, 0.98), 0.005)
    bolts(p, wall(0), [(u, 10.92 + v, 0.028) for u in (-0.42, 0.42) for v in (-0.60, -0.20, 0.20, 0.60)], 0.020)
    # And beside it the winch's second switch: two buttons, one over the other, in reach of whoever hangs there by the bar.
    q = at(IN, 8.2, 1.9, -90)
    p.box("steel", q @ at(0, 0, 0.006), (0.44, 0.58, 0.012), 0.004)
    box(p, q @ at(0, 0, 0.012), 0.34, 0.46, 0.178, "skin_case", 2, 21)
    for v in (-0.10, 0.10):
        p.lathe("rubber", q @ at(0, v, 0.19, 0, FACE), [(0.075, 0), (0.072, 0.012), (0.062, 0.014)], 20)
        p.lathe("mill_yellow", q @ at(0, v, 0.19, 0, FACE), [(0.060, 0), (0.060, 0.030), (0.052, 0.038), (0, 0.040)], 20)
    # The rings, out in front of either open end, on four legs each off the columns.
    for s in (-1, 1):
        z = s * (HALF + 2.4)
        for r_, rad, back, mat in ((3.1, 0.085, 0.0, "mill_yellow"), (3.5, 0.20, 0.5, FRAME)):
            p.lathe(mat, at(0, 6, z - s * back, 0, FACE), [(r_ + rad * math.cos(t * math.tau / 14), rad * math.sin(t * math.tau / 14)) for t in range(15)], 52)
        for t in range(12):
            c = math.radians(15 + 30 * t)
            a, b = Vector((3.1 * math.cos(c), 6 + 3.1 * math.sin(c), z)), Vector((3.5 * math.cos(c), 6 + 3.5 * math.sin(c), z - s * 0.5))
            p.tube("steel", a, b, 0.035, 10), p.lathe("steel", along(a, b - a), [(0.105, -0.05), (0.115, -0.045), (0.115, 0.045), (0.105, 0.05)], 14)
        for t in range(6):  # the great one was brought here in six lengths
            c = math.radians(30 + 60 * t)
            flange(p, (3.5 * math.cos(c), 6 + 3.5 * math.sin(c), z - s * 0.5), (-math.sin(c), math.cos(c), 0), 0.20, FRAME, 10, 16)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = Vector((sx * 4.30, 6 + sy * 4.6, s * 4.5)), Vector((sx * 2.5, 6 + sy * 2.5, z - s * 0.5))
                way = (b - a).normalized()
                for e in (-1, 1):
                    side = way.cross(Vector((0, 0, 1))).normalized() * 0.16 * e
                    p.tube(FRAME, a + side, b - way * 0.15 + side * 0.6, 0.055, 12)
                for t in (0.25, 0.5, 0.75):
                    c = a.lerp(b, t)
                    f = 1 - 0.4 * t
                    side = way.cross(Vector((0, 0, 1))).normalized() * 0.16 * f
                    p.tube(FRAME, c - side, c + side, 0.026, 8)
                p.box(FRAME, at(sx * 4.30, 6 + sy * 4.6, s * 4.80), (0.62, 0.62, 0.05), 0.006)
                for u in (-0.23, 0.23):
                    for v in (-0.23, 0.23):
                        nut(p, at(sx * 4.30 + u, 6 + sy * 4.6 + v, s * 4.825, 0, FACE if s > 0 else -FACE), 0.020)
    # Where the three pipes out of the bay below stop. They went on to the homes, until it parted; whoever was left shut each with a blind plate, and
    # put a cock in it to bleed it by. That bay has them the other way about.
    w = wall(1)
    held(p, w, 0.17, -1)
    for x, rad, mat in PIPES:
        x, low, high = -x, OVER - 0.62, 0.62
        p.pipe(mat, [w @ Vector((x, low, LINE)), w @ Vector((x, high, LINE))], rad, None, 18)
        skin_ = mat if mat != "lagging" else FRAME
        flange(p, w @ Vector((x, low + 0.02, LINE)), (0, 1, 0), rad, skin_, 8, 18)
        if mat == "lagging":
            strap(p, w @ Vector((x, -0.75, LINE)), (0, 1, 0), rad + 0.002, 0.07, "strap", 18), strap(p, w @ Vector((x, 0.50, LINE)), (0, 1, 0), rad + 0.002, 0.07, "strap", 18)
        q, out = w @ at(x, high, LINE), rad * 1.16 + 0.045
        p.lathe(skin_, q, [(rad, -0.05), (rad + 0.012, -0.034), (out, -0.030), (out, 0.0)], 18)
        p.lathe("steel", q, [(out, 0.003), (out, 0.030), (out - 0.008, 0.036), (0, 0.036)], 18)
        ring_of(p, q @ at(0, 0.034, 0), 8, (rad + out) / 2 + 0.006, 0.015)
        p.tube("steel", q @ Vector((0, 0.03, 0)), q @ Vector((0, 0.15, 0)), 0.016, 8)
        p.lathe("bronze", q @ at(0, 0.13, 0), [(0, 0), (0.030, 0), (0.030, 0.05), (0.018, 0.06), (0.018, 0.09), (0, 0.09)], 10)
        p.box("steel", q @ at(0.05, 0.16, 0, 0, 0, 12 + 70 * (mat == PALE)), (0.13, 0.012, 0.022), 0.003)
    return p.done()


# --- the floor at the bottom ------------------------------------------------------------------------------------------------

def foot():
    """The floor over the furnace house, and a round way through it. Its lid was thrown right back, and left: soot came up by it for as long as the
    furnace was hot, and lies as it fell when there was still weight and no wind."""
    p = Raw("ShaftFoot")
    ring = moved([(1.60 * math.cos(t * math.tau / 56), 1.60 * math.sin(t * math.tau / 56)) for t in range(56)], OUT, 0)
    pierced(p, "yard_grey", up(0, -0.02, 0), rounded(8.36, 8.36, 0.06, 2), [ring], 0.035, 0)
    # Tread plate over that, but for a collar's width about the hole and under the lid.
    for a, b in ((-3.92, -3.05),):
        for c, e in ((-3.9, -1.3), (-1.3, 1.3), (1.3, 3.9)):
            pierced(p, "mill_deck", up((a + b) / 2, 0.004, (c + e) / 2), rounded(b - a - 0.01, e - c - 0.01, 0.012, 2), [], 0.012, 0)
    for a, b in ((-3.05, -1.0), (-1.0, 1.05), (1.05, 3.9)):
        for s in (-1, 1):
            c, e = 2.08, 3.9
            pierced(p, "mill_deck", up((a + b) / 2, 0.004, s * (c + e) / 2), rounded(b - a - 0.01, e - c - 0.01, 0.012, 2), [], 0.012, 0)
            for u in (a + 0.07, (a + b) / 2, b - 0.07):
                for v in (c + 0.07, e - 0.07):
                    p.lathe("steel", at(u, 0.010, s * v), [(0.014, 0.0006), (0.011, 0.0024), (0, 0.0020)], 7)
    # And between that and the hole four plates cut to the curve, each held down along its own edges.
    for q in range(4):
        sx, sz = (1, 1, -1, -1)[q], (1, -1, -1, 1)[q]
        far = 3.9 - OUT if sx > 0 else 1.0 + OUT
        curve = [(1.93 * math.cos(k * math.pi / 32), 1.93 * math.sin(k * math.pi / 32)) for k in range(17)]
        curve = [(max(x, 0.006), max(z, 0.006)) for x, z in curve]
        shape = [(sx * x, sz * z) for x, z in [*curve, (0.006, 2.07), (far, 2.07), (far, 0.006)]] if far > 1.95 else None
        if shape is None:  # the wall is nearer than the ring is wide on that side
            shape = [(sx * x, sz * z) for x, z in [*[c for c in curve if c[0] < far], (0.006, 2.07), (far, 2.07)]]
        shape = shape if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1])) > 0 else shape[::-1]
        pierced(p, "mill_deck", up(OUT, 0.004, 0), shape, [], 0.012, 0)
        if sx < 0:
            pierced(p, "mill_deck", up(-2.025, 0.004, sz * 1.0375), rounded(2.04, 2.065, 0.012, 2), [], 0.012, 0)
        for x, z in ((0.08, 2.0), (far * 0.5, 2.0), (far - 0.08, 2.0), (far - 0.08, 1.45)):
            p.lathe("steel", at(OUT + sx * x, 0.010, sz * z), [(0.014, 0.0006), (0.011, 0.0024), (0, 0.0020)], 7)
    p.lathe("steel", at(OUT, 0, 0), [(1.56, -0.42), (1.56, 0.03), (1.575, 0.055), (1.61, 0.07), (1.86, 0.07), (1.885, 0.055), (1.90, 0.02), (1.90, 0.0)], 56)
    p.lathe("rubber", at(OUT, 0.070, 0), [(1.645, 0.0), (1.65, 0.010), (1.675, 0.010), (1.68, 0.0)], 56)
    for t in range(16):
        c = (t + 0.5) * math.tau / 16
        nut(p, at(OUT + 1.78 * math.cos(c), 0.07, 1.78 * math.sin(c)), 0.024)
    # The lid, lying on its back: a dished plate, ribbed, its seal looking up at whoever comes down.
    lid = at(OUT - 3.75, 0.0, 0)
    p.lathe("steel", lid, [(1.50, 0.0), (1.50, 0.105), (1.485, 0.12), (1.36, 0.12), (1.345, 0.112), (1.30, 0.112), (1.285, 0.12), (1.24, 0.12), (1.22, 0.10), (0.75, 0.085), (0.26, 0.082), (0, 0.082)], 56)
    p.lathe("rubber", lid, [(1.345, 0.110), (1.340, 0.122), (1.305, 0.122), (1.30, 0.110)], 56)
    p.lathe(FRAME, lid, [(0.26, 0.08), (0.26, 0.15), (0.24, 0.165), (0.10, 0.165), (0.10, 0.20), (0.075, 0.21), (0, 0.21)], 28)
    for t in range(8):
        c = t * math.tau / 8 + 0.2
        q = lid @ at(0, 0, 0, -math.degrees(c))
        pierced(p, FRAME, q, [(0.24, 0.08), (1.20, 0.10), (1.20, 0.125), (0.70, 0.155), (0.24, 0.16)], [], 0.018, 0.003)
    for t in range(8):  # its dogs, drawn back; one has been left out
        c = (t + 0.5) * math.tau / 8 + 0.2
        q = lid @ at(0, 0.135, 0, -math.degrees(c))
        far = 1.30 if t != 3 else 1.44
        p.box("steel", q @ at(far - 0.16, 0, 0), (0.34, 0.03, 0.07), 0.006), p.box("bronze", q @ at(1.05, 0.0, 0), (0.09, 0.055, 0.12), 0.008)
    for s in (-0.8, 0.8):  # what it turned on
        p.box(FRAME, at(OUT - 1.95, 0.07, s), (0.52, 0.14, 0.30), 0.012)
        for e in (-0.11, 0.11):
            pierced(p, FRAME, at(OUT - 2.02, 0.14, s + e), [(-0.16, 0), (0.16, 0), (0.09, 0.15), (-0.09, 0.15)], [], 0.03, 0.004)
        p.lathe("bronze", at(OUT - 2.02, 0.235, s, 0, FACE), [(0, -0.16), (0.045, -0.16), (0.045, 0.16), (0, 0.16)], 14)
        skin(p, "steel", [[Vector((OUT + a, b + v, s + u)) for u, v in ((-0.08, 0), (0.08, 0), (0.08, 0.045), (-0.08, 0.045))] for a, b in ((-2.02, 0.215), (-2.35, 0.19), (-2.62, 0.14), (-3.35, 0.125))])
        for e in (-0.18, 0.18):
            nut(p, at(OUT - 1.80, 0.14, s + e * 0.6), 0.018)
    p.box(FRAME, at(OUT + 1.66, 0.13, 0), (0.44, 0.26, 2.2), 0.016)  # what it closed against, where the ring runs into the wall
    for s in (-0.8, 0.0, 0.8):
        p.box("rubber", at(OUT + 1.42, 0.17, s), (0.06, 0.12, 0.26), 0.012)
    # Grey water has no business here; soot has.
    for name_, x, z, high, turn in (("soot1", 0.52, 2.50, 1.7, 20), ("soot2", 0.2, -2.6, 1.9, 170), ("soot3", 2.9, 2.75, 1.6, 95), ("soot2", 3.0, -2.8, 1.7, 260), ("boots2", -1.6, 2.9, 1.6, 95), ("boots1", -2.1, -2.75, 1.5, 80), ("boots3", -3.45, 0.3, 1.2, 10)):
        mark(p, up(x, 0.01, z, turn), name_, high)
    mark(p, lid @ up(0.0, 0.17, 0.0, -90), "lid", 0.14)
    mark(p, up(-0.2, 0.01, 3.55, 0), "pours", 0.17)
    return p.done()


# --- what was hung, bolted and patched on in each, no two bays alike ----------------------------------------------------------------

def hung():
    """What is on the walls of every bay beside what holds it up: cloth, covers, patches, boxes, studs that cloth once hung on, a run of pipe. All
    drawn by lot, and drawn again whenever another bay already has that kind of thing there: eight bays one climbs down past, one after another,
    are the one place where a copy is sure to be seen. Gives (wall, kind, x, y, wide, high, seed) for each."""
    r, out = random.Random(41), {}
    # How much there is in each. Two were stripped, for the cloth was wanted elsewhere.
    many = {1: (4, 3, 2, 4), 2: (2, 5, 4, 2), 3: (5, 2, 1, 5), 4: (3, 4, 5, 3), 5: (0, 1, 2, 1), 6: (4, 3, 4, 4), 7: (3, 2, 0, 3), 8: (2, 4, 3, 2)}
    kinds = ("cloth", "cloth", "cloth", "cloth", "patch", "cover", "box", "studs", "studs", "run", "run")

    def taken(k, wall_, x, y, high):
        """Where something stands already: the crank, the number, what each bay has of its own, what the pipe walls all have."""
        up_ = lambda a, b: y - high / 2 < b and y + high / 2 > a
        if wall_ != "pipe":
            return x > 2.5 and up_(1.25, 3.7) or k == 4 and wall_ == 0 and (up_(2.9, 3.3) or up_(5.8, 6.2) or up_(8.7, 9.1))
        odd = k % 2  # its pipes are on wall 1, and that is ShaftPipesB
        if (x > 1.8 and x < 2.5 if odd else -2.5 < x < -1.8) and up_(2.5, 3.8):
            return True
        if odd and 1.8 < x < 2.5 and up_(0.0, 2.6) or odd and -2.5 < x < -1.8 and up_(5.2, 12.0) or not odd and -2.5 < x < -1.8 or odd and 1.2 < x < 1.8 and up_(2.3, 2.6):
            return True
        own = {1: ((2.25, 4.0, 4.6), (2.99, 1.6, 2.2)), 2: ((2.99, 0.9, 2.5),), 3: ((-1.51, 0.4, 1.8),), 6: ((2.99, 0.4, 2.6), (2.25, 1.0, 2.2)), 7: ((-2.99, 0.0, 1.3), (-2.25, 0.0, 1.3))}.get(k, ())
        return any(abs(x - a) < 0.4 and up_(b, c) for a, b, c in own)

    def like(k, wall_, kind, x, y, high):
        for (j, w2), had in out.items():
            for kind2, x2, y2, _, high2, _ in had:
                if (w2 == "pipe") != (wall_ == "pipe") or abs(x - x2) > 0.3 and j != k or j == k and w2 != wall_ or abs(x - x2) > 0.3:
                    continue
                shared = min(y + high / 2, y2 + high2 / 2) - max(y - high / 2, y2 - high2 / 2)
                if j == k and shared > -0.10 or j != k and w2 == wall_ and kind == kind2 and shared > 0.35 * min(high, high2):
                    return True
        return False

    for k in range(1, 9):
        for wall_, n in zip((0, 2, "third", "pipe"), many[k]):
            had = out.setdefault((k, wall_), [])
            for _ in range(4000):
                if len(had) >= n:
                    break
                kind = r.choice(kinds)
                if wall_ == "pipe":
                    x, wide, lo, hi = r.choice((-2.99, -2.25, -1.51, 1.51, 2.25, 2.99)), 0.58, 0.50, 11.5
                else:
                    x, wide, lo, hi = r.choice(((-2.99, 0.58, 0.50, 11.5), (2.99, 0.58, 0.50, 11.5), *((x, 0.72, *f) for x in (-1.31, -0.44, 0.44, 1.31) for f in ((0.52, 2.06), (9.94, 11.48)))))
                high = {"cloth": r.uniform(1.0, 3.2), "patch": r.uniform(0.35, 0.75), "cover": r.uniform(0.7, 1.3), "box": 0.42, "studs": r.uniform(1.2, 2.6), "run": hi - lo}[kind]
                high = min(high, hi - lo)
                low = r.random() < 0.65  # most of it where hands came
                y = r.uniform(lo + high / 2, min(hi, 4.6) - high / 2) if low and min(hi, 4.6) - lo > high else r.uniform(lo + high / 2, hi - high / 2)
                if not (taken(k, wall_, x, y, high) or like(k, wall_, kind, x, y, high)):
                    had.append((kind, x, y, wide, high, r.randrange(1000)))
    return out


HUNG = hung()


def dressed(p, k):
    third, pipe = (3, 1) if k % 2 else (1, 3)
    for (j, wall_), had in HUNG.items():
        if j != k:
            continue
        w = wall({"third": third, "pipe": pipe}.get(wall_, wall_))
        for kind, x, y, wide, high, seed in had:
            r, z = random.Random(seed), -DEEP + 0.13
            if kind == "cloth":
                fallen = (r.choice(("tl", "tr", "tl", "tr", "bl", "br")), r.uniform(0.25, 0.7)) if r.random() < 0.3 and high > 1.1 else None
                quilt(p, w, x, y, wide - r.choice((0.0, 0.0, 0.10)), high, seed, fallen=fallen, mat=r.choice(("quilt_grey", "quilt_grey", "quilt_old")))
            elif kind == "patch":  # a hole, mended with what there was
                a, tip = r.uniform(0.36, wide - 0.06), r.uniform(-4, 4)
                q = w @ at(x + r.uniform(-0.5, 0.5) * (wide - 0.06 - a), y, z - 0.005, 0, 0, tip)
                shell(p, r.choice(("steel", "yard_grey", "yard_frame")), q, (a, high, 0.014), 0.04, 0.004)
                n = max(2, round(high / 0.24))
                for i in range(n):
                    for e in (-1, 1):
                        nut(p, q @ at(e * (a / 2 - 0.05), -high / 2 + 0.05 + (high - 0.10) * i / (n - 1), 0.007, 0, FACE), 0.010)
            elif kind == "cover":  # what is behind the plate is got at by this
                shell(p, r.choice(("yard_pale", "yard_grey", "yard_grey")), w @ at(x, y, z), (wide - 0.06, high, 0.03), 0.03, 0.008)
                bolts(p, w, [(x + u * (wide / 2 - 0.07), y + v * (high / 2 - 0.06), z + 0.015) for u in (-1, 1) for v in (-1, 0, 1)], 0.012)
                if r.random() < 0.6:
                    p.pipe("steel", [w @ Vector((x + a, y + r.choice((-0.1, 0.1)) * 0 + 0.02, z + b)) for a, b in ((-0.09, 0.012), (-0.09, 0.07), (0.09, 0.07), (0.09, 0.012))], 0.009, 0.02, 8)
            elif kind == "box":
                wide_ = r.uniform(0.22, 0.38)
                box(p, w @ at(x, y, z), wide_, r.uniform(0.28, high), 0.12, r.choice(("skin_case", "skin_case", "yard_grey")), 0, seed)
                for e in (-0.05, 0.05) if r.random() < 0.6 else (0.0,):  # and its lines, into the sill
                    p.pipe("mill_pipe", [w @ Vector((x + e, y - 0.10, z + 0.05)), w @ Vector((x + e, 0.41 if y < 5 else 9.9 if abs(x) < 2 else 0.41, z + 0.05))], 0.011, None, 8)
            elif kind == "studs":  # cloth hung here, and was taken for somewhere else
                n, gone = max(2, round(high / 0.42)), r.uniform(0.1, 0.3)
                for i in range(n):
                    for e in (-0.42, 0.0, 0.42):
                        if r.random() > gone:
                            p.lathe("steel", w @ at(x + e * wide, y - high / 2 + high * i / (n - 1), z - 0.012, 0, FACE), [(0.016, 0.0), (0.016, 0.004), (0.006, 0.006), (0.006, 0.045), (0, 0.046)], 8)
                if r.random() < 0.5:
                    quilt(p, w, x + 0.06, y + high / 2 - 0.15, wide - 0.22, 0.26, seed, mat="quilt_old")  # but for a strip that would not come
            else:  # a run of pipe from sill to sill, or as far as the hole, and what holds it
                lo, hi = y - high / 2 - 0.09, y + high / 2 + 0.09
                many = r.choice((1, 2, 2, 3))
                for j_ in range(many):
                    rad = r.choice((0.013, 0.017, 0.024))
                    p.pipe(r.choice(("mill_pipe", "steel", "copper", "yard_frame")), [w @ Vector((x - 0.12 + j_ * 0.085, a, z + 0.06)) for a in (lo, hi)], rad, None, 10)
                for i in range(max(2, round(high / 1.35))):
                    n = max(2, round(high / 1.35))
                    p.box("steel", w @ at(x - 0.12 + (many - 1) * 0.0425, lo + 0.25 + (hi - lo - 0.5) * i / (n - 1), z + 0.03), (many * 0.085 + 0.07, 0.03, 0.07), 0.003)


# --- what was left in each, so that nobody has to count ---------------------------------------------------------------------------

def number(p, k, w, x, y):
    """Which landing it is, a board of its own on two frames, and what it bears."""
    shell(p, "skin_white", w @ at(x, y, 0.012), (0.80, 0.86, 0.018), 0.03, 0.004)
    bolts(p, w, [(x + a, y + b, 0.021) for a in (-0.36, 0.36) for b in (-0.38, 0.38)], 0.009)
    mark(p, w @ at(x, y + 0.08, 0.022), f"n{k}", 0.50)
    mark(p, w @ at(x, y - 0.32, 0.022), f"bears{k}", 0.105)


def heres():
    """One thing in every bay that is in no other. Each is drawn as its own bay has it: k from 1, the odd ones with their pipes on +z."""
    for k in range(1, 9):
        p = Raw(f"ShaftHere{k}")
        w = wall(1 if k % 2 else 3)  # the wall its pipes are on
        back = wall(2)
        dressed(p, k)
        number(p, k, w, 2.25 if k % 2 else -2.99 + 0.74, 3.05 if k % 2 else 3.3)
        if k < 8:
            mark(p, w @ at(PIPES[1][0] * (-1 if k % 2 else 1), 5.6, LINE + PIPES[1][1] + 0.01), f"v{k}", 0.13)
        if k == 1:  # the way back, and what this was
            mark(p, w @ at(2.25, 4.3, -DEEP + 0.13), "maker", 0.20, 0.6)
            shell(p, "steel", w @ at(2.99, 1.9, -DEEP + 0.135), (0.50, 0.36, 0.012), 0.02, 0.003), mark(p, w @ at(2.99, 1.9, -DEEP + 0.145), "back", 0.045)
        elif k == 2:  # a coil of line on a peg, with its end made fast
            q = w @ at(2.99, 1.75, 0.0)
            p.lathe("steel", q @ at(0, 0.14, 0, 0, FACE), [(0, -0.25), (0.03, -0.25), (0.03, 0.14), (0.05, 0.15), (0.05, 0.17), (0, 0.17)], 12)
            for j in range(6):
                rr = 0.20 + 0.012 * (j % 3)
                p.pipe("cable_pale", [q @ Vector((rr * math.cos(t * math.tau / 24), 0.14 - rr * 1.25 + rr * 1.35 * math.sin(t * math.tau / 24), 0.03 + j * 0.017)) for t in range(25)], 0.009, None, 6)
            mark(p, w @ at(2.99, 2.30, -DEEP + 0.13), "rope", 0.11)
        elif k == 3:  # a crib of tools, its lid open, nothing in it but the shapes of them
            q = w @ at(-1.51, 0.95, 0.0)
            for a, b, c in (((0, 0, 0.17), (0.62, 0.02, 0.34), 0.003), ((0, 0.34, 0.01), (0.62, 0.68, 0.02), 0.003), ((-0.30, 0.20, 0.17), (0.02, 0.40, 0.34), 0.003), ((0.30, 0.20, 0.17), (0.02, 0.40, 0.34), 0.003), ((0, 0.12, 0.335), (0.62, 0.24, 0.02), 0.003)):
                p.box("yard_grey", q @ at(*a), b, c)
            for j, long in enumerate((0.30, 0.24, 0.34, 0.20)):
                p.box("shadow", q @ at(-0.21 + j * 0.14, 0.46, 0.022), (0.035, long, 0.003), 0)
            p.box("steel", q @ at(0.10, 0.05, 0.17, 35), (0.03, 0.025, 0.24), 0.005)  # and one spanner after all
            p.lathe("steel", q @ at(0.17, 0.05, 0.27), [(0.028, -0.012), (0.045, -0.012), (0.045, 0.012), (0.028, 0.012)], 10)
        elif k == 4:  # the window that was plated over from outside: it is braced from within
            for y in (3.1, 6.0, 8.9):
                a, b = wall(0) @ Vector((-2.62, y, 0.03)), wall(0) @ Vector((2.62, y, 0.03))
                p.box(FRAME, aim(a, b), (0.09, 5.4, 0.14), 0.006)
                bolts(p, wall(0), [(x, y + v, 0.075) for x in (-2.62, 2.62) for v in (-0.04, 0.04)], 0.014)
            for x in (-1.2, 1.2):
                p.box("steel", wall(0) @ at(x, 6.0, -0.06), (0.12, 6.0, 0.05), 0.006)
            mark(p, wall(0) @ at(0.0, 3.1, 0.105), "holed", 0.10)
            q = wall(0) @ at(-0.44, 1.32, 0.0)  # a hose on its drum, across two frames
            for e in (-0.24, 0.24):
                p.box(FRAME, q @ at(0, e, 0.012), (1.02, 0.07, 0.024), 0.003), bolts(p, q, [(a, e, 0.024) for a in (-0.44, 0.44)], 0.012)
            p.box("steel", q @ at(0, 0, 0.034), (0.16, 0.60, 0.020), 0.004)
            for z in (0.055, 0.215):
                p.lathe("yard_grey", q @ at(0, 0, z, 0, FACE), [(0, -0.006), (0.30, -0.006), (0.315, 0.0), (0.30, 0.006), (0, 0.006)], 32)
            for j in range(4):
                p.pipe("rubber", [q @ Vector(((0.262 - 0.004 * (j % 2)) * math.cos(t * math.tau / 28), (0.262 - 0.004 * (j % 2)) * math.sin(t * math.tau / 28), 0.080 + j * 0.036)) for t in range(29)], 0.018, None, 7)
            p.lathe("steel", q @ at(0, 0, 0.215, 0, FACE), [(0.055, 0.0), (0.055, 0.020), (0.030, 0.026), (0.030, 0.050), (0, 0.052)], 12)
            p.pipe("rubber", [q @ Vector(v) for v in ((0.262, 0.0, 0.188), (0.268, -0.30, 0.190), (0.20, -0.52, 0.12), (0.10, -0.62, 0.05), (0.10, -0.90, 0.02))], 0.018, 0.08, 8)
            p.lathe("bronze", q @ at(0.10, -0.86, 0.02, 0, 180), [(0.018, -0.02), (0.027, 0.0), (0.027, 0.05), (0.020, 0.06), (0.020, 0.10), (0, 0.10)], 10)
        elif k == 5:  # a splice in the cables, in a box with its lid wired on
            q = back @ at(3.02, 1.75, 0.16)
            loft(p, "skin_case", q, [(0.50, 0.70, 0.02, 0.0), (0.50, 0.70, 0.02, 0.15), (0.46, 0.66, 0.02, 0.16)], n=2)
            for e in (-0.22, 0.22):
                p.pipe("steel", [q @ Vector((-0.26, e, 0.02)), q @ Vector((-0.26, e, 0.17)), q @ Vector((0.26, e + 0.03, 0.17)), q @ Vector((0.26, e, 0.02))], 0.004, 0.02, 6)
            mark(p, q @ at(0, 0.0, 0.165), "tray", 0.15)
        elif k == 6:  # a lamp somebody meant to change, and the count they kept
            q = w @ at(2.62, 0.0, 0.0)
            fit.hung_lamp(p, w @ at(3.18, 1.55, 0.10, 0, 0, 90) @ at(0, 0, 0), 1.6, False)
            for y in (0.95, 2.1):
                p.box("strap", w @ at(3.18, y, 0.09), (0.30, 0.04, 0.19), 0.004)
            mark(p, w @ at(2.44, 1.55, -DEEP + 0.13), "spare", 0.055, 90)
            q = wall(0) @ at(0.44, 0.43, 0.0)  # bottles in a rack, one short
            for y in (0.42, 1.10):
                p.box(FRAME, q @ at(0, y, 0.015), (1.04, 0.08, 0.030), 0.003), bolts(p, q, [(a, y, 0.030) for a in (-0.455, 0.455)], 0.012)
                p.box("strap", q @ at(-0.13, y, 0.268), (0.62, 0.045, 0.006), 0.001)
                for e in (-0.44, 0.18):
                    p.box("strap", q @ at(e, y, 0.148), (0.006, 0.045, 0.240), 0.001)
            p.box(FRAME, q @ at(0, 0.02, 0.15), (0.96, 0.030, 0.30), 0.004)
            for j, x_ in enumerate((-0.31, -0.05)):
                p.lathe(("yard_pale", "yard_grey")[j], q @ at(x_, 0.036, 0.150), [(0.0, 0.0), (0.105, 0.0), (0.112, 0.02), (0.112, 1.16 - j * 0.02), (0.085, 1.25 - j * 0.02), (0.045, 1.30 - j * 0.02), (0.036, 1.33 - j * 0.02)], 22)
                p.lathe("bronze", q @ at(x_, 1.36 - j * 0.02, 0.150), [(0.026, -0.02), (0.026, 0.03), (0.016, 0.035), (0.016, 0.075), (0, 0.075)], 10), p.box("tag_red", q @ at(x_, 1.44 - j * 0.02, 0.150, 30 + 50 * j), (0.09, 0.014, 0.022), 0.003)
        elif k == 7:  # bricks for the furnace, stacked against the wall in a frame, a few gone
            r = random.Random(7)
            for ix in range(4):
                for iz in range(2):
                    for iy in range(5 if ix < 3 else 3):
                        p.box("tile_new" if r.random() < 0.8 else "tile", w @ at(-2.95 + ix * 0.245 + r.uniform(-0.006, 0.006), 0.075 + iy * 0.122, 0.16 + iz * 0.125, r.uniform(-1.5, 1.5)), (0.232, 0.116, 0.114), 0.004)
            for x in (-3.10, -2.08):
                p.box(FRAME, w @ at(x, 0.36, 0.22), (0.03, 0.72, 0.30), 0.004)
            p.box(FRAME, w @ at(-2.59, 0.30, 0.375), (1.05, 0.05, 0.012), 0.003)
            mark(p, w @ at(-2.62, 1.02, 0.02), "bricks", 0.12)
        else:  # over the way down: who may go
            mark(p, wall(0) @ at(0.0, 1.25, 0.02), "down", 0.10)
            q = wall(3)
            cabinet(p, q @ at(2.25, 0.02, -DEEP + 0.01) if k % 2 else q @ at(2.99, 0.40, -DEEP + 0.01), 0.60, 1.55, 0.36, 19, "yard_grey", True, None, 1, 0.0, 3)
        p.done()


def sun_on(k, side_):
    """Which of the three window walls stands on a side of bay k: no two alike next to one another, nor face to face."""
    return "ABC"[(k + {2: 0, 0: 1}.get(side_, 2)) % 3]


def stands():
    """Every piece and every place it stands in, told from the still point: x, y, z and yaw."""
    out = {"ShaftBay": [(0, -6, 0, 0)], "ShaftStill": [(0, -6, 0, 0)], "ShaftTray": []}
    for k in range(BAYS):
        y, even = -BAY * (k + 1.5), k % 2 == 0
        add = lambda n, yaw=0: out.setdefault(n, []).append((0, y, 0, yaw))  # noqa: B023, E731
        add("ShaftBay")
        for side_ in (2, 0, 3 if even else 1):
            add("ShaftSun" + sun_on(k, side_), YAW[side_])
        add("ShaftPipesB" if even else "ShaftPipesA", YAW[1 if even else 3])
        add("ShaftTray", YAW[2])
        if k < BAYS - 1:
            add("ShaftDeck" + "AB"[k % 2])
            add("ShaftCrossA" if even else "ShaftCrossB")
        else:
            add("ShaftFoot")
        add(f"ShaftHere{k + 1}")
    return out


def eyes_of(ob):
    """From within the shaft, wherever a droid can hang on in it; and for the bay one comes in at, from outside it too."""
    from landing import round_about
    y = {"ShaftStill": -6}.get(ob.name)
    out = [Vector((x, -z, ob.matrix_world.translation.z + h)) for x in (-3.4, 0.0, 3.4) for z in (-3.4, 0.0, 3.4) for h in (-10.5, -4.0, -1.6, 0.7, 1.7, 3.6, 6.0, 8.4, 10.6, 14.0) if abs(x) + abs(z) < 6]
    return out + (round_about(ob) if y is not None else [])


def main(out):
    start()
    marks_of("shaft")
    bay()
    for which in "ABC":
        sun("ShaftSun" + which, which)
    pipes("ShaftPipesA", False), pipes("ShaftPipesB", True), cross("ShaftCrossA", False), cross("ShaftCrossB", True), tray()
    landing("ShaftDeckA", 0), landing("ShaftDeckB", 1), still(), foot(), heres()
    places = stands()
    bpy.context.scene["passing"] = json.dumps({n: ["ShaftHere"] for n in ("frames", "suns", "pipes")})
    finish(out, places, (), PAGES, [], {}, eyes_of)
    into = Path(__file__).resolve().parents[2] / "assets/models/shaft"
    into.mkdir(parents=True, exist_ok=True)
    (into / "stands.json").write_text(json.dumps(places))
    print("wrote", into / "stands.json", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
