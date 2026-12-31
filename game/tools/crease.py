"""Woven cloth, coated, that was folded away in a locker, laid out, stretched, and left in the sun for a hundred years: creases of every length
across it, sharp at the bottom, a square of old folds every three quarters of a metre, and its coat cracked pale along the worst of them. It is
what the Kettle is wrapped in (tools/blender/kettle_out.py). Drawn here, from nothing.

python game/tools/crease.py      writes assets/textures/kt_crease/{diff,nor,arm}.jpg, a square of 3 m that repeats
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT, SIZE, WIDE = Path(__file__).resolve().parent.parent / "assets" / "textures" / "kt_crease", 2048, 3.0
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
for _ in range(30):
    x, y, turn = rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi)
    for _ in range(rng.integers(4, 11)):
        crease((x + rng.normal(0, 0.16)) % WIDE, (y + rng.normal(0, 0.16)) % WIDE, turn + rng.normal(0, 0.22), rng.uniform(0.18, 0.95), rng.uniform(0.013, 0.038),
               rng.choice((-1, 1, 1)) * rng.uniform(0.0022, 0.0075), rng.normal(0, 0.55), rng.choice((0, 0, 0, 0, 0.5)))
for _ in range(110):  # what is too stiff to crease only rolls
    crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.6, 1.9), rng.uniform(0.030, 0.075), rng.choice((-1, 1)) * rng.uniform(0.005, 0.013), rng.normal(0, 0.12), 0)
for _ in range(260):
    crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.05, 0.26), rng.uniform(0.0050, 0.0120), rng.choice((-1, 1)) * rng.uniform(0.0002, 0.0011), rng.normal(0, 1.2), 0)
high += cloud(128) * 0.010 + cloud(32) * 0.0016
weave = rng.normal(0, 1, high.shape).astype(np.float32)
weave = (weave + np.roll(weave, 1, 0) + np.roll(weave, 1, 1)) * 0.00004

gx, gy = (np.roll(high + weave, -1, 1) - np.roll(high + weave, 1, 1)) / (2 * DOT), (np.roll(high + weave, -1, 0) - np.roll(high + weave, 1, 0)) / (2 * DOT)
n = np.dstack([-gx, gy, np.ones_like(gx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(OUT / "nor.jpg", quality=94)


def soft(a, r):
    """`a` smeared `r` dots each way, round the edge and on."""
    for axis in (0, 1):
        total = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), axis), a, np.take(a, range(r), axis)], axis), axis, np.float64)
        a = ((np.take(total, range(2 * r + 1, total.shape[axis]), axis) - np.take(total, range(total.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)).astype(np.float32)
    return a


low = np.clip((soft(soft(high, 9), 9) - high) / 0.0022, -1, 1)  # how far down in a crease it is
dirt = np.clip(low, 0, 1) ** 1.2
crack = sharp * np.clip(0.4 + cloud(16) * 2.4, 0, 1)
tone = 176 * (1 + cloud(256) * 0.10 + cloud(64) * 0.07 + cloud(8) * 0.03) * (1 - 0.09 * dirt) * (1 + 0.05 * np.clip(-low, 0, 1)) + crack * 16
Image.fromarray(np.clip(np.dstack([tone, tone * (0.992 - 0.02 * dirt), tone * (0.975 - 0.05 * dirt)]), 0, 255).astype(np.uint8)).save(OUT / "diff.jpg", quality=93)
rough = np.clip(158 + cloud(64) * 50 + cloud(8) * 18 + dirt * 26 + crack * 40 - np.clip(-low, 0, 1) * 22, 0, 255)
Image.fromarray(np.dstack([np.clip(254 - dirt * 90, 0, 255), rough, np.zeros_like(rough)]).astype(np.uint8)).save(OUT / "arm.jpg", quality=93)
print("wrote", OUT, "slopes", round(float(np.abs(gx).mean()), 3), round(float(np.percentile(np.abs(gx), 98)), 3))
