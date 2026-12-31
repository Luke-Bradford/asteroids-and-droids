"""The Kettle's after half as it is seen: the long way, the rooms sixty-six people slept in, the plant's room, and the hold. What hands and boots find of
them is in kettle.py, kettle_aft.py and mill_aft_room.gd, and so is where everything stands.

blender --background --factory-startup --python tools/blender/aft.py -- <work.blend>
Rooms are drawn with their mouth at 0, going along -z, the middle of their deck at x 0.

What it is for. The long way was never warm: bare ribs, bare plate, and along its crown everything that had to get from one end of her to the other. Then
the rooms where people slept, lined like the mess; their inner walls were unbolted to make room for sixty slings. Then the plant, the one thing aboard
that has never stopped. Behind it the hold, which is a cold store: ribs, and white wadded cloth to keep the sun's warmth out and the cold in.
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
import fit  # noqa: E402
import kettle_aft as old  # noqa: E402
from fit import Raw, collar, grab_rail, hung_lamp, loom, mark, nut, quilt, run  # noqa: E402
from parts import FACE, bezel, loft, lofted, louvres, moved, pierced, rounded, screws, shell, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen  # noqa: E402
from dray import arch, buckle, fine, long_, ribbon, ring, sheet, spots  # noqa: E402
from mess import WAY, Over, bag, bolted, creep, lace, planks, rime  # noqa: E402

PAGES = {
    "long": (4096, ["KettleLong", "KettleMouth"]),
    "beds": (4096, ["AftBeds", "AftPartition"]),
    "plant": (4096, ["AftPlant", "AftGate", "Ticker2", "Tap"]),
    "slung": (2048, ["Sling", "SlingOpen", "SlingLeft", "SlingSmall", "SlingLeast"]),
    "hold": (4096, ["HoldBay"]),
    "ends": (4096, ["HoldHead", "HoldEnd", "ColdBank", "HoldRail"]),
}
LW, LH, LL, STEP = 2.4, 2.4, 30.0, 1.5
L = (1.31, 2.50, 0.50)  # the long way: half as wide as its plate is, how high, how it goes over into the roof
MID = (0.0, 1.3)
B = (3.265, 3.22, 0.50)  # and the rooms behind it
BEDS, PLANT, CELL = 12.0, 7.0, 4.0
DEEP = 0.24
START = 0.09  # the long way goes on so far past its own mouth, to the wall of the mess
HW, FLOOR, ROOF, BAY = old.HW, old.FLOOR, old.ROOF, old.BAY
HEAD = 5.52  # over the cold plates: what they hang from
RAIL, TURN = HW / 2 - 1.74, 1.88  # the hold's rail goes round its middle: how far out it stands on either hand, and how far from either end it turns


# --- the long way --------------------------------------------------------------------------------

def long_way():
    p, r = Raw("KettleLong"), random.Random(31)
    line = arch(*L, -0.02)
    n = round(LL / STEP)
    zs = [-k * STEP for k in range(n + 1)]
    for a, b in zip([START, *zs[1:]], zs[1:]):
        sheet(p, "kettle_shell", line, b, a, MID, bow=0.006)
        for s in (-1, 1):
            for y in (0.42, 0.84, 1.50, 1.90):
                long_(p, "kettle_shell", (s * L[0], y, b + 0.01), (s * L[0], y, a - 0.01), (-s, 0, 0), 0.020)
    for k, z in enumerate(zs):
        z = min(-0.03, max(z, -LL + 0.03))
        if k % 4:
            ring(p, z, line, 0.145, 0.040, "kettle_bare", MID, hole=0.036, pitch=0.27)
            continue
        # Every fourth is a heavy one, a box and not a web, with feet to it, and says how far in one is.
        prof = [(0.0, -0.10), (0.0, 0.10), (0.155, 0.10), (0.175, 0.08), (0.175, -0.08), (0.155, -0.10)]
        from dray import sweep
        sweep(p, "kettle_bare", line, z, prof, MID)
        for s in (-1, 1):
            loft(p, "kettle_bare", at(s * 1.19, 0.0, z, 0, -90), [(0.24, 0.30, 0.02, 0.0), (0.24, 0.30, 0.02, 0.014)], n=3)
            for e in (-1, 1):
                nut(p, at(s * 1.09, 0.014, z + e * 0.115), 0.012)
                nut(p, at(s * 1.17, 0.014, z + e * 0.125), 0.012)
            for y in (0.50, 1.40, 1.80):
                for e in (-1, 1):
                    nut(p, at(s * (L[0] - 0.175), y, z + e * 0.045, -90 * s, FACE), 0.012)
            if 0 < k < n:
                mark(p, at(s * (L[0] - 0.178), 1.62, z, -90 * s), f"at{round(-z)}", 0.075)
    planks(p, [-1.30, -0.46, 0.46, 1.30], [[START, *[-(k + 0.5) * STEP * 2 for k in range(10)], -LL], [START, *[-(k + 1) * STEP * 2 for k in range(9)], -LL]])
    # A wire at the foot of either side, clipped to each rib: warmed, it keeps ice off the floor. It is what WAYS on the plant's taps means.
    for s in (-1, 1):
        pts = [(s * (1.145 - 0.03 * (k % 2)), 0.125 + 0.006 * math.sin(k * 1.7), -0.10 - k * STEP / 2) for k in range(2 * n)] + [(s * 1.145, 0.125, -LL + 0.10)]
        p.pipe("bronze", pts, 0.0085, 0.2, 8)
        for z in zs[1:-1]:
            p.box("alu", at(s * 1.158, 0.125, z + 0.02), (0.034, 0.030, 0.016), 0.002)
        for z, d in ((-0.10, 1), (-LL + 0.10, -1)):
            shell(p, "cast_dark", at(s * 1.16, 0.125, z, -90 * s), (0.10, 0.09, 0.06), 0.012, 0.005)
        # And one to hold on by on either hand, on stalks from her ribs, worn bright.
        x = LW / 2 - 0.17
        p.pipe("kettle_bare", [(s * (L[0] - 0.002), 1.06, -0.35), (s * x, 1.06, -0.35), (s * x, 1.06, -LL + 0.35), (s * (L[0] - 0.002), 1.06, -LL + 0.35)], 0.023, 0.05, 16)
        for z in zs[1:-1]:
            p.box("kettle_bare", at(s * (x + 0.085), 1.06, z), (0.16, 0.040, 0.010), 0.002)
            p.lathe("kettle_bare", at(s * x, 1.06, z, 0, FACE), [(0.0235, -0.016), (0.031, -0.016), (0.031, 0.016), (0.0235, 0.016)], 16)
    # Along the crown: the great cold line in its jacket, two lesser ones, and a tray of cable.
    hold_ = lambda x, y, up_: [((x, y, z + 0.30), (0, 0, 1), (0, up_, 0)) for z in zs[1:-1:2]]
    run(p, [(-0.30, 2.19, START), (-0.30, 2.19, -LL)], 0.105, "lagging", 1.0, hold_(-0.30, 2.19, 0.305))
    # There was still water in it, and air and warmth round it, when it split here. What ran out is burst.py's.
    burst(p, (-0.30, 2.19), 0.105, -62, -9.74, -10.40, 0.052)
    run(p, [(0.00, 2.24, START), (0.00, 2.24, -LL)], 0.030, "copper", 2.0, hold_(0.0, 2.24, 0.255))
    run(p, [(0.13, 2.25, START), (0.13, 2.25, -LL)], 0.024, "pipe", 2.5, hold_(0.13, 2.25, 0.245))
    fit.tray(p, (0.45, 2.27, START - 0.01), (0.45, 2.27, -LL + 0.12), 0.26, 5, 8, out=(1, 0, 0), rest=0.026)
    for z in zs[1:-1]:
        for x in (0.33, 0.57):
            p.box("steel", at(x, 2.385, z + 0.03), (0.004, 0.22, 0.026), 0.001)
    shell(p, "cast_dark", at(0.45, 2.27, START - 0.04), (0.34, 0.13, 0.08), 0.02, 0.006)
    # The wall it all goes through at the far end is a hand and a half thick, and this is its near face.
    shell(p, "cast_dark", at(0.45, 2.275, -LL + 0.115), (0.36, 0.17, 0.08), 0.02, 0.006)
    for x, y, r_, out in ((-0.30, 2.19, 0.105, 0.150), (0.00, 2.24, 0.030, 0.052), (0.13, 2.25, 0.024, 0.044)):  # and a ring round each pipe there
        p.lathe("steel", at(x, y, -LL + 0.090, 0, FACE), [(out, -0.02), (out, 0.020), (out - 0.004, 0.024), (r_ + 0.014, 0.024), (r_ + 0.010, 0.060), (r_, 0.064)], 26)
    screws(p, at(0.45, 2.275, -LL + 0.155), [(a * 0.160, b * 0.066) for a in (-1, 1) for b in (-1, 1)], 0.007)
    # Lamps long dead, one to every heavy rib but one.
    for k in (2, 6, 14, 18):
        z = -k * STEP
        hung_lamp(p, at(0.86, 2.215, z, 90) @ at(0, 0, 0, 0, -38), 0.88, False)
        for e in (-1, 1):
            p.box("steel", at(0.93, 2.29, z + e * 0.30, 0, 0, -38), (0.030, 0.16, 0.004), 0.001)
    # By the mouth, where boots were kept: canvas on a frame, three pockets by three, a boot in most of them and no two the same way up.
    m = at(1.165, 0, -3 * STEP - 0.75, -90)
    for x in (-0.54, 0.54):
        p.pipe("alu", [m @ Vector(v) for v in ((x, 0.24, -0.142), (x, 0.24, 0.03), (x, 1.92, 0.03), (x, 1.92, -0.142))], 0.011, 0.03, 10)
        for y in (0.24, 1.92):  # its feet, on the plate behind
            p.lathe("alu", m @ at(x, y, -0.142, 0, FACE), [(0.030, -0.002), (0.030, 0.005), (0.014, 0.008), (0.011, 0.012)], 14)
    for y in (0.32, 0.86, 1.40, 1.88):
        p.pipe("alu", [m @ Vector((-0.54, y, 0.03)), m @ Vector((0.54, y, 0.03))], 0.009, None, 10)
    shell(p, "kettle_bag_old", m @ at(0, 1.10, 0.022), (1.07, 1.58, 0.006), 0.02, 0.002)
    for i in range(3):
        for j in range(3):
            x, y = -0.355 + 0.355 * i, 0.50 + 0.54 * j
            bag(p, m @ at(x, y, 0.024), 0.325, 0.30, 0.10, 40 + i * 3 + j, "kettle_bag_old", 0, 0.12)
            if (i, j) in ((1, 2), (2, 0)):
                continue
            t = r.uniform(-9, 9)
            loft(p, "rubber", m @ at(x, y + 0.02, 0.066, 0, -90 + r.uniform(-5, 5), 0) @ at(0, 0, 0, 0, 0, t), [(0.115, 0.10, 0.045, 0.0), (0.120, 0.11, 0.05, 0.12), (0.125, 0.115, 0.055, 0.24), (0.110, 0.10, 0.045, 0.25), (0.105, 0.095, 0.045, 0.20)], n=5)
            ribbon(p, [m @ Vector((x + a, y + 0.215, d)) for a, d in ((-0.062, 0.05), (-0.055, 0.115), (0.0, 0.130), (0.055, 0.115), (0.062, 0.05))], 0.026, "webbing", (0, 1, 0), 0.02)
    mark(p, m @ at(0.0, 1.985, 0.02), "boots", 0.075)
    # On the other side a drum of hose, half run out and brought back anyhow.
    m = at(-1.19, 1.36, -5 * STEP - 0.75, 90)
    p.lathe("kettle_rib", m @ at(0, 0, 0.10, 0, FACE), [(0, -0.09), (0.30, -0.09), (0.31, -0.085), (0.31, -0.075), (0.13, -0.070), (0.13, 0.070), (0.31, 0.075), (0.31, 0.085), (0.30, 0.09), (0.06, 0.09), (0.05, 0.10), (0, 0.10)], 40)
    p.lathe("rubber", m @ at(0, 0, 0.10, 0, FACE), [(0.13, -0.066), (0.222, -0.066), (0.222, 0.066), (0.13, 0.066)], 40)
    turns = [m @ Vector(((0.226 + 0.026 * t / 240) * math.cos(t * math.tau / 24), (0.226 + 0.026 * t / 240) * math.sin(t * math.tau / 24), 0.10 + 0.052 * math.sin(t * 0.13))) for t in range(240)]
    tail = [turns[-1] + (m.to_3x3() @ Vector(v)) for v in ((0.02, -0.12, 0.02), (0.00, -0.34, 0.03), (-0.06, -0.60, 0.05), (-0.16, -0.70, 0.05), (-0.24, -0.58, 0.02), (-0.24, -0.40, -0.02))]
    p.pipe("rubber", turns + tail, 0.0115, 0.0, 9)
    loft(p, "steel", aim(tail[-1], tail[-1] + Vector((0, 0.1, 0))) @ at(0, 0, 0, 0, -90), [(0.030, 0.030, 0.014, -0.02), (0.036, 0.036, 0.016, 0.03), (0.026, 0.026, 0.012, 0.05), (0.022, 0.022, 0.010, 0.16)], n=4)
    p.box("tag_red", at(*(tail[-1] + Vector((0.03, 0.055, 0)))), (0.05, 0.016, 0.07), 0.004)
    for a in (-1, 1):
        p.box("kettle_rib", m @ at(a * 0.10, 0, -0.03), (0.05, 0.60, 0.06), 0.004)
    mark(p, m @ at(0.0, 0.40, 0.0), "steam", 0.075)
    # What the one that kept it clear has done to it, stroke by stroke, always the same reach.
    for k, (s, y, z) in enumerate(((1, 1.18, -3.7), (-1, 0.62, -6.9), (1, 1.72, -9.7), (-1, 1.18, -19.6), (1, 0.62, -22.9), (-1, 1.72, -26.2))):
        mark(p, at(s * 1.30, y, z, -90 * s), f"scrape{1 + (k * 2) % 5}", r.uniform(0.30, 0.46), r.uniform(-16, 16))
    for k, (x, z, t) in enumerate(((0.12, -4.4, 78), (-0.84, -8.3, 96), (0.05, -13.9, 200), (0.82, -19.1, 101), (-0.10, -25.6, 55))):
        mark(p, at(x, 0.001, z, 0, -90), f"scrape{1 + (k * 3 + 1) % 5}", r.uniform(0.34, 0.50), t)
    # Frost only where the ice stood, z 10 to 18 in, and there along the ribs it held on by.
    for k, (s, y, z, d) in enumerate(((-1, 1.66, -10.5, 1), (1, 0.70, -12.0, -1), (-1, 0.80, -13.5, -1), (1, 1.70, -15.0, 1), (-1, 1.40, -16.5, 1), (1, 1.30, -18.0, -1))):
        creep(p, (s * (L[0] - 0.004), y, z + d * 0.055), (-s, 0, 0), (0, 0, d), 1 + k % 3, r.uniform(0.17, 0.26))
    mark(p, at(-1.30, 1.70, -0.75, 90), "coat", 0.20)
    mark(p, at(-1.30, 1.70, -9.75, 90), "toplant", 0.10)
    mark(p, at(1.30, 1.70, -21.75, -90), "tomess", 0.10)
    # Patched where something inside the plate gave, each plate cut from what there was.
    for s, y, z, w, h in ((1, 0.63, -8.3, 0.52, 0.30), (-1, 1.70, -15.8, 0.36, 0.28), (1, 1.70, -17.2, 0.62, 0.24), (-1, 0.62, -23.3, 0.44, 0.32)):
        m = at(s * (L[0] - 0.004), y, z, -90 * s)
        shell(p, "kettle_bare", m, (w, h, 0.010), 0.03, 0.003)
        for x in (-w / 2 + 0.035, 0, w / 2 - 0.035):
            for q in (-1, 1):
                nut(p, m @ at(x, q * (h / 2 - 0.035), 0.005, 0, FACE), 0.008)
    # Two of its blades, held by straps where it would come past them.
    for k in range(2):
        z = -12.6 - 0.24 * k
        p.pipe("alu", [(-1.255, 0.62, z), (-1.255, 1.86, z)], 0.013, None, 10)
        loft(p, "steel", at(-1.255, 0.62, z, 90, 90), [(0.030, 0.030, 0.01, -0.03), (0.034, 0.034, 0.012, 0.03), (0.10, 0.008, 0.002, 0.06), (0.15, 0.004, 0.001, 0.19)], n=2)
    for y in (0.95, 1.62):
        shell(p, "kettle_rib", at(-1.300, y, -12.72, 90), (0.44, 0.05, 0.016), 0.008, 0.003)
        ribbon(p, [(-1.290, y, -12.50), (-1.262, y, -12.55), (-1.236, y, -12.60), (-1.250, y, -12.72), (-1.236, y, -12.84), (-1.262, y, -12.89), (-1.290, y, -12.94)], 0.030, "webbing", (0, 1, 0), 0.03)
    for x, y, r_ in ((-0.30, 2.19, 0.105), (0.0, 2.24, 0.030), (0.13, 2.25, 0.024)):
        for z, d in ((START, -1), (-LL + 0.09, 1)):  # close, for the frame of the door is just under them
            p.lathe("steel", aim(Vector((x, y, z)), Vector((x, y, z + d * 0.01))), [(r_ + 0.028, -0.02), (r_ + 0.028, 0.010), (r_ + 0.024, 0.014), (r_ + 0.010, 0.014), (r_ + 0.006, 0.026), (r_ - 0.001, 0.030)], 24)
    return p


def through_plate(p, pipes, long, first=True):
    """A collar on every pipe where it comes in through the wall at either end of a room."""
    for x, y, r in pipes:
        for z, w in ((0.0, -1), (-long, 1))[0 if first else 1:]:
            collar(p, (x, y, z), (0, 0, w), r)


def burst(p, c, r, a, z0, z1, wide):
    """A pipe in a jacket, along z through c, split by what froze in it: from z0 to z1, on the side that lies at `a` degrees. The jacket is torn
    back in rags, what it was stuffed with stands out, and in the midst of that is the steel, opened like a pod."""
    q, n, way = random.Random(12), 26, math.radians(a)

    def on(t, off, out):
        g = way + off / r
        return Vector((c[0] + math.cos(g) * (r + out), c[1] + math.sin(g) * (r + out), z0 + (z1 - z0) * t))

    def gape(t):
        return max(0.0, math.sin(math.pi * t)) ** 0.6

    away = Vector((c[0] + math.cos(way) * 3, c[1] + math.sin(way) * 3, (z0 + z1) / 2))
    ragged = [[1 + 0.35 * noise.noise(Vector((k * 0.55, s * 7.0, 1.3))) + q.uniform(-0.10, 0.10) for k in range(n + 1)] for s in (0, 1)]
    ts = [k / n for k in range(n + 1)]
    lofted(p, "cast_dark", [[on(t, wide * gape(t) * u, 0.0012) for u in (-1.02, -0.6, 0.0, 0.6, 1.02)] for t in ts], False, away)
    for s in (-1, 1):
        rag = ragged[s > 0]
        # What the jacket holds, in tufts; and the jacket itself, bent back, with an inside and an outside to it.
        lofted(p, "fibre", [[on(t, s * wide * gape(t) * u, h * gape(t) * (0.8 + 0.4 * rag[k])) for u, h in ((0.52, 0.001), (0.66, 0.012), (0.84, 0.019), (1.06, 0.016))] for k, t in enumerate(ts)], False, away)
        curl = [(1.45, 0.002), (1.22, 0.010), (1.06, 0.022), (0.98, 0.036), (0.99, 0.046)]
        lofted(p, "lagging", [[on(t, s * wide * gape(t) * u * (1 if j < 2 else 0.9 + 0.1 * rag[k]), h * gape(t) * (rag[k] if j > 1 else 1)) for j, (u, h) in enumerate(curl)] for k, t in enumerate(ts)], False, on(0.5, s * wide * 6, 0.1))
        lofted(p, "fibre", [[on(t, s * wide * gape(t) * (u - 0.03) * (1 if j < 2 else 0.9 + 0.1 * rag[k]), (h - 0.002) * gape(t) * (rag[k] if j > 1 else 1)) for j, (u, h) in enumerate(curl[1:])] for k, t in enumerate(ts)], False, on(0.5, 0, 0.3))
        # The steel under it: a lip on either side of a black line.
        lofted(p, "kettle_bare", [[on(0.12 + 0.76 * t, s * wide * gape(t) * u, 0.002 + h * gape(t)) for u, h in ((0.56, 0.0), (0.40, 0.004), (0.24, 0.014), (0.17, 0.024), (0.13, 0.022))] for t in ts], False, on(0.5, s * wide, 0.3))


def mouth():
    """The far end of the long way: a frame, and nothing in it."""
    p = Raw("KettleMouth")
    w, h, c = 1.5, 1.88, 0.34  # low enough to go under the great pipe
    pierced(p, "kettle_shell", at(0, 0, 0), arch(1.40, 2.60, 0.54, -0.04), [moved(rounded(w, h, c, 8), 0, h / 2 + 0.05)], 0.18, 0)
    for s in (-1, 1):
        f = at(0, h / 2 + 0.05, s * 0.09, 0 if s > 0 else 180)
        bezel(p, "kettle_bare", f, (w + 0.28, h + 0.19, c + 0.10), (w - 0.02, h - 0.02, c - 0.01), 0.07, 0.012, n=8)
        bolted(p, f @ at(0, 0, 0.07), rounded(w + 0.18, h + 0.10, c + 0.06, 8), 0.24)
    return p


# --- where people slept --------------------------------------------------------------------------

def through(p, wide, holes, deep, foot=0.0):
    """A wall across, right to the sides, with a way through the middle of it, and a lip of bare metal to that on both faces."""
    _, h, c = WAY
    c = min(c, wide * 0.32)
    outline = arch(B[0] + 0.02, B[1] + 0.02, B[2], -0.02)
    for s in (-1, 1):
        q = at(0, 0, -deep / 2 + s * (deep / 2 - 0.05), 0 if s > 0 else 180)
        cut = [moved(rounded(wide, h, c, 7), 0, h / 2 + 0.06)] + [moved(rounded(a + 0.06, b + 0.06, 0.24, 7), x * s, y) for x, y, a, b in holes]
        pierced(p, "kettle_shell", q, outline, cut, 0.09, 0)
        f = q @ at(0, h / 2 + 0.06, 0.045)
        bezel(p, "kettle_bare", f, (wide + 0.30, h + 0.28, c + 0.13), (wide - 0.02, h - 0.02, c - 0.01), 0.07, 0.012, n=8)
        bolted(p, f @ at(0, 0, 0.07), rounded(wide + 0.20, h + 0.18, c + 0.08, 8), 0.22)
        for x, y, a, b in holes:
            g = q @ at(x * s, y, 0.045)
            bezel(p, "kettle_bare", g, (a + 0.24, b + 0.24, 0.34), (a, b, 0.22), 0.06, 0.012, n=7)
            bolted(p, g @ at(0, 0, 0.06), rounded(a + 0.15, b + 0.15, 0.29, 7), 0.20)
        for x in (-2.6, -1.75, 1.75, 2.6):  # stiffened, so that air on one side of it alone would not bow it
            if holes:
                continue
            skin(p, "kettle_shell", [[q @ Vector((x + u, y, 0.045 + v)) for u, v in ((-0.03, 0), (-0.016, 0.022), (0.016, 0.022), (0.03, 0))] for y in (0.10, 3.10)])
    return outline


def lined(p, zs, cloth, seed, skip=(), foot=0.32, high=2.30):
    """Ribs, plate and floor of a room, and its lining: a blanket to a bay up each side and round into the roof, laced to the ribs."""
    line = arch(*B, -0.02)
    for k, (a, b) in enumerate(zip(zs, zs[1:])):
        sheet(p, "kettle_shell", line, b, a, MID)
        for s in (-1, 1):
            for y in (0.30, 0.90, 1.50, 2.10, 2.65):
                long_(p, "kettle_shell", (s * B[0], y, b + 0.01), (s * B[0], y, a - 0.01), (-s, 0, 0))
        for x in (-2.3, -1.5, 0.75, 1.5, 2.3):
            long_(p, "kettle_shell", (x, B[1], b + 0.01), (x, B[1], a - 0.01), (0, -1, 0))
        long = abs(a - b) - 0.20
        for s in (-1, 1):
            if (s, k) in skip:
                continue
            o = Over(s, (a + b) / 2, *B)
            quilt(p, o, 0, foot + high / 2, long, high, seed + k * 2 + (s > 0), mat=cloth.get((s, k), "kettle_cloth"), tie=0.43, fat=0.052, z=-0.095, deep=DEEP, lining="kettle_lining", fine=1.3)
            for e in (-1, 1):
                x = e * (long / 2 - 0.006)
                lace(p, o @ Vector((x, foot + 0.06, -0.085)), o @ Vector((x, foot + high - 0.12, -0.085)), Vector((0, 0, s * e * 0.097)), seed=seed + k + e)
    for z in zs:
        end = z in (zs[0], zs[-1])
        ring(p, z + (0.05 if z == zs[-1] else -0.05 if z == zs[0] else 0), line, DEEP, 0.055, "kettle_rib", MID, hole=0.055, pitch=0.33)
        if not end:
            for s in (-1, 1):
                loft(p, "kettle_rib", at(s * 3.13, 0.0, z + 0.02, 0, -90), [(0.24, 0.20, 0.02, 0.0), (0.24, 0.20, 0.02, 0.012)], n=3)
                for a in (-0.08, 0.08):
                    for b in (-0.07, 0.07):
                        nut(p, at(s * 3.13 + a, 0.012, z + 0.02 + b), 0.012)
    for s in (-1, 1):
        skin(p, "alu", [[Vector((s * (B[0] - u), v, q)) for u, v in ((0, 0), (0.15, 0), (0.15, 0.005), (0.030, 0.005), (0.030, 0.11), (0, 0.11))][::s] for q in (zs[0], zs[-1])])


def beds():
    """Six cells once, three to a side. The walls between them were unbolted, and what is left of each is a track along the deck and one overhead."""
    p, r = Raw("AftBeds"), random.Random(12)
    W, H = old.W, old.H
    zs = [0.0, -2.0, -4.0, -6.0, -8.0, -10.0, -BEDS]
    lined(p, zs, {(-1, 1): "kettle_cloth_new", (1, 4): "kettle_cloth_old", (1, 0): "kettle_cloth_old", (-1, 5): "kettle_cloth_old", (1, 2): "kettle_cloth_new"}, 200)
    planks(p, [-3.24, -2.10, -1.02, 0.0, 1.02, 2.10, 3.24], [[0.0, -2.6, -6.6, -9.4, -BEDS], [0.0, -4.4, -7.8, -BEDS]])
    for s in (-1, 1):
        for k in (1, 2):
            z = -k * CELL
            # The tracks, with the holes the bolts came out of, and the line the wall kept clean.
            for y, d in ((0.003, 1), (H - 0.03, -1)):
                for e in (-1, 1):
                    p.box("steel", at(s * (W / 2 - 1.12), y + d * 0.018, z + e * 0.046), (1.95, 0.036, 0.005), 0.001)
                p.box("steel", at(s * (W / 2 - 1.12), y, z), (1.95, 0.006, 0.096), 0.001)
                for i in range(6):
                    p.lathe("shadow", at(s * (W / 2 - 0.35 - i * 0.31), y + d * 0.0034, z, 0, 0 if d > 0 else 180), [(0.013, 0.0), (0, 0.0)], 12)
            for y in (0.34, 2.28):  # what the slings are made fast to
                p.pipe("steel", [(s * (W / 2 - 0.02), y, z), (s * (W / 2 - 2.05), y, z)], 0.007, None, 8)
            p.pipe("alu", [(s * (W / 2 - 2.05), 0.0, z), (s * (W / 2 - 2.05), H, z)], 0.026, None, 18)
            for y in (0.006, H - 0.03):
                p.lathe("alu", at(s * (W / 2 - 2.05), y, z), [(0, -0.008), (0.062, -0.008), (0.062, 0.008), (0.032, 0.012), (0.027, 0.03)] if y < 1 else [(0.027, -0.03), (0.032, -0.012), (0.062, -0.008), (0.062, 0.008), (0, 0.008)], 20)
        # Along each side under the roof, the trunk the warmth came out of, a mouth to each cell.
        x = s * 2.52
        loft(p, "skin_pale", at(x, 2.86, -0.10, 180), [(0.30, 0.20, 0.02, 0.0), (0.30, 0.20, 0.02, BEDS - 0.20)], n=3)
        for q in range(1, 6):
            loft(p, "alu", at(x, 2.86, -q * 2.0 + 0.10), [(0.34, 0.24, 0.03, 0.0), (0.34, 0.24, 0.03, 0.010)], n=3)
        for k in range(3):
            louvres(p, at(x, 2.759, -(k + 0.5) * CELL, 90, 90), 1.30, 0.20, 5, "cast_dark")
            mark(p, at(x - s * 0.151, 2.86, -(k + 0.5) * CELL + 0.75, -90 * s), f"cell{(k * 2) + (1 if s < 0 else 2)}", 0.095)
        for z, d in ((-0.06, -1), (-BEDS + 0.06, 1)):
            loft(p, "skin_pale", at(x, 2.86, z + d * 0.02), [(0.40, 0.26, 0.02, -0.02), (0.40, 0.26, 0.02, 0.02)], n=3)
    # The great cold line and the warm one from the plant side by side, with a branch from the warm one to each trunk.
    zc = [z for z in zs[1:-1]]
    run(p, [(-0.24, 2.83, 0.0), (-0.24, 2.83, -BEDS)], 0.105, "lagging", 1.0, [((-0.24, 2.83, z + 0.4), (0, 0, 1), (0, 0.38, 0)) for z in zc])
    run(p, [(0.20, 2.84, 0.0), (0.20, 2.84, -BEDS)], 0.075, "lagging", 1.0, [((0.20, 2.84, z + 0.4), (0, 0, 1), (0, 0.37, 0)) for z in zc])
    for k in range(3):
        z = -(k + 0.5) * CELL
        run(p, [(0.24, 2.84, z), (0.60, 2.84, z), (2.38, 2.84, z)], 0.022, "copper", 0.9, [((1.5, 2.84, z), (1, 0, 0), (0, 0.37, 0))], 0.05)
        run(p, [(0.18, 2.88, z - 0.2), (0.12, 3.02, z - 0.2), (-0.62, 3.02, z - 0.2), (-0.72, 2.84, z - 0.2), (-2.38, 2.84, z - 0.2)], 0.022, "copper", 0.9, [((-1.5, 2.84, z - 0.2), (1, 0, 0), (0, 0.37, 0))], 0.05)
        for s, dz in ((1, 0.0), (-1, -0.2)):
            collar(p, (s * 2.368, 2.84, z + dz), (-s, 0, 0), 0.024)
    # A rail either side of the way down the middle, high up, where a hand would want it.
    for s in (-1, 1):
        a, b = -0.32, -BEDS + 0.32
        p.pipe("kettle_bare", [(s * 0.94, 3.20, a), (s * 0.94, 2.28, a), (s * 0.94, 2.28, b), (s * 0.94, 3.20, b)], 0.020, 0.06, 14)
        for z in (-4.03, -8.03):
            p.pipe("steel", [(s * 0.94, 2.28, z), (s * 0.94, 2.98, z)], 0.014, None, 10)
            p.lathe("steel", at(s * 0.94, 2.28, z, 0, FACE), [(0.0205, -0.016), (0.028, -0.016), (0.028, 0.016), (0.0205, 0.016)], 14)
    for x, z in ((-1.55, -2.0), (1.55, -6.0), (-1.55, -10.0)):
        hung_lamp(p, at(x, 2.93, z + 0.9, 90), 1.20, False)
        for e in (-1, 1):
            p.box("steel", at(x, 3.07, z + 0.9 + e * 0.43), (0.030, 0.30, 0.004), 0.001)
    # Frost on the roof's bare plate, over where people breathed.
    for k in range(9):
        rime(p, at(r.uniform(-2.0, 2.0), B[1] - 0.004, -r.uniform(0.6, 11.4), 0, 90), 1 + k % 4, r.uniform(0.6, 0.95), k * 47)
    through_plate(p, ((-0.24, 2.83, 0.105), (0.20, 2.84, 0.075)), BEDS)
    for x, z, n, t in ((0.5, -1.4, 1, 80), (-0.4, -4.6, 2, 95), (0.3, -8.9, 1, 60)):
        mark(p, at(x, 0.001, z, 0, -90), f"drag{n}", 0.55, t)
    return p


def partition():
    """Between the sleeping places and the plant's room, 0.4 thick. Its front looks along +z."""
    p = Raw("AftPartition")
    through(p, 1.2, [], 0.4)
    # Hooks beside the way, and on two of them what nobody came back for: a cap, and a mug on a cord.
    shell(p, "skin_white", at(1.66, 1.86, 0.008), (1.30, 0.09, 0.016), 0.012, 0.004)
    for i in range(4):
        x = 1.15 + 0.34 * i
        p.pipe("steel", [(x, 1.86, 0.014), (x, 1.84, 0.075), (x, 1.90, 0.095)], 0.007, 0.02, 10)
    mark(p, at(-1.35, 1.72, 0.0), "names", 0.50, 1.0)
    mark(p, at(0, 2.42, 0.0), "quiet", 0.11)
    return p


def sack(p, w, h, mat, flap, seed):
    """A bag somebody slept in, hung up by its corners, its back to z 0: two blankets sewn together, wide at the shoulders, soft, and still in the shape
    of being got out of. `flap`: how much of the front is laid back."""
    q = Vector((seed * 1.7, seed * 0.9, 0.4))
    nu, nv, foot = 15, 44, 0.36
    across_ = [math.sin((k / nu - 0.5) * math.pi) * 0.5 * (0.6 + 0.4 * abs(k / nu - 0.5) * 2) for k in range(nu + 1)]
    lo = 0.52

    def half(v):
        return w / 2 * (0.74 + 0.26 * math.sin(min(1.0, v * 1.4) * math.pi / 2)) * (1 - 0.30 * max(0.0, (v - 0.86) / 0.14) ** 2) * (1 - 0.10 * max(0.0, 0.05 - v) / 0.05)

    def on(u, b, front):
        a = across_[u] / across_[-1]
        x, y = a * half(b), foot + b * h
        round_ = max(0.0, 1 - a * a) ** 0.55 * max(0.0, 1 - (2 * b - 1) ** 10) ** 0.5
        seam = abs(math.sin(math.pi * b * h / 0.21)) ** 0.45  # sewn across every hand and a half
        fold = noise.noise(Vector((x * 7, y * 2.2, 1)) + q) * 0.030 + noise.noise(Vector((x * 17, y * 6, 4)) + q) * 0.012
        sag = 0.030 * math.sin(math.pi * (a + 1) / 2) * max(0.0, b - 0.9) / 0.1
        return Vector((x, y - sag, 0.004 + 0.012 * round_ + (0.0 if not front else round_ * ((0.080 + 0.055 * math.sin(b * 2.6)) * (0.80 + 0.20 * seam) + fold))))

    turn = 0.020  # how tightly it is turned over, where it is laid open

    def spot(u, v, front):
        b = v / nv
        far = (b - flap) * h
        if not front or far <= 0:
            return on(u, b, front)
        c = on(u, flap, True)
        if far < turn * math.pi:
            t = far / turn
            return c + Vector((0, turn * math.sin(t), turn * (1 - math.cos(t))))
        c = on(u, flap - (far - turn * math.pi) * 0.86 / h, True)  # and hangs down over the rest of itself
        c.x *= 1.03
        c.z += turn * 2 + 0.010 * math.sin(c.x * 34 + seed) + noise.noise(Vector((c.x * 9, c.y * 5, 8)) + q) * 0.022
        return c

    for front, cloth in ((False, "sling_inner"), (True, mat)):
        slot, edge, inner = p._slot(cloth), p._slot("binding"), p._slot("sling_inner")
        rows = [[p.bm.verts.new(spot(i, j, front)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                over = front and (j / nv - flap) * h > turn * 1.2  # its other side is out
                ring_ = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][::-1 if over else 1]
                f = p.bm.faces.new([rows[b][a] for a, b in ring_])
                f.material_index, f.smooth = edge if i in (0, nu - 1) or (front and j == nv - 1) else inner if over else slot, True
                p.lay(f, [((across_[a]) * w * 1.1 * (-1 if over else 1), b * h / nv) for a, b in ring_])
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + f.normal))
    if front:
        # Laced up the middle of what is still shut.
        shut = [spot(nu // 2, j, True).lerp(spot(nu // 2 + 1, j, True), 0.5) for j in range(2, int(nv * min(flap - 0.02, 0.93)), 3)]
        p.pipe("kettle_cord", [c + Vector((0.022 * (1 if k % 2 else -1), 0, 0.005)) for k, c in enumerate(shut)], 0.0030, 0.006, 5)
        for k, c in enumerate(shut):
            p.lathe("steel", at(c.x + 0.022 * (1 if k % 2 else -1), c.y, c.z + 0.001, 0, FACE), [(0.003, 0), (0.008, 0), (0.008, 0.002), (0.003, 0.002)], 8)
    return spot


def pillow(p, m, w, h, deep, seed, mat):
    """Four seams and what was to hand sewn up in them, with the dent still in it."""
    q, nu, nv = Vector((seed * 1.3, seed * 0.7, 2.0)), 14, 10
    slot, edge = p._slot(mat), p._slot("binding")

    def spot(i, j):
        a, b = math.sin((i / nu - 0.5) * math.pi), math.sin((j / nv - 0.5) * math.pi)
        up_ = (max(0.0, 1 - a ** 4) * max(0.0, 1 - b ** 4)) ** 0.5
        dent = 0.45 * math.exp(-((a * 1.8) ** 2 + (b * 1.5) ** 2))
        n = noise.noise(Vector((a * 3.0, b * 2.2, 1)) + q) * 0.35 + noise.noise(Vector((a * 7, b * 5, 5)) + q) * 0.13
        return m @ Vector((a * w / 2 * (1 - 0.07 * (1 - b * b)), b * h / 2 * (1 - 0.13 * (1 - a * a)), 0.004 + deep * up_ * (1 - dent + n)))
    rows = [[p.bm.verts.new(spot(i, j)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            f.material_index, f.smooth = edge if i in (0, nu - 1) or j in (0, nv - 1) else slot, True
            p.lay(f, [(a * w / nu, b * h / nv) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            f.normal_update()
            p.inward.append((f, f.calc_center_median() + f.normal))


def sling(name, w, h, flap=1.0, seed=1, cloth="sling_cloth"):
    """One of sixty, run up out of blankets and strap: a back, a front laced to it, a pillow, and a strap at each corner to the wires."""
    p, r = Raw(name), random.Random(seed)
    spot = sack(p, w, h, cloth, flap, seed)
    if flap < 1.0:
        if name == "SlingLeft":  # the pillow slid down into it, and a jersey went over the top
            pillow(p, at(-w * 0.09, 0.36 + h * 0.835, 0.030, 0, 6, -19), w * 0.58, h * 0.125, 0.085, seed + 60, "kettle_cloth_new")
            ribbon(p, [Vector((w * x, 0.36 + h * y, z)) for x, y, z in ((0.20, 0.60, 0.050), (0.22, 0.80, 0.030), (0.21, 0.97, 0.030), (0.20, 1.005, 0.010), (0.20, 0.97, -0.012))], 0.20, "sling_inner", (1, 0, 0), 0.05)
        else:
            pillow(p, at(w * 0.03, 0.36 + h * 0.885, 0.012, 0, 0, 5), w * 0.66, h * 0.13, 0.075, seed + 60, "hold_cloth_old")
    for s in (-1, 1):
        for v, dy in ((43, 0.13), (1, -0.05)):
            c = spot(0 if s < 0 else 15, v, False)
            e = Vector((c.x * 1.06, c.y + dy, 0.02))
            ribbon(p, [c + Vector((-s * 0.03, -dy * 0.5, 0.012)), c + Vector((0, 0, 0.014)), e, e + Vector((0, dy * 0.12, 0.012)), e + Vector((0, -dy * 0.1, 0.022))], 0.026, "webbing", (1, 0, 0), 0.03)
    if flap >= 1.0:  # a strap round it, so that whoever was in it did not drift
        ribbon(p, [Vector((x, 0.36 + h * 0.46, z)) for x, z in ((-w * 0.505, 0.0), (-w * 0.47, 0.085), (-w * 0.25, 0.158), (0, 0.176), (w * 0.25, 0.158), (w * 0.47, 0.085), (w * 0.505, 0.0))], 0.042, "webbing", (0, 1, 0), 0.03)
        buckle(p, at(w * 0.16, 0.36 + h * 0.46, 0.176, 12), 0.042)
    k = {"Sling": 1, "SlingOpen": 2, "SlingSmall": 3, "SlingLeft": 3, "SlingLeast": 1}[name]
    mark(p, at(-w * 0.12, 0.36 + h * (0.66 if flap >= 1 else 0.40), 0.17), f"tape{k}", 0.042, r.uniform(-4, 4))
    return p


# --- the plant's room ----------------------------------------------------------------------------

def book(p, m, w, h, one, two):
    """A book lying open: boards, and a heap of leaves to either side that rises out of the gutter and falls away to the edge. x across, y up the page."""
    for s, says, fat in ((-1, one, 0.020), (1, two, 0.012)):
        shell(p, "crew_pad", m @ at(s * (w / 2 + 0.004), 0, 0.0015), (w + 0.004, h + 0.012, 0.003), 0.003, 0.001)
        top = [(0.0, 0.004), (0.006, 0.55 * fat + 0.004), (0.022, 0.95 * fat + 0.004), (0.050, 1.0 * fat + 0.004), (0.60 * w, 0.82 * fat + 0.004), (w - 0.004, 0.66 * fat + 0.004)]
        line = [(x, z) for x, z in top] + [(w - 0.004, 0.0032), (0.0, 0.0032)]
        skin(p, "paper", [[m @ Vector((s * x, y, z)) for x, z in (line if s > 0 else line[::-1])] for y in (h / 2 - 0.003, -h / 2 + 0.003)], ends=True)
        for k in range(3):  # leaves that do not lie quite with the rest
            z = 0.003 + 0.66 * fat * (0.3 + 0.28 * k)
            p.box("paper", m @ at(s * (w - 0.004 + 0.0012 * k), 0.002 * k, z), (0.006, h - 0.008, 0.0009), 0)
        fall = math.degrees(math.atan2(0.18 * fat, 0.60 * w - 0.05))
        mark(p, m @ at(s * (0.05 + 0.60 * w) / 2, 0.012, 0.91 * fat + 0.0046, s * fall), says, h * 0.62)
    ribbon(p, [m @ Vector((0.05 + 0.02 * math.sin(t * 2.1), y, z)) for t, (y, z) in enumerate(((h / 2 - 0.02, 0.0175), (0.0, 0.0172), (-h / 2 + 0.01, 0.0172), (-h / 2 - 0.02, 0.010), (-h / 2 - 0.05, 0.002)))], 0.008, "tag_red", m.to_3x3() @ Vector((1, 0, 0)), 0.02)


def shut_book(p, m, w, h, fat):
    """And one lying shut: two boards that stand out past the leaves, a round back, and a strap to keep it on the bench."""
    for z in (0.002, fat - 0.002):
        shell(p, "crew_pad", m @ at(0.004, 0, z), (w, h, 0.004), 0.003, 0.001)
    p.box("paper", m @ at(0.0, 0, fat / 2), (w - 0.012, h - 0.012, fat - 0.008), 0.001)
    turn = [(-w / 2 + 0.006 - 0.011 * math.sin(t * math.pi / 6), fat / 2 - (fat / 2) * math.cos(t * math.pi / 6)) for t in range(7)]
    skin(p, "crew_pad", [[m @ Vector((x, y, z)) for x, z in [*turn, *[(x + 0.004, z) for x, z in reversed(turn)]]] for y in (-h / 2, h / 2)], ends=True)
    ribbon(p, [m @ Vector((x, 0.03, z)) for x, z in ((-w / 2 - 0.07, 0.002), (-w / 2 - 0.012, fat * 0.8), (-w / 2 + 0.02, fat + 0.002), (w / 2 - 0.01, fat + 0.002), (w / 2 + 0.012, fat * 0.8), (w / 2 + 0.07, 0.002))], 0.022, "webbing", m.to_3x3() @ Vector((0, 1, 0)), 0.03)
    for x in (-w / 2 - 0.066, w / 2 + 0.066):
        nut(p, m @ at(x, 0.03, 0.004, 0, FACE), 0.007)


def plant_room():
    p, r = Raw("AftPlant"), random.Random(7)
    zs = [0.0, -PLANT / 3, -2 * PLANT / 3, -PLANT]
    # The plant's own side is bare plate, for pipes to stand off from. The other is lined over a bench.
    lined(p, zs, {(1, 0): "kettle_cloth_old", (1, 2): "kettle_cloth_new"}, 260, skip=((-1, 0), (-1, 1), (-1, 2), (1, 1), (1, 2)))
    for k in (1, 2):
        o = Over(1, (zs[k] + zs[k + 1]) / 2, *B)
        quilt(p, o, 0, 2.06, 2.10, 1.22, 270 + k, mat="kettle_cloth" if k == 1 else "kettle_cloth_new", tie=0.43, fat=0.052, z=-0.095, deep=DEEP, lining="kettle_lining", fine=1.3)
    planks(p, [-3.24, -2.10, -1.02, 0.0, 1.02, 2.10, 3.24], [[0.0, -2.4, -4.9, -PLANT], [0.0, -3.6, -PLANT]])
    # The bench: a steel top on a frame bolted between two ribs, with cases strapped in under it. A tool that is not tied here is lost.
    z0, z1 = -2.36, -PLANT + 0.03
    mid, long = (z0 + z1) / 2, z0 - z1
    m = at(3.04, 0, mid, -90)
    loft(p, "steel", m @ at(0, 1.185, 0.11, 0, -90), [(long - 0.02, 0.40, 0.01, 0.0), (long, 0.42, 0.012, 0.004), (long, 0.42, 0.012, 0.026), (long - 0.02, 0.40, 0.01, 0.030)], n=3)
    for y in (0.10, 1.15):
        p.box("kettle_rib", m @ at(0, y, 0.285), (long, 0.05, 0.030), 0.003)
    for k in range(6):
        x = -long / 2 + 0.02 + k * (long - 0.04) / 5
        p.box("kettle_rib", m @ at(x, 0.60, 0.285), (0.04, 1.10, 0.034), 0.003)
        p.box("kettle_rib", m @ at(x, 1.14, 0.09), (0.03, 0.05, 0.40), 0.003)
        nut(p, m @ at(x, 0.10, 0.301, 0, FACE), 0.009)
    for k in range(5):
        x = -long / 2 + 0.02 + (k + 0.5) * (long - 0.04) / 5
        for j, (y, high) in enumerate(((0.385, 0.50), (0.875, 0.42))):
            if (k, j) == (3, 1):
                for d in (-0.2, 0.2):
                    ribbon(p, [m @ Vector((x + d, y + v, 0.285 - 0.03 * (1 - (v / 0.21) ** 2))) for v in (-0.21, 0, 0.21)], 0.034, "webbing", (0, 0, 1), 0.05)
                continue
            bag(p, m @ at(x, y, 0.02), 0.86, high, 0.255, 80 + k * 2 + j, ("kettle_bag", "kettle_bag_old", "kettle_bag")[(k + j) % 3], 2)
            mark(p, m @ at(x - 0.26, y + high / 2 - 0.10, 0.27), f"kit{k * 2 + j + 1}", 0.032)
    # On it: a vice, a board of levels for the lines, the two books the plant was minded by.
    v = m @ at(0.95, 1.215, 0.12, 38)
    p.lathe("cast_dark", v, [(0, 0), (0.085, 0), (0.085, 0.012), (0.060, 0.018), (0.052, 0.030), (0, 0.030)], 28)  # it turns on this
    for a in range(4):
        nut(p, v @ at(0.070 * math.cos(a * 1.57 + 0.4), 0.013, 0.070 * math.sin(a * 1.57 + 0.4)), 0.008)
    loft(p, "kettle_rib", v @ at(0, 0.028, -0.035, 0, -90), [(0.10, 0.12, 0.03, 0.0), (0.08, 0.09, 0.02, 0.035), (0.13, 0.075, 0.012, 0.070), (0.13, 0.060, 0.010, 0.115)], n=3)  # the jaw that stands
    loft(p, "kettle_rib", v @ at(0, 0.052, 0.020), [(0.050, 0.050, 0.008, -0.06), (0.050, 0.050, 0.008, 0.075)], n=2)  # the slide
    loft(p, "kettle_rib", v @ at(0, 0.030, 0.080, 0, -90), [(0.075, 0.045, 0.012, 0.0), (0.130, 0.050, 0.012, 0.050), (0.130, 0.040, 0.010, 0.113)], n=3)  # and the one that comes to it
    for z in (0.004, 0.052):
        p.box("steel", v @ at(0, 0.122, z), (0.128, 0.034, 0.010), 0.002)
    p.pipe("steel", [v @ Vector((0, 0.052, 0.095)), v @ Vector((0, 0.052, 0.150))], 0.012, None, 14)
    p.lathe("steel", v @ at(0, 0.052, 0.140, 0, FACE), [(0, -0.012), (0.019, -0.012), (0.019, 0.012), (0, 0.012)], 16)
    grip = [v @ Vector((-0.075, -0.004, 0.140)), v @ Vector((0.075, 0.108, 0.140))]
    p.pipe("steel", grip, 0.0055, None, 10)
    for a, b_ in (grip, grip[::-1]):
        p.lathe("steel", aim(a, b_), [(0, -0.008), (0.009, -0.006), (0.011, 0.0), (0.009, 0.006), (0, 0.008)], 12)
    # The board stands on two feet of its own at the back of the bench, clear before the quilt.
    b = m @ at(-1.25, 1.50, 0.020)
    for x in (-0.46, 0.46):
        p.box("kettle_rib", b @ at(x, -0.145, -0.006), (0.040, 0.270, 0.012), 0.002)
        p.box("kettle_rib", b @ at(x, -0.280, -0.030), (0.040, 0.008, 0.060), 0.002)
        nut(p, b @ at(x, -0.276, -0.036), 0.007)
    shell(p, "skin_pale", b @ at(0, 0, 0.03), (1.16, 0.46, 0.06), 0.02, 0.006)
    screws(p, b @ at(0, 0, 0.06), [(a * 0.55, c * 0.20) for a in (-1, 0, 1) for c in (-1, 1)], 0.007)
    for k in range(6):
        fit.gauge(p, b @ at(-0.45 + 0.13 * k, 0.03, 0.06), 0, 0.26)
    for k in range(5):
        p.lathe("cast_dark", b @ at(0.33 + 0.10 * (k % 3) - 0.05 * (k // 3), 0.08 - 0.15 * (k // 3), 0.06, 0, FACE), [(0.020, 0), (0.020, 0.005), (0.012, 0.007), (0.010, 0.026), (0, 0.028)], 12)
    mark(p, b @ at(-0.125, -0.165, 0.061), "levels", 0.040)
    mark(p, b @ at(0.0, 0.205, 0.061), "minded", 0.040)
    loom(p, [b @ Vector(q) for q in ((0.30, -0.10, -0.012), (0.30, -0.20, -0.034), (0.30, -0.29, -0.036))], 5, 3, 0.02, (0.006, 0.010), tie=0.2)
    # The log lies open on a rest that leans it toward whoever is on watch.
    stand_ = m @ at(0.02, 1.330, 0.085, 5, -48)
    shell(p, "alu", stand_ @ at(0, 0, -0.004), (0.40, 0.27, 0.006), 0.01, 0.002)
    p.box("alu", stand_ @ at(0, -0.134, 0.010), (0.40, 0.004, 0.030), 0.001)
    for s in (-1, 1):
        p.pipe("alu", [stand_ @ Vector((s * 0.16, 0.09, -0.008)), m @ Vector((0.02 + s * 0.16, 1.218, -0.02))], 0.006, None, 10)
        p.pipe("alu", [stand_ @ Vector((s * 0.16, -0.125, -0.008)), m @ Vector((0.02 + s * 0.16, 1.218, 0.172))], 0.006, None, 10)
    book(p, stand_, 0.19, 0.25, "log", "log2")
    shut_book(p, m @ at(0.46, 1.215, 0.13, -11, -90), 0.20, 0.27, 0.042)
    # The plant's side: what the pipes stand off from is stiffened, and there is a rail to hang on by while one works at the taps.
    grab_rail(p, at(-2.96, 0.95, -1.05, 90), 1.6, "kettle_bare", 0.09)
    for y in (0.95,):
        for z in (-0.35, -1.75):
            p.box("kettle_rib", at(-3.10, y, z), (0.30, 0.09, 0.05), 0.004)
    # Overhead: the cold line, a tray, two lamps that are dead.
    run(p, [(-0.24, 2.83, 0.0), (-0.24, 2.83, -PLANT)], 0.105, "lagging", 1.0, [((-0.24, 2.83, z + 0.4), (0, 0, 1), (0, 0.38, 0)) for z in zs[1:-1]])
    run(p, [(0.20, 2.84, 0.0), (0.20, 2.84, -3.2), (-0.60, 2.96, -3.2), (-2.86, 2.96, -3.2), (-2.86, 2.60, -3.2), (-3.26, 2.60, -3.2)], 0.075, "lagging", 1.0, [((0.20, 2.84, -1.93), (0, 0, 1), (0, 0.37, 0)), ((-1.8, 2.96, -3.2), (1, 0, 0), (0, 0.25, 0))])
    collar(p, (-3.262, 2.60, -3.2), (1, 0, 0), 0.08)
    through_plate(p, ((-0.24, 2.83, 0.105),), PLANT)
    collar(p, (0.20, 2.84, 0.0), (0, 0, -1), 0.075)
    for z in (-0.04, -PLANT + 0.04):
        shell(p, "cast_dark", at(0.72, 2.86, z), (0.36, 0.14, 0.08), 0.02, 0.006)
    fit.tray(p, (0.72, 2.86, -0.03), (0.72, 2.86, -PLANT + 0.03), 0.26, 12, 8, out=(1, 0, 0), rest=0.026)
    for z in zs[1:-1]:
        for x in (0.60, 0.84):
            p.box("steel", at(x, 3.03, z + 0.06), (0.004, 0.32, 0.030), 0.001)
    for z in (-1.3, -5.2):
        hung_lamp(p, at(1.65, 2.93, z, 90), 1.20, False)
        for e in (-1, 1):
            p.box("steel", at(1.65, 3.07, z + e * 0.43), (0.030, 0.30, 0.004), 0.001)
    # And the one that has burned over the plant all this while: its glass is the game's own.
    hung_lamp(p, at(-2.825, 2.693, -4.1, 90), 1.20, False)
    for e in (-1, 1):
        p.box("steel", at(-2.825, 2.95, -4.1 + e * 0.43), (0.030, 0.53, 0.004), 0.001)
    mark(p, at(-3.24, 2.10, -1.15, 90), "never", 0.26)
    for x, z, n, t in ((-1.6, -4.4, 1, 80), (-1.2, -5.6, 2, 5), (0.4, -1.4, 2, 95), (1.9, -4.2, 1, 90)):
        mark(p, at(x, 0.001, z, 0, -90), f"drag{n}", 0.55, t)
    return p


def gate():
    """Between the plant's room and the hold: the way through, and a window to each side of it, for whoever minded the plates."""
    p = Raw("AftGate")
    holes = [(-old.SIDE, 1.52, *old.SEES), (old.SIDE, 1.52, *old.SEES)]
    through(p, 1.0, holes, 0.4)
    for x, y, a, b in holes:
        pierced(p, "kettle_glass", at(x, y, -0.2), rounded(a + 0.04, b + 0.04, 0.22, 7), [], 0.03, 0)
        bezel(p, "kettle_rib", at(x, y, -0.35), (a + 0.12, b + 0.12, 0.26), (a + 0.02, b + 0.02, 0.22), 0.30, 0.006, n=7)
    shell(p, "kettle_rib", at(0, 2.62, 0.015), (2.3, 0.30, 0.030), 0.03, 0.006)  # a plate over the way, for the words
    screws(p, at(0, 2.62, 0.030), [(a * 1.09, c * 0.10) for a in (-1, 1) for c in (-1, 1)], 0.010)
    mark(p, at(0.88, 1.62, 0.0), "gate", 0.15)
    return p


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


def ticker():
    """The plant, and what carries it and its lines the last hand's breadth to her side, which is ribs deep behind them."""
    bezel_, old.bezel = old.bezel, lambda *a, **k: None  # it had a frame with round corners, that stood on them
    p = kept(old.ticker)
    old.bezel = bezel_
    back, front, wide, foot, top = -0.245, 0.46, 1.03, 0.11, 2.74
    # A case of folded plate, square, on a plinth that is bolted down; and in front of it the ring the plant was slid in through.
    pierced(p, "plant_case", at(0, (foot + top) / 2, (front + back) / 2), rounded(wide * 2, top - foot, 0.030, 3), [moved(rounded(1.50, 2.18, 0.26, 8), 0, 1.36 - (foot + top) / 2)], front - back, 0.006)
    bezel(p, "kettle_bare", at(0, 1.36, front - 0.10), (1.70, 2.38, 0.36), (1.42, 2.10, 0.22), 0.118, 0.006, n=8)
    bolted(p, at(0, 1.36, front + 0.018), rounded(1.60, 2.28, 0.31, 8), 0.24, 0.013)
    p.box("kettle_rib", at(0, foot / 2, (front + back) / 2 - 0.012), (wide * 2 - 0.05, foot + 0.004, front - back - 0.024), 0.002)  # set back, a toe's depth
    p.box("steel", at(0, 0.005, front + 0.030), (wide * 2 + 0.10, 0.010, 0.13), 0.002)
    for k in range(7):
        nut(p, at((k - 3) * 0.33, 0.010, front + 0.062), 0.013)
    for s in (-1, 1):
        p.box("steel", at(s * (wide + 0.018), 0.005, (front + back) / 2), (0.09, 0.010, front - back), 0.002)
        for z in (-0.10, 0.12, 0.34):
            nut(p, at(s * (wide + 0.036), 0.010, z), 0.013)
        screws(p, at(s * wide, (foot + top) / 2, (front + back) / 2, 90 * s), [(a * 0.31, b * 1.24 / 3) for a in (-1, 1) for b in (-3, -1, 1, 3)], 0.008)  # the sides come off
    screws(p, at(0, (foot + top) / 2, front), [(a * 0.985, b * 1.26 / 4) for a in (-1, 1) for b in range(-4, 5, 2)], 0.008)
    collar(p, (wide, 0.30, 0.18), (1, 0, 0), 0.034)
    mark(p, at(-0.60, 0.20, front + 0.0004), "scuff1", 0.17, 4)
    mark(p, at(0.42, 0.185, front + 0.0004), "scuff2", 0.12, -3)
    back = -0.235
    a, b = old.BOARD
    x = -b + 0.36 + old.PX
    p.pipe("lagging", [(x, 2.36, -0.04), (x, 2.36, back - 0.02)], 0.062, None, 22)
    collar(p, (x, 2.36, back), (0, 0, 1), 0.062)
    x = -b + 0.29 + old.PX
    p.pipe("steel", [(x, 0.30, 0.18), (x + 0.16, 0.30, 0.18), (x + 0.16, 0.30, back - 0.02)], 0.034, 0.08, 18)
    collar(p, (x + 0.16, 0.30, back), (0, 0, 1), 0.034)
    for z, r in ((a, 0.060), (b, 0.042)):
        x = -z + old.PX
        for s in (-1, 1):
            p.pipe("lagging" if s > 0 else "steel", [(x, 1.34 + s * 0.70, -0.04), (x, 1.34 + s * 0.70, back - 0.02)], r * (1.15 if s > 0 else 1.0), None, 20)
            for e in (-1, 1):
                p.box("kettle_rib", at(x + e * 0.28, 1.34 + s * 0.60, back / 2), (0.05, 0.05, -back + 0.02), 0.003)
    return p


# --- the hold ------------------------------------------------------------------------------------

def big(p, m, wide, high, seed, mat=None, fine_=2.6):
    """One of the great blankets of the hold, as long as a person twice over, tied down by a strap's breadth of studs."""
    q = random.Random(seed)
    quilt(p, m, 0, 0, wide - 0.02, high - 0.02, seed, mat=mat or q.choice(("hold_cloth", "hold_cloth", "hold_cloth", "hold_cloth_old")), tie=1.25, fat=0.17, z=-0.02, deep=0.12, lining="kettle_lining", fine=fine_, sag=0.07, slack=1.8)


def hold_bay():
    """Fourteen metres of the hold: a great rib at its start and a lesser one at the half, white blankets between, and on either hand a walk to mind the
    plates from, with a port over it. The mouth at 0, going along -z."""
    p, r = Raw("HoldBay"), random.Random(77)
    from dray import sweep
    tall, mid = ROOF - FLOOR, (ROOF + FLOOR) / 2
    X = HW / 2 + 0.14
    # Plate behind it all, with holes for the two ports.
    n, step = 5, (BAY - 0.60) / 5
    zc = -0.60 - 2.5 * step
    w, h = old.PORT[0] * 0.80, old.PORT[1]
    for s in (-1, 1):
        q = at(s * X, 0, -BAY / 2, -90 * s)
        pierced(p, "kettle_shell", q, [(-BAY / 2, FLOOR - 0.3), (BAY / 2, FLOOR - 0.3), (BAY / 2, ROOF + 0.3), (-BAY / 2, ROOF + 0.3)], [moved(rounded(w + 0.04, h + 0.04, 0.34, 8), s * (zc + BAY / 2), 1.62)], 0.02, 0)
    for y, pitch in ((FLOOR - 0.14, -90), (ROOF + 0.14, 90)):
        p.box("kettle_shell", at(0, y, -BAY / 2), (HW + 0.3, 0.02, BAY), 0)
    # The great rib: a box with its corners turned, and a flange down either edge of it with its bolts.
    loop = lambda a, y0, y1, rad, k=8: fine([*[(a - rad + rad * math.cos(t * math.pi / 2 / k), y1 - rad + rad * math.sin(t * math.pi / 2 / k)) for t in range(k + 1)], *[(-a + rad - rad * math.sin(t * math.pi / 2 / k), y1 - rad + rad * math.cos(t * math.pi / 2 / k)) for t in range(k + 1)],
                                              *[(-a + rad - rad * math.cos(t * math.pi / 2 / k), y0 + rad - rad * math.sin(t * math.pi / 2 / k)) for t in range(k + 1)], *[(a - rad + rad * math.sin(t * math.pi / 2 / k), y0 + rad - rad * math.cos(t * math.pi / 2 / k)) for t in range(k + 1)]], 0.8)
    line = loop(HW / 2 + 0.12, FLOOR - 0.12, ROOF + 0.12, 1.5)
    line = line + [line[0]]
    sweep(p, "kettle_rib", line, -0.30, [(0.0, -0.16), (0.0, 0.16), (0.56, 0.16), (0.56, 0.29), (0.60, 0.30), (0.62, 0.28), (0.62, -0.28), (0.60, -0.30), (0.56, -0.29), (0.56, -0.16)], (0.0, mid), True)
    for (x, y), t in spots(line, 0.62, 0.3):
        q = Vector((-t.y, t.x))
        q = q if q.dot(Vector((-x, mid - y))) > 0 else -q
        for e in (-1, 1):
            c = Vector((x + q.x * 0.62, y + q.y * 0.62, -0.30 + e * 0.225))
            nut(p, aim(c, c + Vector((q.x, q.y, 0)) * 0.01), 0.020)
    # The lesser would cross the ports, so it stops short of them.
    # Below, it goes up to a head that lies across under two of the walk's brackets, and carries them. Above, it comes down to one as long as the
    # cold plates are wide, and those hang from the ends of that.
    for s in (-1, 1):
        x = s * (HW / 2 - 0.04)
        loft(p, "kettle_rib", at(x, -0.46, -BAY / 2 - 0.98), [(0.34, 0.16, 0.015, 0.0), (0.34, 0.16, 0.015, 1.96)], n=2)
        loft(p, "kettle_rib", at(x, HEAD, zc - 2.25), [(0.34, 0.20, 0.015, 0.0), (0.34, 0.20, 0.015, 4.50)], n=2)
        for z in (zc - 2.12, zc + 2.12):
            p.box("steel", at(s * (HW / 2 - 0.20), (HEAD + 3.06) / 2, z), (0.070, HEAD - 3.06, 0.014), 0.002)
            for y in (3.06, 5.14):
                p.lathe("steel", at(s * (HW / 2 - 0.20), y, z, 0, FACE), [(0.0, -0.016), (0.085, -0.016), (0.085, 0.016), (0.0, 0.016)], 22)
            nut(p, at(s * (HW / 2 - 0.212), HEAD, z, -90 * s, FACE), 0.020)
        for y0, y1 in ((FLOOR, -0.38), (HEAD - 0.10, ROOF)):
            loft(p, "kettle_rib", at(s * (HW / 2 - 0.02), y0, -BAY / 2, 0, -90), [(0.32, 0.26, 0.02, 0.0), (0.32, 0.26, 0.02, y1 - y0)], n=2)
            for k in range(5):
                nut(p, at(s * (HW / 2 - 0.18), y0 + 0.4 + k * (y1 - y0 - 0.8) / 4, -BAY / 2 + 0.07, -90 * s, FACE), 0.018)
                nut(p, at(s * (HW / 2 - 0.18), y0 + 0.4 + k * (y1 - y0 - 0.8) / 4, -BAY / 2 - 0.07, -90 * s, FACE), 0.018)
    for y in (FLOOR + 0.02, ROOF - 0.02):
        loft(p, "kettle_rib", at(-HW / 2, y, -BAY / 2, 90), [(0.26, 0.32, 0.02, 0.0), (0.26, 0.32, 0.02, HW)], n=2)
    # Blankets: along the sides, but for the bay a port is in, and all over floor and roof. One has worked loose at a corner.
    seed = 300
    for k in range(n):
        z = -0.60 - (k + 0.5) * step
        for s in (-1, 1):
            m = at(s * (HW / 2 + 0.02), 0, z, -90 * s)
            for j, (y, hh) in enumerate(((-5.25, 3.3), (-1.95, 3.0), (3.75, 2.6), (6.85, 3.3))):
                seed += 1
                if (k, j, s) == (3, 2, 1):  # gone, and the frost has the plate
                    for i in range(3):
                        rime(p, m @ at(-0.7 + 0.7 * i, y + 0.3 * (i - 1), -0.105), 1 + i, 1.5, i * 70)
                    continue
                big(p, m @ at(0, y, 0), step, hh, seed)
            if k != 2:
                seed += 1
                big(p, m @ at(0, 1.0, 0), step, 2.8, seed)
        for i in range(5):
            for y, pitch in ((FLOOR - 0.02, -90), (ROOF + 0.02, 90)):
                seed += 1
                big(p, at((i - 2) * HW / 5, y, z, 0, pitch), HW / 5, step, seed)
    for s in (-1, 1):  # the ports, each a ring of bare metal bolted through the plate
        m = at(s * (HW / 2 + 0.06), 0, zc, -90 * s)
        bezel(p, "kettle_bare", m @ at(0, 1.62, 0.02), (w + 0.34, h + 0.34, 0.48), (w, h, 0.32), 0.10, 0.018, n=9)
        bezel(p, "kettle_rib", m @ at(0, 1.62, -0.34), (w + 0.50, h + 0.50, 0.50), (w + 0.02, h + 0.02, 0.33), 0.32, 0.01, n=9)
        pierced(p, "kettle_glass", m @ at(0, 1.62, 0.0), rounded(w + 0.04, h + 0.04, 0.32, 9), [], 0.03, 0)
        bolted(p, m @ at(0, 1.62, 0.12), rounded(w + 0.20, h + 0.20, 0.42, 9), 0.21, 0.015)
        p.box("kettle_shell", at(s * (HW / 2 + 0.03), -0.045, zc), (0.26, 0.012, step + 0.10), 0.002)  # no gap between her side and the walk
        for x in (-1.05, 1.05):
            skin(p, "kettle_shell", [[m @ Vector((x + u, y, -0.07 + v)) for u, v in ((-0.05, 0), (-0.03, 0.058), (0.03, 0.058), (0.05, 0))] for y in (-0.35, 2.35)])  # proud of the ring
    # The walks: plates on brackets from her side, a kick strip, a rail with a wire under it.
    for s in (-1, 1):
        x, inner = s * (HW / 2 - 0.92), s * RAIL
        for k in range(8):
            z = -(k + 0.5) * BAY / 8
            p.box("mill_deck", at(x, -0.020, z), (1.66, 0.030, BAY / 8 - 0.010), 0.002)
            for a in (-0.74, 0.74):
                for b in (-0.8, 0.8):
                    nut(p, at(x + a, -0.005, z + b), 0.008)
            loft(p, "kettle_rib", at(s * (HW / 2 + 0.10), -0.245, z, -90 * s), [(0.012, 0.40, 0.002, 0.0), (0.012, 0.10, 0.002, 1.82, 0.0, 0.14)], n=1)
            for y in (-0.10, -0.19):
                nut(p, at(s * (HW / 2 - 1.749), y, z, -90 * s, FACE), 0.012)
            loft(p, "kettle_rib", at(s * (HW / 2 + 0.10), -0.050, z, -90 * s), [(0.09, 0.012, 0.002, 0.0), (0.09, 0.012, 0.002, 1.82)], n=1)
            if 0 < k < 7:
                rail_post(p, inner, z)
        rail(p, inner, -TURN, -BAY + TURN)
        # A beam along the edge ties the ends of the brackets. From across the hold it is what one sees under the walk, and not the brackets' sides in the dark.
        p.box("kettle_rib", at(s * (HW / 2 - 1.742), -0.14, -BAY / 2), (0.012, 0.20, BAY), 0.002)
        p.box("kettle_rib", at(s * (HW / 2 - 1.712), -0.234, -BAY / 2), (0.054, 0.012, BAY), 0.002)
        # Lines to the plates, along under the walk and up past the port.
        a, b = s * (HW / 2 - 0.24), s * (HW / 2 - 0.50)
        run(p, [(a, -0.26, 0.0), (a, -0.26, -BAY)], 0.09, "lagging", 1.0, [((a, -0.26, -(k + 0.75) * BAY / 8), (0, 0, 1), (0, 0.18, 0)) for k in range(0, 8, 2)])
        run(p, [(b, -0.22, 0.0), (b, -0.22, -BAY)], 0.03, "copper", 2.0, [((b, -0.22, -(k + 0.75) * BAY / 8), (0, 0, 1), (0, 0.16, 0)) for k in range(0, 8, 2)])
        for z, out in ((zc + 2.12, 1), (zc - 2.12, -1)):  # each up to an end of the pipe the plates hang on
            c, d = s * (HW / 2 - 0.30), s * (HW / 2 - 0.20)  # clear of the cloth
            q = z + out * 0.10
            run(p, [(a, -0.26, q), (c, 0.05, q), (c, 2.74, q), (d, 3.06, q), (d, 3.06, z)], 0.055, "lagging", 0.9, [((c, 1.2, q), (0, 1, 0), (s * 0.42, 0, 0)), ((c, 2.4, q), (0, 1, 0), (s * 0.42, 0, 0))], 0.09)
            collar(p, (c, -0.005, q), (0, 1, 0), 0.055)
        mark(p, at(s * 7.99, 0.9 if s < 0 else 0.9, -2.0, -90 * s), "hold", 0.42)
        for k, (o, z, t) in enumerate(((-0.3, -3.1, 83), (0.35, -10.8, 118)) if s < 0 else ((0.1, -5.6, 64),)):
            mark(p, at(x + o, -0.004, z, 0, -90), f"scrape{(2, 4, 5)[k + (2 if s > 0 else 0)]}", 0.42, t)
    # Lamps along the roof: the hoods. Their light is hung in them by the game, which knows which still burn.
    for x in (-3.2, 3.2):
        loft(p, "cast_dark", at(x, ROOF - 0.28, -BAY * 0.5 - 1.6, 0, -90), [(0.60, 2.60, 0.05, 0.0), (0.60, 2.60, 0.05, 0.02), (0.40, 2.40, 0.05, 0.16)], n=3)
        p.box("strip_dead", at(x, ROOF - 0.286, -BAY * 0.5 - 1.6), (0.42, 0.012, 2.42), 0.002)
        for e in (-1, 1):
            p.box("steel", at(x, ROOF - 0.03, -BAY * 0.5 - 1.6 + e * 0.8), (0.05, 0.22, 0.02), 0.002)
    return p


def rail(p, x, a, b):
    """The hold's rail along the edge of a walk at x, from a to b: what a hand holds, a wire under it, and a strip that stops a boot."""
    p.box("alu", at(x, 0.055, (a + b) / 2), (0.005, 0.11, abs(a - b)), 0.001)
    p.pipe("steel", [(x, 1.06, a), (x, 1.06, b)], 0.024, None, 16)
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
        p.lathe("steel", at(x, 1.06, z), [(0.033 * math.cos(a), 0.033 * math.sin(a)) for a in [(k / 8 - 0.5) * math.pi for k in range(9)]], 20)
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
        loft(p, "kettle_rib", at(x, -0.245, 0, 0 if s > 0 else 180), [(0.012, 0.40, 0.002, -0.10), (0.012, 0.10, 0.002, 1.84, 0.0, 0.14)], n=1)
        for y in (-0.10, -0.19):
            nut(p, at(x, y, s * 1.879, 0 if s > 0 else 180, FACE), 0.012)
        if 0 < i < 7:
            rail_post(p, RAIL * (i / 3.5 - 1), s * TURN)
    p.box("kettle_rib", at(0, -0.14, s * 1.872), (2 * RAIL, 0.20, 0.012), 0.002)
    p.box("kettle_rib", at(0, -0.234, s * 1.842), (2 * RAIL, 0.012, 0.054), 0.002)
    p.box("alu", at(0, 0.055, s * TURN), (2 * RAIL, 0.11, 0.005), 0.001)
    p.pipe("steel", [(-RAIL, 1.06, s * TURN), (RAIL, 1.06, s * TURN)], 0.024, None, 16)
    p.pipe("steel", [(-RAIL, 0.56, s * TURN), (RAIL, 0.56, s * TURN)], 0.006, None, 8)
    corners(p, s * TURN)


def hold_head():
    """The near end of the hold, that looks along -z here: the plant's room comes through it, and a walk goes across in front."""
    p = Raw("HoldHead")
    W, H = 2 * B[0], B[1]
    hole = [(-W / 2, -0.10), (W / 2, -0.10), (W / 2, H), (-W / 2, H)]
    pierced(p, "kettle_shell", at(0, 0, 0.14), [(-8.3, FLOOR - 0.3), (8.3, FLOOR - 0.3), (8.3, ROOF + 0.3), (-8.3, ROOF + 0.3)], [hole], 0.02, 0)
    seed = 700
    ys = [FLOOR + j * (ROOF - FLOOR) / 5 for j in range(6)]
    for i in range(5):
        for j in range(5):
            x, y = (i - 2) * HW / 5, (ys[j] + ys[j + 1]) / 2
            seed += 1
            if abs(x) < 3.4 and -0.3 < y < 4.0:
                continue
            big(p, at(x, y, 0.02, 180), HW / 5, (ROOF - FLOOR) / 5, seed)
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
        p.box("kettle_rib", at(5.44, y, -0.355), (0.74, 0.06, 0.03), 0.004)
        for x in (5.12, 5.76):
            p.box("kettle_rib", at(x, y, -0.30), (0.04, 0.06, 0.10), 0.004)
            # Each stands on a block that goes through the blanket to the wall, with a plate on it and four bolts.
            shell(p, "kettle_rib", at(x, y, -0.05, 180), (0.15, 0.17, 0.42), 0.012, 0.006)
            shell(p, "kettle_bare", at(x, y, -0.264, 180), (0.18, 0.20, 0.012), 0.016, 0.003)
            for a in (-1, 1):
                for b in (-1, 1):
                    nut(p, at(x + a * 0.064, y + b * 0.074, -0.270, 180, FACE), 0.010)
    shell(p, "kettle_rib", at(5.44, 2.2, -0.360, 180), (0.40, 0.16, 0.006), 0.01, 0.002)
    for x in (5.26, 5.62):
        p.box("kettle_rib", at(x, 2.25, -0.350), (0.02, 1.52, 0.012), 0.002)
    mark(p, at(5.44, 2.2, -0.3635, 180), "scrapers", 0.10)
    return p


def hold_end():
    """The far end, that looks along +z: the neck the vapour used to come down, twelve blades shut across it."""
    p = kept(old.hold_end, ceramic="kettle_shell")
    mid, seed = (ROOF + FLOOR) / 2, 800
    corners(p, TURN)
    for s in (-1, 1):  # the last bay stops a little short of this wall
        rail(p, s * RAIL, TURN + 0.20, TURN)
    for i in range(5):
        for s in (-1, 1):
            seed += 1
            big(p, at((i - 2) * HW / 5, mid + s * 6.72, 0.15), HW / 5, 2.52, seed)
    for i in range(4):
        for s in (-1, 1):
            seed += 1
            big(p, at(s * 6.72, mid - 4.09 + i * 2.73, 0.15), 2.55, 2.73, seed)
    return p


def eyes_long():
    return [(x, -z, y) for x in (-0.7, 0.0, 0.7) for y in (0.3, 1.2, 1.9) for z in [-0.3 - k * 1.55 for k in range(20)]] + [(0, 4.5, 1.4), (1.6, 3.0, 1.4)]


APART = 0.35  # how much further from the sleeping places the wall between is stood while it is painted
STANDS = {"KettleMouth": [at(0, 0, -LL)], "AftPartition": [at(0, 0, 0.4)], "AftGate": [at(0, 0, -PLANT)]}

# Each room stands far from the next, so that none hides or darkens another; and with each, what stands in it.
ROOMS = [["KettleLong", "KettleMouth"], ["AftBeds", "AftPartition"], ["AftPlant", "AftGate"], ["Ticker2"], ["Tap"], ["Sling"], ["SlingOpen"], ["SlingLeft"], ["SlingSmall"], ["SlingLeast"], ["HoldBay"], ["HoldHead"], ["HoldEnd"], ["ColdBank"], ["HoldRail"]]


def room(name):
    """How far off a room stands."""
    return 60 * next(k for k, names in enumerate(ROOMS) if name in names)


def draw():
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/aft.json").read_text()).items()})
    made = [long_way(), mouth(), beds(), partition(), plant_room(), gate(), ticker(), kept(old.tap), sling("Sling", 0.51, 1.78, 1.0, 1), sling("SlingOpen", 0.51, 1.78, 0.60, 2), sling("SlingLeft", 0.55, 1.72, 0.79, 11), sling("SlingSmall", 0.44, 1.12, 1.0, 3), sling("SlingLeast", 0.39, 0.93, 0.70, 17, "kettle_cloth_new"),
            hold_bay(), hold_rail(), hold_head(), hold_end(), kept(old.bank, fibre="cold_plate")]
    obs = [p.done() for p in made]
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    for k, names in enumerate(ROOMS):
        for n in names:
            bpy.data.objects[n].matrix_world = put @ at(k * 60.0, 0, 0) @ (STANDS[n][0] if n in STANDS else at()) @ back
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def eyes():
    out = eyes_long()
    out += [(room("AftBeds") + x, -z, y) for x in (-2.0, -0.6, 0.8, 2.2) for y in (0.4, 1.4, 2.2) for z in (-0.7, -2.4, -4.1, -5.8, -7.6, -9.4, -11.2)]
    out += [(room("AftPlant") + x, -z, y) for x in (-1.9, -0.6, 0.8, 2.2) for y in (0.4, 1.4, 2.2) for z in (-0.6, -2.2, -3.8, -5.4, -6.5)]
    out += [(room("HoldBay") + x, -z, y) for x in (-7.2, -4.0, 0.0, 4.0, 7.2) for y in (-5.0, -1.5, 0.7, 1.6, 5.0, 7.6) for z in (-1.0, -4.0, -7.0, -10.0, -13.0)]
    out += [(room("HoldHead") + x, -z, y) for x in (-7.0, -3.5, 0.0, 3.5, 7.0) for y in (-5.0, 0.7, 1.6, 6.0) for z in (-1.2, -4.0, -9.0)]
    return out


def main(out, quick=False):
    obs = draw()
    fit.settle_marks(obs)
    if not quick:
        rooms = {"KettleLong", "KettleMouth", "AftBeds", "AftPlant", "HoldBay", "HoldHead"}
        only_seen([o for o in obs if o.name in rooms], eyes(), also=[])
    for ob in obs:
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    # There are two of the wall between, and only one has the sleeping places' signs before it: what those shade would be printed on the other too, where
    # nothing hangs. So it is painted standing further off than a shade reaches.
    ob = bpy.data.objects["AftPartition"]
    ob.matrix_world = shapes.TO_BLENDER @ at(0, 0, APART) @ shapes.TO_BLENDER.inverted() @ ob.matrix_world
    s = bpy.context.scene
    s["lane"], s["dark"], s["lit"] = [0.0, 0.8], 1, "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
