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
from weigh_walls import backing, band, dot, head, kick, panel  # noqa: E402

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
            head(p, c @ at(a, -0.63 + 0.21 * b, 0.019), 0.013)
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
    shell(p, "wh_frame", c, (2.16, 0.36, 0.008), 0.015, 0.002)
    for x in (-1.0, 0.0, 1.0):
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
        p.box("wh_girder", w @ at(x, 3.0, -0.0085), (0.14, 5.98, 0.015), 0.003)
        p.box("wh_girder", w @ at(x, 3.0, -deep / 2 - 0.008), (0.012, 5.98, deep - 0.018), 0)
        for y in (0.12, 5.86):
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
                    p.lathe("wh_weld", at(x, y + s * 0.0070, BARS, 0, 0 if s > 0 else 180), [(r + 0.0085, 0), (r + 0.004, 0.006), (r - 0.001, 0.010)], 9)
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
            p.lathe("wh_weld", at(x, 1.02 + s * 0.007, z, 0, 0 if s > 0 else 180), [(0.0245, 0), (0.0205, 0.005), (0.0155, 0.009)], 8)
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
    """A shelf as deep as a forearm under the glass, between the chair and the slate: a cup, a tin of lead seals, a pencil on its string, the cloth for the slate."""
    p = fit.Raw("HouseDesk")
    w = at(0.12, G + 0.76, Z, 180)  # its x is the house's the other way about
    p.box("wh_sheet_low", w @ at(0, 0, 0.150), (1.62, 0.022, 0.290), 0.004)
    p.box("wh_steel", w @ at(0, 0.006, 0.297), (1.62, 0.036, 0.006), 0.002)
    for x in (-0.62, 0.62):
        skin(p, "wh_frame", [[w @ Vector((x + s * 0.005, y, z)) for y, z in ((-0.012, 0.012), (-0.012, 0.260), (-0.030, 0.260), (-0.215, 0.020), (-0.215, 0.012))] for s in (-1, 1)])
        p.box("wh_frame", w @ at(x, -0.115, 0.010), (0.060, 0.230, 0.010), 0.002)
        for y in (-0.19, -0.06):
            head(p, w @ at(x, y, 0.015), 0.007)
    top = 0.011
    c = w @ at(-0.36, top, 0.150)  # the cup
    p.lathe("gate_reed", c, [(0, 0.001), (0.034, 0.0), (0.038, 0.006), (0.040, 0.082), (0.0385, 0.084), (0.037, 0.082), (0.035, 0.010), (0, 0.009)], 22)
    p.pipe("gate_reed", [c @ Vector(q) for q in ((0.038, 0.070, 0), (0.068, 0.066, 0), (0.066, 0.026, 0), (0.038, 0.020, 0))], 0.0048, 0.014, 8)
    c = w @ at(0.42, top, 0.135)  # the seals
    p.lathe("wh_strip", c, [(0, 0.001), (0.062, 0.0), (0.064, 0.003), (0.064, 0.044), (0.062, 0.045), (0.060, 0.044), (0.060, 0.020), (0, 0.018)], 24)
    q = random.Random(4)
    for k in range(17):
        a, d = k * 2.4, 0.046 * math.sqrt((k + 0.4) / 17)
        p.lathe("gate_lead", c @ at(d * math.cos(a), 0.022 + 0.004 * (k % 3), d * math.sin(a), 0, q.uniform(-24, 24), q.uniform(-24, 24)), [(0, 0), (0.0095, 0), (0.010, 0.004), (0, 0.0048)], 9)
    a, b = w @ Vector((0.06, top + 0.006, 0.215)), w @ Vector((0.20, top + 0.006, 0.170))  # the pencil
    p.lathe("wh_kick", aim(a, b), [(0, 0), (0.0025, 0.004), (0.0055, 0.018), (0.0055, 0.140), (0, 0.141)], 7)
    p.pipe("wh_web", [b, w @ Vector((0.27, top + 0.003, 0.190)), w @ Vector((0.30, top + 0.002, 0.255)), w @ Vector((0.335, top + 0.004, 0.304)), w @ Vector((0.34, -0.06, 0.306)), w @ Vector((0.30, -0.125, 0.300)), w @ Vector((0.27, -0.06, 0.299)), w @ Vector((0.27, 0.0, 0.302))], 0.0016, 0.012, 5)
    rows = []  # the cloth, folded in three and never square
    for i in range(13):
        u = i / 12
        ring = []
        for j in range(16):
            t = j / 16 * math.tau
            x, y = 0.064 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), 0.011 + 0.010 * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))
            ring.append(w @ at(-0.62, top, 0.150, 11) @ Vector((x * (1 + 0.05 * math.sin(u * 7)), y * (1 + 0.25 * math.sin(u * 5 + x * 60)), (u - 0.5) * 0.17)))
        rows.append(ring)
    skin(p, "wh_quilt_pale", rows, smooth=True)
    return p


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
        gone = ("tr", 0.8) if kind == 2 else None
        fit.quilt(p, where, 0.0, (a + b) / 2, 1.80, b - a - 0.12, 80 + kind * 9 + k, tie=0.80, fat=0.05, mat="wh_quilt_old" if kind == 2 else "wh_quilt", z=-0.105, deep=0.13, fine=3.6, fallen=gone, lining="foil")
    return p


def sock():
    """The way air came in: a cloth pipe along the roof, on rings. Nothing has blown it up for a hundred years."""
    p = fit.Raw("HouseSock")
    x, n, k_ = 2.0, 15, 5
    zs = [-7.72 + 14.6 * k / (n * k_) for k in range(n * k_ + 1)]
    rings, m = [], 14
    for i, z in enumerate(zs):
        t = (i % k_) / k_
        limp = math.sin(math.pi * t) ** 0.8
        wide, high = 0.20 + 0.085 * limp, 0.20 - 0.115 * limp
        c = Vector((x + 0.02 * math.sin(z * 1.3), roof_at(z) - 0.86 - 0.17 * limp, z))
        rings.append([c + Vector((wide * math.cos(a) + 0.012 * math.sin(a * 3 + z), high * math.sin(a) * (1.0 if math.sin(a) < 0 else 0.75) + 0.10 * limp * math.cos(a) ** 2, 0)) for a in [j * math.tau / m for j in range(m)]])
    skin(p, "wh_quilt_old", rings, smooth=True)
    for i in range(0, len(zs), k_):
        z = zs[i]
        c = Vector((x + 0.02 * math.sin(z * 1.3), roof_at(z) - 0.86, z))
        line = [c + Vector((0.206 * math.cos(a), 0.206 * math.sin(a), 0)) for a in [j * math.tau / 14 for j in range(15)]]
        p.pipe("wh_steel", line, 0.007, 0.02, 6)
        for s in (-1, 1):
            p.tube("wh_steel", c + Vector((s * 0.146, 0.146, 0)), Vector((c.x + s * 0.146, roof_at(z) - 0.02, z)), 0.0035, 5)
    # Where it comes out of the wall, over the door.
    c = Vector((x + 0.02 * math.sin(-7.72 * 1.3), roof_at(-7.72) - 0.86, -Z))
    p.lathe("wh_frame", aim(c, c + Vector((0, 0, 1))), [(0.33, -0.12), (0.33, 0.004), (0.225, 0.012), (0.216, 0.030), (0.216, 0.290), (0.205, 0.292)], 26)
    p.lathe("wh_steel", aim(c, c + Vector((0, 0, 1))), [(0.2165, 0.235), (0.222, 0.237), (0.222, 0.262), (0.2165, 0.264)], 26)
    return p


# --- the light ---------------------------------------------------------------------------------------------------------------

def lamps():
    """Eleven. Each was put where somebody had to see: over the pan, over the rack, at the door, in the pen, at the slate. The roof's own went first."""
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
        p.pipe("cable", [w @ Vector(q) for q in ((0.1, 0.0, 0.17), (0.1, 0.07, 0.12), (0.12, 0.05, 0.02), (0.12, 0.05, -0.12))], 0.007, 0.04, 7)
    for x, lit in ((-4.4, True), (0.0, False), (4.0, True)):
        hung_lamp(p, at(x, PEN - 0.035, 5.0, 90), 1.6, lit, "wh_frame", "gate_low")
    return p


def more():
    return [front(), pen_top(), bars(), gate(), left_behind(), dado(), desk(), roof("HouseRoof", ROOF, SLOPE, 0), roof("HouseRoofB", ROOF, SLOPE, 1), roof("HouseRoofC", ROOF, SLOPE, 2),
            roof("HouseCrown", CROWN, Z - LEVEL, 0), roof("HouseCrownB", CROWN, Z - LEVEL, 1), sock(), lamps()]


__all__ = ["CROWN", "ROOF", "SLOPE", "frame_of", "more", "roof_at", "up"]
