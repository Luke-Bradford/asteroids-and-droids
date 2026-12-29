"""The Kettle from outside: her engine on its boom, the head with the hatch in it, tanks slung under the long way, the sleeping places, the great
pale box of the hold, the neck, and what is left of the tent.

blender --background --factory-startup --python tools/blender/kettle_hull.py -- <out.glb>
All of it is drawn where it is, from the sill of her hatch: x along her, y up, and her hatch looking along +z. mill_kettle.gd and mill_aft.gd
have the same places. Her rooms are inside these, and the ports of the hold look out through holes in them.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, girder, loft, moved, pierced, rounded, shell, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

MID = -16.575
WAY = 2.15  # to either side of that, what is kept clear where the long way goes through
HOLD = (54.2, 110.4, -7.0, 9.0, 8.025)  # from, to, foot, top, half her width
ALONG, BAY, PORT = 61.5, 14.0, (2.08, 1.30, 1.62)
NAMES = ("HullHead", "HullTrunk", "HullTanks", "HullWaist", "HullHold", "HullNeck", "HullTent", "HullStern", "HullRime")
KEEP |= {n: 1.0 for n in NAMES}


def clad(p, r, mat, where, wide, tall, nx, ny, deep=0.14, gap=0.09, corner=0.16, soft=0.05, skip=()):
    """Plates on a flat side: `where` is its middle, looking out along z."""
    for i in range(nx):
        for j in range(ny):
            if (i, j) in skip:
                continue
            m = where @ at((i + 0.5) * wide / nx - wide / 2, (j + 0.5) * tall / ny - tall / 2, r.uniform(-0.015, 0.015))
            shell(p, mat if r.random() > 0.10 else "bone", m, (wide / nx - gap, tall / ny - gap, deep), corner, soft)


def blanket(p, where, wide, tall, n, mat="pad"):
    """A quilt tied on: fat rolls side by side, a strap over them at each end, and a button of steel where it is tied down."""
    w = wide / n
    for k in range(n):
        shell(p, mat, where @ at(-wide / 2 + (k + 0.5) * w, 0, 0), (w - 0.012, tall, 0.17), min(w, tall) * 0.24, min(0.08, w * 0.2))
    for y in (-tall * 0.32, tall * 0.32):
        bar(p, "iron", where @ at(0, y, 0.088), (wide - 0.05, 0.05, 0.016), 0.006)
        for k in range(n + 1):
            x = -wide / 2 + min(max(k * w, 0.08), wide - 0.08)
            bolt_head(p, where @ at(x, y, 0.096, 0, FACE), 0.022, "steel")


def head():
    """Where the hatch is, with the mess behind it: a rounded box in quilts, held in a frame."""
    p, r = Piece("HullHead"), random.Random(3)
    x0, y0, y1, z0, z1 = 5.0, -1.35, 4.15, 1.05, -20.5
    w, h, long, cy, cz = x0 * 2, y1 - y0, z0 - z1, (y0 + y1) / 2, (z0 + z1) / 2
    # The front, round the porch.
    hole = moved(rounded(3.95, 3.24, 0.30, 5), 0, 1.28 - cy)
    pierced(p, "frame", at(0, cy, z0), rounded(w, h, 1.1, 8), [hole], 0.16, 0.05)
    bezel(p, "iron", at(0, 1.28, z0 + 0.10), (4.45, 3.74, 0.42), (3.93, 3.22, 0.30), 0.16, 0.04, n=7)
    for s in (-1, 1):
        for j, (y, t) in enumerate(((-0.30, 1.50), (1.40, 1.70), (3.02, 1.30))):
            blanket(p, at(s * 3.60, y, z0 + 0.14), 1.95 if j == 1 else 1.7, t, 3)
        for y in (0.2, 2.4):  # to hold on by, on the way in
            p.pipe("line", [(s * 2.46, y, z0 + 0.10), (s * 2.46, y, z0 + 0.34), (s * 2.46, y + 0.9, z0 + 0.34), (s * 2.46, y + 0.9, z0 + 0.10)], 0.022, 0.05, 12)
        # A lamp to come home to, put out a hundred years ago.
        p.lathe("iron", at(s * 2.0, 3.62, z0 + 0.14, 0, FACE), [(0, 0), (0.24, 0.0), (0.24, 0.12), (0.19, 0.22), (0.17, 0.22), (0.15, 0.14), (0, 0.13)], 28)
        p.lathe("ceramic", at(s * 2.0, 3.62, z0 + 0.275, 0, FACE), [(0, 0.0), (0.14, 0.0), (0.10, 0.03), (0, 0.045)], 24)
    for q in range(30):
        a = q * math.tau / 30
        cx, sy = math.cos(a), math.sin(a)
        k = 1 / max(abs(cx) / 2.10, abs(sy) / 1.75)
        bolt_head(p, at(cx * k, 1.28 + sy * k, z0 + 0.185, 0, FACE), 0.035, "steel")
    # The sides, the back with the mess's window in it, the top and the floor.
    for s in (-1, 1):
        # The dark behind the quilts. On the one side it stops where the long way goes off: this is a hole people went through.
        for a, b in ([(z0 - 0.5, z1 + 0.5)] if s < 0 else [(z0 - 0.5, MID + WAY), (MID - WAY, z1 + 0.5)]):
            p.box("shadow", at(s * (x0 - 0.16), cy, (a + b) / 2, 90 * s), (a - b, h - 1.0, 0.04), 0)
        for k in range(6):
            z = z0 - (k + 0.5) * long / 6
            if s > 0 and -19.6 < z < -13.6:  # the long way goes off from here
                continue
            for y in (-0.25, 1.40, 3.05):
                blanket(p, at(s * (x0 - 0.02), y, z, 90 * s), long / 6 - 0.28, 1.50, 4)
    back = at(0, cy, z1, 180)
    pierced(p, "frame", back, rounded(w, h, 1.1, 8), [moved(rounded(2.1, 1.7, 0.4, 7), 0, 1.5 - cy)], 0.16, 0.05)
    bezel(p, "iron", at(0, 1.5, z1 - 0.10, 180), (2.7, 2.3, 0.6), (2.08, 1.68, 0.4), 0.18, 0.05, n=8)
    for s in (-1, 1):
        for y, t in ((-0.10, 1.9), (2.5, 2.1)):
            blanket(p, at(s * 3.05, y, z1 - 0.10, 180), 3.0, t, 4)
    for y, pitch in ((y1, 90), (y0, -90)):
        for i in range(3):
            for k in range(6):
                shell(p, "hull" if (i + k) % 5 else "bone", at((i - 1) * (w - 1.2) / 3, y, z0 - (k + 0.5) * long / 6, 0, pitch), ((w - 1.2) / 3 - 0.10, long / 6 - 0.10, 0.16), 0.20, 0.06)
    for k in range(7):  # hoops round it all
        z = min(max(z0 - k * long / 6, z1 + 0.14), z0 - 0.14)
        for s in (-1, 1):
            if s < 0 or abs(z - MID) > WAY:  # nor does a hoop stand in the middle of it
                bar(p, "frame", at(s * (x0 + 0.05), cy, z), (0.22, h - 1.7, 0.20), 0.05)
            bar(p, "frame", at(s * (x0 - 0.42), y1 - 0.36, z, 0, 0, s * 45), (0.22, 1.35, 0.20), 0.05)
            bar(p, "frame", at(s * (x0 - 0.42), y0 + 0.36, z, 0, 0, -s * 45), (0.22, 1.35, 0.20), 0.05)
        for y in (y0 - 0.04, y1 + 0.04):
            bar(p, "frame", at(0, y, z), (w - 1.5, 0.22, 0.20), 0.05)
    # A dish that listened, and what it stood on.
    p.pipe("iron", [(-2.6, y1, -6.0), (-2.6, y1 + 2.1, -6.0)], 0.10, None, 16)
    p.lathe("bone", at(-2.6, y1 + 2.3, -6.0, 35, 40), [(0.10, 0.0), (0.7, 0.10), (1.35, 0.42), (1.62, 0.70), (1.60, 0.74), (1.32, 0.48), (0.68, 0.17), (0.0, 0.06)], 48)
    wear_rims(p, 0.012, 0.014)
    return lean(p)


def trunk():
    """The long way: a tube of plates in hoops, eight sided, with all that ran along it on top."""
    p, r = Piece("HullTrunk"), random.Random(4)
    x0, x1, cy, wide, tall, cut = 5.0, 34.0, 1.35, 4.5, 4.4, 1.1
    bays = 8
    step = (x1 - x0) / bays
    for k in range(bays + 1):
        x = x0 + k * step
        pierced(p, "frame", at(min(max(x, x0 + 0.2), x1 - 0.2), cy, MID, 90), rounded(wide + 0.30, tall + 0.30, 1.25, 5), [rounded(wide - 0.5, tall - 0.5, 0.95, 5)], 0.30, 0.04)
    for k in range(bays):
        x = x0 + (k + 0.5) * step
        for s in (-1, 1):
            blanket(p, at(x, cy, MID + s * wide / 2, 0 if s > 0 else 180), step - 0.42, tall - cut * 2 + 0.1, 5)
            for y in (-1, 1):
                shell(p, "hull", at(x, cy + y * (tall / 2 - cut / 2 + 0.02), MID + s * (wide / 2 - cut / 2 + 0.02), 0 if s > 0 else 180, -45 * y), (step - 0.42, cut * math.sqrt(2) - 0.16, 0.12), 0.10, 0.04)
        shell(p, "hull", at(x, cy + tall / 2, MID, 0, 90), (step - 0.42, wide - cut * 2 - 0.1, 0.12), 0.12, 0.04)
        shell(p, "hull", at(x, cy - tall / 2, MID, 0, -90), (step - 0.42, wide - cut * 2 - 0.1, 0.12), 0.12, 0.04)
    y = cy + tall / 2
    for z, rad, mat in ((-0.75, 0.17, "pad"), (-0.25, 0.11, "bone"), (0.15, 0.11, "iron"), (0.62, 0.20, "pad")):
        p.pipe(mat, [(x0 - 1.5, y + 0.34, MID + z), (x1 + 2.0, y + 0.34, MID + z)], rad, None, 20)
    for k in range(bays * 2):
        bar(p, "iron", at(x0 + (k + 0.5) * step / 2, y + 0.20, MID), (0.10, 0.20, 2.2), 0.03)
    for s in (-1, 1):  # a rail all the way along, for whoever went by outside
        p.pipe("line", [(x0 + 0.4, cy + 1.45, MID + s * (wide / 2 + 0.42)), (x1 - 0.4, cy + 1.45, MID + s * (wide / 2 + 0.42))], 0.03, None, 12)
        for k in range(bays + 1):
            x = min(max(x0 + k * step, x0 + 0.4), x1 - 0.4)
            p.pipe("line", [(x, cy + 1.45, MID + s * (wide / 2 + 0.42)), (x, cy + 1.2, MID + s * (wide / 2 + 0.05))], 0.025, None, 10)
    wear_rims(p, 0.012, 0.014)
    return lean(p)


def tank(p, x, y, z, long, rad):
    dome = [(0, 0.0), (rad * 0.34, 0.04), (rad * 0.64, 0.28), (rad * 0.86, 0.75), (rad * 0.97, 1.35), (rad, 2.0)]
    m = at(x, y, z, 90, FACE)
    p.lathe("ceramic", m, dome + [(rad, long - 2.0)] + [(q[0], long - q[1]) for q in reversed(dome)], 72)
    for t in (2.2, long / 3 + 0.4, long * 2 / 3 - 0.4, long - 2.2):
        p.lathe("frame", at(x + t, y, z, 90, FACE), [(rad - 0.02, -0.18), (rad + 0.12, -0.18), (rad + 0.12, 0.18), (rad - 0.02, 0.18)], 72)
    for k in range(6):  # seams, and a pipe out of the end
        a = math.radians(60 * k + 15)
        bar(p, "iron", at(x + long / 2, y + (rad + 0.01) * math.sin(a), z + (rad + 0.01) * math.cos(a), 0, -math.degrees(a)), (long - 4.6, 0.10, 0.05), 0.02)
    p.lathe("iron", at(x - 0.02, y, z, 90, FACE), [(0, -0.30), (0.5, -0.30), (0.5, 0.0), (0.7, 0.06), (0.7, 0.18), (0, 0.18)], 36)


def tanks():
    """Four, slung under the long way: what she pushed herself with, and what kept her engine from the beds."""
    p = Piece("HullTanks")
    for x in (6.3, 20.4):
        for s in (-1, 1):
            tank(p, x, -4.9, MID + s * 4.0, 13.2, 3.55)
            for t in (2.2, 11.0):
                girder(p, "frame", (x + t, -1.5, MID + s * 3.2), (x + t, 0.6, MID + s * 1.9), 0.36, 0.30)
                girder(p, "frame", (x + t, -4.9, MID + s * 0.3), (x + t, -0.9, MID + s * 0.9), 0.36, 0.30)
        for t in (2.2, 11.0):
            girder(p, "frame", (x + t, -4.9, MID - 0.6), (x + t, -4.9, MID + 0.6), 0.5, 0.36)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def waist():
    """The sleeping places and the small plant: the one part of her that was always warm, and is bare. The plant's own fin stands on it."""
    p, r = Piece("HullWaist"), random.Random(6)
    x0, x1, cy, w, h = 34.0, 53.9, 1.5, 7.6, 5.0
    for s in (-1, 1):
        p.box("shadow", at((x0 + x1) / 2, cy, MID + s * (w / 2 - 0.16)), (x1 - x0 - 0.3, h - 0.9, 0.04), 0)
    clad(p, r, "hull", at((x0 + x1) / 2, cy, MID + w / 2), x1 - x0 - 0.4, h - 1.3, 7, 2)
    clad(p, r, "hull", at((x0 + x1) / 2, cy, MID - w / 2, 180), x1 - x0 - 0.4, h - 1.3, 7, 2)
    clad(p, r, "hull", at((x0 + x1) / 2, cy + h / 2, MID, 0, 90), x1 - x0 - 0.4, w - 1.3, 7, 2)
    clad(p, r, "hull", at((x0 + x1) / 2, cy - h / 2, MID, 0, -90), x1 - x0 - 0.4, w - 1.3, 7, 2)
    for s in (-1, 1):
        for y in (-1, 1):
            shell(p, "frame", at((x0 + x1) / 2, cy + y * (h / 2 - 0.30), MID + s * (w / 2 - 0.30), 0 if s > 0 else 180, -45 * y), (x1 - x0 - 0.3, 0.95, 0.16), 0.10, 0.05)
    for x in (x0 + 0.1, x0 + 6.6, x0 + 13.0, x1 - 0.1):
        pierced(p, "frame", at(x, cy, MID, 90), rounded(w + 0.36, h + 0.36, 0.8, 6), [rounded(w - 0.7, h - 0.7, 0.5, 6)], 0.34, 0.05)
    # The fin: nine black blades in a cradle, on two pipes out of the plant's roof.
    for k in range(9):
        pierced(p, "fibre", at(50.3, cy + h / 2 + 1.55, MID + (k - 4) * 0.62), rounded(5.6, 2.3, 0.3, 5), [], 0.03, 0.006)
    for x in (48.2, 52.4):
        for y in (0.75, 2.35):
            p.pipe("copper", [(x, cy + h / 2 + y, MID - 2.75), (x, cy + h / 2 + y, MID + 2.75)], 0.07, None, 18)
        for s in (-1, 1):
            girder(p, "frame", (x, cy + h / 2 - 0.1, MID + s * 2.75), (x, cy + h / 2 + 2.6, MID + s * 2.75), 0.18, 0.18)
    wear_rims(p, 0.012, 0.014)
    return lean(p)


#: Plates that are gone from below the leaves: which side, which of the sixteen along, which of the two rows.
GONE = {(1, 2, 0), (1, 3, 0), (1, 3, 1), (1, 9, 0), (1, 10, 0), (1, 10, 1), (1, 14, 1), (-1, 4, 0), (-1, 5, 0), (-1, 5, 1), (-1, 11, 1), (-1, 12, 0), (-1, 12, 1)}
#: And from the top: which along, which across.
BARE = {(1, 2), (2, 2), (2, 1), (8, 0), (11, 3), (12, 3), (12, 2)}
#: The frame that stands out between one leaf and the next, and how far. Of one on each side the upper part is gone.
STANDS, BROKEN = 2.4, {(1, 1): 1.2, (-1, 3): 3.4}


def rag(p, r, a, b, down, out, long, n=9, rows=12):
    """Foil that was the lining of a wall, held along one edge from a to b and torn loose below: it was thrown out when the air went, and has kept
    the shape it had then. `down` is the way it goes from there, `out` the way it curls."""
    from mathutils import Vector
    a, b, down, out = Vector(a), Vector(b), Vector(down).normalized(), Vector(out).normalized()
    t = [r.uniform(0, math.tau) for _ in range(5)]
    curl, ends = r.uniform(0.7, 1.7), [r.uniform(0.45, 1.0) for _ in range(4)]
    grid = []
    for j in range(rows + 1):
        row = []
        for i in range(n + 1):
            v = i / n
            w = v * 3
            k = min(2, int(w))
            u = j / rows * (ends[k] + (ends[k + 1] - ends[k]) * (w - k) + 0.09 * math.sin(v * 31 + t[0]))
            turn = u * curl
            q = a.lerp(b, v + 0.10 * math.sin(u * 5 + t[1]) * u) + down * long * u * math.cos(turn * 0.8) + out * long * u * math.sin(turn)
            q += out * (0.10 * math.sin(v * 13 + u * 7 + t[2]) + 0.06 * math.sin(v * 29 - u * 17 + t[3])) * min(1.0, u * 4) + down * 0.05 * math.sin(v * 19 + t[4])
            row.append(tuple(q))
        grid.append(row)
    sheet(p, "silver", grid)


def opened(p, r, x, y, z, s, wide, tall, flap=True):
    """Where a plate is gone from her side: the bars it was fixed to, the foil behind them, crushed, and what is left of that hanging out."""
    n, m, t = 9, 7, r.uniform(0, 9)
    grid = [[(x + (i / n - 0.5) * wide, y + (j / m - 0.5) * tall, z - s * (0.055 + 0.030 * math.sin(i * 2.3 + j * 1.7 + t) * math.sin(j * 2.9 + t))) for i in range(n + 1)] for j in range(m + 1)]
    sheet(p, "silver", grid, 0.01)
    for u in (-0.27, 0.24):
        bar(p, "frame", at(x + u * wide, y, z), (0.16, tall, 0.13), 0.03)
    bar(p, "frame", at(x, y + 0.18 * tall, z + s * 0.01), (wide, 0.13, 0.11), 0.03)
    if flap:
        e = r.choice((-1, 1)) * wide / 2
        rag(p, r, (x + e, y + tall * 0.46, z + s * 0.06), (x + e, y - tall * 0.30, z + s * 0.06), (-math.copysign(1, e) * 0.8, -0.35, 0), (0, 0.1, s), r.uniform(3.0, 5.2))


def stands(p, x, s, z, y0, y1):
    """One of the frames: two posts well out from her side, tied back to it and to each other, with a tie across every bay by turns."""
    far = z + s * STANDS
    n = max(2, round((y1 - y0) / 2.1))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    for d in (-0.55, 0.55):
        girder(p, "frame", (x + d, y0 - 0.1, far), (x + d, y1 + 0.1, far), 0.20, 0.26, 0.04, 0.02)
        for k, y in enumerate(ys):
            girder(p, "frame", (x + d, y, z), (x + d, y, far), 0.12, 0.16, 0.03, 0.01)
            if k < n:
                a, b = ((z, far), (far, z))[k % 2]
                girder(p, "frame", (x + d, y, a), (x + d, ys[k + 1], b), 0.09, 0.09, 0.02, 0.01)
    for k, y in enumerate(ys):
        girder(p, "frame", (x - 0.55, y, far), (x + 0.55, y, far), 0.12, 0.14, 0.03, 0.01)
        if k < n:
            girder(p, "frame", (x - 0.55 if k % 2 else x + 0.55, y, far), (x + 0.55 if k % 2 else x - 0.55, ys[k + 1], far), 0.08, 0.08, 0.02, 0.01)


#: How far each pair of frames goes on over her top, where the leaves were wound up to from both sides.
OVER = (4.2, 0.0, 6.4, 0.0, 3.0)


def topside(p, r, y):
    """What stands on her top, and makes her a shape against the dark from as far off as the ship: a yard across each pair of the tall frames,
    three cradles with two tanks of water still in them, and the lining of the third bay, that came out whole and froze as it blew."""
    for k in (0, 2, 4):
        x, high = min(54.5 + BAY * k, 109.7), y + OVER[k] - 0.3
        for d in (-0.55, 0.55):
            girder(p, "frame", (x + d, high, MID - 11.0), (x + d, high, MID + 11.0), 0.46, 0.50, 0.06, 0.03)
        for i in range(10):
            z = MID - 11.0 + 2.2 * i
            girder(p, "frame", (x - 0.55 if i % 2 else x + 0.55, high, z), (x + 0.55 if i % 2 else x - 0.55, high, z + 2.2), 0.12, 0.12, 0.02, 0.01)
        for s in (-1, 1):
            girder(p, "frame", (x, y, MID + s * 3.0), (x, high, MID + s * 7.5), 0.42, 0.42, 0.05, 0.02)
    rad, long = 2.35, 11.0
    for n, z in enumerate((MID - 5.2, MID, MID + 5.2)):
        x = 84.4 if n else 96.8
        for t in (2.2, long - 2.2):
            for d in (-1, 1):
                girder(p, "frame", (x + t, y, z + d * 2.0), (x + t, y + 1.5, z + d * 2.4), 0.34, 0.30, 0.04, 0.02)
            girder(p, "frame", (x + t, y + 0.35, z - 2.1), (x + t, y + 0.35, z + 2.1), 0.34, 0.30, 0.04, 0.02)
        if n != 1:
            tank(p, x, y + 0.5 + rad, z, long, rad)
        else:  # its straps, let go
            for t in (2.2, long - 2.2):
                p.pipe("frame", [(x + t, y + 1.5, z + 2.4), (x + t + 0.3, y + 3.6, z + 3.0), (x + t + 1.0, y + 5.0, z + 2.0), (x + t + 1.2, y + 5.3, z + 0.4)], 0.09, 0.6, 8)
    for n in range(4):
        x = 69.6 + n * 2.6
        rag(p, r, (x, y - 0.1, MID + 5.6 - n * 0.7), (x + 2.8, y - 0.1, MID + 5.0 - n * 0.7), (0.35, 1, -0.25), (0.7, 0.1, 0.5), r.uniform(8.0, 12.5), 12, 16)


def hold():
    """The cargo's box, pale, so that the sun should not get at it, with a port over each walk and the leaves folded over them."""
    p, r, torn = Piece("HullHold"), random.Random(7), random.Random(70)
    x0, x1, y0, y1, half = HOLD
    cy, tall, n = (y0 + y1) / 2, y1 - y0, 8
    x0, x1 = x0 - 0.45, x1 + 0.6
    pw, ph, py = PORT
    ports = [ALONG + BAY * k for k in range(4)]
    for s in (-1, 1):
        z = MID + s * (half + 0.50)
        turn = 0 if s > 0 else 180
        p.box("shadow", at((x0 + x1) / 2, py + ph / 2 + 0.25 + (y1 - py - ph / 2 - 0.25) / 2, z - s * 0.10), (x1 - x0, y1 - py - ph / 2 - 0.25, 0.03), 0)
        p.box("shadow", at((x0 + x1) / 2, (y0 + py - ph / 2 - 0.25) / 2, z - s * 0.10), (x1 - x0, py - ph / 2 - 0.25 - y0, 0.03), 0)
        edges = [x0] + [v for q in ports for v in (q - pw / 2 - 0.2, q + pw / 2 + 0.2)] + [x1]
        for a, b in zip(edges[::2], edges[1::2]):
            p.box("shadow", at((a + b) / 2, py, z - s * 0.10), (b - a, ph + 0.52, 0.03), 0)
        for q in ports:
            m = at(q, py, z, turn)
            pierced(p, "tan", m, rounded(3.3, 2.5, 0.14, 4), [rounded(pw + 0.06, ph + 0.06, 0.34, 8)], 0.14, 0.04)
            bezel(p, "steel", m @ at(0, 0, 0.05), (pw + 0.40, ph + 0.40, 0.48), (pw + 0.04, ph + 0.04, 0.34), 0.10, 0.03, n=8)
        cells = 16
        step = (x1 - x0) / cells
        for k in range(cells):
            x = x0 + (k + 0.5) * step
            for row, (y, hh) in enumerate(((-5.35, 3.1), (-2.10, 3.1), (5.0, 3.7), (7.95, 2.0))):
                mat, lies = "tan" if r.random() < 0.85 else "tan_pale", r.uniform(-0.01, 0.01)
                if (s, k, row) in GONE:
                    opened(p, torn, x, y, z, s, step, hh, (k + row) % 2 == 0)
                    continue
                shell(p, mat, at(x, y, z + lies, turn), (step - 0.09, hh - 0.09, 0.14), 0.16, 0.05)
            a, b = x - step / 2, x + step / 2  # beside the ports, cut to fit
            for q in ports:
                if a < q + 1.70 and b > q - 1.70:
                    a, b = (a, min(b, q - 1.70)) if x < q else (max(a, q + 1.70), b)
            if b - a > 0.5:
                shell(p, "tan", at((a + b) / 2, 1.38, z, turn), (b - a - 0.09, 3.6, 0.14), 0.16, 0.05)
        for q in ports:
            shell(p, "tan", at(q, -0.12, z, turn), (3.30, 0.70, 0.14), 0.14, 0.05)
            shell(p, "tan", at(q, 3.04, z, turn), (3.30, 0.28, 0.14), 0.10, 0.04)
    # The top and the foot, with broad ribs over them that the sides hang from.
    for y, pitch in ((y1 + 0.50, 90), (y0 - 0.50, -90)):
        clad(p, r, "tan", at((x0 + x1) / 2, y, MID, 0, pitch), x1 - x0, half * 2 - 0.6, 16, 4, corner=0.18, skip=BARE if pitch > 0 else ())
        p.box("shadow", at((x0 + x1) / 2, y - math.copysign(0.10, pitch), MID), (x1 - x0, 0.03, half * 2 + 0.7), 0)
        for k in range(5):
            x = 54.5 + BAY * k
            bar(p, "frame", at(min(x, x1 - 0.3), y + math.copysign(0.12, pitch), MID), (0.7, 0.34, half * 2 + 0.6), 0.08)
        for s in (-1, 1):
            bar(p, "frame", at((x0 + x1) / 2, y - math.copysign(0.02, pitch), MID + s * (half + 0.50)), (x1 - x0, 0.42, 0.42), 0.10)
    for k in range(5):  # down her sides, between one leaf and the next
        x = 54.5 + BAY * k
        for s in (-1, 1):
            bar(p, "frame", at(min(x, x1 - 0.3), cy, MID + s * (half + 0.60)), (0.60, tall + 0.6, 0.30), 0.08)
            top = BROKEN.get((s, k), y1 + 0.5 + OVER[k])
            stands(p, min(x, x1 - 0.7), s, MID + s * (half + 0.62), y0 - 0.4, top)
            if (s, k) in BROKEN:  # bent out where it was torn from
                for d in (-0.55, 0.55):
                    p.pipe("frame", [(x + d, top, MID + s * (half + 0.62 + STANDS)), (x + d, top + 1.0, MID + s * (half + 0.7 + STANDS)), (x + d * 1.3, top + 1.9 + d, MID + s * (half + 1.7 + STANDS)), (x + d * 1.5 + 0.4, top + 2.1 + d, MID + s * (half + 2.9 + STANDS))], 0.085, 0.4, 8)
                rag(p, torn, (x - 0.5, y1 - 0.4, MID + s * (half + 0.75)), (x + 0.5, y1 - 0.4, MID + s * (half + 0.75)), (0.1, -1, 0.1 * s), (0.25, 0, s), 6.5)
    # Where the top is bare: ribs, and the foil under them, blown up through the gap.
    wide, deep = (x1 - x0) / 16, (half * 2 - 0.6) / 4
    for i, j in BARE:
        x, z = x0 + (i + 0.5) * wide, MID + half - 0.3 - (j + 0.5) * deep
        for u in (-0.3, 0.05, 0.36):
            bar(p, "frame", at(x + u * wide, y1 + 0.46, z), (0.14, 0.12, deep), 0.03)
        rag(p, torn, (x - wide * 0.45, y1 + 0.47, z - deep * 0.42), (x + wide * 0.45, y1 + 0.47, z - deep * 0.42), (0, 0.05, 1), (0.1, 1, 0), torn.uniform(4.0, 7.5))
    topside(p, torn, y1 + 0.6)
    # Her two ends: what the waist goes into, and what the neck comes out of.
    pierced(p, "frame", at(x0, cy, MID, 90), rounded(half * 2 + 1.0, tall + 1.0, 0.5, 5), [moved(rounded(7.3, 4.8, 0.6, 6), 0, 1.5 - cy)], 0.24, 0.06)
    clad(p, r, "tan", at(x0 - 0.16, cy, MID, -90), half * 2 + 0.2, tall + 0.2, 5, 5, skip={(1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3)})
    pierced(p, "frame", at(x1, cy, MID, 90), rounded(half * 2 + 1.0, tall + 1.0, 0.5, 5), [rounded(10.6, 10.6, 5.2, 14)], 0.24, 0.06)
    for i in (-1, 1):
        for j in (-1, 1):
            shell(p, "tan", at(x1 + 0.16, cy + j * 6.6, MID + i * 4.2, 90), (8.0, 3.1, 0.14), 0.3, 0.05)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def neck():
    """What the vapour came down: ten metres across where it leaves the hold and four at the tent, in hoops, with a bellows where it could swing."""
    p = Piece("HullNeck")
    m = at(111.0, 1.0, MID, 90, FACE)
    rings = [(5.3, 0.0), (5.3, 0.9), (4.9, 1.5), (3.6, 5.0), (3.1, 6.6), (3.0, 7.4)]
    for k in range(6):
        rings += [(3.45, 7.7 + k * 0.62), (3.0, 8.0 + k * 0.62)]
    rings += [(3.0, 11.6), (3.4, 12.4), (3.4, 13.4)]
    p.lathe("pad", m, rings + [(q[0] - 0.12, q[1]) for q in reversed(rings)], 80)
    for t, rad in ((0.45, 5.34), (2.6, 4.52), (4.8, 3.72), (6.9, 3.10), (12.9, 3.44)):
        p.lathe("frame", at(111.0 + t, 1.0, MID, 90, FACE), [(rad, -0.16), (rad + 0.22, -0.16), (rad + 0.22, 0.16), (rad, 0.16)], 80)
    for k in range(6):
        a = math.radians(60 * k + 30)
        girder(p, "frame", (111.4, 1.0 + 5.7 * math.sin(a), MID + 5.7 * math.cos(a)), (124.0, 1.0 + 4.1 * math.sin(a), MID + 4.1 * math.cos(a)), 0.26, 0.26)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def rib(k, u, many=12, spread=1.0):
    """A place on rib k of the tent: `u` from its foot, 0, to its tip."""
    a = math.radians(360 / many * k + 11)
    out = (3.6 + 16.4 * math.sin(u * math.pi / 2) ** 0.9) * spread
    along = 124.0 + 30.0 * u ** 1.35
    return (along, 1.0 + out * math.sin(a), MID + out * math.cos(a))


def tent():
    """Twelve ribs that opened round a piece of ice as big as a house, and the rags of what was stretched on them."""
    p, r = Piece("HullTent"), random.Random(21)
    p.lathe("iron", at(123.4, 1.0, MID, 90, FACE), [(3.3, 0.0), (4.3, 0.0), (4.3, 0.9), (3.3, 0.9)], 72)
    many, bent = 12, {4: 0.55, 9: 0.35}
    ends = {}
    for k in range(many):
        most = 1.0 if k not in bent else bent[k]
        ends[k] = most
        pts = [rib(k, most * i / 14) for i in range(15)]
        if k in bent:  # snapped, and folded back on itself
            x, y, z = pts[-1]
            pts += [(x - 1.6, y + (y - 1) * 0.10, z + (z - MID) * 0.10), (x - 4.2, y + (y - 1) * 0.12, z + (z - MID) * 0.12)]
        p.pipe("iron", pts, 0.17, None, 14)
        inner = [(x + 0.1, 1 + (y - 1) * 0.945, MID + (z - MID) * 0.945) for x, y, z in pts[:15]]
        p.pipe("frame", inner, 0.07, None, 10)
        for i in range(1, 14, 2):
            p.pipe("frame", [inner[i], pts[i + 1]], 0.035, None, 8)
        x, y, z = pts[0]
        p.lathe("steel", at(x, y, z), [(0, -0.3), (0.32, -0.3), (0.32, 0.3), (0, 0.3)], 24)
    # The cloth: whole near the neck, in tatters farther out. It hangs in between, for nothing pulls it any way.
    n, rows = 10, 26
    for k in range(many):
        q = (k + 1) % many
        reach = [min(ends[k], ends[q]) * (0.42 + 0.55 * r.random()) for _ in range(3)]
        tears = [r.uniform(0, math.tau) for _ in range(4)]
        def edge(v):
            base = reach[0] * (1 - v) ** 2 + 2 * reach[1] * v * (1 - v) + reach[2] * v * v
            return max(0.10, min(min(ends[k], ends[q]) * 0.99, base + 0.07 * math.sin(9 * v + tears[0]) + 0.045 * math.sin(23 * v + tears[1]) + 0.03 * math.sin(51 * v + tears[2])))
        grid = []
        for j in range(rows + 1):
            row = []
            for i in range(n * 2 + 1):
                v = i / (n * 2)
                u = edge(v) * j / rows
                a, b = rib(k, u), rib(q, u)
                sag = 1 - (0.13 + 0.05 * math.sin(tears[3] + 7 * u)) * math.sin(math.pi * v) - 0.018 * math.sin(v * 17 + u * 23 + tears[0])
                x = a[0] + (b[0] - a[0]) * v
                y, z = a[1] + (b[1] - a[1]) * v, a[2] + (b[2] - a[2]) * v
                row.append((x, 1 + (y - 1) * sag, MID + (z - MID) * sag))
            grid.append(row)
        sheet(p, "silver", grid)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def sheet(p, mat, grid, thick=0.03):
    """A cloth with two sides."""
    from mathutils import Vector
    rows, cols = len(grid), len(grid[0])
    pts = [Vector(q) for row in grid for q in row]
    normal = [Vector((0, 0, 0)) for _ in pts]
    faces = []
    for j in range(rows - 1):
        for i in range(cols - 1):
            f = (j * cols + i, j * cols + i + 1, (j + 1) * cols + i + 1, (j + 1) * cols + i)
            faces.append(f)
            m = (pts[f[1]] - pts[f[0]]).cross(pts[f[3]] - pts[f[0]])
            for q in f:
                normal[q] += m
    for m in normal:
        if m.length > 0:
            m.normalize()
    over = [q + m * thick / 2 for q, m in zip(pts, normal)]
    under = [q - m * thick / 2 for q, m in zip(pts, normal)]
    k = len(pts)
    rim = [i for i in range(cols)] + [j * cols + cols - 1 for j in range(1, rows)] + [(rows - 1) * cols + i for i in range(cols - 2, -1, -1)] + [j * cols for j in range(rows - 2, 0, -1)]
    sides = [(rim[i], rim[i] + k, rim[(i + 1) % len(rim)] + k, rim[(i + 1) % len(rim)]) for i in range(len(rim))]
    raw(p, mat, over + under, faces + [tuple(q + k for q in reversed(f)) for f in faces] + sides, smooth=True)


def raw(p, mat, verts, faces, smooth=False):
    """Corners and faces straight into a piece."""
    slot, made = p._slot(mat), [p.bm.verts.new(tuple(v)) for v in verts]
    for f in faces:
        n = p.bm.faces.new([made[i] for i in f])
        n.material_index, n.smooth = slot, smooth


def stern():
    """Her engine, as far off as they could put it: a cone of water to stand behind, a boom, and three bells."""
    p, r = Piece("HullStern"), random.Random(9)
    cy = 1.4
    cz = MID + 6.8
    p.lathe("ceramic", at(-5.3, cy, cz, -90, FACE), [(0, 0.0), (4.4, 0.0), (4.7, 0.3), (4.7, 1.0), (3.3, 5.0), (3.0, 5.6), (0, 5.6)], 80)
    for t, rad in ((0.65, 4.72), (2.6, 4.18), (4.7, 3.42)):
        p.lathe("frame", at(-5.3 - t, cy, cz, -90, FACE), [(rad, -0.14), (rad + 0.12, -0.14), (rad + 0.12, 0.14), (rad, 0.14)], 80)
    x0, x1, w = -10.9, -37.0, 1.5
    corners = [(cy + a * w, cz + b * w) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    n = 8
    for y, z in corners:
        p.pipe("iron", [(x0, y, z), (x1, y, z)], 0.13, None, 14)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        for i in range(4):
            (ya, za), (yb, zb) = corners[i], corners[(i + 1) % 4]
            p.pipe("iron", [(x, ya, za), (x, yb, zb)], 0.08, None, 10)
            if k < n:
                p.pipe("iron", [(x, ya, za), (x + (x1 - x0) / n, yb, zb)] if (k + i) % 2 else [(x, yb, zb), (x + (x1 - x0) / n, ya, za)], 0.06, None, 10)
    p.pipe("pad", [(x0, cy - 0.4, cz), (x1, cy - 0.4, cz)], 0.42, None, 28)
    p.pipe("bone", [(x0, cy + 0.5, cz + 0.5), (x1, cy + 0.5, cz + 0.5)], 0.18, None, 18)
    p.lathe("coil", at(x1, cy, cz, -90, FACE), [(0, -0.2), (2.4, -0.2), (3.0, 0.3), (3.2, 1.4), (3.2, 7.0), (2.7, 8.0), (0, 8.0)], 72)
    for k in range(7):
        p.lathe("frame", at(x1 - 1.5 - k * 0.9, cy, cz, -90, FACE), [(3.18, -0.22), (3.46, -0.22), (3.46, 0.22), (3.18, 0.22)], 72)
    for k in range(3):
        a = math.radians(120 * k + 90)
        y, z = cy + 1.75 * math.sin(a), cz + 1.75 * math.cos(a)
        bell = [(0.42, 0.0), (0.36, 0.45), (0.62, 1.0), (1.02, 1.9), (1.34, 3.1), (1.50, 4.4)]
        p.lathe("bronze", at(x1 - 7.8, y, z, -90, FACE), bell + [(q[0] - 0.06, q[1]) for q in reversed(bell)], 56)
        for t, rad in ((1.0, 0.64), (1.9, 1.04), (3.1, 1.36)):
            p.lathe("burnt", at(x1 - 7.8 - t, y, z, -90, FACE), [(rad - 0.04, -0.05), (rad + 0.06, -0.05), (rad + 0.06, 0.05), (rad - 0.04, 0.05)], 56)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def rime():
    """What got out by her seams and froze there: a lip of it along every joint, and feathers standing out of that. It
    took best where she is coldest: long in her shade, short where the sun gets at it, and all of it leaning away from the sun."""
    p, r = Piece("HullRime"), random.Random(33)
    verts, faces = [], []
    sun = (-0.22, 0.60, 0.74)  # towards it: the way she has lain these hundred years

    def feather(at_, out, long):
        size = math.sqrt(sum(v * v for v in out))
        flat = [v / size for v in out]
        lit = max(0.0, sum(flat[i] * sun[i] for i in range(3)))
        long *= 1 - 0.8 * lit
        ox, oy, oz = (flat[i] + 0.75 * (lit * flat[i] - sun[i]) + r.uniform(-0.28, 0.28) for i in range(3))
        d = math.sqrt(ox * ox + oy * oy + oz * oz) or 1.0
        ox, oy, oz = ox / d, oy / d, oz / d
        sx, sy, sz = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)
        dot = sx * ox + sy * oy + sz * oz
        sx, sy, sz = sx - dot * ox, sy - dot * oy, sz - dot * oz
        d = math.sqrt(sx * sx + sy * sy + sz * sz) or 1.0
        w = long * r.uniform(0.07, 0.13)
        sx, sy, sz = sx / d * w, sy / d * w, sz / d * w
        bx, by, bz = (oy * sz - oz * sy) * 0.3, (oz * sx - ox * sz) * 0.3, (ox * sy - oy * sx) * 0.3
        k = len(verts)
        x, y, z = at_
        for t, v in ((0.0, 0.6), (0.45, 1.0)):  # three sided and flat, so that it is seen from either hand
            for a, b in ((-1, 0), (1, 0), (0, 1)):
                verts.append((x + ox * long * t + (a * sx + b * bx) * v, y + oy * long * t + (a * sy + b * by) * v, z + oz * long * t + (a * sz + b * bz) * v))
        verts.append((x + ox * long, y + oy * long, z + oz * long))
        for a in range(3):
            b = (a + 1) % 3
            faces.append((k + a, k + b, k + 3 + b, k + 3 + a))
            faces.append((k + 3 + a, k + 3 + b, k + 6))

    rough = random.Random(5)

    def seam(a, b, out, much, big, step=0.35):
        """Along a line, thick here and thin there, and nothing at its two ends. With a short `step` its lip is as lumpy as it is seen from near by."""
        long = math.dist(a, b)
        swell = [r.uniform(0, math.tau) for _ in range(3)]
        for _ in range(int(long * much * 0.7)):
            u = r.random()
            s = 0.5 + 0.5 * math.sin(u * long * 0.55 + swell[0]) * math.sin(u * long * 0.21 + swell[1])
            if r.random() > 0.12 + 0.95 * s:
                continue
            q = tuple(a[i] + (b[i] - a[i]) * u + r.gauss(0, 0.045) for i in range(3))
            feather(q, out, big * (0.18 + 0.95 * s * r.random() ** 1.4))
        # The lip under them.
        n = max(4, int(long / step))
        pts, rad = [], []
        for i in range(n + 1):
            u = i / n
            s = 0.5 + 0.5 * math.sin(u * long * 0.55 + swell[0]) * math.sin(u * long * 0.21 + swell[1])
            pts.append(tuple(a[j] + (b[j] - a[j]) * u for j in range(3)))
            rad.append(0.015 + 0.10 * s * big + 0.02 * math.sin(u * long * 5.1 + swell[2]) * s)
            rad[-1] *= min(1.0, u * long / 0.7, (1 - u) * long / 0.7) ** 0.6
            if step < 0.2:
                rad[-1] *= rough.uniform(0.45, 1.25)
                pts[-1] = tuple(v + rough.gauss(0, 0.012) for v in pts[-1])
        lip(verts, faces, pts, rad)

    # Round the porch, thick: the last way out of her that anybody used.
    z = 1.27
    for a, b, out in (((-2.2, -0.45, z), (-2.2, 3.0, z), (-0.7, 0, 1)), ((2.2, -0.45, z), (2.2, 3.0, z), (0.7, 0, 1)), ((-2.1, 3.12, z), (2.1, 3.12, z), (0, 0.7, 1)), ((-2.1, -0.56, z), (2.1, -0.56, z), (0, -0.7, 1))):
        seam(a, b, out, 95, 0.20 if out[1] < 0 else 0.55, 0.09)  # kept short below, or they are icicles, and nothing here ever dripped
    # Every hoop of the long way, and where it joins her head and the waist.
    for k in range(9):
        x = 5.0 + k * 29.0 / 8
        big = 0.9 if k in (0, 8) else r.uniform(0.35, 0.65)
        for s in (-1, 1):
            zz = MID + s * 2.42
            seam((x - 0.2, 0.2, zz), (x - 0.2, 2.5, zz), (0, 0, s), 55, big)
            seam((x - 0.2, 2.6, zz - s * 0.1), (x - 0.2, 3.65, zz - s * 1.1), (0, 0.7, s * 0.7), 50, big)
            seam((x - 0.2, 0.1, zz - s * 0.1), (x - 0.2, -0.95, zz - s * 1.1), (0, -0.7, s * 0.7), 50, big)
        seam((x - 0.2, 3.66, MID - 1.1), (x - 0.2, 3.66, MID + 1.1), (0, 1, 0), 50, big)
    # Along her head, where it is quilt against quilt.
    for k in range(1, 6):
        zz = 1.05 - k * 21.55 / 6
        for s in (-1, 1):
            if s > 0 and zz < -13:
                continue
            seam((s * 5.16, -0.9, zz + 0.14), (s * 5.16, 3.7, zz + 0.14), (s, 0, 0.3), 26, 0.34)
    # The hold's edges, and down beside her ribs.
    for s in (-1, 1):
        zz = MID + s * 8.74
        for y, v in ((9.70, 0.8), (-7.70, -0.8)):
            seam((53.8, y, zz), (110.9, y, zz), (0, v, s * 0.8), 34, 0.85)
        for k in range(5):
            x = min(54.5 + BAY * k, 110.7) - 0.34
            seam((x, -6.8, zz - s * 0.05), (x, 8.8, zz - s * 0.05), (-0.4, 0, s), 30, 0.60)
    for k in range(24):  # round the neck, where it leaves the hold
        a, b = math.tau * k / 24, math.tau * (k + 1) / 24
        seam((111.1, 1 + 5.62 * math.sin(a), MID + 5.62 * math.cos(a)), (111.1, 1 + 5.62 * math.sin(b), MID + 5.62 * math.cos(b)), (0.5, math.sin(a), math.cos(a)), 46, 0.8)
    raw(p, "rime", verts, faces)
    return lean(p)


def lip(verts, faces, pts, rad, sides=7):
    """A lumpy round of ice along some points."""
    n = len(pts)
    base = len(verts)
    for i, q in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = [b[j] - a[j] for j in range(3)]
        m = math.sqrt(sum(v * v for v in d)) or 1.0
        d = [v / m for v in d]
        ref = (0.0, 1.0, 0.0) if abs(d[1]) < 0.8 else (1.0, 0.0, 0.0)
        u = (d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0])
        m = math.sqrt(sum(v * v for v in u))
        u = [v / m for v in u]
        w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        for k in range(sides):
            t = math.tau * k / sides
            verts.append(tuple(q[j] + rad[i] * (math.cos(t) * u[j] + math.sin(t) * w[j]) for j in range(3)))
    for i in range(n - 1):
        for k in range(sides):
            a, b = base + i * sides + k, base + i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))


if __name__ == "__main__":
    start(soft=0.05, grid=1.6, near=0.9)
    head(), trunk(), waist()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.05, 3.0, 1.6
    tanks(), hold(), neck(), stern(), tent(), rime()
    export(sys.argv[sys.argv.index("--") + 1])
