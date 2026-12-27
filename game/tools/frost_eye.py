"""Ice as it grows on a droid's own eye, for mill/frosted.gdshader.

python tools/frost_eye.py mill/frost_eye.png
Red is how bright the ice is. Green is when it grows, 0 first and 1 last: the game shows all that has grown by now. It starts from the rim, for
that is what is cold, and a fern is always older at its foot than at its tip.
"""
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

WIDE, HIGH, OVER = 1536, 864, 2
W, H = WIDE * OVER, HIGH * OVER
r = random.Random(23)
ice, when = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
on_ice, on_when = ImageDraw.Draw(ice), ImageDraw.Draw(when)


def stroke(a, b, bright, t, thick):
    on_ice.line([a, b], int(255 * min(1, bright)), thick)
    on_when.line([a, b], int(1 + 254 * min(1, max(0, t))), thick)


def fern(x, y, way, long, t0, order=0):
    """A stem, and barbs off both sides of it at sixty degrees, as ice has them. The longest barbs are ferns themselves."""
    step, bend, bright = 5.0 * OVER, r.uniform(-0.55, 0.55) / long, r.uniform(0.62, 1.0)
    many = int(long / step)
    for k in range(many):
        f = k / many
        nx, ny = x + math.cos(way) * step, y + math.sin(way) * step
        t = t0 + f * long / H * 0.95
        stroke((x, y), (nx, ny), bright * (1 - 0.35 * f), t, max(1, round((3.2 - 1.6 * f - order) * OVER * 0.62)))
        reach = long * 0.23 * (1 - f) ** 0.8 * min(1, 0.25 + f * 5) * r.uniform(0.75, 1.1)
        for s in (-1, 1):
            if r.random() < 0.10:
                continue
            a = way + s * math.radians(60 - 14 * f)
            if order == 0 and reach > 60 * OVER and r.random() < 0.16:
                fern(x, y, a, reach * 1.35, t, 1)
                continue
            bx, by, n = x, y, max(2, int(reach / (7 * OVER)))
            for j in range(n):
                g = j / n
                a -= s * 0.035
                cx, cy = bx + math.cos(a) * reach / n, by + math.sin(a) * reach / n
                stroke((bx, by), (cx, cy), bright * (0.62 - 0.35 * g), t + g * reach / H * 0.9, OVER)
                bx, by = cx, cy
        x, y, way = nx, ny, way + bend * step + r.gauss(0, 0.012)


feet = []
for k in range(210):
    side = r.choices("lrtb", (H, H, W, W))[0]
    along = r.uniform(-0.02, 1.02)
    x, y, way = {"l": (0, along * H, 0), "r": (W, along * H, math.pi), "t": (along * W, 0, math.pi / 2), "b": (along * W, H, -math.pi / 2)}[side]
    feet.append((x, y, way + r.gauss(0, 0.42), H * min(0.74, 0.12 + r.expovariate(5.0)), r.uniform(0.0, 0.24)))
for foot in sorted(feet, key=lambda f: f[3]):  # the great ones lie over the small
    fern(*foot)

a, t = np.asarray(ice, np.float32) / 255, np.asarray(when, np.float32) / 255
on = (t > 0).astype(np.float32)


def small(v):
    return v.reshape(HIGH, OVER, WIDE, OVER).mean((1, 3))


def soft(v, wide):
    """Blurred by so many pixels, exactly, however faint."""
    fy, fx = np.fft.fftfreq(HIGH)[:, None], np.fft.rfftfreq(WIDE)[None]
    return np.maximum(0, np.fft.irfft2(np.fft.rfft2(v) * np.exp(-2 * (np.pi * wide) ** 2 * (fx**2 + fy**2)), v.shape))


red, there, green = small(a), small(on), small(t)
# Between the strokes it is as old as the nearest ice, so that a stroke's own edge never comes in late.
total, weight = green.copy(), there.copy()
for wide in (1.5, 4, 12, 40):
    share = 0.02 / wide**2
    total += soft(green, wide) * share
    weight += soft(there, wide) * share
grown = np.where(weight > 1e-7, total / np.maximum(weight, 1e-7), 1.0)
Image.fromarray(np.dstack([np.clip(red * 1.25, 0, 1) * 255, np.clip(grown, 0, 1) * 255, np.zeros_like(red)]).astype(np.uint8)).save(sys.argv[1], optimize=True)
