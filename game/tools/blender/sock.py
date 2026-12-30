"""What the boat needs to go: the cloth passage she runs out to the crew's lock, the strips that hang over the way out, the rollers that walk her
along her own line; and the seat for a hoop by the great plant's last coil, sister of the one at the ring's foot.

    blender --background --python tools/blender/sock.py -- sock.blend

The cards are in docs/superpowers/specs/2026-12-29-the-last-door.md: The going. The passage lies along x, y up from the lock's floor, z across it, and
is as wide and as high as mill/mill_sock.gd says; that puts it all out, bay by bay, and draws it in again.
"""
import json
import math
import random
import sys
from bisect import bisect
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
from fit import Raw  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, loft, pierced, rounded, skin  # noqa: E402
from ring import SHEETS, bx, lay_on, nut, pipe, spun  # noqa: E402
from shapes import at, start  # noqa: E402

# These are mill/mill_sock.gd's, and have to stay so.
BAY = 0.50  # from one hoop to the next when it is all out
WIDE, HIGH, MID = 1.16, 1.33, 1.24  # half as wide, half as high, and how high its middle is
SIDE = 0.105  # how far out from the cloth's line the lattice runs
LINK = 0.54  # between the pins of one of its links
FOLDS = "cloth"
STRIP = (0.40, 2.36)


# --- the outline, by how far one has gone round it from the middle of the floor ------------------------------------

def _outline(n=2880):
    pts, total = [], [0.0]
    for k in range(n + 1):
        a = -math.pi / 2 + math.tau * k / n
        x, y = math.cos(a), math.sin(a)
        r = (x ** 4 + y ** 4) ** -0.25
        pts.append(Vector((0, MID + y * r * HIGH, x * r * WIDE)))
    for a, b in zip(pts, pts[1:]):
        total.append(total[-1] + (b - a).length)
    return pts, total


PTS, FAR = _outline()
ROUND = FAR[-1]


def spot(u, d=0.0, x=0.0):
    """`u` metres round, `d` out from the line, `x` along."""
    u %= ROUND
    k = min(max(1, bisect(FAR, u)), len(PTS) - 1)
    t = (u - FAR[k - 1]) / (FAR[k] - FAR[k - 1])
    way = (PTS[k] - PTS[k - 1]).normalized()
    return PTS[k - 1].lerp(PTS[k], t) + Vector((x, -way.z * d, way.y * d))


def from_to(a, b):
    """Nought at `a`, with y towards `b`."""
    a, b = Vector(a), Vector(b)
    return Matrix.Translation(a) @ Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()


def out_of(u):
    return (spot(u, 1.0) - spot(u)).normalized()


def round_at(y, side):
    """How far round the outline is at height `y` up one side of it."""
    us = [ROUND * k / 2000 for k in range(2001)]
    return min((u for u in us if (spot(u).z > 0) == (side > 0)), key=lambda u: abs(spot(u).y - y) + (0 if abs(spot(u).z) > 0.9 else 9))


CORNERS = [min((ROUND * k / 4000 for k in range(4000) if ROUND * q / 4 <= ROUND * k / 4000 < ROUND * (q + 1) / 4), key=lambda u: -abs(out_of(u).y * out_of(u).z)) for q in range(4)]


# --- cloth ---------------------------------------------------------------------------------------------------------

def _corner(u):
    return max(math.exp(-(min(abs(u - c), ROUND - abs(u - c)) / 0.20) ** 2) for c in CORNERS)


def stands(u, s, seed):
    """How far out it stands between two hoops, blown up: in under the hoop at either end, and a ridge in the middle where it was always folded."""
    t = s / BAY
    c = _corner(u)
    arch = max(0.0, 4 * t * (1 - t)) ** 0.85
    ridge = math.exp(-abs(s - BAY / 2) / 0.030)
    d = -0.025 + arch * 0.094 * (1 - 0.40 * c) * (1 + 0.10 * noise.noise(Vector((u * 0.7, seed * 3.1, 0)))) + 0.017 * ridge
    # At the corners there was too much of it, and it went into diamonds.
    if c > 0.05:
        near = min(CORNERS, key=lambda k: abs(k - u))
        d += c * 0.034 * (abs(((s / BAY * 2 + (u - near) / 0.26) % 1.0) * 2 - 1) - abs(((s / BAY * 2 - (u - near) / 0.26) % 1.0) * 2 - 1)) * 0.5 * arch
    return d


LINES = {}


def creases(u, s, seed):
    """Everything finer: puckers at the lacing, a hundred years of creases that cross each other, a seam, a patch."""
    if seed not in LINES:
        q = random.Random(seed * 7)
        LINES[seed] = [(q.uniform(0, ROUND), q.uniform(0.05, 0.45), q.uniform(-1.2, 1.2), q.uniform(0.10, 0.40), q.choice((-1, 1, 1)) * q.uniform(0.0025, 0.0080)) for _ in range(230)]
    d = 0.0085 * math.cos(math.tau * u / 0.172) * (math.exp(-s / 0.055) + math.exp(-(BAY - s) / 0.055))
    p = Vector((u * 7.5, s * 7.5, seed * 5.3))
    d += 0.0105 * (0.42 - abs(noise.noise(p))) + 0.0050 * (0.42 - abs(noise.noise(p * 2.7 + Vector((3, 1, 0))))) + 0.0010 * noise.noise(p * 8)
    for u0, s0, a, long, deep in LINES[seed]:
        x = u - u0
        if abs(x) > long:
            continue
        y = s - s0
        along, off = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        if abs(along) < long and abs(off) < 0.05:
            d += deep * (1 - (along / long) ** 2) * math.exp(-abs(off) / 0.009)
    # Breaks to either side of the old fold, a finger apart and never straight.
    j = s - BAY / 2 + 0.012 * noise.noise(Vector((u * 6, seed, 1)))
    d += 0.0050 * (0.5 - abs((j / 0.034) % 1.0 - 0.5)) * 2 * math.exp(-(j / 0.055) ** 2)
    k = abs(((u - 0.62 - seed * 0.31) % 1.55) - 0.775)
    d += 0.0030 * max(0.0, min(1.0, (0.030 - k) / 0.004))
    if seed == 3:
        d += 0.0035 * patch(u, s)
    return d


PATCH = (0.62, 1.78)  # how high up the sides the square of other cloth begins and ends, on both sides of the last kind of bay


def patch(u, s):
    y = spot(u).y
    if abs(spot(u).z) < 0.9:
        return 0.0
    edge = min(y - PATCH[0], PATCH[1] - y, s - 0.07, BAY - 0.07 - s) + 0.004 * noise.noise(Vector((u * 20, s * 20, 0)))
    return max(0.0, min(1.0, edge / 0.004 + 0.5))


def bay(name, seed, fine):
    """One bay of it, x from 0 to BAY: two breadths, joined under the floor and overhead. Its place on itself is kept with the marks', for the game to
    draw seams and stitches by: metres round, metres along."""
    p = Raw(name + ("High" if fine else ""))
    slot = p._slot("sock_cloth")
    nu, nv = (620, 72) if fine else (34, 9)
    for half in (0, 1):
        us = [ROUND / 2 * (half + i / nu) for i in range(nu + 1)]
        ss = [BAY * j / nv for j in range(nv + 1)]
        vs = []
        for s in ss:
            row = []
            for u in us:
                d = stands(u, s, seed) + (creases(u, s, seed) if fine else 0.0)
                row.append(p.bm.verts.new(spot(u, d, s)))
            vs.append(row)
        for j in range(nv):
            for i in range(nu):
                q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                f = p.bm.faces.new([vs[b][a] for a, b in q])
                f.material_index, f.smooth = slot, True
                p.lay(f, [(us[a], ss[b]) for a, b in q])
                for l, (a, b) in zip(f.loops, q):
                    l[p.marked].uv = (us[a], ss[b])
                p.inward.append((f, f.calc_center_median() + out_of((us[i] + us[i + 1]) / 2)))
    return p.done()


def strip(name, seed, fine):
    """One of seven, hung by its top at nought, its breadth along z: cut off what was left over, folded with the rest until this week."""
    p, q = Raw(name + ("High" if fine else "")), random.Random(seed)
    wide, high = STRIP
    slot = p._slot("sock_strip")
    nu, nv = (76, 420) if fine else (4, 18)
    lines = [(q.uniform(-0.2, 0.2), q.uniform(0, high), q.uniform(-1.3, 1.3), q.uniform(0.08, 0.35), q.choice((-1, 1)) * q.uniform(0.0025, 0.0075)) for _ in range(70)]
    folds = [high * (k + 0.5) / 8 + q.uniform(-0.03, 0.03) for k in range(8)]
    us, vs_ = [wide * (i / nu - 0.5) for i in range(nu + 1)], [high * j / nv for j in range(nv + 1)]

    def x(u, v):
        d = 0.022 * (u / 0.2) ** 2 * math.sin(v * 1.7 + seed) * min(1, v / 0.4) + 0.012 * noise.noise(Vector((v * 1.3, seed * 2.2, 0)))
        if fine:
            for k, f in enumerate(folds):  # over and back, as it lay
                d += (0.006 if k % 2 else -0.006) * math.exp(-abs(v - f + 0.02 * noise.noise(Vector((u * 5, k, seed)))) / 0.022)
            c = Vector((u * 8, v * 8, seed * 4.1))
            d += 0.0075 * (0.42 - abs(noise.noise(c))) + 0.0020 * (0.42 - abs(noise.noise(c * 2.6))) + 0.004 * math.cos(math.tau * u / 0.24) * math.exp(-v / 0.10)
            for u0, v0, a, long, deep in lines:
                dx, dy = u - u0, v - v0
                along, off = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
                if abs(along) < long and abs(off) < 0.05:
                    d += deep * (1 - (along / long) ** 2) * math.exp(-abs(off) / 0.009)
            if v > high - 0.07:  # turned up over a rod
                d += 0.006 * math.sin(math.pi * (v - high + 0.07) / 0.07)
        return d

    vs = [[p.bm.verts.new((x(u, v), -v, u)) for u in us] for v in vs_]
    for j in range(nv):
        for i in range(nu):
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([vs[b][a] for a, b in c])
            f.material_index, f.smooth = slot, True
            p.lay(f, [(vs_[b], us[a]) for a, b in c])
            for l, (a, b) in zip(f.loops, c):
                l[p.marked].uv = (us[a], vs_[b])
            p.inward.append((f, f.calc_center_median() + Vector((1, 0, 0))))
    return p.done()


# --- what keeps it square, and drives it out ----------------------------------------------------------------------

def swept(p, mat, profile, n=72, start_=0.0):
    """An outline (out, along) taken all the way round the passage."""
    rows = [[spot(start_ + ROUND * k / n, d, x) for d, x in profile] for k in range(n)]
    skin(p, mat, rows, loop=True, smooth=True)


def hoop_():
    p = Raw("SockHoop")
    swept(p, "sock_hoop", [(0.012 + 0.035 * math.cos(math.tau * k / 10), 0.026 * math.sin(math.tau * k / 10)) for k in range(10)])
    n = round(ROUND / 0.172)
    for k in range(n):
        u, w = ROUND * (k + 0.25) / n, ROUND / n / 2
        a, b, c = spot(u, 0.016, -0.043), spot(u + w, 0.016, 0.043), spot(u + 2 * w, 0.016, -0.043)
        for s, e in ((a, b), (b, c)):
            m = (s + e) / 2
            o = out_of(u + w * (0.5 if s is a else 1.5))
            pipe(p, "sock_cord", [s, s.lerp(m, 0.6) + o * 0.034, e.lerp(m, 0.6) + o * 0.036, e], 0.0050, 3)
        for c_, uu in ((a, u), (b, u + w)):
            spun(p, "alu", from_to(c_, c_ + out_of(uu)), [(0.014, 0.0), (0.008, 0.005)], 5)
    for side in (-1, 1):  # what the lattice's pins slide in
        z = side * (WIDE + SIDE)
        for y in (-0.33, 0.33):
            bx(p, "ring_frame2", at(0, MID + y, side * (WIDE + 0.062)), (0.050, 0.05, 0.075), 0.006)
        for x in (-0.021, 0.021):
            bx(p, "alu", at(x, MID, z), (0.012, 0.74, 0.030), 0.002)
        bx(p, "ring_frame2", at(0, MID, z - side * 0.013), (0.032, 0.74, 0.006), 0)
        # An eye for the rope that hands go along.
        c = Vector((0, 1.02, side * (WIDE - 0.095)))
        pipe(p, "steel", [Vector((0, 1.02, side * (WIDE - 0.02))), c + Vector((0, 0, side * 0.022))], 0.006, 5)
        spun(p, "steel", at(*c, 0, 0, 90), [(0.018, -0.006), (0.024, -0.006), (0.024, 0.006), (0.018, 0.006)], 8)
    for z in (-0.52, 0.52):  # what a plank hinges on
        bx(p, "alu", at(0, -0.040, z), (0.05, 0.045, 0.05), 0.006)
    return p.done()


def tong():
    """One link of the lattice, upright, its three pins along z."""
    p = Raw("SockTong")
    h = LINK / 2
    side = lambda s: [(s * 0.023 * math.cos(a), s * h + s * 0.023 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]
    pierced(p, "sock_link", at(), side(1) + side(-1), [], 0.009, 0.002, edge="sock_link")
    for y in (-h, 0, h):
        spun(p, "steel", at(0, y, 0, 0, FACE), [(0, -0.012), (0.013, -0.012), (0.013, 0.009), (0.009, 0.013), (0, 0.013)], 8)
    return p.done()


def slat():
    """A plank to put a hand or a foot against, hinged along its edge at nought: it lies down as the bay opens, and stands up when it shuts."""
    p = Raw("SockSlat")
    long = 1.30
    bx(p, "alu", at(0.225, 0, 0), (0.40, 0.022, long), 0.004)
    for x in (0.07, 0.145, 0.22, 0.295, 0.37):
        bx(p, "sock_grip", at(x, 0.0125, 0), (0.030, 0.005, long - 0.10), 0)
    for z in (-0.52, 0.52):
        pipe(p, "steel", [Vector((0, 0, z - 0.045)), Vector((0, 0, z + 0.045))], 0.011, 7)
        bx(p, "alu", at(0.05, -0.012, z), (0.10, 0.014, 0.07), 0)
    lay_on(p, at(0.22, 0.012, 0.0, 90, -FACE), "tread1", 0.36, 4.0, 0.007, tree=BVHTree.FromBMesh(p.bm))
    return p.done()


def run():
    """What goes from hoop to hoop, one bay of it: eight straps that carry the push, a rope down each side for hands, and the lamps' cable."""
    p = Raw("SockRun")
    ups = [round_at(y, s) for s in (-1, 1) for y in (0.42, 2.02)]
    top = [min((ROUND * k / 4000 for k in range(4000) if (spot(ROUND * k / 4000).y > MID) == up), key=lambda u: abs(spot(u).z - z)) for up, z in ((True, -0.62), (True, 0.62), (False, -0.80), (False, 0.80))]
    for u in ups + top:
        o, way = out_of(u), (spot(u + 0.01) - spot(u - 0.01)).normalized()
        skin(p, "sock_strap", [[spot(u, -0.030, x) + way * a + o * b for a, b in ((-0.027, -0.002), (0.027, -0.002), (0.027, 0.002), (-0.027, 0.002))] for x in (0.0, BAY)], ends=False)
    for side in (-1, 1):
        z = side * (WIDE - 0.095)
        pipe(p, "sock_hand", [Vector((BAY * k / 8, 1.02 - 0.030 * math.sin(math.pi * k / 8), z)) for k in range(9)], 0.0135, 8)
    pipe(p, "cable", [Vector((BAY * k / 6, MID + HIGH - 0.075 - 0.055 * math.sin(math.pi * k / 6), 0.30)) for k in range(7)], 0.009, 6)
    return p.done()


def lamp():
    """A work lamp, hung from a hoop by two hooks. Origin at the hoop's own underside; it shines down."""
    p = Raw("SockLamp")
    for z in (-0.17, 0.17):
        pipe(p, "steel", [Vector((0, 0.03, z)), Vector((0.012, -0.02, z)), Vector((0, -0.07, z))], 0.005, 5)
    loft(p, "sock_hoop", at(0, -0.115, 0, 0, -FACE), [(0.105, 0.46, 0.02, -0.032), (0.105, 0.46, 0.02, 0.020), (0.075, 0.43, 0.02, 0.040)], n=3)
    bx(p, "strip_warm", at(0, -0.150, 0), (0.058, 0.012, 0.36), 0.003)
    for x in (-0.036, 0.036):
        bx(p, "alu", at(x, -0.154, 0), (0.010, 0.022, 0.42), 0)
    for z in (-0.12, 0.0, 0.12):
        pipe(p, "steel", [Vector((-0.036, -0.163, z)), Vector((0, -0.170, z)), Vector((0.036, -0.163, z))], 0.0035, 4)
    pipe(p, "cable", [Vector((0, -0.105, 0.23)), Vector((0, -0.10, 0.28)), Vector((0, -0.045, 0.30))], 0.009, 6)
    return p.done()


def front():
    """Its end by the ship, whose face is at nought: a lip of rubber, a frame, and six claws that are drawn tight from within."""
    p = Raw("SockFront")
    swept(p, "rubber", [(0.075, 0.034), (0.070, 0.008), (0.045, 0.0), (0.020, 0.008), (0.012, 0.034)], 80)
    swept(p, "sock_hoop", [(0.100, 0.036), (0.106, 0.042), (0.106, 0.104), (0.100, 0.110), (-0.024, 0.110), (-0.030, 0.104), (-0.030, 0.042), (-0.024, 0.036)], 80)
    spots = [round_at(0.62, -1), round_at(1.86, -1), round_at(0.62, 1), round_at(1.86, 1), ROUND / 2, 0.0]
    for u in spots:
        o, way = out_of(u), (spot(u + 0.02) - spot(u - 0.02)).normalized()
        put = lambda d, x, a=0.0: spot(u, d, x) + way * a
        spun(p, "steel", from_to(put(-0.055, 0.073), put(0.150, 0.073)), [(0.0, 0.0), (0.016, 0.0), (0.016, 0.155), (0.026, 0.157), (0.026, 0.180), (0.020, 0.186), (0.0, 0.186)], 10)
        rows = []  # the claw: an arm along the frame's outside, and a toe that turns in behind the coaming
        for d, x, thick in ((0.128, 0.100, 0.014), (0.130, 0.030, 0.017), (0.128, -0.060, 0.016), (0.116, -0.100, 0.015), (0.086, -0.118, 0.013), (0.050, -0.120, 0.010)):
            t = Vector((1, 0, 0)) if x > -0.08 else (o if x < -0.11 else (o + Vector((1, 0, 0))).normalized())
            n = o if x > -0.08 else (Vector((-1, 0, 0)) if x < -0.11 else (o - Vector((1, 0, 0))).normalized())
            rows.append([put(d, x) + way * a * 0.030 + n * b * thick for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        skin(p, "ring_frame", rows)
        shoe = ((0.100, 0.002), (0.176, 0.002), (0.180, 0.006), (0.180, 0.018), (0.146, 0.026), (0.100, 0.026))
        skin(p, "ring_frame2", [[put(d, x) + way * b for d, x in shoe] for b in (-0.048, 0.048)])  # the claw's shoe, flat on the ring's face
        for q in (-0.036, 0.036):
            spun(p, "steel", from_to(put(0.160, 0.016, q), put(0.160, 0.034, q)), [(0.011, 0.0), (0.011, 0.012), (0.0, 0.014)], 6)
        a, b = put(-0.060, 0.073), put(-0.085, 0.073, 0.19)
        pipe(p, "ring_red", [a, a.lerp(b, 0.3) - o * 0.02, b], 0.0145, 8)
        spun(p, "steel", from_to(put(-0.080, 0.073), put(-0.035, 0.073)), [(0, 0), (0.024, 0), (0.024, 0.045), (0, 0.045)], 10)
    n = round(ROUND / 0.172)  # the eyes the last hoop's lacing goes in by: see hoop_
    for k in range(n):
        for h in (0.25, 0.75):
            u = ROUND * (k + 0.25 + h) / n
            c = spot(u, 0.050, 0.109)
            spun(p, "alu", from_to(c, c + Vector((0.006, 0, 0))), [(0.015, 0.0), (0.012, 0.005), (0.006, 0.006)], 6)
    for side in (-1, 1):  # what the lattice's last pair of links is pinned to
        z = side * (WIDE + SIDE)
        for d in (-0.021, 0.021):
            bx(p, "sock_hoop", at(0.100, MID, z + d), (0.075, 0.135, 0.010), 0.002)
        bx(p, "sock_hoop", at(0.068, MID, z), (0.030, 0.150, 0.056), 0.004)
        spun(p, "steel", from_to((0.112, MID, z - 0.034), (0.112, MID, z + 0.034)), [(0, 0), (0.015, 0), (0.015, 0.008), (0.010, 0.010), (0.010, 0.058), (0.015, 0.060), (0.015, 0.068), (0, 0.068)], 9)
    # A plate on the side that is seen from the walk, over the upper claw: what is to be done, and in what order.
    z = -(WIDE + 0.128)
    for x in (0.050, 0.095):
        bx(p, "ring_frame2", at(x, 2.215, z + 0.084), (0.022, 0.10, 0.158), 0.003)
    bx(p, "ring_plate", at(0.232, 2.215, z, 180), (0.42, 0.245, 0.006), 0.001)
    lay_on(p, at(0.232, 2.215, z - 0.002, 180), "claws", 0.215, 1.0, 0.002, tree=BVHTree.FromBMesh(p.bm))
    return p.done()


def back():
    """Its end by the boat, whose sill is at nought and the ship towards -x: a frame laced to her, and what draws the lattice's first pair together."""
    p = Raw("SockBack")
    swept(p, "sock_hoop", [(0.110, -0.010), (0.116, -0.016), (0.116, -0.080), (0.110, -0.086), (-0.024, -0.086), (-0.030, -0.080), (-0.030, -0.016), (-0.024, -0.010)], 80)
    # A collar from it in to her hatch, which is smaller.
    n = 80
    inner = [Vector((0, min(max(spot(ROUND * k / n).y, 0.0), 2.44), min(max(spot(ROUND * k / n).z, -0.98), 0.98))) for k in range(n)]
    rows = [[spot(ROUND * k / n, 0.02, -0.030), inner[k] + Vector((-0.030, 0, 0)), inner[k] + Vector((0.0, 0, 0)), spot(ROUND * k / n, 0.02, 0.0)] for k in range(n)]
    skin(p, "ring_plate", rows, loop=True)
    for side in (-1, 1):
        z = side * (WIDE + SIDE)
        loft(p, "sock_hoop", at(-0.075, 2.02, side * (WIDE + 0.19), 0 if side > 0 else 180), [(0.20, 0.40, 0.03, -0.075), (0.20, 0.40, 0.03, 0.065), (0.175, 0.375, 0.03, 0.080)], n=3)
        spun(p, "steel", from_to((-0.045, 1.82, z), (-0.045, 0.90, z)), [(0, 0), (0.016, 0), (0.016, 0.92), (0, 0.92)], 9)  # a screw, half of it cut the other way
        for y in (MID - 0.10, MID + 0.10):
            bx(p, "alu", at(-0.045, y, z), (0.055, 0.075, 0.055), 0.006)
        bx(p, "ring_frame2", at(-0.045, 0.90, z), (0.07, 0.05, 0.09), 0.006)
        pipe(p, "cable", [Vector((-0.05, 2.22, z + side * 0.09)), Vector((-0.05, 2.36, z + side * 0.10)), Vector((-0.03, 2.52, z + side * 0.02)), Vector((0.0, 2.60, z - side * 0.10))], 0.012, 7, 0.04)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(-0.075, 2.02, -(WIDE + 0.19) - 0.080, 180), "sock", 0.115, 1.0, 0.002, tree=tree)
    return p.done()


def haul():
    """What walks her along her line: two rubber rollers that pinch it, hung under the ring it comes in by. Nought is where it comes through that ring;
    +x is into her side."""
    p = Raw("Haul")
    y = -0.36
    for s in (-1, 1):
        spun(p, "rubber", at(s * 0.182, y, 0, 0, FACE), [(0.0, -0.150), (0.080, -0.150), (0.094, -0.140), (0.088, -0.050), (0.084, 0.0), (0.088, 0.050), (0.094, 0.140), (0.080, 0.150), (0.0, 0.150)], 22)
        spun(p, "steel", at(s * 0.182, y, 0, 0, FACE), [(0, -0.215), (0.028, -0.215), (0.028, 0.215), (0, 0.215)], 12)
    for z in (-0.175, 0.175):
        pierced(p, "hull_dark", at(0, y, z), rounded(0.60, 0.26, 0.10, 5), [rounded(0.16, 0.10, 0.045, 4)], 0.022, 0.004, edge="hull_dark")
        for x in (-0.182, 0.182):
            spun(p, "alu", at(x, y, z + math.copysign(0.011, z), 0, math.copysign(FACE, z)), [(0.055, 0.0), (0.055, 0.018), (0.036, 0.024)], 12)
    for x in (-0.27, 0.27):
        pipe(p, "steel", [Vector((x, y - 0.06, -0.18)), Vector((x, y - 0.06, 0.18))], 0.014, 8)
    loft(p, "hull_dark", at(0.182, y, 0.19), [(0.17, 0.17, 0.05, 0.0), (0.17, 0.17, 0.05, 0.20), (0.13, 0.13, 0.05, 0.225)], n=4)
    pipe(p, "cable", [Vector((0.182, y + 0.05, 0.36)), Vector((0.25, y + 0.20, 0.42)), Vector((0.37, y + 0.42, 0.44)), Vector((0.40, y + 0.75, 0.45))], 0.016, 8, 0.05)
    # Two arms up to her side, to either side of the ring's own foot, and a beam between them.
    pipe(p, "ring_frame2", [Vector((0.29, y, -0.46)), Vector((0.29, y, 0.46))], 0.032, 9)
    for z in (-0.46, 0.46):
        skin(p, "ring_frame2", [[Vector((x + a, yy, z + b)) for a, b in ((-0.035, -0.015), (0.035, -0.015), (0.035, 0.015), (-0.035, 0.015))] for x, yy in ((0.29, y - 0.05), (0.31, y + 0.15), (0.385, y + 0.45), (0.385, y + 0.72))])
        for yy in (y + 0.52, y + 0.66):
            nut(p, at(0.350, yy, z, 0, 0, 90), 0.015)
    lay_on(p, at(0.0, y, -0.186, 180), "roll", 0.10, 1.0, 0.002, tree=BVHTree.FromBMesh(p.bm))
    return p.done()


# --- by the ship's lights ------------------------------------------------------------------------------------------

def rail():
    """What the strips hang from, across the way out: z along it, nought in its middle."""
    p = Raw("StripRail")
    pipe(p, "steel", [Vector((0, 0, -1.10)), Vector((0, 0, 1.10))], 0.014, 9)
    for s in (-1, 1):
        spun(p, "ring_frame2", at(0, 0, s * 1.10, 0, FACE * s), [(0.040, -0.012), (0.040, 0.0), (0.022, 0.004), (0.022, 0.03), (0.014, 0.03)][::-1], 12)
    for k in range(7):
        for d in (-0.13, 0.13):
            z, x = -0.975 + 0.325 * k + d, -0.034 + 0.068 * (k % 2)
            bx(p, "alu", at(x, -0.012, z), (0.034, 0.05, 0.036), 0.004)
            nut(p, at(x + 0.017, -0.020, z, 0, 0, -90), 0.007, "steel")
    return p.done()


def rod():
    """In the hem of each."""
    p = Raw("StripRod")
    pipe(p, "steel", [Vector((0, 0, -0.205)), Vector((0, 0, 0.205))], 0.0085, 7)
    return p.done()


def seat():
    """The ship's end of what is drawn in tools/blender/ring.py as the ring's: the same iron, turned on the same lathe. Seen from where the hoop's middle comes
    to be, whose mouth looks along z: the face is at -0.142. The floor is 1.02 below, and the last coil's two terminals stand behind and above."""
    p = Raw("SeatFeed")
    spun(p, "ring_iron", at(0, 0, 0, 0, FACE), [(0.0, -0.148), (0.10, -0.148), (0.112, -0.142), (0.335, -0.142), (0.345, -0.152), (0.415, -0.152), (0.425, -0.142), (0.488, -0.142), (0.50, -0.154), (0.548, -0.262), (0.545, -0.276), (0.53, -0.285), (0.0, -0.285)], 48)
    # It stands on a post of its own, for the coil shakes; two flat arms go back to the coil's foot all the same.
    for x in (-0.085, 0.085):
        bx(p, "ring_frame", at(x, -0.60, -0.345), (0.020, 0.80, 0.13), 0.004)
    bx(p, "ring_frame", at(0, -0.60, -0.345), (0.16, 0.80, 0.018), 0)
    bx(p, "ring_frame2", at(0, -1.005, -0.345), (0.46, 0.030, 0.34), 0.008)
    for x in (-0.18, 0.18):
        for z in (-0.46, -0.23):
            nut(p, at(x, -0.990, z), 0.016)
    for x in (-0.20, 0.20):
        skin(p, "ring_frame2", [[Vector((x * (1 if e else 0.5) + a, yy, zz)) for a, zz in ((-0.012, -0.29), (0.012, -0.29), (0.012, -0.34), (-0.012, -0.34))] for e, yy in ((0, -0.40), (1, -0.99))])
        bx(p, "ring_frame2", at(x * 1.55, -0.02, -0.40), (0.09, 0.10, 0.25), 0.010)
    # The two leads, in at its back: which is which is painted on neither, for it was always the left one first.
    for s in (-1, 1):
        a, b = Vector((s * 0.27, 0.553, -0.55)), Vector((s * 0.405, 0.378, -0.255))  # to its rim, where one sees them
        pipe(p, "ring_lead", [a, a + Vector((0, 0.05, 0.10)), Vector((s * 0.345, 0.605, -0.40)), Vector((s * 0.440, 0.545, -0.300)), Vector((s * 0.435, 0.445, -0.262)), Vector((s * 0.420, 0.400, -0.258))], 0.036, 10, 0.05)
        bx(p, "ring_copper", at(b.x, b.y, -0.222, 0, 0, s * 43.0 + (0 if s > 0 else 180)), (0.075, 0.125, 0.050), 0.006)
        spun(p, "ring_copper", at(a.x, a.y, a.z - 0.01, 0, FACE), [(0.052, -0.05), (0.056, -0.045), (0.056, 0.045), (0.046, 0.055)], 12)
        for q in (-0.045, 0.045):
            nut(p, at(b.x - s * q * 0.70, b.y + q * 0.70, -0.197, 0, FACE), 0.011)
    for k in range(3):  # what hands set a hoop down by
        a = math.radians(90 + 120 * k)
        bx(p, "ring_red", at(0.53 * math.cos(a), 0.53 * math.sin(a), -0.205, 0, 0, math.degrees(a)), (0.035, 0.11, 0.07), 0.003)
        for q in (-0.034, 0.034):
            c, s_ = math.cos(a), math.sin(a)
            nut(p, at(0.53 * c - q * s_, 0.53 * s_ + q * c, -0.170, 0, FACE), 0.008, "steel")
    # Where hoops sat, let go and were turned square: bright.
    spun(p, "sock_worn", at(0, 0, 0, 0, FACE), [(0.346, -0.1518), (0.350, -0.1508), (0.410, -0.1508), (0.414, -0.1518)], 72)
    bx(p, "ring_plate", at(0, -0.735, -0.270), (0.40, 0.185, 0.012), 0.004)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(0, 0, -0.142), "track1", 0.98, 0.09, 0.003, tree=tree)  # its corners lie past the iron's edge, where nothing of it is drawn
    lay_on(p, at(0, 0.115, -0.142), "feed", 0.082, 0.3, 0.004, tree=tree)
    lay_on(p, at(0, -0.735, -0.262), "seat", 0.150, 1.0, 0.002, tree=tree)
    lay_on(p, at(0.10, -0.12, -0.142), "scrape2", 0.16, 0.3, 0.005, tree=tree)
    return p.done()


# --- all of it ------------------------------------------------------------------------------------------------------

PAGES = {
    "cloth": (2048, ["BayA", "BayB", "BayC", "StripA", "StripB"]),
    "fit": (2048, ["SockHoop", "SockTong", "SockSlat", "SockRun", "SockLamp", "SockFront", "SockBack", "Haul"]),
    "feed": (1024, ["SeatFeed", "StripRail", "StripRod"]),
}


def draw():
    start(soft=0.004)
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((SHEETS / "sock.json").read_text()).items()})
    obs = [hoop_(), tong(), slat(), run(), lamp(), front(), back(), haul(), rail(), rod(), seat()]
    for name, seed in (("BayA", 1), ("BayB", 2), ("BayC", 3)):
        obs += [bay(name, seed, False), bay(name, seed, True)]
    for name, seed in (("StripA", 11), ("StripB", 12)):
        obs += [strip(name, seed, False), strip(name, seed, True)]
    # Three bays stand side by side with a hoop between the first two, for they shade each other; all else stands by itself.
    beside = {"BayA": 0.0, "BayB": BAY, "BayC": BAY * 2, "SockHoop": BAY, "SockRun": BAY}
    k = 0
    for ob in obs:
        name = ob.name.removesuffix("High")
        if name in beside:
            ob.location = (beside[name], 0, 0)
        elif name != ob.name:
            ob.location = bpy.data.objects[name].location
        else:
            ob.location = (100.0 + (k % 8) * 60.0, 100.0 + (k // 8) * 60.0, 0)
            k += 1
    bpy.context.view_layer.update()
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def main(out):
    obs = draw()
    fit.settle_marks([o for o in obs if not o.name.endswith("High")])
    for ob in obs:
        print(f"line {ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=2.4, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    # No lamp of its own is worked out: the passage is lit from within by kit/lantern.gdshaderinc, and what is aboard the ship by the air there.
    s["lane"], s["dark"], s["lit"], s["outside"] = [0.0, 100.0], 1, "[]", ["fit"]
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
