"""Crushed rock and gritted deck paint, seen from straight above: two pictures that repeat. Drawn here, from nothing.

Every stone is a lump cut by a few flat breaks, dropped where the ones before it left room, small ones first. tools/blender/decks.py cuts its big
ones the same way, so that a heap goes on from what was modelled into what is only drawn, and nobody can say where.

python game/tools/rubble.py       writes assets/textures/{deck_rubble,deck_grit,deck_tread}/{diff,nor,arm}.jpg     arm: open, rough, how high it stands
"""
from pathlib import Path

import numpy as np
from PIL import Image

HOME = Path(__file__).resolve().parent.parent / "assets" / "textures"
rng = np.random.default_rng(41)

# What the rock is: colour in linear light, and how much of it. The seam it was cut from is dark; what came with it is not.
KINDS = [((0.062, 0.061, 0.063), 0.56), ((0.118, 0.104, 0.090), 0.27), ((0.235, 0.225, 0.205), 0.08), ((0.088, 0.064, 0.050), 0.09)]
DUST = np.array((0.110, 0.103, 0.094), np.float32)


def soft(a, r):
    """Blurred by a gaussian of `r` dots, going on over the edges."""
    f = np.fft.rfft2(a)
    ky, kx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * r) ** 2 * (kx ** 2 + ky ** 2)), a.shape).astype(np.float32)


def cloud(size, r):
    a = soft(rng.standard_normal((size, size)).astype(np.float32), r)
    return a / a.std()


def lump(r, flat=0.75):
    """One broken stone, `r` dots from its middle to its rim: how high each dot of its square stands, nothing where it is not, and which break it is of."""
    n = int(np.ceil(r)) + 1
    y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32)
    turn, long = rng.uniform(0, np.pi), rng.uniform(0.62, 1.0)
    c, s = np.cos(turn), np.sin(turn)
    x, y = c * x + s * y, (-s * x + c * y) / long
    there = np.ones(x.shape, bool)
    m = rng.integers(5, 8)
    a = np.sort(rng.uniform(0, 2 * np.pi, m)) + rng.uniform(0, 1)
    a = np.linspace(0, 2 * np.pi, m, endpoint=False) + (a - np.linspace(0, 2 * np.pi, m, endpoint=False)) * 0.25
    for k in a:
        there &= x * np.cos(k) + y * np.sin(k) < r * rng.uniform(0.72, 0.98)
    tops = [np.full(x.shape, r * flat * rng.uniform(0.65, 1.0), np.float32) - (x * rng.uniform(-0.35, 0.35) + y * rng.uniform(-0.35, 0.35))]
    for k in range(rng.integers(3, 6)):
        w, tilt = rng.uniform(0, 2 * np.pi), rng.uniform(0.5, 2.2)
        tops.append(r * rng.uniform(0.75, 1.25) * flat - tilt * (x * np.cos(w) + y * np.sin(w)) + r * 0.25)
    tops = np.stack(tops)
    return np.where(there, np.maximum(tops.min(0), r * 0.12), -1e6), there, tops.argmin(0)


def rubble(size=2048):
    """A metre of it."""
    high = cloud(size, 40) * 1.5 + cloud(size, 14) * 1.5 + cloud(size, 2) * 0.8
    col = np.repeat(DUST[None, None], size, 0).repeat(size, 1) * (1 + 0.10 * cloud(size, 1.0)[..., None] + 0.08 * cloud(size, 9)[..., None])
    rough = np.full((size, size), 0.96, np.float32)
    # How many of each size there are, in dots from the middle: as a crusher leaves them, many small to one great.
    lots = [(rng.uniform(2.0, 4.0, 30000), 0.40), (rng.uniform(4, 9, 15000), 0.25), (rng.uniform(8, 16, 5200), 0.20), (rng.uniform(15, 27, 1500), 0.15), (rng.uniform(26, 42, 330), 0.15), (rng.uniform(10, 24, 1500), 0.30), (rng.uniform(2.0, 7.0, 16000), 0.15)]
    odds = np.cumsum([k[1] for k in KINDS])
    tones = np.array([k[0] for k in KINDS], np.float32)
    for sizes, sunk in lots:
        for r in sizes:
            h, there, side = lump(float(r))
            n = h.shape[0] // 2
            cx, cy = rng.integers(0, size, 2)
            ys, xs = (np.arange(-n, n + 1) + cy) % size, (np.arange(-n, n + 1) + cx) % size
            box = np.ix_(ys, xs)
            under = high[box]
            stand = np.percentile(under[there], 55) - sunk * r
            top = h + stand
            win = top > under
            if not win.any():
                continue
            high[box] = np.where(win, top, under)
            tone = tones[min(np.searchsorted(odds, rng.random()), 3)] * rng.uniform(0.72, 1.32)
            # Dust lies on what looks up, least on what was broken last.
            shade = (0.90 + 0.05 * (side % 5))[..., None]
            lies = np.clip((side == 0) * 0.30 + 0.06, 0, 1)[..., None] * rng.uniform(0.0, 1.2)
            c = tone * shade * (1 - lies) + DUST * lies
            col[box] = np.where(win[..., None], c, col[box])
            rough[box] = np.where(win, rng.uniform(0.74, 0.92), rough[box])
    col *= 1 + 0.06 * rng.standard_normal((size, size, 1)).astype(np.float32)
    write("deck_rubble", col, high, rough, 1.0, [(2, 0.30), (6, 0.42), (18, 0.40)], 30)


def grit(size=1024):
    """Forty centimetres of two-pack paint with sharp sand thrown into it while it was wet, and rolled over once more. Trodden: the tallest grains have lost their paint."""
    high = np.zeros((size, size), np.float32)
    for r in np.concatenate([rng.uniform(1.4, 2.6, 30000), rng.uniform(2.4, 4.0, 13000)]):
        h, there, _ = lump(float(r), 0.9)
        n = h.shape[0] // 2
        cx, cy = rng.integers(0, size, 2)
        box = np.ix_((np.arange(-n, n + 1) + cy) % size, (np.arange(-n, n + 1) + cx) % size)
        high[box] = np.maximum(high[box], h + 0.25 * high[box])
    high = soft(high, 0.9) + cloud(size, 16) * 0.12 + cloud(size, 40) * 0.08
    open_ = high - soft(high, 6)
    tone = np.clip(1 + 0.11 * open_ + 0.03 * cloud(size, 30), 0.5, 1.6)
    col = np.repeat((0.30 * tone)[..., None], 3, 2).astype(np.float32)
    write("deck_grit", col, high, np.full((size, size), 0.62, np.float32), 0.8, [(2, 0.5), (6, 0.5)], 5)


def tread():
    """The lids of the gutters: a scan of tread plate, with how high it stands put where the shader looks for it."""
    was = HOME / "DiamondPlate008C"
    size = Image.open(was / "nor.jpg").size
    high = np.asarray(Image.open(was / "disp.jpg").convert("L").resize(size), np.float32) / 255
    grey = np.asarray(Image.open(was / "diff.jpg").convert("L"), np.float32) / 255
    grey = 0.55 * (grey / grey.mean())
    low, top = np.percentile(high, 5), np.percentile(high, 99)
    high = np.clip((high - low) / (top - low), 0, 1)
    out = HOME / "deck_tread"
    out.mkdir(parents=True, exist_ok=True)
    dots = lambda *a: Image.fromarray((np.clip(np.stack(a, -1), 0, 1) * 255 + 0.5).astype(np.uint8))
    dots(grey, grey, grey).save(out / "diff.jpg", quality=93)
    dots(np.clip(0.75 + 0.5 * high, 0, 1), np.full(size[::-1], 0.6), high).save(out / "arm.jpg", quality=93)
    Image.open(was / "nor.jpg").save(out / "nor.jpg", quality=95)
    print("wrote", out)


def write(name, col, high, rough, steep, shut, tall):
    out = HOME / name
    out.mkdir(parents=True, exist_ok=True)
    gx, gy = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) * 0.5 * steep, (np.roll(high, -1, 0) - np.roll(high, 1, 0)) * 0.5 * steep
    long = np.sqrt(gx ** 2 + gy ** 2 + 1)
    nor = np.stack([-gx / long, gy / long, 1 / long], -1)  # up the picture is y, as the engine has it
    open_ = np.ones_like(high)
    for r, much in shut:
        open_ *= np.clip(1 - much * np.clip((soft(high, r) - high) / r, 0, 1.2), 0.12, 1)
    high = high - soft(high, 90)
    low, top = np.percentile(high, 1), np.percentile(high, 99.5)
    up = np.clip((high - low) / (top - low), 0, 1)
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, None) ** (1 / 2.4) - 0.055)
    for part, a in (("diff", srgb), ("nor", nor * 0.5 + 0.5), ("arm", np.stack([open_, rough, up], -1))):
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / f"{part}.jpg", quality=93, subsampling=0)
    print("wrote", out, "mean", col.reshape(-1, 3).mean(0).round(3), "open", open_.mean().round(3))


rubble()
grit()
tread()
