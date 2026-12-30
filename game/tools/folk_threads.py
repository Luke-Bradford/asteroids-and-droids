"""What the Forty's clothes are knitted and woven of, drawn stitch by stitch: small squares that repeat. Nothing here is from a photograph or a scan.

python game/tools/folk_threads.py     writes assets/models/folk/weaves.png, one square under another: which way it faces (red, green), how high it
stands (blue), and where light gets in between (alpha). METRES says how far each goes.
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT, N = Path(__file__).resolve().parent.parent / "assets" / "models" / "folk", 512
METRES = {"knit": 0.080, "rib": 0.088, "cable": 0.150, "waffle": 0.064, "drill": 0.040, "wool": 0.110, "felt": 0.120, "band": 0.060}
rng = np.random.default_rng(41)
X, Y = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)


def fuzz(lo, hi, seed=0):
    """Noise that repeats, of so many bumps across."""
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(N, N)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N))
    n = np.fft.ifft2(f * ((k >= lo) & (k <= hi))).real
    return n / n.std()


def blurred(h, r):
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)) / N
    return np.fft.ifft2(np.fft.fft2(h) * np.exp(-2 * (np.pi * k * r) ** 2)).real


def yarn(x, y, x0, y0, x1, y1, wide, twist):
    """A length of yarn from one point to another, seen from above: how high, and the ply in it."""
    dx, dy = x1 - x0, y1 - y0
    l = np.hypot(dx, dy)
    t = ((x - x0) * dx + (y - y0) * dy) / l ** 2
    d = ((x - x0) * dy - (y - y0) * dx) / l / wide
    end = np.clip((np.abs(t - 0.5) - 0.5) * l / wide, 0, None)
    q = d ** 2 + end ** 2
    h = np.sqrt(np.clip(1 - q, 0, 1))
    return h * (1 + 0.10 * np.sin((t * l / wide * 1.5 + d * twist) * np.pi * 2) * (q < 1)) * (0.80 + 0.20 * np.cos((t - 0.5) * np.pi))


def stitches(nx, ny, wave=None):
    """Plain knitting: each stitch two legs that lean apart upward, set into the one below."""
    u, v = X * nx, Y * ny
    if wave is not None:
        u = u + wave
    h = np.zeros((N, N))
    fx = u % 1.0
    for k in (-1, 0, 1):
        fy = v % 1.0 + k
        for s in (-1, 1):
            h = np.maximum(h, yarn(fx, fy, 0.5 + s * 0.10, 1.12, 0.5 + s * 0.31, -0.22, 0.215, 0.8 * s) + 0.12 * (1 - fy) * 0)
    return h


def faces(h, deep):
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2
    n = np.stack([-gx * deep, gy * deep, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def knit():
    return stitches(16, 20) + 0.05 * fuzz(60, 200, 1), 0.0022


def rib():
    """Fisherman's rib: a column that stands and a column that sinks."""
    c = 0.5 + 0.5 * np.cos(X * 8 * 2 * np.pi)
    s = stitches(16, 22)
    return s * (0.45 + 0.55 * c) + 1.9 * c ** 0.8 + 0.05 * fuzz(60, 200, 2), 0.0024


def cable():
    """One plait of three between two sunk columns, and plain knitting."""
    u, v = X, Y
    h = 0.55 * stitches(30, 34)
    best = np.zeros((N, N))
    for k in range(3):
        a = 2 * np.pi * (v + k / 3)
        x = 0.5 + 0.090 * np.sin(a)
        up = 0.5 + 0.5 * np.cos(2 * a)
        d = (u - x) / 0.050
        best = np.maximum(best, np.sqrt(np.clip(1 - d ** 2, 0, 1)) * (2.6 + 1.5 * up))
    sunk = np.exp(-(((np.abs(u - 0.5) - 0.225) / 0.022) ** 2))
    side = 1.1 * (np.abs(u - 0.5) > 0.24) * (0.5 + 0.5 * np.cos((u - 0.0) * 2 * np.pi * 8))
    return h + best - 1.2 * sunk + side + 0.05 * fuzz(60, 200, 3), 0.0022


def waffle():
    """Thermal underwear."""
    a = np.abs(np.sin(X * 14 * np.pi)) ** 0.7 * np.abs(np.sin(Y * 12 * np.pi)) ** 0.7
    return 1.5 * (1 - a) + 0.25 * np.sin(Y * 96 * 2 * np.pi) * 0.5 + 0.08 * fuzz(60, 220, 4), 0.0018


def drill():
    """Heavy cotton, woven on the slant."""
    k = 40
    a = np.sin((X * k + Y * k) * 2 * np.pi)
    b = 0.5 + 0.5 * np.sin((X * k * 2) * 2 * np.pi)
    return 0.8 * a + 0.3 * b + 0.22 * fuzz(30, 160, 5), 0.0010


def wool():
    """A blanket: a two and two twill of thick soft yarn, milled until the threads are nearly lost, and hairy."""
    k = 34
    w = np.zeros((N, N))
    for i in range(k):
        pass
    a = np.sin((X * k + Y * k) * 2 * np.pi)
    c = 0.5 + 0.5 * np.cos(X * k * 2 * 2 * np.pi)
    lump = fuzz(4, 14, 7) * 0.45
    hair = sum(np.abs(fuzz(20 + 14 * j, 60 + 40 * j, 20 + j)) for j in range(3)) * 0.22
    return 0.75 * a * (1 + 0.3 * fuzz(5, 20, 8)) + 0.25 * c + lump + hair + w, 0.0017


def felt():
    return 0.5 * fuzz(6, 40, 9) + 0.45 * fuzz(40, 160, 10), 0.0012


def band():
    """The ribbed end of a sleeve: two and two, close."""
    c = 0.5 + 0.5 * np.cos(X * 9 * 2 * np.pi)
    return stitches(36, 24) * (0.4 + 0.6 * c) + 2.4 * c ** 0.7 + 0.04 * fuzz(60, 200, 11), 0.0020


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_ = []
    for n in METRES:
        h, deep = globals()[n]()
        h = blurred(h, 0.9)
        f = faces(h, deep * 1.0)
        hi = np.clip((h - np.percentile(h, 1)) / np.ptp(np.percentile(h, [1, 99])), 0, 1)
        shut = np.clip(0.5 + (h - blurred(h, 9)) / (3.2 * h.std()), 0, 1)
        all_.append(np.concatenate([f[..., :2] * 0.5 + 0.5, hi[..., None], shut[..., None]], -1))
        print(n, "leans", np.abs(f[..., :2]).mean().round(3))
    Image.fromarray((np.concatenate(all_) * 255 + 0.5).astype(np.uint8)).save(OUT / "weaves.png")


if __name__ == "__main__":
    main()
