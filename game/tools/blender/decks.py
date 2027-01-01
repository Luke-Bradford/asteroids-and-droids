"""The deck of Mill Hall 4 and the rock spilt on it.

blender --background --factory-startup --python tools/blender/decks.py -- <work.blend>

HOW IT IS MADE: plate, 2.4 by 8 m, laid along the ship and butted; welded down to the frames under it and to each other. Its joints, its welds, its
coat and all that a hundred years did to it are drawn by kit/skin_deck.gdshader by where in the hall a thing is, from tools/deck_plan.py's two pictures
of the whole floor, so no metre of it comes twice. WHAT HOLDS THINGS: sockets to lash to, a pot let into the plate with a bar across it. WHAT LIFTS:
the lids over the two gutters and over the cable way, and nothing else. WHAT WAS MENDED: plates welded over holes, a lid that is another's, the feet of
a table that was burnt off and never ground flat. Tread plate only where it is wet underfoot, on the gutters' lids.
The heaps are shaped by tools/blender/heaps.py, which the picture of the floor is strewn from too.

FIXED, and counted on elsewhere to the centimetre:
  y = 0 is what is walked on (a plain box in mill/mill_solid.gd). Nothing here that a foot could meet stands over 8 mm, no lid over 3.
  Deck0..3 are 8 m of the hall each, their nought in the middle of the bay; DECKS in halls/mill_hall.gd says which stands where. Plate is every bay's.
  The gutters run at x = -13.75 (1.5 m wide) and 13.70 (1.6), the cable way at 0.60 (0.8). The yellow lines at -7.6 and 11.4 are the shader's.
  Mound0..3, Spill0..3, Drift0..5: the names, the noughts, and no wider or longer than HALF in heaps.py: CLEAR in halls/mill_hall.gd drops a heap that
  would lie where a machine stands. What is solid of them is what is of dk_bed and dk_lump.
  LitterChip0..2: loose stones, halls/litter.gd strews them, by chance and where tools/deck_plan.py says (loose.bin): 26, 20 and 16 mm there and here.
  The line x = -6.95 to -5.65, and on over to the door, is the sleds' (tools/blender/track.py, let into this deck), and what the mills stand on is theirs:
  nothing else is put there.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import heaps  # noqa: E402
import track  # noqa: E402
from fit import Raw, fillet, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, pierced, rounded, skin  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "deck": (4096, ["Deck0", "Deck1", "Deck2", "Deck3", "DeckOnce"]),
    "plate": (512, ["Plate"]),
    "rails": (2048, ["Track0", "Track1", "Track2", "Track3"]),
    "heaps": (2048, ["Mound0", "Mound1", "Mound2", "Mound3", "Spill0", "Spill1", "Spill2", "Spill3", "Drift0", "Drift1", "Drift2", "Drift3", "Drift4", "Drift5", "LitterChip0", "LitterChip1", "LitterChip2"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's

GUTTERS = ((-13.75, 1.50), (13.70, 1.60))
CABLES = (0.60, 0.80)
SOCKETS = (-16.3, -12.3, -8.6, 11.9, 16.3)  # across the hall; along it at every other frame's half, 4 m apart
ALONG = (-2.0, 2.0)
POT = 0.062
EDGE = 20.3  # past the wall's foot


def flat(x, y, z, yaw=0.0):
    """Lying: what is drawn in x and y lies on the deck, x to starboard and y forward, and what stands out of it, z, stands up."""
    return at(x, y, z, yaw) @ at(pitch=-FACE)


# --- the plate itself --------------------------------------------------------------------------------------------------------------------------

def plate():
    """What is walked on, between the lids and round the sockets. All flat: what it is made of is in the shader."""
    p = Raw("Plate")
    slot = p._slot("dk_deck")
    cuts = sorted([(c - w / 2, c + w / 2) for c, w in (*GUTTERS, CABLES)])
    lo = -EDGE
    for a, b in (*cuts, (EDGE, EDGE)):
        tmp, loops = bmesh.new(), []
        rings = [[(lo, -4), (a, -4), (a, 4), (lo, 4)]]
        rings += [[(x + POT * math.cos(k * math.tau / 20), z + POT * math.sin(k * math.tau / 20)) for k in range(20)] for x in SOCKETS if lo < x < a for z in ALONG]
        for line in rings:
            vs = [tmp.verts.new((x, z, 0)) for x, z in line]
            loops += [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=False, edges=loops, normal=(0, 0, 1))
        got = {v: p.bm.verts.new((v.co.x, 0, v.co.y)) for v in tmp.verts}
        for f in tmp.faces:
            q = p.bm.faces.new([got[v] for v in f.verts])
            q.material_index, q.smooth = slot, True
            p.inward.append((q, q.calc_center_median() + Vector((0, 9, 0))))
        tmp.free()
        lo = b
    for c, w in (*GUTTERS, CABLES):  # and black under the lids: the gutter's own bottom, wet or dry, is not to be made out
        for up, *line in (((1, 0, 0), (-1, -0.004), (-1, -0.17)), ((0, 1, 0), (-1, -0.17), (1, -0.17)), ((-1, 0, 0), (1, -0.17), (1, -0.004))):
            track.along(p, "shadow", [[Vector((c + t * (w / 2 + 0.004), y, z)) for t, y in line] for z in (-4, 4)], Vector(up), False)
    p.done()


# --- 8 m of what is let into it ------------------------------------------------------------------------------------------------------------------

def lid(p, x, z, wide, long, mat="dk_tread", up=0.002, holes=2, turn=0.0):
    """A lid, laid in and held by its weight. `holes`: to put a hook in, one pair at either end."""
    cut = [[(sx * (wide / 2 - 0.17) + a, sz * (long / 2 - 0.13) + b) for a, b in rounded(0.095, 0.026, 0.0125, 3)] for sx in (-1, 1) for sz in (-1, 1)][:holes * 2]
    pierced(p, mat, flat(x, up - 0.006, z, turn), rounded(wide - 0.012, long - 0.012, 0.010, 2), cut, 0.012, 0.0022)


def grate(p, x, z, wide, long):
    """Bars on edge in a frame, where water is to go down: 32 mm apart, a rod across them every hand's breadth."""
    w, l, d = wide - 0.014, long - 0.014, 0.030
    for s in (-1, 1):
        p.box("dk_lid", at(x + s * (w / 2 - 0.004), 0.001 - d / 2, z), (0.008, d, l), 0.0015)
        p.box("dk_lid", at(x, 0.001 - d / 2, z + s * (l / 2 - 0.004)), (w, d, 0.008), 0.0015)
    n = round(l / 0.036)
    for k in range(1, n):
        p.box("dk_lid", at(x, 0.000 - d / 2, z - l / 2 + l * k / n), (w - 0.01, d, 0.0055), 0)
    for k in range(1, round(w / 0.12)):
        p.box("dk_lid", at(x - w / 2 + w * k / round(w / 0.12), -0.003, z), (0.007, 0.006, l - 0.01), 0)
    # Its box: a hand deep and long since full to the bars' feet. Bars over a black hole would crawl from across the hall.
    a, b, low = wide / 2 - 0.003, long / 2 - 0.004, -0.062
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ends = [(sx * a, t * b) if sx else (t * a, sz * b) for t in (-1, 1)]
        track.along(p, "dk_lid", [[Vector((x + u, y, z + v)) for u, v in ends] for y in (-0.032, low)], Vector((-sx, 0, -sz)), False)
    rows = [[Vector((x + u, low + 0.010 + 0.009 * float(heaps.noise(x + u, z + v, 0.17, 3)), z + v)) for u in np.linspace(-a, a, 13)] for v in np.linspace(-b, b, 9)]
    track.along(p, "dk_lid", rows, Vector((0, 1, 0)))


def sides_of(p, c, wide):
    """What the lids lie in: a flat bar welded in along either side, its top flush."""
    for s in (-1, 1):
        x = c + s * wide / 2
        skin(p, "dk_lid", [[Vector((x + s * a, y, z)) for a, y in ((0.0, -0.030), (0.0, 0.0006), (0.0012, 0.0018), (0.034, 0.0018), (0.0355, 0.0))] for z in (-4, 4)], ends=False)


def socket(p, x, z, full, q):
    """A pot let into the plate and welded round, a bar across it to hook to. `full`: of what got in, 0 to 1."""
    w = at(x, 0, z, q.choice((0, 90, 90, 45)))
    bead_(p, [(x + (POT + 0.006) * math.cos(k * math.tau / 20), z + (POT + 0.006) * math.sin(k * math.tau / 20)) for k in range(20)], 0.0065, 0.0028, q, True)
    had = set(p.bm.faces)
    p.lathe("dk_pot", w, [(POT + 0.001, 0.0015), (POT - 0.003, 0.0005), (POT - 0.005, -0.010), (POT - 0.013, -0.032), (0, -0.045)], 13)
    p.inward += [(f, w @ Vector((0, 0.3, 0))) for f in p.bm.faces if f not in had]  # it is looked into: turned outwards it was a black hole
    p.tube("dk_bolt", w @ Vector((-POT + 0.004, -0.014, 0)), w @ Vector((POT - 0.004, -0.014, 0)), 0.0095, 8)
    if full > 0.15:  # dust, and what fell in it
        y = -0.043 + 0.028 * full
        r = POT - 0.010 if full > 0.6 else POT - 0.022
        n, ring = 12, []
        for k in range(n):
            ring.append(w @ Vector((r * math.cos(k * math.tau / n), y + q.uniform(-0.003, 0.003), r * math.sin(k * math.tau / n))))
        top = p.bm.verts.new(w @ Vector((0, y + 0.004, 0)))
        vs = [p.bm.verts.new(v) for v in ring]
        p._finish([p.bm.faces.new((vs[(k + 1) % n], vs[k], top)) for k in range(n)], "dk_bed", 0, "edge")
    if full < 0.75 and q.random() < 0.8:
        stone(p, "dk_stone", Vector((x, -0.020, z)) + Vector((q.uniform(-0.02, 0.02), 0, q.uniform(0.018, 0.028))), q.uniform(0.014, 0.022), q)


def bead_(p, pts, wide, high, q, shut=False, mat="dk_weld", stops=()):
    """A run of weld along `pts` on the deck: not two centimetres of it alike, a crater where the rod ran out and a lump where the next was struck."""
    rings, n = [], len(pts)
    for k in range(n + (1 if shut else 0)):
        i = k % n
        a, b = Vector((*pts[(i - 1) % n if shut or i else 0],)), Vector((*pts[(i + 1) % n if shut or i < n - 1 else n - 1],))
        way = (b - a).normalized()
        side = Vector((-way.y, way.x))
        r = random.Random(round(pts[i][0] * 9173) * 31 + round(pts[i][1] * 7919))
        fat = r.uniform(0.86, 1.14) * (1.35 if i in stops else 0.7 if i - 1 in stops else 1)
        w, h = wide * fat, high * fat
        c = Vector(pts[i]) + side * r.uniform(-0.06, 0.06) * wide
        rings.append([Vector((c.x + side.x * u, y, c.y + side.y * u)) for u, y in ((-w, -0.002), (-w * 0.72, h * 0.62), (0, h), (w * 0.72, h * 0.62), (w, -0.002))])
    slot = p._slot(mat)
    vs = [[p.bm.verts.new(v) for v in ring] for ring in (rings[:-1] if shut else rings)]
    if shut:
        vs.append(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(4):
            f = p.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + Vector((0, 9, 0))))


def bay(k):
    """One of four lots of eight metres."""
    p, q = Raw(f"Deck{k}"), random.Random(700 + k)
    for g, (c, wide) in enumerate(GUTTERS):
        drain = {(0, 0): 2, (2, 0): 3, (3, 1): 3}.get((k, g))  # which pair of metres: nowhere that a spill lies, or half of it hangs over black
        sides_of(p, c, wide)
        for j in range(4):
            z = -3 + 2 * j
            if j == drain:
                grate(p, c, z - 0.62, wide, 0.76)
                lid(p, c, z + 0.38, wide, 1.24)
                continue
            other = (k * 4 + j * 3 + g * 5) % 11 == 0
            # A lid that came from somewhere else: flat, and never painted. One that no longer lies quite down.
            lid(p, c + q.uniform(-0.002, 0.002), z, wide, 2.0, "dk_plain" if other else "dk_tread", 0.0018 + q.uniform(-0.0012, 0.0012), 2, q.uniform(-0.05, 0.05))
    sides_of(p, CABLES[0], CABLES[1])
    for j in range(5):
        lid(p, CABLES[0], -4 + 1.6 * (j + 0.5), CABLES[1], 1.6, "dk_plain" if (j + k) % 9 == 4 else "dk_lid", 0.0015 + q.uniform(-0.001, 0.001), 1 + (j + k) % 2)
    for i, x in enumerate(SOCKETS):
        for j, z in enumerate(ALONG):
            socket(p, x, z, (0.35, 0.55, 1.0, 0.75, 0.45, 0.9, 0.6)[(i * 3 + j * 5 + k * 2) % 7], q)
    # Where deck meets hull: a plate laid over the edge, welded down along its front, and turned up low behind the frames. An open sheet, so not parts.skin:
    # that shuts every outline, and drew a slope from here to the top of it that every frame's foot lay under.
    for s in (-1, 1):
        zs, up_ = [-4 + 0.5 * k for k in range(17)], Vector((-s * 0.6, 0.8, 0))
        track.along(p, "dk_lid", [[Vector((s * (19.62 + a), y, z)) for a, y in ((0.0, 0.0004), (0.010, 0.006), (0.20, 0.0065), (0.42, 0.007))] for z in zs], up_, False)
        track.along(p, "mill_frame", [[Vector((s * (19.62 + a), y, z)) for a, y in ((0.42, 0.007), (0.50, 0.016), (0.56, 0.040), (0.60, 0.082), (0.635, 0.165))] for z in zs], up_)
        fillet(p, (s * 19.622, 0.0, -4), (s * 19.622, 0.0, 4), (0, 1, 0), (-s, 0, 0), 0.0085, "dk_weld", 0.045, 90 + k)
    p.done()


# --- what there is one of ------------------------------------------------------------------------------------------------------------------------

DOUBLERS = [  # x, z, wide, long, turned: a plate over a hole nobody needed any more
    (-12.05, 58.35, 0.62, 0.46, 0), (-4.20, 70.4, 0.98, 0.72, 0), (8.75, 64.9, 0.80, 0.80, 0), (-3.4, 22.4, 0.90, 0.60, 0), (9.6, 12.2, 1.10, 0.74, 0),
    (-4.75, 87.6, 0.78, 0.56, 0), (12.25, 71.0, 0.56, 0.84, 0), (-12.0, 9.2, 0.70, 0.50, 0), (15.6, 34.2, 0.70, 0.90, 0), (-11.9, 41.2, 0.84, 0.52, 0), (-2.6, 91.6, 0.66, 0.66, 0)]
HATCHES = [(-4.45, 66.7, 0), (8.70, 18.2, 0), (-2.60, 10.6, 90), (-15.9, 56.2, 0), (9.3, 88.4, 90)]  # a way down into the double bottom
WRITTEN = [*((f"f{k}", -12.52, 8 * k + 0.16, 180, 0.15) for k in range(1, 12)), ("clear", -12.80, 32.0, 90, 0.30), ("clear", -12.80, 80.0, 90, 0.30),
           ("load", -4.4, 65.25, 180, 0.30), ("leaks", -7.45, 64.05, 180, 0.17), ("load", 8.9, 14.2, 0, 0.30), ("lash", 11.2, 72.1, 90, 0.24)]  # tools/marks.py decks
TABLE = (-3.55, 63.9, 7.0)  # where a bench stood: x, z, turned
FEET = ((-0.95, -0.42), (0.95, -0.42), (0.95, 0.42), (-0.95, 0.42))


def oval(a, b, n=36):
    """A manhole's own shape: two half circles and two straights."""
    r, out = b, []
    for k in range(n):
        t = k * math.tau / n
        out.append((r * math.cos(t) + math.copysign(a - r, math.cos(t)), r * math.sin(t)))
    return out


def once():
    p, q = Raw("DeckOnce"), random.Random(77)
    for x, z, w, l, turn in DOUBLERS:
        here = flat(x, 0.0035, z, turn)
        pierced(p, "dk_plate", here, rounded(w, l, 0.055, 5), [], 0.007, 0.0016)
        line, step = rounded(w + 0.010, l + 0.010, 0.060, 6), 0.022
        pts = []
        for a, b in zip(line, line[1:] + line[:1]):
            n = max(1, round(math.dist(a, b) / step))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        stops = {k for k in range(8, len(pts), 17)}
        bead_(p, [(x + a * c + b * s, z - a * s + b * c) for a, b in pts], 0.0075, 0.0062, q, True, stops=stops)
    for x, z, turn in HATCHES:
        w = flat(x, 0, z, turn)
        pierced(p, "dk_plate", w @ at(0, 0, 0.002), oval(0.42, 0.32), [oval(0.352, 0.252)], 0.019, 0.0030)
        pierced(p, "dk_lid", w @ at(0, 0, 0.002), oval(0.346, 0.246), [], 0.013, 0.0022)
        edge = oval(0.312, 0.212, 72)
        run = [0.0]
        for a, b in zip(edge, edge[1:] + edge[:1]):
            run.append(run[-1] + math.dist(a, b))
        for k in range(20):
            i = min(range(72), key=lambda j: abs(run[j] - run[-1] * (k + 0.5) / 20))
            if (k * 7 + round(x * 10)) % 23 == 0:
                continue  # one was never put back
            b = w @ at(edge[i][0], edge[i][1], 0.014, 0, FACE, 0)
            p.lathe("dk_bolt", b, [(0.0130, -0.001), (0.0130, 0.0022), (0.0095, 0.0030), (0, 0.0030)], 6)
        for s in (-1, 1):  # two eyes to lift it by, folded flat
            p.lathe("dk_bolt", w @ at(s * 0.13, 0, 0.0142, 0, FACE, 0), [(0.030, 0), (0.030, 0.0065), (0.022, 0.0075), (0.018, 0.001), (0, 0.001)], 14)
    for name, x, z, turn, high in WRITTEN:
        mark(p, flat(x, 0.0022, z, turn), name, high, lift=0.0, laid=True)
    tx, tz, turn = TABLE
    for leg, (fx, fz) in enumerate(FEET):  # square tube, burnt off a finger's breadth above the deck by somebody in a hurry
        if leg == 1:
            continue  # this one was ground flush, and then it was the end of the shift
        w = at(tx, 0, tz, turn) @ at(fx, 0, fz)
        n, r = 24, random.Random(round(fx * 10) * 7 + round(fz * 10))
        lips = [0.0030 + (0.0008 if leg == 2 else r.uniform(0, 0.0042)) for _ in range(n)]
        outer = [w @ Vector((x, 0.0, z)) for x, z in square(0.0415, n)]
        top_o = [w @ Vector((x, lips[k], z)) for k, (x, z) in enumerate(square(0.0400, n))]
        top_i = [w @ Vector((x, lips[k] - 0.0006, z)) for k, (x, z) in enumerate(square(0.0350, n))]
        low_i = [w @ Vector((x, -0.0005, z)) for x, z in square(0.0345, n)]
        skin(p, "dk_lid" if leg == 2 else "dk_burnt", [outer, top_o, top_i, low_i], ends=False)
        for _ in range((12, 0, 0, 5)[leg]):  # and what dripped
            a, d = r.uniform(0, math.tau), r.uniform(0.050, 0.13)
            s = r.uniform(0.0020, 0.0046)
            p.lathe("dk_burnt", w @ at(d * math.cos(a), 0, d * math.sin(a)), [(s * 1.3, -0.0005), (s, s * 0.6), (0, s * 0.9)], 6)
    p.done()


def square(half, n):
    m, out = n // 4, []
    for k in range(4):
        for i in range(m):
            t = -half + 2 * half * i / m
            out.append(((t, -half), (half, t), (-t, half), (-half, -t))[k])
    return out


# --- the rock ------------------------------------------------------------------------------------------------------------------------------------

_KINDS = {}


def broken(kind, n, cuts, rough):
    """Lumps of rock as a jaw leaves them: a block, and a corner or an edge struck off it here and there. The big ones have their arrises bruised."""
    if (kind, n) in _KINDS:
        return _KINDS[(kind, n)]
    q = random.Random(f"{kind}{n}")
    b = bmesh.new()
    if kind in ("small", "crumb"):  # flakes, wedges and slivers: what a jaw leaves has no two sides alike
        long, thick = q.uniform(0.42, 0.95), q.uniform(0.22, 0.62)
        for _ in range({"small": 12, "crumb": 7}[kind]):
            way = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized() * q.uniform(0.78, 1.0)
            b.verts.new((way.x, way.y * thick + way.x * 0.12, way.z * long))
        got = bmesh.ops.convex_hull(b, input=b.verts)
        bmesh.ops.delete(b, geom=list({v for v in (*got["geom_interior"], *got["geom_unused"]) if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
        bmesh.ops.dissolve_limit(b, angle_limit=0.16, verts=b.verts, edges=b.edges)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        far = max(v.co.length for v in b.verts)
        b.verts.index_update()
        out = [v.co / far for v in b.verts], [[v.index for v in f.verts] for f in b.faces]
        b.free()
        _KINDS[(kind, n)] = out
        return out
    bmesh.ops.create_cube(b, size=2.0)
    long, thick = q.uniform(0.48, 0.95), q.uniform(0.40, 0.75)
    bmesh.ops.transform(b, matrix=Matrix.Rotation(q.uniform(-0.3, 0.3), 4, "X") @ Matrix.Rotation(q.uniform(-0.3, 0.3), 4, "Z") @ Matrix.Diagonal((1, thick, long, 1)), verts=b.verts)
    for _ in range(cuts):
        way = Vector((q.gauss(0, 1), q.gauss(0, 0.8), q.gauss(0, 1))).normalized()
        far = max(v.co.dot(way) for v in b.verts)
        got = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=way * far * q.uniform(0.52, 0.86), plane_no=way, clear_outer=True)
        rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if rim:
            bmesh.ops.contextual_create(b, geom=rim)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=0.05 if not rough else 0.03)
    if rough:
        bmesh.ops.triangulate(b, faces=b.faces)
        bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > 0.55], cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(b, faces=b.faces)
        for v in b.verts:
            v.co += Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))) * 0.030
    far = max(v.co.length for v in b.verts)
    b.verts.index_update()
    out = [v.co / far for v in b.verts], [[v.index for v in f.verts] for f in b.faces]
    b.free()
    _KINDS[(kind, n)] = out
    return out


def stone(p, mat, where, r, q, tilt=0.5):
    """One, `r` from its middle to its furthest corner, lying on its broad side as stones do."""
    kind = "great" if r > 0.085 else "small" if r > 0.030 else "crumb"
    verts, faces = broken(kind, q.randrange(17), {"great": 7, "small": 5, "crumb": 2}[kind], kind == "great")
    w = Matrix.Translation(where) @ Matrix.Rotation(q.uniform(0, math.tau), 4, "Y") @ Matrix.Rotation(q.gauss(0, tilt), 4, "X") @ Matrix.Rotation(q.gauss(0, tilt), 4, "Z") @ Matrix.Scale(r, 4)
    vs, slot = [p.bm.verts.new(w @ v) for v in verts], p._slot(mat)
    for f in faces:
        g = p.bm.faces.new([vs[i] for i in f])
        g.material_index, g.smooth = slot, False


def heap(name):
    """The bed, a sheet that goes down through the deck where it ends; the stones that lie on it, half sunk in what came after them; and those that
    rolled off, fewer the further."""
    p, rnd = Raw(name), np.random.default_rng(heaps.HEAPS[name]["seed"])
    q = random.Random(name)
    wx, wz = heaps.HALF[name]
    spill = name.startswith("Spill")
    step = 0.085 if spill else 0.060
    nx, nz = round(2 * wx / step), round(2 * wz / step)
    xs, zs = np.linspace(-wx, wx, nx + 1), np.linspace(-wz, wz, nz + 1)
    x, z = np.meshgrid(xs, zs)
    inner = np.zeros(x.shape, bool)
    inner[1:-1, 1:-1] = True
    x = x + inner * rnd.uniform(-0.3, 0.3, x.shape) * step
    z = z + inner * rnd.uniform(-0.3, 0.3, z.shape) * step
    y, _ = heaps.lies(name, x, z)
    y = y + np.clip(y / 0.06, 0, 1) * rnd.normal(0, 0.007, y.shape)
    slot, vs = p._slot("dk_bed"), {}
    for j in range(nz):
        for i in range(nx):
            four = ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))
            if max(y[a] for a in four) <= 0.0:
                continue
            for a in four:
                if a not in vs:
                    vs[a] = p.bm.verts.new((x[a], y[a], z[a]))
            for three in ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)):
                f = p.bm.faces.new([vs[four[k]] for k in three])
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + Vector((0, 9, 0))))
    top = max(float(y.max()), 0.12)
    # How many of each, from the greatest to the least: a dozen lumps, some hundreds of the rest.
    big = 1.0 if not spill else 0.72
    # What has rolled is sorted by it: hardly a stone on the brow and all of it flour, and the great ones in a skirt along the foot.
    lots = [(5 if not spill else 4, 0.125, 0.165, 0.40), (15 if not spill else 9, 0.080, 0.120, 0.26), (120, 0.045, 0.080, 0.24), (330, 0.026, 0.045, 0.30), (900 if spill else 760, 0.011, 0.026, 0.60)]
    if name.startswith("Drift"):
        lots = [(a * 1.25, *b) for a, *b in lots]
    laid, fine = [], 0.01
    all_h, all_off = heaps.lies(name, *np.meshgrid(np.arange(-wx, wx + fine, fine), np.arange(-wz, wz + fine, fine)))
    for many, small, great, foot in lots:
        n = tries = 0
        while n < many and tries < many * 60:
            tries += 1
            px, pz = q.uniform(-wx, wx), q.uniform(-wz, wz)
            r = q.uniform(small, great) * big
            if abs(px) + r > wx or abs(pz) + r > wz:
                continue
            j, i = round((pz + wz) / fine), round((px + wx) / fine)
            h, off = float(all_h[j, i]), float(all_off[j, i])
            up = max(h, 0) / top
            # The coarse lie at the foot and past it, the fine anywhere, and least of all far out.
            if small > 0.12 and h < 0.05:
                continue
            chance = math.exp(-((up - 0.12) / foot) ** 2) if h > 0 else math.exp(-off / (0.16 + 0.10 * (r < 0.04))) * 0.85
            if off > 0.02 and "way" in heaps.HEAPS[name] and h <= 0 and off < 0.02:
                chance *= 0.2
            if q.random() > chance or any((px - a) ** 2 + (pz - b) ** 2 < (0.80 * (r + c)) ** 2 for a, b, c in laid if c > 0.03 or r > 0.05):
                continue
            # As big as a head: it came first, and the rest came down round it.
            sunk = q.uniform(-0.25, 0.10) if small > 0.12 else q.uniform(0.02, 0.30)
            stone(p, "dk_lump" if r > 0.085 else "dk_stone", Vector((px, max(h, 0) + r * (sunk if h > 0.02 else 0.42), pz)), r, q)
            laid.append((px, pz, r))
            n += 1
    p.done()


def chips():
    for k in range(3):
        p = Raw(f"LitterChip{k}")
        verts, faces = broken("chip", k, 4, False)
        vs = [p.bm.verts.new(v * (0.026, 0.020, 0.016)[k] + Vector((0, 0.006, 0))) for v in verts]
        for f in faces:
            g = p.bm.faces.new([vs[i] for i in f])
            g.material_index, g.smooth = p._slot("dk_chip"), False
        p.done()


# --- all of it, as it is baked -------------------------------------------------------------------------------------------------------------------

STANDS = {"Plate": [(0, 0, 0, 0)], **{f"Deck{k}": [(0, 0, (k - 1.5) * 8, 0)] for k in range(4)}, "DeckOnce": [(0, 0, 60, 0)], **{n: [(-60, 0, 0, 0)] for n in track.NAMES}}
STANDS["Plate"] = [(0, -0.0005, (k - 1.5) * 8, 0) for k in range(4)]
for n, name in enumerate(PAGES["heaps"][1]):
    STANDS[name] = [(60 + 9 * (n % 5), 0, 9 * (n // 5), 0)]
FIXED = ()


def over(ob):
    """A deck is looked at from above, a heap from all round but from under it."""
    if ob.name.startswith(("Mound", "Spill", "Drift", "Litter")):
        low, high = (Vector(f(v.co[k] for v in ob.data.vertices) for k in range(3)) for f in (min, max))
        mid, wide = (low + high) / 2, max(high.x - low.x, high.y - low.y) / 2
        return [ob.matrix_world @ (mid + Vector((math.cos(a) * d, math.sin(a) * d, h))) for k in range(16) for a in (k * math.tau / 16,) for d, h in ((wide * 0.4, wide * 1.3), (wide * 1.1 + 0.5, 1.5), (wide * 1.2 + 0.8, 0.45), (wide + 0.4, 0.8))]
    low, high = (Vector(f(v.co[k] for v in ob.data.vertices) for k in range(3)) for f in (min, max))
    out = []
    for h, step in ((1.5, 2.0), (0.4, 2.5)):
        nx, ny = max(1, round((high.x - low.x) / step)), max(1, round((high.y - low.y) / step))
        out += [ob.matrix_world @ Vector((low.x + (high.x - low.x) * (i + 0.5) / nx, low.y + (high.y - low.y) * (j + 0.5) / ny, h)) for i in range(nx) for j in range(ny)]
    return out


def ground():
    """Something for the heaps to stand on while they are baked. It goes nowhere."""
    bpy.ops.mesh.primitive_plane_add(size=60, location=(78, -13, -0.0005))
    bpy.context.object.name = "GroundCopy"  # bake.py leaves out what is only a copy
    bpy.context.object.data.materials.append(bpy.data.materials.get("shadow") or bpy.data.materials.new("shadow"))


def main(out):
    start()
    marks_of("decks")
    plate()
    for k in range(4):
        bay(k)
    once()
    for name in heaps.HEAPS:
        heap(name)
    chips()
    track.track()
    ground()
    finish(out, STANDS, FIXED, PAGES, [], {"heaps": 0.0, "plate": 0.0, "deck": 2.0, "rails": 2.0}, eyes_of=over, keep=("dk_deck", "dk_rail", "dk_silt"), taken=("GroundCopy",))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
