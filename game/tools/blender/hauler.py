"""H-4 carries for everyone. The front of it, drawn again: every piece takes the place of the one of its name in droids.py, on the same joint.

blender --background --factory-startup --python tools/blender/hauler.py -- <work.blend> [look <picture.png> [i|j|f|u]]
docs/superpowers/specs/2026-12-31-the-droids.md has the cards. An arm is one drawing hung on both sides, not mirrored but turned over: what lies on
its +x is on top of the left arm and underneath the right one. So the two sides of it are made to differ, and each arm shows the world its own.

THE ARM       Two plates on edge with a ram between them, a cast forearm that folds into the gap, and a hand on a ball.
WHAT HOLDS IT A ball in the shoulder, a pin through the elbow, a pin at each end of the ram, a ball at the wrist. Every pin has a keeper and a nipple.
HOW OIL GETS BY  Through turning joints on the pins themselves, so that no hose is ever bent by the elbow.
WHAT RUBBED   The outer edge of the elbow, on doors. The insides of the claws. The rod. The edges the ram's grease never reached.
MENDED        One hose. A crack in the back of the upper arm, closed with a piece of something else.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, rounded, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "front": (2048, ["H4_Arm", "H4_Fore", "H4_Hand", "H4_Claw", "H4_Tip", "H4_Cyl", "H4_Rod"]),
}
SHEET = 2048  # how many dots high the sheet of marks is
ALONG = at(0, 0, 0, 0, -90)  # a lathe whose height runs down the limb, along -z


# --- what all of it is put together with -------------------------------------------------------------

def turned(p, mat, w, line, sides=16):
    """A line of (radius, height) turned about y, with as many sides as are asked for and no more."""
    rings, faces = [], []
    for r, h in line:
        rings.append([p.bm.verts.new(w @ Vector((r * math.cos(t * math.tau / sides), h, r * math.sin(t * math.tau / sides)))) for t in range(sides)] if r > 1e-6 else [p.bm.verts.new(w @ Vector((0, h, 0)))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == len(b) == 1:
            continue
        for t in range(sides):
            u = (t + 1) % sides
            faces.append(p.bm.faces.new([a[0], b[t], b[u]] if len(a) == 1 else [a[t], b[0], a[u]] if len(b) == 1 else [a[t], b[t], b[u], a[u]]))
    p._finish(faces, mat, 0, "edge")


def turned_part(p, mat, w, line, first, last, n):
    """The same, but only from `first` degrees to `last` and shut at both ends: a sheet bent round something. Along x, nought is where the limb points."""
    rows = [[w @ Vector((r * math.sin(math.radians(a)), h, -r * math.cos(math.radians(a)))) for r, h in line] for a in (first + (last - first) * k / n for k in range(n + 1))]
    skin(p, mat, rows)


def bolt(p, w, wide=0.017, high=0.007, mat="h4_bolt", turn=0.0):
    """A hexagon head standing along y, `wide` over its corners."""
    r = wide / 2
    turned(p, mat, w @ at(yaw=turn), [(r, -0.001), (r, high), (0, high)], 6)


def ringed(p, w, far, n, wide=0.017, high=0.007, first=0.0, odd=None, seed=1):
    """A ring of heads round y. `odd`: which of them came from another box."""
    q = random.Random(seed)
    for k in range(n):
        a = math.radians(first + k * 360 / n)
        bolt(p, w @ at(far * math.cos(a), 0, far * math.sin(a)), wide * (1.2 if k == odd else 1), high * (1.35 if k == odd else 1), "h4_bare" if k == odd else "h4_bolt", q.uniform(0, 60))


def shrunk(line, by):
    """An outline drawn in by so much all round."""
    pts = [Vector(q) for q in line]
    way = 1 if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else -1
    out = []
    for k, q in enumerate(pts):
        a, b = (q - pts[k - 1]).normalized(), (pts[(k + 1) % len(pts)] - q).normalized()
        n, m = Vector((-a.y, a.x)) * way, Vector((-b.y, b.x)) * way
        both = (n + m).normalized()
        out.append(tuple(q + both * by / max(0.5, both.dot(n))))
    return out


def arc(x, y, r, a, b, n):
    return [(x + r * math.cos(math.radians(a + (b - a) * k / n)), y + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


def milled(p, mat, w, line, thick, cut=0.002, pockets=(), deep=0.0, floor=None, holes=(), back=True):
    """A plate milled from the solid: in x and y, its back at z 0 and its face at `thick`, the corner of its face taken off by `cut`. `pockets`:
    (outline, [holes]) sunk `deep` into it, each with a floor of its own paint. `holes` go right through."""
    import bmesh
    made, under = [], []

    def sheet(loops, z, up, into):
        tmp = bmesh.new()
        edges, at_ = [], {}
        for ring in loops:
            vs = [tmp.verts.new((v[1][0], v[1][1], 0)) for v in ring]
            for v, (real, _) in zip(vs, ring):
                at_[v] = real
            edges += [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, 0, 1))
        for f in tmp.faces:
            vs = [at_[v] for v in f.verts]
            into.append(p.bm.faces.new(vs if (f.normal.z > 0) == up else vs[::-1]))
        tmp.free()

    def ring(pts, z):
        return [(p.bm.verts.new(w @ Vector((x, y, z))), (x, y)) for x, y in pts]

    def wall(a, b, into):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            into.append(p.bm.faces.new((a[k][0], a[j][0], b[j][0], b[k][0])))

    foot, brow = ring(line, 0), ring(line, thick - cut) if cut else None
    face = ring(shrunk(line, cut) if cut else line, thick)
    if cut:
        wall(foot, brow, made), wall(brow, face, made)
    else:
        wall(foot, face, made)
    tops, backs = [face], [foot]
    for lip, inner in pockets:
        a, b = ring(lip, thick), ring(shrunk(lip, deep * 0.12), thick - deep)
        wall(a, b, made)
        tops.append(a)
        rims = []
        for h in inner:
            c, d = ring(h, thick - deep), ring(h, 0)
            wall(c, d, under)
            rims.append(c)
            backs.append(d)
        sheet([b, *rims], thick - deep, True, under)
    for h in holes:
        a, b = ring(h, thick), ring(h, 0)
        wall(a, b, made)
        tops.append(a), backs.append(b)
    sheet(tops, thick, True, made)
    if back:
        sheet(backs, 0, False, made)
    p._finish(made, mat, 0, "edge")
    p._finish(under, floor or mat, 0, "edge")


def side(s, x):
    """Drawing on one side of a limb: x away from the joint, y to its back, z outward."""
    return at(s * x, 0, 0, s * 90)


def flip(line, s):
    return [(s * x, y) for x, y in line]


def onto(s, u, y, x):
    """A place on that side, u along the limb, with y standing outward: for heads, pins, glands."""
    return at(s * x, y, -u, 0, 0, -s * 90)


def bead(p, points, up, wide=0.009, seed=1, mat="h4_weld"):
    """A run of weld along `points`: low, uneven, the ripples of whoever drew it."""
    q, pts, up = random.Random(seed), [Vector(v) for v in points], Vector(up).normalized()
    rows = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / 0.022))
        rows += [a.lerp(b, k / n) for k in range(n)]
    rows.append(pts[-1])
    slot, vs = p._slot(mat), []
    for k, c in enumerate(rows):
        way = (rows[min(k + 1, len(rows) - 1)] - rows[max(k - 1, 0)]).normalized()
        out, w = way.cross(up).normalized(), wide * q.uniform(0.40, 0.62)
        vs.append([p.bm.verts.new(c + out * w - up * 0.001), p.bm.verts.new(c + up * wide * q.uniform(0.32, 0.50)), p.bm.verts.new(c - out * w - up * 0.001)])
    for a, b in zip(vs, vs[1:]):
        for j in (0, 1):
            f = p.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + up))


def line_(p, points, r=0.011, mat="h4_hose", bend=0.05, sides=8, ends=(True, True), nut="h4_bolt"):
    """A hose from fitting to fitting: at each end a pressed collar and the nut it is done up by."""
    pts = [Vector(q) for q in points]
    p.pipe(mat, pts, r, bend, sides)
    for on, a, b in ((ends[0], pts[0], pts[1]), (ends[1], pts[-1], pts[-2])):
        if on:
            w = aim(a, a + (b - a).normalized() * 0.02) @ at(0, -0.01, 0)
            turned(p, nut, w, [(r * 1.65, -0.004), (r * 1.65, r * 1.1), (r * 1.2, r * 1.2)], 6)
            turned(p, nut, w, [(r * 1.24, r * 1.1), (r * 1.24, r * 3.3), (r, r * 3.4)], 8)


def saddle(p, w, wide, high=0.026, long=0.026):
    """What holds a pair of hoses down: a black block and a steel strap over it with a bolt between them. `w`: on the plate, y outward, x along."""
    p.box("droid_rubber", w @ at(0, high / 2, 0), (long, high, wide), 0)
    p.box("h4_bare", w @ at(0, high + 0.0015, 0), (long * 0.72, 0.003, wide + 0.004), 0)
    bolt(p, w @ at(0, high + 0.003, 0), 0.015, 0.006)


def nipple(p, w):
    """For the grease gun."""
    turned(p, "h4_bare", w, [(0.0075, -0.002), (0.0075, 0.005), (0.004, 0.006), (0.005, 0.014), (0, 0.017)], 6)


def pinned(p, w, r, high=0.010, keeper=0.0):
    """The end of a pin, and the bar that is let into it so that it cannot turn or walk out: `keeper` is which way that lies."""
    turned(p, "droid_steel", w, [(r, -0.004), (r, high - 0.0025), (r - 0.0025, high), (0, high)], 14)
    k = w @ at(0, high - 0.004, 0, keeper) @ at(r * 0.98)
    p.box("h4_bare", k, (r * 1.5, 0.006, r * 0.70), 0)
    bolt(p, k @ at(r * 0.36, 0.003, 0), 0.013, 0.005)
    nipple(p, w @ at(-r * 0.2, high, 0))


def put(p, w, name, dots=8.0, turn=0.0, **more):
    """A mark at the size it was drawn for: `dots` of the sheet to the millimetre."""
    mark(p, w, name, (fit.MARKS[name][3] - fit.MARKS[name][1]) * SHEET / dots / 1000, turn, **more)


def smear(p, w, name, dots=4.0, turn=0.0, cuts=(6, 5), deep=0.02, lift=0.0009, jump=0.006):
    """A stain or a bare place out of the sheet of marks, laid over whatever is there, as seen from +z of `w`. It stops where that stops."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    high = (v1 - v0) * SHEET / dots / 1000
    p.bm.normal_update()
    wide, tree, w = high * shape, BVHTree.FromBMesh(p.bm), w @ at(0, 0, 0, 0, 0, turn)
    down, far, vs = -(w.to_3x3() @ Vector((0, 0, 1))).normalized(), {}, {}
    for i in range(cuts[0] + 1):
        for j in range(cuts[1] + 1):
            spot, normal, _, gone = tree.ray_cast(w @ Vector(((i / cuts[0] - 0.5) * wide, (j / cuts[1] - 0.5) * high, deep)), down, deep * 2.5)
            if spot is not None and abs(normal.dot(down)) > 0.35:
                far[i, j] = gone
                vs[i, j] = spot - down * lift
    slot, laid, made = p._slot("mark"), p.bm.faces.layers.int["laid"], {}
    for i in range(cuts[0]):
        for j in range(cuts[1]):
            four = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if any(q not in vs for q in four) or max(far[q] for q in four) - min(far[q] for q in four) > jump:
                continue
            f = p.bm.faces.new([made.setdefault(q, None) or made.__setitem__(q, p.bm.verts.new(vs[q])) or made[q] for q in four])
            f.material_index, f.smooth, f[laid] = slot, True, 1
            p.inward.append((f, f.calc_center_median() - down))
            for l, (a, b) in zip(f.loops, four):
                l[p.marked].uv = (u0 + (u1 - u0) * a / cuts[0], v0 + (v1 - v0) * b / cuts[1])


# --- the arm -----------------------------------------------------------------------------------------

UPPER, FORE = 0.72, 0.605
RAM = (0.23, -0.175), (0.23, -0.150)  # where its two ends are pinned: so far down each bone, and so far in


def arm():
    p = Raw("H4_Arm")
    plate = [*arc(0, 0, 0.140, 90, 270, 7), (0.105, -0.150), (0.178, -0.206), *arc(0.23, -0.175, 0.040, 220, 320, 4), (0.300, -0.172), (0.385, -0.120), *arc(UPPER, 0, 0.097, -90, 90, 12), (0.560, 0.100), (0.300, 0.137)]
    cuts = [[(0.190, -0.108), (0.190, 0.108), (0.233, 0.118), (0.290, -0.112)], [(0.262, 0.120), (0.392, 0.102), (0.392, -0.088), (0.316, -0.112)], [(0.410, 0.099), (0.552, 0.079), (0.552, -0.070), (0.410, -0.086)]]
    cuts = [[q for k, c in enumerate(t) for q in _eased(t, k, 0.014)] for t in cuts]
    through = [[arc(0.216, 0.02, 0.019, 0, 324, 9)], []]
    for s in (-1, 1):
        # On +x it is milled hollow, on -x it is shut by a long lid: the arm that shows its -x is the one that says what it may carry.
        pockets = [(flip(c, s), [flip(h, s) for h in (() if k == 2 else through[k])]) for k, c in enumerate(cuts)] if s > 0 else []
        milled(p, "h4_orange", side(s, 0.084), flip(plate, s), 0.017, 0.0025, pockets, 0.010, "h4_orange_in")
        # The shoulder: a cast cover on each cheek with a rubber lip under it, twelve bolts, and the end of what it turns on.
        w = onto(s, 0, 0, 0.101)
        turned(p, "droid_rubber", w, [(0.150, 0), (0.178, 0.001), (0.175, 0.009), (0.160, 0.012)], 22)
        turned(p, "h4_dark", w, [(0.163, 0.007), (0.167, 0.012), (0.166, 0.022), (0.156, 0.031), (0.116, 0.034), (0.108, 0.022), (0.078, 0.022), (0.072, 0.034), (0.066, 0.037), (0, 0.037)], 24)
        ringed(p, w @ at(0, 0.031, 0), 0.138, 12, 0.0196, 0.0070, 9, 4 if s > 0 else None, 3 + s)
        # The elbow: a slot-shaped cover with a cushion on it, over the bearing.
        cover, cushion = [(UPPER - 0.040 + a, b) for a, b in rounded(0.24, 0.160, 0.078, 5)], [(UPPER - 0.040 + a, b) for a, b in rounded(0.176, 0.096, 0.046, 4)]
        milled(p, "h4_dark", side(s, 0.101), flip(cover, s), 0.018, 0.005, back=False)
        milled(p, "h4_dark", side(s, 0.119), flip(cushion, s), 0.014, 0.008, back=False)
        for k, (u, y) in enumerate(((-0.082, 0.063), (0.0, 0.065), (0.056, 0.058), (0.0915, 0.028), (0.0915, -0.028), (0.056, -0.058), (0.0, -0.065), (-0.082, -0.063))):
            bolt(p, onto(s, UPPER - 0.040 + u, y, 0.119), 0.0150, 0.0055, turn=k * 23)
        # Where the ram's trunnion goes through.
        pinned(p, onto(s, *RAM[0], 0.101), 0.028, 0.012, 200 if s > 0 else 65)
    # What the body holds it by.
    turned(p, "h4_ball", at(0, 0, 0, 0, 0, 90), [(math.sqrt(0.148 ** 2 - x * x), x) for x in (-0.084, -0.056, -0.026)], 22)
    turned(p, "h4_ball", at(0, 0, 0, 0, 0, 90), [(math.sqrt(0.148 ** 2 - x * x), x) for x in (0.026, 0.056, 0.084)], 22)
    turned(p, "h4_rod", at(0, 0, 0, 0, 0, 90), [(0.1455, -0.026), (0.1425, -0.0245), (0.1430, 0), (0.1425, 0.0245), (0.1455, 0.026)], 22)  # the track the bearing runs in
    # Its back: one milled plate let in between the cheeks, screwed down both its edges, and carried on right up to the elbow.
    a, b = Vector((0, 0.124, -0.165)), Vector((0, 0.099, -0.664))
    along, long = (b - a).normalized(), (b - a).length
    up = Vector((1, 0, 0)).cross(along)
    w = Matrix(((1, 0, 0), tuple(along), tuple(up))).transposed().to_4x4()  # x across the limb, y down it, z out of its back
    w.translation = (a + b) / 2
    half = long / 2
    cuts = [[(-0.052, -half + 0.030), (0.052, -half + 0.030), (0.052, -0.075), (-0.052, -0.030)], [(-0.052, -0.012), (0.052, -0.057), (0.052, half - 0.092), (-0.052, half - 0.092)]]
    cuts = [[q for k, c in enumerate(t) for q in _eased(t, k, 0.012)] for t in cuts]
    milled(p, "h4_orange", w @ at(0, 0, -0.010), [(-0.084, -half), (0.084, -half), (0.084, half), (-0.084, half)], 0.014, 0, [(c, []) for c in cuts], 0.009, "h4_orange_in", back=False)
    for s in (-1, 1):
        for k in range(8):
            if (s, k) != (1, 5):
                bolt(p, w @ at(s * 0.069, -half + 0.030 + k * 0.047, 0.004, 0, FACE), 0.0130, 0.0055, turn=k * 29 + s)
    # Across its end a black casting that shuts the gap against the drum, with a lip of rubber on it that wipes the drum clean.
    p.box("h4_dark", w @ at(0, half - 0.040, 0.007), (0.160, 0.066, 0.020), 0.005)
    p.box("droid_rubber", w @ at(0, half + 0.002, 0.000), (0.156, 0.022, 0.016), 0.003)
    for x in (-0.062, -0.022, 0.022, 0.062):
        bolt(p, w @ at(x, half - 0.040, 0.017, 0, FACE), 0.0170, 0.0070, turn=x * 900)
    # The grease that both ends of it need, in a thin pipe along one edge.
    pipe = [Vector((0.040, y, 0.010)) for y in (-half + 0.030, half - 0.090)]
    p.pipe("h4_bare", [w @ q for q in pipe], 0.0045, 0.015, 6)
    for y in (-half + 0.022, half - 0.082):  # it goes in at each end by a union on a block of its own
        p.box("h4_dark", w @ at(0.040, y, 0.010), (0.026, 0.024, 0.020), 0.002)
        bolt(p, w @ at(0.040, y, 0.020, 0, FACE), 0.0150, 0.0080)
    for y in (-0.13, 0.05):
        p.box("h4_bolt", w @ at(0.036, y, 0.004), (0.030, 0.012, 0.012), 0)
    hoses_up(p)
    lead(p)
    # Marks. Where the oil has been, and where it met doors.
    for s in (-1, 1):
        smear(p, side(s, 0.101) @ at(s * 0.225, -0.150, 0), "greased1" if s > 0 else "greased2", 3.4, 0, (8, 7))
        smear(p, side(s, 0.101) @ at(s * (UPPER - 0.110), -0.070 * s, 0), "greased1", 4.0, 40 * s, (6, 5), 0.03, 0.0009, 0.012)
        smear(p, side(s, 0.119) @ at(s * (UPPER + 0.050), 0.035, 0), "rub1" if s > 0 else "rub2", 6.0, 60 + s * 12, (6, 4), 0.03, 0.0009, 0.012)
    put(p, side(1, 0.091) @ at(0.481, -0.018, 0), "clear", 4.4, 0)
    smear(p, side(1, 0.101) @ at(0.415, -0.095, 0.0), "scores", 4, -8, (6, 2))
    smear(p, side(-1, 0.101) @ at(-0.330, 0.112, 0.0), "scores", 4, 5, (6, 2))
    return p


def _eased(line, k, r):
    """One corner of an outline, taken round in two steps."""
    q, a, b = Vector(line[k]), Vector(line[k - 1]), Vector(line[(k + 1) % len(line)])
    d, e = q + (a - q).normalized() * r, q + (b - q).normalized() * r
    return [tuple(d), tuple((d + e + q * 2) / 4), tuple(e)]


def swivel(p, u, y, low, half):
    """Half of a turning joint for oil on +x of a limb: a drum about the pin, `low` out."""
    w = onto(1, u, y, low)
    turned(p, "h4_bolt", w, [(0.030, 0), (0.032, 0.003), (0.032, half - 0.003), (0.030, half), (0, half)], 12)


def hoses_up(p):
    """On +x: oil down to the elbow and back. The one that burst was changed for what there was, a grey one a size too long."""
    swivel(p, 0, 0, 0.138, 0.030)
    swivel(p, UPPER, 0, 0.133, 0.023)
    x0, x1 = 0.153, 0.1445
    line_(p, [(x0, 0.030, -0.030), (x0, 0.082, -0.075), (0.1165, 0.098, -0.160), (0.1165, 0.082, -0.430), (x1, 0.060, -0.600), (x1, 0.030, -0.690)], 0.011, bend=0.045)
    line_(p, [(x0, -0.005, -0.042), (x0, 0.036, -0.090), (0.1165, 0.070, -0.170), (0.130, 0.030, -0.320), (0.1165, 0.054, -0.430), (x1, 0.024, -0.590), (x1, 0.002, -0.678)], 0.0115, "h4_hose_new", 0.045, nut="h4_bare")
    for u, y, turn in ((0.185, 0.082, 0), (0.440, 0.067, 5)):
        saddle(p, onto(1, u, y, 0.101) @ at(yaw=90 + turn), 0.066, 0.031)


def lead(p):
    """On -x: a lead to the elbow's own eye, clipped along the edge; and the lid of the box it runs from."""
    line_(p, [(-0.129, -0.055, -0.150), (-0.109, -0.080, -0.205), (-0.109, -0.090, -0.300), (-0.109, -0.075, -0.480), (-0.112, -0.040, -0.566)], 0.0065, bend=0.03, sides=6, nut="droid_rubber")
    for u, y in ((0.255, -0.0865), (0.420, -0.081)):
        w = onto(-1, u, y, 0.101)
        p.box("h4_bare", w @ at(0, 0.009, 0), (0.016, 0.018, 0.017), 0)
        bolt(p, w @ at(0, 0, 0.020), 0.011, 0.005)
    # The lid: eight bolts, a gasket that has crept out, and what it says.
    w = side(-1, 0.101)
    lid = [(-0.196, 0.092), (-0.196, -0.058), (-0.206, -0.068), (-0.536, -0.048), (-0.546, -0.038), (-0.546, 0.062), (-0.536, 0.072), (-0.206, 0.102)]
    milled(p, "droid_rubber", w, shrunk(lid, -0.003), 0.003, 0, back=False)
    milled(p, "h4_plate", w @ at(0, 0, 0.003), lid, 0.007, 0.002, back=False)
    for k, (u, y) in enumerate(((0.208, 0.088), (0.318, 0.079), (0.428, 0.069), (0.533, 0.059), (0.208, -0.055), (0.318, -0.049), (0.428, -0.043), (0.533, -0.036))):
        bolt(p, onto(-1, u, y, 0.111), 0.0150, 0.0055, turn=k * 31)
    put(p, w @ at(-0.371, 0.017, 0.010), "swl", 4, 0)


def fore():
    p = Raw("H4_Fore")
    # What turns in the elbow, a lip at each end of it.
    turned(p, "h4_ball", at(0, 0, 0, 0, 0, 90), [(0.062, -0.081), (0.074, -0.081), (0.076, -0.079), (0.076, 0.079), (0.074, 0.081), (0.062, 0.081)], 20)
    cast = [*arc(0, 0, 0.0800, 90, 270, 9), (0.110, -0.088), (0.440, -0.066), (0.492, -0.060), (0.492, 0.060), (0.440, 0.066), (0.110, 0.088)]
    cuts = [[(0.098, -0.046), (0.098, 0.066), (0.160, 0.064), (0.205, -0.060), (0.118, -0.066)], [(0.182, 0.062), (0.305, 0.052), (0.305, -0.050), (0.226, -0.057)], [(0.322, 0.050), (0.480, 0.038), (0.480, -0.038), (0.322, -0.049)]]
    cuts = [[q for k, c in enumerate(t) for q in _eased(t, k, 0.012)] for t in cuts]
    for s in (-1, 1):
        milled(p, "h4_dark", side(s, 0.0), flip(cast, s), 0.066, 0.011, [(flip(c, s), []) for c in cuts], 0.024, "h4_dark_in", back=False)
        # Two lugs for the end of the ram.
        lug = [(0.150, -0.075), (0.196, -0.158), *arc(0.23, -0.150, 0.035, 200, 340, 6), (0.264, -0.158), (0.310, -0.070)]
        milled(p, "h4_dark", side(s, 0.022), flip(lug, s), 0.017, 0.003)
        pinned(p, onto(s, *RAM[1], 0.039), 0.021, 0.009, 110)
    # Round the end of it a sheet of steel, bent to it and held along both its edges: this is what doors are knocked with.
    turned_part(p, "h4_plate", at(0, 0, 0, 0, 0, 90), [(0.0790, -0.0585), (0.0830, -0.0575), (0.0830, 0.0575), (0.0790, 0.0585)], 80, 226, 12)
    for a in (87, 219):
        for k in range(4):
            bolt(p, at(0, 0, 0, 0, a - 90) @ at((k - 1.5) * 0.031, 0.083, 0), 0.0125, 0.0045, turn=k * 19)
    smear(p, at(0, 0, 0, 0, 180 + 150) @ at(0.022, 0, 0.083), "rub1", 5.0, 84, (9, 3), 0.05, 0.0009, 0.012)
    # The wrist: it draws in to a neck, and on the neck is the ball the hand turns on.
    w = at(0, 0, -0.490, 180)
    milled(p, "droid_steel", w, rounded(0.150, 0.140, 0.026, 2), 0.018, 0.002, back=False)
    for k, (x, y) in enumerate(((-0.058, -0.053), (0, -0.057), (0.058, -0.053), (0.061, 0), (0.058, 0.053), (0, 0.057), (-0.058, 0.053), (-0.061, 0))):
        bolt(p, w @ at(x, y, 0.018, 0, FACE), 0.0150, 0.0080, turn=k * 13)
    turned(p, "h4_dark", ALONG @ at(0, 0.5, 0), [(0.050, 0.007), (0.050, 0.016), (0.041, 0.022), (0.037, 0.046)], 16)
    turned(p, "droid_steel", ALONG @ at(0, FORE, 0), [(0.037, -0.062), (0.036, -0.047), *((0.058 * math.sin(math.radians(a)), -0.058 * math.cos(math.radians(a))) for a in (40, 62, 90, 125, 180))], 16)
    # The lid over its valves, on the side that looks at whoever stands before it. That is where it says so.
    slope = math.degrees(math.atan2(0.024, 0.33))
    w = at(0, 0.0800, -0.262) @ Matrix.Rotation(math.radians(-slope), 4, "X") @ at(0, 0, 0, 0, -90)
    lid = rounded(0.092, 0.240, 0.014, 2)
    milled(p, "droid_rubber", w, rounded(0.098, 0.246, 0.016, 2), 0.003, 0, back=False)
    milled(p, "h4_plate", w @ at(0, 0, 0.003), lid, 0.007, 0.002, back=False)
    for k, (x, y) in enumerate(((-0.037, -0.110), (0.037, -0.110), (-0.037, 0.0), (0.037, 0.0), (-0.037, 0.110), (0.037, 0.110))):
        if k != 3:  # and the sixth has been lost
            bolt(p, w @ at(x, y, 0.010, 0, FACE), 0.0125, 0.0045, turn=k * 17)
    put(p, w @ at(0, 0, 0.010), "bars", 3, 0)
    # Where it stops against the upper arm when it is straight.
    s = at(0, 0.095, -0.075)
    p.box("h4_dark", s, (0.085, 0.030, 0.050), 0.004)
    p.box("droid_rubber", s @ at(0, 0.002, 0.030), (0.078, 0.026, 0.016), 0.004)
    for x in (-0.026, 0.026):
        bolt(p, s @ at(x, 0.015, -0.004), 0.0170, 0.0070, turn=x * 700)
    # Oil: it comes off the pin on +x, stands out in a loop so that nothing drags on the unions, and goes in again above the wrist.
    swivel(p, 0, 0, 0.157, 0.024)
    turned(p, "h4_bolt", onto(1, 0, 0, 0.181), [(0.016, -0.001), (0.016, 0.010), (0, 0.010)], 6)
    for y, mat, nut, out in ((0.016, "h4_hose_new", "h4_bare", 0.030), (-0.016, "h4_hose", "h4_bolt", 0.0)):
        line_(p, [(0.169, y, -0.034), (0.172 + out * 0.4, y * 1.3 + out, -0.100), (0.128 + out, y * 1.2 + out, -0.190), (0.0825, y, -0.285), (0.0825, y, -0.400), (0.076, y * 1.15, -0.445), (0.060, y * 1.2, -0.478)], 0.011, mat, 0.045, nut=nut)
    p.box("h4_dark", at(0.054, 0, -0.316), (0.034, 0.066, 0.040), 0.003)
    saddle(p, onto(1, 0.316, 0, 0.068) @ at(yaw=90), 0.064, 0.029)
    # And on -x the lead goes on to the wrist.
    line_(p, [(-0.080, 0.028, -0.040), (-0.092, 0.040, -0.085), (-0.073, 0.052, -0.150), (-0.073, 0.0545, -0.330), (-0.073, 0.0490, -0.486)], 0.0065, bend=0.03, sides=6, nut="droid_rubber")
    smear(p, side(-1, 0.066) @ at(-0.245, 0.062, 0), "scores", 4, 5, (6, 2))
    smear(p, side(1, 0.066) @ at(0.45, 0.050, 0), "rub2", 4, 4, (5, 4))
    put(p, side(-1, 0.042) @ at(-0.400, 0.0, 0), "knocks", 4, 180)
    return p


def cylinder():
    """The ram: pinned by its middle, its rod right through it, so that as much oil goes in at one end as comes out at the other. Runs along -z."""
    p = Raw("H4_Cyl")
    turned(p, "h4_dark", ALONG, [(0.024, -0.160), (0.040, -0.160), (0.044, -0.155), (0.044, -0.128), (0.0385, -0.126), (0.0385, -0.026), (0.046, -0.024), (0.046, 0.024), (0.0385, 0.026), (0.0385, 0.146), (0.045, 0.148), (0.045, 0.172), (0.041, 0.177), (0.030, 0.177)], 16)
    turned(p, "h4_bare", ALONG, [(0.030, 0.176), (0.030, 0.183), (0.027, 0.186), (0.0186, 0.186)], 16)
    for z in (0.160, -0.142):
        ringed(p, ALONG @ at(0, z + (0.017 if z > 0 else -0.018), 0, 0, 0 if z > 0 else 180), 0.033, 6, 0.0105, 0.005, seed=5)
    for s in (-1, 1):
        turned(p, "droid_steel", at(0, 0, 0, 0, 0, -90 * s), [(0.026, 0.036), (0.026, 0.058), (0.022, 0.060), (0.022, 0.082)], 12)
    # Oil comes to it through one of those pins, and goes by a hose to each end.
    for y in (1, -1):
        p.box("h4_dark", at(0, y * 0.046, 0.0), (0.040, 0.022, 0.034), 0.002)
        for z, far in ((-0.142, -1), (0.160, 1)):
            p.box("h4_bolt", at(0, y * 0.047, -z), (0.024, 0.014, 0.022), 0.002)
        z = 0.160 if y > 0 else -0.142
        out = 1 if z > 0 else -1
        line_(p, [(0, y * 0.050, -out * 0.017), (0, y * 0.060, -out * 0.050), (0, y * 0.064, -out * 0.085), (0, y * 0.056, -z + out * 0.012)], 0.0075, "h4_hose", 0.02, 7)
    return p


def rod():
    p = Raw("H4_Rod")
    turned(p, "droid_steel", at(0, 0, 0, 0, 0, 90), [(0.020, -0.019), (0.030, -0.019), (0.033, -0.016), (0.033, 0.016), (0.030, 0.019), (0.020, 0.019)], 14)
    turned(p, "droid_steel", ALONG, [(0.022, 0.022), (0.022, 0.036), (0.027, 0.0365), (0.027, 0.050), (0.018, 0.051)], 6)
    turned(p, "h4_rod", ALONG, [(0.0185, 0.045), (0.0185, 0.483), (0.0160, 0.486), (0, 0.486)], 14)
    return p


def hand():
    """A ring that takes the ball, a motor that turns the rest of it round, and a star of three arms with a fork at the end of each."""
    p = Raw("H4_Hand")
    turned(p, "droid_rubber", ALONG, [(0.0585, -0.022), (0.068, -0.024), (0.073, -0.016), (0.071, -0.004)], 18)
    turned(p, "h4_dark", ALONG, [(0.069, -0.010), (0.076, -0.008), (0.080, 0.006), (0.092, 0.014), (0.103, 0.019), (0.105, 0.025), (0.105, 0.064), (0.101, 0.070), (0.090, 0.071)], 20)
    turned(p, "shadow", ALONG, [(0.092, 0.066), (0.092, 0.080)], 20)
    turned(p, "droid_steel", ALONG, [(0.090, 0.0745), (0.101, 0.075), (0.104, 0.079), (0.104, 0.094), (0.098, 0.098), (0, 0.098)], 20)
    ringed(p, ALONG @ at(0, 0.0085, 0) @ at(0, 0, 0, 0, 180) @ at(0, -0.004, 0), 0.088, 6, 0.0125, 0.007, 30, None, 2)
    star = []
    for k in range(3):
        for a, r in ((-52, 0.060), (-26, 0.118), (-14, 0.134), (14, 0.134), (26, 0.118), (52, 0.060)):
            t = math.radians(90 + k * 120 + a)
            star.append((r * math.cos(t), r * math.sin(t)))
    milled(p, "h4_dark", at(0, 0, -0.098, 180), star, 0.018, 0.004)
    # What shuts it: a plunger down the middle, ringed like a rack, and each finger has the piece of a gear on its root that runs in it.
    rack = [(0.055, 0.112)]
    for k in range(4):
        rack += [(0.055, 0.1165 + k * 0.0088), (0.061, 0.1185 + k * 0.0088), (0.061, 0.1215 + k * 0.0088), (0.055, 0.1235 + k * 0.0088)]
    turned(p, "h4_bare", ALONG, [*rack, (0.055, 0.153), (0.048, 0.157), (0.030, 0.157), (0.028, 0.152), (0, 0.152)], 16)
    bolt(p, ALONG @ at(0, 0.152, 0), 0.028, 0.010)
    for k in range(3):
        w = at(0, 0, 0, 0, 0, k * 120)
        for s in (-1, 1):
            lug = [(0.100, 0.066), (0.100, 0.130), (0.122, 0.126), *[(0.118 + a, 0.098 + b) for a, b in arc(0, 0, 0.026, 60, -60, 4)], (0.114, 0.066)]
            milled(p, "droid_steel", w @ side(s, 0.030), flip(lug, s), 0.011, 0.002)
            turned(p, "h4_bare", w @ onto(s, 0.118, 0.098, 0.041), [(0.015, -0.001), (0.015, 0.004), (0, 0.004)], 10)
        # The little ram that shuts it, shut in the motor: only its yoke shows.
        p.box("h4_dark", w @ at(0, 0.103, -0.045), (0.050, 0.020, 0.056), 0.004)
        bolt(p, w @ at(0, 0.113, -0.045), 0.0125, 0.004)
    return p


def claw():
    """One finger's first bone, 0.17 along -z, its back to +y: a steel link milled hollow from both sides."""
    p = Raw("H4_Claw")
    line = [*arc(0, 0, 0.024, 90, 270, 4), (0.050, -0.029), (0.118, -0.028), *arc(0.17, 0, 0.0215, -90, 90, 4), (0.110, 0.034), (0.048, 0.035)]
    cut = [(0.036, -0.016), (0.036, 0.020), (0.110, 0.022), (0.140, 0.010), (0.140, -0.010), (0.112, -0.017)]
    for s in (-1, 1):
        milled(p, "h4_claw", side(s, 0), flip(line, s), 0.022, 0.003, [(flip(cut, s), [])], 0.015, "h4_dark_in", back=False)
        turned(p, "h4_bare", onto(s, 0, 0, 0.022), [(0.014, -0.001), (0.014, 0.005), (0, 0.005)], 10)
        turned(p, "h4_bare", onto(s, 0.17, 0, 0.022), [(0.013, -0.001), (0.013, 0.013), (0.010, 0.015), (0, 0.015)], 10)
    # The piece of a gear that the plunger drives it by.
    gear = [(0.020, 0.004), (-0.020, 0.004)]
    for k in range(8):
        a = 196 + k * 19.5
        gear += [(r * math.cos(math.radians(a + b)), r * math.sin(math.radians(a + b))) for b, r in ((0, 0.0325), (4.5, 0.0405), (10, 0.0405), (14.5, 0.0325))]
    milled(p, "h4_bare", side(1, -0.0085), gear, 0.017, 0)
    # Along its back the bar that bends the tip when the root turns, an eye at each end of it.
    for z, y in ((-0.012, 0.0400), (-0.158, 0.0360)):
        turned(p, "h4_bolt", at(0, y, z, 0, 0, 90), [(0.004, -0.0075), (0.0125, -0.0075), (0.0125, 0.0075), (0.004, 0.0075)], 10)
        turned(p, "h4_bare", at(0, y, z, 0, 0, 90), [(0, -0.017), (0.0065, -0.017), (0.0065, 0.017), (0, 0.017)], 8)
        for s in (-1, 1):
            p.box("h4_claw", at(s * 0.0125, y - 0.010, z), (0.007, 0.030, 0.022), 0)
    p.pipe("h4_bare", [(0, 0.0397, -0.020), (0, 0.0363, -0.150)], 0.0062, 0.01, 7)
    return p


def tip():
    """Its end: two cheeks and a nose, and let into it a pad with teeth, held by two pins, which is all of a hand that is ever changed."""
    p = Raw("H4_Tip")
    line = [*arc(0, 0, 0.022, 60, 240, 4), (0.034, -0.016), (0.150, -0.022), (0.172, -0.026), (0.178, -0.018), (0.168, -0.002), (0.140, 0.016), (0.090, 0.028), (0.040, 0.030)]
    for s in (-1, 1):
        milled(p, "h4_claw", side(s, 0.0), flip(line, s), 0.0225, 0.003, back=False)
        milled(p, "h4_claw", side(s, 0.0225), flip([*arc(0, 0, 0.023, 90, 270, 5), (0.040, -0.014), (0.052, 0.0), (0.040, 0.020)], s), 0.011, 0.002)
        for u in (0.070, 0.135):
            turned(p, "h4_bare", onto(s, u, -0.012, 0.0225), [(0.0065, -0.001), (0.0065, 0.004), (0, 0.004)], 7)
    teeth, n = [(0.036, -0.018)], 7
    for k in range(n):
        u = 0.040 + k * 0.0185
        teeth += [(u + 0.002, -0.036), (u + 0.009, -0.037), (u + 0.0135, -0.027)]
    teeth += [(0.174, -0.026), (0.170, -0.012), (0.036, -0.012)]
    milled(p, "h4_teeth", at(-0.026, 0, 0, 90), teeth, 0.052, 0, holes=())
    return p


BODY = (arm, fore, cylinder, rod, hand, claw, tip)


# --- a quick look, by the processor alone --------------------------------------------------------------

def bone(a, b, hinge):
    z = (a - b).normalized()
    x = (hinge - z * hinge.dot(z)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = a
    return m


def posed(s, to=None, way=None, shut=0.55):
    """The same sums as DroidModel.reach: where each piece of one arm is."""
    to, way = Vector(to or (s * 0.72, 0.46, -1.78)), Vector(way or (-s * 0.15, -0.85, -0.5)).normalized()
    from_ = Vector((s * 0.98, 1.08, -1.04))
    line = to - way * 0.30 - from_
    far, n = min(max(line.length, 0.30), (UPPER + FORE) * 0.985), line.normalized()
    along = (UPPER ** 2 - FORE ** 2 + far * far) / (2 * far)
    out = Vector((s, 0.68, 0.20))
    out = (out - n * out.dot(n)).normalized()
    elbow, wrist = from_ + n * along + out * math.sqrt(max(0, UPPER ** 2 - along ** 2)), from_ + n * far
    hinge = out.cross(-n).normalized()
    a, f = bone(from_, elbow, hinge), bone(elbow, wrist, hinge)
    one, two = a @ Vector((0, -0.175, -0.23)), f @ Vector((0, -0.150, -0.23))
    h = bone(wrist, wrist + way, hinge)
    got = [("H4_Arm", a), ("H4_Fore", f), ("H4_Cyl", bone(one, two, hinge)), ("H4_Rod", bone(two, one, hinge)), ("H4_Hand", h)]
    for c in range(3):
        root = h @ Matrix.Rotation(c * math.tau / 3, 4, "Z") @ (Matrix.Translation((0, 0.098, -0.118)) @ Matrix.Rotation(0.62 + (-0.42 - 0.62) * shut, 4, "X"))
        got += [("H4_Claw", root), ("H4_Tip", root @ Matrix.Translation((0, 0, -0.17)) @ Matrix.Rotation(-(0.35 + 0.60 * shut), 4, "X"))]
    return got


SHOTS = {"i": ((-2.3, 1.34, -2.1), (-0.95, 1.0, -1.3), 72), "j": ((-1.6, 1.0, -2.5), (-0.72, 0.5, -1.75), 72), "f": ((-1.2, 1.34, -4.0), (0, 0.95, -0.6), 72), "u": ((-1.75, 1.75, -2.2), (-1.05, 0.95, -1.45), 50), "r": ((1.75, 1.7, -2.4), (1.05, 0.95, -1.45), 50), "n": ((-1.3, 1.1, -2.6), (-0.9, 0.75, -1.65), 50)}


def look(path, which, poses=()):
    """Plain paints, one lamp by the head that looks, and the processor: to see shapes by, while others have the card."""
    paints = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
    put_, sc = shapes.TO_BLENDER, bpy.context.scene
    drawn = {o.name: o for o in bpy.data.objects}
    for s in (-1, 1):
        for name, m in posed(s, *poses):
            if name in drawn:
                o = bpy.data.objects.new(name + "Now", drawn[name].data)
                new = o.modifiers.new("wn", "WEIGHTED_NORMAL")
                new.keep_sharp, new.weight = True, 60
                sc.collection.objects.link(o)
                o.matrix_world = put_ @ m @ put_.inverted()
    for o in drawn.values():
        o.hide_render = True
    for m in bpy.data.materials:
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        k = paints.get(m.name)
        if m.name == "mark":
            t, u = m.node_tree.nodes.new("ShaderNodeTexImage"), m.node_tree.nodes.new("ShaderNodeUVMap")
            t.image, u.uv_map = bpy.data.images.load(str(Path(__file__).resolve().parents[2] / "assets/marks/hauler.png")), "mark"
            m.node_tree.links.new(u.outputs[0], t.inputs[0]), m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]), m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
        else:
            b.inputs["Base Color"].default_value = (*(k["colour"] if k else (0.01, 0.01, 0.01)), 1)
            b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (k or {}).get("rough", 0.6), (k or {}).get("metal", 0.0)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.sensor_fit = cam, "VERTICAL"
    bpy.ops.mesh.primitive_plane_add(size=30)
    dull = bpy.data.materials.new("floor")
    dull.diffuse_color = (0.1, 0.1, 0.1, 1)
    dull.use_nodes = True
    dull.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.09, 0.09, 1)
    bpy.context.object.data.materials.append(dull)
    lamps = []
    for watts, size in ((22, 0.15), (170, 2.0), (90, 2.0)):
        l = bpy.data.lights.new("l", "AREA")
        l.energy, l.size = watts, size
        lamps.append(bpy.data.objects.new("l", l))
        sc.collection.objects.link(lamps[-1])
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.055, 0.06, 1)
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", "CPU", 20, True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    for one in which:
        eye, to, wide = SHOTS[one]
        cam.data.angle = math.radians(wide)
        a, b = put_ @ Vector(eye), put_ @ Vector(to)
        cam.location, cam.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
        for o, at_ in zip(lamps, (a + Vector((0.2, 0, 0.5)), Vector((-4, 5, 6)), Vector((5, -2, 6)))):
            o.location, o.rotation_euler = at_, (b - at_).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = path.replace(".png", f"_{one}.png")
        bpy.ops.render.render(write_still=True)


def main(out):
    start()
    marks_of("hauler")
    for make in BODY:
        make().done()
    for o in bpy.data.objects:
        print(f"wrote {o.name}: {sum(len(f.vertices) - 2 for f in o.data.polygons)} triangles drawn", flush=True)
    if "look" in sys.argv:
        k = sys.argv.index("look")
        bpy.context.view_layer.update()
        for o in bpy.data.objects:  # each by itself: here they all stand on one spot
            fit.settle_marks([o])
        look(sys.argv[k + 1], sys.argv[k + 2] if len(sys.argv) > k + 2 else "u")
        return
    names = [o.name for o in bpy.data.objects]
    finish(out, {n: [(k * 5.0, 0, 0, 0)] for k, n in enumerate(names)}, (), PAGES, [], {"front": lambda c: (math.floor(c.y / 0.22), math.floor(c.z / 0.22))})
    for n in names:
        print(f"wrote {n}: {sum(len(f.vertices) - 2 for f in bpy.data.objects[n].data.polygons)} triangles", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
