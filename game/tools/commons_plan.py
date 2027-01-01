"""The whole floor of the commons from above, and what forty people and then nobody did to each hand's breadth of it.

python game/tools/commons_plan.py <commons.json> <folder>          tools/commons_plan.sh makes the first (dev/tell.gd) and then calls this

Writes <folder>/trod.png    red: where the seal is walked through    green: dirt packed at the foot of things    blue: dust    alpha: bleached by the sun
       <folder>/left.png    red: where water stood                   green: scraped, dented                      blue: what lay there kept it dark
                            alpha: how far the deck under it worked, and so how far it cracked
Nothing is painted by hand: feet go along the way from door to garden to galley, some hundreds of times and never twice the same; the sun comes
through the panes tools/blender/commons_deck.py draws, along Hall.SUN; dirt lies at the foot of whatever the game itself says stands there.
kit/skin_commons.gdshader draws what is finer: these are a centimetre to a dot. Measured in the room's own space: x to starboard, z aft from the way in.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WIDE, LONG, ACROSS, DOWN = 28.0, 50.0, 2048, 4096
SX, SZ = ACROSS / WIDE, DOWN / LONG
AT = 108.0  # MillView.CREW: where the room stands in the world
rng = np.random.default_rng(40)

DOOR, LOCK, LAST = (0.0, -0.3), (13.9, 7.5), (0.0, 49.6)
TABLE = (7.45, 24.0, 31.2, 0.94)  # the long table that is gone: x of its middle, from, to, how wide
TREE, ROUND = (0.0, 27.0), 5.00
BEST = (-11.95, 17.5)             # before the window people liked best
RUG = (-6.75, 16.5, 4.3, 3.0, -2.0)  # x, z, wide, long, turned: gone too
SUNS = [((0.74, -0.60, 0.22), 1.0, 9.0), ((0.70, -0.60, 0.26), 0.45, 16.0), ((0.50, -0.72, -0.48), 0.62, 12.0)]
BLINDS = {4: 2.35, 6: 1.30}  # by bay, how far down the top pane one has stuck: tools/blender/commons_deck.py
# Hall.SUN first, as she has lain since. Then as she wandered about it. Then as she lay in the yards while the room was being lived in, the other way about.


def around(k):
    a = np.linspace(k, k + 2 * np.pi, 25)
    return [(TREE[0] + ROUND * np.cos(t), TREE[1] + ROUND * np.sin(t)) for t in a]


# Where everybody went a way of tile is let in, kit/skin_commons.gdshader, and that is where most of their feet are. But nobody goes round a corner that he can cut:
# from either door straight to the counter, from the counter to where one sat, and past the couches to the windows, there are lanes in the open floor too.
PATHS = [  # through where, how many times, how far they strayed
    ([DOOR, (0.0, 7.0), (0.0, 14.0), (0.0, 21.8)], 330, 0.17), ([LOCK, (9.0, 7.5), (4.5, 7.5), (0.5, 7.5)], 170, 0.17),
    ([(3.0, 22.5), (6.0, 22.5), (9.0, 22.5), (11.6, 22.5)], 300, 0.17), ([(11.8, 20.2), (11.75, 22.5), (11.8, 24.8)], 420, 0.17),
    ([(0.0, 32.0), (0.0, 38.0), (0.0, 44.0), LAST], 210, 0.17),
]
CUT = [  # the same, for corners cut
    ([(0.4, 9.5), (3.6, 14.2), (7.6, 18.6), (11.2, 21.0)], 190, 0.15), ([(0.5, 41.0), (3.4, 35.6), (7.9, 29.0), (11.2, 24.2)], 230, 0.15),
    ([(11.0, 25.6), (9.9, 32.0), (9.9, 40.0), (5.6, 46.6), (1.2, 48.6)], 120, 0.14), ([(4.4, 24.8), (6.6, 23.9), (9.6, 23.3)], 60, 0.14),
    ([(-0.6, 12.4), (-3.6, 14.4), (-6.2, 15.1), (-10.6, 16.6), (-11.8, 17.4)], 150, 0.14), ([(-0.6, 39.6), (-3.4, 36.9), (-5.6, 35.6), (-10.9, 35.9)], 120, 0.14),
    ([(-4.9, 28.4), (-7.6, 31.6), (-7.0, 33.2)], 70, 0.12), ([(8.8, 8.2), (10.2, 12.0), (10.6, 16.4), (11.5, 19.6)], 130, 0.13),
]
SLOW = [  # beside the windows, along the seats: a narrow one
    ([(-11.85, 11.0), (-11.80, 17.5), (-11.85, 26.0), (-11.80, 34.0), (-11.85, 39.6)], 70, 0.12)]
LIDS = [(-2.532, 6.10, 0.90, 0.70), (-2.532, 14.55, 0.80, 0.62), (-6.98, 29.10, 0.70, 0.70), (5.063, 34.60, 0.90, 0.70), (10.35, 13.15, 0.70, 0.50)]  # tools/blender/commons_deck.py
OVER = 2                          # the one whose trap ran over


def on_vault():
    """The line of the vault by the metre, as tools/blender/commons.py has it: the point `s` metres along it from the right-hand floor."""
    a = np.pi * np.arange(6001) / 6000
    line = np.stack([14 * np.copysign(np.abs(np.cos(a)) ** 0.62, np.cos(a)), 15 * np.abs(np.sin(a)) ** 0.62], 1)
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    return run, line


def smooth(pts, step=0.08):
    q = [np.array(p, float) for p in pts]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, round(np.hypot(*(c - b)) / step))
        t = np.arange(n)[:, None] / n
        out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3))
    return np.concatenate(out + [q[-2][None]])


def soft(a, r):
    """`r` in centimetres."""
    ky, kx = np.fft.fftfreq(a.shape[0])[:, None] * SZ / 100, np.fft.rfftfreq(a.shape[1])[None] * SX / 100
    pad = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (kx ** 2 + ky ** 2)), a.shape)
    return pad.astype(np.float32)


def cloud(r):
    a = soft(rng.standard_normal((DOWN, ACROSS)).astype(np.float32), r)
    return a / a.std()


def dots(x, z): return x * SX + ACROSS / 2, z * SZ


def passes(paths, wide, dashes, much):
    """Everybody who went along `paths`, one line laid over another. `dashes`: a foot does not touch everywhere."""
    total = np.zeros((DOWN, ACROSS), np.float32)
    for pts, many, stray in paths:
        line = smooth(pts)
        way = np.gradient(line, axis=0)
        way /= np.hypot(way[:, 0], way[:, 1])[:, None] + 1e-9
        side, n = np.stack([-way[:, 1], way[:, 0]], 1), len(line)
        for lot in range(0, many, 8):
            sheet = Image.new("L", (ACROSS, DOWN), 0)
            pen = ImageDraw.Draw(sheet)
            for _ in range(min(8, many - lot)):
                k_ = max(2, int(n * 0.08 / 3.0) + 2)
                off = rng.normal(0, stray) * 0.95 + np.interp(np.linspace(0, k_ - 1, n), np.arange(k_), rng.normal(0, 1, k_)) * stray * 0.55
                p, k, foot = line + side * off[:, None], int(rng.integers(0, 9)), int(rng.choice((-1, 1)))
                while k < n - 4:  # a step is 0.65 m, a hand to either side of the way
                    q = p[k:k + 4] + side[k:k + 4] * 0.10 * foot
                    if rng.random() < dashes:
                        pen.line([dots(x, z) for x, z in q], fill=int(255 * rng.uniform(*much)), width=int(rng.integers(*wide)))
                    k, foot = k + 8, -foot
            total += np.asarray(sheet, np.float32) / 255
    return total


def feet(told):
    """What stands on the floor or hangs within a hand of it: every triangle of the game's own pieces that comes so low."""
    sheet, near = Image.new("L", (ACROSS, DOWN), 0), Image.new("L", (ACROSS, DOWN), 0)
    pen, over = ImageDraw.Draw(sheet), ImageDraw.Draw(near)
    kinds, made = {5126: "<f4", 5123: "<u2", 5125: "<u4"}, {}
    for name, path, flat, *_ in told["pieces"]:
        if name.startswith(("Floor", "Litter", "Creeper", "Shell", "Halo", "Trail", "Marks")) or not 95 < flat[11] < 162 or abs(flat[3]) > 16:
            continue
        if path not in made:
            f = Path(path).read_bytes()
            n = struct.unpack("<I", f[12:16])[0]
            g, b = json.loads(f[20:20 + n]), f[28 + n:]
            made[path] = {}
            for m in g["meshes"]:
                tris = []
                for p in m["primitives"]:
                    lots = []
                    for i in (p["attributes"]["POSITION"], p["indices"]):
                        a = g["accessors"][i]
                        v = g["bufferViews"][a["bufferView"]]
                        c = 3 if a["type"] == "VEC3" else 1
                        lots.append(np.frombuffer(b, kinds[a["componentType"]], a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c))
                    tris.append(lots[0][lots[1].reshape(-1, 3)])
                made[path][m["name"].split(".")[0]] = np.concatenate(tris)
        t = made[path].get(name.split(".")[0])
        if t is None:
            continue
        m = np.array(flat).reshape(3, 4)
        q = t @ m[:, :3].T + m[:, 3]
        low = q[..., 1].min(1)
        for keep, into in ((low < 0.05, pen), (low < 0.50, over)):
            for a in q[keep & (q[..., 1].max(1) > -0.02)]:
                into.polygon([dots(x, z - AT) for x, z in a[:, (0, 2)]], fill=255)
    return np.asarray(sheet, np.float32) / 255, np.asarray(near, np.float32) / 255


def sun():
    """The shape of every window, laid on the floor along the sun."""
    run, line = on_vault()
    long = run[-1]
    head, foot = long - 14.0, long - 0.66
    mid, tall = (head + foot) / 2, foot - head
    out = np.zeros((DOWN, ACROSS), np.float32)
    for way, much, blur in SUNS:
        sheet = Image.new("L", (ACROSS, DOWN), 0)
        pen = ImageDraw.Draw(sheet)
        for bay in range(2, 8):
            for a, h in ((-tall / 2 + 0.16, 4.10), (-tall / 2 + 4.42, 4.10), (-tall / 2 + 8.68, tall - 8.84)):
                a, h, w = a + 0.07, h - 0.14, 3.79  # what the outermost step of the frame leaves open
                top = BLINDS.get(bay, 0.0) if a < -tall / 4 else 0.0
                for lo, much_ in ((0.0, 0.45), (top - 0.23, 1.0)) if top else ((0.0, 1.0),):  # behind a blind it went on for half of the time
                    ring = []
                    for u, v, a0 in ((w / 2, h, 0), (-w / 2, h, 1), (-w / 2, lo, 2), (w / 2, lo, 3)):
                        cu, cv = u - np.sign(u) * 0.2, v + (0.2 if v == lo else -0.2)
                        ring += [(cu + 0.2 * np.cos(np.pi / 2 * (a0 + t)), cv + 0.2 * np.sin(np.pi / 2 * (a0 + t))) for t in np.linspace(0, 1, 5)]
                    lands = []
                    for p, q in zip(ring, ring[1:] + ring[:1]):
                        for k in range(6):  # the vault is a curve, and so is the edge of what comes through it
                            u, s = p[0] + (q[0] - p[0]) * k / 6, mid + a + p[1] + (q[1] - p[1]) * k / 6
                            x, y = np.interp(s, run, line[:, 0]), np.interp(s, run, line[:, 1])
                            t = y / -way[1]
                            lands.append(dots(x + way[0] * t, (bay + 0.5) * 5 + u + way[2] * t))
                    pen.polygon(lands, fill=int(255 * much_))
        out = 1 - (1 - out) * (1 - much * np.clip(soft(np.asarray(sheet, np.float32) / 255, blur), 0, 1))
    return out


def main(told, out):
    told = json.loads(Path(told).read_text(encoding="utf8"))
    x, z = (np.arange(ACROSS) + 0.5) / SX - WIDE / 2, (np.arange(DOWN) + 0.5) / SZ
    X, Z = np.meshgrid(x.astype(np.float32), z.astype(np.float32))
    near, mid, broad = cloud(2.0), cloud(12), cloud(70)
    stands, low = feet(told)

    round_ = [(around(k), 44, 0.17) for k in (0.3, 1.9, 3.4, 5.0)]
    steps = passes(PATHS + SLOW + CUT + round_, (4, 9), 0.85, (0.35, 1.0))
    trod = 1 - np.exp(-(0.55 * soft(steps, 3) + 0.45 * soft(steps, 9)) / 2.2)
    # Where people stood: before the counter, before the best window, at the table's sides, round the group of seats, at the doors.
    for px, pz, a, b, much in ((-12.05, 17.5, 0.38, 0.90, 0.90), (0.0, 0.6, 0.9, 0.5, 0.7), (0.0, 48.9, 1.0, 0.6, 0.65), (-12.15, 27.4, 0.26, 0.7, 0.40), (-12.15, 37.0, 0.26, 0.6, 0.35),
                               (4.4, 4.95, 0.40, 0.30, 0.45), (11.55, 17.5, 0.24, 0.8, 0.40), (11.55, 32.5, 0.24, 0.8, 0.35)):
        trod = 1 - (1 - trod) * (1 - much * np.exp(-(((X - px) / a) ** 2 + ((Z - pz) / b) ** 2) ** 1.2 / 1.4))
    tx, t0, t1, tw = TABLE
    along = np.clip((Z - t0) / 0.3, 0, 1) * np.clip((t1 - Z) / 0.3, 0, 1)
    for s in (-1, 1):  # two rows of heels, the whole length of the table
        trod = 1 - (1 - trod) * (1 - 0.16 * np.exp(-((X - tx - s * 0.34) / 0.13) ** 2) * along * (0.72 + 0.28 * np.sin((Z - t0) * 2 * np.pi / 0.62) ** 2))
    trod *= np.clip(1.0 + 0.03 * mid + 0.06 * near, 0, 1.3)

    # What lay there and is gone. It kept the seal, and it kept the sun off.
    kept = np.zeros_like(X)
    c, s_ = np.cos(np.radians(RUG[4])), np.sin(np.radians(RUG[4]))
    u, v = (X - RUG[0]) * c - (Z - RUG[1]) * s_, (X - RUG[0]) * s_ + (Z - RUG[1]) * c
    kept = np.maximum(kept, np.clip(1.0 - np.maximum(np.abs(u) - RUG[2] / 2, np.abs(v) - RUG[3] / 2) / 0.018, 0, 1) * (np.maximum(np.abs(u) - RUG[2] / 2, np.abs(v) - RUG[3] / 2) < 0.018))
    top = np.maximum(np.abs(X - tx) - tw / 2, np.maximum(t0 - Z, Z - t1))
    table = np.clip(0.5 - top / 0.05, 0, 1)
    # Couches that stood elsewhere once: a frame's two feet either end, and the strip under them that never was walked on.
    old = [(-9.1, 16.8, 0.0), (7.3, 17.4, 180.0), (-9.0, 33.2, 0.0), (7.2, 35.3, 180.0)]
    for px, pz, _ in old:
        kept = np.maximum(kept, 0.75 * np.clip(0.5 - np.maximum(np.abs(X - px) - 0.42, np.abs(Z - pz) - 1.55) / 0.06, 0, 1))
    trod *= 1 - 0.88 * np.clip(kept, 0, 1)

    # Scraped: chairs drawn back from the table and pushed in, seats dragged about, the table itself dragged out.
    sheet = Image.new("L", (ACROSS * 2, DOWN * 2), 0)
    pen = ImageDraw.Draw(sheet)

    def scrape(pts, much, wide=2): pen.line([tuple(2 * d for d in dots(*q)) for q in smooth(pts, 0.03)], fill=int(255 * much), width=wide)
    for s in (-1, 1):
        for k in range(11):
            for _ in range(int(rng.integers(6, 12))):  # one place at the table, over and over
                a, b = t0 + 0.42 + k * 0.625 + rng.normal(0, 0.05), rng.uniform(0.10, 0.42)
                for leg in (-0.19, 0.19):
                    x0 = tx + s * rng.uniform(0.52, 0.74)
                    scrape([(x0, a + leg), (x0 + s * b * 0.5, a + leg + rng.normal(0, 0.006)), (x0 + s * b, a + leg + rng.normal(0, 0.022))], rng.uniform(0.12, 0.60), 1)
    for _ in range(26):
        a, p = rng.uniform(0, 2 * np.pi), (rng.uniform(-8, 8), rng.uniform(4, 47))
        d = np.array([np.cos(a), np.sin(a)]) * rng.uniform(0.2, 1.4)
        for off in (0.0, 0.46)[:int(rng.integers(1, 3))]:
            scrape([(p[0] - d[1] * off, p[1] + d[0] * off), (p[0] + d[0] * 0.5 - d[1] * off, p[1] + d[1] * 0.5 + d[0] * off + rng.normal(0, 0.03)), (p[0] + d[0] - d[1] * off, p[1] + d[1] + d[0] * off)], rng.uniform(0.2, 0.5), 1)
    for (px, pz, _), (qx, qz) in zip(old, ((-8.3, 16.0), (6.6, 18.0), (-8.3, 34.0), (6.4, 36.0))):  # from where it stood to where it stands
        for a in (-1.53, 1.53):
            for b in (-0.30, 0.30):
                for t in np.arange(0, 1, 0.09):  # they hopped, and did not slide: a line of short marks
                    if rng.random() < 0.55:
                        e = t + rng.uniform(0.02, 0.07)
                        u = [(px + (qx - px) * h + b + 0.05 * np.sin(3 * h) + rng.normal(0, 0.006), pz + (qz - pz) * h + a + rng.normal(0, 0.006)) for h in (t, (t + e) / 2, e)]
                        scrape(u, rng.uniform(0.2, 0.55), 2)
    marks = np.asarray(sheet.resize((ACROSS, DOWN), Image.BOX), np.float32) / 255
    for k in range(6):  # its feet: dents, four to a foot
        for a in (-0.31, 0.31):
            for b in (-0.16, 0.16):
                d = np.hypot(X - tx - a, Z - (t0 + 0.55 + k * 1.22) - b)
                marks = np.maximum(marks, np.clip((0.034 - d) / 0.012, 0, 1))

    # Water: under the bed's rim, where the first garden leaked, and once from the ceiling pad that fell.
    from_rim = np.hypot(X - TREE[0], Z - TREE[1]) - 3.02
    turn = np.arctan2(Z - TREE[1], X - TREE[0])
    far = 0.32 + 0.30 * np.sin(turn * 2 + 0.7) + 0.24 * np.sin(turn * 3 - 1.1) + 0.16 * np.sin(turn * 7 + 2.0) + 0.50 * np.exp(-((turn - 0.9) / 0.35) ** 2) + 0.75 * np.exp(-((turn + 2.3) / 0.25) ** 2)
    ragged = cloud(5)
    d = from_rim + 0.050 * mid + 0.022 * ragged + 0.006 * near
    water = np.zeros_like(X)
    broken = np.clip(0.55 + 0.75 * cloud(26) + 0.25 * cloud(7), 0, 1)  # a crust: it broke up where a foot or a broom came
    e = d - np.maximum(far, 0.02)
    water = np.maximum(water, np.where(e < 0, np.exp(e / 0.030), np.exp(-(e / 0.004) ** 2)) * broken * (d > -0.1))  # thick at its outer edge, sharp there, and thinning inwards
    water = np.maximum(water, 0.24 * (e < 0) * (0.45 + 0.55 * np.clip(1 + e / 0.35, 0, 1)) * (d > -0.1))
    e = d - np.maximum(far * 0.62 + 0.05 * np.sin(turn * 5), 0.02)  # and one thin line inside it, in places, where it stood a second time
    water = np.maximum(water, 0.62 * np.exp(-(e / 0.005) ** 2) * np.clip(cloud(18) - 0.2, 0, 1) * (d > -0.1))
    for px, pz, r in ((3.9, 11.2, 0.75), (12.0, 21.4, 0.22), (12.1, 23.0, 0.16), (-11.9, 32.1, 0.55), (-12.0, 33.1, 0.35)):
        e = np.hypot(X - px, (Z - pz) * 0.9) - r * (1 + 0.10 * mid)
        water = np.maximum(water, 0.80 * np.exp(-((e + 0.02 * ragged * r) / 0.007) ** 2) * np.clip(0.4 + 0.8 * broken, 0, 1) + 0.18 * (e < 0))

    lids = np.zeros_like(X)
    for k, (px, pz, w, h) in enumerate(LIDS):  # a broom goes over the frame of a lid, and leaves something against it every time
        q = np.maximum(np.abs(X - px) - w / 2, np.abs(Z - pz) - h / 2)
        lids = np.maximum(lids, np.exp(-np.maximum(q, 0) / 0.035) * (q > -0.02) * (0.42 + 0.16 * mid))
        if k == OVER:  # it ran over, stood, and dried back twice
            for far_, much in ((0.34, 0.80), (0.21, 0.50)):
                e = np.hypot(np.maximum(np.abs(X - px) - w / 2 + 0.1, 0), np.maximum(np.abs(Z - pz) - h / 2 + 0.1, 0)) - 0.1 - far_ * (1 + 0.22 * mid) - 0.10 * np.clip((X - px) * -1.2, -1, 1)
                water = np.maximum(water, (much * np.exp(-(e / 0.018) ** 2) * np.clip(0.55 + 0.55 * broad + 0.10 * near, 0.08, 1) + 0.30 * much * (e < 0)) * (q > 0))
    dirt = np.clip(1.9 * soft(stands, 4), 0, 1) + 0.55 * soft(stands, 11) + 0.45 * soft(low, 22)
    dirt = np.clip(dirt * (1 + 0.22 * mid + 0.10 * near) - 0.55 * soft(trod, 8) * (1 - np.clip(2 * soft(stands, 3), 0, 1)) + np.clip(lids, 0, 1), 0, 1)
    dust = np.clip(0.60 - 0.62 * soft(trod, 25) + 0.10 * broad + 0.04 * mid + 0.4 * soft(low, 30), 0.0, 1)
    bleach = np.clip(sun() * (1 - 0.95 * kept) * (1 - 0.75 * table) * (1 - 0.6 * soft(low, 6)) * (1 + 0.04 * broad), 0, 1)
    # Steel works most where most of it hangs free: half way between the ribs, out in the middle, and by the hole that was cut for the stair.
    works = np.clip(0.45 + 0.22 * broad * 0.6 + 0.35 * np.exp(-((X - 7.7) ** 2 + (Z - 42.5) ** 2) / 9) + 0.55 * np.exp(-((from_rim - 0.6) / 0.9) ** 2) + 0.15 * np.exp(-(X / 8) ** 2), 0, 1)

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    kept = np.clip(np.maximum(kept, 0.8 * table * np.exp(-((np.abs(X - tx) - 0.0) / 0.24) ** 4)), 0, 1)
    for name, parts in (("trod", (trod, dirt, dust, bleach)), ("left", (water, marks, kept, works))):
        Image.fromarray((np.clip(np.stack(parts, -1), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / f"{name}.png")
    print("wrote", out, "means", *(f"{v.mean():.3f}" for v in (trod, dirt, dust, bleach, water, marks, kept, works)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
