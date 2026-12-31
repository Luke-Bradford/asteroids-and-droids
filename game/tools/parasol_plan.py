"""The ground of the Parasol from above, and what a hundred years did to each hand's breadth of it.

    python tools/parasol_plan.py <assets/models/parasol_ground> <folder with the fonts>

Writes plan.png    red: boots     green: wheels, and where they were dragged round     blue: kept from the light, over 0.5; over 0.8 till now
                   alpha: how far the nearest edge of steel or cloth is, 1 at the edge and 0 half a metre off
       told.png    red: mended, over 0.5: another cloth sewn over it     green: how torn it is out there     blue: spilled     alpha: knees and hands
       digits.png  0 to 9, for the numbers sewn on the panels
       far.png     the same ground from another ship, 10 cm to a dot: red: steel     green: trod and driven     blue: kept from the light     alpha: torn
2 cm to a dot; kit/parasol_ground.gdshaderinc draws the finer half. Where the road goes is blender/parasol_lay.py. Nothing is painted by eye:
boots go where somebody had to get to; the beds went one way, once, twenty-four of them; and what kept the light off stood, or stands, over the place.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent / "blender"))
import parasol_lay as lay  # noqa: E402

X0, Z0, WIDE, LONG, PER = -9.0, -26.0, 45.0, 48.0, 50
W, H, FINE = int(WIDE * PER), int(LONG * PER), 2
rng = np.random.default_rng(11)


def soft(a, r):
    ky, kx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (kx ** 2 + ky ** 2)), a.shape).astype(np.float32)


def cloud(r):
    a = soft(rng.standard_normal((H, W)).astype(np.float32), r)
    return a / a.std()


def smooth(pts, step=0.05):
    q = [np.array(p, float) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, round(np.hypot(*(c - b)) / step))
        t = np.arange(n)[:, None] / n
        out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3))
    return np.concatenate(out + [q[-2][None]])


def wander(n, far):
    k = max(2, int(n * 0.05 / far) + 2)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.normal(0, 1, k))


def sides(line):
    way = np.gradient(line, axis=0)
    way /= np.hypot(way[:, 0], way[:, 1])[:, None] + 1e-9
    return np.stack([-way[:, 1], way[:, 0]], 1)


def sheet():
    im = Image.new("L", (W * FINE, H * FINE), 0)
    return im, ImageDraw.Draw(im)


def dots(p):
    return [((x - X0) * PER * FINE, (z - Z0) * PER * FINE) for x, z in p]


def down(im):
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255


G = math.hypot(4.74, 13.79)
R, C, D, T = lay.RAIL, lay.CROSS, lay.DOOR, lay.STORE
LOCK, STEM = (7.45, -17.0), (2.75, -3.1)
# Who had to get where, how many of them over the years, and how far from one line they kept.
WALKED = [
    ([LOCK, (6.4, -13.6), (4.2, -7.3), STEM, (2.2, -1.9)], 260, 0.13),
    ([(2.6, -2.6), (4.4, C), (12, C), (20, C), (22.4, C - 0.1), (R, C + 1.2), (R, 2.0), (R, 8), (R - 0.1, 12.9), (R + 1.4, D - 0.1), (30, D), (35.9, D)], 260, 0.13),
    ([LOCK, (6.6, -14.0), (4.7, -8.2), (3.6, -4.6), (4.6, C - 0.1), (9, C)], 120, 0.12),
    ([(16.2, -13.9), (16.4, -12.6), (18, T), (21.6, T), (R - 0.1, T + 1.1), (R, -8), (R, -4), (R, 0)], 170, 0.13),
    ([(R, -8.0), (24.6, -8.0), (26.1, -8.0)], 60, 0.16),
    # Off the road, over the cloth, because it was shorter: to the two alcoves, and from the lock straight to the stores.
    ([(R, -11.4), (25.6, -11.75), (30.0, -11.5), (34.9, -11.5)], 60, 0.17), ([(R, 1.6), (26.0, 3.0), (30.5, 3.5), (34.9, 3.5)], 60, 0.18),
    ([(7.9, -15.9), (10.0, -14.4), (13.6, -13.0), (15.5, -12.4)], 44, 0.16), ([(34.9, -9.8), (35.2, -5.0), (35.2, 1.8)], 26, 0.12), ([(35.0, 5.0), (35.1, 9.0), (35.2, 13.6)], 26, 0.12),
    ([(5.2, -10.6), (3.0, -9.9), (1.6, -9.4)], 20, 0.16), ([(16.6, -3.1), (17.2, -0.7), (17.5, 1.7)], 12, 0.14), ([(11.4, -15.6), (10.0, -15.2), (8.9, -15.6)], 26, 0.2),
    # In the linen room: from the door to the rack, and along the front of it.
    ([(16.25, -13.9), (16.3, -17.0), (16.0, -21.0), (15.4, -23.7), (14.2, -24.0)], 130, 0.16), ([(16.2, -14.2), (16.4, -18.0), (17.4, -22.4), (18.4, -24.0)], 110, 0.17), ([(13.4, -24.0), (16.0, -23.95), (19.2, -24.0)], 150, 0.13),
]
BEDS = [(35.9, D), (30, D), (25.4, D), (23.5, D - 0.55), (R + 0.05, D - 1.9), (R, 9), (R, 3), (R - 0.02, -0.4), (R - 0.5, -2.0), (21.7, C), (17, C), (10, C), (4.9, C - 0.03), (3.65, C - 0.75), (3.35, -4.7), (4.9, -9.3), (6.55, -14.1), LOCK]


def boots():
    total = np.zeros((H, W), np.float32)
    for pts, many, stray in WALKED:
        line = smooth(pts)
        side = sides(line)
        for lot in range(0, many, 12):
            im, pen = sheet()
            for _ in range(min(12, many - lot)):
                p = line + side * (rng.normal(0, stray) * 0.6 + wander(len(line), 3.0) * stray * 0.7)[:, None]
                k = int(rng.integers(0, 9))
                for foot in range(10 ** 6):  # a boot, then the other
                    if k + 6 > len(p):
                        break
                    off = side[k] * (0.085 if foot % 2 else -0.085)
                    a, b = p[k] + off, p[k + 5] + off
                    if rng.random() < 0.55:
                        pen.line(dots([a, b]), fill=int(rng.integers(70, 200)), width=int(0.085 * PER * FINE))
                    k += int(rng.integers(12, 16))
            total += down(im)
    return 1 - np.exp(-soft(total, 2.8) / 6.5)


def wheels():
    total, line = np.zeros((H, W), np.float32), smooth(BEDS)
    side = sides(line)
    bend = np.abs(np.gradient(np.unwrap(np.arctan2(*np.gradient(line, axis=0).T))))
    bend = np.convolve(bend, np.ones(16) / 16, "same") / 0.05
    for bed in range(24):
        im, pen = sheet()
        off = rng.normal(0, 0.030) + wander(len(line), 2.5) * 0.022
        for s in (-0.34, 0.34):
            for end in (0.0, 0.016):  # its hind wheels follow the front ones, but not quite, and least of all round a corner
                p = line + side * (off + s + end * rng.normal(0.4, 0.5) + (bend * rng.normal(0, 0.10) if end else 0))[:, None]
                w = dots(p)
                for k in range(0, len(w) - 9, 8):
                    if rng.random() < 0.90:
                        pen.line(w[k:k + 9], fill=int(rng.integers(60, 190)), width=int(rng.integers(2, 5)))
        total += down(im)
    # Where they had to be lugged round: short, wide, curved, across the way they went.
    im, pen = sheet()
    for x, z, a0, many in ((R - 0.35, C + 0.1, 200, 30), (R + 0.1, D - 0.5, 100, 26), (3.6, C - 0.4, 20, 16), (R + 0.3, C + 1.0, 240, 12)):
        for _ in range(many):
            r, a, long = rng.uniform(0.28, 0.75), math.radians(a0 + rng.normal(0, 38)), rng.uniform(0.15, 0.7)
            cx, cz = x + rng.normal(0, 0.16), z + rng.normal(0, 0.16)
            arc = [(cx + r * math.cos(a + long * t / 8), cz + r * math.sin(a + long * t / 8)) for t in range(9)]
            pen.line(dots(arc), fill=int(rng.integers(50, 200)), width=int(rng.integers(2, 6)))
    return np.clip(1 - np.exp(-total / 1.1) + down(im) * 0.75, 0, 1)


def far_in(ring, X, Z):
    """How far inside a ring each place is: over 0 in it."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    s, out = 1 if area > 0 else -1, np.full(X.shape, 99.0, np.float32)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L = math.dist(a, b)
        if L > 1e-6:
            out = np.minimum(out, s * ((b[0] - a[0]) * (Z - a[1]) - (b[1] - a[1]) * (X - a[0])) / L)
    return out


def rounded(x, z, w, d, r, deg, X, Z):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    a, b = np.abs((X - x) * c - (Z - z) * s) - w / 2 + r, np.abs((X - x) * s + (Z - z) * c) - d / 2 + r
    return -(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r)


# What stands over the ground and always did: rail, reel, the bench at the wall. The light comes straight down, so its shadow lies right under it.
STANDS = [(22.035, a / 2 + b / 2, 0.075, b - a, 0.02, 0) for a, b in ((-22.0, -13.0), (-10.5, -3.6), (-1.4, 9.0), (11.4, 22.0))] + [
    (20.2, -4.6, 0.86, 0.74, 0.05, 90), (27.2, -13.4, 1.10, 1.10, 0.16, 90)] + [(x, z, 0.24, 0.24, 0.05, 45) for x, z in lay.POSTS if math.hypot(x, z) > 20]
# And what did for as long, and has been moved since: a second trolley, a bed that waited eighty years to be fetched, boxes, a coil of hose, a chair.
MOVED = [(26.95, -9.88, 1.50, 0.86, 0.05, 2), (25.35, 5.35, 0.92, 2.02, 0.10, 4), (24.75, -1.35, 0.62, 0.42, 0.03, 18), (24.82, -0.72, 0.60, 0.40, 0.03, 11),
         (33.65, -16.9, 0.74, 2.26, 0.06, 1), (30.2, 12.75, 0.50, 0.50, 0.25, 0), (24.45, 11.35, 1.05, 0.62, 0.04, -12)]
# Sewn over with what there was, by where it tore: x, z, wide, long, turned. The light has been on some of them for sixty years less.
MENDS = [(26.3, 1.75, 0.62, 0.44, 8), (31.2, -6.9, 0.50, 0.95, -5), (28.7, 11.0, 0.85, 0.40, 3), (33.9, 8.0, 0.42, 0.42, 14), (25.9, -14.9, 0.70, 0.52, -9), (6.9, -6.4, 0.46, 0.60, 12), (13.1, -5.2, 0.60, 0.36, -4), (3.5, 5.7, 0.55, 0.55, 6), (18.7, -7.9, 0.40, 0.70, 21)]


def main(out, fonts):
    out.mkdir(parents=True, exist_ok=True)
    X, Z = np.meshgrid((np.arange(W) + 0.5) / PER + X0, (np.arange(H) + 0.5) / PER + Z0)
    edge = np.full((H, W), -99.0, np.float32)
    for ring in lay.holes():
        edge = np.maximum(edge, far_in(ring, X, Z))
    kept, once = (np.full((H, W), -99.0, np.float32) for _ in range(2))
    for t in STANDS:
        kept = np.maximum(kept, rounded(*t, X, Z))
    for t in MOVED:
        once = np.maximum(once, rounded(*t, X, Z))
    for a, b in ((-0.2, -0.2), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.2)):  # and a chair: four feet
        once = np.maximum(once, 0.032 - np.hypot(X - 28.9 - a, Z - 7.6 - b))
    mend = np.full((H, W), -99.0, np.float32)
    for x, z, w, d, a in MENDS:
        mend = np.maximum(mend, rounded(x, z, w, d, 0.02, a, X, Z))
    b, w = boots(), wheels()
    hands = np.clip(1 - np.abs(edge + 0.10) / 0.22, 0, 1) * np.clip(soft(b, 26) * 2.2, 0, 1)
    torn = np.clip(0.42 + 0.30 * cloud(110) + 0.18 * cloud(40), 0, 1)
    spilled = np.clip(1.0 - np.hypot((X - 13.7), (Z - 6.75)) / (0.62 + 0.10 * cloud(14)), 0, 1) ** 0.5 * 0.0
    for x, z, r in ((24.9, -5.15, 0.34), (12.5, -7.6, 0.42), (1.7, -10.2, 0.30), (29.6, 9.6, 0.25), (17.0, 3.9, 0.36)):
        d = np.hypot(X - x, Z - z) + 0.05 * cloud(8) * 0.6
        spilled = np.maximum(spilled, np.clip((r - d) / 0.05, 0, 1) * (0.55 + 0.45 * np.clip(1 - (r - d) / 0.05, 0, 1)))
    said = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(np.stack([said(b), said(w), said(0.5 + np.maximum(kept * 12, np.minimum(once * 8, 0.2))), said(1 - np.abs(edge) / 0.5)], -1), "RGBA").save(out / "plan.png")
    Image.fromarray(np.stack([said(0.5 + mend * 4), said(torn), said(spilled), said(hands)], -1), "RGBA").save(out / "told.png")
    steel = np.full((H, W), -99.0, np.float32)
    for ring in lay.steel():
        steel = np.maximum(steel, far_in(ring, X, Z))
    few = lambda a: said(a).reshape(H // 5, 5, W // 5, 5).mean((1, 3)).round().astype(np.uint8)
    Image.fromarray(np.stack([few(steel > 0), few(np.maximum(b, w * 0.6)), few(np.maximum(kept > 0, (once > 0) * 0.4)), few(torn)], -1), "RGBA").save(out / "far.png")
    im = Image.new("L", (1280, 192), 0)
    pen, font = ImageDraw.Draw(im), ImageFont.truetype(str(Path(fonts) / "BarlowCondensed-SemiBold.ttf"), 210)
    for k in range(10):
        pen.text((k * 128 + 64, 98), str(k), font=font, fill=255, anchor="mm")
    im.save(out / "digits.png")
    print(f"wrote the plan: boots {b.mean():.3f}, wheels {w.mean():.3f}", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
