"""What a hundred years did to the floor of the Pour, seen from straight above: python tools/pour_plan.py -> assets/marks/casting_plan.png
Red: worn down to steel, where people and what they pulled went. Green: dust, grit and leaves of iron, where nobody did, and in it the last tracks anybody made. Blue: burnt, where something hot lay.
From x -14, z -11 in the hall (tools/blender/melt.py's own nought) to x 19.6, z 11; kit/skin_cast.gdshader lays it on by place.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, LONG, DEEP = 2048, 1340, 33.6, 22.0
q = np.random.default_rng(77)
PER = W / LONG


def spot(x, z):
    return ((x + 14.0) * PER, (z + 11.0) * PER)


def noise(cell, octaves=4):
    out, amp, total = np.zeros((H, W), np.float32), 1.0, 0.0
    for _ in range(octaves):
        small = q.random((max(2, int(H / cell) + 2), max(2, int(W / cell) + 2)), np.float32)
        out += amp * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        total, amp, cell = total + amp, amp * 0.55, max(2, cell / 2)
    return out / total


def smooth(points, step=0.12):
    """Round the corners off a way somebody walked."""
    p = [np.array(a, float) for a in points]
    for _ in range(3):
        p = [p[0]] + [v for a, b in zip(p, p[1:]) for v in (a * 0.75 + b * 0.25, a * 0.25 + b * 0.75)] + [p[-1]]
    return p


# Every way there was a reason to go, how wide it got, and how often.
WAYS = [
    ([(-1.0, 3.4), (-1.8, 6.0), (-4.4, 7.3), (-7.0, 7.9), (-12.4, 8.1)], 0.62, 1.0),  # bars from the pit to the stack
    ([(7.7, -6.0), (6.6, -5.9), (4.2, -3.2)], 0.75, 0.75),  # the basket
    ([(17.9, -1.9), (17.6, 0.4), (14.6, 1.7), (12.0, 1.5), (11.7, 0.4), (7.7, 0.3)], 0.42, 0.95),  # window, lever, pit
    ([(-2.2, -7.5), (0.8, -7.4), (3.0, -7.7), (4.4, -9.3)], 0.45, 0.8),  # winch and book
    ([(4.4, -9.2), (6.2, -8.9), (10.2, -9.0)], 0.38, 0.45),  # to the slips
    ([(-11.6, -8.8), (-9.4, -8.6), (-6.6, -7.2), (-5.9, -3.4), (-3.6, 2.6), (-3.2, 5.0)], 0.42, 0.7),  # cabinets, sun, skimmer
    ([(-6.6, -7.2), (-2.4, -7.5)], 0.36, 0.5),
    ([(3.4, 5.4), (4.6, 7.6), (5.0, 9.4)], 0.50, 0.6), ([(6.6, 3.6), (7.4, 5.8), (6.4, 8.4), (9.6, 9.0), (12.4, 9.1), (17.6, 8.6), (18.0, 7.9)], 0.40, 0.7),  # troughs; windlass, hooks, ladder
    ([(12.0, 1.5), (12.2, 5.4), (11.4, 8.9)], 0.36, 0.45),
    ([(5.0, 2.65), (4.45, 2.1), (3.85, 1.5)], 0.16, 0.8), ([(-0.3, 2.65), (0.25, 2.1), (0.85, 1.5)], 0.18, 1.0), ([(5.0, -2.65), (4.45, -2.1), (3.85, -1.5)], 0.15, 0.6), ([(-0.3, -2.65), (0.25, -2.1), (0.85, -1.5)], 0.13, 0.4),  # over the arms of the star
    ([(-4.3, 6.2), (-3.0, 6.7), (1.0, 6.5), (5.4, 6.4), (8.4, 4.6), (8.7, 0.6), (8.6, -4.0), (7.6, -5.4)], 0.44, 0.6),  # round outside the line
]


def lanes():
    out = np.zeros((H, W), np.float32)
    for points, wide, often in WAYS:
        for k in range(44):  # nobody trod quite where the last one did
            img = Image.new("L", (W, H), 0)
            off = q.normal(0, wide * 0.95, 2) * (1 if k % 3 else 1.7)
            ImageDraw.Draw(img).line([spot(*a) for a in smooth([(x + off[0] + e, z + off[1] + f) for (x, z), (e, f) in zip(points, q.normal(0, wide * 0.55, (len(points), 2)))])], fill=255, width=int(q.uniform(0.16, 0.50) * PER), joint="curve")
            out += np.asarray(img.filter(ImageFilter.GaussianBlur(4.0)), np.float32) / 255 * often * 0.105
    for x, z, r, much in ((-2.2, -7.5, 0.55, 0.8), (12.1, 1.1, 0.75, 0.9), (17.9, -0.6, 1.1, 0.8), (-3.0, 5.6, 0.6, 0.8), (-10.4, -8.9, 1.0, 0.6), (4.4, -9.5, 0.5, 0.6), (6.4, 3.3, 0.7, 0.6)):  # and where they stood
        y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32)
        a, b = spot(x, z)
        out += np.exp(-(((x_ - a) ** 2 + (y_ - b) ** 2) / (r * PER) ** 2)) * much * 0.8
    out = out * (0.35 + 1.05 * noise(26, 5)) * (0.45 + 0.9 * noise(170, 3))
    # Troughs were walked across on their ends from the rank, and once a plate was: long scores, two and two.
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for (ax, az), (bx, bz), much in (((4.6, 9.4), (3.0, 5.2), 255), ((5.3, 9.3), (3.4, 5.1), 240), ((5.9, 9.4), (4.4, 5.2), 200), ((10.6, -8.6), (7.4, -4.9), 230), ((-11.8, 8.9), (-7.6, 8.8), 240), ((14.8, 8.8), (9.0, 6.0), 200), ((-9.0, -7.4), (-1.6, 6.6), 190)):
        for s in (-0.14, 0.14):
            n = math.hypot(bx - ax, bz - az)
            u, v = -(bz - az) / n * s, (bx - ax) / n * s
            last = None
            for k in range(41):
                f = k / 40
                c = spot(ax + (bx - ax) * f + u + 0.05 * math.sin(f * 9 + s * 5), az + (bz - az) * f + v)
                if last and q.random() < 0.82:
                    d.line([last, c], fill=int(much * q.uniform(0.5, 1.0)), width=1 if q.random() < 0.7 else 2)
                last = c
    # And whatever else was too heavy to carry: mostly the way the hall runs, or from a wall to the pit. Short, in bundles, as a corner skips.
    for _ in range(80):  # beside the ways, for that is where things were pulled
        points = smooth(WAYS[int(q.integers(0, len(WAYS) - 4))][0])
        k = int(q.integers(0, len(points) - 1))
        x, z = points[k] + q.normal(0, 0.35, 2)
        to = math.atan2(points[k + 1][1] - points[k][1], points[k + 1][0] - points[k][0])
        turn, long = to + q.normal(0, 0.16), abs(q.normal(0, 1.5)) + 0.25
        for _ in range(int(q.integers(1, 5))):
            u, v, bend = x + q.normal(0, 0.05), z + q.normal(0, 0.05), q.normal(0, 0.10)
            line = [spot(u + math.cos(turn + bend * f) * long * f, v + math.sin(turn + bend * f) * long * f) for f in np.linspace(0, 1, 14)]
            for a, b in zip(line, line[1:]):
                if q.random() < 0.80:
                    d.line([a, b], fill=int(q.uniform(120, 255)), width=1 if q.random() < 0.8 else 2)
    return np.clip(np.maximum(out, np.asarray(img.filter(ImageFilter.GaussianBlur(0.45)), np.float32) / 255), 0, 1)


# The last that went over it, when nobody swept any more: whose foot, from where to where, and what was pulled. A boot is 0.30 long, a step 0.72.
LAST = [([(6.9, -5.9), (5.6, -5.0), (7.4, -1.5), (7.9, 2.0), (5.8, 5.6), (1.2, 6.9), (-3.4, 7.3), (-7.0, 8.0)], 1.0), ([(-7.2, 7.6), (-4.6, 6.6), (-2.9, 5.6)], 0.9), ([(-11.0, 8.2), (-10.8, 6.0), (-8.2, 6.2), (-4.8, 6.9)], 0.8),
        ([(17.6, -1.2), (13.0, -2.8), (9.2, -5.4), (8.8, -8.8)], 0.9), ([(8.4, 0.9), (12.0, 2.4), (15.2, 5.6), (17.9, 7.8)], 0.9), ([(-2.2, -7.2), (-5.4, -4.6), (-7.6, -1.0), (-10.8, 1.4)], 0.8), ([(4.4, -8.6), (8.0, -4.4), (12.2, 0.2)], 0.7)]
PULLED = [([(7.6, -6.6), (9.3, -3.6), (9.6, 1.6), (7.4, 5.9), (2.0, 7.3), (-4.0, 7.7), (-7.6, 8.3)], 0.19, 0.9), ([(-2.4, 6.2), (-4.6, 7.0), (-7.2, 7.9), (-10.2, 8.4)], 0.24, 1.0), ([(12.3, -5.9), (9.9, -4.9), (8.6, -5.6)], 0.34, 0.8)]


def tracks():
    """How far the dust was pushed aside by them: 1 is down to the plate, and below 0 the little ridge it was pushed up in."""
    big = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(big)
    for points, wide, much in PULLED:  # two edges of it, and what lay between them brushed
        p = smooth(points)
        n = [np.array((-(b - a)[1], (b - a)[0])) / max(1e-6, np.hypot(*(b - a))) for a, b in zip(p, p[1:])]
        n.append(n[-1])
        wander = np.cumsum(q.normal(0, 0.004, len(p)))
        d.line([tuple(2 * v for v in spot(*(a + b * c))) for a, b, c in zip(p, n, wander)], fill=int(80 * much), width=int(wide * 1.9 * PER * 2), joint="curve")
        for s in (-1, 1):
            d.line([tuple(2 * v for v in spot(*(a + b * (c + s * wide)))) for a, b, c in zip(p, n, wander)], fill=int(250 * much), width=int(0.045 * PER * 2), joint="curve")
    # It lay light here and there, and skipped where a plate stood lower: no edge of it is unbroken, and it begins and ends in nothing.
    patchy = np.clip((noise(60, 4) - 0.30) * 3.2, 0.12, 1)
    big = Image.fromarray((np.asarray(big, np.float32) * np.asarray(Image.fromarray((patchy * 255).astype(np.uint8)).resize(big.size, Image.BILINEAR), np.float32) / 255).astype(np.uint8))
    d = ImageDraw.Draw(big)
    for points, much in LAST:
        p, gone, side = smooth(points), 0.3, 1
        for a, b in zip(p, p[1:]):
            long, way = np.hypot(*(b - a)), (b - a) / max(1e-6, np.hypot(*(b - a)))
            while gone < long:
                c = a + way * gone + np.array((-way[1], way[0])) * side * (0.11 + q.normal(0, 0.012))
                turn = math.atan2(way[1], way[0]) + side * 0.12 + q.normal(0, 0.06)
                for off, l_, w_ in ((0.055, 0.088, 0.052), (-0.095, 0.045, 0.040)):  # sole and heel
                    m = c + np.array((math.cos(turn), math.sin(turn))) * off
                    d.polygon([tuple(2 * v for v in spot(m[0] + math.cos(turn) * math.cos(t) * l_ - math.sin(turn) * math.sin(t) * w_, m[1] + math.sin(turn) * math.cos(t) * l_ + math.cos(turn) * math.sin(t) * w_)) for t in np.linspace(0, math.tau, 14)], fill=int(255 * much * q.uniform(0.75, 1.0)))
                gone, side = gone + 0.72 * q.uniform(0.92, 1.08), -side
            gone -= long
    a = np.asarray(big.filter(ImageFilter.GaussianBlur(0.8)).resize((W, H), Image.LANCZOS), np.float32) / 255
    return a - 0.35 * np.clip(np.asarray(big.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32) / 255 - a, 0, 1)


def dust(worn):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    wall = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)) / PER
    out = 0.95 * np.exp(-wall / 0.55) + 0.62 * np.clip(1.25 - 0.9 * noise(420, 3), 0, 1)
    for cx, cz, a, b, much in ((-8.2, 9.6, 1.9, 0.9, 0.7), (-11.6, 9.6, 1.9, 0.9, 0.8), (1.2, -9.9, 2.6, 0.9, 0.5), (-4.0, 8.65, 1.6, 0.9, 0.6), (7.7, -7.6, 1.4, 1.3, 0.4), (4.9, 10.2, 1.8, 0.6, 0.6), (-4.0, -9.9, 1.0, 0.8, 0.5)):  # under and behind what stands there
        u, v = spot(cx, cz)
        out += much * np.exp(-(((x - u) / (a * PER)) ** 2 + ((y - v) / (b * PER)) ** 2) ** 2)
    # Grit went out over the curb with everybody's boots.
    u, v = spot(2.35, 0.0)
    out += 0.65 * np.exp(-np.maximum(0, np.maximum(np.abs(x - u), np.abs(y - v)) / PER - 5.02) / 0.45)
    # On the star over the pit iron came down more than anywhere, and only its four arms were walked.
    u, v = np.abs(x / PER - 14.0 - 2.35), np.abs(y / PER - 11.0)
    over = np.clip((2.9 - np.maximum(u, v)) / 0.2, 0, 1)
    out = out * (1 - over) + over * (0.95 - 0.75 * np.exp(-((u - v) / 0.10) ** 2) * np.clip((np.hypot(u, v) - 1.7) / 0.3, 0, 1))
    out *= 0.45 + 1.0 * noise(70, 5)
    out = out * (1.0 - 0.80 * np.clip(worn * 1.6, 0, 1))
    return np.clip(out * (1.0 - 0.92 * np.clip(TRACKS, 0, 1)) + 0.5 * np.clip(-TRACKS, 0, 1) * (out > 0.15), 0, 1)


def burnt():
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for x, z, a, much in ((-4.6, 6.9, 1.5, 200), (-6.9, 8.3, 1.45, 235), (-6.6, 8.75, 1.5, 170)):  # bars laid down too soon: what lay on the floor was their two lower edges
        for s in (-0.07, 0.07):
            d.line([spot(x - a, z + s), spot(x + a, z + s * 0.8)], fill=much, width=3)
    img = img.filter(ImageFilter.GaussianBlur(2.0))
    d = ImageDraw.Draw(img)
    # Under the rails where bars cooled: a dark place for every bar, the length of it, and paler where the rails were in the way.
    for z in (2.98, 3.40, 3.83, 4.25, 4.66):
        u, v = spot(-9.1, z)
        d.rectangle((u - 1.45 * PER, v - 0.17 * PER, u + 1.45 * PER, v + 0.17 * PER), fill=int(q.uniform(150, 215)))
    for k in range(6):
        u, v = spot(-10.5 + k * 0.56, 3.8)
        d.rectangle((u - 0.05 * PER, v - 1.3 * PER, u + 0.05 * PER, v + 1.3 * PER), fill=40)
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255
    return np.clip(a * (0.35 + 1.2 * noise(18, 4)), 0, 1)


worn = lanes()
TRACKS = tracks()
page = np.dstack([worn, dust(worn), burnt()])
into = Path(__file__).resolve().parent.parent / "assets/marks/casting_plan.png"
Image.fromarray((np.clip(page, 0, 1) * 255).astype(np.uint8)).save(into, optimize=True)
print("wrote", into)
