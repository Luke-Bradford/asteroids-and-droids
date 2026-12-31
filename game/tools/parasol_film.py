"""How the Parasol's sheets of bright film are creased: six sheets, no two alike, side by side in one picture.
python tools/parasol_film.py assets/models/parasol_deck
Written there is film.png: red and green how the film leans along the sheet and up it (0.5 is flat), blue how much it leans within a finger's
breadth, for when one is too far off to see that. A sheet is held at its four corners: long fine folds run in from those. It lay folded once, and it
has been carried about: straight creases, each with a flat of its own on either side, that meet in threes and end in nothing."""
import sys
import numpy as np
from PIL import Image

MANY, WIDE, HIGH = (3, 2), 1.1, 0.9  # so many beside and over one another, and how big one is, metres (MillGlare.SHEET)
DOTS = (1364, 1116)
MOST = 0.5                           # the lean that is full red


def soft(a, by):
    """Blurred, by so many dots."""
    v, u = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * by) ** 2 * (u * u + v * v)), a.shape)


def sheet(seed):
    r = np.random.default_rng(seed); w, h = DOTS; mm = WIDE / w
    x, y = np.meshgrid((np.arange(w) + 0.5) * mm - WIDE / 2, HIGH / 2 - (np.arange(h) + 0.5) * mm)
    def waves(size, tall):
        n = soft(r.standard_normal((h, w)), size / mm); return n / n.std() * tall
    up = waves(0.16, 0.0032) + waves(0.06, 0.0006)
    bent = waves(0.09, 0.006)        # nothing in it runs quite straight
    # From each corner: held by a clip, pulled towards the others.
    for cx, cy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        px, py = cx * (WIDE / 2 - 0.03), cy * (HIGH / 2 - 0.03); middle = np.arctan2(-py, -px); pull = r.uniform(0.6, 1.25)
        for a in middle + np.linspace(-0.62, 0.62, r.integers(6, 10)) + r.normal(0, 0.05, 1):
            a += r.normal(0, 0.05); along = (x - px) * np.cos(a) + (y - py) * np.sin(a); off = (y - py) * np.cos(a) - (x - px) * np.sin(a) + bent * np.clip(along, 0, 1) * 2.2
            far = r.uniform(0.18, 0.62); wide = 0.0025 + 0.030 * np.clip(along, 0, 1) * r.uniform(0.6, 1.4)
            lives = np.clip(along / 0.03, 0, 1) * np.clip(1 - along / far, 0, 1) ** 0.8
            up += pull * r.uniform(0.35, 1.0) * wide * 0.20 * np.exp(-np.abs(off / wide) ** 1.5) * lives
    # It lay folded: once each way, and the fold never quite comes out.
    if seed % 2: up += 0.030 * np.exp(-np.abs(x + bent * 0.3 - 0.01) / 0.05) * 0.05 * 1.6 + 0.022 * np.exp(-np.abs(y + bent * 0.3) / 0.05) * 0.05 * 1.6
    # And handled: from a point three or four creases run out, and one of those has another on it.
    ends = [(r.uniform(-0.46, 0.46), r.uniform(-0.38, 0.38), r.uniform(0, 7), 1.0) for _ in range(r.integers(4, 8))]
    for k in range(60):
        if not ends: break
        px, py, a0, much = ends.pop(0)
        for j in range(r.integers(2, 5)):
            a = a0 + j * 2.2 + r.normal(0, 0.45); long_ = r.uniform(0.07, 0.34) * much
            along = (x - px) * np.cos(a) + (y - py) * np.sin(a); off = (y - py) * np.cos(a) - (x - px) * np.sin(a) + bent * np.clip(along, 0, 1) * 0.8
            t = np.clip(along / long_, 0, 1); lives = np.where((along > 0) & (along < long_), np.sin(np.pi * t ** 0.6) ** 1.3, 0.0); reach = 0.004 + 0.15 * long_ * (0.25 + np.sin(np.pi * t)); near = np.abs(off) / reach
            up += r.choice([-1, 1], p=[0.35, 0.65]) * r.uniform(0.03, 0.10) * much * reach * lives * np.exp(-np.sqrt(near * near + 0.0009) - 0.12 * near * near)
            if much > 0.5 and r.random() < 0.45: ends.append((px + np.cos(a) * long_ * 0.6, py + np.sin(a) * long_ * 0.6, a + r.uniform(0.6, 1.2), much * 0.6))
    # Where a hand had hold of it, small ones close together.
    for _ in range(r.integers(2, 4)):
        px, py = r.uniform(-0.5, 0.5), r.choice([-1, 1]) * r.uniform(0.18, 0.40); here = np.exp(-((x - px) ** 2 + (y - py) ** 2) / 0.075 ** 2)
        for k in range(12):
            a = r.uniform(0, np.pi); off = (x - px) * np.cos(a) + (y - py) * np.sin(a) - r.uniform(-0.07, 0.07); along = (y - py) * np.cos(a) - (x - px) * np.sin(a) - r.uniform(-0.05, 0.05)
            up += r.uniform(-1, 1) * 0.0013 * np.exp(-np.abs(off + bent) / 0.007) * np.clip(1 - np.abs(along) / r.uniform(0.02, 0.08), 0, 1)
    up = soft(up, 0.0007 / mm); gy, gx = np.gradient(up, mm); return gx, -gy


def main(out):
    rows = []
    for j in range(MANY[1]):
        row = []
        for i in range(MANY[0]):
            gx, gy = sheet(11 + j * MANY[0] + i); lost = np.sqrt(np.maximum(soft(gx * gx + gy * gy, 9), 0)); flick = np.random.default_rng(i).uniform(-0.5, 0.5, gx.shape) / 255.0
            row.append(np.stack([gx / MOST * 0.5 + 0.5 + flick, gy / MOST * 0.5 + 0.5 - flick, lost / MOST], -1)); print(i, j, float(np.abs(gx).mean()), float(np.percentile(np.hypot(gx, gy), 98)))
        rows.append(np.concatenate(row, 1))
    a = np.concatenate(rows, 0); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out + "/film.png")


main(sys.argv[1])
