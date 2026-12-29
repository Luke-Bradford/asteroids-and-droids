"""Measures a picture of the game against real photographs. Needs Pillow and numpy.

  python measure.py inside picture.png ...
  python measure.py space  --crop 0,385,1600,600 picture.png     (crop to the hull, in 1600-wide pixels)

Give it pictures without screen text, and without the droid-eye effect: grain counts as detail and would cheat.
Ranges come from the photographs listed in docs/art/the-look.md, 27 December 2026."""
import sys
import numpy as np
from PIL import Image

# name: (low, high, what it means)
INSIDE = {
    "middle": (40, 135, "middle tone, 0 to 255"),
    "bright": (125, 250, "the tone only 5% of the picture is above"),
    "black": (0, 11, "% of the picture under 6: nothing to see there"),
    "dark": (0, 22, "% under 16: all but black"),
    "seen": (80, 100, "% of 40-pixel squares with light to see by"),
    "spread": (1.5, 14.5, "bright divided by middle, as real light"),
    "small": (3.5, 18, "contrast of detail 1 to 2 pixels wide, %"),
    "ratio": (0.43, 3, "small detail divided by large shapes"),
    "blank": (0, 10, "% of the seen squares with nothing in them"),
}
SPACE = INSIDE | {
    "middle": (45, 180, INSIDE["middle"][2]), "bright": (170, 252, INSIDE["bright"][2]), "black": (0, 17, INSIDE["black"][2]), "dark": (0, 30, INSIDE["dark"][2]),
    "seen": (70, 100, INSIDE["seen"][2]), "spread": (1.5, 19, INSIDE["spread"][2]), "small": (2, 18, INSIDE["small"][2]),
    "ratio": (0.4, 3, INSIDE["ratio"][2]), "blank": (0, 15, INSIDE["blank"][2])}


def blur(a, s):
    if s >= 4:  # blur a smaller copy: the same answer, far quicker
        f = int(s // 2); h, w = a.shape; H, W = h // f * f, w // f * f
        b = blur(a[:H, :W].reshape(H // f, f, W // f, f).mean((1, 3)), (s * s - (f * f - 1) / 12) ** 0.5 / f)
        return np.asarray(Image.fromarray(b.astype("float32")).resize((w, h), Image.BILINEAR), dtype="float32")
    r = int(3 * s + 0.5); x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * s * s)); k = (k / k.sum()).astype("float32")
    p = np.pad(a, ((r, r), (0, 0)), "reflect"); a = sum(k[t] * p[t:t + a.shape[0]] for t in range(len(k)))
    p = np.pad(a, ((0, 0), (r, r)), "reflect"); return sum(k[t] * p[:, t:t + a.shape[1]] for t in range(len(k)))


def light(v):  # screen tone to real light
    v = v / 255; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def measure(path, crop=None):
    im = Image.open(path).convert("RGB"); w, h = im.size
    im = im.resize((1600, round(h * 1600 / w)), Image.LANCZOS)
    if crop: im = im.crop(crop)
    L = np.asarray(im, dtype="float32") @ np.array([0.2126, 0.7152, 0.0722], dtype="float32")
    H, W = L.shape[0] // 40 * 40, L.shape[1] // 40 * 40
    squares = lambda a: a[:H, :W].reshape(H // 40, 40, W // 40, 40).mean((1, 3))
    base = blur(L, 24) + 8; lit = squares(base) > 28  # judged only where there is light to see by
    g = [L] + [blur(L, s) for s in (1, 2, 4, 8, 16)]
    band = [np.sqrt(squares(((g[i] - g[i + 1]) / base) ** 2)) for i in range(5)]
    mid = lambda a: float(np.median(a[lit])) * 100 if lit.any() else 0.0
    p50, p95 = np.percentile(L, 50), np.percentile(L, 95)
    return {"middle": p50, "bright": p95, "black": (L < 6).mean() * 100, "dark": (L < 16).mean() * 100,
            "seen": lit.mean() * 100,
            "spread": light(p95) / max(light(p50), 1e-4), "small": mid(band[0]), "ratio": mid(band[0]) / max(mid(band[4]), 0.01),
            "blank": float((np.hypot(band[0], band[1])[lit] < 0.015).mean() * 100) if lit.any() else 100.0}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("inside", "space"): sys.exit(__doc__)
    want = INSIDE if a.pop(0) == "inside" else SPACE; crop = None
    if a[0] == "--crop": crop = tuple(int(n) for n in a[1].split(",")); a = a[2:]
    for path in a:
        got = measure(path, crop); bad = 0; print(path)
        for k, (low, high, says) in want.items():
            ok = low <= got[k] <= high; bad += not ok
            print("  %-7s %7.2f   want %g to %g   %-4s %s" % (k, got[k], low, high, "ok" if ok else "FAIL", says))
        print("  %d of %d pass" % (len(want) - bad, len(want)))
