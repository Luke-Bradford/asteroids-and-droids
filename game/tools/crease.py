"""Woven cloth, coated, that was folded away in a locker, laid out, stretched, and left in the sun for a hundred years: creases of every length
across it, sharp at the bottom, a square of old folds every three quarters of a metre, and its coat cracked pale along the worst of them. It is
what the Kettle is wrapped in (tools/blender/kettle_out.py). Drawn here, from nothing.

And what is painted on her, that grit has been coming at for as long: pitted all over, each pit with a pale lip. That is of what stood in its way. On
the tanks, that were sprayed once and are thick, it is an even coat with the grain of an orange, and hardly a mark. And what was never painted: plate as
it came from the rolls, drawn all one way.

python game/tools/crease.py      writes assets/textures/kt_crease/{diff,nor,arm}.jpg, a square of 3 m that repeats, and kt_pitted, kt_even and
                                 kt_rolled, of 1.6 m
"""
from pathlib import Path

import numpy as np
from PIL import Image

TEXTURES, SIZE, WIDE = Path(__file__).resolve().parent.parent / "assets" / "textures", 2048, 3.0
DOT = WIDE / SIZE
rng = np.random.default_rng(31)
high, sharp, taken = (np.zeros((SIZE, SIZE), np.float32) for _ in range(3))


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
            if rng.random() < 0.45:
                a, b = 0.375 + k * 0.75 + rng.normal(0, 0.012), n * 0.75 + 0.375 + rng.normal(0, 0.05)
                crease(*((b, a) if turn == 0 else (a, b)), turn + rng.normal(0, 0.015), rng.uniform(0.5, 1.0), rng.uniform(0.010, 0.020), rng.choice((-1, 1)) * rng.uniform(0.0009, 0.0024), rng.normal(0, 0.05), rng.uniform(0, 0.5))


def fold(x, y, turn, long, wide, deep, twigs, whole=False):
    """What a hand makes that drags at stiff cloth: it wanders, gets deeper and shallower, throws off one or two of its kind to a side, and dies out.
    `whole`: it begins as deep as it is, for it comes off another. Where one lies already the next one stops: cloth that is folded one way does not fold the other."""
    n = max(6, int(long / 0.02))
    ways = turn + np.cumsum(rng.normal(0, 0.055, n)) + 0.35 * np.sin(np.linspace(0, rng.uniform(2, 6), n) + rng.uniform(0, 6))
    path = np.cumsum(np.column_stack([np.cos(ways), np.sin(ways)]) * long / n, 0)
    path -= path[0] if whole else path[n // 2]
    t = np.linspace(0, 1, n)
    much = np.clip(np.minimum(np.ones(n) if whole else t / 0.35, (1 - t) / 0.55), 0, 1) ** 1.2 * (0.72 + 0.28 * np.sin(t * rng.uniform(5, 12) + rng.uniform(0, 6)))
    edge = wide * 4
    lo, hi = np.floor((path.min(0) - edge) / DOT).astype(int), np.ceil((path.max(0) + edge) / DOT).astype(int)
    dx, dy = np.meshgrid(np.arange(lo[0], hi[0]) * DOT, np.arange(lo[1], hi[1]) * DOT)
    best, q, side = np.full(dx.shape, 1e9, np.float32), np.zeros(dx.shape, np.float32), np.zeros(dx.shape, np.float32)
    for (ax, ay), (bx, by), a, b in zip(path, path[1:], much, much[1:]):
        ex, ey = bx - ax, by - ay
        w = np.clip(((dx - ax) * ex + (dy - ay) * ey) / (ex * ex + ey * ey), 0, 1)
        px, py = dx - ax - w * ex, dy - ay - w * ey
        d = np.hypot(px, py)
        near = d < best
        best[near], q[near], side[near] = d[near], (a + (b - a) * w)[near], (ex * py - ey * px)[near]
    fall = np.exp(-best / (wide * np.where(side > 0, 1.0, 0.5) * (0.45 + 0.55 * q) + 1e-6)) * q
    i, j = (np.arange(lo[1], hi[1]) + int(y / DOT)) % SIZE, (np.arange(lo[0], hi[0]) + int(x / DOT)) % SIZE
    there = np.ix_(i, j)
    high[there] -= (fall * deep * (1 if whole else 1 - 0.9 * np.clip(taken[there] * 1.6, 0, 1))).astype(np.float32)
    taken[there] = np.maximum(taken[there], (np.exp(-(best / (wide * 2.6)) ** 2) * q).astype(np.float32))
    for _ in range(twigs):
        k = int(n * rng.uniform(0.35, 0.75))
        fold(x + path[k, 0], y + path[k, 1], ways[k] + rng.choice((-1, 1)) * rng.uniform(0.35, 0.85), long * rng.uniform(0.25, 0.5), wide * 0.75, deep * much[k] * 0.8, int(rng.random() < 0.35), True)


# And how it was drawn tight, trodden on, and let go: they come in sheaves, each lot roughly one way, and hardly one of them runs straight.
for _ in range(13):
    x, y, turn = rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi)
    for _ in range(rng.integers(3, 8)):
        fold(x + rng.normal(0, 0.20), y + rng.normal(0, 0.20), turn + rng.normal(0, 0.30), rng.uniform(0.25, 1.05), rng.uniform(0.012, 0.034), rng.choice((-1, 1, 1)) * rng.uniform(0.0025, 0.0080), rng.integers(0, 3))
for _ in range(85):  # what is too stiff to crease only rolls
    fold(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.5, 1.5), rng.uniform(0.030, 0.070), rng.choice((-1, 1)) * rng.uniform(0.005, 0.013), 0)
for _ in range(240):
    crease(rng.uniform(0, WIDE), rng.uniform(0, WIDE), rng.uniform(0, np.pi), rng.uniform(0.05, 0.26), rng.uniform(0.0050, 0.0120), rng.choice((-1, 1)) * rng.uniform(0.0002, 0.0011), rng.normal(0, 1.2), 0)
high += cloud(128) * 0.010 + cloud(32) * 0.0016
weave = rng.normal(0, 1, high.shape).astype(np.float32)
weave = (weave + np.roll(weave, 1, 0) + np.roll(weave, 1, 1)) * 0.00006
# So that a hole in it goes no further, a thicker thread every 6 mm both ways.
k = np.arange(SIZE)
threads = np.maximum(*np.meshgrid(*(np.where(k % 4 == 0, 1.0, 0.0) * (0.55 + 0.45 * rng.random(SIZE)) for _ in "xy"))).astype(np.float32)
weave += threads * 0.00007
# No yarn is as thick all along as it was spun: short darker and paler runs, along it and across.
length = np.repeat(rng.normal(0, 1, (2, SIZE, SIZE // 16)), 16, 2)
length = np.take_along_axis(length, (k + rng.integers(0, 16, (2, SIZE, 1))) % SIZE, 2)  # and none begins where the next one does
runs = length[0] + length[1].T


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
tone = 172 * (1 + cloud(256) * 0.15 + cloud(64) * 0.10 + cloud(16) * 0.08 + cloud(8) * 0.09 + runs * 0.020) * (1 - 0.09 * dirt) * (1 + 0.04 * np.clip(-low, 0, 1)) * (1 + 0.095 * threads) + crack * 22
rough = 158 + cloud(64) * 50 + cloud(8) * 18 + dirt * 26 + crack * 40 - np.clip(-low, 0, 1) * 22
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
