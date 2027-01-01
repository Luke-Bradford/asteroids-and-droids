"""How the spilt rock lies in Mill Hall 4: how high each heap stands at a place, and how far off it that place is. Numbers only, so that decks.py, which
models the heaps, and tools/deck_plan.py, which strews the deck round them, both have the same.

Crushed rock poured from above stands at 35 to 38 degrees and no steeper. What rolls furthest is what is biggest, so the foot is coarse and the
top is fine. A heap somebody has walked through has a way trodden in it. Every heap is drawn round its own nought, x and z in metres.
"""
import math

import numpy as np

STANDS = math.tan(math.radians(36.5))

# Where rock came down: x, z, how high it stood there, how steeply it falls away. `along`: a ridge, along a wall, from one x to the next.
# `way`: trodden, from, to, how wide. Those the ore pipes drop on (Mound0, 2 and 3) are highest a little off the middle, under the pipe's mouth.
HEAPS = {
    "Mound0": dict(tops=[(0.30, 0.42, 0.70, STANDS), (-0.55, -0.10, 0.36, STANDS), (0.75, -0.45, 0.20, 0.55)], seed=3),
    "Mound1": dict(tops=[(-0.45, 0.05, 0.50, STANDS), (0.75, -0.10, 0.36, STANDS), (0.20, 0.35, 0.22, 0.5)], seed=11),
    "Mound2": dict(tops=[(0.10, 0.16, 0.76, STANDS), (-0.40, -0.35, 0.44, STANDS), (0.45, -0.50, 0.22, 0.6)], seed=23),
    "Mound3": dict(tops=[(0.40, 0.45, 0.32, 0.55), (-0.70, -0.20, 0.24, 0.45), (-0.10, -0.70, 0.18, 0.40)], seed=31, way=((-1.5, 0.95), (1.5, -0.55), 0.24)),
    "Spill0": dict(tops=[(0.0, 0.0, 0.075, 0.040), (-1.0, 0.3, 0.15, 0.17), (0.9, -0.4, 0.13, 0.13), (0.2, 1.2, 0.10, 0.14), (-1.6, -1.1, 0.08, 0.13)], seed=43, way=((-2.8, -0.9), (2.9, 0.5), 0.27)),
    "Spill1": dict(tops=[(0.0, 0.0, 0.075, 0.040), (-1.5, 0.2, 0.17, 0.20), (0.2, -0.3, 0.12, 0.14), (1.7, 0.3, 0.15, 0.18)], seed=57),
    "Spill2": dict(tops=[(0.0, -0.2, 0.075, 0.040), (-0.6, 0.6, 0.13, 0.16), (0.7, -0.5, 0.14, 0.15), (0.0, -1.4, 0.09, 0.13)], seed=61),
    "Spill3": dict(tops=[(0.0, 0.0, 0.075, 0.040), (-1.1, -0.2, 0.22, 0.24), (0.8, 0.5, 0.18, 0.18), (1.5, -0.8, 0.10, 0.14)], seed=79, way=((-0.6, -2.3), (0.5, 2.3), 0.25)),
    "Drift0": dict(along=[(-3.2, 0.05, 0.10), (-2.0, 0.18, 0.30), (-0.8, -0.05, 0.22), (0.5, 0.12, 0.34), (1.9, 0.0, 0.18), (3.0, 0.1, 0.08)], seed=83),
    "Drift1": dict(along=[(-2.8, 0.0, 0.12), (-1.5, 0.12, 0.25), (0.1, -0.08, 0.12), (1.4, 0.06, 0.24), (2.7, 0.0, 0.07)], seed=97),
    "Drift2": dict(along=[(-3.3, 0.1, 0.12), (-1.9, -0.05, 0.36), (-0.6, 0.12, 0.42), (0.9, 0.05, 0.22), (2.2, -0.1, 0.30), (3.3, 0.0, 0.08)], seed=101),
    "Drift3": dict(along=[(-2.0, 0.0, 0.14), (-0.8, 0.12, 0.38), (0.5, 0.0, 0.30), (1.9, 0.05, 0.10)], seed=113),
    "Drift4": dict(along=[(-3.2, 0.0, 0.07), (-1.8, 0.05, 0.18), (0.0, -0.05, 0.11), (1.5, 0.06, 0.20), (3.1, 0.0, 0.08)], seed=127),
    "Drift5": dict(along=[(-2.4, 0.05, 0.14), (-1.2, -0.05, 0.40), (0.2, 0.15, 0.45), (1.3, 0.0, 0.25), (2.4, 0.0, 0.10)], seed=139),
}
# Half as wide and half as long as each may be, stones and all: what the hall keeps clear is counted on to the step (CLEAR in halls/mill_hall.gd).
HALF = {"Mound0": (1.5, 1.3), "Mound1": (1.9, 1.0), "Mound2": (1.2, 1.2), "Mound3": (1.6, 1.4), "Spill0": (3.0, 2.6), "Spill1": (3.4, 1.9), "Spill2": (2.4, 2.6), "Spill3": (2.8, 2.2),
        "Drift0": (3.6, 0.9), "Drift1": (3.2, 0.7), "Drift2": (3.7, 1.0), "Drift3": (2.4, 0.95), "Drift4": (3.6, 0.65), "Drift5": (2.9, 0.85)}
TOE, SINKS = 0.055, 0.022  # below this it runs out more and more gently, and its last stones lie this deep in the deck, where nobody sees them


def noise(x, z, cell, seed):
    """Soft noise, -1 to 1."""
    x, z = np.asarray(x) / cell, np.asarray(z) / cell
    i, j = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64)
    u, v = x - i, z - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)

    def dice(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 144269) & 0x7FFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0x7FFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1

    return (dice(i, j) * (1 - u) + dice(i + 1, j) * u) * (1 - v) + (dice(i, j + 1) * (1 - u) + dice(i + 1, j + 1) * u) * v


def slumps(name):
    """Where its side gave way, one night or another: from where, which way it went, how far, half how wide, and how deep a bite it left. Never at the top
    itself, for that is how high the heap stands, nor past the foot."""
    h, chance = HEAPS[name], np.random.default_rng(HEAPS[name]["seed"] + 500)
    out = []
    if "along" in h:
        for (x0, z0, y0), (x1, z1, y1) in zip(h["along"], h["along"][1:]):
            t, side = chance.uniform(0.3, 0.7), 1 if len(out) % 2 else -1
            top = y0 + (y1 - y0) * t
            if top > 0.15:
                a = side * math.pi / 2 + chance.uniform(-0.35, 0.35)
                out.append((x0 + (x1 - x0) * t + 0.05 * math.cos(a), z0 + (z1 - z0) * t + 0.05 * math.sin(a), a, top / STANDS * 1.02, top * chance.uniform(0.8, 1.4), top * 0.19))
        return out[:3]
    for tx, tz, top, slope in h["tops"]:
        for k in range(2 if top > 0.45 else 1 if top > 0.15 else 0):
            a = chance.uniform(0, math.tau) if not k else out[-1][2] + chance.uniform(1.9, 3.2)
            out.append((tx + 0.12 * top / slope * math.cos(a), tz + 0.12 * top / slope * math.sin(a), a, top / slope * 0.90, top / slope * chance.uniform(0.40, 0.60), top * chance.uniform(0.12, 0.17)))
    return out[:4]


def slid(name, x, z):
    """What the slumps took from it and laid down again further on, in metres: a bite with a sharp brow, and below it a tongue with a blunt end."""
    out = np.zeros(np.shape(x))
    for sx, sz, a, far, wide, deep in slumps(name):
        u = ((x - sx) * math.cos(a) + (z - sz) * math.sin(a)) / far
        v = (-(x - sx) * math.sin(a) + (z - sz) * math.cos(a)) / wide + 0.35 * noise(x, z, 0.33, HEAPS[name]["seed"] + 40)
        u = u + 0.10 * v * v + 0.10 * noise(x, z, 0.21, HEAPS[name]["seed"] + 41)
        bite, tongue = np.clip(1.0 - ((u - 0.34) / 0.34) ** 2 - v * v, 0, 1), np.clip(1.0 - ((u - 0.72) / 0.34) ** 2 - (v / 1.3) ** 2, 0, 1)
        bite, tongue = np.where(u < 0.34, bite ** 0.8, bite * bite * (3 - 2 * bite)), np.where(u > 0.72, tongue ** 0.8, tongue * tongue * (3 - 2 * tongue))
        out = out + deep * (0.95 * tongue - 1.05 * bite)
    return out


def off_line(x, z, a, b):
    """How far from the line a-b, and how far along it, 0 to 1."""
    ax, az = a
    dx, dz = b[0] - ax, b[1] - az
    t = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(x - ax - dx * t, z - az - dz * t), t


def trodden(name, x, z):
    """How far a place lies in the way somebody trod through the heap, 0 to 1."""
    if "way" not in HEAPS[name]:
        return np.zeros(np.shape(x))
    (a, b, wide), s = HEAPS[name]["way"], HEAPS[name]["seed"]
    d, _ = off_line(x + 0.12 * noise(z, x, 0.7, s + 8), z + 0.12 * noise(x, z, 0.7, s + 9), a, b)
    return 1 - np.clip((d - wide * 0.55) / (wide * 0.9), 0, 1)


def lies(name, x, z):
    """How high the heap stands at x, z over the deck (under it: not at all), and how many metres off its edge that is (none inside)."""
    h = HEAPS[name]
    x, z = np.asarray(x, np.float64), np.asarray(z, np.float64)
    s = h["seed"]
    # A heap is never round: it is pushed about by a hand's breadth.
    wild = 0.34 if name.startswith("Spill") else 0.16
    px, pz = x + wild * noise(x, z, 0.9, s) + 0.06 * noise(x, z, 0.3, s + 1), z + wild * noise(x, z, 0.9, s + 2) + 0.06 * noise(x, z, 0.3, s + 3)
    high, falls = np.full(x.shape, -9.0), np.full(x.shape, STANDS)
    for tx, tz, top, slope in h.get("tops", ()):
        d = np.hypot(px - tx, pz - tz)
        y = top - slope * (np.sqrt(d * d + 0.012) - 0.11)
        falls, high = np.where(y > high, slope, falls), np.maximum(high, y)
    line = h.get("along", ())
    for a, b in zip(line, line[1:]):
        d, t = off_line(px, pz, a[:2], b[:2])
        y = a[2] + (b[2] - a[2]) * t - STANDS * (np.sqrt(d * d + 0.008) - 0.09)
        high = np.maximum(high, y)
    off = np.maximum(-high / falls, 0.0)
    high = high + slid(name, x, z) * np.clip(high / 0.12, 0, 1)
    y = np.where(high > TOE, high, TOE * np.exp(np.clip((high - TOE) / TOE, -30, 0)))
    y = y + (0.016 * noise(x, z, 0.23, s + 5) + 0.010 * noise(x, z, 0.10, s + 6)) * np.clip(y / 0.08, 0, 1) - SINKS * np.exp(-np.maximum(y, 0) / 0.05)
    if "way" in h:
        trod = trodden(name, x, z)
        y = y * (1 - 0.94 * trod) - 0.014 * trod + 0.02 * np.sin(np.pi * trod) * np.clip(y / 0.05, 0, 1)  # what was in the way lies to either side
    wx, wz = HALF[name]  # and it goes to nothing before it is where it may not be
    edge = np.clip(np.minimum(wx - 0.06 - np.abs(x), wz - 0.06 - np.abs(z)) / 0.16, -1, 1)
    return np.minimum(y, y * np.clip(edge, 0, 1) - 0.03 * (1 - np.clip(edge, 0, 1))), off
