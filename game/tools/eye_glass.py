"""The front glass of a droid's eye after a hundred years, for mill/mill_eye.gd.

python tools/eye_glass.py mill/eye_glass.hdr
What a bright light in the picture spreads over the glass is multiplied by this, so none of it shows until there is one. Where the glass is
clean it is a little over one in red and a little under in blue: light that has gone through a sensor and come back is redder for it. Dust is
soft, for it lies far too near to be in focus; scratches are hairlines, most of them the long shallow arcs of something wiped across.
"""
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, OVER = 1280, 720, 2
r = random.Random(41)


def layer(draw, blur):
    img = Image.new("L", (W * OVER, H * OVER), 0)
    draw(ImageDraw.Draw(img))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(blur * OVER)).resize((W, H), Image.LANCZOS), np.float32) / 255


def specks(many, small, big, bright):
    def draw(d):
        for _ in range(many):
            x, y, a = r.random() * W * OVER, r.random() * H * OVER, small + (big - small) * r.random() ** 3
            pts = [(x + math.cos(t) * a * OVER * r.uniform(0.6, 1.1), y + math.sin(t) * a * OVER * r.uniform(0.6, 1.1)) for t in [k * math.tau / 9 for k in range(9)]]
            d.polygon(pts, int(255 * bright * r.uniform(0.35, 1.0)))
    return draw


def lines(many, long, bend, bright, thick):
    def draw(d):
        for _ in range(many):
            x, y, way, turn = r.random() * W * OVER, r.random() * H * OVER, r.gauss(0.35, 0.7), r.gauss(0, bend)
            n, b = int(long * r.uniform(0.3, 1.0) / 6), bright * r.uniform(0.3, 1.0)
            for k in range(n):
                q = (x + math.cos(way) * 6 * OVER, y + math.sin(way) * 6 * OVER)
                d.line([(x, y), q], int(255 * b * math.sin(math.pi * (k + 0.5) / n) ** 0.5), thick)
                (x, y), way = q, way + turn / n
    return draw


glass = 1.9 * layer(specks(420, 0.8, 3.0, 1.0), 0.8) + 0.9 * layer(specks(70, 4, 13, 0.8), 3.2) + 0.30 * layer(specks(60, 20, 70, 0.8), 16)
glass += 2.6 * layer(lines(46, 420, 0.9, 0.9, 1), 0.45) + 1.5 * layer(lines(5, 900, 0.5, 1.0, 2), 0.7) + 1.4 * layer(lines(7, 60, 3.5, 0.9, 2), 0.9)
out = np.array([1.10, 0.98, 0.86], np.float32)[None, None] * (0.94 + glass[..., None])

# Radiance's own format: three mantissas and one power of two.
most = np.maximum(out.max(2), 1e-9)
power = np.ceil(np.log2(most))
raw = np.dstack([np.clip(out / (2.0 ** power)[..., None] * 256, 0, 255), power + 128]).astype(np.uint8)
with open(sys.argv[1], "wb") as f:
    f.write(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n" % (H, W) + raw.tobytes())
if len(sys.argv) > 2:
    Image.fromarray(np.clip(glass * 90, 0, 255).astype(np.uint8)).save(sys.argv[2])
