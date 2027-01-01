"""The Kettle from outside, all of her: a small ship that carried ice, wrapped in cloth, and dead a hundred years.

blender --background --factory-startup --python tools/blender/kettle_out.py -- <work.blend>        then bake.py; see tools/build_skins.sh

What is FIXED, and may not be moved from here (mill_kettle_hull.gd has the solids to all of it, the plays walk and fly by it):
  Where everything lies: from the sill of her hatch, x along her, y up, her hatch looking along +z. Every piece stands at nought. MID = -16.575.
  The names of the pieces of old, which the game asks for: GreatLeaf, GreatLeafOut, GreatLeafTorn, GreatLeafBare, HullHead, HullTrunk, HullTanks, HullWaist, HullHold, HullNeck, HullTent, HullStern, HullRime. HullPorch is new.
  The hatch, and the hole its porch is let into: 3.95 by 3.24 about (0, 1.28), in a wall whose face is at z 1.05 and that is bumped into at z 1.28.
  Her head: x -5 to 5, y -1.35 to 4.15, z 1.05 to -20.5; the mess's window, 2.1 by 1.7 about (0, 1.5) at the back; and the way out of its +x side.
  The long way: x 5 to 34, bumped into at 2.35 either side of MID, y -0.92 to 3.62. Nothing of the outside may stand within 2.15 of MID and y -0.9 to 3.6.
  Its rails: y 2.80, 2.67 to either side of MID, x 5.4 to 33.6. The four tanks: x 6.3 and 20.4, y -4.9, 4.0 to either side, 13.2 long, 3.55 round.
  The waist: x 34 to 53.9, 3.8 either side, y -1 to 4. The fin of the plant on it, x 47.5 to 53.1.
  The hold: x 53.75 to 111, y -7.5 to 9.5, 8.60 to either side; its eight ports, 2.08 by 1.30 at x 61.5 + 14 k, y 1.62; the frames between the leaves
  at x 54.5 + 14 k, out to 2.4 + 0.62 past that, with what is broken of them (BROKEN) and what goes on over her top (OVER); the two tanks up there.
  The great leaves, their hinges and how they turn: kettle_aft.py and mill_aft_room.gd. The wheels and the walks are inside.
  The neck, the twelve ribs of the tent (rib(), and STANDS and RIBS_WHOLE in mill_kettle_hull.gd), the shield, the boom and the engine.
What may be changed is what she is made of, and that is why this was written.

THE KETTLE, FROM OUTSIDE
  For      keeping the sun off water, and stones off people.
  How      a tight can inside, a ring frame round it every two and a half metres, and over the rings cloth: many thin sheets that shine, and one outermost
           that is woven. What sheet meets what is laced, cord through eyelets and over hooks. Where the rings bear from beneath, shallow ribs.
  Holds    the rings hold the cloth. Rails, pipes and cable stand on brackets that go through it to a ring, and it is gathered round each and tied.
           The tanks hang from the rings on struts no thicker than an arm, in threes.
  Mended   the lacing has let go in runs, and there the cloth stands open like the leaves of a book. A patch, here and there, sewn.
  Marks    the side to the sun yellow and stiff and full of holes, the other still white; the tanks pitted; one with a scar where it blew; white grown
           only where a joint leaked, all of it lying away from the sun; the rail bright where a hundred thousand hands ran along it.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
import kettle_aft  # noqa: E402
from dray import fine, ribbon, spots, sweep  # noqa: E402
from aft import kept  # noqa: E402
from fit import lay_over, loom, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bezel, curve, moved, pierced, rounded, shell, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402

MARKS = Path(__file__).resolve().parents[2] / "assets/marks/kettle_out.json"
#: Which pieces share a page, and how many dots that page is across.
PAGES = {
    "near": (4096, ["HullTrunk", "HullPorch"]),
    "body": (2048, ["HullTanks", "HullHead", "HullWaist", "HullRime"]),
    "hard": (2048, ["HullFrame", "HullStern"]),
    "soft": (2048, ["HullHold", "HullNeck", "HullTent"]),
    "leaf": (2048, ["GreatLeaf", "GreatLeafOut", "GreatLeafLoose", "GreatLeafMended", "GreatLeafTorn", "GreatLeafBare"]),
}
MID = -16.575
CLEAR = 2.15  # to either side of that, what is kept clear where the long way goes through
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
#: Towards the sun, as she has lain all this time.
SUN = Vector((-0.225, 0.614, 0.757))
#: What is drawn as cloth (kit/skin.gdshaderinc, HUNG): it has to be told where on its own sheet it is, and how much sun it had.
WOVEN = ("kt_cloth", "kt_sail", "kt_crate", "kt_crate_new", "kt_scrim", "kt_foil", "kt_tape", "kt_lag", "kt_lag_new")


class Raw(fit.Raw):
    """Cut up for its page, cloth is still one cloth: so where a place on it lies on the whole sheet, in metres, is kept where a mark would say what it shows."""

    def lay(self, f, flat):
        super().lay(f, flat)
        for l, q in zip(f.loops, flat):
            l[self.marked].uv = q


def weathered(obs, wide):
    """What the cloth's shader is told corner by corner, once all of her stands: green, how much of the sun it had in a hundred years, square to it 1 and behind
    a tank nought; red, 1 where it was laid flat, so that its seams can be drawn on it, and 0 where it is only gathered round something. That has no sheet of
    its own: it takes the page, `wide` metres by its name."""
    verts, faces = [], []
    for ob in obs:
        if ob.name not in PAGES["leaf"][1]:
            base = len(verts)
            verts += [v.co.copy() for v in ob.data.vertices]
            faces += [[base + i for i in f.vertices] for f in ob.data.polygons]
    tree, turn = BVHTree.FromPolygons(verts, faces), shapes.TO_BLENDER.to_3x3()
    sun = (turn @ SUN).normalized()
    one = sun.orthogonal().normalized()
    two = sun.cross(one)
    ways = [(sun + (one * math.cos(k * 2.4) + two * math.sin(k * 2.4)) * 0.17 * math.sqrt((k + 0.5) / 14)).normalized() for k in range(14)]
    for ob in obs:
        me = ob.data
        kinds, laid, told, paint = [m.name in WOVEN for m in me.materials], me.attributes["laid"].data, me.uv_layers["mark"].uv, me.color_attributes["Color"].data
        page, done = me.uv_layers["page"].uv, set()
        stands = [(v.co.copy(), v.normal.copy()) for v in me.vertices]  # all of them first: after each corner that is written Blender works every normal out again
        for f in me.polygons:
            if not kinds[f.material_index]:
                continue
            flat = laid[f.index].value
            for i, v in zip(f.loop_indices, f.vertices):
                if not flat:
                    told[i].vector = page[i].vector * wide[ob.name]
                if v in done:
                    continue
                done.add(v)
                c, n = stands[v]
                had = sum(max(0.0, w.dot(n)) for w in ways if w.dot(n) > 0 and tree.ray_cast(c + n * 0.03 + w * 0.05, w, 60)[0] is None) / len(ways)
                paint[v].color = (float(flat), had, paint[v].color[2], 1.0)


# --- cloth ------------------------------------------------------------------------------------------------

class Round:
    """What cloth goes round: a tube along `along` from `foot`, its section a `w` by `h` box with corners of `r`. A place on it is (u, s): metres along,
    and metres round, from the lower end of its flat right side, upward first. The right is `along` x up."""

    def __init__(self, foot, along, w, h, r):
        self.foot, self.along, self.right = Vector(foot), Vector(along), Vector(along).cross(Y)
        self.w, self.h, self.r = w, h, r
        a, b, q = w - 2 * r, h - 2 * r, r * math.pi / 2
        self.parts = [(b, None), (q, (a / 2, b / 2, 0)), (a, None), (q, (-a / 2, b / 2, 90)), (b, None), (q, (-a / 2, -b / 2, 180)), (a, None), (q, (a / 2, -b / 2, 270))]
        self.full = sum(p[0] for p in self.parts)

    def flat(self, s):
        """The place on the section and the way it faces there, (right, up) each."""
        s %= self.full
        a, b, r = self.w / 2 - self.r, self.h / 2 - self.r, self.r
        for k, (long, hub) in enumerate(self.parts):
            if s <= long or k == 7:
                if hub:
                    t = math.radians(hub[2] + 90 * s / long)
                    return (hub[0] + r * math.cos(t), hub[1] + r * math.sin(t)), (math.cos(t), math.sin(t))
                return (((self.w / 2, -b + s), (1, 0)), None, ((a - s, self.h / 2), (0, 1)), None, ((-self.w / 2, b - s), (-1, 0)), None, ((-a + s, -self.h / 2), (0, -1)))[k]
            s -= long

    def __call__(self, u, s, out=0.0):
        (x, y), (nx, ny) = self.flat(s)
        return self.foot + self.along * u + self.right * (x + nx * out) + Y * (y + ny * out)

    def way(self, s):
        _, (nx, ny) = self.flat(s)
        return self.right * nx + Y * ny

    def where(self, u, s, out=0.0):
        """A place to put something on it: +z out of it, +x along it."""
        n, m = self.way(s), at().to_3x3()
        up_ = n.cross(self.along)
        m = m.to_4x4()
        for k, axis in enumerate((self.along, up_, n)):
            m.col[k][:3] = axis
        m.col[3][:3] = self(u, s, out)
        return m

    def level(self, y, right=True):
        """How far round it is that high up, on the right or on the left."""
        best = min((abs(self.flat(self.full * k / 2000)[0][1] - (y - self.foot.y)), k) for k in range(2000) if (self.flat(self.full * k / 2000)[0][0] > 0) == right and abs(self.flat(self.full * k / 2000)[1][0]) > 0.02)
        return self.full * best[1] / 2000


class Flat:
    """The same for what is flat: `where` is its middle, looking out along z; (u, s) are its x and y."""

    def __init__(self, where):
        self.m, self.n = where, (where.to_3x3() @ Z).normalized()

    def __call__(self, u, s, out=0.0):
        return self.m @ Vector((u, s, out))

    def way(self, s):
        return self.n

    def where(self, u, s, out=0.0):
        return self.m @ at(u, s, out)


def rough(u, s, seed, long=1.0):
    """How cloth of one breadth lies between what holds it: in long shallow waves along u. Its creases are finer than corners can
    say, and are the skin's (kit/skin.gdshaderinc). About a metre's worth, -1 to 1."""
    q = Vector((seed * 7.31, seed * 3.17, seed * 1.9))
    a = noise.noise(Vector((u * 0.55 / long, s * 1.7, 1)) + q)
    b = noise.noise(Vector((u * 0.9 / long + s * 0.35, s * 3.3, 2)) + q)
    return a * 0.9 + b * 0.35


def spread(a, b, n, close=0.0):
    """n + 1 places from a to b, closer together toward both ends the nearer `close` is to 1."""
    return [a + (b - a) * ((1 - close) * k / n + close * (0.5 - 0.5 * math.cos(math.pi * k / n))) for k in range(n + 1)]


def lay(p, mat, us, ss, spot, there=None, turned=False, hem=None, flat=None):
    """Cloth: spot(u, s) for every one of `us` by `ss`, facing along u x s, or the other way if `turned`. There is none where there(u, s) says so.
    `flat`: where a place on it lies when it is spread out, in metres, if that is not (u, s)."""
    flat = flat or (lambda u, s: (u, s))
    slot, vs = p._slot(mat), {}
    edge = p._slot(hem) if hem else slot

    def vert(i, j):
        if (i, j) not in vs:
            vs[i, j] = p.bm.verts.new(spot(us[i], ss[j]))
        return vs[i, j]

    for j in range(len(ss) - 1):
        for i in range(len(us) - 1):
            if there and not there((us[i] + us[i + 1]) / 2, (ss[j] + ss[j + 1]) / 2):
                continue
            # Always cut along the same diagonal: a sheet and its own back, a few millimetres apart, would else come through one another where cloth is twisted.
            for ring in ([(i, j), (i + 1, j), (i + 1, j + 1)], [(i, j), (i + 1, j + 1), (i, j + 1)]):
                if turned:
                    ring.reverse()
                f = p.bm.faces.new([vert(*q) for q in ring])
                f.material_index, f.smooth = edge if hem and i in (0, len(us) - 2) else slot, True
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + f.normal))
                p.lay(f, [((-1 if turned else 1) * q[0], q[1]) for q in (flat(us[a], ss[b]) for a, b in ring)])
    return vs


def bolt(p, where, r=0.012, mat="kt_steel"):
    """A nut on its washer, standing along y: for where nobody's nose comes, and there are hundreds."""
    p.lathe(mat, where, [(r * 1.8, 0), (r * 1.1, r * 0.35), (r * 1.05, r * 1.3), (0, r * 1.45)], 5)


def eyelet(p, m, r=0.011):
    """A brass ring let into cloth, facing +z."""
    p.lathe("kt_brass", m @ at(0, 0, 0.0, 0, FACE), [(r * 1.8, 0.0), (r * 1.4, 0.0045), (r * 0.9, -0.002)], 7)


def laced(p, ends, pitch=0.16, seed=1, gone=None, mat="kt_cord"):
    """Cord to and fro between two hems. `ends(k, side)`, k = 0, 1, 2 ... and side -1 or 1, gives a place to put an eyelet, +y toward the other hem. Every one of
    them has its eyelet; the cord is there but for where gone(k) says."""
    q, line, k = random.Random(seed), [], 0
    while True:
        a = ends(k, -1 if k % 2 else 1)
        if a is None:
            break
        eyelet(p, a)
        if gone and gone(k):
            if len(line) > 2:
                line.append(line[-1] + (line[-1] - line[-2]) * 0.35 + (a.to_3x3() @ Vector((0.02, -0.03, 0.05))))  # and here it broke
                p.pipe(mat, line, 0.0055, 0.012, 5)
            line = []
        else:
            c = a @ Vector((q.uniform(-0.002, 0.002), 0.0, 0.006))
            line.append(c)
        k += 1
    if len(line) > 1:
        p.pipe(mat, line, 0.0055, 0.012, 5)


def gathered(p, m, r, wide=0.05, mat="kt_cloth"):
    """What comes through the cloth has it gathered round it like a sleeve and tied: m stands where it does, +z out."""
    n = 14
    rings = []
    for k, (rad, out) in enumerate(((r + wide * 1.8, -0.006), (r + wide, 0.004), (r + 0.014, 0.022), (r + 0.004, 0.046), (r + 0.005, 0.052), (r + 0.016, 0.072), (r + 0.012, 0.078), (r, 0.070))):
        rings.append([m @ Vector(((rad + (0.10 * wide * math.cos(t * math.pi)) * (k in (1, 2, 5, 6))) * math.cos(t * math.tau / n), (rad + (0.10 * wide * math.cos(t * math.pi)) * (k in (1, 2, 5, 6))) * math.sin(t * math.tau / n), out)) for t in range(n)])
    skin(p, mat, rings, ends=False)
    p.lathe("kt_cord", m @ at(0, 0, 0.049, 0, FACE), [(r + 0.004, -0.005), (r + 0.010, -0.003), (r + 0.010, 0.003), (r + 0.004, 0.005)], 10)


def strap(p, spot, ss, half, on, mat="kt_tape"):
    """A woven strap lying on whatever spot(v, off) says it lies on: v along it, `off` to either side; `on` knows which way is out."""
    slot = p._slot(mat)
    vs = [[p.bm.verts.new(spot(v, d)) for d in (-half, half)] for v in ss]
    for k, ((a, b), (c, d)) in enumerate(zip(vs, vs[1:])):
        f = p.bm.faces.new((a, b, d, c))
        f.material_index, f.smooth = slot, True
        p.lay(f, [(-half, ss[k]), (half, ss[k]), (half, ss[k + 1]), (-half, ss[k + 1])])
        p.inward.append((f, f.calc_center_median() + on.way((ss[k] + ss[k + 1]) / 2)))


def rod(p, mat, a, b, r, sides=9, eye=7):
    """A strut with a fork at each end, of `eye` sides: it is pinned, so that it is only ever pulled or pushed."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    p.tube(mat, a + way * r * 2.0, b - way * r * 2.0, r, sides)
    for c, d in ((a, way), (b, -way)):
        p.lathe("kt_steel", aim(c, c + d * 0.01), [(0, -r * 0.6), (r * 0.62, -r * 0.6), (r * 0.62, r * 1.7), (r * 1.18, r * 2.2), (r * 1.18, r * 3.8), (r, r * 4.0)], eye)


def band(p, mat, on, u, prof, around=88, skip=None):
    """A ring rolled to go round `on` at u: `prof` of (along, how far out)."""
    ss = [on.full * k / around for k in range(around + 1)]
    far = [0.0]
    for a, b in zip(prof, prof[1:]):
        far.append(far[-1] + math.dist(a, b))
    slot = p._slot(mat)
    for i in range(len(prof) - 1):  # each of its faces by itself, so that its edges are edges
        rows = [[p.bm.verts.new(on(u + prof[j][0], s, prof[j][1])) for s in ss[:-1]] for j in (i, i + 1)]
        to = (prof[i][1] - prof[i + 1][1], prof[i + 1][0] - prof[i][0])
        for k in range(around):
            if skip and skip(ss[k]):
                continue
            q = (k + 1) % around
            f = p.bm.faces.new((rows[0][k], rows[1][k], rows[1][q], rows[0][q]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [(far[i], ss[k]), (far[i + 1], ss[k]), (far[i + 1], ss[k + 1]), (far[i], ss[k + 1])])
            p.inward.append((f, f.calc_center_median() + on.along * to[0] + on.way((ss[k] + ss[k + 1]) / 2) * to[1]))


def lid(p, m, w=0.86, h=1.10, name="", tree=None):
    """What a body gets in by, from outside: a casting bolted down round the hole, a lid that is dished in, a wheel, hinges at one side, a grab to either hand."""
    pierced(p, "kt_alu", m, rounded(w + 0.30, h + 0.30, 0.26, 6), [rounded(w + 0.014, h + 0.014, 0.18, 6)], 0.10, 0.008)
    shell(p, "kt_ochre", m @ at(0, 0, 0.030), (w, h, 0.050), 0.17, 0.008)  # as every way in is on her
    shell(p, "kt_ochre", m @ at(0, 0, 0.062), (w - 0.24, h - 0.24, 0.016), 0.11, 0.006)
    q = rounded(w + 0.17, h + 0.17, 0.22, 5)
    for (a, b), _ in spots([*q, q[0]], 0.155):
        bolt(p, m @ at(a, b, 0.050, 0, FACE), 0.011, "kt_steel")
    p.pipe("kt_red", [m @ Vector((0.17 * math.cos(t * math.tau / 20), 0.17 * math.sin(t * math.tau / 20), 0.17)) for t in range(21)], 0.012, 0.0, 7)
    for t in range(3):
        p.tube("kt_red", m @ Vector((0, 0, 0.150)), m @ Vector((0.165 * math.cos(t * math.tau / 3 + 0.4), 0.165 * math.sin(t * math.tau / 3 + 0.4), 0.168)), 0.009, 6)
    p.lathe("kt_steel", m @ at(0, 0, 0.066, 0, FACE), [(0.060, 0), (0.060, 0.014), (0.028, 0.020), (0.024, 0.100), (0, 0.104)], 14)
    for a in (-1, 1):
        p.tube("kt_steel", m @ Vector((-w / 2 - 0.01, a * 0.30 - 0.07, 0.066)), m @ Vector((-w / 2 - 0.01, a * 0.30 + 0.07, 0.066)), 0.016, 8)
        fit.grab_rail(p, m @ at(a * (w / 2 + 0.34), 0, -0.02, 0, 0, 90), 0.62, "kt_ochre", 0.095)
    if name:
        mark(p, m @ at(0, 0.36 * h / 1.10, 0.071), name, 0.12, laid=True)


def clamped(p, spots_, many, seed, wide, mat=("kt_cable", "kt_cable", "kt_cable_pale")):
    """A lot of cable, led over places to put a clamp, each with +z out of what it lies on and +y along the way it goes."""
    line = []
    for a, b in zip(spots_, spots_[1:]):
        line += [a @ Vector((0, 0, 0.034)), (a @ Vector((0, 0, 0.030))).lerp(b @ Vector((0, 0, 0.030)), 0.5)]
    loom(p, [*line, spots_[-1] @ Vector((0, 0, 0.034))], many, seed, wide, (0.010, 0.020), mat, 0.62, 0.0, 6, 0.40)
    for m in spots_:
        p.box("kt_steel", m @ at(0, 0, 0.060), (wide * 1.6 + 0.06, 0.034, 0.005), 0.001)
        for a in (-1, 1):
            p.box("kt_steel", m @ at(a * (wide * 0.8 + 0.028), 0, 0.028), (0.005, 0.034, 0.064), 0)
            p.box("kt_steel", m @ at(a * (wide * 0.8 + 0.050), 0, 0.0025), (0.044, 0.034, 0.005), 0)
            bolt(p, m @ at(a * (wide * 0.8 + 0.054), 0, 0.005, 0, FACE), 0.008, "kt_steel")


def gland(p, m, r):
    """Where a cable or a pipe as thick as r goes in: +z out."""
    p.lathe("kt_steel", m @ at(0, 0, 0, 0, FACE), [(r + 0.040, -0.004), (r + 0.040, 0.010), (r + 0.018, 0.016), (r + 0.016, 0.050), (r + 0.003, 0.062)], 12)


def turned_back(on, lo, much, u, s, out, back=0.0, bow=0.42, k=0):
    """Where a place on cloth lies whose hem, at `lo`, has let go: for `much` metres from there it has come away and curls back over itself. `on`: what it
    lies on; `out(u, s)`: how far off that. `back`: so far behind its face."""
    far = much - (s - lo)
    if far <= 0 or s < lo:
        return on(u, s, out(u, s) - back)
    c, n = on(u, lo + much, 0), on.way(lo + much)
    down = (on(u, lo + much - 0.05) - on(u, lo + much + 0.05)).normalized()
    turn = min(far / bow, 2.35)
    rest = max(0.0, far - turn * bow)
    wave = 0.030 * math.sin(u * 7.0 + k) * min(1.0, far * 2.5) + 0.05 * noise.noise(Vector((u * 1.4, far * 2, k + 9))) * min(1.0, far * 2)
    c = c + down * (bow * math.sin(turn) + rest * math.cos(turn)) + n * (out(u, lo + much) + bow * (1 - math.cos(turn)) + rest * math.sin(turn) + wave)
    return c - (n * math.cos(turn) - down * math.sin(turn)) * back


GAP = 0.040


def fray(p, mat, us, hem, many, least, most, wide=0.011, seed=0, sag=0.5):
    """What is left along a torn edge: threads of it and narrow strips, stiff now, each going on a little way as it hung last. `hem(u)`: a place on the edge,
    and one a little way back in the cloth."""
    r = random.Random(seed * 13 + 5)
    for _ in range(many):
        i, t = r.randrange(len(us) - 1), r.random()
        u = us[i] + (us[i + 1] - us[i]) * t
        (c, back), (d, _) = hem(u), hem(u + 0.02)
        way, side = (c - back).normalized(), (d - c).normalized()
        out = side.cross(way).normalized()
        long, w = least + (most - least) * r.random() ** 2, wide * r.uniform(0.4, 1.9)
        lean, bend, turn = r.uniform(-0.7, 0.7), r.uniform(-1, 1) * sag, r.uniform(-0.9, 0.9)
        rows = []
        for k in range(4):
            q = k / 3
            e = (side * math.cos(turn * q) + out * math.sin(turn * q)) * w * (1 - 0.75 * q)
            m = c - way * 0.012 + (way + side * lean * q) * long * q + out * bend * long * q * q
            rows.append((m - e, m + e))
        for turned in (False, True):
            lay(p, mat, [0, 1], [0, 1, 2, 3], lambda i, j: rows[j][i] + out * (0.0012 if turned else 0.0), None, turned, flat=lambda i, j: (i * w * 2, j * long / 3))


class Wrapped:
    """A round of rings with cloth on it, laced along one line: `seam` metres round. `opened`: between which rings the lacing has let go, and how far
    the cloth has come away there. `gone`: other runs of the cord that are missing: (bay, first eyelet, last)."""

    def __init__(self, on, rings, seam, opened=None, gone=(), sag=0.034, rough_=0.024):
        self.on, self.rings, self.seam, self.opened, self.gone, self.sag, self.rough = on, rings, seam, opened or {}, gone, sag, rough_

    def off(self, u, s, seed):
        """How far off the rings the outermost sheet lies."""
        full, x = self.on.full, self.rings
        k = max(0, min(len(x) - 2, next((i for i, q in enumerate(x) if q > u), len(x)) - 1))
        a, b = x[k], x[k + 1]
        d = min(abs(u - a), abs(u - b))
        hang = math.sin(math.pi * min(1.0, max(0.0, (u - a) / (b - a))))
        v = min((s - self.seam) % full, (self.seam - s) % full)
        q = 0.030 / (1 + (d / 0.085) ** 2) - hang * (self.sag + self.sag * 0.6 * noise.noise(Vector((seed * 5.1, s * 0.5, 7)))) + rough(u, s, seed, 1.6) * self.rough * hang ** 0.6
        return q + 0.0100 * math.cos(math.tau * (u - a) / 0.32) * math.exp(-v / 0.13) * min(1.0, d / 0.1)

    def cloth(self, p, bays, around=104, there=None, cuts=(), rows=12):
        """The cloth of these bays, what is under it, and its lacing. `there`, `cuts`: see lay; places (u, s) that have to be corners of it."""
        on, full, seam = self.on, self.on.full, self.seam
        for k in bays:
            a, b = self.rings[k], self.rings[k + 1]
            wide = self.opened.get(k, 0.0)
            us = spread(a, b, 24 if wide else rows, 0.62)
            for c, _ in cuts:
                if a < c < b:
                    us[min(range(1, len(us) - 1), key=lambda i: abs(us[i] - c))] = c
            lo, hi = seam + GAP, seam + full - GAP
            ss = [lo, lo + 0.02, *(lo + 0.02 + (hi - lo - 0.04) * n / around for n in range(1, around)), hi - 0.02, hi]
            for _, c in cuts:
                c = seam + (c - seam) % full
                ss[min(range(2, len(ss) - 2), key=lambda i: abs(ss[i] - c))] = c
            loose = lambda u: wide * max(0.0, math.sin(math.pi * (u - a) / (b - a))) ** 0.55 * (1 + 0.22 * noise.noise(Vector((u * 2.1, k, 5))))

            def lie(u, s, back=0.0, deep=0.0, share=1.0, bow=0.42):
                """Its lower hem's side stays where it was, the upper is drawn back like a page."""
                hem = 0.012 if s < lo + 0.012 or s > hi - 0.012 else 0.0
                return turned_back(on, lo, loose(u) * share, u, s, lambda u, s: self.off(u, s, k) - deep - hem, back, bow, k)

            lay(p, "kt_cloth", us, ss, lie, there)
            if wide:  # its back shines, and under it sheet on sheet, each come away a little less
                near = [s for s in ss if s < lo + wide * 1.5]
                lay(p, "kt_foil", us, near, lambda u, s: lie(u, s, 0.004), turned=True)
                for n, share in enumerate((0.86, 0.74, 0.48, 0.40, 0.18)):
                    page = lambda u, s, back=0.0, n=n, share=share: lie(u, s, back, 0.012 + 0.009 * n, min(0.94, share * (1 + 0.30 * noise.noise(Vector((u * 1.5, n * 3.7, k))) + 0.07 * noise.noise(Vector((u * 6, n * 3.0, k))))), 0.42 * share)
                    hem_ = lambda u, page=page: (page(u, lo), page(u, lo + 0.03))
                    fray(p, "kt_foil" if n % 2 else "kt_scrim", us[3:-3], hem_, 7, 0.02, 0.06, seed=k * 9 + n)
                    lay(p, "kt_foil" if n % 2 else "kt_scrim", us, near, page)
                    lay(p, "kt_foil", us, near, lambda u, s: page(u, s, 0.003), turned=True)
                fray(p, "kt_cloth", us[3:-3], lambda u: (lie(u, lo), lie(u, lo + 0.03)), 26, 0.02, 0.11, 0.006, seed=k)
            # What shows in the lacing, and where it is open: the next sheet, that shines.
            m = 17 if wide else 7
            crushed = lambda u, s: on(u, s, self.off(u, s, k) - (0.066 if wide else 0.030) + 0.012 * noise.noise(Vector((u * 5, s * 5, k))) + 0.008 * noise.noise(Vector((u * 13, s * 13, k))))
            lay(p, "kt_foil", spread(a, b, 22), [seam - 0.22 + (wide * 1.35 + 0.44) * n / (m - 1) for n in range(m)], crushed)
            many = int((b - a) / 0.115)

            def eye(n, side):  # every other eyelet is in the lower hem
                if n >= many:
                    return None
                return on_cloth(lie, on, a + (n + 0.5) * (b - a) / many, hi - 0.030 if side < 0 else lo + 0.030, side > 0)
            lost = [(q[1], q[2]) for q in self.gone if q[0] == k]
            laced(p, eye, seed=k, gone=(lambda n: 1 <= n <= many - 2) if wide else (lambda n: any(q <= n <= r for q, r in lost)))

    def straps(self, p, rings, end=0.04, around=96, studs=26, skip=None):
        """Over each ring a strap, a stud wherever somebody could reach, and its two ends drawn together over the lacing."""
        on, full, seam = self.on, self.on.full, self.seam
        for k in rings:
            u = min(max(self.rings[k], self.rings[0] + end), self.rings[-1] - end)
            over = lambda s, d: on(u + d, s, self.off(u, s, k) + 0.006 - 0.004 * abs(d) / 0.035)
            runs = [[]]
            for s in (seam + 0.06 + (full - 0.12) * n / around for n in range(around + 1)):
                if skip and skip(u, s):
                    runs.append([])
                else:
                    runs[-1].append(s)
            for ss in runs:
                if len(ss) > 1:
                    strap(p, over, ss, 0.034, on)
            for n in range(studs):
                s = seam + 0.16 + (full - 0.32) * n / (studs - 1)
                if not (skip and skip(u, s)):
                    p.lathe("kt_steel", on.where(u, s, self.off(u, s, k) + 0.005) @ at(0, 0, 0, 0, FACE), [(0.016, 0), (0.012, 0.006), (0, 0.008)], 7)
            # What the lacing of two breadths leaves open between them: there one sees the ring itself.
            shell(p, "kt_alu", on.where(u, seam, self.off(u, seam, k) - 0.055), (0.090, 0.340, 0.012), 0.012, 0.003)
            for s in (seam + 0.075, seam + full - 0.075):
                shell(p, "kt_steel", on.where(u, s, self.off(u, s, k) + 0.010), (0.080, 0.050, 0.008), 0.010, 0.002)


def on_cloth(lie, on, u, s, down):
    """A place for an eyelet on cloth that lies as lie(u, s) says: +z out of it, +y to where s is less if `down`, or else more."""
    c, x, y = lie(u, s), lie(u + 0.01, s), lie(u, s + 0.01)
    n = (x - c).cross(y - c).normalized()
    x = (x - c).normalized() * (-1 if down else 1)
    m = at()
    for q, axis in enumerate((x, n.cross(x), n)):
        m.col[q][:3] = axis
    m.col[3][:3] = c + n * 0.001
    return m


# --- the long way ----------------------------------------------------------------------------------------------

WAY0, WAY1, WAYS = 5.0, 34.0, 12
STEP = (WAY1 - WAY0) / WAYS
LONG = Round((0, 1.35, MID), X, 4.56, 4.46, 1.25)
RINGS = [WAY0 + k * STEP for k in range(WAYS + 1)]
#: Laced up its right side; and between which rings that has let go.
WAY = Wrapped(LONG, RINGS, 0.42, {4: 1.25, 5: 0.80}, ((9, 9, 12), (1, 5, 6)))
long_cloth = WAY.off


def trunk():
    """The long way: a can in twelve rings, wrapped."""
    p, bays = Raw("HullTrunk"), range(WAYS)
    WAY.cloth(p, bays)
    WAY.straps(p, range(WAYS + 1))
    for k, x in enumerate(RINGS):
        rail_foot(p, x, k)
    long_things(p, bays)
    return p.done()


RAIL_Y, RAIL_Z = 2.80, 2.67  # from MID


def rail_foot(p, x, k):
    """What the two rails stand on: on every ring two legs through the cloth, and a clamp."""
    x = min(max(x, 5.4), 33.6)
    for s in (1, -1):
        c = Vector((x, RAIL_Y, MID + s * RAIL_Z))
        for y in (2.36, 3.10):
            g = LONG.level(y, s > 0)
            m = LONG.where(x, g, long_cloth(x, g, k) + 0.002)
            shell(p, "kt_alu", m @ at(0, 0, 0.004), (0.13, 0.10, 0.010), 0.018, 0.003)
            for a in (-0.046, 0.046):
                bolt(p, m @ at(a, 0, 0.009, 0, FACE), 0.008, "kt_steel")
            p.tube("kt_alu", m @ Vector((0, 0, 0.0)), c, 0.013, 8)
        p.box("kt_alu", at(*c), (0.075, 0.066, 0.066), 0.010)
        p.box("kt_alu", at(c.x, c.y, c.z + s * 0.036), (0.050, 0.094, 0.012), 0.003)
        for a in (-0.034, 0.034):
            bolt(p, at(c.x, c.y + a, c.z + s * 0.042, 0, FACE if s > 0 else -FACE), 0.006, "kt_steel")


def long_things(p, bays):
    """All that runs along it: a rail either side, and on its back one pipe and one lot of cable in a tray of brackets."""
    x0, x1 = RINGS[min(bays)], RINGS[max(bays) + 1]
    a, b = max(x0, 5.4) - 0.06, min(x1, 33.6) + 0.06
    for s in (1, -1):
        y, z = RAIL_Y, MID + s * RAIL_Z
        p.tube("kt_rail", (a, y, z), (b, y, z), 0.0215, 14)
        for x in (a, b):
            p.lathe("kt_steel", at(x, y, z, 0, 0, 90 if x == b else -90) @ at(0, 0, 0, 0, 0, 180), [(0, -0.012), (0.018, -0.010), (0.024, 0.0), (0.024, 0.012), (0.0215, 0.014)], 12)
        for x in (a, b):  # where two lengths of it meet, on a ring: a sleeve over both
            if 6.0 < x < 33.0:
                p.lathe("kt_steel", at(x, y, z, 0, 0, 90), [(0.0215, -0.13), (0.0275, -0.125), (0.0275, 0.125), (0.0215, 0.13)], 14)
    top = 1.35 + 4.46 / 2
    for k in range(min(bays), max(bays) + 2):  # over each ring a bearer on two feet; and one between, on none but the pipe
        x = min(max(RINGS[k] + 0.11, 5.2), 33.8)
        for z in (-0.52, 0.52):
            m = at(x, top + 0.012, MID + z, 0, -90)
            shell(p, "kt_alu", m, (0.11, 0.13, 0.010), 0.016, 0.003)
            for d in (-0.042, 0.042):
                bolt(p, m @ at(0, d, 0.005, 0, FACE), 0.008, "kt_steel")
            p.box("kt_alu", at(x, top + 0.075, MID + z), (0.044, 0.13, 0.030), 0.004)
        p.box("kt_alu", at(x, top + 0.145, MID), (0.050, 0.034, 1.16), 0.005)
    y = top + 0.162
    x0, x1 = max(x0, 5.0), min(x1, 34.0)
    # The pipe, wrapped, and its wrapping taped at every length; a clamp on each bearer.
    r, z = 0.105, MID - 0.27
    n = round((x1 - x0) / 1.21)
    for k in range(n):
        c0, c1 = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        p.tube("kt_lag" if k % 7 != 3 else "kt_lag_new", (c0, y + r, z), (c1, y + r, z), r + (0.004 if k % 7 == 3 else 0.0), 20)
        p.lathe("kt_tape", at(c1 - 0.02, y + r, z, 0, 0, 90), [(r, -0.036), (r + 0.007, -0.034), (r + 0.007, 0.034), (r, 0.036)], 18)
    for k in range(min(bays), max(bays) + 2):
        x = min(max(RINGS[k] + 0.11, 5.2), 33.8)
        p.lathe("kt_steel", at(x, y + r, z, 0, 0, 90), [(r, -0.016), (r + 0.009, -0.016), (r + 0.009, 0.016), (r, 0.016)], 18)
        for d in (-1, 1):
            p.box("kt_steel", at(x, y + 0.006, z + d * (r + 0.022)), (0.034, 0.012, 0.050), 0.002)
        p.box("kt_steel", at(x, y + 0.055, MID + 0.27), (0.036, 0.008, 0.30), 0.002)  # and over the cable a strip
        for d in (-1, 1):
            p.box("kt_steel", at(x, y + 0.026, MID + 0.27 + d * 0.146), (0.036, 0.060, 0.008), 0.002)
    loom(p, [(q, y + 0.024 + (0.0 if k % 2 else -0.012), MID + 0.27 + (0.018 if k % 4 == 1 else -0.012 if k % 4 == 3 else 0.0)) for k, q in enumerate(spread(x0, x1, max(4, round((x1 - x0) / 1.2))))], 9, 5, 0.085, (0.008, 0.021), ("kt_cable", "kt_cable", "kt_cable_pale"), 0.62, 0.0, 7, 0.40)
    for k, s in ((3, 1.30), (8, 1.30)):
        if k in bays:
            hand_hatch(p, LONG.where(RINGS[k] + STEP * 0.52, s, 0.0), "hatch%d" % k)
    if 4 in bays or 5 in bays:
        sledge(p, at(15.55, RAIL_Y, MID + RAIL_Z))


def hand_hatch(p, m, name):
    """A lid to get at what is under the cloth: a frame that goes through it to the can, the cloth held under its rim by a strip, two catches."""
    w, h = 0.66, 0.50
    pierced(p, "kt_alu", m @ at(0, 0, 0.012), rounded(w + 0.15, h + 0.15, 0.085, 5), [rounded(w + 0.012, h + 0.012, 0.055, 5)], 0.060, 0.005)
    shell(p, "kt_plate", m @ at(0, 0, 0.024), (w, h, 0.034), 0.050, 0.006)
    shell(p, "kt_plate", m @ at(0, 0, 0.044), (w - 0.16, h - 0.16, 0.012), 0.040, 0.005)
    for t in range(18):
        q = rounded(w + 0.085, h + 0.085, 0.07, 5)
        c = q[int(t * len(q) / 18)]
        bolt(p, m @ at(c[0], c[1], 0.042, 0, FACE), 0.0065, "kt_steel")
    for a in (-1, 1):  # catches: a quarter turn each
        c = m @ at(a * (w / 2 - 0.055), -0.01, 0.040, 0, 0, 90 if a < 0 else 62)
        p.lathe("kt_steel", c @ at(0, 0, 0, 0, FACE), [(0.030, 0), (0.030, 0.006), (0.020, 0.010), (0, 0.010)], 14)
        p.box("kt_red", c @ at(0, 0, 0.018), (0.086, 0.020, 0.014), 0.004)
    for a in (-1, 1):  # hinges
        p.tube("kt_steel", m @ Vector((a * 0.19 - 0.05, h / 2 + 0.012, 0.046)), m @ Vector((a * 0.19 + 0.05, h / 2 + 0.012, 0.046)), 0.010, 10)
    fit.grab_rail(p, m @ at(0, -h / 2 - 0.20, 0.0), 0.42, "kt_ochre", 0.080)
    mark(p, m @ at(0, 0.055, 0.052), name, 0.11, laid=True)


def sledge(p, m):
    """What was hauled along the rail with a load on it: a plate on four grooved wheels, a hook, a strap. Somebody let go of it here."""
    for x in (-0.24, 0.24):
        for y in (-0.047, 0.047):
            w = m @ at(x, y, 0.0, 0, FACE)
            p.lathe("kt_black", w, [(0, -0.020), (0.032, -0.020), (0.032, -0.014), (0.0245, 0.0), (0.032, 0.014), (0.032, 0.020), (0, 0.020)], 16)
            p.lathe("kt_steel", w, [(0.009, 0.018), (0.009, 0.062), (0, 0.062)], 8)
    pierced(p, "kt_ochre", m @ at(0, 0, 0.046), rounded(0.66, 0.24, 0.035, 4), [moved(rounded(0.11, 0.045, 0.02, 4), x, 0.0) for x in (-0.09, 0.09)], 0.010, 0.002)
    for x in (-0.24, 0.24):
        for y in (-0.047, 0.047):
            bolt(p, m @ at(x, y, 0.051, 0, FACE), 0.009, "kt_steel")
    p.pipe("kt_steel", [m @ Vector(v) for v in ((-0.28, -0.090, 0.051), (-0.28, -0.090, 0.120), (0.28, -0.090, 0.120), (0.28, -0.090, 0.051))], 0.0095, 0.03, 8)
    # The strap hangs as it was left, which out here is any way at all.
    line = [m @ Vector(v) for v in ((0.05, -0.090, 0.120), (0.08, -0.16, 0.16), (0.16, -0.27, 0.15), (0.20, -0.42, 0.21), (0.11, -0.55, 0.25), (0.02, -0.52, 0.31), (0.06, -0.40, 0.33))]
    pts = curve(line, 0.03)
    rows, half = [], 0.021
    for k, c in enumerate(pts):
        way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        side = way.cross(Vector((0.3, 0.2, 1.0))).normalized()
        n = way.cross(side)
        rows.append([c + side * half + n * 0.0015, c + side * half - n * 0.0015, c - side * half - n * 0.0015, c - side * half + n * 0.0015])
    skin(p, "kt_strap", rows)
    c = pts[-1]
    p.pipe("kt_steel", [c, c + Vector((0.0, 0.035, 0.01)), c + Vector((0.030, 0.075, 0.012)), c + Vector((0.012, 0.115, 0.012)), c + Vector((-0.026, 0.100, 0.012)), c + Vector((-0.028, 0.072, 0.012))], 0.0075, 0.02, 8)


# --- the tanks ---------------------------------------------------------------------------------------------------

TANK_R, TANK_LONG, DOME = 3.55, 13.2, 1.9


def barrel(p, mat, x, y, z, long, rad, dome, sides=72, welds=(0.5,), way=1, hoops=()):
    """A tank along x: a round of plate, a dome welded on at either end, and no more than that. The ends are drawn out of one sheet."""
    n = 12
    prof = [(rad * math.sin(t * math.pi / 2 / n) ** 0.86 if t else 0.0, dome * (1 - math.cos(t * math.pi / 2 / n))) for t in range(n + 1)]
    turn = lambda k: (math.cos(k * math.tau / sides), math.sin(k * math.tau / sides))
    m = at(x, y, z, 90, FACE)
    cuts, step = [dome + (long - 2 * dome) * k / 4 for k in range(5)], rad * math.tau / sides
    slot = p._slot(mat)

    def face(vs, flat, out):
        f = p.bm.faces.new(vs)
        f.material_index, f.smooth = slot, True
        p.lay(f, flat)
        p.inward.append((f, out))

    ring = lambda r, h: [p.bm.verts.new(m @ Vector((r * c, h, r * s))) for c, s in map(turn, range(sides))]
    body = [ring(rad, h) for h in cuts]
    six = sides // 6 + 1  # rolled out of six lengths of plate
    for a, b, ha, hb in zip(body, body[1:], cuts, cuts[1:]):
        for k in range(sides):
            j, col = (k + 1) % sides, k // six
            c = m @ Vector((turn(k)[0] * rad * 2, ha, turn(k)[1] * rad * 2))
            u = (k - col * six) * step
            face((a[k], a[j], b[j], b[k]), [(u + col * 50, ha), (u + step + col * 50, ha), (u + step + col * 50, hb), (u + col * 50, hb)], c)
    for end, rim in ((0, body[0]), (1, body[-1])):
        rows = [ring(r, long - h if end else h) for r, h in prof[1:-1]] + [rim]
        far, was = [0.0], prof[0]
        for q in prof[1:]:
            far.append(far[-1] + math.dist(q, was))
            was = q
        tip = p.bm.verts.new(m @ Vector((0, long if end else 0, 0)))
        out = m @ Vector((0, (long + 9) if end else -9, 0))
        on = lambda k, j: (far[j] * turn(k)[0] + 20 * end, far[j] * turn(k)[1])
        for k in range(sides):
            i = (k + 1) % sides
            face((tip, rows[0][k], rows[0][i]), [(20 * end, 0), on(k, 1), on(i, 1)], out)
            for j in range(len(rows) - 1):
                c = rows[j][k].co + (rows[j][k].co - (m @ Vector((0, long / 2, 0)))) * 0.2
                face((rows[j][k], rows[j + 1][k], rows[j + 1][i], rows[j][i]), [on(k, j + 1), on(k, j + 2), on(i, j + 2), on(i, j + 1)], c)
    for t in (dome, *(dome + (long - 2 * dome) * w for w in welds), long - dome):
        p.lathe("kt_weld", m @ at(0, t, 0), [(rad - 0.002, -0.026), (rad + 0.011, -0.008), (rad + 0.011, 0.008), (rad - 0.002, 0.026)], sides)
    # Along it too, where each round of plate was shut: never two of them in one line.
    joins = (dome, *(dome + (long - 2 * dome) * w for w in welds), long - dome)
    for i, (t0, t1) in enumerate(zip(joins, joins[1:])):
        for k in range(3):
            q = m @ at(0, 0, 0, 0 if way > 0 else 180) @ at(0, 0, 0, 120 * k + 38 + 57 * i)
            skin(p, "kt_weld", [[q @ Vector((rad * math.cos(d / rad) + o, t, rad * math.sin(d / rad))) for d, o in ((-0.024, -0.004), (-0.014, 0.006), (0.0, 0.011), (0.014, 0.006), (0.024, -0.004))] for t in (t0, t1)], ends=False)
    # It hangs in two hoops, of the metal as it came: each drawn up by a pair of screws.
    for t in hoops:
        p.lathe("kt_alu", m @ at(0, t, 0), [(rad - 0.002, -0.110), (rad + 0.018, -0.110), (rad + 0.018, 0.110), (rad - 0.002, 0.110)], sides)
    for t, s in ((-0.004, -1), (long + 0.004, 1)):  # the middle of each dome is a plate, where the liner was drawn in
        r = 0.095 * rad
        p.lathe("kt_alu", m @ at(0, t, 0), [(r, -0.05 * s), (r, 0.010 * s), (r - 0.02, 0.018 * s), (0.11, 0.018 * s), (0.11, 0.07 * s), (0.09, 0.08 * s), (0, 0.08 * s)][::s], 30)
        for k in range(12):
            bolt(p, m @ at(0, t + 0.018 * s, 0, k * 30 + 9) @ at(r - 0.055, 0, 0, 0, 0 if s > 0 else 180), 0.013, "kt_steel")


def on_tank(c, deg, u, out=0.0, rad=TANK_R):
    """A place on a tank lying along x whose near end is at c: `deg` up from level on its +z side, u along; +z out of it, +x along her."""
    a = math.radians(deg)
    n = Vector((0, math.sin(a), math.cos(a)))
    m = at().copy()
    for k, axis in enumerate((X, n.cross(X), n)):
        m.col[k][:3] = axis
    m.col[3][:3] = Vector(c) + X * u + n * (rad + out)
    return m


def lug(p, m, w=0.30, h=0.22):
    """What is welded to a tank so that a strut can be pinned to it: a plate the shape of the tank, and an ear."""
    shell(p, "kt_weld", m @ at(0, 0, 0.004), (w, h, 0.022), 0.05, 0.007)
    for d in (-0.030, 0.030):
        pierced(p, "kt_alu", m @ at(0, 0, 0.055, 90 if False else 0, 0, 0) @ at(0, d, 0, 0, FACE), [(-0.085, -0.055), (0.085, -0.055), (0.050, 0.035), (0.034, 0.052), (-0.034, 0.052), (-0.050, 0.035)][::-1], [], 0.012, 0.002)


def tank_things(p, n, x, side, tree):
    """What goes to one of the four: its struts, its filler, its vent, the pipes that go home, a strip to read it by, and its number."""
    c = (x, -4.9, MID + side * 4.0)
    deg = (lambda d: d) if side > 0 else (lambda d: 180 - d)  # up from level on its outer side
    # Three struts to a place, two places: from the ear on top to three of the rings, or of the long way's foot.
    for u in (3.0, TANK_LONG - 3.0):
        k = min(range(len(RINGS)), key=lambda i: abs(RINGS[i] - (x + u)))
        m = on_tank(c, deg(102), u)
        lug(p, m)
        ear = m @ Vector((0, 0, 0.075))
        for j, y, far in ((k - (1 if u < 6 else -1), -0.62, 0.86), (k, -0.30, 1.0), (k, -0.84, 0.35)):
            j = min(max(j, 0), WAYS)
            g = LONG.level(max(y, -0.86), side > 0) if far > 0.5 else LONG.level(-0.875, side > 0)
            if far <= 0.5:
                g = LONG.full - LONG.r * math.pi / 2 - 0.9 if side > 0 else LONG.full - LONG.r * math.pi / 2 - (LONG.w - 2 * LONG.r) + 0.9
            q = LONG.where(min(max(RINGS[j], WAY0 + 0.08), WAY1 - 0.08), g, 0.030)
            shell(p, "kt_alu", q, (0.19, 0.15, 0.016), 0.03, 0.004)
            for a in (-1, 1):
                bolt(p, q @ at(a * 0.070, 0.0, 0.008, 0, FACE), 0.012, "kt_steel")
            end = q @ Vector((0, 0, 0.055))
            p.box("kt_alu", q @ at(0, 0, 0.030), (0.020, 0.09, 0.075), 0.004)
            rod(p, "kt_strut", ear, end, 0.030)
        # And across to its neighbour, so that the two of them do not swing.
        if side > 0:
            a_, b_ = on_tank(c, 180, u), on_tank((x, -4.9, MID - 4.0), 0, u)
            for q in (a_, b_):
                lug(p, q, 0.24, 0.18)
            rod(p, "kt_strut", a_ @ Vector((0, 0, 0.075)), b_ @ Vector((0, 0, 0.075)), 0.026)
    # The filler: a stub, a valve one turns by hand, a cap on a chain of three links.
    m = on_tank(c, deg(47), 2.45)
    p.lathe("kt_alu", m @ at(0, 0, 0, 0, FACE), [(0.20, -0.02), (0.20, 0.012), (0.185, 0.020), (0.085, 0.020), (0.080, 0.05), (0.080, 0.17), (0.105, 0.18), (0.105, 0.21), (0, 0.21)], 24)
    for k in range(8):
        bolt(p, m @ at(0, 0, 0, 0, 0, k * 45) @ at(0.145, 0, 0.018, 0, FACE), 0.012, "kt_steel")
    p.lathe("kt_steel", m @ at(0, 0, 0.21, 0, FACE), [(0, 0), (0.088, 0), (0.088, 0.045), (0.075, 0.055), (0, 0.055)], 8)
    p.tube("kt_steel", m @ Vector((0.08, 0, 0.12)), m @ Vector((0.19, 0, 0.12)), 0.018, 10)
    w = m @ at(0.20, 0, 0.12, 90)
    p.lathe("kt_red", w @ at(0, 0, 0, 0, FACE), [(0.075 + 0.011 * math.cos(t * math.tau / 7), 0.011 * math.sin(t * math.tau / 7)) for t in range(8)], 20)
    for a in (0, 60, 120):
        q = w @ at(0, 0, 0, 0, 0, a)
        p.tube("kt_red", q @ Vector((-0.072, 0, 0)), q @ Vector((0.072, 0, 0)), 0.006, 6)
    mark(p, m @ at(0.0, -0.30 * side, 0.0), "fill", 0.12, 0 if side > 0 else 180)
    # Its line home: out of the vent on top, up the side of the long way in clamps, over its shoulder and in under the wrapping of the pipe there.
    u = 5.1 if x < 10 else 7.4
    m = on_tank(c, deg(78), u)
    p.lathe("kt_alu", m @ at(0, 0, 0, 0, FACE), [(0.15, -0.02), (0.15, 0.012), (0.135, 0.020), (0.060, 0.020), (0.050, 0.05), (0.050, 0.12), (0.066, 0.125), (0.066, 0.165), (0, 0.165)], 22)
    for k in range(6):
        bolt(p, m @ at(0, 0, 0, 0, 0, k * 60) @ at(0.104, 0, 0.018, 0, FACE), 0.010, "kt_steel")
    gx, r = x + u, 0.030
    ups = [LONG.level(y, side > 0) for y in (-0.10, 0.45, 1.0, 1.6, 2.2, 2.75, 3.2)]
    on = [LONG(gx, g, 0.075) for g in ups]
    foot = m @ Vector((0, 0, 0.14))
    lift = on[0] + Vector((0, -0.55, side * 0.45))
    line = [foot, m @ Vector((0, 0, 0.42)), lift, on[0], *on[1:], Vector((gx, 1.35 + 4.46 / 2 + 0.10, MID + side * 1.25)), Vector((gx, 1.35 + 4.46 / 2 + 0.27, MID + (0.0 if side > 0 else -0.62))), Vector((gx, 1.35 + 4.46 / 2 + 0.27, MID - 0.27 + side * 0.08))]
    p.pipe("kt_lag", curve(line, 0.10), r, 0.0, 10)
    for g in ups[1::2]:  # its clamps go through the cloth
        q = LONG.where(gx, g, 0.0)
        gathered(p, q @ at(0.075, 0, 0.0), 0.014, 0.030)
        p.tube("kt_steel", q @ Vector((0.075, 0, 0)), q @ Vector((0.075, 0, 0.080)), 0.011, 8)
        p.box("kt_steel", q @ at(0.030, 0, 0.078), (0.110, 0.030, 0.007), 0.002)
        p.lathe("kt_steel", q @ at(0, 0, 0.075), [(r, -0.013), (r + 0.006, -0.013), (r + 0.006, 0.013), (r, 0.013)], 12)
    # What one reads it by, from the rail: a glass down its side with a scale beside it.
    m = on_tank(c, deg(16), 7.1 if x < 10 else 5.4)
    for d in (-0.62, 0.62):
        q = on_tank(c, deg(16) + math.degrees(d / TANK_R) * side, 7.1 if x < 10 else 5.4)
        shell(p, "kt_alu", q @ at(0, 0, 0.024), (0.11, 0.09, 0.05), 0.016, 0.005)
    arc = lambda dx, out: [on_tank(c, deg(16) + math.degrees(d / TANK_R), 7.1 if x < 10 else 5.4) @ Vector((dx, 0, out)) for d in spread(-0.60, 0.60, 8)]
    p.pipe("kt_gauge", arc(0.0, 0.040), 0.0125, 0.0, 10)
    for dx in (-0.030, 0.030):
        p.pipe("kt_steel", arc(dx, 0.052), 0.005, 0.0, 6)
    lay_over(p, m @ at(0.16, 0, 0) @ at(0, 0, 0, 0, 0, 0 if side > 0 else 180), "scale", 1.20, 0.3, 0.008, 0.3, tree)
    # Its number, as high as somebody standing by it.
    lay_over(p, on_tank(c, deg(40 if x < 10 else 14), 9.7 if x < 10 else 3.5) @ at(0, 0, 0, 0, 0, 0 if side > 0 else 180), "n%d" % n, 1.35, 0.25, 0.008, 0.4, tree)


def burst(p, m, r, seed, n=9):
    """Where a tank gave way from inside: the plate has parted from the middle in petals, each bent out and back as far as it went, thick enough to see its edge; and
    it is black in there."""
    q = random.Random(seed)
    ang = sorted(k * math.tau / n + q.uniform(-0.22, 0.22) for k in range(n))
    p.lathe("kt_black", m @ at(0, 0, -0.012, 0, FACE), [(r * 1.02, 0.0165), (0, 0.0165)], 26)
    for a, b in zip(ang, [*ang[1:], ang[0] + math.tau]):
        long, bend, twist = r * q.uniform(0.75, 1.25), q.uniform(1.0, 2.5), q.uniform(-0.25, 0.25)
        rows = []
        for t in (0.0, 0.2, 0.42, 0.66, 0.88, 1.0):
            turn, wide = bend * t, 1 - t ** 1.4 * 0.93
            o, u = long * (1 - math.cos(turn)) / bend, long * math.sin(turn) / bend  # it goes in toward the middle, and is bent up and over outward
            row = []
            for e in (-1, -0.33, 0.33, 1):
                g = (a + b) / 2 + (b - a) / 2 * e * wide * 0.96 + twist * t
                c = Vector((math.cos(g) * (r - u + 0.02), math.sin(g) * (r - u + 0.02), o + 0.006 + 0.018 * (1 - e * e) * t))
                row.append(c)
            rows.append(row)
        for turned, down in ((False, 0.0), (True, 0.007)):
            lay(p, "kt_tank_old" if turned else "kt_bare", [0, 1, 2, 3], list(range(6)), lambda i, j: m @ (rows[j][i] + Vector((math.cos((a + b) / 2) * math.sin(bend * j / 5), math.sin((a + b) / 2) * math.sin(bend * j / 5), math.cos(bend * j / 5))) * (0.0035 - down)), None, not turned, flat=lambda i, j: (i * 0.05, j * 0.05))


def tanks(only=None):
    """Four, hung under the long way: what she pushed herself with, and what kept her engine from the beds."""
    p = Raw("HullTanks")
    places = [(1, 6.3, 1), (2, 6.3, -1), (3, 20.4, 1), (4, 20.4, -1)]
    for n, x, s in places:
        barrel(p, "kt_tank" if n != 3 else "kt_tank_old", x, -4.9, MID + s * 4.0, TANK_LONG, TANK_R, DOME, hoops=(2.55, TANK_LONG - 2.55))
    tree = BVHTree.FromBMesh(p.bm)
    for n, x, s in places:
        tank_things(p, n, x, s, tree)
    c3 = (20.4, -4.9, MID + 4.0)
    # What a hundred years of grit did, thickest where they face the way it came from; and where the third one blew.
    r = random.Random(12)
    for n, x, s in places:
        c = (x, -4.9, MID + s * 4.0)
        for k in range(5 if s > 0 else 2):
            lay_over(p, on_tank(c, (r.uniform(-30, 75) if s > 0 else r.uniform(100, 200)), 2.2 + k * 2.1 + r.uniform(-0.4, 0.4)) @ at(0, 0, 0, 0, 0, r.uniform(0, 360)), "pits%d" % r.randint(1, 3), r.uniform(1.0, 1.7), 0.35, 0.007, 0.7, tree)
    lay_over(p, on_tank(c3, 56, 7.4) @ at(0, 0, 0, 0, 0, 20), "scar", 2.2, 0.22, 0.008, 0.9, tree)
    burst(p, on_tank(c3, 56, 7.4), 0.20, 6)
    return p.done()


# --- the porch wall --------------------------------------------------------------------------------------------------

LAID = (9.94, 5.44, 0.56)  # how far out the cloth of that wall goes, wide, high, and its corners: its edge is under the rim's
PORCH = (0.0, 1.28, 3.95, 3.24)  # the hole in it: its middle, how wide, how high


def held_in(x, y, cx, cy, w, h, r):
    """(x, y), or the nearest place to it inside of a w by h panel about (cx, cy) with its corners rounded to r."""
    a, b = abs(x - cx) - (w / 2 - r), abs(y - cy) - (h / 2 - r)
    x, y = min(max(x, cx - w / 2), cx + w / 2), min(max(y, cy - h / 2), cy + h / 2)
    if a > 0 and b > 0 and math.hypot(a, b) > r:
        k = r / math.hypot(a, b)
        x, y = cx + math.copysign(w / 2 - r + a * k, x - cx), cy + math.copysign(h / 2 - r + b * k, y - cy)
    return x, y


def hollow(p, mat, m, w, h, d):
    """A box one looks into: its floor `d` behind m, its open side at m."""
    q = [Vector((a * w / 2, b * h / 2, c)) for c in (0, -d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vs, mid, slot = [p.bm.verts.new(m @ v) for v in q], m @ Vector((0, 0, -d / 2)), p._slot(mat)
    for ring in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = p.bm.faces.new([vs[i] for i in ring])
        f.material_index, f.smooth = slot, False
        p.inward.append((f, mid))


def locker(p, m, w, h, label, ajar=0.0, side=1):
    """A door in the wall, behind it what one put on last and took off first. Its hinges on the `side`; `ajar`, degrees."""
    pierced(p, "kt_alu", m @ at(0, 0, 0.020), rounded(w + 0.15, h + 0.15, 0.060, 5), [rounded(w + 0.012, h + 0.012, 0.030, 4)], 0.070, 0.006)
    q = rounded(w + 0.085, h + 0.085, 0.045, 4)
    line, total = [*q, q[0]], 0.0
    for a, b in zip(line, line[1:]):
        n = int((total + math.dist(a, b)) / 0.17) - int(total / 0.17)
        for k in range(n):
            t = ((int(total / 0.17) + k + 1) * 0.17 - total) / math.dist(a, b)
            nut(p, m @ at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.054, 0, FACE), 0.0070, "kt_steel")
        total += math.dist(a, b)
    if ajar:
        hollow(p, "kt_plate", m @ at(0, 0, 0.0), w - 0.02, h - 0.02, 0.36)
        shell(p, "kt_alu", m @ at(0, h * 0.5 - 0.20, -0.335), (w - 0.16, 0.05, 0.020), 0.01, 0.003)
        for k in range(4):
            c = m @ at((k - 1.5) * w * 0.21, h * 0.5 - 0.20, -0.325)
            p.pipe("kt_steel", [c @ Vector(v) for v in ((0, 0, 0), (0, 0, 0.06), (0, -0.05, 0.075), (0, -0.045, 0.115), (0, 0.0, 0.125))], 0.007, 0.02, 8)
        c, r = m @ at(-w * 0.105, h * 0.5 - 0.42, -0.24), random.Random(5)  # a safety line, coiled as it was hung there
        for k in range(5):
            g = [c @ Vector(((0.115 + r.uniform(-0.012, 0.012)) * math.cos(t * math.tau / 18), 0.20 * math.sin(t * math.tau / 18) + r.uniform(-0.003, 0.003), 0.012 * k + 0.016 * math.sin(t * 0.7 + k))) for t in range(19)]
            p.pipe("kt_strap", g, 0.0065, 0.0, 6)
    e = side * (w / 2 - 0.012)
    door = m @ at(e, 0, 0.040, ajar * side) @ at(-e, 0, 0)
    shell(p, "kt_door", door, (w, h, 0.032), 0.032, 0.005)
    for y, hh in ((h * 0.235, h * 0.40), (-h * 0.235, h * 0.40)):  # pressed, so that it is stiff
        shell(p, "kt_door", door @ at(0, y, 0.018), (w - 0.17, hh, 0.014), 0.045, 0.006)
    for y in (-h * 0.36, 0.0, h * 0.36):
        p.tube("kt_steel", door @ Vector((e + side * 0.010, y - 0.045, 0.022)), door @ Vector((e + side * 0.010, y + 0.045, 0.022)), 0.011, 10)
        shell(p, "kt_steel", door @ at(e - side * 0.035, y, 0.0175), (0.07, 0.075, 0.006), 0.008, 0.002)
    for y in (-h * 0.30, h * 0.30):  # and turned home by hand
        c = door @ at(-e + side * 0.048, y, 0.016, 0, 0, 90 if not ajar else 20 + 40 * (y > 0))
        p.lathe("kt_steel", c @ at(0, 0, 0, 0, FACE), [(0.034, 0), (0.034, 0.006), (0.022, 0.011), (0, 0.011)], 16)
        shell(p, "kt_red", c @ at(0, 0, 0.022), (0.112, 0.026, 0.018), 0.012, 0.005)
    fit.grab_rail(p, door @ at(-e + side * 0.10, 0, 0.016, 0, 0, 90), 0.30, "kt_ochre", 0.055)
    mark(p, door @ at(side * 0.03, h * 0.235 + hh * 0.18, 0.026), label, 0.17)
    return door


def lamp(p, x, y, z, s):
    """To come home to, put out a hundred years ago: a can on a yoke, a cage over the glass, and its lead, that goes in by a gland beside it."""
    foot = at(x, y, z)
    shell(p, "kt_alu", foot @ at(0, 0, 0.006), (0.36, 0.17, 0.012), 0.022, 0.003)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, foot @ at(a * 0.150, b * 0.055, 0.012, 0, FACE), 0.0095, "kt_steel")
        p.box("kt_alu", foot @ at(a * 0.155, 0, 0.12), (0.012, 0.055, 0.225), 0.003)
    m = foot @ at(0, 0, 0.19, -s * 14, 24)
    p.lathe("kt_black", m @ at(0, 0, 0, 0, FACE), [(0, -0.125), (0.075, -0.125), (0.085, -0.115), (0.085, -0.085), (0.120, -0.075), (0.120, -0.060), (0.092, -0.058), (0.092, -0.040), (0.122, -0.038), (0.122, -0.022), (0.094, -0.020), (0.094, 0.0), (0.126, 0.004),
                                                   (0.130, 0.085), (0.142, 0.092), (0.142, 0.112), (0.122, 0.112), (0.108, 0.050)], 26)
    p.lathe("kt_lens", m @ at(0, 0, 0, 0, FACE), [(0.112, 0.066), (0.07, 0.080), (0, 0.086)], 24)
    for a in (-0.052, 0.0, 0.052):
        w = math.sqrt(0.132 ** 2 - a * a)
        p.pipe("kt_steel", [m @ Vector(v) for v in ((a, -w, 0.100), (a, -w * 0.8, 0.128), (a, w * 0.8, 0.128), (a, w, 0.100))], 0.0045, 0.02, 6)
    p.pipe("kt_steel", [m @ Vector((0.118 * math.cos(t * math.tau / 20), 0.118 * math.sin(t * math.tau / 20), 0.121)) for t in range(21)], 0.0045, 0.0, 6)
    for a in (-1, 1):
        p.lathe("kt_steel", foot @ at(a * 0.162, 0, 0.19, 0, 0, -90 * a), [(0.026, 0), (0.026, 0.010), (0.014, 0.014), (0.014, 0.024), (0, 0.026)], 12)
    g = Vector((x - s * 0.36, y - 0.15, z))
    p.lathe("kt_steel", at(*g, 0, FACE), [(0.040, 0), (0.040, 0.008), (0.026, 0.012), (0.024, 0.040), (0.016, 0.050), (0, 0.050)], 14)
    p.pipe("kt_cable", curve([g + Vector((0, 0, 0.045)), g + Vector((0, -0.02, 0.11)), g + Vector((s * 0.12, -0.11, 0.17)), g + Vector((s * 0.28, -0.06, 0.13)), m @ Vector((0, -0.02, -0.19)), m @ Vector((0, 0, -0.12))], 0.03), 0.0105, 0.0, 8)


def over_the_rim(p, z):
    """What was led over the edge afterwards by somebody who had no wish to cut a hole in it: a cable from a box on that wall to the side of her head, and a line
    to hold on by, from the grab at the left, under her, slack."""
    def beside(y, u):
        """On the cloth of her head's right side."""
        s = HEAD.level(y)
        k = max(0, next((i for i, q in enumerate(HOOPS) if q > u), 1) - 1)
        return HEAD(u, s, HEADED.off(u, s, k) + 0.022)
    shell(p, "kt_plate_new", at(2.98, 3.66, z + 0.085), (0.34, 0.24, 0.10), 0.020, 0.006)
    for a in (-0.13, 0.13):
        for b in (-0.08, 0.08):
            nut(p, at(2.98 + a, 3.66 + b, z + 0.135, 0, FACE), 0.008, "kt_steel")
    p.lathe("kt_steel", at(3.145, 3.66, z + 0.085, 0, 0, -90), [(0.030, 0), (0.030, 0.016), (0.022, 0.020), (0.022, 0.040), (0.013, 0.048), (0, 0.048)], 12)
    line = [Vector(q) for q in ((3.18, 3.66, z + 0.085), (3.40, 3.655, z + 0.10), (3.95, 3.55, z + 0.115), (4.45, 3.36, z + 0.095), (4.86, 3.20, z + 0.075), (5.00, 3.14, z + 0.066), (5.060, 3.11, z + 0.02), (5.075, 3.08, z - 0.10))]
    line += [beside(y, u) for y, u in ((3.00, 0.55), (2.92, 1.3), (3.02, 2.1), (2.98, 2.75))]
    end = beside(2.96, 3.0)
    p.pipe("kt_cable", curve([*line, end + X * 0.04, end - X * 0.03], 0.06), 0.0165, 0.0, 9)
    gathered(p, HEAD.where(3.0, HEAD.level(2.96), 0.012), 0.0165, 0.034)
    for c, m in ((line[3], at(4.45, 3.36, z + 0.070, 0, 0, -21)), (line[5], at(4.975, 3.15, z + 0.049, 0, 0, -21)), (line[9], HEAD.where(1.3, HEAD.level(2.92), 0.030))):
        p.box("kt_steel", m, (0.030, 0.13, 0.004), 0.001)  # a saddle, screwed down either side
        t = [m @ Vector((0, 0.021 * math.cos(a), 0.012 + 0.024 * math.sin(a))) for a in (k * math.pi / 8 for k in range(9))]
        ribbon(p, t, 0.028, "kt_steel", m.to_3x3() @ X, 0.03)
        for a in (-0.048, 0.048):
            nut(p, m @ at(0, a, 0.002, 0, FACE), 0.007, "kt_steel")
    knot, foot = Vector((-2.46, 0.30, z + 0.235)), at(-2.85, 1.4 - HEAD.h / 2 - 0.03, 1.02 - 3.1, 0, 90)
    p.lathe("kt_steel", foot @ at(0, 0, 0, 0, FACE), [(0.045, -0.03), (0.045, 0.006), (0.030, 0.012), (0.012, 0.016), (0.012, 0.040), (0, 0.040)], 12)
    ring = [foot @ Vector((0.026 * math.cos(a), 0, 0.062 + 0.026 * math.sin(a))) for a in (k * math.tau / 14 for k in range(15))]
    p.pipe("kt_steel", ring, 0.006, 0.0, 6)
    slack = [knot + Vector((-0.02, -0.02, 0.028)), Vector((-2.56, 0.12, z + 0.33)), Vector((-2.66, -0.25, z + 0.40)), Vector((-3.02, -0.72, z + 0.31)), Vector((-3.24, -1.10, z + 0.14)), Vector((-3.30, -1.345, z + 0.062)), Vector((-3.31, -1.402, z + 0.02)),
             Vector((-3.30, -1.43, z - 0.12)), Vector((-3.16, -1.58, 0.2)), Vector((-3.05, -1.62, -0.7)), Vector((-2.92, -1.50, -1.6)), foot @ Vector((0, 0, 0.088))]
    p.pipe("kt_strap", curve(slack, 0.07), 0.0095, 0.0, 8)
    for c, way, r in ((knot, Y, 0.0185), (foot @ Vector((0, 0, 0.088)), foot.to_3x3() @ X, 0.006)):  # made fast by a few turns round, and its end put through them
        m = aim(c, c + way * 0.01)
        for e in (-1, 0, 1):
            p.pipe("kt_strap", [m @ Vector(((r + 0.010) * math.cos(a), e * 0.019 + 0.002 * math.sin(a), (r + 0.010) * math.sin(a))) for a in (q * math.tau / 12 for q in range(13))], 0.0095, 0.0, 7)
    p.pipe("kt_strap", curve([knot + Vector((0.026, 0, 0.0)), knot + Vector((0.05, 0.03, 0.05)), knot + Vector((0.10, 0.02, 0.09)), knot + Vector((0.13, -0.05, 0.10))], 0.03), 0.0095, 0.0, 7)


def porch():
    """The wall her hatch is in: a frame of bent plate, two lockers, cloth laced over all the rest of it."""
    p = Raw("HullPorch")
    z = 1.085
    wall, cx, cy = Flat(at(0, 0, z)), PORCH[0], PORCH[1]
    # The rim is folded sheet: it lies on the edge of the cloth, goes round the corner of the wall and a hand's breadth back, both its edges hemmed. Twice
    # something came against it. And the casting round the hole.
    edge = []
    for x, y in fine([*rounded(10.06, 5.56, 0.62, 10), rounded(10.06, 5.56, 0.62, 10)[0]], 0.16):
        dent = sum(d * math.exp(-((x - a) ** 2 + (y - b) ** 2) / w ** 2) for a, b, w, d in ((3.55, -2.78, 0.24, 0.045), (-5.03, 1.35, 0.16, 0.030))) + 0.003 * noise.noise(Vector((x * 1.7, y * 1.7, 3)))
        edge.append((x - math.copysign(dent, x) * (abs(y) < 2.7), 1.4 + y - math.copysign(dent, y) * (abs(y) > 2.7)))
    edge[-1] = edge[0]
    sweep(p, "kt_rim", edge, z, [(0.0, -0.062), (-0.004, -0.058), (-0.004, 0.036), (0.003, 0.044), (0.084, 0.044), (0.089, 0.049), (0.098, 0.048), (0.102, 0.041), (0.098, 0.034), (0.012, 0.034), (0.009, 0.030), (0.009, -0.056)], (0.0, 1.4), True)
    q = rounded(9.95, 5.45, 0.57, 12)
    total = 0.0
    for a, b in zip(q, [*q[1:], q[0]]):
        long = math.dist(a, b)
        for k in range(int(total / 0.45) + 1, int((total + long) / 0.45) + 1):
            t = (k * 0.45 - total) / long
            nut(p, at(a[0] + (b[0] - a[0]) * t, 1.4 + a[1] + (b[1] - a[1]) * t, z + 0.044, 0, FACE), 0.010, "kt_steel")
        total += long
    for x, y, turn in ((-2.6, 4.15, 0), (2.6, 4.15, 0), (-2.6, -1.35, 0), (2.6, -1.35, 0), (-5.0, 2.4, 90), (5.0, 2.4, 90)):
        c = at(math.copysign(4.975, x) if turn else x, y if turn else 1.4 + math.copysign(2.725, y - 1.4), z + 0.046, 0, 0, turn)
        shell(p, "kt_rim", c, (0.30, 0.074, 0.006), 0.008, 0.002)
        for a in (-0.115, -0.045, 0.045, 0.115):
            nut(p, c @ at(a, 0, 0.003, 0, FACE), 0.009, "kt_steel")
    bezel(p, "kt_rim", at(cx, cy, z - 0.07), (4.45, 3.74, 0.42), (3.93, 3.22, 0.30), 0.195, 0.014, n=8)
    # What boots came down on, over the foot of it: a length of tread plate, worn.
    shell(p, "kt_step", at(0, -0.46, z + 0.130), (3.36, 0.225, 0.012), 0.010, 0.003)
    for i in range(9):
        for y in (-0.555, -0.365):
            nut(p, at(-1.60 + i * 0.40, y, z + 0.136, 0, FACE), 0.0085, "kt_steel")
    for k in range(34):
        a = k * math.tau / 34 + 0.06
        c = 1 / max(abs(math.cos(a)) / 2.105, abs(math.sin(a)) / 1.750)
        if math.sin(a) > 0 or abs(math.cos(a) * c) > 1.75:
            nut(p, at(cx + math.cos(a) * c, cy + math.sin(a) * c, z + 0.124, 0, FACE), 0.014, "kt_steel")
    # Over the hole and under it plain plate: what one's back and boots were against.
    for y0, y1, nuts in ((3.17, 4.11, (3.225, 4.00)), (-1.31, -0.61, (-1.20, -0.665))):  # out to beneath the rim
        shell(p, "kt_plate", at(0, (y0 + y1) / 2, z), (4.46, y1 - y0, 0.050), 0.040, 0.007)
        for k in range(15):
            for y in nuts:
                nut(p, at(-2.10 + k * 0.30, y, z + 0.025, 0, FACE), 0.0085, "kt_steel")
    for x in (-2.16, 2.16):  # and behind the casting's round corners, where neither these nor the cloth reach
        for y in (3.03, -0.55):
            shell(p, "kt_plate", at(x, y, z - 0.045), (0.34, 0.52, 0.020), 0.02, 0.004)
    # The recess behind the hole has a back, a roof and a floor: what is seen past the wall with the hatch in it.
    pierced(p, "kt_plate", at(0, 1.20, -0.045), rounded(4.16, 3.66, 0.05, 3), [moved(rounded(2.78, 2.70, 0.50, 7), 0, 0.12)], 0.030, 0)
    for y, face in ((2.955, 1), (-0.52, -1)):
        shell(p, "kt_plate", at(0, y, 0.46, 0, 90 * face), (4.16, 1.02, 0.030), 0.02, 0.004)
        for x in (-1.2, -0.4, 0.4, 1.2):
            nut(p, at(x, y - 0.015 * face, 0.10), 0.010, "kt_steel")
    for s in (-1, 1):
        shell(p, "kt_plate", at(s * 2.04, 1.20, 0.46, -90 * s), (1.02, 3.60, 0.030), 0.02, 0.004)
        for y in (0.4, 1.4, 2.35, 2.82):
            nut(p, at(s * 1.66, y, -0.030, 0, FACE), 0.010, "kt_steel")
    mark(p, at(0, 3.57, z + 0.026), "kettle", 0.36)
    shell(p, "kt_black", at(0, -0.79, z + 0.032), (3.0, 0.15, 0.014), 0.02, 0.004)
    mark(p, at(-0.95, -1.00, z + 0.026), "line", 0.085)
    for s in (-1, 1):
        lamp(p, s * 2.0, 3.62, z + 0.025, s)
    # The cloth, two breadths to a side, laced where they meet; and the lockers it is cut out round.
    lockers = {1: (3.62, 2.28, 1.30, 1.62), -1: (-3.56, 0.66, 1.15, 1.40)}
    seams, away = {1: 0.80, -1: 2.12}, {1: 0.0, -1: 0.62}
    for s in (1, -1):
        lx, ly, lw, lh = lockers[s]
        x0, x1 = sorted((s * 2.16, s * 4.965))
        seam, seed = seams[s], 60 + s
        hx, hy = (lx - lw / 2 - 0.02, lx + lw / 2 + 0.02), (ly - lh / 2 - 0.02, ly + lh / 2 + 0.02)
        away_ = lambda u: away[s] * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u - x0 - 0.35) / 1.75)))) ** 0.6

        def bulge(u, v):
            rim = min(u - x0, x1 - u, v + 1.31, 4.11 - v, max(hx[0] - u, u - hx[1], hy[0] - v, v - hy[1]) + 0.02)
            e = abs(v - seam)
            q = 0.030 + rough(u, v, seed, 0.8) * 0.018 - 0.030 * math.exp(-max(0.0, rim) / 0.09)
            return q + 0.010 * math.cos(math.tau * (u - x0) / 0.24) * math.exp(-e / 0.13)

        def lie(u, v, back=0.0, upper=True, share=1.0, deep=0.0):
            u, v = held_in(u, v, 0, 1.4, *LAID)
            f = lambda u, v: bulge(u, v) - deep
            return turned_back(wall, seam + GAP, away_(u) * share if upper else 0.0, u, v, f, back, 0.26, seed)

        def grid(a, b, step, *cuts):
            g = spread(a, b, max(2, round((b - a) / step)))
            for c in cuts:
                if a < c < b:
                    g[min(range(1, len(g) - 1), key=lambda i: abs(g[i] - c))] = c
            return g
        there = lambda u, v: not (hx[0] < u < hx[1] and hy[0] < v < hy[1]) and math.dist((u, v), held_in(u, v, 0, 1.4, *LAID)) < 0.01
        us = grid(x0, x1, 0.10, *hx)
        over, under = grid(seam + GAP, 4.115, 0.10, *hy), grid(-1.315, seam - GAP, 0.10, *hy)
        lay(p, "kt_cloth", us, over, lie, there)
        lay(p, "kt_cloth", us, under, lambda u, v: lie(u, v, 0, False), there)
        lay(p, "kt_foil", grid(x0, x1, 0.11), grid(seam - 0.20, seam + 0.22 + away[s], 0.10), lambda u, v: wall(u, v, -0.030 + 0.018 * noise.noise(Vector((u * 6, v * 6, seed)))), lambda u, v: not (hx[0] < u < hx[1] and hy[0] < v < hy[1]))
        if away[s]:
            near = [v for v in over if v < seam + 1.0]
            lay(p, "kt_foil", us, near, lambda u, v: lie(u, v, 0.004), there, True)
            for n, share in enumerate((0.75, 0.5)):
                lay(p, "kt_foil" if n else "kt_scrim", us, near, lambda u, v: lie(u, v, 0, True, share, 0.012 + 0.009 * n), there)
                lay(p, "kt_foil", us, near, lambda u, v: lie(u, v, 0.003, True, share, 0.012 + 0.009 * n), there, True)
        many = int((x1 - x0) / 0.115)

        def eye(n, side):
            if n >= many:
                return None
            return on_cloth(lambda u, v: lie(u, v, 0, side > 0), wall, x0 + (n + 0.5) * (x1 - x0) / many, seam + (GAP + 0.030) * side, side > 0)
        laced(p, eye, seed=seed, gone=(lambda n: 3 <= n <= 17) if away[s] else None)
        locker(p, at(lx, ly, z), lw, lh, "lock%d" % (1 if s > 0 else 2), 0.0 if s > 0 else 17.0, s)
        # To hold on by, on the way in: through the cloth to the wall behind it.
        for y in (0.2, 2.4):
            p.pipe("kt_ochre", [(s * 2.46, y, z - 0.03), (s * 2.46, y, z + 0.235), (s * 2.46, y + 0.9, z + 0.235), (s * 2.46, y + 0.9, z - 0.03)], 0.0185, 0.05, 12)
            for d in (0.0, 0.9):
                gathered(p, wall.where(s * 2.46, y + d, 0.018), 0.0185, 0.034)
    over_the_rim(p, z)
    tree = BVHTree.FromBMesh(p.bm)
    for name, x, y, high, turn in (("palm1", 2.75, 1.05, 0.55, 20), ("palm2", -2.72, 2.75, 0.60, -35), ("palm1", 2.75, 3.35, 0.45, 160), ("rubbed", 3.4, -0.05, 0.62, 8), ("rubbed", -3.5, 3.05, 0.45, 183)):
        lay_over(p, at(x, y, z, 0, 0, turn), name, high, 0.10, 0.003, 0.3, tree)
    return p.done()


# --- her head, and the waist ----------------------------------------------------------------------------------------------

HEAD = Round((0, 1.4, 1.02), -Z, 10.0, 5.5, 0.6)
HOOPS = [21.5 * k / 8 for k in range(9)]
HEADED = Wrapped(HEAD, HOOPS, 4.3 + 0.6 * math.pi / 2 + 5.7, {3: 0.9}, ((1, 6, 9), (6, 3, 8)), 0.040, 0.040)
THROUGH = (1.02 - MID - CLEAR, 1.02 - MID + CLEAR)  # where the long way goes out of its side, along it


def in_way(u, s):
    """Is that where one goes through from the head into the long way?"""
    (x, y), _ = HEAD.flat(s)
    return THROUGH[0] < u < THROUGH[1] and x > 4.5 and -0.88 < y + 1.4 < 3.58


def head():
    """Behind the hatch, with the mess in it: cloth on hoops, a dish that listened, the mess's window at its back."""
    p = Raw("HullHead")
    side = [(u, 0.0) for u in THROUGH]
    ups = [HEAD.level(y) for y in (-0.88, 3.58)]
    HEADED.cloth(p, range(8), 124, lambda u, s: not in_way(u, s), [(side[0][0], ups[0]), (side[1][0], ups[1])], 14)
    HEADED.straps(p, range(9), 0.05, 130, 40, in_way)
    # Where the long way comes out of it: a flange, and the cloth held under that.
    m = at(5.03, 1.35, MID, 90)
    pierced(p, "kt_alu", m, rounded(4.88, 4.78, 0.60, 8), [rounded(4.42, 4.32, 1.18, 8)], 0.130, 0.012)
    for x, y in rounded(4.68, 4.58, 1.02, 5):
        bolt(p, m @ at(x, y, 0.065, 0, FACE), 0.013, "kt_steel")
    for k in range(6):
        for y in (-1, 1):
            bolt(p, m @ at(-1.0 + k * 0.40, y * 2.29, 0.065, 0, FACE), 0.013, "kt_steel")
            bolt(p, m @ at(y * 2.34, -1.0 + k * 0.40, 0.065, 0, FACE), 0.013, "kt_steel")
    # Its back: cloth in a frame, and the window in that.
    z1 = -20.5
    back = Flat(at(0, 1.4, z1, 180))
    pierced(p, "kt_alu", at(0, 1.4, z1 - 0.010), rounded(10.12, 5.62, 0.66, 10), [rounded(9.70, 5.20, 0.46, 10)], 0.130, 0.012)
    us, vs = spread(-4.93, 4.93, 44), spread(-2.68, 2.68, 24)
    for g, cuts in ((us, (-1.28, 1.28)), (vs, (-1.0, 1.2))):
        for c in cuts:
            g[min(range(len(g)), key=lambda i: abs(g[i] - c))] = c
    lay(p, "kt_cloth", us, vs, lambda u, v: back(*held_in(u, v, 0, 0, 9.86, 5.36, 0.54), 0.02 + 0.026 * rough(u, v, 77, 1.2)),
        lambda u, v: not (abs(u) < 1.28 and -1.0 < v < 1.2) and math.dist((u, v), held_in(u, v, 0, 0, 9.86, 5.36, 0.54)) < 0.01)
    bezel(p, "kt_alu", at(0, 1.5, z1 - 0.02, 180), (2.72, 2.32, 0.52), (2.08, 1.68, 0.4), 0.20, 0.030, n=8)
    for k in range(22):
        a = k * math.tau / 22
        c = 1 / max(abs(math.cos(a)) / 1.21, abs(math.sin(a)) / 1.01)
        bolt(p, at(math.cos(a) * c, 1.5 + math.sin(a) * c, z1 - 0.22, 180, FACE), 0.013, "kt_steel")
    # A dish that listened, on a tripod, for a mast would have shaken; its cable goes down one leg and in.
    top, hub = 4.17, Vector((-2.6, 6.25, -6.0))
    for a in (90, 210, 330):
        c = Vector((-2.6 + 0.85 * math.cos(math.radians(a)), top, -6.0 + 0.85 * math.sin(math.radians(a))))
        shell(p, "kt_alu", at(c.x, c.y + 0.010, c.z, 0, -90), (0.24, 0.24, 0.018), 0.03, 0.004)
        for k in range(4):
            bolt(p, at(c.x + (0.085 if k % 2 else -0.085), c.y + 0.02, c.z + (0.085 if k > 1 else -0.085)), 0.011, "kt_steel")
        rod(p, "kt_strut", c + Vector((0, 0.06, 0)), hub + Vector((0, -0.30, 0)), 0.030)
    p.lathe("kt_alu", at(*hub), [(0, -0.42), (0.13, -0.42), (0.15, -0.36), (0.15, -0.20), (0.10, -0.16), (0.10, 0.12), (0, 0.12)], 24)
    m = at(*hub, 35, 40)
    bowl = [(0.10, 0.0), (0.5, 0.055), (0.95, 0.20), (1.32, 0.41), (1.60, 0.66)]
    p.lathe("kt_plate", m, bowl + [(1.625, 0.68), (1.60, 0.70), (1.30, 0.45), (0.94, 0.235), (0.49, 0.09), (0, 0.045)], 52)
    for a in (30, 150, 270):  # what listened stands where the bowl looks
        g = Vector((1.05 * math.cos(math.radians(a)), 0.28, 1.05 * math.sin(math.radians(a))))
        p.tube("kt_alu", m @ g, m @ Vector((0.05 * math.cos(math.radians(a)), 1.02, 0.05 * math.sin(math.radians(a)))), 0.014, 8)
    p.lathe("kt_black", m @ at(0, 1.05, 0), [(0, -0.10), (0.085, -0.08), (0.095, 0.02), (0.06, 0.10), (0, 0.10)], 20)
    p.pipe("kt_cable", curve([hub + Vector((0.0, -0.25, 0.15)), hub + Vector((0.05, -0.9, 0.42)), Vector((-2.6, top + 0.35, -5.27)), Vector((-2.55, top + 0.06, -4.9)), Vector((-1.8, top + 0.055, -4.55)), Vector((-1.2, top + 0.05, -4.5)), Vector((-1.05, top - 0.05, -4.5))], 0.10), 0.018, 0.0, 8)
    gathered(p, at(-1.10, top - 0.015, -4.5, 0, -90), 0.022, 0.05)
    # Two rails to go over her top by, from the porch to the long way.
    for x in (0.55, 1.35):
        zs = [0.4 - 2.6875 * k for k in range(6)]
        p.tube("kt_rail", (x, top + 0.24, zs[0] + 0.15), (x, top + 0.24, zs[-1] - 0.15), 0.0205, 12)
        for z in zs:
            shell(p, "kt_alu", at(x, top + 0.040, z, 0, -90), (0.10, 0.13, 0.012), 0.016, 0.003)
            p.box("kt_alu", at(x, top + 0.14, z), (0.022, 0.20, 0.034), 0.003)
            p.box("kt_alu", at(x, top + 0.24, z), (0.056, 0.056, 0.060), 0.008)
        for z, s in ((zs[0] + 0.15, 1), (zs[-1] - 0.15, -1)):
            p.lathe("kt_steel", at(x, top + 0.24, z, 0, 90 * s), [(0, 0.012), (0.018, 0.010), (0.024, 0.0), (0.024, -0.012), (0.0205, -0.014)][::-1], 12)
    for u, y, k in ((4.3, 1.9, 1), (12.4, 1.6, 2)):
        g = HEAD.level(y, False)
        hand_hatch(p, HEAD.where(u, g, 0.02), "hatch_h%d" % k)
    return p.done()


WAIST0, WAIST1 = 34.0, 53.8
WAIST = Round((0, 1.5, MID), X, 7.6, 5.0, 0.62)


#: Where the waist was put together out of three, and is bolted: a flange to either side of each joint.
JOINTS = (38.95, 46.375)


def bolted_ring(p, on, u, many, high=0.15, mat="kt_bare"):
    """Two rolled rings back to back, a bolt through both every hand or two: what two lengths of a hull are drawn together by."""
    for d in (-1, 1):
        prof = [(0.0015, 0.0), (0.0015, high), (0.016, high), (0.016, 0.016), (0.085, 0.012), (0.085, 0.0)]
        band(p, mat, on, u, [(d * a, b) for a, b in prof][::d])
    for k in range(many):
        m = on.where(u, on.full * (k + 0.5) / many, high * 0.62)
        for d in (-1, 1):
            p.lathe("kt_steel", m @ at(d * 0.016, 0, 0, 0, 0, -90 * d), [(0.021, 0), (0.0145, 0.003), (0.0135, 0.016), (0, 0.017)], 5)


def waist_things(p, s):
    """What the waist has along one of its sides: what a body gets in by, what it goes over her by, and what was led along her from the plant."""
    place = lambda x, y, out=0.016: WAIST.where(x, WAIST.level(y, s > 0), out)
    turn = 0 if s > 0 else 180
    if s > 0:
        lid(p, place(43.6, 1.05, 0.05), 0.90, 1.30, "hatch_b")
    # Grabs, from under her up over the shoulder and in across her roof, as far as where the fin begins.
    x = 45.35 if s > 0 else 41.2
    r0, r1 = WAIST.level(-0.40, s > 0), WAIST.level(3.36, s > 0)
    way = 1 if s > 0 else -1
    many = 21
    for k in range(many):
        g = r0 + way * 0.34 * k
        if abs(WAIST(x, g).y - 2.80) < 0.13 and abs(WAIST(x, g).z - MID) > 3.7:
            continue  # the rail is there
        m = WAIST.where(x, g, 0.014)
        p.pipe("kt_ochre", [m @ Vector(q) for q in ((-0.24, 0, 0), (-0.24, 0, 0.11), (-0.21, 0, 0.14), (0.21, 0, 0.14), (0.24, 0, 0.11), (0.24, 0, 0))], 0.0175, None, 7)
        for a in (-0.24, 0.24):
            p.box("kt_alu", m @ at(a, 0, 0.004), (0.085, 0.085, 0.010), 0)
    # Cable along her shoulder, out of the long way's and into a box that stands over the plant; and out of that a pair, down and in.
    y = r1 + way * 0.30
    box = place(47.9, 2.05)
    spots_ = [WAIST.where(u, y + way * 0.03 * math.sin(u * 2.3), 0.014) @ at(0, 0, 0, 0, 0, -90) for u in (34.4, 35.5, 36.7, 38.0, 39.35, 40.6, 41.9, 43.1, 44.4, 45.9, 46.9)]
    over = [WAIST.where(47.9 - 0.25 * (1 - t), y + (r1 - way * 0.55 - y) * t, 0.014) @ at(0, 0, 0, 0, 0, 0 if way < 0 else 180) for t in (0.35, 1.0)]
    clamped(p, [*spots_, *over], 6 if s > 0 else 4, 12 + way, 0.080 if s > 0 else 0.055)
    shell(p, "kt_plate_new", box @ at(0, 0, 0.10), (0.62, 0.78, 0.20), 0.030, 0.008)
    pierced(p, "kt_alu", box @ at(0, 0, 0.205), rounded(0.66, 0.82, 0.035, 4), [rounded(0.50, 0.66, 0.02, 4)], 0.018, 0.004)
    for a in (-1, 1):
        for b in (-0.36, -0.12, 0.12, 0.36):
            bolt(p, box @ at(a * 0.29, b, 0.214, 0, FACE), 0.010, "kt_steel")
        for b in (-1, 1):
            shell(p, "kt_alu", box @ at(a * 0.36, b * 0.30, 0.006), (0.12, 0.09, 0.012), 0.012, 0.003)
            bolt(p, box @ at(a * 0.385, b * 0.30, 0.012, 0, FACE), 0.011, "kt_steel")
    down = [box @ at(a, -0.39, 0.10, 0, 90) for a in (-0.16, 0.12)]
    for k, m in enumerate(down):
        gland(p, m, 0.022)
        a = (-0.16, 0.12)[k]
        end = place(47.9 + a * way * 1.0, -0.02 if k else 0.42)
        foot = end @ Vector((0, 0, 0.0))
        p.pipe("kt_cable" if k else "kt_lag", [m @ Vector((0, 0, 0.03)), m @ Vector((0, 0, 0.16)), end @ Vector((0, 0.18, 0.05)), end @ Vector((0, 0.0, 0.05)), foot - (foot - end @ Vector((0, 0, 1))) * -0.03], 0.021, 0.05, 9)
        p.box("kt_steel", end @ at(0, 0.34, 0.055), (0.10, 0.030, 0.005), 0.001)
        gland(p, end, 0.021)
    # Along her foot a pipe, wrapped, on feet: what the beds' warmth went round by.
    a, b, r = 34.75, 53.1, 0.062
    y = WAIST.level(-0.22, s > 0)
    for u0, u1 in zip((c := spread(a, b, 9)), c[1:]):
        p.tube("kt_lag" if abs(u0 - 42.9) > 1 else "kt_lag_new", WAIST(u0, y, 0.125), WAIST(u1, y, 0.125), r, 14)
        p.lathe("kt_tape", at(*WAIST(u1, y, 0.125), 0, 0, 90), [(r, -0.030), (r + 0.006, -0.028), (r + 0.006, 0.028), (r, 0.030)], 14)
        m = WAIST.where((u0 + u1) / 2, y, 0.014)
        shell(p, "kt_alu", m @ at(0, 0, 0.005), (0.10, 0.26, 0.010), 0.012, 0.002)
        p.box("kt_alu", m @ at(0, 0, 0.030), (0.034, 0.05, 0.05), 0.003)
        p.lathe("kt_steel", at(*WAIST((u0 + u1) / 2, y, 0.125), 0, 0, 90), [(r, -0.018), (r + 0.006, -0.018), (r + 0.006, 0.018), (r, 0.018)], 14)
        for d in (-0.10, 0.10):
            bolt(p, m @ at(0, d, 0.010, 0, FACE), 0.009, "kt_steel")
    for u in (a, b):
        e = 0.16 if u == a else -0.16
        p.pipe("kt_lag", [WAIST(u, y, 0.125), WAIST(u - e, y, 0.125), WAIST(u - e, y, 0.0)], r, 0.075, 12)
        gland(p, WAIST.where(u - e, y, 0.012), r)
    # Plate over plate, where something came through and somebody mended it: riveted close all round, and its corners cut off.
    for x, y, w, h in (((36.1, 0.55, 1.05, 0.80), (49.9, 0.62, 0.80, 0.62)) if s > 0 else ((44.2, 1.4, 1.30, 0.95), (36.9, 0.9, 0.7, 0.7))):
        m = place(x, y, 0.030)
        c = 0.10
        q = [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
        pierced(p, "kt_plate_new", m, q, [], 0.010, 0.002)
        inner = [(a * (1 - 0.17 / w), b * (1 - 0.17 / h)) for a, b in q]
        pierced(p, "kt_alu", m @ at(0, 0, 0.008), q, [inner], 0.010, 0.003)  # a frame over its edge, and through that a bolt every hand's breadth: one sees from the rail what holds it
        q = [(a * (1 - 0.085 / w), b * (1 - 0.085 / h)) for a, b in q]
        for (a, b), _ in spots([*q, q[0]], 0.135):
            bolt(p, m @ at(a, b, 0.013, 0, FACE), 0.0135, "kt_steel")


def waist():
    """The sleeping places and the small plant: the one part of her that was always warm, and wears no cloth: plate, lapped and riveted, round the frames."""
    p = Raw("HullWaist")
    full, n = WAIST.full, 8
    xs = [WAIST0 + (WAIST1 - WAIST0) * k / n for k in range(n + 1)]
    dent = lambda u, s, k: 0.014 * noise.noise(Vector((u * 0.9, s * 0.9, k * 3.3))) + 0.007 * noise.noise(Vector((u * 2.1, s * 2.1, k + 40)))
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        lift = 0.012 * (k % 2)
        lay(p, "kt_plate" if k != 5 else "kt_plate_new", spread(a - 0.03 * (k % 2), b + 0.03 * (k % 2), 9), [full * i / 66 for i in range(67)], lambda u, s: WAIST(u, s % full, lift + dent(u, s, k) * math.sin(math.pi * min(1, max(0, (u - a) / (b - a))))))
        for u in ((a + 0.045, b - 0.045) if k % 2 else ()):
            for i in range(96):
                p.lathe("kt_steel", WAIST.where(u - (0.03 if u < (a + b) / 2 else -0.03), full * (i + 0.5) / 96, lift) @ at(0, 0, 0, 0, FACE), [(0.0125, 0), (0.009, 0.005), (0, 0.0065)], 4)
    for s in (0.95, 7.6, 14.2, 20.7):  # and along her, a strap over each long joint
        s = s % full
        g = [WAIST0 + 0.02 + (WAIST1 - WAIST0 - 0.04) * i / 36 for i in range(37)]
        slot = p._slot("kt_alu")
        rows = [[p.bm.verts.new(WAIST(u, s + d, o)) for d, o in ((-0.052, 0.014), (-0.048, 0.022), (0.048, 0.022), (0.052, 0.014))] for u in g]
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(3):
                f = p.bm.faces.new((r0[i], r1[i], r1[i + 1], r0[i + 1]))
                f.material_index, f.smooth = slot, False
                p.inward.append((f, f.calc_center_median() + WAIST.way(s)))
        for i in range(98):
            p.lathe("kt_steel", WAIST.where(WAIST0 + 0.12 + 0.2 * i, s + (0.026 if i % 2 else -0.026), 0.022) @ at(0, 0, 0, 0, FACE), [(0.0125, 0), (0.009, 0.005), (0, 0.0065)], 4)
    pierced(p, "kt_plate", at(WAIST0 + 0.01, 1.5, MID, 90), rounded(7.58, 4.98, 0.62, 7), [moved(rounded(4.50, 4.40, 1.22, 7), 0, -0.15)], 0.04, 0.008)
    pierced(p, "kt_alu", at(WAIST0 - 0.03, 1.35, MID, 90), rounded(5.0, 4.9, 1.30, 8), [rounded(4.50, 4.40, 1.22, 8)], 0.05, 0.010)
    for x, y in rounded(4.80, 4.70, 1.24, 6):
        bolt(p, at(WAIST0 - 0.055, 1.35 + y, MID - x, -90, FACE), 0.013, "kt_steel")
    # What went out of the plant, and what kept those asleep from the cold: two louvred plates, a drain, a lid.
    for x, y, w, h in ((41.4, 2.35, 1.05, 0.62), (51.4, 1.75, 1.25, 0.80)):
        m = WAIST.where(x, WAIST.level(y), 0.016)
        pierced(p, "kt_alu", m @ at(0, 0, 0.018), rounded(w + 0.16, h + 0.16, 0.05, 4), [rounded(w, h, 0.03, 4)], 0.040, 0.005)
        p.box("kt_black", m @ at(0, 0, 0.004), (w, h, 0.004), 0)
        for k in range(int(h / 0.075)):
            p.box("kt_plate", m @ at(0, -h / 2 + 0.040 + k * 0.075, 0.018, 0, 34), (w - 0.01, 0.062, 0.005), 0)
        for k in range(10):
            c = rounded(w + 0.08, h + 0.08, 0.04, 4)[k * 2]
            bolt(p, m @ at(c[0], c[1], 0.038, 0, FACE), 0.0085, "kt_steel")
    hand_hatch(p, WAIST.where(41.3, WAIST.level(1.0), 0.014), "hatch_w")
    mark(p, WAIST.where(36.7, WAIST.level(2.10), 0.02), "asleep", 0.30)
    for u in JOINTS:
        bolted_ring(p, WAIST, u, 74)
    for u in (WAIST0 + 0.07, WAIST1 - 0.24):
        band(p, "kt_alu", WAIST, u, [(-0.05, 0.0), (-0.05, 0.030), (0.05, 0.030), (0.05, 0.0)])
    for s in (1, -1):
        waist_things(p, s)
    # On her roof: what the air they breathed was changed by, three pots with a rain of small holes under the brim; and a lid.
    lid(p, WAIST.where(36.9, WAIST.level(3.36) + 0.62 * math.pi / 2 + 3.4, 0.05) @ at(0, 0, 0, 0, 0, 90), 0.80, 0.90)
    for x, z in ((40.3, 1.7), (41.3, 1.7), (42.5, -1.5)):
        m = at(x, 4.0, MID + z)
        p.lathe("kt_alu", m, [(0.27, 0), (0.27, 0.014), (0.19, 0.020), (0.17, 0.05), (0.17, 0.30), (0.25, 0.32), (0.27, 0.36), (0.24, 0.42), (0, 0.45)], 24)
        for k in range(8):
            bolt(p, m @ at(0, 0, 0, k * 45) @ at(0.23, 0.014, 0), 0.010, "kt_steel")
    # The rail goes on past it, lower, on feet of its own.
    for s in (1, -1):
        y, z = 2.80, MID + s * 4.06
        p.tube("kt_rail", (34.4, y, z), (53.2, y, z), 0.0215, 12)
        for k in range(8):
            c = Vector((34.7 + 2.6 * k, y, z))
            m = WAIST.where(c.x, WAIST.level(y, s > 0), 0.016)
            shell(p, "kt_alu", m @ at(0, 0, 0.006), (0.13, 0.12, 0.012), 0.02, 0.003)
            for a in (-0.045, 0.045):
                bolt(p, m @ at(a, 0, 0.012, 0, FACE), 0.010, "kt_steel")
            p.tube("kt_alu", m @ Vector((0, 0, 0.0)), c, 0.015, 8)
            p.box("kt_alu", at(*c), (0.070, 0.062, 0.062), 0.009)
    # The fin: nine black blades in a cradle, a pipe through them at either end, that comes out of the plant's roof and goes in again.
    roof = 4.0
    for k in range(9):
        z = MID + (k - 4) * 0.62
        shell(p, "kt_fin", at(50.3, roof + 1.55, z), (5.6, 2.3, 0.016), 0.16, 0.004)
        for x in (48.35, 50.3, 52.25):
            p.box("kt_fin", at(x, roof + 1.55, z + 0.016), (0.034, 2.2, 0.016), 0.003)
    for x in (48.2, 52.4):
        for y in (0.80, 2.30):
            p.pipe("kt_copper", [(x, roof + y, MID - 2.62), (x, roof + y, MID + 2.62)], 0.045, None, 12)
        for s in (-1, 1):
            p.pipe("kt_copper", [(x, roof + 0.80, MID + s * 2.62), (x, roof + 0.80, MID + s * 2.80), (x, roof + 2.30, MID + s * 2.80), (x, roof + 2.30, MID + s * 2.62)], 0.045, 0.12, 12)
            for d in (-0.35, 0.35):
                rod(p, "kt_strut", (x + d, roof + 0.05, MID + s * 2.66), (x, roof + 2.62, MID + s * 2.66), 0.032)
                shell(p, "kt_alu", at(x + d, roof + 0.022, MID + s * 2.66, 0, -90), (0.19, 0.15, 0.016), 0.03, 0.004)
            p.tube("kt_strut", (x, roof + 2.66, MID + s * 2.66), (x, roof + 2.66, MID), 0.028, 10)
        run_ = [(x, roof + 0.80, MID + 1.55), (x + (0.5 if x < 50 else -0.5), roof + 0.80, MID + 1.55), (x + (0.5 if x < 50 else -0.5), roof - 0.02, MID + 1.55)]
        p.pipe("kt_copper", run_, 0.045, 0.12, 12)
        fit.collar(p, run_[-1], (0, 1, 0), 0.045, "kt_steel")
    for s in (-1, 1):
        p.tube("kt_strut", (48.2, roof + 2.66, MID + s * 2.66), (52.4, roof + 2.66, MID + s * 2.66), 0.028, 10)
        rod(p, "kt_strut", (48.2, roof + 0.25, MID + s * 2.72), (52.4, roof + 2.55, MID + s * 2.72), 0.020)
    return p.done()


# --- the hold -------------------------------------------------------------------------------------------------------

HOLD = (54.2, 110.4, -7.0, 9.0, 8.025)  # from, to, foot, top, half her width, inside
ALONG, BAY, PORT = 61.5, 14.0, (2.08, 1.30, 1.62)
X0, X1, FOOT, TOP, SIDE = 53.75, 111.0, -7.5, 9.5, 8.60
COLUMNS = 16
WIDE = (X1 - X0) / COLUMNS
#: Where cloth has gone from her: of which breadth, from where to where up her side, by side; and of her top, across it from the +z edge.
TORN = {1: {2: (-8.0, -4.4), 3: (-5.3, -0.5), 9: (-6.1, -2.9), 10: (-3.6, -0.7), 14: (-8.0, -4.6)}, -1: {4: (-8.0, -3.6), 5: (-8.0, -0.4), 11: (-3.8, -0.5), 12: (-8.0, -0.6)}}
BARE = {1: (8.1, 12.6), 2: (3.9, 12.4), 8: (-1.0, 3.8), 11: (12.0, 18.0), 12: (8.3, 18.0)}
#: The frame that stands out between one leaf and the next, and how far. Of one on each side the upper part is gone.
STANDS, BROKEN = 2.4, {(1, 1): 1.2, (-1, 3): 3.4}
#: How far each pair of frames goes on over her top, where the leaves were wound up to from both sides.
OVER = (4.2, 0.0, 6.4, 0.0, 3.0)


def sewn_on(p, mat, one, other, out):
    """Cloth between two rows of places that are not as many: each (u, v, what stands there), from the least u to the most."""
    i, j, slot = 0, 0, p._slot(mat)
    while i < len(one) - 1 or j < len(other) - 1:
        if j == len(other) - 1 or i < len(one) - 1 and one[i + 1][0] <= other[j + 1][0]:
            ring, i = (one[i], other[j], one[i + 1]), i + 1
        else:
            ring, j = (one[i], other[j], other[j + 1]), j + 1
        f = p.bm.faces.new([q[2] for q in ring])
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
        f.material_index, f.smooth = slot, True
        p.inward.append((f, f.calc_center_median() + out))
        at_ = {q[2]: (q[0], q[1]) for q in ring}
        p.lay(f, [at_[l.vert] for l in f.loops])


def torn_along(kind, a, b, seed):
    """The line one breadth of cloth parted along, from a to b across it: how far up from where most of it went, in metres, for any place between. No two parted
    the same way: 0, aslant; 1, hollow, and deepest near one side; 2, straight but for one long tongue that held; 3, along, then up, then along again; 4, two bites;
    5, aslant the other way and hollow. And all of them in curves, long pulls and short, for a yarn lets go one after another."""
    r, q = random.Random(seed * 17 + kind), Vector((seed * 3.7, 1.3, seed * 0.77))
    at_, wide, much = r.uniform(0.28, 0.72), r.uniform(0.10, 0.16), r.uniform(0.8, 1.15)
    bump = lambda t, c, w: math.exp(-((t - c) / w) ** 2)
    shape = (lambda t: 0.85 * (t - 0.5), lambda t: 0.95 * bump(t, at_, 0.28) - 0.35, lambda t: 0.22 - 1.05 * bump(t, at_, wide), lambda t: 0.80 * ease((t - at_) / 0.22 + 0.5) - 0.40,
             lambda t: 0.62 * bump(t, 0.24, 0.15) + 0.80 * bump(t, 0.74, 0.17) - 0.35, lambda t: 0.60 * (0.5 - t) + 0.55 * bump(t, at_, 0.22) - 0.15)[kind]

    def up(u):
        small = sum(h * noise.noise(Vector((u * f, f, 0)) + q) for f, h in ((1.1, 0.26), (3.1, 0.13), (7.5, 0.060), (17.0, 0.028)))
        return much * shape((u - a) / (b - a)) + small
    return up


ROOT = 1.5  # how far back from a tear the cloth is moved by it, where nothing holds it sooner


def ease(t):
    """From 0 to 1, with neither a jolt at the start nor at the end."""
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class Tear:
    """How one breadth of cloth ends where the rest of it was torn off, from a to b across it. It parted in tongues, with a slit between each and the next; and each
    has rolled up, by as much and as tightly as it took it: cloth that is coated on one side does, when that side dries. `long`: how much further it goes than
    the line it all tore along; `curl`: how far it rolls, 1 for the outermost sheet."""

    def __init__(self, a, b, seed, root, line, many=4, long=0.0, curl=1.0):
        r = random.Random(seed * 101 + 7)
        cuts = sorted(a + (b - a) * (k + 0.5 + r.uniform(-0.38, 0.38)) / many for k in range(many))
        self.a, self.b, self.seed, self.long, self.root, self.line = a, b, seed, long * root / ROOT, root, line
        self.slits = [(c, r.choice((0.12, 0.25, 0.45, 0.8)) * r.uniform(0.7, 1.2)) for c in cuts]

        def one():
            """Tight and more than half round, or wide and hardly begun; and what has rolled is about as long as that takes."""
            wide, most = r.choice(((0.095, 3.7), (0.12, 3.1), (0.16, 2.6), (0.22, 2.1), (0.32, 1.2), (0.45, 0.7)))
            wide, most = wide * r.uniform(0.85, 1.2), most * r.uniform(0.75, 1.1) * curl
            return wide, min(0.95, wide * most * r.uniform(0.95, 1.3)), most, r.uniform(-0.16, 0.16), r.uniform(-0.04, 0.10)
        self.tongues, self.whole = [one() for _ in range(many + 1)], (0.20, 0.22 * curl, 1.0 * curl, 0.0, 0.0)

    def across(self, coarse, parts):
        """The places across it that its last stretch has: those of `coarse`, more between, and both edges of every slit."""
        us = sorted({*coarse, *(x + (y - x) * t / parts for x, y in zip(coarse, coarse[1:]) for t in range(1, parts))})
        us = [u for u in us if u in (us[0], us[-1]) or all(abs(u - c) > 0.030 for c, _ in self.slits)]
        return sorted([*us, *(c + d for c, _ in self.slits for d in (-0.006, 0.006))])

    def there(self, u, d):
        return not any(abs(u - c) < 0.006 and d < deep for c, deep in self.slits)

    def lies(self, u, d):
        """Of a place `d` metres from the torn end of the page: how far that is along the cloth from the line it tore along; where the cloth begins to roll; how
        far round it has gone by there, on what radius, and how far it leans across."""
        edge = min(0.80 * self.root, self.line(u) * self.root / ROOT - self.long + 0.05 * noise.noise(Vector((u * 2.9, self.seed * 2.1, 9))))
        k = sum(c < u for c, _ in self.slits)
        left, right = self.slits[k - 1] if k else (self.a, 0.0), self.slits[k] if k < len(self.slits) else (self.b, 0.0)
        t = (u - left[0]) / max(right[0] - left[0], 1e-6)
        deep = left[1] + (right[1] - left[1]) * t
        own = max(0.0, 1 - d / max(deep, 1e-3)) ** 0.6 if deep > 0 else 0.0
        r, much, most, lean, cup = (w + (q - w) * own for w, q in zip(self.whole, self.tongues[k]))
        for c, _ in self.slits:  # a corner of a tongue is not left square
            edge += 0.07 * math.exp(-((u - c) / 0.09) ** 2)
        much *= 1 + 0.55 * noise.noise(Vector((u * 1.3, self.seed * 1.3, 4)))
        return edge + d * (1 - edge / self.root), edge + max(0.05, much), r, most, lean, cup * (2 * t - 1) ** 2


def side_of(p, on, spans, high, torn, seed, ports=(), fine=0.36, tied=True):
    """One face of the hold: a breadth of cloth from each of `spans` to the next, `high` = (foot, top) of it, laid on bars; `torn` says of which how much is
    gone, and round what is left of it the cloth has curled out and gone stiff."""
    y0, y1 = high
    ribs = [y0 + (y1 - y0) * n / 6 for n in range(7)]
    first, pitch = y0 + 0.03 + (y1 - y0 - 0.06) * 2 / 90, (y1 - y0 - 0.06) * 5 / 90  # where the straps are tied down, up along them

    def bows(u, v, k, d):
        """There is more of it than there is room for, and it is held only where a strap is tied down: between one tie and the next it stands up in a bow, and
        from every tie a few folds go out into it."""
        a = (v - first) / pitch
        n, near = round(a), abs(a - round(a)) * pitch
        left = u - spans[k] < spans[k + 1] - u
        much = 0.75 + 0.75 * noise.noise(Vector((n * 1.37 + seed, k * 2.1 + (0 if left else 7.7), 5)))
        far, turn = math.hypot(d, near), math.atan2(v - first - n * pitch, d + 0.02)
        fold = math.cos(turn * 5 + 2.0 * noise.noise(Vector((n * 0.9, k + (0.5 if left else 0.0), 8)))) * math.exp(-far / (0.55 + 0.35 * much)) * min(1.0, far / 0.25)
        if high == (FOOT, TOP):  # deeper below the leaves, where there is room for it
            much *= 1.0 + 0.9 * min(1.0, max(0.0, (0.4 - v) / 1.5))
        return much * (0.080 * math.sin(math.pi * near / pitch) ** 2 * math.exp(-d / 0.55) * min(1.0, 0.25 + d / 0.12) + 0.018 * fold)

    def off(u, v, k):
        a, b = spans[k], spans[k + 1]
        d, e = min(u - a, b - u), min(abs(v - y) for y in ribs)
        t = math.sin(math.pi * min(1.0, max(0.0, (u - a) / (b - a))))
        return 0.045 / (1 + (d / 0.10) ** 2) + 0.030 * t / (1 + (e / 0.10) ** 2) + t * (0.15 * noise.noise(Vector((k * 3.3, v * 0.28, seed + 0.5))) - 0.010) + 0.042 * rough(v, u, seed + k, 1.7) * t ** 0.6 + (bows(u, v, k, d) if tied else 0.0)

    def sheet(k, lo, hi, tear):
        """`tear`: -1, its lower edge is torn; 1, its upper."""
        a, b = spans[k], spans[k + 1]
        us = spread(a, b, 12, 0.5 if tied else 0.4)
        end, root = lo if tear < 0 else hi, ROOT
        if tear < 0 and any(a - 1.4 < q < b + 1.4 for q in ports):  # the casting of a port holds it
            root = min(root, PORT[2] - 1.16 - end)
        stop = end - tear * root
        if tear:  # its last stretch is drawn by itself, finer
            lo, hi = (stop, hi) if tear < 0 else (lo, stop)
        n = max(3, round((hi - lo) / fine))
        vs = [lo + (hi - lo) * i / n for i in range(n + 1)]
        holes = [q for q in ports if a - 1.5 < q < b + 1.5]
        for q in holes:
            for g, cuts in ((us, (q - 1.36, q + 1.36)), (vs, (PORT[2] - 0.96, PORT[2] + 0.96))):
                for c in cuts:
                    i = min(range(len(g)), key=lambda i: abs(g[i] - c))
                    if 0 < i < len(g) - 1 and g[0] < c < g[-1]:
                        g[i] = c

        lie = lambda u, v: on(u, v, off(u, v, k))
        there = lambda u, v: not any(abs(u - q) < 1.36 and abs(v - PORT[2]) < 0.96 for q in holes)
        mat = "kt_crate" if (k * 7 + seed) % 11 else "kt_crate_new"
        if tear:  # but for one row, that has as many places on one side as this and on the other as that
            vs = vs[1:] if tear < 0 else vs[:-1]
        rest_ = lay(p, mat, us, vs, lie, there)
        if not tear:
            return
        side = (on(a, end + 0.05) - on(a, end - 0.05)).normalized() * tear  # the way the torn part went

        def end_of(t, u, d, deep=0.0, back=0.0):
            # It goes on from the rest of the page, which has fewer places across: there it lies as that does, and comes to its own by degrees.
            i = min(max(next((i for i, q in enumerate(us) if q > u), len(us)) - 1, 0), len(us) - 2)
            as_was = lambda v: lie(us[i], v).lerp(lie(us[i + 1], v), (u - us[i]) / (us[i + 1] - us[i])) - on(u, v, off(u, v, k))
            if d >= root:
                return on(u, stop, off(u, stop, k)) + as_was(stop) - on.way(stop) * (deep + back)
            c, start, r, most, lean, cup = t.lies(u, d)
            far = max(0.0, start - c)
            v = end - tear * max(c, start)
            n = on.way(v)
            turn = min(far / r, most)
            rest = far - turn * r
            out = n * math.cos(turn) - side * math.sin(turn)
            # Stiff cloth does not lie in one curve: it goes in shallow facets, deeper toward its end.
            crumple = (0.05 * noise.noise(Vector((u * 2.6, c * 2.6, t.seed))) + 0.010 * noise.noise(Vector((u * 5, c * 5, t.seed)))) * min(1.0, far * 2.5)
            m = on(u, v, off(u, v, k) * (1 - 0.3 * min(1.0, deep * 20) * (1 - d / root))) + as_was(v) * ease((d - 0.25) / (root - 0.25)) + side * (r * math.sin(turn) + rest * math.cos(turn)) + n * (r * (1 - math.cos(turn)) + rest * math.sin(turn))
            to = min(b - 0.03 - u, max(a + 0.03 - u, lean * far)) if a + 0.03 < u < b - 0.03 else 0.0  # it leans no further than its own breadth: past that are other people's hatches
            return m + (on(a + 1, v) - on(a, v)) * to + out * (crumple + cup * min(1.0, far * 1.6) - deep - back)

        near = high == (FOOT, TOP)  # her sides one comes close to, and not her top
        line = torn_along((k * 5 + seed + (tear > 0) * 3) % 6, a, b, seed * 9 + k + (tear > 0) * 50)
        for t, front, behind, deep, across, step in (
                (Tear(a, b, seed * 9 + k, root, line, 3 + (k + seed) % 3), mat, "kt_scrim", 0.0, (us, 7 if near else 3), 11 if near else 7),
                (Tear(a, b, seed * 31 + k * 5, root, line, 3, 0.17, 0.75), "kt_scrim", "kt_foil", 0.045, (us, 4 if near else 2), 7 if near else 4),
                (Tear(a, b, seed * 57 + k * 7, root, line, 2, 0.30, 0.35), "kt_foil", "kt_foil", 0.075, (us, 3 if near else 1), 4 if near else 3)):
            across = t.across(*across)
            ds = [root * (0.84 * (i / step) ** 2.3 + 0.16 * i / step) for i in range(step + 1)]
            order = ds if tear < 0 else ds[::-1]
            flat = lambda u, d: (u, end - tear * d)
            for turned in (False, True):
                if deep or turned:  # further in than that nobody sees what is under it, nor its back
                    order = [d for d in order if d <= 0.56 * root]
                last = lay(p, behind if turned else front, across, order, lambda u, d: end_of(t, u, d, deep, 0.004 if turned else 0.0), t.there, turned, flat=flat)
                if deep == 0.0 and not turned:  # and the two are one cloth
                    a_, b_ = (0, len(order) - 1) if tear < 0 else (len(vs) - 1, 0)
                    sewn_on(p, mat, [(q, vs[a_], rest_.get((i, a_)) or p.bm.verts.new(lie(q, vs[a_]))) for i, q in enumerate(us)], [(q, stop, last[i, b_]) for i, q in enumerate(across)], on.way(stop))
            if deep < 0.07:
                fray(p, front, across[1:-1], lambda u: (end_of(t, u, 0.0, deep), end_of(t, u, 0.06, deep)), (18 if near else 10) if deep == 0 else 8, 0.03, 0.34, 0.007, seed * 11 + k)

    def left_on(k, side_, lo, hi):
        """Nor did it part along a ruler at either side: there a strip of it stayed under the strap that is gone, here as wide as a thumb and there as an arm is long, and has
        curled out. `side_`: 1, along the lower of its two long edges; -1, along the other."""
        u0, r, s1 = spans[k] if side_ > 0 else spans[k + 1], random.Random(seed * 211 + k * 7 + side_), seed * 3.3 + k + side_ * 0.37
        beside = k - 1 if side_ > 0 else k + 1
        n = max(6, round((hi - lo) / (0.048 if high == (FOOT, TOP) else 0.10)))
        vs = [lo + (hi - lo) * i / n for i in range(n + 1)]
        big = [(r.uniform(lo, hi), r.uniform(0.16, 0.50), r.uniform(0.09, 0.30)) for _ in range(max(2, round((hi - lo) / 0.95)))]
        across = (on(u0 + 1, 0) - on(u0, 0)) * side_

        def spot(t, v, deep=0.0, share=1.0):
            bite = lambda f, z: noise.noise(Vector((v * f, s1, z)))
            wide = 0.075 + sum(h * math.exp(-((v - c) / w) ** 2) for c, h, w in big) + 0.13 * bite(1.3, 1) + 0.075 * bite(4.1, 2) + 0.040 * bite(10.0, 3) + 0.018 * bite(21.0, 4)
            wide = share * 0.40 * math.tanh(max(0.030, wide) / 0.40)
            far, n_ = t * wide, on.way(v)
            turned, tight = max(0.0, far - 0.030), 0.055 + 0.50 * wide * (0.8 + bite(0.9, 6))
            turn = min(turned / tight, (1.15 + 1.9 * bite(1.7, 7)) * (1.0 if deep == 0 else 0.55))
            rest = turned - turn * tight
            lies = 0.5 * (off(u0, v, beside) if 0 <= beside < len(spans) - 1 else 0.045) + 0.5 * 0.045
            c = on(u0, v, lies - 0.004) + across * max(min(far, 0.012), min(far, 0.030) + tight * math.sin(turn) + rest * math.cos(turn)) + n_ * (tight * (1 - math.cos(turn)) + rest * math.sin(turn) + 0.10 * turned * bite(3.3, 8))
            return c - (n_ * math.cos(turn) - across * math.sin(turn)) * deep
        mat = "kt_crate" if (k * 7 + seed) % 11 else "kt_crate_new"
        ts = [0.0, 0.16, 0.36, 0.58, 0.80, 1.0]
        for front, behind, deep, share in ((mat, "kt_scrim", 0.0, 1.0), ("kt_foil", "kt_foil", 0.022, 1.12)):
            for back in (False, True):
                flat = lambda t, v: (u0 + side_ * t * 0.3, v)
                lay(p, behind if back else front, ts if deep == 0 else ts[::2] + [1.0], vs if deep == 0 else vs[::2] + [vs[-1]] * (n % 2), lambda t, v: spot(t, v, deep + 0.004 * back, share), None, back != (side_ < 0), flat=flat)
        fray(p, mat, vs[1:-1], lambda v: (spot(1.0, v), spot(0.8, v)), round((hi - lo) * 3), 0.02, 0.16, 0.006, seed * 5 + k)

    for k in range(len(spans) - 1):
        gone = torn.get(k)
        if not gone:
            sheet(k, y0, y1, 0)
            continue
        for side_, beside in ((1, k - 1), (-1, k + 1)):
            lo, hi = max(y0, gone[0]), min(y1, gone[1])
            n0, n1 = torn.get(beside, (99, 99))  # where the next breadth is gone too there is nothing for it to have stayed on
            for c, d in ((lo, min(hi, n0)), (max(lo, n1), hi)):
                if d - c > 0.5 and 0 <= beside < len(spans) - 1:
                    left_on(k, side_, c, d)
        if gone[1] < y1:
            sheet(k, gone[1], y1, -1)
        if gone[0] > y0:
            sheet(k, y0, gone[0], 1)
        # What was under it: a last sheet, crushed on to the plate, over bars.
        a, b = spans[k], spans[k + 1]
        g0, g1 = max(y0, gone[0] - 1.6), min(y1, gone[1] + 1.6)
        lay(p, "kt_foil", spread(a - 0.35, b + 0.35, 20), spread(g0, g1, max(6, round((g1 - g0) / 0.22))), lambda u, v: on(u, v, -0.130 + 0.022 * noise.noise(Vector((u * 1.7, v * 1.7, k))) + 0.030 * abs(noise.noise(Vector((u * 4, v * 4, k + 3))))))
    # Over each long joint a strap with its studs, where there is cloth to either hand.
    for k in range(len(spans)):
        u = min(max(spans[k], spans[0] + 0.05), spans[-1] - 0.05)
        cut = [torn[q] for q in (k - 1, k) if q in torn]
        runs, vs = [[]], [y0 + 0.03 + (y1 - y0 - 0.06) * i / 90 for i in range(91)]
        ties = set(vs[2::5])
        for v in vs:
            if any(c[0] - 0.4 < v < c[1] + 0.4 for c in cut):
                runs.append([])
            else:
                runs[-1].append(v)
        for run_ in runs:
            if len(run_) > 1:
                # It lies on the cloth, and is lifted by it where that stands up.
                strap(p, lambda v, d: on(u + d, v, max(0.053, 0.016 + off(u + d, v, min(max(k if d > 0 else k - 1, 0), len(spans) - 2)))), run_ if high == (FOOT, TOP) else sorted({*run_[::2], run_[-1]}), 0.045, on)
                for v in (v for v in run_ if v in ties):
                    p.lathe("kt_steel", on.where(u, v, 0.053) @ at(0, 0, 0, 0, FACE), [(0.026, 0), (0.020, 0.009), (0, 0.012)], 6)


#: Where, along each side of the hold, one big enough for a body gets in under the cloth.
MANHOLE = {1: 94.0, -1: 75.0}


def side_things(p):
    """What went along the foot of the hold's sides, for hands and for what the leaves were filled from: a rail on feet, from frame to frame; under it two pipes,
    and at every frame two more, up from those to the leaf beside it. And a lid a body can get in by."""
    for s in (1, -1):
        z = MID + s * SIDE
        yaw = 0 if s > 0 else 180
        for k in range(4):
            a, b = 54.5 + BAY * k + 0.86, min(54.5 + BAY * (k + 1), X1 - 0.7) - 0.86
            y = FOOT + 0.98
            p.tube("kt_rail", (a, y, z + s * 0.20), (b, y, z + s * 0.20), 0.0175, 8)
            n = round((b - a) / 1.2)
            for i in range(n + 1):
                x = a + 0.05 + (b - a - 0.10) * i / n
                p.tube("kt_strut", (x, y, z - s * 0.10), (x, y, z + s * 0.19), 0.013, 6)
                p.box("kt_alu", at(x, y, z + s * 0.075), (0.11, 0.11, 0.012), 0)
                p.box("kt_steel", at(x, y, z + s * 0.20), (0.044, 0.052, 0.052), 0)
            for r, d, mat in ((0.045, 0.0, "kt_lag"), (0.028, 0.115, "kt_copper")):
                y1, x1 = FOOT + 0.34 + d, a + 0.12 + d * 1.3
                p.pipe(mat, [(b, y1, z + s * 0.16), (x1, y1, z + s * 0.16), (x1, -0.78, z + s * 0.16), (x1, -0.62, z + s * 0.02), (x1, -0.62, z - s * 0.10)], r, 0.12, 8)
                p.lathe("kt_steel", at(b, y1, z + s * 0.16, 0, 0, -90), [(0, 0.05), (r + 0.030, 0.05), (r + 0.030, 0.0), (r, -0.01)], 12)
                p.lathe("kt_alu", at(x1, -0.62, z + s * 0.045, 0, FACE * s), [(r + 0.055, 0), (r + 0.055, 0.010), (r + 0.012, 0.016), (r + 0.012, 0.045), (r, 0.045)], 10)
            for i in range(9):  # held in pairs
                x = a + 0.9 + (b - a - 1.2) * i / 8
                p.box("kt_alu", at(x, FOOT + 0.40, z + s * 0.165), (0.05, 0.26, 0.012 + 0.10), 0)
                p.box("kt_alu", at(x, FOOT + 0.40, z + s * 0.02), (0.05, 0.12, 0.24), 0)
            for i in range(4):
                p.box("kt_alu", at(a + 0.20, FOOT + 1.6 + i * 1.35, z + s * 0.165), (0.30, 0.05, 0.11), 0)
                p.box("kt_alu", at(a + 0.20, FOOT + 1.6 + i * 1.35, z + s * 0.02), (0.12, 0.05, 0.24), 0)
        # The lid.
        m = at(MANHOLE[s], -4.15, z + s * 0.085, yaw)
        lid(p, m)
        lay_over(p, m @ at(0, 0.36, 0.060), "hatch_b", 0.12, 0.2, 0.003, 0.3)


#: Her two ends: how high up each of their five breadths of cloth is cut and laced again; of which end's which breadth that has let go, and from which eyelet to which; and how far apart they are.
CUT, LET_GO, EYELETS = (2.15, 7.35, -5.75, 7.75, -2.3), {13: {0: (4, 11), 3: (9, 13)}, 11: {4: (3, 9)}}, 0.155


def end_wall(p, x, yaw, seed):
    """One end of the hold: what the waist goes into, or what the neck comes out of. Whatever pulls on her pulls here, so that from the casting round the hole
    four girders go out to the corners of the box, over the cloth. The cloth between is laid on bars, as at her sides; and here is where one climbed."""
    on, neck_ = Flat(at(x, 0, MID, yaw)), x == X1
    hole = (lambda u, v: math.hypot(u, v - 1.0) < 5.25) if neck_ else (lambda u, v: math.dist((u, v), held_in(u, v, 0, 1.5, 7.6, 5.0, 0.62)) < 0.01)
    us, ribs = [-SIDE + SIDE * 2 * k / 5 for k in range(6)], [FOOT + (TOP - FOOT) * n / 6 for n in range(7)]
    foil = lambda u, v: on(u, v, -0.02 + 0.014 * noise.noise(Vector((u * 5, v * 5, seed))) + 0.008 * noise.noise(Vector((u * 13, v * 13, seed))))
    for k in range(5):
        a, b, cut = us[k], us[k + 1], CUT[k]
        gone = LET_GO[seed].get(k)
        many = int((b - a - 0.10) / EYELETS)

        def off(u, v):
            t = math.sin(math.pi * (u - a) / (b - a))
            e, d = min(abs(v - y) for y in ribs), abs(v - cut)
            q = 0.045 / (1 + (min(u - a, b - u) / 0.10) ** 2) - 0.06 * t + 0.034 * t / (1 + (e / 0.10) ** 2) + 0.030 * rough(v, u, seed + k, 1.6) * t
            return q + 0.010 * math.cos(math.tau * (u - a) / 0.23) * math.exp(-d / 0.15) * t

        def lie(u, v):
            """Where the cord has gone the upper hem hangs out, and has curled."""
            away = 0.0
            if gone and v > cut:
                at0, at1 = a + 0.05 + EYELETS * gone[0], a + 0.05 + EYELETS * gone[1]
                away = 0.34 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u - at0) / (at1 - at0))))) ** 0.8 * max(0.0, 1 - (v - cut) / 0.75) ** 2
            return on(u, v + away * 0.5, off(u, v) + away)
        for v0, v1 in ((FOOT, cut - GAP), (cut + GAP, TOP)):
            n = max(3, round((v1 - v0) / 0.27))
            vs = spread(v0, v1, n, 0.35)
            lay(p, "kt_crate" if (k + seed) % 4 else "kt_crate_new", spread(a, b, 16, 0.4), vs, lie, lambda u, v: not hole(u, v))
        lay(p, "kt_foil", spread(a, b, 22), spread(cut - 0.16, cut + (0.62 if gone else 0.16), 9 if gone else 5), foil, lambda u, v: not hole(u, v))
        laced(p, lambda n, side: None if n >= many else on_cloth(lie, on, a + 0.05 + (n + 0.5) * (b - a - 0.10) / many, cut + (GAP + 0.030) * side, side > 0), seed=seed + k, gone=(lambda n: gone[0] <= n <= gone[1]) if gone else None)
    clear = lambda u, v: hole(u * 0.93, 1.0 + (v - 1.0) * 0.93)
    for k in range(1, 5):
        runs = [[]]
        for v in spread(FOOT + 0.05, TOP - 0.05, 80):
            if hole(us[k], v):
                runs.append([])
            else:
                runs[-1].append(v)
        for run_ in runs:
            if len(run_) > 1:
                strap(p, lambda v, d: on(us[k] + d, v, 0.053), run_, 0.045, on)
                for v in run_[2::5]:
                    p.lathe("kt_steel", on.where(us[k], v, 0.053) @ at(0, 0, 0, 0, FACE), [(0.026, 0), (0.020, 0.009), (0, 0.012)], 6)
    # The girders: a web on a flange, a gusset at either end bolted down, a few lightening holes.
    cy = 1.0 if neck_ else 1.5
    for a in (-1, 1):
        for b in (-1, 1):
            root = Vector((a * 3.98, cy + b * 3.98)) if neck_ else Vector((a * 4.00, cy + b * 2.72))
            tip = Vector((a * (SIDE - 0.42), (TOP if b > 0 else FOOT) - b * 0.42))
            d = tip - root
            long, m = d.length, on.m @ at((root.x + tip.x) / 2, (root.y + tip.y) / 2, 0.075, 0, 0, math.degrees(math.atan2(d.y, d.x)))
            shell(p, "kt_strut", m, (long, 0.20, 0.024), 0.006, 0.003)
            holes = [moved(rounded(0.42, 0.085, 0.042, 5), (i + 0.5) * long / 7 - long / 2, 0) for i in range(7)]
            pierced(p, "kt_strut", m @ at(0, 0, 0.115, 0, 90), rounded(long - 0.10, 0.20, 0.03, 3), holes, 0.014, 0.002)
            shell(p, "kt_strut", m @ at(0, 0, 0.222), (long - 0.10, 0.11, 0.014), 0.005, 0.003)
            for e in (-1, 1):
                g = m @ at(e * (long / 2 - 0.22), 0, 0.016)
                shell(p, "kt_alu", g, (0.62, 0.46, 0.016), 0.05, 0.004)
                for i in (-0.22, 0.0, 0.22):
                    for j in (-0.17, 0.17):
                        bolt(p, g @ at(i, j, 0.008, 0, FACE), 0.019, "kt_steel")
            for i in range(1, 12):
                for j in (-0.075, 0.075):
                    p.lathe("kt_steel", m @ at(long * i / 12 - long / 2, j, 0.012, 0, FACE), [(0.022, 0), (0.017, 0.010), (0, 0.013)], 5)
    # Up one edge the grabs, up the other a rail, and one across at the foot, on feet through the cloth to a bar.
    for i in range(47):
        y = FOOT + 0.42 + i * 0.35
        m = on.where(-SIDE + 1.05, y, 0.0)
        if abs(y - (FOOT + 1.05)) > 0.12:
            a, b, c, d = (m @ Vector(q) for q in ((-0.19, 0, -0.08), (-0.19, 0, 0.19), (0.19, 0, 0.19), (0.19, 0, -0.08)))
            p.tube("kt_rail", a, b, 0.012, 5), p.tube("kt_rail", m @ Vector((-0.20, 0, 0.185)), m @ Vector((0.20, 0, 0.185)), 0.0135, 6), p.tube("kt_rail", c, d, 0.012, 5)
    for a, b in (((SIDE - 0.78, FOOT + 1.5), (SIDE - 0.78, TOP - 1.3)), ((-SIDE + 0.35, FOOT + 1.05), (SIDE - 0.35, FOOT + 1.05))):
        a, b = Vector(a), Vector(b)
        p.tube("kt_rail", on(*a, 0.22), on(*b, 0.22), 0.0200, 10)
        n = round((b - a).length / 1.35)
        for i in range(n + 1):
            c = a.lerp(b, (i + 0.12) / (n + 0.24))
            m = on.where(c.x, c.y, 0.0)
            p.tube("kt_strut", m @ Vector((0, 0, -0.06)), m @ Vector((0, 0, 0.21)), 0.014, 7)
            p.lathe("kt_alu", m @ at(0, 0, 0.045, 0, FACE), [(0.070, 0), (0.062, 0.012), (0.022, 0.018)], 9)
            p.box("kt_steel", m @ at(0, 0, 0.22), (0.052, 0.052, 0.052), 0)
        for c, e in ((a, a - b), (b, b - a)):
            e = e.normalized() * 0.012
            p.tube("kt_steel", on(*(c - e), 0.22), on(*(c + e), 0.22), 0.025, 10)
    # A lid; and from the casting a lot of cable, out to a box by the edge, and out of that one lead over the corner to her side.
    lid(p, on.where(6.55, -0.9, 0.05), 0.80, 1.05, "hatch_b")
    # (Along the edge it lies outside the girders' feet.)
    path = [(-5.62, 2.9), (-6.15, 3.15), (-6.75, 3.4), (-6.80, 2.6), (-6.80, 1.7), (-6.80, 0.8), (-6.80, 0.0)] if neck_ else [(-4.25, 2.9), (-5.1, 2.95), (-6.0, 3.0), (-6.75, 2.75), (-6.80, 1.9), (-6.80, 0.95), (-6.80, 0.0)]
    ways = []
    for i, c in enumerate(path):
        d = Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])
        ways.append(on.where(*c, 0.055) @ at(0, 0, 0, 0, 0, math.degrees(math.atan2(d.y, d.x)) - 90))
    clamped(p, ways, 7, seed, 0.090)
    box = on.where(-6.80, -0.55, 0.05)
    shell(p, "kt_plate_new", box @ at(0, 0, 0.10), (0.62, 0.86, 0.20), 0.030, 0.008)
    pierced(p, "kt_alu", box @ at(0, 0, 0.205), rounded(0.66, 0.90, 0.035, 4), [rounded(0.50, 0.74, 0.02, 4)], 0.018, 0.004)
    for a in (-1, 1):
        for b in (-0.40, -0.13, 0.13, 0.40):
            bolt(p, box @ at(a * 0.29, b, 0.214, 0, FACE), 0.010, "kt_steel")
    g = box @ at(-0.31, 0.1, 0.10, 0, 0, 90)
    line = [box @ Vector((-0.30, 0.1, 0.10)), box @ Vector((-0.46, 0.10, 0.12)), on.m @ Vector((-7.40, -0.75, 0.10)), on.m @ Vector((-8.10, -0.95, 0.10)), on.m @ Vector((-SIDE - 0.02, -1.00, 0.13)), on.m @ Vector((-SIDE - 0.12, -1.00, 0.03)), on.m @ Vector((-SIDE - 0.12, -1.00, -0.42)), on.m @ Vector((-SIDE + 0.05, -1.00, -0.52))]
    p.pipe("kt_cable", curve(line, 0.05), 0.024, 0.0, 9)
    p.lathe("kt_steel", g, [(0, 0), (0.044, 0), (0.044, 0.010), (0.034, 0.014), (0.032, 0.05), (0.024, 0.058)], 12)
    for c in ((-7.40, -0.75), (-8.10, -0.95)):
        m = on.where(*c, 0.056)
        p.box("kt_steel", m @ at(0, 0, 0.070), (0.032, 0.11, 0.005), 0.001)
        for b in (-0.05, 0.05):
            bolt(p, m @ at(0, b, 0.0, 0, FACE), 0.009, "kt_steel")
            p.tube("kt_steel", m @ Vector((0, b, 0)), m @ Vector((0, b, 0.07)), 0.007, 6)
    # Somebody's patch, sewn on over a hole: long stitches, and not quite square.
    for u, v, w, h, turn in ((4.4, 7.9, 1.25, 0.85, 7), (-1.0, -6.35, 0.95, 0.70, -5)):
        m = on.where(u, v, 0.0) @ at(0, 0, 0, 0, 0, turn)
        lift = lambda a, b: m @ Vector((a, b, 0.072 + 0.012 * noise.noise(Vector((a * 3, b * 3, u))) - 0.035 * max(0.0, max(abs(a) * 2 / w, abs(b) * 2 / h) - 0.90) * 10 * 0.5))
        lay(p, "kt_crate_new", spread(-w / 2, w / 2, 12), spread(-h / 2, h / 2, 9), lift)
        q = [(-w / 2 + 0.03, -h / 2 + 0.03), (w / 2 - 0.03, -h / 2 + 0.03), (w / 2 - 0.03, h / 2 - 0.03), (-w / 2 + 0.03, h / 2 - 0.03)]
        for (a, b), _ in spots([*q, q[0]], 0.085):
            across_ = 0 if abs(abs(b) - h / 2 + 0.03) < 0.002 else 90
            p.box("kt_cord", m @ at(a, b, 0.060, 0, 0, across_ + 62), (0.062, 0.007, 0.007), 0)


NAMED = (1, 1)  # the side and the bay her name is on


def hold():
    """The cargo's box: cloth, paler than anything on her, so that the sun should not get at the ice."""
    p = Raw("HullHold")
    spans = [X0 + WIDE * k for k in range(COLUMNS + 1)]
    ports = [ALONG + BAY * k for k in range(4)]
    for s in (1, -1):
        on = Flat(at(0, 0, MID + s * SIDE)) if s > 0 else Flat(at(X0 + X1, 0, MID - SIDE, 180))
        if s > 0:
            side_of(p, on, spans, (FOOT, TOP), TORN[1], 3, ports, 0.33)
        else:  # seen from there it runs the other way
            side_of(p, on, spans, (FOOT, TOP), {COLUMNS - 1 - k: v for k, v in TORN[-1].items()}, 5, [X0 + X1 - q for q in ports], 0.52)
    side_of(p, Flat(at(0, TOP, MID + SIDE, 0, -90)), spans, (0.0, SIDE * 2), {k: v for k, v in BARE.items()}, 7, fine=0.70)
    side_of(p, Flat(at(0, FOOT, MID - SIDE, 0, 90)), spans, (0.0, SIDE * 2), {}, 9, fine=1.2, tied=False)
    side_things(p)
    for x, yaw, seed in ((X0, -90, 11), (X1, 90, 13)):
        end_wall(p, x, yaw, seed)
    # Her name, on the side the ship lies on, on whole cloth between two of the frames; and what grit and sun left.
    tree = BVHTree.FromBMesh(p.bm)
    lay_over(p, at(75.5, -5.1, MID + SIDE), "name", 2.05, 0.30, 0.022, 0.8, tree)
    # (Its number goes over her name there, not into it.)
    # How one got up her: a line of grabs beside a frame, on each side; a small hatch at the foot of it; and which bay it is.
    for s in (1, -1):
        for bay in (0, 1, 2, 3):
            x = min(54.5 + BAY * (bay + (0 if s > 0 else 1)), X1 - 0.7) + s * 1.22
            m = at(x, 0, MID + s * SIDE, 0 if s > 0 else 180)
            lay_over(p, m @ at(0.95, -3.15 if (s, bay) == NAMED else -4.35, 0), "n%d" % (bay + 1), 0.55, 0.2, 0.022, 0.5, tree)
            if bay % 2 == (0 if s > 0 else 1):
                for i in range(47):
                    y = FOOT + 0.45 + i * 0.35
                    a, b, c, d = (m @ Vector(q) for q in ((-0.19, y, -0.10), (-0.19, y, 0.17), (0.19, y, 0.17), (0.19, y, -0.10)))
                    p.tube("kt_rail", a, b, 0.012, 5), p.tube("kt_rail", m @ Vector((-0.20, y, 0.165)), m @ Vector((0.20, y, 0.165)), 0.0135, 6), p.tube("kt_rail", c, d, 0.012, 5)
                hand_hatch(p, m @ at(0.95, -5.25, 0.045), "hatch_b")
    r = random.Random(4)
    for k in range(9):
        x, y = r.uniform(56, 109), r.uniform(-6, 0)
        if not any(TORN[1].get(int((x + d - X0) / WIDE)) for d in (-1.6, 0, 1.6)):
            lay_over(p, at(x, y, MID + SIDE, 0, 0, r.uniform(0, 360)), "rubbed", r.uniform(1.4, 2.4), 0.35, 0.010, 0.8, tree)
    return p.done()


def lattice(p, a, b, side, wide, r=0.055, web=0.028, every=None, mat="kt_strut"):
    """A girder of tube: two chords `wide` apart along `side`, laced to and fro."""
    a, b, side = Vector(a), Vector(b), Vector(side).normalized() * wide / 2
    n = max(1, round((b - a).length / (every or wide)))
    for s in (-1, 1):
        p.tube(mat, a + side * s, b + side * s, r, 10)
    for k in range(n):
        s = 1 if k % 2 else -1
        p.tube(mat, a.lerp(b, k / n) + side * s, a.lerp(b, (k + 1) / n) - side * s, web, 6)
        p.tube(mat, a.lerp(b, k / n) + side, a.lerp(b, k / n) - side, web, 6)
    p.tube(mat, b + side, b - side, web, 6)


def stands(p, x, s, z, y0, y1):
    """One of the frames between the leaves: two posts of tube well out from her side, tied back to it and to each other, a tie across every bay by turns."""
    far = z + s * STANDS
    n = max(2, round((y1 - y0) / 2.1))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    for d in (-0.55, 0.55):
        p.tube("kt_strut", (x + d, y0 - 0.14, far), (x + d, y1 + 0.14, far), 0.095, 14)
        for k, y in enumerate(ys):
            if y < TOP + 0.3:
                rod(p, "kt_strut", (x + d, y, z - s * 0.02), (x + d, y, far - s * 0.09), 0.050, eye=6)
                p.box("kt_alu", at(x + d, y, z - s * 0.02), (0.26, 0.26, 0.05), 0.006)
            if k < n and ys[k + 1] < TOP + 0.3:
                a, b = ((z, far), (far, z))[k % 2]
                p.tube("kt_strut", (x + d, y, a), (x + d, ys[k + 1], b), 0.036, 8)
            if k == 0:
                p.lathe("kt_steel", at(x + d, y0 - 0.14, far), [(0, -0.02), (0.122, -0.02), (0.122, 0.03), (0.095, 0.035)], 10)  # shut at its foot
            p.lathe("kt_steel", at(x + d, y, far), [(0.095, -0.085), (0.112, -0.080), (0.112, 0.080), (0.095, 0.085)], 8)
    for k, y in enumerate(ys):
        p.tube("kt_strut", (x - 0.55, y, far), (x + 0.55, y, far), 0.050, 10)
        if k < n:
            p.tube("kt_strut", (x - 0.55 if k % 2 else x + 0.55, y, far), (x + 0.55 if k % 2 else x - 0.55, ys[k + 1], far), 0.032, 8)


def rag(p, r, a, b, down, out, long, n=12, rows=16, mat="kt_foil"):
    """Foil that was the lining of a wall, held along one edge from a to b and torn loose below: it was thrown out when the air went, and has kept the
    shape it had then. It tore in two, each as broad at its end as at its root, and each is creased across where it was folded for a hundred years.
    `down` is the way it goes from there, `out` the way it falls over."""
    a, b, down, out = Vector(a), Vector(b), Vector(down).normalized(), Vector(out).normalized()
    seed, wide, side = r.uniform(0, 99), (b - a).length, (b - a).normalized()
    cut = r.uniform(0.36, 0.64)
    us = [k / rows for k in range(rows + 1)]
    for k, (v0, v1) in enumerate(((0.0, cut - 0.01), (cut + 0.01, 1.0))):
        m, w_ = max(4, round(n * (v1 - v0))), (v1 - v0) * wide
        end = r.uniform(0.75, 1.0) if k == 0 else r.uniform(0.45, 0.8)
        # Along it: which way it goes, to a crease, and on from there; and the creases run a little aslant.
        folds = [(r.uniform(0.22, 0.36), r.uniform(0.35, 0.9)), (r.uniform(0.52, 0.64), r.uniform(0.6, 1.5)), (r.uniform(0.80, 0.90), r.uniform(-1.4, -0.5))]
        slant, start, lean = [r.uniform(-0.12, 0.12) for _ in folds], r.uniform(-0.15, 0.25), r.uniform(-0.12, 0.12)

        def spot(w, u, off=0.0, v0=v0, w_=w_, end=end, folds=folds, slant=slant, start=start, lean=lean, k=k):
            tear = (0.14 * noise.noise(Vector((w * w_ * 1.4, seed, k))) + 0.07 * noise.noise(Vector((w * w_ * 5.0, seed, k + 3)))) * min(1.0, u * 1.4)
            u = u * (end + tear)
            # It was pulled out of its seams, not cut: both its long sides are torn in, here a hand and there an arm's length.
            tore = lambda e: min(1.0, u * 4) * (0.34 * max(0.0, noise.noise(Vector((u * long * 0.55, seed * 1.7, k * 9 + e))) + 0.22) + 0.10 * abs(noise.noise(Vector((u * long * 2.3, seed, k * 7 + e)))))
            lo, hi = tore(0), tore(4)
            w = lo + w * (1 - lo - hi)
            q, turn, was = a + side * (v0 * wide + w * w_ + lean * u * long), start, 0.0
            for (f, by), s in zip(folds, slant):
                f += s * (w - 0.5)
                if u <= f:
                    break
                q += (down * math.cos(turn) + out * math.sin(turn)) * (f - was) * long
                turn, was = turn + by, f
            way = down * math.cos(turn) + out * math.sin(turn)
            up_ = out * math.cos(turn) - down * math.sin(turn)
            q += way * (u - was) * long
            # Crumpled all over, in flats with edges between them; and its sides hang in a little.
            c = Vector((w * w_, u * long, seed + k))
            flats = abs(noise.noise(c * 1.3)) * 0.20 + abs(noise.noise(c * 2.9)) * 0.085 + 0.12 * noise.noise(c * 0.6)
            return q + up_ * ((flats - 0.06) * min(1.0, u * 5) + 0.10 * (2 * w - 1) ** 2 * min(1.0, u * 2) + off)
        ss = [q / m for q in range(m + 1)]
        sheet = lambda w, u, w_=w_: (w * w_, u * long)
        lay(p, mat, ss, us, spot, flat=sheet)
        lay(p, "kt_foil", ss, us, lambda w, u: spot(w, u, -0.012), None, True, flat=sheet)
        fray(p, mat, ss, lambda w: (spot(w, 1.0), spot(w, 0.96)), 5, 0.06, 0.34, 0.030, seed=int(seed) + k)


def wrung_off(p, mat, c, way, r, seed, n=16):
    """The end of a tube that was bent to and fro until it parted: it went flat first, and tore round from both edges, and the lips stand open a finger."""
    q, m = random.Random(seed), aim(c, c + way * 0.01)
    turn = q.uniform(0, math.pi)
    long = [q.uniform(0.0, 0.10) + 0.13 * abs(math.sin(math.tau * k / n + 0.6)) ** 3 for k in range(n)]
    rings = []
    for out, wide, flat, tear in ((-0.03, 1.0, 1.0, 0), (0.10, 1.10, 0.86, 0), (0.22, 1.32, 0.50, 0), (0.34, 1.46, 0.24, 0), (0.44, 1.50, 0.24, 1), (0.435, 1.44, 0.17, 1), (0.30, 1.38, 0.08, 0)):
        rings.append([m @ at(0, 0, 0, turn * 180 / math.pi) @ Vector((r * wide * math.cos(a), out + tear * long[k], r * flat * math.sin(a) * (1 + 0.5 * tear * long[k] / 0.2))) for k, a in enumerate(math.tau * k / n for k in range(n))])
    skin(p, mat, rings)


def frames():
    """All that is hard about the hold: the bars its cloth is laid on, the casting round each port, the frames the leaves are wound up between, and what
    stands on her top: a yard across each pair of the tall ones, three cradles, two tanks of water still in them, and the lining of the third bay, that
    came out whole and froze as it blew."""
    p, r = Raw("HullFrame"), random.Random(70)
    cy, tall = (FOOT + TOP) / 2, TOP - FOOT
    for s in (-1, 1):
        for y in (FOOT, TOP):  # along every edge, an angle of plate
            for k in range(8):
                a, b = X0 + (X1 - X0) * k / 8, X0 + (X1 - X0) * (k + 1) / 8
                p.box("kt_alu", at((a + b) / 2, y - math.copysign(0.10, y), MID + s * (SIDE + 0.075)), (b - a - 0.012, 0.26, 0.030), 0.006)
                p.box("kt_alu", at((a + b) / 2, y + math.copysign(0.075, y), MID + s * (SIDE - 0.09)), (b - a - 0.012, 0.030, 0.36), 0.006)
                for i in range(6):
                    bolt(p, at(a + (b - a) * (i + 0.5) / 6, y - math.copysign(0.13, y), MID + s * (SIDE + 0.09), 0, FACE * s), 0.018, "kt_steel")
        for x, d in ((X0, -1), (X1, 1)):
            p.box("kt_alu", at(x + d * 0.075, cy, MID + s * (SIDE - 0.10)), (0.030, tall, 0.26), 0.006)
            p.box("kt_alu", at(x - d * 0.09, cy, MID + s * (SIDE + 0.075)), (0.36, tall, 0.030), 0.006)
        # Where cloth is gone one sees what it lay on.
        for k, (lo, hi) in TORN[s].items():
            a, b = X0 + WIDE * k, X0 + WIDE * (k + 1)
            lo = max(lo - 0.9, FOOT + 0.1)
            for u in (0.06, 0.5, 0.94):
                p.box("kt_strut", at(a + (b - a) * u, (lo + hi + 0.9) / 2, MID + s * (SIDE - 0.15)), (0.07, hi + 0.9 - lo, 0.13), 0.008)
            for n in range(7):
                y = FOOT + tall * n / 6
                if lo < y < hi + 0.9:
                    p.box("kt_strut", at((a + b) / 2, y, MID + s * (SIDE - 0.13)), (b - a, 0.07, 0.10), 0.008)
        for k in range(4):  # a port over each walk
            m = at(ALONG + BAY * k, PORT[2], MID + s * (SIDE + 0.03), 0 if s > 0 else 180)
            pierced(p, "kt_plate", m, rounded(3.10, 2.30, 0.12, 5), [rounded(PORT[0] + 0.06, PORT[1] + 0.06, 0.34, 8)], 0.10, 0.012)
            bezel(p, "kt_alu", m @ at(0, 0, 0.04), (PORT[0] + 0.36, PORT[1] + 0.36, 0.46), (PORT[0] + 0.04, PORT[1] + 0.04, 0.34), 0.10, 0.022, n=8)
            for i in range(26):
                a = i * math.tau / 26
                c = 1 / max(abs(math.cos(a)) / 1.44, abs(math.sin(a)) / 1.04)
                bolt(p, m @ at(math.cos(a) * c, math.sin(a) * c, 0.05, 0, FACE), 0.016, "kt_steel")
        for k in range(5):
            x = min(54.5 + BAY * k, X1 - 0.7)
            z, top = MID + s * (SIDE + 0.08), BROKEN.get((s, k), TOP + OVER[k])
            for d in (-0.55, 0.55):  # down her side, over the cloth, what the frame is bolted to
                p.box("kt_alu", at(x + d, cy, z), (0.16, tall + 0.3, 0.05), 0.008)
                p.box("kt_alu", at(x + d, cy, z + s * 0.045), (0.024, tall + 0.3, 0.09), 0.004)
            stands(p, x, s, z, FOOT - 0.1, top)
            if (s, k) in BROKEN:  # bent out where it was torn from
                far = z + s * STANDS
                for d in (-0.55, 0.55):
                    p.pipe("kt_strut", [(x + d, top, far), (x + d, top + 1.0, far + s * 0.08), (x + d * 1.3, top + 1.9 + d, far + s * 1.08), (x + d * 1.5 + 0.4, top + 2.1 + d, far + s * 2.28)], 0.090, 0.4, 12)
                    a, b = Vector((x + d * 1.3, top + 1.9 + d, far + s * 1.08)), Vector((x + d * 1.5 + 0.4, top + 2.1 + d, far + s * 2.28))
                    wrung_off(p, "kt_strut", b, (b - a).normalized(), 0.090, 20 + k * 3 + (d > 0))
                rag(p, r, (x - 0.5, TOP - 0.9, z + s * 0.05), (x + 0.5, TOP - 0.9, z + s * 0.05), (0.1, -1, 0.1 * s), (0.25, 0, s), 2.7)
    for y in (FOOT, TOP):  # the broad ribs over her top and under her foot
        for k in range(5):
            x = min(54.5 + BAY * k, X1 - 0.7)
            for d in (-0.32, 0.32):
                p.box("kt_alu", at(x + d, y + math.copysign(0.09, y), MID), (0.16, 0.06, SIDE * 2 + 0.2), 0.008)
                p.box("kt_alu", at(x + d, y + math.copysign(0.16, y), MID), (0.024, 0.12, SIDE * 2 + 0.2), 0.004)
    for k, (lo, hi) in BARE.items():
        a, b = X0 + WIDE * k, X0 + WIDE * (k + 1)
        lo, hi = max(lo - 0.9, 0.1), min(hi + 0.9, SIDE * 2 - 0.1)
        for u in (0.06, 0.5, 0.94):
            p.box("kt_strut", at(a + (b - a) * u, TOP - 0.15, MID + SIDE - (lo + hi) / 2), (0.07, 0.13, hi - lo), 0.008)
        rag(p, r, (a + 0.2, TOP - 0.05, MID + SIDE - lo - 0.8), (b - 0.2, TOP - 0.05, MID + SIDE - lo - 0.8), (0, 0.05, -1 if k % 2 else 1), (0.1, 1, 0), r.uniform(1.4, 2.6))
    for x, d, w, h, c, y in ((X0, -1, 7.70, 5.10, 0.64, 1.5), (X1, 1, 10.7, 10.7, 5.30, 1.0)):  # and what each end of her goes on by
        pierced(p, "kt_alu", at(x + d * 0.08, y, MID, 90), rounded(w + 0.62, h + 0.62, c + 0.30, 14), [rounded(w - 0.02, h - 0.02, c, 14)], 0.12, 0.012)
        for a, b in rounded(w + 0.30, h + 0.30, c + 0.14, 9):
            bolt(p, at(x + d * 0.14, y + b, MID + a, 90 * d, FACE), 0.020, "kt_steel")
    # Her top.
    y = TOP + 0.1
    for k in (0, 2, 4):
        x, high = min(54.5 + BAY * k, 109.7), TOP + 0.1 + OVER[k] - 0.3
        for d in (-0.55, 0.55):
            for e in (-0.17, 0.17):
                p.tube("kt_strut", (x + d, high + e, MID - 11.0), (x + d, high + e, MID + 11.0), 0.062, 12)
            for i in range(20):
                z = MID - 11.0 + 1.1 * i
                p.tube("kt_strut", (x + d, high + (0.17 if i % 2 else -0.17), z), (x + d, high - (0.17 if i % 2 else -0.17), z + 1.1), 0.026, 6)
        for i in range(10):
            z = MID - 11.0 + 2.2 * i
            p.tube("kt_strut", (x - 0.55 if i % 2 else x + 0.55, high, z), (x + 0.55 if i % 2 else x - 0.55, high, z + 2.2), 0.038, 8)
            p.tube("kt_strut", (x - 0.55, high, z), (x + 0.55, high, z), 0.038, 8)
        for s in (-1, 1):
            for d in (-0.40, 0.40):
                rod(p, "kt_strut", (x + d, y + 0.02, MID + s * 3.0), (x + d * 1.2, high - 0.20, MID + s * 7.5), 0.080)
                p.box("kt_alu", at(x + d, y + 0.01, MID + s * 3.0), (0.36, 0.06, 0.36), 0.008)
    rad, long = 2.35, 11.0
    for n, z in enumerate((MID - 5.2, MID, MID + 5.2)):
        x, h = 84.4 if n else 96.8, y + 0.5 + rad
        for t in (2.4, long - 2.4):  # they stand on struts like the four below, three to an end
            for d in (-1, 1):
                foot, ear = Vector((x + t, y + 0.03, z + d * 1.9)), Vector((x + t, h - rad * 0.72, z + d * rad * 0.70))
                p.box("kt_alu", at(foot.x, foot.y - 0.02, foot.z), (0.40, 0.05, 0.34), 0.008)
                rod(p, "kt_strut", foot + Vector((0, 0.03, 0)), ear if n != 1 else foot + Vector((0.4 * d, 1.25, 0.5 * d)), 0.055)
                if n != 1:
                    m = on_tank((x, h, z), -46 if d > 0 else 226, t, 0, rad)
                    lug(p, m, 0.42, 0.34)
                    rod(p, "kt_strut", (x + t + (1.1 if t < 5 else -1.1), y + 0.05, z + d * 1.9), ear, 0.045)
                    p.box("kt_alu", at(x + t + (1.1 if t < 5 else -1.1), y + 0.01, z + d * 1.9), (0.30, 0.05, 0.30), 0.008)
        if n != 1:
            barrel(p, "kt_tank" if n else "kt_tank_old", x, h, z, long, rad, 1.35, 56, hoops=(1.95, long - 1.95))
            c = (x, h, z)
            m = on_tank(c, 60, 1.9, 0, rad)
            p.lathe("kt_alu", m @ at(0, 0, 0, 0, FACE), [(0.18, -0.03), (0.18, 0.012), (0.165, 0.020), (0.080, 0.020), (0.075, 0.18), (0.10, 0.19), (0.10, 0.25), (0, 0.25)], 20)
            ends = [m @ Vector((0, 0, 0.16)), m @ Vector((0.40, 0, 0.18)), Vector((x + 2.9, h + 0.5, z + rad + 0.25)), Vector((x + 3.0, y + 0.55, z + rad + 0.10)), Vector((x + 3.0, y - 0.05, z + rad + 0.02))]
            p.pipe("kt_lag", curve(ends, 0.15), 0.045, 0.0, 10)
            tree = BVHTree.FromBMesh(p.bm)
            lay_over(p, on_tank(c, 30, 8.0, 0, rad), "n%d" % (5 if n else 6), 1.1, 0.25, 0.018, 0.4, tree)
            lay_over(p, on_tank(c, 48, 5.2, 0, rad) @ at(0, 0, 0, 0, 0, 70), "pits2", 1.8, 0.3, 0.010, 0.7, tree)
    for x, wide, z, down, out, long in ((69.6, 4.4, 5.6, (0.05, 1, -0.15), (0.1, 0.15, -1), 3.9), (74.6, 2.3, 5.0, (-0.1, 0.5, 1), (0.1, 1, -0.4), 2.4), (77.4, 3.1, 3.9, (0.12, 1, 0.25), (-0.1, 0.1, 1), 3.2)):
        rag(p, r, (x, TOP - 0.2, MID + z), (x + wide, TOP - 0.2, MID + z - 0.5), down, out, long, 16, 22)
    return p.done()


# --- the neck, the tent, the engine ----------------------------------------------------------------------------------------------

def turned_cloth(p, mat, m, line, sides, seed, k0=0, k1=None, much=0.05, lines=None):
    """Cloth on a round that is not all one width: `line` of (radius, how far along m's y)."""
    k1 = sides if k1 is None else k1
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + math.dist(a, b))
    mean = sum(r for r, _ in line) / len(line)

    def spot(i, j):
        a, (r, h) = i * math.tau / sides, line[int(j)]
        q = r + much * rough(h, a * r, seed, 1.5) * (0.3 if j in (0, len(line) - 1) else 1.0)
        return m @ Vector((q * math.cos(a), h, q * math.sin(a)))
    for part in range(4):
        a, b = k0 + (k1 - k0) * part // 4, k0 + (k1 - k0) * (part + 1) // 4
        lay(p, mat, list(range(a, b + 1)), list(range(len(line))), spot, flat=lambda i, j: (i * math.tau / sides * mean, far[int(j)]), turned=True)


def neck():
    """What the vapour came down: ten metres across where it leaves the hold and four at the tent, cloth on hoops, with a bellows where it could swing."""
    p = Raw("HullNeck")
    m = at(111.0, 1.0, MID, 90, FACE)
    hoops = [(5.30, 0.25), (4.72, 2.1), (4.06, 3.9), (3.42, 5.6), (3.05, 7.2)]
    line = []
    for (r0, h0), (r1, h1) in zip(hoops, hoops[1:]):
        for k in range(8):
            t = k / 8
            line.append((r0 + (r1 - r0) * t - 0.10 * math.sin(math.pi * t) + 0.03 / (1 + (min(t, 1 - t) / 0.06) ** 2), h0 + (h1 - h0) * t))
    line.append((hoops[-1][0] + 0.03, hoops[-1][1]))
    turned_cloth(p, "kt_cloth", m, line, 96, 21, much=0.030)
    folds = []
    for k in range(7):
        for t, r in ((0.0, 3.06), (0.18, 3.34), (0.31, 3.46), (0.44, 3.34)):
            if k < 6 or t == 0:
                folds.append((r + 0.03 * math.sin(k * 2.1), 7.26 + (k + t) * 0.60))
    turned_cloth(p, "kt_cloth", m, folds, 96, 22, much=0.020)
    turned_cloth(p, "kt_cloth", m, [(3.08, 10.92), (3.20, 11.5), (3.40, 12.3), (3.42, 12.9), (3.42, 13.3)], 100, 23, much=0.03)
    for r, t in (*hoops, (3.09, 10.90), (3.44, 12.9)):
        p.lathe("kt_alu", m @ at(0, t, 0), [(r + 0.02, -0.055), (r + 0.065, -0.055), (r + 0.075, -0.045), (r + 0.075, 0.045), (r + 0.065, 0.055), (r + 0.02, 0.055)], 70)
    for k in range(6):
        a = math.radians(60 * k + 30)
        q = lambda x, r: Vector((x, 1.0 + r * math.sin(a), MID + r * math.cos(a)))
        rod(p, "kt_strut", q(111.25, 5.75), q(123.6, 4.05), 0.075)
        p.box("kt_alu", at(*q(111.18, 5.75), 0, 0, 0) @ at(0, 0, 0, 0, math.degrees(-a) + 90), (0.10, 0.36, 0.36), 0.008)
        # At the ring it stands in a socket, on a plate with four bolts.
        way = (q(123.6, 4.05) - q(111.25, 5.75)).normalized()
        p.lathe("kt_steel", aim(q(123.6, 4.05) - way * 0.40, q(123.6, 4.05)), [(0.075, -0.24), (0.105, -0.23), (0.115, -0.21), (0.115, 0.20), (0.155, 0.24)], 18)
        foot = at(*q(123.40, 4.05 + 0.03), 0, 0, 0) @ at(0, 0, 0, 0, math.degrees(-a) + 90)
        p.box("kt_steel", foot @ at(-0.015, 0, 0), (0.030, 0.46, 0.46), 0.006)
        for b in (-0.18, 0.18):
            for c in (-0.18, 0.18):
                bolt(p, foot @ at(-0.030, b, c, 0, 0, 90), 0.024, "kt_steel")
        for x, r in ((113.1, 4.80), (116.6, 3.50), (118.2, 3.13)):  # each hoop hangs from the six of them
            t = (x - 111.25) / (123.6 - 111.25)
            p.tube("kt_steel", q(x, r), q(x, 5.75 + (4.05 - 5.75) * t), 0.016, 6)
    return p.done()


def rib(k, u, many=12):
    """A place on rib k of the tent: `u` from its foot, 0, to its tip."""
    a = math.radians(360 / many * k + 11)
    out = 3.6 + 16.4 * math.sin(u * math.pi / 2) ** 0.9
    return (124.0 + 30.0 * u ** 1.35, 1.0 + out * math.sin(a), MID + out * math.cos(a))


def tent():
    """Twelve ribs that opened round a piece of ice as big as a house, and the rags of what was stretched on them."""
    p, r = Raw("HullTent"), random.Random(21)
    p.lathe("kt_alu", at(123.4, 1.0, MID, 90, FACE), [(3.3, 0.0), (4.32, 0.0), (4.34, 0.02), (4.34, 0.07), (4.32, 0.09), (4.13, 0.09), (4.13, 0.81), (4.32, 0.81), (4.34, 0.83), (4.34, 0.88), (4.32, 0.9), (3.3, 0.9)], 72)
    for k in range(24):  # hollowed all round between its two lips, with a web across at each rib and halfway to the next
        shell(p, "kt_alu", at(123.4, 1.0, MID, 90, FACE) @ at(0, 0, 0, k * 15 + 3) @ at(4.21, 0.45, 0), (0.20, 0.73, 0.028), 0.01, 0.002)
    for k in range(40):
        bolt(p, at(123.4, 1.0, MID, 90, FACE) @ at(0, 0, 0, k * 9) @ at(4.05, 0.90, 0), 0.024, "kt_steel")
    many, bent = 12, {4: 0.55, 9: 0.35}  # snapped off there, and gone
    ends = {}
    for k in range(many):
        most = bent.get(k, 1.0)
        ends[k] = most
        pts = [rib(k, most * i / 14) for i in range(15)]
        p.pipe("kt_strut", pts, 0.115, None, 10)
        inner = [(x + 0.1, 1 + (y - 1) * 0.945, MID + (z - MID) * 0.945) for x, y, z in pts[:15]]
        p.pipe("kt_strut", inner, 0.058, None, 6)
        for i in range(0, 14):
            p.tube("kt_strut", inner[i] if i % 2 else pts[i], pts[i + 1] if i % 2 else inner[i + 1], 0.030, 5)
        x, y, z = pts[0]
        p.lathe("kt_steel", at(x, y, z), [(0, -0.28), (0.24, -0.28), (0.26, -0.22), (0.26, 0.22), (0.24, 0.28), (0, 0.28)], 18)
        x, y, z = pts[-1]
        p.lathe("kt_steel", aim(pts[-1], Vector(pts[-1]) * 2 - Vector(pts[-2])) @ at(0, -(Vector(pts[-1]) - Vector(pts[-2])).length / 2, 0), [(0.115, -0.06), (0.15, -0.05), (0.15, 0.05), (0, 0.09)], 14)
    # The cloth: whole near the neck, in tatters farther out. It hangs in between, for nothing pulls it any way; and it is laced to the ribs, where it is.
    n, rows = 22, 18
    for k in range(many):
        q = (k + 1) % many
        least = min(ends[k], ends[q])
        reach = [least * (0.42 + 0.55 * r.random()) for _ in range(3)]
        tears = [r.uniform(0, math.tau) for _ in range(4)]

        def edge(v):
            base = reach[0] * (1 - v) ** 2 + 2 * reach[1] * v * (1 - v) + reach[2] * v * v
            return max(0.10, min(least * 0.99, base + 0.07 * math.sin(9 * v + tears[0]) + 0.045 * math.sin(23 * v + tears[1]) + 0.05 * noise.noise(Vector((v * 17, tears[2], 0)))))
        slit, deep = round((0.3 + 0.4 * (tears[1] / math.tau)) * n), rows * r.choice((0.45, 0.6, 0.7))  # it parted along one yarn, so far down, and the two sides of that fell apart

        def spot(i, j, side, back=0.0):
            v, t = i / n, j / rows
            u = edge(v) * t
            a, b = Vector(rib(k, u)), Vector(rib(q, u))
            c = a.lerp(b, v)
            hang = math.sin(math.pi * v)
            sag = 1 - (0.095 + 0.05 * math.sin(tears[3] + 7 * u)) * hang - (0.024 * noise.noise(Vector((v * 4, u * 6, tears[1])))) * hang ** 0.4
            curl = max(0.0, t - 0.86) / 0.14
            c = Vector((c.x - 0.7 * curl ** 2 * (0.4 + noise.noise(Vector((v * 5, tears[2], 1)))), 1 + (c.y - 1) * sag, MID + (c.z - MID) * sag))
            into = Vector((0, 1 - c.y, MID - c.z)).normalized()
            apart = max(0.0, (j - deep) / (rows - deep)) * math.exp(-abs(i - slit) / 2.5)
            return c + (b - a) * (side * 0.045 * apart) + into * (back + side * 0.22 * apart + 0.8 * curl ** 2 * noise.noise(Vector((v * 4, tears[0], 2))))

        def flat(i, j):
            u = edge(i / n) * j / rows
            return (i / n - 0.5) * math.dist(rib(k, u), rib(q, u)), 36.0 * u
        for side, a, b in ((-1, 0, slit), (1, slit, n)):
            lay(p, "kt_sail", list(range(a, b + 1)), list(range(rows + 1)), lambda i, j: spot(i, j, side), turned=True, flat=flat)
            lay(p, "kt_foil", list(range(a, b + 1)), list(range(rows + 1)), lambda i, j: spot(i, j, side, 0.02), flat=flat)
    return p.done()


def stern():
    """Her engine, as far off as they could put it: a cone of water to stand behind, a boom, and three bells."""
    p = Raw("HullStern")
    cy, cz = 1.4, MID + 6.8
    m = at(-5.3, cy, cz, -90, FACE)
    turned_plate = [(4.35, 0.0), (4.62, 0.10), (4.70, 0.30), (4.70, 1.0), (4.42, 1.8), (4.07, 2.8), (3.72, 3.8), (3.38, 4.8), (3.18, 5.3), (3.0, 5.52), (2.7, 5.6)]
    for part in range(6):
        slot, sides = p._slot("kt_tank_old" if part != 4 else "kt_tank"), 96
        vs = [[p.bm.verts.new(m @ Vector((r * math.cos(k * math.tau / sides), h, r * math.sin(k * math.tau / sides)))) for r, h in turned_plate] for k in range(part * 16, part * 16 + 17)]
        far = [0.0]
        for a, b in zip(turned_plate, turned_plate[1:]):
            far.append(far[-1] + math.dist(a, b))
        for i in range(16):
            for j in range(len(turned_plate) - 1):
                f = p.bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() * 2 - (m @ Vector((0, 2.5, 0)))))
                p.lay(f, [((a - 8) * math.tau / sides * turned_plate[b][0] + part * 12, far[b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    p.lathe("kt_tank_old", m, [(0, 0.0), (4.35, 0.0)], 72)
    p.lathe("kt_plate", m, [(2.7, 5.6), (0, 5.6)], 60)
    for r, h in ((4.70, 0.99), (3.19, 5.28)):
        p.lathe("kt_weld", m @ at(0, h, 0), [(r - 0.002, -0.016), (r + 0.006, 0.0), (r - 0.002, 0.016)], 70)
    for k in range(20):
        bolt(p, m @ at(0, 5.6, 0, k * 18) @ at(2.45, 0, 0), 0.022, "kt_steel")
    # It is held to the back of her head by six struts, and to the boom by its corners.
    for k in range(3):
        a = math.radians(120 * k + 90)
        for d in (-0.35, 0.35):
            foot = Vector((-5.36, cy + 3.6 * math.sin(a + d * 0.5), cz + 3.6 * math.cos(a + d * 0.5)))
            if abs(foot.y - 1.4) < 2.6 and foot.z < 1.0:
                rod(p, "kt_strut", foot + Vector((0.05, 0, 0)), (-4.95, foot.y, foot.z), 0.05)
    x0, x1, w = -10.9, -37.0, 1.5
    corners = [(cy + a * w, cz + b * w) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    n = 14
    for y, z in corners:
        p.tube("kt_strut", (x0 - 0.02, y, z), (x1, y, z), 0.085, 12)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        for i in range(4):
            (ya, za), (yb, zb) = corners[i], corners[(i + 1) % 4]
            p.tube("kt_strut", (x, ya, za), (x, yb, zb), 0.045, 8)
            p.lathe("kt_steel", at(x, ya, za, 0, 0, 90), [(0.085, -0.10), (0.108, -0.09), (0.108, 0.09), (0.085, 0.10)], 12)
            if k < n:
                a, b = ((ya, za), (yb, zb)) if (k + i) % 2 else ((yb, zb), (ya, za))
                p.tube("kt_strut", (x, *a), (x + (x1 - x0) / n, *b), 0.034, 8)
    # Down the middle of the boom, slung from every other square of it: what the engine drank, wrapped, and its cable.
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        p.tube("kt_lag" if k != 5 else "kt_lag_new", (a, cy - 0.4, cz), (b, cy - 0.4, cz), 0.30, 22)
        p.lathe("kt_tape", at(b + 0.05, cy - 0.4, cz, 0, 0, 90), [(0.30, -0.06), (0.309, -0.055), (0.309, 0.055), (0.30, 0.06)], 20)
        if k % 2:
            p.lathe("kt_steel", at(a, cy - 0.4, cz, 0, 0, 90), [(0.30, -0.03), (0.318, -0.03), (0.318, 0.03), (0.30, 0.03)], 20)
            for y, z in corners:
                p.tube("kt_steel", (a, cy - 0.4 + (0.22 if y > cy else -0.22), cz + (0.22 if z > cz else -0.22)), (a, y, z), 0.014, 6)
    loom(p, [(x0 + (x1 - x0) * k / 26, cy + 0.42 + (0.02 if k % 2 else 0), cz + 0.42) for k in range(27)], 6, 9, 0.10, (0.016, 0.034), ("kt_cable", "kt_cable", "kt_cable_pale"), 1.2, 0.0, 6, 0.5)
    for k in range(0, n + 1, 2):
        x = x0 + (x1 - x0) * k / n
        p.box("kt_steel", at(x, cy + 0.36, cz + 0.42), (0.05, 0.02, 0.30), 0.003)
        p.tube("kt_steel", (x, cy + 0.36, cz + 0.54), (x, corners[2][0], corners[2][1]), 0.014, 6)
        p.tube("kt_steel", (x, cy + 0.36, cz + 0.30), (x, corners[3][0], corners[3][1]), 0.014, 6)
    # The engine: a drum of plate wound with its own coils, and three bells on gimbals.
    m = at(x1, cy, cz, -90, FACE)
    p.lathe("kt_plate", m, [(0, -0.2), (2.4, -0.2), (3.0, 0.3), (3.16, 1.0), (3.16, 7.2), (2.7, 8.0), (0, 8.0)], 64)
    for k in range(6):
        t = 1.7 + k * 0.98
        p.lathe("kt_coil", m @ at(0, t, 0), [(3.16, -0.36), (3.30, -0.36), (3.36, -0.30), (3.36, 0.30), (3.30, 0.36), (3.16, 0.36)], 64)
        for i in range(12):
            p.box("kt_alu", m @ at(0, t, 0, i * 30 + 8) @ at(3.375, 0, 0), (0.03, 0.80, 0.16), 0.005)
    for k in range(3):
        a = math.radians(120 * k + 90)
        y, z = cy + 1.70 * math.sin(a), cz + 1.70 * math.cos(a)
        b = at(x1 - 7.8, y, z, -90, FACE)
        bell = [(0.40, 0.0), (0.36, 0.35), (0.40, 0.60), (0.62, 1.1), (0.88, 1.7), (1.10, 2.4), (1.30, 3.2), (1.42, 3.8), (1.50, 4.4)]
        p.lathe("kt_bell", b, [*bell, (1.52, 4.42), (1.52, 4.47), (1.47, 4.47), *[(q[0] - 0.045, q[1]) for q in reversed(bell[1:])]], 48)
        for t, rad in ((1.1, 0.63), (2.4, 1.11), (3.2, 1.31)):
            p.lathe("kt_bell", b @ at(0, t, 0), [(rad - 0.03, -0.035), (rad + 0.035, -0.030), (rad + 0.035, 0.030), (rad, 0.035)], 48)
        p.lathe("kt_steel", b, [(0.40, -0.35), (0.66, -0.30), (0.70, -0.20), (0.70, 0.02), (0.60, 0.10), (0.38, 0.12)], 30)
        for i in range(4):
            c = b @ at(0, 0, 0, i * 90 + 20)
            rod(p, "kt_strut", c @ Vector((0.62, 0.05, 0)), c @ Vector((0.78, 1.55, 0)), 0.035)
            p.box("kt_steel", c @ at(0.735, 1.62, 0), (0.12, 0.16, 0.10), 0.01)
    return p.done()


# --- what got out and froze ---------------------------------------------------------------------------------------------------------

AROUND = 14


def grown(p, r, on, u, s, size, many, off=0.0, along=None):
    """Where a joint leaked: a crust of frost, thick at the leak and thin as breath at its edge, and out of it blades no longer than a finger or two, all
    lying one way, off from the sun. `along`: it leaked on a line so long, along u."""
    n = on.way(s)
    fly = (-SUN + n * (0.35 + max(0.0, SUN.dot(n)))).normalized()
    slot = p._slot("kt_rime")
    m = on.where(u, s, off)
    ax, ay = m.to_3x3() @ X, m.to_3x3() @ Y
    long = along or 0.0
    # The crust, a low heap with a torn edge, drawn out that way.
    flat = fly - n * fly.dot(n)
    flat = flat.normalized() if flat.length > 0.05 else ay
    cross = n.cross(flat)
    step = max(1, round(long / (size * 0.55)))
    for i in range(step + (1 if long else 0)) if long else (0,):
        c0 = m.to_translation() + ax * ((i / step - 0.5) * long if long else 0.0)
        big = size * r.uniform(0.55, 1.1)
        c0 += flat * big * 0.45
        way_ = lambda a: flat * math.cos(a) * (1.25 if math.cos(a) > 0 else 0.62) + cross * math.sin(a) * 0.62
        edge = lambda a: 1 + 0.50 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, u + s + i))) + 0.10 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, u + i)))
        heap = lambda c, q: big * 0.15 * (1 - q * q) ** 0.75 * max(0.25, 1 + 1.0 * noise.noise(c / big * 3.1) + 0.7 * noise.noise(c / big * 7.5)) - 0.004 * (q > 0.99)
        rows = [[(c := c0 + way_(a) * edge(a) * big * q) + n * heap(c, q) for a in (t * math.tau / AROUND for t in range(AROUND))] for q in (1.0, 0.90, 0.74, 0.56, 0.38, 0.22, 0.08)]
        vs = [[p.bm.verts.new(q) for q in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for t in range(AROUND):
                f = p.bm.faces.new((a[t], a[(t + 1) % AROUND], b[(t + 1) % AROUND], b[t]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + n))
        f = p.bm.faces.new(vs[-1])
        f.material_index, f.smooth = slot, True
        p.inward.append((f, f.calc_center_median() + n))
        for _ in range(5):  # and round its edge grains of it, on their own
            a, tall = r.uniform(0, math.tau), big * r.uniform(0.018, 0.050)
            c = c0 + (flat * math.cos(a) * (1.25 if math.cos(a) > 0 else 0.62) + cross * math.sin(a) * 0.62) * big * r.uniform(0.92, 1.25)
            foot = [p.bm.verts.new(c + (flat * math.cos(b) + cross * math.sin(b)) * tall * r.uniform(0.7, 1.3) - n * 0.004) for b in (k * math.tau / 5 for k in range(5))]
            top = p.bm.verts.new(c + n * tall * 0.7)
            for k in range(5):
                f = p.bm.faces.new((foot[k], foot[(k + 1) % 5], top))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + n))
    for _ in range(many):  # blades: flat, two edges and a rib
        near = r.random() ** 1.5
        c = m.to_translation() + ax * (r.uniform(-0.5, 0.5) * long + r.gauss(0, size * 0.16)) + flat * size * (0.08 + near * 1.0) + cross * r.gauss(0, size * 0.17)
        way = (fly + Vector((r.gauss(0, 0.16), r.gauss(0, 0.16), r.gauss(0, 0.16)))).normalized()
        if way.dot(n) < 0.14:
            way = (way + n * (0.16 - way.dot(n))).normalized()
        tall = 0.55 * size * (0.10 + 0.30 * (1 - near) * r.random() ** 0.8 + 0.05)
        side = way.cross(n).normalized()
        side = (side * math.cos(t := r.uniform(-0.9, 0.9)) + way.cross(side) * math.sin(t)).normalized()
        up_, w = way.cross(side), tall * r.uniform(0.09, 0.15)
        base, mid_, tip = c - n * 0.004, c + way * tall * 0.45, c + way * tall
        v = [p.bm.verts.new(q) for q in (base - side * w * 0.6, base + side * w * 0.6, base + up_ * w * 0.35, mid_ - side * w, mid_ + side * w, mid_ + up_ * w * 0.42, tip)]
        for ring in ((0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4), (3, 5, 6), (5, 4, 6), (4, 3, 6)):
            f = p.bm.faces.new([v[i] for i in ring])
            f.material_index, f.smooth = slot, False
            p.inward.append((f, f.calc_center_median() * 2 - (base + tip) / 2 - way * 0))


def rime():
    """White only where a joint leaked, and only where the sun has not come since: under the hold's lower edge, on the side of it that looks away, and beneath the neck.
    What there was at the porch and along the long way went in the first year. It lies one way, off from the sun."""
    p, r = Raw("HullRime"), random.Random(33)
    low = Flat(at(0, FOOT - 0.10, MID + SIDE, 0, 90))
    for x, long, size in ((58.0, 3.0, 0.85), (71.0, 5.0, 1.05), (88.5, 4.0, 0.90), (101.0, 3.2, 1.0)):
        grown(p, r, low, x, 0.10, size, 70, 0.0, long)
    back = Flat(at(X0 + X1, 0, MID - SIDE, 180))
    for x, y, long, size in ((72.0, TOP - 0.5, 4.0, 0.9), (94.0, TOP - 0.5, 3.0, 0.8), (83.0, -2.4, 2.0, 1.0)):
        grown(p, r, back, X0 + X1 - x, y, size, 60, 0.05, long)
    for k in range(7):
        a = math.radians(196 + k * 16)
        c = Vector((111.2, 1 + 5.52 * math.sin(a), MID + 5.52 * math.cos(a)))
        n = Vector((0.35, math.sin(a), math.cos(a))).normalized()
        m = at()
        for i, axis in enumerate((n.cross(X).normalized(), n.cross(n.cross(X).normalized()), n)):
            m.col[i][:3] = axis
        m.col[3][:3] = c
        grown(p, r, Flat(m), 0, 0, 0.62 + 0.2 * r.random(), 28, 0.0, 0.7)
    return p.done()


# --- the great leaves --------------------------------------------------------------------------------------------------

#: Every plate there is on the outer half of a leaf; and of three of those halves the ones that are left, and what broke across: which, and toward which.
EVERY = {(i, j) for i in range(4) for j in range(4)}
#: What covers the outer half of a leaf: is its frame whole; which plates it has; which snapped, and from what; and which lost their screws along an edge, and
#: which way they were bent up from there; and which hang askew, by how many degrees. (0, 0) is by the hinge. No two that can be seen at once are alike: MillAftRoom.OUTER says which leaf has which.
OUTER = {
    "GreatLeafOut": (True, EVERY, (), {(2, 3): (0, 1), (0, 2): (-1, 0)}, {(3, 0): 9}),
    "GreatLeafLoose": (True, EVERY - {(3, 3)}, (((3, 3), (2, 3)),), {(1, 0): (1, 0), (3, 1): (0, 1), (2, 1): (1, 0)}, {(0, 2): -6}),
    "GreatLeafMended": (True, EVERY - {(1, 1), (0, 3)}, (((1, 1), (1, 0)),), {(3, 2): (1, 0)}, {(2, 3): 5}),
    "GreatLeafTorn": (False, EVERY - {(3, 3), (2, 3), (3, 2), (2, 2), (1, 2), (3, 1)}, (((1, 2), (0, 2)), ((2, 2), (2, 1)), ((2, 3), (1, 3)), ((3, 1), (3, 0))), {(0, 1): (-1, 0), (1, 3): (0, 1)}, {(1, 1): -11}),
    "GreatLeafBare": (True, {(0, 0), (1, 0), (0, 1), (0, 2), (0, 3)}, (((1, 1), (0, 1)), ((2, 0), (1, 0)), ((1, 2), (0, 2)), ((1, 3), (0, 3))), {(0, 3): (0, 1)}, {}),
}
PITCH = 2.38  # from one of the plates to the next
LEAF_IN = {"fibre": "kt_fin", "ceramic": "kt_plate", "tan": "kt_shield", "copper": "kt_copper", "steel": "kt_steel", "frame": "kt_strut"}


def leaves():
    """What she shed her heat with. Their shape and how they turn are of the hold (kettle_aft.py): here they get what they are painted with, and the plates
    that kept stones off them their screws, their stiffening, what the stones did, and how each of them gave way."""
    done = [kept(lambda: kettle_aft.leaf(meets=True), **LEAF_IN).done()]
    for n, (name, (whole, covers, snapped, loose, slid)) in enumerate(OUTER.items()):
        fast = covers - loose.keys()
        p, r = kept(lambda: kettle_aft.leaf(name, whole, sorted(fast), (), slid, True), **LEAF_IN), random.Random(70 + n)
        tree = BVHTree.FromBMesh(p.bm)
        for i, j in sorted(covers):
            x, z = (i - 1.5) * PITCH, 0.15 + (j + 0.5) * PITCH
            if (i, j) not in fast:  # that one lost its screws along one edge, and was bent up from there
                bent_plate(p, r, x, z, loose[i, j], 1.0, r.uniform(0.22, 0.80))
                continue
            for a in (-1, 1):
                for b in (-1, 1):
                    c = at(x + a * 0.99, 0.165, z + b * 0.99)
                    p.lathe("kt_steel", c, [(0.050, 0), (0.050, 0.004), (0.030, 0.010), (0.030, 0.022), (0, 0.022)], 8)
            for b in (-0.5, 0.5) if (i * 5 + j * 3 + n) % 4 else ():  # pressed, so that it does not drum; some are of a later make, and flat
                shell(p, "kt_shield", at(x, 0.167, z + b * 0.86, 0, -90), (1.66, 0.34, 0.012), 0.16, 0.005)
            if r.random() < 0.55:
                lay_over(p, at(x + r.uniform(-0.4, 0.4), 0.165, z + r.uniform(-0.4, 0.4), 0, -90) @ at(0, 0, 0, 0, 0, r.uniform(0, 360)), "pits%d" % r.randint(1, 3), r.uniform(0.9, 1.5), 0.35, 0.004, 0.3, tree)
        for (i, j), (a, b) in snapped[::2]:  # the others went whole, and left their screws
            bent_plate(p, r, (i - 1.5) * PITCH, 0.15 + (j + 0.5) * PITCH, (i - a, j - b), r.uniform(0.45, 0.8), r.uniform(0.35, 0.8))
        for (i, j), _ in snapped[1::2]:
            for a in (-1, 1):
                for b in (-1, 1):
                    p.lathe("kt_steel", at((i - 1.5) * PITCH + a * 0.99, 0.135, 0.15 + (j + 0.5) * PITCH + b * 0.99), [(0.045, 0), (0.045, 0.012), (0.024, 0.016), (0.024, 0.050 + 0.05 * r.random()), (0, 0.055)], 8)
        done.append(p.done())
    return done


def bent_plate(p, r, x, z, to, keep, up_by):
    """One of the plates over a leaf that is not as it was: fast along the edge away from `to`, and from there bent up in one or two long folds, by `up_by`
    metres at its free edge, one corner more than the other. `keep`: how much of it there is, if it parted: along one line, bent at the lips, not saw-toothed."""
    m = at(x, 0.165, z, 0, -90)
    d = Vector((to[0], -to[1], 0)).normalized()  # +y of m is towards the hinge
    e, half, far = Vector((-d.y, d.x, 0)), PITCH / 2 - 0.05, r.uniform(-0.6, 0.6)
    fold, one, two = r.uniform(0.25, 0.5), r.uniform(-9, 9), r.uniform(-9, 9)

    def spot(a, b, under=0.0):
        """a: across it, -1 to 1; b: from the fast edge, 0, to the free one, 1."""
        end = 1.0 if keep == 1.0 else keep * (1 + 0.28 * a * (1 if far > 0 else -1) + 0.14 * noise.noise(Vector((a * 1.3, one, 0))) + 0.05 * noise.noise(Vector((a * 4.5, two, 0))))
        v = b * min(1.0, end)
        free = max(0.0, (v - fold - 0.10 * a * far) / (1 - fold))
        lift = up_by * (free * 0.8 + 0.2 * free * free) * (1 + 0.6 * far * a) + 0.018 * noise.noise(Vector((a * 1.6, v * 2.4, one))) * v
        if keep < 1.0:
            lift += 0.05 * max(0.0, b - 0.86) / 0.14 * (1 + noise.noise(Vector((a * 3, two, 3))))
        return m @ (d * ((v * 2 - 1) * half - 0.35 * lift * free) + e * a * half + Vector((0, 0, lift - under)))
    us, ss = [k / 7 - 1 for k in range(15)], [k / 9 for k in range(10)]
    flat = lambda a, b: (a * half, b * half * 2)
    lay(p, "kt_shield", us, ss, spot, flat=flat)
    lay(p, "kt_plate", us, ss, lambda a, b: spot(a, b, 0.040), None, True, flat=flat)
    for line in ([(a, 1.0) for a in us], [(-1.0, b) for b in ss], [(1.0, b) for b in reversed(ss)]):  # and its edge
        lay(p, "kt_shield", list(range(len(line))), [0, 1], lambda i, j, line=line: spot(*line[i], 0.040 * (1 - j)), None, line[0][0] != 1.0 and line[0][1] == 1.0, flat=lambda i, j: (i * 0.16, j * 0.04))
    for a in (-0.88, 0.88):
        p.lathe("kt_steel", m @ at(*(d * -0.88 * half + e * a * half), 0, FACE), [(0.050, 0), (0.050, 0.004), (0.030, 0.010), (0.030, 0.022), (0, 0.022)], 8)


# --- all of it -----------------------------------------------------------------------------------------------------

def draw():
    return [trunk(), porch(), tanks(), head(), waist(), hold(), frames(), neck(), tent(), stern(), rime(), *leaves()]


def main(out, quick=False):
    start(soft=0.004, grid=1.0, near=0.4)
    fit.MARKS = json.loads(MARKS.read_text())
    obs = draw()
    fit.settle_marks(obs)
    for ob in obs:
        print(f"wrote {ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for k, name in enumerate(PAGES["leaf"][1]):  # each is seen by itself, and not through the next
        bpy.data.objects[name].location = (0, 200, 60 * k)
    wides = {}
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=lambda c: (math.floor((c.x - WAY0) / STEP + 1e-4), 0) if name == "near" and WAY0 < c.x < WAY1 else math.floor(c.x / 4.0) if name == "hard" else 0)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
            wides[ob.name] = wide
    weathered(obs, wides)
    s = bpy.context.scene
    s["lane"], s["lit"], s["dark"], s["outside"] = [0.0, 1.0], "[]", 1, list(PAGES)
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
