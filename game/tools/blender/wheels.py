"""The room under the garden where the ship keeps what it saves: three wheels lying in pits, their lids, the stair down, the great switch,
and the length of garden floor that runs back to let you in.

blender --background --factory-startup --python tools/blender/wheels.py -- <out.glb>
WheelRoom and WheelStair are drawn round the middle of the room's floor, x across the ship, y up, z aft. The rest stand where their own
middles are. mill_wheels.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, flex, handrail, hazard, loft, pierced, pod, rounded, screws, shell, skin, soften, up, wear_rims  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

W, L, H = 7.3, 10.0, 7.6  # half across, half along, and how high the ceiling is
PITS = [(-2.9, -6.3), (-2.9, -0.2), (-2.9, 5.9)]
PIT = 2.52
HOLE = (4.8, 7.0, 4.5, 9.5)  # the way in, through the ceiling: x from and to, z from and to
FOOT, HEAD = 0.5, 9.5  # where along z the stair ends and begins
TOP = 9.0
STRINGS = (4.88, 6.74)  # the stair's two sides: the wall's posts stand out past 6.8
SWITCH = 2.6  # where the great switch stands, across
RIBS = [-9.55, -5.75, -3.2, 0.3, 2.85, 6.35, 9.55]
KEEP |= {"WheelRoom": 0.75, "WheelStair": 0.85, "PitLid": 0.6, "LidStop": 0.8, "StopBar": 0.8, "GreatWheel": 0.6, "GreatSwitch": 0.8, "SwitchArm": 0.8, "HatchLeaf": 0.9}


def cog(r0, r1, turn, spread, n=5):
    """A piece of a flat ring: from r0 to r1, `spread` degrees wide about `turn`."""
    return [(r * math.cos(math.radians(turn + spread * (t / n - 0.5))), r * math.sin(math.radians(turn + spread * (t / n - 0.5)))) for r, way in ((r0, range(n, -1, -1)), (r1, range(n + 1))) for t in way]


def ring_of(r, x=0.0, y=0.0, n=56):
    return [(x + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]


# The middle of the way through the aft wall to the long fire. fire.py has the rest of it.
WAY = 2.3
KINDS = (("plain", "door", "swage", "vent", "duct"), ("plain", "plain", "swage", "press", "vent"))


def field(p, q, w, kind, r):
    """What one bay of wall has in it. Most have nothing."""
    side = r.choice((-1, 1))
    if kind == "press":
        shell(p, "iron", q, (w - 0.9, 1.30, 0.02), 0.16, 0.008)
        shell(p, "hull", q @ at(0, 0, 0.010), (w - 1.02, 1.18, 0.02), 0.13, 0.008)
    elif kind == "swage":  # rolled stiffeners, the whole width
        for y in (-0.55, -0.18, 0.19, 0.56):
            loft(p, "hull", q @ at(-(w - 0.8) / 2, y, 0.0, 90), [(0.02, 0.05, 0.008, 0.0), (0.09, 0.15, 0.03, 0.14), (0.09, 0.15, 0.03, w - 0.94), (0.02, 0.05, 0.008, w - 0.8)], n=4)
    elif kind == "door":  # a locker let into the wall, its latch worn
        x = side * (w - 1.9) / 2
        bezel(p, "iron", q @ at(x, 0.05, 0), (0.98, 1.62, 0.10), (0.84, 1.48, 0.06), 0.05, 0.02, n=5)
        shell(p, "bone", q @ at(x, 0.05, 0.022), (0.81, 1.45, 0.022), 0.05, 0.008)
        pod(p, "steel", q @ at(x - side * 0.28, 0.05, 0.030), (0.07, 0.24, 0.045), 0.02, 0.015, 0.004, 4, 3)
        for y in (-0.48, 0.58):
            p.box("steel", q @ at(x + side * 0.43, y, 0.050), (0.05, 0.16, 0.035), 0.01)
    elif kind == "vent":  # slots the room breathes by, dust hanging out of them
        x = side * (w - 2.0) / 2
        bezel(p, "frame", q @ at(x, 0.30, 0), (1.10, 0.66, 0.09), (0.94, 0.50, 0.05), 0.045, 0.018, n=5)
        shell(p, "shadow", q @ at(x, 0.30, 0.004), (0.94, 0.50, 0.012), 0.04, 0)
        for k in range(6):
            p.box("hull", q @ at(x, 0.105 + k * 0.078, 0.022, 0, 34), (0.94, 0.066, 0.008), 0.002)
    elif kind == "duct":  # a square trunk up the bay
        x = side * (w / 2 - 0.42)
        loft(p, "hull", q @ up(x, -1.06, 0.05), [(0.40, 0.14, 0.03, 0.0), (0.40, 0.22, 0.03, 0.06), (0.40, 0.22, 0.03, 2.02), (0.40, 0.14, 0.03, 2.10)], n=4)
        for y in (-0.6, 0.5):
            p.box("steel", q @ at(x, y, 0.05), (0.44, 0.05, 0.25), 0.01)


def wall(p, place, long, stops, r, way=None):
    """A length of wall drawn along x, facing +z: ribs with a foot and a head, and between them pads that swell. `stops`: where the ribs are.
    `way`: the middle, half width and height of a doorway in it. What is beside that has nothing on it, for a door slides over it."""
    if way:
        a, b = way[0] - way[1], way[0] + way[1]
        for x0, x1, y0 in ((-long / 2, a, -0.15), (a, b, way[2]), (b, long / 2, -0.15)):
            p.box("shadow", place @ at((x0 + x1) / 2, (y0 + H + 0.15) / 2, -0.32), (x1 - x0, H + 0.15 - y0, 0.08), 0)
    else:
        p.box("shadow", place @ at(0, H / 2, -0.32), (long, H + 0.3, 0.08), 0)
    for x in stops:
        loft(p, "frame", place @ up(x, 0, -0.10), [(0.74, 0.62, 0.10, 0.0), (0.72, 0.60, 0.10, 0.34), (0.40, 0.44, 0.08, 0.62), (0.40, 0.44, 0.08, H - 0.75), (0.62, 0.70, 0.10, H - 0.35), (0.62, 0.70, 0.10, H)], n=4)
        for y in (0.17, H - 0.17):
            for s in (-1, 1):
                bolt_head(p, place @ at(x + s * 0.22, y, 0.215 if y < 1 else 0.255, 0, FACE), 0.034, "steel", 8)
    for a, b in zip(stops, stops[1:]):
        w, x = b - a - 0.44, (a + b) / 2
        if w < 0.5:
            continue
        if way and a < way[0] < b:
            shell(p, "hull", place @ at(x, (way[2] + 3.14) / 2, -0.20), (w, 2.86 - way[2], 0.20), 0.05, 0.04)
        else:
            shell(p, "iron", place @ at(x, 0.36, -0.20), (w, 0.66, 0.22), 0.08, 0.05)
            shell(p, "hull", place @ at(x, 1.86, -0.20), (w, 2.28, 0.20), 0.26, 0.08)
        shell(p, "hull", place @ at(x, 4.22, -0.20), (w, 2.36, 0.20), 0.26, 0.08)
        shell(p, "bone", place @ at(x, 6.46, -0.20), (w, 2.02, 0.20), 0.26, 0.08)
        for y in (1.86, 4.22):
            if way and way[0] - way[1] * 1.5 < x < way[0] + way[1] * 5:
                continue
            if w > 1.4 and not (place.translation.z < 0 and x > 4 and y < 2):  # not behind the watch's seat
                field(p, place @ at(x, y, -0.105), w, r.choice(KINDS[y > 3]), r)


def room():
    p, r = Piece("WheelRoom"), random.Random(11)
    x0, x1, z0, z1 = HOLE
    # The floor: one thick plate with three holes in it, and plates laid beside that.
    p.box("shadow", at((0.30 + W) / 2, -0.20, 0), (W - 0.30, 0.04, L * 2), 0)  # only under the joints: the pits go down past it
    pierced(p, "sole", up(0, -0.07, 0), [(-W, -L), (0.38, -L), (0.38, L), (-W, L)], [ring_of(PIT + 0.02, x, -z) for x, z in PITS], 0.14, 0.012)
    for k in range(5):
        pierced(p, "sole", up((0.40 + W) / 2, -0.07, -L + (k + 0.5) * L * 2 / 5), rounded(W - 0.40 - 0.02, L * 2 / 5 - 0.02, 0.05, 2), [], 0.14, 0.012)
    p.box("line", at(0.62, 0.003, 0), (0.12, 0.006, L * 2 - 1.2), 0.002)
    for x, z in PITS:  # the seat each lid stands on, and the pit's own wall
        p.lathe("steel", at(x, 0, z), [(PIT, -0.10), (PIT + 0.30, -0.10), (PIT + 0.30, 0.035), (PIT + 0.27, 0.055), (PIT + 0.02, 0.055), (PIT, 0.04), (PIT, -0.10)], 56)
        p.lathe("iron", at(x, 0, z), [(PIT + 0.02, -0.02), (PIT + 0.02, -1.5), (0, -1.5)], 56)
        for k in range(24):
            a = (k + 0.5) * math.tau / 24
            bolt_head(p, at(x + (PIT + 0.17) * math.cos(a), 0.05, z + (PIT + 0.17) * math.sin(a)), 0.030, "steel", 8)
    # Four walls.
    wall(p, at(-W + 0.30, 0, 0, 90), L * 2, [-z for z in reversed(RIBS)], r)
    wall(p, at(W - 0.30, 0, 0, -90), L * 2, RIBS, r)
    ends = [-7.0, -3.4, 0.6, 4.0, 7.0]
    wall(p, at(0, 0, -L + 0.30, 0), W * 2, ends, r)
    wall(p, at(0, 0, L - 0.30, 180), W * 2, [-x for x in reversed(ends)], r, (-WAY, 1.10, 2.62))
    # Overhead: a beam from rib to rib, plates between, and the hole.
    pierced(p, "iron", up(0, H + 0.06, 0), [(-W, -L), (W, -L), (W, L), (-W, L)], [[(x0 - 0.05, -z1 - 0.05), (x1 + 0.05, -z1 - 0.05), (x1 + 0.05, -z0 + 0.05), (x0 - 0.05, -z0 + 0.05)]], 0.12, 0.01)
    for z in RIBS[1:-1]:
        wide = (-W, x0 - 0.16) if z0 - 0.3 < z < z1 + 0.3 else (-W, W)
        mid, long = (wide[0] + wide[1]) / 2, wide[1] - wide[0]
        loft(p, "frame", at(wide[0], H - 0.28, z, 90), [(0.40, 0.56, 0.08, 0.0), (0.40, 0.56, 0.08, long)], n=4)
        p.box("frame", at(mid, H - 0.585, z), (long, 0.07, 0.60), 0.02)
        for s in ((-0.62, 0.30) if long > 10 else (-0.45,)):  # one long lamp to a beam, let into its foot
            p.box("strip", at(mid + s * long * 0.36, H - 0.625, z), (2.6, 0.03, 0.09), 0.012)
            bezel(p, "steel", at(mid + s * long * 0.36, H - 0.61, z, 0, 90), (2.76, 0.23, 0.06), (2.60, 0.09, 0.03), 0.035, 0.012, n=3)
    for x in (-6.3, -2.9, 0.4, 3.6):  # and what runs along between them
        p.pipe("pipe" if x != 0.4 else "copper", [(x, H - 0.16, -L + 0.3), (x, H - 0.16, L - 0.3)], 0.075 if x != 0.4 else 0.045, None, 14)
    # The hole's own lining, up to the garden's floor. On the one side it stops short, for the floor runs back over it.
    for x, z, turn, w, h in ((x1 + 0.06, (z0 + z1) / 2, -90, z1 - z0 + 0.24, 1.22), ((x0 + x1) / 2, z0 - 0.06, 0, x1 - x0, 1.22), ((x0 + x1) / 2, z1 + 0.06, 180, x1 - x0, 1.22), (x0 - 0.06, (z0 + z1) / 2, 90, z1 - z0 + 0.24, 0.90)):
        shell(p, "bone", at(x, H + h / 2 - 0.02, z, turn), (w, h, 0.12), 0.05, 0.02)
        p.box("strip", at(x, H + 0.13, z, turn) @ at(0, 0, 0.066), (w - 0.6, 0.035, 0.012), 0.005)
    # What carries the power: three bars of copper as thick as a wrist along the wall, with a drop to every wheel.
    for k in range(3):
        y, out = 3.02 + k * 0.17, -W + 0.46
        bar(p, "copper", at(out, y, 0.17), (0.05, 0.13, L * 2 - 1.26), 0.012)
        end = SWITCH + (k - 1) * 0.36 + 0.10
        bar(p, "copper", at((end - W + 0.76) / 2, y, -L + 0.46), (end + W - 0.76, 0.13, 0.05), 0.012)
        p.pipe("copper", [(out, y, -L + 0.86), (out, y, -L + 0.46), (-W + 0.86, y, -L + 0.46)], 0.040, 0.20, 14)  # a link that gives, at the corner
        for q in (at(out, y, -L + 0.83), at(-W + 0.83, y, -L + 0.46, 90)):
            pod(p, "steel", q @ at(0, 0, -0.07), (0.10, 0.15, 0.14), 0.02, 0.015, 0.004, 3, 3)
    for z in (-8.6, -4.5, -1.45, 1.6, 4.6, 8.4):
        pod(p, "bone", at(-W + 0.24, 3.19, z, 90), (0.20, 0.62, 0.16), 0.05, 0.03, 0.01, 4, 3)
        for k in range(3):
            pod(p, "bone", at(-W + 0.40, 3.02 + k * 0.17, z, 90), (0.10, 0.15, 0.12), 0.02, 0.015, 0.004, 3, 3)
    for x in (-5.2, -1.5, 1.35):
        pod(p, "bone", at(x, 3.19, -L + 0.24), (0.20, 0.62, 0.16), 0.05, 0.03, 0.01, 4, 3)
        for k in range(3):
            pod(p, "bone", at(x, 3.02 + k * 0.17, -L + 0.40), (0.10, 0.15, 0.12), 0.02, 0.015, 0.004, 3, 3)
    # Where the watch sat: a seat let down out of the wall by the switch, worn through at the front, and over it nine strokes with a nail.
    seat = at(5.35, 0, -L + 0.30)
    pod(p, "iron", seat @ at(0, 0.60, -0.10), (0.62, 0.30, 0.09), 0.05, 0.03, 0.01, 4, 3)
    pod(p, "cloth", seat @ up(0, 0.50, 0.24), (0.52, 0.44, 0.09), 0.08, 0.04, 0.01, 5, 4)
    p.box("steel", seat @ at(0, 0.485, 0.24), (0.50, 0.03, 0.42), 0.01)
    for s in (-1, 1):
        p.tube("steel", tuple(seat @ Vector((s * 0.20, 0.47, 0.40))), tuple(seat @ Vector((s * 0.20, 0.16, -0.04))), 0.016, 10)
    for k in range(9):
        p.box("edge", seat @ at(-0.34 + k * 0.075 + r.uniform(-0.008, 0.008), 1.62 + r.uniform(-0.012, 0.012), -0.0985, 0, 0, r.uniform(-7, 7)), (0.009, 0.15 + r.uniform(-0.02, 0.03), 0.004), 0.001)
    for x, z in PITS:
        for k in range(3):
            q = (k - 1) * 0.24
            y = 3.02 + k * 0.17
            pod(p, "iron", at(-W + 0.44, y, z + q, 90), (0.14, 0.14, 0.09), 0.02, 0.015, 0.004, 3, 3)
            flex(p, [(-W + 0.52, y, z + q), (-W + 0.70, y - 0.10, z + q), (-W + 0.80, 1.7, z + q), (-W + 0.92, 0.62, z + q), (-W + 1.35, 0.30, z + q * 0.9), (x - PIT + 0.10, 0.26, z + q * 0.8)], 0.052, "rubber", True, "steel", 12)
    # A crane to lift a wheel out by, stopped over the last of them.
    for x in (-6.35, 0.95):
        p.slab("line", at(x, H - 1.02, 0), soften([(-0.12, -0.17), (0.12, -0.17), (0.12, -0.12), (0.03, -0.09), (0.03, 0.11), (0.12, 0.14), (0.12, 0.19), (-0.12, 0.19), (-0.12, 0.14), (-0.03, 0.11), (-0.03, -0.09), (-0.12, -0.12)], 0.012, 2), L * 2 - 1.0, 0.012)
        for z in RIBS[1:-1]:
            p.box("frame", at(x, H - 0.73, z), (0.20, 0.24, 0.26), 0.03)
    z = 4.75
    loft(p, "line", at(-6.75, H - 1.42, z, 90), [(0.34, 0.30, 0.06, 0.0), (0.34, 0.52, 0.06, 0.9), (0.34, 0.52, 0.06, 7.2), (0.34, 0.30, 0.06, 8.1)], n=4)
    for x in (-6.35, 0.95):
        pod(p, "iron", at(x, H - 1.17, z - 0.34), (0.42, 0.22, 0.68), 0.05, 0.03, 0.01, 4, 3)
    pod(p, "accent", at(-2.7, H - 1.42, z - 0.42), (0.90, 0.62, 0.84), 0.12, 0.06, 0.02, 5, 4)
    for s in (-1, 1):
        for q in (-0.10, 0.10):
            p.tube("steel", (-2.7 + q, H - 1.7, z + s * 0.10), (-2.7 + q * 1.6, 3.40, z + s * 0.10), 0.011, 8)
    pod(p, "line", at(-2.7, 3.12, z - 0.24), (0.66, 0.74, 0.48), 0.14, 0.07, 0.02, 5, 4)
    p.pipe("steel", [(-2.7, 2.80, z), (-2.7, 2.50, z), (-2.42, 2.34, z), (-2.40, 2.08, z), (-2.68, 1.94, z), (-2.96, 2.08, z)], 0.070, 0.14, 16)
    # Where the watch stood: a rail along the aisle, its top worn bright.
    for a, b in ((-8.0, -4.9), (-3.6, -0.5)):
        handrail(p, [(6.35, 0.0, a), (6.35, 1.02, a), (6.35, 1.02, b), (6.35, 0.0, b)], 0.038, "steel")
        handrail(p, [(6.35, 0.56, a), (6.35, 0.56, b)], 0.026, "steel")
    wear_rims(p, 0.010, 0.012)
    return lean(p)


def stair():
    """One flight, forty-five degrees, down the wall. Its treads are plate: nothing falls through on to a wheel."""
    p = Piece("WheelStair")
    n = 40
    rise = TOP / (n + 1)
    for k in range(n):
        y, z = TOP - (k + 1) * rise, HEAD - (k + 0.5) * (HEAD - FOOT) / n
        x = sum(STRINGS) / 2
        p.slab("deck", up(x, y - 0.025, z), rounded(1.74, 0.27, 0.02, 2), 0.05, 0.009)
        p.box("line", at(x, y - 0.012, z - 0.128), (1.74, 0.05, 0.05), 0.014)
        p.box("iron", at(x, y - rise / 2 - 0.03, z + 0.10), (1.74, rise, 0.02), 0)
    for q in STRINGS:
        p.box("frame", aim((q, TOP - 0.18, HEAD), (q, -0.02, FOOT + 0.16)), (0.10, 12.55, 0.42), 0.035)
        p.box("frame", at(q, 0.17, FOOT + 0.10), (0.13, 0.34, 0.42), 0.04)
        handrail(p, [(q, 0.0, FOOT - 0.30), (q, 1.0, FOOT - 0.12), (q, TOP - 2.0, HEAD - 3.14), (q, TOP - 2.35, HEAD - 3.0)], 0.040, "steel")
        for k in range(5):
            y = 0.55 + k * 1.52
            p.tube("frame", (q, y, FOOT + y - 0.05), (q, y + 0.92, FOOT + y - 0.20), 0.030, 12)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


PORTS = 3
SEAT = (-0.97, 0.34)  # where a stop goes into the lid, out from its wheel's post and up, and how steeply
STEEP = 63.0


def slope(a, b, r0, r1):
    """How high the lid's back is at r: a shallow dome between two heights."""
    return lambda r: a + (b - a) * ((r - r0) / (r1 - r0)) ** 1.6


def lid():
    """What closes a pit and keeps the air out of it: a smooth heavy dome, three broad windows let into it, and the bearing the wheel hangs
    from in the middle. Nothing on it looks as if it might turn."""
    p, high = Piece("PitLid"), slope(0.52, 0.33, 0.95, 2.12)
    # The rolled edge, and the body the windows are let into: three wide bridges from the middle out.
    p.lathe("hull", at(), [(2.06, 0.20), (2.06, 0.345), (2.10, 0.375), (2.20, 0.372), (2.34, 0.335), (2.46, 0.25), (2.52, 0.14), (2.52, 0.02), (2.20, 0.02), (2.06, 0.20)], 96)
    p.lathe("hull", at(), [(0, 0.20), (1.10, 0.20), (1.10, 0.515), (1.06, 0.55), (0.98, 0.575), (0, 0.575)], 72)
    for k in range(PORTS):
        mid, rows = math.radians(60 + k * 120), []
        for n in range(13):  # each is a slice of the dome, a little proud of the panes and wider where it meets the rim
            r = 1.04 + (2.12 - 1.04) * n / 12
            half = 0.235 + 0.05 * abs(n / 6 - 1) ** 3
            top = high(max(r, 0.95)) + 0.045
            line = [(-half, 0.21), (-half, top - 0.035), (-half + 0.012, top - 0.010), (-half + 0.040, top), (half - 0.040, top), (half - 0.012, top - 0.010), (half, top - 0.035), (half, 0.21)]
            rows.append([Vector((r * math.cos(mid) - q * math.sin(mid), y, -(r * math.sin(mid) + q * math.cos(mid)))) for q, y in line])
        skin(p, "hull", rows, True, False)
        for r in (1.22, 1.58, 1.94):
            for s in (-1, 1):
                bolt_head(p, at(r * math.cos(mid) - s * 0.155 * math.sin(mid), high(r) + 0.045, -(r * math.sin(mid) + s * 0.155 * math.cos(mid))), 0.022, "steel", 8)
    # The panes: glass as thick as a fist, in a bright ring at either edge, for what is under it has no air in it.
    dome = [1.09 + (2.075 - 1.09) * n / 7 for n in range(8)]
    p.lathe("glass", at(), [(r, high(r)) for r in dome] , 96)
    p.lathe("steel", at(), [(2.03, high(2.05) - 0.06), (2.03, high(2.05) + 0.012), (2.045, high(2.05) + 0.022), (2.085, high(2.05) + 0.022), (2.085, high(2.05) - 0.06), (2.03, high(2.05) - 0.06)], 96)
    p.lathe("steel", at(), [(1.09, high(1.12) - 0.06), (1.09, high(1.12) + 0.022), (1.135, high(1.12) + 0.022), (1.15, high(1.12) + 0.012), (1.15, high(1.12) - 0.06), (1.09, high(1.12) - 0.06)], 72)
    # The bearing: a stack of cooled plates, and over them the cap that would lift first.
    p.lathe("iron", at(), [(0.90, 0.56), (0.90, 0.60), (0.80, 0.64), (0, 0.64)], 48)
    for k in range(5):
        p.lathe("steel", at(0, 0.645 + k * 0.055, 0), [(0, 0), (0.70, 0), (0.725, 0.014), (0.70, 0.030), (0, 0.030)], 48)
        p.lathe("iron", at(0, 0.675 + k * 0.055, 0), [(0, 0), (0.60, 0), (0.60, 0.027), (0, 0.027)], 40)
    p.lathe("bone", at(0, 0.92, 0), [(0, 0), (0.62, 0), (0.64, 0.03), (0.60, 0.13), (0.42, 0.20), (0.16, 0.22), (0, 0.22)], 48)
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        bolt_head(p, at(0.52 * math.cos(a), 1.075, 0.52 * math.sin(a)), 0.026, "steel", 8)
    for y, s in ((0.72, -1), (0.83, 1)):  # cold in, cold out, along the one bridge that points at the wall
        p.pipe("pipe", [(s * 0.10 - 0.6, y, 0.12 * s), (-1.00, y, 0.12 * s), (-1.40, 0.62, 0.12 * s), (-2.16, 0.50, 0.12 * s), (-2.66, 0.36, 0.12 * s), (-2.70, 0.02, 0.12 * s)], 0.040, 0.14, 14)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def sloping(z, y):
    """A place on the stop's own line, whose y runs up along it."""
    return at(0, y, z, 0, 90 - STEEP)


def stop():
    """What stands between a wheel and the floor it would grind on. A cast knee grown out of the pit's ring, the gear for the hand wheel in its
    head, and the barrel a bar as thick as a wrist slides in. Its foot is at 0, it faces +z, and the pit is behind it."""
    p = Piece("LidStop")
    z, y = SEAT
    # The knee: broad where it takes hold of the ring, and up into the head.
    rows = [(0.72, 0.80, 0.040, 0.090, 0, 0)]
    for k in range(15):  # drawn in from the foot to the neck and out again to the head, in one sweep
        t = k / 14
        neck, head = (1 - t) ** 3.2, max(0.0, (t - 0.62) / 0.38) ** 2 * (3 - 2 * max(0.0, (t - 0.62) / 0.38))
        rows.append((0.35 + 0.37 * neck + 0.07 * head, 0.40 + 0.40 * neck + 0.06 * head, 0.030, 0.112 + 0.90 * t, 0, -0.165 * t ** 1.4))
    rows += [(0.42, 0.46, 0.030, 1.24, 0, -0.17), (0.41, 0.45, 0.030, 1.285, 0, -0.17), (0.37, 0.41, 0.030, 1.305, 0, -0.17)]
    loft(p, "hull", up(0, 0, -0.36), rows, n=4)
    # Its foot: one thick plate, planed flat, over the edge of the pit's ring and on to the floor, bolted down through both.
    p.box("hull", at(0, 0.045, -0.36), (0.94, 0.092, 1.02), 0.006)
    for s in (-1, 1):
        for q in (-0.81, -0.51, -0.21, 0.09):
            p.lathe("steel", at(s * 0.415, 0.091, q), [(0.040, 0), (0.040, 0.005), (0.018, 0.005)], 18)
            bolt_head(p, at(s * 0.415, 0.096, q), 0.024, "steel", 6)
    # The barrel, and the boss on the lid that it stands in.
    run = sloping(z, y)
    p.lathe("iron", run, [(0.0, -0.06), (0.25, -0.06), (0.25, 0.05), (0.21, 0.09), (0.0, 0.09)], 40)
    p.lathe("hull", run, [(0.0, 0.06), (0.165, 0.06), (0.165, 0.86), (0.18, 0.90), (0.18, 1.02), (0.16, 1.05), (0.095, 1.05), (0.095, 0.99), (0.0, 0.99)], 40)
    for h in (0.30, 0.62):
        p.lathe("steel", run, [(0.160, h), (0.178, h + 0.008), (0.178, h + 0.042), (0.160, h + 0.050)], 40)
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        bolt_head(p, run @ at(0.215 * math.cos(a), 0.075, 0.215 * math.sin(a)), 0.018, "steel", 6)
    # Where the wheel's shaft goes in.
    p.lathe("frame", at(0, 1.12, 0.12, 0, FACE), [(0.165, -0.10), (0.165, 0.018), (0.150, 0.030), (0.070, 0.036), (0.062, 0.095), (0.050, 0.105), (0, 0.105)], 30)
    for k in range(6):
        bolt_head(p, at(0, 1.12, 0, 0, 0, k * 60 + 30) @ at(0.120, 0, 0.150, 0, FACE), 0.013, "steel", 6)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def stop_bar():
    """The bar itself, up its own line from 0 at the lid. In, only its cap stands out of the barrel; drawn, a bright forearm's length does."""
    p = Piece("StopBar")
    p.lathe("steel", at(), [(0, -0.44), (0.075, -0.44), (0.088, -0.42), (0.088, 1.05), (0, 1.05)], 32)
    p.lathe("line", at(), [(0.0875, 0.70), (0.0895, 0.70), (0.0895, 0.80), (0.0875, 0.80)], 32)
    p.lathe("frame", at(), [(0, 1.045), (0.125, 1.045), (0.140, 1.06), (0.140, 1.11), (0.120, 1.135), (0, 1.145)], 32)
    return lean(p)


def wheel():
    """The wheel: a rim of black fibre wound a hand thick, on a web of steel. Its marks are for whoever counts it round. It turns about y."""
    p = Piece("GreatWheel")
    p.lathe("fibre", at(), [(1.86, -0.62), (2.34, -0.62), (2.40, -0.56), (2.40, -0.12), (2.34, -0.06), (1.86, -0.06), (1.82, -0.12), (1.82, -0.56), (1.86, -0.62)], 80)
    p.lathe("steel", at(), [(1.70, -0.50), (1.83, -0.50), (1.83, -0.18), (1.70, -0.18), (1.70, -0.50)], 72)
    p.lathe("steel", at(), [(0, -0.70), (0.44, -0.70), (0.52, -0.62), (0.52, -0.06), (0.44, 0.02), (0.30, 0.10), (0, 0.10)], 48)
    for k in range(7):
        loft(p, "frame", at(0, 0, 0, k * 360 / 7) @ at(0.46, -0.34, 0, 90), [(0.30, 0.36, 0.06, 0.0), (0.17, 0.26, 0.05, 0.5), (0.17, 0.24, 0.05, 0.95), (0.34, 0.30, 0.06, 1.27)], n=4)
    for turn, wide in ((0, 15), (120, 3), (128, 3), (240, 3), (248, 3), (256, 3)):  # one broad, then two, then three
        pierced(p, "bone", up(0, -0.056, 0), cog(1.90, 2.30, turn, wide, 4), [], 0.008, 0.002)
    return lean(p)


PIVOT = (1.00, 0.66)  # height and how far out the arm turns


def switch():
    """The great switch: a slab of the ship with three pairs of jaws standing out of it, open to the air so that anybody can see whether it is in."""
    p = Piece("GreatSwitch")
    loft(p, "hull", up(0, 0, 0.10), [(1.80, 0.86, 0.014, 0.0), (1.80, 0.86, 0.014, 0.10), (1.62, 0.66, 0.014, 0.105), (1.62, 0.66, 0.014, 0.70), (1.62, 0.44, 0.014, 0.86), (1.62, 0.44, 0.014, 2.612), (1.612, 0.432, 0.012, 2.62)], n=3)
    # Folded sheet on a frame. The front above the arm lifts off, below it is a door: a gap all round each, screws to one and hinges to the other.
    p.box("shadow", at(0, 1.62, 0.3215), (1.33, 1.35, 0.004), 0.0)
    shell(p, "bone", at(0, 1.62, 0.335), (1.31, 1.33, 0.030), 0.016, 0.003)
    screws(p, at(0, 1.62, 0.350), [(s * x, y) for s in (-1, 1) for x, y in ((0.62, -0.62), (0.62, -0.20), (0.62, 0.22), (0.62, 0.63), (0.21, 0.63), (0.21, -0.63))], 0.011)
    p.box("shadow", at(0, 0.265, 0.4315), (1.20, 0.27, 0.004), 0.0)
    shell(p, "hull", at(0, 0.265, 0.441), (1.186, 0.256, 0.020), 0.012, 0.003)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.42, 0.140, 0.452, 0, 0, 90), [(0, -0.045), (0.009, -0.045), (0.009, 0.045), (0, 0.045)], 10)
    p.lathe("steel", at(0, 0.335, 0.450, 0, FACE), [(0.020, 0), (0.020, 0.006), (0.014, 0.008), (0, 0.008)], 14)
    for k in range(3):
        x = (k - 1) * 0.40
        for y in (1.02, 1.92):  # a foot below that the blade turns in, a jaw above that takes it
            for q in range(2):
                p.lathe("ceramic", at(x, y, 0.36 + q * 0.075, 0, FACE), [(0, 0), (0.085, 0), (0.105, 0.018), (0.085, 0.040), (0.070, 0.055), (0.070, 0.075), (0, 0.075)], 26)
            pod(p, "copper", at(x, y, 0.50), (0.13, 0.17, 0.06), 0.02, 0.015, 0.004, 3, 3)
            for s in (-1, 1):
                p.slab("copper", at(x + s * 0.036, y, 0.62, 90), soften([(-0.13, -0.06), (0.09, -0.075), (0.13, -0.05), (0.13, 0.05), (0.09, 0.075), (-0.13, 0.06)], 0.02, 3), 0.016, 0.004)
        for side in (-1, 1):  # so that one does not find the next
            p.slab("ceramic", at(x + side * 0.20, 1.92, 0.47, 90), soften([(-0.16, -0.24), (0.12, -0.24), (0.18, -0.16), (0.18, 0.16), (0.12, 0.24), (-0.16, 0.24)], 0.05, 3), 0.016, 0.006)
    for s in (-1, 1):  # what the arm hangs in
        pod(p, "iron", at(s * 0.68, 1.00, 0.30), (0.12, 0.30, 0.46), 0.04, 0.03, 0.01, 4, 3)
        p.lathe("steel", at(s * 0.68, PIVOT[0], PIVOT[1], 0, 0, 90), [(0, -0.09), (0.060, -0.09), (0.070, -0.07), (0.070, 0.07), (0.060, 0.09), (0, 0.09)], 24)
    bezel(p, "steel", at(0, 2.40, 0.315), (0.96, 0.28, 0.07), (0.84, 0.18, 0.04), 0.05, 0.02, n=5)
    shell(p, "screen", at(0, 2.40, 0.325), (0.84, 0.18, 0.012), 0.03, 0)
    p.box("lamp", at(0, 2.665, 0.16), (0.60, 0.05, 0.07), 0.02)
    hazard(p, at(0, 0.50, 0.4325), 1.50, 0.09, 0.16)
    for x in (-0.36, 0.0, 0.36):  # up out of the top of it and into the wall
        p.pipe("copper", [(x, 2.55, 0.06), (x, 3.02 + 0.17 * (1 + x / 0.36), 0.06), (x, 3.02 + 0.17 * (1 + x / 0.36), -0.22)], 0.045, 0.10, 14)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def arm():
    """What is thrown: three blades on one bar, and a handle for two hands. It turns about x, and stands straight up when it is in."""
    p = Piece("SwitchArm")
    p.lathe("ceramic", at(0, 0, 0, 0, 0, 90), [(0, -0.60), (0.044, -0.60), (0.044, 0.60), (0, 0.60)], 24)  # nothing that joins one blade to the next is metal
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.63, 0, 0, 0, 0, 90), [(0, -0.05), (0.036, -0.05), (0.036, 0.05), (0, 0.05)], 20)
    for k in range(3):
        x = (k - 1) * 0.40
        p.slab("copper", at(x, 0.47, -0.04, 90), soften([(-0.055, -0.55), (0.055, -0.55), (0.055, 0.50), (0.020, 0.56), (-0.055, 0.56)], 0.015, 3), 0.045, 0.006)
        p.slab("steel", at(x, 0, 0, 90), soften([(-0.075, -0.09), (0.075, -0.09), (0.075, 0.09), (-0.075, 0.09)], 0.03, 3), 0.060, 0.006)
    p.lathe("ceramic", at(0, 0.42, 0.06, 0, 0, 90), [(0, -0.58), (0.040, -0.58), (0.050, -0.55), (0.050, 0.55), (0.040, 0.58), (0, 0.58)], 24)
    for s in (-1, 1):
        p.pipe("steel", [(s * 0.50, 0.42, 0.06), (s * 0.50, 0.44, 0.28), (s * 0.50, 0.70, 0.34)], 0.026, 0.08, 14)
        p.pipe("steel", [(s * 0.50, 0.70, 0.34), (s * 0.50, 0.94, 0.34), (s * 0.30, 0.94, 0.34)], 0.026, 0.07, 14)
    p.lathe("red", at(0, 0.94, 0.34, 0, 0, 90), [(0, -0.33), (0.034, -0.33), (0.040, -0.31), (0.036, 0.0), (0.040, 0.31), (0.034, 0.33), (0, 0.33)], 24)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def leaf():
    """Five metres of the garden's floor, and what it runs on. Its top is at 0."""
    p = Piece("HatchLeaf")
    for s in (-1, 1):
        p.box("stone", at(0, -0.05, s * 1.235), (2.06, 0.1, 2.40), 0.004, "stone")
    pierced(p, "bronze", up(0, -0.045, 0), [(-1.085, -2.485), (1.085, -2.485), (1.085, 2.485), (-1.085, 2.485)], [[(-1.03, -2.435), (1.03, -2.435), (1.03, 2.435), (-1.03, 2.435)]], 0.09, 0.004)
    p.box("iron", at(0, -0.12, 0), (2.10, 0.05, 4.92), 0.01)
    for z in (-1.9, -0.65, 0.65, 1.9):
        p.box("iron", at(0, -0.17, z), (2.0, 0.08, 0.10), 0.01)
    for z in (-2.0, 2.0):  # a hand hold at each end, let in flush
        bezel(p, "bronze", up(0, -0.012, z), (0.30, 0.13, 0.04), (0.22, 0.06, 0.028), 0.014, 0.004, n=4)
        shell(p, "shadow", up(0, 0.0015, z), (0.23, 0.07, 0.002), 0.03, 0)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.03, grid=1.3, near=0.8)
    room()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.02, 0.5, 0.30
    for make in (stair, lid, stop, stop_bar, wheel, switch, arm, leaf):
        make()
    export(sys.argv[sys.argv.index("--") + 1])
