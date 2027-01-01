"""The landing at the head of the stair in Mill Hall 4, and the wall behind it: the first thing anybody sees of the ship.

blender --background --factory-startup --python tools/blender/landing.py -- <work.blend>
Each piece is drawn round its own nought and stood where halls/mill_hall.gd stands it, so that what is baked is what will be seen. The rail,
walkway, bridge, door and switch panel stand in other places too. Light comes from the hall's air, so there are no pages of light.

What it is for. The watch came in here from the crew's side, read the book, counted the breathing sets, looked the hall over and went down.
docs/superpowers/specs/2026-12-28-the-landing.md has the story, and the real sizes this keeps to.
"""
import json
import math
import random
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from fit import DEEP, LONGS, Raw, box, collar, frame, loom, mark, nut, plating, run, tray  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bezel, curve, flex, loft, pierced, rounded, shell, skin, up  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402

# Which pieces share a page, and how many dots across it is.
PAGES = {
    "floor": (4096, ["Platform", "Catwalk", "Bridge"]),
    "rails": (4096, ["Railing", "RailingStub", "RailingTorn", "Stairs", "LampArm", "WalkLamp"]),
    "wall": (4096, ["LandingWall"]),
    "far": (4096, ["EndWall"]),
    "sides": (4096, ["LandingPort", "LandingStar"]),
    "small": (4096, ["LandingFit", "Door", "Panel", "SeatLamp"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
LEVEL = 8.0
HIGH = 3.65  # from the deck up to the girder
# The posts of the bulkhead, across the ship. Doors at 9 to either side go between them, and so does the lamps' switch panel.
POSTS = [-18.2, -16.0, -13.34, -10.67, -8.0, -5.34, -2.67, 0.0, 2.67, 5.34, 8.0, 10.67, 13.34, 16.0, 18.2]
DOORS = (-9.0, 9.0)
WALL = 0.60  # where the inner faces of the posts are, along the hall
POST = 4.0 / 3  # from one post of the rail to the next
RAIL = 1.07
WELL = (-0.17, 1.02)  # the middle of the switch panel's fuse well, and how far out of the wall a fuse sits in it
FUSE_Z = 0.235
FAT = 0.064  # how thick a quilt is between its ties
quilt = partial(fit.quilt, tape=None, slack=1.5)


# --- ways to walk ------------------------------------------------------------------------------

def deck(p, w, d, xs, zs, z0=0.0, t=0.010):
    """Plates a man could lift between two, screwed to the beams under them, their joints filled. x is centred, z runs from z0."""
    p.box("rubber", at(0, -0.014, z0 + d / 2), (w - 0.02, 0.012, d - 0.02), 0)
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(zs, zs[1:]):
            pierced(p, "mill_deck", up((a + b) / 2, -t / 2, (c + e) / 2), rounded(b - a - 0.007, e - c - 0.007, 0.012, 2), [], t, 0)
            n = max(1, round((b - a) / 0.62))
            for k in range(n + 1):
                for z in (c + 0.05, e - 0.05):
                    p.lathe("steel", at(a + 0.05 + (b - a - 0.10) * k / n, 0, z), [(0.013, 0.0006), (0.010, 0.0022), (0, 0.0018)], 7)


def channel(p, a, b, high, wide, side=1, t=0.009, mat="mill_frame"):
    """A rolled steel channel from a to b, standing `high`, its flanges `wide` toward `side`."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    out = (way.cross(Vector((0, 1, 0))) if abs(way.y) < 0.95 else Vector((0, 0, 1))).normalized() * side  # one that stands opens to z
    lift = out.cross(way).normalized()
    lift = lift if lift.y > 0 else -lift
    h = high / 2
    line = [(0, -h), (wide, -h), (wide, -h + t), (t * 1.8, -h + t * 1.3), (t, -h + t * 2.4), (t, h - t * 2.4), (t * 1.8, h - t * 1.3), (wide, h - t), (wide, h), (0, h)]
    skin(p, mat, [[c + out * u + lift * v for u, v in line] for c in (a, b)])


def beam(p, a, b, high, wide, t=0.010, mat="mill_frame"):
    """A rolled joist from a to b, its top along that line: two flanges and a web."""
    a, b, down = Vector(a), Vector(b), Vector((0, -1, 0))
    side = (b - a).cross(down).normalized()
    line = [(-wide / 2, 0), (wide / 2, 0), (wide / 2, t), (t, t * 1.6), (t / 2, t * 2.6), (t / 2, high - t * 2.6), (t, high - t * 1.6), (wide / 2, high - t), (wide / 2, high), (-wide / 2, high),
            (-wide / 2, high - t), (-t, high - t * 1.6), (-t / 2, high - t * 2.6), (-t / 2, t * 2.6), (-t, t * 1.6), (-wide / 2, t)]
    skin(p, mat, [[c + side * u + down * v for u, v in line] for c in (a, b)])


def arm(p, x, front, back, tip, root, t=0.014, wide=0.16, top=-0.27):
    """A tapered arm back to the wall that carries a floor: a web with holes to save weight, and a flange along its foot."""
    w = at(x, 0, 0, 90)  # its x runs to -z
    a, b = -front, -back
    foot = lambda u: top - tip - (root - tip) * ((u - a) / (b - a)) ** 1.4  # noqa: E731
    us = [a + (b - a) * k / 8 for k in range(9)]
    holes = []
    n = max(1, int((b - a) / 0.85))
    for k in range(n):
        u = a + (b - a) * (k + 0.75) / (n + 0.4)
        r = min(0.17, (top - foot(u)) * 0.27)
        if r > 0.05:
            holes.append([(u + r * math.cos(j * math.tau / 14), (top + foot(u)) / 2 + r * math.sin(j * math.tau / 14)) for j in range(14)])
    pierced(p, "mill_frame", w, [(a, top)] + [(u, foot(u)) for u in us] + [(b, top)], holes, t, 0.003)
    skin(p, "mill_frame", [[w @ Vector((u, foot(u) + v, s)) for s, v in ((-wide / 2, 0), (wide / 2, 0), (wide / 2, -0.014), (-wide / 2, -0.014))] for u in us])
    p.box("mill_frame", at(x, (top + foot(b)) / 2, back + 0.010), (wide + 0.12, top - foot(b) + 0.16, 0.020), 0.004)
    for s in (-1, 1):
        for v in (0.12, 0.5, 0.88):
            nut(p, at(x + s * (wide / 2 + 0.01), top + (foot(b) - top) * v, back + 0.020, 0, FACE), 0.016)


def post(p, x, z, high=RAIL, bent=None):
    """One post of the rail: two flat bars, broad at the foot where the load comes, the courses going through between them, on a plate
    with two nuts. `bent`: how far over something pushed it, in degrees."""
    p.box("mill_frame", at(x, 0.006, z), (0.13, 0.012, 0.12), 0.002)
    for s in (-1, 1):
        nut(p, at(x + s * 0.046, 0.012, z, 20), 0.010)
    w = at(x, 0.012, z, 0, bent or 0)
    for s in (-1, 1):
        q = w @ at(s * 0.014, 0, 0, 90)
        pierced(p, "mill_frame", q, [(-0.050, 0), (0.050, 0), (0.026, 0.42), (0.019, high - 0.03), (-0.019, high - 0.03), (-0.026, 0.42)], [], 0.008, 0.002)
    for y in (0.36, 0.71):
        p.lathe("steel", w @ at(0, y - 0.012, 0, 0, 0, 90), [(0.0185, -0.021), (0.0185, 0.021)], 9)
    p.box("steel", w @ at(0, high - 0.038, 0), (0.060, 0.024, 0.030), 0.003)


def hand_bar(p, pts, mat="mill_yellow"):
    """The bar a hand runs along: flat, not round, so that a glove can tell which way it is turned."""
    line, rings = [Vector(q) for q in pts], []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        flat = way.cross(Vector((0, 1, 0)))
        flat = flat.normalized() if flat.length > 0.05 else Vector((1, 0, 0))
        rings.append([c + flat * u + flat.cross(way) * v for u, v in rounded(0.056, 0.038, 0.016, 3)])
    skin(p, mat, rings)


def welded(p, w, x, y0, y1, mat="mill_frame", seed=1):
    """Up the back of a post's flange, on both sides of its web, as high as a face comes near it."""
    q, n = random.Random(seed + round(x * 10)), max(2, round((y1 - y0) / 0.055))
    turn = w.to_3x3()
    for s in (-1, 1):
        fit.laid(p, mat, [w @ Vector((x + s * 0.013, y0 + (y1 - y0) * k / n, -0.024)) for k in range(n + 1)], turn @ Vector((0, 0, -1)), turn @ Vector((s, 0, 0)), 0.0095, q)


def wired(p, w, x, y0, y1, s, ends=None, r=(0.0085, 0.0060)):
    """Two leads in steel tube down one side (s) of a post's web, just behind its flange, a saddle over the pair at every half metre: from the girder
    down through the deck, or to a socket at `ends` where the watch plugged its hand lamps in."""
    foot, z = y0 if ends is None else ends + 0.075, (-0.050, -0.073)
    for a, v in zip(r, z):
        p.tube("steel", w @ Vector((x + s * (0.013 + r[0] + 0.002), foot, v)), w @ Vector((x + s * (0.013 + r[0] + 0.002), y1, v)), a, 8)
    n = max(1, round((y1 - foot) / 0.52))
    for k in range(n):
        y = foot + 0.10 + (y1 - foot - 0.16) * k / max(1, n - 1)
        p.box("steel", w @ at(x + s * (0.013 + r[0] * 2 + 0.0030), y, -0.0605), (0.0022, 0.020, 0.052), 0.0008)
        p.box("steel", w @ at(x + s * 0.0145, y, -0.095), (0.0024, 0.020, 0.030), 0.0008)
        p.lathe("steel", w @ at(x + s * 0.0157, y, -0.098, 0, 0, -90 * s), [(0.0070, 0), (0.0070, 0.0042), (0, 0.0050)], 6)
    collars = [y1] if ends is not None else [y0, y1]
    for y in collars:
        t = 1 if y == y0 else -1
        p.box("rubber", w @ at(x + s * 0.0245, y + t * 0.006, -0.061), (0.030, 0.012, 0.058), 0.004)
    if ends is not None:
        c = w @ at(x + s * 0.013, ends, -0.063, 90 * s)
        shell(p, "cast_dark", c @ at(0, 0, 0), (0.078, 0.150, 0.046), 0.010, 0.004)
        p.lathe("steel", c @ at(0, -0.022, 0.046, 0, FACE), [(0.026, 0), (0.026, 0.010), (0.021, 0.012), (0.021, 0.004), (0, 0.004)], 14)
        p.box("rubber", c @ at(0, 0.044, 0.047), (0.030, 0.012, 0.004), 0.001)
        for u, v in ((-0.030, 0.064), (0.030, 0.064), (-0.030, -0.064), (0.030, -0.064)):
            p.lathe("steel", c @ at(u, v, 0.046, 0, FACE), [(0.0045, 0), (0.0040, 0.002), (0, 0.002)], 6)


def ripped(p, foot, way, flat, long, seed, mat="mill_yellow"):
    """The end of the hand bar where it was torn across: a hollow bar of thin sheet, wrung flat before it gave. It opens like a beak: one lip runs on
    and curls, the other stops short, each with teeth, and the paint has flaked back to bare steel behind the tear."""
    foot, way = Vector(foot), Vector(way).normalized()
    flat = (Vector(flat) - way * Vector(flat).dot(way)).normalized()
    over, q = flat.cross(way), random.Random(seed)
    m, thin = 9, 0.0024
    teeth = [[q.uniform(-0.5, 0.5) for _ in range(m)] for _ in range(2)]

    def lip(t, s):
        """One side of the bar, a thin sheet bent over from edge to edge, at `t` of the way out."""
        e, sides = t * t * (3 - 2 * t), ([], [])
        wide, high, run_ = 0.028 + 0.007 * e, 0.019 * (1 - 0.74 * e), long * (1.0 if s > 0 else 0.62)
        for k in range(m):
            u = 1 - 2 * k / (m - 1)
            along = run_ * t + (0.024 * teeth[s > 0][k] + 0.012 * math.sin(k * 1.9 + seed) * u) * t ** 4
            curl = (0.044 if s > 0 else -0.016) * max(0.0, t - 0.45) ** 1.6 + s * 0.004 * e
            for side_, off in zip(sides, (0.0, thin)):
                side_.append(foot + way * along + flat * (wide - off) * u + over * (s * (high * (1 - abs(u) ** 3.2) ** 0.5 - off) + curl))
        return sides[0] + sides[1][::-1]
    for s in (-1, 1):
        cut = 0.55 if s > 0 else 0.62
        skin(p, mat, [lip(t, s) for t in (0.0, 0.2, 0.4, cut)], ends=False)
        skin(p, "edge", [lip(t, s) for t in (cut, 0.72, 0.86, 0.95, 1.0)])
    p.box("shadow", Matrix.Translation(foot + way * 0.004) @ Matrix((flat, over, way)).transposed().to_4x4(), (0.050, 0.032, 0.002), 0)


def wrung(p, line, r=0.0105, seed=1):
    """How a solid-drawn tube ends that was pulled apart: it narrows, goes flat, and has a ragged lip, bright where it parted."""
    a, b, q = Vector(line[-2]), Vector(line[-1]), random.Random(seed)
    way = (b - a).normalized()
    side = way.cross(Vector((0.3, 1, 0.2))).normalized()
    over, turn = side.cross(way), [q.uniform(-0.008, 0.010) for _ in range(10)]
    rings = []
    for t, wide, high in ((0.0, 1.0, 1.0), (0.018, 1.06, 0.92), (0.038, 1.28, 0.55), (0.055, 1.42, 0.24), (0.066, 1.36, 0.14)):
        rings.append([b + way * (t + turn[k] * (t > 0.06)) + (side * math.cos(k * math.tau / 10) * wide + over * math.sin(k * math.tau / 10) * high) * r + over * t * t * 2.2 for k in range(10)])
    skin(p, "steel", rings[:4], ends=False)
    skin(p, "edge", rings[3:])


def courses(p, a, b, z):
    for y in (0.36, 0.71):
        p.tube("steel", (a, y, z), (b, y, z), 0.0105, 9)


def toe(p, a, b, z):
    """What stops a dropped spanner: a strip on edge along the deck, its top turned over."""
    line = [(0.0, 0.0), (0.006, 0.0), (0.006, 0.112), (0.018, 0.115), (0.018, 0.121), (0.002, 0.121), (0.0, 0.117)]
    skin(p, "mill_frame", [[Vector((x, y, z + 0.052 + u)) for u, y in line] for x in (a, b)])


def rail(p, a, b, z):
    """A length of rail as a yard would build one now. Real sizes: see the card."""
    n = max(1, round((b - a) / POST))
    z += 0.07
    for k in range(n):
        post(p, a + (b - a) * (k + 0.5) / n, z)
    hand_bar(p, [(a + 0.002, RAIL, z), (b - 0.002, RAIL, z)])
    courses(p, a, b, z)
    toe(p, a + 0.002, b - 0.002, z)
    # A sleeve where one length was slid into the next.
    loft(p, "steel", at(a, RAIL, z, 90), [(0.064, 0.046, 0.019, 0.0), (0.064, 0.046, 0.019, 0.055)], n=3)
    nut(p, at(a + 0.028, RAIL - 0.023, z, 0, 180), 0.005)


def railings():
    for name, half in (("Railing", 2.0), ("RailingStub", 0.42)):
        p = Raw(name)
        rail(p, -half, half, 0.0)
        p.done()


def torn():
    """Four metres of it where something heavy went through, a long time ago. The way past is open. What is left of the line that somebody
    strung across the gap hangs from the last good post."""
    p, z = Raw("RailingTorn"), 0.07
    for x in (-1.72, 1.46):
        post(p, x, z)
    for x, over in ((-1.30, 16), (1.90, 0)):
        post(p, x, z, RAIL, over)
    hand_bar(p, [(-2.0, RAIL, z), (-1.72, RAIL, z), *curve([(-1.5, RAIL, z), (-1.30, 1.045, z + 0.28), (-1.12, 0.98, z + 0.44), (-0.92, 0.80, z + 0.62), (-0.82, 0.52, z + 0.68)], 0.06)])
    ripped(p, (-0.82, 0.52, z + 0.68), (0.03, -1, 0.02), (0.6, 0, -0.8), 0.13, 5)
    # Thin sheet does not sweep up like a horn: it kinks, just past the post that held.
    hand_bar(p, [(1.08, 1.165, z + 0.185), (1.20, 1.125, z + 0.110), *curve([(1.29, 1.095, z + 0.050), (1.345, RAIL + 0.004, z + 0.012), (1.42, RAIL, z)], 0.03), (2.0, RAIL, z)])
    ripped(p, (1.08, 1.165, z + 0.185), (-0.12, 0.030, 0.085), (0.55, 0.0, 0.80), 0.15, 2)
    for y, pull in ((0.36, 0.0), (0.71, 0.07)):  # the courses parted, and sprang
        gone = [(-2.0, y, z), (-1.72, y, z), *curve([(-1.45, y, z + 0.06), (-1.28, y - 0.01, z + 0.15 + pull * 3), (-1.05, y - 0.05, z + 0.32), (-0.86, y - 0.20 - pull, z + 0.40), (-0.80, y - 0.42, z + 0.36)], 0.07)]
        left = [*curve([(1.05 - pull * 2, y + 0.20, z + 0.22), (1.16, y + 0.05, z + 0.12), (1.30, y, z + 0.02), (1.46, y, z)], 0.07), (2.0, y, z)]
        for line, seed in ((gone, 3), (left[::-1], 8)):
            p.pipe("steel", line, 0.0105, 0.05, 8)
            wrung(p, line, seed=seed + round(y * 10))
    toe(p, -2.0, -1.38, z)
    toe(p, 1.36, 1.998, z)
    line = [(0.0, 0.0), (0.006, 0.0), (0.006, 0.112), (0.018, 0.115), (0.018, 0.121), (0.0, 0.119)]
    bent = curve([(-1.38, 0, z + 0.052), (-1.16, -0.01, z + 0.09), (-0.98, -0.05, z + 0.21), (-0.90, -0.12, z + 0.35)], 0.06)
    skin(p, "mill_frame", [[c + Vector((u * 0.5 - y * 0.10 * k / len(bent), y, u + y * 0.5 * k / len(bent))) for u, y in line] for k, c in enumerate(bent)])
    for x in (-0.36, 0.64):  # where the posts between were torn off: their plates, and a stump
        p.box("mill_frame", at(x, 0.006, z, 4), (0.13, 0.012, 0.12), 0.002)
        for s in (-1, 1):
            nut(p, at(x + s * 0.046, 0.012, z, 40), 0.010)
        pierced(p, "mill_frame", at(x, 0.012, z, 90, 0, 0) @ at(0, 0, 0.012), [(-0.050, 0), (0.050, 0), (0.049, 0.05), (0.02, 0.09), (0.006, 0.055), (-0.018, 0.12), (-0.047, 0.07)], [], 0.008, 0.001)
    # The line: three turns and a hitch round the good post, and the end that parted.
    for k in range(3):
        p.lathe("rope", at(1.46, 0.90 + k * 0.012, z), [(0.034 + 0.006 * math.cos(j * math.tau / 6), 0.006 * math.sin(j * math.tau / 6)) for j in range(7)], 11)
    q = [(1.425, 0.91, z + 0.01), (1.38, 0.82, z + 0.05), (1.36, 0.55, z + 0.07), (1.35, 0.25, z + 0.06), (1.30, 0.04, z + 0.10), (1.16, 0.010, z + 0.16), (1.02, 0.009, z + 0.10), (0.94, 0.008, z + 0.13)]
    p.pipe("rope", curve(q, 0.05), 0.0055, 0, 7)
    # And one round the post on the other side, cut short.
    p.pipe("rope", curve([(-1.75, 0.93, z + 0.03), (-1.70, 0.92, z + 0.045), (-1.66, 0.86, z + 0.05), (-1.665, 0.62, z + 0.045), (-1.64, 0.50, z + 0.05)], 0.05), 0.0055, 0, 7)
    return p.done()


def platform():
    """A landing, 8 by 5: plate on joists, a channel round it, and two tapered arms back to the bulkhead."""
    p = Raw("Platform")
    deck(p, 8.0, 5.0, [-4.0, -2.34, 0.10, 2.34, 4.0], [-2.5, -0.62, 1.02, 2.5], -2.5)
    for s in (-1, 1):
        channel(p, (-4, -0.135, s * 2.50), (4, -0.135, s * 2.50), 0.25, 0.08, 1 if s > 0 else -1)
    for x in (-3.94, -2.9, -1.6, -0.55, 0.55, 1.6, 2.9, 3.94):
        beam(p, (x, -0.022, -2.44), (x, -0.022, 2.44), 0.16, 0.08)
    for z in (-1.5, 0.1, 1.7):
        beam(p, (-4, -0.182, z), (4, -0.182, z), 0.14, 0.09)
    for x in (-2.34, 2.34):
        arm(p, x, 2.42, -2.80, 0.16, 1.15, top=-0.182)
    return p.done()


def walk(p):
    """What the wall walks and the bridges share: four metres of deck 1.6 wide, and a rail on the far side. z 0 is the near one."""
    deck(p, 4.0, 1.62, [-2.0, -0.35, 2.0], [0.0, 1.62], 0.0)
    channel(p, (-2, -0.135, -0.002), (2, -0.135, -0.002), 0.25, 0.08, -1)
    channel(p, (-2, -0.135, 1.622), (2, -0.135, 1.622), 0.25, 0.08, 1)
    for x in (-1.9, -0.667, 0.667, 1.9):
        beam(p, (x, -0.022, 0.02), (x, -0.022, 1.60), 0.14, 0.07)


def catwalk():
    p = Raw("Catwalk")
    walk(p)
    rail(p, -2, 2, 1.50)
    arm(p, 0, 1.55, -1.52, 0.10, 0.46, top=-0.162, wide=0.13)
    return p.done()


def bridge():
    p = Raw("Bridge")
    walk(p)
    rail(p, -2, 2, 1.50)
    return p.done()


STEPS, RISE, GOING = 36, 8.0 / 37, 8.0 / 36


def stairs():
    """Down eight metres in two flights would be kind. This is a ship: one flight, 45 degrees. Treads folded out of plate, each with its
    riser, so that no dust falls through on whoever is below."""
    p = Raw("Stairs")
    for k in range(STEPS):
        y, z = -(k + 1) * RISE, 0.10 + k * GOING
        back, front, t = z - 0.015, z + 0.255, 0.007
        line = [(back, y), (front - 0.006, y), (front, y - 0.006), (front, y - 0.036), (front - t, y - 0.036), (front - t, y - t - 0.004), (back + t, y - t), (back + t, y - t)]
        if k:  # up to the underside of the one above
            line = [(back, y + RISE - 0.010)] + line[1:-1] + [(back - t, y - t), (back - t, y + RISE - 0.010)]
            line.insert(1, (back, y))
        skin(p, "mill_deck", [[Vector((x, b, a)) for a, b in line] for x in (-1.075, 1.075)])
        # A strip along the lip, for boots to wear out instead of the tread; painted where the flight begins and ends.
        skin(p, "mill_yellow" if k in (0, 1, STEPS - 2, STEPS - 1) else "steel", [[Vector((x, y + b, front + a)) for a, b in ((-0.046, 0.0), (-0.046, 0.003), (-0.004, 0.003), (0.0035, -0.003), (0.0035, -0.030), (0.0, -0.030), (0.0, -0.002))] for x in (-1.03, 1.03)])
        if k % 2:
            for s in (-1, 1):
                nut(p, at(s * 1.0815, y - 0.055, z + 0.10, 0, 0, -90 * s), 0.009)
    for s in (-1, 1):
        x = s * 1.085
        channel(p, (x, -0.13, -0.02), (x, -8.10, 7.95), 0.30, 0.085, s, 0.011)
        p.box("mill_frame", at(x + s * 0.03, -7.990, 8.04), (0.20, 0.020, 0.36), 0.004)  # its foot, bolted to the deck
        for a in (-0.11, 0.12):
            nut(p, at(x + s * 0.09, -7.980, 8.04 + a), 0.014)
        pierced(p, "mill_frame", at(x + s * 0.012, 0, 0, 90), [(0.08, -0.32), (0.08, -0.03), (-0.16, -0.03), (-0.30, -0.18), (-0.10, -0.40)], [], 0.016, 0.003)
        for k in range(7):  # posts bolted flat to its outside, plumb, though the stair is not
            z = 0.12 + k * 1.27
            pierced(p, "mill_frame", at(x + s * 0.020, -z, z, 90), [(-0.045, -0.20), (0.045, -0.20), (0.040, 0.10), (0.018, 0.90), (-0.018, 0.90), (-0.040, 0.10)], [], 0.012, 0.002)
            for b in (-0.12, -0.02):
                nut(p, at(x + s * 0.026, -z + b, z, 0, 0, -90 * s), 0.011)
            p.lathe("steel", aim((x + s * 0.020, 0.52 - z, z), (x + s * 0.020, 0.51 - z, z + 0.01)), [(0.018, -0.02), (0.018, 0.02)], 9)
        u = x + s * 0.020
        hand_bar(p, [*curve([(u, 0.70, -0.13), (u, 0.90, -0.10), (u, 0.955, 0.02), (u, 0.80, 0.16)], 0.05), (u, 0.4, 0.56), (u, -3.0, 3.96), (u, -6.82, 7.78), *curve([(u, -6.92, 7.88), (u, -7.06, 7.99), (u, -7.20, 8.02), (u, -7.34, 7.98)], 0.05)])
        p.tube("steel", (u, 0.42, 0.10), (u, -7.24, 7.76), 0.0105, 9)
    return p.done()


# --- what stands in it ---------------------------------------------------------------------------

def door():
    """A person's door that holds air: a plate stood in off the wall, eight clamps round its rim, and one lever that throws them all through
    the rods between. Behind the small thick pane the crew's lamps still burn. The same one stands in other walls, where its nought is less
    far from the plate."""
    p = Raw("Door")
    seat = at(0, 1.30, -0.30)
    pierced(p, "mill_frame", seat, rounded(1.72, 2.80, 0.12, 4), [[(x, y - 0.17) for x, y in rounded(1.16, 2.24, 0.16, 5)]], 0.022, 0.004)
    loft(p, "mill_frame", at(0, 1.30, -0.73), [(1.68, 2.76, 0.11, 0.0), (1.68, 2.76, 0.11, 0.42)], ends=False, n=4)  # let into the wall this deep
    for x in (-0.80, 0.80):
        for y in (-0.05, 0.62, 1.30, 1.98, 2.62):
            nut(p, at(x, y, -0.289, 0, FACE), 0.012)
    # The frame the plate shuts on, welded through; the black seal; and the plate, pressed so that it does not drum.
    bezel(p, "steel", at(0, 1.13, -0.30), (1.186, 2.266, 0.173), (1.146, 2.226, 0.153), 0.085, 0.004, n=5)
    loft(p, "rubber", at(0, 1.13, -0.222), [(1.225, 2.305, 0.19, 0.0), (1.235, 2.315, 0.195, 0.008), (1.225, 2.305, 0.19, 0.016)], ends=False, n=5)  # a ring: a slab of it would stand behind the window
    pane = [(x - 0.0, y + 0.60) for x, y in rounded(0.25, 0.36, 0.07, 5)]
    pierced(p, "shadow", at(0, 1.13, -0.28), rounded(1.12, 2.20, 0.02, 2), [[(x, y + 0.60) for x, y in rounded(0.29, 0.40, 0.07, 3)]], 0.018, 0)  # nothing is seen past the plate but through its window
    pierced(p, "mill_pale", at(0, 1.13, -0.200), rounded(1.27, 2.35, 0.20, 5), [pane], 0.016, 0.004)
    for y, h in ((-0.78, 0.46), (-0.08, 0.62)):
        loft(p, "mill_pale", at(0, 1.13 + y, -0.193), [(0.92, h, 0.09, 0.0), (0.86, h - 0.06, 0.07, 0.013), (0.84, h - 0.08, 0.06, 0.014)], n=4)
    bezel(p, "steel", at(0, 1.73, -0.194), (0.345, 0.455, 0.105), (0.25, 0.36, 0.07), 0.026, 0.005, n=5)
    for k in range(10):
        a = (k + 0.5) * math.tau / 10
        p.lathe("steel", at(0.148 * max(-1, min(1, math.cos(a) * 1.3)), 1.73 + 0.203 * max(-1, min(1, math.sin(a) * 1.15)), -0.169, 0, FACE), [(0.008, 0), (0.007, 0.004), (0, 0.004)], 6)
    # The pane, and what stands behind it: a lamp far down the passage, the edge of the next door, a rail, and somebody's coat.
    p.box("crew_glass", at(0, 1.73, -0.198), (0.262, 0.372, 0.004), 0)
    # All of it as far behind the pane as the wall allows, so that it moves as one goes by.
    p.box("window", at(0.03, 1.74, -0.680), (0.34, 0.45, 0.004), 0)
    p.box("cast_dark", at(0, 1.73, -0.690), (1.50, 1.60, 0.006), 0)
    for s in (-1, 1):
        p.box("cast_dark", at(0.03 + s * 0.185, 1.74, -0.655), (0.030, 0.51, 0.050), 0.004)
        p.box("cast_dark", at(0.03, 1.74 + s * 0.240, -0.655), (0.40, 0.030, 0.050), 0.004)
    p.box("cast_dark", at(0.12, 1.74, -0.640), (0.030, 0.45, 0.030), 0.003)
    p.tube("cast_dark", (-0.60, 1.640, -0.520), (0.60, 1.640, -0.520), 0.013, 8)
    pierced(p, "shadow", at(-0.050, 1.735, -0.470), [(-0.030, -0.110), (0.026, -0.104), (0.034, -0.02), (0.030, 0.052), (0.010, 0.082), (-0.012, 0.080), (-0.034, 0.045), (-0.038, -0.03)], [], 0.004, 0)
    for s in (-1, 1):  # the thick rim of the plate, seen through it
        p.box("cast_dark", at(s * 0.133, 1.73, -0.228), (0.006, 0.38, 0.050), 0)
        p.box("cast_dark", at(0, 1.73 + s * 0.187, -0.228), (0.27, 0.006, 0.050), 0)
    # Clamps: a boss on the frame and a wedge that comes over the plate's rim; and the rods that turn them, down the lever's side.
    spots = [(s * 0.70, y) for s in (-1, 1) for y in (0.28, 0.90, 1.52, 2.10)]
    for x, y in spots:
        s = 1 if x > 0 else -1
        p.lathe("mill_frame", at(x, y, -0.289, 0, FACE), [(0.036, 0), (0.036, 0.085), (0.030, 0.092), (0.016, 0.092), (0.016, 0.112), (0, 0.112)], 11)
        loft(p, "steel", at(x + s * 0.024, y, -0.182, -90 * s), [(0.026, 0.056, 0.008, 0.0), (0.026, 0.056, 0.008, 0.055), (0.018, 0.040, 0.006, 0.142)], n=2)
    for x in (-0.745, 0.745):
        p.tube("steel", (x, 0.24, -0.215), (x, 2.14, -0.215), 0.010, 8)
        for y in (0.28, 0.90, 1.52, 2.10):
            p.box("steel", at(x * 0.982, y, -0.206), (0.060, 0.026, 0.010), 0.002)
    lever = at(0.70, 1.12, -0.17)
    p.lathe("mill_frame", lever @ at(0, 0, -0.12, 0, FACE), [(0.055, 0), (0.055, 0.10), (0.046, 0.115), (0, 0.115)], 18)
    loft(p, "steel", lever @ at(0, 0.02, 0.012, 0, FACE, 0) @ at(0, 0, -0.02), [(0.042, 0.022, 0.008, 0.0), (0.036, 0.020, 0.008, 0.10), (0.030, 0.020, 0.008, 0.40), (0.036, 0.026, 0.010, 0.43), (0.036, 0.026, 0.010, 0.56), (0.024, 0.016, 0.007, 0.575)], n=3)
    for y in (0.46, 1.80):  # hinges, on the other side
        p.lathe("steel", at(-0.655, y, -0.176), [(0, -0.09), (0.019, -0.09), (0.019, 0.09), (0, 0.09)], 11)
        pierced(p, "mill_frame", at(-0.56, y, -0.185), [(-0.09, -0.06), (0.10, -0.035), (0.24, -0.018), (0.24, 0.018), (0.10, 0.035), (-0.09, 0.06)], [], 0.014, 0.003)
        for x in (-0.50, -0.36):
            nut(p, at(x, y, -0.178, 0, FACE), 0.008)
    # A sill the height of a knuckle, for carts and droids come this way; its top trodden bright.
    loft(p, "steel", at(-0.65, 0.022, -0.07, 90), [(0.46, 0.044, 0.010, 0.0), (0.46, 0.044, 0.010, 1.30)], n=2)
    # Its lamp, on a cell of its own, in a cage a thrown boot would not break.
    lamp = at(0, 2.545, -0.289)
    loft(p, "mill_frame", lamp, [(0.46, 0.13, 0.03, 0.0), (0.46, 0.13, 0.03, 0.030), (0.42, 0.10, 0.03, 0.045)], n=3)
    loft(p, "lamp", lamp @ at(0, 0, 0.040), [(0.36, 0.058, 0.028, 0.0), (0.36, 0.058, 0.028, 0.030), (0.33, 0.036, 0.017, 0.045)], n=4)
    for x in (-0.13, 0.0, 0.13):
        p.pipe("steel", [lamp @ Vector(q) for q in ((x, -0.056, 0.030), (x, -0.046, 0.105), (x, 0.046, 0.105), (x, 0.056, 0.030))], 0.0045, 0.025, 6)
    p.tube("steel", lamp @ Vector((-0.20, 0, 0.107)), lamp @ Vector((0.20, 0, 0.107)), 0.0045, 6)
    return p.done()


def walk_lamp():
    """A metre twenty of light under the edge of the side walk, off the hall's own board. `at` is the underside of the walk's frame."""
    p = Raw("WalkLamp")
    fit.hung_lamp(p, at(0, -0.045, 0), 1.2)
    p.pipe("cable", [(0.55, -0.062, 0), (0.66, -0.055, 0), (0.70, -0.020, 0.0), (0.70, 0.0, 0.0)], 0.009, 0.05, 8)
    return p.done()


def lamp_arm():
    """Two metres eighty of light held out over the head of the stair on a pair of thin arms from the girder, 1.8 behind it, and its cable."""
    p = Raw("LampArm")
    w = at(0, 0.115, 0)
    loft(p, "alu", w @ at(-1.5, -0.045, 0, 90), [(0.13, 0.055, 0.012, 0.0), (0.17, 0.085, 0.018, 0.03), (0.17, 0.085, 0.018, 2.97), (0.13, 0.055, 0.012, 3.0)], n=3)
    p.box("strip", w @ at(0, -0.0925, 0), (2.80, 0.012, 0.112), 0.003)
    for s in (-1, 1):
        p.box("alu", w @ at(0, -0.092, s * 0.070), (2.86, 0.034, 0.005), 0.001)
        p.tube("steel", w @ Vector((-1.42, -0.132, s * 0.030)), w @ Vector((1.42, -0.132, s * 0.030)), 0.0038, 6)
    for k in range(8):
        x = -1.40 + k * 0.40
        p.pipe("steel", [w @ Vector(q) for q in ((x, -0.07, -0.086), (x, -0.128, -0.062), (x, -0.128, 0.062), (x, -0.07, 0.086))], 0.0038, 0.02, 6)
    for x in (-1.0, 1.0):
        p.box("mill_frame", at(x, 0.30, -1.788), (0.15, 0.52, 0.016), 0.003)
        for y in (0.09, 0.51):
            for s in (-1, 1):
                nut(p, at(x + s * 0.050, y, -1.780, 0, FACE), 0.011)
        # The arm itself, a square tube; and the stay over it that takes the weight.
        skin(p, "mill_frame", [[Vector((x + a, b + 0.150, z)) for a, b in rounded(0.05, 0.05, 0.008, 2)] for z in (-1.785, 0.09)])
        p.tube("steel", (x, 0.50, -1.775), (x, 0.185, -0.12), 0.0095, 9)
        for q in ((x, 0.50, -1.765), (x, 0.185, -0.12)):
            pierced(p, "steel", at(*q, 90), rounded(0.06, 0.06, 0.02, 3), [], 0.024, 0.003)
        p.box("steel", at(x, 0.130, 0), (0.09, 0.010, 0.20), 0.002)
    q = curve([(1.03, 0.36, -1.78), (1.045, 0.27, -1.70), (1.036, 0.186, -1.50), (1.034, 0.180, -0.9), (1.036, 0.182, -0.2), (1.02, 0.170, -0.03), (0.95, 0.13, 0.0)], 0.10)
    p.pipe("cable", q, 0.0075, 0, 8)
    for z in (-1.35, -0.75, -0.28):
        p.box("strap", at(x + 0.004, 0.152, z), (0.064, 0.066, 0.014), 0.002)
    return p.done()


def panel():
    """The switch on the wall, and on a dozen machines: a flat steel case with a door let into it, and in the door a sunk screen, the well a fuse
    goes in, the plate its lever stands on, and two sockets. Where those five are is the game's business (MillMap), and has not moved."""
    p = Raw("Panel")
    c = at(0, 1.05, 0)
    pierced(p, "mill_frame", c @ at(0, 0, 0.004), rounded(0.86, 1.38, 0.02, 3), [], 0.008, 0.002)
    for x in (-0.405, 0.405):
        for y in (-0.62, 0.0, 0.62):
            nut(p, c @ at(x, y, 0.008, 0, FACE), 0.008)
    loft(p, "skin_pale", c, [(0.76, 1.27, 0.018, 0.008), (0.76, 1.27, 0.018, 0.146)], n=3)
    bezel(p, "skin_pale", c @ at(0, 0, 0.144), (0.76, 1.27, 0.018), (0.722, 1.232, 0.008), 0.056, 0.004, n=3)
    well, glass = [(x - 0.17, y - 0.03) for x, y in rounded(0.21, 0.41, 0.012, 3)], [(x, y + 0.37) for x, y in rounded(0.500, 0.235, 0.010, 3)]
    pierced(p, "skin_pale", c @ at(0, 0, 0.186), rounded(0.712, 1.222, 0.010, 3), [well, glass], 0.018, 0.003)
    for y in (-0.44, 0.0, 0.44):
        p.lathe("steel", c @ at(-0.363, y, 0.196), [(0, -0.040), (0.008, -0.040), (0.008, 0.040), (0, 0.040)], 9)
    for y in (0.165, -0.535):
        w = c @ at(0.325, y, 0.195)
        p.lathe("steel", w @ at(pitch=FACE), [(0.016, 0), (0.016, 0.003), (0.012, 0.005), (0, 0.005)], 11)
        p.box("shadow", w @ at(0, 0, 0.0052, 0, 0, 12), (0.004, 0.018, 0.0008), 0)
    # The screen, a finger deep in the door under a folded lid that keeps the hall's lamps off it.
    p.box("shadow", at(0, 1.42, 0.200), (0.510, 0.245, 0.010), 0)
    bezel(p, "cast_dark", at(0, 1.42, 0.194), (0.530, 0.265, 0.014), (0.492, 0.227, 0.006), 0.034, 0.004, n=3)
    p.box("screen", at(0, 1.42, 0.217), (0.494, 0.229, 0.004), 0)
    lid = [(0.0, 0.0), (0.004, 0.010), (0.072, -0.004), (0.074, -0.016), (0.071, -0.017), (0.069, -0.008), (0.006, 0.005), (0.003, -0.004)]
    skin(p, "cast_dark", [[Vector((x, 1.562 + b, 0.195 + a)) for a, b in lid] for x in (-0.285, 0.285)])
    # The well. Its back is pale and has the outline of a fuse painted on it, as a tool board has of its tools: an empty one says that something is gone from
    # it, and not that something burnt. Two clips of spring bronze take the fuse by its caps, at FUSE_Z out of the wall (MillMap's "slot").
    p.box("shadow", at(WELL[0], WELL[1], 0.146), (0.23, 0.43, 0.006), 0)
    p.slab("skin_pale", at(WELL[0], WELL[1], 0.1508), rounded(0.212, 0.412, 0.008, 2), 0.0036, 0.0008)
    half = [(0.0330, 0.182), (0.0330, 0.163), (0.0470, 0.160), (0.0525, 0.154), (0.0525, 0.076), (0.0490, 0.070)]
    edge = half + [(x, -y) for x, y in half[::-1]]
    p.slab("cast_dark", at(WELL[0], WELL[1], 0.1529), edge[::-1] + [(-x, y) for x, y in edge], 0.0006, 0)
    bezel(p, "steel", at(WELL[0], WELL[1], 0.194), (0.246, 0.446, 0.018), (0.206, 0.406, 0.010), 0.012, 0.003, n=3)
    up_, r, t = FUSE_Z - 0.215, 0.0492, 0.0030
    bow = [math.radians(a) for a in range(-52, 47, 7)]
    for y in (-0.118, 0.118):
        for s in (-1, 1):
            inner = [(0.0200, -0.0600), (r * math.cos(bow[0]) - 0.0015, -0.0300)] + [(r * math.cos(a), up_ + r * math.sin(a)) for a in bow]
            a = inner[-1]
            inner += [(a[0] + 0.0045, a[1] + 0.0080), (a[0] + 0.0130, a[1] + 0.0160)]
            outer = []
            for k, q in enumerate(inner):
                d = Vector(inner[min(k + 1, len(inner) - 1)]) - Vector(inner[max(k - 1, 0)])
                d.normalize()
                outer.append((q[0] + d.y * t, q[1] - d.x * t))
            leaf = [(s * x, z) for x, z in outer + inner[::-1]]
            p.slab("bronze", at(WELL[0], WELL[1] + y, 0.215, 0, FACE), leaf[::s], 0.030, 0.0008)
        p.box("bronze", at(WELL[0], WELL[1] + y, 0.1575), (0.056, 0.034, 0.010), 0.002)
        nut(p, at(WELL[0], WELL[1] + y, 0.1625, 0, FACE), 0.007)
    # The lever's plate, yellow because a hand goes there, on a dark block. The slot goes through both, with a plate of steel round it for what rubs, and
    # in it one can see the jaws the lever's blade closes on. A bar in rubber at each end is what it comes to rest against.
    slot = [(x + 0.015, y) for x, y in rounded(0.064, 0.330, 0.030, 5)]
    pierced(p, "cast_dark", at(0.165, 1.02, 0.216), rounded(0.250, 0.430, 0.014, 3), [slot], 0.044, 0.003)
    p.box("shadow", at(0.18, 1.02, 0.1955), (0.070, 0.336, 0.002), 0)
    pierced(p, "mill_yellow", at(0.165, 1.02, 0.2425), rounded(0.236, 0.416, 0.010, 3), [slot], 0.005, 0.001)
    pierced(p, "steel", at(0.18, 1.02, 0.2465), rounded(0.092, 0.372, 0.012, 3), [rounded(0.060, 0.326, 0.0285, 5)], 0.003, 0.0006)
    for t in (-1, 1):
        for s in (-1, 1):
            p.box("bronze", at(0.18 + s * 0.0088, 1.02 + t * 0.042, 0.211), (0.0055, 0.036, 0.030), 0.001)
            p.box("steel", at(0.18 + s * 0.040, 1.02 + t * 0.066, 0.2745), (0.005, 0.030, 0.053), 0.001)
            p.box("steel", at(0.18 + s * 0.0510, 1.02 + t * 0.066, 0.2495), (0.022, 0.030, 0.003), 0.0005)
            p.lathe("steel", at(0.18 + s * 0.0540, 1.02 + t * 0.066, 0.251, 0, FACE), [(0.0058, 0), (0.0058, 0.0050), (0.0050, 0.0058), (0, 0.0058)], 6)
            p.lathe("steel", at(0.18 + s * 0.037, 1.02 + t * 0.176, 0.248, 0, FACE), [(0.0045, 0), (0.0040, 0.0022), (0, 0.0022)], 7)
        p.lathe("steel", at(0.18, 1.02 + t * 0.062, 0.290, 0, 0, 90), [(0, -0.047), (0.0055, -0.046), (0.0055, 0.046), (0, 0.047)], 9)
        p.lathe("rubber", at(0.18, 1.02 + t * 0.062, 0.290, 0, 0, 90), [(0.0055, -0.036), (0.0085, -0.036), (0.0085, 0.036), (0.0055, 0.036)], 12)
        mark(p, at(0.0885, 1.02 + t * 0.150, 0.245), "on" if t > 0 else "off", 0.030, lift=0.0008)
    for s in (-1, 1):
        p.slab("cast_dark", at(0.18 + s * 0.044, 1.02, 0.258, 90), [(0.030, -0.052), (0.030, 0.052)][::-1] + [(-0.030 * math.cos(t), 0.034 * math.sin(t)) for t in [math.pi / 2 * (k / 4 - 1) for k in range(9)]], 0.020, 0.003)
        for y in (-0.185, 0.185):
            p.lathe("steel", at(0.165 + s * 0.098, 1.02 + y, 0.245, 0, FACE), [(0.0065, 0), (0.0055, 0.003), (0, 0.003)], 7)
    # Two sockets in one dark casting, slits to breathe by, and what is behind.
    loft(p, "cast_dark", at(0.155, 0.72, 0.194), [(0.400, 0.186, 0.016, 0.0), (0.400, 0.186, 0.016, 0.030), (0.386, 0.172, 0.012, 0.0365)], n=3)
    for x in (0.26, 0.05):
        loft(p, "cast_dark", at(x, 0.72, 0.229), [(0.142, 0.142, 0.050, 0.0), (0.142, 0.142, 0.050, 0.008), (0.136, 0.136, 0.048, 0.011)], n=4)
    for x in range(8):
        p.box("shadow", at(-0.255 + x * 0.022, 0.72, 0.1966), (0.008, 0.120, 0.002), 0)
    mark(p, at(0.215, 0.535, 0.197), "shut", 0.070)
    # Two conduits down into the deck, clipped to a strap.
    for x in (-0.20, 0.20):
        p.lathe("steel", at(x, 0.418, 0.090, 0, 0, 180), [(0, 0), (0.040, 0), (0.040, 0.012), (0.033, 0.016), (0.033, 0.034), (0.024, 0.040)], 11)
        p.tube("mill_pipe", (x, 0.0, 0.090), (x, 0.41, 0.090), 0.0215, 12)
        p.lathe("steel", at(x, 0, 0.090), [(0.056, 0), (0.056, 0.008), (0.031, 0.010), (0.030, 0.026), (0.022, 0.028)], 12)
        p.box("steel", at(x, 0.15, 0.090), (0.052, 0.024, 0.052), 0.004)
    p.box("steel", at(0, 0.15, 0.032), (0.52, 0.040, 0.008), 0.002)
    for x in (-0.20, 0.20):
        p.box("steel", at(x, 0.15, 0.056), (0.034, 0.024, 0.050), 0.002)
    p.box("steel", at(0, 0.27, 0.014), (0.040, 0.28, 0.028), 0.003)
    return p.done()


def seat_lamp():
    """The lamp that says a fuse is wanted: a strip let into the steel round the well, and not a ring in the air before it. Its nought is the fuse's."""
    p = Raw("SeatLamp")
    bezel(p, "seam", at(0, 0, 0.2035 - FUSE_Z), (0.224, 0.424, 0.014), (0.212, 0.412, 0.011), 0.0045, 0.0015, n=3)
    return p.done()


def breather(p, w, there=True):
    """One breathing set on its hook: a bottle in a sling, a hose, and a face to look out of. Or the hook, and nobody knows."""
    p.box("steel", w @ at(0, 0.30, 0.006), (0.12, 0.05, 0.012), 0.003)
    p.pipe("steel", [w @ Vector(q) for q in ((0, 0.30, 0.012), (0, 0.30, 0.11), (0, 0.335, 0.125))], 0.007, 0.02, 7)
    bezel(p, "steel", w @ at(0, -0.24, 0.0), (0.17, 0.05, 0.01), (0.15, 0.03, 0.008), 0.12, 0.003, n=2)
    if not there:
        return
    p.lathe("skin_white", w @ at(0, -0.24, 0.085), [(0, 0.0), (0.050, 0.004), (0.062, 0.025), (0.062, 0.34), (0.050, 0.385), (0.022, 0.41), (0.022, 0.43), (0, 0.43)], 16)
    for y in (-0.12, 0.02):
        p.lathe("strap", w @ at(0, y, 0.085), [(0.0625, -0.014), (0.066, -0.013), (0.066, 0.013), (0.0625, 0.014)], 16)
    p.lathe("steel", w @ at(0, 0.19, 0.085), [(0.026, 0), (0.026, 0.035), (0.016, 0.040), (0, 0.040)], 9)
    face = w @ at(0.035, 0.10, 0.185, 14, 18)
    loft(p, "rubber", face, [(0.10, 0.12, 0.045, -0.055), (0.155, 0.185, 0.07, -0.035), (0.150, 0.180, 0.068, 0.0), (0.135, 0.160, 0.060, 0.016)], n=5)
    loft(p, "screen_dead", face @ at(0, 0.022, 0.014), [(0.120, 0.090, 0.036, 0.0), (0.112, 0.082, 0.033, 0.010)], n=5)
    p.lathe("alu", face @ at(0, -0.056, 0.012, 0, FACE), [(0.026, 0), (0.026, 0.028), (0.020, 0.032), (0, 0.032)], 13)
    flex(p, [face @ Vector((0.0, -0.058, 0.040)), face @ Vector((0.03, -0.12, 0.05)), w @ Vector((0.09, -0.14, 0.16)), w @ Vector((0.085, 0.10, 0.12)), w @ Vector((0.028, 0.215, 0.09))], 0.013, "rubber", True, "alu", 8)
    for s in (-1, 1):  # the straps it hung by
        p.pipe("strap", curve([w @ Vector((0, 0.325, 0.11)), w @ Vector((s * 0.05, 0.26, 0.15)), face @ Vector((s * 0.076, 0.05, -0.02))], 0.04), 0.006, 0, 6)


# --- the bulkhead ----------------------------------------------------------------------------------

def bays(stops, long0, long1):
    return list(zip([long0, *stops], [*stops, long1]))


def bulkhead():
    """Behind the landing, from its deck up to the girder. x across the ship, y from the deck, z from the inner faces of the posts."""
    p = Raw("LandingWall")
    for x in POSTS:
        frame(p, at(), x, HIGH, "mill_frame", 0.18)
        welded(p, at(), x, 0.36, 3.1, seed=3)
        if x in (-13.34, -5.34, 2.67, 10.67):
            wired(p, at(), x, 0.0, HIGH, 1 if x < 0 else -1, 1.30)
    for a, b in bays(POSTS, -19.9, 19.9):
        shut = [d for d in DOORS if a < d < b]
        plating(p, at(), a + 0.02, b - 0.02, 0.0, HIGH, "mill_pale", seams=(2.72,), longs=not shut, fine=1.35, near=(0.0, 3.1))
        if shut:  # what is stiffened round a door is not stiffened through it
            for x0, x1, y0 in ((a, shut[0] - 0.84, 0.0), (shut[0] + 0.84, b, 0.0), (a, b, 2.75)):
                for k in range(1, 6):
                    if k * LONGS > y0 and x1 - x0 > 0.15:
                        p.box("mill_pale", at((x0 + x1) / 2, k * LONGS, -DEEP + 0.055), (x1 - x0, 0.012, 0.11), 0.002)
    # The deck goes on to the plate, so that nothing falls down behind, and turns up against it.
    for a, b in bays(POSTS, -19.9, 19.9):
        p.box("mill_deck", at((a + b) / 2, -0.006, -0.02), (b - a - 0.004, 0.012, 0.66), 0)
        skin(p, "mill_frame", [[Vector((x, u, v)) for u, v in ((0.0, -0.36), (0.0, -0.27), (0.008, -0.27), (0.008, -0.348), (0.10, -0.352), (0.10, -0.36))] for x in (a, b)])
    # Quilts, where the bunks are on the other side. They were tied between the posts and round whatever was there first.
    for k, y, h, seed, tie, fallen in ((2, 2.10, 2.40, 3, 0.36, None), (4, 3.18, 0.72, 8, 0.33, None), (6, 1.98, 2.62, 5, 0.40, ("tr", 0.85)), (8, 2.55, 1.75, 12, 0.34, None),
                                       (9, 1.95, 2.60, 15, 0.38, None), (11, 2.35, 2.10, 21, 0.36, None), (13, 1.90, 2.40, 24, 0.40, ("br", 0.4))):
        a, b = POSTS[k - 1], POSTS[k]
        quilt(p, at(), (a + b) / 2, y, b - a - 0.30, h, seed, tie=tie, fallen=fallen, mat=("quilt_old", "quilt_grey", "quilt_old", "quilt")[seed % 4], fat=FAT, fine=1.45)
    # Two rails across the bay each, that the cell's yoke and the switch panel are bolted to.
    for k, ys, out in ((5, (0.46, 0.86), 0.050), (3, (0.52, 1.58), 0.060)):
        a, b = POSTS[k - 1], POSTS[k]
        for y in ys:
            skin(p, "alu", [[Vector((x, y + v, u)) for u, v in ((0.002, -0.04), (out, -0.04), (out, -0.012), (out - 0.014, -0.012), (out - 0.014, 0.012), (out, 0.012), (out, 0.04), (0.002, 0.04))] for x in (a - 0.06, b + 0.06)])
            for x in (a, b):
                nut(p, at(x - 0.035, y, out - 0.014, 0, FACE), 0.010)
    for k, x in enumerate(POSTS):
        if x:
            mark(p, at(x, 1.86, 0.003), f"{'p' if x < 0 else 's'}{abs(k - 7)}", 0.055, 90)
    return p.done()


def fittings():
    """What the watch had here, and what runs along the wall. Drawn from the middle of the landing's own deck; none of it can be felt."""
    p = Raw("LandingFit")
    w = at(0, 0, WALL)
    # From the cell to both doors' locks, over everything's head; and the hall's own leads beside them.
    y = 3.26
    tray(p, (-16.6, y, WALL + 0.16), (10.4, y, WALL + 0.16), 0.24, 9, 9, [x + 16.6 for x in POSTS[1:12]], out=(0, 0, 1), mat="alu")
    for x, end, n, seed in ((-7.55, [(-7.55, y, 0.76), (-7.56, 2.9, 0.60), (-7.55, 1.6, 0.45), (-7.50, 1.12, 0.44), (-7.30, 0.82, 0.44), (-7.04, 0.65, 0.47), (-6.90, 0.60, 0.62)], 5, 4), (-10.40, [(-10.40, y, 0.76), (-10.42, 2.95, 0.62), (-10.44, 2.2, 0.50), (-10.53, 1.80, 0.635), (-10.53, 1.665, 0.637)], 4, 6),
                            (-11.55, [(-11.55, y, 0.76), (-11.56, 2.8, 0.66), (-11.52, 2.1, 0.66), (-11.54, 1.70, 0.72)], 4, 9), (8.0, [(8.12, y, 0.76), (8.13, 2.9, 0.60), (8.13, 2.3, 0.52), (8.15, 1.25, 0.52)], 4, 2)):
        loom(p, end, n, seed, 0.022, (0.006, 0.011), tie=0.30, sides=6)
    box(p, w @ at(-10.53, 1.55, 0.0), 0.13, 0.24, 0.075, "skin_white", 0, 5, "lamp_green")  # the lock's own box, beside each door
    box(p, w @ at(8.0, 1.14, 0.0), 0.13, 0.24, 0.075, "skin_white", 0, 6, "lamp_dead")
    p.lathe("steel", w @ at(-11.54, 1.690, 0.12), [(0.030, 0), (0.030, 0.012), (0.024, 0.016), (0.024, 0.045), (0, 0.045)], 11)
    mark(p, w @ at(-7.02, 1.55, -DEEP + 0.05), "live", 0.17)
    mark(p, w @ at(-12.45, 2.16, -DEEP + 0.05), "lamps", 0.10)
    mark(p, w @ at(-9.0, 2.16, 0.17), "boots", 0.16, -1.5)
    mark(p, w @ at(9.0, 2.16, 0.17), "stores", 0.13)
    mark(p, w @ at(9.05, 1.52, 0.17), "tape", 0.13, 4)
    # Chilled water and dry air, in a family, along under the tray to the garden's side, and through the plate where they are wanted.
    for k, (r, m, o) in enumerate(((0.030, "lagging", 0.0), (0.021, "mill_pipe", 0.075), (0.013, "copper", 0.125))):
        h = 2.98 - o
        run(p, [(-19.95, h, 0.42), (-17.2, h, 0.42), (-16.9 + o, h, 0.42), (-16.9 + o, 0.62 + o, 0.42), (-16.9 + o, 0.62 + o, 0.20)], r, m, 1.4, [((-16.9 + o, y0, 0.42), (0, 1, 0), (0, 0, -0.17)) for y0 in (1.1, 1.9, 2.6)], sides=12)
        collar(p, (-16.9 + o, 0.62 + o, 0.245), (0, 0, 1), r)
    # Coats: four hooks on a board, and one belt; and the card that says what to do when you come in.
    fit.hooks(p, w @ at(1.34, 1.62, -DEEP + 0.045), 5, 1.15)
    mark(p, w @ at(-0.75, 1.58, -DEEP + 0.047), "watch", 0.34, -0.8)
    mark(p, w @ at(4.0, 0.86, -0.02), "quiet", 0.095, 2)
    mark(p, w @ at(-14.67, 0.47, -DEEP + 0.047), "tally", 0.13)
    for x, z, k, high, turn in ((-10.85, 2.35, 1, 0.95, 20), (-6.0, 2.75, 2, 1.1, -35), (-15.6, 3.1, 2, 0.8, 100)):
        mark(p, up(x, 0.0, z, turn), f"spilt{k}", high)
    # Where a load came down on it once, a new plate was laid over the hole and welded all round.
    p.slab("mill_deck_new", up(-3.10, 0.004, 4.05, 2.5), [(-0.62, -0.40), (0.58, -0.40), (0.62, -0.36), (0.62, 0.40), (-0.55, 0.40), (-0.62, 0.33)], 0.008, 0.002)
    turned = up(-3.10, 0.0, 4.05, 2.5)
    edge_ = [(-0.62, -0.40), (0.62, -0.40), (0.62, 0.40), (-0.62, 0.40)]
    for k, (a, b) in enumerate(zip(edge_, edge_[1:] + edge_[:1])):
        a, b = turned @ Vector((a[0], a[1], 0)), turned @ Vector((b[0], b[1], 0))
        side_ = (b - a).normalized().cross(Vector((0, 1, 0)))
        side_ = side_ if side_.dot((a + b) / 2 - Vector((-3.10, 0.0, 4.05))) > 0 else -side_
        fit.fillet(p, a, b, (0, 1, 0), side_, 0.010, "fr_weld", 0.05, 70 + k)
    # Underfoot: a strip at the head of the stair, and a plate that says what the deck will bear.
    mark(p, up(-14.0, 0.0, 5.55), "edge", 0.11)
    mark(p, up(-12.30, 0.0, 5.30), "load", 0.13)
    return p.done()


def stub(p, w, r=0.016, mat="steel"):
    """The head of a bolt, standing along y."""
    p.lathe(mat, w, [(r, 0), (r, r * 0.8), (0, r * 0.95)], 6)


def roof(x):
    x = abs(x)
    return 19.0 + (20.0 - x) * 11.0 / 8.0 if x > 12 else 30.0 + (12.0 - x) * 2.5 / 12.0


def rib(p, w, x, y0, y1):
    """A post of the bulkhead as it is where nobody comes near: the same web, holes and flange with fewer cuts."""
    q = w @ at(x, y0)
    n = int((y1 - y0 - 1.2) / 0.93)
    cut = [[(-DEEP / 2 - 0.01 + a, 0.9 + k * 0.93 + b) for a, b in rounded(0.15, 0.34, 0.074, 2 if y0 < 1 else 1)] for k in range(n)]
    pierced(p, "mill_frame", q @ at(yaw=-90), [(-DEEP, 0), (0, 0), (0, y1 - y0), (-DEEP, y1 - y0)], cut, 0.026, 0)
    p.box("mill_frame", q @ at(0, (y1 - y0) / 2, -0.012), (0.20, y1 - y0, 0.024), 0.005)


def end_wall():
    """The rest of the bulkhead, over the landing and under it: the same posts, plate and girders, cut coarser, for it is only seen from far off.
    Heights are the hall's. z 0 is 0.2 behind the posts' inner faces."""
    p = Raw("EndWall")
    p.slab("mill_grey", at(0, 0, -0.27), [(-20.3, -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.06, 0)
    w = at(0, 0, 0.20)
    for x in POSTS:
        rib(p, w, x, 0.0, 7.30)
        p.box("mill_frame", w @ at(x, 0.012, -0.15), (0.32, 0.024, 0.42), 0.004)  # its foot, bolted to the floor
        for u in (-0.125, 0.125):
            for v in (0.02, -0.26):
                stub(p, w @ at(x + u, 0.024, v), 0.022)
        rib(p, w, x, 12.25, roof(x) - 0.2)
    for a, b in bays(POSTS, -19.9, 19.9):
        plating(p, w, a + 0.02, b - 0.02, 0.0, 7.35, "mill_pale", seams=(2.72, 5.82), fine=4)
        skin(p, "mill_frame", [[w @ Vector((x, u, v)) for u, v in ((0.0, -0.37), (0.0, -0.25), (0.010, -0.25), (0.010, -0.345), (0.12, -0.350), (0.12, -0.37))] for x in (a, b)])
        top = roof(max(abs(a), abs(b))) - 0.1
        for y0, y1, mat in ((12.2, 16.1, "mill_pale"), (16.1, 21.0, "mill_grey"), (21.0, top, "mill_grey")):
            if min(y1, top) - y0 > 0.4:
                plating(p, w, a + 0.02, b - 0.02, y0, min(y1, top), mat, seams=(13.4, 18.7, 24.2, 27.4), fine=6)
    # Girders, floor to roof: the one under the deck that its arms are bolted to, the one the lamp hangs from, and two that nobody looks at.
    for y, high, deep in ((7.50, 0.42, 0.40), (11.95, 0.60, 0.40), (16.1, 0.44, 0.46), (21.0, 0.40, 0.42), (26.0, 0.40, 0.42)):
        half = 19.9 if y < 19 else 20.0 - (y - 19.0) * 8.0 / 11.0
        web = w @ at(0, y, 0)
        ends = [-half, *(x for x in (-13.0, -4.3, 4.3, 13.0) if abs(x) < half), half]
        for a, b in zip(ends, ends[1:]):
            p.box("mill_frame", web @ at((a + b) / 2, 0, 0.012 if y < 13 else 0.03), (b - a, high, 0.018), 0)
            for s in (-1, 1):
                p.box("mill_frame", web @ at((a + b) / 2, s * high / 2, -deep / 2 + 0.05), (b - a, 0.022, deep), 0)
        for x in (-13.0, -4.3, 4.3, 13.0):  # where one length was joined to the next
            if abs(x) < half and y < 17:
                p.box("mill_frame", web @ at(x, 0, 0.027), (0.42, high - 0.10, 0.012), 0.003)
                for u in (-0.15, -0.06, 0.06, 0.15):
                    for v in (-0.15, 0.15):
                        p.lathe("steel", web @ at(x + u, v * high / 0.6, 0.033, 0, FACE), [(0.020, 0), (0.020, 0.013), (0, 0.016)], 6)
    # The board with the hall's name: five sheets on a frame, their joints on the posts' lines.
    for k in range(5):
        x = (k - 2) * 3.08
        shell(p, "mill_grey", at(x, 14.05, 0.190), (3.07, 3.10, 0.012), 0.015, 0.003)
        for u in (-1.44, 0.0, 1.44):
            for v in (-1.45, 1.45):
                p.lathe("steel", at(x + u, 14.05 + v, 0.196, 0, FACE), [(0.022, 0), (0.022, 0.012), (0, 0.016)], 6)
    for v in (-1.56, 1.56):
        p.box("mill_frame", at(0, 14.05 + v, 0.180), (15.5, 0.05, 0.07), 0.004)
    for x in (-7.73, 7.73):
        p.box("mill_frame", at(x, 14.05, 0.180), (0.05, 3.17, 0.07), 0.004)
    # From the deck above: two drains, and the hall's leads going down into the floor.
    for x, r in ((-12.05, 0.055), (3.9, 0.055)):
        run(p, [(x, 7.6, 0.02), (x, 0.0, 0.02)], r, "mill_pipe", 3.9, [((x, y, 0.02), (0, 1, 0), (0, 0, -0.17)) for y in (1.2, 3.6, 6.0)], sides=12)
        for y, t in ((7.285, -1), (0.0, 1)):  # a plate round it where it goes in
            p.lathe("mill_frame", at(x, y, 0.02), [(r + 0.055, 0), (r + 0.055, t * 0.012), (r + 0.004, t * 0.014), (r, t * 0.045)], 18)
    tray(p, (6.7, 7.2, 0.24), (6.7, 0.3, 0.24), 0.36, 4, 5, [], out=(1, 0, 0))
    return p.done()


def mains_end(p, s):
    """The near end of what runs the length of the hall (sides.py). To port the coolant main stops at a blank; to starboard it comes down from the
    roof here. The smaller pipes beside it go out through the hull on both hands. The hall is at x = 4s."""
    from sides import MAIN, RACK, blank, clad, through
    y, z, r = MAIN
    if s < 0:
        clad(p, -4.0, -3.90)
        p.tube("mill_pipe", (-3.90, y, z), (-3.74, y, z), 0.36, 28)
        blank(p, (-3.74, y, z), (1, 0, 0), 0.36, n=16, sides=28)
    else:
        p.pipe("alu", [(0.0, 19.4, z), (0.0, y, z), (4.0, y, z)], r, 0.74, 34)
        clad(p, 1.0, 4.0)
        for v in (13.4, 14.8, 16.2, 17.0, 18.3):
            p.lathe("steel", at(0, v, z), [(r, -0.013), (r + 0.007, -0.012), (r + 0.007, 0.012), (r, 0.013)], 34)
    for (yy, zz, rr, mat), x in zip(RACK, (2.75, 3.30, 3.62)):
        p.pipe(mat, [(4.0 * s, yy, zz), (x * s, yy, zz), (x * s, yy, -DEEP - 0.02)], rr, rr * 1.8 + 0.02, 18)
        through(p, x * s, yy, rr)


def side(name, s):
    """One bay of the ship's side at the landing's end, from the deck to the shoulder. x along the hall, y the hall's own, z in from the plate's
    posts. s is -1 to port, 1 to starboard; the bulkhead is at x = -4s."""
    p = Raw(name)
    w = at(0, LEVEL)
    p.box("mill_grey", at(0, 13.6, -DEEP - 0.07), (8.0, 11.4, 0.05), 0)
    stops = [-2.0, 0.0, 2.0]
    for x in stops:
        frame(p, w, x, HIGH, "mill_frame", 0.18)
        welded(p, w, x, 0.36, 3.1, seed=5)
        rib(p, at(), x, 12.25, 19.15)
    for a, b in bays(stops, -4.0, 4.0):
        plating(p, w, a + 0.02, b - 0.02, 0.0, HIGH, "mill_pale", seams=(2.72,), fine=1.35, near=(0.0, 3.1))
        plating(p, at(), a + 0.02, b - 0.02, 12.2, 19.2, "mill_grey", seams=(13.4, 16.3), fine=4)
    p.box("mill_deck", w @ at(0, -0.006, -0.02), (8.0, 0.012, 0.66), 0.002)
    for y in (11.95,):
        p.box("mill_frame", at(0, y, 0.012), (8.0, 0.60, 0.018), 0.003)
        for t in (-1, 1):
            p.box("mill_frame", at(0, y + t * 0.30, -0.15), (8.0, 0.022, 0.40), 0.004)
    loom(p, [(-3.9, 18.0, 0.3), (-2.0, 17.75, 0.3), (0, 17.6, 0.3), (2.0, 17.75, 0.3), (3.9, 18.0, 0.3)], 5, 30 + s, 0.09, (0.03, 0.055), ("cable",), tie=0.9, step=0.25)
    if s < 0:
        # A receiver of compressed air, in saddles on the girder, banded; and its two pipes, through the plate.
        c = at(0, 13.36, 0.92, 0, 0, 90)
        p.lathe("mill_pale", c, [(0, -2.72), (0.34, -2.69), (0.60, -2.56), (0.76, -2.36), (0.82, -2.10), (0.82, 2.10), (0.76, 2.36), (0.60, 2.56), (0.34, 2.69), (0, 2.72)], 30)
        for x in (-2.1, -0.7, 0.7, 2.1):  # the beads its rings and heads were welded with
            p.lathe("mill_pale", at(x, 13.36, 0.92, 0, 0, 90), [(0.819, -0.011), (0.8245, 0.0), (0.819, 0.011)], 30)
        for x in (-1.45, 1.45):
            pierced(p, "mill_frame", at(x, 0, 0, 90), [(0.35, 12.27), (-1.70, 12.27), (-1.72, 12.95), *[(-0.92 - 0.835 * math.sin(math.radians(t)), 13.36 - 0.835 * math.cos(math.radians(t))) for t in range(55, -56, -10)], (-0.12, 12.95), (0.35, 13.2)], [], 0.022, 0.004)
            p.box("mill_frame", at(x, 12.262, 0.72), (0.24, 0.022, 2.05), 0.004)
            pierced(p, "mill_frame", at(x, 0, 0, 90), [(0.35, 11.30), (0.02, 11.62), (-1.66, 12.20), (-1.66, 12.25), (0.35, 12.25)], [], 0.022, 0.004)
            p.lathe("steel", at(x, 13.36, 0.92, 0, 0, 90), [(0.821, -0.05), (0.828, -0.048), (0.828, 0.048), (0.821, 0.05)], 30)
        p.lathe("mill_pale", at(0.0, 13.36, 1.72, 0, FACE), [(0.24, -0.06), (0.24, 0.05), (0.29, 0.05), (0.29, 0.075), (0, 0.075)], 24)
        for k in range(12):
            nut(p, at(0.0, 13.36, 1.795, 0, FACE) @ at(0, 0, 0, k * 30) @ at(0.262, 0, 0), 0.011)
        mains_end(p, s)
        for t, y in ((1, 16.6), (-1, 9.5)):
            run(p, [(t * 2.70, 13.36, 0.92), (t * 3.30, 13.36, 0.92), (t * 3.30, y, 0.42), (t * 3.30, y, -0.38)], 0.085, "mill_pipe", 1.6, bend=0.30, sides=16)
            collar(p, (t * 3.30, y, -DEEP + 0.01), (0, 0, 1), 0.085)
        # The breathing sets, where they are the last thing you pass. Three.
        b = w @ at(1.0, 1.42, -DEEP + 0.125)  # on the edges of the stiffeners, not through them
        shell(p, "skin_white", b @ at(0, 0.02, 0.012), (1.66, 0.94, 0.024), 0.03, 0.005)
        for k in range(4):
            breather(p, b @ at(-0.60 + k * 0.40, 0.0, 0.024), k != 2)
        mark(p, b @ at(-0.02, 0.62, 0.0), "sets", 0.17)
        mark(p, b @ at(0.20, -0.02, 0.026), "three", 0.13, 3)
        mark(p, w @ at(3.0, 1.55, -DEEP + 0.047), "dust", 0.24)
        quilt(p, w, -1.0, 2.05, 1.70, 2.35, 31, tie=0.36, fallen=("tl", 0.55), mat="quilt_old", fat=FAT, fine=1.45)
        mark(p, w @ at(1.02, 3.02, -DEEP + 0.047), "deck", 0.52)
    else:
        mains_end(p, s)
        for y in (14.0, 17.6):
            p.box("steel", at(0, y, 0.06), (0.94, 0.05, 0.16), 0.004)
            p.lathe("steel", at(0, y, 0.62), [(0.480, -0.03), (0.488, -0.03), (0.488, 0.03), (0.480, 0.03)], 34)
        quilt(p, w, -1.0, 2.05, 1.70, 2.45, 33, tie=0.38, mat="quilt_grey", fat=FAT, fine=1.45)
        quilt(p, w, 1.0, 2.75, 1.70, 1.30, 34, tie=0.34, mat="quilt_old", fat=FAT, fine=1.45)
        mark(p, w @ at(3.0, 1.9, -DEEP + 0.047), "deck", 0.52)
    for k, y in enumerate((0.42, 0.60)):
        run(p, [(-4.0, LEVEL + y, 0.10), (4.0, LEVEL + y, 0.10)], 0.032 - k * 0.010, ("lagging", "mill_pipe")[k], 1.5, [((x, LEVEL + y, 0.10), (1, 0, 0), (0, 0, -0.10)) for x in stops], sides=12)
    return p.done()


# --- all of it, as it is baked -------------------------------------------------------------------------

# Where each stands in the hall (halls/mill_hall.gd): the first is baked, and the rest are there to stand in its light.
STANDS = {
    # Not one with a door on it: every platform would have the shadow of a sill. Nor the middle one: a new plate lies on that, and all five had the dark
    # square from under it.
    "Platform": [(16, LEVEL, 3.4, 0), (-16, LEVEL, 3.4, 0), (-8, LEVEL, 3.4, 0), (0, LEVEL, 3.4, 0), (8, LEVEL, 3.4, 0)],
    "Railing": [(-2, LEVEL, 5.8, 0), (-6, LEVEL, 5.8, 0), *((x, LEVEL, 5.8, 0) for x in (2, 6, 10, 14))],
    "RailingTorn": [(-10, LEVEL, 5.8, 0)],
    "RailingStub": [(-12.42, LEVEL, 5.8, 0), (-15.60, LEVEL, 5.8, 0), (-16.42, LEVEL, 5.8, 0), (16.42, LEVEL, 5.8, 0)],
    "Stairs": [(-14.0, LEVEL, 5.9, 0)],
    "Catwalk": [(-18.45, LEVEL, 11.9, 90), (-18.45, LEVEL, 7.9, 90), (18.45, LEVEL, 7.9, -90)],
    "Bridge": [(2.0, LEVEL + 3.4, 43.0, 0), (6.0, LEVEL + 3.4, 43.0, 0)],
    "Door": [(-9, LEVEL, 0.95, 0), (9, LEVEL, 0.95, 0)],
    "Panel": [(-11.7, LEVEL, 0.66, 0)],
    "SeatLamp": [(-11.7 + WELL[0], LEVEL + WELL[1], 0.66 + FUSE_Z, 0)],
    "LampArm": [(-14.0, LEVEL + 3.6, 2.4, 0)],
    "WalkLamp": [(-17.7, LEVEL - 0.162, 13.0, 90), (17.7, LEVEL - 0.162, 13.0, -90)],
    "LandingWall": [(0, LEVEL, WALL, 0)],
    "LandingFit": [(0, LEVEL, 0, 0)],
    "EndWall": [(0, 0, 0.4, 0)],
    "LandingPort": [(-19.9, 0, 4.0, 90)],
    "LandingStar": [(19.9, 0, 4.0, -90)],
}
FIXED = ("LandingWall", "LandingFit", "EndWall", "LandingPort", "LandingStar")


def eyes():
    """Where a head can be that looks at the end of the hall: along the landing, over its rail on a climber's feet, and down on the floor."""
    out = [(x, LEVEL + y, z) for x in (-18.6, -16, -13.5, -11, -8.5, -6, -3, 0, 3, 6, 9, 12, 15, 18.4) for y, z in ((1.6, 1.7), (1.5, 4.9), (0.4, 3.0), (2.9, 3.4))]
    out += [(x, y, z) for x in (-16, -9, -3, 3, 9, 16) for y, z in ((1.6, 2.5), (1.5, 9.0), (6.4, 6.6), (1.6, 24.0), (13.0, 9.0), (18.0, 14.0), (12.8, 42.0), (27.0, 8.0))]
    return [(x, -z, y) for x, y, z in out]


def round_about(ob):
    """What may stand anywhere can be looked at from all round."""
    low, high = (Vector(f(v.co[k] for v in ob.data.vertices) for k in range(3)) for f in (min, max))
    mid, far, out = (low + high) / 2, max(high - low), []
    for k in range(64):
        a, z = k * 2.399963, 1 - (k + 0.5) / 32
        flat = math.sqrt(1 - z * z)
        out.append(mid + Vector((math.cos(a) * flat, math.sin(a) * flat, z)) * (far * 0.6 + 1.2))
    return [ob.matrix_world @ v for v in out]


def finish(out, stands, fixed, pages, eyes_, cells=None, eyes_of=None, keep=(), taken=(), backs=True, small=()):
    """Stand every piece where it will stand, throw away what nobody can see, lay the rest out on its pages, and save it for bake.py.
    `stands`: by name, places as (x, y, z, yaw) or whole matrices, the first of them baked. `fixed`: what only ever stands there, and so is only
    ever seen from `eyes_`. `cells`: for pages.lay_out, by page.
    `eyes_of`: where what is not fixed can be looked at from, if that is not from all round.
    `keep`: skins none of which is ever thrown away, such as cloth in folds.
    `taken`: what somebody will carry or draw away, and so hides nothing of what is behind it.
    `backs`: as in seen.only_seen. `small`: as in pages.lay_out."""
    put, obs = shapes.TO_BLENDER, {n: bpy.data.objects[n] for n in stands}
    for ob in obs.values():  # weigh the normals before anything is thrown away
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    for name, places in stands.items():
        for k, place in enumerate(places):
            ob = obs[name]
            if k:
                ob = bpy.data.objects.new(name + "Copy", ob.data)
                bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = put @ (at(*place) if isinstance(place, tuple) else place) @ put.inverted()
    bpy.context.view_layer.update()
    fit.settle_marks([*obs.values(), *(o for o in bpy.data.objects if "Copy" in o.name)])
    for name, ob in obs.items():
        if name not in fixed:
            only_seen([ob], (eyes_of or round_about)(ob), keep=("strip", "lamp", "window", "screen", "mark", *keep), backs=backs)
    rest = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in fixed and o.name not in taken]
    if fixed:
        only_seen([obs[n] for n in fixed], eyes_, keep=("mill_deck", "mark", "shadow", *keep), also=rest, backs=backs)  # what is black closes the cracks
    for name, (size, names) in pages.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=(cells or {}).get(name, 6.0), small=small)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)


def marks_of(sheet):
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / f"assets/marks/{sheet}.json").read_text()).items()})


def main(out):
    start()
    marks_of("landing")
    for make in (platform, railings, torn, stairs, catwalk, bridge, door, panel, seat_lamp, lamp_arm, walk_lamp, bulkhead, fittings, end_wall):
        make()
    side("LandingPort", -1)
    side("LandingStar", 1)
    finish(out, STANDS, FIXED, PAGES, eyes(), {"far": 0.0, "rails": 0.0})


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
