"""How the ship feeds itself, outside: the hull round the way in, the lance over it that cuts the asteroid, and the sight
the lance is laid with. What is inside is in throat.py.

blender --background --factory-startup --python tools/blender/intake.py -- <out.glb>
HullOutMouth is a
bay of the ship's skin as in rock_side.py. LanceFork and Lance turn about the same point, the lance looking along -z.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import (FACE, bezel, bolt_head, curve, flex, girder, limb, loft, squared, pierced, pod,  # noqa: E402
                   shell, soften, wear_rims)
from rock_side import duct, hull_out, lump, marker, moulded, over, spine, tie  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

KEEP |= {"HullOutMouth": 0.85, "Lance": 0.6, "LanceFork": 0.7, "Sight": 0.6}
SEAT = (0.0, 10.4, 3.2)  # what the lance turns about, on the hull piece
AXIS, BORE = 4.5, 3.1  # the middle of the way in, and how wide: as in throat.py


def gape(grow=0.0):
    """The outline of the way in, or of something round it."""
    r = BORE + grow
    return [(r * math.cos(k * math.tau / 60), AXIS + r * math.sin(k * math.tau / 60)) for k in range(60)]


def round_gape(n, grow):
    """n places spaced evenly round the way in, each with the way that points out from it, degrees."""
    r = BORE + grow
    return [(r * math.cos(math.tau * (k + 0.5) / n), AXIS + r * math.sin(math.tau * (k + 0.5) / n), 360 * (k + 0.5) / n) for k in range(n)]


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
    """The lance: an open cradle of heavy rings round an empty middle, kin to the throat below it. The light is gathered in the dish at the
    back and drawn thin through the rings; nothing touches it. What the rock throws back has scoured the faces that look at the rock."""
    p, w = Piece("Lance"), at(0, 0, 0, 0, -FACE)  # y of this runs forward
    # The dish it is gathered in, thick as a boiler end, and the hot eye in the bottom of it.
    p.lathe("iron", w, [(0, -0.98), (0.44, -0.98), (0.66, -0.84), (0.80, -0.52), (0.84, 0.06), (0.80, 0.20), (0.70, 0.26), (0.58, 0.14), (0.40, -0.10), (0.20, -0.20), (0, -0.22)], 48)
    p.lathe("ember", w, [(0.17, -0.205), (0.09, -0.19), (0, -0.185)], 28)
    p.lathe("steel", w, [(0.80, 0.18), (0.82, 0.215), (0.70, 0.285), (0.685, 0.255)], 48)
    for k in range(3):  # armour in thirds round the back of it, unevenly kept
        q = at(0, 0, 0, 0, 0, k * 120 + 90)
        limb(p, ("oxide", "hull", "hull")[k], q @ at(0, 0.62, 0.42), [(-0.30, 1.02, 0.40, 4), (0, 1.12, 0.46, 4), (0.30, 1.10, 0.44, 4)], 0.03, 26, 2)
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.86), (0.26, -0.86), (0.26, -0.70), (0, -0.70)], 28)
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, 0.70), (0.26, 0.70), (0.26, 0.86), (0, 0.86)], 28)
    # Three rails carry the rings, one under and two at the sides, so that the eye on top sees between them.
    for t in (-90, 32, 148):
        a = math.radians(t)
        x, y = math.cos(a), math.sin(a)
        girder(p, "frame", (x * 0.86, y * 0.86, 0.35), (x * 0.70, y * 0.70, -3.42), 0.15, 0.20, 0.03, 0.012)
        for h in (0.75, 1.72, 2.62, 3.32):
            bolt_head(p, at(x * (0.95 - h * 0.042), y * (0.95 - h * 0.042), -h, 0, 0, t - 90), 0.045, "steel", 8)
    # The rings, tighter towards the front: an iron core, pale blocks let into it and copper wound between them.
    for h, r, thick, n in ((0.92, 0.70, 0.17, 10), (2.02, 0.62, 0.15, 10), (3.10, 0.54, 0.17, 8)):
        p.lathe("iron", w, [(r - 0.06, h - thick), (r + 0.10, h - thick), (r + 0.15, h - thick + 0.05), (r + 0.15, h + thick - 0.05), (r + 0.10, h + thick), (r - 0.06, h + thick), (r - 0.06, h - thick)], 44)
        p.lathe("steel", w, [(r - 0.03, h + thick - 0.004), (r + 0.09, h + thick + 0.012), (r + 0.12, h + thick - 0.012)], 44)  # scoured
        for k in range(n):
            q = at(0, 0, -h, 0, 0, k * 360 / n)
            p.slab("bone", q @ at(r - 0.075, 0, 0, 0, 0, 90), squared(0.21, 0.11, 0.03, 0.01), thick * 2 + 0.05, 0.02)
            if not (h > 3 and k == 5):  # one is gone
                p.box("seam", q @ at(r - 0.134, 0, 0), (0.006, 0.012, thick * 1.1), 0)
            c = q @ at(0, 0, 0, 0, 0, 180 / n)
            for j in range(4):
                p.box("copper", c @ at(r - 0.055, 0, (j - 1.5) * thick * 0.44), (0.055, 0.19, thick * 0.34), 0.012)
    # What feeds it: two ribbed hoses to the dish, and a thin line along a rail to each ring.
    for s in (-1, 1):
        flex(p, [(s * 0.22, 0.10, 0.92), (s * 0.30, 0.04, 1.30), (s * 0.56, -0.40, 1.45), (s * 0.62, -1.0, 1.20), (s * 0.45, -1.35, 0.95)], 0.085, "rubber", True, "steel", 14)
        x, y = s * 0.86 * math.cos(math.radians(32)), 0.86 * math.sin(math.radians(32))
        p.pipe("rubber", curve([(x * 1.02, y * 0.72, 0.30), (x * 0.98, y * 0.66, -0.70), (x * 0.93, y * 0.60, -1.90), (x * 0.86, y * 0.56, -3.0), (x * 0.76, y * 0.62, -3.08)], 0.12), 0.024, 0.05, 10)
    pod(p, "liner_dark", at(0, 0.88, 0.12, 0, -90), (0.36, 0.72, 0.16), 0.07, 0.04, 0.0, 4, 4)  # its own eye rides on top
    p.lathe("frame", w @ at(0, 0.10, -1.04), [(0, -0.42), (0.10, -0.42), (0.13, -0.36), (0.13, 0.24), (0.15, 0.28), (0.15, 0.40), (0.11, 0.42), (0.10, 0.36)], 24)
    p.lathe("lens", w @ at(0, 0.10, -1.04), [(0.10, 0.36), (0.06, 0.39), (0, 0.40)], 20)
    wear_rims(p, 0.014, 0.04)
    return lean(p)


def hull_mouth():
    """The ship's side round the mouth: a collar, the bracket the lance stands on, and the spout the waste goes out by."""
    H, F, O, L = "hull", "frame", "oxide", "liner_dark"

    def fit(p, r):
        pierced(p, "iron", at(0, 0, 0.22), gape(0.46), [gape(0.04)], 0.44, 0.06)
        for x, y, a in round_gape(16, 0.30):
            moulded(p, "hull" if r.random() < 0.8 else "oxide", at(x, y, 0.50, 0, 0, a), squared(0.50, 1.16, 0.10, 0.03), 0.20, (), 0.05)
            for t in (-1, 1):
                bolt_head(p, at(x, y, 0.60, 0, 0, a) @ at(0, t * 0.34, 0, 0, FACE), 0.05, "steel", 8)
        pierced(p, "seam", at(0, 0, 0.30), gape(0.10), [gape(0.045)], 0.05, 0)
        # The lance's bracket: two deep webs out from a foot, a ring at the end of them.
        x, y, z = SEAT
        p.slab("iron", at(0, y - 1.3, 0.24), squared(3.0, 3.0, 0.5, 0.1), 0.44, 0.08)
        for sx in (-1, 1):
            for sy in (-1, 0, 1):
                bolt_head(p, at(sx * 1.18, y - 1.3 + sy * 1.0, 0.46, 0, FACE), 0.08, "steel", 9)
            web = soften([(-0.3, y - 0.65), (-0.3, y - 2.75), (-0.8, y - 2.75), (-z - 0.9, y - 1.98), (-z - 0.9, y - 1.62), (-1.0, y - 1.62)], 0.12, 3)
            p.slab(F, at(sx * 0.62, 0, 0, 90), web, 0.24, 0.05)
        p.slab(F, at(0, y - 1.80, 0, 0, 90), squared(1.4, 1.2, 0.1, 0.03), 0.20, 0.04)
        p.lathe("iron", at(0, y - 1.78, z), [(0, -0.22), (1.06, -0.22), (1.18, -0.12), (1.18, 0.10), (1.08, 0.18), (0, 0.18)], 44)
        flex(p, [(1.35, y + 0.3, 0.3), (1.40, y + 0.15, 1.0), (1.2, y - 0.9, 1.6), (1.05, y - 1.5, 2.2), (0.95, y - 1.75, 2.5)], 0.10, "rubber", True, "steel", 12)
        for s in (-1, 1):
            marker(p, at(s * 3.2, 7.35, 0.36))
        tie(p, at(3.35, 0.4, 0.40), 0.24)
        tie(p, at(-2.7, 14.4, 0.40), 0.24)
        spine(p, 2.75, 9.2, 15.4, 0.62, 0.62, F, (0.42,))
        duct(p, -2.0, 9.6, 13.0, 0.18, "pipe", 0.44, (0.5,))
        over(p, 0.2, -4.0, 3.2, 2.7, 0.42, H, 9)
    hull_out("HullOutMouth", 31, [(-4, -1.6, -6.0, -2.2, H, "plain", 0.24), (-1.6, 1.4, -6.0, -3.8, H, "patch", 0.24), (-1.6, 1.4, -3.8, -2.2, H, "ribs", 0.18), (1.4, 4, -6.0, -2.2, H, "step", 0.24),
                                  (-4, 0.3, -1.3, 0.75, H, "plain", 0.20), (0.3, 4, -1.3, 0.75, H, "step", 0.22), (-4, -2.5, 7.3, 8.0, H, "plain", 0.20), (2.5, 4, 7.3, 8.0, H, "plain", 0.24),
                                  (3.6, 4, 0.8, 3.6, H, "plain", 0.16), (3.6, 4, 3.6, 7.2, O, "plain", 0.18), (-4, -3.6, 0.8, 2.6, H, "plain", 0.16), (-4, -3.6, 4.6, 7.2, H, "plain", 0.18),
                                  (-4, -1.55, 9.1, 12.4, H, "plain", 0.16), (-4, -1.55, 12.4, 15.5, H, "vent", 0.22), (-1.55, 2.2, 12.4, 15.5, H, "step", 0.22), (3.3, 4, 9.1, 15.5, L, "plain", 0.20),
                                  (-4, -1.8, 16.3, 20.0, H, "plain", 0.24), (-1.8, 1.2, 16.3, 20.0, H, "step", 0.20), (1.2, 4, 16.3, 20.0, H, "plain", 0.22)],
             fit, [gape(0.10)], ((-1.9, 0.9), (-2.4, 1.0), (-0.4, 2.2)))


# --- the sight -------------------------------------------------------------------------------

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
        p.lathe("steel", aim(h @ Vector((s * 0.40, -0.22, 0.17)), h @ Vector((s * 0.36, -0.22, 0.17))), [(0.024, -0.03), (0.026, 0.0), (0.018, 0.012), (0, 0.016)], 14)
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


def check():
    for ob in bpy.data.objects:  # one bad face can fling a point a mile off, and the game sorts and lights by the box
        far = max(abs(c) for v in ob.data.vertices for c in v.co)
        print(f"{ob.name:14s} reaches {far:.2f}, {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles")
        assert far < 20.3, ob.name


if __name__ == "__main__":
    start(soft=0.03, grid=1.3, near=0.8)
    hull_mouth()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.025, 0.6, 0.45
    fork(), lance()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.014, 0.3, 0.14
    sight()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.012, 0.4, 0.08
    for k in range(3):
        lump("Rubble%d" % k if k else "Rubble", 21 + k * 4, "rubble", "ore", (0.05,), ((1.0, 0.72, 0.84), (0.8, 0.9, 1.05), (1.1, 0.6, 0.8))[k], 0.34)
    check()
    export(sys.argv[sys.argv.index("--") + 1])
