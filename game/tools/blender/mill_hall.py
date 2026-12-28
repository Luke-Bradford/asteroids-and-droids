"""The mill hall, in pieces the game puts together.

blender --background --factory-startup --python tools/blender/mill_hall.py -- <out.glb>
"""
import math
import os
import random
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, noise  # noqa: E402
from parts import (FACE, bend, broken, bumper, clamp, eye, grab, handrail, hatch, hoop, hose, lofted, moved, octagon, onto,  # noqa: E402
                   moulded, rounded, shell, soften, bolt_head, sunk, up, vent)
import shapes  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

BAY = 8.0
UP = -90  # pitch that lays a flat shape down, its face to the sky
# Half the hall's outline, from the floor up the wall, over the shoulder to the crown.
OUTER = [(20.0, 0.0), (20.0, 19.0), (12.0, 30.0), (0.0, 32.5)]
rnd = random.Random(7)


def inset(line, d):
    """The outline moved in by d, for a half profile that starts upright and ends flat."""
    out = []
    for k, (x, y) in enumerate(line):
        ns = []
        for a, b in ((k - 1, k), (k, k + 1)):
            if a >= 0 and b < len(line):
                dx, dy = line[b][0] - line[a][0], line[b][1] - line[a][1]
                n = math.hypot(dx, dy)
                ns.append((-dy / n, dx / n))
        nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns)
        s = d / (nx * ns[0][0] + ny * ns[0][1])
        out.append((x + nx * s, y + ny * s))
    out[-1] = (0.0, out[-1][1])
    return out


# --- small things the big ones share ---------------------------------------------------------

def cut_plate(p, mat, where, w, h, d, c=0.22, bevel=0.04):
    """A plate with its corners cut off. Nothing aboard is a plain rectangle: corners crack."""
    p.slab(mat, where, octagon(w, h, c, min(0.07, c * 0.4)), d, min(bevel, d * 0.42))


def flange(p, a, b, r, mat="steel"):
    """A pipe joint at a, facing along to b: two heavy collars and the seam between them, drawn up by domed nuts."""
    a, b = Vector(a), Vector(b)
    w = aim(a, a + (b - a).normalized() * 0.02)
    t = min(0.10, 0.05 + r * 0.12)
    p.lathe(mat, w, [(r * 0.98, -t), (r * 1.32, -t * 0.85), (r * 1.36, -t * 0.2), (r * 1.22, -t * 0.08), (r * 1.22, t * 0.08), (r * 1.36, t * 0.2), (r * 1.32, t * 0.85), (r * 0.98, t)], 15)
    for k in range(6):
        bolt_head(p, w @ at(0, t * 0.84, 0, k * 60) @ at(r * 1.17, 0, 0), max(0.011, min(0.03, r * 0.085)), "steel", 7)


def valve(p, where, r=0.2, mat="motor"):
    """A gate worked by magnets inside the pipe: a sealed block standing along y, with a folded pull for the day the power is off.
    Nothing on it is red: these are the hall's, not ours to move."""
    p.lathe("motor", where, [(0, -0.05), (r * 0.8, -0.05), (r * 0.86, 0.0), (r * 0.8, 0.07), (r * 0.62, 0.10), (0, 0.10)], 20)
    p.slab(mat, where @ at(0, 0.17, 0, 0, -FACE), octagon(r * 1.75, r * 1.45, r * 0.38, r * 0.10), 0.17, 0.02)
    p.box("shadow", where @ at(0, 0.257, 0), (r * 1.15, 0.004, r * 0.62), 0)
    p.pipe("steel", [where @ Vector(q) for q in ((-r * 0.42, 0.24, r * 0.16), (-r * 0.42, 0.285, -r * 0.10), (r * 0.42, 0.285, -r * 0.10), (r * 0.42, 0.24, r * 0.16))], max(0.010, r * 0.065), 0.03, 10)


def sleeve(p, where, r, mat="frame"):
    """Where a pipe goes through a floor or a wall: a thick collar round it, `where`'s y pointing out along the pipe."""
    p.lathe(mat, where, [(r + 0.15, -0.06), (r + 0.15, 0.05), (r + 0.11, 0.10), (r + 0.05, 0.12), (r + 0.03, 0.17), (r * 0.98, 0.18)], 22)
    for k in range(6):
        bolt_head(p, where @ at(0, 0.05, 0, k * 60 + 30) @ at(r + 0.115, 0, 0), 0.018, "steel", 7)


def in_wall(p, x, y, r):
    """The same, on the skin of a wall bay."""
    sleeve(p, at(x, y, -0.02, 0, FACE), r)


def dial(p, where, r=0.12):
    """A cold sight, up `where`'s y: a dark eye of thick glass in a deep collar. What frost there was has left its line."""
    p.lathe("frame", where, [(0, 0), (r, 0), (r * 1.08, r * 0.2), (r * 1.08, r * 0.5), (r * 0.98, r * 0.62), (r * 0.80, r * 0.56), (r * 0.76, r * 0.30), (0, r * 0.30)], 24)
    p.lathe("liner_dark", where, [(r * 0.76, r * 0.33), (r * 0.5, r * 0.38), (0, r * 0.40)], 24)
    line = [(r * 0.72 * math.cos(a), r * 0.72 * math.sin(a)) for a in [math.radians(200 + 14 * k) for k in range(11)]]
    p.slab("bone", where @ at(0, r * 0.385, 0, 0, -FACE), line, r * 0.03, 0)


def trunk(p, a, b, sag, n, r=0.05, mats=("rubber", "rubber", "frame")):
    """A few fat cables side by side from a to b, held at both ends in one cast saddle."""
    a, b = Vector(a), Vector(b)
    side = (b - a).cross(Vector((0, 1, 0))).normalized() * r * 2.3
    for k in range(n):
        o = side * (k - (n - 1) / 2)
        pts = [a.lerp(b, t) + o - Vector((0, sag * 4 * t * (1 - t) * (0.85 + 0.12 * k), 0)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        p.pipe(mats[k % len(mats)], pts, r, 0.2, 14)
    for q in (a, b):
        w = aim(q, q + (b - a).normalized() * 0.01)
        p.box("frame", w, (r * 2.7, 0.12, r * 2.3 * n + 0.10) if abs((b - a).normalized().x) > 0.7 else (r * 2.3 * n + 0.10, 0.12, r * 2.7), 0.03)


def tread(p, where, w, d, mat="deck"):
    """Solid floor plate, its top at y 0. Its grips are the size of a fingertip, so they are in the scan and not in the shape. No holes:
    what falls through a grating falls on whoever is under it, and here everything that falls is ore dust."""
    p.slab(mat, where @ at(0, -0.03, 0, 0, UP), rounded(w, d, 0.012, 2), 0.06, 0.005)


def seal(p, x, z, w, d, y=-0.012):
    """Black rubber laid between plates that meet, a little below their tops, so that nothing goes down between them."""
    p.box("rubber", at(x, y - 0.02, z), (w, 0.04, d), 0)


def number_plate(p, where, w, h):
    """A pale plate for a stencil, facing +z."""
    p.slab("frame", where @ at(0, 0, 0.02), octagon(w + 0.16, h + 0.16, 0.2, 0.06), 0.06, 0.02)
    p.slab("liner", where @ at(0, 0, 0.055), octagon(w, h, 0.15, 0.05), 0.04, 0.015)
    sunk(p, where @ at(0, 0, 0.075), [(sx * (w / 2 - 0.11), sy * (h / 2 - 0.11)) for sx in (-1, 1) for sy in (-1, 1)], 0.022)


# --- the hull --------------------------------------------------------------------------------

def frame():
    """A hull ring frame: a deep web with rolled holes to lighten it, and a heavy cap down its inner edge."""
    p = Piece("Frame")
    inner = inset(OUTER, 1.5)
    for s in (-1, 1):
        # The web goes in three lengths, so no outline crosses itself.
        for k in range(3):
            a, b, c, d = OUTER[k], OUTER[k + 1], inner[k + 1], inner[k]
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            holes = []
            for i in range(int((n - 1.6) / 2.4)):
                t = (1.7 + i * 2.4) / n
                holes.append((s * ((a[0] + d[0]) / 2 * (1 - t) + (b[0] + c[0]) / 2 * t), (a[1] + d[1]) / 2 * (1 - t) + (b[1] + c[1]) / 2 * t, 0.46))
            p.slab("frame", at(), [(s * q[0], q[1]) for q in (a, b, c, d)], 0.16, 0.02, holes)
            for q in holes:
                p.lathe("frame", at(q[0], q[1], 0, 0, FACE), [(0.61, -0.07), (0.54, -0.15), (0.45, -0.12), (0.45, 0.12), (0.54, 0.15), (0.61, 0.07)], 15)
            x0, y0 = inner[k]
            x1, y1 = inner[k + 1]
            m = math.hypot(x1 - x0, y1 - y0)
            turn = math.degrees(math.atan2(y1 - y0, s * (x1 - x0)))
            p.box("frame", at(s * (x0 + x1) / 2, (y0 + y1) / 2, 0, 0, 0, turn), (m + 0.16, 0.20, 0.66), 0.06)
            # Pressed covers along the cap, with a gap at each joint. Flat side toward the hall.
            cap = at(s * (x0 + x1) / 2, (y0 + y1) / 2, 0, 0, 0, turn) @ at(0, 0.10 if s > 0 else -0.10, 0, 0, UP if s > 0 else FACE)
            count = max(2, round(m / 2.7))
            for i in range(count):
                shell(p, "frame", cap @ at((i + 0.5) * m / count - m / 2, 0, 0.02), (m / count - 0.10, 0.44, 0.07), 0.10, 0.025)
            if k:  # heavy splice blocks where one length meets the next
                p.box("frame", at(s * x0, y0 - 0.02, 0, 0, 0, turn - s * 16), (1.3, 0.34, 0.78), 0.08)
        # The foot: a cast shoe bolted to the deck.
        p.slab("frame", at(s * 19.1, 0, 0), soften([(s * 1.3, 0), (-s * 1.15, 0), (-s * 1.15, 0.26), (-s * 0.75, 0.42), (-s * 0.62, 1.3), (s * 1.3, 1.3)], 0.12), 0.86, 0.07)
        p.box("steel", at(s * 19.2, 0.07, 0), (2.6, 0.14, 1.22), 0.05)
        for u in (-1.12, -0.5):
            for v in (-0.50, 0.50):
                bolt_head(p, at(s * (19.2 + u), 0.13, v), 0.055)
    return p.done()


def wall_plate(p, r, where, w, h, mat, kind=None, deep=0.18):
    """One plate of the ship's skin, facing +z with its back on `where`: thick, eight-sided, and pressed with something to do."""
    kind = kind or r.choice(("field", "field", "ribs", "plain", "hatch", "vent" if w > 1.2 and h > 1.0 else "field"))
    cut = min(w, h) * r.uniform(0.13, 0.20)
    cut_plate(p, mat, where @ at(0, 0, deep / 2), w, h, deep, cut, 0.045)
    top = where @ at(0, 0, deep)
    if kind == "field":
        cut_plate(p, mat, top @ at(0, 0, 0.015), w - 0.42, h - 0.42, 0.09, cut * 0.8, 0.032)
        sunk(p, top, [(sx * (w / 2 - 0.13), y) for sx in (-1, 1) for y in ((-h / 2 + cut + 0.1, h / 2 - cut - 0.1) if h > 1.3 else (0,))], 0.03)
    elif kind == "ribs":
        n = max(2, int(h / 0.42))
        for k in range(n):
            p.box(mat, top @ at(0, h * ((k + 0.5) / n - 0.5) * 0.80, 0.0), (w - 0.5, h / n * 0.46, 0.13), 0.05)
    elif kind == "hatch":
        ww, hh = min(1.15, w - 0.4), min(1.3, h - 0.4)
        shell(p, "shadow", top @ at(0, 0, 0.002), (ww + 0.05, hh + 0.05, 0.02), 0.17, 0)
        shell(p, "liner_dark" if mat == "liner" else "liner", top @ at(0, 0, 0.025), (ww, hh, 0.06), 0.15, 0.022)
        grab(p, top @ at(0, hh * 0.24, 0.055), 0.34, 0.075, 0.018)
        sunk(p, top @ at(0, 0, 0.055), [(sx * (ww / 2 - 0.12), sy * (hh / 2 - 0.12)) for sx in (-1, 1) for sy in (-1, 1)], 0.022)
    elif kind == "vent":
        vent(p, top, min(1.5, w - 0.4), min(1.0, h - 0.36), 4 if h > 1.3 else 3)
    if kind != "field" and w > 1.0:
        sunk(p, top, [(sx * (w / 2 - 0.12), sy * (h / 2 - cut - 0.06)) for sx in (-1, 1) for sy in (-1, 1)], 0.026)


def service_bay(p, where, w, h, what):
    """A bay let into the wall, facing +z: a thick rolled surround, a dark box behind, and the works in it."""
    moulded(p, "motor", where @ at(0, 0, 0.20), octagon(w, h, 0.22, 0.09), 0.40, [octagon(w - 0.34, h - 0.34, 0.16, 0.08)], 0.05)
    p.box("shadow", where @ at(0, 0, 0.03), (w - 0.2, h - 0.2, 0.04), 0)
    a, b, q = (w - 0.34) / 2, (h - 0.34) / 2, where @ at(0, 0, 0.05)
    if what == "breakers":
        n = int(a * 2 / 0.24)
        for y in (b * 0.42, -b * 0.42):
            shell(p, "liner_dark", q @ at(0, y, 0.05), (a * 2 - 0.16, b * 0.74, 0.10), 0.05, 0.02)
            for k in range(n):
                x = (k + 0.5) * (a * 2 - 0.24) / n - a + 0.12
                p.box("frame", q @ at(x, y, 0.13), (0.15, b * 0.5, 0.10), 0.02)
                p.box("rubber", q @ at(x, y + (b * 0.1 if (k * 7) % 3 else -b * 0.1), 0.20), (0.07, 0.10, 0.08), 0.02)
    elif what == "hoses":
        shell(p, "motor", q @ at(-a * 0.45, -b * 0.35, 0.10), (a * 0.72, b * 0.9, 0.20), 0.07, 0.03)
        for k in range(3):
            x = -a * 0.70 + k * a * 0.25
            hose(p, [q @ Vector((x, -b * 0.35, 0.20)), q @ Vector((x, -b * 0.35, 0.30)), q @ Vector((x, b * 0.40 - k * 0.08, 0.30)), q @ Vector((a * 0.75, b * 0.40 - k * 0.13, 0.22)), q @ Vector((a * 1.02, b * 0.40 - k * 0.13, 0.22))], 0.036, ("rubber", "frame", "rubber")[k], False, "steel", 0.16)
        dial(p, q @ at(a * 0.5, -b * 0.45, 0.04, 0, FACE), 0.13)
    else:
        for k, x in enumerate((-a * 0.55, 0.0, a * 0.55)):  # three bottles standing in cups
            p.lathe(("pipe", "liner", "motor")[k], q @ at(x, -b * 0.82, 0.16), [(0, 0), (0.13, 0), (0.145, 0.04), (0.145, b * 1.15), (0.11, b * 1.3), (0.05, b * 1.38), (0.05, b * 1.5), (0, b * 1.5)], 18)
            p.lathe("rubber", q @ at(x, -b * 0.82, 0.16), [(0.147, b * 0.3), (0.165, b * 0.34), (0.165, b * 0.44), (0.147, b * 0.48)], 18)
        p.box("steel", q @ at(0, b * 0.18, 0.27), (a * 1.9, 0.12, 0.05), 0.02)


def vessel(p, x, z, y0, y1, r, mat, seed):
    """A pressure vessel on a skirt: a dark core in two painted shells, banded, with a manway and a gauge on its shoulder."""
    h = y1 - y0
    c = at(x, y0, z)
    p.lathe("shadow", c, [(r * 0.90, r * 0.3), (r * 0.965, r * 0.5), (r * 0.965, h - r * 0.5), (r * 0.8, h - r * 0.2)], 32)

    def dome(top):
        pts = [(r * math.cos(a), math.sin(a) * r * 0.52) for a in [k * math.pi / 2 / 6 for k in range(7)]]
        return [(u, h - r * 0.52 + v) for u, v in pts] if top else [(u, r * 0.52 - v) for u, v in reversed(pts)]
    mid = h * 0.50
    p.lathe(mat, c, dome(False) + [(r, mid - 0.06), (r * 0.965, mid - 0.03)], 34)
    p.lathe(mat, c, [(r * 0.965, mid + 0.03), (r, mid + 0.06)] + dome(True), 34)
    p.lathe("frame", at(x, 0, z), [(r * 1.18, 0), (r * 1.18, 0.10), (r * 1.10, 0.16), (r * 1.0, 0.2), (r * 1.0, y0 + r * 0.36), (r * 1.07, y0 + r * 0.42), (r * 1.07, y0 + r * 0.58), (r * 0.98, y0 + r * 0.64)], 34)
    for k in range(6):
        bolt_head(p, at(x, 0.10, z, 30 + k * 60) @ at(r * 1.12, 0, 0), 0.034, "steel", 8)
    for t in (0.30, 0.70):
        clamp(p, at(x, y0 + h * t, z, -62), r, 0.15, "steel")
    # The manway: a thick lid on dogs, with a bar to haul on.
    w = at(x, y0 + h * 0.5, z + r - 0.05, 0, FACE)
    p.lathe("steel", w, [(0.40, 0.0), (0.40, 0.09), (0.37, 0.13), (0.33, 0.13), (0.32, 0.09)], 22)
    p.lathe(mat, w, [(0.315, 0.06), (0.315, 0.14), (0.28, 0.18), (0.12, 0.20), (0, 0.20)], 22)
    for k in range(6):
        p.box("steel", w @ at(0, 0.15, 0, k * 60 + 30) @ at(0.34, 0, 0), (0.13, 0.06, 0.09), 0.018)
    grab(p, at(x, y0 + h * 0.5, z + r + 0.15), 0.26, 0.07, 0.018)
    dial(p, at(x + r * 0.50, y0 + h * 0.76, z + r * 0.86, 30, FACE), 0.12)
    p.pipe("pipe", [(x, y1 - 0.05, z), (x, y1 + 0.5, z), (x, y1 + 0.5, -0.1)], 0.15, 0.32, 24)
    in_wall(p, x, y1 + 0.5, 0.15)
    p.lathe("frame", at(x, y1, z), [(0.34, -0.10), (0.34, 0.0), (0.28, 0.05), (0.16, 0.05)], 20)
    flange(p, (x, y1 + 0.14, z), (x, y1 + 1, z), 0.15)
    for s in (-1, 1):
        eye(p, at(x + s * r * 0.62, y1 - r * 0.22, z, 0, 0, -s * 34), 0.07)


def mirrored(p):
    """The whole piece turned left for right. Its faces are set outward again when it is done."""
    for v in p.bm.verts:
        v.co.x = -v.co.x
    p.inward = [(f, Vector((-q.x, q.y, q.z))) for f, q in p.inward]


def wall_lower(name, seed, other=False):
    """A bay of side wall to eight metres. Three kinds: vessels, a pipe manifold, an air plant. other: the same plant
    the other way about, on a wall plated differently."""
    r = random.Random(seed)
    p = Piece(name)
    kind = seed % 3
    p.box("shadow", at(0, 4.0, -0.38), (BAY, 8.0, 0.1), 0)
    # Behind it all the ship's own skin, in rows, no two alike; a service bay takes some places.
    bays = {0: {(3, 1): "bottles"}, 1: {(1, 0): "breakers", (3, 1): "hoses"}, 2: {(1, 2): "bottles", (0, 1): "breakers"}}[kind]
    rows = ((2.35, 3), (1.35, 3), (2.25, 2), (1.55, 3))
    if other:
        bays = {0: {(3, 0): "hoses", (3, 2): "breakers"}, 1: {(2, 1): "bottles"}, 2: {(3, 0): "breakers", (0, 2): "hoses"}}[kind]
        rows = ((1.55, 3), (2.25, 2), (2.35, 3), (1.35, 4))
    y = 0.16
    for j, (h, n) in enumerate(rows):
        w = (BAY - 0.70) / n
        for k in range(n):
            q = at(-3.65 + (k + 0.5) * w, y + h / 2, -0.33 + r.choice((0.0, 0.0, 0.05)))
            if (j, k) in bays:
                service_bay(p, q, w - 0.07, h - 0.07, bays[(j, k)])
            else:
                wall_plate(p, r, q, w - 0.07, h - 0.07, r.choice(("liner", "liner", "liner", "liner_dark", "liner_dark")), None, r.choice((0.16, 0.20, 0.26)))
        y += h + 0.05
    if kind == 0:
        for k, (x, d, top) in enumerate(((-2.45, 0.96, 5.7), (0.05, 0.96, 5.1), (2.5, 0.90, 5.9)) if not other else ((-2.45, 0.90, 4.6), (0.05, 0.96, 6.0), (2.5, 0.96, 5.2))):
            vessel(p, x, 0.92, 0.9, top, d, (("liner", "motor", "pipe") if not other else ("pipe", "liner", "liner_dark"))[k], seed + k)
        # One header feeds all three. It comes out of the wall at one end and goes down through the deck at the other.
        p.pipe("pipe", [(-3.60, 0.50, -0.1), (-3.60, 0.50, 2.05), (3.60, 0.50, 2.05), (3.60, 0.0, 2.05)], 0.15, 0.34, 24)
        in_wall(p, -3.60, 0.50, 0.15)
        sleeve(p, at(3.60, 0, 2.05), 0.15)
        for x in (-2.45, 0.05, 2.5):
            hose(p, [(x - 0.3, 0.55, 2.05), (x - 0.3, 0.98, 2.05), (x - 0.12, 1.15, 1.72)], 0.055, "rubber", False, "steel", 0.22)
            valve(p, at(x + 0.38, 0.60, 2.05), 0.15)
            flange(p, (x + 0.72, 0.50, 2.05), (x + 2, 0.50, 2.05), 0.15)
        for x in (-1.2, 1.3):
            p.slab("frame", at(x, 0, 2.05, 90), soften([(-0.24, 0), (0.24, 0), (0.18, 0.60), (-0.18, 0.60)], 0.07), 0.20, 0.03)
    elif kind == 1:
        # The manifold: fat risers out of the deck. Some feed the main overhead, the rest turn into the wall.
        lot = ((-3.10, 0.17, "pipe", 5.3, None), (-2.40, 0.24, "liner", 3.0, -1.75), (-1.55, 0.13, "motor", 4.9, None), (-0.85, 0.24, "pipe", 3.2, 0.0), (0.05, 0.15, "steel", 5.5, None),
               (0.85, 0.26, "liner", 3.4, 1.75), (1.75, 0.13, "motor", 5.0, None), (2.45, 0.20, "pipe", 5.5, None), (3.20, 0.14, "steel", 4.7, None))
        for k, (x, d, mat, turn, go) in enumerate(lot):
            z = 0.36 + d
            if go is None:
                p.pipe(mat, [(x, 0.0, z), (x, turn, z), (x, turn, -0.1)], d, d * 2.6, 24)
                in_wall(p, x, turn, d)
            else:  # across, out and up into the belly of the main
                p.pipe(mat, [(x, 0.0, z), (x, turn, z), (go, turn + 0.7, z + 0.2), (go, 5.4, 1.2), (go, 6.7, 1.2)], d, d * 3.4, 24)
                p.lathe("frame", at(go, 6.9, 1.2), [(d, -0.70), (d + 0.10, -0.68), (d + 0.12, -0.52), (d + 0.12, -0.38), (d, -0.30)], 24)
            sleeve(p, at(x, 0, z), d)
            flange(p, (x, 0.62, z), (x, 2, z), d)
            if d > 0.16:
                p.lathe(mat, at(x, 1.36, z), [(d, -0.34), (d * 1.35, -0.24), (d * 1.42, 0), (d * 1.35, 0.24), (d, 0.34)], 24)
                valve(p, at(x, 1.36, z + d * 1.25, 0, FACE), d * 1.0 + 0.05, ("liner_dark", "steel", "frame")[k % 3])
            elif k % 2 == 0:
                dial(p, at(x, 1.75, z + d, 0, FACE), 0.12)
        p.box("frame", at(0, 2.45, 0.16), (BAY - 0.7, 0.28, 0.24), 0.05)
        for x, d, *_rest in lot:
            p.box("frame", at(x, 2.45, 0.30), (d * 1.5, 0.20, 0.24), 0.03)
            clamp(p, at(x, 2.45, 0.36 + d), d, 0.15, "steel")
        p.pipe("liner", [(-3.25, 6.9, -0.1), (-3.25, 6.9, 1.2), (3.25, 6.9, 1.2), (3.25, 6.9, -0.1)], 0.42, 0.75, 34)
        for x in (-3.25, 3.25):
            in_wall(p, x, 6.9, 0.42)
        for x in (-2.3, 0.9):
            flange(p, (x, 6.9, 1.2), (x + 1, 6.9, 1.2), 0.42, "frame")
        for x in (-1.0, 2.4):
            p.slab("frame", at(x, 6.9, 0, 90), soften([(0.4, -0.75), (-0.5, -0.62), (-1.62, -0.30), (-1.62, 0.0), (-1.2, -0.02), (0.4, 0.2)], 0.12), 0.22, 0.04)
            clamp(p, at(x, 6.9, 1.2, 0, 0, 90), 0.42, 0.24, "steel")
    else:
        # The air plant: a great fan in a deep rolled shroud, with its duct curving away overhead.
        c = at(-1.3, 3.0, 0.1, 0, FACE)
        p.lathe("frame", c, [(1.56, -0.3), (2.0, -0.3), (2.04, 0.18), (2.0, 0.46), (1.88, 0.62), (1.72, 0.62), (1.60, 0.50), (1.56, 0.2), (1.56, -0.3)], 40)
        p.lathe("steel", c, [(1.99, 0.28), (2.09, 0.31), (2.09, 0.42), (1.98, 0.45)], 40)
        for k in range(12):
            bolt_head(p, c @ at(0, 0.60, 0, k * 30 + 15) @ at(1.80, 0, 0), 0.045)
        p.lathe("motor", c, [(0, 0.60), (0.16, 0.58), (0.30, 0.50), (0.40, 0.34), (0.42, 0.0), (0, 0.0)], 28)
        for k in range(7):  # broad blades, curved like a scoop

            def blade():
                p.slab("steel", at(), soften([(-0.62, -0.20), (0.60, -0.36), (0.66, 0.22), (0.30, 0.36), (-0.62, 0.18)], 0.12), 0.05, 0.018)
            q = c @ at(0, 0.14, 0, k * 360 / 7) @ at(0.92, 0, 0, 0, -58)
            bend(p, blade, lambda v, q=q: q @ Vector((v.x, v.y, v.z - 0.35 * v.y * v.y - 0.10 * v.x * v.y)), 0.3)
        for k in range(3):
            p.box("frame", c @ at(0, 0.47, 0, k * 60 + 10), (3.24, 0.09, 0.13), 0.035)
        for k in (0.72, 1.16):
            p.lathe("frame", c, [(k - 0.055, 0.45), (k - 0.03, 0.40), (k + 0.03, 0.40), (k + 0.055, 0.45), (k + 0.03, 0.51), (k - 0.03, 0.51), (k - 0.055, 0.45)], 30)
        p.lathe("frame", c, [(0, 0.40), (0.24, 0.40), (0.30, 0.46), (0.24, 0.56), (0, 0.58)], 24)
        for x in (-2.6, 0.0):
            p.slab("frame", at(x, 0, 0.12), soften([(-0.45, 0), (0.45, 0), (0.30, 1.5), (-0.30, 1.5)], 0.12), 0.74, 0.06)
        p.pipe("liner", [(2.4, 0.4, 0.75), (2.4, 6.0, 0.85), (-3.0, 6.5, 1.3), (-3.0, 6.5, -0.1)], 0.60, 1.4, 34)
        in_wall(p, -3.0, 6.5, 0.60)
        for y in (0.9, 4.1):
            flange(p, (2.4, y, 0.75), (2.4, y + 1, 0.75), 0.60, "frame")
        for k in range(7):  # a flexible length, between the joints
            p.lathe("rubber", at(2.4, 2.10 + k * 0.16, 0.75), [(0.60, -0.08), (0.66, -0.03), (0.66, 0.03), (0.60, 0.08)], 30)
        p.box("frame", at(2.4, 0.22, 0.75), (1.66, 0.44, 1.5), 0.10)
        # Its starter cabinet.
        shell(p, "motor", at(0.98, 1.45, 0.24), (0.80, 1.66, 0.56), 0.12, 0.05)
        hatch(p, "motor", at(0.98, 1.16, 0.52), 0.60, 0.80, 0.07, 0.012, 0.03, "bar", False)
        shell(p, "shadow", at(0.98, 1.88, 0.522), (0.62, 0.50, 0.012), 0.06, 0)
        for k in range(2):
            dial(p, at(0.84 + k * 0.29, 1.92, 0.525, 0, FACE), 0.105)
    trunk(p, (-3.9, 7.50, 0.42), (0.0, 7.50, 0.42), r.uniform(0.10, 0.22), 3)
    trunk(p, (0.0, 7.50, 0.42), (3.9, 7.50, 0.42), r.uniform(0.10, 0.22), 3)
    for x in (-3.88, 3.88):
        p.box("frame", at(x, 4.0, -0.14), (0.30, 8.0, 0.36), 0.05)
    p.box("frame", at(0, 7.95, 0.0), (BAY, 0.30, 0.62), 0.06)
    if other:
        mirrored(p)
    return p.done()


def wall_upper(name, seed, other=False):
    """From eight metres to the shoulder: thick plate in rows, and ducts that swell and turn. other: as in wall_lower."""
    r = random.Random(seed)
    p = Piece(name)
    p.box("shadow", at(0, 13.6, -0.42), (BAY, 11.2, 0.1), 0)
    y = 8.2
    for h, n in ((2.1, 3), (2.9, 2), (1.5, 3), (2.4, 2), (1.8, 3)) if not other else ((2.9, 3), (1.8, 2), (2.4, 3), (2.1, 3), (1.5, 2)):
        w = (BAY - 0.7) / n
        for k in range(n):
            wall_plate(p, r, at(-3.65 + (k + 0.5) * w, y + h / 2, -0.36 + r.choice((0.0, 0.0, 0.06))), w - 0.08, h - 0.08, r.choice(("liner_dark", "liner_dark", "liner")), None, r.choice((0.18, 0.24)))
        y += h + 0.06
    if seed % 3 == 0:  # an accumulator lying in saddles, wrapped in pipe
        w = at(0, 12.6, 0.85, 0, 0, 90)
        p.lathe("liner", w, [(0, -2.95), (0.30, -2.92), (0.58, -2.76), (0.78, -2.46), (0.84, -2.1), (0.84, -0.06), (0.80, -0.03), (0.80, 0.03), (0.84, 0.06), (0.84, 2.1), (0.78, 2.46), (0.58, 2.76), (0.30, 2.92), (0, 2.95)], 32)
        for x in (-1.7, 1.7):
            clamp(p, at(x, 12.6, 0.85, 0, 0, 90) @ at(0, 0, 0, -50), 0.84, 0.26, "steel")
            p.slab("frame", at(x, 11.4, 0, 90), soften([(0.4, -0.5), (-0.4, -0.35), (-1.6, 0.55), (-1.6, 1.0), (-1.0, 0.62), (-0.5, 0.80), (0.4, 1.4)], 0.14), 0.34, 0.05)
        hatch(p, "liner", at(0, 12.6, 1.68), 0.7, 0.5, 0.10, 0.012, 0.03, "bar")
        for s in (-1, 1):
            p.lathe("frame", at(s * 2.86, 12.6, 0.85, 0, 0, -90 * s), [(0.40, -0.02), (0.40, 0.08), (0.34, 0.14), (0.22, 0.14)], 22)
        # In at one end, out at the other, both through the wall.
        for s, y in ((1, 16.6), (-1, 9.2)):
            p.pipe("pipe", [(s * 2.8, 12.6, 0.85), (s * 3.42, 12.6, 0.85), (s * 3.42, y, 0.55), (s * 3.42, y, -0.2)], 0.22, 0.5, 24)
            in_wall(p, s * 3.42, y, 0.22)
            flange(p, (s * 3.42, (12.6 + y) / 2, 0.70), (s * 3.42, y, 0.55), 0.22)
    else:  # the trunk duct, dipping one way in one bay and back in the next
        ya, yb = (14.8, 12.2) if seed % 3 == 1 else (12.2, 14.8)
        p.pipe("liner", [(-3.0, ya, -0.2), (-3.0, ya, 1.15), (-1.0, ya, 1.15), (1.0, yb, 1.15), (3.0, yb, 1.15), (3.0, yb, -0.2)], 0.75, 1.05, 36)
        for q in ((-3.0, ya), (3.0, yb)):
            in_wall(p, q[0], q[1], 0.75)
            p.slab("frame", at(q[0] * 0.60, q[1], 0.22, 90), soften([(0.4, -1.35), (-0.3, -1.25), (-1.5, -0.80), (-1.5, -0.55), (-0.9, -0.66), (0.0, -0.2), (0.4, 0.4)], 0.16), 0.26, 0.05)
        slope = aim((-1.0, ya, 1.15), (1.0, yb, 1.15))
        for k in range(7):
            p.lathe("rubber", slope @ at(0, -0.48 + k * 0.16, 0), [(0.75, -0.08), (0.81, -0.03), (0.81, 0.03), (0.75, 0.08)], 30)
        if seed % 3 == 2:
            for k in range(3):
                x, y, u = -2.9 + k * 0.42, 9.2 + k * 0.42, 2.9 - k * 0.42
                p.pipe(("pipe", "motor", "pipe")[k], [(x, 7.95, 0.12), (x, y, 0.12), (u, y, 0.12), (u, y, -0.3)], 0.12, 0.40, 20)
                p.lathe("frame", at(x, 8.08, 0.12), [(0.21, 0), (0.21, 0.07), (0.16, 0.11), (0.12, 0.11)], 18)
                sleeve(p, at(u, y, -0.04, 0, FACE), 0.12)
    trunk(p, (-3.9, 18.0, 0.3), (3.9, 18.0, 0.3), r.uniform(0.3, 0.6), 3, 0.07)
    for x in (-3.88, 3.88):
        p.box("frame", at(x, 13.6, -0.16), (0.30, 11.2, 0.36), 0.05)
    if other:
        mirrored(p)
    return p.done()


def shoulder_window():
    """The sloped bay over the wall: two armoured slots, deep set, so light falls in beams."""
    p = Piece("ShoulderWindow")
    n = math.hypot(8.0, 11.0)
    # Local: x along the hall, y up the slope, z in toward the hall. One casting, its openings rolled.
    y0, y1, high = n * 0.28, n * 0.72, n * 0.40
    holes = [moved(rounded(1.9, high, 0.42, 5), x, y - n / 2) for x in (-1.68, 1.68) for y in (y0, y1)]
    moulded(p, "frame", at(0, n / 2, -0.08), [(-4.0, -n / 2 - 0.3), (4.0, -n / 2 - 0.3), (4.0, n / 2 + 0.3), (-4.0, n / 2 + 0.3)], 0.70, holes, 0.11)
    for x in (-1.68, 1.68):
        for y in (y0, y1):
            p.box("glass", at(x, y, -0.2), (1.94, high + 0.04, 0.04), 0)
    for x in (-3.35, 0.0, 3.35):
        for k in range(3):
            q = at(x, n * (k + 0.5) / 3, 0.27)
            cut_plate(p, "liner_dark", q @ at(0, 0, 0.06), 0.94 if x == 0 else 0.90, n / 3 - 0.20, 0.13, 0.20, 0.04)
            sunk(p, q @ at(0, 0, 0.125), [(0, s * (n / 6 - 0.34)) for s in (-1, 1)], 0.045)
    for y in (0.35, n / 2, n - 0.35):
        for x in (-1.68, 1.68):
            p.box("frame", at(x, y, 0.28), (2.1, 0.42, 0.22), 0.09)
    return p.done()


def shoulder_solid():
    p = Piece("ShoulderSolid")
    n = math.hypot(8.0, 11.0)
    r = random.Random(3)
    p.box("shadow", at(0, n / 2, -0.35), (BAY + 0.2, n + 0.6, 0.2), 0)
    for k in range(4):
        for x in (-2.0, 2.0):
            wall_plate(p, r, at(x, n * (k + 0.5) / 4, -0.22), 3.86, n / 4 - 0.08, "liner_dark", ("ribs", "field", "plain", "field")[(k + (x > 0)) % 4], 0.20)
    for x, d, mat, y0, y1 in ((-1.0, 0.20, "pipe", 0.8, n - 1.0), (-0.45, 0.12, "motor", 1.5, n - 1.7)):  # out of the plate and back into it
        p.pipe(mat, [(x, y0, -0.2), (x, y0, 0.40), (x, y1, 0.40), (x, y1, -0.2)], d, d * 2.4, 22)
        for y in (y0, y1):
            sleeve(p, at(x, y, 0.05, 0, FACE), d)
    for y in (2.2, 6.8, 11.4):
        p.box("frame", at(-0.75, y, 0.18), (1.2, 0.34, 0.30), 0.07)
        clamp(p, at(-1.0, y, 0.40), 0.20, 0.2, "steel")
    return p.done()


def crown():
    """The roof between frames: broad plate, deep longitudinals and a lamp rail."""
    p = Piece("Crown")
    for s in (-1, 1):
        w = at(s * 6.0, 31.35, 0, 0, 0, -s * math.degrees(math.atan2(2.5, 12.0)))
        p.box("shadow", w @ at(0, 0.2, 0), (12.6, 0.2, BAY + 0.1), 0)
        for k in range(4):
            x = -4.75 + k * 3.1
            for z in (-2.0, 2.0):
                p.slab("liner_dark", w @ at(x, 0.02, z, 0, FACE), octagon(2.72, 3.84, 0.4, 0.1), 0.20, 0.05)
                p.slab("liner_dark", w @ at(x, -0.09, z, 0, FACE), octagon(2.0, 3.1, 0.34, 0.1), 0.12, 0.05)
            p.box("frame", w @ at(x + 1.55, -0.16, 0), (0.30, 0.56, BAY), 0.07)
        p.box("frame", w @ at(-2.0, -0.62, 0), (0.80, 0.20, BAY), 0.06)
        p.pipe("pipe", [(s * 9.0, 29.9, -4), (s * 9.0, 29.9, 4)], 0.30, 0, 24)
        flange(p, (s * 9.0, 29.9, 0), (s * 9.0, 29.9, 1), 0.30, "frame")
    p.box("frame", at(0, 31.8, 0), (1.1, 0.9, BAY), 0.12)
    return p.done()


# --- the deck --------------------------------------------------------------------------------

def deck(name, seed):
    """Eight metres of deck: one skin, welded tight. Ore dust gets into every gap there is, wears what turns, shorts what carries current
    and burns when it is fine enough; so a floor in a place like this has none. Plates meet at a weld ground nearly flush. Whatever
    has to lift sits down on a gasket, proud of the floor. Dust is hosed and drawn to a gutter along each wall, under solid covers.
    What runs the length of the hall is the same in every one; how the plates are cut, and what stands on them, is not."""
    p, r = Piece(name), random.Random(seed)
    p.box("shadow", at(0, -0.4, 0), (42, 0.2, BAY + 0.1), 0)
    p.box("deck", at(0, -0.05, 0), (41.0, 0.10, BAY), 0)
    for s in (-1, 1):  # the skin turns up at the ship's side in a round corner: nothing to sweep out of
        p.slab("deck", at(s * 20.5, 0, 0), [(-s * 0.42, -0.02), (-s * 0.30, 0.012), (-s * 0.19, 0.045), (-s * 0.09, 0.115), (-s * 0.03, 0.22), (0, 0.36), (0, 0.70), (s * 0.25, 0.70), (s * 0.25, -0.02)][::s], BAY, 0)

    def weld(x0, z0, x1, z1):
        """A bead laid by hand and ground back: low, soft-edged, never quite the same width."""
        n = max(2, round(max(abs(x1 - x0), abs(z1 - z0)) / 0.5))
        p.pipe("steel", [(x0 + (x1 - x0) * t / n + r.uniform(-0.004, 0.004), -0.0155, z0 + (z1 - z0) * t / n + r.uniform(-0.004, 0.004)) for t in range(n + 1)], 0.0215, None, 8)

    def standing(x, z, w, d, kind):
        """What stands on a plate: a way down, a doubler where the floor was wearing thin, or a repair."""
        q = at(x, 0, z, 0, UP)
        if kind == "round":  # a way down, screwed tight on a gasket: a domed lid, and three lugs to turn it by
            a = min(w, d) * 0.27
            p.lathe("frame", at(x, 0, z), [(a + 0.15, -0.01), (a + 0.145, 0.010), (a + 0.12, 0.018), (a + 0.012, 0.018), (a + 0.012, -0.01)], 40)
            p.lathe("rubber", at(x, 0, z), [(a + 0.014, 0.013), (a - 0.012, 0.013)], 40)
            p.lathe("steel", at(x, 0, z), [(a, 0.0), (a - 0.004, 0.020), (a - 0.03, 0.028), (a * 0.6, 0.036), (0, 0.038)], 40)
            for k in range(3):
                shell(p, "frame", q @ at(0, 0, 0.034, 0, 0, k * 120 + 20) @ at(a * 0.70, 0, 0), (0.15, 0.06, 0.036), 0.02, 0.010)
        elif kind == "worn":  # a doubler: a second skin welded on where everything is dragged
            a, b = w - r.uniform(0.5, 0.9), d - r.uniform(0.6, 1.2)
            p.slab("deck", q @ at(0, 0, 0.002), octagon(a, b, 0.22, 0.05), 0.026, 0.010)
        elif kind == "patch":  # a plate laid over a hole, a little crooked, with a fat weld all round it
            a, b, turn = r.uniform(0.7, max(0.8, min(1.7, w - 0.8))), r.uniform(0.6, max(0.7, min(1.5, d - 0.9))), r.uniform(-9, 9)
            o = q @ at(r.uniform(-0.2, 0.2), r.uniform(-0.3, 0.3), 0.002, 0, 0, turn)
            line = octagon(a, b, r.uniform(0.10, 0.24), 0.04)
            p.slab(r.choice(("frame", "steel", "oxide")), o, line, 0.026, 0.006)
            ring = [o @ Vector((x_, y_, 0.004)) for x_, y_ in line]
            p.pipe("steel", ring + ring[:1], 0.013, None, 6)
        elif kind == "lid":  # a lid over a pump or a valve: lifted by two eyes, held by eight fat screws
            a, b = min(1.5, w - 0.7), min(1.3, d - 0.9)
            shell(p, "rubber", q @ at(0, 0, 0.002), (a + 0.03, b + 0.03, 0.020), 0.13, 0)
            shell(p, "liner_dark", q @ at(0, 0, 0.014), (a, b, 0.036), 0.12, 0.010)
            shell(p, "frame", q @ at(0, 0, 0.032), (a * 0.62, 0.20, 0.014), 0.05, 0.006)
            sunk(p, q @ at(0, 0, 0.031), [(sx * (a / 2 - 0.10), sy * (b / 2 - 0.10)) for sx in (-1, 0, 1) for sy in (-1, 1)] + [(sx * (a / 2 - 0.10), 0) for sx in (-1, 1)], 0.028)
    cuts = ((4.0, 4.0), (2.6, 5.4), (5.2, 2.8), (8.0,), (3.4, 4.6))
    for x, w, use in ((-17.2, 5.6, True), (-11.6, 2.8, True), (-8.6, 3.2, False), (-3.4, 7.2, True), (4.9, 7.6, True), (10.6, 3.8, True), (17.4, 5.2, True)):
        z = -BAY / 2
        weld(x - w / 2, -BAY / 2, x - w / 2, BAY / 2)
        for d in r.choice(cuts):
            if z > -BAY / 2 + 0.1:
                weld(x - w / 2, z, x + w / 2, z)
            if use and r.random() < 0.55:
                u = max(0.0, w / 2 - 1.5)
                standing(x + r.uniform(-u, u) * 0.7, z + d / 2, min(w, 3.4), d, r.choice(("round", "worn", "worn", "patch", "patch", "lid")))
            z += d
    # The gutters: a dark channel under solid covers, each on its gasket and lapped over the next, with two eyes to lift it by.
    for x, w in ((-13.75, 1.5), (13.7, 1.6)):
        for s in (-1, 1):
            p.box("rubber", at(x + s * (w / 2 - 0.02), 0.002, 0), (0.05, 0.012, BAY), 0)
        for k in range(4):
            q = at(x, 0.004, k * 2 - 3, 0, UP)
            shell(p, "steel", q, (w - 0.07, 1.975, 0.028), 0.03, 0.008)
            shell(p, "rubber", q @ at(0, -1.0, -0.002), (w - 0.07, 0.05, 0.016), 0.01, 0)
            for s in (-1, 1):
                shell(p, "frame", q @ at(0, s * 0.72, 0.012), (0.46, 0.13, 0.014), 0.05, 0.005)
                sunk(p, q @ at(0, s * 0.72, 0.0185), [(-0.16, 0), (0.16, 0)], 0.022)
    # The cable way down the middle: lids that lift, butted on rubber.
    p.box("rubber", at(0.6, 0.0, 0), (0.80, 0.012, BAY), 0)
    for k in range(5):
        q = at(0.6, 0.004, k * 1.6 - 3.2, 0, UP)
        shell(p, "liner_dark", q, (0.74, 1.575, 0.032), 0.05, 0.010)
        shell(p, "liner_dark", q @ at(0, 0, 0.017), (0.44, 0.90, 0.014), 0.10, 0.006)
    # Two lines of paint to walk between. Paint has a thickness: laid level with the plate it would fight it for the light.
    for x in (-7.6, 11.4):
        for k in range(2):
            shell(p, "line", at(x, 0.001, k * 4 - 2, 0, UP), (0.20, 3.55, 0.006), 0.08, 0)
    return p.done()


# --- ore -------------------------------------------------------------------------------------

def rock(p, where, size, seed, fine):
    """One piece of broken ore: flat faces where it split, edges knocked soft, and grain at three sizes. fine: 1 small to 3 big."""
    q = random.Random(seed)
    planes = []
    for k in range(q.randint(8, 12)):
        a, h = q.uniform(0, math.tau), q.uniform(-1, 1)
        s = math.sqrt(1 - h * h)
        planes.append((Vector((s * math.cos(a), h, s * math.sin(a))), q.uniform(0.62, 1.0)))
    planes += [(Vector(v), q.uniform(0.75, 1.1)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    stretch = Vector((q.uniform(0.85, 1.25), q.uniform(0.60, 0.9), q.uniform(0.8, 1.05)))
    new = bmesh.ops.create_icosphere(p.bm, subdivisions=fine + 1, radius=1.0)["verts"]
    o, hard = Vector((seed * 3.7, seed * 1.3, 0)), 16 if fine > 2 else 11
    for v in new:
        d = v.co.normalized()
        # The nearest of all the splits decides, blended where two meet: that is the softened edge.
        r = sum(max(0.0, d.dot(n) / h) ** hard for n, h in planes) ** (-1.0 / hard)
        r = min(r, 1.28) * (1 + 0.10 * noise.noise(d * 1.7 + o) + (0.05 * noise.noise(d * 4.5 + o) + (0.025 * noise.noise(d * 11 + o) if fine > 2 else 0) if fine > 1 else 0))
        v.co = where @ Vector((d.x * stretch.x, d.y * stretch.y, d.z * stretch.z)).lerp(Vector(), 1 - r * size)
    slot = p._slot("ore")
    for f in {f for v in new for f in v.link_faces}:
        f.material_index, f.smooth = slot, True


def ore():
    """What the hall was for, and what is left of it: heaps, spills and drifts of dust."""

    def mound(name, wx, wz, high, lots, seed, n=44, ridge=0.0):
        """A poured heap: straight slopes, gullies, fines on top and the big lumps rolled to the foot. ridge: how far its spine wanders."""
        r = random.Random(seed)
        p = Piece(name)

        def bare(x, z):
            z += ridge * math.sin(x / wx * 2.4 + seed)
            a = math.atan2(z / wz, x / wx)
            e = math.hypot(x / wx, z / wz) * (1 + 0.16 * noise.noise(Vector((math.cos(a) * 1.6 + seed, math.sin(a) * 1.6, 0))))
            e += 0.10 * noise.noise(Vector((x * 0.9 + seed, z * 0.9, 0)))
            foot = max(0.0, 1.06 - e)
            slope = foot - 0.10 * (1 - math.exp(-foot * 9)) + max(0.0, 0.06 - abs(foot - 0.03)) * 0.12
            gully = 0.055 * noise.noise(Vector((math.cos(a) * 5 + seed, math.sin(a) * 5, e * 1.5))) * min(1.0, foot * 4)
            return max(0.0, slope if slope < 0.62 else 0.62 + (1 - math.exp(-(slope - 0.62) * 2.6)) * 0.30) * high * 1.18 + gully * high + 0.022 * noise.noise(Vector((x * 5, z * 5, seed))) * min(1.0, foot * 8) - 0.02
        stones = []
        for count, small, big, near, far, fine in lots:
            for _ in range(count):
                a, e = r.uniform(0, math.tau), r.uniform(near, far)
                stones.append((math.cos(a) * wx * e, math.sin(a) * wz * e, r.uniform(small, big), fine))
        big_ones = [s for s in stones if s[2] > 0.11]

        def top(x, z):  # dust banked up round every stone big enough to stop it
            y = bare(x, z)
            for sx, sz, d, _ in big_ones:
                k = ((x - sx) ** 2 + (z - sz) ** 2) / (d * 1.5) ** 2
                if k < 4:
                    y += d * 0.34 * math.exp(-k * 1.4)
            return y
        grid = [[p.bm.verts.new((x, top(x, z), z)) for x in [wx * 1.12 * (2 * i / n - 1) for i in range(n + 1)]] for z in [wz * 1.12 * (2 * k / n - 1) for k in range(n + 1)]]
        slot = p._slot("dust")
        for a, b in zip(grid, grid[1:]):
            for i in range(n):
                q = (a[i], b[i], b[i + 1], a[i + 1])
                if max(v.co.y for v in q) < -0.012:
                    continue
                f = p.bm.faces.new(q)
                f.material_index, f.smooth = slot, True
                p.inward.append((f, Vector((0, 1000, 0))))
        for v in [v for row in grid for v in row if not v.link_faces]:
            p.bm.verts.remove(v)
        for k, (x, z, d, fine) in enumerate(stones):
            rock(p, at(x, max(-0.01, bare(x, z)) + d * r.uniform(0.02, 0.30), z, r.uniform(0, 360), r.uniform(-35, 35), r.uniform(-35, 35)), d, seed * 100 + k, fine)
        p.done()
    # Each lot: how many, smallest and biggest, how near the middle and how far out, how finely cut.
    big = ((7, 0.27, 0.42, 0.62, 1.05, 3), (30, 0.13, 0.26, 0.10, 1.1, 2), (76, 0.05, 0.12, 0.0, 1.2, 1))
    for k, (wx, wz, high) in enumerate(((2.6, 2.0, 1.5), (2.3, 2.3, 1.7), (3.0, 1.7, 1.25))):
        mound(f"Heap{k}", wx, wz, high, big, 1 + k * 10, 38, 0.25 * k)
    for k, (wx, wz, high, lots) in enumerate((
            (1.5, 1.3, 0.70, ((4, 0.22, 0.32, 0.55, 1.0, 3), (22, 0.10, 0.20, 0.1, 1.2, 2), (50, 0.04, 0.09, 0.0, 1.3, 1))),
            (1.9, 1.0, 0.50, ((2, 0.26, 0.38, 0.40, 0.9, 3), (16, 0.09, 0.18, 0.1, 1.2, 2), (44, 0.04, 0.09, 0.0, 1.4, 1))),
            (1.2, 1.2, 0.85, ((5, 0.17, 0.27, 0.70, 1.1, 3), (26, 0.09, 0.16, 0.2, 1.3, 2), (40, 0.04, 0.08, 0.0, 1.5, 1))),
            (1.6, 1.4, 0.30, ((6, 0.24, 0.42, 0.10, 0.8, 3), (18, 0.10, 0.22, 0.1, 1.1, 2), (40, 0.04, 0.09, 0.0, 1.3, 1))))):
        mound(f"Mound{k}", wx, wz, high, lots, 2 + k * 10, 28, 0.15 * k)
    for k, (wx, wz, high, wander) in enumerate(((3.6, 0.90, 0.34, 0.0), (3.2, 0.70, 0.26, 0.25), (3.7, 1.00, 0.42, 0.35), (2.4, 0.95, 0.38, 0.20), (3.6, 0.65, 0.20, 0.30), (2.9, 0.85, 0.46, 0.10))):
        stones = ((k % 3 + 1, 0.16, 0.30, 0.3, 0.9, 3), (10 + k * 5 % 13, 0.08, 0.17, 0.1, 1.1, 2), (30 + k * 11 % 25, 0.03, 0.08, 0.0, 1.25, 1))
        mound(f"Drift{k}", wx, wz, high, stones, 3 + k * 10, 32, wander)
    for k, (wx, wz, high) in enumerate(((3.0, 2.6, 0.12), (3.4, 1.9, 0.16), (2.4, 2.6, 0.10), (2.8, 2.2, 0.20))):
        stones = ((3 + k % 3, 0.16, 0.30, 0.1, 0.9, 3), (14 + k * 7 % 12, 0.08, 0.17, 0.0, 1.05, 2), (44 + k * 9 % 20, 0.04, 0.08, 0.0, 1.2, 1))
        mound(f"Spill{k}", wx, wz, high, stones, 4 + k * 10, 30, 0.2 * k)


def under_frame(x):
    """How high the inner edge of a ring frame is over a place on the deck."""
    line = inset(OUTER, 1.5)
    for a, b in zip(line, line[1:]):
        if b[0] <= abs(x) <= a[0] and a[0] != b[0]:
            return a[1] + (b[1] - a[1]) * (a[0] - abs(x)) / (a[0] - b[0]) - 0.14
    return line[1][1]


def swag():
    """Fat cables slung from frame to frame, each end in a saddle under the frame. Heights are the hall's own."""
    for n in range(3):
        p = Piece(f"Swag{n}")
        r = random.Random(40 + n)
        for k in range(2):
            x, u = -9 + k * 9 + r.uniform(0, 5), -9 + k * 9 + r.uniform(0, 5)
            trunk(p, (x, under_frame(x), -4), (u, under_frame(u), 4), r.uniform(0.7, 1.6), 3, 0.065)
        p.done()


# --- ways to walk ----------------------------------------------------------------------------

def rail(p, a, b, z):
    """A balustrade: cast posts, a thick round rail in a saddle on each, and solid panels with a few big openings. Its top is where a hand expects."""
    n = max(1, round((b - a) / 2.0))
    step = (b - a) / n
    for k in range(n + 1):
        x = min(max(a + step * k, a + 0.055), b - 0.055)
        p.slab("frame", at(x, 0, z, 90), soften([(0.055, -0.2), (-0.075, -0.2), (-0.085, 0.15), (-0.115, 0.98), (-0.09, 1.03), (-0.05, 1.03), (-0.02, 0.96), (0.045, 0.2)], 0.02, 2), 0.10, 0.026)
        p.lathe("frame", at(x, 1.07, z + 0.07, 0, 0, 90), [(0.045, -0.055), (0.060, -0.050), (0.066, -0.03), (0.066, 0.03), (0.060, 0.050), (0.045, 0.055)], 16)
    p.pipe("line", [(a, 1.07, z + 0.07), (b, 1.07, z + 0.07)], 0.047, 0, 24)
    for k in range(n):
        w = step - 0.13
        m = 1 if w < 0.8 else (2 if w < 1.4 else 3)
        each = (w - 0.12 * (m + 1)) / m
        q = at(a + step * (k + 0.5), 0.485, z + 0.035, 0, 3.0)
        moulded(p, "liner_dark", q, rounded(w, 0.93, 0.07, 3), 0.055, [moved(rounded(each, 0.40, 0.10, 4), (i - (m - 1) / 2) * (each + 0.12), 0.17) for i in range(m)], 0.017)
        shell(p, "liner_dark", q @ at(0, -0.26, 0), (w - 0.24, 0.20, 0.085), 0.07, 0.02)


def catwalk():
    """Four metres of walkway, 1.6 wide, hung from the wall. z 0 is the wall side."""
    p = Piece("Catwalk")
    for x in (-1.335, 0.0, 1.335):
        tread(p, at(x, 0, 0.81), 1.32, 1.42)
    seal(p, 0, 0.81, 3.98, 1.5)
    for z in (0.045, 1.575):
        p.box("frame", at(0, -0.15, z), (4.0, 0.31, 0.11), 0.03)
    for x in (-1.88, -0.667, 0.667, 1.88):
        p.box("frame", at(x, -0.15, 0.8), (0.14, 0.17, 1.5), 0.03)
    rail(p, -2, 2, 1.58)
    p.slab("frame", at(0, 0, 0, 90), soften([(1.55, -0.20), (-1.52, -0.20), (-1.52, -0.40), (0.0, -0.52), (1.55, -0.74)], 0.08), 0.24, 0.05)  # one deep arm back to the ship's side
    return p.done()


def platform():
    """A landing, 8 by 5: moulded plates in a heavy frame."""
    p = Piece("Platform")
    for i in range(5):
        for j in range(3):
            tread(p, at(-3.12 + i * 1.56, 0, -1.58 + j * 1.58), 1.545, 1.565)
    seal(p, 0, 0, 7.8, 4.8)
    for z in (-2.44, 2.44):
        p.box("frame", at(0, -0.155, z), (8.0, 0.34, 0.14), 0.035)
    for x in (-3.93, 3.93):
        p.box("frame", at(x, -0.155, 0), (0.14, 0.34, 5.0), 0.035)
    for x in (-2.34, -0.78, 0.78, 2.34):
        p.box("frame", at(x, -0.19, 0), (0.16, 0.24, 4.8), 0.035)
    for z in (-0.79, 0.79):
        p.box("frame", at(0, -0.16, z), (7.8, 0.18, 0.14), 0.03)
    for x in (-2.34, 2.34):  # deep arms from the end wall carry it
        p.slab("frame", at(x, 0, 0, 90), soften([(3.0, -0.10), (-2.40, -0.10), (-2.40, -0.42), (0.6, -0.72), (3.0, -1.50)], 0.16), 0.30, 0.07)
    return p.done()


def railing():
    """A length of balustrade, and the two short ones that close the gaps beside a stair."""
    for name, half in (("Railing", 2.0), ("RailingShort", 0.70), ("RailingStub", 0.42)):
        p = Piece(name)
        rail(p, -half, half, 0.0)
        p.done()


def torn():
    """Four metres of the same rail where something heavy went through it, a long time ago. The way past is open."""
    p = Piece("RailingTorn")
    rail(p, -2.0, -1.25, 0.0)
    rail(p, 1.30, 2.0, 0.0)
    p.pipe("line", [(-1.25, 1.07, 0.07), (-0.98, 1.05, 0.12), (-0.74, 0.92, 0.30), (-0.60, 0.62, 0.48), (-0.56, 0.34, 0.52)], 0.047, 0.12, 20)
    p.pipe("line", [(1.30, 1.07, 0.07), (1.12, 1.09, 0.13), (0.98, 1.20, 0.30)], 0.047, 0.08, 20)
    for foot, tip, seed in (((-0.56, 0.34, 0.52), (-0.55, 0.12, 0.54), 5), ((0.98, 1.20, 0.30), (0.90, 1.27, 0.42), 2)):  # where it parted
        broken(p, "line", foot, tip, 0.047, seed, 0.55, 0.005)
    q = at(0.45, -0.62, 0.17, 0, -8, 14)
    moulded(p, "liner_dark", q, rounded(1.70, 0.93, 0.07, 3), 0.055, [moved(rounded(0.42, 0.40, 0.10, 4), (i - 1) * 0.54, 0.17) for i in range(3)], 0.017)
    for x in (-0.62, 0.66):
        p.slab("frame", at(x, 0, 0, 90), soften([(0.055, -0.2), (-0.075, -0.2), (-0.085, 0.10), (-0.02, 0.17), (0.045, 0.12)], 0.02, 2), 0.10)
    return p.done()


def waymark():
    """A lamp the size of a hand with its own cell, screwed to the edge of the walkways so that a crew could find the way out in the dark."""
    p = Piece("WayMark")
    shell(p, "frame", at(0, 0, 0.02), (1.10, 0.17, 0.06), 0.05, 0.015)
    shell(p, "lamp", at(0, 0, 0.048), (0.94, 0.070, 0.02), 0.025, 0.008)
    return p.done()


def stairs():
    """Down eight metres in two flights would be kind. This is a ship: one flight, 45 degrees."""
    p = Piece("Stairs")
    n = 36
    for k in range(n):
        y, z = -(k + 1) * 8.0 / (n + 1), 0.1 + k * 8.0 / n
        p.slab("steel", at(0, y - 0.03, z + 0.12, 0, UP), rounded(2.10, 0.27, 0.02, 2), 0.06, 0.009)
        for u in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):  # raised, not cut: a stair with holes in it rains dust on whoever is below
            shell(p, "steel", at(u * 0.32, y, z + 0.10, 0, UP), (0.22, 0.045, 0.016), 0.02, 0.005)
        p.box("line", at(0, y - 0.022, z + 0.255), (2.10, 0.075, 0.06), 0.02)
    p.box("frame", aim((0, -0.34, 0.1), (0, -8.1, 7.9)), (0.16, 11.0, 0.22), 0.035)
    for s in (-1, 1):
        x = s * 1.085
        p.box("frame", aim((x, -0.10, 0), (x, -8.0, 7.9)), (0.11, 11.35, 0.40), 0.035)
        for q in (at(x, -0.12, -0.02), at(x, -7.98, 7.98)):
            p.box("frame", q, (0.13, 0.36, 0.34), 0.05)
        handrail(p, [(x, 0.62, -0.10), (x, 0.99, 0.06), (x, -6.90, 7.95), (x, -7.55, 8.05)])
        for k in range(6):  # posts, and between them solid panels with one long opening
            z = 0.12 + k * 1.52
            p.slab("frame", at(x, 0, 0, 90), soften([(-z + 0.07, -z), (-z - 0.07, -z), (-z - 0.055, -z + 0.93), (-z + 0.055, -z + 0.93)], 0.02, 2), 0.074, 0.020)
            p.lathe("frame", aim((x, 0.93 - z + 0.04, z - 0.04), (x, 0.93 - z - 0.06, z + 0.06)), [(0.045, -0.055), (0.062, -0.045), (0.062, 0.045), (0.045, 0.055)], 16)
            if k < 5:
                z0, z1 = z + 0.10, z + 1.42
                moulded(p, "liner_dark", at(x, 0, 0, 90), soften([(-z0, -z0 + 0.17), (-z1, -z1 + 0.17), (-z1, -z1 + 0.80), (-z0, -z0 + 0.80)], 0.07), 0.05, [soften([(-z0 - 0.16, -z0 + 0.22), (-z1 + 0.16, -z1 + 0.54), (-z1 + 0.16, -z1 + 0.82), (-z0 - 0.16, -z0 + 0.50)], 0.09)], 0.016)
    return p.done()


def ladder(p, x, z, y0, y1, face):
    """Rungs a droid's hand fits, between two round stiles. Runs up in y; the wall is toward -face in x."""
    for v in (-0.24, 0.24):
        handrail(p, [(x, y0, z + v), (x, y1 + 0.85, z + v), (x - face * 0.42, y1 + 1.0, z + v)], 0.034)
    for k in range(int((y1 - y0) / 0.3)):
        p.tube("line", (x, y0 + 0.2 + k * 0.3, z - 0.24), (x, y0 + 0.2 + k * 0.3, z + 0.24), 0.021, 12)


# --- the mills -------------------------------------------------------------------------------

R, FACE_X = 5.6, -6.20  # the drum's own radius; where the plate stands that the metal is drawn out through, from the middle of the drum
IRON_DIES, COPPER_DIES = ((4.46, 24),), ((3.05, 24),)  # radius and how many. mill_cold.gd has the same


def cog(r0, r1, turn, spread, n=5):
    """A piece of a flat ring: from r0 to r1, `spread` degrees wide about `turn`."""
    return [(r * math.cos(math.radians(turn + spread * (t / n - 0.5))), r * math.sin(math.radians(turn + spread * (t / n - 0.5)))) for r, way in ((r0, range(n, -1, -1)), (r1, range(n + 1))) for t in way]


def mill():
    """A sorting drum the size of a house. Sand comes in by the hub at the far end; a pull that goes round and round drags the iron to the
    wall and shoves the copper into a hoop inside it, melts them where they float, and throws them at a cold plate on the aisle side. There the
    metal freezes in rings of dies and is drawn out through them as bars. It rides on nothing: two cradles of magnets hold it off."""
    p = Piece("MillDrum")
    w = at(0, 0, 0, 0, 0, -90)  # y of the lathe along x
    core = R - 0.10
    p.lathe("shell_dark", w, [(4.9, -4.95), (core - 0.1, -4.95), (core, -4.8), (core, 5.0), (core - 0.12, 5.3), (4.95, 5.85), (4.0, 6.35), (2.8, 6.72), (1.75, 6.9), (1.30, 7.05), (1.24, 7.5)], 72)

    def round_it(h, turn):
        """From a flat sheet to the drum's own skin: x round it, y along it."""
        return lambda v: Vector((h + v.y, (core + v.z) * math.cos(v.x / R + turn), (core + v.z) * math.sin(v.x / R + turn)))
    # Its skin: long plates laid close, a few of them put on since.
    n = 6
    around = math.tau * R / n - 0.07
    for band, (h0, h1) in enumerate(((-4.70, -1.56), (1.86, 5.02))):
        h, wide = (h0 + h1) / 2, h1 - h0
        for k in range(n):
            turn = (k + 0.5 * band) * math.tau / n
            mat = {(0, 1): "oxide", (1, 3): "oxide", (0, 4): "liner_dark", (1, 0): "liner_dark"}.get((band, k), "hull")

            def sheet():
                shell(p, mat, at(0, 0, 0.09), (around, wide, 0.18), 0.34, 0.07)
                shell(p, "iron", at(0, 0, 0.176), (around * 0.80, 0.34, 0.03), 0.16, 0.012)
            bend(p, sheet, round_it(h, turn), 0.45)
    # The rotor: a smooth dark band with magnets let into it. The ring around it does the turning.
    p.lathe("steel", w, [(core, -1.42), (R + 0.16, -1.42), (R + 0.26, -1.30), (R + 0.26, 1.60), (R + 0.16, 1.72), (core, 1.72)], 72, 0.03)
    for t in range(32):
        p.box("shadow", at(0.15, 0, 0, 0, t * 11.25) @ at(0, R + 0.25, 0), (2.0, 0.10, 0.80), 0.035)
    # The far end: a plain dished head, as anything that must hold a hard vacuum has, with two rolled hoops on it.
    for x, rad in ((6.42, 3.86), (6.86, 2.05)):
        p.lathe("liner_dark", w, [(rad + 0.16, x - 0.16), (rad + 0.15, x + 0.03), (rad, x + 0.10), (rad - 0.15, x + 0.08), (rad - 0.18, x - 0.10)], 64)
    p.done()

    p = Piece("MillBase")
    mid = 6.2  # the drum's middle; the deck is at -1.2
    c = at(FACE_X, mid, 0, -FACE)  # flat things on the cold face: x along the hall, y up, z out over the aisle
    # The rim of the cold end: one heavy rolled ring that never turns, with a gutter in its inner edge for bars to run down.
    f = at(FACE_X, mid, 0, 0, 0, 90)  # y of the lathe out over the aisle
    p.lathe("frame", f, [(5.24, -1.25), (5.72, -1.25), (5.98, -1.0), (6.06, -0.5), (6.02, 0.10), (5.86, 0.42), (5.62, 0.56), (5.42, 0.54), (5.31, 0.42), (5.27, 0.24), (5.27, 0.06), (5.02, 0.03), (5.02, -0.10), (5.24, -0.2), (5.24, -1.25)], 200)
    p.lathe("steel", f, [(5.262, 0.42), (5.262, 0.05), (5.03, 0.036)], 200)
    for k in range(9):
        p.slab("oxide" if k == 6 else "liner_dark", c @ at(0, 0, 0.44), soften(cog(5.52, 5.90, k * 40 + 5, 32, 8), 0.10), 0.20, 0.05)
    # The plate: pale wedges on a black iron back, with the gap they were always given to shrink into.
    p.lathe("iron", f, [(0, -0.42), (5.1, -0.42), (5.1, -0.14), (0, -0.14)], 72)
    for k in range(12):
        a = k * 30 - 90 + 15
        p.slab("ceramic", c @ at(0, 0, -0.06), soften(cog(3.50, 4.99, a, 29.0, 8), 0.07), 0.20, 0.03)
        p.slab("ceramic", c @ at(0, 0, -0.06), soften(cog(2.68, 3.42, a, 28.4, 6), 0.07), 0.20, 0.03)
    # The bottom of the inner gutter, and the way down from it: copper goes by the middle, iron round the outside.
    p.lathe("steel", f, [(2.62, 0.04), (2.62, 0.20), (2.55, 0.24), (2.40, 0.24), (2.40, 0.02)], 130)
    for s in (-1, 1):
        p.box("steel", c @ at(s * 0.13, -3.98, 0.16), (0.045, 2.62, 0.26), 0.015)
    p.box("iron", c @ at(0, -3.98, 0.05), (0.23, 2.62, 0.02), 0)
    # The middle: a thick eye to see the metal float through.
    p.lathe("frame", f, [(2.38, -0.10), (2.38, 0.16), (2.22, 0.30), (1.62, 0.34), (1.18, 0.62), (0.98, 0.64), (0.86, 0.52), (0.80, 0.10)], 130)
    p.lathe("steel", f, [(0.985, 0.645), (0.90, 0.60), (0.86, 0.50)], 48)
    p.lathe("shadow", f, [(0.84, 0.10), (0, 0.10)], 40)
    for k in range(6):
        p.slab("liner_dark", c @ at(0, 0, 0.32), soften(cog(1.66, 2.16, k * 60 + 30, 50, 6), 0.09), 0.10, 0.035)
    for k in range(3):  # a guard for it, of three bars
        p.slab("iron", c @ at(0, 0, 0.62, 0, 0, k * 120 + 90), [(0, -0.06), (0.98, -0.06), (0.98, 0.06), (0, 0.06)], 0.07, 0.02)
    # What it stands on, and the pan that plain dust comes down into.
    foot = soften([(-3.3, -1.2), (3.3, -1.2), (3.0, -0.2), (3.35, 0.95), (2.3, 0.62), (1.1, 0.36), (-1.1, 0.36), (-2.3, 0.62), (-3.35, 0.95), (-3.0, -0.2)], 0.14, 4)
    p.slab("hull", at(FACE_X + 0.45, 0, 0, -FACE), foot, 1.50, 0.12)
    for s in (-1, 1):  # and behind, under the drum, where the coils' leads come in
        q = at(FACE_X + 1.20, -0.55, s * 1.45, FACE)
        shell(p, "frame", q @ at(0, 0, 0.02), (2.30, 0.98, 0.10), 0.16, 0.03)
        shell(p, "liner", q @ at(-0.42, 0, 0.06), (1.20, 0.74, 0.10), 0.10, 0.03)
        vent(p, q @ at(0.66, 0, 0.09), 0.62, 0.66)
        sunk(p, q @ at(-0.42, 0, 0.105), [(i * 0.50, j * 0.28) for i in (-1, 1) for j in (-1, 1)], 0.028)
    p.pipe("rubber", [(FACE_X + 1.24, -1.2, 0), (FACE_X + 1.30, -0.4, 0.02), (FACE_X + 1.22, 0.34, 0)], 0.07, 0.3, 16)
    for s in (-1, 1):  # its two flanks: a cast frame, a cover held by four bolts, and an eye to lift it by
        q = at(FACE_X + 0.45, -0.70, s * 3.15, 0 if s > 0 else 180, -16.7)
        shell(p, "frame", q @ at(0, 0, 0.02), (1.26, 0.90, 0.10), 0.14, 0.03)
        shell(p, "liner", q @ at(0, 0, 0.06), (1.02, 0.66, 0.10), 0.10, 0.03)
        sunk(p, q @ at(0, 0, 0.105), [(i * 0.42, j * 0.24) for i in (-1, 1) for j in (-1, 1)], 0.028)
        shell(p, "iron", q @ at(0, 0.02, 0.11), (0.44, 0.09, 0.08), 0.04, 0.025)
    for s in (-1, 1):
        shell(p, "shadow", at(FACE_X - 0.29, -0.52, s * 1.62, -FACE), (1.96, 0.86, 0.06), 0.20, 0.01)
        shell(p, "liner", at(FACE_X - 0.40, -0.54, s * 1.62, -FACE), (1.76, 0.66, 0.24), 0.15, 0.05)
        shell(p, "iron", at(FACE_X - 0.54, -0.36, s * 1.62, -FACE), (0.9, 0.10, 0.10), 0.04, 0.03)
    # The mouth the bars go down by, and the slot it leads to under the deck.
    p.slab("steel", at(FACE_X - 0.32, 0, 0, -FACE), soften([(-0.62, 0.72), (0.62, 0.72), (0.20, -0.30), (0.20, -1.2), (-0.20, -1.2), (-0.20, -0.30)], 0.05), 0.46, 0.02)
    p.slab("shadow", at(FACE_X - 0.552, 0, 0, -FACE), [(-0.50, 0.66), (0.50, 0.66), (0.13, -0.32), (0.13, -1.18), (-0.13, -1.18), (-0.13, -0.32)], 0.012, 0)
    # Cold comes up out of the deck on either hand, lagged as thick as a trunk.
    for s in (-1, 1):
        line = [(FACE_X + 0.1, -1.2, s * 3.75), (FACE_X + 0.1, 1.1, s * 3.75), (FACE_X + 0.1, 2.3, s * 4.55), (FACE_X + 0.1, 3.0, s * 5.15)]
        p.pipe("bone", line, 0.24, 0.9, 24)
        sleeve(p, at(FACE_X + 0.1, -1.2, s * 3.75), 0.25)
        for y in (-0.5, 0.0, 0.5):
            p.lathe("iron", at(FACE_X + 0.1, y, s * 3.75), [(0.235, -0.05), (0.265, -0.04), (0.265, 0.04), (0.235, 0.05)], 24)
    # Two cradles. The drum lies in them on nothing, a finger's width up while they are awake.
    n, r = 14, R + 0.36
    arc = [(r * math.cos(math.radians(-130 + 80 * k / n)), mid + r * math.sin(math.radians(-130 + 80 * k / n))) for k in range(n + 1)]
    for x in (-2.05, 3.55):
        p.slab("hull", at(x, 0, 0, 90), arc + [(4.30, 1.86), (4.38, 1.0), (3.95, -1.2), (-3.95, -1.2), (-4.38, 1.0), (-4.30, 1.86)], 1.24, 0.10)
        for k in range(7):
            a = -124 + k * 68 / 6
            p.box("ceramic", at(x, mid, 0, 0, 90 + a) @ at(0, -(r - 0.07), 0), (0.90, 0.20, 0.96), 0.06)
        for u in (-1, 1):
            for v in (-1, 1):
                shell(p, "liner_dark", at(x + u * 0.62, 0.05, v * 2.7, 90 * u), (1.8, 0.9, 0.10), 0.26, 0.04)
                shell(p, "iron", at(x + u * 0.68, 0.05, v * 2.7, 90 * u), (1.2, 0.16, 0.08), 0.07, 0.03)
            p.box("seam", at(x + u * 0.632, -0.62, 0, 90 * u), (1.5, 0.035, 0.012), 0.004)
        for v in (-1, 1):
            if (x, v) != (-2.05, -1):  # the ends that carry no number: a cover on four bolts, and a bar to lift it by
                q = at(x, -0.10, v * 4.165, 0 if v > 0 else 180, 11)
                shell(p, "liner_dark", q @ at(0, 0, 0.02), (1.00, 1.70, 0.10), 0.14, 0.03)
                shell(p, "liner", q @ at(0, 0.18, 0.06), (0.78, 1.04, 0.08), 0.10, 0.025)
                sunk(p, q @ at(0, 0.18, 0.095), [(i * 0.31, j * 0.43) for i in (-1, 1) for j in (-1, 1)], 0.026)
                shell(p, "iron", q @ at(0, 0.18, 0.11), (0.40, 0.09, 0.08), 0.04, 0.025)
    number_plate(p, at(-2.05, 0.35, -4.36, 180), 1.10, 1.30)
    # The far end: a still collar round the hub, where sand comes in from above, standing on what gives the drum its power. Nothing opens it.
    x = 8.22
    p.lathe("frame", at(x, mid, 0, 0, 0, -90), [(1.28, -0.86), (1.50, -0.84), (1.58, -0.66), (1.58, 0.40), (1.46, 0.70), (1.1, 0.88), (0.5, 0.94), (0, 0.95)], 48)
    p.lathe("steel", at(x, mid, 0, 0, 0, -90), [(1.30, -0.92), (1.44, -0.92), (1.44, -0.84)], 48)
    shell(p, "liner_dark", at(x + 0.90, mid, 0, 90), (1.0, 1.0, 0.14), 0.36, 0.05)
    p.lathe("shell_dark", at(x, 0, 0), [(0, -1.2), (1.50, -1.2), (1.50, -0.92), (1.30, -0.80), (1.18, -0.6), (1.18, 3.6), (1.24, 3.9), (1.10, 4.4), (0.82, 4.75), (0.82, 5.2)], 48)
    for k in range(18):  # fins, cast with it
        if k not in (4, 5, 13, 14):
            p.slab("oxide" if k in (7, 8) else "hull", at(x, 0, 0, k * 20) @ at(0, 0, 1.22, 90), soften([(-0.20, -0.5), (0.13, -0.42), (0.13, 3.3), (0.03, 3.62), (-0.20, 3.7)], 0.05), 0.10, 0.03)
    for s in (-1, 1):  # its heat goes out by these, to the coolant plant
        p.pipe("bone", [(x, 0.3, s * 1.0), (x, 0.3, s * 1.85), (x, -1.2, s * 1.85)], 0.22, 0.34, 22)
        sleeve(p, at(x, -1.2, s * 1.85), 0.23)
        p.pipe("bone", [(x, 2.7, s * 1.0), (x, 2.7, s * 1.95), (x, 1.6, s * 1.95), (x, 0.9, s * 1.93), (x, 0.3, s * 1.87)], 0.15, 0.3, 20)
    p.box("seam", at(x + 1.19, 2.9, 0), (0.03, 0.9, 0.05), 0.01)
    p.done()

    # The dies, one to a bar: a piece of their own, for nobody can walk into them.
    p = Piece("MillDies")
    for rings, mat, half, wide in ((IRON_DIES, "bronze", 0.040, 0.44), (COPPER_DIES, "steel", 0.025, 0.30)):
        for rad, many in rings:
            for k in range(many):
                a = -90 + (k + 0.5) * 360 / many
                # A mould: a thick iron block, a ring of something softer let into it, and the hole the bar comes by. Cold is piped to each.
                m = at(FACE_X, mid, 0, -FACE) @ at(0, 0, 0, 0, 0, a) @ at(rad, 0, 0.09)
                p.slab("iron", m, octagon(wide, wide, wide * 0.20, 0.03), 0.10, 0.022)
                q = m @ at(0, 0, 0.05, 0, FACE)
                p.lathe(mat, q, [(wide * 0.38, -0.01), (wide * 0.37, 0.022), (wide * 0.27, 0.034), (half + 0.026, 0.026), (half + 0.008, 0.004), (half + 0.004, -0.04)], 28)
                p.lathe("shadow", q, [(half + 0.005, -0.035), (0, -0.035)], 14)
                if rad > 4:
                    p.pipe("bone", [tuple(m @ Vector((-wide * 0.42, 0, 0.02))), tuple(m @ Vector((-wide * 0.42 - 0.36, 0, 0.02)))], 0.032, 0, 12)
    line = [(FACE_X - 0.115, mid + 3.86 * math.sin(k * math.tau / 96), 3.86 * math.cos(k * math.tau / 96)) for k in range(97)]
    p.pipe("bone", line, 0.050, 0, 14)
    p.done()


def feed():
    """Sand for the second drum and the third: a branch of the throat's duct, hung under the bridges. Drawn in place."""
    p = Piece("Feed")
    r = 0.40
    for z0, z1 in ((36.4, 53.76), (53.76, 77.76)):
        line = [(11.2, 9.45, z0), (11.2, 10.05, z0 + 1.0), (11.2, 10.05, z1 - 0.8), (11.25, 9.6, z1), (11.25, 8.1, z1)]
        p.pipe("hull", line, r, 0.7, 26)
        for k in range(int((z1 - z0) / 3.4)):  # a coil every few paces hands the sand on
            z = z0 + 2.2 + k * 3.4
            if z < z1 - 1.4:
                p.lathe("ceramic", at(11.2, 10.05, z, 0, FACE), [(r, -0.24), (r + 0.13, -0.22), (r + 0.17, -0.14), (r + 0.17, 0.14), (r + 0.13, 0.22), (r, 0.24)], 26)
                p.lathe("copper", at(11.2, 10.05, z, 0, FACE), [(r + 0.172, -0.06), (r + 0.185, -0.04), (r + 0.185, 0.04), (r + 0.172, 0.06)], 26)
        p.lathe("steel", at(11.25, 8.75, z1), [(r, -0.16), (r + 0.12, -0.14), (r + 0.12, 0.14), (r, 0.16)], 28)
    for z in (43.8, 67.8):
        for s in (-1, 1):
            p.box("frame", at(11.2 + s * 0.50, 10.65, z), (0.10, 1.3, 0.16), 0.03)
        p.box("frame", at(11.2, 9.58, z), (1.10, 0.10, 0.22), 0.03)
    p.done()


def plinth(p, x, z, w, d):
    """A plinth cast in lengths on a dark core, a thick steel curb round its top, buffers at the corners."""
    p.box("shadow", at(x, -0.64, z), (w - 0.2, 1.1, d - 0.2), 0)
    n = int(d / 1.6)
    for k in range(n):
        p.box("plinth", at(x, -0.64, z - d / 2 + (k + 0.5) * d / n), (w, 1.16, d / n - 0.04), 0.08)
    for s in (-1, 1):
        p.box("frame", at(x + s * (w / 2 - 0.02), -0.10, z), (0.22, 0.26, d + 0.16), 0.06)
        p.box("frame", at(x, -0.10, z + s * (d / 2 - 0.02)), (w + 0.16, 0.26, 0.22), 0.06)
        for t in (-1, 1):
            p.box("line", at(x + s * (w / 2 - 0.05), -0.74, z + t * (d / 2 - 0.05)), (0.30, 0.86, 0.30), 0.09)


def stator():
    """The ring drive: twenty-four sealed coils round the mill, lit at the seams while they run."""
    p = Piece("Stator")
    n, r0, r1 = 24, 6.02, 7.35
    step = math.tau / n

    def wedge(a, low, high):
        return [(low * math.sin(-a), low * math.cos(a)), (low * math.sin(a), low * math.cos(a)), (high * math.sin(a), high * math.cos(a)), (high * math.sin(-a), high * math.cos(a))]
    x = 0.65
    p.lathe("shadow", at(x, 0, 0, 0, 0, 90), [(6.12, -0.86), (7.12, -0.86), (7.12, 0.86), (6.12, 0.86), (6.12, -0.86)], 68)
    for k in range(n):
        q = at(x, 0, 0, 0, k * 360 / n)
        lift = 0.20 if k % 6 == 0 else 0.0
        a = step / 2 - 0.017
        p.slab("ceramic", q @ at(0, 0, 0, 90), soften(wedge(a, r0, r1 + lift), 0.15), 1.94, 0.11)
        for s in (-1, 1):  # a rolled surround each side, a dark well in it, and the lit seam at the bottom of the well
            moulded(p, "ceramic", q @ at(s * 1.0, 0, 0, 90), soften(wedge(a * 0.90, r0 + 0.10, r1 - 0.09), 0.16), 0.20, [soften(wedge(a * 0.60, r0 + 0.34, r1 - 0.34), 0.12)], 0.045)
            p.slab("liner_dark", q @ at(s * 0.98, 0, 0, 90), wedge(a * 0.70, r0 + 0.26, r1 - 0.26), 0.06, 0)
            p.box("seam", q @ at(s * 1.03, (r0 + r1) / 2, 0), (0.05, 0.56, 0.09), 0.018)
        # Windings, seen in the gap between one coil and the next.
        g = at(x, 0, 0, 0, (k + 0.5) * 360 / n)
        for u in (-0.55, 0.0, 0.55):
            p.box("copper", g @ at(u, (r0 + r1) / 2, 0), (0.44, r1 - r0 - 0.16, 0.20), 0.07)
        if k % 2 == 0:
            p.box("seam", g @ at(0, r1 - 0.07, 0), (1.5, 0.05, 0.07), 0.015)
        if lift:
            p.slab("accent", q @ at(0, r1 + lift, 0, 0, UP), rounded(1.35, 0.95, 0.18), 0.16, 0.05)
            for u in (-0.4, 0.4):
                eye(p, q @ at(u, r1 + lift + 0.07, 0), 0.09)
        else:
            p.slab("ceramic", q @ at(0, r1, 0, 0, UP), rounded(1.30, 1.10, 0.20), 0.10, 0.035)
    # Feet that spread the load, and the power coming in.
    for s in (-1, 1):
        foot = [(-1.9, 0), (1.9, 0), (1.5 if s < 0 else 1.9, 1.0), (0.4 * -s + 0.9 * (s < 0), 3.4), (-0.9 * (s > 0) + 0.4 * -s, 3.4), (-1.9 if s < 0 else -1.5, 1.0)]
        p.slab("frame", at(x, -7.4, s * 4.4, 90), soften(foot, 0.28, 5), 1.70, 0.13)
        for u in (-1, 1):
            hatch(p, "liner_dark", at(x + u * 0.85, -6.78, s * 4.5, 90 * u), 1.3, 0.66, 0.14, 0.014, 0.045)
        p.box("steel", at(x, -7.33, s * 4.4), (2.6, 0.16, 4.4), 0.06)
        for u in (-1.12, 1.12):
            for v in (-1.8, 0.0, 1.8):
                bolt_head(p, at(x + u, -7.26, s * 4.4 + v), 0.08)
        hose(p, [(x, -7.3, s * 6.5), (x, -6.6, s * 6.5), (x, -4.6, s * 6.1), (x, -3.5, s * 5.9)], 0.16, "rubber", False, "steel", 0.6)
        sleeve(p, at(x, -7.4, s * 6.5), 0.17)
    # The terminal box. Its face is flat at z 8.2 where the three leads come in.
    c = at(3.0, -6.2, 7.4)
    p.box("shadow", c, (3.0, 2.2, 1.3), 0.05)
    for s in (-1, 1):  # two pale half shells with a dark gap down the middle of each side
        p.slab("ceramic", c @ at(0, 0, s * 0.37 - 0.02), rounded(3.2, 2.4, 0.26), 0.70, 0.10)
    shell(p, "shadow", at(3.0, -6.2, 8.105), (2.86, 2.06, 0.03), 0.18, 0)
    shell(p, "liner_dark", at(3.0, -6.20, 8.15), (2.76, 1.96, 0.10), 0.16, 0.035)
    p.slab("ceramic", at(3.0, -5.03, 8.0, 90), soften([(-0.36, 0.0), (0.74, 0.0), (0.74, 0.22), (-0.06, 0.22)], 0.08), 3.0, 0.05)
    shell(p, "shadow", at(3.0, -5.60, 8.198), (2.34, 0.24, 0.02), 0.10, 0.008)
    for k in range(5):
        p.box("seam", at(2.1 + k * 0.45, -5.60, 8.21), (0.30, 0.07, 0.02), 0.008)
    vent(p, at(3.0, -6.84, 8.19), 2.1, 0.44, 2)
    sunk(p, at(3.0, -6.2, 8.2), [(sx * 1.22, sy * 0.82) for sx in (-1, 1) for sy in (-1, 1)], 0.034)
    for u in (-1.2, 1.2):
        p.box("frame", at(3.0 + u, -7.34, 7.4), (0.5, 0.14, 1.6), 0.04)
    for k in range(2):  # and out of its back to the ring
        hose(p, [(2.4 + k * 0.5, -5.9, 6.75), (2.4 + k * 0.5, -5.9, 6.35), (1.9 + k * 0.3, -5.2, 5.6), (1.55, -4.7 + k * 0.4, 5.3)], 0.12, "rubber", False, "steel", 0.4)
    return p.done()


# --- overhead --------------------------------------------------------------------------------

def lightbar():
    """Four metres of light let into a deep rounded housing on two hangers, up to the roof."""
    p = Piece("LightBar")
    p.slab("frame", at(), soften([(-0.60, -0.03), (-0.37, -0.03), (-0.34, 0.05), (0.34, 0.05), (0.37, -0.03), (0.60, -0.03), (0.56, 0.16), (0.34, 0.36), (-0.34, 0.36), (-0.56, 0.16)], 0.05), 5.0, 0.03)
    p.box("strip", at(0, 0.03, 0), (0.62, 0.05, 4.7), 0.01)
    for z in (-1.8, 1.8):
        p.box("frame", at(0, 0.38, z), (0.44, 0.14, 0.34), 0.05)
        p.tube("frame", (0, 0.3, z), (0, 4.75, z), 0.05, 12)
    p.done()
    p = Piece("LampArm")  # a smaller one on a bracket from the wall behind it, 1.8 back in z
    p.slab("frame", at(0, 0, 0, 90), soften([(-0.36, -0.01), (-0.20, 0.04), (0.20, 0.04), (0.36, -0.01), (0.32, 0.12), (0.16, 0.20), (-0.16, 0.20), (-0.32, 0.12)], 0.04), 3.0, 0.03)
    p.box("strip", at(0, 0.03, 0), (2.8, 0.03, 0.36), 0.008)
    for x in (-1.0, 1.0):
        p.slab("frame", at(x, 0, 0, 90), soften([(-0.20, 0.14), (1.95, 0.02), (1.95, 0.62), (1.6, 0.62), (-0.20, 0.28)], 0.06), 0.14, 0.035)
        p.box("frame", at(x, 0.32, -1.82), (0.36, 0.86, 0.12), 0.04)
    p.done()


def highbay():
    """A high-bay lamp on a drop rod."""
    p = Piece("HighBay")
    p.tube("frame", (0, 2.4, 0), (0, 0.5, 0), 0.04, 12)
    p.lathe("frame", at(), [(0, 0.62), (0.16, 0.62), (0.22, 0.54), (0.24, 0.36), (0.58, 0.06), (0.68, -0.02), (0.68, -0.12), (0.60, -0.14), (0.56, -0.06), (0.2, 0.25)], 28)
    p.lathe("bulb", at(), [(0, -0.05), (0.5, -0.05), (0.5, -0.02), (0, -0.02)], 24)
    return p.done()


def crane():
    """The bridge crane: two box girders across the hall, a trolley between, a hook on ropes, and the runway it rolls on."""
    p = Piece("Crane")
    for z in (-1.5, 1.5):
        p.box("accent", at(0, 0, z), (30.6, 1.5, 0.66), 0.13)
        for k in range(8):
            shell(p, "accent", at(-13.1 + k * 3.74, 0, z), (3.3, 1.02, 0.80), 0.24, 0.05)
        p.box("steel", at(0, 0.80, z), (30.4, 0.16, 0.20), 0.04)
    for s in (-1, 1):
        p.box("accent", at(s * 15.0, -0.1, 0), (1.1, 1.3, 5.4), 0.18)
        for z in (-1.9, 1.9):
            p.lathe("steel", at(s * 15.0, -0.78, z, 0, 0, 90), [(0, -0.20), (0.42, -0.20), (0.46, -0.14), (0.38, -0.10), (0.38, 0.10), (0.46, 0.14), (0.42, 0.20), (0, 0.20)], 24)
            p.box("frame", at(s * 15.0, -0.62, z), (0.80, 0.44, 0.6), 0.08)
        for z in (-2.85, 2.85):
            bumper(p, at(s * 15.0, -0.1, z), 0.6, 0.16)
    p.box("frame", at(-4, 1.35, 0), (3.2, 0.9, 3.5), 0.14)
    p.lathe("motor", at(-4.9, 2.1, 0, 0, FACE), [(0, -1.0), (0.38, -1.0), (0.54, -0.86), (0.58, -0.6), (0.58, 0.7), (0.50, 0.86), (0, 0.9)], 26)
    p.lathe("steel", at(-3.4, 2.05, 0, 0, FACE), [(0, -1.3), (0.62, -1.3), (0.66, -1.2), (0.62, -1.05), (0.46, -1.0)] + [(0.46 + 0.03 * (k % 2), -0.9 + k * 0.15) for k in range(13)] + [(0.46, 1.0), (0.62, 1.05), (0.66, 1.2), (0.62, 1.3), (0, 1.3)], 26)
    # The driver's cab hangs under one girder.
    p.slab("liner", at(9, -2.05, 2.3, 90), soften([(-1.0, 1.35), (-1.0, -0.2), (-0.62, -1.25), (1.0, -1.25), (1.0, 1.35)], 0.22, 5), 2.3, 0.12)
    p.slab("glass", at(9, -2.05, 3.31), rounded(1.9, 1.1, 0.16), 0.03, 0)
    p.slab("shadow", at(9, -1.75, 3.295), rounded(1.9, 1.0, 0.16), 0.03, 0)
    p.done()
    p = Piece("Hook")
    for x in (-0.35, 0.35):
        for z in (-0.14, 0.14):
            p.tube("steel", (x, 1.4, z), (x * 0.9, -5.2, z), 0.035, 10)
    for z in (-0.20, 0.20):
        p.slab("accent", at(0, -5.75, z), soften([(-0.72, 0.5), (0.72, 0.5), (0.72, -0.2), (0.34, -0.72), (-0.34, -0.72), (-0.72, -0.2)], 0.24, 5), 0.16, 0.05)
    for x in (-0.33, 0.33):
        p.lathe("steel", at(x, -5.55, 0, 0, FACE), [(0, -0.12), (0.32, -0.12), (0.36, -0.10), (0.28, 0), (0.36, 0.10), (0.32, 0.12), (0, 0.12)], 24)
    p.lathe("steel", at(0, -6.55, 0), [(0, -0.12), (0.18, -0.12), (0.22, 0.0), (0.18, 0.14), (0, 0.14)], 20)
    pts = [Vector((0, -6.6, 0)), Vector((0, -6.9, 0))] + [Vector((0.52 * math.sin(a) + 0.02, -7.45 + 0.52 * math.cos(a), 0)) for a in [math.radians(d) for d in range(30, 251, 20)]]
    n = len(pts)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):  # thickest at the bottom of the bend, tapered to a point
        ra, rb = (0.12 + 0.07 * math.sin(math.pi * min(1.0, q / (n - 1))) if q < n - 1 else 0.05 for q in (k, k + 1))
        long = (b - a).length
        p.lathe("steel", aim(a, b), [(0, -long / 2 - ra * 0.4), (ra * 0.8, -long / 2 - ra * 0.2), (ra, -long / 2), (rb, long / 2), (rb * 0.8, long / 2 + rb * 0.2), (0, long / 2 + rb * 0.4)], 16)
    p.done()
    p = Piece("Runway")  # eight metres of it, on a corbel off each ring frame. x 0 is the rail, +x the wall
    p.box("frame", at(0.06, -0.55, 0), (0.62, 0.80, BAY), 0.09)
    p.box("steel", at(0, -0.12, 0), (0.18, 0.18, BAY), 0.04)
    p.slab("frame", at(0, 0, -4), soften([(-0.36, -0.90), (1.0, -0.90), (1.6, -1.9), (1.2, -2.3), (0.5, -1.6), (-0.36, -1.25)], 0.12), 0.56, 0.08)
    p.done()


def belt():
    """Eight metres of the rail over the aisle: two deep pressed girders, a row of pale magnets between them that carry a load without
    touching it, and hangers up to the ring frame at one end. It was put there to lift the drums' cold plates in and out."""
    p = Piece("Belt")
    for s in (-1, 1):
        moulded(p, "frame", at(s * 1.3, 0.72, 0, 90), [(-BAY / 2, -0.80), (BAY / 2, -0.80), (BAY / 2, 0.80), (-BAY / 2, 0.80)], 0.14, [moved(rounded(1.34, 0.78, 0.28, 4), -3 + k * 2, 0.05) for k in range(4)], 0.04)
        for y in (-0.08, 1.52):
            p.box("frame", at(s * 1.3, y, 0), (0.32, 0.20, BAY), 0.05)
        p.box("frame", at(s * 1.3, 8.5, -4), (0.18, 14.0, 0.30), 0.05)
        p.box("frame", at(s * 1.3, 1.70, -4), (0.44, 0.34, 0.6), 0.07)
    for k in range(4):
        z = -3 + k * 2
        moulded(p, "liner_dark", at(0, 0.04, z, 0, UP), rounded(2.5, 1.94, 0.12, 3), 0.10, [rounded(1.3, 0.62, 0.26, 4)], 0.03)
        p.box("frame", at(0, 1.30, z), (2.5, 0.14, 0.16), 0.04)
    p.box("hull", at(0, 0.62, 0), (0.95, 0.46, BAY), 0.08)
    for k in range(8):
        p.box("ceramic", at(0, 0.40, -3.5 + k), (0.80, 0.30, 0.90), 0.09)
        p.box("copper", at(0, 0.40, -3 + k), (0.60, 0.20, 0.10), 0.02)
    return p.done()


def bridge():
    """The way across between two mills: a walkway on hangers from the roof, and at each end a ladder down to the wall walk."""
    p = Piece("Bridge")  # four metres of it
    for x in (-1.335, 0.0, 1.335):
        tread(p, at(x, 0, 0.81), 1.32, 1.42)
    seal(p, 0, 0.81, 3.98, 1.5)
    for z in (0.045, 1.575):
        p.box("frame", at(0, -0.17, z), (4.0, 0.36, 0.13), 0.04)
    for x in (-1.88, -0.667, 0.667, 1.88):
        p.box("frame", at(x, -0.18, 0.8), (0.16, 0.20, 1.5), 0.04)
    rail(p, -2, 2, 1.58)
    p.done()
    p = Piece("BridgeHanger")
    for z in (-0.12, 1.74):
        p.box("frame", at(0, 9.95, z), (0.26, 20.6, 0.14), 0.04)
    p.box("frame", at(0, -0.44, 0.81), (0.34, 0.24, 2.2), 0.06)
    p.done()
    p = Piece("BridgeEnd")  # x 0 meets the bridge, +x is toward the wall
    tread(p, at(0.47, 0, 0.81), 0.90, 1.40)
    for z in (0.045, 1.575):
        p.box("frame", at(0.47, -0.17, z), (0.96, 0.36, 0.13), 0.04)
        p.box("frame", at(0.90, -1.62, z), (0.20, 3.5, 0.20), 0.05)
        p.box("frame", at(0.90, -3.36, z), (0.36, 0.10, 0.36), 0.03)
        handrail(p, [(0.0, 1.07, z), (0.90, 1.07, z), (0.90, -0.1, z)], 0.047)
    p.box("frame", at(0.90, -0.17, 0.81), (0.16, 0.36, 1.5), 0.04)
    for v in (0.55, 1.07):
        handrail(p, [(1.02, -3.4, v), (1.02, 0.9, v), (0.72, 1.07, v)], 0.034)
    for k in range(11):
        p.tube("line", (1.02, -3.1 + k * 0.29, 0.55), (1.02, -3.1 + k * 0.29, 1.07), 0.021, 12)
    p.done()


def flue_duct():
    """Takes the pilot's warmth away. x and z 0 are the middle of its pillar, y the deck: a collar bolted face to
    face on the pillar's own at 7.60, up, across under the ore belt and out through the wall sixteen metres off."""
    p = Piece("FlueDuct")
    y, r, wall = 10.2, 0.32, -16.0
    p.lathe("frame", at(0, 7.60, 0), [(0, 0.0), (0.295, 0.0), (0.295, 0.055), (0.27, 0.07), (0.25, 0.10)], 30)
    for k in range(8):
        bolt_head(p, at(0, 7.66, 0, k * 45) @ at(0.262, 0, 0), 0.016, "steel", 7)
    p.lathe("liner", at(0, 7.60, 0), [(0.235, 0.05), (0.24, 0.16), (0.30, 0.42), (r, 0.52), (r, 0.60)], 30)
    p.pipe("liner", [(0, 8.18, 0), (0, y, 0), (wall - 0.2, y, 0)], r, 1.0, 30)
    for q in ((0, 8.35, 0), (-1.15, y, 0), (-5.4, y, 0), (-9.4, y, 0), (-13.7, y, 0)):
        up = q[0] == 0
        flange(p, q, (q[0] - (0 if up else 1), q[1] + (1 if up else 0), 0), r, "frame")
    for k in range(6):  # a flexible length, so heat does not crack it
        p.lathe("rubber", at(-7.0 - k * 0.13, y, 0, 0, 0, 90), [(r, -0.065), (r + 0.05, -0.025), (r + 0.05, 0.025), (r, 0.065)], 24)
    for x in (-2.15, -4.75):  # hung from both girders of the ore belt
        p.box("frame", at(x, (y + 13.9) / 2 + 0.2, 0), (0.14, 13.9 - y - 0.3, 0.22), 0.04)
        p.box("frame", at(x, 13.80, 0), (0.44, 0.16, 0.44), 0.05)
        clamp(p, at(x, y, 0, 0, 0, 90), r, 0.20, "steel")
    post = -12.97
    p.box("frame", at(post, (7.9 + y - r) / 2, 0), (0.20, y - r - 7.9, 0.24), 0.05)  # a post on the edge of the wall walk
    p.slab("frame", at(post, y - 0.36, 0, 90), soften([(-0.42, -0.10), (0.42, -0.10), (0.42, 0.14), (0.28, 0.14), (0.0, 0.02), (-0.28, 0.14), (-0.42, 0.14)], 0.05), 0.26, 0.03)
    p.box("frame", at(post, 7.78, 0), (0.30, 0.34, 0.44), 0.05)
    clamp(p, at(post, y, 0, 0, 0, 90), r, 0.20, "steel")
    sleeve(p, at(wall + 0.02, y, 0, 0, 0, -90), r)
    return p.done()


# --- rooms, doors, lamps ---------------------------------------------------------------------

def cabin():
    """The mill operator's cabin: the one place in the hall built to a person's size. It hangs on beams from the wall behind."""
    p = Piece("Cabin")
    w, d = 6.0, 3.4
    p.slab("liner", at(0, 0.04, d / 2, 0, UP), rounded(w + 0.2, d + 0.2, 0.45), 0.26, 0.07)
    p.slab("liner", at(0, 2.86, d / 2, 0, UP), rounded(w + 0.5, d + 0.5, 0.60), 0.34, 0.12)
    p.slab("frame", at(0, 3.05, d / 2, 0, UP), rounded(w - 0.4, d - 0.4, 0.40), 0.16, 0.06)
    # Walls: a knee wall with pressed panels, tall windows between round pillars.
    for a, b, long in ((at(0, 0, d - 0.05), 3, w), (at(-w / 2 + 0.05, 0, d / 2, -90), 2, d), (at(w / 2 - 0.05, 0, d / 2, 90), 2, d)):
        pane = (long - 0.5) / b
        moulded(p, "liner", a @ at(0, 1.45, 0), rounded(long - 0.1, 2.75, 0.06, 2), 0.20, [moved(rounded(pane - 0.22, 1.32, 0.20, 5), (k - (b - 1) / 2) * pane, 0.32) for k in range(b)], 0.05)
        for k in range(b):
            x = (k - (b - 1) / 2) * pane
            p.box("window", a @ at(x, 1.77, -0.04), (pane - 0.18, 1.36, 0.03), 0)
            shell(p, "liner_dark", a @ at(x, 0.60, 0.10), (pane - 0.26, 0.58, 0.08), 0.12, 0.03)
    for s in (-1, 1):
        p.cyl("frame", at(s * (w / 2 - 0.12), 1.45, d - 0.12), 0.20, 2.7, 20, 0.03)
    for k in range(3):  # beams back over the wall walk to the ship's side
        x = -2.3 + k * 2.3
        p.slab("frame", at(x, 0, 0, 90), soften([(1.6, -0.06), (-d + 0.1, -0.06), (-d + 0.1, -0.30), (0.1, -0.62), (1.6, -0.86)], 0.10), 0.26, 0.05)
    shell(p, "motor", at(1.6, 3.55, 1.5), (1.7, 0.86, 1.3), 0.20, 0.09)
    vent(p, at(1.6, 3.55, 2.15), 1.2, 0.56, 3, "motor")
    p.pipe("frame", [(0.7, 3.5, 1.4), (0.1, 3.5, 1.4), (0.1, 3.0, 1.4)], 0.13, 0.3, 18)
    p.slab("frame", at(0, 0.62, 0.95, 0, UP), rounded(4.6, 0.75, 0.18), 0.86, 0.06)
    return p.done()


def door():
    """A person's door: 1.1 by 2.2, set in a deep soft-cornered frame that reaches back into the wall, with a lamp over it."""
    p = Piece("Door")
    hole = moved(rounded(1.16, 2.24, 0.16, 5), 0, 1.13)
    moulded(p, "frame", at(0, 0, -0.14), moved(rounded(1.72, 2.80, 0.26, 5), 0, 1.30), 0.76, [hole], 0.06)
    p.box("shadow", at(0, 1.13, -0.30), (1.3, 2.3, 0.05), 0)
    moulded(p, "liner", at(0, 1.13, -0.10), rounded(1.12, 2.20, 0.14, 5), 0.16, [moved(rounded(0.40, 0.46, 0.12, 4), 0, 0.60)], 0.035)
    p.box("window", at(0, 1.73, -0.11), (0.44, 0.50, 0.03), 0)
    shell(p, "liner", at(0, 0.62, -0.01), (0.80, 0.70, 0.05), 0.12, 0.02)
    shell(p, "liner_dark", at(0, 0.16, -0.01), (1.0, 0.18, 0.05), 0.05, 0.02)
    grab(p, at(0.40, 1.10, -0.02, 0, 0, 90), 0.34, 0.09, 0.019)
    p.slab("frame", at(0, 2.60, 0.24, 90), soften([(-0.18, 0.0), (0.10, 0.0), (0.10, 0.20), (-0.04, 0.20)], 0.04), 0.86, 0.03)
    p.box("lamp", at(0, 2.60, 0.32), (0.56, 0.05, 0.14), 0.015)
    p.box("steel", at(0, 0.02, 0.02), (1.3, 0.05, 0.56), 0.015)
    p.done()
    p = Piece("DoorStep")  # from an upper door across to the wall walk
    tread(p, at(0, 0, 0), 1.7, 1.3)
    for x in (-0.80, 0.80):
        p.box("frame", at(x, -0.182, 0), (0.13, 0.34, 1.5), 0.04)
        handrail(p, [(x, 0.0, 0.60), (x, 1.07, 0.60), (x, 1.07, -0.62)], 0.045)
    return p.done()


def wall_door():
    """A bay of side wall that keeps clear of a door in its middle: plate, a service bay each side, a cable run over."""
    r = random.Random(5)
    p = Piece("WallDoor")
    p.box("shadow", at(0, 4.0, -0.38), (BAY, 8.0, 0.1), 0)
    for s in (-1, 1):
        wall_plate(p, r, at(s * 2.38, 1.30, -0.33), 2.55, 2.25, "liner", ("field", "ribs")[s > 0], 0.26)
        service_bay(p, at(s * 2.38, 3.42, -0.33), 2.55, 1.85, ("breakers", "hoses")[s > 0])
        p.box("frame", at(s * 1.0, 1.45, -0.16), (0.22, 2.9, 0.34), 0.05)
    wall_plate(p, r, at(0, 3.72, -0.33), 2.0, 1.25, "liner_dark", "vent", 0.22)
    for k in range(3):
        wall_plate(p, r, at(-2.42 + k * 2.42, 5.78, -0.33), 2.36, 2.70, ("liner", "liner_dark", "liner")[k], ("ribs", "field", "hatch")[k], 0.22)
    trunk(p, (-3.9, 7.50, 0.42), (0.0, 7.50, 0.42), 0.14, 3)
    trunk(p, (0.0, 7.50, 0.42), (3.9, 7.50, 0.42), 0.18, 3)
    for x in (-3.88, 3.88):
        p.box("frame", at(x, 4.0, -0.14), (0.30, 8.0, 0.36), 0.05)
    p.box("frame", at(0, 7.95, 0.0), (BAY, 0.30, 0.62), 0.06)
    return p.done()


def flood():
    """A work light on a yoke, clamped to a rail."""
    p = Piece("Flood")
    p.lathe("frame", at(0, 0.02, 0, 0, 0, 90), [(0.048, -0.07), (0.072, -0.06), (0.072, 0.06), (0.048, 0.07)], 16)
    p.box("frame", at(0, 0.09, 0), (0.12, 0.08, 0.10), 0.02)
    p.pipe("frame", [(-0.27, 0.34, 0), (-0.27, 0.12, 0), (0.27, 0.12, 0), (0.27, 0.34, 0)], 0.022, 0.07, 12)
    q = at(0, 0.34, 0, 0, -24)
    p.slab("motor", q, rounded(0.48, 0.36, 0.08, 5), 0.15, 0.035)
    moulded(p, "frame", q @ at(0, 0, 0.075), rounded(0.50, 0.38, 0.09, 5), 0.05, [rounded(0.39, 0.27, 0.05, 4)], 0.014)
    for k in range(5):
        p.box("motor", q @ at(-0.16 + k * 0.08, 0, -0.095), (0.035, 0.28, 0.07), 0.012)
    p.slab("bulb", q @ at(0, 0, 0.072), rounded(0.40, 0.28, 0.05, 4), 0.01, 0)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.245, 0.34, 0, 0, 0, -90 * s), [(0.05, 0), (0.05, 0.03), (0.035, 0.055), (0, 0.06)], 16)
    return p.done()


def end_wall():
    """The near end: a bulkhead of great plates behind the balcony, with places made for what hangs on it."""
    p = Piece("EndWall")
    r = random.Random(9)
    p.slab("shadow", at(0, 0, -0.6), [(-20.3, -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.3, 0)
    for iy in range(8):
        for ix in range(-5, 5):
            x, y = ix * 4 + 2, iy * 4 + 2 + (0.1 if iy > 1 else 0)
            if (y > 19 and abs(x) > 20 - (y + 2 - 19) * 0.75) or (y > 28 and abs(x) > 7) or (12 < y < 16 and abs(x) < 8) or (iy == 3 and ix == -3):
                continue
            kind = ("field", "ribs", "plain", "field")[(ix * 3 + iy) % 4]
            wall_plate(p, r, at(x, y, -0.44), 3.86, 3.86, "liner" if iy in (0, 2) else "liner_dark", kind, 0.42 if iy == 2 else 0.30)
    for x in (-20.0, -4.0, 4.0, 20.0):
        p.box("frame", at(x, 14.4 if abs(x) < 10 else 9.4, -0.02), (0.60, 29 if abs(x) < 10 else 19.4, 0.44), 0.10)
    for y in (7.2, 11.95, 16.1):
        p.box("frame", at(0, y, -0.05), (39.6, 0.60, 0.44), 0.10)
    shell(p, "liner", at(-11.7, 9.10, 0.10), (1.34, 1.90, 0.32), 0.16, 0.05)  # behind the balcony's switch panel
    # The name goes on a board of its own.
    p.slab("liner_dark", at(0, 14.05, 0.0), octagon(15.4, 3.4, 0.7, 0.2), 0.34, 0.08)
    return p.done()


# --- things people left ----------------------------------------------------------------------

def ribbed(p, mat, sections):
    """A case drawn up from the floor through eight-sided outlines: (wide, deep, corner cut off, height)."""
    rows = []
    for w, d, c, y in sections:
        a, b = w / 2, d / 2
        rows.append([Vector((x, y, z)) for x, z in ((-a + c, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a + c, -b), (-a, -b + c), (-a, b - c))])
    vs = [[p.bm.verts.new(q) for q in r] for r in rows]
    made = [p.bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k])) for a, b in zip(vs, vs[1:]) for k in range(8)]
    made += [p.bm.faces.new(list(reversed(vs[0]))), p.bm.faces.new(vs[-1])]
    p._finish(made, mat, 0.012, "edge")


def strap(p, w, d, c, y):
    """The steel belt that shuts it, and the lever that draws it tight."""
    ribbed(p, "steel", [(w, d, c, y - 0.050), (w + 0.05, d + 0.05, c + 0.012, y - 0.036), (w + 0.05, d + 0.05, c + 0.012, y + 0.036), (w, d, c, y + 0.050)])
    p.slab("frame", at(0, y, d / 2 + 0.035), octagon(0.30, 0.17, 0.03, 0.01), 0.07, 0.014)
    p.slab("red", at(0, y - 0.15, d / 2 + 0.066), soften([(-0.045, -0.20), (0.045, -0.20), (0.030, 0.17), (-0.030, 0.17)], 0.02), 0.030, 0.010)


def crate():
    """A stores case, the big size: thin sheet folded and seamed over a frame, beads pressed in it so that it does not drum, a shallow lid
    that laps over a seal, two skids a fork goes under, and a corner of angle where the next one stands on it."""
    p = Piece("Crate")
    shell(p, "bone", up(0, 0.395, 0), (1.36, 0.92, 0.555), 0.045, 0.004)
    for y in (0.215, 0.555):  # the beads
        shell(p, "bone", up(0, y, 0), (1.372, 0.932, 0.034), 0.051, 0.010)
    shell(p, "frame", up(0, 0.128, 0), (1.372, 0.932, 0.026), 0.049, 0.003)
    shell(p, "rubber", up(0, 0.677, 0), (1.350, 0.910, 0.014), 0.042, 0.002)
    shell(p, "hull", up(0, 0.690, 0), (1.404, 0.964, 0.012), 0.062, 0.003)
    shell(p, "hull", up(0, 0.775, 0), (1.376, 0.936, 0.170), 0.052, 0.006)
    shell(p, "hull", up(0, 0.862, 0), (1.06, 0.62, 0.012), 0.09, 0.005)
    for sx in (-1, 1):
        for z in (-0.02, 0.02):  # a skid of folded sheet, its flange on the floor
            p.box("iron", at(sx * 0.46 + z * 1.6, 0.061, 0), (0.004, 0.114, 0.90), 0.001)
        p.box("iron", at(sx * 0.46, 0.115, 0), (0.068, 0.006, 0.90), 0.002)
        for z in (-1, 1):
            p.box("iron", at(sx * 0.46 + z * 0.062, 0.004, 0), (0.060, 0.008, 0.90), 0.002)
            # Angle on the lid's corners, for the skids of the one above.
            p.box("iron", at(sx * 0.625, 0.888, z * 0.462), (0.124, 0.060, 0.006), 0.002)
            p.box("iron", at(sx * 0.684, 0.888, z * 0.405), (0.006, 0.060, 0.120), 0.002)
    places = [(at(x, 0, s * 0.462, 0 if s > 0 else 180), s) for x in (-0.40, 0.40) for s in (-1, 1)] + [(at(s * 0.682, 0, 0, 90 * s), s) for s in (-1, 1)]
    for q, s in places:  # what holds the lid down: a keep on the lid, a plate on the case, a lever that lies flat
        p.box("steel", q @ at(0, 0.600, 0.007), (0.062, 0.110, 0.004), 0.001)
        p.box("steel", q @ at(0, 0.722, 0.022), (0.050, 0.034, 0.014), 0.004)
        p.slab("steel", q @ at(0, 0.622, 0.017), soften([(-0.022, -0.085), (0.022, -0.085), (0.018, 0.050), (-0.018, 0.050)], 0.008), 0.006, 0.002)
        for e in (-1, 1):
            p.tube("steel", tuple(q @ Vector((e * 0.021, 0.640, 0.021))), tuple(q @ Vector((e * 0.021, 0.722, 0.026))), 0.0032, 8)
            bolt_head(p, q @ at(e * 0.022, 0.560, 0.008, 0, FACE), 0.005, "steel", 8)
    for s in (-1, 1):  # a dished plate at each end with a bar across it, to drag it by
        q = at(s * 0.681, 0.375, 0, 90 * s)
        p.slab("steel", q @ at(0, 0, 0.002), rounded(0.30, 0.17, 0.02), 0.006, 0.002)
        p.slab("shadow", q @ at(0, 0, 0.0055), rounded(0.235, 0.105, 0.03), 0.002, 0)
        grab(p, q @ at(0, 0, 0.004), 0.19, 0.034, 0.008, "steel")
    p.slab("accent", at(0.0, 0.385, 0.4608), rounded(0.34, 0.13, 0.006), 0.0024, 0)
    p.done()


def bin_():
    """An offcut tub: thick pressed plate, wider at the top, a rolled lip, a lid that lies on it, and two bars it is dragged and tipped by."""
    p = Piece("Bin")
    ribbed(p, "grinder", [(0.96, 0.92, 0.16, 0.10), (1.02, 0.98, 0.18, 0.15), (1.20, 1.16, 0.22, 0.88)])
    ribbed(p, "frame", [(1.19, 1.15, 0.22, 0.84), (1.30, 1.26, 0.25, 0.865), (1.30, 1.26, 0.25, 0.925), (1.22, 1.18, 0.23, 0.945)])
    ribbed(p, "hull", [(1.20, 1.16, 0.22, 0.930), (1.20, 1.16, 0.22, 0.975), (0.86, 0.82, 0.16, 1.010)])
    for s in (-1, 1):
        p.box("iron", at(s * 0.32, 0.055, 0), (0.20, 0.11, 1.00), 0.025)
        # One broad rib down each face, and a bar in two stout ears.
        p.slab("grinder", at(0, 0.50, s * 0.545, 0 if s > 0 else 180, -7.0), octagon(0.40, 0.56, 0.08, 0.02), 0.07, 0.02)
        for u in (-0.27, 0.27):
            p.slab("iron", at(s * 0.60, 0.62, u), soften([(-0.09, -0.10), (0.02 + 0.09 * s, -0.05), (0.02 + 0.09 * s, 0.05), (-0.09, 0.10)] if s > 0 else [(0.09, 0.10), (-0.11, 0.05), (-0.11, -0.05), (0.09, -0.10)], 0.02), 0.05, 0.012)
        p.tube("steel", (s * 0.655, 0.62, -0.30), (s * 0.655, 0.62, 0.30), 0.024, 16)
    grab(p, at(0, 1.005, 0, 0, UP), 0.30, 0.05, 0.018, "steel")
    p.done()


def lockers():
    """Four lockers let into one casting: narrow eight-cornered doors, each with a lever that lies flat."""
    p = Piece("Lockers")
    p.slab("hull", at(0, 1.02, -0.02), octagon(2.40, 1.92, 0.14, 0.03), 0.40, 0.03)
    p.box("iron", at(0, 0.055, -0.02), (2.28, 0.11, 0.38), 0.03)
    for k in range(4):
        q = at(-0.87 + k * 0.58, 1.02, 0.18)
        p.slab("rubber", q @ at(0, 0, 0.004), octagon(0.55, 1.76, 0.10, 0.02), 0.012, 0)
        p.slab("liner" if k != 2 else "liner_dark", q @ at(0, 0, 0.030), octagon(0.52, 1.73, 0.10, 0.02), 0.055, 0.016)
        p.slab("hull", q @ at(0, 0.50, 0.060), octagon(0.34, 0.40, 0.07, 0.02), 0.016, 0.005)
        p.slab("bone", q @ at(0, 0.60, 0.0695), rounded(0.20, 0.075, 0.012, 2), 0.004, 0)
        p.slab("iron", q @ at(0.14, -0.06, 0.060), octagon(0.12, 0.34, 0.03, 0.01), 0.018, 0.006)
        p.slab("red", q @ at(0.14, -0.04, 0.076), soften([(-0.022, -0.12), (0.022, -0.12), (0.028, 0.13), (-0.028, 0.13)], 0.012), 0.022, 0.007)
    return p.done()


if __name__ == "__main__":
    start(soft=0.045, grid=0.5, near=0.9)
    ore(), catwalk(), platform(), railing(), torn(), waymark(), stairs(), bridge(), cabin(), door(), highbay(), lightbar(), flood(), crate(), bin_(), lockers()
    shapes.GRID = 1.2  # the great things: fewer cuts, there are many of them and most are seen from far off
    for k in range(4):
        deck(f"Deck{k}", 40 + k)
    for k in range(3):
        for turned in (False, True):
            wall_lower(f"WallLower{k + 3 * turned}", 21 + k + 30 * turned, turned)
            wall_upper(f"WallUpper{k + 3 * turned}", k + 30 * turned, turned)
    frame(), wall_door(), shoulder_window(), shoulder_solid(), crown(), mill(), feed(), stator(), crane(), belt(), flue_duct(), swag(), end_wall()
    export(sys.argv[sys.argv.index("--") + 1])
