"""The Harrow herself, as she is seen from the places she goes to.

blender --background --factory-startup --python tools/blender/harrow.py -- <out.glb>
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from droids import KEEP, lean  # noqa: E402
from mathutils import Vector  # noqa: E402
from parts import bar, bezel, loft, pierced, pod, rounded, shell, up  # noqa: E402
import shapes  # noqa: E402
from shapes import at, export, start  # noqa: E402

KEEP |= {"FarShip": 0.9}


class Piece(shapes.Piece):
    """So big and so far off that it is not cut fine, and its plates have the border they need already: done to every face, that takes an hour."""

    def _cut_fine(self):
        pass

    def _hem(self):
        pass


def plate(p, mat, where, wide, high, deep, cut=0.5, roll=0.10):
    """One plate of hull: its corners cut and its front rim rolled, straight into the mesh. There are thousands, and any slower way takes all day."""
    slot, rows = p._slot(mat), []
    for z, k in ((0.0, 0.0), (deep - roll, 0.0), (deep, roll), (deep, roll + 0.25)):
        w, h, c = wide / 2 - k, high / 2 - k, min(cut, wide * 0.3, high * 0.3)
        rows.append([p.bm.verts.new(where @ Vector((x, y, z))) for x, y in ((w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c))])
    faces = [p.bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k])) for a, b in zip(rows, rows[1:]) for k in range(8)] + [p.bm.faces.new(rows[-1])]
    for f in faces:
        f.material_index = slot


def mass(p, r, mat, x, y, z, w, h, d, corner, size):
    """A great plain body with plates over it, and some of them gone. It stands on y."""
    loft(p, "shadow", up(x, y, z), [(w, d, corner, 0.0), (w, d, corner, h)], n=3)
    top = size * 1.3
    for a, wide, off, ax in ((0, w, d / 2, 0), (90, d, w / 2, 1), (180, w, d / 2, 0), (270, d, w / 2, 1)):
        rows, wide = max(1, round(h / size)), wide - corner * 0.8
        for j in range(rows):
            n = max(1, round(wide / size * r.uniform(0.6, 1.15)))
            for i in range(n):
                if r.random() > 0.035:
                    m = at(x, y, z, a) @ at((i + 0.5) * wide / n - wide / 2, (j + 0.5) * h / rows, off - 0.1)
                    plate(p, "liner_dark" if r.random() < 0.10 else mat, m, wide / n - 0.13, h / rows - 0.13, 0.5 + r.uniform(0, 0.16))
    nx, nz = max(1, round(w / top)), max(1, round(d / top))
    for i in range(nx):
        for j in range(nz):
            if r.random() > 0.04:
                plate(p, mat, up(x + (i + 0.5) * w / nx - w / 2, y + h - 0.1, z + (j + 0.5) * d / nz - d / 2), w / nx - 0.15, d / nz - 0.15, 0.5 + r.uniform(0, 0.2))


def far_ship():
    """The Harrow, from a few hundred metres off and more: nine hundred metres of her, drawn along z, her middle at 0 and her engines at +z. The side
    with the deck on it, +x, is the one that is seen from near."""
    p, r = Piece("FarShip"), random.Random(2)
    parts = ((-450, -380, 34, 30), (-380, -150, 66, 52), (-150, 120, 84, 64), (120, 330, 70, 56), (330, 420, 46, 40))
    for z0, z1, w, h in parts:
        mid, long = (z0 + z1) / 2, z1 - z0
        mass(p, r, "hull", 0, -h / 2, mid, w, h, long - 3, 6.0, 13.0)
        # Her frames stand out of the plate every thirty metres, right round.
        many = max(2, round(long / 30))
        for k in range(many + 1):
            z = z0 + 2.5 + k * (long - 5) / many
            for s in (-1, 1):
                bar(p, "frame", at(s * (w / 2 + 0.6), 0, z), (1.6, h - 7, 2.4), 0.5)
                bar(p, "frame", at(0, s * (h / 2 + 0.6), z), (w - 7, 1.6, 2.4), 0.5)
                for v in (-1, 1):  # round the corner
                    bar(p, "frame", at(s * (w / 2 - 1.5), v * (h / 2 - 1.5), z, 0, 0, -45 * s * v), (7.4, 1.6, 2.4), 0.5)
        # What stands on her back, seated in it, each a house of its own size; and something thinner on some of them.
        z = z0 + 14
        while z < z1 - 14:
            wide, tall, deep = r.uniform(14, w * 0.6), r.uniform(4, 11), r.uniform(12, 24)
            x = r.uniform(-0.15, 0.15) * w
            mass(p, r, "hull", x, h / 2 - 1.0, z, wide, tall + 1.0, deep, 1.6, 6.0)
            if r.random() < 0.6:
                p.pipe("iron", [(x + wide * 0.3, h / 2 + tall - 0.5, z), (x + wide * 0.3, h / 2 + tall + r.uniform(5, 13), z)], 0.35, None, 8)
            else:
                pod(p, "iron", up(x, h / 2 + tall - 0.1, z), (wide * 0.5, deep * 0.5, 1.6), 0.8, 0.4, 0.05, 5, 3)
            z += deep + r.uniform(9, 24)
        # Lines along her flanks, held at the frames.
        for s in (-1, 1):
            for y, wide in ((-h * 0.28, 1.1), (-h * 0.28 - 3.0, 0.6), (h * 0.33, 0.7)):
                p.pipe("steel", [(s * (w / 2 + 1.7), y, z0 + 4), (s * (w / 2 + 1.7), y, z1 - 4)], wide, None, 12)
    # The deck along her side, on brackets, with its rail and the few lamps that still burn on it.
    for k in range(9):
        z = -88 + 13.5 * k
        pierced(p, "sole", up(46.6, 9.4, z), rounded(9.0, 13.3, 0.3, 2), [], 0.9, 0.1)
        loft(p, "frame", at(42.0, 5.2, z, 90), [(1.0, 7.0, 0.2, 0.0), (1.0, 1.0, 0.2, 8.6, 0.0, 3.0)], n=3)
        for q in range(3):
            p.pipe("steel", [(50.8, 9.8, z - 4.5 + 4.5 * q), (50.8, 11.2, z - 4.5 + 4.5 * q)], 0.07, None, 6)
        p.box("lamp" if k % 3 == 0 else "iron", at(43.2, 14.0, z), (0.5, 0.35, 1.8), 0.05)
    p.pipe("steel", [(50.8, 11.2, -94), (50.8, 11.2, 27)], 0.07, None, 6)
    # The throat, that takes in what the lance cuts: three rings, each let into the last; and the lance over it.
    for out, wide in ((0.0, 8.6), (1.6, 7.4), (3.0, 6.4)):
        p.lathe("frame", at(42.6 + out, -4.0, -56, 90, 90), [(wide - 1.0, -1.0), (wide, -1.0), (wide + 0.3, 0.2), (wide, 1.0), (wide - 0.8, 1.0), (wide - 1.0, 0.4)], 48)
    p.lathe("shadow", at(42.6, -4.0, -56, 90, 90), [(0, 0.2), (7.8, 0.2), (7.8, -0.5), (0, -0.5)], 32)
    p.pipe("iron", [(42, 24, -56), (54, 24, -56)], 1.5, None, 20)
    # The garden's own windows, five tall ones, and lit, for there is a lamp on in there.
    for k in range(5):
        z = 14 + 10.5 * k
        bezel(p, "frame", at(42.9, 18.0, z, 90), (8.6, 15.0, 1.8), (6.8, 13.2, 1.4), 1.2, 0.2, n=5)
        shell(p, "window", at(42.85, 18.0, z, 90), (7.0, 13.4, 0.2), 1.4, 0.02)
    # Two that somebody left on, aft; and nothing else.
    for z in (171, 263):
        shell(p, "window", at(36.05, 9.0, z, 90), (2.2, 1.2, 0.2), 0.3, 0.02)
    # Tanks slung under her, and three great bells behind.
    for s in (-1, 1):
        for z in (150, 200, 250):
            p.lathe("ceramic", at(s * 20, -33.5, z, 0, 90), [(0, -21), (5.0, -20), (8.0, -16), (8.0, 16), (5.0, 20), (0, 21)], 32)
            for q in (-12, 12):
                p.lathe("frame", at(s * 20, -33.5, z + q, 0, 90), [(7.9, -0.9), (8.6, -0.9), (8.6, 0.9), (7.9, 0.9)], 32)
    for x, y, wide in ((-11, 6, 8.5), (11, 6, 8.5), (0, -11, 8.5)):
        p.lathe("iron", at(x, y, 418, 0, 90), [(3.2, 0), (3.0, 4), (4.6, 12), (6.6, 22), (wide, 32), (wide - 0.5, 32), (6.0, 22), (4.0, 12), (2.2, 4), (0, 3)], 40)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.2, grid=1000.0, near=4.0)
    far_ship()
    export(sys.argv[sys.argv.index("--") + 1])
