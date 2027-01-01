"""The sides of Mill Hall 4 and the frames of its roof, from the landing to the blast door: hull plate, its frames, and the plant that stands against it.

blender --background --factory-startup --python tools/blender/sides.py -- <work.blend>
Made as tools/blender/landing.py is, and with its tools. Each piece is drawn round its own nought: a wall with x along the hall, y the hall's
own, and z in from the inner faces of its frames. halls/mill_hall.gd says which stands in which bay.
docs/superpowers/specs/2026-12-28-the-hall-sides.md says what serves what. Pipes go where they went before: people climb on them.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix, Vector  # noqa: E402

import fit  # noqa: E402
from fit import DEEP, LONGS, Raw, gauge, mark, plating  # noqa: E402
from landing import FAT, bays, channel, finish, quilt, rib, stub, welded, wired  # noqa: E402
from parts import FACE, bezel, flex, loft, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at  # noqa: E402

PAGES = {
    "lowa": (4096, ["WallLower0", "WallLower1", "WallLower2"]),
    "lowb": (4096, ["WallLower3", "WallLower4", "WallLower5"]),
    "ways": (4096, ["WallDoor", "PortWall", "MouthWall"]),
    "upa": (4096, ["WallUpper0", "WallUpper1", "WallUpper2"]),
    "upb": (4096, ["WallUpper3", "WallUpper4", "WallUpper5"]),
    "over": (2048, ["Frame"]),
    "odd": (4096, ["WallLower6", "WallLower7", "WallLower8", "WallUpper6"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
BAY, LEVEL = 8.0, 8.0
STOPS = (-2.0, 0.0, 2.0)
ROUND = 48  # how many sides a hole in a ring frame has; its lip has as many, or the two do not meet
SHEET = -DEEP + 0.125  # what is screwed to the wall stands on the edges of its stiffeners
DARK = LONGS * 2  # up to here the plate is grey
# What runs the length of the hall, through a hole in every ring frame, on a bracket every four metres.
MAIN = (12.2, 0.62, 0.48)  # coolant, cold, lagged and clad: how high its middle is, how far in, and how fat
RACK = ((14.71, 0.76, 0.17, "mill_pipe"), (14.64, 0.36, 0.10, "copper"), (14.575, 0.53, 0.035, "steel"))  # air, its return, and oil
TAP = (3.3, 0.92, 0.11)  # where in a bay the main is tapped for whatever stands under it: x, z, and how fat


# --- small things there are hundreds of: each as cheap as it can be ------------------------------------------

def ring_of(p, w, n, r, size, y=0.0):
    for k in range(n):
        a = (k + 0.5) * math.tau / n
        stub(p, w @ at(r * math.cos(a), y, r * math.sin(a)), size)


def along(c, way):
    """At c, with y the way given. shapes.aim is at the middle of two points, which is not the same."""
    c, way = Vector(c), Vector(way).normalized()
    return aim(c - way, c + way)


def flange(p, c, way, r, mat="mill_pipe", n=8, sides=20):
    """Two lengths of pipe bolted face to face."""
    c, t, out = Vector(c), 0.018 + r * 0.06, r * 1.16 + 0.045
    w = along(c, way)
    for s in (-1, 1):
        p.lathe(mat, w, [(r * 0.98, s * 0.003), (out, s * 0.003), (out, s * t), (r + 0.012, s * (t + 0.004)), (r * 0.98, s * (t + 0.03))][::s], sides)
    ring_of(p, w, n, (r + out) / 2 + 0.006, 0.010 + r * 0.022, t)


def strap(p, c, way, r, wide=0.05, mat="steel", sides=20):
    c = Vector(c)
    p.lathe(mat, along(c, way), [(r - 0.002, -wide / 2), (r + 0.007, -wide / 2), (r + 0.007, wide / 2), (r - 0.002, wide / 2)], sides)


def through(p, x, y, r, z=-DEEP + 0.006):
    """Where a pipe goes out through the hull: a doubler welded round it."""
    p.lathe("mill_frame", at(x, y, z, 0, FACE), [(r * 1.5 + 0.06, -0.02), (r * 1.5 + 0.06, 0.012), (r * 1.5 + 0.05, 0.016), (r + 0.030, 0.016), (r + 0.010, 0.040), (r - 0.002, 0.044)], 24)


def straight(pts, bend, c):
    """The place nearest to c on what is straight of a pipe through pts, and which way it runs there: nobody puts a joint or a clamp on a bend.
    How much of each length the bends at its ends take is as in shapes.Piece.pipe."""
    pts, c, best = [Vector(q) for q in pts], Vector(c), None
    long = [(b - a).length for a, b in zip(pts, pts[1:])]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        way, ends = (b - a).normalized(), [min(bend, long[k] * 0.45, long[j] * 0.45) if 0 <= j < len(long) else 0.0 for j in (k - 1, k + 1)]
        q = a + way * min(max((c - a).dot(way), ends[0] + 0.02), long[k] - ends[1] - 0.02)
        if best is None or (q - c).length < best[2]:
            best = q, way, (q - c).length
    return best[:2]


def pipe(p, pts, r, mat, joints=(), straps=(), bend=2.2, sides=18):
    p.pipe(mat, pts, r, r * bend, sides)
    joints, straps = ([straight(pts, r * bend, c) for c, _ in some] for some in (joints, straps))
    for c, way in joints:
        flange(p, c, way, r, "mill_frame" if mat in ("alu", "lagging") else mat, 6 if r < 0.2 else 10 if r < 0.5 else 16, sides)
    for c, way in straps:
        strap(p, c, way, r, 0.03 + r * 0.12, "strap" if mat == "lagging" else "steel", sides)


def bellows(p, a, b, r, n=6, sides=28):
    """A length of rubber let into a duct, so that the fan's shaking stops there; a steel band draws it down at either end."""
    a, b = Vector(a), Vector(b)
    long, line = (b - a).length, []
    for k in range(n):
        y = long * k / n
        line += [(r + 0.012, y), (r + 0.052, y + long / n * 0.30), (r + 0.052, y + long / n * 0.70)]
    p.lathe("rubber", along(a, b - a), [*line, (r + 0.012, long)], sides)
    for c in (a, b):
        strap(p, c, b - a, r + 0.014, 0.06, sides=sides)


def drive(p, w, r, seed, hand=False):
    """What opens a valve: a sealed drive on a stem, with a slot that shows how far. +z of `w` is out of the pipe. `hand`: it has a red tee too."""
    q = random.Random(seed)
    p.lathe("steel", w @ at(pitch=FACE), [(0.055 + r * 0.2, 0.0), (0.055 + r * 0.2, 0.05), (0.030, 0.055), (0.030, 0.11)], 10)
    loft(p, "cast_dark", w @ at(0, 0, 0.10), [(0.20, 0.17, 0.03, 0.0), (0.24, 0.20, 0.035, 0.012), (0.24, 0.20, 0.035, 0.115), (0.22, 0.18, 0.030, 0.13)], n=2)
    p.box("screen_dead", w @ at(0.0, 0.035, 0.231), (0.13, 0.030, 0.003), 0)
    p.box("mill_yellow", w @ at(q.choice((-0.05, 0.05)), 0.035, 0.233), (0.014, 0.026, 0.002), 0)
    p.lathe("steel", w @ at(-0.06, -0.10, 0.165, 0, 0, 180), [(0.020, 0), (0.020, 0.018), (0.012, 0.030)], 7)
    far, skin_ = 0.6 * r, -0.24 * r - 0.01  # its lead goes over the joint and into a box strapped to the pipe
    p.pipe("cable", [w @ Vector(v) for v in ((-0.06, -0.12, 0.165), (-0.06, -0.25 - far, 0.13), (-0.03, -0.32 - far, skin_ + 0.032), (-0.03, -0.42 - far, skin_ + 0.032))], 0.009, 0.05, 6)
    p.box("cast_dark", w @ at(-0.02, -0.46 - far, skin_ + 0.026), (0.105, 0.12, 0.070), 0.006)
    p.lathe("steel", w @ at(0, -0.46 - far, -1.24 * r - 0.01), [(r - 0.002, -0.012), (r + 0.004, -0.012), (r + 0.004, 0.012), (r - 0.002, 0.012)], 18)
    if hand:
        p.lathe("steel", w @ at(0.055, -0.055, 0.22, 0, FACE), [(0.014, 0), (0.014, 0.055)], 7)
        loft(p, "tag_red", w @ at(0.055, -0.055, 0.268, 0, 0, q.uniform(-30, 30)), [(0.130, 0.026, 0.010, 0.0), (0.130, 0.026, 0.010, 0.020)], n=2)


def valve(p, c, way, r, mat, out, seed, hand=False):
    """In a pipe at c: a body fatter than the pipe between two flanges, and its drive on the side `out`."""
    c, way, out = Vector(c), Vector(way).normalized(), Vector(out).normalized()
    w = along(c, way)
    p.lathe(mat, w, [(r, -0.17 - r * 0.6), (r * 1.22 + 0.02, -0.10 - r * 0.3), (r * 1.30 + 0.03, 0), (r * 1.22 + 0.02, 0.10 + r * 0.3), (r, 0.17 + r * 0.6)], 18)
    for s in (-1, 1):
        flange(p, c + way * s * (0.20 + r * 0.6), way, r, mat, 6, 18)
    drive(p, Matrix.Translation(c + out * (r * 1.24 + 0.01)) @ Matrix((way.cross(out) * -1, way, out)).transposed().to_4x4(), r, seed, hand)


# --- the hull -------------------------------------------------------------------------------------------------

def sheet(p, w, x0, x1, y0, y1, mat="mill_pale", z=SHEET, lean=0.0):
    """A flat sheet screwed on over the stiffeners, its edges turned back so that it does not cut anybody."""
    q = w @ at((x0 + x1) / 2, (y0 + y1) / 2, z, 0, 0, lean)
    a, b = x1 - x0 - 0.016, y1 - y0 - 0.016
    loft(p, mat, q, [(a, b, 0.016, -0.028), (a, b, 0.016, 0.004), (a - 0.010, b - 0.010, 0.012, 0.009)], n=2)
    n, m = max(1, round(a / 0.95)), max(1, round(b / 0.62))
    for i in range(n + 1):
        for j in range(m + 1):
            if i in (0, n) or j in (0, m):
                stub(p, q @ at((i / n - 0.5) * (a - 0.09), (j / m - 0.5) * (b - 0.09), 0.009, 0, FACE), 0.011)


def latches(p, x0, x1, y0, y1, seed, gone=(), open_=()):
    """The quarter turns a sheet is held on by, a forearm apart all round it: a cup let into the sheet, a bar across it that lies along the edge
    when it is shut. Of `gone` there is the hole, and `open_` were never turned back."""
    q, spots = random.Random(seed), []
    n, m = max(2, round((x1 - x0) / 0.42)), max(2, round((y1 - y0) / 0.42))
    spots += [(x0 + 0.075 + (x1 - x0 - 0.15) * (i + 0.5) / n, y, 0) for y in (y0 + 0.055, y1 - 0.055) for i in range(n)]
    spots += [(x, y0 + 0.10 + (y1 - y0 - 0.20) * (j + 0.5) / m, 90) for x in (x0 + 0.055, x1 - 0.055) for j in range(m)]
    for k, (x, y, a) in enumerate(spots):
        c = at(x, y, SHEET + 0.009, 0, 0, a + (q.uniform(35, 100) if k in open_ else q.uniform(-7, 7)))
        if k in gone:
            p.lathe("shadow", c @ at(0, 0, 0.0006, 0, FACE), [(0.013, 0), (0, 0)], 12)
            continue
        p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.030, 0), (0.030, 0.003), (0.024, 0.006), (0.014, 0.006), (0.014, 0.012), (0, 0.013)], 16)
        shell(p, "steel", c @ at(0, 0, 0.015), (0.088, 0.019, 0.011), 0.006, 0.002)


SIDEWAYS = 0.10  # the pipe leaves such a box at the corner that is nearer the hall, or it would cross the holes in the web


def switched(p, x, y, z, s, up_to, seed):
    """A box on a frame's web, the pipe its wires go up in, and the clips of that. `s`: which way it looks, along the wall."""
    w, q = at(x, y, z, s * 90), random.Random(seed)
    shell(p, "mill_grey", w @ at(0, 0, 0.070), (0.27, 0.36, 0.130), 0.012, 0.004)
    shell(p, "mill_grey", w @ at(0, 0, 0.140), (0.285, 0.375, 0.016), 0.014, 0.003)
    for i in (-1, 1):
        for j in (-1, 1):
            stub(p, w @ at(i * 0.122, j * 0.167, 0.148, 0, FACE), 0.007)
    p.lathe("cast_dark", w @ at(0.0, 0.055, 0.148, 0, FACE), [(0.042, 0), (0.042, 0.010), (0.030, 0.014), (0.026, 0.034), (0, 0.036)], 18)
    p.box("mill_yellow", w @ at(0.0, 0.055, 0.187, 0, 0, 38), (0.016, 0.078, 0.014), 0.003)
    mark(p, w @ at(0.0, -0.085, 0.1485), "switch", 0.07)
    line = [w @ Vector((-s * SIDEWAYS, 0.18, 0.050)), w @ Vector((-s * SIDEWAYS, up_to - y, 0.050))]
    p.tube("mill_pipe", line[0], line[1], 0.0165, 12)
    # At its head a small cast box on the web, and out of that the lead goes across into the rubber that the other cables go through her by.
    head = w @ at(-s * SIDEWAYS, up_to - y + 0.040, 0.0)
    shell(p, "cast_dark", head @ at(0, 0, 0.040), (0.095, 0.110, 0.080), 0.010, 0.004)
    for v in (-0.042, 0.042):
        stub(p, head @ at(0.034, v, 0.080, 0, FACE), 0.005)
    near = head.translation
    into = Vector((4.0 - 0.026 * (1 if x > 0 else -1), 7.43, 0.56))
    p.pipe("cable", [near + Vector((s * 0.045, 0.0, -0.040)), near + Vector((s * 0.050, 0.010, -0.16)), Vector((near.x + s * 0.060, 7.40, 0.66)), into], 0.0085, 0.06, 8)
    p.lathe("cast_dark", w @ at(-s * SIDEWAYS, 0.178, 0.050), [(0.026, 0), (0.026, 0.030), (0.019, 0.036), (0.017, 0.050)], 12)
    for i in range(8):  # where it goes through a flat across the web, a collar
        v = 1.4 + 2.4 * i
        if y + 0.3 < v < up_to:
            p.lathe("cast_dark", w @ at(-s * SIDEWAYS, v - y - 0.022, 0.050), [(0.018, 0), (0.030, 0), (0.030, 0.044), (0.018, 0.044)], 14)
    k = 0.42
    while k < up_to - y - 0.1:
        c = w @ at(-s * SIDEWAYS, k + q.uniform(-0.03, 0.03), 0.0)
        shell(p, "steel", c @ at(0, 0, 0.018), (0.090, 0.030, 0.036), 0.004, 0.002)
        shell(p, "steel", c @ at(0, 0, 0.069), (0.046, 0.030, 0.005), 0.004, 0.001)
        k += 0.78


def foot(p, x):
    p.box("mill_frame", at(x, 0.012, -0.15), (0.32, 0.024, 0.42), 0.004)
    for u in (-0.125, 0.125):
        for v in (0.02, -0.26):
            stub(p, at(x + u, 0.024, v), 0.017)


def lane(p, y, z, seed, wide=0.30, n=5, hang=0.30, x0=-4.0, x1=4.0, arms=STOPS):
    """Cables on their way along the hall, in a ladder on arms off the frames. It goes on in the next bay."""
    q = random.Random(seed)
    for s in (-1, 1):
        p.box("alu", at((x0 + x1) / 2, y + 0.035, z + s * wide / 2), (x1 - x0, 0.075, 0.008), 0)
    for k in range(int((x1 - x0) / 0.5)):
        p.box("alu", at(x0 + 0.25 + k * 0.5, y + 0.006, z), (0.030, 0.014, wide), 0)
    for x in arms:
        p.box("steel", at(x, y - 0.018, (z + wide / 2) / 2), (0.05, 0.034, z + wide / 2 + 0.02), 0)
        p.tube("steel", (x, y - hang, 0.004), (x, y - 0.03, z), 0.012, 6)
    for i in range(n):
        r, u, w = q.uniform(0.012, 0.028), ((i + 0.5) / n - 0.5) * (wide - 0.05), q.uniform(0, 9)
        pts = [Vector((x0 + (x1 - x0) * j / 16, y + 0.014 + r - 0.010 * abs(math.sin(j * 1.7 + w)) * (0 < j < 16), z + u + 0.02 * math.sin(j * 0.9 + w) * (0 < j < 16))) for j in range(17)]
        skin(p, q.choice(("cable", "cable", "cable", "cable_pale", "cable_red")), [[c + Vector((0, math.cos(h * math.tau / 6), math.sin(h * math.tau / 6))) * r for h in range(6)] for c in pts])


def behind(p, stops, y0, y1):
    """Black behind every joint in the plate, or space shows through it. The sun is kept out by the hall: see _shade in halls/mill_hall.gd."""
    for x in (-3.93, *stops, 3.93):
        p.box("shadow", at(x, (y0 + y1) / 2, -DEEP - 0.04), (0.14 if abs(x) > 3.9 else 0.26, y1 - y0, 0.02), 0)


def butted(p, y0, y1, mat, near):
    """Where the plate of one bay meets the next bay's: a strap over the joint, half of it drawn by either, cut at every stiffener and welded down.
    `near`: from which height to which somebody may stand before it."""
    for k in range(math.floor(y0 / LONGS), math.ceil(y1 / LONGS)):
        a, b = max(y0, k * LONGS + 0.012), min(y1, (k + 1) * LONGS - 0.012)
        if b - a < 0.05:
            continue
        for s in (-1, 1):
            p.box(mat, at(s * 3.9785, (a + b) / 2, -DEEP + 0.004), (0.043, b - a, 0.012), 0.001)
            if near[0] - 0.1 < a and b < near[1] + 0.1:
                fit.fillet(p, (s * 3.957, a, -DEEP + 0.001), (s * 3.957, b, -DEEP + 0.001), (-s, 0, 0), (0, 0, 1), 0.008, mat, 0.05, k + 90 * (s > 0))


def side(p, stops=STOPS, longs=True, dark="mill_grey", pale="mill_pale"):
    """Hull from the deck to the walk: frames, plate, the girder the walk's arms hang from, and the cables under it."""
    behind(p, stops, 0.0, 8.0)
    for x in stops:
        rib(p, at(), x, 0.0, 7.82)
        foot(p, x)
        welded(p, at(), x, 0.10, 3.2, seed=7)
    wired(p, at(), stops[0], 0.0, 7.82, 1)
    wired(p, at(), stops[-1], 0.0, 7.82, -1, 1.30)
    for a, b in bays(stops, -4.0, 4.0):
        plating(p, at(), a + 0.014, b - 0.014, 0.0, DARK, dark, seams=(), longs=longs, fine=2.2, near=(0.0, 3.2))
        plating(p, at(), a + 0.014, b - 0.014, DARK, 7.82, pale, longs=longs, fine=1.8, near=(0.0, 3.2))
        skin(p, "mill_frame", [[Vector((x, u, v)) for u, v in ((0.0, -0.37), (0.0, -0.20), (0.010, -0.20), (0.010, -0.345), (0.14, -0.350), (0.14, -0.37))] for x in (a, b)])
    butted(p, 0.02, DARK, dark, (0.0, 3.2))
    butted(p, DARK, 7.82, pale, (0.0, 3.2))
    if longs:
        landed(p)
    girder(p, 7.95)


def landed(p, low=0.0, high=7.82):
    """How the long stiffeners end at a ring frame: each on an angle bolted through the web, with the weld run round it."""
    for s in (-1, 1):
        for k in range(1, math.ceil(high / LONGS)):
            y = k * LONGS
            if not low + 0.1 < y < high - 0.1:
                continue
            x = s * (4.0 - 0.0155)
            p.box("mill_frame", at(x - s * 0.005, y - 0.052, -DEEP + 0.062), (0.010, 0.090, 0.104), 0.002)
            p.box("mill_frame", at(x - s * 0.050, y - 0.011, -DEEP + 0.062), (0.100, 0.010, 0.104), 0.002)
            fit.fillet(p, (x - s * 0.100, y - 0.006, -DEEP + 0.012), (x - s * 0.100, y - 0.006, -DEEP + 0.112), (-s, 0, 0), (0, -1, 0), 0.007, "mill_frame", 0.03, k)
            if y < 3.3:
                for z in (0.036, 0.086):
                    stub(p, at(x - s * 0.010, y - 0.062, -DEEP + z, 0, 0, 90 * s), 0.011)


def girder(p, y, high=0.30, deep=0.62, x0=-4.0, x1=4.0):
    p.box("mill_frame", at((x0 + x1) / 2, y, 0.0), (x1 - x0, high - 0.03, 0.022), 0)
    for s in (-1, 1):
        p.box("mill_frame", at((x0 + x1) / 2, y + s * (high / 2 - 0.013), 0), (x1 - x0, 0.026, deep), 0.004)
    for x in (-3.0, -1.0, 1.0, 3.0):
        if x0 < x < x1:
            p.box("mill_frame", at(x, y, 0.13), (0.016, high - 0.06, 0.24), 0)


# --- tanks -----------------------------------------------------------------------------------------------------

def tank(p, x, top, r, coat, seed, name):
    """Mill coolant stands in this until the grit has sunk. A skirt, a shell, a head half as deep as it is wide, and what keeps it warm."""
    z, base, head = 0.92, 0.90, r * 0.5
    y1 = top - head
    c = at(x, 0, z)
    # The skirt: a ring bolted to the deck, and a hole to get at the drain by.
    p.lathe("mill_grey", c, [(r + 0.10, 0), (r + 0.10, 0.022), (r * 0.985, 0.030), (r * 0.985, base)], 36)
    ring_of(p, c, 16, r + 0.055, 0.018, 0.022)
    hole = at(x + 0.18 * r, 0.44, z + r * 0.985 - 0.045)
    bezel(p, "mill_grey", hole, (0.46, 0.50, 0.16), (0.38, 0.42, 0.13), 0.075, 0.006, n=3)
    p.box("shadow", hole @ at(0, 0, 0.045), (0.39, 0.43, 0.004), 0)
    mat = {"bare": "mill_pale", "clad": "alu", "jacket": "mill_grey"}[coat]
    body = r + (0.055 if coat == "clad" else 0.0)
    dome = [(body * math.cos(t), y1 + (head + body - r) * math.sin(t)) for t in (math.radians(v) for v in (18, 36, 52, 66, 79))]
    p.lathe(mat, c, [(r * 0.96, base - 0.02), (body, base), (body, y1), *dome, (0.10, top + body - r), (0, top + body - r)], 36)
    if coat == "bare":
        for y in (base + 0.02, (base + y1) / 2, y1):  # the beads it was welded with
            p.lathe(mat, c, [(r - 0.002, y - 0.012), (r + 0.0055, y), (r - 0.002, y + 0.012)], 36)
        for s in (-1, 1):
            pierced(p, "mill_frame", c @ at(s * (r + 0.05), y1 - 0.06), [(-0.07, -0.20), (0.05, -0.16), (0.07, 0.02), (0.03, 0.10), (-0.07, 0.02)][:: 1], [[(0.02 + 0.025 * math.cos(k * math.tau / 8), 0.02 + 0.025 * math.sin(k * math.tau / 8)) for k in range(8)]], 0.022, 0.003)
    elif coat == "clad":  # sheet over wadding, a band wherever two lengths lap
        n = max(3, round((y1 - base) / 0.95))
        for k in range(n + 1):
            y = base + 0.03 + (y1 - base - 0.06) * k / n
            strap(p, (x, y, z), (0, 1, 0), body, 0.034, sides=36)
            p.box("steel", c @ at(0, y, 0, 24) @ at(0, 0, body + 0.012), (0.07, 0.024, 0.022), 0.003)
        for a in (-52, 128):
            p.box("alu", c @ at(0, (base + y1) / 2, 0, a) @ at(0, 0, body + 0.003), (0.034, y1 - base, 0.008), 0)
    else:  # a jacket: flat courses of wadding in cloth, each lapped over the one below it, two bands to a course, laced up one side
        y0, n = base + 0.02, max(3, round((y1 - base) / 0.72))
        high = (y1 - base + 0.03) / n
        for k in range(n):
            a, fat = y0 + k * high, r + 0.052 + 0.004 * math.sin(k * 2.7 + seed)
            p.lathe("quilt_grey" if seed % 2 else "quilt_old", c, [(r - 0.004, a - 0.022), (fat + 0.007, a - 0.022), (fat + 0.012, a - 0.014), (fat + 0.012, a + 0.004), (fat, a + high * 0.5), (fat - 0.006, a + high - 0.02), (r - 0.004, a + high - 0.02)], 40)
            for t in (0.24, 0.76):
                strap(p, (x, a + high * t, z), (0, 1, 0), fat - 0.002, 0.030, "strap", 40)
                p.box("steel", c @ at(0, a + high * t, 0, 38 + 26 * math.sin(k * 2.3 + t * 9 + seed)) @ at(0, 0, fat + 0.008), (0.055, 0.038, 0.010), 0.002)
            seam = c @ at(0, 0, 0, -36)
            p.box("quilt_grey" if seed % 2 else "quilt_old", seam @ at(0.012 * math.sin(k * 1.9), a + high / 2, fat + 0.002, 0, 0, 1.2 * math.sin(k * 3.1)), (0.105, high - 0.03, 0.012), 0.004)
            for j in range(4):  # the lacing, from hook to hook
                for s in (-1, 1):
                    p.tube("strap", seam @ Vector((s * 0.034, a + high * (j + 0.35) / 4.4, fat + 0.012)), seam @ Vector((-s * 0.034, a + high * (j + 1.15) / 4.4, fat + 0.012)), 0.0035, 5)
    # The way in, low on the front, for whoever had to shovel it out; its lid on a hinge.
    y, face = 2.05, z + body
    lid = at(x, y, face, 0, FACE)
    p.lathe(mat if coat != "jacket" else "mill_pale", lid, [(0.27, -0.10), (0.27, 0.10), (0.335, 0.10), (0.335, 0.128)], 26)
    p.lathe("mill_grey", lid, [(0.335, 0.131), (0.335, 0.160), (0.20, 0.170), (0.0, 0.178)], 26)
    ring_of(p, lid, 12, 0.300, 0.017, 0.160)
    p.box("steel", at(x - 0.36, y, face + 0.13), (0.10, 0.16, 0.05), 0.006)
    p.pipe("steel", [(x - 0.10, y, face + 0.165), (x - 0.10, y, face + 0.225), (x + 0.10, y, face + 0.225), (x + 0.10, y, face + 0.165)], 0.011, 0.03, 7)
    mark(p, at(x, y + 0.62, face + 0.06), name, 0.20)
    # How full: a slot of dead glass between two small cocks.
    g = at(x + body * math.sin(0.62), 3.45 if top > 5 else 3.0, z + body * math.cos(0.62), math.degrees(0.62))
    gauge(p, g @ at(0, 0, 0.055), 0.0, 1.10)
    for v in (-0.52, 0.52):
        p.box("cast_dark", g @ at(0, v, 0.02), (0.06, 0.06, 0.10), 0.006)
    p.lathe("mill_frame", at(x, top - 0.03, z), [(TAP[2] + 0.10, 0), (TAP[2] + 0.10, 0.03), (TAP[2], 0.05)], 18)


def tap(p, y, more=(), r=TAP[2], open_=0.0):
    """Down from the main overhead behind the walk to y, and on from there. The main itself is drawn with the wall above."""
    x, z = TAP[0], TAP[1]
    top = MAIN[0] - math.sqrt(MAIN[2] ** 2 - (z - MAIN[1]) ** 2)
    pipe(p, [(x, top - 0.02, z), (x, y, z), *more], r, "mill_pipe", [((x, 11.45, z), (0, 1, 0)), ((x, 7.55, z), (0, 1, 0))], sides=16)
    p.lathe("mill_frame", at(x, top + 0.03, z), [(r + 0.10, 0.03), (r + 0.10, -0.05), (r + 0.02, -0.07), (r, -0.12)], 18)
    for v, back in ((WALK - 0.02, 0.22), (8.02, 0.30)):  # held off the two girders it goes down past
        p.box("steel", at(x, v, (z - r + back) / 2), (0.05, 0.05, z - r - back), 0)
        strap(p, (x, v, z), (0, 1, 0), r, 0.05, sides=16)


def tanks(p, m, lot):
    """Three in a row, and the header that fills them: out of the wall at one end, down through the deck at the other. m: which way about."""
    for k, (x, r, top, coat, name) in enumerate(lot):
        tank(p, x, top, r, coat, k + 3 + m, name)
    y, z = 6.78, TAP[1]
    first, *rest = sorted(lot, key=lambda v: v[0])
    tap(p, y, [(first[0], y, z), (first[0], first[2], z)])
    for x, _, top, *_ in rest:
        p.tube("mill_pipe", (x, y, z), (x, top, z), TAP[2], 18)
        p.lathe("mill_pipe", at(x, y - 0.13, z), [(TAP[2], -0.03), (TAP[2] + 0.02, 0.0), (TAP[2] + 0.02, 0.03)], 16)
    for k, (x, _, top, *_) in enumerate(lot):
        if y - top > 0.8:
            valve(p, (x, (y + top) / 2 + 0.02, z), (0, 1, 0), TAP[2], "mill_pipe", (0, 0, 1), 21 + k, k == 0)
        flange(p, (x - 0.62 if x > -2 else x + 0.7, y, z), (1, 0, 0), TAP[2], n=6, sides=16)
    for x in STOPS:  # from the frames behind
        p.box("steel", at(x, y - TAP[2] - 0.03, z / 2), (0.06, 0.05, z + 0.05), 0)
        strap(p, (x, y, z), (1, 0, 0), TAP[2], 0.05, sides=16)
    pts = [(-3.60 * m, 0.50, -DEEP - 0.02), (-3.60 * m, 0.50, 2.05), (3.60 * m, 0.50, 2.05), (3.60 * m, -0.05, 2.05)]
    pipe(p, pts, 0.15, "mill_pipe", [((x * m, 0.50, 2.05), (1, 0, 0)) for x in (-3.0, 1.62)], sides=18)
    through(p, -3.60 * m, 0.50, 0.15)
    p.lathe("mill_frame", at(3.60 * m, 0, 2.05), [(0.30, 0), (0.30, 0.012), (0.17, 0.014), (0.16, 0.05)], 20)
    for k, x in enumerate((-2.45, 0.05, 2.5)):
        flex(p, [(x - 0.42, 0.62, 2.05), (x - 0.42, 0.85, 2.05), (x - 0.38, 1.02, 1.96), (x - 0.34, 1.10, 1.70)], 0.050, "rubber", False, "steel", 10)
        valve(p, (x + 0.42, 0.50, 2.05), (1, 0, 0), 0.15, "mill_pipe", (0, 0.86, 0.5), 5 + k, k == 1)
    for x in (-1.25, 1.22):
        pierced(p, "mill_frame", at(x, 0, 2.05, 90), [(-0.20, 0), (0.20, 0), (0.20, 0.03), (0.155, 0.36), *[(0.155 * math.cos(math.radians(t)), 0.50 + 0.155 * math.sin(math.radians(t))) for t in range(-30, -151, -20)], (-0.155, 0.36), (-0.20, 0.03)], [], 0.05, 0.004)
        strap(p, (x, 0.50, 2.05), (1, 0, 0), 0.151, 0.05, sides=18)


# --- pipes ------------------------------------------------------------------------------------------------------

# Out of the deck, from left to right: where, how fat, and how high it turns out through the hull. Three go straight up into the header.
HEADER = (6.75, 0.62, 0.42)
RISERS = ((-3.10, 0.17, 5.3), (-2.42, 0.13, 4.9), (-1.70, 0.24, None), (-0.95, 0.15, 5.5), (0.0, 0.24, None), (0.80, 0.13, 5.0), (1.70, 0.26, None), (2.52, 0.20, 5.5), (3.22, 0.14, 4.7))


def riser(p, x, r, turn, mat, seed, hand=False):
    """One pipe, straight up out of the deck, and one tight elbow at most."""
    y, z, _ = HEADER
    thin, zz = 14 if r < 0.18 else 20, 0.36 + r if turn else z
    if turn:
        pipe(p, [(x, -0.05, zz), (x, turn, zz), (x, turn, -DEEP - 0.02)], r, mat, [((x, 0.55, zz), (0, 1, 0))], bend=1.7, sides=thin)
        through(p, x, turn, r)
    else:
        pipe(p, [(x, -0.05, zz), (x, y - 0.38, zz)], r, mat, [((x, 0.45, zz), (0, 1, 0)), ((x, 5.35, zz), (0, 1, 0))], sides=thin)
        p.lathe("mill_frame", at(x, y, zz), [(r, -0.62), (r + 0.03, -0.60), (r + 0.09, -0.40), (r + 0.09, -0.34)], thin)
    if mat == "lagging":
        wraps(p, (x, 0.72 if r > 0.16 else 0.66, zz), (x, (turn or y) - (0.55 if turn else 1.50), zz), r)
    p.lathe("mill_frame", at(x, 0, zz), [(r + 0.13, 0), (r + 0.13, 0.012), (r + 0.02, 0.014), (r + 0.01, 0.05)], thin)
    if r > 0.16:
        valve(p, (x, 1.36, zz), (0, 1, 0), r, "mill_grey" if mat == "lagging" else mat, (0, 0, 1), seed, hand)


def wraps(p, a, b, r, each=0.46, sides=16):
    """What is put round a cold pipe: canvas over wadding, in lengths that lap, laced with a band at each end and one in the middle."""
    a, b = Vector(a), Vector(b)
    way, long = (b - a).normalized(), (b - a).length
    n = max(1, round(long / each))
    for k in range(n):
        y0, y1, o = long * k / n, long * (k + 1) / n, 0.012 + 0.006 * (k % 2)
        w = along(a, way)
        h = y1 - y0
        line = [(r, y0 - 0.02), (r + o, y0 - 0.015), (r + o + 0.004, y0 + h * 0.10), (r + o + 0.016, y0 + h * 0.30), (r + o + 0.009, y0 + h * 0.50), (r + o + 0.016, y0 + h * 0.74), (r, y1)]
        p.lathe("lagging", w, line, sides)
        for t in (0.05, 0.5):
            strap(p, a + way * (y0 + h * t), way, r + o + 0.005, 0.022, "strap", sides)


def blank(p, c, way, r, mat="mill_frame", n=8, sides=20):
    """The end of a pipe that goes no further: a flange, and a plate bolted over it."""
    c, way = Vector(c), Vector(way).normalized()
    out = r * 1.16 + 0.045
    p.lathe(mat, along(c, way), [(r, -0.05), (r + 0.012, -0.034), (out, -0.030), (out, -0.003), (out - 0.004, -0.003), (out - 0.004, 0.003), (out, 0.003), (out, 0.030), (0, 0.030)], sides)
    ring_of(p, along(c, way), n, (r + out) / 2 + 0.006, 0.010 + r * 0.022, 0.030)


def header(p, x0, x1, main, carried, open_end=False):
    """The fat one that the three risers fill: straight, and blanked off at its ends."""
    y, z, r = HEADER
    pipe(p, [(x0, y, z), (x1, y, z)], r, main, [((x, y, z), (1, 0, 0)) for x in (-0.86,) if x0 < x < x1], sides=30)
    if main == "lagging":
        wraps(p, (x0 + 0.10, y, z), (-1.0, y, z), r, 0.62, 30)
        wraps(p, (-0.70, y, z), (x1 - 0.10, y, z), r, 0.62, 30)
    blank(p, (x0, y, z), (-1, 0, 0), r, n=12, sides=30)
    blank(p, (x1, y, z), (1, 0, 0), r, n=12, sides=30)
    for x in carried:  # what carries it: a plate off the frame, cut to its belly
        cup = [(-z - (r + 0.006) * math.sin(math.radians(t)), y - (r + 0.006) * math.cos(math.radians(t))) for t in range(60, -61, -15)]
        pierced(p, "mill_frame", at(x, 0, 0, 90), [(0.34, y - 1.05), (0.26, y - 1.05), (-z - 0.44, y - 0.56), (-z - 0.44, cup[0][1]), *cup, (0.0, cup[-1][1]), (0.34, cup[-1][1] + 0.1)], [], 0.030, 0.004)
        strap(p, (x, y, z), (1, 0, 0), r + (0.03 if main == "lagging" else 0), 0.08, sides=30)


def manifold(p, m, mats, main):
    """Coolant for the mills. The main overhead fills the header; three pipes go down from it to the mills, and six come back and go out through
    the hull to be cooled."""
    for k, (x, r, turn) in enumerate(RISERS):
        riser(p, x * m, r, turn, mats[k], k + (m > 0) * 7, k in (2, 7))
    # Two rails across the frames that hold them all.
    for y in (2.45, 4.38):
        channel(p, (-3.85, y, 0.30), (3.85, y, 0.30), 0.12, 0.06, -1)
        for x in STOPS:
            p.box("mill_frame", at(x, y, 0.15), (0.12, 0.16, 0.30), 0.004)
        for x, r, turn in RISERS:
            z = 0.36 + r if turn else HEADER[1]
            strap(p, (x * m, y, z), (0, 1, 0), r + 0.02 * (mats[0] == "lagging"), 0.05, sides=16)
            p.box("steel", at(x * m, y, (0.33 + z - r) / 2 + 0.01), (r * 1.4, 0.05, max(0.04, z - r - 0.30)), 0)
    header(p, -3.52, 3.52, main, (-2.35, 2.35) if m > 0 else (-2.42, 2.3))
    tap(p, HEADER[0] + math.sqrt(HEADER[2] ** 2 - (TAP[1] - HEADER[1]) ** 2) - 0.02)


# --- air ---------------------------------------------------------------------------------------------------------

def seamed(p, x, z, r, coat, m):
    """How the trunk was made, as far up as a face comes near it: sheet rolled and lapped, riveted down the lap, a hoop round each length with the catch that
    draws it tight, and a collar bolted to its box. In the lap a door the size of a hand, to see how thick the dust lies."""
    a, w = math.radians(38 * m), at(x, 0, z)
    for y0, y1 in ((0.75, 1.32), (1.38, 1.88), (2.94, 3.27)):
        p.box(coat if coat != "lagging" else "mill_pale", at(x + (r + 0.002) * math.sin(a), (y0 + y1) / 2, z + (r + 0.002) * math.cos(a), math.degrees(a)), (0.052, y1 - y0, 0.007), 0.001)
        n = max(2, round((y1 - y0) / 0.085))
        for k in range(n):
            y = y0 + 0.03 + (y1 - y0 - 0.06) * k / (n - 1)
            p.lathe("steel", at(x + (r + 0.0055) * math.sin(a), y, z + (r + 0.0055) * math.cos(a), math.degrees(a), FACE), [(0.0065, 0), (0.0050, 0.0030), (0, 0.0038)], 7)
    for y, turn in ((1.06, 8), (1.70, -20), (3.10, 14)):
        strap(p, (x, y, z), (0, 1, 0), r + 0.004, 0.032, sides=34)
        c = at(x, y, z, turn * m) @ at(0, 0, r + 0.012)
        p.box("cast_dark", c, (0.088, 0.036, 0.018), 0.003)
        p.box("steel", c @ at(0.012, 0, 0.012, 0, 0, 3), (0.100, 0.014, 0.007), 0.002)
    p.lathe("mill_frame", w @ at(0, 0.715, 0), [(r - 0.002, 0.0), (r + 0.075, 0.0), (r + 0.075, 0.014), (r + 0.016, 0.016), (r + 0.004, 0.030), (r - 0.002, 0.030)], 34)
    ring_of(p, w, 16, r + 0.048, 0.010, 0.729)
    c = at(x, 1.53, z, -26 * m) @ at(0, 0, r + 0.010)
    shell(p, "mill_grey", c, (0.20, 0.16, 0.016), 0.012, 0.003)
    for u in (-0.082, 0.082):
        stub(p, c @ at(u, 0, 0.008, 0, FACE), 0.007)
    c, half, name = at(x, 1.60, z, 4 * m), 0.150, "trunk" if m > 0 else "trunk2"  # its plate, bent to the trunk and screwed down at the corners
    bent = [math.asin(half / r) * (i / 5 - 1) for i in range(11)]
    skin(p, "steel", [[c @ Vector((u * math.sin(a), v, u * math.cos(a))) for u, v in ((r + 0.001, -0.056), (r + 0.004, -0.056), (r + 0.004, 0.056), (r + 0.001, 0.056))] for a in bent])
    fit.lay_over(p, c @ at(0, 0, r + 0.004), name, 0.092, 0.035, 0.0012, 0.06)
    for a in (bent[0] * 0.95, bent[-1] * 0.95):
        for v in (-0.045, 0.045):
            p.lathe("steel", c @ at(0, v, 0, math.degrees(a)) @ at(0, 0, r + 0.004, 0, FACE), [(0.0055, 0), (0.0045, 0.0025), (0, 0.003)], 7)


def air(p, m, coat, sound=True):
    """What the mills throw up is drawn off here: a fan three metres across the tips, turning behind three thin stays, and its trunk away
    to the hull's other side."""
    c = at(-1.3 * m, 3.0, 0.40, 0, FACE)
    p.lathe("cast_dark", c, [(1.57, -0.40), (1.57, 0.18), (1.60, 0.36), (1.70, 0.52)], 48)  # the bell its air comes in by, black inside with what came in
    p.lathe("mill_frame", c, [(1.70, 0.52), (1.84, 0.58), (1.96, 0.53), (2.00, 0.42), (2.00, 0.30)], 48)
    p.lathe("mill_grey", c, [(2.00, -0.44), (1.93, -0.44), (1.93, 0.10), (2.05, 0.10), (2.05, 0.14), (1.95, 0.14), (1.95, 0.30), (2.00, 0.30)], 48)
    ring_of(p, c, 24, 2.00, 0.018, 0.14)
    # What it blows into: a shallow box on the hull's posts, and across its mouth a damper of slats that falls shut when the fan stands. They hang in a
    # ring, their lower hems folded, and one bar down the side moves them all; it broke in two places, and the three it let go of have stuck open.
    p.box("mill_grey", at(-1.3 * m, 3.0, -0.15), (4.06, 4.06, 0.36), 0.006)
    p.lathe("shadow", at(-1.3 * m, 3.0, 0.034, 0, FACE), [(1.62, 0), (0, 0)], 32)
    for k in range(12):
        v = -1.43 + k * 0.26
        stuck = {4: 38, 5: 61, 9: 30}.get(k)
        half = math.sqrt((1.40 if stuck else 1.47) ** 2 - v * v)
        slat = at(-1.3 * m, 3.0 + v, 0.115, 0, stuck or 14 + 1.5 * math.sin(k * 2.3))
        p.box("mill_grey", slat, (half * 2 - 0.03, 0.268, 0.007), 0.001)
        p.box("mill_grey", slat @ at(0, -0.128, 0.012), (half * 2 - 0.03, 0.011, 0.024), 0.002)
        for u in (-0.055, 0.060):  # pressed, so that it does not flutter
            p.box("mill_grey", slat @ at(0, u, 0.0055), (half * 2 - 0.22, 0.022, 0.007), 0.003)
        if abs(v) < 1.30:
            p.box("steel", slat @ at(0.60 * m, -0.075, 0.018), (0.050, 0.060, 0.030), 0.003)
            stub(p, slat @ at(0.60 * m, -0.075, 0.033, 0, FACE), 0.013)
        if abs(v + 0.13) < 1.5:  # the rod it hangs from
            half = math.sqrt(1.58 ** 2 - (v + 0.13) ** 2)
            p.tube("steel", (-1.3 * m - half, 3.0 + v + 0.13, 0.10), (-1.3 * m + half, 3.0 + v + 0.13, 0.10), 0.010, 6)
    p.lathe("mill_frame", at(-1.3 * m, 3.0, 0.172, 0, FACE), [(1.60, 0.0), (1.60, 0.012), (1.425, 0.012), (1.425, -0.030)], 48)
    ring_of(p, at(-1.3 * m, 3.0, 0.184, 0, FACE), 20, 1.515, 0.013)
    for a, b, lean in ((-1.30, -0.66, 0.0), (0.02, 0.62, 0.0), (0.62, 0.86, 14.0), (1.06, 1.24, 0.0)):  # the bar, and where it broke
        p.box("steel", at(-0.70 * m, 3.0 + a, 0.178, 0, 0, lean) @ at(0, (b - a) / 2, 0), (0.030, b - a, 0.006), 0.001)
    for k in range(9):  # blades, twisted as a propeller's are, their edges sandblasted bright by a century of grit
        rows = []
        for i in range(6):
            t = i / 5
            r, chord, turn = 0.42 + 1.12 * t, 0.50 - 0.10 * t + 0.16 * math.sin(math.pi * t), math.radians(38 - 22 * t)
            sweep = 0.30 * t * t
            line = [(-0.5, 0.0), (-0.2, 0.030), (0.2, 0.026), (0.5, 0.004), (0.2, -0.004), (-0.2, 0.002)]
            rows.append([c @ at(0, 0.06, 0, k * 40) @ Vector((r, u * chord * math.sin(turn) + v * math.cos(turn), sweep + u * chord * math.cos(turn) - v * math.sin(turn))) for u, v in line])
        skin(p, "fan_blade", rows)
    p.lathe("mill_grey", c, [(0.45, -0.30), (0.45, 0.14), (0.43, 0.20), (0.34, 0.30), (0.18, 0.36), (0, 0.38)], 28)
    for k in range(3):
        a = c @ at(0, 0, 0, k * 120 + 30)
        pierced(p, "mill_frame", a @ at(1.02, 0.40, 0), [(-0.66, -0.05), (0.72, -0.10), (0.72, 0.09), (-0.66, 0.05)], [], 0.022, 0.003)
    p.lathe("cast_dark", c, [(0.22, 0.32), (0.34, 0.34), (0.36, 0.38), (0.36, 0.50), (0.30, 0.56), (0, 0.58)], 24)
    for s in (-1, 1):  # what it stands on
        x = (-1.3 + s * 1.3) * m
        pierced(p, "mill_frame", at(x, 0, 0.30, 90), [(-0.36, 0), (0.62, 0), (0.62, 1.75), (-0.10, 1.75), (-0.36, 0.10)], [[(0.24 + a, 0.72 + b) for a, b in rounded(0.36, 0.72, 0.17, 4)]], 0.030, 0.004)
        p.box("mill_frame", at(x, 0.014, 0.22), (0.34, 0.028, 1.02), 0.004)
        for u in (-0.12, 0.12):
            stub(p, at(x + u, 0.028, 0.60), 0.022)
    # The trunk: up out of its box, over the top of the fan and out.
    x = 2.4 * m
    pipe(p, [(x, 0.62, 0.75), (x, 6.10, 0.75), (x, 6.10, -DEEP - 0.02)], 0.60, coat, [((x, y, 0.75), (0, 1, 0)) for y in (1.35, 3.30, 5.05)], bend=1.0, sides=34)
    if coat == "lagging":
        wraps(p, (x, 3.42, 0.75), (x, 4.94, 0.75), 0.60, 0.76, 34)
    bellows(p, (x, 1.95, 0.75), (x, 2.85, 0.75), 0.60)
    through(p, x, 6.10, 0.60)
    if m > 0:  # water for its motor: down through the deck beside it, or round and out
        tap(p, -0.05)
        valve(p, (TAP[0], 1.20, TAP[1]), (0, 1, 0), TAP[2], "mill_pipe", (0, 0, 1), 31, True)
        p.lathe("mill_frame", at(TAP[0], 0, TAP[1]), [(0.24, 0), (0.24, 0.012), (0.13, 0.014), (0.12, 0.05)], 18)
    else:
        tap(p, 5.55, [(TAP[0], 5.55, -DEEP - 0.02)])
        valve(p, (TAP[0], 6.45, TAP[1]), (0, 1, 0), TAP[2], "mill_pipe", (0, 0, 1), 32)
        through(p, TAP[0], 5.55, TAP[2])
    seamed(p, x, 0.75, 0.60, coat, m)
    # The box it comes up out of: folded sheet on a frame bolted to the deck, and on its top edge the hood that makes it round.
    p.box("mill_frame", at(x, 0.014, 0.75), (1.76, 0.028, 1.66), 0.003)
    for u in (-0.82, -0.28, 0.28, 0.82):
        for v in (-0.78, 0.78):
            stub(p, at(x + u, 0.028, 0.75 + v), 0.018)
    for u in (-0.835, 0.835):
        for v in (-0.30, 0.30):
            stub(p, at(x + u, 0.028, 0.75 + v), 0.018)
    loft(p, "mill_grey", up(x, 0.028, 0.75), [(1.60, 1.50, 0.010, 0.0), (1.60, 1.50, 0.010, 0.512)], n=2)
    loft(p, "mill_frame", up(x, 0.525, 0.75), [(1.64, 1.54, 0.012, 0.0), (1.64, 1.54, 0.012, 0.022)], n=2)
    loft(p, "mill_grey", up(x, 0.547, 0.75), [(1.52, 1.42, 0.03, 0.0), (1.46, 1.38, 0.05, 0.06), (1.30, 1.30, 0.55, 0.17)], n=4)
    for u in (-0.6, -0.2, 0.2, 0.6):
        stub(p, at(x + u, 0.547, 0.75 + 0.74), 0.010)
    shell(p, "mill_grey", at(x - 0.1 * m, 0.30, 1.512), (0.92, 0.36, 0.022), 0.03, 0.004)
    for s in (-1, 1):
        for v in (-0.12, 0.12):
            stub(p, at(x - 0.1 * m + s * 0.41, 0.30 + v, 1.523, 0, FACE), 0.013)
    for y in (4.62,):
        strap(p, (x, y, 0.75), (0, 1, 0), 0.62 if coat == "lagging" else 0.60, 0.10, sides=34)
        p.box("mill_frame", at(x, y, 0.12), (0.70, 0.14, 0.24), 0.005)
    fit.cabinet(p, at(0.98 * m, 0.0, -0.12), 0.80, 1.72, 0.52, 40 + m, "skin_pale" if m > 0 else "mill_grey", True, ("lamp_dead", "lamp_dead"), 1, 0.0, 2, "pumps" if m > 0 else "stirs")
    loose = [(0.98 * m, 1.85, 0.10), (0.98 * m, 2.6, 0.02), (1.05 * m, 5.6, 0.02), (1.05 * m, 7.1, 0.30)]
    fit.loom(p, loose, 4, 7, 0.030, (0.010, 0.018), tie=0.9, sides=6, step=0.30, wall=-DEEP)
    front = at(0.98 * m, 0.0, 0.419)  # where hands went, and boots
    mark(p, front @ at(0.17, 1.10, 0), "hands1" if m > 0 else "hands2", 0.42)
    mark(p, front @ at(-0.04, 0.33, 0), "boots", 0.40)


# --- the six walls under the walk -----------------------------------------------------------------------------------

def lower():
    # 0. Tanks. Sheets behind them as high as grit was thrown; over them a quilt that has let go.
    p = Raw("WallLower0")
    side(p)
    for a, b in bays(STOPS, -4.0, 4.0):
        sheet(p, at(), a + 0.02 + 0.09, b - 0.11, 0.06, DARK, "mill_grey")
    sheet(p, at(), 2.11, 3.93, DARK, LONGS * 4)
    quilt(p, at(), -1.0, 6.45, 1.70, 1.50, 41, tie=0.42, fallen=("tr", 0.5), mat="quilt_old", fat=FAT, fine=1.35)
    tanks(p, 1, ((-2.45, 0.96, 5.7, "clad", "tank1"), (0.05, 0.96, 5.1, "bare", "tank2"), (2.5, 0.90, 5.9, "jacket", "tank3")))
    lane(p, 7.36, 0.42, 1)
    p.done()
    # 1. Pipes: bare plate behind, stained wherever one sweats.
    p = Raw("WallLower1")
    side(p, dark="mill_pale")
    manifold(p, 1, ("mill_pipe", "alu", "copper", "alu", "steel", "alu", "copper", "mill_pipe", "steel"), "mill_pale")
    lane(p, 7.36, 0.42, 2)
    mark(p, at(0.9, HEADER[0], HEADER[1] + HEADER[2] + 0.004), "main", 0.15)
    p.done()
    # 2. The fan, and round it sheets it has blackened.
    p = Raw("WallLower2")
    side(p)
    for a, b in bays(STOPS, -4.0, 4.0):
        for y0, y1, mat in ((0.06, DARK, "mill_grey"), (DARK, LONGS * 4, "mill_pale"), (LONGS * 4, LONGS * 8, "mill_pale")):
            if not (a >= 0 and y0 > 2):
                sheet(p, at(), a + 0.11, b - 0.11, y0, y1, mat)
    air(p, 1, "alu")
    lane(p, 7.36, 0.42, 3)
    mark(p, at(0.98, 1.70, 0.41), "fan", 0.12)
    p.done()
    # 3. Tanks the other way about. The short one's wadding was taken for something else; one sheet is off.
    p = Raw("WallLower3")
    side(p, dark="mill_grey")
    for k, (a, b) in enumerate(bays(STOPS, -4.0, 4.0)):
        if k != 2:
            sheet(p, at(), a + 0.11, b - 0.11, 0.06, LONGS * 4 if k == 0 else DARK, "mill_grey")
    sheet(p, at(), -3.89, -2.11, LONGS * 8, LONGS * 11, "mill_pale")
    quilt(p, at(), 3.0, 6.75, 1.70, 1.10, 47, tie=0.40, mat="quilt_grey", fat=FAT, fine=1.35)
    tanks(p, -1, ((-2.45, 0.90, 4.6, "bare", "tank4"), (0.05, 0.96, 6.0, "jacket", "tank5"), (2.5, 0.96, 5.2, "clad", "tank6")))
    lane(p, 7.36, 0.42, 4)
    p.done()
    # 4. Pipes the other way about, wrapped against the cold; a crack in the plate behind was closed with a doubler.
    p = Raw("WallLower4")
    side(p)
    loft(p, "mill_plate", at(0.95 + 0.1, 5.05, -DEEP + 0.128, 0, 0, 2), [(1.30, 0.86, 0.12, 0.0), (1.30, 0.86, 0.12, 0.012), (1.27, 0.83, 0.11, 0.018)], n=3)
    manifold(p, -1, ("lagging", "lagging", "mill_pipe", "lagging", "copper", "lagging", "mill_pipe", "lagging", "steel"), "lagging")
    lane(p, 7.36, 0.42, 5)
    p.done()
    # 5. The fan the other way about, beside quilts.
    p = Raw("WallLower5")
    side(p, pale="mill_grey", dark="mill_grey")
    for a, b in bays(STOPS, -4.0, 4.0):
        sheet(p, at(), a + 0.11, b - 0.11, 0.06, DARK, "mill_plate")
    for k, (x, y, h) in enumerate(((-1.0, 2.55, 2.4), (3.0, 6.15, 1.9), (-3.0, 5.05, 1.7))):
        quilt(p, at(), x, y, 1.70, h, 52 + k, tie=0.44, mat=("quilt_grey", "quilt_old", "quilt")[k], fat=FAT, fine=1.35)
    air(p, -1, "lagging")
    lane(p, 7.36, 0.42, 6)
    p.done()


def sparks(p, x0, x1, top, z, post):
    """A sheet hung off the tower's rail (at top + 0.05) by six eyelets: it sags between them, falls in folds a hand deep, and one corner of
    it has been drawn round the pole at `post` and tied there."""
    many, down, ties = 72, 16, 5

    def fold(t):
        """How far a fold stands out: sharp at the crest, wide and flat between."""
        u = t * 6.3 + 0.55 * math.sin(t * 5.1 + 0.4)
        return abs(math.cos(math.pi * u)) ** 2.4 - 0.30 + 0.22 * math.sin(t * 17 + 1.0)

    def on(t, v, d=0.0):
        near = abs(math.sin(math.pi * t * ties))  # 0 at an eyelet
        deep = 0.012 + 0.085 * min(1.0, v * 2.6) * (0.75 + 0.35 * math.sin(t * 7 + 2))
        pull = max(0.0, 1 - t * 3.2) * max(0.0, (v - 0.35) / 0.65) ** 1.5  # the corner that is tied back
        x = x0 + (x1 - x0) * t + 0.028 * math.sin(math.tau * (t * 6.3 + 0.55 * math.sin(t * 5.1 + 0.4))) * min(1, v * 2) + 0.045 * math.sin(v * 5 + t * 3) * v + pull * 0.17
        y = top - 0.055 * near * (1 - v) ** 3 - v * (1.92 + 0.07 * math.sin(t * 4.2 + 1) + 0.03 * math.sin(t * 15)) + pull * 0.16
        return Vector((x, y, z + 0.02 + deep * fold(t) * (1 - 0.5 * pull) + 0.012 * math.sin(v * 13 + t * 21) * v + d))
    for a in (0, 1):
        for k in range(ties + 1):
            q = on(k / ties, 0.022)
            if a == 0:
                p.lathe("steel", along(q + Vector((0, 0, 0.002)), (0, 0, 1)), [(0.011, 0.0), (0.019, 0.003), (0.022, 0.0), (0.019, -0.003)], 12)
            else:
                e = Vector((q.x + 0.012 * math.sin(k * 3), top + 0.05, z - 0.06))
                p.pipe("strap", [q + Vector((0, 0, 0.006)), e + Vector((0, 0.004, 0.036)), e + Vector((0, 0.032, 0)), e + Vector((0, 0, -0.032)), q + Vector((0.004, 0.0, -0.012)), q + Vector((0, 0, 0.006))], 0.0045, 0.012, 5)
    rows = [[on(i / many, j / down) for j in range(down + 1)] + [on(i / many, j / down, -0.005) for j in range(down, -1, -1)] for i in range(many + 1)]
    skin(p, "quilt_old", rows, smooth=True)
    q = on(0.0, 0.93)
    p.pipe("strap", [q, (post + 0.03, q.y + 0.03, z - 0.06), (post - 0.03, q.y + 0.04, z - 0.15), (post + 0.03, q.y + 0.04, z - 0.16), q], 0.0045, 0.02, 5)


def held(p, w, how, high, r=0.012):
    """One of the holes of a ring on the deck, 24 mm: with its stud, a stud and the nut run back on it, one burned off short, or none."""
    if how == "hole":
        p.lathe("shadow", w, [(r + 0.0015, 0.0006), (0, 0.0006)], 14)
        return
    if how == "cut":
        p.lathe("oxide", w, [(r, 0), (r + 0.001, 0.007), (r - 0.003, 0.010), (0, 0.008)], 12)
        return
    line, y = [(r, 0)], 0.004
    while y < high - 0.006:  # its thread
        line += [(r, y), (r - 0.0016, y + 0.0016)]
        y += 0.0032
    p.lathe("steel", w, line + [(r, y), (r, high - 0.0025), (r - 0.0025, high), (0, high)], 12)
    if how == "nut":
        p.lathe("steel", w, [(0.022, 0), (0.022, 0.0035), (0, 0.0035)], 20)
        p.lathe("steel", w, [(0.0190, 0.0035), (0.0208, 0.0050), (0.0208, 0.0210), (0.0190, 0.0225), (0.011, 0.0225)], 6)


def odd():
    """Three bays that are not in service. One was cleared for a plant that never came. One was being mended. And one is where things were kept."""
    q, b = random.Random(12), random.Random(61)
    # 6. Cleared. What is left is where it all stood: rings on the deck, blanks over the holes, hooks, and the cables coiled and tied back.
    p = Raw("WallLower6")
    side(p, dark="mill_grey", pale="mill_pale")
    for k, (x, r) in enumerate(((-2.45, 0.96), (0.05, 0.96), (2.5, 0.90))):
        p.lathe("mill_frame", at(x, 0, 0.92), [(r - 0.02, 0.0), (r - 0.02, 0.012), (r + 0.10, 0.012), (r + 0.10, 0.0)], 40)
        for j in range(16):
            a = (j + 0.5) * math.tau / 16
            held(p, at(x + (r + 0.055) * math.cos(a), 0.012, 0.92 + (r + 0.055) * math.sin(a), b.uniform(0, 60)), b.choice(("hole", "hole", "stud", "stud", "cut", "nut", "nut")), b.choice((0.046, 0.062, 0.070)))
        blank(p, (x, 0.34 + 0.1 * (k == 1), 0.92), (0, 1, 0), 0.15, n=6)
        p.tube("mill_pipe", (x, 0, 0.92), (x, 0.32 + 0.1 * (k == 1), 0.92), 0.15, 18)
        y = (6.2, 5.6, 6.4)[k]  # and where it went out through the hull, a plate welded on
        p.lathe("oxide", at(x, y, -DEEP + 0.128, 0, FACE), [(0.24, -0.12), (0.24, 0.010), (0.23, 0.016), (0, 0.016)], 26)
    tap(p, 5.9)
    valve(p, (TAP[0], 6.45, TAP[1]), (0, 1, 0), TAP[2], "mill_pipe", (0, 0, 1), 44, True)
    blank(p, (TAP[0], 5.88, TAP[1]), (0, -1, 0), TAP[2], n=6)
    for x0, y0, h in ((-1.89, 2.2, 1.24), (0.11, 0.06, 2.4)):  # two of its sheets are still on, and the rest stand against the frame
        sheet(p, at(), x0, x0 + 1.78, y0, y0 + h, "mill_grey")
        latches(p, x0, x0 + 1.78, y0, y0 + h, 60 + int(x0), *(((3,), (6, 12)) if y0 > 1 else ((13,), (5, 9, 16))))
        for x, y in ((x0 + 0.17, y0 + h / 2), (x0 + 1.61, y0 + h / 2)):  # by which two of them lift it
            for s in (-1, 1):
                shell(p, "steel", at(x, y + s * 0.085, SHEET + 0.012), (0.034, 0.048, 0.006), 0.006, 0.001)
            p.pipe("steel", [(x, y - 0.075, SHEET + 0.012), (x, y - 0.075, SHEET + 0.056), (x, y + 0.075, SHEET + 0.056), (x, y + 0.075, SHEET + 0.012)], 0.0068, 0.018, 8)
        mark(p, at(x0 + 1.42, y0 + h - 0.16, SHEET + 0.012), "sheet_a" if y0 > 1 else "sheet_b", 0.095, 0.6)
    for k in range(5):
        shell(p, ("mill_grey", "mill_pale")[k % 2], at(-3.02 + 0.03 * k, 1.12, 0.40 - k * 0.032, 0, -9 - k * 0.3, q.uniform(-1.2, 1.2)), (1.70, 2.20, 0.006), 0.015, 0.001)
    for x, y, r, n in ((-2.0, 3.45, 0.24, 7), (2.0, 4.3, 0.30, 6), (0.0, 5.0, 0.20, 5)):  # cable, coiled, on hooks in the frames
        p.pipe("steel", [(x, y + r, 0.0), (x, y + r, 0.16), (x, y + r + 0.05, 0.18)], 0.012, 0.03, 8)
        p.lathe("steel", at(x, y + r + 0.05, 0.18), [(0, -0.018), (0.013, -0.012), (0.018, 0), (0.013, 0.012), (0, 0.018)], 8)
        for j in range(n):
            a, b, rr = q.uniform(-0.02, 0.02), q.uniform(0.03, 0.13), r + q.uniform(-0.03, 0.02)
            p.pipe("cable", [(x + rr * math.sin(t * math.tau / 20) * (0.92 + 0.02 * j), y - 0.03 * j * 0.5 + rr * 1.12 * math.cos(t * math.tau / 20), b + a * math.sin(t * math.tau / 10)) for t in range(21)], 0.012, 0.01, 6)
        p.box("strap", at(x + r * 0.93, y, 0.08), (0.075, 0.03, 0.15), 0.004)
        p.pipe("cable", [(x + 0.03, y + r + 0.03, 0.06), (x + 0.05, 6.4, 0.05), (x + 0.10, 7.25, 0.42), (x + 0.10, 7.37, 0.42)], 0.012, 0.2, 6)
    lane(p, 7.36, 0.42, 9)
    quilt(p, at(), 1.0, 6.45, 1.70, 1.50, 141, tie=0.42, fallen=("tl", 0.62), mat="quilt_grey", fat=FAT, fine=1.35)
    mark(p, at(-0.98, 2.95, SHEET + 0.012), "cleared", 0.17)
    switched(p, 3.984, 0.90, 1.03, -1, 7.30, 5)  # what stood here was switched from the frame beside it
    p.done()

    # 7. Being mended. The header is out from the middle on, two risers with it. A tower to reach it from, and the new length on its trestles.
    p = Raw("WallLower7")
    side(p)
    y, z, r = HEADER
    for k, (x, rr, turn) in enumerate(RISERS):
        if k in (0, 1, 2, 3):
            riser(p, x, rr, turn, ("mill_pipe", "copper", "alu", "steel")[k], 50 + k, k == 2)
        else:
            zz = 0.36 + rr if turn else z
            p.tube("mill_pipe", (x, 0, zz), (x, 0.42, zz), rr, 18)
            p.lathe("mill_frame", at(x, 0, zz), [(rr + 0.13, 0), (rr + 0.13, 0.012), (rr + 0.02, 0.014), (rr + 0.01, 0.05)], 16)
            blank(p, (x, 0.44, zz), (0, 1, 0), rr, n=6 if rr < 0.2 else 10)
            if turn:
                p.lathe("oxide", at(x, turn, -DEEP + 0.128, 0, FACE), [(rr + 0.09, -0.12), (rr + 0.09, 0.010), (rr + 0.08, 0.016), (0, 0.016)], 22)
    header(p, -3.52, -0.86, "mill_pale", (-2.35,))
    tap(p, 7.3)
    blank(p, (TAP[0], 7.28, TAP[1]), (0, -1, 0), TAP[2], n=6)
    for v in (2.45, 4.38):
        channel(p, (-3.85, v, 0.30), (0.6, v, 0.30), 0.12, 0.06, -1)
        for x in STOPS:
            p.box("mill_frame", at(x, v, 0.15), (0.12, 0.16, 0.30), 0.004)
    xs, zs = (0.42, 1.78, 3.14), (0.42, 1.30)  # the tower: tube, clamps, three decks of plank

    def pole(a, b):
        """A length of it, a plastic cap on each end that a head could find."""
        p.tube("steel", a, b, 0.0242, 10)
        for e, o in ((a, b), (b, a)):
            if e[1] > 0.1:
                p.lathe("mill_yellow", along(e, Vector(e) - Vector(o)), [(0.0265, -0.045), (0.0275, 0.0), (0.020, 0.006), (0, 0.007)], 10)
    for x in xs:
        for w in zs:
            pole((x, 0.02, w), (x, 6.55 + 0.3 * (x == xs[1]), w))
            p.lathe("steel", at(x, 0, w), [(0.075, 0), (0.075, 0.008), (0.03, 0.012), (0.03, 0.06)], 12)
    for v in (0.30, 2.05, 4.05, 5.05, 6.15):
        for w in zs:
            if v != 5.05 or w > 1:
                pole((xs[0] - 0.18, v, w + 0.05), (xs[2] + 0.18, v, w + 0.05))
        for x in xs:
            if v != 5.05:
                pole((x + 0.05, v + 0.05, zs[0] - 0.16), (x + 0.05, v + 0.05, zs[1] + 0.14))
            for w in zs:
                p.box("cast_dark", at(x + 0.012, v + 0.012, w + 0.025), (0.085, 0.075, 0.085), 0.006)
    for x0, y0, x1, y1 in ((xs[0], 0.35, xs[1], 2.0), (xs[1], 2.1, xs[2], 4.0), (xs[1], 4.1, xs[0], 6.1)):
        p.tube("steel", (x0, y0, zs[1] - 0.045), (x1, y1, zs[1] - 0.045), 0.0242, 10)
    for v, n in ((2.05, 4), (4.05, 3)):
        for k in range(n):
            p.box("alu", at(xs[1] + q.uniform(-0.05, 0.05), v + 0.098, 0.50 + k * 0.235, q.uniform(-0.6, 0.6)), (3.05, 0.040, 0.225), 0.003)
            for t in range(4):
                p.box("shadow", at(xs[1] - 1.1 + t * 0.73, v + 0.1182, 0.50 + k * 0.235), (0.5, 0.0006, 0.02), 0)
    for w in (-0.19, 0.19):  # a ladder, tied to it
        p.tube("alu", (0.10, 0.03, 0.86 + w), (0.36, 5.05, 0.86 + w), 0.026, 8)
        for e, t in (((0.10, 0.03, 0.86 + w), -1), ((0.36, 5.05, 0.86 + w), 1)):
            p.lathe("rubber", along(e, Vector((0.26 * t, 5.02 * t, 0))), [(0.030, -0.08), (0.032, 0.0), (0.030, 0.02), (0, 0.024)], 10)
    for k in range(16):
        p.tube("alu", (0.10 + 0.26 * (0.25 + k * 0.30) / 5.05, 0.25 + k * 0.30, 0.67), (0.10 + 0.26 * (0.25 + k * 0.30) / 5.05, 0.25 + k * 0.30, 1.05), 0.013, 7)
    for x in (-3.0, -1.35):  # the new length, still in the red it came in, on two trestles
        for w in (-1, 1):
            p.tube("mill_yellow", (x, 0.02, 1.02 + w * 0.34), (x, 0.62, 1.02 + w * 0.10), 0.022, 8)
        p.box("mill_yellow", at(x, 0.63, 1.02), (0.07, 0.05, 0.50), 0.004)
        p.tube("mill_yellow", (x, 0.25, 0.77), (x, 0.25, 1.27), 0.014, 8)
    p.tube("oxide", (-3.45, 0.655 + 0.24, 1.02), (-0.92, 0.655 + 0.24, 1.02), 0.24, 26)
    p.lathe("shadow", at(-3.44, 0.895, 1.02, 0, 0, 90), [(0.236, 0), (0, 0)], 20)
    p.lathe("shadow", at(-0.93, 0.895, 1.02, 0, 0, 90), [(0.236, 0), (0, 0)], 20)
    flange(p, (-0.95, 0.895, 1.02), (1, 0, 0), 0.24, "oxide", 10, 26)
    flange(p, (-3.42, 0.895, 1.02), (1, 0, 0), 0.24, "oxide", 10, 26)
    # The set they welded with, its lead over the tower's rail, and on the planks what they put down.
    fit.cabinet(p, at(-0.42, 0.0, 0.62), 0.52, 0.66, 0.60, 71, "mill_yellow", True, None, 1, 0.0, 1, "lifts")
    p.pipe("cable", [(-0.30, 0.42, 1.24), (-0.30, 0.05, 1.32), (0.10, 0.02, 1.36), (0.26, 0.05, 1.33), (0.36, 2.0, 1.36), (0.40, 4.12, 1.30), (0.75, 4.20, 0.95), (1.05, 4.19, 0.80)], 0.013, 0.25, 7)
    for k in range(4):
        c = at(1.35 + k * 0.33 + q.uniform(-0.05, 0.05), 4.19, 0.62 + q.uniform(0, 0.5), q.uniform(0, 90))
        if k == 1:
            p.lathe("cast_dark", c, [(0, 0), (0.13, 0), (0.15, 0.24), (0.145, 0.24), (0.125, 0.02), (0, 0.02)], 18)
        else:
            shell(p, ("mill_orange", "", "cast_dark", "alu")[k], c @ at(0, 0.055, 0), (0.36, 0.11, 0.16), 0.01, 0.004)
    blank(p, (2.55, 2.20, 0.72), (0, 1, 0), 0.24, n=10)
    # Over the open end, canvas, so that nothing falls in; and a sheet of it down one side of the tower against the sparks.
    p.lathe("lagging", at(-0.80, y, z, 0, 0, -90), [(r + 0.10, -0.12), (r + 0.075, -0.06), (r + 0.105, 0.028), (r + 0.075, 0.050), (r * 0.6, 0.044), (0, 0.030)], 26)
    strap(p, (-0.80, y, z), (1, 0, 0), r + 0.10, 0.03, "strap", 26)
    sparks(p, 1.80, 3.20, 6.10, 1.41, xs[1])
    lane(p, 7.36, 0.42, 10)
    mark(p, at(1.0, LONGS * 9.5, -DEEP + 0.02), "outof", 0.22)
    p.done()

    # 8. The store: a rack of four shelves over the whole bay, and on it what a hall like this uses up.
    p = Raw("WallLower8")
    side(p, dark="mill_plate")
    for a, b in bays(STOPS, -4.0, 4.0):
        sheet(p, at(), a + 0.11, b - 0.11, 0.06, DARK, "mill_grey")
    legs, shelves, z0, z1 = (-3.55, -1.22, 1.12, 3.45), (0.22, 1.72, 3.22, 4.62), 0.16, 1.26
    for x in legs:
        for w in (z0, z1):
            channel(p, (x, 0.0, w), (x, 5.35, w), 0.08, 0.05, 1 if w > 1 else -1, 0.005, "mill_orange")
            p.box("mill_orange", at(x, 0.005, w), (0.14, 0.010, 0.12), 0)
        for k in range(8):
            a, b = (z0, z1) if k % 2 else (z1, z0)
            p.box("mill_orange", aim((x, 0.2 + k * 0.62, a), (x, 0.82 + k * 0.62, b)), (0.030, 1.24, 0.012), 0)
    for v in shelves:
        for w in (z0, z1):
            p.box("mill_yellow", at(-0.05, v - 0.05, w), (7.0, 0.10, 0.045), 0.003)
        for k in range(27):  # laid by hand, so no two gaps alike; two are gone
            if (k, v) not in ((8, 3.22), (19, 1.72)):
                p.box("mill_pale", at(-3.42 + k * 0.26 + 0.02 * math.sin(k * 2.7 + v), v + 0.008, (z0 + z1) / 2, 0.8 * math.sin(k * 1.3 + v * 5)), (0.165, 0.014, z1 - z0 + 0.05), 0.002)
    def lying(x0, x1, v, z, r, mat, open_=True):
        p.tube(mat, (x0, v + r, z), (x1, v + r, z), r, 16)
        for x, s in ((x0, -1), (x1, 1)):
            p.lathe("shadow" if open_ else mat, at(x - s * 0.004, v + r, z, 0, 0, -s * 90), [(r * 0.93, 0), (0, 0)], 14)
            p.lathe(mat, at(x, v + r, z, 0, 0, -s * 90), [(r, 0), (r * 0.90, 0), (r * 0.90, -0.03)], 16)
    # On the floor shelf the heavy lengths, chocked; over them flanges and valves; then boxes; lagging and quilts at the top, where it is dry.
    for k, (z, r, mat, x1) in enumerate(((0.40, 0.17, "mill_pipe", 1.0), (0.76, 0.17, "mill_pipe", 0.7), (1.08, 0.14, "oxide", 0.95), (0.58, 0.14, "steel", 0.4))):
        lying(-3.45 + 0.07 * k, x1, 0.235 + (0.29 if k == 3 else 0), z, r, mat)
    for k in range(3):
        lying(-3.3, -1.5 + 0.1 * k, 0.235 + 0.30, 0.95 + k * 0.07 - 0.02, 0.045, ("copper", "steel", "copper")[k])
    for k, x in enumerate((1.55, 2.13, 2.78)):
        p.lathe(("store_grey", "store_orange", "store_grey")[k], at(x, 0.235, 0.72 + 0.05 * k), [(0, 0), (0.27, 0), (0.285, 0.02), (0.275, 0.04), (0.275, 0.29), (0.288, 0.31), (0.275, 0.33), (0.275, 0.60), (0.288, 0.62), (0.275, 0.64), (0.275, 0.86), (0.285, 0.88), (0.265, 0.89), (0.265, 0.87), (0, 0.87)], 28)
        fit.lay_over(p, at(x, 0.235 + 0.46, 0.72 + 0.05 * k, (-9, 14, 4)[k]) @ at(0, 0, 0.275, 0, 0, (2, -3, 1)[k]), ("drum_a", "drum_b", "drum_c")[k], 0.105, 0.03, 0.0012, 0.06)
    for k in range(6):  # flanges in stacks, by size
        x, r = -3.12 + k * 0.52, (0.24, 0.20, 0.24, 0.16, 0.22, 0.13)[k]
        for j in range((5, 3, 2, 6, 4, 7)[k]):
            c = at(x + q.uniform(-0.012, 0.012), 1.735 + j * 0.046, 0.62 + 0.18 * (k % 2) + q.uniform(-0.012, 0.012), q.uniform(0, 60))
            p.lathe(("mill_grey", "steel", "oxide", "steel", "mill_grey", "steel")[k], c, [(r * 0.45, 0.0), (r, 0.0), (r, 0.040), (r * 0.62, 0.044), (r * 0.45, 0.044)][::-1], 24)
    for k, x in enumerate((0.42, 0.95)):
        valve(p, (x + 0.02, 1.735 + 0.20, 0.80), (0, 0, 1), 0.11, "mill_pipe", (0, 1, 0), 80 + k, True)
    for k, (x, w, h, d, mat) in enumerate(((1.62, 0.62, 0.44, 0.70, "store_grey"), (2.36, 0.58, 0.30, 0.66, "store_pale"), (2.34, 0.50, 0.26, 0.55, "store_grey"), (3.02, 0.52, 0.52, 0.70, "store_pale"))):
        v = 1.735 + (0.30 if k == 2 else 0)
        c = at(x, v + h / 2, 0.72, q.uniform(-4, 4))
        shell(p, mat, c, (w, h, d), 0.012, 0.005)
        shell(p, mat, c @ at(0, h / 2 - 0.02, 0), (w + 0.016, 0.040, d + 0.016), 0.010, 0.003)
        for t in (-0.3, 0.3):
            p.box("steel", c @ at(t * w, h / 2 - 0.05, d / 2 + 0.010), (0.045, 0.075, 0.010), 0.002)
        if k != 1:
            mark(p, c @ at((-0.02, 0, 0.03, 0.05)[k], -0.05, d / 2 + 0.001), ("case_a", "", "case_b", "case_c")[k], 0.085, (1, 0, -2, 3)[k])
    for k in range(9):  # boxes with a card in the front of each
        x = -3.18 + k * 0.44 + (0.25 if k > 4 else 0)
        h = (0.30, 0.30, 0.22, 0.30, 0.38, 0.30, 0.22, 0.30, 0.30)[k]
        c = at(x, 3.235, 0.86 + q.uniform(-0.03, 0.05), q.uniform(-3, 3))
        pierced(p, ("cast_dark", "mill_grey", "cast_dark", "mill_orange", "mill_grey")[k % 5], c @ at(0, 0, 0.33), [(-0.20, 0), (0.20, 0), (0.20, h * 0.62), (0.15, h * 0.62), (0.13, h * 0.45), (-0.13, h * 0.45), (-0.15, h * 0.62), (-0.20, h * 0.62)], [], 0.008, 0)
        for s in (-1, 1):
            pierced(p, ("cast_dark", "mill_grey", "cast_dark", "mill_orange", "mill_grey")[k % 5], c @ at(s * 0.20, 0, 0, 90), [(-0.33, 0), (0.33, 0), (0.33, h), (-0.33, h * 0.62)][::1], [], 0.008, 0)
        p.box("cast_dark", c @ at(0, h * 0.20, 0), (0.38, h * 0.4, 0.62), 0)
        shell(p, "skin_white", c @ at(0, h * 0.24, 0.336), (0.12, 0.06, 0.003), 0.004, 0)
    for k in range(5):  # cable on reels
        c = at(1.30 + k * 0.46, 3.235 + 0.23, 0.72, 0, FACE)
        if k == 3:
            continue
        c = at(1.30 + k * 0.46, 3.235 + 0.23, 0.72, 90 + q.uniform(-5, 5), FACE)
        p.lathe("alu", c, [(0.05, -0.17), (0.23, -0.17), (0.23, -0.155), (0.12, -0.155), (0.12, 0.155), (0.23, 0.155), (0.23, 0.17), (0.05, 0.17)], 26)
        p.lathe(("cable", "cable_red", "cable", "", "cable_pale")[k], c, [(0.12, -0.153)] + [(0.185 + 0.006 * (j % 2), -0.150 + j * 0.0215) for j in range(15)] + [(0.12, 0.153)], 24)
    for k in range(6):  # quilts, rolled and tied; a coil of lagging; and at the end nothing, for that has been used
        x, r = -3.05 + k * 0.50, q.uniform(0.17, 0.215)
        if k == 4:
            continue
        c = at(x, 4.635 + r, 0.72, 0, FACE)
        p.lathe(("quilt_old", "quilt_grey", "quilt", "lagging", "", "quilt_old")[k], c, [(0, -0.52), (r * 0.9, -0.50), (r, -0.46), (r * 0.97, -0.24), (r * 0.90, -0.22), (r * 0.97, -0.20), (r, 0.0), (r * 0.97, 0.20), (r * 0.90, 0.22), (r * 0.97, 0.24), (r, 0.46), (r * 0.9, 0.50), (0, 0.52)], 22)
        for v in (-0.22, 0.22):
            strap(p, c @ Vector((0, v, 0)), (0, 0, 1), r * 0.91, 0.025, "strap", 22)
    loft(p, "mill_pale", at(1.75, 4.635, 0.72, 4, -90), [(0.95, 0.80, 0.02, 0.0), (0.95, 0.80, 0.02, 0.38), (0.93, 0.78, 0.02, 0.40)], n=2)
    for x in (1.45, 2.05):
        p.box("strap", at(x, 4.635 + 0.202, 0.72, 4), (0.035, 0.412, 0.83), 0)
    tap(p, 6.6, [(TAP[0], 6.6, -DEEP - 0.02)])
    through(p, TAP[0], 6.6, TAP[2])
    lane(p, 7.36, 0.42, 11)
    mark(p, at(-0.05, 4.57, 1.29), "spares", 0.085)
    p.done()


def door_bay():
    """A bay with the way through in its middle. The plate is carried round the opening by a stouter frame; switchgear on one hand, purge gas on the other."""
    p = Raw("WallDoor")
    stops = (-2.9, -1.12, 1.12, 2.9)
    behind(p, stops, 0.0, 8.0)
    p.box("shadow", at(0, 3.02, -DEEP - 0.04), (2.4, 0.34, 0.02), 0)  # over the door
    for x in stops:
        rib(p, at(), x, 0.0, 7.82)
        foot(p, x)
        welded(p, at(), x, 0.10, 3.2, seed=8)
    for a, b in bays(stops, -4.0, 4.0):
        shut = a < 0 < b
        for y0, y1, mat in ((0.0, DARK, "mill_grey"), (DARK, 7.82, "mill_pale")):
            plating(p, at(), a + 0.014, b - 0.014, max(y0, 2.95) if shut else y0, y1, mat, seams=() if y0 == 0 else (2.72, 5.82), fine=1.8) if not (shut and y0 == 0) else None
        if not shut:
            sheet(p, at(), a + 0.11, b - 0.11 + (0.04 if b > 3 else 0), 0.06, LONGS * 4, "mill_grey")
    p.box("mill_grey", at(0, 1.45, -DEEP + 0.004), (2.2, 2.95, 0.02), 0)
    p.box("mill_frame", at(0, 2.90, -0.14), (2.24, 0.03, 0.44), 0.004)  # over it, for what falls
    butted(p, 0.02, DARK, "mill_grey", (0.0, 3.2))
    butted(p, DARK, 7.82, "mill_pale", (0.0, 3.2))
    girder(p, 7.95)
    fit.cabinet(p, at(-2.02, 0.0, -0.10), 1.30, 2.05, 0.46, 61, "mill_grey", True, ("lamp_dead", "lamp_green"), 2, 0.0, 2, "doors")
    fit.loom(p, [(-2.3, 2.15, 0.10), (-2.3, 2.9, 0.04), (-2.35, 6.2, 0.04), (-2.35, 7.3, 0.34)], 5, 12, 0.036, (0.012, 0.02), tie=0.8, sides=6, step=0.3, wall=-DEEP)
    # Nitrogen, to lay the dust if it ever caught: five bottles in a rack, one gone, a pipe up from their heads.
    for k in range(5):
        x = 1.50 + k * 0.30
        if k != 3:
            p.lathe("skin_white" if k != 1 else "mill_orange", at(x, 0.09, 0.09), [(0, 0), (0.11, 0.0), (0.122, 0.02), (0.122, 1.32), (0.10, 1.44), (0.045, 1.51), (0.045, 1.55), (0, 1.55)], 16)
            p.lathe("steel", at(x, 1.64, 0.09), [(0.030, 0), (0.030, 0.10), (0.018, 0.12), (0, 0.12)], 8)
            p.pipe("copper", [(x, 1.71, 0.09), (x, 1.71, 0.02), (x, 1.90, -0.06)], 0.008, 0.03, 6)
        p.lathe("steel", at(x, 0.03, 0.09), [(0.135, 0.0), (0.135, 0.09), (0.128, 0.09)], 14)
    p.box("mill_frame", at(2.10, 0.025, 0.09), (1.62, 0.05, 0.32), 0.006)
    for y in (0.55, 1.18):
        channel(p, (1.30, y, -0.045), (2.90, y, -0.045), 0.08, 0.05, -1)
        p.box("strap", at(2.10, y, 0.216), (1.52, 0.045, 0.006), 0)
        for x in (1.33, 2.87):
            p.box("strap", at(x, y, 0.09), (0.006, 0.045, 0.26), 0)
    p.box("copper", at(1.42, 1.90, -0.06), (0.05, 0.062, 0.062), 0.006)
    pipe(p, [(1.42, 1.90, -0.06), (2.86, 1.90, -0.06), (2.86, 7.2, -0.06), (2.86, 7.2, -DEEP - 0.02)], 0.024, "copper", sides=8)
    lane(p, 7.36, 0.42, 7, arms=stops)
    mark(p, at(2.10, 2.20, SHEET + 0.01), "purge", 0.16)
    quilt(p, at(), 0.0, 5.35, 1.96, 2.3, 63, tie=0.40, mat="quilt_old", fat=FAT, fine=1.35)
    p.done()


# --- above the walk ---------------------------------------------------------------------------------------------

WALK, SHOULDER = 11.20, 19.15  # the girder over the walk, and where the slope begins


def above(p, stops=STOPS, clear=False, low="mill_pale", high="mill_grey"):
    """Hull from the walk to the shoulder. What a hand can reach is as it is at the landing; over that everything is bigger and plainer.
    `clear`: the middle is kept free for a door and a flue."""
    behind(p, stops, 8.0, 19.2)
    for x in stops:
        rib(p, at(), x, LEVEL, WALK - 0.20)
        welded(p, at(), x, LEVEL + 0.05, WALK - 0.24, seed=9)
        rib(p, at(), x, WALK + 0.20, SHOULDER)
    for a, b in bays(stops, -4.0, 4.0):
        plating(p, at(), a + 0.014, b - 0.014, LEVEL, WALK - 0.2, low, seams=(LEVEL + 2.72,), fine=2.2, near=(LEVEL, WALK - 0.2))
        plating(p, at(), a + 0.014, b - 0.014, WALK - 0.2, 19.2, high, seams=(13.4, 16.3), fine=4)
    wired(p, at(), stops[0], LEVEL, WALK - 0.20, 1, None if clear else LEVEL + 1.30)
    if len(stops) > 1:
        wired(p, at(), stops[-1], LEVEL, WALK - 0.20, -1)
    butted(p, LEVEL, WALK - 0.2, low, (LEVEL, WALK - 0.2))
    butted(p, WALK - 0.2, 19.2, high, (0, 0))
    girder(p, WALK, 0.44, 0.44)
    p.box("mill_deck", at(0, LEVEL - 0.006, -0.02), (BAY, 0.012, 0.66), 0)  # nothing falls down behind
    for k, y in enumerate((0.42, 0.60)):  # two small pipes, the length of the ship; under the sill where there is a door
        r, mat = 0.032 - k * 0.010, ("lagging", "mill_pipe")[k]
        a, low = 1.42 - k * 0.10, LEVEL - 0.17 - k * 0.08
        under = [(-a, LEVEL + y, 0.10), (-a, low, 0.10), (a, low, 0.10), (a, LEVEL + y, 0.10)] if clear else []
        pipe(p, [(-4.0, LEVEL + y, 0.10), *under, (4.0, LEVEL + y, 0.10)], r, mat, sides=10)
        for x in stops:
            strap(p, (x, LEVEL + y, 0.10), (1, 0, 0), r, 0.03, sides=10)
            p.box("steel", at(x, LEVEL + y, 0.036), (0.030, 0.012, 0.075), 0)
    q = random.Random(round(sum(stops) * 7) + len(stops) + clear)
    for i in range(3):  # and its cables, slack from hook to hook under the shoulder
        r, u = q.uniform(0.030, 0.052), i * 0.09
        ends = [-4.0, *stops, 4.0]
        pts = []
        for a, b in zip(ends, ends[1:]):
            for j in range(6):
                t = j / 6
                hang = (0.18 + 0.05 * i) * 4 * ((t * 0.5 + 0.5) * (1 - (t * 0.5 + 0.5)) if a == -4.0 else (t * 0.5) * (1 - t * 0.5) if b == 4.0 else t * (1 - t))
                pts.append(Vector((a + (b - a) * t, 18.0 - hang - u * 0.6, 0.12 + u)))
        pts.append(Vector((4.0, 18.0 - (0.18 + 0.05 * i) - u * 0.6, 0.12 + u)))
        skin(p, "cable", [[c + Vector((0, math.cos(h * math.tau / 6), math.sin(h * math.tau / 6))) * r for h in range(6)] for c in pts])
    for x in stops:
        p.box("steel", at(x, 17.90, 0.17), (0.05, 0.05, 0.36), 0)


def clad(p, x0, x1, r=MAIN[2], y=MAIN[0], z=MAIN[1], mat="alu"):
    """A length of the main: bright sheet rolled round the wadding, a lap along it, and a band wherever one sheet meets the next."""
    if x1 - x0 < 0.05:
        return
    p.tube(mat, (x0, y, z), (x1, y, z), r, 34)
    n = max(1, round((x1 - x0) / 0.98))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        p.lathe(mat, at(x, y, z, 0, 0, -90), [(r, -0.040), (r + 0.007, -0.034), (r + 0.007, -0.026), (r, -0.020)], 34)  # a bead rolled in it, to stiffen it
        strap(p, (min(max(x, x0 + 0.02), x1 - 0.02), y, z), (1, 0, 0), r + 0.001, 0.026, sides=34)
        c = at(min(max(x, x0 + 0.02), x1 - 0.02), y, z, 0, 38)
        p.box("steel", c @ at(0, 0, r + 0.014), (0.030, 0.050, 0.018), 0.002)
    p.box(mat, at((x0 + x1) / 2, y, z, 0, 52) @ at(0, 0, r + 0.0025), (x1 - x0 - 0.02, 0.030, 0.006), 0)


def capped(p, x, s, r=MAIN[2], y=MAIN[0], z=MAIN[1]):
    """Where the cladding stops short: its end closed with a ring, and the pipe itself going on out of it."""
    p.lathe("alu", at(x, y, z, 0, 0, -90 * s), [(r, -0.004), (r, 0.004), (r - 0.13, 0.010)], 34)


def carried(p, xs, main=True):
    """What the pipes stand on: an arm off each frame, and over it a second for the smaller ones."""
    y, z, r = MAIN
    for x in xs:
        if main:
            under = y - r - 0.012
            pierced(p, "mill_frame", at(x, 0, 0, 90), [(0.34, WALK + 0.22), (-0.24, WALK + 0.22), (-z - 0.40, under - 0.13), (-z - 0.40, under - 0.03), (0.34, under - 0.03)], [], 0.016, 0.002)
            p.box("mill_frame", at(x, under - 0.02, (z + 0.40 - 0.34) / 2), (0.16, 0.018, z + 0.74), 0.002)
            for t in (-1, 1):  # two cheeks it cannot roll out of
                p.box("mill_frame", at(x, under + 0.055, z + t * 0.24, 0, t * 27), (0.15, 0.16, 0.014), 0.002)
            strap(p, (x, y, z), (1, 0, 0), r + 0.002, 0.055, sides=34)
            for t in (-1, 1):
                p.box("steel", at(x, y - 0.02, z + t * (r + 0.022)), (0.055, 0.09, 0.026), 0.002)
        base = RACK[0][0] - RACK[0][2] - 0.008
        p.box("mill_frame", at(x, base - 0.045, 0.30), (0.075, 0.09, 1.30), 0.003)
        p.box("mill_frame", aim((x, base - 0.62, -0.02), (x, base - 0.09, 0.72)), (0.06, 0.92, 0.012), 0)
        for yy, zz, rr, _ in RACK:
            p.pipe("steel", [(x, base, zz - rr - 0.012), (x, yy, zz - rr - 0.012), *[(x, yy + (rr + 0.012) * math.sin(math.radians(a)), zz - (rr + 0.012) * math.cos(math.radians(a))) for a in (45, 90, 135)], (x, yy, zz + rr + 0.012), (x, base, zz + rr + 0.012)], 0.009, 0.02, 6)
            if yy - rr - base > 0.012:
                p.box("steel", at(x, (yy - rr + base) / 2, zz), (0.07, yy - rr - base, rr * 1.2), 0)


def mains(p, stops=STOPS, what="plain", rack=True):
    """All that runs the length of the hall, where it crosses this bay. `what`: what there is on the main here."""
    y, z, r = MAIN
    xs = [x for x in stops if x]
    gaps = {"plain": (0.62,), "joint": (-0.95, 0.95), "valve": (), "bare": (), "out": (), "door": (0.0,)}[what]
    mid = {"joint": (-0.95, 0.95), "valve": (-1.0, 1.0), "bare": (-0.88, 1.06), "out": (-1.30, 1.30)}.get(what)
    ends = [-4.0]
    if mid:
        ends += [mid[0], mid[1], 4.0]
        pairs = [(-4.0, mid[0]), (mid[1], 4.0)]
    else:
        pairs = [(-4.0, gaps[0] - 0.10), (gaps[0] + 0.10, 4.0)]
    for k, (a, b) in enumerate(pairs):
        clad(p, a, b)
        capped(p, b if k == 0 else a, 1 if k == 0 else -1)
    if not mid:
        p.tube("mill_pipe", (gaps[0] - 0.11, y, z), (gaps[0] + 0.11, y, z), 0.36, 28)
        flange(p, (gaps[0], y, z), (1, 0, 0), 0.36, "mill_frame", 16, 28)
    elif what == "joint":  # it shrinks four centimetres when it is filled: a steel bellows takes that up, and rods keep it from taking up more
        p.tube("mill_pipe", (mid[0], y, z), (mid[1], y, z), 0.36, 28)
        line = []
        for k in range(11):
            v = -0.42 + k * 0.076
            line += [(0.375, v), (0.435, v + 0.022), (0.435, v + 0.050), (0.375, v + 0.072)]
        p.lathe("steel", at(0, y, z, 0, 0, -90), line, 34)
        for x in (-0.60, 0.60):
            flange(p, (x, y, z), (1, 0, 0), 0.36, "mill_frame", 16, 28)
            for k in range(4):
                a = math.radians(45 + 90 * k)
                p.box("mill_frame", at(x * 0.93, y + 0.55 * math.sin(a), z + 0.55 * math.cos(a), 0, -math.degrees(a)), (0.030, 0.14, 0.24), 0.003)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            c = (y + 0.58 * math.sin(a), z + 0.58 * math.cos(a))
            p.tube("steel", (-0.64, *c), (0.64, *c), 0.017, 8)
            for x in (-0.60, -0.52, 0.52, 0.60):
                p.lathe("steel", at(x, *c, 0, 0, 90), [(0, -0.016), (0.034, -0.016), (0.034, 0.016), (0, 0.016)], 6)
    elif what == "valve":  # and a way round it, so that it can be opened against no weight
        valve(p, (0, y, z), (1, 0, 0), 0.36, "mill_grey", (0, 0.35, 1), 90, True)
        for t in (-1, 1):
            p.tube("mill_pipe", (t * 0.38, y, z), (t * 1.01, y, z), 0.36, 28)
        pts = [(-0.80, y + 0.30, z), (-0.80, y + 0.72, z), (0.80, y + 0.72, z), (0.80, y + 0.30, z)]
        pipe(p, pts, 0.050, "mill_pipe", [((-0.45, y + 0.72, z), (1, 0, 0))], sides=12)
        valve(p, (0.12, y + 0.72, z), (1, 0, 0), 0.050, "mill_pipe", (0, 0.4, 1), 91)
    elif what == "bare":  # its cladding has been had off for something: canvas, bands, and at one end the pipe
        p.tube("mill_pipe", (mid[0], y, z), (mid[1], y, z), 0.36, 28)
        wraps(p, (mid[0] + 0.02, y, z), (0.70, y, z), 0.41, 0.50, 30)
        p.lathe("quilt", at(0.72, y, z, 0, 0, -90), [(0.44, -0.03), (0.43, 0.02), (0.37, 0.05), (0.36, 0.06)], 26)
    elif what == "out":  # a length has been taken down: blanked at both ends, and hung on chains until there is another
        for s, x in ((-1, mid[0]), (1, mid[1])):
            p.tube("mill_pipe", (x, y, z), (x - s * 0.16, y, z), 0.36, 28)
            blank(p, (x - s * 0.18, y, z), (-s, 0, 0), 0.36, n=16, sides=28)
        c = at(-0.06, y - 0.06, z + 0.34, -5, 0, 3.5)
        a, b = (c @ Vector((t * 0.86, 0, 0)) for t in (-1, 1))
        p.tube("mill_pipe", a, b, 0.36, 28)
        for e, s in ((a, -1), (b, 1)):
            w = along(e, (b - a) * s)
            out = 0.36 * 1.16 + 0.045
            p.lathe("mill_frame", w, [(0.36, -0.06), (out, -0.040), (out, 0.0), (0.33, 0.0), (0.33, -0.30)], 28)
            p.lathe("shadow", w, [(0.332, -0.10), (0, -0.10)], 20)
        for t in (-0.55, 0.55):
            q = c @ Vector((t, 0, 0))
            strap(p, q, b - a, 0.362, 0.05, "strap", 28)
            top = Vector((q.x, 16.2, q.z - 0.10))
            for k in range(int((top.y - q.y - 0.38) / 0.104)):
                v = q.lerp(top, (0.40 + k * 0.104) / (top.y - q.y))
                p.pipe("steel", [at(v.x, v.y, v.z, 90 * (k % 2)) @ Vector((0.026 * math.cos(j * math.tau / 6), 0.068 * math.sin(j * math.tau / 6), 0)) for j in range(7)], 0.0095, 0.004, 4)
        p.box("mill_yellow", at(0, 16.28, z + 0.26), (4.0, 0.16, 0.10), 0.004)  # the beam they hung it from
        for x in (-2.0, 0.0, 2.0):
            p.box("mill_yellow", at(x, 16.28, 0.40), (0.10, 0.12, 0.90), 0.004)
    if rack:
        for k, (yy, zz, rr, mat) in enumerate(RACK):
            pipe(p, [(-4.0, yy, zz), (4.0, yy, zz)], rr, mat, [((x, yy, zz), (1, 0, 0)) for x in ((0.75,), (-1.15,), ())[k]], sides=(20, 14, 8)[k])
    carried(p, [x for x in (xs if len(xs) > 1 else (-2.0, 2.0))])


def receiver(p, mat, bands, seed):
    """Compressed air for the rolls, in saddles over the pipe that fills it."""
    y, z, r = 16.55, 0.85, 0.84
    c = at(0, y, z, 0, 0, 90)
    head = [(r * math.cos(math.radians(a)), 2.32 + 0.56 * math.sin(math.radians(a))) for a in (0, 20, 38, 54, 68, 80)]
    p.lathe(mat, c, [(0, -2.88), *[(a, -b) for a, b in head[::-1]], *head, (0, 2.88)], 30)
    for x in bands:
        p.lathe(mat if mat != "alu" else "steel", at(x, y, z, 0, 0, 90), [(r - 0.002, -0.012), (r + 0.007, 0.0), (r - 0.002, 0.012)] if mat != "alu" else [(r, -0.02), (r + 0.005, -0.02), (r + 0.005, 0.02), (r, 0.02)], 30)
    for x in (-1.9, 1.9):
        cup = [(-z - (r + 0.012) * math.sin(math.radians(t)), y - (r + 0.012) * math.cos(math.radians(t))) for t in range(62, -63, -14)]
        pierced(p, "mill_frame", at(x, 0, 0, 90), [(0.34, 15.40), (0.34, 14.92), (0.10, 14.92), (-1.60, 15.50), (-1.66, cup[0][1]), *cup, (0.10, cup[-1][1]), (0.34, cup[-1][1] + 0.2)], [], 0.026, 0.004)
        strap(p, (x, y, z), (1, 0, 0), r, 0.10, sides=30)
    lid = at(0, y, z + r, 0, FACE)
    p.lathe("mill_grey", lid, [(0.25, -0.08), (0.25, 0.06), (0.31, 0.06), (0.31, 0.115), (0.10, 0.125), (0, 0.128)], 24)
    ring_of(p, lid, 10, 0.28, 0.016, 0.115)
    yy, zz, rr, _ = RACK[0]
    for k, x in enumerate((-1.15, 1.35)):  # up out of the rack at one end, and back down to it at the other
        pipe(p, [(x, yy + rr - 0.03, zz), (x, y - r + 0.03, zz)], 0.075, "mill_pipe", [((x, 15.32, zz), (0, 1, 0))], sides=14)
        p.lathe("mill_pipe", at(x, yy + rr - 0.02, zz), [(0.13, -0.02), (0.12, 0.02), (0.076, 0.05)], 14)
        if k == 0:
            valve(p, (x, 15.32, zz), (0, 1, 0), 0.075, "mill_pipe", (0, 0, 1), seed, True)
    p.lathe("bronze", at(-2.2, y + r - 0.03, z), [(0.05, 0), (0.05, 0.10), (0.075, 0.11), (0.075, 0.24), (0.05, 0.28), (0, 0.28)], 12)


def grille(p, x, y, w, h, n=9):
    """Where the hall's air is drawn out through the hull: a deep square throat, slats, and the wall round it grey with what went by."""
    c = at(x, y, -DEEP)
    bezel(p, "mill_frame", c, (w + 0.16, h + 0.16, 0.05), (w, h, 0.03), 0.42, 0.006, n=3)
    p.box("shadow", c @ at(0, 0, 0.02), (w + 0.02, h + 0.02, 0.01), 0)
    for k in range(n):
        p.box("alu", c @ at(0, h * ((k + 0.5) / n - 0.5), 0.33, 0, 38), (w - 0.01, 0.17, 0.006), 0)
    for u in (-0.5, 0.0, 0.5):
        p.box("mill_frame", c @ at(u * (w - 0.06), 0, 0.24), (0.014, h, 0.10), 0)
    for k in range(6):
        for s in (-1, 1):
            stub(p, c @ at(s * (w / 2 + 0.045), h * (k / 5 - 0.5) * 0.98, 0.42, 0, FACE), 0.012)


def reel(p, x, y):
    """For washing down: thirty metres of hose on a drum, in reach of the walk."""
    c = at(x, y, 0.24, 0, FACE)
    p.lathe("mill_frame", c, [(0, -0.16), (0.44, -0.16), (0.46, -0.13), (0.46, -0.115), (0.16, -0.115), (0.16, 0.115), (0.46, 0.115), (0.46, 0.13), (0.44, 0.15), (0.20, 0.15), (0.18, 0.16), (0, 0.16)], 34)
    line = []
    for k in range(7):  # the hose: turns lying side by side
        v = -0.098 + k * 0.0327
        line += [(0.395, v - 0.015), (0.411, v - 0.008), (0.411, v + 0.008), (0.395, v + 0.015)]
    p.lathe("rubber", c, [(0.16, -0.113), *line, (0.16, 0.113)], 34)
    for s in (-1, 1):
        p.box("mill_frame", at(x + s * 0.0, y, 0.24 + s * 0.20), (0.09, 0.09, 0.05), 0.004)
    p.box("mill_frame", at(x, y - 0.02, -0.02), (0.46, 0.20, 0.03), 0.004)
    p.box("mill_frame", at(x, y, 0.10), (0.08, 0.14, 0.26), 0.004)
    p.pipe("rubber", [(x + 0.41, y, 0.30), (x + 0.42, y - 0.55, 0.28), (x + 0.26, y - 0.86, 0.20), (x + 0.10, y - 0.62, 0.10), (x + 0.10, y - 0.50, 0.06)], 0.017, 0.16, 10)
    p.lathe("bronze", at(x + 0.10, y - 0.52, 0.06), [(0.018, -0.04), (0.024, 0.0), (0.024, 0.06), (0.013, 0.16), (0.017, 0.19), (0, 0.19)], 12)


def upper():
    sheets = {0: ((-3.89, -2.11, 8.75, 10.6),), 1: ((-1.89, -0.11, 8.75, 10.6), (0.11, 1.89, 8.75, 10.6)), 3: ((2.11, 3.89, 8.75, 10.6),), 4: ((-3.89, -1.41, 8.75, 10.6),), 5: ((0.11, 1.89, 15.2, 17.2),), 6: ((-3.89, -2.11, 8.75, 10.6),)}
    quilts = {0: ((1.0, 9.72, 1.70, 1.95, 71, None),), 1: ((3.0, 9.72, 1.70, 1.95, 73, ("tr", 0.45)), (-3.0, 16.4, 1.70, 1.9, 172, None)), 2: ((-1.0, 9.72, 1.70, 1.95, 74, None),),
              3: ((-1.0, 9.72, 1.70, 1.95, 76, None),), 4: ((2.66, 16.6, 2.30, 1.9, 77, None),), 5: ((-3.0, 9.85, 1.70, 1.7, 78, None), (-1.0, 16.4, 1.70, 2.0, 79, None)), 6: ((3.0, 9.72, 1.70, 1.95, 173, ("tl", 0.6)),)}
    on = ("plain", "joint", "valve", "bare", "door", "plain", "out")
    for k in range(7):
        p = Raw(f"WallUpper{k}")
        stops = (-1.32, 1.32) if k == 4 else STOPS
        above(p, stops, k == 4)
        for x0, x1, y0, y1 in sheets.get(k, ()):
            sheet(p, at(), x0, x1, y0, y1, "mill_pale" if y0 < 9 else "mill_grey")
        for x, y, w, h, seed, fallen in quilts.get(k, ()):
            quilt(p, at(), x, y, w, h, seed, tie=0.42, fallen=fallen, fat=FAT, fine=1.5)
        mains(p, stops, on[k])
        if k in (0, 3):
            receiver(p, ("mill_pale", "", "", "alu")[k], (-2.1, -0.7, 0.7, 2.1) if k == 0 else (-1.4, 0.0, 1.4), k)
        elif k == 2:
            grille(p, 1.0, 16.5, 1.55, 1.75)
            fit.cabinet(p, at(1.0, LEVEL + 0.0, -0.10), 0.82, 1.62, 0.34, 81, "mill_grey", True, ("lamp_dead", "lamp_dead"), 1, 0.0, 1, "warm")
            fit.loom(p, [(0.86, 9.72, 0.08), (0.86, 10.4, 0.02), (0.95, 10.95, 0.03)], 4, 82, 0.030, (0.010, 0.018), tie=0.6, sides=6, step=0.24, wall=-DEEP)
        elif k == 5:
            grille(p, 3.0, 16.5, 1.55, 1.75)
            reel(p, 1.0, 9.65)
        elif k == 1:
            fit.box(p, at(-3.05, 9.55, -DEEP + 0.13), 0.46, 0.62, 0.20, "mill_grey", 4, 83, None)
            fit.box(p, at(-2.45, 9.72, -DEEP + 0.13), 0.30, 0.34, 0.15, "skin_pale", 2, 84, "lamp_dead")
        if k in (0, 5):
            mark(p, at(-3.0 if k == 0 else 3.0, 10.0, -DEEP + 0.14), "deck", 0.52)
        if k in (1, 3):
            mark(p, at(-2.9, MAIN[0], MAIN[1] + MAIN[2]), "main", 0.17)
        p.done()


# --- the ring frames and the roof: broad true shapes, for they are far overhead ------------------------------------------

OUTER = [(20.0, 0.0), (20.0, 19.0), (12.0, 30.0), (0.0, 32.5)]


def inside(d):
    """The hull's outline, d further in."""
    out = []
    lines = [(Vector((*OUTER[k], 0)), Vector((*OUTER[k + 1], 0))) for k in range(3)]
    moved_ = []
    for a, b in lines:
        w = (b - a).normalized()
        n = Vector((-w.y, w.x, 0))
        moved_.append((a + n * d, w))
    out.append(moved_[0][0])
    for (a, u), (b, v) in zip(moved_, moved_[1:]):
        t = (b - a).cross(v).z / u.cross(v).z
        out.append(a + u * t)
    a, u = moved_[-1]
    out.append(a + u * (-a.x / u.x))
    return [(q.x, q.y) for q in out]


def frame():
    """The ring her side frames hang between: a web a metre and a half deep with rolled holes in it, stiffened between them, a flange along its
    inner edge. Welded up out of lengths, a plate over every joint."""
    p = Raw("Frame")
    inner = inside(1.5)
    for s in (-1, 1):
        for k in range(3):
            a, b, c, d = (Vector((s * x, y, 0)) for x, y in (OUTER[k], OUTER[k + 1], inner[k + 1], inner[k]))
            long = (c - d).length
            way, cuts, spots = (c - d).normalized(), [], []
            n = int((long - 1.4) / 2.4)
            deep = Vector((-way.y, way.x, 0)) * s  # from the hull in
            for i in range(n):
                m = d + way * (1.4 + i * 2.4 if k else 2.6 + i * 2.4) - deep * 0.78
                if k == 0 and (abs(m.y - 7.36) < 0.75 or abs(m.y - 8.0) < 0.6):
                    continue
                wide = 0.58 if k == 0 and abs(m.y - MAIN[0]) < 0.1 else 0.44  # the main goes through this one
                spots.append((m, wide))
                cuts.append([(m.x + wide * math.cos(j * math.tau / ROUND), m.y + wide * math.sin(j * math.tau / ROUND)) for j in range(ROUND)])
            line = [(q.x, q.y) for q in (a, b, c, d)]
            pierced(p, "mill_frame", at(), line if s > 0 else line[::-1], cuts, 0.030, 0.003)
            for m, wide in spots:  # the rolled lip that keeps a hole from tearing
                for z in (-1, 1):
                    p.lathe("mill_frame", at(m.x, m.y, z * 0.013, 0, FACE * z), [(wide + 0.035, 0), (wide + 0.012, 0.030), (wide - 0.002, 0.034), (wide - 0.002, 0.0)], ROUND)
            side_ = Vector((0, 0, 1))
            # The flange, two lengths and a joint; and flats across the web, between its holes.
            skin(p, "mill_frame", [[q + deep * u + side_ * v for u, v in ((-0.004, -0.33), (0.036, -0.33), (0.036, 0.33), (-0.004, 0.33))] for q in (d - way * (0.0 if k == 0 else 0.02), c + way * 0.02)])
            for i in range(n + 1):
                m = d + way * ((0.2 if k else 1.4) + i * 2.4)
                if k == 0 and abs(m.y - LEVEL - 0.6) < 0.15:
                    m.y = LEVEL + 0.82  # clear of the two small pipes along the walk, and of their bushes
                if (m - c).length < 0.6 and k < 2 or (c - m).dot(way) < 0.2:
                    continue
                for z in (-1, 1):
                    skin(p, "mill_frame", [[m - deep * t + way * u + side_ * z * v for u, v in ((-0.008, 0.012), (0.008, 0.012), (0.008, h), (-0.008, h))] for t, h in ((0.0, 0.30), (1.44, 0.16))])
            if k:  # where two lengths meet: a plate each side of the web, one over the flange, and their bolts
                m = d - deep * 0.72
                for z in (-1, 1):
                    q = at(m.x, m.y, z * 0.024, 0, 0, math.degrees(math.atan2(way.y, way.x)) if s > 0 else math.degrees(math.atan2(way.y, way.x)))
                    p.box("mill_frame", q, (0.90, 1.20, 0.018), 0.004)
                    for u in (-0.33, -0.12, 0.12, 0.33):
                        for v in (-0.48, 0.0, 0.48):
                            stub(p, q @ at(u, v, z * 0.009, 0, FACE * z), 0.030)
        # The foot of it: a base plate, two gussets, six bolts into the deck as thick as an arm.
        p.box("mill_frame", at(s * 19.2, 0.025, 0), (2.5, 0.05, 1.10), 0.006)
        for z in (-1, 1):
            for x in (18.62, 19.55):
                pierced(p, "mill_frame", at(s * x, 0.05, z * 0.02, -90 * z), [(0.0, 0.0), (0.46, 0.0), (0.46, 0.06), (0.10, 1.05), (0.0, 1.05)], [], 0.022, 0.003)
            for x in (18.18, 18.92, 19.85):
                p.lathe("steel", at(s * x, 0.05, z * 0.40), [(0.095, 0), (0.095, 0.014), (0, 0.014)], 12)
                p.lathe("steel", at(s * x, 0.064, z * 0.40), [(0.056, 0), (0.056, 0.048), (0.048, 0.055), (0.030, 0.055), (0.030, 0.10), (0, 0.105)], 6)
        # Where the cables go through her, a square coaming packed with rubber.
        q = at(s * 19.48, 7.40, 0)
        for z in (-1, 1):
            bezel(p, "mill_frame", q @ at(0, 0, z * 0.012, 0 if z > 0 else 180), (0.50, 0.42, 0.05), (0.42, 0.34, 0.03), 0.05, 0.004, n=3)
            p.box("rubber", q @ at(0, 0, z * 0.030), (0.43, 0.35, 0.02), 0)
            for v, r in ((LEVEL + 0.42, 0.032), (LEVEL + 0.60, 0.022)):  # and the two small pipes along the walk, each in a bush
                p.lathe("mill_frame", at(s * 19.8, v, z * 0.014, 0, FACE * z), [(r + 0.055, 0), (r + 0.055, 0.010), (r + 0.030, 0.012), (r + 0.026, 0.050), (r + 0.002, 0.052)], 16)
    return p.done()


def lid():
    """Where the roof and the slopes of tools/blender/over.py lie, black and plain: they hide the frames' backs, and are not saved with these."""
    p = Raw("LidCopy")
    for s in (-1, 1):
        for (a, b), (c, d) in zip(OUTER[1:], OUTER[2:]):
            p.slab("shadow", at(0, 0, 38.0), [(s * a, b), (s * c, d), (s * c, d + 0.2), (s * a, b + 0.2)], 76.0, 0)
    p.done()


# --- round the two ways out through the right-hand wall ---------------------------------------------------------------

def round_hole(p, cx, cy, r, out, top, stops, cables):
    """Hull round a great round opening: its plate cut to it, frames and stiffeners stopped off against a ring welded edge-on."""
    def x_at(y):
        d = abs(y - cy)
        return math.sqrt(r * r - d * d) if d < r else 0.0
    circle = [(cx + r * math.cos(k * math.tau / 96), cy + r * math.sin(k * math.tau / 96)) for k in range(96)]
    pierced(p, "mill_pale", at(0, 0, -DEEP + 0.004), [(-4.0, out), (4.0, out), (4.0, top), (-4.0, top)], [circle] if cy - r > out else [], 0.012, 0) if cy - r > out else pierced(
        p, "mill_pale", at(0, 0, -DEEP + 0.004), [(-4.0, out), *[(cx - x_at(out), out)], *[(x, y) for x, y in sorted(((cx - x_at(cy + r * math.sin(math.radians(a))), cy + r * math.sin(math.radians(a))) for a in range(-85, 86, 5) if cy + r * math.sin(math.radians(a)) > out + 0.05), key=lambda q: q[1])], *[(x, y) for x, y in sorted(((cx + x_at(cy + r * math.sin(math.radians(a))), cy + r * math.sin(math.radians(a))) for a in range(-85, 86, 5) if cy + r * math.sin(math.radians(a)) > out + 0.05), key=lambda q: -q[1])], (cx + x_at(out), out), (4.0, out), (4.0, top), (-4.0, top)], [], 0.012, 0)
    p.lathe("mill_frame", at(cx, cy, 0, 0, FACE), [(r + 0.004, -DEEP), (r + 0.004, 0.0), (r + 0.024, 0.0), (r + 0.024, -DEEP)], 96)
    for k in range(1, int(top / LONGS)):
        y = k * LONGS
        gap = x_at(y)
        for a, b in ((-4.0, cx - gap), (cx + gap, 4.0)):
            if b - a > 0.12 and y > out + 0.1:
                p.box("mill_pale", at((a + b) / 2, y, -DEEP + 0.065), (b - a, 0.012, 0.118), 0)
    for x in stops:
        d = abs(x - cx)
        cut = math.sqrt(r * r - d * d) if d < r else 0.0
        for y0, y1 in ((out, cy - cut), (cy + cut, top)) if cut else ((out, top),):
            if y1 - y0 > 0.35:
                rib(p, at(), x, y0, y1)
                if y0 < 0.1:
                    foot(p, x)
    girder(p, 7.95)
    if cables:
        lane(p, 7.36, 0.42, cables, arms=stops)


def ways_out():
    """The port the crew used, and the mouth the ship takes her ore in by: what is round them. The doors themselves are drawn elsewhere."""
    p = Raw("PortWall")
    round_hole(p, 0.0, 1.62, 2.36, 0.0, 7.82, (-3.0, -1.2, 1.2, 3.0), 8)
    quilt(p, at(), -2.1, 5.55, 1.55, 1.9, 95, tie=0.42, fat=FAT, fine=1.35, mat="quilt_old")
    sheet(p, at(), 1.31, 2.89, 4.96, 6.2)
    p.done()
    p = Raw("MouthWall")
    round_hole(p, 0.0, 4.5, 3.84, 0.0, 7.82, (-3.0, 3.0), 0)  # the collar stands where cables would: they go round behind the hull
    p.done()


# --- as it stands in the hall: all of it on the left, in the order of its numbers, for the baking ----------------------------

def left(z, y=0.0):
    return (-19.9, y, z, 90)


def right(z, y=0.0):
    return (19.9, y, z, -90)


STANDS = {
    **{f"WallLower{k}": [left(4 + 8 * k)] for k in range(6)}, "WallDoor": [left(52)], "PortWall": [left(60)], "MouthWall": [left(68)], 
    **{f"WallUpper{k}": [left(4 + 8 * k)] for k in range(6)},
    **{f"WallLower{k}": [right(12 + 8 * (k - 6))] for k in (6, 7, 8)}, "WallUpper6": [right(20)],
    "Frame": [(0, 0, 24, 0), *((0, 0, 8 * k, 0) for k in range(10) if k != 3)],
}
FIXED = tuple(STANDS)


def eyes():
    """Where a head can be: about the floor, on the walks and the bridges, and hanging anywhere on a wall by a climber's feet."""
    out = [(x, y, z) for x in (-15, -9, 0, 9) for y in (0.5, 1.6) for z in range(2, 74, 5)]
    out += [(x, y, z) for x in (-18.6, -17.2) for y in (0.5, 2.2, 4.4, 6.6, 9.6, 12.0, 14.5, 17.5) for z in range(1, 74, 3)]
    out += [(x, y, z) for x in (18.6, 17.2) for y in (0.5, 2.2, 4.4, 6.6, 9.6, 12.0, 14.5, 17.5) for z in range(8, 34, 3)]
    out += [(x, y, z * 0.5) for x in (16.6, 12.0) for y in (0.6, 1.6, 3.2) for z in range(15, 66, 3)]
    out += [(x, y, z) for x in (-16, -13, -9, -3, 3, 12, 18) for y in (13.0, 20.0, 26.0) for z in range(4, 74, 9)]
    out += [(x, y, z * 0.5) for x in (-16.6, -12.0) for y in (0.6, 1.6, 3.2) for z in range(3, 146, 3)]  # going by a wall: every crack in it is passed
    return [(x, -z, y) for x, y, z in out]


def main(out):
    from landing import marks_of
    from shapes import start
    start()
    marks_of("sides")
    lower()
    odd()
    door_bay()
    upper()
    frame()
    ways_out()
    lid()
    finish(out, STANDS, FIXED, PAGES, eyes())


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
