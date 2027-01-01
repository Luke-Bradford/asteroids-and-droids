"""The room round the three wheels: the inside of her hull, and what forty people's grandparents hung on it. wheels.py has the machines.

blender --background --factory-startup --python tools/blender/wheel_room.py -- <work.blend>
Drawn round the middle of the floor, x across the ship, y up, z aft. WheelRoom is what can be walked into, WheelFit what cannot be felt.

What it is for. Three wheels hold the ship's spare power. What reaches them is one bus of bare copper, a converter to each wheel, a
supply to each wheel's bearings that comes from the cells and nothing else, pumps that keep the pits empty of air, chilled water for the
bearings, and one switch. One person watched it. Every single thing on these walls is one of those, or was for that one person.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import shapes  # noqa: E402
import fit  # noqa: E402
from fit import DEEP, Raw, box, collar, hooks, cabinet, frame, grab_rail, hung_lamp, loom, mark, nut, plating, quilt, run, tray  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, flex, loft, pierced, pod, rounded, screws, shell, soften, up  # noqa: E402
from shapes import at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen  # noqa: E402
from wheels import H, HOLE, L, PIT, PITS, RIBS, SWITCH, W, WAY, ring_of  # noqa: E402

# Which pieces share a page, and how many dots across it is. What stands three times over is baked where the middle one stands.
PAGES = {
    "walls": (4096, ["WheelWalls"]),
    "floor": (4096, ["WheelFloor", "WheelStair"]),
    "over": (2048, ["WheelOver"]),
    "small": (4096, ["WheelFit"]),
    "machines": (4096, ["PitLid", "LidStop", "StopBar", "GreatWheel", "GreatSwitch", "SwitchArm"]),
}
AIR = "-7.4,-0.2,-10.1,7.4,9.6,10.1 0.6 512"  # the box of air whose light is worked out too, how far apart, and how carefully; build_skins.sh reads it
ENDS = [-7.0, -4.05, -0.55, 1.15, 4.05, 7.0]  # the frames of the two end walls
DOOR = (WAY, 1.10, 2.62)


def port():
    return at(-W + 0.30, 0, 0, 90)


def star():
    return at(W - 0.30, 0, 0, -90)


def fore():
    return at(0, 0, -L + 0.30, 0)


def aft():
    return at(0, 0, L - 0.30, 180)


def floor(p, f):
    p.box("shadow", at((0.30 + W) / 2, -0.20, 0), (W - 0.30, 0.04, L * 2), 0)
    pierced(p, "sole", up(0, -0.07, 0), [(-W, -L), (0.38, -L), (0.38, L), (-W, L)], [ring_of(PIT + 0.02, x, -z) for x, z in PITS], 0.14, 0.006)
    # Plates a man could lift between two, screwed down, and not one of them cut twice alike where it meets the wall.
    zs = [-L, -7.6, -5.2, -2.8, -0.4, 2.0, 4.4, 6.8, L]
    for a, b in zip(zs, zs[1:]):
        for x0, x1 in ((0.40, 2.62), (2.62, 4.84), (4.84, W)):
            pierced(p, "tread", up((x0 + x1) / 2, -0.07, (a + b) / 2), rounded(x1 - x0 - 0.006, b - a - 0.006, 0.02, 2), [], 0.14, 0.004)
            for i in range(4):
                for z in (a + 0.06, b - 0.06):
                    q = at(x0 + 0.07 + i * (x1 - x0 - 0.14) / 3, 0.0, z)
                    f.lathe("shadow", q, [(0.017, 0.0008), (0, 0.0008)], 12)
                    f.lathe("steel", q, [(0.013, 0.001), (0.011, 0.0022), (0.005, 0.0022), (0.004, 0.001), (0, 0.001)], 10)
        f.lathe("frame", at(3.73, 0.0, (a + b) / 2), [(0.055, 0.0005), (0.055, 0.002), (0.040, 0.003), (0.036, 0.0008), (0, 0.0008)], 24)  # where a lifting ring screws in
    for x, z in PITS:  # the seat each lid stands on, and the pit's own wall
        p.lathe("steel", at(x, 0, z), [(PIT, -0.10), (PIT + 0.30, -0.10), (PIT + 0.30, 0.035), (PIT + 0.27, 0.055), (PIT + 0.02, 0.055), (PIT, 0.04), (PIT, -0.10)], 80)
        p.lathe("primer", at(x, 0, z), [(PIT + 0.02, -0.02), (PIT + 0.02, -1.5), (0, -1.5)], 56)
        for k in range(36):
            a = (k + 0.5) * math.tau / 36
            c = at(x + (PIT + 0.17) * math.cos(a), 0.055, z + (PIT + 0.17) * math.sin(a), k * 37)
            f.lathe("steel", c, [(0.040, 0), (0.040, 0.006), (0.027, 0.006), (0.027, 0.024), (0.022, 0.029), (0, 0.029)], 6)
    # What runs off the floor goes to a gutter at the foot of the wall, and there it stays.
    for q, long in ((port(), L * 2), (star(), L * 2)):
        loft(p, "frame", q @ at(-long / 2, 0.05, -0.02, 90), [(0.05, 0.10, 0.008, 0.0), (0.05, 0.10, 0.008, long)], n=2)


def walls(p, f):
    for q, stops, long in ((port(), [-z for z in reversed(RIBS)], L), (star(), RIBS, L), (fore(), ENDS, W), (aft(), [-x for x in reversed(ENDS)], W)):
        behind = q.translation.z > 5
        for x in stops:
            clear = behind and DOOR[0] * -1 - 5.6 < x < DOOR[0] * -1 + 1.4 and x > -6  # the leaf slides there
            frame(p, q @ at(0, 0, -0.10 if clear else 0), x, H)
        p.box("primer", q @ at(0, H / 2, -DEEP - 0.06), (long * 2, H + 0.3, 0.05), 0) if not behind else None
        if behind:
            a, b = -DOOR[0] - DOOR[1], -DOOR[0] + DOOR[1]
            for x0, x1, y0 in ((-W, a, -0.15), (a, b, DOOR[2]), (b, W, -0.15)):
                p.box("primer", q @ at((x0 + x1) / 2, (y0 + H + 0.15) / 2, -DEEP - 0.06), (x1 - x0, H + 0.15 - y0, 0.05), 0)
        for a, b in zip([-long, *stops], [*stops, long]):
            for y0, y1 in ((0.0, 2.62), (2.62, H)):
                if behind and a - 0.1 < -DOOR[0] < b + 0.1 and y0 == 0:
                    for x0, x1 in ((a, -DOOR[0] - DOOR[1]), (-DOOR[0] + DOOR[1], b)):
                        plating(p, q, x0 + 0.02, x1, y0, y1)
                    continue
                plating(p, q, a + 0.02, b - 0.02, y0, y1)


def bays(p, f):
    """Bay by bay, what hangs there and why."""
    q = port()
    middle = {k: -(a + b) / 2 for k, (a, b) in enumerate(zip(RIBS, RIBS[1:]))}
    wide = {k: b - a for k, (a, b) in enumerate(zip(RIBS, RIBS[1:]))}
    # Three converters, one by its wheel, each fed from the bus over it; and the small cupboard that floats the bearings.
    for n, (k, side) in enumerate(((0, 0.55), (2, 0.35), (4, 0.62))):
        x = middle[k] + side
        cabinet(p, q @ at(x, 0, -DEEP + 0.05), 1.24, 2.05, 0.50, 40 + n, lamp=("lamp_dead", "lamp_green") if n != 1 else ("lamp_dead",), leaf=2, meters=2)
        mark(f, q @ at(x - 0.31, 2.02, 0.205), f"conv{n + 1}", 0.105)
        mark(f, q @ at(x + 0.31, 1.02, 0.200), "isolate", 0.13)
        for i in range(3):  # from each bar of the bus, down through the top
            y = 3.02 + i * 0.17
            p.pipe("rubber", [q @ Vector(v) for v in ((x - 0.3 + i * 0.3, y - 0.03, 0.17), (x - 0.3 + i * 0.3, 2.62, 0.17), (x - 0.3 + i * 0.3, 2.45, 0.05), (x - 0.3 + i * 0.3, 2.10, 0.0))], 0.034, 0.14, 12)
            f.lathe("steel", q @ at(x - 0.3 + i * 0.3, 2.16, 0.0), [(0, 0), (0.058, 0), (0.058, 0.03), (0.046, 0.045), (0.046, 0.08), (0.036, 0.09)], 14)
        c = middle[k] - (0.72 if n != 1 else 0.86)
        cabinet(p, q @ at(c, 0.72, -DEEP + 0.05), 0.62, 0.92, 0.36, 50 + n, "skin_white", False, ("lamp_green",) if n != 1 else ("lamp_red",))
        mark(f, q @ at(c, 1.42, 0.067), f"bear{n + 1}", 0.10)
        loom(f, [q @ Vector(v) for v in ((c, 1.75, -0.12), (c + 0.02, 2.2, -0.16), (c - 0.05, 2.75, -0.14), (c - 0.02, 3.72, -0.06))], 9, 60 + n, 0.040)
        loom(f, [q @ Vector(v) for v in ((c + 0.08, 0.80, -0.12), (c + 0.10, 0.45, -0.10), (c + 0.04, 0.22, 0.0), (c + 0.02, 0.10, 0.10), (c + 0.02, -0.06, 0.13))], 5, 63 + n, 0.028)
        collar(f, q @ Vector((c + 0.02, 0.0, 0.13)), (0, 1, 0), 0.040)
    mark(f, q @ at(middle[4] - 0.72, 1.30, 0.067), "note_kick", 0.10, 3)
    mark(f, q @ at(middle[4] - 0.66, 0.90, 0.067), "kick", 0.17)
    # Between them. The first has lost half its blanket, and shows what a ship is.
    quilt(f, q, middle[1], 1.45, 2.20, 2.2, 3, fallen=("tl", 0.95))
    quilt(f, q, middle[3], 1.80, 2.18, 1.45, 4)
    cabinet(p, q @ at(middle[5] + 0.62, 0, -DEEP + 0.05), 1.02, 1.62, 0.44, 57, "skin_pale", True, ("lamp_green", "lamp_dead"), meters=3)
    mark(f, q @ at(middle[5] + 0.62, 1.60, 0.145), "vac", 0.10)
    quilt(f, q, middle[5] - 0.72, 1.55, 1.12, 2.0, 6)
    quilt(f, q, middle[0] - 1.1, 2.25, 0.9, 0.62, 7)
    # Over the bus: quilts, tied from frame to frame, and one bay where they were needed for something else.
    for k in range(6):
        w = wide[k] - 0.28
        for y, h, s in ((4.72, 1.45, 10), (6.28, 1.52, 20)):
            if (k, s) in ((1, 10), (4, 20), (0, 20), (3, 20), (5, 10)):
                continue
            tall = 2.95 if (k, s) == (2, 10) else h  # one long one, floor of the tray to the beam
            if (k, s) != (2, 20):
                quilt(f, q, middle[k], y + (tall - h) / 2, w, tall, s + k, tie=0.30 + 0.06 * (k % 3), fallen=("br", 0.35) if (k, s) == (3, 10) else None)
    # The bus, and what it stands on.
    for k in range(3):
        y, out = 3.02 + k * 0.17, -W + 0.46
        bar(p, "copper", at(out, y, 0.17), (0.022, 0.11, L * 2 - 1.26), 0.006)
        bar(p, "copper", at(out + 0.036, y, 0.17), (0.022, 0.11, L * 2 - 1.26), 0.006)
        for z in (-6.6, -2.1, 2.0, 6.9):  # it came aboard in lengths no longer than a hatch lets by: lapped, and bolted through
            p.box("copper", at(out + 0.020, y, z + k * 0.05), (0.100, 0.118, 0.26), 0.006)
            for s in (-1, 1):
                for t in (-1, 1):
                    bolt_head(p, at(out + 0.070, y + s * 0.030, z + k * 0.05 + t * 0.080, 90), 0.017, "steel", 6)
        end = SWITCH + (k - 1) * 0.36 + 0.10
        bar(p, "copper", at((end - W + 0.76) / 2, y, -L + 0.46), (end + W - 0.76, 0.13, 0.05), 0.012)
        p.pipe("copper", [(out, y, -L + 0.86), (out, y, -L + 0.46), (-W + 0.86, y, -L + 0.46)], 0.040, 0.20, 14)
        for e in (at(out, y, -L + 0.83), at(-W + 0.83, y, -L + 0.46, 90)):
            pod(p, "steel", e @ at(0, 0, -0.07), (0.10, 0.15, 0.14), 0.02, 0.015, 0.004, 3, 3)
    for z in RIBS:
        loft(p, "ceramic", at(-W + 0.28, 3.19, z, 90), [(0.16, 0.60, 0.03, 0.0), (0.16, 0.60, 0.03, 0.045), (0.10, 0.54, 0.03, 0.055), (0.10, 0.54, 0.03, 0.12)], n=3)
        for k in range(3):
            loft(p, "ceramic", at(-W + 0.38, 3.02 + k * 0.17, z, 90), [(0.08, 0.10, 0.02, 0.0), (0.12, 0.145, 0.02, 0.012), (0.12, 0.145, 0.02, 0.022), (0.08, 0.10, 0.02, 0.034), (0.08, 0.10, 0.02, 0.05)], n=3)
    for x in (-5.2, -1.5, 1.35):
        loft(p, "ceramic", at(x, 3.19, -L + 0.28), [(0.16, 0.60, 0.03, 0.0), (0.16, 0.60, 0.03, 0.045), (0.10, 0.54, 0.03, 0.055), (0.10, 0.54, 0.03, 0.12)], n=3)
    mark(f, q @ at(middle[3] - 0.3, 2.80, -DEEP + 0.05), "bus", 0.20)
    # Two wires as thick as a wrist to every wheel and one back, along the floor under a ramp a trolley can cross.
    for x, z in PITS:
        for k in range(3):
            o, y = (k - 1) * 0.24, 3.02 + k * 0.17
            p.box("steel", at(-W + 0.505, y, z + o), (0.05, 0.12, 0.09), 0.008)
            flex(p, [(-W + 0.53, y, z + o), (-W + 0.66, y - 0.12, z + o), (-W + 0.70, 1.7, z + o * 0.8), (-W + 0.74, 0.62, z + o * 0.7), (-W + 1.10, 0.16, z + o * 0.8), (x - PIT - 0.10, 0.14, z + o * 0.8), (x - PIT + 0.10, 0.24, z + o * 0.8)], 0.046, "rubber", False, "steel", 14)
        for y in (0.85, 1.75):  # held off the wall
            p.box("steel", at(-W + 0.72, y, z), (0.02, 0.05, 0.62), 0.004)
            for s in (-1, 1):
                p.tube("steel", (-W + 0.72, y, z + s * 0.29), (-W + 0.055, y, z + s * 0.29), 0.012, 8)
                p.box("steel", at(-W + 0.062, y, z + s * 0.29), (0.012, 0.13, 0.09), 0.004)  # a foot to each arm, and two screws in it
                for t in (-1, 1):
                    bolt_head(p, at(-W + 0.068, y + t * 0.045, z + s * 0.29, 90), 0.011, "steel", 6)
            for k in range(3):  # and a half hoop over each cable
                o = (k - 1) * 0.24 * (0.8 if y > 1 else 0.7)
                p.pipe("steel", [(-W + 0.72, y, z + o - 0.062), (-W + 0.80, y, z + o - 0.056), (-W + 0.80, y, z + o + 0.056), (-W + 0.72, y, z + o + 0.062)], 0.007, 0.045, 8)
    # Everything thin goes along the ladder over the bus.
    tray(f, (-W + 0.52, 3.72, L - 0.7), (-W + 0.52, 3.72, -L + 0.7), 0.40, 9, 14, [L - 0.7 - z for z in RIBS], out=(1, 0, 0), mat="alu")
    # Chilled water: in along the wall at the height of a knee, and out over it.
    for y, name, z in ((0.40, "cold_in", 1.55), (0.60, "cold_out", 1.45)):
        for a, b in ((-9.4, -7.05), (-5.55, -0.95), (0.55, 5.15), (6.65, 9.4)):
            if y < 0.5 or a > 0 or a < -9:
                run(f, [(-W - 0.05, y, a), (-W + 0.36, y, a), (-W + 0.36, y, b), (-W - 0.05, y, b)], 0.040, "lagging", 1.3, [((-W + 0.36, y, z0), (0, 0, 1), (-0.30, 0, 0)) for z0 in (a + 0.3, b - 0.3)])
                for z0 in (a, b):
                    collar(f, (-W - 0.055, y, z0), (1, 0, 0), 0.040)
        mark(f, q @ at(-z, y, 0.102), name, 0.05)

    # The other side. Here the stair comes down, and here the watch walked.
    q = star()
    for k in range(6):
        m, w = (RIBS[k] + RIBS[k + 1]) / 2, RIBS[k + 1] - RIBS[k] - 0.28
        for y, h, s in ((1.70, 1.92, 30), (3.72, 1.92, 40), (5.80, 2.05, 50)):
            if (k, s) in ((0, 30), (2, 30), (1, 50), (5, 30), (0, 50), (2, 40), (4, 30), (3, 50), (5, 40)):
                continue
            quilt(f, q, m, y, w, h, s + k, fallen=("tr", 0.7) if (k, s) == (1, 40) else None, tie=0.30 + 0.05 * ((k + s // 10) % 3))
    m = (RIBS[0] + RIBS[1]) / 2
    cabinet(p, q @ at(m + 0.95, 0, -DEEP + 0.05), 1.10, 1.95, 0.34, 71, "skin_white", True, ("lamp_green",))
    mark(f, q @ at(m + 0.95, 1.92, 0.048), "light", 0.10)
    m = (RIBS[2] + RIBS[3]) / 2
    # Air: a screen as big as a door that somebody was to clean every month.
    bezel(p, "skin_pale", q @ at(m - 0.5, 1.35, -0.16), (1.55, 1.95, 0.05), (1.38, 1.78, 0.03), 0.10, 0.012, n=3)
    p.box("shadow", q @ at(m - 0.5, 1.35, -0.15), (1.40, 1.80, 0.01), 0)
    for k in range(34):
        p.box("alu", q @ at(m - 0.5, 0.50 + k * 0.0515, -0.105, 0, 38), (1.38, 0.040, 0.0025), 0)
    mark(f, q @ at(m + 0.62, 1.95, -0.30), "air", 0.12)
    box(f, q @ at(m + 0.66, 1.42, -DEEP + 0.045), 0.24, 0.34, 0.14, "skin_white", 2, 3, "lamp_dead")
    for k, z in enumerate((-7.4, -4.4, -1.2)):
        grab_rail(f, q @ at(z, 1.12, 0.012), 1.5)
    mark(f, q @ at(-4.5, 1.62, 0.02), "note_quiet", 0.11, -1.5)
    # The fore end: the switch stands here, and the one seat.
    q = fore()
    m = (ENDS[0] + ENDS[1]) / 2
    for y, h, s in ((1.55, 2.0, 80), (5.10, 3.0, 81)):
        quilt(f, q, m, y, 2.62, h, s)
    m = (ENDS[1] + ENDS[2]) / 2
    cabinet(p, q @ at(m - 0.75, 0, -DEEP + 0.05), 1.30, 2.05, 0.42, 73, "skin_pale", True, ("lamp_dead", "lamp_green", "lamp_dead"), 2, meters=2)
    cabinet(p, q @ at(m + 0.72, 0, -DEEP + 0.05), 1.10, 2.05, 0.42, 74, "skin_pale", True, None, 1, 22.0)
    for y, h, s in ((4.60, 1.9, 83),):
        quilt(f, q, m, y, 3.15, h, s, fallen=("bl", 0.5))
    mark(f, q @ at((ENDS[2] + ENDS[3]) / 2, 1.70, -DEEP + 0.047), "routine", 0.34)
    quilt(f, q, (ENDS[4] + ENDS[5]) / 2, 3.60, 2.62, 1.7, 87, tie=0.42)
    mark(f, q @ at((ENDS[3] + ENDS[4]) / 2, 5.27, -DEEP + 0.047), "store", 0.235)
    loom(f, [(SWITCH - 1.15, 6.2, -L + 0.45), (SWITCH - 1.12, 5.0, -L + 0.40), (SWITCH - 1.15, 3.7, -L + 0.42), (SWITCH - 1.12, 2.3, -L + 0.42), (SWITCH - 1.10, 1.85, -9.45), (SWITCH - 0.98, 1.66, -9.24), (SWITCH - 0.76, 1.62, -9.18)], 14, 90, 0.055)
    collar(f, (SWITCH - 0.815, 1.62, -9.18), (-1, 0, 0), 0.075)
    hooks(f, q @ at((ENDS[2] + ENDS[3]) / 2, 1.20, -DEEP + 0.045), 4, 0.80)
    # A seat let down out of the wall, worn through at the front; over it nine strokes with a nail; and a shelf for the book.
    seat = at(5.35, 0, -L + 0.30)
    shell(p, "skin_white", seat @ at(0.05, 1.25, -0.10), (1.75, 2.05, 0.05), 0.05, 0.012)
    edge = [(x, y) for x in (-0.835, 0.835) for y in (-0.98, -0.64, -0.32, 0.0, 0.32, 0.64, 0.98)] + [(x, y) for x in (-0.50, -0.17, 0.17, 0.50) for y in (-0.98, 0.98)]
    screws(p, seat @ at(0.05, 1.25, -0.0745), edge, 0.009)
    pod(p, "skin_pale", seat @ at(0, 0.60, -0.07), (0.62, 0.30, 0.07), 0.05, 0.03, 0.01, 4, 3)
    pod(p, "cloth", seat @ up(0, 0.50, 0.24), (0.52, 0.44, 0.09), 0.08, 0.04, 0.01, 5, 4)
    p.box("steel", seat @ at(0, 0.485, 0.24), (0.50, 0.03, 0.42), 0.008)
    for s in (-1, 1):
        p.tube("steel", tuple(seat @ Vector((s * 0.20, 0.47, 0.40))), tuple(seat @ Vector((s * 0.20, 0.27, -0.070))), 0.016, 10)
        p.box("steel", seat @ at(s * 0.20, 0.27, -0.072), (0.07, 0.15, 0.010), 0.004)
        for t in (-1, 1):
            bolt_head(p, seat @ at(s * 0.20, 0.27 + t * 0.052, -0.067), 0.012, "steel", 6)
    mark(f, seat @ at(0.02, 1.62, -0.074), "tally", 0.17)
    mark(f, seat @ at(-0.52, 2.02, -0.074), "magnet", 0.20)
    p.box("alu", seat @ at(0.62, 1.10, 0.02), (0.40, 0.012, 0.20), 0.003)
    p.box("alu", seat @ at(0.62, 1.125, 0.117), (0.40, 0.05, 0.006), 0.002)
    p.box("cloth", seat @ at(0.60, 1.128, 0.015, 7), (0.21, 0.036, 0.15), 0.004)
    # The way aft, and beside it nothing, for its door slides there.
    q = aft()
    for y, h, s in ((4.35, 1.9, 91), (6.35, 1.4, 92)):
        for k in ((0, 1, 3) if s == 91 else (2, 4)):
            a, b = -ENDS[5 - k], -ENDS[4 - k]
            quilt(f, q, (a + b) / 2, y, b - a - 0.26, h, s * 3 + k)
    x = -(ENDS[4] + ENDS[5]) / 2
    for k in range(3):  # bottles, for a fire that water would make worse
        c = q @ at(x + 0.62 - k * 0.36, 0.04, -0.14)
        p.lathe("tag_red", c, [(0, 0), (0.12, 0.0), (0.145, 0.03), (0.145, 1.20), (0.13, 1.30), (0.09, 1.37), (0.05, 1.40), (0, 1.40)], 28)
        p.lathe("steel", c @ at(0, 1.40, 0), [(0.034, 0), (0.034, 0.09), (0.05, 0.10), (0.05, 0.13), (0, 0.13)], 14)
        p.pipe("steel", [c @ Vector(v) for v in ((0, 1.49, 0), (0, 1.49, 0.09), (0.10, 1.62, 0.09))], 0.010, 0.04, 8)
    for y in (0.42, 1.02):
        p.box("strap", q @ at(x + 0.26, y, 0.015), (1.12, 0.05, 0.008), 0.001)
        p.box("steel", q @ at(x + 0.26, y, -0.315), (1.12, 0.05, 0.030), 0.003)  # what they lean on behind
        p.box("steel", q @ at(x - 0.16, y, 0.022), (0.060, 0.066, 0.008), 0.002)  # its buckle
        for s in (-1, 1):  # and each strap goes from post to post, under a flat with a bolt through it
            p.box("steel", q @ at(x + 0.26 + s * 0.550, y, 0.022), (0.036, 0.062, 0.006), 0.0015)
            nut(p, q @ at(x + 0.26 + s * 0.550, y, 0.025, 0, FACE), 0.010)
            p.box("frame", q @ at(x + 0.26 + s * 0.550, y, -0.185), (0.030, 0.040, 0.350), 0.003)  # an arm off the wall
    for s in (-1, 1):
        p.box("frame", q @ at(x + 0.26 + s * 0.550, 0.60, -0.010), (0.050, 1.20, 0.040), 0.004)
        p.box("frame", q @ at(x + 0.26 + s * 0.550, 0.006, -0.010), (0.110, 0.012, 0.110), 0.002)
        for k in (-1, 1):
            nut(p, q @ at(x + 0.26 + s * 0.550 + k * 0.038, 0.012, 0.025), 0.008)
    mark(f, q @ at(x - 0.62, 1.55, -DEEP + 0.047), "smoke", 0.26)
    # Every other frame has a socket for a lamp or a drill, its wire in a pipe down the flange from the ladder or the deck.
    for q, stops, top, z in ((port(), [-z for z in RIBS[1:6:2]], 3.6, 0.0), (star(), RIBS[2:7:2], H - 0.7, 0.0), (fore(), ENDS[1:5:3], H - 0.7, 0.0)):
        for k, x in enumerate(stops):
            w = q @ at(x + 0.055, 0, 0.012)
            box(f, w @ at(0, 1.32), 0.085, 0.13, 0.055, "skin_white", 0, 7 + k, "lamp_green" if k == 1 else None)
            f.pipe("pipe", [w @ Vector(v) for v in ((0, 1.38, 0.022), (0, 1.60, 0.014), (0, top, 0.014))], 0.0095, 0.06, 10)
            for y in [1.75 + 0.62 * j for j in range(int((top - 1.9) / 0.62) + 1)]:
                f.box("steel", w @ at(0, y, 0.012), (0.052, 0.016, 0.026), 0.003)
                nut(f, w @ at(0.020, y, 0.002, 0, FACE), 0.004)
    # Which frame is which.
    for z, n in zip(RIBS, (142, 145, 147, 149, 151, 153, 155)):
        for o, s in ((port(), -1), (star(), 1)):
            mark(f, o @ at(s * z, 2.42, 0.0125), f"fr{n}", 0.05, 90)


def lining(p, w, wide, high, seed):
    """Sheets on battens round the hole in the deck, from `w`, the middle of its foot: dark, so that whoever comes up is not dazzled. Each is held by
    screws near its edges, with a gap to the next for the ship to work in."""
    p.box("crew_slate", w @ at(0, high / 2, -0.008), (wide, high, 0.104), 0.004, "crew_slate")
    n, y1 = max(2, round(wide / 1.27)), 0.50
    for k in range(n):
        a, b = -wide / 2 + wide * k / n + 0.004, -wide / 2 + wide * (k + 1) / n - 0.004
        for c, d, mat in ((0.004, y1 - 0.004, "crew_slate"), (y1 + 0.004, high - 0.004, "crew_slate")):
            shell(p, mat, w @ at((a + b) / 2, (c + d) / 2, 0.052), (b - a, d - c, 0.016), 0.010, 0.002)
            for i in range(4):
                for y in (c + 0.030, d - 0.030):
                    if (seed * 5 + k * 11 + i * 3 + round(y * 10)) % 17:  # one is lost here and there
                        s = w @ at(a + 0.035 + (b - a - 0.07) * i / 3, y, 0.060, 0, FACE)
                        p.lathe("steel", s, [(0.0100, 0), (0.0090, 0.0030), (0, 0.0034)], 9)


def overhead(p, f):
    x0, x1, z0, z1 = HOLE
    pierced(p, "primer", up(0, H + 0.06, 0), [(-W, -L), (W, -L), (W, L), (-W, L)], [[(x0 - 0.05, -z1 - 0.05), (x1 + 0.05, -z1 - 0.05), (x1 + 0.05, -z0 + 0.05), (x0 - 0.05, -z0 + 0.05)]], 0.12, 0.004)
    under = at(0, H + 0.0, 0, 0, FACE)  # the underside of the deck above, stiffened like the hull: its y runs to z
    for a, b in zip([-L, *RIBS], [*RIBS, L]):
        if b - a > 0.3:
            plating(p, under, -W + 0.1, (x0 - 0.15) if a < z1 and b > z0 else W - 0.1, a + 0.05, b - 0.05, z=0.03)
    for z in RIBS[1:-1]:  # deep beams, their webs cut for the pipes to go through
        wide = (-W + 0.3, x0 - 0.16) if z0 - 0.3 < z < z1 + 0.3 else (-W + 0.3, W - 0.3)
        n = int((wide[1] - wide[0] - 0.8) / 0.62)
        cut = [[(wide[0] + 0.7 + k * 0.62 + a, H - 0.29 + b) for a, b in rounded(0.36, 0.22, 0.108, 4)] for k in range(n)]
        pierced(p, "frame", at(0, 0, z), [(wide[0], H - 0.56), (wide[1], H - 0.56), (wide[1], H), (wide[0], H)], cut, 0.028, 0.004)
        p.box("frame", at(sum(wide) / 2, H - 0.572, z), (wide[1] - wide[0], 0.026, 0.24), 0.005)
    # Light: one length to a beam, over the wheels and over the aisle. A hundred years on, five of nine still burn.
    for k, (x, z, lit) in enumerate(((-4.6, -5.75, True), (-1.3, -5.75, True), (-4.6, -3.2, False), (-1.3, 0.3, True), (-4.6, 0.3, False), (-1.3, 2.85, False), (-4.6, 6.35, True), (-1.3, 6.35, False), (3.9, -3.2, True), (3.9, -5.75, False))):
        hung_lamp(f, at(x, H - 0.61, z + 0.16), 1.9, lit)
    # One short lamp on the wall under the stair, or nobody could have fetched anything out from there.
    hung_lamp(f, at(W - 0.62, 2.55, 5.55, 90), 0.8)
    for z in (5.30, 5.80):
        f.tube("frame", (W - 0.62, 2.57, z), (W - 0.02, 2.57, z), 0.014, 10)
    # The hole's own lining, up to the garden's floor. On the one side it stops short, for the floor runs back over it.
    for x, z, turn, w, h in ((x1 + 0.06, (z0 + z1) / 2, -90, z1 - z0 + 0.24, 1.22), ((x0 + x1) / 2, z0 - 0.06, 0, x1 - x0, 1.22), ((x0 + x1) / 2, z1 + 0.06, 180, x1 - x0, 1.22), (x0 - 0.06, (z0 + z1) / 2, 90, z1 - z0 + 0.24, 0.90)):
        lining(p, at(x, H - 0.02, z, turn), w, h, round(x * 10 + z))
        lamp = at(x, H + 0.13, z, turn) @ at(0, 0, 0.060)  # a tube in a trough of folded sheet, open in front, a cap on either end, and the wire of it into the wall
        long = w - 0.6
        p.box("strip", lamp @ at(0, 0, 0.022), (long - 0.012, 0.024, 0.016), 0.003)
        p.box("crew_slate", lamp @ at(0, 0, 0.004), (long + 0.05, 0.078, 0.008), 0.001, "crew_slate")
        for e in (-1, 1):
            p.box("crew_slate", lamp @ at(0, e * 0.036, 0.021), (long + 0.05, 0.004, 0.034), 0.001, "crew_slate")
            shell(p, "crew_slate", lamp @ at(e * (long / 2 + 0.045), 0, 0.024), (0.100, 0.088, 0.048), 0.008, 0.003)
            for u in (-0.028, 0.028):
                p.lathe("steel", lamp @ at(e * (long / 2 + 0.045), u, 0.048, 0, FACE), [(0.0065, 0.0), (0.0055, 0.0028), (0, 0.0028)], 7)
        for k in range(1, n := max(2, round(long / 0.62))):  # and clips over it
            p.box("alu", lamp @ at(-long / 2 + long * k / n, 0, 0.0365), (0.020, 0.084, 0.0040), 0, "alu")
    # What is said on it: which frame of the ship this is, on the side one has by one's hand going down; and to whoever comes up under the leaf, to look.
    side = at(x1 + 0.06, H, 0, -90)
    for z, name in ((z0 + 1.05, "fr149"), (z0 + 2.05, "fr150"), (z0 + 4.05, "fr152")):
        mark(p, side @ at(z, 0.86, 0.061), name, 0.085)
    mark(p, side @ at(z1 - 0.62, 0.80, 0.061), "stand", 0.26)
    for z, y, high, turn in ((z0 + 0.6, 0.30, 0.20, 4), (z0 + 1.9, 0.33, 0.24, -8), (z0 + 3.3, 0.27, 0.22, 170), (z1 - 0.5, 0.32, 0.24, 12)):
        mark(p, side @ at(z, y, 0.0615), "kick", high, turn)
    for z, y, high, turn in ((-(z0 + 1.2), 0.32, 0.22, 175), (-(z0 + 3.0), 0.28, 0.25, 6)):
        mark(p, at(x0 - 0.06, H, 0, 90) @ at(z, y, 0.0615), "kick", high, turn)
    for x, y, high, turn in ((x0 + 0.5, 0.33, 0.24, -6), (x0 + 1.5, 0.30, 0.20, 8)):
        mark(p, at(0, H, z0 - 0.06) @ at(x, y, 0.0615), "kick", high, turn)
    # The edge that the leaf comes home to, striped; and a bar to take hold of by the topmost step.
    for k in range(2):
        mark(p, side @ at(z0 + 1.25 + 2.5 * k, 1.13, 0.0612), "bars", 0.075)
    w = side @ at(z1 - 0.16, 0.62, 0.06)
    p.pipe("steel", [w @ Vector(v) for v in ((0, -0.30, 0), (0, -0.30, 0.075), (0, 0.30, 0.075), (0, 0.30, 0))], 0.0135, 0.04, 10)
    for y in (-0.30, 0.30):
        p.lathe("steel", w @ at(0, y, 0, 0, FACE), [(0.032, 0), (0.032, 0.006), (0.0145, 0.010)], 14)
    # Air: one round trunk, its joints clamped, a mouth over the watch.
    y = H - 0.98
    p.lathe("alu", at(2.35, y, 0, 0, FACE), [(0.27, -L - 0.05), (0.27, L + 0.05)], 40)
    for s in (-1, 1):  # through her end walls, each with a ring bolted round it
        c = at(2.35, y, s * (L + 0.055), 0, -s * FACE)
        f.lathe("alu", c, [(0.40, -0.02), (0.40, 0.012), (0.29, 0.012), (0.285, 0.05), (0.27, 0.055)], 40)
        for k in range(12):
            nut(f, c @ at(0, 0, 0, k * 30) @ at(0.345, 0.012, 0), 0.008)
    for z in [-8.7 + k * 1.9 for k in range(10)]:
        f.lathe("alu", at(2.35, y, z, 0, FACE), [(0.27, -0.05), (0.292, -0.045), (0.292, -0.012), (0.283, -0.008), (0.283, 0.008), (0.292, 0.012), (0.292, 0.045), (0.27, 0.05)], 40)
        f.box("steel", at(2.35 + 0.30, y - 0.02, z), (0.03, 0.05, 0.05), 0.005)
    for z in RIBS[1:-1]:
        for s in (-1, 1):
            f.tube("steel", (2.35 + s * 0.275, y, z), (2.35 + s * 0.275, H - 0.56, z), 0.007, 8)
        f.lathe("steel", at(2.35, y, z, 0, FACE), [(0.27, -0.018), (0.276, -0.018), (0.276, 0.018), (0.27, 0.018)], 40)
    for z in (-7.2, 1.6):
        loft(p, "alu", up(2.35, y - 0.46, z), [(0.62, 0.40, 0.03, 0.0), (0.62, 0.40, 0.03, 0.03), (0.40, 0.30, 0.10, 0.24)], n=5)
        for k in range(7):
            f.box("alu", at(2.35, y - 0.455, z - 0.165 + k * 0.055, 0, 40), (0.58, 0.003, 0.05), 0)
    tray(f, (3.75, H - 1.02, L - 1.0), (3.75, H - 1.02, -L + 0.9), 0.46, 12, 15, [0.6 + k * 2.6 for k in range(7)], out=(1, 0, 0), mat="alu")
    loom(f, [(3.7, H - 0.98, -L + 1.0), (3.6, H - 1.05, -L + 0.62), (3.3, H - 1.5, -L + 0.42), (2.0, H - 1.55, -L + 0.42), (SWITCH - 1.15, 6.2, -L + 0.45)], 12, 13, 0.055)
    for x, r, name in ((-6.75, 0.055, "lagging"), (4.35, 0.055, "lagging"), (4.52, 0.030, "steel")):
        run(f, [(x, H - 0.70, -L + 0.3), (x, H - 0.70, L - 0.3)] if x < 0 else [(x, H - 0.70, -L + 0.3), (x, H - 0.70, 3.5), (x, H + 0.1, 3.5)], r, name, 2.2, [((x, H - 0.70, z), (0, 0, 1), (0, 0.13, 0)) for z in RIBS[1:4]])
    # Pipes go in families, bent round whatever stands in the way.
    for k, (x, r, m) in enumerate(((0.0, 0.045, "lagging"), (0.13, 0.030, "steel"), (0.22, 0.024, "pipe"), (0.30, 0.016, "copper"))):
        z = RIBS[1] + 0.55 + x
        run(f, [(-6.75, H - 0.70, z), (-W + 0.16, H - 1.0, z), (-W + 0.16, 4.35, z), (-W + 0.16, 4.10, z + 0.35), (-W + 0.16, 2.72, z + 0.35), (-W + 0.16, 2.72, z + 1.05), (-W + 0.16, 0.9, z + 1.05)][:6 if k > 1 else 7] + [(-W - 0.05, 2.72 if k > 1 else 0.9, z + (0.35 if k > 1 else 1.05))], r, m, 1.4, [((-W + 0.16, 5.4, z), (0, 1, 0), (-0.14, 0, 0))])
        z = RIBS[1] - 1.35 + x
        run(f, [(4.35 - x, H - 0.75, z), (W - 0.16 - x * 0.2, H - 0.95, z), (W - 0.16 - x * 0.2, 5.1, z), (W - 0.16 - x * 0.2, 4.6, z - 0.4), (W - 0.16 - x * 0.2, 2.1, z - 0.4), (W + 0.05, 2.1, z - 0.4)], r, m, 1.2, [((W - 0.16 - x * 0.2, y, z), (0, 1, 0), (0.14, 0, 0)) for y in (5.6, 6.2)])
        collar(f, (W + 0.055, 2.1, z - 0.4), (-1, 0, 0), r)
        z = RIBS[1] + 0.55 + x
        collar(f, (-W - 0.055, 2.72 if k > 1 else 0.9, z + (0.35 if k > 1 else 1.05)), (1, 0, 0), r)
    # A crane to lift a wheel out by, stopped over the last of them.
    for x in (-6.35, 0.95):
        p.slab("tag_yellow", at(x, H - 1.02, 0), soften([(-0.12, -0.17), (0.12, -0.17), (0.12, -0.145), (0.02, -0.13), (0.02, 0.15), (0.12, 0.165), (0.12, 0.19), (-0.12, 0.19), (-0.12, 0.165), (-0.02, 0.15), (-0.02, -0.13), (-0.12, -0.145)], 0.006, 2), L * 2 - 1.0, 0.003)
        for z in RIBS[1:-1]:
            p.box("frame", at(x, H - 0.70, z), (0.16, 0.24, 0.26), 0.008)
        for s in (-1, 1):
            p.box("frame", at(x, H - 1.0, s * (L - 0.44)), (0.20, 0.30, 0.10), 0.02)
    z = 4.75
    for o in (-0.24, 0.24):
        p.slab("tag_yellow", at(-2.7, H - 1.44, z + o, 90), soften([(-0.09, -0.20), (0.09, -0.20), (0.09, -0.175), (0.015, -0.165), (0.015, 0.165), (0.09, 0.175), (0.09, 0.20), (-0.09, 0.20), (-0.09, 0.175), (-0.015, 0.165), (-0.015, -0.165), (-0.09, -0.175)], 0.005, 2), 7.9, 0.003)
    for x in (-6.35, 0.95):
        loft(p, "frame", at(x, H - 1.24, z - 0.55), [(0.30, 0.16, 0.03, 0.0), (0.34, 0.22, 0.03, 0.12), (0.34, 0.22, 0.03, 0.98), (0.30, 0.16, 0.03, 1.10)], n=3)
        for s in (-0.40, 0.40):
            p.lathe("steel", at(x, H - 1.18, z + s, 0, 0, 90), [(0, -0.05), (0.09, -0.05), (0.09, -0.04), (0.075, -0.035), (0.075, 0.035), (0.09, 0.04), (0.09, 0.05), (0, 0.05)], 24)
    mark(f, at(-1.3, H - 1.44, z + 0.262), "crane", 0.22)
    mark(f, at(-1.3, H - 1.44, z - 0.262, 180), "crane", 0.22)
    loft(p, "frame", at(-3.15, H - 1.20, z, 90), [(0.80, 0.10, 0.02, 0.0), (0.80, 0.10, 0.02, 0.9)], n=2)
    p.lathe("steel", at(-2.7, H - 1.40, z, 0, 0, 90), [(0.13, -0.26), (0.15, -0.26), (0.15, -0.24), (0.115, -0.235)] + [(0.115 + 0.006 * (k % 2), -0.23 + k * 0.0115) for k in range(41)] + [(0.115, 0.235), (0.15, 0.24), (0.15, 0.26), (0.13, 0.26)], 28)
    p.lathe("skin_pale", at(-3.12, H - 1.40, z, 0, 0, 90), [(0, -0.20), (0.12, -0.20), (0.145, -0.17), (0.145, 0.10), (0.12, 0.13), (0, 0.13)], 28)
    for s in (-1, 1):
        for o in (-0.11, 0.11):
            p.tube("rope", (-2.7 + o * 1.4, H - 1.5, z + s * 0.10), (-2.7 + o, 3.35, z + s * 0.10), 0.009, 8)
    for s in (-1, 1):  # the block: two cheeks, a sheave between, and a hook that swivels
        pierced(p, "tag_yellow", at(-2.7, 3.22, z + s * 0.085), rounded(0.44, 0.52, 0.12, 5), [rounded(0.14, 0.14, 0.069, 5)], 0.022, 0.004)
    p.lathe("steel", at(-2.7, 3.24, z, 0, FACE), [(0, -0.07), (0.17, -0.07), (0.17, -0.05), (0.145, -0.01), (0.145, 0.01), (0.17, 0.05), (0.17, 0.07), (0, 0.07)], 32)
    p.lathe("steel", at(-2.7, 2.90, z), [(0, 0.10), (0.07, 0.10), (0.08, 0.05), (0.06, 0.0), (0.045, -0.06), (0, -0.06)], 24)
    hook, n = [], 26
    for k in range(n + 1):
        t = k / n
        a = math.radians(90 - 290 * max(0, (t - 0.16) / 0.84))
        c = Vector((0, -0.10 - 0.13 * t / 0.16, 0)) if t < 0.16 else Vector((0.115 * math.cos(a) - 0.0, -0.345 + 0.115 * math.sin(a), 0))
        hook.append((c, 0.040 + 0.016 * math.sin(math.pi * min(1, max(0, (t - 0.2) / 0.7))) - 0.026 * max(0, (t - 0.8) / 0.2)))
    rings = []
    for k, (c, r) in enumerate(hook):
        way = (hook[min(k + 1, n)][0] - hook[max(k - 1, 0)][0]).normalized()
        side = Vector((0, 0, 1))
        o = way.cross(side)
        rings.append([Vector((-2.7, 2.92, z)) + c + (o * math.cos(h * math.tau / 14) * 1.15 + side * math.sin(h * math.tau / 14) * 0.85) * r for h in range(14)])
    fit.skin(p, "steel", rings)


def about(p, f):
    # Where the watch stood: a rail along the aisle, its top worn bright.
    for a, b in ((-8.0, -4.9), (-3.6, -0.5)):
        for z in (a, (a + b) / 2, b):
            p.tube("steel", (6.35, 0.0, z), (6.35, 1.02, z), 0.022, 14)
            p.lathe("steel", at(6.35, 0, z), [(0, 0), (0.06, 0), (0.06, 0.010), (0.028, 0.016), (0.028, 0.05), (0.022, 0.055)], 18)
        p.pipe("steel", [(6.35, 0.98, a), (6.35, 1.02, a + 0.02), (6.35, 1.02, b - 0.02), (6.35, 0.98, b)], 0.026, 0.02, 16)
        p.tube("steel", (6.35, 0.56, a), (6.35, 0.56, b), 0.016, 12)
    for n, (x, z) in enumerate(PITS):
        mark(f, up(1.55, 0.0, z, 90), f"big{n + 1}", 0.95)
        mark(f, up(x, 0.0, z), "ring", 6.12, 40 * n)
        # On each stand: who made it, and the one place it takes grease, with what has run out of there.
        stood = at(0.45, 0, z, 90)
        made = stood @ at(0, 0.675, -0.060, 0, 9)
        f.box("steel", made, (0.195, 0.122, 0.006), 0.0015)
        screws(f, made @ at(0, 0, 0.003), [(a * 0.088, b * 0.052) for a in (-1, 1) for b in (-1, 1)], 0.005)
        mark(f, made @ at(0, 0, 0.004), "maker", 0.100)
        for a in (-1, 1):
            f.lathe("steel", stood @ at(a * 0.208, 1.10, -0.17, a * 90, 90), [(0.017, 0), (0.017, 0.008), (0.009, 0.010), (0.009, 0.022), (0.006, 0.030), (0, 0.030)], 12)
    # The great switch: soot over each pair of jaws where it was drawn under load, the middle one worst, and what it asks of whoever throws it.
    for k, (high, turn) in enumerate(((0.27, 9), (0.40, -4), (0.31, 3))):
        mark(f, at(SWITCH + (k - 1) * 0.40, 1.965 + high * 0.27, -9.3 + 0.36, 0, 0, turn), "arc", high)
    mark(f, at(SWITCH - 0.52, 0.622, -9.3 + 0.44), "throw", 0.125)
    mark(f, at(SWITCH + 0.24, 0.270, -9.3 + 0.46, 0, 0, 2), "hand_off", 0.085)
    mark(f, up(5.75, 0.0, -1.4, 90), "deck", 0.24)
    mark(f, up(3.0, 0.0, -L + 1.62), "bars", 0.16)


# --- the whole of it, as it is baked ---------------------------------------------------------------

# What the older drawings of the machines called their paint, and what it is now.
PAINT = {"hull": "cast", "iron": "cast_dark", "bone": "skin_white", "line": "tag_yellow", "deck": "sole", "red": "tag_red", "pipe": "lagging", "shell_dark": "cast_dark", "screen": "screen", "lamp": "lamp"}


def machines():
    """What stands in the room, as wheels.py draws it, without the skin it used to have."""
    import wheels
    wheels.Piece, wheels.lean, wheels.wear_rims = Raw, lambda p: p.done(), lambda *a: None
    out = {}
    for name, make in (("WheelStair", wheels.stair), ("PitLid", wheels.lid), ("LidStop", wheels.stop), ("StopBar", wheels.stop_bar), ("GreatWheel", wheels.wheel), ("GreatSwitch", wheels.switch), ("SwitchArm", wheels.arm)):
        ob = make() or bpy.data.objects[name]
        for k, m in enumerate(ob.data.materials):
            to = {"hull": "cast", "bone": "primer"}.get(m.name, PAINT.get(m.name)) if name == "GreatSwitch" else "drum" if name in ("LidStop", "SwitchArm") and m.name == "hull" else PAINT.get(m.name)
            if to:
                ob.data.materials[k] = bpy.data.materials.get(to) or bpy.data.materials.new(to)
        out[name] = ob
    return out


def eyes():
    """Where a head can be: over the floor, on the stair, and up the walls on a climber's feet."""
    out = [(x, 1.5, z) for x in (-6.0, -4.4, 1.2, 3.4, 5.8) for z in (-9.0, -6.5, -4.0, -1.5, 1.0, 3.5, 6.0, 8.5)]
    out += [(x, 5.4, z) for x in (-6.2, -2.0, 1.6, 6.3) for z in (-8.5, -4.5, -0.5, 3.4, 8.5)]
    out += [(x, 0.3, z) for x in (-5.9, 1.8, 6.6) for z in (-8.0, -3.0, 1.6, 8.8)] + [(5.8, y, y + 2.0) for y in (3.0, 6.0, 9.0)]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/marks.json").read_text()).items()})
    ground, sides, over, small = Raw("WheelFloor"), Raw("WheelWalls"), Raw("WheelOver"), Raw("WheelFit")
    for p, parts in ((ground, (floor,)), (sides, (walls, bays, about)), (over, (overhead,))):
        for part in parts:
            part(p, small)
    room = [p.done() for p in (ground, sides, over, small)]
    m = machines()
    put, extra = shapes.TO_BLENDER, []
    back = put.inverted()

    def stand(name, where, copy=False):
        ob = m[name]
        if copy:
            ob = bpy.data.objects.new(name + "Copy", ob.data)
            bpy.context.scene.collection.objects.link(ob)
            extra.append(ob)
        ob.matrix_world = put @ where @ back

    for k, (x, z) in enumerate(PITS):  # the middle one of each is the one that is baked, and stands for all three
        stand("PitLid", at(x, 0, z), k != 1)
        stand("LidStop", at(0.45, 0, z, 90), k != 1)
        stand("StopBar", at(0.45, 0, z, 90) @ at(0, 0.34, -0.97, 0, 27.0), k != 1)
        stand("GreatWheel", at(x, 0, z), k != 1)
    stand("GreatSwitch", at(SWITCH, 0, -9.3))
    stand("SwitchArm", at(SWITCH, 1.00, -9.3 + 0.66, 0, 65))
    for ob in room:  # weigh the normals before anything is thrown away
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    fit.settle_marks([*room, m["GreatSwitch"]])
    only_seen(room, eyes(), also=[o for o in bpy.data.objects if o.type == "MESH" and o not in room])
    for name, (size, obs) in PAGES.items():
        obs = [bpy.data.objects[o] for o in obs]
        wide = lay_out(obs, size)
        for ob in obs:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    bpy.context.scene["lane"] = [2.35, 1.15]  # where people walked: down the room, this far across and this far to either side
    bpy.context.scene["lit"] = json.dumps([[*(round(v, 4) for v in (*c, *way)), round(long, 3)] for c, way, long in fit.LIT])
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
