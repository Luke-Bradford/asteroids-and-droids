"""The walls of the weigh house, bay by bay: what loads struck, what they were tied to, where people stood. Drawn for tools/blender/weigh_house.py, in its axes.

A wall is drawn along x, y up, facing +z, and z = 0 is where a hand finds it. Nothing on it stands out further than HAND, or a hoop clamped there would hang
in the air; what is deep is let in. Behind is the plate, DEEP back, and behind that the shade. No two bays are one drawing: what each has is in Job J of
docs/superpowers/specs/2026-12-31-the-hall-again.md. Of lengths far up there are five drawings, and which hangs where is in weigh_house.stands().
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
from fit import mark  # noqa: E402
from parts import FACE, loft, shell, skin  # noqa: E402
from shapes import at  # noqa: E402

DEEP, HAND = 0.13, 0.10
LINED, STOWED, TOP = 2.6, 5.0, 10.9  # how high the lining goes, the part where things were tied, and the walls themselves
KICK = 0.17
X, Z, BARS, PEN = 7.0, 8.0, 2.0, 3.0


def proud(p, first, o):
    """What was drawn since there were `first` faces stands on something and has no back: it faces away from o, for from so few faces nobody can guess."""
    p.bm.faces.ensure_lookup_table()
    for f in p.bm.faces[first:]:
        c = f.calc_center_median()
        p.inward.append((f, c * 2 - o))


def dot(p, w, r=0.008, mat="wh_bolt"):
    """One flat screw with a socket in its head, of next to nothing, for what needs hundreds."""
    c, first = w @ at(0, 0, 0, 0, FACE), len(p.bm.faces)
    p.lathe(mat, c, [(r * 1.5, 0.0003), (r * 1.42, 0.0022), (r * 0.55, 0.0024)], 9)
    p.lathe("shadow", c, [(r * 0.55, 0.0024), (0, 0.0024)], 6)  # where its key goes
    proud(p, first, w @ Vector((0, 0, -r)))


def head(p, w, r=0.013, mat="wh_bolt"):
    """The six sides of a bolt's head on its washer, facing out: twenty-odd triangles."""
    c, first = w @ at(0, 0, 0, 0, FACE), len(p.bm.faces)
    p.lathe(mat, c, [(r * 1.75, 0), (r * 1.75, r * 0.25), (r * 1.0, r * 0.25)], 10)
    p.lathe(mat, c, [(r, r * 0.25), (r, r * 0.95), (0, r * 1.0)], 6)
    proud(p, first, w @ Vector((0, 0, -r)))


def rnd(x, y, seed):
    return noise.noise(Vector((x, y, seed * 3.7)))


def panel(p, mat, w, x0, x1, y0, y1, seed, dents=(), much=0.0022, z=0.0, cell=0.13, back=0.020):
    """One sheet of lining, as sheet is that has hung a hundred years: slack between its screws, struck here and there. `dents`: (x, y, across, deep). Gives back
    how far out it is at a place, so that what lies on it can lie on it."""
    nx, ny = max(2, round((x1 - x0) / cell)), max(2, round((y1 - y0) / cell))
    slot = p._slot(mat)

    def on(x, y):
        rim = min(1.0, min(x - x0, x1 - x) / 0.10, min(y - y0, y1 - y) / 0.10)
        out = much * (rnd(x * 1.3, y * 1.3, seed) * 1.5 + rnd(x * 3.1, y * 3.1, seed + 5) * 0.5) * max(0.0, rim)
        for a, b, r, d in dents:
            out -= d * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (r * r)) * max(0.0, min(1.0, rim * 2))
        return z + out
    rows = [[(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    vs = [[p.bm.verts.new(w @ Vector((x, y, on(x, y)))) for x, y in row] for row in rows]
    seen = w @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 50))
    for j in range(ny):
        for i in range(nx):
            q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            f = p.bm.faces.new([vs[a][b] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [rows[a][b] for a, b in q])
            p.inward.append((f, seen))
    line = [(0, i) for i in range(nx + 1)] + [(j, nx) for j in range(1, ny + 1)] + [(ny, i) for i in range(nx - 1, -1, -1)] + [(j, 0) for j in range(ny - 1, 0, -1)]
    into = w.to_3x3() @ Vector((0, 0, -back))
    edge = [vs[j][i] for j, i in line]
    far = [p.bm.verts.new(v.co + into) for v in edge]
    mid = w @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, z - back / 2))
    for k in range(len(edge)):
        n = (k + 1) % len(edge)
        f = p.bm.faces.new((edge[k], far[k], far[n], edge[n]))
        f.material_index, f.smooth = slot, False
        c = f.calc_center_median()
        p.inward.append((f, c * 2 - mid))
    return on


def laid_on(p, w, name, x, y, high, on, turn=0.0, nx=7, ny=4, lift=0.0016):
    """A stain or a line of writing on a sheet that is not flat."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    wide, laid = high * shape, p.bm.faces.layers.int.get("laid")
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rows = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            a, b = wide * (i / nx - 0.5), high * (j / ny - 0.5)
            q = (x + a * c - b * s, y + a * s + b * c)
            row.append(p.bm.verts.new(w @ Vector((*q, on(*q) + lift))))
        rows.append(row)
    seen = w @ Vector((x, y, 9))
    for j in range(ny):
        for i in range(nx):
            f = p.bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            f.material_index, f.smooth, f[laid] = p._slot("mark"), True, 1
            p.inward.append((f, seen))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[p.marked].uv = (u0 + (u1 - u0) * a / nx, v0 + (v1 - v0) * b / ny)


def backing(p, w, x0, x1, y0, y1, mat="wh_back", z=-DEEP, cell=0.25, seed=1):
    """The plate that holds the air, seen between things: pulled in a little between its welds."""
    nx, ny, slot = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)), p._slot(mat)
    rows = [[(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    bays = max(1, round((x1 - x0) / 2))

    def rim(x, y):  # true where it is welded, so that it meets the next plate
        return max(0.0, min(1.0, min(x - x0, x1 - x, y - y0, y1 - y) / 0.3))
    vs = [[p.bm.verts.new(w @ Vector((x, y, z + 0.0025 * rnd(x * 0.9, y * 0.9, seed) * rim(x, y) - 0.0022 * abs(math.sin(math.pi * bays * (x - x0) / (x1 - x0))) ** 0.7))) for x, y in row] for row in rows]
    for j in range(ny):
        for i in range(nx):
            q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            f = p.bm.faces.new([vs[a][b] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [rows[a][b] for a, b in q])
            p.inward.append((f, w @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 50))))


def rib(p, w, x, y0, y1, wide=0.12, mat="wh_frame", deep=DEEP, splice=None):
    """A frame: its flange where a hand finds it, its web going back to the plate. `splice`: how high up two lengths of it were bolted into one."""
    p.box(mat, w @ at(x, (y0 + y1) / 2, -0.007), (wide, y1 - y0, 0.013), 0.003)
    p.box(mat, w @ at(x, (y0 + y1) / 2, -deep / 2 - 0.0165), (0.012, y1 - y0, deep + 0.004), 0)  # into the plate, which is pulled in between its welds
    if splice:
        p.box(mat, w @ at(x, splice, 0.0035), (wide - 0.018, 0.44, 0.010), 0.002)
        for s in (-1, 1):
            for k in range(4):
                head(p, w @ at(x + s * wide * 0.27, splice - 0.165 + 0.11 * k, 0.0085), 0.010)


def stringer(p, w, x0, x1, y, mat="wh_frame", deep=DEEP):
    """A light angle from frame to frame, let into both."""
    p.box(mat, w @ at((x0 + x1) / 2, y, -0.022), (x1 - x0 - 0.124, 0.050, 0.009), 0.002)
    p.box(mat, w @ at((x0 + x1) / 2, y + 0.021, -deep / 2 - 0.022), (x1 - x0 - 0.016, 0.008, deep - 0.008), 0)


# --- to tie things to -------------------------------------------------------------------------------------------

def holed(p, mat, w, x0, x1, y=0.0, high=0.085, proud=0.012, every=0.10, r=0.0165, deep=0.030, back=0.013):
    """A flat bar with a row of real holes in it, which is what a strap's hook goes into. Along x; its face is `proud` of w's 0."""
    n = max(1, round((x1 - x0) / every))
    slot, dark, h = p._slot(mat), p._slot("shadow"), high / 2
    step = (x1 - x0) / n
    seen, new = w @ Vector(((x0 + x1) / 2, y, 60)), p.bm.verts.new
    tops, feet = ([new(w @ Vector((x0 + step * i, y + s * h, proud))) for i in range(n + 1)] for s in (1, -1))

    def face(vs, flat=None, m=slot, to=seen):
        f = p.bm.faces.new(vs)
        f.material_index, f.smooth = m, False
        p.inward.append((f, to))
        if flat:
            p.lay(f, flat)
    for i in range(n):
        c = Vector((x0 + step * (i + 0.5), y, 0))
        ring = [(c.x + r * math.cos(math.radians(22.5 + 45 * k)), c.y + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
        lip, low = [new(w @ Vector((a, b, proud))) for a, b in ring], [new(w @ Vector((a, b, proud - deep))) for a, b in ring]
        four = {"tl": (tops[i], (x0 + step * i, y + h)), "tr": (tops[i + 1], (x0 + step * (i + 1), y + h)), "bl": (feet[i], (x0 + step * i, y - h)), "br": (feet[i + 1], (x0 + step * (i + 1), y - h))}
        for q in (("br", "tr", 0, 7), ("tr", "tl", 2, 1), ("tl", "bl", 4, 3), ("bl", "br", 6, 5), ("tr", 1, 0), ("tl", 3, 2), ("bl", 5, 4), ("br", 7, 6)):
            face([four[k][0] if isinstance(k, str) else lip[k] for k in q], [four[k][1] if isinstance(k, str) else ring[k] for k in q])
        middle = w @ (c + Vector((0, 0, proud - deep / 2)))
        for k in range(8):
            face([lip[k], lip[(k + 1) % 8], low[(k + 1) % 8], low[k]], None, slot, middle)
        face(low, None, dark)
    mid = w @ Vector(((x0 + x1) / 2, y, proud - back / 2))
    for line in (tops, feet):
        under = [new(v.co - w.to_3x3() @ Vector((0, 0, back))) for v in (line[0], line[-1])]
        c = (line[0].co + line[-1].co) / 2
        f = p.bm.faces.new([*line, under[1], under[0]])
        f.material_index, f.smooth = slot, False
        p.inward.append((f, c * 2 - mid + (c - mid)))


RAILS = []  # a piece of their own, for they stand a thumb off the wall and throw no shadow that a lamp could draw there without steps


def lashing(p, w, x0, x1, y, joints=()):
    """A strap rail on the wall: the bar with its holes, a stand-off behind at every frame, two bolts there."""
    ends = [x0, *joints, x1]
    for a, b in zip(ends, ends[1:]):
        holed(p, "wh_rail", w, a + 0.003, b - 0.003, y)
        k = math.ceil(a + 0.03)
        while k <= b - 0.03:
            if k % 2 == 0:
                continue_ = k
                for s in (-1, 1):
                    head(p, w @ at(continue_ + s * 0.0, y + s * 0.0305, 0.0120), 0.0065)
            k += 1


def band(p, mat, pts, across, wide=0.048, thick=0.004, ends=True):
    """A strap: flat webbing along a line. `across`: which way it is wide."""
    pts = [Vector(q) for q in pts]
    rows = []
    for k, c in enumerate(pts):
        way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        a = across(k) if callable(across) else Vector(across)
        a = (a - way * a.dot(way)).normalized()
        o = way.cross(a)
        rows.append([c + a * u * wide / 2 + o * v * thick / 2 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    skin(p, mat, rows, ends)


def sagged(a, b, much, n=14, lean=(0, 0, 0)):
    a, b, lean = Vector(a), Vector(b), Vector(lean)
    return [a.lerp(b, k / n) + (Vector((0, -1, 0)) * much + lean) * (4 * (k / n) * (1 - k / n)) for k in range(n + 1)]


def fitting(p, w):
    """What goes into the holes: a foot with a ring on it that lies down."""
    loft(p, "wh_steel", w, [(0.060, 0.034, 0.014, 0.0), (0.060, 0.034, 0.014, 0.008), (0.036, 0.022, 0.010, 0.016)], n=3)
    ring = [w @ Vector((0.026 * math.cos(t), -0.012 + 0.026 * math.sin(t) - 0.014, 0.016 + 0.004 * math.sin(t))) for t in [k * math.tau / 12 for k in range(12)]]
    rows = []
    for k, c in enumerate(ring):
        way = (ring[(k + 1) % 12] - ring[k - 1]).normalized()
        o = (w.to_3x3() @ Vector((0, 0, 1))).normalized()
        s = way.cross(o).normalized()
        rows.append([c + (s * math.cos(q * math.tau / 6) + o * math.sin(q * math.tau / 6)) * 0.0045 for q in range(6)])
    skin(p, "wh_steel", rows, loop=True)


def strapped(p, w, seed, long=1.1, second=0.75):
    """A strap somebody hung up by its ring when they had done with it: over the ring, both ends down, its buckle on the shorter."""
    q = random.Random(seed)
    fitting(p, w)
    c = Vector((0, -0.040, 0.024))
    for s, l in ((-1, long), (1, second)):
        pts = [w @ (c + Vector((s * 0.004, 0.004, 0.004))), *[w @ (c + Vector((s * (0.010 + 0.022 * min(1, t * 3)) + 0.012 * math.sin(t * 4 + seed), -t * l, 0.005 + 0.006 * math.sin(t * 5 + seed * s)))) for t in [k / 12 for k in range(1, 13)]]]
        turn = q.uniform(0, 3)
        band(p, "wh_web", pts, lambda k, t=turn, s=s: w.to_3x3() @ Vector((math.cos(0.5 * math.sin(k * 0.3 + t)), 0, 0.6 * math.sin(k * 0.24 + t))), 0.046)
        if s > 0:
            loft(p, "wh_frame", w @ at(c.x + 0.036, c.y - l - 0.02, 0.012, 0, 0, 6), [(0.066, 0.078, 0.008, -0.006), (0.066, 0.078, 0.008, 0.006)], n=2)
            p.box("shadow", w @ at(c.x + 0.036, c.y - l - 0.03, 0.0185, 0, 0, 6), (0.046, 0.016, 0.001), 0)
        else:  # its end has come undone
            e, d = pts[-1], w.to_3x3()
            for f in range(9):
                u = (f - 4) / 4
                band(p, "wh_web", [e + d @ Vector((u * 0.020, 0.004, 0)), e + d @ Vector((u * 0.023 + q.gauss(0, 0.002), -0.014, q.gauss(0, 0.002))), e + d @ Vector((u * 0.027 + q.gauss(0, 0.005), -q.uniform(0.022, 0.050), 0.003 + q.gauss(0, 0.004)))], d @ Vector((1, 0, 0)), 0.0030, 0.0014)


# --- what loads struck ------------------------------------------------------------------------------------------

def batten(p, w, x0, x1, y, seed, chew=0.4, mat="wh_batten", high=0.195, front=0.032, thick=0.060, load=0.95, turn=0.0, held=(0, 1)):
    """One plank of the cheap stuff they cast for it, screwed to the frames so that a crate strikes it and not the wall. A corner takes a bite out of its edge, sharp
    at both ends; most were struck at `load`. `turn`: how far it has dropped about the bolts it still has, those at the ends named in `held`."""
    q, c = random.Random(seed), 0.006
    hit = chew * (0.35 + 0.9 * math.exp(-((y - load) / 0.40) ** 2))
    bites, x = [], x0 + 0.20
    while x < x1 - 0.20:
        x += q.expovariate(5.5 * hit + 0.01)
        bites.append((x, q.uniform(0.012, 0.055), q.uniform(0.006, 0.024) * (0.6 + hit), q.choice((-1, 1, 1))))
        x += 0.12
    xs = {x0, x1, *[x0 + (x1 - x0) * k / 6 for k in range(1, 6)]}
    for x, long, _deep, _s in bites:
        xs |= {x - long, x - long * 0.55, x + long * 0.3, x + long}
    xs, rings, h = sorted(v for v in xs if x0 <= v <= x1), [], high / 2
    pin = w @ at(x0 + 0.075, y, 0) @ at(0, 0, 0, 0, 0, turn)

    def on(x, v, z):
        return pin @ Vector((x - x0 - 0.075, v, z))
    for x in xs:
        cut = [0.0, 0.0]
        for at_, long, deep, s in bites:
            if x - 1e-6 <= at_ + long * 0.31 and x + 1e-6 >= at_ - long * 0.56:
                cut[s > 0] = max(cut[s > 0], deep)
        b, a = cut
        f = front - 0.0035 * hit * max(0.0, rnd(x * 2.2, y * 5, seed + 9))
        rings.append([on(x, v, z) for v, z in ((-h + b * 0.5, front - thick), (h - a * 0.5, front - thick), (h - a * 0.7, f - c - a * 0.8), (h - c - a, f), (-h + c + b, f), (-h + b * 0.7, f - c - b * 0.8))])
    skin(p, mat, rings)
    for k, x in enumerate((x0 + 0.075, x1 - 0.075)):
        for s in (-1, 1):
            if k in held:
                dot(p, pin @ at(x - x0 - 0.075, s * 0.055, front + 0.0006), 0.0125)
            else:
                p.lathe("shadow", pin @ at(x - x0 - 0.075, s * 0.055, front + 0.0008, 0, FACE), [(0.0085, 0), (0, 0)], 9)


ROWS = (0.315, 0.575, 0.870, 1.120, 1.425)  # by eye, and closest where a crate's middle goes by


def battens(p, w, x0, x1, seed, chew=0.4, new=(), out=(), split=None, dropped=None):
    """Five of them, no higher than a load strikes, the plate dark behind the gaps; over them the wall's own sheet. `split`: which was broken in two. `dropped`: which
    hangs by the bolts of one end, over the place where the next was."""
    top = 1.60
    backing(p, w, x0 + 0.01, x1 - 0.01, 0.10, top + 0.05, "wh_back", -DEEP, 0.4, seed)
    q = random.Random(seed)
    for k, y in enumerate(ROWS):
        y += q.uniform(-0.018, 0.018)
        if k in out:
            for x in (x0 + 0.075, x1 - 0.075):  # the clip it was on, and nothing on it
                p.box("wh_frame", w @ at(x, y, -0.012), (0.055, 0.17, 0.010), 0.002)
                for s in (-1, 1):
                    p.lathe("shadow", w @ at(x, y + s * 0.055, -0.0062, 0, FACE), [(0.0105, 0), (0, 0)], 9)
            continue
        mat, hit = ("wh_batten_new", 0.08) if k in new else ("wh_batten", chew)
        if k == split:
            m = x0 + (x1 - x0) * 0.58
            batten(p, w, x0 + 0.006, m - 0.012, y, seed * 31 + k, hit, mat, turn=-1.7, held=(0,))
            batten(p, w, m + 0.016, x1 - 0.006, y, seed * 31 + k + 50, hit, mat, held=(1,))
            for s, a in ((-1, 2), (0, -3), (1, 4)):  # where it tore: splinters of it across the break
                p.box(mat, w @ at(m, y + s * 0.050, 0.006, 0, 0, a), (0.075, 0.012 + 0.006 * (s + 1), 0.018), 0.002)
        else:
            batten(p, w, x0 + 0.006, x1 - 0.006, y, seed * 31 + k, hit, mat, turn=-7.5 if k == dropped else 0.0, held=(0,) if k == dropped else (0, 1))
    for x in (x0, x1):  # and what they are screwed to
        for i in range(14):  # in short lengths, for of one long face mostly battens are seen, and it was taken for hidden
            p.box("wh_frame", w @ at(x, 0.14 + (top - 0.14) * (i + 0.5) / 14, -0.024), (0.26, (top - 0.14) / 14, 0.012), 0)
    p.box("wh_strip", w @ at((x0 + x1) / 2, top - 0.004, -0.008), (x1 - x0 - 0.01, 0.030, 0.030), 0.003)
    return sheets(p, w, x0, x1, seed + 500, foot=top + 0.012)


# --- the wall by which hands went ---------------------------------------------------------------------------------

def kick(p, w, x0, x1, seed):
    """A strip of plate at the foot of a wall, against what is dragged past: bolted, and beaten in here and there."""
    n = max(2, round((x1 - x0) / 0.25))
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        out = 0.007 - 0.005 * max(0.0, rnd(x * 1.9, 8, seed) * 2.0 - 0.25) * min(1.0, i, n - i)
        rows.append([w @ Vector((x, y, z)) for y, z in ((0.004, -0.020), (0.004, out), (KICK - 0.004, out), (KICK, out - 0.004), (KICK, -0.020))])
    skin(p, "wh_kickplate", rows)
    m = max(1, round((x1 - x0) / 0.5))
    for k in range(m):
        head(p, w @ at(x0 + (x1 - x0) * (k + 0.5) / m, KICK * 0.55, 0.0062), 0.0085)


def cover(p, w, x, y0, y1, seed=0, gone=()):
    """The flat that lies over the joint of two sheets, and its row of screws."""
    p.box("wh_strip", w @ at(x, (y0 + y1) / 2, 0.0030), (0.074, y1 - y0, 0.0072), 0.0022)
    n = max(1, round((y1 - y0) / 0.44))
    for k in range(n + 1):  # a clip across it that a hand can turn, so that a sheet comes off whole: a bolt in the middle, an ear over either sheet
        y = y0 + 0.075 + (y1 - y0 - 0.15) * k / n
        if k in gone:
            p.lathe("shadow", w @ at(x, y, 0.0068, 0, FACE), [(0.0075, 0), (0, 0)], 8)
            continue
        c = w @ at(x, y, 0.0066, 0, 0, 90 if (k * 7 + round(x) * 3 + seed) % 11 == 0 else 3 * math.sin(k * 5 + x))
        p.box("wh_steel", c @ at(0, 0, 0.0040), (0.118, 0.034, 0.0080), 0.0022)
        head(p, c @ at(0, 0, 0.0080), 0.0105)


def coping(p, w, x0, x1):
    """The angle along the top of the lining, and the dark under it."""
    p.box("wh_frame", w @ at((x0 + x1) / 2, LINED - 0.028, -0.020), (x1 - x0, 0.056, 0.064), 0.004)


def sheets(p, w, x0, x1, seed, split=None, mats=("wh_sheet", "wh_sheet"), dents=(), foot=KICK + 0.010, top=LINED - 0.062, much=0.0022):
    """A bay of plain lining, of one sheet or of two: `split` ("y", 1.2) or ("x", 0.4). Gives back how far out it is."""
    p.box("shadow", w @ at((x0 + x1) / 2, (foot + top) / 2, -0.034), (x1 - x0 - 0.02, top - foot + 0.02, 0.006), 0)
    g = 0.0035
    if split is None:
        parts = [(x0, x1, foot, top)]
    elif split[0] == "y":
        parts = [(x0, x1, foot, split[1]), (x0, x1, split[1], top)]
    else:
        parts = [(x0, split[1], foot, top), (split[1], x1, foot, top)]
    made = []
    for k, (a, b, c, d) in enumerate(parts):
        made.append(((a, b, c, d), panel(p, mats[k % 2], w, a + g, b - g, c + g, d - g, seed + k * 7, [t for t in dents if a < t[0] < b and c < t[1] < d], much)))
        xs = [a + 0.10 + (b - a - 0.20) * i / max(1, round((b - a) / 0.5)) for i in range(max(1, round((b - a) / 0.5)) + 1)]
        for y in (c + 0.040, d - 0.040):
            for x in xs:
                dot(p, w @ at(x, y, 0.0), 0.0105)

    def on(x, y):
        for (a, b, c, d), f in made:
            if a <= x <= b and c <= y <= d:
                return f(x, y)
        return 0.0
    return on


def wires(p, w, x, y0, y1, bends):
    """The way of the wires: a ladder let in between the frames, and what lies in it."""
    for s in (-1, 1):
        p.box("wh_rail", w @ at(x + s * 0.13, (y0 + y1) / 2, -0.070), (0.012, y1 - y0, 0.050), 0.002)
    for k in range(int((y1 - y0 - 0.1) / 0.4) + 1):
        p.box("wh_rail", w @ at(x, y0 + 0.2 + 0.4 * k, -0.088), (0.25, 0.026, 0.012), 0.002)
    n = len(bends) - 1
    fit.loom(p, [w @ Vector((x + b, y0 + (y1 - y0) * k / n, -0.066 + 0.002 * (0 < k < n))) for k, b in enumerate(bends)], 11, 7, spread=0.100, sizes=(0.009, 0.019), mats=("cable", "cable", "cable_pale", "cable"), tie=0.8, sides=7, step=0.5)


def number(p, w, x, n):
    """Which bay this is: the slips said where a thing stood."""
    mark(p, w @ at(x, 3.32, 0.0), f"bay{n}", 0.34)


def stow(p, w, x0, x1, seed, rails=(2.78, 3.92), out=()):
    """Above the lining, as high as anybody stacked: plate between the frames, the rails across them, light angles between."""
    backing(p, w, x0, x1, LINED - 0.02, STOWED, "wh_back", -DEEP, 0.40, seed)


# --- the shaker ----------------------------------------------------------------------------------------------------

def shaker(p, w, x, y):
    """Two cradles side by side on leaf springs, the keepers' own stone in the one and the stone to be proved in the other. Pulled back to a stop and let go
    together: what swings as one weighs as one. `x`, `y`: the middle of the niche it is let into."""
    wide, high, deep = 1.56, 1.02, 0.165
    v = w @ at(x, y, 0)
    # The niche: a pan of folded sheet, its rim a flat bar.
    p.box("wh_back", v @ at(0, 0, -deep - 0.004), (wide, high, 0.008), 0)
    for a, b, c, d in ((0, high / 2, wide, 0.010), (0, -high / 2, wide, 0.010), (-wide / 2, 0, 0.010, high), (wide / 2, 0, 0.010, high)):
        p.box("wh_back", v @ at(a, b, -deep / 2), (c, d, deep), 0)
    for a, b, c, d in ((0, high / 2 + 0.024, wide + 0.10, 0.052), (0, -high / 2 - 0.024, wide + 0.10, 0.052), (-wide / 2 - 0.024, 0, 0.052, high - 0.004), (wide / 2 + 0.024, 0, 0.052, high - 0.004)):
        p.box("wh_frame", v @ at(a, b, 0.004), (c, d, 0.014), 0.003)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            head(p, v @ at(sx * wide / 2, sy * (high / 2 + 0.024), 0.011), 0.009)
    # The bar the springs hang from, a casting that nobody could bend.
    loft(p, "wh_frame", v @ at(-wide / 2 + 0.01, high / 2 - 0.075, -0.075, 90), [(0.120, 0.085, 0.012, 0.0), (0.120, 0.085, 0.012, wide - 0.02)], n=3)
    for s in (-1, 1):
        c = v @ at(s * 0.385, 0, -0.075)
        floor_, lean = -0.315, 0.0 if s < 0 else 0.016  # the one still stands a little over: its spring has set
        for e in (-1, 1):
            a = e * 0.215
            pts = [c @ Vector((a + lean * t * t * (3 - 2 * t), high / 2 - 0.115 - (high / 2 - 0.115 - floor_) * t, 0)) for t in [k / 8 for k in range(9)]]
            band(p, "wh_spring", pts, v.to_3x3() @ Vector((0, 0, 1)), 0.092, 0.0042)
            for y_, k in ((high / 2 - 0.135, 0.0), (floor_ + 0.022, lean)):  # clamped at either end between two flats
                for o in (-1, 1):
                    p.box("wh_steel", c @ at(a + k + o * 0.0085, y_, 0), (0.012, 0.050, 0.104), 0.002)
                p.lathe("wh_bolt", c @ at(a + k + 0.0145, y_, 0.028, 0, 0, -90), [(0.011, 0), (0.011, 0.009), (0, 0.010)], 6)
                p.lathe("wh_bolt", c @ at(a + k + 0.0145, y_, -0.028, 0, 0, -90), [(0.011, 0), (0.011, 0.009), (0, 0.010)], 6)
        # The cradle: a tray with an end to stop against, lined where a stone lay.
        b = c @ at(lean, 0, 0)
        p.box("wh_steel", b @ at(0, floor_ + 0.052, 0), (0.44, 0.012, 0.150), 0.002)
        p.box("wh_kick", b @ at(0, floor_ + 0.061, 0), (0.34, 0.007, 0.130), 0.002)
        for e in (-1, 1):
            p.box("wh_steel", b @ at(e * 0.186, floor_ + 0.102, 0), (0.010, 0.090, 0.140), 0.002)
        p.box("wh_steel", b @ at(0, floor_ + 0.088, 0.0735), (0.36, 0.060, 0.006), 0.0015)
        p.box("wh_white", b @ at(0, floor_ + 0.088, 0.0770), (0.007, 0.056, 0.001), 0)  # the line one looks at
        p.box("wh_steel", b @ at(0.0, floor_ + 0.042, 0), (0.44, 0.010, 0.030), 0.002)
        if s < 0:  # the keepers' own: steel, for nobody can file that and hide it
            loft(p, "wh_chute", b @ at(0, floor_ + 0.0655 + 0.086, -0.066), [(0.284, 0.162, 0.006, 0.0), (0.292, 0.170, 0.008, 0.005), (0.292, 0.170, 0.008, 0.127), (0.284, 0.162, 0.006, 0.132)], n=3)
            mark(p, b @ at(0.0, floor_ + 0.188, 0.066), "n60", 0.062)
    # Between them the stop, that lets both go at once, and the white they are looked at against.
    p.box("wh_frame", v @ at(0, -0.255, -0.060), (0.120, 0.150, 0.110), 0.006)
    p.box("wh_white", v @ at(0, -0.235, -0.0042), (0.006, 0.060, 0.0014), 0)
    p.lathe("wh_steel", v @ at(0, -0.285, -0.006, 0, FACE), [(0, 0), (0.026, 0.0), (0.026, 0.012), (0.018, 0.016), (0, 0.016)], 16)
    p.box("wh_steel", v @ at(0.0, -0.215, 0.016, 0, 0, 14), (0.020, 0.160, 0.008), 0.002)
    loft(p, "gate_grip", v @ at(-0.034, -0.142, 0.022, 0, -90, 0) @ at(0, 0, 0, 0, 0, 0), [(0.026, 0.020, 0.008, 0.0), (0.034, 0.026, 0.011, 0.014), (0.034, 0.026, 0.011, 0.078), (0.024, 0.018, 0.008, 0.090)], n=3)
    for s in (-1, 1):  # a finger to either cradle
        p.box("wh_steel", v @ at(s * 0.085, -0.262, -0.030), (0.056, 0.020, 0.012), 0.002)
        p.box("wh_steel", v @ at(s * 0.110, -0.254, -0.030, 0, 0, -s * 35), (0.006, 0.034, 0.012), 0.001)  # lifted, as it was left
        p.box("wh_strip", v @ at(s * 0.156, -0.262, -0.040), (0.026, 0.026, 0.020), 0.002)  # and what it takes hold of, on the cradle
    mark(p, v @ at(-0.02, high / 2 + 0.17, 0.0), "shake", 0.17)


# --- all of a wall -----------------------------------------------------------------------------------------------------

def frames(p, w, xs, y0, y1, wide=0.12, high=LINED - 0.06, splices=None):
    for k, x in enumerate(xs):
        rib(p, w, x, LINED - 0.002, y1, wide, splice=None if splices is None else splices[k % len(splices)])


def left(p):
    """On the left as one comes in, on the screen: x = 7. From the door: where loads struck, the rack, the shaker, where the sender stood. In the pen the bolt's
    rods run along it."""
    w = at(X, 0, 0, -90)  # along it, x is z of the house
    n = 1
    battens(p, w, -8 + 0.0, -6, 11, 0.95, new=(3,), split=2)
    on = sheets(p, w, -6, -4, 12, ("y", 1.21), ("wh_sheet_low", "wh_sheet"), [(-5.3, 0.62, 0.10, 0.010), (-4.5, 0.70, 0.07, 0.008), (-4.75, 0.55, 0.14, 0.012)])
    laid_on(p, w, "load1", -5.0, 0.80, 0.24, on, 0.6, 12)
    laid_on(p, w, "scrape2", -4.7, 0.62, 0.20, on, -3)
    laid_on(p, w, "sum", -5.2, 1.52, 0.26, on, 1)
    on = sheets(p, w, -4, -2, 13, None, ("wh_sheet_new", "wh_sheet"), [(-2.7, 0.66, 0.08, 0.007), (-3.5, 0.72, 0.12, 0.009)])
    laid_on(p, w, "load2", -3.1, 0.78, 0.22, on, -0.5, 12)
    laid_on(p, w, "scrape1", -3.2, 0.60, 0.22, on, 4)
    mark(p, w @ at(-3.05, 1.92, 0), "hang", 0.20)
    # The bay of the shaker: sheet round a niche.
    p.box("shadow", w @ at(-1.0, 0.45, -0.034), (1.98, 0.50, 0.006), 0)
    panel(p, "wh_sheet", w, -1.9965, -0.0035, KICK + 0.0135, 0.7365, 14, [(-0.5, 0.45, 0.12, 0.008)])
    panel(p, "wh_sheet", w, -1.9965, -0.0035, 1.8635, LINED - 0.0655, 15)
    for x0, x1 in ((-1.9965, -1.835), (-0.165, -0.0035)):
        panel(p, "wh_sheet", w, x0, x1, 0.7435, 1.8565, 16)
    shaker(p, w, -1.0, 1.30)
    on = sheets(p, w, 0, 2, 17, ("x", 0.66), ("wh_sheet", "wh_sheet"), [(1.5, 1.1, 0.20, 0.006)], much=0.003)
    laid_on(p, w, "backs", 1.18, 1.22, 0.62, on, 0, 8)
    laid_on(p, w, "hundred", 0.33, 1.45, 0.34, on, -1.5)
    # The pen.
    on = sheets(p, w, 2, 4, 18, ("y", 1.7), ("wh_sheet_low", "wh_sheet"), [(3.2, 0.7, 0.12, 0.010)])
    on = sheets(p, w, 4, 6, 19, None, ("wh_sheet", "wh_sheet"), [(5.3, 0.5, 0.16, 0.014), (4.6, 0.8, 0.07, 0.008)], much=0.003)
    laid_on(p, w, "load1", 5.1, 0.56, 0.24, on, 1.0, 12)
    on = sheets(p, w, 6, 8, 20, ("x", 7.1), ("wh_sheet", "wh_sheet_new"), [(6.6, 0.4, 0.10, 0.008)])
    for x in (-6, -4, 4, 6):
        cover(p, w, x, KICK + 0.016, LINED - 0.066, 1, (3,) if x == -4 else ())
    for x in (-2, 0):
        cover(p, w, x, KICK + 0.016, LINED - 0.066)
    cover(p, w, 2.0 - 0.09, KICK + 0.016, LINED - 0.066)
    for k in range(8):
        kick(p, w, -8 + 2 * k + 0.002, -6 + 2 * k - 0.002, 20 + k)
        n += 1
    coping(p, w, -8, 8)
    # Above.
    for k in range(5):
        x = -8 + 2 * k
        stow(p, w, x, x + 2, 40 + k)
        number(p, w @ at(0, 0, -DEEP), x + (0.62 if k == 3 else 1.0), k + 1)
        if k != 1:
            stringer(p, w, x, x + 2, 4.46)
    for x in (-8 + 0.06, -6, -4, -2, 0, 2 - 0.0615):
        rib(p, w, x, LINED, STOWED + 0.001)
    wires(p, w, -0.70, LINED - 0.05, STOWED, (0, 0.01, 0))  # up from the shaker, which had to be fed
    lashing(RAILS[0], w, -7.93, 1.98, 2.80, (-5.05, -1.2))
    lashing(RAILS[0], w, -7.93, 1.98, 3.86, (-3.4,))
    for x in (2, 4, 6):  # what shows between the lining and the plates overhead
        backing(p, w, x, x + 2, LINED - 0.02, PEN + 0.14, "wh_back", -DEEP, 0.5, x)
        rib(p, w, x, LINED, PEN + 0.12)
    strapped(p, w @ at(-7.25, 2.80, 0.014), 3, 1.15, 0.80)
    strapped(p, w @ at(-6.85, 2.80, 0.014), 5, 0.98, 0.90)
    fitting(p, w @ at(-3.05, 2.80, 0.014))
    strapped(p, w @ at(0.95, 2.80, 0.014), 8, 0.7, 0.55)


def right(p):
    """The other, x = -7: where the big lots stood stacked and strapped. Along it, x is the other way about: 7 by the door, -8 at the window."""
    w = at(-X, 0, 0, 90)
    battens(p, w, 6, 8, 31, 0.80, out=(0,), dropped=1)
    on = sheets(p, w, 4, 6, 32, ("y", 0.74), ("wh_sheet_low", "wh_sheet"), [(4.6, 0.55, 0.10, 0.010), (5.4, 0.48, 0.13, 0.012)])
    laid_on(p, w, "load2", 5.1, 0.55, 0.22, on, 0.4, 12)
    laid_on(p, w, "paid", 5.0, 1.35, 0.62, on)
    battens(p, w, 2, 4, 33, 0.85, new=(0, 2))
    # Opened, for the wires to the lamps, and never shut.
    panel(p, "wh_sheet", w, 0.0035, 1.9965, KICK + 0.0135, 0.86, 34, [(1.3, 0.5, 0.12, 0.009)])
    p.box("shadow", w @ at(1.0, 0.5, -0.034), (1.98, 0.74, 0.006), 0)
    backing(p, w, 0, 2, 0.80, LINED, "wh_back", -0.165, 0.3, 34)
    m = w @ at(1.0, 0, 0)
    for x in (-0.97, 0.0, 0.97):
        p.box("wh_frame", m @ at(x, 1.70, -0.030), (0.06, 1.72, 0.008), 0.002)
        p.box("wh_frame", m @ at(x, 1.70, -0.098), (0.008, 1.72, 0.130), 0)
        for y in (0.98, 1.36, 1.75, 2.12, 2.45):
            p.lathe("shadow", m @ at(x, y, -0.0258, 0, FACE), [(0.012, 0), (0, 0)], 10)
    fit.quilt(p, m, -0.485, 1.33, 0.86, 0.90, 5, tie=0.45, fat=0.058, mat="wh_quilt_old", z=-0.135, deep=0.165)
    fit.quilt(p, m, 0.485, 1.60, 0.86, 1.42, 8, tie=0.47, fat=0.066, mat="wh_quilt", z=-0.135, deep=0.165, fallen=("tl", 0.46), lining="wh_quilt_old", slack=1.3)
    for x, y, z, long, s in ((0.13, 2.22, -0.05, 0.16, 1), (0.21, 2.275, -0.05, 0.09, -1), (0.34, 2.30, -0.052, 0.13, 1), (0.52, 2.302, -0.055, 0.07, -1)):  # and the cord it was tied with, torn, on the frame still
        p.pipe("wh_web", [m @ Vector(q) for q in ((x, y, z - 0.012), (x + s * 0.006, y - 0.004, z + 0.016), (x + s * 0.014, y - long * 0.55, z + 0.020), (x + s * 0.004, y - long, z + 0.028))], 0.0028, 0.012, 5)
    fit.loom(p, [m @ Vector(q) for q in ((-0.97, 2.18, -0.075), (-0.5, 2.14, -0.072), (0.0, 2.17, -0.075), (0.5, 2.13, -0.060), (0.97, 2.18, -0.075))], 5, 3, spread=0.018, sizes=(0.005, 0.010), mats=("cable", "cable", "cable_pale"))
    # Nobody came here.
    on = sheets(p, w, -2, 0, 35, None, ("wh_sheet", "wh_sheet"))
    # The pen: goods to the roof in this corner.
    battens(p, w, -4, -2, 36, 0.55, new=(4,))
    battens(p, w, -6, -4, 37, 0.65, out=(3,))
    on = sheets(p, w, -8, -6, 38, ("y", 1.21), ("wh_sheet", "wh_sheet"), [(-7.0, 0.8, 0.14, 0.008)])
    laid_on(p, w, "fives2", -6.75, 1.62, 0.40, on, 1.5)
    laid_on(p, w, "backs", -7.05, 0.66, 0.56, on, 0, 8)
    for x in (6, 4, 0, -4, -6):
        cover(p, w, x + (0.0 if x != 0 else 0), KICK + 0.016 if x not in (0,) else KICK + 0.016, LINED - 0.066 if x != 0 else 0.85, 2)
    for x in (2.0,):
        cover(p, w, x + 0.0, KICK + 0.016, 0.85)
    cover(p, w, -2 + 0.09, KICK + 0.016, LINED - 0.066)
    for k in range(8):
        kick(p, w, -8 + 2 * k + 0.002, -6 + 2 * k - 0.002, 60 + k)
    coping(p, w, -8, 8)
    for k in range(5):
        x = -2 + 2 * k
        stow(p, w, x, x + 2, 70 + k)
        number(p, w @ at(0, 0, -DEEP), x + (0.70 if k == 0 else 1.0), 13 - k)
        if k != 2:
            stringer(p, w, x, x + 2, 4.46)
    for x in (-2 + 0.0615, 0, 2, 4, 6, 8 - 0.06):
        rib(p, w, x, LINED, STOWED + 0.001)
    wires(p, w, -0.70, LINED - 0.05, STOWED, (0, 0.01, 0))
    lashing(RAILS[0], w, -1.98, 7.93, 2.80, (1.0, 4.95))
    lashing(RAILS[0], w, -1.98, 7.93, 3.86, (3.05,))
    for x in (-8, -6, -4):
        backing(p, w, x, x + 2, LINED - 0.02, PEN + 0.14, "wh_back", -DEEP, 0.5, x)
        rib(p, w, x if x != -8 else -8 + 0.06, LINED, PEN + 0.12)
    strapped(p, w @ at(6.35, 2.80, 0.014), 13, 1.05, 0.70)
    strapped(p, w @ at(2.85, 2.80, 0.014), 15, 0.90, 1.10)
    fitting(p, w @ at(4.65, 2.80, 0.014))
    fitting(p, w @ at(3.35, 3.86, 0.014))


def by_door(p):
    """The wall with the door in it."""
    w = at(0, 0, -Z)
    on = sheets(p, w, -7, -5, 51, None, ("wh_sheet", "wh_sheet"))
    on = sheets(p, w, -5, -3, 52, ("y", 1.21), ("wh_sheet_low", "wh_sheet"), [(-4.2, 0.8, 0.12, 0.010)])
    laid_on(p, w, "load1", -4.1, 0.82, 0.24, on, 0.5, 12)
    on = sheets(p, w, -3, -1.02, 53, None, ("wh_sheet", "wh_sheet"), [(-1.6, 1.0, 0.16, 0.006)])
    laid_on(p, w, "grease1", -1.62, 1.18, 0.42, on)
    on = sheets(p, w, 1.02, 3, 54, ("x", 2.35), ("wh_sheet", "wh_sheet_new"))
    on = sheets(p, w, 3, 5, 55, ("y", 1.7), ("wh_sheet", "wh_sheet"), [(3.6, 0.9, 0.13, 0.009)])
    on = sheets(p, w, 5, 7, 56, None, ("wh_sheet", "wh_sheet"), [(5.7, 1.2, 0.2, 0.010)])
    laid_on(p, w, "load2", 5.9, 1.05, 0.22, on, 0, 12)
    for x in (-5, -3, 3, 5):
        cover(p, w, x, KICK + 0.016, LINED - 0.066, 3, (2,) if x == 3 else ())
    for a, b in ((-7, -5), (-5, -3), (-3, -1.02), (1.02, 3), (3, 5), (5, 7)):
        kick(p, w, a + 0.002, b - 0.002, 80 + a)
        coping(p, w, a, b)
    for k in range(7):
        x = -7 + 2 * k
        stow(p, w, x, x + 2, 90 + k)
        stringer(p, w, x, x + 2, 4.46)
    for x in (-7 + 0.06, -5, -3, -1, 1, 3, 5, 7 - 0.06):
        rib(p, w, x, LINED, STOWED + 0.001)
    lashing(RAILS[0], w, -6.93, 6.93, 2.80, (-2.1, 2.9))
    # Six pegs, for there were six of them, and what the last one on watch did not take.
    mark(p, w @ at(1.85, 1.62, 0), "pull", 0.15)
    b = w @ at(2.12, 2.02, 0)
    p.box("wh_frame", b @ at(0, 0, 0.006), (0.98, 0.060, 0.012), 0.003)
    for k in range(6):
        c = b @ at(-0.40 + 0.16 * k, 0, 0.012)
        p.pipe("wh_steel", [c @ Vector(v) for v in ((0, 0.010, -0.004), (0, 0.004, 0.038), (0, 0.016, 0.062))], 0.0060, 0.02, 8)
    for x in (-0.47, 0.47):
        head(p, b @ at(x, 0, 0.012), 0.008)
    c = b @ at(0.24, -0.006, 0.046)
    for s, l in ((-1, 0.62), (1, 0.50)):
        band(p, "wh_web", [c @ Vector((s * (0.004 + 0.030 * min(1, t * 2.5)) + 0.008 * math.sin(t * 5), 0.006 - l * t, 0.004 * math.sin(t * 6 + s) - 0.012 * min(1, t * 3))) for t in [k / 10 for k in range(11)]], lambda k: b.to_3x3() @ Vector((0.8, 0, 0.4)), 0.040)


def bunk(p, w):
    """Folded up against the wall and strapped: some lots took three weeks. One sees what it lies on, its two legs, and the edge of a pad worn flat."""
    wide, high = 1.86, 0.62
    p.box("wh_back", w @ at(0, high / 2, 0.060), (wide - 0.03, high - 0.03, 0.006), 0)
    for a, b, c, d in ((0, 0.018, wide, 0.036), (0, high - 0.018, wide, 0.036), (-wide / 2 + 0.018, high / 2, 0.036, high - 0.07), (wide / 2 - 0.018, high / 2, 0.036, high - 0.07), (-0.31, high / 2, 0.036, high - 0.07), (0.31, high / 2, 0.036, high - 0.07)):
        p.box("wh_strip", w @ at(a, b, 0.066), (c, d, 0.026), 0.004)
    p.pipe("wh_pipe", [w @ Vector(q) for q in ((-0.78, 0.055, 0.090), (-0.78, 0.47, 0.090), (0.78, 0.47, 0.090), (0.78, 0.055, 0.090))], 0.0105, 0.05, 9)  # its legs, a loop that swings out
    for x in (-0.78, 0.78):
        p.box("wh_steel", w @ at(x, 0.055, 0.084), (0.050, 0.060, 0.014), 0.002)
    for x in (-0.66, 0.66):  # what it turns on
        p.box("wh_frame", w @ at(x, -0.030, 0.004), (0.090, 0.090, 0.008), 0.002)
        p.lathe("wh_steel", w @ at(x, 0.002, 0.030, 0, 0, 90), [(0, -0.045), (0.011, -0.045), (0.011, 0.045), (0, 0.045)], 10)
        for s in (-1, 1):
            head(p, w @ at(x + s * 0.026, -0.052, 0.008), 0.007)
    rows = []  # the pad, squeezed between it and the wall
    for i in range(25):
        x = (i / 24 - 0.5) * (wide - 0.10)
        up_ = high + 0.030 + 0.016 * rnd(x * 3, 1, 5) - 0.030 * (abs(x) / (wide / 2)) ** 8
        rows.append([w @ Vector((x, y, z)) for y, z in ((high - 0.10, 0.010), (high - 0.10, 0.052), (up_ - 0.012, 0.054), (up_, 0.044), (up_ + 0.002, 0.026), (up_ - 0.010, 0.012))])
    skin(p, "wh_quilt_old", rows, smooth=True)
    for x in (-0.52, 0.52):  # two straps, over it from the wall and made fast below
        band(p, "wh_web", [w @ Vector(q) for q in ((x, high + 0.10, 0.004), (x, high + 0.045, 0.030), (x, high + 0.004, 0.0845), (x, high * 0.5, 0.0850), (x + 0.004, 0.10, 0.0850), (x + 0.010, 0.02, 0.088), (x + 0.012, -0.10, 0.086))], (1, 0, 0), 0.040, 0.004)
        loft(p, "wh_frame", w @ at(x, high * 0.62, 0.084), [(0.056, 0.064, 0.008, 0.0), (0.056, 0.064, 0.008, 0.010)], n=2)
        p.box("wh_steel", w @ at(x, high + 0.105, 0.006), (0.070, 0.040, 0.010), 0.002)


def far(p):
    """The wall the goods' minders sat against: under the window, inside the pen. Along it, x is the house's the other way about."""
    w = at(0, 0, Z, 180)
    kinds = {-7: (None, "wh_sheet"), -5: (("y", 1.21), "wh_sheet"), -3: (None, "wh_sheet"), -1: (("x", 0.1), "wh_sheet"), 1: (None, "wh_sheet"), 3: (None, "wh_sheet"), 5: (("y", 0.74), "wh_sheet_low")}
    backs = []
    for k, (x, (split, m)) in enumerate(kinds.items()):
        on = sheets(p, w, x, x + 2, 101 + k, split, (m, "wh_sheet"), [(x + 1.2, 0.62, 0.22, 0.006)] if k in (2, 3, 4) else [(x + 0.6, 0.5, 0.12, 0.009)], much=0.003)
        kick(p, w, x + 0.002, x + 1.998, 110 + k)
        backs.append(on)
    coping(p, w, -7, 7)
    for x in (-5, -3, -1, 1, 3, 5):
        cover(p, w, x, KICK + 0.016, LINED - 0.066, 4, (5,) if x == 1 else ())
    laid_on(p, w, "backs", -2.0 + 0.1, 0.62, 0.56, backs[2], 0, 8)
    laid_on(p, w, "backs", 2.1, 0.66, 0.56, backs[4], 0, 8)
    bunk(p, w @ at(-4.0, 0.42, 0))
    laid_on(p, w, "fives1", 2.35, 1.62, 0.42, backs[4], 1.0)
    mark(p, w @ at(4.72, 1.55, 0), "bolt", 0.17)
    laid_on(p, w, "grease2", 5.2, 0.95, 0.42, backs[6])


def walls():
    RAILS[:] = [fit.Raw("HouseRails")]
    out = []
    for name, draw in (("HouseWallA", left), ("HouseWallB", right), ("HouseWallC", by_door), ("HouseWallD", far)):
        p = fit.Raw(name)
        draw(p)
        out.append(p)
    return [*out, *RAILS]


# --- far up ---------------------------------------------------------------------------------------------------------------

def upper(name, kind):
    """Two metres of what nobody reached without a hoop: frames, light angles across, and between them bare plate. Where a lamp once hung close a blanket is laced
    over it still, for the plate behind is the ship's own side; the rest were taken down for their cloth."""
    p = fit.Raw(name)
    w = at()
    backing(p, w, -1, 1, STOWED, TOP + 0.02, "wh_back", -DEEP, 0.40, kind + 3)
    rib(p, w, -1, STOWED, TOP, splice=5.62 if kind % 2 else 6.95)
    for y in {0: (6.42, 9.42), 1: (6.42, 9.42), 2: (7.92,), 3: (6.42, 7.92, 9.42), 4: (6.42, 7.92, 9.42), 5: (6.42, 7.92, 9.42)}[kind]:
        stringer(p, w, -1, 1, y)
    if kind == 1:  # one long one
        fit.quilt(p, w, 0.0, 7.92, 1.84, 2.86, 61, tie=0.46, fat=0.075, mat="wh_quilt", z=-0.108, deep=DEEP, fine=2.6)
    if kind == 5:  # the one that has come down
        fit.quilt(p, w, 0.0, 8.67, 1.84, 1.38, 77, tie=0.46, fat=0.070, mat="wh_quilt_old", z=-0.108, deep=DEEP, fine=1.7, fallen=("tl", 1.05), lining="wh_quilt", slack=1.25)
    if kind == 4:
        fit.quilt(p, w, 0.0, 8.67, 1.84, 1.38, 74, tie=0.46, fat=0.070, mat="wh_quilt_old", z=-0.108, deep=DEEP, fine=2.4)
    if kind == 2:  # mended from inside, twice, in two different years
        for x, y, a, b, turn, m in ((-0.30, 5.62, 0.78, 0.56, 1.2, "wh_girder"), (0.42, 7.12, 0.52, 0.70, -0.8, "wh_frame")):
            c = w @ at(x, y, -DEEP + 0.008, 0, 0, turn)
            shell(p, m, c, (a, b, 0.008), 0.035, 0.002)
            for i in range(-1, 2):
                for j in (-1, 1):
                    head(p, c @ at(i * (a / 2 - 0.045), j * (b / 2 - 0.045), 0.004), 0.009)
    if kind == 3:  # up to the lamps
        wires(p, w, 0.30, STOWED + 0.002, TOP, (0, -0.01, 0.01, 0))
    return p
