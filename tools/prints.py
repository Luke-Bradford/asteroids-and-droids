"""The wet prints of the thing that lives aboard, a stride of four to a picture (docs/superpowers/specs/2027-01-01-the-trail.md).
python tools/prints.py  ->  game/mill/print_0.png to print_3.png (how dark, how much) and print_film.png (how smooth)"""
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
        full = rng.uniform(0.82, 1.0); lean = rng.normal(0, 0.35)
        # The sole of something heavy: wider before than behind, flat at the front where the nails are, and never twice the same.
        ang = np.arctan2(u, -v); r = np.hypot(u / 0.98, v / 1.10) * (1 + 0.035 * np.cos(ang * 2 + lean) + 0.05 * np.clip(-np.cos(ang), 0, 1)) + warp * 1.2
        pad = 1 - step(size * 1.10 - 0.007, size * 1.10 + 0.0015, r)
        # It bears on its rim, and more on one side than the other. The middle is thin, and whole patches of it never touched.
        bears = step(-0.9, 0.5, np.cos(ang - lean * 2.2) + rng.uniform(0.0, 0.8)); pad *= (0.66 + 0.34 * step(size * 0.45, size * 1.0, r)) * (0.62 + 0.38 * bears); pad *= 0.40 + 0.60 * step(0.30, 0.44, blot * 0.55 + fine * 0.45 + 0.10 * bears)
        # Dry cracks in the sole, as of old leather: the borders between cells of no two sizes.
        seeds = rng.uniform(-1.25, 1.25, (26, 2)) * size; off = np.sort(np.stack([np.hypot(u + warp * 1.6 + (fine - 0.5) * 0.010 - a, v - warp * 1.4 + (fine - 0.5) * 0.008 - b) for a, b in seeds]), axis=0); cracks = off[1] - off[0]; pad *= 0.30 + 0.70 * step(0.0008, 0.0042, cracks + (fine - 0.5) * 0.002)
        for a in np.array([-0.86, -0.30, 0.27, 0.80]) + rng.normal(0, 0.05, 4):
            # A nail is no toe: a low blunt edge at the front of the sole, that leaves a short crescent just before it, or nothing.
            if rng.random() < 0.18: continue
            tx, ty = np.sin(a) * size * 1.04, -np.cos(a) * size * 1.13; cu = (u - tx) * np.cos(a) + (v - ty) * np.sin(a); cv = -(u - tx) * np.sin(a) + (v - ty) * np.cos(a) + cu * cu * 16
            pad = np.maximum(pad, (1 - step(0.0125, 0.0165, np.abs(cu) + warp * 0.3)) * (1 - step(0.0030, 0.0058, np.abs(cv))) * rng.uniform(0.45, 0.95))
        # Where it pushed off, a little is dragged after.
        comb = noise(rng, (1, w * 2), 7, 3)[0]; grain = comb[np.clip(((u + 0.5) * DOTS).astype(int), 0, w * 2 - 1)] * 0.7 + noise(rng, (h, w), 20, 3) * 0.3
        slip = rng.choice([1.3, 1.6, 2.1, 3.0]); drag = (1 - step(size * 0.55, size * 1.0, np.abs(u + warp * 1.5 + 0.10 * (v - size) * lean))) * step(0.0, 0.02, v - size * 0.6) * (1 - step(size * 1.0, size * slip, v + warp * 3)) * step(0.44, 0.68, grain)
        film = np.maximum(film, np.maximum(pad * full, drag * 0.75 * full))
    for _ in range(26):
        dx, dy, dr = rng.normal(0, 0.15), rng.uniform(-0.46, 0.46), abs(rng.normal(0, 0.0035)) + 0.0022; film = np.maximum(film, (1 - step(dr * 0.8, dr * 1.15, np.hypot(x - dx, (y - dy) * 0.8))) * 0.9)
    film *= 0.66 + 0.34 * step(0.30, 0.52, blot * 0.6 + fine * 0.4)
    edge = np.minimum(np.minimum(x + WIDE / 2, WIDE / 2 - x), np.minimum(y + LONG / 2, LONG / 2 - y)); film *= step(0.0, 0.015, edge)
    soil = noise(rng, (h, w), 14); out = np.zeros((h, w, 4)); out[..., 0] = 0.090 + 0.05 * soil; out[..., 1] = 0.082 + 0.04 * soil; out[..., 2] = 0.070 + 0.03 * soil; out[..., 3] = film * 0.94
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    for k in range(4): stride(11 + k).save(OUT / f"print_{k}.png", optimize=True)
    # Shade, roughness, metal: a film of water is all one.
    Image.new("RGB", (16, 16), (255, 18, 0)).save(OUT / "print_film.png")
