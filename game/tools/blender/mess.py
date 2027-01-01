"""The Kettle's fore half: what is seen of the passage behind her hatch, and of the mess at the end of it. What hands and boots find of them is in
kettle.py and mill_kettle_room.gd, and so is where everything stands.

blender --background --factory-startup --python tools/blender/mess.py -- <work.blend>
Drawn as kettle.py is: the sill of her hatch at 0, the passage going along -z.

What it is for. Six people lived at the warm end of a ship whose cargo had to be kept cold, so her skin in here is lined with wadded cloth, laced to
her ribs. Then sixty more came. Each of them breathed out more than two litres of water a day into air dried for six. It went behind the cloth, found
the plate, and stood on it as frost; and since then so has whatever got away from her cargo. So the ice is where the cold is and the cloth is not:
on the ribs, the rails, the lips of the ways through, the plate where a blanket was taken down, and above all round the window.
Nothing in here burns. All the light there is comes in with whoever is looking.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import shapes  # noqa: E402
import fit  # noqa: E402
from fit import Raw, collar, hung_lamp, mark, nut, quilt  # noqa: E402
from parts import FACE, bezel, flex, loft, louvres, moved, pierced, pod, rounded, screws, shell, skin  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen  # noqa: E402
from dray import arch, buckle, fine, long_, ribbon, ring, sheet, sock, spots  # noqa: E402

PAGES = {
    "pass": (4096, ["KettlePass"]),
    "mess": (4096, ["KettleMess"]),
    "ware": (4096, ["KettleWare", "KettleTable", "KettleLeaf", "KettleHub"]),
    "porch": (1024, ["KettlePorch"]),
}
OUTSIDE = ["porch"]  # lit by the sun
LONG, FAR, END = 12.0, 12.2, 19.2  # where the passage ends, where the mess begins and ends
WAY = (1.0, 2.0, 0.32)
PANE = (2.4, 1.1)
OUT = -FAR - 2.5 * 1.75  # the middle of the way out to the rest of her
DEEP = 0.24  # how far her ribs stand in off her skin
P = (1.44, 2.74, 0.56)  # the passage: half as wide as it is, how high, how it goes over into the roof
M = (3.64, 3.02, 0.44)  # and the mess
MID = (0.0, 1.4)
BAY, ROOM = 2.0, 1.75  # from rib to rib in each


class Over:
    """A flat place bent up a side and over into the roof, for a blanket to be drawn on: x along her, y up the side and round, z in. `s`: which side."""

    def __init__(self, s, z, half, top, r):
        self.s, self.z, self.x, self.turns, self.r = s, z, half - DEEP, top - r, r - DEEP

    def _spot(self, y):
        """On the ribs' inner edge, y along it from the floor: where, and which way is in."""
        if y <= self.turns:
            return Vector((self.x, y)), Vector((-1, 0))
        a = (y - self.turns) / self.r
        if a < math.pi / 2:
            return Vector((self.x - self.r + self.r * math.cos(a), self.turns + self.r * math.sin(a))), Vector((-math.cos(a), -math.sin(a)))
        return Vector((self.x - self.r - (y - self.turns - self.r * math.pi / 2), self.turns + self.r)), Vector((0, -1))

    def _put(self, q):
        c, n = self._spot(q.y)
        c = c + n * q.z
        return Vector((self.s * c.x, c.y, self.z + self.s * q.x)), Vector((self.s * n.x, n.y, 0))

    def __matmul__(self, q):
        if isinstance(q, Vector):
            return self._put(q)[0]
        t = q.to_translation()
        c, n = self._put(t)
        lean = math.degrees(math.atan2(-n.y, abs(n.x) + 1e-9))
        out = at(c.x, c.y, c.z, -90 * self.s, lean)
        rest = q.copy()
        rest.translation = (0, 0, 0)
        return out @ rest

    def into(self, co):
        y = co.y
        n = Vector((-co.x, MID[1] - y, 0)).normalized() if y > self.turns else Vector((-self.s, 0, 0))
        return co - n * 0.022


def lace(p, a, b, to, every=0.105, seed=1):
    """Cord from a blanket's hem to the rib beside it and back, through eyelets, from a to b. `to`: across to the rib."""
    a, b, to = Vector(a), Vector(b), Vector(to)
    n, q = max(1, round((b - a).length / every / 2)) * 2, random.Random(seed)
    pts = []
    for k in range(n + 1):
        c = a.lerp(b, k / n) + (b - a).normalized() * q.uniform(-0.008, 0.008)
        pts.append(c if k % 2 else c + to)
    p.pipe("kettle_cord", pts, 0.0028, 0.008, 5)


def rime(p, where, k, high, turn=0.0, lift=0.003):
    """Frost that has stood on plate for a hundred years, thin."""
    mark(p, where, f"rime{k}", high, turn, lift)


def creep(p, foot, face, way, k, high, lift=0.003):
    """Frost along an edge, where damp got out behind it and grew from there. `foot`: the middle of the edge; `face`: out of the plate; `way`: how it went."""
    z, y = Vector(face).normalized(), Vector(way).normalized()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(foot) + y * (high / 2)
    mark(p, m, f"creep{k}", high, 0.0, lift)


def bolted(p, m, outline, pitch, r=0.013, mat="steel"):
    for (x, y), _ in spots(fine([*outline, outline[0]], 0.1), pitch):
        nut(p, m @ at(x, y, 0, 0, FACE), r, mat)


def across(p, z, s, half, top, r):
    """A wall across her and the way through it: `s` 1 is the face that looks along +z."""
    w, h, c = WAY
    m = at(0, 0, z + s * 0.10, 0 if s > 0 else 180)
    hole = moved(rounded(w, h, c, 7), 0, h / 2 + 0.06)
    pierced(p, "kettle_shell", m, arch(half, top, r, -0.02), [hole], 0.06, 0)
    f = at(0, h / 2 + 0.06, z + s * 0.13, 0 if s > 0 else 180)
    bezel(p, "kettle_bare", f, (w + 0.30, h + 0.30, c + 0.15), (w - 0.02, h - 0.02, c - 0.01), 0.07, 0.012, n=7)
    bolted(p, f @ at(0, 0, 0.07), rounded(w + 0.20, h + 0.20, c + 0.10, 7), 0.21)
    # The seal the leaf slides against, black, let into the lip.
    line = [f @ Vector((x, y, 0.012)) for x, y in rounded(w - 0.018, h - 0.018, c, 7)]
    p.pipe("rubber", line + line[:1], 0.012, 0.0, 6)
    # What the shaft of the wheel comes out of.
    if s < 0:
        pod(p, "cast", at(-0.90, 1.12, z - 0.13, 180), (0.36, 0.42, 0.045 if z > -1 else 0.198), 0.05, 0.02, 0.004, 4, 4)
    elif z > -1:
        pod(p, "cast", at(0.90, 1.12, z + 0.13, 0), (0.36, 0.42, 0.006), 0.05, 0.004, 0.002, 4, 2)
    return m @ at(0, 0, 0.03)


def rail(p, s, x, zs, y=1.02, half=P[0]):
    """Bare pipe on brackets from her ribs. Its ends go through the lining, by an eye with a rim, to feet on the plate."""
    p.pipe("kettle_bare", [(s * (half - 0.002), y, zs[0]), (s * x, y, zs[0]), (s * x, y, zs[-1]), (s * (half - 0.002), y, zs[-1])], 0.021, 0.05, 14)
    for z in (zs[0], zs[-1]):
        p.lathe("alu", at(s * (half - DEEP + 0.028), y, z, 0, 0, 90 * s), [(0.022, 0.0), (0.040, 0.0), (0.040, 0.006), (0.030, 0.012), (0.022, 0.012)], 18)
    for z in zs[1:-1]:
        p.box("steel", at(s * (x + 0.08), y, z), (0.13, 0.036, 0.010), 0.002)
        p.lathe("steel", at(s * x, y, z, 0, FACE), [(0.0215, -0.016), (0.029, -0.016), (0.029, 0.016), (0.0215, 0.016)], 14)


def planks(p, edges, cuts, mat="kettle_deck", seed=1):
    """A floor of plates, each let down on its screws."""
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        for z0, z1 in zip(cuts[i % len(cuts)], cuts[i % len(cuts)][1:]):
            p.box(mat, at((a + b) / 2, -0.02, (z0 + z1) / 2), (b - a - 0.006, 0.04, abs(z1 - z0) - 0.007), 0.002)
            lo, hi = min(z0, z1), max(z0, z1)
            for x in (a + 0.05, b - 0.05):
                for z in (lo + 0.05, (lo + hi) / 2, hi - 0.05):
                    p.lathe("shadow", at(x, 0, z), [(0.013, 0.0006), (0, 0.0006)], 10)
                    p.lathe("steel", at(x, 0, z), [(0.0105, 0.0008), (0.009, 0.0018), (0.004, 0.0018), (0.0033, 0.0008), (0, 0.0008)], 8)


def grip_strip(p, x, z0, z1, wide=0.10):
    """A strip of rubber with ribs across it, stuck down where a boot was hooked under or pushed off from."""
    p.box("rubber", at(x, 0.002, (z0 + z1) / 2), (wide, 0.006, abs(z1 - z0)), 0.002)
    n = int(abs(z1 - z0) / 0.03)
    for k in range(n):
        p.box("rubber", at(x, 0.0065, min(z0, z1) + (k + 0.5) * abs(z1 - z0) / n), (wide - 0.02, 0.005, 0.011), 0)


# --- the passage ---------------------------------------------------------------------------------

def passage():
    p = Raw("KettlePass")
    line = arch(*P, -0.02)
    zs = [-0.13] + [-k * BAY for k in range(1, 6)] + [-LONG + 0.13]
    for a, b in zip(zs, zs[1:]):
        sheet(p, "kettle_shell", line, b, a, MID)
        for s in (-1, 1):
            for y in (0.16, 1.02, 1.95):
                long_(p, "kettle_shell", (s * P[0], y, b + 0.01), (s * P[0], y, a - 0.01), (-s, 0, 0))
    for z in zs[1:-1]:
        ring(p, z, line, DEEP, 0.050, "kettle_bare", MID, hole=0.052, pitch=0.31)
        # Underfoot the rib goes under the floor, and a bare strip lies over the joint.
        p.box("kettle_bare", at(0, 0.001, z), (2.36, 0.014, 0.13), 0.004)
        for x in (-1.08, -0.6, -0.2, 0.2, 0.6, 1.08):
            nut(p, at(x, 0.008, z), 0.008)
    planks(p, [-1.42, -0.52, 0.52, 1.42], [zs])
    for s in (-1, 1):  # its edge, turned up against the side
        skin(p, "alu", [[Vector((s * (P[0] - u), v, z)) for u, v in ((0, 0), (0.10, 0), (0.10, 0.005), (0.030, 0.005), (0.030, 0.11), (0, 0.11))][::s] for z in (-0.14, -LONG + 0.14)])
        rail(p, s, 1.04, [-0.62, *zs[1:-1], -LONG + 0.62])
    # Her lining: a blanket to a bay on each side, up the side and over, tied to the plate and laced to the ribs. Some are not the ones she was given.
    cloth = {(-1, 1): "kettle_cloth_new", (1, 3): "kettle_cloth_old", (-1, 4): "kettle_cloth_old", (1, 0): "kettle_cloth_old"}
    for k, (a, b) in enumerate(zip(zs, zs[1:])):
        z, long = (a + b) / 2, abs(a - b) - 0.20
        for s in (-1, 1):
            w = Over(s, z, *P)
            fallen = ("tl", 0.62) if (s, k) == (1, 5) else None
            q = dict(tie=0.40, fat=0.050, z=-0.095, deep=DEEP, lining="kettle_lining", fine=1.15)
            quilt(p, w, 0, 1.13, long, 1.74, 40 + k * 2 + (s > 0), mat=cloth.get((s, k), "kettle_cloth"), fallen=fallen, **q)
            quilt(p, w, 0, 2.36, long, 0.62, 60 + k * 2 + (s > 0), mat=cloth.get((s, k + 1), "kettle_cloth"), **(q | {"tie": 0.44}))
            for e in (-1, 1):
                if fallen and e < 0:
                    continue
                x = e * (long / 2 - 0.006)
                lace(p, w @ Vector((x, 0.32, -0.085)), w @ Vector((x, 1.96, -0.085)), Vector((0, 0, s * e * 0.097)), seed=k * 4 + s + e)
            if fallen:
                for j, (x, y) in enumerate(((-0.60, 1.62), (-0.25, 1.80), (-0.72, 1.30))):
                    rime(p, at(s * (P[0] - 0.004), y, z + s * x, -90 * s), 1 + j, 0.42, j * 70)
    # Along the crown: a tray with everything that has to get from one end to the other, through the holes the ribs have there for it.
    fit.tray(p, (0.185, 2.585, -0.14), (0.185, 2.585, -LONG + 0.14), 0.22, 5, 8, out=(1, 0, 0), rest=0.026)
    fit.run(p, [(-0.16, 2.585, -0.13), (-0.16, 2.585, -LONG + 0.13)], 0.040, "lagging", 1.0, [((-0.16, 2.585, z + 0.5), (0, 0, 1), (0, 0.14, 0)) for z in zs[1:-1]])
    fit.run(p, [(-0.29, 2.60, -0.13), (-0.29, 2.60, -LONG + 0.13)], 0.016, "copper", 1.6, [((-0.29, 2.60, z + 0.5), (0, 0, 1), (0, 0.12, 0)) for z in zs[1:-1]])
    for x, y, r in ((-0.16, 2.585, 0.045), (-0.29, 2.60, 0.020)):
        for z, d in ((-0.13, -1), (-LONG + 0.13, 1)):
            collar(p, (x, y, z), (0, 0, d), r)
    for z, d in ((-0.13, -1), (-LONG + 0.13, 1)):  # the cables go through her walls in a box packed with putty
        shell(p, "cast_dark", at(0.17, 2.585, z + d * 0.02), (0.32, 0.12, 0.05), 0.02, 0.006)
    for k in (0, 2, 4):
        hung_lamp(p, at(0, 2.535, -(k + 0.5) * BAY, 90), 1.10, False)
        for e in (-1, 1):
            p.box("steel", at(0, 2.63, -(k + 0.5) * BAY + e * 0.38), (0.030, 0.19, 0.004), 0.001)
    # The two ends.
    m0, m1 = across(p, 0.0, -1, *P), across(p, -LONG, 1, *P)
    mark(p, m1 @ at(0.0, 2.36, 0), "shut", 0.13)
    mark(p, m0 @ at(0.0, 2.36, 0), "coldside", 0.13)
    mark(p, m1 @ at(0.86, 1.56, 0), "eleven", 0.20, -2)
    mark(p, m0 @ at(-0.86, 1.62, 0), "dryer", 0.16)
    for k, z in enumerate(zs[1:-1]):
        mark(p, at(-1.20, 1.62, z + 0.028, 90), f"rib{k + 1}", 0.045)
    # What frost there is stands where the cold comes through: out from the frame of either door, and most at the hatch.
    for m, lots in ((m0, ((-1, 0.72, 0.21, 2), (1, 1.80, 0.17, 1), (0, -0.36, 0.17, 3))), (m1, ((-1, 0.62, 0.12, 4), (1, 0.86, 0.10, 2)))):
        out = m.to_3x3() @ Vector((0, 0, 1))
        for s, y, high, k in lots:
            foot = m @ (Vector((s * 0.655, y, 0)) if s else Vector((y, 2.215, 0)))
            creep(p, foot, out, m.to_3x3() @ Vector((s, 0 if s else 1, 0)), k, high)
    for k, (s, z, y, kind) in enumerate(((1, -3.1, 0.72, 1), (-1, -4.6, 0.62, 2), (1, -8.7, 0.80, 2), (-1, -9.9, 0.7, 1))):
        mark(p, at(s * 1.21, y, z, -90 * s), f"scuff{kind}", 0.42, k * 37)
    mark(p, at(-1.21, 1.62, -9.0, 90), "sixtysix", 0.15, 2)
    for x, z, what, high, t in ((0.14, -2.7, "drag1", 0.40, 8), (-0.22, -6.9, "scrape2", 0.30, 78), (0.30, -10.6, "drag2", 0.32, 100), (-0.42, -4.9, "scrape3", 0.24, 62)):
        mark(p, at(x, 0.001, z, 0, -90), what, high, t)
    return p


def porch():
    """What one sees of her on the way in: the two cheeks of the recess her hatch is in, its sill, and the wall with the way through."""
    p = Raw("KettlePorch")
    for s in (-1, 1):
        # Sheet, no thicker than a finger's nail is wide, its edge folded back all round so that it stands; behind it two ribs, and stays to the wall.
        m, line = at(s * 1.60, 1.0, 1.0, -90 * s), rounded(2.0, 3.4, 0.16, 6)
        pierced(p, "hull_tank", m @ at(0, 0, -0.004), line, [], 0.008, 0.002)
        skin(p, "hull_tank", [[m @ Vector((x * a, y * b, z)) for a, b, z in ((1, 1, -0.004), (1, 1, -0.052), (0.994, 0.9965, -0.052), (0.994, 0.9965, -0.004))] for x, y in line], loop=True)
        for y in (0.05, 1.95):
            p.box("hull_tank", at(s * 1.628, y, 1.0), (0.040, 0.034, 1.94), 0.003)
            p.tube("steel", (s * 1.645, y, 1.62), (s * 1.985, y, 1.17), 0.014, 10)
            p.box("steel", at(s * 1.650, y, 1.62), (0.012, 0.060, 0.080), 0.002)
        screws(p, at(s * 1.60, 1.0, 1.0, -90 * s), [(a * 0.82, b * 1.35) for a in (-1, 1) for b in (-1, -0.33, 0.33, 1)], 0.010)
        p.pipe("steel", [(s * 1.60, 0.55, 1.55), (s * 1.52, 0.55, 1.55), (s * 1.52, 1.65, 1.55), (s * 1.60, 1.65, 1.55)], 0.017, 0.04, 12)
    p.box("kettle_bare", at(0, -0.006, 1.1), (3.16, 0.012, 1.88), 0.002)
    p.box("kettle_bare", at(0, -0.034, 2.035), (3.16, 0.060, 0.008), 0.001)  # its front edge, folded down
    for x in (-1.45, -0.5, 0.5, 1.45):
        for z in (0.26, 1.1, 1.94):
            nut(p, at(x, 0.0, z), 0.010)
    m = across(p, 0.0, 1, *P)
    mark(p, m @ at(-1.06, 1.60, 0), "name", 0.095)
    mark(p, m @ at(0.0, 2.36, 0), "hatch", 0.12)
    for name, now in (("hull_tank", "porch_cheek"), ("kettle_shell", "porch_wall"), ("kettle_bare", "porch_bare")):  # the sun is on these, as it is on nothing else in her
        p.mats[p.mats.index(name)] = now
    return p


# --- the mess ------------------------------------------------------------------------------------

def bag(p, w, wide, high, deep, seed, mat, straps=2, slack=0.0):
    """A soft case, packed: square because of what is in it, and round where that stops. Straps over it, and a loop to pull it out by."""
    q = Vector((seed * 2.3, seed * 1.1, 0.7))
    nu, nv = max(8, round(wide / 0.045)), max(8, round(high / 0.045))
    curve_ = lambda n: [math.sin((k / n - 0.5) * math.pi) * 0.72 + (k / n - 0.5) * 0.56 for k in range(n + 1)]  # closer together near the edges
    us, vs_ = curve_(nu), curve_(nv)

    def out(a, b):
        flat = (max(0.0, 1 - abs(a) ** 9)) ** 0.42 * (max(0.0, 1 - abs(b) ** 9)) ** 0.42
        lumps = noise.noise(Vector((a * wide * 2.4, b * high * 2.4, 0)) + q) * 0.035 + noise.noise(Vector((a * wide * 8, b * high * 8, 4)) + q) * 0.010 + noise.noise(Vector((a * wide * 19, b * high * 19, 9)) + q) * 0.004
        return deep * flat * (1 - slack * (0.5 + 0.5 * b)) + lumps * flat

    slot, seam = p._slot(mat), p._slot("binding")
    rows = [[p.bm.verts.new(w @ Vector((a * wide / 2, b * high / 2, out(a, b)))) for a in us] for b in vs_]
    middle = w @ Vector((0, 0, -1.0))
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            f.material_index, f.smooth = seam if i in (0, nu - 1) or j in (0, nv - 1) else slot, True
            p.lay(f, [(us[a] * wide / 2, vs_[b] * high / 2) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            c = f.calc_center_median()
            p.inward.append((f, c * 2 - middle))
    for k in range(straps):
        x = (k + 0.5) / straps * 1.5 - 0.75
        ribbon(p, [w @ Vector((x * wide / 2, b * high / 2, out(x, b) + 0.004)) for b in [-0.995, -0.96, *[t / 6 for t in range(-5, 6)], 0.96, 0.995]], 0.040, "webbing", w.to_3x3() @ Vector((1, 0, 0)), 0.04)
        buckle(p, w @ at(x * wide / 2, high * 0.10, out(x, 0.2) + 0.010), 0.040)
    ribbon(p, [w @ Vector((a, -high * 0.30, out(a / wide * 2, -0.6) + c)) for a, c in ((-0.09, 0.002), (-0.075, 0.022), (0, 0.040), (0.075, 0.022), (0.09, 0.002))], 0.028, "webbing", w.to_3x3() @ Vector((0, 1, 0)), 0.02)


def mess():
    """Her side, her ribs, her lining and her floor."""
    p = Raw("KettleMess")
    line = arch(*M, -0.02)
    z = lambda k: -FAR - k * ROOM
    parts = [q for q in line if not (q[0] > M[0] - 0.01 and q[1] < 2.40)]
    parts = [(M[0], 2.40), *parts]
    ends = [-FAR + 0.07, z(1), z(2), z(3), -END + 0.05]
    for k, (a, b) in enumerate(zip(ends, ends[1:])):
        sheet(p, "kettle_shell", parts if k == 2 else line, b, a, MID)
        for s in (-1, 1):
            for y in (0.30, 0.86, 1.42, 1.98, 2.45):
                if not (s > 0 and k == 2):
                    long_(p, "kettle_shell", (s * M[0], y, b + 0.01), (s * M[0], y, a - 0.01), (-s, 0, 0))
        for x in (-2.7, -2.1, -1.2, 1.2, 2.1, 2.7):
            long_(p, "kettle_shell", (x, M[1], b + 0.01), (x, M[1], a - 0.01), (0, -1, 0))
    for k in (1, 2, 3):
        ring(p, z(k), line, DEEP, 0.060, "kettle_rib", MID, hole=0.055, pitch=0.33)
        for s in (-1, 1):  # its foot
            loft(p, "kettle_rib", at(s * 3.505, 0.0, z(k) + 0.02, 0, -90), [(0.24, 0.20, 0.02, 0.0), (0.24, 0.20, 0.02, 0.012)], n=3)
            for a, b in ((-0.08, 0.07), (0.08, 0.07), (-0.08, -0.07), (0.08, -0.07)):
                nut(p, at(s * 3.505 + a, 0.012, z(k) + 0.02 + b), 0.012)
            mark(p, at(s * 3.395, 1.70, z(k) + 0.030, -90 * s), f"rib{k + 5}", 0.055)
    # The floor, with its joints staggered, and strips to hook a boot against.
    edges = [-3.62, -2.35, -1.2, 0.0, 1.2, 2.35, 3.62]
    planks(p, edges, [[-FAR + 0.05, z(1.3), z(2.7), -END + 0.05], [-FAR + 0.05, z(0.7), z(2), z(3.3), -END + 0.05]])
    for s in (-1, 1):
        skin(p, "alu", [[Vector((s * (M[0] - u), v, q)) for u, v in ((0, 0), (0.15, 0), (0.15, 0.005), (0.030, 0.005), (0.030, 0.11), (0, 0.11))][::s] for q in ((-FAR + 0.05, -END + 0.05) if s < 0 else (-FAR + 0.05, z(2) - 0.02))])
    skin(p, "alu", [[Vector((M[0] - u, v, q)) for u, v in ((0, 0), (0.15, 0), (0.15, 0.005), (0.030, 0.005), (0.030, 0.11), (0, 0.11))] for q in (z(3), -END + 0.05)])
    # The way out to the rest of her: a thick wall, bare metal round the hole.
    w, h, c = 1.2, 1.95, 0.34  # low enough for what goes along the roof of the long way to go in over it
    q = at(3.66, 0, OUT, -90)
    pierced(p, "kettle_shell", q @ at(0, 1.21, 0), rounded(ROOM - 0.012, 2.46, 0.004, 1), [moved(rounded(w, h, c, 7), 0, h / 2 + 0.05 - 1.21)], 0.30, 0)
    for s in (-1, 1):
        f = q @ at(0, h / 2 + 0.05, s * 0.15, 0 if s > 0 else 180)
        bezel(p, "kettle_bare", f, (w + 0.26, h + 0.13, c + 0.08), (w - 0.02, h - 0.02, c - 0.01), 0.07, 0.012, n=7)
        bolted(p, f @ at(0, 0, 0.07), [v for v in rounded(w + 0.17, h + 0.06, c + 0.05, 7)], 0.22)
    # A roll of leather laced over the top of it and of the way in: heads found them.
    for m, wide, high, r in ((q @ at(0, 0.05, 0.225), w, h, c), (at(0, 0.06, -LONG - 0.205, 180), *WAY)):
        top = [m @ Vector((x, y + high / 2, 0)) for x, y in rounded(wide + 0.10, high + 0.10, r + 0.05, 7) if y > high * 0.28]
        p.pipe("crew_pad", top, 0.034, 0.0, 11)
        for k in range(1, len(top) - 1, 2):
            p.lathe("webbing", aim(top[k], top[k + 1]), [(0.0348, -0.006), (0.0372, -0.004), (0.0372, 0.004), (0.0348, 0.006)], 11)
    # The wall one comes in by.
    front = across(p, -LONG, -1, M[0] - 0.002, M[1] - 0.002, M[2])
    for x in (-2.95, -2.2, -1.5, 1.5, 2.2, 2.95):
        skin(p, "kettle_shell", [[front @ Vector((x + u, y, v)) for u, v in ((-0.03, 0), (-0.016, 0.022), (0.016, 0.022), (0.03, 0))] for y in (0.12, 2.86 if abs(x) < 2.9 else 2.70)])
    # And the one the window is in: it looks at nothing, and nothing warms it.
    end = at(0, 0, -END)
    pw, ph = PANE
    hole = moved(rounded(pw + 0.08, ph + 0.08, 0.28, 7), 0, 1.5)
    pierced(p, "kettle_shell", end, arch(M[0] - 0.002, M[1] - 0.002, M[2], -0.02), [hole], 0.10, 0)
    pierced(p, "shadow", end @ at(0, 0, -0.16), [(-4, -0.2), (4, -0.2), (4, 3.3), (-4, 3.3)], [moved(rounded(pw + 0.30, ph + 0.30, 0.36, 6), 0, 1.5)], 0.02, 0)
    loft(p, "shadow", end @ at(0, 1.5, -0.15), [(pw + 0.09, ph + 0.09, 0.285, 0.0), (pw + 0.09, ph + 0.09, 0.285, 0.10)][::-1], ends=False, n=7)
    f = end @ at(0, 1.5, 0.05)
    bezel(p, "kettle_bare", f, (pw + 0.44, ph + 0.44, 0.42), (pw, ph, 0.24), 0.12, 0.020, n=7)
    bezel(p, "kettle_bare", f @ at(0, 0, 0.0), (pw + 0.58, ph + 0.58, 0.48), (pw + 0.42, ph + 0.42, 0.41), 0.022, 0.006, n=7)
    bolted(p, f @ at(0, 0, 0.12), rounded(pw + 0.26, ph + 0.26, 0.34, 7), 0.20, 0.015)
    seal = [f @ Vector((x, y, 0.010)) for x, y in rounded(pw - 0.012, ph - 0.012, 0.234, 7)]
    p.pipe("rubber", seal + seal[:1], 0.013, 0.0, 6)
    pierced(p, "kettle_glass", end @ at(0, 1.5, -0.02), rounded(pw + 0.04, ph + 0.04, 0.26, 7), [], 0.03, 0)
    # The blanket the window had for the nights, rolled up over it. Nobody was left to let it down.
    top = [end @ Vector((x, 2.44 + 0.012 * math.sin(x * 2.3), 0.150)) for x in [t * 0.05 - 1.35 for t in range(55)]]
    sock(p, top, 0.088, 21, "kettle_cloth")
    for s in (-1, 1):
        turns = [(0.082 - 0.0125 * k + (0.0 if j < 2 else -0.0095), (-0.012, 0.002, 0.002, -0.012)[j]) for k in range(6) for j in range(4)]
        p.lathe("kettle_cloth", aim(top[0 if s < 0 else -1], top[0 if s < 0 else -1] + Vector((s * 0.01, 0, 0))), [(0.088, -0.02), *turns, (0, -0.012)], 22)
    for x in (-0.95, 0.05, 1.0):
        c = end @ Vector((x, 2.44, 0.150))
        ribbon(p, [end @ Vector((x, 2.62, 0.052)), *[c + Vector((0, 0.094 * math.cos(a), 0.094 * math.sin(a))) for a in [t * 0.35 for t in range(1, 10)]], end @ Vector((x, 2.30, 0.056))], 0.042, "webbing", (1, 0, 0), 0.03)
        buckle(p, end @ at(x, 2.44, 0.250), 0.042)
    for x in (-1.36, -0.45, 0.45, 1.36):  # what its foot was hooked to
        p.pipe("steel", [end @ Vector(v) for v in ((x - 0.02, 0.66, 0.05), (x - 0.02, 0.66, 0.085), (x + 0.02, 0.66, 0.085), (x + 0.02, 0.66, 0.05))], 0.004, 0.008, 6)
    # Her lining in here. One was taken down: there is the plate, with the frost on it, and the studs.
    was = dict(tie=0.42, fat=0.055, z=-0.095, deep=DEEP, lining="kettle_lining", fine=1.2)
    long = ROOM - 0.20
    lots = [(1, 0, 0, 1.30, long, 2.06, "kettle_cloth"), (1, 1, 0, 1.74, long, 1.18, "kettle_cloth"), (1, 1, 0, 0.67, long, 0.80, "kettle_cloth_new"), (1, 3, 0, 1.30, long, 2.06, "kettle_cloth_old"),
            (-1, 3, 0, 1.30, long, 2.06, "kettle_cloth"), (-1, 2, 0, 0.67, long, 0.80, "kettle_cloth"), (-1, 0, 0.47, 1.30, 0.62, 2.06, "kettle_cloth_old")]
    for n, (s, k, x, y, wide, high, mat) in enumerate(lots):
        o = Over(s, z(k + 0.5), *M)
        quilt(p, o, x, y, wide, high, 80 + n, mat=mat, **was)
        for e in (-1, 1):
            if wide > 1:
                u = x + e * (wide / 2 - 0.006)
                lace(p, o @ Vector((u, y - high / 2 + 0.06, -0.085)), o @ Vector((u, y + high / 2 - 0.08, -0.085)), Vector((0, 0, s * e * 0.097)), seed=n * 2 + e)
                if (k == 0 and s * e > 0) or (k == 3 and s * e < 0):  # no rib there: a rod on the wall across
                    bar_ = [o @ Vector((u, v, -0.085)) + Vector((0, 0, s * e * 0.097)) for v in (y - high / 2 + 0.02, y + high / 2 - 0.04)]
                    p.pipe("alu", [bar_[0], bar_[1]], 0.005, None, 8)
                    for c in bar_:
                        p.box("alu", at(c.x, c.y, c.z + s * e * 0.025), (0.018, 0.018, 0.06), 0.002)
    o = Over(-1, z(2.5), *M)
    for i in range(5):
        for j in range(4):
            c = o @ Vector(((i / 4 - 0.5) * 1.5, 1.20 + j * 0.37, 0))
            p.lathe("steel", at(-M[0], c.y, c.z, 0, 0, -90), [(0.013, 0), (0.013, 0.003), (0.006, 0.004), (0.006, 0.135), (0, 0.135)], 7)
    # It stands along the ribs and the seams, for those are the ways out, and the middle of the plate has next to none.
    wall_ = lambda x, y: Vector((-M[0] + 0.005, y, z(2.5) - x))
    for x, y, way, k, high in ((-0.83, 1.80, (0, 0, -1), 1, 0.33), (0.83, 1.42, (0, 0, 1), 2, 0.22), (0.26, 1.995, (0, 1, 0), 3, 0.17), (-0.10, 1.085, (0, 1, 0), 4, 0.24),
                              # and a broken line along the seams, heaviest in the corners by the ribs
                              (-0.54, 1.995, (0, 1, 0), 3, 0.22), (0.54, 2.435, (0, -1, 0), 2, 0.24), (-0.52, 1.435, (0, 1, 0), 2, 0.20), (0.56, 1.405, (0, -1, 0), 3, 0.20), (0.83, 2.10, (0, 0, 1), 1, 0.26)):
        creep(p, wall_(x, y), (1, 0, 0), way, k, high)
    # The front wall, either side of the way in, clear of the wheel. Then overhead, but for one that was taken too.
    for n, (x, y, wide, high, mat) in enumerate(((2.05, 1.32, 1.62, 2.10, "kettle_cloth"), (3.14, 1.32, 0.44, 2.10, "kettle_cloth_old"), (-2.28, 1.32, 1.70, 2.10, "kettle_cloth"))):
        quilt(p, front @ at(0, 0, 0.055), -x, y, wide, high, 100 + n, mat=mat, tie=0.42, fat=0.050, z=-0.02, deep=0.055, lining="kettle_lining", fine=1.2)
    for k in range(4):
        for s in (-1, 1):
            if (k, s) == (2, 1):
                continue
            quilt(p, at(s * 1.95, M[1] - DEEP, z(k + 0.5), 0, 90), 0, 0, 2.05, long, 110 + k * 2 + (s > 0), mat="kettle_cloth_old" if (k, s) == (1, -1) else "kettle_cloth", **(was | {"tie": 0.5, "fine": 1.4, "sag": 0.02}))
    for x, dz, way, k, high in ((1.75, -0.83, (0, 0, 1), 2, 0.34), (2.45, 0.83, (0, 0, -1), 1, 0.24), (1.215, 0.25, (1, 0, 0), 3, 0.17)):
        creep(p, (x, M[1] - 0.005, z(2.5) + dz), (0, -1, 0), way, k, high)
    for i in range(4):
        for j in range(3):
            p.lathe("steel", at(1.05 + i * 0.6, M[1], z(2.5) - 0.7 + j * 0.7, 0, 0, 180), [(0.013, 0), (0.013, 0.003), (0.006, 0.004), (0.006, 0.135), (0, 0.135)], 7)
    # A rail along each side, where nothing stands in its way.
    rail(p, -1, 3.27, [z(1.98) - 0.02, z(3), -END + 0.42], 1.13, M[0])
    rail(p, 1, 3.27, [z(0.12), z(1), z(1.93)], 1.13, M[0])
    # What is written.
    mark(p, front @ at(0, 2.50, 0), "head", 0.10, 3)
    mark(p, front @ at(-1.35, 1.60, 0.115), "sittings", 0.62, -1.5)
    mark(p, q @ at(0.0, 2.34, 0.15), "longway", 0.15)
    mark(p, at(3.40, 1.86, z(1.35), -90), "days", 0.34, 2)
    mark(p, at(3.40, 1.80, z(3.3), -90), "sixty", 0.30, -3)
    for x, zz, what, high, t in ((0.5, z(0.8), "drag1", 0.48, 10), (2.75, z(2.42), "scrape2", 0.36, 168), (1.5, z(2.66), "scrape3", 0.30, 24), (-1.4, z(1.4), "drag2", 0.32, 20), (-1.9, z(2.8), "scrape1", 0.36, 118)):
        mark(p, at(x, 0.001, zz, 0, -90), what, high, t)
    return p


def frozen(p, m):
    """Tea that froze in the cup: brown, pushed up out of it in the middle, split across, with a rag of it down one side."""
    slot, n = p._slot("tea_ice"), 26
    rings = [(0.0372, 0.060), (0.0398, 0.088), (0.0400, 0.096), (0.0385, 0.103), (0.0300, 0.110), (0.0190, 0.116), (0.0080, 0.118)]

    def spot(r, y, a, t):
        c = Vector((r * math.cos(a), 0, r * math.sin(a)))
        lump = noise.noise(Vector((c.x * 60, c.z * 60, 3.1))) * 0.0055 + noise.noise(Vector((c.x * 150, c.z * 150, 7.7))) * 0.0022
        split = -0.007 * math.exp(-((c.x * 0.8 + c.z * 0.6 + 0.004 * math.sin(c.z * 160)) / 0.0022) ** 2)  # where it gave
        lean = 0.10 * c.x
        out = 1 + (0.055 * max(0.0, math.cos(a - 0.9)) ** 6 if 0 < t < 3 else 0.0)
        return m @ Vector((c.x * out, y + (lump + split + lean if t > 1 else 0.0), c.z * out))
    rows = [[p.bm.verts.new(spot(r, y, k * math.tau / n, t)) for k in range(n)] for t, (r, y) in enumerate(rings)]
    faces = [p.bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n])) for a, b in zip(rows, rows[1:]) for k in range(n)] + [p.bm.faces.new(rows[-1][::-1])]
    for f in faces:
        f.material_index, f.smooth = slot, True
        f.normal_update()
        p.inward.append((f, f.calc_center_median() + (f.calc_center_median() - m @ Vector((0, 0.05, 0)))))


def ware():
    """What stood in there: where they cooked, where they kept things, and what goes along overhead."""
    p = Raw("KettleWare")
    z = lambda k: -FAR - k * ROOM
    # The galley. Everything in it is behind something, or it would not have stayed.
    g = at(-3.42, 0, -14.30, 90)
    p.box("cast_dark", g @ at(0, 0.055, 0.27), (2.26, 0.11, 0.52), 0.004)
    loft(p, "skin_pale", g @ at(0, 0.11, 0.30, 0, -90), [(2.38, 0.58, 0.02, 0.0), (2.38, 0.58, 0.02, 0.86)], n=3)
    front = g @ at(0, 0, 0.59)
    # A chest that kept things cold, with its lid in front; an oven; two deep drawers; a mouth for waste.
    shell(p, "skin_white", front @ at(-0.86, 0.55, 0.022), (0.56, 0.72, 0.045), 0.05, 0.012)
    for y in (0.32, 0.78):
        p.box("steel", front @ at(-1.150, y, 0.026), (0.026, 0.09, 0.052), 0.004)
    ribbon(p, [front @ Vector((-0.62, y, d)) for y, d in ((0.42, 0.046), (0.46, 0.070), (0.55, 0.082), (0.64, 0.070), (0.68, 0.046))], 0.036, "webbing", (0, 0, 1), 0.03)
    shell(p, "cast_dark", front @ at(-0.18, 0.62, 0.018), (0.66, 0.54, 0.036), 0.03, 0.008)
    shell(p, "steel", front @ at(-0.18, 0.60, 0.042), (0.58, 0.40, 0.014), 0.03, 0.005)
    shell(p, "screen_dead", front @ at(-0.18, 0.62, 0.050), (0.40, 0.17, 0.004), 0.02, 0.001)
    p.pipe("steel", [front @ Vector(v) for v in ((-0.40, 0.45, 0.046), (-0.40, 0.45, 0.085), (0.04, 0.45, 0.085), (0.04, 0.45, 0.046))], 0.009, 0.02, 10)
    for k in range(4):
        x = -0.36 + 0.12 * k
        p.lathe("steel", front @ at(x, 0.845, 0.036, 0, FACE), [(0.011, 0), (0.011, 0.003), (0.0045, 0.005), (0.0035, 0.022 if k != 2 else 0.018), (0, 0.023)], 9)
    louvres(p, front @ at(-0.18, 0.22, 0.002), 0.50, 0.13, 4, "cast_dark")
    for y, high in ((0.32, 0.34), (0.72, 0.38)):
        shell(p, "skin_white", front @ at(0.46, y, 0.014), (0.52, high, 0.028), 0.03, 0.008)
        ribbon(p, [front @ Vector((x, y + high * 0.22, d)) for x, d in ((0.36, 0.028), (0.39, 0.052), (0.46, 0.062), (0.53, 0.052), (0.56, 0.028))], 0.034, "webbing", (0, 1, 0), 0.03)
        for s in (-1, 1):
            p.box("steel", front @ at(0.46 + s * 0.215, y + high / 2 - 0.045, 0.031), (0.036, 0.020, 0.010), 0.002)
    shell(p, "steel", front @ at(0.96, 0.66, 0.006), (0.40, 0.36, 0.012), 0.04, 0.004)
    shell(p, "skin_white", front @ at(0.96, 0.66, 0.026), (0.34, 0.30, 0.030), 0.05, 0.010)
    screws(p, front @ at(0.96, 0.66, 0.012), [(a * 0.180, c * 0.160) for a in (-1, 1) for c in (-1, 1)], 0.006)
    for x in (0.86, 1.06):
        p.box("steel", front @ at(x, 0.505, 0.022), (0.05, 0.030, 0.034), 0.004)
    p.box("steel", front @ at(0.96, 0.785, 0.044), (0.075, 0.034, 0.012), 0.004)
    ribbon(p, [front @ Vector((x, 0.725, d)) for x, d in ((0.86, 0.041), (0.89, 0.062), (0.96, 0.072), (1.03, 0.062), (1.06, 0.041))], 0.034, "webbing", (0, 1, 0), 0.03)
    # Its top, with a lip all round, cords to put things under, and cloths left where they were last hung.
    loft(p, "kettle_top", g @ at(0, 0.97, 0.315, 0, -90), [(2.40, 0.62, 0.03, 0.0), (2.42, 0.64, 0.035, 0.006), (2.42, 0.64, 0.035, 0.036), (2.40, 0.62, 0.03, 0.042)], n=4)
    lip = [g @ Vector((x, 1.015, 0.315 + y)) for x, y in rounded(2.385, 0.605, 0.03, 4)]
    p.pipe("steel", lip + lip[:1], 0.0055, 0.0, 6)
    for x in (-0.95, -0.42, 0.50, 1.02):
        p.pipe("kettle_cord", [g @ Vector((x + d, y, q)) for d, y, q in ((0, 1.012, 0.05), (0.004, 1.020, 0.18), (-0.003, 1.021, 0.34), (0.003, 1.020, 0.50), (0, 1.012, 0.58))], 0.004, 0.03, 6)
        for q in (0.05, 0.58):
            p.lathe("steel", g @ at(x, 1.012, q), [(0.012, 0), (0.012, 0.004), (0.006, 0.010), (0, 0.011)], 10)
    fit.grab_rail(p, g @ at(0, 0.925, 0.592), 2.1, "kettle_bare", 0.060)
    # Behind: a steel sheet, with the two places water came out of, hot and cold, each a gun on a hose.
    back = g @ at(0, 0, 0.05)
    shell(p, "steel", back @ at(0, 1.39, 0.0), (2.38, 0.74, 0.012), 0.02, 0.003)
    screws(p, back @ at(0, 1.39, 0.006), [(a * 1.15, b * 0.33) for a in (-1, -0.33, 0.33, 1) for b in (-1, 1)], 0.007)
    for x, name in ((-0.70, "hot"), (-0.42, "cold")):
        shell(p, "cast_dark", back @ at(x, 1.47, 0.022), (0.17, 0.24, 0.04), 0.02, 0.008)
        p.lathe("steel", back @ at(x, 1.54, 0.042, 0, FACE), [(0.026, 0), (0.026, 0.012), (0.016, 0.016), (0.016, 0.030), (0, 0.030)], 6)
        flex(p, [back @ Vector(v) for v in ((x, 1.54, 0.072), (x, 1.53, 0.13), (x + 0.05, 1.40, 0.16), (x + 0.10, 1.22, 0.13), (x + 0.12, 1.16, 0.085), (x + 0.12, 1.24, 0.060))], 0.009, "rubber", False)
        loft(p, "steel", back @ at(x + 0.12, 1.24, 0.060, 0, -90), [(0.026, 0.026, 0.012, 0.0), (0.034, 0.040, 0.012, 0.03), (0.034, 0.040, 0.012, 0.11), (0.014, 0.014, 0.006, 0.16), (0.012, 0.012, 0.005, 0.20)], n=3)
        p.box("steel", back @ at(x + 0.12, 1.30, 0.018), (0.06, 0.03, 0.03), 0.004)
        mark(p, back @ at(x, 1.41, 0.043), name, 0.036)
    # A rack of cups, six wells, one cup in it; the other five went with the boats.
    shell(p, "kettle_top", back @ at(0.42, 1.30, 0.045), (0.80, 0.045, 0.09), 0.01, 0.004)
    for k in range(6):
        p.lathe("steel", back @ at(0.10 + 0.128 * k, 1.323, 0.050), [(0.048, 0), (0.048, 0.003), (0.040, 0.004), (0.039, -0.012), (0, -0.012)], 20)
    p.lathe("ceramic", back @ at(0.10 + 0.128 * 4, 1.314, 0.050), [(0, 0.004), (0.033, 0.004), (0.039, 0.050), (0.041, 0.092), (0.037, 0.092), (0.034, 0.050), (0.029, 0.012), (0, 0.012)], 24)
    for k in range(6):
        mark(p, back @ at(0.10 + 0.128 * k, 1.255, 0.006), f"cup{k + 1}", 0.036)
    mark(p, back @ at(0.93, 1.50, 0.006), "litre", 0.26, 2)
    mark(p, back @ at(-0.05, 1.60, 0.006), "wipe", 0.10)
    mark(p, front @ at(-0.18, 0.86, 0.037), "oven", 0.022)
    mark(p, front @ at(0.96, 0.44, 0), "waste", 0.10)
    mark(p, front @ at(-0.86, 0.80, 0.045), "keep", 0.085)
    mark(p, front @ at(0.46, 0.60, 0.028), "drawer1", 0.034)
    mark(p, front @ at(0.46, 0.20, 0.028), "drawer2", 0.034)
    # Over it a deep shelf closed with cloth that rolls: the near end is let down, the far end never was fastened again.
    loft(p, "skin_pale", g @ at(0, 1.79, 0.285, 0, -90), [(2.34, 0.50, 0.03, 0.0), (2.38, 0.54, 0.035, 0.012), (2.38, 0.54, 0.035, 0.030)], n=4)
    loft(p, "skin_pale", g @ at(0, 2.38, 0.285, 0, -90), [(2.38, 0.54, 0.035, 0.0), (2.38, 0.54, 0.035, 0.022)], n=4)
    for x in (-1.18, -0.02, 1.18):
        p.box("skin_pale", g @ at(x, 2.10, 0.285), (0.016, 0.56, 0.53), 0.003)
    p.box("shadow", g @ at(0, 2.10, 0.03), (2.34, 0.56, 0.01), 0)
    quilt(p, g @ at(0, 0, 0.60), -0.60, 2.10, 1.12, 0.55, 131, tie=0.36, fat=0.020, mat="kettle_cloth_new", z=-0.045, deep=0.05, lining="kettle_lining")
    for x, y, wide, high, deep, seed, mat in ((0.32, 1.965, 0.52, 0.28, 0.40, 3, "kettle_bag"), (0.87, 1.945, 0.50, 0.24, 0.42, 4, "kettle_bag_old"), (0.60, 2.20, 0.70, 0.17, 0.36, 5, "kettle_cloth_old")):
        bag(p, g @ at(x, y, 0.06), wide, high, deep, seed, mat, 1)
    roll_ = [g @ Vector((x, 2.335, 0.530)) for x in [0.06 + 0.05 * t for t in range(22)]]
    sock(p, roll_, 0.036, 5, "kettle_cloth_new")
    for x in (0.30, 0.90):
        p.lathe("webbing", aim(g @ Vector((x, 2.335, 0.530)), g @ Vector((x + 0.01, 2.335, 0.530))), [(0.036, -0.014), (0.040, -0.012), (0.040, 0.012), (0.036, 0.014)], 14)
    louvres(p, g @ at(-0.62, 1.7885, 0.29, 0, 90), 0.90, 0.30, 7, "cast_dark")
    # Soft lockers either side of the window: frames, and cases held in them. They were filled for six, and then as full as they would go, and then not.
    end = at(0, 0, -END + 0.05)
    for s in (-1, 1):
        for x in (1.52, 2.42, 3.32):
            p.box("kettle_rib", end @ at(s * x, 1.35, 0.13), (0.026, 2.26, 0.26), 0.003)
            for y in (0.24, 2.46):
                p.box("kettle_rib", end @ at(s * x, y, 0.13), (0.09, 0.030, 0.25), 0.003)
        for y in (0.235, 0.98, 1.72, 2.46):
            p.box("kettle_rib", end @ at(s * 2.42, y, 0.13), (1.80, 0.022, 0.26), 0.003)
    cases = {(-1, 0, 0): "kettle_bag", (-1, 1, 0): "kettle_bag_old", (-1, 0, 1): "kettle_bag", (-1, 1, 1): "kettle_bag", (-1, 0, 2): "kettle_bag_old",
             (1, 0, 0): "kettle_bag_old", (1, 1, 0): "kettle_bag", (1, 1, 1): "kettle_bag", (1, 0, 2): "kettle_bag"}
    n = 0
    for s in (-1, 1):
        for i in (0, 1):
            for j in range(3):
                x, y = s * (1.97 + 0.90 * i), 0.605 + 0.742 * j
                mat = cases.get((s, i, j))
                n += 1
                if mat:
                    empty = (s, i, j) in ((-1, 1, 1), (1, 0, 0))
                    bag(p, end @ at(x, y - (0.10 if empty else 0), 0.01), 0.85, 0.48 if empty else 0.69, 0.13 if empty else 0.235, 20 + n, mat, 2, 0.4 if empty else 0.0)
                else:  # nothing in it but the straps, done up, and frost behind
                    for d in (-0.22, 0.20):
                        ribbon(p, [end @ Vector((x + d, y + v, 0.245 - 0.05 * (1 - (v / 0.36) ** 2))) for v in (-0.36, -0.2, 0, 0.2, 0.36)], 0.040, "webbing", (1, 0, 0), 0.05)
                        buckle(p, end @ at(x + d, y + 0.04, 0.203), 0.040)
                    rime(p, end @ at(x - 0.1, y + 0.05, 0.001), 1 + n % 4, 0.66, n * 50)
                    rime(p, end @ at(x + 0.2, y - 0.12, 0.002), 1 + (n + 1) % 4, 0.44, n * 80)
                mark(p, end @ at(x - 0.30, y - 0.371 + 0.0, 0.26), f"case{n}", 0.020)
    # Overhead, below the ribs: the air's trunk, square, with a mouth to a bay, and the tray of cable beside it. Both end in boxes at the walls.
    trunk = (-0.50, 2.665)
    a, b = -FAR + 0.05, -END + 0.06
    loft(p, "skin_pale", at(trunk[0], trunk[1], a, 180), [(0.36, 0.18, 0.02, 0.0), (0.36, 0.18, 0.02, a - b)], n=3)
    for k in range(1, 7):
        q = a - k * (a - b) / 7
        for s in (-1, 1):
            loft(p, "alu", at(trunk[0], trunk[1], q + s * 0.006, 0 if s > 0 else 180), [(0.40, 0.22, 0.03, 0.0), (0.40, 0.22, 0.03, 0.005)], n=3)
        for x in (-0.19, 0.19):
            p.box("steel", at(trunk[0] + x, 2.84, q), (0.004, 0.34, 0.030), 0.001)
    for w, d in ((a, -1), (b, 1)):
        loft(p, "skin_pale", at(trunk[0], trunk[1], w, 0 if d > 0 else 180), [(0.50, 0.24, 0.02, 0.0), (0.50, 0.24, 0.02, 0.03), (0.37, 0.19, 0.02, 0.05)], n=3)
    for k in range(4):
        louvres(p, at(trunk[0], 2.574, z(k + 0.62), 90, 90), 0.42, 0.24, 5, "cast_dark")
        rime(p, at(trunk[0] + 0.02, 2.573, z(k + 0.62) + 0.36, 0, 90), 1 + k, 0.26, k * 90)
    fit.tray(p, (0.10, 2.69, a), (0.10, 2.69, b), 0.26, 8, 9, out=(1, 0, 0), rest=0.026)
    for k in (1, 2, 3):
        for x in (-0.12, 0.12):
            p.box("steel", at(0.10 + x, 2.76, z(k) + 0.09), (0.004, 0.16, 0.030), 0.001)
    for w, d in ((a, -1), (b, 1)):
        shell(p, "cast_dark", at(0.10, 2.69, w + d * 0.04), (0.34, 0.15, 0.08), 0.02, 0.008)
    # Four lamps, dead, and what fed them.
    for x in (-1.75, 1.75):
        for k in (1, 2):
            hung_lamp(p, at(x, 2.755, z(k + 0.5), 90), 1.20, False)
            for e in (-1, 1):
                p.box("steel", at(x, 2.83, z(k + 0.5) + e * 0.43), (0.030, 0.20, 0.004), 0.001)
            p.pipe("cable", [(x, 2.72, z(k + 0.5) + 0.60), (x, 2.74, z(k + 0.5) + 0.68), (x, 2.772, z(k) - 0.055), (0.24 if x > 0 else -0.30, 2.772, z(k) - 0.055), (0.10, 2.735, z(k) - 0.055)], 0.007, 0.04, 8)
    return p


def table():
    """Six places at it and nothing to sit on: a bar to hook a foot under. Six was what it was made for. Sixty more ate at it, in turns, and each tied a
    strap of their own to the bar, with their own knot. They are all still tied."""
    p, r = Raw("KettleTable"), random.Random(60)
    loft(p, "kettle_top", at(0, 0.963, 0, 0, -90), [(2.66, 1.06, 0.40, 0.0), (2.70, 1.10, 0.42, 0.008), (2.70, 1.10, 0.42, 0.034), (2.69, 1.09, 0.415, 0.041)], n=9)
    loft(p, "steel", at(0, 0.978, 0, 0, -90), [(2.704, 1.104, 0.422, 0.0), (2.712, 1.112, 0.426, 0.002), (2.712, 1.112, 0.426, 0.012), (2.704, 1.104, 0.422, 0.014)], n=9)
    # Under it a frame, and two legs that are the frame turned down, bolted to her floor.
    for s in (-1, 1):
        p.box("alu", at(0, 0.935, s * 0.30), (2.10, 0.055, 0.030), 0.003)
        p.box("alu", at(s * 1.05, 0.935, 0), (0.030, 0.055, 0.63), 0.003)
    for x in (-0.8, 0.8):
        for s in (-1, 1):
            loft(p, "alu", at(x, 0.0, s * 0.10, 0, -90), [(0.060, 0.034, 0.006, 0.010), (0.060, 0.034, 0.006, 0.60), (0.060, 0.034, 0.006, 0.915, 0, -s * 0.17)], n=3)
        pierced(p, "alu", at(x, 0.42, 0, 90), rounded(0.21, 0.30, 0.02, 2), [rounded(0.13, 0.21, 0.04, 5)], 0.010, 0)
        loft(p, "kettle_rib", at(x, 0, 0, 0, -90), [(0.34, 0.42, 0.04, 0.0), (0.34, 0.42, 0.04, 0.012), (0.12, 0.30, 0.02, 0.030)], n=4)
        for a in (-1, 1):
            for b in (-1, 1):
                nut(p, at(x + a * 0.13, 0.012, b * 0.17), 0.012)
    # The two bars.
    for s in (-1, 1):
        p.pipe("steel", [(-1.35, 0.0, s * 0.72), (-1.35, 0.17, s * 0.72), (1.35, 0.17, s * 0.72), (1.35, 0.0, s * 0.72)], 0.02, 0.09, 14)
        for x in (-1.35, 1.35):
            p.lathe("steel", at(x, 0, s * 0.72), [(0.050, 0), (0.050, 0.006), (0.026, 0.010), (0.021, 0.018)], 16)
        p.box("steel", at(0, 0.085, s * 0.72), (0.026, 0.17, 0.010), 0.002)
    # Straps. Each goes twice round the bar, is passed through itself, and its end stands out into the room, since nothing here falls.
    kinds = ("webbing", "webbing", "kettle_strap", "kettle_strap", "strap", "webbing", "kettle_strap_pale")
    for s in (-1, 1):
        for k in range(30):
            x = -1.22 + 2.44 * (k + r.uniform(-0.30, 0.30)) / 29
            if abs(x) < 0.05:
                continue
            mat, wide = r.choice(kinds), r.choice((0.025, 0.030, 0.038, 0.038))
            lean = r.uniform(-0.18, 0.18)
            ring_ = [Vector((x + lean * 0.05 * math.sin(a) + 0.010 * a / 6.3, 0.17 + 0.0235 * math.cos(a), s * (0.72 + 0.0235 * math.sin(a)))) for a in [t * 0.42 for t in range(31)]]
            ribbon(p, ring_, wide, mat, (1, 0, 0), 0.02)
            # The knot: the end goes over the turns, under, and draws down on itself.
            c, up_ = Vector((x, 0.196, s * 0.732)), r.uniform(0.3, 1.1)
            knot = [c + Vector((0.020 * math.cos(a) * 0.8, 0.007 * math.sin(a * 2) + 0.004, s * 0.018 * math.sin(a))) for a in [t * 0.5 for t in range(14)]]
            ribbon(p, knot, wide * 0.62, mat, (0, 1, 0), 0.012)
            for e in range(2):
                long = r.uniform(0.03, 0.09) if e else r.choice((0.12, 0.18, 0.26, 0.34, 0.44, 0.52))
                a, bend_, twist = up_ + (0.8 if e else 0), r.choice((-1, 1)) * r.uniform(1.2, 4.6), r.uniform(-2.4, 2.4)
                q, pts, side = c + Vector((0.006 * (1 if e else -1), 0.006, 0)), [], r.uniform(-0.5, 0.5)
                for t in range(13):
                    pts.append(q.copy())
                    a += bend_ * long / 12 * (1.2 + 2.0 * t / 12) + 0.10 * math.sin(t * 1.3 + k)
                    q = q + Vector((side * long / 12, math.sin(a) * long / 12, s * math.cos(a) * long / 12))
                    q.y = max(q.y, 0.03)
                ribbon(p, pts, wide, mat, (1, 0, 0), 0.025, twist)
    # Each place: a hold of flat strap to draw oneself in by, and a cord to put a plate under.
    for s in (-1, 1):
        for k in range(3):
            x = -0.86 + 0.86 * k
            ribbon(p, [(x - 0.13, 0.955, s * 0.50), (x - 0.12, 0.945, s * 0.565), (x - 0.05, 0.925, s * 0.615), (x + 0.05, 0.925, s * 0.615), (x + 0.12, 0.945, s * 0.565), (x + 0.13, 0.955, s * 0.50)], 0.034, "webbing", (0, 1, 0), 0.03)
            for e in (-1, 1):
                p.lathe("steel", at(x + e * 0.19, 1.004, s * 0.42), [(0.012, 0), (0.012, 0.004), (0.006, 0.010), (0, 0.011)], 10)
            p.pipe("kettle_cord", [(x - 0.19, 1.010, s * 0.42), (x - 0.06, 1.011, s * 0.424), (x + 0.07, 1.0105, s * 0.417), (x + 0.19, 1.010, s * 0.42)], 0.0035, 0.05, 6)
            c = (x + 0.0, 1.004, s * 0.26)  # a well for the cup
            p.lathe("steel", at(*c), [(0.050, -0.002), (0.050, 0.004), (0.040, 0.004), (0.038, -0.010), (0, -0.010)], 28)
            mark(p, at(x - 0.02, 1.004, s * 0.36, 0 if s > 0 else 180, -90), f"place{1 + k + (0 if s > 0 else 3)}", 0.030)
    # One cup still in its well, and what was in it stands out of it, the way it went.
    p.lathe("ceramic", at(0.86, 1.0, 0.26), [(0, 0.004), (0.036, 0.004), (0.043, 0.050), (0.045, 0.092), (0.041, 0.092), (0.038, 0.050), (0.033, 0.012), (0, 0.012)], 28)
    frozen(p, at(0.86, 1.0, 0.26))
    for k, (x, y, t, high) in enumerate(((-0.86, 0.40, 0, 0.17), (0.0, 0.42, 4, 0.16), (0.86, 0.42, -4, 0.17), (-0.86, -0.42, 180, 0.16), (0.0, -0.40, 176, 0.17), (0.86, -0.42, 184, 0.16))):
        mark(p, at(x, 1.0045, y, 0, -90), f"elbow{1 + k % 2}", high * 1.5, t)
    mark(p, at(-0.35, 1.0045, 0.04, 0, -90), "count", 0.15, 8)
    return p


def leaf():
    """What closes a way. It goes aside along +x between the two plates. Its foot at 0. Both faces alike: two pressed panels and a grip."""
    p = Raw("KettleLeaf")
    w, h, c = WAY
    pierced(p, "kettle_leaf", at(0, h / 2 + 0.06, 0), rounded(w + 0.10, h + 0.09, c + 0.04, 7), [], 0.075, 0.004, "kettle_leaf")
    for s in (-1, 1):
        q = at(0, 0, s * 0.0375, 0 if s > 0 else 180)
        for y, tall in ((0.58, 0.72), (1.48, 0.80)):
            loft(p, "kettle_leaf", q @ at(0, y, -0.001), [(0.76, tall + 0.02, 0.10, 0.0), (0.72, tall - 0.02, 0.09, 0.012), (0.70, tall - 0.04, 0.085, 0.0135)], n=5)
        rim = [q @ Vector((x, y + h / 2 + 0.06, 0.003)) for x, y in rounded(w - 0.05, h - 0.05, c - 0.02, 7)]
        p.pipe("rubber", rim + rim[:1], 0.008, 0.0, 6)
        loft(p, "steel", q @ at(-0.31, 1.03, 0.030, 90), [(0.012, 0.030, 0.005, 0.0), (0.016, 0.036, 0.007, 0.012), (0.016, 0.036, 0.007, 0.608), (0.012, 0.030, 0.005, 0.62)], n=3)
        for x in (-0.24, 0.24):
            p.box("steel", q @ at(x, 1.03, 0.012), (0.034, 0.030, 0.030), 0.003)
        for (x, y), _ in spots(fine([*rounded(w - 0.14, h - 0.14, c - 0.06, 7), rounded(w - 0.14, h - 0.14, c - 0.06, 7)[0]], 0.1), 0.25):
            nut(p, q @ at(x, y + h / 2 + 0.06, 0, 0, FACE), 0.008)
        mark(p, q @ at(0.0, 1.62, 0.0125), "leaf", 0.17)
    return p


def hub():
    """What a wheel's shaft comes out of the wall by. Drawn from the middle of the wheel, which looks along +z; the wall is 0.17 behind."""
    p = Raw("KettleHub")
    p.lathe("kettle_bare", at(0, 0, 0, 0, FACE), [(0, -0.17), (0.155, -0.17), (0.155, -0.150), (0.148, -0.143), (0.092, -0.138), (0.078, -0.124), (0.072, -0.060), (0.060, -0.052), (0.056, -0.040), (0, -0.040)], 32)
    for k in range(6):
        nut(p, at(0, 0, 0, 0, 0, k * 60 + 30) @ at(0.120, 0, -0.142, 0, FACE), 0.011)
    return p


def eyes():
    """Where a head can be in there, and in the long way looking in."""
    out = [(x, y, z) for x in (-0.8, 0.0, 0.8) for y in (0.35, 1.3, 2.1) for z in (-0.6, -2.4, -4.2, -6.0, -7.8, -9.6, -11.4)]
    out += [(x, y, z) for x in (-2.4, -0.9, 0.7, 2.6) for y in (0.35, 1.2, 1.7, 2.35) for z in (-12.7, -14.2, -15.8, -17.2, -18.5)] + [(4.4, 1.2, OUT), (6.5, 1.2, OUT), (0.0, 1.2, 1.4), (0.0, 1.2, 4.0)]
    return [(x, -z, y) for x, y, z in out]


def looks():
    """And from outside, on her porch."""
    return [(x, -z, y) for x in (-1.0, 0.0, 1.0) for y in (0.4, 1.5, 2.2) for z in (0.8, 2.4, 5.0, 9.0)] + [(x, -z, y) for x in (-4.6, -3.0, -2.3, 2.3, 3.0, 4.6) for y in (-1.6, 0.4, 2.0, 3.6) for z in (1.7, 3.0, 5.0)]


STANDS = {"KettleTable": [at(0.6, 0, -15.9)], "KettleLeaf": [at(0, 0, -LONG)], "KettleHub": [at(-0.90, 1.12, -LONG + 0.30)]}


def draw():
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/mess.json").read_text()).items()})
    obs = [p.done() for p in (passage(), porch(), mess(), ware(), table(), leaf(), hub())]
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    for ob in obs:
        if ob.name in STANDS:
            ob.matrix_world = put @ STANDS[ob.name][0] @ back
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def main(out, quick=False):
    obs = draw()
    fit.settle_marks(obs)
    if not quick:
        apart = {"KettleLeaf", "KettleHub", "KettleTable"}  # each is seen from every side, in one place or another
        only_seen([o for o in obs if o.name not in apart and o.name != "KettlePorch"], eyes(), also=[o for o in obs if o.name == "KettlePorch"])
        only_seen([o for o in obs if o.name == "KettlePorch"], looks(), also=[o for o in obs if o.name == "KettlePass"])
    for ob in obs:
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    s["lane"], s["dark"], s["outside"], s["lit"] = [0.0, 0.8], 1, OUTSIDE, "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
