"""The run let into the deck of Mill Hall 4: two steel rails, a slot beside each, and what a hundred years put into the slots. Part of decks.py's set.

WHAT IT IS FOR: a sled (sled.py) hangs cold over two rows of magnet stones, which lie shut in under the plate between these rails, where nothing can chip
them. One that has gone warm sits down on its four shoes, 0.60 m to either side of the middle, and is drawn home on them: so the rails, and so they are
bright. The slot is for the lip on a shoe's inner edge, that keeps it on the line. The steel is flat bar on edge, stitched to the plate along its outer
side, six metres to a length, with a finger's gap for a warm day and a fishplate across the gap, down in the slot.

FIXED: the line itself, run.py. HEAD, SLOT: kit/skin_deck.gdshader leaves the deck out over them, whatever is laid there. Four pieces, for the deck is mirrored a quarter at a time: SPLITS, as mill/mill_run.gd puts them.
"""
import math
import random

import numpy as np
from mathutils import Vector

import heaps
from fit import Raw
from parts import FACE, rounded, pierced, shell, soften
from shapes import at
from run import HEAD, LENGTH, SLOT, on_run  # HEAD, SLOT: a rail's and its slot's sides, off the middle

DEEP, PROUD = 0.044, 0.0022
SPLITS = (0.0, 3.0, 27.0, 51.0, LENGTH)  # every 24 m of the hall, as the deck's layers change
BAR, GAP = 6.0, 0.008
NAMES = [f"Track{k}" for k in range(4)]


def spot(s, d, y):
    x, z, t = on_run(s)
    return Vector((x + d * math.cos(t), y, z - d * math.sin(t)))


def here(s, d, y=0.0):
    x, z, t = on_run(s)
    v = spot(s, d, y)
    return at(v.x, v.y, v.z, math.degrees(t))


def along(p, mat, rows, up, smooth=True):
    """A sheet through rows of places, each face turned the way `up` says of its middle."""
    vs = [[p.bm.verts.new(v) for v in row] for row in rows]
    slot = p._slot(mat)
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a) - 1):
            f = p.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
            f.material_index, f.smooth = slot, smooth
            p.inward.append((f, f.calc_center_median() + up))


def steps(a, b, long_):
    n = max(1, math.ceil((b - a) / long_))
    return [a + (b - a) * k / n for k in range(n + 1)]


def joints(side):
    out, s = [], 2.1 if side < 0 else 4.4
    while s < LENGTH - 0.6:
        out.append(s)
        s += BAR
    return out


def rail(p, side, a, b, ends):
    """One bar from `a` to `b`. `ends`: which of its two ends are an end, and not only where the next piece takes it on. An end is battered down a hair."""
    line = steps(a, b, 0.6)
    if ends[0]:
        line[1:1] = [a + 0.030, a + 0.10]
    if ends[1]:
        line[-1:-1] = [b - 0.10, b - 0.030]
    i, o, r = HEAD[0], HEAD[1], 0.004
    top = [(i, -DEEP), (i, PROUD - r), (i + 0.0012, PROUD - 0.0012), (i + r, PROUD), (o - r, PROUD), (o - 0.0012, PROUD - 0.0012), (o, PROUD - r), (o, -0.006)]
    rows = []
    for s in line:
        low = max(0.0014 * (1 - (s - a) / 0.05) if ends[0] else 0, 0.0014 * (1 - (b - s) / 0.05) if ends[1] else 0, 0)
        rows.append([spot(s, side * d, y - (low if y > -0.01 else 0)) for d, y in top])
    vs, slot = [[p.bm.verts.new(v) for v in row] for row in rows], p._slot("dk_rail")
    for m, n in zip(vs, vs[1:]):
        for k in range(len(top) - 1):
            f = p.bm.faces.new((m[k], m[k + 1], n[k + 1], n[k]))
            f.material_index, f.smooth = slot, k in (1, 2, 4, 5)
            c = f.calc_center_median()
            p.inward.append((f, c + (Vector((0, 1, 0)) if 0 < k < 6 else (spot(line[0], side * (i - 1 if k == 0 else o + 1), 0) - spot(line[0], side * i, 0)))))
    for row, yes, way in ((vs[0], ends[0], -1), (vs[-1], ends[1], 1)):
        if yes:
            f = p.bm.faces.new(row)
            f.material_index = slot
            s = a if way < 0 else b
            p.inward.append((f, f.calc_center_median() + spot(s + way * 0.1, side * 0.6, 0) - spot(s, side * 0.6, 0)))


def silt(side, s, u):
    """How high the slot is full at `s`, `u` of the way from the plate to the rail. Scraped to its steel here and there, by a shoe or by somebody."""
    n = lambda cell, k: float(heaps.noise(s + side * 31.0, u * 0.045, cell, k))  # noqa: E731
    full = -0.0215 + 0.0110 * n(1.7, 3) + 0.0055 * n(0.31, 5) + 0.0024 * n(0.055, 9)
    full += 0.0050 * (2 * u - 1) ** 2 * (0.6 + 0.4 * n(0.5, 7))  # more in the corners
    bare = min(max((n(2.9, 11) - 0.38) / 0.10, 0), 1)
    return min(full * (1 - bare) + (-DEEP - 0.002) * bare, -0.005)


def slot_(p, side, a, b):
    lip = Vector((0, 0, 0))
    for m, n in zip(steps(a, b, 4.0), steps(a, b, 4.0)[1:]):
        line = steps(m, n, 0.6)
        # The plate's own thickness, cut with a flame and dressed, then the angle under it.
        inner = SLOT[0]
        rows = [[spot(s, side * (inner + d), y) for d, y in ((-0.001, 0.0), (0.0008, -0.0014), (0.0008, -0.0125), (0.0035, -0.0128), (0.0035, -DEEP))] for s in line]
        for k in range(4):
            c = spot(m, side * (inner + 1), 0) - spot(m, side * inner, 0)
            along(p, "dk_rail", [row[k:k + 2] for row in rows], c + (Vector((0, 1, 0)) if k in (0, 2) else lip), False)
        along(p, "dk_rail", [[spot(s, side * d, -DEEP) for d in (inner + 0.0035, HEAD[0])] for s in line], Vector((0, 1, 0)), False)
        fine = steps(m, n, 0.05)
        along(p, "dk_silt", [[spot(s, side * (inner + 0.002 + (HEAD[0] - inner - 0.002) * u), silt(side, s, u)) for u in (0.0, 0.18, 0.40, 0.62, 0.83, 1.0)] for s in fine], Vector((0, 1, 0)))


def fish(p, side, s, q):
    """What holds two lengths in line: a bar against the rail's foot with four bolts through both, and a pad of the deck's own plate outside them."""
    d = HEAD[0] - 0.0065
    w = here(s, side * d)
    p.box("dk_rail", w @ at(0, -0.0225, 0), (0.012, 0.027, 0.44), 0.0015)
    for k in (-0.17, -0.07, 0.07, 0.17):
        if q.random() < 0.08:
            continue  # one short
        p.lathe("dk_bolt", w @ at(-side * 0.006, -0.0225, k, 0, 0, side * 90), [(0.0125, -0.001), (0.0125, 0.0015), (0.0100, 0.0020), (0.0100, 0.0085), (0.0082, 0.0100), (0, 0.0100)], 6)
    x = here(s, side * (HEAD[1] + 0.046)) @ at(0, 0.0032, 0) @ at(pitch=-FACE)
    pierced(p, "dk_plate", x, rounded(0.080, 0.36, 0.012, 3), [], 0.0072, 0.0014)
    for k in (-0.13, 0.13):
        p.lathe("dk_bolt", x @ at(0, k, 0.0032, 0, FACE, 0), [(0.0115, 0), (0.0115, 0.0026), (0.0092, 0.0036), (0, 0.0036)], 6)


def stitch(p, side, s, q):
    from decks import bead_
    n = 5
    pts = []
    for k in range(n):
        v = spot(s + (k / (n - 1) - 0.5) * q.uniform(0.12, 0.19), side * (HEAD[1] + 0.0035), 0)
        pts.append((v.x, v.z))
    bead_(p, pts, 0.0062, 0.0030, q)


def litter(p, side, a, b, q):
    from decks import stone
    s = a
    while True:
        s += q.expovariate(1 / 0.55)
        if s > b - 0.03:
            return
        u = q.uniform(0.25, 0.75)
        d, y = SLOT[0] + (HEAD[0] - SLOT[0]) * u, silt(side, s, u)
        k = q.random()
        if k < 0.72:
            r = 0.005 + 0.011 * q.random() ** 2
            stone(p, "dk_stone", spot(s, side * d, y + r * 0.25), r, q)
        elif k < 0.86:  # a bolt that somebody looked for
            w = here(s, side * d, y + 0.006) @ at(0, 0, 0, q.uniform(-25, 25), 90 + q.uniform(-12, 12), 0)
            p.lathe("dk_bolt", w, [(0, -0.030), (0.0105, -0.030), (0.0105, -0.0225), (0.0058, -0.0225), (0.0058, 0.024), (0.0048, 0.026), (0, 0.026)], 6)
        else:
            w = here(s, side * d, y + 0.003) @ at(0, 0, 0, 0, q.uniform(-20, 70), q.uniform(-20, 20))
            p.lathe("dk_bolt", w, [(0.0055, -0.001), (0.0120, -0.001), (0.0120, 0.001), (0.0055, 0.001), (0.0055, -0.001)], 12)


def stop(p, s, way):
    """Where the run begins and where it ends: a low block, bruised."""
    x, z, t = on_run(s)
    p.slab("dk_lid", at(x, 0.0, z, math.degrees(t) + 90 * way), soften([(-0.12, 0), (0.16, 0), (0.10, 0.20), (0.02, 0.30), (-0.12, 0.30)], 0.03), 1.10, 0.02)
    shell(p, "rubber", at(x, 0.20, z + way * 0.10, 0 if way > 0 else 180, -14), (0.84, 0.13, 0.05), 0.05, 0.015)


def track():
    for name, a, b in zip(NAMES, SPLITS, SPLITS[1:]):
        p, q = Raw(name), random.Random(name)
        for side in (-1, 1):
            cuts = [s for s in joints(side) if a < s < b]
            s = a
            for c in [*cuts, b]:
                last = c == b
                rail(p, side, s if s == a else s + GAP / 2, c if last else c - GAP / 2, (s != a or a == 0.0, not last or b == LENGTH))
                s = c
            for c in cuts:
                fish(p, side, c, q)
            slot_(p, side, a, b)
            litter(p, side, a, b, q)
            s = a + 0.12
            while s < b - 0.1:
                if min((abs(s - c) for c in cuts), default=9) > 0.30:
                    stitch(p, side, s, q)
                s += q.uniform(0.36, 0.44)
        if a == 0.0:
            stop(p, -0.12, 1)
        if b == LENGTH:
            stop(p, LENGTH + 0.10, -1)
        p.done()
