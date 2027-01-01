"""How much less of the light off the shade the ground of the Parasol gets under and beside what stands on it: a dark foot to every post, box and cord.

    AAD_SANDBOX=1 OUT=<feet.bin> godot --headless --path game -s dev/parasol_feet.gd
    python tools/parasol_feet.py <feet.bin> assets/models/parasol_ground

Writes feet.png, 1 cm to a dot. Red: what comes off the shade, white where all of it comes down. Green: what comes straight down out of the sun, when that
is over the place; the lamp that stands in for the sun has shadows of its own, but a rope is thinner than a dot of those. What stands there is cut into sheets, each lying at the middle of its slice. The
light comes from everywhere overhead, more from straight above; a sheet so big at such a height keeps off what it covers of that, and no more."""
import sys

import numpy as np
from PIL import Image

X0, Z0, WIDE, LONG, PER = -9.0, -26.0, 45.0, 48.0, 100
W, H = int(WIDE * PER), int(LONG * PER)
CLOTH = 0.045                                                            # how high the ground stands under most of it
SLICES = (0.004, 0.015, 0.04, 0.09, 0.18, 0.35, 0.65, 1.1, 1.8, 2.6)     # from the ground up


def main(file, out):
    t = np.fromfile(file, np.float32).reshape(-1, 3, 3)
    t = t[(t[:, :, 0].max(1) > X0) & (t[:, :, 0].min(1) < X0 + WIDE)]
    masks = np.zeros((len(SLICES) - 1, H, W), bool)
    many = np.clip(np.ceil(np.max(np.linalg.norm(t - np.roll(t, 1, 1), axis=2), 1) * PER * 1.5), 1, 700).astype(int)
    for n in np.unique(many):
        some = t[many == n]
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        i, j = (i[i + j <= n] / n).astype(np.float32), (j[i + j <= n] / n).astype(np.float32)
        for k in range(0, len(some), max(1, 2_000_000 // len(i))):
            s = some[k:k + max(1, 2_000_000 // len(i))]
            p = (s[:, None, 0] * (1 - i - j)[None, :, None] + s[:, None, 1] * i[None, :, None] + s[:, None, 2] * j[None, :, None]).reshape(-1, 3)
            up = np.digitize(p[:, 1] - CLOTH, SLICES) - 1
            x, z = ((p[:, 0] - X0) * PER).astype(int), ((p[:, 2] - Z0) * PER).astype(int)
            good = (up >= 0) & (up < len(SLICES) - 1) & (x >= 0) & (x < W) & (z >= 0) & (z < H)
            masks[up[good], z[good], x[good]] = True
    ky, kx = np.minimum(np.arange(H), H - np.arange(H))[:, None] / PER, np.minimum(np.arange(W), W - np.arange(W))[None] / PER
    left, sun = np.ones((H, W), np.float32), np.ones((H, W), np.float32)
    for m, a, b in zip(masks, SLICES, SLICES[1:]):
        h = (a + b) / 2
        k = h * h / (np.pi * (h * h + kx * kx + ky * ky) ** 2)
        off = np.fft.irfft2(np.fft.rfft2(m.astype(np.float32)) * np.fft.rfft2((k / k.sum()).astype(np.float32)), (H, W))
        print(f"{a:.3f}-{b:.3f} m: {m.mean() * 100:.2f} % covered, at most {off.max():.2f} kept off")
        left *= 1 - np.clip(off, 0, 1)
        r = (0.003 + 0.011 * h) * PER                                    # the edge of a shadow, wider the higher up what throws it is
        sun *= 1 - np.clip(np.fft.irfft2(np.fft.rfft2(m.astype(np.float32)) * np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None] ** 2)), (H, W)), 0, 1)
    Image.fromarray((np.clip(np.stack([left, sun, left], -1), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out + "/feet.png")


main(*sys.argv[1:])
