"""The line that is carried: the reel on the deck, the jib that leads it out to where nothing falls, and the foot at the end of it.

blender --background --factory-startup --python tools/blender/reel.py -- <out.glb>
Reel and Jib share one origin, on the deck, with +x away from the ship. Foot looks along +y: its palm is at 0 and its ring behind it.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bolt_head, girder, loft, moved, pierced, pod, rounded, skin, soften, wear_rims  # noqa: E402
from shapes import Piece, Vector, at, export, start  # noqa: E402

UP = -90
A, B = (0.10, 1.50), (12.10, 4.20)  # the jib, from the deck to its eye
LONG = math.hypot(B[0] - A[0], B[1] - A[1])
LEAN = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
KEEP |= {"Reel": 0.75, "Drum": 0.8, "Jib": 0.8, "Foot": 0.8, "Filler": 0.85}


def on_jib(t, off=0.0, z=0.0):
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    return (A[0] + c * t - s * off, A[1] + s * t + c * off, z)


def reel():
    p, r = Piece("Reel"), random.Random(4)
    # One casting: a foot bolted through the deck, that rises into the two cheeks the drum turns between, and the post behind.
    loft(p, "hull", at(0, 0, 0, 0, UP), [(1.10, 0.98, 0.16, 0.0), (1.08, 0.96, 0.16, 0.05), (0.98, 0.80, 0.18, 0.10), (0.70, 0.74, 0.20, 0.24), (0.52, 0.72, 0.18, 0.34)], n=9)
    for x in (-0.44, 0.44):
        for z in (-0.38, 0.38):
            w = at(x, 0.072, z, r.uniform(0, 60))  # 30 mm nuts on 60 mm washers, the stud standing out of each
            p.lathe("steel", w, [(0.030, 0), (0.030, 0.005), (0, 0.005)], 20)
            p.lathe("steel", w, [(0.0173, 0.005), (0.0173, 0.021), (0.0155, 0.023), (0.010, 0.023), (0.010, 0.036), (0, 0.037)], 6)
    for s in (-1, 1):
        # A cheek of 8 mm plate with windows cut in it, on a foot of its own; a stiffener down each edge.
        side = [(-0.260, 0.300), (0.260, 0.300), (0.250, 0.520), (0.215, 0.860), (0.120, 1.060), (0.070, 1.100), (-0.070, 1.100), (-0.120, 1.060), (-0.215, 0.860), (-0.250, 0.520)]
        windows = [moved(rounded(0.150, 0.110, 0.030, 3), sx * 0.115, 0.440) for sx in (-1, 1)] + [moved(rounded(0.120, 0.075, 0.024, 3), 0, 1.005)]
        pierced(p, "hull", at(0, 0, s * 0.360), side, windows, 0.008, 0.001)
        for sx in (-1, 1):
            girder(p, "hull", (sx * 0.255, 0.300, s * 0.372), (sx * 0.217, 0.850, s * 0.372), 0.008, 0.032, 0.001, 0.001)
        p.box("hull", at(0, 0.350, s * 0.385), (0.500, 0.010, 0.060), 0.002)
        for x in (-0.19, 0.0, 0.19):
            p.lathe("steel", at(x, 0.355, s * 0.392), [(0.0110, 0), (0.0110, 0.012), (0.0095, 0.0135), (0, 0.0135)], 6)
        p.lathe("iron", at(0, 0.76, s * 0.41, 0, FACE * s), [(0, -0.050), (0.115, -0.050), (0.115, 0), (0.17, 0), (0.17, 0), (0.17, 0.02), (0.13, 0.045), (0.07, 0.055), (0, 0.055)], 32)
        for k in range(6):
            a = k * math.tau / 6
            bolt_head(p, at(0.135 * math.cos(a), 0.76 + 0.135 * math.sin(a), s * 0.436, 0, FACE * s), 0.013, "steel", 6)
    # The spring that takes it back, in its own round case, ribbed and bolted, with a plate let in to get at it.
    p.lathe("liner_dark", at(0, 0.76, 0.46, 0, FACE), [(0, 0), (0.21, 0), (0.235, 0.025), (0.235, 0.05), (0.225, 0.055), (0.225, 0.065), (0.235, 0.07), (0.235, 0.12), (0.20, 0.155), (0.15, 0.158), (0.145, 0.150), (0.10, 0.150), (0.095, 0.165), (0, 0.165)], 44)
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        bolt_head(p, at(0.178 * math.cos(a), 0.76 + 0.178 * math.sin(a), 0.617, 0, FACE), 0.011, "steel", 6)
        girder(p, "liner_dark", (0.232 * math.cos(a), 0.76 + 0.232 * math.sin(a), 0.475), (0.232 * math.cos(a), 0.76 + 0.232 * math.sin(a), 0.585), 0.022, 0.022, 0.006, 0.004)
    # The brake: a band round the drum's edge, and the lever that draws it tight, on the side a droid comes to.
    rows = []
    for a in [math.radians(-40 + 7.2 * k) for k in range(35)]:  # 40 wide, 3 thick
        c, s = math.cos(a), math.sin(a)
        rows.append([Vector((q * c, 0.76 + q * s, -0.265 + z)) for q, z in ((0.393, -0.020), (0.396, -0.020), (0.396, 0.020), (0.393, 0.020))])
    skin(p, "iron", rows)
    q = 0.395 * math.cos(math.radians(205)), 0.76 + 0.395 * math.sin(math.radians(205))
    p.pipe("steel", [(q[0], q[1], -0.265), (-0.44, 0.70, -0.30), (-0.50, 0.95, -0.33), (-0.52, 1.10, -0.33)], 0.014, 0.06, 12)
    p.lathe("red", at(-0.52, 1.08, -0.33, 0, 0, 6), [(0, -0.02), (0.020, -0.02), (0.026, 0.02), (0.026, 0.09), (0.017, 0.115), (0, 0.115)], 18)
    # A step on the post, and a lamp under the head of it, over whoever works here.
    pod(p, "iron", at(-0.02, 1.02, 0, 0, UP), (0.16, 0.30, 0.03), 0.02, 0.008, 0.003, 5, 4)
    pod(p, "iron", at(0.02, 1.86, 0, 0, UP), (0.16, 0.12, 0.05), 0.03, 0.012, 0.004, 5, 4)
    p.lathe("lamp", at(-0.02, 1.835, 0), [(0, -0.012), (0.040, -0.008), (0.044, 0.004), (0, 0.004)], 20)
    # The bar its end hangs on, on the side a droid comes to: bent out clear of the drum from cheek to cheek, with two prongs.
    p.pipe("steel", [(-0.16, 0.46, -0.355), (-0.37, 0.60, -0.31), (-0.385, 0.70, -0.20), (-0.385, 0.72, 0.0), (-0.385, 0.70, 0.20), (-0.37, 0.60, 0.31), (-0.16, 0.46, 0.355)], 0.022, 0.05, 14)
    for s in (-1, 1):
        p.pipe("steel", [(-0.385, 0.715, s * 0.075), (-0.40, 0.84, s * 0.078), (-0.35, 0.95, s * 0.075)], 0.015, 0.05, 12)
    # The post the jib is stepped in, and stayed to.
    loft(p, "hull", at(0.16, 0.30, 0, 0, UP), [(0.30, 0.52, 0.10, 0.0), (0.26, 0.40, 0.10, 0.60), (0.24, 0.30, 0.09, 1.05), (0.24, 0.27, 0.09, 1.36), (0.15, 0.17, 0.06, 1.70), (0.13, 0.14, 0.05, 2.10), (0.10, 0.10, 0.04, 2.16)], n=9)
    wear_rims(p, 0.012, 0.012)
    return lean(p)


def drum():
    """The drum and its crank, about its own middle, turning about z."""
    p = Piece("Drum")
    # What is wound on it: layer on layer, the last of them not full.
    turns = [(0, -0.29), (0.36, -0.29), (0.36, -0.265)]
    n = 22
    for k in range(n):
        y = -0.262 + 0.524 * (k + 0.5) / n
        big = 0.300 if k < 14 else 0.276
        turns += [(big - 0.010, y - 0.011), (big, y - 0.004), (big, y + 0.004), (big - 0.010, y + 0.011)]
    turns += [(0.36, 0.265), (0.36, 0.29), (0, 0.29)]
    q = at(0, 0, 0, 0, FACE)
    p.lathe("rope", q, [(0, -0.264), *turns[3:-3], (0, 0.264)], 48)
    # Row on row, and one bad crossing, where it was let run in without a hand on it: each turn of it comes up from under the others and goes back.
    p.pipe("rope", [((0.3085 - 0.030 * (k in (0, 22))) * math.cos(a), (0.3085 - 0.030 * (k in (0, 22))) * math.sin(a), 0.030 - 0.180 * (k / 22) ** 1.4) for k, a in enumerate([math.radians(120 + 6 * k) for k in range(23)])], 0.0105, 0, 8)
    p.pipe("rope", [((0.3080 - 0.030 * (k in (0, 18))) * math.cos(a), (0.3080 - 0.030 * (k in (0, 18))) * math.sin(a), -0.120 + 0.150 * (k / 18) ** 0.8) for k, a in enumerate([math.radians(150 + 7 * k) for k in range(19)])], 0.0105, 0, 8)
    for s in (-1, 1):
        p.lathe("frame", q, [(0, s * 0.265 - 0.012), (0.37, s * 0.265 - 0.012), (0.375, s * 0.265), (0.37, s * 0.265 + 0.012), (0, s * 0.265 + 0.012)], 48)
    # The shaft it turns on, and a crank to help the spring.
    p.pipe("steel", [(0.0, 0, -0.28), (0.0, 0, -0.53), (-0.10, 0.16, -0.55), (-0.17, 0.28, -0.55), (-0.17, 0.28, -0.60)], 0.016, 0.05, 12)
    p.lathe("rubber", at(-0.17, 0.28, -0.60, 0, -FACE), [(0, -0.01), (0.020, -0.01), (0.026, 0.02), (0.026, 0.09), (0.017, 0.115), (0, 0.115)], 18)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def jib():
    """One closed spar, thick where it is stepped and thin at the eye, for hands to go along."""
    p = Piece("Jib")
    q = at(A[0], A[1], 0, 0, 0, LEAN - 90)
    wide = lambda t: 0.105 - 0.045 * t / LONG  # noqa: E731
    p.lathe("line", q, [(0, 0), (wide(0), 0), (wide(3), 3.0), (wide(6), 6.0), (wide(9), 9.0), (wide(LONG), LONG - 0.12), (0, LONG - 0.12)], 24)
    for t in (0.25, 2.6, 5.0, 7.3, 9.7):  # sleeves, where one length goes into the next
        w = wide(t)
        p.lathe("iron", q, [(w - 0.01, t - 0.13), (w + 0.018, t - 0.12), (w + 0.024, t - 0.08), (w + 0.024, t + 0.08), (w + 0.018, t + 0.12), (w - 0.01, t + 0.13)], 24)
        x, y, _ = on_jib(t, -wide(t) - 0.050)
        p.lathe("steel", at(x, y, 0, 0, FACE), [(0, -0.05), (0.050, -0.05), (0.034, -0.02), (0.034, 0.02), (0.050, 0.05), (0, 0.05)], 20)  # the wheel the line runs on
        for s in (-1, 1):
            girder(p, "iron", on_jib(t, -wide(t) + 0.02, s * 0.062), on_jib(t, -wide(t) - 0.085, s * 0.062), 0.05, 0.014, 0.006, 0.003)
    p.pipe("rope", [(0.02, 1.05, 0.05), on_jib(0.25, -wide(0.25) - 0.028), on_jib(5.0, -wide(5) - 0.028), on_jib(9.7, -wide(9.7) - 0.028), on_jib(LONG - 0.02, -0.02)], 0.013, 0.3, 10)
    for k in range(17):  # rungs, for hands
        t = 0.75 + k * 0.62
        p.pipe("steel", [on_jib(t - 0.11, wide(t) - 0.01), on_jib(t - 0.10, wide(t) + 0.055), on_jib(t + 0.10, wide(t) + 0.055), on_jib(t + 0.11, wide(t) - 0.01)], 0.010, 0.03, 10)
    p.pipe("steel", [(0.16, 2.36, 0), on_jib(7.43, wide(7.3) + 0.03)], 0.016, 0.02, 10)  # one stay, from the head of the post
    # The eye: a thick ring of something smooth, that the line leaves by, and a lamp over it to come home to.
    x, y, _ = on_jib(LONG)
    p.lathe("frame", at(x - 0.06, y - 0.01, 0, 0, 0, LEAN - 90), [(0.034, -0.10), (0.075, -0.10), (0.095, -0.05), (0.105, 0.02), (0.085, 0.07), (0.052, 0.08), (0.030, 0.04), (0.028, -0.04)], 32)
    x, y, _ = on_jib(LONG - 0.34, 0.09)
    pod(p, "iron", at(x, y, 0, 0, UP), (0.10, 0.16, 0.05), 0.03, 0.015, 0.004, 5, 4)
    p.lathe("heart", at(x, y + 0.045, 0), [(0, 0), (0.030, 0), (0.030, 0.035), (0.018, 0.055), (0, 0.06)], 18)
    wear_rims(p, 0.006, 0.03)
    return lean(p)


def foot():
    """What it ends in: a palm of small hooks, four short toes that close on whatever is under it, and a ring for the line."""
    p = Piece("Foot")
    p.lathe("iron", at(), [(0, 0), (0.085, 0), (0.095, 0.012), (0.095, 0.03), (0.070, 0.055), (0.050, 0.10), (0.040, 0.115), (0, 0.115)], 28)
    for k in range(4):
        q = at(0, 0, 0, k * 90 + 45)
        outline = soften([(0.055, 0.075), (0.105, 0.070), (0.165, 0.030), (0.185, -0.035), (0.160, -0.075), (0.150, -0.030), (0.125, 0.010), (0.075, 0.030)], 0.008, 2)
        p.slab("steel", q, outline, 0.030, 0.005)
        bolt_head(p, q @ at(0.100, 0.055, 0.017, 0, FACE), 0.010, "iron", 6)
    p.lathe("line", at(), [(0.040, 0.112), (0.050, 0.118), (0.050, 0.150), (0.040, 0.156)], 24)
    ring = [(0.045 * math.cos(a), 0.195 + 0.045 * math.sin(a), 0) for a in [k * math.tau / 18 for k in range(19)]]
    p.pipe("steel", ring, 0.012, 0.012, 10)
    # The line's end: through the ring, back on itself, and bound.
    p.pipe("rope", [(0.0, 0.40, 0.006), (0.0, 0.33, 0.016), (0.0, 0.255, 0.034), (0.0, 0.222, 0.0), (0.0, 0.255, -0.034), (0.0, 0.33, -0.016), (0.0, 0.40, -0.006)], 0.0115, 0.02, 12)
    p.lathe("cable", at(), [(0.010, 0.300), (0.031, 0.304), (0.029, 0.345), (0.026, 0.395), (0.012, 0.402)], 18)
    p.lathe("heart", at(0.052, 0.085, 0, 0, 0, -50), [(0, 0), (0.012, 0), (0.012, 0.012), (0.006, 0.018), (0, 0.018)], 12)
    wear_rims(p, 0.003, 0.003)
    return lean(p)


def filler():
    """Where a droid takes on gas: a round tank of wound fibre sunk to its waist in the wall, and under it a saddle for a droid's hips with
    two teats in it. +z is out of the wall."""
    p = Piece("Filler")
    # One casting that swells out of the wall, narrow at the foot, full round the tank, and closed over the top.
    rows = [(0.0, 0.62, 0.20), (0.10, 0.60, 0.20), (0.45, 0.62, 0.22), (0.66, 0.76, 0.27), (0.96, 0.78, 0.27), (1.10, 0.74, 0.20), (1.42, 0.80, 0.18), (1.74, 0.72, 0.20), (1.90, 0.58, 0.16), (1.96, 0.44, 0.08)]
    loft(p, "hull", at(0, 0, 0, 0, UP), [(w, d * 2, min(0.10, d * 0.6), y) for y, w, d in rows], n=10)
    # The tank: fibre laid round and round it in bands that cross, a boss where they meet, and the ring that holds it.
    q = at(0, 1.42, 0.13, 0, FACE)
    big, ball = 0.285, []
    for k in range(49):
        a = math.radians(-20 + 110 * k / 48)
        r = big + (0.0035 if (k // 4) % 2 else 0.0)
        ball.append((max(0.0, r * math.cos(a)), r * math.sin(a)))
    ball[-1] = (0, ball[-1][1])
    p.lathe("shell_dark", q, ball, 56)
    p.lathe("frame", q, [(0.270, 0.020), (0.345, 0.020), (0.362, 0.040), (0.358, 0.078), (0.330, 0.098), (0.296, 0.096), (0.280, 0.070)], 56)
    for k in range(9):
        a = (k + 0.5) * math.tau / 9
        bolt_head(p, at(0.340 * math.cos(a), 1.42 + 0.340 * math.sin(a), 0.222, 0, FACE), 0.013, "steel", 6)
    p.lathe("steel", at(0, 1.42, 0.13, 0, FACE), [(0, 0.270), (0.062, 0.270), (0.070, 0.280), (0.066, 0.302), (0.040, 0.310), (0.036, 0.322), (0, 0.322)], 32)
    # The saddle: a soft hollow lip as wide as a droid's hips, rubbed by a hundred years less one of backing on to it.
    pod(p, "rubber", at(0, 0.80, 0.245), (0.74, 0.27, 0.12), 0.11, 0.030, 0.012, 7, 5)
    pod(p, "steel", at(0, 0.80, 0.296), (0.62, 0.155, 0.06), 0.07, 0.012, 0.004, 6, 4)
    for s in (-1, 1):
        t = at(s * 0.24, 0.80, 0.318, 0, FACE)
        p.lathe("iron", t, [(0, -0.01), (0.060, -0.01), (0.062, 0.010), (0.050, 0.018), (0.042, 0.012), (0, 0.012)], 32)
        p.lathe("steel", t, [(0.034, 0.008), (0.038, 0.040), (0.030, 0.058), (0.018, 0.062), (0.013, 0.050), (0, 0.050)], 28)
        # From the ring down to the saddle, laid close against the casting.
        p.pipe("iron", [(s * 0.300, 1.245, 0.185), (s * 0.325, 1.14, 0.215), (s * 0.315, 1.02, 0.262), (s * 0.290, 0.93, 0.285)], 0.017, 0.06, 12)
    # A narrow light that says there is some left, and a lip over it that keeps the dust off.
    pod(p, "iron", at(0, 1.055, 0.215), (0.24, 0.050, 0.05), 0.022, 0.006, 0.003, 5, 3)
    p.box("lamp", at(0, 1.052, 0.241), (0.17, 0.016, 0.006), 0.002)
    for x in (-0.24, 0.24):
        for y in (0.16, 0.34):
            bolt_head(p, at(x, y, 0.200, 0, FACE), 0.016, "steel", 6)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.012, grid=0.5, near=0.30)
    for soft, fine, near, make in ((0.012, 0.5, 0.30, reel), (0.012, 0.5, 0.30, drum), (0.010, 0.6, 0.30, jib), (0.004, 0.1, 0.05, foot), (0.010, 0.4, 0.20, filler)):
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        make()
    export(sys.argv[sys.argv.index("--") + 1])
