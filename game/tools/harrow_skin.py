"""Paint the two pages that lie over the outside of the *Harrow*, from what tools/blender/harrow.py worked out.

python game/tools/harrow_skin.py <the folder it left its work in>
assets/textures/harrow/page.webp   red: worn at the edges; green: scorched and dusty; blue: open to the sky; alpha: paint gone (up to a half),
                                   another ship's paint (over a half), or cloth torn off
assets/textures/harrow/light.webp  red: her floodlights; green: the garden's windows; blue: her beacons, each as its square root; alpha: sunlit
There is no air out there and nothing drips, so nothing here is rust and nothing runs: vents scorch, stone dusts, the sun fades, grit peels.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

FROM, OUT = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets" / "textures" / "harrow"
said = json.loads((FROM / "harrow.json").read_text())
rng = np.random.default_rng(11)
GRID = rng.random((64, 64, 64), np.float32)


def noise(p, cell, octaves=3):
    """Slow wandering in space, so that it goes across from one plate to the next as it would."""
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
to_sun = -np.array(said["sun"], np.float32)
facing = N @ to_sun
lit = sun / np.maximum(facing, 0.06)
lit = np.where(facing > 0.04, np.clip(lit / np.percentile(lit[facing > 0.4], 92), 0, 1), 1.0)
print("sun", np.percentile(sun, [5, 50, 95]), "open", np.percentile(open_, [5, 50, 95]), "edge", np.percentile(edge, [50, 90, 99]))

broad, mid, fine = noise(P, 38.0), noise(P, 7.0), noise(P * np.array([1, 1, 0.35], np.float32), 1.6)
worn = step(0.03, 0.20, edge) * step(0.30, 0.62, mid * 0.5 + fine * 0.5)
# Where things are handled, pushed or dragged: the knees, the rubbing strakes, the rim of the deck.
worn = np.maximum(worn, step(-449, -454, P[:, 2]) * step(0.42, 0.62, fine) * 0.9)
dirt = step(0.62, 0.10, open_) * 0.42 * (0.35 + 0.9 * step(0.35, 0.65, mid))
for e in said["stains"]:
    a, n, w = np.array(e["at"], np.float32), np.array(e["n"], np.float32), np.array(e["way"], np.float32)
    n, w = n / np.linalg.norm(n), w / np.linalg.norm(w)
    if "round" in e:  # what came out by a louvre went all ways alike
        a = a - w * e["round"] / 2
        near = np.flatnonzero((np.abs(P - a) < e["long"] + e["wide"]).all(1))
        d = P[near] - a
        out = np.hypot(np.maximum(np.abs(d @ np.cross(n, w)) - e["wide"] / 2, 0), np.maximum(np.abs(d @ w) - e["round"] / 2, 0))
        if "ragged" in e:  # fire licks about: it is nowhere the same way out
            out = np.maximum(np.hypot(d @ np.cross(n, w), np.abs(d @ w)) * (0.35 + 1.3 * noise(P[near], 0.42, 4)) - max(e["wide"], e["round"]) * 0.3, 0) * 0.72
        k = np.exp(-(out / (e["long"] * 0.20)) ** 2) * (np.abs(d @ n) < 2.0) * step(0.35, 0.75, N[near] @ n) * (0.7 + 0.6 * mid[near])
        dirt[near] = np.maximum(dirt[near], np.clip(k * e["much"], 0, 1))
        continue
    s, long, wide = np.cross(n, w), e["long"], e["wide"]
    near = np.flatnonzero((np.abs(P - a) < long * 1.5 + wide).all(1))
    d = P[near] - a
    off, along, across = np.abs(d @ n), d @ w, d @ s
    fan = wide * 0.5 + np.maximum(along, 0) * 0.33
    k = step(-0.4, 0.5, along) * np.exp(-np.maximum(along, 0) / (long * 0.42)) * np.exp(-(across / fan) ** 2 * 1.4) * (off < 2.0) * step(0.35, 0.75, N[near] @ n)
    # It comes out in tongues, one to each slat it was turned by.
    q = np.arctan2(across, along + wide)
    k *= 0.55 + 0.75 * noise(np.stack([q * 14, along * 0.05, np.full_like(q, a.sum())], -1), 1.0, 2)
    dirt[near] = np.maximum(dirt[near], np.clip(k * e["much"] * 1.35, 0, 1))
# The stern is baked by what goes by it, and the works are grey with stone dust, most of it on what lies flat and round the throat.
dirt = np.maximum(dirt, step(384, 408, P[:, 2]) * step(0.28, 0.7, mid + (P[:, 2] - 396) * 0.012) * 0.75)
flat = step(0.55, 0.95, N[:, 1]) * step(-125, -100, P[:, 2]) * step(66, 20, P[:, 2])
dirt = np.maximum(dirt, flat * step(0.38, 0.72, broad * 0.6 + mid * 0.4) * 0.55)
from_throat = np.linalg.norm((P - np.array([47, 14.5, -56], np.float32)) * np.array([1, 1, 0.8], np.float32), axis=1)
dirt = np.maximum(dirt, step(17, 4, from_throat + mid * 9 - 4) * 0.8)

# Paint that has gone: more where the sun has been on it, most along her edges, in fields and not in spots.
sunned = np.clip(facing, 0, 1) * lit
# The works were painted last and best; the hold hardly since she was built.
keen = np.where((P[:, 2] > -104) & (P[:, 2] < 62), 0.075, np.where(P[:, 2] < -104, 0.0, 0.03)).astype(np.float32)
gone = step(0.50, 0.74, broad * 0.45 + mid * 0.35 + fine * 0.20 + sunned * 0.04 + step(0.02, 0.1, edge) * 0.08 - keen)
# One place high on the side the sun is on, where the plate was too hot for the paint to hold. It thins out all round it.
off = np.sqrt(((P[:, 2] + 84.0) / 9.5) ** 2 + ((P[:, 1] - 24.0) / 4.6) ** 2) + (mid - 0.5) * 2.2 + (fine - 0.5) * 1.1
gone = np.maximum(gone, step(0.85, 0.25, off) * (P[:, 0] < 4.5) * (P[:, 0] > 2.6))
other = gone * 0.5
for e in said["patches"]:
    x, (z0, z1), (y0, y1) = e["x"], e["z"], e["y"]
    on = (np.abs(P[:, 0] - x) < 0.35) & (P[:, 2] > z0 - 0.02) & (P[:, 2] < z1 + 0.02) & (P[:, 1] > y0 - 0.02) & (P[:, 1] < y1 + 0.02)
    if "ragged" in e:  # bared round a cut in no shape at all, and nobody primed it
        d = np.hypot(P[on][:, 2] - (z0 + z1) / 2, P[on][:, 1] - (y0 + y1) / 2) + (noise(P[on], 0.24, 3) - 0.5) * 0.42
        other[on] = np.maximum(other[on], 0.5 * step(e["ragged"] + 0.05, e["ragged"] - 0.04, d))
        continue
    if e["tone"] == 0:  # painted over since, the one part of her with nothing the matter
        other[on], dirt[on] = 0, dirt[on] * 0.4
    elif e["tone"] == 1:
        other[on] = np.where(gone[on] > 0.75, 0.4, 1.0)
        dirt[on] *= 0.75
    else:  # new plate never had much more than primer
        k = 0.12 + 0.38 * step(0.35, 0.6, fine[on] * 0.4 + mid[on] * 0.6)
        other[on] = np.maximum(other[on], k)
    # Burnt round the rim where it was welded on.
    rim = np.minimum.reduce([P[:, 2] - z0, z1 - P[:, 2], P[:, 1] - y0, y1 - P[:, 1]])
    dirt[on] = np.maximum(dirt[on], step(0.9, 0.1, rim[on] + fine[on] * 0.8) * (0.7 if x > 20 else 0.3))
drum = (P[:, 2] > 131) & (P[:, 2] < 337) & (P[:, 1] > 19.5) & (P[:, 1] < 47.4)
cloth = np.zeros(len(P), np.float32)
for e in said["torn"]:
    d = np.linalg.norm((P - np.array(e["at"], np.float32)) * np.array([1, 1, 0.75], np.float32), axis=1)
    cloth = np.maximum(cloth, step(1.0, -1.0, (d - e["r"] + (mid - 0.5) * e["r"] * 1.7) / 0.6))
other[drum] = cloth[drum]


def spread(a):
    """What lies between the pieces is made like what is nearest, or it would show along their edges from far off."""
    heap = [(a, used.astype(np.float32))]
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
    """Take the grain out of baked light. Each point becomes the mean of those round it that are nearly as bright, so shadows keep their edges.
    What stands alone among its neighbours goes first."""
    a = np.zeros((size, size), np.float32)
    a[used] = c
    steps = [(y, x) for y in range(-1, 2) for x in range(-1, 2)]
    out = a.copy()
    for r in range(0, size, 256):
        rows = np.arange(r, min(size, r + 256))
        near9 = []
        for y, x in steps:
            q = np.clip(rows + y, 0, size - 1)
            v, on = np.roll(a[q], -x, 1), np.roll(used[q], -x, 1)
            near9.append(np.where(on, v, a[rows]))
        near9 = np.sort(np.stack(near9), 0)
        out[rows] = np.clip(a[rows], near9[2], near9[6])
    a, total, weight = out, out.copy(), np.ones_like(out)
    for y in range(-reach, reach + 1):
        for x in range(-reach, reach + 1):
            if x or y:
                v, on = np.roll(a, (y, x), (0, 1)), np.roll(used, (y, x), (0, 1))
                w = on * np.clip(1.5 - np.abs(v - a) / near, 0, 1)
                total += v * w
                weight += w
    return (total / weight)[used]


def soothe(c, on, times=6):
    """On the garden's wall a point of the page is five centimetres, and its lamps are frosted: a shadow's edge there is soft, and what is ragged about it
    is only how few rays were sent."""
    a, w = np.zeros((size, size), np.float32), np.zeros((size, size), np.float32)
    a[used] = c * on
    w[used] = on
    for _ in range(times):
        for axis in (0, 1):
            a = sum(k * np.roll(a, i, axis) for i, k in ((-1, 0.27), (0, 0.46), (1, 0.27)))
            w = sum(k * np.roll(w, i, axis) for i, k in ((-1, 0.27), (0, 0.46), (1, 0.27)))
    return np.where(on > 0, (a / np.maximum(w, 1e-6))[used], c)


garden = ((np.abs(P[:, 0] - 45.75) < 0.2) & (N[:, 0] > 0.7) & (P[:, 1] > -6) & (P[:, 1] < 13.1) & (P[:, 2] > 3) & (P[:, 2] < 60)).astype(np.float32)


def rimless(a, wide=3, out=6):
    """Four points of the page by four are kept as one on the card, and where a plate ends in the midst of such a square its last ones spoil the others.
    So on the garden's wall a plate's edge, and what lies past it, are as the plate is a hand's breadth further in."""
    on = np.zeros((size, size), bool)
    on[used] = garden > 0
    whole, known = on, on.copy()
    for _ in range(wide):
        known = known & np.logical_and.reduce([np.roll(known, i, axis) for axis in (0, 1) for i in (-1, 1)])
    # What is no wider than its own rim stays as it is.
    v = np.where(known, a, 0.0)
    for _ in range(wide + out):
        n = sum(np.roll(known, i, axis).astype(np.float32) for axis in (0, 1) for i in (-1, 1))
        m = sum(np.roll(v, i, axis) for axis in (0, 1) for i in (-1, 1))
        new = ~known & (n > 0) & (whole | ~used)
        v = np.where(new, m / np.maximum(n, 1), v)
        known = known | new
    return np.where(known, v, a)


def page(chans, name, exact=False):
    out = np.zeros((size, size, 4), np.uint8)
    for k, c in enumerate(chans):
        a = np.zeros((size, size), np.float32)
        a[used] = np.clip(c, 0, 1)
        out[..., k] = (rimless(spread(a)) * 255 + 0.5).astype(np.uint8)
    # Blender counts rows from the foot, pictures from the top.
    Image.fromarray(out[::-1]).save(OUT / name, lossless=exact, quality=60 if exact else 93, alpha_quality=92, method=4, exact=True)
    print("wrote", name, (OUT / name).stat().st_size // 1024, "kB")


page([worn, dirt, np.clip(open_, 0, 1), other], "page.webp")
root = lambda g: np.sqrt(np.clip(one(g) / said["scale"][g], 0, 1))
# Kept to the last bit: these are roots, and in the dark a small slip in a root is a large one in the light.
page([soothe(calm(root("flood")), garden), calm(root("window")), root("red"), lit], "light.webp", True)
print("scales", said["scale"])
