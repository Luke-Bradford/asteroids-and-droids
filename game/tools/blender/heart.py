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
from parts import FACE, bar, bolt_head, grab, loft, pierced, pod, rounded, shell, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

KEEP |= {"HeartSeat": 0.8, "HeartPlate": 0.8, "HeartBed": 0.8, "HeartArm": 0.8, "HeartMelt": 1.0, "HeartGlow": 1.0}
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
    # What does the lifting: two flat heads on arms, the same as in the ship's throat. Both by the rail, so the side people come from is open.
    for z in (-0.5, 0.5):
        loft(p, "frame", up(1.62, 0.0, z), [(0.36, 0.62, 0.10, 0.0), (0.30, 0.54, 0.10, 0.12), (0.22, 0.34, 0.08, 0.60), (0.22, 0.30, 0.08, 1.05)], n=5)
        shell(p, "ceramic", at(1.49, 1.12, z, -90, 18), (0.86, 0.44, 0.16), 0.12, 0.04)
        shell(p, "coil", at(1.41, 1.10, z, -90, 18), (0.68, 0.28, 0.06), 0.09, 0.02)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def bed():
    """A long trough of water-cooled copper on two sledges, lined up under the lip of the pot. What sets in it is a length of steel. It is
    shallow: what lies in it has to come out over the side by hand."""
    p = Piece("HeartBed")
    long = 4.5
    for s in (-1, 1):  # its two sides and what they stand on
        shell(p, "copper", at(s * 0.30, 0.39, 0, s * 90), (long, 0.22, 0.10), 0.05, 0.02)
        shell(p, "frame", at(s * 0.42, 0.345, 0, s * 90), (long + 0.10, 0.32, 0.14), 0.09, 0.03)
        shell(p, "copper", at(0, 0.39, s * long / 2, 0 if s > 0 else 180), (0.62, 0.22, 0.10), 0.05, 0.02)
        p.pipe("pipe", [(s * 0.56, 0.30, -long / 2 + 0.1), (s * 0.56, 0.30, long / 2 - 0.1)], 0.045, None, 12)
    shell(p, "copper", up(0, 0.47, 0), (0.60, long, 0.16), 0.05, 0.02)
    for z in (-1.75, -0.6, 0.6, 1.75):
        loft(p, "frame", up(0, 0.0, z), [(1.34, 0.40, 0.08, 0.0), (1.26, 0.34, 0.08, 0.10), (1.00, 0.22, 0.06, 0.22), (1.06, 0.26, 0.06, 0.32)], n=4)
        for s in (-1, 1):
            loft(p, "steel", up(s * 0.53, 0.14, z), [(0.10, 0.20, 0.03, 0.0), (0.08, 0.16, 0.03, 0.34)], n=3)
    for s in (-1, 1):  # to lean on while it is pulled out, and gauges nobody has read
        grab(p, at(s * 0.50, 0.42, 1.2, s * 90), 0.34, 0.05, 0.012, "bronze")
        grab(p, at(s * 0.50, 0.42, -1.2, s * 90), 0.34, 0.05, 0.012, "bronze")
    # The spout: from the lip of the pot to over the near end. It stops short of where a length lies, or the length is thrown up on it.
    loft(p, "ceramic", at(0, 1.10, -2.66, 0, 30), [(0.44, 0.30, 0.10, 0.0), (0.38, 0.25, 0.09, 0.3), (0.28, 0.18, 0.07, 0.60)], n=5)
    loft(p, "frame", up(0, 0.0, -2.46), [(0.60, 0.34, 0.08, 0.0), (0.40, 0.24, 0.07, 0.14), (0.30, 0.18, 0.06, 0.80)], n=4)
    wear_rims(p, 0.008, 0.010)
    return lean(p)


def melt():
    """The top of what is melted, humped up in the middle as the coil heaps it, and what runs in the bed. Both only seen when they are hot."""
    p = Piece("HeartMelt")
    p.lathe("beam", at(), [(0.0, 0.26), (0.18, 0.25), (0.36, 0.20), (0.54, 0.11), (0.68, 0.0)], 40)
    lean(p)
    p = Piece("HeartGlow")
    shell(p, "beam", up(0, 0.0, 0), (0.40, 4.1, 0.04), 0.05, 0.01)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.02, grid=0.8, near=0.5)
    seat(), plate(), bed(), melt()
    export(sys.argv[sys.argv.index("--") + 1])
