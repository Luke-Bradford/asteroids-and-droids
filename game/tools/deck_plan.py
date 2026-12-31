"""The whole floor of the mill hall from above, and what a hundred years did to each hand's breadth of it.

python game/tools/deck_plan.py <mill.json> <feet.npy> <folder>          tools/deck_plan.sh makes the first two and then calls this

Writes <folder>/worn.png    red: wheels, down to the steel    green: what is packed along the foot of everything    blue: dust, where nobody goes
       <folder>/strewn.png  red: broken stone                 green: oil and rubber                                 blue: boots    alpha: burnt
Nothing is painted by hand: wheels go where the hauler goes (NODES in mill/mill_hauler.gd) and where what is hauled has to get to, a few hundred
times, never twice quite the same; dirt lies where feet.npy says something stands or hangs low; stone lies round the heaps, by heaps.py.
kit/skin_deck.gdshader draws the finer half: these are 2 cm to a dot.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent / "blender"))
import heaps  # noqa: E402

WIDE, LONG, ACROSS, DOWN = 40.96, 96.0, 2048, 4096
SX, SZ = ACROSS / WIDE, DOWN / LONG
rng = np.random.default_rng(7)

GAUGE = 0.74  # half of what is between the wheels of the hauler
# Down the hall to port, and up it to starboard as far as the ship's mouth leaves room; off those to whatever is fed or emptied.
MAIN = [
    ([(-13.6, 10.0), (-9.9, 13.6), (-9.7, 21.0), (-10.3, 28.0), (-10.4, 38.0), (-10.2, 50.0), (-9.9, 60.0), (-10.0, 72.0), (-9.6, 82.0), (-6.4, 88.6), (-2.2, 92.6), (-0.4, 97.0)], 330, 0.27),
    ([(-9.6, 21.0), (-8.6, 16.6), (-4.0, 14.6), (4.0, 14.4), (9.4, 15.6), (13.4, 20.0), (14.2, 28.0), (13.9, 37.0)], 95, 0.24),
    ([(0.6, 97.0), (2.6, 92.6), (7.4, 90.4), (12.0, 86.4), (13.5, 78.0), (13.4, 66.0), (13.8, 57.0), (13.0, 50.6)], 120, 0.24),
    ([(-9.7, 82.0), (-7.0, 89.0), (-1.0, 90.9), (6.0, 90.7), (11.0, 87.4)], 70, 0.26),
]
OFF = []
for z in (30.0, 54.0, 78.0):
    OFF += [([(-10.2, z - 9.5), (-9.9, z - 4.6), (-7.6, z - 1.2), (-5.0, z - 0.2)], 46, 0.24), ([(-10.2, z + 9.0), (-9.8, z + 4.4), (-7.8, z + 1.2), (-5.0, z + 0.4)], 34, 0.26)]
for z in (28.0, 76.0):
    OFF += [([(-10.1, z - 9.0), (-10.4, z - 4.0), (-12.0, z - 0.8), (-15.8, z)], 60, 0.20), ([(-10.2, z + 9.0), (-10.6, z + 4.0), (-12.2, z + 0.9), (-15.8, z + 0.1)], 46, 0.22)]
OFF += [([(-10.3, 29.0), (-11.0, 33.4), (-13.0, 35.6), (-15.6, 36.0)], 42, 0.22), ([(-10.3, 43.0), (-11.0, 38.6), (-13.0, 36.4), (-15.6, 36.1)], 32, 0.22)]
FEET = [  # where people walked
    ([(-7.6, 8.0), (-7.55, 30.0), (-7.7, 52.0), (-7.55, 74.0), (-7.4, 88.0), (-2.0, 95.0)], 300, 0.34), ([(-14.0, 14.3), (-11.6, 17.2), (-8.0, 20.0), (-7.6, 27.0)], 160, 0.30),
    ([(-14.0, 14.4), (-10.0, 16.0), (-5.6, 17.4)], 90, 0.25), ([(-7.7, 38.0), (-11.0, 41.4), (-15.2, 42.4)], 90, 0.25), ([(-15.2, 42.4), (-14.4, 38.0), (-15.0, 36.2)], 60, 0.25),
    ([(11.5, 14.0), (11.4, 26.0), (11.8, 36.0)], 110, 0.36), ([(11.4, 60.0), (11.5, 76.0), (9.0, 90.0), (1.0, 95.0)], 120, 0.36), ([(-7.6, 14.0), (0.0, 12.0), (11.4, 14.0)], 90, 0.4),
    ([(11.4, 24.0), (15.0, 23.4), (18.6, 20.6)], 90, 0.3), ([(-7.6, 62.0), (-4.6, 63.2), (-3.2, 65.0)], 60, 0.4), ([(-7.6, 41.8), (0.0, 41.8), (8.0, 41.6)], 80, 0.35), ([(-7.6, 66.0), (0.0, 66.0), (11.0, 66.2)], 70, 0.45),
    ([(-8.6, 68.0), (-12.0, 68.0), (-14.6, 66.2)], 50, 0.3), ([(-7.6, 87.0), (-12.0, 88.0), (-14.6, 88.0)], 50, 0.3), ([(3.0, 40.6), (4.6, 39.6), (7.0, 41.0)], 50, 0.3),
]
TABLE, TURN, LEGS = (-3.55, 63.9), 7.0, ((-0.95, -0.42), (0.95, -0.42), (0.95, 0.42), (-0.95, 0.42))  # TABLE and FEET in decks.py
BURNT = [(-10.9, 24.7, 0.7), (-13.6, 73.0, 0.6), (-4.8, 62.0, 0.5), (3.9, 40.6, 0.45), (-15.2, 25.0, 0.4), (8.0, 65.4, 0.35)]  # where metal was cut on the deck itself


def smooth(pts, step=0.10):
    """Points along a smooth line through `pts`."""
    q = [np.array(p, float) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, round(np.hypot(*(c - b)) / step))
        t = np.arange(n)[:, None] / n
        out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3))
    return np.concatenate(out + [q[-2][None]])


def wander(n, step, far):
    """How far off its line somebody keeps, over `n` points `step` apart: it changes slowly, over some `far` metres."""
    k = max(2, int(n * step / far) + 2)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.normal(0, 1, k))


def soft(a, r):
    ky, kx = np.fft.fftfreq(a.shape[0])[:, None] * SZ / SX, np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (kx ** 2 + ky ** 2)), a.shape).astype(np.float32)


def cloud(r):
    a = soft(rng.standard_normal((DOWN, ACROSS)).astype(np.float32), r)
    return a / a.std()


def passes(paths, gauge, wide, dashes=1.0, much=(0.25, 1.0)):
    """Everybody who went along `paths`, one line after another laid over each other. `dashes`: how much of the way each of them left a mark."""
    total = np.zeros((DOWN, ACROSS), np.float32)
    for pts, many, stray in paths:
        line = smooth(pts)
        way = np.gradient(line, axis=0)
        way /= np.hypot(way[:, 0], way[:, 1])[:, None] + 1e-9
        side = np.stack([-way[:, 1], way[:, 0]], 1)
        n = len(line)
        for lot in range(0, many, 6):
            sheet = Image.new("L", (ACROSS, DOWN), 0)
            pen = ImageDraw.Draw(sheet)
            for _ in range(min(6, many - lot)):
                off = rng.normal(0, stray) * 0.55 + wander(n, 0.1, 5.0) * stray * 0.45
                a, b = 0, n
                if rng.random() > 0.55:
                    a, b = sorted(rng.integers(0, n, 2))
                for s in (-gauge, gauge) if gauge else (0,):
                    p = line + side * (off + s + rng.normal(0, 0.03))[:, None]
                    k = a
                    while k < b - 1:
                        e = min(b, k + (n if dashes >= 1 else int(rng.exponential(12) + 3)))
                        if rng.random() < dashes and e - k > 1:
                            pen.line([(x * SX + ACROSS / 2, z * SZ) for x, z in p[k:e]], fill=int(255 * rng.uniform(*much)), width=int(rng.integers(*wide)))
                        k = e
            total += np.asarray(sheet, np.float32) / 255
    return total


def main(told, feet, out):
    told = json.loads(Path(told).read_text(encoding="utf8"))
    low = np.load(feet)
    x = (np.arange(ACROSS) + 0.5) / SX - WIDE / 2
    z = (np.arange(DOWN) + 0.5) / SZ
    X, Z = np.meshgrid(x, z)
    near, mid, broad = cloud(1.2), cloud(9), cloud(45)

    stands = (low < 0.16).astype(np.float32)
    low_ = (low < 1.6).astype(np.float32)
    wheels = passes(MAIN + OFF, GAUGE, (4, 11))
    boots = passes([(p, many, stray * 2.1) for p, many, stray in FEET], 0.0, (4, 12), 0.45, (0.3, 1.0))
    wheels, boots = 1 - np.exp(-wheels / 7.0), 1 - np.exp(-boots / 4.5)
    bars = wheels * (1 - stands)
    # Scratches: something heavy pushed along, or dragged off the lanes.
    drag = passes([([(x0, z0), (x0 + dx, z0 + dz * 0.5), (x0 + dx * 1.7, z0 + dz)], 2, 0.10) for x0, z0, dx, dz in zip(rng.uniform(-12, 12, 60), rng.uniform(6, 90, 60), rng.normal(0, 0.7, 60), rng.normal(0, 3.0, 60))], 0.0, (1, 3), 0.8, (0.5, 1.0))
    wheels = np.clip(bars + 0.55 * np.clip(drag, 0, 1) * (soft(boots + wheels, 20) > 0.05), 0, 1)

    pack = np.clip(2.6 * soft(stands, 5), 0, 1) * 1.05 + 0.9 * soft(stands, 14) + 0.55 * soft(low_, 34)
    went = np.clip(soft(wheels, 10) * 1.6 + soft(boots, 12) * 1.2, 0, 1)
    pack = np.clip(pack * (1 + 0.25 * mid + 0.12 * near) - 0.75 * went, 0, 1)
    dust = np.clip(0.62 - 1.9 * soft(wheels, 30) - 1.5 * soft(boots, 30) + 0.10 * broad + 0.03 * mid + 0.5 * soft(low_, 30), 0, 1)

    stone, oil, burnt = np.zeros_like(X, np.float32), np.zeros_like(X, np.float32), np.zeros_like(X, np.float32)
    lying = 0
    for name, _, f, *_ in told["pieces"]:
        if name not in heaps.HEAPS:
            continue
        lying += 1
        cx, cz = f[3], f[11]
        i0, i1 = (int(np.clip((cx + s * 6 + WIDE / 2) * SX, 0, ACROSS)) for s in (-1, 1))
        j0, j1 = (int(np.clip((cz + s * 6) * SZ, 0, DOWN)) for s in (-1, 1))
        dx, dz = X[j0:j1, i0:i1] - cx, Z[j0:j1, i0:i1] - cz
        lx, lz = f[0] * dx + f[8] * dz, f[2] * dx + f[10] * dz
        h, off = heaps.lies(name, lx, lz)
        reach = 0.42 if name.startswith("Spill") else 0.30
        lies = np.where(h > 0, 1.0, np.exp(-off / reach) * 0.93 * (1 - 0.55 * heaps.trodden(name, lx, lz)))
        # Every place where rock comes down has dust round it for metres.
        dust[j0:j1, i0:i1] = np.maximum(dust[j0:j1, i0:i1], np.exp(-off / 1.1) * 0.95)
        stone[j0:j1, i0:i1] = np.maximum(stone[j0:j1, i0:i1], lies)
    # Wheels throw it aside, and it comes to rest along the foot of things.
    stone = stone * (1 - 0.55 * np.clip(wheels * 1.2, 0, 1) * (stone < 0.97)) + 0.30 * np.clip(pack - 0.35, 0, 1) + 0.10 * np.clip(broad * 0.5, 0, 1) * dust
    stone = np.clip(stone + 0.05 * mid * (stone < 0.9) * (stone > 0.05), 0, 1)

    # Rubber along the curves, and oil where a hauler stands to be loaded.
    oil += 0.35 * soft(np.clip(passes(OFF, GAUGE, (4, 10), 0.35) / 8, 0, 1), 1.5)
    for px, pz, r, much in [(-10.3, 31.0, 0.7, 0.9), (-13.9, 27.6, 0.9, 0.8), (-14.0, 76.2, 0.9, 0.8), (-5.6, 54.6, 0.5, 0.8), (-5.5, 78.8, 0.6, 0.7), (4.4, 40.4, 0.6, 0.9), (13.8, 38.0, 0.7, 0.7), (-9.8, 16.0, 0.6, 0.6), (-9.0, 63.4, 0.45, 0.8), (9.8, 66.8, 0.5, 0.5), (1.6, 89.4, 0.8, 0.7), (-11.4, 48.2, 0.5, 0.7)]:
        for _ in range(9):
            a, b, s = px + rng.normal(0, r * 0.8), pz + rng.normal(0, r), r * rng.uniform(0.15, 0.75)
            d = np.hypot(X - a, (Z - b) * rng.uniform(0.6, 1.0)) / s + 0.28 * mid + 0.10 * near
            oil = np.maximum(oil, much * rng.uniform(0.5, 1.0) * np.clip((1.05 - d) / 0.35, 0, 1))
    c, s = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
    # One foot torn off hot, one ground flush, one painted over, one cut in a hurry.
    for (fx, fz), much, wide in zip(LEGS, (1.0, 0.0, 0.42, 0.85), (0.17, 0.12, 0.15, 0.11)):
        d = np.hypot(X - TABLE[0] - fx * c - fz * s, Z - TABLE[1] + fx * s - fz * c) * (1 + 0.10 * mid)
        burnt = np.maximum(burnt, much * np.clip(1.15 - d / wide, 0, 1) ** 0.8)
        if not much:
            wheels = np.maximum(wheels, np.clip((1.15 - d / wide) * 2.5, 0, 0.9)).astype(np.float32)
    for px, pz, r in BURNT:  # a long cut or two, and a splash of sparks
        a = rng.uniform(0, math.pi)
        u, v = (X - px) * math.cos(a) + (Z - pz) * math.sin(a), -(X - px) * math.sin(a) + (Z - pz) * math.cos(a)
        d = np.maximum(np.abs(u) - r, 0) + np.abs(v) * 1.6
        burnt = np.maximum(burnt, 0.85 * np.clip(1 - d / 0.13 + 0.12 * mid, 0, 1))
        burnt = np.maximum(burnt, 0.45 * np.exp(-(d / 0.45) ** 2) * (cloud(1.0) > 1.4))

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, parts in (("worn", (wheels, pack, dust)), ("strewn", (stone, oil, boots, burnt))):
        Image.fromarray((np.clip(np.stack(parts, -1), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / f"{name}.png")
    print("wrote", out, lying, "heaps; means", *(f"{v.mean():.3f}" for v in (wheels, pack, dust, stone, oil, boots, burnt)))


if __name__ == "__main__":
    main(*sys.argv[1:4])
