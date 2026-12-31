"""Woven cloth, coated, that was folded away in a locker, laid out, stretched, and left in the sun for a hundred years: creases of every length
across it, sharp at the bottom, a square of old folds every three quarters of a metre, and its coat cracked pale along the worst of them. It is
what the Kettle is wrapped in (tools/blender/kettle_out.py). Drawn here, from nothing.

And what is painted on her, that grit has been coming at for as long: chalky, and pitted all over, each pit with a pale lip.

python game/tools/crease.py      writes assets/textures/kt_crease/{diff,nor,arm}.jpg, a square of 3 m that repeats, and kt_pitted, one of 1.6 m
"""
from pathlib import Path

import numpy as np
from PIL import Image

TEXTURES, SIZE, WIDE = Path(__file__).resolve().parent.parent / "assets" / "textures", 2048, 3.0
DOT = WIDE / SIZE
rng = np.random.default_rng(31)
high, sharp = np.zeros((SIZE, SIZE), np.float32), np.zeros((SIZE, SIZE), np.float32)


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
    v = v - bend * u * u - 0.35 * wide * np.sin(u / long * 9 + x * 40)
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
            if rng.random() < 0.8:
                a, b = 0.375 + k * 0.75 + rng.normal(0, 0.012), n * 0.75 + 0.375 + rng.normal(0, 0.05)
                crease(*((b, a) if turn == 0 else (a, b)), turn + rng.normal(0, 0.015), rng.uniform(0.5, 1.0), rng.uniform(0.010, 0.020), rng.choice((-1, 1)) * rng.uniform(0.0015, 0.0034), rng.normal(0, 0.02), rng.uniform(0, 0.9))
# And how it was drawn tight, trodden on, and let go: they come in sheaves, each lot roughly one way.
for _ in range(17):
    x, y, turn = rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi)
    for _ in range(rng.integers(4, 11)):
        crease((x + rng.normal(0, 0.16)) % WIDE, (y + rng.normal(0, 0.16)) % WIDE, turn + rng.normal(0, 0.22), rng.uniform(0.18, 0.95), rng.uniform(0.013, 0.038),
               rng.choice((-1, 1, 1)) * rng.uniform(0.0022, 0.0075), rng.normal(0, 0.55), rng.choice((0, 0, 0, 0, 0.5)))
for _ in range(110):  # what is too stiff to crease only rolls
    crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.6, 1.9), rng.uniform(0.030, 0.075), rng.choice((-1, 1)) * rng.uniform(0.005, 0.013), rng.normal(0, 0.12), 0)
for _ in range(240):
    crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.05, 0.26), rng.uniform(0.0050, 0.0120), rng.choice((-1, 1)) * rng.uniform(0.0002, 0.0011), rng.normal(0, 1.2), 0)
high += cloud(128) * 0.010 + cloud(32) * 0.0016
weave = rng.normal(0, 1, high.shape).astype(np.float32)
weave = (weave + np.roll(weave, 1, 0) + np.roll(weave, 1, 1)) * 0.00006
# So that a hole in it goes no further, a thicker thread every 12 mm both ways.
k = np.arange(SIZE)
threads = np.maximum(*np.meshgrid(*(np.where(k % 8 == 0, 1.0, np.where(k % 8 == 1, 0.55, 0.0)) * (0.75 + 0.25 * rng.random(SIZE)) for _ in "xy"))).astype(np.float32)
weave += threads * 0.00016
# No yarn is as thick all along as it was spun: short darker and paler runs, along it and across.
runs = np.repeat(rng.normal(0, 1, (SIZE, SIZE // 16)), 16, 1) + np.repeat(rng.normal(0, 1, (SIZE // 16, SIZE)), 16, 0)


def save(name, high, dot, tone, rough, shade):
    """`high` in metres, one every `dot`; `tone` three deep, `rough` and `shade`, 0 to 255."""
    gx, gy = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / (2 * dot), (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / (2 * dot)
    gx, gy = (0.40 * np.tanh(g / 0.40) for g in (gx, gy))  # no fold so steep that the lamp beside one's eye could miss a side of it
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


low = np.clip((soft(soft(high, 9), 9) - high) / 0.0022, -1, 1)  # how far down in a crease it is
dirt = np.clip(low, 0, 1) ** 1.2
crack = sharp * np.clip(0.4 + cloud(16) * 2.4, 0, 1)
tone = 172 * (1 + cloud(256) * 0.15 + cloud(64) * 0.10 + cloud(16) * 0.08 + cloud(8) * 0.09 + runs * 0.034) * (1 - 0.09 * dirt) * (1 + 0.04 * np.clip(-low, 0, 1)) * (1 + 0.11 * threads) + crack * 22
rough = 158 + cloud(64) * 50 + cloud(8) * 18 + dirt * 26 + crack * 40 - np.clip(-low, 0, 1) * 22
save("kt_crease", high + weave, DOT, np.dstack([tone, tone * (0.992 - 0.02 * dirt), tone * (0.975 - 0.05 * dirt)]), rough, 254 - dirt * 90)

# Paint, and what has hit it.
DOT = 1.6 / SIZE
high, bare, lip = cloud(8) * 0.00010 + cloud(64) * 0.0011, np.zeros((SIZE, SIZE), np.float32), np.zeros((SIZE, SIZE), np.float32)
thick = np.clip(cloud(256) * 2.6 + cloud(128) * 1.6 + 0.25, 0.03, 1)  # they come in showers
for x, y, r in zip(rng.uniform(0, SIZE, 26000), rng.uniform(0, SIZE, 26000), np.minimum(0.00055 * rng.power(2.3, 26000) ** -1.0, 0.0080)):
    if rng.random() > thick[int(y), int(x)]:
        continue
    reach = int(r * 2.4 / DOT) + 2
    k = np.arange(-reach, reach + 1)
    d = np.hypot(*np.meshgrid(k - x % 1, k - y % 1)) * DOT / r
    at = np.ix_((k + int(y)) % SIZE, (k + int(x)) % SIZE)
    high[at] -= (np.clip(1 - d * d, 0, 1) * 0.30 * r - np.exp(-((d - 1.15) / 0.28) ** 2) * 0.07 * r).astype(np.float32)
    bare[at] = np.maximum(bare[at], np.clip(1.4 - d * 1.4, 0, 1))
    lip[at] = np.maximum(lip[at], np.exp(-((d - 1.35) / 0.45) ** 2))
lip *= 1 - bare
chalk = cloud(256) * 0.11 + cloud(64) * 0.07 + cloud(16) * 0.07 + cloud(4) * 0.10 + rng.normal(0, 0.026, high.shape)
tone = 172 * (1 + chalk) * (1 - 0.42 * bare) * (1 + 0.13 * lip)
save("kt_pitted", high, DOT, np.dstack([tone, tone, tone * (1 - 0.03 * lip)]), 140 + chalk * 160 + bare * 40, 254 - bare * 70)
