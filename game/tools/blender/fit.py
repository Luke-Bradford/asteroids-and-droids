"""Fitting out: what a real ship has on the inside of her hull, drawn once and used with care.

House rule for the new look. Nothing is a panel for the sake of a panel. A wall is what holds the air in: a milled plate, frames
standing in off it, and hung on those whatever the people in that room needed, each with a reason, its own cable and its own name on it.
Where nothing was needed the plate is bare or has a quilt tied over it to keep the warm in.

Every wall is drawn along x, y up, facing +z. z = 0 is the inner face of the frames; the plate is DEEP behind it.
Nothing here cuts its faces fine or measures itself, as shapes.Piece does: bake.py gives these pieces a skin of their own instead.
"""
import math
import random
import sys
from bisect import bisect
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import shapes  # noqa: E402
from parts import FACE, bezel, curve, loft, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at  # noqa: E402

DEEP = 0.36


class Raw(shapes.Piece):
    """A piece that will be given a skin by bake.py, so nothing is done to it here but to weigh its normals. Two lots of UVs: where a mark
    lies on the sheet of marks, and where a face lies on its own page. Most faces are laid on the page by pages.py; those of a `laid` one
    (hull plate, cloth) are laid flat here, in metres, because whoever draws a thing knows best how it unrolls."""

    def __init__(self, name):
        super().__init__(name)
        self.marked, self.page = self.bm.loops.layers.uv.new("mark"), self.bm.loops.layers.uv.new("page")
        self.laid = self.bm.faces.layers.int.new("laid")

    def lay(self, f, flat):
        f[self.laid] = 1
        for l, q in zip(f.loops, flat):
            l[self.page].uv = q

    def tube(self, mat, a, b, r, sides=12):
        """Open at both ends, so nobody can tell from its faces alone which side of it is out: that is said here."""
        n = len(self.bm.faces)
        super().tube(mat, a, b, r, sides)
        a, way = Vector(a), (Vector(b) - Vector(a)).normalized()
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n:]:
            c = f.calc_center_median()
            self.inward.append((f, c * 2 - (a + way * (c - a).dot(way))))

    def _cut_fine(self):
        pass

    def _hem(self):
        pass

    def _measure(self):
        paint, part, seen = self.bm.verts.layers.float_color.new("Color"), 0, set()
        for v in self.bm.verts:
            if v in seen:
                continue
            part += 1
            todo = [v]
            seen.add(v)
            while todo:
                q = todo.pop()
                q[paint] = (1.0, 0.0, (part * 0.618034) % 1.0, 1.0)
                for e in q.link_edges:
                    o = e.other_vert(q)
                    if o not in seen:
                        seen.add(o)
                        todo.append(o)


# --- what the ship is made of ----------------------------------------------------------------

LONGS = 0.62  # how far apart the long stiffeners lie, all the way up her side


def laid(p, mat, line, n1, n2, w, q):
    """One run of weld in the corner between two plates that face n1 and n2, through the points of `line`: it swells where the hand slowed, and
    stands off now to one plate and now to the other."""
    n1, n2, rows = Vector(n1), Vector(n2), []
    for c in line:
        f, g = w * q.uniform(0.72, 1.25), w * q.uniform(0.72, 1.25)
        rows.append([c - (n1 + n2) * 0.002, c + n2 * f - n1 * 0.001, c + (n1 * g + n2 * f) * 0.60, c + n1 * g - n2 * 0.001])
    skin(p, mat, rows)


def fillet(p, a, b, n1, n2, w=0.011, mat="frame", step=0.0, seed=1):
    """A weld along the corner from a to b between two plates that face n1 and n2. With `step` it is as uneven as a hand is."""
    a, b, n1, n2 = Vector(a), Vector(b), Vector(n1), Vector(n2)
    n, q = max(1, round((b - a).length / step)) if step else 1, random.Random(seed)
    rows = []
    for k in range(n + 1):
        c, f = a.lerp(b, k / n), w * (q.uniform(0.78, 1.24) if step else 1)
        rows.append([c - (n1 + n2) * 0.002, c + n2 * f, c + (n1 + n2) * f * 0.62, c + n1 * f])
    skin(p, mat, rows)


def plating(p, where, x0, x1, y0, y1, mat="primer", z=-DEEP, longs=True, seams=(2.72, 5.82), fine=1.0, near=None):
    """The inside of her hull: plate, welded, and pulled in a little between its stiffeners as all welded plate is; and the stiffeners that
    run fore and aft, each a flat with a bulb along its edge. Heights are the wall's own, so that they go on from one bay to the next.
    `fine`: 3 cuts it a third as fine, for what is only seen from far off. `near`: from which height to which somebody may stand before it: there
    the welds are drawn that hold the stiffeners to it, and it to the frames at either end."""
    if x1 - x0 < 0.1 or y1 - y0 < 0.1:
        return
    slot = p._slot(mat)
    nu, nv = max(2, round((x1 - x0) / 0.2 / fine)), max(2, round((y1 - y0) / 0.155 / fine))
    push = where.translation * 1.7

    def bow(x, y):
        along, up_ = (x - x0) / (x1 - x0), (y / LONGS) % 1.0
        return -0.007 * abs(math.sin(math.pi * along)) ** 0.7 * math.sin(math.pi * up_) + 0.004 * noise.noise(Vector((x * 0.9, y * 0.9, 0)) + push)

    rows = [[((x0 + (x1 - x0) * i / nu), (y0 + (y1 - y0) * j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    vs = [[p.bm.verts.new(where @ Vector((x, y, z + bow(x, y)))) for x, y in row] for row in rows]
    for j in range(nv):
        for i in range(nu):
            q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            f = p.bm.faces.new([vs[a][b] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [rows[a][b] for a, b in q])
            p.inward += [(f, where @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 50)))]
    flat = [(0.0, 0.0), (0.0, 0.006), (0.088, 0.006), (0.098, 0.017), (0.110, 0.019), (0.118, 0.011), (0.118, -0.002), (0.110, -0.006), (0.0, -0.006)]
    if longs:
        for k in range(math.ceil((y0 + 0.08) / LONGS), math.floor((y1 - 0.08) / LONGS) + 1):
            skin(p, mat, [[where @ Vector((x, k * LONGS + b, z + a)) for a, b in flat] for x in (x0, x1)])
    if near:
        lo, hi, q, turn = max(near[0], y0), min(near[1], y1), random.Random(round(where.translation.x * 7 + where.translation.z * 13 + x0 * 11 + y0 * 3)), where.to_3x3()
        out, right, over = turn @ Vector((0, 0, 1)), turn @ Vector((1, 0, 0)), turn @ Vector((0, 1, 0))
        n = max(2, round((x1 - x0) / 0.055))
        for k in range(math.ceil((lo + 0.02) / LONGS), math.floor((hi - 0.02) / LONGS) + 1) if longs else ():
            for s in (-1, 1):
                laid(p, mat, [where @ Vector((x, k * LONGS + s * 0.006, z + bow(x, k * LONGS + s * 0.006))) for x in (x0 + (x1 - x0) * i / n for i in range(n + 1))], out, over * s, 0.0085, q)
        n = max(2, round((hi - lo) / 0.055))
        for x, s in ((x0, 1), (x1, -1)) if hi - lo > 0.1 else ():
            laid(p, mat, [where @ Vector((x, y, z + bow(x, y))) for y in (lo + (hi - lo) * i / n for i in range(n + 1))], out, right * s, 0.0105, q)
    for y in seams:  # where one strake was welded to the next
        if y0 + 0.05 < y < y1 - 0.05:
            n = max(2, round((x1 - x0) / 0.05 / fine))
            q = random.Random(round(y * 100) + round(where.translation.x * 7 + where.translation.z * 13))
            lines = []
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                w, up_ = 0.0095 + q.uniform(-0.0018, 0.0018), y + q.uniform(-0.0012, 0.0012)
                lines.append([where @ Vector((x, up_ + b * w, z + bow(x, up_) + a)) for a, b in ((-0.003, -1.2), (0.0045, -0.6), (0.0062, 0.0), (0.0045, 0.6), (-0.003, 1.2))])
            skin(p, mat, lines)


def frame(p, where, x, high, mat="frame", wide=0.20, holes=True, foot=True):
    """One of her frames: a web standing in off the plate with holes cut in it to save weight, a flange along its inner edge, and a knee
    bolted down at the floor and up at the beam."""
    w = where @ at(x, 0, 0)
    n = int((high - 1.5) / 0.62)
    cut = [[(-DEEP / 2 - 0.01 + a, 0.98 + k * 0.62 + b) for a, b in rounded(0.15, 0.30, 0.074, 4)] for k in range(n)] if holes else []
    pierced(p, mat, w @ at(yaw=-90), [(-DEEP, 0), (0, 0), (0, high), (-DEEP, high)], cut, 0.026, 0.004)
    loft(p, mat, w @ up(0, 0, -0.012), [(wide, 0.024, 0.006, 0.0), (wide, 0.024, 0.006, high)], n=2)
    if foot:
        for y, s in ((0.0, 1), (high, -1)):
            for side in (-1, 1):
                pierced(p, mat, w @ at(side * 0.013, y, -0.17), [(0, 0), (side * 0.30, 0), (side * 0.30, s * 0.05), (side * 0.05, s * 0.34), (0, s * 0.34)], [], 0.018, 0.004)
            p.box(mat, w @ at(0, y + s * 0.012, -0.17), (wide + 0.10, 0.024, 0.40), 0.005)
            for a in (-1, 1):
                for b in (-0.06, -0.28):
                    nut(p, w @ at(a * (wide / 2 + 0.018), y + s * 0.024, b, 0, 0 if s > 0 else 180), 0.013)


def nut(p, where, r=0.012, mat="steel"):
    """A nut on its washer with the end of its stud showing, standing along y. Small and cheap."""
    p.lathe(mat, where, [(r * 1.9, 0), (r * 1.9, r * 0.28), (0, r * 0.28)], 10)
    p.lathe(mat, where, [(r * 1.12, r * 0.28), (r * 1.12, r * 1.15), (r * 0.95, r * 1.3), (r * 0.58, r * 1.3), (r * 0.58, r * 2.0), (0, r * 2.05)], 6)


def quilt(p, where, x, y, w, h, seed, tie=0.36, fat=0.046, fallen=None, sag=0.035, mat=None, z=-0.11, fine=1.0, deep=DEEP, lining="quilt_back", slack=1.0, tape="binding"):
    """A blanket tied over the plate: cloth in front, foil behind, wadding between, bound round its edge, sewn through where it is tied down, slack
    between the ties. They were not all made in one year: which cloth it is goes by `seed`. `fallen`: which corner has come off its ties ("tl", "tr", "bl", "br") and how
    much of the blanket went with it, in metres. `fine`: as for `plating`. `deep`: how far behind the wall's 0 its plate is. `lining`:
    its other side, seen where it has fallen. `slack`: how much more cloth there is than plate, for one so big that its creases are seen from far off.
    `tape`: what its seams are sewn over with; None, and they are only sewn: dark lines over a pale blanket read as the joints of tiles."""
    q = random.Random(seed)
    mat = mat or random.Random(seed * 7 + 1).choice(("quilt", "quilt", "quilt", "quilt_grey", "quilt_grey", "quilt_old"))
    tx, ty = max(1, round(w / tie)), max(1, round(h / tie))
    fu, fv = max(4, round(w / tx / 0.05 / fine)), max(4, round(h / ty / 0.05 / fine))
    # Whoever tied it down went by eye: no two rows are as far apart as the next two.
    ku, kv = ([0.0, *(i / n + q.uniform(-0.17, 0.17) / n for i in range(1, n)), 1.0] for n in (tx, ty))

    def row(knots, u):
        k = max(0, min(len(knots) - 2, bisect(knots, u) - 1))
        return k + (u - knots[k]) / (knots[k + 1] - knots[k])

    push = Vector((seed * 3.1, seed * 1.7, 0.3))

    def stays(f):  # which way it faces is known here; guessed from outside, a corner folded over turns the whole blanket about
        f.normal_update()
        p.inward.append((f, f.calc_center_median() + f.normal))

    def spot(u, v, out=0.0):
        a, b = abs(math.sin(math.pi * row(ku, u))), abs(math.sin(math.pi * row(kv, v)))
        rim = min(1.0, min(u, 1 - u) * w / 0.07, min(v, 1 - v) * h / 0.07)
        puff = (a * b) ** 0.62 * 0.80 + 0.20 * min(a, b) ** 0.7  # round all the way over: a flat top with a crease about it reads as a tile
        wrinkle = noise.noise(Vector((u * w * 6, v * h * 6, 0)) + push) * 0.010 + noise.noise(Vector((u * w * 14, v * h * 14, 3)) + push) * 0.004
        c = Vector(((u - 0.5) * w, (v - 0.5) * h, fat * puff * rim ** 0.5 + wrinkle * puff + 0.006 + out))
        # Between ties the hem hangs in small bows.
        c.y -= (1 - rim) * sag * a if v > 0.5 else -(1 - rim) * sag * 0.4 * a
        c.x += (1 - rim) * 0.012 * b * (1 if u < 0.5 else -1)
        c.z += (noise.noise(Vector((u * w * 1.1, v * h * 1.1, 7)) + push) + 0.3) * 0.05 * rim * slack
        if slack > 1.0:
            c.z += (1 - abs(noise.noise(Vector((u * w * 1.9 + v * h * 0.8, v * h * 0.7, 11)) + push)) * 4) * 0.018 * slack * rim
        if fallen:
            corner, much = fallen
            sx, sy = (1 if "r" in corner else -1), (1 if "t" in corner else -1)
            lean = Vector((sx * 0.16, sy * 0.987, 0))  # a top corner drops over the front and hangs; a bottom one curls out
            far = (c - Vector((sx * w / 2, sy * h / 2, 0))).dot(lean) + much  # how far past the line it folds along
            if far > 0:
                round_ = 0.075 if sy > 0 else 0.30
                turn = min(far / round_, 2.95 if sy > 0 else 0.55)
                rest = max(0, far - turn * round_)
                lift = c.z
                c = c - lean * far + lean * (round_ * math.sin(turn) + rest * math.cos(turn)) + Vector((0, 0, round_ * (1 - math.cos(turn)) + rest * math.sin(turn)))
                c.z += lift * (math.cos(turn) - 1)
                if sy > 0:  # what hangs, hangs straight down, in folds
                    c.x += sx * rest * 0.10
                    c.z += (0.044 * math.sin(c.x * 11 + seed) + 0.026 * math.sin(c.x * 27 + seed * 2) + 0.010 * math.sin(c.x * 61 + rest * 9)) * min(1, rest * 2.5) + 0.02
                else:
                    c.z += noise.noise(Vector((u * 5, v * 5, 5)) + push) * 0.05 * min(1, far * 3)
        return where @ (Vector((x, y, z)) + c)

    def sheet(us, vs_, out, cloth, bound, turned=False):
        slot, edge = p._slot(cloth), p._slot("binding")
        rows = [[p.bm.verts.new(spot(u, v, out)) for u in us] for v in vs_]
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(len(us) - 1):
                ring = [(a[i], us[i], vs_[j]), (a[i + 1], us[i + 1], vs_[j]), (b[i + 1], us[i + 1], vs_[j + 1]), (b[i], us[i], vs_[j + 1])]
                ring = ring[::-1] if turned else ring
                f = p.bm.faces.new([r[0] for r in ring])
                rim = i in (0, len(us) - 2) or j in (0, len(vs_) - 2)
                f.material_index, f.smooth = edge if bound and rim else slot, True
                stays(f)
                p.lay(f, [((-1 if turned else 1) * r[1] * w, r[2] * h) for r in ring])
        return rows

    def cuts(knots, fine, long):  # as fine as the ties need, and a hand's breadth of binding round the edge
        k = 0.032 / long
        every = [a + (b - a) * i / fine for a, b in zip(knots, knots[1:]) for i in range(fine)][1:]
        return [0.0, k, *every, 1 - k, 1.0]

    us, vs_ = cuts(ku, fu, w), cuts(kv, fv, h)
    vs = sheet(us, vs_, 0.0, mat, True)
    # The seams it is sewn along, from tie to tie, a thumb's width of tape over each.
    slot, half = p._slot(tape or mat), 0.0045
    for knots, long, line in ((ku, w, vs_), (kv, h, us)):
        for c in knots[1:-1]:
            d = half / long
            ends = [[p.bm.verts.new(spot(c + s * d, q_, 0.0035) if line is vs_ else spot(q_, c - s * d, 0.0035)) for s in (-1, 1)] for q_ in line]
            for (a0, a1), (b0, b1) in zip(ends, ends[1:]):
                f = p.bm.faces.new((a0, a1, b1, b0))
                f.material_index, f.smooth = slot, True
                stays(f)
    if fallen:
        sheet(us, vs_, -0.012, lining, False, True)
        slot = p._slot("binding")
        for knots, long, line in ((ku, w, vs_), (kv, h, us)):
            for c in knots[1:-1]:
                d = 0.011 / long
                ends = [[p.bm.verts.new(spot(c + s * d, q_, -0.0150) if line is vs_ else spot(q_, c - s * d, -0.0150)) for s in (-1, 1)] for q_ in line]
                for (a0, a1), (b0, b1) in zip(ends, ends[1:]):
                    f = p.bm.faces.new((b0, b1, a1, a0))
                    f.material_index, f.smooth = slot, True
                    stays(f)
    # The hem, turned back to the plate, so that it has a thickness.
    line = vs[0] + [r[-1] for r in vs[1:]] + vs[-1][-2::-1] + [r[0] for r in vs[-2:0:-1]]
    into = getattr(where, "into", None) or (lambda co: co - (where.to_3x3() @ Vector((0, 0, 0.022))))
    back = [p.bm.verts.new(into(v.co)) for v in line]
    slot = p._slot("binding")
    for k in range(len(line)):
        n = (k + 1) % len(line)
        f = p.bm.faces.new((line[n], line[k], back[k], back[n]))
        f.material_index, f.smooth = slot, True
        stays(f)
    for i in range(tx + 1):
        for j in range(ty + 1):
            cx, cy = (ku[i] - 0.5) * (w - 0.05), (kv[j] - 0.5) * (h - 0.05)
            if fallen:
                sx, sy = (1 if "r" in fallen[0] else -1), (1 if "t" in fallen[0] else -1)
                if (cx * sx - w / 2) * 0.16 + (cy * sy - h / 2) * 0.987 + fallen[1] > -0.04:
                    stud = deep + 0.002 + max(z - 0.03, 0.02 - deep)
                    p.lathe("steel", where @ at(x + cx, y + cy, -deep - 0.002, 0, FACE), [(0.008, 0), (0.008, stud - 0.022), (0.021, stud - 0.022), (0.021, stud - 0.018), (0.008, stud - 0.018), (0.008, stud), (0, stud)], 8)  # the stud it came off, its washer still on
                    continue
            if i in (0, tx) or j in (0, ty) or q.random() < 0.9:
                p.lathe("steel", where @ at(x + cx, y + cy, z + 0.012, 0, FACE), [(0.019, 0), (0.019, 0.003), (0.007, 0.004), (0.007, 0.010), (0, 0.011)], 12)


# --- what was hung on it ---------------------------------------------------------------------

def tight(rounds, off, n=28):
    """The line a strap takes that is drawn tight round `rounds`, each (x, y, radius): straight from one to the next."""
    dots = sorted((x + (r + off) * math.cos(k * math.tau / 12), y + (r + off) * math.sin(k * math.tau / 12)) for x, y, r in rounds for k in range(12))

    def half(some):
        out = []
        for d in some:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (d[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (d[0] - out[-2][0]):
                out.pop()
            out.append(d)
        return out[:-1]
    hull = half(dots) + half(dots[::-1])
    longs = [math.dist(hull[k], hull[(k + 1) % len(hull)]) for k in range(len(hull))]
    out, k, gone = [], 0, 0.0
    for j in range(n):  # as many places on it, evenly, whatever its shape
        want = sum(longs) * j / n
        while gone + longs[k] < want:
            gone, k = gone + longs[k], k + 1
        t, a, b = (want - gone) / max(longs[k], 1e-9), hull[k], hull[(k + 1) % len(hull)]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def loom(p, points, n, seed, spread=0.05, sizes=(0.007, 0.018), mats=("cable", "cable", "cable", "cable_pale", "cable_red"), tie=0.34, sag=0.0, sides=8, step=0.12, wall=None):
    """Many cables that go the same way: no two as thick, none quite beside the next, tied together where somebody could reach.
    `wall`: how far back (z) that is which they run up; every tie then has a foot on it."""
    q = random.Random(seed)
    line = curve(points, step)
    run = []
    for k in range(n):
        r = q.uniform(*sizes) if q.random() < 0.8 else sizes[1] * 1.35
        a, d = k * 2.399963 + q.uniform(-0.3, 0.3), spread * math.sqrt((k + 0.5) / n)
        run.append((r, a, d, q.uniform(0, 9), q.choice(mats)))
    side = None
    frames, held = [], [[] for _ in line]
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if side is None else side
        side = (side - way * side.dot(way)).normalized()
        frames.append((c, side, way.cross(side), way))
    gone = 0.0
    for r, a, d, w, mat in run:
        rings = []
        for k, (c, s, o, way) in enumerate(frames):
            t = k * step
            loose = 1 + 0.35 * math.sin(t / tie * math.pi) ** 2
            b = a + 0.5 * math.sin(t * 0.7 + w)
            m = c + (s * math.cos(b) + o * math.sin(b)) * d * loose + Vector((0, -sag * math.sin(t / 0.9 * math.pi) ** 2 * (0.6 + 0.4 * math.sin(w)), 0))
            rings.append([m + (s * math.cos(h * math.tau / sides) + o * math.sin(h * math.tau / sides)) * r for h in range(sides)])
            held[k].append(((m - c).dot(s), (m - c).dot(o), r))
        skin(p, mat, rings)
    for k, (c, s, o, way) in enumerate(frames):
        gone += step
        if gone >= tie and k < len(frames) - 1:
            gone = 0.0
            line_ = tight(held[k], 0.0015)
            skin(p, "strap", [[c + (s * u + o * v) * f + way * w for u, v in line_] for f, w in ((1.0, -0.006), (1.08, -0.005), (1.08, 0.005), (1.0, 0.006))])
            if wall is not None and c.z - wall < 0.5:
                near = c.z + min((s * u + o * v).z for u, v in line_)
                p.box("steel", at(c.x, c.y, (near + wall) / 2), (0.034, 0.022, max(0.004, near - wall)), 0.002)
                p.box("steel", at(c.x, c.y, wall + 0.003), (0.034, 0.070, 0.005), 0.001)


def tray(p, a, b, wide, seed, n=9, arms=None, out=(0, 0, 1), mat="alu", droop=0.03, rest=0.014):
    """A ladder for cables to lie in, from a to b, on arms off the wall behind it; and the cables, that have settled between its rungs.
    They lie `rest` above its middle: more where the ladder is seen from below, or they cut into the rungs."""
    a, b, out = Vector(a), Vector(b), Vector(out)
    way, long = (b - a).normalized(), (b - a).length
    for s in (-1, 1):
        o = out * (wide / 2) * s
        pierced_rail(p, a + o, b + o, mat)
    k = int(long / 0.30)
    for i in range(k + 1):
        c = a + way * (0.05 + (long - 0.1) * i / k)
        p.box(mat, aim(c - out * wide / 2, c + out * wide / 2), (0.028, wide, 0.014), 0.003)
    for d in (arms or []):
        c = a + way * d
        p.box("steel", aim(c - out * (wide / 2 + 0.10) + Vector((0, -0.035, 0)), c + out * (wide / 2 + 0.03) + Vector((0, -0.035, 0))), (0.045, wide + 0.13, 0.03), 0.004)
        p.tube("steel", c - out * (wide / 2 + 0.08) + Vector((0, -0.24, 0)), c + out * wide * 0.3 + Vector((0, -0.045, 0)), 0.012, 8)
    q = random.Random(seed)
    for i in range(n):
        x, r = (i + 0.5) / n - 0.5, q.uniform(0.008, 0.021)
        m = q.choice(("cable", "cable", "cable", "cable_pale", "cable", "cable_red"))
        pts, w = [], q.uniform(0, 9)
        n_ = math.ceil(long / 0.15)
        for j in range(n_ + 1):  # from the one end to the very other, or there is a gap in every wire where two lengths meet
            t = j * long / n_
            pts.append(a + way * t + out * ((x + 0.05 * math.sin(t * 0.8 + w)) * (wide - 0.06)) + Vector((0, rest + r + (0.020 if q.random() < 0.02 else 0) - droop * 0.35 * abs(math.sin(t / 0.6 * math.pi + w)), 0)))
        side = way.cross(Vector((0, 1, 0)))
        skin(p, m, [[c + (side * math.cos(h * math.tau / 7) + Vector((0, 1, 0)) * math.sin(h * math.tau / 7)) * r for h in range(7)] for c in pts])


def pierced_rail(p, a, b, mat):
    """The side of a cable ladder: a thin strip on edge with its top turned over."""
    way = (b - a).normalized()
    p.box(mat, aim(a, b) , (0.012, (b - a).length, 0.012), 0.002)
    lift = Vector((0, 0.035, 0))
    side = way.cross(Vector((0, 1, 0)))
    skin(p, mat, [[c + side * x + Vector((0, y, 0)) for x, y in ((-0.003, 0), (0.003, 0), (0.003, 0.07), (-0.003, 0.07))] for c in (a, b)])
    p.box(mat, aim(a + lift * 2, b + lift * 2), (0.018, (b - a).length, 0.008), 0.002)


def gauge(p, where, says=0.6, high=0.21):
    """How much of something there is, told by how far up a slot a light stands: a dark frame, a sunk glass, marks beside it for full, half and
    none. Facing +z of `where`. Nothing, and it is dead."""
    bezel(p, "cast_dark", where @ at(0, 0, 0.004), (0.046, high, 0.010), (0.018, high - 0.030, 0.006), 0.008, 0.002, n=3)
    p.box("screen_dead", where @ at(0, 0, 0.002), (0.020, high - 0.028, 0.003), 0)
    if says:
        p.box("lamp_green", where @ at(0, (says - 0.5) * (high - 0.045), 0.0045), (0.015, 0.010, 0.003), 0.001)
    for k in range(5):
        p.box("shadow", where @ at(-0.032, (k / 4 - 0.5) * (high - 0.045), 0.0006), (0.012 if k % 2 else 0.020, 0.0022, 0.0008), 0)


def turner(p, where, turned=0.0):
    """The one thing on a cupboard a hand is meant for: a red grip on its yellow plate."""
    shell(p, "tag_yellow", where @ at(0, 0, 0.0015), (0.115, 0.115, 0.003), 0.008, 0.001)
    p.lathe("cast_dark", where @ at(pitch=FACE), [(0.040, 0.003), (0.040, 0.016), (0.034, 0.020), (0, 0.020)], 24)
    loft(p, "tag_red", where @ at(0, 0, 0.020, 0, 0, turned), [(0.026, 0.092, 0.010, 0.0), (0.024, 0.090, 0.010, 0.020), (0.016, 0.080, 0.007, 0.026)], n=3)


def cabinet(p, where, w, h, d, seed, mat="skin_pale", vent=True, lamp=None, leaf=1, ajar=0.0, meters=0, name=""):
    """A closed cupboard of switchgear standing in between two frames: `where` is the middle of its foot, at the back. A plinth, a body, a door let
    into it on real hinges, two catches worn bright, a plate with its name, slots to breathe by, and its cables coming in at the top."""
    q = random.Random(seed)
    p.box("shadow", where @ at(0, 0.05, d / 2 - 0.02), (w - 0.06, 0.10, d - 0.04), 0.004)
    f = where @ at(0, 0.10 + h / 2, 0)
    loft(p, mat, f, [(w, h, 0.012, 0.0), (w, h, 0.012, d - 0.030), (w - 0.016, h - 0.016, 0.012, d - 0.024)], n=2)
    each = (w - 0.03) / leaf
    for k in range(leaf):
        x = -w / 2 + 0.015 + (k + 0.5) * each
        turn = where @ at(x - each / 2 + 0.008, 0.10 + h / 2, d - 0.004) @ at(yaw=-ajar * (k == 0)) @ at(each / 2 - 0.008)
        shell(p, mat, turn @ at(0, 0, 0.006), (each - 0.010, h - 0.036, 0.022), 0.014, 0.005)
        shell(p, mat, turn @ at(0, 0.02, 0.0185), (each - 0.11, h - 0.20, 0.005), 0.03, 0.002)  # the pressing that keeps it flat
        for y in (-h * 0.36, h * 0.36):
            p.lathe("steel", turn @ at(-each / 2 + 0.006, y, 0.018), [(0, -0.045), (0.009, -0.045), (0.009, 0.045), (0, 0.045)], 10)
        for y in (-h * 0.30, h * 0.30):
            c = turn @ at(each / 2 - 0.045, y, 0.017)
            p.lathe("steel", c @ at(pitch=FACE), [(0.020, 0), (0.020, 0.004), (0.016, 0.006), (0, 0.006)], 16)
            p.box("steel", c @ at(0, 0, 0.010, 0, 0, q.choice((0, 0, 8, 90))), (0.007, 0.030, 0.010), 0.002)
        if vent:
            for x in range(11):  # narrow slits to breathe by, too fine for a finger or a dropped washer
                for y in (0, 1):
                    loft(p, "shadow", turn @ at((x - 5) * each * 0.040, -h * 0.30 + y * 0.085, 0.0208), [(each * 0.013, 0.068, each * 0.006, 0.0), (each * 0.013, 0.068, each * 0.006, 0.0007)], n=2)
        p.box("shadow", turn @ at(0, 0, 0.001), (each - 0.004, h - 0.030, 0.006), 0)  # the rubber it shuts on
        if k == 0 and name:
            mark(p, turn @ at(0, h * 0.425, 0.0218), name, 0.095)
        if k == leaf - 1 and meters:
            for j in range(meters):
                gauge(p, turn @ at((j - (meters - 1) / 2) * 0.105, h * 0.31, 0.0212), q.choice((0.0, 0.0, 0.52, 0.31)))
            turner(p, turn @ at(0, h * 0.10, 0.0222), q.choice((0, 0, 90)))
        if k == 0 and lamp:
            for j, m in enumerate(lamp):
                over = k == leaf - 1 and meters  # on the leaf with the slots they stand one under each
                c = turn @ (at((j - (len(lamp) - 1) / 2) * 0.105, h * 0.31 - 0.135, 0.021) if over else at(-0.05 + j * 0.05, h * 0.36, 0.021))
                p.lathe("steel", c @ at(pitch=FACE), [(0.013, 0), (0.013, 0.005), (0.009, 0.007)], 14)
                p.lathe(m, c @ at(pitch=FACE), [(0.009, 0.004), (0.007, 0.012), (0, 0.014)], 12)


def box(p, where, w, h, d, mat="skin_pale", feeds=2, seed=0, lamp=None):
    """A small box on the wall with a lid on four screws, and conduits into its foot: `where` is the middle of its back."""
    loft(p, mat, where, [(w, h, 0.016, 0.0), (w, h, 0.016, d - 0.018), (w - 0.006, h - 0.006, 0.016, d - 0.016), (w - 0.006, h - 0.006, 0.016, d - 0.012), (w, h, 0.016, d - 0.012), (w, h, 0.016, d - 0.003), (w - 0.006, h - 0.006, 0.013, d)], n=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = where @ at(sx * (w / 2 - 0.017), sy * (h / 2 - 0.017), d, 0, FACE)
            p.lathe("steel", c, [(0.007, 0), (0.007, 0.003), (0.003, 0.0035), (0.003, 0.0015), (0, 0.0015)], 9)
    q = random.Random(seed)
    for k in range(feeds):
        x = (k + 0.5) / feeds * w - w / 2
        c = where @ at(x, -h / 2, d / 2, 0, 180)
        p.lathe("steel", c, [(0, 0), (0.017, 0), (0.017, 0.010), (0.014, 0.012), (0.014, 0.026), (0.009, 0.030)], 8)
        drop = min(q.uniform(0.25, 0.6), max(0.05, c.translation.y - 0.30))  # into the wall, and not the floor
        p.pipe("cable", [c @ Vector((0, 0.02, 0)), c @ Vector((0, drop * 0.5, 0)), c @ Vector((q.uniform(-0.1, 0.1), drop, d / 2 - 0.012)), c @ Vector((q.uniform(-0.1, 0.1), drop + 0.2, d / 2 + 0.16))], 0.0075, 0.10, 8)
    if lamp:
        c = where @ at(0, h * 0.2, d, 0, FACE)
        p.lathe("steel", c, [(0.014, 0), (0.014, 0.005), (0.010, 0.007)], 14)
        p.lathe(lamp, c, [(0.010, 0.004), (0.007, 0.014), (0, 0.016)], 12)


def run(p, points, r, mat="lagging", every=1.1, hold=None, bend=None, sides=18, valve=None):
    """A pipe that goes somewhere: bends of a real radius, a joint wherever two lengths meet, and a clip wherever something holds it up."""
    pts = [Vector(q) for q in points]
    p.pipe(mat, pts, r, r * 3 if bend is None else bend, sides)
    for a, b in zip(pts, pts[1:]):
        long, way = (b - a).length, (b - a).normalized()
        n = int((long - r * 7) / every)
        for k in range(n + 1):
            c = a + way * (r * 3.5 + (long - r * 7) * (k + 0.5) / (n + 1))
            w = aim(c, c + way * 0.01)
            if mat == "lagging":  # tape where one length of the wrapping meets the next
                p.lathe("strap", w, [(r, -0.026), (r + 0.003, -0.025), (r + 0.003, 0.025), (r, 0.026)], sides)
            else:
                for s in (-1, 1):
                    p.lathe(mat, w, [(r, s * 0.002), (r * 1.42 + 0.010, s * 0.002), (r * 1.42 + 0.010, s * (0.012 + r * 0.12)), (r * 1.05, s * (0.014 + r * 0.12)), (r, s * (0.02 + r * 0.3))][::s], sides)
                for k2 in range(6):
                    nut(p, w @ at(0, 0, 0, k2 * 60 + 13) @ at(r * 1.22 + 0.007, 0.012 + r * 0.12, 0), 0.0055 + r * 0.03)
    for c, way, back in (hold or []):
        c, way, back = Vector(c), Vector(way), Vector(back)
        p.lathe("steel", aim(c, c + way * 0.01), [(r, -0.018), (r + 0.006, -0.018), (r + 0.006, 0.018), (r, 0.018)], sides)
        p.box("steel", aim(c + back.normalized() * r, c + back), (0.034, back.length - r, 0.010), 0.002)


def collar(p, spot, way, r, mat="steel"):
    """Where a pipe goes through plate: a flat ring welded round it. `way`: out of the plate."""
    w = aim(Vector(spot), Vector(spot) + Vector(way) * 0.01)
    p.lathe(mat, w, [(r * 2.0 + 0.012, -0.02), (r * 2.0 + 0.012, 0.010), (r * 2.0 + 0.008, 0.014), (r * 1.15, 0.014), (r * 1.05, 0.026), (r, 0.030)], 22)


def hooks(p, where, n, wide):
    """A board with hooks, and on the last of them a belt with a steel buckle that nobody came back for."""
    shell(p, "skin_white", where, (wide, 0.10, 0.018), 0.012, 0.004)
    for k in range(n):
        c = where @ at((k - (n - 1) / 2) * wide / n, 0, 0.009)
        p.lathe("steel", c @ at(pitch=FACE), [(0.018, 0), (0.018, 0.003), (0.008, 0.005)], 14)
        p.pipe("edge" if k else "steel", [c @ Vector(v) for v in ((0, 0.0, 0.0), (0, 0.0, 0.030), (0, -0.045, 0.036), (0, -0.050, 0.062), (0, -0.015, 0.074))], 0.0055, 0.014, 8)
        p.lathe("edge" if k else "steel", c @ at(0, -0.015, 0.074), [(0, -0.008), (0.0055, -0.0065), (0.008, 0.0), (0.0055, 0.0065), (0, 0.008)], 12)
    c = where @ at((n - 1) / 2 * wide / n, -0.045, 0.060)
    for s, long in ((-1, 0.56), (1, 0.63)):
        rows = []
        for i in range(15):
            t = i / 14
            x, z = s * 0.020 * min(1, t * 6) + 0.010 * math.sin(t * 5 + s), 0.012 * math.sin(t * 4) - 0.035 * t
            rows.append([c @ Vector((x + a, -t * long + 0.004, z + b)) for a, b in ((-0.002, -0.022), (0.002, -0.022), (0.002, 0.022), (-0.002, 0.022))])
        skin(p, "strap", rows)
    bezel(p, "steel", c @ at(0.032, -0.64, -0.040, 80), (0.062, 0.052, 0.005), (0.046, 0.034, 0.007), 0.010, 0.0015, n=3)


def grab_rail(p, where, long, mat="tag_yellow", out=0.075):
    """A bar to hold on by when there is no weight: flat, not round, so that a glove can tell which way it is turned. Along x, on two feet."""
    n = max(2, round(long / 0.8) + 1)
    loft(p, mat, where @ at(-long / 2, 0, out, 90), [(0.012, 0.024, 0.005, 0.0), (0.020, 0.034, 0.009, 0.012), (0.020, 0.034, 0.009, long - 0.012), (0.012, 0.024, 0.005, long)], n=3)
    for k in range(n):
        x = -long / 2 + 0.05 + (long - 0.10) * k / (n - 1)
        loft(p, "alu", where @ at(x, 0, 0), [(0.075, 0.050, 0.012, 0.0), (0.075, 0.050, 0.012, 0.007), (0.030, 0.024, 0.008, 0.016), (0.026, 0.022, 0.008, out - 0.008)], n=3)
        for s in (-1, 1):
            nut(p, where @ at(x + s * 0.026, 0, 0.007, 0, FACE), 0.0045)


LIT = []  # every lamp that still burns: its middle, the way it lies, how long it is


def hung_lamp(p, where, long, lit=True, mat="alu", glass="strip"):
    """A length of light in its own guard, hung from a beam: `where` is the middle of its top, it shines down -y and lies along x."""
    loft(p, mat, where @ at(-long / 2, -0.035, 0, 90), [(0.10, 0.05, 0.012, 0.0), (0.12, 0.07, 0.016, 0.02), (0.12, 0.07, 0.016, long - 0.02), (0.10, 0.05, 0.012, long)], n=3)
    if lit:
        LIT.append((where @ Vector((0, -0.115, 0)),  # below the wires of the guard, whose shadows would else lie along the floor in pairs, sharp as paint
                    (where.to_3x3() @ Vector((1, 0, 0))).normalized(), long - 0.12) + (() if glass == "strip" else (glass,)))
    p.box(glass if lit else "strip_dead", where @ at(0, -0.0735, 0), (long - 0.12, 0.010, 0.066), 0.003)
    for k in range(int(long / 0.42) + 1):
        x = -long / 2 + 0.06 + k * (long - 0.12) / int(long / 0.42)
        p.pipe("steel", [where @ Vector(q) for q in ((x, -0.05, -0.064), (x, -0.105, -0.050), (x, -0.105, 0.050), (x, -0.05, 0.064))], 0.0035, 0.02, 6)
    for z in (-0.026, 0.026):
        p.tube("steel", where @ Vector((-long / 2 + 0.05, -0.106, z)), where @ Vector((long / 2 - 0.05, -0.106, z)), 0.0035, 6)
    for x in (-long * 0.36, long * 0.36):
        p.box("steel", where @ at(x, 0.02, 0), (0.05, 0.05, 0.03), 0.004)


# --- what is written on it ---------------------------------------------------------------------

MARKS = {}  # name: (u0, v0, u1, v1, wide / high), filled in by marks.py


def settle_marks(obs, also=()):
    """Lay every mark on whatever is under it: a label sits on its door however far out the door turned out to stand. `also`: other things one of
    them may lie on."""
    verts, faces = [], []
    for ob in [*obs, *also]:
        names, base = [m.name for m in ob.data.materials], len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        faces += [[base + i for i in f.vertices] for f in ob.data.polygons if names[f.material_index] != "mark"]
    tree = BVHTree.FromPolygons(verts, faces)
    for ob in obs:
        me, w = ob.data, ob.matrix_world
        k, laid = me.materials.find("mark"), me.attributes.get("laid")
        for f in me.polygons:
            if laid and laid.data[f.index].value:
                continue
            c = [w @ me.vertices[i].co for i in f.vertices]
            if f.material_index != k or (c[1] - c[0]).length > 3:
                continue
            n, m, side, tall = (w.to_3x3() @ f.normal).normalized(), sum(c, Vector()) / 4, c[1] - c[0], c[3] - c[0]
            far = [tree.ray_cast(m + side * s + tall * o + n * 0.12, -n, 0.30)[3] for s, o in ((0, 0), (-0.46, 0), (0.46, 0), (0, -0.46), (0, 0.46), (-0.46, 0.46), (0.46, 0.46), (-0.46, -0.46), (0.46, -0.46))]
            if far[0] is None:
                print(f"{ob.name}: a mark with nothing under it at {tuple(round(v, 2) for v in m)}", flush=True)
                continue
            near = min(x for x in far if x is not None and abs(x - far[0]) < 0.03)
            move = w.to_3x3().inverted() @ (n * (0.12 - near + 0.0015))
            for i in f.vertices:
                me.vertices[i].co += move


def mark(p, where, name, high, turn=0.0, lift=0.0015, laid=False):
    """Paint, a label or a stain out of the sheet of marks, lying on whatever is at `where`, facing its +z. `laid`: it lies right as it is, and
    settle_marks is not to look for something under it."""
    u0, v0, u1, v1, shape = MARKS[name]
    w, w2 = where @ at(0, 0, lift, 0, 0, turn), high * shape / 2
    f = p.bm.faces.new([p.bm.verts.new(w @ Vector(q)) for q in ((-w2, -high / 2, 0), (w2, -high / 2, 0), (w2, high / 2, 0), (-w2, high / 2, 0))])
    f.material_index, f.smooth = p._slot("mark"), False
    if laid:
        f[p.bm.faces.layers.int.get("laid") or p.bm.faces.layers.int.new("laid")] = 1
    p.inward.append((f, w @ Vector((0, 0, 1))))  # one face alone has no outside to be guessed at
    for l, c in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        l[p.marked].uv = c


def lay_over(p, where, name, high, fine=0.25, lift=0.004, reach=0.4, tree=None):
    """A mark laid over whatever is there already, `where` it would lie if that were flat, facing +z."""
    tree = tree or BVHTree.FromBMesh(p.bm)
    u0, v0, u1, v1, shape = MARKS[name]
    wide, n = high * shape, (where.to_3x3() @ Vector((0, 0, 1))).normalized()
    nu, nv, slot, vs = max(1, round(wide / fine)), max(1, round(high / fine)), p._slot("mark"), []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            c = where @ Vector(((i / nu - 0.5) * wide, (j / nv - 0.5) * high, 0))
            hit, face, *_ = tree.ray_cast(c + n * reach, -n, reach * 2)
            if hit is None:
                print(f"{p.name}: {name} has nothing under it at {tuple(round(v, 2) for v in c)}", flush=True)
            row.append(p.bm.verts.new((hit if hit is not None else c) + n * lift))
        vs.append(row)
    for j in range(nv):
        for i in range(nu):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f = p.bm.faces.new([vs[b][a] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [(a * 0.004, b * 0.004) for a, b in q])  # never looked up on the page
            p.inward.append((f, f.calc_center_median() + n))
            for l, (a, b) in zip(f.loops, q):
                l[p.marked].uv = (u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv)
