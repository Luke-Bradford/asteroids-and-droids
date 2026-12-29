"""Between the mill and the crew: the bay behind the orange doors, where the dust was blown off whoever came in; the back of those doors; and the crew's
own lock to the outside. Lined by the same yard as the commons (quarters.py), but to be hosed down.

blender --background --factory-startup --python tools/blender/airlock.py -- <out.blend>

The names, sizes and noughts are those of the pieces these take the place of, in mill_props.py and crew_lock.py: the game moves the doors, and is solid
where they are. It has no light in the air of its own: tools/build_dressed.sh works it out with the commons'."""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, loft, moved, pierced, rounded, skin, up  # noqa: E402
from quarters import HIGH, LOW, MID, anodised, behind, folded, known, leaf_door, lined, louvre, low_panels, panel, rail, round_about, stile, strake  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "bay": (4096, ["Lock"]),
    "bayend": (4096, ["LockEnd", "CrewDoor"]),
    "back": (4096, ["LeafBack"]),
    "lock": (4096, ["LockRoom", "LockDoor"]),
}
AIR = ""
FACE_X, TALL, LONG = 8.52, 14.84, 10.0  # the bay: how far off its middle its walls stand, how high and how long it is
RIB = 0.25  # half of what a rib takes of the wall
WIDE, HIGHT, CORNER = 2.10, 2.50, 0.42  # the way through both doors of the crew's lock
HALF, OVER = 1.50, 2.80  # its room
INNER, OUTER = 0.20, 6.70


# --- the bay ------------------------------------------------------------------------------------------------

def bare(p, w, x0, x1, y0, y1, seed, mats=("crew_cream", "crew_grey"), course=2.44, open_=None):
    """Above the lining: great thin panels in courses, a drawn section between, all the way up. `open_`: which course has lost one."""
    q, y, k = random.Random(seed), y0, 0
    n = max(1, round((x1 - x0) / 2.0))
    while y < y1 - 0.2:
        top = min(y + course, y1)
        if y1 - top < 0.9:
            top = y1
        cuts = [x0 + (x1 - x0) * j / n for j in range(n + 1)]
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            if (k, j) == open_:
                behind(p, w, a + 0.01, b - 0.01, y + 0.02, top - 0.02, seed)
                continue
            panel(p, w, a, b, y + 0.012, top - 0.012, mats[0] if q.random() < 0.72 else mats[1], seed=seed + k * 3 + j)
        strake(p, w, x0, x1, y, 0.030, 0.012, every=0.5)
        y, k = top, k + 1


def aimed(c, way):
    """A place at `c` whose y runs along `way`."""
    m = way.to_track_quat("Y", "Z").to_matrix().to_4x4()
    m.translation = c
    return m


def nozzles(p, s, z, turn):
    """The bar that blew the dust off: air down a pipe on the rib's flank, and out of nine small mouths, all of them aimed at one place on the grating."""
    x = s * (FACE_X - 0.055)
    p.tube("copper", (x, 0.46, z), (x, 3.42, z), 0.017, 12)
    for y in (0.46, 3.42):
        p.lathe("steel", at(x, y, z), [(0, -0.020), (0.024, -0.020), (0.024, 0.020), (0, 0.020)], 12)
    p.pipe("copper", [(x, 3.42, z), (x, 3.58, z), (x + s * 0.12, 3.58, z)], 0.017, 0.05, 12)
    for k in range(9):
        y = 0.62 + k * 0.33
        way = (Vector((s * 5.6, 1.1, z + turn * 1.0)) - Vector((x, y, z))).normalized()
        c = Vector((x, y, z))
        p.lathe("steel", aimed(c, way), [(0.0115, 0.010), (0.0115, 0.034), (0.0070, 0.050), (0.0045, 0.050), (0.0045, 0.040)], 10)
    for y in (0.95, 1.95, 2.95):
        p.box("alu", at(x + s * 0.036, y, z), (0.072, 0.030, 0.050), 0.002, "alu")


def wall_piece(p, s, k):
    """A quarter of one of its sides: what it is lined with, and what whoever came through there wanted to hand."""
    w, seed, h = at(s * FACE_X, 0, 1.25 + 2.5 * k, -90 * s), 40 + k * 3 + (7 if s > 0 else 0), 1.25 - RIB + 0.005
    lined(p, w, seed, -h, h, MID)
    e, kind = h - 0.035, (s > 0, k)
    grey = "crew_grey"
    if kind in ((True, 0), (False, 2)):  # where the dirty air went out again
        for a, b in ((-e, 0.0), (0.0, e)):
            louvre(p, w, (a + b) / 2, (LOW[0] + LOW[1]) / 2, e - 0.02, LOW[1] - LOW[0] - 0.02, 22, "crew_slate")
    else:
        low_panels(p, w, [-e, e] if k % 2 else [-e, 0.12, e], seed, {0: grey, 1: grey}, ())
    if kind == (True, 1):  # boots first: a hose on its reel, a brush
        panel(p, w, -e, e, *MID, "crew_cream", seed=seed)
        c = w @ at(-0.38, 1.80, 0)
        p.lathe("crew_slate", c @ at(pitch=FACE), [(0.0, 0.0), (0.11, 0.0), (0.11, 0.012), (0.045, 0.016), (0.045, 0.180), (0.0, 0.180)], 24)
        p.lathe("crew_top", c @ at(0, 0, 0.030, 0, FACE), [(0.050, 0.0), (0.262, 0.0), (0.268, 0.004), (0.262, 0.008), (0.050, 0.008)], 40)
        p.lathe("crew_top", c @ at(0, 0, 0.178, 0, FACE), [(0.0, 0.0), (0.125, 0.0), (0.131, 0.004), (0.125, 0.008), (0.040, 0.008), (0.034, 0.014), (0.0, 0.014)], 40)
        turns = []
        for i in range(24 * 9):
            t = i / 24
            lay, along = int(t) // 3, t % 3
            r = 0.120 + lay * 0.040
            along = along if lay % 2 == 0 else 3 - along
            turns.append(c @ Vector((r * math.cos(t * math.tau), r * math.sin(t * math.tau), 0.054 + along * 0.034)))
        last = turns[-1]
        p.pipe("rubber", turns, 0.0165, 0, 8)
        nz = [last, last + Vector((0, -0.10, 0)), w @ Vector((-0.05, 1.42, 0.12)), w @ Vector((0.02, 1.20, 0.10)), w @ Vector((0.16, 1.36, 0.07)), w @ Vector((0.16, 1.52, 0.055))]
        p.pipe("rubber", nz, 0.0165, 0.09, 8)
        n = w @ at(0.16, 1.56, 0.055)
        p.lathe("crew_bronze", n, [(0, -0.05), (0.020, -0.05), (0.022, 0.03), (0.014, 0.10), (0.012, 0.14), (0, 0.14)], 14)
        p.box("steel", w @ at(0.16, 1.555, 0.016), (0.030, 0.050, 0.032), 0.003, "steel")
        mark(p, w @ at(0.56, 2.02, 0), "hose", 0.150)
        mark(p, w @ at(-0.10, 1.40, 0), "scale1", 0.30)
    elif kind == (False, 1):  # masks, eight, for whoever was caught here with the air going
        cuts = [-e, -e / 2, 0.0, e / 2, e]
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            leaf_door(p, w, a, b, 1.84, MID[1], "crew_cream", 74 if j == 2 else 0, 0.004)
            if j == 2:
                p.box("shadow", w @ at((a + b) / 2, (1.84 + MID[1]) / 2, -0.10), (b - a - 0.02, MID[1] - 1.86, 0.004), 0)
                p.lathe("rubber", w @ at((a + b) / 2, 2.16, -0.08, 0, FACE), [(0.036, 0), (0.062, 0.012), (0.066, 0.030), (0.050, 0.040), (0.030, 0.036)], 18)  # one was never taken
                p.pipe("strap", [w @ Vector(v) for v in ((a + 0.06, 2.24, -0.06), ((a + b) / 2, 2.30, -0.05), (b - 0.06, 2.24, -0.06))], 0.006, 0.05, 6)
        panel(p, w, -e, e, MID[0], 1.83, "crew_cream", seed=seed)
        mark(p, w @ at(-0.52, 1.60, 0), "masks", 0.150)
        rail(p, w, -0.05, e - 0.1, 1.46)
    elif kind == (True, 2):  # a seat that lets down, to get one's boots off
        panel(p, w, -e, e, *MID, "crew_cream", seed=seed)
        p.box("crew_top", w @ at(0.0, 0.50, 0.215), (1.30, 0.012, 0.400), 0.003, "crew_top")
        p.box("alu", w @ at(0.0, 0.486, 0.410), (1.30, 0.034, 0.010), 0.002, "alu")
        for x in (-0.55, 0.55):
            pierced(p, "crew_slate", w @ at(x, 0, 0, -90), [(0.0, 0.26), (0.0, 0.492), (0.40, 0.492), (0.40, 0.462)], [], 0.010, 0.002, "crew_slate")
        p.lathe("steel", w @ at(0.0, 0.50, 0.012, 0, 0, 90), [(0.008, -0.62), (0.008, 0.62)], 8)
        folded(p, w, -0.42, 0.507, 0.20, 0.34, 0.07, 0.26, "crew_rust", 3, 2)
        rail(p, w, -0.62, 0.62, 1.50)
        mark(p, w @ at(0.62, 2.10, 0), "tag1", 0.030), mark(p, w @ at(-0.2, 0.92, 0), "kick", 0.18)
    elif kind == (False, 3):  # who may come through, and how
        panel(p, w, -e, 0.10, *MID, "crew_cream", seed=seed)
        stile(p, w, 0.11, *MID)
        panel(p, w, 0.12, e, *MID, grey, seed=seed + 1)
        mark(p, w @ at(-0.46, 1.92, 0), "blow", 0.30)
        c = w @ at(0.54, 1.62, 0)  # what started it: a palm's breadth of rubber in a ring
        loft(p, "crew_slate", c, [(0.24, 0.30, 0.016, 0.0), (0.24, 0.30, 0.016, 0.050), (0.225, 0.285, 0.012, 0.058)], n=3)
        p.lathe("tag_red", c @ at(0, 0.05, 0.058, 0, FACE), [(0.052, 0.0), (0.052, 0.012), (0.046, 0.020), (0, 0.023)], 22)
        p.pipe("cable", [c @ Vector(v) for v in ((0, -0.14, 0.03), (0, -0.24, 0.03), (0, -0.31, 0.005), (0, -0.34, -0.05))], 0.009, 0.04, 8)
    elif kind == (False, 0):
        panel(p, w, -e, e, *MID, "crew_cream", seed=seed)
        rail(p, w, -0.70, 0.70, 1.46)
        mark(p, w @ at(-0.10, 1.66, 0), "hand1", 0.24)
    else:
        panel(p, w, -e, 0.2, *MID, grey if k == 3 else "crew_cream", seed=seed)
        stile(p, w, 0.21, *MID)
        panel(p, w, 0.22, e, *MID, "crew_cream", seed=seed + 1)
        mark(p, w @ at(0.60, 2.20, 0), "tag3" if k else "tag2", 0.030)
    panel(p, w, -e, e, *HIGH, grey if (k + (s > 0)) % 3 == 0 else "crew_cream", seed=seed + 5)
    bare(p, w, -e, e, 3.74, TALL, seed, open_=(1, 0) if kind == (True, 3) else None)
    p.box("shadow", w @ at(0, 9.4, -0.30), (h * 2, 11.4, 0.006), 0)
    for x in (-h, h):
        p.box("crew_slate", w @ at(x, 9.4, -0.16), (0.008, 11.4, 0.29), 0, "crew_slate")


def bay():
    """Seventeen metres wide and fifteen high, for the sleds had to come through too. Blown down from its ribs, breathed out through its floor."""
    p, q = Raw("Lock"), random.Random(3)
    for s in (-1, 1):
        for k in range(4):
            wall_piece(p, s, k)
        for k in range(5):  # its ribs, boxed in, each with a lamp let into its face, over the height of a sled
            z = 2.5 * k if 0 < k < 4 else (0.13 if k == 0 else LONG - 0.13)
            r = RIB if 0 < k < 4 else 0.13
            cap = [(-r, -0.02), (-r, 0.150), (-r + 0.012, 0.162), (-0.066, 0.162), (-0.066, 0.140), (0.066, 0.140), (0.066, 0.162), (r - 0.012, 0.162), (r, 0.150), (r, -0.02)]
            cuts = [0.012, 2.40, 3.74, 7.44, 11.10, TALL]
            for a, b in zip(cuts, cuts[1:]):
                skin(p, "crew_cream" if a > 1 else "crew_grey", [[Vector((s * (FACE_X - d), y, z + u)) for u, d in cap] for y in (a + 0.003, b - 0.003)])
            if 0 < k < 4:
                for a, b in ((3.95, 7.30), (7.58, 10.96)):
                    lamp = [(-0.034, 0.142), (-0.028, 0.150), (0.028, 0.150), (0.034, 0.142)]
                    # Its body: a drawn channel that stands out past the glass, bars over that against whatever is swung from the crane, a cap at each end with its cable.
                    for v in (-1, 1):
                        p.box("crew_slate", at(s * (FACE_X - 0.172), (a + b) / 2, z + v * 0.060), (0.072, b - a + 0.10, 0.026), 0.004, "crew_slate")
                        p.box("alu", at(s * (FACE_X - 0.166), (a + b) / 2, z + v * 0.0462), (0.048, b - a + 0.06, 0.0020), 0, "alu")
                    for j in range(n_ := round((b - a) / 1.15) + 1):  # strapped to the rib
                        y = a + 0.16 + (b - a - 0.32) * j / (n_ - 1)
                        for v in (-1, 1):
                            p.box("crew_frame", at(s * (FACE_X - 0.174), y, z + v * 0.0745), (0.074, 0.044, 0.004), 0.001, "crew_frame")
                            p.box("crew_frame", at(s * (FACE_X - 0.164), y, z + v * 0.100), (0.005, 0.044, 0.050), 0.001, "crew_frame")
                            nut(p, at(s * (FACE_X - 0.167), y, z + v * 0.106, 0, 0, 90 * s), 0.0085)
                    for j in range(n_ := round((b - a) / 0.42)):
                        p.box("alu", at(s * (FACE_X - 0.185), a + (b - a) * (j + 0.5) / n_, z), (0.008, 0.016, 0.110), 0.001, "alu")
                    for y, up_ in ((a - 0.05, -1), (b + 0.05, 1)):
                        p.box("crew_slate", at(s * (FACE_X - 0.168), y, z), (0.092, 0.130, 0.156), 0.006, "crew_slate")
                        for v in (-0.046, 0.046):
                            nut(p, at(s * (FACE_X - 0.214), y, z + v, 0, 0, 90 * s), 0.0075)
                    skin(p, "strip" if (s, k, a > 5) != (1, 1, True) else "strip_dead", [[Vector((s * (FACE_X - d), y, z + u)) for u, d in lamp] for y in (a, b)])
            p.box("crew_slate", at(s * (FACE_X - 0.04), 0.008, z), (0.36, 0.016, 2 * r + 0.10 if 0 < k < 4 else 0.24), 0.003, "crew_slate")
            if 0 < k < 4:
                for v in (-r - 0.022, r + 0.022):
                    nut(p, at(s * (FACE_X - 0.16), 0.016, z + v * 0.9), 0.011)
                nozzles(p, s, z + (0.295 if k % 2 else -0.295), 1 if k % 2 else -1)
    # Behind the lining on the side the sun stands on, and over it, a sheet nobody sees: thin plate alone lets the sun in on whatever stands close behind.
    for sheet in (((-8.90, -0.3, -0.05), (-8.90, -0.3, 10.1), (-8.90, 15.2, 10.1), (-8.90, 15.2, -0.05)), ((-8.90, 15.2, -0.05), (-8.90, 15.2, 10.1), (8.90, 15.2, 10.1), (8.90, 15.2, -0.05))):
        f = p.bm.faces.new([p.bm.verts.new(v) for v in sheet])
        f.material_index = p._slot("sun_stop")
        p.inward.append((f, Vector((0, 7, 5))))
        p.lay(f, ((0, 0), (0.02, 0), (0.02, 0.02), (0, 0.02)))
    # The great door laps over this all round when it is shut, or one would see in past its edge: plate, and rubber the leaves press on.
    lap = [(-8.50, 0.0), (-8.50, 15.05), (8.50, 15.05), (8.50, 0.0), (7.80, 0.0), (7.80, 14.36), (-7.80, 14.36), (-7.80, 0.0)]
    pierced(p, "rubber", at(0, 0, 0.050), lap[::-1], [], 0.040, 0.004, "rubber")
    for s in (-1, 1):
        for x, r in ((7.90, 0.026), (7.99, 0.022), (8.24, 0.022), (8.33, 0.026)):
            p.tube("rubber", (s * x, 0.0, 0.036), (s * x, 14.46, 0.036), r, 10)
        for k in range(6):  # a flat bar down the middle clamps it, in lengths: this is what one sees in the crack beside the leaf
            p.box("crew_frame", at(s * 8.115, 0.05 + (k + 0.5) * 2.4, 0.026), (0.105, 2.392, 0.010), 0.002, "crew_frame")
        for k in range(24):
            nut(p, at(s * 8.115, 0.35 + k * 0.6, 0.021, 180, 0) @ at(0, 0, 0, 0, FACE), 0.012)
    p.tube("rubber", (-7.90, 14.46, 0.032), (7.90, 14.46, 0.032), 0.018, 10)
    # And what one does see there from the mill, edge on, between the frame and the leaf: the inside of the frame, which is the mill's own and bare.
    # A seal runs up it, two fat bulbs of rubber with a bar between that holds them.
    for s in (-1, 1):
        for z in (-1.305, -1.095):
            p.tube("rubber", (s * 7.992, 0.0, z), (s * 7.992, 14.70, z), 0.026, 10)
        for k in range(6):
            p.box("crew_grey", at(s * 7.988, 0.05 + (k + 0.5) * 2.4, -1.200), (0.012, 2.390, 0.120), 0.002, "crew_grey")
        for k in range(24):
            nut(p, at(s * 7.981, 0.35 + k * 0.6, -1.200, -90 * s) @ at(0, 0, 0, 0, FACE), 0.012)
        # From the back of the frame to the bay hangs a concertina of coated cloth, as between two coaches of a train, that lies against the leaf as it
        # slides: without it one looks past the leaf's edge into the hull.
        folds = [(8.020 + 0.050 * (k % 2), 0.010 - k * 1.060 / 18) for k in range(19)]
        line = [(8.110, -1.050), (8.110, 0.010), *folds]
        skin(p, "crew_slate", [[Vector((s * x, y, z)) for x, z in (line if s > 0 else line[::-1])] for y in (0.004, 7.30, 14.70)])
    # The deck. Down the middle a grating over a pan, for what fell off them; either side, rubber, welded, and turned up at the wall.
    p.box("shadow", at(0, -0.30, 5.0), (17.6, 0.02, 10.2), 0)
    p.box("cast_dark", at(0, -0.24, 5.0), (3.30, 0.02, 10.0), 0)
    for k in range(4):
        for s in (-1, 1):
            z, x0 = 1.25 + k * 2.5, s * 0.805
            for u in (-1, 1):
                p.box("crew_grey", at(x0 + u * 0.790, -0.020, z), (0.008, 0.040, 2.484), 0, "crew_grey")
                p.box("crew_grey", at(x0, -0.020, z + u * 1.238), (1.588, 0.040, 0.008), 0, "crew_grey")
            for j in range(36):
                p.box("crew_grey", at(x0, -0.018, z - 1.238 + (j + 0.5) * 2.476 / 36), (1.572, 0.036, 0.005), 0)
            for j in range(1, 8):
                p.box("crew_grey", at(x0 - 0.790 + j * 0.1975, -0.008, z), (0.006, 0.010, 2.476), 0)
    for s in (-1, 1):
        p.box("alu", at(s * 1.640, 0.0, 5.0), (0.060, 0.010, 10.0), 0.002, "alu")
        for a, b in ((1.67, 4.98), (4.98, 8.36)):
            for z0, z1 in ((0.0, 3.7), (3.7, 7.4), (7.4, 10.0)) if (a < 3) == (s > 0) else ((0.0, 5.2), (5.2, 10.0)):
                p.box("crew_hard" if (s, a > 3, z0 > 0) != (1, True, True) else "crew_patch", at(s * (a + b) / 2, -0.010, (z0 + z1) / 2), (b - a - 0.004, 0.020, z1 - z0 - 0.004), 0.0012, "crew_hard")
        for k in range(4):  # the painted edge of the way through, worn away where they stepped over it
            p.box("mill_yellow", at(s * 1.76, 0.0008, 1.25 + 2.5 * k + q.uniform(-0.1, 0.1)), (0.090, 0.0012, 2.1), 0)
    for s in (-1, 1):  # what the sleds were lashed down to: a cup let into the deck, and a bar across it
        for x in (3.3, 6.6):
            for k in range(4):
                c = at(s * x, 0, 1.25 + 2.5 * k)
                p.lathe("steel", c, [(0.040, -0.030), (0.062, -0.012), (0.070, 0.0012), (0.092, 0.0030), (0.096, 0.0002)], 24)
                p.box("shadow", c @ at(0, -0.030, 0), (0.09, 0.002, 0.09), 0)
                p.tube("steel", c @ Vector((-0.064, -0.008, 0)), c @ Vector((0.064, -0.008, 0)), 0.008, 10)
        for z0, z1 in ((0.10, 4.96), (5.04, 9.90)):  # and the strips their runners slid on, let in, and polished by them
            p.box("steel", at(s * 2.55, 0.0012, (z0 + z1) / 2), (0.14, 0.0054, z1 - z0), 0.001, "steel")
            for j in range(9):
                p.lathe("cast_dark", at(s * 2.55, 0.0040, z0 + 0.10 + j * (z1 - z0 - 0.20) / 8), [(0.0100, 0.0), (0.0085, 0.0010), (0.0, 0.0004)], 10)
    mark(p, up(-4.2, 0.0006, 6.9), "worn1", 1.5, 10), mark(p, up(4.3, 0.0006, 3.2), "worn2", 1.4, 80), mark(p, up(-5.6, 0.0006, 2.6), "spilt", 0.7, 40)
    # Over it: beams, and thin panels between, with the mouths the clean air came in by.
    p.box("shadow", at(0, 15.10, 5.0), (17.6, 0.1, 10.2), 0)
    for k in range(4):
        w, seed = at(0, TALL, 1.25 + 2.5 * k, 0, -FACE), 90 + k
        cuts = [-8.40, -5.60, -2.80, 0.0, 2.80, 5.60, 8.40]
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            panel(p, w, a, b, -1.02, 1.02, "crew_grey" if (j * 3 + k) % 4 else "crew_cream", seed=seed + j)
            if (j, k) in ((1, 1), (4, 1), (1, 2), (4, 2)):
                louvre(p, w, (a + b) / 2, 0, 1.6, 0.9, 16)
    for k in range(1, 4):
        z = 2.5 * k
        pierced(p, "crew_slate", at(0, 0, z), [(-8.40, 14.46), (8.40, 14.46), (8.40, 14.95), (-8.40, 14.95)], [moved(rounded(0.62, 0.20, 0.098, 6), -7.6 + j * 1.38, 14.68) for j in range(12)], 0.014, 0.002, "crew_slate")
        p.box("crew_slate", at(0, 14.455, z), (16.8, 0.016, 0.24), 0.003, "crew_slate")
        for s in (-1, 1):
            pierced(p, "crew_slate", at(0, 0, z + 0.02), [(s * 8.38, 14.46), (s * 8.38, 13.70), (s * 8.30, 13.70), (s * 7.55, 14.46)][::s], [], 0.012, 0.002, "crew_slate")
    return p.done()


def gate(w, h, c):
    """Half round the crew's doorway and back down: its corners cut twice."""
    return [(-w, 0.0), (-w, h - c), (-w + c * 0.12, h - c * 0.62), (-w + c * 0.62, h - c * 0.12), (-w + c, h), (w - c, h), (w - c * 0.62, h - c * 0.12), (w - c * 0.12, h - c * 0.62), (w, h - c), (w, 0.0)]


def bay_end():
    """The bulkhead between dirt and clean: plate and deep frames, lined as high as a hand goes, and one way through."""
    p, top = Raw("LockEnd"), 3.76
    ring = lambda a, b: a + b[::-1]  # noqa: E731
    for s in (-1, 1):
        for j, x in enumerate((3.80, 6.95)):
            w, seed = at(s * x, 0, -0.14, 180), 60 + 5 * j + s
            lined(p, w, seed, -1.52, 1.52, MID)
            low_panels(p, w, [-1.49, 1.49] if j else [-1.49, 0.0, 1.49], seed, {0: "crew_grey", 1: "crew_grey"}, (0,) if (s, j) == (-1, 1) else ())
            for a, b in ((-1.49, 0.35), (0.35, 1.49)) if s * (j * 2 - 1) > 0 else ((-1.49, -0.62), (-0.62, 1.49)):
                panel(p, w, a, b, *MID, "crew_grey" if abs(a - 0.35) < 0.01 and j else "crew_cream", seed=seed + round(b * 9))
            for a, b in ((-1.49, 0.0), (0.0, 1.49)):
                new = (s, j) == (-1, 0) and a < 0  # this one is off some other wall, primer still on it, and a hand too short: a strip makes it good
                panel(p, w, a, b - (0.30 if new else 0.0), *HIGH, "primer" if new else "crew_cream", seed=seed + 4)
                if new:
                    panel(p, w, b - 0.30, b, *HIGH, "crew_slate", seed=seed + 5)
                    # And in front of the strip, since there was no room behind it, what comes down from the girder: two lids with a crack between, and a pipe in at the top.
                    for lo, hi in ((HIGH[0] + 0.055, 2.985), (2.991, HIGH[1] - 0.075)):
                        loft(p, "crew_grey", w @ at(b - 0.15, (lo + hi) / 2, 0), [(0.176, hi - lo, 0.006, 0.0), (0.176, hi - lo, 0.006, 0.040), (0.164, hi - lo - 0.010, 0.006, 0.050)], n=3)
                        for x_ in (-0.060, 0.060):
                            for y_ in (lo + 0.045, hi - 0.045):
                                nut(p, w @ at(b - 0.15 + x_, y_, 0.050, 0, FACE), 0.0075)
                    x_, y_ = b - 0.105, HIGH[1] - 0.078
                    p.lathe("crew_frame", w @ at(x_, y_, 0.024), [(0.0240, 0.0), (0.0240, 0.014), (0.0205, 0.018), (0.0205, 0.034), (0.0145, 0.038)], 12)
                    c = [w @ Vector(v) for v in ((x_, y_ + 0.010, 0.024), (x_, 3.86, 0.024), (x_ + 0.030, 3.99, -0.062), (x_ + 0.030, 7.445, -0.062))]
                    p.pipe("crew_frame", c, 0.0135, 0.07, 10)
                    for k in range(5):  # clipped to the flat it runs beside
                        y_ = 4.22 + k * 0.74
                        p.lathe("steel", w @ at(x_ + 0.030, y_, -0.062), [(0.0135, -0.011), (0.0160, -0.011), (0.0160, 0.011), (0.0135, 0.011)], 10)
                        p.box("steel", at(-3.7435, y_, -0.078), (0.004, 0.022, 0.060), 0.0005, "steel")
                    p.lathe("crew_frame", w @ at(x_ + 0.030, 7.444, -0.062), [(0.0135, -0.030), (0.0230, -0.030), (0.0230, -0.004), (0.0320, -0.004), (0.0320, 0.0)], 14)
                    mark(p, w @ at(a + 0.34, HIGH[0] + 0.22, 0), "tag3", 0.030)
    for s in (-1, 1):  # between two lengths of the lining stands a post, a little proud of both
        x = s * 5.375
        skin(p, "crew_grey", [[Vector((x + u, y, z)) for u, z in ((-0.053, -0.120), (-0.053, -0.152), (-0.050, -0.155), (0.050, -0.155), (0.053, -0.152), (0.053, -0.120))] for y in (0.004, 3.735)])
        for k in range(6):
            nut(p, at(x, 0.36 + k * 0.60, -0.155, 0, -FACE), 0.0085)
    # Three times in a century a cart was dragged along here, its corner at the height all their corners are. Where it met a post it took the paint off.
    for y, name, a, b, spans in ((0.742, "drag1", 5.985, 3.975, ((5.985, 5.43), (5.32, 3.975))), (0.748, "drag2", -5.064, -6.376, ((-5.064, -5.32), (-5.43, -6.376))), (0.736, "drag3", -2.72, -3.38, ((-2.72, -3.38),))):
        u0, v0, u1, v1, shape = fit.MARKS[name]
        for c, d in spans:  # one drawing, cut where the post stands, so that each part lies on its own wall
            s, t = (a - c) / (a - b), (a - d) / (a - b)
            fit.MARKS["part"] = (u0 + (u1 - u0) * s, v0, u0 + (u1 - u0) * t, v1, shape * (t - s))
            mark(p, at((c + d) / 2, y, -0.1435, 180), "part", 0.055)
    for x, a, b in ((5.375, "bared1", "bared2"), (-5.375, "bared3", "bared4")):
        mark(p, at(x - 0.0190, 0.744, -0.1555, 180), a, 0.090, 180), mark(p, at(x + 0.0190, 0.742, -0.1555, 180), b, 0.090)
    rail(p, at(3.80, 0, -0.14, 180), -1.2, 1.2, 0.985), rail(p, at(-3.80, 0, -0.14, 180), -1.2, 0.2, 0.985)
    mark(p, at(-3.20, 1.96, -0.14, 180), "to_crew", 0.26)
    mark(p, at(3.05, 1.70, -0.14, 180), "hand2", 0.24)
    # Bare above that: plate, flats, frames, one girder.
    p.box("crew_grey", at(0, 9.35, 0.02), (17.2, 11.3, 0.012), 0)
    for y in (6.3, 11.9):
        p.box("crew_grey", at(0, y, 0.012), (17.0, 0.018, 0.005), 0.0015, "crew_grey")
    for x in (2.24, 5.375, 8.44):
        for s in (-1, 1):
            pierced(p, "crew_slate", at(s * x, 0, 0, 90), [(-0.014, top - 0.05), (0.300, top - 0.05), (0.300, TALL + 0.1), (-0.014, TALL + 0.1)], [moved(rounded(0.110, 0.32, 0.054, 5), 0.150, top + 0.7 + 0.74 * k) for k in range(14) if abs(top + 0.7 + 0.74 * k - 7.45) > 0.36], 0.012, 0.002, "crew_slate")
            p.box("crew_slate", at(s * x, (top + TALL) / 2 + 0.02, -0.300), (0.170, TALL - top + 0.12, 0.014), 0.003, "crew_slate")
    for x in (0.0, 0.75, 1.5, 2.98, 3.75, 4.55, 6.15, 6.92, 7.68):
        for s in (-1, 1) if x else (1,):
            lo = 4.55 if x < 2 else top
            p.box("crew_grey", at(s * x, (lo + TALL) / 2, -0.034), (0.010, TALL - lo + 0.1, 0.096), 0.0015, "crew_grey")
    p.box("crew_slate", at(0, 7.45, -0.130), (17.0, 0.012, 0.300), 0.002, "crew_slate")
    p.box("crew_slate", at(0, 7.45, -0.286), (17.0, 0.130, 0.014), 0.003, "crew_slate")
    # Between the middle frames, over the door, a plate on the flats says where one is.
    w = at(0, 0, -0.090, 180)
    panel(p, w, -2.12, 2.12, 5.02, 6.72, "crew_cream", seed=2)
    mark(p, w @ at(0, 5.86, 0), "living", 0.44)
    # The door's frame, a deep box bolted through; a gasket; the case its gear is in; and one lamp under a hood.
    pierced(p, "crew_slate", at(0, 0, -0.11), ring(gate(2.215, 4.50, 0.12), gate(1.545, 3.245, 0.44)), [], 0.340, 0.006, "crew_slate")
    pierced(p, "crew_cream", at(0, 0, -0.289), ring(gate(2.16, 4.44, 0.10), gate(1.62, 3.32, 0.46)), [], 0.018, 0.003, "crew_cream")
    pierced(p, "steel", at(0, 0, -0.05), ring(gate(1.560, 3.260, 0.445), gate(1.450, 3.150, 0.40)), [], 0.480, 0.005, "steel")
    line, run, way = [Vector((*v, 0)) for v in gate(1.89, 3.60, 0.30)], [], 0.12
    for a, b in zip(line, line[1:]):
        long = (b - a).length
        while way < long:
            run.append(a.lerp(b, way / long))
            way += 0.30
        way -= long
    for c in run:
        nut(p, at(c.x, c.y, -0.298, 0, -FACE), 0.0125)
    panel(p, at(0, 0, -0.298, 180), -1.30, 1.30, 3.80, 4.36, "crew_grey", 0.006, 0.006, 0.012, 0.002, seed=4)
    mark(p, at(0.96, 4.24, -0.306, 180), "tag2", 0.030)
    w = at(0, 3.66, -0.298, 180)
    loft(p, "crew_slate", w, [(1.72, 0.150, 0.016, 0.0), (1.72, 0.150, 0.016, 0.090), (1.70, 0.130, 0.012, 0.100)], n=3)
    p.box("strip", w @ at(0, -0.0765, 0.052), (1.60, 0.004, 0.064), 0.001)
    p.box("crew_top", w @ at(0, 0.090, 0.075), (1.78, 0.006, 0.170), 0.002, "crew_top")
    p.box("steel", at(0, 0.006, -0.06), (2.90, 0.012, 0.47), 0.002, "steel")
    for s in (-1, 1):  # what opened it
        c = at(s * 1.93, 1.25, -0.298, 180)
        loft(p, "crew_slate", c, [(0.150, 0.300, 0.012, 0.0), (0.150, 0.300, 0.012, 0.030), (0.138, 0.288, 0.010, 0.036)], n=3)
        loft(p, "rubber", c @ at(0, 0.02, 0.034), [(0.094, 0.150, 0.014, 0.0), (0.094, 0.150, 0.014, 0.008), (0.080, 0.136, 0.010, 0.012)], n=3)
        p.box("crew_slate", at(s * 1.88, 0.008, -0.40), (0.62, 0.016, 0.24), 0.003, "crew_slate")
        for x in (-0.24, 0.0, 0.24):
            nut(p, at(s * 1.88 + x, 0.016, -0.46), 0.011)
    return p.done()


def crew_door():
    """One leaf, to +x of the middle; the other is its mirror image, so there is nothing written on it."""
    p = Raw("CrewDoor")
    leaf = [(0.014, 0.02), (1.42, 0.02), (1.42, 2.72), (1.34, 2.88), (1.19, 3.03), (1.03, 3.10), (0.014, 3.10)]
    pane = lambda grow=0.0: moved(rounded(0.34 + grow, 0.86 + grow, 0.15 + grow / 2, 7), 0.66, 1.94)  # noqa: E731
    pierced(p, "crew_grey", at(0, 0, 0), leaf, [pane()], 0.068, 0.004, "crew_grey")
    p.box("crew_glass", at(0.66, 1.94, 0), (0.36, 0.88, 0.006), 0)
    for s in (-1, 1):
        w = at(0, 0, s * 0.034, 0 if s > 0 else 180)
        f = lambda x: x * s  # noqa: B023,E731  the same place on the leaf, from either side
        field = [(f(x), y) for x, y in ((0.10, 0.52), (1.32, 0.52), (1.32, 2.66), (1.27, 2.78), (1.13, 2.92), (0.98, 2.98), (0.10, 2.98))][::s]
        pierced(p, "crew_cream", w @ at(0, 0, 0.004), field, [moved(rounded(0.46, 0.98, 0.21, 7), f(0.66), 1.94)], 0.012, 0.003, "crew_cream")
        pierced(p, "rubber", w @ at(f(0.66), 1.94, 0.003), rounded(0.42, 0.94, 0.19, 7), [rounded(0.33, 0.85, 0.145, 7)], 0.022, 0.006, "rubber")
        p.box("crew_top", w @ at(f(0.71), 0.27, 0.002), (1.22, 0.36, 0.006), 0.0015, "crew_top")
        for a in range(5):
            for y in (0.125, 0.415):
                p.lathe("steel", w @ at(f(0.71) - 0.56 + a * 0.28, y, 0.005, 0, FACE), [(0.0085, 0.0), (0.0065, 0.0026), (0, 0.0016)], 8)
        for y in (0.95, 1.46):
            loft(p, "alu", w @ at(f(0.200), y, 0.008), [(0.050, 0.076, 0.012, 0.0), (0.050, 0.076, 0.012, 0.008), (0.026, 0.032, 0.010, 0.014), (0.022, 0.028, 0.009, 0.050)], n=3)
        loft(p, "crew_bronze", w @ at(f(0.200), 0.88, 0.062) @ up(), [(0.024, 0.018, 0.006, 0.0), (0.032, 0.024, 0.009, 0.012), (0.032, 0.024, 0.009, 0.638), (0.024, 0.018, 0.006, 0.650)], n=3)
        mark(p, w @ at(f(0.30), 1.30, 0.010), "hand1", 0.24)
        mark(p, w @ at(f(0.80), 0.30, 0.005), "kick", 0.18)
    p.lathe("rubber", at(0.016, 1.56, 0), [(0, -1.53), (0.015, -1.53), (0.015, 1.53), (0, 1.53)], 12)
    return p.done()


# --- the crew's side of the orange doors ----------------------------------------------------------------------

PITCH, TOOTH, DRIVEN = 0.26, 16, 5.6  # the gear that draws it, as in crew_lock.py


def leaf_back():
    """One leaf of the great door from behind, lying to +x with its back at z = 0: what holds a door as high as a house flat. Plate, flats a stride apart,
    three deep girders, posts at its edges, and along its foot the rack it is drawn by."""
    p, high = Raw("LeafBack"), 14.62
    p.box("crew_grey", at(3.98, high / 2 + 0.06, 0.018), (7.92, high, 0.040), 0.002, "crew_grey")  # the posts stand on it from z = 0: a little behind them
    for y in (4.55 - 1.72, 6.25, 9.65, 12.95):
        p.box("crew_grey", at(3.98, y, 0.041), (7.4, 0.018, 0.005), 0.0015, "crew_grey")  # welds between one plate and the next
    girders = (4.55, 7.95, 11.35)
    for k in range(8):
        x = 1.10 + k * 0.83
        for y0, y1 in zip((0.98, 4.62, 8.02, 11.42), (4.48, 7.88, 11.28, 14.50)):
            p.box("crew_cream", at(x, (y0 + y1) / 2, 0.092), (0.010, y1 - y0, 0.104), 0.0015, "crew_cream")
            p.box("crew_cream", at(x, (y0 + y1) / 2, 0.146), (0.070, y1 - y0, 0.008), 0.0015, "crew_cream")
    for y in girders:
        pierced(p, "crew_slate", at(0, y, 0, 0, FACE), [(0.40, 0.04), (7.62, 0.04), (7.62, 0.31), (0.40, 0.31)], [moved(rounded(0.40, 0.13, 0.064, 5), 1.515 + k * 0.83, 0.175) for k in range(7)], 0.014, 0.002, "crew_slate")
        p.box("crew_slate", at(4.01, y, 0.316), (7.22, 0.190, 0.014), 0.003, "crew_slate")
        for x in (0.62, 4.02, 7.42):  # the shaft that turned the bolts home goes along under each, in bearings
            loft(p, "crew_frame", at(x, y - 0.20, 0.04), [(0.150, 0.190, 0.020, 0.0), (0.150, 0.190, 0.020, 0.150), (0.120, 0.160, 0.020, 0.180)], n=3)
            for u in (-0.05, 0.05):
                nut(p, at(x + u, y - 0.13, 0.215, 0, FACE), 0.010)
        p.lathe("steel", at(3.98, y - 0.20, 0.130, 0, 0, 90), [(0, -3.62), (0.028, -3.62), (0.028, 3.62), (0, 3.62)], 14)
    for x in (0.26, 7.76):
        sec = [(-0.15, 0.0), (0.15, 0.0), (0.15, 0.32), (0.138, 0.332), (-0.138, 0.332), (-0.15, 0.32)]
        cuts = [0.10, 4.45, 7.85, 11.25, high]
        for a, b in zip(cuts, cuts[1:]):
            skin(p, "crew_frame", [[Vector((x + u, y, v)) for u, v in sec] for y in (a + 0.003, b - 0.003)])
            for k in range(round((b - a) / 0.42)):
                for u in (-0.10, 0.10):
                    nut(p, at(x + u, a + 0.2 + k * 0.42, 0.332, 0, FACE), 0.011)
    # Wadding, between some of the flats, to keep the noise of the mill where it was.
    from quarters import padded
    for k, j in ((0, 1), (1, 1), (2, 1), (4, 1), (5, 1), (6, 1), (0, 2), (1, 2), (3, 2), (4, 2), (5, 2), (6, 2), (0, 0), (5, 0), (6, 0)):
        x, (y0, y1) = 1.10 + k * 0.83, ((1.66, 4.10), (4.74, 7.50), (8.14, 10.90))[j]
        padded(p, at(0, 0, 0.062), x + 0.045, x + 0.785, y0, y1, ("crew_wool", "crew_felt", "crew_felt")[(k + j) % 3], k + j * 9, 3, 0.032, near=j == 0)
        for y in (y0 + 0.03, y1 - 0.03):
            p.box("alu", at(x + 0.415, y, 0.096), (0.72, 0.026, 0.004), 0.001, "alu")
    # At its foot a plate to be kicked, and the rubber that kept the draught out.
    for k in range(3):
        panel(p, at(0, 0, 0.060), 0.42 + k * 2.40, 0.42 + (k + 1) * 2.40, 0.17, 0.84, "crew_top", seed=k)
    p.box("rubber", at(3.98, 0.085, 0.03), (7.9, 0.15, 0.05), 0.01, "rubber")
    step = 2 * math.pi * PITCH / TOOTH
    line, first = [(7.86, 0.0), (0.44, 0.0)], int((0.50 - DRIVEN) / step)
    for k in range(first, int((7.78 - DRIVEN) / step) + 1):
        x = DRIVEN + k * step
        line += [(x - step * 0.31, -0.225), (x - step * 0.15, -0.277), (x + step * 0.15, -0.277), (x + step * 0.31, -0.225)]
    p.slab("steel", at(0, 1.06, 0, 0, -90), line, 0.11, 0.004, edge="steel")
    for y in (0.945, 1.175):
        p.box("crew_frame", at(4.15, y, 0.10), (7.4, 0.07, 0.24), 0.006, "crew_frame")
    # A ladder up it, for whoever greased all that.
    for x in (3.41, 3.81):
        p.box("alu", at(x, 7.9, 0.400), (0.014, 13.2, 0.050), 0.002, "alu")
        for y in (*[g + 0.0 for g in girders], 1.75, 14.2):
            p.box("alu", at(x, y, 0.27 if y not in girders else 0.35), (0.012, 0.050, 0.24 if y not in girders else 0.08), 0.002, "alu")
    for k in range(44):
        p.tube("steel", (3.41, 1.45 + k * 0.30, 0.400), (3.81, 1.45 + k * 0.30, 0.400), 0.011, 8)
    return p.done()


# --- the crew's own lock --------------------------------------------------------------------------------------

def way(grow=0.0):
    return moved(rounded(WIDE + grow * 2, HIGHT + grow * 2, CORNER + grow, 7), 0, HIGHT / 2)


def frame(p, mat, x, deep, grow, soft=0.004):
    """A solid ring round the way through, standing across x."""
    pierced(p, mat, at(x, 0, 0, 90), moved(rounded(WIDE + grow * 2, HIGHT + grow + 0.14, CORNER + grow * 0.6, 7), 0, (HIGHT + grow - 0.14) / 2), [way()], deep, soft, mat)


def room():
    """Six metres between two doors, for two people in suits, and what they needed while the air went or came."""
    p, r = Raw("LockRoom"), random.Random(4)
    x0, x1 = INNER + 0.16, OUTER - 0.16
    # A grating, and under it the pan, with a century of what fell off their boots.
    p.box("cast_dark", at((x0 + x1) / 2, -0.40, 0), (x1 - x0 + 0.6, 0.06, HALF * 2 + 0.2), 0)
    for s in (-1, 1):
        p.box("cast_dark", at((x0 + x1) / 2, -0.23, s * (HALF + 0.03)), (x1 - x0 + 0.6, 0.40, 0.06), 0)
    rows = [[p.bm.verts.new((x0 + (x1 - x0) * k / 26, -0.36 + 0.13 * max(0.0, 1 - (z / 1.5) ** 2) * (0.6 + 0.4 * r.random()) + 0.02 * r.random(), z)) for z in [-1.5 + 3.0 * j / 12 for j in range(13)]] for k in range(27)]
    for a, b in zip(rows, rows[1:]):
        for j in range(12):
            f = p.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            f.material_index, f.smooth = p._slot("dust"), True
            p.inward.append((f, Vector((3.4, 40, 0))))
    for k in range(4):
        a, b = x0 + (x1 - x0) * k / 4 + 0.006, x0 + (x1 - x0) * (k + 1) / 4 - 0.006
        for s in (-1, 1):
            z, wide = s * 0.750, 1.468
            for u in (-1, 1):
                p.box("steel", at((a + b) / 2, -0.022, z + u * wide / 2), (b - a, 0.044, 0.008), 0, "steel")
                p.box("steel", at((a + b) / 2 + u * (b - a) / 2, -0.022, z), (0.008, 0.044, wide), 0, "steel")
            for j in range(n := round((b - a) / 0.055)):
                p.box("steel", at(a + (b - a) * (j + 0.5) / n, -0.020, z), (0.005, 0.040, wide), 0)
            for j in range(1, 8):
                p.box("steel", at((a + b) / 2, -0.008, z - wide / 2 + wide * j / 8), (b - a, 0.010, 0.006), 0)
        for x in (a + 0.30, b - 0.30):  # a clip over the crack holds two of them down, bolted through to the bearer
            p.box("steel", at(x, 0.0, 0), (0.050, 0.005, 0.150), 0.0015, "steel")
            for v in (-0.050, 0.050):  # flat heads: what is dragged through here must not catch on them
                p.lathe("steel", at(x, 0.0025, v), [(0.0150, 0), (0.0142, 0.0010), (0.0090, 0.0010), (0.0080, 0.0042), (0, 0.0044)], 8)
    for x in (INNER, OUTER):
        p.box("cast_dark", at(x, -0.10, -1.2), (0.30, 0.12, 5.2), 0.004, "cast_dark")
    # Its walls: rubber at the foot, a hard dado, thin panels over that; a nose with the lamp under it where the wall turns into the ceiling.
    m, a, cuts = (x0 + x1) / 2, x1 - x0, [x0 + (x1 - x0) * k / 3 - (x0 + x1) / 2 for k in range(4)]
    for s in (-1, 1):
        w = at(m, 0, s * HALF, 180 if s > 0 else 0)
        p.box("shadow", w @ at(0, OVER / 2, -0.12), (a, OVER + 0.2, 0.06), 0)
        p.box("rubber", w @ at(0, 0.055, -0.012), (a, 0.170, 0.030), 0.004, "rubber")
        strake(p, w, -a / 2, a / 2, 0.152, 0.026, 0.012), strake(p, w, -a / 2, a / 2, 1.020, 0.030, 0.012)
        strake(p, w, -a / 2, a / 2, 2.330, 0.026, 0.012)
        for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
            panel(p, w, u, v, 0.168, 1.004, "crew_slate" if (k + s) % 4 else "crew_grey", seed=k + 7 * s)
            panel(p, w, u, v, 1.037, 2.316, "crew_cream", seed=k + 9 * s)
            panel(p, w, u, v, 2.345, 2.640, "crew_grey", seed=k)
            if k:
                stile(p, w, u, 0.165, 2.64, 0.020, 0.008)
        nose = [(-0.05, 2.650), (0.060, 2.650), (0.088, 2.672), (0.088, 2.790), (-0.05, 2.790)]
        skin(p, "alu", [[w @ Vector((x, v, u)) for u, v in nose] for x in (-a / 2, a / 2)])
        for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
            p.box("strip" if (s, k) != (1, 2) else "strip_dead", w @ at((u + v) / 2, 2.6485, 0.030), (v - u - 0.16, 0.005, 0.036), 0.001)
    p.box("shadow", at(m, OVER + 0.12, 0), (a, 0.06, HALF * 2 + 0.3), 0)
    c = at(m, OVER, 0, 0, -FACE)
    for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
        panel(p, c, u, v, -1.40, 1.40, "crew_cream" if k != 1 else "crew_grey", seed=k + 30)
    louvre(p, c, 0.0, 0.0, 1.10, 0.80, 14)
    # The ends, and a ring each side of each door for it to seat on.
    for x, out in ((INNER, 1), (OUTER, -1)):
        pierced(p, "crew_grey", at(x + out * 0.19, 0, 0, 90), [(HALF + 0.1, OVER + 0.1), (-HALF - 0.1, OVER + 0.1), (-HALF - 0.1, -0.14), (HALF + 0.1, -0.14)], [way(0.02)], 0.12, 0.004, "crew_grey")
        frame(p, "crew_frame", x + out * 0.27, 0.09, 0.13)
        pierced(p, "rubber", at(x + out * 0.105, 0, 0, 90), way(0.055), [way(0.012)], 0.055, 0.010, "rubber")
        for z, y in [(s_ * (WIDE / 2 + 0.075), 0.30 + j * 0.31) for s_ in (-1, 1) for j in range(7)] + [(-0.60 + j * 0.30, HIGHT + 0.070) for j in range(5)]:
            p.lathe("steel", at(x + out * 0.315, y, z, 0, 0, -90 * out), [(0.021, -0.002), (0.021, 0.004), (0.0125, 0.005), (0.0125, 0.015), (0.0105, 0.017), (0, 0.017)], 6)
    frame(p, "crew_cream", INNER - 0.35, 0.46, 0.30, 0.006)  # from where the sleeve in the wall itself leaves off
    frame(p, "crew_frame", OUTER + 0.36, 0.52, 0.22, 0.006)
    # The one shaft that works both doors, all along the wall the wheels are on, and through both ends.
    p.lathe("steel", at((INNER + OUTER) / 2, 0.44, HALF - 0.15, 0, 0, 90), [(0, -3.6), *((0.028, v) for v in (-3.6, -2.70, -1.25, -0.5, 0.5, 1.25, 2.70, 3.6)), (0, 3.6)], 16)
    for x in (0.75, 2.2, 3.45, 4.7, 6.15):
        w = at(x, 0.44, HALF, 180)
        loft(p, "crew_frame", w, [(0.150, 0.230, 0.018, 0.0), (0.150, 0.230, 0.018, 0.018), (0.090, 0.120, 0.018, 0.034), (0.090, 0.110, 0.030, 0.150), (0.080, 0.100, 0.030, 0.196)], n=4)
        p.lathe("crew_bronze", at(x, 0.44, HALF - 0.15, 0, 0, 90), [(0.028, -0.062), (0.040, -0.060), (0.040, 0.060), (0.028, 0.062)], 16)
        for v in (-0.090, 0.090):
            nut(p, w @ at(0, v, 0.018, 0, FACE), 0.009)
    for x, way_ in ((2.49, -1), (3.11, 1)):  # and goes in at one side of the machine that stands before it, and out at the other: a gland, bolted to its side
        w = at(x - way_ * 0.03, 0.44, HALF - 0.15, 90 * way_)
        loft(p, "crew_frame", w @ at(0, 0, -0.110), [(0.190, 0.190, 0.034, 0.0), (0.190, 0.190, 0.034, 0.104), (0.182, 0.182, 0.030, 0.111)], n=4)  # the casting is round there: a flat for it to sit on
        loft(p, "crew_frame", w, [(0.176, 0.176, 0.030, 0.0), (0.176, 0.176, 0.030, 0.042), (0.168, 0.168, 0.026, 0.046)], n=4)
        p.lathe("crew_frame", w @ at(0, 0, 0.044, 0, FACE), [(0.062, 0.0), (0.056, 0.012), (0.052, 0.050), (0.046, 0.054), (0.029, 0.054)], 24)
        p.lathe("crew_bronze", w @ at(0, 0, 0.096, 0, FACE), [(0.041, 0.0), (0.041, 0.016), (0.038, 0.019), (0.0285, 0.019)], 6)
        for a in (-1, 1):
            for b in (-1, 1):
                nut(p, w @ at(a * 0.064, b * 0.064, 0.044, 0, FACE), 0.0095)
    for x, s in ((INNER + 0.25, 1), (OUTER - 0.25, -1)):  # and out through the wall at either end, by a gland there too
        w = at(x, 0.44, HALF - 0.15, 90 * s)
        p.lathe("crew_frame", w @ at(0, 0, 0, 0, FACE), [(0.068, -0.004), (0.068, 0.010), (0.065, 0.013), (0.046, 0.014), (0.043, 0.044), (0.040, 0.047), (0.029, 0.047)], 24)
        p.lathe("crew_bronze", w @ at(0, 0, 0.046, 0, FACE), [(0.037, 0.0), (0.037, 0.014), (0.034, 0.017), (0.0285, 0.017)], 6)
        for a in range(4):
            nut(p, w @ at(0, 0, 0.013, 0, 0, 45 + 90 * a) @ at(0.055, 0, 0, 0, FACE), 0.0062)
    # The machine's foot has a lid in it, to get at the taps behind, and its maker's plate above that. (Filler, in reel.py; put here, at 2.80.)
    w = at(2.80, 0.265, HALF - 0.2495, 180, 3.3)
    loft(p, "shadow", w @ at(0, 0, -0.012), [(0.352, 0.232, 0.026, 0.0), (0.352, 0.232, 0.026, 0.0135)], n=4)
    loft(p, "crew_frame", w @ at(0, 0, -0.010), [(0.338, 0.218, 0.022, 0.0), (0.338, 0.218, 0.022, 0.017), (0.330, 0.210, 0.019, 0.020)], n=4)
    for a in (-0.145, 0, 0.145):
        for b in (-0.085, 0.085):
            nut(p, w @ at(a, b, 0.010, 0, FACE), 0.0070)
    p.box("alu", w @ at(0.0, 0.172, 0.0035), (0.108, 0.050, 0.003), 0.0008, "alu")
    mark(p, w @ at(0.0, 0.172, 0.0055), "tag1", 0.040)
    # Over against it, the rail they hung their things on, and what they left.
    p.pipe("steel", [(0.75, 1.86, -HALF), (0.75, 1.86, -HALF + 0.15), (6.1, 1.86, -HALF + 0.15), (6.1, 1.86, -HALF)], 0.017, 0.05, 12)
    for x in (0.75, 6.1):
        p.lathe("steel", at(x, 1.86, -HALF, 0, FACE), [(0.038, 0.0), (0.038, 0.005), (0.018, 0.009)], 16)
    for x in (2.45, 4.35):
        p.box("alu", at(x, 1.86, -HALF + 0.068), (0.020, 0.030, 0.136), 0.002, "alu")
    for k in range(11):
        x = 1.05 + k * 0.48
        p.pipe("steel", [(x, 1.876, -HALF + 0.13), (x, 1.84, -HALF + 0.125), (x, 1.74, -HALF + 0.13), (x, 1.70, -HALF + 0.19), (x, 1.74, -HALF + 0.24)], 0.0055, 0.03, 8)
    for x, low in ((2.01, 0.92), (4.89, 0.72)):  # a line of the kind they clipped themselves on with
        for j in range(3):  # over the hook and down, each turn a little longer than the last and hanging a little wider
            half = [((0.075 + 0.020 * j) * math.sin(math.pi * min(1.0, k / 15)) ** 0.75, 1.709 + 0.004 * j - (1.709 - low + 0.004 * j) * (k / 15)) for k in range(16)]
            line = [Vector((x + s_ * u * (1.0 if s_ < 0 else 0.8), v, -HALF + 0.180 + 0.009 * j + 0.012 * math.sin(v * 9))) for s_, side in ((-1, half), (1, half[-2:0:-1])) for u, v in side]
            p.pipe("strap", [*line, line[0]], 0.0070, 0, 8)
        p.lathe("steel", at(x, low - 0.022, -HALF + 0.190, 0, FACE), [(0.030, -0.006), (0.042, -0.006), (0.042, 0.006), (0.030, 0.006), (0.030, -0.006)], 16)
    x, z = 3.45, -HALF + 0.185  # a long brush for boots, by its loop from a hook, bristles down and worn to a slant
    p.pipe("strap", [(x - 0.004, 1.52, z), (x - 0.035, 1.62, z), (x, 1.712, z), (x + 0.035, 1.62, z), (x + 0.004, 1.52, z)], 0.004, 0.03, 8)
    p.lathe("crew_bronze", at(x, 1.16, z), [(0, -0.20), (0.015, -0.20), (0.0135, 0.10), (0.016, 0.28), (0.020, 0.36), (0.014, 0.385), (0, 0.385)], 14)
    loft(p, "crew_slate", at(x, 0.83, z), [(0.070, 0.270, 0.014, -0.015), (0.070, 0.270, 0.014, 0.015)], n=3)
    for k in range(16):
        for j in range(4):
            p.box("strap", at(x + (j - 1.5) * 0.016, 0.708 + k * 0.0163, z + 0.015 + (0.022 + k * 0.0016) / 2, 0, r.uniform(-7, 7), r.uniform(-9, 9)), (0.010, 0.010, 0.024 + k * 0.0016), 0)
    w = at(m, 0, HALF, 180)
    rail(p, w @ at(1.40, 0, 0, 0, 0, 0), -0.36, 0.36, 1.25), rail(p, w @ at(-1.50, 0, 0), -0.36, 0.36, 1.25)
    mark(p, w @ at(0.0, 1.74, 0), "suits", 0.24)
    mark(p, w @ at(-2.55, 1.96, 0), "h_line", 0.060, 2)
    mark(p, at(m, 0, -HALF) @ at(-2.45, 2.12, 0), "clip", 0.115)
    mark(p, at(m, 0, -HALF) @ at(1.75, 1.36, 0), "hand2", 0.24), 
    # Behind the hooks the suits swung, each about its own, as long as there was anybody to hang one up.
    q = at(0, 0, -HALF)
    for k, x, y in ((1, 1.53, 1.330), (2, 2.49, 1.318), (3, 2.97, 1.336), (4, 4.41, 1.326)):
        mark(p, q @ at(x, y, 0), f"swung{k}", 0.540)
    # At the foot of the walls dust, and the black of boots, by the hooks and by the bench rails.
    for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
        mark(p, w @ at((u + v) / 2, 0.2130, 0.0002), f"settled{k + 1}", 0.088), mark(p, at(m, 0, -HALF) @ at((u + v) / 2, 0.2130, 0.0002), f"settled{(k + 1) % 3 + 1}", 0.088)
    for x, y, high, name in ((1.62, 0.262, 0.165, "booted1"), (3.02, 0.270, 0.175, "booted2"), (4.62, 0.258, 0.160, "booted3")):
        mark(p, q @ at(x, y, 0.0004), name, high)
    mark(p, w @ at(1.44, 0.262, 0.0004), "booted4", 0.165)
    # Under the sign, what they went through aloud, on a plate; and what they ticked it with, on its string.
    c = w @ at(0.012, 1.372, 0, 0, 0, 0.8)
    p.box("crew_cream", c @ at(0, 0, 0.0015), (0.316, 0.262, 0.004), 0.0012, "crew_cream")
    mark(p, c @ at(0, 0, 0.0036), "before_out", 0.250)
    for a in (-0.150, 0.150):
        for b in (-0.123, 0.123):
            p.lathe("steel", c @ at(a, b, 0.0035, 0, FACE), [(0.0055, 0.0), (0.0045, 0.0018), (0, 0.0012)], 8)
    line = [(0.150, 0.123, 0.0065), (0.163, 0.110, 0.008), (0.172, 0.040, 0.007), (0.176, -0.060, 0.007), (0.178, -0.160, 0.007), (0.179, -0.206, 0.0075)]
    p.pipe("rope", [c @ Vector(v) for v in line], 0.0013, 0.01, 5)
    p.lathe("mill_yellow", c @ at(0.1795, -0.268, 0.0072, 0, 0, 1.5), [(0, -0.052), (0.0040, -0.040), (0.0040, 0.062), (0, 0.062)], 6)
    p.lathe("shadow", c @ at(0.1795, -0.268, 0.0072, 0, 0, 1.5), [(0, -0.059), (0.0014, -0.0535), (0.0016, -0.049)], 6)
    return p.done()


def door():
    """A slab that slides across x. Both faces are the same: a pressed sheet, a round pane in a bolted ring, a bar to lean on, and rubber all round."""
    p, w, h = Raw("LockDoor"), WIDE + 0.24, HIGHT + 0.16
    pane = lambda d: moved(rounded(d, d, d / 2 - 0.001, 12), 0, 1.62)  # noqa: E731
    body = moved(rounded(w, h, CORNER + 0.10, 7), 0, h / 2 - 0.02)
    pierced(p, "crew_slate", at(0, 0, 0, 90), body, [pane(0.44)], 0.104, 0.004, "crew_slate")
    p.box("crew_glass", at(0, 1.62, 0), (0.024, 0.46, 0.46), 0)
    for s in (-1, 1):
        q = at(0, 0, 0, 90 * s) @ at(0, 0, 0.052)
        field = moved(rounded(WIDE - 0.12, HIGHT - 0.14, CORNER - 0.04, 7), 0, HIGHT / 2)
        pierced(p, "crew_rust_paint", q @ at(0, 0, 0.004), field, [pane(0.62)], 0.012, 0.003, "crew_rust_paint")
        for y in (0.34, 0.62, 0.90, 2.12):  # swages, to keep it flat
            loft(p, "crew_rust_paint", q @ at(0, y, 0.009), [(WIDE - 0.52, 0.120, 0.058, 0.0), (WIDE - 0.57, 0.070, 0.034, 0.013)], n=5)
        ring = [(0.220, -0.02), (0.220, 0.014), (0.230, 0.022), (0.290, 0.022), (0.300, 0.012), (0.300, 0.004)]
        p.lathe("steel", q @ at(0, 1.62, 0, 0, FACE), ring, 44)
        for k in range(12):
            nut(p, q @ at(0, 1.62, 0, 0, 0, k * 30 + 15) @ at(0.262, 0, 0.022, 0, FACE), 0.0085)
        p.lathe("rubber", q @ at(0, 1.62, 0, 0, FACE), [(0.196, -0.036), (0.196, 0.004), (0.206, 0.010), (0.222, 0.010)], 40)
        for x in (-0.52, 0.52):
            loft(p, "alu", q @ at(x, 1.16, 0.008), [(0.090, 0.060, 0.012, 0.0), (0.090, 0.060, 0.012, 0.008), (0.030, 0.026, 0.009, 0.014), (0.026, 0.022, 0.009, 0.052)], n=3)
        loft(p, "tag_red", q @ at(-0.62, 1.16, 0.066, 90), [(0.018, 0.026, 0.007, 0.0), (0.026, 0.036, 0.011, 0.014), (0.026, 0.036, 0.011, 1.226), (0.018, 0.026, 0.007, 1.240)], n=4)
        mark(p, q @ at(0.0, 1.93 + 0.19, 0.022), "two", 0.075)
        mark(p, q @ at(0.30, 0.36, 0.010), "kick", 0.22)
        line = [Vector((x, y, 0)) for x, y in moved(rounded(w - 0.050, h - 0.050, CORNER + 0.075, 9), 0, h / 2 - 0.02)]
        p.pipe("rubber", [q @ v for v in [*line, line[0]]], 0.012, 0, 8)
    return p.done()


# --- the whole of it, as it is baked --------------------------------------------------------------------------

STANDS = {
    "Lock": [at()], "LockEnd": [at(0, 0, 10.0)], "CrewDoor": [at(0, 0, 10.05)], "LeafBack": [at(0, 0, 40)],
    "LockRoom": [at(30, 0, 0)], "LockDoor": [at(60, 0, 0)],
}
MOVES = ("CrewDoor", "LockDoor")


def eyes(name=None):
    if name is None:
        return [v for n in STANDS if n not in MOVES for v in eyes(n)]
    out = {"Lock": [(x, y, z) for x in (-7.6, -4, 0, 4, 7.6) for y in (0.5, 1.7, 3.0) for z in [0.5 + k * 1.5 for k in range(7)]] + [(x, y, z) for x in (-5, 0, 5) for y in (6, 10) for z in (1, 5, 9)] + [(x, y, z) for x in (-6, -3, 0, 3, 6) for y in (0.5, 1.7) for z in (-10, -6, -2.5)],
           "LockEnd": [(x, y, z) for x in (-7.6, -4, -1.2, 0, 1.2, 4, 7.6) for y in (0.4, 1.7, 3.0, 7) for z in (-9, -5, -2, -0.9)] + [(x, y, z) for x in (-1.2, 0, 1.2) for y in (0.5, 1.7) for z in (0.3, 1.2)],
           "LeafBack": [(x, y, z) for x in (-6, -2, 0.6, 3.6, 7, 9) for y in (0.4, 1.7, 3.2, 6, 10) for z in (0.7, 1.4, 3, 8)],
           "LockRoom": [(x, y, z) for x in [-1.4 + k * 0.55 for k in range(19)] for y in (0.35, 1.1, 1.75, 2.35) for z in (-1.1, 0, 1.1)]}[name]
    return [STANDS[name][0] @ Vector(v) for v in out]


def draw():
    """Every piece, and each of them set down by itself."""
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/airlock.json").read_text()).items()})
    bay(), bay_end(), crew_door(), leaf_back(), room(), door()
    anodised()
    put, obs = shapes.TO_BLENDER, {n: bpy.data.objects[n] for n in STANDS}
    for name, ob in obs.items():  # weigh the normals before anything is thrown away
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
        ob.matrix_world = put @ STANDS[name][0] @ put.inverted()
    return obs


def main(out):
    obs = draw()
    known(obs.values())
    bpy.context.view_layer.update()
    keep = ("strip", "mark", "crew_glass", "sun_stop")
    for name, ob in obs.items():
        fit.settle_marks([ob])
        only_seen([ob], round_about(ob) if name in MOVES else [shapes.TO_BLENDER @ v for v in eyes(name)], keep=keep, backs=False)
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=0.0)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
