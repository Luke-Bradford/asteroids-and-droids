"""The Kettle's after half: the rooms sixty-six people slept in, the small plant that kept them warm, and the hold behind it with the black plates
in it and the great leaves outside.

blender --background --factory-startup --python tools/blender/kettle_aft.py -- <out.glb>
Rooms are drawn with their mouth at 0, going along -z, the middle of their deck at x 0. mill_aft.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from kettle import WAY, quilt  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, girder, loft, louvres, moved, pierced, pod, rounded, shell, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402
from mathutils import Vector  # noqa: E402

W, H = 6.05, 3.0
BEDS, PLANT = 12.0, 7.0
HW, FLOOR, ROOF, BAY = 16.05, -7.0, 9.0, 14.0
PORT = (2.6, 1.3)
SEES = (1.62, 1.50)  # the plant room's windows on the hold, and how far to either side of the gate
SIDE = 2.12
KEEP |= {n: 0.9 for n in ("AftBeds", "AftPlant", "AftPartition", "AftGate", "HoldBay", "HoldHead", "HoldEnd")}
KEEP |= {n: 0.8 for n in ("Ticker2", "Tap", "ColdBank", "GreatLeaf", "GreatLeafOut", "GreatLeafTorn", "GreatLeafBare", "Sling", "SlingOpen", "SlingSmall")}


def shadowed(p, w, h, long, y=0.0):
    """Dark behind everything, so that nothing of the outside shows between two plates."""
    for s in (-1, 1):
        p.box("shadow", at(s * (w / 2 + 0.26), y + h / 2, -long / 2), (0.03, h + 0.5, long), 0)
    p.box("shadow", up(0, y - 0.14, -long / 2), (w + 0.5, long, 0.03), 0)
    p.box("shadow", at(0, y + h + 0.22, -long / 2), (w + 0.5, 0.03, long), 0)


def decked(p, w, long, nx, nz):
    for i in range(nx):
        for j in range(nz):
            pierced(p, "sole", up(-w / 2 + (i + 0.5) * w / nx, -0.05, -(j + 0.5) * long / nz), rounded(w / nx - 0.014, long / nz - 0.014, 0.05, 2), [], 0.08, 0.01)


def beds():
    """Six cells once, three to a side. The walls between them were taken out, and what is left of each is a track along the deck and one overhead."""
    p, r = Piece("AftBeds"), random.Random(12)
    shadowed(p, W, H, BEDS)
    decked(p, W, BEDS, 3, 6)
    cell = BEDS / 3
    for s in (-1, 1):
        for k in range(3):
            z = -(k + 0.5) * cell
            for j in range(2):  # padded, two lengths to a cell
                m = at(s * (W / 2 + 0.05), 0, z + (0.5 - j) * (cell / 2 - 0.05), -90 * s)
                quilt(p, m @ at(0, 1.98, 0), cell / 2 - 0.12, 1.34, 3)
                quilt(p, m @ at(0, 0.76, 0), cell / 2 - 0.12, 1.00, 3)
            shell(p, "liner_dark", at(s * (W / 2 + 0.05), 0.12, z, -90 * s) @ at(0, 0, 0.02), (cell - 0.16, 0.22, 0.10), 0.03, 0.02)
            # Rounded into the roof, with a register that the warmth came out of.
            shell(p, "liner", at(s * (W / 2 - 0.22), H - 0.18, z, -90 * s, 45), (cell - 0.14, 0.62, 0.06), 0.08, 0.02)
            louvres(p, at(s * (W / 2 - 0.245), H - 0.205, z, -90 * s, 45), 1.9, 0.20, 7)
            # Each had a locker with a name on it, let into the end of the wall by the way through.
        for k in range(4):  # posts where the walls between them stood
            z = min(max(-k * cell, -BEDS + 0.10), -0.10)
            loft(p, "steel", up(s * (W / 2 - 0.02), 0, z), [(0.26, 0.16, 0.03, 0.0), (0.18, 0.13, 0.03, 0.4), (0.18, 0.13, 0.03, 2.3), (0.44, 0.16, 0.03, H, -s * 0.12, 0.0)], n=4)
        for k in (1, 2):  # and the tracks, with the holes the bolts came out of
            z = -k * cell
            bar(p, "steel", up(s * (W / 2 - 1.12), 0.010, z), (1.95, 0.10, 0.03), 0.01)
            bar(p, "steel", at(s * (W / 2 - 1.12), H - 0.03, z), (1.95, 0.05, 0.10), 0.01)
            for i in range(6):
                shell(p, "shadow", up(s * (W / 2 - 0.35 - i * 0.31), 0.0262, z), (0.026, 0.026, 0.002), 0.012, 0)
            # What the slings are made fast to: a wire at the height of a head, and one at the foot.
            for y in (0.34, 2.28):
                p.pipe("steel", [(s * (W / 2 - 0.05), y, z), (s * (W / 2 - 2.05), y, z)], 0.007, None, 8)
            p.pipe("steel", [(s * (W / 2 - 2.05), 0.0, z), (s * (W / 2 - 2.05), H, z)], 0.026, None, 16)
            for y in (0.02, H - 0.04):
                p.lathe("steel", at(s * (W / 2 - 2.05), y, z), [(0, -0.015), (0.062, -0.015), (0.062, 0.015), (0, 0.015)], 20)
    for k in range(3):  # overhead
        z = -(k + 0.5) * cell
        for i in range(4):
            bar(p, "liner_dark", at(-W / 2 + 0.42 + (i + 0.5) * (W - 0.84) / 4, H + 0.03, z), ((W - 0.84) / 4 - 0.03, 0.10, cell - 0.16), 0.03)
        for x in (-1.0, 1.0):
            bar(p, "iron", at(x, H - 0.045, z), (0.36, 0.06, 1.5), 0.02)
            p.box("strip", at(x, H - 0.08, z), (0.22, 0.02, 1.4), 0.008)
    # The warm line from the plant, in its jacket, with a branch to either side at each cell; and the great cold one beside it.
    p.pipe("cloth", [(0.20, H - 0.16, 0.0), (0.20, H - 0.16, -BEDS)], 0.075, None, 20)
    p.pipe("cloth", [(-0.24, H - 0.17, 0.0), (-0.24, H - 0.17, -BEDS)], 0.105, None, 20)
    for k in range(3):
        z = -(k + 0.5) * cell
        p.pipe("copper", [(0.20, H - 0.16, z), (0.62, H - 0.13, z), (W / 2 - 0.30, H - 0.13, z)], 0.022, 0.10, 12)
        p.pipe("copper", [(0.20, H - 0.16, z - 0.2), (0.10, H - 0.02, z - 0.2), (-0.62, H - 0.02, z - 0.2), (-W / 2 + 0.30, H - 0.10, z - 0.2)], 0.022, 0.10, 12)
        for q in (z + 0.9, z - 0.9):
            p.lathe("steel", at(-0.24, H - 0.17, q, 0, FACE), [(0.100, -0.025), (0.116, -0.025), (0.116, 0.025), (0.100, 0.025)], 24)
            p.lathe("steel", at(0.20, H - 0.16, q, 0, FACE), [(0.070, -0.02), (0.086, -0.02), (0.086, 0.02), (0.070, 0.02)], 24)
    # A rail either side of the way down the middle, high up, where a hand would want it.
    for s in (-1, 1):
        p.pipe("steel", [(s * 0.94, 2.28, -0.3), (s * 0.94, 2.28, -BEDS + 0.3)], 0.020, None, 14)
        for k in range(4):
            z = min(max(-k * cell, -BEDS + 0.32), -0.32)
            p.pipe("steel", [(s * 0.94, 2.28, z), (s * 0.94, H, z)], 0.014, None, 10)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def cloth(p, w, h, deep, foot=0.90, sag=0.0, mat="cloth"):
    """A sack somebody slept in, standing, its back to z 0: wide at the shoulders and drawn in at the foot, quilted across."""
    rows, n = 13, 9
    grid = []
    for j in range(rows + 1):
        v = j / rows
        wide = w * (foot + (1 - foot) * math.sin(min(1.0, v * 1.35) * math.pi / 2)) * (1 - 0.22 * max(0.0, v - 0.88) / 0.12) * (1 - 0.16 * max(0.0, 0.10 - v) / 0.10)
        fat = deep * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.10 + v * 0.88)) ** 0.6)
        pinch = 0.80 if j % 3 == 0 and 0 < j < rows else 1.0
        grid.append([((i / n - 0.5) * wide, 0.36 + v * h - sag * math.sin(math.pi * i / n) * v, fat * pinch * math.sin(math.pi * (0.06 + 0.88 * i / n)) ** 0.7) for i in range(n + 1)])
    return grid


def sling(name, w, h, opened=False):
    """One of sixty, run up out of blankets and strap: a back, a front laced to it, a hood, and a strap at each corner to the wires."""
    p, r = Piece(name), random.Random(len(name))
    grid = cloth(p, w, h, 0.17 if not opened else 0.10, sag=0.02)
    rings = []
    for row in grid:
        front = [(x, y, z + 0.02) for x, y, z in row]
        back = [(x, y, 0.0) for x, y, _ in reversed(row)]
        rings.append(front + back)
    from parts import skin
    skin(p, "cloth", rings, True, False, True)
    if opened:  # its front folded down where somebody got out, and nobody did it up
        shell(p, "pad", at(0.02, 0.36 + h * 0.60, 0.13, 0, -14), (w * 0.92, h * 0.30, 0.05), 0.07, 0.022)
        shell(p, "pad", at(0, 0.36 + h * 0.83, 0.075), (w * 0.72, h * 0.22, 0.05), 0.08, 0.022)
    else:
        shell(p, "pad", at(0, 0.36 + h * 0.90, 0.10), (w * 0.60, h * 0.15, 0.09), 0.06, 0.03)
    front = 0.186 if not opened else 0.120  # laced up the middle, one long line of it
    p.pipe("rubber", [(0.045 * (1 if k % 2 else -1), 0.36 + h * (0.08 + 0.052 * k), front - 0.05 * max(0.0, 0.18 - k * 0.05)) for k in range(12)], 0.0045, None, 6)
    for s in (-1, 1):
        for y0, y1 in ((0.36 + h - 0.05, 0.36 + h + 0.11), (0.40, 0.31)):
            x = s * w * (0.34 if y0 > 1 else 0.30)
            p.pipe("cloth", [(x, y0, 0.05), (x * 1.10, y1, 0.02)], 0.011, None, 8)
            p.lathe("steel", at(x * 1.10, y1, 0.02, 0, FACE), [(0.010, -0.004), (0.020, -0.004), (0.020, 0.004), (0.010, 0.004)], 14)
    # A strip of tape with a name on it.
    shell(p, "paper", at(-w * 0.10, 0.36 + h * 0.735, 0.196 if not opened else 0.168, 0, -4 if not opened else -14, r.uniform(-3, 3)), (0.17, 0.034, 0.002), 0.004, 0)
    return lean(p)


def partition():
    """Between the sleeping places and the plant's room, 0.4 thick. Its front looks along +z."""
    p = Piece("AftPartition")
    through(p, 1.2, [], 0.4)
    # Hooks beside the way, and what still hangs on two of them.
    for i in range(4):
        x = 1.15 + 0.32 * i
        p.pipe("steel", [(x, 1.86, 0.0), (x, 1.84, 0.075), (x, 1.90, 0.095)], 0.008, 0.02, 10)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def through(p, w, holes, deep):
    """A wall across, right to the sides, with one way through it in the middle and a lip of steel to that on both faces."""
    _, h, c = WAY
    c = min(c, w * 0.32)
    cut = [moved(rounded(w, h, c, 7), 0, h / 2 + 0.06 - H / 2)] + [moved(rounded(a + 0.06, b + 0.06, 0.24, 7), x, y - H / 2) for x, y, a, b in holes]
    for s in (-1, 1):
        q = at(0, 0, -deep / 2 + s * (deep / 2 - 0.05), 0 if s > 0 else 180)
        mir = [cut[0]] + [moved(rounded(a + 0.06, b + 0.06, 0.24, 7), x * s, y - H / 2) for x, y, a, b in holes]
        pierced(p, "liner", q @ at(0, H / 2, 0), rounded(W + 0.40, H + 0.36, 0.1, 2), mir, 0.09, 0.012)
        bezel(p, "steel", q @ at(0, h / 2 + 0.06, 0.06), (w + 0.30, h + 0.28, c + 0.13), (w - 0.02, h - 0.02, c - 0.01), 0.06, 0.028, n=8)
        for a, b in ((-1, 0.42), (1, 0.42), (-1, 1.06), (1, 1.06), (-1, 1.70), (1, 1.70)):
            bolt_head(p, q @ at(a * (w / 2 + 0.115), b, 0.092, 0, FACE), 0.016, "steel")
        for x, y, a, b in holes:
            bezel(p, "steel", q @ at(x * s, y, 0.05), (a + 0.24, b + 0.24, 0.34), (a, b, 0.22), 0.07, 0.03, n=7)


def gate():
    """Between the plant's room and the hold: the way through, and a window to each side of it, for whoever minded the plates."""
    p = Piece("AftGate")
    holes = [(-SIDE, 1.52, *SEES), (SIDE, 1.52, *SEES)]
    through(p, 1.0, holes, 0.4)
    for x, y, a, b in holes:
        shell(p, "glass", at(x, y, -0.2), (a + 0.04, b + 0.04, 0.03), 0.22, 0)
        for t in range(24):  # the reveal between one face and the other
            pass
        bezel(p, "liner_dark", at(x, y, -0.2), (a + 0.12, b + 0.12, 0.26), (a + 0.02, b + 0.02, 0.22), 0.30, 0.01, n=7)
    # A plate over the way, for the words.
    pod(p, "liner_dark", at(0, 2.62, 0.02), (2.3, 0.34, 0.05), 0.05, 0.015, 0.01, 6, 4)
    for s in (-1, 1):
        bolt_head(p, at(s * 1.07, 2.62, 0.05, 0, FACE), 0.014, "steel")
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def plant_room():
    p = Piece("AftPlant")
    shadowed(p, W, H, PLANT)
    decked(p, W, PLANT, 3, 4)
    n = 3
    b = PLANT / n
    for s in (-1, 1):
        for k in range(n):
            z = -(k + 0.5) * b
            m = at(s * (W / 2 + 0.03), 0, z, -90 * s)
            if s < 0:  # the plant's own side: bare plate, pressed, for pipes to stand off from
                shell(p, "liner", m @ at(0, H / 2, -0.02), (b - 0.05, H - 0.10, 0.08), 0.06, 0.02)
                for j in (-1, 0, 1):
                    shell(p, "liner_dark", m @ at(j * 0.72, 0.50, 0.022), (0.62, 0.62, 0.018), 0.05, 0.007)
            else:
                quilt(p, m @ at(0, 1.98, 0), b - 0.16, 1.34, 4)
                pod(p, "ceramic", m @ at(0, 0.68, 0.10), (b - 0.14, 1.00, 0.34), 0.07, 0.03, 0.01, 6, 4)
                for j in range(3):
                    x = (j - 1) * (b - 0.20) / 3
                    shell(p, "ceramic", m @ at(x, 0.70, 0.275), ((b - 0.20) / 3 - 0.03, 0.86, 0.02), 0.05, 0.008)
                    bar(p, "steel", m @ at(x, 1.03, 0.295), (0.24, 0.022, 0.02), 0.008)
                shell(p, "stone", m @ up(0, 1.20, 0.10), (b - 0.10, 0.40, 0.035), 0.05, 0.012)
        for k in range(1, n):
            loft(p, "steel", up(s * (W / 2 - 0.0), 0, -k * b), [(0.24, 0.14, 0.03, 0.0), (0.14, 0.11, 0.03, 0.4), (0.14, 0.11, 0.03, 2.4), (0.40, 0.14, 0.03, H, -s * 0.10, 0.0)], n=4)
    for k in range(n):
        z = -(k + 0.5) * b
        for i in range(4):
            bar(p, "liner_dark", at(-W / 2 + (i + 0.5) * W / 4, H + 0.03, z), (W / 4 - 0.03, 0.10, b - 0.14), 0.03)
    for x in (0.9,):
        bar(p, "iron", at(x, H - 0.045, -PLANT / 2), (0.40, 0.06, 2.4), 0.02)
        p.box("strip", at(x, H - 0.08, -PLANT / 2), (0.24, 0.02, 2.3), 0.008)
    p.pipe("cloth", [(-0.24, H - 0.17, 0.0), (-0.24, H - 0.17, -PLANT)], 0.105, None, 20)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


PX, BOARD = -1.9, (-4.55, -5.55)  # the plant and the two taps, along the room; the wall is behind z 0


def sorted_ring(profile, flip):
    """A profile, or the same upside down with its points still going the right way round."""
    return profile if flip > 0 else [(r, -y) for r, y in reversed(profile)]


def ticker():
    """The small plant and all that hangs on it, let into her side. Drawn looking along +z with the wall at 0; x is along the room.

    A sealed can of slow metal in a sleeve of black fins, held top and bottom by the ship herself. It has no moving part but two fluid lines that
    go round by being warmer at the top. So it has never stopped."""
    p = Piece("Ticker2")
    m = at(0, 0, 0.36)
    # The ship comes out round it: a deep frame from the deck to over a head, and a collar at either end that takes the weight.
    bezel(p, "liner", at(0, 1.36, 0.16), (2.06, 2.70, 0.30), (1.42, 2.10, 0.22), 0.34, 0.07, n=8, lip=0.05)
    p.box("shadow", at(0, 1.36, 0.02), (1.60, 2.30, 0.02), 0)
    for y, flip in ((0.33, 1), (2.39, -1)):
        p.lathe("steel", m @ at(0, y, 0), sorted_ring([(0, -0.10), (0.66, -0.10), (0.66, 0.0), (0.56, 0.07), (0.44, 0.11), (0.44, 0.16), (0, 0.16)], flip), 60)
        for k in range(7):
            q = math.radians(180 + 20 + k * 23.3)
            bolt_head(p, m @ at(0.60 * math.cos(q), y + flip * 0.035, -0.60 * math.sin(q), 0, 0 if flip > 0 else 180), 0.022, "steel", 6)
    p.lathe("motor", m, [(0, 0.44), (0.30, 0.44), (0.31, 0.50), (0.31, 2.22), (0.30, 2.28), (0, 2.28)], 40)
    fins = 44
    for k in range(fins):
        pierced(p, "coil", m @ at(0, 1.36, 0, k * 360 / fins) @ at(0, 0, 0.425, 90), rounded(0.22, 1.72 if k % 4 else 1.80, 0.03, 3), [], 0.010, 0.003)
    for y in (0.72, 1.36, 2.0):  # bands that keep the fins apart
        p.lathe("steel", m, [(0.530, y - 0.022), (0.548, y - 0.022), (0.554, y - 0.012), (0.554, y + 0.012), (0.548, y + 0.022), (0.530, y + 0.022)], 60)
    # The hot line up out of its shoulder and along to the taps, in a jacket; the cold one back in at its foot.
    a, b = BOARD
    run = 2.36
    p.pipe("cloth", [(0.95, run, 0.12), (0.95, run, 0.20), (-b + 0.36 + PX, run, 0.20), (-b + 0.36 + PX, run, -0.06)], 0.062, 0.14, 22)
    p.lathe("steel", at(-b + 0.36 + PX, run, 0.055, 0, FACE), [(0.06, -0.03), (0.125, -0.03), (0.125, 0.006), (0.105, 0.020), (0.06, 0.020)], 30)
    p.lathe("steel", at(1.05, run, 0.20, 0, 0, 90), [(0.06, -0.05), (0.10, -0.05), (0.10, -0.015), (0.075, 0.0), (0.075, 0.03), (0.06, 0.03)], 28)
    p.pipe("steel", [(0.95, 0.30, 0.10), (0.95, 0.30, 0.18), (-b + 0.30 + PX, 0.30, 0.18)], 0.034, 0.12, 18)
    for x in (1.35, 1.95, 2.50):
        p.lathe("steel", at(x, run, 0.20, 0, 0, 90), [(0.058, -0.022), (0.074, -0.022), (0.074, 0.022), (0.058, 0.022)], 24)
        bar(p, "steel", at(x, run, 0.09), (0.05, 0.05, 0.18), 0.01)
    # The two taps, one twice the size of the other. Each has a line in from above and behind, one out to the rooms, up, and one to the ways, down.
    for z, r in ((a, 0.060), (b, 0.042)):
        x = -z + PX
        pod(p, "liner_dark", at(x, 1.34, 0.035), (0.72, 1.62, 0.05), 0.07, 0.018, 0.01, 6, 4)
        p.lathe("steel", at(x, 1.34, 0.17, 0, FACE), [(0, -0.12), (r * 2.1, -0.12), (r * 2.3, -0.09), (r * 2.3, 0.02), (r * 1.9, 0.05), (r * 0.9, 0.055), (r * 0.9, 0.09), (0, 0.09)], 36)
        # Up to the rooms and in through the wall over the plate; down to the ways and in under it. Each goes in through a collar.
        for s in (-1, 1):
            ends = [(x, 1.34, 0.12), (x, 1.34 + s * 0.70, 0.12), (x, 1.34 + s * 0.70, -0.06)]
            p.pipe("cloth" if s > 0 else "steel", ends, r if s < 0 else r * 1.15, 0.07, 20)
            p.lathe("steel", at(x, 1.34 + s * 0.70, 0.075, 0, FACE), [(r, -0.03), (r * 2.0, -0.03), (r * 2.0, 0.004), (r * 1.7, 0.016), (r, 0.016)], 28)
            flange = 1.34 + s * r * 3.0
            p.lathe("steel", at(x, flange, 0.12), [(r, -0.03), (r * 1.7, -0.03), (r * 1.7, -0.004), (r * 1.62, 0.0), (r * 1.7, 0.004), (r * 1.7, 0.03), (r, 0.03)], 30)
            for k in range(6):
                q = math.radians(k * 60 + 30)
                bolt_head(p, at(x + r * 1.38 * math.cos(q), flange + 0.031, 0.12 + r * 1.38 * math.sin(q)), 0.009, "steel", 6)
        p.pipe("cloth", [(x, run, 0.20), (x - 0.21, run, 0.20), (x - 0.21, 1.34, 0.16), (x, 1.34, 0.16)], r * 1.05, 0.08, 20)
        for s in (-1, 1):  # what the handle comes to rest against, and a plate for the word
            bar(p, "steel", at(x + 0.075, 1.34 + s * 0.30, 0.10), (0.03, 0.03, 0.14), 0.006)
            shell(p, "ceramic", at(x + 0.215, 1.34 + s * 0.42, 0.086), (0.235, 0.085, 0.014), 0.012, 0.004)
    wear_rims(p, 0.004, 0.006)
    return lean(p)


def tap():
    """A tap's handle, a hand and a half long. Its shaft at 0 along z, and it points up."""
    p = Piece("Tap")
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, -0.02), (0.050, -0.02), (0.056, -0.012), (0.056, 0.030), (0.046, 0.042), (0, 0.042)], 28)
    loft(p, "red", at(0, 0, 0.012, 0, -90), [(0.062, 0.030, 0.012, 0.02), (0.052, 0.026, 0.012, 0.10), (0.040, 0.026, 0.012, 0.20), (0.050, 0.036, 0.016, 0.26), (0.054, 0.040, 0.018, 0.36), (0.040, 0.030, 0.014, 0.42)], n=6)
    bolt_head(p, at(0, 0, 0.043, 0, FACE), 0.019, "steel", 6)
    wear_rims(p, 0.003, 0.004)
    return lean(p)


def hold_bay():
    """Fourteen metres of the hold: a great rib at its start and a lesser one at the half, pale quilted walls to keep the sun's warmth out, and on
    either hand a walk to mind the plates from, with a port over it. The mouth at 0, going along -z."""
    p, r = Piece("HoldBay"), random.Random(77)
    y0, tall = FLOOR, ROOF - FLOOR
    mid = (ROOF + FLOOR) / 2
    shadowed_big(p, BAY)
    for z, d, lip, mat in ((-0.30, 0.60, 0.55, "frame"), (-BAY / 2, 0.30, 0.28, "frame")):
        if z < -1:  # the lesser one stops short of the ports
            for y, hh in ((FLOOR + 2.5, 5.0), (ROOF - 2.6, 5.2)):
                for s in (-1, 1):
                    bar(p, mat, at(s * (HW / 2 - 0.02), y, z), (0.34, hh, d), 0.04)
            for y in (FLOOR + 0.02, ROOF - 0.02):
                bar(p, mat, at(0, y, z), (HW, 0.34, d), 0.04)
            continue
        pierced(p, mat, at(0, mid, z), rounded(HW + 0.5, tall + 0.5, 1.6, 6), [rounded(HW - lip * 2, tall - lip * 2, 1.9, 10)], d, 0.04)
        for s in (-1, 1):
            for e in (-1, 1):  # a flange along its inner edge, and a row of bolts
                for k in range(9):
                    bolt_head(p, at(s * (HW / 2 - 0.30), y0 + 2.2 + k * 1.45, z + e * (d / 2 + 0.002), 0 if e > 0 else 180, FACE), 0.035, "steel")
    n = 5
    step = (BAY - 0.60) / n
    for k in range(n):  # sides: five panels long, four high, but for what the port wants
        z = -0.60 - (k + 0.5) * step
        for s in (-1, 1):
            m = at(s * (HW / 2 + 0.06), 0, z, -90 * s)
            for j, (y, hh) in enumerate(((-5.25, 3.3), (-1.95, 3.0), (3.75, 2.6), (6.85, 3.3))):
                shell(p, "ceramic" if r.random() < 0.72 else "liner", m @ at(0, y, r.uniform(-0.012, 0.012)), (step - 0.05, hh - 0.05, 0.16), 0.12, 0.05)
                for e in (-1, 1):
                    for q in (-1, 1):
                        p.lathe("steel", m @ at(e * (step / 2 - 0.16), y + q * (hh / 2 - 0.16), 0.083, 0, FACE), [(0, -0.006), (0.040, -0.006), (0.034, 0.010), (0, 0.012)], 14)
            if k != 2:
                shell(p, "ceramic", m @ at(0, 1.0, 0), (step - 0.05, 2.8, 0.16), 0.12, 0.05)
    for s in (-1, 1):  # the wall the port is in
        m = at(s * (HW / 2 + 0.06), 0, -0.60 - 2.5 * step, -90 * s)
        w, h = PORT
        pierced(p, "ceramic", m @ at(0, 1.0, 0), rounded(step - 0.05, 2.8, 0.12, 4), [moved(rounded(w * 0.80, h, 0.34, 8), 0, 0.62)], 0.16, 0.04)
        bezel(p, "steel", m @ at(0, 1.62, 0.09), (w * 0.80 + 0.30, h + 0.30, 0.46), (w * 0.80, h, 0.32), 0.08, 0.035, n=9)
        bezel(p, "frame", m @ at(0, 1.62, -0.20), (w * 0.80 + 0.50, h + 0.50, 0.50), (w * 0.80 + 0.02, h + 0.02, 0.33), 0.30, 0.02, n=9)
        shell(p, "glass", m @ at(0, 1.62, 0.0), (w * 0.80 + 0.04, h + 0.04, 0.03), 0.32, 0)
        for q in range(14):
            a = q * math.tau / 14
            bolt_head(p, m @ at(math.cos(a) * (w * 0.40 + 0.075) if abs(math.cos(a)) > 0.5 else math.copysign(w * 0.40 - 0.2, math.cos(a)), 1.62 + (math.sin(a) * (h / 2 + 0.075) if abs(math.sin(a)) > 0.45 else math.sin(a) * h * 0.5), 0.131, 0, FACE), 0.017, "steel")
    for k in range(n):  # floor and roof
        z = -0.60 - (k + 0.5) * step
        for i in range(5):
            x = (i - 2) * HW / 5
            for y, pitch in ((FLOOR - 0.06, -90), (ROOF + 0.06, 90)):
                shell(p, "ceramic" if r.random() < 0.72 else "liner", at(x, y, z, 0, pitch), (HW / 5 - 0.05, step - 0.05, 0.16), 0.12, 0.05)
    # The walks: plate on brackets, a kick strip, a rail with a wire under it.
    for s in (-1, 1):
        x = s * (HW / 2 - 0.92)
        for k in range(4):
            z = -(k + 0.5) * BAY / 4
            pierced(p, "sole", up(x, -0.035, z), rounded(1.70, BAY / 4 - 0.012, 0.03, 2), [], 0.07, 0.012)
            loft(p, "frame", at(s * (HW / 2), -0.62, z, 90 * s, 0), [(0.10, 0.55, 0.02, 0.0), (0.10, 0.10, 0.02, 1.62, 0.0, 0.50)], n=4)
        inner = s * (HW / 2 - 1.74)
        bar(p, "steel", at(inner, 0.05, -BAY / 2), (0.02, 0.12, BAY), 0.004)
        p.pipe("steel", [(inner, 1.06, 0.0), (inner, 1.06, -BAY)], 0.024, None, 16)
        p.pipe("steel", [(inner, 0.56, 0.0), (inner, 0.56, -BAY)], 0.010, None, 10)
        for k in range(8):
            z = -(k + 0.5) * BAY / 8
            p.pipe("steel", [(inner, 0.0, z), (inner, 1.06, z)], 0.018, None, 12)
        # Lines to the plates, along under the walk's inner edge and up at the port.
        p.pipe("cloth", [(s * (HW / 2 - 0.22), -0.24, 0.0), (s * (HW / 2 - 0.22), -0.24, -BAY)], 0.09, None, 18)
        p.pipe("copper", [(s * (HW / 2 - 0.45), -0.20, 0.0), (s * (HW / 2 - 0.45), -0.20, -BAY)], 0.03, None, 14)
        for zz in (-4.9, -9.1):
            p.pipe("cloth", [(s * (HW / 2 - 0.22), -0.24, zz), (s * (HW / 2 - 0.10), 0.2, zz), (s * (HW / 2 - 0.10), 3.0, zz)], 0.06, 0.12, 16)
    # Dead lamps along the roof.
    for x in (-3.2, 3.2):
        bar(p, "iron", at(x, ROOF - 0.20, -BAY * 0.5 - 1.6), (0.60, 0.16, 2.6), 0.04)
        p.box("strip", at(x, ROOF - 0.29, -BAY * 0.5 - 1.6), (0.40, 0.03, 2.4), 0.012)
    wear_rims(p, 0.012, 0.012)
    return lean(p)


def shadowed_big(p, long):
    mid = (ROOF + FLOOR) / 2
    for s in (-1, 1):  # with a hole in it for the port
        q = at(s * (HW / 2 + 0.30), mid, -long / 2, -90 * s)
        cz = 0.0 if long > 10 else None
        holes = [moved(rounded(PORT[0] * 0.80 + 0.40, PORT[1] + 0.40, 0.44, 6), -0.30 if s > 0 else 0.30, 1.62 - mid)] if cz is not None else []
        pierced(p, "shadow", q, rounded(long, ROOF - FLOOR + 0.8, 0.05, 1), holes, 0.03, 0.0)
    p.box("shadow", up(0, FLOOR - 0.24, -long / 2), (HW + 0.6, long, 0.03), 0)
    p.box("shadow", at(0, ROOF + 0.24, -long / 2), (HW + 0.6, 0.03, long), 0)


def hold_head():
    """The near end of the hold, that looks along -z here: the plant's room comes through it, and a walk goes across in front."""
    p, r = Piece("HoldHead"), random.Random(5)
    hole = moved(rounded(W + 0.1, H + 0.1, 0.12, 4), 0, H / 2 - (ROOF + FLOOR) / 2)
    pierced(p, "shadow", at(0, (ROOF + FLOOR) / 2, 0.10), rounded(HW + 0.6, ROOF - FLOOR + 0.6, 0.1, 2), [hole], 0.03, 0)
    for i in range(5):
        for j in range(5):
            x, y = (i - 2) * HW / 5, FLOOR + (j + 0.5) * (ROOF - FLOOR) / 5
            if abs(x) < 3.4 and -0.3 < y < 4.0:
                continue
            shell(p, "ceramic" if r.random() < 0.75 else "liner", at(x, y, 0.02, 180), (HW / 5 - 0.05, (ROOF - FLOOR) / 5 - 0.05, 0.14), 0.12, 0.05)
    for s in (-1, 1):  # round the room's own end
        shell(p, "liner_dark", at(s * 4.02, 1.4, -0.02, 180), (1.52, 3.4, 0.10), 0.08, 0.03)
    shell(p, "liner_dark", at(0, 3.62, -0.02, 180), (9.6, 0.92, 0.10), 0.08, 0.03)
    shell(p, "liner_dark", at(0, -0.62, -0.02, 180), (9.6, 1.0, 0.10), 0.08, 0.03)
    inner = HW - 3.44
    for i in range(4):
        pierced(p, "sole", up(-inner / 2 + (i + 0.5) * inner / 4, -0.036, -0.98), rounded(inner / 4 - 0.012, 1.86, 0.03, 2), [], 0.07, 0.012)
        loft(p, "frame", at(-inner / 2 + (i + 0.5) * inner / 4, -0.62, 0.0, 180), [(0.10, 0.55, 0.02, 0.0), (0.10, 0.10, 0.02, 1.80, 0.0, 0.50)], n=4)
    p.pipe("steel", [(-HW / 2 - 0.05, 1.06, -1.88), (HW / 2 + 0.05, 1.06, -1.88)], 0.024, None, 16)
    p.pipe("steel", [(-HW / 2 - 0.05, 0.56, -1.88), (HW / 2 + 0.05, 0.56, -1.88)], 0.010, None, 10)
    bar(p, "steel", at(0, 0.05, -1.88), (inner, 0.12, 0.02), 0.004)
    for k in range(8):
        x = -inner / 2 + k * inner / 7
        p.pipe("steel", [(x, 0.0, -1.88), (x, 1.06, -1.88)], 0.018, None, 12)
    # A rack of the scrapers they walked the plates with, each as long as two people.
    for k in range(4):
        x = 5.2 + 0.16 * k
        p.pipe("steel", [(x, 0.10, -0.22), (x, 3.7, -0.16)], 0.014, None, 10)
        shell(p, "steel", at(x, 0.10, -0.23, 0, -6), (0.13, 0.20, 0.006), 0.01, 0.001)
    bar(p, "frame", at(5.44, 1.5, -0.13), (0.74, 0.06, 0.10), 0.02)
    wear_rims(p, 0.010, 0.012)
    return lean(p)


def hold_end():
    """The far end, that looks along +z: the neck the vapour used to come down, twelve blades shut across it."""
    p, r = Piece("HoldEnd"), random.Random(8)
    mid = (ROOF + FLOOR) / 2
    wide = 9.4
    ring = [(wide / 2 * math.cos(a * math.tau / 72), wide / 2 * math.sin(a * math.tau / 72)) for a in range(72)]
    p.lathe("shadow", at(0, mid, -0.80, 0, FACE), [(0, -0.015), (4.68, -0.015), (4.68, 0.015), (0, 0.015)], 48)  # no wider than the neck: out past the wall it would be seen from outside
    pierced(p, "ceramic", at(0, mid, 0.0), rounded(HW + 0.4, ROOF - FLOOR + 0.4, 0.1, 2), [ring], 0.24, 0.04)
    p.lathe("frame", at(0, mid, 0.0, 0, FACE), [(4.66, -0.85), (4.66, 0.02), (4.72, 0.24), (5.10, 0.24), (5.22, 0.16), (5.22, 0.10)], 96)
    for k in range(36):
        a = k * math.tau / 36
        bolt_head(p, at(4.92 * math.cos(a), mid + 4.92 * math.sin(a), 0.242, 0, FACE), 0.045, "steel")
    blades = 12
    for k in range(blades):  # each lies on the next
        a = k * 360 / blades
        t = math.tan(math.pi / blades)
        out = [(-4.7 * t * 1.18, 4.7), (-0.10, 0.06), (0.10, 0.02), (4.7 * t * 1.02, 4.7)]
        pierced(p, "coil" if k % 2 else "motor", at(0, mid, -0.50, 0, 0, a) @ at(0, 0, 0, 5), out, [], 0.05, 0.012)
        p.pipe("steel", [(at(0, mid, -0.44, 0, 0, a) @ at(0.0, y, 0.0)).to_translation()[:] for y in (0.8, 4.6)], 0.035, None, 12)
    p.lathe("steel", at(0, mid, -0.42, 0, FACE), [(0, -0.05), (0.46, -0.05), (0.50, 0.0), (0.46, 0.08), (0.20, 0.12), (0, 0.12)], 40)
    inner = HW - 3.44  # a walk across it
    for i in range(4):
        pierced(p, "sole", up(-inner / 2 + (i + 0.5) * inner / 4, -0.036, 0.98), rounded(inner / 4 - 0.012, 1.86, 0.03, 2), [], 0.07, 0.012)
    bar(p, "frame", at(0, -0.16, 0.98), (inner, 0.18, 0.12), 0.03)
    p.pipe("steel", [(1.74 - HW / 2, 1.06, 1.88), (HW / 2 - 1.74, 1.06, 1.88)], 0.024, None, 16)
    p.pipe("steel", [(1.74 - HW / 2, 0.56, 1.88), (HW / 2 - 1.74, 0.56, 1.88)], 0.010, None, 10)
    bar(p, "steel", at(0, 0.05, 1.88), (inner, 0.12, 0.02), 0.004)
    for k in range(1, 7):
        x = -inner / 2 + k * inner / 7
        p.pipe("steel", [(x, 0.0, 1.88), (x, 1.06, 1.88)], 0.018, None, 12)
    wear_rims(p, 0.012, 0.012)
    return lean(p)


MANY, GAP, TALL, DEEP = 10, 0.40, 2.4, 1.5


def bank(name="ColdBank", hurt=False):
    """Ten thin plates hung out from the wall over a port, each with a tube soldered to one face of it, to and fro. The wall at z 0, looking along +z; the middle
    of them at 0. `hurt`: a block came against it: one plate is gone, two are pushed over, and somebody tied up the tube that was left."""
    p = Piece(name)
    for k in range(MANY):
        x, lean_ = (k - (MANY - 1) / 2) * GAP, 0.0
        if hurt and k == 6:
            p.pipe("copper", [(x, TALL / 2 - 0.16, 0.06), (x, TALL / 2 - 0.16, 0.30), (x + 0.03, TALL / 2 - 0.30, 0.42), (x + 0.02, TALL / 2 - 0.46, 0.40)], 0.012, 0.06, 6)
            continue
        if hurt and k in (7, 8):
            lean_ = (13.0, 6.0)[k - 7]
        m = at(x, 0, 0.12, 90 + lean_) @ at(-DEEP / 2 if lean_ >= 0 else 0, 0, 0)
        pierced(p, "fibre", m, rounded(DEEP, TALL, 0.10, 4), [], 0.018, 0.004)
        run = [(DEEP / 2 + 0.05, TALL / 2 - 0.16)]
        for i in range(5):
            y = TALL / 2 - 0.16 - i * (TALL - 0.32) / 4
            run += [(DEEP / 2 - 0.16 if i else DEEP / 2 + 0.02, y), (-DEEP / 2 + 0.14, y)] if i % 2 == 0 else [(-DEEP / 2 + 0.14, y), (DEEP / 2 - 0.16, y)]
        run[-1] = (DEEP / 2 + 0.05, -TALL / 2 + 0.16)
        # The last run ends by the wall like the first: five runs are odd, so the last goes back.
        run[-2:] = [(DEEP / 2 - 0.16, -TALL / 2 + 0.16), (DEEP / 2 + 0.05, -TALL / 2 + 0.16)]
        p.pipe("copper", [m @ Vector((a, b, 0.018)) for a, b in run], 0.011, 0.07, 5)
        # Pressed, on the face without the tube, so that it stays flat; and the tube held to its own by clips, four to a run.
        for i in range(4):
            y = TALL / 2 - 0.16 - (i + 0.5) * (TALL - 0.32) / 4
            pierced(p, "fibre", m @ at(0.02, y, -0.012, 180), rounded(DEEP - 0.42, 0.16, 0.07, 3), [], 0.010, 0.004)
        for i in range(5):
            y = TALL / 2 - 0.16 - i * (TALL - 0.32) / 4
            for t in (-0.42, -0.14, 0.14, 0.42):
                p.box("steel", m @ at(t, y, 0.030), (0.024, 0.075, 0.004), 0.001)
                for e in (-0.028, 0.028):
                    p.box("steel", m @ at(t, y + e, 0.013), (0.024, 0.012, 0.030), 0)
        p.box("steel", m @ at(DEEP / 2 - 0.004, 0, 0), (0.012, TALL - 0.26, 0.028), 0.002)  # and its free edge has a strip folded over it, where the scraper came down
    for y in (-TALL / 2 + 0.16, TALL / 2 - 0.16):  # the pipes they hang on
        p.pipe("copper", [(-MANY * GAP / 2 - 0.12, y, 0.06), (MANY * GAP / 2 + 0.12, y, 0.06)], 0.045, None, 18)
        for s in (-1, 1):
            p.lathe("steel", at(s * (MANY * GAP / 2 + 0.12), y, 0.06, 0, 0, 90), [(0, -0.05), (0.075, -0.05), (0.075, 0.05), (0, 0.05)], 24)
    for z in (0.55, 1.35):  # and a bar through them that keeps them apart
        p.pipe("steel", [(-MANY * GAP / 2, -TALL / 2 + 0.02, z), (MANY * GAP / 2, -TALL / 2 + 0.02, z)], 0.016, None, 12)
    return lean(p)


def leaf(name="GreatLeaf", whole=True, covers=(), snapped=(), slid=None, meets=False):
    """Half of one of the great leaves, ten metres by ten. `whole`: or something came through it, and a corner of its skin went with that. `covers`: the half that lies
    outermost when they are folded has pale plates over it, four by four, against stones. These are the ones that are left, and `snapped` those that
    broke across: which, and the one beside it that the piece still holds to. `slid`: those that hang askew, and by how many degrees. `meets`: the warm lines are
    led on into a union on the rim, as they are on her outside (kettle_out.py). Hinged along its edge at z 0, and going along +z. A thin black skin on veins: the warm
    line comes in fat at the root and parts, and parts again, and is hair-fine by the rim. Nothing in it is square but the hinge."""
    p, r = Piece(name), random.Random(23)
    size = 10.0
    if whole:
        pierced(p, "fibre", up(0, 0, size / 2), rounded(size - 0.10, size - 0.10, (0.9, 0.9, 0.35, 0.35), 8), [], 0.024, 0.006)
    else:
        q = random.Random(5)
        jag = [(4.95 - 4.6 * t + q.uniform(-0.32, 0.32), 0.4 + 4.5 * t + q.uniform(-0.42, 0.42)) for t in (k / 13 for k in range(1, 13))]
        hole = lambda x, y, rad, n: [(x + rad * q.uniform(0.6, 1.15) * math.cos(k * math.tau / n), y + rad * q.uniform(0.6, 1.15) * math.sin(k * math.tau / n)) for k in range(n)]
        pierced(p, "fibre", up(0, 0, size / 2), [(-4.6, -4.95), (4.6, -4.95), (4.95, -4.6), (4.95, 0.3), *jag, (0.1, 4.95), (-4.3, 4.95), (-4.95, 4.3), (-4.95, -4.6)], [hole(-2.1, 0.9, 0.95, 15), hole(1.9, -2.6, 0.42, 11)], 0.024, 0.006)
    # What keeps it flat: pale spars across it and along it, that the skin is laid between.
    for x in (-1.65, 1.65):
        girder(p, "ceramic", (x, 0, 0.2), (x, 0, 9.8), 0.13, 0.15, 0.03, 0.01)
    for z in (2.55, 5.0, 7.45):
        girder(p, "ceramic", (-4.85, 0, z), (4.85, 0, z), 0.13, 0.13, 0.03, 0.01)
    rim = [(-4.90, 0, 0.12), (-4.90, 0, 9.0), (-4.55, 0, 9.65), (-3.9, 0, 9.90), (3.9, 0, 9.90), (4.55, 0, 9.65), (4.90, 0, 9.0), (4.90, 0, 0.12)]
    pitch = 2.38
    for i, j in covers:
        q, slip = random.Random(i * 7 + j * 31 + len(covers)), (slid or {}).get((i, j), 0)
        shell(p, "tan", at((i - 1.5) * pitch, 0.135 + (0.10 if slip else 0.0), 0.15 + (j + 0.5) * pitch, 0, 90) @ at(0, 0, 0, 0, 7 if slip else 0, slip or q.uniform(-0.6, 0.6)), (pitch - 0.10, pitch - 0.10, 0.06), 0.14, 0.02)
    for (i, j), (a, b) in snapped:
        q, h = random.Random(i * 13 + j * 5 + len(covers)), pitch / 2 - 0.05
        m = at((i - 1.5) * pitch, 0.150, 0.15 + (j + 0.5) * pitch, 0, 90) @ at(0, 0, 0, 0, q.uniform(-3, 3), q.uniform(-1.5, 1.5))
        d = m.to_3x3().inverted() @ Vector((a - i, 0, b - j))
        d, lean_, k = (d.x, d.y), q.uniform(-0.7, 0.7), 11
        e = (-d[1], d[0])
        edge = [(1 - 2 * t / k, h - max(0.12, min(2 * h - 0.15, 1.15 + lean_ * (1 - 2 * t / k) + q.uniform(-0.34, 0.34)))) for t in range(k + 1)]
        pierced(p, "tan", m, [(d[0] * v + e[0] * u * h, d[1] * v + e[1] * u * h) for u, v in [(-1, h), (1, h), *edge]], [], 0.05, 0.008)
    p.pipe("ceramic", rim, 0.095, 0.30, 12)
    bar(p, "frame", at(0, 0, 0.10), (size - 0.10, 0.13, 0.16), 0.03)

    def vein(x, z, ang, long, wide, left):
        """One line, bending a little as it goes, with others coming off it by turns to either hand."""
        n, pts = max(3, round(long / 0.8)), [(x, 0, z)]
        a, off = ang, []
        for k in range(n):
            a += (0 - a) * 0.10 + r.uniform(-0.05, 0.05)
            x, z = x + math.sin(a) * long / n, z + math.cos(a) * long / n
            if abs(x) > 4.80 or z > 9.80:
                break
            pts.append((x, 0, z))
            off.append((x, z, a))
        if len(pts) < 3:
            return
        fat = wide > 0.03
        if fat and meets:
            (x1, _, z1), (x2, _, z2) = pts[-3], pts[-2]
            run = min(0.08, max(-0.08, (x2 - x1) / (z2 - z1)))  # straight on, as it was going
            x = x2 + run * (9.5 - z2)
            over = max(0.0, abs(x) - 3.9)  # past there the rim comes down to the corner
            top, turn = 9.90 - over * 0.385, math.copysign(21.0, x) if over else 0.0
            pts[-1] = (x2 + run * (top - 0.9 - z2), 0, top - 0.9)
            pts.append((x2 + run * (top - 0.16 - z2), 0, top - 0.16))
            p.lathe("steel", at(x2 + run * (top - 0.30 - z2), 0, top - 0.30, math.degrees(run), 90), [(0, -0.14), (0.052, -0.14), (0.052, -0.05), (0.080, -0.04), (0.080, 0.05), (0.060, 0.06), (0.060, 0.22), (0, 0.22)], 12)
            p.lathe("steel", at(x, 0, top, turn, 0, 90), [(0.097, -0.11), (0.110, -0.10), (0.110, 0.10), (0.097, 0.11)], 14)
        for k in range(len(pts) - 1):  # thinner as it goes
            u = k / (len(pts) - 1)
            p.pipe("copper" if fat else "steel", pts[k:k + 2], max(0.009, wide * (1 - 0.6 * u)), None, 8 if fat or not meets else 5)
        if left:
            for k, (x, z, a) in enumerate(off[:-1]):
                s = 1 if k % 2 else -1
                vein(x, z, a + s * r.uniform(0.75, 1.0), long * r.uniform(0.34, 0.46) * (1 - 0.4 * k / len(off)) + 0.5, wide * 0.42, left - 1)

    for x, ang, long in ((-3.3, -0.10, 9.0), (0.0, 0.0, 9.7), (3.3, 0.10, 9.0)):
        p.lathe("steel", at(x, 0, 0.22, 0, 90), [(0, -0.22), (0.13, -0.22), (0.13, -0.10), (0.09, 0.0), (0.085, 0.20), (0, 0.20)], 20)
        vein(x, 0.2, ang, long, 0.062, 2)
    for e in (-1, 1):  # knuckles
        for x in (4.4, 1.7):
            p.lathe("steel", at(e * x, 0, 0, 0, 0, 90), [(0, -0.22), (0.10, -0.22), (0.10, 0.22), (0, 0.22)], 24)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.03, grid=0.8, near=0.7)
    beds(), plant_room(), partition(), gate()
    shapes.GRID = 1.6
    hold_bay(), hold_head(), hold_end(), leaf()
    every = {(i, j) for i in range(4) for j in range(4)}
    leaf("GreatLeafOut", True, sorted(every))
    leaf("GreatLeafTorn", False, sorted(every - {(3, 3), (2, 3), (3, 2), (2, 2), (1, 2), (3, 1)}), (((1, 2), (0, 2)), ((2, 2), (2, 1)), ((2, 3), (1, 3)), ((3, 1), (3, 0))))
    leaf("GreatLeafBare", True, ((0, 0), (1, 0), (0, 1), (0, 2), (0, 3)), (((1, 1), (0, 1)), ((2, 0), (1, 0)), ((1, 2), (0, 2)), ((1, 3), (0, 3))))
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.015, 0.06, 0.4
    sling("Sling", 0.51, 1.78), sling("SlingOpen", 0.51, 1.78, True), sling("SlingSmall", 0.44, 1.12), tap()
    shapes.GRID = 0.5
    ticker(), bank()
    export(sys.argv[sys.argv.index("--") + 1])
