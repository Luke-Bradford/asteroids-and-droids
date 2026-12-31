"""The pen of the weigh house, the girder over it, the roof, and the shelf by the glass. Drawn for tools/blender/weigh_house.py, in its axes."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix, Vector  # noqa: E402

import fit  # noqa: E402
from fit import hung_lamp, mark  # noqa: E402
from parts import FACE, loft, shell, skin, stud, up  # noqa: E402
from shapes import aim, at  # noqa: E402
from weigh_walls import backing, band, dot, head, kick, panel, rnd  # noqa: E402

X, Z, BARS, PEN, G = 7.0, 8.0, 2.0, 3.0, 5.0
LOW, HIGH, LEVEL = 11.0, 14.0, 3.0
WEB = 0.16  # how far behind its two flanges the girder's web stands
PIVOT = (-1.274, 1.87)


def frame_of(o, y, z):
    """A place whose y and z point those ways."""
    y, z = Vector(y).normalized(), Vector(z).normalized()
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


def faced(o, z):
    """A place whose z points that way and whose x lies level."""
    z = Vector(z).normalized()
    x = Vector((0, 1, 0)).cross(z).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


def roof_at(z):
    return min(HIGH, LOW + (z + Z) * (HIGH - LOW) / (LEVEL + Z))


ROOF = frame_of((0, LOW, -Z), (0, HIGH - LOW, LEVEL + Z), (0, -(LEVEL + Z), HIGH - LOW))
CROWN = frame_of((0, HIGH, LEVEL), (0, 0, 1), (0, -1, 0))
SLOPE = math.hypot(HIGH - LOW, LEVEL + Z)


# --- the girder ------------------------------------------------------------------------------------------------------

def front():
    """The long face of the gallery: a plate girder two metres deep from wall to wall. Its edges stand where a hand finds them, its web is let in. Seen from
    behind, as one comes in: x here is the house's the other way about."""
    p = fit.Raw("HouseFront")
    w, green = at(0, 0, BARS, 180), "wh_girder"
    backing(p, w, -X, X, PEN + 0.03, G - 0.05, green, -WEB, 0.24, 5)
    p.box(green, w @ at(0, PEN + 0.0225, -WEB / 2 - 0.006), (2 * X, 0.043, WEB + 0.010), 0.004)
    p.box(green, w @ at(0, G - 0.0375, -WEB / 2 - 0.006), (2 * X, 0.043, WEB + 0.010), 0.004)
    p.box("wh_strip", w @ at(0, G - 0.0085, -0.0035), (2 * X, 0.0150, 0.007), 0.002)  # and the edge of the deck
    low, tall = PEN + 0.046, G - 0.061
    for k in range(-6, 7):  # a flat every metre, its inner corners cut off so that a weld can pass
        line = [(-WEB + 0.001, low + 0.045), (-WEB + 0.045, low), (-0.004, low), (-0.004, tall), (-WEB + 0.045, tall), (-WEB + 0.001, tall - 0.045)]
        skin(p, green, [[w @ Vector((k + s * 0.0065, y, z)) for z, y in line] for s in (-1, 1)])
        for s in (-1, 1):  # the weld itself
            p.tube("wh_weld", w @ Vector((k + s * 0.0085, low + 0.05, -WEB + 0.006)), w @ Vector((k + s * 0.0085, tall - 0.05, -WEB + 0.006)), 0.0055, 5)
    for s in (-1, 1):  # what takes its load at either wall: an angle, and sixteen bolts
        p.box("wh_frame", w @ at(s * (X - 0.085), (low + tall) / 2, -WEB + 0.012), (0.165, tall - low - 0.03, 0.014), 0.003)
        p.box("wh_frame", w @ at(s * (X - 0.009), (low + tall) / 2, -WEB / 2 + 0.004), (0.016, tall - low - 0.03, WEB - 0.030), 0.003)
        for y in range(8):
            for a in (0.055, 0.125):
                head(p, w @ at(s * (X - a), low + 0.13 + y * (tall - low - 0.26) / 7, -WEB + 0.019), 0.013)
    # Two lengths of it were made one here.
    c = w @ at(-2.5, (low + tall) / 2, -WEB)
    p.box("wh_frame", c @ at(0, 0, 0.012), (0.72, 1.50, 0.014), 0.003)
    for a in (-0.28, -0.10, 0.10, 0.28):
        for b in range(7):
            head(p, c @ at(a, -0.63 + 0.21 * b, 0.019), 0.0165)
    p.box("shadow", c @ at(0, 0, 0.0196), (0.007, 1.49, 0.0010), 0)  # laid on in two halves, so that one man could lift it
    # The wires to the pen's lamps, in a pipe that goes through every flat.
    y, z = PEN + 0.27, -WEB + 0.046
    p.tube("wh_pipe", w @ Vector((-X + 0.02, y, z)), w @ Vector((X - 0.02, y, z)), 0.016, 10)
    for k in range(-6, 7):
        for s in (-1, 1):
            p.lathe("wh_pipe", aim(w @ Vector((k + s * 0.0066, y, z)), w @ Vector((k + s * 0.02, y, z))), [(0.027, 0), (0.027, 0.004), (0.016, 0.005)], 12)
    for x in (-5.5, -3.5, -0.5, 1.5, 3.5, 5.5):
        p.box("wh_steel", w @ at(x, y, -WEB + 0.022), (0.030, 0.085, 0.040), 0.003)
    fit.box(p, w @ at(-0.5, y + 0.02, -WEB + 0.004), 0.22, 0.26, 0.085, "wh_frame", 0, 4)
    # The white the reed is read against.
    c = w @ at(-PIVOT[0], 4.40, 0.004)
    shell(p, "wh_reed_white", c, (2.56, 0.58, 0.010), 0.02, 0.003)
    for x in (-1.23, 0.0, 1.23):
        for y in (-0.24, 0.24):
            stud(p, c @ at(x, y, 0.005), 0.009)
    mark(p, c @ at(0, 0.0, 0.005), "level", 0.42)
    c = w @ at(-PIVOT[0] - 1.774, 4.42, 0.004)
    shell(p, "wh_strip", c, (0.94, 0.30, 0.008), 0.012, 0.002)
    for x in (-0.44, 0.44):
        for y in (-0.12, 0.12):
            dot(p, c @ at(x, y, 0.004), 0.009)
    mark(p, c @ at(0, 0, 0.004), "reed", 0.22)
    # What stands over the gate.
    c = w @ at(-4.0, 3.62, 0.004)
    shell(p, "wh_frame", c, (2.44, 0.36, 0.008), 0.015, 0.002)
    for x in (-1.15, 0.0, 1.15):
        for y in (-0.145, 0.145):
            head(p, c @ at(x, y, 0.004), 0.009)
    mark(p, c @ at(0, 0, 0.004), "unpaid", 0.20)
    boats(p, w)
    return p


def boats(p, w):
    """Every boat that went through, OUT and BACK. It runs in two guides: hauled up by its straps to be written on from the gallery, let down to be read."""
    x, y, wide, high = 4.9, 3.93, 3.16, 1.235
    c = w @ at(x, y, 0.0)
    for s in (-1, 1):
        g = c @ at(s * (wide / 2 + 0.030), 0, 0)
        p.box("wh_frame", g @ at(0, 0.10, 0.004), (0.074, 1.70, 0.009), 0.002)
        p.box("wh_frame", g @ at(s * 0.033, 0.10, 0.026), (0.008, 1.70, 0.040), 0.002)
        p.box("wh_frame", g @ at(s * 0.012, 0.10, 0.0445), (0.046, 1.70, 0.007), 0.002)
        for k in range(4):
            dot(p, g @ at(-s * 0.018, -0.62 + 0.48 * k, 0.0085), 0.008)
        p.box("wh_steel", g @ at(-s * 0.006, -0.735, 0.026), (0.048, 0.040, 0.036), 0.003)  # what it comes down on
    b = c @ at(0, 0, 0.026)
    p.box("wh_board", b, (wide, high, 0.016), 0.001)
    for a, k, m, n in ((0, high / 2 + 0.010, wide + 0.02, 0.032), (0, -high / 2 - 0.010, wide + 0.02, 0.032), (-wide / 2, 0, 0.026, high - 0.012), (wide / 2, 0, 0.026, high - 0.012)):
        p.box("wh_strip", b @ at(a, k, 0.0005), (m, n, 0.024), 0.003)
    p.box("wh_strip", b @ at(0, -high / 2 - 0.022, 0.034), (1.5, 0.006, 0.050), 0.0015)  # a lip for the chalk
    p.lathe("para_chalk", b @ at(0.31, -high / 2 - 0.0135, 0.036, 4, 0, 90), [(0, -0.020), (0.0052, -0.020), (0.0054, 0.018), (0, 0.020)], 8)
    mark(p, b @ at(0, 0, 0.008), "boats", 1.18)
    for s in (-1, 1):  # up over the edge and twice round the rail
        a = x + s * 1.05
        rail, r = Vector((a, G + 0.88, -0.030)), 0.0315
        p.box("wh_steel", w @ at(a, y + high / 2 + 0.010, 0.0415), (0.080, 0.050, 0.008), 0.002)
        turn = [rail + Vector((0, r * math.sin(t), r * math.cos(t))) for t in [math.radians(-10 + 30 * k) for k in range(13)]]
        pts = [Vector((a, y + high / 2 - 0.005, 0.050)), Vector((a, y + high / 2 + 0.05, 0.048)), Vector((a, G - 0.04, 0.016)), Vector((a, G + 0.02, 0.0095)), Vector((a, G + 0.45, 0.008)), *turn, *[Vector((a + 0.006 * k, G + 0.87 - 0.055 * k, 0.012 + 0.003 * math.sin(k))) for k in range(7)]]
        band(p, "wh_web", [w @ q for q in pts], (1, 0, 0), 0.046, 0.004)
    for x_, h, n in ((x + 0.4, 0.20, "grease2"), (x - 0.7, 0.16, "grease1")):  # wiped, by the flat of a hand
        mark(p, b @ at(x_ - x, -0.36, 0.008), n, h * 1.6)


def pen_top():
    """Overhead in the pen: the girder's floor beams from wall to wall, the deck's underside dark between them, the lamps' pipe."""
    p = fit.Raw("HousePenTop")
    w = frame_of((0, PEN, BARS), (0, 0, 1), (0, -1, 0))
    deep = 0.24
    backing(p, w, -X, X, 0.02, 6.0, "wh_back", -deep, 0.5, 3)
    for k in range(8):
        x = min(X - 0.07, max(-X + 0.07, -X + 2 * k))
        p.box("wh_girder", w @ at(x, 3.086, -0.0085), (0.14, 5.808, 0.015), 0.003)
        p.box("wh_girder", w @ at(x, 3.086, -deep / 2 - 0.008), (0.012, 5.808, deep - 0.018), 0)
        for y in (0.25, 5.86):
            for s in (-1, 1):
                head(p, w @ at(x + s * 0.045, y, -0.001), 0.010)
    for k in range(7):
        for j, y in enumerate((1.25, 2.55, 3.75, 4.95)):
            p.box("wh_frame", w @ at(-X + 1 + 2 * k, y, -0.105), (1.98, 0.055, 0.010), 0.002)
            p.box("wh_frame", w @ at(-X + 1 + 2 * k, y + 0.022, -0.175), (1.98, 0.008, 0.130), 0)
            for s in (-1, 1):
                p.box("wh_frame", w @ at(-X + 1 + 2 * k + s * 0.975, y - 0.03, -0.13), (0.010, 0.14, 0.12), 0.002)
    # The pipe to its three lamps, and a drop to each.
    y = 2.66
    pts = [w @ Vector(q) for q in ((-5.0, 0.03, -0.060), (-5.0, y, -0.060), (X - 1.6, y, -0.060))]
    p.pipe("wh_pipe", pts, 0.013, 0.06, 9)
    for x in (-4.4, 0.0, 4.0):
        p.box("wh_frame", w @ at(x, y, -0.052), (0.13, 0.13, 0.075), 0.006)
        p.pipe("wh_pipe", [w @ Vector((x, y, -0.05)), w @ Vector((x, y + 0.22, -0.045)), w @ Vector((x, y + 0.32, 0.0))], 0.010, 0.04, 8)
    return p


# --- the bars -----------------------------------------------------------------------------------------------------------

def bars():
    """Made in panels two metres wide, bolted to one another at their posts; each bar goes through three flats and is welded there."""
    p = fit.Raw("HouseBars")
    r = 0.0185
    for x0 in (-7, -5, -3, -1, 1, 5):
        a, b = x0 + 0.006, x0 + 1.994
        for k in range(1, 10):
            x = a + (b - a) * k / 10
            p.tube("wh_bar", (x, 0.02, BARS), (x, PEN - 0.055, BARS), r, 10)
            for y in (0.22, 1.02, 2.62):
                for s in (-1, 1):
                    p.lathe("wh_bar", at(x, y + s * 0.0070, BARS, 0, 0 if s > 0 else 180), [(r + 0.0060, 0), (r - 0.001, 0.0070)], 9)
        for y in (0.22, 1.02, 2.62):
            p.box("wh_bar", at((a + b) / 2, y, BARS), (b - a - 0.07, 0.014, 0.075), 0.003)
        for x in (a + 0.018, b - 0.018):
            p.box("wh_bar", at(x, (PEN - 0.03) / 2, BARS), (0.036, PEN - 0.09, 0.078), 0.004)
        for y in (0.42, 1.45, 2.42):  # one bolt through the two posts
            for s, x in ((-1, a + 0.036), (1, b - 0.036)):
                p.lathe("wh_bolt", at(x, y, BARS, 0, 0, s * 90), [(0.022, 0), (0.022, 0.003), (0.0125, 0.003), (0.0125, 0.014), (0, 0.014)], 6)
    # Over the gate: a head, and the short bars above it.
    p.box("wh_bar", at(4.0, 2.62, BARS), (2.0, 0.040, 0.078), 0.004)
    for k in range(1, 10):
        p.tube("wh_bar", (3.0 + 0.2 * k, 2.64, BARS), (3.0 + 0.2 * k, PEN - 0.055, BARS), r, 10)
    p.box("wh_frame", at(0, PEN - 0.030, BARS + 0.005), (2 * X, 0.055, 0.086), 0.004)
    for a, b in ((-X, 2.994), (5.006, X)):  # the shoe they stand in, screwed to the floor beside them
        p.box("wh_frame", at((a + b) / 2, 0.006, BARS), (b - a, 0.012, 0.170), 0.003)
        for s in (-1, 1):
            p.box("wh_frame", at((a + b) / 2, 0.028, BARS + s * 0.046), (b - a, 0.034, 0.008), 0.002)
        n = round((b - a) / 0.5)
        for k in range(n):
            for s in (-1, 1):
                p.lathe("wh_bolt", at(a + (b - a) * (k + 0.5) / n, 0.012, BARS + s * 0.068), [(0.017, 0), (0.017, 0.003), (0.0105, 0.003), (0.0105, 0.012), (0, 0.0125)], 6)
    # What the gate runs on, over it and behind the bars, and the hood that keeps things off it.
    p.box("wh_steel", at(2.95, 2.655, BARS + 0.125), (4.25, 0.05, 0.012), 0.002)
    for x in (0.95, 1.95, 2.95, 3.95, 4.95):
        p.box("wh_frame", at(x, 2.655, BARS + 0.079), (0.05, 0.05, 0.080), 0.003)
        head(p, at(x, 2.655, BARS + 0.131), 0.009)
        p.box("wh_frame", at(x, 2.735, BARS + 0.045), (0.050, 0.120, 0.008), 0.002)
    p.box("wh_frame", at(2.95, 2.800, BARS + 0.115), (4.30, 0.008, 0.150), 0.002)
    p.box("wh_frame", at(2.95, 2.776, BARS + 0.188), (4.30, 0.052, 0.006), 0.002)
    for x in (0.80, 5.10):  # its two stops
        p.box("wh_kick", at(x, 2.70, BARS + 0.125), (0.05, 0.070, 0.070), 0.006)
    # And what the bolt goes into.
    p.box("wh_frame", at(5.094, 1.245, BARS + 0.085), (0.122, 0.13, 0.10), 0.008)
    # A guide on the floor for its foot.
    p.box("wh_steel", at(1.95, 0.004, BARS + 0.168), (2.1, 0.008, 0.026), 0.002)
    # Claims, wired on by whoever waited, and never taken off.
    for x, y, n, lean in ((0.5964, 1.29, 1, 7), (1.2048, 1.16, 2, -5), (-1.4036, 1.36, 3, 11), (5.8012, 1.42, 2, -9), (-2.3976, 1.22, 1, 3)):
        claim(p, x, y, n, lean)
    return p


def claim(p, x, y, n, lean):
    r = 0.0205
    ring = [Vector((x + r * math.cos(t), y + 0.010 * math.sin(t), BARS + r * math.sin(t))) for t in [k * math.tau / 10 for k in range(10)]]
    p.pipe("wh_steel", [*ring, ring[0]], 0.0013, 0.004, 5)
    c = at(x, y, BARS - r - 0.004, 180, 0, lean)
    p.pipe("wh_steel", [c @ Vector(q) for q in ((0, 0, 0.002), (0.004, -0.030, 0.003), (0.0, -0.058, 0.002))], 0.0013, 0.004, 5)
    b = c @ at(0, -0.055, 0.003, 0, 0, -90) @ at(0.100, 0, 0)
    skin(p, "wh_label", [[b @ Vector((u, v, 0.010 * math.sin(u * 14 + n) + s * 0.0008)) for u, v in ((-0.104, -0.036), (-0.090, -0.050), (0.100, -0.050), (0.100, 0.050), (-0.090, 0.050), (-0.104, 0.036))] for s in (-1, 1)])
    mark(p, b @ at(0.0, 0, 0.006), f"claim{n}", 0.094)


def gate():
    """A frame of flat bar on two wheels, a brace against its sagging, and where hands took it nothing left of the paint. It slides behind the bars."""
    p = fit.Raw("HouseGate")
    z = BARS + 0.12
    for y in (0.075, 2.525):
        p.box("wh_ochre", at(4.0, y, z), (2.0, 0.080, 0.050), 0.005)
    for x in (3.035, 4.965):
        p.box("wh_ochre", at(x, 1.3, z), (0.070, 2.37, 0.050), 0.005)
    p.box("wh_ochre", at(4.0, 1.02, z), (1.86, 0.014, 0.066), 0.003)
    for k in range(1, 10):
        x = 3.07 + 1.86 * k / 10
        p.tube("wh_bar", (x, 0.11, z), (x, 2.49, z), 0.0165, 10)
        for s in (-1, 1):
            p.lathe("wh_bar", at(x, 1.02 + s * 0.007, z, 0, 0 if s > 0 else 180), [(0.0225, 0), (0.0200, 0.0045), (0.0155, 0.0070)], 12)
    a, b = Vector((3.09, 0.13, z + 0.0225)), Vector((4.91, 0.99, z + 0.0225))
    p.box("wh_ochre", aim(a, b), (0.045, (b - a).length, 0.008), 0.002)
    for x, y, sx, sy in ((3.07, 0.115, 1, 1), (4.93, 0.115, -1, 1), (3.07, 2.485, 1, -1), (4.93, 2.485, -1, -1)):  # a gusset in each corner
        skin(p, "wh_ochre", [[Vector((x + sx * u, y + sy * v, z + d)) for u, v in ((0, 0), (0.17, 0), (0, 0.17))] for d in (0.012, 0.021)])
    for x in (3.3, 4.7):  # hung from its rail by two wheels
        p.box("wh_frame", at(x, 2.60, z + 0.030), (0.09, 0.19, 0.010), 0.003)
        for y in (2.525, 2.555):
            head(p, at(x + (0.025 if y > 2.53 else -0.025), y, z + 0.035), 0.007)
        p.lathe("wh_steel", at(x, 2.705, z + 0.012, 0, FACE), [(0, -0.014), (0.034, -0.014), (0.028, -0.006), (0.028, 0.006), (0.034, 0.014), (0, 0.014)], 18)
        head(p, at(x, 2.705, z + 0.026), 0.010)
    loft(p, "wh_steel", at(4.93, 1.245, z + 0.0252), [(0.17, 0.24, 0.02, 0.0), (0.17, 0.24, 0.02, 0.014), (0.158, 0.228, 0.015, 0.017)], n=3)
    p.box("shadow", at(4.965, 1.245, z + 0.0425), (0.060, 0.036, 0.0012), 0)
    for y in (-0.09, 0.09):
        for x in (-0.055, 0.055):
            head(p, at(4.93 + x, 1.245 + y, z + 0.042), 0.007)
    # A hand's length of bar to haul it by, and on the other side, where it goes close by the bars, a flat to push at.
    p.pipe("gate_grip", [(3.035, 1.16, z + 0.020), (3.035, 1.16, z + 0.075), (3.035, 1.47, z + 0.075), (3.035, 1.47, z + 0.020)], 0.0125, 0.03, 10)
    p.box("wh_steel", at(3.035, 1.30, z - 0.0265), (0.062, 0.34, 0.004), 0.001)
    return p


def net(p, w, wide, high, seed):
    """A cargo net hung up by its corners to be out of the way: eight ropes across, seven down, and all of them slack."""
    q = random.Random(seed)
    nx, ny = 9, 6

    def spot(i, j):
        u, v = i / nx, j / ny
        sag = 0.30 * (4 * u * (1 - u)) * (1 - 0.35 * v)
        x = (u - 0.5) * wide * (1 - 0.42 * v ** 0.8) + 0.03 * math.sin(v * 9 + i)
        return w @ Vector((x, -v * high - sag * (0.4 + 0.6 * (1 - v)), 0.022 + 0.012 * math.sin(i * 2.1 + j) + 0.015 * v))
    lines = [[spot(i, j / 2) for j in range(ny * 2 + 1)] for i in range(nx + 1)] + [[spot(i / 2, j) for i in range(nx * 2 + 1)] for j in range(ny + 1)]
    for k, line in enumerate(lines):
        band(p, "wh_web", line, w.to_3x3() @ Vector((1, 0, 0) if k <= nx else (0, 1, 0)), 0.026 if 0 < k % (nx + 1) < nx else 0.040, 0.003)
    for i in range(1, nx):
        for j in range(1, ny):
            if q.random() < 0.9:
                p.box("wh_web", Matrix.Translation(spot(i, j)) @ w.to_3x3().to_4x4() @ at(0, 0, 0.0035, 0, 0, 45), (0.036, 0.036, 0.0035), 0)
    for s in (0, nx):
        c = Matrix.Translation(spot(s, 0)) @ w.to_3x3().to_4x4()
        p.pipe("wh_steel", [c @ Vector(v) for v in ((0, 0.055, -0.020), (0, 0.030, 0.014), (0, -0.020, 0.018), (0, -0.010, 0.030))], 0.005, 0.012, 7)
        p.box("wh_frame", c @ at(0, 0.055, -0.018), (0.060, 0.060, 0.010), 0.002)


def left_behind():
    p = fit.Raw("HouseLeft")
    net(p, at(-X + 0.032, 2.40, 4.0, 90), 2.3, 1.05, 5)
    return p


# --- upstairs --------------------------------------------------------------------------------------------------------------

def dado():
    """The gallery's own two walls as high as a rail: sheet, and rubber at its foot."""
    p = fit.Raw("HouseWallE")
    for s in (-1, 1):
        w = at(s * X, G, 0, -90 * s) @ at(0, 0, 0.012)
        for k in range(3):
            a, b = sorted((s * (2 + 2 * k), s * (4 + 2 * k)))
            panel(p, "wh_sheet" if k != 1 or s < 0 else "wh_sheet_new", w, a + 0.0035, b - 0.0035, 0.18, 1.10, 130 + k + 5 * s, [(a + 1.2, 0.5, 0.12, 0.006)])
            kick(p, w, a + 0.002, b - 0.002, 140 + k)
            for x in (a + 0.10, a + 0.7, a + 1.3, b - 0.10):
                for y in (0.225, 1.055):
                    dot(p, w @ at(x, y, 0), 0.0075)
            p.box("wh_strip", w @ at((a + b) / 2, 1.118, -0.004), (b - a, 0.032, 0.026), 0.004)
    return p


def desk():
    """What six people needed who took turns in one chair: a board to write on, on an arm that swings on the chair's own post, and on it a cup, a tin of lead seals and a
    grease pencil on its string; two hooks on the frame of the glass, and the coat of whoever was last; and the switch of the slate's lamp, with its pipe."""
    p = fit.Raw("HouseDesk")
    post = Vector((0, G, 5.9))
    # The arm. It is folded back beside the seat, where it was in nobody's way.
    p.lathe("wh_steel", at(0, G + 0.275, 5.9), [(0.037, 0), (0.052, 0.001), (0.054, 0.004), (0.054, 0.046), (0.052, 0.049), (0.037, 0.050)], 20)
    p.box("wh_steel", at(0.066, G + 0.300, 5.9), (0.034, 0.040, 0.020), 0.003)
    p.lathe("wh_bolt", at(0.070, G + 0.300, 5.910, 0, FACE), [(0.009, 0), (0.009, 0.007), (0, 0.008)], 6)
    p.pipe("wh_frame", [post + Vector(q) for q in ((-0.045, 0.300, 0.004), (-0.415, 0.300, 0.040), (-0.415, 0.664, 0.040))], 0.0135, 0.07, 12)
    p.lathe("wh_steel", at(-0.415, G + 0.640, 5.940), [(0.0135, 0), (0.022, 0.001), (0.022, 0.018), (0.070, 0.022), (0.070, 0.027), (0, 0.027)], 18)
    w = at(-0.425, G + 0.674, 5.955, 84)  # its x runs from the back of the chair to the front, near enough
    shell(p, "wh_desk", w @ at(0, 0, 0, 0, FACE), (0.43, 0.285, 0.014), 0.018, 0.003)
    for a, b, c, d in ((0, 0.1425, 0.43, 0.007), (0, -0.1425, 0.43, 0.007), (-0.2150, 0, 0.007, 0.285)):  # a lip, for whatever rolls
        p.box("wh_steel", w @ at(a, 0.006, -b), (c, 0.026, d), 0.002)
    top = 0.0072
    c = w @ at(0.150, top, 0.075, 40)  # the cup
    p.lathe("wh_cup", c, [(0, 0.001), (0.034, 0.0), (0.038, 0.006), (0.040, 0.082), (0.0385, 0.084), (0.037, 0.082), (0.035, 0.010), (0, 0.009)], 22)
    p.pipe("wh_cup", [c @ Vector(q) for q in ((0.038, 0.070, 0), (0.068, 0.066, 0), (0.066, 0.026, 0), (0.038, 0.020, 0))], 0.0048, 0.014, 8)
    c = w @ at(-0.135, top, 0.058)  # the seals
    p.lathe("wh_strip", c, [(0, 0.001), (0.062, 0.0), (0.064, 0.003), (0.064, 0.044), (0.062, 0.045), (0.060, 0.044), (0.060, 0.020), (0, 0.018)], 24)
    q = random.Random(4)
    for k in range(17):
        a, d = k * 2.4, 0.046 * math.sqrt((k + 0.4) / 17)
        p.lathe("gate_lead", c @ at(d * math.cos(a), 0.022 + 0.004 * (k % 3), d * math.sin(a), 0, q.uniform(-24, 24), q.uniform(-24, 24)), [(0, 0), (0.0095, 0), (0.010, 0.004), (0, 0.0048)], 9)
    a, b = w @ Vector((0.030, top + 0.006, -0.050)), w @ Vector((-0.112, top + 0.006, -0.078))  # the pencil, and its string to a screw at the back
    p.lathe("wh_kick", aim(a, b), [(0, 0), (0.0025, 0.004), (0.0055, 0.018), (0.0055, 0.140), (0, 0.141)], 7)
    way = [b, *[w @ Vector(v) for v in ((-0.150, top + 0.003, -0.080), (-0.178, top + 0.0025, -0.060), (-0.182, top + 0.0025, -0.020), (-0.160, top + 0.0025, -0.012), (-0.168, top + 0.0025, -0.040), (-0.196, top + 0.003, -0.070), (-0.206, top + 0.0145, -0.080), (-0.2145, 0.0215, -0.082), (-0.2205, 0.010, -0.082))]]
    p.pipe("wh_web", smoothed(way), 0.0017, 0.002, 6)
    head(p, w @ at(-0.2185, 0.008, 0.082 - 0.164, -90), 0.0045)
    for y, q in ((0.302, 0.004), (0.655, 0.040)):  # welded, the pipe to the ring and to its plate
        p.lathe("wh_weld", at(-0.056 if y < 0.5 else -0.415, G + y, 5.9 + q, 0, 0, 90 if y < 0.5 else 0), [(0.0135, -0.004), (0.0185, -0.001), (0.0185, 0.001), (0.0135, 0.004)], 14)
    # What he called the floor by: a box to speak into, on the same post and the same pipe.
    b = at(0.0, G + 0.985, Z - 0.0005, 180)
    shell(p, "wh_strip", b @ at(0, 0, 0.0275), (0.170, 0.235, 0.055), 0.012, 0.005)
    shell(p, "wh_back", b @ at(0, 0.036, 0.0565), (0.128, 0.120, 0.006), 0.010, 0.002)
    for k in range(7):
        p.box("shadow", b @ at(0, -0.012 + 0.016 * k, 0.0598), (0.100, 0.0070, 0.0008), 0)
    p.lathe("wh_kick", b @ at(-0.038, -0.076, 0.055, 0, FACE), [(0.019, 0), (0.019, 0.005), (0.015, 0.007)], 18)
    p.lathe("gate_grip", b @ at(-0.038, -0.076, 0.055, 0, FACE), [(0.0145, 0.004), (0.0145, 0.012), (0.011, 0.014), (0, 0.014)], 18)
    p.box("wh_label", b @ at(0.030, -0.076, 0.0556), (0.066, 0.026, 0.0008), 0)
    for x in (-0.072, 0.072):
        for y in (-0.105, 0.105):
            head(p, b @ at(x, y, 0.0545), 0.0050)
    # The hooks.
    h = at(3.5, G + 1.62, Z, 180)
    p.box("wh_strip", h @ at(0, 0, 0.005), (0.150, 0.050, 0.010), 0.003)
    for x in (-0.052, 0.052):
        head(p, h @ at(x * 0.30, 0, 0.010), 0.0055)
        p.pipe("wh_steel", [h @ Vector(v) for v in ((x, 0.012, 0.006), (x, -0.030, 0.034), (x, -0.028, 0.058), (x, -0.004, 0.066))], 0.0050, 0.018, 8)
    coat(p, h @ at(-0.052, -0.020, 0.050))
    # The wire to the slate's lamp: up through the sill, by a switch as high as whoever sat there could reach, up the frame and along it.
    f = at(0.022, 0, Z - 0.0025, 180)
    p.lathe("wh_pipe", at(0.022, G + 0.500, Z - 0.015), [(0.030, 0), (0.030, 0.004), (0.016, 0.007), (0.016, 0.022), (0.011, 0.024)], 14)
    p.tube("wh_pipe", (0.022, G + 0.50, Z - 0.015), (0.022, G + 1.245, Z - 0.015), 0.0095, 10)
    p.pipe("wh_pipe", [Vector(v) for v in ((0.022, G + 1.365, Z - 0.015), (0.022, 9.165, Z - 0.022), (1.030, 9.165, Z - 0.022))], 0.0095, 0.06, 10)
    shell(p, "wh_strip", f @ at(0, G + 1.305, 0.022), (0.074, 0.124, 0.044), 0.008, 0.004)
    p.lathe("wh_kick", f @ at(0, G + 1.305, 0.044, 0, FACE), [(0.016, 0), (0.016, 0.004), (0.010, 0.006), (0, 0.006)], 16)
    p.box("gate_grip", f @ at(0, G + 1.312, 0.058, 0, -32), (0.011, 0.030, 0.012), 0.003)
    for y in (0.80, 1.62, 2.55, 3.50):
        p.box("wh_steel", f @ at(0, G + y, 0.0135 if y > 1 else 0.0125), (0.050, 0.016, 0.022), 0.003)
    for x in (0.30, 0.75):
        p.box("wh_steel", at(x, 9.165, Z - 0.0200), (0.016, 0.044, 0.026), 0.003)
    shell(p, "wh_strip", at(1.075, 9.165, Z - 0.030, 180), (0.090, 0.070, 0.044), 0.008, 0.004)
    return p


def smoothed(way):
    """One line all the way, through all of them."""
    curve = []
    for k in range(len(way) - 1):
        a, b, c, d = way[max(0, k - 1)], way[k], way[k + 1], way[min(len(way) - 1, k + 2)]
        for t in (0.0, 0.25, 0.5, 0.75):
            curve.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [*curve, way[-1]]


def coat(p, w):
    """A quilted jacket hung up by the loop in its collar: everything in it runs down from there. w: the loop, z off the wall."""
    rows, n = [], 40
    for j, (y, wide, deep, fold) in enumerate(((-0.012, 0.050, 0.020, 0.0), (-0.030, 0.085, 0.034, 0.002), (-0.075, 0.120, 0.046, 0.005), (-0.115, 0.185, 0.050, 0.007), (-0.165, 0.215, 0.052, 0.009), (-0.28, 0.208, 0.054, 0.012),
                                               (-0.42, 0.205, 0.056, 0.015), (-0.56, 0.212, 0.058, 0.018), (-0.70, 0.218, 0.060, 0.020), (-0.775, 0.220, 0.060, 0.021), (-0.782, 0.205, 0.048, 0.018))):
        row = []
        for k in range(n):
            a = math.tau * k / n
            c, s = math.cos(a), math.sin(a)
            x, z = wide * math.copysign(abs(c) ** 0.85, c), deep * math.copysign(abs(s) ** 0.8, s)
            drape = fold * (math.sin(5.0 * a + 0.9 + y * 1.2) + 0.5 * math.sin(11.0 * a + 2.0 - y * 2.0))
            low = -0.020 * (0.5 + 0.5 * math.sin(3 * a + 1)) * (j > 6)
            row.append(w @ Vector((x * (1 + drape), y + low, max(-0.046, z + (drape if s > 0 else drape * 0.2)))))
        rows.append(row)
    skin(p, "wh_coat", rows, smooth=True)
    for s in (-1, 1):  # its sleeves, flat, each its own way
        arm = [(s * 0.150, -0.125, 0.020), (s * 0.215, -0.200, 0.026), (s * (0.238 + 0.008 * s), -0.34, 0.030), (s * 0.236, -0.48, 0.036 + 0.010 * s), (s * 0.224, -0.62, 0.042), (s * 0.222, -0.655, 0.042)]
        rows = []
        for i, q in enumerate(arm):
            d = (Vector(arm[min(i + 1, 5)]) - Vector(arm[max(i - 1, 0)])).normalized()
            u = d.cross(Vector((0, 0, 1))).normalized()
            v = u.cross(d)
            r_ = (0.050, 0.062, 0.058, 0.054, 0.050, 0.047)[i]
            rows.append([w @ (Vector(q) + u * math.cos(math.tau * k / 16) * r_ * (1 + 0.05 * math.sin(k * 2.2 + i * 1.9)) + v * math.sin(math.tau * k / 16) * r_ * 0.52 * (1 + 0.16 * math.sin(k * 1.7 + i * 2.6))) for k in range(16)])
        skin(p, "wh_coat", rows, smooth=True)
    for k in range(5):  # shut by nobody: one side of its front lies over the other, with its studs
        p.lathe("wh_steel", w @ at(0.020 + 0.004 * k, -0.17 - 0.125 * k, 0.0625 + 0.0035 * k, 0, FACE), [(0.0075, 0), (0.0070, 0.003), (0, 0.004)], 10)
    p.pipe("wh_web", smoothed([w @ Vector(v) for v in ((0.036, -0.095, 0.054), (0.032, -0.25, 0.066), (0.040, -0.45, 0.074), (0.046, -0.65, 0.078), (0.050, -0.785, 0.074))]), 0.0028, 0.01, 6)
    p.pipe("wh_web", [w @ Vector(v) for v in ((-0.020, -0.022, 0.004), (-0.010, 0.004, 0.006), (0.010, 0.004, 0.006), (0.020, -0.022, 0.004))], 0.0030, 0.008, 6)


# --- the roof ---------------------------------------------------------------------------------------------------------------

def rafter(p, w, x, y0, y1, down=0.20, mat="wh_frame"):
    p.box(mat, w @ at(x, (y0 + y1) / 2, down - 0.007), (0.15, y1 - y0, 0.014), 0.003)
    p.box(mat, w @ at(x, (y0 + y1) / 2, (down - 0.13) / 2 - 0.007), (0.012, y1 - y0, down + 0.116), 0)


def roof(name, where, long, kind):
    """Two metres of it: a rafter that hangs in, purlins from one to the next, and plate or a quilt between."""
    p = fit.Raw(name)
    backing(p, where, -1, 1, 0.0, long, "wh_back", -0.13, 0.7, kind + 21)
    rafter(p, where, -1, 0.0, long)
    ways = [0.0, *((0.215, 0.41, 0.63, 0.82) if long > 6 else (0.46,)), 1.0]
    for t in ways[1:-1]:
        y = long * t
        p.box("wh_frame", where @ at(0, y, 0.040), (1.98, 0.060, 0.010), 0.002)
        p.box("wh_frame", where @ at(0, y + 0.026, -0.045), (1.98, 0.008, 0.168), 0)
    for k in {0: (), 1: (1, 3), 2: (2,)}[kind] if long > 6 else ():  # what is left of the blankets
        a, b = long * ways[k], long * ways[k + 1]
        fit.quilt(p, where, 0.0, (a + b) / 2, 1.80, b - a - 0.12, 80 + kind * 9 + k, tie=0.60, fat=0.07, mat="wh_quilt_old" if kind == 2 else "wh_quilt", z=-0.105, deep=0.13, fine=3.0)
    return p


def sock():
    """The way air came in: a cloth pipe along the roof, hung from rings. Nothing has blown it up for a hundred years: between two rings it hangs flat, its top fallen in
    on its bottom. It came in over the door and went out over the window."""
    p = fit.Raw("HouseSock")
    x, n, k_, m = 2.0, 11, 6, 16
    zs = [-7.68 + 15.36 * k / (n * k_) for k in range(n * k_ + 1)]

    def middle(z):
        return Vector((x + 0.03 * math.sin(z * 1.3), roof_at(z) - 0.86, z))
    rings = []
    for i, z in enumerate(zs):
        t, bay = (i % k_) / k_, i // k_
        limp = math.sin(math.pi * t) ** 0.65
        down = (0.16 + 0.09 * ((bay * 7) % 5) / 4) * math.sin(math.pi * t) ** 0.9
        wide, up_, low = 0.200 + 0.075 * limp, 0.200 - 0.150 * limp, 0.200 - 0.125 * limp
        c = middle(z) + Vector((0, -down, 0))
        ring = []
        for a in [j * math.tau / m for j in range(m)]:
            s = math.sin(a)
            fold = 0.020 * limp * math.sin(a * 5 + z * 2.1 + bay)
            ring.append(c + Vector((wide * math.cos(a) + 0.4 * fold, (up_ if s > 0 else low) * s + fold * abs(s) - 0.050 * limp * (1 - math.cos(a) ** 2) * (s > 0), 0)))
        rings.append(ring)
    skin(p, "wh_quilt_old", rings, ends=False, smooth=True)
    for i in range(0, len(zs), k_):
        z = zs[i]
        c = middle(z)
        line = [c + Vector((0.206 * math.cos(a), 0.206 * math.sin(a), 0)) for a in [j * math.tau / 14 for j in range(15)]]
        p.pipe("wh_steel", line, 0.0085, 0.02, 6)
        p.box("wh_steel", at(c.x, c.y + 0.222, z), (0.050, 0.030, 0.024), 0.002)
        for s in (-1, 1):
            p.tube("wh_steel", c + Vector((s * 0.018, 0.225, 0)), Vector((c.x + s * 0.17, roof_at(z) - 0.02, z)), 0.0045, 6)
    # Where it comes out of the wall, over the door, and where it goes into the other, over the window.
    for s in (-1, 1):
        c = middle(7.68 * s)
        c.z = Z * s
        p.lathe("wh_frame", aim(c, c + Vector((0, 0, -s))), [(0.33, -0.12), (0.33, 0.004), (0.225, 0.012), (0.216, 0.030), (0.216, 0.330), (0.205, 0.332)], 26)
        p.lathe("wh_steel", aim(c, c + Vector((0, 0, -s))), [(0.2165, 0.275), (0.224, 0.277), (0.224, 0.306), (0.2165, 0.308)], 26)
    return p


def portals():
    """What the roof hangs on: two frames as deep as an arm is long, up one wall, across, and down the other. They start above the height of anybody's hoop."""
    p = fit.Raw("HousePortal")
    mat, foot, deep = "wh_girder", 6.05, 0.36
    for z in (-4.0, 0.0):
        top = roof_at(z) - 0.012
        side_ = [(X, foot, 0.0), (X, foot + 0.35, 0.05), (X, 8.6, 0.24), (X, top - 1.15, 0.36)]
        outer = [Vector((X + 0.004, y, z)) for _, y, _d in side_]
        inner = [Vector((X - d, y, z)) for _, y, d in side_]
        knee = [Vector((X - 0.36 - 0.10, top - 0.78, z)), Vector((X - 0.78, top - deep - 0.10, z)), Vector((X - 1.15, top - deep, z))]
        for s in (-1, 1):
            turn = lambda q, s=s: Vector((q.x * s, q.y, q.z))  # noqa: E731
            line = [turn(q) for q in [*inner, *knee, Vector((0, top - deep, z))]]
            back = [turn(q) for q in [*outer, Vector((X + 0.004, top - 0.78, z)), Vector((X + 0.004, top, z)), Vector((X - 1.15, top, z)), Vector((0, top, z))]]
            for a, b, c, d in zip(line, line[1:], back[1:], back):  # its web, in as many plates
                skin(p, mat, [[q + Vector((0, 0, o)) for q in (a, b, c, d)] for o in (-0.006, 0.006)])
            band(p, mat, line, (0, 0, 1), 0.150, 0.016)
            for q, r_ in ((line[3], back[3]), (line[6], back[6])):  # where the leg was made fast to the beam: two plates, back to back, and eight bolts
                way = (q - r_).normalized()
                nrm = Vector((0, 0, 1)).cross(way)
                w = frame_of((q + r_) / 2, way, nrm if nrm.y < 0 or abs(nrm.y) < 0.5 and nrm.x * s < 0 else -nrm)
                long = (q - r_).length
                p.box("wh_frame", w, (0.150, long, 0.034), 0.003)
                for a in (-0.050, 0.050):
                    for b in range(3):
                        head(p, w @ at(a, (b - 1) * (long / 2 - 0.05), 0.017), 0.013)
            for x in (2.0, 4.0):  # stiffeners, on both sides of the web
                for o in (-1, 1):
                    p.box(mat, at(s * x, top - deep / 2, z + o * 0.040), (0.010, deep - 0.02, 0.066), 0)
    return p


# --- the light ---------------------------------------------------------------------------------------------------------------

def lamps():
    """Twelve. Each was put where somebody had to see: over the pan, over the rack, at the door, in the pen, at the slate. The roof's own went first."""
    p = fit.Raw("HouseLamps")
    for x, z, lit in ((-3.0, -4.6, False), (3.0, -4.6, True), (-1.0, 1.0, False), (-1.0, 5.4, False)):
        top = roof_at(z) - 0.42
        hung_lamp(p, at(x, top, z, 90 if z > 5 else 0), 1.6, lit, "wh_frame", "wh_high")
        for s in (-0.55, 0.55):
            a, b = (0, s) if z > 5 else (s, 0)
            p.tube("wh_steel", (x + a, top, z + b), (x + a, roof_at(z + b) + 0.02, z + b), 0.008, 7)
    x, y, z = -2.3, 7.1, -2.7  # over the first pan, on two rods and a wire
    hung_lamp(p, at(x, y, z), 1.6, True, "wh_frame", "wh_pan_lamp")
    for s in (-0.58, 0.58):
        p.tube("wh_steel", (x + s, y, z), (x + s, roof_at(z) + 0.02, z), 0.010, 8)
        p.lathe("wh_steel", at(x + s, roof_at(z) - 0.215, z), [(0.045, 0), (0.045, 0.012), (0.012, 0.030)], 12)
    p.pipe("cable", [(x + 0.2, y + 0.02, z), (x + 0.24, y + 0.35, z + 0.02), (x + 0.56, y + 0.7, z + 0.012), (x + 0.592, roof_at(z), z + 0.012)], 0.007, 0.12, 7)
    for w, glass in ((at(X, 6.12, -3.9, -90), "wh_rack_lamp"), (at(0, 6.12, -Z), "wh_door_lamp"), (at(1.2, 9.10, Z - 0.02, 180), "wh_slate_lamp")):  # on a bracket off the wall
        hung_lamp(p, w @ at(0, 0, 0.20), 1.2, True, "wh_frame", glass)
        for s in (-0.40, 0.40):
            p.box("wh_frame", w @ at(s, 0.012, 0.105), (0.036, 0.012, 0.210), 0.002)
            p.box("wh_frame", w @ at(s, -0.045, 0.006), (0.070, 0.150, 0.012), 0.002)
            skin(p, "wh_frame", [[w @ Vector((s + d, v, u)) for u, v in ((0.012, 0.006), (0.150, 0.006), (0.012, -0.105))] for d in (-0.004, 0.004)])
            head(p, w @ at(s, -0.090, 0.012), 0.008)
        p.pipe("cable", [w @ Vector(q) for q in ((0.1, 0.0, 0.17), (0.1, 0.07, 0.12), (0.12, 0.05, 0.02), (0.12, 0.05, -0.12 if w.translation.z < 7 else 0.012))], 0.007, 0.04, 7)
    # And one that somebody carried up to where the blankets were being taken down, hooked over a bar between two frames, and turned to the roof to see their knots by. It was left.
    w = at(-X, 0, 0, 90)
    p.box("wh_strip", w @ at(2.965, 7.52, 0.006), (2.03, 0.060, 0.012), 0.003)
    for x in (2.0, 3.945):
        head(p, w @ at(x, 7.52, 0.012), 0.010)
    hung_lamp(p, w @ at(2.92, 7.560, 0.330, 0, 0, 180), 1.6, True, "wh_ochre", "wh_roof_lamp")
    for x in (2.40, 3.44):
        p.pipe("wh_steel", [w @ Vector((x, y, z)) for y, z in ((7.500, -0.006), (7.500, 0.022), (7.553, 0.030), (7.553, 0.395), (7.610, 0.395))], 0.0085, 0.014, 8)
    p.pipe("cable", smoothed([w @ Vector(q) for q in ((2.13, 7.600, 0.330), (2.05, 7.590, 0.320), (1.985, 7.45, 0.20), (1.965, 7.10, 0.055), (1.960, 6.6, 0.020), (1.960, 5.4, 0.018), (1.962, 4.52, 0.024), (1.958, 4.40, 0.030),
                                                       (1.955, 3.2, 0.050), (1.945, 2.74, 0.075), (1.932, 2.60, 0.078), (1.925, 2.50, 0.020), (1.925, 2.435, -0.055), (1.925, 2.370, -0.070))]), 0.0085, 0.05, 7)
    shell(p, "wh_strip", w @ at(1.925, 2.300, -0.0425), (0.078, 0.130, 0.055), 0.008, 0.004)  # to a box on the frame, where that wall stands open
    p.lathe("wh_kick", w @ at(1.925, 2.365, -0.070), [(0.015, 0), (0.015, 0.010), (0.0105, 0.016)], 12)
    for y in (-0.050, 0.050):
        head(p, w @ at(1.925, 2.300 + y, -0.0155), 0.0050)
    for y in (6.85, 5.95, 5.05):
        p.box("wh_steel", w @ at(1.960, y, 0.0125), (0.046, 0.015, 0.027), 0.003)
    for x, lit in ((-4.4, True), (0.0, False), (4.0, True)):
        hung_lamp(p, at(x, PEN - 0.035, 5.0, 90), 1.6, lit, "wh_frame", "gate_low")
    return p


def more():
    return [front(), pen_top(), bars(), gate(), left_behind(), dado(), desk(), roof("HouseRoof", ROOF, SLOPE, 0), roof("HouseRoofB", ROOF, SLOPE, 1), roof("HouseRoofC", ROOF, SLOPE, 2),
            roof("HouseCrown", CROWN, Z - LEVEL, 0), roof("HouseCrownB", CROWN, Z - LEVEL, 1), sock(), portals(), lamps()]


__all__ = ["CROWN", "ROOF", "SLOPE", "frame_of", "more", "roof_at", "up"]
