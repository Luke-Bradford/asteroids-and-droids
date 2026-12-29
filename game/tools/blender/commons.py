"""The commons: where the crew lived. Smooth, pale and quiet, and a century out of care.

blender --background --factory-startup --python tools/blender/commons.py -- <out.glb>
"""
import bisect
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector  # noqa: E402
from parts import bend, grab, hatch, lofted, moved, moulded, rounded, shell, soften, bolt_head  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

BAY, WIDE, HIGH = 5.0, 14.0, 15.0
UP = -90  # pitch that lays a flat shape down with its face up
rnd = random.Random(11)


def curve(t):
    """The vault, t from 0 at the right-hand floor to 1 at the left."""
    a = math.pi * t
    c, s = math.cos(a), math.sin(a)
    e = 0.62
    return Vector((WIDE * math.copysign(abs(c) ** e, c), HIGH * abs(s) ** e, 0))


# The same line by the metre, so that every piece of it bends evenly and none shows a flat.
LINE = [curve(k / 6000) for k in range(6001)]
RUN = [0.0]
for _a, _b in zip(LINE, LINE[1:]):
    RUN.append(RUN[-1] + (_b - _a).length)
LONG = RUN[-1]
GLASS = 14.0  # how far up the left-hand wall the windows go
HALF = BAY / 2 - 0.40  # from the middle of a bay to the flank of a rib


def on(s, d=0.0, z=0.0):
    """A point s metres along the vault from the right-hand floor, d metres in from its skin."""
    s = min(max(s, 0.0), LONG)
    k = min(max(bisect.bisect_left(RUN, s), 1), len(RUN) - 1)
    q = LINE[k - 1].lerp(LINE[k], (s - RUN[k - 1]) / max(1e-9, RUN[k] - RUN[k - 1]))
    way = (LINE[min(k + 25, len(LINE) - 1)] - LINE[max(k - 25, 0)]).normalized()
    return q + Vector((-way.y, way.x, 0)) * d + Vector((0, 0, z))


def laid(p, s0, s1, draw, every=0.4):
    """draw(length) works on a flat sheet: x along the vault, y along the room, z into it. This lays it on the skin."""
    bend(p, lambda: draw(s1 - s0), lambda q: on((s0 + s1) / 2 + q.x, q.z, q.y), every)


def rib():
    """A structural rib in one clean sweep, broad and round, swelling where it meets the floor, a line of light let into each flank."""
    p = Piece("Rib")
    side = [(0.36, -0.1), (0.36, 0.44), (0.335, 0.47), (0.325, 0.50), (0.325, 0.56), (0.335, 0.59), (0.36, 0.62), (0.355, 0.70), (0.33, 0.78), (0.28, 0.86), (0.20, 0.92), (0.10, 0.945)]
    ring = side + [(-z, d) for z, d in reversed(side)]

    def section(s, grow=0.0):
        y = on(s).y
        k = 1 + 0.42 * math.exp(-y / 0.42)
        return [on(s, d + (k - 1) * 0.30 * (d > 0) + grow, (z + math.copysign(grow, z)) * k) for z, d in ring]
    joints = [0.0, LONG * 0.18, LONG * 0.39, LONG * 0.61, LONG * 0.82, LONG]
    for a, b in zip(joints, joints[1:]):  # in lengths, so each joint shows as a fine seam
        n = 18
        lofted(p, "ceramic", [section(a + 0.012 + (b - a - 0.024) * k / n) for k in range(n + 1)])
    for a in joints[1:-1]:
        lofted(p, "shadow", [section(a + k * 0.06, -0.02) for k in (-1, 0, 1)])
    n = 84
    for z in (-1, 1):
        rows = []
        for k in range(n + 1):
            s = 2.4 + (LONG - 4.8) * k / n
            rows.append([on(s, d, z * w) for w, d in ((0.30, 0.505), (0.343, 0.505), (0.343, 0.555), (0.30, 0.555))])
        lofted(p, "strip", rows)
    return p.done()


def skirt(p, x, z0=-9.0, z1=9.0):
    """Where a wall comes down: the wall turned out in one sweep to the floor, a line of light lying in the turn. x: 1 or -1."""
    line = [(13.95, 0.0), (13.16, 0.0), (13.16, 0.09), (13.34, 0.15), (13.52, 0.30), (13.60, 0.33), (13.70, 0.30), (13.95, 0.30)]
    line = soften([(x * a, b) for a, b in line], [0.0, 0.03, 0.04, 0.16, 0.05, 0.03, 0.03, 0.0], 5)
    z0, z1 = max(z0, -HALF), min(z1, HALF)
    p.slab("ceramic", at(0, 0, (z0 + z1) / 2), line, z1 - z0, 0.03)
    p.box("strip", at(x * 13.70, 0.315, (z0 + z1) / 2), (0.07, 0.02, z1 - z0 - 0.2), 0.006)


# Where the crew's lock opens off the garden: how far off the middle of its bay on either side, and how high.
DOOR = (-1.36, 1.36)
LINTEL = 3.30


def skin(name, window, way=False, low_too=True):
    """The skin between two ribs: broad soft pads with a dark gap between, and on one side glass from the seat to the shoulder.
    `low_too`: with the wall under the gallery, which quarters.py draws otherwise now."""
    p = Piece(name)

    def pad(s0, s1, wide=1, deep=0.15, corner=0.34):
        w = HALF * 2 / wide
        for k in range(wide):
            laid(p, s0 + 0.025, s1 - 0.025, lambda h, k=k: shell(p, "ceramic", at(0, (k + 0.5) * w - HALF, deep / 2), (h, w - 0.05, deep), corner, 0.07))
    top = LONG - GLASS if window else LONG
    if way:
        laid(p, LINTEL, top, lambda h: p.box("shadow", at(0, 0, -0.15), (h, BAY, 0.1), 0), 0.6)
        for a, b in ((-BAY / 2, DOOR[0] + 0.1), (DOOR[1] - 0.1, BAY / 2)):
            laid(p, 0, LINTEL, lambda h, a=a, b=b: p.box("shadow", at(0, (a + b) / 2, -0.15), (h, b - a, 0.1), 0), 0.6)
    else:
        laid(p, 0, top, lambda h: p.box("shadow", at(0, 0, -0.15), (h, BAY, 0.1), 0), 0.6)
    # The right-hand wall. Under the gallery there is a shelf let into it, lit from above.
    niche = rounded(0.62, 2.6, 0.30, 7)

    def low(h):
        moulded(p, "ceramic", at(0, 0, 0.09), rounded(h, HALF * 2 - 0.05, 0.34, 6), 0.18, [moved(niche, 0.02, 0)], 0.055)
        shell(p, "stone", at(0.02, 0, -0.02), (0.74, 2.72, 0.02), 0.30, 0)
        for y, r, tall, mat in ((-0.88, 0.055, 0.24, "ceramic"), (-0.70, 0.045, 0.13, "copper"), (-0.10, 0.065, 0.17, "ceramic"), (0.62, 0.040, 0.10, "ceramic"), (0.74, 0.040, 0.10, "ceramic")):
            p.lathe(mat, at(-0.29, y, 0.07, 0, 0, -90), [(0, 0), (r * 0.8, 0), (r, tall * 0.3), (r * 0.9, tall * 0.8), (r * 0.6, tall), (0, tall)], 18)
        for k in range(5):  # books, one fallen against the rest
            p.box("cloth" if k % 2 else "bronze", at(-0.19 + (k * 7 % 3) * 0.008, 0.18 + k * 0.045 + (0.035 if k == 4 else 0), 0.07, 0, 0, 14 if k == 4 else 0), (0.20 + (k * 7 % 3) * 0.016, 0.034, 0.13), 0.004)
        p.box("strip", at(0.29, 0, 0.03), (0.03, 2.0, 0.05), 0.01)
    if not low_too:
        pass
    elif way:  # a pad each side of the way through, one over it, and a deep soft frame round it with a light let into its head
        for a, b in ((-HALF, DOOR[0]), (DOOR[1], HALF)):
            laid(p, 0.385, 3.595, lambda h, a=a, b=b: shell(p, "ceramic", at(0, (a + b) / 2, 0.075), (h, b - a - 0.05, 0.15), 0.20, 0.06), 0.3)
        moulded(p, "ceramic", at(13.80, 0, 0, -90), moved(rounded(2.70, 2.98, 0.62, 8), 0, 1.35), 0.50, [moved(rounded(2.10, 2.50, 0.42, 7), 0, 1.25)], 0.09)
        # A tread across its foot, dished by sixty years of one pair of boots after another.
        p.slab("steel", at(13.62, 0, 0), soften([(-0.52, -0.02), (0.60, -0.02), (0.60, 0.035), (-0.40, 0.035), (-0.52, 0.0)], 0.01, 2), 2.26, 0.006)
        laid(p, 2.86, 3.62, lambda h: shell(p, "ceramic", at(0, 0, 0.075), (h, 2.6, 0.15), 0.20, 0.06), 0.2)
    else:
        laid(p, 0.36, 3.62, low, 0.3)
    pad(5.24, 9.2, 2)
    pad(9.2, 13.2, 2)
    if not low_too:
        pass
    elif way:
        skirt(p, 1, -HALF, DOOR[0]), skirt(p, 1, DOOR[1], HALF)
    else:
        skirt(p, 1)
    # Overhead, in wide shallow pads: a soft ceiling.
    end, n = LONG - 13.2 if not window else LONG - GLASS, 5
    for k in range(n):
        pad(13.2 + (end - 13.2) * k / n, 13.2 + (end - 13.2) * (k + 1) / n, 1, 0.13, 0.5)
    if not window:
        pad(LONG - 13.2, LONG - 9.2, 2)
        pad(LONG - 9.2, LONG - 5.0, 2)
        pad(LONG - 5.0, LONG - 0.36, 2)
        skirt(p, -1)
        return p.done()
    # Two great panes to a bay in one moulded frame, corners as round as a porthole's.
    a, b = LONG - GLASS, LONG - 0.66
    h = b - a
    tall = (h - 0.66) / 2

    def frame(_):
        holes = [moved(rounded(tall, HALF * 2 - 0.42, 0.62, 8), x, 0) for x in (-(tall + 0.22) / 2, (tall + 0.22) / 2)]
        moulded(p, "ceramic", at(0, 0, 0.12), rounded(h, HALF * 2 + 0.06, 0.08, 3), 0.30, holes, 0.085)
        for hole in holes:  # a dark seal round each pane
            inner = [(sum(q[0] for q in hole) / len(hole) + (x - sum(q[0] for q in hole) / len(hole)) * 0.975, y * 0.97) for x, y in hole]
            moulded(p, "shadow", at(0, 0, 0.02), [(x * 1.0, y * 1.0) for x, y in hole], 0.06, [inner], 0.012)
        p.box("glass", at(0, 0, 0.02), (h - 0.2, HALF * 2 - 0.2, 0.02), 0)
    laid(p, a, b, frame, 0.3)
    return p.done()


def sill():
    """The window seat: one long moulding under the glass at sitting height, padded, the floor lit from beneath it."""
    p = Piece("Sill")
    line = [(-13.95, 0.0), (-13.02, 0.0), (-12.98, 0.12), (-12.70, 0.20), (-12.66, 0.37), (-12.80, 0.41), (-13.42, 0.40), (-13.56, 0.72), (-13.95, 0.76)]
    p.slab("ceramic", at(), soften(line, [0, 0.03, 0.08, 0.08, 0.07, 0.05, 0.10, 0.10, 0], 5), HALF * 2 - 0.04, 0.05)
    for k in range(3):
        w = (HALF * 2 - 0.16) / 3
        shell(p, "cloth", at(-13.08, 0.425, (k - 1) * w, 90, 0, 0) @ at(0, 0, 0, 0, UP), (w - 0.03, 0.62, 0.09), 0.10, 0.04)
    p.box("strip", at(-12.90, 0.135, 0, 0, 0, 14), (0.06, 0.02, HALF * 2 - 0.5), 0.005)
    return p.done()


def floor(name="Floor", way=None):
    """`way`: which column of tiles is left out, for a way down."""
    p = Piece(name)
    for a, b in ([(-14, 14)] if way is None else [(-14, way * 2.2), (way * 2.2 + 2.2, 14)]):
        p.box("frame", at((a + b) / 2, -0.1030, 0), (b - a, 0.2, BAY), 0)  # grouted nearly flush: a deep joint gathers dust, and shows teeth in low sun
    if way is not None:  # a lip of steel round the hole
        for x in (way * 2.2, way * 2.2 + 2.2):
            p.box("steel", at(x, -0.10, 0), (0.05, 0.21, BAY), 0.004)
        for z in (-BAY / 2, BAY / 2):
            p.box("steel", at(way * 2.2 + 1.1, -0.10, z), (2.2, 0.21, 0.05), 0.004)
    for ix in range(-6, 6):
        for iz in (-1, 1) if ix != way else ():
            p.box("stone", at(ix * 2.2 + 1.1, -0.05, iz * BAY / 4), (2.190, 0.1, BAY / 2 - 0.010), 0.004, "stone")
    for s in (-1, 1):
        p.box("stone", at(s * 13.6, -0.05, 0), (0.78, 0.1, BAY), 0.0, "stone")
        p.box("bronze", at(s * 9.0, -0.002, 0), (0.24, 0.02, BAY), 0)
        p.box("strip", at(s * 9.0, 0.004, 0), (0.10, 0.016, BAY - 0.02), 0)
    return p.done()


def balcony():
    """Five metres of gallery grown out of the wall: a deep soft edge, glass over an upstand, a fat rail, light washing down."""
    p = Piece("Balcony")
    edge = [(-0.45, 0.0), (3.05, 0.0), (3.14, 0.30), (3.36, 0.32), (3.52, 0.10), (3.50, -0.30), (3.10, -0.58), (2.2, -0.70), (0.9, -0.92), (0.05, -1.42), (-0.45, -1.60)]
    p.slab("ceramic", at(), soften(edge, [0, 0.06, 0.08, 0.10, 0.22, 0.24, 0.30, 0.5, 0.6, 0.4, 0], 6), BAY, 0)
    p.box("stone", at(1.32, 0.012, 0), (3.36, 0.024, BAY - 0.03), 0.006, "stone")
    p.box("shadow", at(2.72, -0.632, 0, 0, 0, 13), (0.24, 0.03, BAY - 0.3), 0.01)
    p.box("strip", at(2.72, -0.645, 0, 0, 0, 13), (0.13, 0.03, BAY - 0.4), 0.01)
    for z in (-1.25, 1.25):
        shell(p, "glass", at(3.25, 0.69, z, 90), (BAY / 2 - 0.10, 0.78, 0.022), 0.06, 0)
    for z in (-2.5, 0.0):
        p.slab("bronze", at(3.25, 0.30, z), soften([(-0.05, -0.05), (0.05, -0.05), (0.03, 0.78), (-0.03, 0.78)], 0.015), 0.05, 0.012)
    rail = [(0.055 * math.cos(k * math.tau / 20), 0.045 * math.sin(k * math.tau / 20)) for k in range(20)]
    p.slab("bronze", at(3.25, 1.10, 0), rail, BAY, 0)
    return p.done()


def halo():
    """The light the whole room was built round: two great rings hung in the vault."""
    p = Piece("Halo")
    for r, y, tilt in ((4.6, 0.0, 5), (3.1, -1.3, -7)):
        w = at(0, y, 0, 0, tilt, tilt * 0.6)
        p.lathe("ceramic", w, [(r + 0.24 * math.cos(k * math.tau / 14), 0.13 * math.sin(k * math.tau / 14)) for k in range(15)], 80)
        p.lathe("strip", w, [(r - 0.12, -0.105), (r - 0.10, -0.145), (r + 0.10, -0.145), (r + 0.12, -0.105)], 80)
        for a in range(3):
            q = w @ at(0, 0, 0, a * 120 + tilt * 6) @ Vector((r, 0.1, 0))
            p.tube("bronze", q, (q.x * 0.5, 4.36, q.z * 0.5), 0.022, 10)
            p.lathe("ceramic", at(q.x * 0.5, 4.36, q.z * 0.5), [(0.0, -0.10), (0.07, -0.09), (0.12, -0.02), (0.17, 0.08)], 18)
    return p.done()


def tree():
    """The garden: a round bed with a seat about it, and the tree they kept, long dead."""
    p = Piece("Garden")
    p.lathe("ceramic", at(), [(2.84, 0.0), (2.90, 0.10), (3.02, 0.22), (3.30, 0.30), (3.56, 0.32), (3.66, 0.35), (3.69, 0.40), (3.64, 0.445), (3.54, 0.455), (3.08, 0.44), (3.00, 0.46), (2.95, 0.54), (2.90, 0.60), (2.83, 0.625), (2.76, 0.60), (2.72, 0.52), (2.70, 0.30)], 72)
    p.lathe("strip", at(), [(3.30, 0.292), (3.42, 0.302)], 72)
    p.lathe("bronze", at(), [(2.80, 0.05), (2.98, 0.05), (3.00, 0.0)], 72)
    for k in range(6):  # pads to sit on, and one place where somebody took theirs away
        if k != 2:
            bend(p, lambda: shell(p, "cloth", at(0, 0, 0), (3.2, 0.48, 0.09), 0.12, 0.04), lambda q, k=k: Vector(((3.32 + q.y) * math.cos(k * math.tau / 6 + 0.3 + q.x / 3.32), 0.475 + q.z, (3.32 + q.y) * math.sin(k * math.tau / 6 + 0.3 + q.x / 3.32))), 0.3)
    p.lathe("soil", at(), [(2.76, 0.40), (1.8, 0.47), (0.7, 0.58), (0, 0.62)], 40)

    def grow(q, way, r, long, deep):
        pts, w = [q], Vector(way).normalized()
        for k in range(4):
            w = (w + Vector((rnd.uniform(-0.30, 0.30), rnd.uniform(-0.05, 0.22), rnd.uniform(-0.30, 0.30)))).normalized()
            pts.append(pts[-1] + w * long / 4)
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            r0, r1 = r * (1 - k * 0.12), r * (1 - (k + 1) * 0.12)
            h = (b - a).length
            p.lathe("bark", aim(a, b), [(r0, -h / 2 - r0 * 0.2), (r1, h / 2 + r1 * 0.2)], max(5, int(12 - deep * 2)))
        if deep >= 5:
            return
        for k in range(3 if deep < 3 else 2):
            t = pts[-1] if k == 0 else pts[rnd.choice((2, 3))]
            grow(t, w + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.1, 0.45), rnd.uniform(-0.9, 0.9))), r * rnd.uniform(0.48, 0.62), long * rnd.uniform(0.62, 0.80), deep + 1)

    grow(Vector((0, 0.5, 0)), (0.12, 1, 0.05), 0.26, 2.5, 0)
    for k in range(9):
        a = k * 0.7
        p.pipe("bark", [(0.1 * math.cos(a), 0.9, 0.1 * math.sin(a)), (0.45 * math.cos(a), 0.66, 0.45 * math.sin(a)), (rnd.uniform(0.9, 1.5) * math.cos(a + 0.2), 0.48, 1.2 * math.sin(a + 0.2))], 0.055, 0.2, 7)
    return p.done()


def litter():
    """Leaves gone to paper, over the bed and the floor about it."""
    p = Piece("Litter")
    slot = p._slot("bark")
    for k in range(700):
        a, r = rnd.uniform(0, math.tau), 1.0 + abs(rnd.gauss(0, 2.6))
        y = 0.60 - 0.05 * r if r < 2.7 else 0.012
        if 2.7 < r < 3.7:
            y = 0.63 if r < 2.95 else 0.53
        w = at(r * math.cos(a), y + rnd.uniform(0, 0.02), r * math.sin(a), rnd.uniform(0, 360), rnd.uniform(-14, 14), rnd.uniform(-14, 14))
        v = [p.bm.verts.new(w @ Vector(q)) for q in ((-0.05, 0, 0), (0, 0.008, 0.022), (0.055, 0, 0), (0, 0.008, -0.022))]
        f = p.bm.faces.new(v)
        f.material_index = slot
    return p.done()


def leaf(p, w, slot, size):
    """One leaf, folded along its rib and curled a little at the tip."""
    v = [p.bm.verts.new(w @ (Vector(q) * size)) for q in ((0, 0, 0), (0.028, 0.012, 0.026), (0.072, 0.010, 0.024), (0.12, -0.012, 0), (0.072, 0.010, -0.024), (0.028, 0.012, -0.026))]
    for half in ((v[0], v[1], v[2], v[3]), (v[0], v[3], v[4], v[5])):
        f = p.bm.faces.new(half)
        f.material_index, f.smooth = slot, True


def creeper():
    """What the garden did when nobody cut it back: out over the floor, as far as the water went."""
    p = Piece("Creeper")
    slot = p._slot("leaf")
    for k in range(34):
        a = rnd.uniform(0, math.tau)
        turn = a
        line = [Vector((d * math.cos(a), y, d * math.sin(a))) for d, y in ((2.6, 0.44), (2.84, 0.645), (3.10, 0.56), (3.70, 0.50), (3.80, 0.25), (3.95, 0.03))]
        for _ in range(rnd.randint(6, 24)):
            turn += rnd.uniform(-0.5, 0.5)
            line.append(line[-1] + Vector((math.cos(turn), 0, math.sin(turn))) * 0.32 + Vector((0, rnd.uniform(-0.01, 0.012), 0)))
            line[-1].y = max(0.015, line[-1].y)
        p.pipe("bark", line, rnd.uniform(0.008, 0.022), 0.08, 5)
        for q in line[3:]:
            for _ in range(rnd.randint(1, 5)):
                leaf(p, at(q.x + rnd.uniform(-0.12, 0.12), q.y + rnd.uniform(0.0, 0.07), q.z + rnd.uniform(-0.12, 0.12), rnd.uniform(0, 360), rnd.uniform(-30, 30), rnd.uniform(-10, 40)), slot, rnd.uniform(0.7, 1.7))
    p.done()
    for n in range(2):
        p = Piece(f"Trail{n}")  # five metres of it, hanging over the gallery's edge
        slot = p._slot("leaf")
        for k in range(30):
            z, d = rnd.uniform(-2.4, 2.4), abs(rnd.gauss(0, 1.3)) + 0.3
            line = [Vector((2.6, 0.04, z + rnd.uniform(-0.4, 0.4))), Vector((3.02, 0.10, z)), Vector((3.24, 0.36, z)), Vector((3.56, 0.12, z)), Vector((3.56, -0.3, z))]
            while line[-1].y > -d:
                line.append(line[-1] + Vector((rnd.uniform(-0.03, 0.03), -0.22, rnd.uniform(-0.05, 0.05))))
            p.pipe("bark", line, rnd.uniform(0.005, 0.012), 0.06, 5)
            for q in line:
                for _ in range(rnd.randint(1, 4)):
                    leaf(p, at(q.x + rnd.uniform(-0.05, 0.08), q.y + rnd.uniform(-0.1, 0.1), q.z + rnd.uniform(-0.1, 0.1), rnd.uniform(0, 360), rnd.uniform(-60, 30), rnd.uniform(-70, 0)), slot, rnd.uniform(0.6, 1.4))
        p.done()


def seat():
    """A long couch poured in one piece and fixed to the floor, its cushions gone thin."""
    p = Piece("Couch")
    body = [(-0.42, 0.07), (0.34, 0.07), (0.50, 0.17), (0.51, 0.29), (-0.10, 0.27), (-0.34, 0.80), (-0.50, 0.89), (-0.63, 0.80), (-0.60, 0.22)]
    p.slab("ceramic", at(), soften(body, [0.06, 0.10, 0.09, 0.06, 0.12, 0.10, 0.12, 0.12, 0.16], 6), 3.10, 0.05)
    arm = soften([(-0.62, 0.07), (0.44, 0.07), (0.53, 0.30), (0.46, 0.60), (-0.30, 0.66), (-0.62, 0.62)], [0.12, 0.12, 0.14, 0.16, 0.2, 0.2], 7)
    for s in (-1, 1):
        p.slab("ceramic", at(0, 0, s * 1.60), arm, 0.20, 0.08)
    p.box("bronze", at(-0.05, 0.05, 0), (0.70, 0.1, 3.0), 0.02)
    for k in range(3):
        z = -1.0 + k * 1.0
        shell(p, "cloth", at(0.17, 0.375, z, rnd.uniform(-1.5, 1.5)) @ at(0, 0, 0, 0, UP), (0.68, 0.97, 0.16), 0.13, 0.065)
        shell(p, "cloth", at(-0.24, 0.62, z, 90, -23, rnd.uniform(-1.5, 1.5)), (0.97, 0.46, 0.16), 0.13, 0.065)
    p.done()
    p = Piece("Table")
    p.lathe("ceramic", at(), [(0.31, 0.0), (0.31, 0.03), (0.24, 0.055), (0.12, 0.12), (0.075, 0.28), (0.07, 0.48), (0.13, 0.62), (0.32, 0.685), (0.58, 0.70), (0.635, 0.715), (0.645, 0.733), (0.63, 0.748), (0.60, 0.75), (0, 0.75)], 52)
    p.lathe("bronze", at(), [(0.0, 0.0), (0.35, 0.0), (0.35, 0.014), (0.30, 0.02)], 36)
    for k in range(6):
        bolt_head(p, at(0, 0.012, 0, k * 60) @ at(0.33, 0, 0), 0.009, "bronze")
    p.done()


def round_box(p, mat, where, w, d, corner, line):
    """A tub or a plinth of round-cornered plan: line gives (how far outside w by d, height) from the bottom up."""
    lofted(p, mat, [[where @ Vector((x, y, z)) for x, z in rounded(w + o * 2, d + o * 2, max(0.02, corner + o), 8)] for o, y in line], True, None)


def furniture():
    """What stands along the walls, at the crew's own sizes, every piece fixed to the floor."""
    p = Piece("Planter")
    round_box(p, "bronze", at(), 2.2, 0.62, 0.30, [(0.0, 0.0), (0.0, 0.09)])
    outside = [(0.0, 0.06), (0.05, 0.08), (0.11, 0.16), (0.15, 0.34), (0.17, 0.48), (0.165, 0.53), (0.13, 0.555), (0.08, 0.55), (0.05, 0.51), (0.04, 0.42)]
    lofted(p, "ceramic", [[Vector((x, y, z)) for x, z in rounded(2.2 + o * 2, 0.62 + o * 2, 0.30 + o, 8)] for o, y in outside])
    rows = [[Vector((x, y, z)) for x, z in rounded(2.3 * k, 0.72 * k, 0.35 * k, 8)] for k, y in ((1.0, 0.45), (0.6, 0.50), (0.1, 0.52))]
    lofted(p, "soil", rows, True, (0, 50, 0))
    slot = p._slot("leaf")
    for k in range(15):  # what it grew, dry on the stem
        x, z, h = rnd.uniform(-1.0, 1.0), rnd.uniform(-0.2, 0.2), rnd.uniform(0.3, 0.95)
        lean = Vector((rnd.uniform(-0.35, 0.35), 0, rnd.uniform(-0.25, 0.25)))
        line = [Vector((x, 0.44, z)), Vector((x, 0.50 + h * 0.5, z)) + lean * 0.25, Vector((x, 0.50 + h, z)) + lean, Vector((x, 0.44 + h * 0.86, z)) + lean * 1.9]
        p.pipe("bark", line, rnd.uniform(0.007, 0.014), 0.14, 6)
        for _ in range(rnd.randint(3, 9)):
            q = line[1].lerp(line[2], rnd.random()) if rnd.random() < 0.6 else line[2].lerp(line[3], rnd.random())
            leaf(p, at(q.x, q.y, q.z, rnd.uniform(0, 360), rnd.uniform(-30, 30), rnd.uniform(-75, -20)), slot, rnd.uniform(1.0, 1.9))
    p.done()
    p = Piece("Bench")
    shell(p, "ceramic", at(0, 0.355, 0, 0, UP), (1.96, 0.52, 0.11), 0.25, 0.05)
    shell(p, "cloth", at(0, 0.425, 0, 0, UP), (1.80, 0.40, 0.07), 0.19, 0.03)
    for x in (-0.62, 0.62):
        round_box(p, "ceramic", at(x, 0, 0), 0.14, 0.26, 0.06, [(0.07, 0.0), (0.05, 0.03), (0.0, 0.10), (0.0, 0.22), (0.05, 0.32)])
        round_box(p, "bronze", at(x, 0, 0), 0.32, 0.44, 0.10, [(0.0, 0.0), (0.0, 0.012)])
        for u in (-0.13, 0.13):
            for v in (-0.18, 0.18):
                bolt_head(p, at(x + u, 0.01, v), 0.009, "bronze")
    p.done()
    # The galley: four metres of counter at 0.9, a basin, a tap, cupboards you would want to open.
    p = Piece("Counter")
    wide = 3.9
    p.box("bronze", at(0, 0.05, -0.05), (wide - 0.2, 0.10, 0.50), 0.01)
    p.slab("ceramic", at(0, 0.47, 0, 0, UP), rounded(wide, 0.66, 0.12, 6), 0.76, 0.05)
    bowl = moved(rounded(0.62, 0.38, 0.16, 7), -0.9, -0.02)
    moulded(p, "stone", at(0, 0.875, 0, 0, UP), rounded(wide + 0.05, 0.72, 0.14, 7), 0.05, [bowl], 0.02)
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


def doorway(name="Portal", leaves=True):
    """A door for people: a tall soft-cornered portal, light all round it."""
    p = Piece(name)

    def arch(w, h, r, n=9):
        """From the floor on the right, up, over and down to the floor on the left."""
        pts = [(w, 0.0)] + [(w - r + r * math.cos(q), h - r + r * math.sin(q)) for q in [math.pi / 2 * k / n for k in range(n + 1)]]
        return pts + [(-x, y) for x, y in reversed(pts)]

    def band(mat, z, deep, a, b, soft):
        p.slab(mat, at(0, 0, z), a + b[::-1], deep, soft)
    band("ceramic", 0.10, 0.52, arch(1.92, 3.62, 0.92), arch(1.43, 3.13, 0.77), 0.11)
    band("strip", 0.17, 0.10, arch(1.435, 3.135, 0.775), arch(1.385, 3.085, 0.735), 0)
    band("ceramic", 0.02, 0.30, arch(1.45, 3.15, 0.79), arch(1.35, 3.05, 0.70), 0.03)
    if not leaves:
        return p.done()
    for s in (-1, 1):
        line = [(s * 0.012, 0.01), (s * 1.345, 0.01), (s * 1.345, 2.35), (s * 1.14, 2.84), (s * 0.65, 3.045), (s * 0.012, 3.045)]
        p.slab("ceramic", at(0, 0, -0.03), soften(line, [0.0, 0.0, 0.3, 0.3, 0.3, 0.0], 5), 0.12, 0.03)
        shell(p, "ceramic", at(s * 0.68, 1.62, 0.035), (0.86, 2.0, 0.05), 0.28, 0.022)
        shell(p, "bronze", at(s * 0.13, 1.12, 0.05), (0.07, 0.62, 0.05), 0.03, 0.018)
        shell(p, "bronze", at(s * 0.68, 0.16, 0.035), (1.24, 0.22, 0.02), 0.05, 0.006)
    shell(p, "shadow", at(1.67, 1.25, 0.365), (0.17, 0.30, 0.03), 0.05, 0.010)
    return p.done()


def kept():
    """What the crew left behind on purpose. Forty-one hooks and forty cups, all furred with dust; a cloth folded on the counter with the
    ring of a wet cup beside it. Drawn where the counter stands, bay 4: Cups in the room's own space, Kept on the counter's."""
    keep = random.Random(41)
    p = Piece("Cups")

    def rail(h):
        for row in range(3):
            x = -0.20 + row * 0.20
            p.box("bronze", at(x + 0.050, 0, 0.196), (0.030, 2.52, 0.014), 0.004)
            for k in range(14 - (row == 2)):
                y = (k - 6.5) * 0.178
                p.pipe("bronze", [(x + 0.052, y, 0.20), (x + 0.050, y, 0.226), (x + 0.066, y, 0.240)], 0.0035, 0.006, 8)
                if (row, k) == (1, 4):
                    continue  # the one that stands at the last door
                swing = keep.uniform(-13, 13)
                w = at(x - 0.036, y, 0.252, 0, 0, -90) @ at(0, 0, 0, keep.uniform(-24, 24), 0, swing)
                p.lathe("bone", w, [(0, -0.044), (0.026, -0.044), (0.034, -0.030), (0.037, 0.040), (0.033, 0.040), (0.029, -0.026), (0, -0.030)], 18)
                p.pipe("bone", [w @ Vector((-0.033, 0.024, 0)), w @ Vector((-0.062, 0.018, 0)), w @ Vector((-0.062, -0.016, 0)), w @ Vector((-0.033, -0.022, 0))], 0.0055, 0.016, 8)
    laid(p, 0.94, 1.60, rail, 0.3)
    p.done()
    p = Piece("Kept")
    top = 0.902
    shell(p, "cloth", at(0.02, top + 0.005, 0.08, 3, 0, 0) @ at(0, 0, 0, 0, UP), (0.80, 0.40, 0.010), 0.03, 0.004)
    shell(p, "cloth", at(0.21, top + 0.014, 0.08, 3, 0, 0) @ at(0, 0, 0, 0, UP), (0.40, 0.39, 0.009), 0.03, 0.004)
    p.lathe("bone", at(-0.47, top + 0.0006, 0.12), [(0.024, 0.0), (0.027, 0.0008), (0.031, 0.0008), (0.034, 0.0)], 32)
    p.done()
    # The last cup stands at the foot of the welded door, clean, and full to the brim.
    p = Piece("Cup")
    p.lathe("shell", at(), [(0, 0.0), (0.030, 0.0), (0.040, 0.016), (0.044, 0.100), (0.039, 0.100), (0.034, 0.021), (0, 0.016)], 28)
    p.lathe("wet", at(), [(0, 0.080), (0.0384, 0.080), (0.0386, 0.0915), (0, 0.0915)], 28)
    p.pipe("shell", [(-0.039, 0.081, 0), (-0.074, 0.074, 0), (-0.074, 0.033, 0), (-0.039, 0.026, 0)], 0.0065, 0.019, 10)
    return p.done()


def weld():
    """The last door, seen from the side it was not welded on: paint boiled off along every joint, the bead come through in lumps, what ran
    down and froze. Low on one leaf a patch no bigger than a hand is worn to bright metal. Laid over a Portal, in its space."""
    burn = random.Random(19)
    p = Piece("Weld")
    edge = [(1.325, 0.02), (1.325, 2.34), (1.13, 2.81), (0.645, 3.018), (0.0, 3.018), (-0.645, 3.018), (-1.13, 2.81), (-1.325, 2.34), (-1.325, 0.02)]

    def fine(line, step=0.035):
        out = []
        for a, b in zip(line, line[1:]):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            n = max(1, int((b - a).length / step))
            out += [a.lerp(b, k / n) for k in range(n)]
        return out + [Vector((*line[-1], 0))]

    def scorch(line, z, wide, mat, thick):
        """A ragged ribbon along a line, in short lengths so that its shade can vary."""
        q = fine(line)
        left, right, w = [], [], wide
        for k, c in enumerate(q):
            way = (q[min(k + 1, len(q) - 1)] - q[max(k - 1, 0)]).normalized()
            out = Vector((-way.y, way.x, 0))
            w = max(wide * 0.5, min(wide * 1.7, w + burn.uniform(-0.4, 0.4) * wide))
            left.append(c + out * w)
            right.append(c - out * w * burn.uniform(0.75, 1.2))
        for k in range(0, len(q) - 1, 6):
            e = min(k + 7, len(q))
            p.slab(mat, at(0, 0, z), [(v.x, v.y) for v in right[k:e]] + [(v.x, v.y) for v in reversed(left[k:e])], thick, 0)

    def bead(line, z, r):
        """Metal that came through hot: a lumpy cord, broken here and there, with runs hanging from it."""
        q = fine(line, 0.03)
        k = 0
        while k < len(q) - 3:
            n = burn.randint(7, 26)
            part = q[k:k + n]
            if len(part) > 2:
                rows = []
                for c in part:
                    t = r * burn.uniform(0.7, 1.35)
                    rows.append((c + Vector((burn.uniform(-0.003, 0.003), 0, z)), t))
                for (a, ra), (b, _) in zip(rows, rows[1:]):
                    p.tube("steel", a, b, ra, 8)
                for c, t in rows:
                    if burn.random() < 0.10:
                        long = burn.uniform(0.03, 0.13)
                        p.pipe("steel", [c, c + Vector((0, -long * 0.6, 0.004)), c + Vector((burn.uniform(-0.004, 0.004), -long, 0.003))], t * 0.55, 0.02, 7)
                        p.lathe("steel", at(c.x, c.y - long, c.z + 0.003), [(0, -t * 0.9), (t * 0.75, -t * 0.4), (t * 0.75, t * 0.3), (0, t * 0.9)], 10)
            k += n + burn.choice((0, 0, 1, 3))
    seam = [(0.0, 0.03), (0.0, 3.0)]
    for line, wide in ((seam, 0.050), (edge, 0.045)):
        scorch(line, 0.0345, wide * 1.7, "oxide", 0.002)
        scorch(line, 0.0360, wide, "shadow", 0.002)
    bead(seam, 0.041, 0.012)
    bead(edge, 0.041, 0.011)
    for _ in range(34):  # beads of it on the sill
        r = burn.uniform(0.003, 0.009)
        p.lathe("steel", at(burn.gauss(0, 0.45), 0, 0.16 + abs(burn.gauss(0, 0.13))), [(0, 0), (r, r * 0.3), (r * 0.8, r * 1.2), (0, r * 1.5)], 9)

    def patch(r, seed):
        q = random.Random(seed)
        n = 22
        return [(r * (1 + 0.16 * math.sin(k * 0.9 + seed) + q.uniform(-0.05, 0.05)) * math.cos(math.tau * k / n), r * 0.82 * (1 + q.uniform(-0.05, 0.05)) * math.sin(math.tau * k / n)) for k in range(n)]
    for r, z, mat, seed in ((0.120, 0.0612, "shadow", 3), (0.098, 0.0622, "frame", 5), (0.078, 0.0632, "steel", 7)):
        p.slab(mat, at(-0.62, 0.72, z), patch(r, seed), 0.002, 0)
    # Over the frame, the one lamp in here that never went out: it is fed from the far side.
    shell(p, "bronze", at(0, 3.70, -0.10, 0, 0, 0), (0.62, 0.17, 0.20), 0.05, 0.03)
    shell(p, "lamp", at(0, 3.655, 0.004, 0, 0, 0), (0.50, 0.055, 0.03), 0.025, 0.01)
    return p.done()


def wreck():
    """A ceiling pad that let go, and the works hanging out of the place it came from."""
    p = Piece("FallenPanel")
    q = at(0, 0.44, 0, 24, 9, 17)

    def pad():
        shell(p, "ceramic", at(0, 0, 0.0), (2.6, 1.9, 0.13), 0.34, 0.05)
        shell(p, "shadow", at(0, 0, -0.09), (2.4, 1.7, 0.06), 0.26, 0.01)
        for k in range(4):
            shell(p, "bronze", at(-0.9 + k * 0.6, 0, -0.14), (0.09, 1.66, 0.07), 0.02, 0.012)
    bend(p, pad, lambda v: q @ Vector((v.x, v.z - 0.035 * v.x * v.x, -v.y)), 0.3)
    for k in range(16):  # what broke off its edge
        size = rnd.uniform(0.05, 0.17)
        n = rnd.randint(4, 6)
        chip = [(size * rnd.uniform(0.6, 1.1) * math.cos(a * math.tau / n), size * rnd.uniform(0.6, 1.1) * math.sin(a * math.tau / n)) for a in range(n)]
        p.slab("ceramic", at(rnd.uniform(-1.9, 1.9), 0.022, rnd.uniform(-1.6, 1.6), rnd.uniform(0, 360), rnd.uniform(-7, 7)) @ at(0, 0, 0, 0, UP), chip, 0.04, 0.01)
    p.done()
    p = Piece("Hanging")  # its origin is the face of the ceiling
    shell(p, "shadow", at(0, 0.0, 0, 0, UP), (2.5, 1.8, 0.03), 0.30, 0)
    for x in (-0.9, 0.0, 0.9):
        p.box("bronze", at(x, -0.05, 0), (0.09, 0.10, 1.7), 0.02)
    p.pipe("steel", [(-0.7, 0.05, -0.55), (-0.7, -0.24, -0.55), (-0.7, -0.24, 0.55), (-0.7, 0.05, 0.55)], 0.10, 0.2, 20)
    p.pipe("ceramic", [(0.45, 0.05, -0.62), (0.45, -0.30, -0.62), (0.45, -0.34, 0.2), (0.52, -1.0, 0.34)], 0.13, 0.26, 22)
    p.lathe("bronze", aim((0.52, -1.0, 0.34), (0.524, -1.02, 0.344)), [(0.13, -0.05), (0.16, -0.04), (0.16, 0.03), (0.12, 0.04), (0.10, 0.0), (0, 0.0)], 22)
    for k in range(12):  # most of the cable still loops back to where it goes; a few lengths parted
        x, z, d = rnd.uniform(-1, 1), rnd.uniform(-0.7, 0.7), rnd.uniform(0.5, 2.6)
        r = rnd.uniform(0.014, 0.034)
        if k % 4:
            u, w = x + rnd.choice((-1, 1)) * rnd.uniform(0.25, 0.7), z + rnd.uniform(-0.5, 0.5)
            u, w = max(-1.1, min(1.1, u)), max(-0.75, min(0.75, w))
            p.pipe("rubber", [(x + (u - x) * t, -d * 4 * t * (1 - t) + (0.03 if t in (0, 1) else 0), z + (w - z) * t) for t in (0, 0.12, 0.3, 0.5, 0.7, 0.88, 1)], r, 0.25, 10)
        else:
            foot = Vector((x + rnd.uniform(-0.3, 0.3), -d, z + rnd.uniform(-0.3, 0.3)))
            p.pipe("rubber", [(x, 0.03, z), (x + rnd.uniform(-0.1, 0.1), -d * 0.5, z), foot], r, 0.3, 10)
            for _ in range(4):
                p.tube("copper", foot + Vector((0, 0.02, 0)), foot + Vector((rnd.uniform(-0.04, 0.04), -0.09, rnd.uniform(-0.04, 0.04))), 0.005, 6)
    p.done()


def end(name="End", way_in=False):
    """The wall across the end of the vault: tall soft pads that follow the curve, light let into the seams between them."""
    p = Piece(name)
    n = 72
    pts = [(q.x, q.y) for q in [on(LONG * k / n) for k in range(n + 1)]]
    p.slab("shadow", at(0, 0, -0.3), pts + ([(-1.5, 0), (-1.5, 3.2), (1.5, 3.2), (1.5, 0)] if way_in else []), 0.2, 0)

    def roof(x):  # the underside of the last rib
        return min((abs(q.x - abs(x)), q.y) for q in LINE[:3001])[1] - 1.02
    for k in range(-3, 4):
        x0, x1 = k * 3.7 - 1.80, k * 3.7 + 1.80
        if abs(k) == 3:
            x0, x1 = (x0, 12.75) if k > 0 else (-12.75, x1)
        rows = [(0.10, 4.55), (4.65, None)] if k else [(3.75, 8.4), (8.5, None)]
        for low, high in rows:
            m = 10
            line = [(x1, low)] + ([(x1 + (x0 - x1) * t / m, max(low + 0.5, roof(x1 + (x0 - x1) * t / m))) for t in range(m + 1)] if high is None else [(x1, high), (x0, high)]) + [(x0, low)]
            outline = soften(line, [0.34] + ([0.30] + [0.0] * (m - 1) + [0.30] if high is None else [0.34, 0.34]) + [0.34], 5)
            # Cut both ways, so that the shade in the corners stays in the corners.
            bend(p, lambda o=outline: bend(p, lambda: p.slab("ceramic", at(0, 0, -0.13), o, 0.16, 0.07), lambda v: Vector((v.y, v.x, v.z)), 0.7), lambda v: Vector((v.y, v.x, v.z)), 0.7)
        if k < 3:
            x = x1 + 0.05
            foot = 0.5 if k not in (-1, 0) else 4.4
            p.box("strip", at(x, (foot + roof(x) - 0.4) / 2, -0.10), (0.055, roof(x) - 0.4 - foot, 0.05), 0.012)
    return p.done()


if __name__ == "__main__":
    start(soft=0.045, grid=0.5, near=0.9)
    rib(), skin("ShellSolid", False), skin("ShellDoor", False, True), skin("ShellWindow", True), sill(), furniture(), floor(), floor("FloorOpen", 3), balcony(), halo(), tree(), litter(), creeper()
    seat(), doorway(), doorway("PortalFrame", False), kept(), weld(), wreck(), end(), end("EndOpen", True)
    export(sys.argv[sys.argv.index("--") + 1])
