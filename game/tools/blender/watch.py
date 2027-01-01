"""The mill operator's cabin, inside: where somebody sat for nine days. docs/superpowers/specs/2027-01-01-the-watch.md has who, and why.

    blender --background --python tools/blender/watch.py -- watch.blend

Its walls, windows, floor and doors are still mill_hall.py's `cabin`. Everything else in it is here, in that piece's own space: x along the glass,
0 in the middle of the room, y up from the walk's deck, z from the ship's side to the glass. Who sits at the desk looks along z, so their left is +x.
FIXED: the floor is at 0.17 and the ceiling at 2.69, the ship's side is at 0.10 and the glass wall at 3.25, its sill at 1.11. A lane from door
to door, z 0.27 to 1.66, has to stay open but for the lockers, that stood in it before. What is solid of this is in mill/mill_solid.gd.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from coats import eased, finer  # noqa: E402
from fit import Raw, loom, mark, nut  # noqa: E402
from landing import finish, marks_of, round_about  # noqa: E402
from parts import FACE, bezel, curve, gland, loft, moved, pierced, pod, rounded, skin, up  # noqa: E402
from quarters import anodised, catch, cushion, folded, hook, leaf_door, louvre, padded, panel, stile, strake  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "desk": (4096, ["WatchDesk"]),
    "wall": (4096, ["WatchWall"]),
    "seat": (4096, ["WatchSeat", "WatchBook", "WatchLeafOver", "WatchLeafBack", "WatchLamp"]),
    "panes": (1024, ["WatchPanes", "WatchDoorPane"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
CABIN = at(18.4, 8.0, 38.0, -90)
LOW, TOP, BACK, FRONT, WIDE = 0.17, 2.69, 0.10, 3.25, 2.85
PUT, UNPUT = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
# The book lies on its rest before whoever has the chair: x to their right, y up the page, z out of it. mill/mill_cabin.gd has the same.
BOOK = at(0.24, 0.998, 2.742, 184, -75)
PAGE = (0.246, 0.360)
DOOR_PANE = (0.72, 1.58)  # its middle, from the foot of the hinge: along, and up
SEAT = at(1.16, LOW, 1.98, -38)


def sweep(p, mat, line, x0, x1):
    """One section, (z, y), drawn out along x."""
    skin(p, mat, [[Vector((x, y, z)) for z, y in line] for x in (x0, x1)])


def paper(p, w, name, high, curl=0.0, lift=0.0, turn=0.0, seed=0, back="paper"):
    """A sheet out of the marks, drawn as the thing it is: thin, a little cockled, its foot come away from the wall by `curl`."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, n, push = high * shape, 9, Vector((seed * 1.7, 0, 0))
    c = w @ at(0, 0, lift, 0, 0, turn)

    def spot(i, j, off):
        u, v = i / n - 0.5, j / n - 0.5
        away = curl * ((0.5 - v) ** 2.6 * (0.75 + 0.5 * abs(u + 0.15))) + 0.0022 * (0.5 + noise.noise(Vector((u * 2.4, v * 2.4, 0)) + push)) * min(1, (0.5 - v) * 6)
        return c @ Vector((u * wide, v * high, away + off))
    front = [[p.bm.verts.new(spot(i, j, 0.0006)) for i in range(n + 1)] for j in range(n + 1)]
    rear = [[p.bm.verts.new(spot(i, j, 0.0)) for i in range(n + 1)] for j in range(n + 1)]
    out = w.to_3x3() @ Vector((0, 0, 1))
    for j in range(n):
        for i in range(n):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([front[b][a] for a, b in q])
            f.material_index, f.smooth = p._slot("mark"), True
            p.lay(f, [(a * 0.004, b * 0.004) for a, b in q])
            p.inward.append((f, f.calc_center_median() + out))
            for l, (a, b) in zip(f.loops, q):
                l[p.marked].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / n)
            f = p.bm.faces.new([rear[b][a] for a, b in q])
            f.material_index, f.smooth = p._slot(back), True
            p.inward.append((f, f.calc_center_median() + out))
    return c, wide


def leaf(p, w, s, name, rise, thick=None):
    """One side of an open book: out from the spine, which is at 0, to `s`. It comes up out of the fold, lies over, and its far corner is thumbed.
    `rise`: how high it lies there. `thick`: the block of leaves under it."""
    u0, v0, u1, v1, _ = fit.MARKS[name]
    W, H = PAGE
    n, m, push = 14, 8, Vector((rise * 300, s, 0))

    def spot(i, j, off=0.0):
        u, v = i / n, j / m
        up_ = rise * (1 - math.exp(-u * W / 0.011)) + 0.0055 * math.sin(math.pi * min(1, u * 1.15)) + 0.0012 * noise.noise(Vector((u * 3, v * 3, 0)) + push)
        thumb = max(0.0, u - 0.80) / 0.20 * max(0.0, 0.25 - v) / 0.25
        return w @ Vector((s * u * W, (v - 0.5) * H, up_ + 0.010 * thumb + off))
    top = [[p.bm.verts.new(spot(i, j)) for i in range(n + 1)] for j in range(m + 1)]
    under = [[p.bm.verts.new(spot(i, j, -0.0006)) for i in range(n + 1)] for j in range(m + 1)]
    out = w.to_3x3() @ Vector((0, 0, 1))
    for j in range(m):
        for i in range(n):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([top[b][a] for a, b in q])
            f.material_index, f.smooth = p._slot("mark"), True
            p.lay(f, [(a * 0.004, b * 0.004) for a, b in q])
            p.inward.append((f, f.calc_center_median() + out))
            for l, (a, b) in zip(f.loops, q):
                a = a if s > 0 else n - a
                l[p.marked].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / m)
            if thick is None:
                f = p.bm.faces.new([under[b][a] for a, b in q])
                f.material_index, f.smooth = p._slot("paper"), True
                p.inward.append((f, f.calc_center_median() - out))
    if thick is not None:  # the edges of the leaves under it: a stack, no leaf of it quite even with the next
        q = random.Random(round(rise * 1e4))
        k = max(3, round(rise / 0.0026))
        for layer in range(k):
            a, b = rise * layer / k + thick, rise * (layer + 0.86) / k + thick
            in_, short = q.uniform(0.0008, 0.0034), q.uniform(0.0005, 0.0026)
            out_ = 0.003 - 0.011 * math.log(max(0.02, 1 - (b - thick) / rise))  # and each starts where the curve has come up over it
            p.box("paper", w @ at(s * (out_ + W - in_) / 2, 0, (a + b) / 2), (W - in_ - out_, H - short * 2, b - a), 0)


def grip(p, c, long, mat="tag_red", r=0.011):
    """What fingers take hold of: fuller in the middle, its ends rounded over."""
    p.lathe(mat, c, [(0, -long / 2), (r * 0.62, -long / 2 + 0.001), (r * 0.9, -long / 2 + 0.006), (r * 1.02, -long * 0.2), (r * 1.06, 0), (r * 1.02, long * 0.2), (r * 0.9, long / 2 - 0.006), (r * 0.62, long / 2 - 0.001), (0, long / 2)], 18)


# --- the desk ----------------------------------------------------------------------------------------------------

LIP, FLAT, RISE, SILL = 2.560, 2.905, (3.215, 1.083), 1.083  # where its edge is, where it stops being flat, and where its back goes up to
TILT = math.degrees(math.atan2(RISE[1] - 0.935, RISE[0] - FLAT))


def slope(x, t, lift=0.0, yaw=180.0):
    """A place on the part of it that leans up to the glass, `t` of the way up: x to the sitter's right, y up it, z out of it."""
    a = math.radians(TILT)
    return at(x, 0.935 + (RISE[1] - 0.935) * t + lift * math.cos(a), FLAT + (RISE[0] - FLAT) * t - lift * math.sin(a), yaw, -90 + TILT)


def readout(p, x, wide, high, label):
    """A dark plate sunk in the slope, with a hood of its own so that the hall's lamps do not lie on it."""
    c = slope(x, 0.50)
    bezel(p, "crew_slate", c, (wide + 0.060, high + 0.050, 0.030), (wide, high, 0.014), 0.018, 0.010, n=5)
    p.slab("screen_dead", c @ at(0, 0, 0.004), rounded(wide + 0.004, high + 0.004, 0.014, 4), 0.006, 0)
    pod(p, "crew_slate", c @ at(0, high / 2 + 0.026, 0.006), (wide + 0.060, 0.026, 0.034), 0.010, 0.008, n=3, turns=3)
    mark(p, c @ at(-wide / 2 + 0.036, -high / 2 - 0.0125, 0.019), label, 0.0125, laid=False)
    for s in (-1, 1):
        for t in (-1, 1):
            p.lathe("steel", c @ at(s * (wide / 2 + 0.016), t * (high / 2 - 0.012), 0.0172, 0, FACE), [(0.0052, 0.0), (0.0044, 0.0018), (0, 0.0010)], 8)


def slides(p, x, far):
    """Three things one may ask for more or less of, each a slot and a red grip: how far up each of them stands is `far`."""
    c = slope(x, 0.48)
    wide, high = 0.400, 0.262
    holes = [moved(rounded(0.014, 0.176, 0.0068, 4), (k - 1) * 0.118, 0.020) for k in range(3)]
    pierced(p, "crew_slate", c @ at(0, 0, 0.006), rounded(wide, high, 0.022, 4), holes, 0.008, 0.0025, "crew_slate")
    for k, (t, name) in enumerate(zip(far, ("turns", "feed", "load"))):
        a = (k - 1) * 0.118
        p.box("shadow", c @ at(a, 0.020, 0.0012), (0.020, 0.182, 0.0012), 0)
        for j in range(9):  # a fine scale cut beside it, and nothing written on it: one asked for more, or for less
            p.box("alu", c @ at(a + 0.021, 0.020 + (j - 4) * 0.020, 0.0104), (0.012 if j % 4 == 0 else 0.007, 0.0012, 0.0006), 0)
        y = 0.020 + (t - 0.5) * 0.160
        loft(p, "alu", c @ at(a, y, 0), [(0.011, 0.030, 0.004, 0.002), (0.011, 0.026, 0.004, 0.030)], n=3)
        loft(p, "tag_red", c @ at(a, y, 0.022), [(0.040, 0.014, 0.006, 0.0), (0.050, 0.020, 0.009, 0.004), (0.052, 0.018, 0.0085, 0.013), (0.044, 0.010, 0.0045, 0.0185)], n=4)
        mark(p, c @ at(a, -0.103, 0.010), name, 0.0150)
    for a in (-1, 1):
        for b in (-1, 1):
            p.lathe("steel", c @ at(a * (wide / 2 - 0.016), b * (high / 2 - 0.016), 0.010, 0, FACE), [(0.0050, 0.0), (0.0042, 0.0016), (0, 0.0009)], 8)


def stop_bar(p, x):
    """The one that asks it to stop: a bar on two arms, hinged in cheeks, to be pulled down over toward one. It is down."""
    c = slope(x, 0.48)
    bezel(p, "crew_slate", c, (0.300, 0.262, 0.022), (0.236, 0.190, 0.014), 0.016, 0.007, n=4)
    p.box("shadow", c @ at(0, 0, 0.0012), (0.240, 0.194, 0.0012), 0)
    for s in (-1, 1):
        loft(p, "alu", c @ at(s * 0.098, 0.066, 0.002), [(0.016, 0.046, 0.006, 0.0), (0.016, 0.040, 0.008, 0.030)], n=3)
        p.lathe("steel", c @ at(s * 0.098, 0.066, 0.022, 0, 0, 90), [(0, -0.0115), (0.0052, -0.0112), (0.0052, 0.0112), (0, 0.0115)], 10)
        p.tube("alu", c @ Vector((s * 0.086, 0.066, 0.022)), c @ Vector((s * 0.086, -0.058, 0.040)), 0.0062, 10)
    grip(p, c @ at(0, -0.058, 0.042, 0, 0, 90), 0.214, r=0.0135)
    mark(p, c @ at(0, 0.112, 0.016), "stop", 0.0165)
    # What somebody tied to it: thread twice round, and a tag that lies where it fell.
    for k in range(3):
        p.lathe("lagging", c @ at(0.052 + k * 0.0021, -0.058, 0.042, 0, 0, 90), [(0.0146, -0.0011), (0.0158, 0.0), (0.0146, 0.0011)], 14)
    t = at(x - 0.034, 0.9435, FLAT - 0.052, 180 + 17, -90)
    p.pipe("lagging", curve([c @ Vector((0.054, -0.070, 0.048)), c @ Vector((0.050, -0.100, 0.040)), t @ Vector((0.058, 0.026, 0.004)), t @ Vector((0.052, 0.006, 0.0014))], 0.012), 0.0010, 0, 5)
    paper(p, t, "tag_day", 0.034, 0.004, 0.0012, seed=5)


def slot(p, x):
    """Where the ship's answers come out, a line at a time. The last of them was never torn off."""
    c = slope(x, 0.52)
    loft(p, "crew_slate", c, [(0.300, 0.140, 0.020, 0.0), (0.300, 0.140, 0.020, 0.020), (0.276, 0.116, 0.014, 0.030)], n=4)
    p.box("shadow", c @ at(0, 0.004, 0.0302), (0.226, 0.0060, 0.0010), 0)
    p.box("steel", c @ at(0, -0.0035, 0.0330), (0.232, 0.0070, 0.0050), 0.001, "steel")
    for k in range(27):  # the bar it is torn against
        p.box("steel", c @ at(-0.108 + k * 0.0083, -0.0068, 0.0345, 0, 0, 45), (0.0036, 0.0036, 0.0022), 0)
    u0, v0, u1, v1, shape = fit.MARKS["slip"]
    wide, n, rows = 0.204, 14, []
    high = wide / shape
    for k in range(n + 1):  # it stands up out of there and falls over by its own weight
        a = math.radians(6 + 96 * (k / n) ** 1.2)
        rows.append((math.sin(a), math.cos(a)))
    y, z, line = 0.0046, 0.0302, [(0.0046, 0.0302)]
    for s_, c_ in rows[:-1]:
        y, z = y - s_ * 0.0072, z + c_ * 0.0072
        line.append((y, z))
    far = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
    q = random.Random(3)
    vs = [[p.bm.verts.new(c @ Vector((s * wide / 2 + 0.006 * k / n, a, b + 0.0016 * s * (k / n) ** 2))) for s in (-1, -0.33, 0.33, 1)] for k, (a, b) in enumerate(line)]
    gone = 0.0
    for k in range(n):
        step = math.dist(line[k], line[k + 1])
        lo, hi = gone, gone + step
        gone = hi
        for i in range(3):
            f = p.bm.faces.new((vs[k][i], vs[k][i + 1], vs[k + 1][i + 1], vs[k + 1][i]))
            written = far - high <= lo + 1e-6 or k >= n - 5
            f.smooth, f.material_index = True, p._slot("paper")
            p.inward.append((f, f.calc_center_median() + c.to_3x3() @ Vector((0, 0.4, 1))))
    # The words are on the part that hangs over, and are read by whoever sits.
    i0 = n - 5
    top, foot = line[i0], line[n]
    for i in range(3):
        for k in range(i0, n):
            a, b = (i, k), (i + 1, k + 1)
            f = p.bm.faces.new([p.bm.verts.new(vs[q_][p_].co + c.to_3x3() @ Vector((0, 0.0004, 0.0007))) for p_, q_ in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))])
            f.smooth, f.material_index = True, p._slot("mark")
            p.lay(f, [(0, 0), (0.004, 0), (0.004, 0.004), (0, 0.004)])
            p.inward.append((f, f.calc_center_median() + c.to_3x3() @ Vector((0, 0.4, 1))))
            for l, (p_, q_) in zip(f.loops, ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))):
                l[p.marked].uv = (u0 + (u1 - u0) * p_ / 3, v1 - (v1 - v0) * (q_ - i0) / (n - i0))


def desk():
    """Cast in with the wall it grows from: a flat to work on, a slope under the glass with what the mill says and what one may ask of it, an edge that is
    padded because people leant on it, and under it two cupboards and room for knees."""
    p = Raw("WatchDesk")
    r, x0, x1 = random.Random(8), -2.62, 2.62
    # The body of it: three castings bolted end to end, a finger's width of rubber between.
    body = [(LIP + 0.030, 0.900), (LIP + 0.012, 0.908), (LIP + 0.012, 0.930), (LIP + 0.020, 0.935), (FLAT - 0.030, 0.935), (FLAT - 0.008, 0.9385), (FLAT + 0.012, 0.9465), (RISE[0] - 0.012, RISE[1] - 0.004), (RISE[0] + 0.004, RISE[1]), (FRONT + 0.004, RISE[1]),
            (FRONT + 0.004, 0.690), (3.150, 0.700), (3.020, 0.800), (2.860, 0.868), (LIP + 0.060, 0.880)]
    cuts = (x0, -0.262, 1.462, x1)
    for a, b in zip(cuts, cuts[1:]):
        sweep(p, "crew_grey", body, a + (0.004 if a > x0 else 0), b - (0.004 if b < x1 else 0))
    for x in cuts[1:-1]:
        sweep(p, "rubber", [(z + (0.003 if z < 3 else 0), y - 0.003 if y > 0.9 else y + 0.003) for z, y in body], x - 0.0045, x + 0.0045)
    # Its edge: leather over wadding, gone flat where elbows were, a seam every so often, clipped under.
    stops = (x0 + 0.012, -1.300, -0.262, 0.740, 1.462, x1 - 0.012)
    for a, b in zip(stops, stops[1:]):
        rows, n = [], max(10, round((b - a) / 0.055))
        for k in range(n + 1):
            x, rim = a + 0.003 + (b - a - 0.006) * k / n, min(1.0, 0.72 + 0.28 * min(k, n - k) / 1.2)
            sat = 0.0075 * (math.exp(-((x - 0.46) / 0.085) ** 2) + math.exp(-((x + 0.04) / 0.080) ** 2)) + 0.0014 * noise.noise(Vector((x * 9, 0, 3)))
            rows.append([Vector((x, 0.9165 + math.sin(t) * 0.0225 * rim - (sat if math.sin(t) > 0 else 0) * max(0, math.sin(t)), LIP + 0.016 - math.cos(t) * 0.030 * rim)) for t in [math.tau * j / 18 for j in range(18)]])
        skin(p, "crew_pad", rows)
    for x in stops[1:-1]:
        p.box("strap", at(x, 0.9165, LIP + 0.004), (0.005, 0.036, 0.040), 0)
    p.box("alu", at(0, 0.893, LIP + 0.032), (x1 - x0 - 0.04, 0.010, 0.030), 0.002, "alu")
    for x in (x0, x1):  # an end cap to the casting
        s = 1 if x > 0 else -1
        skin(p, "crew_slate", [[Vector((x + s * d, y + (0 if y > 0.9 else 0), z)) for z, y in body] for d in (0.0, 0.012)])
    # What is set in the slope, from the sitter's right to their left.
    readout(p, -1.560, 0.560, 0.240, "m1")
    readout(p, -0.860, 0.560, 0.240, "m2")
    slides(p, 0.960, (0.74, 0.62, 0.31))
    stop_bar(p, 1.700)
    mark(p, slope(2.120, 0.52, 0.001), "asks", 0.090, 0, 0.0015)
    slot(p, -0.312 + 0.0)
    # The rest the log lies on, and the lip that keeps it there.
    c = BOOK @ at(0, 0, -0.006)
    loft(p, "crew_slate", c @ at(0, 0, -0.016), [(0.540, 0.392, 0.020, 0.0), (0.540, 0.392, 0.020, 0.012), (0.532, 0.384, 0.016, 0.015)], n=4)
    for s in (-1, 1):
        loft(p, "crew_slate", c @ at(s * 0.205, 0.10, -0.016, 0, 180), [(0.050, 0.120, 0.014, 0.0), (0.070, 0.140, 0.018, 0.060)], n=3)
    p.box("alu", c @ at(0, -0.1925, 0.008), (0.500, 0.007, 0.022), 0.0025, "alu")
    # A pencil, its end chewed, in the lip; on a thread, because they float off when she turns.
    q = c @ at(0.118, -0.2015, 0.012, 0, 0, 90 - 2)
    p.lathe("crew_ochre", q, [(0.0010, -0.088), (0.0038, -0.074), (0.0038, 0.060), (0.0036, 0.066), (0.0039, 0.072), (0.0032, 0.078), (0, 0.079)], 6)
    p.pipe("lagging", curve([q @ Vector((0, 0.066, 0.004)), q @ Vector((0.016, 0.10, 0.002)), at(0.52, 0.938, 2.68) @ Vector((0, 0, 0)), at(0.60, 0.9375, 2.80) @ Vector((0, 0, 0)), at(0.545, 0.9375, 2.868) @ Vector((0, 0, 0)), at(0.548, 0.960, 2.925) @ Vector((0, 0, 0))], 0.012), 0.0011, 0, 5)
    # A flask, its lid off and beside it: there are no cups here, they are all on their hooks.
    f = at(-0.520, 0.935, 2.705)
    p.lathe("steel", f, [(0, 0), (0.034, 0), (0.037, 0.003), (0.037, 0.012), (0.0355, 0.015), (0.0355, 0.168), (0.033, 0.180), (0.025, 0.190), (0.025, 0.206), (0.022, 0.208), (0.021, 0.200), (0, 0.200)], 28)
    p.lathe("crew_moss", f, [(0.0357, 0.032), (0.0368, 0.034), (0.0368, 0.150), (0.0357, 0.152)], 28)
    f = at(-0.415, 0.935, 2.770)
    p.lathe("steel", f, [(0, 0.002), (0.026, 0.0), (0.0275, 0.002), (0.030, 0.052), (0.0312, 0.053), (0.0300, 0.0535), (0.0262, 0.006), (0, 0.005)], 28)
    for k, (x, z) in enumerate(((-0.438, 2.742), (-0.560, 2.805), (-0.470, 2.668))):
        mark(p, at(x, 0.9352, z, 40 * k, -90), f"cup{k + 1}", 0.098)
    mark(p, at(-1.10, 0.9352, 2.735, 178, -90), "elbows2", 0.170)
    mark(p, at(0.985, 0.9352, 2.760, 183, -90), "hand1", 0.190)
    mark(p, at(1.95, 0.9352, 2.745, 180, -90), "hand2", 0.200)
    # Under it. On the right the desk's own works behind a louvre, on the left a cupboard; a bar between, for feet; the wall behind it padded at the knee.
    for a, b in ((-2.60, -1.66), (1.66, 2.60)):
        m = (a + b) / 2
        skin(p, "crew_slate", [[Vector((x, y, z)) for z, y in ((2.770, LOW + 0.100), (2.770, 0.876), (FRONT, 0.876), (FRONT, LOW), (2.830, LOW), (2.830, LOW + 0.100))] for x in (a, b)])
    w = at(0, 0, 2.7695, 180)
    panel(p, w, 1.690, 2.570, LOW + 0.130, 0.852, "crew_grey", seed=3)
    louvre(p, w @ at(0, 0, 0.003), 2.130, 0.470, 0.620, 0.250)
    mark(p, w @ at(1.84, 0.770, 0.004), "air", 0.060)
    for k in range(2):
        leaf_door(p, w, -2.575 + k * 0.445, -2.575 + k * 0.445 + 0.440, LOW + 0.125, 0.855, "crew_grey", 0.0 if k else 0.0, 0.008, "papers" if k else None, 0.040)
    for x in (-1.24, 1.24):  # two knees the casting stands on
        skin(p, "crew_slate", [[Vector((x + s * 0.022, y, z)) for z, y in ((LIP + 0.11, 0.880), (LIP + 0.13, 0.850), (2.90, 0.760), (3.07, 0.560), (3.13, 0.330), (3.15, LOW), (FRONT, LOW), (FRONT, 0.880))] for s in (-1, 1)])
        for y in (0.30, 0.62):
            nut(p, at(x + 0.022, y, 3.200, 0, 0, -90), 0.0085)
    p.tube("alu", (-1.63, 0.335, 2.965), (1.63, 0.335, 2.965), 0.0165, 16)
    for x in (-1.60, -0.56, 0.60, 1.60):
        p.tube("crew_slate", (x, 0.335, 2.965), (x, 0.335, FRONT), 0.0120, 12)
        p.lathe("crew_slate", at(x, 0.335, 2.965, 0, 0, 90), [(0.017, -0.016), (0.0225, -0.014), (0.0225, 0.014), (0.017, 0.016)], 14)
    for a, b in ((-1.215, -0.02), (0.0, 1.215)):
        padded(p, at(0, 0, FRONT - 0.004, 180), a, b, 0.430, 0.672, "crew_felt", round(a * 10), 5, 0.018, 0.004)
    # What feeds it comes up out of the deck behind the louvre and goes along under the flat.
    pts = [Vector((x, 0.800 + 0.004 * math.sin(x * 6), 3.085 + 0.006 * math.sin(x * 5))) for x in [1.66 - k * 0.166 for k in range(21)]]
    loom(p, pts, 5, 4, 0.010, (0.0035, 0.0070), ("cable", "cable", "cable_pale", "cable"), 0.30, 0.0, 7, 0.10)
    for k in range(6):
        p.box("alu", at(1.40 - k * 0.56, 0.815, 3.10), (0.018, 0.050, 0.044), 0.003, "alu")
    return p.done()


# --- the chair ---------------------------------------------------------------------------------------------------

def chair(p):
    """Bolted down on a rail let into the deck, so that it can be pushed back and turned but never goes anywhere. Its back is let down a long way."""
    w = SEAT
    loft(p, "crew_slate", w @ up(), [(0.300, 0.300, 0.060, 0.012), (0.300, 0.300, 0.060, 0.026), (0.170, 0.170, 0.050, 0.046), (0.120, 0.120, 0.048, 0.090), (0.108, 0.108, 0.046, 0.250)], n=6)
    p.lathe("steel", w, [(0.046, 0.245), (0.046, 0.350), (0.060, 0.356), (0.060, 0.368), (0, 0.368)], 26)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, w @ at(a * 0.118, 0.026, b * 0.118), 0.0090)
    loft(p, "crew_slate", w @ up(0, 0.360, 0.0), [(0.200, 0.230, 0.030, 0.0), (0.440, 0.430, 0.050, 0.034), (0.520, 0.500, 0.060, 0.046), (0.520, 0.500, 0.060, 0.058)], n=5)
    cushion(p, w @ at(0, 0.415, 0.010, 0, -4), 0.520, 0.500, 0.108, 3, "crew_ochre", 0.44)
    # Its back: a shell, and two pads strapped to it, the lower one hollowed.
    b = w @ at(0, 0.455, -0.235, 0, -34)
    loft(p, "crew_slate", b @ up(0, 0.0, -0.030), [(0.400, 0.040, 0.018, 0.0), (0.500, 0.046, 0.020, 0.090), (0.520, 0.046, 0.020, 0.420), (0.470, 0.042, 0.019, 0.640), (0.330, 0.036, 0.016, 0.840), (0.300, 0.030, 0.014, 0.860)], n=5)
    cushion(p, b @ at(0, 0.245, -0.006, 0, 90) @ at(0, 0, 0), 0.480, 0.450, 0.080, 5, "crew_ochre", 0.34)
    cushion(p, b @ at(0, 0.660, -0.004, 0, 90), 0.330, 0.300, 0.072, 9, "crew_ochre", 0.20)
    for s in (-1, 1):
        # A cheek either side carries the back, and the arm.
        loft(p, "crew_slate", w @ at(s * 0.272, 0.420, -0.170, 90), [(0.190, 0.150, 0.050, -0.011), (0.190, 0.150, 0.050, 0.011)], n=5)
        p.lathe("steel", w @ at(s * 0.290, 0.440, -0.200, 0, 0, 90), [(0, -0.012), (0.026, -0.011), (0.028, 0.0), (0.026, 0.011), (0, 0.012)], 18)
        p.pipe("alu", [w @ Vector((s * 0.290, 0.440, -0.140)), w @ Vector((s * 0.296, 0.610, -0.150)), w @ Vector((s * 0.296, 0.640, -0.110)), w @ Vector((s * 0.296, 0.640, 0.170))], 0.0130, 0.05, 12)
        loft(p, "crew_pad", w @ at(s * 0.296, 0.666, 0.020), [(0.052, 0.030, 0.012, -0.155), (0.064, 0.042, 0.016, -0.145), (0.066, 0.044, 0.017, 0.0), (0.064, 0.042, 0.016, 0.145), (0.052, 0.030, 0.012, 0.155)], n=5)
    # What lets it turn and what lets the back down: a red tongue under the edge.
    p.tube("alu", w @ Vector((-0.19, 0.392, 0.16)), w @ Vector((-0.300, 0.388, 0.185)), 0.0055, 9)
    grip(p, w @ at(-0.325, 0.3875, 0.1900, 0, 0, 90 - 1), 0.066, r=0.0095)
    # Somebody's jacket, rolled, where a head was.
    c = b @ at(0, 0.765, 0.105, 0, 0, 90 + 4)
    rows, q = [], random.Random(4)
    for k in range(25):
        y = -0.190 + 0.380 * k / 24
        end = min(1.0, (min(k, 24 - k) / 3.0)) ** 0.5
        ring = []
        for j in range(36):
            a = math.tau * j / 36
            fold = 0.0042 * math.sin(a * 3 + y * 16) + 0.0055 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, y * 11))) + 0.0025 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, y * 30)))
            rr = (0.056 + fold - 0.012 * math.exp(-((y - 0.02) / 0.085) ** 2) * max(0, math.cos(a - math.pi / 2)) * 1.6) * (0.55 + 0.45 * end)
            ring.append(c @ Vector((rr * math.cos(a) * 1.16, y, rr * math.sin(a) * 0.90)))
        rows.append(ring)
    skin(p, "crew_rust", rows)
    for y in (-0.098, 0.112):
        p.lathe("strap", c @ at(0, y, 0), [(0.0600, -0.011), (0.0625, -0.010), (0.0625, 0.010), (0.0600, 0.011)], 24)


def fall(p, me_of, w, size, dot, seed, frames, push=Vector((0, 0, 0)), rumple=0.0):
    """Let a piece of cloth fall on to everything there is in `p` and the floor. `w`: where its middle is held before it is let go of, its face along z."""
    nu, nv = round(size[0] / dot), round(size[1] / dot)
    cut = [Vector(((i / nu - 0.5) * size[0], (j / nv - 0.5) * size[1], 0)) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    s = bpy.context.scene
    hit = bpy.data.meshes.new("hit")
    me_of.to_mesh(hit)
    hit.transform(PUT)
    base = len(hit.vertices)
    ob_hit = bpy.data.objects.new("hit", hit)
    s.collection.objects.link(ob_hit)
    flat = bpy.data.meshes.new("flat")
    flat.from_pydata([PUT @ Vector(v) for v in ((-4, LOW, -1), (-4, LOW, 4), (4, LOW, 4), (4, LOW, -1))], [], [(0, 1, 2, 3)])
    ob_flat = bpy.data.objects.new("flat", flat)
    s.collection.objects.link(ob_flat)
    for o in (ob_hit, ob_flat):
        o.modifiers.new("hit", "COLLISION")
        o.collision.thickness_outer, o.collision.thickness_inner, o.collision.cloth_friction, o.collision.damping, o.collision.use_culling = 0.006, 0.02, 32.0, 0.6, False
    me = bpy.data.meshes.new("cloth")
    bump = lambda v: Vector((0, 0, rumple * noise.noise(Vector((v.x * 3.1, v.y * 3.1, seed))) + rumple * 0.4 * noise.noise(Vector((v.x * 9, v.y * 9, seed + 4)))))
    me.from_pydata([PUT @ (w @ (v + bump(v) + Vector((0, 0, push.z * (v.x / size[0]) ** 2 * 4)))) for v in cut], [], faces)
    ob = bpy.data.objects.new("cloth", me)
    s.collection.objects.link(ob)
    mod = ob.modifiers.new("cloth", "CLOTH")
    c, h = mod.settings, mod.collision_settings
    c.quality, c.mass, c.air_damping = 8, 0.42, 1.4
    c.tension_stiffness = c.compression_stiffness = 26
    c.shear_stiffness, c.bending_stiffness, c.bending_model = 6, 3.2, "ANGULAR"
    c.tension_damping = c.compression_damping = c.shear_damping = 8
    c.bending_damping = 0.7
    h.use_collision, h.distance_min, h.collision_quality, h.use_self_collision, h.self_distance_min, h.self_friction = True, 0.006, 4, True, 0.008, 12
    s.gravity, s.frame_start, s.frame_end = (0, 0, -9.81), 1, frames
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        s.frame_set(f)
        if f % 30 == 0:
            print(f"cloth {seed}, frame {f} of {frames}", flush=True)
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    lies = [UNPUT @ v.co for v in got.vertices]
    for o in (ob, ob_hit, ob_flat):
        bpy.data.objects.remove(o)
    s.frame_set(1)
    lo, hi = (Vector(f(v[k] for v in lies) for k in range(3)) for f in (min, max))
    print(f"cloth {seed}: {len(lies)} threads, lies between {tuple(round(v, 2) for v in lo)} and {tuple(round(v, 2) for v in hi)}", flush=True)
    return lies, cut, faces


def blanket(p, mat, stripe, lies, cut, faces, thick=0.0042):
    """Wool as it came to rest, both its sides and its hem; two dark stripes across either end, as they were all woven."""
    lies, more = finer(eased(lies, faces, 2), faces, "CATMULL_CLARK")
    cut, faces = finer(cut, faces, "SIMPLE")
    normals = [Vector() for _ in lies]
    for f in faces:
        n = (lies[f[2]] - lies[f[0]]).cross(lies[f[3]] - lies[f[1]])
        for i in f:
            normals[i] += n
    normals = [n.normalized() if n.length else Vector((0, 1, 0)) for n in normals]
    far = max(abs(v.x) for v in cut)
    count, bm = {}, p.bm
    for f in faces:
        for a, b in zip(f, (*f[1:], f[0])):
            count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
    top = [bm.verts.new(v + n * thick / 2) for v, n in zip(lies, normals)]
    under = [bm.verts.new(v - n * thick / 2) for v, n in zip(lies, normals)]
    for f in faces:
        mid = sum(abs(cut[i].x) for i in f) / 4
        slot_ = p._slot(stripe if far - 0.150 < mid < far - 0.105 or far - 0.085 < mid < far - 0.060 else mat)
        for verts, ids in (([top[i] for i in f], f), ([under[i] for i in f[::-1]], f[::-1])):
            g = bm.faces.new(verts)
            g.smooth, g.material_index = True, slot_
            p.lay(g, [(cut[i].x, cut[i].y) for i in ids])
        for a, b in zip(f, (*f[1:], f[0])):
            if count[frozenset((a, b))] == 1:
                g = bm.faces.new((top[b], top[a], under[a], under[b]))
                g.smooth, g.material_index = True, slot_


def seat():
    p = Raw("WatchSeat")
    chair(p)
    # As it was got out of: thrown back over one arm, a corner of it still on the seat, and the rest on the deck.
    lies, cut, faces = fall(p, p.bm, SEAT @ at(0.235, 1.02, -0.075, 24, -76, 12), (1.50, 1.12), 0.0235, 7, 130, Vector((0, 0, -0.10)), 0.10)
    blanket(p, "crew_felt", "crew_slate", lies, cut, faces)
    return p.done()


# --- the log, and the lamp over it -------------------------------------------------------------------------------

def book():
    """The covers, and what is under the leaf that gets turned: the first side of the watch on the left, the last on the right."""
    p = Raw("WatchBook")
    W, H = PAGE
    for s in (-1, 1):
        p.slab("co_hide", at(s * (W / 2 + 0.006), 0, -0.0026), rounded(W + 0.008, H + 0.014, 0.006, 3), 0.0036, 0.0010)
    p.box("co_hide", at(0, 0, -0.0030), (0.018, H + 0.014, 0.0030), 0)
    leaf(p, at(), -1, "log1", 0.0092, 0.0)
    leaf(p, at(), 1, "log4", 0.0168, 0.0)
    p.pipe("crew_rust", curve([Vector((0.002, H / 2, 0.004)), Vector((0.004, H / 2 + 0.012, 0.003)), Vector((0.016, H / 2 + 0.030, -0.006))], 0.006), 0.0016, 0, 5)  # its marker
    p.done()
    for name, s, page in (("WatchLeafOver", -1, "log3"), ("WatchLeafBack", 1, "log2")):  # the leaf, turned over to the last of it and turned back
        p = Raw(name)
        leaf(p, at(), s, page, 0.0092 + 0.0016 if s < 0 else 0.0168 + 0.0016)
        p.done()


LAMP = Vector((0.24, 1.492, 3.010))


def lamp():
    """Over the log on a bent arm: a folded shade, and under it a short strip of light that falls on the page and not in one's eyes."""
    p = Raw("WatchLamp")
    foot = Vector((0.620, RISE[1], 3.232))
    loft(p, "crew_slate", at(*foot) @ up(), [(0.070, 0.030, 0.010, -0.004), (0.070, 0.030, 0.010, 0.010), (0.034, 0.024, 0.009, 0.020)], n=4)
    knee = Vector((0.620, 1.560, 3.185))
    p.pipe("alu", [foot + Vector((0, 0.012, 0)), knee], 0.0075, 0.02, 12)
    p.lathe("crew_slate", at(*knee, 0, FACE), [(0, -0.014), (0.015, -0.013), (0.017, -0.006), (0.017, 0.006), (0.015, 0.013), (0, 0.014)], 18)
    end = LAMP + Vector((0.128, 0.030, 0.0))
    p.pipe("alu", [knee + Vector((0, 0, -0.018)), end], 0.0065, 0.02, 12)
    c = at(*LAMP, 0, 24)  # its mouth is turned a little to whoever reads
    shade = [(-0.046, -0.012), (-0.032, 0.016), (-0.012, 0.026), (0.012, 0.026), (0.032, 0.016), (0.046, -0.012), (0.0425, -0.0125), (0.029, 0.0135), (0.011, 0.0225), (-0.011, 0.0225), (-0.029, 0.0135), (-0.0425, -0.0125)]
    skin(p, "crew_moss", [[c @ Vector((x, y, z)) for z, y in shade] for x in (-0.170, 0.170)])
    for s in (-1, 1):
        skin(p, "crew_moss", [[c @ Vector((s * (0.170 + d), y, z)) for z, y in shade[:6]] for d in (-0.003, 0.001)])
    p.slab("strip", c @ at(0, 0.0125, 0, 0, FACE), rounded(0.300, 0.030, 0.010, 3), 0.006, 0)
    p.lathe("crew_slate", at(*end, 0, 0, 90), [(0, -0.012), (0.011, -0.011), (0.0125, 0), (0.011, 0.011), (0, 0.012)], 14)
    k = c @ at(-0.120, 0.0275, 0.0)  # and what one turns to light it
    p.lathe("crew_slate", k, [(0.013, -0.002), (0.013, 0.003), (0.008, 0.005)], 16)
    loft(p, "tag_red", k @ up(0, 0.004), [(0.008, 0.024, 0.0035, 0.0), (0.0066, 0.022, 0.003, 0.014)], n=3)
    return p.done()


# --- the ship's side: lockers, a board, pegs ---------------------------------------------------------------------

def tins(p, x, z):
    """Nine meal tins, washed, one in another."""
    q = random.Random(9)
    for k in range(9):
        c = at(x + q.uniform(-0.003, 0.003), 1.0665 + k * 0.0128, z + q.uniform(-0.003, 0.003), q.uniform(-4, 4), q.uniform(-0.8, 0.8))
        rows = [(0.150, 0.100, 0.020, 0.0), (0.172, 0.122, 0.024, 0.030), (0.186, 0.136, 0.028, 0.0310), (0.187, 0.137, 0.028, 0.0325), (0.184, 0.134, 0.027, 0.0332), (0.170, 0.120, 0.023, 0.0318)]
        rows += [(0.148, 0.098, 0.019, 0.0022)] if k == 8 else []
        skin(p, "crew_top", [[c @ Vector((a, h, b)) for a, b in rounded(w, d, r, 5)] for w, d, r, h in rows], ends=k in (0, 8))


def wall():
    """What was fitted along the ship's side: lockers to put nine days into, a board over them, panels, and pegs by the far door."""
    p = Raw("WatchWall")
    w = at(0, 0, BACK)
    m = -1.740
    for a, b in ((-2.840, -0.640),):  # lockers, and the top they share
        p.box("crew_slate", at((a + b) / 2, LOW + 0.050, 0.300), (b - a - 0.02, 0.100, 0.360), 0.002, "crew_slate")
        p.box("crew_grey", at((a + b) / 2, 0.640, 0.300), (b - a, 0.770, 0.392), 0.003, "crew_grey")
        skin(p, "crew_grey", [[Vector((x, y, z)) for z, y in ((BACK, 1.026), (0.530, 1.026), (0.544, 1.030), (0.550, 1.042), (0.546, 1.058), (0.534, 1.062), (0.524, 1.0555), (0.512, 1.052), (0.130, 1.052), (0.116, 1.058), (0.110, 1.092), (BACK, 1.094))] for x in (a, b)])
        each = (b - a) / 4
        for k in range(4):
            leaf_door(p, at(0, 0, 0.498), a + k * each + 0.004, a + (k + 1) * each - 0.004, LOW + 0.108, 1.016, ("crew_cream", "crew_cream", "crew_cream", "crew_cream")[k], 0.0, 0.016, ("beds", "meals", None, "papers")[k], 0.042)
    tins(p, -1.060, 0.330)
    folded(p, at(), -2.420, 1.053, 0.325, 0.460, 0.118, 0.320, "crew_felt", 6, 4)
    # A plate let into the top, where what was in the tins was warmed.
    p.slab("crew_hard", at(-1.620, 1.0530, 0.330, 0, -90), rounded(0.300, 0.260, 0.030, 5), 0.005, 0.0015)
    for a, r in ((0, 0.088), (0, 0.058)):
        p.lathe("alu", at(-1.620, 1.0553, 0.330), [(r, 0.0), (r, 0.0006), (r + 0.003, 0.0006), (r + 0.003, 0.0)], 40)
    # The board. What was hung over what, in nine days.
    x0, x1, y0, y1 = -2.700, -0.780, 1.300, 2.150
    panel(p, w, -2.840, -0.640, 1.290, 2.186, "crew_grey", 0.012, seed=31)
    lining, w = w, w @ at(0, 0, 0.012)
    p.box("crew_felt", w @ at((x0 + x1) / 2, (y0 + y1) / 2, 0.009), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.010), 0)
    bezel(p, "alu", w @ at((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0, y1 - y0, 0.016), (x1 - x0 - 0.044, y1 - y0 - 0.044, 0.008), 0.020, 0.004, n=3)
    for name, x, y, high, turn, curl in (("list", -2.500, 1.870, 0.400, 1.2, 0.030), ("plan", -2.085, 1.920, 0.300, -1.6, 0.022), ("rota", -2.120, 1.560, 0.330, 0.8, 0.034), ("sheet", -1.535, 1.728, 0.660, -0.6, 0.046), ("drawn", -1.035, 1.890, 0.285, 2.6, 0.026)):
        c, wide = paper(p, w @ at(x, y, 0.0150), name, high, curl, 0.0, turn, round(x * 10))
        for s in ((-0.44, 0.44) if wide > 0.34 else (0,)):
            p.lathe("crew_bronze", c @ at(s * wide, high * 0.462, 0.0016, 0, FACE), [(0.0068, 0), (0.0062, 0.0036), (0.0040, 0.0050), (0, 0.0054)], 12)
    for x, y in ((-1.10, 1.56), (-0.93, 1.48), (-2.53, 1.50)):  # and pins with nothing under them
        p.lathe("crew_bronze", w @ at(x, y, 0.0140, 0, FACE), [(0.0068, 0), (0.0062, 0.0036), (0.0040, 0.0050), (0, 0.0054)], 12)
    w = lining
    # Plain lining, two cloth, the rest sheet: most of this wall is nothing, and was wiped.
    for a, b in ((-2.840, -1.860), (-1.860, -0.640)):
        panel(p, w, a, b, 2.190, 2.664, "crew_grey", 0.012, seed=round(a * 9))
    panel(p, w, -2.840, -0.640, 1.100, 1.286, "crew_grey", 0.012, seed=5)
    for k, (a, b) in enumerate(((-0.610, 0.180), (0.180, 0.970), (0.970, 1.760), (1.760, 2.840))):
        panel(p, w, a, b, LOW + 0.120, 1.060, "crew_grey", 0.012, seed=k + 20, loose=2 if k == 1 else None)
        if k < 3:
            padded(p, w, a + 0.012, b - 0.012, 1.110, 2.640, "crew_felt", 30 + k, 4, 0.022, 0.010, 0.010)
    panel(p, w, 1.760, 2.840, 1.100, 2.664, "crew_grey", 0.012, seed=40)
    strake(p, w, -0.625, 2.840, 1.080, 0.030, 0.018)
    for x in (-0.625, 1.760):
        stile(p, w, x, LOW + 0.12, 2.664, 0.028, 0.018)
    p.box("rubber", w @ at(1.110, LOW + 0.056, 0.008), (3.460, 0.112, 0.016), 0.003, "rubber")
    louvre(p, w @ at(0, 0, 0.0175), 2.300, 0.560, 0.560, 0.300)
    mark(p, w @ at(2.300, 0.790, 0.018), "air", 0.090)
    mark(p, w @ at(2.300, 2.360, 0.018), "cabin", 0.130)
    # A rail of pegs: what hung here went with whoever it was.
    p.box("crew_slate", w @ at(2.300, 1.800, 0.023), (0.860, 0.080, 0.014), 0.004, "crew_slate")
    for k in range(4):
        hook(p, w, 1.970 + k * 0.220, 1.806, 0.030)
    mark(p, w @ at(2.080, 1.640, 0.018), "hand3", 0.260)
    mark(p, w @ at(2.620, 1.700, 0.018), "hand2", 0.220, 170)
    # The deck: a way worn from door to door, and another where a chair was pushed back.
    mark(p, at(0.10, LOW + 0.002, 1.120, 90, -90), "way", 1.15, laid=True)
    mark(p, at(2.20, LOW + 0.002, 1.020, 82, -90), "feet1", 0.55, laid=True)
    mark(p, at(-2.10, LOW + 0.002, 1.080, 96, -90), "feet2", 0.55, laid=True)
    p.slab("rubber", at(0.46, LOW + 0.003, 2.150, 0, -90), rounded(2.300, 1.300, 0.040, 5), 0.006, 0.002)  # a mat; its ribs run to the glass
    for k in range(25):
        p.box("rubber", at(-0.635 + k * 0.0912, LOW + 0.0080, 2.150), (0.040, 0.0046, 1.250), 0.0015, "rubber")
    for s in (-1, 1):  # the rail the chair is bolted to, let in
        p.box("alu", at(0.46, LOW + 0.0085, 1.980 + s * 0.085), (2.20, 0.0136, 0.030), 0.002, "alu")
        p.box("shadow", at(0.46, LOW + 0.0156, 1.980 + s * 0.085), (2.16, 0.0012, 0.010), 0)
    return p.done()


# --- the glass ---------------------------------------------------------------------------------------------------

def pane(p, w, wide, dust):
    """One of the windows: glass, the dust on it, and the rubber that holds it, pressed in from inside."""
    p.slab("crew_glass", w, rounded(wide - 0.010, 1.310, 0.196, 6), 0.010, 0)
    mark(p, w @ at(0, 0, 0.0056), dust, 1.310, laid=True)
    for z, s in ((0.005, 1),):
        ring = [w @ Vector((x, y, 0.010)) for x, y in rounded(wide - 0.016, 1.304, 0.193, 8)]
        p.pipe("rubber", [*ring, ring[0]], 0.0105, 0.004, 8)


def panes():
    p = Raw("WatchPanes")
    for k in range(3):
        pane(p, at((k - 1) * 5.5 / 3, 1.77, 3.300, 180), 5.5 / 3 - 0.22, "haze1" if k == 1 else "haze2")
    for s in (-1, 1):
        pane(p, at(s * 2.900, 1.77, 2.425, -90 * s), 1.45 - 0.22, "haze2")
    p.done()
    p = Raw("WatchDoorPane")
    pane(p, at(0, 0, 0, 90), 1.45 - 0.22, "haze3")
    p.done()


def eyes():
    out = [(x, y, z) for x in (-2.6, -1.8, -1.0, -0.2, 0.5, 1.0, 1.9, 2.6) for y in (0.75, 1.25, 1.75, 2.3) for z in (0.75, 1.15, 1.6, 2.2)]
    out += [(x, y, z) for x in (-5.0, 0.0, 5.0) for y, z in ((1.7, 9.0), (-7.0, 13.0), (1.7, 1.0))]
    return [tuple(PUT @ (CABIN @ Vector(v))) for v in out if not (abs(v[0]) < 3 and v[2] < 0.5)]


STANDS = {name: [CABIN] for name in ("WatchDesk", "WatchWall", "WatchSeat", "WatchLamp", "WatchPanes")}
STANDS.update({name: [CABIN @ BOOK] for name in ("WatchBook", "WatchLeafOver", "WatchLeafBack")})
STANDS["WatchDoorPane"] = [CABIN @ at(-2.95, 0.19 + DOOR_PANE[1], 0.27 + DOOR_PANE[0])]


def main(out):
    start(soft=0.0)
    marks_of("watch")
    for make in (desk, wall, seat, book, lamp, panes):
        make()
    anodised()
    finish(out, STANDS, ("WatchDesk", "WatchWall", "WatchSeat", "WatchLamp"), PAGES, eyes(), {"desk": 0.0, "wall": 0.0, "seat": 0.0, "panes": 0.0}, keep=("crew_felt", "crew_slate", "crew_glass", "paper", "crew_rust"), taken=("WatchLeafOver", "WatchLeafBack", "WatchPanes", "WatchDoorPane"), backs=False)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
