"""What the three mills of Mill Hall 4 stand in: the pads each drum floats on, the girders under them, the plate at its cold end that its metal is
drawn out through, and the stand its sand comes in by.

blender --background --factory-startup --python tools/blender/seats.py -- <work.blend>
Made as tools/blender/mills.py is, and with its tools. Drawn round one point: x along the drum's axle, y up, the deck at -1.2, the axle at 6.2.
What turns, and the ring that turns it, are drawn in mills.py. docs/superpowers/specs/2026-12-31-the-hall-again.md, part 4, has the story.

The sum, done once. A shell of 60 mm plate, 11.2 m across and 9.7 long: 2 pi 5.6 x 9.7 x 0.06 x 7850 = 160 t. Its lining, 70 mm of the same on the
whole: 185 t. Ends, flanges and the rotor: 55 t. So 400 t, 3.9 MN as heavy as things are here; what is in it floats, and does not count. On four pads
30 degrees to either side of straight down that is 3.9 / (4 cos 30) = 1.13 MN each. A pad is 0.92 by 0.62, so the oil has to come in at 2 MPa on the
mean, and does at 4. Jacked up beside a pad, two cylinders share 2 MN: 1 MN each at 70 MPa is a ram 135 mm across. The leg under a pad is two webs of 28 mm,
0.9 m wide at the least: 1.13 MN over 0.05 m2 is 22 MPa, a tenth of what the steel stands. It is so thick not to be strong but to be stiff, for
the film is a tenth of a millimetre; the ribs are there so that a web that thin and 1.4 m high cannot bow, one to every 0.45 m (sixteen times its
thickness). Between two frames of the ship, 2 m apart, the girder bends by 0.6 MNm: 25 MPa, and a twentieth of a millimetre.

FIXED, because the game counts on it:
- the origin: halls/mill_hall.gd stands MillBase and MillDies at (3, 1.2, 30 | 54 | 78), and the drum's axle 6.2 over that.
- names MillBase (mill/mill_solid.gd makes it solid) and MillDies. SeatPlain is what is felt of MillBase and of all the rest, and is never seen.
- the cold face: the dies' two rings and how many (mill/mill_cold.gd RINGS, FACE, PROUD), the two gutters its bars roll down by and the way down
  from them, the front of the plate (frost lies 8 mm before it), the hole of the eye (its fire is 130 mm out, 0.84 across).
- the number, painted by halls/mill_hall.gd at (-2.05, 0.35, -4.45), facing -z: there has to be a plate just behind it.
- the feed's branch comes down on x 8.25 to y 6.9 (Feed), and Feed itself is climbed: its line and its girth stay.
- where all this meets the deck: 1.24 by 7.9 under each girder, the cold stand's 1.5 by 6.6, the two cold lines, the feed stand's 1.5 round.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import shapes  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of, stub  # noqa: E402
from sides import along, flange, strap  # noqa: E402
from parts import FACE, curve, flex, loft, pierced, rounded, shell, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "base": (4096, ["MillBase"]),
    "pads": (4096, ["SeatCradles", "MillDies", "SeatPad", "SeatPadNew", "SeatTray", "SeatCan", "SeatJacks", "SeatRib", "SeatSays1", "SeatSays2", "SeatSays3"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
D, AX, R = -1.2, 6.2, 5.6  # the deck, the axle, the drum's shell
TYRE = R + 0.036  # what rides on the pads: mills.py turns it bright
CRADLES = (-2.05, 3.55)
LEAN = 30.0  # degrees from straight down to a pad
SEAT = 6.17  # how far from the axle the top of a leg is
G = D + 0.805  # the top of a girder
FX = -6.20  # the cold face
MILLS = (30.0, 54.0, 78.0)  # as in halls/mill_hall.gd
DARK, CAST = "st_dark", "st_cast"
DIES = ((4.46, 24, "st_ring", 0.040, 0.190), (3.05, 24, "steel", 0.025, 0.135))  # radius, how many, what the nose is of, the hole, the flange


# --- small things -------------------------------------------------------------------------------------------------------

def side(x):
    """Facing -x: what is drawn in x and y lies along z and y."""
    return at(x, 0, 0, -90)


def hexed(p, w, r, mat="steel", tail=1.0, sides=8):
    """A washer, a nut and the end of its bolt, standing along y. As few faces as will do."""
    p.lathe(mat, w, [(r * 1.80, 0.0), (r * 1.66, r * 0.26), *([(r * 1.2, r * 0.26)] if r > 0.018 else [])], sides)
    p.lathe(mat, w, [(r * 1.52, r * 0.24), (r * 1.52, r * 1.35), (r * 1.28, r * 1.55), (0, r * 1.55)] if r > 0.024 else [(r * 1.52, r * 0.24), (r * 1.52, r * 1.5), (0, r * 1.5)], 6)
    if tail:
        p.lathe(mat, w, [(r * 0.86, r * 1.48), (r * 0.80, r * (1.6 + tail)), (0, r * (1.6 + tail))], 6)


def head(p, w, r, mat="steel"):
    """The head of a bolt among many."""
    p.lathe(mat, w, [(r * 1.62, 0.0), (r * 1.62, r * 1.15), (r * 1.40, r * 1.30), (0, r * 1.30)] if r > 0.02 else [(r * 1.62, 0.0), (r * 1.58, r * 1.25), (0, r * 1.25)], 6)


def wrist(p, w, r=0.036, mat="steel", told=True):
    """A bolt as thick as a wrist: a washer cut from plate, a nut, half a nut to lock it, and what stands out of it. A stripe of paint was drawn
    across the lot when it was tight, and says whether it has turned since."""
    p.lathe(mat, w, [(r * 2.05, 0.0), (r * 2.05, r * 0.30), (r, r * 0.30)], 11)
    for y, h, turn in ((r * 0.30, r * 1.60, 0), (r * 1.93, r * 0.92, 13)):
        p.lathe(mat, w @ at(yaw=turn), [(r * 1.58, y), (r * 1.70, y + r * 0.14), (r * 1.70, y + h - r * 0.14), (r * 1.52, y + h), (0, y + h)], 6)
    p.lathe(mat, w, [(r * 0.94, r * 2.8), (r * 0.94, r * 4.0), (r * 0.80, r * 4.18), (0, r * 4.18)], 11)
    if told:
        q = w @ at(yaw=30)
        p.box("st_tell", q @ at(0, r * 1.45, r * 1.50), (r * 0.42, r * 2.7, r * 0.05), 0)
        p.box("st_tell", q @ at(0, r * 0.32, r * 1.95), (r * 0.42, r * 0.06, r * 0.9), 0)


def fillet(p, a, b, n1, n2, w=0.011, mat=DARK, step=0.0, seed=1):
    """A weld along the corner from a to b between two plates that face n1 and n2. With `step` it is as uneven as a hand is."""
    a, b, n1, n2 = Vector(a), Vector(b), Vector(n1), Vector(n2)
    n, q = max(1, round((b - a).length / step)) if step else 1, random.Random(seed)
    rows = []
    for k in range(n + 1):
        c, f = a.lerp(b, k / n), w * (q.uniform(0.78, 1.24) if step else 1)
        rows.append([c - (n1 + n2) * 0.002, c + n2 * f, c + (n1 + n2) * f * 0.62, c + n1 * f])
    skin(p, mat, rows)


def cake(p, line, out, wide, high, seed, step=0.13):
    """Dust that stuck where it was wet, packed along the foot of a thing: `line` runs along the corner. `out` is away from what stands there; or None,
    and the line goes all the way round it."""
    pts = [Vector(c) for c in line]
    round_, dots = out is None, []
    if round_:
        mid = sum(pts, Vector()) / len(pts)
        for k, a in enumerate(pts):
            b, z = pts[(k + 1) % len(pts)], pts[k - 1]
            n = max(1, round((b - a).length / step))
            for t in range(n):
                c, o = a.lerp(b, t / n), Vector((-(b - a).z, 0, (b - a).x)).normalized()
                o = o if o.dot(c - mid) > 0 else -o
                if not t:
                    o2 = Vector((-(a - z).z, 0, (a - z).x)).normalized()
                    o = (o + (o2 if o2.dot(c - mid) > 0 else -o2)).normalized()
                dots.append((c, o, 1.0))
    else:
        n = max(2, round((pts[1] - pts[0]).length / step))
        o = Vector(out).normalized()
        dots = [(pts[0].lerp(pts[1], k / n), o, min(1.0, 0.12 + min(k, n - k) * 0.45)) for k in range(n + 1)]
    rows, q = [], random.Random(seed)
    for c, o, ends in dots:
        f = (0.34 + 1.1 * max(0.0, noise.noise(c * 1.5 + Vector((seed, 0, 0))) + 0.40) + 0.34 * noise.noise(c * 6.3 + Vector((0, seed, 0))) + q.uniform(-0.05, 0.05)) * ends
        w, h = wide * f, high * f
        rows.append([c - o * 0.006 + Vector((0, -0.003, 0)), c + o * w + Vector((0, -0.003, 0)), c + o * w * 0.55 + Vector((0, h * 0.15, 0)), c + o * w * 0.20 + Vector((0, h * 0.52, 0)), c - o * 0.006 + Vector((0, h, 0))])
    skin(p, "st_cake", rows, loop=round_)


def lying(p, mat, w, line, up_=1.0):
    """A flat thing of no thickness, lying in x and z of `w`: oil."""
    f = p.bm.faces.new([p.bm.verts.new(w @ Vector((x, 0, z))) for x, z in line])
    f.material_index, f.smooth = p._slot(mat), True
    p.inward.append((f, w @ Vector((0, 50 * up_, 0))))


def pool(rx, rz, seed, n=36):
    q = Vector((seed * 3.3, 0, 0))
    out = []
    for k in range(n):
        a = k * math.tau / n
        f = 1 + 0.42 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, 0)) + q) + 0.16 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, 2)) + q)
        out.append((rx * f * math.cos(a), rz * f * math.sin(a)))
    return out


def sector(r0, r1, a, wide, n=5):
    """A piece of a flat ring, `wide` degrees about a."""
    turn = [math.radians(a + wide * (t / n - 0.5)) for t in range(n + 1)]
    return [(r1 * math.cos(t), r1 * math.sin(t)) for t in turn] + [(r0 * math.cos(t), r0 * math.sin(t)) for t in reversed(turn)]


def pad_frame(x0=0.0, s=1):
    """On top of a leg: y toward the drum's axle, z up along the curve, away from the middle. For s -1 the whole of it is turned about, not mirrored."""
    return at(x0, 0, 0, 0 if s > 0 else 180) @ at(0, AX, 0, 0, -LEAN) @ at(0, -SEAT, 0)


def leg_spot(u, out=0.0):
    """On the top of a leg, `u` along it from its middle and `out` away from the axle: (z, y)."""
    a = math.radians(LEAN)
    return ((SEAT + out) * math.sin(a) + u * math.cos(a), AX - (SEAT + out) * math.cos(a) + u * math.sin(a))


# --- a cradle -------------------------------------------------------------------------------------------------------------

LEG_IN, LEG_OUT = 2.25, 3.90  # where a leg stands on its girder


def girder(p, x0, seed):
    """A box of 30 mm plate, welded to the deck over three of the ship's frames, its ribs standing where the legs over it come down."""
    p.box(DARK, at(x0, D + 0.015, 0), (1.24, 0.030, 7.9), 0.004)
    hand = [[(z + a, D + 0.40 + b) for a, b in rounded(0.36, 0.24, 0.115, 5)] for z in (-1.02, 1.02)]
    low, high = D + 0.030, G - 0.035
    for u in (-1, 1):
        x = x0 + u * 0.455
        pierced(p, DARK, side(x), [(-3.85, low), (3.85, low), (3.85, high), (-3.85, high)], hand, 0.030, 0.003)
        for z in (-1.02, 1.02):  # a flat bar bent and welded round each hole, for the edge that was cut
            rim = [at(x + u * 0.004, D + 0.40, z, -90) @ Vector((a, b, 0)) for a, b in rounded(0.376, 0.256, 0.123, 5)]
            skin(p, DARK, [[c + Vector((dx, 0, 0)) + (c - Vector((c.x, D + 0.40, z))).normalized() * dr for dx, dr in ((-0.035, 0), (0.035, 0), (0.035, 0.010), (-0.035, 0.010))] for c in rim], loop=True)
        for z in (-3.70, -3.40, -3.10, -2.75, -2.40, -1.62, -0.42, 0.42, 1.62, 2.40, 2.75, 3.10, 3.40, 3.70):
            w, a, b = 0.100, low, high
            line = [(0, a + 0.035), (0.035, a), (w, a), (w, b), (0.035, b), (0, b - 0.035)]
            pierced(p, DARK, at(x + u * 0.015, 0, z, 0 if u > 0 else 180), line, [], 0.018, 0)
            for t in (-1, 1):
                fillet(p, (x + u * 0.015, a + 0.04, z + t * 0.009), (x + u * 0.015, b - 0.04, z + t * 0.009), (u, 0, 0), (0, 0, t), 0.009)
        fillet(p, (x + u * 0.015, low, -3.85), (x + u * 0.015, low, 3.85), (u, 0, 0), (0, 1, 0), 0.014)
        fillet(p, (x0 + u * 0.62, D, -3.95), (x0 + u * 0.62, D, 3.95), (u, 0, 0), (0, 1, 0), 0.020, step=0.11, seed=seed + u)
        cake(p, [(x + u * 0.016, low, -3.8), (x + u * 0.016, low, 3.8)], (u, 0, 0), 0.12, 0.060, seed * 5 + u, 0.18)
    for s in (-1, 1):
        p.box(DARK, at(x0, (low + high) / 2, s * 3.862), (0.94, high - low, 0.028), 0.004)
        fillet(p, (x0 - 0.62, D, s * 3.95), (x0 + 0.62, D, s * 3.95), (0, 0, s), (0, 1, 0), 0.020, step=0.11, seed=seed + 7 * s)
    p.box(DARK, at(x0, G - 0.0175, 0), (1.16, 0.035, 7.86), 0.005)
    cake(p, [(x0 + a, D, b) for a, b in ((-0.62, -3.95), (0.62, -3.95), (0.62, 3.95), (-0.62, 3.95))], None, 0.15, 0.040, seed * 3)


def leg(p, x0, s, seed):
    """What stands on a girder and holds one pad square to the drum: two webs, a plate to either end, ribs in the line of the load, and a thick top."""
    (za, ya), (zb, yb) = leg_spot(-0.54, 0.05), leg_spot(0.50, 0.05)
    line = [(s * LEG_IN, G), (s * LEG_OUT, G), (s * zb, yb), (s * za, ya)]
    for u in (-1, 1):
        x = x0 + u * 0.40
        pierced(p, DARK, side(x), line, [], 0.028, 0.003)
        fillet(p, (x + u * 0.014, G, s * LEG_IN), (x + u * 0.014, G, s * LEG_OUT), (u, 0, 0), (0, 1, 0), 0.020, step=0.07, seed=seed + u)
        # Ribs: down from under the pad along the load, and one to either hand, each to a rib of the girder.
        for top, foot, wide in ((-0.40, 2.40, 0.10), (-0.02, 3.10, 0.15), (0.36, 3.70, 0.10)):
            (z1, y1), z0 = leg_spot(top, 0.05), foot
            a, b = Vector((x + u * 0.014, G, s * z0)), Vector((x + u * 0.014, y1, s * z1))
            way, o = (b - a).normalized(), Vector((u, 0, 0))
            t = way.cross(o) * 0.010
            long = (b - a).length
            rim = [(0.0, 0.03), (0.03, 0.0), (wide, 0.0), (wide, long - 0.02), (0.03, long), (0.0, long - 0.03)]
            skin(p, DARK, [[a + o * c + way * d + t * e for c, d in rim] for e in (-1, 1)])
            for e in (-1, 1):
                fillet(p, a + way * 0.05 + t * e, b - way * 0.05 + t * e, o, t.normalized() * e, 0.012)
                fillet(p, a + t * e, a + t * e + o * wide, t.normalized() * e, (0, 1, 0), 0.019)
    for (z0, y0), (z1, y1), k in (((LEG_IN + 0.03, G), (za + 0.03, ya), -1), ((LEG_OUT - 0.03, G), (zb - 0.03, yb), 1)):
        a, b = Vector((x0, y0, s * z0)), Vector((x0, y1, s * z1))
        p.box("st_wet" if k < 0 else DARK, aim(a, b), (0.78, (b - a).length, 0.022), 0.003)  # the inner one leans back under the tray, and has been oiled for as long
        if k < 0:
            cake(p, [(x0 - 0.40, G, s * (z0 + k * 0.012)), (x0 + 0.40, G, s * (z0 + k * 0.012))], (0, 0, s * k), 0.12, 0.05, seed + k)
    # The top, 50 mm, planed: 1.14 by 1.06.
    f = pad_frame(x0, s)
    p.box(DARK, f @ at(0, -0.025, -0.02), (1.14, 0.050, 1.06), 0.005)
    p.box("steel", f @ at(0, 0.0012, 0), (1.06, 0.0024, 0.98), 0)
    rim = []
    for k in range(17):
        u = -0.54 + 1.08 * k / 16
        r = 0.008 + 0.016 * max(0, noise.noise(Vector((u * 5, seed * 1.7, 0))) + 0.15)
        c = f @ Vector((u, -0.006, -0.551))
        rim.append([c + (f.to_3x3() @ Vector((0, math.cos(t) * h, -math.sin(t)))) * r for t, h in ((0.0, 0.8), (0.9, 1), (1.8, 1), (2.7, 2.0), (3.4, 3.0))])
    skin(p, "st_oil", rim)
    lying(p, "st_oil", at(x0 + 0.04, G + 0.0022, s * 2.0), pool(0.36, 0.20, seed, 26))


def riser(p, x0, s, seed):
    """Each pad has its own pipe, up out of the deck beside its leg: thumb thick, clipped, bright at the height of a hand. And the wire of its heat."""
    x, z = x0 + s * 0.70, s * 3.30
    top = 0.60
    p.pipe("st_pipe", [(x, D, z), (x, top, z)], 0.016, 0, 10)
    p.lathe("st_held", at(x, 0.10, z), [(0.0166, -0.17), (0.0172, -0.12), (0.0172, 0.13), (0.0166, 0.18)], 10)
    p.lathe(DARK, at(x, D, z), [(0.075, 0), (0.075, 0.012), (0.045, 0.016), (0.030, 0.05), (0.017, 0.055)], 11)
    for y in (-0.62, 0.36):
        p.box("steel", at(x - s * 0.10, y, z), (0.20, 0.030, 0.006), 0.001)
        p.lathe("steel", at(x, y, z), [(0.017, -0.016), (0.023, -0.014), (0.023, 0.014), (0.017, 0.016)], 10)
        p.box(DARK, at(x0 + s * (0.474 if y < G else 0.420), y, z), (0.012, 0.120, 0.06), 0.002)
        for t in (-0.042, 0.042):
            stub(p, along((x0 + s * (0.480 if y < G else 0.426), y + t, z), (s, 0, 0)), 0.009)
    # A valve that only shuts, a tee with a cold eye in it to see the oil go by, and the joint the hose is on.
    p.lathe("st_brass", at(x, top - 0.42, z), [(0.017, -0.055), (0.030, -0.055), (0.030, -0.030), (0.038, -0.022), (0.038, 0.022), (0.030, 0.030), (0.030, 0.055), (0.017, 0.055)], 11)
    p.lathe("steel", along((x, top - 0.42, z), (0, 0, s)), [(0.018, 0.0), (0.018, 0.052), (0.011, 0.056), (0.011, 0.070), (0, 0.070)], 9)
    p.box("tag_red", at(x, top - 0.385, z + s * 0.075), (0.016, 0.115, 0.010), 0.004)
    p.lathe("st_brass", at(x, top, z), [(0.017, -0.05), (0.029, -0.05), (0.029, 0.0), (0.034, 0.004), (0.034, 0.030), (0.017, 0.032)], 6)
    b = at(x0 + s * 0.414, -0.02, s * 3.62, s * 90)  # the box its wire comes in to
    shell(p, "st_cast", b @ at(0, 0, 0.040), (0.17, 0.22, 0.080), 0.012, 0.004)
    for a in (-0.066, 0.066):
        for c in (-0.09, 0.09):
            stub(p, b @ at(a, c, 0.080, 0, FACE), 0.006)
    p.pipe("cable", [b @ Vector((0, -0.10, 0.04)), b @ Vector((0, -0.22, 0.04)), (x0 + s * 0.60, G + 0.05, s * 3.60), (x0 + s * 0.665, G - 0.12, s * 3.55), (x0 + s * 0.655, G - 0.45, s * 3.54), (x0 + s * 0.665, D, s * 3.55)], 0.009, 0.06, 7)
    p.lathe("steel", at(x0 + s * 0.665, D, s * 3.55), [(0.032, 0), (0.032, 0.010), (0.021, 0.014), (0.021, 0.038), (0.010, 0.046)], 9)
    p.box("steel", at(x0 + s * 0.565, G - 0.30, s * 3.548), (0.205, 0.022, 0.005), 0.001)
    p.box("steel", at(x0 + s * 0.4725, G - 0.30, s * 3.520), (0.005, 0.022, 0.060), 0.001)
    stub(p, along((x0 + s * 0.475, G - 0.30, s * 3.505), (s, 0, 0)), 0.008)
    p.lathe("steel", at(x0 + s * 0.66, G - 0.30, s * 3.55), [(0.010, -0.012), (0.015, -0.010), (0.015, 0.010), (0.010, 0.012)], 8)


def tray_hooks(p, x0, s):
    """Two flats the tray hangs on by its lip."""
    for u in (-1, 1):
        for z0, z1, y0, y1 in ((1.95, 2.58, 0.450, 0.486),):
            p.box(DARK, at(x0 + u * 0.642, (y0 + y1) / 2, s * (z0 + z1) / 2), (0.012, 0.050, z1 - z0), 0.002)
        a, b = Vector((x0 + u * 0.642, 0.45, s * 2.05)), Vector((x0 + u * 0.642, -0.10, s * 2.44))
        p.box(DARK, aim(a, b), (0.012, (b - a).length, 0.045), 0.002)
        p.box(DARK, at(x0 + u * 0.53, -0.08, s * 2.44), (0.24, 0.10, 0.012), 0.002)
        p.box(DARK, at(x0 + u * 0.53, 0.45, s * 2.575), (0.24, 0.07, 0.012), 0.002)


def sump(p, x0, s):
    """Where a tray's pipe goes in: a cup on the girder, with a strainer's lid; and out of the girder it goes home under the deck."""
    p.lathe(DARK, at(x0, G, s * 1.98), [(0.10, 0), (0.10, 0.012), (0.075, 0.016), (0.075, 0.11), (0.090, 0.112), (0.090, 0.128), (0.050, 0.130), (0.050, 0.06), (0, 0.06)], 14)


def cradles(p):
    for k, x0 in enumerate(CRADLES):
        girder(p, x0, 3 + k * 11)
        for s in (-1, 1):
            leg(p, x0, s, 20 + k * 5 + s)
            riser(p, x0, s, 40 + k)
            tray_hooks(p, x0, s)
            sump(p, x0, s)
        # Where the jacks go, between the pads: two thick plates let into the top.
        for z in (-0.74, 0.74):
            p.box("st_bare", at(x0, G + 0.010, z), (0.46, 0.020, 0.46), 0.003)
    # The number's plate: a sheet stood off the end of the leg on four flats, to keep a hauler off the pipes behind it.
    x0, z = CRADLES[0], -4.415
    line = rounded(1.12, 1.32, 0.03, 3)
    pierced(p, "st_plate", at(x0, 0.35, z, 180), line, [], 0.008, 0.002)
    for y, z1 in ((-0.20, -3.88), (0.86, -3.62)):
        for u in (-0.42, 0.42):
            p.box(DARK, at(x0 + u * 0.88, y, (z + z1) / 2), (0.012, 0.075, z1 - z), 0.002)
            p.box(DARK, at(x0 + u * 0.88 + math.copysign(0.03, u), y, z + 0.010), (0.07, 0.075, 0.012), 0.002)
            hexed(p, at(x0 + u * 0.88 + math.copysign(0.036, u), y, z - 0.004, 0, -FACE), 0.013, tail=0)
            foot, top = Vector((0, G, -LEG_OUT + 0.03)), Vector((0, leg_spot(0.50, 0.05)[1], -leg_spot(0.50, 0.05)[0] + 0.03))
            c = foot.lerp(top, (y - G) / (top.y - G))
            c.x, out = x0 + u * 0.72, (top - foot).normalized().cross(Vector((1, 0, 0)))
            out = out if out.z < 0 else -out
            p.box(DARK, aim(c + out * 0.016 - (top - foot).normalized() * 0.07, c + out * 0.016 + (top - foot).normalized() * 0.07), (0.150, 0.140, 0.012), 0.002)
            for k in (-1, 1):
                hexed(p, along(c + out * 0.022 + Vector((-math.copysign(0.030, u), 0, 0)) + (top - foot).normalized() * k * 0.042, out), 0.011, tail=0.6)


# --- a pad ------------------------------------------------------------------------------------------------------------------

def pad(name, new=False):
    """One pad on its ball. From the leg up: three thicknesses of shim, the base with a bolt at each corner, half a ball in its cup, the pad, and on that
    a finger of white metal that the drum has never touched but twice. Two cheeks keep it from being walked out sideways."""
    p, w = Raw(name), pad_frame()
    body, base = ("st_new", "st_new") if new else (CAST, DARK)
    for k, (t, a, b, mat) in enumerate(((0.012, 1.02, 0.93, "steel"), (0.006, 1.035, 0.945, "st_brass"), (0.002, 1.05, 0.955, "steel"))):
        y = (0.0026, 0.0150, 0.0214)[k]
        p.box(mat, w @ at((0.006, -0.008, 0.004)[k], y + t / 2, (0.0, 0.006, -0.004)[k]), (a, t, b), 0)
        tab = (0.30, -0.12, -0.34)[k]
        p.box(mat, w @ at(tab, y + t / 2, -b / 2 - 0.022), (0.07, t, 0.06), 0)  # by which it was driven in and will be driven out
    y = 0.0245
    p.box(base, w @ at(0, y + 0.030, 0), (1.06, 0.060, 0.96), 0.008)
    y += 0.060
    for u in (-1, 1):
        for v in (-1, 1):
            wrist(p, w @ at(u * 0.445, y, v * 0.395), 0.034, "steel", not new or (u, v) != (1, -1))
    p.lathe(body, w, [(0.36, y), (0.36, y + 0.045), (0.335, y + 0.060), (0.300, y + 0.110), (0.285, y + 0.112)], 22)  # the cup
    ball = [(0.292 * math.cos(math.radians(a)), y + 0.075 + 0.17 * math.sin(math.radians(a))) for a in (8, 22, 36, 50, 62)]
    p.lathe("steel", w, ball, 22)
    y0 = y + 0.215  # its foot. Its face is a film's breadth from the drum
    at_ = lambda z: SEAT - math.sqrt((TYRE + 0.0025) ** 2 - z * z)  # noqa: E731
    zs = [-0.31 + 0.62 * k / 6 for k in range(7)]
    for mat, lo, hi, a, over in ((body, y0, 0.018, 0.46, 0.0), ("st_white", None, 0.0, 0.452, -0.004)):
        rows = []
        for z in zs:
            z_ = z * (1 + over / 0.31)
            top = at_(z_) - hi
            foot = top - 0.018 if lo is None else lo + 0.05 * max(0.0, abs(z) / 0.31 - 0.5) * 2
            rows.append([w @ Vector(q) for q in (((-a, foot, z_), (a, foot, z_), (a, top, z_), (-a, top, z_)) if lo is None else ((-a + 0.10, foot, z_), (a - 0.10, foot, z_), (a, foot + 0.075, z_), (a, top - 0.014, z_), (a - 0.014, top, z_), (-a + 0.014, top, z_), (-a, top - 0.014, z_), (-a, foot + 0.075, z_)))])
        skin(p, mat, rows)
    for v in (-1, 1):  # and what is always being squeezed out of there
        rim, q = [], random.Random(5 + v + 9 * new)
        for k in range(18):
            u = -0.458 + 0.916 * k / 17
            t = v * 0.311
            c, f = w @ Vector((u, at_(t) - 0.012, t)), 0.007 * q.uniform(0.7, 1.7)
            rim.append([c + w.to_3x3() @ Vector((0, h * f, v * d * f)) for h, d in ((1.2, -0.3), (0.9, 0.9), (-0.6, 1.1), (-2.2, 0.35), (-3.0, -0.3))])
        skin(p, "st_oil", rim)
    # The cheeks, and the two set screws in each that hold the pad by its middle and still let it rock.
    for u in (-1, 1):
        pierced(p, base, w @ at(u * 0.512, y, 0, 90), [(-0.20, 0), (0.20, 0), (0.16, 0.07), (0.13, 0.34), (-0.13, 0.34), (-0.16, 0.07)], [], 0.034, 0.004)
        fillet(p, w @ Vector((u * 0.529, y, -0.19)), w @ Vector((u * 0.529, y, 0.19)), w.to_3x3() @ Vector((u, 0, 0)), w.to_3x3() @ Vector((0, 1, 0)), 0.012, base)
        for v in (-0.075, 0.075):
            hexed(p, w @ at(u * 0.529, y + 0.265, v, 0, 0, -u * 90), 0.015)
    # What wipes the drum as it leaves: a strip of felt in a holder, screwed on, and it leaves a bright edge.
    for u in (-0.36, 0.36):
        p.box("steel", w @ at(u, 0.38, 0.37), (0.05, 0.22, 0.010), 0.002)
        p.box("steel", w @ at(u, 0.30, 0.34), (0.05, 0.010, 0.07), 0.002)
        hexed(p, w @ at(u, 0.40, 0.376, 0, 90), 0.009)
    p.box("steel", w @ at(0, 0.462, 0.380), (0.98, 0.060, 0.008), 0.002)
    p.box("st_felt", w @ at(0, 0.490, 0.372), (0.97, 0.052, 0.014), 0.003)
    # Oil: a pipe into each of its two pockets off one block, and the hose down to the riser. On the other cheek's side its heat.
    b = w @ at(0.462, 0.385, -0.16)
    p.box("st_brass", b @ at(0.020, 0, 0), (0.050, 0.060, 0.075), 0.004)
    p.box("st_brass", w @ at(0.480, 0.385, 0.19), (0.040, 0.050, 0.050), 0.004)
    p.pipe("st_pipe", [b @ Vector((0.030, 0, 0.03)), b @ Vector((0.030, 0.004, 0.10)), b @ Vector((0.105, 0.004, 0.13)), b @ Vector((0.105, 0.004, 0.23)), b @ Vector((0.030, 0.0, 0.26)), b @ Vector((0.030, 0.0, 0.34))], 0.009, 0.03, 7)
    x, z = 0.70, 3.30
    start_ = b @ Vector((0.045, 0, 0))
    flex(p, [start_, start_ + Vector((0.09, -0.02, 0.02)), (x + 0.03, 0.90, z - 0.12), (x + 0.012, 0.80, z - 0.01), (x, 0.632, z)], 0.017, "rubber", False, "steel", 8)
    c = w @ at(-0.462, 0.40, 0.17)
    p.lathe("steel", c @ at(roll=90), [(0.016, -0.004), (0.016, 0.03), (0.026, 0.032), (0.026, 0.085), (0.020, 0.095), (0, 0.095)], 11)
    p.pipe("cable", [c @ Vector((-0.06, 0.0, 0.02)), c @ Vector((-0.06, -0.02, 0.09)), (-0.60, 0.74, 3.33), (-0.56, 0.32, 3.33), (-0.48, 0.18, 3.36), (-0.414, 0.18, 3.36)], 0.006, 0.05, 6)
    p.lathe("steel", along((-0.413, 0.18, 3.36), (-1, 0, 0)), [(0.019, 0.0), (0.019, 0.014), (0.013, 0.018), (0.0064, 0.030)], 9)
    # Where it is always wet: a skin of oil on the base, thick along its lower edge, and hung in a lip there.
    lying(p, "st_oil", w @ at(0.02, y + 0.0015, -0.40), [(u, v) for u, v in ((-0.34, 0.10), (-0.12, 0.13), (0.10, 0.09), (0.33, 0.14), (0.37, -0.02), (0.36, -0.078), (-0.36, -0.078), (-0.38, 0.02))][::-1])
    rim = []
    for k in range(25):
        u = -0.52 + 1.04 * k / 24
        r = 0.007 + 0.006 * max(0, noise.noise(Vector((u * 7, 3.1 if new else 1.7, 0))) + 0.2) * 2
        c = w @ Vector((u, y - 0.052, -0.482))
        rim.append([c + (w.to_3x3() @ Vector((0, math.cos(t), -math.sin(t)))) * r * (1.0 if t < 3 else 1.6) for t in (0.0, 0.9, 1.8, 2.7, 3.6)])
    skin(p, "st_oil", rim)
    p.done()


def tray():
    """Folded out of 3 mm sheet: four sides, a lip turned out to hang by, a spout. It has been full for a hundred years: the oil has a skin, and dust
    has settled on the skin."""
    p = Raw("SeatTray")
    x, z0, z1, y0, y1 = 0.625, 1.94, 2.575, 0.345, 0.478
    ring = lambda a, y, b=0.0: [Vector((u, y, v)) for u, v in ((-x + a, z0 + a), (x - a, z0 + a), (x - a, z1 - a), (-x + a, z1 - a))]  # noqa: E731
    skin(p, "st_sheet", [ring(0.013, y0), ring(-0.001, y1 - 0.003), ring(-0.028, y1 - 0.003), ring(-0.028, y1), ring(0.002, y1), ring(0.016, y0 + 0.003)])
    lying(p, "st_oil", at(0, y1 - 0.030, 0), [(c.x, c.z) for c in ring(0.004, 0)])
    q = random.Random(8)
    for k in range(5):  # rafts of dust on it, gathered in the corners
        lying(p, "st_scum", at((-0.50, 0.46, 0.22, -0.18, 0.51)[k], y1 - 0.0292 + k * 0.0002, (2.02, 2.03, 2.45, 2.50, 2.44)[k]), pool((0.10, 0.12, 0.17, 0.12, 0.08)[k], (0.06, 0.07, 0.07, 0.045, 0.09)[k], 30 + k + q.random(), 20))
    p.lathe("steel", at(0, y0, 1.98), [(0.055, 0.004), (0.055, -0.012), (0.030, -0.016), (0.030, -0.05)], 11)
    p.tube("st_pipe", (0, y0 - 0.03, 1.98), (0, G + 0.09, 1.98), 0.024, 11)
    p.lathe("steel", at(0, y0 - 0.20, 1.98), [(0.024, -0.03), (0.038, -0.03), (0.038, 0.03), (0.024, 0.03)], 6)
    p.done()


def can():
    """Mill 3's lost tray: its pipe's cup stands open, and somebody has put the bottom of an oil drum there instead, cut down with a torch."""
    p = Raw("SeatCan")
    c, r, n = at(0.10, G, 2.02 - 0.34, 0, 0, 0), 0.285, 30
    lip = [0.29 + 0.012 * math.sin(k * 1.3) + 0.010 * math.sin(k * 3.1 + 1) for k in range(n)]
    ring = lambda rad, y: [c @ Vector((rad * math.cos(k * math.tau / n), y[k] if isinstance(y, list) else y, rad * math.sin(k * math.tau / n))) for k in range(n)]  # noqa: E731
    skin(p, "st_can", [ring(r - 0.008, 0.0), ring(r + 0.006, 0.004), ring(r + 0.006, 0.018), ring(r, 0.026), ring(r, 0.145), ring(r + 0.010, 0.155), ring(r, 0.166), ring(r, lip), ring(r - 0.003, lip), ring(r - 0.003, 0.02)])
    lying(p, "st_oil", c @ at(0, 0.232, 0), [(r * 0.99 * math.cos(k * math.tau / n), r * 0.99 * math.sin(k * math.tau / n)) for k in range(n)])
    lying(p, "st_oil", at(0.14, G + 0.0052, 2.02 - 0.28), pool(0.46, 0.36, 4))
    p.done()


def jacks():
    """Two flat cylinders on the thick plates of mill 3's near girder, screwed up to the drum and locked there, a hose from each to one hand pump."""
    p = Raw("SeatJacks")
    x0 = CRADLES[0]
    pump = at(x0 - 0.10, G, 1.42, 8)
    for s in (-1, 1):
        z = s * 0.74
        lean = math.degrees(math.asin(z / TYRE))
        up_ = AX - math.sqrt(TYRE ** 2 - z ** 2)
        c, y = at(x0 + 0.02 * s, 0, z, 17 * s), G + 0.020
        for k, (a, t, mat) in enumerate(((0.44, 0.060, "st_bare"), (0.42, 0.060, "st_pack"), (0.43, 0.040, "st_bare"))):
            p.box(mat, c @ at(0.006 * k, y + t / 2, -0.008 * k, 3 * k * s), (a, t, a), 0.003)
            y += t
        p.lathe("st_jack", c, [(0, y), (0.142, y), (0.150, y + 0.008), (0.150, y + 0.300), (0.138, y + 0.315), (0.095, y + 0.315)], 22)
        p.lathe("steel", c, [(0.118, y + 0.316), (0.128, y + 0.322), (0.128, y + 0.372), (0.118, y + 0.378), (0.070, y + 0.378)], 16)  # the nut that takes the load once it is up
        top = up_ - 0.066
        p.lathe("st_held", c, [(0.0675, y + 0.37), (0.0675, top - 0.03)], 14)
        for k in range(4):  # the thread the nut runs on
            p.lathe("steel", c, [(0.068, y + 0.40 + k * 0.022), (0.0715, y + 0.406 + k * 0.022), (0.068, y + 0.412 + k * 0.022)], 14)
        h = at(x0 + 0.02 * s, up_, z, 0, -lean)
        p.lathe("steel", h, [(0, -0.075), (0.085, -0.075), (0.105, -0.060), (0.105, -0.045)], 14)
        p.box("st_bare", h @ at(0, -0.031, 0), (0.34, 0.030, 0.30), 0.004)
        p.box("st_felt", h @ at(0, -0.0085, 0), (0.36, 0.015, 0.31), 0.003)
        for a in (-1, 1):  # what it is carried by
            p.pipe("steel", [c @ Vector((a * 0.148, y + 0.17, -0.06)), c @ Vector((a * 0.195, y + 0.17, -0.06)), c @ Vector((a * 0.195, y + 0.17, 0.06)), c @ Vector((a * 0.148, y + 0.17, 0.06))], 0.008, 0.02, 7)
        o = c @ Vector((0.0, y + 0.050, -s * 0.150 if s < 0 else -0.150))
        way = (o - (c @ Vector((0, y + 0.050, 0)))).normalized()
        p.lathe("st_brass", along(o, way), [(0.024, -0.006), (0.024, 0.030), (0.017, 0.034), (0.017, 0.060)], 6)
        o = o + way * 0.05
        e = pump @ Vector((-0.10 + 0.085 * s, 0.055, -0.080))  # into the near side of the pump, each by its own joint
        away = pump.to_3x3() @ Vector((0, 0, -1))
        flex(p, [o, o + way * 0.12 + Vector((-0.05, -0.02, 0)), (x0 - 0.40, G + 0.020, z * 0.35 + 0.1), (x0 - 0.42 + 0.03 * s, G + 0.018, 0.86), e + away * 0.24 + Vector((-0.04, -0.036, 0)), e + away * 0.09, e + away * 0.045], 0.011, "rubber", False, "steel", 8)
        p.lathe("st_brass", along(e, away), [(0.019, -0.004), (0.019, 0.018), (0.024, 0.020), (0.024, 0.040), (0.010, 0.046)], 6)
    # The pump: a tank with a block on its end, and a bar to work it by. It stands where it was left, on the girder.
    c = pump
    loft(p, "st_jack", c @ at(0.0, 0.012, 0, 0, -90), [(0.46, 0.16, 0.02, 0.0), (0.46, 0.16, 0.02, 0.115), (0.44, 0.14, 0.02, 0.125)], n=2)
    p.box("steel", c @ at(-0.20, 0.075, 0), (0.075, 0.120, 0.12), 0.006)
    p.lathe("steel", c @ at(-0.20, 0.135, 0), [(0.026, 0), (0.026, 0.045), (0.014, 0.048), (0.014, 0.10), (0, 0.10)], 11)
    p.pipe("steel", [c @ Vector((-0.215, 0.215, 0)), c @ Vector((0.10, 0.262, 0)), c @ Vector((0.36, 0.300, 0.01))], 0.012, 0.03, 8)
    p.lathe("tag_red", aim(c @ Vector((0.24, 0.2825, 0.006)), c @ Vector((0.37, 0.3015, 0.0105))), [(0, -0.068), (0.017, -0.066), (0.017, 0.062), (0, 0.068)], 9)
    for y, z in ((0.232, 0.0),):
        p.box("steel", c @ at(-0.20, y, z), (0.030, 0.050, 0.040), 0.004)
    p.done()


def rib_on():
    """Mill 2, the leg toward the stair: a crack ran out from under the top plate. It was holed at both ends, and a rib stood over it, by hand, in a hurry."""
    p = Raw("SeatRib")
    x0, u, s = CRADLES[0], -1, -1
    x = x0 + u * 0.414
    (z1, y1) = leg_spot(0.17, 0.05)
    a, b = Vector((x, G + 0.30, s * 3.42)), Vector((x, y1 - 0.02, s * z1))
    way, o = (b - a).normalized(), Vector((u, 0, 0))
    t = way.cross(o) * 0.0125
    long = (b - a).length
    rim = [(0.0, 0.0), (0.05, 0.0), (0.135, 0.09), (0.135, long), (0.0, long)]
    skin(p, "st_mend", [[a + o * c + way * d + t * e for c, d in rim] for e in (-1, 1)])
    for e in (-1, 1):  # beads as fat as a finger, laid from below in short runs
        q, rows = random.Random(9 + e), []
        n = round(long / 0.016)
        for k in range(n + 1):
            c = a + way * (long * k / n) + t * e
            f = 0.017 * (1 + 0.16 * math.sin(k * 1.9) + q.uniform(-0.12, 0.12)) * (0.55 if k % 17 == 0 else 1)
            v = t.normalized() * e
            rows.append([c - o * 0.002, c + v * f * 1.15, c + v * f * 0.78 + o * f * 0.60, c + v * f * 0.25 + o * f * 1.05, c + o * f * 1.2 - v * 0.003])
        skin(p, "st_bead", rows)
    p.done()


# --- the cold end -------------------------------------------------------------------------------------------------------------

def cold_end(p):
    """The end that never turns: the metal floats against it, freezes in the dies and is drawn out over the aisle."""
    c = at(FX, AX, 0, -FACE)  # flat things on it: x along the hall, y up, z out over the aisle
    f = at(FX, AX, 0, 0, 0, 90)  # y of the lathe out over the aisle
    # Its rim: two rings of plate with a shell between them, and a gusset every fifteen degrees. It was rolled in halves, and they are bolted at the axle's height.
    p.lathe(DARK, f, [(5.24, -1.25), (5.98, -1.25), (5.98, -1.215), (5.735, -1.215), (5.735, 0.375), (6.03, 0.375), (6.03, 0.425), (5.43, 0.425)], 84)
    p.lathe("steel", f, [(5.43, 0.425), (5.41, 0.465), (5.30, 0.470), (5.266, 0.44), (5.262, 0.05), (5.03, 0.036)], 84)  # the lip, and the gutter bars roll round by
    for k in range(24):
        a = k * 15 + 7.5
        if min(abs((a - b + 180) % 360 - 180) for b in (0, 180, 230, 310)) < 7.4 or 250 < a < 290:
            continue
        w = at(FX, AX, 0, -FACE) @ at(0, 0, 0, 0, 0, a)
        pierced(p, DARK, w @ at(0, 0, 0, 0, FACE), [(5.735, -1.215), (5.97, -1.215), (5.97, -1.10), (5.86, -0.90), (5.86, 0.05), (6.02, 0.26), (6.02, 0.375), (5.735, 0.375)], [], 0.018, 0)
    for a in (0, 180):
        w = c @ at(0, 0, 0, 0, 0, a)
        for t in (-1, 1):
            p.box(DARK, w @ at(5.885, t * 0.024, -0.42), (0.30, 0.036, 1.56), 0.004)
        for k in range(6):
            for t in (-1, 1):
                hexed(p, w @ at(5.915, t * 0.042, -1.06 + k * 0.255, 0, 0, 0 if t > 0 else 180), 0.020)
    for k in range(72):
        if k != 50:
            head(p, c @ at(0, 0, 0, 0, 0, k * 5 + 2.5) @ at(5.885, 0, 0.425, 0, FACE) @ at(yaw=k * 23), 0.0225, "st_stud" if k * 7 % 11 < 4 else DARK)
    for k in range(8):  # it came in eighths: where two of them meet, a strap is let in behind and bolted through both
        q = c @ at(0, 0, 0, 0, 0, k * 45)
        p.box("shadow", q @ at(5.725, 0, 0.4270), (0.59, 0.006, 0.0024), 0)
        for r_ in (5.52, 5.66, 5.78):
            for t in (-0.052, 0.052):
                head(p, q @ at(r_, t, 0.425, 0, FACE), 0.0195)
    # The plate: wedges of fired stone on an iron back, with the gap each was given to grow into. A wedge is held by two plugs.
    p.lathe("cast_dark", f, [(5.22, 0.0), (2.50, 0.0)], 44)
    for k in range(12):
        a = k * 30 - 75
        for r0, r1, wide, n in ((3.50, 4.99, 29.5, 7), (2.68, 3.46, 29.2, 4)):
            mat = "st_tile_new" if (k, n) in ((4, 7), (9, 4)) else "st_tile"
            pierced(p, mat, c @ at(0, 0, 0.005), sector(r0, r1, a, wide, n), [], 0.070, 0.004)
        for r, d in ((4.86, -11.5), (4.86, 11.5), (3.60, -10), (3.60, 10)):
            q = c @ at(0, 0, 0.040, 0, 0, a + d) @ at(r, 0, 0, 0, FACE)
            p.lathe("steel", q, [(0.030, 0.0), (0.028, 0.004), (0.012, 0.004), (0.010, -0.004), (0, -0.004)], 9)
    # The inner gutter, for the copper, and the two rails it drops between.
    p.lathe("steel", f, [(2.64, 0.04), (2.64, 0.20), (2.615, 0.215), (2.55, 0.24), (2.42, 0.24), (2.40, 0.10)], 60)
    for s in (-1, 1):
        q = c @ at(s * 0.118, -3.98, 0)
        pierced(p, "steel", q @ at(0, 0, 0.17), rounded(0.016, 2.60, 0.002, 1), [], 0.25, 0.002)
        p.box("steel", q @ at(s * 0.035, 0, 0.047), (0.075, 2.60, 0.012), 0.002)
        for y in (-1.15, -0.40, 0.40, 1.15):
            hexed(p, q @ at(s * 0.045, y, 0.053, 0, FACE), 0.012, tail=0)
    p.box("st_held", c @ at(0, -3.98, 0.048), (0.205, 2.60, 0.012), 0.002)
    # The middle: a dished cover on six ribs, and in it the glass the melt is seen through.
    p.lathe(DARK, f, [(2.40, 0.02), (2.40, 0.185), (2.385, 0.20), (2.06, 0.20), (2.04, 0.235), (1.26, 0.50)], 60)
    p.lathe(DARK, f, [(1.26, 0.50), (1.26, 0.575), (1.245, 0.59), (1.03, 0.59)], 46)
    p.lathe("steel", f, [(1.03, 0.59), (1.03, 0.655), (0.985, 0.665), (0.89, 0.62), (0.84, 0.50), (0.82, 0.10)], 46)
    p.lathe("shadow", f, [(0.84, 0.10), (0, 0.10)], 40)
    for k in range(6):
        q = c @ at(0, 0, 0, 0, 0, k * 60 + 30)
        pierced(p, DARK, q @ at(0, 0, 0, 0, FACE), [(1.26, 0.49), (2.04, 0.225), (2.04, 0.30), (1.90, 0.36), (1.40, 0.565), (1.26, 0.572)], [], 0.020, 0.002)
    for k in range(24):
        head(p, c @ at(0, 0, 0, 0, 0, k * 15 + 7.5) @ at(2.24, 0, 0.20, 0, FACE), 0.0175)
    for k in range(12):
        head(p, c @ at(0, 0, 0, 0, 0, k * 30 + 15) @ at(1.14, 0, 0.59, 0, FACE), 0.0145)
    for k in range(3):  # a guard for it, of three flats on edge
        q = c @ at(0, 0, 0.68, 0, 0, k * 120 + 90)
        p.box("steel", q @ at(0.49, 0, 0), (0.98, 0.014, 0.060), 0.003)
        p.box("steel", q @ at(0.965, 0, -0.018), (0.09, 0.07, 0.012), 0.002)
    p.lathe("steel", c @ at(0, 0, 0.68, 0, FACE), [(0, -0.036), (0.045, -0.036), (0.045, 0.036), (0, 0.036)], 11)


def cold_stand(p):
    """What the rim stands in: two webs cut to its curve with ribs between them, welded down as the girders are. One small door to rake the dust out by,
    and before it the chute the bars go down."""
    fr, back = FX - 0.262, FX + 1.13  # its two webs
    seat = 5.745
    top = [(z, AX - math.sqrt(seat ** 2 - z * z)) for z in [3.02 - 6.04 * k / 22 for k in range(23)]]
    line = [(-3.22, D + 0.04), (3.22, D + 0.04), (3.16, 1.02), *top, (-3.16, 1.02)]
    door_at = (0.93, -0.44)  # z, y
    round_ = lambda z, y, r, n=30: [(z + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]  # noqa: E731
    p.box(DARK, at((fr + back) / 2, D + 0.02, 0), (1.54, 0.04, 6.60), 0.005)
    for x, o in ((fr, -1), (back, 1)):
        holes = [round_(z, -0.36, 0.24) for z in (-2.42, 2.42)] + ([[(door_at[0] + a, door_at[1] + b) for a, b in rounded(0.52, 0.46, 0.05, 3)]] if o < 0 else [round_(z, -0.42, 0.20) for z in (-0.72, 0.72)])
        pierced(p, DARK, side(x), line, holes, 0.026, 0.003)
        fillet(p, (x + o * 0.013, D + 0.04, -3.2), (x + o * 0.013, D + 0.04, 3.2), (o, 0, 0), (0, 1, 0), 0.015, step=0.13, seed=3)
        cake(p, [(x + o * 0.03, D + 0.04, -3.15), (x + o * 0.03, D + 0.04, 3.15)], (o, 0, 0), 0.085, 0.05, 12 + o)
        fillet(p, ((fr + back) / 2 + o * 0.77, D, -3.3), ((fr + back) / 2 + o * 0.77, D, 3.3), (o, 0, 0), (0, 1, 0), 0.020, step=0.12, seed=5 + o)
        for z in (-3.02, -1.86, -1.42, 1.42, 1.86, 3.02):
            high = min(1.0, AX - math.sqrt(seat ** 2 - z * z)) - 0.03
            pierced(p, DARK, at(x + o * 0.013, 0, z, 0 if o > 0 else 180), [(0, D + 0.075), (0.035, D + 0.04), (0.095, D + 0.04), (0.095, high - 0.10), (0.035, high), (0, high)], [], 0.018, 0.002)
            for t in (-1, 1):
                fillet(p, (x + o * 0.013, D + 0.08, z + t * 0.009), (x + o * 0.013, high - 0.02, z + t * 0.009), (o, 0, 0), (0, 0, t), 0.010)
        q = random.Random(31 + o)
        skin(p, DARK, [[Vector((x + o * (0.012 + h * f), 0.10 + v * f, -3.17 + 6.34 * k / 60)) for h, v in ((0.0, -0.013), (0.006, -0.006), (0.006, 0.006), (0.0, 0.013))] for k in range(61) for f in (q.uniform(0.8, 1.2),)])
        for z in (-2.42, 2.42):
            rim = [Vector((x, b, a)) for a, b in round_(z, -0.36, 0.247)]
            mid = Vector((x, -0.36, z))
            skin(p, DARK, [[q + Vector((dx, 0, 0)) + (q - mid).normalized() * dr for dx, dr in ((-0.035, 0), (0.035, 0), (0.035, 0.012), (-0.035, 0.012))] for q in rim], loop=True)
    mid_ = (fr + back) / 2
    cake(p, [(mid_ + a, D, b) for a, b in ((-0.77, -3.3), (0.77, -3.3), (0.77, 3.3), (-0.77, 3.3))], None, 0.18, 0.045, 15)
    for z in (-2.96, -1.64, -0.36, 0.36, 1.64, 2.96):  # between the webs
        high = AX - math.sqrt(seat ** 2 - z * z) - 0.01 if abs(z) < 2.9 else 1.0
        p.box(DARK, at((fr + back) / 2, (D + 0.04 + high) / 2, z), (back - fr - 0.03, high - D - 0.04, 0.020), 0.002)
    for s in (-1, 1):  # its two ends, shut
        p.box(DARK, aim(((fr + back) / 2, D + 0.04, s * 3.20), ((fr + back) / 2, 1.02, s * 3.145)), (back - fr, 2.21, 0.020), 0.002)
        lid = [(1.02, 3.155), (AX - math.sqrt(seat ** 2 - 3.02 ** 2) - 0.012, 3.03)]  # and from there up to the rim
        p.box(DARK, aim(((fr + back) / 2, lid[0][0], s * lid[0][1]), ((fr + back) / 2, lid[1][0], s * lid[1][1])), (back - fr, 0.32, 0.020), 0.002)
        for a, b in (((fr + back) / 2, 0.85),):
            for x in (a - 0.45, a + 0.45):  # a lug to lift it by, which it was set down with
                pierced(p, DARK, at(x, b, s * 3.16, 90), [(-s * 0.0, -0.09), (-s * 0.11, -0.05), (-s * 0.13, 0.03), (-s * 0.09, 0.075), (0, 0.10)][::s], [[(-s * 0.075 + 0.026 * math.cos(k * math.tau / 10), 0.005 + 0.026 * math.sin(k * math.tau / 10)) for k in range(10)]], 0.030, 0.004)
    # The seat: a strip bent to the rim's curve, that it is shimmed and bolted down on.
    for (z0, y0), (z1, y1) in zip(top, top[1:]):
        a, b = Vector(((fr + back) / 2, y0, z0)), Vector(((fr + back) / 2, y1, z1))
        p.box(DARK, aim(a, b), (back - fr + 0.12, (b - a).length + 0.01, 0.024), 0)
    for z in (-2.30, -1.15, -0.76, 0.76, 1.15, 2.30):  # what the rim is held down to it by
        y = AX - math.sqrt(6.05 ** 2 - z * z)
        b = at(fr - 0.080, y - 0.075, z, -90) @ at(roll=math.degrees(math.asin(z / 6.05)))
        p.box(DARK, b, (0.26, 0.13, 0.150), 0.006)
        for a in (-0.075, 0.075):
            hexed(p, b @ at(a, 0, 0.075, 0, FACE), 0.020, tail=0.6)
    # The door, on two hinges, held by two dogs whose tails are bright. It has not shut flat since it was hung.
    q = at(fr - 0.013, door_at[1], door_at[0], -90) @ at(-0.29, 0, 0.010) @ at(yaw=-3.0) @ at(0.29, 0, 0)
    p.box("shadow", at(fr - 0.0135, door_at[1], door_at[0]), (0.002, 0.560, 0.618), 0)
    pierced(p, "st_sheet", q, rounded(0.60, 0.54, 0.02, 2), [], 0.012, 0.002)
    p.box(DARK, q @ at(0, 0, 0.012), (0.44, 0.045, 0.022), 0.003)
    for a, b, w_, h_ in ((0, 0.292, 0.68, 0.024), (0, -0.292, 0.68, 0.024), (0.330, 0, 0.024, 0.56), (-0.342, 0, 0.024, 0.56)):
        p.box(DARK, at(fr - 0.019, door_at[1], door_at[0], -90) @ at(a, b, 0), (w_, h_, 0.016), 0.002)
    for y in (-0.075, 0.075):
        p.box("steel", q @ at(0.17, y, 0.0085), (0.040, 0.034, 0.007), 0.001)
    p.pipe("st_held", [q @ Vector(v) for v in ((0.17, -0.075, 0.0), (0.17, -0.075, 0.060), (0.17, 0.075, 0.060), (0.17, 0.075, 0.0))], 0.010, 0.025, 8)
    for y in (-0.17, 0.17):
        p.box(DARK, q @ at(-0.20, y, 0.014), (0.26, 0.044, 0.018), 0.003)
        for a in (-0.27, -0.13):
            stub(p, q @ at(a, y, 0.022, 0, FACE), 0.010)
        p.lathe("steel", q @ at(-0.318, y, 0.008), [(0, -0.040), (0.012, -0.040), (0.012, 0.040), (0, 0.040)], 9)
        b = at(fr - 0.013, door_at[1] + y, door_at[0], -90)
        p.box(DARK, b @ at(0.385, 0, 0.014), (0.075, 0.070, 0.028), 0.003)
        p.lathe("steel", b @ at(0.385, 0, 0.024, 0, FACE), [(0.017, 0), (0.017, 0.020), (0, 0.022)], 9)
        p.box("st_held", b @ at(0.325, 0.010 if y > 0 else 0.004, 0.036, 0, 0, 12 if y > 0 else -5), (0.17, 0.034, 0.016), 0.004)
    # The chute: folded, a joint half way with a bolt every hand's breadth, its throat rubbed bright. It goes on under the deck.
    xf, xb = FX - 0.555, FX - 0.30
    front = [(-0.60, 0.70), (0.60, 0.70), (0.205, -0.28), (0.205, D + 0.02), (-0.205, D + 0.02), (-0.205, -0.28)]
    pierced(p, "st_chute", side(xf), front, [], 0.010, 0.002)
    for s in (-1, 1):
        for (z0, y0), (z1, y1) in (((s * 0.595, 0.70), (s * 0.20, -0.28)), ((s * 0.20, -0.28), (s * 0.20, D + 0.02))):
            a, b = Vector(((xf + xb) / 2, y0, z0)), Vector(((xf + xb) / 2, y1, z1))
            p.box("st_chute", aim(a, b), (xb - xf, (b - a).length, 0.010), 0)
        p.box("st_held", at((xf + xb) / 2, 0.704, s * 0.59), (xb - xf + 0.02, 0.016, 0.022), 0.003)
        p.box(DARK, at(xb + 0.005, 0.30, s * 0.47), (0.10, 0.09, 0.012), 0.002)
        p.box(DARK, at(xf - 0.026, -0.357, s * 0.219), (0.050, 0.022, 0.036), 0.001)
    p.box("st_held", at(xf, 0.704, 0), (0.024, 0.016, 1.20), 0.003)
    p.box("shadow", at((xf + xb) / 2 + 0.03, 0.56, 0), (xb - xf - 0.06, 0.004, 1.02), 0)
    for y in (-0.350, -0.364):
        p.box("st_chute", at(xf - 0.022, y, 0), (0.046, 0.010, 0.47), 0.001)
    for k in range(5):
        hexed(p, at(xf - 0.026, -0.345, -0.18 + k * 0.09), 0.0085, tail=0)
    p.box(DARK, at((xf + xb) / 2 - 0.01, D + 0.012, 0), (0.42, 0.024, 0.60), 0.004)
    for z in (-0.255, 0.255):
        for x in (xf - 0.040, xf + 0.10):
            hexed(p, at(x, D + 0.024, z), 0.013, tail=0.6)


def cold_lines(p):
    """The cold comes up out of the deck on either hand, lagged and clad, and goes square into a boss on the rim: the part that never turns."""
    for s in (-1, 1):
        x, down, foot = FX + 0.56, math.radians(50), 4.5

        def spoke(rad):
            return Vector((x, AX - rad * math.sin(down), s * rad * math.cos(down)))
        into = aim(spoke(5.90), spoke(5.92)) @ at(0, -0.01, 0)
        p.lathe(DARK, into, [(0.50, -0.18), (0.50, 0.03), (0.485, 0.045), (0.31, 0.045), (0.255, 0.09), (0.255, 0.32)], 24)
        for k in range(12):
            head(p, into @ at(0, 0.045, 0, k * 30 + 12) @ at(0.42, 0, 0), 0.021)
        flange(p, spoke(6.30), spoke(6.40) - spoke(6.30), 0.25, DARK, 12, 24)
        turn = spoke(foot / math.cos(down))
        pts = [spoke(6.30), turn, (x, D, s * foot)]
        p.pipe("st_clad", pts, 0.24, 0.42, 24)
        for y in (0.42, -0.62):  # where one length of its tin laps the next, and the band round it
            strap(p, (x, y, s * foot), (0, 1, 0), 0.24, 0.03, "steel", 20)
            p.box("steel", at(x - 0.257, y, s * foot), (0.030, 0.020, 0.045), 0.003)
        flange(p, (x, -0.10, s * foot), (0, 1, 0), 0.25, DARK, 12, 24)
        p.lathe(DARK, at(x, D, s * foot), [(0.44, 0.0), (0.44, 0.022), (0.43, 0.026), (0.30, 0.026), (0.27, 0.13), (0.243, 0.135)], 24)
        for k in range(8):
            hexed(p, at(x, D + 0.026, s * foot, k * 45 + 20) @ at(0.375, 0, 0), 0.016)
        cake(p, [(x + 0.44 * math.cos(k * math.tau / 20), D, s * foot + 0.44 * math.sin(k * math.tau / 20)) for k in range(20)], None, 0.10, 0.026, 50 + s)


def dies():
    """The dies, one to a bar: a piece of their own, for nobody can walk into them. Each is a cold copper nose in an iron flange that comes out by four
    bolts, with water in at one side; bars are pulled through it, and it is the nose that wears."""
    p = Raw("MillDies")
    c = at(FX, AX, 0, -FACE)
    for rad, many, nose, half, wide in DIES:
        for k in range(many):
            a = -90 + (k + 0.5) * 360 / many
            m = c @ at(0, 0, 0, 0, 0, a) @ at(rad, 0, 0.040)
            q = m @ at(pitch=FACE)
            p.lathe("st_die", q, [(wide, 0.0), (wide, 0.030), (wide - 0.008, 0.038), (wide * 0.62, 0.038), (half + 0.036, 0.066)], 12)
            p.lathe(nose, q, [(half + 0.036, 0.066), (half + 0.026, 0.078), (half + 0.004, 0.066), (half + 0.004, 0.0)], 12)
            p.lathe("shadow", q, [(half + 0.004, 0.006), (0, 0.006)], 11)
            for t in range(4):
                b = 45 + t * 90
                stub(p, q @ at(0, 0.038, 0, b) @ at(wide * 0.80, 0, 0), 0.014 if wide > 0.15 else 0.011)
            # Its water: out of the ring that goes round between the two rows.
            s = -1 if rad > 3.86 else 1
            e = abs(rad - 3.86)
            p.pipe("st_pipe", curve([m @ Vector(v) for v in ((s * wide * 0.52, 0.03, 0.045), (s * wide * 0.52, 0.03, 0.095), (s * (wide + 0.05), 0.02, 0.095), (s * (wide + 0.10 + (e - wide) * 0.45), 0.055 * (1 if k % 3 else -0.7), 0.060), (s * (e - 0.045), 0.0, 0.075))], 0.2), 0.012, 0.0, 4)
    line = [(FX - 0.115, AX + 3.86 * math.sin(k * math.tau / 72), 3.86 * math.cos(k * math.tau / 72)) for k in range(73)]
    p.pipe("st_pipe", line, 0.040, 0, 8)
    for k in range(12):  # held to the plate between every two wedges
        q = c @ at(0, 0, 0.0, 0, 0, k * 30 + 3.75) @ at(3.86, 0, 0)
        p.box("steel", q @ at(0, 0, 0.098), (0.090, 0.034, 0.118), 0.002)
        p.box("steel", q @ at(0, 0, 0.043), (0.200, 0.034, 0.006), 0.001)
        for s in (-1, 1):
            stub(p, q @ at(s * 0.078, 0, 0.046, 0, FACE), 0.009)
    for a in (55, 125, 235, 305):  # what fills it comes through the plate
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.tube("steel", (FX - 0.115, AX + 3.86 * v, 3.86 * u), (FX - 0.030, AX + 3.86 * v, 3.86 * u), 0.026, 9)
    p.done()


# --- the end its sand comes in by ---------------------------------------------------------------------------------------------

def feed_end(p):
    """A still box round the drum's neck: sand falls in by the top. It stands on what gives the drum its power, which is cooled by its own ribs and by two
    pipes to the coolant plant. Nothing here opens."""
    x = 8.22
    w = at(x, AX, 0, 0, 0, -90)  # y along the drum, away from it
    p.lathe("steel", w, [(1.30, -0.93), (1.45, -0.93), (1.45, -0.84), (1.30, -0.84)], 32)
    p.lathe(DARK, w, [(1.28, -0.86), (1.57, -0.86), (1.57, -0.815), (1.42, -0.815), (1.42, 0.60), (1.57, 0.60), (1.57, 0.645), (1.35, 0.645)], 36)
    p.lathe(DARK, w, [(1.57, 0.650), (1.57, 0.690), (1.555, 0.70), (0.42, 0.70), (0.42, 0.78), (0.40, 0.79), (0, 0.79)], 36)
    for k in range(24):
        head(p, w @ at(yaw=k * 15 + 7.5) @ at(1.495, 0.70, 0), 0.020)
        if k % 2:
            head(p, w @ at(yaw=k * 15 + 7.5) @ at(1.495, -0.862, 0, 0, 180), 0.020)
    for k in range(8):  # what keeps its lid from drumming
        q = w @ at(yaw=k * 45)
        pierced(p, DARK, q, [(0.42, 0.70), (1.36, 0.70), (1.36, 0.72), (0.52, 0.79), (0.42, 0.79)], [], 0.016, 0.002)
        stub(p, w @ at(yaw=k * 45 + 22) @ at(0.32, 0.79, 0), 0.016)
    for k in range(12):
        if k != 6:
            pierced(p, DARK, w @ at(yaw=k * 30 + 15), [(1.42, -0.815), (1.55, -0.815), (1.55, 0.60), (1.42, 0.60)], [], 0.016, 0.002)
    # The neck the branch comes down in, and what grips it there.
    n = at(x + 0.03, 0, 0)
    p.lathe(DARK, n, [(0.50, 7.40), (0.50, 7.98), (0.60, 7.98), (0.60, 8.02), (0.44, 8.02), (0.415, 8.06), (0.40, 8.06)], 28)
    for k in range(12):
        head(p, n @ at(0, 8.02, 0, k * 30) @ at(0.545, 0, 0), 0.015)
    q, rows = random.Random(44), []
    for k in range(45):
        a = k * math.tau / 44
        low = 0.5 - 0.5 * math.cos(a)  # 1 at the bottom
        r, h = 0.030 * q.uniform(0.6, 1.3) * (0.6 + low), 0.10 * (0.25 + low) * q.uniform(0.75, 1.2)
        put = lambda rad, y: Vector((x + y, AX + rad * math.cos(a), rad * math.sin(a)))  # noqa: E731,B023
        rows.append([put(1.25, -0.862), put(1.25, -0.862 - r), put(1.30 + r, -0.862 - r), put(1.34 + h, -0.862 - r * 0.4), put(1.36 + h, -0.858)])
    skin(p, "st_scum", rows)
    cake(p, [(x + 1.09 * math.cos(k * math.tau / 24), 3.812, 1.09 * math.sin(k * math.tau / 24)) for k in range(24)], None, 0.16, 0.075, 61, 0.28)
    cake(p, [(x + 1.10 * math.cos(k * math.tau / 24), D + 0.058, 1.10 * math.sin(k * math.tau / 24)) for k in range(24)], None, 0.26, 0.085, 62, 0.28)
    # What it stands on.
    p.lathe("cast_dark", at(x, 0, 0), [(1.50, D), (1.50, D + 0.050), (1.485, D + 0.058), (1.12, D + 0.058), (1.10, D + 0.075), (1.10, 3.72), (1.30, 3.72), (1.30, 3.765), (1.10, 3.77), (1.06, 3.95), (0.60, 4.40), (0.56, 4.42), (0.56, 4.92)], 36)
    p.lathe(DARK, at(x - 0.105, 0, 0), [(0.56, 4.455), (0.735, 4.455), (0.735, 4.500), (0.735, 4.503), (0.735, 4.548), (0.60, 4.548), (0.575, 4.60)], 30)
    for k in range(16):
        head(p, at(x - 0.105, 4.548, 0, k * 22.5) @ at(0.672, 0, 0), 0.015)
    p.lathe(DARK, at(x, 0, 0), [(1.30, 3.768), (1.30, 3.812), (1.08, 3.812)], 36)
    for k in range(20):
        hexed(p, at(x, D + 0.058, 0, k * 18 + 9) @ at(1.39, 0, 0), 0.030)
        head(p, at(x, 3.812, 0, k * 18 + 9) @ at(1.225, 0, 0), 0.018)
    cake(p, [(x + 1.50 * math.cos(k * math.tau / 40), D, 1.50 * math.sin(k * math.tau / 40)) for k in range(40)], None, 0.15, 0.040, 80)
    for k in range(48):  # ribs, thin, as many as would go on
        a = k * 7.5
        if min(abs((a - b + 180) % 360 - 180) for b in (90, 270)) < 19 or min(a, 360 - a) < 14:
            continue
        q = at(x, 0, 0, a)
        pierced(p, "cast_dark", q, [(1.095, -0.66), (1.22, -0.66), (1.33, -0.50), (1.33, 3.36), (1.22, 3.50), (1.095, 3.50)], [], 0.010, 0)
    for y in (0.52, 2.30):
        for a0, a1 in ((16, 70), (110, 250), (290, 344)):  # two bands tie their edges together
            n_ = round((a1 - a0) / 7.5)
            pts = [math.radians(a0 + (a1 - a0) * k / n_) for k in range(n_ + 1)]
            skin(p, "cast_dark", [[Vector((x + r * math.cos(t), y + h, -r * math.sin(t))) for r, h in ((1.332, -0.03), (1.340, -0.03), (1.340, 0.03), (1.332, 0.03))] for t in pts])
            for a, k in ((a0, -1), (a1, 1)):  # and at its end it is bolted to a lug
                q = at(x, y, 0, a + k * 1.1)
                p.box("cast_dark", q @ at(1.215, 0, 0), (0.25, 0.075, 0.014), 0.002)
                p.box("cast_dark", q @ at(1.330, 0, -k * 0.012), (0.020, 0.075, 0.062), 0.002)
                hexed(p, q @ at(1.340, 0, -k * 0.022, 0, 0, -90), 0.011, tail=0)
    # Its cables: out of the deck, into a box on the side away from the drum.
    b = at(x + 1.10, 1.25, 0, 90)
    loft(p, DARK, b, [(0.44, 0.66, 0.012, -0.02), (0.44, 0.66, 0.012, 0.235)], n=2)
    pierced(p, DARK, b @ at(0, 0, 0.243), rounded(0.47, 0.69, 0.014, 2), [], 0.012, 0.002)
    for u in (-0.20, 0.0, 0.20):
        for v in (-0.31, 0.31):
            stub(p, b @ at(u, v, 0.249, 0, FACE), 0.010)
    for k in range(3):
        g = b @ Vector((-0.13 + 0.13 * k, -0.33, 0.11))
        p.lathe("steel", along(g, (0, -1, 0)), [(0.045, -0.01), (0.045, 0.02), (0.036, 0.025), (0.036, 0.06), (0.028, 0.07)], 9)
        p.pipe("cable", [g, g - Vector((0, 0.35, 0)), Vector((x + 1.62, D + 0.55, g.z * 1.1)), Vector((x + 1.62, D, g.z * 1.1))], 0.026, 0.35, 9)
        p.lathe(DARK, at(x + 1.62, D, g.z * 1.1), [(0.060, 0), (0.060, 0.012), (0.040, 0.016), (0.034, 0.05), (0.027, 0.054)], 9)
    for s in (-1, 1):  # its heat goes out by these
        far = s * 2.12
        for y, r_ in ((0.3, 0.20), (2.7, 0.15)):
            o = Vector((x, y, s * 1.08))
            p.lathe(DARK, along(o, (0, 0, s)), [(r_ + 0.15, 0.0), (r_ + 0.15, 0.05), (r_ + 0.14, 0.06), (r_ + 0.03, 0.06), (r_ + 0.012, 0.10), (r_ + 0.008, 0.42)], 20)
            for k in range(8):
                head(p, along(o, (0, 0, s)) @ at(0, 0.06, 0, k * 45 + 22) @ at(r_ + 0.09, 0, 0), 0.013)
            flange(p, (x, y, s * 1.52), (0, 0, s), r_, DARK, 8, 18)
        p.pipe("st_clad", [(x, 2.7, s * 1.50), (x, 2.7, far), (x, 0.98, far)], 0.15, 0.30, 26)
        for y in (2.0, 1.45):
            strap(p, (x, y, far), (0, 1, 0), 0.15, 0.025, "steel", 16)
        strap(p, (x, 1.00, far), (0, 1, 0), 0.15, 0.025, "steel", 16)
        p.lathe("st_clad", at(x, 0, far), [(0.15, 0.99), (0.155, 0.90), (0.215, 0.72), (0.22, 0.68), (0.22, D)], 22)  # it widens, takes in the lower one, and goes down
        p.tube("st_clad", (x, 0.3, s * 1.50), (x, 0.3, far - s * 0.10), 0.20, 22)
        strap(p, (x, 0.3, far - s * 0.250), (0, 0, s), 0.20, 0.025, "steel", 18)
        flange(p, (x, -0.55, far), (0, 1, 0), 0.22, DARK, 10, 18)
        p.lathe(DARK, at(x, D, far), [(0.36, 0), (0.36, 0.02), (0.27, 0.024), (0.25, 0.09), (0.222, 0.094)], 18)


# --- what is said on each ------------------------------------------------------------------------------------------------------

def outside(x, s=1):
    """On a web that faces +x (s 1) or -x: where a mark's x runs along the hall."""
    return lambda z, y: at(x, y, z, 90 * s)


def says(k):
    """All that is written, dripped and knocked on mill k and on no other."""
    p, q = Raw(f"SeatSays{k}"), random.Random(k * 17)
    names = ["oiled1", "oiled2", "oiled3", "oiled4"]
    for j, x0 in enumerate(CRADLES):
        for s in (-1, 1):
            n = j * 2 + (1 if s < 0 else 2)
            for u in (-1, 1):
                web, box_ = outside(x0 + u * 0.414, u), outside(x0 + u * 0.470, u)
                # Oil, from under the top plate down the leg, and from the tray's edge down the girder.
                for _ in range(2):
                    high = q.uniform(0.40, 1.0)
                    z, y = leg_spot(q.uniform(-0.36, -0.12), 0.055)
                    mark(p, web(s * (z + 0.02), y - high / 2 - 0.05), q.choice(names), high)
                if q.random() < 0.45:
                    high = q.uniform(0.26, 0.60)
                    mark(p, box_(s * q.choice((1.34, 1.90, 2.14)), G - 0.037 - high / 2), q.choice(names), high)
                mark(p, box_(s * q.uniform(2.80, 2.98), D + 0.030 + 0.045), q.choice(("crust1", "crust2")), 0.05)
            y = AX
            hand = outside(x0 + s * 0.414, s)
            mark(p, hand(s * 3.42, -0.17 + 0.42), f"pad{n}", 0.105, q.uniform(-1.5, 1.5))
            mark(p, hand(s * 3.20, 0.12), q.choice(("hand1", "hand2")), 0.30, q.uniform(-14, 14))
    for x0 in CRADLES[:1]:  # what a hauler reaches
        mark(p, at(x0 + 0.05, -0.12, -4.4195, 180), f"bump{k}", 0.24)
    stand = outside(FX - 0.275, -1)
    mark(p, stand((-1.02, -1.00, 1.04)[k - 1], (D + 0.56, D + 0.40, D + 0.27)[k - 1]), f"bump{k % 3 + 1}", 0.17 if k < 3 else 0.15)
    mark(p, at(FX - 0.560, 0.36, 0, -90), "bars", 0.17, (-1.5, 2, 0.5)[k - 1])
    mark(p, outside(CRADLES[0] - 0.414, -1)((-3.05, 2.95, -3.0)[k - 1], (0.14, 0.02, 0.10)[k - 1]), f"tally{k}", 0.10, (2, -3, 1)[k - 1])
    if k == 1:
        mark(p, outside(CRADLES[1] + 0.414)(-3.02, 0.02), "heat", 0.17, 2)
    if k == 2:
        z1, y1 = leg_spot(0.17, 0.05)
        web = outside(CRADLES[0] - 0.414, -1)
        mark(p, web(-3.40, 0.40), "split", 0.19, 24)
        mark(p, web(-3.40, 0.42), "burnt", 0.50, 10)
        mark(p, web(-2.86, 0.06), "splitby", 0.135, 1.5)
        mark(p, outside(CRADLES[0] - 0.470, -1)(-1.95, G - 0.30), "newpad", 0.14, -2)
    if k == 3:
        web = outside(CRADLES[0] - 0.470, -1)
        mark(p, web(0.0, G - 0.36), "stay", 0.17, -1.5)
        mark(p, web(-2.03, G - 0.33), "notray", 0.115, 2)
    if k != 3:
        mark(p, outside(CRADLES[0] - 0.470, -1)(0.0, G - 0.38), "jack", 0.20)
    mark(p, outside(CRADLES[1] + 0.470, 1)(0.0, G - 0.38), "jack", 0.20)
    p.done()


# --- as it is felt ------------------------------------------------------------------------------------------------------------------

def plain():
    """What hands and feet find of all that: its great shapes and no bolt, so that nobody catches a foot between two ribs. Not seen."""
    p = Raw("SeatPlain")
    block = lambda x0, x1, line: skin(p, "shadow", [[Vector((x, y, z)) for z, y in line] for x in (x0, x1)])  # noqa: E731
    pipe = lambda pts, r: p.pipe("shadow", pts, r, 0.4, 10)  # noqa: E731
    for x0 in CRADLES:
        block(x0 - 0.62, x0 + 0.62, [(-3.95, D - 0.05), (3.95, D - 0.05), (3.93, G), (-3.93, G)])
        for s in (-1, 1):
            a, b = leg_spot(-0.56, 0.05), leg_spot(0.50, 0.05)
            c, d = leg_spot(0.50, -0.50), leg_spot(-0.50, -0.50)
            block(x0 - 0.57, x0 + 0.57, [(s * z, y) for z, y in ((LEG_IN, G - 0.02), (LEG_OUT, G - 0.02), b, c, d, a)])
            block(x0 - 0.65, x0 + 0.65, [(s * 1.92, 0.34), (s * 2.62, 0.34), (s * 2.62, 0.48), (s * 1.92, 0.48)])
            block(x0 + s * 0.40, x0 + s * 0.74, [(s * 3.22, D), (s * 3.74, D), (s * 3.74, 0.66), (s * 3.22, 0.66)])
    x0 = CRADLES[0]
    block(x0 - 0.56, x0 + 0.56, [(-4.425, -0.31), (-3.80, -0.31), (-3.56, 1.01), (-4.425, 1.01)])
    f = at(FX, AX, 0, 0, 0, 90)
    p.lathe("shadow", f, [(0, -1.25), (5.98, -1.25), (5.98, 0.10), (6.03, 0.375), (6.03, 0.425), (5.43, 0.47), (5.27, 0.44), (5.26, 0.05), (2.62, 0.05), (2.55, 0.24), (2.06, 0.22), (1.26, 0.58), (1.0, 0.68), (0, 0.68)], 48)
    block(FX - 0.33, FX + 1.20, [(-3.3, D - 0.05), (3.3, D - 0.05), (3.17, 1.02), (1.6, 0.62), (-1.6, 0.62), (-3.17, 1.02)])
    block(FX - 0.56, FX - 0.30, [(-0.22, D), (0.22, D), (0.22, -0.28), (0.60, 0.71), (-0.60, 0.71), (-0.22, -0.28)])
    for s in (-1, 1):
        u = math.radians(50)
        spoke = lambda r: (FX + 0.56, AX - r * math.sin(u), s * r * math.cos(u))  # noqa: E731, B023
        pipe([spoke(5.8), spoke(4.5 / math.cos(u)), (FX + 0.56, D, s * 4.5)], 0.25)
    x = 8.22
    p.lathe("shadow", at(x, AX, 0, 0, 0, -90), [(0, -0.92), (1.45, -0.92), (1.58, -0.80), (1.58, 0.70), (0.42, 0.79), (0, 0.79)], 28)
    p.lathe("shadow", at(x, 0, 0), [(0, D), (1.50, D), (1.50, D + 0.07), (1.33, -0.62), (1.33, 3.80), (1.08, 3.95), (0.82, 4.72), (0.82, 5.2), (0, 5.2)], 28)
    block(x + 1.0, x + 1.35, [(-0.24, 0.9), (0.24, 0.9), (0.24, 1.6), (-0.24, 1.6)])
    for s in (-1, 1):
        pipe([(x, 2.7, s * 1.0), (x, 2.7, s * 2.12), (x, D, s * 2.12)], 0.19)
        pipe([(x, 0.3, s * 1.0), (x, 0.3, s * 2.12)], 0.22)
    p.done()


# --- putting it together --------------------------------------------------------------------------------------------------------------

def base():
    p = Raw("SeatCradles")
    cradles(p)
    p.done()
    p = Raw("MillBase")
    cold_end(p)
    cold_stand(p)
    cold_lines(p)
    feed_end(p)
    p.done()


def by(mill, x=0.0, yaw=0):
    return (3.0 + x, 1.2, MILLS[mill], yaw)


NEW, LOST = (1, 0, -1), (2, 1, -1)  # mill, cradle, which end: the pad put in last; the tray that is gone
EVERY = [(m, j, s) for m in (1, 0, 2) for j in (0, 1) for s in (1, -1)]
turned = lambda m, j, s: by(m, CRADLES[j], 0 if s > 0 else 180)  # noqa: E731
STANDS = {
    "MillBase": [by(1), by(0), by(2)], "SeatCradles": [by(1), by(0), by(2)], "MillDies": [by(1), by(0), by(2)],
    "SeatPad": [turned(*e) for e in EVERY if e != NEW], "SeatPadNew": [turned(*NEW)],
    "SeatTray": [turned(*e) for e in EVERY if e != LOST], "SeatCan": [turned(*LOST)],
    "SeatJacks": [by(2)], "SeatRib": [by(1)], "SeatSays1": [by(0)], "SeatSays2": [by(1)], "SeatSays3": [by(2)],
}


def eyes(ob):
    """Where a head can be round a mill: on the deck all about it and in under it, on the walks, and wherever a climber hangs."""
    out = []
    for z in MILLS if ob.name.startswith(("SeatPad", "SeatTray")) and ob.name != "SeatPadNew" else [ob.matrix_world.translation.y * -1]:
        out += [(x, y, z + dz) for x in (-10, -7.5, -5.0, -3.4, -1.6, 0.2, 2.6, 4.6, 7.6, 9.6, 12.2, 14.5) for dz in (-8, -5.6, -4.4, -3.0, -1.5, 0, 1.5, 3.0, 4.4, 5.6, 8) for y in (0.35, 1.0, 1.7, 2.6)]
        out += [(x, y, z + dz) for x in (-16, -9, -4.4, 0.6, 3, 9, 13, 17) for dz in (-12, -7, 0, 7, 12) for y in (4.5, 7.5, 9.5, 12.8, 18)]
    return [(x, -z, y) for x, y, z in out if not (-6 < x - 3 < 7 and min(math.hypot(y - 7.4, z - m) for m in MILLS) < 5.7)]


def main(out):
    start()
    marks_of("seats")
    base()
    pad("SeatPad")
    pad("SeatPadNew", True)
    tray()
    can()
    jacks()
    rib_on()
    dies()
    for k in (1, 2, 3):
        says(k)
    # What stands about it and shades it, and is drawn elsewhere: the drum, the foot of the ring drive, and the deck. "Copy": it does not go over to the game.
    s = shapes.Piece("DrumCopy")
    s.lathe("shadow", at(3, 7.4, 54, 0, 0, -90), [(0, -4.85), (R, -4.85), (R, -2.56), (TYRE, -2.55), (TYRE, -1.55), (R, -1.54), (R, 3.04), (TYRE, 3.05), (TYRE, 4.05), (R, 4.06), (R, 5.1), (2.2, 6.8), (0, 6.8)], 96)
    s.box("shadow", at(3, -0.05, 54), (40, 0.1, 40), 0)
    s.done()
    plain()
    felt = bpy.data.objects["SeatPlain"]
    felt.hide_render, felt["page"], felt["dots"], felt["across"] = True, "none", 64, 1.0
    bpy.context.scene.collection.objects.unlink(felt)
    finish(out, STANDS, (), PAGES, [], {"base": 6.0, "pads": 3.0}, eyes, keep=("shadow", "st_oil", "st_scum", "st_cake"))
    bpy.context.scene.collection.objects.link(felt)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(json.dumps({"told": len(bpy.data.objects)}), flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
