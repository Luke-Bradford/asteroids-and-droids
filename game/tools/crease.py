"""Woven glass cloth, coated, that was folded away in a locker, laid out, drawn tight, and left in the sun for a hundred years: a square of old folds
every three quarters of a metre, and fine short creases, every one of them straight, for a cloth that is stitched down every hand or two has no room
to curl in. It is of one colour all over; what is uneven is told by where it hangs, in kit/skin.gdshaderinc. Its yarns show, both ways. It is what the
Kettle is wrapped in (tools/blender/kettle_out.py). Drawn here, from nothing.

And what is painted on her, that grit has been coming at for as long: pitted all over, each pit with a pale lip. That is of what stood in its way. On
the tanks, that were sprayed once and are thick, it is an even coat with the grain of an orange, and hardly a mark. And what was never painted: plate as
it came from the rolls, drawn all one way.

python game/tools/crease.py      writes assets/textures/kt_crease/{diff,nor,arm}.jpg, a square of 3 m that repeats, and kt_pitted, kt_even and
                                 kt_rolled, of 1.6 m; and kt_crush, foil that somebody crushed, of 1.2 m
"""
from pathlib import Path

import numpy as np
from PIL import Image

TEXTURES, SIZE, WIDE = Path(__file__).resolve().parent.parent / "assets" / "textures", 2048, 3.0
DOT = WIDE / SIZE
rng = np.random.default_rng(31)
high, sharp = (np.zeros((SIZE, SIZE), np.float32) for _ in range(2))


def cloud(cell):
    """Soft noise that repeats, -0.5 to 0.5."""
    n = SIZE // cell
    small = np.tile(rng.random((n, n), np.float32), (3, 3))
    big = Image.fromarray((small * 255).astype(np.uint8)).resize((SIZE * 3, SIZE * 3), Image.BICUBIC)
    return np.asarray(big, np.float32)[SIZE:SIZE * 2, SIZE:SIZE * 2] / 255 - 0.5


def crease(x, y, turn, long, wide, deep, bend, cracks):
    """One of them: `long` metres, `wide` to where it has flattened out again, `deep` or, below nought, stood up; bent a little as it goes."""
    reach = int((long / 2 + wide * 5) / DOT) + 2
    k = np.arange(-reach, reach + 1) * DOT
    dx, dy = np.meshgrid(k, k)
    u, v = dx * np.cos(turn) + dy * np.sin(turn), -dx * np.sin(turn) + dy * np.cos(turn)
    v = v - bend * u * u
    ends = np.clip(1 - (2 * u / long) ** 2, 0, 1) ** 0.7
    side = np.where(v > 0, 1.0, 0.55)  # one side of a crease lies flatter than the other
    fall = np.exp(-np.abs(v) / (wide * side)) * ends
    i, j = (np.arange(-reach, reach + 1) + int(y / DOT)) % SIZE, (np.arange(-reach, reach + 1) + int(x / DOT)) % SIZE
    high[np.ix_(i, j)] -= (fall * deep).astype(np.float32)
    if cracks:
        line = np.exp(-(v / 0.0018) ** 2) * ends * cracks
        sharp[np.ix_(i, j)] = np.maximum(sharp[np.ix_(i, j)], line)


# How it was folded: not one of them quite straight, nor all of them still there.
for k in range(4):
    for n in range(4):
        for turn in (0.0, np.pi / 2):
            if rng.random() < 0.45:
                a, b = 0.375 + k * 0.75 + rng.normal(0, 0.012), n * 0.75 + 0.375 + rng.normal(0, 0.05)
                crease(*((b, a) if turn == 0 else (a, b)), turn + rng.normal(0, 0.015), rng.uniform(0.5, 1.0), rng.uniform(0.010, 0.020), rng.choice((-1, 1)) * rng.uniform(0.0009, 0.0024), rng.normal(0, 0.05), rng.uniform(0, 0.5))


# And how it was drawn tight and let go: fine ones, most of them the way of one yarn or the other or half way between, the longer the shallower.
for long, wide, deep, many in ((0.70, 0.0060, 0.00055, 46), (0.28, 0.0045, 0.00060, 170), (0.10, 0.0035, 0.00050, 420)):
    for _ in range(many):
        way = rng.choice((0.0, 0.25, 0.5, 0.75), p=(0.32, 0.18, 0.32, 0.18)) * np.pi + rng.normal(0, 0.10)
        crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), way, long * rng.uniform(0.6, 1.4), wide * rng.uniform(0.7, 1.4), rng.choice((-1, 1)) * deep * rng.uniform(0.5, 1.5), rng.normal(0, 0.03), 0.3 * (rng.random() < 0.15))
high += cloud(64) * 0.0011
weave = rng.normal(0, 1, high.shape).astype(np.float32)
weave = (weave + np.roll(weave, 1, 0) + np.roll(weave, 1, 1)) * 0.000035
# So that a hole in it goes no further, a thicker thread every 6 mm both ways.
k = np.arange(SIZE)
threads = np.maximum(*np.meshgrid(*(np.where(k % 4 == 0, 1.0, 0.0) * (0.55 + 0.45 * rng.random(SIZE)) for _ in "xy"))).astype(np.float32)
weave += threads * 0.00010
# No yarn is as thick all along as it was spun: short darker and paler runs, along it and across.
length = np.repeat(rng.normal(0, 1, (2, SIZE, SIZE // 16)), 16, 2)
length = np.take_along_axis(length, (k + rng.integers(0, 16, (2, SIZE, 1))) % SIZE, 2)  # and none begins where the next one does
runs = length[0] + length[1].T


def save(name, high, dot, tone, rough, shade, steep=0.40):
    """`high` in metres, one every `dot`; `tone` three deep, `rough` and `shade`, 0 to 255."""
    gx, gy = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / (2 * dot), (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / (2 * dot)
    gx, gy = (steep * np.tanh(g / steep) for g in (gx, gy))  # no fold so steep that the lamp beside one's eye could miss a side of it
    n = np.dstack([-gx, gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    out = TEXTURES / name
    out.mkdir(parents=True, exist_ok=True)
    for file, a in (("nor", (n * 0.5 + 0.5) * 255), ("diff", tone), ("arm", np.dstack([shade, rough, np.zeros_like(rough)]))):
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out / f"{file}.jpg", quality=94)
    print("wrote", out, "slopes", round(float(np.abs(gx).mean()), 3), round(float(np.percentile(np.abs(gx), 98)), 3))


def soft(a, r):
    """`a` smeared `r` dots each way, round the edge and on."""
    for axis in (0, 1):
        total = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), axis), a, np.take(a, range(r), axis)], axis), axis, np.float64)
        a = ((np.take(total, range(2 * r + 1, total.shape[axis]), axis) - np.take(total, range(total.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)).astype(np.float32)
    return a


low = np.clip((soft(soft(high, 9), 9) - high) / 0.0007, -1, 1)  # how far down in a crease it is
dirt = np.clip(low, 0, 1) ** 1.2
crack = sharp * np.clip(0.4 + cloud(16) * 2.4, 0, 1)
tone = 172 * (1 + cloud(4) * 0.05 + runs * 0.022) * (1 - 0.10 * dirt) * (1 + 0.04 * np.clip(-low, 0, 1)) * (1 + 0.095 * threads) + crack * 16
rough = 158 + cloud(8) * 14 + dirt * 26 + crack * 40 - np.clip(-low, 0, 1) * 22
save("kt_crease", high + weave, DOT, np.dstack([tone, tone * (0.992 - 0.02 * dirt), tone * (0.975 - 0.05 * dirt)]), rough, 254 - dirt * 90)

# Paint, and what has hit it.
DOT = 1.6 / SIZE


def struck(many, thick, power, most):
    """What grit leaves in a coat: so `many` tries, each likelier where `thick` is near 1. How deep, where the coat has gone, and the pale lip round it."""
    deep, bare, lip = (np.zeros((SIZE, SIZE), np.float32) for _ in range(3))
    for x, y, r in zip(rng.uniform(0, SIZE, many), rng.uniform(0, SIZE, many), np.minimum(0.00055 * rng.power(power, many) ** -1.0, most)):
        if rng.random() > thick[int(y), int(x)]:
            continue
        reach = int(r * 2.4 / DOT) + 2
        k = np.arange(-reach, reach + 1)
        d = np.hypot(*np.meshgrid(k - x % 1, k - y % 1)) * DOT / r
        at = np.ix_((k + int(y)) % SIZE, (k + int(x)) % SIZE)
        deep[at] += (np.clip(1 - d * d, 0, 1) * 0.30 * r - np.exp(-((d - 1.15) / 0.28) ** 2) * 0.07 * r).astype(np.float32)
        bare[at] = np.maximum(bare[at], np.clip(1.4 - d * 1.4, 0, 1))
        lip[at] = np.maximum(lip[at], np.exp(-((d - 1.35) / 0.45) ** 2))
    return deep, bare, lip * (1 - bare)


deep, bare, lip = struck(26000, np.clip(cloud(256) * 2.6 + cloud(128) * 1.6 + 0.25, 0.03, 1), 2.3, 0.0080)  # they come in showers
# The coat itself is one colour all over: what is uneven in it is how it lies, and that only shows where the light slides along it.
chalk = cloud(512) * 0.03 + cloud(4) * 0.05 + rng.normal(0, 0.016, bare.shape)
tone = 172 * (1 + chalk) * (1 - 0.42 * bare) * (1 + 0.13 * lip)
save("kt_pitted", cloud(8) * 0.00010 + cloud(128) * 0.0014 - deep, DOT, np.dstack([tone, tone, tone * (1 - 0.03 * lip)]), 140 + chalk * 160 + bare * 40, 254 - bare * 70)

deep, bare, lip = struck(900, np.ones((SIZE, SIZE)), 1.6, 0.0050)
chalk = cloud(512) * 0.02 + rng.normal(0, 0.010, bare.shape)
tone = 172 * (1 + chalk) * (1 - 0.5 * bare) * (1 + 0.10 * lip)
save("kt_even", cloud(4) * 0.000035 + cloud(8) * 0.00005 + cloud(512) * 0.0024 - deep, DOT, np.dstack([tone] * 3), 128 + cloud(512) * 22 + bare * 60, 254 - bare * 70)


def drawn(wide, long):
    """What the rolls leave: lines all along it, `wide` dots across, that come and go over `long`."""
    n = SIZE // long
    rows = np.repeat(rng.normal(0, 1, (SIZE // wide, n)), wide, 0)
    at = np.arange(SIZE) / long
    a, t = np.floor(at).astype(int) % n, (at % 1) ** 2 * (3 - 2 * (at % 1))
    return (rows[:, a] * (1 - t) + rows[:, (a + 1) % n] * t).astype(np.float32)


line = drawn(1, 512) * 0.5 + drawn(2, 256) * 0.35 + drawn(8, 1024) * 0.45 + drawn(64, 1024) * 0.45
deep, bare, lip = struck(1600, np.ones((SIZE, SIZE)), 1.8, 0.0060)
tone = 172 * (1 + 0.055 * line + cloud(512) * 0.05) * (1 - 0.35 * bare) * (1 + 0.16 * lip)
save("kt_rolled", line * 0.000012 + cloud(512) * 0.0030 - deep, DOT, np.dstack([tone, tone * 0.997, tone * 0.985]), 128 + line * 16 + cloud(256) * 26 + bare * 50, 254 - bare * 60)


def crushed(wide, rng):
    """Thin metal that was crushed in the hand and pressed on to a wall: flats, each leaning its own way, that meet in edges; broad ones, smaller ones in those, and
    where it was crushed hardest smaller yet. As high as it stands, metres."""
    total = np.zeros((SIZE, SIZE), np.float32)
    hard = np.clip(0.55 + cloud(512) * 1.6 + cloud(256) * 0.9, 0.1, 1)
    for step, tall, where in ((0.200, 0.0160, 1.0), (0.070, 0.0085, 1.0), (0.030, 0.0031, hard), (0.014, 0.0010, hard ** 2)):
        n = round(wide / step)
        cell, flat = SIZE / n, np.zeros((SIZE, SIZE), np.float32)
        x, y, h = rng.uniform(-0.46, 0.46, (n, n)), rng.uniform(-0.46, 0.46, (n, n)), rng.normal(0, tall, (n, n))
        corner = lambda i, j: ((i + x[j % n, i % n]) * cell, (j + y[j % n, i % n]) * cell, h[j % n, i % n])
        for j in range(n):
            for i in range(n):
                a, b, c, d = corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)
                for three in (((a, b, c), (a, c, d)) if rng.random() < 0.5 else ((a, b, d), (b, c, d))):
                    (x0, y0, h0), (x1, y1, h1), (x2, y2, h2) = three
                    twice = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                    if abs(twice) < 1:
                        continue
                    us, vs = (np.arange(int(np.floor(min(q))), int(np.ceil(max(q))) + 1) for q in ((x0, x1, x2), (y0, y1, y2)))
                    u, v = np.meshgrid(us, vs)
                    one = ((u - x0) * (y2 - y0) - (x2 - x0) * (v - y0)) / twice
                    two = ((x1 - x0) * (v - y0) - (u - x0) * (y1 - y0)) / twice
                    in_ = (one >= -0.001) & (two >= -0.001) & (one + two <= 1.001)
                    flat[v[in_] % SIZE, u[in_] % SIZE] = (h0 + (h1 - h0) * one + (h2 - h0) * two)[in_]  # it goes on over its own edge
        total += (flat * where).astype(np.float32)
    return total


high = crushed(1.2, np.random.default_rng(7))
edge = np.clip((soft(high, 3) - high) / 0.00035, -1, 1)
save("kt_crush", high, 1.2 / SIZE, np.dstack([176 + edge * 10] * 3), 128 + cloud(256) * 20 + np.abs(edge) * 14, np.full(high.shape, 250.0), 0.80)
