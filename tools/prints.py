"""The wet prints of the thing that lives aboard, a stride of four to a picture (docs/superpowers/specs/2027-01-01-the-trail.md).
python tools/prints.py  ->  game/mill/print_0.png, print_1.png (how dark, how much) and print_film.png (how smooth)"""
import numpy as np
from pathlib import Path
from PIL import Image

WIDE, LONG, DOTS = 0.64, 1.00, 640  # metres, metres, pixels to a metre
OUT = Path(__file__).resolve().parent.parent / "game/mill"


def noise(rng, shape, cell, octaves=4):
    out = np.zeros(shape); much = 1.0; total = 0.0
    for o in range(octaves):
        n = max(1, int(cell / 2 ** o)); h, w = shape[0] // n + 3, shape[1] // n + 3; grid = rng.random((h, w))
        y = np.arange(shape[0]) / n; x = np.arange(shape[1]) / n; yi, xi = y.astype(int), x.astype(int)
        fy = y - yi; fx = x - xi; fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = (fx * fx * (3 - 2 * fx))[None, :]
        a = grid[np.ix_(yi, xi)]; b = grid[np.ix_(yi, xi + 1)]; c = grid[np.ix_(yi + 1, xi)]; d = grid[np.ix_(yi + 1, xi + 1)]
        out += much * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); total += much; much *= 0.5
    return out / total


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def stride(seed):
    rng = np.random.default_rng(seed); h, w = int(LONG * DOTS), int(WIDE * DOTS)
    y = (np.arange(h)[:, None] + 0.5) / DOTS - LONG / 2; x = (np.arange(w)[None, :] + 0.5) / DOTS - WIDE / 2  # the way it goes is up: -y
    y, x = np.broadcast_to(y, (h, w)), np.broadcast_to(x, (h, w)); film = np.zeros((h, w))
    warp = (noise(rng, (h, w), 40) - 0.5) * 0.020; fine = noise(rng, (h, w), 9); blot = noise(rng, (h, w), 26)
    # At a run the hind foot comes down just behind where the fore foot was, a little within it.
    for side, fore, size in ((-1, -0.36, 0.068), (-1, -0.16, 0.061), (1, 0.13, 0.068), (1, 0.33, 0.061)):
        cx = side * 0.135 * (0.94 if size < 0.065 else 1.0) + rng.normal(0, 0.012); cy = fore + rng.normal(0, 0.015); turn = side * 0.16 + rng.normal(0, 0.10)
        u = (x - cx) * np.cos(turn) + (y - cy) * np.sin(turn); v = -(x - cx) * np.sin(turn) + (y - cy) * np.cos(turn)
        full = rng.uniform(0.72, 1.0); r = np.hypot(u / 0.96, v / 1.06) + warp
        pad = 1 - step(size - 0.006, size + 0.001, r)
        # It bears on the rim of its sole and on the front: the middle is thin, with dry cracks across it.
        pad *= 0.55 + 0.45 * step(size * 0.35, size * 0.9, r + v * -0.25); cracks = np.abs(np.sin(u * 190 + warp * 260) + 0.7 * np.sin(v * 150 + fine * 5)); pad *= 0.35 + 0.65 * step(0.05, 0.30, cracks)
        for k, a in enumerate((np.array([-0.98, -0.36, 0.30, 0.92]) + rng.normal(0, 0.05, 4))):
            tx, ty = np.sin(a) * size * 0.98, -np.cos(a) * size * 1.02; tr = size * (0.315 - 0.05 * abs(a)); off = np.hypot((u - tx) * 0.86, (v - ty) * 1.05) + warp * 0.7
            # A toe is a blunt lump of the same foot: a thin dry line parts it from the pad.
            pad *= 1 - 0.75 * np.exp(-((off - tr - 0.0022) / 0.0016) ** 2) * (v < ty + tr * 0.9); pad = np.maximum(pad, (1 - step(tr - 0.004, tr + 0.001, off)) * rng.uniform(0.70, 1.0))
        # Where it pushed off, a little is dragged after.
        comb = noise(rng, (1, w * 2), 7, 3)[0]; grain = comb[np.clip(((u + 0.5) * DOTS).astype(int), 0, w * 2 - 1)] * 0.7 + noise(rng, (h, w), 20, 3) * 0.3
        drag = (1 - step(size * 0.55, size * 0.95, np.abs(u + warp))) * step(0.0, 0.02, v - size * 0.6) * (1 - step(size * 1.1, size * 2.6, v)) * step(0.46, 0.66, grain)
        film = np.maximum(film, np.maximum(pad * full, drag * 0.55 * full))
    for _ in range(26):
        dx, dy, dr = rng.normal(0, 0.15), rng.uniform(-0.46, 0.46), abs(rng.normal(0, 0.0035)) + 0.0022; film = np.maximum(film, (1 - step(dr * 0.8, dr * 1.15, np.hypot(x - dx, (y - dy) * 0.8))) * 0.9)
    film *= 0.45 + 0.55 * step(0.30, 0.52, blot * 0.6 + fine * 0.4)
    edge = np.minimum(np.minimum(x + WIDE / 2, WIDE / 2 - x), np.minimum(y + LONG / 2, LONG / 2 - y)); film *= step(0.0, 0.015, edge)
    soil = noise(rng, (h, w), 14); out = np.zeros((h, w, 4)); out[..., 0] = 0.155 + 0.05 * soil; out[..., 1] = 0.140 + 0.04 * soil; out[..., 2] = 0.118 + 0.03 * soil; out[..., 3] = film * 0.80
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    for k in range(2): stride(11 + k).save(OUT / f"print_{k}.png", optimize=True)
    # Shade, roughness, metal: a film of water is all one.
    Image.new("RGB", (16, 16), (255, 18, 0)).save(OUT / "print_film.png")
