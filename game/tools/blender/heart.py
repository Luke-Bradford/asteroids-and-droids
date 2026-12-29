"""Where the cold pot from Long Tom stands, out on the deck by the ship's mouth: the ring it is set down in, the plate that things are laid on for
it, and the bed it casts in.

blender --background --factory-startup --python tools/blender/heart.py -- <out.glb>
Each drawn about its own place on the deck, the deck at y 0. mill_heart.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import bar, bezel, bolt_head, loft, pierced, pod, rounded, shell, skin, tub, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

KEEP |= {"HeartSeat": 0.8, "HeartPlate": 0.8, "HeartBed": 0.8, "HeartArm": 0.8, "HeartFace": 1.0, "HeartMelt": 1.0, "HeartGlow": 1.0}
MIDDLE = 1.36


def seat():
    """Four short legs grown out of the deck and the ring they hold. The pot's foot goes down into it, and two fat copper bars come to its coil out of
    the hull: a coil that size wants ten thousand amps."""
    p = Piece("HeartSeat")
    p.lathe("frame", at(), [(0.0, -0.06), (1.86, -0.06), (1.86, 0.03), (1.74, 0.09), (1.30, 0.11), (0.0, 0.11)], 72)
    for k in range(4):
        a = 45 + 90 * k
        q = at(1.55 * math.cos(math.radians(a)), 0, 1.55 * math.sin(math.radians(a)), 90 - a)
        loft(p, "frame", q @ up(0, 0.04, 0), [(0.62, 0.70, 0.14, 0.0), (0.54, 0.60, 0.13, 0.10), (0.38, 0.40, 0.10, 0.40, 0, 0.06), (0.36, 0.34, 0.10, 0.86, 0, 0.10), (0.42, 0.40, 0.11, 1.04, 0, 0.12)], n=6)
        pod(p, "accent", q @ at(0, 1.02, -0.16), (0.30, 0.16, 0.26), 0.05, 0.03, 0.01, 4, 3)
        for s in (-1, 1):
            bolt_head(p, q @ at(s * 0.22, 0.13, 0.24, 0, -90), 0.036)
    p.lathe("steel", at(0, 0.86, 0), [(1.24, 0.0), (1.24, 0.14), (1.30, 0.20), (1.50, 0.20), (1.56, 0.14), (1.56, 0.0), (1.50, -0.05), (1.30, -0.05), (1.24, 0.0)], 72)
    # The way in for the current, and for the water that keeps the copper cold.
    for s in (-1, 1):
        p.pipe("copper", [(-3.95, 0.52, s * 0.20), (-2.4, 0.52, s * 0.20), (-1.95, 0.62, s * 0.20), (-1.62, 0.92, s * 0.20), (-1.18, 0.98, s * 0.20)], 0.085, 0.25, 14)
        p.pipe("pipe", [(-3.95, 0.28, s * 0.46), (-2.2, 0.28, s * 0.46), (-1.85, 0.40, s * 0.52), (-1.52, 0.52, s * 0.56), (-1.02, 0.52, s * 0.50)], 0.055, 0.2, 12)
    for x in (-3.3, -2.35):
        loft(p, "frame", up(x, 0.0, 0), [(0.26, 1.30, 0.06, 0.0), (0.22, 1.20, 0.06, 0.10), (0.16, 1.14, 0.05, 0.36), (0.20, 1.16, 0.05, 0.66)], n=4)
    wear_rims(p, 0.010, 0.012)
    return lean(p)


def plate():
    """What is laid here goes in the pot. A tray of dark ribbed iron with a worn yellow edge, its corners low enough to drag a thing over."""
    p, r = Piece("HeartPlate"), random.Random(3)
    shell(p, "frame", up(0, 0.01, 0), (2.74, 1.94, 0.10), 0.22, 0.035)
    pierced(p, "accent", up(0, 0.075, 0), rounded(2.66, 1.86, 0.20, 6), [rounded(2.44, 1.64, 0.14, 6)], 0.020, 0.006)
    for k in range(11):
        bar(p, "iron", at(-1.10 + 0.22 * k, 0.085, 0, 90), (1.56, 0.05, 0.13), 0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt_head(p, at(sx * 1.24, 0.09, sz * 0.84, 0, -90), 0.030)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def bed():
    """An open trough of water-cooled copper, lined up under the lip of the pot. What sets in it is a length of steel. Its sides lie back and it is shallow:
    what lies in it has to come out over the side by hand."""
    p = Piece("HeartBed")
    long = 4.7
    tub(p, "copper", at(0, 0.41, 0), (0.62, long - 0.26), (1.00, long), 0.175, 0.055, 0.07, 5)
    for k in range(10):  # the ribs it is held in, each one casting, with a foot to every other
        z = -2.07 + 0.46 * k
        loft(p, "frame", at(-0.56, 0.36, z, 90), [(0.13, 0.10, 0.03, 0.0), (0.13, 0.13, 0.03, 0.14), (0.13, 0.13, 0.03, 0.98), (0.13, 0.10, 0.03, 1.12)], n=3)
        for s in (-1, 1):
            loft(p, "frame", up(s * 0.545, 0.32, z), [(0.09, 0.13, 0.03, 0.0), (0.09, 0.13, 0.03, 0.17), (0.05, 0.11, 0.02, 0.215)], n=3)
        if k % 3 == 0:
            loft(p, "frame", up(0, 0.0, z), [(1.30, 0.42, 0.08, 0.0), (1.22, 0.36, 0.08, 0.06), (0.90, 0.20, 0.06, 0.17), (0.98, 0.16, 0.06, 0.32)], n=4)
    for s in (-1, 1):  # the water: in along one side, out along the other
        p.pipe("pipe", [(s * 0.68, 0.24, -long / 2 - 0.10), (s * 0.68, 0.24, long / 2 - 0.2), (s * 0.52, 0.24, long / 2 + 0.02), (s * 0.30, 0.42, long / 2 + 0.02)], 0.048, 0.14, 12)
        for k in range(5):
            p.pipe("copper", [(s * 0.68, 0.24, -1.84 + 0.92 * k), (s * 0.68, 0.34, -1.84 + 0.92 * k), (s * 0.45, 0.46, -1.84 + 0.92 * k)], 0.022, 0.06, 10)
    # The spout: from the lip of the pot to over the near end. It stops short of where a length lies, or the length is thrown up on it.
    m = at(0, 1.10, -2.66, 0, 30)
    skin(p, "ceramic", [[(m @ at(x, y, z)).to_translation() for x, y in ((-w, h), (-w, -h), (w, -h), (w, h), (w * 0.72, h), (w * 0.55, -h * 0.35), (-w * 0.55, -h * 0.35), (-w * 0.72, h))] for w, h, z in ((0.24, 0.15, 0.0), (0.20, 0.12, 0.3), (0.15, 0.09, 0.60))])
    loft(p, "frame", up(0, 0.0, -2.56), [(0.60, 0.34, 0.08, 0.0), (0.40, 0.24, 0.07, 0.14), (0.26, 0.16, 0.06, 0.84)], n=4)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def arm():
    """What lifts from the plate to the pot: a mast by the rail, leaning in, and two flat heads on it that look down at what they have hold of. They never
    touch it. Drawn about the point on the deck half way between the two, its mast at +x."""
    p = Piece("HeartArm")
    loft(p, "frame", up(1.74, 0.0, 0), [(0.62, 0.90, 0.14, 0.0), (0.56, 0.82, 0.14, 0.12), (0.34, 0.50, 0.12, 0.60), (0.30, 0.42, 0.11, 2.6, 0.05, 0), (0.30, 0.44, 0.11, 3.5, 0.0, 0), (0.34, 0.60, 0.12, 4.15, -0.16, 0)], n=6)
    for s in (-1, 1):
        q = at(1.52, 3.95, s * 0.10, 0 if s > 0 else 180)
        loft(p, "frame", q, [(0.30, 0.34, 0.09, 0.0), (0.24, 0.26, 0.08, 0.6), (0.30, 0.30, 0.08, 1.15)], n=5)
        h = at(1.30, 3.86, s * 1.22, -90, 38)
        # A tray of folded sheet bolted to a back plate, open in front, where its coils are bedded in glazed stuff behind two bars.
        pierced(p, "steel", h, rounded(1.16, 0.86, 0.03, 3), [], 0.014, 0.003)
        pierced(p, "hull", h @ at(0, 0, 0.092), rounded(1.07, 0.77, 0.045, 5), [rounded(1.058, 0.758, 0.039, 5)], 0.170, 0.002)
        pierced(p, "hull", h @ at(0, 0, 0.012), rounded(1.14, 0.84, 0.05, 5), [rounded(1.060, 0.760, 0.040, 5)], 0.008, 0.002)
        pierced(p, "ceramic", h @ at(0, 0, 0.080), rounded(1.056, 0.756, 0.038, 5), [], 0.140, 0.003)
        for x in (-0.50, -0.25, 0.0, 0.25, 0.50):
            for e in (-1, 1):
                bolt_head(p, h @ at(x, e * 0.402, 0.016, 0, -90), 0.011)
        for y in (-0.20, 0.0, 0.20):
            for e in (-1, 1):
                bolt_head(p, h @ at(e * 0.553, y, 0.016, 0, -90), 0.011)
        for x in (-0.30, 0.30):
            p.box("steel", h @ at(x, 0, 0.168), (0.040, 0.752, 0.010), 0.002)
            for y in (-0.352, -0.115, 0.115, 0.352):
                bolt_head(p, h @ at(x, y, 0.173, 0, -90), 0.009)
        # Behind: two channels to keep the plate flat, and the block that the arm is bolted to.
        for y in (-0.25, 0.25):
            p.box("frame", h @ at(0, y, -0.012), (1.04, 0.075, 0.010), 0.002)
            for e in (-1, 1):
                p.box("frame", h @ at(0, y + e * 0.034, -0.037), (1.04, 0.007, 0.055), 0.002)
        p.box("frame", h @ at(0, 0, -0.016), (0.46, 0.42, 0.018), 0.003), p.box("frame", h @ at(0, 0, -0.115), (0.30, 0.26, 0.19), 0.012)
        for x in (-0.19, 0.19):
            for y in (-0.165, 0.165):
                bolt_head(p, h @ at(x, y, -0.025, 0, 90), 0.017)
        p.pipe("cable", [(1.72, 3.2, s * 0.14), (1.70, 3.55, s * 0.40), (1.62, 3.86, s * 0.82), (1.46, 3.98, s * 1.10)], 0.032, 0.14, 10)
    wear_rims(p, 0.008, 0.010)
    p = lean(p)
    f = Piece("HeartFace")
    for s in (-1, 1):  # their faces, lit when they pull
        h = at(1.30, 3.86, s * 1.22, -90, 38)
        for k in range(2):
            w, t = 0.90 - 0.36 * k, 0.60 - 0.30 * k
            bezel(f, "beam", h @ at(0, 0, 0.150), (w, t, 0.10), (w - 0.07, t - 0.07, 0.07), 0.010, 0.003, n=5)
    return lean(f)


def melt():
    """The top of what is melted, humped up in the middle as the coil heaps it, and what runs in the bed. Both only seen when they are hot."""
    p = Piece("HeartMelt")
    p.lathe("beam", at(), [(0.72 * math.sin(k / 24 * math.pi / 2), 0.26 * (1 - (k / 24) ** 2.2) - 0.05 * (k / 24) ** 12) for k in range(25)], 96)
    lean(p)
    p = Piece("HeartGlow")
    shell(p, "beam", up(0, 0.0, 0), (0.36, 4.1, 0.04), 0.05, 0.01)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.02, grid=0.8, near=0.5)
    seat(), plate(), bed(), arm(), melt()
    export(sys.argv[sys.argv.index("--") + 1])
