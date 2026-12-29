"""Rubber flooring with flecks in it, as in trains and hospitals: chips of a paler and a darker rubber rolled into the sheet, so that it does not
show the dirt. Drawn here, from nothing.

python game/tools/fleck.py       writes assets/textures/crew_fleck/{diff,nor,arm}.jpg, a square of 1.5 m that repeats
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT, SIZE = Path(__file__).resolve().parent.parent / "assets" / "textures" / "crew_fleck", 2048
rng = np.random.default_rng(12)


def cloud(cell):
    """Soft noise that repeats."""
    small = rng.random((SIZE // cell, SIZE // cell), np.float32)
    wide = np.tile(small, (3, 3))
    big = Image.fromarray((wide * 255).astype(np.uint8)).resize((SIZE * 3 // 1, SIZE * 3 // 1), Image.BICUBIC)
    return np.asarray(big, np.float32)[SIZE:SIZE * 2, SIZE:SIZE * 2] / 255 - 0.5


def chips(many, low, high, tone):
    """`many` flakes, `low` to `high` dots across, each a rough many-cornered thing of its own tone."""
    for _ in range(many):
        x, y, r, a = rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(low, high), rng.uniform(0, 6.28)
        n, v = rng.integers(4, 8), int(np.clip(rng.normal(*tone), 0, 255))
        ring = [(r * rng.uniform(0.5, 1.0) * np.cos(a + k * 6.283 / n), r * rng.uniform(0.35, 0.8) * np.sin(a + k * 6.283 / n)) for k in range(n)]
        for dx in (-SIZE, 0, SIZE):
            for dy in (-SIZE, 0, SIZE):
                if -20 < x + dx < SIZE + 20 and -20 < y + dy < SIZE + 20:
                    pen.polygon([(x + dx + u, y + dy + w) for u, w in ring], fill=v)


sheet = Image.new("L", (SIZE, SIZE), 104)
pen = ImageDraw.Draw(sheet)
chips(26000, 1.5, 4.0, (72, 12))
chips(15000, 1.5, 4.2, (150, 18))
chips(5200, 2.5, 6.5, (58, 12))
chips(6200, 2.5, 7.5, (205, 22))
flat = np.asarray(sheet.filter(ImageFilter.GaussianBlur(0.6)), np.float32)
tone = np.clip(flat + cloud(128) * 9 + cloud(32) * 7 + rng.normal(0, 5, flat.shape), 0, 255)
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.dstack([tone, tone * 0.995, tone * 0.97]).astype(np.uint8)).save(OUT / "diff.jpg", quality=93)
high = cloud(8) * 1.0 + cloud(32) * 1.6 + (flat - 104) / 255 * 0.7
gx, gy = np.roll(high, -1, 1) - np.roll(high, 1, 1), np.roll(high, -1, 0) - np.roll(high, 1, 0)
n = np.dstack([-gx * 1.6, gy * 1.6, np.ones_like(gx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(OUT / "nor.jpg", quality=93)
rough = np.clip(150 + cloud(64) * 60 + cloud(8) * 20 - (flat - 104) * 0.12, 0, 255)
Image.fromarray(np.dstack([np.full_like(rough, 254), rough, np.zeros_like(rough)]).astype(np.uint8)).save(OUT / "arm.jpg", quality=93)
print("wrote", OUT)
