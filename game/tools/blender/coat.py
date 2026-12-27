"""What a droid wears far from the sun: film with a skin of metal, quilted on cloth, folded up and strapped for whoever needs it.

blender --background --factory-startup --python tools/blender/coat.py -- <out.glb>
It lies on its back with its middle at 0. The game lays the shine of it on by itself (mill/foil.gdshader); so does the coat, once worn.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from droids import KEEP, lean  # noqa: E402
from parts import bar, shell, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

KEEP |= {"PartCoat": 0.95}


def coat():
    p, r = Piece("PartCoat"), random.Random(12)
    y = -0.060
    for k in range(6):  # folds of it, no two alike, the edges of each showing
        t = 0.018 + 0.006 * r.random()
        shell(p, "foil", up(r.uniform(-0.008, 0.008), y + t / 2, r.uniform(-0.006, 0.006), r.uniform(-2.5, 2.5)), (0.40 + r.uniform(-0.02, 0.01), 0.27 + r.uniform(-0.015, 0.01), t), 0.035, t * 0.46)
        y += t * 0.94
    top = y
    # The collar, rolled, and what it is drawn shut by.
    p.lathe("foil", at(0, top + 0.012, -0.095, 0, 0, 90), [(0, -0.15), (0.020, -0.15), (0.027, -0.14), (0.029, 0), (0.027, 0.14), (0.020, 0.15), (0, 0.15)], 22)
    for x in (-0.11, 0.11):
        pts = [(x, -0.066, -0.142), (x, top + 0.004, -0.142), (x, top + 0.046, -0.095), (x, top + 0.004, -0.045), (x, top + 0.004, 0.142), (x, -0.066, 0.142), (x, -0.066, -0.142)]
        p.pipe("cloth", pts, 0.0065, 0.016, 8)
        bar(p, "steel", at(x, top + 0.006, 0.050), (0.034, 0.012, 0.030), 0.005)
        bar(p, "shell_dark", at(x, top + 0.013, 0.050), (0.018, 0.008, 0.044), 0.003)
    for s in (-1, 1):  # two cuffs, tucked in at the end
        p.lathe("rubber", at(0.196, -0.020 + 0.004 * s, s * 0.060, 0, 0, 90), [(0.026, -0.016), (0.034, -0.012), (0.034, 0.012), (0.026, 0.016), (0.020, 0.012), (0.020, -0.012)], 24)
    wear_rims(p, 0.003, 0.001)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.006, grid=0.05, near=0.10)
    coat()
    export(sys.argv[sys.argv.index("--") + 1])
