"""Draws mill/crust.png, crust_n.png and crust_orm.png, the frost on the frame of the Kettle's window: python tools/crust.py, from game/. Needs Pillow and
numpy. Thick at the seal where damp gets by, and thinner outward from there, till it is grains and then nothing. Where it gets by is read from
mill/mill_kettle_room.gd, so that the crust, the ferns on the glass and the feathers at the seal all grow from the same places."""
import re
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / "mill/mill_kettle_room.gd").read_text(encoding="utf8")
LEAKS = [tuple(map(float, v)) for v in re.findall(r"Vector3\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)", re.search(r"const LEAKS.*", SRC)[0])]
PANE = tuple(map(float, re.search(r"const PANE := Vector2\(([\d.]+), ([\d.]+)\)", SRC).groups()))
WIDE = tuple(map(float, re.search(r"const CRUST := Vector3\(([\d.]+), [\d.]+, ([\d.]+)\)", SRC).groups()))
DOTS = 440  # to the metre
W, H = (round(v * DOTS) for v in WIDE)
q = np.random.default_rng(8)


def lumps(size):
    """Noise from 0 to 1, its lumps `size` metres across."""
    n = max(2, round(WIDE[1] / size)), max(2, round(WIDE[0] / size))
    return np.asarray(Image.fromarray(q.random(n, np.float32), "F").resize((W, H), Image.BICUBIC))


x, y = np.meshgrid((np.arange(W) + 0.5) / DOTS - WIDE[0] / 2, WIDE[1] / 2 - (np.arange(H) + 0.5) / DOTS)
ax, ay, corner = np.abs(x) - PANE[0] / 2 + 0.24, np.abs(y) - PANE[1] / 2 + 0.24, 0.24
off = np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) + np.minimum(np.maximum(ax, ay), 0) - corner  # metres out from the rim of the pane
much = np.max([np.exp(-1.1 * ((x - a) ** 2 + (y - b) ** 2) / (r * 1.15) ** 2) for a, b, r in LEAKS], axis=0)
rough = 0.45 * lumps(0.17) + 0.30 * lumps(0.055) + 0.25 * lumps(0.016)
grain = 0.35 * lumps(0.018) + 0.40 * lumps(0.007) + 0.25 * q.random((H, W), np.float32)
thick = much * 1.15 - np.maximum(off, 0) / 0.20 + (rough - 0.5) * 1.5 * (0.35 + much) - 0.06
thick = np.where(off < -0.02, 0, np.clip(thick, 0, 1.2))
solid = np.clip(thick / 0.95, 0, 1)
# A film that dies away, and on it grains, close at the seal and ever fewer outward, the last of them on bare paint.
film = solid ** 1.5 * 0.72
order = np.argsort(np.argsort(grain, axis=None)).reshape(H, W) / (W * H)  # how much of all the plate has less grain on it than here
near = np.clip(thick * 0.75 + 0.05 * (much > 0.12) * (off < 0.15) * much, 0, 0.8)
grains = np.clip((order - (1 - near)) / 0.10, 0, 1) * (0.35 + 0.55 * solid)
alpha = np.where(off < -0.02, 0, np.clip(1 - (1 - film) * (1 - grains), 0, 0.94))
tone = 0.76 + 0.14 * solid + 0.16 * (grain - 0.5) + 0.12 * (rough - 0.5)
img = np.dstack([np.clip(tone * k, 0, 1) for k in (0.93, 0.98, 1.0)] + [alpha])
Image.fromarray((img * 255).astype(np.uint8), "RGBA").save(ROOT / "mill/crust.png", optimize=True)
high = np.asarray(Image.fromarray((solid * (0.55 + 0.5 * rough + 0.22 * grain)).astype(np.float32), "F").resize((W, H)))
dy, dx = np.gradient(high * 5.0)
n = np.dstack([-dx, dy, np.ones_like(dx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8), "RGB").save(ROOT / "mill/crust_n.png", optimize=True)
# Ice is no metal, whatever it stands on.
flat = np.ones((H, W))
Image.fromarray((np.dstack([0.75 + 0.25 * grain, flat * 0.86, flat * 0]) * 255).astype(np.uint8), "RGB").resize((W // 2, H // 2)).save(ROOT / "mill/crust_orm.png", optimize=True)
print("crust", W, H, "covers", round(float((alpha > 0.1).mean()), 3))
