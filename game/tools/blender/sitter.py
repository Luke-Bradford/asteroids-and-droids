"""The Sitter, S-1: it sat beside people while they woke. A piece to every moving part, each round its own joint, standing and facing -z.

blender --background --factory-startup --python tools/blender/sitter.py -- <work.blend>
halls/sitter.json says where each joint is and how it sits; halls/sitter_model.gd puts it together from the same file.

NAME          The Sitter. S-1 on its back; nobody used it.
WHAT IT DOES  Sat beside people while they woke, felt their pulse, and warmed them with its hands.
HOW IT IS BUILT  By the people who built M-1 and K-2: a dark core, pressed covers with a gap between them, round drums for joints, whatever eyes
              were in the stores. But it was for a ward. So wherever a cover would close on a finger or on hair there is a knitted sleeve
              instead, and wherever somebody might be held against it or lay their head there is a pad: chest, inner arms, lap. It wears felt
              under its feet, because everyone else was asleep, and a brow over its eyes, so that its lamp never shone in a face looking up.
A HUNDRED YEARS LATER   Paint gone where it was held on to: the edges of the forearms, the tops of the shoulders. Palms worn pale and smooth.
LEAVES OUT    A mouth. White plastic. Wheels. A red cross. An apron.
"""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import drape  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from climber import limb, pressed  # noqa: E402
from parts import FACE, _spot, _swell, rounded, skin  # noqa: E402
from seen import only_seen, round_about  # noqa: E402
from shapes import aim, at, start  # noqa: E402

TOLD = json.loads((Path(__file__).resolve().parents[2] / "halls/sitter.json").read_text(encoding="utf8"))
JOINTS, POSES = TOLD["joints"], TOLD["poses"]
PAGES = {
    "sitter": (2048, []),  # all of it
}
FOLDS = "sitter"  # the pages that have cloth on them, whose creases tools/build_skins.sh bakes too
SIDE, DOWN = (0, 0, 0, 0, 0, 90), at(0, 0, 0, 0, 90)  # a lathe lying along x; and z running down a limb, with y to its back


class Own(Raw):
    """Forty joints and two hundred screws: a round thing gets the points it needs and no more."""
    far = False

    def few(self, n, least=6):
        return n

    def lathe(self, mat, where_, profile, sides=16, *args, **more):
        fat = max(r for r, _ in profile)
        super().lathe(mat, where_, profile, min(sides, 7 if fat < 0.012 else 10 if fat < 0.028 else 11 if fat < 0.045 else 14), *args, **more)


def where(pose, joint):
    """Where a joint stands and how it is turned, on an S-1 at nought in this pose."""
    on, x, y, z = JOINTS[joint]
    turn = POSES[pose].get(joint, (0, 0, 0))
    own = at(x, y, z, turn[1], turn[0], turn[2])
    if joint == "Hips":  # the whole of it goes down on to the stool, and leans
        x, y, z = POSES[pose].get("at", (0, 0, 0))
        own = at(x, y, z) @ own
    return where(pose, on) @ own if on else own


def ring(p, mat, w, r, z, wide, high, sides=20):
    """A band round a limb that runs down +z of `w`: r is how fat the limb is there."""
    p.lathe(mat, w @ at(0, 0, z, 0, FACE), [(r, -wide / 2), (r + high, -wide / 2 + high * 0.6), (r + high, wide / 2 - high * 0.6), (r, wide / 2)], sides)


def sleeve(p, w, line, folds=5, deep=0.004, mat="sit_knit", sides=18, squash=1.0):
    """A knitted sleeve over a joint, in soft rings: `line` is (radius, how far along +z)."""
    n, sides = folds * 3, round(sides * 0.75)
    rows = []
    for k in range(n + 1):
        t = k / n * (len(line) - 1)
        i = min(int(t), len(line) - 2)
        r, z = (line[i][j] + (line[i + 1][j] - line[i][j]) * (t - i) for j in (0, 1))
        r += deep * (0.5 if k % 3 else -0.5) if 0 < k < n else -deep
        rows.append([w @ Vector((r * math.cos(a * math.tau / sides), r * squash * math.sin(a * math.tau / sides), z)) for a in range(sides)])
    skin(p, mat, rows, ends=False)


def drum(p, w, r, wide, cap="sit_shell", sides=20):
    """The joint this family has: a dark drum along y of `w`, a waist round it, and a dish with its bolt at each end."""
    h, q = wide / 2, r * 0.18
    p.lathe("sit_core", w, [(r * 0.62, -h), (r - q, -h), (r, -h + q), (r, -wide * 0.09), (r * 0.94, -wide * 0.05), (r * 0.94, wide * 0.05), (r, wide * 0.09), (r, h - q), (r - q, h), (r * 0.62, h)], sides)
    for s in (-1, 1):
        e = w @ at(0, s * h, 0, 0, 0 if s > 0 else 180)
        p.lathe(cap, e, [(r * 0.66, -r * 0.06), (r * 0.66, r * 0.02), (r * 0.58, r * 0.10), (r * 0.44, r * 0.10), (r * 0.40, r * 0.03), (0, r * 0.03)], sides)
        nut(p, e @ at(0, r * 0.03, 0), r * 0.13, "steel")


def pad(p, w, secs, start_, stop, thick, mat="sit_pad", around=14, along=3, bays=0, piped=True):
    """A soft cover sewn on: it swells in the middle, is drawn in along its seams, and has a cord round it."""
    line = _swell(secs, along)
    n, m = len(line) - 1, around
    rows = []
    for k, s in enumerate(line):
        row = []
        for j in range(m + 1):
            u, v = j / m, k / n
            edge = min(1.0, min(u, 1 - u) * m / 2.2, min(v, 1 - v) * n / 1.8)
            q = edge ** 0.5
            if bays:
                q *= 0.62 + 0.38 * abs(math.sin(math.pi * bays * v)) ** 0.5
            row.append(w @ _spot(s, start_ + (stop - start_) * u, 0.002 - thick * q))
        rows.append(row)
    slot, vs = p._slot(mat), [[p.bm.verts.new(q) for q in r] for r in rows]
    middle = w @ Vector((secs[0][4] if len(secs[0]) > 4 else 0, secs[0][5] if len(secs[0]) > 5 else 0, (line[0][0] + line[-1][0]) / 2))
    for a, b in zip(vs, vs[1:]):
        for j in range(m):
            f = p.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            f.material_index, f.smooth = slot, True
            c = f.calc_center_median()
            axis = middle + (w.to_3x3() @ Vector((0, 0, 1))) * ((c - middle).dot(w.to_3x3() @ Vector((0, 0, 1))))
            p.inward.append((f, c * 2 - axis))
    if piped:
        rim = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][-2::-1] + [r[0] for r in rows[-2:0:-1]]
        rim = [q for k, q in enumerate(rim) if k % 2 == 0]
        rings = []
        for k, c in enumerate(rim):
            way = (rim[(k + 1) % len(rim)] - rim[k - 1]).normalized()
            out = (c - middle).normalized()
            side = way.cross(out).normalized()
            rings.append([c + (side * math.cos(t * math.tau / 4) + side.cross(way) * math.sin(t * math.tau / 4)) * 0.0028 for t in range(4)])
        skin(p, "sit_knit", rings, loop=True)


def screws(p, w, secs, spots, r=0.0038):
    """Sunk screws on a cover, each at (which way round, how far down)."""
    line = _swell(secs, 6)
    for a, z in spots:
        s = min(line, key=lambda q: abs(q[0] - z))
        c, d, back = _spot(s, a), _spot(s, a + 3), _spot(s, a, 0.01)
        out = Vector((0, 0, 1)).cross(d - c).normalized()
        out = -out if out.dot(c - back) < 0 else out
        c = Vector((c.x, c.y, z))
        e = w @ aim(c, c + out * 0.01) @ at(0, -0.005, 0)
        p.lathe("sit_core", e, [(r * 1.7, -0.001), (r * 1.7, 0.0006), (0, 0.0006)], 6)
        p.lathe("steel", e, [(r, 0.0004), (r, r * 0.5), (0, r * 0.5)], 6)


# --- the trunk -----------------------------------------------------------------------------------

def hips():
    p = Own("S1_Hips")
    body = [(-0.045, 0.205, 0.150, 3.0), (0.0, 0.215, 0.165, 3.0), (0.045, 0.180, 0.150, 2.8), (0.070, 0.120, 0.120, 2.6)]
    limb(p, "sit_core", DOWN, body, 0.012, 24, 2)
    front = [(-0.050, 0.225, 0.172, 3.0), (-0.010, 0.236, 0.186, 3.0), (0.030, 0.212, 0.178, 2.9)]
    pressed(p, "sit_slate", DOWN, front, 205, 335, 0.008, 16, 2)
    pad(p, DOWN, [(-0.045, 0.222, 0.172, 3.0), (0.0, 0.234, 0.186, 3.0), (0.045, 0.205, 0.178, 2.8), (0.068, 0.140, 0.140, 2.6)], 22, 158, 0.010, around=14, along=3)
    for s in (-1, 1):  # where the legs hang
        p.lathe("sit_core", at(s * 0.092, -0.015, 0, 0, 0, 90), [(0, -0.030), (0.046, -0.030), (0.050, -0.024), (0.050, 0.024), (0.046, 0.030), (0, 0.030)], 20)
    # A belt of webbing with one loop on it, for what a hand wants near.
    p.lathe("strap", at(0, 0.046, 0) @ Matrix.Diagonal((1, 1, 0.80, 1)), [(0.106, -0.016), (0.113, -0.015), (0.113, 0.015), (0.106, 0.016)], 26)
    w = at(0.074, 0.040, -0.078, -32)
    p.box("strap", w, (0.030, 0.052, 0.008), 0.002)
    p.lathe("steel", w @ at(0, -0.030, 0.0, 0, FACE), [(0.0125, -0.002), (0.0150, -0.002), (0.0150, 0.002), (0.0125, 0.002), (0.0125, -0.002)], 12)
    return p


CHEST = [(0.055, 0.225, 0.150, 2.8, 0, 0.0), (0.130, 0.285, 0.190, 2.9, 0, 0.0), (0.230, 0.322, 0.212, 3.0, 0, -0.002), (0.320, 0.330, 0.200, 3.0, 0, 0.0), (0.385, 0.270, 0.160, 2.7, 0, 0.004), (0.415, 0.170, 0.125, 2.4, 0, 0.006)]
UP = at(0, 0, 0, 0, -90)  # z running up a trunk; its y is to the front: 90 is the chest, 270 the back


def grown(secs, by):
    return [(s[0], s[1] + by, s[2] + by, *s[3:]) for s in secs]


def between(secs, a, b, by=0.0):
    line = [s for s in _swell(secs, 8) if a <= s[0] <= b]
    return [(s[0], s[1] + by, s[2] + by, *s[3:]) for s in (line[0], line[len(line) // 3], line[2 * len(line) // 3], line[-1])]


def torso():
    p = Own("S1_Torso")
    sleeve(p, UP, [(0.092, -0.050), (0.088, 0.0), (0.098, 0.062)], 6, 0.006, sides=22, squash=0.74)
    limb(p, "sit_core", UP, CHEST, 0.012, 28, 2)
    # The back: one cover from side to side, a hatch in it, and its number.
    back = between(CHEST, 0.085, 0.372, 0.016)
    pressed(p, "sit_shell", UP, back, 186, 354, 0.009, 24, 2)
    # Two covers in front, that fold away from the middle to get at the works.
    low, high = between(CHEST, 0.078, 0.200, 0.016), between(CHEST, 0.208, 0.378, 0.016)
    pressed(p, "sit_slate", UP, low, 6, 174, 0.009, 22, 2)
    pressed(p, "sit_shell", UP, high, 4, 176, 0.009, 24, 2)
    screws(p, UP, high, [(a, z) for a in (14, 166) for z in (0.228, 0.345)])
    screws(p, UP, low, [(a, z) for a in (16, 164) for z in (0.098, 0.182)])
    screws(p, UP, back, [(a, z) for a in (198, 342) for z in (0.110, 0.225, 0.345)])
    # What somebody was held against: a pad down the breast, buttoned through.
    pad(p, UP, between(CHEST, 0.120, 0.352, 0.018), 52, 128, 0.013, around=14, along=3, bays=3)
    for z in (0.197, 0.275):
        s = min(_swell(CHEST, 8), key=lambda q: abs(q[0] - z))
        p.lathe("sit_knit", UP @ at(0, s[2] / 2 + s[5] + 0.0155, z), [(0.0075, 0), (0.0060, 0.0030), (0, 0.0036)], 10)
    # Dark ribs at its sides, where it breathes.
    for s in (-1, 1):
        for k in range(4):
            z = 0.125 + k * 0.052
            q = min(_swell(CHEST, 8), key=lambda c: abs(c[0] - z))
            p.box("sit_core", UP @ at(s * (q[1] / 2 + 0.001), 0, z), (0.010, 0.030, 0.018), 0.003)
        # Its shoulders: a steel stub from the works to the arm, and a yoke over it.
        p.lathe("steel", at(s * 0.150, 0.355, 0.0, 0, 0, -90 * s), [(0.030, -0.030), (0.030, 0.004), (0.036, 0.006), (0.036, 0.014), (0.030, 0.016)], 18)
        pad(p, UP @ at(s * 0.112, 0.002, 0.368, s * 90, 0), [(-0.036, 0.120, 0.052, 2.6), (0.0, 0.140, 0.060, 2.6), (0.050, 0.120, 0.052, 2.4)], *((2, 178) if s > 0 else (182, 358)), 0.008, around=12, along=2)
    # A handle behind the neck, by which it could be drawn away from somebody it would not leave.
    p.pipe("steel", [(-0.045, 0.372, 0.082), (-0.045, 0.385, 0.104), (0.045, 0.385, 0.104), (0.045, 0.372, 0.082)], 0.0055, 0.018, 8)
    p.pipe("tag_red", [(-0.030, 0.385, 0.104), (0.030, 0.385, 0.104)], 0.0085, 0.0, 8)
    stain(p, "s1_chest", 0.0, 0.208, 0.262)
    watch(p, UP @ at(-0.082, 0.0995, 0.318, 0, -84, 0))
    mark(p, at(0, 0.262, 0.115), "s1", 0.052)
    mark(p, at(0.086, 0.130, 0.098, 18), "s1_plate", 0.030)
    return p


def stain(p, name, x, y, high, cuts=(12, 10), off=0.0009):
    """A stain out of the sheet of marks laid over whatever is there, as seen from in front, bent as that is. `x`, `y`: its middle."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    tree, wide = drape.BVHTree.FromBMesh(p.bm), high * shape
    vs = {}
    for j in range(cuts[1] + 1):
        for i in range(cuts[0] + 1):
            spot, normal, _, _ = tree.ray_cast(Vector((x + (0.5 - i / cuts[0]) * wide, y + (j / cuts[1] - 0.5) * high, -0.5)), Vector((0, 0, 1)), 0.52)
            if spot is not None and abs(normal.z) > 0.25:  # no further round it than one sees from there
                vs[i, j] = p.bm.verts.new(spot + normal * off * (1 if normal.z < 0 else -1) + Vector((0, 0, -0.0006)))
    laid = p.bm.faces.layers.int.get("laid") or p.bm.faces.layers.int.new("laid")
    for i, j in [q for q in vs if all((q[0] + a, q[1] + b) in vs for a, b in ((1, 0), (0, 1), (1, 1)))]:
        around = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
        f = p.bm.faces.new([vs[q] for q in around])
        f.material_index, f.smooth, f[laid] = p._slot("mark"), True, 1
        p.inward.append((f, f.calc_center_median() + Vector((0, 0, -1))))
        for l, (a, b) in zip(f.loops, around):
            l[p.marked].uv = (u0 + (u1 - u0) * a / cuts[0], v0 + (v1 - v0) * b / cuts[1])


def watch(p, w):
    """Pinned on by a bar, upside down, so that whoever wears it reads it from above. `w`: the middle of the bar, +z out of the chest."""
    f = w @ at(0, 0, 0.004)
    p.lathe("steel", f @ at(0, 0, 0, 0, 0, 90), [(0, -0.021), (0.0032, -0.020), (0.0032, 0.020), (0, 0.021)], 8)
    p.box("steel", f @ at(0, -0.012, 0.0005), (0.012, 0.022, 0.0022), 0.0006)
    c = f @ at(0, -0.043, 0.001)
    p.lathe("steel", c @ at(0, 0.0205, 0.001, 0, FACE), [(0.0035, -0.001), (0.0055, -0.001), (0.0055, 0.001), (0.0035, 0.001), (0.0035, -0.001)], 10)
    p.lathe("steel", c @ at(0, 0, -0.004, 0, FACE), [(0, 0), (0.0175, 0), (0.0200, 0.0025), (0.0200, 0.0065), (0.0182, 0.0085), (0.0165, 0.0078), (0.0160, 0.0066)], 26)
    p.lathe("ward_sheet", c @ at(0, 0, 0.0024, 0, FACE), [(0.0162, 0), (0, 0)], 26)
    p.lathe("steel", c @ at(0, -0.0205, -0.0005, 0, 0, 180), [(0.0030, -0.001), (0.0030, 0.004), (0.0022, 0.005), (0, 0.005)], 9)
    mark(p, c @ at(0, 0, 0.0026), "watch", 0.0320, 180, laid=True)


def neck():
    p = Own("S1_Neck")
    sleeve(p, UP, [(0.052, -0.028), (0.043, 0.010), (0.040, 0.045), (0.044, 0.085)], 6, 0.005, sides=18)
    return p


def head():
    """Wide and low like the rest of the family's, with the one dark slot; but a brow hangs over it, and its cheeks and the back of it are padded."""
    p = Own("S1_Head")
    drum(p, at(0, 0.006, 0, 0, 0, 90), 0.030, 0.074, sides=16)
    h = at(0, 0.080, -0.012)
    core = [(-0.090, 0.170, 0.108, 3.0), (-0.030, 0.196, 0.132, 2.9), (0.045, 0.186, 0.130, 2.8), (0.094, 0.130, 0.088, 2.6)]
    limb(p, "sit_core", h, core, 0.014, 28, 2)
    top = [(-0.118, 0.186, 0.128, 2.9, 0, 0.007), (-0.080, 0.206, 0.146, 2.9, 0, 0.004), (-0.020, 0.216, 0.156, 2.9), (0.045, 0.204, 0.150, 2.8), (0.092, 0.158, 0.112, 2.6)]
    pressed(p, "sit_shell", h, top, 10, 170, 0.009, 26, 2)
    screws(p, h, top, [(a, z) for a in (28, 152) for z in (-0.060, 0.062)])
    # Under the slot it is soft, right round to behind.
    pad(p, h, [(-0.098, 0.178, 0.116, 3.0), (-0.030, 0.208, 0.146, 2.9), (0.045, 0.198, 0.142, 2.8), (0.090, 0.150, 0.102, 2.6)], 188, 352, 0.009, around=18, along=3)
    pressed(p, "sit_slate", h, between(top, 0.050, 0.092, 0.006), 30, 150, 0.006, 14, 1)
    # The slot, and the eyes in it: a big one for looking, a small one, and a lamp no brighter than it has to be.
    f = h @ at(0, 0.004, -0.0925, 180)
    p.slab("sit_face", f, rounded(0.158, 0.050, 0.024, 6), 0.014, 0.003)
    line = [f @ Vector((x, y, 0.0085)) for x, y in rounded(0.160, 0.052, 0.025, 6)]
    rings = []
    for k, c in enumerate(line):
        way = (line[(k + 1) % len(line)] - line[k - 1]).normalized()
        out = f.to_3x3() @ Vector((0, 0, 1))
        rings.append([c + (way.cross(out) * math.cos(t * math.tau / 6) + out * math.sin(t * math.tau / 6)) * 0.0032 for t in range(6)])
    skin(p, "steel", rings, loop=True)
    for x, r, mat in ((-0.036, 0.0165, "sit_eye"), (0.030, 0.0115, "sit_eye"), (0.058, 0.0060, "sit_lamp")):
        e = f @ at(x, 0, 0.0065, 0, FACE)
        p.lathe("steel", e, [(r + 0.0040, 0), (r + 0.0040, 0.0040), (r + 0.0015, 0.0060), (r, 0.0035)], 20)
        p.lathe(mat, e, [(r, 0.0030), (r * 0.72, 0.0062), (r * 0.36, 0.0080), (0, 0.0086)], 18)
    # An ear each side: a fat round pad, to lay against somebody and listen with.
    for s in (-1, 1):
        e = h @ at(s * 0.099, 0.000, 0.012, 0, 0, -90 * s)
        p.lathe("sit_core", e, [(0.036, -0.006), (0.036, 0.008), (0.032, 0.011)], 20)
        p.lathe("sit_pad", e, [(0.033, 0.010), (0.031, 0.016), (0.022, 0.019), (0.012, 0.0165), (0, 0.0155)], 20)
        p.lathe("steel", e, [(0.0045, 0.0150), (0.0035, 0.0172), (0, 0.0176)], 8)
    return p


# --- the limbs: the right ones, for the game turns them over to make the left ---------------------

def upper_arm():
    p = Own("S1_UpperArm")
    drum(p, at(0.004, 0, 0, 0, 0, 90), 0.043, 0.072)
    limb(p, "sit_core", DOWN, [(0.020, 0.052, 0.062, 2.4), (0.140, 0.060, 0.070, 2.4), (0.268, 0.050, 0.056, 2.4)], 0.008, 18, 1)
    shell = [(0.058, 0.080, 0.094, 2.6, 0.006), (0.120, 0.086, 0.100, 2.6, 0.005), (0.215, 0.076, 0.086, 2.5, 0.003)]
    pressed(p, "sit_slate", DOWN, shell, -112, 112, 0.007, 20, 2)
    screws(p, DOWN, shell, [(a, z) for a in (-62, 62) for z in (0.080, 0.195)])
    pad(p, DOWN, [(0.062, 0.072, 0.084, 2.5), (0.130, 0.080, 0.092, 2.5), (0.212, 0.070, 0.080, 2.5)], 122, 238, 0.008, around=10, along=3)
    # A soft cap over the shoulder, which is where a head goes.
    pad(p, at(0.012, 0.002, 0, 90, 0, 0) @ at(0, 0, 0, 0, 0, 0), [(-0.030, 0.092, 0.092, 2.2), (0.0, 0.108, 0.108, 2.2), (0.034, 0.096, 0.096, 2.2)], 20, 160, 0.008, around=14, along=3)
    sleeve(p, DOWN, [(0.034, 0.236), (0.039, 0.262), (0.041, 0.290)], 3, 0.005, sides=16)
    return p


def forearm():
    p = Own("S1_Forearm")
    drum(p, at(0, 0, 0, 0, 0, 90), 0.031, 0.094, sides=18)  # it stands out of the sleeve at either side
    sleeve(p, DOWN, [(0.040, 0.006), (0.040, 0.030), (0.035, 0.052)], 3, 0.005, sides=16)
    limb(p, "sit_core", DOWN, [(0.020, 0.054, 0.060, 2.4), (0.110, 0.060, 0.068, 2.4), (0.240, 0.040, 0.052, 2.4)], 0.007, 18, 1)
    shell = [(0.050, 0.076, 0.082, 2.6, 0.003), (0.110, 0.082, 0.090, 2.6, 0.003), (0.180, 0.068, 0.078, 2.5, 0.002), (0.216, 0.060, 0.070, 2.5, 0.001)]
    pressed(p, "sit_shell", DOWN, shell, -116, 116, 0.007, 20, 2)
    screws(p, DOWN, shell, [(a, z) for a in (-70, 70) for z in (0.070, 0.196)], 0.0034)
    pad(p, DOWN, [(0.054, 0.066, 0.074, 2.5), (0.120, 0.074, 0.082, 2.5), (0.214, 0.054, 0.064, 2.5)], 126, 234, 0.008, around=10, along=3, bays=2)
    ring(p, "steel", DOWN @ Matrix.Diagonal((1, 1.12, 1, 1)), 0.0245, 0.229, 0.010, 0.004)
    sleeve(p, DOWN, [(0.026, 0.232), (0.026, 0.250), (0.025, 0.272)], 4, 0.003, sides=14, squash=1.18)
    return p


def bent(points, r, mat, p, back=None, flat=0.86, sides=9):
    """A finger, one length running into the next: fat over each bone, drawn in at each joint, and round at the end. `points`: (x, y, z, fat)."""
    line = [Vector(q[:3]) for q in points]
    side, rows = None, []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = Vector((0, 0, 1)) if side is None else side
        side = (side - way * side.dot(way)).normalized()
        over = way.cross(side)
        fat = points[k][3]
        rows.append([c + (side * math.cos(t * math.tau / sides) * fat + over * math.sin(t * math.tau / sides) * fat * flat) for t in range(sides)])
    skin(p, mat, rows)
    return line


def hand():
    """Broad and soft. The back of it is the only hard thing: the rest is one glove, of what a warm palm wants to be made of."""
    p = Own("S1_Hand")
    palm = [(-0.006, 0.034, 0.050, 2.4), (0.018, 0.038, 0.070, 2.6), (0.050, 0.036, 0.086, 2.8), (0.086, 0.030, 0.084, 2.8), (0.100, 0.022, 0.078, 2.6)]
    limb(p, "sit_palm", DOWN, palm, 0.008, 22, 2)
    # Its pads: the heel, the ball of the thumb, and one long one under the fingers. That is where it is warm.
    for y, z, a, b, c in ((-0.026, 0.020, 0.024, 0.020, 0.011), (-0.034, -0.024, 0.027, 0.019, 0.013), (-0.074, 0.000, 0.016, 0.038, 0.009)):
        rows = [[Vector((-0.012 - c * math.cos(t), y + a * math.sin(t) * math.cos(u), z + b * math.sin(t) * math.sin(u))) for u in (k * math.tau / 14 for k in range(14))] for t in (1.5, 1.1, 0.7, 0.32)]
        skin(p, "sit_palm", rows)
    plate = [(0.012, 0.047, 0.064, 2.8), (0.045, 0.046, 0.088, 3.0), (0.080, 0.040, 0.088, 3.0)]
    pressed(p, "sit_shell", DOWN, plate, -52, 52, 0.0045, 12, 2)
    screws(p, DOWN, plate, [(-30, 0.066), (30, 0.066), (0, 0.024)], 0.0028)
    return p


KNUCKLES = ((-0.0305, 0.0098, 0.000, 0.92), (-0.0100, 0.0104, 0.004, 1.0), (0.0105, 0.0100, 0.003, 0.97), (0.0300, 0.0086, -0.003, 0.80))  # z, how fat, how far down, how long


def fingers():
    """Four that close as one. They are bent a little even when open, as a hand's are that has held on to things."""
    p = Own("S1_Fingers")
    for z, r, low, long in KNUCKLES:
        x, y, a, points = 0.0, 0.010 - low, math.radians(4), []
        # three bones, and between them a joint one can see
        for n, (bone, turn) in enumerate(((0.040, 20), (0.026, 24), (0.021, 20))):
            bone *= long
            for t in (0.0, 0.2, 0.5, 0.8):
                fat = r * (1.0 - 0.06 * n) * {0.0: 0.93, 0.2: 1.06, 0.5: 1.0, 0.8: 1.03}[t]
                points.append((x - math.sin(a) * bone * t, y - math.cos(a) * bone * t, z, fat))
            x, y = x - math.sin(a) * bone, y - math.cos(a) * bone
            a += math.radians(turn)
        points += [(x, y, z, r * 0.78), (x - math.sin(a) * r * 0.45, y - math.cos(a) * r * 0.45, z, r * 0.42)]
        line = bent(points, r, "sit_palm", p)
        # A hard scale over each of the first two bones, and the drum it turns on.
        for i, j in ((1, 3), (5, 7)):
            c, d = line[i], line[j]
            w = aim(c, d)
            n = Vector((1, 0, 0)) - (d - c).normalized() * (d - c).normalized().x
            w = Matrix.Translation((c + d) / 2 + n.normalized() * r * 0.74) @ Matrix((n.normalized(), (d - c).normalized(), n.normalized().cross((d - c).normalized()))).transposed().to_4x4()
            p.box("sit_shell", w, (0.0036, (d - c).length * 1.18, r * 1.42), 0.0015)
        p.lathe("sit_core", at(0.001, 0.001 - low, z, 0, FACE), [(0, -r * 0.98), (r * 0.86, -r * 0.94), (r * 0.86, r * 0.94), (0, r * 0.98)], 10)
    return p


def thumb():
    p = Own("S1_Thumb")
    p.lathe("sit_core", at(0, 0, 0, 0, 0, 30), [(0, -0.013), (0.0125, -0.012), (0.0125, 0.012), (0, 0.013)], 12)
    x, y, z, points = 0.0, 0.0, 0.0, []
    for n, (bone, way) in enumerate(((0.034, (-0.30, -0.62, -0.72)), (0.026, (-0.52, -0.72, -0.46)))):
        way = Vector(way).normalized()
        for t in (0.0, 0.25, 0.55, 0.85):
            points.append((x + way.x * bone * t, y + way.y * bone * t, z + way.z * bone * t, 0.0122 * (1 - 0.08 * n) * {0.0: 0.92, 0.25: 1.06, 0.55: 1.0, 0.85: 1.02}[t]))
        x, y, z = x + way.x * bone, y + way.y * bone, z + way.z * bone
    points += [(x, y, z, 0.0092), (x + way.x * 0.006, y + way.y * 0.006, z + way.z * 0.006, 0.005)]
    bent(points, 0.012, "sit_palm", p, flat=0.9, sides=10)
    return p


def thigh():
    p = Own("S1_Thigh")
    drum(p, at(0.030, 0, 0, 0, 0, 90), 0.055, 0.060)
    limb(p, "sit_core", DOWN, [(0.010, 0.080, 0.096, 2.4), (0.180, 0.086, 0.100, 2.4), (0.350, 0.066, 0.076, 2.4)], 0.010, 20, 1)
    shell = [(0.076, 0.108, 0.126, 2.7, 0.006), (0.170, 0.112, 0.130, 2.7, 0.004), (0.300, 0.094, 0.108, 2.6, 0.002)]
    pressed(p, "sit_shell", DOWN, shell, -62, 128, 0.008, 22, 2)
    screws(p, DOWN, shell, [(a, z) for a in (-30, 96) for z in (0.100, 0.275)])
    # Its lap is soft.
    pad(p, DOWN, [(0.070, 0.102, 0.120, 2.6), (0.170, 0.108, 0.126, 2.6), (0.305, 0.088, 0.100, 2.5)], 184, 290, 0.012, around=12, along=4, bays=3)
    sleeve(p, DOWN, [(0.044, 0.318), (0.050, 0.345), (0.052, 0.372)], 3, 0.005, sides=18)
    return p


def shin():
    p = Own("S1_Shin")
    drum(p, at(0, 0, 0, 0, 0, 90), 0.048, 0.092)
    pad(p, DOWN, [(-0.040, 0.066, 0.100, 2.4), (0.0, 0.086, 0.116, 2.5), (0.048, 0.076, 0.104, 2.5)], 222, 318, 0.010, around=10, along=3)
    limb(p, "sit_core", DOWN, [(0.030, 0.062, 0.070, 2.4), (0.150, 0.066, 0.078, 2.4), (0.330, 0.046, 0.054, 2.4)], 0.008, 18, 1)
    shell = [(0.064, 0.086, 0.102, 2.7), (0.140, 0.092, 0.110, 2.7, 0, 0.003), (0.290, 0.066, 0.078, 2.5)]
    pressed(p, "sit_shell", DOWN, shell, 176, 364, 0.007, 20, 2)
    pressed(p, "sit_slate", DOWN, shell, 10, 170, 0.007, 16, 2)
    screws(p, DOWN, shell, [(a, z) for a in (200, 340) for z in (0.086, 0.262)])
    sleeve(p, DOWN, [(0.032, 0.296), (0.034, 0.330), (0.040, 0.378)], 4, 0.005, sides=16)
    return p


def foot():
    """A broad foot in a felt overshoe, tied on, and a plate in the sole that holds to steel."""
    p = Own("S1_Foot")
    drum(p, at(0, 0, 0, 0, 0, 90), 0.030, 0.062, sides=16)
    along = at(0, -0.044, 0, 0, 0)  # z runs to the heel
    sole = [(-0.170, 0.070, 0.030, 2.4, 0, -0.018), (-0.140, 0.092, 0.050, 2.8, 0, -0.010), (-0.070, 0.098, 0.070, 2.8, 0, 0.0), (0.010, 0.088, 0.084, 2.8, 0, 0.008), (0.062, 0.078, 0.066, 2.6, 0, 0.0), (0.078, 0.056, 0.040, 2.4, 0, -0.010)]
    limb(p, "sit_sole", along, sole, 0.008, 22, 2)
    p.slab("sit_core", at(0, -0.081, -0.045, 0, 90), [(0.043 * math.sin(a) * (1.0 if math.cos(a) > 0 else 0.86), 0.118 * math.cos(a)) for a in (k * math.tau / 24 for k in range(24))], 0.008, 0.002)
    pressed(p, "sit_slate", along, [(-0.128, 0.100, 0.060, 2.8, 0, -0.008), (-0.070, 0.107, 0.080, 2.8, 0, 0.0), (-0.030, 0.104, 0.090, 2.8, 0, 0.004)], 20, 160, 0.006, 16, 2)
    for z in (-0.018, 0.012):  # the lace
        p.lathe("strap", at(0, -0.036 + z * 0.3, z, 0, -70), [(0.047, -0.005), (0.050, -0.004), (0.050, 0.004), (0.047, 0.005)], 16)
    return p


BODY = {"Hips": hips, "Torso": torso, "Neck": neck, "Head": head, "UpperArm": upper_arm, "Forearm": forearm, "Hand": hand, "Fingers": fingers, "Thumb": thumb, "Thigh": thigh, "Shin": shin, "Foot": foot}
OVER = Matrix.Diagonal((-1, 1, 1, 1))  # right made left


def stand(obs, pose):
    """Set every piece where it is in this pose, and its left where there is one."""
    put, far = shapes.TO_BLENDER, []
    for name in BODY:
        ob = obs[name]
        ob.matrix_world = put @ where(pose, name) @ put.inverted()
        if name + "L" in JOINTS:
            o = bpy.data.objects.get(ob.name + "Copy") or bpy.data.objects.new(ob.name + "Copy", ob.data)
            if o.name not in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.link(o)
            o.matrix_world = put @ where(pose, name + "L") @ OVER @ put.inverted()
            far.append(o)
    bpy.context.view_layer.update()
    return far


# --- the blanket ---------------------------------------------------------------------------------------

WIDE, HIGH = 2.02, 1.08  # as it came off the bed; its long side goes round


def seat():
    """What it sits on, plain, for the cloth to lie against."""
    p = Raw("seat")
    p.lathe("sit_core", at(0, 0, 0.02), [(0, 0.0), (0.17, 0.0), (0.17, 0.02), (0.03, 0.03), (0.03, 0.36), (0.17, 0.39), (0.18, 0.43), (0, 0.435)], 20)
    return p.done()


def along(points, n):
    """`n` places the same way apart along a smooth line through these."""
    q = [Vector(v) for v in points]
    q = [q[0] * 2 - q[1], *q, q[-1] * 2 - q[-2]]
    line = [0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in (k / 16 for k in range(16))] + [q[-2]]
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + (b - a).length)
    out, k = [], 0
    for i in range(n):
        want = far[-1] * i / (n - 1)
        while k < len(line) - 2 and far[k + 1] < want:
            k += 1
        t = (want - far[k]) / max(far[k + 1] - far[k], 1e-9)
        out.append(line[k].lerp(line[k + 1], min(1.0, t)))
    return out, far[-1]


def thrown(obs, pose="sit", fine=0.024, frames=160):
    """Put round it from behind by somebody who had not much time: over the back of the neck, down over the left arm it was holding out, down its
    right side, across the lap and in under the far thigh. That one edge is all that was placed by hand; the rest fell. Its chest is bare."""
    lefts = stand(obs, pose)
    body = drape.solid([*obs.values(), *lefts, seat()], "body", fat=0.013)
    skin_ = drape.tree(body)
    # The edge, both ways from the back of the neck; and where the hands carried it on the way there.
    if pose == "sit":
        nape = (-0.022, 1.075, -0.070)
        right = [(0.070, 1.050, -0.150), (0.130, 0.985, -0.245), (0.155, 0.86, -0.285), (0.150, 0.74, -0.320), (0.105, 0.655, -0.335), (-0.02, 0.605, -0.360), (-0.140, 0.590, -0.365), (-0.225, 0.555, -0.345), (-0.255, 0.43, -0.310)]
        left = [(-0.115, 1.050, -0.120), (-0.200, 1.020, -0.170), (-0.280, 0.930, -0.255), (-0.365, 0.800, -0.330), (-0.415, 0.680, -0.300), (-0.420, 0.50, -0.245), (-0.405, 0.34, -0.21)]
        by_right = [(0.12, 1.12, -0.18), (0.34, 1.06, -0.42), (0.42, 0.86, -0.62), (0.36, 0.70, -0.80), (0.16, 0.62, -0.88), (-0.04, 0.58, -0.86), (-0.20, 0.56, -0.84)]
        by_left = [(-0.16, 1.14, -0.14), (-0.32, 1.08, -0.26), (-0.46, 0.96, -0.38), (-0.56, 0.80, -0.36), (-0.58, 0.62, -0.30), (-0.56, 0.45, -0.26)]
    else:
        nape = (0.0, 1.415, 0.060)
        right = [(0.080, 1.38, -0.060), (0.130, 1.29, -0.120), (0.155, 1.12, -0.150), (0.150, 0.90, -0.155), (0.150, 0.60, -0.150)]
        left = [(-x, y, z) for x, y, z in right]
        by_right = [(0.12, 1.45, -0.08), (0.34, 1.34, -0.30), (0.40, 1.14, -0.40), (0.38, 0.90, -0.42)]
        by_left = [(-x, y, z) for x, y, z in by_right]
    far = lambda line: sum((Vector(b) - Vector(a)).length for a, b in zip(line, line[1:]))
    m = round(WIDE / fine) + 1
    mid = round((m - 1) * far([nape, *right]) / far([*right[::-1], nape, *left]))  # which thread lies on the back of the neck
    both = lambda r, n_, l: [*along([*r[::-1], n_], mid + 1)[0], *along([n_, *l], m - mid)[0][1:]]
    path = both(right, nape, left)
    path = [Vector(q) for q in drape.clear_of(drape.np.array([[tuple(q) for q in path]]), skin_, 0.006)[0]]
    n = round(HIGH / fine) + 1
    neck = Vector(nape) + Vector((0, 0.13, 0.16))
    # It is held out flat behind, brought round with both arms wide, and let down.
    rows = [[neck + Vector(((mid - i) / (m - 1) * WIDE, -0.10 * d - 0.9 * max(0, d - 0.25) * 0.55, d if d < 0.25 else 0.25 + (d - 0.25) * 0.86)) for i in range(m)] for d in (j / (n - 1) * HIGH for j in range(n))]
    wide = [(0.28, neck.y + 0.03, 0.10), (0.50, neck.y + 0.02, -0.05), (0.60, neck.y - 0.02, -0.36), (0.50, neck.y - 0.12, -0.70)]
    pins = {(0, i): 1.0 for i in range(m)}
    stops = [(35, both(wide, tuple(neck), [(-x, y, z) for x, y, z in wide])), (70, both(by_right, tuple(Vector(nape) + Vector((0, 0.05, 0.04))), by_left)), (105, path)]
    moves = [(f, {(0, i): q for i, q in enumerate(line)}) for f, line in stops]
    floor = Raw("floor")
    floor.box("sit_core", at(0, -0.05, 0), (5, 0.1, 5), 0)
    got = drape.fall("S1_Blanket", rows, [body, floor.done()], pins, moves, frames, stiff=3.0, firm=30)
    got = drape.clear_of(drape.smoothed(got, 4), skin_, 0.002, 2)
    for name in ("body", "floor", "seat"):
        bpy.data.objects.remove(bpy.data.objects[name])
    return got


ROUND, DEEP_ = 1.68, 0.90  # the same blanket with its long edge turned in by a sixth, to be walked about in
PULL, STIFF, SLANT = (float(v) for v in os.environ.get("CLOTH", "14,0.05,0.10").split(","))
RAISED = {"back": ("stand_wrapped", -17), "bent": ("holds", -25), "holds": ("holds", 0), "low": ("palm", -14), "palm": ("palm", 0), "high": ("palm", 25)}  # how its right arm may be, beside hanging: in which pose, and how many degrees further forward


def raised(way):
    """Its right upper arm as it is then, on the joint of its torso."""
    pose, more = RAISED[way]
    return {j: tuple(a + (more if j == "UpperArm" and k == 0 else 0) for k, a in enumerate(POSES[pose][j])) for j in ("UpperArm", "Forearm", "Hand", "Fingers", "Thumb")}


def forward(pose):
    """How far forward an upper arm is, in degrees: what halls/sitter_model.gd reads off the arm to know how the blanket lies on it."""
    way = where(pose, "Torso").to_3x3().inverted() @ where(pose, "UpperArm").to_3x3() @ Vector((0, -1, 0))
    return math.degrees(math.atan2(-way.z, -way.y))


def bend(pose):
    """How far its elbow is bent, in degrees."""
    x, y, z = POSES[pose]["Forearm"]
    return math.degrees((at(0, 0, 0, y, x, z).to_3x3() @ Vector((0, -1, 0))).angle(Vector((0, -1, 0))))


def called(far):
    """The shapes of it by name: for how far forward the arm is, in tenths of a degree; "bent" is only for an arm bent as in "holds"."""
    return [f"{'bent' if w == 'bent' else 'arm'}{a * 10:.0f}" for w, a in zip(RAISED, far[1:])]


def wrapped(obs, fine=0.032):
    """The same blanket when S-1 is up and cold: over both shoulders, its two edges drawn together at the breastbone and shut in its left fist, the
    left one lapped over the right and both tails hanging. The right arm is free: on that side the hem is laid back over the elbow, so that the
    forearm comes out from under it. Only what a hand put somewhere is held; the rest falls. Gives back how it lies with that arm hanging,
    and then for each of RAISED, all on the joint of the torso; and how
    far forward the arm is in each, and where on it, across and down it in metres, it is held."""
    flat = {j: (0, 0, 0) for j in ("Hips", "Torso", "Neck", "Head")} | {"at": (0, 0, 0)}
    POSES["up"] = POSES["stand_wrapped"] | flat
    for w in RAISED:
        POSES[w + "_"] = POSES["up"] | raised(w)
    for a in (-27, 27):
        POSES[f"stride{a}"] = POSES["up"] | {"Thigh": (a, 0, 0), "ThighL": (-a, 0, 0), "Shin": (min(0, a), 0, 0), "ShinL": (min(0, -a), 0, 0)}
    them, stood = bpy.context.scene.collection.objects, []
    free = ("UpperArm", "Forearm", "Hand", "Fingers", "Thumb")

    def copied(ob, m, into):
        o = bpy.data.objects.new("way", ob.data)
        them.link(o)
        o.matrix_world = m
        into.append(o)
    for pose in ("up", "stride-27", "stride27"):
        stand(obs, pose)
        for name, ob in obs.items():
            for o, left in ((ob, False), (bpy.data.objects.get(ob.name + "Copy"), True)):
                if o is None or name in free and (not left or name in ("Hand", "Fingers", "Thumb")) or pose != "up" and name not in ("Thigh", "Shin"):
                    continue
                copied(o, o.matrix_world.copy(), stood)
    # Round over every lip of it that cloth would catch under, as a hand smooths it down there.
    def round_off(spots, base):
        for c, r_ in spots:
            p = Raw("ball")
            p.lathe("sit_core", at(*c), [(r_ * math.sin(k * math.pi / 8), -r_ * math.cos(k * math.pi / 8)) for k in range(9)], 16)
            o = p.done()
            copied(o, shapes.TO_BLENDER @ base @ shapes.TO_BLENDER.inverted(), base_into)
            bpy.data.objects.remove(o)
    base_into, hand = stood, []
    for name in ("Forearm", "Hand", "Fingers", "Thumb"):
        copied(obs[name], shapes.TO_BLENDER @ where("up", name + "L") @ OVER @ shapes.TO_BLENDER.inverted(), hand)
    round_off([((0, -0.005, 0), 0.072), ((-0.006, -0.29, 0), 0.072)], where("up", "UpperArmL"))
    round_off([((s_ * 0.10, 0.345, 0.012), 0.080) for s_ in (-1, 1)], where("up", "Torso"))
    bpy.context.view_layer.update()
    body = drape.filled(drape.solid(stood, "body", faces=12000, fat=0.012))
    hand_ = drape.solid(hand, "hand", voxel=0.006, faces=2500, fat=0.008)
    for o in hand:
        bpy.data.objects.remove(o)
    # The arm that moves: two stiff lengths, each on its own joint.
    arm = {}
    for joint, parts in (("UpperArm", ("UpperArm",)), ("Forearm", ("Forearm", "Hand", "Fingers", "Thumb"))):
        some = []
        base = where("up", joint).inverted()
        for n in parts:
            copied(obs[n], shapes.TO_BLENDER @ base @ where("up", n) @ shapes.TO_BLENDER.inverted(), some)
        base_into = some
        round_off([((0, -0.005, 0), 0.072), ((0.006, -0.29, 0), 0.050)] if joint == "UpperArm" else [((0, 0, 0), 0.050)], Matrix.Identity(4))
        bpy.context.view_layer.update()
        arm[joint] = drape.filled(drape.solid(some, joint + "_solid", faces=2500, fat=0.026 if joint == "UpperArm" else 0.044))
        stood += some
    for o in stood:
        bpy.data.objects.remove(o)
    put = lambda pose, joint: shapes.TO_BLENDER @ where(pose, joint) @ shapes.TO_BLENDER.inverted()
    # When each of them is reached, and when it has come to rest there.
    ORDER, PLACED, STILL = ("up", *(w + "_" for w in RAISED if "QUICK" not in os.environ)), 150, 60
    times, f = {}, PLACED
    for k, pose in enumerate(ORDER):
        f += 0 if k == 0 else 35
        times[pose] = (f, f + STILL)
        f += STILL
    stood_at = {(joint, pose): put(pose, joint).decompose()[:2] for joint in arm for pose in ORDER}

    def eased(f, stops):
        """Between which two of these frames it is, and how far on its way."""
        k = max(0, max((k for k, g in enumerate(stops) if g <= f), default=0))
        if k == len(stops) - 1 or f <= stops[0]:
            return k, k, 0.0
        t = (f - stops[k]) / (stops[k + 1] - stops[k])
        return k, k + 1, t * t * (3 - 2 * t)

    def arm_at(joint, f):
        poses = [p for p in ORDER for _ in (0, 1)]
        i, j, t = eased(f, [g for p in ORDER for g in times[p]])
        (a, p), (b, q) = stood_at[joint, poses[i]], stood_at[joint, poses[j]]
        return Matrix.Translation(a.lerp(b, t)) @ p.slerp(q, t).to_matrix().to_4x4()
    trees = {}
    for pose in ORDER:
        verts, faces = [], []
        for o, m in ((body, body.matrix_world), *((o, put(pose, j)) for j, o in arm.items())):
            faces += [[len(verts) + i for i in p.vertices] for p in o.data.polygons]
            verts += [m @ v.co for v in o.data.vertices]
        trees[pose] = drape.BVHTree.FromPolygons(verts, faces)
    # Its long edge, from the corner in its fist round the back of its neck and down to the fist again, over the other.
    nape = (0.0, 1.424, 0.066)
    right = [(0.066, 1.414, 0.036), (0.064, 1.392, -0.044), (0.012, 1.352, -0.108), (-0.030, 1.280, -0.152), (-0.040, 1.194, -0.172)]
    left = [(-0.066, 1.414, 0.036), (-0.064, 1.392, -0.046), (-0.016, 1.360, -0.120), (-0.036, 1.314, -0.176), (-0.080, 1.254, -0.224), (-0.078, 1.190, -0.284), (-0.036, 1.128, -0.272), (0.016, 1.066, -0.246)]
    n, m = round(DEEP_ / fine) + 1, round(ROUND / fine) + 1
    long = lambda line: along([nape, *line], 9)[1]
    tail = round(0.34 / fine)  # of the right one, below the fist, under the left
    mid = tail + round(long(right) / fine)
    end = mid + round(long(left) / fine)
    fist = end - round(0.16 / fine)

    def drawn(line, count):
        """So many threads of it along this line from its first place on, as far apart as they are woven, however long the line is."""
        q, far = along(line, 400)
        return [q[min(round(k * fine / far * 399), 399)] for k in range(count + 1)] if far > (count + 0.5) * fine else along(line, count + 1)[0]
    both = lambda r, l, o=nape: [*drawn([o, *r], mid - tail)[::-1], *drawn([o, *l], end - mid)[1:]]
    BUNCH, HEM = 3, ((12, 0), (13, 0), (14, 0))  # the fold that stands up behind its neck; and where the short edge lies on its arm
    # And what else of it is in that fist, from where the edge is: a good handful of each side, laid in pleats, so that folds run out from there.
    GRIP = {(k + 1, tail): (0.012 + 0.008 * (k % 4 > 1), -0.006 - 0.004 * k, 0.006 * (k % 2)) for k in range(1, 6)}
    GRIP |= {(k + 1, fist): (-0.008 - 0.008 * (k % 4 > 1), -0.010 - 0.005 * k, -0.004 * (k % 2)) for k in range(1, 9)}
    neckwards = range(mid - 2, mid + 3)
    rows = [[Vector(((mid - i) * fine, 1.50, 0.09 + j * fine)) for i in range(m)] for j in range(n)]

    def held(line, bunch, hem):
        got = {(0, tail + i): q for i, q in enumerate(line)}
        got |= {(BUNCH, i): line[i - tail] + Vector(bunch) + Vector(((mid - i) * 0.012, 0, 0)) for i in neckwards}
        got |= {(j, i): line[i - tail] + Vector(q) for (j, i), q in GRIP.items()}
        return got | {q: Vector(p) for q, p in zip(HEM, hem)}
    lies = [Vector(q) for q in ((0.022, -0.238, -0.064), (0.050, -0.242, -0.056), (0.070, -0.246, -0.032))]  # on its upper arm, and it goes where that goes
    on_arm = lambda pose: [where(pose, "UpperArm") @ q for q in lies]
    out_ = lambda q: [Vector(q) + Vector((0.25, -0.95, 0.15)).normalized() * fine * j + Vector((0, 0, 0.032 * i)) for j, i in HEM]
    # Laid over both shoulders from behind and let hang there; then both ends brought round, and shut.
    wide = [(0.20, 1.50, 0.05), (0.42, 1.45, 0.0), (0.60, 1.30, -0.05), (0.64, 1.05, -0.10)]
    near_r, near_l = [(0.14, 1.47, -0.03), (0.24, 1.39, -0.20), (0.14, 1.26, -0.36)], [(-0.14, 1.47, -0.03), (-0.32, 1.38, -0.22), (-0.30, 1.24, -0.44), (-0.12, 1.10, -0.48)]
    a, b, path = both(wide, [(-x, y, z) for x, y, z in wide], (0, 1.50, 0.07)), both(near_r, near_l, (0, 1.47, 0.07)), both(right, left)
    path = [Vector(q) for q in drape.clear_of(drape.np.array([[tuple(q) for q in path]]), drape.tree(body), 0.006)[0]]
    moves = [(g, held(a, (0, 0.0, fine * BUNCH), out_(a[0]))) for g in (35, 65)] + [(105, held(b, (0, 0.0, 0.08), [Vector(q) + Vector((0.05, 0.03, -0.05)) for q in on_arm("up")]))]
    for pose in ORDER:
        moves += [(g, held(path, (0, 0.004, 0.058), on_arm(pose))) for g in times[pose]]

    def pins(f):
        i, j, t = eased(f, [1, *[g for g, _ in moves]])
        a, b = moves[max(i - 1, 0)][1], moves[max(j - 1, 0)][1]
        if i == 0:
            a = {(r, c): rows[r][c] for r, c in b}
        return {q: Vector(a[q]).lerp(Vector(b[q]), t) for q in b}
    still = Matrix.Identity(4)
    solids = [(drape.tree(body), lambda f: still), *((drape.tree(o), lambda f, j=j: arm_at(j, f)) for j, o in arm.items())]
    got = drape.settle(rows, fine, solids, pins, int(os.environ.get("AT", f)), [int(os.environ.get("AT", times[p][1])) for p in ORDER], pull=PULL, stiff=STIFF, slant=SLANT)
    # A hand holds more than one thread at a time: what lies about each place that is held goes along with it.
    soft = drape.np.zeros((n, m, 1))
    for r, c in (*GRIP, *HEM):
        j, i = drape.np.ogrid[:n, :m]
        soft = drape.np.maximum(soft, drape.np.exp(-((j - r) ** 2 + (i - c) ** 2) / 3.0)[..., None])
    got = [drape.smoothed(g, 2) for g in got]
    got = [g * (1 - soft) + drape.smoothed(g, 9) * soft for g in got]
    got = [drape.clear_of(g, trees[p], 0.005, 3) for g, p in zip(got, ORDER)]
    # The right edge is in that fist; the left one goes over the back of it, whichever side of it was nearer.
    fist_, out = drape.tree(hand_), Vector((-0.45, 0, -0.9)).normalized()
    turned, wrist = shapes.TO_BLENDER.to_3x3() @ out, where("up", "HandL").translation
    for last in (False, False, True):
        for g in got:
            left = g[:, mid + 5:]
            for q in (q for row in left for q in row if (Vector(q) - wrist).length < 0.12):
                spot, _, _, far = fist_.ray_cast(shapes.TO_BLENDER @ (Vector(q) + out * 0.2), -turned, 0.2 + 0.014)
                if spot is not None and far > 0.05:
                    q[:] = shapes.TO_BLENDER.inverted() @ spot + out * 0.015
            if last:
                continue
            near = drape.np.exp(-(drape.np.linalg.norm(left - drape.np.array(wrist), axis=2) / 0.10) ** 2)[..., None]
            g[:, mid + 5:] = left * (1 - near) + drape.smoothed(left, 2) * near
    for o in (body, hand_, *arm.values()):
        bpy.data.objects.remove(o)
    far = [forward(p) for p in ORDER]
    for p in [p for p in POSES if p == "up" or p[-1] == "_" or p.startswith("stride")]:
        del POSES[p]
    hang = drape.np.array(where("stand", "Torso").translation)
    return [g - hang for g in got], far, [(i * fine, j * fine) for j, i in ((0, tail), (0, fist), (HEM[1]))]


def handful(p):
    """What of it is in the fist: both edges, taken up in pleats. It goes in under the thumb and out below the little finger, and stands up out of
    the fist by a few fingers' breadth, the way cloth does that is held tight. On the joint of the torso, as the rest."""
    hand_, hang, w = where("stand_wrapped", "HandL") @ OVER, where("stand_wrapped", "Torso").inverted(), 30
    # Along the hollow of the hand, from below: how far along, how fat, how deep its pleats; then the way it falls over at the top, and back in.
    line = [(0.066, 0.026, 0.26), (0.030, 0.021, 0.16), (-0.030, 0.021, 0.16), (-0.050, 0.023, 0.20), (-0.060, 0.027, 0.24), (-0.070, 0.032, 0.28), (-0.077, 0.033, 0.28)]
    inside = [(-0.076, 0.026, 0.30), (-0.066, 0.018, 0.26), (-0.056, 0.009, 0.16)]
    rows, long, was = [], 0.0, None
    for z, r, deep in line + inside:
        up = max(0.0, -z - 0.045)
        c = Vector((-0.034 + up * 0.55, -0.055 - up * 0.10, z))
        ring_ = []
        for k in range(w):
            a = k * math.tau / w
            wave = math.sin(a * 7 + z * 11) * 0.50 + math.sin(a * 4 + 1.3 - z * 14) * 0.34 + math.sin(a + 0.5) * 0.16
            q = r * (1 + deep * wave)
            ring_.append(hang @ (hand_ @ (c + Vector((q * math.cos(a) * 0.92, q * math.sin(a), 0.010 * math.sin(a * 2 + 0.6) * min(1, up / 0.05))))))
        middle = hang @ (hand_ @ c)
        long += (middle - was).length if was else 0.0
        was = middle
        rows.append((ring_, long, middle))
    vs = [[p.bm.verts.new(q) for q in ring_] for ring_, _, _ in rows]
    slot, turned = p._slot("wool_oat_held"), len(line)
    for j in range(len(rows) - 1):
        for k in range(w):
            n = (k + 1) % w
            f = p.bm.faces.new((vs[j][k], vs[j][n], vs[j + 1][n], vs[j + 1][k]))
            f.material_index, f.smooth = slot, True
            f.normal_update()
            c = f.calc_center_median()
            out = (c - (rows[j][2] + rows[j + 1][2]) / 2) * (1 if j < turned - 1 else -1) if j != turned - 1 else rows[turned - 1][2] - rows[0][2]
            p.inward.append((f, c + out))
            p.lay(f, [(i * 0.0075, rows[y][1]) for i, y in ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))])


def standing(ways, held, mended):
    """That one as it is seen, with the shapes it goes over into; and as it lies with the arm hanging, with every crease in it, for bake.py."""
    out = []
    for name in ("S1_BlanketStanding", "S1_BlanketStandingHigh"):
        p, fine = Own(name), name.endswith("High")
        for k in range(0 if fine else len(ways) - 1):  # before there is anything in it: a new layer moves all that is
            drape.moved(p, k)
        got, *others = [drape.gathered(drape.creased(drape.finer(ways[0], 3), ROUND, DEEP_, 5, 0.0045), ROUND, DEEP_, held, 0.008)] if fine else ways
        stripes = ((DEEP_ - 0.24, DEEP_ - 0.19, "wool_dark_worn"), (DEEP_ - 0.16, DEEP_ - 0.135, "wool_dark_worn"))
        how = {"hem": None if fine else "wool_dark_worn", "folded": True, "ways": others}
        top, _, _ = drape.sheet(p, got, ROUND, DEEP_, "wool_oat_worn", 1, False, 0.0065, stripes, **how)
        under, _, _ = drape.sheet(p, got, ROUND, DEEP_, "wool_oat_worn", 1, True, -0.0035, stripes, **how)
        drape.bound(p, top, under, "wool_dark_worn", "wool_oat_worn")
        handful(p)
        if not fine:
            drape.patch(p, got, 1, ROUND, DEEP_, *drape.nearest(got, mended, ROUND, DEEP_), 0.115, 0.086, "darn", 0.0105, 14, ways=others)
            wrist = where("stand_wrapped", "Torso").inverted() @ where("stand_wrapped", "HandL").translation
            for spot, turn in ((wrist + Vector((-0.07, -0.03, -0.05)), 25), (Vector((0.10, 0.27, -0.13)), -50)):  # the grease of its own hands, and of others'
                drape.patch(p, got, 1, ROUND, DEEP_, *drape.nearest(got, spot, ROUND, DEEP_), 0.19, 0.17, "held", 0.0118, turn, ways=others)
            drape.stitched(p, got, "hem_stitch", 6, 0.0088, others)
        out.append(p.done())
    return out


def lie(ob, pose, far):
    """Let it lie as it does with the arm where this pose has it, as halls/sitter_model.gd does."""
    keys, a = ob.data.shape_keys.key_blocks[1:], forward(pose)
    if not keys:
        return
    said = [(float(k.name[4 if k.name[:4] == "bent" else 3:]) / 10, k.name[:4] == "bent", k) for k in keys]
    share = min(max((bend(pose) - bend("stand_wrapped")) / (bend("holds") - bend("stand_wrapped")), 0), 1)
    for k in keys:
        k.value = 0
    for row, on in (([(far[0], None), *((q, k) for q, b, k in said if not b)], 1 - share), ([(q, k) for q, b, k in said if b or q > forward("holds") - 1], share)):
        row.sort(key=lambda w: w[0])
        x = min(max(a, row[0][0]), row[-1][0])
        i = next(i for i in range(len(row) - 1) if x <= row[i + 1][0])
        t = (x - row[i][0]) / (row[i + 1][0] - row[i][0])
        for (_, k), much in ((row[i], 1 - t), (row[i + 1], t)):
            if k:
                k.value += much * on


def blanket(name, got, mended):
    """As it is seen, and the same with every crease in it, for bake.py to take them from."""
    out = []
    for name_, rows, step in ((name, got, 2), (name + "High", drape.creased(drape.finer(got, 3), WIDE, HIGH, 5), 1)):
        p = Own(name_)
        hem = {"hem": "wool_dark" if step == 2 else None, "fine": 9}
        stripes = ((HIGH - 0.24, HIGH - 0.19, "wool_dark"), (HIGH - 0.16, HIGH - 0.145, "wool_dark"))
        top, _, _ = drape.sheet(p, rows, WIDE, HIGH, "wool_oat", step, False, 0.0045, stripes, **hem)
        under, _, _ = drape.sheet(p, rows, WIDE, HIGH, "wool_oat", step, True, -0.0025, stripes, **hem)
        drape.bound(p, top, under, "wool_dark")
        if step == 2:
            drape.patch(p, rows, step, WIDE, HIGH, *drape.nearest(rows, mended, WIDE, HIGH), 0.115, 0.086, "darn", 0.0062, 14, fine=9)
        out.append(p.done())
    return out


DARN, DARN_UP = (0.30, 0.84, -0.20), (0.19, 0.30, 0.19)  # near which place the mended one is: sitting, from the deck; and standing, from the joint of the torso


def draw():
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/sitter.json").read_text()).items()})
    obs = {}
    for name, make in BODY.items():
        ob = make().done()
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
        obs[name] = ob
    fit.settle_marks([obs["Torso"]])
    return obs


def main(out):
    obs = draw()
    if "look" in sys.argv:  # in one of its poses, for a quick picture
        how = sys.argv[sys.argv.index("look") + 1]
        if how == "sit":
            _, high = blanket("S1_Blanket", thrown(obs), DARN)
            high.hide_render = True
        else:
            ways, far, held = wrapped(obs)
            cape, high = standing(ways, held, DARN_UP)
            high.hide_render = True
            drape.ways_of(cape, called(far))
            lie(cape, how, far)
            cape.matrix_world = shapes.TO_BLENDER @ where(how, "Torso") @ shapes.TO_BLENDER.inverted()
        stand(obs, how)
    else:
        (low, high), (ways, far, held) = blanket("S1_Blanket", thrown(obs), DARN), wrapped(obs)
        cape, cape_high = standing(ways, held, DARN_UP)
        every = [*obs.values(), low, cape]
        for ob in every:
            only_seen([ob], round_about(ob), keep=("mark",), backs=False)
        size = PAGES["sitter"][0]
        wide = lay_out(every, size)
        drape.ways_of(cape, called(far))
        for ob in every:
            ob["page"], ob["dots"], ob["across"] = "sitter", size, wide
            print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
        # It gathers dust standing, both arms on; and its blanket by itself, for it may be taken off.
        stand(obs, "stand")
        for k, lot in enumerate(((low, high), (cape, cape_high)), 1):
            for ob in lot:
                ob.matrix_world = Matrix.Translation((5 * k, 0, 0)) @ ob.matrix_world
    s = bpy.context.scene
    s["lane"], s["lit"], s["dark"] = [0.0, 100.0], "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
