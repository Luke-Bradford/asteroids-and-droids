"""The Kettle's hold as it is seen, from inside: fifty-six metres in four bays, that ice was landed in, lashed down, and sent on from.

What is FIXED, and may not be moved from here (mill_aft.gd, mill_aft_room.gd, mill_lock.gd): how wide, high and long it is and where its bays begin; the
walks and their rails; the eight ports, the pipes the cold plates hang from, the wheels; the roof lamps, and which of them still burn; the gate; the fan.

The rest was never one thing. It was padded to keep the cold in, by hand, in lots of different years, by whoever was aboard and with what there was: white
quilt when she was new; pressed board, where blocks had chafed the quilt away; the sleepers' own blankets sewn over holes; and in places the padding was
taken for something else, and there stand her bare side and the studs it hung on. So no two sides are alike, nor two bays, and nothing here is drawn once and set down twice.
Ice weighs nothing here and does not stop when it is told to: hence the rails let into the padding, the straps, the net, and the beam along the roof with its carriage.

A bay is drawn with its mouth at 0, going along -z, x across her. A place on one of its four sides is told by u, how far along the bay, and v: how high up
on a wall, how far across on floor and roof.
"""
import math
import random

from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import fit
import kettle_aft as old
from dray import buckle, fine, long_, normals, ribbon, spots, sweep
from fit import Raw, collar, lay_over, loom, mark, nut, quilt, run, tray
from mess import bolted, rime
from parts import FACE, bezel, curve, loft, moved, pierced, rounded, shell, skin
from shapes import aim, at

HW, FLOOR, ROOF, BAY = old.HW, old.FLOOR, old.ROOF, old.BAY
W, H = 6.53, 3.22  # the way in from the plant's room (B in aft.py)
HEAD = 5.52  # over the cold plates: what they hang from
RAIL, TURN = HW / 2 - 1.74, 1.88  # the rail goes round the hold's middle: how far out it stands on either hand, and how far from either end it turns
RIB = 0.60  # a bay begins with a great rib, so long
PORT = 7.30  # how far along a bay the middle of its two ports is
LEFT, RIGHT, UNDER, OVER, NEAR, FAR = "left", "right", "floor", "roof", "head", "end"  # its two ends too: u is across her there


CLAD = {"liner": "kettle_shell", "liner_dark": "kettle_rib", "cloth": "lagging", "coil": "cast_dark", "motor": "case", "ceramic": "skin_pale", "red": "tag_red", "iron": "cast_dark", "stone": "kettle_top", "frame": "kettle_rib", "sole": "mill_deck", "strip": "strip_dead", "glass": "kettle_glass", "pad": "kettle_bag", "fibre": "fibre"}


def kept(draw, **else_):
    """A thing whose shape was right already and only its skin was not: drawn by its own script, in these paints."""
    was = old.Piece, old.wear_rims, old.lean
    old.Piece, old.wear_rims, old.lean = Raw, lambda *a: None, lambda q: q
    p = draw()
    old.Piece, old.wear_rims, old.lean = was
    for name, now in {**CLAD, **else_}.items():
        if name in p.mats:
            p.mats[p.mats.index(name)] = now
    return p



# --- padding -------------------------------------------------------------------------------------

def on(side, u, v, out=0.0):
    """A place on one of its sides, +z into the hold."""
    if side == NEAR:
        return at(u, v, 0.02 - out, 180)
    if side == FAR:
        return at(u, v, 0.27 + out)
    if side in (LEFT, RIGHT):
        s = -1 if side == LEFT else 1
        return at(s * (HW / 2 + 0.02 - out), v, -u, -90 * s)
    return at(v, FLOOR - 0.02 + out, -u, 0, -90) if side == UNDER else at(v, ROOF + 0.02 - out, -u, 0, 90)


def field(side, rect):
    """The middle of a field, how wide and how high it is there."""
    u0, u1, v0, v1 = rect
    m, du, dv = on(side, (u0 + u1) / 2, (v0 + v1) / 2), u1 - u0, v1 - v0
    return (m, du, dv) if side not in (UNDER, OVER) else (m, dv, du)


def pin(p, where, r=0.016, mat="steel"):
    """A stud's end with its nut, cheap: there are hundreds. Standing along y."""
    p.lathe(mat, where, [(r * 1.8, 0), (r * 1.8, r * 0.3), (r, r * 0.3), (r, r * 1.5), (0, r * 1.6)], 6)


def quilted(p, side, rect, seed, mat="hold_cloth", tie=1.25, fat=0.17, fallen=None, slack=1.8):
    m, w, h = field(side, rect)
    quilt(p, m, 0, 0, w - 0.03, h - 0.03, seed, mat=mat, tie=tie, fat=fat, z=-0.02, deep=0.12, lining="kettle_lining", fine=2.7, sag=0.07, slack=slack, fallen=fallen)


def boards(p, side, rect, across, up, seed, gone=(), loose=(), new=(), mat="hold_board", stood=None, held=None):
    """Pressed board, hard and flat, on battens. `across`, `up`: how many. `gone`, `loose`, `new`: which of them, (i, j). `stood`: on which of them the matting was
    glued that ice stood on, and how wide. `held`: of which one the edge had lifted, so that somebody screwed it down to the next, over the joint."""
    m, w, h = field(side, rect)
    r = random.Random(seed)
    cut = lambda n, long: [0.0, *sorted((k + r.uniform(-0.16, 0.16)) / n * long for k in range(1, n)), long]
    xs = cut(across, w)
    for i in range(across):
        ys = cut(up, h)  # the rows were not cut to meet
        for j in range(up):
            a, b = xs[i + 1] - xs[i], ys[j + 1] - ys[j]
            c = m @ at((xs[i] + xs[i + 1]) / 2 - w / 2, (ys[j] + ys[j + 1]) / 2 - h / 2, -0.030)
            if (i, j) in gone:
                studs(p, c @ at(0, 0, -0.09), a, b, r, 0.8)
                continue
            q = c @ at(0, 0, 0, 0, 0, r.uniform(-0.25, 0.25))
            if (i, j) in loose:  # one corner of it off its studs, and it has warped
                q = c @ at(0.03, -0.05, 0.10, 3.2, -2.6, 2.2)
            shell(p, "hold_board_new" if (i, j) in new else mat, q, (a - 0.016, b - 0.016, 0.034), 0.018, 0.004)
            nx, ny = max(2, round(a / 0.62)), max(2, round(b / 0.62))
            for k in range(nx):
                for t in range(ny):
                    if (k in (0, nx - 1) or t in (0, ny - 1)) and (k * 7 + t * 5 + i * 3 + j + seed) % 23:
                        pin(p, q @ at((k / (nx - 1) - 0.5) * (a - 0.16), (t / (ny - 1) - 0.5) * (b - 0.16), 0.016, 0, FACE), 0.013)
            if stood and stood[0] == (i, j):  # the mat's eight bolts went into this one board
                print(f"wrote mat on {side} {rect}: {tuple(round(t, 2) for t in (q @ Vector()))}, a board of {a:.2f} by {b:.2f}", flush=True)
                mark(p, q @ at(0.0, 0.0, 0.0175), "stood1", min(stood[1], (b - 0.10) / 0.76, (a - 0.10) / 0.76), 0, laid=True)
                continue
            used(p, q @ at(0, 0, 0.017), a, b, random.Random(seed * 991 + i * 37 + j))
            if held == (i, j):
                c = q @ at(a * 0.18, b / 2, 0.020, 0, 0, 90)
                shell(p, "hold_track", c, (0.52, 0.055, 0.004), 0.010, 0.001)
                for t in (-0.22, -0.07, 0.07, 0.22):
                    pin(p, c @ at(t, 0, 0.002, 0, FACE), 0.008)
    for x in xs[1:-1]:  # what they are nailed to shows in the joints
        p.box("hold_frame", m @ at(x - w / 2, 0, -0.065), (0.09, h, 0.03), 0.002)


#: What whoever cut the boards pencilled on them, in the order they were cut; and on the rest nothing.
SCUFFS = ("scuff2", "scuff3", "scuff4", "scuff5")  # rubber, of which no two boards in sight of each other show the same
NOTES = ["cut1", "cut4", "cut2", "cut1", "cut3", "cut2", "cut1"]


def used(p, m, w, h, r):
    """What a board has had done to it, in what is left of its face: scraped by a corner of ice, scuffed by whoever pushed, written on by who cut it."""
    room = lambda name, high: ((w - high * fit.MARKS[name][4]) / 2 - 0.05, (h - high) / 2 - 0.05)
    for name, high, odds in ((r.choice(("scrape1", "scrape2", "scrape3", "scrape4", "scrape5")), r.uniform(0.35, 0.75), 0.75), (r.choice(SCUFFS), r.uniform(0.18, 0.42), 0.34), *((q, 0.17, 0.30) for q in NOTES[:1])):
        x, y = room(name, high)
        if r.random() < odds and x > 0 and y > 0:
            if name in NOTES:
                NOTES.remove(name)
            mark(p, m @ at(r.uniform(-x, x), r.uniform(-y, y), 0.0005), name, high, r.uniform(-9, 9) if name[:3] == "cut" else r.choice((0, 180)) + r.uniform(-14, 14), laid=True)


def studs(p, m, w, h, r, pitch=0.62):
    """Where the padding was taken: long pins with their washers, some bent over, a rag of quilt left under a few."""
    nx, ny = max(1, round(w / pitch)), max(1, round(h / pitch))
    for i in range(nx):
        for j in range(ny):
            if r.random() < 0.12:
                continue
            c = m @ at((i + 0.5) / nx * w - w / 2, (j + 0.5) / ny * h - h / 2, 0) @ at(0, 0, 0, r.gauss(0, 3) + (40 if r.random() < 0.07 else 0), r.gauss(0, 3))
            p.tube("steel", c @ Vector((0, 0, -0.03)), c @ Vector((0, 0, 0.085)), 0.0065, 5)
            if r.random() < 0.55:
                pin(p, c @ at(0, 0, 0.070, 0, FACE), 0.015, "alu")
            if r.random() < 0.16:  # torn off round it
                n, rad = 9, r.uniform(0.09, 0.24)
                rag = [(math.cos(k * math.tau / n) * rad * r.uniform(0.45, 1.2), math.sin(k * math.tau / n) * rad * r.uniform(0.45, 1.2)) for k in range(n)]
                skin(p, r.choice(("hold_cloth_old", "hold_cloth")), [[c @ Vector((x, y, 0.040 + 0.05 * abs(noise.noise(Vector((x * 9, y * 9, i + j)))))) for x, y in rag], [c @ Vector((x * 0.9, y * 0.9, 0.062)) for x, y in rag]])


def bare(p, side, rect, seed, frost=2, hem=None):
    """Her own side: plate, its stringers, the studs, and frost that had it to itself since. `hem`: along which edge a strip of the old quilt is left."""
    m, w, h = field(side, rect)
    r = random.Random(seed)
    n = m.to_3x3() @ Vector((0, 0, 1))
    wall = side not in (UNDER, OVER)
    long, wide = (w, h) if wall else (h, w)  # stringers go along her
    for k in range(max(1, round(wide / 0.95))):
        t = (k + 0.5) / max(1, round(wide / 0.95)) * wide - wide / 2
        a, b = ((-long / 2, t), (long / 2, t)) if wall else ((t, -long / 2), (t, long / 2))
        long_(p, "hold_frame", m @ Vector((*a, -0.112)), m @ Vector((*b, -0.112)), n, 0.05)
    studs(p, m @ at(0, 0, -0.085), w, h, r, 0.70)
    for k in range(frost):
        rime(p, m @ at(r.uniform(-0.34, 0.34) * w, r.uniform(-0.34, 0.34) * h, -0.108), 1 + (seed + k) % 4, min(h * 0.7, r.uniform(1.2, 2.3)), r.uniform(0, 360), 0.004)
    if hem:
        q = 0.34
        u0, u1, v0, v1 = rect
        strip = {"top": (u0, u1, v1 - q, v1), "foot": (u0, u1, v0, v0 + q), "start": (u0, u0 + q, v0, v1), "end": (u1 - q, u1, v0, v1)}[hem]
        quilted(p, side, strip, seed + 5, "hold_cloth_old", 0.8, 0.09)


def patch(p, side, u, v, w, h, turn, mat, tree, seed):
    """A piece of somebody's blanket sewn over a hole: it lies on what it covers, its hem turned in, a stitch every hand's breadth."""
    m = on(side, u, v) @ at(0, 0, 0, 0, 0, turn)
    n = (m.to_3x3() @ Vector((0, 0, 1))).normalized()
    nu, nv, r = max(3, round(w / 0.10)), max(3, round(h / 0.10)), random.Random(seed)
    rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            x, y = (i / nu - 0.5) * w, (j / nv - 0.5) * h
            rim = min(1.0, min(i, nu - i, j, nv - j) / 1.0)
            c = m @ Vector((x + (1 - rim) * r.uniform(-0.02, 0.02), y + (1 - rim) * r.uniform(-0.02, 0.02), 0))
            # It lies on the highest of what is about it, or the billows would come through between two of its corners.
            hits = [tree.ray_cast(c + m.to_3x3() @ Vector((a, b, 0)) + n * 0.5, -n, 1.0)[0] for a, b in ((0, 0), (0.05, 0), (-0.05, 0), (0, 0.05), (0, -0.05))]
            up = max(((q - c).dot(n) for q in hits if q is not None), default=0.0)
            row.append(c + n * (up + 0.005 + rim * (0.016 + 0.010 * noise.noise(c * 4))))
        rows.append(row)
    vs, slot = [[p.bm.verts.new(q) for q in row] for row in rows], p._slot(mat)
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [((i + a) * w / nu, (j + b) * h / nv) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
            p.inward.append((f, f.calc_center_median() + n))
    edge = [(0, i, 1, i) for i in range(1, nu)] + [(nv, i, nv - 1, i) for i in range(1, nu)] + [(j, 0, j, 1) for j in range(1, nv)] + [(j, nu, j, nu - 1) for j in range(1, nv)]
    for j, i, j1, i1 in edge:
        a, b = rows[j][i], rows[j1][i1]
        out = (a - b).normalized()
        p.tube("kettle_cord", a + out * 0.022 + n * 0.004, a.lerp(b, 0.30) + n * 0.007, 0.0045, 4)


# --- what the ice was held with ------------------------------------------------------------------

def track(p, side, v, u0, u1):
    """A lashing rail, let in between two fields: a trough with a bar across it every foot, to hook to."""
    m, w, h = field(side, (u0, u1, v - 0.075, v + 0.075))
    wall = side not in (UNDER, OVER)
    turn = at() if wall else at(0, 0, 0, 0, 0, 90)
    long, m = u1 - u0, m @ turn
    p.box("hold_frame", m @ at(0, 0, -0.10), (long, 0.15, 0.012), 0.001)
    for s in (-1, 1):
        p.box("hold_track", m @ at(0, s * 0.066, -0.030), (long, 0.010, 0.14), 0.002)
        p.box("hold_track", m @ at(0, s * 0.080, 0.042), (long, 0.038, 0.007), 0.002)
    for k in range(int(long / 0.33)):
        x = -long / 2 + 0.16 + k * 0.33
        p.tube("steel", m @ Vector((x, -0.064, 0.010)), m @ Vector((x, 0.064, 0.010)), 0.011, 6)


def hook(p, c, way, out):
    """The flat hook at a strap's end, over a bar. `way`: along the strap, from it."""
    c, way, out = Vector(c), Vector(way).normalized(), Vector(out).normalized()
    p.pipe("steel", [c - way * 0.10, c - way * 0.02, c + way * 0.030 - out * 0.004, c + way * 0.030 - out * 0.034, c - way * 0.012 - out * 0.034], 0.0075, 0.014, 7)
    p.box("steel", aim(c - way * 0.10, c - way * 0.10 + way.cross(out) * 0.01), (0.012, 0.062, 0.012), 0.003)


def lashing(p, pts, ends=(True, True), wide=0.05, at_=0.35, mat="hold_strap", out=(0, 1, 0)):
    """A strap left where it lay. `ends`: which has its hook on a bar; the other is loose, and has the curl it had."""
    pts = [Vector(q) for q in pts]
    ribbon(p, pts, wide, mat, None if abs((pts[1] - pts[0]).normalized().dot(Vector(out))) > 0.95 else (pts[1] - pts[0]).cross(Vector(out)), 0.16)
    if ends[0]:
        hook(p, pts[0], pts[0] - pts[1], out)
    if ends[1]:
        hook(p, pts[-1], pts[-1] - pts[-2], out)
    k = max(1, min(len(pts) - 2, round(at_ * len(pts))))
    y = (pts[k + 1] - pts[k - 1]).normalized()
    z = (Vector(out) - y * y.dot(Vector(out))).normalized()
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = pts[k] + z * 0.008
    buckle(p, m, wide)


def net(p, spot, across, up, there, r=0.0075, mat="hold_net"):
    """A cargo net: spot(s, t) is where a knot of it is, `there` whether it still is."""
    knot = {(i, j): Vector(spot(i / across, j / up)) for i in range(across + 1) for j in range(up + 1) if there(i / across, j / up)}
    for lines in ([[(i, j) for j in range(up + 1)] for i in range(across + 1)], [[(i, j) for i in range(across + 1)] for j in range(up + 1)]):
        for n, line in enumerate(lines):
            piece = []
            for k in [*line, None]:
                if k in knot:
                    piece.append(knot[k])
                    continue
                if len(piece) > 1:
                    edge = n in (0, len(lines) - 1)
                    p.pipe("hold_strap" if edge else mat, piece, r * (1.9 if edge else 1.0), 0.04, 5 if edge else 4)
                piece = []


# --- her frames ----------------------------------------------------------------------------------

def loop(a, y0, y1, rad, k=8):
    """The line of a rib round the hold, from the head of the left corner over the roof."""
    turn = [t * math.pi / 2 / k for t in range(k + 1)]
    return fine([*[(a - rad + rad * math.cos(t), y1 - rad + rad * math.sin(t)) for t in turn], *[(-a + rad - rad * math.sin(t), y1 - rad + rad * math.cos(t)) for t in turn],
                 *[(-a + rad - rad * math.cos(t), y0 + rad - rad * math.sin(t)) for t in turn], *[(a - rad + rad * math.sin(t), y0 + rad - rad * math.cos(t)) for t in turn]], 0.8)


#: The great rib came aboard in lengths. For each bay: where along its line they meet (0 to 1), and which lengths are not the old paint any more.
LENGTHS = [((0.07, 0.38, 0.66), {}), ((0.17, 0.45, 0.80), {1: "hold_frame_new"}), ((0.03, 0.31, 0.58, 0.72), {2: "kettle_bare"}), ((0.12, 0.52, 0.90), {0: "hold_frame_new"})]


#: Which run of the great rib was wrapped, so that it should bring no cold in or because heads found it: from where to where along its line.
WRAPPED = [(0.29, 0.545), (0.015, 0.20), (0.50, 0.70), (0.10, 0.375)]
#: And over which of them boards were laid, up one side of it and down the other, to drag a block across: from where to where across the floor.
DRAGGED = [None, (-5.42, 2.22), None, (-1.82, 5.52)]


def wrapped(p, line, mid, seed, mat):
    """Blanket round a length of rib, tied every metre or so: it swells between the ties."""
    pts = fine(line, 0.18)
    n, gone, rings, ties = normals(pts, mid), [0.0], [], []
    for a, b in zip(pts, pts[1:]):
        gone.append(gone[-1] + math.dist(a, b))
    many = max(2, round(gone[-1] / 0.95))
    for k, ((x, y), q, s) in enumerate(zip(pts, n, gone)):
        t = s / gone[-1] * many
        fat = 1.0 + 0.11 * abs(math.sin(math.pi * t)) ** 0.55 * min(1.0, (min(s, gone[-1] - s) + 0.05) / 0.2)
        ring = []
        for a, b in ((0.02, -0.33), (0.30, -0.36), (0.53, -0.35), (0.63, -0.29), (0.665, -0.15), (0.67, 0.0), (0.665, 0.15), (0.63, 0.29), (0.53, 0.35), (0.30, 0.36), (0.02, 0.33)):
            lump = 0.030 * noise.noise(Vector((s * 2.3, a * 5 + seed, b * 5)))
            d = 0.30 + (a - 0.30) * (fat + lump)
            ring.append(Vector((x + q.x * d, y + q.y * d, -0.30 + b * (fat + lump))))
        rings.append(ring)
        if abs(t - round(t)) * gone[-1] / many <= 0.09 and 0 < round(t) < many and (not ties or s - ties[-1][0] > 0.4):
            ties.append((s, ring))
    skin(p, mat, rings, smooth=True)
    for _, ring in ties:
        mid_ = sum(ring, Vector()) / len(ring)
        p.pipe("kettle_cord", [q + (q - mid_).normalized() * 0.004 for q in ring], 0.008, 0.02, 5)


def ramp(p, x0, x1, seed):
    """Boards up to the rib on the floor, over it, and down again, on cleats, with steel along the two edges that a block came over."""
    r, x = random.Random(seed), x0
    top, foot = FLOOR + 0.545, FLOOR + 0.012
    line = [(1.32, foot), (0.05, top), (-0.65, top), (-1.95, foot)]
    while x < x1 - 0.4:
        w = min(r.uniform(0.9, 1.5), x1 - x)
        w = x1 - x if x1 - x - w < 0.5 else w
        mat = "hold_board_new" if r.random() < 0.25 else "hold_board"
        for (z, y), (z1, y1) in zip(line, line[1:]):
            c, long = Vector((x + w / 2, (y + y1) / 2, (z + z1) / 2)), math.dist((z, y), (z1, y1))
            m = at(*c, 0, math.degrees(math.atan2(y1 - y, z - z1)))
            p.box(mat, m @ at(0, -0.012, 0), (w - 0.010, 0.024, long - 0.006), 0.003)
            for a in (-1, 1):
                for b in (-1, 1):
                    pin(p, m @ at(a * (w / 2 - 0.07), 0, b * (long / 2 - 0.08)), 0.013)
        x += w
    for z, a in ((0.05, 12), (-0.65, -12)):
        p.box("hold_track", at((x0 + x1) / 2, top + 0.002, z, 0, a), (x1 - x0, 0.006, 0.10), 0.002)
        for i in range(round((x1 - x0) / 0.5)):
            pin(p, at(x0 + 0.25 + i * 0.5, top + 0.004, z), 0.010)
    for e in (x0, x1):  # its two ends, boarded up
        p.box("hold_board", at(e, (top + foot) / 2 - 0.03, -0.30), (0.02, top - foot - 0.05, 0.72), 0.002)


def great_rib(p, bay):
    """A box with its corners turned, and a flange down either edge of it; joined where its lengths meet by plates with two rows of bolts. One was bent by a block
    that got away from them, cut out, and let in new; another has a plate riveted over where it cracked."""
    mid = (ROOF + FLOOR) / 2
    line = loop(HW / 2 + 0.12, FLOOR - 0.12, ROOF + 0.12, 1.5)
    line = fine([line[-1], line[0]], 0.8)[1:-1] + line  # and the right side, from the last corner back to the first
    n = len(line)
    joints, paint = LENGTHS[bay]
    profile = [(0.0, -0.16), (0.0, 0.16), (0.56, 0.16), (0.56, 0.29), (0.60, 0.30), (0.62, 0.28), (0.62, -0.28), (0.60, -0.30), (0.56, -0.29), (0.56, -0.16)]
    # It is joined on a straight and never in a corner.
    ways = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip([line[-1], *line], line)]
    straight = [t for t in range(n) if abs(math.remainder(ways[(t + 1) % n] - ways[t], math.tau)) < 1e-6 and abs(math.remainder(ways[(t + 2) % n] - ways[t], math.tau)) < 1e-6]
    run = [0.0]
    for a, b in zip(line, [*line[1:], line[0]]):
        run.append(run[-1] + math.dist(a, b))
    cuts = [min(straight, key=lambda t: abs(run[t] - q * run[-1])) for q in joints]
    for k, a in enumerate(cuts):
        b = cuts[(k + 1) % len(cuts)] + (n if k == len(cuts) - 1 else 0)
        sweep(p, paint.get(k, "hold_frame"), [line[t % n] for t in range(a, b + 1)], -0.30, profile, (0.0, mid))

    def face(t, off=0.62):
        """A place on the flange's face: +z into the hold, y along the rib."""
        (x, y), (x1, y1) = line[t % n], line[(t + 1) % n]
        way = Vector((x1 - x, y1 - y, 0)).normalized()
        q = Vector((-way.y, way.x, 0))
        q = q if q.dot(Vector((-x, mid - y, 0))) > 0 else -q
        m = Matrix((way.cross(q), way, q)).transposed().to_4x4()
        m.translation = Vector((x, y, -0.30)) + q * off
        return m
    for a in cuts:
        shell(p, "hold_frame", face(a, 0.627), (0.54, 0.62, 0.016), 0.02, 0.003)
        for s in (-1, 1):
            for e in range(4):
                for f in (0.10, 0.24):
                    pin(p, face(a, 0.635) @ at((e / 3 - 0.5) * 0.42, s * f, 0, 0, FACE), 0.015)
    if bay == 1:  # cracked once, by the walk, on the right
        t = min(range(n), key=lambda q: (line[q][0] < 0) * 99 + abs(line[q][1] + 3.4))
        shell(p, "kettle_bare", face(t, 0.630), (0.50, 2.10, 0.020), 0.05, 0.004)
        for e in range(12):
            for s in (-1, 1):
                pin(p, face(t, 0.640) @ at(s * 0.20, (e - 5.5) * 0.17, 0, 0, FACE), 0.013)
    for (x, y), t in spots([*line, line[0]], 0.93, 0.3):
        q = Vector((-t.y, t.x))
        q = q if q.dot(Vector((-x, mid - y))) > 0 else -q
        for e in (-1, 1):
            c = Vector((x + q.x * 0.62, y + q.y * 0.62, -0.30 + e * 0.225))
            pin(p, aim(c, c + Vector((q.x, q.y, 0)) * 0.01), 0.019)
    a, b = (min(range(n), key=lambda t: abs(run[t] - q * run[-1])) for q in WRAPPED[bay])
    wrapped(p, line[a:b + 1], (0.0, mid), bay * 3.1, ("hold_cloth_old", TAN, "hold_cloth", GREY)[bay])
    if DRAGGED[bay]:
        ramp(p, *DRAGGED[bay], bay)
    # Which one it is, by the walk, on the side whoever painted it stood.
    s = -1 if bay % 2 else 1
    mark(p, at(s * (HW / 2 + 0.12 - 0.622), 2.05 if bay != 2 else 1.35, -0.30, -90 * s), f"frame{bay + 1}", 0.40)


def lesser_rib(p, bay):
    """At the half of a bay, and it stops short of the ports: below it goes up to a head that lies across under two of the walk's brackets; above it comes down to one
    as long as the cold plates are wide, and those hang from the ends of that. Over the floor it was boarded in, in two bays."""
    for s in (-1, 1):
        x = s * (HW / 2 - 0.04)
        loft(p, "hold_frame", at(x, -0.46, -BAY / 2 - 0.98), [(0.34, 0.16, 0.015, 0.0), (0.34, 0.16, 0.015, 1.96)], n=2)
        loft(p, "hold_frame", at(x, HEAD, -PORT - 2.25), [(0.34, 0.20, 0.015, 0.0), (0.34, 0.20, 0.015, 4.50)], n=2)
        for z in (-PORT - 2.12, -PORT + 2.12):
            p.box("steel", at(s * (HW / 2 - 0.20), (HEAD + 3.06) / 2, z), (0.070, HEAD - 3.06, 0.014), 0.002)
            for y in (3.06, 5.14):
                p.lathe("steel", at(s * (HW / 2 - 0.20), y, z, 0, FACE), [(0.0, -0.016), (0.085, -0.016), (0.085, 0.016), (0.0, 0.016)], 18)
            pin(p, at(s * (HW / 2 - 0.212), HEAD, z, -90 * s, FACE), 0.020)
        for y0, y1 in ((FLOOR, -0.38), (HEAD - 0.10, ROOF)):
            loft(p, "hold_frame", at(s * (HW / 2 - 0.02), y0, -BAY / 2, 0, -90), [(0.32, 0.26, 0.02, 0.0), (0.32, 0.26, 0.02, y1 - y0)], n=2)
            for k in range(5):
                for e in (-1, 1):
                    pin(p, at(s * (HW / 2 - 0.18), y0 + 0.4 + k * (y1 - y0 - 0.8) / 4, -BAY / 2 + e * 0.07, -90 * s, FACE), 0.017)
    for y in (*(() if bay in (0, 2) else (FLOOR + 0.02,)), ROOF - 0.02):
        loft(p, "hold_frame", at(-HW / 2, y, -BAY / 2, 90), [(0.26, 0.32, 0.02, 0.0), (0.26, 0.32, 0.02, HW)], n=2)


# --- a bay ---------------------------------------------------------------------------------------

def port(p, s):
    """A ring of bare metal bolted through her side, and the pane."""
    w, h = old.PORT[0] * 0.80, old.PORT[1]
    m = at(s * (HW / 2 + 0.06), 0, -PORT, -90 * s)
    bezel(p, "kettle_bare", m @ at(0, 1.62, 0.02), (w + 0.34, h + 0.34, 0.48), (w, h, 0.32), 0.10, 0.018, n=9)
    bezel(p, "hold_frame", m @ at(0, 1.62, -0.34), (w + 0.50, h + 0.50, 0.50), (w + 0.02, h + 0.02, 0.33), 0.32, 0.01, n=9)
    pierced(p, "kettle_glass", m @ at(0, 1.62, 0.0), rounded(w + 0.04, h + 0.04, 0.32, 9), [], 0.03, 0)
    bolted(p, m @ at(0, 1.62, 0.12), rounded(w + 0.20, h + 0.20, 0.42, 9), 0.21, 0.015)
    p.box("kettle_shell", at(s * (HW / 2 + 0.03), -0.045, -PORT), (0.26, 0.012, 2.78), 0.002)  # no gap between her side and the walk
    for x in (-1.05, 1.05):
        skin(p, "kettle_shell", [[m @ Vector((x + u, y, -0.07 + v)) for u, v in ((-0.05, 0), (-0.03, 0.058), (0.03, 0.058), (0.05, 0))] for y in (-0.35, 2.35)])


def foot(p, c, s):
    """What a pipe's clip stands on: a block through the padding to her side, a plate, four bolts."""
    x, y, z = c
    shell(p, "alu", at(s * (HW / 2 - 0.150), y, z, -90 * s), (0.15, 0.13, 0.014), 0.012, 0.003)
    p.box("hold_frame", at(s * (HW / 2 - 0.02), y, z), (0.26, 0.10, 0.12), 0.004)
    for a in (-1, 1):
        for b in (-1, 1):
            pin(p, at(s * (HW / 2 - 0.157), y + b * 0.045, z + a * 0.054, -90 * s, FACE), 0.008)


def walk(p, s, bay):
    """Plates on brackets from her side, a kick strip, a rail with a wire under it; and under it the lines to the plates, and up past the port."""
    x, inner = s * (HW / 2 - 0.92), s * RAIL
    for k in range(8):
        z = -(k + 0.5) * BAY / 8
        p.box("mill_deck", at(x, -0.020, z), (1.66, 0.030, BAY / 8 - 0.010), 0.002)
        for a in (-0.74, 0.74):
            for b in (-0.8, 0.8):
                pin(p, at(x + a, -0.005, z + b), 0.008)
        loft(p, "hold_frame", at(s * (HW / 2 + 0.10), -0.245, z, -90 * s), [(0.012, 0.40, 0.002, 0.0), (0.012, 0.10, 0.002, 1.82, 0.0, 0.14)], n=1)
        for y in (-0.10, -0.19):
            pin(p, at(s * (HW / 2 - 1.749), y, z, -90 * s, FACE), 0.012)
        loft(p, "hold_frame", at(s * (HW / 2 + 0.10), -0.050, z, -90 * s), [(0.09, 0.012, 0.002, 0.0), (0.09, 0.012, 0.002, 1.82)], n=1)
        if 0 < k < 7:
            rail_post(p, inner, z)
    rail(p, inner, -TURN, -BAY + TURN)
    # A beam along the edge ties the ends of the brackets. From across the hold it is what one sees under the walk, and not the brackets' sides in the dark.
    p.box("hold_frame", at(s * (HW / 2 - 1.742), -0.14, -BAY / 2), (0.012, 0.20, BAY), 0.002)
    p.box("hold_frame", at(s * (HW / 2 - 1.712), -0.234, -BAY / 2), (0.054, 0.012, BAY), 0.002)
    a, b = s * (HW / 2 - 0.24), s * (HW / 2 - 0.50)
    run(p, [(a, -0.26, 0.0), (a, -0.26, -BAY)], 0.09, "lagging", 1.0, [((a, -0.26, -(k + 0.75) * BAY / 8), (0, 0, 1), (0, 0.18, 0)) for k in range(0, 8, 2)])
    run(p, [(b, -0.22, 0.0), (b, -0.22, -BAY)], 0.03, "copper", 2.0, [((b, -0.22, -(k + 0.75) * BAY / 8), (0, 0, 1), (0, 0.16, 0)) for k in range(0, 8, 2)])
    # On the left the plates are fed at one end and drained at the other, in lagging. On the right that was changed: both lines come up at one end, one lagged and one bare,
    # and the other end is stopped.
    c, d = s * (HW / 2 - 0.30), s * (HW / 2 - 0.20)  # clear of the cloth
    far = 1 if bay % 2 else -1
    ways = [(1, 0.10, 3.06, 0.055, "lagging", a), (-1, 0.10, 3.06, 0.055, "lagging", a)] if s < 0 else [(far, 0.10, 3.06, 0.055, "lagging", a), (far, 0.34, 5.14, 0.032, "copper", b)]
    for out, off, y, r, mat, from_ in ways:
        end = -PORT + out * 2.12
        q = end + out * off
        run(p, [(from_, -0.26, q), (c, 0.05, q), (c, y - 0.32, q), (d, y, q), (d, y, end)], r, mat, 0.9, [], 0.09 if r > 0.05 else 0.06)
        for h_ in (1.2, 2.3):
            foot(p, (c, h_, q), s)
            p.lathe("steel", at(c, h_, q), [(r, -0.018), (r + 0.006, -0.018), (r + 0.006, 0.018), (r, 0.018)], 14)
            p.box("steel", at(s * (HW / 2 - 0.155 - (0.145 - r) / 2), h_, q), (0.145 - r, 0.034, 0.012), 0.002)
        collar(p, (c, -0.005, q), (0, 1, 0), r)


def lamps(p, bay):
    """The hoods along the roof. Their light is hung in them by the game, which knows which still burn. One of the dead has come off its brackets and is on its lead."""
    z = -BAY * 0.5 - 1.6
    for x in (-3.2, 3.2):
        hung = bay == 2 and x < 0
        m = at(x + 1.35, ROOF - 1.75, z + 0.75, 38, -21, 34) if hung else at(x, ROOF - 0.28, z)
        loft(p, "cast_dark", m @ at(0, 0, 0, 0, -90), [(0.60, 2.60, 0.05, 0.0), (0.60, 2.60, 0.05, 0.02), (0.40, 2.40, 0.05, 0.16)], n=3)
        p.box("strip_dead", m @ at(0, -0.006, 0), (0.42, 0.012, 2.42), 0.002)
        for e in (-1, 1):
            if hung:  # the one bracket stayed with the roof, and the other with the lamp
                p.box("steel", at(x, ROOF - 0.03, z + 0.8) if e > 0 else m @ at(0, 0.25, -0.8, 0, 14), (0.05, 0.22, 0.02), 0.002)
            else:
                p.box("steel", at(x, ROOF - 0.03, z + e * 0.8), (0.05, 0.22, 0.02), 0.002)
        if hung:
            a, b = Vector((x - 0.10, ROOF - 0.06, z - 0.55)), m @ Vector((0, 0.16, -0.7))
            p.lathe("cast_dark", at(a.x, a.y + 0.03, a.z, 0, 180), [(0.075, 0), (0.075, 0.05), (0.03, 0.07), (0, 0.07)], 14)
            p.pipe("cable", curve([a, a + Vector((-0.10, -0.42, -0.10)), a + Vector((-0.42, -0.72, 0.25)), a + Vector((-0.20, -1.25, 0.62)), a + Vector((0.38, -1.12, 0.30)), b + Vector((-0.20, 0.16, -0.22)), b], 0.10), 0.013, 0.0, 7)


BEAM = 1.35  # the beam along the roof: how far to the right of the middle


def beam(p, bay):
    """Along the roof, off the middle, what blocks were handed along by: a beam clamped under every rib. In the second bay the carriage is still on it, its tongs
    open; and all the way back to the head its cable, in loops, on rings that ran after it."""
    y = ROOF + 0.12 - 0.62 - 0.02
    p.box("hold_track", at(BEAM, y - 0.008, -BAY / 2), (0.17, 0.016, BAY), 0.002)
    p.box("hold_track", at(BEAM, y - 0.145, -BAY / 2), (0.014, 0.262, BAY), 0.001)
    p.box("hold_track", at(BEAM, y - 0.282, -BAY / 2), (0.17, 0.016, BAY), 0.002)
    for s in (-1, 1):
        shell(p, "steel", at(BEAM + s * 0.125, y - 0.012, -0.30, 0, 90), (0.10, 0.20, 0.030), 0.01, 0.003)
        pin(p, at(BEAM + s * 0.150, y - 0.028, -0.30, 0, 180), 0.017)
    if bay == 0:
        mark(p, at(BEAM + 0.0072, y - 0.145, -3.1, 90), "beam", 0.15)
        mark(p, at(BEAM - 0.0072, y - 0.145, -4.0, -90), "beam", 0.15)
    r, end = random.Random(4 + bay), {0: BAY, 1: 8.7}.get(bay, 0.0)
    many = round(end / 0.95)
    for k in range(many):
        z0, z1 = -end * k / many, -end * (k + 1) / many
        x, low = BEAM - 0.02, r.uniform(0.34, 0.62)
        p.pipe("cable", [(x, y - 0.36, z0), (x, y - 0.38 - low * 0.7, z0 * 0.86 + z1 * 0.14), (x + r.uniform(-0.06, 0.06), y - 0.38 - low, (z0 + z1) / 2), (x, y - 0.38 - low * 0.7, z0 * 0.14 + z1 * 0.86), (x, y - 0.36, z1)], 0.014, 0.16, 7)
        p.box("steel", at(BEAM, y - 0.335, z1), (0.19, 0.060, 0.050), 0.004)
        for s in (-1, 1):
            p.lathe("steel", at(BEAM + s * 0.055, y - 0.262, z1, 0, 0, 90), [(0, -0.012), (0.024, -0.012), (0.024, 0.012), (0, 0.012)], 10)
    if bay != 1:
        return
    m = at(BEAM, y - 0.29, -9.25)
    for s in (-1, 1):  # two cheeks over the lower flange, four wheels on it
        shell(p, "hold_frame_new", m @ at(s * 0.115, -0.07, 0, 90), (0.86, 0.34, 0.020), 0.06, 0.004)
        for e in (-1, 1):
            p.lathe("steel", m @ at(s * 0.060, 0.062, e * 0.29, 0, 0, 90), [(0, -0.024), (0.062, -0.024), (0.070, -0.030), (0.070, -0.022), (0.062, 0.024), (0, 0.024)], 18)
            pin(p, m @ at(s * 0.126, 0.062, e * 0.29, 0, 0, -90 * s), 0.018)
    p.box("hold_frame_new", m @ at(0, -0.19, 0), (0.26, 0.10, 0.62), 0.008)
    p.lathe("cast_dark", m @ at(0, -0.24, 0, 0, 180), [(0.16, 0), (0.16, 0.10), (0.11, 0.14), (0.11, 0.30), (0.07, 0.34), (0, 0.34)], 22)
    p.tube("steel", m @ Vector((0, -0.52, 0)), m @ Vector((0, -1.10, 0)), 0.042, 14)
    p.box("hold_frame_new", m @ at(0, -1.14, 0), (1.05, 0.11, 0.15), 0.010)
    for s, open_ in ((-1, 9.0), (1, 26.0)):  # the tongs: each an arm with an elbow, a pad with teeth at its end
        a = m @ Vector((s * 0.50, -1.14, 0))
        q = math.radians(open_)
        b = a + Vector((s * math.sin(q) * 0.75, -math.cos(q) * 0.75, 0))
        q -= math.radians(24)
        c = b + Vector((s * math.sin(q) * 0.80, -math.cos(q) * 0.80, 0))
        for k in (-1, 1):
            z = Vector((0, 0, k * 0.055))
            p.box("hold_frame_new", aim(a + z, b + z), (0.075, 0.80, 0.014), 0.003)
            p.box("hold_frame_new", aim(b + z * 0.7, c + z * 0.7), (0.065, 0.82, 0.014), 0.003)
        for e in (a, b, c):
            p.lathe("steel", at(*e, 0, 90), [(0, -0.085), (0.026, -0.085), (0.026, 0.085), (0, 0.085)], 12)
        w = at(*c, 0, 0, s * 8)
        p.box("cast_dark", w @ at(-s * 0.030, -0.02, 0), (0.030, 0.34, 0.52), 0.006)
        for k in range(5):
            for t in (-1, 1):
                p.lathe("steel", w @ at(-s * 0.045, -0.02 + t * 0.10, (k - 2) * 0.10, 0, 0, s * 90), [(0.014, 0), (0, 0.030)], 5)
        d = a.lerp(b, 0.55)
        p.tube("steel", m @ Vector((s * 0.12, -1.02, 0)), d, 0.020, 10)  # what drives it


STRIPS = [(-7.95, -5.58), (-5.42, -1.98), (-1.82, 2.22), (2.38, 5.52), (5.68, 7.95)]  # the floor, between its four rails
HALF = [(0.64, 6.86), (7.14, 13.96)]  # either side of the lesser rib
#: The sleepers' blankets.
TAN, GREY = "hold_cloth_tan", "hold_cloth_grey"


def lining(p, bay):
    """What covers each side of each bay: gone over by hand, no two alike."""
    a, b = 0.64, 13.96
    P0, P1 = PORT - 1.36, PORT + 1.36
    q = lambda side, u0, u1, v0, v1, seed, **k: quilted(p, side, (u0, u1, v0, v1), seed, **k)
    d = lambda side, u0, u1, v0, v1, n, m, seed, **k: boards(p, side, (u0, u1, v0, v1), n, m, seed, **k)
    e = lambda side, u0, u1, v0, v1, seed, **k: bare(p, side, (u0, u1, v0, v1), seed, **k)
    if bay == 0:
        for k, (u0, u1) in enumerate(((a, 3.3), (3.3, 5.95), (5.95, 8.6), (8.6, 11.3), (11.3, b))):  # the first lining there was: tall and narrow, a wall of it
            q(LEFT, u0, u1, 2.45, 8.5, 11 + k, mat="hold_cloth_old" if k in (1, 4) else "hold_cloth", tie=1.05)
        for k, (u0, u1) in enumerate(((a, 4.6), (4.6, 9.2), (9.2, b))):
            q(LEFT, u0, u1, -4.18, -0.42, 21 + k, mat="hold_cloth_old", tie=1.5, fat=0.20)
        d(LEFT, a, b, -7.0, -4.34, 5, 1, 31, loose=((3, 0),))
        d(LEFT, a, P0, -0.38, 2.42, 2, 1, 32), d(LEFT, P1, b, -0.38, 2.42, 2, 1, 33, new=((1, 0),))
        d(RIGHT, a, b, 2.45, 8.5, 5, 2, 34, new=((2, 1),), gone=((4, 0),))
        for u0, u1, s in ((a, P0, 35), (P1, b, 36)):
            q(RIGHT, u0, u1, -0.38, 2.42, s, mat="hold_cloth", tie=0.72, fat=0.10)
        q(RIGHT, a, 7.4, -3.02, -0.42, 37, mat=GREY, tie=0.80, fat=0.12), q(RIGHT, 7.4, b, -3.02, -0.42, 38, mat="hold_cloth_old", tie=0.80, fat=0.12)
        e(RIGHT, a, b, -7.0, -3.18, 39, frost=4, hem="foot")
        for k, (v0, v1) in enumerate(STRIPS):
            d(UNDER, a, b, v0, v1, (1, 1, 2, 1, 1)[k], (5, 6, 5, 7, 6)[k], 40 + k, new=((0, 3),) if k == 2 else ((0, 1),) if k == 3 else (), stood=((0, 1), 2.6) if k == 1 else None, held=(0, 2) if k == 3 else None)
        for k in range(5):
            for n, (u0, u1) in enumerate(HALF):
                q(OVER, u0, u1, -8.0 + 3.2 * k, -4.8 + 3.2 * k, 50 + k * 2 + n, mat="hold_cloth_old" if (k, n) in ((1, 0), (4, 1), (2, 1)) else "hold_cloth", tie=1.55)
    elif bay == 1:
        q(LEFT, a, 6.86, 2.45, 8.5, 111, mat="hold_cloth_old", tie=1.5, fat=0.19), q(LEFT, 6.86, b, 2.45, 8.5, 112, mat="hold_cloth", tie=1.5, fat=0.19)
        q(LEFT, a, 5.2, -4.18, -0.42, 113, mat="hold_cloth_old", tie=1.1), q(LEFT, 5.2, 9.0, -4.18, -0.42, 114, mat="hold_cloth", tie=1.1, fallen=("tr", 1.5))
        e(LEFT, 9.0, b, -4.18, -0.42, 115, frost=3, hem="start")
        q(LEFT, a, 7.0, -7.0, -4.34, 116, mat=TAN, tie=0.85, fat=0.11), d(LEFT, 7.0, b, -7.0, -4.34, 3, 1, 117)
        q(LEFT, a, P0, -0.38, 2.42, 118, mat="hold_cloth", tie=1.3), q(LEFT, P1, b, -0.38, 2.42, 119, mat=GREY, tie=0.9, fat=0.12)
        for k in range(3):
            q(RIGHT, (a, 5.1, 9.5)[k], (5.1, 9.5, b)[k], 5.62, 8.5, 120 + k, mat=("hold_cloth", "hold_cloth", "hold_cloth_old")[k], tie=0.70, fat=0.11)
        d(RIGHT, a, b, 2.45, 5.60, 4, 1, 124)
        d(RIGHT, a, P0, -0.38, 2.42, 3, 1, 125, new=((1, 0),)), e(RIGHT, P1, b, -0.38, 2.42, 126, frost=2)
        d(RIGHT, a, b, -7.0, -0.42, 4, 3, 127, gone=((2, 1),), loose=((1, 2),), new=((0, 0), (3, 1)), held=(3, 0))
        for k, (v0, v1) in enumerate(STRIPS):
            if k == 2:
                for n, (u0, u1) in enumerate(HALF):
                    q(UNDER, u0, u1, v0, v1, 130 + n, mat="hold_cloth_old", tie=1.0, fat=0.10)
            else:
                d(UNDER, a, b, v0, v1, (1, 2, 0, 2, 1)[k], (6, 5, 0, 6, 5)[k], 132 + k, gone=((1, 1), (1, 2)) if k == 3 else (), loose=((0, 4),) if k == 1 else ())
        for k, (u0, u1) in enumerate(((a, 3.5), (3.5, 6.86), (7.14, 10.4), (10.4, b))):
            for n, (v0, v1) in enumerate(((-8.0, -2.4), (-2.4, 1.0), (1.0, 8.0))):
                q(OVER, u0, u1, v0, v1, 140 + k * 3 + n, mat="hold_cloth_old" if (k + n) % 4 == 1 else "hold_cloth", tie=1.2)
    elif bay == 2:
        for k in range(3):
            q(LEFT, (a, 3.6, 9.4)[k], (3.6, 9.4, b)[k], 5.2, 8.5, 210 + k, mat=("hold_cloth", "hold_cloth_old", "hold_cloth")[k], tie=1.15)
        d(LEFT, a, b, 2.45, 5.18, 6, 1, 214, gone=((4, 0),))
        q(LEFT, a, P0, -0.38, 2.42, 215, mat="hold_cloth_old", tie=0.9, fat=0.13), e(LEFT, P1, b, -0.38, 2.42, 216, frost=2, hem="top")
        q(LEFT, a, 7.6, -4.18, -0.42, 217, mat="hold_cloth", tie=1.25), q(LEFT, 7.6, b, -4.18, -0.42, 218, mat="hold_cloth_old", tie=1.25)
        d(LEFT, a, b, -7.0, -4.34, 4, 1, 219, new=((0, 0), (1, 0)))
        e(RIGHT, a, 8.8, 5.55, 8.5, 220, frost=4, hem="end"), q(RIGHT, 8.8, b, 5.55, 8.5, 221, mat="hold_cloth", tie=1.4, fallen=("tl", 1.1))
        for k in range(3):
            q(RIGHT, (a, 4.9, 9.7)[k], (4.9, 9.7, b)[k], 2.45, 5.5, 222 + k, mat=("hold_cloth_old", "hold_cloth", "hold_cloth")[k], tie=1.0)
        d(RIGHT, a, P0, -0.38, 2.42, 2, 2, 226), d(RIGHT, P1, b, -0.38, 2.42, 1, 1, 227)
        q(RIGHT, a, 6.2, -3.02, -0.42, 228, mat="hold_cloth_old", tie=1.3), q(RIGHT, 6.2, b, -3.02, -0.42, 229, mat="hold_cloth", tie=1.3)
        d(RIGHT, a, b, -7.0, -3.18, 5, 1, 230, loose=((3, 0),))
        for k, (v0, v1) in enumerate(STRIPS):
            if k == 0:
                e(UNDER, a, b, v0, v1, 231, frost=4)
            else:
                d(UNDER, a, b, v0, v1, (0, 1, 2, 1, 1)[k], (0, 7, 5, 5, 6)[k], 232 + k, new=((0, 5),) if k == 1 else ())
        d(OVER, a, b, -8.0, -0.2, 3, 5, 240, gone=((1, 3),), loose=((2, 1),))
        for n, (u0, u1) in enumerate(HALF):
            q(OVER, u0, u1, -0.2, 8.0 if n else 3.9, 242 + n, mat="hold_cloth_old" if n else "hold_cloth", tie=1.4)
        q(OVER, a, 6.86, 3.9, 8.0, 245, mat="hold_cloth", tie=0.8, fat=0.12)
    else:
        e(LEFT, a, 6.86, 2.45, 8.5, 311, frost=6, hem="foot"), q(LEFT, 7.14, b, 2.45, 8.5, 312, mat="hold_cloth_old", tie=1.35, fat=0.2)
        d(LEFT, a, P0, -0.38, 2.42, 2, 1, 313), d(LEFT, P1, b, -0.38, 2.42, 3, 1, 314, gone=((2, 0),))
        for k in range(4):
            q(LEFT, (a, 4.0, 7.3, 10.7)[k], (4.0, 7.3, 10.7, b)[k], -7.0, -0.42, 315 + k, mat=("hold_cloth_old", "hold_cloth", "hold_cloth_old", "hold_cloth")[k], tie=1.15)
        for k in range(2):
            q(RIGHT, (a, 8.1)[k], (8.1, b)[k], 2.45, 8.5, 320 + k, mat=("hold_cloth", "hold_cloth_old")[k], tie=1.25)
        q(RIGHT, a, P0, -0.38, 2.42, 323, mat=TAN, tie=0.75, fat=0.10), q(RIGHT, P1, b, -0.38, 2.42, 324, mat="hold_cloth", tie=1.2)
        d(RIGHT, a, b, -7.0, -0.42, 6, 2, 325, gone=((4, 1),), new=((1, 1), (2, 1)))
        for n, (u0, u1) in enumerate(HALF):
            q(UNDER, u0, u1, -7.95, -5.58, 330 + n, mat="hold_cloth_old", tie=1.1, fat=0.12), q(UNDER, u0, u1, 2.38, 7.95, 332 + n, mat=("hold_cloth", "hold_cloth_old")[n], tie=1.4, fat=0.14)
        e(UNDER, a, 6.86, -5.42, 2.22, 335, frost=5, hem="end"), d(UNDER, 7.14, b, -5.42, 2.22, 4, 3, 336, gone=((3, 0),))
        e(OVER, a, b, -4.8, 1.0, 340, frost=6)
        for n, (u0, u1) in enumerate(HALF):
            q(OVER, u0, u1, -8.0, -4.8, 341 + n, mat="hold_cloth_old", tie=1.3), q(OVER, u0, u1, 1.0, 8.0, 343 + n, mat=("hold_cloth_old", "hold_cloth")[n], tie=1.6)


#: Rings let into the boards round where a block was to stand, a pull of a strap away from it: which bay, u, v, turned how far.
RINGS = [(0, 1.95, -2.45, 20), (0, 4.95, -2.45, -35), (0, 4.95, -4.95, 200), (3, 8.90, -2.40, 15), (3, 12.35, -4.90, 160)]


def ring_down(p, u, v, turn):
    """One of them: a plate with four nuts, a staple welded on it, and the ring, lying as it fell."""
    m = on(UNDER, u, v, 0.05) @ at(0, 0, 0, 0, 0, turn)
    shell(p, "steel", m @ at(0, 0, 0.006), (0.21, 0.13, 0.012), 0.018, 0.003)
    for a in (-0.080, 0.080):
        for b in (-0.042, 0.042):
            nut(p, m @ at(a, b, 0.012, 0, FACE), 0.010)
    p.pipe("steel", [m @ Vector(q) for q in ((-0.036, 0, 0.008), (-0.036, 0, 0.040), (0.036, 0, 0.040), (0.036, 0, 0.008))], 0.008, 0.016, 8)
    p.pipe("steel", [m @ Vector((0.056 * math.cos(k * math.tau / 20), 0.050 + 0.056 * math.sin(k * math.tau / 20), 0.024 - 0.10 * 0.056 * math.sin(k * math.tau / 20))) for k in range(21)], 0.008, None, 8)


RAILS = [[(UNDER, -5.50), (UNDER, -1.90), (UNDER, 2.30), (UNDER, 5.60), (LEFT, -4.26), (RIGHT, -3.10)], [(UNDER, -5.50), (UNDER, -1.90), (UNDER, 2.30), (UNDER, 5.60), (LEFT, -4.26)],
         [(UNDER, -5.50), (UNDER, -1.90), (UNDER, 2.30), (UNDER, 5.60), (LEFT, -4.26), (RIGHT, -3.10)], [(UNDER, -5.50), (UNDER, 2.30)]]


def left_behind(p, bay):
    """The work, where it stopped: straps still hooked on, half a net, bars for wedging, chocks; and where blocks stood."""
    G = FLOOR + 0.03  # the floor's boards
    for k, *q in RINGS:
        if k == bay:
            ring_down(p, *q)
    if bay == 0:
        lashing(p, [(-2.50, G + 0.03, -4.90), (-2.85, G + 0.12, -4.75), (-3.3, G + 0.03, -4.45), (-3.7, G + 0.05, -4.35), (-4.1, G + 0.18, -4.60), (-4.2, G + 0.26, -4.95)], (True, False), at_=0.45)  # still on its ring
        lashing(p, [(-5.50, G, -3.2), (-5.1, G + 0.05, -3.25), (-4.2, G + 0.02, -3.5), (-3.2, G + 0.14, -3.35), (-2.4, G + 0.05, -3.05), (-1.90, G, -3.0)])
        lashing(p, [(2.30, G, -9.9), (2.75, G + 0.10, -9.8), (3.4, G + 0.03, -10.3), (3.7, G + 0.16, -11.0), (3.1, G + 0.32, -11.4), (2.8, G + 0.12, -11.1)], (True, False))
        lashing(p, [(-HW / 2 + 0.06, -4.26, -10.2), (-HW / 2 + 0.24, -4.55, -10.25), (-HW / 2 + 0.36, -5.4, -10.4), (-HW / 2 + 0.70, -6.2, -10.2), (-6.7, G + 0.10, -10.0), (-5.50, G, -9.9)], (True, True), out=(1, 0.3, 0))
        for k in range(6):  # bars, stowed on two arms along the bare side
            y = -4.35 - 0.17 * k
            if k == 3:
                continue
            p.pipe("alu", [(HW / 2 - 0.24, y, -2.0 - 0.07 * (k % 3)), (HW / 2 - 0.24, y, -6.3 - 0.07 * (k % 3))], 0.045, None, 12)
            for z in (-2.0 - 0.07 * (k % 3), -6.3 - 0.07 * (k % 3)):
                p.lathe("rubber", at(HW / 2 - 0.24, y, z, 0, FACE), [(0, -0.03), (0.062, -0.03), (0.062, 0.03), (0, 0.03)], 12)
        for z in (-2.9, -5.5):
            p.box("hold_frame", at(HW / 2 - 0.10, -4.78, z), (0.06, 1.20, 0.09), 0.004)
            for k in range(6):
                p.box("steel", at(HW / 2 - 0.20, -4.35 - 0.17 * k - 0.055, z), (0.20, 0.012, 0.06), 0.002)
    elif bay == 1:
        # The net was hung across her, from a line under the walks to the floor's rails. Its right half came away and has drifted open like a gate.
        z0, wide, high = -1.35, 9.6, 6.3
        hinge = 0.42

        def spot(s, t):
            x, y, z = -6.20 + wide * min(s, hinge), FLOOR + 0.04 + high * t, z0
            z -= 0.55 * math.sin(math.pi * min(1.0, s / hinge)) * math.sin(math.pi * t) + 0.10 * noise.noise(Vector((s * 6, t * 6, 1)))
            y -= 0.40 * t * math.sin(math.pi * min(1.0, s / hinge)) ** 2
            if s > hinge:
                far = (s - hinge) * wide
                turn = math.radians(38 + 46 * t) * min(1.0, far / 1.6)
                fall = 0.30 * far ** 1.5 * t ** 1.4 * 0.62
                x += far * math.cos(turn) + 0.22 * math.sin(far * 2.4 + t * 5)
                z -= far * math.sin(turn) + 0.26 * math.sin(far * 1.7 + t * 3)
                y = max(FLOOR + 0.07 + 0.05 * abs(noise.noise(Vector((s * 9, t * 9, 4)))), y - fall)
            return x, y, z
        net(p, spot, 27, 18, lambda s, t: math.hypot((s - 0.60) * 1.5, t - 0.62) > 0.13 + 0.05 * math.sin(math.atan2(t - 0.62, s - 0.60) * 5) and not (s > 0.93 and t > 0.80))
        for k in range(5):  # what ties it to the left walk's edge, and one that still holds the line for the rest
            a = Vector(spot(hinge * k / 4, 1.0))
            p.pipe("hold_strap", [a, (a.x - 0.03, -0.30, -1.28)], 0.012, None, 6)
        p.pipe("steel", [(-6.27, -0.34, -1.28), (-1.0, -0.40, -1.30), (6.27, -0.34, -1.28)], 0.010, 0.5, 7)
        for s in (-1, 1):
            p.lathe("steel", at(s * 6.268, -0.33, -1.28, 0, 0, 90), [(0.05, -0.012), (0.05, 0.012), (0.018, 0.016), (0.018, -0.016)], 14)
        mark(p, at(-HW / 2 + 1.7355, -0.14, -2.2, 90), "net", 0.17)
        lashing(p, [(5.60, G, -8.3), (5.3, G + 0.06, -8.3), (4.4, G + 0.20, -8.9), (3.5, G + 0.05, -9.5), (2.30, G, -9.6)])
    elif bay == 2:
        # Chocks, a pair that a block still stood between when the last was sent on; and a bar wedged where nothing is.
        for u, v, turn in ((3.0, -3.7, 3), (5.45, -3.7, -2)):
            m = on(UNDER, u, v, 0.05) @ at(0, 0, 0, 0, 0, turn)
            skin(p, "hold_frame_new", [[m @ Vector((x, y, z)) for y, z in ((-0.17, 0), (0.17, 0), (0.17 if u > 4 else -0.06, 0.24), (0.06 if u > 4 else -0.17, 0.24))] for x in (-1.15, 1.15)])
            for x in (-0.8, 0.8):
                p.box("rubber", m @ at(x, 0.06 if u > 4 else -0.06, 0.245), (0.40, 0.10, 0.016), 0.003)
        a, b = Vector((5.60, G + 0.03, -11.6)), Vector((HW / 2 - 0.10, -3.10, -12.0))
        way = (b - a).normalized()
        p.pipe("alu", [a, b], 0.045, None, 12)
        p.pipe("alu", [a.lerp(b, 0.5), b - way * 0.03], 0.036, None, 12)
        for c in (a, b):
            p.lathe("rubber", aim(c, c + way * 0.01), [(0, -0.035), (0.066, -0.035), (0.066, 0.035), (0, 0.035)], 14)
        p.lathe("steel", aim(a.lerp(b, 0.52), b), [(0.046, -0.05), (0.060, -0.05), (0.060, 0.05), (0.046, 0.05)], 14)
        lashing(p, [(-5.50, G, -3.4), (-5.0, G + 0.08, -3.45), (-4.1, G + 0.30, -4.0), (-3.0, G + 0.06, -4.4), (-1.90, G, -4.5)])
        lashing(p, [(HW / 2 - 0.05, -3.10, -4.4), (HW / 2 - 0.40, -3.35, -4.5), (HW / 2 - 0.75, -4.1, -4.9), (HW / 2 - 0.55, -4.9, -5.3), (HW / 2 - 0.9, -5.3, -5.2)], (True, False), out=(-1, 0.2, 0))
        lashing(p, [(2.30, G, -8.6), (1.7, G + 0.05, -8.6), (0.8, G + 0.02, -8.2), (-0.4, G + 0.12, -8.5), (-1.2, G + 0.04, -8.9), (-1.90, G, -8.9)])
    else:
        lashing(p, [(2.30, G, -11.0), (1.7, G + 0.07, -11.1), (0.6, G + 0.20, -11.0), (-0.6, G + 0.05, -10.4), (-1.0, G + 0.24, -9.8), (-0.5, G + 0.40, -9.5)], (True, False))


#: What is written and what was left on it, laid over whatever is there: which side, u, v, which, how high, turned how far.
SAID = [[(UNDER, 6.2, 0.3, "drag2", 1.7, 84), (UNDER, 10.6, -3.6, "drag1", 1.5, 95), (UNDER, 5.6, 3.9, "scrape4", 1.0, 80), (UNDER, 2.0, 0.2, "slid1", 0.75, 91), (RIGHT, 3.1, 7.0, "hold", 1.35, 0), (LEFT, 11.0, -5.6, "lash", 0.62, 0), (LEFT, 6.9, -2.6, "scuff5", 0.55, 0)],
        [(UNDER, 10.4, -3.8, "drag2", 1.8, 98), (UNDER, 10.2, 0.4, "scrape3", 1.2, 60), (UNDER, 7.0, 0.7, "slid2", 0.80, 88), (UNDER, 11.0, 3.8, "scrape2", 0.9, 70), (RIGHT, 3.4, -5.6, "high", 0.34, 0), (RIGHT, 8.6, -5.6, "scuff2", 0.45, 0), (LEFT, 10.6, -5.7, "scuff3", 0.60, 0)],
        [(UNDER, 4.1, 4.0, "drag1", 1.9, 86), (UNDER, 5.4, 0.2, "scuff3", 0.60, 30), (UNDER, 9.8, 4.0, "scrape5", 1.1, 100), (UNDER, 8.6, -3.6, "drag1", 1.5, 90), (LEFT, 3.6, -5.6, "relined", 0.34, 0), (RIGHT, 10.4, -5.0, "scuff4", 0.60, 0)],
        [(UNDER, 7.6, 0.7, "drag2", 1.8, 92), (UNDER, 12.1, 0.4, "slid2", 0.85, 272), (UNDER, 12.0, 4.1, "slid1", 0.70, 266), (UNDER, 4.9, -3.6, "scuff5", 0.70, 200), (RIGHT, 3.6, -5.4, "scuff2", 0.50, 0), (RIGHT, 10.0, -1.9, "lash", 0.60, 0)]]
#: Blankets over holes: which side, u, v, how wide and high, turned how far, which.
SEWN = [[(LEFT, 7.0, 4.3, 1.7, 1.2, 4, TAN), (LEFT, 2.6, -1.9, 1.1, 1.5, -6, GREY), (OVER, 9.9, -3.6, 1.3, 1.9, 3, TAN)],
        [(LEFT, 3.0, 6.9, 1.9, 1.5, -3, GREY), (LEFT, 4.6, 4.2, 1.2, 1.0, 7, TAN), (LEFT, 10.6, 5.9, 1.4, 2.1, 2, TAN), (OVER, 5.2, 4.3, 1.8, 1.3, -5, GREY), (UNDER, 4.0, 0.3, 1.5, 1.3, 8, TAN)],
        [(LEFT, 4.2, -2.1, 2.1, 1.4, 3, GREY), (LEFT, 11.3, -2.6, 1.0, 1.5, -4, TAN), (LEFT, 8.4, -1.3, 0.8, 1.0, 4, "hold_cloth"), (OVER, 10.4, 4.6, 1.6, 2.2, 4, GREY), (RIGHT, 7.4, 3.0, 1.2, 0.9, -4, TAN)],
        [(RIGHT, 5.2, 6.6, 2.0, 1.5, -4, TAN), (RIGHT, 10.9, 4.2, 1.6, 1.6, 6, GREY), (LEFT, 5.9, -3.1, 1.5, 1.3, 5, TAN), (LEFT, 12.2, -5.0, 1.2, 1.7, -3, GREY), (OVER, 11.0, 4.7, 1.9, 1.4, 5, TAN), (UNDER, 3.6, 5.3, 1.5, 1.8, 3, GREY)]]


def hold_bay(bay):
    """Fourteen metres of the hold, the first by the gate: a great rib at its start and a lesser one at the half."""
    p = Raw(f"HoldBay{bay}")
    x_ = HW / 2 + 0.14
    w, h = old.PORT[0] * 0.80, old.PORT[1]
    for s in (-1, 1):  # plate behind it all, with holes for the two ports
        pierced(p, "kettle_shell", at(s * x_, 0, -BAY / 2, -90 * s), [(-BAY / 2, FLOOR - 0.3), (BAY / 2, FLOOR - 0.3), (BAY / 2, ROOF + 0.3), (-BAY / 2, ROOF + 0.3)], [moved(rounded(w + 0.04, h + 0.04, 0.34, 8), s * (BAY / 2 - PORT), 1.62)], 0.02, 0)
    for y in (FLOOR - 0.14, ROOF + 0.14):
        p.box("kettle_shell", at(0, y, -BAY / 2), (HW + 0.3, 0.02, BAY), 0)
    great_rib(p, bay)
    lesser_rib(p, bay)
    for s in (-1, 1):
        port(p, s)
    lining(p, bay)
    for side, v in RAILS[bay]:
        track(p, side, v, RIB + 0.02, BAY)
    tree = BVHTree.FromBMesh(p.bm)
    for k, (side, u, v, wide, high, turn, mat) in enumerate(SEWN[bay]):
        patch(p, side, u, v, wide, high, turn, mat, tree, bay * 20 + k)
    tree = BVHTree.FromBMesh(p.bm)
    for side, u, v, name, high, turn in SAID[bay]:
        lay_over(p, on(side, u, v) @ at(0, 0, 0, 0, 0, turn), name, high, 0.16, 0.010, 0.45, tree)
    for s in (-1, 1):
        walk(p, s, bay)
    for z, x, turn, k in ((-3.1, -7.4, 83, 2), (-10.8, -6.75, 118, 4), (-5.6, 7.2, 64, 5)) if bay % 2 else ((-8.9, -7.2, 74, 5), (-4.0, 7.3, 101, 2)):
        mark(p, at(x, -0.004, z, 0, -90), f"scrape{k}", 0.42, turn)
    lamps(p, bay)
    beam(p, bay)
    left_behind(p, bay)
    # One way to the lamps and the wheels' tell-tales, along the left and not the right: a ladder of cable, hung from her ribs.
    y, x = 7.05, -HW / 2 + 0.82
    tray(p, (x, y, 0.0), (x, y, -BAY), 0.30, 60 + bay, 7, None, (1, 0, 0), "alu", 0.05)
    for z, back in ((-0.30, 0.32), (-BAY / 2, 0.66)):
        p.box("steel", at(x - 0.15 - back / 2 + 0.22, y - 0.035, z), (back + 0.36, 0.03, 0.05), 0.003)
        p.tube("steel", (x + 0.10, y - 0.05, z), (x - 0.13 - back * 0.5, y - 0.42, z), 0.014, 7)
    for u, to in ((8.6, -3.2),) if bay != 3 else ((9.5, -3.2),):  # up from it, to the lamps
        loom(p, [(x, y + 0.03, -u), (x + 0.10, y + 0.7, -u), (x + 0.65, ROOF - 0.55, -u), (x + 1.4, ROOF - 0.24, -u), (to - 0.4, ROOF - 0.20, -u), (to - 0.1, ROOF - 0.16, -u)], 3, bay, 0.02, (0.008, 0.013), sides=6, step=0.3)
    return p


HELD = "hold_rail"  # dipped in something dark that is not cold to take hold of


def rail(p, x, a, b):
    """The hold's rail along the edge of a walk at x, from a to b: what a hand holds, a wire under it, and a strip that stops a boot."""
    p.box("alu", at(x, 0.055, (a + b) / 2), (0.005, 0.11, abs(a - b)), 0.001)
    p.pipe(HELD, [(x, 1.06, a), (x, 1.06, b)], 0.024, None, 16)
    p.pipe("steel", [(x, 0.56, a), (x, 0.56, b)], 0.006, None, 8)


def rail_post(p, x, z):
    p.pipe("alu", [(x, 0.0, z), (x, 1.045, z)], 0.018, None, 12)
    p.lathe("alu", at(x, -0.004, z), [(0.045, 0), (0.045, 0.007), (0.022, 0.012), (0.019, 0.024)], 14)


def corners(p, z):
    """Where the rail turns: a post of its own, a round knuckle that both ways of it are welded into, and an eye for the wires."""
    for s in (-1, 1):
        x = s * RAIL
        p.pipe("alu", [(x, 0.0, z), (x, 1.045, z)], 0.022, None, 14)
        p.lathe("alu", at(x, -0.004, z), [(0.060, 0), (0.060, 0.008), (0.028, 0.014), (0.023, 0.030)], 18)
        p.lathe(HELD, at(x, 1.06, z), [(0.033 * math.cos(a), 0.033 * math.sin(a)) for a in [(k / 8 - 0.5) * math.pi for k in range(9)]], 20)
        p.lathe("steel", at(x, 0.56, z), [(0.022, -0.016), (0.031, -0.012), (0.031, 0.012), (0.022, 0.016)], 16)


def hold_rail():
    """What of the rail lies over a join between two bays. It is a piece of its own, for at the hold's two ends the walk goes round there and it may not bar it."""
    p = Raw("HoldRail")
    for s in (-1, 1):
        rail(p, s * RAIL, TURN, -TURN)
        for z in (-BAY / 16, BAY / 16):
            rail_post(p, s * RAIL, z)
    return p


def walk_across(p, s, holes=8):
    """The walk along one end of the hold, `s` which way out from the wall it goes, with its rail."""
    inner = HW - 3.44
    for i in range(8):
        x = -inner / 2 + (i + 0.5) * inner / 8
        p.box("mill_deck", at(x, -0.020, s * 0.98), (inner / 8 - 0.010, 0.030, 1.80), 0.002)
        for a in (-0.7, 0.7):
            nut(p, at(x + a, -0.005, s * 0.15), 0.008)
            nut(p, at(x + a, -0.005, s * 1.80), 0.008)
        loft(p, "hold_frame", at(x, -0.245, 0, 0 if s > 0 else 180), [(0.012, 0.40, 0.002, -0.10), (0.012, 0.10, 0.002, 1.84, 0.0, 0.14)], n=1)
        for y in (-0.10, -0.19):
            nut(p, at(x, y, s * 1.879, 0 if s > 0 else 180, FACE), 0.012)
        if 0 < i < 7:
            rail_post(p, RAIL * (i / 3.5 - 1), s * TURN)
    p.box("hold_frame", at(0, -0.14, s * 1.872), (2 * RAIL, 0.20, 0.012), 0.002)
    p.box("hold_frame", at(0, -0.234, s * 1.842), (2 * RAIL, 0.012, 0.054), 0.002)
    p.box("alu", at(0, 0.055, s * TURN), (2 * RAIL, 0.11, 0.005), 0.001)
    p.pipe(HELD, [(-RAIL, 1.06, s * TURN), (RAIL, 1.06, s * TURN)], 0.024, None, 16)
    p.pipe("steel", [(-RAIL, 0.56, s * TURN), (RAIL, 0.56, s * TURN)], 0.006, None, 8)
    corners(p, s * TURN)


def hold_head():
    """The near end of the hold, that looks along -z here: the plant's room comes through it, and a walk goes across in front."""
    p = Raw("HoldHead")
    hole = [(-W / 2, -0.10), (W / 2, -0.10), (W / 2, H), (-W / 2, H)]
    pierced(p, "kettle_shell", at(0, 0, 0.14), [(-8.3, FLOOR - 0.3), (8.3, FLOOR - 0.3), (8.3, ROOF + 0.3), (-8.3, ROOF + 0.3)], [hole], 0.02, 0)
    for k, (x0, x1) in enumerate(((-8.0, -5.3), (-5.3, -2.9))):
        quilted(p, NEAR, (x0, x1, 4.05, 9.0), 701 + k, "hold_cloth_old" if k else "hold_cloth", 1.1)
    boards(p, NEAR, (-2.9, 3.4, 4.05, 9.0), 3, 2, 703, new=((0, 1),))
    quilted(p, NEAR, (3.4, 8.0, 4.05, 6.4), 704, GREY, 0.9, 0.13), quilted(p, NEAR, (3.4, 8.0, 6.4, 9.0), 705, "hold_cloth", 1.3)
    boards(p, NEAR, (-8.0, -3.62, -0.38, 4.03), 2, 2, 706, new=((0, 0),)), quilted(p, NEAR, (3.62, 8.0, -0.38, 4.03), 707, "hold_cloth_old", 1.3)
    bare(p, NEAR, (-8.0, -1.4, -7.0, -0.45), 708, 5, "top"), boards(p, NEAR, (-1.4, 3.1, -7.0, -0.45), 2, 3, 709, gone=((1, 1),)), quilted(p, NEAR, (3.1, 8.0, -7.0, -0.45), 710, "hold_cloth", 1.2)
    tree = BVHTree.FromBMesh(p.bm)
    patch(p, NEAR, 5.9, 5.3, 1.3, 1.0, 5, TAN, tree, 71), patch(p, NEAR, 5.0, -3.0, 1.6, 2.0, -4, TAN, tree, 72)
    tree = BVHTree.FromBMesh(p.bm)
    for x, y, name, high in ((0.2, 6.5, "hold", 2.3), (-5.75, 1.72, "tally", 1.05), (0.9, -5.6, "scuff1", 1.0)):
        lay_over(p, on(NEAR, x, y), name, high, 0.16, 0.008, 0.45, tree)
    # Round the room's own end, bare plate with a collar bolted to it.
    loft(p, "kettle_bare", at(0, 1.53, 0.0, 180), [(W + 0.50, H + 0.56, 0.52, -0.12), (W + 0.50, H + 0.56, 0.52, 0.05), (W + 0.44, H + 0.50, 0.50, 0.06), (W + 0.02, H + 0.08, 0.44, 0.06), (W + 0.02, H + 0.08, 0.44, -0.12)], ends=False, n=8)
    bolted(p, at(0, 1.53, -0.06, 180), rounded(W + 0.26, H + 0.32, 0.48, 8), 0.34, 0.016)
    walk_across(p, -1)
    # A rack of the scrapers they walked the plates with, each as long as two people.
    for k in range(4):
        x = 5.2 + 0.16 * k
        p.pipe("alu", [(x, 0.30, -0.40), (x, 3.7, -0.38)], 0.014, None, 10)  # well off the cloth
        loft(p, "steel", at(x, 0.30, -0.40, 0, 90), [(0.03, 0.03, 0.01, -0.03), (0.034, 0.034, 0.012, 0.03), (0.10, 0.008, 0.002, 0.07), (0.13, 0.004, 0.001, 0.26)], n=2)
        for y, z in ((1.5, -0.393), (3.0, -0.384)):
            ribbon(p, [(x + 0.030 * math.cos(a), y, z - 0.030 * math.sin(a)) for a in [t * 0.7 for t in range(-1, 6)]], 0.03, "webbing", (0, 1, 0), 0.03)
    for y in (1.5, 3.0):  # two arms out of the wall, and a bar across them
        p.box("hold_frame", at(5.44, y, -0.355), (0.74, 0.06, 0.03), 0.004)
        for x in (5.12, 5.76):
            p.box("hold_frame", at(x, y, -0.30), (0.04, 0.06, 0.10), 0.004)
            # Each stands on a block that goes through the blanket to the wall, with a plate on it and four bolts.
            shell(p, "hold_frame", at(x, y, -0.05, 180), (0.15, 0.17, 0.42), 0.012, 0.006)
            shell(p, "kettle_bare", at(x, y, -0.264, 180), (0.18, 0.20, 0.012), 0.016, 0.003)
            for a in (-1, 1):
                for b in (-1, 1):
                    nut(p, at(x + a * 0.064, y + b * 0.074, -0.270, 180, FACE), 0.010)
    shell(p, "hold_frame", at(5.44, 2.2, -0.360, 180), (0.40, 0.16, 0.006), 0.01, 0.002)
    for x in (5.26, 5.62):
        p.box("hold_frame", at(x, 2.25, -0.350), (0.02, 1.52, 0.012), 0.002)
    mark(p, at(5.44, 2.2, -0.3635, 180), "scrapers", 0.10)
    return p


def hold_end():
    """The far end, that looks along +z: the neck the vapour used to come down, twelve blades shut across it."""
    p = kept(old.hold_end, ceramic="kettle_shell")
    corners(p, TURN)
    for s in (-1, 1):  # the last bay stops a little short of this wall
        rail(p, s * RAIL, TURN + 0.20, TURN)
    for s in (-1, 1):  # and where it meets the last bay's sides the corner is shut from floor to roof by an angle
        p.box("hold_frame", at(s * (HW / 2 - 0.045), (ROOF + FLOOR) / 2, 0.300), (0.15, ROOF - FLOOR, 0.10), 0.004)
        p.box("hold_frame", at(s * (HW / 2 - 0.012), (ROOF + FLOOR) / 2, 0.390), (0.075, ROOF - FLOOR, 0.14), 0.004)
        for k in range(24):
            pin(p, at(s * (HW / 2 - 0.085), FLOOR + 0.5 + k * 0.69, 0.351, 0, FACE), 0.012)
    boards(p, FAR, (-8.0, 1.6, 6.46, 9.0), 4, 1, 801, gone=((2, 0),)), quilted(p, FAR, (1.6, 8.0, 6.46, 9.0), 802, "hold_cloth", 1.2)
    quilted(p, FAR, (-8.0, -3.2, -7.0, -4.46), 803, "hold_cloth_old", 1.2), quilted(p, FAR, (-3.2, 2.4, -7.0, -4.46), 804, "hold_cloth", 1.2), boards(p, FAR, (2.4, 8.0, -7.0, -4.46), 3, 1, 805)
    quilted(p, FAR, (-8.0, -5.45, 1.2, 6.44), 806, "hold_cloth", 1.1), quilted(p, FAR, (-8.0, -5.45, -4.44, 1.2), 807, TAN, 0.8, 0.12)
    boards(p, FAR, (5.45, 8.0, -4.44, 2.6), 1, 3, 808, new=((0, 1),)), quilted(p, FAR, (5.45, 8.0, 2.6, 6.44), 809, "hold_cloth_old", 1.1)
    for a in (-14, 1, 15):  # what came in off the tent slid in over its lower lip
        mark(p, on(FAR, 0, 1.0, -0.0255) @ at(0, 0, 0, 0, 0, a) @ at(0, -4.90, 0), "lip", 0.30, 0 if a > 0 else 180, laid=True)
    tree = BVHTree.FromBMesh(p.bm)
    patch(p, FAR, -6.6, 3.9, 1.3, 1.6, 5, GREY, tree, 81)
    return p
