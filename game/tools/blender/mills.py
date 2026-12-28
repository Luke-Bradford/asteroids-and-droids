"""The mills of Mill Hall 4 that turn: the drum, the ring drive round it, and the cabinet its three leads come in to.

blender --background --factory-startup --python tools/blender/mills.py -- <work.blend>
Made as tools/blender/landing.py is, and with its tools. Drawn round the middle of the drum: x along its axle, y up, the deck at -7.4.
What it is taken from: the gearless drive of a big ore mill. Rolled shell plates and their welds, liner bolts in rows from end to end, a
flange at each course, and round the middle a ring motor that touches nothing, in eight lengths bolted end to end, each with its own eye to
lift it by. The game counts on where three things are: the lit slots (kit/seam.gdshader runs a light round them by their angle), the sockets
(mill/mill_map.gd), and what people climb on.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import Raw, mark, nut  # noqa: E402
from landing import beam, channel, finish, marks_of, stub  # noqa: E402
from parts import FACE, bezel, loft, moved, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "drum": (4096, ["MillDrum"]),
    "ring": (4096, ["Stator", "RingPort"]),
    "spare": (4096, ["EndStore"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
R = 5.60  # of the drum's shell
DECK = -7.4
X, HALF, IN, OUT = 0.65, 0.72, 6.00, 6.92  # the ring: where its middle is along the drum, half its width, and its two radii
JOINTS = [11 + 45 * k for k in range(8)]  # degrees round from the top; clear of the lit slots, which are 15 apart
MILLS = (30.0, 54.0, 78.0)  # as in halls/mill_hall.gd


# --- things that go round ------------------------------------------------------------------------------------

def spot(a, x, r):
    """At angle `a` round the drum: y out from its middle, x along it, z on the way round."""
    return at(0, 0, 0, 0, a) @ at(x, r, 0)


def flank(a, r, s, x=X, half=HALF):
    """On a flat side of the ring, facing out of it: y out from the middle."""
    return at(0, 0, 0, 0, a) @ at(x + s * half, r, 0, s * 90)


def sweep(p, mat, line, a0=0.0, a1=360.0, step=3.0):
    """A closed outline in (x, r) carried round the drum from a0 to a1."""
    whole = a1 - a0 > 359.9
    n = max(1, round((a1 - a0) / step))
    turn = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n if whole else n + 1)]
    skin(p, mat, [[Vector((x, r * math.cos(t), r * math.sin(t))) for x, r in line] for t in turn], loop=whole)


def block(x0, x1, r0, r1, c=0.012):
    """The outline of folded sheet: a rectangle with its corners just taken off."""
    return [(x0 + c, r0), (x1 - c, r0), (x1, r0 + c), (x1, r1 - c), (x1 - c, r1), (x0 + c, r1), (x0, r1 - c), (x0, r0 + c)]


def bolt(p, w, r, mat="steel"):
    """A washer and a nut, standing along y: there are two thousand, so no more is drawn than is seen."""
    p.lathe(mat, w, [(r * 1.55, 0.0), (r * 1.55, r * 0.22), (r * 0.98, r * 0.24)], 9)
    p.lathe(mat, w, [(r, r * 0.2), (r, r * 1.05), (r * 0.80, r * 1.2), (0, r * 1.2)], 6)


def written(p, name, x, r, a, high, way=1):
    """A mark laid round the curve of the drum: cut in strips, each of them flat."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    long = high * shape
    n = max(2, round(long / 0.30))
    for k in range(n):
        s0, s1 = k / n, (k + 1) / n
        q = [spot(a + way * math.degrees((s - 0.5) * long / r), x + way * v * high, r + 0.002).translation for s, v in ((s0, -0.5), (s1, -0.5), (s1, 0.5), (s0, 0.5))]
        f = p.bm.faces.new([p.bm.verts.new(c) for c in q])
        f.material_index, f.smooth = p._slot("mark"), False
        c = f.calc_center_median()
        p.inward.append((f, Vector((c.x, c.y * 2, c.z * 2))))
        for l, (s, t) in zip(f.loops, ((s0, v0), (s1, v0), (s1, v1), (s0, v1))):
            l[p.marked].uv = (u0 + (u1 - u0) * s, t)


# --- the drum -----------------------------------------------------------------------------------------------------

BANDS = ((-4.74, -1.46), (1.80, 5.00))  # its two shell courses, either side of the rotor
TYRES = ((-2.55, -1.55), (3.05, 4.05))  # where the cradles hold it


def drum():
    """Eleven metres across. Its shell is 60 mm plate, rolled, with a weld down each length and round each course. Inside it is lined, and every
    liner is held by bolts that come out through the shell: that is what the rows are. Where the cradles hold it the steel is bare and bright."""
    p, q = Raw("MillDrum"), random.Random(4)
    w = at(0, 0, 0, 0, 0, -90)  # y of the lathe along x
    p.lathe("shadow", w, [(R - 0.16, -4.9), (R - 0.10, -1.5), (R - 0.10, 1.8), (R - 0.10, 5.0)], 60)
    for k, (x0, x1) in enumerate(BANDS):
        for j in range(4):  # four plates to a course, and the welds of one never in line with the welds of the next
            a0, a1 = j * 90 + 12 + k * 41, j * 90 + 102 + k * 41
            mat = "oxide" if (k, j) == (0, 2) else "mill_pale" if (k, j) == (1, 0) else "mill_grey"  # two have been put on since
            sweep(p, mat, block(x0, x1, R - 0.06, R, 0.006), a0 + 0.06, a1 - 0.06)
            c = spot(a0, (x0 + x1) / 2, R)
            loft(p, mat, c @ at(0, 0, 0, 90, -90), [(0.055, x1 - x0, 0.01, -0.008), (0.050, x1 - x0, 0.01, 0.003), (0.020, x1 - x0, 0.008, 0.010)], n=1)
    for x in (TYRES[0][0] - 0.06, TYRES[1][0] - 0.06, TYRES[1][1] + 0.06):  # the welds round it
        sweep(p, "mill_grey", [(x - 0.028, R - 0.004), (x + 0.028, R - 0.004), (x + 0.012, R + 0.010), (x - 0.012, R + 0.010)])
    for x0, x1 in TYRES:  # the wear bands: turned true, and run bright by a century of nearly touching
        sweep(p, "steel", [(x0, R - 0.02), (x1, R - 0.02), (x1, R + 0.026), (x1 - 0.014, R + 0.036), (x0 + 0.014, R + 0.036), (x0, R + 0.026)], step=2.5)
    # Liner bolts: thirty-six rows, one from end to end every half metre round.
    rows = [x for x0, x1, n in ((-4.58, -2.80, 5), (1.98, 2.86, 3), (4.24, 4.84, 2)) for x in [x0 + (x1 - x0) * k / (n - 1) for k in range(n)]]
    for k in range(36):
        for x in rows:
            if q.random() > 0.012:  # a few have sheared, and left the hole they stood in
                bolt(p, spot(k * 10 + 3, x, R), 0.034)
            else:
                p.lathe("shadow", spot(k * 10 + 3, x, R + 0.002), [(0.034, 0), (0, 0)], 8)
    # Where one course is bolted to the next thing: two flanges face to face, and a bolt every four degrees.
    for x, s in ((-4.80, -1), (5.06, 1)):
        for d in (-0.043, 0.043):
            sweep(p, "mill_frame", block(x + d - 0.038, x + d + 0.038, R - 0.12, R + 0.085, 0.006), step=2.5)
        for k in range(90):
            c = spot(k * 4 + 1, x, R + 0.036)
            for t in (-1, 1):
                nut(p, c @ at(t * 0.082, 0, 0, 0, 0, -t * 90), 0.021)
    # The rotor: plates of soft iron stacked and turned true, in the ring's own reach. The ring does the turning; nothing touches it.
    p.lathe("steel", w, [(R - 0.10, -1.42), (R + 0.17, -1.42), (R + 0.24, -1.36), (R + 0.24, 1.66), (R + 0.17, 1.72), (R - 0.10, 1.72)], 100)
    for x in (-0.95, -0.30, 0.35, 1.00, 1.50):
        p.lathe("shadow", w, [(R + 0.2412, x - 0.012), (R + 0.2412, x + 0.012)], 100)
    # Its ends. The near one is open: it turns against the cold plate. The far one is a cone of six plates with a hub bolted into it.
    p.lathe("mill_frame", w, [(R - 0.12, -4.88), (4.90, -4.94), (4.90, -4.80), (R - 0.12, -4.80)], 72)
    cone = [(R - 0.10, 5.10), (4.95, 5.72), (4.0, 6.24), (2.8, 6.62), (2.10, 6.76)]
    p.lathe("mill_grey", w, cone, 72)
    for k in range(12):
        a = k * 30 + 9
        for (r0, x0), (r1, x1) in zip(cone, cone[1:]):  # a weld down each plate's edge, and a rib standing on it
            b0, b1 = spot(a, x0, r0).translation, spot(a, x1, r1).translation
            p.box("mill_grey", aim(b0, b1), (0.035, (b1 - b0).length, 0.022), 0)
        pierced(p, "mill_frame", at(0, 0, 0, 0, a + 15), [(6.66, 2.02), (6.82, 1.74), (7.46, 1.44), (7.46, 1.30), (6.95, 1.30), (6.60, 2.02)], [], 0.05, 0.006)
        for r, x in ((5.10, 5.58), (4.45, 5.99), (3.65, 6.35), (2.95, 6.57)):
            for d in (-7.5, 7.5) if r > 3 else (0.0,):
                bolt(p, at(0, 0, 0, 0, a + 15 + d) @ at(x, r, 0, 0, 0, -58 if r > 4 else -72), 0.034)
    p.lathe("mill_frame", w, [(2.16, 6.60), (2.16, 6.86), (2.12, 6.90), (1.62, 6.90), (1.34, 7.02), (1.27, 7.10), (1.24, 7.50)], 64)
    for k in range(36):
        nut(p, spot(k * 10 + 5, 6.90, 1.96) @ at(0, 0, 0, 0, 0, -90), 0.032)
    written(p, "drum", 2.64, R, 205, 0.27)
    written(p, "drum", 2.64, R, 25, 0.27)
    p.done()


# --- the ring -------------------------------------------------------------------------------------------------------

def slit(p, w, long, lamp="seam"):
    """A long sight glass in a bolted surround, with the lit thing behind it."""
    bezel(p, "cast_dark", w, (long + 0.085, 0.100, 0.032), (long + 0.008, 0.030, 0.012), 0.016, 0.004, n=3)
    p.box("shadow", w @ at(0, 0, 0.002), (long + 0.02, 0.045, 0.003), 0)
    p.box(lamp, w @ at(0, 0, 0.0050), (long, 0.024, 0.003), 0)
    for s in (-1, 1):
        stub(p, w @ at(s * (long / 2 + 0.024), 0, 0.016, 0, FACE), 0.008)


def pressed_slots(p, w, wide, high, n):
    """Louvres pressed out of the sheet itself: a row of lips, each over a dark slot."""
    for k in range(n):
        y = high / 2 - (k + 0.5) * high / n
        d = high / n
        p.box("shadow", w @ at(0, y - d * 0.10, 0.0006), (wide - 0.02, d * 0.42, 0.001), 0)
        p.box("mill_pale", w @ at(0, y + d * 0.16, 0.010, 0, 32), (wide, d * 0.66, 0.0035), 0)


def ring():
    """The ring drive. Eight lengths of folded sheet over the coils, a flange at the end of each, one eye apiece. Twenty-four slots a side show
    the light running while the coils pull. Its own water goes round it in two pipes, and the power comes up out of the deck on either hand."""
    p = Raw("Stator")
    # What is inside, seen past the edge of the sheet: iron, copper, and a rubber lip that all but brushes the rotor.
    sweep(p, "cast_dark", block(X - HALF + 0.07, X + HALF - 0.07, IN + 0.02, OUT - 0.05), step=5)
    for s in (-1, 1):
        sweep(p, "rubber", block(X + s * (HALF - 0.03) - 0.016, X + s * (HALF - 0.03) + 0.016, IN - 0.10, IN + 0.03, 0.005), step=4)
        sweep(p, "copper", block(X + s * (HALF - 0.12) - 0.05, X + s * (HALF - 0.12) + 0.05, IN - 0.03, IN + 0.05, 0.02), step=5)
    for k, a in enumerate(JOINTS):
        a0, a1, mid = a + 0.22, a + 44.78, a + 22.5
        sweep(p, "mill_pale", block(X - HALF, X + HALF, IN, OUT, 0.022), a0, a1, 2.8)
        # The joint: a flat plate on the end of each length, and bolts right round the pair.
        for d in (a - 0.12, a + 0.12):
            line = rounded(2 * HALF + 0.17, OUT - IN + 0.12, 0.05, 2)
            pierced(p, "mill_frame", at(0, 0, 0, 0, d) @ at(X, (IN + OUT) / 2 + 0.035, 0), line, [], 0.022, 0.004)
        for s in (-1, 1):
            for r in (IN + 0.12, IN + 0.36, IN + 0.60, IN + 0.84):
                for t in (-1, 1):
                    nut(p, at(0, 0, 0, 0, a) @ at(X + s * (HALF + 0.045), r, t * 0.026, 0, t * FACE), 0.017)
        for x in (-0.56, -0.28, 0.0, 0.28, 0.56):
            for t in (-1, 1):
                nut(p, at(0, 0, 0, 0, a) @ at(X + x, OUT + 0.050, t * 0.026, 0, t * FACE), 0.017)
        # Round the rim: a lip along each edge, a long cover between them, and the eye.
        for s in (-1, 1):
            sweep(p, "mill_pale", block(X + s * (HALF - 0.007) - 0.007, X + s * (HALF - 0.007) + 0.007, OUT - 0.02, OUT + 0.055, 0.002), a0 + 0.2, a1 - 0.2, 2.8)
        sweep(p, "mill_pale", block(X - 0.58, X + 0.10, OUT - 0.01, OUT + 0.010, 0.004), a0 + 1.4, a1 - 1.4, 2.8)
        for j in range(12):
            for x in (-0.545, 0.065):
                stub(p, spot(a0 + 2.2 + j * (44.56 - 4.4) / 11, X + x, OUT + 0.010), 0.013)
        e = spot(mid + (2.2 if k % 2 else -1.4), X - 0.24, OUT + 0.010)
        p.box("mill_frame", e @ at(0, 0.012, 0), (0.24, 0.024, 0.24), 0.004)
        pierced(p, "steel", e @ at(0, 0.024, 0), [(-0.085, 0), (0.085, 0), (0.080, 0.06), *[(0.066 * math.cos(math.radians(t)), 0.105 + 0.066 * math.sin(math.radians(t))) for t in range(0, 181, 20)], (-0.080, 0.06)], [[(0.034 * math.cos(t * math.tau / 14), 0.105 + 0.034 * math.sin(t * math.tau / 14)) for t in range(14)]], 0.034, 0.006)
        for u in (-0.085, 0.085):
            for v in (-0.085, 0.085):
                nut(p, e @ at(u, 0.024, v), 0.014)
        # Its two sides: one long sheet each, screwed on all round. In three of the eight there are louvres.
        for s in (-1, 1):
            r0, r1, face = IN + 0.10, OUT - 0.09, X + s * HALF
            x0, x1 = sorted((face - s * 0.004, face + s * 0.008))
            sweep(p, "mill_pale", block(x0, x1, r0, r1, 0.003), a0 + 1.3, a1 - 1.3, 2.8)
            for j in range(11):
                for r in (r0 + 0.035, r1 - 0.035):
                    stub(p, flank(a0 + 2.0 + j * (44.56 - 4.0) / 10, r, s) @ at(0, 0, 0.008, 0, FACE), 0.011)
            if k in (1, 4, 6):
                for b in (math.ceil((a0 + 4) / 15) * 15 + 7.5, math.ceil((a0 + 4) / 15) * 15 + 22.5):
                    pressed_slots(p, flank(b, IN + 0.44, s) @ at(0, 0, 0.008), 0.66, 0.42, 7)
            elif k in (0, 3, 5):  # a way in to the leads: a lid on two hinges, one catch
                lid = flank(math.ceil((a0 + 4) / 15) * 15 + 7.5, IN + 0.43, s) @ at(0, 0, 0.008)
                shell(p, "shadow", lid @ at(0, 0, 0.001), (0.66, 0.46, 0.003), 0.02, 0)
                shell(p, "mill_pale", lid @ at(0, 0, 0.009), (0.648, 0.448, 0.014), 0.018, 0.004)
                for u in (-0.22, 0.22):
                    p.lathe("steel", lid @ at(u, 0.226, 0.014, 0, 0, 90), [(0, -0.04), (0.009, -0.04), (0.009, 0.04), (0, 0.04)], 8)
                p.lathe("steel", lid @ at(0, -0.175, 0.016, 0, FACE), [(0.020, 0), (0.020, 0.005), (0.015, 0.008), (0, 0.008)], 14)
                p.box("cast_dark", lid @ at(0, -0.175, 0.026, 0, 0, 12), (0.007, 0.030, 0.008), 0)
    # The lit slots: twenty-four a side, and one across the rim at every other gap between the coils.
    for k in range(24):
        for s in (-1, 1):
            slit(p, flank(k * 15, OUT - 0.235, s) @ at(0, 0, 0.008), 0.26)
        if k % 2 == 0:
            slit(p, spot((k + 0.5) * 15, X - 0.24, OUT + 0.010) @ at(0, 0, 0, 0, -90), 0.40)
    # Its water, there and back: two pipes laid round the rim, clipped down.
    for x, r in ((0.27, 0.036), (0.42, 0.036)):
        sweep(p, "copper" if x < 0.3 else "mill_pipe", [(X + x + r * math.cos(t * math.tau / 10), OUT + 0.055 + r + r * math.sin(t * math.tau / 10)) for t in range(10)], step=2.5)
    for k in range(32):
        c = spot(k * 11.25 + 5, X + 0.345, OUT + 0.055)
        p.box("steel", c @ at(0, 0.075, 0), (0.25, 0.006, 0.040), 0)
        p.box("steel", c @ at(0, -0.028, 0), (0.20, 0.056, 0.030), 0)
        nut(p, c @ at(0, 0.078, 0), 0.011)
    for k in (1, 4, 6):  # a tail off each into the length beside it
        b = JOINTS[k] + 9
        for x in (0.27, 0.42):
            c = [spot(b + d, X + v, OUT + h).translation for d, v, h in ((0, x, 0.10), (0, x, 0.19), (0, 0.58, 0.19), (0, 0.58, 0.0))]
            p.pipe("rubber", c, 0.020, 0.05, 8)
    # Feet: two plates cut to its curve, webs between them, and a sole spread on the deck.
    curve = [(-(OUT + 0.004) * math.cos(math.radians(t)), (OUT + 0.004) * math.sin(math.radians(t))) for t in range(26, 55, 2)]  # y, z
    for s in (-1, 1):
        side = [(z, y) for y, z in curve]
        line = [*side, (side[-1][0] + 0.10, side[-1][1] - 0.02), (6.14, DECK + 0.9), (6.42, DECK + 0.05), (2.36, DECK + 0.05), (2.62, DECK + 0.42)]
        for x in (-0.52, 0.52):
            hole = [moved(rounded(0.62, 0.62, 0.30, 5), 4.9, DECK + 1.02), moved(rounded(0.36, 0.36, 0.17, 5), 3.95, DECK + 0.60)]
            pierced(p, "mill_frame", at(X + x, 0, 0, -90 * s) if s > 0 else at(X + x, 0, 0, 90), [(z, y) for z, y in line], hole, 0.032, 0.004)
        for z, h in ((2.75, 0.42), (3.6, 1.0), (4.42, 1.75), (5.45, 3.0), (6.05, 1.2)):
            p.box("mill_frame", at(X, DECK + 0.05 + h / 2, s * z), (1.02, h, 0.024), 0)
        for z0, z1 in zip(side, side[1:]):  # the seat it is shimmed up on
            a, b = (Vector((X, y, s * z)) for z, y in (z0, z1))
            p.box("mill_frame", aim(a, b), (1.30, (b - a).length + 0.01, 0.036), 0)
        p.box("mill_frame", at(X, DECK + 0.028, s * 4.40), (1.72, 0.056, 4.3), 0.006)
        for x in (-0.72, 0.72):
            for z in (2.45, 3.35, 4.25, 5.15, 6.05):
                bolt(p, at(X + x, DECK + 0.056, s * z), 0.036)
                p.box("mill_frame", at(X + x * 0.86, DECK + 0.18, s * (z + 0.45 if z < 6 else 6.36)), (0.20, 0.25, 0.018), 0)
        # The power: three cables out of the deck, up over the end of the foot and into a box on the rim.
        b = spot(s * 121, X, OUT + 0.012)
        loft(p, "mill_grey", b @ at(0, 0, 0, 0, -90), [(0.72, 0.50, 0.02, 0.0), (0.72, 0.50, 0.02, 0.17), (0.70, 0.48, 0.02, 0.185)], n=2)
        for u in (-0.31, 0.31):
            for v in (-0.20, 0.20):
                stub(p, b @ at(u, 0.185, v), 0.013)
        for k in range(3):
            x = -0.20 + k * 0.20
            g = b @ Vector((x, 0.09, s * 0.25))
            on = (b @ Vector((x, 0.09, s * 0.60)))
            p.lathe("steel", aim(g, g + (on - g).normalized() * 0.001), [(0.062, -0.01), (0.062, 0.025), (0.052, 0.030), (0.052, 0.070), (0.044, 0.080)], 14)
            p.pipe("cable", [g, on, (X + x, DECK + 1.35, s * 6.72), (X + x, DECK, s * 6.72)], 0.040, 0.45, 12)
            p.lathe("steel", at(X + x, DECK, s * 6.72), [(0.085, 0), (0.085, 0.014), (0.060, 0.018), (0.052, 0.07), (0.041, 0.075)], 14)
        channel_ = at(X, DECK + 0.72, s * 6.72)
        p.box("steel", channel_ @ at(0, 0, -s * 0.055), (0.60, 0.05, 0.030), 0)
        p.box("mill_frame", channel_ @ at(0, -0.35, -s * 0.16), (0.05, 0.75, 0.05), 0)
        p.box("mill_frame", channel_ @ at(0, 0, -s * 0.12), (0.05, 0.05, 0.12), 0)
    cabinet(p)
    p.done()


# --- the cabinet the leads come in to --------------------------------------------------------------------------------

CAB_X, CAB_Y, CAB_Z = 3.0, DECK, 8.2  # the middle of its foot, and its face. The sockets are at 1.02 over the deck: MillMap.RING_AT
WIDE, TALL, DEEP = 3.18, 2.30, 1.06


def cabinet(p):
    """Folded sheet on a channel. Its middle is fixed, for cables hang from it; to either hand a door. Everything comes in at the top."""
    c = at(CAB_X, CAB_Y, CAB_Z)
    # The plinth: a channel set back under it, on four lugs.
    p.box("mill_frame", c @ at(0, 0.055, -DEEP / 2 - 0.01), (WIDE - 0.10, 0.11, DEEP - 0.10), 0.004)
    for x in (-1.36, -0.45, 0.45, 1.36):
        for z, t in ((-0.035, 1), (-DEEP + 0.015, -1)):
            p.box("mill_frame", c @ at(x, 0.007, z + t * 0.02), (0.13, 0.014, 0.12), 0.002)
            bolt(p, c @ at(x, 0.014, z + t * 0.035), 0.017)
    # The body, a millimetre or two of sheet folded round a frame.
    b0, b1 = 0.11, TALL
    loft(p, "skin_pale", c @ at(0, (b0 + b1) / 2, 0), [(WIDE, b1 - b0, 0.010, -DEEP), (WIDE, b1 - b0, 0.010, -0.030), (WIDE - 0.010, b1 - b0 - 0.010, 0.008, -0.025)], n=2)
    p.box("shadow", c @ at(0, (b0 + b1) / 2, -0.0245), (WIDE - 0.03, b1 - b0 - 0.03, 0.002), 0)
    # Two doors with a coin's width round them.
    for s in (-1, 1):
        d = c @ at(s * 1.315, (b0 + b1) / 2, 0)
        w, h = 0.52, b1 - b0 - 0.024
        shell(p, "skin_pale", d @ at(0, 0, -0.011), (w, h, 0.022), 0.008, 0.0035)
        loft(p, "skin_pale", d, [(w - 0.09, h - 0.11, 0.020, -0.002), (w - 0.10, h - 0.12, 0.018, 0.0035)], n=2)  # pressed, so that it lies flat
        for y in (-0.86, 0.0, 0.86):  # hinges, on the outer edge
            for t in (-1, 1):
                p.lathe("steel", d @ at(s * (w / 2 + 0.006), y + t * 0.026, 0.004), [(0, -0.024), (0.0085, -0.024), (0.0085, 0.024), (0, 0.024)], 9)
        for y in (-0.62, 0.62):  # quarter-turn catches, on the inner
            k = d @ at(-s * (w / 2 - 0.040), y, 0.0)
            p.lathe("steel", k @ at(pitch=FACE), [(0.0155, 0), (0.0155, 0.004), (0.012, 0.006), (0, 0.006)], 14)
            p.box("cast_dark", k @ at(0, 0, 0.0065, 0, 0, 0 if s * y > 0 else 84), (0.004, 0.018, 0.002), 0)
        k = d @ at(-s * (w / 2 - 0.042), 0.02, 0.0)  # and a flush lever between them
        bezel(p, "cast_dark", k, (0.040, 0.200, 0.012), (0.028, 0.184, 0.008), 0.004, 0.0012, n=2)
        loft(p, "steel", k @ at(0, 0.006, 0.0), [(0.018, 0.140, 0.006, 0.0), (0.018, 0.140, 0.006, 0.007), (0.014, 0.134, 0.005, 0.009)], n=2)
        for j, y in enumerate((-0.76, 0.78)):
            for i in range(9):
                loft(p, "shadow", d @ at((i - 4) * 0.036, y, 0.0036), [(0.010, 0.11, 0.005, 0.0), (0.010, 0.11, 0.005, 0.0006)], n=2)
        mark(p, d @ at(0, 0.50, 0.0036), "volts", 0.115)
    # Between them the part that is fixed. Five lights that say the ring is fed, a blank cover, the sockets (RingPort hangs here), and slots.
    f = c @ at(0, 0, 0)
    shell(p, "skin_pale", f @ at(0, (b0 + b1) / 2, -0.010), (2.084, b1 - b0 - 0.024, 0.020), 0.006, 0.0025)
    y = -5.60 - DECK
    bezel(p, "cast_dark", f @ at(0, y, 0), (2.06, 0.125, 0.030), (2.00, 0.066, 0.012), 0.010, 0.003, n=3)
    p.box("shadow", f @ at(0, y, 0.0015), (2.01, 0.076, 0.002), 0)
    for k in range(5):
        p.box("seam", f @ at(-0.90 + k * 0.45, y, 0.004), (0.18, 0.026, 0.003), 0.001)
        if k:
            p.box("cast_dark", f @ at(-1.125 + k * 0.45, y, 0.004), (0.010, 0.068, 0.006), 0)
    for u in (-0.505, 0.505):
        q = f @ at(u, 1.445, 0.0)
        shell(p, "skin_pale", q @ at(0, 0, 0.001), (0.98, 0.42, 0.006), 0.010, 0.0018)
        for i in range(4):
            for v in (-1, 1):
                stub(p, q @ at((i - 1.5) * 0.300, v * 0.185, 0.004, 0, FACE), 0.0075)
    for u in (-0.52, 0.0, 0.52):
        for i in range(11):
            for v in (0, 1):
                loft(p, "shadow", f @ at(u + (i - 5) * 0.036, 0.44 + v * 0.15, 0.0002), [(0.011, 0.118, 0.0055, 0.0), (0.011, 0.118, 0.0055, 0.0006)], n=2)
    mark(p, f @ at(-0.52, 2.095, 0.0002), "ring", 0.155)
    mark(p, f @ at(0.66, 2.095, 0.0002), "tested", 0.10, -2)
    # Its flanks: a sheet let in, on screws.
    for s in (-1, 1):
        q = c @ at(s * WIDE / 2, (b0 + b1) / 2, -DEEP / 2, s * 90)
        shell(p, "skin_pale", q @ at(0, 0, 0.001), (DEEP - 0.12, b1 - b0 - 0.14, 0.006), 0.012, 0.002)
        for i in range(3):
            for v in range(5):
                if i != 1 or v in (0, 4):
                    stub(p, q @ at((i - 1) * 0.42, (v - 2) * 0.47, 0.004, 0, FACE), 0.0075)
    # The roof: one sheet folded down all round, falling a little to the front.
    skin(p, "skin_pale", [[c @ Vector((x, y_, z)) for y_, z in ((TALL - 0.030, 0.034), (TALL + 0.010, 0.034), (TALL + 0.040, -DEEP - 0.012), (TALL - 0.030, -DEEP - 0.012), (TALL - 0.030, -DEEP), (TALL + 0.001, -DEEP), (TALL + 0.001, 0.020), (TALL - 0.030, 0.020))] for x in (-WIDE / 2 - 0.018, WIDE / 2 + 0.018)])
    for x in (-1.40, 1.40):
        e = c @ at(x, TALL + 0.022, -DEEP / 2)
        p.lathe("steel", e, [(0.030, 0), (0.030, 0.008), (0.014, 0.012), (0.014, 0.022)], 14)
        p.pipe("steel", [e @ Vector((0.034 * math.cos(t), 0.050 + 0.034 * math.sin(t), 0)) for t in [math.radians(-90 + 30 * k) for k in range(13)]], 0.009, 0.01, 8)
    # And out of its roof to the ring: three cables on a gland plate, over and down into a box on the rim.
    shell(p, "alu", c @ at(-0.80, TALL + 0.034, -0.62, 0, -90), (0.86, 0.36, 0.010), 0.01, 0.002)
    box = spot(131.5, X + 0.08, OUT + 0.012)
    loft(p, "mill_grey", box @ at(0, 0, 0, 0, -90), [(0.80, 0.56, 0.02, 0.0), (0.80, 0.56, 0.02, 0.19), (0.78, 0.54, 0.02, 0.205)], n=2)
    for u in (-0.35, 0.35):
        for v in (-0.23, 0.23):
            stub(p, box @ at(u, 0.205, v), 0.013)
    for k in range(3):
        g, h = c @ at(-1.06 + k * 0.26, TALL + 0.036, -0.62), box @ at(-0.24 + k * 0.24, 0.10, -0.28, 0, -90)
        for w in (g, h):
            p.lathe("steel", w, [(0.064, 0), (0.064, 0.026), (0.053, 0.031), (0.053, 0.072), (0.044, 0.082)], 14)
        a, b = g.translation, h.translation
        p.pipe("cable", [a, g @ Vector((0, 0.42 + 0.05 * k, 0)), h @ Vector((0, 0.62 - 0.05 * k, 0)), b], 0.040, 0.42, 12)
        for w in (g, h):  # tape in each lead's own colour? no: all three are black, and each has a number on a sleeve
            p.lathe("cable_pale", w @ at(0, 0.17, 0), [(0.0405, -0.022), (0.0425, -0.020), (0.0425, 0.020), (0.0405, 0.022)], 12)


def ring_port():
    """Three sockets on the ring's cabinet: a steel plate on six screws, and by each a label. Where they are is in mill/mill_map.gd."""
    p = Raw("RingPort")
    loft(p, "alu", at(0, 0, 0), [(1.32, 0.300, 0.012, -0.001), (1.32, 0.300, 0.012, 0.006), (1.312, 0.292, 0.010, 0.009)], n=2)
    for x in (-0.632, 0.0, 0.632):
        for y in (-0.128, 0.128):
            stub(p, at(x, y, 0.009, 0, FACE), 0.0085)
    for k, x in enumerate((-0.42, 0.0, 0.42)):
        p.lathe("cast_dark", at(x, 0, 0, 0, FACE), [(0.098, 0.006), (0.098, 0.014), (0.090, 0.020), (0.082, 0.034), (0.078, 0.040), (0, 0.040)], 32)
        for t in range(4):
            stub(p, at(x, 0, 0.012, 0, FACE) @ at(0, 0, 0, 45 + t * 90) @ at(0.0885, 0, 0), 0.0055)
        mark(p, at(x + 0.155, 0.0, 0.009), f"x{k + 1}", 0.052)
    p.done()


# --- what the mills wear out ----------------------------------------------------------------------------------------

def liner(p, c, thick, mat, q):
    """One plate of a drum's lining, stood on its end: a rib down it that lifts the ore, two holes for its bolts. `c`: the middle of its foot,
    its flat face to x."""
    hole = [moved(rounded(0.075, 0.13, 0.035, 3), 0.0, y) for y in (0.48, 1.22)]
    pierced(p, mat, c @ at(0, 0, 0, 90), [(-0.44, 0.0), (0.44, 0.0), (0.44, 1.70), (-0.44, 1.70)], hole, thick, 0.010)
    if thick > 0.05:
        loft(p, mat, c @ at(thick / 2 - 0.004, 0.85, 0, 90), [(0.26, 1.68, 0.02, 0.0), (0.15, 1.64, 0.02, 0.105), (0.13, 1.62, 0.02, 0.115)], n=2)


def end_store():
    """Under the landing, out of the way of everything: what the mills use up. Linings, which last a drum four months: one rack is full, one is
    down to three, one is empty, and two that were worn to a third of what they were stand against it. One spare length of the ring, still
    capped as it came. A bench, with the outline of each tool painted where it hangs, and most of them not there. x across the hall, z out
    from the bulkhead's posts."""
    p, q = Raw("EndStore"), random.Random(21)
    for k, (x0, have) in enumerate(((-10.7, (0, 1, 2, 3, 5, 6, 7, 8)), (-7.65, (0, 1, 6)), (-4.6, ()))):
        wide, slots = 2.70, 9
        for z in (0.24, 1.10):
            channel(p, (x0, 0.12, z), (x0 + wide, 0.12, z), 0.16, 0.07, 1 if z > 1 else -1, 0.008, "mill_orange")
        for x in (x0 + 0.04, x0 + wide - 0.04):
            channel(p, (x, 0.0, 0.14), (x, 2.02, 0.14), 0.09, 0.06, 1, 0.006, "mill_orange")
            p.box("mill_orange", at(x, 0.006, 0.66), (0.16, 0.012, 1.20), 0)
            p.box("mill_orange", aim((x, 0.20, 1.10), (x, 1.90, 0.17)), (0.060, 1.94, 0.010), 0)
        for y in (0.98, 1.94):
            p.box("mill_orange", at(x0 + wide / 2, y, 0.13), (wide, 0.07, 0.05), 0.003)
        for n in range(slots + 1):  # a rod between each and the next
            x = x0 + 0.10 + n * (wide - 0.20) / slots
            p.pipe("steel", [(x, 0.20, 1.10), (x, 0.62, 1.10), (x, 0.62, 0.98)], 0.014, 0.05, 7)
            p.pipe("steel", [(x, 0.98, 0.15), (x, 0.98, 0.50), (x, 1.02, 0.52)], 0.014, 0.03, 7)
            p.pipe("steel", [(x, 1.94, 0.15), (x, 1.94, 0.40), (x, 1.98, 0.42)], 0.014, 0.03, 7)
        for n in have:
            x = x0 + 0.10 + (n + 0.5) * (wide - 0.20) / slots
            liner(p, at(x - 0.03, 0.205, 0.66 + q.uniform(-0.03, 0.04), q.uniform(-1.2, 1.2), 0, q.uniform(-2.2, 2.2)), 0.10, "mill_plate" if (k + n) % 4 else "oxide", q)
        mark(p, at(x0 + wide / 2, 1.94, 0.156), f"liners{k + 1}", 0.055)
    for k, (x, lean) in enumerate(((-3.7, 12), (-3.05, 15))):  # worn out: a third as thick, and bright
        liner(p, at(x, 0.0, 1.62, 90 + 5 * k - 4, 0, 0) @ at(0, 0, 0, 0, 0, lean), 0.030, "steel", q)
    # A length of the ring: forty-five degrees of it, lying on its curve in two cradles. Its flanges are blanked with ply, and strapped.
    cx, cz, mid = 2.75, 1.02, 180.0
    turn = at(cx, OUT + 0.28, cz, 90)  # the ring's own axle comes to lie along z
    before = set(p.bm.verts)
    a0, a1 = mid - 22.1, mid + 22.1
    sweep(p, "mill_pale", block(-HALF, HALF, IN, OUT, 0.022), a0, a1, 2.8)
    for d in (a0, a1):
        pierced(p, "mill_frame", at(0, 0, 0, 0, d) @ at(0, (IN + OUT) / 2 + 0.035, 0), rounded(2 * HALF + 0.17, OUT - IN + 0.12, 0.05, 2), [], 0.022, 0.004)
        s = 1 if d > mid else -1
        shell(p, "cloth", at(0, 0, 0, 0, d) @ at(0, (IN + OUT) / 2 + 0.02, s * 0.022), (2 * HALF + 0.10, OUT - IN + 0.05, 0.018), 0.03, 0.004)
        for u in (-0.45, 0.45):
            p.box("strap", at(0, 0, 0, 0, d) @ at(u, (IN + OUT) / 2 + 0.03, s * 0.034), (0.05, OUT - IN + 0.16, 0.006), 0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (HALF - 0.004), s * (HALF + 0.008)))
        sweep(p, "mill_pale", block(x0, x1, IN + 0.10, OUT - 0.09, 0.003), a0 + 1.0, a1 - 1.0, 2.8)
        for j in range(11):
            for r in (IN + 0.135, OUT - 0.125):
                stub(p, flank(a0 + 1.8 + j * (a1 - a0 - 3.6) / 10, r, s, 0) @ at(0, 0, 0.008, 0, FACE), 0.011)
        for k in range(3):
            slit(p, flank(mid + (k - 1) * 15, OUT - 0.235, s, 0) @ at(0, 0, 0.008), 0.26, "screen_dead")
    sweep(p, "copper", block(-HALF + 0.09, HALF - 0.09, IN - 0.03, IN + 0.03, 0.02), a0 + 0.6, a1 - 0.6, 3)
    for v in p.bm.verts:
        if v not in before:
            v.co = turn @ v.co
    for s in (-1, 1):  # what it lies in
        for z in (cz - 0.50, cz + 0.50):
            line = [((OUT + 0.02) * math.sin(math.radians(t)) * s, OUT + 0.28 - (OUT + 0.02) * math.cos(math.radians(t))) for t in range(8, 17, 2)]
            foot = [(line[-1][0] + 0.10 * s, line[-1][1] - 0.02), (line[-1][0] + 0.22 * s, 0.0), (line[0][0] - 0.16 * s, 0.0), (line[0][0] - 0.06 * s, line[0][1] - 0.02)]
            pierced(p, "mill_yellow", at(cx, 0, z), [*line, *foot] if s < 0 else [*line, *foot][::-1], [], 0.06, 0.004)
        for x in (1.02, 1.86):
            p.box("mill_yellow", at(cx + s * x, 0.08, cz), (0.08, 0.10, 1.06), 0.004)
        x = 1.45 * s  # lashed down to the deck
        y = OUT + 0.28 - IN * math.cos(math.asin(abs(x) / IN))
        for z, t in ((cz - HALF - 0.012, -1), (cz + HALF + 0.012, 1)):
            p.box("strap", at(cx + x, (y + 0.05) / 2 + 0.02, z), (0.05, y - 0.02, 0.006), 0)
            p.box("steel", at(cx + x, 0.46, z + t * 0.012), (0.07, 0.13, 0.03), 0.004)
            p.pipe("steel", [(cx + x - 0.03, 0.0, z), (cx + x - 0.03, 0.05, z), (cx + x + 0.03, 0.05, z), (cx + x + 0.03, 0.0, z)], 0.009, 0.02, 6)
        p.box("strap", at(cx + x, y + 0.006, cz), (0.05, 0.006, 2 * HALF + 0.03), 0)
    mark(p, at(cx - 0.55, 0.80, cz + HALF + 0.016), "sparering", 0.21, 5)
    # The rail over all of it, hung from the landing's arms, with a hoist on it.
    beam(p, (-11.4, 6.50, 0.96), (12.2, 6.50, 0.96), 0.24, 0.14, 0.012, "mill_yellow")
    for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):
        for z in (0.91, 1.01):
            p.box("mill_frame", at(x, 6.80, z), (0.09, 0.40, 0.012), 0)
        p.box("mill_frame", at(x, 6.99, 0.96), (0.20, 0.012, 0.24), 0)
    h = at(-0.9, 6.38, 0.96)
    for s in (-1, 1):
        shell(p, "mill_orange", h @ at(0, -0.02, s * 0.105), (0.36, 0.26, 0.020), 0.05, 0.004)
        for x in (-0.11, 0.11):
            p.lathe("steel", h @ at(x, 0.055, s * 0.092, 0, -s * FACE), [(0.050, 0), (0.050, 0.030), (0, 0.030)], 14)
    p.tube("steel", h @ Vector((0, -0.12, -0.13)), h @ Vector((0, -0.12, 0.13)), 0.018, 8)
    p.lathe("mill_orange", h @ at(0, -0.34, 0, 0, FACE), [(0, -0.15), (0.13, -0.15), (0.17, -0.12), (0.17, 0.12), (0.13, 0.15), (0, 0.15)], 24)
    p.box("steel", h @ at(0, -0.16, 0), (0.05, 0.12, 0.05), 0.004)
    for x, y1, kind in ((-0.05, 3.05, 1), (0.10, 1.35, 0), (0.17, 1.35, 0)):  # one chain with a hook, and the loop it is worked by
        n = int((6.38 - 0.44 - y1) / 0.060)
        for k in range(n):
            p.pipe("steel", [h @ at(x, -0.44 - k * 0.060, 0.03, 90 * (k % 2)) @ Vector((0.016 * math.cos(j * math.tau / 6), 0.040 * math.sin(j * math.tau / 6), 0)) for j in range(7)], 0.006, 0.004, 4)
    c = Vector((-0.95, 3.0, 0.99))
    p.lathe("mill_yellow", at(*c), [(0, 0.10), (0.035, 0.09), (0.05, 0.04), (0.035, -0.02), (0, -0.03)], 12)
    p.pipe("steel", [c + Vector(v) for v in ((0, 0, 0), (0, -0.09, 0), (0.07, -0.16, 0), (0.05, -0.27, 0), (-0.05, -0.28, 0), (-0.085, -0.20, 0))], 0.019, 0.05, 9)
    # The bench: folded steel, a vice, drawers, a board over it.
    x0, x1 = 7.9, 11.3
    p.box("steel", at((x0 + x1) / 2, 0.92, 0.62), (x1 - x0, 0.045, 0.82), 0.006)
    for x in (x0 + 0.10, x1 - 0.10):
        for z in (0.28, 0.94):
            p.box("mill_grey", at(x, 0.45, z), (0.06, 0.90, 0.06), 0.004)
        p.box("mill_grey", at(x, 0.16, 0.61), (0.045, 0.045, 0.62), 0.003)
    p.box("mill_grey", at((x0 + x1) / 2, 0.16, 0.30), (x1 - x0 - 0.2, 0.045, 0.045), 0.003)
    d = at(x0 + 0.66, 0.60, 0.62)
    loft(p, "mill_grey", d, [(0.92, 0.58, 0.010, -0.33), (0.92, 0.58, 0.010, 0.330)], n=2)
    for k, (y, tall, out) in enumerate(((0.205, 0.13, 0.0), (0.06, 0.13, 0.16), (-0.145, 0.25, 0.0))):
        shell(p, "mill_grey", d @ at(0, y, 0.339 + out), (0.89, tall, 0.016), 0.006, 0.003)
        p.box("steel", d @ at(0, y + tall / 2 - 0.035, 0.355 + out), (0.30, 0.016, 0.018), 0.004)
        if out:
            for t in (-1, 1):
                p.box("mill_grey", d @ at(t * 0.43, y - 0.01, 0.33 + out / 2), (0.008, tall - 0.03, out), 0)
            p.box("cast_dark", d @ at(0, y - 0.05, 0.33 + out / 2), (0.86, 0.006, out), 0)
    v = at(x1 - 0.75, 0.945, 0.88)
    p.lathe("cast_dark", v, [(0, 0), (0.11, 0), (0.11, 0.02), (0.07, 0.04), (0.06, 0.09), (0, 0.09)], 18)
    p.box("cast_dark", v @ at(0, 0.13, -0.05), (0.10, 0.12, 0.26), 0.012)
    p.box("cast_dark", v @ at(0, 0.13, 0.16), (0.10, 0.12, 0.06), 0.012)
    p.box("steel", v @ at(0, 0.18, 0.085), (0.15, 0.035, 0.02), 0.002)
    p.box("steel", v @ at(0, 0.18, 0.125), (0.15, 0.035, 0.02), 0.002)
    p.tube("steel", v @ Vector((0, 0.12, 0.08)), v @ Vector((0, 0.12, 0.27)), 0.014, 9)
    p.tube("steel", v @ Vector((-0.13, 0.12, 0.25)), v @ Vector((0.13, 0.12, 0.25)), 0.007, 7)
    b = at((x0 + x1) / 2, 1.78, 0.045)
    shell(p, "skin_white", b, (x1 - x0, 1.10, 0.014), 0.012, 0.003)
    spots = [("spanner", -1.45 + 0.17 * k, 0.26, 0.42 - 0.035 * k) for k in range(8)] + [("hammer", 0.25, 0.22, 0.40), ("hammer", 0.55, 0.22, 0.34), ("bar", 0.98, 0.06, 0.92), ("bar", 1.12, 0.06, 0.92)] + [("driver", -1.45 + 0.13 * k, -0.30, 0.26) for k in range(6)] + [("ring", -0.38 + 0.30 * k, -0.28, 0.24) for k in range(3)]
    for k, (what, x, y, long) in enumerate(spots):
        there = k in (2, 6, 9, 12, 15, 16, 20)
        for mat, lift, thick, grow in (("shadow", 0.0072, 0.0004, 0.005), *((("steel", 0.024, 0.012, 0.0),) if there else ())):
            w = b @ at(x, y, lift, 0, 0, 1.5 if there and grow == 0 else 0)
            if what == "spanner":
                p.box(mat, w, (0.030 + grow, long * 0.72, thick), 0)
                for t in (-1, 1):
                    p.lathe(mat, w @ at(0, t * long * 0.42, 0, 0, FACE), [(0.012, -thick / 2), (0.036 + grow, -thick / 2), (0.036 + grow, thick / 2), (0.012, thick / 2), (0.012, -thick / 2)], 14)
            elif what == "hammer":
                p.box(mat, w @ at(0, -0.04, 0), (0.030 + grow, long, thick), 0)
                p.box(mat, w @ at(0, long / 2 - 0.05, thick), (0.15 + grow, 0.055 + grow, thick * 3), 0)
            elif what == "ring":
                p.lathe(mat, w @ at(0, 0, 0, 0, FACE), [(long * 0.36, -thick / 2), (long / 2 + grow, -thick / 2), (long / 2 + grow, thick / 2), (long * 0.36, thick / 2), (long * 0.36, -thick / 2)], 24)
            else:
                p.box(mat, w, (0.022 + grow, long, thick), 0)
                if what == "driver":
                    p.box("mill_orange" if there and grow == 0 else mat, w @ at(0, -long * 0.32, 0.001), (0.036 + grow, long * 0.36, thick + 0.004), 0)
        p.lathe("steel", b @ at(x - 0.0, y + long * 0.5 + 0.03, 0.007, 0, FACE), [(0.005, 0), (0.005, 0.030), (0, 0.030)], 6)
    for k, (x, w, h, mat) in enumerate(((9.35, 0.34, 0.20, "mill_orange"), (9.80, 0.22, 0.26, "cast_dark"))):
        shell(p, mat, at(x, 0.945 + h / 2, 0.50, 7 - 20 * k), (w, h, 0.24), 0.012, 0.005)
    for k, x in enumerate((11.62, 12.10, 12.58)):  # lockers, one open and empty
        c = at(x, 1.03, 0.30)
        loft(p, "mill_grey", c, [(0.47, 1.90, 0.008, -0.24), (0.47, 1.90, 0.008, 0.236)], n=2)
        if k == 1:
            p.box("shadow", c @ at(0, 0, 0.2368), (0.42, 1.82, 0.001), 0)
        door_ = c @ at(-0.222, 0, 0.246) @ at(yaw=-74 if k == 1 else 0) @ at(0.222, 0, 0)
        shell(p, "mill_grey", door_, (0.445, 1.86, 0.016), 0.006, 0.003)
        for j in range(5):
            p.box("shadow", door_ @ at(0, 0.62 + j * 0.035, 0.0084), (0.20, 0.010, 0.001), 0)
        p.box("steel", door_ @ at(0.17, -0.02, 0.016), (0.022, 0.12, 0.018), 0.004)
    p.done()


STANDS = {
    "EndStore": [(0, 0, 0.62, 0)],
    "MillDrum": [(3.0, 7.4, MILLS[1], 0), (3.0, 7.4, MILLS[0], 0)],
    "Stator": [(3.0, 7.4, MILLS[0], 0)],
    "RingPort": [(6.0, 1.02, MILLS[0] + CAB_Z, 0)],
}


def sixteenth(c):
    """Which part of the circle a face is in, for laying it on its page: see pages._seams."""
    return math.floor((math.degrees(math.atan2(c.y, c.z)) + 180.3) / 22.5)


def main(out):
    start()
    marks_of("mills")
    drum()
    ring()
    ring_port()
    end_store()
    finish(out, STANDS, (), PAGES, [], {"drum": sixteenth, "ring": sixteenth})


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
