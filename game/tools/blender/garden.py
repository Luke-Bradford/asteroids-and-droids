"""What a bed can be made to grow, and the case the seed came in: a dwarf wheat bred for ships, greens, and beans.

blender --background --factory-startup --python tools/blender/garden.py -- <out.glb>
Each plant stands at 0 full grown. The game thins, turns and shrinks them, and colours them itself (mill/leaf.gdshader): "sprout" is leaf and
stem, "straw" is what is eaten of it.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402
from parts import FACE, bar, bezel, grab, latch, pod, screws, shell, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

MARKS = json.loads((Path(__file__).resolve().parents[2] / "assets/marks/garden.json").read_text(encoding="utf8"))  # drawn by tools/marks.py


def bent(line, wide, n):
    """The same line and widths with `n` steps for each, on a curve through all of them."""
    line, out, broad = [Vector(q) for q in line], [], []
    ends, w = [line[0] * 2 - line[1], *line, line[-1] * 2 - line[-2]], [wide[0], *wide, wide[-1]]
    for k in range(1, len(ends) - 2):
        for t in [j / n for j in range(n + (k == len(ends) - 3))]:
            a, b, c, d = (((-t + 2) * t - 1) * t / 2, ((3 * t - 5) * t * t + 2) / 2, ((-3 * t + 4) * t + 1) * t / 2, (t - 1) * t * t / 2)
            out.append(ends[k - 1] * a + ends[k] * b + ends[k + 1] * c + ends[k + 2] * d)
            broad.append(max(0.0005, w[k - 1] * a + w[k] * b + w[k + 1] * c + w[k + 2] * d))
    return out, broad


def blade(p, mat, line, wide, fold=0.25, up=None, fine=0):
    """A leaf along a line of points: so wide at each, folded along its rib. `fine`: so many steps between two points, and each half arched too, its
    edge turned over and a little uneven, for leaves one sees from near by."""
    if fine:
        line, wide = bent(line, wide, fine)
    slot, rows = p._slot(mat), []
    for k, q in enumerate(line):
        q = Vector(q)
        way = (Vector(line[min(k + 1, len(line) - 1)]) - Vector(line[max(k - 1, 0)])).normalized()
        side = way.cross(up or Vector((0, 1, 0)))
        side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
        top = side.cross(way).normalized()
        w = wide[k] * 0.5
        if fine:
            wave = 0.10 * math.sin(k * 2.3 + q.x * 90)
            rows.append([p.bm.verts.new(q + side * w * u + top * w * fold * h) for u, h in ((-0.94, 0.42 + wave), (-0.55, 0.72), (0, 0), (0.55, 0.72), (0.94, 0.42 - wave))])
            continue
        rows.append([p.bm.verts.new(q + side * -w + top * w * fold), p.bm.verts.new(q), p.bm.verts.new(q + side * w + top * w * fold)])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) - 1):
            f = p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            f.material_index, f.smooth = slot, True


def round_to(a, r, y):
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def wheat():
    """Knee high, as they bred it for ships, and most of it ear."""
    p, r = Piece("Wheat"), random.Random(5)
    for k in range(9):
        a, lean, high = r.uniform(0, math.tau), r.uniform(0.03, 0.12), r.uniform(0.38, 0.52)
        foot = round_to(a, r.uniform(0.005, 0.035), 0)
        stem = [foot + round_to(a, lean * u * u, high * u) for u in (0, 0.35, 0.7, 1.0)]
        p.pipe("sprout", stem, 0.0026, 0.02, 4)
        for u in (0.12, 0.34, 0.58):
            b, long = r.uniform(0, math.tau), r.uniform(0.15, 0.25)
            q = foot + round_to(a, lean * u * u, high * u)
            blade(p, "sprout", [q + round_to(b, long * s, long * (1.15 * s - 1.35 * s * s)) for s in (0, 0.25, 0.5, 0.78, 1.0)], (0.006, 0.013, 0.012, 0.008, 0.001))
        top, way = stem[-1], (stem[-1] - stem[-2]).normalized()
        for j in range(7):  # grains, two and two, up the ear
            c = top + way * (0.008 + j * 0.0095)
            for s in (-1, 1):
                b = a + (j % 2) * math.pi * 0.5
                out = Vector((math.cos(b), 0, math.sin(b))) * s
                tip = c + out * 0.007 + way * 0.012
                p.lathe("straw", at(*(c + out * 0.0045 + way * 0.004)), [(0, -0.008), (0.0046, -0.002), (0.0040, 0.004), (0, 0.010)], 4)
                blade(p, "straw", [tip, tip + (way + out * 0.35).normalized() * 0.045], (0.0014, 0.0004), 0)
    return p.done()


def greens():
    """A head of leaves a hand and a half across."""
    p, r = Piece("Greens"), random.Random(9)
    for k in range(17):
        a, u = k * 2.399963, k / 16
        long, rise = 0.20 - 0.11 * u, 0.25 + 1.15 * u
        line = []
        for s in (0, 0.2, 0.45, 0.7, 0.88, 1.0):
            line.append(round_to(a + 0.12 * math.sin(s * 9 + k), long * (s - 0.22 * u * s * s), 0.012 + long * (rise * s - 0.62 * s * s * (1.0 - 0.55 * u)) + 0.006 * math.sin(s * 15 + k * 2)))
        big = 0.115 - 0.05 * u + r.uniform(-0.01, 0.01)
        blade(p, "sprout", line, [big * v for v in (0.16, 0.42, 0.85, 1.0, 0.72, 0.10)], 0.42, fine=2)
    return p.done()


def beans():
    """Bushes tied to a stake, with pods under the leaves."""
    p, r = Piece("Beans"), random.Random(3)
    p.lathe("bark", at(0, 0.30, 0), [(0, -0.30), (0.006, -0.30), (0.0055, 0.30), (0, 0.302)], 6)
    for k in range(3):
        a0 = k * 2.1
        line = [round_to(a0 + 3.0 * u, 0.018 + 0.03 * math.sin(u * 7 + k), 0.58 * u) for u in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        p.pipe("sprout", line, 0.0034, 0.03, 4)
        for j, q in enumerate(line[1:]):
            for _ in range(2 if j < 4 else 3):
                b, out, y = r.uniform(0, math.tau), r.uniform(0.07, 0.14), r.uniform(0.02, 0.07)
                end = q + round_to(b, out, y)
                p.pipe("sprout", [q, q.lerp(end, 0.5) + Vector((0, 0.018, 0)), end], 0.0016, 0.03, 3)
                for t in (-1.15, 0, 1.15):  # three leaves to a stalk
                    long = r.uniform(0.060, 0.085)
                    blade(p, "sprout", [end + round_to(b + t, long * s, -long * 0.75 * s * s) for s in (0, 0.3, 0.65, 1.0)], [long * v for v in (0.12, 0.72, 0.58, 0.02)], 0.30, fine=2)
            if j < 4:
                b = r.uniform(0, math.tau)
                h = q + round_to(b, 0.03, 0)
                blade(p, "straw", [h + round_to(b, 0.012 * s, -0.10 * s) for s in (0, 0.2, 0.5, 0.8, 1.0)], (0.003, 0.010, 0.011, 0.010, 0.002), 0.5, Vector((math.cos(b), 0, math.sin(b))))
    return p.done()


def case():
    """Two thick halves with a seal between, and room inside for a few kilograms of the driest seed there is. Its lid looks along z."""
    p = Piece("SeedCase")
    for s, deep, mat in ((-1, 0.105, "ceramic"), (1, 0.085, "ceramic")):
        shell(p, mat, at(0, 0, s * (0.006 + deep / 2)), (0.50, 0.34, deep), 0.055, 0.022)
        for x in (-0.192, 0.192):  # ribs pressed in it, for stacking
            pod(p, mat, at(x, 0, s * (0.006 + deep), 0 if s > 0 else 180), (0.040, 0.23, 0.008), 0.018, 0.006)
    shell(p, "rubber", at(0, 0, 0), (0.488, 0.328, 0.016), 0.05, 0.004)
    for x in (-0.15, 0.15):
        bar(p, "steel", at(x, 0.166, 0.004), (0.052, 0.014, 0.060), 0.006)
        bar(p, "accent", at(x, 0.175, 0.012), (0.036, 0.010, 0.040), 0.004)
    p.pipe("rubber", [(-0.075, 0.168, -0.03), (-0.070, 0.205, -0.03), (0.070, 0.205, -0.03), (0.075, 0.168, -0.03)], 0.010, 0.022, 10)
    for x in (-0.075, 0.075):
        bar(p, "steel", at(x, 0.166, -0.03), (0.034, 0.018, 0.034), 0.006)
    for x in (-0.18, 0.18):  # hinges, below
        p.lathe("steel", at(x, -0.170, 0.0, 0, 0, 90), [(0, -0.03), (0.010, -0.03), (0.010, 0.03), (0, 0.03)], 12)
    wear_rims(p, 0.006, 0.002)
    label(p, "seed", 0.215, 0.0925)
    return p.done()


def label(p, name, high, z):
    """What is written on it, out of the garden's own sheet, facing along z."""
    u0, v0, u1, v1, shape = MARKS[name]
    uv, w, h = p.bm.loops.layers.uv.verify(), high * shape / 2, high / 2
    f = p.bm.faces.new([p.bm.verts.new(Vector(q)) for q in ((-w, -h, z), (w, -h, z), (w, h, z), (-w, h, z))])
    f.material_index, f.smooth = p._slot("mark"), False
    p.inward.append((f, Vector((0, 0, z + 1))))  # one face alone has no outside to be guessed at
    for l, c in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        l[uv].uv = c


def rack():
    """A plate on the wall with a foot to it, whose lip the case stands behind, and two springs that lie on the case and keep it there: one pulls and
    it comes. The case stands 0.12 out from the plate."""
    p = Piece("SeedRack")
    shell(p, "frame", at(0, 0, 0.010), (0.60, 0.44, 0.020), 0.05, 0.006)
    screws(p, at(0, 0, 0.020), [(-0.26, 0.18), (0.26, 0.18), (-0.26, -0.18), (0.26, -0.18)], 0.011)
    bar(p, "steel", at(0, -0.196, 0.120), (0.46, 0.016, 0.210), 0.008)
    bar(p, "steel", at(0, -0.180, 0.220), (0.46, 0.040, 0.012), 0.005)
    for x in (-0.205, 0.205):
        bar(p, "steel", at(x, 0.192, 0.025), (0.040, 0.046, 0.012), 0.004)
        bar(p, "steel", at(x, 0.177, 0.052), (0.034, 0.006, 0.060), 0.002)
    wear_rims(p, 0.006, 0.002)
    return p.done()


if __name__ == "__main__":
    start(0.006, 0.10, 0.2)
    for make in (wheat, greens, beans, case, rack):
        make()
    export(sys.argv[sys.argv.index("--") + 1], marks=True)
