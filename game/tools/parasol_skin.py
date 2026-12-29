"""Paint the two pages that lie over the outside of the *Parasol*, from what tools/blender/parasol_hull.py worked out.

python game/tools/parasol_skin.py <the folder it left its work in>
assets/textures/parasol_hull/page.webp   red: handled; green: grimed where nothing gets at it; blue: open to the sky; alpha: how much sun it has had
assets/textures/parasol_hull/light.webp  red: what comes back off the shade; green: off the *Harrow's* stern; blue: her own lamp, each as its square root;
                                         alpha: whether anything of hers is between it and the sun
Only what the tear in the shade goes over has ever been in the light. So she is white near the stem and brown further out, and where one becomes the
other is as sharp as the edge of the sun is. There is no air out there and nothing drips.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

FROM, OUT = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets" / "textures" / "parasol_hull"
OUT.mkdir(parents=True, exist_ok=True)
said = json.loads((FROM / "parasol.json").read_text())
rng = np.random.default_rng(5)
GRID = rng.random((64, 64, 64), np.float32)
#: The tear, as mill/mill_glare.gd has it: from how far out to how far, how high it hangs, and how far a shadow's edge spreads with each metre.
IN, FAR, HIGH, BLURS = 20.0, 50.0, 60.0, 0.0155


def noise(p, cell, octaves=3):
    """Slow wandering in space, so that it goes across from one piece to the next as it would."""
    out, amp, total = np.zeros(len(p), np.float32), 1.0, 0.0
    for o in range(octaves):
        q = p / cell + 17.3 * o
        i = np.floor(q).astype(np.int32)
        f = (q - i).astype(np.float32)
        f = f * f * (3 - 2 * f)
        i &= 63
        j = (i + 1) & 63
        for a in (0, 1):
            for b in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1])
                x, y = (j if a else i)[:, 0], (j if b else i)[:, 1]
                out += amp * w * (GRID[x, y, i[:, 2]] * (1 - f[:, 2]) + GRID[x, y, j[:, 2]] * f[:, 2])
        total, amp, cell = total + amp, amp * 0.55, cell / 2.1
    return out / total


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


at, way = np.load(FROM / "at.npy"), np.load(FROM / "way.npy").astype(np.float32)
size = at.shape[0]
used = np.abs(at).sum(-1) > 1e-6
P = np.stack([at[..., 0], at[..., 2], -at[..., 1]], -1)[used]
N = np.stack([way[..., 0], way[..., 2], -way[..., 1]], -1)[used]
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-4)
del at, way
one = lambda name: np.load(FROM / f"{name}.npy")[used].astype(np.float32)
edge, open_, sun = one("edge"), one("open"), one("sun")
up = N[:, 1]
most = np.percentile((sun / np.maximum(up, 0.06))[up > 0.4], 90)
# What looks away from the sun is dark by itself and wants no telling; it is told what its neighbours are.
clear = np.where(up > 0.04, np.clip(sun / np.maximum(up, 0.06) / most, 0, 1), 1.0)
print("sun", most, "open", np.percentile(open_, [5, 50, 95]), "edge", np.percentile(edge, [50, 90, 99]))

mid, fine = noise(P, 5.0), noise(P, 1.3)
worn = step(0.03, 0.22, edge) * step(0.45, 0.7, mid * 0.4 + fine * 0.6)
grime = step(0.60, 0.08, open_) * (0.25 + 0.75 * step(0.35, 0.65, mid)) * 0.7
# How long the light has been on it: the tear has gone over all of that ring alike, and what leans away has had the less of it.
r = np.hypot(P[:, 0], P[:, 2])
blur = np.maximum(BLURS * (HIGH - P[:, 1]), 0.05)
ring = step(-1, 1, (r - IN) / blur) * step(-1, 1, (FAR - r) / blur)
burnt = ring * clear * step(0.0, 0.55, up) * (0.72 + 0.28 * step(0.3, 0.7, mid * 0.6 + fine * 0.4))
print("burnt", round(float((burnt > 0.3).mean()), 3), "of her")


def spread(a):
    """What lies between the pieces is made like what is nearest, or it would show along their edges from far off."""
    # First outward from its own edge, half the way to the next piece; else a neighbour's light would lie one point off, and show as a bright line.
    a, on = a.copy(), used.copy()
    for _ in range(4):
        total, many = np.zeros_like(a), np.zeros_like(a)
        for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            there = np.roll(on, (y, x), (0, 1))
            total += np.roll(a, (y, x), (0, 1)) * there
            many += there
        new = ~on & (many > 0)
        a[new] = total[new] / many[new]
        on |= new
    heap = [(a, on.astype(np.float32))]
    while heap[-1][0].shape[0] > 4:
        v, w = heap[-1]
        n = v.shape[0] // 2
        v4, w4 = v.reshape(n, 2, n, 2), w.reshape(n, 2, n, 2)
        s = w4.sum((1, 3))
        heap.append(((v4 * w4).sum((1, 3)) / np.maximum(s, 1e-6), np.minimum(s, 1.0)))
    low = heap[-1][0]
    for v, w in heap[-2::-1]:
        low = np.where(w > 0.01, v, low.repeat(2, 0).repeat(2, 1))
    return low


def calm(c, near=0.09, reach=2):
    """Take the grain out of baked light: each point becomes the mean of those round it that are nearly as bright, so shadows keep their edges."""
    a = np.zeros((size, size), np.float32)
    a[used] = c
    total, weight = a.copy(), np.ones_like(a)
    for y in range(-reach, reach + 1):
        for x in range(-reach, reach + 1):
            if x or y:
                v, on = np.roll(a, (y, x), (0, 1)), np.roll(used, (y, x), (0, 1))
                w = on * np.clip(1.5 - np.abs(v - a) / near, 0, 1)
                total += v * w
                weight += w
    return (total / weight)[used]


def page(chans, name, exact=False):
    out = np.zeros((size, size, 4), np.uint8)
    for k, c in enumerate(chans):
        a = np.zeros((size, size), np.float32)
        a[used] = np.clip(c, 0, 1)
        out[..., k] = (spread(a) * 255 + 0.5).astype(np.uint8)
    # Blender counts rows from the foot, pictures from the top.
    Image.fromarray(out[::-1]).save(OUT / name, lossless=exact, quality=60 if exact else 93, alpha_quality=92, method=4, exact=True)
    print("wrote", name, (OUT / name).stat().st_size // 1024, "kB")


page([worn, grime, np.clip(open_, 0, 1), burnt], "page.webp")
root = lambda g: np.sqrt(np.clip(one(g) / said["scale"][g], 0, 1))
page([calm(root("flood")), calm(root("window")), calm(root("red")), clear], "light.webp", True)
print("scales", said["scale"])
