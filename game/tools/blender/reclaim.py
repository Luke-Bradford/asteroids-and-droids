"""The reclaim bay: a fixed plant that eats the ship's rubbish. Belt, shredder, four silos, printer.

blender --background --factory-startup --python tools/blender/reclaim.py -- <out.glb> [--prove]
Everything stands on y = 0 and things travel toward +z. The aisle, where people stand, is at +x
and the wall at -x; the printer alone faces +z, as it did before. --prove also turns both rotors
through a full circle inside the shredder and prints the smallest gap.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import shapes  # noqa: E402
from parts import FACE, anchor, bumper, coupling, flanged, gauge, girder, grab, hatch, hazard, hose, lifting_eye, louvres, pierced, round_off, rounded, screws, shell, shift, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

ROTOR_Y, ROTOR_Z, ROTOR_R, ROTOR_X = 1.05, (0.05, 1.0), 0.44, 1.40  # where the game hangs them, and the room they may fill
MOUTH, HIGH = 1.475, 2.475  # half width and top of the chamber's walls, a little outside the clear opening
PIPE = 0.14  # every feed pipe in the bay
WALL = -5.4  # the face of the hall wall, seen from the shredder
SILOS = ((-1.65, "silo_blue"), (-0.55, "accent"), (0.55, "motor"), (1.65, "ceramic"))  # metal, copper, chips, resin


def aisle(x, y, z):
    """A place on a face that looks at the aisle: +z of it points along +x, its x runs to -z."""
    return at(x, y, z, 90)


def side(points):
    """A side view drawn as (z, y), for a slab laid with aisle()."""
    return [(-q[0], *q[1:]) for q in points]


def patch(p, mat, where, size, corner=0.05, soft=0.006):
    """A flat plate with rounded corners, kept cheap: there are dozens."""
    p.slab(mat, where, rounded(size[0], size[1], corner, 3), size[2], soft)


def nuts(p, where, places, r=0.022):
    """Domed nuts on washers over a face looking along +z of `where`."""
    for x, y in places:
        p.lathe("steel", where @ at(x, y, 0, 0, FACE), [(r * 1.6, -0.002), (r * 1.6, r * 0.2), (r, r * 0.3), (r * 0.92, r * 0.85), (0, r * 1.25)], 8)


# --- shredder --------------------------------------------------------------------------------

def arch(p, mat, z0, z1, foot, wall_foot):
    """One pressed hoop of the shell: up the aisle side, over the roof, down the wall side."""
    out = [(2.05, foot, 0.01), (2.05, 2.70, 0.20), (1.50, 3.25, 0.20), (-1.40, 3.25, 0.20), (-1.92, 2.73, 0.20), (-1.92, wall_foot, 0.01)]
    back = [(-1.85, wall_foot, 0.01), (-1.85, 2.70, 0.16), (-1.37, 3.18, 0.16), (1.47, 3.18, 0.16), (1.98, 2.67, 0.16), (1.98, foot, 0.01)]
    p.slab(mat, at(0, 0, (z0 + z1) / 2), round_off(out + back), z1 - z0, 0.045)


def swan(a, up, b, along, n=14):
    """A smooth duct from a, setting off along `up`, to arrive at b along `along`."""
    a, b = Vector(a), Vector(b)
    q = [a, a + Vector(up), b - Vector(along), b]
    return [q[0] * (1 - t) ** 3 + q[1] * 3 * t * (1 - t) ** 2 + q[2] * 3 * t * t * (1 - t) + q[3] * t ** 3 for t in [k / n for k in range(n + 1)]]


def big_motor(p, y, z):
    """A finned motor and its gearbox lying along x, driving a chain at the wall side."""
    w, r = at(0, y, z, 0, 0, -90), 0.29
    p.lathe("frame", w, [(0, -1.88), (0.33, -1.88), (0.36, -1.84), (0.36, -1.50), (0.33, -1.45), (0.25, -1.42), (0.25, -1.30), (0, -1.30)], 28, 0.012)
    p.lathe("motor", w, [(0, -1.32), (0.32, -1.32), (0.32, -1.24), (r - 0.03, -1.21), (r - 0.03, 0.06), (0.31, 0.09), (0.31, 0.13), (0.325, 0.15), (0.325, 0.36), (0.29, 0.41), (0.23, 0.41), (0.22, 0.37), (0, 0.37)], 28, 0.010)
    for k in range(14):
        a = 360 / 14 * (k + 0.5)
        if abs(a - 180) > 20 and abs((a + 180) % 360 - 180) > 25:  # clear of the box on top and the feet below
            p.box("motor", w @ at(0, 0, 0, a) @ at(r - 0.005, -0.58, 0), (0.064, 1.16, 0.034), 0.003)
    for t in range(6):
        p.box("shadow", w @ at(0, 0, 0, t * 60) @ at(0.12, 0.372, 0), (0.13, 0.006, 0.055), 0.002)
    for x in (-1.0, -0.15):
        p.box("frame", at(x, y - 0.32, z), (0.16, 0.20, 0.56), 0.03)
        nuts(p, at(x, 3.25, z, 0, -90), [(0, s * 0.32) for s in (-1, 1)], 0.02)
        p.box("steel", at(x, 3.262, z), (0.20, 0.024, 0.74), 0.008)
    p.box("motor", at(-0.62, y + 0.34, z), (0.44, 0.16, 0.30), 0.04)
    p.box("steel", at(-0.62, y + 0.425, z), (0.40, 0.018, 0.26), 0.006)


def shredder():
    """A closed housing taller than two people. Three pale hoops over a dark core; orange only where something turns behind it."""
    p = Piece("Shredder")
    p.box("plinth", at(0, 0.08, 0), (4.2, 0.16, 4.5), 0.035)
    p.box("steel", at(2.075, 0.135, 0), (0.07, 0.07, 4.42), 0.014)
    # The core: two thick walls, a roof and a back round an open chamber.
    for s, x in ((1, 1.66), (-1, -1.66)):
        p.box("shadow", at(x, 0.32, 0), (0.37, 0.32, 4.3), 0.02)
    mid, wide = 1.41, (-0.95, 0.65)
    hole = [(wide[0], 0.90), (wide[1], 0.90), (wide[1], 1.92), (wide[0], 1.92)]
    pierced(p, "shadow", aisle(1.7225, 0, 0), side([(-2.2, 0.40), (2.2, 0.40), (2.2, 2.60), (-2.2, 2.60)]), [round_off(side(hole), 0.09)], 0.495, 0.02)
    p.box("shadow", at(-1.6625, 1.50, 0), (0.375, 2.2, 4.4), 0.02)
    p.slab("shadow", at(), [(1.97, HIGH), (1.97, 2.66), (1.46, 3.17), (-1.36, 3.17), (-1.84, 2.69), (-1.84, HIGH)], 4.4, 0.02)
    p.box("shadow", at(0, 1.40, 1.89), (2.96, 2.24, 0.63), 0.01)
    p.box("shadow", at(0, 0.245, 0.035), (2.96, 0.19, 3.07), 0.01)
    p.box("shadow", at(0, 0.20, -1.85), (2.96, 0.08, 0.70), 0.01)
    p.box("steel", at(0, 0.361, -1.665), (2.90, 0.016, 0.35), 0.005)  # the comb the plates run in under
    # Wear plates, seen past the rotors through the window and up the mouth.
    for z in (-1.62, -0.68, 0.26, 1.10):
        for y, h in ((0.84, 0.90), (1.86, 1.06)):
            patch(p, "steel", aisle(-1.469, y, z), (0.88 if z < 1 else 0.72, h, 0.012), 0.05, 0.004)
    for x in (-1.09, -0.36, 0.36, 1.09):
        for y, h in ((0.84, 0.90), (1.86, 1.06)):
            patch(p, "steel", at(x, y, 1.569, 180), (0.70, h, 0.012), 0.05, 0.004)
    for z in (-1.62, 1.18):
        patch(p, "steel", at(1.469, 1.40, z, -90), (0.80 if z < 0 else 0.62, 1.9, 0.012), 0.05, 0.004)
    for z in ROTOR_Z:  # the bearings each rotor runs in, a hand's breadth clear of its shaft end
        for s in (-1, 1):
            p.lathe("frame", at(s * 1.452, ROTOR_Y, z, 0, 0, -90 * s), [(0.165, 0.10), (0.165, 0.004), (0.172, 0), (0.262, 0), (0.270, 0.006), (0.270, 0.10)], 28)
            p.lathe("shell_dark", at(s * 1.470, ROTOR_Y, z, 0, 0, -90 * s), [(0.166, 0), (0, 0)], 28)
    # The near one stands on the window's own sill: a block of its own, with a bolted cap.
    z = ROTOR_Z[0]
    p.slab("motor", aisle(1.545, 0, 0), side([(z - 0.27, 0.88), (z + 0.27, 0.88)] + [(z + 0.24 * math.cos(a), ROTOR_Y + 0.24 * math.sin(a)) for a in [k * math.pi / 14 for k in range(15)]]), 0.17, 0.02)
    p.lathe("frame", aisle(1.628, ROTOR_Y, z) @ at(0, 0, 0, 0, FACE), [(0, 0), (0.170, 0), (0.170, 0.020), (0.150, 0.030), (0.085, 0.034), (0.075, 0.055), (0, 0.058)], 28, 0.004)
    nuts(p, aisle(1.650, ROTOR_Y, 0), [(-z + 0.128 * math.cos(k * math.tau / 6), 0.128 * math.sin(k * math.tau / 6)) for k in range(6)], 0.014)
    for x in (-0.85, 0.95):  # work light let into the roof
        p.box("window", at(x, 2.470, -0.15), (0.10, 0.012, 1.35), 0)

    # The shell.
    arch(p, "liner", -2.20, -1.14, 0.42, 0.42)
    arch(p, "liner", -1.06, 0.78, 2.15, 0.42)
    arch(p, "liner", 0.86, 2.20, 0.42, 0.42)
    face = [(2.02, 0.2, 0.02), (2.02, 2.69, 0.20), (1.49, 3.22, 0.20), (-1.39, 3.22, 0.20), (-1.89, 2.72, 0.20), (-1.89, 0.2, 0.02)]
    p.slab("frame", at(0, 0, -2.24), round_off(face + [(-MOUTH, 0.2, 0.01), (-MOUTH, HIGH, 0.05), (MOUTH, HIGH, 0.05), (MOUTH, 0.2, 0.01)]), 0.10, 0.04)
    p.slab("frame", at(0, 0, 2.24), round_off(face), 0.10, 0.04)

    # The mouth: a thick steel collar, and a warning on the beam overhead.
    for s in (-1, 1):
        p.box("steel", at(s * 1.575, 1.34, -2.265), (0.19, 2.30, 0.10), 0.028)
        nuts(p, at(s * 1.575, 0, -2.315, 180), [(0, y) for y in (0.50, 1.06, 1.62, 2.18)], 0.024)
    p.box("steel", at(0, 2.635, -2.265), (3.42, 0.30, 0.12), 0.035)
    hazard(p, at(0, 2.635, -2.325, 180), 3.22, 0.18, 0.26)
    shell(p, "shell_dark", at(0.03, 2.99, -2.30, 180), (1.70, 0.27, 0.03), 0.10, 0.012)  # a clear plate for the bay's name
    screws(p, at(0.03, 2.99, -2.315, 180), [(s * 0.76, 0) for s in (-1, 1)], 0.014)

    # The window on the aisle side.
    c = sum(wide) / 2
    shell(p, "frame", aisle(2.005, 0.62, -0.14), (1.84, 0.40, 0.09), 0.07, 0.032)
    pierced(p, "frame", aisle(2.005, 0, 0), round_off(side([(-1.06, 0.86), (0.78, 0.86), (0.78, 2.09), (-1.06, 2.09)]), 0.07), [round_off(side(hole), 0.09)], 0.09, 0.032)
    pierced(p, "accent", aisle(2.075, mid, c), rounded(1.80, 1.20, 0.15), [rounded(1.56, 0.98, 0.09)], 0.11, 0.045)
    nuts(p, aisle(2.130, mid, c), [(a, b) for a in (-0.84, -0.28, 0.28, 0.84) for b in (-0.545, 0.545)] + [(a, 0) for a in (-0.84, 0.84)], 0.019)
    for k in range(6):
        p.tube("steel", (1.93, 0.88, c + (k - 2.5) * 0.262), (1.93, 1.94, c + (k - 2.5) * 0.262), 0.025, 14)
    p.box("glass", aisle(1.78, mid, c), (1.60, 1.02, 0.02), 0)
    for x in (-0.42, 0.42):  # what feeds the bearings behind the lower plate
        grab(p, aisle(2.05, 0.66, -0.14 + x), 0.24, 0.05, 0.013)
    screws(p, aisle(2.05, 0.62, -0.14), [(a * 0.85, b * 0.13) for a in (-1, 1) for b in (-1, 1)], 0.014)

    # The mouth end: a tall service door with a vent in it.
    hatch(p, "liner", aisle(2.05, 1.66, -1.67), 0.76, 1.44, 0.10, 0.014, 0.026)
    louvres(p, aisle(2.077, 1.30, -1.67), 0.50, 0.40, 6)
    grab(p, aisle(2.076, 1.92, -1.67), 0.30, 0.06, 0.015)
    for y in (1.18, 2.14):
        p.cyl("steel", at(2.085, y, -1.25), 0.024, 0.16, 16, 0.006)
    for z, w in ((-1.67, 0.92), (1.53, 1.20)):
        bumper(p, aisle(2.065, 0.52, z), w, 0.05)
        nuts(p, aisle(2.113, 0.52, z), [(s * (w / 2 - 0.12), 0) for s in (-1, 1)], 0.014)

    # Fixings down the edges of the hoops, and the pressed field of the hood over the window.
    for z in (-2.09, -1.25, 0.96, 2.10):
        nuts(p, aisle(2.05, 0, z), [(0, y) for y in ((0.74, 1.28, 1.82, 2.36) if z < 0 else (0.72, 2.20))], 0.017)
        nuts(p, at(1.775, 2.975, z, 90, -45), [(0, 0)], 0.017)
    shell(p, "liner", aisle(2.052, 2.42, -0.14), (1.56, 0.34, 0.028), 0.09, 0.012)
    for k in range(5):
        p.box("shell_dark", aisle(2.0665, 2.42, -0.14 + (k - 2) * 0.09) @ at(0, 0, 0, 0, 0, 0), (0.040, 0.20, 0.004), 0.001)
    # The control station.
    con = 1.45
    shell(p, "frame", aisle(2.085, 1.27, con), (0.98, 1.30, 0.07), 0.11, 0.030)
    pierced(p, "shell_dark", aisle(2.137, 1.55, con), rounded(0.62, 0.44, 0.06), [rounded(0.50, 0.32, 0.03)], 0.046, 0.018)
    p.box("screen", aisle(2.119, 1.55, con), (0.54, 0.36, 0.004), 0)
    p.lathe("ceramic", aisle(2.12, 1.19, con) @ at(0, 0, 0, 0, FACE), [(0, 0), (0.125, 0), (0.125, 0.004), (0.118, 0.008), (0, 0.008)], 28)
    p.lathe("steel", aisle(2.128, 1.19, con) @ at(0, 0, 0, 0, FACE), [(0, 0), (0.095, 0), (0.095, 0.014), (0.085, 0.022), (0.052, 0.022), (0.052, 0.030), (0, 0.030)], 32, 0.003)
    p.lathe("red", aisle(2.158, 1.19, con) @ at(0, 0, 0, 0, FACE), [(0, 0), (0.040, 0), (0.040, 0.016), (0.076, 0.022), (0.084, 0.034), (0.080, 0.050), (0.058, 0.062), (0.030, 0.067), (0, 0.068)], 32)
    gauge(p, aisle(2.12, 1.19, con + 0.31) @ at(0, 0, 0, 0, FACE), 0.066)
    p.lathe("steel", aisle(2.12, 1.19, con - 0.31) @ at(0, 0, 0, 0, FACE), [(0, 0), (0.052, 0), (0.052, 0.008), (0.044, 0.014), (0.034, 0.014), (0.034, 0.034), (0, 0.036)], 24, 0.002)
    p.box("shell_dark", aisle(2.162, 1.19, con - 0.31) @ at(0, 0, 0, 0, 0, 35), (0.018, 0.062, 0.022), 0.006)
    for z in (1.25, 1.65):  # flat seats; the game draws what goes on them
        w = aisle(2.12, 0.85, z) @ at(0, 0, 0, 0, FACE)
        p.lathe("shadow", w, [(0.122, 0.0004), (0.112, 0.0004)], 28)
        p.lathe("liner_dark", w, [(0.112, 0.0008), (0, 0.0008)], 28)
    screws(p, aisle(2.12, 1.27, con), [(a * 0.44, b * 0.60) for a in (-1, 1) for b in (-1, 1)], 0.012)
    for z in (1.60, 1.70):  # its leads, up over the shoulder to the cabinet on the roof
        p.pipe("cable", [(2.10, 1.86, z), (2.10, 2.735, z), (1.56, 3.285, z), (1.10, 3.29, z)], 0.032, 0.16, 14)
    p.box("steel", at(2.095, 1.915, 1.65), (0.105, 0.09, 0.26), 0.026)
    for y in (2.20, 2.56):
        p.box("steel", at(2.10, y, 1.65), (0.095, 0.06, 0.26), 0.014)

    # The roof: motors, pump tank, switch cabinet, dust pipe, eyes to lift it all by.
    for z in ROTOR_Z:
        big_motor(p, 3.74, z)
        turn = [(z + 0.42 * math.cos(a), 1.05 + 0.42 * math.sin(a)) for a in [-math.pi + k * math.pi / 12 for k in range(13)]]
        turn += [(z + 0.42 * math.cos(a), 3.74 + 0.42 * math.sin(a)) for a in [k * math.pi / 12 for k in range(13)]]
        p.slab("accent", aisle(-1.985, 0, 0), side(turn), 0.22, 0.05)
        inner = [(z + 0.32 * math.cos(a), (1.05 if a < 0 else 3.74) + 0.32 * math.sin(a)) for a in [-math.pi + k * math.pi / 9 for k in range(10)] + [k * math.pi / 9 + 1e-6 for k in range(10)]]
        p.slab("accent", aisle(-2.095, 0, 0), side(inner), 0.026, 0.010)
        nuts(p, at(-2.095, 0, 0, -90), [(z + s * 0.365, y) for s in (-1, 1) for y in (1.30, 2.10, 2.85, 3.60)], 0.015)
        for y in (1.05, 3.74):
            p.lathe("steel", at(-2.105, y, z, 0, 0, 90), [(0, 0), (0.13, 0), (0.12, 0.012), (0, 0.012)], 24, 0.003)
    shell(p, "liner_dark", aisle(1.02, 3.57, 1.56), (1.0, 0.62, 0.62), 0.13, 0.06)
    p.box("steel", at(1.02, 3.26, 1.56), (0.70, 0.04, 1.08), 0.012)
    hatch(p, "liner", aisle(1.33, 3.58, 1.56), 0.74, 0.38, 0.08, 0.010, 0.018, "bar")
    p.lathe("motor", at(1.02, 3.60, -1.42, 0, FACE), [(0, -0.62), (0.12, -0.61), (0.22, -0.56), (0.27, -0.46), (0.27, 0.46), (0.22, 0.56), (0.12, 0.61), (0, 0.62)], 28, 0.01)
    for z in (-1.76, -1.08):
        p.lathe("steel", at(1.02, 3.60, z, 0, FACE), [(0.270, -0.035), (0.282, -0.035), (0.282, 0.035), (0.270, 0.035)], 28, 0.004)
        p.box("frame", at(1.02, 3.34, z), (0.44, 0.20, 0.12), 0.03)
    p.lathe("steel", at(1.02, 3.86, -1.42), [(0, 0), (0.07, 0), (0.07, 0.03), (0.05, 0.05), (0.05, 0.08), (0, 0.085)], 20, 0.004)
    hose(p, [(1.02, 3.60, -0.80), (1.02, 3.60, -0.62), (1.02, 3.26, -0.62)], 0.034)
    hose(p, [(0.80, 3.52, -1.42), (0.45, 3.52, -1.42), (0.45, 3.26, -1.42)], 0.034)
    duct = swan((-0.98, 3.20, 1.62), (0, 1.25, -0.05), (-1.60, 3.50, 2.60), (0, 0, 1.15))
    for a, b in zip(duct, duct[1:]):
        p.lathe("pipe", shapes.aim(a, b), [(PIPE, -(b - a).length * 0.52), (PIPE, (b - a).length * 0.52)], 20)
    for k in (4, 9):
        p.lathe("steel", shapes.aim(duct[k - 1], duct[k + 1]), [(PIPE - 0.004, -0.03), (PIPE + 0.014, -0.03), (PIPE + 0.014, 0.03), (PIPE - 0.004, 0.03)], 28, 0.005)
    p.lathe("frame", at(-0.98, 3.245, 1.62), [(0, 0), (0.24, 0), (0.24, 0.03), (0.17, 0.07), (PIPE, 0.09)], 28, 0.006)
    flanged(p, duct[-1], duct[-2], PIPE)
    p.box("frame", at(-1.60, 3.26, 2.15), (0.26, 0.20, 0.12), 0.03)
    for x, z in ((1.30, -2.02), (-1.20, -2.02), (0.40, 2.04), (-1.15, 1.96)):
        lifting_eye(p, at(x, 3.25, z), 0.085, 0.024)

    hatch(p, "liner", at(-1.92, 1.60, -1.67, -90), 0.76, 1.44, 0.10, 0.014, 0.026)
    grab(p, at(-1.946, 1.90, -1.67, -90), 0.30, 0.06, 0.015)
    # The far end: a door, a vent, and the lead in from the wall.
    w = at(0.55, 1.45, 2.29)
    hatch(p, "liner", w, 1.70, 1.90, 0.12, 0.014, 0.026)
    louvres(p, w @ at(0, 0.45, 0.026), 1.10, 0.55, 7)
    for s in (-1, 1):
        grab(p, w @ at(s * 0.45, -0.25, 0.026), 0.30, 0.06, 0.015)
    louvres(p, at(-1.10, 0.80, 2.29), 0.60, 0.50, 6)
    for z in (-1.95, -1.17, -0.14, 0.84, 1.98):
        anchor(p, aisle(1.845, 0.16, z), 0.22, 0.19, 0.22)
    wear_rims(p, least=0.012)
    return p.done()


def rotor():
    """Fourteen hooked discs on a shaft, each turned on from the last so the bite runs along it.
    It cuts when turned the positive way about x. Turn the second one half round about y, and it cuts back toward the first."""
    p = Piece("Rotor")
    w = at(0, 0, 0, 0, 0, -90)
    p.lathe("steel", w, [(0, -1.35), (0.20, -1.35), (0.20, 1.35), (0, 1.35)], 32)
    n, pitch = 14, 0.190
    for s in (-1, 1):  # what clamps the discs on
        p.lathe("shell_dark", w, [(0, s * 1.29), (0.215, s * 1.29), (0.215, s * 1.345), (0.15, s * 1.350), (0.15, s * 1.398), (0, s * 1.398)], 28, 0.006)
        for k in range(8):
            p.lathe("steel", w @ at(0, 0, 0, k * 45) @ at(0.183, 0, 0), [(0, s * 1.34), (0.017, s * 1.34), (0.017, s * 1.364), (0, s * 1.368)], 6)
    for k in range(n):
        x, turn = (k - (n - 1) / 2) * pitch, k * 27.7
        out = []
        for t in range(4):
            for a, r in ((0, 0.285), (12, 0.292), (28, 0.318), (44, 0.350), (60, 0.382), (72, 0.400), (81, 0.404), (85, 0.340)):
                a = math.radians(t * 90 + a)
                out.append((r * math.cos(a), r * math.sin(a)))
        f = aisle(x, 0, 0) @ at(0, 0, 0, 0, 0, turn)
        p.slab("steel", f, out, 0.105, 0.012)
        for t in range(4):  # a hard tip let into each hook
            p.box("edge", f @ at(0, 0, 0, 0, 0, t * 90 + 80) @ at(0.372, 0.0, 0), (0.105, 0.060, 0.125), 0.012)
        if k < n - 1:
            p.lathe("shell_dark", w @ at(0, x + pitch / 2, 0), [(0.245, -0.035), (0.245, 0.035)], 28)
    far = max(math.hypot(v.co.y, v.co.z) for v in p.bm.verts)
    wide = max(abs(v.co.x) for v in p.bm.verts)
    assert far <= ROTOR_R and wide <= ROTOR_X, f"the rotor is too big: {far:.3f} from its axis, {wide:.3f} along it"
    wear_rims(p, 0.008)
    return p.done()


# --- belt ------------------------------------------------------------------------------------

def reclaim_belt():
    """The bed the plates run in: a lip to drag things up, a tall skirt at the wall, a low one toward the aisle."""
    p = Piece("ReclaimBelt")
    p.box("shadow", at(0, 0.145, -4.80), (2.56, 0.25, 5.1), 0)
    # The lip: three thick plates, their fixings sunk so that nothing catches.
    fall = math.degrees(math.atan2(0.352, 1.02))
    for k in range(3):
        x = (k - 1) * 0.868
        p.slab("steel", aisle(x, 0, 0), side([(-8.42, 0.0), (-7.40, 0.352), (-7.40, 0.02), (-8.30, 0.0)]), 0.860, 0.007)
        top = at(x, 0.176, -7.91) @ at(0, 0, 0, 180, fall - 90)
        screws(p, top, [(a, b) for a in (-0.35, 0.35) for b in (-0.22, 0.44)], 0.017)
        hazard(p, top @ at(0, -0.430, 0.000), 0.84, 0.15, 0.24)
    p.slab("steel", aisle(0, 0, 0), side([(-7.44, 0.340), (-7.38, 0.364), (-7.20, 0.362), (-7.17, 0.354), (-7.38, 0.352)]), 2.60, 0.003)
    for s in (-1, 1):
        p.slab("frame", aisle(s * 1.36, 0, 0), round_off(side([(-8.36, 0.0, 0.01), (-7.30, 0.372, 0.06), (-7.26, 0.372, 0.01), (-7.26, 0.0, 0.01)])), 0.115, 0.022)

    ends = (-7.24, -2.30)
    long, mid = ends[1] - ends[0], sum(ends) / 2
    for s in (-1, 1):
        p.box("frame", at(s * 1.36, 0.205, mid), (0.12, 0.27, long), 0.035)
    # Toward the aisle: low, and rounded over so that a thing can be shoved across it.
    p.box("motor", at(1.365, 0.39, mid + 0.12), (0.085, 0.11, long - 0.26), 0.02)
    p.tube("steel", (1.365, 0.442, ends[0] + 0.24), (1.365, 0.442, ends[1]), 0.040, 16)
    # At the wall: pressed panels between posts, a round rail along the top.
    n = 4
    for k in range(n):
        z = ends[0] + 0.24 + (k + 0.5) * (long - 0.24) / n
        w = (long - 0.24) / n - 0.05
        shell(p, "motor", aisle(-1.345, 0.585, z), (w, 0.44, 0.045), 0.05, 0.018)
        shell(p, "motor", aisle(-1.325, 0.585, z), (w - 0.16, 0.28, 0.03), 0.05, 0.012)
        nuts(p, aisle(-1.3225, 0.585, z), [(a * (w / 2 - 0.045), b * 0.175) for a in (-1, 1) for b in (-1, 1)], 0.011)
    for k in range(n + 1):
        z = ends[0] + 0.24 + k * (long - 0.24) / n
        girder(p, "frame", (-1.42, 0.14, min(z, ends[1] - 0.05)), (-1.42, 0.84, min(z, ends[1] - 0.05)), 0.10, 0.13, 0.035)
    p.tube("steel", (-1.375, 0.825, ends[0] + 0.02), (-1.375, 0.825, ends[1]), 0.044, 18)
    # The ends of both skirts, where a hand or a foot would catch.
    for x, y, h in ((1.365, 0.405, 0.15), (-1.375, 0.60, 0.50)):
        p.box("line", at(x, y, ends[0] + 0.115), (0.105, h, 0.23), 0.03)
        for face, d in ((90, 0.0528), (-90, 0.0528)):
            w = at(x, y, ends[0] + 0.115) @ at(0, 0, 0, face) @ at(0, 0, d)
            hazard(p, w, 0.17, h - 0.06, 0.11, 0.001)

    # Along the aisle side: feet, joint covers, and a red bar at knee height that stops it all.
    stations = [ends[0] + 0.45 + k * (long - 0.9) / 4 for k in range(5)]
    for z in stations:
        anchor(p, aisle(1.415, 0.0, z), 0.20, 0.16, 0.20)
        anchor(p, at(-1.415, 0.0, z, -90), 0.20, 0.16, 0.20)
    for z0, z1 in zip(stations, stations[1:]):
        shell(p, "liner_dark", aisle(1.425, 0.19, (z0 + z1) / 2), (z1 - z0 - 0.34, 0.15, 0.024), 0.045, 0.010)
        screws(p, aisle(1.437, 0.19, (z0 + z1) / 2), [(s * ((z1 - z0) / 2 - 0.22), 0) for s in (-1, 1)], 0.011)
    bar = 1.500
    p.tube("red", (bar, 0.335, stations[0] - 0.10), (bar, 0.335, stations[-1] + 0.02), 0.024, 16)
    for z in [(a + b) / 2 for a, b in zip(stations, stations[1:])] + [stations[0] - 0.08]:
        p.box("steel", at(1.455, 0.325, z), (0.10, 0.045, 0.05), 0.012)
        p.lathe("steel", at(bar, 0.335, z, 0, FACE), [(0.024, -0.03), (0.036, -0.03), (0.036, 0.03), (0.024, 0.03)], 18, 0.004)
    p.box("liner_dark", at(1.500, 0.325, stations[-1] + 0.12), (0.13, 0.17, 0.22), 0.030)
    p.lathe("steel", at(bar, 0.335, stations[-1] + 0.01, 0, FACE), [(0.03, 0), (0.045, 0), (0.045, 0.03), (0.03, 0.03)], 18, 0.003)
    # The end drum's bearings and take-up screws; the gear at the driven end, against the wall.
    for s in (-1, 1):
        w = at(s * 1.42, 0.20, -7.02, s * 90)
        shell(p, "steel", w @ at(0, 0, 0.010), (0.24, 0.20, 0.022), 0.05, 0.008)
        p.lathe("motor", w @ at(0, 0, 0.02, 0, FACE), [(0, 0), (0.078, 0), (0.078, 0.022), (0.060, 0.034), (0.046, 0.034), (0.046, 0.048), (0.020, 0.052), (0.020, 0.044), (0, 0.044)], 24, 0.004)
        nuts(p, w @ at(0, 0, 0.021), [(a * 0.095, b * 0.072) for a in (-1, 1) for b in (-1, 1)], 0.011)
    p.lathe("motor", at(-1.42, 0.235, -2.66, 0, 0, 90), [(0, 0), (0.16, 0), (0.17, 0.02), (0.17, 0.16), (0.13, 0.20), (0.13, 0.46), (0.11, 0.50), (0, 0.50)], 32, 0.008)
    p.box("frame", at(-1.66, 0.05, -2.66), (0.46, 0.10, 0.34), 0.02)
    wear_rims(p)
    return p.done()


def belt_top():
    """The plates alone, one every 0.2 m. The game slides them on by one plate and starts again, so all are the same."""
    p = Piece("BeltTop")
    for k in range(28):
        z = -7.4 + (k + 0.5) * 0.2
        p.box("slat", at(0, 0.324, z), (2.56, 0.032, 0.192), 0.007)
        p.box("slat", at(0, 0.341, z - 0.060), (2.50, 0.018, 0.034), 0.008)
        p.box("slat", at(0, 0.341, z + 0.040), (2.50, 0.018, 0.034), 0.008)
    ob = p.done()
    for q in ob.data.color_attributes["Color"].data:
        q.color = (max(0.75, q.color[0]), q.color[1], 0.5, 1.0)
    return ob


def flap():
    """One strip of the curtain: rubber as thick as a finger, bowed and torn a little at the foot, clamped along the top."""
    p = Piece("Flap")
    r = random.Random(4)
    foot = [(-0.235 + 0.47 * k / 14, -2.05 + 0.028 * r.random() + (0.018 if k in (9, 10) else 0)) for k in range(1, 14)]
    p.slab("curtain", at(), [(-0.235, 0), (-0.235, -2.03)] + foot + [(0.235, -2.04), (0.235, 0)], 0.022, 0.006)
    for x in (-0.15, 0.0, 0.15):  # ribs moulded in to keep it hanging flat
        p.box("curtain", at(x, -1.08, 0), (0.034, 1.86, 0.034), 0.010)
    shapes.GRID = 0.06
    p._cut_fine()
    for v in p.bm.verts:  # it has hung here a hundred years
        x, y = v.co.x, -v.co.y
        v.co.z += 0.016 * (x / 0.235) ** 2 * min(1, y) + 0.010 * math.sin(y * 2.6 + x * 3.0) * min(1, y) - 0.003 * y * y
    shapes.GRID = 9.0
    for s in (-1, 1):
        shell(p, "steel", at(0, -0.055, s * 0.017), (0.46, 0.085, 0.016), 0.02, 0.005)
        nuts(p, at(0, -0.055, s * 0.025, 0 if s > 0 else 180), [(x, 0) for x in (-0.16, 0, 0.16)], 0.013)
    return p.done()


# --- silos -----------------------------------------------------------------------------------

def badge(p, w, kind):
    """What a silo holds, told by shape as well as colour. Drawn 0.2 m wide, facing +z."""
    p.lathe("shell_dark", w @ at(0, 0, 0, 0, FACE), [(0, 0), (0.115, 0), (0.115, 0.010), (0.106, 0.016), (0, 0.016)], 28)
    f = w @ at(0, 0, 0.018)
    if kind == 0:  # metal: a bar of it
        p.slab("ceramic", f, [(-0.075, -0.035), (0.075, -0.035), (0.050, 0.035), (-0.050, 0.035)], 0.012, 0.004)
    elif kind == 1:  # copper: a coil
        for r in (0.030, 0.062):
            p.lathe("ceramic", f @ at(0, 0, 0, 0, FACE), [(r, -0.006), (r + 0.015, -0.006), (r + 0.015, 0.006), (r, 0.006)], 28, 0.002)
    elif kind == 2:  # chips: a square with legs
        p.box("ceramic", f, (0.080, 0.080, 0.012), 0.004)
        for k in (-1, 0, 1):
            p.box("ceramic", f @ at(k * 0.027, 0, -0.002), (0.011, 0.128, 0.008), 0.002)
            p.box("ceramic", f @ at(0, k * 0.027, -0.002), (0.128, 0.011, 0.008), 0.002)
    else:  # resin: a drop
        drop = [(0.048 * math.cos(a), -0.018 + 0.048 * math.sin(a)) for a in [math.radians(-215 + k * 250 / 18) for k in range(19)]]
        p.slab("ceramic", f, drop + [(0.0, 0.078)], 0.012, 0.004)


def silos():
    """Four silos in a braced frame, each with its own collar and a tall glass to show how full it is."""
    p = Piece("Silos")
    p.box("plinth", at(0, 0.06, 0), (1.44, 0.12, 4.60), 0.035)
    for kind, (z, col) in enumerate(SILOS):
        w = at(0, 0, z)
        p.lathe("liner_dark", w, [(0, 0.50), (0.12, 0.50), (0.14, 0.56), (0.46, 0.96), (0.495, 1.04), (0.50, 1.10), (0.50, 1.30), (0.50, 1.90), (0.50, 2.28), (0.50, 2.66), (0.49, 2.76), (0.44, 2.86), (0.34, 2.94), (0.18, 2.99), (0, 3.0)], 28)
        p.lathe("steel", w, [(0.49, 1.03), (0.525, 1.03), (0.530, 1.05), (0.530, 1.11), (0.525, 1.13), (0.49, 1.13)], 28, 0.006)
        for y in (1.66, 2.10):
            p.lathe("liner_dark", w, [(0.498, y - 0.035), (0.514, y - 0.018), (0.514, y + 0.018), (0.498, y + 0.035)], 28)
        p.lathe(col, w, [(0.49, 2.37), (0.520, 2.375), (0.530, 2.39), (0.530, 2.42), (0.530, 2.53), (0.530, 2.64), (0.530, 2.67), (0.520, 2.685), (0.49, 2.70)], 28, 0.006)
        badge(p, aisle(0.527, 2.53, z), kind)
        # The glass: a dark slot in a thick frame, with marks to read it by.
        pierced(p, "shell_dark", aisle(0.525, 1.60, z), rounded(0.27, 1.56, 0.06), [rounded(0.14, 1.40, 0.03)], 0.090, 0.022)
        p.box("cable", aisle(0.509, 1.60, z), (0.17, 1.43, 0.014), 0)
        p.box("glass", aisle(0.558, 1.60, z), (0.15, 1.41, 0.006), 0)
        for k in range(8):
            p.box("ceramic", aisle(0.5705, 1.0 + k * 0.18, z) @ at(0.100 if k % 2 else 0.094, 0, 0), (0.022 if k % 2 else 0.036, 0.012, 0.004), 0.001)
        for a in (-1, 1):  # lugs that carry it on the frame
            for b in (-1, 1):
                p.slab("frame", at(a * 0.40, 0.80, z + b * 0.29, 0 if a > 0 else 180), round_off([(-0.06, 0), (0.25, 0, 0.02), (0.25, 0.05, 0.03), (0.10, 0.30, 0.04), (-0.06, 0.30)], 0.01), 0.075, 0.02)
        # The slide valve under the cone, and a tray for what it drops.
        p.box("steel", at(0, 0.475, z), (0.36, 0.030, 0.36), 0.008)
        p.box(col, at(0.02, 0.425, z), (0.52, 0.075, 0.32), 0.025)
        p.box("steel", at(0, 0.375, z), (0.36, 0.030, 0.36), 0.008)
        p.lathe("steel", at(0.27, 0.425, z, 0, 0, -90), [(0, 0), (0.06, 0), (0.06, 0.03), (0.045, 0.05), (0.045, 0.22), (0.055, 0.23), (0.055, 0.27), (0, 0.27)], 24, 0.005)
        p.lathe("shell_dark", w, [(0.085, 0.36), (0.085, 0.27), (0.095, 0.25), (0.075, 0.25)], 24)
        p.slab("steel", at(0, 0.150, z, 0, -90), rounded(1.02, 0.86, 0.10), 0.05, 0.016)
        p.slab("shadow", at(0, 0.177, z, 0, -90), rounded(0.90, 0.74, 0.07), 0.004, 0)
        # A lid to look in by, and the drop from the line above.
        p.lathe("steel", at(0.20, 2.95, z), [(0, 0), (0.15, -0.02), (0.15, 0.035), (0.14, 0.045), (0, 0.05)], 28, 0.004)
        grab(p, at(0.20, 2.998, z, 0, -90), 0.14, 0.05, 0.010)
        p.tube("pipe", (-0.30, 2.88, z), (-0.30, 3.44, z), 0.095, 20)
        flanged(p, (-0.30, 3.12, z), (-0.30, 4, z), 0.095, n=6)
        p.lathe(col, at(-0.30, 3.50, z, 0, FACE), [(PIPE, -0.15), (PIPE + 0.024, -0.14), (PIPE + 0.032, -0.12), (PIPE + 0.032, 0.12), (PIPE + 0.024, 0.14), (PIPE, 0.15)], 28, 0.004)
    # The frame.
    posts = (-2.20, -1.10, 0.0, 1.10, 2.20)
    for z in posts:
        for x in (-0.60, 0.60):
            girder(p, "frame", (x, 0.12, z), (x, 2.99, z), 0.155, 0.155, 0.048)
            patch(p, "steel", at(x, 0.136, z, 0, -90), (0.25, 0.25, 0.032), 0.05, 0.010)
            nuts(p, at(x, 0.152, z, 0, -90), [(a * 0.098, b * 0.098) for a in (-1, 1) for b in (-1, 1)], 0.010)
        for y in (0.755, 2.90):
            girder(p, "frame", (-0.60, y, z), (0.60, y, z), 0.10, 0.11, 0.035)
    for x in (-0.60, 0.60):
        for y in (0.745, 2.90):
            girder(p, "frame", (x, y, -2.24), (x, y, 2.24), 0.125, 0.135, 0.042)
            for z in posts:
                patch(p, "frame", aisle(x + math.copysign(0.072, x), y, z), (0.30, 0.20, 0.026), 0.055, 0.010)
                nuts(p, at(x + math.copysign(0.085, x), y, z, math.copysign(90, x)), [(a * 0.105, 0) for a in (-1, 1)], 0.015)
    for a, b in ((-2.2, -1.1), (1.1, 2.2)):  # braces, at the wall
        girder(p, "frame", (-0.60, 0.85, a), (-0.60, 2.80, b), 0.07, 0.09, 0.03)
    # The line in from the shredder, on to the printer, and through the wall to the other bay.
    marks = sorted({-2.40, 2.50, *(z + k for z, _ in SILOS for k in (-0.24, -0.16, 0.16, 0.24)), -0.28, -0.21, 0.21, 0.28})
    p.lathe("pipe", at(-0.30, 3.50, 0, 0, FACE), [(PIPE, z) for z in marks], 18)
    for e in (-2.40, 2.50):
        flanged(p, (-0.30, 3.50, e), (-0.30, 3.50, 0), PIPE)
    for z in (-1.10, 1.10):
        girder(p, "frame", (-0.30, 2.92, z), (-0.30, 3.40, z), 0.14, 0.10, 0.035)
        p.lathe("steel", at(-0.30, 3.50, z, 0, FACE), [(PIPE, -0.035), (PIPE + 0.012, -0.035), (PIPE + 0.012, 0.035), (PIPE, 0.035)], 28, 0.004)
    p.pipe("pipe", [(-0.30, 3.50, 0.0), (-0.62, 3.50, 0.0)], PIPE - 0.02, 0, 20)
    p.lathe("frame", at(-0.30, 3.50, 0.0, 0, FACE), [(PIPE, -0.20), (PIPE + 0.025, -0.18), (PIPE + 0.025, 0.18), (PIPE, 0.20)], 28, 0.004)
    flanged(p, (-0.62, 3.50, 0), (0, 3.50, 0), PIPE - 0.02)
    wear_rims(p, least=0.010)
    return p.done()


def silo_fill():
    """What shows in the glass: packed grains, 0.10 wide and 1.0 tall, facing +z, with its foot at the origin."""
    p = Piece("SiloFill")
    r = random.Random(9)
    nx, ny, slot = 6, 44, p._slot("silo_fill")
    rows = [[p.bm.verts.new((-0.05 + 0.10 * i / nx, k / ny if k in (0, ny) else (k + r.uniform(-0.3, 0.3)) / ny,
                             0.015 - r.uniform(0, 0.006))) for i in range(nx + 1)] for k in range(ny + 1)]
    for v in rows[-1]:
        v.co.y -= r.uniform(0, 0.008)
    back = [p.bm.verts.new(q) for q in ((-0.05, 0, -0.015), (0.05, 0, -0.015), (0.05, 1, -0.015), (-0.05, 1, -0.015))]
    faces = [p.bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]]) for a, b in zip(rows, rows[1:]) for i in range(nx)]
    faces += [p.bm.faces.new(rows[0][::-1] + [back[0], back[1]]), p.bm.faces.new(rows[-1] + [back[2], back[3]]),
              p.bm.faces.new([q[0] for q in rows] + [back[3], back[0]]), p.bm.faces.new([q[-1] for q in rows[::-1]] + [back[1], back[2]]),
              p.bm.faces.new(back[::-1])]
    for f in faces:
        f.material_index = slot
    return p.done()


# --- printer ---------------------------------------------------------------------------------

def printer():
    """The printer: a closed cabinet. A lit chamber behind thick glass, an open hatch at hand height, a desk let into its shoulder."""
    p = Piece("Printer")
    p.box("plinth", at(0, 0.06, 0), (2.40, 0.12, 1.38), 0.035)
    p.box("frame", at(0, 0.49, -0.03), (2.21, 0.76, 1.24), 0.05)  # its +x side is where the sockets sit: flat
    for x in (-0.53, 0.53):
        hatch(p, "motor", at(x, 0.49, 0.590), 0.96, 0.58, 0.07, 0.012, 0.030)
        grab(p, at(x, 0.66, 0.620), 0.26, 0.05, 0.013)
        louvres(p, at(x, 0.40, 0.621), 0.62, 0.22, 4)
    for x in (-1.0, 0.0, 1.0):
        anchor(p, at(x, 0.12, 0.585), 0.16, 0.10, 0.14)
    p.box("liner_dark", at(0, 0.870, 0), (2.40, 0.06, 1.40), 0.022)
    # The chamber: a bed, two rails, light from above.
    p.box("steel", at(-0.30, 0.895, 0.02), (1.24, 0.030, 1.10), 0.008)
    for k in range(9):
        p.box("shadow", at(-0.30 + (k - 4) * 0.14, 0.9105, 0.0), (0.008, 0.001, 0.92), 0)
    p.box("ceramic", at(-1.115, 1.50, -0.04), (0.17, 1.22, 1.24), 0.045)
    p.lathe("ceramic", at(-1.09, 0, 0.59), [(0, 0.90), (0.11, 0.90), (0.11, 2.10), (0, 2.10)], 32, 0.02)  # the corner, turned right over
    p.box("liner_dark", at(0.42, 1.50, -0.04), (0.10, 1.22, 1.20), 0.02)
    p.box("liner_dark", at(-0.35, 1.50, -0.60), (1.55, 1.22, 0.10), 0.01)
    p.box("liner", at(-0.35, 2.115, -0.02), (1.55, 0.05, 1.20), 0.01)
    for z in (-0.30, 0.30):
        p.box("beam", at(-0.32, 2.086, z), (1.20, 0.012, 0.05), 0)
    for z in (-0.40, 0.40):
        p.tube("steel", (-1.04, 1.84, z), (0.38, 1.84, z), 0.020, 14)
        for x in (-1.01, 0.35):
            p.box("shell_dark", at(x, 1.84, z), (0.07, 0.10, 0.10), 0.02)
    # Its front: glass above, the hatch below, the rolled shutter between them.
    hatch_hole, glass_hole = shift(rounded(0.98, 0.74, 0.08), -0.30 + 0.385, 1.290 - 1.50), shift(rounded(1.30, 0.30, 0.08), -0.33 + 0.385, 1.915 - 1.50)
    pierced(p, "ceramic", at(-0.385, 1.50, 0.63), round_off([(-0.710, -0.60, 0.02), (0.835, -0.60, 0.02), (0.835, 0.60, 0.02), (-0.710, 0.60, 0.02)]), [hatch_hole, glass_hole], 0.14, 0.040)
    pierced(p, "shell_dark", at(-0.33, 1.915, 0.685), rounded(1.40, 0.36, 0.10), [rounded(1.27, 0.24, 0.05)], 0.06, 0.022)
    p.box("glass", at(-0.33, 1.915, 0.665), (1.30, 0.28, 0.03), 0)
    nuts(p, at(-0.33, 1.915, 0.715), [(a * 0.668, b * 0.148) for a in (-1, 1) for b in (-1, 1)], 0.011)
    pierced(p, "accent", at(-0.30, 1.290, 0.700), rounded(1.12, 0.88, 0.14), [rounded(0.94, 0.71, 0.07)], 0.07, 0.030)
    p.lathe("liner_dark", at(-0.30, 1.690, 0.715, 0, 0, 90), [(0, -0.60), (0.050, -0.60), (0.058, -0.59), (0.058, 0.59), (0.050, 0.60), (0, 0.60)], 28, 0.004)
    p.box("shell_dark", at(-0.30, 1.632, 0.725), (0.96, 0.05, 0.024), 0.008)
    grab(p, at(-0.30, 1.632, 0.735), 0.30, 0.050, 0.013)
    for s in (-1, 1):
        p.box("frame", at(-0.30 + s * 0.60, 1.690, 0.710), (0.055, 0.15, 0.15), 0.024)
    p.slab("steel", at(-0.30, 0, 0, -90), round_off([(0.56, 0.896, 0.002), (0.56, 0.912, 0.002), (0.80, 0.912, 0.02), (0.835, 0.935, 0.02), (0.855, 0.925, 0.012), (0.82, 0.880, 0.03), (0.70, 0.880, 0.01)], 0.01), 0.94, 0.004)
    # The desk side: one form, cut back for a tilted screen under a brow.
    brow = [(0.70, 0.90, 0.01), (0.70, 0.985, 0.045), (0.530, 1.02, 0.05), (0.288, 1.655, 0.06), (0.46, 1.77, 0.05), (0.70, 1.80, 0.05), (0.70, 2.10, 0.01), (-0.66, 2.10, 0.01), (-0.66, 0.90, 0.01)]
    p.slab("ceramic", aisle(0.835, 0, 0), round_off(side(brow)), 0.73, 0.035)
    w = at(0.83, 1.32, 0.418, 0, -20.1)
    pierced(p, "shell_dark", w @ at(0, 0, 0.012), rounded(0.53, 0.51, 0.05), [rounded(0.41, 0.39, 0.02)], 0.046, 0.018)
    p.box("screen", w @ at(0, 0, 0.012), (0.44, 0.42, 0.003), 0)
    p.box("strip", at(0.835, 1.745, 0.50, 0, -20), (0.44, 0.012, 0.035), 0.003)
    desk = at(0.835, 1.003, 0.615, 0, -78)
    p.lathe("steel", desk @ at(-0.20, 0, 0, 0, FACE), [(0, 0), (0.056, 0), (0.056, 0.010), (0.048, 0.016), (0, 0.016)], 28, 0.002)
    p.lathe("red", desk @ at(-0.20, 0, 0.014, 0, FACE), [(0, 0), (0.030, 0), (0.030, 0.008), (0.042, 0.013), (0.045, 0.022), (0.036, 0.033), (0, 0.038)], 28)
    for k in range(3):
        p.box("shell_dark", desk @ at(0.00 + k * 0.095, 0, 0.006), (0.070, 0.070, 0.020), 0.008)
    # One long pressed roof over all of it.
    p.slab("ceramic", aisle(0, 0, 0), round_off(side([(0.71, 2.13, 0.01), (0.71, 2.55, 0.17), (-0.68, 2.55, 0.10), (-0.68, 2.13, 0.01)])), 2.42, 0.050)
    p.box("shadow", at(0, 2.115, -0.01), (2.34, 0.05, 1.32), 0)
    hatch(p, "ceramic", aisle(1.20, 1.60, -0.18), 0.76, 0.74, 0.08, 0.012, 0.018)
    louvres(p, aisle(1.219, 1.70, -0.18), 0.46, 0.28, 5)
    hatch(p, "ceramic", at(-1.20, 1.52, -0.02, -90), 0.90, 0.90, 0.10, 0.012, 0.018, "bar")
    for x in (-1.0, 1.0):
        lifting_eye(p, at(x, 2.55, -0.35), 0.070, 0.020)
    # What comes from the silos: into a drum that sorts it, then down through the roof.
    x, z = 0.50, 0.10
    p.lathe("motor", at(x, 2.54, z), [(0, 0), (0.30, 0), (0.30, 0.03), (0.25, 0.05), (0.25, 0.21), (0.22, 0.26), (0.15, 0.285), (0, 0.285)], 28, 0.010)
    for k, (_, col) in enumerate(SILOS):
        p.lathe(col if col != "motor" else "liner_dark", at(x, 2.615 + k * 0.040, z), [(0.248, -0.013), (0.262, -0.009), (0.262, 0.009), (0.248, 0.013)], 28)
    nuts(p, at(x, 2.57, z, 0, -90), [(0.275 * math.cos(k * math.tau / 8), 0.275 * math.sin(k * math.tau / 8)) for k in range(8)], 0.010)
    p.tube("pipe", (x, 2.80, z), (x, 2.87, z), PIPE, 24)
    flanged(p, (x, 2.87, z), (x, 2.0, z), PIPE)
    for k in (-1, 1):
        hose(p, [(x - 0.22, 2.67, z + k * 0.10), (x - 0.62, 2.67, z + k * 0.10), (x - 0.62, 2.55, z + k * 0.10)], 0.034, bend=0.10)
    shell(p, "liner_dark", at(-0.70, 2.60, -0.10), (0.56, 0.14, 0.60), 0.05, 0.03)
    # The back, which people walk past: a door and where its power comes in.
    hatch(p, "liner", at(-0.38, 1.50, -0.655, 180), 1.36, 1.00, 0.10, 0.012, 0.022)
    louvres(p, at(-0.38, 1.70, -0.677, 180), 0.90, 0.36, 5)
    for s in (-1, 1):
        grab(p, at(-0.38 + s * 0.40, 1.28, -0.677, 180), 0.24, 0.05, 0.013)
    wear_rims(p)
    return p.done()


# --- what joins them -------------------------------------------------------------------------

def to_wall(p, a, r):
    """A level pipe from a to the hall wall: a joint half way, a bracket under it, and a deep sleeve that swallows the wall's own panels."""
    a = Vector(a)
    end, mid = Vector((WALL + 0.36, a.y, a.z)), Vector(((a.x + WALL) / 2, a.y, a.z))
    p.pipe("pipe", [a, end], r, 0, 24)
    coupling(p, mid, end, r)
    w = at(WALL + 0.16, a.y, a.z, 90)
    shell(p, "frame", w, (0.62, 0.62, 0.44), 0.16, 0.05)
    p.lathe("steel", w @ at(0, 0, 0.21, 0, FACE), [(r * 0.98, 0), (r + 0.10, 0), (r + 0.10, 0.03), (r + 0.03, 0.045), (r * 0.98, 0.045)], 32, 0.006)
    nuts(p, w @ at(0, 0, 0.22), [(b * 0.23, c * 0.23) for b in (-1, 1) for c in (-1, 1)], 0.018)
    out = Vector((WALL + 1.0, a.y - r - 0.05, a.z))
    girder(p, "frame", (WALL - 0.02, a.y - 0.95, a.z), out + Vector((0.04, 0.02, 0)), 0.11, 0.11, 0.035)
    girder(p, "frame", (WALL + 0.10, out.y, a.z), out + Vector((0.12, 0, 0)), 0.11, 0.09, 0.035)
    shell(p, "steel", at(WALL + 0.05, a.y - 0.90, a.z, 90), (0.30, 0.36, 0.14), 0.06, 0.02)
    p.lathe("steel", at(out.x, a.y, a.z, 0, 0, 90), [(r, -0.04), (r + 0.014, -0.04), (r + 0.014, 0.04), (r, 0.04)], 28, 0.004)


def feed_pipe():
    """From the silos to the printer, and from the silos through the wall to the ship's other bays. Placed as the shredder is."""
    p = Piece("FeedPipe")
    a, b = Vector((-1.60, 3.50, 7.50)), Vector((-2.50, 2.87, 10.10))
    p.pipe("pipe", [a, (a.x, a.y, 8.15), (b.x, a.y, 9.15), (b.x, a.y, b.z), b], PIPE, 0.34, 24)
    flanged(p, a, a + Vector((0, 0, 1)), PIPE)
    flanged(p, b, b + Vector((0, 1, 0)), PIPE)
    # A stand on the printer's roof takes the weight at the bend.
    z = 9.56
    girder(p, "frame", (b.x, 2.54, z), (b.x, a.y - PIPE + 0.01, z), 0.13, 0.11, 0.04)
    shell(p, "steel", at(b.x, 2.562, z, 0, -90), (0.30, 0.24, 0.03), 0.05, 0.010)
    nuts(p, at(b.x, 2.577, z, 0, -90), [(s * 0.11, 0) for s in (-1, 1)], 0.013)
    p.lathe("steel", at(b.x, a.y, z, 0, FACE), [(PIPE, -0.045), (PIPE + 0.014, -0.045), (PIPE + 0.014, 0.045), (PIPE, 0.045)], 28, 0.004)
    # The ship's store: this line runs in the wall to wherever else rubbish is ground.
    c = Vector((-1.92, 3.50, 5.00))
    flanged(p, c, c - Vector((1, 0, 0)), PIPE - 0.02)
    to_wall(p, c, PIPE - 0.02)
    wear_rims(p)
    return p.done()


def wall_pipe():
    """For a bay with no silos: what it grinds goes from the shredder straight into the line in the wall. Placed as the shredder is."""
    p = Piece("WallPipe")
    a, z = Vector((-1.60, 3.50, 2.60)), 3.20
    p.pipe("pipe", [a, (a.x, a.y, z), (a.x - 0.70, a.y, z)], PIPE, 0.36, 24)
    flanged(p, a, a + Vector((0, 0, 1)), PIPE)
    to_wall(p, (a.x - 0.68, a.y, z), PIPE)
    wear_rims(p)
    return p.done()


# --- proof -----------------------------------------------------------------------------------

def prove(body, turning):
    """Turn both rotors through a full circle, a degree at a time, and print how close anything comes."""
    back = shapes.TO_BLENDER.inverted()

    def mesh(ob):
        me = ob.data
        me.calc_loop_triangles()
        return [back @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles]

    still, faces = mesh(body)
    shell_tree = BVHTree.FromPolygons(still, faces)
    own, own_faces = mesh(turning)
    own_tree = BVHTree.FromPolygons(own, own_faces)
    outer = [v for v in own if math.hypot(v.y, v.z) > 0.33 or abs(v.x) > 1.30]
    worst = (9.0, None)
    for z, yaw in zip(ROTOR_Z, (0, 180)):
        place = at(0, ROTOR_Y, z, yaw)
        near = [v for v in still if abs(v.x) < 1.7 and math.hypot(v.y - ROTOR_Y, v.z - z) < 0.75]
        for d in range(360):
            w = place @ Matrix.Rotation(math.radians(d), 4, "X")
            for v in outer:  # the rotor's points against the shell's faces
                q = w @ v
                hit = shell_tree.find_nearest(q, worst[0])
                if hit[0] is not None and hit[3] < worst[0]:
                    worst = (hit[3], (z, d, tuple(round(c, 3) for c in q)))
            back_again = w.inverted()
            for v in near:  # and the shell's points against the rotor's faces
                hit = own_tree.find_nearest(back_again @ v, worst[0])
                if hit[0] is not None and hit[3] < worst[0]:
                    worst = (hit[3], (z, d, tuple(round(c, 3) for c in v)))
    far = max(math.hypot(v.y, v.z) for v in own)
    print(f"wrote proof: smallest gap to the shell {worst[0] * 1000:.1f} mm at rotor z, degree, point {worst[1]}; "
          f"tips reach {far:.3f} m, so rotor to rotor never under {(ROTOR_Z[1] - ROTOR_Z[0] - 2 * far) * 1000:.1f} mm")
    assert worst[0] >= 0.05, "a rotor comes too close to the shell"


if __name__ == "__main__":
    start()
    # Big plain faces are cut this fine so that dirt has somewhere to change; the wear has rims of its own.
    made = {}
    for make, fine in ((shredder, 0.6), (rotor, 0.3), (reclaim_belt, 0.4), (belt_top, 0.9), (flap, 0.2), (silos, 0.7), (silo_fill, 0.2), (printer, 0.32), (feed_pipe, 0.6), (wall_pipe, 0.6)):
        shapes.GRID = fine
        made[make] = make()
    rest = sys.argv[sys.argv.index("--") + 1:]
    if "--prove" in rest:
        prove(made[shredder], made[rotor])
    export(rest[0])
