"""What stands and lies about in Mill Hall 4 where the landing's walls are behind it: the cell, the droids' stalls, the ship's rack of cores,
and what has come off things. Drawn as tools/blender/landing.py draws, over the older pieces of the same names in mill_props.py.

blender --background --factory-startup --python tools/blender/loose.py -- <work.blend>
Every one keeps the size, the middle and the sockets the game knows it by. Sheet is as thin as sheet: 2 to 4 mm, its edges folded.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

from fit import Raw  # noqa: E402
from landing import channel, finish  # noqa: E402
from parts import FACE, bezel, curve, flex, loft, pierced, rounded, shell, skin, soften, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {"loose": (4096, ["Cell", "Cradle", "JunkRack", "JunkPanel", "JunkBeam", "JunkCoil"])}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's


def screw(p, w, r=0.007):
    """The low round head of a screw, with a slot nobody will notice until they are on their knees. Facing +z."""
    p.lathe("steel", w @ at(pitch=FACE), [(r, 0), (r * 0.86, r * 0.42), (0, r * 0.55)], 8)


def bolt(p, w, r=0.018):
    """Down through a foot into the deck: a washer, and a head to put a key on. Standing along y."""
    p.lathe("steel", w, [(r * 1.75, 0), (r * 1.75, r * 0.22), (0, r * 0.22)], 12)
    p.lathe("steel", w, [(r, r * 0.22), (r, r * 0.95), (r * 0.86, r * 1.10), (0, r * 1.10)], 6)


def folded(p, mat, outline, w, t=0.003, lip=0.018, every=0.24, screws=True):
    """A sheet cut to `outline` (counter-clockwise, in w's x and y), its edge folded back by `lip`, screwed on round it."""
    pierced(p, mat, w, outline, [], t, 0.001)
    mid = Vector((sum(x for x, _ in outline) / len(outline), sum(y for _, y in outline) / len(outline), 0))
    n = len(outline)
    for k in range(n):
        a, b = (Vector((*outline[j % n], 0)) for j in (k, k + 1))
        if (b - a).length < 0.02:
            continue
        way = (b - a).normalized()
        inn = Vector((-way.y, way.x, 0))
        skin(p, mat, [[w @ (c + inn * u + Vector((0, 0, v))) for u, v in ((0, 0), (0, -lip), (t, -lip), (t, 0))] for c in (a, b)])
        if screws and (b - a).length > 0.12:
            m = max(1, round((b - a).length / every))
            for i in range(m):
                c = a + (b - a) * (i + 0.5) / m + inn * 0.016
                screw(p, w @ at(c.x, c.y, t / 2))
    return mid


def angle(p, mat, a, b, u, v, wide=0.040, t=0.004):
    """A length of folded angle from a to b, its two legs along u and v."""
    a, b, u, v = Vector(a), Vector(b), Vector(u), Vector(v)
    line = [(0, 0), (wide, 0), (wide, t), (t, t), (t, wide), (0, wide)]
    if u.cross(v).dot(b - a) < 0:
        line = line[::-1]
    skin(p, mat, [[c + u * x + v * y for x, y in line] for c in (a, b)])


# --- the cell ---------------------------------------------------------------------------------------

def cell():
    """A slug that has been warm for a century, in a case that does nothing but lose its heat: a bare drum, and sixteen thin fins welded down
    it from a ring at the foot to a ring at the head. What comes out of it comes out of the grey box in front."""
    p = Raw("Cell")
    # A plate on the deck, four bolts; a pair of flat arms back to the rails on the wall, and its heavy lead beside them.
    pierced(p, "mill_frame", up(0, 0.008, 0), [(x, y) for x, y in soften([(-0.51, -0.51), (0.51, -0.51), (0.51, 0.51), (-0.51, 0.51)], 0.05, 3)], [], 0.016, 0.003)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(p, at(sx * 0.44, 0.016, sz * 0.44, sx * 11 + sz * 7), 0.022)
            pierced(p, "mill_frame", at(sx * 0.33, 0.016, sz * 0.33, 45 * sx * sz * -1 + (0 if sx > 0 else 180)), [(-0.06, 0), (0.12, 0), (0.12, 0.012), (0.0, 0.13), (-0.06, 0.13)], [], 0.010, 0.002)
    p.box("mill_frame", at(0, 0.66, -0.944), (0.90, 0.52, 0.012), 0.002)
    for s in (-1, 1):
        for y in (0.46, 0.86):
            screw(p, at(s * 0.40, y, -0.938), 0.014)
        pierced(p, "mill_frame", at(s * 0.372, 0.62, 0, 90), [(0.938, -0.11), (0.938, 0.11), (0.70, 0.045), (0.0, 0.035), (0.0, -0.035), (0.70, -0.045)], [], 0.008, 0.002)
        # And at this end a shoe bolted through to the hoop that holds the drum.
        p.box("mill_frame", at(s * 0.3645, 0.62, 0.012), (0.017, 0.078, 0.130), 0.003)
        for z in (-0.030, 0.050):
            bolt(p, at(s * 0.376, 0.62, z, 0, 0, -90 * s), 0.010)
    flex(p, [(0, 0.22, -0.31), (0, 0.23, -0.46), (0, 0.32, -0.66), (0, 0.54, -0.80), (0, 0.60, -0.935)], 0.032, "rubber", True, "steel", 12)
    # The foot it stands in, bolted through.
    p.lathe("cast_dark", at(), [(0.40, 0.016), (0.40, 0.030), (0.345, 0.036), (0.33, 0.060), (0.33, 0.150), (0.355, 0.158), (0.355, 0.200), (0.20, 0.205)], 36)
    for k in range(12):
        bolt(p, at(0, 0.030, 0, k * 30 + 15) @ at(0.372, 0, 0), 0.010)
    # The drum: bare metal gone brown and blue where it is hottest, three beads round it, and between two of them the slit that glows.
    p.lathe("steel", at(), [(0.205, 0.20), (0.205, 0.432), (0.197, 0.440), (0.197, 0.460), (0.205, 0.468), (0.205, 0.652), (0.197, 0.660), (0.197, 0.672), (0.205, 0.680), (0.205, 0.93)], 40)
    for y in (0.450, 0.666):
        p.lathe("window", at(0, y, 0), [(0.1985, -0.0045), (0.1995, 0), (0.1985, 0.0045)], 40)
    fin = [(0.203, 0.206), (0.330, 0.206), (0.345, 0.225), (0.345, 0.880), (0.315, 0.930), (0.203, 0.930)]
    for k in range(16):
        a = k * 22.5 + 11.25
        if 255 < a < 285:  # the box stands here
            continue
        pierced(p, "alu", at(0, 0, 0, a), fin, [], 0.0055, 0.001)
    p.lathe("steel", at(0, 0.62, 0), [(0.3445, -0.026), (0.3560, -0.026), (0.3560, 0.026), (0.3445, 0.026), (0.3445, -0.026)], 48)
    for y in (0.355, 0.800):  # two hoops that keep the fins from ringing
        p.lathe("steel", at(0, y, 0), [(0.3445, -0.012), (0.3505, -0.012), (0.3505, 0.012), (0.3445, 0.012), (0.3445, -0.012)], 48)
    # Its head: a dished lid on twelve bolts, and the bail it was let down by.
    p.lathe("cast_dark", at(), [(0.20, 0.930), (0.330, 0.930), (0.335, 0.936), (0.335, 0.958), (0.328, 0.964), (0.262, 0.966), (0.232, 1.000), (0.170, 1.030), (0.090, 1.046), (0, 1.050)], 40)
    for k in range(12):
        bolt(p, at(0, 0.965, 0, k * 30) @ at(0.297, 0, 0), 0.011)
    p.lathe("steel", at(0, 1.044, 0), [(0.070, 0), (0.070, 0.022), (0.062, 0.028), (0, 0.028)], 20)
    p.pipe("steel", [(-0.105, 1.030, 0), (-0.105, 1.240, 0), (0.105, 1.240, 0), (0.105, 1.030, 0)], 0.0125, 0.07, 10)
    for s in (-1, 1):
        p.box("cast_dark", at(s * 0.105, 1.040, 0), (0.044, 0.050, 0.060), 0.004)
    # The box in front: folded sheet on two straps, a lid with four screws, the socket, and a slot of dead glass with what it gives.
    for s in (-1, 1):
        p.box("steel", at(s * 0.13, 0.36, 0.275), (0.030, 0.25, 0.15), 0.003)
    loft(p, "mill_grey", at(0, 0.375, 0.29), [(0.38, 0.31, 0.014, 0.0), (0.38, 0.31, 0.014, 0.106), (0.374, 0.304, 0.012, 0.109)], n=3)
    loft(p, "mill_grey", at(0, 0.375, 0.402), [(0.386, 0.316, 0.016, 0.0), (0.386, 0.316, 0.016, 0.0035), (0.380, 0.310, 0.014, 0.0055)], n=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            screw(p, at(sx * 0.172, 0.375 + sy * 0.137, 0.4075))
    loft(p, "cast_dark", at(-0.08, 0.36, 0.4005), [(0.158, 0.158, 0.050, 0.0), (0.158, 0.158, 0.050, 0.024), (0.150, 0.150, 0.047, 0.030)], n=5)
    bezel(p, "cast_dark", at(0.10, 0.44, 0.407), (0.122, 0.082, 0.010), (0.098, 0.058, 0.005), 0.016, 0.003, n=3)
    p.box("screen", at(0.10, 0.44, 0.4125), (0.100, 0.060, 0.003), 0)
    for k in range(5):
        p.box("shadow", at(0.10, 0.352 - k * 0.013, 0.4078), (0.090, 0.005, 0.0006), 0)
    p.done()


# --- a droid's stall --------------------------------------------------------------------------------

def cradle():
    """Where a droid hangs up when it has nothing to do. Two cheeks of folded sheet on a plate, a dark back with three pads, a hood with two
    lamps under it, two sprung arms that close under a droid's own."""
    p = Raw("Cradle")
    # The plate it stands on, bolted to the deck at its corners; strips of rubber where feet go.
    pierced(p, "mill_deck", up(0, 0.006, 0.35), soften([(-0.65, -0.65), (0.65, -0.65), (0.65, 0.65), (-0.65, 0.65)], 0.05, 3), [], 0.012, 0.002)
    for sx in (-1, 1):
        for z in (-0.20, 0.90):
            bolt(p, at(sx * 0.585, 0.012, z, sx * 17 + z * 20), 0.020)
    for k in range(6):
        p.box("rubber", at(0, 0.015, 0.36 + k * 0.085), (0.62, 0.008, 0.030), 0.002)
    # The cheeks: drawn from the side, narrow at the foot and broad at the shoulder, 3 mm thick and turned in all round.
    cheek = [(0.20, 0.0), (0.20, 1.86), (-0.02, 1.86), (-0.135, 1.72), (-0.135, 0.98), (-0.03, 0.60), (-0.03, 0.0)]
    for s in (-1, 1):
        w = at(s * 0.60, 0.012, 0, s * 90)  # its x runs to -z on the right side, and to +z on the left
        line = [(x * s, y) for x, y in cheek]
        folded(p, "mill_pale", line[::-1] if s > 0 else line, w, 0.003, 0.034, 0.30)
        angle(p, "mill_frame", (s * 0.595, 0.012, -0.19), (s * 0.595, 1.86, -0.19), (-s, 0, 0), (0, 0, 1), 0.050)
        pierced(p, "mill_frame", at(s * 0.560, 0.018, 0.02, 0, -90), [(-0.045, -0.02), (0.045, -0.02), (0.045, 0.20), (-0.045, 0.20)], [], 0.008, 0.002)
        for z in (-0.13, 0.0):
            bolt(p, at(s * 0.560, 0.022, z), 0.011)
        # The lamp down the inside of each cheek's edge, as thin as a finger.
        p.box("cast_dark", at(s * 0.578, 1.00, 0.106), (0.034, 1.00, 0.020), 0.003)
        p.box("strip", at(s * 0.578, 1.00, 0.1175), (0.016, 0.94, 0.004), 0.001)
    # Its back, and the pads.
    p.box("mill_grey", at(0, 0.94, -0.168), (1.18, 1.84, 0.004), 0)
    for y in (0.30, 1.72):
        channel(p, (-0.56, y, -0.150), (0.56, y, -0.150), 0.07, 0.030, -1, 0.004)
    for y, wide, high in ((0.52, 0.56, 0.38), (0.96, 0.62, 0.40), (1.40, 0.54, 0.38)):
        p.box("cast_dark", at(0, y, -0.140), (wide + 0.03, high + 0.03, 0.050), 0.004)
        rows, n, m = [], 12, 10
        for j in range(m + 1):
            v = j / m
            row = []
            for i in range(n + 1):
                u = i / n
                rim = min(1.0, min(u, 1 - u) * wide / 0.05, min(v, 1 - v) * high / 0.05)
                seam = min(1.0, abs(u - 0.5) * wide / 0.030, abs(v - 0.5) * high / 0.030)
                worn = math.exp(-((u - 0.5) ** 2 + (v - 0.5) ** 2) * 9) * 0.014  # pressed flat by a hundred years of one back
                row.append((u, v, 0.044 * rim ** 0.45 * (0.72 + 0.28 * seam ** 0.6) - worn * rim if rim else -0.004))  # its rim is tucked in
            rows.append(row)
        vs = [[p.bm.verts.new(Vector(((u - 0.5) * wide, y + (v - 0.5) * high, -0.115 + z))) for u, v, z in row] for row in rows]
        slot = p._slot("cloth")
        for a, b in zip(vs, vs[1:]):
            for i in range(n):
                f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, Vector((0, y, 5))))
    # The hood: one sheet bent over from the back to a lip, its ends closed, and two lamps under it.
    top = [(-0.19, 1.875), (-0.19, 1.956), (0.02, 1.960), (0.30, 1.925), (0.545, 1.845), (0.560, 1.820), (0.556, 1.818), (0.541, 1.838), (0.299, 1.919), (0.02, 1.954), (-0.184, 1.950), (-0.184, 1.875)]
    skin(p, "mill_pale", [[Vector((x, y, z)) for z, y in top] for x in (-0.606, 0.606)])
    for s in (-1, 1):
        lap = [(z * -s, y) for z, y in [(-0.10, 1.735), (0.05, 1.775), (0.535, 1.812), (0.545, 1.840), (0.30, 1.920), (0.02, 1.955), (-0.186, 1.951), (-0.186, 1.735)]]
        pierced(p, "mill_pale", at(s * 0.6075, 0, 0, s * 90), lap if s < 0 else lap[::-1], [], 0.005, 0.0015)
        for z, y in ((-0.13, 1.79), (0.06, 1.83)):  # laid over the cheek from outside, and screwed to it
            bolt(p, at(s * 0.610, y, z, 0, 0, -s * 90), 0.008)
    under = at(0, 1.812, 0.26, 0, 90)
    p.box("cast_dark", under @ at(0, 0, 0.0), (1.12, 0.50, 0.012), 0.002)
    for x in (-0.26, 0.26):
        bezel(p, "alu", under @ at(x, 0, 0.006), (0.34, 0.13, 0.014), (0.29, 0.08, 0.008), 0.016, 0.003, n=3)
        p.box("strip", under @ at(x, 0, 0.010), (0.292, 0.082, 0.003), 0)
    # Arms: a cast shoulder on the back's upper rail, a flat bar bent round to the front, a rubber roll at its end.
    for s in (-1, 1):
        p.box("cast_dark", at(s * 0.440, 0.985, -0.07), (0.12, 0.15, 0.13), 0.010)
        p.lathe("steel", at(s * 0.440, 0.900, -0.015), [(0.030, 0), (0.030, 0.17), (0, 0.17)], 14)
        line = curve([(s * 0.440, 0.985, -0.010), (s * 0.480, 0.980, 0.18), (s * 0.478, 0.972, 0.36), (s * 0.400, 0.963, 0.50), (s * 0.315, 0.956, 0.560)], 0.05)
        rows = []
        for k, c in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            out = way.cross(Vector((0, 1, 0))).normalized()
            rows.append([c + out * a + Vector((0, b, 0)) for a, b in ((-0.007, -0.028), (0.007, -0.028), (0.007, 0.028), (-0.007, 0.028))])
        skin(p, "steel", rows)
        g = aim((s * 0.420, 0.960, 0.455), (s * 0.275, 0.953, 0.580))
        p.lathe("rubber", g, [(0.020, -0.115), (0.048, -0.112), (0.056, -0.100), (0.056, 0.095), (0.048, 0.108), (0.020, 0.112), (0, 0.112)], 22)
        for y in (-0.085, 0.080):
            p.lathe("steel", g @ at(0, y, 0), [(0.0555, -0.008), (0.0585, -0.007), (0.0585, 0.007), (0.0555, 0.008)], 22)
        # Two feeds that hung in the droid's back, let go.
        p.lathe("steel", at(s * 0.17, 1.625, -0.150, 0, FACE), [(0.034, 0), (0.034, 0.030), (0.026, 0.036), (0, 0.036)], 14)
        flex(p, [(s * 0.17, 1.62, -0.115), (s * 0.185, 1.58, 0.02), (s * 0.21, 1.36, 0.10), (s * 0.19, 1.12, 0.09), (s * 0.12, 0.97, 0.13)], 0.017, "rubber", True, "steel", 10)
        p.lathe("bronze", aim((s * 0.12, 0.97, 0.13), (s * 0.105, 0.945, 0.137)), [(0, 0), (0.014, 0), (0.014, 0.036), (0.010, 0.042), (0, 0.042)], 12)
    # Held off the wall 0.56 behind by two channels, and fed out of it.
    for y in (0.55, 1.55):
        channel(p, (-0.55, y, -0.545), (0.55, y, -0.545), 0.14, 0.045, -1, 0.006)
        for s in (-1, 1):
            skin(p, "mill_frame", [[Vector((s * 0.42 + a, y + b, z)) for a, b in rounded(0.060, 0.060, 0.006, 2)] for z in (-0.54, -0.17)])
            for x in (0.18, 0.30):
                screw(p, at(s * x, y, -0.539), 0.012)
    for x in (-0.14, 0.14):
        flex(p, [(x, 1.12, -0.17), (x, 1.12, -0.28), (x * 0.9, 1.05, -0.40), (x * 0.9, 1.05, -0.55)], 0.026, "rubber", True, "steel", 10)
    p.done()


# --- what has come off things -------------------------------------------------------------------------

def rack():
    """The frame that held five of the ship's cores, two of them gone. Angle at the corners, thin painted sheet screwed over the sides, a pan
    under and a lid over; four feet with the bolts it stood on, one sheared."""
    p = Raw("JunkRack")
    low, high = -0.690, 0.700
    for sx in (-1, 1):
        for sz in (-1, 1):
            angle(p, "mill_frame", (sx * 0.322, low, sz * 0.270), (sx * 0.322, high, sz * 0.270), (-sx, 0, 0), (0, 0, -sz), 0.045)
            # Its feet: a bent tab each, and the bolt still in it.
            p.box("mill_frame", at(sx * 0.283, -0.7140, sz * 0.243), (0.094, 0.008, 0.094), 0.002)
            p.box("mill_frame", at(sx * 0.300, -0.690, sz * 0.246), (0.006, 0.048, 0.080), 0.001)
            if (sx, sz) != (1, 1):
                bolt(p, at(sx * 0.285, -0.710, sz * 0.240, sx * 20 + sz * 9), 0.013)
            else:  # this one let go: its shank, snapped off short
                p.lathe("steel", at(0.285, -0.710, 0.240), [(0.0125, 0), (0.011, 0.004), (0, 0.006)], 9)
        w = at(sx * 0.3250, 0.0, 0, sx * 90)
        a, b = 0.262, 0.665
        folded(p, "mill_grey", [(-a, -b), (a, -b), (a, b), (-a, b)], w, 0.0025, 0.012, 0.22)
        # Pressed so that it does not drum; slots to breathe by, above; a hollow with a bar in it to lift it by, one each side.
        loft(p, "mill_grey", w @ at(0, -0.40, 0.001), [(0.40, 0.34, 0.03, 0.0), (0.38, 0.32, 0.024, 0.0035), (0.36, 0.30, 0.02, 0.0037)], n=3)
        for k in range(9):
            y = 0.545 - k * 0.030
            p.box("shadow", w @ at(0, y - 0.006, 0.0016), (0.360, 0.010, 0.001), 0)
            p.box("mill_grey", w @ at(0, y + 0.002, 0.0035, 0, -38), (0.372, 0.013, 0.002), 0, "mill_grey")
        loft(p, "mill_frame", w @ at(0, 0.10, 0.0005), [(0.250, 0.130, 0.020, 0.0), (0.250, 0.130, 0.020, 0.0030), (0.238, 0.118, 0.016, 0.0040)], n=3)
        p.box("shadow", w @ at(0, 0.10, 0.0044), (0.205, 0.086, 0.0006), 0)
        p.lathe("steel", w @ at(0, 0.110, 0.0010, 0, 0, 90), [(0, -0.100), (0.0075, -0.100), (0.0075, 0.100), (0, 0.100)], 9)
    # Its back: plate, and in that a door for whoever had to get at the wiring. Two hinges, a catch turned by a key, a bar to pull, and what it is.
    w = at(0, 0, -0.2600, 180)
    folded(p, "mill_grey", [(-0.31, -b), (0.31, -b), (0.31, b), (-0.31, b)], w, 0.0025, 0.012, 0.22)
    pierced(p, "mill_frame", w @ at(0, 0.075, 0.0035), rounded(0.540, 1.100, 0.018, 3), [rounded(0.488, 1.048, 0.012, 3)], 0.006, 0.0015, "mill_frame")
    p.box("shadow", w @ at(0, 0.075, 0.0016), (0.490, 1.050, 0.0008), 0)
    pierced(p, "skin_pale", w @ at(0, 0.075, 0.0060), rounded(0.480, 1.040, 0.010, 3), [], 0.007, 0.0015, "skin_pale")
    for y in (-0.21, 0.36):  # swages
        loft(p, "skin_pale", w @ at(-0.020, y, 0.0090), [(0.340, 0.300, 0.026, 0.0), (0.326, 0.286, 0.020, 0.0035), (0.310, 0.270, 0.016, 0.0037)], n=3)
    for y in (-0.32, 0.47):
        p.lathe("steel", w @ at(-0.247, y, 0.0110), [(0, -0.050), (0.0070, -0.050), (0.0070, 0.050), (0, 0.050)], 9)
        for dx in (-0.017, 0.022):
            p.box("steel", w @ at(-0.247 + dx, y, 0.0085), (0.030, 0.084, 0.003), 0.0008)
            for dy in (-0.028, 0.028):
                screw(p, w @ at(-0.247 + dx * 1.3, y + dy, 0.0100), 0.0055)
    p.pipe("steel", [w @ Vector(v) for v in ((0.198, -0.020, 0.0085), (0.198, -0.020, 0.0240), (0.198, 0.130, 0.0240), (0.198, 0.130, 0.0085))], 0.0055, 0.010, 9)
    p.lathe("steel", w @ at(0.198, 0.200, 0.0095, 0, FACE), [(0.0210, 0), (0.0210, 0.0040), (0.0180, 0.0060), (0, 0.0060)], 16)
    p.box("shadow", w @ at(0.198, 0.200, 0.0157, 0, 0, 24), (0.022, 0.0036, 0.0006), 0)
    p.box("mill_yellow", w @ at(-0.020, 0.075, 0.0105), (0.300, 0.070, 0.0022), 0.0006, "mill_yellow")  # its plate: a word stamped big, two lines small
    for k, wide in enumerate((0.030, 0.018, 0.034, 0.026, 0.012, 0.030)):
        p.box("shadow", w @ at(-0.140 + k * 0.040, 0.086, 0.0119), (wide, 0.026, 0.0005), 0)
    for y, wide in ((0.060, 0.21), (0.050, 0.15)):
        p.box("shadow", w @ at(-0.150 + wide / 2, y, 0.0119), (wide, 0.0035, 0.0005), 0)
    for x in (-0.15, 0.03, 0.17):  # the glands its leads left by, cut through when it was pulled
        p.lathe("steel", w @ at(x, -0.580, 0.0015, 0, FACE), [(0.030, 0), (0.030, 0.006), (0.022, 0.009), (0.022, 0.016), (0.014, 0.018), (0.014, 0.004), (0, 0.004)], 14)
        p.lathe("cable", w @ at(x, -0.580, 0.0050, 0, FACE), [(0.0125, 0), (0.0125, 0.0200), (0.0100, 0.0215), (0, 0.0195)], 10)
    # The lid, lapping over the sides; the pan.
    lid = [(-0.330, -0.290), (0.330, -0.290), (0.330, 0.290), (-0.330, 0.290)]
    folded(p, "mill_grey", lid, up(0, 0.7085, 0), 0.003, 0.034, 0.26, False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            screw(p, up(sx * 0.295, 0.710, sz * 0.255))
    folded(p, "mill_frame", [(-0.318, -0.266), (0.318, -0.266), (0.318, 0.266), (-0.318, 0.266)], up(0, -0.640, 0), 0.003, 0.040, 0.3, False)
    # The cores: a drawer each on runners, a plain front, the red bar a hand draws it by, and the socket its lead went in.
    for k, y in enumerate((-0.520, -0.300, -0.080, 0.140, 0.360, 0.560)):
        h = 0.205 if k < 5 else 0.170
        for sx in (-1, 1):
            p.box("steel", at(sx * 0.288, y - h / 2 + 0.008, 0.0), (0.030, 0.012, 0.52), 0.001)
        if k in (2, 4):
            continue
        z = 0.050 if k == 3 else 0.0
        loft(p, "cast_dark", at(0, y, z - 0.23), [(0.520, h - 0.030, 0.006, 0), (0.520, h - 0.030, 0.006, 0.475)], n=2)
        for j in range(15):  # what little of its fins shows over the runners
            p.box("alu", at(0, y + h / 2 - 0.012, z - 0.20 + j * 0.028), (0.500, 0.010, 0.004), 0)
        q = at(0, y, z + 0.252)
        shell(p, "mill_grey", q, (0.560, h - 0.010, 0.010), 0.008, 0.002)
        for sx in (-1, 1):
            for sy in (-1, 1):
                screw(p, q @ at(sx * 0.262, sy * (h / 2 - 0.022), 0.005), 0.006)
        p.pipe("tag_red" if k != 1 else "steel", [q @ Vector(v) for v in ((-0.215, 0.0, 0.004), (-0.215, 0.0, 0.050), (-0.025, 0.0, 0.050), (-0.025, 0.0, 0.004))], 0.0085, 0.022, 9)
        p.lathe("steel", q @ at(0.130, 0.0, 0.005, 0, FACE), [(0.022, 0), (0.032, 0), (0.032, 0.022), (0.024, 0.026), (0.024, 0.006), (0, 0.006)], 16)
        p.box("skin_pale", q @ at(0.205, h * 0.25, 0.0055), (0.075, 0.024, 0.001), 0)
    for k in range(4):  # what the missing ones were wired to
        x = -0.17 + k * 0.105
        flex(p, [(x, -0.02, -0.255), (x + 0.02, -0.03, -0.10), (x - 0.01, -0.12, 0.03 + k * 0.03), (x + 0.03, -0.172 - (k % 2) * 0.012, 0.16)], 0.0085, "cable", False, "bronze", 7)
    p.done()


def bow(x, y=0.0):
    """How it was bent when it came down: over something, once, with a crease across one corner. And the two swages pressed into it to keep it flat."""
    crease = max(0.0, x * 0.72 - y * 0.69 - 0.30)
    return 0.105 * math.sin((x + 0.49) / 0.98 * math.pi * 0.86) + 0.010 * math.sin(x * 11) + 0.018 * math.sin(y * 5 + x * 3) - crease * 0.42 + 0.006 * min(1.0, max(0.0, (0.028 - abs(abs(y) - 0.150)) / 0.013))


def panel():
    """A lining sheet off a wall: 3 mm, a lip turned back all round it, two swages pressed along it. It came down over something and kept the shape."""
    p = Raw("JunkPanel")
    t, lip, nx = 0.0035, 0.030, 18
    xs, ys = [-0.488 + 0.976 * k / nx for k in range(nx + 1)], sorted([-0.343, -0.27, -0.21, -0.07, 0.0, 0.07, 0.21, 0.27, 0.343, *(s * 0.150 + d for s in (-1, 1) for d in (-0.028, -0.015, 0.015, 0.028))])
    for z, face in ((t / 2, 5.0), (-t / 2, -5.0)):
        vs = [[p.bm.verts.new(Vector((x, y, bow(x, y) + z))) for x in xs] for y in ys]
        slot = p._slot("mill_pale")
        for a, b in zip(vs, vs[1:]):
            for i in range(nx):
                f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, Vector((0, 0, face))))
    for line, inn in (([(x, ys[0]) for x in xs], (0, 1)), ([(x, ys[-1]) for x in xs], (0, -1)), ([(xs[0], y) for y in ys], (1, 0)), ([(xs[-1], y) for y in ys], (-1, 0))):
        skin(p, "mill_pale", [[Vector((x + inn[0] * u, y + inn[1] * u, bow(x, y) + v)) for u, v in ((0, t / 2), (0, -lip), (t, -lip), (t, t / 2))] for x, y in line])
    # Holes it hung by, drawn long where it tore off; two still have their screws.
    for sx in (-1, 1):
        for k, y in enumerate((-0.315, 0.0, 0.315)):
            x = sx * 0.460
            w = at(x, y, bow(x, y) + t / 2 + 0.0004, 0, 0, 20 * sx + k * 31)
            if (sx, k) in ((-1, 0), (1, 2)):
                screw(p, w, 0.009)
            else:
                pierced(p, "shadow", w, [(0.0045 * math.cos(a) * (1 + (k + 1) * 0.6 * (math.cos(a) > 0)), 0.0045 * math.sin(a)) for a in (j * math.tau / 9 for j in range(9))], [], 0.0006, 0)
    # A gland let into it, and the two leads that were cut to get it out of the way.
    z = bow(0.16, 0.03)
    q = at(0.16, 0.03, z + t / 2, 8)
    loft(p, "mill_grey", q, [(0.150, 0.110, 0.008, 0.0), (0.150, 0.110, 0.008, 0.016), (0.144, 0.104, 0.007, 0.018)], n=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            screw(p, q @ at(sx * 0.062, sy * 0.042, 0.018), 0.005)
    for k, to in enumerate((((0.13, -0.14, 0.165), (0.05, -0.30, 0.150), (0.10, -0.405, 0.090)), ((0.22, -0.13, 0.150), (0.24, -0.27, 0.135), (0.19, -0.36, 0.100)))):
        p.lathe("steel", q @ at(-0.028 + k * 0.056, 0, 0.018, 0, FACE), [(0.015, 0), (0.015, 0.012), (0.010, 0.020), (0, 0.020)], 8)
        flex(p, [q @ Vector((-0.028 + k * 0.056, 0, 0.034)), q @ Vector((-0.028 + k * 0.056, -0.03, 0.062)), *to], 0.0075, "cable", False, "copper", 7)
    p.done()


def joist():
    """A length of the frame under a walkway: rolled steel, 144 high, holes to save weight, sawn at one end and torn at the other."""
    p = Raw("JunkBeam")
    t = 0.0075
    web = [(-0.75, -0.066), (0.700, -0.066), (0.735, -0.030), (0.712, -0.004), (0.746, 0.026), (0.715, 0.066), (-0.75, 0.066)]
    pierced(p, "mill_frame", at(), web, [[(x + 0.036 * math.cos(k * math.tau / 14), 0.036 * math.sin(k * math.tau / 14)) for k in range(14)] for x in (-0.44, -0.22, 0.0, 0.22, 0.44)], t, 0.001)
    q = random.Random(5)
    for s in (-1, 1):  # flanges, and where they parted
        xs = [-0.75, 0.62, 0.70]
        a, b = s * 0.072, s * (0.072 - 0.0085)
        rows = [[Vector((x, a, -0.065)), Vector((x, a, 0.065)), Vector((x, b, 0.065)), Vector((x, b, -0.065))] for x in xs[:2]]
        rows.append([Vector((0.700 + q.uniform(0, 0.05), a - s * 0.006, -0.062)), Vector((0.680 + q.uniform(0, 0.07), a - s * 0.004, 0.064)), Vector((0.675 + q.uniform(0, 0.05), b - s * 0.004, 0.064)), Vector((0.70, b - s * 0.006, -0.060))])
        skin(p, "mill_frame", rows)
    for x in (-0.33, 0.33):
        for z in (-1, 1):
            p.box("mill_frame", at(x, 0, z * 0.033), (0.007, 0.126, 0.058), 0)
    for z in (-1, 1):  # the plate that spliced it to the next, four bolts through
        p.box("mill_frame", at(-0.665, 0, z * 0.0085), (0.150, 0.100, 0.008), 0.001)
        for u in (-0.042, 0.042):
            for v in (-0.026, 0.026):
                bolt(p, at(-0.665 + u, v, z * 0.0125, 0, FACE * z), 0.009)
    p.box("steel", at(-0.7503, 0, 0), (0.0012, 0.128, t), 0)  # bright where the saw went through
    p.done()


def coil():
    """A winding out of a transformer, lying flat. Flat bar wrapped in varnished paper, wound on itself like a clock spring into flat rings, seven of
    them one on the next. Sticks of pressboard keep them apart for the oil to pass, four pairs of hard wood bars with rods through them pinch the pile,
    and tape is lashed round it where it was lifted. One tail was unbolted, and one was cut."""
    p = Raw("JunkCoil")
    r = random.Random(12)
    r0, r1, h, rings, gap = 0.168, 0.262, 0.100, 7, 0.0075
    each = (2 * h + gap) / rings
    thick = each - gap
    bars = 9  # turns in a ring
    wide = (r1 - r0) / bars

    def rim(y, low_seen, high_seen, off):
        """A ring cut through: its turns show on the face that can be seen, and a soft edge inside and out."""
        line = [(r1 + off, y + 0.003), (r1 + off, y + thick - 0.003), (r1 + off - 0.0022, y + thick)]
        if high_seen:
            for k in range(bars - 1, 0, -1):
                line += [(r0 + k * wide + 0.0022 + off, y + thick + 0.0002), (r0 + k * wide + off, y + thick - 0.0022), (r0 + k * wide - 0.0022 + off, y + thick + 0.0002)]
        line += [(r0 + off + 0.0022, y + thick), (r0 + off, y + thick - 0.003), (r0 + off, y + 0.003), (r0 + off + 0.0022, y)]
        if low_seen:
            for k in range(1, bars):
                line += [(r0 + k * wide - 0.0022 + off, y - 0.0002), (r0 + k * wide + off, y + 0.0022), (r0 + k * wide + 0.0022 + off, y - 0.0002)]
        line.append((r1 + off - 0.0022, y))
        line.append(line[0])
        return line
    for k in range(rings):
        p.lathe("wound_wrap", at(r.uniform(-0.0012, 0.0012), 0, r.uniform(-0.0012, 0.0012), k * 47), rim(-h + k * each, k == 0, k == rings - 1, r.uniform(-0.0008, 0.0008)), 40)
    # The sticks between, a dozen round it, their ends out past the bar; three have slid, and one is gone.
    for k in range(1, rings):
        y = -h + k * each - gap / 2
        for n in range(12):
            if (k, n) == (6, 7):
                continue
            slid = 0.016 if (k, n) in ((5, 2), (6, 2), (3, 9)) else r.uniform(-0.002, 0.003)
            p.box("wound_board", at(0, y, 0, n * 30 + 20 + r.uniform(-0.6, 0.6)) @ at((r0 + r1) / 2 + slid, 0, 0), (r1 - r0 + 0.016, gap + 0.0006, 0.020), 0)
    for k in range(4):
        a = k * 90 + 20
        for s in (-1, 1):
            w = at(0, 0, 0, a + r.uniform(-1.5, 1.5)) @ at(0.217, s * (h + 0.0135), 0, 90)
            loft(p, "wound_board", w, [(0.050, 0.026, 0.004, -0.068), (0.054, 0.027, 0.004, -0.060), (0.054, 0.027, 0.004, 0.060), (0.050, 0.026, 0.004, 0.068)], n=2)
        p.lathe("steel", at(0, 0, 0, a) @ at(0.272, 0, 0), [(0.0055, -0.136), (0.0055, 0.146), (0.0040, 0.1485), (0, 0.1485)], 9)
        for s, w in ((1, at(0, 0, 0, a) @ at(0.272, 0.127, 0)), (-1, at(0, 0, 0, a) @ at(0.272, -0.127, 0, 0, 180))):
            p.lathe("steel", w, [(0.0165, 0), (0.0165, 0.0022), (0, 0.0022)], 14)
            p.lathe("steel", w @ at(0, 0, 0, r.uniform(0, 60)), [(0.0115, 0.0022), (0.0115, 0.0100), (0.0095, 0.0115), (0, 0.0115)], 6)
    # Tape, over and under and through the middle, each turn beside the last and a little over it; its end tucked under.
    for k in range(4):
        a = k * 90 + 65
        for n in range(4 if k != 2 else 3):
            lean, off = r.uniform(-1.6, 1.6), (n - 1.5) * 0.0135
            t = 0.0012 + 0.0009 * (n % 2)
            line = [(r1 + t, -h + 0.010), (r1 + t, h - 0.010), (r1 - 0.008, h + t + 0.0006), (r0 + 0.008, h + t + 0.0006), (r0 - t, h - 0.010), (r0 - t, -h + 0.010), (r0 + 0.008, -h - t), (r1 - 0.008, -h - t)]
            rows = []
            for v in (-0.0088, 0.0088):
                rows.append([at(0, 0, 0, a + lean) @ Vector((x, y, off + v + 0.0012 * math.sin(i * 2.1 + n))) for i, (x, y) in enumerate(line)])
            skin(p, "wound_tape", rows, ends=False, smooth=True)
    for s, y in ((1, 0.062), (-1, -0.040)):  # its two tails: wrapped as far as anybody wrapped them, then bare
        pts = [(0.250, y, 0.005 * s), (0.300, y - 0.002, 0.030), (0.345, y - 0.015, 0.055), (0.400, y - 0.036, 0.066)] if s > 0 else [(0.252, y, -0.012), (0.292, y - 0.006, -0.034), (0.338, y - 0.022, -0.058)]
        c = curve(pts, 0.012)
        cut = int(len(c) * (0.55 if s > 0 else 0.62))
        for mat, some, u, v in (("wound_wrap", c[:cut + 1], 0.0128, 0.0052), ("copper", c[cut:], 0.0110, 0.0036)):
            skin(p, mat, [[q_ + Vector((0, a_, b_)) for a_, b_ in ((-u, -v), (u, -v), (u, v), (-u, v))] for q_ in some])
    p.lathe("steel", at(0.390, 0.030, 0.069, 0, FACE), [(0.011, 0), (0.011, 0.008), (0, 0.009)], 6)
    p.done()


STANDS = {"Cell": [(0, 0, 0, 0)], "Cradle": [(3, 0, 0, 0)], "JunkRack": [(6, 0.72, 0, 0)], "JunkPanel": [(8, 1.0, 0, 0)], "JunkBeam": [(10, 1.0, 0, 0)], "JunkCoil": [(12, 1.0, 0, 0)]}


def main(out):
    start()
    for make in (cell, cradle, rack, panel, joist, coil):
        make()
    finish(out, STANDS, (), PAGES, [])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
