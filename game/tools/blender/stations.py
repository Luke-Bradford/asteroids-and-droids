"""Two places where the crew stood each shift: the cold windows in the foot of a drum, and the pilot, a pillar that wakes the hall.

blender --background --factory-startup --python tools/blender/stations.py -- <out.glb>
Both are parts of the ship, not things put down in it. Machines stand on y = 0 and face +z.

The cold windows: slush comes up inside the wall, and each line runs behind a strip of thick glass lit from its edges. The hall's damp
freezes on the glass as high as the line is cold. Grips slide in and out of the wall to share the cold out. The third line has split.
The pilot: two mouths a canister is pushed into, a slit where a stack of ceramic plates glows as gas and air meet across it, and a dish
for the water that makes. The warmth goes up the pillar. What is frozen, glows or is wet is drawn by the game.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

from maw import armour, push, socket_well  # noqa: E402
from parts import FACE, broken, loft, louvres, moved, squared, pierced, rounded, shell, soften, sunk, up, wear_rims  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

# --- the cold windows. mill/mill_windows.gd has the same numbers.
LEAN = 4.9
SLOPE = math.tan(math.radians(LEAN))
LINES = (-1.0, 0.0, 1.0)
GLASS_AT, GLASS = 1.90, (0.40, 1.30)
GRIP_AT = 0.95


def face(x, y, out=0.0):
    """A place on the front of the wall, which leans back."""
    return at(x, y, 0.02 - (y - 0.60) * SLOPE, 0, -LEAN) @ at(0, 0, out)


def gridded(p, z, step=0.11):
    """Cuts the flat front at z into small faces. Shade is kept at the corners of faces, and long ones smear it from hole to hole."""
    p.bm.normal_update()
    def front():
        return [f for f in p.bm.faces if f.normal.z > 0.999 and abs(f.calc_center_median().z - z) < 0.002]
    vs = {v for f in front() for v in f.verts}
    for k in (0, 1):
        lo, hi = min(v.co[k] for v in vs), max(v.co[k] for v in vs)
        many = round((hi - lo) / step)
        for n in range(1, many):
            fs = front()
            cut = Vector((0, 0, 0))
            cut[k] = lo + (hi - lo) * n / many
            no = Vector((1, 0, 0)) if k == 0 else Vector((0, 1, 0))
            bmesh.ops.bisect_plane(p.bm, geom=list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs, dist=0.0005, plane_co=cut, plane_no=no)


def cold_wall():
    p, r = Piece("ColdWall", {"hull": "coat_blue"}), random.Random(5)
    # The wall is the drum's own foot carried down to the deck: three bays between four ribs, each its own casting.
    for x in LINES:
        p.slab("hull", at(x, 0, 0, 90), soften([(-0.02, 0.0), (-0.02, 0.60), (0.16, 2.72), (0.47, 2.72), (0.47, 0.0)], 0.03), 0.86, 0.03)
    for x in (-1.5, -0.5, 0.5, 1.5):
        p.slab("hull", at(x, 0, 0, 90), soften([(-0.24, 0.0), (-0.24, 0.42), (-0.13, 0.62), (0.03, 2.62), (0.24, 2.98), (0.47, 2.98), (0.47, 0.0)], 0.05), 0.17, 0.03)
        for y in (0.95, 1.75, 2.45):
            sunk(p, face(x, y, 0.128), [(0, 0)], 0.022)
    p.slab("iron", at(0, 0, 0, 90), soften([(-0.17, 0.0), (-0.17, 0.16), (-0.06, 0.30), (0.40, 0.30), (0.40, 0.0)], 0.03), 3.10, 0.02)
    p.slab("iron", at(0, 0, 0, 90), soften([(0.13, 2.60), (0.13, 2.80), (0.26, 2.92), (0.478, 2.92), (0.478, 2.60)], 0.03), 3.10, 0.02)
    for x in LINES:
        # Where the glass sits: a thick iron surround, a dark well. Two threads of light run up its edges, and only frost shows them.
        whole = x < 0.5
        w = face(x, GLASS_AT)
        pierced(p, "iron", w @ at(0, 0, 0.035), squared(GLASS[0] + 0.28, GLASS[1] + 0.26, 0.11, 0.03), [squared(GLASS[0], GLASS[1], 0.06, 0.02)], 0.11, 0.022)
        sunk(p, w @ at(0, 0, 0.09), [(sx * (GLASS[0] / 2 + 0.07), y) for sx in (-1, 1) for y in (-0.52, 0.0, 0.52)], 0.015)
        if whole:
            p.box("shadow", w @ at(0, 0, 0.0035), (GLASS[0] + 0.02, GLASS[1] + 0.02, 0.006), 0)
            for s in (-1, 1):
                p.box("seam", w @ at(s * (GLASS[0] / 2 - 0.004), 0, 0.045), (0.006, GLASS[1] - 0.16, 0.010), 0)
            # Which end of the drum it is for: a small pale drum, one end of it filled in.
            q = face(x, 2.66, 0.004)
            shell(p, "ceramic", q @ at(0, 0, 0.004), (0.20, 0.062, 0.010), 0.02, 0.003)
            shell(p, "shadow", q @ at(0.045 if x < -0.5 else -0.045, 0, 0.010), (0.085, 0.040, 0.002), 0.012, 0)
        # Where the grip goes in: two holes in a worn plate.
        g = face(x, GRIP_AT)
        shell(p, "iron", g @ at(0, 0, 0.012), (0.48, 0.24, 0.05), 0.07, 0.016)
        for s in (-1, 1):
            p.lathe("steel", g @ at(s * 0.115, 0, 0.034, 0, FACE), [(0.0235, -0.02), (0.044, -0.01), (0.046, 0.006), (0.036, 0.016), (0.0235, 0.016)], 24)
            p.lathe("shadow", g @ at(s * 0.115, 0, 0.036, 0, FACE), [(0.024, 0), (0, 0)], 16)
            sunk(p, g @ at(0, 0, 0.037), [(s * 0.205, 0)], 0.012)
    # The third: its line burst, tore its cover open like a door and has been empty since.
    w = face(1.0, GLASS_AT)
    p.box("shadow", w @ at(0, 0, 0.002), (GLASS[0] + 0.02, GLASS[1] + 0.02, 0.004), 0)
    low, high = w @ Vector((0.02, -0.64, 0.055)), w @ Vector((-0.02, 0.64, 0.045))
    a, b = w @ Vector((0.02, -0.22, 0.055)), w @ Vector((-0.02, 0.16, 0.045))
    for foot, tip, seed, squash in ((low, a, 3, 0.25), (high, b, 8, 0.40)):
        near = foot + (tip - foot) * 0.55
        p.tube("bone", foot, near, 0.078, 26)
        broken(p, "bone", near, tip, 0.078, seed, squash, 0.012)
    p.slab("hull", w @ at(0.205, 0, 0.09, 104) @ at(-0.19, 0, 0), soften([(-0.19, -0.63), (0.19, -0.63), (0.19, 0.58), (0.10, 0.63), (-0.12, 0.56), (-0.19, 0.40)], 0.02), 0.024, 0.006)
    for y in (-0.40, 0.36):
        p.lathe("steel", w @ at(0.205, y, 0.09), [(0, -0.05), (0.018, -0.05), (0.018, 0.05), (0, 0.05)], 14)
    # The shoulder beside them, with the switch and the sockets.
    x0 = -2.17
    p.slab("hull", at(x0, 0, 0, 90), soften([(-0.09, 0.0), (-0.09, 1.02), (0.12, 1.30), (0.47, 1.30), (0.47, 0.0)], 0.04), 1.16, 0.035)
    p.slab("iron", at(x0 - 0.004, 0, 0, 90), soften([(-0.176, 0.0), (-0.176, 0.166), (-0.066, 0.306), (0.40, 0.306), (0.40, 0.0)], 0.03), 1.24, 0.02)
    socket_well(p, -2.35, 0.78, 0.095, 0.52)
    push(p, -1.86, 0.78, 0.095)
    louvres(p, at(-1.86, 0.48, 0.095), 0.30, 0.16, 3)
    # What has been written on it: a tally of shifts, five to a bundle, by several hands.
    for k in range(17):
        q = face(-0.36 + k * 0.022 + (k // 5) * 0.024, 0.70, 0.0015) @ at(0, r.uniform(-0.006, 0.006), 0, 0, 0, r.uniform(-7, 7) - (58 if k % 5 == 4 else 0)) @ at(-0.04 if k % 5 == 4 else 0, 0, 0)
        shell(p, "bone", q, (0.004, 0.075, 0.0015), 0.002, 0)
    wear_rims(p, 0.012, 0.03)
    p.done()


def grip():
    """What the cold is shared out with. Its middle is where it meets the wall, pushed home: two rods behind, and a padded bar."""
    p = Piece("Grip")
    for s in (-1, 1):
        p.tube("steel", (s * 0.115, 0, -0.34), (s * 0.115, 0, 0.115), 0.0195, 18)
        p.lathe("bronze", at(s * 0.115, 0, -0.34, 0, FACE), [(0, -0.008), (0.014, -0.008), (0.0205, 0.002), (0.0205, 0.022), (0.0195, 0.024)], 18)
        p.lathe("steel", at(0, 0, 0.115, 0, 0, 90), [(0.034, s * 0.115 - 0.026), (0.0395, s * 0.115 - 0.022), (0.0395, s * 0.115 + 0.022), (0.034, s * 0.115 + 0.026)], 26)
    line = [(0, -0.170), (0.024, -0.170), (0.033, -0.158), (0.036, -0.135), (0.0355, 0.0), (0.036, 0.135), (0.033, 0.158), (0.024, 0.170), (0, 0.170)]
    p.lathe("cloth", at(0, 0, 0.115, 0, 0, 90), line, 26)
    for h in (-0.075, -0.045, -0.015, 0.075):  # stitched pads, one gone through to the metal
        p.lathe("rubber", at(0, 0, 0.115, 0, 0, 90), [(0.0355, h - 0.012), (0.0405, h - 0.008), (0.0405, h + 0.008), (0.0355, h + 0.012)], 26)
    p.lathe("steel", at(0, 0, 0.115, 0, 0, 90), [(0.0362, 0.022), (0.0372, 0.028), (0.0372, 0.052), (0.0362, 0.058)], 26)
    p.done()


# --- the pilot. mill/mill_pilot.gd has the same numbers. The middle of the pillar is at PX, PZ, under the duct its warmth leaves by.
PX, PZ, FRONT = 0.70, -1.05, -0.45
MOUTHS, MOUTH_AT, MOUTH = (0.36, 1.04), 0.76, 0.37
SLIT = (0.70, 2.16, 0.20, 1.62)
DISH = (0.27, 0.215, -0.40)


def pilot():
    p, r = Piece("Pilot", {"hull": "coat_olive"}), random.Random(9)
    # The front, half a metre thick, cut through for the mouths, the slit and the place the dish stands in.
    line = soften([(-0.78, 0.0), (0.78, 0.0), (0.78, 2.94), (0.46, 3.30), (-0.46, 3.30), (-0.78, 2.94)], 0.025)
    holes = [moved(rounded(MOUTH, MOUTH, 0.12), x - PX, MOUTH_AT) for x in MOUTHS]
    holes += [moved(squared(SLIT[2] + 0.06, SLIT[3] + 0.06, 0.05, 0.02), 0.0, SLIT[1]), moved(rounded(0.52, 0.33, 0.07), DISH[0] - PX, 0.325)]
    pierced(p, "hull", at(PX, 0, FRONT - 0.25), line, holes, 0.50, 0.035)
    # Behind it, and up: the pillar itself, eight-sided, drawing in above a man's reach and going on to the roof.
    u = up(PX, 0, PZ)
    loft(p, "hull", u, [(1.56, 0.80, 0.03, 0.0, 0, 0.30), (1.56, 0.80, 0.03, 2.96, 0, 0.30), (0.90, 0.75, 0.05, 3.86, 0, 0.0), (0.86, 0.72, 0.05, 4.02, 0, 0.0), (0.86, 0.72, 0.05, 7.18, 0, 0.0), (0.66, 0.66, 0.20, 7.58, 0, 0.0)], n=3)
    p.slab("hull", at(PX, 0, 0, 90), soften([(0.47, 3.0), (0.47, 3.28), (0.74, 3.84), (1.2, 3.84), (1.2, 3.0)], 0.03), 0.90, 0.03)
    for y, w, d in ((3.90, 1.04, 0.90), (5.60, 0.98, 0.84), (7.20, 0.98, 0.84)):
        for t in (-1, 1):  # two lengths of duct, flange to flange, and the bolts through both
            loft(p, "iron", up(PX, y, PZ), [(w, d, 0.02, t * 0.002), (w, d, 0.02, t * 0.014)][::t], n=2)
        for k in range(6):
            for t in (-1, 1):
                for u, v in ((t * (w / 2 - 0.035), (k / 5 - 0.5) * (d - 0.08)), ((k / 5 - 0.5) * (w - 0.08), t * (d / 2 - 0.035))):
                    p.lathe("steel", up(PX + u, y, PZ + v), [(0, -0.028), (0.014, -0.028), (0.014, 0.028), (0, 0.028)], 6)
    for y in (4.75, 6.40):  # the warmth shows here: slots, scorched above
        louvres(p, at(PX, y, PZ + 0.362), 0.40, 1.05, 9)
    for s in (-1, 1):
        armour(p, "hull", at(PX + s * 0.78, 1.75, -1.02, s * 90), 0.92, 1.90, 0.05, 0.14)
    # The toe, and the mat they knelt on, worn through to the deck in two places by knees.
    p.slab("hull", at(PX, 0, 0, 90), soften([(0.36, -0.02), (0.36, 0.035), (0.46, 0.12), (1.78, 0.12), (1.78, -0.02)], 0.012), 1.68, 0.012)
    pierced(p, "rubber", at(PX, 0.007, FRONT + 0.50, 0, -90), rounded(1.30, 0.62, 0.10), [[(s * 0.17 + (0.075 + 0.012 * math.sin(3 * k)) * math.cos(k * math.tau / 24), -0.03 + (0.125 + 0.014 * math.sin(2.3 * k)) * math.sin(k * math.tau / 24)) for k in range(24)] for s in (-1, 1)], 0.018, 0.006)
    # The mouths: steel lips worn bright, and the four shoes inside that take hold and turn.
    for x in MOUTHS:
        w = at(x, MOUTH_AT, FRONT)
        pierced(p, "steel", w @ at(0, 0, 0.006), rounded(MOUTH + 0.10, MOUTH + 0.10, 0.15), [rounded(MOUTH - 0.012, MOUTH - 0.012, 0.115)], 0.05, 0.020)
        p.box("shadow", at(x, MOUTH_AT, FRONT - 0.497), (MOUTH + 0.03, MOUTH + 0.03, 0.01), 0)
        for k in range(4):
            q = at(x, MOUTH_AT, FRONT - 0.16, 0, 0, k * 90) @ at(0, MOUTH / 2 - 0.008, 0)
            p.box("bone", q, (0.12, 0.022, 0.16), 0.006)
        # Which way it goes: a canister's outline, and the quarter turn.
        q = at(x, MOUTH_AT + 0.265, FRONT + 0.002)
        arc = [(0.052 * math.cos(a), 0.052 * math.sin(a)) for a in [math.radians(20 + 14 * k) for k in range(11)]]
        for m, n in zip(arc, arc[1:]):
            p.tube("ceramic", q @ Vector((m[0], m[1] - 0.02, 0)), q @ Vector((n[0], n[1] - 0.02, 0)), 0.004, 6)
        p.slab("ceramic", q @ at(arc[0][0], arc[0][1] - 0.022, 0, 0, 0, 20), [(-0.014, 0.004), (0.014, 0.004), (0, -0.022)], 0.006, 0)
    # The slit: a thick iron surround; the sooty glass and the plates behind it are the game's.
    pierced(p, "iron", at(SLIT[0], SLIT[1], FRONT + 0.008), squared(SLIT[2] + 0.20, SLIT[3] + 0.20, 0.09, 0.03), [squared(SLIT[2], SLIT[3], 0.04, 0.015)], 0.06, 0.018)
    sunk(p, at(SLIT[0], SLIT[1], FRONT + 0.038), [(sx * 0.150, y) for sx in (-1, 1) for y in (-0.72, -0.24, 0.24, 0.72)], 0.012)
    p.box("shadow", at(SLIT[0], SLIT[1], FRONT - 0.24), (0.30, 1.72, 0.02), 0)
    # Where the dish stands, and the lip the water comes off. Brown rings, one for each time it dried: the water is clean, the pipe is not.
    x, y, z = DISH
    p.box("shadow", at(x, 0.325, FRONT - 0.44), (0.56, 0.36, 0.02), 0)
    p.lathe("steel", at(x, y, z), [(0, -0.030), (0.085, -0.030), (0.090, -0.012), (0.165, 0.006), (0.200, 0.032), (0.208, 0.052), (0.202, 0.060), (0.192, 0.052), (0.184, 0.034), (0.150, 0.014), (0.080, 0.004), (0, 0.002)], 44)
    for k, q in enumerate((0.093, 0.118, 0.137, 0.158, 0.172)):
        h = 0.0046 + max(0.0, (q - 0.080) / 0.070) * 0.0100 if q < 0.150 else 0.0146 + (q - 0.150) / 0.034 * 0.020
        p.lathe("soil", at(x, y, z), [(q - 0.0022, h - 0.001), (q, h + 0.0012), (q + 0.0022, h - 0.0005)], 40)
    p.slab("iron", at(x, 0.142, z), soften([(-0.13, -0.02), (0.13, -0.02), (0.10, 0.045), (-0.10, 0.045)], 0.012), 0.22, 0.01)
    p.pipe("bronze", [(x, 0.455, FRONT - 0.40), (x, 0.455, z - 0.03), (x, 0.405, z)], 0.013, 0.03, 14)
    p.lathe("bronze", aim((x, 0.405, z), (x, 0.455, z - 0.03)) @ at(0, -0.029, 0), [(0.0135, 0.014), (0.0165, 0.010), (0.0165, -0.002), (0.0105, -0.002), (0.0105, 0.008)], 14)
    # A tin cup on a hook, where whoever knelt there could reach it.
    c = at(0.05, 1.16, FRONT + 0.055)
    p.pipe("steel", [(0.05, 1.235, FRONT - 0.02), (0.05, 1.235, FRONT + 0.05), (0.05, 1.255, FRONT + 0.062)], 0.006, 0.012, 8)
    p.lathe("steel", at(0.05, 1.257, FRONT + 0.063), [(0, -0.009), (0.007, -0.006), (0.0095, 0), (0.007, 0.006), (0, 0.009)], 8)
    p.lathe("steel", c @ at(0, -0.03, 0, 0, 0, 9), [(0, -0.045), (0.036, -0.045), (0.040, -0.040), (0.043, 0.042), (0.046, 0.045), (0.041, 0.046), (0.038, -0.036), (0, -0.038)], 28)
    p.pipe("steel", [(0.05, 1.10, FRONT + 0.095), (0.05, 1.10, FRONT + 0.125), (0.05, 1.155, FRONT + 0.125), (0.05, 1.160, FRONT + 0.098)], 0.005, 0.014, 8)
    # Read and thrown on the right; sockets low down, clear of the knees.
    q = at(1.18, 1.52, FRONT)
    pierced(p, "iron", q @ at(0, 0, 0.004), rounded(0.40, 0.29, 0.05), [rounded(0.27, 0.165, 0.025)], 0.05, 0.016)
    p.box("screen", q @ at(0, 0, 0.004), (0.286, 0.181, 0.004), 0)
    push(p, 1.18, 1.20, FRONT)
    socket_well(p, 1.06, 0.30, FRONT + 0.005, 0.68)
    # Scratched by the slit: how high it stood on good days.
    for k in range(9):
        q = at(0.475 + r.uniform(-0.01, 0.01), 2.30 + r.uniform(-0.30, 0.42), FRONT + 0.0015, 0, 0, 90 + r.uniform(-6, 6))
        shell(p, "bone", q, (0.004, r.uniform(0.04, 0.09), 0.0015), 0.002, 0)
    wear_rims(p, 0.012, 0.03)
    gridded(p, FRONT)
    p.done()


if __name__ == "__main__":
    start(soft=0.02)
    cold_wall(), grip(), pilot()
    export(sys.argv[sys.argv.index("--") + 1])
