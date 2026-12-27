"""What is aboard the Parasol. So far, a sheet of foil on its frame.

A sheet is 1.1 by 0.9 m and faces +z. Both of its sides are bright.

blender -b -P tools/blender/parasol.py -- assets/models/parasol/parasol.glb
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import shapes  # noqa: E402,F401
from parts import bar, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402


def film(p, w, h, seed):
    """Foil drawn tight between corners: it hangs in a little along each side, and keeps the creases it was folded on."""
    r = random.Random(seed)
    n, m = 44, 36
    slot = p._slot("mirror")
    lean = [[r.uniform(-1, 1) for _ in range(4)] for _ in range(4)]
    grid = []
    for j in range(m + 1):
        row = []
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / m * 2 - 1
            x = u * w / 2 * (1 - 0.035 * (1 - v * v))
            y = v * h / 2 * (1 - 0.045 * (1 - u * u))
            z = 0.0
            for k in (-0.5, 0.0, 0.5):  # its folds
                z += 0.0035 * max(0.0, 1 - abs(u - k) / 0.05) * (1 if k else -1)
            for k in (-0.33, 0.33):
                z += 0.0030 * max(0.0, 1 - abs(v - k) / 0.06) * (1 if k > 0 else -1)
            a, b = min(3, int((u + 1) * 2)), min(3, int((v + 1) * 1.5))
            fu, fv = (u + 1) * 2 % 1, (v + 1) * 1.5 % 1
            z += 0.0050 * lean[a][b] * math.sin(math.pi * fu) * math.sin(math.pi * fv)
            row.append(p.bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(m):
        for i in range(n):
            f = p.bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.material_index, f.smooth = slot, True


def foil():
    p = Piece("Foil")
    w, h, z = 0.555, 0.455, -0.014
    p.pipe("steel", [(-w, -h, z), (w, -h, z), (w, h, z), (-w, h, z), (-w, -h, z)], 0.0085, 0.05, 12)
    p.pipe("steel", [(-w, 0, z), (-0.2, 0, z - 0.034), (0.2, 0, z - 0.034), (w, 0, z)], 0.0075, 0.06, 10)
    for s in (-1, 1):  # two grips on the bar behind, and a clip at each corner
        p.pipe("rubber", [(s * 0.10, 0, z - 0.034), (s * 0.22, 0, z - 0.034)], 0.0145, None, 14)
        for t in (-1, 1):
            bar(p, "accent", at(s * (w - 0.012), t * (h - 0.012), -0.006, 0, 0, s * t * 45), (0.050, 0.016, 0.022), 0.004)
    film(p, 1.08, 0.88, 5)
    wear_rims(p, 0.006, 0.002)
    return p.done()


if __name__ == "__main__":
    start(0.006, 0.10, 0.2)
    foil()
    export(sys.argv[sys.argv.index("--") + 1])
