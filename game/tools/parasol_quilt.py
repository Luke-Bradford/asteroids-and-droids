"""The pages of the quilts on the deck of the Parasol: what tools/blender/parasol_cloth.py let fall, with everything sewn, laced and nailed to it that is
too small to be drawn as a shape.

    python tools/parasol_quilt.py <folder with cloth_A.npy ...> <assets/models/parasol_ground> [quick]

Writes quilt_folds.png   red, green: which way each thread's breadth leans, across the panel and down it (0.5: flat)
                         blue: hem, tape and patch                 alpha: how much it stands up out of what is round it: what boots reach first
       quilt_marks.png   red: metal    green: cord and thread      blue: how much of the sky it sees      alpha: dust lies here
       steel_marks.png   nothing, for skins ask for one
       split.png         red, green: how the lips of a split lean  blue: how far it is open (over 0.5: through)       alpha: scorched beside it
Four panels to a page, A B over C D, each 2.4 m: 853 dots to the metre. Splits: 3.2 m by 3.2 m that meets itself at its edges.
Nothing here is one panel's own, for each drawing lies on that deck some sixty times: numbers, footmarks and mends are said by where they are.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DOTS, SIDE = 2048, 2.4
PER = DOTS / SIDE
EDGE, HOLE, APART = SIDE / 2 - 0.016, SIDE / 2 - 0.042, 0.15   # as in parasol_cloth.py
ROWS, LINES = (-0.8, -0.4, 0.0, 0.4, 0.8), (-0.6, 0.6)
LABEL = (-0.885, -0.985, 0.17, 0.085)                          # where the patch with its number is sewn on, and how big: skin_quilt_shaft.gdshader has it too
GONE = {"B": ((0.4, -0.15, 0.55),), "D": ((-0.4, -1.1, -0.35), (0.0, 0.62, 1.1))}   # the stitches that have gone, as in parasol_cloth.py
DEEP = 0.030                                                   # how far down one sees between two panels


def soft(a, r, wrap=False):
    if r <= 0:
        return a
    pad = 0 if wrap else min(a.shape[0] // 2, int(r * 3) + 2)
    b = np.pad(a, pad, mode="reflect") if pad else a
    ky, kx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    b = np.fft.irfft2(np.fft.rfft2(b) * np.exp(-2 * (np.pi * r) ** 2 * (kx ** 2 + ky ** 2)), b.shape)
    return (b[pad:-pad, pad:-pad] if pad else b).astype(np.float32)


def look(a, u, v):
    """a at column u and row v, smoothly."""
    u, v = np.clip(u, 0, a.shape[1] - 1.001), np.clip(v, 0, a.shape[0] - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g


def noise(rng, r, n=DOTS, wrap=False):
    a = soft(rng.standard_normal((n, n)).astype(np.float32), r, True)
    return a / a.std()


class Sheet:
    def __init__(self, high):
        self.high, self.metal, self.cord, self.hem = high, *(np.zeros_like(high) for _ in range(3))

    def window(self, x0, x1, y0, y1):
        i0, i1 = max(0, int((x0 + SIDE / 2) * PER)), min(DOTS, int((x1 + SIDE / 2) * PER) + 2)
        j0, j1 = max(0, int((y0 + SIDE / 2) * PER)), min(DOTS, int((y1 + SIDE / 2) * PER) + 2)
        if i1 <= i0 or j1 <= j0:
            return None
        X, Y = np.meshgrid((np.arange(i0, i1) + 0.5) / PER - SIDE / 2, (np.arange(j0, j1) + 0.5) / PER - SIDE / 2)
        return (slice(j0, j1), slice(i0, i1)), X, Y

    def cable(self, a, b, r, z0, z1, twist=0.0, arch=0.0, what="cord"):
        """A round cord from a to b, its middle at z0 and then z1 above what is under it at a and at b."""
        w = self.window(min(a[0], b[0]) - r, max(a[0], b[0]) + r, min(a[1], b[1]) - r, max(a[1], b[1]) + r)
        if w is None:
            return
        at, X, Y = w
        dx, dy = b[0] - a[0], b[1] - a[1]
        long = math.hypot(dx, dy)
        t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / long ** 2, 0, 1)
        side = ((X - a[0]) * dy - (Y - a[1]) * dx) / long
        d = np.hypot(X - a[0] - dx * t, Y - a[1] - dy * t)
        round_ = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
        h = z0 + (z1 - z0) * t + arch * 4 * t * (1 - t) + r * round_
        if twist:
            h = h + twist * np.cos((t * long + side * 0.9) / (r * 2.2) * math.tau) * round_
        on = d < r
        self.high[at] = np.where(on, np.maximum(self.high[at], h), self.high[at])
        getattr(self, what)[at] = np.where(on, 1.0, getattr(self, what)[at])


def panel(name, folder, seed):
    co = np.load(folder / f"cloth_{name}.npy")
    n, rng = co.shape[0], np.random.default_rng(seed)
    axis = (np.arange(DOTS) + 0.5) / PER - SIDE / 2
    X, Y = np.meshgrid(axis, axis)
    step = 2 * EDGE / (n - 1)
    rest = np.linspace(-EDGE, EDGE, n)
    off = [soft(co[..., 0] - rest[None], 0.7), soft(co[..., 1] - rest[:, None], 0.7)]
    z = co[..., 2]
    # Which thread lies over a place: found by looking where that thread would have to have come from.
    U, V = X.copy(), Y.copy()
    for _ in range(8):
        u, v = (U + EDGE) / step, (V + EDGE) / step
        U, V = X - look(off[0], u, v), Y - look(off[1], u, v)
    high = soft(look(z, (U + EDGE) / step, (V + EDGE) / step), 3.4)
    # Where a row ends beside the frame the cloth is pulled into a pit: it was eased there with a thumb.
    ease = sum(np.exp(-(((np.abs(U) - 0.085) / 0.030) ** 2 + ((V - y) / 0.024) ** 2)) for y in ROWS)
    high += (soft(high, 15) - high) * np.clip(ease * 1.3, 0, 1)
    hem_in = np.minimum(EDGE - np.abs(U), EDGE - np.abs(V))    # how far in from the hem, along the cloth
    s = Sheet(high)
    # Coated cloth keeps every crease it was ever folded into: sharp, short, and shallow.
    crumple = np.zeros_like(high)
    for r, much in ((30, 0.00105), (13, 0.00055), (6, 0.00022)):
        a = noise(rng, r)
        crumple += -np.abs(a) * much
    where = np.clip(noise(rng, 90) * 0.5 + 0.55, 0.12, 1.3)
    s.high += crumple * where
    # Each row of stitches draws the cloth down into a groove, and the thread lies in it.
    for y in ROWS:
        d = np.abs(V - y)
        s.high -= 0.0030 * np.exp(-(d / 0.0055) ** 2) * (np.abs(U) > 0.10) * (hem_in > 0.03) * (np.prod([1 - ((g[0] == y) & (U > g[1]) & (U < g[2])) for g in GONE.get(name, ())], axis=0) if GONE.get(name) else 1)
    for c in LINES:
        s.high -= 0.0030 * np.exp(-(np.abs(U - c) / 0.0055) ** 2) * (hem_in > 0.03)
    back = lambda u, v: (u + float(look(off[0], np.array([(u + EDGE) / step]), np.array([(v + EDGE) / step]))[0]), v + float(look(off[1], np.array([(u + EDGE) / step]), np.array([(v + EDGE) / step]))[0]))
    ground = soft(s.high, 2.5)
    level = lambda p: float(look(ground, np.array([(p[0] + SIDE / 2) * PER]), np.array([(p[1] + SIDE / 2) * PER]))[0])

    def sewn(a, b, long=0.0135, gap=0.0060, r=0.0013):
        k = math.hypot(b[0] - a[0], b[1] - a[1])
        for m in range(int(k / (long + gap))):
            t0, t1 = m * (long + gap) / k, (m * (long + gap) + long) / k
            p, q = (back(a[0] + (b[0] - a[0]) * t + rng.normal(0, 0.0005), a[1] + (b[1] - a[1]) * t + rng.normal(0, 0.0005)) for t in (t0, t1))
            s.cable(p, q, r, level(p) - 0.0006, level(q) - 0.0006, 0.0, 0.0009)
    for y in ROWS:
        cuts = sorted([-HOLE + 0.03, -0.105, 0.105, HOLE - 0.03] + [c for g in GONE.get(name, ()) if g[0] == y for c in g[1:]])
        for a, b in zip(cuts, cuts[1:]):
            if not (a >= -0.106 and b <= 0.106) and b - a > 0.04 and not any(g[0] == y and g[1] <= (a + b) / 2 <= g[2] for g in GONE.get(name, ())):
                sewn((a, y), (b, y))
    for c in LINES:
        sewn((c, -HOLE + 0.03), (c, HOLE - 0.03))
    # The hem: folded over twice and sewn down with two rows; it stands a little and its inner edge is a step.
    width = 0.052 + 0.0012 * noise(rng, 60)
    edge = np.clip((width - hem_in) / 0.0022, 0, 1)
    s.high += 0.0024 * edge
    s.hem = np.maximum(s.hem, edge * (hem_in > 0))
    ground[:] = soft(s.high, 2.0)
    for d in (0.0080, 0.0465):
        e = EDGE - d
        for a, b in (((-e, -e), (e, -e)), ((-e, e), (e, e)), ((-e, -e), (-e, e)), ((e, -e), (e, e))):
            sewn(a, b, 0.0068, 0.0030, 0.0010)
    # The strip over the frame: a flat tape down the ridge, sewn at both its edges, which is where every hand and knee came first.
    tape = np.clip((0.032 - np.abs(U)) / 0.002, 0, 1) * (hem_in > 0.052)
    s.high += 0.0016 * tape
    s.hem = np.maximum(s.hem, tape * 0.8)
    ground[:] = soft(s.high, 2.0)
    for c in (-0.0275, 0.0275):
        sewn((c, -HOLE + 0.03), (c, HOLE - 0.03), 0.0068, 0.0030, 0.0010)
    # The patch for its number.
    x, y, w, h = LABEL
    wx, wy = U - x + 0.0025 * noise(rng, 80), V - y + 0.002 * noise(rng, 80)
    inside = np.minimum(w / 2 - np.abs(wx), h / 2 - np.abs(wy))
    on = np.clip(inside / 0.0016 + 0.5, 0, 1)
    s.high += on * (0.0018 + 0.0006 * noise(rng, 22))
    s.hem = np.maximum(s.hem, on * 0.55)
    ground[:] = soft(s.high, 1.5)
    ring = [(x + a * (w / 2 - 0.006), y + b * (h / 2 - 0.006)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        sewn(a, b, 0.0060, 0.0035, 0.0011)
    # Between two panels: a dark slot with the flap of the one tucked under the other.
    gap = np.clip(-hem_in / 0.0025, 0, 1)
    s.high = s.high * (1 - gap) + (-DEEP * np.clip(-hem_in / 0.012, 0.3, 1.0)) * gap
    s.hem *= 1 - gap
    # Grommets, and the cord: over from a hole of the one to the next hole of the other, back under, all the way along.
    m = int(2 * HOLE / APART)
    spots = [-HOLE + 2 * HOLE * k / m for k in range(m + 1)]
    half = HOLE / m
    for t in spots:
        for side in (0, 1):
            for sg in (-1, 1):
                p = back(*((t, sg * HOLE) if side else (sg * HOLE, t)))
                win = s.window(p[0] - 0.03, p[0] + 0.03, p[1] - 0.03, p[1] + 0.03)
                at, A, B = win
                d = np.hypot(A - p[0], B - p[1])
                floor = level(p)
                s.high[at] = np.where(d < 0.0155, floor + 0.0022 * np.sqrt(np.clip(1 - ((d - 0.0102) / 0.0053) ** 2, 0, 1)), s.high[at])
                s.high[at] = np.where(d < 0.0052, floor - 0.012, s.high[at])
                s.metal[at] = np.where(d < 0.0155, 1.0, s.metal[at])
                s.cord[at] = np.where(d < 0.0155, 0.0, s.cord[at])
    for t in spots:
        for side in (0, 1):
            for sg in (-1, 1):
                far = t + sg * half
                if abs(t) > HOLE - 0.01 and abs(far) > HOLE:  # round the corner nothing goes
                    continue
                p = back(*((t, sg * HOLE) if side else (sg * HOLE, t)))
                q = (far, sg * SIDE / 2) if side else (sg * SIDE / 2, far)
                over = lambda k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
                s.cable(p, over(0.55), 0.0031, level(p) - 0.0030, 0.0085, 0.0007)
                s.cable(over(0.55), (q[0] * 2 - over(0.55)[0], q[1] * 2 - over(0.55)[1]), 0.0031, 0.0085, 0.0085, 0.0007, -0.0012)
    # What it all comes to.
    H = soft(s.high, 0.75)
    gy, gx = np.gradient(H, 1 / PER)
    see = np.ones_like(H)
    for r, k in ((3, 0.0016), (8, 0.0040), (22, 0.011), (60, 0.030)):  # shut in by whatever stands higher round it
        see *= 1 - 0.55 * np.clip((soft(H, r) - H) / k, 0, 1) ** 1.2
    proud = np.clip((H - soft(H, 26)) / 0.010, -1, 1) * 0.5 + 0.5
    dust = np.clip((soft(H, 12) - H) / 0.004, 0, 1)
    lean = lambda g: np.clip(0.5 + g * 0.5 / 1.6, 0, 1)
    print(f"panel {name}: from {H.min():.3f} to {H.max():.3f}, leans {np.abs(gx).mean():.3f}, open {see.mean():.2f}", flush=True)
    return np.stack([lean(-gx), lean(-gy), s.hem, proud], -1), np.stack([s.metal, s.cord, see, dust], -1), soft(H, 4)


def splits(seed=4, n=2048, wide=SIDE):
    """Where the brown cloth of a panel broke: from a stitch or a grommet, widest there, running on along its threads until it met another."""
    rng, per = np.random.default_rng(seed), n / wide
    open_, side_ = np.full((n, n), 99.0, np.float32), np.zeros((n, n, 2), np.float32)
    ends = []

    def run(p, way, wmax, long):
        """Woven cloth tears along its threads: straight, until it is stopped by the next tear, or turns the corner on to the other threads and opens a flap."""
        q, step = np.array(p, float), 0.010
        lean_, steps = rng.normal(0, 0.02), int(long / step)
        axis = np.array([1.0, 0.0]) if way % 2 == 0 else np.array([0.0, 1.0])
        axis = axis * (1 if way < 2 else -1)
        across = np.array([-axis[1], axis[0]])
        turns = int(steps * rng.uniform(0.35, 0.7)) if steps > 20 and rng.random() < 0.28 else -1
        line = [q.copy()]
        for k in range(steps):
            if k == turns:
                axis, across = across * rng.choice((-1, 1)), axis
            lean_ = lean_ * 0.94 + rng.normal(0, 0.018)
            d = axis + across * (lean_ + rng.normal(0, 0.06))
            q = q + d / np.hypot(*d) * step
            if k > 3 and open_[int(q[1] * per) % n, int(q[0] * per) % n] < 0.0015:
                line.append(q.copy())
                break
            line.append(q.copy())
        m = len(line) - 1
        for k in range(m):
            t = (k + 0.5) / m
            stroke(line[k], line[k + 1], max(0.0002, wmax * min(1.0, 0.35 + t * 7) * (1 - t) ** 0.75 * rng.uniform(0.82, 1.15)))
        if wmax > 0.0022 and m > 24:
            for _ in range(int(rng.integers(0, 2))):
                k = int(rng.integers(m // 5, m * 4 // 5))
                ends.append((line[k], (way + rng.choice((1, 3))) % 4, wmax * 0.55, long * rng.uniform(0.25, 0.55)))

    def stroke(a, b, w):
        reach = 0.045
        c = (a + b) / 2
        i0, j0 = int((c[0] - reach) * per), int((c[1] - reach) * per)
        m = int(2 * reach * per) + 1
        I, J = np.arange(i0, i0 + m), np.arange(j0, j0 + m)
        X, Y = np.meshgrid((I + 0.5) / per, (J + 0.5) / per)
        d = b - a
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d), 0, 1)
        ox, oy = X - a[0] - d[0] * t, Y - a[1] - d[1] * t
        e = np.hypot(ox, oy) - w
        at = np.ix_(J % n, I % n)
        nearer = e < open_[at]
        open_[at] = np.where(nearer, e, open_[at])
        L = np.hypot(ox, oy) + 1e-6
        curl = min(1.0, w / 0.0035)
        side_[at] = np.where(nearer[..., None], np.stack([ox / L * curl, oy / L * curl], -1), side_[at])

    middle, rows, lines, hole = wide / 2, (-0.8, -0.4, 0.0, 0.4, 0.8), (-0.6, 0.6), wide / 2 - 0.042
    for k in range(8):  # off a row of stitches, up or down; the next row stops it
        ends.append((np.array([middle + rng.choice((-1, 1)) * rng.uniform(0.12, 1.05), middle + rng.choice(rows)]), int(rng.choice((1, 3))), 0.0105 * rng.uniform(0.35, 1.0) ** 1.5, rng.uniform(0.12, 0.37)))
    for k in range(3):  # or along one
        ends.append((np.array([middle + rng.choice((-1, 1)) * rng.uniform(0.2, 0.9), middle + rng.choice(rows) + rng.choice((-1, 1)) * 0.007]), int(rng.choice((0, 2))), rng.uniform(0.004, 0.0075), rng.uniform(0.15, 0.42)))
    for k in range(9):  # and in from where it is laced
        at, side = rng.integers(-7, 8) * 2 * hole / 15.44, int(rng.integers(0, 4))
        ends.append((middle + np.array([(-hole, at), (at, -hole), (hole, at), (at, hole)][side]), (0, 1, 2, 3)[side], rng.uniform(0.002, 0.0075), rng.uniform(0.05, 0.24)))
    for _ in range(26):
        down = rng.random() < 0.7
        ends.append((np.array([middle + rng.uniform(-1.1, 1.1), middle + rng.choice(rows)] if down else [middle + rng.choice(lines), middle + rng.uniform(-1.1, 1.1)]), int(rng.choice((1, 3) if down else (0, 2))), rng.uniform(0.0005, 0.0013), rng.uniform(0.03, 0.20)))
    while ends:
        run(*ends.pop(0))
    fray = soft(rng.standard_normal((n, n)).astype(np.float32), 1.2, True)
    open_ += fray / fray.std() * 0.00035
    # Here and there a thread or two still goes across, one way or the other as the weave has them.
    for ax in (0, 1):
        for _ in range(9000):
            at, i, j = int(rng.integers(0, n)), int(rng.integers(0, n)), int(rng.integers(14, 30))
            at = (at, slice(i, i + j)) if ax else (slice(i, i + j), at)
            open_[at] = np.where(open_[at] < 0, np.maximum(open_[at], 0.0006), open_[at])
    d = np.maximum(open_, 0)
    # A lip curls up as it dries: steep at the break, gone a thumb's breadth away.
    up = np.exp(-d / 0.011) * 0.95
    lean = -side_ * up[..., None]
    inside = np.clip(0.5 - open_ / 0.008, 0, 1)
    burnt = np.exp(-d / 0.012)
    print(f"splits: {100 * (open_ < 0).mean():.2f} % of it is open", flush=True)
    return np.stack([0.5 - lean[..., 0] * 0.5, 0.5 - lean[..., 1] * 0.5, inside, burnt], -1)


def main(folder, out, only=None):
    out.mkdir(parents=True, exist_ok=True)
    if only == "split":
        Image.fromarray((np.clip(splits(), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(out / "split.png")
        return
    pages, high = [np.zeros((DOTS * 2, DOTS * 2, 4), np.float32) for _ in range(2)], {}
    for k, name in enumerate("ABCD"):
        a = panel(name, folder, 20 + k)
        at = (slice(k // 2 * DOTS, (k // 2 + 1) * DOTS), slice(k % 2 * DOTS, (k % 2 + 1) * DOTS))
        pages[0][at], pages[1][at], high[name] = a
    np.savez_compressed(out / "high.npz", **{k: a[::4, ::4].astype(np.float16) for k, a in high.items()})  # what parasol_ground.py bends its panels by
    for page, file in zip([*pages, splits()], ("quilt_folds", "quilt_marks", "split")):
        Image.fromarray((np.clip(page, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(out / f"{file}.png")
        print(f"wrote {out / file}.png", flush=True)
    Image.new("RGB", (8, 8), (0, 0, 255)).save(out / "steel_marks.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
