"""Mineral decking as it is trowelled on to a ship's steel: magnesia and sawdust, ground flat. A square of 1.28 m that repeats. Drawn here, from nothing.

It has no chips in it and no speckle: soft clouds where it was mixed, the grain of the sawdust in it, a few pin holes, and the arcs the trowel left,
which are seen in how it shines and hardly at all in its colour.

python game/tools/screed.py       writes assets/textures/commons_screed/{diff,nor,arm}.jpg     arm: open, rough, how high it stands
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT, SIZE = Path(__file__).resolve().parent.parent / "assets" / "textures" / "commons_screed", 2048
METRES = 1.28
DOT = SIZE / METRES  # dots to a metre
rng = np.random.default_rng(29)


def soft(a, rx, ry=None):
    """Blurred by a gaussian of so many dots, going on over the edges."""
    ry = rx if ry is None else ry
    ky, kx = np.fft.fftfreq(SIZE)[:, None], np.fft.rfftfreq(SIZE)[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * ((kx * rx) ** 2 + (ky * ry) ** 2)), a.shape).astype(np.float32)


def cloud(r):
    a = soft(rng.standard_normal((SIZE, SIZE)).astype(np.float32), r)
    return a / a.std()


def over(draw, x, y, far):
    """Whatever crosses an edge comes in again at the other."""
    for dx in (-SIZE, 0, SIZE):
        for dy in (-SIZE, 0, SIZE):
            if -far < x + dx < SIZE + far and -far < y + dy < SIZE + far:
                draw(x + dx, y + dy)


def fibres(many, long, wide):
    """Sawdust: short thin grains, every way."""
    sheet = Image.new("L", (SIZE, SIZE), 0)
    pen = ImageDraw.Draw(sheet)
    for _ in range(many):
        a, l, v = rng.uniform(0, np.pi), rng.uniform(*long), int(rng.uniform(70, 255))
        c, s = np.cos(a) * l, np.sin(a) * l
        over(lambda x, y: pen.line([(x - c, y - s), (x + c, y + s)], fill=v, width=wide), rng.uniform(0, SIZE), rng.uniform(0, SIZE), 20)
    return soft(np.asarray(sheet, np.float32) / 255, 0.6)


def sweeps(many):
    """The trowel: an arm's length of arc after another, each a band of fine lines."""
    sheet = Image.new("L", (SIZE, SIZE), 128)
    pen = ImageDraw.Draw(sheet)
    for _ in range(many):
        r, a, turn, band = rng.uniform(0.28, 0.60) * DOT, rng.uniform(0, 360), rng.uniform(35, 80), rng.uniform(0.05, 0.16) * DOT
        x0, y0 = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        for _ in range(int(band / 9)):
            q, v = r + rng.uniform(-band, band) / 2, int(np.clip(rng.normal(128, 42), 0, 255))
            b = a + rng.uniform(-6, 6)
            over(lambda x, y: pen.arc([x - q, y - q, x + q, y + q], b, b + turn * rng.uniform(0.4, 1.0), fill=v, width=int(rng.integers(1, 3))), x0, y0, q)
    a = soft((np.asarray(sheet, np.float32) - 128) / 128, 0.8)
    return a / a.std()


pale, dark = fibres(15000, (1.5, 5.0), 1), fibres(19000, (1.5, 6.0), 1)
holes = np.zeros((SIZE, SIZE), np.float32)
ys, xs = rng.integers(0, SIZE, (2, 900))
holes[ys, xs] = rng.uniform(0.4, 1.0, 900)
holes = np.clip(soft(holes, 1.3) * 11, 0, 1)
arcs = sweeps(520)
fine = cloud(0.9)
mix = 0.55 * cloud(60) + 0.55 * cloud(22) + 0.40 * cloud(8) + 0.25 * cloud(3)
tone = 112 * (1 + 0.040 * mix + 0.035 * fine + 0.13 * pale - 0.17 * dark - 0.42 * holes + 0.012 * arcs)
OUT.mkdir(parents=True, exist_ok=True)
tint = 0.012 * cloud(40)[..., None] * np.array([1.0, 0.0, -1.0])
Image.fromarray(np.clip(tone[..., None] * (np.array([1.0, 1.0, 1.0]) + tint), 0, 255).astype(np.uint8)).save(OUT / "diff.jpg", quality=94)
high = 0.5 + 0.10 * (0.6 * cloud(5) + 0.5 * fine + 0.5 * cloud(16)) + 0.10 * pale - 0.12 * dark - 0.5 * holes
low = soft(high, 0.8)
gx, gy = np.roll(low, -1, 1) - np.roll(low, 1, 1), np.roll(low, -1, 0) - np.roll(low, 1, 0)
n = np.dstack([-gx * 1.5, gy * 1.5, np.ones_like(gx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(OUT / "nor.jpg", quality=94)
rough = np.clip(128 + 11 * arcs + 9 * mix + 8 * fine, 20, 235)
Image.fromarray(np.dstack([255 - 120 * holes, rough, np.clip(high, 0, 1) * 255]).astype(np.uint8)).save(OUT / "arm.jpg", quality=94)
print("wrote", OUT, "mean", tone.mean().round(1), "deviation", (tone.std() / tone.mean()).round(3))
