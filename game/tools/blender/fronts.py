"""The printer's front, and the grinder's: two machines that are part of the wall.

blender --background --factory-startup --python tools/blender/fronts.py -- <work.blend>
Made as tools/blender/sides.py is, and with its tools. Each piece keeps the name and the origin it had in maw.py, and halls/mill_hall.gd puts it
in that one's place. x along the wall, y up, z out into the hall, z 0 on the line of the wall.

How they are made. The printer's front is 3 mm sheet folded at its edges and screwed to a frame, 6 mm from sheet to sheet, and the frame is
seen in every gap. It comes apart: doors under the stores, an apron on two hooks under the shelf, a narrow door left of the mouth. The mouth is
another matter: 40 mm plate, bolted on through the sheet, for it is what gets hot. The grinder's cheeks are two plates standing in the deck with a
cover between them, and what is dragged into the mouth drags along wear plates that are changed.

What is fixed, for the game puts things there (mill/mill_map.gd, mill/mill_view.gd, halls/mill_hall.gd, halls/hall.gd):
Give    at (-19.9, 0, 36) yaw 90. Its screen's text (1.52, 1.47, 2.075) leaning back 28; sockets (1.64 and 1.40, 0.60, 2.158); PalmGive (1.52, 1.00, 2.125);
        MakerGive (-1.52, 1.93, 2.023); the four signs (+-2.86 and +-2.14, 0.80, 1.965); what the glasses hold (the same x, 1.22 to 4.37, 1.62),
        0.2 in radius; FABRICATION (0, 6.30, 2.094). The bed a part stands on is at (0, 0.962, 1.50). The shelf's top is at 0.95 and its edge at 2.42.
GiveRing    turns about its y at the bed's middle, no more than 0.70 out, and climbs from 0.02 over the bed to 1.6.
GiveCarriage    goes where the ring goes and does not turn. Its origin is the ring's middle.
Maw     at (-19.9, 0, 28) and (-19.9, 0, 76), yaw 90: so nothing on it may be something that happened once. Sockets (+-2.94, 0.62, 2.94); screen
        (2.94, 1.60, 2.70) leaning back 28; PalmMaw (2.94, 0.98, 2.905); MakerMaw (-2.94, 3.812, 2.400) leaning back 3.8; RECLAIM (0, 6.36, 2.194).
        The Lean's plates begin at z 2.12, so the sill ends at 2.02. The MawRings are at z -0.5 and further in; the skin that keeps droids out at 0.98.
Both are felt as they are drawn: halls/fitted.gd makes the solid out of the mesh.
Lights the game looks for by name: screen, window, strip, seam, heart. Glass is the hall's too.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import boards  # noqa: E402
import fit  # noqa: E402
import landing  # noqa: E402
import maw as old  # noqa: E402
import pages  # noqa: E402
from boards import M8, M10, M12, M16, M20, foot, slots  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from seen import only_seen  # noqa: E402
from parts import FACE, loft, moved, pierced, rounded, skin, soften  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "give": (4096, ["Give", "GiveRing", "GiveCarriage"]),
    "maw": (4096, ["Maw"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
STANDS = {
    "Give": [(-19.9, 0, 36, 90)], "Maw": [(-19.9, 0, 28, 90), (-19.9, 0, 76, 90)],
    "GiveRing": [(26, 1.5, 12, 0)], "GiveCarriage": [(28.5, 2.5, 12, 0)],  # out of the way: in the mouth they would be drawn with a shadow that does not climb with them
}
FIXED = ("Give", "Maw")
WIDE, HIGH = 3.36, 7.18  # half width and top of a bay
F = 1.95  # where the printer's sheet is
GAP = 0.003  # half of the gap between two sheets
FRONT = F - 0.026  # the frame behind them
SHELF = 0.95
STORES = (-2.86, -2.14, 2.14, 2.86)
BED = (0.0, 1.50)
RAIL = 0.905  # the ring's rails, how far out their near side is
Q = random.Random(11)


# --- what both are made with -----------------------------------------------------------------------------

def sheet(p, mat, x0, x1, y0, y1, z=F, deep=0.022, bow=0.0025, dents=(), step=0.13, seed=0, where=None, to=None):
    """A sheet folded back all round, that has been leaned on for a hundred years: it is not flat, and says so only when light goes along it.
    `dents`: (x, y, how wide, how deep). `to`: where a point of it goes when it is not cut square. It is shut at the back, so that which side of it is out is never guessed."""
    w, to = where or at(), to or (lambda x, y: (x, y))
    few = dents if len(dents) < 4 else ()  # cut finer round each; where there are many, finer all over
    step = step if len(few) == len(dents) else 0.046
    fine = lambda a, b, at_: sorted({a, a + 0.0010, a + 0.0035, b - 0.0035, b - 0.0010, b, *(a + (b - a) * k / n for n in [max(2, round((b - a) / step))] for k in range(1, n)),  # noqa: E731
                                     *(q for c, r in at_ for q in (c + r * t for t in (-1.0, -0.6, -0.25, 0.1, 0.45, 0.8)) if a + 0.006 < q < b - 0.006)})
    xs, ys = fine(x0, x1, [(d[0], d[2]) for d in few]), fine(y0, y1, [(d[1], d[2]) for d in few])

    def out(x, y):
        rim = min(x - x0, x1 - x, y - y0, y1 - y)
        if rim < 0.0036:
            return -0.0035 if rim < 0.0005 else (-0.0011 if rim < 0.002 else 0.0)
        far = min(1.0, rim / 0.09)
        far = far * far * (3 - 2 * far)
        v = noise.noise(Vector((x * 1.9 + seed, y * 1.9, seed * 0.37))) * bow * far
        for cx, cy, r, d in dents:
            t = math.hypot(x - cx, (y - cy) * 1.15) / r
            if t < 1:
                v -= d * (1 - t * t) ** 2 * min(1.0, rim / 0.02)
        return v
    grid = [[p.bm.verts.new(w @ Vector((*to(x, y), z + out(x, y)))) for x in xs] for y in ys]
    faces = [p.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])) for a, b in zip(grid, grid[1:]) for k in range(len(xs) - 1)]
    rim = [*grid[0], *(r[-1] for r in grid[1:]), *reversed(grid[-1][:-1]), *(r[0] for r in reversed(grid[1:-1]))]
    inv = w.inverted()
    back = [p.bm.verts.new(w @ Vector((q.x, q.y, z - deep))) for q in (inv @ v.co for v in rim)]
    faces += [p.bm.faces.new((rim[k - 1], back[k - 1], back[k], rim[k])) for k in range(len(rim))]
    faces.append(p.bm.faces.new(back[::-1]))
    p._finish(faces, mat, 0, "edge")


def bead(p, a, b, r=0.005, mat="fr_weld", seed=1, gaps=0.0):
    """A weld laid by hand: it wanders, it swells where the hand slowed, and it is laid in lengths."""
    a, b, q = Vector(a), Vector(b), random.Random(seed)
    long, way = (b - a).length, (b - a).normalized()
    side = way.orthogonal().normalized()
    over, t = way.cross(side), 0.0
    while t < long - 0.01:
        n = q.uniform(0.16, 0.34) if long > 0.4 else long
        e = min(long, t + n)
        if long - e < 0.05:
            e = long
        if q.random() >= gaps:
            m = max(2, round((e - t) / 0.055))
            rows = []
            for k in range(m + 1):
                u = t + (e - t) * k / m
                f = r * (0.35 if k in (0, m) else q.uniform(0.82, 1.18))
                c = a + way * u + side * q.uniform(-0.10, 0.10) * r + over * q.uniform(-0.10, 0.10) * r
                rows.append([c + (side * math.cos(j * math.tau / 6) + over * math.sin(j * math.tau / 6)) * f for j in range(6)])
            skin(p, mat, rows)
        t = e


def hinge(p, w, high=0.085, mat="fr_frame"):
    """A lift-off hinge, its pin upright along y at `w`: two barrels, and a leaf to each side on two screws."""
    for t in (-1, 1):
        p.lathe(mat, w @ at(0, t * high * 0.255, 0.004), [(0, -high * 0.245), (0.0075, -high * 0.245), (0.0085, -high * 0.235), (0.0085, high * 0.235), (0.0075, high * 0.245), (0, high * 0.245)], 10)
        p.box(mat, w @ at(t * 0.021, t * high * 0.255, 0.0015), (0.030, high * 0.48, 0.003), 0.0008)
        for y in (-0.25, 0.25):
            head(p, w @ at(t * 0.026, t * high * 0.255 + y * high * 0.5, 0.003, 0, FACE), 0.008, "steel", 0)
    p.lathe("steel", w @ at(0, high * 0.5, 0.004), [(0.0045, 0), (0.0045, 0.004), (0, 0.005)], 8)


def quarter(p, w, turned=0.0, r=0.0135):
    """A quarter-turn: a dished head with a slot for whatever is in the pocket. `turned`: one that was not done up."""
    q = w @ at(0, 0, 0, 0, FACE)
    p.lathe("fr_steel", q, [(r * 1.35, 0), (r * 1.35, 0.0012), (r, 0.0014), (r, 0.0048), (r * 0.86, 0.0062), (0, 0.0066)], 11)
    p.box("shadow", w @ at(0, 0, 0.0064, 0, 0, 90 + turned), (r * 1.5, 0.0026, 0.0012), 0)


def grab_bar(p, w, long, out=0.050, r=0.0085, mat="fr_steel"):
    """A handle: a rod bent twice and bolted through at both ends, upright along y."""
    p.pipe(mat, [w @ Vector(q) for q in ((0, -long / 2, 0), (0, -long / 2, out), (0, long / 2, out), (0, long / 2, 0))], r, 0.022, 10)
    for s in (-1, 1):
        p.lathe(mat, w @ at(0, s * long / 2, 0, 0, FACE), [(r * 2.0, 0), (r * 2.0, 0.003), (r * 1.1, 0.0036)], 12)


def head(p, w, flats=M8, mat="fr_bolt", gone=0.03):
    """As boards.py has it, but the rim of a small one, or of one over a man's reach, is not cut: nobody has ever seen that."""
    if w.translation.y < 2.7 and flats > M10:
        return boards.head(p, w, flats, mat, gone)
    r = flats / 1.732
    if Q.random() < gone:
        return p.lathe("shadow", w, [(flats * 0.33, 0.0004), (0, 0.0004)], 9)
    return p.lathe(mat, w @ at(yaw=Q.uniform(0, 60)), [(r, 0), (r * 0.97, flats * 0.58), (0, flats * 0.58)], 6)


def heads(p, w, spots, flats=M8, gone=0.03, mat="fr_bolt"):
    for x, y in spots:
        head(p, w @ at(x, y, 0, 0, FACE), flats, mat, gone)


def dark(p, x0, x1, y0, y1, z=FRONT, mat="fr_frame"):
    """What is seen of the frame through the gap between two sheets."""
    wall(p, mat, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1))


def closed(p, back=1.302):
    """No starlight comes in round the edges of a bay: the hull's dark, out to its frames. What a crack shows of it, and no more.
    `back`: how far in the front's own sides reach, the printer's unless told. From there to the dark they are carried on, or one looking along the wall sees in behind."""
    for s in (-1, 1):
        a, b = sorted((s * 3.34, s * 3.80))
        wall(p, "fr_frame", [(a, 0, 1.17), (b, 0, 1.17), (b, 7.12, 1.17), (a, 7.12, 1.17)], (0, 0, 1))
        x = s * 3.346
        wall(p, "fr_frame", [(x, 0, 1.17), (x, 0, back + 0.03), (x, HIGH - 0.006, back + 0.03), (x, HIGH - 0.006, 1.17)], (s, 0, 0))
    wall(p, "fr_frame", [(-3.346, HIGH - 0.006, 1.17), (3.346, HIGH - 0.006, 1.17), (3.346, HIGH - 0.006, back + 0.03), (-3.346, HIGH - 0.006, back + 0.03)], (0, 1, 0))
    wall(p, "fr_frame", [(-3.80, 7.10, 1.17), (3.80, 7.10, 1.17), (3.80, 7.98, 1.17), (-3.80, 7.98, 1.17)], (0, 0, 1))


def wall(p, mat, corners, way):
    """One face and no more, looking `way`."""
    f = p.bm.faces.new([p.bm.verts.new(q) for q in corners])
    f.material_index, f.smooth = p._slot(mat), False
    p.inward.append((f, f.calc_center_median() + Vector(way)))


def flat(p, mat, line, x, thick, soft=0.0012, holes=()):
    """A plate on edge, cut to `line` in (z, y), its middle at x."""
    pierced(p, mat, at(x, 0, 0, 90), [(-z, y) for z, y in line], [[(-z, y) for z, y in h] for h in holes], thick, soft)


def disc(cx, cy, r, n=16):
    return [(cx + r * math.cos(k * math.tau / n), cy + r * math.sin(k * math.tau / n)) for k in range(n)]


def beads(p, spots, seed, mat="fr_weld"):
    """Spatter: what flew off and froze where it landed. (x, y, z) is the middle of a lot, then how far it spread in x and z, and how many."""
    q = random.Random(seed)
    for x, y, z, sx, sz, n in spots:
        for _ in range(n):
            r = min(0.0075, 0.0016 + abs(q.gauss(0, 0.0021)))
            p.lathe(mat, at(x + q.gauss(0, sx), y, z + q.gauss(0, sz), q.uniform(0, 90), q.uniform(-8, 8)), [(r, 0), (r * 0.80, r * 0.55), (0, r * 0.80)], 5)


def shelf_mark(p, x, z, name, high, y=SHELF, turn=0.0, lift=0.0012):
    """A mark lying on something level, its foot toward the hall."""
    mark(p, at(x, y, z, 0, -90), name, high, turn, lift)


def draped(p, name, x, z0, z1, on, n=26, m=5, wide=None):
    """The same on something that is not flat: `on(x, z)` is how high it is there. `x`: its middle, `z0` to `z1` from its head to its foot."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, laid = wide or (z1 - z0) * shape, p.bm.faces.layers.int.get("laid") or p.bm.faces.layers.int.new("laid")
    rows = [[p.bm.verts.new((x + wide * (i / n - 0.5), on(x + wide * (i / n - 0.5), z1 + (z0 - z1) * j / m) + 0.0015, z1 + (z0 - z1) * j / m)) for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n):
            f = p.bm.faces.new([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]])
            f.material_index, f.smooth, f[laid] = p._slot("mark"), True, 1
            p.inward.append((f, Vector((0, 1, 0))))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[p.marked].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / m)


# --- the printer ---------------------------------------------------------------------------------------------

M = (0.93, 2.66)  # the mouth inside its frame: half its width, and its top


def behind(p):
    """Its frame, which every gap between two sheets shows, and what shuts the bay to the hull."""
    n = 0.030
    for s in (-1, 1):
        for x, y0, y1 in ((1.865, 0.12, 7.0), (2.500, 0.12, 1.03), (3.345, 0.12, 7.0)):
            dark(p, s * x - n, s * x + n, y0, y1)
        for y in (0.130, 1.025, 4.700, 5.600, 7.000):
            a, b = sorted((s * 1.90, s * 3.36))
            dark(p, a, b, y - n, y + n, FRONT - 0.001)
    for x, y0, y1 in ((-1.239, 0.12, 3.42), (1.197, 0.12, 3.42)):
        dark(p, x - n, x + n, y0, y1, FRONT - 0.002)
    for y, a, b in ((0.130, -1.85, 1.30), (0.947, -1.25, 1.20), (2.169, -1.85, -1.24), (3.400, -1.85, 1.85), (5.610, -1.85, 1.85), (6.990, -1.85, 1.85)):
        dark(p, a, b, y - n, y + n, FRONT - 0.003)
    for s in (-1, 1):  # its sides, going back into the hull, and the angle they are joined to it with
        sheet(p, "fr_sand", 0.004, 0.62, 0.13, 3.40, 0.004, 0.018, 0.003, seed=20 + s, step=0.3, where=at(s * (WIDE - 0.004), 0, F - 0.032, s * 90) @ at(0 if s > 0 else -0.62, 0, 0))
        sheet(p, "fr_sand", 0.004, 0.62, 3.406, 7.0, 0.004, 0.018, 0.003, seed=24 + s, step=0.3, where=at(s * (WIDE - 0.004), 0, F - 0.032, s * 90) @ at(0 if s > 0 else -0.62, 0, 0))
        x = s * 1.865  # where the stores' bay meets the middle: the frame is left bare here, with the bolts that pull the two together
        for y in [0.34 + k * 0.52 for k in range(13)]:
            head(p, at(x, y, FRONT, 0, FACE), M12, "steel", 0.04)
    sheet(p, "fr_sand_low", -WIDE, WIDE, 7.006, HIGH, F + 0.012, 0.10, 0.002, seed=2, step=0.5)
    wall(p, "fr_sand_low", [(-WIDE, HIGH, 1.17), (WIDE, HIGH, 1.17), (WIDE, HIGH, F - 0.08), (-WIDE, HIGH, F - 0.08)], (0, 1, 0))
    # The foot: a channel set back under it, welded to the deck, and brackets that take its weight out in front of it.
    p.box("fr_frame", at(0, 0.062, 1.80), (WIDE * 2 - 0.01, 0.124, 0.26), 0.002)
    bead(p, (-WIDE + 0.02, 0.003, 1.932), (WIDE - 0.02, 0.003, 1.932), 0.0060, seed=4, gaps=0.05)
    for x in (-3.28, -1.865, -0.96, 1.05, 1.965, 3.28):
        p.box("fr_frame", at(x, 0.010, 2.015), (0.150, 0.020, 0.175), 0.0015)
        flat(p, "fr_frame", [(1.925, 0.018), (2.085, 0.018), (2.085, 0.032), (1.945, 0.122), (1.925, 0.122)], x, 0.012)
        for s in (-1, 1):
            foot(p, at(x + s * 0.046, 0.020, 2.040), M16)
            bead(p, (x + s * 0.0075, 0.021, 1.94), (x + s * 0.0075, 0.021, 2.08), 0.0040, seed=round(x * 9) + s)


def shutter(p):
    """The back of the chamber is the way to the tool room: slats that roll up, between two guides, a bar along the foot of them with a pull at each end."""
    n, y0, y1 = 27, 1.045, 2.72
    d = (y1 - y0) / n
    for k in range(n):
        y = y0 + k * d
        prof = ((0.0, 0.000), (0.10, 0.007), (0.42, 0.0125), (0.62, 0.0125), (0.88, 0.006), (0.94, -0.004), (0.94, -0.012), (0.0, -0.012))
        skin(p, "fr_slat", [[Vector((x, y + a * d, 0.742 + b)) for a, b in prof] for x in (-0.905, 0.905)])
    dark(p, -0.97, 0.97, 0.93, 2.74, 0.722)
    p.box("fr_steel", at(0, 1.002, 0.750), (1.80, 0.074, 0.032), 0.003)
    p.box("rubber", at(0, 0.957, 0.750), (1.80, 0.016, 0.022), 0.002)
    for s in (-1, 1):
        p.box("fr_frame", at(s * 0.930, 1.83, 0.752), (0.050, 1.76, 0.070), 0.002)
        p.pipe("fr_steel", [(s * 0.66 + t * 0.06, 1.002, 0.764 + z) for t, z in ((-1, 0), (-1, 0.030), (1, 0.030), (1, 0))], 0.0055, 0.012, 8)


def chamber(p):
    """What it is made in: lined with plate that can be changed, brown with smoke, lit from its far corners, drawn off through the roof of it."""
    for s in (-1, 1):
        for k, (a, b) in enumerate(((0.70, 1.115), (1.121, 1.535), (1.541, 1.946))):  # three to a side, each on four screws
            q = at(s * 0.962, 0, 0, -s * 90)
            u0, u1 = sorted((s * a, s * b))
            sheet(p, "fr_liner", u0, u1, SHELF + 0.004, 2.694, 0, 0.012, 0.0035, step=0.14, seed=30 + k + s * 5, where=q)
            heads(p, q, [(u, v) for u in (u0 + 0.03, u1 - 0.03) for v in (1.06, 1.84, 2.60)], M8)
        for a, b in ((1.10, 1.136), (1.52, 1.556), (1.93, 1.96)):
            wall(p, "fr_frame", [(s * 0.978, 0.94, a), (s * 0.978, 0.94, b), (s * 0.978, 2.72, b), (s * 0.978, 2.72, a)], (-s, 0, 0))
        # A lamp in each far corner: glass in a channel, a cap at each end of it, its lead up the corner and out.
        p.box("fr_frame", at(s * 0.928, 1.95, 0.800), (0.030, 1.18, 0.036), 0.002)
        p.box("strip", at(s * 0.909, 1.95, 0.803), (0.010, 1.10, 0.024), 0.002)
        p.box("fr_steel", at(s * 0.9155, 1.95, 0.803), (0.004, 1.12, 0.052), 0)  # and the channel it is clipped in
        for z in (-0.0235, 0.0235):
            p.box("fr_steel", at(s * 0.9065, 1.95, 0.803 + z), (0.020, 1.12, 0.004), 0)
        for y in (1.375, 2.525):
            p.box("fr_steel", at(s * 0.916, y, 0.802), (0.040, 0.050, 0.046), 0.003)
        p.pipe("fr_chain", [(s * 0.925, 2.54, 0.802), (s * 0.925, 2.705, 0.802)], 0.006, 0, 8)
    # The roof, and the slots the smoke goes out by.
    top = at(0, 2.700, 0, 0, 90)  # its x is x, its y is z
    pierced(p, "fr_liner", top @ at(0, 1.33, 0.006), rounded(1.94, 1.27, 0.004, 1), [[(x + a, y + b) for a, b in rounded(0.026, 0.30, 0.012, 3)] for x in [-0.52 + k * 0.080 for k in range(14)] for y in (-0.21, 0.17)], 0.012, 0.0015)
    wall(p, "fr_frame", [(-0.58, 2.745, 0.94), (0.58, 2.745, 0.94), (0.58, 2.745, 1.68), (-0.58, 2.745, 1.68)], (0, -1, 0))
    heads(p, top, [(x, y) for x in (-0.90, -0.60, 0.60, 0.90) for y in (0.80, 1.33, 1.86)], M8)
    shutter(p)
    # Two rails, bolted down the sides of the mouth: a guide with a rack cut in the edge of it, and grease that has gone black.
    for s in (-1, 1):
        p.box("fr_frame", at(s * 0.948, 1.80, BED[1]), (0.022, 1.68, 0.110), 0.002)
        x = s * (RAIL + 0.017)
        p.box("fr_bright", at(x, 1.80, BED[1] - 0.016), (0.034, 1.66, 0.026), 0.0025)
        n, y0, d = 64, 0.985, 0.0256
        line = [(1.500, y0)] + [(1.500 + z, y0 + (k + t) * d) for k in range(n) for t, z in ((0.12, 0.016), (0.38, 0.026), (0.62, 0.026), (0.88, 0.016))] + [(1.500, y0 + n * d)]
        flat(p, "fr_rack", line, x, 0.026, 0)
        for y in [1.05 + k * 0.215 for k in range(8)]:
            for z in (-0.044, 0.044):
                head(p, at(s * 0.937, y, BED[1] + z, -s * 90) @ at(0, 0, 0, 0, FACE), 0.010, "steel", 0)
        for y in (0.972, 2.632):  # what stops a carriage that has run away
            p.box("fr_frame", at(s * 0.915, y, BED[1]), (0.055, 0.020, 0.090), 0.002)
            p.lathe("rubber", at(s * 0.905, y + (0.010 if y < 1 else -0.010), BED[1], 0, 0 if y < 1 else 180), [(0.013, 0), (0.013, 0.010), (0.010, 0.016), (0, 0.016)], 10)
        q = random.Random(5 + s)
        for _ in range(16):  # grease pushed out to the sides
            y, r = q.uniform(1.0, 2.55), q.uniform(0.004, 0.011)
            p.lathe("fr_grease", at(s * RAIL, y, BED[1] - 0.030 + q.choice((0.0, 0.028)), 0, 0, s * 90), [(r, 0), (r * 0.8, r * 0.4), (0, r * 0.6)], 7)


def mouth(p):
    """The heavy frame round it: 40 mm plate, cut out of one, bolted on through the sheet. The paint has gone where the heat rolls out."""
    x, y = M
    line = [(-1.15, SHELF + 0.002), (-x, SHELF + 0.002), *[(-x + 0.012 * (1 - math.cos(a)), y - 0.012 * (1 - math.sin(a))) for a in (0, 0.5, 1.1, 1.571)],
            *[(x - 0.012 * (1 - math.sin(a)), y - 0.012 * (1 - math.cos(a))) for a in (0, 0.5, 1.1, 1.571)][0:4], (x, SHELF + 0.002), (1.15, SHELF + 0.002), (1.15, 2.98), (-1.15, 2.98)]
    pierced(p, "fr_mouth", at(0, 0, F + 0.0205), line, [], 0.041, 0.0022)
    f = F + 0.041
    heads(p, at(0, 0, f), [(s * 1.095, v) for s in (-1, 1) for v in (1.03, 1.35, 1.67, 1.99, 2.31, 2.63, 2.925)] + [(u, 2.925) for u in (-0.73, -0.365, 0.0, 0.365, 0.73)], M20, 0)
    mark(p, at(-x - 0.109, y + 0.109, f), "burnt1", 0.218, lift=0.0010)
    mark(p, at(x + 0.109, y + 0.109, f), "burnt2", 0.218, lift=0.0010)
    mark(p, at(0.02, y + 0.157, f), "soot2", 0.312)
    mark(p, at(-1.035, 1.51, f), "hot", 0.075)
    for s in (-1, 1):  # going back from it, a sleeve of the same plate, with nothing painted on it any more
        p.box("fr_mouth", at(s * (x + 0.013), 1.805, F - 0.0405), (0.026, 1.705, 0.083), 0.0015)
    p.box("fr_mouth", at(0, y + 0.013, F - 0.0405), (x * 2, 0.026, 0.083), 0.0015)


def shelf(p):
    """12 mm plate with its edge turned down, on two gussets. Every part the hall ever had was drawn out over the middle of it."""
    x, z = 1.15, 2.410
    slot = [(sx * 0.805 + a, -1.385 + b) for sx in (1,) for a, b in rounded(0.090, 0.110, 0.012, 3)]
    pierced(p, "fr_top", at(0, SHELF - 0.006, 0, 0, -90), [(-x, -z), (x, -z), (x, -0.68), (-x, -0.68)], [slot], 0.012, 0.0012)
    p.box("shadow", at(0.805, SHELF - 0.09, 1.385), (0.10, 0.004, 0.12), 0)
    # The bar on its front edge: struck, every day, by whatever was being put down.
    q, dents = random.Random(8), []
    for _ in range(30):
        dents.append((max(-1.08, min(1.08, q.gauss(0, 0.42))), q.choice((0, 0, 0, 1)), q.uniform(0.008, 0.024), q.uniform(0.0010, 0.0050)))
    dents += [(0.31, 0, 0.045, 0.0110), (-0.22, 0, 0.032, 0.0085), (0.58, 1, 0.035, 0.007)]
    p.box("fr_sand_low", at(0, 0.8935, z + 0.004), (x * 2, 0.113, 0.012), 0.002)  # the edge turned down, and behind the bar
    xs = [-1.12 + k * 2.24 / 210 for k in range(211)]
    lo, hi, zb, zf = 0.880, 0.9515, z + 0.010, z + 0.028

    def bar_at(u):
        top = bot = 0.0
        for c, low, r, d in dents:
            t = abs(u - c) / r
            if t < 1:
                b = d * (1 - t ** 1.25)
                top, bot = (top, bot + b) if low else (top + b, bot)
        top += 0.0016 * math.exp(-(u / 0.45) ** 2) + 0.0004 * math.sin(u * 61)  # and worn down in the middle
        top, bot = min(top, 0.015), min(bot, 0.010)
        return [Vector((u, a, b)) for a, b in ((lo, zb), (lo, zf - 0.003 - bot * 0.8), (lo + 0.003 + bot, zf - bot * 0.25), (lo + 0.030, zf), (hi - 0.026 - top, zf + top * 0.12), (hi - 0.0035 - top * 1.1, zf - top * 0.42 + top * 0.12),
                                               (hi - 0.0008 - top * 0.75, zf - 0.0035 - top * 0.7), (hi - top * 0.22, zf - 0.010 - top * 0.6), (hi, zb))]
    p_x = [u for u in xs if u <= -0.86], [u for u in xs if -0.86 <= u <= 0.86], [u for u in xs if u >= 0.86]
    for lot, mat in zip(p_x, ("fr_sand_low", "fr_bright", "fr_sand_low")):
        skin(p, mat, [bar_at(u) for u in lot])
    for s in (-1, 1):
        mark(p, at(s * 0.755, 0.9130, zf), "flake1" if s < 0 else "flake2", 0.055, lift=0.0006)
    heads(p, at(0, 0, zf - 0.0004), [(u, 0.911) for u in (-1.03, -0.36, 0.36, 1.03)], M12, 0)
    shelf_mark(p, 0.0, z - 0.222, "slid", 0.440)
    # Its sides turned down too, and the two gussets under it.
    for s in (-1, 1):
        flat(p, "fr_sand_low", [(F + 0.006, SHELF - 0.012), (z, SHELF - 0.012), (z, 0.838), (F + 0.006, 0.800)], s * (x - 0.005), 0.010)
        gx = s * 0.800
        flat(p, "fr_mouth", [(F + 0.002, SHELF - 0.013), (z - 0.030, SHELF - 0.013), (z - 0.030, 0.880), (F + 0.060, 0.500), (F + 0.002, 0.500)], gx, 0.014, 0.0015,
             [disc(F + 0.125, 0.790, 0.055, 18), disc(F + 0.275, 0.855, 0.028, 14)])
        p.box("fr_mouth", at(gx, 0.700, F + 0.007), (0.105, 0.430, 0.012), 0.0015)
        heads(p, at(gx, 0, F + 0.013), [(a, b) for a in (-0.035, 0.035) for b in (0.520, 0.700, 0.880)], M12, 0)
        for t in (-1, 1):
            bead(p, (gx + t * 0.009, 0.503, F + 0.0145), (gx + t * 0.009, SHELF - 0.016, F + 0.0145), 0.0040, seed=40 + s * 3 + t)
    # The bed: a round of plate let in, turned, scraped after every part and wiped. What was not wiped is round it.
    bed = at(BED[0], 0.0, BED[1])
    p.lathe("shadow", bed, [(0.6135, SHELF + 0.0008), (0.6030, SHELF + 0.0008)], 60)
    p.lathe("fr_steel", bed, [(0.6050, SHELF - 0.004), (0.6050, 0.9595), (0.6035, 0.9610), (0.5700, 0.9610), (0.5690, 0.9602), (0.5660, 0.9602), (0.5650, 0.9610), (0, 0.9610)], 60)
    for k in range(6):
        a = math.radians(k * 60 + 22)
        c = at(0.587 * math.cos(a), 0.9611, BED[1] + 0.587 * math.sin(a))
        p.lathe("shadow", c, [(0.0085, 0), (0, 0.0002)], 12)
        p.lathe("steel", c, [(0.0072, 0.0002), (0.0060, 0.0016), (0, 0.0016)], 8)
    # Gas, along the sill: a strip let in flush, a row of holes, and it comes up from under.
    p.box("fr_steel", at(0, SHELF + 0.0010, 2.052), (1.70, 0.0060, 0.046), 0.0012)
    for k in range(54):
        p.lathe("shadow", at(-0.795 + k * 0.030, SHELF + 0.0043, 2.052), [(0.0046, 0), (0, 0)], 8)
    for u in (-0.832, 0.832):
        head(p, at(u, SHELF + 0.004, 2.052), 0.010, "steel", 0)
    beads(p, [(0.0, SHELF + 0.0002, 2.12, 0.42, 0.022, 70), (-0.72, SHELF, 1.72, 0.07, 0.12, 26), (0.70, SHELF, 1.80, 0.07, 0.09, 24), (0.0, SHELF, 0.86, 0.5, 0.03, 30), (0.3, SHELF + 0.0002, 2.02, 0.25, 0.008, 18)], 4)
    for k, (u, v) in enumerate(((-0.60, 2.10), (0.42, 2.12), (0.74, 1.88))):
        shelf_mark(p, u, v, f"spat{k + 1}", 0.15)
    # Leaned on, always at the same end, by whoever waited.
    shelf_mark(p, 0.93, z - 0.055, "leant", 0.095)
    shelf_mark(p, -0.92, z - 0.10, "hand1", 0.17)


def apron(p):
    """Under the shelf, between the gussets, on two hooks over a bar: lifted off by its hand-holes by whoever goes in to the bed from below."""
    y0, y1, x, z = 0.165, 0.655, 0.735, F + 0.034
    pierced(p, "fr_sand_low", at(0, 0, z - 0.0015), [(-x, y0), (x, y0), (x, y1), (-x, y1)], [moved(rounded(0.125, 0.036, 0.018, 5), s * 0.52, 0.565) for s in (-1, 1)], 0.003, 0.0008)
    for a, b, c, d in ((-x, x, y0, y0), (-x, x, y1, y1), (-x, -x, y0, y1), (x, x, y0, y1)):  # folded back all round
        wide, high = max(b - a, 0.003), max(d - c, 0.003)
        p.box("fr_sand_low", at((a + b) / 2 + (0.0015 if a == b == -x else -0.0015 if a == b else 0), (c + d) / 2 + (0.0015 if c == d == y0 else -0.0015 if c == d else 0), z - 0.014), (wide, high, 0.025), 0.0008)
    for s in (-1, 1):
        for t in (-1, 1):  # the cut edge of a hand-hole is covered, or it takes the skin off
            p.box("rubber", at(s * 0.52, 0.565 + t * 0.0180, z + 0.0005), (0.110, 0.005, 0.009), 0.0015)
        u = s * 0.40
        p.box("fr_steel", at(u, 0.655, z + 0.0025), (0.040, 0.115, 0.005), 0.001)
        p.pipe("fr_steel", [(u, 0.708, z + 0.002), (u, 0.731, z + 0.001), (u, 0.731, z - 0.018), (u, 0.706, z - 0.022)], 0.0085, 0.010, 8)
        heads(p, at(u, 0, z + 0.005), [(0, 0.614), (0, 0.640)], 0.010, 0)
    p.tube("fr_steel", (-0.795, 0.712, z - 0.010), (0.795, 0.712, z - 0.010), 0.0095, 12)
    for k, (u, n) in enumerate(((-0.33, "toe1"), (0.22, "toe2"))):
        mark(p, at(u, 0.245, z), n, 0.085)
    mark(p, at(0.05, y0 + 0.048, z), "mud1", 0.090)
    mark(p, at(-0.52, 0.525, z), "hand2", 0.16)


def stores(p):
    """Four glasses, and under each a door. The sheet round the glasses is one to a side, and each glass is held in it by a flat frame with a black gasket."""
    y0, y1 = 0.135, 1.022
    for n, x in enumerate(STORES):
        s = 1 if x > 0 else -1
        near = abs(x) < 2.5
        a, b = (1.888, 2.4660) if near else (2.5340, 3.352)  # both hang on the post between them
        u0, u1 = sorted((s * a, s * b))
        kicked = [(x + 0.13, 0.27, 0.10, 0.009)] if n == 0 else [(x + 0.09, 0.24, 0.08, 0.006)] if n == 3 else []
        sheet(p, "fr_sand_new" if n == 1 else "fr_sand", u0, u1, y0, y1, F + 0.0145, 0.036, 0.0035, kicked, seed=n)
        out, in_ = (s * b, s * a) if near else (s * a, s * b)  # hinges on the post, and what holds it on the other side
        for y in ((0.25, 0.80) if near else (0.36, 0.91)):
            hinge(p, at(out + (0.003 if out > in_ else -0.003), y, F + 0.0145))
        t = 0.040 if out > in_ else -0.040
        for k, y in enumerate((y0 + 0.05, y1 - 0.05)):
            quarter(p, at(in_ + t, y, F + 0.0145), 0 if (n, k) != (3, 0) else 52)
        mark(p, at((u0 + u1) / 2, y0 + 0.052, F + 0.0145), ("mud1", "mud2", "mud3", "mud2")[n], 0.0735 if near else 0.100)
        mark(p, at(in_ + t * 1.7, y1 - 0.07, F + 0.0145), "hand1", 0.15)
    for s in (-1, 1):
        p.box("fr_sand_low", at(s * 2.500, (y0 + y1) / 2, F - 0.0055), (0.060, y1 - y0, 0.040), 0.002)
        u0, u1 = sorted((s * 1.888, s * 3.352))
        holes = [moved(rounded(0.464, 3.384, 0.004, 1), x, 2.86) for x in STORES if x * s > 0]
        pierced(p, "fr_sand", at(0, 0, F - 0.011), [(u0, 1.028), (u1, 1.028), (u1, 4.697), (u0, 4.697)], holes, 0.022, 0.0022)
        heads(p, at(0, 0, F), [(u, y) for u in (u0 + 0.018, u1 - 0.018) for y in [1.048 + k * 0.4528 for k in range(9)]] + [((u0 + u1) / 2, y) for y in (1.048, 4.677)], M8, 0.05)
        sheet(p, "fr_sand", u0, u1, 4.703, 5.597, F, bow=0.004, seed=8 + s, step=0.3)
        heads(p, at(0, 0, F), [(u0 + 0.018 + (u1 - u0 - 0.036) * k / 3, y) for k in range(4) for y in (4.722, 5.578)], M8, 0.05)
        sheet(p, "fr_sand", u0, u1, 5.603, 6.997, F, bow=0.003, seed=12 + s, step=0.4)
        heads(p, at(0, 0, F), [(u0 + 0.018 + (u1 - u0 - 0.036) * k / 3, y) for k in range(4) for y in (5.622, 6.978)] + [(u, 6.30) for u in (u0 + 0.018, u1 - 0.018)], M8, 0.05)
        for k in (-1, 1):  # what the warm air goes out by
            slots(p, at((u0 + u1) / 2 + k * 0.30, 6.34, F + 0.0012), 0.50, 0.86, 14, "fr_sand", near=False)
    for n, x in enumerate(STORES):
        c, s = at(x, 2.86, 0), 1 if x > 0 else -1
        pierced(p, "fr_sand_low", c @ at(0, 0, F + 0.0062), rounded(0.580, 3.500, 0.006, 2), [rounded(0.452, 3.372, 0.004, 2)], 0.012, 0.0015)
        pierced(p, "rubber", c @ at(0, 0, F - 0.010), rounded(0.462, 3.382, 0.004, 2), [rounded(0.432, 3.352, 0.004, 2)], 0.034, 0.002)
        heads(p, c @ at(0, 0, F + 0.0122), [(t * 0.2570, y) for t in (-1, 1) for y in [-1.70 + k * 0.425 for k in range(9)]] + [(0, t * 1.718) for t in (-1, 1)], M10, 0.02)
        p.box("glass", c @ at(0, 0, 1.900), (0.448, 3.368, 0.018), 0)
        for t in (-1, 1):  # the well it stands in: sheet, and a lamp up the far side of it, where whoever stands at the mouth sees it
            a, b, c_ = x + t * 0.226, 2.86 + t * 1.684, ((-0.226, 1.298), (0.226, 1.298), (0.226, 1.93), (-0.226, 1.93))
            wall(p, "fr_liner", [(a, y, z) for y, z in ((1.176, 1.298), (4.544, 1.298), (4.544, 1.93), (1.176, 1.93))], (-t, 0, 0))
            wall(p, "fr_liner", [(x + u, b, z) for u, z in c_], (0, -t, 0))
        dark(p, x - 0.226, x + 0.226, 1.176, 4.544, 1.298, "fr_liner")
        p.box("fr_steel", at(x + s * 0.2140, 2.86, 1.405), (0.020, 3.12, 0.048), 0.002)
        p.box("window", at(x + s * 0.2010, 2.86, 1.405), (0.006, 3.00, 0.030), 0)
        mark(p, at(x + s * 0.330, 2.720, F) @ at(0, 0, 0, 0, 0, 90), "level", 0.060)
        mark(p, at(x + 0.10 * s, 1.022 - 0.115, F + 0.0145), f"ran{n % 4 + 1}", 0.22)
        if n == 3:  # cracked once, and never changed: a flat bar across it, on two bolts of its own
            p.box("fr_steel", c @ at(0, -0.72, F + 0.0155, 0, 0, 3), (0.64, 0.044, 0.006), 0.001)
            heads(p, c @ at(0, -0.72, F + 0.0185, 0, 0, 3), [(-0.300, 0), (0.300, 0)], M12, 0)


def middle(p):
    """What is round the mouth: the narrow door on its left, the desk on its right, sheet between and above."""
    # Below the shelf.
    for a, b in ((-1.236, -0.866), (0.866, 1.192)):
        sheet(p, "fr_sand", a, b, 0.135, 0.944, F, bow=0.003, seed=3)
        heads(p, at(0, 0, F), [(u, y) for u in (a + 0.018, b - 0.018) for y in (0.16, 0.54, 0.92)], M8, 0.05)
    dark(p, -0.88, 0.88, 0.12, 0.96, F - 0.018)  # between the gussets it is open, but for the apron
    # Beside the mouth and over it. The frame stands on this.
    sheet_line = [(-1.236, 0.951), (1.194, 0.951), (1.194, 3.397), (-1.236, 3.397)]
    pierced(p, "fr_sand", at(0, 0, F - 0.011), sheet_line, [[(-0.99, 0.955), (0.99, 0.955), (0.99, 2.73), (-0.99, 2.73)]], 0.022, 0.0022)
    heads(p, at(0, 0, F), [(u, y) for u in (-1.217, 1.175) for y in (1.0, 1.40, 1.80, 2.20, 2.60, 3.0, 3.378)] + [(u, 3.378) for u in (-0.60, 0.0, 0.60)], M8, 0.05)
    sheet(p, "fr_sand", -1.842, -1.242, 2.172, 3.397, F, bow=0.003, seed=5)
    heads(p, at(0, 0, F), [(u, y) for u in (-1.824, -1.260) for y in (2.19, 2.58, 2.98, 3.378)], M8, 0.05)
    sheet(p, "fr_sand", 1.200, 1.842, 1.905, 3.397, F, bow=0.003, seed=6)
    heads(p, at(0, 0, F), [(u, y) for u in (1.218, 1.824) for y in (1.93, 2.41, 2.90, 3.378)], M8, 0.05)
    mark(p, at(1.545, 2.80, F), "fb3", 0.185)
    mark(p, at(-1.545, 2.80, F), "hundreds", 0.62, 1.2)
    # The narrow door. It is opened more than all the others: three hinges, and round its handle no paint.
    x0, x1, y0, y1, z = -1.800, -1.262, 0.160, 2.150, 2.020
    sheet(p, "fr_sand_low", -1.842, -1.242, 0.135, 2.166, F, bow=0.0, seed=7, step=0.5)
    sheet(p, "fr_sand", x0, x1, y0, y1, z, 0.066, 0.004, [(-1.42, 0.42, 0.11, 0.009), (-1.62, 0.30, 0.08, 0.006)], seed=9)
    for y in (0.42, 1.15, 1.88):
        hinge(p, at(x0 - 0.004, y, z - 0.012, -90) @ at(0.0, 0, 0), 0.110)
    grab_bar(p, at(x1 - 0.060, 1.215, z), 0.190)
    mark(p, at(x1 - 0.075, 1.200, z), "grip1", 0.330, 4)
    mark(p, at(x1 - 0.150, 1.060, z), "hand2", 0.240)
    for y in (0.62, 1.76):
        quarter(p, at(x1 - 0.036, y, z), Q.uniform(-6, 6), 0.0155)
    slots(p, at(-1.531, 0.72, z + 0.0008), 0.34, 0.24, 6, "fr_sand")
    mark(p, at(-1.531, y0 + 0.055, z), "mud3", 0.062)
    # Over the lintel: a lamp in a folded housing, looking down on the shelf.
    p.slab("fr_sand_low", at(0, 0, 0, 90), [(-F, 3.075), (-2.045, 3.075), (-2.045, 3.083), (-2.095, 3.083), (-2.095, 3.075), (-2.120, 3.075), (-2.120, 3.108), (-F, 3.172)], 1.50, 0.0012)
    p.box("window", at(0, 3.0795, 2.070), (1.30, 0.007, 0.044), 0)
    for s in (-1, 1):
        p.box("fr_steel", at(s * 0.705, 3.077, 2.070), (0.09, 0.010, 0.050), 0.001)
        p.box("fr_sand_low", at(s * 0.60, 3.186, F + 0.002), (0.12, 0.050, 0.004), 0.001)
        heads(p, at(s * 0.60, 0, F + 0.004), [(-0.035, 3.190), (0.035, 3.190)], M8, 0)
    p.pipe("fr_chain", [(0.755, 3.120, F + 0.030), (0.860, 3.120, F + 0.030), (0.920, 3.120, F - 0.02)], 0.007, 0.03, 8)
    mark(p, at(-0.03, 3.194, F), "soot1", 0.405)


def catch(p, x, y):
    """An over-centre catch across the seam at `y`: its plate and its hook on the sheets, and the lever that was thrown down."""
    p.box("fr_steel", at(x, y - 0.034, F + 0.002), (0.046, 0.052, 0.004), 0)
    p.box("fr_steel", at(x, y + 0.026, F + 0.004), (0.034, 0.022, 0.008), 0)
    p.box("fr_bolt", at(x, y - 0.012, F + 0.013, 0, 3), (0.024, 0.098, 0.010), 0)


def feed(p):
    """Over that, the lines from the four stores come in from each side and go down into the mouth: this is where the metal goes. It is left open."""
    x, y0, y1 = 1.50, 3.80, 4.90
    pierced(p, "fr_sand", at(0, 0, F - 0.011), [(-1.842, 3.403), (1.842, 3.403), (1.842, 5.597), (-1.842, 5.597)], [[(-x, y0), (x, y0), (x, y1), (-x, y1)]], 0.022, 0.0022)
    heads(p, at(0, 0, F), [(-1.824 + 3.648 * k / 8, y) for k in range(9) for y in (3.422, 5.578)] + [(s * 1.824, y) for s in (-1, 1) for y in (3.95, 4.50, 5.04)], M8, 0.05)
    for x_ in (-1.62, -1.08, -0.46, 0.14, 0.83, 1.62):
        catch(p, x_, 5.600)
    for x_ in (-1.60, 1.60):
        catch(p, x_, 3.400)
    # Angle round the opening, and the box behind it.
    for a, b, c, d in ((-x, x, y0 - 0.02, y0 + 0.02), (-x, x, y1 - 0.02, y1 + 0.02), (-x - 0.02, -x + 0.02, y0 + 0.021, y1 - 0.021), (x - 0.02, x + 0.02, y0 + 0.021, y1 - 0.021)):
        p.box("fr_frame", at((a + b) / 2, (c + d) / 2, F + 0.004), (b - a, d - c, 0.008), 0.001)
    heads(p, at(0, 0, F + 0.008), [(-1.40 + 0.40 * k, y) for k in range(8) for y in (y0, y1)] + [(s * x, y) for s in (-1, 1) for y in (4.07, 4.35, 4.63)], M10, 0.03)
    dark(p, -1.52, 1.52, 3.776, 4.924, 1.618, "fr_liner")
    for s in (-1, 1):
        wall(p, "fr_liner", [(s * 1.52, 3.776, 1.618), (s * 1.52, 4.924, 1.618), (s * 1.52, 4.924, 1.93), (s * 1.52, 3.776, 1.93)], (-s, 0, 0))
        wall(p, "fr_liner", [(u, 4.35 + s * 0.574, z) for u, z in ((-1.52, 1.618), (1.52, 1.618), (1.52, 1.93), (-1.52, 1.93))], (0, -s, 0))
    lines = ((-1, 4.66, 0.058, "fr_heat", -0.60), (-1, 4.28, 0.044, "copper", -0.22), (1, 4.62, 0.040, "fr_heat", 0.26), (1, 4.22, 0.052, "bronze", 0.66))
    for k, (s, y, r, mat, u) in enumerate(lines):
        z = 1.775 + (0.018 if k % 2 else -0.010)
        p.pipe(mat, [(s * 1.530, y, z), (s * 1.0 if abs(u) < 0.5 else s * 1.2, y, z), (u, y, z), (u, 4.05, z), (u, 3.768, z)], r, 0.14, 18)
        for c, way in (((s * 1.512, y, z), (s, 0, 0)), ((u, 3.788, z), (0, -1, 0))):  # where it comes through the box
            w = aim(Vector(c) - Vector(way), Vector(c) + Vector(way))
            p.lathe("fr_steel", w, [(r - 0.001, -0.030), (r + 0.012, -0.026), (r + 0.012, -0.006), (r + 0.040, -0.006), (r + 0.040, 0.004), (r - 0.001, 0.004)], 13)
            for j in range(4):
                a = math.radians(j * 90 + 45)
                head(p, w @ at((r + 0.026) * math.cos(a), -0.006, (r + 0.026) * math.sin(a), 0, 180), M8, "steel", 0)
        w = aim((u, 3.93, z), (u, 3.95, z))  # an isolating valve in each, with a lever to be seen from the floor
        p.lathe("fr_steel", w, [(r, -0.055), (r + 0.016, -0.050), (r + 0.020, 0), (r + 0.016, 0.050), (r, 0.055)], 18)
        p.lathe("fr_steel", at(u, 3.94, z + r + 0.012, 0, FACE), [(0.012, 0), (0.012, 0.022), (0, 0.024)], 10)
        p.box("tag_red", at(u + (0.0 if k != 2 else 0.050), 3.94 + (0.050 if k != 2 else 0.0), z + r + 0.030, 0, 0, 0 if k != 2 else 90), (0.018, 0.120, 0.005), 0.0015)
        c = Vector((s * 1.30, y, z))
        p.box("fr_frame", at(c.x, y - r - 0.020, 1.70), (0.034, 0.030, 0.19), 0.002)  # a saddle off the back
        p.lathe("fr_steel", aim(c, c + Vector((0.01, 0, 0))), [(r - 0.001, -0.014), (r + 0.004, -0.014), (r + 0.004, 0.014), (r - 0.001, 0.014)], 18)
    # The box all four are vented to: three lengths of duct, flange to flange, and the name of the place painted on the middle one.
    y0, y1 = 5.625, 6.975
    for u0, u1, n in ((-1.842, -1.306, 0), (-1.294, 1.294, 1), (1.306, 1.842, 2)):
        sheet(p, "fr_sand", u0, u1, y0, y1, 2.090, 0.150, 0.004 if n != 1 else 0.003, seed=60 + n, step=0.25)
    for s in (-1, 1):
        for t in (-1, 1):
            c = s * 1.300 + t * 0.0045
            p.box("fr_sand_low", at(c, 6.30, 2.030), (0.008, 1.420, 0.200), 0.001)
        for y in [5.68 + k * 0.31 for k in range(5)]:
            for t in (-1, 1):
                p.lathe("steel", at(s * 1.300 + t * 0.0085, y, 2.112, 0, 0, -t * 90), [(0.0095, 0), (0.0095, 0.008), (0, 0.0085)], 6)
    p.box("fr_sand_low", at(0, 5.612, 2.015), (3.70, 0.020, 0.130), 0.0015)
    p.box("fr_sand_low", at(0, 6.988, 2.015), (3.70, 0.020, 0.130), 0.0015)


def desk(p):
    """Where it is asked. The same folded sheet, on its own foot; the screen, the cover and the box of sockets are as they were."""
    line = [(1.895, 0.125), (2.020, 0.125), (2.020, 0.215), (2.120, 0.300), (2.120, 1.200), (1.920, 1.800), (1.905, 1.898), (1.895, 1.898)]
    flat(p, "fr_sand_low", line, 1.52, 0.636, 0.0028)
    p.box("fr_frame", at(1.52, 0.063, 1.975), (0.60, 0.126, 0.080), 0.002)
    bead(p, (1.23, 0.003, 2.017), (1.81, 0.003, 2.017), 0.005, seed=17)
    old.screen(p, 1.52, 1.47, 2.075, 0.46, 0.36)
    old.front(p, 1.52, 0.335, 1.160, 2.12, 0.284)
    old.push(p, 1.52, 1.00, 2.125)
    old.socket_well(p, 1.52, 0.60, 2.12, 0.54)
    mark(p, at(1.40, 1.095, 2.125), "hand1", 0.17)
    mark(p, at(1.52, 0.262, 2.075, 0, 49.6), "toe3", 0.060)


def give():
    p = Raw("Give")
    p.coat = {"hull": "fr_sand_low", "iron": "fr_frame"}
    for draw in (closed, behind, chamber, mouth, shelf, apron, stores, middle, feed, desk):
        draw(p)
        print(draw.__name__, sum(len(f.verts) - 2 for f in p.bm.faces), "so far", flush=True)
    return p.done()


def give_ring():
    """What a part is drawn out of: a carrier that is held up by magnets and turned by them, and in it, on six stand-offs, a ring of fired clay with the
    slit the light comes out of. The game turns it about y and lifts it as the part grows. One stand-off came off something else."""
    p = Raw("GiveRing")
    p.lathe("fr_steel", at(), [(0.660, -0.004), (0.692, -0.004), (0.697, 0.002), (0.697, 0.044), (0.692, 0.050), (0.660, 0.050), (0.656, 0.044), (0.656, 0.002), (0.660, -0.004)], 60)
    p.lathe("fr_ceramic", at(), [(0.594, -0.010), (0.622, -0.010), (0.626, -0.004), (0.626, 0.030), (0.620, 0.036), (0.600, 0.036), (0.594, 0.030), (0.594, 0.012), (0.600, 0.009), (0.600, 0.003), (0.594, 0.000), (0.594, -0.010)], 60)
    p.lathe("seam", at(), [(0.5985, 0.003), (0.5985, 0.009)], 60)
    for k in range(6):
        w = at(0, 0, 0, k * 60)
        if k == 4:
            p.box("bronze", w @ at(0.641, 0.064, 0), (0.092, 0.016, 0.030), 0.002)
            p.lathe("bronze", w @ at(0.676, 0.050, 0), [(0.013, 0), (0.013, 0.012), (0, 0.012)], 12)
            p.lathe("bronze", w @ at(0.610, 0.036, 0), [(0.011, 0), (0.011, 0.024), (0, 0.024)], 12)
            head(p, w @ at(0.676, 0.072, 0), M10, "steel", 0)
            head(p, w @ at(0.610, 0.072, 0), M8, "steel", 0)
            continue
        p.box("fr_frame", w @ at(0.641, 0.0555, 0), (0.092, 0.011, 0.046), 0.0015)
        p.lathe("fr_ceramic", w @ at(0.612, 0.036, 0), [(0.012, 0), (0.012, 0.014), (0, 0.014)], 12)
        for z in (-0.013, 0.013):
            head(p, w @ at(0.677, 0.061, z), 0.010, "steel", 0)
        head(p, w @ at(0.612, 0.061, 0), M8, "steel", 0)
    for k in range(24):  # what is wound on it, that the shoes on the rails hold it by
        if k % 4 == 0:
            continue
        w = at(0, 0, 0, k * 15)
        p.box("copper", w @ at(0.679, 0.0535, 0), (0.026, 0.012, 0.115), 0.0025)
    p.pipe("fr_chain", [at(0, 0, 0, a) @ Vector((0.640, 0.043, 0)) for a in range(8, 353, 20)], 0.0045, 0.02, 5)
    return p.done()


CHAIN = 1.62  # how much of it hangs


def give_carriage():
    """What lifts the ring. A carriage on each rail, driven up a rack, with a magnet's shoe over and under the ring's rim; and the chain its leads lie in,
    which goes down through a slot in the shelf and folds in the room under the bed. In the mouth there is no height for it to fold."""
    p = Raw("GiveCarriage")
    for s in (-1, 1):
        plate_ = at(s * 0.880, 0.105, 0.0, -s * 90)  # +z of it is toward the ring
        p.box("fr_sand_low", plate_ @ at(0, 0, 0.004), (0.150, 0.220, 0.014), 0.0015)
        heads(p, plate_ @ at(0, 0, 0.011), [(a, b) for a in (-0.055, 0.055) for b in (-0.092, 0.0, 0.092)], M8, 0)
        for y in (0.030, 0.180):  # what runs on the rail, wrapped round it, with a wiper at each end
            for z in (-0.042, ):
                p.box("fr_steel", at(s * 0.905, y, z + 0.004), (0.030, 0.052, 0.022), 0.002)
            for t in (-1, 1):
                p.box("rubber", at(s * 0.905, y + t * 0.029, -0.034), (0.028, 0.006, 0.024), 0.001)
        # The motor, and the pinion in the rack.
        m = at(s * 0.845, 0.105, 0.062, 0, FACE)
        p.lathe("fr_frame", m, [(0, -0.030), (0.034, -0.030), (0.034, 0.010), (0.030, 0.014), (0.030, 0.062), (0.026, 0.070), (0, 0.070)], 11)
        for k in range(7):
            p.lathe("fr_frame", m @ at(0, 0.020 + k * 0.006, 0), [(0.030, -0.0012), (0.0335, -0.0012), (0.0335, 0.0012), (0.030, 0.0012)], 11)
        teeth = [((0.0245 if j % 4 in (1, 2) else 0.0190) * math.cos(a), (0.0245 if j % 4 in (1, 2) else 0.0190) * math.sin(a)) for j in range(56) for a in [j * math.tau / 56]]
        pierced(p, "fr_rack", at(s * 0.920, 0.105, 0.052, 90), teeth, [], 0.022, 0)
        p.lathe("fr_steel", at(s * 0.880, 0.105, 0.052, 0, 0, 90), [(0.009, -0.05), (0.009, 0.05)], 10)
        # The magnet: a C of plates, wound on its back, open toward the ring.
        c = [(0.862, -0.050), (0.862, 0.112), (0.712, 0.112), (0.712, 0.086), (0.790, 0.086), (0.790, -0.024), (0.712, -0.024), (0.712, -0.050)]
        for k in range(5):
            pierced(p, "fr_mouth" if k % 2 else "fr_frame", at(0, 0, -0.024 + k * 0.012), [(s * a, b) for a, b in (c if s > 0 else c[::-1])], [], 0.0112, 0.0008)
        for k in range(8):  # seen from in front and from under
            y = -0.010 + k * 0.0115
            loft(p, "copper", at(s * 0.826, y, 0, 0, FACE), [(0.092, 0.086, 0.016, -0.0052), (0.096, 0.090, 0.018, 0), (0.092, 0.086, 0.016, 0.0052)], n=1)
        p.box("fr_steel", at(s * 0.862, -0.032, 0), (0.030, 0.012, 0.080), 0.0015)
        p.box("fr_steel", at(s * 0.862, 0.096, 0), (0.030, 0.012, 0.080), 0.0015)
        p.pipe("fr_chain", [(s * 0.845, 0.105, 0.130), (s * 0.845, 0.105, 0.165), (s * 0.845, 0.225, 0.150), (s * 0.845, 0.235, -0.02), (s * 0.870, 0.215, -0.072)], 0.0060, 0.03, 8)
        p.box("fr_frame", at(s * 0.862, 0.190, -0.072), (0.050, 0.060, 0.040), 0.002)
    # Between the two, over the ring, one lead, so that both know how high the other is.
    p.pipe("fr_steel", [(-0.845, 0.215, -0.092), (-0.845, 0.250, -0.120), (-0.60, 0.250, -0.560), (0.0, 0.250, -0.720), (0.60, 0.250, -0.560), (0.845, 0.250, -0.120), (0.845, 0.215, -0.092)], 0.0085, 0.20, 10)
    # The chain.
    x, z, d = 0.805, -0.115, 0.036
    p.box("fr_steel", at(x + 0.030, 0.150, z + 0.004), (0.090, 0.050, 0.004), 0.001)
    for k in range(round(CHAIN / d)):
        y = 0.150 - (k + 0.5) * d
        for t in (-1, 1):
            p.box("fr_chain", at(x + t * (0.0265 if k % 2 else 0.0235), y, z), (0.0045, d * 1.16, 0.034), 0.0012)
        p.box("fr_chain", at(x, y, z + 0.0150), (0.046, d * 0.52, 0.0035), 0.0008)
        p.box("fr_chain", at(x, y, z - 0.0150), (0.046, d * 0.52, 0.0035), 0.0008)
    for t, r, mat in ((-0.013, 0.0060, "fr_chain"), (0.0, 0.0050, "copper"), (0.012, 0.0065, "rubber")):
        p.pipe(mat, [(x + t, 0.185, z + 0.010), (x + t, 0.120, z), (x + t, 0.150 - CHAIN, z)], r, 0.02, 6)
    return p.done()


# --- the grinder ---------------------------------------------------------------------------------------------

SLOPE = ((2.90, 0.0), (2.90, 1.18), (2.45, 2.03), (2.30, 4.30), (1.95, 4.90))  # a cheek's cover from the side, (z, y): the game puts a screen and plates on it
CHEEK, WEBS = 2.94, (2.5575, 3.3225)  # the middle of a cheek, and of the two plates it is built between
STAND = 0.045  # how far those stand proud of the cover


def gate(half, low, high, cut, foot_=0.18, r=0.012):
    """The ship's own opening: upright sides, the top corners cut well back, the bottom ones only a little."""
    return soften([(half - foot_, low), (half, low + foot_), (half, high - cut), (half - cut, high),
                   (-half + cut, high), (-half, high - cut), (-half, low + foot_), (-half + foot_, low)], r, 2)


def dinted(seed, x0, x1, y0, y1, n, near=None, wide=(0.03, 0.10), deep=(0.002, 0.011)):
    """Where a plate was hit: more of them toward `near`, the edge that everything met first."""
    q, out = random.Random(seed), []
    for _ in range(n):
        x = q.uniform(x0, x1) if near is None else near + (x0 + x1 - 2 * near) * min(0.97, abs(q.gauss(0, 0.45)))
        out.append((x, q.uniform(y0 + 0.05, y1 - 0.05), q.uniform(*wide), q.uniform(*deep)))
    return out


def wear(p, s, y0, y1, a, b, x, seed, mat="fr_plate", front_=None, haul=None, hit=6):
    """A wear plate on what faces the mouth, `x` out from its middle: 20 mm, from z `a` to z `b`, on bolts let in below its face so that nothing takes
    their heads off. `front_`: how far out it goes at a height, if its near edge is not upright."""
    # `haul`: what was dragged past it, if anything was: which mark, how high its middle is, how high it is, and how far in from the near edge it begins.
    w = at(s * x, 0, 0, -s * 90)  # its x is z on the right side of the mouth, and less z on the left
    edge = lambda y: front_(y) if front_ else b  # noqa: E731
    to = lambda u, y: (s * (a + (edge(y) - a) * (s * u - a) / (b - a)), y)  # noqa: E731
    u0, u1 = sorted((s * a, s * b))
    sheet(p, mat, u0, u1, y0, y1, 0.020, 0.020, 0.002, dinted(seed, u0, u1, y0, y1, hit, s * b), 0.17, seed, w, to)
    for y in (y0 + 0.07, y1 - 0.07):
        for t in ((0.10, 0.90) if b - a < 0.6 else (0.08, 0.50, 0.92)):
            u, v = to(s * (a + (b - a) * t), y)
            p.lathe("shadow", w @ at(u, v, 0.0206, 0, FACE), [(0.0175, 0), (0, 0)], 11)
            p.lathe("fr_steel", w @ at(u, v, 0.0206, Q.uniform(0, 60), FACE), [(0.0125, 0), (0.0110, 0.0030), (0.0060, 0.0030), (0.0060, 0.0006), (0, 0.0006)], 6)
    if haul:
        k, y, high, late = haul
        mark(p, w @ at(s * (edge(y + (high / 2 if front_ else 0)) - 0.004 - late - high * 0.893), y, 0.020), f"haul{k}", high, 180 if s > 0 else 0)


def cheek(p, s):
    """The thick of the hull to one side of the mouth: two 25 mm plates that stand in the deck, welded to it, a cover of folded sheet between them, and
    on the side things are dragged past, plates that are there to be worn out. Its slope is where the ship is read."""
    c = s * CHEEK
    q = [(z + STAND * a, y + STAND * b) for (z, y), a, b in zip(SLOPE, (1, 1, 0.95, 0.9, 0.7), (0, 0.24, 0.24, 0.30, 0.40))]
    for k, x in enumerate(WEBS):
        flat(p, "fr_heat", soften([(1.98, 0.0), *q, (1.98, 4.93)], [0, 0, 0.030, 0.030, 0.030, 0.012, 0]), s * x, 0.025, 0.0022)
    half = (WEBS[1] - WEBS[0]) / 2 - 0.0125 - 0.002
    for k, ((z0, y0), (z1, y1)) in enumerate(zip(SLOPE, SLOPE[1:])):
        y0 = 0.262 if k == 0 else y0
        long, lean = math.hypot(z1 - z0, y1 - y0), math.degrees(math.atan2(z0 - z1, y1 - y0))
        w = at(c, (y0 + y1) / 2, (z0 + z1) / 2, 0, -lean)
        sheet(p, "fr_heat", -half, half, -long / 2 + 0.003, long / 2 - 0.003, 0.0, 0.022, 0.0035 if k in (2, 3) else 0.001, seed=70 + k + s, where=w, step=0.2)
        if k:
            n = max(2, round(long / 0.42))
            heads(p, w, [(t * (half - 0.017), -long / 2 + 0.035 + (long - 0.07) * j / n) for t in (-1, 1) for j in range(n + 1)], M8, 0.05)
    # Its foot, and the weld round it.
    p.box("fr_frame", at(c, 0.130, 2.25), (0.880, 0.260, 1.460), 0.003)
    bead(p, (c - 0.44, 0.004, 2.983), (c + 0.44, 0.004, 2.983), 0.007, seed=80 + s)
    bead(p, (c - s * 0.443, 0.004, 2.03), (c - s * 0.443, 0.004, 2.98), 0.007, seed=82 + s)
    old.front(p, c, 0.285, 1.105, 2.90, 0.345)
    old.socket_well(p, c, 0.62, 2.90, 0.40, 0.26)
    # The plates, three up the side of it and four up the first frame.
    lean = lambda y: 2.900 if y < 1.18 else 2.900 - (y - 1.18) * 0.45 / 0.85 if y < 2.03 else 2.45 - (y - 2.03) * 0.15 / 2.27  # noqa: E731
    x = WEBS[0] - 0.0125
    n = 3 if s > 0 else 0
    wear(p, s, 0.275, 1.150, 2.035, 2.895, x, 90 + n, haul=(3, 0.72, 0.485, -0.004) if s > 0 else (1, 0.62, 0.485, -0.004), hit=11)
    wear(p, s, 1.160, 2.000, 2.035, 2.895, x, 91 + n, mat="fr_plate_new" if s < 0 else "fr_plate", front_=lean, hit=8)
    wear(p, s, 2.010, 2.900, 2.035, 2.440, x, 92 + n, front_=lean, hit=4)
    dragged = ((4, 0.74, 0.27, -0.004), None, None, None) if s > 0 else (None, (5, 1.44, 0.27, -0.004), None, None)  # low down, most of it
    for k, (a, b) in enumerate(((0.36, 1.20), (1.21, 2.05), (2.06, 2.90), (2.91, 3.75))):
        wear(p, s, a, b, 1.490, 1.985, 2.520, 100 + k + n, mat="fr_plate_new" if (s, k) == (1, 1) else "fr_plate", haul=dragged[k], hit=(9, 6, 3, 2)[k])
    # Higher up, one on its face, for what swings; and over that the cover its air goes in by, which the maker's plate is on.
    w = at(c, 3.165, 2.375, 0, -3.8)
    f = w @ at(0, -0.525, 0.0)
    sheet(p, "fr_plate_new" if s > 0 else "fr_plate", -0.330, 0.330, -0.530, 0.530, 0.020, 0.024, 0.002, dinted(110 + s, -0.33, 0.33, -0.53, 0.53, 6), 0.2, 9 + s, f)
    heads(p, f @ at(0, 0, 0.020), [(a, b) for a in (-0.275, 0.275) for b in (-0.46, 0.0, 0.46)], M16, 0)
    v = at(c, 3.812, 2.398, 0, -3.8)
    sheet(p, "fr_heat", -0.335, 0.335, -0.560, 0.430, 0.0, 0.070, 0.002, seed=9 + s, where=v, step=0.25)
    slots(p, v @ at(0, -0.330, 0.0010), 0.50, 0.34, 7, "fr_heat")
    for a in (-0.302, 0.302):
        for b in (-0.527, 0.397):
            quarter(p, v @ at(a, b, 0), Q.uniform(-8, 8))
    mark(p, v @ at(0.06, -0.545 + 0.03, 0), "ran2", 0.10)
    # What it was lowered in by, and will be lifted out by: a lug welded to each plate. The left cover is lifted off by two handles.
    for x in WEBS:
        flat(p, "fr_heat", [(2.44, 2.20), (2.500, 2.20), (2.575, 2.275), (2.575, 2.375), (2.490, 2.47), (2.44, 2.47)], s * x, 0.028, 0.002, [disc(2.528, 2.325, 0.021, 14)])
        for t in (-1, 1):
            bead(p, (s * x + t * 0.0165, 2.20, 2.484), (s * x + t * 0.0165, 2.47, 2.468), 0.006, seed=86 + t)
    if s < 0:
        for t in (-1, 1):
            grab_bar(p, at(c + t * 0.235, 1.605, 2.675, 0, -math.degrees(math.atan2(0.45, 0.85))), 0.170)
    # A kerb before it, of channel, that has been run into.
    kerb(p, s)


def kerb(p, s):
    """100 by 200 mm, 8 mm thick, on the deck: along the front of the cheek and back down the side of it. It has kept a good many things off the sockets."""
    def run(line, seed, dents):
        q, rows = random.Random(seed), []
        line = [Vector(v) for v in line]
        way = (line[1] - line[0]).normalized()
        out = Vector((way.z, 0, -way.x)) * (1 if s > 0 else -1)
        long = (line[1] - line[0]).length
        n = round(long / 0.018)
        for k in range(n + 1):
            u = long * k / n
            d = sum(b * max(0.0, 1 - (abs(u - a) / r) ** 1.2) for a, r, b in dents) + q.uniform(0, 0.0006)
            c = line[0] + way * u
            rows.append([c + out * a + Vector((0, b, 0)) for a, b in ((-0.050, 0.0), (-0.050, 0.196), (-0.046, 0.200), (0.010, 0.200 - d * 0.05), (0.045 - d, 0.200 - d * 0.22), (0.050 - d, 0.195 - d * 0.22), (0.050 - d * 1.25, 0.130), (0.050 - d * 0.35, 0.050), (0.050, 0.0))])
        skin(p, "fr_ochre", rows)
    x0, x1 = s * 2.440, s * 3.430
    a, b = (x0, x1) if s > 0 else (x1, x0)
    run([(x1, 0, 3.110), (x0 - s * 0.050, 0, 3.110)] if s > 0 else [(x1, 0, 3.110), (x0 - s * 0.050, 0, 3.110)], 5 + s, [(0.30, 0.075, 0.024), (0.74, 0.040, 0.012)])
    run([(x0, 0, 3.059), (x0, 0, 2.160)], 7 + s, [(0.44, 0.070, 0.018)])
    bead(p, (min(a, b), 0.003, 3.164), (max(a, b), 0.003, 3.164), 0.006, seed=84 + s)
    for u in (0.16, 0.50, 0.84):
        foot(p, at(x0 + (x1 - x0) * u, 0.1995, 3.085), M16)
    mark(p, at(s * 2.93, 0.055, 3.1605), "mud1" if s > 0 else "mud2", 0.100, lift=0.003)


def sill(p):
    """What everything goes in over: 60 mm plate, hollowed 25 mm in the middle by a hundred years of it, and the lip built up again with weld, more than once."""
    q = random.Random(12)
    dip = lambda x: 0.027 * math.exp(-abs(x / 1.05) ** 2.4) + 0.004 * noise.noise(Vector((x * 5, 0.3, 0)))  # noqa: E731
    n, rows, hits = 118, [], [(q.gauss(0, 0.8), q.uniform(0, 1), q.uniform(0.02, 0.07), q.uniform(0.003, 0.012)) for _ in range(34)]
    line = ((1.440, 0.118, 0.55), (1.62, 0.122, 0.85), (1.78, 0.124, 1.0), (1.90, 0.124, 1.10), (1.965, 0.121, 1.18), (2.000, 0.108, 1.15), (2.016, 0.085, 0.8), (2.020, 0.045, 0.2), (2.020, 0.0, 0.0))
    for k in range(n + 1):
        x = -2.36 + 4.72 * k / n
        ring = []
        for z, y, much in line:
            d = sum(b * max(0.0, 1 - ((x - a) / r) ** 2 - ((z - 1.98 + t * 0.4) / (r * 1.3)) ** 2) for a, t, r, b in hits)
            ring.append(Vector((x, y - dip(x) * much - (d if much else 0), z)))
        rows.append([Vector((x, 0.0, 1.440)), *ring])
    skin(p, "fr_sill", rows)
    top = lambda x: 0.121 - dip(x) * 1.18  # noqa: E731
    for lane, (a, b, z) in enumerate(((-1.24, 1.10, 1.972), (-1.02, 1.22, 1.953), (-0.66, 0.74, 1.935))):
        x = a
        while x < b - 0.04:
            e = min(b, x + q.uniform(0.10, 0.19))
            bead(p, (x, top(x) + 0.001, z), (e, top(e) + 0.001, z), 0.0095, seed=round(x * 100) + lane * 7)
            x = e - 0.006
    def on(x, z):
        for (z0, y0, a), (z1, y1, b) in zip(line, line[1:]):
            if z <= z1:
                k = max(0.0, (z - z0) / (z1 - z0))
                return y0 + (y1 - y0) * k - dip(x) * (a + (b - a) * k)
        return 0.0
    draped(p, "slid", 0.10, 1.450, 2.004, on, 30, 6, 3.10)
    for s in (-1, 1):
        for x in (1.42, 2.22):
            foot(p, at(s * x, 0.1225, 1.60), M20)
    bead(p, (-2.36, 0.003, 2.024), (2.36, 0.003, 2.024), 0.0065, seed=88)


def lintel(p):
    """Over the mouth: a beam welded up out of plate, with ribs, and the number of the place on a plate bolted to it. To each side, where its air comes out."""
    y0, y1, x = 5.70, 7.02, 1.95
    sheet(p, "fr_heat", -x, x, y0 + 0.022, y1 - 0.022, 2.060, 0.040, 0.002, seed=44, step=0.6)
    for y in (y0, y1):
        p.box("fr_heat", at(0, y, 2.105), (x * 2 + 0.08, 0.026, 0.210), 0.002)
        for t in (-1, 1):
            bead(p, (-x, y + t * 0.0150, 2.062), (x, y + t * 0.0150, 2.062), 0.0060, seed=round(y * 7) + t)
    for u in (-1.94, -1.62, -1.30, 1.30, 1.62, 1.94):
        p.box("fr_heat", at(u, (y0 + y1) / 2, 2.125), (0.016, y1 - y0 - 0.026, 0.150), 0.0015)
    for u in (-1.12, 1.12):
        for v in (6.17, 6.55):
            p.lathe("fr_steel", at(u, v, 2.05, 0, FACE), [(0.026, 0), (0.026, 0.125), (0, 0.125)], 12)
    sheet(p, "fr_frame", -1.22, 1.22, 6.08, 6.64, 2.190, 0.012, 0.0015, seed=46, step=0.4)
    heads(p, at(0, 0, 2.190), [(u, v) for u in (-1.12, 1.12) for v in (6.17, 6.55)], M16, 0)
    mark(p, at(0.0, 5.90, 2.060), "soot1", 0.350)
    for s in (-1, 1):
        u0, u1 = sorted((s * 1.998, s * 3.352))
        sheet(p, "fr_heat", u0, u1, 5.66, 6.997, 2.030, 0.034, 0.003, seed=48 + s, step=0.4)
        heads(p, at(0, 0, 2.030), [(u0 + 0.018 + (u1 - u0 - 0.036) * k / 3, y) for k in range(4) for y in (5.68, 6.978)] + [(u, 6.33) for u in (u0 + 0.018, u1 - 0.018)], M8, 0.05)
        for k in (-1, 1):
            slots(p, at((u0 + u1) / 2 + k * 0.30, 6.34, 2.0312), 0.50, 0.90, 14, "fr_heat", near=False)
        # A gusset over each cut corner of the mouth, and the bolts through it.
        g = [(2.62, 4.50), (2.62, 4.02), (2.515, 4.02), (1.09, 5.445), (1.09, 5.56), (1.56, 5.56)]
        pierced(p, "fr_heat", at(0, 0, 2.0125), soften([(s * a, b) for a, b in (g if s > 0 else g[::-1])], 0.010, 2), [], 0.025, 0.0022)
        for t in (0.10, 0.37, 0.64, 0.90):
            a = Vector((2.55, 4.14)).lerp(Vector((1.22, 5.47)), t)
            head(p, at(s * (a.x + 0.02), a.y + 0.02, 2.025, 0, FACE), M20, "fr_bolt", 0)
        p.box("fr_frame", at(s * 2.675, 5.28, 2.004), (1.35, 0.74, 0.008), 0.001)
        heads(p, at(0, 0, 2.008), [(s * u, v) for u in (2.03, 2.45, 2.87, 3.32) for v in (4.94, 5.62)], M8, 0.05)


def maw():
    p = Raw("Maw")
    p.coat = {"hull": "fr_heat", "iron": "fr_frame", "shadow": "burnt"}  # the finish keeps whatever is called shadow, and the bore is a great deal of it
    closed(p, 1.45)
    # Three frames, each deeper and tighter: the hull's own, a dark throat-piece, and the collar the magnets are behind.
    whole = [(WIDE, 0.0), (WIDE, HIGH), (-WIDE, HIGH), (-WIDE, 0.0)]
    for mat, inner, outer, z0, z1 in (("fr_heat", gate(2.52, 0.10, 5.45, 1.30), whole, 1.45, 2.00), ("fr_frame", gate(2.16, 0.16, 5.02, 1.12), gate(2.85, 0.02, 5.85, 1.35), 0.86, 1.48),
                                      ("fr_heat", gate(1.80, 0.28, 4.62, 0.96), gate(2.50, 0.10, 5.35, 1.20), 0.10, 0.90)):
        pierced(p, mat, at(0, 0, (z0 + z1) / 2), outer, [inner], z1 - z0, 0.003)
    for k in range(26):  # what holds the collar in the throat-piece, round the front of it
        a = k * math.tau / 26 + 0.06
        x, y = 2.02 * math.cos(a), 2.45 + 2.36 * math.sin(a)
        if abs(x) + max(0.0, y - 3.66) < 1.99 and y > 0.42:
            x, y = (math.copysign(1.95, x), min(y, 3.70)) if abs(x) > 1.2 else (x, 4.74)
        if y > 0.42:
            head(p, at(x, y, 0.900, 0, FACE), M20, "fr_bolt", 0)
    lintel(p)
    sill(p)
    for s in (-1, 1):
        cheek(p, s)
        # The two leaves of the shutter that closes it, drawn back into the hull: they meet in steps, and their edge was yellow.
        step = [(2.60, 0.42), (2.60, 4.30), (1.98, 4.10), (1.98, 3.20), (2.10, 3.10), (2.10, 1.75), (1.98, 1.65), (1.98, 0.42)]
        pierced(p, "fr_plate", at(0, 0, 1.17), [(s * a, b) for a, b in (step if s > 0 else step[::-1])], [], 0.20, 0.004)
        line = [(2.108, 1.80), (2.158, 1.80), (2.158, 3.05), (2.108, 3.05)]
        pierced(p, "fr_ochre", at(0, 0, 1.2735), [(s * a, b) for a, b in (line if s > 0 else line[::-1])], [], 0.007, 0.0008)
    # Webs in the corner of the hull's own frame, over the height of anything that is dragged in; and the welds where each frame was put together.
    for s in (-1, 1):
        rib = [(2.519, -1.485), (2.230, -1.485), (2.230, -1.525), (2.470, -1.925), (2.519, -1.925)]
        for w, off, up in ((at(0, 0, 0, 0, 0, s * 45), 2.1965, (1.70, 2.44)),):
            for y in up:
                line = [(s * (a + off), b) for a, b in rib]
                pierced(p, "fr_heat", w @ at(0, y, 0, 0, -90), line if s < 0 else line[::-1], [], 0.032, 0.003)
        for z, a, b in ((0.902, (1.800, 3.660), (2.160, 3.810)), (0.902, (0.840, 4.620), (0.990, 4.980)), (1.482, (2.160, 3.900), (2.518, 4.050)), (1.482, (1.040, 5.020), (1.200, 5.400))):
            bead(p, (s * a[0], a[1], z), (s * b[0], b[1], z), 0.0085, seed=round(a[0] * 100) + s)
    # A work lamp in the lintel, looking down.
    p.box("fr_frame", at(0, 5.335, 1.60), (1.66, 0.130, 0.170), 0.002)
    p.box("window", at(0, 5.265, 1.60), (1.50, 0.012, 0.070), 0)
    for s in (-1, 1):
        p.box("fr_steel", at(s * 0.79, 5.262, 1.60), (0.070, 0.022, 0.110), 0.002)
        p.pipe("fr_chain", [(s * 0.80, 5.33, 1.60), (s * 0.90, 5.33, 1.60), (s * 0.94, 5.47, 1.60)], 0.010, 0.04, 8)
    # The collar takes the splash. It is lined with thin tiles that are changed as they burn through; the magnets are behind them.
    for s in (-1, 1):
        old.tiles(p, at(s * 1.80, 2.03, 0.51, -s * 90) @ at(0, 0, 0, 0, 0, s * 90), 9, 0.355, 3 + s, cracked=(5, 1) if s < 0 else None, new=(3, 0) if s > 0 else (7, 1))
        old.tiles(p, at(s * 1.32, 4.14, 0.51, 0, 0, -s * 45) @ at(0, 0, 0, 0, FACE), 3, 0.36, 9 + s, new=(1, 1) if s < 0 else None)
    old.tiles(p, at(0, 4.62, 0.51, 0, FACE), 4, 0.36, 21, cracked=(2, 0))
    first = len(p.bm.faces)
    old.bore(p)
    cx, cy, r = old.BORE
    pierced(p, "fr_frame", at(0, 0, 0.109), [(-2.60, 0.0), (2.60, 0.0), (2.60, 5.40), (-2.60, 5.40)], [disc(cx, cy, r - 0.03, 60)], 0.030, 0)  # and round it, behind the collar's corners
    p.bm.faces.ensure_lookup_table()
    tube = {f: min(math.hypot(v.co.x - cx, v.co.y - cy) for v in f.verts) for f in p.bm.faces[first:] if f.calc_area() > 1.0}
    p.inward += [(f, Vector((cx, cy, f.calc_center_median().z))) for f, far in tube.items() if abs(far - r) < 0.01 and len(f.verts) == 4]
    bmesh.ops.delete(p.bm, geom=[f for f, far in tube.items() if far > r + 0.2], context="FACES")  # the hull's side of it: nobody is ever there
    # Read on the right.
    old.screen(p, 2.94, 1.60, 2.70, 0.54, 0.42)
    old.push(p, 2.94, 0.98, 2.905)
    mark(p, at(2.80, 1.055, 2.905), "hand2", 0.18)
    return p.done()


def eyes():
    """Where a head can be: in front of either machine, near and far, low and high; up on the walk across the hall and on a climber's feet; and in their mouths."""
    out = []
    for mz in (36, 28):
        for u in (-3.0, -2.2, -1.4, -0.6, 0.2, 1.0, 1.8, 2.6, 3.3):
            out += [(-19.9 + z, y, mz - u) for z, ys in ((2.65, (0.35, 0.9, 1.6, 2.4)), (3.4, (0.5, 1.2, 2.0, 3.4)), (5.0, (0.5, 1.7, 3.6, 6.4))) for y in ys]
        out += [(x, y, mz + d) for x in (-12, -6, 3, 15) for y in (0.5, 1.7, 6.0, 10.5) for d in (-9, -3, 0, 4, 10)]
        out += [(-16.9, y, mz + d) for y in (2.0, 5.0, 7.6) for d in (-3.9, 3.9)]
    out += [(-19.9 + z, y, 36 - u) for u in (-0.6, 0.0, 0.6) for y in (1.05, 1.5, 2.3) for z in (2.45, 2.7)]  # a head put in at the mouth
    out += [(-19.9 + z, y, 36 - u) for u in (-0.8, -0.3, 0.3, 0.8) for y in (0.35, 0.75) for z in (2.5, 2.7)]  # and under the shelf
    out += [(-19.9 + z, y, 28 - u) for u in (-2.2, -1.2, 0.0, 1.2, 2.2) for y in (0.5, 1.6, 3.2) for z in (2.3, 3.2)]  # and before the bore
    return [(x, -z, y) for x, y, z in out]


def hall_round():
    """The deck, and the hull frames and the wall round the three bays, for nothing but to stand between an eye and what it cannot see."""
    x, quads = -17.96, [[(-20, -0.002, -5), (20, -0.002, -5), (20, -0.002, 110), (-20, -0.002, 110)]]
    for a, b, y in ((-5, 24.55, 0), (24.55, 31.45, 7.24), (31.45, 32.55, 0), (32.55, 39.45, 7.24), (39.45, 72.55, 0), (72.55, 79.45, 7.24), (79.45, 110, 0)):
        quads.append([(x, y, a), (x, y, b), (x, 30, b), (x, 30, a)])
    me = bpy.data.meshes.new("HallRound")
    me.from_pydata([(a, -c, b) for q in quads for a, b, c in q], [], [[k * 4 + i for i in range(4)] for k in range(len(quads))])
    me.materials.append(bpy.data.materials.new("round"))
    return bpy.data.objects.new("HallRound", me)


def glimpsed(ob, eyes_, about, step=0.10):
    """The big faces of `ob` any part of which is seen. seen.py asks after the middle of a face and its corners, and of a plate that stands behind
    three others all that shows may be a strip along one side."""
    verts, tris = [], []
    for o in about:
        base, clear = len(verts), [m.name in ("mark", "glass") for m in o.data.materials]
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        tris += [[base + i for i in f.vertices] for f in o.data.polygons if not clear[f.material_index]]
    tree, eyes_, out, last = BVHTree.FromPolygons(verts, tris), [Vector(e) for e in eyes_], set(), 0
    for f in ob.data.polygons:
        if f.area < 0.06:
            continue
        n, q = (ob.matrix_world.to_3x3() @ f.normal).normalized(), [ob.matrix_world @ ob.data.vertices[i].co for i in f.vertices]
        spots = []
        for a, b, c in ((q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)):
            m = max(2, min(24, round(max((b - a).length, (c - a).length, (c - b).length) / step)))
            spots += [a + (b - a) * ((i + 0.33) / m) + (c - a) * ((j + 0.33) / m) for i in range(m) for j in range(m - i)]
        for c in spots:
            for k in range(-1, len(eyes_)):
                e = eyes_[last if k < 0 else k]
                way = e - c
                if way.dot(n) > 0 and tree.ray_cast(c + n * 0.0006 + way.normalized() * 0.0006, way.normalized(), way.length)[0] is None:
                    out.add(f.index)
                    last = last if k < 0 else k
                    break
            if f.index in out:
                break
    return out


def trimmed(obs, eyes_, **more):
    """What landing.finish throws away, and more: it keeps the rim round whatever is seen, and with folded sheet and plate that is its back and its
    hidden sides too, more than half of all there is here. So what is part of a rim and no more stays only if it is small; and since nobody gets
    behind a machine that is let into the wall, what looks straight into the hull goes."""
    mine, strict = [ob for ob in obs if ob.name in FIXED], {}
    if mine:
        more["also"] = [*more.get("also", ()), hall_round()]
    for ob in mine:
        number = ob.data.attributes.new("number", "INT", "FACE")
        number.data.foreach_set("value", range(len(ob.data.polygons)))
        twin = bpy.data.objects.new(ob.name + "Twin", ob.data.copy())
        twin.matrix_world = ob.matrix_world.copy()
        only_seen([twin], eyes_, **{**more, "spare": 0, "also": [o for o in [*obs, *more.get("also", ())] if o is not ob and o.data is not ob.data]})
        strict[ob.name] = {d.value for d in twin.data.attributes["number"].data} | glimpsed(ob, eyes_, [*obs, *more["also"]])
        bpy.data.meshes.remove(twin.data)
    only_seen(obs, eyes_, **more)
    if mine:
        bpy.data.meshes.remove(more["also"][-1].data)
    for ob in mine:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        number = bm.faces.layers.int["number"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > 0.95 or f.calc_area() > 0.02 and f[number] not in strict[ob.name]], context="FACES")
        bm.faces.layers.int.remove(number)
        bm.to_mesh(ob.data)
        bm.free()


SMALLER = {"burnt": 0.14, "fr_frame": 0.6, "fr_liner": 0.7}  # what is black, or in the dark, or behind glass, needs less of a page than what is stood before


def laid_out(obs, size, **more):
    """As pages.lay_out, and then the big islands of those are drawn in and the page packed again."""
    wide = pages.lay_out(obs, size, **more)
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        uv, seen, names = bm.loops.layers.uv["page"], set(), [m.name for m in ob.data.materials]
        for first in bm.faces:
            if first in seen:
                continue
            lot, todo = [], [first]
            seen.add(first)
            while todo:
                f = todo.pop()
                lot.append(f)
                for l in f.loops:
                    for o in l.edge.link_loops:
                        if o.face not in seen and (o[uv].uv - l.link_loop_next[uv].uv).length < 1e-6 and (o.link_loop_next[uv].uv - l[uv].uv).length < 1e-6:
                            seen.add(o.face)
                            todo.append(o.face)
            by = SMALLER.get(names[first.material_index], 1.0)
            if by < 1 and sum(f.calc_area() for f in lot) > 0.8:
                for f in lot:
                    for l in f.loops:
                        l[uv].uv *= by
        bm.to_mesh(ob.data)
        bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    start_, best = pages._corners(obs), None
    for shape in ("AABB", "CONCAVE"):
        pages._corners(obs, start_)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", shape_method=shape, margin_method="FRACTION", margin=1 / size)
        bpy.ops.object.mode_set(mode="OBJECT")
        plain = _across(obs)
        if best is None or plain < best[0]:
            best = plain, pages._corners(obs)
    pages._corners(obs, best[1])
    print(f"drawn in, it is {best[0]:.1f} m across and was {wide:.1f}: {size / best[0]:.0f} dots a metre", flush=True)
    return best[0]


def _across(obs):
    """How many metres the page is across, by what was not drawn in."""
    skin_, flat_ = 0.0, 0.0
    for ob in obs:
        uv, names = ob.data.uv_layers["page"].data, [m.name for m in ob.data.materials]
        for f in ob.data.polygons:
            if names[f.material_index] in SMALLER or names[f.material_index] == "mark":
                continue
            q = [uv[i].uv for i in f.loop_indices]
            skin_ += f.area
            flat_ += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1]))) / 2
    return math.sqrt(skin_ / flat_)


def main(out):
    start(soft=0.0015)
    marks_of("fronts")
    give()
    give_ring()
    give_carriage()
    maw()
    landing.only_seen, landing.lay_out = trimmed, laid_out
    finish(out, STANDS, FIXED, PAGES, eyes(), {}, keep=("glass", "seam"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
