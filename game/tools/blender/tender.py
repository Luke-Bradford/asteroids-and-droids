"""The tender on her mooring line, what is aboard her, and as much more of the ship as is seen from out there.

blender --background --factory-startup --python tools/blender/tender.py -- <out.glb>
DrayHull, DrayInside and DrayHatch are drawn as they lie: x runs outward from the ship, y up, z towards her nose, and the middle of the
floor of her hold is 0. RoofFar is drawn as the ship's own plates are, facing +z. BowFar and HouseFar stand as they are put.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import (FACE, bar, bezel, bolt_head, flame, flex, girder, grab, handrail, hazard, hoop, loft, louvres, moved, octagon, pierced, pod,  # noqa: E402
                   roll, rounded, shell, soften, sunk, wear_rims)
from rock_side import marker, moulded, over, pit, rect, scale, scrape, set_down, tie, vent  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

UP = -90
X, LOW, TOP, AFT, FORE = 3.07, -0.57, 3.67, -9.7, 8.4  # the box she is built round, outside its skin
HATCH = (1.30, 1.70, 2.30, 0.36)  # where along her, how wide, how high, its corners
PANE = (6.2, 1.62, 1.50, 0.74, 0.26)  # the cabin's window: along, up, wide, high, corners
DOOR = (1.24, 1.98, 0.22)
KEEP |= {"DrayHull": 0.75, "DrayInside": 0.85, "RoofFar": 0.7, "BowFar": 0.8, "HouseFar": 0.8, "Pallet": 0.6, "Ticker": 0.75}


def hatch_hole(grow=0.0):
    z, w, h, c = HATCH
    return moved(rounded(w + grow * 2, h + grow * 2, c + grow, 7), z, h / 2)


def pane_hole(grow=0.0):
    z, y, w, h, c = PANE
    return moved(rounded(w + grow * 2, h + grow * 2, c + grow, 7), z, y)


def left(z=0.0, y=0.0, out=0.0):  # her side that faces the ship: x runs to her nose, z out
    return at(-X - out, y, z, -90)


def right(z=0.0, y=0.0, out=0.0):  # the other: x runs to her tail
    return at(X + out, y, z, 90)


RIBS = (-9.45, -6.05, -2.70, 3.30, 8.15)


def hull():
    p, r = Piece("DrayHull"), random.Random(12)
    # The skin, with its two ways through.
    pierced(p, "iron", left(0, 0, -0.06), rect(AFT, FORE, LOW, TOP), [hatch_hole(), pane_hole()], 0.12, 0.02)
    p.box("iron", at(X - 0.06, (LOW + TOP) / 2, (AFT + FORE) / 2), (0.12, TOP - LOW, FORE - AFT), 0.02)
    for y in (LOW + 0.06, TOP - 0.06):
        p.box("iron", at(0, y, (AFT + FORE) / 2), (X * 2, 0.12, FORE - AFT), 0.02)
    # Plate over it, in lengths between the ribs. Pale once, where she was kept white to be seen.
    say = lambda where, *a, **k: set_down(p, where, lambda: scale(p, r, *a, **k))
    spans = [(a + 0.20, b - 0.20) for a, b in zip(RIBS, RIBS[1:])]
    for n, (a, b) in enumerate(spans):
        if n == 2:  # the hatch
            say(left(), a, 0.12, -0.42, 1.55, "bone", 0.18, "plain")
            say(left(), a, 0.12, 1.55, 3.55, "hull", 0.18, "ribs")
            say(left(), 0.16, 2.46, 2.62, 3.55, "bone", 0.18, "plain")
            say(left(), 2.42, b, 1.75, 3.55, "bone", 0.16, "plain")
            say(left(), 2.42, b, -0.42, 0.55, "oxide", 0.16, "plain")
        elif n == 3:  # the cabin
            say(left(), a, 5.22, -0.42, 1.45, "bone", 0.18, "plain")
            say(left(), a, 5.22, 1.45, 3.55, "bone", 0.18, "step")
            say(left(), 5.22, b, -0.42, 1.02, "bone", 0.18, "plain")
            say(left(), 5.22, b, 2.22, 3.55, "hull", 0.18, "plain")
            say(left(), 7.20, b, 1.02, 2.22, "bone", 0.16, "plain")
        else:
            say(left(), a, b, -0.42, 1.62, r.choice(("bone", "hull")), 0.20, ("ribs", "plain")[n % 2])
            say(left(), a, b, 1.62, 3.55, "bone", 0.20, ("patch", "step")[n % 2])
        say(right(), -b, -a, -0.42, 1.60, ("bone", "hull", "bone", "bone")[n], 0.20, ("plain", "ribs", "step", "plain")[n])
        say(right(), -b, -a, 1.60, 3.55, ("bone", "bone", "hull", "bone")[n], 0.20, ("ribs", "plain", "plain", "patch")[n])
        for x0, x1 in ((-2.85, 0.0), (0.0, 2.85)):
            say(at(0, TOP, 0, 0, UP), x0, x1, -b, -a, r.choice(("bone", "bone", "hull")), 0.18, r.choice(("plain", "step", "ribs")))
            say(at(0, LOW, 0, 0, -UP), x0, x1, a, b, r.choice(("hull", "oxide", "hull")), 0.18, "plain")
    # Ribs all the way round, and a beam down each corner.
    for z in RIBS:
        u, v0, v1 = X + 0.20, LOW - 0.20, TOP + 0.20
        for a, b, way in (((-u, v0 + 0.4, z), (-u, v1 - 0.4, z), 0), ((u, v0 + 0.4, z), (u, v1 - 0.4, z), 0), ((-u + 0.4, v1, z), (u - 0.4, v1, z), 1), ((-u + 0.4, v0, z), (u - 0.4, v0, z), 1)):
            girder(p, "frame", a, b, 0.30 if way else 0.44, 0.30 if way else 0.30, 0.05, 0.02)
        for sx in (-1, 1):
            for y in (LOW - 0.02, TOP + 0.02):
                pod(p, "iron", at(sx * (X + 0.02), y, z - 0.24), (0.86, 0.86, 0.48), 0.24, 0.05, 0.01, 4, 3)
    for sx in (-1, 1):
        for y in (LOW, TOP):
            p.lathe("frame", at(sx * X, y, (AFT + FORE) / 2, 0, FACE), [(0, -9.0), (0.25, -9.0), (0.27, -8.96), (0.27, 8.96), (0.25, 9.0), (0, 9.0)], 18)
    # Her nose: the ring she came alongside by, and the round door in it.
    loft(p, "bone", at(), [(6.0, 4.1, 0.55, 8.3, 0, 1.55), (6.2, 4.3, 0.6, 8.5, 0, 1.55), (6.0, 4.1, 0.7, 9.6, 0, 1.55), (5.0, 3.4, 0.9, 10.9, 0, 1.45), (3.7, 2.9, 1.1, 11.7, 0, 1.35), (3.5, 2.7, 1.1, 11.8, 0, 1.35)], n=6)
    p.lathe("frame", at(0, 1.35, 11.7, 0, FACE), [(0.95, 0), (1.42, 0), (1.42, 0.50), (1.32, 0.62), (1.08, 0.62), (0.95, 0.48)], 40)
    p.lathe("liner_dark", at(0, 1.35, 11.7, 0, FACE), [(0, 0.05), (0.96, 0.05), (0.96, 0.22), (0.80, 0.30), (0, 0.32)], 36)
    for k in range(10):
        a = k * math.tau / 10
        pod(p, "steel", at(1.25 * math.cos(a), 1.35 + 1.25 * math.sin(a), 12.30, 0, 0, math.degrees(a)), (0.16, 0.26, 0.10), 0.03, 0.02, 0.004, 3, 2)
    for sx in (-1, 1):  # what little a pilot could see by
        pod(p, "shadow", at(sx * 1.35, 2.95, 10.15, sx * 8, -28), (1.5, 0.42, 0.10), 0.14, 0.03, 0.01, 4, 3)
        bezel(p, "frame", at(sx * 1.35, 2.95, 10.18, sx * 8, -28), (1.72, 0.64, 0.2), (1.44, 0.36, 0.12), 0.10, 0.03, n=4)
    # Her tail: a block of machinery and one great bell.
    loft(p, "hull", at(), [(5.9, 3.9, 0.5, -9.6, 0, 1.55), (5.9, 3.9, 0.5, -10.4, 0, 1.55), (5.0, 3.3, 0.6, -10.7, 0, 1.5), (4.8, 3.1, 0.6, -12.4, 0, 1.5), (3.4, 2.4, 0.8, -13.1, 0, 1.45)][::-1], n=5)
    p.lathe("iron", at(0, 1.45, -13.0, 180, FACE), [(0.0, -0.2), (0.80, -0.2), (0.80, 0.18), (0.52, 0.45), (0.60, 0.80), (0.92, 1.35), (1.22, 1.95), (1.45, 2.60), (1.50, 2.62), (1.50, 2.70), (1.40, 2.70), (1.15, 2.0), (0.85, 1.4), (0.50, 0.85), (0.40, 0.5), (0, 0.5)], 48)
    for k, h in enumerate((0.95, 1.45, 2.05)):
        rr = (0.70, 0.98, 1.27)[k]
        hoop(p, "bronze", at(0, 1.45, -13.0 - h, 180, FACE), rr + 0.03, 0.045, 40, 8)
    for a in (35, 145, 215, 325):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.pipe("pipe", [(c * 2.1, 1.45 + s * 1.2, -12.2), (c * 2.1, 1.45 + s * 1.2, -13.4), (c * 0.75, 1.45 + s * 0.75, -14.0)], 0.10, 0.35, 14)
        p.lathe("steel", at(c * 2.1, 1.45 + s * 1.2, -12.55, 0, FACE), [(0, -0.10), (0.20, -0.10), (0.20, 0.10), (0, 0.10)], 16)
    # Two long tanks under her, strapped up.
    for sx in (-1, 1):
        dome = [(math.sin(t * math.pi / 12) * 0.72, -6.3 - math.cos(t * math.pi / 12) * 0.5) for t in range(7)]
        p.lathe("bone", at(sx * 1.45, LOW - 0.98, -0.6, 0, FACE), dome + [(0.72, 6.3)] + [(math.cos(t * math.pi / 12) * 0.72, 6.3 + math.sin(t * math.pi / 12) * 0.5) for t in range(1, 7)], 40)
        for z in (-5.6, -2.0, 2.0, 4.9):
            p.lathe("frame", at(sx * 1.45, LOW - 0.98, z, 0, FACE), [(0.72, -0.10), (0.78, -0.10), (0.78, 0.10), (0.72, 0.10)], 40)
            p.box("frame", at(sx * 1.45, LOW - 0.22, z), (0.72, 0.44, 0.26), 0.05)
            pod(p, "iron", at(sx * 2.24, LOW - 0.98, z, 90 * sx), (0.22, 0.30, 0.10), 0.05, 0.03, 0.006, 3, 2)
        p.pipe("pipe", [(sx * 1.45, LOW - 0.98, -7.3), (sx * 1.45, LOW - 0.98, -8.0), (sx * 1.45, LOW - 0.1, -9.2), (sx * 1.45, 0.6, -10.6)], 0.11, 0.4, 16)
    # What her plant throws its heat away with: two fins along her back, ribbed, one of them bent by something.
    for sx in (-1, 1):
        q = at(sx * 1.75, TOP + 0.95, -5.9, 90, 0, 0) @ at(0, 0, 0, 0, 14 * sx + (7 if sx > 0 else 0))
        moulded(p, "shell_dark", q, octagon(5.6, 1.55, 0.26, 0.05), 0.07, (), 0.02)
        for k in range(9):
            for s in (-1, 1):
                p.box("hull", q @ at(-2.4 + k * 0.6, 0, s * 0.055), (0.07, 1.36, 0.05), 0.012)
        for x in (-2.1, 0, 2.1):
            girder(p, "frame", (sx * 1.62, TOP + 0.05, -5.9 - x), (sx * 1.75, TOP + 0.52, -5.9 - x), 0.20, 0.16, 0.03, 0.01)
        p.pipe("pipe", [q @ shapes.Vector(v) for v in ((-2.7, -0.70, 0.09), (2.7, -0.70, 0.09), (2.7, 0.70, 0.09), (-2.7, 0.70, 0.09))], 0.045, 0.12, 10)
    # Small jets to turn her by, four to a block.
    for sx in (-1, 1):
        for z in (7.35, -8.0):
            q = at(sx * (X + 0.36), 3.05, z, 90 * sx)
            pod(p, "iron", q, (0.70, 0.62, 0.30), 0.12, 0.05, 0.01, 4, 3)
            for a in range(4):
                p.lathe("steel", q @ at(0, 0, 0.16, 0, 0, a * 90) @ at(0, 0.28, 0), [(0.05, 0), (0.07, 0.10), (0.115, 0.24), (0.095, 0.24), (0.05, 0.12), (0.0, 0.10)], 16)
    # The hatch's rim, worn bright where hands went, and something to hold each side of it.
    z, w, h, c = HATCH
    moulded(p, "frame", left(0, 0, 0.12), moved(rounded(w + 0.62, h + 0.50, c + 0.26, 7), z, h / 2), 0.30, [hatch_hole(0.02)], 0.05)
    moulded(p, "line", left(0, 0, 0.285), moved(rounded(w + 0.40, h + 0.30, c + 0.15, 7), z, h / 2), 0.05, [hatch_hole(0.05)], 0.016)
    for s in (-1, 1):
        grab(p, left(z + s * 1.42, 1.12, 0.30) @ at(0, 0, 0, 0, 0, 90), 1.5, 0.13, 0.028, "line")
    p.pipe("line", [(-X - 0.10, 0.72, 3.6), (-X - 0.46, 0.72, 3.6), (-X - 0.46, 0.72, 7.9), (-X - 0.10, 0.72, 7.9)], 0.028, 0.10, 12)
    for q in (4.7, 5.8, 6.9):
        girder(p, "iron", (-X - 0.20, 0.72, q), (-X - 0.46, 0.72, q), 0.06, 0.08, 0.015, 0.006)
    # Boots, coming in. None goes the other way.
    for k in range(9):
        a, b = z + r.uniform(-0.62, 0.62), -0.15 - 0.10 * r.random()
        q = left(a, b - 0.28 * (k % 3), 0.315 if b > -0.2 else 0.30) @ at(0, 0, 0, 0, 0, r.uniform(-14, 14))
        shell(p, "shell_dark", q @ at(0, 0.09, 0), (0.095, 0.15, 0.004), 0.045, 0)
        shell(p, "shell_dark", q @ at(0, -0.06, 0), (0.075, 0.08, 0.004), 0.03, 0)
    # The window, deep in its frame.
    pz, py, pw, ph, pc = PANE
    moulded(p, "frame", left(0, 0, 0.10), moved(rounded(pw + 0.44, ph + 0.44, pc + 0.18, 7), pz, py), 0.26, [pane_hole(0.02)], 0.05)
    # What the line is fast to, and the two like it that hold nothing.
    tie(p, left(z, -0.08, 0.10), 0.34)
    for q in (-7.7, 5.9):
        tie(p, left(q, -0.10, 0.34), 0.26)
    marker(p, left(-4.4, 3.0, 0.32), 0.9)
    marker(p, right(-2.0, 2.9, 0.32), 0.9)
    marker(p, at(0, TOP + 0.24, 6.6, 0, UP), 0.9)
    for k in range(16):
        q = left(r.uniform(-9, -3), r.uniform(0, 3.3), 0.305) if k % 2 else at(r.uniform(-2.4, 2.4), TOP + 0.285, r.uniform(-2, 7.5), 0, UP)
        pit(p, q, r.uniform(0.04, 0.11), k)
    p.pipe("steel", [(2.2, TOP + 0.1, 5.4), (2.2, TOP + 2.0, 5.4)], 0.035, 0.05, 10)
    p.pipe("steel", [(2.2, TOP + 1.1, 5.4), (2.2, TOP + 1.1, 4.7)], 0.018, 0.05, 8)
    p.lathe("frame", at(2.2, TOP + 0.24, 5.4), [(0, 0), (0.16, 0), (0.14, 0.12), (0.05, 0.22), (0, 0.22)], 16)
    wear_rims(p, 0.018, 0.03)
    return lean(p)


def lined(p, r, side, z0, z1, high, mats, n, low=0.16):
    """A run of wall pads between z0 and z1 on her left (-1) or right (1)."""
    w = (z1 - z0) / n
    for k in range(n):
        z = z0 + (k + 0.5) * w
        q = at(side * 2.90, 0, z, -90 * side)
        shell(p, "liner_dark", q @ at(0, 0.28, 0), (w - 0.05, 0.50, 0.12), 0.06, 0.03)
        shell(p, r.choice(mats), q @ at(0, 0.58 + (high - 0.62) / 2, 0), (w - 0.05, high - 0.68, 0.11), 0.14, 0.04)
        sunk(p, q @ at(0, 0.58 + (high - 0.62) / 2, 0.056), [(sx * (w / 2 - 0.13), sy * (high / 2 - 0.45)) for sx in (-1, 1) for sy in (-1, 1)], 0.022)


def strap(p, points, wide=0.055):
    """Webbing: flat, and flat the way it hangs."""
    for a, b in zip(points, points[1:]):
        girder(p, "line", a, b, 0.010, wide, 0.004, 0.002)


def bulkhead(p, z, mat, deep=0.18):
    w, h, c = DOOR
    way = moved(rounded(w, h, c, 6), 0, h / 2)
    pierced(p, mat, at(0, 0, z), rect(-2.95, 2.95, -0.02, 3.52), [way], deep, 0.03)
    for s in (-1, 1):
        moulded(p, "frame", at(0, 0, z + s * (deep / 2 + 0.02)), moved(rounded(w + 0.34, h + 0.19, c + 0.12, 6), 0, (h + 0.19) / 2 - 0.02), 0.07, [way], 0.02)


def stand(p, x, z):
    """She was flown standing, in a hard suit: an open frame to back into, webbing across it, and two padded arms that came down over the
    shoulders. One was left up."""
    q = at(x, 0.0, z, 0, -5)
    for s in (-1, 1):
        p.pipe("frame", [q @ shapes.Vector(v) for v in ((s * 0.30, 0.0, 0.02), (s * 0.29, 0.40, -0.02), (s * 0.20, 0.92, -0.05), (s * 0.31, 1.36, -0.09), (s * 0.25, 1.62, -0.08), (s * 0.10, 1.70, -0.07))], 0.030, 0.14, 16)
        pod(p, "iron", at(x + s * 0.30, 0.0, z + 0.02, 0, UP), (0.16, 0.24, 0.05), 0.04, 0.02, 0.006, 4, 3)
        lift = 62 if s * x > 0 and x > 0 else 0
        arm = q @ at(s * 0.235, 1.56, -0.08, 0, -lift)
        p.pipe("steel", [arm @ shapes.Vector(v) for v in ((0, 0, 0), (0, 0.05, 0.16), (0, -0.04, 0.32), (0, -0.30, 0.37))], 0.019, 0.09, 12)
        pod(p, "cloth", arm @ at(0, -0.02, 0.15, 0, UP), (0.10, 0.24, 0.07), 0.045, 0.03, 0.01, 4, 4)
        p.lathe("iron", q @ at(s * 0.20, 1.56, -0.08, 0, 0, 90), [(0, -0.035), (0.045, -0.035), (0.045, 0.035), (0, 0.035)], 18)
    for y, w in ((0.52, 0.50), (0.74, 0.42), (0.96, 0.40), (1.18, 0.50), (1.38, 0.60)):  # it gives where a back does
        sag = 0.045
        for a, b in (((-w / 2, 0.03), (-w / 6, -sag)), ((-w / 6, -sag), (w / 6, -sag)), ((w / 6, -sag), (w / 2, 0.03))):
            girder(p, "line", q @ shapes.Vector((a[0], y, a[1] - 0.05)), q @ shapes.Vector((b[0], y, b[1] - 0.05)), 0.085, 0.010, 0.004, 0.002)
    pod(p, "cloth", q @ at(0, 1.70, -0.06), (0.26, 0.17, 0.10), 0.06, 0.04, 0.012, 5, 4)
    p.pipe("steel", [(x - 0.29, 0.12, z + 0.20), (x + 0.29, 0.12, z + 0.20)], 0.02, 0.04, 12)
    for s in (-1, 1):
        girder(p, "iron", (x + s * 0.27, 0.0, z + 0.20), (x + s * 0.27, 0.13, z + 0.20), 0.04, 0.06, 0.01, 0.004)


def inside():
    p, r = Piece("DrayInside"), random.Random(31)
    # A sealed floor: broad plates, and four rails let into it for a load to be locked to.
    p.box("iron", at(0, -0.24, -0.65), (5.86, 0.30, 17.9), 0)
    rails = (-2.05, -0.72, 0.72, 2.05)
    edges = [-2.90, *rails, 2.90]
    for a, b in zip(edges, edges[1:]):
        n = 7
        for k in range(n):
            z0, z1 = -6.0 + 10.2 * k / n, -6.0 + 10.2 * (k + 1) / n
            p.box("deck", at((a + b) / 2, -0.045, (z0 + z1) / 2), (b - a - 0.09, 0.09, z1 - z0 - 0.012), 0.010)
    for x in rails:
        for s in (-1, 1):
            p.box("steel", at(x + s * 0.030, -0.045, -0.9), (0.022, 0.086, 10.18), 0.006)
        for k in range(17):
            p.box("shadow", at(x, -0.030, -5.7 + k * 0.6), (0.038, 0.02, 0.16), 0.004)
    p.box("deck", at(0, -0.045, 6.3), (5.8, 0.09, 4.0), 0.01)
    p.box("deck", at(0, -0.045, -7.75), (3.5, 0.09, 3.3), 0.01)
    # The hold's walls. Beside the hatch it is bare, for that is where the door slides.
    lined(p, r, 1, -5.9, 4.05, 3.3, ("hull", "liner_dark", "hull"), 6)
    lined(p, r, -1, -5.9, -1.62, 3.3, ("hull", "liner_dark"), 3)
    lined(p, r, -1, 2.55, 4.05, 3.3, ("hull",), 1)
    for y in (0.03, 2.62):  # the tracks it runs in
        p.box("iron", at(-2.86, y, 0.65), (0.17, 0.09, 3.80), 0.02)
        p.box("steel", at(-2.80, y + (0.05 if y < 1 else -0.05), 0.65), (0.03, 0.03, 3.76), 0.006)
    moulded(p, "frame", at(-2.90, 0, 0, -90), moved(rounded(HATCH[1] + 0.30, HATCH[2] + 0.20, HATCH[3] + 0.12, 7), HATCH[0], HATCH[2] / 2), 0.10, [hatch_hole(0.01)], 0.02)
    for z in (-4.3, -2.65, -1.0, 0.65, 2.3):
        girder(p, "frame", (2.78, 0.0, z), (2.78, 3.42, z), 0.20, 0.16, 0.03, 0.01)
    for z in (-4.3, -2.65):
        girder(p, "frame", (-2.78, 0.0, z), (-2.78, 3.42, z), 0.20, 0.16, 0.03, 0.01)
    # Rails along the walls, rings on them, and the straps that held her load: each cut across, none undone.
    for y in (0.95, 1.95):
        p.pipe("steel", [(2.66, y, -5.6), (2.60, y, -5.5), (2.60, y, 3.8), (2.66, y, 3.9)], 0.026, 0.05, 12)
        p.pipe("steel", [(-2.66, y, -5.6), (-2.60, y, -5.5), (-2.60, y, -1.85), (-2.66, y, -1.75)], 0.026, 0.05, 12)
    for k, (x, y, z, long) in enumerate(((2.60, 1.95, -3.4, 0.9), (2.60, 0.95, -1.8, 0.55), (2.60, 1.95, -0.2, 1.3), (2.60, 0.95, 1.4, 0.6), (-2.60, 1.95, -3.5, 1.1), (-2.60, 0.95, -2.0, 0.5))):
        s = -1 if x > 0 else 1
        hoop(p, "steel", at(x, y, z, 90, FACE), 0.052, 0.009, 18, 6)
        low = max(0.03, y - 0.06 - long)
        strap(p, [(x + s * 0.01, y - 0.05, z), (x + s * 0.03, y - 0.05 - long * 0.5, z + 0.02), (x + s * 0.05, low, z + 0.03)] + ([(x + s * 0.5, 0.012, z + 0.10)] if low < 0.1 else []))
        pod(p, "steel", at(x + s * 0.02, y - 0.22, z, 90 * s), (0.075, 0.11, 0.025), 0.012, 0.008, 0.002, 3, 2)
    for x, z, turn, long in ((-0.72, -0.5, 12, 1.1), (0.72, 0.9, -20, 0.8), (2.05, -2.4, 40, 0.9), (-0.72, 2.6, -8, 0.7)):  # and what lay on the floor of the same
        q = at(x, 0.008, z, turn)
        strap(p, [q @ shapes.Vector(v) for v in ((0, 0, 0), (0.10, 0, long * 0.4), (-0.06, 0, long * 0.75), (0.02, 0, long))])
        pod(p, "steel", q @ at(0, 0, 0, 0, UP), (0.09, 0.13, 0.035), 0.015, 0.01, 0.002, 3, 2)
    # Overhead: broad pans, two lamps the length of the hold, and what runs from the plant to her nose.
    p.box("shadow", at(0, 3.50, -0.65), (5.86, 0.05, 17.9), 0)
    for x in (-1.95, 0.0, 1.95):
        for k in range(5):
            shell(p, "hull", at(x, 3.42, -5.9 + (k + 0.5) * 1.99, 0, 90), (1.84, 1.93, 0.10), 0.12, 0.03)
    for x in (-0.98, 0.98):
        pod(p, "iron", at(x, 3.40, -0.95, 0, 90), (0.20, 8.6, 0.07), 0.05, 0.02, 0.004, 3, 3)
        p.box("strip", at(x, 3.325, -0.95), (0.085, 0.03, 8.2), 0.010)
    for x, q, m in ((2.35, 0.075, "pipe"), (2.16, 0.045, "copper"), (-2.35, 0.060, "pipe")):
        p.pipe(m, [(x, 3.24, -6.0), (x, 3.24, 4.2)], q, 0.1, 16)
        for z in (-4.9, -2.65, -0.4, 1.85, 3.6):
            p.box("iron", at(x, 3.32, z), (q * 2.6, 0.12, 0.07), 0.012)
    # The two walls across her.
    bulkhead(p, -6.0, "hull", 0.24)
    hazard(p, at(0, 2.36, -5.872), 1.5, 0.16, 0.20)
    flame(p, at(1.02, 1.52, -5.875), 0.10)
    bulkhead(p, 4.20, "liner_dark")
    # The plant's own room: thick pale blocks to stop what comes off it, and pipes that carried its heat up to the fins.
    for s in (-1, 1):
        for k in range(3):
            for j in range(4):
                shell(p, "bone", at(s * 1.86, 0.31 + j * 0.62, -6.66 - k * 1.02, -90 * s), (0.99, 0.59, 0.30), 0.05, 0.03)
        p.box("iron", at(s * 2.10, 1.3, -7.7), (0.10, 2.7, 3.2), 0)
    for k in range(4):
        for j in range(4):
            shell(p, "bone", at(-1.38 + k * 0.92, 0.31 + j * 0.62, -9.30), (0.89, 0.59, 0.30), 0.05, 0.03)
    p.box("liner_dark", at(0, 2.58, -7.7), (3.9, 0.12, 3.4), 0.02)
    p.box("strip", at(0, 2.50, -6.55), (1.1, 0.03, 0.07), 0.01)
    for s in (-1, 1):
        p.pipe("copper", [(s * 0.62, 0.40, -8.95), (s * 0.62, 1.70, -8.95), (s * 1.30, 1.95, -8.95), (s * 1.30, 2.55, -8.95)], 0.055, 0.16, 16)
        for y in (0.75, 1.40):
            p.lathe("bronze", at(s * 0.62, y, -8.95), [(0.055, -0.05), (0.085, -0.05), (0.085, 0.05), (0.055, 0.05)], 18)
    # Where the crew sat. Clean, or it was.
    lined(p, r, 1, 4.35, 8.25, 2.5, ("liner", "ceramic"), 3)
    lined(p, r, -1, 4.35, 5.25, 2.5, ("ceramic",), 1)
    lined(p, r, -1, 7.15, 8.25, 2.5, ("liner",), 1)
    q = at(-2.90, 0, 6.2, 90)
    shell(p, "liner_dark", q @ at(0, 0.28, 0), (1.85, 0.50, 0.12), 0.06, 0.03)
    shell(p, "ceramic", q @ at(0, 0.86, 0), (1.85, 0.60, 0.11), 0.12, 0.04)
    shell(p, "ceramic", q @ at(0, 2.27, 0), (1.85, 0.44, 0.11), 0.12, 0.04)
    moulded(p, "frame", at(-2.90, 0, 0, -90), moved(rounded(PANE[2] + 0.26, PANE[3] + 0.24, PANE[4] + 0.10, 7), PANE[0], PANE[1]), 0.14, [pane_hole(0.01)], 0.025)
    p.box("glass", at(-3.02, PANE[1], PANE[0]), (0.03, PANE[3] + 0.06, PANE[2] + 0.06), 0)
    p.box("window", at(-2.93, PANE[1] + PANE[3] / 2 - 0.05, PANE[0]), (0.06, 0.05, PANE[2] - 0.36), 0.015)
    p.box("shadow", at(0, 2.66, 6.3), (5.8, 0.08, 4.0), 0)
    for x in (-1.45, 1.45):
        for z in (5.3, 7.25):
            shell(p, "liner", at(x, 2.58, z, 0, 90), (2.76, 1.86, 0.10), 0.14, 0.03)
    p.box("window", at(-0.02, 2.545, 6.2), (0.10, 0.03, 2.4), 0.010)
    p.box("liner_dark", at(0, 1.32, 8.36), (5.8, 2.7, 0.10), 0.01)
    # What she was flown by: one band of glass bent round whoever stood there, dead now, on a sill that grows out of her nose.
    for k in range(-3, 4):
        x, z = 2.55 * math.sin(k * 0.29) * 0.98, 8.28 - 0.98 * (1 - math.cos(k * 0.29)) * 1.1
        q = at(x, 1.40, z, 180 + k * 16.6, -10)
        pod(p, "liner_dark", q @ at(0, 0, -0.04), (0.80, 0.86, 0.10), 0.05, 0.03, 0.008, 4, 3)
        p.box("wet", q @ at(0, 0.02, 0.064), (0.745, 0.66, 0.008), 0.003)
        loft(p, "liner", at(x, 0.0, z - 0.02, 180 + k * 16.6) @ at(0, 0, 0, 0, UP), [(0.86, 0.20, 0.03, 0), (0.80, 0.20, 0.03, 0.55), (0.80, 0.44, 0.05, 0.84), (0.80, 0.44, 0.05, 0.92), (0.80, 0.24, 0.04, 0.98)], n=3)
    for x in (-0.98, -0.46, 0.46, 0.98):  # a grip for each hand
        p.lathe("rubber", at(x, 0.92, 7.80 - abs(x) * 0.10), [(0, 0), (0.055, 0), (0.045, 0.025), (0.014, 0.05), (0.013, 0.11), (0.026, 0.13), (0.030, 0.17), (0.022, 0.21), (0, 0.22)], 16)
    stand(p, -0.72, 6.95)
    stand(p, 0.72, 6.95)
    # A bench, the locker under it, and by the window a hook. It is the size of the ring on a cup.
    pod(p, "liner", at(2.45, 0.0, 6.0, 0, UP), (0.76, 2.3, 0.44), 0.08, 0.04, 0.01, 4, 3)
    pod(p, "cloth", at(2.45, 0.44, 6.0, 0, UP), (0.70, 2.2, 0.09), 0.08, 0.05, 0.01, 4, 4)
    p.box("iron", at(-2.80, 1.52, 5.22), (0.05, 0.11, 0.06), 0.012)
    p.pipe("bronze", [(-2.78, 1.54, 5.22), (-2.71, 1.52, 5.22), (-2.68, 1.46, 5.22), (-2.65, 1.50, 5.22)], 0.007, 0.02, 8)
    wear_rims(p, 0.010, 0.02)
    return lean(p)


def door():
    """It stands across x and slides towards her tail."""
    p = Piece("DrayHatch")
    w, h = HATCH[1] + 0.22, HATCH[2] + 0.18
    moulded(p, "liner_dark", at(0, 0, 0, 90), moved(rounded(w, h, HATCH[3] + 0.09, 7), 0, HATCH[2] / 2), 0.11, (), 0.02)
    for s in (-1, 1):
        q = at(0, 0, 0, 90 * s)
        moulded(p, "accent", q @ at(0, 0, 0.058), moved(rounded(HATCH[1] - 0.26, HATCH[2] - 0.30, HATCH[3] - 0.08, 7), 0, HATCH[2] / 2), 0.035, (), 0.014)
        for y in (0.52, 1.02, 1.52):
            pod(p, "frame", q @ at(0, y, 0.066), (HATCH[1] - 0.62, 0.16, 0.030), 0.05, 0.014, 0.003, 4, 3)
        hazard(p, q @ at(0, 0.22, 0.078), HATCH[1] - 0.66, 0.11, 0.16)
        grab(p, q @ at(0.46, 1.78, 0.07), 0.34, 0.07, 0.016)
    wear_rims(p, 0.010, 0.01)
    return lean(p)


def boss():
    """What her wheel turns in: a casting on her side. The wheel stands 0.30 out at 1.12 up, as on any post."""
    p = Piece("HatchBoss")
    q = at(0, 1.12, 0)
    moulded(p, "iron", q @ at(0, -0.02, -0.08), octagon(0.62, 0.70, 0.13, 0.04), 0.12, (), 0.03)
    pod(p, "hull", q @ at(0, 0, -0.03), (0.42, 0.44, 0.17), 0.12, 0.05, 0.02, 5, 5)
    p.lathe("frame", q @ at(0, 0, 0.13, 0, FACE), [(0, -0.02), (0.165, -0.02), (0.165, 0.018), (0.150, 0.030), (0.070, 0.036), (0.062, 0.085), (0.050, 0.095), (0, 0.095)], 30)
    for k in range(4):
        bolt_head(p, q @ at((-1, 1)[k % 2] * 0.225, (-0.265, 0.225)[k // 2], -0.02, 0, FACE), 0.026, "steel", 8)
    p.pipe("iron", [(-0.18, 1.12, 0.03), (-0.44, 1.12, 0.03), (-0.44, 1.12, -0.16)], 0.045, 0.08, 14)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def plant_seat():
    """What the plant stands in: a ring let into the floor with three jaws on it, and a post beside it for whoever minds it. It faces +z."""
    p = Piece("PlantSeat")
    p.lathe("iron", at(), [(0, 0), (0.66, 0), (0.66, 0.05), (0.60, 0.09), (0.46, 0.10), (0.44, 0.125), (0.0, 0.125)], 40)
    p.lathe("bronze", at(), [(0.0, 0.10), (0.22, 0.10), (0.22, 0.128), (0.0, 0.128)], 28)
    for k in range(3):
        q = at(0, 0, 0, k * 120 + 60)
        pod(p, "frame", q @ at(0, 0.02, 0.56, 0, UP), (0.24, 0.26, 0.20), 0.05, 0.03, 0.006, 4, 3)
        p.slab("steel", q @ at(0, 0, 0, 90), soften([(-0.62, 0.20), (-0.47, 0.20), (-0.405, 0.27), (-0.405, 0.36), (-0.47, 0.36), (-0.62, 0.27)], 0.015, 2), 0.13, 0.008)
        bolt_head(p, q @ at(0, 0.225, 0.60), 0.026, "steel", 8)
    for a in (30, 150, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        bolt_head(p, at(c * 0.55, 0.092, s * 0.55), 0.026, "steel", 8)
    # The post, and the thick lead that joins the two under a plate.
    p.box("iron", at(0.68, 0.035, 0), (0.42, 0.07, 0.30), 0.02)
    loft(p, "hull", at(0.72, 0.0, 0.0, 0, UP), [(0.46, 0.34, 0.08, 0.0), (0.44, 0.32, 0.08, 0.06), (0.40, 0.24, 0.06, 0.12), (0.40, 0.24, 0.06, 1.14), (0.36, 0.20, 0.05, 1.18)], n=4)
    pod(p, "liner_dark", at(0.72, 0.66, 0.115), (0.35, 0.20, 0.035), 0.04, 0.014, 0.003, 4, 3)
    pod(p, "shell_dark", at(0.72, 0.99, 0.115), (0.30, 0.26, 0.05), 0.04, 0.018, 0.004, 4, 3)
    louvres(p, at(0.72, 0.36, 0.118), 0.26, 0.22, 5, "liner_dark")
    wear_rims(p, 0.007, 0.006)
    return lean(p)


def switch():
    """A handle that is thrown up or down. It turns about x at its foot."""
    p = Piece("SeatSwitch")
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.055), (0.030, -0.055), (0.030, 0.055), (0, 0.055)], 16)
    p.pipe("steel", [(0, 0, 0.01), (0, 0, 0.13)], 0.012, 0.02, 10)
    p.lathe("red", at(0, 0, 0.13, 0, FACE), [(0, -0.03), (0.018, -0.03), (0.026, 0.0), (0.026, 0.05), (0.016, 0.065), (0, 0.066)], 16)
    return lean(p)


def ticker():
    """The plant itself: a squat drum that has been warm for a century, ribbed all round to lose its heat, with two pistons beside it that
    touch nothing, and three hoops to take hold of."""
    p = Piece("Ticker")
    p.lathe("bronze", at(), [(0, 0), (0.33, 0), (0.35, 0.02), (0.35, 0.10), (0.27, 0.13), (0.27, 0.62), (0.34, 0.65), (0.34, 0.71), (0.24, 0.76), (0, 0.76)], 44)
    for k in range(30):
        if k % 10 in (0,):
            continue
        q = at(0, 0, 0, k * 12)
        p.slab("shell_dark", q @ at(0, 0.375, 0.298), soften([(-0.004, -0.235), (0.004, -0.235), (0.004, 0.235), (-0.004, 0.235)], 0.001, 1), 0.075, 0.002)
    p.lathe("ceramic", at(), [(0, 0.75), (0.23, 0.75), (0.23, 0.80), (0.19, 0.86), (0.10, 0.885), (0, 0.885)], 36)
    p.lathe("heart", at(), [(0.232, 0.757), (0.238, 0.757), (0.238, 0.772), (0.232, 0.772)], 40)
    flame(p, at(0, 0.67, 0.335), 0.05)
    for s in (-1, 1):  # the pistons, in their bottles
        q = at(s * 0.12, 0.88, 0)
        p.lathe("steel", q, [(0, -0.02), (0.085, -0.02), (0.085, 0.03), (0.060, 0.05), (0.060, 0.11), (0.075, 0.13), (0.075, 0.24), (0.050, 0.275), (0, 0.28)], 26)
        for k in range(6):
            a = k * math.tau / 6
            bolt_head(p, q @ at(0.072 * math.cos(a), 0.03, 0.072 * math.sin(a)), 0.008, "steel", 6)
    p.pipe("copper", [(-0.12, 1.15, 0), (-0.12, 1.21, 0), (0.12, 1.21, 0), (0.12, 1.15, 0)], 0.016, 0.05, 12)
    for k in range(3):
        q = at(0, 0, 0, k * 120)
        p.pipe("red", [q @ shapes.Vector(v) for v in ((-0.17, 0.68, 0.30), (-0.17, 0.72, 0.42), (0.17, 0.72, 0.42), (0.17, 0.68, 0.30))], 0.017, 0.05, 12)
        girder(p, "frame", q @ shapes.Vector((0, 0.06, 0.325)), q @ shapes.Vector((0, 0.68, 0.325)), 0.07, 0.05, 0.012, 0.005)
    wear_rims(p, 0.005, 0.004)
    return lean(p)


def pallet():
    """Metal as it went out: cast pigs, each wide below and narrow above, laid head to tail and chained down on a sledge."""
    p, r = Piece("Pallet"), random.Random(8)
    for x in (-0.42, 0.0, 0.42):
        girder(p, "frame", (x, 0.055, -0.56), (x, 0.055, 0.56), 0.12, 0.10, 0.02, 0.008)
    for z in (-0.40, 0.0, 0.40):
        p.box("iron", at(0, 0.118, z), (1.12, 0.035, 0.14), 0.01)
    for j in range(3):  # each layer across the one below
        turn, n = (0, 90)[j % 2], 6
        for k in range(n):
            q = at(0, 0.225 + j * 0.172, 0, turn) @ at(-0.46 + k * 0.184 + r.uniform(-0.006, 0.006), 0, r.uniform(-0.018, 0.018), r.uniform(-1.2, 1.2), 0, 180 * (k % 2))
            p.slab("steel" if r.random() < 0.8 else "iron", q, soften([(-0.106, -0.080), (0.106, -0.080), (0.068, 0.080), (-0.068, 0.080)], 0.022, 3), 1.05, 0.024)
            for z in (-0.36, 0.36):  # the notch it was lifted by
                p.box("shadow", q @ at(0, 0.079, z), (0.07, 0.006, 0.05), 0.002)
    for z in (-0.30, 0.30):
        for a, b in (((-0.575, 0.06, z), (-0.575, 0.668, z)), ((0.575, 0.06, z), (0.575, 0.668, z)), ((-0.575, 0.668, z), (0.575, 0.668, z))):
            girder(p, "rubber", a, b, 0.012 if a[0] == b[0] else 0.055, 0.055 if a[0] == b[0] else 0.012, 0.003, 0.002)
        pod(p, "steel", at(0.30, 0.674, z, 0, UP), (0.12, 0.09, 0.03), 0.015, 0.01, 0.002, 3, 2)
    wear_rims(p, 0.006, 0.004)
    return lean(p)


def bollard():
    """Two stout posts on one foot, and the last turns of the line round them."""
    p, r = Piece("Bollard"), random.Random(3)
    moulded(p, "iron", at(0, 0.04, 0, 0, UP), octagon(0.62, 1.10, 0.14, 0.04), 0.09, (), 0.02)
    for s in (-1, 1):
        p.lathe("frame", at(0, 0, s * 0.27), [(0, 0.05), (0.19, 0.05), (0.155, 0.12), (0.145, 0.95), (0.20, 1.02), (0.20, 1.10), (0.14, 1.15), (0, 1.15)], 30)
        for x in (-1, 1):
            bolt_head(p, at(x * 0.22, 0.086, s * 0.44), 0.032, "steel", 8)
    for k in range(4):  # figure of eight, laid one on another
        y, d = 0.36 + k * 0.165, 1 if k % 2 else -1
        pts = []
        for t in range(29):
            a = t / 28 * math.tau
            pts.append((d * 0.245 * math.sin(a * 2) * 0.98, y + 0.02 * math.sin(a), 0.50 * math.cos(a)))
        p.pipe("bone" if k == 2 else "rubber", pts, 0.078, 0.05, 14)
    wear_rims(p, 0.008, 0.006)
    return lean(p)


def roof():
    """A broad piece of the ship as it is seen from a long way off: 32 by 26."""
    p, r = Piece("RoofFar"), random.Random(77)
    p.box("iron", at(0, 0, 0), (32, 26, 0.5), 0)
    xs, ys = (-16, -7.5, 1.2, 9.0, 16), (-13, -4.6, 3.6, 13)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for j, (c, d) in enumerate(zip(ys, ys[1:])):
            q, w, h = at((a + b) / 2, (c + d) / 2, 0.5), b - a - 0.35, d - c - 0.35
            p.slab(r.choice(("hull", "hull", "frame", "oxide", "bone")), q, octagon(w, h, r.uniform(0.6, 1.6), 0.2), 0.6, 0.14)
            kind = r.random()
            if kind < 0.35:
                for k in range(5):
                    p.box("iron", q @ at(0, (k - 2) * h / 6.5, 0.4), (w * 0.7, h / 14, 0.5), 0.08)
            elif kind < 0.6:
                p.slab("frame", q @ at(w * 0.1, -h * 0.08, 0.5), octagon(w * 0.55, h * 0.55, 0.6, 0.2), 0.7, 0.14)
            elif kind < 0.75:
                p.lathe("iron", q @ at(0, 0, 0.2, 0, FACE), [(0, 0), (w * 0.28, 0), (w * 0.28, 0.9), (w * 0.22, 1.2), (w * 0.20, 0.7), (0, 0.7)], 28)
    p.box("frame", at(0, -12.6, 0.9), (32, 0.8, 1.6), 0.15)
    p.pipe("pipe", [(-16, 11.6, 1.3), (16, 11.6, 1.3)], 0.45, 0.2, 14)
    return lean(p)


def bow():
    """The end of her: 118 across, 150 high, drawn with its flat back at z = 0 and its nose at +z."""
    p = Piece("BowFar")
    loft(p, "hull", at(), [(118, 150, 14, 0), (118, 150, 14, 22), (104, 118, 18, 46), (70, 66, 16, 66), (66, 60, 16, 67)], n=2)
    for y, h in ((-44, 9), (-12, 6), (26, 11), (54, 5)):
        loft(p, "frame", at(0, y, 0), [(121, h, 1.5, 0), (121, h, 1.5, 21), (108, h * 0.8, 1.5, 40)], n=2)
    for x in (-38, 0, 38):
        loft(p, "oxide" if x else "iron", at(x, 0, 0), [(9, 152.5, 1.5, 0), (9, 152.5, 1.5, 21.5), (7, 124, 1.5, 43)], n=2)
    p.lathe("iron", at(0, 0, 66, 0, FACE), [(0, 0), (24, 0), (24, 7), (20, 9), (16, 4), (0, 4)], 48)
    return lean(p)


def house():
    """What stands on her back: a block of it with rows of dark windows, and masts. 44 long by 26 by 20 high, its foot at 0."""
    p, r = Piece("HouseFar"), random.Random(5)
    for w, d, y0, y1, m in ((26, 44, 0, 7, "hull"), (22, 36, 7, 13, "bone"), (17, 24, 13, 18, "hull"), (11, 14, 18, 21, "frame")):
        loft(p, m, at(0, y0, 0, 0, UP), [(w, d, 2.2, 0), (w, d, 2.2, y1 - y0 - 0.6), (w - 1.2, d - 1.2, 1.8, y1 - y0)], n=2)
    for w, d, y in ((22, 36, 10.2), (17, 24, 15.6)):
        for s in (-1, 1):
            p.box("shadow", at(s * w / 2, y, 0), (0.3, 1.1, d - 6), 0.1)
            for k in range(int((d - 6) / 2.4)):
                p.box("frame", at(s * w / 2, y, -d / 2 + 4 + k * 2.4), (0.5, 1.5, 0.35), 0.05)
        p.box("shadow", at(0, y, d / 2), (w - 6, 1.1, 0.3), 0.1)
    for x, z, h in ((3, -4, 22), (-4, 3, 13), (0, 17, 12), (-8, -15, 16)):
        p.pipe("steel", [(x, 6, z), (x, 20 + h, z)], 0.28, 0.1, 10)
        for k in range(2):
            p.pipe("steel", [(x - 2.5 + k, 14 + h * (0.6 + 0.3 * k), z), (x + 2.5 - k, 14 + h * (0.6 + 0.3 * k), z)], 0.16, 0.1, 8)
    p.lathe("bone", at(6, 21, 6, 40, -50), [(0, 0), (1.0, 0.2), (3.6, 1.4), (4.6, 2.5), (4.4, 2.6), (3.4, 1.7), (0.8, 0.6), (0, 0.5)], 32)
    return lean(p)


if __name__ == "__main__":
    for k, (soft, fine, near, makes) in enumerate(((0.02, 1.0, 0.6, (hull,)), (0.012, 0.6, 0.35, (inside, door)), (0.010, 0.3, 0.12, (boss, plant_seat, switch, ticker, pallet, bollard)), (0.1, 6.0, 5.0, (roof, bow, house)))):
        if k == 0:
            start(soft=soft, grid=fine, near=near)
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        for make in makes:
            make()
    export(sys.argv[sys.argv.index("--") + 1])
