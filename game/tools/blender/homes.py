"""The homes at Long Tom, where sixty people lived at the heavy end: one deck under a roof of water, bunks for forty, a table for thirty, a window
in the floor, and the lock the boats hung under.

blender --background --factory-startup --python tools/blender/homes.py -- <out.glb>
Drawn with the deck at y 0, right under the still point, feet down. mill_homes.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, flex, gland, grab, hatch, loft, lofted, louvres, moulded, moved, pierced, pod, rounded, screws, shell, up, wear_rims  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

X0, P1, P2, P3, X1 = -15.0, -3.4, 3.4, 12.4, 17.4  # the end of the bunks, the three walls across, the end of the lock
HALF = 7.5
HIGH = 3.0  # to the ceiling
ROOF = 4.0
PANE = (8.3, 0.0, 4.6, 3.6)  # the window in the floor: where, how long, how wide
WELLS = ((15.0, -1.95), (15.0, 1.95))
WELL = 0.86
STAIR = (-0.45, 3.9, 1.7)  # the way down through the roof: its middle, how long, how wide
KEEP |= {n: 0.85 for n in ("HomeShell", "HomeDeck", "HomeStair", "HomeBunk", "HomeBunkB", "HomeBunkLast", "HomeTable", "HomePane", "HomeLamp", "HomePlant", "HomeStall", "HomeHooks", "HomeBoots", "HomeLeaf", "HomePalm", "HomeFold", "HomeSpread", "Board")}
KEEP["HomeHead"] = 0.8
KEEP["HomeDeck"] = 1.0  # what is thinned out first is the flat of a wall, and that is where its shade is kept


def holes(shift):
    x, z, w, d = PANE
    # A little wider than what lines them, or plate and lining are in the same place.
    return [moved(rounded(w + 0.10, d + 0.10, 0.54, 7), x - shift, 0)] + [moved(rounded(WELL * 2 + 0.12, WELL * 2 + 0.12, WELL + 0.058, 14), a - shift, -b) for a, b in WELLS]


# --- outside ---------------------------------------------------------------------------------------------------------------------------------

def outer():
    """What the sun and the droid on the roof see: plates, tanks of water over everybody's heads, and what is left of the shaft."""
    p, r = Piece("HomeShell"), random.Random(4)
    a, b, h = X0 - 0.75, X1 + 0.75, HALF + 0.75
    mid, long = (a + b) / 2, b - a
    pierced(p, "hull", up(mid, -1.25, 0), rounded(long, h * 2, 1.2, 5), holes(mid), 0.40, 0.08)
    pierced(p, "hull", up(mid, ROOF - 0.2, 0), rounded(long, h * 2, 1.2, 5), [moved(rounded(STAIR[1] + 0.08, STAIR[2] + 0.08, 0.38, 5), STAIR[0] - mid, 0)], 0.40, 0.08)
    # The sides, in long plates with their corners pressed round.
    for s in (-1, 1):
        p.box("shadow", at(mid, 1.35, s * (h - 0.42)), (long - 1.6, 4.9, 0.12), 0)
        n = 7
        for i in range(n):
            w = (long - 2.0) / n
            for y, high in ((0.10, 2.0), (2.62, 2.5)):
                shell(p, "bone" if y > 1 else "hull", at(a + 1.0 + (i + 0.5) * w, y, s * (h - 0.2), 0 if s > 0 else 180), (w - 0.10, high - 0.10, 0.42), 0.34, 0.12)
        for i in range(8):
            bar(p, "frame", at(a + 1.0 + i * (long - 2.0) / 7, 1.35, s * (h - 0.05)), (0.20, 5.3, 0.36), 0.08)
    for x, yaw in ((a + 0.2, -90), (b - 0.2, 90)):
        p.box("shadow", at(x + (0.24 if yaw < 0 else -0.24), 1.35, 0), (0.12, 4.9, h * 2 - 1.6), 0)
        for i in range(4):
            w = (h * 2 - 2.0) / 4
            shell(p, "bone", at(x, 1.35, -h + 1.0 + (i + 0.5) * w, yaw), (w - 0.10, 4.6, 0.42), 0.34, 0.12)
    for sx in (-1, 1):
        for sz in (-1, 1):  # the corners: one casting each, foot to roof
            loft(p, "frame", up(mid + sx * (long / 2 - 0.62), -1.35, sz * (h - 0.62)), [(1.25, 1.25, 0.55, 0.0), (1.35, 1.35, 0.58, 0.12), (1.35, 1.35, 0.58, 5.36), (1.25, 1.25, 0.55, 5.50)], n=7)
    # The water. It is what they drank, and what stopped the sun from killing them.
    for sx, x in ((-1, -9.6), (1, 11.0)):
        for z in (-5.3, 0.0, 5.3):
            wide, deep = 8.6, 1.35
            p.lathe("bone", at(x, ROOF + 1.55, z, 0, 0, 90), [(0, -wide / 2 - 0.55), (0.55, -wide / 2 - 0.50), (1.05, -wide / 2 - 0.28), (deep, -wide / 2 + 0.15), (deep, wide / 2 - 0.15), (1.05, wide / 2 + 0.28), (0.55, wide / 2 + 0.50), (0, wide / 2 + 0.55)], 56)
            for q in (-2.9, 0.0, 2.9):
                p.lathe("frame", at(x + q, ROOF + 1.55, z, 0, 0, 90), [(deep - 0.02, -0.16), (deep + 0.06, -0.13), (deep + 0.06, 0.13), (deep - 0.02, 0.16)], 56)
                loft(p, "frame", up(x + q, ROOF - 0.02, z), [(0.42, 2.3, 0.08, 0.0), (0.34, 1.7, 0.08, 0.6)], n=4)
            p.pipe("pipe", [(x - sx * 4.9, ROOF + 0.7, z), (x - sx * 5.35, ROOF + 0.7, z), (x - sx * 5.35, ROOF + 0.12, z), (x - sx * 5.35, ROOF + 0.12, z * 0.55), (x - sx * 5.35, ROOF - 0.2, z * 0.55)], 0.09, 0.2, 14)
    # The other end of the shaft: four columns drawn thin, and torn plate between, but for the side that went altogether.
    w = 4.15
    for sx in (-1, 1):
        for sz in (-1, 1):
            t = r.uniform(1.6, 3.4)
            loft(p, "frame", up(sx * w, ROOF - 0.02, sz * w), [(1.6, 1.6, 0.3, 0.0), (1.6, 1.6, 0.3, 0.45), (1.05, 1.05, 0.26, 0.95), (1.0, 1.0, 0.26, t * 0.75), (0.80, 0.90, 0.2, t, r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3))], n=5)
            shell(p, "frame", up(sx * 2.7, ROOF + 0.02, sz * 2.7), (0.9, 0.8, 0.08), 0.12, 0.02)
            for q in ((-0.36, -0.3), (0.36, -0.3), (-0.36, 0.3), (0.36, 0.3)):
                bolt_head(p, at(sx * 2.7 + q[0], ROOF + 0.06, sz * 2.7 + q[1], 0, -90), 0.045)
    for k in (1, 2, 3):
        m = at(math.cos(math.radians(k * 90)) * w, ROOF, math.sin(math.radians(k * 90)) * w, -90 - k * 90)
        n, wide = 8, w * 2 - 1.2
        pierced(p, "hull", m, [(-wide / 2, 0.0), (wide / 2, 0.0)] + [(wide * (0.5 - j / n), r.uniform(0.5, 2.6)) for j in range(n + 1)], [], 0.24, 0.02)
    # A lip round the way down, and its lid thrown back.
    bezel(p, "steel", up(STAIR[0], ROOF - 0.02, 0), (STAIR[1] + 0.44, STAIR[2] + 0.44, 0.5), (STAIR[1], STAIR[2], 0.35), 0.13, 0.04, n=6)
    shell(p, "hull", at(STAIR[0], ROOF + 0.95, -STAIR[2] / 2 - 0.50, 0, -14), (STAIR[1] + 0.2, 1.75, 0.13), 0.4, 0.05)
    for x in (-1.2, 1.2):
        pod(p, "frame", up(STAIR[0] + x, ROOF, -STAIR[2] / 2 - 0.40), (0.40, 0.34, 0.26), 0.07, 0.04, 0.01, 4, 3)
    # The side that is furthest out, and the first of her that anybody saw: two keels, ribs across them, and between the ribs the black plates that
    # gave off what sixty people and their lamps made. It goes round the window and the wells.
    for s in (-1, 1):
        loft(p, "frame", at(a + 0.6, -1.92, s * 4.9, 90), [(0.70, 0.30, 0.10, 0.0), (0.90, 1.10, 0.16, 1.4), (0.90, 1.10, 0.16, long - 2.6), (0.70, 0.30, 0.10, long - 1.2)], n=5)
    for k, x in enumerate((-14.0, -10.6, -7.2, -3.8, -0.4, 3.0, 13.3, 17.0)):
        for s in (-1, 1) if x > 10 else (0,):
            z0, z1 = (-h + 0.5, h - 0.5) if s == 0 else sorted((s * 3.45, s * (h - 0.5)))
            loft(p, "frame", at(x, -1.80, z0), [(0.34, 0.40, 0.08, 0.0), (0.44, 0.80, 0.10, 0.6), (0.44, 0.80, 0.10, z1 - z0 - 0.6), (0.34, 0.40, 0.08, z1 - z0)], n=4)
    for x in (-12.3, -8.9, -5.5, -2.1, 1.3):
        for z in (-6.55, -2.45, 2.45, 6.55):
            shell(p, "burnt", at(x, -1.58, z, 0, 90), (2.75, 2.7 if abs(z) > 5 else 4.2, 0.24), 0.18, 0.06)
    for z in (-6.5, 6.5):
        shell(p, "burnt", at(8.2, -1.58, z, 0, 90), (8.4, 2.6, 0.24), 0.22, 0.06)
        for x in (5.0, 8.2, 11.4):
            pod(p, "accent", at(x, -1.86, z, 0, 90), (0.36, 2.2, 0.20), 0.08, 0.04, 0.01, 4, 3)
    for s in (-1, 1):  # drains and air, both sides of the middle
        p.pipe("bone", [(-14.4, -1.45, s * 0.42), (-14.4, -2.05, s * 0.42), (4.6, -2.05, s * 0.42), (4.6, -1.45, s * 0.42)], 0.17, 0.4, 16)
    # Under the floor: a sleeve down each well, and the four hooks that held a boat, all let go.
    for x, z in WELLS:
        p.lathe("frame", at(x, -1.45, z), [(WELL + 0.02, 0.30), (WELL + 0.02, -0.55), (WELL + 0.14, -0.62), (WELL + 0.34, -0.55), (WELL + 0.38, 0.05)], 64)
        for k in range(4):
            q = at(x, -1.75, z, 45 + 90 * k) @ at(0, 0, WELL + 0.42)
            loft(p, "accent", q @ at(0, 0, 0, 0, 60), [(0.30, 0.26, 0.06, 0.0), (0.22, 0.20, 0.05, 0.55), (0.24, 0.30, 0.05, 1.05), (0.12, 0.12, 0.03, 1.25)], n=4)
    wear_rims(p, 0.014, 0.016)
    return lean(p)


def head():
    """What the four ropes are made fast to, and what somebody put up on the roof to find the way down by. Nothing here is solid, or nobody could
    get off a rope. Each rope ends 2.24 m up, in a cast socket; a shackle goes through the socket's eye and through a plate welded to the roof."""
    p = Piece("HomeHead")
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z, y = sx * 2.7, sz * 2.7, ROOF
            shell(p, "frame", up(x, y + 0.06, z), (1.7, 1.25, 0.09), 0.14, 0.02)
            for a in (-0.70, 0.70):
                for b in (-0.46, 0.46):
                    bolt_head(p, at(x + a, y + 0.105, z + b, 0, -90), 0.055)
            crown = [(0.33 * math.cos(math.radians(t)), 0.62 + 0.33 * math.sin(math.radians(t))) for t in range(-10, 191, 20)]
            pierced(p, "frame", at(x, y + 0.08, z), [(-0.62, 0.0), (0.62, 0.0), *crown], [moved(rounded(0.22, 0.22, 0.109, 5), 0, 0.62)], 0.17, 0.014)
            for a in (-0.30, 0.30):
                pierced(p, "frame", at(x + a, y + 0.08, z, 90), [(0.07, 0.0), (0.52, 0.0), (0.50, 0.08), (0.07, 0.42)], [], 0.07, 0.01)
                pierced(p, "frame", at(x + a, y + 0.08, z, 90), [(-0.52, 0.0), (-0.07, 0.0), (-0.07, 0.42), (-0.50, 0.08)], [], 0.07, 0.01)
            pin = y + 0.70
            p.cyl("steel", at(x, pin, z, 0, FACE), 0.092, 0.78, 24, 0.012)
            for s in (-1, 1):
                p.cyl("steel", at(x, pin, z + s * 0.25, 0, FACE), 0.175, 0.15, 28, 0.02)
            p.cyl("steel", at(x, pin, z + 0.385, 0, FACE), 0.155, 0.10, 6, 0.012)
            p.pipe("steel", [(x, pin, z - 0.25), (x, y + 1.50, z - 0.25), (x, y + 1.50, z + 0.25), (x, pin, z + 0.25)], 0.085, 0.24, 18)
            p.pipe("frame", [(x - 0.23, y + 1.98, z), (x - 0.23, y + 1.35, z), (x + 0.23, y + 1.35, z), (x + 0.23, y + 1.98, z)], 0.080, 0.22, 18)
            p.lathe("frame", at(x, y + 1.88, z), [(0, 0.0), (0.31, 0.0), (0.35, 0.05), (0.35, 0.20), (0.245, 0.70), (0.225, 0.80), (0.16, 0.83), (0, 0.83)], 40)
            for h in (0.27, 0.36):
                p.lathe("accent", at(x, y + 1.88 + h, z), [(0.325 - (h - 0.2) * 0.21, -0.03), (0.345 - (h - 0.2) * 0.21, -0.02), (0.338 - (h - 0.2) * 0.21, 0.02), (0.315 - (h - 0.2) * 0.21, 0.03)], 40)
    # A lamp on a bent pole beside the way down, with a line to it out of the hatch.
    x, z = 2.15, 1.35
    pod(p, "frame", up(x, ROOF, z), (0.42, 0.42, 0.10), 0.08, 0.03, 0.0, 5, 4)
    p.pipe("steel", [(x, ROOF + 0.05, z), (x, ROOF + 1.95, z), (x - 0.62, ROOF + 2.05, z - 0.18)], 0.036, 0.28, 14)
    q = at(x - 0.68, ROOF + 1.98, z - 0.20, 0, 0, 12)
    p.lathe("accent", q, [(0, 0.15), (0.07, 0.15), (0.09, 0.10), (0.24, -0.02), (0.25, -0.07), (0.235, -0.07), (0.08, 0.05), (0, 0.05)], 36)
    p.lathe("bulb", q, [(0, -0.12), (0.10, -0.10), (0.13, -0.04), (0.10, 0.02), (0, 0.04)], 28)
    p.pipe("rubber", [(STAIR[0] + STAIR[1] / 2 + 0.05, ROOF + 0.22, 0.5), (1.85, ROOF + 0.24, 0.62), (1.95, ROOF + 0.04, 0.95), (x, ROOF + 0.04, z - 0.18), (x + 0.03, ROOF + 0.5, z - 0.045), (x + 0.02, ROOF + 1.9, z - 0.045)], 0.018, 0.12, 10)
    wear_rims(p, 0.010, 0.012)
    return lean(p)


# --- the deck --------------------------------------------------------------------------------------------------------------------------------

def lining(p, r, where, wide, tall, n, skip=()):
    """A wall as people had it: soft pale pads with a dark gap between, a rail of wood-brown metal at the hand, a dark foot that boots could kick."""
    p.box("shadow", where @ at(0, tall / 2, -0.06), (wide, tall, 0.04), 0)
    w = wide / n
    for k in range(n):
        if k in skip:
            continue
        x = -wide / 2 + (k + 0.5) * w
        shell(p, "ceramic", where @ at(x, 0.62, 0.0), (w - 0.045, 0.70, 0.10), 0.12, 0.04)
        shell(p, "ceramic", where @ at(x, (tall + 1.12) / 2, 0.0), (w - 0.045, tall - 1.20, 0.10), 0.18, 0.04)
        shell(p, "bronze", where @ at(x, 0.13, 0.0), (w - 0.045, 0.22, 0.09), 0.03, 0.02)
    p.pipe("bronze", [tuple((where @ at(x, 1.045, 0.055)).to_translation()) for x in (-wide / 2 + 0.05, wide / 2 - 0.05)], 0.028, None, 12)


def across(p, r, x, gap, tall):
    """A wall across, with a way through the middle of it."""
    side = (HALF * 2 - gap - 0.30) / 2
    for s in (-1, 1):
        for face in (90, -90):
            lining(p, r, at(x + (0.13 if face > 0 else -0.13), 0, s * (gap / 2 + 0.15 + side / 2), face), side, HIGH, 3)
    for face in (90, -90):
        shell(p, "ceramic", at(x + (0.13 if face > 0 else -0.13), (HIGH + tall) / 2 + 0.06, 0, face), (gap + 0.20, HIGH - tall - 0.16, 0.10), 0.10, 0.04)
    # The frame of it: from the floor up, over, and down, soft-cornered.
    def arch(w, h, c, n=7):
        pts = [(w, 0.0)] + [(w - c + c * math.cos(math.pi / 2 * k / n), h - c + c * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
        return pts + [(-a, b) for a, b in reversed(pts)]
    p.slab("ceramic", at(x, 0, 0, 90), arch(gap / 2 + 0.17, tall + 0.17, 0.42) + arch(gap / 2, tall, 0.30)[::-1], 0.46, 0.06)
    p.slab("strip", at(x, 0, 0, 90), arch(gap / 2 + 0.004, tall + 0.004, 0.304) + arch(gap / 2 - 0.02, tall - 0.02, 0.28)[::-1], 0.06, 0)


def deck():
    p, r = Piece("HomeDeck"), random.Random(12)
    mid, long = (X0 + X1) / 2, X1 - X0
    pierced(p, "sole", up(mid, -0.10, 0), rounded(long, HALF * 2, 0.1, 2), holes(mid), 0.20, 0.02)
    # What they walked on: one long runner, bunks to lock, going round what is in the way.
    for a, b in ((X0 + 0.3, P1 - 0.3), (P2 + 0.3, PANE[0] - PANE[2] / 2 - 0.35), (PANE[0] + PANE[2] / 2 + 0.35, P3 - 0.3)):
        shell(p, "cloth", up((a + b) / 2, 0.006, 0), (b - a, 1.5, 0.012), 0.08, 0.004)
    # Down from the floor to the underside, round the window and the wells.
    x, z, w, d = PANE
    loft(p, "ceramic", up(x, -1.30, z), [(w + 0.16, d + 0.16, 0.58, 0.0), (w + 0.16, d + 0.16, 0.58, 1.20), (w, d, 0.50, 1.20), (w, d, 0.50, 0.0)], ends=False, loop=True, n=7)
    for a, b in WELLS:
        p.lathe("ceramic", at(a, 0, b), [(WELL, -1.5), (WELL, -0.02), (WELL + 0.03, 0.05), (WELL + 0.16, 0.08), (WELL + 0.26, 0.05), (WELL + 0.28, -0.02), (WELL + 0.28, -1.5)], 64)
        p.lathe("line", at(a, 0, b), [(WELL + 0.30, -0.02), (WELL + 0.30, 0.006), (WELL + 0.44, 0.006), (WELL + 0.44, -0.02)], 64)
        for k in range(4):  # rungs, for who came up out of a boat
            y = -0.30 - 0.32 * k
            p.pipe("steel", [(a - 0.20, y, b - WELL + 0.02), (a - 0.20, y, b - WELL + 0.14), (a + 0.20, y, b - WELL + 0.14), (a + 0.20, y, b - WELL + 0.02)], 0.018, 0.04, 10)
    # The ceiling: broad pads, and between them the lights they lived by.
    pierced(p, "shadow", up(mid, HIGH + 0.20, 0), rounded(long, HALF * 2, 0.1, 2), [moved(rounded(STAIR[1] + 0.08, STAIR[2] + 0.08, 0.38, 5), STAIR[0] - mid, 0)], 0.10, 0)
    for a, b, n in ((X0, P1, 4), (P2, P3, 3), (P3, X1, 2)):
        w = (b - a - 0.3) / n
        for i in range(n):
            for j in range(5):
                shell(p, "ceramic", up(a + 0.15 + (i + 0.5) * w, HIGH + 0.08, (j - 2) * 2.98), (w - 0.10, 2.72, 0.14), 0.34, 0.06)
        for z in (-4.47, 4.47):
            shell(p, "strip", up((a + b) / 2, HIGH + 0.09, z), (b - a - 0.9, 0.09, 0.05), 0.04, 0.01)
    for s in (-1, 1):  # round the stair
        shell(p, "ceramic", up(0, HIGH + 0.08, s * 4.2), (P2 - P1 - 0.4, 6.2, 0.14), 0.34, 0.06)
    for x in (-2.86, 2.36):
        shell(p, "ceramic", up(x, HIGH + 0.08, 0), (0.72 if x < 0 else 1.6, 2.0, 0.14), 0.2, 0.06)
    loft(p, "ceramic", up(STAIR[0], HIGH + 0.02, 0), [(STAIR[1] + 0.14, STAIR[2] + 0.14, 0.42, 0.0), (STAIR[1] + 0.14, STAIR[2] + 0.14, 0.42, 0.80), (STAIR[1], STAIR[2], 0.35, 0.80), (STAIR[1], STAIR[2], 0.35, 0.0)], ends=False, loop=True, n=6)
    # The long walls, and the two ends.
    for a, b, n in ((X0, P1, 6), (P1, P2, 4), (P2, P3, 5), (P3, X1, 3)):
        lining(p, r, at((a + b) / 2, 0, -HALF), b - a - 0.3, HIGH, n)
        lining(p, r, at((a + b) / 2, 0, HALF, 180), b - a - 0.3, HIGH, n)
    lining(p, r, at(X0, 0, 0, 90), HALF * 2 - 0.1, HIGH, 7)
    lining(p, r, at(X1, 0, 0, -90), HALF * 2 - 0.1, HIGH, 7)
    across(p, r, P1, 2.0, 2.35), across(p, r, P2, 2.0, 2.35), across(p, r, P3, 1.5, 2.20)
    # In the stair's own bay, the doors to where they washed. Shut, and nothing behind them that a droid would want.
    for z, yaw in ((-HALF + 0.10, 0), (HALF - 0.10, 180)):
        for x in (-1.6, 1.6):
            q = at(x, 0, z, yaw)
            bezel(p, "ceramic", q @ at(0, 1.10, 0), (1.24, 2.26, 0.34), (0.96, 1.98, 0.22), 0.10, 0.04, n=6)
            shell(p, "stone", q @ at(0, 1.10, 0.03), (0.95, 1.97, 0.06), 0.21, 0.02)
            grab(p, q @ at(0.32, 1.10, 0.06, 0, 0, 90), 0.24, 0.04, 0.012, "bronze")
    wear_rims(p, 0.008, 0.012)
    return lean(p)


def stair():
    """Down from the roof: sixteen treads between two cheeks, a rail on either hand. It goes down toward +x."""
    p = Piece("HomeStair")
    x0, x1, top = -2.25, 2.15, ROOF - 0.10
    n = 16
    slope = math.degrees(math.atan2(top, x1 - x0))
    long = math.hypot(top, x1 - x0)
    for s in (-1, 1):
        shell(p, "ceramic", at((x0 + x1) / 2, top / 2 - 0.10, s * 0.70, 0, 0, -slope), (long + 0.1, 0.36, 0.07), 0.12, 0.025)
        rail = [(x0 + 0.35, top - 0.42, s * 0.70), (x0 + 0.35, top + 0.75, s * 0.70), (x0 + 0.85, top + 0.30, s * 0.70), (x1 - 0.35, 1.15, s * 0.70), (x1 - 0.02, 0.95, s * 0.70), (x1 - 0.02, 0.0, s * 0.70)]
        p.pipe("bronze", rail, 0.024, 0.16, 14)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, top * (1 - t)
        shell(p, "sole", up(x, y - 0.02, 0), (0.30, 1.34, 0.045), 0.04, 0.012)
        bar(p, "steel", at(x + 0.14, y, 0), (0.035, 0.035, 1.30), 0.012)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


# --- where they slept ------------------------------------------------------------------------------------------------------------------------

LONG, DEEP = 2.14, 0.94


def pillow(p, r, x, y):
    loft(p, "pad", up(x, y - 0.01, 0.0, r.uniform(-3, 3)), [(0.30, 0.52, 0.10, 0.0), (0.37, 0.60, 0.13, 0.035), (0.37, 0.60, 0.13, 0.075), (0.26, 0.46, 0.11, 0.115)], n=5)


def blanket(p, r, y, mat="cloth"):
    """Drawn tight and turned down at the head, as they were taught to. Nobody has lain in it since."""
    a, b = -LONG / 2 + 0.60, LONG / 2 - 0.10
    n, rows = 26, []
    line = [(-0.435, -0.135), (-0.440, -0.03), (-0.415, 0.012), (-0.30, 0.020), (-0.10, 0.024), (0.10, 0.024), (0.30, 0.020), (0.415, 0.012), (0.440, -0.03), (0.435, -0.135)]
    for i in range(n + 1):
        x = a + (b - a) * i / n
        tuck = 0.0 if i < n else -0.02
        rows.append([(x + 0.012 * math.sin(j * 2.1 + y * 9), y + h + tuck + 0.003 * math.sin(i * 1.3 + j * 0.9 + y * 5), z) for j, (z, h) in enumerate(line)])
    from mathutils import Vector
    grid = [[p.bm.verts.new(Vector(q)) for q in row] for row in rows]
    faces = [p.bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])) for i in range(n) for j in range(len(line) - 1)]
    p._finish(faces, mat, 0, "edge", smooth=True, sharp=70.0)
    shell(p, "paper", up(a - 0.02, y + 0.030, 0), (0.20, 0.90, 0.020), 0.03, 0.008)


def berth(p, r, y, made=True, colour="cloth"):
    """One bed: a pan with a lip, a mattress, and what goes on that."""
    shell(p, "ceramic", up(0, y - 0.13, 0), (LONG - 0.04, DEEP, 0.10), 0.08, 0.03)
    bar(p, "bronze", at(0, y - 0.08, DEEP / 2 - 0.01), (LONG - 0.12, 0.10, 0.035), 0.015)
    loft(p, "pad", up(0, y - 0.09, -0.01), [(LONG - 0.16, DEEP - 0.12, 0.08, 0.0), (LONG - 0.10, DEEP - 0.08, 0.10, 0.025), (LONG - 0.10, DEEP - 0.08, 0.10, 0.075), (LONG - 0.16, DEEP - 0.14, 0.08, 0.095)], n=5)
    pillow(p, r, -LONG / 2 + 0.30, y + 0.005)
    if made:
        blanket(p, r, y, colour)


def bunk(name, seed, colours=("cloth", "cloth"), made=(True, True)):
    """Two berths one over the other, open along the front: its back at z -0.47, its foot at 0."""
    p, r = Piece(name), random.Random(seed)
    for s in (-1, 1):
        shell(p, "ceramic", at(s * LONG / 2, 1.09, 0, 90), (DEEP + 0.02, 2.14, 0.055), 0.16, 0.025)
    shell(p, "ceramic", at(0, 1.14, -DEEP / 2 + 0.02), (LONG - 0.06, 1.98, 0.03), 0.05, 0.01)
    # Under the lower one, two drawers each, with the numbers worn off.
    shell(p, "stone", at(0, 0.18, -0.03), (LONG - 0.08, 0.30, DEEP - 0.14), 0.04, 0.02)
    for s in (-1, 1):
        shell(p, "ceramic", at(s * 0.50, 0.185, DEEP / 2 - 0.075), (0.96, 0.25, 0.03), 0.05, 0.012)
        grab(p, at(s * 0.50, 0.235, DEEP / 2 - 0.06), 0.20, 0.03, 0.009, "bronze")
    for k, y in enumerate((0.52, 1.60)):
        berth(p, r, y, made[k], colours[k])
        # A shelf at the head, a light to read by, and a rail with the curtain drawn back and tied.
        shell(p, "stone", up(-LONG / 2 + 0.16, y + 0.50, -DEEP / 2 + 0.14), (0.26, 0.20, 0.02), 0.03, 0.008)
        pod(p, "bronze", at(-LONG / 2 + 0.04, y + 0.36, 0.10, 90), (0.10, 0.06, 0.05), 0.025, 0.015, 0.0, 5, 4)
        top = y + 0.86 if k == 0 else y + 0.52
        p.pipe("steel", [(-LONG / 2 + 0.03, top, DEEP / 2 - 0.03), (LONG / 2 - 0.03, top, DEEP / 2 - 0.03)], 0.009, None, 8)
        folds = [(0.050 + 0.030 * math.cos(9 * t * math.tau / 54)) for t in range(54)]
        rows = []
        for h, wide in ((top - 0.01, 1.0), (top - 0.20, 1.05), (y + 0.34, 0.70), (y + 0.26, 0.52), (y + 0.18, 0.72), (y + 0.02, 1.05)):
            rows.append([(LONG / 2 - 0.13 + folds[t] * wide * 1.3 * math.cos(t * math.tau / 54), h, DEEP / 2 - 0.045 + folds[t] * wide * 0.62 * math.sin(t * math.tau / 54)) for t in range(54)])
        from parts import skin
        from mathutils import Vector
        skin(p, "cloth", [[Vector(q) for q in row] for row in rows], ends=False, smooth=True)
        p.pipe("paper", [(LONG / 2 - 0.13 + 0.058 * math.cos(t * math.tau / 16), y + 0.265, DEEP / 2 - 0.045 + 0.034 * math.sin(t * math.tau / 16)) for t in range(17)], 0.007, 0, 6)
    # Three rungs up to the top one.
    for y in (0.72, 1.00, 1.28):
        p.pipe("bronze", [(LONG / 2 - 0.44, y, DEEP / 2 - 0.02), (LONG / 2 - 0.44, y, DEEP / 2 + 0.05), (LONG / 2 - 0.20, y, DEEP / 2 + 0.05), (LONG / 2 - 0.20, y, DEEP / 2 - 0.02)], 0.011, 0.03, 8)
    for x in (LONG / 2 - 0.47, LONG / 2 - 0.17):
        bar(p, "ceramic", at(x, 1.0, DEEP / 2 - 0.02), (0.035, 0.94, 0.03), 0.012)
    wear_rims(p, 0.005, 0.006)
    return lean(p)


def spread():
    """The last blanket, laid: over the lower berth of the last bunk."""
    p, r = Piece("HomeSpread"), random.Random(3)
    blanket(p, r, 0.52)
    return lean(p)


def fold():
    """The same one in somebody's arms: folded in eight, square enough to bounce a coin on."""
    p = Piece("HomeFold")
    for k in range(4):
        pod(p, "cloth", up(0, 0.030 * k, 0, (-1) ** k * 0.6), (0.46, 0.36, 0.033), 0.035, 0.014, 0.004, 5, 4)
    shell(p, "paper", at(0, 0.075, 0.180), (0.10, 0.03, 0.004), 0.004, 0.001)
    return lean(p)


# --- where they ate --------------------------------------------------------------------------------------------------------------------------

def table():
    """Five metres of it, and a bench down each side, all on the same four feet."""
    p = Piece("HomeTable")
    shell(p, "stone", up(0, 0.72, 0), (5.0, 0.84, 0.055), 0.30, 0.02)
    shell(p, "bronze", up(0, 0.685, 0), (4.8, 0.66, 0.03), 0.22, 0.01)
    for x in (-1.75, 1.75):
        loft(p, "ceramic", up(x, 0, 0), [(0.62, 0.50, 0.12, 0.0), (0.58, 0.46, 0.12, 0.03), (0.22, 0.26, 0.09, 0.16), (0.18, 0.24, 0.08, 0.52), (0.42, 0.52, 0.12, 0.69)], n=6)
        for s in (-1, 1):
            loft(p, "ceramic", at(x, 0.10, s * 0.10, 0 if s > 0 else 180), [(0.20, 0.10, 0.03, 0.0), (0.15, 0.08, 0.03, 0.40), (0.16, 0.08, 0.03, 0.62)], n=4)
            loft(p, "ceramic", up(x, 0.06, s * 0.68), [(0.16, 0.14, 0.04, 0.0), (0.12, 0.12, 0.04, 0.18), (0.26, 0.24, 0.06, 0.34)], n=4)
        for q in ((-0.24, -0.18), (0.24, -0.18), (-0.24, 0.18), (0.24, 0.18)):
            bolt_head(p, at(x + q[0], 0.03, q[1]), 0.012, "bronze")
    for s in (-1, 1):
        shell(p, "ceramic", up(0, 0.42, s * 0.68), (4.7, 0.36, 0.05), 0.16, 0.02)
        for k in range(6):
            shell(p, "cloth", up(-1.95 + 0.78 * k, 0.455, s * 0.68), (0.72, 0.31, 0.035), 0.12, 0.016)
    for k in range(5):  # a rail down the middle to stop a plate, and the wells where cups sat
        x = -1.9 + 0.95 * k
        p.lathe("bronze", at(x, 0.748, 0.0), [(0.052, -0.004), (0.052, 0.004), (0.043, 0.004), (0.041, -0.010), (0, -0.010)], 28)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def pane():
    """The window in the floor. Two bars under the glass, a deep soft edge to sit on, a rail for a hand at either end. Its middle at 0, the deck at 0."""
    p = Piece("HomePane")
    w, d = PANE[2], PANE[3]
    bezel(p, "ceramic", up(0, -0.02, 0), (w + 0.62, d + 0.62, 0.76), (w - 0.06, d - 0.06, 0.47), 0.13, 0.05, n=7)
    shell(p, "glass", up(0, -0.035, 0), (w - 0.02, d - 0.02, 0.04), 0.49, 0)
    for x in (-w / 6, w / 6):
        loft(p, "steel", at(x, -0.17, -d / 2 + 0.01), [(0.07, 0.22, 0.02, 0.0), (0.07, 0.22, 0.02, d - 0.02)], n=3)
    for s in (-1, 1):
        p.pipe("bronze", [(s * (w / 2 + 0.20), 0.08, -0.9), (s * (w / 2 + 0.20), 0.62, -0.9), (s * (w / 2 + 0.20), 0.62, 0.9), (s * (w / 2 + 0.20), 0.08, 0.9)], 0.022, 0.18, 14)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def lamp():
    """The one that was left on. It is a lamp for working on hulls by, stood on its foot at the edge of the glass, bent over it, and pointed down
    and out. Somebody bound its foot to the rail with cord. Its foot at 0, its glass over +x 1.10."""
    p = Piece("HomeLamp")
    loft(p, "accent", up(0, 0, 0), [(0.56, 0.46, 0.12, 0.0), (0.56, 0.46, 0.12, 0.05), (0.44, 0.36, 0.11, 0.13), (0.38, 0.32, 0.10, 0.46), (0.30, 0.26, 0.09, 0.52)], n=6)
    louvres(p, at(0, 0.30, 0.158), 0.22, 0.10, 4)
    p.lathe("steel", up(0, 0.50, 0) @ at(0, 0, 0, 0, FACE), [(0.075, 0.0), (0.075, 0.05), (0.05, 0.08), (0, 0.08)], 28)
    p.pipe("steel", [(0, 0.52, 0), (0, 1.18, 0), (0.34, 1.62, 0), (0.94, 1.50, 0)], 0.026, 0.16, 16)
    p.lathe("bronze", at(0, 1.10, 0), [(0.026, -0.06), (0.042, -0.05), (0.042, 0.05), (0.026, 0.06)], 20)
    # The head: a deep dish, and what burns in it.
    head = at(1.06, 1.42, 0, 0, 0, -8)
    p.lathe("accent", head, [(0.0, 0.17), (0.075, 0.17), (0.10, 0.12), (0.135, 0.06), (0.255, -0.05), (0.275, -0.13), (0.262, -0.13), (0.24, -0.055), (0.11, 0.03), (0, 0.03)], 48)
    p.lathe("bulb", head, [(0.0, -0.075), (0.20, -0.075), (0.222, -0.06), (0.10, 0.02), (0, 0.02)], 40)
    for k in range(3):
        a = k * math.tau / 3
        p.pipe("steel", [tuple((head @ at(0.27 * math.cos(a), -0.125, 0.27 * math.sin(a))).to_translation()), tuple((head @ at(0.0, -0.165, 0.0)).to_translation())], 0.007, None, 8)
    p.pipe("rubber", [(0.10, 0.50, 0.05), (0.06, 1.0, 0.045), (0.05, 1.22, 0.05), (0.36, 1.66, 0.045), (0.86, 1.56, 0.04), (0.99, 1.56, 0.02)], 0.011, 0.12, 10)
    for q in range(5):  # cord
        p.pipe("paper", [(0.31 * math.cos(t), 0.17 + 0.018 * q + 0.01 * math.sin(3 * t), 0.26 * math.sin(t)) for t in [k * math.tau / 24 for k in range(25)]], 0.008, 0, 6)
    for x in (0.10, -0.10):  # where a line goes in
        pod(p, "shell_dark", at(x, 0.26, 0.15), (0.13, 0.13, 0.05), 0.04, 0.015, 0.0, 5, 4)
    wear_rims(p, 0.005, 0.006)
    return lean(p)


def plant():
    """What the mind gave them: a small plant of the sort that never goes out, taken out of the works and let into the wall here, where the pads were cut
    away for it. A squat ribbed cask lying on its side, half of it in the wall. Faces +z, its foot at 0, the wall at z -0.55."""
    p, r = Piece("HomePlant"), random.Random(9)
    y, wall = 0.62, -0.50
    # The place cut for it: a raw edge, dark behind, and the plate that was drilled down over the cut.
    p.box("shadow", at(0, 0.66, wall + 0.012), (1.60, 1.12, 0.02), 0)
    bezel(p, "frame", at(0, 0.66, wall), (1.92, 1.40, 0.16), (1.56, 1.06, 0.10), 0.09, 0.025, n=4)
    for x in (-0.86, -0.30, 0.30, 0.86):
        for q in (0.05, 1.27):
            bolt_head(p, at(x, q, wall + 0.088), 0.022)
    # The cask: a warm core in a ring of fins, a domed end either way.
    turn = at(0, y, -0.20, 0, 0, 90)
    p.lathe("ceramic", turn, [(0, -0.66), (0.14, -0.655), (0.27, -0.62), (0.335, -0.55), (0.345, -0.48), (0.345, 0.48), (0.335, 0.55), (0.27, 0.62), (0.14, 0.655), (0, 0.66)], 56)
    for k in range(11):
        x = -0.45 + 0.09 * k
        p.lathe("motor", turn @ at(0, x, 0), [(0.34, -0.014), (0.425, -0.010), (0.432, 0.0), (0.425, 0.010), (0.34, 0.014)], 56)
    for s in (-1, 1):
        p.lathe("steel", turn @ at(0, s * 0.53, 0), [(0.335, -0.030), (0.455, -0.030), (0.465, 0.0), (0.455, 0.030), (0.335, 0.030)], 56)
        # What it lies in: a cast foot each end, bolted to a deck that was never drilled for it.
        loft(p, "frame", up(s * 0.53, 0.0, -0.18), [(0.24, 0.78, 0.05, 0.0), (0.22, 0.74, 0.05, 0.05), (0.13, 0.58, 0.05, 0.12), (0.12, 0.62, 0.05, 0.34)], n=4)
        for z in (-0.46, 0.13):
            bolt_head(p, at(s * 0.53, 0.052, z, 0, -90), 0.024)
        p.pipe("steel", [(s * 0.53, y + 0.44, -0.27), (s * 0.53, y + 0.55, -0.27), (s * 0.53, y + 0.55, -0.13), (s * 0.53, y + 0.44, -0.13)], 0.020, 0.05, 12)
    # A plate over the top of the fins, where hands were warmed on it. It is worn through to the metal.
    loft(p, "steel", up(-0.02, y + 0.428, -0.20), [(0.62, 0.30, 0.07, 0.0), (0.62, 0.30, 0.07, 0.014), (0.59, 0.27, 0.06, 0.024)], n=5)
    # On the front, where lines go in: a box that was made for this by hand, its lid not quite square.
    pod(p, "shell_dark", at(0, 0.60, 0.30, 0, 0, 1.2), (0.46, 0.30, 0.13), 0.04, 0.02, 0.0, 5, 4)
    bar(p, "frame", at(0, 0.60, 0.24), (0.30, 0.20, 0.10), 0.03)
    screws(p, at(0, 0.60, 0.432, 0, 0, 1.2), [(-0.19, 0.11), (0.19, 0.11), (-0.19, -0.11), (0.19, -0.11)], 0.008)
    p.pipe("rubber", [(-0.23, 0.56, 0.36), (-0.33, 0.50, 0.36), (-0.36, 0.30, 0.20), (-0.36, 0.20, -0.20), (-0.36, 0.16, wall + 0.02)], 0.020, 0.07, 12)
    wear_rims(p, 0.005, 0.006)
    return lean(p)


def stall():
    """Where the droid of the house stood when nobody wanted it: a soft back, two plates for its feet, an arm that fed it. It backs on a wall and faces +z."""
    p = Piece("HomeStall")
    shell(p, "bronze", at(0, 1.05, 0.02), (1.16, 2.0, 0.05), 0.24, 0.02)
    bezel(p, "ceramic", at(0, 1.05, 0.02), (1.26, 2.10, 0.30), (0.96, 1.80, 0.20), 0.17, 0.05, n=7)
    for y in (0.72, 1.14, 1.50):
        pod(p, "pad", at(0, y, 0.04), (0.60, 0.34 if y < 1.4 else 0.24, 0.09), 0.10, 0.045, 0.0, 6, 5)
    shell(p, "sole", up(0, 0.022, 0.50), (1.20, 0.98, 0.044), 0.12, 0.015)
    for x in (-0.24, 0.24):
        for z in (0.24, 0.72):
            shell(p, "steel", up(x, 0.05, z), (0.24, 0.22, 0.016), 0.06, 0.006)
    # The arm that comes round to it.
    pod(p, "frame", at(0.53, 1.06, 0.12), (0.12, 0.20, 0.12), 0.04, 0.025, 0.0, 5, 4)
    p.pipe("steel", [(0.53, 1.06, 0.22), (0.53, 1.06, 0.40), (0.30, 1.02, 0.52)], 0.020, 0.09, 12)
    for x in (0.26, 0.05):
        pod(p, "shell_dark", at(x - 0.70, 0.72, 0.15), (0.14, 0.14, 0.09), 0.04, 0.015, 0.0, 5, 4)
    wear_rims(p, 0.005, 0.006)
    return lean(p)


# --- the lock --------------------------------------------------------------------------------------------------------------------------------

def nail():
    """What the board hung on. Its head at 0, and the wall behind it."""
    p = Piece("HomeNail")
    p.cyl("steel", at(0, 0, -0.03, 0, FACE), 0.006, 0.07, 10, 0.001)
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, 0.008), (0.012, 0.006), (0.014, 0.0), (0, 0.0)], 14)
    return lean(p)


def hooks():
    """Two rows of ten, on a board as long as the wall. There was a coat on every one. Faces +z; its middle at 0, the deck at 0."""
    p = Piece("HomeHooks")
    for y in (1.36, 1.80):
        shell(p, "bronze", at(0, y, 0.0), (3.9, 0.13, 0.035), 0.05, 0.012)
        for k in range(10):
            x = -1.755 + 0.39 * k
            p.pipe("steel", [(x, y + 0.02, 0.015), (x, y - 0.01, 0.075), (x, y - 0.065, 0.080), (x, y - 0.070, 0.115), (x, y - 0.025, 0.130)], 0.0075, 0.022, 10)
            shell(p, "paper", at(x, y - 0.115, 0.002), (0.12, 0.05, 0.004), 0.01, 0.001)
    # And under them a rack for sixty boots, with no boots in it.
    for y in (0.16, 0.42):
        for z in (0.06, 0.24):
            p.pipe("steel", [(-1.9, y + (0.05 if z < 0.1 else 0.0), z), (1.9, y + (0.05 if z < 0.1 else 0.0), z)], 0.011, None, 10)
    for x in (-1.9, -0.63, 0.63, 1.9):
        shell(p, "ceramic", at(x, 0.28, 0.14, 90), (0.32, 0.56, 0.035), 0.07, 0.012)
    wear_rims(p, 0.004, 0.004)
    return lean(p)


def leaf():
    """The door to it. It goes aside along +z into the wall. Drawn shut, its middle at the way's own, its foot at 0; what is read of it faces -x."""
    p = Piece("HomeLeaf")
    shell(p, "stone", at(0, 1.13, 0, 90), (1.72, 2.30, 0.09), 0.36, 0.03)
    for s in (-1, 1):
        shell(p, "ceramic", at(s * 0.05, 1.22, 0, 90 * s), (1.10, 1.30, 0.03), 0.24, 0.012)
        shell(p, "bronze", at(s * 0.05, 0.28, 0, 90 * s), (1.30, 0.28, 0.02), 0.06, 0.008)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def palm():
    """What opens it: a plate with the shape of a droid's hand pressed in it, worn bright. It was never meant for people."""
    p = Piece("HomePalm")
    pod(p, "ceramic", at(), (0.30, 0.38, 0.05), 0.07, 0.02, 0.0, 6, 5)
    shell(p, "steel", at(0, -0.01, 0.050), (0.20, 0.26, 0.004), 0.05, 0.001)
    for x, h in ((-0.055, 0.105), (0.0, 0.125), (0.055, 0.105)):
        shell(p, "shadow", at(x, 0.02 + h / 2 - 0.04, 0.053), (0.036, h, 0.003), 0.017, 0.001)
    shell(p, "shadow", at(0, -0.065, 0.053), (0.13, 0.10, 0.003), 0.04, 0.001)
    return lean(p)


def board():
    """What hung over the last hooks: a locker door, off its hinges, painted on the back. Faces +z, its middle at 0."""
    p = Piece("Board")
    shell(p, "stone", at(), (1.06, 0.74, 0.022), 0.05, 0.007)
    for s in (-1, 1):
        shell(p, "steel", at(-0.50, s * 0.24, 0.0), (0.10, 0.09, 0.030), 0.015, 0.006)
        p.lathe("shadow", at(s * 0.42, 0.33, 0.0115, 0, FACE), [(0.012, 0.0), (0.012, 0.001), (0, 0.001)], 16)
    p.pipe("paper", [(-0.42, 0.33, 0.004), (-0.42, 0.40, -0.004), (0.0, 0.47, -0.006), (0.42, 0.40, -0.004), (0.42, 0.33, 0.004)], 0.006, 0.02, 8)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def counter():
    """The end of the galley, as solid as the one in the commons was that it was built from. What is seen of it is berths.py's."""
    up_ = -90
    p = Piece("HomeCounter")
    wide = 3.9
    p.box("bronze", at(0, 0.05, -0.05), (wide - 0.2, 0.10, 0.50), 0.01)
    p.slab("ceramic", at(0, 0.47, 0, 0, up_), rounded(wide, 0.66, 0.12, 6), 0.76, 0.05)
    bowl = moved(rounded(0.62, 0.38, 0.16, 7), -0.9, -0.02)
    moulded(p, "stone", at(0, 0.875, 0, 0, up_), rounded(wide + 0.05, 0.72, 0.14, 7), 0.05, [bowl], 0.02)
    rows = [[Vector((-0.9 + x, y, 0.02 + z)) for x, z in rounded(0.62 * k, 0.38 * k, 0.16 * k, 7)] for k, y in ((1.0, 0.89), (0.97, 0.80), (0.88, 0.735), (0.5, 0.725), (0.06, 0.72))]
    lofted(p, "steel", rows, True, (-0.9, 60, 0))
    p.lathe("steel", at(-0.9, 0.90, -0.27), [(0.04, 0.0), (0.04, 0.02), (0.022, 0.035)], 18)
    p.pipe("steel", [(-0.9, 0.90, -0.27), (-0.9, 1.22, -0.27), (-0.9, 1.22, -0.06), (-0.9, 1.13, -0.06)], 0.018, 0.09, 16)
    for k in range(4):
        x = (k - 1.5) * 0.93
        hatch(p, "ceramic", at(x, 0.46, 0.331), 0.86, 0.62, 0.09, 0.012, 0.028, None, False)
        grab(p, at(x, 0.70, 0.358), 0.26, 0.035, 0.010, "bronze")
    for x, r, h in ((0.45, 0.041, 0.09), (0.57, 0.041, 0.09), (0.95, 0.09, 0.22)):  # left where they stood
        p.lathe("cloth" if h < 0.1 else "ceramic", at(x, 0.90, -0.12 + r), [(0, 0.004), (r * 0.8, 0.0), (r, h * 0.3), (r * 0.92, h), (r * 0.82, h), (r * 0.8, h * 0.3), (0, h * 0.2)], 22)
    p.done()


if __name__ == "__main__":
    start(soft=0.05, grid=2.4, near=1.4)
    outer()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.02, 0.6, 0.4
    head()
    shapes.SOFT, shapes.GRID, shapes.NEAR, shapes.MOST = 0.03, 0.5, 0.7, 64  # finer than the shade reaches, or one dark corner makes a triangle
    deck()
    shapes.MOST = 16
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.015, 0.6, 0.4
    stair(), bunk("HomeBunk", 1), bunk("HomeBunkB", 2, ("cloth", "pad")), bunk("HomeBunkLast", 3, made=(False, True)), spread(), fold(), table(), pane(), lamp(), plant(), stall(), hooks(), leaf(), palm(), nail(), board()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.045, 0.5, 0.9  # as the commons is drawn
    counter()
    export(sys.argv[sys.argv.index("--") + 1])
