"""Everything in the mill hall that can be used, carried, cut up or ground down.

blender --background --python tools/blender/mill_props.py -- <out.glb>
Machines stand on y = 0 and face +z. Things that are carried are centred on their weight.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mathutils import Vector  # noqa: E402

from mill_hall import flange, gauge, plate  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

FACE = 90  # pitch that turns a lathe's y to face +z


def ring(p, mat, where, r, thick, n=28, sides=8, whole=True):
    """A hoop lying in x and z round `where`."""
    pts = [where @ Vector((r * math.cos(k * math.tau / n), 0, r * math.sin(k * math.tau / n))) for k in range(n + 1)]
    p.pipe(mat, pts, thick, 0.0, sides)


def feet(p, xs, zs, w=0.16):
    for x in xs:
        for z in zs:
            p.lathe("steel", at(x, 0, z), [(0, 0), (w / 2, 0), (w / 2, 0.02), (0.022, 0.035), (0.022, 0.12), (0, 0.12)], 16)


# --- power -----------------------------------------------------------------------------------

def socket():
    """A port for a cable: a steel collar, a dark throat, three pins. Its lit ring is a piece of its own."""
    p = Piece("Socket")
    w = at(0, 0, 0, 0, FACE)
    p.lathe("steel", w, [(0, 0), (0.085, 0), (0.085, 0.018), (0.074, 0.03), (0.050, 0.03), (0.044, 0.012), (0, 0.012)], 32, 0.003)
    p.lathe("shadow", w, [(0.043, 0.0135), (0, 0.0135)], 24)
    for k in range(3):
        a = k * math.tau / 3
        p.lathe("bronze", at(0.02 * math.cos(a), 0.02 * math.sin(a), 0, 0, FACE), [(0.006, 0.012), (0.006, 0.026), (0, 0.028)], 10)
    p.done()
    p = Piece("SocketRing")
    p.lathe("seam", w, [(0.056, 0.0305), (0.056, 0.034), (0.066, 0.034), (0.066, 0.0305)], 32)
    p.done()


def plug():
    """The end of a cable: a moulded grip, a locking collar and a bare nose. The nose points to -z."""
    p = Piece("Plug")
    w = at(0, 0, 0, 0, -FACE)
    p.lathe("rubber", w, [(0.013, -0.16), (0.018, -0.13), (0.016, -0.12), (0.021, -0.105), (0.019, -0.095), (0.026, -0.08), (0.034, -0.07), (0.036, 0.02), (0.030, 0.035)], 24)
    p.lathe("ceramic", w, [(0.036, 0.02), (0.043, 0.024), (0.043, 0.06), (0.038, 0.066), (0.030, 0.066)], 24, 0.002)
    for k in range(10):
        p.box("rubber", at(0, 0, 0, 0, 0, k * 36) @ at(0, 0.036, 0.025), (0.008, 0.006, 0.08), 0.0)
    p.lathe("bronze", w, [(0.030, 0.06), (0.030, 0.092), (0.024, 0.098), (0, 0.098)], 20)
    p.lathe("seam", w, [(0.0405, 0.068), (0.0445, 0.066), (0.0445, 0.06)], 24)
    p.done()


def cell():
    """An isotope cell: a slug that has been warm for a century, in a cage of fins."""
    p = Piece("Cell")
    p.lathe("frame", at(), [(0, 0), (0.42, 0), (0.42, 0.07), (0.36, 0.11), (0.36, 0.2), (0, 0.2)], 8, 0.012)
    p.bolts("steel", [at(0.375 * math.cos(a), 0.07, 0.375 * math.sin(a)) for a in [math.pi / 8 + k * math.pi / 4 for k in range(8)]], 0.022, 0.02)
    p.lathe("ceramic", at(0, 0.2, 0), [(0, 0), (0.21, 0), (0.21, 0.78), (0.16, 0.86), (0, 0.86)], 40, 0.008)
    for k in range(20):
        w = at(0, 0, 0, k * 18)
        p.slab("liner_dark", w @ at(0.27, 0, 0), [(-0.07, 0.24), (0.075, 0.24), (0.075, 0.80), (0.03, 0.94), (-0.07, 0.94)], 0.010, 0.002)
    for y in (0.46, 0.72):
        p.lathe("seam", at(0, y, 0), [(0.2115, -0.014), (0.2115, 0.014)], 40)
        ring(p, "steel", at(0, y + 0.07, 0), 0.352, 0.012)
    p.lathe("accent", at(0, 1.06, 0), [(0, 0), (0.13, 0), (0.13, 0.05), (0.09, 0.08), (0, 0.08)], 24, 0.006)
    p.pipe("steel", [(-0.10, 1.12, 0), (-0.10, 1.24, 0), (0.10, 1.24, 0), (0.10, 1.12, 0)], 0.014, 0.04, 8)
    p.box("liner", at(0, 0.36, 0.38), (0.36, 0.28, 0.10), 0.02)
    p.box("frame", at(0, 0.21, 0.36), (0.30, 0.10, 0.12), 0.01)
    p.box("screen", at(0.10, 0.44, 0.432), (0.09, 0.05, 0.004), 0)
    p.done()


def panel():
    """A switch panel for a wall: a deep pressed case, a hooded screen, a slot for a part and a port."""
    p = Piece("Panel")
    p.box("frame", at(0, 1.05, 0.03), (0.86, 1.36, 0.06), 0.02)
    p.box("liner", at(0, 1.05, 0.14), (0.74, 1.24, 0.20), 0.035)
    p.box("shadow", at(0, 1.42, 0.236), (0.56, 0.30, 0.02), 0.004)
    p.box("screen", at(0, 1.42, 0.249), (0.46, 0.21, 0.004), 0)
    p.box("liner_dark", at(0, 1.60, 0.27), (0.62, 0.025, 0.09), 0.006)
    p.box("liner_dark", at(-0.17, 1.02, 0.245), (0.28, 0.36, 0.025), 0.008)
    p.box("shadow", at(-0.17, 1.02, 0.259), (0.20, 0.28, 0.006), 0)
    for y in (-0.10, 0.10):
        p.box("bronze", at(-0.17, 1.02 + y, 0.268), (0.10, 0.03, 0.02), 0.004)
    p.box("steel", at(0.18, 1.02, 0.246), (0.20, 0.36, 0.02), 0.006)
    p.box("shadow", at(0.18, 1.02, 0.257), (0.035, 0.26, 0.006), 0)
    for y in (0.62, 0.53):
        for k in range(7):
            p.box("shadow", at(-0.27 + k * 0.045, y, 0.241), (0.025, 0.05, 0.004), 0)
    p.bolts("steel", [at(x, y, 0.06, 0, FACE) for x in (-0.40, 0.40) for y in (0.44, 0.85, 1.25, 1.66)], 0.014, 0.012)
    for x in (-0.22, 0.0, 0.22):
        p.pipe("frame", [(x, 1.66, 0.12), (x, 1.95, 0.12), (x, 2.05, 0.02)], 0.026, 0.08, 12)
        p.lathe("steel", at(x, 1.67, 0.12), [(0, 0), (0.04, 0), (0.04, 0.04), (0, 0.04)], 6, 0.003)
    p.done()
    p = Piece("Stand")
    for x in (-0.34, 0.34):
        p.box("frame", at(x, 1.05, -0.05), (0.09, 2.1, 0.09), 0.012)
        p.box("steel", at(x, 0.012, -0.16), (0.22, 0.024, 0.62), 0.005)
        p.box("frame", aim((x, 0.05, -0.42), (x, 0.95, -0.08)), (0.05, 0.96, 0.05), 0.008)
        p.bolts("steel", [at(x + u, 0.024, z) for u in (-0.07, 0.07) for z in (-0.40, 0.08)], 0.016, 0.016)
    p.box("frame", at(0, 0.30, -0.05), (0.62, 0.07, 0.07), 0.01)
    p.box("liner_dark", at(0, 2.12, 0.08), (0.92, 0.04, 0.46), 0.01)
    p.box("strip", at(0, 2.095, 0.16), (0.5, 0.012, 0.04), 0)
    p.done()
    p = Piece("Lever")  # turns about its own x, at the panel's (0.18, 1.02, 0.25)
    p.cyl("steel", at(0, 0, 0.01, 0, 0, 90), 0.024, 0.09, 16, 0.003)
    p.box("steel", at(0, 0, 0.09), (0.022, 0.03, 0.14), 0.004)
    p.cyl("red", at(0, 0, 0.175, 0, 0, 90), 0.021, 0.15, 16, 0.006)
    p.done()


def post():
    """A bus post: where the hall's own power comes up through the floor."""
    p = Piece("Post")
    p.box("steel", at(0, 0.015, 0), (0.44, 0.03, 0.44), 0.008)
    p.bolts("steel", [at(x, 0.03, z) for x in (-0.17, 0.17) for z in (-0.17, 0.17)], 0.022, 0.02)
    p.slab("line", at(0, 0, 0, 90), [(-0.13, 0.03), (0.13, 0.03), (0.13, 0.80), (0.05, 1.0), (-0.13, 1.0)], 0.28, 0.02)
    for x in (-0.142, 0.142):
        for k in range(5):
            p.box("shadow", at(x, 0.25 + k * 0.06, 0), (0.006, 0.02, 0.16), 0)
    p.box("shadow", at(0, 0.66, 0.128), (0.20, 0.22, 0.012), 0.002)
    p.box("window", at(0, 0.945, 0.095, 0, -45), (0.16, 0.05, 0.02), 0.003)
    ring(p, "steel", at(0, 0.14, 0, 0, 0), 0.24, 0.016, 24)
    p.done()


def burner():
    """The burner: a lagged pressure drum on a skid. Two canisters stand in the cradles in front."""
    p = Piece("Burner")
    for z in (-0.52, 0.52):
        p.box("frame", at(0, 0.10, z), (2.5, 0.16, 0.12), 0.012)
        for x in (-1.1, 0, 1.1):
            p.box("steel", at(x, 0.012, z), (0.26, 0.024, 0.22), 0.004)
    for x in (-0.95, -0.3, 0.35, 1.0):
        p.box("frame", at(x, 0.12, 0), (0.09, 0.10, 1.0), 0.01)
    w = at(-0.25, 0.98, -0.16, 0, 0, 90)
    p.lathe("liner", w, [(0, -0.98), (0.22, -0.96), (0.40, -0.86), (0.50, -0.70), (0.50, 0.62), (0.44, 0.74), (0.30, 0.80), (0, 0.80)], 48, 0.01)
    for h in (-0.62, -0.2, 0.2, 0.56):
        p.lathe("steel", w, [(0.503, h - 0.03), (0.515, h - 0.03), (0.515, h + 0.03), (0.503, h + 0.03)], 48, 0.003)
    for t in range(22):
        p.box("liner_dark", w @ at(0, 0, 0, t * 360 / 22) @ at(0.53, -0.41, 0), (0.05, 0.34, 0.012), 0.002)
    for x in (-0.85, 0.32):
        p.slab("frame", at(x, 0, -0.16, 90), [(-0.42, 0.18), (0.42, 0.18), (0.36, 0.72), (0.2, 0.55), (-0.2, 0.55), (-0.36, 0.72)], 0.07, 0.012)
    # The hot end: a turbine housing, a fan behind a guard, and a stack.
    e = at(0.72, 0.98, -0.16, 0, 0, -90)
    p.lathe("motor", e, [(0.30, -0.14), (0.38, -0.10), (0.38, 0.10), (0.30, 0.22), (0.30, 0.46), (0.36, 0.50), (0.36, 0.58), (0.33, 0.58), (0.32, 0.5), (0, 0.5)], 40, 0.008)
    for k in range(12):
        p.box("motor", e @ at(0, 0, 0, k * 30) @ at(0.31, 0.34, 0), (0.05, 0.22, 0.014), 0.002)
    for r in (0.10, 0.19, 0.28):
        ring(p, "steel", e @ at(0, 0.575, 0), r, 0.006, 24, 6)
    for k in range(4):
        q = e @ at(0, 0.575, 0, k * 45)
        p.tube("steel", q @ Vector((-0.33, 0, 0)), q @ Vector((0.33, 0, 0)), 0.006, 6)
    p.pipe("pipe", [(0.66, 1.30, -0.30), (0.66, 1.75, -0.30), (0.66, 2.0, -0.62), (0.66, 2.3, -0.62)], 0.085, 0.16, 20)
    p.lathe("steel", at(0.66, 2.28, -0.62), [(0.085, 0), (0.12, 0.02), (0.12, 0.06), (0.10, 0.08), (0.078, 0.08)], 20)
    # The cradles, each with a hose down to the manifold.
    for x in (-0.62, -0.12):
        p.lathe("steel", at(x, 0.20, 0.60), [(0, 0), (0.20, 0), (0.20, 0.05), (0.175, 0.05), (0.17, 0.02), (0, 0.02)], 28, 0.004)
        p.box("frame", at(x, 0.44, 0.40), (0.10, 0.50, 0.05), 0.01)
        pts = [at(x, 0.62, 0.60) @ Vector((0.178 * math.sin(a), 0, -0.178 * math.cos(a))) for a in [math.radians(d) for d in range(-110, 111, 20)]]
        p.pipe("steel", pts, 0.014, 0.0, 8)
        p.pipe("rubber", [(x, 0.92, 0.36), (x, 1.05, 0.40), (x, 1.12, 0.28), (x + 0.02, 1.16, 0.20)], 0.022, 0.08, 10)
        p.lathe("bronze", at(x, 0.88, 0.36), [(0, 0), (0.036, 0), (0.036, 0.05), (0.024, 0.07), (0, 0.07)], 6, 0.003)
    p.box("steel", at(-0.37, 0.20, 0.60), (1.10, 0.03, 0.46), 0.006)
    # The control face.
    p.box("liner_dark", at(0.62, 0.62, 0.52), (0.66, 0.76, 0.24), 0.03)
    p.box("shadow", at(0.50, 0.84, 0.642), (0.32, 0.22, 0.01), 0.002)
    p.box("screen", at(0.50, 0.84, 0.650), (0.27, 0.17, 0.003), 0)
    gauge(p, at(0.80, 0.84, 0.635, 0, FACE), 0.075)
    for k in range(3):
        p.lathe("steel", at(0.40 + k * 0.10, 0.64, 0.64, 0, FACE), [(0, 0), (0.026, 0), (0.026, 0.02), (0.014, 0.024), (0.014, 0.05), (0, 0.052)], 16)
    p.box("frame", at(0.62, 0.22, 0.52), (0.5, 0.10, 0.18), 0.01)
    p.pipe("rubber", [(0.92, 0.5, 0.5), (1.05, 0.45, 0.5), (1.1, 0.28, 0.3), (1.1, 0.9, 0.05), (0.98, 0.98, -0.05)], 0.02, 0.08, 8)
    p.done()


def canister():
    """Hydride fuel: a wound bottle, a guard ring to carry it by, a stripe and a gauge."""
    p = Piece("Canister")
    p.lathe("accent", at(), [(0, -0.33), (0.13, -0.33), (0.155, -0.31), (0.155, 0.17), (0.135, 0.22), (0.07, 0.25), (0, 0.25)], 36, 0.004)
    for y in (-0.27, 0.13):
        p.lathe("rubber", at(0, y, 0), [(0.156, -0.025), (0.168, -0.018), (0.168, 0.018), (0.156, 0.025)], 36)
    p.lathe("ceramic", at(), [(0.1562, -0.10), (0.1575, -0.10), (0.1575, 0.04), (0.1562, 0.04)], 36)
    p.box("seam", at(0, -0.03, 0.158), (0.02, 0.11, 0.004), 0)
    p.lathe("bronze", at(0, 0.25, 0), [(0, 0), (0.05, 0), (0.05, 0.025), (0.03, 0.03), (0.03, 0.08), (0, 0.082)], 6, 0.002)
    ring(p, "steel", at(0, 0.335, 0), 0.115, 0.012, 24, 8)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p.tube("steel", (0.11 * math.cos(a), 0.225, 0.11 * math.sin(a)), (0.115 * math.cos(a), 0.335, 0.115 * math.sin(a)), 0.009, 8)
    p.done()


# --- making and fitting ----------------------------------------------------------------------

def printer():
    """The printer: a glazed chamber with a gantry, on a cabinet of feedstock."""
    p = Piece("Printer")
    feet(p, (-0.95, 0.95), (-0.45, 0.45))
    p.box("liner_dark", at(0, 0.46, 0), (2.2, 0.72, 1.1), 0.03)
    for x in (-0.73, 0.0, 0.73):
        p.box("liner", at(x, 0.46, 0.56), (0.68, 0.62, 0.03), 0.012)
        p.pipe("steel", [(x - 0.12, 0.66, 0.57), (x - 0.12, 0.66, 0.61), (x + 0.12, 0.66, 0.61), (x + 0.12, 0.66, 0.57)], 0.010, 0.02, 8)
        for k in range(6):
            p.box("shadow", at(x, 0.24 + k * 0.025, 0.577), (0.44, 0.010, 0.004), 0)
    p.box("steel", at(0, 0.84, 0), (2.26, 0.05, 1.16), 0.012)
    for x in (-1.06, 0.48):
        for z in (-0.5, 0.5):
            p.box("frame", at(x, 1.42, z), (0.09, 1.12, 0.09), 0.012)
    p.box("liner_dark", at(-0.29, 2.04, 0), (1.66, 0.16, 1.12), 0.03)
    p.box("beam", at(-0.29, 1.955, 0.30), (1.3, 0.012, 0.05), 0)
    p.box("beam", at(-0.29, 1.955, -0.30), (1.3, 0.012, 0.05), 0)
    p.box("liner_dark", at(-0.29, 1.42, -0.52), (1.5, 1.1, 0.03), 0.004)
    p.box("steel", at(-0.29, 0.885, 0.0), (1.25, 0.04, 0.8), 0.008)
    for k in range(9):
        p.box("shadow", at(-0.29 - 0.56 + k * 0.14, 0.907, 0.0), (0.006, 0.004, 0.78), 0)
    for z in (-0.40, 0.40):
        p.tube("steel", (-1.02, 1.84, z), (0.44, 1.84, z), 0.018, 12)
    p.box("glass", at(0.48, 1.42, 0), (0.012, 1.02, 0.9), 0)
    p.box("glass", at(-1.06, 1.42, 0), (0.012, 1.02, 0.9), 0)
    # Its desk: a tilted screen and the feed hopper behind.
    p.slab("liner", at(0.83, 0, 0, 90), [(0.52, 0.86), (0.52, 1.70), (-0.10, 1.70), (-0.30, 1.62), (-0.52, 1.02), (-0.52, 0.86)], 0.56, 0.025)
    w = at(0.83, 1.32, 0.418, 0, -20.1)
    p.box("shadow", w, (0.46, 0.44, 0.02), 0.004)
    p.box("screen", w @ at(0, 0, 0.012), (0.41, 0.39, 0.003), 0)
    for k in range(4):
        p.lathe("steel", at(0.68 + k * 0.10, 0.95, 0.52, 0, FACE), [(0, 0), (0.022, 0), (0.022, 0.014), (0, 0.018)], 16)
    p.lathe("steel", at(0.83, 1.70, -0.22), [(0, 0), (0.12, 0), (0.12, 0.2), (0.24, 0.42), (0.255, 0.42), (0.255, 0.45), (0.225, 0.45), (0.11, 0.22), (0, 0.22)], 28)
    for k in range(3):
        p.pipe("rubber", [(0.60 - k * 0.05, 1.9 - k * 0.06, -0.38), (0.40, 2.16 + k * 0.02, -0.38), (0.0 - k * 0.2, 2.18, -0.30 + k * 0.1), (0.0 - k * 0.2, 2.12, -0.30 + k * 0.1)], 0.016, 0.08, 8)
    p.done()
    p = Piece("PrintHead")  # rides at y 1.84 between the rails
    p.box("frame", at(0, 0, 0), (0.12, 0.06, 0.92), 0.008)
    p.box("liner", at(0, -0.06, 0), (0.18, 0.16, 0.16), 0.02)
    p.lathe("bronze", at(0, -0.14, 0, 0, 180), [(0, 0), (0.035, 0), (0.035, 0.03), (0.008, 0.075), (0, 0.075)], 16, 0.002)
    p.lathe("bulb", at(0, -0.218, 0), [(0, -0.006), (0.007, 0), (0, 0.006)], 8)
    p.done()


def coolant():
    """The coolant rack: a pump, one header, three risers and two dials big enough to read from the valves."""
    p = Piece("Coolant")
    for x in (-1.5, 1.5):
        p.box("frame", at(x, 1.05, -0.30), (0.10, 2.1, 0.10), 0.012)
        p.box("steel", at(x, 0.015, -0.2), (0.24, 0.03, 0.5), 0.006)
        p.box("frame", aim((x, 0.05, 0.02), (x, 0.75, -0.30)), (0.05, 0.75, 0.05), 0.008)
    for y in (0.55, 2.05):
        p.box("frame", at(0, y, -0.30), (3.0, 0.09, 0.09), 0.012)
    p.pipe("pipe", [(-1.75, 0.45, 0), (1.55, 0.45, 0)], 0.11, 0, 24)
    p.pipe("pipe", [(-1.0, 1.78, 0), (-1.0, 2.35, 0), (-1.0, 2.35, -0.6)], 0.075, 0.16, 20)
    p.pipe("pipe", [(0.0, 1.78, 0), (0.0, 2.55, 0), (0.0, 2.55, -0.6)], 0.075, 0.16, 20)
    p.pipe("pipe", [(1.0, 1.35, 0), (1.0, 1.52, 0), (1.12, 1.66, 0.05)], 0.075, 0.08, 20)
    p.lathe("steel", aim((1.10, 1.64, 0.04), (1.16, 1.71, 0.07)), [(0.075, -0.045), (0.082, -0.01), (0.070, 0.03), (0.084, 0.05), (0.066, 0.05), (0.06, -0.045)], 14)
    for x in (-1.0, 0.0, 1.0):
        top = 1.8 if x < 1 else 1.35
        p.pipe("pipe", [(x, 0.5, 0), (x, top, 0)], 0.075, 0, 20)
        flange(p, (x, 0.56, 0), (x, 0.66, 0), 0.075)
        # The valve body; the wheel is a piece of its own at (x, 1.0, 0.36).
        p.lathe("motor", at(x, 1.0, 0), [(0, -0.20), (0.12, -0.20), (0.12, -0.16), (0.15, -0.10), (0.15, 0.10), (0.12, 0.16), (0.12, 0.20), (0, 0.20)], 28, 0.008)
        p.lathe("motor", at(x, 1.0, 0.10, 0, FACE), [(0, 0), (0.11, 0), (0.11, 0.05), (0.06, 0.09), (0.06, 0.16), (0, 0.16)], 24, 0.006)
        p.bolts("steel", [at(x, 1.0, 0.15, 0, FACE) @ at(0.088 * math.cos(a), 0, 0.088 * math.sin(a)) for a in [k * math.pi / 3 for k in range(6)]], 0.012, 0.014)
        p.tube("steel", (x, 1.0, 0.24), (x, 1.0, 0.40), 0.014, 10)
        for t in range(5):  # five settings, marked round the bonnet
            a = math.radians(-90 + t * 45)
            p.box("line", at(x + 0.175 * math.sin(a), 1.0 + 0.175 * math.cos(a), 0.12, 0, 0, -math.degrees(a)), (0.012, 0.04, 0.012), 0.002)
    # The pump at the end of the header.
    p.lathe("motor", at(-2.05, 0.45, 0, 0, 0, -90), [(0, -0.60), (0.20, -0.60), (0.24, -0.54), (0.24, -0.04), (0.31, -0.02), (0.31, 0.16), (0.17, 0.24), (0.14, 0.34), (0, 0.34)], 36, 0.008)
    for t in range(16):
        p.box("motor", at(-2.38, 0.45, 0, 0, t * 22.5) @ at(0, 0.25, 0), (0.42, 0.04, 0.012), 0.002)
    p.box("frame", at(-2.25, 0.10, 0), (0.95, 0.14, 0.50), 0.015)
    p.box("liner_dark", at(-2.35, 0.78, 0.0), (0.34, 0.22, 0.26), 0.02)
    # Dials: two hooded faces on the top rail, over the bearing each one serves.
    for x in (-1.0, 0.0):
        w = at(x, 1.52, 0.17, 0, FACE)
        p.lathe("steel", w, [(0, -0.05), (0.20, -0.05), (0.20, 0.05), (0.185, 0.065), (0.175, 0.03), (0, 0.03)], 40, 0.004)
        p.lathe("ceramic", w, [(0.174, 0.032), (0, 0.032)], 40)
        for t in range(11):
            a = math.radians(-120 + t * 24)
            p.box("shadow", at(x + 0.148 * math.sin(a), 1.52 + 0.148 * math.cos(a), 0.204, 0, 0, -math.degrees(a)), (0.006 if t % 5 else 0.012, 0.03, 0.002), 0)
        p.tube("steel", (x, 1.52, 0.02), (x, 1.52, 0.13), 0.03, 10)
    p.done()
    p = Piece("Needle")  # turns about z, points up at rest
    p.slab("red", at(0, 0, 0), [(-0.010, -0.035), (0.010, -0.035), (0.004, 0.135), (-0.004, 0.135)], 0.006, 0)
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, 0), (0.018, 0), (0.018, 0.010), (0, 0.012)], 16)
    p.done()
    p = Piece("Wheel")  # a valve wheel, facing +z
    w = at(0, 0, 0, 0, FACE)
    ring(p, "red", w, 0.155, 0.016, 32, 10)
    for k in range(5):
        a = k * math.tau / 5
        p.pipe("red", [(0.03 * math.cos(a), 0.03 * math.sin(a), 0.0), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.014), (0.152 * math.cos(a), 0.152 * math.sin(a), 0.0)], 0.010, 0.03, 8)
    p.lathe("steel", w, [(0, -0.03), (0.032, -0.03), (0.032, 0.02), (0.022, 0.028), (0, 0.028)], 20, 0.003)
    p.box("line", at(0, 0.155, 0.014), (0.03, 0.036, 0.012), 0.003)
    p.done()


def drive():
    """The drive cabinet for a ring motor: three phases out, and a slot for its relay."""
    p = Piece("Drive")
    p.box("frame", at(0, 0.06, 0), (1.72, 0.12, 0.78), 0.015)
    p.box("ceramic", at(0, 1.10, 0), (1.66, 1.98, 0.72), 0.06)
    for x in (-0.41, 0.41):
        p.box("ceramic", at(x, 1.10, 0.365), (0.78, 1.86, 0.03), 0.02)
    p.box("shadow", at(-0.41, 1.62, 0.384), (0.56, 0.42, 0.012), 0.003)
    p.box("screen", at(-0.41, 1.62, 0.392), (0.50, 0.36, 0.003), 0)
    p.box("shadow", at(0.41, 1.60, 0.384), (0.40, 0.46, 0.02), 0.004)
    for y in (-0.16, 0.16):
        p.box("bronze", at(0.41, 1.60 + y, 0.396), (0.26, 0.03, 0.02), 0.003)
    p.box("liner_dark", at(0.0, 0.80, 0.384), (1.30, 0.28, 0.02), 0.006)
    for k in range(9):
        p.box("shadow", at(0, 0.22 + k * 0.035, 0.383), (1.3, 0.014, 0.006), 0)
    p.pipe("steel", [(-0.06, 1.0, 0.375), (-0.06, 1.0, 0.43), (-0.06, 1.4, 0.43), (-0.06, 1.4, 0.375)], 0.012, 0.03, 8)
    for x in (-0.5, 0.0, 0.5):
        p.lathe("ceramic", at(x, 2.09, -0.1), [(0, 0), (0.11, 0), (0.07, 0.04), (0.10, 0.07), (0.06, 0.11), (0.09, 0.14), (0.05, 0.18), (0.05, 0.24), (0, 0.24)], 24)
        p.lathe("bronze", at(x, 2.33, -0.1), [(0, 0), (0.03, 0), (0.03, 0.05), (0, 0.05)], 12)
    p.done()
    p = Piece("RingPort")  # three ports on the ring's junction box
    p.box("liner_dark", at(0, 0, 0.02), (1.30, 0.34, 0.04), 0.012)
    p.bolts("steel", [at(x, y, 0.04, 0, FACE) for x in (-0.6, 0.6) for y in (-0.13, 0.13)], 0.012, 0.01)
    p.done()


def cradle():
    """Where M-1 has been hanging: a spine, two padded arms, a hood of dead lamps."""
    p = Piece("Cradle")
    p.box("steel", at(0, 0.02, 0.35), (1.3, 0.04, 1.3), 0.01)
    for k in range(9):
        p.box("shadow", at(-0.5 + k * 0.125, 0.042, 0.35), (0.05, 0.004, 1.1), 0)
    p.slab("ceramic", at(0, 0, 0.0), [(-0.62, 0.04), (0.62, 0.04), (0.62, 1.60), (0.42, 1.95), (-0.42, 1.95), (-0.62, 1.60)], 0.26, 0.04)
    p.slab("shadow", at(0, 0, 0.14), [(-0.44, 0.25), (0.44, 0.25), (0.44, 1.45), (0.30, 1.68), (-0.30, 1.68), (-0.44, 1.45)], 0.02, 0.004)
    for s in (-1, 1):
        p.box("strip", at(s * 0.50, 0.95, 0.134), (0.022, 1.1, 0.008), 0)
        p.pipe("frame", [(s * 0.30, 0.95, 0.14), (s * 0.42, 0.95, 0.40), (s * 0.42, 0.92, 0.80)], 0.035, 0.10, 14)
        p.lathe("rubber", aim((s * 0.42, 0.93, 0.52), (s * 0.42, 0.92, 0.84)), [(0, -0.17), (0.055, -0.17), (0.06, -0.12), (0.06, 0.12), (0.055, 0.17), (0, 0.17)], 18)
        for k in range(3):
            p.pipe("rubber", [(s * (0.10 + k * 0.07), 1.55, 0.15), (s * (0.12 + k * 0.08), 1.3 - k * 0.1, 0.35), (s * (0.05 + k * 0.03), 1.05, 0.42 + k * 0.05), (s * 0.03 * k, 0.92, 0.40 + k * 0.07)], 0.013, 0.12, 8)
    p.box("liner_dark", at(0, 1.86, 0.30, 0, 12), (0.80, 0.09, 0.56), 0.02)
    p.box("strip", at(0, 1.805, 0.34, 0, 12), (0.56, 0.01, 0.10), 0)
    p.box("screen", at(0, 1.52, 0.152), (0.24, 0.09, 0.004), 0)
    p.done()


def ramp():
    """Up to the grinder's mouth, wide enough for a hauler. Its top is 1.4 up, z -1.9 to 0; it runs down to z -6."""
    p = Piece("Ramp")
    for k in range(27):
        p.box("steel", at(0, 1.37, -1.88 + k * 0.072), (3.0, 0.05, 0.012), 0)
    for k in range(9):
        p.box("steel", at(-1.4 + k * 0.35, 1.355, -0.95), (0.02, 0.03, 1.9), 0)
    a, b = Vector((0, 1.375, -1.9)), Vector((0, 0.0, -6.0))
    p.box("deck", aim(a, b), (3.0, (a - b).length, 0.03), 0.004)
    for k in range(14):
        q = a.lerp(b, (k + 0.6) / 14.4)
        p.box("steel", at(0, q.y + 0.025, q.z, 0, -18.5), (2.8, 0.018, 0.03), 0.004)
    for s in (-1, 1):
        x = s * 1.53
        p.box("line", at(x, 1.32, -0.95), (0.06, 0.18, 1.96), 0.01)
        p.box("line", aim((x, 1.32, -1.9), (x, -0.02, -5.95)), (0.06, 4.28, 0.18), 0.01)
        for z in (-0.15, -1.75):
            p.box("frame", at(s * 1.42, 0.67, z), (0.10, 1.34, 0.10), 0.01)
            p.box("steel", at(s * 1.42, 0.012, z), (0.24, 0.024, 0.24), 0.004)
        p.box("frame", aim((s * 1.42, 0.1, -0.2), (s * 1.42, 1.25, -1.7)), (0.05, 1.85, 0.05), 0.008)
        p.box("frame", at(s * 1.42, 0.45, -3.6), (0.08, 0.72, 0.08), 0.01)
        for z in (-0.1, -1.0, -1.9):
            p.tube("line", (x, 1.3, z), (x, 2.3, z), 0.022, 10)
        p.tube("line", (x, 2.3, -0.1), (x, 2.3, -1.9), 0.024, 10)
        p.tube("line", (x, 1.85, -0.1), (x, 1.85, -1.9), 0.018, 10)
        p.pipe("line", [(x, 2.3, -1.9), (x, 1.05, -5.6), (x, 0.1, -5.7)], 0.024, 0.12, 10)
    p.done()
    p = Piece("Tray")  # what comes down the chute lands here
    for s in (-1, 1):
        p.box("grinder", at(s * 0.86, 0.26, 0), (0.05, 0.40, 1.1), 0.01)
        p.box("grinder", at(0, 0.26, s * 0.53), (1.72, 0.40, 0.05), 0.01)
        p.box("frame", at(s * 0.6, 0.04, 0), (0.14, 0.08, 1.05), 0.01)
        p.box("frame", at(0, 0.47, s * 0.53), (1.80, 0.05, 0.09), 0.01)
        p.box("frame", at(s * 0.86, 0.47, 0), (0.09, 0.05, 1.14), 0.01)
    p.box("grinder", at(0, 0.09, 0), (1.70, 0.03, 1.06), 0.005)
    p.done()


# --- things to carry -------------------------------------------------------------------------

def junk():
    p = Piece("JunkChair")  # an operator's seat, torn off its post
    p.slab("shell_dark", at(0, -0.10, 0.02, 90), [(-0.26, -0.04), (0.24, -0.04), (0.28, 0.02), (0.22, 0.07), (-0.22, 0.05), (-0.27, 0.02)], 0.50, 0.03)
    p.slab("shell_dark", at(0, 0.22, -0.27, 0, -12), [(-0.21, -0.26), (0.21, -0.26), (0.25, 0.10), (0.17, 0.34), (-0.17, 0.34), (-0.25, 0.10)], 0.09, 0.03)
    p.slab("cloth", at(0, 0.20, -0.215, 0, -12), [(-0.16, -0.20), (0.16, -0.20), (0.19, 0.08), (0.12, 0.26), (-0.12, 0.26), (-0.19, 0.08)], 0.03, 0.012)
    for s in (-1, 1):
        p.pipe("steel", [(s * 0.25, -0.12, -0.10), (s * 0.31, -0.10, -0.10), (s * 0.31, 0.10, -0.08), (s * 0.31, 0.10, 0.16)], 0.014, 0.04, 8)
        p.box("rubber", at(s * 0.31, 0.12, 0.05), (0.06, 0.03, 0.24), 0.01)
    p.lathe("steel", at(0, -0.34, 0), [(0, 0), (0.09, 0), (0.09, 0.02), (0.035, 0.05), (0.035, 0.22), (0, 0.22)], 20, 0.003)
    p.done()

    p = Piece("JunkFan")  # an axial fan in its housing
    w = at(0, 0, 0, 0, FACE)
    p.lathe("liner_dark", w, [(0.36, -0.10), (0.40, -0.10), (0.40, -0.085), (0.365, -0.07), (0.365, 0.07), (0.40, 0.085), (0.40, 0.10), (0.36, 0.10), (0.35, 0.0), (0.36, -0.10)], 40)
    p.lathe("motor", w, [(0, -0.09), (0.09, -0.09), (0.10, -0.05), (0.10, 0.06), (0.06, 0.10), (0, 0.11)], 24, 0.004)
    for k in range(7):
        q = at(0, 0, 0, 0, 0, k * 360 / 7) @ at(0, 0.21, 0, 32)
        p.slab("steel", q, [(-0.05, -0.12), (0.05, -0.12), (0.085, 0.125), (-0.06, 0.125)], 0.007, 0.002)
    for k in range(3):
        q = at(0, 0, -0.08, 0, 0, k * 120 + 20)
        p.box("steel", q @ at(0, 0.22, 0), (0.025, 0.28, 0.012), 0.003)
    p.pipe("rubber", [(0.05, 0.02, -0.09), (0.12, 0.10, -0.14), (0.30, 0.20, -0.12), (0.42, 0.22, -0.04), (0.46, 0.12, 0.02)], 0.010, 0.06, 6)
    p.done()

    p = Piece("JunkMotor")  # a motor off something
    w = at(0, 0, 0, 0, 0, 90)
    p.lathe("motor", w, [(0, -0.27), (0.12, -0.27), (0.16, -0.23), (0.17, -0.18), (0.17, 0.16), (0.15, 0.22), (0.10, 0.25), (0, 0.25)], 32, 0.005)
    for k in range(18):
        p.box("motor", at(-0.0, 0, 0, 0, k * 20) @ at(0, 0.18, 0), (0.30, 0.035, 0.009), 0.001)
    p.tube("steel", (-0.25, 0, 0), (-0.36, 0, 0), 0.024, 14)
    p.box("liner_dark", at(0.02, 0.21, 0.02), (0.15, 0.09, 0.12), 0.01)
    p.lathe("bronze", at(0.02, 0.21, 0.08, 0, FACE), [(0, 0), (0.02, 0), (0.02, 0.03), (0, 0.03)], 12)
    p.box("frame", at(0, -0.19, 0), (0.34, 0.03, 0.30), 0.006)
    for x in (-0.10, 0.10):
        p.box("frame", at(x, -0.16, 0), (0.03, 0.07, 0.22), 0.006)
    p.done()

    p = Piece("JunkPanel")  # a wall panel, bent when it came down
    n = 7
    for k in range(n):
        x = -0.42 + k * 0.14
        bend = 0.10 * math.sin(k / (n - 1) * math.pi * 0.9)
        nxt = 0.10 * math.sin((k + 1) / (n - 1) * math.pi * 0.9)
        plate(p, "liner", (Vector((x - 0.07, -0.34, bend)), Vector((x + 0.07, -0.34, nxt)), Vector((x + 0.07, 0.34, nxt * 0.7)), Vector((x - 0.07, 0.34, bend * 0.7))), 0.014)
        p.box("frame", at(x, 0, (bend + nxt) * 0.43 - 0.022, -math.degrees(math.atan2(nxt - bend, 0.14))), (0.018, 0.64, 0.03), 0.003)
    p.box("shadow", at(-0.14, 0.06, 0.085, -8), (0.22, 0.24, 0.02), 0.004)
    p.pipe("rubber", [(-0.10, 0.02, 0.09), (-0.05, -0.10, 0.16), (0.08, -0.24, 0.15), (0.12, -0.38, 0.10)], 0.010, 0.06, 6)
    p.pipe("rubber", [(-0.18, 0.02, 0.09), (-0.16, -0.12, 0.15), (-0.08, -0.30, 0.14)], 0.008, 0.06, 6)
    p.done()

    p = Piece("JunkPipe")  # an elbow with both its flanges
    p.pipe("pipe", [(-0.46, -0.16, 0), (0.24, -0.16, 0), (0.24, 0.36, 0)], 0.085, 0.24, 22)
    for a, b in (((-0.50, -0.16, 0), (-0.42, -0.16, 0)), ((0.24, 0.32, 0), (0.24, 0.40, 0))):
        flange(p, a, b, 0.085)
    p.box("steel", at(-0.12, -0.05, 0), (0.05, 0.06, 0.05), 0.006)
    p.done()

    p = Piece("JunkBox")  # an instrument case with its lid gone: boards, fans, a dead screen
    p.box("liner_dark", at(0, 0, -0.02), (0.50, 0.32, 0.36), 0.012)
    p.box("shadow", at(-0.06, 0.0, 0.165), (0.33, 0.26, 0.012), 0.002)
    for k in range(5):
        p.box("green", at(-0.18 + k * 0.06, 0.0, 0.18), (0.006, 0.22, 0.10), 0.0)
        for y in (-0.06, 0.0, 0.06):
            p.box("shadow", at(-0.174 + k * 0.06, y, 0.19), (0.012, 0.03, 0.04), 0.0)
        p.box("bronze", at(-0.18 + k * 0.06, 0.0, 0.232), (0.008, 0.18, 0.006), 0.0)
    p.box("liner", at(0.18, 0.05, 0.165), (0.12, 0.16, 0.02), 0.005)
    p.lathe("shadow", at(0.18, -0.09, 0.165, 0, FACE), [(0.04, 0), (0, 0)], 16)
    p.pipe("steel", [(-0.14, 0.16, 0), (-0.14, 0.20, 0), (0.14, 0.20, 0), (0.14, 0.16, 0)], 0.010, 0.03, 8)
    for k in range(3):
        p.pipe("rubber", [(0.10 + k * 0.04, -0.15, 0.12), (0.12 + k * 0.05, -0.2, 0.2), (0.2 + k * 0.05, -0.15 - k * 0.03, 0.28), (0.3 + k * 0.03, -0.17, 0.2 + k * 0.05)], 0.007, 0.05, 6)
    p.done()

    p = Piece("JunkDrum")  # a drum of something, long since set
    p.lathe("grinder", at(), [(0, -0.42), (0.27, -0.42), (0.285, -0.44), (0.29, -0.41), (0.28, -0.40), (0.28, -0.15), (0.292, -0.135), (0.28, -0.12), (0.28, 0.12), (0.292, 0.135), (0.28, 0.15), (0.28, 0.40), (0.29, 0.41), (0.285, 0.44), (0.27, 0.42), (0, 0.42)], 40)
    p.lathe("steel", at(0.14, 0.42, 0.08), [(0, 0), (0.035, 0), (0.035, 0.018), (0, 0.018)], 6, 0.002)
    p.box("liner", at(0, 0.02, 0.281), (0.20, 0.14, 0.008), 0.002)
    p.done()

    p = Piece("JunkCoil")  # the winding out of a transformer
    w = at(0, 0, 0, 0, FACE)
    for k in range(6):
        for j in range(3):
            ring(p, "copper", w @ at(0, -0.09 + k * 0.036, 0), 0.19 + j * 0.034, 0.018, 30, 6)
    for k in range(4):
        q = at(0, 0, 0, 0, 0, k * 90 + 20) @ at(0, 0.224, 0)
        p.box("ceramic", q, (0.05, 0.13, 0.26), 0.008)
    p.pipe("copper", [(0.20, -0.06, 0.10), (0.30, -0.14, 0.12), (0.36, -0.10, 0.05)], 0.014, 0.05, 8)
    p.done()

    p = Piece("JunkRack")  # a control rack, heavy, half its trays gone
    for x in (-0.29, 0.29):
        for z in (-0.24, 0.24):
            p.box("frame", at(x, 0, z), (0.05, 1.40, 0.05), 0.006)
    for y in (-0.68, 0.68):
        p.box("liner_dark", at(0, y, 0), (0.64, 0.05, 0.54), 0.012)
    p.box("liner_dark", at(-0.31, 0, 0), (0.012, 1.3, 0.44), 0.002)
    p.box("liner_dark", at(0, 0, -0.26), (0.54, 1.3, 0.012), 0.002)
    for k, y in enumerate((-0.52, -0.36, -0.20, 0.12, 0.44)):
        p.box("liner", at(0, y, 0.02), (0.52, 0.12, 0.44), 0.006)
        p.box("shadow", at(-0.08, y, 0.243), (0.30, 0.08, 0.006), 0.001)
        for j in range(4):
            p.box("steel", at(0.12 + j * 0.035, y, 0.243), (0.02, 0.05, 0.006), 0.001)
        p.pipe("steel", [(0.23, y - 0.04, 0.24), (0.23, y - 0.04, 0.275), (0.23, y + 0.04, 0.275), (0.23, y + 0.04, 0.24)], 0.005, 0.012, 6)
    for k in range(4):
        p.pipe("rubber", [(-0.16 + k * 0.08, 0.06, 0.10), (-0.18 + k * 0.09, -0.02, 0.24), (-0.14 + k * 0.07, -0.10 - k * 0.03, 0.27), (-0.2 + k * 0.1, -0.24, 0.26)], 0.007, 0.05, 6)
    p.done()

    p = Piece("JunkCase")  # a supply case: shell, corners, latches
    p.box("shell", at(0, 0, 0), (0.62, 0.38, 0.42), 0.03)
    for x in (-0.31, 0.31):
        for y in (-0.19, 0.19):
            for z in (-0.21, 0.21):
                p.box("rubber", at(x * 0.95, y * 0.93, z * 0.93), (0.09, 0.07, 0.07), 0.015)
    p.box("shell_dark", at(0, 0.07, 0), (0.632, 0.016, 0.432), 0.003)
    for x in (-0.16, 0.16):
        p.box("steel", at(x, 0.07, 0.216), (0.05, 0.08, 0.016), 0.004)
    p.pipe("rubber", [(-0.09, -0.02, 0.21), (-0.09, -0.02, 0.245), (0.09, -0.02, 0.245), (0.09, -0.02, 0.21)], 0.012, 0.02, 8)
    p.done()

    p = Piece("JunkBeam")  # a length of walkway frame
    p.box("line", at(0, 0.055, 0), (1.5, 0.016, 0.12), 0.004)
    p.box("line", at(0, -0.055, 0), (1.5, 0.016, 0.12), 0.004)
    p.box("line", at(0, 0, 0), (1.5, 0.10, 0.012), 0.002)
    for x in (-0.5, 0.0, 0.5):
        p.box("line", at(x, 0, 0), (0.012, 0.10, 0.11), 0.002)
    p.box("steel", at(0.70, 0.0, 0.0), (0.14, 0.09, 0.03), 0.004)
    p.bolts("steel", [at(0.70 + u, v, 0.016, 0, FACE) for u in (-0.04, 0.04) for v in (-0.025, 0.025)], 0.010, 0.012)
    p.done()


def parts():
    p = Piece("PartFuse")
    p.lathe("ceramic", at(), [(0.040, -0.09), (0.046, -0.085), (0.046, 0.085), (0.040, 0.09)], 28)
    for s in (-1, 1):
        p.lathe("bronze", at(0, s * 0.105, 0), [(0, -0.03), (0.05, -0.03), (0.05, 0.03), (0, 0.03)], 28, 0.004)
        p.box("bronze", at(0, s * 0.155, 0), (0.05, 0.05, 0.012), 0.003)
    p.box("seam", at(0, 0, 0.0465), (0.012, 0.11, 0.003), 0)
    p.done()

    p = Piece("PartRelay")
    p.box("liner_dark", at(0, 0, -0.02), (0.30, 0.36, 0.03), 0.006)
    p.box("green", at(0, 0, 0.0), (0.27, 0.33, 0.010), 0.001)
    for x in (-0.08, 0.0, 0.08):
        p.box("ceramic", at(x, 0.07, 0.035), (0.06, 0.12, 0.06), 0.006)
        p.box("seam", at(x, 0.115, 0.066), (0.03, 0.006, 0.002), 0)
    p.box("shadow", at(-0.05, -0.07, 0.014), (0.09, 0.08, 0.018), 0.003)
    for k in range(5):
        p.lathe("steel", at(0.04 + (k % 3) * 0.035, -0.05 - (k // 3) * 0.04, 0.005, 0, FACE), [(0, 0), (0.012, 0), (0.012, 0.035), (0, 0.036)], 12)
    for y in (-0.16, 0.16):
        p.box("bronze", at(0, y, 0.008), (0.22, 0.022, 0.014), 0.002)
    p.done()

    p = Piece("PartCell")
    p.box("ceramic", at(0, 0, 0), (0.40, 0.22, 0.24), 0.025)
    for x in (-0.12, 0.0, 0.12):
        p.box("liner_dark", at(x, 0, 0), (0.03, 0.232, 0.252), 0.006)
    p.box("seam", at(0.06, 0.03, 0.1225), (0.07, 0.014, 0.003), 0)
    p.pipe("rubber", [(-0.10, 0.11, 0), (-0.10, 0.16, 0), (0.10, 0.16, 0), (0.10, 0.11, 0)], 0.013, 0.03, 10)
    for z in (-0.06, 0.06):
        p.lathe("bronze", at(0.20, 0, z, 0, 0, -90), [(0, 0), (0.022, 0), (0.022, 0.022), (0, 0.024)], 14)
    p.done()

    p = Piece("CableCoil")  # fifteen metres, tied in three places
    random.seed(5)
    pts = []
    for k in range(9 * 24 + 1):
        a = k * math.tau / 24
        r = 0.20 + 0.025 * math.sin(k * 0.31) + 0.012 * math.sin(k * 0.83 + 1)
        pts.append((r * math.cos(a), 0.040 * math.sin(k * 0.137) + 0.012 * math.sin(k * 0.51), r * math.sin(a)))
    p.pipe("cable", pts, 0.013, 0.0, 8)
    for k in range(3):
        a = k * math.tau / 3 + 0.4
        ring(p, "line", at(0.20 * math.cos(a), 0, 0.20 * math.sin(a), -math.degrees(a), 90), 0.062, 0.006, 14, 6)
    p.done()

    p = Piece("Billet")
    p.box("edge", at(0, 0, 0), (0.16, 0.06, 0.08), 0.012)
    p.done()
    p = Piece("BilletCopper")
    p.box("copper", at(0, 0, 0), (0.14, 0.05, 0.07), 0.012)
    p.done()
    p = Piece("BilletChip")
    p.box("green", at(0, 0, 0), (0.10, 0.02, 0.10), 0.003)
    p.box("shadow", at(0, 0.014, 0), (0.05, 0.012, 0.05), 0.002)
    p.done()
    p = Piece("BilletResin")
    p.lathe("shell", at(), [(0, -0.03), (0.05, -0.03), (0.055, 0), (0.05, 0.03), (0, 0.03)], 14)
    p.done()


def wreck():
    """An ore car that left the rails: four pieces that fit together, cut apart where they meet."""
    def tub(name, s):
        p = Piece(name)
        x0, x1 = 0.02 * s, 1.25 * s
        lo, hi = 0.42, 0.78
        for z in (-1, 1):
            c = [Vector((x0, 0.72, z * lo)), Vector((x1 * 0.80, 0.72, z * lo)), Vector((x1, 1.62, z * hi)), Vector((x0, 1.62, z * hi))]
            plate(p, "grinder", c, 0.03)
            for u in (0.15, 0.5, 0.85):
                p.box("grinder", aim(c[0].lerp(c[1], u) + Vector((0, 0, z * 0.05)), c[3].lerp(c[2], u) + Vector((0, 0, z * 0.05))), (0.05, 0.92, 0.09), 0.008)
        plate(p, "grinder", [Vector((x1 * 0.80, 0.72, -lo)), Vector((x1 * 0.80, 0.72, lo)), Vector((x1, 1.62, hi)), Vector((x1, 1.62, -hi))], 0.03)
        plate(p, "steel", [Vector((x0, 0.72, -lo)), Vector((x0, 0.72, lo)), Vector((x1 * 0.80, 0.72, lo)), Vector((x1 * 0.80, 0.72, -lo))], 0.03)
        p.pipe("grinder", [(x0, 1.63, -hi - 0.02), (x1 + 0.02 * s, 1.63, -hi - 0.02), (x1 + 0.02 * s, 1.63, hi + 0.02), (x0, 1.63, hi + 0.02)], 0.045, 0.12, 12)
        p.box("liner", at(0.6 * s, 1.2, 0.72, 0, 0), (0.42, 0.26, 0.05), 0.006)
        random.seed(3 if s > 0 else 8)
        for k in range(26):  # what is left of the load
            r = random.uniform(0.09, 0.19)
            where = at(random.uniform(0.15, 0.85) * s, 0.80 + random.uniform(0, 0.24), random.uniform(-0.36, 0.36), random.uniform(0, 360), random.uniform(0, 360))
            p.lathe("ore", where, [(0, -r), (r * 0.8, -r * 0.5), (r, r * 0.1), (r * 0.6, r * 0.7), (0, r * 0.8)], 7)
        p.done()
    tub("SkipLeft", -1)
    tub("SkipRight", 1)
    p = Piece("SkipFrame")
    for z in (-0.36, 0.36):
        p.box("frame", at(0, 0.58, z), (2.5, 0.16, 0.10), 0.012)
    for x in (-1.0, -0.35, 0.35, 1.0):
        p.box("frame", at(x, 0.58, 0), (0.10, 0.12, 0.70), 0.010)
    for s in (-1, 1):
        p.box("steel", at(s * 1.32, 0.58, 0), (0.12, 0.22, 0.34), 0.02)
        p.lathe("steel", at(s * 1.42, 0.58, 0, 0, 0, -90 * s), [(0, 0), (0.05, 0), (0.05, 0.06), (0.09, 0.08), (0.09, 0.12), (0, 0.13)], 20, 0.004)
    p.done()
    p = Piece("SkipAxle")
    p.tube("steel", (0, 0.30, -0.56), (0, 0.30, 0.56), 0.04, 14)
    for s in (-1, 1):
        p.lathe("steel", at(0, 0.30, s * 0.50, 0, 90 * s), [(0, -0.05), (0.27, -0.05), (0.30, -0.05), (0.30, -0.02), (0.26, 0.0), (0.26, 0.06), (0.20, 0.06), (0.10, 0.03), (0.08, 0.08), (0, 0.08)], 36, 0.004)
        p.box("frame", at(0, 0.38, s * 0.36), (0.22, 0.24, 0.12), 0.02)
    p.done()


# --- the way out -----------------------------------------------------------------------------

def way_out():
    """A great door that opens, and behind it the lock between the works and the crew."""
    wide, high = 8.0, 14.8
    p = Piece("EndWallOpen")
    p.slab("shadow", at(0, 0, -0.6), [(-20.3, -0.3), (-wide, -0.3), (-wide, high), (wide, high), (wide, -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.3, 0)
    for ix in range(-5, 5):
        for iy in range(8):
            x, y = ix * 4 + 2, iy * 4 + 2
            if (abs(x) < 8 and y < 15) or (y > 19 and abs(x) > 20 - (y + 2 - 19) * 0.75) or (y > 28 and abs(x) > 7):
                continue
            p.box("liner_dark", at(x, y, -0.35), (3.9, 3.9, 0.16), 0.03)
            p.box("liner_dark", at(x, y, -0.25), (0.14, 3.4, 0.14), 0.02)
    for x in (-18, -8.4, 8.4, 18):
        p.box("frame", at(x, 14, 0), (0.6, 28 if abs(x) < 10 else 21, 0.8), 0.05)
    p.box("frame", at(0, 15.6, 0.1), (17.6, 1.4, 1.2), 0.08)
    p.box("steel", at(0, 0.01, -0.55), (17.0, 0.06, 0.9), 0.01)
    p.done()
    p = Piece("BlastLeaf")  # one of two, 8 wide, meeting at x = 0; this one lies to +x
    p.box("accent", at(4.0, 7.4, -0.05), (7.96, 14.7, 0.4), 0.08)
    for k in range(4):
        p.box("accent", at(4.0, 1.9 + k * 3.6, 0.22), (7.3, 0.5, 0.3), 0.05)
    for x in (1.0, 4.0, 7.0):
        p.box("accent", at(x, 7.4, 0.2), (0.4, 14.2, 0.26), 0.05)
    p.box("steel", at(0.13, 7.4, 0.2), (0.24, 14.7, 0.3), 0.04)
    for k in range(9):
        p.box("line", at(0.13, 0.8 + k * 1.65, 0.36), (0.20, 0.7, 0.02), 0.004)
    for y in (3.7, 7.3, 10.9):
        p.lathe("steel", at(2.5, y, 0.24, 0, FACE), [(0, 0), (0.42, 0), (0.42, 0.10), (0.30, 0.16), (0.30, 0.22), (0, 0.24)], 28, 0.02)
        p.box("steel", at(1.3, y, 0.34), (2.3, 0.20, 0.12), 0.02)
    p.done()
    p = Piece("Lock")  # the lock between, 17 wide, 15 high, 10 long from z 0
    for s in (-1, 1):
        for k in range(4):
            z = 1.25 + k * 2.5
            for j in range(4):
                p.box("liner", at(s * 8.6, 1.95 + j * 3.75, z), (0.16, 3.6, 2.38), 0.05)
                p.box("liner_dark", at(s * 8.50, 1.95 + j * 3.75, z), (0.06, 2.2, 1.5), 0.02)
            p.box("ceramic", at(s * 8.45, 7.4, k * 2.5 + 2.5), (0.34, 14.8, 0.24), 0.05)
            p.box("strip", at(s * 8.27, 6.4, k * 2.5 + 2.5), (0.02, 10.0, 0.05), 0)
        p.box("shadow", at(s * 8.8, 7.4, 5.0), (0.1, 15.2, 10.2), 0)
        p.pipe("pipe", [(s * 8.1, 0.35, 0.2), (s * 8.1, 0.35, 9.8)], 0.12, 0, 18)
        p.pipe("pipe", [(s * 8.1, 0.65, 0.2), (s * 8.1, 0.65, 9.8)], 0.07, 0, 18)
    for k in range(4):
        z = 1.25 + k * 2.5
        for x in range(-4, 5):
            p.box("deck", at(x * 1.92, -0.05, z), (1.88, 0.10, 2.44), 0.01)
        for x in (-6, -2, 2, 6):
            p.box("liner", at(x, 14.9, z), (3.9, 0.16, 2.38), 0.05)
    p.box("shadow", at(0, -0.15, 5.0), (17.6, 0.1, 10.2), 0)
    p.box("shadow", at(0, 15.1, 5.0), (17.6, 0.1, 10.2), 0)
    for x in (-1.6, 1.6):
        p.box("line", at(x, 0.004, 5.0), (0.10, 0.008, 9.6), 0)
    p.done()
    p = Piece("LockEnd")  # the crew's side: pale, smooth, one doorway. Faces -z.
    p.slab("ceramic", at(0, 0, 0.0), [(-8.7, -0.1), (-1.45, -0.1), (-1.45, 2.75), (-1.05, 3.15), (1.05, 3.15), (1.45, 2.75), (1.45, -0.1), (8.7, -0.1), (8.7, 15.0), (-8.7, 15.0)], 0.3, 0.04)
    for s in (-1, 1):
        p.slab("ceramic", at(s * 4.95, 0, -0.20), [(-2.9, 0.25), (2.9, 0.25), (2.9, 4.3), (2.4, 4.8), (-2.4, 4.8), (-2.9, 4.3)], 0.10, 0.04)
        p.box("strip", at(s * 1.72, 1.7, -0.16), (0.05, 3.0, 0.02), 0)
        p.slab("ceramic", at(s * 4.3, 0, -0.20), [(-3.9, 5.3), (3.9, 5.3), (3.9, 14.2), (-3.9, 14.2)], 0.10, 0.04)
    p.box("strip", at(0, 3.45, -0.16), (3.4, 0.05, 0.02), 0)
    p.done()
    p = Piece("CrewDoor")  # one leaf, to +x of the middle
    p.slab("ceramic", at(0, 0, 0), [(0.01, 0.02), (1.42, 0.02), (1.42, 2.72), (1.03, 3.10), (0.01, 3.10)], 0.10, 0.02)
    p.box("shadow", at(0.52, 1.75, -0.052), (0.34, 1.1, 0.01), 0.003)
    p.box("steel", at(0.10, 1.05, -0.07), (0.05, 0.42, 0.05), 0.01)
    p.box("seam", at(0.015, 1.6, -0.055), (0.012, 2.6, 0.01), 0)
    p.done()


def shoot():
    """The thing nobody planted: two hands high, and green."""
    p = Piece("Shoot")
    p.pipe("sprout", [(0, 0, 0), (0.01, 0.10, 0.01), (-0.01, 0.22, 0.02), (0.02, 0.34, 0.03)], 0.006, 0.05, 6)
    for k in range(9):
        y, a, big = 0.08 + k * 0.032, k * 137.5, 0.11 - k * 0.006
        w = at(0.0, y, 0.015, a, 0, 0) @ at(0, 0, 0, 0, -35 - k * 3)
        p.slab("sprout", w, [(0, 0), (big * 0.22, big * 0.45), (big * 0.12, big * 0.85), (0, big * 1.15), (-big * 0.12, big * 0.85), (-big * 0.22, big * 0.45)], 0.002, 0)
    p.lathe("wet", at(0, -0.002, 0), [(0.34, 0), (0.24, 0.012), (0, 0.016)], 24)
    p.done()


if __name__ == "__main__":
    start()
    for make in (socket, plug, cell, panel, post, burner, canister, printer, coolant, drive, cradle, ramp, junk, parts, wreck, way_out, shoot):
        make()
    export(sys.argv[sys.argv.index("--") + 1])
