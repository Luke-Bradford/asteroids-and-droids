"""The Gate's ring as one is at it, and the outside of its weigh house: the black tube and the frame that carries it, the hoop that holds both in, the
wrists between one length and the next, blinds, the walk along the twelfth, its bar and its strap, stones and what they are strung on.

    blender --background --python tools/blender/ring.py -- ring.blend

The cards are in docs/superpowers/specs/2026-12-29-the-ring.md: How it is built. A length lies along x; y is towards the sun and z towards the ring's
middle, so that the hoop is at -z. What belongs to the walk is drawn with up as up, for whoever stands there. mill/mill_ring_look.gd puts it all out.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
from fit import Raw  # noqa: E402
from pages import lay_out  # noqa: E402
from parasol_deck import around, tag  # noqa: E402
from parts import FACE, curve, loft, pierced, rounded, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402

# These are MillRing's and mill_ring_look.gd's, and have to stay so.
BAY = 12.4  # from one hoop of the frame to the next; there are seven, and six bays
TUBE, INNER, OUTER = 3.9, 4.12, 4.5
OFF, RAIL = 6.0, 4.7  # how far off the blinds are, and their rails to either side
OUT_BY, BAND = 144.9, 155.0  # from the ring's middle to a length, and to the hoop, which is round
PANEL, WIDE = 6.0, 9.0  # one breadth of blind
# On the house's front: the hood over its door, from x to x, how high at the wall, how far out and how far let down; and two bottles: how thick, from how high
# to how high, how far their middles stand off the wall, and where.
HOOD = (-7.2, 4.6, 5.02, 3.5, 0.30)
TANK, TANKS = (1.02, 5.55, 9.35, 1.22), (3.05, 5.35)
WIRE, FALLS = 0.011, math.atan2(56.8, 100.1)  # the wire from the house to the walk: half as thick as it is, and how steeply it comes down (MillGate.WIRE)
SHEETS = Path(__file__).resolve().parents[2] / "assets/marks"


def bx(p, mat, where, size, soft=0.004):
    p.box(mat, where, size, soft if min(size) > 0.04 else 0, edge=mat)


def spun(p, mat, where, profile, sides):
    """Turned about y, with just so many sides."""
    rows = [[where @ Vector((max(r, 1e-4) * math.cos(t * math.tau / sides), h, max(r, 1e-4) * math.sin(t * math.tau / sides))) for t in range(sides)] for r, h in profile]
    skin(p, mat, rows)


def pipe(p, mat, points, r, sides=8, step=0.0):
    skin(p, mat, around(curve(points, step) if step else points, r, sides))


def capped(p, mat, rings, middle, cap=True):
    """Outlines one within the next, the last one shut; nothing behind. All of it faces away from `middle`."""
    slot, vs, middle = p._slot(mat), [[p.bm.verts.new(q) for q in r] for r in rings], Vector(middle)
    faces = [p.bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k])) for a, b in zip(vs, vs[1:]) for k in range(len(a))]
    if cap:
        last, n = vs[-1], len(vs[-1])
        faces += [p.bm.faces.new((last[k], last[k + 1], last[n - 2 - k], last[n - 1 - k])) for k in range(n // 2 - 1)]
    for f in faces:
        f.material_index, f.smooth = slot, True
        c = f.calc_center_median()
        p.inward.append((f, c + (c - middle) * 5))


def spot(a, r, x=0.0):
    """On the tube: `a` radians round it from the sun's side towards the ring's middle."""
    return Vector((x, r * math.cos(a), r * math.sin(a)))


def stood(a, r, x=0.0):
    """A place on the tube for things that lie flat on it: z away from the axis, x along it."""
    out, way = spot(a, 1.0), Vector((1, 0, 0))
    m = Matrix((way, out.cross(way), out)).transposed().to_4x4()
    m.translation = spot(a, r, x)
    return m


def bent(p, mat, x0, x1, a0, a1, r, thick, n=4, soft=0.014, plain=False):
    """A sheet that goes part of the way round, its rim rolled under."""
    def line(s, h):
        t = s / r
        there = [spot(a0 + t + (a1 - a0 - 2 * t) * k / n, h, x0 + s) for k in range(n + 1)]
        return there + [spot(a0 + t + (a1 - a0 - 2 * t) * k / n, h, x1 - s) for k in range(n, -1, -1)]
    mid = (a0 + a1) / 2
    capped(p, mat, [line(0, r - thick), line(soft * 1.4, r)] if plain else [line(0, r - thick), line(0, r - soft), line(soft * 1.2, r)], spot(mid, r * 0.55, (x0 + x1) / 2))


def lay_on(p, where, name, high, fine=0.25, lift=0.004, reach=0.4, tree=None):
    """A mark laid over whatever is there already, `where` it would lie if that were flat, facing +z."""
    tree = tree or BVHTree.FromBMesh(p.bm)
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, n = high * shape, (where.to_3x3() @ Vector((0, 0, 1))).normalized()
    nu, nv, slot, vs = max(1, round(wide / fine)), max(1, round(high / fine)), p._slot("mark"), []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            c = where @ Vector(((i / nu - 0.5) * wide, (j / nv - 0.5) * high, 0))
            hit = tree.ray_cast(c + n * reach, -n, reach * 2)[0]
            if hit is None:
                print(f"{p.name}: {name} has nothing under it at {tuple(round(v, 2) for v in c)}", flush=True)
            row.append(p.bm.verts.new((hit if hit is not None else c) + n * lift))
        vs.append(row)
    for j in range(nv):
        for i in range(nu):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([vs[b][a] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [(a * 0.004, b * 0.004) for a, b in q])  # never looked up on the page
            p.inward.append((f, f.calc_center_median() + n))
            for l, (a, b) in zip(f.loops, q):
                l[p.marked].uv = (u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv)


def nut(p, where, r=0.014, mat="ring_alu"):
    spun(p, mat, where, [(r * 1.35, 0), (r * 1.2, r * 1.2)], 6)


# --- the tube ------------------------------------------------------------------------------------------------

SIXTH = math.tau / 6


def sector(name, seed, kind):
    """A sixth of the way round, one bay long, its middle at +y: six panels that are black so that they give their heat to the dark, on a dark core."""
    p, q = Raw(name), random.Random(seed)
    half, r = BAY / 2 - 0.02, TUBE
    n = 6
    rows = [[spot(-SIXTH / 2 + SIXTH * k / n, r - 0.10, x) for k in range(n + 1)] for x in (-BAY / 2, BAY / 2)]
    slot = p._slot("ring_core")
    vs = [[p.bm.verts.new(c) for c in row] for row in rows]
    for k in range(n):
        f = p.bm.faces.new((vs[0][k], vs[0][k + 1], vs[1][k + 1], vs[1][k]))
        f.material_index, f.smooth = slot, True
        p.lay(f, [(0, 0), (0.004, 0), (0.004, 0.004), (0, 0.004)])  # it is seen through a gap a finger wide
        p.inward.append((f, f.calc_center_median() * 3))
    long, gap = 2 * half / 3, 0.022
    for i in range(3):
        for j in range(2):
            x0, a0 = -half + i * long, -SIXTH / 2 + j * SIXTH / 2
            gone = kind == "gone" and (i, j) == (1, 1)
            if gone:
                # What is under it: tape laid side by side, as it was wound, and bands over that.
                for k in range(15):
                    a = a0 + 0.03 + (SIXTH / 2 - 0.06) * (k + 0.5) / 15
                    w = stood(a, r - 0.085 + q.uniform(-0.004, 0.004), x0 + long / 2)
                    bx(p, "ring_tape", w, (long - 0.06, 0.118, 0.026), 0.007)
                for x in (0.55, 1.75, 3.1):
                    bent(p, "ring_band", x0 + x, x0 + x + 0.16, a0 + 0.02, a0 + SIXTH / 2 - 0.02, r - 0.052, 0.03, 3, 0.004)
                for x in (0.18, long - 0.18):
                    for a in (a0 + 0.07, a0 + SIXTH / 2 - 0.07):
                        nut(p, stood(a, r - 0.075, x0 + x) @ at(0, 0, 0, 0, -FACE), 0.022, "ring_alu")
                continue
            new = kind == "new" and (i, j) == (2, 0)
            off = q.uniform(-0.007, 0.007) + (0.012 if new else 0)
            mat = "ring_black2" if new else "ring_black"
            bent(p, mat, x0 + gap / 2, x0 + long - gap / 2, a0 + gap / 2 / r, a0 + SIXTH / 2 - gap / 2 / r, r + off, 0.07)
            for k in (0.27, 0.5, 0.73):  # pressed in, so that it does not drum
                a, s = a0 + SIXTH / 2 * k, 0.034 / r
                bent(p, mat, x0 + 0.42, x0 + long - 0.42, a - s, a + s, r + off + 0.016, 0.02, 2, 0.014, plain=True)
            for x in (0.13, long - 0.13):
                for a in (a0 + 0.045, a0 + SIXTH / 2 - 0.045):
                    w = stood(a, r + off, x0 + x)
                    capped(p, "ring_alu", [[w @ Vector((x_ * u, y_ * u, h)) for x_, y_ in ((-0.065, -0.05), (0.065, -0.05), (0.065, 0.05), (-0.065, 0.05))] for u, h in ((1, -0.002), (0.88, 0.009))], w @ Vector((0, 0, -0.3)))
            if not new:
                lay_on(p, stood(a0 + SIXTH / 2 * (0.12 if j else 0.88), r + off, x0 + long - 0.75), f"p{(seed * 3 + i * 2 + j) % 8}", 0.16, 0.2)
            else:
                lay_on(p, stood(a0 + SIXTH / 4, r + off, x0 + 1.0), "new", 0.17, 0.2)
    if kind == "hatch":
        w = stood(-SIXTH / 4, r + 0.004, 0.3)
        for d, wide, tall, mat in ((0.0, 1.16, 0.86, "ring_frame2"), (0.045, 1.02, 0.72, "ring_frame")):
            loft(p, mat, w, [(wide, tall, 0.26, d), (wide, tall, 0.26, d + 0.035), (wide - 0.03, tall - 0.03, 0.245, d + 0.045)], n=4)
        for x in (-0.30, 0.30):  # hinges, and a bar across to turn it by
            bx(p, "ring_alu", w @ at(x, 0.40, 0.085), (0.11, 0.17, 0.03), 0.004)
            pipe(p, "ring_alu", [w @ Vector((x - 0.075, 0.455, 0.10)), w @ Vector((x + 0.075, 0.455, 0.10))], 0.021, 7)
        pipe(p, "ring_red", [w @ Vector(c) for c in ((-0.22, -0.18, 0.08), (-0.21, -0.18, 0.15), (-0.16, -0.18, 0.165), (0.16, -0.18, 0.165), (0.21, -0.18, 0.15), (0.22, -0.18, 0.08))], 0.017, 7)
        lay_on(p, w @ at(0.0, 0.10, 0.09), "lap", 0.17, 0.4)
        for k in range(10):
            a = math.tau * k / 10
            nut(p, w @ at(0.55 * math.cos(a), 0.40 * math.sin(a), 0.03, 0, -FACE), 0.011)
    return p.done()


def cap():
    """The end of a tube, at +x: it draws in, and the cables come out of a plate."""
    p = Raw("Cap")
    x = BAY * 3
    spun(p, "ring_black", at(x, 0, 0, 0, 0, -90), [(TUBE - 0.10, -0.05), (TUBE + 0.01, -0.05), (TUBE + 0.03, 0.02), (TUBE - 0.02, 0.10), (3.05, 0.56), (2.98, 0.62)], 48)
    spun(p, "ring_frame2", at(x, 0, 0, 0, 0, -90), [(3.0, 0.50), (3.02, 0.63), (2.96, 0.68), (0.9, 0.68), (0.86, 0.74), (0.0, 0.74)], 40)
    for k in range(24):
        a = math.tau * (k + 0.5) / 24
        nut(p, at(x + 0.68, 2.80 * math.cos(a), 2.80 * math.sin(a), 0, 0, -90), 0.034)
    for k in range(9):  # knees from the plate to the cone
        a = math.tau * k / 9
        w = Matrix.Rotation(a, 4, "X") @ at(x, 0, 0)
        pierced(p, "ring_frame2", w, [(0.12, 3.86), (0.60, 3.02), (0.66, 3.02), (0.62, 3.40), (0.20, 3.96)], [], 0.03, 0.004, edge="ring_frame2")
    return p.done()


# --- the frame -----------------------------------------------------------------------------------------------

LONGS = [math.radians(d) for d in (45, 135, 225, 315)]  # where the four long ones go, round from the sun


def hoop_frame():
    """One of the seven: a ring of two flanges and a web between with holes in it, and the slings in which the tube hangs from it."""
    p = Raw("Hoop")
    n = 32
    for r, t in ((INNER, 0.022), (OUTER - 0.022, 0.022)):
        rows = [[spot(a, r_, x) for x, r_ in ((-0.15, r), (0.15, r), (0.15, r + t), (-0.15, r + t))] for a in (math.tau * k / n for k in range(n))]
        skin(p, "ring_frame", rows, loop=True)
    holes = []
    for k in range(20):
        a = math.tau * (k + 0.5) / 20
        holes.append([(m * math.cos(a) - s * math.sin(a), m * math.sin(a) + s * math.cos(a)) for m, s in ((4.31 + v, u) for u, v in rounded(0.86, 0.21, 0.10, 1))])
    web = [(4.485 * math.cos(math.tau * k / n), 4.485 * math.sin(math.tau * k / n)) for k in range(n)]
    pierced(p, "ring_frame", at(0, 0, 0, 90), web, [[(4.135 * math.cos(math.tau * k / n), 4.135 * math.sin(math.tau * k / n)) for k in range(n)], *holes], 0.02, 0, edge="ring_frame")
    for a in LONGS:  # shoes the long ones are bolted in
        w = stood(a, OUTER + 0.09, 0)
        bx(p, "ring_frame2", w, (0.40, 0.34, 0.20), 0.003)
        for x in (-0.14, 0.14):
            for y in (-0.12, 0.12):
                nut(p, w @ at(x, y, 0.10, 0, -FACE), 0.020)
    # The burst goes to -z. A strap goes round behind the tube on either side of the hoop, and both its ends come round to this side and are held.
    for s in (-1, 1):
        x = s * 0.40
        a0, a1 = math.radians(66), math.radians(-246)
        line = [a0 + (a1 - a0) * k / 30 for k in range(31)]
        rows = []
        for k, a in enumerate(line):
            t = min(k, 30 - k)
            r = TUBE + 0.035 + max(0, 3 - t) * 0.055  # towards its ends it leaves the tube for the lug
            rows.append([spot(a, r_, x + dx) for dx, r_ in ((-0.13, r), (0.13, r), (0.135, r + 0.012), (0.125, r + 0.024), (-0.125, r + 0.024), (-0.135, r + 0.012))])
        skin(p, "ring_sling", rows)
        for e, way in ((a0, 1), (a1, -1)):
            w = stood(e + way * 0.035, OUTER - 0.27, x)
            bx(p, "ring_alu", w, (0.36, 0.30, 0.09), 0.012)
            pipe(p, "ring_bare", [w @ Vector((-0.21, 0.02, 0.05)), w @ Vector((0.21, 0.02, 0.05))], 0.035, 8)
            for k in range(4):  # turns of twine, where somebody did not trust the seam
                a = e - way * (0.035 + 0.013 * k)
                r = TUBE + 0.035 + max(0, 3 - (0.035 + 0.013 * k) / (abs(a1 - a0) / 30)) * 0.055
                skin(p, "ring_twine", around([spot(a, r + 0.036, x - 0.145), spot(a, r + 0.036, x + 0.145)], 0.012, 5))
            # From the lug to the web of the hoop.
            pierced(p, "ring_frame2", stood(e + way * 0.035, OUTER - 0.27, 0) @ at(0, 0.0, 0, 0, FACE), [(s * 0.0, -0.03), (s * 0.52, -0.03), (s * 0.52, 0.03), (s * 0.24, 0.16), (0, 0.16)], [], 0.03, 0.004, edge="ring_frame2")
    # Blocks of something that lets no warmth by, between tube and strap.
    for s in (-1, 1):
        for k in range(9):
            a = math.radians(40 - 26 * (k + 1.5))
            bx(p, "ring_band", stood(a, TUBE + 0.014, s * 0.40), (0.34, 0.16, 0.05), 0)
    lay_on(p, stood(math.radians(-14), OUTER, 0), "sling", 0.13, 0.5)
    return p.done()


def truss_rod(p, mat, a, b, r, sides=6):
    """A rod between two eyes, with something in the middle to draw it tight by."""
    a, b = Vector(a), Vector(b)
    pipe(p, mat, [a, b], r, sides)
    w = aim(a, b)
    spun(p, "ring_alu", w, [(r, -0.16), (r * 2.1, -0.12), (r * 2.1, 0.12), (r, 0.16)], 6)


def bay():
    """What goes from one hoop to the next: four long ones with their crossings, and rods that keep it from leaning."""
    p = Raw("Bay")
    r = OUTER + 0.09
    ends = [-BAY / 2 + 0.2, BAY / 2 - 0.2]
    for a in LONGS:
        pipe(p, "ring_frame", [spot(a, r, ends[0]), spot(a, r, ends[1])], 0.095, 10)
        for x in (-BAY / 6, BAY / 6):
            spun(p, "ring_frame2", at(x, 0, 0) @ aim(spot(a, r, -1), spot(a, r, 1)), [(0.096, -0.10), (0.125, -0.09), (0.125, 0.09), (0.096, 0.10)], 10)
    for j in (1, 2, 3):  # on the sides away from the walk
        a, b = LONGS[j - 1], LONGS[j]
        for s in (-1, 1):
            truss_rod(p, "ring_alu", spot(a, r, s * ends[1]), spot(b, r, -s * ends[1]), 0.022)
    # A pipe that goes all along, and the run of leads beside it, on brackets.
    pipe(p, "ring_alu", [spot(math.radians(52), OUTER + 0.13, -BAY / 2), spot(math.radians(52), OUTER + 0.13, BAY / 2)], 0.048, 8)
    for d in (55.0, 56.1, 57.0):
        q = random.Random(d)
        pipe(p, "ring_lead", [spot(math.radians(d + q.uniform(-0.25, 0.25) * math.sin(math.pi * k / 8)), OUTER + 0.09, -BAY / 2 + BAY * k / 8) for k in range(9)], 0.024, 6)
    for x in (-BAY / 3, 0, BAY / 3):
        bx(p, "ring_frame2", stood(math.radians(54.2), OUTER + 0.055, x), (0.06, 0.62, 0.035), 0.004)
        pipe(p, "ring_frame2", [spot(math.radians(54.2), OUTER + 0.05, x), spot(math.radians(46), OUTER + 0.05, x)], 0.02, 6)
    return p.done()


def depth(x):
    """How far out the round hoop lies from a straight length."""
    return OUT_BY - math.sqrt(BAND * BAND - x * x)


STRIPS = (-1.08, -0.36, 0.36, 1.08)


def post(k):
    """A post between frame and hoop, the k-th from the middle: two legs, a shoe that the four bands lie in, and what keeps the legs apart."""
    p = Raw(f"Post{k}")
    z = depth(k * BAY)
    for s in (-1, 1):
        a = Vector((0, s * 2.05, -math.sqrt((OUTER + 0.02) ** 2 - 2.05 ** 2)))
        b = Vector((0, s * 1.02, z + 0.26))
        way = (b - a).normalized()
        pipe(p, "ring_frame", [a, b], 0.125 if k < 3 else 0.10, 12)
        for c, d in ((a, way), (b, -way)):
            spun(p, "ring_frame2", aim(c, c + d * 0.01), [(0.24, -0.03), (0.24, 0.02), (0.15, 0.06), (0.135, 0.20), (0.126, 0.21)], 12)
        if k < 3:
            for m, n in ((0.22, 0.62), (0.62, 0.22)):
                if s > 0:
                    c, d = a.lerp(b, m), a.lerp(b, n)
                    pipe(p, "ring_frame", [c, Vector((0, -d.y, d.z))], 0.045, 7)
    # The shoe: a trough across, its lips over the edges of the bands, and a cushion that lets them creep.
    bx(p, "ring_frame2", at(0, 0, z + 0.20), (0.54, 3.02, 0.10), 0.015)
    for x in (-0.20, 0.20):
        bx(p, "ring_frame2", at(x, 0, z + 0.28), (0.04, 2.7, 0.12), 0.006)
    for y in STRIPS:
        bx(p, "ring_lead", at(0, y, z + 0.115), (0.62, 0.68, 0.07), 0.01)
        for s in (-1, 1):
            bx(p, "ring_alu", at(0, y + s * 0.346, z + 0.02), (0.50, 0.026, 0.24), 0.005)
    return p.done()


def girth(k):
    """The hoop itself along one bay, the k-th from the middle: four flat bands of old fibre, and the rods from post to post. Of the last there is
    only the stretch to the next length."""
    p = Raw(f"Girth{k}")
    last = 3 * BAY
    x0, x1 = (k * BAY, (k + 1) * BAY) if k < 3 else (last, BAND * math.sin(math.radians(15)))
    n = 6 if k < 3 else 2
    for y in STRIPS:
        rows = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            c, out = Vector((x, y, depth(x))), Vector((x, 0, -math.sqrt(BAND * BAND - x * x))).normalized()
            rows.append([c + Vector((0, u, 0)) + out * v for u, v in ((-0.31, -0.035), (0.31, -0.035), (0.32, -0.02), (0.32, 0.02), (0.31, 0.035), (-0.31, 0.035), (-0.32, 0.02), (-0.32, -0.02))])
        skin(p, "ring_band", rows, ends=False)
        if k == 0:  # where one band was laid on the next, and bound
            for x in (4.2, 5.0, 5.8):
                c = Vector((x, y, depth(x)))
                bx(p, "ring_twine", at(*c, 1.8), (0.11, 0.70, 0.105), 0.02)
    if k < 3:
        for s in (-1, 1):  # crossed, from the foot of one post to the head of the next
            y0, y1 = s * 2.05, s * 1.02
            foot = -math.sqrt((OUTER + 0.02) ** 2 - 2.05 ** 2) - 0.25
            truss_rod(p, "ring_alu", (x0, y0, foot), (x1, y1, depth(x1) + 0.42), 0.022)
            if k < 2:
                truss_rod(p, "ring_alu", (x1, y0, foot), (x0, y1, depth(x0) + 0.42), 0.022)
    return p.done()


def outrigger():
    """What holds a blind's rail off the frame, on both sides, and lets it slide a little as it warms."""
    p = Raw("Outrigger")
    for s in (-1, 1):
        a, b, c = spot(LONGS[0] if s > 0 else LONGS[3], OUTER + 0.12), spot(math.radians(96) * s, OUTER + 0.03), Vector((0, OFF - 0.24, s * RAIL))
        for q, r in ((a, 0.075), (b, 0.055)):
            pipe(p, "ring_frame", [q, c], r, 9)
            spun(p, "ring_frame2", aim(q, q + (c - q).normalized() * 0.01), [(0.15, -0.02), (0.15, 0.03), (r + 0.02, 0.07), (r + 0.004, 0.16)], 9)
        bx(p, "ring_frame2", at(0, OFF - 0.20, s * RAIL), (0.34, 0.10, 0.36), 0.01)
        for x in (-0.12, 0.12):
            for z in (-0.145, 0.145):
                nut(p, at(x, OFF - 0.15, s * RAIL + z), 0.016)
        pipe(p, "ring_alu", [a.lerp(c, 0.55), b.lerp(c, 0.45)], 0.026, 6)
    return p.done()


def rail():
    """A bay of the rail that a blind rides on: a box with a slot along its inner side, for rollers. Its middle at nought, its slot at +z."""
    p = Raw("Rail")
    sec = [(-0.13, -0.11), (0.13, -0.11), (0.13, -0.035), (0.05, -0.035), (0.05, 0.035), (0.13, 0.035), (0.13, 0.11), (-0.13, 0.11)]
    skin(p, "ring_frame", [[Vector((x, y, z)) for z, y in sec] for x in (-BAY / 2 + 0.006, BAY / 2 - 0.006)])
    for s in (-1, 1):
        bx(p, "ring_alu", at(s * (BAY / 2 - 0.17), 0, -0.137), (0.30, 0.16, 0.016), 0.003)
        for x in (0.08, 0.25):
            nut(p, at(s * (BAY / 2 - x), 0, -0.144, 0, -FACE, 0), 0.013)
    pipe(p, "ring_bright", [Vector((-BAY / 2, LINE[0], LINE[1])), Vector((BAY / 2, LINE[0], LINE[1]))], 0.0125, 8)
    for k in range(6):
        bx(p, "ring_frame2", at(-BAY / 2 + (k + 0.5) * BAY / 6, LINE[0] - 0.004, LINE[1] - 0.012), (0.05, 0.034, 0.024), 0.003)
    return p.done()


def rack():
    """A bay of the slotted strip that the bar's pawl drops into. It lies along the outer side of the lower rail."""
    p = Raw("Rack")
    n = 41
    holes = [[(-BAY / 2 + BAY * (k + 0.5) / n + u, v) for u, v in ((-0.055, -0.03), (0.055, -0.03), (0.055, 0.03), (-0.055, 0.03))] for k in range(n)]
    pierced(p, "ring_bare", at(0, 0, 0), [(-BAY / 2, -0.055), (BAY / 2, -0.055), (BAY / 2, 0.055), (-BAY / 2, 0.055)], holes, 0.016, 0, edge="ring_bare")
    return p.done()


# --- between two lengths ------------------------------------------------------------------------------------

def wrist():
    """The corner between two lengths, seen from the corner itself: x along the ring, z in towards the ring's middle. Eighteen cables, and a block of
    copper on each where two ends are pressed together; and the frame's own hinge."""
    p, q = Raw("Wrist"), random.Random(12)
    c, s = math.cos(math.radians(15)), math.sin(math.radians(15))
    ends = {}
    for side in (-1, 1):
        way, into = Vector((side * c, 0, s)), Vector((-side * s, 0, c))
        ends[side] = lambda e, y, back, way=way, into=into: way * (0.955 + back) + into * e + Vector((0, y, 0))
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        r = 2.28 if k % 2 else 1.72
        y, e = r * math.cos(a), r * math.sin(a)
        l1, r1 = ends[-1](e, y, 0, ), ends[1](e, y, 0)
        gap = (r1 - l1).length
        bow = Vector((0, math.cos(a), math.sin(a))) * (0.10 + 0.05 * q.random())
        mid = (l1 + r1) / 2 + bow
        pipe(p, "ring_lead", [ends[-1](e, y, 0.05), l1, *([l1.lerp(mid, 0.45) + bow * 0.35] if gap > 1.0 else []), mid, *([mid.lerp(r1, 0.55) + bow * 0.35] if gap > 1.0 else []), r1, ends[1](e, y, 0.05)], 0.150, 8, 0.34 if gap > 1.0 else 0.26)
        for side in (-1, 1):
            w = aim(ends[side](e, y, 0.02), ends[side](e, y, -0.02))
            spun(p, "ring_frame2", w, [(0.215, -0.02), (0.215, 0.07), (0.152, 0.105)], 9)
        w = aim(l1, r1)
        w.translation = mid
        w = w @ Matrix.Rotation(-a, 4, "Y")
        long = min(0.62, gap * 0.62)
        for d in (-1, 1):
            bx(p, "ring_copper", w @ at(0, 0, d * 0.098), (0.36, long, 0.17), 0.012)
        for x in (-0.135, 0.135):
            for v in (-0.36, 0.36):
                pipe(p, "ring_alu", [w @ Vector((x, v * long, -0.215)), w @ Vector((x, v * long, 0.215))], 0.021, 5)
    # The hinge, above and below.
    for y in (-1, 1):
        eyes = []
        for side in (-1, 1):
            foot, eye = ends[side](0, y * 4.36, 0.62), Vector((0, y * 4.36, 0.0))
            loft(p, "ring_frame2", aim(foot, eye) @ at(0, 0, 0, 0, -90), [(0.44, 0.13, 0.03, -(eye - foot).length / 2), (0.36, 0.13, 0.03, (eye - foot).length / 2 + 0.05)], n=1)
            eyes.append(foot)
        spun(p, "ring_bare", at(0, y * 4.36, 0), [(0.0, -0.19), (0.10, -0.19), (0.11, -0.17), (0.11, 0.17), (0.10, 0.19), (0, 0.19)], 14)
        spun(p, "ring_frame2", at(0, y * 4.36, 0), [(0.21, -0.12), (0.22, -0.10), (0.22, 0.10), (0.21, 0.12), (0.11, 0.125)], 16)
    return p.done()


# --- a blind ------------------------------------------------------------------------------------------------

LINE = (0.080, 0.146)  # the thin tube the blinds are laced to: how far above the middle of its rail, and how far in from it
LACES = [-PANEL / 2 + PANEL * (k + 0.5) / 5 for k in range(5)]


def drawn(u, v, seed):
    """How far the cloth stands off flat at a place on it (u along, v across, metres), toward the sun; and how far its hem is drawn in there.
    It is pulled one way only, by the bar, so it lies in long shallow waves along that way; it keeps the bends of the roller across it."""
    q = Vector((seed * 7.3, seed * 2.1, 0.0))
    held = 1 - (abs(u) / (PANEL / 2)) ** 4  # flat at each spreader
    wave = (noise.noise(Vector((u * 0.10, v * 0.75, 1)) + q) * 0.150 + noise.noise(Vector((u * 0.22, v * 2.1, 2)) + q) * 0.055) * held
    rim = max(0.0, (abs(v) - (WIDE / 2 - 0.9)) / 0.9)
    lace = min(abs(u - x) for x in LACES)
    pucker = math.cos(min(1.0, lace / 0.6) * math.pi) * 0.030 * rim ** 1.5
    bend_ = 0.0
    for k in range(6):  # where it was bent round the roller, a little further apart each turn
        x = -2.75 + k * 0.98 + 0.12 * noise.noise(Vector((k * 3.1, 0, 5)) + q) + 0.05 * noise.noise(Vector((v * 0.6, k, 6)) + q)
        bend_ += 0.042 * max(0.0, 1 - abs(u - x) / 0.34) ** 1.6
    return wave + pucker + bend_, rim ** 2 * 0.10 * min(1.0, lace / 0.45) ** 2


def fine_of(u, v, seed):
    """And what is too small for the coarse one: creases where it has been handled and folded, and the stitches' pull along every strip."""
    q = Vector((seed * 3.7, seed * 9.1, 0.0))
    a = 1 - abs(noise.noise(Vector((u * 1.15, v * 1.15, 3)) + q)) * 2.4
    b = 1 - abs(noise.noise(Vector((u * 2.7 + v * 0.6, v * 2.4, 4)) + q)) * 2.4
    c = noise.noise(Vector((u * 7.0, v * 7.0, 5)) + q)
    big = 0.55 + 0.45 * noise.noise(Vector((u * 0.4, v * 0.4, 9)) + q)
    out = (max(0.0, a) ** 5 * 0.034 + max(0.0, b) ** 6 * 0.014) * big + c * 0.0016
    for w, along, off in ((u, v, 0.75), (v, u, 0.0)):  # thread that was drawn tighter than the cloth: it is gathered to both sides of every strip
        d = abs((w + off + 0.75) % 1.5 - 0.75)
        s = 1 if (w + off + 0.75) % 1.5 > 0.75 else -1
        much = 0.35 + 0.95 * max(0.0, noise.noise(Vector((along * 0.7, round((w - s * d) * 2) * 3.1 + s, 6)) + q) + 0.25)
        out += 0.0035 * (d < 0.034) + gather(along, s + round(w - s * d, 1), q) * 0.0125 * much * math.exp(-d / 0.13) * min(1.0, d / 0.04)
    d = PANEL / 2 - abs(u)
    out += gather(v, math.copysign(7.0, u), q) * 0.017 * math.exp(-d / 0.20) * min(1.0, d / 0.05)
    # And from every lacing the pull goes out like the ribs of a fan.
    for x in LACES:
        a, b = u - x, WIDE * 0.4925 - abs(v)
        r = math.hypot(a, b)
        if r < 1.5:
            t = math.atan2(a, max(b, 0.0) + 0.02)
            out += 0.030 * math.cos(t * 6.5 + 2.2 * noise.noise(Vector((x, seed, r * 1.2)))) * math.exp(-r / 0.36) * min(1.0, r / 0.10) - 0.020 * math.exp(-r / 0.10)
    return out


def gather(along, which, q):
    """Small folds across a seam, no two as far apart as the next; 1 at most."""
    return math.sin(along * 37.0 + 5.0 * noise.noise(Vector((along * 1.6, which * 1.7, 8)) + q))


def cloth(name, seed, fine, kind="plain"):
    """Six metres of blind: nine across and a curtain down from either hem, since the sun stands a little to one side. Facing +y."""
    p = Raw(name + ("High" if fine else ""))
    slot = p._slot("ring_cloth")
    nu, nv, nc = (300, 450, 13) if fine else (14, 22, 3)
    us = [PANEL * (i / nu - 0.5) for i in range(nu + 1)]
    top = [WIDE * 0.985 * (j / nv - 0.5) for j in range(nv + 1)]
    flat = [(-1, c) for c in range(nc, 0, -1)] + [(0, v) for v in top] + [(1, c) for c in range(1, nc + 1)]
    hem = 0.24

    def spot_(u, w):
        s, v = w
        if s == 0:
            y, into = drawn(u, v, seed)
            if fine:
                y += fine_of(u, v, seed)
            return Vector((u, OFF + 0.02 + y, v - math.copysign(into, v))), v
        d = hem * v / nc
        y, into = drawn(u, s * WIDE * 0.4925, seed)
        t = d / hem
        fold = (0.020 * math.sin(u * 5.1 + seed) + 0.011 * math.sin(u * 11.7 + seed * 2)) * 4 * t * (1 - t)
        off = (fine_of(u, s * (WIDE * 0.4925 - d), seed) * (1 - t) if fine else 0.0)
        # It goes down under the lacing and out again to the rail, like a gutter: what sun comes in between the two ends in it, and not on the tube.
        return Vector((u, (OFF + 0.02 + y + off) * (1 - t ** 0.6) + (OFF - 0.20) * t ** 0.6 + fold, s * ((WIDE * 0.4925 - into) * (1 - t) + (RAIL - 0.195) * t))), s * (WIDE * 0.4925 + d)

    rows = [[spot_(u, w) for u in us] for w in flat]
    vs = [[p.bm.verts.new(c) for c, _ in row] for row in rows]
    for j in range(len(flat) - 1):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [(us[a], rows[b][a][1]) for b, a in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))])
            out = Vector((0, 1, 0)) if nc <= j < nc + nv else Vector((0, 1, -0.6 if j < nc else 0.6))
            p.inward.append((f, f.calc_center_median() + out))
    if not fine:
        strip(p, seed, kind)
    return p.done()


def strip(p, seed, kind):
    """What is stuck on it: a strip that has let go at one end, a patch; and the rings along both hems by which it is laced to its rail."""
    q = random.Random(seed)
    for s in (-1, 1):
        for u in LACES:
            y, into = drawn(u, s * WIDE * 0.4925, seed)
            a = Vector((u, OFF + 0.022 + y, s * (WIDE * 0.4925 - 0.04)))
            spun(p, "ring_alu", at(*a, 0, 0), [(0.037, -0.002), (0.036, 0.007), (0.028, 0.010), (0.018, 0.007), (0.017, -0.002)], 14)  # a ring, with a hole that the cord goes down
            spun(p, "ring_core", at(*a, 0, 0), [(0.0175, 0.0015), (0, 0.0015)], 14)
            b = Vector((u + q.uniform(-0.05, 0.05), OFF + LINE[0] + 0.018, s * (RAIL - LINE[1])))  # over the tube along the rail, and back
            pipe(p, "ring_twine", [a + Vector((0.007, -0.004, 0)), a + Vector((0.008, 0.016, s * 0.012)), a.lerp(b, 0.5) + Vector((0.02, 0.02, 0)), b, b + Vector((0, -0.022, s * 0.012)), b + Vector((0, -0.036, -s * 0.010)), a.lerp(b, 0.5) + Vector((-0.024, 0.006, 0)), a + Vector((-0.008, 0.017, s * 0.012)), a + Vector((-0.007, -0.004, 0))], 0.0075, 5)
    if kind in ("torn", "patched"):  # the end of one strip has come away and stands a hand's breadth off it
        x, v0, rows = -0.75, 1.2, []
        for k in range(15):
            t = k / 14
            a = t * 0.95
            v = v0 + math.sin(a) * 0.62
            y, _ = drawn(x, v, seed)
            h = (1 - math.cos(a)) * 0.34 + 0.006
            c = Vector((x + 0.10 * t * t, OFF + 0.02 + y + h, v))
            lean = 0.5 * t * t  # it turns as it lifts
            rows.append([c + Vector((u, u * lean, 0)) for u in (-0.034, 0.034)] + [c + Vector((u, u * lean + 0.002, 0.002)) for u in (0.034, -0.034)])
        skin(p, "ring_strip", rows)
    if kind == "patched":
        for u, v, w, h, t in ((1.35, -1.9, 0.62, 0.44, 8), (1.72, -1.55, 0.30, 0.38, -14), (-2.05, 2.7, 0.40, 0.40, 3)):
            y, _ = drawn(u, v, seed)
            n = 4
            slot = p._slot("ring_strip")
            c, d = math.cos(math.radians(t)), math.sin(math.radians(t))
            vs = [[None] * (n + 1) for _ in range(n + 1)]
            for i in range(n + 1):
                for j in range(n + 1):
                    a, b = (i / n - 0.5) * w, (j / n - 0.5) * h
                    x, z = u + a * c - b * d, v + a * d + b * c
                    vs[j][i] = p.bm.verts.new((x, OFF + 0.034 + drawn(x, z, seed)[0], z))
            for i in range(n):
                for j in range(n):
                    f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
                    f.material_index, f.smooth = slot, True
                    p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))


def spreader():
    """Between one breadth and the next: a thin tube from rail to rail with a wheel in each slot."""
    p = Raw("Spreader")
    pipe(p, "ring_alu", [Vector((0, OFF - 0.035, -RAIL + 0.10)), Vector((0, OFF - 0.035, RAIL - 0.10))], 0.040, 10)
    for s in (-1, 1):
        bx(p, "ring_frame2", at(0, OFF - 0.03, s * (RAIL - 0.17)), (0.20, 0.10, 0.10), 0.01)
        for x in (-0.06, 0.06):
            spun(p, "ring_bare", at(x, OFF, s * (RAIL - 0.095), 0, FACE), [(0.0, -0.03), (0.030, -0.03), (0.030, 0.03), (0.0, 0.03)], 10)
    for z in [-3.9 + 1.3 * k for k in range(7)]:  # stitched on
        bx(p, "ring_strip", at(0, OFF - 0.045, z), (0.10, 0.10, 0.22), 0.008)
    # Where one breadth is lapped on the next: a tape down the join.
    skin(p, "ring_strip", [[Vector((x, OFF + y, z)) for x, y in ((-0.075, 0.022), (-0.05, 0.034), (0.05, 0.034), (0.075, 0.022))] for z in (-WIDE * 0.4925, WIDE * 0.4925)], ends=False)
    return p.done()


def roll():
    """What is wound on the roller, thick as one metre here and drawn thinner by the game as it goes out; along z."""
    p, q = Raw("Roll"), random.Random(4)
    half, n, slot = WIDE * 0.4925, 36, p._slot("ring_cloth")
    rows = []
    for j in range(15):
        z = -half + 2 * half * j / 14
        rows.append([Vector(((1 + 0.012 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, z * 0.8)))) * math.cos(a), (1 + 0.012 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, z * 0.8)))) * math.sin(a), z)) for a in (math.tau * k / n for k in range(n))])
    vs = [[p.bm.verts.new(c) for c in r] for r in rows]
    for j in range(14):
        for k in range(n):
            m = (k + 1) % n
            f = p.bm.faces.new((vs[j][k], vs[j][m], vs[j + 1][m], vs[j + 1][k]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [((a * math.tau / n) + 10, rows[b][0].z) for a, b in ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))])
            p.inward.append((f, f.calc_center_median() * 5 - Vector((0, 0, f.calc_center_median().z * 4))))
    for s in (-1, 1):  # its ends: layer over layer, none quite flush with the next
        prof, r = [], 1.0
        while r > 0.34:
            d, t = q.uniform(-0.014, 0.014), q.uniform(0.045, 0.085)
            prof += [(r, half + d), (r - t + 0.006, half + d + q.uniform(-0.002, 0.002))]
            r -= t
        spun(p, "ring_strip", at(0, 0, 0, 0, FACE if s > 0 else -FACE), [*prof, (0.29, half - 0.05)], 20)
    return p.done()


def roller():
    """What the blind is wound on, at its middle: a shaft, a cheek at each end, and at the lower one the box with the spring in that keeps it taut."""
    p = Raw("Roller")
    pipe(p, "ring_frame2", [Vector((0, 0, -RAIL - 0.15)), Vector((0, 0, RAIL + 0.15))], 0.13, 14)
    for s in (-1, 1):
        z = s * (WIDE / 2 + 0.03)
        # Painted, for bare metal in the shade shows nothing but the dark it looks at. Six holes, to have less of it to turn; and its rim is rolled.
        disc = lambda x, y, r, n: [(x + r * math.cos(math.tau * k / n), y + r * math.sin(math.tau * k / n)) for k in range(n)]
        pierced(p, "ring_plate", at(0, 0, z), disc(0, 0, 1.225, 48), [disc(0, 0, 0.14, 14)] + [disc(0.76 * math.cos(a), 0.76 * math.sin(a), 0.225, 16) for a in (math.tau * (k + 0.5) / 6 for k in range(6))], 0.022, 0.003, edge="ring_plate")
        ring_ = [Vector((x, y, z)) for x, y in disc(0, 0, 1.232, 48)]
        pipe(p, "ring_bright", ring_ + ring_[:1], 0.020, 8)
        for k in range(6):
            a = math.tau * k / 6
            w = Matrix.Translation((0, 0, z + s * 0.016)) @ Matrix.Rotation(a, 4, "Z")
            loft(p, "ring_alu", w @ at(0.66, 0, 0), [(1.0, 0.10, 0.02, -0.012 * s), (0.96, 0.05, 0.015, 0.030 * s)], n=1)
        pierced(p, "ring_frame", at(0, 0, s * (RAIL + 0.08)), [(-0.30, -0.95), (0.55, -0.95), (0.55, -0.55), (0.17, 0.20), (-0.17, 0.20), (-0.30, -0.1)], [[(0.16 * math.cos(a) * 0.5, 0.16 * math.sin(a) * 0.5) for a in (math.tau * k / 10 for k in range(10))]], 0.05, 0.006, edge="ring_frame")
    spun(p, "ring_frame2", at(0, 0, -RAIL - 0.20, 0, -FACE), [(0.42, -0.03), (0.44, 0.0), (0.44, 0.22), (0.41, 0.26), (0.16, 0.27), (0.13, 0.32), (0, 0.32)], 24)
    for k in range(8):
        a = math.tau * k / 8
        nut(p, at(0.37 * math.cos(a), 0.37 * math.sin(a), -RAIL - 0.46, 0, -FACE), 0.016)
    return p.done()


# --- the walk, with up as up: x along it, y up from its top, z from its middle towards the tube -------------

HAND = -1.0  # where the handrail stands, and how high
HIGH = 1.0
SIX = 6.0


def walk():
    """Six metres of it, drawn along z so that boots wear it down its own middle: +x here is towards the handrail."""
    p = Raw("Walk")
    for k in range(3):
        z = -SIX / 2 + (k + 0.5) * SIX / 3
        bx(p, "ring_deck", at(0, -0.012, z), (2.04, 0.024, SIX / 3 - 0.012), 0.004)
        for x in (-0.94, -0.32, 0.32, 0.94):
            for e in (-1, 1):
                spun(p, "ring_alu", at(x, 0, z + e * (SIX / 6 - 0.07)), [(0.020, 0), (0.019, 0.004), (0, 0.006)], 7)
    for s in (-1, 1):  # a channel down each side, its lip a hand above the plate
        sec = [(1.10, 0.09), (1.06, 0.09), (1.055, 0.085), (1.055, -0.18), (1.00, -0.18), (1.00, -0.20), (1.10, -0.20)]
        skin(p, "ring_frame", [[Vector((s * x, y, z)) for x, y in sec] for z in (-SIX / 2 + 0.004, SIX / 2 - 0.004)])
    for z in (-2.0, 0.0, 2.0):
        bx(p, "ring_frame", at(0, -0.09, z), (2.0, 0.13, 0.05), 0.004)
    for x, y in ((0.62, -0.075), (0.69, -0.075)):
        pipe(p, "ring_lead", [Vector((x, y, -SIX / 2)), Vector((x + 0.02, y - 0.02, 0)), Vector((x, y, SIX / 2))], 0.022, 6)
    return p.done()


def handrail(name, ends=(True, True)):
    """Six metres of rail, along x. One hand has gone along it for years, always the same: it is bare where that was."""
    p = Raw(name)
    long, n, r = SIX, 10, 0.026
    for a0, a1, mat in ((-0.35, 2.3, "ring_bare"), (2.3, math.tau - 0.35, "ring_red")):
        steps = 4 if mat == "ring_bare" else 6
        slot = p._slot(mat)
        rows = [[p.bm.verts.new((x, HIGH + r * math.sin(a0 + (a1 - a0) * k / steps), HAND + r * math.cos(a0 + (a1 - a0) * k / steps))) for k in range(steps + 1)] for x in (-long / 2, -long / 6, long / 6, long / 2)]
        for a, b in zip(rows, rows[1:]):
            for k in range(steps):
                f = p.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                f.material_index, f.smooth = slot, True
                c = f.calc_center_median()
                p.inward.append((f, c + (c - Vector((c.x, HIGH, HAND))) * 5))
    for x in (-2.0, 0.0, 2.0):
        pipe(p, "ring_frame", [Vector((x, -0.12, HAND - 0.045)), Vector((x, HIGH - 0.16, HAND - 0.045)), Vector((x, HIGH - 0.035, HAND - 0.02))], 0.021, 8)
        bx(p, "ring_frame2", at(x, -0.02, HAND - 0.085), (0.14, 0.20, 0.05), 0.006)
        spun(p, "ring_alu", at(x, HIGH, HAND, 0, 0, 90), [(0.027, -0.030), (0.034, -0.026), (0.034, 0.026), (0.027, 0.030)], 9)
    pipe(p, "ring_twine", [Vector((-long / 2, 0.52, HAND - 0.045)), Vector((-1.0, 0.525, HAND - 0.045)), Vector((1.0, 0.515, HAND - 0.045)), Vector((long / 2, 0.52, HAND - 0.045))], 0.007, 5)
    return p.done()


def bearer():
    """What carries the walk at every hoop of the frame: a beam under it that goes on to the blind's strut, and a stay down to the hoop."""
    p = Raw("Bearer")
    strut, down = Vector((0, -0.27, 2.68)), Vector((0, -2.66, 5.10))
    skin(p, "ring_frame", [[Vector((x, -0.24 + y, z)) for x, y in ((-0.06, -0.075), (0.06, -0.075), (0.06, 0.045), (-0.06, 0.045))] for z in (-1.06, 1.20)])
    pipe(p, "ring_frame", [Vector((0, -0.26, 1.16)), strut], 0.05, 9)
    pipe(p, "ring_frame", [Vector((0, -0.30, -0.55)), down], 0.052, 9)
    pipe(p, "ring_frame2", [Vector((0, -0.30, 0.95)), Vector((0, -0.30, -0.55)).lerp(down, 0.42)], 0.032, 7)
    for c, way in ((strut, Vector((0, 0.50, -0.86))), (down, Vector((0, 0.39, -0.92)))):
        spun(p, "ring_frame2", aim(c, c + way * 0.01), [(0.12, -0.10), (0.13, -0.08), (0.13, 0.08), (0.12, 0.10)], 9)
    for x in (-0.5, 0.5):  # and to the rail beside it
        bx(p, "ring_frame2", at(x, 0.02, 1.10), (0.20, 0.30, 0.03), 0.004)
    return p.done()


def gate(name, number):
    """The end of the walk: bars, a plate, and the number of whoever is next door. It faces along x."""
    p = Raw(name)
    for z in (-1.02, 1.02):
        pipe(p, "ring_frame", [Vector((0, -0.10, z)), Vector((0, 1.80, z))], 0.045, 9)
    for y in (0.16, 1.02, 1.76):
        pipe(p, "ring_frame", [Vector((0, y, -1.02)), Vector((0, y, 1.02))], 0.030, 8)
    for k in range(9):
        z = -0.84 + k * 0.21
        pipe(p, "ring_frame", [Vector((0, 0.16, z)), Vector((0, 1.76, z))], 0.014, 6)
    side = 1 if number == "eleven" else -1
    w = at(side * 0.05, 1.32, 0, 90 * side)
    bx(p, "ring_plate", w, (0.86, 0.58, 0.012), 0.004)
    lay_on(p, w, number, 0.40, 1.0)
    return p.done()


def jaw():
    """Where the strap's end is held: two halves of copper on a stand, a red handle that lets go, and a cable from it that goes to the neighbour's wrist.
    The strap comes in from +x, at 1.15 above the walk."""
    p = Raw("Jaw")
    high = 1.15
    bx(p, "ring_frame", at(-0.16, 0.45, 0), (0.24, 0.94, 0.26), 0.012)
    bx(p, "ring_frame2", at(-0.16, 0.02, 0), (0.46, 0.05, 0.46), 0.008)
    for x in (-0.33, 0.01):
        for z in (-0.17, 0.17):
            nut(p, at(x, 0.045, z), 0.020)
    for y in (-1, 1):
        pierced(p, "ring_copper", at(-0.08, high, 0), [(-0.24, y * 0.012), (0.20, y * 0.012), *((0.20 - 0.0, y * 0.02),), (0.20, y * 0.26), (0.14, y * 0.31), (-0.18, y * 0.31), (-0.24, y * 0.26)], [], 0.34, 0.012, edge="ring_copper")
    for x in (-0.24, 0.02):
        for z in (-0.13, 0.13):
            pipe(p, "ring_alu", [Vector((x, high - 0.36, z)), Vector((x, high + 0.36, z))], 0.020, 6)
            nut(p, at(x, high + 0.31, z), 0.026)
    # The cam over the top of it, and what one takes hold of.
    pipe(p, "ring_bare", [Vector((0.02, high + 0.40, -0.20)), Vector((0.02, high + 0.40, 0.20))], 0.045, 10)
    for z in (-0.17, 0.17):
        bx(p, "ring_frame2", at(0.02, high + 0.37, z), (0.12, 0.16, 0.03), 0.004)
    pipe(p, "ring_red", [Vector((0.02, high + 0.40, -0.11)), Vector((-0.10, high + 0.52, -0.11)), Vector((-0.44, high + 0.63, -0.11)), Vector((-0.50, high + 0.64, -0.06)), Vector((-0.50, high + 0.64, 0.06)), Vector((-0.44, high + 0.63, 0.11)), Vector((-0.10, high + 0.52, 0.11)), Vector((0.02, high + 0.40, 0.11))], 0.020, 8, 0.05)
    # From it to the block on the neighbour's cable that is nearest: down past the walk's end, in under it, and in at the corner.
    pipe(p, "ring_lead", [Vector((-0.28, high, 0)), Vector((-0.62, high - 0.02, 0.02)), Vector((-0.92, high - 0.35, 0.10)), Vector((-1.0, high - 1.0, 0.25)), Vector((-0.90, -0.55, 0.90)), Vector((-0.40, -0.78, 2.6)), Vector((0.32, -0.72, 4.8)), Vector((0.60, -0.55, 7.30))], 0.13, 10, 0.30)
    bx(p, "ring_copper", at(0.60, -0.53, 7.44), (0.30, 0.20, 0.42), 0.012)
    bx(p, "ring_frame2", at(0.60, -0.55, 7.12), (0.32, 0.32, 0.07), 0.012)
    tag(p, at(-0.16, 0.62, -0.132, 180), "strapped", 0.13)
    return p.done()


def seat():
    """A round seat of iron for a hoop, on an arm of the stand that the strap is held in. Seen from where the hoop's middle comes to be, whose mouth
    looks along z: the face is at -0.142. What a hoop takes hold of has to be iron, thick, and as wide as the hoop."""
    p = Raw("Seat")
    w = at(0, 0, 0, 0, FACE)
    spun(p, "ring_iron", w, [(0.0, -0.148), (0.10, -0.148), (0.112, -0.142), (0.335, -0.142), (0.345, -0.152), (0.415, -0.152), (0.425, -0.142), (0.488, -0.142), (0.50, -0.154), (0.548, -0.262), (0.545, -0.276), (0.53, -0.285), (0.0, -0.285)], 40)
    # Two flat arms back to the stand, one over the other, and a leg down to the walk under its middle.
    for y in (-0.24, 0.16):
        bx(p, "ring_frame2", at(-0.10, y, -0.33), (0.62, 0.10, 0.09), 0.010)
    bx(p, "ring_frame", at(0.16, -0.60, -0.33), (0.10, 0.70, 0.08), 0.010)
    bx(p, "ring_frame2", at(0.16, -0.935, -0.33), (0.26, 0.03, 0.24), 0.006)
    pipe(p, "ring_frame", [Vector((0.16, -0.28, -0.34)), Vector((-0.14, -0.80, -0.36))], 0.024, 7)
    # Two flat leads from its back to the copper the strap is held in: what comes in here goes on there.
    for x in (0.10, 0.24):
        pipe(p, "ring_lead", [Vector((x, 0.10, -0.29)), Vector((x + 0.02, 0.12, -0.36)), Vector((x - 0.02, 0.14, -0.44))], 0.034, 8, 0.05)
    for k in range(3):  # what hands set a hoop down by
        a = math.radians(90 + 120 * k)
        bx(p, "ring_red", at(0.53 * math.cos(a), 0.53 * math.sin(a), -0.205, 0, 0, math.degrees(a)), (0.035, 0.11, 0.07), 0.008)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(-0.10, 0.02, -0.142), "grease1", 0.30, 1.0, tree=tree)
    return p.done()


STRAP = 0.13


def splice():
    """Where two lengths of the strap meet: their ends are laid side by side and pressed between two halves of copper, as they are at its jaws. x goes along it."""
    p = Raw("Splice")
    for y in (-1, 1):
        pierced(p, "ring_copper", at(0, y * 0.095, 0, 0, FACE), [(-0.36, -0.13), (-0.30, -0.19), (0.30, -0.19), (0.36, -0.13), (0.36, 0.13), (0.30, 0.19), (-0.30, 0.19), (-0.36, 0.13)], [], 0.17, 0.012, edge="ring_copper")
    for x in (-0.24, 0.0, 0.24):
        for z in (-0.16, 0.16):
            pipe(p, "ring_alu", [Vector((x, -0.215, z)), Vector((x, 0.215, z))], 0.014, 6)
            nut(p, at(x, 0.182, z), 0.020)
    for s in (-1, 1):  # bound where it goes in, and the binding has crept
        spun(p, "ring_twine", at(s * 0.44, 0, 0, 0, 0, 90), [(STRAP, -0.075), (STRAP + 0.016, -0.065), (STRAP + 0.020, 0), (STRAP + 0.014, 0.06), (STRAP, 0.07)], 16)
    return p.done()


def clamp():
    """A band round the strap with a foot for the handrail, whose pin is out. It sat a hand to the one side for years, and slid: its old place is rubbed."""
    p = Raw("Clamp")
    round_ = at(0, 0, 0, 0, 0, 90)
    spun(p, "ring_lead", round_, [(STRAP, -0.058), (STRAP + 0.010, -0.056), (STRAP + 0.010, 0.056), (STRAP, 0.058)], 18)
    spun(p, "ring_frame2", round_, [(STRAP + 0.008, -0.040), (STRAP + 0.020, -0.040), (STRAP + 0.020, 0.040), (STRAP + 0.008, 0.040)], 18)
    for x in (-0.018, 0.018):  # its two ears, drawn together by a bolt, and the foot
        bx(p, "ring_frame2", at(x, 0.185, 0), (0.012, 0.085, 0.07), 0.002)
    pipe(p, "ring_alu", [Vector((-0.05, 0.195, 0)), Vector((0.05, 0.195, 0))], 0.012, 6)
    nut(p, at(0.030, 0.195, 0, 0, 0, -90), 0.016)
    pipe(p, "ring_frame2", [Vector((0, 0, 0.145)), Vector((0, 0.02, 0.215))], 0.022, 8)
    bx(p, "ring_frame2", at(0, 0.02, 0.222), (0.10, 0.09, 0.012), 0.003)
    spun(p, "ring_strapworn", round_ @ at(0, 0.26, 0), [(STRAP, -0.17), (STRAP + 0.0025, -0.15), (STRAP + 0.0025, 0.13), (STRAP, 0.17)], 18)
    for x in (-0.33, -0.205):  # and the two edges of it cut in
        spun(p, "ring_bare", round_ @ at(0, -x, 0), [(STRAP + 0.001, -0.007), (STRAP + 0.0045, -0.003), (STRAP + 0.0045, 0.003), (STRAP + 0.001, 0.007)], 18)
    return p.done()


def bush():
    """What lines the hole through a stone on the hook: a ring of metal let into it, and rubber within, for the bar to slide in. On top of it at nought."""
    p = Raw("Bush")
    spun(p, "ring_alu", at(0, 0, 0), [(0.066, -0.02), (0.066, 0.004), (0.060, 0.009), (0.046, 0.009), (0.043, 0.004), (0.043, -0.03)], 18)
    spun(p, "ring_lead", at(0, 0, 0), [(0.043, -0.004), (0.026, -0.010), (0.024, -0.05), (0.0, -0.05)], 18)
    return p.done()


def saddle():
    """What the house hangs by: a shoe bolted down on its roof, with the beam lying between two cheeks and a strap over it. The roof is at nought."""
    p = Raw("Saddle")
    bx(p, "ring_frame2", at(0, 0.06, 0), (1.70, 0.12, 2.50), 0.015)
    for s in (-1, 1):
        pierced(p, "ring_frame", at(0, 0, s * 0.98), [(-0.75, 0.10), (0.75, 0.10), (0.42, 1.72), (-0.42, 1.72)], [[(0.20 * math.cos(math.tau * k / 12), 0.62 + 0.20 * math.sin(math.tau * k / 12)) for k in range(12)]], 0.09, 0.008, edge="ring_frame")
        for x in (-0.62, 0.0, 0.62):
            nut(p, at(x, 0.12, s * 1.15), 0.035)
    bx(p, "ring_frame2", at(0, 1.76, 0), (0.70, 0.08, 2.14), 0.012)
    return p.done()


def head():
    """The end of that beam: a plate over it, and a drum on which the stay is made fast. The beam ends at nought and lies towards -x."""
    p = Raw("Head")
    bx(p, "ring_frame2", at(0.05, 0, 0), (0.10, 2.10, 2.00), 0.02)
    pipe(p, "ring_frame", [Vector((0.10, 0, 0)), Vector((0.95, 0, 0))], 0.16, 12)
    spun(p, "ring_frame2", at(0.55, 0, 0, 0, 0, -90), [(0.16, -0.36), (0.62, -0.36), (0.62, -0.28), (0.40, -0.24), (0.40, 0.24), (0.62, 0.28), (0.62, 0.36), (0.16, 0.36)], 20)
    spun(p, "ring_bright", at(0.55, 0, 0, 0, 0, -90), [(0.40, -0.23), (0.47, -0.20), (0.47, 0.10), (0.40, 0.14)], 20)
    for y in (-0.8, 0.8):
        for z in (-0.75, 0.75):
            nut(p, at(0.10, y, z, 0, 0, -90), 0.035)
    return p.done()


def box_by_roller():
    """The box on the kerb that the roller's brake is in; whoever walked it kept count on its side. It looks at the walk, along -z."""
    p = Raw("Tally")
    loft(p, "ring_plate", at(0, 0.42, 0.0), [(1.24, 0.80, 0.05, 0.30), (1.28, 0.84, 0.06, 0.26), (1.28, 0.84, 0.06, -0.02), (1.25, 0.81, 0.05, -0.05)], n=3)
    bx(p, "ring_frame2", at(0, 0.02, 0.12), (1.36, 0.05, 0.42), 0.008)
    for x in (-0.56, 0.56):
        for y in (0.10, 0.74):
            nut(p, at(x, y, -0.05, 0, -FACE), 0.012)
    pipe(p, "ring_lead", [Vector((0.50, 0.80, 0.14)), Vector((0.52, 1.0, 0.16)), Vector((0.70, 1.12, 0.34)), Vector((0.95, 1.05, 0.62))], 0.026, 7, 0.06)
    tree = BVHTree.FromBMesh(p.bm)
    face = at(0, 0.42, -0.05, 180)
    for name, x, y, high, turn in (("pairs1", -0.32, 0.165, 0.33, 1.5), ("pairs2", 0.30, 0.17, 0.32, -1), ("pairs3", -0.31, -0.155, 0.32, -2), ("pairs4", 0.29, -0.165, 0.31, 2), ("outin", -0.42, 0.352, 0.065, 0)):
        lay_on(p, face @ at(x, y, 0, 0, 0, turn), name, high, 0.3, 0.003, tree=tree)
    return p.done()


def wire_post():
    """Where the wire from the house ends, on a pulley whose lips are no higher than the wire, so that one sees it lie there: +x is toward the house. It stands in the walk's kerb, in the gap that the handrail has there. The wire comes down
    to a point 1.7 m over the walk, which is where it first touches the pulley; from there it is drawn here: over the pulley in its groove, down the far
    side, and to a turnbuckle by the foot."""
    p = Raw("WirePost")
    lies = 0.10 + WIRE  # how far from the axle the wire's middle runs
    x, y = lies * math.sin(FALLS), 1.70 - lies * math.cos(FALLS)
    pipe(p, "ring_frame", [Vector((x, -0.1, 0)), Vector((x, y - 0.165, 0))], 0.05, 18)
    bx(p, "ring_frame2", at(x - 0.03, 0.02, 0), (0.34, 0.04, 0.24), 0.006)
    spun(p, "ring_alu", at(x, y, 0, 0, FACE), [(0.016, -0.036), (0.034, -0.036), (0.036, -0.012), (0.082, -0.010), (0.086, -0.028), (0.117, -0.028), (0.119, -0.023), (0.108, -0.0125), (0.102, -0.009), (0.10, 0), (0.102, 0.009), (0.108, 0.0125), (0.119, 0.023), (0.117, 0.028), (0.086, 0.028), (0.082, 0.010), (0.036, 0.012), (0.034, 0.036), (0.016, 0.036)], 40)
    bx(p, "ring_frame2", at(x, y - 0.158, 0), (0.12, 0.026, 0.126), 0.005)
    for z in (-0.054, 0.054):
        bx(p, "ring_frame2", at(x, y - 0.06, z), (0.075, 0.19, 0.016), 0.004)
    pipe(p, "ring_alu", [Vector((x, y, -0.074)), Vector((x, y, 0.074))], 0.016, 10)
    pipe(p, "ring_frame", [Vector((x + 0.03, 1.36, 0)), Vector((0.55, 0.0, 0.0))], 0.026, 7)
    round_ = [Vector((x + lies * math.cos(a), y + lies * math.sin(a), 0)) for a in (math.pi / 2 + FALLS + (math.pi / 2 - FALLS) * k / 8 for k in range(9))]
    pipe(p, "ring_alu", [*round_, Vector((x - lies, 0.78, 0))], WIRE, 8)
    pipe(p, "ring_frame2", [Vector((x - lies, 0.86, 0)), Vector((x - lies, 0.66, 0))], 0.019, 8)
    for z in (-0.021, 0.021):
        pipe(p, "ring_frame2", [Vector((x - lies, 0.67, z)), Vector((x - lies, 0.35, z))], 0.007, 6)
    for h in (0.655, 0.355):
        bx(p, "ring_frame2", at(x - lies, h, 0), (0.034, 0.03, 0.064), 0.003)
    pipe(p, "ring_alu", [Vector((x - lies, 0.35, 0)), Vector((x - lies, 0.12, 0))], 0.010, 7)
    bx(p, "ring_frame2", at(x - lies, 0.085, 0), (0.05, 0.10, 0.014), 0.003)
    return p.done()


def bar():
    """The bar, seen from the middle of its plate: x is the way it goes. It lies across the blind's edge from the lower rail to the upper one."""
    p = Raw("Bar")
    low, high = Vector((0, -0.78, 1.21)), Vector((0, 6.49, 7.17))
    way = (high - low).normalized()
    n = Vector((1, 0, 0)).cross(way).normalized()  # away from the sun
    n = n if n.y < 0 else -n
    a, b = low + way * 0.25, high - way * 0.25
    pipe(p, "ring_frame", [a, b], 0.095, 12)
    # It would bow under one push at its end: so a thin one runs beside it, on struts, on the side it is pulled at.
    c = [low + way * t + Vector((d, 0, 0)) for t, d in ((0.5, 0.10), (2.4, 0.46), (4.7, 0.60), (7.0, 0.46), (8.9, 0.10))]
    pipe(p, "ring_alu", c, 0.030, 8)
    for q in c[1:4]:
        pipe(p, "ring_frame", [q, Vector((0, q.y, q.z))], 0.026, 7)
    # The blind's hem, clamped along it.
    w = aim(a, b)
    skin(p, "ring_alu", [[q + Vector((x, 0, 0)) - n * y for x, y in ((-0.15, 0.09), (-0.03, 0.10), (-0.03, 0.125), (-0.15, 0.115))] for q in (a, b)])
    for k in range(16):
        q = a.lerp(b, (k + 0.5) / 16)
        nut(p, aim(q + Vector((-0.09, 0, 0)) - n * 0.118, q + Vector((-0.09, 0, 0)) - n * 0.128), 0.014)
    # A carriage on each rail.
    for q, s in ((low, 1), (high, -1)):
        m = Matrix((Vector((1, 0, 0)), -n, Vector((1, 0, 0)).cross(-n))).transposed().to_4x4()
        m.translation = q + way * s * 0.02
        bx(p, "ring_frame2", m @ at(0, 0.16, 0), (0.78, 0.05, 0.34), 0.012)
        for x in (-0.30, 0.30):
            bx(p, "ring_frame2", m @ at(x, 0.03, 0.17 * s), (0.14, 0.28, 0.03), 0.006)
            spun(p, "ring_bare", m @ at(x, 0.0, 0.13 * s, 0, FACE), [(0, -0.03), (0.033, -0.03), (0.033, 0.03), (0, 0.03)], 10)
            spun(p, "ring_lead", m @ at(x, 0.152, 0, 0, FACE), [(0.02, -0.06), (0.038, -0.055), (0.038, 0.055), (0.02, 0.06)], 10)
        if s > 0:  # and the pawl, on the lower: it drops into the strip and does not come up again
            pierced(p, "ring_bare", m @ at(-0.40, 0.02, -0.165), [(0.10, 0.07), (0.06, 0.10), (-0.18, 0.015), (-0.20, -0.02), (-0.16, -0.025), (0.09, 0.03)], [], 0.03, 0.004, edge="ring_bare")
            pipe(p, "ring_alu", [m @ Vector((-0.33, 0.09, -0.20)), m @ Vector((-0.33, 0.09, -0.10))], 0.020, 7)
    # From the plate to it: a fork, so that the push goes to the bar and not to a corner of the plate.
    for s in (-1, 1):
        pipe(p, "ring_frame", [Vector((0.13, 0.42 * s, 0.52)), Vector((0.16, 0.42 * s * 0.6 - 0.1, 0.80)), low + way * (0.62 if s > 0 else 0.28) + Vector((0.04, 0, 0))], 0.052, 9, 0.12)
    # The plate: iron, a hand thick at its rim and dished behind, so that a hoop has something to bite; rubbed bright by backs and boots.
    x, y, z = 0.08, 0.75, 0.75
    m = at(0, 0, 0, 90)
    loft(p, "ring_iron", m, [(1.42, 1.48, 0.10, -x + 0.0), (1.46, 1.50, 0.12, -x + 0.014), (1.46, 1.50, 0.12, x - 0.05), (1.42, 1.46, 0.10, x - 0.036)], n=4)
    for k in (-0.45, 0.0, 0.45):
        bx(p, "ring_frame2", at(x - 0.012, k, 0), (0.05, 0.06, 1.30), 0.006)
        bx(p, "ring_frame2", at(x - 0.012, 0, k), (0.05, 1.34, 0.06), 0.006)
    for s in (-1, 1):  # what hands hold: a bar down each side of it
        pipe(p, "ring_red", [Vector((-0.02, 0.52, s * 0.74)), Vector((-0.05, 0.50, s * 0.80)), Vector((-0.05, 0.40, s * 0.815)), Vector((-0.05, -0.40, s * 0.815)), Vector((-0.05, -0.50, s * 0.80)), Vector((-0.02, -0.52, s * 0.74))], 0.019, 8, 0.05)
    tree = BVHTree.FromBMesh(p.bm)
    face = at(-x, 0, 0, -90)
    lay_on(p, face @ at(0.40, 0.55, 0), "bar", 0.17, 1.0, tree=tree)
    lay_on(p, face @ at(0.0, -0.05, 0), "grease1", 0.62, 1.0, tree=tree)
    lay_on(p, face @ at(-0.15, -0.44, 0), "scrape2", 0.40, 1.0, tree=tree)
    lay_on(p, face @ at(-0.38, 0.60, 0, 0, 0, 2), "sticks", 0.075, 1.0, 0.005, tree=tree)
    return p.done()


def leaf():
    """One leaf of two metals, both dull and grey: a tab a hand wide, held along one edge at nought and reaching to +z. Warmth curls it: see kit/skin."""
    p = Raw("Leaf")
    n, wide, long = 6, 0.15, 0.86
    for mat, y in (("ring_leaf", 0.004), ("ring_leaf2", -0.004)):
        slot = p._slot(mat)
        vs = [[p.bm.verts.new((x * wide / 2 * (1 if k < n else 0.93), y, 0.03 + (long - 0.03) * k / n)) for x in (-1, 1)] for k in range(n + 1)]
        for a, b in zip(vs, vs[1:]):
            f = p.bm.faces.new((a[0], a[1], b[1], b[0]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + Vector((0, y * 100, 0))))
    bx(p, "ring_black2", at(0, 0.0, 0.0), (0.18, 0.025, 0.04), 0.005)
    nut(p, at(0, 0.012, 0), 0.012, "ring_black2")
    return p.done()


def number(name, sign):
    """Which length it is, painted across two panels: read from the weigh house and from the walk."""
    p = Raw(name)
    under = Raw("under")
    bent(under, "ring_black", -2.2, 2.2, -1.2, 1.2, TUBE + 0.02, 0.05, 40)
    tree = BVHTree.FromBMesh(under.bm)
    under.bm.free()
    lay_on(p, stood(-0.30, TUBE + 0.02, 0), sign, 2.6, 0.16, 0.012, tree=tree)
    p.box("shadow", at(0, TUBE - 0.4, 0), (0.006, 0.006, 0.006), 0)
    return p.done()


# --- the yard ------------------------------------------------------------------------------------------------

# No two rocks break alike: how long, high and deep one is, how many flat sides it has, how much it thins toward one end, and how deep its waist is.
FORMS = {
    "A": ((1.00, 1.00, 1.00), 7, 0.0, 0.0, "ring_stone"),   # a lump
    "B": ((1.12, 0.62, 1.02), 9, 0.0, 0.0, "ring_stone2"),  # a slab
    "C": ((1.24, 0.78, 0.82), 12, 0.25, 0.0, "ring_stone3"),  # long, and split all round
    "D": ((1.02, 0.98, 0.90), 9, 0.75, 0.0, "ring_stone"),  # a wedge
    "E": ((1.22, 0.86, 0.92), 3, -0.2, 0.42, "ring_stone2"),  # two that grew together
}


def formed(c, form):
    (x, y, z), _, thins, waist, _ = FORMS[form]
    near = 1 - thins * (c.x + 0.1) - waist * math.exp(-((c.x - 0.10) / 0.13) ** 2)
    return Vector((c.x * x, c.y * y * near, c.z * z * (0.35 + 0.65 * near)))


def stone(form, seed, sign):
    """A metre across, drilled through along x; a few of its sides were split flat, and in one of those is what it weighs or who asked to be left."""
    name, many, mat = "Stone" + form, FORMS[form][1], FORMS[form][4]
    import bmesh
    p, q = Raw(name), random.Random(seed)
    made = bmesh.ops.create_icosphere(p.bm, subdivisions=3, radius=0.5)
    flats = [(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(0.33, 0.43)) for _ in range(many)] + [(Vector((0, 0.25, 1)).normalized(), 0.36)]
    push = Vector((seed * 3.3, seed * 1.9, 0))
    for v in made["verts"]:
        c = v.co * (1 + 0.24 * noise.noise(v.co * 1.7 + push) + 0.08 * noise.noise(v.co * 4.5 + push))
        for n, d in flats:
            over = c.dot(n) - d
            if over > 0:
                c -= n * over * 0.94
        v.co = formed(c, form)
    slot = p._slot(mat)
    for f in p.bm.faces:
        f.material_index, f.smooth = slot, True
    tree = BVHTree.FromBMesh(p.bm)
    for s in (-1, 1):
        hit = tree.ray_cast(Vector((s * 2, 0, 0)), Vector((-s, 0, 0)))[0]
        spun(p, "ring_alu", at(hit.x - s * 0.03, 0, 0, 0, 0, -90 * s), [(0.085, 0), (0.085, 0.045), (0.050, 0.055), (0.046, 0.15), (0.018, 0.16)], 8)
    lay_on(p, at(0, 0.09, 0.4, 0, -14), sign, 0.20 if sign.startswith("kg") else 0.17, 0.045, 0.006, 0.6, tree)
    return p.done()


def named():
    """One that was squared off for a name: as wide as a forearm, flat on top and flat towards +z. Drawn at its own size, its foot at nought."""
    import bmesh
    p, half = Raw("StoneNamed"), Vector((0.18, 0.15, 0.11))
    bmesh.ops.create_cube(p.bm, size=1.0)
    bmesh.ops.subdivide_edges(p.bm, edges=list(p.bm.edges), cuts=7, use_grid_fill=True)
    slot = p._slot("ring_stone")
    for v in p.bm.verts:
        c = v.co * 2
        c = c * (1 - 0.16 * sum(max(0.0, abs(k) - 0.80) for k in c))  # its corners went first
        if v.co.z < 0.45 and v.co.y < 0.45:  # split as it came, but for the two sides that somebody dressed
            c = c * (0.97 + noise.noise(v.co * 5 + Vector((3, 1, 7))) * 0.10 + noise.noise(v.co * 13) * 0.05)
        v.co = Vector((c.x * half.x, (c.y + 1) * half.y, c.z * half.z))
    for f in p.bm.faces:
        f.material_index, f.smooth = slot, True
    return p.done()


def girder():
    """Seven and a half metres of light girder, three long ones and the lacing between; along x."""
    p = Raw("Girder")
    long, r = 7.5, 0.34
    cs = [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(90), math.radians(210), math.radians(330))]
    for y, z in cs:
        pipe(p, "ring_frame", [Vector((-long / 2, y, z)), Vector((long / 2, y, z))], 0.030, 7)
    n = 8
    for j in range(3):
        a, b = cs[j], cs[(j + 1) % 3]
        pts = [Vector((-long / 2 + long * k / n, *(a if k % 2 else b))) for k in range(n + 1)]
        for c, d in zip(pts, pts[1:]):
            pipe(p, "ring_frame", [c, d], 0.013, 5)
    return p.done()


def yard_eye():
    """How a wire is held on a girder: a clamp, an eye, a turnbuckle; the wire goes off along +x."""
    p = Raw("Eye")
    bx(p, "ring_frame2", at(-0.02, 0, 0), (0.10, 0.62, 0.16), 0.008)
    spun(p, "ring_alu", at(0.10, 0, 0, 0, 0, -90), [(0.05, -0.05), (0.05, 0.03), (0.022, 0.06), (0.022, 0.20), (0.046, 0.23), (0.046, 0.42), (0.022, 0.45), (0.016, 0.62), (0, 0.62)], 8)
    return p.done()


# --- the weigh house from outside: a bay is drawn along x, y up from its foot, z out ------------------------

CELL = (2.92, 5.03)


def edges(p):
    """The angle iron round every bay: along its left side and its foot."""
    w, h = CELL
    bx(p, "ring_frame", at(-w / 2, h / 2, 0.05), (0.11, h, 0.10), 0.008)
    bx(p, "ring_frame", at(0, 0.0, 0.045), (w - 0.10, 0.10, 0.09), 0.008)
    for k in range(7):
        nut(p, at(-w / 2, 0.35 + k * 0.72, 0.10, 0, -FACE), 0.017)


def blanket(p, where, w, h, seed, mat, tie=0.72, sub=4, fat=0.055, loose=None):
    """Wadding in cloth, tied down in squares. There is no air to stir it: what has come loose stands as it came loose."""
    q = random.Random(seed)
    nx, ny = max(1, round(w / tie)), max(1, round(h / tie))
    kx, ky = ([0.0, *(i / n + q.uniform(-0.14, 0.14) / n for i in range(1, n)), 1.0] for n in (nx, ny))
    us = [a + (b - a) * i / sub for a, b in zip(kx, kx[1:]) for i in range(sub)] + [1.0]
    vs_ = [a + (b - a) * i / sub for a, b in zip(ky, ky[1:]) for i in range(sub)] + [1.0]
    push, slot, rows = Vector((seed * 3.1, seed * 1.7, 0.3)), p._slot(mat), []
    for j, v in enumerate(vs_):
        row = []
        for i, u in enumerate(us):
            a, b = math.sin(math.pi * (i % sub) / sub), math.sin(math.pi * (j % sub) / sub)
            edge = i in (0, len(us) - 1) or j in (0, len(vs_) - 1)
            z = 0.012 if edge else 0.030 + fat * ((a * b) ** 0.6 * 0.75 + 0.25 * max(a, b) ** 0.8) * (0.8 + 0.5 * noise.noise(Vector((u * w, v * h, 0)) + push)) + 0.012 * noise.noise(Vector((u * w * 4, v * h * 4, 2)) + push)
            c = Vector(((u - 0.5) * w, (v - 0.5) * h, z))
            if loose:  # a corner that has come off its ties
                sx, sy, much = loose
                far = max(0.0, c.x * sx + c.y * sy - (w / 2 + h / 2 - much)) * 0.7
                c.z += far * far * 0.55 / max(much * 0.7, 0.1) + far * 0.10
                c.x -= sx * far * far * 0.18
                c.y -= sy * far * far * 0.18
            row.append(where @ c)
        rows.append(row)
    n = (where.to_3x3() @ Vector((0, 0, 1))).normalized()
    vs = [[p.bm.verts.new(c) for c in row] for row in rows]
    for j in range(len(vs_) - 1):
        for i in range(len(us) - 1):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            f.normal_update()
            p.inward.append((f, f.calc_center_median() + (f.normal if f.normal.dot(n) > 0 else -f.normal)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            c = Vector(((kx[i] - 0.5) * (w - 0.05), (ky[j] - 0.5) * (h - 0.05), 0.022))
            if loose and c.x * loose[0] + c.y * loose[1] > w / 2 + h / 2 - loose[2]:
                continue
            spun(p, "ring_alu", where @ at(*c, 0, -FACE), [(0.026, 0), (0.022, 0.008), (0, 0.010)], 6)


def clad(name, seed, kind):
    """One bay of the house's outside."""
    p, q = Raw(name), random.Random(seed)
    w, h = CELL
    edges(p)
    if kind in ("quilt", "loose", "mended"):
        blanket(p, at(0.02, h / 2, 0.012), w - 0.17, h - 0.14, seed, "ring_quilt", loose=(1, 1, 1.9) if kind == "loose" else None)
        if kind == "loose":
            bx(p, "ring_plate", at(0.6, h - 0.8, 0.006), (1.6, 1.5, 0.012), 0.002)
        elif kind == "mended":  # with whatever cloth there was
            blanket(p, at(-0.42, 1.75, 0.075), 1.05, 0.92, seed + 1, "ring_quilt2", 0.5, 3, 0.03)
    elif kind == "twin":
        for k in range(2):
            blanket(p, at(0.02, 0.06 + (h - 0.12) * (k + 0.5) / 2, 0.012), w - 0.17, (h - 0.12) / 2 - 0.05, seed + k, "ring_quilt2" if k else "ring_quilt")
        bx(p, "ring_frame2", at(0, h / 2, 0.06), (w - 0.12, 0.07, 0.03), 0.005)
    else:
        bx(p, "ring_plate", at(0.02, h / 2, 0.018), (w - 0.14, h - 0.11, 0.024), 0.006)
        for x in (-0.82, 0.02, 0.86):  # hat sections, to keep a thin sheet from drumming
            loft(p, "ring_plate", at(x, h / 2, 0.028), [(0.20, h - 0.55, 0.02, 0.0), (0.12, h - 0.65, 0.02, 0.045)], n=2)
        for x in (-1.30, 1.34):
            for k in range(9):
                spun(p, "ring_alu", at(x, 0.24 + k * 0.57, 0.03, 0, -FACE), [(0.017, 0), (0.015, 0.008), (0, 0.010)], 6)
    if kind == "pipes":
        for k, (y, r, mat) in enumerate(((3.62, 0.085, "ring_quilt"), (3.34, 0.050, "ring_alu"), (3.18, 0.032, "ring_lead"))):
            pipe(p, mat, [Vector((-w / 2, y, 0.21)), Vector((w / 2, y, 0.21))], r, 10)
            for x in (-0.95, 0.95):
                spun(p, "ring_frame2", at(x, y, 0.21, 0, 0, 90), [(r, -0.03), (r + 0.012, -0.03), (r + 0.012, 0.03), (r, 0.03)], 10)
        for x in (-0.95, 0.95):
            bx(p, "ring_frame2", at(x, 3.40, 0.115), (0.07, 0.66, 0.09), 0.006)
        loft(p, "ring_plate", at(0.42, 1.62, 0.03), [(0.74, 0.96, 0.06, 0.0), (0.74, 0.96, 0.06, 0.20), (0.70, 0.92, 0.05, 0.225)], n=3)
        for x, y in ((0.22, 2.09), (0.42, 2.09), (0.60, 2.09)):
            pipe(p, "ring_lead", [Vector((x, y, 0.13)), Vector((x, y + 0.35, 0.13)), Vector((x + 0.10, 2.92, 0.16)), Vector((x + 0.12, 3.15, 0.20))], 0.022, 6, 0.12)
        lay_on(p, at(0.42, 1.80, 0.26), "shade", 0.16, 1.0)
        pipe(p, "ring_red", [Vector((0.12, 1.36, 0.255)), Vector((0.12, 1.36, 0.31)), Vector((0.12, 1.16, 0.31)), Vector((0.12, 1.16, 0.255))], 0.014, 7)
    return p.done()


def house_corner():
    """The post up a corner, at nought, its two faces to +x and +z."""
    p = Raw("HouseCorner")
    long = 15.1
    sec = [(-0.16, 0.0), (0.0, 0.0), (0.0, -0.16), (0.13, -0.16), (0.13, 0.05), (0.05, 0.13), (-0.16, 0.13)]
    skin(p, "ring_frame", [[Vector((x, y, z)) for x, z in sec] for y in (0.0, long / 3, long * 2 / 3, long)])
    for k in range(4):
        y = 0.12 + k * (long - 0.24) / 3
        for w in (at(0.13, y, -0.08, 90), at(-0.08, y, 0.13)):
            bx(p, "ring_frame2", w, (0.22, 0.34, 0.03), 0.005)
            for s in (-0.11, 0.11):
                nut(p, w @ at(0, s, 0.015, 0, -FACE), 0.018)
    return p.done()


def house_door():
    """Round the door, where it stands: the wall it is in, the track, the leaf that has stood open since there was air, and what one holds on to."""
    p = Raw("HouseDoor")
    x0, x1, y1, z = -1.46, 4.38, 4.63, -8.3
    face = at(0, 0, z - 0.014, 180)  # x runs the other way from here on
    pierced(p, "ring_plate", face, [(-x1 + 0.05, -0.34), (-x0 - 0.05, -0.34), (-x0 - 0.05, y1 - 0.05), (-x1 + 0.05, y1 - 0.05)], [rounded_at(0, 1.16, 1.86, 2.32, 0.10)], 0.028, 0.004, edge="ring_plate")
    for x in (x0, x1):
        bx(p, "ring_frame", at(x, 2.12, z - 0.05), (0.11, 5.03, 0.10), 0.008)
    loft(p, "ring_frame", face @ at(0, 1.17, 0), [(2.16, 2.62, 0.16, 0.0), (2.16, 2.62, 0.16, 0.035), (2.12, 2.58, 0.15, 0.045), (1.90, 2.36, 0.10, 0.045), (1.86, 2.32, 0.10, 0.035), (1.86, 2.32, 0.10, -0.32)], ends=False, n=3)
    bx(p, "ring_frame2", at(0.98, 2.62, z - 0.10), (3.9, 0.13, 0.10), 0.008)  # the track, and two wheels in it
    leaf_ = at(1.85, 1.15, z - 0.115, 180)
    loft(p, "ring_plate", leaf_, [(1.78, 2.26, 0.08, -0.04), (1.80, 2.30, 0.09, -0.02), (1.80, 2.30, 0.09, 0.03), (1.74, 2.24, 0.08, 0.05)], n=3)
    for y in (-0.62, 0.0, 0.62):
        loft(p, "ring_plate", leaf_ @ at(0.02, y, 0.045), [(1.44, 0.26, 0.05, 0.0), (1.36, 0.18, 0.04, 0.030)], n=2)
    for x in (1.30, 2.40):
        bx(p, "ring_frame2", at(x, 2.44, z - 0.18), (0.12, 0.34, 0.03), 0.006)
        spun(p, "ring_bare", at(x, 2.62, z - 0.175, 0, FACE), [(0, -0.03), (0.075, -0.03), (0.075, 0.03), (0, 0.03)], 14)
    pipe(p, "ring_red", [leaf_ @ Vector(c) for c in ((0.76, 0.28, 0.05), (0.76, 0.28, 0.13), (0.76, 0.24, 0.145), (0.76, -0.24, 0.145), (0.76, -0.28, 0.13), (0.76, -0.28, 0.05))], 0.018, 8)
    pipe(p, "ring_red", [Vector((-1.25, 0.70, z)), Vector((-1.25, 0.70, z - 0.12)), Vector((-1.25, 1.75, z - 0.12)), Vector((-1.25, 1.75, z))], 0.018, 8)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(1.75, 3.55, z, 180), "house", 0.50, 0.6, tree=tree)
    lay_on(p, leaf_ @ at(-0.1, 0.92, 0.06), "door", 0.16, 1.0, tree=tree)
    return p.done()


def rounded_at(x, y, w, h, r):
    return [(x + a, y + b) for a, b in rounded(w, h, r, 3)]


def house_window():
    """Round the window, where it is: the strips above and below it, a brow, what is between the panes, and a ledge that something once stood on."""
    p = Raw("HouseWindow")
    z = 8.3
    for y0, y1 in ((4.63, 5.46), (9.24, 9.66)):
        bx(p, "ring_plate", at(0, (y0 + y1) / 2, z + 0.02), (14.5, y1 - y0 - 0.02, 0.03), 0.006)
    for y, d in ((5.46, 0.16), (9.24, 0.10)):
        bx(p, "ring_frame", at(0, y, z + d / 2), (14.5, 0.10, d), 0.012)
    for k in range(5):
        x = -7 + 3.5 * k
        bx(p, "ring_frame", at(max(-7.10, min(7.10, x)), 7.35, z + 0.055), (0.20 if 0 < k < 4 else 0.36, 3.70, 0.10), 0.02)
        for y in (5.75, 6.8, 7.9, 8.95):
            nut(p, at(max(-7.10, min(7.10, x)), y, z + 0.105, 0, -FACE), 0.020)
    # The brow, and its stays.
    pierced(p, "ring_plate", at(0, 9.42, z + 0.36, 0, -84), [(-7.2, -0.34), (7.2, -0.34), (7.2, 0.34), (-7.2, 0.34)], [], 0.022, 0.004, edge="ring_plate")
    for x in (-7.0, -3.5, 0.0, 3.5, 7.0):
        pipe(p, "ring_frame2", [Vector((x, 9.98, z + 0.10)), Vector((x, 9.46, z + 0.62))], 0.022, 7)
    # A rail along under it: somebody has to clean the outside of a window, even here.
    pipe(p, "ring_red", [Vector((-6.9, 5.12, z + 0.02)), Vector((-6.9, 5.12, z + 0.16)), Vector((6.9, 5.12, z + 0.16)), Vector((6.9, 5.12, z + 0.02))], 0.020, 8)
    for k in range(1, 6):
        x = -6.9 + 13.8 * k / 6
        pipe(p, "ring_frame2", [Vector((x, 5.12, z)), Vector((x, 5.12, z + 0.14))], 0.016, 6)
    return p.done()


def door_hood():
    """What keeps the sun off the door and off the stones that hang by it: a stone that has hung in the sun is too hot to hold. Thin plate on ribs, let down a
    little to the front, held up by ties from the wall. `HOOD` is where it is; ring_far.py draws the same."""
    p = Raw("DoorHood")
    x0, x1, y, out, falls = HOOD
    z, slope = -8.33, math.degrees(math.atan2(falls, out))
    n = 6
    for k in range(n):
        w = (x1 - x0) / n
        bx(p, "ring_plate", at(x0 + w * (k + 0.5), y - falls / 2, z - out / 2, 0, -slope), (w - 0.02, 0.035, math.hypot(out, falls)), 0.004)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        bx(p, "ring_frame", at(x, y - falls / 2 - 0.09, z - out / 2, 0, -slope), (0.07, 0.15, out), 0.006)
        if k % 2 == 0:
            pipe(p, "ring_frame2", [Vector((x, y + 2.3 if x < 1.6 else y + 0.9, z)), Vector((x, y - falls * 0.86, z - out * 0.86))], 0.026, 7)
    bx(p, "ring_frame", at((x0 + x1) / 2, y - falls - 0.06, z - out), (x1 - x0 + 0.07, 0.20, 0.06), 0.008)
    bx(p, "ring_frame", at((x0 + x1) / 2, y - 0.08, z - 0.03), (x1 - x0 + 0.07, 0.20, 0.08), 0.008)
    return p.done()


def gas_bottles():
    """Two bottles of gas, as tall as a floor of the house, wound in blanket: what the house is blown clean with, and what steadied it when it swung."""
    p = Raw("GasBottles")
    r, y0, y1, z = TANK[0], TANK[1], TANK[2], -8.3 - TANK[3]
    for x in TANKS:
        spun(p, "ring_quilt", at(x, 0, z), [(0.10, y0 - 0.18), (r * 0.62, y0 - 0.10), (r * 0.92, y0 + 0.16), (r, y0 + 0.48), (r, y1 - 0.48), (r * 0.92, y1 - 0.16), (r * 0.62, y1 + 0.10), (0.10, y1 + 0.18)], 28)
        for y in (y0 + 0.62, (y0 + y1) / 2, y1 - 0.62):
            spun(p, "ring_band", at(x, y, z), [(r + 0.002, -0.05), (r + 0.012, -0.045), (r + 0.012, 0.045), (r + 0.002, 0.05)], 28)
        for y in (y0 + 0.62, y1 - 0.62):
            bx(p, "ring_frame", at(x, y, z + r + 0.10), (0.9, 0.16, TANK[3] - r + 0.05), 0.008)
        pipe(p, "ring_alu", [Vector((x, y0 - 0.18, z)), Vector((x, y0 - 0.42, z)), Vector((x, y0 - 0.42, -8.3))], 0.035, 8, 0.1)
    pipe(p, "ring_alu", [Vector((TANKS[0], y1 + 0.18, z)), Vector((TANKS[0], y1 + 0.36, z)), Vector((TANKS[1], y1 + 0.36, z)), Vector((TANKS[1], y1 + 0.18, z))], 0.03, 8, 0.1)
    return p.done()


def keel():
    """What pulls: under the floor, and as heavy as it looks. Coils in iron, side by side, and two beams that carry them."""
    p = Raw("HouseKeel")
    capped(p, "ring_keel", [[Vector((x * u, y, z * u)) for x, z in ((-7.45, -8.45), (7.45, -8.45), (7.45, 8.45), (-7.45, 8.45))] for u, y in ((1, -0.40), (1, -0.50), (0.997, -0.52))], (0, 3, 0))
    for x in (-5.2, 5.2):
        sec = [(-0.35, -0.52), (0.35, -0.52), (0.35, -0.60), (0.06, -0.66), (0.06, -1.75), (0.30, -1.80), (0.30, -1.88), (-0.30, -1.88), (-0.30, -1.80), (-0.06, -1.75), (-0.06, -0.66), (-0.35, -0.60)]
        skin(p, "ring_frame2", [[Vector((x + a, b, z)) for a, b in sec] for z in (-8.6, 8.6)])
        for k in range(9):
            bx(p, "ring_frame2", at(x, -1.2, -8 + 2 * k), (0.52, 1.08, 0.03), 0)
    for i in range(3):
        for j in range(5):
            c = at(-3.3 + 3.3 * i, -0.52, -6.5 + 3.25 * j, 0, 180)
            spun(p, "ring_keel", c, [(1.42, 0), (1.42, 0.55), (1.36, 0.62), (0.52, 0.62), (0.48, 0.50)], 22)
            for k in range(4):
                a = math.tau * (k + 0.5) / 4
                nut(p, c @ at(1.1 * math.cos(a), 0.62, 1.1 * math.sin(a)), 0.05, "ring_frame2")
            pipe(p, "ring_lead", [c @ Vector((1.35, 0.35, 0.3)), c @ Vector((1.62, 0.45, 0.3)), c @ Vector((1.66, 0.30, 1.6))], 0.045, 7)
    return p.done()


def porch():
    """What stands before the door: plates on brackets, the post the wire goes from, the hook the stones hang on."""
    p = Raw("HousePorch")
    kerb = 0.05
    for x0, x1, z0, z1 in ((-9.6, 1.6, -11.4, -8.3), (-9.6, -7.3, -8.3, 2.0)):
        nx, nz = max(1, round((x1 - x0) / 1.87)), max(1, round((z1 - z0) / 1.6))
        for i in range(nx):
            for j in range(nz):
                w, d = (x1 - x0) / nx, (z1 - z0) / nz
                bx(p, "ring_deck", at(x0 + w * (i + 0.5), -0.02, z0 + d * (j + 0.5)), (w - 0.012, 0.04, d - 0.012), 0.004)
                for a in (-1, 1):
                    for b in (-1, 1):
                        spun(p, "ring_alu", at(x0 + w * (i + 0.5) + a * (w / 2 - 0.09), 0, z0 + d * (j + 0.5) + b * (d / 2 - 0.09)), [(0.020, 0), (0.019, 0.004), (0, 0.006)], 7)
    # All round its outer edge an angle, with a lip a boot can feel.
    rim = [(1.6, -8.35), (1.6, -11.4), (-9.6, -11.4), (-9.6, 2.0), (-7.45, 2.0)]
    for (ax, az), (bx_, bz) in zip(rim, rim[1:]):
        c, long = Vector(((ax + bx_) / 2, -0.10, (az + bz) / 2)), math.hypot(bx_ - ax, bz - az)
        bx(p, "ring_frame", at(*c, math.degrees(math.atan2(-(bz - az), bx_ - ax))), (long + 0.05, 0.30 if True else kerb, 0.05), 0.008)
    for x in (-9.0, -6.3, -3.6, -0.9, 1.3):
        bx(p, "ring_frame", at(x, -0.16, -9.85), (0.10, 0.20, 3.0), 0.008)
        pipe(p, "ring_frame", [Vector((x, -0.24, -11.0)), Vector((x, -1.35, -8.45))], 0.055, 8)
    for z in (-6.0, -3.0, 0.0, 1.8):
        bx(p, "ring_frame", at(-8.45, -0.16, z), (2.2, 0.20, 0.10), 0.008)
        pipe(p, "ring_frame", [Vector((-9.2, -0.24, z)), Vector((-7.45, -1.25, z))], 0.05, 8)
    # Along the wall, from the door to where the wire goes, something to hold.
    pipe(p, "ring_red", [Vector((-1.75, 1.05, -8.45)), Vector((-7.75, 1.05, -8.45)), Vector((-7.95, 1.05, -8.25)), Vector((-7.95, 1.05, 1.6))], 0.021, 8)
    for x in (-2.0, -3.9, -5.8, -7.4):
        pipe(p, "ring_frame2", [Vector((x, 1.05, -8.45)), Vector((x, 1.05, -8.3))], 0.016, 6)
    for z in (-7.4, -5.2, -3.0, -0.8, 1.4):
        pipe(p, "ring_frame2", [Vector((-7.95, 1.05, z)), Vector((-7.42, 1.05, z))], 0.016, 6)
    # The wire's post.
    x, y, z = -9.0, 1.5, -10.2
    pipe(p, "ring_frame", [Vector((x, 0, z)), Vector((x, y - 0.10, z))], 0.06, 12)
    bx(p, "ring_frame2", at(x, 0.02, z), (0.34, 0.04, 0.34), 0.006)
    spun(p, "ring_alu", at(x, y, z, -18, FACE), [(0.03, -0.05), (0.12, -0.05), (0.12, -0.025), (0.095, 0), (0.12, 0.025), (0.12, 0.05), (0.03, 0.05)], 16)
    for s in (-0.07, 0.07):
        bx(p, "ring_frame2", at(x, y - 0.05, z, -18) @ at(0, 0, s), (0.09, 0.22, 0.02), 0.004)
    pipe(p, "ring_frame", [Vector((x + 0.7, 0.0, z - 0.35)), Vector((x, y - 0.30, z))], 0.028, 7)
    # The hook: a post, an arm, and a bent bar that three stones are strung on.
    hx, hy, hz = 0.95, 1.3, -10.9
    pipe(p, "ring_frame", [Vector((hx + 0.23, 0, hz)), Vector((hx + 0.23, hy + 0.46, hz))], 0.055, 12)
    bx(p, "ring_frame2", at(hx + 0.23, 0.02, hz), (0.32, 0.04, 0.32), 0.006)
    pipe(p, "ring_frame", [Vector((hx + 0.23, hy + 0.38, hz)), Vector((hx - 0.45, hy + 0.38, hz))], 0.036, 9)
    pipe(p, "ring_frame", [Vector((hx + 0.23, hy + 0.02, hz)), Vector((hx - 0.12, hy + 0.38, hz))], 0.022, 7)
    pipe(p, "ring_red", [Vector((hx - 0.27, hy + 0.42, hz)), Vector((hx - 0.27, hy - 1.05, hz)), Vector((hx - 0.24, hy - 1.13, hz)), Vector((hx - 0.17, hy - 1.13, hz)), Vector((hx - 0.15, hy - 1.05, hz))], 0.014, 7, 0.04)
    tag(p, at(hx + 0.23, hy - 0.10, hz - 0.058, 180), "hook", 0.13)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(0, 0, -8.92, 180, -FACE), "floor", 0.44, 1.0, tree=tree)
    lay_on(p, at(-7.95, 0, -10.75, 180, -FACE), "foot", 0.20, 1.0, tree=tree)
    return p.done()


# --- all of it ------------------------------------------------------------------------------------------------

PAGES = {
    "frame": (2048, ["TubePlain", "TubeHatch", "TubeNew", "TubeGone", "Cap", "Hoop", "Bay", "Post0", "Post1", "Post2", "Post3", "Girth0", "Girth1", "Girth2", "Girth3", "Outrigger", "Rail", "Wrist", "N12", "N1", "N11"]),
    "walk": (2048, ["Walk", "Hand", "Bearer", "Gate11", "Gate1", "Jaw", "Seat", "Tally", "WirePost", "Bar", "Rack", "Roller", "Leaf", "StoneA", "StoneB", "StoneC", "StoneD", "StoneE", "StoneNamed", "Girder", "Eye", "Splice", "Clamp", "Bush", "Saddle", "Head"]),
    "cloth": (2048, ["ClothA", "ClothB", "ClothC", "Spreader", "Roll"]),
    "house": (2048, ["QuiltA", "QuiltB", "QuiltC", "QuiltTwin", "Plate", "Pipes", "HouseCorner", "HouseDoor", "HouseWindow", "HouseKeel", "HousePorch", "DoorHood", "GasBottles"]),
}


def draw():
    start(soft=0.004)
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((SHEETS / "ring.json").read_text()).items()})
    obs = [sector("TubePlain", 1, "plain"), sector("TubeHatch", 2, "hatch"), sector("TubeNew", 3, "new"), sector("TubeGone", 4, "gone"), cap(), hoop_frame(), bay(), *(post(k) for k in range(4)), *(girth(k) for k in range(4)),
           outrigger(), rail(), rack(), wrist(), number("N12", "n12"), number("N1", "n1"), number("N11", "n11"), spreader(), roll(), roller(), walk(), handrail("Hand"), bearer(), gate("Gate11", "eleven"), gate("Gate1", "one"), jaw(), seat(),
           splice(), clamp(), bush(), saddle(), head(), box_by_roller(), wire_post(), bar(), leaf(), stone("A", 1, "kg60"), stone("B", 2, "name1"), stone("C", 3, "kg40"), stone("D", 5, "name4"), stone("E", 8, "kg60"), named(), girder(), yard_eye(),
           clad("QuiltA", 3, "quilt"), clad("QuiltC", 4, "mended"), clad("QuiltB", 5, "loose"), clad("QuiltTwin", 8, "twin"), clad("Plate", 9, "plate"), clad("Pipes", 11, "pipes"), house_corner(), house_door(), house_window(), keel(), porch(), door_hood(), gas_bottles()]
    for name, seed, kind in (("ClothA", 1, "plain"), ("ClothB", 2, "patched"), ("ClothC", 3, "torn")):
        obs += [cloth(name, seed, False, kind), cloth(name, seed, True)]
    k = 0
    for ob in obs:  # each by itself, or one would shade another that it does not stand beside
        if ob.name.endswith("High"):
            ob.location = bpy.data.objects[ob.name[:-4]].location
            continue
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
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=2.4, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    # Its light is the sun and what the sun lies on: kit/ring.gdshaderinc. Boots go down the walk nearer to the rail than to the tube.
    s["lane"], s["dark"], s["lit"], s["ring"] = [0.22, 0.55], 1, "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
