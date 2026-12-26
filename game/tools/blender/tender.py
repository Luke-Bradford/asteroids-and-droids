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
KEEP |= {"DrayHull": 0.75, "DrayInside": 0.85, "RoofFar0": 0.7, "RoofFar1": 0.7, "RoofFar2": 0.7, "RoofTrunk": 0.8, "RoofTanks": 0.8, "RoofWell": 0.8, "BowFar": 0.8, "HouseFar": 0.8, "Pallet": 0.6, "Ticker": 0.75}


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
    # Plate over it, in lengths between the ribs: dark, but for the few that were changed late and never painted to match.
    say = lambda where, *a, **k: set_down(p, where, lambda: scale(p, r, *a, **k))
    spans = [(a + 0.20, b - 0.20) for a, b in zip(RIBS, RIBS[1:])]
    for n, (a, b) in enumerate(spans):
        if n == 2:  # the hatch
            say(left(), a, 0.12, -0.42, 1.55, "hull", 0.18, "plain")
            say(left(), a, 0.12, 1.55, 3.55, "iron", 0.18, "ribs")
            say(left(), 0.16, 2.46, 2.62, 3.55, "bone", 0.18, "plain")
            say(left(), 2.42, b, 1.75, 3.55, "hull", 0.16, "plain")
            say(left(), 2.42, b, -0.42, 0.55, "oxide", 0.16, "plain")
        elif n == 3:  # the cabin
            say(left(), a, 5.22, -0.42, 1.45, "hull", 0.18, "plain")
            say(left(), a, 5.22, 1.45, 3.55, "frame", 0.18, "step")
            say(left(), 5.22, b, -0.42, 1.02, "iron", 0.18, "plain")
            say(left(), 5.22, b, 2.22, 3.55, "hull", 0.18, "plain")
            say(left(), 7.20, b, 1.02, 2.22, "hull", 0.16, "plain")
        else:
            say(left(), a, b, -0.42, 1.62, ("iron", "hull")[n % 2], 0.20, ("ribs", "plain")[n % 2])
            say(left(), a, b, 1.62, 3.55, ("frame", "hull")[n % 2], 0.20, ("patch", "step")[n % 2])
        say(right(), -b, -a, -0.42, 1.60, ("hull", "iron", "bone", "hull")[n], 0.20, ("plain", "ribs", "step", "plain")[n])
        say(right(), -b, -a, 1.60, 3.55, ("frame", "hull", "hull", "iron")[n], 0.20, ("ribs", "plain", "plain", "patch")[n])
        for x0, x1 in ((-2.85, 0.0), (0.0, 2.85)):
            say(at(0, TOP, 0, 0, UP), x0, x1, -b, -a, r.choice(("hull", "frame", "hull", "iron")), 0.18, r.choice(("plain", "step", "ribs")))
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
    nose = []
    for k in range(17):
        e = 1 - (1 - (k / 16) ** 1.9) ** 0.62 if k < 16 else 0.62
        e = min(e, 0.62) / 0.62
        nose.append((6.1 - 2.5 * e, 4.2 - 1.45 * e, 0.62 + 0.72 * e, 8.35 + 3.4 * k / 16, 0, 1.55 - 0.20 * e))
    loft(p, "hull", at(), nose, n=16)
    for z0, big in ((8.75, 1.0), (9.75, 0.985)):  # two bands round it, let in where its plates meet
        loft(p, "frame", at(), [(6.02 * big, 4.13 * big, 0.66, z0 - 0.09, 0, 1.55), (6.16 * big, 4.27 * big, 0.70, z0 - 0.06, 0, 1.55), (6.16 * big, 4.27 * big, 0.70, z0 + 0.06, 0, 1.55), (6.02 * big, 4.13 * big, 0.66, z0 + 0.09, 0, 1.55)], n=14)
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
        p.lathe("hull", at(sx * 1.45, LOW - 0.98, -0.6, 0, FACE), dome + [(0.72, 6.3)] + [(math.cos(t * math.pi / 12) * 0.72, 6.3 + math.sin(t * math.pi / 12) * 0.5) for t in range(1, 7)], 40)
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
    grab(p, left(z - 1.42, 1.12, 0.30) @ at(0, 0, 0, 0, 0, 90), 1.5, 0.13, 0.028, "line")
    grab(p, left(z + 1.62, 2.20, 0.30) @ at(0, 0, 0, 0, 0, 90), 0.8, 0.13, 0.028, "line")
    p.pipe("line", [(-X - 0.10, 0.72, 3.6), (-X - 0.46, 0.72, 3.6), (-X - 0.46, 0.72, 7.9), (-X - 0.10, 0.72, 7.9)], 0.028, 0.10, 12)
    for q in (4.7, 5.8, 6.9):
        girder(p, "iron", (-X - 0.20, 0.72, q), (-X - 0.46, 0.72, q), 0.06, 0.08, 0.015, 0.006)
    # A plate over the foot of it, for boots: bare steel, and bolted on because the paint never lasted.
    shell(p, "steel", left(z, -0.1025, 0.332), (0.92, 0.085, 0.014), 0.03, 0.004)
    for x in (-0.40, 0.0, 0.40):
        bolt_head(p, left(z + x, -0.1025, 0.339) @ at(0, 0, 0, 0, FACE), 0.014, "iron", 8)
    # The window, deep in its frame.
    pz, py, pw, ph, pc = PANE
    moulded(p, "frame", left(0, 0, 0.10), moved(rounded(pw + 0.44, ph + 0.44, pc + 0.18, 7), pz, py), 0.26, [pane_hole(0.02)], 0.05)
    # What the line is fast to, and the two like it that hold nothing.
    tie(p, left(z, -0.36, 0.22), 0.30)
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
    """She was flown standing, in a hard suit: a post out of the floor with a padded back on it to lean against, a ledge to take the weight,
    and two bands over the shoulders."""
    q = at(x, 0.0, z, 0, -8)
    post = at(x, 0, z, 0, UP)
    loft(p, "iron", post, [(0.40, 0.40, 0.16, 0.0, 0, 0.14), (0.34, 0.34, 0.14, 0.04, 0, 0.14), (0.17, 0.19, 0.07, 0.14, 0, 0.17), (0.13, 0.15, 0.06, 0.40, 0, 0.21), (0.14, 0.16, 0.06, 0.72, 0, 0.25), (0.20, 0.12, 0.05, 0.98, 0, 0.27), (0.18, 0.09, 0.04, 1.20, 0, 0.275), (0.15, 0.07, 0.03, 1.27, 0, 0.27), (0.08, 0.03, 0.012, 1.30, 0, 0.26)], n=8)
    pod(p, "iron", q @ at(0, 1.02, -0.075, 180), (0.22, 0.52, 0.075), 0.09, 0.055, 0.006, 7, 6)  # where the post is let into it
    # The back: a dished shell, wider at the shoulder, its rim turned forward.
    shape = [(0.17, 0.74), (0.20, 0.80), (0.20, 0.96), (0.215, 1.12), (0.26, 1.28), (0.275, 1.40), (0.24, 1.49), (0.13, 1.53)]
    outline = soften([(a, b) for a, b in shape] + [(-a, b) for a, b in reversed(shape)], 0.05, 4)
    moulded(p, "frame", q @ at(0, 0, -0.03), outline, 0.055, (), 0.024)
    for y, w, h in ((0.86, 0.32, 0.19), (1.08, 0.33, 0.20), (1.33, 0.42, 0.24)):
        pod(p, "cloth", q @ at(0, y, -0.005), (w, h, 0.075), 0.08, 0.055, 0.010, 7, 6)
        for s in (-1, 1):  # what holds it on, from behind
            bolt_head(p, q @ at(s * w * 0.34, y, -0.055, 180, FACE), 0.016, "steel", 8)
    pod(p, "cloth", q @ at(0, 0.70, 0.05, 0, UP), (0.34, 0.20, 0.07), 0.08, 0.045, 0.010, 7, 5)  # the ledge
    # The harness: two bands made fast low on the back, up over the shoulder, and set in the curl they were dropped in.
    for s in (-1, 1):
        end = 0.34 if s * x > 0 else 0.20
        path = ((1.20, -0.066), (1.44, -0.070), (1.515, -0.058), (1.545, -0.025), (1.545, 0.030), (1.50, 0.078), (1.36, 0.105), (1.36 - end * 0.5, 0.112), (1.36 - end, 0.10 + 0.03 * s))
        for (y0, z0), (y1, z1) in zip(path, path[1:]):
            p.box("line", q @ at(s * 0.115, (y0 + y1) / 2, (z0 + z1) / 2, 0, math.degrees(math.atan2(z1 - z0, y1 - y0))), (0.052, math.hypot(y1 - y0, z1 - z0) + 0.006, 0.007), 0.002)
        bolt_head(p, q @ at(s * 0.115, 1.22, -0.070, 180, FACE), 0.013, "steel", 8)
        pod(p, "steel", q @ at(s * 0.115, 1.36 - end, 0.11 + 0.03 * s), (0.07, 0.09, 0.02), 0.012, 0.008, 0.002, 3, 2)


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
        # A century has set the webbing in whatever curl it had: it stands off the wall, weight or none.
        out = [(0.01, 0.0), (0.05, 0.16), (0.13, 0.33), (0.20, 0.52), (0.21, 0.70), (0.14, 0.86), (0.03, 0.97)]
        strap(p, [(x + s * (0.02 + o * 1.15), max(0.04, y - 0.05 - long * d), z + 0.05 * math.sin(d * 5 + k)) for o, d in out])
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
        for z0 in (-5.855, 4.085):  # a collar where it goes through each wall
            p.lathe("iron", at(x, 3.24, z0, 0, FACE), [(q * 0.9, -0.03), (q * 1.9, -0.03), (q * 1.9, 0.03), (q * 0.9, 0.03)], 20)
        for z in (-4.9, -2.65, -0.4, 1.85, 3.6):
            p.box("iron", at(x, 3.32, z), (q * 2.6, 0.12, 0.07), 0.012)
    # The two walls across her.
    bulkhead(p, -6.0, "hull", 0.24)
    hazard(p, at(0, 2.36, -5.872), 1.5, 0.16, 0.20)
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
        # Each ends in a cup that the drum is pushed back into, and drawn out of.
        p.lathe("bronze", at(s * 0.17, 0.42, -8.63, 0, FACE), [(0.0, 0.0), (0.075, 0.0), (0.085, 0.02), (0.085, 0.13), (0.110, 0.16), (0.110, 0.19), (0.060, 0.19), (0.055, 0.10), (0.0, 0.10)], 24)
        p.pipe("copper", [(s * 0.17, 0.42, -8.58), (s * 0.17, 0.42, -8.86), (s * 0.62, 0.42, -8.95), (s * 0.62, 1.70, -8.95), (s * 1.30, 1.95, -8.95), (s * 1.30, 2.55, -8.95)], 0.055, 0.16, 16)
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
    # What she was flown by: one band of glass bent round whoever stood there, dead now, in one long casting that grows out of her nose.
    def along(rows, mat, turns=26, reach=2.66):
        """The same section carried round the bend from wall to wall. Each of rows: (deep, high, corner, in, up)."""
        deep, high, corner, into, y = rows
        cuts = []
        for k in range(turns + 1):
            x = -reach + 2 * reach * k / turns
            back = 8.28 - 0.34 * (x / reach) ** 2 - 0.10 * (x / reach) ** 6
            cuts.append((deep, high, corner, x, -(back - into), y))
        loft(p, mat, at(0, 0, 0, 90), cuts, n=5)
    along((0.34, 0.80, 0.10, 0.20, 0.42), "liner_dark")  # its foot, set back
    along((0.78, 0.17, 0.08, 0.40, 0.90), "liner")       # the sill, as deep as a forearm
    along((0.16, 0.62, 0.06, 0.16, 1.32), "shell_dark")  # what the glass is let into
    along((0.05, 0.46, 0.02, 0.25, 1.34), "shadow")      # the glass
    along((0.42, 0.13, 0.06, 0.24, 1.70), "liner")       # and a brow over it, to keep the lamp off
    along((0.05, 0.05, 0.02, 0.80, 0.93), "rubber")      # the lip hands lay on
    for s in (-1, 1):  # a cheek at each end of it, that takes it into the wall
        loft(p, "liner", at(s * 2.70, 0, 0, 90 * s), [(1.10, 1.92, 0.16, 0.0, -s * 7.92, 0.93), (1.10, 1.92, 0.16, 0.10, -s * 7.92, 0.93), (1.06, 1.88, 0.14, 0.13, -s * 7.92, 0.93)], n=8)
    for x in (-0.98, -0.46, 0.46, 0.98):  # a hollow for each hand, pressed into the sill
        pod(p, "rubber", at(x, 0.975, 7.78, 0, UP), (0.20, 0.27, 0.030), 0.09, 0.024, 0.004, 6, 5)
        pod(p, "liner_dark", at(x, 1.000, 7.79, 0, UP), (0.11, 0.17, 0.022), 0.05, 0.018, 0.003, 5, 4)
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
    # It is the end of a rib of the ship herself: deep at its foot, running back along the floor to the wall.
    loft(p, "hull", at(0.72, 0.0, 0.0, 0, UP), [(0.47, 1.16, 0.10, 0.0, 0, 0.460), (0.46, 1.14, 0.10, 0.06, 0, 0.455), (0.45, 0.98, 0.10, 0.20, 0, 0.375), (0.44, 0.70, 0.10, 0.38, 0, 0.235), (0.43, 0.46, 0.10, 0.56, 0, 0.115),
                                               (0.42, 0.32, 0.09, 0.74, 0, 0.045), (0.41, 0.26, 0.09, 0.92, 0, 0.015), (0.40, 0.24, 0.09, 1.08, 0, 0.010), (0.37, 0.19, 0.08, 1.16, 0, 0.025), (0.28, 0.10, 0.04, 1.19, 0, 0.04)], n=9)
    for y, back in ((0.30, 0.80), (0.16, 0.98)):
        pod(p, "iron", at(0.72, y, -0.10 - back * 0.5, 90), (0.10, 0.05, 0.236), 0.02, 0.01, 0.004, 3, 3)
    pod(p, "liner_dark", at(0.72, 0.66, 0.108), (0.26, 0.40, 0.040), 0.05, 0.014, 0.003, 4, 3)
    pod(p, "shell_dark", at(0.72, 0.99, 0.115), (0.30, 0.26, 0.05), 0.04, 0.018, 0.004, 4, 3)
    p.pipe("rubber", [(0.72, 0.10, -0.90), (0.72, 0.10, -1.45)], 0.055, 0.12, 16)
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
    rib = [(0.255, 0.105), (0.318, 0.115), (0.350, 0.20), (0.366, 0.33), (0.362, 0.45), (0.338, 0.56), (0.300, 0.635), (0.255, 0.655)]
    for k in range(40):
        p.slab("shell_dark", at(0, 0, 0, k * 9) @ at(0.005, 0, 0, -90) @ at(0, 0, 0), soften([(a, b) for a, b in rib], 0.012, 2), 0.010, 0.002)
    p.lathe("frame", at(), [(0, 0.74), (0.225, 0.74), (0.235, 0.755), (0.235, 0.80), (0.205, 0.83), (0.205, 0.87), (0.17, 0.89), (0, 0.89)], 40)
    for k in range(9):
        a = k * math.tau / 9
        bolt_head(p, at(0.219 * math.cos(a), 0.812, 0.219 * math.sin(a)), 0.012, "steel", 8)
    p.lathe("heart", at(), [(0.236, 0.762), (0.241, 0.762), (0.241, 0.774), (0.236, 0.774)], 40)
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
        girder(p, "frame", q @ shapes.Vector((0, 0.06, 0.345)), q @ shapes.Vector((0, 0.68, 0.345)), 0.06, 0.05, 0.012, 0.005)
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
            if j == 2 and k == 1:  # gone from the top, and its neighbour slewed into the room
                continue
            loose = j == 2 and k == 0
            q = at(0, 0.225 + j * 0.172, 0, turn) @ at(-0.46 + k * 0.184 + r.uniform(-0.006, 0.006) + (0.07 if loose else 0), 0, r.uniform(-0.05, 0.05) - (0.16 if loose else 0), 9 if loose else r.uniform(-1.6, 1.6), 0, 180 * (k % 2))
            p.slab("steel" if r.random() < 0.8 else "iron", q, soften([(-0.106, -0.080), (0.106, -0.080), (0.068, 0.080), (-0.068, 0.080)], 0.022, 3), 1.05, 0.024)
            for z in (-0.36, 0.36):  # the notch it was lifted by
                p.box("shadow", q @ at(0, 0.079, z), (0.07, 0.006, 0.05), 0.002)
    for a, b in (((-0.575, 0.06, 0.30), (-0.575, 0.668, 0.30)), ((0.575, 0.06, 0.30), (0.575, 0.668, 0.30)), ((-0.575, 0.668, 0.30), (0.575, 0.668, 0.30))):
        girder(p, "rubber", a, b, 0.012 if a[0] == b[0] else 0.055, 0.055 if a[0] == b[0] else 0.012, 0.003, 0.002)
    pod(p, "steel", at(0.30, 0.674, 0.30, 0, UP), (0.12, 0.09, 0.03), 0.015, 0.01, 0.002, 3, 2)
    # The other band was cut, and sprang.
    for s, path in ((-1, ((0.575, 0.06), (0.60, 0.26), (0.66, 0.44), (0.76, 0.56), (0.86, 0.58))), (1, ((0.575, 0.06), (0.59, 0.34), (0.60, 0.56), (0.53, 0.72), (0.40, 0.80), (0.27, 0.79)))):
        for a, b in zip(path, path[1:]):  # flat to the way it bends, all along
            run, rise = b[0] - a[0], b[1] - a[1]
            p.box("rubber", at(s * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -0.30 + 0.01 * s, 0, 0, s * math.degrees(math.atan2(rise, run))), (math.hypot(run, rise) + 0.012, 0.012, 0.075), 0.003)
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
    pts, turns = [], 4.5  # one line, laid in a figure of eight from the foot up, each turn on the last
    for t in range(int(turns * 30) + 1):
        a = t / 30 * math.tau
        pts.append((0.252 * math.sin(a * 2), 0.27 + 0.158 * t / 30 + 0.012 * math.sin(a * 3), 0.505 * math.cos(a)))
    p.pipe("rope", pts, 0.074, 0.05, 16)
    wear_rims(p, 0.008, 0.006)
    return lean(p)


def roof():
    """Broad pieces of the ship as she is seen from a long way off, 32 by 26: three of them, no two plates of a size."""
    for n in range(3):
        p, r = Piece("RoofFar%d" % n), random.Random(77 + n * 13)
        p.box("iron", at(0, 0, 0), (32, 26, 0.5), 0)

        def split(a, b, c, d, deep=0):
            """Cut a field in two again and again, never in the middle, till what is left is a plate."""
            w, h = b - a, d - c
            if deep > 1 and w * h < 150 and (max(w, h) < 9 or r.random() < 0.38) or max(w, h) < 5.5:
                return [(a, b, c, d)]
            f = r.uniform(0.24, 0.44) if r.random() < 0.5 else r.uniform(0.56, 0.76)
            if w > h * r.uniform(0.7, 1.5):
                return split(a, a + w * f, c, d, deep + 1) + split(a + w * f, b, c, d, deep + 1)
            return split(a, b, c, c + h * f, deep + 1) + split(a, b, c + h * f, d, deep + 1)

        for a, b, c, d in split(-16, 16, -13, 13):
            q, w, h = at((a + b) / 2, (c + d) / 2, 0.5), b - a - 0.22, d - c - 0.22
            p.slab(r.choice(("hull", "hull", "hull", "iron", "hull", "frame")), q, octagon(w, h, r.uniform(0.3, 0.9), 0.15), r.uniform(0.35, 0.7), 0.10)
            kind = r.random()
            if kind < 0.16 and min(w, h) > 3.5:
                many = int(h / 1.3)
                for k in range(many):
                    p.box("iron", q @ at(0, (k - (many - 1) / 2) * h * 0.8 / many, 0.35), (w * 0.78, h * 0.34 / many, 0.4), 0.06)
            elif kind < 0.26 and min(w, h) > 4:
                sx, sy = r.choice((-1, 1)), r.choice((-1, 1))
                p.slab("oxide" if r.random() < 0.3 else "hull", q @ at(sx * w * 0.16, sy * h * 0.14, 0.45), octagon(w * 0.58, h * 0.6, 0.5, 0.15), 0.4, 0.10)
            elif kind < 0.34:
                for k in range(r.randint(2, 6)):
                    p.box(r.choice(("frame", "iron")), q @ at(r.uniform(-0.36, 0.36) * w, r.uniform(-0.36, 0.36) * h, 0.5), (r.uniform(0.5, 2.2), r.uniform(0.5, 1.6), r.uniform(0.5, 1.5)), 0.12)
        lean(p)


def roof_gear():
    """What stands on her back and breaks it up, each put down where it is and nowhere else. They lie along z, their foot at 0."""
    # A trunk that carried heat from one end of her to the other, on trestles, with a stretch of its lagging gone.
    p, r = Piece("RoofTrunk"), random.Random(21)
    p.pipe("frame", [(0, 5, -60), (0, 5, 60)], 3.2, 1, 28)
    p.pipe("pipe", [(5.2, 2.6, -60), (5.2, 2.6, 34), (8.5, 2.6, 40), (8.5, -1, 44)], 1.0, 2.5, 16)
    z = -57
    while z < 58:
        p.lathe("iron", at(0, 5, z, 0, FACE), [(3.1, -0.5), (3.65, -0.5), (3.65, 0.5), (3.1, 0.5)], 28)
        p.box("frame", at(0, 1.2, z), (8.5, 2.6, 1.3), 0.2)
        z += r.uniform(6, 15)
    for k in range(13):
        p.lathe("oxide", at(0, 5, 12 + k * 1.15, 0, FACE), [(3.0, -0.2), (3.5, -0.2), (3.5, 0.2), (3.0, 0.2)], 28)
    lean(p)
    # Long tanks in a cradle, one of them split.
    p, r = Piece("RoofTanks"), random.Random(22)
    for k, x in enumerate((-14.5, -4.8, 4.9, 14.6)):
        long = (27, 27, 19, 27)[k]
        dome = [(math.sin(u * math.pi / 16) * 4.3, -long - math.cos(u * math.pi / 16) * 3.0) for u in range(9)]
        p.lathe(("frame", "iron", "oxide", "frame")[k], at(x, 4.6, (0, 0, -8, 0)[k], 0, FACE), dome + [(4.3, long)] + [(math.cos(u * math.pi / 16) * 4.3, long + math.sin(u * math.pi / 16) * 3.0) for u in range(1, 9)], 40)
    for z in (-24, -9, 8, 23):
        p.box("iron", at(0, 1.0, z), (40, 3.0, 1.8), 0.3)
        p.box("frame", at(0, 4.6, z), (40.5, 0.9, 1.0), 0.15)
    for k, x in enumerate((-14.5, -4.8, 4.9, 14.6)):
        z = -25.0
        while z < (26, 26, 10, 26)[k]:
            p.lathe("iron", at(x, 4.6, z, 0, FACE), [(4.25, -0.22), (4.5, -0.22), (4.5, 0.22), (4.25, 0.22)], 40)
            if r.random() < 0.4:
                p.box("hull", at(x + r.uniform(-2, 2), 8.7, z + 2), (r.uniform(1, 2.4), 0.9, r.uniform(1.2, 3)), 0.15)
            z += r.uniform(3.6, 8.0)
    p.pipe("pipe", [(-18, 9.6, -30), (18, 9.6, -30), (21, 6, -30), (21, -1, -30)], 0.7, 1.5, 14)
    lean(p)
    # A well going down into her, its two leaves long since stuck half open, and the arm that reached into it.
    p, r = Piece("RoofWell"), random.Random(23)
    for sx in (-1, 1):
        p.box("frame", at(sx * 17, 1.4, 0), (4.5, 3.4, 52), 0.5)
        p.box("hull", at(sx * 11.4, 2.0, -5 * sx), (9.4, 0.9, 44), 0.25)
        for k in range(6):
            p.box("iron", at(sx * 11.4, 2.6, -5 * sx - 18 + k * 7.2), (8.0, 0.6, 0.9), 0.12)
    for z in (-24.5, 24.5):
        p.box("frame", at(0, 1.4, z), (30, 3.4, 4.0), 0.5)
    p.box("shadow", at(0, 0.6, 0), (30, 0.3, 46), 0)
    p.lathe("iron", at(17, 3, 14), [(0, 0), (3.4, 0), (3.4, 1.6), (2.6, 2.4), (2.6, 5.5), (0, 5.5)], 32)
    girder(p, "hull", (17, 7.5, 14), (5, 18, -4), 2.6, 2.2, 0.4, 0.15)
    girder(p, "hull", (5, 18, -4), (-9, 6.5, -10), 2.0, 1.7, 0.3, 0.12)
    p.lathe("iron", at(5, 18, -4, 90, FACE), [(0, -1.6), (1.9, -1.6), (1.9, 1.6), (0, 1.6)], 28)
    lean(p)


def bow():
    """The end of her: 118 across, 150 high, drawn with its flat back at z = 0 and its nose at +z."""
    p, r = Piece("BowFar"), random.Random(9)
    cuts = []
    for k in range(13):
        e = k / 12
        bulge = 1 - e ** 2.4
        cuts.append((60 + 58 * bulge, 58 + 92 * bulge, 15 + 6 * e, 20 + 48 * e))
    loft(p, "hull", at(), [(118, 150, 14, 0)] + cuts, n=8)
    for y, h in ((-47, 8), (-15, 5), (29, 10), (57, 4)):
        loft(p, "frame", at(0, y, 0), [(121, h, 1.5, 0), (121, h, 1.5, 21), (112, h * 0.8, 1.5, 38)], n=2)
    for x, w in ((-41, 8), (6, 5), (37, 11)):
        loft(p, "iron", at(x, 0, 0), [(w, 152.5, 1.5, 0), (w, 152.5, 1.5, 21.5), (w * 0.8, 136, 1.5, 38)], n=2)
    p.lathe("iron", at(0, 0, 66, 0, FACE), [(0, 0), (24, 0), (24, 7), (20, 9), (16, 4), (0, 4)], 48)
    return lean(p)


def house():
    """Where she was steered from: a long low back that rises out of the hull toward her bow and ends in a head that looks out over it, one
    band of dark windows round its brow. 96 long, 24 high, its foot at 0; it faces +z."""
    p, r = Piece("HouseFar"), random.Random(5)
    # The back: wide, high, corner, along; its middle rises as it goes.
    back = [(10, 2, 0.9, -52), (17, 5, 2.0, -44), (22, 8, 3.2, -30), (24, 10.5, 4.2, -14), (25, 13, 5.0, 2), (25, 15, 5.4, 16), (23, 15.5, 5.6, 26), (19, 14, 5.4, 32), (12, 9, 4.0, 36)]
    loft(p, "hull", at(), [(w, h + 3, c, z, 0, h / 2 - 1.5) for w, h, c, z in back], n=10)
    # Its ribs, each a hoop over the back, and the plates between two of them gone dark.
    for w, h, z in ((21.5, 7.7, -31), (23.6, 10.1, -16), (24.7, 12.6, 0), (25.3, 14.8, 14)):
        loft(p, "iron", at(), [(w + 0.8, h + 3.8, 4.6, z - 0.7, 0, h / 2 - 1.5), (w + 0.8, h + 3.8, 4.6, z + 0.7, 0, h / 2 - 1.5)], n=10)
    # The head, carried forward of its neck and wider than it.
    loft(p, "frame", at(0, 0, 0), [(15, 8, 3.4, 8, 0, 16.5), (20, 9, 4.0, 14, 0, 18.0), (31, 8.6, 4.1, 21, 0, 19.0), (35, 8.0, 3.9, 29, 0, 19.2), (33, 7.4, 3.6, 36, 0, 19.0), (26, 5.6, 2.7, 41, 0, 18.6), (17, 3.4, 1.6, 43.5, 0, 18.3)], n=10)
    loft(p, "shadow", at(0, 0, 0), [(31.3, 1.9, 0.9, 22, 0, 19.9), (35.25, 1.9, 0.9, 29, 0, 20.0), (33.4, 1.9, 0.9, 36, 0, 19.8), (27.0, 1.9, 0.9, 41, 0, 19.4), (18.6, 1.7, 0.8, 43.7, 0, 19.0)], n=6)
    loft(p, "hull", at(0, 0, 0), [(32.5, 1.2, 0.5, 21, 0, 21.9), (36.6, 1.2, 0.5, 29, 0, 22.0), (35.0, 1.2, 0.5, 37, 0, 21.7), (28.5, 1.1, 0.5, 42.4, 0, 21.2), (19.5, 1.0, 0.4, 45.2, 0, 20.8)], n=5)
    # What was hung on her later: a flue each side, a fin that lost its end, masts, and one dish that still faces home.
    for s in (-1, 1):
        p.pipe("pipe", [(s * 13.4, 2, -34), (s * 13.6, 4.5, -10), (s * 13.6, 5.5, 14), (s * 10.5, 11, 22)], 1.1, 6, 16)
    p.slab("iron", at(0, 14, -14, 90), [(-13, -6), (12, -3), (9, 8), (1, 9.5), (-3, 6.2), (-7, 6.8)], 0.9, 0.2)
    for x, z, y, h in ((6, 18, 20, 15), (-9, 24, 21, 9), (3, -4, 12, 11)):
        p.pipe("steel", [(x, y, z), (x, y + h, z)], 0.26, 0.1, 10)
        for k in range(2):
            p.pipe("steel", [(x - 2.4 + k, y + h * (0.55 + 0.3 * k), z), (x + 2.4 - k, y + h * (0.55 + 0.3 * k), z)], 0.15, 0.1, 8)
    p.lathe("bone", at(-3, 23, 14, 40, -50), [(0, 0), (1.0, 0.2), (3.6, 1.4), (4.6, 2.5), (4.4, 2.6), (3.4, 1.7), (0.8, 0.6), (0, 0.5)], 32)
    return lean(p)


if __name__ == "__main__":
    for k, (soft, fine, near, makes) in enumerate(((0.02, 1.0, 0.6, (hull,)), (0.012, 0.6, 0.35, (inside, door)), (0.010, 0.3, 0.12, (boss, plant_seat, switch, ticker, pallet, bollard)), (0.1, 6.0, 5.0, (roof, roof_gear, bow, house)))):
        if k == 0:
            start(soft=soft, grid=fine, near=near)
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        for make in makes:
            make()
    export(sys.argv[sys.argv.index("--") + 1])
