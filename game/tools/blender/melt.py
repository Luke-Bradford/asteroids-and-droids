"""The Pour, the furnace hall of Long Tom, from within: what is seen of it. What is felt is still tools/blender/pour.py's, and every piece here lies over
that. The hook and its rope hang in the shaft too, and the pot goes home with the ship and stands in her hall.

blender --background --factory-startup --python tools/blender/melt.py -- <work.blend>
Made as tools/blender/shaft.py is, and with its tools: its floor is at 0, y up, and +x is the way whatever is let go of flies. STANDS is written out
beside the model; what the game moves stands there once, to be baked in its place, and mill/mill_pour.gd moves it.
docs/superpowers/specs/2026-12-26-the-yards.md says what each thing is for.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
from fit import Raw, box, hooks, mark, plating  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, bezel, curve, flex, loft, moved, pierced, rounded, shell, skin, up  # noqa: E402
from shaft import DEEP, FRAME, GREY, PALE, PIPES, POST, bolts, nut, plate, quilt, web  # noqa: E402
from shapes import at, start  # noqa: E402
from sides import along, flange, ring_of, strap  # noqa: E402

PAGES = {
    "walls": (4096, ["PourWallA", "PourWallB", "PourWallC"]),
    "banks": (4096, ["PourBanks", "PourRoofA", "PourRoofB"]),
    "ahead": (4096, ["PourAhead", "PourRound", "PourNeck"]),
    "floor": (4096, ["PourFloor", "PourPit"]),
    "over": (2048, ["PourRibA", "PourRibB", "PourBeam"]),
    "gear": (4096, ["PourSheet1", "PourSheet2", "PourSheet3", "PourSheet4", "PourSheet5", "PourSheet6", "PourSheet7", "PourPipes", "PourRail", "PourLamp", "PourOdds"]),
    "heavy": (4096, ["PourWinch", "PourSkimmer", "PourBasket", "PourBarsA", "PourBarsB", "PourLeads"]),
    "pot": (4096, ["PourPot", "PourArch", "PourJaw", "PourHook", "PourDoor", "PourWagon", "PourSight", "PourStand", "PourLever", "PourBent", "PourStub"]),
}
AIR = ""  # its own, worked out by tools/build_dressed.sh melt light
X0, X1, HALF, TALL = -14.0, 19.6, 11.0, 12.6  # as pour.py has them
OUT, PIT, SILL, SLIT, WIDE = 2.35, 5.2, 0.86, 1.36, 7.0
RIBS = [X0 + 0.2 + k * (X1 - X0 - 0.4) / 6 for k in range(7)]
BAY = RIBS[1] - RIBS[0]
IN = 0.27  # how far the frames' inner faces stand in from the line of the wall
HEAD = 11.70  # the underside of the roof beams, and of the shallow ones by the hole, that the works' rope runs under
LOW = 12.10
ROOF = 12.52
RAIL = 8.60  # the rail the bars were carried off by
SHEETS = (5.30, 10.74)
CAST, SLAG, INGOT, SHEET, IRON = "yard_cast", "yard_slag", "yard_ingot", "yard_sheet", "yard_iron"


def side_of(s, x=0.0):
    """One of the two long walls: x along it, y up, +z into the hall from the inner faces of its frames."""
    return at(x, 0, s * (HALF - IN), 0 if s < 0 else 180)


HERE = at(0, 0, 0)


def lump(q, size, seed):
    return noise.noise(Vector(q) / size + Vector((seed * 3.7, seed * 1.3, seed * 2.1)))


# --- the long walls ----------------------------------------------------------------------------------------------------

def gland(p, w, s, y, z, wide, high, tall=None):
    """Where a line goes into the side of a rib: a plate bolted on over the hole. `s`: which end of the wall."""
    q = w @ at(s * (BAY / 2 - 0.381), y, z, -90 * s)
    p.box("steel", q, (wide, high, 0.022), 0.003)
    bolts(p, q, [(a * (wide / 2 - 0.022), b * (high / 2 - 0.022), 0.011) for a in (-1, 1) for b in ((-1, 1) if high < 0.3 else (-1, 0, 1))], 0.009)


def let_down(p, w, x, y, foot=0.03, z=-DEEP + 0.19):
    """The lines of a box on the wall: down out of its foot, held by a clip wherever there is something to hold it, and in at the sill."""
    for e in (-0.05, 0.05):
        p.lathe("steel", w @ at(x + e, y, z, 0, 180), [(0.0, -0.01), (0.020, -0.01), (0.020, 0.016), (0.012, 0.022)], 9)
        p.pipe("mill_pipe", [w @ Vector((x + e, y + 0.01, z)), w @ Vector((x + e, foot, z))], 0.011, None, 8)
        p.lathe("steel", w @ at(x + e, foot, z), [(0.024, -0.01), (0.024, 0.010), (0.012, 0.016)], 9)
    many = max(1, round((y - foot) / 0.6))
    for k in range(many):
        p.box("steel", w @ at(x, foot + (y - foot) * (k + 0.5) / many, z - 0.030), (0.17, 0.030, 0.080), 0.003)


def long_wall(name, which):
    """From the middle of one great rib to the middle of the next. Plate and frames, a cable run along the foot, the rails the sheets hang from, and
    under the roof the beam that ties the ribs. Each kind has had something else done to it."""
    p, w = Raw(name), HERE
    half = BAY / 2
    plate(p, w, -half, half, 0.0, ROOF + 0.02)
    for x in (-1.875, -1.125, -0.375, 0.375, 1.125, 1.875):
        web(p, w, x, 0.0, 5.32), web(p, w, x, 5.32, ROOF - 0.02, holes=False, wide=0.11)
    for y in (0.02, 5.24):
        p.box(FRAME, w @ at(0, y + 0.01, -DEEP / 2), (BAY, 0.02, DEEP), 0.003), p.box(FRAME, w @ at(0, y + (0.08 if y < 1 else 0.0), -0.009), (BAY, 0.18, 0.018), 0.004)
    # What the sheets are hung from and steadied by.
    for y in (5.55, 8.3, 10.6):
        p.box(FRAME, w @ at(0, y, 0.022), (BAY - 0.735, 0.09, 0.040), 0.004)
    # The beam under the eaves.
    for y, high in ((11.02, 0.03), (11.92, 0.03)):
        p.box(POST, w @ at(0, y, 0.05), (BAY, high, 0.50), 0.004)
    p.box(POST, w @ at(0, 11.47, 0.05), (BAY, 0.90, 0.020), 0.003)
    for x in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        p.box(POST, w @ at(x, 11.47, 0.17), (0.014, 0.87, 0.23), 0.002)
    # Three leads along the foot, in clamps. They go through the ribs, for there was nowhere else to take them.
    for j in range(3):
        y = 0.30 + j * 0.13
        p.pipe("cable", [w @ Vector((-half + 0.36, y, 0.09)), w @ Vector((half - 0.36, y, 0.09))], 0.046, None, 10)
        for s in (-1, 1):
            p.lathe("steel", w @ at(s * (half - 0.50), y, 0.09, 0, 0, 90 * s), [(0.046, -0.02), (0.060, -0.02), (0.060, 0.030), (0.046, 0.032)], 12)
    for s in (-1, 1):  # into a box on the side of the rib, that stands higher than the gusset at its foot and can be seen past it
        x = s * (half - 0.420)
        p.box(GREY, w @ at(x, 0.45, 0.100), (0.098, 0.60, 0.180), 0.004), p.box(GREY, w @ at(x, 0.45, 0.193), (0.112, 0.615, 0.008), 0.002)
        bolts(p, w, [(x + e * 0.042, y, 0.197) for e in (-1, 1) for y in (0.17, 0.355, 0.545, 0.73)], 0.007)
    for x in (-1.875, -0.375, 1.125):
        p.box("steel", w @ at(x, 0.43, 0.150), (0.05, 0.46, 0.010), 0.002), p.box("steel", w @ at(x, 0.43, 0.020), (0.05, 0.46, 0.030), 0.002)
        bolts(p, w, [(x, y, 0.155) for y in (0.225, 0.365, 0.495, 0.635)], 0.009)
    # A rail to hold.
    for x in (-1.875, -0.375, 1.125) if which != "B" else (-1.125, 0.375, 1.875):
        fit.grab_rail(p, w @ at(x + 0.375, 1.02, 0.0), 0.95, "mill_yellow") if which != "C" or x > 0 else None
    if which == "A":  # a tray at the height of a reach, for what was wanted later
        for x in (-1.875, -0.375, 1.125, 1.875):
            p.box("steel", w @ at(x, 4.52, 0.13), (0.045, 0.040, 0.26), 0.003)
        for z in (0.03, 0.25):
            p.box("alu", w @ at(0, 4.575, z), (BAY - 0.80, 0.070, 0.006), 0.001)
        for k in range(15):
            p.box("alu", w @ at(-2.17 + k * 0.31, 4.55, 0.14), (0.028, 0.012, 0.22), 0.002)
        fit.loom(p, [w @ Vector(q) for q in ((-half + 0.37, 4.61, 0.13), (-1.0, 4.60, 0.15), (0.7, 4.60, 0.12), (half - 0.37, 4.61, 0.13))], 8, 5, 0.050, (0.009, 0.018), sides=6, step=0.3)
        for s in (-1, 1):
            p.box("steel", w @ at(s * (half - 0.405), 4.60, 0.14), (0.07, 0.19, 0.27), 0.006)
    elif which == "B":  # two lines let into the wall, with a joint in each, and a box they are read by
        for y, rad in ((3.55, 0.055), (3.80, 0.038)):
            p.pipe("mill_pipe", [w @ Vector((-half + 0.36, y, 0.10)), w @ Vector((half - 0.36, y, 0.10))], rad, None, 12)
            for s in (-1, 1):
                gland(p, w, s, y, 0.10, rad * 2 + 0.115, rad * 2 + 0.115)
                p.lathe("mill_pipe", w @ at(s * (half - 0.392), y, 0.10, 0, 0, 90 * s), [(rad, -0.004), (rad + 0.014, -0.002), (rad + 0.010, 0.016), (rad, 0.030)], 14)
            flange(p, w @ Vector((0.75 if rad > 0.05 else -1.45, y, 0.10)), (1, 0, 0), rad, "mill_pipe", 6, 12)
        for x in (-1.875, -0.375, 1.125, 1.875):
            p.box("steel", w @ at(x, 3.66, 0.02), (0.05, 0.42, 0.05), 0.003)
    else:  # where the plate was cut out once, to bring something in, and put back
        for y0, y1 in ((1.42, 3.1),):
            shell(p, GREY, w @ at(0.0, (y0 + y1) / 2, -DEEP + 0.128), (0.62, y1 - y0, 0.016), 0.03, 0.004)
            n = 9
            bolts(p, w, [(e * 0.26, y0 + 0.07 + (y1 - y0 - 0.14) * k / (n - 1), -DEEP + 0.136) for k in range(n) for e in (-1, 1)], 0.011)
        p.pipe("steel", [w @ Vector((x, 4.85, 0.05)) for x in (-half + 0.37, half - 0.37)], 0.017, None, 8)
        for s in (-1, 1):
            p.lathe("steel", w @ at(s * (half - 0.385), 4.85, 0.05, 0, 0, 90 * s), [(0, -0.02), (0.048, -0.02), (0.048, 0.008), (0.026, 0.012), (0.026, 0.034), (0.017, 0.036)], 12)
        for x in (-1.875, -0.375, 1.125):
            p.box("steel", w @ at(x, 4.85, 0.03), (0.04, 0.06, 0.06), 0.003)
    return p.done()


def sheet(k):
    """One of the sheets that hang over all of it: pressed steel, white enamel on it once, so that it throws the heat back. By two hooks at its head
    and free below, so that it can grow. Each has had its own hundred years, and there are seven of them to deal out."""
    p, r = Raw(f"PourSheet{k}"), random.Random(60 + k)
    wide, tall = 0.965, SHEETS[1] - SHEETS[0]
    mat = SHEET if k != 5 else "yard_pale"
    w = at(0, 10.74, 0.115, 6) @ at(0, 0, 0, 0, 0, {6: -3.0, 7: 2.4}.get(k, r.uniform(-0.2, 0.2)))
    nu, nv = 10, 34
    curl = r.uniform(-0.05, 0.05)

    def spot(i, j, back=0.0):
        x, t = (i / nu - 0.5) * wide, j / nv
        y = -t * tall
        z = 0.006 * math.sin(t * 21 + k) * abs(x) * 2 + 0.030 * lump((x, y, 0), 1.4, k) + curl * (x / wide) * t + (0.10 * max(0, t - 0.86) * 7 * max(0, x * (1 if k % 2 else -1)) if k in (2, 6) else 0.0)
        for c in (0.02, 0.33, 0.66, 0.985):  # pressed across, for stiffness
            z += 0.016 * max(0.0, 1 - abs(t - c) / 0.016)
        z += 0.018 * max(0.0, abs(x) / (wide / 2) - 0.93) * 14
        return w @ Vector((x, y, z - back))
    us, vs = range(nu + 1), range(nv + 1)
    slot = p._slot(mat)
    for back in (0.0, 0.004):
        g = [[p.bm.verts.new(spot(i, j, back)) for i in us] for j in vs]
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                q = q[::-1] if back else q
                f = p.bm.faces.new([g[b][a] for a, b in q])
                f.material_index, f.smooth = slot, True
                p.lay(f, [((-1 if back else 1) * a / nu * wide, -b / nv * tall) for a, b in q])
                p.inward.append((f, f.calc_center_median() + (w.to_3x3() @ Vector((0, 0, -1 if back else 1)))))
    for s in (-1, 1):
        if (k, s) in ((6, -1), (7, 1)):
            continue  # that one let go
        c = w @ at(s * 0.32, -0.11, 0.03)
        p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.034, -0.01), (0.034, 0.004), (0.018, 0.006), (0.018, 0.02), (0, 0.022)], 10)
        p.pipe("steel", [c @ Vector(q) for q in ((0, 0, 0.01), (0, 0.17, 0.0), (0, 0.17, -0.09), (0, 0.10, -0.10))], 0.011, 0.03, 7)
    return p.done()


# --- what carries it all --------------------------------------------------------------------------------------------------

def rib(name, second):
    """One of the great ribs: a box column welded up out of plate on a foot of its own, and at its head a haunch cut in a curve out of two plates with a
    flange bent round them, that carries the load over into the roof beam."""
    p, w = Raw(name), HERE
    half, face, back, knee = 0.40, 0.50, -DEEP, 9.55
    mid, deep = (face + back) / 2, face - back
    loft(p, POST, w @ up(0, 0, mid), [(half * 2 - 0.06, deep, 0.012, 0.05), (half * 2 - 0.06, deep, 0.012, 11.9)], n=2)
    p.box(POST, w @ at(0, knee / 2 + 0.05, face), (half * 2, knee - 0.05, 0.026), 0.005)
    # Its foot, with gussets, and nuts as big as a fist.
    p.box(POST, w @ at(0, 0.024, 0.16), (1.24, 0.048, 1.02), 0.006)
    for x in (-0.28, 0.0, 0.28):
        pierced(p, POST, w @ at(x, 0.048, face + 0.012, -90), [(0, 0), (0.155, 0), (0.155, 0.05), (0.02, 0.42), (0, 0.42)], [], 0.018, 0.003)
    for s in (-1, 1):
        for z in (0.0, 0.34):
            pierced(p, POST, w @ at(s * (half - 0.03), 0.048, z), [(0, 0), (s * 0.23, 0), (s * 0.23, 0.05), (s * 0.02, 0.42), (0, 0.42)], [], 0.018, 0.003)
        for z in (-0.18, 0.17, 0.52):
            nut(p, w @ at(s * 0.52, 0.048, z), 0.030)
    for x in (-0.14, 0.14):
        nut(p, w @ at(x, 0.048, 0.60), 0.030)
    # It was brought here in two lengths, and spliced with covers.
    y = 4.55 if not second else 4.95
    p.box(POST, w @ at(0, y, face + 0.022), (half * 2 - 0.08, 0.92, 0.018), 0.004)
    bolts(p, w, [(a, y + b, face + 0.031) for a in (-0.28, 0.0, 0.28) for b in (-0.38, -0.23, -0.08, 0.08, 0.23, 0.38)], 0.019)
    for s in (-1, 1):
        q = w @ at(s * (half - 0.028), y, 0.12, 90 * s)
        p.box(POST, q, (0.56, 0.92, 0.018), 0.004)
        bolts(p, q, [(a, b, 0.009) for a in (-0.19, 0.0, 0.19) for b in (-0.38, -0.23, 0.23, 0.38)], 0.019)
    # The haunch.
    line = [(face + 2.42 * (1 - math.cos(t * math.pi / 24)) ** 1.15, knee + 2.15 * math.sin(t * math.pi / 24) ** 0.92) for t in range(13)]
    shape = [(face - 0.02, knee), *line[1:], (line[-1][0], 12.42), (face - 0.02, 12.42)]
    for x in (-half + 0.07, half - 0.07):
        holes = [[(1.05 + 0.17 * math.cos(t * math.tau / 16), 11.75 + 0.17 * math.sin(t * math.tau / 16)) for t in range(16)]]
        pierced(p, POST, w @ at(x, 0, 0, -90), shape, holes, 0.020, 0.003)
    skin(p, POST, [[w @ Vector((a, y_ + b * ny, z + b * nz)) for a, b in ((-half, 0.0), (half, 0.0), (half, -0.026), (-half, -0.026))] for (z, y_), (nz, ny) in zip(line, _normals(line))])
    for z in (0.95, 1.75, 2.45):  # stiffeners between the two
        low = min(y_ for z_, y_ in line if z_ >= z - 0.14)
        p.box(POST, w @ at(0, (low + 12.42) / 2 + 0.02, z), (half * 2 - 0.16, 12.42 - low - 0.06, 0.018), 0.002)
    z = line[-1][0]
    p.box(POST, w @ at(0, 12.06, z), (0.92, 0.80, 0.030), 0.004)
    bolts(p, w @ at(0, 12.06, z), [(a, b, 0.015) for a in (-0.38, 0.38) for b in (-0.30, 0.0, 0.30)], 0.020)
    return p.done()


def _normals(line):
    out = []
    for k in range(len(line)):
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        d = (b[0] - a[0], b[1] - a[1])
        m = math.hypot(*d)
        out.append((d[1] / m, -d[0] / m))
    return out


REACH = HALF - IN - (0.50 + 2.42)  # how far from the middle of the hall a haunch leaves off


def roof_beam():
    """From one haunch to the other: a girder with a stiffener every metre and a half."""
    p = Raw("PourBeam")
    a, b = -REACH + 0.03, REACH - 0.03
    for y, t in ((HEAD + 0.014, 0.028), (12.45, 0.028)):
        p.box(POST, at(0, y, 0), (0.62, t, b - a), 0.005)
    p.box(POST, at(0, (HEAD + 12.45) / 2, 0), (0.022, 12.45 - HEAD, b - a), 0.003)
    for s in (-1, 1):
        p.box(POST, at(0, 12.06, s * (REACH - 0.030)), (0.92, 0.80, 0.030), 0.004)
        for k in range(11):
            z = -7.0 + k * 1.4
            pierced(p, POST, at(0.012 * s, HEAD + 0.028, z), [(0, 0), (s * 0.26, 0), (s * 0.26, 0.05), (s * 0.13, 0.72), (0, 0.72)], [], 0.014, 0.002)
        for z in (-2.45, 2.45):  # spliced, twice
            p.box(POST, at(s * 0.018, 12.08, z), (0.012, 0.50, 0.62), 0.003)
            q = at(s * 0.024, 12.08, z, 90 * s)
            bolts(p, q, [(u, v, 0.0) for u in (-0.22, -0.08, 0.08, 0.22) for v in (-0.17, 0.0, 0.17)], 0.016)
    return p.done()


def roof(name, second):
    """The roof over one bay: plate, and stiffeners along it. All that came off the melt went up there."""
    p = Raw(name)
    w = at(0, ROOF, 0, 0, FACE)  # its x along the hall, its y across it, its +z down
    plating(p, w, -BAY / 2, BAY / 2, -HALF - 0.04, HALF + 0.04, GREY if second else PALE, 0.0, False, (-5.8, 0.3, 6.1) if second else (-7.1, -1.6, 4.0), 1.8)
    for k in range(15):
        z = -HALF + 1.10 + k * (HALF * 2 - 2.2) / 14
        p.box(FRAME, at(0, ROOF - 0.10, z), (BAY - 0.64, 0.20, 0.014), 0.002), p.box(FRAME, at(0, ROOF - 0.205, z), (BAY - 0.64, 0.014, 0.12), 0.003)
    y = 12.18
    for x, z0, z1 in (((-1.9, -9.6, 9.6),) if second else ((1.7, -9.6, 4.6),)):  # what the lamps are fed by
        p.pipe("mill_pipe", [(x, y, z0), (x, y, z1)], 0.022, None, 8)
        for z, s in ((z0, -1), (z1, 1)):  # at either end a box on a plate, where it goes up through the roof
            c = at(x, y, z + s * 0.10)
            p.box("steel", at(x, ROOF - 0.024, z + s * 0.10), (0.34, 0.022, 0.36), 0.004), p.box("yard_grey", c @ at(0, 0.01, 0), (0.20, 0.15, 0.24), 0.010)
            p.tube("mill_pipe", c @ Vector((0, 0.07, 0)), c @ Vector((0, ROOF - y - 0.02, 0)), 0.034, 10), p.lathe("steel", c @ at(0, 0.0, -s * 0.12, 0, -90 * s), [(0.022, 0.030), (0.034, 0.026), (0.034, -0.01), (0, -0.01)][::-1], 10)
            for u in (-0.13, 0.13):
                for v in (-0.14, 0.14):
                    nut(p, at(x + u, ROOF - 0.035, z + s * 0.10 + v, 0, 180), 0.014)
        for k in range(9):
            z = z0 + 0.4 + (z1 - z0 - 0.8) * k / 8
            p.box("steel", at(x, y + 0.06, z), (0.07, 0.10, 0.025), 0.002)
    return p.done()


def round_hole():
    """Where the shaft comes down through the roof: a ring for a man's height, trimmed with four beams, and soot all about it."""
    p = Raw("PourRound")
    a, b = RIBS[2], RIBS[4]
    w = at((a + b) / 2, ROOF, 0, 0, FACE)
    c = OUT - (a + b) / 2
    hole = [(c + 1.92 * math.cos(t * math.tau / 56), 1.92 * math.sin(t * math.tau / 56)) for t in range(56)]
    pierced(p, GREY, w @ at(0, 0, -0.008), rounded(b - a, 6.0, 0.02, 1), [hole], 0.016, 0)
    for z0, z1 in ((-HALF - 0.04, -3.0), (3.0, HALF + 0.04)):
        plating(p, w, -(b - a) / 2, (b - a) / 2, -z1, -z0, GREY, 0.0, False, (), 1.8)
        for k in range(6):
            z = z0 + 0.8 + k * (z1 - z0 - 1.6) / 5
            for u0, u1 in ((a + 0.32, RIBS[3] - 0.32), (RIBS[3] + 0.32, b - 0.32)):
                p.box(FRAME, at((u0 + u1) / 2, ROOF - 0.10, z), (u1 - u0, 0.20, 0.014), 0.002), p.box(FRAME, at((u0 + u1) / 2, ROOF - 0.205, z), (u1 - u0, 0.014, 0.12), 0.003)
    for s in (-1, 1):  # trimmers along the hall, and what is left of the beam between them and the haunch
        z = s * 2.80
        for y in (LOW + 0.012, 12.47):
            p.box(POST, at((a + b) / 2, y, z), (b - a - 0.62, 0.024, 0.50), 0.004), p.box(POST, at(RIBS[3], y, s * (REACH + 3.05) / 2), (0.62, 0.024, REACH - 3.05), 0.004)
        p.box(POST, at((a + b) / 2, 12.28, z), (b - a - 0.62, 0.36, 0.020), 0.003), p.box(POST, at(RIBS[3], 12.28, s * (REACH + 3.05) / 2), (0.020, 0.36, REACH - 3.05), 0.003)
        for k in range(9):
            for e in (-1, 1):
                p.box(POST, at(a + 0.9 + k * (b - a - 1.8) / 8, 12.28, z + e * 0.12), (0.014, 0.34, 0.22), 0.002)
        for e in (-1, 1):  # and two across, close by the ring
            x = OUT + e * 2.78
            for y in (LOW + 0.012, 12.47):
                p.box(POST, at(x, y, 0), (0.36, 0.024, 5.1), 0.004)
            p.box(POST, at(x, 12.28, 0), (0.020, 0.36, 5.1), 0.003)
        p.box(POST, at(RIBS[3], 12.06, s * (REACH - 0.030)), (0.92, 0.80, 0.030), 0.004)
    p.lathe(FRAME, at(OUT, 0, 0), [(1.80, ROOF + 0.05), (1.80, 12.16), (1.82, 12.14), (2.42, 12.14), (2.44, 12.16), (2.44, 12.20), (1.96, 12.22), (1.96, ROOF)], 72)
    ring_of(p, at(OUT, 12.14, 0, 0, 180), 20, 2.30, 0.018)
    for t in range(20):
        c_ = t * math.tau / 20
        q = at(OUT, 0, 0, -math.degrees(c_))
        pierced(p, FRAME, q, [(1.96, 12.21), (2.38, 12.21), (1.99, 12.50), (1.96, 12.50)], [], 0.014, 0.002)
    for k, t in enumerate((10, 75, 140, 200, 262, 322)):  # the edge it came from is the top of each mark
        c_ = math.radians(t)
        mark(p, at(OUT + 3.05 * math.cos(c_), ROOF - 0.018, 3.05 * math.sin(c_), 0, FACE) @ at(0, 0, 0, 0, 0, t + 90), f"soot{k % 3 + 1}", 1.9)
    return p.done()


def neck():
    """The round way from the foot of the shaft down to the hall: three lengths of rolled plate, flanged together."""
    p = Raw("PourNeck")
    p.lathe(GREY, HERE, [(1.72, 0.0), (1.72, -2.3), (1.72, -4.6), (1.72, -7.0), (1.80, -7.0)][::-1], 72)
    for y in (-2.33, -4.66):
        p.lathe(FRAME, at(0, y, 0), [(1.725, -0.05), (1.60, -0.05), (1.595, -0.045), (1.595, -0.004), (1.60, 0.0), (1.60, 0.004), (1.595, 0.008), (1.595, 0.045), (1.60, 0.05), (1.725, 0.05)][::-1], 72)
        ring_of(p, at(0, y + 0.05, 0), 28, 1.655, 0.014), ring_of(p, at(0, y - 0.05, 0, 0, 180), 28, 1.655, 0.014)
    for y in (-1.15, -3.5, -5.85, -6.9):
        p.lathe(FRAME, at(0, y, 0), [(1.725, -0.012), (1.63, -0.012), (1.63, 0.012), (1.725, 0.012)][::-1], 72)
    for k in range(5):
        c = math.radians(20 + k * 73)
        mark(p, at(1.71 * math.cos(c), -5.6 - 0.3 * (k % 2), 1.71 * math.sin(c), -90 - math.degrees(c), 0, 180), f"soot{k % 3 + 1}", 1.5)
    # A line of holds down it, for whoever did not trust the rope.
    for k in range(17):
        y = -0.35 - k * 0.40
        q = at(1.70 * math.cos(2.6), y, 1.70 * math.sin(2.6), -90 - math.degrees(2.6))
        p.pipe("mill_yellow", [q @ Vector(v) for v in ((-0.20, 0, -0.02), (-0.20, 0, 0.13), (0.20, 0, 0.13), (0.20, 0, -0.02))], 0.013, 0.03, 8)
    return p.done()


# --- the two ends ---------------------------------------------------------------------------------------------------------

def can(p, w, seed):
    """One capacitor: a welded steel can with two glazed posts at its front."""
    p.box("yard_grey" if seed % 9 else "yard_pale", w @ at(0, 0, -0.20), (0.40, 0.58, 0.40), 0.012)
    for s in (-1, 1):
        q = w @ at(s * 0.10, 0.11, 0.0, 0, FACE)
        p.lathe("yard_glaze", q, [(0.052, 0.0), (0.052, 0.02), (0.030, 0.03), (0.050, 0.05), (0.030, 0.07), (0.046, 0.09), (0.024, 0.11), (0.024, 0.125)], 9)
        p.lathe("copper", q, [(0.016, 0.125), (0.016, 0.16), (0, 0.16)], 6)


def banks():
    """Behind: what fed the coil. Three racks of cans in the wall, forty to a rack, and a bar of copper up either side of each. Out of the third somebody
    has taken fourteen, for the homes had a use for them."""
    p, m, r = Raw("PourBanks"), at(X0 + IN, 0, 0, 90), random.Random(5)
    w = m
    plate(p, w, -HALF + 0.2, HALF - 0.2, 0.0, ROOF)
    for x in (-9.0, -8.55, -3.72, -2.48, 2.48, 3.72, 8.55, 9.0, 9.75, -9.75):
        web(p, w, x, 0.0, 11.9)
    for k in range(3):
        c = (k - 1) * 6.2
        for x in (-1.875, -1.125, -0.375, 0.375, 1.125, 1.875):
            web(p, w, c + x, 6.35, 11.9, holes=True)
        q = w @ at(c, 0, 0.0)
        for x in (-2.44, -1.22, 0.0, 1.22, 2.44):  # the rack
            p.box(FRAME, q @ at(x, 3.05, 0.62), (0.07, 6.0, 0.07), 0.004), p.box(FRAME, q @ at(x, 3.05, 0.0), (0.05, 6.0, 0.05), 0.003)
        for y in (0.06, 0.78, 1.78, 2.78, 3.78, 4.78, 6.03):
            for z in (0.0, 0.62):
                p.box(FRAME, q @ at(0, y, z), (4.95, 0.07, 0.05), 0.004)
            for x in (-2.44, -1.22, 0.0, 1.22, 2.44):
                p.box(FRAME, q @ at(x, y, 0.31), (0.045, 0.045, 0.60), 0.003)
        p.box(GREY, q @ at(0, 0.42, 0.655), (4.86, 0.62, 0.006), 0.002)
        out = {(j, i) for j in (0, 1, 2, 3) for i in range(8) if (j * 5 + i * 3) % 7 in (0, 3) or j == 1 and i > 4} if k == 2 else {(3, 5)} if k == 0 else set()
        for j in range(5):
            for i in range(8):
                x = -2.13 + i * 0.609
                if (j, i) in out:
                    continue
                can(p, q @ at(x + r.uniform(-0.01, 0.01), 0.82 + j * 1.0 + 0.30, 0.60), r.randrange(99))
            # The bar along each shelf that all of its cans hang on.
            for y in (0.62 + j, ):
                for e, z in ((0.155, 0.775),):
                    p.box("copper", q @ at(0, 0.82 + j + 0.41, z), (4.56, 0.045, 0.008), 0.001)
        for s in (-1, 1):
            p.box("copper", q @ at(s * 2.32, 3.35, 0.80), (0.10, 5.2, 0.012), 0.002)
            for y in (1.0, 2.35, 3.7, 5.05, 5.85):
                p.lathe("ceramic", q @ at(s * 2.32, y, 0.655, 0, FACE), [(0.045, 0), (0.045, 0.03), (0.03, 0.045), (0.045, 0.065), (0.03, 0.085), (0.04, 0.11), (0.04, 0.138)], 10)
                nut(p, q @ at(s * 2.32, y, 0.806, 0, FACE), 0.011)
        # A cage over it, that anyone might look in by and nobody reach.
        for y in (0.72, 6.10):
            p.box("mill_yellow", q @ at(0, y, 0.90), (4.98, 0.05, 0.04), 0.004)
        for x in (-2.47, 0.0, 2.47):
            p.box("mill_yellow", q @ at(x, 3.41, 0.90), (0.05, 5.36, 0.04), 0.004)
            for y in (0.72, 6.10):
                p.box("mill_yellow", q @ at(x, y, 0.76), (0.04, 0.04, 0.27), 0.003)
        if k == 2:
            continue_ = [(-2.47, 0.0)]
        else:
            continue_ = [(-2.47, 0.0), (0.0, 2.47)]
        for x0, x1 in continue_:
            for i in range(1, 17):
                x = x0 + (x1 - x0) * i / 17
                p.box("steel", q @ at(x, 3.41, 0.90), (0.006, 5.32, 0.006), 0)
            for i in range(1, 22):
                p.box("steel", q @ at((x0 + x1) / 2, 0.72 + 5.38 * i / 22, 0.906), (x1 - x0 - 0.04, 0.006, 0.006), 0)
        if k == 2:  # that half of the cage, stood against the next rib
            g = q @ at(1.25, 0.02, 1.16, 0, -7)
            for x in (-1.22, 1.22):
                p.box("mill_yellow", g @ at(x, 2.68, 0), (0.05, 5.36, 0.04), 0.004)
            for y in (0.02, 5.36):
                p.box("mill_yellow", g @ at(0, y, 0), (2.47, 0.05, 0.04), 0.004)
            for i in range(1, 17):
                p.box("steel", g @ at(-1.22 + 2.44 * i / 17, 2.68, 0), (0.006, 5.32, 0.006), 0)
            for i in range(1, 22):
                p.box("steel", g @ at(0, 5.36 * i / 22, 0.006), (2.42, 0.006, 0.006), 0)
        mark(p, q @ at(0.0 if k != 2 else -0.4, 0.42, 0.66), ("bank1", "bank2", "bank3")[k], 0.30)
    # The two columns between them, and a beam over the lot.
    for s in (-1, 1):
        q = w @ at(s * 3.1, 0, 0)
        loft(p, POST, q @ up(0, 0, 0.12), [(0.62, 0.84, 0.012, 0.05), (0.62, 0.84, 0.012, 12.4)], n=2)
        p.box(POST, q @ at(0, 6.2, 0.545), (0.68, 12.3, 0.024), 0.005), p.box(POST, q @ at(0, 0.024, 0.18), (0.98, 0.048, 1.06), 0.006)
        for a in (-0.42, 0.42):
            for b in (0.0, 0.34, 0.62):
                nut(p, q @ at(a, 0.048, b), 0.026)
        for a in (-0.2, 0.2):
            pierced(p, POST, q @ at(a, 0.048, 0.557, -90), [(0, 0), (0.12, 0), (0.12, 0.05), (0.02, 0.36), (0, 0.36)], [], 0.016, 0.003)
    p.box(POST, w @ at(0, 11.95, 0.12), (HALF * 2 - 2.0, 0.40, 0.34), 0.006)
    for x0, x1 in ((-10.0, -3.45), (-2.75, 2.75), (3.45, 10.0)):  # and what its share of the heat sheets hang from
        for y in (6.9, 8.3, 10.6):
            p.box("steel", w @ at((x0 + x1) / 2, y, 0.022), (x1 - x0, 0.09, 0.040), 0.004)
    # The bridge the four leads are bolted to.
    q = w @ at(0, 0.62, 0.98)
    p.box("ceramic", q, (4.0, 0.34, 0.10), 0.012)
    for x in (-1.9, 1.9):
        p.box(FRAME, q @ at(x, -0.28, -0.08), (0.09, 0.72, 0.10), 0.006)
    for x, seed in ((-1.4, 3), (0.9, 9)):
        quilt(p, w @ at(3.1 * 0 + x, 0, 0), 0.0, 8.9, 0.6, 2.6, 300 + seed, mat="quilt_grey") if abs((x + 0.375) % 0.75 - 0.375) < 0.03 else None
    return p.done()


def ahead():
    """In front: the long window, that a ship was seen coming by and aimed at. No glass was ever in it. Its throat flares outward."""
    p, m = Raw("PourAhead"), at(X1 - IN, 0, 0, -90)
    w, half, lo, hi = m, WIDE / 2, SILL, SILL + SLIT
    for x0, x1 in ((-HALF + 0.2, -half - 0.24), (half + 0.24, HALF - 0.2)):
        plate(p, w, x0, x1, 0.0, ROOF)
    plating(p, w, -half - 0.24, half + 0.24, 0.0, lo - 0.24, GREY, -DEEP, True, (), 1.4)
    plating(p, w, -half - 0.24, half + 0.24, hi + 0.24, ROOF, PALE, -DEEP, True, (2.9, 6.0, 9.1), 1.4)
    pierced(p, GREY, w @ at(0, (lo + hi) / 2, -DEEP + 0.004), rounded(WIDE + 0.70, SLIT + 0.60, 0.10, 2), [rounded(WIDE, SLIT, 0.30, 7)], 0.026, 0.004)
    bezel(p, FRAME, w @ at(0, (lo + hi) / 2, -DEEP - 0.10), (WIDE + 0.34, SLIT + 0.34, 0.46), (WIDE - 0.02, SLIT - 0.02, 0.29), 0.26, 0.014, n=7)
    line, far = rounded(WIDE + 0.17, SLIT + 0.17, 0.38, 5), 0.0
    for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):
        long = math.dist((x0, y0), (x1, y1))
        while far < long:
            t = far / long
            nut(p, w @ at(x0 + (x1 - x0) * t, (lo + hi) / 2 + y0 + (y1 - y0) * t, -DEEP + 0.160, 0, FACE), 0.015)
            far += 0.28
        far -= long
    for s in (-1, 1):
        for x in (3.85, 5.25, 6.0, 6.75, 7.5, 8.25, 9.0, 9.75):
            web(p, w, s * x, 0.0, 12.2)
        q = w @ at(s * 4.5, 0, 0)
        loft(p, POST, q @ up(0, 0, 0.09), [(0.62, 0.78, 0.012, 0.05), (0.62, 0.78, 0.012, 12.4)], n=2)
        p.box(POST, q @ at(0, 6.2, 0.480), (0.68, 12.3, 0.024), 0.005), p.box(POST, q @ at(0, 0.024, 0.14), (0.98, 0.048, 0.94), 0.006)
        for a in (-0.42, 0.42):
            for b in (0.0, 0.30, 0.55):
                nut(p, q @ at(a, 0.048, b), 0.026)
        for a in (-0.2, 0.2):
            pierced(p, POST, q @ at(a, 0.048, 0.492, -90), [(0, 0), (0.12, 0), (0.12, 0.05), (0.02, 0.36), (0, 0.36)], [], 0.016, 0.003)
    for k in range(9):
        x = -3.0 + k * 0.75
        web(p, w, x, 0.0, lo - 0.30, holes=False), web(p, w, x, hi + 0.30, 12.2)
    for y, x0, x1 in ((lo - 0.30, -half - 0.6, half + 0.6), (hi + 0.30, -half - 0.6, half + 0.6), (5.2, -HALF + 0.3, HALF - 0.3), (0.02, -HALF + 0.3, HALF - 0.3)):
        p.box(FRAME, w @ at((x0 + x1) / 2, y, -DEEP / 2), (x1 - x0, 0.018, DEEP), 0.003), p.box(FRAME, w @ at((x0 + x1) / 2, y, -0.009), (x1 - x0, 0.16, 0.018), 0.004)
    p.box(POST, w @ at(0, 11.95, 0.12), (HALF * 2 - 2.0, 0.40, 0.34), 0.006)
    p.box(POST, w @ at(0, 5.45, 0.10), (HALF * 2 - 0.7, 0.03, 0.40), 0.004), p.box(POST, w @ at(0, 5.95, 0.10), (HALF * 2 - 0.7, 0.03, 0.40), 0.004), p.box(POST, w @ at(0, 5.70, 0.06), (HALF * 2 - 0.7, 0.48, 0.018), 0.002)
    for k in range(17):
        p.box(POST, w @ at(-9.6 + k * 1.2, 5.70, 0.18), (0.014, 0.47, 0.22), 0.002)
    # Between that and the plate outside, which is cut away wider, all round it: or the sun would come in behind.
    pierced(p, GREY, w @ at(0, (lo + hi) / 2, -DEEP - 0.36), rounded(9.5, 4.6, 0.10, 2), [rounded(WIDE + 0.14, SLIT + 0.20, 0.04, 2)], 0.012, 0)
    # The throat: four plates that lean away from one another, with webs behind them, and a lip worn bright where elbows were.
    z0, z1 = -DEEP - 0.20, -2.05
    a, b = [(-half, lo), (half, lo), (half, hi), (-half, hi)], [(-half - 0.42, lo - 0.55), (half + 0.42, lo - 0.55), (half + 0.42, hi + 0.78), (-half - 0.42, hi + 0.78)]
    for k in range(4):
        q = [a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]]
        n = 14 if k % 2 == 0 else 4
        for i in range(n):
            f0, f1 = i / n, (i + 1) / n
            g = lambda s, f: w @ Vector(((q[0][0] + (q[1][0] - q[0][0]) * f) * (1 - s) + (q[3][0] + (q[2][0] - q[3][0]) * f) * s, (q[0][1] + (q[1][1] - q[0][1]) * f) * (1 - s) + (q[3][1] + (q[2][1] - q[3][1]) * f) * s, z0 + (z1 - z0) * s))  # noqa: B023, E731
            f = p.bm.faces.new([p.bm.verts.new(v) for v in (g(0, f0), g(0, f1), g(1, f1), g(1, f0))])
            f.material_index, f.smooth = p._slot(GREY), False
            p.inward.append((f, w @ Vector((0, (lo + hi) / 2, -1.2))))
    p.box("steel", w @ at(0, lo - 0.004, -DEEP - 0.02), (WIDE - 0.70, 0.012, 0.36), 0.004)
    # A way up to the lamps and the belts, for hands, and hoops round it from where a fall would matter.
    for e in (-0.21, 0.21):
        p.pipe("mill_yellow", [w @ Vector((7.875 + e, y, 0.17)) for y in (0.004, 11.76)], 0.019, None, 9)
    for k in range(38):
        p.tube("mill_yellow", w @ Vector((7.665, 0.32 + k * 0.30, 0.17)), w @ Vector((8.085, 0.32 + k * 0.30, 0.17)), 0.011, 7)
    for y in (0.6, 2.9, 5.45, 7.9, 10.4):
        for e in (-0.21, 0.21):
            p.box("mill_yellow", w @ at(7.875 + e, y, 0.08), (0.012, 0.05, 0.18), 0.002)
        p.box(FRAME, w @ at(7.875, y, -0.01), (0.80, 0.07, 0.012), 0.002)
    for y in (2.9, 4.1, 5.3, 6.5, 7.7, 8.9, 10.1, 11.3):
        p.pipe("mill_yellow", [w @ Vector((7.875 + 0.36 * math.cos(t), y, 0.50 + 0.37 * math.sin(t))) for t in [math.radians(-52 + k * 284 / 15) for k in range(16)]], 0.010, None, 6)
    for a in (20, 90, 160):
        t = math.radians(a)
        p.box("mill_yellow", w @ at(7.875 + 0.36 * math.cos(t), 7.1, 0.50 + 0.37 * math.sin(t), 90 - a), (0.030, 8.5, 0.005), 0.001)
    # What hangs there: cloth between some of the frames, a box, and a count of ships.
    for x, y, h, seed, much in ((-6.375, 3.0, 2.4, 1, None), (6.375, 7.4, 2.4, 2, ("tl", 0.5)), (-0.375, 4.0, 1.7, 4, None), (8.625, 8.6, 3.0, 5, None), (-7.875, 9.0, 2.2, 6, ("tr", 0.6)), (1.875, 8.4, 3.2, 7, None), (-1.875, 9.6, 2.0, 8, None), (5.625, 1.35, 1.7, 9, None),
                                (-2.625, 3.72, 2.0, 11, ("br", 0.8)), (-1.875, 4.05, 1.5, 12, None)):
        quilt(p, w, x, y, 0.58, h, 310 + seed, fallen=much, mat=("quilt_grey", "quilt_grey", "quilt_old")[seed % 3])
    # What watched the sill, in a cupboard hung on the frames over it, with its cables up to the beam.
    for y in (3.06, 4.02):
        p.box(FRAME, w @ at(1.875, y, 0.03), (1.62, 0.09, 0.06), 0.004), bolts(p, w, [(1.875 + a, y, 0.060) for a in (-0.77, 0.77)], 0.012)
    fit.cabinet(p, w @ at(1.875, 2.86, 0.062), 1.30, 1.28, 0.30, 79, "yard_grey", True, None, 2, 0.0, 0)
    fit.loom(p, [w @ Vector(v) for v in ((1.60, 4.22, 0.20), (1.62, 4.55, 0.12), (1.60, 4.95, 0.06), (1.60, 5.20, 0.05))], 6, 23, 0.040, (0.010, 0.017), sides=6, step=0.25)
    box(p, w @ at(5.625, 3.2, -DEEP + 0.13), 0.40, 0.52, 0.14, "skin_case", 2, 31)
    box(p, w @ at(-5.625, 1.5, -DEEP + 0.13), 0.34, 0.42, 0.13, "skin_case", 0, 32), let_down(p, w, -5.625, 1.29)
    fit.grab_rail(p, w @ at(0, lo - 0.30, 0.0), 6.2, "mill_yellow", 0.09)
    mark(p, w @ at(-4.5, 1.66, 0.495), "rib7", 0.20)
    return p.done()


# --- the floor, and the pit in the middle of it ----------------------------------------------------------------------------------

KERB = PIT / 2 + 0.32
HEARTH = (OUT - 5.02, OUT + 5.02, -5.02, 5.02)


def floor():
    """Tread plate, each as big as two could lift in there. Round the pit it is blocks of cast iron: what ran over the edge of the pot fell on those."""
    p, r = Raw("PourFloor"), random.Random(18)
    hx0, hx1, hz0, hz1 = HEARTH
    cells = []
    for a, b, zs in ((X0, hx0, (-HALF, HALF)), (hx1, X1, (-HALF, HALF)), (hx0, hx1, (-HALF, hz0)), (hx0, hx1, (hz1, HALF))):
        nx, nz = round((b - a) / 1.95), round((zs[1] - zs[0]) / 1.55)
        for i in range(nx):
            for j in range(nz):
                off = 0.5 * (i % 2) if zs[1] - zs[0] > 10 else 0.0  # each row begins half a plate further on, so that no joint runs right across
                z0, z1 = zs[0] + (zs[1] - zs[0]) * (j + off) / nz, zs[0] + (zs[1] - zs[0]) * min(nz, j + 1 + off) / nz
                cells.append((a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx, z0, z1))
                if off and j == 0:
                    cells.append((a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx, zs[0], z0))
    for a, b, c, d in cells:
        tip = r.uniform(-0.0012, 0.0012)
        pierced(p, "mill_deck", up((a + b) / 2, -0.006 + tip, (c + d) / 2), rounded(b - a - 0.010, d - c - 0.010, 0.014, 2), [], 0.012, 0)
        for where, size in (((a, (c + d) / 2), (0.05, d - c)), (((a + b) / 2, c), (b - a, 0.05))):  # what is seen down the joints
            p.box("shadow", at(where[0], -0.016, where[1]), (size[0], 0.002, size[1]), 0)
        for u in (a + 0.07, (a + b) / 2, b - 0.07):
            for v in (c + 0.07, d - 0.07):
                if r.random() < 0.95:
                    p.lathe("steel", at(u, tip, v), [(0.014, 0.0006), (0.011, 0.0024), (0, 0.0020)], 7)
    # The hearth.
    n = 13
    step = (hx1 - hx0) / n
    for i in range(n):
        for j in range(n):
            x, z = hx0 + (i + 0.5) * step, hz0 + (j + 0.5) * step
            u0, u1, v0, v1 = x - step / 2, x + step / 2, z - step / 2, z + step / 2
            k = KERB - 0.02
            if abs(x - OUT) < k and abs(z) < k:  # cut to the edge of the pit
                over = [(abs(u0 - OUT), 0), (abs(u1 - OUT), 1), (abs(v0), 2), (abs(v1), 3)]
                m, which = max(over)
                if m <= k + 0.06:
                    continue
                u0, u1, v0, v1 = (u0, OUT - k, v0, v1) if which == 0 else (OUT + k, u1, v0, v1) if which == 1 else (u0, u1, v0, -k) if which == 2 else (u0, u1, k, v1)
            drop = r.uniform(-0.004, 0.003)
            w = at((u0 + u1) / 2, -0.03 + drop, (v0 + v1) / 2, 0, r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25))
            p.box(CAST if r.random() < 0.9 else SLAG, w, (u1 - u0 - 0.014, 0.06, v1 - v0 - 0.014), 0.007)
            if r.random() < 0.8 and u1 - u0 > 0.5 and v1 - v0 > 0.5:  # a hole to lift it by
                p.lathe("shadow", w @ at(0, 0.0302, 0), [(0.026, 0.0), (0, 0.0)], 10)
    for k in range(n + 1):  # and what is seen down between them: nothing
        u = -5.02 + k * step
        for a, b in ((-5.02, 5.02),) if abs(u) > KERB - 0.02 else ((-5.02, -KERB + 0.02), (KERB - 0.02, 5.02)):
            p.box("shadow", at(OUT + u, -0.050, (a + b) / 2), (0.06, 0.002, b - a), 0), p.box("shadow", at(OUT + (a + b) / 2, -0.050, u), (b - a, 0.002, 0.06), 0)
    # What the basket was dragged along: two flat bars, worn bright, countersunk, from where it was filled to the edge of the pit.
    a, b = Vector((6.75, 0, -6.45)), Vector((OUT + 1.35, 0, -KERB - 0.03))
    way = (b - a).normalized()
    side_ = Vector((-way.z, 0, way.x))
    for s in (-1, 1):
        q0, q1 = a + side_ * 0.42 * s, b + side_ * 0.42 * s
        q1 += way * ((-KERB - 0.03 - q1.z) / way.z)
        skin(p, "steel", [[c + side_ * u + Vector((0, v, 0)) for u, v in ((-0.05, 0.0), (-0.044, 0.010), (0.044, 0.010), (0.05, 0.0))] for c in (q0, q1)])
        many = 8
        for k in range(many):
            c = q0.lerp(q1, (k + 0.3) / many)
            p.lathe("shadow", at(c.x, 0.0102, c.z), [(0.016, 0.0), (0, 0.0)], 9)
    # A trench for the water, with covers over it: from the foot of the pipes on the wall to the valves at the pit.
    for k in range(5):
        c = -10.05 + 0.72 + k * 1.44
        trench(p, r, -4.05, c, 1.30, 1.42)
    for k in range(3):
        trench(p, r, -4.05 + 0.10 + k * 1.44 + 0.0, -2.42, 1.42, 1.30) if k else trench(p, r, -4.05, -2.42, 1.30, 1.30)
    # What fell and froze, and where feet went.
    for k, (x, z, high, turn) in enumerate(((-0.95, 0.9, 1.3, 20), (4.9, 3.6, 1.1, 120), (-1.3, -4.3, 0.9, 200), (5.9, -1.2, 1.4, 260), (1.2, 4.0, 1.0, 80), (3.4, -3.7, 0.9, 10))):
        mark(p, up(x, 0.004, z, turn), f"spat{k % 3 + 1}", high)
    for name, x, z, high, turn in (("boots1", 12.35, 0.35, 1.5, 0), ("boots2", 12.2, 1.5, 1.3, 80), ("boots3", -2.2, -7.5, 1.5, 100), ("boots1", -8.2, -7.6, 1.4, 60), ("boots2", -6.0, 3.4, 1.4, 30), ("boots3", 8.6, 5.9, 1.3, 140),
                                   ("boots3", 17.6, 0.2, 1.7, 90), ("boots1", 17.5, -2.2, 1.4, 270), ("boots3", -11.6, 0.8, 1.5, 85), ("boots2", 6.1, -8.4, 1.3, 170)):
        mark(p, up(x, 0.002, z, turn), name, high)
    # The way everybody went: from the pot round by the skimmer and along the racks.
    way = ((-0.95, 3.25), (-1.75, 6.00), (-4.40, 7.02), (-7.00, 7.75), (-9.75, 8.02), (-12.50, 8.02))
    for k, ((ax, az), (bx, bz)) in enumerate(zip(way, way[1:])):
        long, turn = math.dist((ax, az), (bx, bz)), math.degrees(math.atan2(az - bz, bx - ax))
        mark(p, up((ax + bx) / 2, 0.002, (az + bz) / 2, turn + 180 * (k % 2)), f"trail{k % 2 + 1}", long / fit.MARKS["trail1"][4])
    for k, (x, z, high, turn) in enumerate(((-2.30, 9.85, 1.2, 15), (-6.0, 9.75, 1.3, 95), (-13.1, 9.6, 1.2, 80), (6.1, 1.6, 1.3, 85), (4.2, -5.9, 1.2, 10), (-0.2, 5.3, 0.9, 160), (-3.0, 3.9, 1.0, 20), (0.6, 7.9, 1.2, 60), (-8.2, 8.95, 0.42, 0), (-11.6, 8.95, 0.42, 180), (7.6, -4.4, 1.1, 40), (14.9, 9.6, 1.2, 20), (-1.6, -9.6, 1.1, 175))):
        mark(p, up(x, 0.002, z, turn), f"drift{k % 3 + 1}", high)
    # What was chipped off, dropped and swept to the side: thick by the kerb, by the bin and under the racks.
    spots = []
    for k in range(34):
        a, off = r.uniform(0, math.tau), KERB + 0.16 + abs(r.gauss(0, 0.55))
        c, s = math.cos(a), math.sin(a)
        f = off / max(abs(c), abs(s))
        spots.append((OUT + c * f, s * f, 0.11))
    for x in (-8.2, -11.6):
        spots += [(x + r.uniform(-1.6, 1.6), 9.6 + r.choice((-1, -1, 1)) * r.uniform(0.42, 0.95), 0.08) for _ in range(15)]
    spots += [(-4.0 + r.uniform(-1.7, 1.7), 7.55 - abs(r.gauss(0, 0.22)), 0.12) for _ in range(14)]
    for x, z, big in spots:
        a = r.uniform(0.025, big)
        t = a * r.uniform(0.18, 0.40)
        slab(p, at(x, t * 0.38, z, r.uniform(0, 360), r.uniform(-7, 7), r.uniform(-7, 7)), a, a * r.uniform(0.5, 0.9), t, r, SLAG if r.random() < 0.8 else INGOT, 7)
    mark(p, up(-4.05, 0.014, -7.17, 90), "bricks", 0.17), mark(p, up(OUT + 4.1, 0.004, 0.0, 90), "pit", 0.26)
    return p.done()


def trench(p, r, x, z, wide, long):
    p.box("mill_deck", at(x, 0.007, z, r.uniform(-0.3, 0.3)), (wide, 0.012, long - 0.012), 0.004)
    for a in (-1, 1):
        for b in (-1, 1):
            p.lathe("steel", at(x + a * (wide / 2 - 0.07), 0.013, z + b * (long / 2 - 0.08)), [(0.016, 0.0006), (0.012, 0.0026), (0, 0.0022)], 8)
        p.lathe("shadow", at(x + a * (wide / 2 - 0.26), 0.0133, z), [(0.018, 0.0), (0, 0.0)], 9)


def pit():
    """Down to the letting door: its walls, the kerb, the ring the pot sat in on its four arms, and the valves."""
    p, r = Raw("PourPit"), random.Random(28)
    half = PIT / 2
    for k in range(4):
        w = at(OUT, 0, 0, k * 90) @ at(0, 0, -half - 0.0)  # +z into the pit
        plating(p, w, -half, half, -4.55, -0.02, GREY, 0.0, False, (-2.2,), 1.2)
        for x in (-2.1, -1.05, 0.0, 1.05, 2.1):
            p.box(FRAME, w @ at(x, -2.3, 0.045), (0.016, 4.3, 0.09), 0.002), p.box(FRAME, w @ at(x, -2.3, 0.094), (0.12, 4.3, 0.012), 0.003)
        for y in (-0.28, -4.38):
            p.box(FRAME, w @ at(0, y, 0.06), (PIT, 0.016, 0.12), 0.002)
        # Bricks behind the melt's own side of it, where a run-out would strike.
        for i in range(10):
            for j in range(4):
                if r.random() < 0.93:
                    p.box("tile" if r.random() < 0.85 else "tile_burnt", w @ at(-2.34 + i * 0.52 - 0.0, -4.12 + j * 0.27, 0.13 + r.uniform(-0.004, 0.004)), (0.505, 0.255, 0.05), 0.006)
        # The kerb: an angle on edge, bolted down, yellow for a boot.
        q = at(OUT, 0, 0, k * 90) @ at(0, 0, half + 0.16)
        skin(p, "mill_yellow", [[q @ Vector((x, y, z)) for z, y in ((-0.15, 0.0), (0.15, 0.0), (0.15, 0.014), (-0.020, 0.014), (-0.020, 0.155), (0.050, 0.155), (0.050, 0.168), (-0.034, 0.168), (-0.034, 0.014), (-0.15, 0.014))] for x in (-half - 0.30, half + 0.30)])
        for x in (-2.55, -1.7, -0.85, 0.0, 0.85, 1.7, 2.55):
            pierced(p, "mill_yellow", q @ at(x, 0.014, -0.020, -90), [(0, 0), (0.13, 0), (0.02, 0.135), (0, 0.135)], [], 0.010, 0.002)
            nut(p, q @ at(x + 0.12, 0.014, 0.10), 0.014)
    for s in (-1, 1):  # the rails the wagon ran on, on their brackets
        for y, wide, high in ((-3.115, 0.12, 0.014), (-3.05, 0.016, 0.12), (-2.985, 0.065, 0.03)):
            p.box("steel", at(OUT, y, s * 2.22), (PIT - 0.05, high, wide), 0.003)
        for x in (-2.1, -1.05, 0.0, 1.05, 2.1):
            pierced(p, FRAME, at(OUT + x, -3.122, s * half, 90 * 1), [(0, 0), (s * 0.5, 0), (s * 0.5, -0.04), (0, -0.36)][::1 if s < 0 else -1], [], 0.016, 0.002)
    # The ring: a box girder bent round, webs across it, and four arms to the walls.
    c = at(OUT, 0, 0)
    p.lathe(POST, c, [(1.30, 0.07), (1.30, 0.10), (1.94, 0.10), (1.94, 0.07), (1.88, 0.068), (1.88, -0.29), (1.94, -0.292), (1.94, -0.32), (1.30, -0.32), (1.30, -0.292), (1.36, -0.29), (1.36, 0.068), (1.30, 0.07)][::-1], 72)
    for t in range(24):
        q = c @ at(0, 0, 0, t * 15 + 7.5)
        p.box(POST, q @ at(0, -0.11, 1.91), (0.014, 0.35, 0.055), 0.002)
    for t in range(3):  # a pad under each jaw, machined, and a wedge beside the pot to keep it true
        q = c @ at(0, 0, 0, t * 120)
        p.box("steel", q @ at(0, 0.112, 1.62), (0.86, 0.024, 0.44), 0.005)
        for e in (-0.36, 0.36):
            nut(p, q @ at(e, 0.124, 1.62), 0.022)
        p.box("steel", q @ at(0, 0.17, 1.33, 60 * 0), (0.16, 0.14, 0.09), 0.006)
    for k in range(4):
        q = c @ at(0, 0, 0, 45 + k * 90)
        for y in (0.055, -0.27):
            skin(p, POST, [[q @ Vector((sx * wide, y + dy, z)) for sx, dy in ((-1, -0.014), (1, -0.014), (1, 0.014), (-1, 0.014))] for z, wide in ((1.88, 0.22), (2.9, 0.17), (3.55, 0.24))])
        for e in (-1, 1):
            p.box(POST, q @ at(e * 0.12, -0.11, 2.71), (0.016, 0.32, 1.68), 0.002)
        p.box(POST, q @ at(0, -0.14, 3.54), (0.52, 0.52, 0.05), 0.004)
    # Water: what came from the shaft, to six small hoses and back. Each has a cock, and a claw that was let go of by hand.
    w = at(OUT - half, 0, -1.14, 90)
    for y, mat, name in ((-0.62, "mill_pipe", "cold"), (-1.05, "lagging", "hot")):
        p.pipe(mat, [w @ Vector(q) for q in ((1.28, -0.10, 0.20), (1.28, y, 0.20), (-0.62, y, 0.20))], 0.072, 0.16, 16)
        p.lathe(FRAME, w @ at(-0.62, y, 0.20, 0, 0, 90), [(0.072, -0.03), (0.105, -0.03), (0.105, 0.0), (0, 0.004)], 16)
        for x in (1.0, -0.42):
            p.box("steel", w @ at(x, y, 0.10), (0.05, 0.05, 0.20), 0.004), strap(p, w @ Vector((x, y, 0.20)), (1, 0, 0), 0.072, 0.04)
        for k in range(3):
            q = w @ at(0.72 - k * 0.42, y, 0.20)
            p.lathe("bronze", q @ at(0, 0, 0.06, 0, FACE), [(0.030, 0.0), (0.030, 0.05), (0.044, 0.055), (0.044, 0.12), (0.030, 0.125), (0.030, 0.16), (0.046, 0.165), (0.046, 0.19), (0.030, 0.195), (0, 0.195)], 12)
            p.box("tag_red", q @ at(0.045, 0.062, 0.148, 0, 0, 90), (0.12, 0.012, 0.022), 0.003)
        mark(p, w @ at(0.09, y, 0.275), name, 0.050) if name == "cold" else None
    for k in range(3):  # the hoses themselves, looped over pegs further along, their ends hanging open
        x = -0.98 - k * 0.42
        p.lathe("steel", w @ at(x, -0.40, 0.0, 0, FACE), [(0.016, 0.0), (0.016, 0.24), (0.030, 0.245), (0.030, 0.26), (0, 0.26)], 10)
        sway, low = 0.05 * (k - 1), 1.05 + 0.22 * (k % 2)
        flex(p, [w @ Vector(q) for q in ((x - 0.10, -0.62 - low * 0.72, 0.16), (x - 0.10, -0.80, 0.15), (x - 0.055, -0.42, 0.13 + 0.02 * k), (x, -0.355, 0.14 + 0.02 * k), (x + 0.055, -0.42, 0.15), (x + 0.10, -0.80, 0.15), (x + 0.09 + sway, -0.62 - low, 0.17))], 0.024, "rubber", True, "bronze", 8)
    mark(p, w @ at(-1.58, -0.15, 0.0), "drained", 0.10)
    return p.done()


# --- what is over it, along it and hung on it -----------------------------------------------------------------------------------

PIPE_AT = (-4.56, -4.05, -3.58)  # where on the -z wall the three of them come down


def held_up(p, x, y, z, wide=0.26):
    """The plate a hanger is screwed up into, bolted through whatever it is under."""
    p.box("steel", at(x, y - 0.012, z), (wide, 0.024, 0.20), 0.004), p.lathe("steel", at(x, y - 0.024, z, 0, 180), [(0.032, 0.0), (0.032, 0.030), (0.018, 0.040)], 10)
    for u in (-1, 1):
        for v in (-0.07, 0.07):
            nut(p, at(x + u * (wide / 2 - 0.035), y - 0.024, z + v, 0, 180), 0.013)


def pipes():
    """The three pipes out of the last bay of the shaft: through the roof, along under it to the wall, down that between two frames, and into the floor."""
    p, w = Raw("PourPipes"), side_of(-1)
    flat = HALF - IN - 0.24
    for (x, rad, mat), to, high in zip(PIPES, PIPE_AT, (11.42, 10.98, 11.46)):
        line = [(x, 12.52, -3.84), (x, high, -3.84), (x, high, -6.4), (to, high, -8.0), (to, high, -flat), (to, 0.0, -flat)]
        p.pipe("lagging" if mat != PALE else PALE, line, rad, rad * 2.4, 16)
        p.lathe("steel", at(x, 12.50, -3.84, 0, 0, 180), [(rad * 1.5 + 0.03, -0.02), (rad * 1.5 + 0.03, 0.012), (rad + 0.012, 0.016), (rad + 0.004, 0.05)], 18)
        p.lathe("steel", at(to, 0.0, -flat), [(rad * 1.5 + 0.03, -0.02), (rad * 1.5 + 0.03, 0.012), (rad + 0.012, 0.016), (rad + 0.004, 0.05)], 18)
        for y in (0.9, 2.4, 3.9, 5.4, 6.9, 8.4, 9.9):
            strap(p, (to, y - 0.55, -flat), (0, 1, 0), rad + 0.002, 0.07, "strap", 16) if mat != PALE else flange(p, (to, y, -flat), (0, 1, 0), rad, mat, 8, 16) if y in (3.9, 8.4) else None
        for z in (-5.0, -9.2):
            c = Vector((x if z > -6 else to, high, z))
            strap(p, c, (0, 0, 1), rad + 0.004, 0.05, "steel", 16), p.tube("steel", c + Vector((0, rad, 0)), Vector((c.x, ROOF - 0.02, c.z)), 0.010, 8), held_up(p, c.x, ROOF - 0.012, c.z, 0.20), nut(p, at(c.x, high + rad + 0.012, c.z), 0.014)
    for y in (1.5, 4.6, 7.7, 10.2):  # a joist across the frames behind them, and a bent bolt round each
        p.box(FRAME, at(-4.07, y, -HALF + IN + 0.028), (1.62, 0.14, 0.055), 0.004)
        for (x, rad, _), to in zip(PIPES, PIPE_AT):
            q = at(to, y, -flat)
            skin(p, "steel", [[q @ Vector(((rad + 0.012) * math.sin(t), b, (rad + 0.012) * math.cos(t))) + Vector((0, 0, 0)) for b in (-0.028, 0.028)] + [q @ Vector(((rad + 0.022) * math.sin(t), b, (rad + 0.022) * math.cos(t))) for b in (0.028, -0.028)] for t in [math.pi * (k / 8 - 0.5) for k in range(9)]])
            for e in (-1, 1):
                p.box("steel", q @ at(e * (rad + 0.017), 0, -0.11), (0.010, 0.056, 0.22), 0.001)
    # The argon goes no further than this: a cock, what brought it down to four atmospheres, and two dials.
    x, rad = PIPE_AT[1], PIPES[1][1]
    q = at(x, 1.42 + 0.62, -flat + rad)
    p.lathe("bronze", q @ at(0, 0, 0, 0, FACE), [(0.05, -0.02), (0.05, 0.05), (0.034, 0.055), (0.034, 0.11), (0.056, 0.115), (0.056, 0.20), (0.03, 0.21), (0, 0.21)], 14)
    p.lathe("tag_red", q @ at(0, 0, 0.215, 0, FACE), [(0.075, 0.0), (0.085, 0.006), (0.085, 0.016), (0.075, 0.022), (0.060, 0.016), (0.060, 0.006), (0.075, 0.0)], 20)
    p.box("tag_red", q @ at(0, 0, 0.226), (0.14, 0.014, 0.010), 0.002)
    for e in (-1, 1):
        c = q @ at(e * 0.13, 0.14, 0.10)
        p.pipe("copper", [q @ Vector((e * 0.03, 0.0, 0.08)), q @ Vector((e * 0.13, 0.0, 0.08)), q @ Vector((e * 0.13, 0.10, 0.08))], 0.008, 0.02, 7)
        p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.0, -0.03), (0.058, -0.03), (0.062, 0.0), (0.062, 0.012), (0.052, 0.014), (0.052, 0.004)], 20), p.lathe("skin_white", c @ at(0, 0, 0.004, 0, FACE), [(0.052, 0.0), (0, 0.0)], 18)
        p.box("shadow", c @ at(-0.012, -0.012, 0.0065, 0, 0, 40), (0.040, 0.004, 0.001), 0)
    p.pipe("copper", [q @ Vector(v) for v in ((0, -0.05, 0.16), (0.0, -0.20, 0.16), (0.16, -0.30, 0.10), (0.215, -0.42, 0.02), (0.215, -2.03, 0.02))], 0.011, 0.05, 8)
    for name, k, y in (("hot", 0, 2.1), ("argon", 1, 2.55), ("cold", 2, 2.1)):
        mark(p, at(PIPE_AT[k], y, -flat + PIPES[k][1] + 0.01, 0, 0, -90 if k != 2 else 90), name, 0.13)
    return p.done()


def rail():
    """How a bar got from the pit to the rack: one beam under the roof, a trolley on it, a chain hoist and a pair of tongs."""
    p = Raw("PourRail")
    pts = [(0.10, -1.7), (0.10, 6.6)] + [(-2.9 + 3.0 * math.cos(t * math.pi / 20), 6.6 + 3.0 * math.sin(t * math.pi / 20)) for t in range(1, 10)] + [(-2.9, 9.6), (-13.2, 9.6)]
    ways = []
    for k in range(len(pts)):
        a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
        m = math.dist(a, b)
        ways.append(((b[0] - a[0]) / m, (b[1] - a[1]) / m))
    prof = [(-0.075, 0.0), (0.075, 0.0), (0.075, 0.012), (0.006, 0.020), (0.006, 0.240), (0.075, 0.248), (0.075, 0.260), (-0.075, 0.260), (-0.075, 0.248), (-0.006, 0.240), (-0.006, 0.020), (-0.075, 0.012)]
    skin(p, "mill_yellow", [[Vector((x - d[1] * u, RAIL + v, z + d[0] * u)) for u, v in prof] for (x, z), d in zip(pts, ways)])
    for (x, z), d in ((pts[0], ways[0]), (pts[-1], ways[-1])):  # a stop at either end
        out = -1 if (x, z) == pts[0] else 1
        turn = math.degrees(math.atan2(d[0], d[1]))
        p.box("steel", at(x - out * d[0] * 0.10, RAIL + 0.07, z - out * d[1] * 0.10, turn), (0.16, 0.11, 0.03), 0.004)
        q = at(x + out * d[0] * 0.008, RAIL + 0.13, z + out * d[1] * 0.008, turn + (0 if out > 0 else 180))  # and its end closed by a plate
        p.box("steel", q, (0.20, 0.32, 0.016), 0.003), bolts(p, q, [(e * 0.055, y, 0.008) for e in (-1, 1) for y in (-0.085, 0.085)], 0.011)
    for z in (-0.9, 2.8, 5.6):  # over the pit it hangs from the roof
        for e in (-1, 1):
            p.tube("steel", (0.10 + e * 0.06, RAIL + 0.27, z), (0.10 + e * (0.06 if z != 5.6 else 0.7), LOW if z == 2.8 else ROOF - 0.05, z), 0.016, 8)
        p.box("steel", at(0.10, RAIL + 0.272, z), (0.22, 0.024, 0.16), 0.004)
        p.tube("steel", (0.10, RAIL + 0.29, z), (0.10 + 1.5, LOW - 0.01 if z == 2.8 else ROOF - 0.05, z), 0.012, 8)
        top = LOW if z == 2.8 else ROOF - 0.012
        for x, y in ((0.10, top),) if z != 5.6 else ((-0.60, top), (0.80, top)):
            held_up(p, x, y, z, 0.32 if z != 5.6 else 0.22)
        held_up(p, 1.60, LOW if z == 2.8 else ROOF - 0.012, z, 0.22)
        for e in (-0.075, 0.075):
            nut(p, at(0.10 + e, RAIL + 0.284, z + 0.045), 0.012)
    for x in RIBS[:3]:  # and along the wall from the ribs
        z = HALF - IN - 0.50
        p.box(POST, at(x, RAIL + 0.42, (z + 9.42) / 2), (0.16, 0.022, z - 9.42), 0.003), p.box(POST, at(x, RAIL + 0.28, (z + 9.42) / 2), (0.20, 0.018, z - 9.42), 0.003)
        for e in (-0.05, 0.05):
            p.box(POST, at(x + e, RAIL + 0.35, (z + 9.42) / 2), (0.012, 0.13, z - 9.42), 0.002)
        p.box(POST, at(x, RAIL + 0.35, z - 0.010), (0.36, 0.40, 0.022), 0.003)
        for e in (-0.13, 0.13):
            for b in (-0.14, 0.14):
                nut(p, at(x + e, RAIL + 0.35 + b, z - 0.021, 180, FACE), 0.014)
    mark(p, at(-5.4, RAIL + 0.13, 9.592, 180), "rail", 0.12)
    # The trolley, the hoist under it, and the tongs, run to the last rack and left there.
    c = at(-10.35, RAIL, 9.6)
    for s in (-1, 1):
        p.box("steel", c @ at(0, -0.06, s * 0.105), (0.34, 0.30, 0.014), 0.004)
        for e in (-0.10, 0.10):
            p.lathe("steel", c @ at(e, 0.050, s * 0.098, 0, FACE * s), [(0, -0.055), (0.045, -0.055), (0.045, 0.0), (0.028, 0.004), (0.028, 0.026), (0, 0.026)], 14)
    p.tube("steel", c @ Vector((0, -0.15, -0.11)), c @ Vector((0, -0.15, 0.11)), 0.018, 10)
    p.pipe("steel", [c @ Vector(q) for q in ((0, -0.15, 0.0), (0.03, -0.24, 0.0), (0, -0.30, 0.0), (-0.03, -0.24, 0.0), (0, -0.16, 0.0))], 0.012, 0.02, 7)
    h = c @ at(0, -0.46, 0)
    p.lathe("mill_orange", h @ at(0, 0, 0, 0, FACE), [(0, -0.13), (0.125, -0.13), (0.150, -0.10), (0.150, 0.09), (0.10, 0.13), (0, 0.13)], 24)
    p.box("steel", h @ at(0, 0.13, 0), (0.05, 0.10, 0.05), 0.006), p.lathe("steel", h @ at(0, 0, 0.13, 0, FACE), [(0.062, 0), (0.062, 0.03), (0, 0.032)], 16)
    chain(p, h @ Vector((0.0, -0.13, 0)), 3.05)
    for e in (-0.105, 0.105):  # the hand chain, a loop
        chain(p, h @ Vector((e, -0.05, 0.15)), 2.2, 0.010, 0.05)
    t = h @ at(0, -3.30, 0, 90)
    p.lathe("steel", t @ at(0, 0.0, 0, 0, FACE), [(0.030, -0.014), (0.055, -0.020), (0.055, 0.020), (0.030, 0.014)], 16)
    for s in (-1, 1):  # two bent arms through one pin; the chain draws them together
        for z in (-0.9, 0.9):
            line = [(0.0, -0.05), (s * -0.16, -0.20), (s * 0.02, -0.40), (s * 0.22, -0.60), (s * 0.20, -0.80), (s * 0.13, -0.86)]
            skin(p, "mill_yellow", [[t @ Vector((x + a * 0.022, y, z + 0.030 * s + b * 0.010)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y in line])
    for z in (-0.9, 0.9):
        p.tube("steel", t @ Vector((0.0, -0.385, z - 0.06)), t @ Vector((0.0, -0.385, z + 0.06)), 0.018, 9)
    p.tube("mill_yellow", t @ Vector((0, -0.05, -0.98)), t @ Vector((0, -0.05, 0.98)), 0.028, 10)
    return p.done()


def chain(p, top, long, r=0.013, pitch=0.075):
    n = int(long / pitch)
    for k in range(n):
        c = at(*(top - Vector((0, (k + 0.5) * pitch, 0))), 90 * (k % 2))
        a, b = pitch * 0.68, r * 2.1
        p.pipe("steel", [c @ Vector((b * math.cos(t * math.tau / 6), a * math.sin(t * math.tau / 6), 0)) for t in range(7)], r * 0.8, None, 4)


def lamp():
    """One of the six that light it: a finned box with a dish under it and a pane of thick glass, hung on a stem. Its foot at 0, the beam 0.80 over that."""
    p = Raw("PourLamp")
    p.tube("steel", (0, 0.50, 0), (0, 0.80, 0), 0.020, 10)
    p.box("steel", at(0, 0.79, 0), (0.22, 0.020, 0.22), 0.003)
    p.lathe("cast_dark", HERE, [(0.0, 0.52), (0.075, 0.52), (0.085, 0.50), (0.085, 0.30)], 20)
    for k in range(14):
        a = k * math.tau / 14
        p.box("cast_dark", at(0.105 * math.cos(a), 0.40, 0.105 * math.sin(a), -math.degrees(a)), (0.085, 0.20, 0.007), 0.001)
    p.lathe("alu", HERE, [(0.080, 0.31), (0.13, 0.30), (0.25, 0.20), (0.300, 0.05), (0.315, 0.045), (0.315, 0.030), (0.292, 0.030), (0.24, 0.185), (0.12, 0.275), (0, 0.275)], 32)
    p.lathe("strip", HERE, [(0, 0.034), (0.20, 0.040), (0.284, 0.052), (0.284, 0.058), (0.20, 0.052), (0, 0.046)], 28)  # shut all round, so that its face looks down
    p.lathe("steel", HERE, [(0.318, 0.045), (0.322, 0.028), (0.300, 0.022), (0.278, 0.030), (0.284, 0.055)], 32)
    for k in range(3):
        a = k * math.tau / 3
        p.pipe("steel", [(0.31 * math.cos(a), 0.03, 0.31 * math.sin(a)), (0.15 * math.cos(a), -0.02, 0.15 * math.sin(a)), (0, -0.025, 0)], 0.005, 0.05, 6)
    p.pipe("cable", [(0.05, 0.50, 0.0), (0.07, 0.58, 0.0), (0.045, 0.70, 0.02), (0.03, 0.80, 0.02)], 0.009, 0.04, 7)
    return p.done()


def odds():
    """What is in one place only, along the walls."""
    p = Raw("PourOdds")
    # By the winch, where whoever wound it sat out a heat: the book, on a board between two frames.
    w = side_of(-1, (RIBS[3] + RIBS[4]) / 2)
    shell(p, "skin_white", w @ at(-0.375 - 0.75, 1.72, 0.016), (1.40, 1.10, 0.020), 0.02, 0.004)
    bolts(p, w, [(-1.125 + a, 1.72 + b, 0.026) for a in (-0.64, 0.64) for b in (-0.48, 0.48)], 0.009)
    mark(p, w @ at(-1.125, 1.62, 0.026), "heats", 0.80), mark(p, w @ at(-1.125, 2.14, 0.026), "heathead", 0.17)
    p.box("steel", w @ at(-1.125, 1.15, 0.05), (1.30, 0.012, 0.07), 0.002), p.lathe("mill_yellow", w @ at(-0.9, 1.164, 0.05, 0, 0, 90), [(0, -0.05), (0.006, -0.05), (0.006, 0.05), (0, 0.06)], 7)
    # The switchgear of the coil, on the wall behind it.
    q = side_of(-1, RIBS[1] - BAY / 2)
    fit.cabinet(p, q @ at(-1.5, 0.02, 0.0), 1.42, 2.02, 0.44, 77, "skin_case", True, None, 2, 0.0, 3), fit.cabinet(p, q @ at(0.0, 0.02, 0.0), 1.42, 2.02, 0.44, 78, "skin_case", True, None, 2, 0.0, 0)
    fit.loom(p, [q @ Vector(v) for v in ((-1.5, 2.12, 0.20), (-1.5, 2.9, 0.12), (-1.48, 4.2, 0.06), (-1.5, 5.24, 0.05))], 7, 21, 0.045, (0.010, 0.018), sides=6, step=0.3)
    fit.loom(p, [q @ Vector(v) for v in ((0.0, 2.12, 0.20), (0.02, 3.0, 0.12), (0.0, 4.2, 0.06), (0.0, 5.24, 0.05))], 5, 22, 0.035, (0.010, 0.016), sides=6, step=0.3)
    mark(p, q @ at(-1.15, 1.86, 0.47), "maker", 0.17)
    # By the skimmer: the spoons, the rod that told how hot it was, and a rake, all as long as a man could hold steady.
    w = side_of(1, (RIBS[2] + RIBS[3]) / 2)
    for y in (2.35,):
        p.box("steel", w @ at(-0.375, y, 0.025), (2.62, 0.07, 0.05), 0.004)
    for k, x in enumerate((-1.55, -1.18, -0.80, -0.36, 0.10, 0.62)):
        p.pipe("steel", [w @ Vector(v) for v in ((x, 2.35, 0.05), (x, 2.35, 0.14), (x, 2.42, 0.14))], 0.008, 0.02, 7)
        if k == 3:
            continue  # gone
        long = (1.95, 1.85, 1.98, 0, 1.7, 1.9)[k]
        q = w @ at(x, 2.37, 0.115, 0, 0, (0.8, -1.2, 0.3, 0, 1.6, -0.7)[k])
        bezel(p, "steel", q @ at(0, 0.02, 0), (0.06, 0.09, 0.03), (0.036, 0.066, 0.018), 0.010, 0.002, n=4)
        p.tube("steel" if k != 4 else "ceramic", q @ Vector((0, -0.02, 0)), q @ Vector((0, -long, 0)), 0.011 if k != 4 else 0.016, 8)
        if k in (0, 1):
            p.lathe("steel", q @ at(0, -long - 0.03, 0.045, 0, 60), [(0.0, -0.045), (0.035, -0.045), (0.052, -0.02), (0.058, 0.025), (0.050, 0.025), (0.044, -0.015), (0, -0.036)], 16)
        elif k == 2:
            p.box(SLAG, q @ at(0, -long, 0.03, 0, 12), (0.30, 0.10, 0.012), 0.003)
        elif k == 5:
            p.pipe("steel", [q @ Vector(v) for v in ((0, -long, 0), (0, -long - 0.05, 0.02), (0.05, -long - 0.07, 0.06), (0.10, -long - 0.03, 0.08))], 0.011, 0.03, 7)
    mark(p, w @ at(-0.36, 2.62, 0.0), "spoons", 0.10)
    # And a coat hook that still has something on it.
    hooks(p, side_of(1, RIBS[4] + BAY / 2) @ at(-0.75, 1.72, 0.010), 5, 1.30)
    for x, y, h, seed, s, k in ((1.5, 3.3, 2.2, 1, 1, 3), (-1.5, 3.6, 2.4, 2, 1, 4), (0.75, 2.6, 1.7, 3, 1, 5), (1.5, 3.0, 2.0, 4, -1, 4), (-0.75, 3.7, 1.9, 5, -1, 5), (0.0, 3.4, 2.4, 6, 1, 0), (1.5, 3.4, 1.8, 7, -1, 1), (-1.5, 2.9, 1.6, 8, 1, 1)):
        quilt(p, side_of(s, (RIBS[k] + RIBS[k + 1]) / 2), x, y, 0.58, h, 330 + seed, fallen=("tl", 0.5) if seed == 5 else ("tr", 0.6) if seed == 3 else None, mat=("quilt_grey", "quilt_old", "quilt_grey")[seed % 3])
    box(p, side_of(1, RIBS[5] + BAY / 2) @ at(-1.5, 1.6, -DEEP + 0.13), 0.42, 0.52, 0.16, "skin_case", 0, 41), let_down(p, side_of(1, RIBS[5] + BAY / 2), -1.5, 1.34), box(p, side_of(-1, RIBS[4] + BAY / 2) @ at(0.0, 1.5, -DEEP + 0.13), 0.36, 0.44, 0.14, "yard_grey", 0, 42), let_down(p, side_of(-1, RIBS[4] + BAY / 2), 0.0, 1.28)
    for k, x in enumerate(RIBS):
        for s in (-1, 1):
            if 0 < k < 6:
                mark(p, side_of(s, x) @ at(0, 1.95, 0.52), f"rib{k + 1}", 0.24)
    return p.done()


# --- the heavy things ----------------------------------------------------------------------------------------------------------

def leads():
    """Four leads as thick as an arm from the banks to the pit, each with water in it, held down in blocks; and the two braids that went on to the coil. Those
    were unbolted by whoever meant to lift the pot, and left lying on the ring."""
    p, r = Raw("PourLeads"), random.Random(8)
    for k in range(4):
        z, bow = -0.63 + k * 0.42, r.uniform(-0.12, 0.12)
        line = [(X0 + 1.3, 0.62, z * 2.4), (X0 + 1.9, 0.60, z * 2.4), (X0 + 3.2, 0.13, z * 2.2), (-6.5, 0.13, z * 1.3 + bow), (-2.4, 0.13, z), (-0.9, 0.13, z), (-0.35, 0.42, z), (0.18, 0.40, z)]
        p.pipe("cable", line, 0.105, 0.7, 14)
        for (c, way) in (((X0 + 1.42, 0.62, z * 2.4), (1, 0, 0)), ((0.10, 0.40, z), (-1, 0, 0))):
            w = along(c, way)
            p.lathe("copper", w, [(0, -0.20), (0.06, -0.20), (0.06, -0.10), (0.112, -0.09), (0.118, -0.06), (0.118, 0.14), (0.108, 0.17)], 16)
            for y in (-0.03, 0.03, 0.09):
                p.lathe("steel", w, [(0.117, y - 0.012), (0.124, y - 0.012), (0.124, y + 0.012), (0.117, y + 0.012)], 16)
    for x, f in ((-10.2, 2.02), (-8.4, 1.65), (-6.5, 1.3), (-4.6, 1.12), (-2.7, 1.02), (-1.25, 1.0)):
        wide = 1.68 * f - 0.20
        p.box("ceramic", at(x, 0.045, 0), (0.12, 0.09, wide + 0.4), 0.006), p.box("steel", at(x, 0.246, 0), (0.09, 0.012, wide + 0.4), 0.003)
        for k in range(5):
            z = (-0.84 + k * 0.42) * f
            p.tube("steel", (x, 0.08, z), (x, 0.25, z), 0.010, 7), nut(p, at(x, 0.252, z), 0.012)
    # The block on the ring.
    p.box("ceramic", at(0.46, 0.20, 0), (0.30, 0.20, 1.98), 0.014)
    p.box(FRAME, at(0.46, 0.115, 0), (0.42, 0.030, 2.06), 0.004)
    for z in (-0.95, 0.95):
        for x in (0.30, 0.62):
            nut(p, at(x, 0.13, z), 0.014)
    for s in (-1, 1):
        p.box("copper", at(0.42, 0.40, s * 0.42), (0.52, 0.030, 0.56), 0.004), p.box("copper", at(0.46, 0.34, s * 0.42), (0.10, 0.10, 0.30), 0.004)
        for z in (0.21, 0.63):
            nut(p, at(0.26, 0.416, s * z), 0.016)
        for z in (0.33, 0.51):  # its bolts were put back in their holes, and run up by hand
            p.lathe("steel", at(0.58, 0.416, s * z), [(0.030, 0.0), (0.030, 0.006), (0.020, 0.006), (0.020, 0.026), (0.012, 0.026), (0.012, 0.075), (0, 0.075)], 8)
        # The braid itself: three flat plaits, one over another, a lug at the loose end.
        for j in range(3):
            pts = curve([Vector(q) for q in ((0.60, 0.435 + j * 0.014, s * 0.42), (0.76, 0.40 + j * 0.02, s * 0.46), (0.86, 0.24 + j * 0.03, s * (0.56 + 0.02 * j)), (0.92 + 0.02 * j, 0.128 + j * 0.022, s * (0.74 + 0.03 * j)), (1.00, 0.122 + j * 0.018, s * (0.98 + 0.02 * j)), (1.12, 0.120 + j * 0.016, s * 1.20))], 0.045)
            rings = []
            for i, c in enumerate(pts):
                way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
                flat = way.cross(Vector((0, 1, 0)))
                flat = flat.normalized() if flat.length > 0.05 else Vector((0, 0, 1))
                over, puff = flat.cross(way).normalized(), 1 + 0.10 * (i % 2)
                rings.append([c + flat * (0.060 * u * puff) + over * (0.0065 * v * puff) for u, v in ((-1, -0.5), (-0.5, -1), (0.5, -1), (1, -0.5), (1, 0.5), (0.5, 1), (-0.5, 1), (-1, 0.5))])
            skin(p, "copper", rings, smooth=True)
        yaw = math.degrees(math.atan2(0.12, s * 0.22))
        pierced(p, "copper", at(1.185, 0.142, s * 1.32, yaw, 90), rounded(0.13, 0.26, 0.02, 3), [moved([(0.017 * math.cos(t * math.tau / 10), 0.017 * math.sin(t * math.tau / 10)) for t in range(10)], 0, v) for v in (-0.02, 0.07)], 0.030, 0.003)
    return p.done()


WINCH = (1.2, -HALF + 1.1)


def floor_box(p, where):
    """Where a cable that lies on the floor goes down through it: a box bolted down over the hole. It comes in along +z, to nought."""
    b = where @ at(0, 0, 0.09)
    p.box("steel", b @ at(0, 0.006, 0), (0.40, 0.012, 0.36), 0.003), p.box("yard_grey", b @ at(0, 0.045, 0), (0.28, 0.075, 0.24), 0.010), p.box("steel", b @ at(0, 0.086, 0), (0.30, 0.010, 0.26), 0.003)
    p.lathe("steel", b @ at(0, 0.042, -0.118, 0, -90), [(0.0, 0.0), (0.034, 0.0), (0.034, 0.030), (0.026, 0.034), (0.026, 0.060), (0.016, 0.064)], 10)
    for u in (-1, 1):
        for v in (-1, 1):
            nut(p, b @ at(u * 0.17, 0.012, v * 0.15), 0.012), nut(p, b @ at(u * 0.12, 0.091, v * 0.10), 0.007)


def winch():
    """The winch that all of it went up and down by: a drum between two cheeks on one bed, for three hundred and twenty metres of
    rope, most of it paid out up the shaft and down again; a gearbox, a motor, and a brake that holds when there is no power. And the two wheels under the
    roof."""
    p, (x, z) = Raw("PourWinch"), WINCH
    for e in (-0.72, 0.62):  # the bed
        for y in (0.014, 0.206):
            p.box(FRAME, at(x - 0.55, y, z + e), (4.75, 0.022, 0.22), 0.004)
        p.box(FRAME, at(x - 0.55, 0.11, z + e), (4.75, 0.18, 0.016), 0.002)
        for k in range(9):
            q = at(x - 2.8 + k * 0.56, 0, z + e)
            p.box(FRAME, q @ at(0, 0.11, 0.055 if e > 0 else -0.055), (0.012, 0.17, 0.09), 0.001)
        for k in range(5):
            nut(p, at(x - 2.65 + k * 1.05, 0.025, z + e + (0.075 if e > 0 else -0.075)), 0.024)
    for q in (-2.7, -1.42, 1.42):
        p.box(FRAME, at(x + q, 0.11, z - 0.05), (0.10, 0.18, 1.3), 0.004)
    for s in (-1, 1):
        q = at(x + s * 1.42, 0.218, z, 90)
        out = [(-0.86, 0), (0.86, 0), (0.86, 0.06), (0.44, 0.98), (0.26, 1.26), (0.0, 1.34), (-0.26, 1.26), (-0.44, 0.98), (-0.86, 0.06)]
        for e in (-0.11, 0.11):
            pierced(p, "yard_grey", q @ at(0, 0, e), out, [moved([(0.125 * math.cos(t * math.tau / 12), 0.125 * math.sin(t * math.tau / 12)) for t in range(12)], u, v) for u, v in ((-0.42, 0.30), (0.42, 0.30), (0.0, 0.34))], 0.020, 0.004)
        for a, b in zip(out[1:], out[2:] + out[:1]):
            if a != out[0]:
                skin(p, "yard_grey", [[q @ Vector((c[0], c[1], d)) for d in (-0.15, 0.15)] + [q @ Vector((c[0] * 0.985, c[1] * 0.985, d)) for d in (0.15, -0.15)] for c in (a, b)])
        p.lathe(IRON, at(x + s * 1.55, 1.16, z, 0, 0, -90 * s), [(0.26, 0.0), (0.26, 0.05), (0.20, 0.07), (0.20, 0.13), (0.12, 0.15), (0, 0.15)], 28)
        ring_of(p, at(x + s * 1.55, 1.16, z, 0, 0, -90 * s) @ at(0, 0.05, 0), 8, 0.23, 0.014)
        for e in (-0.62, 0.62):
            nut(p, q @ at(e, 0.0, 0.17) @ at(0, 0.012, 0), 0.020), nut(p, q @ at(e, 0.0, -0.17) @ at(0, 0.012, 0), 0.020)
    turn = at(x, 1.16, z, 0, 0, 90)
    p.lathe("yard_grey", turn, [(0.10, -1.22), (0.90, -1.22), (0.90, -1.17), (0.62, -1.15), (0.60, -1.13)], 64), p.lathe("yard_grey", turn, [(0.60, 1.13), (0.62, 1.15), (0.90, 1.17), (0.90, 1.22), (0.10, 1.22)], 64)
    # Bare but for its grooves, each a lay of the rope: what is still on it is wound on in the game (MillPour._wound), up to where the fall leaves it.
    line = [(0.60, -1.13)]
    for k in range(20):
        y = -1.07 + k * 0.1127
        line += [(0.617 - 0.012 * math.sin(e * math.pi / 4), y - 0.052 * math.cos(e * math.pi / 4)) for e in range(5)]
    p.lathe("steel", turn, [*line, (0.60, 1.13)], 64)
    # The end of the rope is held by three clamps.
    for e in (-0.12, 0.0, 0.12):
        w = turn @ at(0, 1.07, 0, 25 + e * 60) @ at(0.725, 0, 0, 0, 0, -90)
        p.box(IRON, w, (0.16, 0.024, 0.05), 0.005)
        for u in (-0.068, 0.068):
            p.box(IRON, w @ at(u, -0.06, 0), (0.024, 0.11, 0.05), 0.003), nut(p, w @ at(u, 0.012, 0), 0.011)
    for s in (-1, 1):
        for t in range(8):  # ribs in its sides
            q = turn @ at(0, s * 1.225, 0, t * 45)
            p.box("yard_grey", q @ at(0.50, 0.018 * s, 0), (0.62, 0.036, 0.020), 0.003)
    # Gearbox, coupling, brake and motor, out along the same line.
    q = at(x - 1.96, 1.16, z)
    loft(p, IRON, q @ at(0, -0.10, 0, 90), [(0.72, 0.98, 0.10, -0.26), (0.78, 1.06, 0.12, -0.20), (0.78, 1.06, 0.12, 0.20), (0.72, 0.98, 0.10, 0.26)], n=4)
    for y in (-0.12,):
        p.box(IRON, q @ at(0, y, 0), (0.60, 0.06, 0.90), 0.010)
        for e in (-0.20, 0.0, 0.20):
            for f in (-0.42, 0.42):
                nut(p, q @ at(e, y + 0.03, f), 0.014)
    p.box(IRON, q @ at(0, -0.76, 0), (0.44, 0.34, 0.66), 0.02), p.lathe("bronze", q @ at(0.12, 0.42, 0.10), [(0.032, 0), (0.032, 0.03), (0.020, 0.04), (0, 0.04)], 8)
    c = at(x - 2.62, 1.10, z, 0, 0, 90)
    p.lathe("steel", c, [(0.10, -0.42), (0.10, 0.38), (0, 0.38)], 16), p.lathe("steel", c, [(0.10, -0.30), (0.27, -0.30), (0.275, -0.29), (0.275, -0.25), (0.27, -0.24), (0.10, -0.24)], 32)
    p.box("mill_orange", at(x - 2.35, 1.38, z + 0.02), (0.13, 0.22, 0.30), 0.02), p.box("mill_orange", at(x - 2.35, 0.84, z - 0.26), (0.10, 0.20, 0.14), 0.02)
    p.lathe("coat_grey", c, [(0.0, 0.62), (0.16, 0.62), (0.20, 0.58), (0.23, 0.10), (0.23, 0.06), (0.10, 0.04)], 24)
    for k in range(22):
        a = k * math.tau / 22
        p.box("coat_grey", c @ at(0.250 * math.cos(a), 0.34, 0.250 * math.sin(a), -math.degrees(a)), (0.055, 0.44, 0.008), 0.001)
    p.box("coat_grey", at(x - 2.95, 0.55, z), (0.42, 0.66, 0.36), 0.012), box(p, at(x - 2.95, 1.12, z + 0.27), 0.22, 0.20, 0.10, "coat_grey", 0, 3)
    p.pipe("cable", [(x - 2.95, 1.02, z + 0.34), (x - 2.95, 0.70, z + 0.40), (x - 3.00, 0.20, z + 0.36), (x - 3.02, 0.03, z + 0.55), (x - 3.09, 0.042, z + 1.16)], 0.022, 0.14, 9)
    floor_box(p, at(x - 3.09, 0, z + 1.19, -4))
    mark(p, at(x - 1.96, 1.24, z + 0.55), "winchplate", 0.17)
    # The wheels.
    a, b = (x + 0.4, TALL - 1.0, z + 0.685), (OUT + 0.40, TALL - 1.0, -1.40)
    yaw = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
    for (px, py, pz), way in ((a, 1), (b, -1)):
        m = at(px, py, pz, yaw) @ at(0, 0, 0.34 * way)
        p.lathe("steel", m @ at(0, 0, 0, 90, 90), [(0.08, -0.07), (0.38, -0.07), (0.39, -0.05), (0.33, -0.015), (0.33, 0.015), (0.39, 0.05), (0.38, 0.07), (0.08, 0.07)], 44)
        o = at(px, py, pz, yaw)
        p.pipe("yard_rope", [o @ Vector((0, 0.34 * math.sin(k * math.pi / 20), 0.34 * way * (1 - math.cos(k * math.pi / 20)))) for k in range(11)], 0.055, None, 12)
        for s in (-1, 1):
            q = m @ at(s * 0.105, 0, 0, 90)
            pierced(p, FRAME, q, [(-0.12, -0.18), (0.12, -0.18), (0.20, -0.05), (0.20, 0.49), (-0.20, 0.49), (-0.20, -0.05)], [], 0.016, 0.003)
            p.lathe("steel", m @ at(s * 0.113, 0, 0, 90 * s, 90), [(0.09, 0.0), (0.09, 0.03), (0.05, 0.04), (0.05, 0.06), (0, 0.06)], 16)
        p.box(FRAME, m @ at(0, LOW - py - 0.010, 0), (0.44, 0.024, 0.62), 0.004)
        for u in (-0.17, 0.17):
            for v in (-0.25, 0.25):
                nut(p, m @ at(u, LOW - py - 0.022, v, 0, 180), 0.016)
        if way > 0:  # out here there is no beam to bolt it to, so one was put in
            for s in (-1, 1):
                p.box(POST, at((RIBS[2] + RIBS[3]) / 2, LOW + 0.10, pz + 0.34 + s * 0.22), (BAY - 0.80, 0.18, 0.10), 0.006)
    return p.done()


def skimmer():
    """What drew the dross off the melt: an arm on a post, swung aside as it was left, with its blade over the bin."""
    p = Raw("PourSkimmer")
    x, z = -2.9, 5.4
    q = at(x, 0, z)
    p.lathe("yard_grey", q, [(0.62, 0.0), (0.62, 0.045), (0.60, 0.05), (0.33, 0.05), (0.31, 0.07), (0.31, 2.30), (0.33, 2.32)], 40)
    ring_of(p, q @ at(0, 0.05, 0), 10, 0.50, 0.026)
    for t in range(8):
        pierced(p, "yard_grey", q @ at(0, 0, 0, t * 45), [(0.31, 0.05), (0.56, 0.05), (0.56, 0.09), (0.34, 0.52), (0.31, 0.52)], [], 0.020, 0.003)
    p.lathe(IRON, q, [(0.31, 2.30), (0.47, 2.31), (0.48, 2.33), (0.48, 2.42), (0.44, 2.43)], 40), p.lathe("steel", q, [(0.44, 2.43), (0.44, 2.46), (0.42, 2.46)], 40), p.lathe(IRON, q, [(0.42, 2.46), (0.48, 2.47), (0.48, 2.56), (0.42, 2.58), (0.0, 2.58)], 40)
    ring_of(p, q @ at(0, 2.42, 0) @ at(0, 0, 0, 0, 180) @ at(0, 0.11, 0), 14, 0.45, 0.014)
    w = at(x, 2.95, z, -14)
    p.box("mill_orange", w @ at(0, -0.02, 0), (0.60, 0.72, 0.60), 0.012)
    for s in (-1, 1):  # a cover on either cheek of it, and the motor that swung it, geared to the ring at its foot
        c = w @ at(s * 0.30, -0.02, 0, 90 * s)
        shell(p, "mill_orange", c @ at(0, 0, 0.006), (0.46, 0.56, 0.012), 0.05, 0.003)
        bolts(p, c, [(a, b, 0.012) for a in (-0.19, 0.19) for b in (-0.24, -0.08, 0.08, 0.24)], 0.011)
    c = q @ at(0.0, 0, 0, 40)
    p.box(IRON, c @ at(0, 2.20, 0.42), (0.26, 0.34, 0.22), 0.014), p.lathe("coat_grey", c @ at(0, 1.60, 0.42), [(0, 0.0), (0.09, 0.0), (0.105, 0.02), (0.105, 0.38), (0.13, 0.39), (0.13, 0.43), (0, 0.43)], 20)
    for k in range(14):
        a = k * math.tau / 14
        p.box("coat_grey", c @ at(0.112 * math.cos(a), 1.82, 0.42 + 0.112 * math.sin(a), -math.degrees(a)), (0.022, 0.30, 0.006), 0.001)
    p.pipe("cable", [c @ Vector(v) for v in ((0.10, 1.72, 0.46), (0.17, 1.60, 0.46), (0.17, 0.55, 0.40), (0.17, 0.06, 0.72), (0.17, 0.018, 0.95), (0.9, 0.018, 2.4), (2.55, 0.040, 3.52))], 0.016, 0.12, 8)
    floor_box(p, c @ at(2.6, 0, 3.55, 55.9))
    # The arm: four plates, narrower as they go out, with holes to save weight.
    ends = ((0.30, 0.25, 0.28), (3.90, 0.12, 0.15))
    a0 = w @ at(0, 0, 0, 0, 1.2)
    for s in (-1, 1):
        skin(p, "mill_orange", [[a0 @ Vector((u * (h_ + 0.03), s * v, z_)) for u, v in ((-1, tall), (1, tall), (1, tall + 0.016), (-1, tall + 0.016))] for z_, h_, tall in ends])
        line = [(ends[0][0], -ends[0][2]), (ends[1][0], -ends[1][2]), (ends[1][0], ends[1][2]), (ends[0][0], ends[0][2])]
        holes = [moved([(rr * math.cos(t * math.tau / 14), rr * math.sin(t * math.tau / 14)) for t in range(14)], c, 0) for c, rr in ((0.95, 0.135), (1.65, 0.115), (2.30, 0.10), (2.90, 0.085))]
        shift = math.degrees(math.atan2(ends[0][1] - ends[1][1], ends[1][0] - ends[0][0])) * s
        pierced(p, "mill_orange", a0 @ at(s * (ends[0][1] + (ends[0][0]) * math.tan(math.radians(abs(shift)))), 0, 0, -90 - shift * 1.0), line, holes, 0.014, 0.003)
    p.box("steel", a0 @ at(0, 0.0, 3.60), (0.30, 0.34, 0.60), 0.008)
    loft(p, "steel", a0, [(0.14, 0.14, 0.012, 3.3), (0.14, 0.14, 0.012, 4.78)], n=2)
    for v in (0.075, -0.075):
        p.lathe("steel", a0 @ at(0, v * 1.15, 3.80, 0, 0 if v > 0 else 180), [(0.05, 0.09), (0.05, 0.11), (0.02, 0.12), (0.02, 0.17), (0, 0.17)], 8)
    b0 = w @ at(0, -0.10, 4.45)  # the rod down to the blade, in a clamp
    p.box("steel", b0 @ at(0, 0.06, 0), (0.20, 0.20, 0.18), 0.008), p.tube("steel", b0 @ Vector((0, -1.80, 0)), b0 @ Vector((0, 0.34, 0)), 0.038, 12)
    for e in (-0.075, 0.075):
        nut(p, b0 @ at(e, 0.06, 0.09, 0, FACE), 0.014)
    blade, r = b0 @ at(0, -1.80, 0, 0, 12), random.Random(4)
    skin(p, SLAG, [[blade @ Vector((u, v + 0.25 * lump((u, v, 1), 0.2, 3) * (v < -0.1) * 0.25, 0.02 * math.cos(u * 3) * 4 - 0.07 + d)) for u, v, d in [(-0.47 + 0.094 * i, 0.20, 0.0) for i in range(11)] + [(0.47 - 0.094 * i, 0.20, -0.022) for i in range(11)]] if k == 0 else
                    [blade @ Vector((u, v + 0.05 * lump((u, 2, 1), 0.12, 3), 0.02 * math.cos(u * 3) * 4 - 0.07 + d)) for u, v, d in [(-0.47 + 0.094 * i, -0.26, 0.0) for i in range(11)] + [(0.47 - 0.094 * i, -0.26, -0.022) for i in range(11)]] for k in range(2)])
    p.box("steel", blade @ at(0, 0.05, -0.02), (0.12, 0.34, 0.05), 0.006)
    # What balanced it, slab by slab, on two rods, and the bar it was swung by.
    for k in range(5):
        p.box(IRON, w @ at(0, 0.0, -0.46 - k * 0.155), (0.78 - 0.02 * (k % 2), 0.78, 0.145), 0.014)
    for u in (-0.26, 0.26):
        p.tube("steel", w @ Vector((u, 0, -0.28)), w @ Vector((u, 0, -1.32)), 0.022, 10), nut(p, w @ at(u, 0, -1.16, 0, -FACE), 0.026)
    p.pipe("steel", [w @ Vector(v) for v in ((-0.30, -0.25, -0.05), (-0.62, -0.25, -0.05), (-0.72, -1.55, -0.02), (-0.72, -1.80, 0.0))], 0.022, 0.12, 10)
    p.lathe("tag_red", w @ at(-0.72, -1.80, 0.0), [(0.0, -0.13), (0.028, -0.12), (0.030, 0.10), (0.022, 0.12)], 12)
    # The bin, and the crust in it.
    b = at(-4.0, 0.0, 8.65)
    lo, hi, tall = (1.90, 1.36), (2.56, 1.96), 0.98
    skin(p, CAST, [[b @ Vector((u, y, v)) for u, v in rounded(ww, dd, 0.12, 2)] for ww, dd, y in ((lo[0], lo[1], 0.16), (hi[0], hi[1], 0.10 + tall), (hi[0] + 0.10, hi[1] + 0.10, 0.10 + tall), (hi[0] + 0.10, hi[1] + 0.10, 0.13 + tall), (hi[0] - 0.05, hi[1] - 0.05, 0.13 + tall), (lo[0] - 0.05, lo[1] - 0.05, 0.20))][::-1])
    for s in (-1, 1):
        for u in (-0.75, 0.0, 0.75):
            skin(p, CAST, [[b @ Vector((u * f + e * 0.012, y, s * (d / 2 + o))) for e, o in ((-1, -0.01), (1, -0.01), (1, 0.05), (-1, 0.05))] for y, f, d in ((0.17, 0.86, lo[1]), (1.05, 1.12, hi[1]))])
        p.box(FRAME, b @ at(s * 0.62, 0.075, 0), (0.18, 0.15, 1.7), 0.008)
        for v in (-0.76, 0.76):
            p.box("steel", b @ at(s * 0.62, 0.012, v * 1.17), (0.20, 0.024, 0.12), 0.003), nut(p, b @ at(s * 0.62, 0.024, v * 1.19), 0.016)
        p.lathe(CAST, b @ at(s * 1.17, 0.74, 0, 0, 0, -90 * s), [(0.0, -0.16), (0.22, -0.16), (0.20, 0.05), (0.13, 0.06), (0.12, 0.03), (0.10, 0.08), (0.10, 0.22), (0.14, 0.23), (0.14, 0.28), (0, 0.28)], 24)
    r = random.Random(3)
    for k in range(30):
        c = b @ at(r.uniform(-0.92, 0.92), 0.60 + r.uniform(0, 0.42), r.uniform(-0.62, 0.62), r.uniform(0, 360), r.uniform(-24, 24) - FACE * (k % 5 == 0) * 0.5, r.uniform(-24, 24))
        slab(p, c, r.uniform(0.30, 0.80), r.uniform(0.25, 0.55), r.uniform(0.05, 0.13), r, SLAG if k % 4 else "steel")
    return p.done()


def slab(p, w, a, b, t, r, mat, n=11):
    """A piece of broken crust: as it froze on top, and torn at its edge."""
    seed = r.uniform(0, 50)
    ring = [(a / 2 * math.cos(q) * f, b / 2 * math.sin(q) * f) for q, f in ((k * math.tau / n + r.uniform(-0.18, 0.18), r.uniform(0.72, 1.10)) for k in range(n))]
    rows = [(0.35, 0.50), (0.80, 0.46), (1.0, 0.22), (0.97, -0.20), (0.80, -0.48), (0.35, -0.50)]
    skin(p, mat, [[w @ Vector((x * f, y * t + 0.35 * t * lump((x * f, y, z * f), 0.12, seed), z * f)) for x, z in ring] for f, y in rows])


def joist(p, w, mat, long, h=0.17, wide=0.09, cut=True):
    """The end of a rolled joist, burnt through."""
    t = 0.008
    line = [(-wide / 2, -h / 2), (wide / 2, -h / 2), (wide / 2, -h / 2 + t), (t / 2, -h / 2 + t), (t / 2, h / 2 - t), (wide / 2, h / 2 - t), (wide / 2, h / 2), (-wide / 2, h / 2), (-wide / 2, h / 2 - t), (-t / 2, h / 2 - t), (-t / 2, -h / 2 + t), (-wide / 2, -h / 2 + t)]
    skin(p, mat, [[w @ Vector((x + (0.012 * math.sin(u * 60 + v * 90) if cut else 0), v, u)) for u, v in line] for x in (-long / 2, long / 2)])


def basket():
    """What it was fed from: straps riveted to four hoops, on two runners, with the last of what was sent to be melted."""
    p, r = Raw("PourBasket"), random.Random(8)
    b = at(7.7, 0.0, -7.6, 24)
    wide = lambda y: 0.65 + 0.22 * y / 1.02  # noqa: E731
    for y in (0.10, 0.36, 0.68, 1.00):
        k = wide(y)
        ring = rounded(k * 2, k * 2, 0.30, 4)
        for v0, v1 in ((y - 0.035, y + 0.035),):
            skin(p, CAST, [[b @ Vector((x * f, v, z * f)) for x, z in ring] for f, v in ((1.0, v0), (1.0, v1), (1 - 0.016 / k, v1), (1 - 0.016 / k, v0), (1.0, v0))], ends=False)
    n = 28
    for t in range(n):
        ring = [rounded(wide(y) * 2 - 0.03, wide(y) * 2 - 0.03, 0.30, 6) for y in (0.06, 1.03)]
        i = int(t / n * len(ring[0]))
        a = math.tau * t / n
        # Where each strap stands is told by its angle, not by the corner's own points, which lie closer together.
        def edge(k):
            c, s = math.cos(a), math.sin(a)  # noqa: B023
            m = max(abs(c), abs(s))
            q = min(k / m, k * 1.18)
            return c * q, s * q
        rows = []
        for y in (0.06, 1.03):
            x, z = edge(wide(y) - 0.022)
            u = Vector((-math.sin(a), 0, math.cos(a)))
            o = Vector((math.cos(a), 0, math.sin(a)))
            rows.append([b @ (Vector((x, y, z)) + u * e * 0.032 + o * d) for e, d in ((-1, 0.0), (1, 0.0), (1, 0.009), (-1, 0.009))])
        skin(p, CAST if t % 9 else "steel", rows)
        for y in (0.36, 0.68, 1.00):
            x, z = edge(wide(y) + 0.002)
            p.lathe("steel", b @ at(x, y, z, 90 - math.degrees(a), FACE), [(0.011, 0.0), (0.008, 0.007), (0, 0.009)], 6)
    p.box(CAST, b @ at(0, 0.085, 0), (1.26, 0.02, 1.26), 0.004)
    for s in (-1, 1):
        p.box("steel", b @ at(s * 0.42, 0.040, 0), (0.10, 0.075, 1.50), 0.010)
        p.lathe("steel", b @ at(s * 0.90, 0.86, 0, 0, 0, -90 * s), [(0.09, -0.06), (0.09, 0.02), (0.045, 0.03), (0.045, 0.10), (0.065, 0.105), (0.065, 0.13), (0, 0.13)], 16)
    p.pipe("mill_yellow", [b @ Vector((0.98, 0.86, 0)), *(b @ Vector((0.98 * math.cos(t), 0.86 + 0.30 * math.sin(t) + 0.10, 0.98 * math.sin(t))) for t in [math.pi * k / 14 for k in range(1, 14)]), b @ Vector((-0.98, 0.86, 0))], 0.026, None, 10)  # the bail, fallen over against the rim
    for k in range(26):
        low = 0.22 + 0.74 * k / 25
        q = b @ at(r.uniform(-0.30, 0.30), low, r.uniform(-0.30, 0.30), r.uniform(0, 360), r.uniform(-24, 24), r.uniform(-30, 30))
        long, mat = r.uniform(0.50, 0.95), ("steel", "yard_frame", "mill_plate", "dull", "yard_grey", SLAG)[k % 6]
        if k % 3 == 0:
            joist(p, q, mat, long)
        elif k % 3 == 1:
            w = r.uniform(0.040, 0.080)
            p.lathe(mat, q @ at(0, 0, 0, 0, 0, 90), [(w, -long / 2), (w, long / 2), (w - 0.008, long / 2), (w - 0.008, -long / 2), (w, -long / 2)], 18)
        else:
            c = (long * 0.75, r.uniform(0.30, 0.50))
            shape = [(-c[0] / 2, -c[1] / 2), (c[0] / 2 - 0.10, -c[1] / 2), (c[0] / 2, -c[1] / 4), (c[0] / 2 - 0.03, c[1] / 2), (-c[0] / 2 + 0.14, c[1] / 2), (-c[0] / 2, c[1] / 3)]
            pierced(p, mat, q @ at(0, 0, 0, 0, 90), shape, [], 0.014, 0.002)
    tag = b @ at(-0.40, 0.72, 0.862)  # a card wired to a strap on the side they came up to it by
    shell(p, "alu", tag @ at(0, 0, 0.012, 0, 0, 3), (0.46, 0.25, 0.003), 0.012, 0.001), mark(p, tag @ at(0, 0, 0.0145, 0, 0, 3), "dry", 0.20)
    p.pipe("steel", [tag @ Vector(v) for v in ((-0.02, 0.105, 0.014), (-0.01, 0.17, 0.02), (0.02, 0.21, -0.01))], 0.002, 0.02, 5)
    return p.done()


def ingot(p, q, seed, mat=INGOT, long=2.90):
    """A bar as it left its mould: narrower at the bottom, a hollow along its top where it sank as it set, a wrinkled skin. Its foot at 0, along z."""
    r, rings, n = random.Random(seed), [], 22
    half, low, high = 0.1125, 0.092, 0.185
    for k in range(n + 1):
        t = k / n
        z = (t - 0.5) * long
        end = min(t, 1 - t) * n
        pull = (0.88 if end < 0.5 else 1.0)
        sink = 0.022 * min(1, end / 3) * (1 + 0.5 * lump((0, 0, z), 0.4, seed))
        ring = []
        for u, v in ((-low, 0.006), (-low + 0.012, 0.0), (low - 0.012, 0.0), (low, 0.006), (half, high - 0.020), (half - 0.010, high), (half * 0.55, high - sink * 0.75), (0.0, high - sink), (-half * 0.55, high - sink * 0.75), (-half + 0.010, high), (-half, high - 0.020)):
            wob = 0.0035 * lump((u * 3, v * 3, z), 0.10, seed)
            ring.append(q @ Vector((u * pull + wob, high / 2 + (v - high / 2) * pull + wob, z)))
        rings.append(ring)
    skin(p, mat, rings, smooth=False)


def bars(name, second):
    """What they made: eighteen in a rack, each a long loaf with its sides drawn in to leave the mould, and strips of wood-hard board between the rows."""
    p, r = Raw(name), random.Random(6)
    for s in (-1, 1):
        for z in (-0.54, 0.54):
            p.box(FRAME, up(s * 1.35, 0, z) @ at(0, 0.012, 0), (0.26, 0.024, 0.24), 0.004)
            for u in (-0.09, 0.09):
                nut(p, at(s * 1.35 + u, 0.024, z + math.copysign(0.07, z)), 0.013)
            loft(p, FRAME, up(s * 1.35, 0, z), [(0.10, 0.10, 0.010, 0.02), (0.10, 0.10, 0.010, 1.48)], n=2)
            p.box(FRAME, up(s * 1.35, 1.487, z), (0.115, 0.012, 0.115), 0.002)
            pierced(p, FRAME, at(s * 1.35, 0.024, z, 0), [(0.05, 0), (0.12, 0), (0.05, 0.26)], [], 0.012, 0.002), pierced(p, FRAME, at(s * 1.35, 0.024, z, 0), [(-0.05, 0), (-0.05, 0.26), (-0.12, 0)], [], 0.012, 0.002)
        p.box(FRAME, at(s * 1.35, 0.12, 0), (0.11, 0.13, 1.0), 0.005)
        p.box(FRAME, at(s * 1.35, 0.72, 0.60 * (1 if second else 1)), (0.05, 0.05, 0.01), 0.002)
    k = 0
    for j in range(5):
        for i in range(4):
            if j == 4 and i in (1, 3):
                continue
            dx, dz = r.uniform(-0.04, 0.04), r.uniform(-0.8, 0.8)
            k += 1
            if second and j == 4 and i == 2:
                continue  # only what is drawn: it was never in reach
            ingot(p, at(dx, 0.192 + j * 0.205, -0.375 + i * 0.25, 90 + dz), 400 + k + 40 * second)
        for s in (-0.8, 0.8):
            p.box("strap", at(s, 0.190 + j * 0.205, 0), (0.07, 0.010, 0.96), 0.002)
    return p.done()


# --- the pot, and all that has to do with it -----------------------------------------------------------------------------------------

def broken(x, z):
    """How the old slag lies where it froze last and broke since: in pieces a hand across, each up or down of the next and at a slant of its own."""
    return bits(x, z, 0.105, 0.048) + bits(x + 3, z, 0.034, 0.013)


def bits(x, z, size, high):
    best = (9.0,)
    i, j = math.floor(x / size), math.floor(z / size)
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            r = random.Random(a * 131 + b * 7919 + 5)
            u, v = (a + r.uniform(0.1, 0.9)) * size, (b + r.uniform(0.1, 0.9)) * size
            d = math.hypot(x - u, z - v)
            if d < best[0]:
                best = (d, r.uniform(-high, high) + (x - u) * r.uniform(-0.3, 0.3) + (z - v) * r.uniform(-0.3, 0.3))
    return best[1]


def slab_seen(p, slot):
    """How high the slag stands, looked down on, for mill/cold_pot.gdshader: what melts beside it freezes to it. From SLAB[0] up, over SLAB[1], to the
    middle of the pot +- SLAB[2]; its top is -z. The shader has the same three."""
    from mathutils.bvhtree import BVHTree
    p.bm.verts.ensure_lookup_table(), p.bm.verts.index_update()
    seen = BVHTree.FromPolygons([v.co.copy() for v in p.bm.verts], [[v.index for v in f.verts] for f in p.bm.faces if f.material_index == slot])
    low, high, wide = SLAB
    n, dots = 256, []
    for j in range(n):
        for i in range(n):
            x, z = ((i + 0.5) / n * 2 - 1) * wide, -((j + 0.5) / n * 2 - 1) * wide
            hit = seen.ray_cast(Vector((x, 2.0, z)), Vector((0, -1, 0)))[0]
            v = min(1.0, max(0.0, ((hit.y if hit else low) - low) / high))
            dots += [v, v, v, 1.0]
    img = bpy.data.images.new("cold_pot", n, n, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels = dots
    img.filepath_raw, img.file_format = str(Path(__file__).resolve().parents[2] / "mill/cold_pot.png"), "PNG"
    img.save()


SLAB = (0.40, 0.60, 0.75)


def pot():
    """The cold pot, its middle at 0. Copper fingers with water in them stand in a ring, close but not touching; the coil goes round, wrapped; posts of
    glazed stuff hold it off. The last melt froze slopped over to one side."""
    p = Raw("PourPot")
    n = 30
    for k in range(n):
        a = math.tau * k / n
        q = up(0.78 * math.cos(a), -0.82, 0.78 * math.sin(a), -math.degrees(a) + 90)
        loft(p, "copper", q, [(0.148, 0.115, 0.020, 0.0), (0.148, 0.115, 0.020, 1.56), (0.138, 0.100, 0.030, 1.64), (0.110, 0.070, 0.030, 1.66)], n=3)
        c = at(1.02 * math.cos(a), -0.735, 1.02 * math.sin(a), -math.degrees(a))  # where its water went in, and a stub of pipe to the ring main
        p.lathe("bronze", c, [(0.022, -0.02), (0.022, 0.03), (0.030, 0.032), (0.030, 0.055), (0.018, 0.06), (0, 0.06)], 6)
        p.pipe("copper", [c @ Vector((0, 0.055, 0)), c @ Vector((0, 0.10, 0)), c @ Vector((-0.17, 0.10, 0))], 0.012, 0.03, 6)
    p.lathe("copper", at(0, -0.84, 0), [(0, 0.0), (0.84, 0.0), (0.84, 0.10), (0.70, 0.14), (0, 0.10)], 48)
    rows = 4
    for k in range(rows):  # the coil: hollow bar, taped and varnished, each turn a finger from the next
        y = -0.60 + k * 0.34
        prof = [(0.955, 0.0), (1.115, 0.0), (1.140, 0.025), (1.140, 0.215), (1.115, 0.240), (0.955, 0.240), (0.930, 0.215), (0.930, 0.025), (0.955, 0.0)]
        p.lathe("webbing", at(0, y, 0), prof[::1], 72)
        for t in range(72):  # each wrap laps the last
            q = at(0, y, 0, t * 5 + 2 * k)
            skin(p, "webbing", [[q @ Vector((s * 0.016 + (v - 0.12) * 0.16, v, r_)) for s in (-1, 1)] + [q @ Vector((s * 0.016 + (v - 0.12) * 0.16, v, r_ - 0.004)) for s in (1, -1)] for r_, v in ((1.112, -0.002), (1.1435, 0.026), (1.1435, 0.214), (1.112, 0.242))]) if t % 2 == 0 else None
        if k < rows - 1:  # and where one goes up into the next
            q = at(0, y, 0, -52)
            skin(p, "webbing", [[q @ Vector((u, v + 0.12 + h, 1.05 + d)) for d, h in ((-0.07, -0.10), (0.07, -0.10), (0.07, 0.10), (-0.07, 0.10))] for u, v in ((-0.20, 0.0), (-0.09, 0.06), (0.09, 0.28), (0.20, 0.34))])
    for s in (-1, 1):  # its two ends come out to a pair of copper lugs, on the side the leads are. Two empty holes in each
        q = at(0, 0, 0, -90 + s * 11)
        y = -0.48 if s < 0 else 0.42
        p.box("webbing", q @ at(0, y, 1.13), (0.16, 0.20, 0.10), 0.02)
        pierced(p, "copper", q @ at(0, y - 0.10, 1.26, 0, 90), rounded(0.16, 0.24, 0.02, 3), [moved([(0.017 * math.cos(t * math.tau / 10), 0.017 * math.sin(t * math.tau / 10)) for t in range(10)], 0, v) for v in (-0.05, 0.04)], 0.030, 0.003)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        c = up(1.175 * math.cos(a), -0.74, 1.175 * math.sin(a), -math.degrees(a) + 90)
        loft(p, "ceramic", c, [(0.13, 0.060, 0.012, 0.0), (0.13, 0.060, 0.012, 1.50)], n=2)
        for y in (-0.60, -0.42, -0.08, 0.26, 0.60):
            nut(p, at(1.205 * math.cos(a), y, 1.205 * math.sin(a), 90 - math.degrees(a), FACE), 0.016)
        p.box("steel", c @ at(0, 0, 0.02) @ at(pitch=0), (0.17, 0.10, 0.05), 0.006)
    p.lathe(FRAME, at(0, -1.02, 0), [(0.34, 0.0), (1.14, 0.0), (1.20, 0.012), (1.20, 0.03), (1.16, 0.035), (1.16, 0.215), (1.20, 0.22), (1.20, 0.245), (1.14, 0.255), (0.34, 0.24), (0.34, 0.0)], 64)
    for k in range(24):
        p.box(FRAME, at(0, -0.895, 0, k * 15) @ at(0, 0, 1.175), (0.012, 0.18, 0.045), 0.002)
    ring_of(p, at(0, -0.765, 0), 12, 1.10, 0.016)
    p.lathe("steel", at(0, -1.02, 0), [(0, -0.20), (0.09, -0.20), (0.15, -0.185), (0.21, -0.12), (0.21, 0.02), (0, 0.02)], 28), ring_of(p, at(0, -1.02, 0, 0, 180), 8, 0.28, 0.016)
    for k in range(3):  # the small coil round the nozzle, that melted the plug
        p.lathe("copper", at(0, -1.20 + k * 0.045, 0), [(0.225 + 0.016 * math.cos(t * math.tau / 8), 0.016 * math.sin(t * math.tau / 8)) for t in range(9)], 24)
    p.lathe("steel", at(0, 0.80, 0), [(0.86, 0.0), (0.86, 0.10), (0.875, 0.13), (0.90, 0.14), (1.225, 0.14), (1.25, 0.125), (1.25, 0.0), (1.235, -0.02), (0.90, -0.02), (0.86, 0.0)][::-1], 72)
    ring_of(p, at(0, 0.94, 0), 24, 1.17, 0.014)
    for k in range(3):  # what the jaws had hold of
        q = at(0, 0.87, 0, k * 120)
        p.box(CAST, q @ at(0, 0.045, 1.30), (0.40, 0.10, 0.24), 0.014)
        # Bolted down through the rim, and spat on for as long as it was there. Where this is drawn the jaws stand on them, so the marks are laid by hand.
        for e in (-0.145, 0.145):
            nut(p, q @ at(e, 0.095, 1.232), 0.021)
        mark(p, q @ at(0.02 * k - 0.03, 0.095, 1.312, 0, -90), f"burnt{k + 1}", 0.19, 25 * k - 20, laid=True), mark(p, q @ at(0.05 - 0.05 * k, 0.095, 1.30, 0, -90), f"spat{k + 1}", 0.17, 70 * k, 0.0022, laid=True)
        for e in (-0.15, 0.15):
            pierced(p, CAST, q @ at(e, 0, 0, -90), [(1.22, 0.0), (1.40, 0.0), (1.24, -0.22), (1.22, -0.22)], [], 0.030, 0.004)
    for s in (-1, 1):
        # The lug the bow is pinned to: it stands between the two cheeks of the bow, and the pin goes through it.
        head = [(0.092 * math.cos(math.radians(d)), 0.12 + 0.092 * math.sin(math.radians(d))) for d in range(0, 181, 15)]
        pierced(p, "steel", at(s * 1.06, 0.90, 0), [(-0.185, 0.0), (0.185, 0.0), (0.175, 0.052), (0.110, 0.075), *head, (-0.110, 0.075), (-0.175, 0.052)],
                [[(0.059 * math.cos(math.tau * t / 28), 0.12 + 0.059 * math.sin(math.tau * t / 28)) for t in range(28)]], 0.150, 0.007)
        for e in (-1, 1):  # the ring worn bright round the hole
            p.lathe("steel", at(s * 1.06, 1.02, e * 0.075, 0, FACE * e), [(0.060, -0.004), (0.060, 0.007), (0.076, 0.007), (0.079, 0.004), (0.079, -0.004)], 28)
    # The last of it: tipped, wrinkled where the skin slid as it froze.
    slot = p._slot(SLAG)
    rows_ = []
    sharp = lambda x, y, z: broken(x, z) * min(1, max(0, (y - 0.50) / 0.10)) * min(1, max(0, (0.71 - math.hypot(x, z)) / 0.08))  # noqa: E731
    fine = 48
    for j_ in range(fine + 1):
        j = 16 * j_ / fine
        rad = 0.735 * (1 - j / 16)
        rows_.append([Vector((rad * math.cos(t), 0.46 - 0.20 * rad * math.sin(t) - 0.030 * math.cos(j * 1.6 + math.sin(t * 2) * 1.1 + 2.0 * lump((math.cos(t), math.sin(t), j * 0.1), 0.9, 7)) * (j / 16) ** 0.5 * (1 - (j / 16) ** 3) + 0.030 * lump((rad * math.cos(t), rad * math.sin(t), 0), 0.14, 5), rad * math.sin(t))) for t in [math.tau * i / 180 for i in range(180)]])
    for row in rows_:
        for v in row:
            v.y += sharp(v.x, v.y, v.z)
    from parts import lofted
    lofted(p, SLAG, rows_[::-1], True, (0, 5, 0))
    path = curve([Vector((0, y, z)) for z, y in ((-0.42, 0.60), (-0.70, 0.80), (-0.90, 0.99), (-1.12, 1.01), (-1.27, 0.88), (-1.30, 0.52), (-1.27, 0.10), (-1.29, -0.34), (-1.27, -0.72), (-1.30, -1.04), (-1.30, -1.24))], 0.024)
    rings = []
    for i, c in enumerate(path):
        t = i / (len(path) - 1)
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        out = Vector((1, 0, 0)).cross(way)
        out = out if (c + out - Vector((0, 0.2, 0))).length > (c - out - Vector((0, 0.2, 0))).length else -out
        wide = (0.40 + 0.09 * math.sin(t * 6)) * (1 - t) ** 0.55 + 0.045
        thick = (0.085 + 0.03 * math.sin(t * 5)) * (1 - t * 0.5)
        ring = []
        for g in [math.tau * k / 56 for k in range(56)]:
            u = t * 59  # what was one ring in the first drawing of it
            f = 1 + 0.40 * lump((math.cos(g), math.sin(g), u * 0.12), 0.8, 3) + 0.18 * lump((math.cos(g) * 2, math.sin(g) * 2, u * 0.3), 0.6, 9)
            v = c + Vector((math.cos(g) * wide * f, 0, 0)) + out * (math.sin(g) * thick * f + 0.010 * math.sin(u * 1.35 + math.cos(g) * 1.5))
            v.y += sharp(v.x, v.y, v.z)
            ring.append(v)
        rings.append(ring)
    skin(p, SLAG, rings, True, False, True)
    slab_seen(p, slot)
    for k, a in enumerate((-0.50, -0.43, 0.47)):  # three runs beside it, that went over the edge of the rim and froze as they hung
        a, rad, long = a - math.pi / 2, (0.012, 0.016, 0.013)[k], (0.05, 0.21, 0.13)[k]
        # Each comes out from under the slab and over the top of the rim before it goes down.
        way = curve([Vector((x * (-1 if a > -math.pi / 2 else 1), y, z)) for x, z, y in ((-0.30, 1.13, 0.946), (-0.17, 1.150, 0.943), (-0.055, 1.185, 0.941))] + [Vector((0, y, z)) for z, y in ((1.222, 0.941), (1.238, 0.937), (1.250, 0.922), (1.255, 0.89), (1.257, 0.80), (1.256, 0.77 - long))], 0.012)
        q, rings = at(0, 0, 0, 90 - math.degrees(a)), []
        for i, c in enumerate(way):
            t, d = i / (len(way) - 1), (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
            out = Vector((0, 1, 0)) if c.y > 0.9405 else Vector((0, d.z, -d.y))
            out = (out - d * out.dot(d)).normalized()
            side = out.cross(d)
            fat = rad * math.sqrt(max(0.02, 1 - (1 - min(1, t / 0.12)) ** 2)) * (1 - 0.45 * min(1, t / 0.8)) + rad * 0.55 * math.exp(-((t - 0.95) / 0.05) ** 2) * (1 if i < len(way) - 1 else 0)
            fat *= 1 + 0.10 * math.sin(i * 0.7 + k * 2)
            rings.append([q @ (c + side * (math.cos(g) * fat * (1.7 - 0.7 * min(1, t / 0.6))) + out * (math.sin(g) * fat)) for g in [math.tau * j / 14 for j in range(14)]])
        skin(p, SLAG, rings, smooth=True)
    mark(p, at(1.166 * math.cos(math.radians(112)), -0.86, 1.166 * math.sin(math.radians(112)), 90 - 112) @ at(0, 0, 0.06), "maker", 0.13)
    return p.done()


def arch():
    """What the pot is lifted by: one forged bow from lug to lug, and an eye at the top of it. Drawn about the pot's middle, as it is when it is on."""
    p, n = Raw("PourArch"), 24
    bow = [(1.06 * math.cos(t), 0.98 + 0.62 * math.sin(t) ** 0.8, t) for t in [math.pi * k / n for k in range(1, n)]]
    rings = []
    for x, y, t in bow:
        thin, wide = 0.060 + 0.030 * abs(math.cos(t)), 0.105
        rings.append([Vector((x + u * math.cos(t), y + u * math.sin(t), v)) for u, v in rounded(thin * 2, wide * 2, 0.022, 3)])
    skin(p, "mill_yellow", rings)
    for s in (-1, 1):
        for z in (-0.125, 0.125):
            pierced(p, "mill_yellow", at(s * 1.06, 0, z), [(-0.13, 0.90), (0.13, 0.90), (0.13, 1.10), (0.09, 1.22), (-0.09, 1.22), (-0.13, 1.10)], [], 0.060, 0.010)
        p.lathe("steel", at(s * 1.06, 1.02, 0, 0, FACE), [(0, -0.25), (0.080, -0.25), (0.085, -0.24), (0.085, -0.16), (0.055, -0.155), (0.055, 0.155), (0.070, 0.16), (0.070, 0.20), (0, 0.20)], 18)
        p.pipe("steel", [(s * 1.06, 1.10, 0.18), (s * 1.06, 0.92, 0.18), (s * 1.06 + 0.03, 0.88, 0.19)], 0.006, 0.01, 6)  # a split pin through its end
    p.lathe("steel", at(0, 1.70, 0, 0, FACE), [(0.078 + 0.048 + 0.048 * -math.cos(t * math.tau / 10), 0.055 * math.sin(t * math.tau / 10)) for t in range(11)], 32)
    p.box("steel", at(0, 1.575, 0), (0.24, 0.05, 0.16), 0.014)
    mark(p, at(0.45, 1.555, 0.106, 0, 0, -26), "swl", 0.085)
    return p.done()


def jaw():
    """One of three that hold it down. Its foot at 0 on the ring, it reaches in along -z over the pot's rim. A screw through its nose bears on the pot."""
    p = Raw("PourJaw")
    out = [(-0.10, 0.02), (0.24, 0.02), (0.25, 0.55), (0.22, 0.85), (0.13, 1.08), (-0.02, 1.24), (-0.24, 1.30), (-0.42, 1.28), (-0.54, 1.20), (-0.54, 1.06), (-0.36, 1.05), (-0.20, 1.04), (-0.08, 0.96), (0.0, 0.80), (0.02, 0.55), (0.0, 0.24)]
    for x in (-0.105, 0.105):
        pierced(p, FRAME, at(x, 0, 0, -90), out, [[(0.13 + 0.045 * math.cos(t * math.tau / 10), 0.42 + 0.10 * math.sin(t * math.tau / 10)) for t in range(10)]], 0.034, 0.006)
    for y, z in ((0.62, 0.13), (1.17, -0.16), (0.30, 0.11)):
        p.box(FRAME, at(0, y, z), (0.18, 0.10, 0.12), 0.006)
        for s in (-1, 1):
            nut(p, at(s * 0.122, y, z, 0, 0, -90 * s), 0.018)
    for s in (-1, 1):  # two lugs welded to the ring, and the pin it turns on
        pierced(p, "steel", at(s * 0.185, 0, 0, -90), [(-0.17, 0.0), (0.24, 0.0), (0.14, 0.16), (0.06, 0.22), (-0.03, 0.20), (-0.10, 0.12)], [], 0.040, 0.005)
        p.lathe("steel", at(s * 0.205, 0.10, 0.02, 0, 0, -90 * s), [(0.075, 0.0), (0.075, 0.03), (0.045, 0.035), (0.045, 0.055), (0, 0.055)], 16)
    p.lathe("steel", at(0, 1.02, -0.44), [(0, 0.0), (0.075, 0.0), (0.080, 0.012), (0.080, 0.045), (0.036, 0.055), (0.036, 0.40), (0.060, 0.402), (0.060, 0.46), (0, 0.46)], 16)
    p.lathe("steel", at(0, 1.295, -0.44), [(0.07, 0.0), (0.07, 0.05), (0.036, 0.055)], 6), p.tube("steel", (-0.13, 1.45, -0.44), (0.13, 1.45, -0.44), 0.011, 8)
    # What slopped over it and froze.
    slab(p, at(0.02, 1.06, -0.30, 20, 14, 6), 0.34, 0.30, 0.09, random.Random(5), SLAG)
    return p.done()


def door():
    """Half of the letting door, its meeting edge at x 0 and the rest of it along +x. Its top at 0: steel, with blocks laid on it."""
    p, r = Raw("PourDoor"), random.Random(9)
    w = PIT / 2 + 0.05
    p.box("yard_grey", at(w / 2, -0.10, 0), (w - 0.02, 0.020, PIT - 0.06), 0.004)
    for i in range(5):
        for j in range(10):
            if r.random() < 0.97:
                p.box(CAST, at(0.17 + (i + 0.5) * (w - 0.22) / 5, -0.050 + r.uniform(-0.003, 0.003), -PIT / 2 + 0.05 + (j + 0.5) * (PIT - 0.10) / 10, r.uniform(-0.4, 0.4)), ((w - 0.22) / 5 - 0.012, 0.075, (PIT - 0.10) / 10 - 0.012), 0.007)
    p.box("steel", at(0.075, -0.09, 0), (0.13, 0.17, PIT - 0.08), 0.010)
    for z in (-2.35, -1.2, 0.0, 1.2, 2.35):  # what stiffens it, underneath
        pierced(p, FRAME, at(0.14, -0.11, z), [(0, 0), (w - 0.24, 0), (w - 0.24, -0.09), (w * 0.6, -0.17), (0, -0.17)], [], 0.018, 0.003)
    for x in (0.16, w - 0.10):
        p.box(FRAME, at(x, -0.19, 0), (0.12, 0.018, PIT - 0.12), 0.003)
    for k in range(3):
        slab(p, at(r.uniform(0.5, 2.0), 0.02, r.uniform(-1.6, 1.6), r.uniform(0, 360)), r.uniform(0.2, 0.5), r.uniform(0.2, 0.4), 0.05, r, SLAG)
    mark(p, up(1.3, -0.010, 0.4, 40), "spat1", 1.6), mark(p, up(1.0, -0.010, -1.5, 160), "spat3", 1.2)
    return p.done()


def wagon():
    """The moulds: four long troughs of cast iron side by side on a wagon that stepped along under the nozzle. Two bars are in them still. It was run aside
    when the pot was let go of."""
    p = Raw("PourWagon")
    q = at(OUT - 1.86, -2.93, 0)
    for s in (-1, 1):
        for y in (-0.045, 0.145):
            p.box(FRAME, q @ at(s * 0.46, y, 0), (0.14, 0.014, 4.3), 0.003)
        p.box(FRAME, q @ at(s * 0.46, 0.05, 0), (0.012, 0.18, 4.3), 0.002)
        for z in (-2.22, 2.22):
            p.lathe("steel", q @ at(s * 0.46, 0.022, z, 0, FACE), [(0, -0.05), (0.068, -0.05), (0.090, -0.045), (0.090, -0.028), (0.068, -0.022), (0.066, 0.045), (0, 0.045)], 20)
            p.box("cast_dark", q @ at(s * 0.46, 0.03, z - math.copysign(0.10, z)), (0.18, 0.16, 0.05), 0.008)
    for z in (-2.0, -1.0, 0.0, 1.0, 2.0):
        p.box(FRAME, q @ at(0, 0.10, z), (0.92, 0.09, 0.10), 0.004)
    # Cast in one, thick where it is hottest, with ears to be lifted by.
    prof = [(-0.150, 0.0), (0.150, 0.0), (0.158, 0.02), (0.166, 0.235), (0.170, 0.265), (0.116, 0.265), (0.093, 0.058), (0.080, 0.050), (-0.080, 0.050), (-0.093, 0.058), (-0.116, 0.265), (-0.170, 0.265), (-0.166, 0.235), (-0.158, 0.02)]
    for k in range(4):
        w = q @ at(-0.525 + k * 0.350, 0.150, (0.02, -0.015, 0.0, 0.03)[k], (0.3, -0.2, 0.1, -0.35)[k])
        skin(p, CAST, [[w @ Vector((u, v, z)) for u, v in prof] for z in (-1.52, 1.52)])
        for s in (-1, 1):
            loft(p, CAST, w @ at(0, 0.135, s * 1.52, 0 if s > 0 else 180), [(0.318, 0.262, 0.012, -0.055), (0.318, 0.262, 0.012, 0.0)], n=2)
            p.lathe(CAST, w @ at(0, 0.17, s * 1.52, 0, FACE * s), [(0.05, 0.0), (0.042, 0.08), (0.060, 0.085), (0.060, 0.11), (0, 0.11)], 14)
        if k in (0, 2):
            ingot(p, w @ at(0, 0.052, 0), 470 + k)
        else:
            p.box(SLAG, w @ at(0.03, 0.054, 0.4 * k - 0.8), (0.11, 0.012, 0.7), 0.004)
    return p.done()


def ribbon(p, mat, points, prof, ends=True):
    """A bar of that outline led along points, turning with them; its x stays level."""
    q, rings, side = [Vector(v) for v in points], [], None
    for i in range(len(q)):
        way = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized()
        flat = way.cross(Vector((0, 1, 0))).normalized()
        side = flat if side is None or flat.dot(side) > 0 else -flat
        over = side.cross(way).normalized()
        over = over if over.y > 0 else -over
        rings.append([q[i] + side * u + over * v for u, v in prof])
    skin(p, mat, rings, ends)


FIN = [(-0.33, -0.020), (0.33, -0.022), (0.345, 0.0), (0.33, 0.022), (0.05, 0.030), (0.0, 0.045), (-0.05, 0.030), (-0.33, 0.020), (-0.345, 0.0)]
WAY = [(0.10, 0.0, -2.35), (-0.10, 0.0, -1.95), (-0.50, -0.02, -1.55), (-1.05, -0.06, -1.24), (-1.62, -0.12, -1.02), (-2.12, -0.21, -0.86), (-2.55, -0.34, -0.66)]  # as pour.py has it


def bent():
    """A fin of a window that the break tore loose at one end and bent into the shaft. Its good end is in the wall at x 0."""
    p, r = Raw("PourBent"), random.Random(5)
    turned = [(v * 0.95, u * 0.82) for u, v in FIN]
    ribbon(p, "yard_matt", curve(WAY, 0.12), turned)
    for y, tall, long in ((-0.215, 0.13, 0.20), (-0.105, 0.12, 0.42), (0.005, 0.13, 0.27), (0.115, 0.12, 0.55), (0.22, 0.12, 0.16)):  # it was pulled apart, not sawn
        bow = r.uniform(-0.10, 0.10)
        m = at(-2.53, -0.335 + y, -0.67, -65, r.uniform(-5, 9))
        loft(p, "yard_matt" if tall > 0.125 else "steel", m, [(0.044, tall, 0.006, -0.10), (0.042, tall * 0.98, 0.006, long * 0.25, bow * 0.05, 0.0), (0.034, tall * 0.80, 0.006, long * 0.6, bow * 0.4, 0.01), (0.016, tall * 0.42, 0.005, long * 0.88, bow * 0.9, 0.02), (0.006, 0.02, 0.002, long, bow * 1.2, 0.03)], n=2)
    return p.done()


def stub():
    p = Raw("PourStub")
    turned = [(v * 0.95, u * 0.82) for u, v in FIN]
    ribbon(p, "yard_matt", [WAY[0], WAY[1], (-0.17, 0.0, -1.86)], turned), ribbon(p, "edge", [(-0.166, 0.0, -1.865), (-0.185, 0.0, -1.84)], turned)
    return p.done()


def sight():
    """What they aimed by. A post with a notch in it at a droid's eye, and at 5.9 m, on the sill of the long window, a bead. Its foot at 0, the notch at 1.50."""
    p = Raw("PourSight")
    p.lathe(IRON, HERE, [(0.20, 0.0), (0.20, 0.020), (0.19, 0.026), (0.075, 0.032), (0.060, 0.05), (0.052, 0.20), (0.050, 0.62), (0.058, 0.64), (0.058, 0.70), (0.040, 0.71)], 28)
    ring_of(p, at(0, 0.026, 0), 4, 0.15, 0.014)
    p.lathe(IRON, HERE, [(0.030, 0.68), (0.030, 1.30), (0.024, 1.31), (0, 1.31)], 18)  # it slides, and is held by a screw
    p.lathe("bronze", at(0.058, 0.67, 0, 0, 0, -90), [(0.012, 0.0), (0.012, 0.03), (0.030, 0.032), (0.030, 0.044), (0, 0.044)], 12)
    pierced(p, IRON, at(0, 1.30, 0, 90), [(-0.085, 0.0), (0.085, 0.0), (0.085, 0.070), (-0.085, 0.070)], [], 0.022, 0.003)
    for s in (-1, 1):
        loft(p, "bronze", up(0, 1.368, s * 0.060), [(0.018, 0.030, 0.004, 0.0), (0.014, 0.020, 0.003, 0.11), (0.008, 0.006, 0.002, 0.185)], n=2)
    # The bead, on a foot screwed to the sill.
    p.box("bronze", at(5.9, SILL + 0.004, 0), (0.09, 0.012, 0.05), 0.002), p.lathe("bronze", at(5.9, SILL, 0), [(0.012, 0.0), (0.010, 0.05), (0.005, 0.08), (0.004, 0.485), (0.0, 0.485)], 10)
    p.lathe("bronze", at(5.9, 1.356, 0), [(0.024 * math.sin(t * math.pi / 8), -0.024 * math.cos(t * math.pi / 8)) for t in range(9)], 14)
    return p.done()


def stand():
    """What the lever turns on, beside the sight: a post, and the wire from it down through the floor."""
    p = Raw("PourStand")
    p.box(IRON, at(0, 0.012, 0), (0.40, 0.024, 0.40), 0.004)
    for x in (-0.15, 0.15):
        for z in (-0.15, 0.15):
            nut(p, at(x, 0.024, z), 0.014)
    loft(p, "yard_grey", up(0, 0, 0), [(0.15, 0.15, 0.012, 0.02), (0.15, 0.15, 0.012, 0.86)], n=2)
    for k in range(4):
        pierced(p, "yard_grey", at(0, 0.024, 0, k * 90), [(0.075, 0.0), (0.165, 0.0), (0.165, 0.02), (0.075, 0.17)], [], 0.010, 0.002)
    for s in (-1, 1):
        pierced(p, "steel", at(0, 0.80, s * 0.085), [(-0.09, 0.0), (0.09, 0.0), (0.09, 0.20), (0.05, 0.275), (-0.05, 0.275), (-0.09, 0.20)], [], 0.016, 0.003)
    q = at(-0.075, 0.50, 0, -90)  # what is in it is got at by this
    shell(p, FRAME, q @ at(0, 0, 0.004), (0.112, 0.36, 0.006), 0.010, 0.002)
    bolts(p, q, [(a * 0.043, b * 0.166, 0.007) for a in (-1, 1) for b in (-1, 1)], 0.0055)
    # A quadrant with two notches, the wire off the foot of the lever, and a pipe for that to go down.
    p.pipe("yard_rope", [(0.02, 0.94, 0.10), (0.13, 0.90, 0.12), (0.20, 0.72, 0.12), (0.20, 0.0, 0.12)], 0.006, 0.05, 7), p.tube("steel", (0.20, 0.0, 0.12), (0.20, 0.42, 0.12), 0.016, 10)
    p.box("steel", at(0.14, 0.34, 0.12), (0.14, 0.025, 0.012), 0.002)
    return p.done()


def lever():
    """What opens the hook, when that hangs outside. Drawn standing at rest, its pivot at 0."""
    p = Raw("PourLever")
    pierced(p, "steel", at(0, 0, 0), [(-0.045, -0.07), (0.045, -0.07), (0.032, 0.10), (0.019, 0.62), (-0.019, 0.62), (-0.032, 0.10)], [], 0.022, 0.003)
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, -0.080), (0.040, -0.080), (0.040, 0.080), (0, 0.080)], 18)
    p.lathe("tag_red", at(0, 0.50, 0), [(0, 0.0), (0.020, 0.0), (0.024, 0.03), (0.021, 0.08), (0.025, 0.14), (0.028, 0.19), (0.020, 0.215), (0, 0.220)], 16)
    return p.done()


def hook():
    """The hook: a heavy block of cast iron, so that the rope hangs straight with nothing on it. What it carries has its eye round 0."""
    p, y = Raw("PourHook"), 0.583
    p.lathe("mill_yellow", at(0, 0, 0, 5), [(0.070, y - 0.04), (0.13, y - 0.035), (0.195, y + 0.015), (0.205, y + 0.05), (0.205, y + 0.12), (0.17, y + 0.185), (0.085, y + 0.245), (0.075, y + 0.26)], 36)
    p.lathe("steel", HERE, [(0.075, y + 0.25), (0.080, y + 0.265), (0.066, y + 0.30), (0.062, y + 0.42), (0.056, y + 0.43)], 20)  # the socket the rope is cast into
    p.lathe("steel", HERE, [(0.0, y - 0.135), (0.050, y - 0.135), (0.062, y - 0.12), (0.062, y - 0.055), (0.075, y - 0.05), (0.075, y - 0.03)], 20)
    line = curve([Vector((x, y + v, 0)) for x, v in ((0, -0.10), (0.0, -0.20), (0.055, -0.285), (0.115, -0.37), (0.118, -0.46), (0.045, -0.545), (-0.050, -0.550), (-0.118, -0.49), (-0.150, -0.40))], 0.022)
    rings, many = [], len(line)
    for i, c in enumerate(line):
        t = i / (many - 1)
        way = (line[min(i + 1, many - 1)] - line[max(i - 1, 0)]).normalized()
        out = way.cross(Vector((0, 0, 1)))
        fat = 0.036 + 0.018 * math.sin(math.pi * min(1, max(0, (t - 0.12) / 0.80))) ** 0.8
        fat = fat if t < 0.86 else 0.036 * (1 - (t - 0.86) / 0.14 * 0.55)
        rings.append([c + out * (fat * (1.0 if math.cos(a) < 0 else 1.12) * math.cos(a)) + Vector((0, 0, fat * 0.78 * math.sin(a))) for a in [math.tau * k / 14 for k in range(14)]])
    skin(p, "steel", rings, smooth=True)
    p.box("steel", at(-0.062, y - 0.245, 0, 0, 0, 34), (0.022, 0.245, 0.040), 0.004), p.tube("steel", (0.0, y - 0.155, -0.045), (0.0, y - 0.155, 0.045), 0.012, 9)  # the tongue that shuts it
    p.box("steel", at(0, y + 0.085, 0.198), (0.155, 0.062, 0.016), 0.002)
    mark(p, at(0, y + 0.085, 0.206), "swl", 0.052)
    return p.done()


# --- where it all stands -----------------------------------------------------------------------------------------------------------

LAMPS = ((RIBS[1], -6.0), (RIBS[1], 6.0), (RIBS[4], -6.0), (RIBS[4], 6.0), (RIBS[3], -7.4), (RIBS[3], 7.4))  # as mill_pour.gd has them
MOVED = {"PourPot": (OUT, 0.10, 0, 0), "PourArch": (OUT, 0.10, 0, 0), "PourHook": (OUT, 2.60, 0, 0), "PourLever": (12.6, 1.02, 1.15, 0), "PourBent": (4.0, 46.12, 0, 0)}


def stands():
    out = {}
    add = lambda n, x=0.0, y=0.0, z=0.0, yaw=0: out.setdefault(n, []).append((x, y, z, yaw))  # noqa: E731
    kinds, r = {-1: "BACBCA", 1: "CBABAC"}, random.Random(12)
    last = {}
    for s in (-1, 1):
        for k in range(6):
            x, yaw = (RIBS[k] + RIBS[k + 1]) / 2, 0 if s < 0 else 180
            add("PourWall" + kinds[s][k], x, 0, s * (HALF - IN), yaw)
            for i in range(5):
                u = ((i + 0.5) / 5 - 0.5) * (BAY - 0.90)
                here = x + u if s < 0 else x - u
                if s < 0 and k == 1 and here > -5.2 or (s, k, i) in ((-1, 3, 3), (1, 1, 1), (1, 4, 3), (-1, 4, 0)):
                    continue  # where the pipes come down, and where one is gone
                many = [q for q in (1, 2, 3, 4, 1, 2, 3, 4, 5, 6, 7) if q != last.get("sheet") and (q < 5 or last.get(q, -9) < k * 5 + i - 9)]
                q = r.choice(many)
                last["sheet"], last[q] = q, k * 5 + i
                add(f"PourSheet{q}", here, r.uniform(-0.02, 0.02), s * (HALF - IN), yaw)
        for k, x in enumerate(RIBS):
            add("PourRib" + "AB"[(k + (s > 0)) % 2], x, 0, s * (HALF - IN), 0 if s < 0 else 180)
    for k, z in enumerate([a + i * 0.985 for a, n in ((-9.55, 6), (-2.46, 6), (4.0, 6)) for i in range(n)]):  # and a few behind the banks
        if k in (2, 8, 9, 15):
            continue
        q = r.choice([q for q in range(1, 8) if q != last["sheet"]])
        last["sheet"] = q
        add(f"PourSheet{q}", X0 + IN, r.uniform(-0.02, 0.02), z, 90)
    for k in (0, 1, 4, 5):
        add("PourRoof" + "ABAB"[k % 4] if k < 4 else "PourRoof" + "AB"[k % 2], (RIBS[k] + RIBS[k + 1]) / 2, 0, 0, 180 if k in (1, 4) else 0)
    for k in (0, 1, 2, 4, 5, 6):
        add("PourBeam", RIBS[k])
    for x, z in LAMPS:
        add("PourLamp", x, (HEAD if x != RIBS[3] else LOW) - 0.80, z)
    for n in ("PourRound", "PourBanks", "PourAhead", "PourFloor", "PourPit", "PourPipes", "PourRail", "PourOdds", "PourLeads", "PourWinch", "PourSkimmer", "PourBasket", "PourWagon"):
        add(n)
    add("PourNeck", OUT, 122.0 - 102.4, 0), add("PourBarsA", -8.2, 0, 9.6), add("PourBarsB", -11.6, 0, 9.6)
    add("PourSight", 13.2, 0, 0), add("PourStand", 12.6, 0, 1.15)
    for y in (46.12, 82.12):
        add("PourStub", 4.0, y, 0)
    for k in range(3):
        a = math.tau * k / 3
        add("PourJaw", OUT + math.sin(a) * 1.62, 0.08, math.cos(a) * 1.62, k * 120)
    add("PourDoor", OUT, -4.45, 0, 0), add("PourDoor", OUT, -4.45, 0, 180)
    for n, place in MOVED.items():
        add(n, *place)
    return out


GOES = ("PourPot", "PourArch", "PourHook", "PourLever", "PourBent", "PourJaw", "PourDoor")  # what mill_pour.gd puts up itself, for it moves


def eyes_of(ob):
    from landing import round_about
    if ob.name in GOES or ob.name in ("PourStub", "PourSight", "PourStand", "PourLamp", "PourBarsA", "PourBarsB", "PourLeads", "PourSkimmer", "PourBasket", "PourWinch"):
        return round_about(ob)
    here = [Vector((x, -z, h)) for x in (-13.0, -10.0, -6.5, -3.5, -0.8, 2.35, 5.6, 8.5, 11.5, 14.5, 18.0) for z in (-9.6, -7.0, -3.5, 0.0, 3.5, 7.0, 9.2) for h in (0.6, 1.7, 3.4, 6.5, 10.0)]
    down = [Vector((OUT + x, -z, h)) for x in (-1.9, 0.0, 1.9) for z in (-2.1, 0.0, 2.1) for h in (0.6, -0.7, -1.7, -2.6, -3.9)]
    over = [Vector((OUT + x, -z, h)) for x in (-1.0, 0, 1.0) for z in (-1.0, 0, 1.0) for h in (11.0, 12.3, 13.4, 15.0, 17.0, 19.0, 21.0)]
    # Each piece is weighed alone, with nothing else in the way: an eye that could never look at one has to be left out here.
    if ob.name in ("PourPit", "PourWagon"):
        return down + [e for e in here if abs(e.x - OUT) < 5 and e.z < 7]
    if ob.name == "PourNeck":
        return over
    if ob.name == "PourAhead":  # and by whoever hangs outside it
        return here + [Vector((x, -z, h)) for x in (21.0, 24.0, 30.0) for z in (-5.0, 0.0, 5.0) for h in (-3.0, 1.5, 6.0)]
    return here


def main(out):
    start()
    marks_of("melt")
    for which in "ABC":
        long_wall("PourWall" + which, which)
    for k in range(1, 8):
        sheet(k)
    rib("PourRibA", 0), rib("PourRibB", 1), roof_beam(), roof("PourRoofA", 0), roof("PourRoofB", 1), round_hole(), neck()
    banks(), ahead(), floor(), pit(), pipes(), rail(), lamp(), odds(), leads(), winch(), skimmer(), basket(), bars("PourBarsA", 0), bars("PourBarsB", 1)
    pot(), arch(), jaw(), hook(), door(), wagon(), sight(), stand(), lever(), bent(), stub()
    places = stands()
    # A piece that stands in many places is marked at the first of them. What only stands by it there must not leave its print on all of them: so the
    # ribs are marked without the walls too, for the plates on the side of a rib go with the kind of wall next to it.
    ones = ["PourOdds", "PourPipes", "PourRail", "PourLeads", "PourWinch", "PourSkimmer", "PourBars"]
    bpy.context.scene["passing"] = json.dumps({"walls": ones, "over": [*ones, "PourWall", "PourLamp", "PourBanks", "PourBasket"], "banks": ["PourRail", "PourPipes"]})
    finish(out, places, (), PAGES, [], {}, eyes_of, ("shadow",))
    into = Path(__file__).resolve().parents[2] / "assets/models/melt"
    into.mkdir(parents=True, exist_ok=True)
    (into / "stands.json").write_text(json.dumps({n: q for n, q in places.items() if n not in GOES}))
    print("wrote", into / "stands.json", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
