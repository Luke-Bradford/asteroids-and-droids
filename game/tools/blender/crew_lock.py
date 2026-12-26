"""The crew's own lock, wound by hand: the room between its two doors, the doors, the wheels, the hull where it comes out, and the end
of the deck out there, a length of which has been cut away.

blender --background --factory-startup --python tools/blender/crew_lock.py -- <out.glb>
LockRoom is drawn as it lies in the ship: x runs outwards from the garden's wall, y up, z along the ship, its middle at 0. LockDoor stands
across x and slides along z. HullOutLock and the Aprons are drawn as the rest of their kind are, in rock_side.py.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402

import rock_side  # noqa: E402
import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import (FACE, loft, bezel, bolt_head, flex, girder, grab, hazard, hoop, lofted, moved, pierced, pod, rounded, shell, soften, sunk,  # noqa: E402
                   wear_rims)
from rock_side import EDGE, WALK, apron, duct, grid, hull_out, marker, moulded, over, spine, tie  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

WIDE, TALL, CORNER = 2.10, 2.50, 0.42  # the way through, both doors
HALF, HIGH = 1.50, 2.80  # the room
INNER, OUTER = 0.20, 6.70  # where along x each door stands
OFF = 0.5  # how far the way through lies off the middle of its bay of hull
KEEP |= {"HullOutLock": 0.86, "ApronDoor": 0.9, "ApronCutA": 0.9, "ApronCutB": 0.9, "LockRoom": 0.8, "LockDoor": 0.7, "LeafBack": 0.9}


def way(grow=0.0, x=0.0):
    return moved(rounded(WIDE + grow * 2, TALL + grow * 2, CORNER + grow, 7), x, TALL / 2)


def frame(p, mat, x, deep, grow, soft=0.03):
    """A solid ring round the way through, standing across x."""
    pierced(p, mat, at(x, 0, 0, 90), [(q, y) for q, y in moved(rounded(WIDE + grow * 2, TALL + grow + 0.14, CORNER + grow * 0.6, 7), 0, (TALL + grow - 0.14) / 2)], [way()], deep, soft)


def room():
    p, r = Piece("LockRoom"), random.Random(4)
    long = OUTER - INNER
    x0, x1 = INNER + 0.16, OUTER - 0.16
    # Under the grating: the pan that keeps whatever fell off their boots, and a century of it lying there.
    p.box("iron", at((x0 + x1) / 2, -0.40, 0), (long + 0.6, 0.06, HALF * 2 + 0.2), 0)
    for s in (-1, 1):
        p.box("iron", at((x0 + x1) / 2, -0.23, s * (HALF + 0.03)), (long + 0.6, 0.40, 0.06), 0)
    rows = []
    for k in range(27):
        x = x0 + (x1 - x0) * k / 26
        rows.append([(x, -0.36 + 0.13 * max(0.0, 1 - (z / 1.5) ** 2) * (0.6 + 0.4 * r.random()) + 0.02 * r.random(), z) for z in [-1.5 + 3.0 * j / 12 for j in range(13)]])
    lofted(p, "dust", rows, ring=False, faces_to=(3.4, 40, 0))
    n = 4
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n + 0.012, x0 + (x1 - x0) * (k + 1) / n - 0.012
        for z0, z1 in ((-HALF + 0.02, -0.012), (0.012, HALF - 0.02)):
            grid(p, a, b, z0, z1)
        for s in (-1, 1):  # what each is lifted by
            p.box("line", at((a + b) / 2, -0.012, s * 0.10), (0.34, 0.022, 0.05), 0.008)
    # Sills, and the track each door runs in.
    for x in (INNER, OUTER):
        p.box("iron", at(x, -0.10, -1.2), (0.30, 0.12, 5.2), 0.01)
    # Side walls: a dark kick, and broad pale pads over it, gone grey to the height of a shoulder.
    m = 3
    w = (x1 - x0) / m
    for s in (-1, 1):
        face = lambda x, y, z=0.0, s=s: at(x, y, s * (HALF - z), 180 if s > 0 else 0)
        p.box("shadow", at((x0 + x1) / 2, HIGH / 2, s * (HALF + 0.12)), (x1 - x0, HIGH + 0.2, 0.06), 0)
        for k in range(m):
            x = x0 + (k + 0.5) * w
            shell(p, "liner_dark", face(x, 0.22, -0.02), (w - 0.03, 0.40, 0.14), 0.05, 0.03)
            shell(p, "ceramic", face(x, 1.14, -0.02), (w - 0.03, 1.38, 0.12), 0.16, 0.05)
            shell(p, "ceramic", face(x, 2.24, -0.02), (w - 0.03, 0.76, 0.12), 0.16, 0.05)
        p.box("strip", at((x0 + x1) / 2, HIGH - 0.10, s * (HALF - 0.05)), (x1 - x0 - 0.5, 0.05, 0.05), 0.015)
    p.box("shadow", at((x0 + x1) / 2, HIGH + 0.12, 0), (x1 - x0, 0.06, HALF * 2 + 0.3), 0)
    for k in range(m):
        shell(p, "ceramic", at(x0 + (k + 0.5) * w, HIGH + 0.02, 0, 0, 90), (w - 0.03, HALF * 2 - 0.34, 0.12), 0.20, 0.05)
    # The two ends, and a ring each side of each door for it to seat on.
    for x, out in ((INNER, 1), (OUTER, -1)):
        pierced(p, "liner", at(x + out * 0.19, 0, 0, 90), [(HALF + 0.1, HIGH + 0.1), (-HALF - 0.1, HIGH + 0.1), (-HALF - 0.1, -0.14), (HALF + 0.1, -0.14)], [way()], 0.12, 0.02)
        frame(p, "frame", x + out * 0.27, 0.09, 0.13)
        for y in (0.45, 1.25, 2.05):
            for s in (-1, 1):
                bolt_head(p, at(x + out * 0.315, y, s * (WIDE / 2 + 0.075), 0, 0, -90 * out), 0.022, "steel", 8)
    frame(p, "ceramic", INNER - 0.50, 0.76, 0.30, 0.05)
    frame(p, "frame", OUTER + 0.36, 0.52, 0.22, 0.03)
    # The one shaft that works both doors, all along the wall the wheels are on, and through both ends.
    p.lathe("steel", at((INNER + OUTER) / 2, 0.44, HALF - 0.15, 0, 0, 90), [(0, -3.6), (0.030, -3.6), (0.030, 3.6), (0, 3.6)], 16)
    for x in (0.75, 2.2, 3.45, 4.7, 6.15):
        pod(p, "iron", at(x, 0.44, HALF - 0.05, 180), (0.17, 0.20, 0.17), 0.04, 0.02, 0.004, 3, 3)
        p.lathe("bronze", at(x, 0.44, HALF - 0.15, 0, 0, 90), [(0.030, -0.105), (0.050, -0.10), (0.050, 0.10), (0.030, 0.105)], 16)
    # Over against it: the rail they hung their things on, and what they left.
    p.pipe("steel", [(0.75, 1.86, -HALF + 0.05), (0.75, 1.86, -HALF + 0.15), (6.1, 1.86, -HALF + 0.15), (6.1, 1.86, -HALF + 0.05)], 0.020, 0.05, 12)
    for k in range(11):
        x = 1.05 + k * 0.48
        p.pipe("steel", [(x, 1.86, -HALF + 0.13), (x, 1.74, -HALF + 0.13), (x, 1.70, -HALF + 0.19), (x, 1.74, -HALF + 0.24)], 0.009, 0.03, 8)
    for x, low in ((2.01, 0.92), (4.89, 0.72)):  # a line of the kind they clipped themselves on with
        for j in range(3):
            q = 0.022 * j
            p.pipe("rubber", [(x - 0.03, 1.74, -HALF + 0.19 + q), (x - 0.11 - q, 1.35, -HALF + 0.17 + q), (x - 0.03, low + q, -HALF + 0.17 + q), (x + 0.09 + q, 1.35, -HALF + 0.17 + q), (x + 0.03, 1.74, -HALF + 0.19 + q)], 0.010, 0.10, 8)
        hoop(p, "steel", at(x + 0.025, low + 0.015, -HALF + 0.185, 0, FACE), 0.045, 0.008, 16, 6)
    # A long brush for boots, by its loop from a hook, bristles down and worn to a slant.
    x, z = 3.45, -HALF + 0.185
    p.pipe("rubber", [(x - 0.004, 1.52, z), (x - 0.035, 1.62, z), (x, 1.715, z), (x + 0.035, 1.62, z), (x + 0.004, 1.52, z)], 0.005, 0.03, 8)
    p.lathe("bronze", at(x, 1.16, z), [(0, -0.20), (0.017, -0.20), (0.015, 0.10), (0.019, 0.28), (0.024, 0.36), (0.016, 0.385), (0, 0.385)], 14)
    p.box("bronze", at(x, 0.83, z), (0.075, 0.28, 0.034), 0.014)
    for k in range(9):
        for j in (-1, 1):
            p.box("cloth", at(x + j * 0.018, 0.715 + k * 0.029, z + 0.017 + (0.026 + k * 0.0025) / 2, 0, 0, j * 4), (0.030, 0.021, 0.026 + k * 0.0025), 0.004)
    grab(p, at(2.05, 1.25, HALF - 0.09, 180, 0, 90), 0.62, 0.075, 0.018)
    grab(p, at(4.95, 1.25, HALF - 0.09, 180, 0, 90), 0.62, 0.075, 0.018)
    wear_rims(p, 0.008, 0.02)
    return lean(p)


def door():
    """A slab that slides. Both faces are the same: a pressed field, a round pane to look through, and a grip nobody can shift it by."""
    p, w, h = Piece("LockDoor"), WIDE + 0.24, TALL + 0.16
    pane = [moved(rounded(0.46, 0.46, 0.229, 10), 0, 1.62)]
    pierced(p, "liner_dark", at(0, 0, 0, 90), moved(rounded(w, h, CORNER + 0.10, 7), 0, h / 2 - 0.02), pane, 0.12, 0.02)
    p.box("glass", at(0, 1.62, 0), (0.03, 0.47, 0.47), 0)
    for s in (-1, 1):
        q = at(0, 0, 0, 90 * s)
        moulded(p, "accent", q @ at(0, 0, 0.066), moved(rounded(WIDE - 0.24, TALL - 0.30, CORNER - 0.06, 7), 0, TALL / 2), 0.035, [moved(rounded(0.64, 0.64, 0.319, 10), 0, 1.62)], 0.014)
        p.lathe("steel", q @ at(0, 1.62, 0.06, 0, FACE), [(0.232, -0.02), (0.232, 0.020), (0.246, 0.030), (0.296, 0.030), (0.308, 0.018), (0.308, -0.01)], 36)
        for k in range(8):
            bolt_head(p, q @ at(0, 1.62, 0, 0, 0, k * 45 + 22) @ at(0.271, 0, 0.088, 0, FACE), 0.013, "steel", 6)
        for y in (0.42, 0.86):
            pod(p, "frame", q @ at(0, y, 0.070), (WIDE - 0.62, 0.15, 0.030), 0.05, 0.014, 0.003, 4, 3)
        hazard(p, q @ at(0, 0.18, 0.084), WIDE - 0.70, 0.12, 0.16)
    wear_rims(p, 0.010, 0.01)
    return lean(p)


def windlass():
    """What a wheel is fixed to: a post cast in one with the plate it stands on, its shaft going down through that into the ship. It faces +z."""
    p = Piece("Windlass")
    shapes_up = [(0.44, 0.40, 0.09, 0.0), (0.42, 0.38, 0.09, 0.05), (0.27, 0.25, 0.07, 0.16), (0.215, 0.20, 0.06, 0.40), (0.215, 0.20, 0.06, 0.80), (0.27, 0.25, 0.07, 0.94)]
    from parts import up
    loft(p, "hull", up(0, 0, 0), shapes_up, n=5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt_head(p, at(sx * 0.165, 0.045, sz * 0.145), 0.022, "steel", 8)
    pod(p, "hull", at(0, 1.12, -0.13), (0.40, 0.42, 0.26), 0.11, 0.05, 0.02, 5, 5)
    p.lathe("frame", at(0, 1.12, 0.12, 0, FACE), [(0.165, -0.02), (0.165, 0.018), (0.150, 0.030), (0.070, 0.036), (0.062, 0.095), (0.050, 0.105), (0, 0.105)], 30)
    for k in range(6):
        bolt_head(p, at(0, 1.12, 0, 0, 0, k * 60 + 30) @ at(0.120, 0, 0.150, 0, FACE), 0.013, "steel", 6)
    # Which way it is wound: a window with a pointer in it, worn bright round the edge by thumbs.
    bezel(p, "steel", at(0, 1.345, 0.0, 0, -52), (0.17, 0.085, 0.03), (0.135, 0.050, 0.018), 0.022, 0.006, n=4)
    shell(p, "ceramic", at(0, 1.345, 0.0, 0, -52) @ at(0, 0, 0.004), (0.135, 0.05, 0.004), 0.012, 0)
    p.box("red", at(0, 1.345, 0.0, 0, -52) @ at(-0.02, 0, 0.009), (0.007, 0.042, 0.005), 0.001)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def wheel():
    """Its middle is where the shaft comes out, and it turns about z. Red, since it is for hands."""
    p = Piece("Wheel")
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, -0.05), (0.034, -0.05), (0.034, -0.02), (0.052, -0.012), (0.052, 0.030), (0.038, 0.042), (0, 0.042)], 22)
    hoop(p, "red", at(0, 0, 0.030, 0, FACE), 0.235, 0.0175, 44, 12)
    for k in range(3):
        q = at(0, 0, 0, 0, 0, k * 120 + 90)
        p.pipe("red", [q @ shapes.Vector(v) for v in ((0.040, 0, 0.008), (0.12, 0, 0.012), (0.232, 0, 0.030))], 0.0125, 0.05, 10)
    p.lathe("red", at(0.235, 0, 0.030, 0, FACE), [(0, -0.026), (0.026, -0.026), (0.031, -0.018), (0.031, 0.022), (0.024, 0.032), (0, 0.032)], 18)
    p.lathe("shell_dark", at(0.235, 0, 0.030, 0, FACE), [(0, 0.030), (0.020, 0.030), (0.025, 0.052), (0.024, 0.100), (0.015, 0.118), (0, 0.121)], 18)
    return lean(p)


PITCH, TOOTH, DRIVEN = 0.26, 16, 5.6  # the gear that draws the great door: how wide, how many teeth, and where along the door it stands


def teeth(n, r, turn=0.0):
    """The outline of a gear, a gap facing +y."""
    out, half = [], math.pi / n
    for k in range(n):
        a = math.pi / 2 + half + 2 * half * k + turn
        out += [(math.cos(a + d * half) * q, math.sin(a + d * half) * q) for d, q in ((-0.62, r - 0.030), (-0.30, r + 0.022), (0.30, r + 0.022), (0.62, r - 0.030))]
    return out


def leaf_back():
    """The great door from the crew's side, one leaf, lying to +x with its back at z = 0. Nobody dressed this side of it to be looked at,
    but it was kept clean: pads between beams, a kick plate, and along its foot the rack it is drawn by."""
    p, r = Piece("LeafBack"), random.Random(2)
    kinds = iter(("plain", "split", "ribs", "plain", "split", "ribs", "plain", "split"))
    for low, tall in ((1.50, 2.86), (4.74, 3.02), (8.14, 3.02), (11.54, 2.96)):
        for x, w in ((2.18, 3.44), (5.88, 3.60)):
            q = at(x, low + tall / 2, 0.045)
            shell(p, "liner", q, (w, tall, 0.13), 0.30, 0.05)
            kind, mat = next(kinds), r.choice(("liner", "liner", "ceramic"))
            if kind == "plain":
                shell(p, mat, q @ at(0, 0, 0.07), (w - 0.70, tall - 0.70, 0.07), 0.24, 0.03)
            elif kind == "split":  # a plate that comes off, beside one that does not
                shell(p, mat, q @ at(-w * 0.17, 0, 0.07), (w * 0.52, tall - 0.70, 0.07), 0.20, 0.03)
                shell(p, "liner_dark", q @ at(w * 0.28, 0, 0.07), (w * 0.28, tall - 0.70, 0.07), 0.14, 0.03)
                for sy in (-1, 1):
                    grab(p, q @ at(w * 0.28, sy * tall * 0.22, 0.105), 0.34, 0.06, 0.014)
            else:  # pressed ribs, across
                for j in range(5):
                    shell(p, mat, q @ at(0, (j - 2) * (tall - 0.62) / 5, 0.07), (w - 0.66, (tall - 0.62) / 5 - 0.12, 0.08), 0.10, 0.03)
            sunk(p, q @ at(0, 0, 0.065), [(sx * (w / 2 - 0.19), sy * (tall / 2 - 0.19)) for sx in (-1, 1) for sy in (-1, 1)], 0.040)
    for y in (4.55, 7.95, 11.35):
        p.lathe("frame", at(3.98, y, 0.06, 0, 0, 90), [(0, -3.84), (0.10, -3.84), (0.145, -3.79), (0.145, 3.79), (0.10, 3.84), (0, 3.84)], 20)
        for x in (0.62, 4.02, 7.45):
            pod(p, "frame", at(x, y, 0.05), (0.40, 0.50, 0.20), 0.10, 0.05, 0.01, 4, 4)
            for s in (-1, 1):
                bolt_head(p, at(x, y + s * 0.17, 0.25, 0, FACE), 0.036, "steel", 8)
    for x in (0.26, 7.76):
        loft(p, "frame", at(x, 0.10, 0.08, 0, -90), [(0.30, 0.22, 0.07, 0), (0.30, 0.22, 0.07, 14.5)], n=4)
    for k in range(9):
        hazard(p, at(0.26, 0.95 + k * 1.62, 0.21), 0.24, 0.78, 0.16)
    for k in range(3):
        shell(p, "liner_dark", at(1.62 + k * 2.40, 0.49, 0.04), (2.32, 0.70, 0.10), 0.08, 0.03)
    p.box("rubber", at(3.98, 0.075, 0.03), (7.9, 0.14, 0.05), 0.01)  # what drags on the floor and keeps the draught out
    # The rack: a bar on blocks, its teeth outwards, their tops worn bright.
    step = 2 * math.pi * PITCH / TOOTH
    line, first = [(7.86, 0.0), (0.44, 0.0)], int((0.50 - DRIVEN) / step)
    for k in range(first, int((7.78 - DRIVEN) / step) + 1):
        x = DRIVEN + k * step
        line += [(x - step * 0.31, -0.225), (x - step * 0.15, -0.277), (x + step * 0.15, -0.277), (x + step * 0.31, -0.225)]
    p.slab("steel", at(0, 1.06, 0, 0, -90), [(x, y) for x, y in line], 0.11, 0.004)
    for y in (0.945, 1.175):
        p.box("iron", at(4.15, y, 0.10), (7.4, 0.07, 0.24), 0.02)
    wear_rims(p, 0.014, 0.008)
    return lean(p)


def winch():
    """What stands between a wheel and the great door: a casting on the floor with the train of gears in it, and a strap over the last of
    them, which is left bare. The wheel's post is at 0, and the door lies to -z."""
    p = Piece("Winch")
    loft(p, "hull", at(0, 0, -0.66, 0, -90), [(0.74, 1.04, 0.12, 0.0), (0.72, 1.02, 0.12, 0.07), (0.56, 0.88, 0.11, 0.14), (0.52, 0.84, 0.10, 0.80), (0.46, 0.78, 0.09, 0.88)], n=5)
    pod(p, "hull", at(0, 1.02, -0.44), (0.40, 0.40, 0.36), 0.10, 0.05, 0.02, 5, 5)
    for sx in (-1, 1):
        for z in (-0.26, -0.66, -1.04):
            bolt_head(p, at(sx * 0.32, 0.068, z), 0.026, "steel", 8)
    for sx in (-1, 1):  # the strap
        p.box("frame", at(sx * 0.31, 0.90, -0.66), (0.05, 0.60, 0.16), 0.015)
        p.box("frame", at(sx * 0.27, 0.66, -0.66), (0.09, 0.14, 0.22), 0.02)
    p.box("frame", at(0, 1.185, -0.83), (0.67, 0.045, 0.50), 0.015)
    p.lathe("bronze", at(0, 0, -1.0), [(0, 1.19), (0.075, 1.19), (0.075, 1.225), (0.055, 1.24), (0, 1.24)], 20)
    shell(p, "liner_dark", at(0, 0.48, -0.225), (0.34, 0.42, 0.02), 0.05, 0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt_head(p, at(sx * 0.13, 0.48 + sy * 0.17, -0.213, 0, FACE), 0.013, "steel", 6)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def pinion():
    """The last of the gears, lying flat, its middle at 0."""
    p = Piece("Pinion")
    p.slab("steel", at(0, 0, 0, 0, -90), teeth(TOOTH, PITCH), 0.12, 0.004)
    p.lathe("iron", at(), [(0, -0.10), (0.085, -0.10), (0.085, -0.06), (0.17, -0.062), (0.17, 0.062), (0.085, 0.06), (0.085, 0.12), (0, 0.12)], 24)
    for k in range(5):
        a = k * math.tau / 5
        p.lathe("shadow", at(0.125 * math.cos(a), 0.064, 0.125 * math.sin(a)), [(0, 0), (0.026, 0), (0.026, 0.002), (0, 0.002)], 14)
    return lean(p)


def hull():
    """The bay of the ship's side the lock comes out of."""
    H, F, O, L = "hull", "frame", "oxide", "liner_dark"

    def fit(p, r):
        moulded(p, "iron", at(0, 0, 0.32), moved(rounded(WIDE + 1.0, TALL + 0.66, CORNER + 0.26, 7), OFF, TALL / 2 + 0.13), 0.60, [way(0.0, OFF)], 0.06)
        moulded(p, "line", at(0, 0, 0.635), moved(rounded(WIDE + 0.62, TALL + 0.40, CORNER + 0.16, 7), OFF, TALL / 2 + 0.06), 0.05, [way(0.05, OFF)], 0.018)
        p.box("steel", at(OFF, -0.055, 0.42), (WIDE + 0.1, 0.10, 0.92), 0.02)
        # A lamp each side over it, in cages: they are fed by a cell of their own, and still lit.
        for s in (-1, 1):
            q = at(OFF + s * 0.86, TALL + 0.62, 0.42)
            pod(p, "iron", q, (0.42, 0.26, 0.14), 0.06, 0.03, 0.006, 4, 3)
            pod(p, "window", q @ at(0, 0, 0.13), (0.30, 0.15, 0.09), 0.05, 0.03, 0.004, 4, 3)
            for x in (-0.10, 0.0, 0.10):
                p.pipe("steel", [q @ shapes.Vector((x, y, z)) for y, z in ((-0.12, 0.12), (-0.09, 0.245), (0.09, 0.245), (0.12, 0.12))], 0.010, 0.03, 8)
        for s in (-1, 1):
            grab(p, at(OFF + s * 1.42, 1.25, 0.62, 0, 0, 90), 0.70, 0.10, 0.024, "line")
        tie(p, at(-2.9, 1.2, 0.40))
        marker(p, at(3.2, 5.4, 0.40))
        duct(p, -3.1, 4.4, 7.4, 0.20, "pipe", 0.46, ())
        spine(p, -0.2, 9.2, 15.4, 0.66, 0.66, F, (0.4,))
        over(p, 2.0, 17.9, 3.0, 2.6, 0.42, H, 14, 1)
    a, b = OFF - 1.62, OFF + 1.62
    hull_out("HullOutLock", 23, [(-4, 0.2, -6.0, -2.2, H, "plain", 0.24), (0.2, 4, -6.0, -2.2, H, "step", 0.24),
                                 (-4, a, -1.3, 2.4, H, "step", 0.22), (-4, a, 2.4, 4.1, F, "plain", 0.24), (b, 4, -1.3, 1.6, O, "plain", 0.20), (b, 4, 1.6, 4.1, H, "plain", 0.22),
                                 (-4, -1.9, 4.1, 8.0, H, "plain", 0.16), (-1.9, 1.2, 4.1, 8.0, H, "hatch", 0.24), (1.2, 4, 4.1, 8.0, H, "plain", 0.22),
                                 (-4, -0.8, 9.1, 12.4, H, "step", 0.24), (-4, -0.8, 12.4, 15.5, H, "plain", 0.22), (0.5, 4, 9.1, 11.8, H, "patch", 0.24), (0.5, 4, 11.8, 15.5, H, "plain", 0.24),
                                 (-4, 0.6, 16.3, 20.0, H, "ribs", 0.22), (0.6, 4, 16.3, 20.0, H, "plain", 0.24)],
             fit, [way(0.0, OFF)], ((-2.2, 1.0), (-1.4, 1.9), (-2.6, 0.9)))


def cut_deck(name, seed, keep, side):
    """What is left of a length of deck that somebody took a torch to. side 1 keeps what lies beyond x = keep, -1 what lies before it. The
    cut is straight, right through beams and rail and all, and its face is still bright."""
    made = []
    was = rock_side.lean
    rock_side.lean = lambda p: made.append(p)
    try:
        apron(name, seed, (), True)  # its rail let go when the posts went: the ends hang
    finally:
        rock_side.lean = was
    p = made[0]
    got = bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=1e-4, plane_co=(keep, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
    edges = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    slot = p._slot("steel")
    for f in bmesh.ops.holes_fill(p.bm, edges=edges, sides=0)["faces"]:
        f.material_index = slot
    # Where the torch wandered, and what ran.
    r = random.Random(seed)
    for k in range(34):
        long = 0.02 + 0.16 * r.random() ** 3
        pod(p, r.choice(("steel", "edge", "iron")), at(keep, -0.085 - long / 2, WALK + 0.1 + (EDGE - WALK - 0.2) * r.random(), -90 * side), (r.uniform(0.012, 0.05), long, r.uniform(0.008, 0.020)), 0.006, 0.005, 0.004, 3, 2)
    return lean(p)


if __name__ == "__main__":
    for soft, fine, near, makes in ((0.03, 1.3, 0.8, (hull,)), (0.02, 0.5, 0.30, (lambda: apron("ApronDoor", 4, (), False, True), lambda: cut_deck("ApronCutA", 5, 1.9, 1), lambda: cut_deck("ApronCutB", 6, -2.5, -1), room, door, leaf_back)), (0.012, 0.3, 0.10, (windlass, wheel, winch, pinion))):
        if makes[0] is hull:
            start(soft=soft, grid=fine, near=near)
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        for make in makes:
            make()
    export(sys.argv[sys.argv.index("--") + 1])
