"""Long Tom, the refinery that turns end over end: the shaft down its middle, the ring at the point that does not move, and its two far ends.

blender --background --factory-startup --python tools/blender/yards.py -- <out.glb>
It stands up and down, y up. A bay is BAY high with its foot at 0, drawn round the shaft's own line. mill_yards.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import moved, bar, bezel, bolt_head, hoop as round_bar, loft, pierced, pod, rounded, shell, soften, up, wear_rims  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

BAY = 12.0
OUT = 2.35  # the line the works' own hook goes up and down by
HALF = 4.0  # from the shaft's line to the inside of a wall
KEEP |= {"TomBay": 0.8, "TomBayB": 0.8, "TomDeck": 0.8, "TomStill": 0.8, "TomTorn": 0.85, "TomFoot": 0.8, "TomWheel": 0.8, "TomHook": 0.7, "TomRope": 0.9, "TomHouse": 0.9, "TomRopes": 0.8, "FarShip": 0.9}


def side(k, out=0.0, y=0.0):
    """A place on wall k of the shaft, 0 to 3 from +x round, facing in: its x along the wall, y up."""
    a = k * 90.0
    x, z = math.cos(math.radians(a)) * (HALF + out), math.sin(math.radians(a)) * (HALF + out)
    return at(x, y, z, -90 - a)


def corners(p, foot, tall, seed=None):
    """Four columns, each one casting: broad where a bay is bolted to the next."""
    r = random.Random(seed)
    for sx in (-1, 1):
        for sz in (-1, 1):
            t = tall if seed is None else tall * r.uniform(0.35, 1.0)
            loft(p, "frame", up(sx * (HALF + 0.30), foot, sz * (HALF + 0.30)), [(1.70, 1.70, 0.34, 0.0), (1.70, 1.70, 0.34, 0.55), (1.16, 1.16, 0.30, 1.15), (1.10, 1.10, 0.30, t * 0.5), (1.16, 1.16, 0.30, t - 1.15), (1.70, 1.70, 0.34, t - 0.55), (1.70, 1.70, 0.34, t)] if seed is None else [(1.70, 1.70, 0.34, 0.0), (1.70, 1.70, 0.34, 0.55), (1.16, 1.16, 0.30, 1.15), (1.10, 1.10, 0.30, t * 0.7), (0.92, 1.04, 0.22, t, r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4))], n=6)


def wall(p, k, window):
    """One side of a bay. `window`: a hole the height of three droids that the sun comes in by, or else plate and what is bolted to it."""
    m = side(k, 0.30, BAY / 2)
    if window:
        pierced(p, "hull", m, rounded(HALF * 2 - 0.3, BAY - 0.9, 0.3, 3), [rounded(4.5, 7.4, 1.6, 9)], 0.42, 0.05)
        bezel(p, "iron", m @ at(0, 0, 0.0), (4.9, 7.8, 1.8), (4.3, 7.2, 1.5), 0.27, 0.05, n=9)
        for j in range(3):  # broad fins across it, tipped: they let the sun in as it goes by, and nobody out
            loft(p, "iron", m @ at(-2.35, -2.0 + 2.0 * j, -0.46, 90) @ at(roll=24), [(0.66, 0.14, 0.06, 0.0), (0.66, 0.14, 0.06, 4.7)], n=5)
        for y in (-4.45, 4.45):
            shell(p, "bone", m @ at(0, y, 0.18), (5.6, 1.05, 0.14), 0.16, 0.05)
        for s in (-1, 1):
            for y in (-2.2, 2.2):
                shell(p, "hull", m @ at(s * 3.12, y, 0.18), (1.05, 4.0, 0.14), 0.16, 0.05)
    else:
        p.box("shadow", m @ at(0, 0, -0.10), (HALF * 2 - 0.2, BAY - 0.8, 0.10), 0)
        for y in (-3.9, 0.0, 3.9):
            for s in (-1, 1):
                shell(p, "hull" if y else "iron", m @ at(s * 1.86, y, 0.10), (3.62, 3.76, 0.30), 0.26, 0.09)
        for x in (-1.0, 0.0, 1.0):  # what the furnace drank and breathed by, all the way up
            loft(p, "bone" if x else "iron", m @ up(x * 0.62, -BAY / 2, 0.46), [(0.40, 0.40, 0.19, 0.0), (0.40, 0.40, 0.19, BAY)], n=8)
        for y in (-5.0, -1.9, 1.9, 5.0):
            pod(p, "steel", m @ at(0, y, 0.52), (2.1, 0.34, 0.62), 0.10, 0.05, 0.02, 5, 4)


def bay(name, turned):
    p = Piece(name)
    corners(p, 0, BAY)
    for k in range(4):
        wall(p, k, k % 2 == 0 or (k == 1) == turned)  # open to the sun on the two sides it goes by, and on one of the others
    for y in (0.0, BAY):  # the collar where one bay meets the next, seen from inside as a sill all round
        for k in range(4):
            bar(p, "frame", side(k, 0.26, y), (HALF * 2 + 0.2, 0.86, 0.72), 0.12)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def deck():
    """A landing: two thirds of the way across, and open down the +x side. It hangs on two beams and its lip has been trodden bright."""
    p = Piece("TomDeck")
    x0, x1 = -HALF + 0.05, 0.90
    w, mid = x1 - x0, (x0 + x1) / 2
    pierced(p, "sole", up(mid, -0.12, 0), rounded(w, HALF * 2 - 0.1, 0.08, 2), [], 0.20, 0.03)
    p.box("shadow", at(mid, -0.30, 0), (w - 0.1, 0.06, HALF * 2 - 0.2), 0)
    for z in (-2.5, 2.5):
        loft(p, "frame", at(x0 + 0.02, -0.56, z, 90), [(0.60, 0.90, 0.10, 0.0), (0.46, 0.62, 0.10, 1.4), (0.40, 0.50, 0.10, w - 0.10)], n=4)
    bar(p, "steel", at(x1 - 0.02, -0.12, 0), (0.22, 0.32, HALF * 2 - 0.12), 0.06)
    p.box("line", at(x1 - 0.42, 0.003, 0), (0.12, 0.006, HALF * 2 - 0.9), 0.002)
    for z in (-HALF + 0.35, HALF - 0.35):  # a grab at either end of the lip, for whoever is going over
        pod(p, "frame", up(x1 - 0.16, -0.05, z), (0.26, 0.26, 0.24), 0.05, 0.03, 0.01, 4, 3)
        p.pipe("steel", [(x1 - 0.16, 0.10, z), (x1 - 0.16, 1.10, z), (x1 - 0.70, 1.10, z), (x1 - 0.70, 0.0, z)], 0.045, 0.16, 16)
    bar(p, "iron", at(mid + 0.4, -0.37, 0), (0.34, 0.12, 4.2), 0.04)  # a lamp under it, for the landing below: it lives on what the sun leaves
    p.box("strip", at(mid + 0.4, -0.44, 0), (0.16, 0.03, 3.9), 0.01)
    wear_rims(p, 0.012, 0.014)
    return lean(p)


def still():
    """The bay with the still point in the middle of it: no walls, four columns, and a ring at either end of the line it turns about, to be taken hold of."""
    p = Piece("TomStill")
    corners(p, 0, BAY)
    for y in (0.0, BAY):
        for k in range(4):
            bar(p, "frame", side(k, 0.26, y), (HALF * 2 + 0.2, 0.86, 0.72), 0.12)
    for s in (-1, 1):
        z = s * (HALF + 2.4)
        round_bar(p, "steel", at(0, BAY / 2, z, 0, 90), 3.1, 0.11, 72, 12)
        round_bar(p, "iron", at(0, BAY / 2, z - s * 0.5, 0, 90), 3.5, 0.24, 72, 12)
        for k in range(12):
            a = math.radians(15 + 30 * k)
            p.tube("steel", (3.1 * math.cos(a), BAY / 2 + 3.1 * math.sin(a), z), (3.5 * math.cos(a), BAY / 2 + 3.5 * math.sin(a), z - s * 0.5), 0.05, 12)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = (sx * (HALF + 0.3), BAY / 2 + sy * (HALF + 0.6), s * (HALF + 0.5)), (sx * 2.5, BAY / 2 + sy * 2.5, z - s * 0.5)
                m = aim(a, b)
                long = math.dist(a, b)
                loft(p, "frame", m @ up(0, -long / 2, 0), [(0.70, 0.70, 0.14, 0.0), (0.44, 0.44, 0.12, long * 0.4), (0.50, 0.50, 0.12, long)], n=5)
    for sx in (-1, 1):  # solid along two sides, so that it is a place and not a birdcage
        m = at(sx * (HALF + 0.30), BAY / 2, 0, -90 * sx)
        pierced(p, "hull", m, rounded(HALF * 2 - 0.3, BAY - 0.9, 0.3, 3), [rounded(3.2, 3.2, 1.55, 9)], 0.42, 0.05)
        bezel(p, "iron", m @ at(0, 0, 0.0), (3.6, 3.6, 1.75), (3.0, 3.0, 1.45), 0.27, 0.05, n=9)
        for y in (-3.6, 3.6):
            shell(p, "hull", m @ at(0, y, 0.24), (7.0, 3.0, 0.14), 0.26, 0.06)
    # The three pipes out of the bay below stop here: a header across their ends, and what they turned aside into.
    m = side(1, 0.46, 0.34)
    pod(p, "iron", m, (2.3, 0.80, 0.84), 0.16, 0.06, 0.02, 5, 4)
    for x in (-0.62, 0.0, 0.62):
        p.lathe("steel", m @ at(x, 0, 0.40), [(0.25, 0.0), (0.25, 0.09), (0.17, 0.12), (0.10, 0.12), (0.08, 0.20), (0, 0.20)], 28)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def torn():
    """Where the shaft parted: what is left of a bay, its plates bent out and its columns drawn thin."""
    p, r = Piece("TomTorn"), random.Random(31)
    corners(p, 0, 9.0, 4)
    for k in range(4):
        n, w = 9, HALF * 2 - 0.3
        top = [(w * (0.5 - j / n), r.uniform(1.6, 7.5)) for j in range(n + 1)]
        pierced(p, "hull", side(k, 0.30, 0.45), [(-w / 2, 0.0), (w / 2, 0.0)] + top, [], 0.30, 0.02)
        for _ in range(3):
            x, h = r.uniform(-3, 3), r.uniform(3.5, 7.5)
            q = side(k, 0.45, 0) @ up(x, 0, 0)
            loft(p, "iron", q, [(0.40, 0.30, 0.05, 0.0), (0.40, 0.28, 0.05, h * 0.6), (0.30, 0.14, 0.04, h, r.uniform(-0.6, 0.6), r.uniform(-0.9, 0.2))], n=4)
        bar(p, "frame", side(k, 0.26, 0), (HALF * 2 + 0.2, 0.86, 0.72), 0.12)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def foot():
    """The floor at the bottom of the shaft, with a round way through into the furnace house. Its lid was thrown right back, and left."""
    p = Piece("TomFoot")
    pierced(p, "sole", up(0, -0.20, 0), rounded(HALF * 2 + 0.4, HALF * 2 + 0.4, 0.1, 2), [moved(rounded(3.2, 3.2, 1.59, 14), OUT, 0)], 0.40, 0.04)
    p.lathe("iron", at(OUT - 3.75, 0.16, 0), [(0, 0.13), (0.5, 0.15), (1.35, 0.09), (1.50, 0.02), (1.50, -0.14), (0, -0.14)], 64)
    for z in (-0.8, 0.8):  # what it turned on
        pod(p, "frame", at(OUT - 1.95, 0.10, z), (0.62, 0.22, 0.34), 0.07, 0.04, 0.01, 4, 3)
        bar(p, "steel", at(OUT - 2.62, 0.20, z), (1.60, 0.10, 0.20), 0.03)
    pod(p, "frame", at(OUT + 1.66, 0.16, 0), (0.60, 0.60, 2.5), 0.10, 0.05, 0.01, 4, 3)  # what it closed against, where the ring runs into the wall
    p.lathe("steel", at(OUT, 0, 0), [(1.56, -0.2), (1.56, 0.03), (1.62, 0.07), (1.86, 0.07), (1.92, 0.03), (1.92, -0.1)], 72)
    for k in range(16):
        a = (k + 0.5) * math.tau / 16
        bolt_head(p, at(OUT + 1.74 * math.cos(a), 0.07, 1.74 * math.sin(a)), 0.05, "steel", 10)
    wear_rims(p, 0.012, 0.012)
    return lean(p)


def block(p, r, mat, x, y, z, w, h, d, corner=1.2, plate=5.5, hollow=None):
    """A great plain mass of ship: a rounded body, and plates over it with gaps between. `hollow` has no body, only plates, but for those over a hole
    in it: each a place, how wide, how high."""
    if hollow is None:
        loft(p, "shadow", up(x, y, z), [(w, d, corner, 0.0), (w, d, corner, h)], n=5)
    for k, (wide, off) in enumerate(((w, d / 2), (d, w / 2), (w, d / 2), (d, w / 2))):
        n, rows = max(2, round(wide / plate)), max(1, round(h / plate * 1.1))
        for i in range(n):
            for j in range(rows):
                if r.random() < 0.06:
                    continue
                a = [0, 90, 180, 270][k]
                m = at(x, y, z, a) @ at((i + 0.5) * wide / n - wide / 2, (j + 0.5) * h / rows, off + 0.05)
                q = m.to_translation()
                if any(math.dist(q, c[:3]) < 30 and abs(q.x - c[0]) < 1.5 and abs(q.y - c[1]) < (h / rows + c[4]) / 2 and abs(q.z - c[2]) < (wide / n + c[3]) / 2 for c in hollow or ()):
                    continue
                shell(p, mat, m, (wide / n - 0.22, h / rows - 0.22, 0.5 + r.uniform(0, 0.25)), 0.5, 0.14)


def house():
    """The furnace house from outside, hung under the shaft: its top at 0."""
    p, r = Piece("TomHouse"), random.Random(5)
    # Hollow as well, for the way down goes through the middle of it: four walls and a lid, and nothing across the shaft.
    block(p, r, "hull", 0, -7, 0, 22, 6.6, 20, hollow=[])
    pierced(p, "shadow", up(0, -0.55, 0), rounded(21.8, 19.8, 1.0, 2), [moved(rounded(3.9, 3.9, 1.94, 10), OUT, 0)], 0.20, 0.03)
    for m, wide in ((at(10.85, -3.6, 0, 90), 19.6), (at(-10.85, -3.6, 0, 90), 19.6), (at(0, -3.6, 9.85), 21.6), (at(0, -3.6, -9.85), 21.6)):
        pierced(p, "shadow", m, rounded(wide, 6.4, 0.3, 2), [], 0.20, 0.03)
    # The great body is hollow: the hall is in it. Open below where they let go of things, above to the shaft, and ahead where they aimed.
    block(p, r, "iron", 0, -24, 0, 42, 17.3, 30, 2.4, hollow=[(20.9, -18.0, 0.0, 9.5, 4.4)])
    pierced(p, "shadow", up(0, -23.9, 0), rounded(41.6, 29.6, 1.0, 2), [moved(rounded(5.5, 5.5, 0.6, 4), OUT, 0)], 0.20, 0.03)
    pierced(p, "shadow", up(0, -6.55, 0), rounded(41.6, 29.6, 1.0, 2), [moved(rounded(3.9, 3.9, 1.94, 10), OUT, 0)], 0.20, 0.03)
    for m, wide, cut in ((at(20.8, -15.25, 0, 90), 29.6, [moved(rounded(8.6, 3.6, 0.5, 5), 0, -2.65)]), (at(-20.8, -15.25, 0, 90), 29.6, []), (at(0, -15.25, 14.8), 41.6, []), (at(0, -15.25, -14.8), 41.6, [])):
        pierced(p, "shadow", m, rounded(wide, 17.3, 0.5, 2), cut, 0.20, 0.03)
    block(p, r, "hull", 15, -33, 4, 14, 9, 16)
    block(p, r, "hull", -13, -29, -3, 12, 5, 18)
    for x, z in ((-14, 9), (-9, 9), (-14, -8)):  # what it breathed out by
        p.lathe("iron", at(x, -6.6, z), [(1.9, 0.0), (1.9, 0.6), (1.5, 1.0), (1.4, 9.0), (1.7, 9.6), (1.7, 10.4), (1.35, 10.4), (1.3, 4.0)], 40)
    return lean(p)


def ropes():
    """Four hoist ropes from the torn end up to the homes: 110.13 m of each, its foot at 0. Laid so that the second goes on from the first."""
    p = Piece("TomRopes")
    lay = math.tau / 3 * 47 / 110.13
    for sx in (-1, 1):
        for sz in (-1, 1):
            for j in range(3):  # laid of three strands
                pts = [(sx * 2.7 + 0.075 * math.cos(j * math.tau / 3 + t * lay), t, sz * 2.7 + 0.075 * math.sin(j * math.tau / 3 + t * lay)) for t in [i * 110.13 / 80 for i in range(81)]]
                p.pipe("steel", pts, 0.085, None, 6)
    return lean(p)


def wheel_over():
    """The wheel the works' own rope runs over, on an arm out of the wall of the still bay. Where the rope meets it is 0."""
    p = Piece("TomWheel")
    p.lathe("steel", at(0.42, 0.0, 0.0, 0, 90), [(0.10, -0.09), (0.46, -0.09), (0.47, -0.06), (0.40, -0.02), (0.40, 0.02), (0.47, 0.06), (0.46, 0.09), (0.10, 0.09)], 48)
    for s in (-1, 1):
        shell(p, "hull", at(0.46, 0.02, s * 0.16), (1.16, 1.20, 0.07), 0.38, 0.025)
        p.lathe("steel", at(0.42, 0, s * 0.18, 0, 90 * s), [(0.15, -0.02), (0.15, 0.05), (0.11, 0.07), (0, 0.07)], 24)
    loft(p, "frame", at(0.86, 0.10, 0.0, 90), [(0.40, 0.90, 0.10, 0.0), (0.44, 1.05, 0.10, 0.45), (0.70, 1.30, 0.12, 0.95)], n=5)
    # A second switch for the winch, let into the wall beside it.
    pod(p, "hull", at(1.62, -2.8, 1.9, -90), (0.34, 0.46, 0.20), 0.07, 0.04, 0.01, 5, 4)
    for y, mat in ((0.10, "line"), (-0.10, "line")):
        pod(p, mat, at(1.50, -2.8 + y, 1.9, -90), (0.13, 0.12, 0.06), 0.04, 0.02, 0.0, 5, 4)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def rope():
    """Six metres of that rope, its foot at 0: three strands, laid so that the next length goes on from this one."""
    p = Piece("TomRope")
    twist = math.tau / 3 * 7 / 6
    for j in range(3):
        a = j * math.tau / 3
        p.pipe("steel", [(0.026 * math.cos(a + t * twist), t, 0.026 * math.sin(a + t * twist)) for t in [i * 6 / 18 for i in range(19)]], 0.029, None, 6)
    return lean(p)


def hook():
    """The hook: a heavy block, so that the rope hangs straight with nothing on it. What it carries has its eye round 0."""
    p = Piece("TomHook")
    y = 0.583
    loft(p, "accent", up(0, y - 0.03, 0), [(0.20, 0.16, 0.05, 0.0), (0.44, 0.26, 0.09, 0.05), (0.46, 0.28, 0.09, 0.22), (0.18, 0.16, 0.05, 0.30)], n=6)
    p.lathe("steel", up(0, y - 0.13, 0), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.12), (0, 0.12)], 20)
    p.pipe("steel", [(0, y - 0.10, 0), (0, y - 0.24, 0), (0.09, y - 0.33, 0), (0.12, y - 0.44, 0), (0.04, y - 0.55, 0), (-0.08, y - 0.54, 0), (-0.14, y - 0.44, 0)], 0.042, 0.08, 14)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def far_ship():
    """The Harrow, from a kilometre off: nine hundred metres of her, drawn along z, her middle at 0."""
    p, r = Piece("FarShip"), random.Random(2)
    for z0, z1, w, h in ((-450, -380, 34, 30), (-380, -150, 66, 52), (-150, 120, 84, 64), (120, 330, 70, 56), (330, 450, 46, 40)):
        block(p, r, "hull", 0, -h / 2, (z0 + z1) / 2, w, h, z1 - z0 - 3, 6.0, 30.0)
    for z in range(-420, 430, 60):
        p.box("frame", at(0, 34, z), (18 + r.uniform(0, 14), 8 + r.uniform(0, 12), 26), 1.5)
    for k in range(9):
        p.box("window", at(42.6, r.uniform(-12, 12), -140 + 26 * k), (0.5, 1.6, 5.0), 0.1)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.05, grid=2.4, near=1.4)
    bay("TomBay", False), bay("TomBayB", True), still(), torn(), foot()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.03, 1.4, 0.8
    deck(), wheel_over(), rope(), hook()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.2, 9.0, 4.0
    house(), ropes(), far_ship()
    export(sys.argv[sys.argv.index("--") + 1])
