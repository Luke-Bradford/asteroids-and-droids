"""The deck of the Parasol: the stem that carries her shade, the plating round it, the side the light goes over, the linen room, the lock drum
and what the shade is held by.

    blender --background --python tools/blender/parasol_deck.py -- parasol_deck.blend [quick]

Up is towards the sun, and what stands in the open is lit by one moving patch of it. Everything is where mill/mill_parasol_room.gd and
mill/mill_parasol.gd have it: nothing drawn here stands further in the way than their boxes do. What turns with the shade is a piece of its own.
Nothing here ever had air round it or water on it. What a hundred years did is the sun's doing, and gloves', and boots'.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
from fit import Raw, grab_rail, loom, mark, nut, plating, quilt, run  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bezel, clamp, curve, flex, hoop, lifting_eye, loft, pierced, rounded, screws, shell, skin, tub, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

# As in mill_parasol_room.gd and mill_parasol.gd.
TUBE, COLLAR, MAST, CROWN = 0.62, 1.0, 0.45, 2.6
GAP = 0.035  # two fingers
HOUSE = (1.92, 2.3, 0.2)
BAY = 34.4 / 10  # of the ward's outside wall, up to the door
LONG = 53.4 / 12  # one length of the mast
BOOM = 2.0  # and of a boom
MAGNETS = 20


def bead(p, a, b, wide=0.011, mat="para_dark", seed=1, up_=(0, 1, 0), step=0.045):
    """A weld laid by hand from a to b: rounded, rippled, and not quite straight."""
    a, b, o, q = Vector(a), Vector(b), Vector(up_), random.Random(seed)
    way = (b - a).normalized()
    side, n = way.cross(o), max(2, round((b - a).length / step))
    rows = []
    for k in range(n + 1):
        w, m = wide * q.uniform(0.84, 1.14), a.lerp(b, k / n) + side * q.uniform(-0.0022, 0.0022)
        rows.append([m + side * x * w + o * y for x, y in ((-1.0, -0.004), (-0.62, 0.0044), (0.0, 0.0068 * q.uniform(0.8, 1.1)), (0.62, 0.0044), (1.0, -0.004))])
    skin(p, mat, rows)


def around(line, r, sides=7):
    """Rings of points about a line, for skin()."""
    line, side, out = [Vector(c) for c in line], None, []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if side is None else side
        side = (side - way * side.dot(way)).normalized()
        o = way.cross(side)
        out.append([c + (side * math.cos(h * math.tau / sides) + o * math.sin(h * math.tau / sides)) * r for h in range(sides)])
    return out


def wrap(p, name, high, r, y, yaw, turn=0.0, cuts=8):
    """A mark laid round a drum of radius r that stands along y: `yaw` as for at(), so that 0 faces +z. `turn`: only 0 or 90."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, tall = (high * shape, high) if not turn else (high, high * shape)
    slot, laid = p._slot("mark"), p.bm.faces.layers.int.get("laid")
    def spot(s, b):
        a = math.radians(yaw) + s * wide / r
        return p.bm.verts.new(Vector((math.sin(a) * (r + 0.0025), y + b * tall, math.cos(a) * (r + 0.0025))))
    for k in range(cuts):
        a, b = k / cuts, (k + 1) / cuts
        f = p.bm.faces.new([spot(a - 0.5, -0.5), spot(b - 0.5, -0.5), spot(b - 0.5, 0.5), spot(a - 0.5, 0.5)])
        f.material_index, f.smooth = slot, True
        f[laid] = 1
        c = f.calc_center_median()
        p.inward.append((f, Vector((c.x * 9, c.y, c.z * 9))))
        for l, (s, d) in zip(f.loops, ((a, 0), (b, 0), (b, 1), (a, 1))):
            s, d = (s, d) if not turn else (d, 1 - s)
            l[p.marked].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * d)


def cable(p, points, r=0.008, mat="cable", sides=7, step=0.08):
    line = curve(points, step)
    skin(p, mat, around(line, r, sides))


def tape(p, w, x, wide, line, thick=0.0025):
    """Webbing, flat, along `line` (y and z, each at `x`)."""
    rows = []
    for k, (y, z) in enumerate(line):
        a, b = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        n = Vector((0, b[1] - a[1], a[0] - b[0])).normalized() * thick
        rows.append([w @ v for v in (Vector((x - wide / 2, y, z)), Vector((x + wide / 2, y, z)), Vector((x + wide / 2, y, z)) + n, Vector((x - wide / 2, y, z)) + n)])
    skin(p, "webbing", rows)


def tag(p, where, name, high, wide=None):
    """A plate with words on it, screwed down at its corners."""
    shape = fit.MARKS[name][4]
    w, h = high * shape + 0.02, high + 0.02
    shell(p, "alu", where @ at(0, 0, 0.0015), (w, h, 0.003), 0.006, 0.0008)
    mark(p, where @ at(0, 0, 0.003), name, high)


# --- the stem ------------------------------------------------------------------------------------

def stem_foot():
    """What does not turn: a cast shoe welded to her deck, a drum with eight webs down its foot, a dish, and on the dish a ring of magnets, each
    wound by itself, with open air between them."""
    p = Raw("StemFoot")
    w = at()
    p.lathe("para_frame", w, [(TUBE, 0.0), (1.02, 0.0), (1.02, 0.030), (0.985, 0.042), (0.70, 0.046), (0.655, 0.075), (TUBE, 0.14)], 40)
    for k in range(24):
        nut(p, w @ at(yaw=k * 15 + 7.5) @ at(0.90, 0.040, 0), 0.017)
    p.lathe("para_pale", w, [(TUBE, 0.10), (TUBE, 1.10), (TUBE - 0.012, 1.112), (TUBE - 0.012, 1.128), (TUBE, 1.14), (TUBE, 2.12), (0.63, 2.16)], 44)
    for y in (0.62, 1.66):  # the two hoops that the drum was rolled round
        p.lathe("para_pale", w, [(TUBE - 0.002, y - 0.036), (TUBE + 0.016, y - 0.030), (TUBE + 0.016, y + 0.030), (TUBE - 0.002, y + 0.036)], 44)
    for k in range(8):
        pierced(p, "para_frame", w @ at(yaw=k * 45 + 22.5) @ at(TUBE - 0.01, 0.045, 0), [(0, 0), (0.30, 0), (0.30, 0.030), (0.06, 0.42), (0, 0.42)], [], 0.022, 0.006)
    # The dish, the iron ring in it, and the cable that goes round behind the magnets.
    p.lathe("para_frame", w, [(0.60, 2.10), (0.66, 2.12), (0.80, 2.22), (0.975, 2.36), (0.985, 2.38), (0.985, 2.455), (0.965, 2.470), (0.72, 2.470), (0.70, 2.44), (0.60, 2.40)], 48)
    p.lathe("para_iron", w, [(0.735, 2.465), (0.955, 2.465), (0.955, 2.500), (0.735, 2.500)], 48)
    p.lathe("para_pale", w, [(0.60, 2.39), (0.60, 2.44), (0.40, 2.52), (0.0, 2.52)], 32)
    hoop(p, "cable", w @ at(y=2.515), 0.700, 0.017, 40, 8)
    hoop(p, "cable_pale", w @ at(y=2.548), 0.695, 0.011, 40, 7)
    q = random.Random(4)
    for k in range(MAGNETS):
        m = w @ at(yaw=k * 360 / MAGNETS + 9) @ at(0.845, 2.50, 0)
        p.box("para_iron", m @ at(0, 0.006, 0), (0.190, 0.012, 0.176), 0.003)
        loft(p, "para_copper", m @ up(0, 0.012), [(0.168, 0.152, 0.030, 0.0), (0.176, 0.160, 0.034, 0.014), (0.176, 0.160, 0.034, 0.150), (0.168, 0.152, 0.030, 0.164)], n=4)
        for y in (0.050, 0.120):
            loft(p, "strap", m @ up(0, y), [(0.180, 0.164, 0.036, 0.0), (0.180, 0.164, 0.036, 0.016)], n=4)
        loft(p, "para_iron", m @ up(0, 0.170), [(0.186, 0.170, 0.010, 0.0), (0.186, 0.170, 0.010, 0.072), (0.178, 0.162, 0.010, 0.080)], n=2)
        for a in (-1, 1):
            p.tube("steel", m @ Vector((0.082 * a, 0.0, 0.074 * -a)), m @ Vector((0.082 * a, 0.185, 0.074 * -a)), 0.006, 7)
        s = q.uniform(-0.02, 0.02)
        cable(p, [m @ Vector(v) for v in ((-0.086, 0.05, 0.02), (-0.112, 0.052, 0.02 + s), (-0.130, 0.036, 0.05 + s), (-0.146, 0.020, 0.09))], 0.006, "cable_red" if k % 5 == 2 else "cable", 6, 0.03)
        if k in (3, 8, 14):  # the ones somebody shimmed up by hand to get all of them level
            p.box("alu", m @ at(0.02, -0.003, 0.0), (0.215, 0.006, 0.12), 0.001)
    # What feeds them comes up the side of the drum, in the dark side of it, out of a duct in the deck.
    a = 8
    for k, (t, r, m) in enumerate(((a, 0.021, "cable"), (a + 5, 0.021, "cable"), (a + 9.4, 0.015, "cable_pale"), (a + 13, 0.012, "cable"))):
        n = w @ at(yaw=-t)
        p.pipe(m, [n @ Vector(v) for v in ((1.16, 0.024, 0.0), (0.74, 0.030, 0.0), (0.665, 0.30, 0), (0.655, 1.9, 0), (0.70, 2.10, 0), (0.93, 2.30, 0), (0.998, 2.40, 0), (0.985, 2.50, 0), (0.72, 2.53, 0))], r, 0.08, 9)
    for y in (0.42, 0.88, 1.36, 1.88):
        n = w @ at(yaw=-a - 6.5) @ at(TUBE + 0.004, y, 0, 90)
        shell(p, "steel", n @ at(0, 0, 0.058), (0.215, 0.030, 0.004), 0.004, 0.001)
        for s in (-1, 1):
            p.box("steel", n @ at(s * 0.106, 0, 0.028), (0.004, 0.030, 0.060), 0.001)
    # A step let in, a rail to hold on by, the plate that says what must not be done, and where the hand went, once a watch.
    for yaw, y in ((62, 1.38), (118, 1.38)):
        grab_rail(p, w @ at(yaw=yaw) @ at(0, y, TUBE), 0.52, "tag_red", 0.07)
    wrap(p, "crown", 0.16, TUBE, 1.62, 150)
    wrap(p, "stem", 0.17, TUBE, 1.27, 151)
    wrap(p, "scuff1", 0.26, TUBE, 0.36, 205)
    wrap(p, "scuff3", 0.24, TUBE, 0.30, 128)
    return p.done()


def stem_ring():
    """What turns, and touches nothing: the black ceramic in its carrier, the skirt of copper, and the webs that take the weight to the mast."""
    p = Raw("StemRing")
    y = 2.745 + GAP
    p.lathe("para_glaze", at(), [(0.715, y + 0.004), (0.725, y), (0.975, y), (0.985, y + 0.010), (0.985, y + 0.070), (0.715, y + 0.070)], 56)
    for k in range(12):  # it was cast in twelve, and each is held by a clip
        n = at(yaw=k * 30 + 4)
        p.box("para_iron", n @ at(0.85, y + 0.0355, 0), (0.274, 0.0725, 0.004), 0)
        p.box("steel", n @ at(0.992, y + 0.055, 0), (0.012, 0.070, 0.034), 0.003)
        nut(p, n @ at(0.998, y + 0.076, 0, 0, 0, -90), 0.006)
    p.lathe("alu", at(), [(0.690, y + 0.066), (1.000, y + 0.066), (1.000, y + 0.105), (0.955, y + 0.112), (0.700, y + 0.112)], 56)
    p.lathe("para_copper", at(), [(0.955, y + 0.108), (0.990, y + 0.112), (0.990, y + 0.480), (0.984, y + 0.486), (0.966, y + 0.486), (0.962, y + 0.480), (0.962, y + 0.120)], 64)
    p.lathe("alu", at(), [(0.940, y + 0.470), (1.000, y + 0.470), (1.000, y + 0.512), (0.985, y + 0.520), (0.930, y + 0.520), (0.925, y + 0.500)], 56)
    for k in range(3):  # where the skirt was joined, and pinned so that it can grow
        n = at(yaw=k * 120 + 40)
        p.box("para_copper", n @ at(0.995, y + 0.29, 0), (0.008, 0.34, 0.07), 0.002)
        for a in range(5):
            for s in (-1, 1):
                nut(p, n @ at(0.998, y + 0.155 + a * 0.068, s * 0.021, 0, 0, -90), 0.0048)
    # The cone up to the mast is open: six webs with holes in them, a hoop at each end.
    p.lathe("para_mast", at(), [(MAST, 3.02), (MAST + 0.03, 3.025), (MAST + 0.03, 3.40), (MAST + 0.012, 3.44), (MAST, 3.45)], 40)
    p.lathe("para_mast", at(), [(0.700, y + 0.10), (0.735, y + 0.105), (0.735, y + 0.150), (0.70, y + 0.155)], 48)
    for k in range(12):
        holes = [[(0.14 + a, 0.17 + b) for a, b in rounded(0.10, 0.12, 0.045, 4)], [(0.32 + a, 0.12 + b) for a, b in rounded(0.12, 0.08, 0.035, 4)]]
        pierced(p, "para_mast", at(yaw=k * 30 + 15) @ at(MAST + 0.005, y + 0.108, 0), [(0, 0), (0.50, 0), (0.50, 0.12), (0.42, 0.20), (0.10, 0.40), (0, 0.46)], holes, 0.012, 0.003)
    p.lathe("shadow", at(), [(0.0, 2.93), (0.46, 2.93), (0.46, 3.02), (0, 3.02)], 24)
    return p.done()


def stem_shoes():
    """The two shoes of magnets that the drag lifts round the skirt. They are drawn down, and are moved up when the lever goes over."""
    p = Raw("StemShoes")
    for s in (0, 1):
        n = at(yaw=s * 180 - 38)
        rings = []
        for a in range(-7, 8):
            c = n @ at(yaw=a * 2.6)
            rings.append([c @ Vector((r, h, 0)) for r, h in ((1.012, 2.50), (1.012, 2.70), (1.020, 2.71), (1.074, 2.71), (1.082, 2.70), (1.082, 2.50), (1.074, 2.49), (1.020, 2.49))])
        skin(p, "para_iron", rings)
        for a in (-13, 0, 13):
            c = n @ at(yaw=a) @ at(1.086, 2.60, 0, 90)
            loft(p, "para_copper", c, [(0.15, 0.12, 0.03, -0.004), (0.15, 0.12, 0.03, 0.030), (0.14, 0.11, 0.026, 0.036)], n=4)
            loft(p, "para_iron", c, [(0.07, 0.05, 0.008, 0.0), (0.07, 0.05, 0.008, 0.044)], n=2)
        for a in (-9, 9):  # the rods they ride up on, and the bell crank below
            c = n @ at(yaw=a)
            p.tube("steel", c @ Vector((1.05, 1.98, 0)), c @ Vector((1.05, 2.50, 0)), 0.014, 10)
        p.box("para_frame", n @ at(1.05, 1.99, 0), (0.05, 0.05, 0.42), 0.010)
        run_ = [n @ Vector(v) for v in ((1.05, 1.96, 0), (1.05, 1.86, 0))]
        p.tube("steel", *run_, 0.012, 9)
    return p.done()


def stem_guides():
    """What the shoes ride in, on the foot: this stays."""
    p = Raw("StemGuides")
    for s in (0, 1):
        n = at(yaw=s * 180 - 38)
        for a in (-9, 9):
            c = n @ at(yaw=a)
            p.lathe("alu", c @ at(1.05, 0, 0), [(0.0145, 2.16), (0.030, 2.16), (0.030, 2.30), (0.0145, 2.30)], 14)
            pierced(p, "para_frame", c @ at(0.70, 2.17, 0), [(0, 0), (0.325, 0), (0.325, 0.11), (0.19, 0.11), (0, -0.02)], [], 0.016, 0.004)
        # The rod down to the deck, and along it, under its own cover, to the lever.
        p.tube("steel", n @ Vector((1.05, 0.05, 0)), n @ Vector((1.05, 1.88, 0)), 0.013, 9)
        for y in (0.56, 1.30):
            pierced(p, "para_frame", n @ at(TUBE - 0.01, y, 0, 0, 90), [(0, -0.03), (0.44, -0.022), (0.46, 0), (0.44, 0.022), (0, 0.03)], [[(0.44 + 0.0145 * math.cos(t), 0.0145 * math.sin(t)) for t in (k * math.tau / 10 for k in range(10))]], 0.014, 0.003)
        p.box("para_frame", n @ at(1.05, 0.045, 0), (0.12, 0.09, 0.09), 0.014)
    return p.done()


LEVER = Vector((1.9, 0.81, -2.4))


def lever_post():
    """What the lever stands in: a welded pedestal with a slot for it to go over in. Its middle is the lever's."""
    p = Raw("LeverPost")
    y = -LEVER.y
    p.box("steel", at(0, y + 0.012, 0), (0.42, 0.024, 0.42), 0.006)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, at(a * 0.172, y + 0.024, b * 0.172), 0.013)
    top = y + 0.024 + 0.712
    low = y + 0.024
    for s in (-1, 1):  # two cheeks of plate and a folded cover between them
        cheek = [(-0.160, 0.0), (0.160, 0.0), (0.160, 0.690), (0.138, 0.712), (-0.138, 0.712), (-0.160, 0.690)]
        pierced(p, "para_frame", at(s * 0.142, low, 0, 90), cheek, [[(a, 0.35 + b) for a, b in rounded(0.105, 0.17, 0.045, 5)]], 0.014, 0.004)
        for z in (-0.10, 0.10):
            for h in (0.055, 0.655):
                nut(p, at(s * 0.149, low + h, z, 0, 0, -90 * s), 0.009)
        bead(p, (s * 0.151, low, -0.150), (s * 0.151, low, 0.150), 0.008, "para_frame", 4 + s)
    rows = []
    for z, h in ((-0.150, 0.0), (-0.150, 0.225), (-0.148, 0.230), (-0.148, 0.686), (-0.134, 0.711), (0.134, 0.711), (0.148, 0.686), (0.148, 0.230), (0.150, 0.225), (0.150, 0.0)):
        rows.append([Vector((x, low + h, z)) for x in (-0.134, 0.134)])
    skin(p, "para_pale", [[r_[k] for r_ in rows] for k in (0, 1)])
    # The slot runs the way the lever goes, which is along z; a yellow gate each end for it to drop in.
    shell(p, "shadow", at(0, top + 0.001, 0, 0, -90), (0.062, 0.265, 0.003), 0.030, 0.0)
    bezel(p, "steel", at(0, top - 0.002, 0, 0, -90), (0.108, 0.302, 0.030), (0.066, 0.262, 0.028), 0.014, 0.004, n=4)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.060, top + 0.018, 0, 0, 0, 90), [(0, -0.018), (0.040, -0.018), (0.040, 0.018), (0, 0.018)], 18)
        p.box("para_frame", at(s * 0.060, top + 0.006, 0), (0.030, 0.030, 0.086), 0.004)
    # Its own words, and its rod away to the stem under a cover.
    tag(p, at(0, y + 0.47, 0.1485), "drag", 0.092)
    tag(p, at(0, y + 0.47, -0.1485, 180), "drag", 0.092)
    for s in (-1, 1):  # the cover comes off by six screws
        for x in (-0.118, 0.118):
            for h in (0.052, 0.290, 0.655):
                nut(p, at(x, low + h, s * 0.1485, 0, FACE * s), 0.0052)
    mark(p, at(0.02, y + 0.12, -0.1512, 180), "scuff1", 0.11)
    return p.done()


def lever_arm():
    """The lever itself: a flat bar out of the slot, and on it a red grip that one hand wore through to the metal. Turns about x."""
    p = Raw("LeverArm")
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.040), (0.046, -0.040), (0.046, 0.040), (0, 0.040)], 22)
    loft(p, "steel", up(), [(0.030, 0.052, 0.006, -0.05), (0.028, 0.050, 0.006, 0.10), (0.022, 0.036, 0.006, 0.31)], n=2)
    p.lathe("alu", at(), [(0, 0.286), (0.026, 0.286), (0.026, 0.302), (0.020, 0.308)], 18)
    p.lathe("para_grip", at(), [(0.017, 0.304), (0.0215, 0.309), (0.0235, 0.335), (0.0215, 0.360), (0.0225, 0.385), (0.0210, 0.410), (0.0225, 0.435), (0.0240, 0.462), (0.0275, 0.476), (0.0285, 0.488), (0.0240, 0.499), (0.012, 0.504), (0, 0.505)], 24)
    p.box("steel", at(0, 0.235, 0.040, 0, -12), (0.010, 0.11, 0.008), 0.002)  # the catch, that a finger lifts
    p.tube("steel", (0, 0.19, 0.022), (0, 0.10, 0.028), 0.004, 6)
    return p.done()


def lever_rod():
    """The cover over the rod between the lever and the foot of the stem, on the deck. Drawn where it lies."""
    p = Raw("LeverRod")
    n = at(yaw=-38 + 0)
    a = n @ Vector((1.05, 0, 0))
    b = Vector((LEVER.x, 0, LEVER.z))
    a, b = (a if (a - b).length < (n @ Vector((-1.05, 0, 0)) - b).length else n @ Vector((-1.05, 0, 0))), b
    long = (b - a).length
    w = aim(a, b)
    skin(p, "para_frame", [[a.lerp(b, t) + (b - a).normalized().cross(Vector((0, 1, 0))) * x + Vector((0, y, 0)) for x, y in ((-0.075, -0.01), (-0.055, 0.030), (-0.030, 0.040), (0.030, 0.040), (0.055, 0.030), (0.075, -0.01))] for t in (0.04, 0.5, 0.94)])
    for t in (0.16, 0.5, 0.84):
        c, s = a.lerp(b, t), (b - a).normalized().cross(Vector((0, 1, 0)))
        p.box("steel", at(c.x, 0.038, c.z, math.degrees(math.atan2(-(b - a).z, (b - a).x)) + 90), (0.19, 0.006, 0.035), 0.002)
        for k in (-1, 1):
            nut(p, at(*(c + s * 0.080 * k + Vector((0, 0.012, 0)))), 0.007)
    return p.done()


def house_post():
    """The post at the open end of the round house: every wall brings its own but the last."""
    p, h = Raw("HousePost"), HOUSE[1]
    p.lathe("para_frame", at(), [(0, 0), (0.072, 0), (0.072, h - 0.02), (0.060, h), (0, h + 0.004)], 18)
    p.lathe("steel", at(), [(0.13, 0), (0.13, 0.014), (0.073, 0.016)], 20)
    p.lathe("strap", at(0, 1.18, 0), [(0.072, -0.13), (0.0765, -0.125), (0.0775, 0.0), (0.0765, 0.125), (0.072, 0.13)], 18)
    for k in range(4):
        nut(p, at(0, 0.014, 0, k * 90 + 45) @ at(0.103, 0, 0), 0.009)
    return p.done()


def pressed_sheet(p, where, w, y0, y1, mat, folds=4, nuts=None, deep=0.010):
    """Thin sheet, w along x, pressed with flat folds from top to bottom so that it stands by itself. It faces +z."""
    n, slot = folds * 7, p._slot(mat)
    row = [(-w / 2 + w * i / n, 0.010 - deep * (min(1.0, max(0.0, (abs(((i / n * folds) % 1.0) - 0.5) * 2 - 0.72) / 0.16)))) for i in range(n + 1)]  # its flats at `where`, its folds in from there
    ys = [y0, y0 + 0.012, (y0 + y1) / 2, y1 - 0.012, y1]
    vs = [[p.bm.verts.new(where @ Vector((x, y, b - 0.010 - (0.005 if j in (0, 4) else 0.0)))) for x, b in row] for j, y in enumerate(ys)]
    for j in range(4):
        for i in range(n):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [(row[i][0], ys[j]), (row[i + 1][0], ys[j]), (row[i + 1][0], ys[j + 1]), (row[i][0], ys[j + 1])])
            p.inward.append((f, where @ Vector((row[i][0], (y0 + y1) / 2, 50))))
    if nuts is not None:
        m = max(2, round(w / 0.22))
        for k in range(m + 1):
            nut(p, where @ at(-w / 2 + 0.11 + k * (w - 0.22) / m, nuts, -0.002, 0, FACE), 0.0055)


CLOTHED = ("HouseSlate", "HouseBare", "HouseCoil")  # what stands where parasol_ground.py hangs cloth: SCREEN there, HOUSE in mill_parasol_deck.gd


def house_wall(name, inside, seed, outside=None):
    """One of the twelve sides of the round house, standing on its own foot. Its outside looks along +z. It keeps the light that comes along the deck
    off the crown, and gives whoever is on watch something to have at their back."""
    p, q = Raw(name), random.Random(seed)
    w, h, d = 1.862, HOUSE[1], HOUSE[2]
    # Outside: two sheets with a lap between them, pressed with long folds so that they stand by themselves.
    # Four sides of it wear cloth instead, laced over the same frame: parasol_ground.py hangs that.
    for y0, y1, z in ((0.07, 1.22, 0.082), (1.18, h - 0.05, 0.088)) if name not in CLOTHED else ():
        pressed_sheet(p, at(0, 0, z), w, y0, y1, "para_pale", 4, y1 - 0.028 if z > 0.085 else y0 + 0.04)
    # The frame of it: a foot along the deck, a cap that hands went along, a post at one end, and two flats up the inside.
    p.box("para_frame", at(0, 0.035, 0), (w, 0.07, d - 0.012), 0.008)
    loft(p, "para_frame", at(-w / 2, h - 0.045, 0, 90), [(d, 0.09, 0.040, 0.0), (d, 0.09, 0.040, w)], n=5)
    p.lathe("para_frame", at(w / 2 + 0.012, 0, 0), [(0, 0), (0.072, 0), (0.072, h - 0.02), (0.060, h), (0, h + 0.004)], 18)
    p.lathe("steel", at(w / 2 + 0.012, 0, 0), [(0.13, 0), (0.13, 0.014), (0.073, 0.016)], 20)
    plating(p, at(0, 0, 0, 180), -w / 2, w / 2, 0.07, h - 0.08, "para_pale", z=0.030, longs=False, seams=(1.2,))
    for x in (-0.62, 0.0, 0.62):
        loft(p, "para_frame", at(x, 0, -0.030, 180) @ up(0, 0.07, 0.022), [(0.050, 0.044, 0.006, 0.0), (0.050, 0.044, 0.006, h - 0.16)], n=2)
    for k in range(3):  # and on the deck, the shoes it is held down by
        x = (k - 1) * 0.62
        for s in (-1, 1):
            p.box("steel", at(x, 0.008, s * 0.125), (0.11, 0.016, 0.075), 0.003)
            nut(p, at(x, 0.016, s * 0.135), 0.011)
    if inside:
        inside(p, at(0, 0, -0.030, 180), q)
    if outside:
        outside(p, at(0, 0, 0.083), q)
    if name in CLOTHED:  # to hold on by from outside
        grab_rail(p, at(0, 1.12, 0.128), 1.3, "para_rail", 0.070)
        for s in (-1, 1):
            p.box("para_frame", at(s * (w / 2 - 0.018), h / 2, 0.090), (0.040, h - 0.09, 0.024), 0.004)
    else:
        mark(p, at(-0.2, 0.33, 0.086), "scuff1", 0.22)
    return p.done()


def in_slate(p, w, q):
    """The slate, on two hooks, with its stub of chalk on a string; and a belt to hold on to while one wrote."""
    f = w @ at(0.0, 1.46, 0.055)
    shell(p, "para_frame", f, (0.98, 0.70, 0.022), 0.02, 0.005)
    shell(p, "para_slate", f @ at(0, 0, 0.010), (0.92, 0.64, 0.010), 0.008, 0.002)
    mark(p, f @ at(0, 0, 0.0155), "slate", 0.58)
    p.box("para_frame", f @ at(0, -0.365, 0.026), (0.62, 0.012, 0.060), 0.003)
    p.box("para_frame", f @ at(0, -0.352, 0.054), (0.62, 0.030, 0.006), 0.002)
    p.lathe("para_chalk", f @ at(0.21, -0.352, 0.026, 8, 0, 90), [(0, -0.026), (0.0065, -0.025), (0.0065, 0.022), (0.0045, 0.027), (0, 0.028)], 9)
    cable(p, [f @ Vector(v) for v in ((0.236, -0.352, 0.026), (0.34, -0.30, 0.050), (0.43, -0.14, 0.055), (0.455, 0.02, 0.020))], 0.0018, "cord", 5, 0.05)
    for s in (-1, 1):
        p.lathe("steel", f @ at(s * 0.40, 0.375, 0, 0, FACE), [(0.012, 0), (0.012, 0.030), (0.020, 0.032), (0.020, 0.036), (0, 0.037)], 12)
        p.box("steel", f @ at(s * 0.40, 0.352, 0.013), (0.030, 0.055, 0.004), 0.001)
    grab_rail(p, w @ at(0, 0.92, 0.046), 1.1, "tag_red", 0.075)
    for k, x in enumerate((-0.66, 0.68)):
        mark(p, w @ at(x, 1.2, 0.002), f"grease{k + 1}", 0.36)


def in_quilt(p, w, q):
    """A blanket tied over the plate, where somebody sat against it, and a shelf no wider than a cup."""
    quilt(p, w, 0, 1.10, 1.56, 1.28, 5, tie=0.42, fat=0.050, z=0.046, deep=0.0, mat="para_quilt", sag=0.02)
    p.box("para_frame", w @ at(0, 0.47, 0.17), (1.30, 0.030, 0.26), 0.008)
    for s in (-1, 1):
        pierced(p, "para_frame", w @ at(s * 0.58, 0.455, 0.045, -90), [(0, 0), (0.24, 0), (0.24, -0.03), (0.04, -0.30), (0, -0.30)], [], 0.012, 0.003)
    loft(p, "para_quilt", w @ up(0.10, 0.486, 0.0) @ at(0, -0.17, 0), [(0.74, 0.24, 0.05, 0.0), (0.78, 0.26, 0.06, 0.018), (0.76, 0.25, 0.06, 0.044), (0.66, 0.18, 0.05, 0.052)], n=5)


def in_board(p, w, q):
    """What the drag and the lamp are fed by. The lamp does not burn."""
    fit.box(p, w @ at(-0.30, 1.42, 0.046), 0.34, 0.46, 0.13, "para_pale", 0, 3, "lamp_dead")
    fit.box(p, w @ at(0.12, 1.32, 0.046), 0.22, 0.26, 0.10, "para_frame", 0, 5)
    loom(p, [w @ Vector(v) for v in ((-0.30, 1.20, 0.10), (-0.30, 0.86, 0.11), (-0.16, 0.52, 0.10), (0.02, 0.30, 0.09), (0.05, 0.075, 0.08))], 6, 5, 0.030, (0.006, 0.013))
    cable(p, [w @ Vector(v) for v in ((0.12, 1.20, 0.09), (0.12, 0.98, 0.10), (-0.05, 0.80, 0.10), (-0.24, 0.72, 0.10))], 0.009, "cable")
    p.lathe("steel", w @ at(0.62, 1.60, 0.10, 0, FACE), [(0.060, -0.052), (0.060, -0.044), (0.022, -0.040), (0.022, 0.0), (0, 0.0)], 18)
    p.lathe("alu", w @ at(0.62, 1.60, 0.10, 0, 60), [(0.02, -0.03), (0.050, -0.02), (0.082, 0.07), (0.086, 0.075), (0.080, 0.075), (0.0, 0.062)], 26)
    p.lathe("lamp_dead", w @ at(0.62, 1.60, 0.10, 0, 60), [(0.076, 0.067), (0.05, 0.073), (0, 0.075)], 24)
    cable(p, [w @ Vector(v) for v in ((0.62, 1.60, 0.07), (0.60, 1.48, 0.06), (0.44, 1.40, 0.06), (0.24, 1.38, 0.09))], 0.006, "cable")
    mark(p, w @ at(-0.30, 1.06, 0.002), "grease3", 0.30)


def in_bare(p, w, q):
    """Nothing was needed here but a rail, and a hook."""
    grab_rail(p, w @ at(0, 1.22, 0.046), 1.42, "tag_red", 0.075)
    c = w @ at(0.34, 1.66, 0.05)
    p.pipe("steel", [c @ Vector(v) for v in ((0, 0.03, -0.05), (0, 0.03, 0.05), (0, 0.07, 0.07))], 0.007, 0.02, 8)
    p.lathe("steel", c @ at(0, 0.074, 0.072), [(0, -0.011), (0.009, -0.007), (0.011, 0.0), (0.009, 0.007), (0, 0.011)], 10)


def in_coil(p, w, q):
    """The same, and a line somebody coiled on the hook; the paint is dull under it, where gloves went to it."""
    grab_rail(p, w @ at(0, 1.22, 0.046), 1.42, "tag_red", 0.075)
    c = w @ at(-0.36, 1.66, 0.05)
    p.pipe("steel", [c @ Vector(v) for v in ((0, 0.03, -0.05), (0, 0.03, 0.05), (0, 0.07, 0.07))], 0.007, 0.02, 8)
    p.lathe("steel", c @ at(0, 0.074, 0.072), [(0, -0.011), (0.009, -0.007), (0.011, 0.0), (0.009, 0.007), (0, 0.011)], 10)
    for k in range(5):
        r = 0.150 + 0.012 * math.sin(k * 2.3)
        line = [c @ Vector((r * math.sin(t) * 0.62 + 0.006 * math.sin(3 * t + k), 0.026 - r * 1.25 + r * 1.25 * math.cos(t), 0.004 + k * 0.011 + 0.006 * math.sin(2 * t + k * 1.7))) for t in (a * math.tau / 30 for a in range(31))]
        skin(p, "cord", around(line, 0.0052, 6), ends=False)
    mark(p, w @ at(-0.36, 1.30, 0.002), "grease1", 0.42)


def in_shelf(p, w, q):
    """A shelf with one folded blanket strapped to it, for whoever had the watch after."""
    p.box("para_frame", w @ at(0.10, 0.98, 0.17), (1.10, 0.030, 0.28), 0.008)
    for s in (-1, 1):
        pierced(p, "para_frame", w @ at(0.10 + s * 0.48, 0.965, 0.045, -90), [(0, 0), (0.26, 0), (0.26, -0.03), (0.04, -0.30), (0, -0.30)], [], 0.012, 0.003)
    for k in range(2):
        fold(p, w @ at(0.02, 0.996, 0.17), k * 0.047, 0.50, 0.25, 0.047, ("para_wool2", "para_wool")[k], 40 + k, 9.0, False, (0.0, 0.0, 2 - 3 * k))
    for x in (-0.13, 0.17):  # two straps, over it and down behind the edge
        tape(p, w, x, 0.038, ((0.955, 0.313), (1.00, 0.316), (1.090, 0.302), (1.099, 0.26), (1.099, 0.09), (1.088, 0.042), (0.995, 0.034)))
    grab_rail(p, w @ at(0.0, 1.52, 0.046), 0.62, "tag_red", 0.075)


def out_number(p, w, q):
    mark(p, w @ at(-0.02, 1.58, 0.004), "stem", 0.26)


def out_patch(p, w, q):
    """Where something hit it, and a plate was put over."""
    shell(p, "alu", w @ at(0.22, 0.80, 0.014, 0, 0, 3), (0.46, 0.38, 0.004), 0.05, 0.001)
    for a, b in rounded(0.42, 0.34, 0.04, 1):
        nut(p, w @ at(0.22, 0.80, 0.016, 0, 0, 3) @ at(a / 2, b / 2, 0, 0, FACE), 0.006)
    mark(p, w @ at(-0.45, 1.05, 0.004), "scrape2", 0.24, 24)


def mast_length():
    """One length of the mast, wound of cord and glue on a former, with an aluminium collar where it meets the next. What faces the sun is its end:
    it has never been bleached."""
    p = Raw("MastLength")
    p.lathe("para_mast", at(), [(MAST, 0.05), (MAST, LONG - 0.05)], 44)
    for s, y in ((1, 0.0), (-1, LONG)):
        p.lathe("alu", at(0, y, 0), [(MAST - 0.01, 0.0), (MAST + 0.052, 0.0), (MAST + 0.052, s * 0.022), (MAST + 0.014, s * 0.028), (MAST + 0.012, s * 0.125), (MAST, s * 0.135)][::s], 44)
        for k in range(18):
            nut(p, at(0, y + s * 0.022, 0, k * 20 + 5) @ at(MAST + 0.034, 0, 0, 0, 0 if s > 0 else 180), 0.0075)
    # Steps let into it, two and two, for whoever went up before there was a cord; and a cable, clipped.
    for k in range(9):
        y, a = 0.42 + k * 0.46, (0 if k % 2 else 26) + 150
        n = at(0, y, 0, a)
        p.pipe("alu", [n @ Vector(v) for v in ((-0.085, 0, MAST - 0.01), (-0.085, 0, MAST + 0.085), (0.085, 0, MAST + 0.085), (0.085, 0, MAST - 0.01))], 0.0095, 0.030, 8)
        for s in (-1, 1):
            p.lathe("alu", n @ at(s * 0.085, 0, MAST - 0.002, 0, FACE), [(0.026, 0), (0.026, 0.005), (0.012, 0.010)], 12)
    for a, r, m in ((-70, 0.011, "cable"), (-66.6, 0.011, "cable"), (-63, 0.008, "cable_pale")):
        n = at(yaw=a)
        p.tube(m, n @ Vector((0, 0.0, MAST + 0.012)), n @ Vector((0, LONG, MAST + 0.012)), r, 8)
    for k in range(5):
        n = at(0, 0.5 + k * 0.9, 0, -66.5)
        shell(p, "strap", n @ at(0, 0, MAST + 0.022), (0.105, 0.030, 0.006), 0.004, 0.001)
    for a, y in ((200, 1.4), (20, 3.1), (-30, 2.2)):
        wrap(p, "scrape4", 0.24, MAST, y, a, 90)
    return p.done()


def backed(p, x, y, z):
    """bake.py cannot bake a piece that is paint and nothing else: this has something the size of a pea, where nobody can see it."""
    p.box("shadow", at(x, y, z), (0.006, 0.006, 0.006), 0)


def mast_number(k):
    """Which length it is, painted on it."""
    p = Raw(f"MastNo{k}")
    for yaw in (100, 280):
        wrap(p, f"m{k}", 0.20, MAST, 1.05, yaw)
    backed(p, 0, 1.05, 0)
    return p.done()


def standoff():
    """What holds the cord off from the mast: a strut with a clip at its end, on a band. Along +x from the middle."""
    p = Raw("Standoff")
    p.lathe("alu", at(), [(MAST, -0.040), (MAST + 0.010, -0.040), (MAST + 0.010, 0.040), (MAST, 0.040)], 40)
    out = 1.5
    for s in (-1, 1):
        p.tube("alu", (MAST - 0.01, 0, s * 0.13), (out - 0.075, 0, s * 0.012), 0.012, 9)
    p.tube("alu", (MAST - 0.01, -0.30, 0), (out - 0.09, -0.010, 0), 0.009, 8)
    p.lathe("alu", at(0, -0.30, 0), [(MAST, -0.02), (MAST + 0.008, -0.02), (MAST + 0.008, 0.02), (MAST, 0.02)], 40)
    p.box("alu", at(out - 0.075, 0, 0), (0.06, 0.034, 0.05), 0.006)
    # The clip: two jaws of plastic with a bolt.
    for s in (-1, 1):
        loft(p, "tag_red", at(out - 0.003, 0, s * 0.017, 0, 0, 0), [(0.085, 0.046, 0.010, -0.013), (0.085, 0.046, 0.010, 0.013)], n=3)
        nut(p, at(out - 0.030, 0, s * 0.030, 0, FACE * s), 0.005)
    return p.done()


CORD_LONG = 57.3 / 12


def cord_length():
    """A length of the cord: three strands laid up, each as thick as a finger, with a number seized on it every so often."""
    p = Raw("CordLength")
    n = 150
    for s in range(3):
        rows = []
        for k in range(n + 1):
            y, t = CORD_LONG * k / n, k / n * math.tau * 19 + s * math.tau / 3
            c = Vector((0.0092 * math.cos(t), y, 0.0092 * math.sin(t)))
            o = Vector((math.cos(t), 0, math.sin(t)))
            r = Vector((-math.sin(t), 0, math.cos(t)))
            rows.append([c + (o * math.cos(a) + r * math.sin(a)) * 0.0092 for a in (h * math.tau / 7 for h in range(7))])
        skin(p, "cord", rows, ends=False)
    for k in range(2):
        p.lathe("strap", at(0, 1.2 + k * 2.4, 0), [(0.0180, -0.035), (0.0205, -0.030), (0.0205, 0.030), (0.0180, 0.035)], 14)
    return p.done()


def cord_end():
    """Where the cord stops, low down: spliced back on itself round a steel eye."""
    p = Raw("CordEnd")
    hoop(p, "steel", at(0, -0.055, 0, 0, FACE), 0.036, 0.010, 20, 8)
    hoop(p, "cord", at(0, -0.055, 0, 0, FACE), 0.049, 0.011, 22, 7)
    p.lathe("strap", at(), [(0.018, -0.012), (0.024, -0.002), (0.024, 0.10), (0.018, 0.13)], 14)
    return p.done()


def head():
    """The head of the stem, up under the shade: a drum with a ring to hold to, and the fifteen knuckles that the booms unfolded from. It turns."""
    p = Raw("Head")
    lo, hi = 57.4 - 57.4, 58.8 - 57.4
    p.lathe("para_mast", at(), [(MAST, -0.55), (MAST + 0.03, -0.55), (0.80, lo + 0.02), (0.86, lo + 0.05), (0.86, lo + 0.30), (0.84, lo + 0.32)], 48)
    p.lathe("alu", at(), [(0.84, lo + 0.30), (0.90, lo + 0.31), (0.90, lo + 0.37), (0.84, lo + 0.38)], 48)
    p.lathe("para_mast", at(), [(0.84, lo + 0.37), (0.84, hi - 0.30), (0.90, hi - 0.26), (0.90, hi - 0.10), (0.86, hi), (0.0, hi)], 48)
    hoop(p, "tag_red", at(0, lo + 0.17, 0), 1.03, 0.019, 56, 10)
    for k in range(10):
        n = at(yaw=k * 36 + 9)
        p.tube("alu", n @ Vector((0.85, lo + 0.17, 0)), n @ Vector((1.02, lo + 0.17, 0)), 0.012, 8)
        p.lathe("alu", n @ at(0.858, lo + 0.17, 0, 0, 0, -90), [(0.035, 0), (0.035, 0.006), (0.014, 0.012)], 14)
    for k in range(15):
        n = at(yaw=-(k + 0.5) * 24)
        for s in (-1, 1):
            pierced(p, "alu", n @ at(0.82, hi - 0.03, s * 0.085), [(0, -0.20), (0.10, -0.20), (0.24, 0.90), (0.22, 1.08), (0.06, 1.08), (0, 0.90)], [[(0.11 + a, 0.30 + b) for a, b in rounded(0.07, 0.30, 0.03, 4)]], 0.014, 0.004)
            nut(p, n @ at(0.98, hi + 0.93, s * 0.094, 0, FACE * s), 0.016)
        p.tube("steel", n @ Vector((0.98, hi + 0.93, -0.085)), n @ Vector((0.98, hi + 0.93, 0.085)), 0.018, 10)
        # The spring that opened it once, and has had nothing to do since.
        coil = [n @ Vector((0.90 + 0.030 * math.cos(t), hi + 0.25 + 0.009 * t, 0.030 * math.sin(t))) for t in (h * 0.7 for h in range(56))]
        skin(p, "steel", around(coil, 0.0050, 5))
    p.lathe("alu", at(), [(0.0, hi), (0.30, hi), (0.30, hi + 1.10), (0.0, hi + 1.10)], 28)
    for k in range(4):
        wrap(p, f"grease{k % 3 + 1}", 0.34, 0.84, lo + 0.75, k * 90 + 20)
    return p.done()


# --- the deck --------------------------------------------------------------------------------------

def flat(x, z, turn=0.0, y=0.0):
    """A place on the deck to lay a mark at: facing up, its top away to -z, and turned."""
    return at(x, y, z, turn, -90)


def rim():
    """The edge of her deck, all round, in lengths of 2.5 m: a coaming no higher than a hand, a gutter for lines behind it, and her side going down.
    It runs along x; outside is +z; the deck's own edge is z = 0."""
    p, w = Raw("DeckRim"), 2.5
    line = [(-0.02, -0.02), (-0.02, 0.055), (0.0, 0.075), (0.075, 0.075), (0.095, 0.055), (0.095, -0.34), (0.03, -0.42), (0.03, -1.30), (-0.02, -1.30)]
    skin(p, "para_frame", [[Vector((x, y, z)) for z, y in line] for x in (-w / 2, w / 2)], ends=False)
    for x in (-0.94, -0.31, 0.31, 0.94):
        pierced(p, "para_frame", at(x, 0, 0.02, -90), [(0.0, -1.28), (0.055, -1.28), (0.075, -0.44), (0.0, -0.44)], [], 0.014, 0.003)
    for k in range(5):
        nut(p, at(-1.0 + k * 0.5, 0.075, 0.038), 0.010)
    p.tube("cable", (-w / 2, -0.52, 0.075), (w / 2, -0.52, 0.075), 0.020, 10)
    p.tube("cable_pale", (-w / 2, -0.57, 0.066), (w / 2, -0.57, 0.066), 0.012, 9)
    for x in (-0.625, 0.625):
        p.box("steel", at(x, -0.545, 0.085), (0.03, 0.12, 0.05), 0.004)
        lifting_eye(p, at(x, 0.074, 0.038), 0.030, 0.009)
    bead(p, (-w / 2, 0.0, -0.022), (w / 2, 0.0, -0.022), 0.010, "para_frame", 7)
    return p.done()


RUNS = ((-22.0, -13.0), (-10.5, -3.6), (-1.4, 9.0), (11.4, 22.0))


def rails():
    """The rail between the dark deck and the side the light goes over: whoever was out there when it came held to this and went along it. Drawn where it
    stands. Its gaps are where people crossed, and the posts at them are worn by gloves."""
    p, q = Raw("Rails"), random.Random(8)
    x = 22.035
    for n, (a, b) in enumerate(RUNS):
        long, posts = b - a, max(1, round((b - a) / 2.4))
        loft(p, "para_rail", at(x, 0.985, a), [(0.040, 0.050, 0.015, 0.0), (0.052, 0.062, 0.018, 0.012), (0.052, 0.062, 0.018, long - 0.012), (0.040, 0.050, 0.015, long)], n=4)
        for k in range(posts + 1):
            z = a + 0.05 + (long - 0.10) * k / posts
            lean = 0.0 if (n, k) != (1, 1) else 0.05
            p.tube("para_frame", (x + lean * 0.3, 0.02, z), (x, 0.96, z), 0.021, 12)
            shell(p, "steel", at(x, 0.008, z, 0, -90), (0.15, 0.12, 0.012), 0.02, 0.003)
            for s in (-1, 1):
                for t in (-1, 1):
                    nut(p, at(x + s * 0.054, 0.014, z + t * 0.040), 0.0075)
            p.lathe("para_frame", at(x, 0.014, z), [(0.040, 0), (0.030, 0.012), (0.0215, 0.040)], 14)
            loft(p, "para_frame", at(x, 0.952, z - 0.035), [(0.036, 0.036, 0.008, 0.0), (0.036, 0.036, 0.008, 0.07)], n=3)
            if k in (0, posts):  # a turn of tape, where gloves came round the end of it
                p.lathe("strap", at(x, 0.72, z), [(0.021, -0.09), (0.0245, -0.085), (0.0250, 0.0), (0.0245, 0.085), (0.021, 0.09)], 14)
        for k in range(int(long / 3.0)):
            nut(p, at(x, 0.985, a + long * (k + 0.5) / int(long / 3.0), 0, 0, -90) @ at(0, 0.026, 0), 0.007)
    # Where it broke, and was splinted with whatever was to hand.
    z = -7.7
    for s in (-1, 1):
        p.tube("alu", (x + s * 0.036, 0.985, z - 0.42), (x + s * 0.036, 0.985, z + 0.42), 0.012, 9)
    for d in (-0.33, -0.12, 0.10, 0.31):
        for k in range(5):
            hoop(p, "cord", at(x, 0.985, z + d + k * 0.0115, 0, FACE) @ at(), 0.048, 0.0056, 16, 6)
    # Hooks left on it, each with a hand's length of line; people clipped on before they went out.
    for z, long in ((-3.9, 0.55), (-13.4, 0.30), (-13.7, 0.62), (0.9, 0.42), (8.5, 0.50), (12.0, 0.36)):
        hoop(p, "alu", at(x, 0.965, z, 90, 90), 0.052, 0.0055, 18, 6)
        c = [Vector((x - 0.02, 0.915, z)), Vector((x - 0.045, 0.915 - long * 0.3, z + 0.03)), Vector((x - 0.11, 0.915 - long * 0.66, z - 0.02)), Vector((x - 0.10, 0.915 - long, z + 0.07))]
        cable(p, c, 0.0055, "cord", 6, 0.05)
        p.lathe("steel", at(*(c[-1] + Vector((0, -0.02, 0)))), [(0, -0.05), (0.010, -0.046), (0.010, 0.02), (0, 0.026)], 9)
    return p.done()


def lean(p, where, w, h, mat="para_quilt"):
    """Something soft to lean on, tied to a wall."""
    quilt(p, where, 0, 0, w, h, 11, tie=0.44, fat=0.05, z=0.03, deep=0.0, mat=mat, sag=0.02)


def alcove(name, words_):
    """One of the two places along the ward's wall where whoever was caught out stood till the light had gone over. They were knocked together out of
    her own spare plate: two sides, a roof, a board to lean on. Its middle on the deck, at the wall; it opens along +z, and its x is the wall's."""
    p = Raw(name)
    q = random.Random(len(name))
    deep, w = 1.4, 3.0
    for s in (-1, 1):
        x = s * 1.44
        z = at(x, 0, deep / 2, 90 * s)
        for side, m in ((1, "para_side"), (-1, "para_pale")):  # outside it is as bleached as the deck
            plating(p, z @ at(0, 0, 0, 0 if side > 0 else 180), -deep / 2 + 0.005, deep / 2 - 0.005, 0.03, 2.60, m, z=0.052, longs=False, seams=(1.31,))
        # A channel up its open edge, turned over the raw plate; an angle along its foot.
        loft(p, "para_frame", at(x, 0, deep - 0.012) @ up(0, 0.0), [(0.136, 0.052, 0.010, 0.0), (0.136, 0.052, 0.010, 2.60)], n=2)
        for t in (-1, 1):
            p.box("para_frame", at(x + t * 0.080, 0.024, deep / 2 - 0.02), (0.048, 0.006, deep - 0.10), 0.001)
            p.box("para_frame", at(x + t * 0.058, 0.048, deep / 2 - 0.02), (0.006, 0.054, deep - 0.10), 0.001)
            for k in range(4):
                nut(p, at(x + t * 0.084, 0.027, 0.16 + k * 0.33), 0.008)
        grab_rail(p, at(x - s * 0.055, 1.12, 0.78, -90 * s), 0.72, "tag_red", 0.07)
    # The roof: two plates on three bearers, a lip in front, and foil under it.
    plating(p, at(0, 2.862, deep / 2, 0, -90), -w / 2 + 0.01, w / 2 - 0.01, -deep / 2 + 0.01, deep / 2 + 0.03, "para_side", z=0.040, longs=False, seams=(0.02,))
    loft(p, "para_side", at(-w / 2, 2.755, deep + 0.018, 90), [(0.034, 0.29, 0.010, 0.0), (0.034, 0.29, 0.010, w)], n=3)
    for s in (-1, 1):
        loft(p, "para_side", at(s * (w / 2 - 0.012), 2.755, 0.0), [(0.030, 0.285, 0.008, 0.0), (0.030, 0.285, 0.008, deep)], n=2)
    for z in (0.14, 0.70, 1.26):
        p.box("para_frame", at(0, 2.655, z), (w - 0.16, 0.09, 0.05), 0.008)
    quilt(p, at(0, 2.70, deep / 2, 0, 90), 0, 0, w - 0.20, deep - 0.12, 23, tie=0.46, fat=0.03, z=0.0, deep=-0.02, mat="hull_foil", sag=0.03)
    # The board, a rail at the hand, hooks.
    lean(p, at(0.12, 1.16, 0.055), 1.60, 1.16)
    grab_rail(p, at(0.12, 0.42, 0.055), 1.5, "alu", 0.07)
    for k in range(3):
        c = at(-1.06, 1.62 - 0.0 * k, 0.05) @ at(k * 0.11 - 0.05, 0, 0)
        p.pipe("steel", [c @ Vector(v) for v in ((0, 0.02, 0), (0, 0.02, 0.05), (0, -0.02, 0.07), (0, 0.0, 0.10))], 0.006, 0.015, 8)
    c = at(-1.00, 1.62, 0.09)
    cable(p, [c @ Vector(v) for v in ((0, 0.0, 0), (0.05, -0.26, -0.01), (0.03, -0.55, -0.02), (-0.06, -0.62, -0.02), (-0.09, -0.40, -0.01), (0.0, 0.0, 0.004))], 0.0055, "cord", 6, 0.04)
    words_(p, q)
    return p.done()


def told_a(p, q):
    left = at(-1.44 + 0.055, 0, 0.70, 90)  # the inner face of the side at -x
    mark(p, left @ at(0.22, 1.74, 0.0), "five", 0.24, 1.5)
    mark(p, left @ at(-0.30, 1.50, 0.0), "tally", 0.13, -2)
    mark(p, left @ at(-0.24, 1.34, 0.0), "tally2", 0.13, 1)
    mark(p, left @ at(0.1, 0.55, 0.0), "scuff2", 0.22)
    mark(p, flat(0.1, 0.62, 4, 0.010), "stood1", 0.36, laid=True)


def told_b(p, q):
    right = at(1.44 - 0.055, 0, 0.70, -90)
    mark(p, right @ at(-0.02, 1.76, 0.0), "count", 0.20, 2)
    mark(p, right @ at(0.06, 1.46, 0.0), "who", 0.19, -1.5)
    mark(p, right @ at(0.1, 0.60, 0.0), "scuff3", 0.24)
    mark(p, flat(-0.2, 0.66, -9, 0.010), "stood2", 0.36, laid=True)
    left = at(-1.44 + 0.055, 0, 0.70, 90)
    mark(p, left @ at(0.12, 1.66, 0.0), "sew", 0.07, 2)


def eave():
    """The roof over the ward's door: heavier than the alcoves', and hers from the first. Its middle on the deck, at the wall, 5.6 m along x."""
    p, w, deep = Raw("Eave"), 5.6, 1.6
    plating(p, at(0, 3.165, deep / 2, 0, -90), -w / 2 + 0.01, w / 2 - 0.01, -deep / 2 + 0.01, deep / 2 + 0.01, "para_side", z=0.036, longs=False, seams=())
    loft(p, "para_side", at(-w / 2, 3.05, deep - 0.010, 90), [(0.060, 0.30, 0.026, 0.0), (0.060, 0.30, 0.026, w)], n=4)
    for s in (-1, 1):
        loft(p, "para_side", at(s * (w / 2 - 0.02), 3.05, 0.0), [(0.045, 0.295, 0.02, 0.0), (0.045, 0.295, 0.02, deep - 0.02)], n=3)
    plating(p, at(0, 2.93, deep / 2, 0, 90), -w / 2 + 0.04, w / 2 - 0.04, -deep / 2, deep / 2 - 0.04, "para_pale", z=0.010, longs=False, seams=(0.05,))
    for k in range(6):
        x = -w / 2 + 0.25 + k * (w - 0.5) / 5
        pierced(p, "para_frame", at(x, 2.92, 0, -90), [(0, -0.46), (0.05, -0.46), (0.42, -0.12), (deep - 0.05, -0.06), (deep - 0.05, 0.02), (0, 0.02)], [[(0.16 + a, -0.13 + b) for a, b in rounded(0.12, 0.13, 0.04, 4)]], 0.016, 0.004)
    for z in (12.4, 17.88):  # the posts, where the light has them
        x = z + 0.06 - 15.2
        loft(p, "para_frame", at(x, 0, deep - 0.06) @ up(), [(0.12, 0.12, 0.020, 0.0), (0.12, 0.12, 0.020, 2.90)], n=4)
        shell(p, "steel", at(x, 0.009, deep - 0.06, 0, -90), (0.26, 0.26, 0.018), 0.02, 0.003)
        for a in (-1, 1):
            for b in (-1, 1):
                nut(p, at(x + a * 0.095, 0.018, deep - 0.06 + b * 0.095), 0.012)
                nut(p, at(x + a * 0.105, 0.112, deep - 0.06 + b * 0.105), 0.008)
        loft(p, "para_frame", at(x, 0, deep - 0.06) @ up(0, 0.02), [(0.27, 0.27, 0.030, 0.0), (0.27, 0.27, 0.030, 0.086), (0.262, 0.262, 0.028, 0.092), (0.155, 0.155, 0.022, 0.094), (0.142, 0.142, 0.020, 0.175)], n=4)  # where it comes up through the cloth: a frame that holds the cloth down round it

    # A lamp that is out, over the door.
    fit.hung_lamp(p, at(-0.6, 2.90, 0.62), 1.1, lit=False)
    cable(p, [(-0.10, 2.88, 0.62), (0.05, 2.90, 0.56), (0.10, 2.90, 0.20), (0.10, 2.86, 0.05), (0.10, 2.55, 0.045)], 0.009, "cable")

    return p.done()


def ward_bay(name, seed, dress=None, gone=None, new=None):
    """A length of the ward's outside wall: her pale cladding, that stands a hand's breadth off the wall, so that what the sun puts into it goes back out. Along x, out along +z; its foot on the deck; 0 is the wall itself. The fascia of the roof is its top."""
    p, q = Raw(name), random.Random(seed)
    w = BAY
    p.box("shadow", at(0, 1.57, 0.003), (w, 3.10, 0.004), 0)
    # Up to over a man's head she wears cloth, laced over frames: parasol_ground.py hangs that. Above it her plates, that stand off the wall on clips.
    y0, y1 = 2.415, 3.06
    for i in range(2):
        x0, x1 = -w / 2 + i * w / 2 + 0.008, -w / 2 + (i + 1) * w / 2 - 0.008
        turn = at((x0 + x1) / 2, (y0 + y1) / 2, 0.040 + q.uniform(-0.002, 0.003), q.uniform(-0.25, 0.25), q.uniform(-0.2, 0.2))
        shell(p, "para_ward" if new != i else "para_new", turn, (x1 - x0, y1 - y0, 0.018), 0.014, 0.004)
        for a in (-1, 0, 1):
            for b in (-1, 1):
                c = turn @ at(a * ((x1 - x0) / 2 - 0.07), b * ((y1 - y0) / 2 - 0.06), 0.009, 0, FACE)
                p.lathe("steel", c, [(0.022, 0), (0.021, 0.0025), (0.010, 0.0030), (0.010, 0.0065), (0.0055, 0.0065), (0.0055, 0.003), (0, 0.003)], 12)
    if gone:  # what was under a cloth that went to mend something else: foil tied over the wall, and the frame it was laced to
        quilt(p, at(0.84, 1.84, 0.004), 0, 0, 1.63, 1.10, seed, tie=0.40, fat=0.022, z=0.002, deep=0.0, mat="hull_foil", sag=0.01)
        for y in (1.29, 2.39):
            p.box("para_frame", at(0.84, y, 0.020), (1.68, 0.045, 0.030), 0.004)
    # A kick plate along the foot, and the roof's edge along the top.
    loft(p, "para_frame", at(-w / 2, 0.048, 0.022, 90), [(0.040, 0.092, 0.008, 0.0), (0.040, 0.092, 0.008, w)], n=2)
    loft(p, "para_ward", at(-w / 2 + 0.004, 3.295, 0.028, 90), [(0.066, 0.43, 0.024, 0.0), (0.066, 0.43, 0.024, w - 0.008)], n=4)
    p.box("para_ward", at(0, 3.512, -0.25), (w - 0.008, 0.020, 0.60), 0.004)
    p.box("shadow", at(0, 3.072, 0.02), (w, 0.022, 0.05), 0)
    if dress:
        dress(p, q)
    return p.done()


def ward_rail():
    """The rail along that wall: for whoever had to go from one alcove to the next with their eyes shut."""
    p = Raw("WardRail")
    grab_rail(p, at(0, 1.04, 0.049), 3.2, "para_rail", 0.085)
    mark(p, at(0.5, 1.13, 0.0525), "grease1", 0.34, laid=True)
    return p.done()


def bay_pipes(p, q):
    x = BAY / 4 + 0.30
    run(p, [(x, 0.0, 0.115), (x, 3.0, 0.115), (x, 3.0, -0.05)], 0.034, "alu", 1.0, [((x, h, 0.115), (0, 1, 0), (0, 0, -0.075)) for h in (0.5, 1.6, 2.7)], sides=14)
    for k, (d, r, m) in enumerate(((0.10, 0.012, "cable"), (0.128, 0.010, "cable_pale"), (0.155, 0.014, "cable"))):
        cable(p, [(x + d, 0.0, 0.068), (x + d + 0.004, 0.8, 0.070), (x + d - 0.004, 1.9, 0.069), (x + d, 2.98, 0.070)], r, m, 7, 0.20)
    for h in (0.35, 0.95, 1.55, 2.15, 2.75):
        shell(p, "steel", at(x + 0.128, h, 0.086), (0.105, 0.022, 0.003), 0.003, 0.0008)
    fit.box(p, at(-0.42, 1.62, 0.049), 0.26, 0.34, 0.11, "para_ward", 0, 3, "lamp_dead")
    cable(p, [(-0.42, 1.45, 0.10), (-0.42, 1.30, 0.075), (-0.10, 1.22, 0.066), (x + 0.02, 1.20, 0.066), (x + 0.09, 1.10, 0.068)], 0.008, "cable")


def bay_plain(p, q):
    mark(p, at(-0.55, 2.62, 0.052), "scrape3", 0.30, 12)


def ward_letters():
    """Her name, four metres of it, across the plates."""
    p = Raw("WardName")
    high = 0.92
    u0, v0, u1, v1, shape = fit.MARKS["name"]
    wide = high * shape
    slot, laid = p._slot("mark"), p.bm.faces.layers.int.get("laid")
    f = p.bm.faces.new([p.bm.verts.new((x, y, 0.0)) for x, y in ((-wide / 2, -high / 2), (wide / 2, -high / 2), (wide / 2, high / 2), (-wide / 2, high / 2))])
    f.material_index, f[laid] = slot, 1
    p.inward.append((f, Vector((0, 0, 9))))
    for l, c in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        l[p.marked].uv = c
    backed(p, 0, 0, -0.15)
    return p.done()


def number(k):
    p = Raw(f"WardNo{k}")
    mark(p, at(), f"w{k}", 0.13, laid=True)
    backed(p, 0, 0, -0.15)
    return p.done()


def door_wall():
    """The wall round the ward's door, from 14 to 18: the frame of the opening, the head it slides under, and its dark plate. Its middle is at the
    door's, 0.6 m on from where the wall begins; x along the wall, 0 the wall itself."""
    p = Raw("DoorWall")
    x0, x1 = -0.6, 3.4
    # Cladding beyond the door and over it.
    for a, b, y0, y1 in ((0.76, 2.06, 0.10, 1.26), (2.075, x1 - 0.01, 0.10, 1.26), (0.76, 2.06, 2.12, 3.06), (2.075, x1 - 0.01, 2.12, 3.06), (0.76, 1.70, 1.275, 2.105), (2.74 - 0.18, x1 - 0.01, 1.275, 2.105)):
        shell(p, "para_ward", at((a + b) / 2, (y0 + y1) / 2, 0.038), (b - a, y1 - y0, 0.018), 0.020, 0.005)
        for s in (-1, 1):
            for t in (-1, 1):
                c = at((a + b) / 2 + s * ((b - a) / 2 - 0.06), (y0 + y1) / 2 + t * ((y1 - y0) / 2 - 0.06), 0.047, 0, FACE)
                p.lathe("steel", c, [(0.022, 0), (0.021, 0.0025), (0.010, 0.0030), (0.010, 0.0065), (0, 0.0065)], 12)
    p.box("shadow", at((0.72 + x1) / 2, 1.55, 0.003), (x1 - 0.72, 3.1, 0.004), 0)
    loft(p, "para_ward", at(x0 + 0.004, 3.295, 0.028, 90), [(0.066, 0.43, 0.024, 0.0), (0.066, 0.43, 0.024, x1 - x0 - 0.008)], n=4)
    p.box("para_ward", at((x0 + x1) / 2, 3.512, -0.25), (x1 - x0 - 0.008, 0.020, 0.60), 0.004)
    loft(p, "para_frame", at(0.74, 0.048, 0.022, 90), [(0.040, 0.092, 0.008, 0.0), (0.040, 0.092, 0.008, x1 - 0.74)], n=2)
    # The frame: a thick rolled edge all round the opening, and over it the box that the leaf hangs in.
    line = [(-0.6, 0), (-0.6, 2.2), (0.6, 2.2), (0.6, 0)]
    for s in (-1, 1):
        loft(p, "para_frame", at(s * 0.660, 0, 0.034) @ up(), [(0.118, 0.078, 0.022, 0.0), (0.118, 0.078, 0.022, 2.32)], n=4)
        p.box("rubber", at(s * 0.597, 1.10, -0.006), (0.010, 2.19, 0.030), 0.003)
    loft(p, "para_frame", at(-0.72, 2.262, 0.034, 90), [(0.078, 0.120, 0.022, 0.0), (0.078, 0.120, 0.022, 1.44)], n=4)
    loft(p, "para_ward", at(-0.72, 2.56, 0.004, 90), [(0.10, 0.42, 0.03, 0.0), (0.12, 0.44, 0.035, 0.012), (0.12, 0.44, 0.035, 1.428), (0.10, 0.42, 0.03, 1.44)], n=4)
    screws(p, at(0, 2.56, 0.064), [(a, b) for a in (-0.64, 0, 0.64) for b in (-0.17, 0.17)], 0.008)
    p.box("steel", at(0, 0.008, -0.12), (1.30, 0.016, 0.36), 0.004)  # the sill, bright down its middle
    # The motor on its box, and the cable to it from the plate that drives it.
    cable(p, [(1.60, 1.80, 0.055), (1.64, 2.06, 0.060), (1.40, 2.18, 0.058), (0.98, 2.44, 0.062), (0.70, 2.52, 0.055)], 0.009, "cable", 8)
    for v in ((1.62, 2.00), (1.20, 2.30)):
        shell(p, "steel", at(*v, 0.070, 0, 0, -30), (0.05, 0.020, 0.003), 0.003, 0.0008)
    # The dark plate: sixteen cells under glass, on a frame with a lip.

    c = at(16.8 - 14.6, 1.45, 0.046)
    bezel(p, "alu", c, (0.80, 0.80, 0.025), (0.705, 0.705, 0.012), 0.030, 0.006, n=4)
    p.box("shadow", c @ at(0, 0, 0.006), (0.74, 0.74, 0.008), 0)
    for i in range(4):
        for j in range(4):
            shell(p, "para_cell", c @ at((i - 1.5) * 0.174, (j - 1.5) * 0.174, 0.0125), (0.170, 0.170, 0.005), 0.012, 0.0)
            for s in (-1, 1):
                p.box("alu", c @ at((i - 1.5) * 0.174 + s * 0.040, (j - 1.5) * 0.174, 0.0152), (0.0022, 0.168, 0.0006), 0)
    shell(p, "alu", c @ at(-0.52, 0.30, 0.018), (0.11, 0.15, 0.040), 0.012, 0.004)
    tag(p, at(16.8 - 14.6, 1.96, 0.047), "cells", 0.082)
    grab_rail(p, at(1.02, 1.15, 0.047, 0, 0, 90), 0.62, "tag_red", 0.085)

    mark(p, at(1.10, 0.36, 0.05), "scuff1", 0.24)
    mark(p, at(-0.66, 1.24, 0.076), "grease2", 0.30)
    return p.done()


def door_leaf():
    """The leaf of the ward's door, that slides away along -x: 1.2 by 2.2, its middle at its foot, its face along +z at 0.08. The words were
    put on it by whoever put themselves to sleep behind it. Round the pull the paint is gone, and the primer under it."""
    p = Raw("DoorLeaf")
    w, h = 1.196, 2.192
    loft(p, "para_door", at(0, h / 2 + 0.004, -0.078), [(w, h, 0.012, 0.0), (w, h, 0.012, 0.146), (w - 0.010, h - 0.010, 0.010, 0.152)], n=2)
    f = at(0, 0, 0.074)
    for y, high in ((0.44, 0.62), (1.70, 0.74)):  # two pressings, to keep it flat; between them the pull
        loft(p, "para_door", f @ at(0, y, -0.004), [(w - 0.17, high, 0.055, 0.0), (w - 0.17, high, 0.055, 0.006), (w - 0.20, high - 0.03, 0.045, 0.012)], n=5)
    shell(p, "steel", f @ at(0, 0.075, 0.004), (w - 0.03, 0.13, 0.005), 0.006, 0.001)
    screws(p, f @ at(0, 0.075, 0.0065), [(a, 0.0) for a in (-0.54, -0.27, 0, 0.27, 0.54)], 0.006)
    # The pull: a bar as long as a forearm, on two feet.
    c = f @ at(0.40, 1.04, 0.0)
    loft(p, "tag_red", c @ at(0, -0.27, 0.058) @ up(), [(0.018, 0.022, 0.007, 0.0), (0.030, 0.034, 0.011, 0.014), (0.030, 0.034, 0.011, 0.526), (0.018, 0.022, 0.007, 0.54)], n=4)
    for s in (-1, 1):
        loft(p, "alu", c @ at(0, s * 0.20, 0.0), [(0.058, 0.095, 0.014, 0.0), (0.058, 0.095, 0.014, 0.008), (0.026, 0.036, 0.008, 0.018), (0.024, 0.032, 0.008, 0.044)], n=3)
        for t in (-1, 1):
            nut(p, c @ at(0, s * 0.20 + t * 0.034, 0.008, 0, FACE), 0.005)
    # What their hands did to it: a patch worn right through, beside the bar and lower down where a shoulder went.
    worn(p, f @ at(0.29, 1.06, 0.0012), 0.30, 0.40, 3)
    worn(p, f @ at(-0.33, 1.045, 0.0012), 0.17, 0.20, 8)
    mark(p, f @ at(0.0, 1.72, 0.012), "knock", 0.98 / fit.MARKS["knock"][4])
    mark(p, f @ at(-0.30, 1.06, 0.004), "grease1", 0.42)
    mark(p, f @ at(-0.10, 0.42, 0.012), "scuff2", 0.26)
    mark(p, f @ at(0.25, 0.30, 0.012), "scuff1", 0.24)
    for y in (0.5, 1.5):
        p.box("rubber", at(0.601, y + 0.1, 0.0), (0.006, 0.9, 0.05), 0.002)
    return p.done()


def worn(p, where, w, h, seed):
    """Paint gone through at one place by a hundred thousand hands: an island of primer with an island of steel in it, edges like a coast's."""
    push = Vector((seed * 2.3, seed * 0.7, 0))
    for mat, big, z in (("para_primer", 1.0, 0.0), ("para_bare", 0.74, 0.0006)):
        n, ring = 72, []
        for k in range(n):
            a = k * math.tau / n
            v = Vector((math.cos(a), math.sin(a), 0))
            r = big * (1 + 0.42 * noise.noise(v * 1.3 + push) + 0.20 * noise.noise(v * 4.1 + push) + 0.09 * noise.noise(v * 11 + push))
            ring.append((v.x * w / 2 * r, v.y * h / 2 * r))
        mid = p.bm.verts.new(where @ Vector((0, 0, z)))
        vs = [p.bm.verts.new(where @ Vector((x, y, z))) for x, y in ring]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            f = p.bm.faces.new((mid, a, b))
            f.material_index, f.smooth = p._slot(mat), False
            p.inward.append((f, where @ Vector((0, 0, 9))))


def trolley():
    """The trolley that sheets went to and fro on: a pan on four rollers that hold to the deck, and a bow to push it by. Middle at (27, 0, -8)."""
    p, q = Raw("Trolley"), random.Random(2)
    y = 0.36
    # The pan: tubes round it and a pierced sheet on them.
    for s in (-1, 1):
        p.pipe("para_frame", [(-0.78, y, s * 0.86), (0.78, y, s * 0.86)], 0.024, 0, 12)
        p.pipe("para_frame", [(s * 0.76, y, -0.88), (s * 0.76, y, 0.88)], 0.024, 0, 12)
    for z in (-0.44, 0.0, 0.44):
        p.box("para_frame", at(0, y - 0.004, z), (1.50, 0.036, 0.045), 0.006)
    shell(p, "para_side", at(0, y + 0.030, 0, 0, -90), (1.50, 1.74, 0.006), 0.04, 0.0015)
    for x in (-0.6, 0.6):
        for z in (-0.72, 0.72):
            c = at(x, 0, z)
            for s in (-1, 1):
                p.slab("para_frame", c @ at(s * 0.036, 0.215, 0, 90), rounded(0.075, 0.26, 0.030, 4), 0.006, 0.002)
            p.lathe("para_iron", c @ at(0, 0.098, 0, 0, 0, 90), [(0, -0.026), (0.088, -0.026), (0.098, -0.018), (0.098, 0.018), (0.088, 0.026), (0, 0.026)], 26)
            p.tube("steel", c @ Vector((-0.050, 0.098, 0)), c @ Vector((0.050, 0.098, 0)), 0.012, 8)
            p.lathe("steel", c @ at(0, 0.32, 0), [(0, 0), (0.055, 0), (0.055, 0.016), (0, 0.016)], 16)
    # The bow, padded with tape where it was pushed, and low down a red foot for the brake.
    x = -0.75

    for s in (-1, 1):
        p.pipe("para_frame", [(x, 0.36, s * 0.85), (x, 1.68, s * 0.85)], 0.024, 0, 14)
        p.lathe("para_frame", at(x, 1.68, s * 0.85), [(0.024, 0), (0.020, 0.012), (0, 0.016)], 14)
        p.lathe("strap", at(x, 1.40, s * 0.85), [(0.024, -0.16), (0.029, -0.155), (0.030, 0.0), (0.029, 0.155), (0.024, 0.16)], 14)
        p.lathe("tag_red", at(x, 1.40, s * 0.85), [(0.0295, 0.17), (0.0295, 0.215), (0.024, 0.220)], 14)
    # A cradle for one sheet to stand in on its edge, 0.6 m up.
    for s in (-1, 1):
        for t in (-1, 1):
            p.pipe("alu", [(t * 0.036, y + 0.03, s * 0.36), (t * 0.036, 0.575, s * 0.36), (t * 0.060, 0.66, s * 0.36)], 0.007, 0.03, 8)
        p.box("rubber", at(0, 0.588, s * 0.36), (0.080, 0.016, 0.040), 0.004)
        p.box("para_frame", at(0, y + 0.039, s * 0.36), (0.42, 0.012, 0.060), 0.003)
        for t in (-1, 1):  # each foot of it stayed both ways, for it carried a sheet at a run
            p.tube("alu", (t * 0.19, y + 0.045, s * 0.36), (t * 0.036, 0.560, s * 0.36), 0.007, 8)
            nut(p, at(t * 0.165, y + 0.045, s * 0.36), 0.007)
    for t in (-1, 1):
        p.box("para_frame", at(t * 0.036, 0.566, 0), (0.022, 0.030, 0.76), 0.004)
        p.tube("alu", (t * 0.036, y + 0.045, -0.33), (t * 0.036, 0.552, -0.04), 0.006, 8)
        p.tube("alu", (t * 0.036, y + 0.045, 0.33), (t * 0.036, 0.552, 0.04), 0.006, 8)
    # A pile of blankets, and one empty sleeve thrown over them.
    pile(p, at(0.44, y + 0.034, 0.30, 90), 4, 0.62, 0.40, ("para_wool", "para_wool2", "para_wool3"), 5, 0.02)
    mark(p, at(0, y + 0.034, 0) @ flat(-0.20, -0.62, 25), "scrape5", 0.40)
    mark(p, at(0.24, y - 0.0, 0.888) @ at(0, 0, 0), "bring", 0.045)
    return p.done()


WAIST, PULL = 0.060, 0.034  # how far a strap pulls a pile together, down and in


def drawn_in(x, y, z, offs):
    """Where a point of a pile goes when straps are pulled tight round it at `offs`."""
    g = max(math.exp(-((x - off) / 0.050) ** 2) for off in offs)
    return Vector((x, y * (1 - WAIST * g), z * (1 - PULL * g)))


def strapped(p, where, d, h, off=0.0):
    """A strap round a pile of folded things, d deep and h high, in one length from under its front over the top to under its back: `where` is the middle
    of its foot. Nothing here is held by its weight."""
    b, h = d / 2 * (1 - PULL) + 0.010, h * (1 - WAIST) + 0.004
    tape(p, where, off, 0.044, [(-0.004, b - 0.02), (0.006, b), (h * 0.5, b + 0.002), (h - 0.020, b - 0.001), (h - 0.004, b - 0.014), (h + 0.002, b - 0.036), (h + 0.004, 0.0), (h + 0.002, -b + 0.036), (h - 0.004, -b + 0.014), (h - 0.020, -b + 0.001), (h * 0.5, -b - 0.002), (0.006, -b), (-0.004, -b + 0.02)], 0.003)
    c = where @ at(off, max(0.07, h * 0.55), b + 0.009)
    shell(p, "para_dark", c, (0.060, 0.044, 0.010), 0.006, 0.002)
    p.box("steel", c @ at(0, 0.004, 0.0065), (0.046, 0.010, 0.004), 0.001)
    tape(p, where, off + 0.004, 0.040, [(max(0.07, h * 0.55) - 0.016, b + 0.012), (max(0.07, h * 0.55) - 0.060, b + 0.016), (max(0.07, h * 0.55) - 0.115, b + 0.010)], 0.003)  # its loose end


def fold(p, foot, y0, w, d, h, mat, seed, off, open_=False, shift=(0.0, 0.0, 0.0)):
    """A blanket folded in half and in half again: two layers one round the other, folded at the front and with its four hems at the back, or the other
    way about if `open_`. At its ends one sees how they lie. Its middle over `foot`, y0 up the pile, drawn in with the pile by the straps at `off`."""
    q, push = random.Random(seed * 13 + 5), Vector((seed * 2.9, seed * 0.7, 0))
    turn, hem = -1 if open_ else 1, 0.026
    offs = off if isinstance(off, tuple) else (off,)
    band = (w / 2 - 0.115, w / 2 - 0.075)                          # a stripe woven in, a hand from its end
    xs = sorted({-w / 2, -w / 2 + 0.018, -w / 2 + 0.05, -w / 4, *(v for o in offs for v in ((o - 0.06, o - 0.024, o + 0.024, o + 0.06) if abs(o) < w / 2 else (0.0,))), w / 4, *band, w / 2 - 0.018, w / 2})
    c, sn = math.cos(math.radians(shift[2])), math.sin(math.radians(shift[2]))
    slot, other = p._slot(mat), p._slot("para_wool" if mat == "para_wool2" else "para_wool2")
    wide = [q.uniform(-0.014, 0.012) for _ in range(4)]

    def put(x, y, z):
        lift = 0.009 * noise.noise(Vector((x * 5, y0 * 9, z * 4)) + push) + 0.005 * noise.noise(Vector((x * 13, y0 * 9, z * 9)) + push)
        droop = 0.022 * max(0.0, abs(x) * 2 / w + abs(z) * 2 / d - 1.30) + 0.006 * (2 * x / w) ** 4
        z = z * turn + 0.007 * noise.noise(Vector((x * 6, y0 * 30, 3)) + push)
        x, z = x * c - z * sn + shift[0], x * sn + z * c + shift[1]
        return foot @ drawn_in(x, y0 + y + lift - droop, z, offs)
    for outer in (True, False):
        t = h * 0.25                                                   # how thick one layer is
        mid = h / 2
        far = h / 2 - t * 0.55 if outer else t * 0.52                  # from the middle to the middle of the layer
        front = d / 2 - (h / 2 if outer else h * 0.30)
        ends = [-(d / 2) + wide[0 if outer else 1] + 0.010, -(d / 2) + wide[2 if outer else 3] + 0.010]
        middle = []                                                    # its line: along the bottom to the front, round, and back along the top
        for sign, end in ((-1, ends[0]), (1, ends[1])):
            zs = [end, end + 0.004, end + hem, end + hem + 0.006, -0.05, 0.10, front]
            part = [(z, sign * far, t * (0.72 if i in (1, 2) else 0.50 if i else 0.30), (0, sign)) for i, z in enumerate(zs)]
            if sign < 0:
                middle += part + [(front + far * math.sin(math.radians(v)), -far * math.cos(math.radians(v)), t * 0.50, (math.sin(math.radians(v)), -math.cos(math.radians(v)))) for v in (36, 72, 108, 144)]
            else:
                middle += part[::-1]
        rows = []
        for x in xs:
            e = min(1.0, 0.45 + (w / 2 - abs(x)) * 12)                 # it is thin along its selvedge
            pull = 0.006 * noise.noise(Vector((x * 9, y0 * 30, 7 if outer else 11)) + push)
            rows.append(([p.bm.verts.new(put(x, mid + y + n[1] * th * e, z + n[0] * th * e + pull)) for z, y, th, n in middle], [p.bm.verts.new(put(x, mid + y - n[1] * th * e, z - n[0] * th * e + pull)) for z, y, th, n in middle], [put(x, mid + y, z + pull) for z, y, th, n in middle]))
        for x_, (o0, i0, m0), (o1, i1, m1) in zip(xs, rows, rows[1:]):
            for k in range(len(middle) - 1):
                core = (m0[k] + m0[k + 1] + m1[k] + m1[k + 1]) / 4
                for vs in ((o0[k], o1[k], o1[k + 1], o0[k + 1]), (i0[k], i0[k + 1], i1[k + 1], i1[k])):
                    f = p.bm.faces.new(vs)
                    f.material_index, f.smooth = other if abs(x_ - band[0]) < 1e-6 else slot, True
                    p.inward.append((f, f.calc_center_median() * 2 - core))
            for k in (0, len(middle) - 1):
                f = p.bm.faces.new((o0[k], i0[k], i1[k], o1[k]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() * 2 - (m0[2 if k == 0 else -3] + m1[2 if k == 0 else -3]) / 2))
        for (o, i, m), inner in ((rows[0], rows[1]), (rows[-1], rows[-2])):
            for k in range(len(middle) - 1):
                f = p.bm.faces.new((o[k], o[k + 1], i[k + 1], i[k]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() * 2 - (inner[2][k] + inner[2][k + 1]) / 2))


def pile(p, foot, many, w, d, mats, seed, off, how="square"):
    """Blankets one on another under a strap, no two put down quite alike. `how`: "square"; "leaning", as it was pushed over by its neighbour; "two", for
    whoever strapped it did not trust one; "loose", where some were taken out from the middle and the strap was only drawn up again."""
    q, y = random.Random(seed), 0.0
    loose = how == "loose"
    offs = (-w * 0.27, w * 0.24) if how == "two" else (off,)
    lean_ = {"leaning": 0.085 * (1 if seed % 2 else -1)}.get(how, 0.0)
    for k in range(many):
        h = q.uniform(0.042, 0.064) * (1.12 if loose else 1.0)
        far = 0.032 if loose else 0.014
        turn = q.uniform(-1.8, 1.8) if not loose else q.uniform(-4.5, 4.5)
        fold(p, foot, y, w * q.uniform(0.90, 1.0), d * q.uniform(0.92, 1.0), h * 1.04, mats[(k * 7 + seed) // 5 % len(mats)], seed + k, offs, q.random() < 0.34, (lean_ * y + q.uniform(-far, far), q.uniform(-0.012, 0.012), turn))
        y += h
    for o in offs:
        strapped(p, foot @ at(0, 0, 0, 5.0 if loose else 0.0, 0, -math.degrees(math.atan(lean_))), d + (0.022 if loose else 0.0), y + (0.012 if loose else 0.0), o)


# --- the linen room ------------------------------------------------------------------------------------

BAYS = ((13.03, 15.10), (15.18, 17.30), (17.38, 19.50))
SLOTS, PITCH = (13, 14, 13), 0.10
SLIT = (20.4, 20.65, -22.5, -17.5)
POSTS = [-26.0 + 1.5 * k for k in range(1, 8)]  # along both its long walls; the roof is carried on these


def corner_plate(p, x, z, way):
    """Where a roof bearer comes to its post: a cut plate against the side of both, with four bolts. `way`: 1 from the west wall, -1 from the east."""
    ring = [(0.0, 2.690), (0.30, 2.690), (0.30, 2.632), (0.075, 2.395), (0.0, 2.395)]
    for side in (-1, 1):
        a, b = z + side * 0.0352, z + side * 0.0412
        fronts, backs = [p.bm.verts.new((x + way * u, v, b)) for u, v in ring], [p.bm.verts.new((x + way * u, v, a)) for u, v in ring]
        slot, middle = p._slot("para_frame"), Vector((x + way * 0.12, 2.57, (a + b) / 2))
        for vs, to in ((fronts, Vector((0, 0, side))), (backs, Vector((0, 0, -side)))):
            f = p.bm.faces.new(vs)
            f.material_index, f.smooth = slot, False
            p.inward.append((f, f.calc_center_median() + to))
        for k in range(5):
            f = p.bm.faces.new((fronts[k], fronts[(k + 1) % 5], backs[(k + 1) % 5], backs[k]))
            f.material_index, f.smooth = slot, False
            p.inward.append((f, f.calc_center_median() * 2 - middle))
        for u, v in ((0.030, 2.440), (0.030, 2.540), (0.150, 2.662), (0.260, 2.662)):
            nut(p, at(x + way * u, v, b, 0 if side > 0 else 180, FACE), 0.0085)


def linen_walls():
    """The room itself, inside and out, where it stands. Inside: plate, her frames, and what was hung on them. Outside: folded sheet."""
    p, q = Raw("LinenWalls"), random.Random(3)
    high = 2.70
    inner = (("back", at(17.5, 0, -26.0, 0), 9.0), ("west", at(13.0, 0, -20.0, 90), 12.0), ("east", at(22.0, 0, -20.0, -90), 12.0))
    for name, w, long in inner:
        plating(p, w, -long / 2, long / 2, 0.0, high, "para_pale", z=0.012, longs=False, seams=(1.35,), fine=1.3)
        n = round(long / 1.5)
        for k in range(1, n):
            x = -long / 2 + k * long / n
            loft(p, "para_frame", w @ at(x, 0, 0.012) @ up(), [(0.070, 0.10, 0.008, 0.0), (0.070, 0.10, 0.008, high)], n=2)
            for s in (-1, 1):  # her plates are screwed down along every frame
                for i in range(9):
                    p.lathe("steel", w @ at(x + s * 0.062, 0.20 + i * 0.29, 0.0125, 0, FACE), [(0.0105, 0), (0.0095, 0.0022), (0.0040, 0.0028), (0, 0.0012)], 7)
        loft(p, "para_frame", w @ at(-long / 2, 0.055, 0.020, 90), [(0.030, 0.11, 0.006, 0.0), (0.030, 0.11, 0.006, long)], n=2)
        # A board all along at the height of the trolley's edge, that took its knocks: in lengths, bolted to the frames.
        for a, b in {"back": ((2.10, 4.42),), "west": ((-5.90, -1.53), (-1.47, 4.30)), "east": ((-4.30, 0.0), (0.06, 5.90))}[name]:
            loft(p, "para_slat", w @ at(a, 0.42, 0.086, 90), [(0.016, 0.142, 0.007, 0.0), (0.024, 0.150, 0.009, 0.006), (0.024, 0.150, 0.009, b - a - 0.006), (0.016, 0.142, 0.007, b - a)], n=3)
            for k in range(1, n):
                x = -long / 2 + k * long / n
                if a + 0.05 < x < b - 0.05:
                    for y in (0.385, 0.455):
                        p.lathe("steel", w @ at(x, y, 0.0975, 0, FACE), [(0.013, 0), (0.012, 0.003), (0.005, 0.0036), (0, 0.0016)], 9)
            for k in range(int((b - a) / 1.1)):
                mark(p, w @ at(a + 0.4 + k * 1.1 + q.uniform(-0.2, 0.2), 0.42 + q.uniform(-0.03, 0.03), 0.0985), f"scrape{q.randint(1, 5)}", q.uniform(0.05, 0.11), q.uniform(-4, 4))
    # The wall with the door in it, both faces, and the door's own frame.
    for face, z, yaw, m in ((1, -14.0, 0, "para_pale"), (-1, -14.3, 180, "para_pale")):
        for a, b, y0, y1 in ((13.0 if face < 0 else 12.7, 15.2, 0, high), (17.2, 22.0 if face < 0 else 22.3, 0, high), (15.2, 17.2, 2.3, high)):
            w = at((a + b) / 2, 0, z, yaw)
            if face > 0 and y0 == 0:
                pressed_sheet(p, w @ at(0, 0, 0.036), b - a, 0.10, 1.36, m, round((b - a) * 2), 0.14, 0.024)
                pressed_sheet(p, w @ at(0, 0, 0.042), b - a, 1.32, high, m, round((b - a) * 2), high - 0.04, 0.024)
            else:
                plating(p, w, -(b - a) / 2, (b - a) / 2, y0, y1, m, z=0.012, longs=False, seams=(1.35,), fine=1.3)
    loft(p, "para_frame", at(13.95, 0.05, -14.0 + 0.040), [(2.5, 0.10, 0.006, 0.0), (2.5, 0.10, 0.006, 0.012)], n=2)
    loft(p, "para_frame", at(19.75, 0.05, -14.0 + 0.040), [(5.1, 0.10, 0.006, 0.0), (5.1, 0.10, 0.006, 0.012)], n=2)
    for s, x in ((-1, 15.2), (1, 17.2)):
        loft(p, "para_frame", at(x + s * 0.034, 0, -14.15) @ up(), [(0.092, 0.40, 0.020, 0.0), (0.092, 0.40, 0.020, 2.40)], n=4)
    loft(p, "para_frame", at(15.13, 2.348, -14.15, 90), [(0.40, 0.092, 0.020, 0.0), (0.40, 0.092, 0.020, 2.14)], n=4)
    p.box("steel", at(16.2, 0.006, -14.15), (2.0, 0.012, 0.36), 0.003)
    # Outside: the west side, folded like the round house; the east side stands in the sun, in pale plates like the ward's; the back is plain.
    pressed_sheet(p, at(12.7, 0, -20.15, -90) @ at(0, 0, 0.036), 12.3, -0.02, 1.36, "para_pale", 24, 0.05, 0.024)
    pressed_sheet(p, at(12.7, 0, -20.15, -90) @ at(0, 0, 0.042), 12.3, 1.32, high + 0.02, "para_pale", 24, high - 0.04, 0.024)
    plating(p, at(17.5, 0, -26.3, 180), -4.8, 4.8, -0.3, high, "para_pale", z=0.0, longs=False, seams=(), fine=3)
    e = at(22.3, 0, -20.0, 90)
    p.box("shadow", e @ at(0, high / 2, 0.003), (12.2, high, 0.004), 0)
    for i in range(6):
        for y0, y1 in ((0.10, 1.34), (1.355, high - 0.02)):
            c = e @ at(-5.08 + i * 2.032, (y0 + y1) / 2, 0.034, q.uniform(-0.2, 0.2), q.uniform(-0.2, 0.2))
            shell(p, "para_ward", c, (2.016, y1 - y0, 0.018), 0.020, 0.005)
            for a in (-1, 0, 1):
                for b in (-1, 1):
                    n = c @ at(a * 0.94, b * ((y1 - y0) / 2 - 0.06), 0.009, 0, FACE)
                    p.lathe("steel", n, [(0.022, 0), (0.021, 0.0025), (0.010, 0.0030), (0.010, 0.0065), (0, 0.0065)], 12)
    loft(p, "para_frame", e @ at(-6.1, 0.048, 0.020, 90), [(0.040, 0.092, 0.008, 0.0), (0.040, 0.092, 0.008, 12.2)], n=2)
    grab_rail(p, e @ at(0.4, 1.04, 0.043), 10.6, "para_rail", 0.085)
    # What was hung on the walls inside: reels of cord on a board, needles in a strip of felt, a list, hooks with empty sleeves.
    w = at(13.0, 0, -17.6, 90)
    shell(p, "para_frame", w @ at(0, 1.45, 0.070), (1.22, 0.80, 0.016), 0.02, 0.004)
    for i in range(5):
        for j in range(2):
            c = w @ at(-0.46 + i * 0.23, 1.62 - j * 0.30, 0.078)
            p.lathe("steel", c @ at(pitch=FACE), [(0.012, 0), (0.012, 0.090), (0, 0.092)], 10)
            if (i, j) in ((1, 0), (3, 1), (4, 0)):
                continue
            full = q.uniform(0.045, 0.085)
            for h in (0.006, 0.070):
                p.lathe("para_frame", c @ at(0, 0, h, 0, FACE), [(0.013, 0), (0.095, 0), (0.095, 0.004), (0.013, 0.004)], 22)
            p.lathe("cord", c @ at(pitch=FACE), [(0.013, 0.010), *[(full + (0.004 if k % 2 else 0.0), 0.010 + k * 0.0066) for k in range(10)], (0.013, 0.070)], 22)
            if q.random() < 0.6:
                cable(p, [c @ Vector(v) for v in ((full, 0.0, 0.04), (full + 0.004, -0.10, 0.045), (full - 0.02, -0.22, 0.05))], 0.0032, "cord", 5, 0.04)
    c = w @ at(1.02, 1.50, 0.062)
    shell(p, "para_quilt", c, (0.30, 0.22, 0.016), 0.012, 0.005)
    for k in range(9):
        if k in (2, 5, 6):
            continue
        p.pipe("steel", [c @ Vector(v) for v in ((-0.12 + k * 0.03, 0.085, 0.011), (-0.12 + k * 0.03, 0.02, 0.013), (-0.118 + k * 0.03, -0.085, 0.017), (-0.112 + k * 0.03, -0.112, 0.024))], 0.0021, 0.02, 5)
    b = at(13.98, 0, -14.3, 180)
    shell(p, "para_frame", b @ at(0, 1.52, 0.030), (1.12, 0.62, 0.014), 0.012, 0.004)
    mark(p, b @ at(-0.24, 1.53, 0.0375), "out", 0.50, 0.8)
    mark(p, b @ at(0.33, 1.56, 0.0375), "in", 0.40, -1.6)
    for x, y in ((-0.24, 1.77), (0.33, 1.75)):
        p.box("steel", b @ at(x, y, 0.042), (0.07, 0.024, 0.008), 0.002)
    e = at(22.0, 0, -15.7, -90)
    fit.hooks(p, e @ at(0, 1.72, 0.022), 5, 1.3)
    for k, (x, long) in enumerate(((-0.52, 1.02), (0.0, 0.98), (0.26, 1.04))):
        sleeve(p, e @ at(x, 1.70, 0.070 + 0.010 * k), 0.30, long, 20 + k, True)
    # The marks people made.
    shell(p, "para_ward", at(14.0, 1.72, -14.0 + 0.047), (1.56, 0.52, 0.010), 0.020, 0.003)  # its name, on a board across the folds
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, at(14.0 + a * 0.74, 1.72 + b * 0.22, -14.0 + 0.051, 0, FACE), 0.0070)
    mark(p, at(14.0, 1.72, -14.0 + 0.0535), "linen", 0.34)
    mark(p, at(17.52, 1.2, -14.0 + 0.0445), "grease2", 0.40)
    mark(p, at(18.2, 0.42, -14.0 + 0.0445), "scuff1", 0.30)
    # A table that folds down off the wall, folded up and strapped; and a line along the wall at the height of a hand, through eyes, to come back by.
    t = at(22.0, 0, -19.75, -90)
    for s in (-1, 1):
        p.box("para_frame", t @ at(s * 0.78, 1.16, 0.128), (0.060, 0.86, 0.020), 0.003)
        p.tube("steel", t @ Vector((s * 0.78 - 0.06, 0.785, 0.150)), t @ Vector((s * 0.78 + 0.06, 0.785, 0.150)), 0.010, 10)
        loft(p, "para_frame", t @ at(s * 0.66, 0.84, 0.192) @ up(), [(0.034, 0.022, 0.006, 0.0), (0.034, 0.022, 0.006, 0.62)], n=2)  # its legs, turned in flat
        tape(p, t, s * 0.42, 0.044, ((1.62, 0.115), (1.60, 0.178), (1.53, 0.179), (1.36, 0.179), (1.34, 0.178)))
        p.box("steel", t @ at(s * 0.42, 1.37, 0.184), (0.062, 0.046, 0.008), 0.002)
    shell(p, "para_ward", t @ at(0, 1.17, 0.160), (1.80, 0.72, 0.034), 0.030, 0.004)
    loft(p, "para_frame", t @ at(-0.66, 0.885, 0.200, 90), [(0.024, 0.030, 0.006, 0.0), (0.024, 0.030, 0.006, 1.32)], n=2)
    for a, b in ((-24.45, -20.95), (-18.55, -16.55)):
        n = round((b - a) / 0.75)
        eyes = [(21.86, 1.0, a + (b - a) * k / n) for k in range(n + 1)]
        for x, y, z in eyes:
            p.tube("steel", Vector((22.0, y, z)), Vector((21.875, y, z)), 0.006, 7)
            hoop(p, "steel", at(x, y, z, 0, FACE), 0.015, 0.0045, 12, 6)
        cable(p, [v for (c, e) in zip(eyes, eyes[1:]) for v in (c, (c[0], c[1] - 0.030, (c[2] + e[2]) / 2))] + [eyes[-1]], 0.006, "cord", 6, 0.12)
    # A lamp that is out, on the beam over the way in; and the cables to it.
    fit.hung_lamp(p, at(16.2, 2.60, -17.2, 90), 1.3, lit=False)
    fit.hung_lamp(p, at(16.2, 2.60, -21.6, 90), 1.3, lit=False)
    p.tube("alu", (16.2, 2.606, -17.80), (16.2, 2.606, -21.00), 0.011, 10)  # and from the one to the other in pipe, along under the bearers
    for z in (-17.86, -20.94):
        p.lathe("steel", at(16.2, 2.606, z, 0, 90), [(0.0112, -0.028), (0.017, -0.026), (0.017, 0.026), (0.0112, 0.028)], 12)
    for z in (-18.5, -20.0):
        p.box("steel", at(16.2, 2.618, z), (0.066, 0.016, 0.022), 0.002)
    for z in (-19.25,):
        for t in (-1, 1):
            p.tube("steel", Vector((16.2 + t * 0.013, 2.606, z)), Vector((16.2 + t * 0.013, 2.699, z)), 0.0035, 6)
        p.box("steel", at(16.2, 2.593, z), (0.034, 0.003, 0.018), 0)
    cable(p, [(16.2, 2.61, -16.55), (16.2, 2.62, -15.4), (16.2, 2.60, -14.42), (16.9, 2.50, -14.37), (17.6, 2.50, -14.37), (17.6, 1.6, -14.36)], 0.010, "cable", 7, 0.15)
    fit.box(p, at(17.6, 1.45, -14.3, 180) @ at(0, 0, 0.012), 0.20, 0.28, 0.09, "para_pale", 0, 5, "lamp_dead")
    on_walls(p, q)
    return p.done()


def on_walls(p, q):
    """What a hundred hands put on its walls and along them, and it is all at the posts: a cable to the lamps, clipped to one; rings to tie to; which
    bay this is; what trolleys did over the board; and one plate that is not the plate that was there."""
    west = lambda z, y, out=0.0: at(13.012 + out, y, z, 90)
    east = lambda z, y, out=0.0: at(21.988 - out, y, z, -90)
    # The cable: off the second lamp, along the bearer, down the post, into a switch.
    z = -21.5 + 0.056
    line = [(16.2, 2.598, z - 0.02), (16.05, 2.632, z), (15.0, 2.640, z), (13.5, 2.640, z), (13.36, 2.60, z + 0.004), (13.12, 2.36, z + 0.004), (13.045, 2.24, z), (13.040, 1.9, z), (13.040, 1.56, z), (13.050, 1.46, z + 0.03)]
    cable(p, line, 0.0075, "cable", 7, 0.10)
    for x in (15.7, 15.1, 14.5, 13.9):
        p.box("steel", at(x, 2.640, z - 0.004), (0.022, 0.026, 0.026), 0.002)
        p.box("steel", at(x, 2.662, z - 0.017), (0.022, 0.034, 0.003), 0.0005)
    for y in (2.12, 1.86, 1.62):
        p.box("steel", at(13.040, y, z - 0.004), (0.026, 0.022, 0.026), 0.002)
        p.box("steel", at(13.062, y, z - 0.017), (0.034, 0.022, 0.003), 0.0005)
    fit.box(p, west(-21.36, 1.36, 0.0), 0.13, 0.20, 0.075, "para_pale", 0, 9, "lamp_dead")
    # Rings, on posts here and there.
    for w in (west(-23.0, 1.50, 0.062), west(-18.5, 1.86, 0.062), east(-23.0, 1.46, 0.062), east(-17.0, 1.50, 0.062), east(-21.5, 1.86, 0.062)):
        p.box("steel", w @ at(0, 0, 0.002), (0.056, 0.070, 0.005), 0.002)
        for b in (-0.024, 0.024):
            nut(p, w @ at(0, b, 0.0045, 0, FACE), 0.0050)
        p.box("steel", w @ at(0, 0.004, 0.010), (0.026, 0.016, 0.014), 0.003)
        hoop(p, "steel", w @ at(0, -0.020, 0.014, 0, FACE - 8), 0.024, 0.0040, 14, 6)
    w = west(-18.5, 1.86, 0.062)  # one has a length of cord left in it
    cable(p, [w @ Vector(v) for v in ((-0.004, -0.044, 0.016), (0.004, -0.16, 0.022), (-0.012, -0.30, 0.014), (0.006, -0.44, 0.020), (0.0, -0.47, 0.018))], 0.0032, "cord", 5, 0.05)
    # Which bay.
    for k, z_ in enumerate((-23.75, -20.75, -17.75)):
        mark(p, west(z_ + 0.46, 2.12), f"bay{k + 1}", 0.115, q.uniform(-0.6, 0.6))
        mark(p, east(z_ + 0.46, 2.12), f"bay{k + 4}", 0.115, q.uniform(-0.6, 0.6))
    # Over the board and on the posts beside it, at the height of a trolley's corner.
    for z_, s in ((-24.9, west), (-23.6, west), (-22.3, west), (-20.6, west), (-19.4, west), (-16.4, west), (-15.2, west), (-22.4, east), (-21.0, east), (-18.1, east), (-17.4, east), (-16.2, east), (-15.0, east)):
        mark(p, s(z_ + q.uniform(-0.2, 0.2), 0.560 + q.uniform(-0.03, 0.06)), q.choice(("rub1", "rub2", "rub3")), q.uniform(0.055, 0.10), q.uniform(-3, 3))
        if q.random() < 0.6:
            mark(p, s(z_ + q.uniform(-0.4, 0.4), 0.27 + q.uniform(-0.05, 0.05)), q.choice(("rub1", "rub2", "rub3")), q.uniform(0.05, 0.08), q.uniform(-5, 5))
    # Mended: a plate off something else, over a hole.
    c = west(-22.28, 0.98)
    shell(p, "para_side", c @ at(0, 0, 0.0045), (0.72, 0.50, 0.005), 0.030, 0.0015)
    for i in range(6):
        for b in (-1, 1):
            p.lathe("steel", c @ at(-0.32 + i * 0.128, b * 0.222, 0.007, 0, FACE), [(0.0095, 0), (0.0085, 0.0022), (0.0040, 0.0030), (0, 0.0014)], 8)
    for i in (-1, 1):
        for b in (-0.1, 0.0, 0.1):
            p.lathe("steel", c @ at(i * 0.332, b, 0.007, 0, FACE), [(0.0095, 0), (0.0085, 0.0022), (0.0040, 0.0030), (0, 0.0014)], 8)
    # Two bags for what was still to be washed, on a rail between two posts; and a step to reach the top deck by, tied to its post.
    w = west(-20.75, 1.70, 0.0)
    p.box("para_slat", w @ at(0, 0, 0.012), (1.10, 0.090, 0.020), 0.003)
    for x in (-0.44, 0.44):
        nut(p, w @ at(x, 0, 0.022, 0, FACE), 0.0065)
    for x in (-0.36, -0.12, 0.12, 0.36):
        p.pipe("steel", [w @ at(x, 0, 0.022) @ Vector(v) for v in ((0, 0.012, 0), (0, 0.012, 0.030), (0, -0.036, 0.040), (0, -0.040, 0.064), (0, -0.008, 0.074))], 0.0052, 0.012, 8)
    for x, long, n_ in ((-0.36, 0.86, 41), (0.12, 0.78, 44)):
        sleeve(p, w @ at(x, -0.02, 0.040), 0.40, long, n_, True)
    e = east(-25.15, 0.62, 0.030)
    for x in (-0.11, 0.11):  # it hangs by its top tread on two pins
        shell(p, "steel", e @ at(x, 1.03, -0.026), (0.050, 0.090, 0.006), 0.005, 0.002)
        p.pipe("steel", [e @ Vector(v) for v in ((x, 0.970, -0.026), (x, 0.966, 0.062), (x, 0.975, 0.070), (x, 1.012, 0.071))], 0.0055, 0.010, 8)
    for s in (-1, 1):
        loft(p, "alu", e @ at(s * 0.20, 0, 0.030) @ up(), [(0.022, 0.056, 0.004, 0.0), (0.022, 0.056, 0.004, 1.12)], n=3)
        p.box("rubber", e @ at(s * 0.20, -0.012, 0.030), (0.028, 0.030, 0.062), 0.004)
    for k in range(4):
        shell(p, "alu", e @ at(0, 0.18 + k * 0.27, 0.034), (0.376, 0.030, 0.050), 0.005, 0.002)
    tape(p, e, 0.0, 0.030, [(0.70, -0.020), (0.72, 0.030), (0.735, 0.062), (0.75, 0.064), (0.77, 0.030), (0.78, -0.020)], 0.003)
    # What the feet of the racks did to the floor when they were set: an arc or two to a foot.
    for x in (15.14, 17.34, 19.54, 12.99):
        for k in range(2):
            mark(p, flat(x + q.uniform(-0.05, 0.13), -24.36 + 0.10 * k + q.uniform(-0.02, 0.05), q.uniform(-25, 25), 0.001), q.choice(("arc1", "arc2")), q.uniform(0.09, 0.14), laid=True)


def sleeve(p, where, w, long, seed, hung=False):
    """A pale bag that a sheet lived in, empty: gathered on a hook if `hung`, or standing limp in its slot. Its top edge at `where`."""
    push = Vector((seed * 1.9, seed * 0.6, 0))
    nu, nv = (26, 16) if hung else (12, 12)
    for side in (1, -1):
        rows = []
        for j in range(nv + 1):
            v, row = j / nv, []
            for i in range(nu + 1):
                u = i / nu * 2 - 1
                if hung:
                    full = min(1.0, v * 3.6)
                    wide = w * (0.16 + 0.70 * full ** 0.55 + 0.14 * v) / 2
                    deep = 0.030 * full * (0.6 + 0.8 * abs(noise.noise(Vector((u * 1.6, 3, 0)) + push)))
                    z = 0.045 + side * (0.008 + 0.010 * v * (1 - u * u)) + deep * (0.55 * math.sin(u * 4.6 + seed * 1.7 + 0.9 * v + 1.6 * noise.noise(Vector((u, v * 1.5, 0)) + push)) + 0.35 * math.sin(u * 11.3 + seed * 2.9 - 0.7 * v + 2.0 * noise.noise(Vector((u * 2, v, 4)) + push))) + 0.014 * noise.noise(Vector((u * 3, v * 5, 0)) + push)
                    row.append(where @ Vector((u * wide + 0.02 * noise.noise(Vector((v * 3, 1, 0)) + push), -v * long * (1 + 0.05 * u * (1 if seed % 2 else -1)) + 0.045 * u * u * v - 0.05 * abs(u) * (1 - full) - 0.018 * v * math.sin(u * 9.5 + seed * 1.7), z)))
                else:
                    sag = 0.030 * (1 - v) * (0.5 + 0.5 * math.sin(u * 4 + seed)) + 0.06 * (1 - v) ** 2 * (1 - u * u) * (seed % 3) * 0.5
                    row.append(where @ Vector((u * w / 2, -v * long - sag, side * 0.010 * (1 - u ** 4) + 0.016 * noise.noise(Vector((u * 2.2, v * 2.2, 0)) + push) + 0.006 * noise.noise(Vector((u * 6, v * 5, 0)) + push))))
            rows.append([p.bm.verts.new(c) for c in row])
        slot, out = p._slot("para_sleeve"), where.to_3x3() @ Vector((0, 0, side * 50.0))
        for a, b in zip(rows, rows[1:]):
            for i in range(nu):
                f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + out))


def linen_racks():
    """Forty slots in three bays, one behind the other from the front of the rack to the back, for a sheet to stand in on its edge; the names of who
    had which along the front; under them and over them blankets, folded."""
    p, q = Raw("LinenRacks"), random.Random(6)
    z0, z1 = -25.9, -24.5
    for x in (12.99, 15.14, 17.34, 19.54):
        for z in (z0 + 0.03, z1 - 0.03):
            loft(p, "para_frame", at(x, 0, z) @ up(), [(0.064, 0.056, 0.008, 0.0), (0.064, 0.056, 0.008, 2.20)], n=2)
            p.box("steel", at(x, 0.006, z), (0.12, 0.012, 0.10), 0.002)
        for y in (0.30, 1.32, 2.16):
            p.box("para_frame", at(x, y, (z0 + z1) / 2), (0.030, 0.044, z1 - z0 - 0.06), 0.004)
        for k in range(14):  # holes up the front of each post, to set a shelf by
            p.lathe("shadow", at(x, 0.16 + k * 0.15, z1 - 0.0015, 0, FACE), [(0.008, 0), (0, 0)], 9)
    first = 0
    for (a, b), n in zip(BAYS, SLOTS):
        m, w = (a + b) / 2, b - a
        for y in (0.65, 1.95):  # each deck: a frame with slats
            for z in (z0 + 0.03, z1 - 0.02):
                p.box("para_frame", at(m, y + 0.022, z), (w, 0.050, 0.034), 0.004)
            for k in range(9):
                p.box("para_slat", at(m, y + 0.038, z0 + 0.12 + k * 0.146), (w, 0.016, 0.104), 0.003)
        top = -24.80 if n == 13 else -24.75
        for s in (-1, 1):  # the combs: what stands between one slot and the next
            for y, h in ((0.735, 0.085), (1.775, 0.10)):
                p.box("para_slat", at(m + s * 0.47, y - 0.034 if y < 1 else y + 0.045, (z0 + z1) / 2), (0.030, 0.022, 1.36), 0.003)
                for k in range(n + 1):
                    z = top + 0.05 - k * PITCH
                    p.box("para_slat", at(m + s * 0.47, y + (0.012 if y < 1 else -0.006), z), (0.026, h, 0.012), 0.003)
            for z in (z0 + 0.10, z1 - 0.10):
                p.box("para_frame", at(m + s * 0.47, 1.885, z), (0.030, 0.13, 0.030), 0.003)
            # What each sleeve slid in on, and what it came up against at the back: rubbed to the metal, the one along its top, the other where corners hit it.
            for x in (0.030, -0.030):
                p.box("para_bare", at(m + s * 0.47 + x, 0.7325, (z0 + z1) / 2 + 0.01), (0.012, 0.004, 1.30), 0.001)
            p.box("para_bare", at(m + s * 0.40, 0.98, z0 + 0.052), (0.24, 0.060, 0.006), 0.002)
        for y in (0.98, 1.56):
            p.box("para_frame", at(m, y, z0 + 0.034), (w, 0.044, 0.028), 0.004)
        for k in range(n):  # a tag to a slot
            c = at(a + 0.085 + k * (w - 0.17) / (n - 1), 0.673, z1 - 0.003 + 0.004)
            p.box("alu", c @ at(0, 0, 0.0005), (0.142, 0.046, 0.002), 0.0005)
            if first + k != 21:
                mark(p, c @ at(0, 0, 0.0022, 0, 0, q.uniform(-1.6, 1.6)), f"slot{first + k + 1}", 0.036)
        first += n
        for k in q.sample(range(5, n - 1), {0: 6, 13: 4, 27: 5}[first - n]):  # it is a store, and unevenly full
            sleeve(p, at(m, 1.70, top - k * PITCH), 1.06, 0.93, first + k)
    # Blankets, square at the corners.
    mats = ("para_wool", "para_wool2", "para_wool", "para_wool3")
    for (a, b), piles in zip(BAYS, ((7, 9, 4), (8, 0, 5), (0, 6, 10))):
        p.box("para_slat", at((a + b) / 2, 0.05, -25.05), (b - a - 0.04, 0.020, 0.9), 0.004)
        for s in (-1, 1):
            p.box("para_frame", at((a + b) / 2, 0.02, -25.05 + s * 0.35), (b - a - 0.04, 0.04, 0.04), 0.004)
        for i, many in enumerate(piles):
            if many:
                pile(p, at(a + 0.40 + i * 0.64, 0.062, -24.92), many, 0.54, 0.44, mats, i * 7 + many, (-0.05, 0.06, 0.02)[i], {7: "square", 9: "leaning", 4: "loose", 8: "two", 5: "loose", 6: "square", 10: "leaning"}[many])
    for x, many in ((13.55, 6), (14.40, 8), (16.7, 3), (18.9, 5)):
        pile(p, at(x, 1.998, -24.95), many, 0.62, 0.46, mats, int(x * 3), 0.03 if many > 6 else -0.04, {6: "loose", 8: "two", 3: "square", 5: "leaning"}[many])
    for k in range(3):  # film on its roll, for the sheets
        c = at(15.5 + k * 0.17, 2.075 + (0.13 if k == 2 else 0) * 0, -25.05)
        p.lathe("para_sleeve", c @ at(0, 0, 0, 0, 90), [(0.030, -0.55), (0.072, -0.55), (0.074, -0.545), (0.074, 0.545), (0.072, 0.55), (0.030, 0.55)], 22)
        p.lathe("para_frame", c @ at(0, 0, 0, 0, 90), [(0, 0.56), (0.030, 0.56), (0.030, 0.54)], 14)
    return p.done()


def linen_roof():
    """Its roof, and the seam in it that opened. The plates on top are as pale as the deck; the lips of the seam have been pulled up a little toward the
    sun, a hand's breadth here and a finger's there, and the wadding between the two skins has gone to threads."""
    p, q = Raw("LinenRoof"), random.Random(5)
    x0, x1, z0, z1 = SLIT
    for a, b, c, d in ((12.7, x0, -26.3, -14.0), (x1, 22.3, -26.3, -14.0), (x0, x1, -26.3, z0), (x0, x1, z1, -14.0)):
        plating(p, at((a + b) / 2, 3.0, (c + d) / 2, 0, -90), -(b - a) / 2, (b - a) / 2, -(d - c) / 2, (d - c) / 2, "para_side", z=0.004, longs=False, seams=(-3.0, 0.0, 3.0) if b - a > 1 else (), fine=1.6)
        plating(p, at((a + b) / 2, 2.7, (c + d) / 2, 0, 90), -(b - a) / 2, (b - a) / 2, -(d - c) / 2, (d - c) / 2, "para_pale", z=0.0, longs=False, seams=(-2.0, 2.0) if b - a > 1 else (), fine=1.6)
    for z in POSTS:  # bearers across, each from the post at one wall to the post at the other; three of them stop at the seam
        for a, b in (((13.0, x0 - 0.05), (x1 + 0.05, 22.0)) if z0 < z < z1 else ((13.0, 22.0),)):
            loft(p, "para_frame", at(a, 2.662, z, 90), [(0.070, 0.076, 0.010, 0.0), (0.070, 0.076, 0.010, b - a)], n=2)
            for i in range(int((b - a) / 0.30)):
                for s in (-1, 1):
                    p.lathe("steel", at(a + 0.15 + i * 0.30, 2.6995, z + s * 0.058, 0, 180), [(0.0105, 0), (0.0095, 0.0022), (0.0040, 0.0028), (0, 0.0012)], 7)
        for x, way in ((13.012, 1), (21.988, -1)):  # and at either end a plate over the corner, two bolts in the post and two in the bearer
            corner_plate(p, x, z, way)
    # The two sides of the seam, 0.3 deep: skin, wadding, skin.
    for x, s in ((x0, -1), (x1, 1)):
        n = 100
        lines = {k: [] for k in ("top", "deep", "low")}
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n
            ends = min(1.0, min(i, n - i) / 9)
            up_ = ends * max(0.0, 0.030 + 0.045 * noise.noise(Vector((z * 1.3, s * 5, 0))) + 0.022 * noise.noise(Vector((z * 5.1, s * 3, 1))) + 0.010 * noise.noise(Vector((z * 17, s, 2))))
            jag = 0.012 * abs(noise.noise(Vector((z * 11, s * 7, 3)))) + 0.006 * abs(noise.noise(Vector((z * 31, s * 7, 3))))
            out = s * (0.004 + jag)
            lines["top"].append([Vector((x + s * 0.17, 3.006, z)), Vector((x + s * 0.09, 3.008 + up_ * 0.25, z)), Vector((x + out + s * 0.025, 3.006 + up_ * 0.7, z)), Vector((x + out, 3.006 + up_, z)), Vector((x + out + s * 0.002, 3.000 + up_, z)), Vector((x + out + s * 0.030, 2.996 + up_ * 0.6, z)), Vector((x + s * 0.09, 2.990, z))])
            w = 0.030 + 0.020 * noise.noise(Vector((z * 3, s, 8))) + 0.012 * noise.noise(Vector((z * 13, s, 8)))
            lines["deep"].append([Vector((x + s * 0.09, 2.990, z)), Vector((x + s * w, 2.95, z)), Vector((x + s * (w * 0.7 + 0.01), 2.86, z)), Vector((x + s * (w + 0.012), 2.78, z)), Vector((x + s * 0.06, 2.715, z))])
            down = ends * max(0.0, 0.012 + 0.025 * noise.noise(Vector((z * 1.9, s * 2, 9))))
            lines["low"].append([Vector((x + s * 0.06, 2.715, z)), Vector((x + s * (0.004 + jag), 2.708 - down, z)), Vector((x + s * (0.005 + jag), 2.700 - down, z)), Vector((x + s * 0.09, 2.694, z))])
        for key, mat, far in (("top", "para_side", 60), ("deep", "hull_foil", 0), ("low", "para_pale", -60)):
            slot = p._slot(mat)
            rows = [[p.bm.verts.new(v) for v in r] for r in lines[key]]
            for a, b in zip(rows, rows[1:]):
                for i in range(len(a) - 1):
                    f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
                    f.material_index, f.smooth = slot, True
                    m = f.calc_center_median()
                    f.normal_update()
                    want = Vector((-s * 0.8, 0.6 if key == "top" else (0.0 if key == "deep" else -0.6), 0))
                    p.inward.append((f, m + (f.normal if f.normal.dot(want) > 0 else -f.normal)))
        for k in range(16):  # threads
            z = q.uniform(z0 + 0.2, z1 - 0.2)
            a = Vector((x + s * 0.03, q.uniform(2.76, 2.96), z))
            b = a + Vector((-s * q.uniform(0.03, 0.075), q.uniform(-0.05, 0.05), q.uniform(-0.06, 0.06)))
            cable(p, [a, a.lerp(b, 0.5) + Vector((0, q.uniform(-0.02, 0.02), 0.01)), b], 0.0012, "cord", 4, 0.02)
    for z, s in ((z0, -1), (z1, 1)):
        p.box("para_frame", at((x0 + x1) / 2, 2.85, z + s * 0.006), (x1 - x0 + 0.02, 0.29, 0.010), 0.002)
    # Along each edge, outside: a lip. And one try at mending it: three straps put across, two of them gone.
    for a, b in (((12.7, -14.0), (22.3, -14.0)), ((22.3, -14.0), (22.3, -26.3)), ((12.7, -26.3), (12.7, -14.0))):
        o = (Vector((b[0], 0, b[1])) - Vector((a[0], 0, a[1]))).normalized().cross(Vector((0, 1, 0)))
        s = -1 if (Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)) + o - Vector((17.5, 0, -20))).length < (Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)) - Vector((17.5, 0, -20))).length else 1
        o = o * s
        way = Vector((b[0], 0, b[1])) - Vector((a[0], 0, a[1]))
        yaw = math.degrees(math.atan2(way.x, way.z))
        loft(p, "para_ward", at(a[0], 2.865, a[1], yaw) @ at((1 if (at(yaw=yaw) @ Vector((1, 0, 0))).dot(o) > 0 else -1) * 0.026), [(0.052, 0.31, 0.020, 0.0), (0.052, 0.31, 0.020, way.length)], n=4)
    for z, whole in ((-21.7, False), (-20.1, True), (-18.4, False)):
        for s, x in ((-1, x0 - 0.11), (1, x1 + 0.11)):
            p.box("alu", at(x, 3.013, z), (0.13, 0.008, 0.09), 0.002)
            for t in (-0.025, 0.025):
                nut(p, at(x, 3.017, z + t), 0.0075)
    return p.done()


# --- the lock ---------------------------------------------------------------------------------------

def lock_drum():
    """The drum one comes in by: 1.15 m in the clear, open toward the mast, its other end shut by a bulkhead with a round hatch in it. Its axis lies along z at
    1.15 m; its mouth looks along +z."""
    p = Raw("LockDrum")
    c = at(0, 1.15, 0)
    z = c @ at(0, 0, 0, 0, FACE)  # lathe along +z
    p.lathe("para_pale", z, [(1.300, -1.30), (1.300, 1.20), (1.315, 1.21), (1.345, 1.22), (1.355, 1.24), (1.355, 1.30), (1.340, 1.318), (1.190, 1.318), (1.168, 1.30), (1.150, 1.25), (1.150, -1.30)], 56)
    for h in (-1.12, -0.42, 0.30, 0.94):  # hoops round it, and round the inside of it
        p.lathe("para_frame", z, [(1.298, h - 0.032), (1.345, h - 0.030), (1.350, h - 0.022), (1.350, h + 0.022), (1.345, h + 0.030), (1.298, h + 0.032)], 56)
    for h in (-0.76, -0.06, 0.62):
        p.lathe("alu", z, [(1.151, h - 0.020), (1.140, h - 0.018), (1.140, h + 0.018), (1.151, h + 0.020)], 48)
    p.lathe("rubber", z, [(1.205, 1.316), (1.205, 1.332), (1.235, 1.332), (1.235, 1.316)], 48)
    for k in range(24):
        a = math.radians(k * 15 + 7.5)
        nut(p, c @ at(math.cos(a) * 1.285, math.sin(a) * 1.285, 1.316, 0, FACE), 0.0125)
    # A floor to walk on in it: a tread on two bearers, low.
    shell(p, "para_dark2", at(0, 0.030, 0, 0, -90), (0.90, 2.46, 0.010), 0.02, 0.002)
    for x in (-0.36, 0.36):
        p.box("para_frame", at(x, 0.012, 0), (0.05, 0.034, 2.40), 0.004)
    for k in range(12):
        p.box("steel", at(0, 0.0355, -1.1 + k * 0.2), (0.78, 0.003, 0.018), 0.001)
    # The bulkhead and its hatch, latched by six dogs that a lever throws all at once.
    shell(p, "para_frame", at(0, 1.175, -1.36), (2.40, 2.35, 0.12), 0.22, 0.02)
    w = c @ at(0, 0, -1.30)
    p.lathe("alu", w @ at(pitch=FACE), [(0.60, 0.0), (0.66, 0.0), (0.66, 0.030), (0.64, 0.044), (0.61, 0.044), (0.595, 0.030)], 48)
    p.lathe("rubber", w @ at(pitch=FACE), [(0.585, 0.010), (0.600, 0.036), (0.585, 0.036)], 44)
    p.lathe("para_pale", w @ at(pitch=FACE), [(0.585, 0.0), (0.585, 0.030), (0.570, 0.042), (0.47, 0.046), (0.44, 0.066), (0.30, 0.092), (0, 0.100)], 48)
    for k in range(6):
        d = w @ at(roll=k * 60 + 30)
        loft(p, "steel", d @ at(0.60, 0, 0.046), [(0.13, 0.050, 0.010, 0.0), (0.13, 0.050, 0.010, 0.016), (0.11, 0.036, 0.008, 0.022)], n=3)
        p.tube("steel", d @ Vector((0.16, 0, 0.104)), d @ Vector((0.56, 0, 0.066)), 0.009, 8)
    p.lathe("steel", w @ at(0, 0, 0.096, 0, FACE), [(0.17, 0), (0.17, 0.014), (0.05, 0.022), (0, 0.024)], 28)
    loft(p, "tag_red", w @ at(0.13, 0.05, 0.138, 0, 0, 24), [(0.40, 0.036, 0.015, 0.0), (0.42, 0.042, 0.018, 0.010), (0.40, 0.036, 0.015, 0.024)], n=4)
    # Rails to pull oneself in by, a hose for air with its cap on, a lamp that is out, cables along the top.
    for s in (-1, 1):
        a = math.radians(12)
        d = c @ at(s * math.cos(a) * 1.150, math.sin(a) * 1.150, 0.10) @ at(0, 0, 0, -90 * s) @ at(0, 0, 0, 0, -12)
        grab_rail(p, d, 1.9, "tag_red", 0.070)
        d = c @ at(s * 1.262, 0.10, 1.312)
        grab_rail(p, d @ at(roll=90), 0.52, "tag_red", 0.075)
    for k, (deg, r, m) in enumerate(((118, 0.016, "cable"), (120.6, 0.013, "cable_pale"), (122.8, 0.012, "cable"), (125, 0.016, "cable"))):
        a = math.radians(deg)
        cable(p, [c @ Vector((math.cos(a) * 1.128, math.sin(a) * 1.128, h)) for h in (-1.29, -0.6, 0.2, 1.0)] + [c @ Vector((math.cos(a) * 1.13, math.sin(a) * 1.13, 1.25))], r, m, 7, 0.12)
    fit.hung_lamp(p, c @ at(0, 1.128, -0.3, 90), 0.9, lit=False)
    # Its feet, and its name over the mouth.
    for h in (-0.77, 0.60):
        for s in (-1, 1):
            pierced(p, "para_frame", at(s * 0.80, 0, h), [(0, 0), (s * 0.55, 0), (s * 0.55, 0.05), (s * 0.40, 0.32), (0, 0.10)], [], 0.05, 0.008)
            shell(p, "steel", at(s * 1.18, 0.010, h, 0, -90), (0.44, 0.22, 0.02), 0.02, 0.003)
            for t in (-1, 1):
                nut(p, at(s * 1.32, 0.020, h + t * 0.072), 0.014)
    f = c @ at(0, 0, 0.32)
    for s in (-1, 1):  # painted on its flanks, where one sees it from beside
        cylinder_mark(p, c, "lock", 0.34, 1.300, -0.06, 90 - s * 58, s)
    shell(p, "alu", at(0, 2.71, 1.22, 0, 8), (0.98, 0.26, 0.006), 0.02, 0.002)
    for s in (-1, 1):
        p.tube("alu", (s * 0.40, 2.44, 1.20), (s * 0.40, 2.80, 1.215), 0.010, 8)
    mark(p, at(0, 2.71, 1.224, 0, 8), "lock", 0.17)
    return p.done()


def cylinder_mark(p, c, name, high, r, z, deg, s, cuts=8):
    """A mark on the flank of a drum that lies along z, reading level from beside it. `deg`: how far up round it; `s`: which flank."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, slot, laid = high * shape, p._slot("mark"), p.bm.faces.layers.int.get("laid")
    mid = math.radians(deg)
    def spot(a, b):  # a along it, b up it
        t = mid - s * 0 + (b * high / r) * (1 if s > 0 else -1)
        return c @ Vector((math.cos(t) * (r + 0.003), math.sin(t) * (r + 0.003), z - s * a * wide))
    for k in range(cuts):
        a, b = k / cuts - 0.5, (k + 1) / cuts - 0.5
        f = p.bm.faces.new([p.bm.verts.new(spot(*v)) for v in ((-0.5, a), (0.5, a), (0.5, b), (-0.5, b))])
        f.material_index, f.smooth, f[laid] = slot, True, 1
        m = f.calc_center_median()
        p.inward.append((f, c @ (((c.inverted() @ m) * 9))))
        for l, (e, d) in zip(f.loops, ((-0.5, a), (0.5, a), (0.5, b), (-0.5, b))):
            l[p.marked].uv = (u0 + (u1 - u0) * (e + 0.5), v0 + (v1 - v0) * (d + 0.5))


# --- up at the shade --------------------------------------------------------------------------------

def boom():
    """A length of one of the fifteen booms, along x: three thin tubes, battens, and wires across. It came folded up flat, a bay on a bay."""
    p, w = Raw("BoomLength"), BOOM
    at_ = ((0.0, 0.085), (-0.080, -0.055), (0.080, -0.055))
    for y, z in ((b, a) for a, b in at_):
        p.tube("para_boom", (0, y, z), (w, y, z), 0.0085, 6)
        p.lathe("alu", at(0.0, y, z, 0, 0, 90), [(0.0086, -0.030), (0.014, -0.026), (0.014, 0.026), (0.0086, 0.030)], 8)
    pts = [Vector((0, b, a)) for a, b in at_]
    for k in range(4):
        x = Vector((0.02 + k * w / 4, 0, 0))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            p.tube("para_boom", pts[a] + x, pts[b] + x, 0.0045, 5)
            o = Vector((w / 4, 0, 0))
            p.tube("steel", pts[a] + x, pts[b] + x + o, 0.0016, 3)
    return p.done()


def needle():
    """As long as a hand, bent a little, its eye still threaded. Its eye is nought; its point is along +x."""
    p = Raw("Needle")
    line = [Vector((0.004 + t * 0.190, 0.022 * math.sin(t * 2.4), 0)) for t in (k / 14 for k in range(15))]
    rows = around(line, 1.0, 8)
    skin(p, "steel", [[c + (v - c) * (0.0034 if k < 9 else 0.0034 * max(0.05, (14 - k) / 6)) for v in r] for k, (c, r) in enumerate(zip(line, rows))])
    hoop(p, "steel", at(0.0, 0.0, 0, 0, FACE), 0.0062, 0.0019, 12, 6)
    line = curve([(0.0, 0.0, 0.002), (-0.03, -0.03, 0.01), (-0.09, -0.16, 0.02), (-0.14, -0.30, -0.02), (-0.22, -0.34, -0.05), (-0.32, -0.22, -0.03), (-0.42, -0.02, 0.0)], 0.02)
    skin(p, "cord", around(line, 0.0042, 6), ends=False)
    return p.done()


def stitch():
    """One pass of the cord across the seam, from the hole in the one lip to the hole in the other: 1 m along x, to be drawn as long as it has to be."""
    p = Raw("Stitch")
    for s in range(3):
        rows = []
        for k in range(41):
            t, a = k / 40, k / 40 * math.tau * 9 + s * math.tau / 3
            y = -0.035 * math.sin(t * math.pi)
            c = Vector((t - 0.5, y + 0.0070 * math.cos(a), 0.0070 * math.sin(a)))
            rows.append([c + Vector((0, math.cos(h * math.tau / 5), math.sin(h * math.tau / 5))) * 0.0074 for h in range(5)])
        skin(p, "cord", rows, ends=False)
    for s in (-1, 1):
        p.lathe("para_patch", at(s * 0.5, 0.002, 0), [(0.034, 0), (0.033, 0.0014), (0.010, 0.002)], 14)
    return p.done()


# --- all of it ----------------------------------------------------------------------------------------

PAGES = {
    "stem": (4096, ["StemFoot", "StemRing", "StemShoes", "StemGuides", "LeverPost", "LeverArm", "LeverRod", "MastLength", "Standoff", "CordLength", "CordEnd", "Head"]),
    "house": (2048, ["HouseSlate", "HouseQuilt", "HouseBoard", "HouseBare", "HouseCoil", "HouseShelf", "HousePost", "LockDrum"]),
    "deck": (1024, ["DeckRim"]),
    "side": (2048, ["Rails", "Trolley"]),
    "ward": (2048, ["WardPipes", "WardPlain", "WardGone", "WardNew", "WardRail", "DoorWall", "DoorLeaf"]),
    "wait": (2048, ["AlcoveA", "AlcoveB", "Eave"]),
    "linen": (4096, ["LinenWalls", "LinenRoof"]),
    "racks": (2048, ["LinenRacks"]),
    "over": (1024, ["BoomLength", "Needle", "Stitch", *[f"MastNo{k}" for k in range(1, 13)], *[f"WardNo{k}" for k in range(1, 11)], "WardName"]),
}


def draw():
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/parasol_deck.json").read_text()).items()})
    obs = [stem_foot(), stem_ring(), stem_shoes(), stem_guides(), lever_post(), lever_arm(), lever_rod(), mast_length(), standoff(), cord_length(), cord_end(), head(),
           house_wall("HouseSlate", in_slate, 1), house_wall("HouseQuilt", in_quilt, 2, out_patch), house_wall("HouseBoard", in_board, 3, out_number), house_wall("HouseBare", in_bare, 4), house_wall("HouseCoil", in_coil, 5), house_wall("HouseShelf", in_shelf, 6), lock_drum(),
           rim(),
           rails(), trolley(), ward_bay("WardPipes", 1, bay_pipes), ward_bay("WardPlain", 2, bay_plain), ward_bay("WardGone", 3, None, True), ward_bay("WardNew", 4, None, None, 0), ward_rail(), house_post(), door_wall(), door_leaf(),
           alcove("AlcoveA", told_a), alcove("AlcoveB", told_b), eave(), linen_walls(), linen_roof(), linen_racks(), boom(), needle(), stitch(), *[mast_number(k) for k in range(1, 13)], *[number(k) for k in range(1, 11)], ward_letters()]
    # Each by itself, but for the linen room, which shades itself.
    for k, ob in enumerate(obs):
        if not ob.name.startswith("Linen"):
            ob.location = (60.0 + (k % 8) * 25.0, 60.0 + (k // 8) * 25.0, 0)
    bpy.context.view_layer.update()
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def main(out, quick=False):
    obs = draw()
    fit.settle_marks(obs)
    for ob in obs:
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    # No lamp burns out here. Its light is worked out as it goes round: kit/shaft.gdshaderinc.
    s["lane"], s["dark"], s["lit"], s["shaft"] = [0.0, 100.0], 1, "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
