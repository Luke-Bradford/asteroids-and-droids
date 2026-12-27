"""The Kettle, an ice hauler: the passage behind her hatch and the mess at the end of it. People lived here weightless, so there are pads on every
side but the deck, hoops of bare steel between them to push off from, and a rail on either hand.

blender --background --factory-startup --python tools/blender/kettle.py -- <out.glb>
Drawn with the sill of her hatch at 0 and the passage going along -z. mill_kettle.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from mathutils import Vector  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, loft, lofted, louvres, moved, pierced, pod, rounded, shell, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

W, H, LONG = 2.4, 2.5, 12.0
WAY = (1.0, 2.0, 0.32)  # the hole through a wall: how wide, how high, how round its corners
MW, MH, ML = 7.0, 2.8, 7.0
FAR = LONG + 0.2  # where the mess begins
PANE = (2.4, 1.1)
KEEP |= {"KettleLong": 0.9, "KettleMouth": 0.9, "KettlePass": 0.9, "KettleMess": 0.9, "KettleLeaf": 0.8, "KettleTable": 0.8, "KettlePane": 0.8}


def quilt(p, where, wide, tall, n, deep=0.16):
    """Foam in cloth, pulled in along its seams: `n` rolls side by side in one cover."""
    w = wide / n
    p.box("fibre", where @ at(0, 0, -deep / 2 - 0.01), (wide, tall, 0.02), 0)
    for k in range(n):
        shell(p, "pad", where @ at(-wide / 2 + (k + 0.5) * w, 0, 0), (w - 0.006, tall, deep), min(w, tall) * 0.30, min(0.085, w * 0.2))


def wall_with_way(p, z, wide, tall, y=None):
    """Two plates across with room between them for a leaf to go aside in, and a lip round the way through of bare steel."""
    y = tall / 2 if y is None else y
    w, h, c = WAY
    hole = moved(rounded(w, h, c, 7), 0, h / 2 + 0.06 - y)
    for s in (-1, 1):
        pierced(p, "liner_dark", at(0, y, z + s * 0.10), rounded(wide, tall, 0.1, 2), [hole], 0.06, 0.012)
        bezel(p, "steel", at(0, h / 2 + 0.06, z + s * 0.13, 0 if s > 0 else 180), (w + 0.30, h + 0.30, c + 0.15), (w - 0.02, h - 0.02, c - 0.01), 0.07, 0.03, n=7)
        for a, b in ((-0.62, 0.42), (0.62, 0.42), (-0.62, 1.06), (0.62, 1.06), (-0.62, 1.70), (0.62, 1.70)):
            bolt_head(p, at(a, b, z + s * 0.167, 0 if s > 0 else 180, FACE), 0.016, "steel")


def passage():
    p = Piece("KettlePass")
    p.box("shadow", up(0, -0.12, -LONG / 2), (W + 0.5, LONG, 0.04), 0)
    # Behind the pads it is dark, and nothing of the outside shows between them.
    for s in (-1, 1):
        p.box("shadow", at(s * (W / 2 + 0.24), H / 2, -LONG / 2), (0.03, H + 0.5, LONG), 0)
    p.box("shadow", at(0, H + 0.20, -LONG / 2), (W + 0.5, 0.03, LONG), 0)
    bays = 6
    b = LONG / bays
    for k in range(bays):
        z = -(k + 0.5) * b
        for s in (-1, 1):  # deck: two plates to a bay, trodden down the middle
            pierced(p, "sole", up(s * (W / 4 + 0.01), -0.05, z), rounded(W / 2 - 0.01, b - 0.17, 0.05, 2), [], 0.08, 0.01)
            m = at(s * (W / 2 + 0.05), 0, z, -90 * s)
            quilt(p, m @ at(0, 1.64, 0), b - 0.20, 1.16, 3)
            quilt(p, m @ at(0, 0.62, 0), b - 0.20, 0.72, 3)
            shell(p, "liner_dark", m @ at(0, 0.12, 0.02), (b - 0.18, 0.22, 0.10), 0.03, 0.02)
            # Overhead, a slope on either side down to the pads.
            quilt(p, at(s * 0.80, H - 0.10, z, -90 * s, 40), b - 0.20, 0.62, 3, 0.12)
        bar(p, "liner_dark", at(0, H + 0.02, z), (0.90, 0.10, b - 0.20), 0.03)
        if k % 2 == 0:
            bar(p, "iron", at(0, H - 0.045, z), (0.34, 0.05, 1.2), 0.02)
            p.box("strip", at(0, H - 0.075, z), (0.20, 0.02, 1.1), 0.008)
    for k in range(1, bays):  # the hoops
        z = -k * b
        pierced(p, "steel", at(0, H / 2, z), rounded(W + 0.42, H + 0.36, 0.55, 6), [rounded(W - 0.04, H - 0.02, 0.44, 8)], 0.13, 0.025)
        bar(p, "steel", at(0, -0.03, z), (W, 0.09, 0.15), 0.02)
    for s in (-1, 1):  # a rail on either hand
        x = s * (W / 2 - 0.16)
        p.pipe("steel", [(x, 1.02, -0.80), (x, 1.02, -LONG + 0.80)], 0.021, None, 14)
        for k in range(bays + 1):
            z = -min(max(k * b, 0.90), LONG - 0.90)
            p.pipe("steel", [(x, 1.02, z), (x + s * 0.14, 1.02, z)], 0.014, None, 10)
            p.lathe("steel", at(x + s * 0.13, 1.02, z, 0, 0, 90), [(0, -0.008), (0.040, -0.008), (0.040, 0.008), (0, 0.008)], 20)
    wall_with_way(p, 0.0, W + 0.5, H + 0.4)
    wall_with_way(p, -LONG - 0.0, W + 0.5, H + 0.4)
    # What she is like from outside, where one comes in: the two sides of a lock with no lid.
    for s in (-1, 1):
        shell(p, "hull", at(s * 1.75, 1.0, 1.0, -90 * s), (2.0, 3.4, 0.3), 0.20, 0.08)
    pierced(p, "sole", up(0, -0.05, 1.1), rounded(3.2, 1.9, 0.08, 2), [], 0.10, 0.02)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def leaf():
    """What closes a way. It goes aside along +x between the two plates. Its foot at 0. Both faces alike: two pressed panels and a grip."""
    p = Piece("KettleLeaf")
    w, h, c = WAY
    pierced(p, "accent", at(0, h / 2 + 0.06, 0), rounded(w + 0.10, h + 0.09, c + 0.04, 7), [], 0.075, 0.02)
    for s in (-1, 1):
        q = at(0, 0, s * 0.040, 0 if s > 0 else 180)
        for y, tall in ((0.58, 0.72), (1.48, 0.80)):
            shell(p, "accent", q @ at(0, y, 0), (0.74, tall, 0.022), 0.12, 0.010)
        bar(p, "steel", q @ at(0, 1.02, 0.008), (0.62, 0.05, 0.02), 0.01)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def mess():
    p, r = Piece("KettleMess"), random.Random(6)
    mid = -FAR - ML / 2
    p.box("shadow", up(0, -0.12, mid), (MW + 0.3, ML + 0.3, 0.04), 0)
    for s in (-1, 1):
        if s < 0:
            p.box("shadow", at(-(MW / 2 + 0.24), MH / 2, mid), (0.03, MH + 0.5, ML + 0.4), 0)
        else:  # but for the way out
            a, b, c, d = -FAR + 0.2, -FAR - 2 * ML / 4 - 0.1, -FAR - 3 * ML / 4 + 0.1, -FAR - ML - 0.2
            p.box("shadow", at(MW / 2 + 0.24, MH / 2, (a + b) / 2), (0.03, MH + 0.5, a - b), 0)
            p.box("shadow", at(MW / 2 + 0.24, MH / 2, (c + d) / 2), (0.03, MH + 0.5, c - d), 0)
        p.box("shadow", at(s * (MW / 4 + 0.55), MH / 2, -FAR + 0.10), (MW / 2 - 0.30, MH + 0.4, 0.03), 0)
    p.box("shadow", at(0, MH / 2 + 1.1, -FAR + 0.10), (MW, 0.7, 0.03), 0)
    p.box("shadow", at(0, MH + 0.12, mid), (MW + 0.5, 0.03, ML + 0.4), 0)
    for i in range(4):
        for j in range(4):
            pierced(p, "sole", up(-MW / 2 + (i + 0.5) * MW / 4, -0.05, -FAR - (j + 0.5) * ML / 4), rounded(MW / 4 - 0.015, ML / 4 - 0.015, 0.05, 2), [], 0.08, 0.01)
    # The sides, padded between posts; the way in; and the end wall, with the window. One bay of one side is the way out to the rest of her.
    q = at(MW / 2 + 0.16, 0, -FAR - 2.5 * ML / 4, -90)
    w, h, c = 1.2, 2.04, 0.34
    pierced(p, "liner_dark", q @ at(0, MH / 2, 0), rounded(ML / 4 - 0.02, MH, 0.1, 2), [moved(rounded(w, h, c, 7), 0, h / 2 + 0.05 - MH / 2)], 0.30, 0.015)
    for s in (-1, 1):
        bezel(p, "steel", q @ at(0, h / 2 + 0.05, s * 0.17, 0 if s > 0 else 180), (w + 0.26, h + 0.22, c + 0.12), (w - 0.02, h - 0.02, c - 0.01), 0.06, 0.028, n=7)
    for s in (-1, 1):
        for k in range(4):
            if s > 0 and k == 2:
                continue
            m = at(s * (MW / 2 + 0.05), 0, -FAR - (k + 0.5) * ML / 4, -90 * s)
            quilt(p, m @ at(0, 1.86, 0), ML / 4 - 0.18, 1.30, 3)
            quilt(p, m @ at(0, 0.70, 0), ML / 4 - 0.18, 0.90, 3)
            shell(p, "liner_dark", m @ at(0, 0.12, 0.02), (ML / 4 - 0.16, 0.22, 0.10), 0.03, 0.02)
        for k in range(1, 4):
            loft(p, "steel", up(s * (MW / 2 - 0.0), 0, -FAR - k * ML / 4), [(0.24, 0.14, 0.03, 0.0), (0.16, 0.12, 0.03, 0.4), (0.16, 0.12, 0.03, 2.1), (0.40, 0.14, 0.03, MH, -s * 0.10, 0.0)], n=4)
    for s in (-1, 1):
        w = (MW - 1.5) / 2
        for k in range(2):
            m = at(s * (0.78 + (k + 0.5) * w / 2), 0, -FAR + 0.02, 180)
            quilt(p, m @ at(0, 1.86, 0), w / 2 - 0.05, 1.30, 3)
            quilt(p, m @ at(0, 0.70, 0), w / 2 - 0.05, 0.90, 3)
    quilt(p, at(0, 2.55, -FAR + 0.02, 180), 1.44, 0.44, 3)
    end = -FAR - ML
    pw, ph = PANE
    pierced(p, "liner_dark", at(0, MH / 2, end), rounded(MW, MH, 0.1, 2), [moved(rounded(pw + 0.08, ph + 0.08, 0.28, 7), 0, 1.5 - MH / 2)], 0.10, 0.015)
    # Dark behind the end wall and out to the sides, or the sun on her tanks shows down the corner.
    pierced(p, "shadow", at(0, MH / 2, end - 0.09), rounded(MW + 0.56, MH + 0.5, 0.05, 1), [moved(rounded(pw + 0.30, ph + 0.30, 0.36, 6), 0, 1.5 - MH / 2)], 0.03, 0.0)
    bezel(p, "steel", at(0, 1.5, end + 0.05), (pw + 0.44, ph + 0.44, 0.42), (pw, ph, 0.24), 0.12, 0.04, n=7)
    shell(p, "glass", at(0, 1.5, end - 0.02), (pw + 0.04, ph + 0.04, 0.03), 0.26, 0)
    for s in (-1, 1):  # lockers either side of it
        for j in range(2):
            for i in range(2):
                shell(p, "ceramic", at(s * (1.86 + i * 0.86), 0.72 + j * 1.22, end + 0.16), (0.82, 1.16, 0.26), 0.07, 0.03)
                shell(p, "shadow", at(s * (1.86 + i * 0.86) + 0.26, 0.72 + j * 1.22, end + 0.292), (0.10, 0.20, 0.006), 0.03, 0.002)
                bar(p, "steel", at(s * (1.86 + i * 0.86) + 0.26, 0.72 + j * 1.22, end + 0.300), (0.022, 0.16, 0.022), 0.008)
    # Overhead.
    for k in range(4):
        z = -FAR - (k + 0.5) * ML / 4
        for i in range(4):
            bar(p, "liner_dark", at(-MW / 2 + (i + 0.5) * MW / 4, MH + 0.03, z), (MW / 4 - 0.03, 0.10, ML / 4 - 0.18), 0.03)
        if k in (1, 2):
            for x in (-1.6, 1.6):
                bar(p, "iron", at(x, MH - 0.045, z), (0.42, 0.06, 1.3), 0.02)
                p.box("strip", at(x, MH - 0.08, z), (0.26, 0.02, 1.2), 0.008)
    for k in range(1, 4):
        bar(p, "steel", at(0, MH - 0.02, -FAR - k * ML / 4), (MW, 0.16, 0.14), 0.03)
    # Where they cooked, for six: a front of drawers and a hood, along one side.
    g = at(-MW / 2 + 0.42, 0, -FAR - 2.1, 90)
    pod(p, "ceramic", g @ at(0, 0.52, -0.02), (2.3, 0.96, 0.62), 0.08, 0.03, 0.01, 5, 4)
    shell(p, "stone", g @ up(0, 1.03, 0.0), (2.4, 0.72, 0.05), 0.08, 0.016)
    for k in range(4):
        shell(p, "ceramic", g @ at(-0.84 + k * 0.56, 0.50, 0.31), (0.52, 0.78, 0.03), 0.05, 0.01)
        bar(p, "steel", g @ at(-0.84 + k * 0.56, 0.80, 0.335), (0.26, 0.02, 0.02), 0.008)
    pod(p, "ceramic", g @ at(0, 2.05, -0.06), (2.3, 0.50, 0.50), 0.10, 0.03, 0.01, 5, 4)
    louvres(p, g @ at(0, 2.02, 0.20), 1.6, 0.24, 6)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


LW, LH, LL, BAY = 2.4, 2.4, 30.0, 1.5
SIDE = 1.05  # how far from the mess wall's middle the long way leaves it, along z


def section(w, h, c, n=5):
    """The long way cut across: flat underfoot, and round everywhere else."""
    return rounded(w, h, c, n)


def long_way():
    """Thirty metres between where people lived and where she worked. No pads: this end was never warm. Hoops of steel, plates between them, and
    along the crown of it everything that had to get from one end to the other. Its mouth at 0, going along -z, middle at x 0."""
    p, r = Piece("KettleLong"), random.Random(31)
    for s in (-1, 1):
        p.box("shadow", at(s * (LW / 2 + 0.20), LH / 2, -LL / 2), (0.03, LH + 0.5, LL), 0)
    p.box("shadow", up(0, -0.14, -LL / 2), (LW + 0.4, LL, 0.03), 0)
    p.box("shadow", at(0, LH + 0.20, -LL / 2), (LW + 0.4, 0.03, LL), 0)
    bays = round(LL / BAY)
    for k in range(bays + 1):  # the hoops, every fourth a heavy one with feet to it
        z, heavy = -k * BAY, k % 4 == 0
        d = 0.20 if heavy else 0.10
        lip = 0.05 if heavy else 0.0
        pierced(p, "steel" if heavy else "frame", at(0, LH / 2, z), rounded(LW + 0.36, LH + 0.36, 0.5, 5), [rounded(LW - 0.10 - lip, LH - 0.06 - lip, 0.52, 9)], d, 0.022)
        if heavy:
            for s in (-1, 1):
                for y in (0.70, 1.20, 1.70):
                    for e in (-1, 1):
                        bolt_head(p, at(s * (LW / 2 - 0.02), y, z + e * 0.103, 0 if e > 0 else 180, FACE), 0.017, "steel")
    for k in range(bays):
        z = -(k + 0.5) * BAY
        b = BAY - 0.13
        for s in (-1, 1):  # underfoot: a grid of bars over a dished pan, with the pan showing at the sides
            pierced(p, "sole", up(s * 0.34, -0.045, z), rounded(0.66, b, 0.05, 3), [], 0.07, 0.012)
            m = at(s * (LW / 2 + 0.03), 0, z, -90 * s)
            # The wall: one tall plate, pressed in two fields, sometimes with a lid let into it.
            shell(p, "liner", m @ at(0, 1.20, -0.02), (b, 1.26, 0.09), 0.09, 0.03)
            if r.random() < 0.55:
                shell(p, "liner_dark", m @ at(0, 1.48, 0.030), (b - 0.26, 0.42, 0.02), 0.07, 0.008)
                shell(p, "liner_dark", m @ at(0, 0.88, 0.030), (b - 0.26, 0.42, 0.02), 0.07, 0.008)
            else:
                shell(p, "ceramic", m @ at(r.uniform(-0.12, 0.12), 1.34, 0.032), (0.74, 0.62, 0.03), 0.08, 0.010)
                bar(p, "steel", m @ at(0.0, 1.34, 0.056), (0.05, 0.22, 0.02), 0.008)
            # Rounding into the deck and into the crown.
            for y, roll, wide in ((0.27, -48, 0.72), (2.10, 48, 0.72)):
                shell(p, "liner_dark" if y < 1 else "liner", at(s * (LW / 2 - 0.19), y, z, -90 * s, roll), (b, wide, 0.06), 0.06, 0.02)
        shell(p, "liner_dark", at(0, LH + 0.03, z, 0, 90), (0.96, b, 0.06), 0.06, 0.02)
    # Along the crown: the great cold line in its jacket, two lesser ones, and a tray of cable that has come down at one end.
    p.pipe("cloth", [(-0.30, LH - 0.20, 0.0), (-0.30, LH - 0.20, -13.0), (-0.24, LH - 0.17, -14.0), (-0.24, LH - 0.17, -LL)], 0.105, 0.4, 20)
    for k in range(1, bays, 2):
        x, y = (-0.30, LH - 0.20) if k * BAY < 13.4 else (-0.24, LH - 0.17)
        p.lathe("steel", at(x, y, -k * BAY - 0.35, 0, FACE), [(0.100, -0.03), (0.118, -0.03), (0.118, 0.03), (0.100, 0.03)], 24)
    for x, rad, mat in ((0.02, 0.034, "copper"), (0.13, 0.026, "steel")):
        p.pipe(mat, [(x, LH - 0.12, 0.0), (x, LH - 0.12, -LL)], rad, None, 14)
    for k in range(bays):
        bar(p, "steel", at(0.07, LH - 0.10, -(k + 0.5) * BAY), (0.30, 0.025, 0.05), 0.008)
    pierced(p, "iron", at(0.42, LH - 0.13, -LL / 2, 0, 90), rounded(0.26, LL - 0.4, 0.02, 2), [], 0.012, 0.004)
    for e in (-1, 1):
        bar(p, "iron", at(0.42 + e * 0.13, LH - 0.105, -LL / 2), (0.012, 0.06, LL - 0.4), 0.004)
    for j in range(5):
        x = 0.33 + 0.045 * j
        pts = [(x, LH - 0.105, -0.1)] + [(x + r.uniform(-0.012, 0.012), LH - 0.100 + r.uniform(0, 0.02), -q) for q in range(2, 29, 3)] + [(x, LH - 0.105, -LL + 0.1)]
        p.pipe("rubber" if j % 2 else "cloth", pts, 0.017, 0.6, 10)
    # A rail on either hand, on stalks from the heavy hoops, worn bright.
    for s in (-1, 1):
        x = s * (LW / 2 - 0.17)
        p.pipe("steel", [(x, 1.06, -0.35), (x, 1.06, -LL + 0.35)], 0.023, None, 16)
        for k in range(0, bays + 1, 2):
            z = -min(max(k * BAY, 0.42), LL - 0.42)
            p.pipe("steel", [(x, 1.06, z), (x + s * 0.13, 1.06, z)], 0.015, None, 10)
            p.lathe("steel", at(x + s * 0.115, 1.06, z, 0, 0, 90), [(0, -0.010), (0.042, -0.010), (0.042, 0.010), (0, 0.010)], 20)
    # Lamps long dead, one to every heavy hoop but one.
    for k in (2, 6, 14, 18):
        z = -k * BAY
        bar(p, "iron", at(0.72, LH - 0.16, z, 0, 0, -40), (0.20, 0.05, 0.9), 0.02)
        p.box("strip", at(0.703, LH - 0.182, z, 0, 0, -40), (0.12, 0.015, 0.82), 0.006)
    # Where boots were kept, by the mouth: a tall case with a net over it, let into the wall.
    m = at(LW / 2 - 0.10, 0, -3 * BAY - 0.75, -90)
    pod(p, "ceramic", m @ at(0, 1.08, 0.02), (1.10, 1.62, 0.22), 0.10, 0.03, 0.01, 6, 4)
    for i in range(3):
        for j in range(3):
            bezel(p, "steel", m @ at(-0.33 + 0.33 * i, 0.62 + 0.46 * j, 0.135), (0.30, 0.42, 0.06), (0.25, 0.37, 0.045), 0.03, 0.01, n=5)
            shell(p, "shadow", m @ at(-0.33 + 0.33 * i, 0.62 + 0.46 * j, 0.128), (0.25, 0.37, 0.01), 0.045, 0.002)
            if r.random() < 0.72:
                pod(p, "rubber", m @ at(-0.33 + 0.33 * i, 0.54 + 0.46 * j, 0.10, 0, 0, r.uniform(-6, 6)), (0.12, 0.17, 0.10), 0.05, 0.03, 0.02, 5, 4)
    # A reel of hose on the other side, half run out.
    m = at(-LW / 2 + 0.02, 1.36, -5 * BAY - 0.75, 90)
    p.lathe("red", m @ at(0, 0, 0.08, 0, FACE), [(0, -0.09), (0.30, -0.09), (0.30, -0.07), (0.13, -0.06), (0.13, 0.06), (0.30, 0.07), (0.30, 0.09), (0, 0.09)], 36)
    for j in range(4):
        p.lathe("rubber", m @ at(0, 0, 0.032 + 0.032 * j, 0, FACE), [(0.13, -0.016), (0.235, -0.016), (0.25, 0), (0.235, 0.016), (0.13, 0.016)], 36)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def mouth():
    """The far end of the long way: a frame, and a leaf that somebody left standing open, folded back on the wall."""
    p = Piece("KettleMouth")
    w, h, c = 1.5, 2.1, 0.34
    pierced(p, "liner_dark", at(0, LH / 2, 0), rounded(LW + 0.36, LH + 0.36, 0.5, 5), [moved(rounded(w, h, c, 8), 0, h / 2 + 0.05 - LH / 2)], 0.18, 0.02)
    for s in (-1, 1):
        bezel(p, "steel", at(0, h / 2 + 0.05, s * 0.10, 0 if s > 0 else 180), (w + 0.28, h + 0.24, c + 0.12), (w - 0.02, h - 0.02, c - 0.01), 0.06, 0.028, n=8)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def table():
    """Six places at it and nothing to sit on: a bar to hook a foot under, and a strap at each to be drawn in by."""
    p, r = Piece("KettleTable"), random.Random(60)
    shell(p, "stone", up(0, 0.98, 0), (2.7, 1.10, 0.05), 0.42, 0.018)
    shell(p, "steel", up(0, 0.945, 0), (2.5, 0.92, 0.03), 0.36, 0.01)
    for x in (-0.8, 0.8):
        loft(p, "steel", up(x, 0, 0), [(0.46, 0.40, 0.08, 0.0), (0.44, 0.38, 0.08, 0.03), (0.13, 0.13, 0.05, 0.12), (0.11, 0.11, 0.05, 0.78), (0.36, 0.40, 0.08, 0.93)], n=6)
    for s in (-1, 1):
        p.pipe("steel", [(-1.35, 0.0, s * 0.72), (-1.35, 0.17, s * 0.72), (1.35, 0.17, s * 0.72), (1.35, 0.0, s * 0.72)], 0.02, 0.09, 12)
        for k in range(3):
            x = -0.86 + 0.86 * k
            for e in (-0.15, 0.15):
                p.lathe("steel", at(x + e, 1.008, s * 0.47), [(0, -0.014), (0.026, -0.014), (0.026, 0.014), (0, 0.014)], 16)
            p.pipe("cloth", [(x - 0.15, 0.96, s * 0.56), (x - 0.13, 0.90, s * 0.66), (x, 0.87, s * 0.71), (x + 0.13, 0.90, s * 0.66), (x + 0.15, 0.96, s * 0.56)], 0.013, 0.05, 10)
    # Six was what it was made for. Sixty ate at it: strap by strap round the foot bars, each with somebody's own knot, and its end left floating.
    def ribbon(points, wide, along):
        """A flat strap through some points, its width lying `along`; it turns over a little as it goes."""
        rows = []
        for k, q in enumerate(points):
            way = (Vector(points[min(k + 1, len(points) - 1)]) - Vector(points[max(k - 1, 0)])).normalized()
            over = (along + way.cross(along) * 0.25 * math.sin(k * 0.5)).normalized() * wide / 2
            thick = way.cross(over).normalized() * 0.0016
            rows.append([Vector(q) + a for a in (over + thick, -over + thick, -over - thick, over - thick)])
        lofted(p, "cloth", rows)

    for s in (-1, 1):
        for k in range(21):
            x = -1.22 + 2.44 * k / 20 + r.uniform(-0.03, 0.03)
            ribbon([(x + 0.004 * j, 0.17 + 0.027 * math.sin(j * math.tau / 10), s * (0.72 + 0.027 * math.cos(j * math.tau / 10))) for j in range(24)], 0.036, Vector((1, 0, 0)))
            shell(p, "cloth", at(x + 0.03, 0.20, s * 0.735, r.uniform(-30, 30), -60), (0.052, 0.044, 0.026), 0.016, 0.010)
            if k % 2:
                continue
            q, way, turn, line = Vector((x + 0.03, 0.205, s * 0.75)), r.uniform(0.2, 1.2), r.uniform(-0.34, 0.34), []
            for j in range(r.randrange(7, 15)):
                line.append(tuple(q))
                way += turn
                q = q + Vector((0.010 * math.sin(j * 0.7), math.sin(way) * 0.036, s * math.cos(way) * 0.036))
            ribbon(line, 0.034, Vector((1, 0, 0)))
    # One cup still in its well, and what was in it stands out of it, the way it went.
    p.lathe("ceramic", at(0.86, 1.006, 0.26), [(0, 0.004), (0.036, 0.004), (0.043, 0.050), (0.045, 0.092), (0.041, 0.092), (0.038, 0.050), (0.033, 0.012), (0, 0.012)], 28)
    p.lathe("ice", at(0.86, 1.006, 0.26, 0, 4), [(0, 0.06), (0.039, 0.06), (0.040, 0.10), (0.034, 0.122), (0.018, 0.136), (0, 0.139)], 24)
    for k in range(6):  # wells that a cup was twisted into
        p.lathe("steel", at(-0.86 + 0.86 * (k % 3), 1.006, 0.26 if k < 3 else -0.26), [(0.050, -0.002), (0.050, 0.004), (0.040, 0.004), (0.038, -0.004), (0, -0.004)], 28)
    wear_rims(p, 0.005, 0.006)
    return lean(p)


def hub():
    """What a wheel's shaft comes out of the wall by. Drawn from the middle of the wheel, which looks along +z; the wall is 0.17 behind."""
    p = Piece("KettleHub")
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, -0.17), (0.155, -0.17), (0.155, -0.145), (0.140, -0.130), (0.092, -0.118), (0.076, -0.100), (0.072, -0.055), (0.056, -0.040), (0, -0.040)], 32)
    for k in range(6):
        bolt_head(p, at(0, 0, 0, 0, 0, k * 60 + 30) @ at(0.118, 0, -0.128, 0, FACE), 0.012, "steel", 6)
    wear_rims(p, 0.004, 0.005)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.03, grid=0.8, near=0.7)
    passage(), mess(), long_way(), mouth()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.015, 0.06, 0.4
    leaf()
    shapes.GRID = 0.5
    table(), hub()
    export(sys.argv[sys.argv.index("--") + 1])
