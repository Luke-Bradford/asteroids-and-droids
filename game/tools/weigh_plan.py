"""The floors of the weigh house from above, and what ninety years of carrying did to each hand's breadth of them.   python tools/weigh_plan.py

Writes assets/marks/weigh_plan.png: across it 14 m of x, down it the 16 m of the house's floor from the door to the window and then the 6 m of the gallery's.
Red: how much it was trodden and slid over. Green: dirt packed along the foot of things. Blue: what was scored into it by what was dragged. Alpha: how thick dust lies.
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
    ([DOOR, (-0.1, -6.6), (-1.0, -4.0), (-2.0, -2.3), PAN1], 900, 0.17),          # what goes out is brought to the pan
    ([DOOR, (0.5, -6.6), (2.6, -5.4), (4.7, -4.8), (4.85, -3.6)], 70, 0.26),      # to the rack
    ([(4.85, -5.7), (4.9, -4.2), (4.85, -2.4)], 190, 0.17),                       # along it
    ([(4.8, -3.4), (2.4, -2.6), (-0.6, -1.9), PAN1], 620, 0.17),                  # stones carried from the rack to the pan
    ([(4.9, -2.3), (5.6, -1.4), (6.25, -1.0)], 120, 0.16),                        # and to the shaker
    ([(4.0, 2.9), (4.0, 1.7), (3.0, 0.2), (0.4, -1.1), PAN1], 760, 0.17),         # goods out of the pen
    ([DOOR, (0.8, -6.0), (2.6, -2.4), (3.7, 0.4), (4.0, 1.9), (4.0, 3.0)], 90, 0.28),
    ([(4.0, 1.6), (4.0, 2.6), (3.0, 4.2), (1.0, 5.2), PAN2], 520, 0.19),
    ([PAN2, (-2.6, 5.9), (-4.4, 6.8), (-5.1, 7.35)], 150, 0.22),                  # to the bolt
    ([(-0.9, -3.2), (-0.8, -2.0), (-0.7, -0.6)], 110, 0.26),                      # where one stood to look up at the reed
    ([(6.2, 0.3), (6.25, 1.5)], 120, 0.18), ([(6.2, 1.1), (5.0, 1.45), (4.0, 1.5)], 110, 0.2),  # the sender's place, and from there to the bars
    ([(-6.0, -6.8), (-5.9, -3.0)], 60, 0.4), ([DOOR, (-1.6, -7.2), (-5.4, -6.2)], 60, 0.30),    # to what was stacked along the wall
    ([(2.0, 7.35), (-2.0, 7.4)], 90, 0.28), ([(6.2, 3.0), (6.2, 7.2)], 60, 0.3),
]
UP = [  # on the gallery: from where a sleeve set one down, to the chair, to the slate, along the rail
    ([(-3.2, 4.4), (-1.6, 5.4), (-0.4, 6.2)], 200, 0.22), ([(0.2, 6.5), (1.2, 7.1), (1.9, 7.3)], 220, 0.18), ([(-3.2, 4.4), (-3.4, 3.2), (-4.9, 2.5)], 170, 0.18),
    ([(-6.2, 2.45), (-3.4, 2.4), (-1.2, 2.42), (2.0, 2.45), (5.0, 2.5)], 170, 0.10), ([(0.0, 6.2), (-0.8, 3.6), (-1.3, 2.5)], 160, 0.2), ([(0.0, 6.3), (3.6, 6.6), (5.8, 7.1)], 60, 0.35),
    ([(-0.40, 6.35), (0.0, 6.48), (0.40, 6.35)], 420, 0.10),  # and before the chair, whose feet were never still
    ([(0.5, 6.1), (1.9, 6.6), (3.4, 7.2)], 150, 0.2),          # from the chair to the hooks
]
STOOD = [  # what stood there when the sweeping had stopped, and was taken away at the very end: x, z, wide, long, how far turned; nought long is round
    (-6.12, -6.55, 1.20, 0.80, 3), (-6.05, -5.55, 1.20, 0.80, -4), (-5.35, -3.05, 0.58, 0.0, 0), (-6.10, -2.75, 0.58, 0.0, 0), (-6.02, 0.75, 0.90, 0.62, 11),
    (-5.55, 4.10, 1.20, 1.00, -6), (-3.95, 3.25, 0.80, 0.60, 14), (6.20, 3.60, 0.60, 1.20, 2), (5.6, 6.6, 0.24, 0.22, 20), (4.9, 6.9, 0.30, 0.27, -12), (4.0, 6.5, 0.34, 0.31, 33),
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


WENT = [  # and the last few who went about in it when it lay already: each step is to be seen. The numbers are places, the last one how much has fallen in it since
    ([(-0.35, -7.7), (-1.5, -6.6), (-4.3, -5.6), (-5.3, -4.6), (-5.5, -4.2)], 0.03), ([(-5.2, -4.4), (-4.0, -3.4), (-2.9, -2.4)], 0.08),                       # to the three names, and to the pan
    ([(0.4, -7.6), (2.4, -5.6), (4.3, -2.6), (5.9, -0.9), (6.2, -0.75)], 0.13), ([(5.8, -1.0), (4.9, 0.3), (4.2, 1.6)], 0.18),                                 # to the shaker, and to the gate
    ([(3.6, 3.0), (2.4, 5.6), (3.4, 6.7), (4.6, 6.4)], 0.08), ([(-1.6, 6.6), (-3.6, 7.0), (-5.0, 7.3)], 0.03),                                                  # in the pen: to the stones, and to the bolt
    ([(-5.8, 9.0), (-3.0, 9.6), (-1.0, 11.2), (-0.7, 12.4)], 0.08), ([(0.7, 12.0), (2.6, 10.9), (5.2, 9.2)], 0.23), ([(3.2, 13.2), (1.2, 12.6), (0.5, 12.2)], 0.13),  # up there
]


def steps(x, z):
    """Where a boot came down: a sole and a heel, one side and then the other."""
    out = np.zeros_like(x)
    for n, (way, filled) in enumerate(WENT):
        q, pts = np.random.default_rng(500 + n), np.array(way, np.float32)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        far, at_, side = np.concatenate([[0], np.cumsum(seg)]), 0.1, 1
        while at_ < far[-1]:
            c = np.array([np.interp(at_, far, pts[:, k]) for k in (0, 1)])
            d = np.array([np.interp(min(at_ + 0.25, far[-1]), far, pts[:, k]) - np.interp(max(at_ - 0.25, 0), far, pts[:, k]) for k in (0, 1)])
            d /= np.hypot(*d) + 1e-6
            turn = side * 0.13 + q.normal(0, 0.05)
            d = np.array([d[0] * np.cos(turn) - d[1] * np.sin(turn), d[0] * np.sin(turn) + d[1] * np.cos(turn)])
            o = c + np.array([-d[1], d[0]]) * side * 0.095 + q.normal(0, 0.012, 2)
            i0, i1 = (max(0, int((o[1] + 8 - 0.3) * SZ)), int((o[1] + 8 + 0.3) * SZ)), (max(0, int((o[0] + 7 - 0.3) * SX)), int((o[0] + 7 + 0.3) * SX))
            s = np.s_[i0[0]:i0[1], i1[0]:i1[1]]
            u, v = (x[s] - o[0]) * d[0] + (z[s] - o[1]) * d[1], -(x[s] - o[0]) * d[1] + (z[s] - o[1]) * d[0]
            sole, heel = np.hypot((u - 0.050) / 0.098, v / 0.050), np.hypot((u + 0.095) / 0.042, v / 0.038)
            sole = np.where(np.sin(u * 230) > 0.55, sole + 0.25, sole)  # ribbed
            print_ = np.clip((1.06 - np.minimum(sole, heel)) / 0.16, 0, 1) * (1 - filled) * q.uniform(0.75, 1.0)
            out[s] = np.maximum(out[s], print_)
            at_, side = at_ + q.normal(0.42, 0.03), -side
    return out


def dusted(red, green):
    """For the last year nobody swept and people still went their ways; then nobody came, and nothing stirs in here. So it lies as it fell: over all, thickest where neither
    broom nor foot had been, thin where they went on walking, and not at all where something stood till it was carried out."""
    zz, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, z = (xx + 0.5) / SX - 7.0, (zz + 0.5) / SZ - 8.0
    house = z < 8.0
    wall = np.where(house, np.minimum(np.minimum(x + 7, 7 - x), np.minimum(z + 8, 8 - z)), np.minimum(np.minimum(x + 7, 7 - x), 16 - 2 - z + 0.0))
    ragged = cloud(0.9, 4)
    a = 0.60 + 0.50 * (ragged - 0.5) + 0.50 * np.exp(-np.maximum(wall, 0) / (0.22 + 0.30 * ragged))
    x0, z0, x1, z1 = UNDER
    a = np.maximum(a, 0.96 * np.clip(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z)) / 0.30, 0, 1))
    a *= 1 - np.clip((red - 0.10) / 0.42, 0, 1) ** 0.8 * 0.97
    for sx, sz, wide, long, turn in STOOD:
        t = np.radians(turn)
        u, v = (x - sx) * np.cos(t) + (z - sz) * np.sin(t), -(x - sx) * np.sin(t) + (z - sz) * np.cos(t)
        d = np.maximum(np.abs(u) - wide / 2, np.abs(v) - long / 2) if long else np.hypot(u, v) - wide / 2
        inside = np.clip(0.5 - d / 0.012, 0, 1)
        a = np.maximum(a, 0.62 * np.exp(-np.maximum(d, 0) / 0.05) * (d > 0)) * (1 - 0.94 * inside)  # it drifted up against it a little
    a *= 1 - 0.95 * steps(x, z)
    return np.clip(a, 0.03, 1.0)


def main():
    a = trodden(WAYS, 8.0) + trodden(UP, 14.0)
    a *= 0.45 + 1.1 * cloud(0.8, 4)  # no plate of it is as hard as the next, and no coat went on as thick
    soft = lambda q, r: np.asarray(Image.fromarray(np.clip(q * 8, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 8  # noqa: E731
    a = 0.45 * soft(a, 1.5) + 0.35 * soft(a, 14) + 0.40 * soft(a, 46)
    red = 1 - np.exp(-a / 10.0)
    out = np.stack([red, packed() * (1 - 0.75 * red), scored(), dusted(red, None)], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT, optimize=True)
    print(OUT, [round(float(out[..., k].mean()), 3) for k in range(4)])


if __name__ == "__main__":
    main()
