"""The floors of the weigh house from above, and what ninety years of carrying did to each hand's breadth of them.   python tools/weigh_plan.py

Writes assets/marks/weigh_plan.png: across it 14 m of x, down it the 16 m of the house's floor from the door to the window and then the 6 m of the gallery's.
Red: how much it was trodden and slid over. Green: dirt packed along the foot of things. Blue: what was scored into it by what was dragged.
Nothing is laid on by hand: people and loads go from place to place some hundreds of times, never twice the same way. kit/skin.gdshaderinc (PLAN) draws the finer
half. Places are those of mill/mill_gate.gd and tools/blender/weigh_house.py.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, WIDE, LONG = 2048, 2048, 14.0, 22.0
SX, SZ = W / WIDE, H / LONG
rng = np.random.default_rng(11)
OUT = Path(__file__).resolve().parents[1] / "assets/marks/weigh_plan.png"

DOOR, PAN1, PAN2 = (0.0, -8.4), (-2.2, -1.6), (-0.4, 5.4)
WAYS = [  # through which places, how many times, how far apart
    ([DOOR, (-0.1, -6.6), (-1.0, -4.0), (-2.0, -2.3), PAN1], 420, 0.24),          # what goes out is brought to the pan
    ([DOOR, (0.5, -6.6), (2.6, -5.4), (4.7, -4.8), (4.85, -3.6)], 200, 0.26),     # to the rack
    ([(4.85, -5.7), (4.9, -4.2), (4.85, -2.4)], 190, 0.17),                       # along it
    ([(4.8, -3.4), (2.4, -2.6), (-0.6, -1.9), PAN1], 330, 0.26),                  # stones carried from the rack to the pan
    ([(4.9, -2.3), (5.6, -1.4), (6.25, -1.0)], 120, 0.16),                        # and to the shaker
    ([(4.0, 2.9), (4.0, 1.7), (3.0, 0.2), (0.4, -1.1), PAN1], 300, 0.24),         # goods out of the pen
    ([DOOR, (0.8, -6.0), (2.6, -2.4), (3.7, 0.4), (4.0, 1.9), (4.0, 3.0)], 260, 0.28),
    ([(4.0, 1.6), (4.0, 2.6), (3.0, 4.2), (1.0, 5.2), PAN2], 340, 0.22),
    ([PAN2, (-2.6, 5.9), (-4.4, 6.8), (-5.1, 7.35)], 150, 0.22),                  # to the bolt
    ([(-0.9, -3.2), (-0.8, -2.0), (-0.7, -0.6)], 110, 0.26),                      # where one stood to look up at the reed
    ([(6.2, 0.3), (6.25, 1.5)], 120, 0.18), ([(6.2, 1.1), (5.0, 1.45), (4.0, 1.5)], 110, 0.2),  # the sender's place, and from there to the bars
    ([(-6.0, -6.8), (-5.9, -3.0)], 60, 0.4), ([DOOR, (-1.6, -7.2), (-5.4, -6.2)], 90, 0.35),    # to what was stacked along the wall
    ([(2.0, 7.35), (-2.0, 7.4)], 90, 0.28), ([(6.2, 3.0), (6.2, 7.2)], 60, 0.3),
]
UP = [  # on the gallery: from where a sleeve set one down, to the chair, to the slate, along the rail
    ([(-3.2, 4.4), (-1.6, 5.4), (-0.4, 6.2)], 200, 0.22), ([(0.2, 6.5), (1.2, 7.1), (1.9, 7.3)], 220, 0.18), ([(-3.2, 4.4), (-3.4, 3.2), (-4.9, 2.5)], 170, 0.18),
    ([(-6.2, 2.45), (-3.4, 2.4), (-1.2, 2.42), (2.0, 2.45), (5.0, 2.5)], 170, 0.10), ([(0.0, 6.2), (-0.8, 3.6), (-1.3, 2.5)], 160, 0.2), ([(0.0, 6.3), (3.6, 6.6), (5.8, 7.1)], 60, 0.35),
]
FEET = [  # what stands on it: x0, z0, x1, z1
    (-7.3, -8.3, -0.96, -7.985), (0.96, -8.3, 7.3, -7.985), (-7.3, -8.3, -6.985, 8.3), (6.985, -8.3, 7.3, 8.3), (-7.3, 7.985, 7.3, 8.3), (-7.0, 1.95, 3.0, 2.05), (5.0, 1.95, 7.0, 2.05),
    *[(x - 0.075, z - 0.075, x + 0.075, z + 0.075) for x in (5.6, 6.3) for z in (-6.0, -3.9, -1.8)],
]
UNDER = (5.5, -6.1, 6.95, -1.7)  # the rack: no broom went right to the back of it


def smooth(pts, step=0.05):
    q = [np.array(p, float) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, round(np.hypot(*(c - b)) / step))
        t = np.arange(n)[:, None] / n
        out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3))
    return np.concatenate(out + [q[-2][None]])


def cloud(cell, octaves=3):
    out, amp, total = np.zeros((H, W), np.float32), 1.0, 0.0
    for _ in range(octaves):
        small = rng.random((max(2, int(LONG / cell) + 2), max(2, int(WIDE / cell) + 2)), np.float32)
        out += amp * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        total, amp, cell = total + amp, amp * 0.55, cell / 2
    return out / total


def trodden(ways, off):
    """Every time somebody went that way a sole's breadth of floor was rubbed, and not all along: at each step."""
    all_ = np.zeros((H, W), np.float32)
    for pts, many, apart in ways:
        line = smooth(pts)
        way = np.gradient(line, axis=0)
        side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.hypot(*way.T), 1e-6)[:, None]
        k = max(2, int(len(line) * 0.05 / 1.4) + 2)
        for _ in range(many):
            wander = np.interp(np.linspace(0, k - 1, len(line)), np.arange(k), rng.normal(0, apart * 1.55, k))
            on = line + side * wander[:, None]
            first, foot = rng.integers(0, 14), rng.integers(0, 2)
            for i in range(first, len(on), 14):  # 0.7 m from step to step
                foot = 1 - foot
                c = on[i] + side[i] * (0.10 if foot else -0.10)
                d = way[i] / max(np.hypot(*way[i]), 1e-6)
                x, y = (c[0] + 7.0) * SX, (c[1] + off) * SZ
                a = (d[0] * 0.13 * SX, d[1] * 0.13 * SZ)
                x0, x1, y0, y1 = int(x - 24), int(x + 25), int(y - 18), int(y + 19)
                if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
                    continue
                yy, xx = np.mgrid[y0:y1, x0:x1]
                u, v = (xx - x) / SX, (yy - y) / SZ
                l, s = u * d[0] + v * d[1], -u * d[1] + v * d[0]
                all_[y0:y1, x0:x1] += np.clip(1.25 - np.hypot(l / 0.145, s / 0.055), 0, 1)
            del a
    return all_


def packed():
    """Dirt lies against what stands there, least where people pass."""
    from_ = np.full((H, W), 9.0, np.float32)
    zz, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, z = xx / SX - 7.0, zz / SZ - 8.0
    for x0, z0, x1, z1 in FEET:
        from_ = np.minimum(from_, np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0)))
    ragged = cloud(0.5, 4)
    a = np.exp(-from_ / (0.05 + 0.17 * ragged)) * 0.95
    corner = np.exp(-np.hypot(np.minimum(np.abs(x + 7), np.abs(x - 7)), np.minimum(np.abs(z + 8), np.abs(z - 8))) / 0.40)
    a = np.maximum(a, corner * 0.9)
    x0, z0, x1, z1 = UNDER
    beneath = np.clip(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z)) / 0.45, 0, 1)
    a = np.maximum(a, beneath * (0.30 + 0.5 * ragged))
    # And upstairs: along the glass and the walls.
    zg = zz / SZ - 16.0 + 2.0
    up = np.minimum(np.minimum(x + 7, 7 - x), 8 - zg)
    b = np.exp(-np.maximum(up, 0) / (0.04 + 0.13 * ragged)) * 0.85
    return np.where(z > 8.0, b, a)


def scored():
    """Crates on their corners: some long, none straight for long, and most of them where things were turned round and set against a wall."""
    big = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(big)
    drags = []
    for z in np.linspace(-7.3, 1.2, 15):  # to and from the wall they were stacked by
        drags.append(((-6.6, z + rng.normal(0, 0.1)), (-6.6 + rng.uniform(0.5, 2.3), z + rng.normal(0, 0.5))))
    for _ in range(9):
        drags.append(((rng.normal(-1.0, 0.7), rng.uniform(-7.6, -5.6)), (rng.normal(-2.2, 0.6), rng.uniform(-3.4, -2.75))))
    for _ in range(8):
        drags.append(((rng.normal(4.0, 0.35), rng.uniform(1.2, 2.4)), (rng.normal(2.2, 0.8), rng.uniform(3.4, 4.2))))
    for _ in range(9):
        a = rng.uniform(-6.2, 6.0)
        drags.append(((a, 7.6), (a + rng.normal(0, 0.5), rng.uniform(5.6, 7.0))))
    for (x0, z0), (x1, z1) in drags:
        for corner in range(rng.integers(1, 3)):
            off, bent = rng.normal(0, 0.16, 2), rng.normal(0, 0.12)
            t = np.linspace(0, 1, 60)
            x, z = x0 + (x1 - x0) * t + off[0] * (corner > 0), z0 + (z1 - z0) * t + off[1] * (corner > 0) + bent * np.sin(np.pi * t)
            hard, wide = rng.uniform(90, 255), rng.integers(1, 4)
            for i in range(59):
                if rng.random() < 0.10:
                    continue
                d.line([((x[i] + 7) * SX * 2, (z[i] + 8) * SZ * 2), ((x[i + 1] + 7) * SX * 2, (z[i + 1] + 8) * SZ * 2)], fill=int(hard * rng.uniform(0.6, 1.0)), width=int(wide))
    return np.asarray(big.resize((W, H), Image.BOX), np.float32) / 255 * 1.5


def main():
    a = trodden(WAYS, 8.0) + trodden(UP, 14.0)
    a *= 0.45 + 1.1 * cloud(0.8, 4)  # no plate of it is as hard as the next, and no coat went on as thick
    soft = lambda q, r: np.asarray(Image.fromarray(np.clip(q * 8, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 8  # noqa: E731
    a = 0.45 * soft(a, 1.5) + 0.35 * soft(a, 14) + 0.40 * soft(a, 46)
    red = 1 - np.exp(-a / 10.0)
    out = np.stack([red, packed() * (1 - 0.75 * red), scored()], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT, optimize=True)
    print(OUT, [round(float(out[..., k].mean()), 3) for k in range(3)])


if __name__ == "__main__":
    main()
