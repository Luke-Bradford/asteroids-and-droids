"""The Sitter, S-1: it sat beside people while they woke. A piece to every moving part, each round its own joint, standing and facing -z.

blender --background --factory-startup --python tools/blender/sitter.py -- <work.blend>
and once bake.py has written its marks:  ... --python tools/blender/sitter.py -- <work.blend> aired <sitter_marks.png>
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
    x, y, z = (a + b for a, b in zip((x, y, z), POSES[pose].get("moves", {}).get(joint, (0, 0, 0))))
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
    skin(p, "sit_core", rings, loop=True)
    for x, r, mat in ((-0.036, 0.0165, "sit_eye"), (0.030, 0.0080, "sit_eye"), (0.058, 0.0060, "sit_lamp")):
        e = f @ at(x, 0, 0.0065, 0, FACE)
        p.lathe("sit_core", e, [(r + 0.0040, 0), (r + 0.0040, 0.0040), (r + 0.0015, 0.0060), (r, 0.0035)], 20)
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


def bone(p, w, long, r, cover, last=False, feels=False):
    """One length of a finger, `long` from its own pin to the next, down -y of `w` with its back to +x, about a pin along z. A dark bar; a hard scale
    along the back of it; two ears, and between them the drum of the next; and a rubber pad where it touches whoever it holds."""
    d, end = w @ DOWN, long + (r * 0.10 if last else -r * 0.62)
    limb(p, "sit_core", d, [(r * 0.50, r * 1.50, r * 1.46, 3.0, r * 0.05), (end - r * 0.25, r * 1.30, r * 1.36, 3.0, r * 0.05)], 0.0012, 10, 1)
    # The scale: an arch with its lips turned down, drawn in at both ends.
    rows, wide = [], 7
    for z, fat, pull in ((r * 0.62, 0.90, 0.16), (r * 0.80, 1.0, 0.0), (long * 0.5, 0.95, 0.0), (end - r * 0.30, 0.93, 0.0), (end, 0.72 if last else 0.84, 0.20)):
        arch = [math.radians(-72 + 144 * k / wide) for k in range(wide + 1)]
        rows.append([d @ Vector((r * (0.18 + (0.98 - pull) * math.cos(a) ** 0.8), r * fat * math.sin(a) / 0.951, z)) for a in arch])
        rows[-1] += [d @ Vector((r * 0.30, r * fat * s * 0.80, z)) for s in (1, -1)]
    skin(p, cover, rows)
    if not last:
        for s in (-1, 1):
            p.lathe("sit_bare", w @ at(0, -long, s * r * 0.80, 0, FACE), [(0, -r * 0.17), (r * 0.76, -r * 0.15), (r * 0.80, 0), (r * 0.76, r * 0.15), (r * 0.36, r * 0.17), (r * 0.30, r * 0.05), (0, r * 0.05)] if s > 0 else
                    [(0, -r * 0.05), (r * 0.30, -r * 0.05), (r * 0.36, -r * 0.17), (r * 0.76, -r * 0.15), (r * 0.80, 0), (r * 0.76, r * 0.15), (0, r * 0.17)], 9)
        p.lathe("sit_core", w @ at(0, -long, 0, 0, FACE), [(r * 0.70, -r * 0.66), (r * 0.78, -r * 0.5), (r * 0.70, 0), (r * 0.78, r * 0.5), (r * 0.70, r * 0.66)], 9)
    # The pad is fullest where it presses, and the last one goes round the end of the finger.
    a, b = r * 0.50, long + (r * 0.55 if last else -r * 0.50)
    pads = [(a, r * 0.74, r * 1.36, 2.3, -r * 0.62), (a + (b - a) * 0.22, r * 1.06, r * 1.66, 2.3, -r * 0.74), (a + (b - a) * 0.62, r * 1.12, r * 1.70, 2.3, -r * 0.76)]
    pads += [(b - r * 0.42, r * 1.16, r * 1.54, 2.2, -r * 0.44), (b - r * 0.10, r * 0.74, r * 1.02, 2.0, -r * 0.26), (b, r * 0.30, r * 0.44, 2.0, -r * 0.22)] if last else [(b, r * 0.74, r * 1.40, 2.3, -r * 0.62)]
    skin(p, "sit_palm", [[d @ _spot((*s, 0.0), k * 30) for k in range(12)] for s in pads])
    if feels:  # what it felt a pulse with, let into the rubber
        p.lathe("copper", w @ at(-r * 1.27, -long * 0.56, 0, 0, 0, 90), [(r * 0.46, -r * 0.10), (r * 0.44, r * 0.05), (r * 0.32, r * 0.01), (0, r * 0.03)], 10)


def hand():
    """What a wrist lies in is rubber, warm once; what does the holding is metal. The paint on the back of it stops half way: from there on
    other people's hands lay over this one, and took it off."""
    p = Own("S1_Hand")
    limb(p, "sit_palm", DOWN, [(-0.004, 0.030, 0.048, 2.4), (0.018, 0.033, 0.066, 2.6), (0.050, 0.031, 0.082, 2.9), (0.078, 0.025, 0.082, 2.9), (0.088, 0.018, 0.078, 2.6)], 0.006, 20, 2)
    # Its pads: the heel, the ball of the thumb, and one under each finger.
    pads = [(-0.028, 0.020, 0.023, 0.019, 0.011), (-0.036, -0.022, 0.026, 0.018, 0.013), *((-0.073 - low, z, 0.0120, 0.0094, 0.0050) for z, _, low, _, _ in KNUCKLES)]
    # Where a wrist lay, a hundred years of them, the rubber is through, and what it was cast on shines: how far that goes on each, as an angle from the top.
    through = (0.95, 0.80, 0.86, 0.92, 0.62, 0.0)
    for k_, ((y, z, a, b, c), gone) in enumerate(zip(pads, through)):
        n = 22 if a > 0.02 else 12
        spot_ = lambda t, u, deep=0.0: Vector((-0.0105 - (c - deep) * math.cos(t), y + a * math.sin(t) * math.cos(u), z + b * math.sin(t) * math.sin(u)))
        turns = [k * math.tau / n for k in range(n)]
        edge = lambda u: gone * (1 + 0.16 * math.sin(2 * u + k_) + 0.10 * math.sin(5 * u + 2.1 * k_))  # no rounder than wear is
        if not gone:
            skin(p, "sit_palm", [[spot_(t, u) for u in turns] for t in (1.5, 1.05, 0.62, 0.26)])
            continue
        skin(p, "sit_palm", [[spot_(1.5, u) for u in turns], [spot_(max(1.22, edge(u) + 0.24), u) for u in turns], [spot_(edge(u) + 0.17, u) for u in turns]], ends=False)
        skin(p, "sit_thin", [[spot_(edge(u) + 0.17, u) for u in turns], [spot_(edge(u) + 0.07, u, 0.0003) for u in turns], [spot_(edge(u), u, 0.0008) for u in turns]], ends=False)  # nearly through
        skin(p, "sit_held", [[spot_(edge(u) * f, u, 0.0008) for u in turns] for f in (1.0, 0.62, 0.22)])
    plate = [(0.008, 0.040, 0.060, 2.8), (0.030, 0.043, 0.080, 3.0), (0.049, 0.041, 0.086, 3.0)]
    pressed(p, "sit_shell_held", DOWN, plate, -56, 56, 0.0045, 12, 1)
    screws(p, DOWN, plate, [(-34, 0.022), (34, 0.022)], 0.0028)
    # Out from under it a bar to every finger, fat at its far end, with the fork its first pin goes through.
    for (z, r, low, _, fan), up in zip(KNUCKLES, ARC):
        a, b = Vector((0.0125, -0.040, z * 0.80)), Vector((0.0085 + up, -0.088 - low, z))
        w = aim(a, b)
        long = (b - a).length / 2
        limb(p, "sit_bare", w @ at(0, 0, 0, 0, -90), [(-long, 0.0070, r * 0.86, 2.6), (long * 0.10, 0.0074, r * 0.90, 2.6), (long * 0.72, 0.0100, r * 1.62, 2.8), (long * 0.94, 0.0090, r * 1.70, 2.8)], 0.0014, 10, 1)
    ring(p, "steel", DOWN, 0.0205, 0.004, 0.006, 0.0035)
    return p


# Of each finger: where across the hand, how fat, how far down it starts, how long, and how far it leans out from the others, open.
KNUCKLES = ((-0.0315, 0.0097, 0.001, 0.95, 6), (-0.0098, 0.0104, 0.008, 1.07, 1.5), (0.0117, 0.0092, 0.004, 0.98, -3), (0.0303, 0.0073, -0.009, 0.76, -9))
# And how far each first joint stands out of the back of the hand: they lie on an arc, the second highest.
ARC = (0.0, 0.0022, 0.0004, -0.0042)
# How far each leans once they are shut: all of them towards the root of the thumb, the least the most.
SHUT = (-2.5, 1.0, 4.0, 7.5)
LENGTHS = (0.045, 0.029, 0.023)
# How they close: for how far the first joints have turned, in degrees, how far the second and the third have. The first line is how they are
# drawn; the others are shapes of them, "curl20" and so on, and halls/sitter_model.gd mixes them by how far "Fingers" is turned.
CLOSES = ((-7, 5, 4), (20, 27, 17), (45, 50, 32), (75, 72, 46), (106, 96, 62))
CURLS = [f"curl{q[0]}" for q in CLOSES[1:]]


def pinned(finger, k):
    """The frames of a finger's three lengths when all of them are closed as far as the `k`th line of CLOSES says: the outer ones a little further."""
    z, _, low, long, fan = KNUCKLES[finger]
    first, second, third = CLOSES[k]
    more = (-0.16, 0.0, 0.06, 0.18)[finger]  # no two of them close alike
    shut = min(1, max(0, first) / 80)
    on = at(ARC[finger], -low, z, 0, fan * (1 - shut) + SHUT[finger] * shut, -max(0, first) * more * 0.6)
    out = [on]
    for bone_, turn in zip(LENGTHS, (second, third)):
        on = on @ at(0, -bone_ * long, 0, 0, 0, -turn * (1 + more))
        out.append(on)
    return out


def fingers():
    """Four, each on its own pins. Three of them have a button to feel a pulse with; the least has not."""
    p = Own("S1_Fingers")
    for k in range(len(CURLS)):  # before there is anything in it: a new layer moves all that is
        drape.moved(p, k)
    for finger, (_, r, _, long, _) in enumerate(KNUCKLES):
        rest, then = pinned(finger, 0), [pinned(finger, k) for k in range(1, len(CLOSES))]
        for n, w in enumerate(rest):
            old = set(p.bm.verts)
            fat = r * (1.0, 0.93, 0.85)[n]
            if n == 0:
                p.lathe("sit_bare", w @ at(0, 0, 0, 0, FACE), [(0, -r * 0.90), (r * 0.74, -r * 0.88), (r * 1.06, -r * 0.50), (r * 1.14, 0), (r * 1.06, r * 0.50), (r * 0.74, r * 0.88), (0, r * 0.90)], 12)
            bone(p, w, LENGTHS[n] * long, fat, ("sit_shell" if finger == 2 else "sit_shell_held") if n == 0 else "sit_bare", n == 2, n == 2 and finger < 3)
            back = w.inverted()
            for v in p.bm.verts:
                if v not in old:
                    for k, lot in enumerate(then):
                        v[drape.moved(p, k)] = lot[n] @ (back @ v.co) - v.co
    return p


def turned(pose, left=False):
    """How far the first joints of a hand are closed in this pose, in degrees."""
    return POSES[pose].get("FingersL" if left else "Fingers", (0, 0, 0))[2] * (1 if left else -1)


def closed(ob, much):
    """The fingers' mesh with their first joints turned so many degrees, as the game would mix it."""
    me, stops = ob.data.copy(), [q[0] for q in CLOSES]
    x = min(max(much, stops[0]), stops[-1])
    i = next(i for i in range(len(stops) - 1) if x <= stops[i + 1])
    t = (x - stops[i]) / (stops[i + 1] - stops[i])
    for k, share in ((i - 1, 1 - t), (i, t)):
        if k >= 0:
            for v, a in zip(me.vertices, ob.data.attributes[f"to{k}"].data):
                v.co += shapes.TO_BLENDER.to_3x3() @ a.vector * share
    return me


def thumb():
    """Two lengths on a short thick root, turned to meet the others."""
    p = Own("S1_Thumb")
    down, faces = Vector((-0.30, -0.66, -0.69)).normalized(), Vector((-0.80, 0.0, 0.60))
    back = -(faces - down * faces.dot(down)).normalized()
    w = Matrix((back, -down, back.cross(-down))).transposed().to_4x4()
    p.lathe("sit_bare", w @ at(0, 0, 0, 0, FACE), [(0, -0.0125), (0.0085, -0.0122), (0.0122, -0.007), (0.0130, 0), (0.0122, 0.007), (0.0085, 0.0122), (0, 0.0125)], 12)
    bone(p, w, 0.046, 0.0108, "sit_shell_held")
    bone(p, w @ at(0, -0.046, 0, 0, 0, -30), 0.038, 0.0101, "sit_bare", True)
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
    drum(p, at(0, 0, 0, 0, 0, 90), 0.048, 0.092, "sit_bare")
    # It has gone down on its knees beside a great many beds: the pad is worn through, and what one sees is the cup that was under it.
    pad(p, DOWN, [(-0.040, 0.066, 0.100, 2.4), (0.0, 0.086, 0.116, 2.5), (0.048, 0.076, 0.104, 2.5)], 222, 318, 0.009, around=10, along=3)
    rows = ((-0.027, 0.072, 0.108, 0.008), (-0.018, 0.079, 0.112, 0.0125), (0.0, 0.086, 0.117, 0.0135), (0.024, 0.082, 0.112, 0.0125), (0.034, 0.080, 0.109, 0.008))
    skin(p, "sit_bare", [[DOWN @ _spot((z, w, d, 2.5, 0, 0), 236 + 8.5 * k, 0.002 - out * math.sin(math.pi * (0.12 + 0.095 * k)) ** 0.4) for k in range(9)] + [DOWN @ _spot((z, w, d, 2.5, 0, 0), a, 0.004) for a in (300, 240)] for z, w, d, out in rows])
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
    """Set every piece where it is in this pose, and its left where there is one; and fingers closed as they are in it, in the place of those drawn."""
    put, far = shapes.TO_BLENDER, []
    for name in BODY:
        ob = obs[name]
        ob.matrix_world = put @ where(pose, name) @ put.inverted()
        if name == "Fingers":
            curl = {left: closed(ob, turned(pose, left)) for left in (False, True)}
            o = bpy.data.objects.get("S1_FingersNow") or bpy.data.objects.new("S1_FingersNow", curl[False])
            if o.name not in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.link(o)
            o.data, o.matrix_world, ob.hide_render = curl[False], ob.matrix_world, True
            far.append(o)
        if name + "L" in JOINTS:
            o = bpy.data.objects.get(ob.name + "Copy") or bpy.data.objects.new(ob.name + "Copy", ob.data)
            if o.name not in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.link(o)
            o.data = curl[True] if name == "Fingers" else ob.data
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


def clothed(obs):
    """Its blanket as it fell round it, and as it lies when it stands: `thrown` and `wrapped`, once. Cloth falls the same way every time over the same
    droid, but a lens three millimetres smaller is another droid to it: it lands elsewhere, and not every fall is a good one (tests/ward_blanket.gd says
    which). So a good one is kept beside this file. After a change that the blanket ought to feel, take that file away and look at what comes."""
    np, kept = drape.np, Path(os.environ.get("CLOTH_KEPT") or Path(__file__).with_name("sitter_cloth.npz"))
    if not kept.exists():
        ways, far, held = wrapped(obs)
        np.savez_compressed(kept, fell=np.float32(thrown(obs)), ways=np.float32(ways), far=far, held=held)
    with np.load(kept) as had:
        return np.float64(had["fell"]), [np.float64(w) for w in had["ways"]], [float(a) for a in had["far"]], [tuple(float(a) for a in q) for q in had["held"]]


def thrown(obs, pose="sit", fine=0.024, frames=160):
    """Put round it from behind by somebody who had not much time: over the back of the neck, down over the left arm it was holding out, down its
    right side, across the lap and in under the far thigh. That one edge is all that was placed by hand; the rest fell. Its chest is bare."""
    lefts = stand(obs, pose)
    body = drape.solid([*(ob for name, ob in obs.items() if name != "Fingers"), *lefts, seat()], "body", fat=0.013)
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
RAISED = {"back": ("stand_wrapped", -17), "loose": ("stand_wrapped", 13), "bent": ("holds", -25), "holds": ("holds", 0), "low": ("palm", -14), "palm": ("palm", 0), "high": ("palm", 25)}  # how its right arm may be, beside hanging: in which pose, and how many degrees further forward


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
    """The shapes of it by name: for how far forward the arm is, in tenths of a degree; "bent" is only for an arm bent as in "holds", "loose" for one as straight as in "stand_wrapped"; and "step" for
    how far its legs are apart, the right one before the left. "sits" is how the loose one lies: it has that one's place when S-1 gets up, and nobody
    sees which it is; and "sits66" is so many hundredths of the way back there from how it is worn."""
    return SATS if len(far) < 2 else [f"step{a * 10:.0f}" for a in STEPS] + [f"{w if w in ('bent', 'loose') else 'arm'}{a * 10:.0f}" for w, a in zip(RAISED, far[1:])] + SATS


DRAWN = (66, 33)  # how it lies on the way from how it lay as S-1 sat to how it is worn, in hundredths of that way: see `drawn_in`
SATS = [*(f"sits{s}" for s in DRAWN), "sits"]
CUFFS = 7  # how many folds there are in it round the wrist that comes out of it
FINER = 2  # into how many each thread that falls is cut to be drawn
STEPS = (-24, 24)  # degrees a leg is off straight below, either way, where the blanket was laid for it
LIFTED = ("bent_", "holds_", "low_", "palm_", "high_")  # those in which its arm holds the blanket up
FLAP = (9, 9)  # what hangs down from that arm: so many threads across, and from which down
TIMES = 6
GRASP = (-0.030, -0.066)  # the hollow of a shut hand, on the hand's own joint: x and y, the bunch in it running along z


def wrapped(obs, fine=0.026):
    """The same blanket when S-1 is up and cold: high about its neck, sloping off both shoulders, its two edges drawn together before the breastbone
    and shut in its left fist, and both tails hanging from there. The right arm is free: on that side the hem is laid back over the elbow, so that the
    forearm comes out from under it. Only what a hand put somewhere is held; the rest falls. Gives back how it lies with that arm hanging, then for
    each of STEPS and each of RAISED, all on the joint of the torso; and how far forward the arm is in each, and where on it, across and down it in
    metres, it is held."""
    fine = float(os.environ.get("FINE", fine))
    POSES["up"] = POSES["stand_wrapped"] | {"Hips": (0, 0, 0), "at": (0, 0, 0)}
    for w in RAISED:
        POSES[w + "_"] = POSES["up"] | raised(w)
    for a in STEPS:
        POSES[f"step{a}"] = POSES["up"] | {"Thigh": (a, 0, 0), "ThighL": (-a, 0, 0)}
    them, stood = bpy.context.scene.collection.objects, []
    free = ("UpperArm", "Forearm", "Hand", "Fingers", "Thumb")
    put = lambda pose, joint, over=Matrix.Identity(4): shapes.TO_BLENDER @ where(pose, joint) @ over @ shapes.TO_BLENDER.inverted()
    here = {left: closed(obs["Fingers"], turned("up", left)) for left in (False, True)}

    def copied(name, m, into, left=False):
        o = bpy.data.objects.new("way", here[left] if name == "Fingers" else obs[name].data)
        them.link(o)
        o.matrix_world = m
        into.append(o)

    # What it hangs over is not all metal: round every lip that cloth would catch under, as a hand smooths it down there.
    def round_off(spots, base, into):
        for c, r_ in spots:
            p = Raw("ball")
            p.lathe("sit_core", at(*c), [(r_ * math.sin(k * math.pi / 8), -r_ * math.cos(k * math.pi / 8)) for k in range(9)], 16)
            o = p.done()
            o.matrix_world = shapes.TO_BLENDER @ base @ shapes.TO_BLENDER.inverted()
            into.append(o)
    for name in obs:
        if name not in free and name not in ("Thigh", "Shin", "Foot"):
            copied(name, put("up", name), stood)
        if name in ("UpperArm", "Forearm"):
            copied(name, put("up", name + "L", OVER), stood)
    hand = []
    for name in ("Hand", "Fingers", "Thumb"):
        copied(name, put("up", name + "L", OVER), hand, True)
    round_off([((0, -0.005, 0), 0.066), ((-0.006, -0.29, 0), 0.070)], where("up", "UpperArmL"), stood)
    # It has drawn its shoulders in: from the side of its neck one slope goes down over each, and its back is round.
    slope = [((s_ * x, y, z), r_) for s_ in (-1, 1) for x, y, z, r_ in ((0.045, 0.442, 0.014, 0.060), (0.085, 0.412, 0.004, 0.068), (0.125, 0.380, -0.012, 0.072), (0.160, 0.352, -0.028, 0.072))]
    round_off([*slope, ((0, 0.340, 0.066), 0.100), ((0, 0.235, 0.066), 0.105), ((-0.06, 0.290, 0.050), 0.105), ((0.06, 0.290, 0.050), 0.105)], where("up", "Torso"), stood)
    bpy.context.view_layer.update()
    body = drape.filled(drape.solid(stood, "body", faces=12000, fat=0.012))
    hand_ = drape.filled(drape.solid(hand, "hand", voxel=0.006, faces=2500, fat=0.004))
    stood += hand
    # And what moves: the arm in two stiff lengths, and either leg in one, each on its own joint.
    limbs = {}
    for joint, parts in (("UpperArm", ("UpperArm",)), ("Forearm", ("Forearm", "Hand", "Fingers", "Thumb")), ("Thigh", ("Thigh", "Shin", "Foot")), ("ThighL", ("Thigh", "Shin", "Foot"))):
        some, base, left = [], where("up", joint).inverted(), joint[-1] == "L"
        for n in parts:
            copied(n, shapes.TO_BLENDER @ base @ where("up", n + "L" * left) @ (OVER if left else Matrix.Identity(4)) @ shapes.TO_BLENDER.inverted(), some)
        round_off({"UpperArm": [((0, -0.005, 0), 0.066), ((0.006, -0.29, 0), 0.050)], "Forearm": [((0, 0, 0), 0.050)]}.get(joint, []), Matrix.Identity(4), some)
        bpy.context.view_layer.update()
        limbs[joint] = drape.filled(drape.solid(some, joint + "_solid", faces=2500, fat={"UpperArm": 0.022, "Forearm": 0.040}.get(joint, 0.014)))
        stood += some
    for o in stood:
        bpy.data.objects.remove(o)
    # When each of them is reached, and when it has come to rest there.
    # Before that arm goes right up it hangs once more: cloth that is lying over a hand held out gets caught in the elbow on its way.
    ORDER, PLACED, STILL = ("up", *(p for p in (*(f"step{a}" for a in STEPS), *(p for w in RAISED for p in (("again", "low_") if w == "low" else (w + "_",)))) if "QUICK" not in os.environ)), 170, 50
    POSES["again"] = POSES["up"]
    times, f = {}, PLACED
    for k, pose in enumerate(ORDER):
        f += 0 if k == 0 else 70 if pose in ("again", "low_") else 35
        times[pose] = (f, f + STILL + (30 if k == 0 else 0))
        f = times[pose][1]
    stood_at = {(joint, pose): put(pose, joint).decompose()[:2] for joint in limbs for pose in ORDER}

    def eased(f, stops):
        """Between which two of these frames it is, and how far on its way."""
        k = max(0, max((k for k, g in enumerate(stops) if g <= f), default=0))
        if k == len(stops) - 1 or f <= stops[0]:
            return k, k, 0.0
        t = (f - stops[k]) / (stops[k + 1] - stops[k])
        return k, k + 1, t * t * (3 - 2 * t)

    def limb_at(joint, f):
        poses = [p for p in ORDER for _ in (0, 1)]
        i, j, t = eased(f, [g for p in ORDER for g in times[p]])
        (a, p), (b, q) = stood_at[joint, poses[i]], stood_at[joint, poses[j]]
        return Matrix.Translation(a.lerp(b, t)) @ p.slerp(q, t).to_matrix().to_4x4()
    trees = {}
    for pose in ORDER:
        verts, faces = [], []
        for o, m in ((body, body.matrix_world), (hand_, hand_.matrix_world), *((o, put(pose, j)) for j, o in limbs.items())):
            faces += [[len(verts) + i for i in p.vertices] for p in o.data.polygons]
            verts += [m @ v.co for v in o.data.vertices]
        trees[pose] = drape.BVHTree.FromPolygons(verts, faces)
    # Its long edge, from the back of its neck down either side to the fist, through that and on; the neck's part of it is on the joint of the torso.
    torso, palm = where("up", "Torso"), where("up", "HandL") @ OVER
    grasp = lambda z, x=0.0, y=0.0: palm @ Vector((GRASP[0] + x, GRASP[1] + y, z))
    nape = torso @ Vector((0.0, 0.488, 0.078))
    sides = {s_: [torso @ Vector((s_ * x, y, z)) for x, y, z in ((0.074, 0.482, 0.046), (0.094, 0.450, -0.034), (0.062, 0.372, -0.120))] for s_ in (1, -1)}
    into = lambda y: [grasp(z, 0.0, y) for z in (-0.062, -0.030, 0.0, 0.030, 0.060)]
    hangs = grasp(0.060) - Vector((0, 0.10, -0.012))
    right, left = [*sides[1], *into(0.007)], [*sides[-1], *into(-0.007), hangs, hangs - Vector((0.004, 0.09, 0))]
    n, m = round(DEEP_ / fine) + 1, round(ROUND / fine) + 1
    long = lambda line: along([nape, *line], 9)[1]
    tail = round(float(os.environ.get("TAIL", 0.40)) / fine)  # of the right one, below the fist, under the left
    down = round(0.060 / fine)  # from the middle of the fist to where it comes out below
    mid = tail - down + round(long(right) / fine)
    end = mid + round(long(left) / fine)
    fist = end - down - round((long(left) - long(left[:-2])) / fine)
    tail -= down  # where what is held of it begins, below

    def drawn(line, count):
        """So many threads of it along this line from its first place on, as far apart as they are woven, however long the line is."""
        q, far = along(line, 400)
        return [q[min(round(k * fine / far * 399), 399)] for k in range(count + 1)] if far > (count + 0.5) * fine else along(line, count + 1)[0]
    both = lambda r, l, o=nape: [*drawn([o, *r], mid - tail)[::-1], *drawn([o, *l], end - mid)[1:]]
    # What else of it is in that fist, from where the edge is: a good handful of either side, laid in pleats, so that folds run out from there.
    GRIP = {}
    for c, away, out_, many in ((tail + down, 1, 0.004, 7), (fist, -1, -0.004, 9)):
        for up in range(-down, down + 1):  # threads along the hand, the upper ones towards the neck
            for k in range(1, many - abs(up) * 2):
                GRIP[k, c + up * away] = grasp(-up * fine, out_ + 0.007 * (1 if k % 2 else -1), 0.018 * away - away * 0.030 * k / many)
    BUNCH = 3  # the fold that stands up behind its neck; and where the short edge lies on its arm
    HEM = tuple((round(far / fine), 0) for far in (0.440, 0.470, 0.500))
    neckwards = range(mid - 3, mid + 4)
    rows = [[Vector(((mid - i) * fine, 1.50, 0.12 + j * fine)) for i in range(m)] for j in range(n)]

    def held(line, bunch, hem, grip):
        got = {(0, tail + i): q for i, q in enumerate(line)}
        got |= {(BUNCH, i): line[i - tail] + Vector(bunch) + Vector(((mid - i) * 0.008, 0, 0)) for i in neckwards}
        # Before it is in the hand it hangs behind the edge it goes with, a little apart.
        got |= {(j, i): q if grip else line[i - tail] + Vector((0.0, -0.004 * j, 0.010 * j)) for (j, i), q in GRIP.items()}
        return got | {q: Vector(p) for q, p in zip(HEM, hem)}
    lies = [Vector(q) for q in ((0.022, -0.238, -0.064), (0.050, -0.242, -0.056), (0.070, -0.246, -0.032))]  # on its upper arm, and it goes where that goes
    on_arm = lambda pose: [where(pose, "UpperArm") @ q for q in lies]
    out = lambda q: [Vector(q) + Vector((0.25, -0.95, 0.15)).normalized() * fine * j + Vector((0, 0, 0.032 * i)) for j, i in HEM]
    # Laid over both shoulders from behind and let hang there; then both ends brought round, and shut.
    wide = [(0.20, 1.50, 0.05), (0.42, 1.45, 0.0), (0.60, 1.30, -0.05), (0.64, 1.05, -0.10)]
    near_r, near_l = [(0.14, 1.47, -0.08), (0.26, 1.37, -0.26), (0.14, 1.22, -0.42)], [(-0.14, 1.47, -0.08), (-0.34, 1.36, -0.28), (-0.30, 1.20, -0.50), (-0.12, 1.06, -0.52)]
    a, b, path = both(wide, [(-x, y, z) for x, y, z in wide], (0, 1.50, 0.07)), both(near_r, near_l, (0, 1.47, 0.07)), both(right, left)
    ends = tail + 2 * down + 1, fist - down - 1  # what of the edge is not in the fist
    path = [Vector(q) if ends[0] <= tail + i <= ends[1] else p for i, (p, q) in enumerate(zip(path, drape.clear_of(drape.np.array([[tuple(q) for q in path]]), drape.tree(body), 0.006)[0]))]
    moves = [(g, held(a, (0, 0.0, fine * BUNCH), out(a[0]), False)) for g in (35, 65)] + [(110, held(b, (0, 0.0, 0.08), [Vector(q) + Vector((0.05, 0.03, -0.05)) for q in on_arm("up")], False))]
    moves += [(140, held(path, (0, 0.006, 0.050), on_arm("up"), False))]
    for pose in ORDER:
        moves += [(g, held(path, (0, 0.006, 0.050), on_arm(pose), True)) for g in times[pose]]

    def pins(f):
        i, j, t = eased(f, [1, *[g for g, _ in moves]])
        a, b = moves[max(i - 1, 0)][1], moves[max(j - 1, 0)][1]
        if i == 0:
            a = {(r, c): rows[r][c] for r, c in b}
        return {q: Vector(a[q]).lerp(Vector(b[q]), t) for q in b}
    still = Matrix.Identity(4)
    solids = [(drape.tree(body), lambda f: still), (drape.tree(hand_), lambda f: still), *((drape.tree(o), lambda f, j=j: limb_at(j, f)) for j, o in limbs.items())]
    got = drape.settle(rows, fine, solids, pins, int(os.environ.get("AT", f)), [int(os.environ.get("AT", times[p][1])) for p in ORDER if p != "again"], pull=PULL, stiff=STIFF, slant=SLANT, apart=fine * 0.8)
    ORDER = tuple(p for p in ORDER if p != "again")
    # What lies about each place that is held goes along with it a little; what is in the fist stays as the hand has it.
    soft, shut = drape.np.zeros((n, m, 1)), drape.np.zeros((n, m, 1))
    for r, c in HEM:
        j, i = drape.np.ogrid[:n, :m]
        soft = drape.np.maximum(soft, drape.np.exp(-((j - r) ** 2 + (i - c) ** 2) / 4.0)[..., None])
    for r, c in (*GRIP, *((0, i) for i in range(tail, end + 1) if not ends[0] <= i <= ends[1])):
        shut[r, c] = 1
    got = [g * shut + drape.smoothed(g, 1) * (1 - shut) for g in got]
    got = [g * (1 - soft) + drape.smoothed(g, 6) * soft for g in got]
    # From here on there are FINER cuts to every thread that fell: the folds it is laid in now are rounder than those could be.
    got, shut, soft = [drape.finer(g, FINER) for g in got], drape.np.clip(drape.finer(shut, FINER), 0, 1), drape.np.clip(drape.finer(soft, FINER), 0, 1)
    # Close to the fist its pleats lie one in the other, and no thread stands out of them by itself.
    def laid(g, times):
        off = drape.np.minimum(*(drape.np.linalg.norm(g - drape.np.array(grasp(z)), axis=2, keepdims=True) for z in (0.06, 0.14)))
        tight = drape.np.clip((0.15 - off) / 0.07, 0, 1)
        return g * (1 - tight) + drape.smoothed(g, times) * tight
    got = [laid(g, 12) for g in got]
    # Wool this thick keeps the folds the fist makes in it a good way out: few of them, and as thick as a thumb.
    got = [g * shut + drape.gathered(g, ROUND, DEEP_, [((tail + down) * fine, 0.0), (fist * fine, 0.0)], 0.010, 0.22, (7, 12)) * (1 - shut) for g in got]
    deep, eased_, near_arm = pleated(got[0], grasp(0.0))  # what lies in the way of a fold is smoothed out first
    eased_ = eased_ * (1 - shut)
    for by in (0.010, 0.010, 0.008, 0.008, 0.007):  # and lies over the arm that is under it: out of that and smooth again, by turns
        got = [g * (1 - eased_) + drape.smoothed(g, 24, 0.9) * eased_ for g in got]
        got = [g * (1 - eased_) + drape.clear_of(g, trees[p], by, 1) * eased_ for g, p in zip(got, ORDER)]
    got = [g * (1 - eased_) + drape.smoothed(g, 6) * eased_ for g in got]
    got = [g + drape.facing(g) * deep * (1 - shut) for g in got]
    got = [g * (1 - eased_) + drape.smoothed(g, 2) * eased_ for g in got]
    # And its wrist comes out from inside, and takes the wool with it: from there too it runs out in folds, those that `cuff` has at that end.
    out_of = drape.np.array(palm.inverted())
    for g in got:
        q = g @ out_of[:3, :3].T + out_of[:3, 3]
        a, far = drape.np.arctan2(q[..., 2] / 0.054, q[..., 0] / 0.044), drape.np.hypot(q[..., 0], q[..., 2])
        near = drape.np.exp(-far / 0.12) * drape.np.clip((far - 0.025) / 0.05, 0, 1) * drape.np.clip((q[..., 1] + 0.10) / 0.06, 0, 1) * drape.np.clip((0.26 - q[..., 1]) / 0.08, 0, 1)
        g += drape.facing(g) * ((0.006 + 0.022 * drape.rounded(a * CUFFS + 0.9 * drape.np.sin(a * 2) + far * 6)) * near)[..., None] * (1 - shut)
    got = [laid(g, 5) for g in got]
    got = [g * shut + drape.clear_of(g, trees[p], 0.005, 3) * (1 - shut) for g, p in zip(got, ORDER)]
    got = [g * (1 - eased_) + (drape.smoothed(g, 3) + drape.facing(g) * 0.004) * eased_ for g in got]
    got = [g * (1 - near_arm) + (drape.smoothed(g, 9) + drape.facing(g) * 0.002) * near_arm for g in got]  # over the bend of its left arm its threads lie far apart, and would show as steps
    # What sags in front of the arm that hangs is one deep fold, without a knot of little ones at the bottom of it.
    sags = drape.np.exp(-(drape.np.linalg.norm(got[0] - drape.np.array(SAG[0]), axis=2, keepdims=True) / SAG[1]) ** 2) * (1 - soft) * (1 - shut)
    got = [g * (1 - sags) + drape.clear_of(drape.smoothed(g, 60), trees[p], 0.008, 2) * sags if p in ("up", "back_", "loose_") or p.startswith("step") else g for g, p in zip(got, ORDER)]
    # What hangs down from its arm hangs outside the rest of it, all the way down, whether that arm is up or not: or it would go through on the way.
    # In the crook of the arm no fold goes through another.
    loose = (1 - drape.np.clip(eased_ * 2, 0, 1)) * (1 - shut)
    flap = drape.np.clip((drape.np.arange(got[0].shape[0]) / FINER - FLAP[1]) / 3, 0, 1)[:, None] * drape.np.clip((FLAP[0] - drape.np.arange(got[0].shape[1]) / FINER) / 4, 0, 1)
    rows_ = drape.np.arange(got[0].shape[0])[:, None] / FINER
    edge = drape.np.clip((rows_ - 7) / 9, 0, 1)
    across = drape.np.arange(got[0].shape[1])[None, :] / FINER
    crook = (drape.np.clip((rows_ - 0.5) / 4, 0, 1) * drape.np.clip((18 - rows_) / 6, 0, 1) * drape.np.clip((14 - across) / 6, 0, 1))[..., None] * (1 - shut)
    away = drape.np.min([drape.np.linalg.norm(got[0] - drape.np.array(grasp(z)), axis=2, keepdims=True) for z in (0.0, 0.06, 0.12)], axis=0)
    crook = crook * drape.np.clip((away - 0.07) / 0.07, 0, 1)
    for k, p in enumerate(ORDER):
        for _ in range(TIMES):
            got[k] = got[k] * (1 - crook) + drape.smoothed(got[k], 16) * crook  # it goes up through the crook in one bend
            got[k] = drape.over(got[k], slice(0, FLAP[0] * FINER), slice(FLAP[0] * FINER, 40 * FINER), 0.014, flap)
            knots, many = drape.tangled(got[k])
            got[k] = got[k] * (1 - knots * loose) + drape.smoothed(got[k], 8) * knots * loose
            got[k] = drape.flat_edge(got[k], fine / FINER, edge)
        got[k] = drape.over(got[k], slice(0, FLAP[0] * FINER), slice(FLAP[0] * FINER, 40 * FINER), 0.014, flap)
        if p not in LIFTED:
            near = drape.np.exp(-(drape.np.linalg.norm(got[k] - drape.np.array(SAG[0]), axis=2, keepdims=True) / 0.085) ** 2) * (1 - shut)
            got[k] = got[k] * (1 - near) + drape.clear_of(drape.smoothed(got[k], 60), trees[p], 0.008, 1) * near
        print("through itself", p, many, "to", drape.tangled(got[k])[1])
    # A step moves the cloth below its hips, and nothing above.
    low = drape.np.clip((1.02 - got[0][..., 1:2]) / 0.22, 0, 1)
    got = [got[0] + (g - got[0]) * low * low * (3 - 2 * low) if p.startswith("step") else g for g, p in zip(got, ORDER)]
    for o in (body, hand_, *limbs.values()):
        bpy.data.objects.remove(o)
    far = [forward(p) for p in ORDER if not p.startswith("step")]
    for p in [p for p in POSES if p in ("up", "again") or p[-1] == "_" or p.startswith("step")]:
        del POSES[p]
    back = drape.np.array([tuple(r) for r in torso.inverted()])
    return [g @ back[:3, :3].T + back[:3, 3] for g in got], far, [(i * fine, j * fine) for j, i in ((0, tail + down), (0, fist), (HEM[1]))]


SAG = ((0.125, 0.905, -0.22), 0.075)  # where the blanket sags in front of its right arm while that hangs, and how far about
PLEATS = (  # from the fist to where: across and up from it, in metres; how far one is from the next out there, and how deep they are
    ((-0.150, 0.240), 0.092, 0.026), ((0.150, 0.235), 0.086, 0.026), ((-0.030, -0.520), 0.084, 0.034), ((-0.200, -0.450), 0.092, 0.031), ((0.110, -0.420), 0.084, 0.028))


def pleated(g, hub):
    """How far each point of it stands out, and how much it is smoothed before, for the thick folds that a fist makes in a blanket it holds shut: up to either shoulder, and down for two
    hands' length and more. They lie close where they leave the fist, and further apart on their way. Told once, from how it hangs: a fold stays
    in the wool it is in when an arm goes up under it."""
    np = drape.np
    x, y, front = g[..., 0] - hub.x, g[..., 1] - hub.y, np.clip((hub.z + 0.20 - g[..., 2]) / 0.06, 0, 1)
    # Only in wool that is seen: not in what lies turned in under it along its edge, nor in the edge itself.
    front = front * np.clip((-drape.facing(drape.smoothed(g, 6))[..., 2] - 0.25) / 0.35, 0, 1) * np.clip((np.arange(g.shape[0])[:, None] / FINER - 1.5) / 3, 0, 1)
    front = drape.smoothed(front[..., None], 6)[..., 0]
    total, share, first = np.zeros(x.shape), np.zeros(x.shape), None
    for k, ((a, b), apart, much) in enumerate(PLEATS):
        long = math.hypot(a, b)
        t, side = (x * a + y * b) / long ** 2, (x * b - y * a) / long
        lie = side / (apart * (0.55 + 0.45 * np.clip(t, 0, 1))) + 0.10 * np.sin(t * 5 + k)
        w = np.clip((t * long - 0.035) / 0.05, 0, 1) * np.clip((1.12 - t) / 0.45, 0, 1) * np.clip(1.9 - np.abs(lie), 0, 1)
        w = w * w * (3 - 2 * w)
        total += w * much * (0.8 + 0.55 * drape.rounded(math.tau * lie + k * 1.3) + 0.45 * np.sin(math.tau * lie + k * 1.3))
        share += w
        first = w if k == 0 else first
    total = total * np.clip((g.shape[0] - 1 - np.arange(g.shape[0])[:, None]) / FINER / 7, 0.25, 1)  # flatter where it is bound
    return (total / np.maximum(share, 1) * front)[..., None], drape.smoothed((np.clip(share, 0, 1) * front)[..., None], 3), drape.smoothed((first * front)[..., None], 6)


def handful(p):
    """What of it is in the fist: both edges, taken up in pleats. It goes in under the thumb and out below the little finger, and stands up out of
    the fist by two fingers, a thick knot of it: what goes on from there is the blanket's own, see `pleated`. On the joint of the torso, as the rest."""
    # Along the hollow of the hand, from below: how far along, how fat, how deep its pleats; then the way it falls over at the top, and back in.
    line = [(0.070, 0.005, 0.10), (0.066, 0.014, 0.14), (0.058, 0.019, 0.16), (0.045, 0.020, 0.14), (0.030, 0.019, 0.12), (0.021, 0.018, 0.10), (0.010, 0.018, 0.08), (0.0, 0.017, 0.08), (-0.040, 0.019, 0.12), (-0.054, 0.026, 0.20)]
    line += [(-0.063, 0.032, 0.24), (-0.072, 0.037, 0.27), (-0.080, 0.039, 0.29), (-0.087, 0.036, 0.30), (-0.091, 0.029, 0.32)]
    inside = [(-0.091, 0.019, 0.34), (-0.086, 0.010, 0.30), (-0.080, 0.004, 0.10)]

    def at_(z, a):
        up = max(0.0, -z - 0.050)
        return Vector((GRASP[0] + up * 0.25, GRASP[1] - up * 0.45, z)), 0.80, 1.15, 0.011 * math.sin(a * 2 + 0.6) + 0.007 * math.sin(a * 3 - 1.1), min(1, up / 0.05)

    def ring_(z, r, deep, a):
        c, wide, long, high, much = at_(z, a)
        q = r * (1 + deep * (float(drape.rounded(a * 4 + z * 9 + 0.7 * math.sin(a))) * 0.62 + float(drape.rounded(a * 7 - z * 13 + 1)) * 0.16 + math.sin(a * 2 + 1.3 - z * 10) * 0.30))
        # It wells out past the ends of its fingers, under the thumb, and each of them sinks into it.
        wells = min(1, max(0, (z + 0.012) / 0.022)) * min(1, max(0, (0.070 - z) / 0.022)) * max(0.0, -math.cos(a)) ** 1.5
        out = 0.016 * wells
        wells *= 0.034 + 0.007 * math.cos((z - 0.021) / 0.0186 * math.tau)
        return c, c + Vector((q * math.cos(a) * wide - wells, q * math.sin(a) * long - out, high * much))
    rolled(p, line, inside, ring_, 48)


def cuff(p):
    """Its wrist comes out from inside the blanket and takes the wool with it: that is pushed up round the wrist in thick folds, low over the back of
    the hand, and open towards the thumb."""
    # From inside the lip and over it, back up the arm: how far from the lip, how far out from the wrist, how deep its folds.
    line = [(-0.010, 0.76, 0.02), (0.000, 0.88, 0.04), (0.004, 0.98, 0.06), (0.010, 1.08, 0.08), (0.019, 1.18, 0.10), (0.030, 1.24, 0.11), (0.042, 1.18, 0.10), (0.053, 0.98, 0.07), (0.060, 0.72, 0.03), (0.074, 0.30, 0.0)]  # and shut behind, or one looks into it up the other sleeve

    def ring_(y, r, deep, a):
        back = 0.5 + 0.5 * math.cos(a)  # 1 over the back of its hand, 0 over the hollow
        c = Vector((0.004, 0.004 - 0.030 * back + y, 0.004))
        q = r * (1 + deep * float(drape.rounded(a * CUFFS + 0.9 * math.sin(a * 2))))
        return c, c + Vector((q * 0.044 * math.cos(a), 0.007 * math.sin(a * 3 + 1), q * 0.054 * math.sin(a)))
    rolled(p, line, [], ring_, 48)


def rolled(p, line, inside, ring_, w):
    """Wool in the round about its left hand: `ring_` tells for each line of it, and each way round, the middle of it and where it is."""
    m = where("stand_wrapped", "Torso").inverted() @ where("stand_wrapped", "HandL") @ OVER
    rows, long, was = [], 0.0, None
    for q in line + inside:
        some = [ring_(*q, k * math.tau / w) for k in range(w)]
        now = [m @ b for _, b in some]
        long += sum((a - b).length for a, b in zip(now, was)) / w if was else 0.0  # as the weave runs over it, out over the lip and in again
        was = now
        far = [0.0]
        for a, b in zip(now, now[1:] + now[:1]):
            far.append(far[-1] + (a - b).length)
        front = far[w * 3 // 4]  # told from the middle of what is seen, or the weave runs askew there wherever it gets wider
        rows.append((now, long, m @ some[0][0], [x - front for x in far]))
    vs = [[p.bm.verts.new(q) for q in now] for now, *_ in rows]
    slot, over = p._slot("wool_oat_held"), len(line)
    faces, outward = [], 0.0
    for j in range(len(rows) - 1):
        for k in range(w):
            n = (k + 1) % w
            f = p.bm.faces.new((vs[j][k], vs[j][n], vs[j + 1][n], vs[j + 1][k]))
            f.material_index, f.smooth = slot, True
            f.normal_update()
            c = f.calc_center_median()
            if j < over - 2:
                outward += f.normal.dot(c - (rows[j][2] + rows[j + 1][2]) / 2) * f.calc_area()
            faces.append((f, c, f.normal.copy()))
            p.lay(f, [(rows[y][3][i], rows[y][1]) for i, y in ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))])
    # It is one skin, all of it cut the same way round: which side is out is told once for the whole, not face by face, where it curls over.
    p.inward += [(f, c + n * math.copysign(1, outward)) for f, c, n in faces]


THIN = 38  # the thread of the loose one that lies at the upper edge of its thin stripe
LOOSE = {"fine": 8, "also": (THIN,)}  # which more of its threads it is drawn with: see drape.threads


def striped(got):
    """The loose one with its thread THIN where that stripe begins, which would fall between two of them."""
    got = got.copy()
    got[THIN] += (got[THIN + 1] - got[THIN]) * ((HIGH - 0.16) / HIGH * (len(got) - 1) - THIN)
    return got


def as_sat(got, cape, held):
    """The one it has on when it stands, as `cape` lies there, lying just as the loose one does while S-1 sits: on the joint of the torso. Every place on it is where the same
    place on the cloth is in the other: hem on hem, stripe on stripe, the mended one on the mended one, and what is between them drawn out evenly. And from where
    to where across the loose one its upper edge has no binding: there the other is folded over."""
    np = drape.np
    (n, m), (a, b) = got.shape[:2], cape.shape[:2]
    u, v = drape.nearest(got, DARN, WIDE, HIGH)
    u_, v_ = drape.nearest(cape, DARN_UP, ROUND, DEEP_)
    u, v, u_, v_ = u / WIDE * (m - 1), v / HIGH * (n - 1), u_ / ROUND * (b - 1), v_ / DEEP_ * (a - 1)
    sewn = lambda half, wide, count, wide_, count_: (half / wide_ * (count_ - 1), half / wide * (count - 1))
    (du_, du), (dv_, dv) = sewn(0.07, WIDE, m, ROUND, b), sewn(0.055, HIGH, n, DEEP_, a)
    broad, thin = (rows_of(a, DEEP_, *q[:2]) for q in STRIPES_UP)
    across = [(0, 0), (FINER, 1), (u_ - du_, u - du), (u_ + du_, u + du), (b - 1 - FINER, m - 2), (b - 1, m - 1)]
    # Its binding ends where it does on the other, which has fewer threads for it to end at.
    drawn = drape.threads(m, 2, True)
    ends = [(round(x / ROUND * (b - 1)), min(drawn, key=lambda i: abs(i - np.interp(x / ROUND * (b - 1), *np.array(across).T)))) for x, _ in held[:2]]
    across = np.array(sorted([*across, *ends])).T
    down = np.array([(0, 0), (FINER, 1), (v_ - dv_, v - dv), (v_ + dv_, v + dv), *zip(broad, (THIN - 3, THIN - 1)), *zip(thin, (THIN, THIN + 1)), (a - 1 - FINER, n - 2), (a - 1, n - 1)]).T
    lies = drape.on_drawn(got, drape.threads(n, 2, True, **LOOSE), drawn, np.interp(range(a), *down), np.interp(range(b), *across))
    back = np.array([tuple(r) for r in where("sit", "Torso").inverted()])
    return lies @ back[:3, :3].T + back[:3, 3], [i / (m - 1) * WIDE for _, i in ends]




def drawn_in(obs, sat, worn, share):
    """The wool on its way from how it lay as S-1 sat, all of it at 1, to how it is worn, at 0: between the two, but out over its shoulders, over either
    arm and over its lap, and not through them. Its arms are where they are while it holds the blanket shut, and the rest of it still sits."""
    np = drape.np
    POSES["draws"] = POSES["sit"] | {j: a for j, a in POSES["stand_wrapped"].items() if j == "moves" or j.rstrip("L") in ("UpperArm", "Forearm", "Hand", "Fingers", "Thumb")}
    lefts = stand(obs, "draws")
    own = lambda *names: [obs[n] for n in names]
    others = lambda *names: [o for o in lefts if o.name in [obs[n].name + "Copy" for n in names]]
    solid = lambda name, some: drape.filled(drape.solid(some, name, fat=0.014))
    legs = ("Thigh", "Shin", "Foot")
    made = [solid("right", own("Torso", "UpperArm", "Forearm")), solid("left", own("Torso") + others("UpperArm", "Forearm")), solid("legs", own("Hips", *legs) + others(*legs))]
    right, left, lap = (drape.tree(o) for o in made)
    torso = np.array([tuple(r) for r in where("draws", "Torso")])
    q = (sat * share + worn * (1 - share)) @ torso[:3, :3].T + torso[:3, 3]
    ways = drape.smoothed(drape.facing(drape.smoothed(sat, 6)) + drape.facing(drape.smoothed(worn, 6)), 10)
    ways = ways / np.maximum(np.linalg.norm(ways, axis=2, keepdims=True), 1e-6) @ torso[:3, :3].T
    ups = np.zeros_like(q) + (0, 1, 0)
    half = round(q.shape[1] * 0.54)  # the thread on the back of its neck
    for _ in range(3):
        for side, tree_ in ((np.s_[:, :half], right), (np.s_[:, half:], left)):
            q[side] = drape.out_of(q[side], ways[side], tree_, 0.010, 0.22)
        q = drape.out_of(q, ups, lap, 0.010, 0.20)
        q = drape.smoothed(q, 6)
    for side, tree_ in ((np.s_[:, :half], right), (np.s_[:, half:], left)):
        q[side] = drape.clear_of(q[side], tree_, 0.008, 2)
    for o in made:
        bpy.data.objects.remove(o)
    del POSES["draws"]
    return (q - torso[:3, 3]) @ torso[:3, :3]


def sats_of(obs, sat, worn):
    return [*(drawn_in(obs, sat, worn, s / 100) for s in DRAWN), sat]


def rows_of(n, high, lo, hi):
    """The first and the last thread of a stripe, as drape.sheet draws it."""
    some = [j for j in range(n - 1) if lo <= (j + 0.5) / (n - 1) * high < hi]
    return some[0], some[-1] + 1


STRIPES_UP = ((DEEP_ - 0.24, DEEP_ - 0.19, "wool_dark_worn"), (DEEP_ - 0.16, DEEP_ - 0.135, "wool_dark_worn"))


def standing(ways, held, mended, sats):
    """That one as it is seen, with the shapes it goes over into, `sats` the last of them; and as it lies with the arm hanging, with every crease in it, for bake.py."""
    out = []
    for name in ("S1_BlanketStanding", "S1_BlanketStandingHigh"):
        p, fine = Own(name), name.endswith("High")
        for k in range(0 if fine else len(ways) - 1 + len(sats)):  # before there is anything in it: a new layer moves all that is
            drape.moved(p, k)
        got, *others = [drape.gathered(drape.creased(drape.finer(ways[0], 2), ROUND, DEEP_, 5, 0.0045), ROUND, DEEP_, held, 0.011, 0.30)] if fine else [*ways, *sats]
        bare = held[0][0], held[1][0]  # its binding goes on up either edge into the fist; what comes out above that is a fold, and has none
        share = tuple(x / ROUND for x in bare)
        how = {"hem": None if fine else "wool_dark_worn", "folded": bare, "ways": others, "rim_": FINER}
        top, _, _ = drape.sheet(p, got, ROUND, DEEP_, "wool_oat_worn", 1, False, 0.0065, STRIPES_UP, **how)
        under, _, _ = drape.sheet(p, got, ROUND, DEEP_, "wool_oat_worn", 1, True, -0.0035, STRIPES_UP, **how)
        drape.bound(p, top, under, "wool_dark_worn", "wool_oat_worn", share)
        cloth = len(p.bm.verts)
        handful(p)
        cuff(p)
        if not fine:
            # What is round its left hand comes out of the wool once that is nearly drawn in; before, it is within its thickness and nobody sees it.
            p.bm.verts.ensure_lookup_table()
            i = round(held[1][0] / ROUND * (got.shape[1] - 1))
            for k, sat in enumerate(sats):
                to, there, much = drape.moved(p, len(ways) - 1 + k), Vector((sat + drape.facing(sat) * 0.0015)[1, i]), 0.5 if sat is sats[-2] else 1
                for v in p.bm.verts[cloth:]:
                    v[to] = (there - v.co) * much
            drape.patch(p, got, 1, ROUND, DEEP_, *drape.nearest(got, mended, ROUND, DEEP_), 0.115, 0.086, "darn", 0.0105, 14, (12, 9), ways=others)
            wrist = where("stand_wrapped", "Torso").inverted() @ where("stand_wrapped", "HandL").translation
            for spot, turn in ((wrist + Vector((-0.07, -0.03, -0.05)), 25), (Vector((0.10, 0.27, -0.13)), -50)):  # the grease of its own hands, and of others'
                drape.patch(p, got, 1, ROUND, DEEP_, *drape.nearest(got, spot, ROUND, DEEP_), 0.19, 0.17, "held", 0.0118, turn, (22, 20), ways=others, sunk=0.002)
            drape.stitched(p, got, "hem_stitch", 6 * FINER, 0.0088, others, FINER, share, 0.002)
        out.append(p.done())
    return out


def lie(ob, pose, far):
    """Let it lie as it does with the arm where this pose has it, as halls/sitter_model.gd does."""
    keys, a = ob.data.shape_keys.key_blocks[1:], forward(pose)
    if not keys:
        return
    said = [(k.name.rstrip("-0123456789"), k) for k in keys if k.name not in SATS]
    said = [(what, float(k.name[len(what):]) / 10, k) for what, k in said]
    share = min(max((bend(pose) - bend("stand_wrapped")) / (bend("holds") - bend("stand_wrapped")), 0), 1)
    apart = (POSES[pose].get("Thigh", (0, 0, 0))[0] - POSES[pose].get("ThighL", (0, 0, 0))[0]) / 2
    for k in keys:
        k.value, k.slider_min = 0, -1
    rows = (([(far[0], None), *((q, k) for w, q, k in said if w == "loose" or w == "arm" and abs(q - forward("holds")) > 1)], 1 - share, a), ([(q, k) for w, q, k in said if w == "bent" or w == "arm" and q > forward("holds") - 1], share, a),
            ([(0.0, None), *((q, k) for w, q, k in said if w == "step")], 1, apart))
    for row, on, at_ in rows:
        if len(row) < 2:
            continue
        row.sort(key=lambda w: w[0])
        x = min(max(at_, row[0][0]), row[-1][0])
        i = next(i for i in range(len(row) - 1) if x <= row[i + 1][0])
        t = (x - row[i][0]) / (row[i + 1][0] - row[i][0])
        for (_, k), much in ((row[i], 1 - t), (row[i + 1], t)):
            if k:
                k.value += much * on


def blanket(name, got, mended, bare):
    """As it is seen, and the same with every crease in it, for bake.py to take them from. `bare`: see `as_sat`."""
    out = []
    share = tuple(x / WIDE for x in bare)
    for name_, rows, step in ((name, got, 2), (name + "High", drape.creased(drape.finer(got, 3), WIDE, HIGH, 5), 1)):
        p = Own(name_)
        hem = {"hem": "wool_dark" if step == 2 else None, "folded": bare, **(LOOSE if step == 2 else {})}
        stripes = ((HIGH - 0.24, HIGH - 0.19, "wool_dark"), (HIGH - 0.16, HIGH - 0.145, "wool_dark"))
        top, _, _ = drape.sheet(p, rows, WIDE, HIGH, "wool_oat", step, False, 0.0045, stripes, **hem)
        under, _, _ = drape.sheet(p, rows, WIDE, HIGH, "wool_oat", step, True, -0.0025, stripes, **hem)
        drape.bound(p, top, under, "wool_dark", "wool_oat", share)
        if step == 2:
            drape.patch(p, rows, step, WIDE, HIGH, *drape.nearest(rows, mended, WIDE, HIGH), 0.115, 0.086, "darn", 0.0062, 14, **LOOSE)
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


def aired(page):
    """What is shut in a fold only while its arm hangs is not black in there when that goes up: on the page of marks, wool that moves with the arm is
    half as sheltered, and half as dark, as bake.py found it. Run on the work once its marks are baked: ... -- <sitter.blend> aired <sitter_marks.png>"""
    np = drape.np
    me = bpy.data.objects["S1_BlanketStanding"].data
    told = [k for k in me.shape_keys.key_blocks if k.name.startswith(("bent", "arm"))]
    lies = lambda k: np.array([c for v in k.data for c in v.co]).reshape(-1, 3)
    rest = lies(me.shape_keys.key_blocks[0])
    moves = np.clip(np.max([np.linalg.norm(lies(k) - rest, axis=1) for k in told], axis=0) / 0.12, 0, 1)
    img = bpy.data.images.load(page)
    img.colorspace_settings.name = "Non-Color"
    size = img.size[0]
    px = np.empty(size * size * 4, "f4")
    img.pixels.foreach_get(px)
    px, much = px.reshape(size, size, 4), np.zeros((size, size), "f4")
    me.calc_loop_triangles()
    uv = me.uv_layers["page"].data
    for tri in me.loop_triangles:
        q = np.array([uv[i].uv for i in tri.loops]) * size - 0.5
        lo, hi = np.maximum(np.floor(q.min(0)).astype(int), 0), np.minimum(np.ceil(q.max(0)).astype(int), size - 1)
        (ax, ay), (bx, by) = q[1] - q[0], q[2] - q[0]
        whole = ax * by - ay * bx
        if abs(whole) < 1e-9:
            continue
        y, x = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        s_, t_ = ((x - q[0][0]) * by - (y - q[0][1]) * bx) / whole, ((y - q[0][1]) * ax - (x - q[0][0]) * ay) / whole
        a, b, c = moves[list(tri.vertices)]
        on = (s_ > -0.02) & (t_ > -0.02) & (s_ + t_ < 1.02)
        there = much[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        there[on] = np.maximum(there[on], (a + (b - a) * s_ + (c - a) * t_)[on])
    for _ in range(4):  # and what bake.py laid round the edges of each piece
        for way in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near = np.roll(much, way[1], way[0])
            much = np.where(much > 0, much, near)
    px[..., 1] *= 1 - 0.55 * much
    px[..., 2] += (1 - px[..., 2]) * 0.55 * much
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = page, "PNG"
    img.save()
    print(f"aired {(much > 0.5).mean() * 100:.0f} % of the page", flush=True)


def main(out):
    if "aired" in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=out)
        aired(sys.argv[sys.argv.index("aired") + 1])
        return
    obs = draw()
    if "look" in sys.argv:  # in one of its poses, for a quick picture
        how = sys.argv[sys.argv.index("look") + 1]
        if how == "sit":
            got, ways, _, held = clothed(obs)
            got = striped(got)
            _, high = blanket("S1_Blanket", got, DARN, as_sat(got, ways[0], held)[1])
            high.hide_render = True
        else:
            got, ways, far, held = clothed(obs)
            cape, high = standing(ways, held, DARN_UP, sats_of(obs, as_sat(striped(got), ways[0], held)[0], ways[0]))
            high.hide_render = True
            drape.ways_of(cape, called(far))
            lie(cape, how, far)
            cape.matrix_world = shapes.TO_BLENDER @ where(how, "Torso") @ shapes.TO_BLENDER.inverted()
        stand(obs, how)
    else:
        got, ways, far, held = clothed(obs)
        got = striped(got)
        sat, bare = as_sat(got, ways[0], held)
        (low, high), (cape, cape_high) = blanket("S1_Blanket", got, DARN, bare), standing(ways, held, DARN_UP, sats_of(obs, sat, ways[0]))
        every = [*obs.values(), low, cape]
        for ob in (ob for ob in every if ob is not obs["Fingers"] and ob is not cape):  # what cannot be seen of those open can be when they close; of that, when its arm goes up
            only_seen([ob], round_about(ob), keep=("mark",), backs=False)
        size = PAGES["sitter"][0]
        wide = lay_out(every, size)
        drape.ways_of(cape, called(far))
        for ob in every:
            ob["page"], ob["dots"], ob["across"] = "sitter", size, wide
            print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
        # It gathers dust standing, both arms on; and its blanket by itself, for it may be taken off.
        bpy.data.objects.remove(next(o for o in stand(obs, "stand") if o.name == "S1_FingersNow"))
        obs["Fingers"].hide_render = False
        drape.ways_of(obs["Fingers"], CURLS)
        for k, lot in enumerate(((low, high), (cape, cape_high)), 1):
            for ob in lot:
                ob.matrix_world = Matrix.Translation((5 * k, 0, 0)) @ ob.matrix_world
    s = bpy.context.scene
    s["lane"], s["lit"], s["dark"] = [0.0, 100.0], "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
