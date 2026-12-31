"""What a hundred years did to the floor of the Pour, seen from straight above: python tools/pour_plan.py -> assets/marks/casting_plan.png
Red: worn down to steel, where people and what they pulled went. Green: dust, grit and leaves of iron, where nobody did. Blue: burnt, where something hot lay.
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
    for _ in range(150):
        x, z = q.uniform(-13, 19), q.uniform(-10, 10)
        to = math.atan2(-z, 2.35 - x) if q.random() < 0.45 else q.choice((0.0, math.pi / 2), p=(0.75, 0.25))
        turn, long = to + q.normal(0, 0.16), abs(q.normal(0, 1.5)) + 0.25
        for _ in range(int(q.integers(1, 5))):
            u, v, bend = x + q.normal(0, 0.05), z + q.normal(0, 0.05), q.normal(0, 0.10)
            line = [spot(u + math.cos(turn + bend * f) * long * f, v + math.sin(turn + bend * f) * long * f) for f in np.linspace(0, 1, 14)]
            for a, b in zip(line, line[1:]):
                if q.random() < 0.80:
                    d.line([a, b], fill=int(q.uniform(120, 255)), width=1 if q.random() < 0.8 else 2)
    return np.clip(np.maximum(out, np.asarray(img.filter(ImageFilter.GaussianBlur(0.45)), np.float32) / 255), 0, 1)


def dust(worn):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    wall = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)) / PER
    out = 0.95 * np.exp(-wall / 0.55) + 0.16
    for cx, cz, a, b, much in ((-8.2, 9.6, 1.9, 0.9, 0.7), (-11.6, 9.6, 1.9, 0.9, 0.8), (1.2, -9.9, 2.6, 0.9, 0.5), (-4.0, 8.65, 1.6, 0.9, 0.6), (7.7, -7.6, 1.4, 1.3, 0.4), (4.9, 10.2, 1.8, 0.6, 0.6), (-4.0, -9.9, 1.0, 0.8, 0.5)):  # under and behind what stands there
        u, v = spot(cx, cz)
        out += much * np.exp(-(((x - u) / (a * PER)) ** 2 + ((y - v) / (b * PER)) ** 2) ** 2)
    # Grit went out over the curb with everybody's boots.
    u, v = spot(2.35, 0.0)
    out += 0.65 * np.exp(-np.maximum(0, np.maximum(np.abs(x - u), np.abs(y - v)) / PER - 5.02) / 0.45)
    out *= 0.25 + 1.3 * noise(70, 5)
    return np.clip(out * (1.0 - 0.80 * np.clip(worn * 1.6, 0, 1)), 0, 1)


def burnt():
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for _ in range(46):
        a, f = q.uniform(0, math.tau), 5.1 + abs(q.normal(0, 1.3))
        m = max(abs(math.cos(a)), abs(math.sin(a)))
        x, z = spot(2.35 + math.cos(a) * f / m, math.sin(a) * f / m)
        r = q.uniform(0.02, 0.10) * PER
        d.ellipse((x - r * 1.5, z - r, x + r * 1.5, z + r), fill=int(q.uniform(110, 235)))
    for x, z, a, much in ((-4.6, 6.9, 1.5, 200), (-6.9, 8.3, 1.45, 235), (-6.6, 8.75, 1.5, 170)):  # bars laid down too soon: what lay on the floor was their two lower edges
        for s in (-0.07, 0.07):
            d.line([spot(x - a, z + s), spot(x + a, z + s * 0.8)], fill=much, width=3)
    img = img.filter(ImageFilter.GaussianBlur(2.0))
    d = ImageDraw.Draw(img)
    # Pots of slag stood on the floor till they could be tipped, and each left the foot of itself: never twice in quite the same place.
    for x, z, r, n in ((-5.7, 5.2, 0.42, 5), (-4.6, 4.4, 0.42, 2), (8.6, 3.2, 0.36, 3), (9.3, -1.9, 0.42, 1), (-8.8, 2.3, 0.42, 2), (6.0, 7.6, 0.36, 2)):
        for _ in range(n):
            u, v = spot(x + q.normal(0, 0.28), z + q.normal(0, 0.28))
            at_, k = q.uniform(0, 360), r * PER
            d.arc((u - k, v - k, u + k, v + k), at_, at_ + q.uniform(150, 340), fill=int(q.uniform(110, 200)), width=int(q.uniform(2, 5)))
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255
    return np.clip(a * (0.35 + 1.2 * noise(18, 4)), 0, 1)


worn = lanes()
page = np.dstack([worn, dust(worn), burnt()])
into = Path(__file__).resolve().parent.parent / "assets/marks/casting_plan.png"
Image.fromarray((np.clip(page, 0, 1) * 255).astype(np.uint8)).save(into, optimize=True)
print("wrote", into)
