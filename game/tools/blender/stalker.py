"""The thing that came aboard with the ore: one skinned mesh and the loose bones that bend it.

blender --background --factory-startup --python tools/blender/stalker.py -- <out.glb>
Same axes as the rest: metres, x right, y up, forward -z. Its front is at the origin and the body lies
back along +z. No bone has a parent: the game places each one itself (mill/stalker_model.gd), and reads
every length and root from where the bones lie here.
Bones: S0.. along the back; L<limb>_0..2 and its toes L<limb>_d0..2; A<hand>_0..2; F<feeler>_0..2.

It is drawn as it stands, elbows back and knees ahead, and not with its limbs stuck out straight: so the skin has only the
difference to make up when a limb bends, and does not tear. The hide is one skin, worked out as a solid:
a barrel, limbs and muscles run together (`Beast.solid`), folds pressed into it (`PLEATS`), then cut into triangles.
Every bone but a feeler's lies with z back along itself. A limb's x is the hinge of its elbow; a toe's and a small hand's is
to the right. The game must turn them the same way.

A point's colour, for kit/hide.gdshader: red, how open it is; green, how much mineral has grown on
it; blue, a number of its own up to a half, 0.62 for a nail or one for an eye; alpha, how firmly it is held, none at
a loose hem. Its place at rest is in the two UVs, and in the last of them how far it has been rubbed grey.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import openvdb  # noqa: E402
from mathutils.bvhtree import BVHTree
from mathutils import Matrix, Vector  # noqa: E402

from shapes import TO_BLENDER, start  # noqa: E402

LONG, FRAMES = 1.66, 9
# How wide and how high the body is, from the front back: s, half width, half height.
GIRTH = np.array([(0.0, .075, .070), (.07, .115, .100), (.18, .165, .140), (.32, .225, .185), (.45, .275, .225), (.60, .265, .215), (.76, .245, .195), (.90, .250, .200),
                  (1.02, .230, .185), (1.17, .180, .150), (1.32, .125, .105), (1.50, .075, .065), (1.66, .035, .030)])
# Limbs: root x, y, s; which way each of the three bones lies as it stands; how long each is; how stout.
LIMBS = [((0.200, 0.090, 0.400), ((0.040, -0.225, 0.188), (0.000, -0.275, -0.196), (0.005, -0.050, -0.104)), (0.296, 0.338, 0.116), 1.0),
         ((0.175, 0.050, 1.030), ((0.070, -0.215, -0.160), (0.000, -0.160, 0.205), (0.010, -0.100, -0.120)), (0.277, 0.260, 0.157), 0.94)]
# The same turns and dips the game gives the toes of a foot that stands (StalkerModel._draw_limb), and how high its wrist is then.
TOES, WRIST = ((-0.15, 0.19), (0.75, 0.24), (-0.95, 0.28)), 0.040
FEELERS, FEELERS_OUT = 7, 0.036
HANDS = ((0.062, -0.050, 0.20), ((0.64, -0.60, 0.47), (-0.02, -0.26, -0.96), (-0.55, 0.20, -0.75)), (0.17, 0.21, 0.15))
CELL, SKIN = 0.0060, 56000


# --- sums over many points at once -----------------------------------------------------------------

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def join(a, b, k):
    """The nearer of two solids, run together over about k metres."""
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


_TABLE = np.random.RandomState(12).rand(64, 64, 64).astype(np.float32) * 2 - 1


def noise(p, scale, seed=0.0):
    """Smooth lumps between -1 and 1, one to each 1/scale metres."""
    q = p * scale + np.float32(seed) * np.array([7.31, 3.17, 5.71], np.float32)
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    out = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                out = out + w * _TABLE[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63]
    return out


def along(p, a, b):
    """How far along the line from a to b each point is, 0 to 1 and beyond, and how far off it, the line ending where it ends."""
    a, d = np.asarray(a, np.float32), np.asarray(b, np.float32) - np.asarray(a, np.float32)
    t = ((p - a) @ d) / float(d @ d)
    return t, np.linalg.norm(p - a - np.clip(t, 0, 1)[..., None] * d, axis=-1)


def rod(p, a, b, girth):
    t, off = along(p, a, b)
    g = np.asarray(girth)
    return off - np.interp(np.clip(t, 0, 1), g[:, 0], g[:, 1])


def ball(p, at, size, turn=None):
    q = p - np.asarray(at, np.float32)
    if turn is not None:
        q = q @ np.asarray(turn, np.float32)
    s = np.asarray(size, np.float32)
    k, m = np.linalg.norm(q / s, axis=-1), np.linalg.norm(q / (s * s), axis=-1)
    return k * (k - 1.0) / np.maximum(m, 1e-6)


def frame(back, right):
    """Axes, as columns, with z along `back` and x as near `right` as that allows: StalkerModel._basis."""
    z = unit(back)
    x = unit(np.asarray(right, float) - z * np.dot(right, z))
    return np.stack([x, np.cross(z, x), z], axis=1)


class Limb:
    """Where one limb's bones lie as it stands, and how its foot is set down."""
    def __init__(self, k):
        root, ways, self.long, self.stout = LIMBS[k // 2]
        self.k, self.side, self.rear = k, 1 if k % 2 == 0 else -1, k // 2
        m = np.array([self.side, 1, 1], float)
        self.at = [np.array(root) * m]
        for way, long in zip(ways, self.long):
            self.at.append(self.at[-1] + unit(way) * m * long)
        p = self.at
        self.hinge = unit(np.cross(p[0] - p[1], p[1] - p[2]))
        self.axes = [frame(p[j] - p[j + 1], self.hinge) for j in range(3)]
        up, last = np.array([0.0, 1.0, 0.0]), unit(p[3] - p[2])
        self.ahead = unit(last - up * last[1])
        self.right = np.cross(self.ahead, up)
        self.toes = []
        for turn, dip in TOES:
            a = turn * self.side
            way = unit(self.ahead * math.cos(a) + np.cross(up, self.ahead) * math.sin(a) - up * dip)
            self.toes.append(way)
        self.floor = p[3][1] - WRIST


# Folds. Each is pressed in along a sheet through `at` that faces along `way`: the hide on the near side of the sheet swells over
# the rim and laps the far side. deep, how far it swells over; swell, over how long; reach, how far from `at` it runs, along x, y, z.
# (at, way, deep, swell, reach)
PLEATS = [
    # The neck is drawn back into the hood of the shoulders, and rolls up in front of it.
    ((0.0, 0.0, 0.092), (0, 0.20, -1), 0.008, 0.028, (0.3, 0.3, 0.2)),
    ((0.0, 0.0, 0.142), (0, 0.10, -1), 0.011, 0.034, (0.3, 0.3, 0.2)),
    ((0.0, 0.0, 0.205), (0, 0.24, -1), 0.014, 0.042, (0.4, 0.3, 0.2)),
    ((0.0, 0.0, 0.288), (0, 0.32, -1), 0.019, 0.075, (0.5, 0.5, 0.3)),
    # Behind the shoulders, before the haunches, and down the tail.
    ((0.0, 0.10, 0.655), (0, 0.25, 1), 0.037, 0.080, (0.5, 0.5, 0.3)),
    ((0.0, 0.10, 0.800), (0, 0.10, 1), 0.007, 0.050, (0.5, 0.5, 0.3)),
    ((0.0, 0.10, 0.885), (0, -0.25, -1), 0.034, 0.075, (0.5, 0.5, 0.3)),
    ((0.0, 0.0, 1.185), (0, 0.25, 1), 0.012, 0.055, (0.4, 0.4, 0.3)),
    ((0.0, 0.0, 1.290), (0, 0.10, 1), 0.009, 0.045, (0.3, 0.3, 0.2)),
    ((0.0, 0.0, 1.385), (0, 0.20, 1), 0.008, 0.040, (0.3, 0.3, 0.2)),
    ((0.0, 0.0, 1.475), (0, 0.10, 1), 0.006, 0.034, (0.3, 0.3, 0.2)),
]
# The same for a limb: which bone, how far down it, how far the sheet leans toward the inside of the bend, and how far round from there it runs (1 all round, 0 inside only).
RINGS = [
    (0, 0.45, 0.45, 0.009, 0.055, 0.3), (0, 0.86, 0.30, 0.015, 0.036, 0.1),
    (1, 0.16, -0.30, 0.014, 0.038, 0.1), (1, 0.80, 0.35, 0.007, 0.040, 0.1), (1, 0.95, 0.30, 0.011, 0.030, 0.0),
    (2, 0.30, -0.40, 0.009, 0.034, 0.0), (2, 0.75, 0.30, 0.008, 0.035, 0.5),
]


def lap(u, deep, swell):
    """How far the hide stands out at u past the rim of a fold: it swells slowly up to it, drops off it, and rises again slowly beyond."""
    before = np.exp(np.minimum(u, 0) / swell) * 0.60
    after = np.exp(-np.maximum(u, 0) / (swell * 0.62)) * -0.95
    t = step(-0.0060, 0.0110, u)
    return deep * (before * (1 - t) + after * t)


def creased(p, axis, seed):
    """The creases of a loose thick hide, running mostly across `axis`: broad cushions with narrow grooves between them."""
    axis = axis.astype(np.float32)
    p = p + 0.030 * np.stack([noise(p, 6.0, seed + k) for k in range(3)], -1)
    a = (p @ axis)[..., None] * axis
    big, small = np.abs(noise((p - a) * 6.0 + a * 23.0, 1.0, seed)), np.abs(noise((p - a) * 17.0 + a * 52.0, 1.0, seed + 1))
    deep = np.clip(0.7 + 0.9 * noise(p, 5.0, seed + 5), 0.15, 1.3)
    return deep * (0.0120 * (np.minimum(big / 0.22, 1.0) ** 0.6 - 1.0) + 0.0022 * (np.minimum(small / 0.22, 1.0) ** 0.7 - 1.0))


# An old tear over its left shoulder, healed: the line of it, and how wide.
TEAR = [np.array(q) for q in ((-0.110, 0.235, 0.235), (-0.165, 0.215, 0.300), (-0.225, 0.190, 0.365), (-0.275, 0.120, 0.430), (-0.330, 0.060, 0.480))]
EYES = ((0.055, 62, 0.0080), (0.085, 148, 0.0066), (0.110, 24, 0.0094), (0.150, 118, 0.0108), (0.185, 44, 0.0070), (0.215, 160, 0.0090), (0.260, 76, 0.0076))


class Beast:
    """The solid of it, crouched. Every number here is asked for at a list of points, and told in metres: less than nothing is inside."""
    def __init__(self):
        self.limbs = [Limb(k) for k in range(4)]

    def barrel(self, p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        s = np.clip(z, 0.0, LONG)
        w, h = np.interp(s, GIRTH[:, 0], GIRTH[:, 1]), np.interp(s, GIRTH[:, 0], GIRTH[:, 2])
        # A neck, pinched in behind a blunt head, before the hood of its shoulders begins.
        neck = 1.0 + 0.10 * np.exp(-((s - 0.085) / 0.050) ** 2) - 0.21 * np.exp(-((s - 0.205) / 0.048) ** 2)
        w, h = w * neck, h * neck
        # Heavier below than above, with a flat keel, and nothing quite even.
        w = w * (1.0 - 0.10 * np.clip(y / h, -1, 1))
        q = np.sqrt((x / w) ** 2 + (y / h) ** 2) + 1e-6
        r = np.sqrt(x * x + y * y)
        d = r * (1 - 1 / q)
        out = np.maximum(np.maximum(-z, z - LONG), 0.0)
        return np.where(out > 0, np.sqrt(r * r + out * out) - np.minimum(w, h), d)

    def trunk(self, p):
        """The barrel and the big muscles over the roots of its limbs."""
        d = self.barrel(p)
        q = p.copy()
        q[..., 0] = np.abs(q[..., 0])
        # The hump of its shoulders and the haunches; then the cape of hide and fat that runs from its back out over the roots of its limbs.
        for at, size, k in (((0.090, 0.120, 0.395), (0.115, 0.135, 0.165), 0.07), ((0.115, 0.075, 1.050), (0.125, 0.120, 0.200), 0.08), ((0.0, 0.190, 0.44), (0.085, 0.095, 0.23), 0.10),
                            ((0.172, 0.085, 0.420), (0.080, 0.150, 0.125), 0.08), ((0.165, 0.055, 1.045), (0.105, 0.135, 0.170), 0.08), ((0.0, -0.120, 0.330), (0.110, 0.085, 0.150), 0.08), ((0.125, 0.185, 0.925), (0.040, 0.034, 0.075), 0.05)):
            d = join(d, ball(q, at, size), k)
        # Loose hide hanging along the flank, between the limbs, in a heavy hem.
        z = q[..., 2]
        swag = np.sqrt(np.clip(1 - ((z - 0.74) / 0.17) ** 2, 0, 1))
        hem = -0.140 - swag * (0.095 + 0.020 * noise(p, 7.0, 3)) + 0.006 * np.sin(z * 41.0 + p[..., 0] * 9)
        sheet = np.sqrt(np.maximum(np.abs(q[..., 0] - 0.200 + (q[..., 1] + 0.10) * 0.22 - 0.007 * np.sin(z * 43.0 + 3 * noise(p, 7.0, 5))) - 0.006, 0) ** 2 + np.maximum(np.maximum(hem - q[..., 1], q[..., 1] + 0.05), 0) ** 2
                        + np.maximum(np.abs(z - 0.74) - 0.17, 0) ** 2) - 0.013
        return join(d, sheet, 0.070)

    def limb(self, p, l):
        """One limb, from the shoulder to the toes, as three rods with their muscles."""
        a, b, c, e = l.at
        s, m = l.stout, l.axes
        out = lambda j: m[j][:, 1]  # across the bone, in the plane of the bend
        up = np.array([0, 1.0, 0])
        side = np.array([l.side, 0, 0.0])
        if l.rear == 0:
            # Shoulder and upper arm in one wedge, thickest behind; the forearm full below the elbow and drawn in to the wrist.
            d0 = join(rod(p, a, b, [(0, .128), (.35, .120), (.75, .092), (1, .078)]), ball(p, a + (b - a) * .45 + out(0) * .040, (.078, .088, .135), m[0]), .06)
            d1 = join(rod(p, b, c, [(0, .076), (.20, .083), (.45, .074), (.72, .056), (.90, .051), (1, .053)]), ball(p, b + (c - b) * .27 - out(1) * .020 + side * .012, (.064, .062, .105), m[1]), .04)
            d2 = rod(p, c, e, [(0, .053), (.45, .055), (1, .058)])
            points = ((b, unit(b - (a + c) / 2) * .062 + up * .022, .034, .045), (c, unit(c - (b + e) / 2) * .030, .028, .035))
        else:
            # A round thigh, a knee before the belly, a shank that narrows to the ankle, and a heel that stands out behind.
            d0 = join(rod(p, a, b, [(0, .140), (.35, .135), (.75, .102), (1, .082)]), ball(p, a + (b - a) * .42 - out(0) * .035, (.080, .090, .135), m[0]), .06)
            d1 = join(rod(p, b, c, [(0, .084), (.22, .086), (.50, .073), (.80, .057), (1, .055)]), ball(p, b + (c - b) * .32 - out(1) * .018, (.054, .054, .090), m[1]), .04)
            d2 = rod(p, c, e, [(0, .055), (.35, .053), (.75, .056), (1, .060)])
            points = ((b, unit(b - (a + c) / 2) * .046, .040, .045), (c, unit(c - (b + e) / 2) * .036 + up * .018, .023, .030))
        d = join(join(d0, d1, .06), d2, .035)
        # Bone under hide at each joint, so that they are corners and not bends in a pipe.
        for at, off, r, k in points:
            d = join(d, ball(p, at + off, (r, r, r)), k)
        # The foot: one broad pad, flat under, and three short blunt toes.
        turn = np.stack([l.right, up, -l.ahead], axis=1)
        foot = ball(p, e + l.ahead * .036 - up * .010, (.092, .056, .096), turn)
        for way, long, wide in zip(l.toes, (.110, .100, .100), (.0315, .0300, .0295)):
            tip = e + way * long
            tip[1] = l.floor + wide * 0.55
            foot = join(foot, rod(p, e + way * .03 - up * .012, tip, [(0, wide), (.75, wide * 1.02), (1, wide * .90)]), .012)
        foot = np.maximum(foot, l.floor + 0.002 - p[..., 1])
        d = join(d, foot, .035)
        return d, (d0, d1, d2, foot)

    def folds(self, p):
        """How far the hide stands out of the solid at each point, from its folds alone."""
        out = np.zeros(p.shape[:-1], np.float32)
        wander = noise(p, 5.0, 1) * 0.022 + noise(p, 17.0, 2) * 0.005
        thin = np.clip(0.85 + 0.7 * noise(p, 5.0, 8), 0.25, 1.3)
        for at, way, deep, swell, reach in PLEATS:
            off = np.sqrt((((p - np.asarray(at, np.float32)) / np.asarray(reach, np.float32)) ** 2).sum(-1))
            u = (p - np.asarray(at, np.float32)) @ unit(way).astype(np.float32) + wander
            under = 0.45 + 0.55 * step(-0.16, -0.04, p[..., 1])  # its belly has little room above the floor
            out += lap(u, deep, swell) * thin * under * (1 - step(0.75, 1.0, off))
        # Between the great folds the hide is drawn over its ribs and nearly plain.
        z, y = p[..., 2], p[..., 1]
        flank = step(0.60, 0.68, z) * (1 - step(0.84, 0.90, z)) * step(-0.12, -0.02, y) * (1 - step(0.13, 0.20, y))
        ribs = 0.0060 * np.cos((z + 0.30 * y) * math.tau / 0.066) * flank * np.clip(0.8 + noise(p, 6.0, 71), 0.2, 1.3)
        quiet = np.exp(-((z - 0.47) / 0.10) ** 2) + np.exp(-((z - 0.77) / 0.09) ** 2) + np.exp(-((z - 1.04) / 0.10) ** 2)
        return out + ribs + creased(p, np.array([0, 0, 1.0]), 3) * (1 - 0.62 * np.minimum(quiet, 1))

    def crumple(self, p, l):
        """Creases across each bone, crowded at the joints."""
        out = 0.0
        t = [along(p, l.at[j], l.at[j + 1]) for j in range(3)]
        # At a joint the creases of one bone run over into those of the next.
        near = np.stack([q[1] for q in t], -1)
        near = np.exp((near.min(-1, keepdims=True) - near) / 0.016)
        near /= near.sum(-1, keepdims=True)
        for j in range(3):
            crowd = 0.34 + 1.10 * np.maximum(step(0.70, 1.0, t[j][0]), 1 - step(0.0, 0.25, t[j][0]))
            out = out + near[..., j] * creased(p, unit(l.at[j + 1] - l.at[j]), 7 + j + 3 * l.k) * crowd
        return out

    def rings(self, p, l):
        out = np.zeros(p.shape[:-1], np.float32)
        rng = random.Random(50 + l.k)
        wander = noise(p, 6.5, 11 + l.k) * 0.024 + noise(p, 19.0, 12) * 0.005
        thin = np.clip(0.75 + 1.1 * noise(p, 7.0, 21 + l.k), 0.12, 1.25)
        for j, f, lean, deep, swell, around in RINGS:
            a, b = l.at[j], l.at[j + 1]
            f += rng.uniform(-0.018, 0.018)
            # Which side of the bone lies inside the bend it is nearest to.
            bend = 0 if (j == 0 or j == 1 and f < 0.5) else 1
            inner = unit((l.at[bend] + l.at[bend + 2]) / 2 - l.at[bend + 1])
            axis = unit(b - a)
            inner = unit(inner - axis * np.dot(inner, axis))
            at = a + (b - a) * f
            q = p - at.astype(np.float32)
            u = q @ unit(axis + inner * lean).astype(np.float32) + wander
            flat = q - (q @ axis.astype(np.float32))[..., None] * axis.astype(np.float32)
            n = np.linalg.norm(flat, axis=-1) + 1e-6
            inside = (flat @ inner.astype(np.float32)) / n
            here = around + (1 - around) * step(-0.35, 0.55, inside)
            out += lap(u, deep * rng.uniform(0.85, 1.15), swell) * thin * here * (1 - step(0.15, 0.21, n))
        return out + self.crumple(p, l)

    def lids(self, p):
        """Each eye lies in a slit of its own, with a thick rim."""
        out = np.zeros(p.shape[:-1], np.float32)
        for k, ((at, up), (_, _, r)) in enumerate(zip(self.eyes, EYES)):
            way = unit(np.cross(up, (math.sin(k * 1.9) * 0.7, math.cos(k * 1.9) * 0.7, 1.0)))
            q = p - at.astype(np.float32)
            off = np.sqrt(np.maximum((q ** 2).sum(-1) - 0.72 * (q @ way.astype(np.float32)) ** 2, 0))
            out += 0.0060 * np.exp(-((off - r * 1.9) / (r * 0.9)) ** 2) - 0.0070 * np.exp(-(off / (r * 0.95)) ** 2)
        return out

    def scar(self, p):
        """How far each point is from the tear, and how far along it."""
        best, where = np.full(p.shape[:-1], 9.0, np.float32), np.zeros(p.shape[:-1], np.float32)
        for k, (a, b) in enumerate(zip(TEAR, TEAR[1:])):
            t, off = along(p, a, b)
            near = off < best
            best, where = np.where(near, off, best), np.where(near, k + np.clip(t, 0, 1), where)
        return best, where / (len(TEAR) - 1)

    def solid(self, p, parts=False, only=None):
        p = p.astype(np.float32)
        t = self.trunk(p)
        d, near, best, which = t, [], np.full(p.shape[:-1], 9.0, np.float32), np.zeros(p.shape[:-1], np.int8)
        for l in self.limbs:
            if only is not None and l.k not in only:
                near.append(None)
                continue
            a, pieces = self.limb(p, l)
            near.append((a, pieces))
            which = np.where(a < best, l.k, which)
            best = np.minimum(a, best)
            # Where a limb roots the hide runs from body to limb without a break; anywhere else it only lies against it.
            root = np.exp(-(np.linalg.norm(p - l.at[0].astype(np.float32), axis=-1) / 0.21) ** 4)
            d = join(d, a, 0.012 + 0.105 * root)
        # What is pressed into it is only worked out close to the skin: it takes the longest.
        i = np.nonzero(np.abs(d) < 0.050)
        q, limb = p[i], step(-0.05, 0.05, t[i] - best[i])
        out = self.folds(q) * (1 - limb)
        for l in self.limbs:
            m = (which[i] == l.k) & (limb > 0.01)
            if m.any():
                out[m] += self.rings(q[m], l) * limb[m]
        off, _ = self.scar(q)
        out += 0.0085 * np.exp(-(off / 0.011) ** 2) - 0.0075 * np.exp(-((off - 0.024) / 0.013) ** 2)
        out += noise(q, 7.0, 31) * 0.007 + noise(q, 19.0, 32) * 0.0028 + self.lids(q) + self.caked(q)
        d = d.copy()
        d[i] -= out * (1 - step(0.030, 0.050, np.abs(d[i])))
        return (d, t, near) if parts else d

    def grown(self, p):
        """How thickly the mineral has flowered there, 0 to 1: along the back, in patches, more to one side."""
        a, s = np.arctan2(p[..., 1], p[..., 0]) - 1.72, p[..., 2]
        off = np.abs(np.arctan2(np.sin(a), np.cos(a)))
        here = np.maximum(0.0, 1.0 - off / 1.15)
        patch = noise(p * np.array([1, .3, 1], np.float32), 5.2, 41) * 0.9 + 0.55
        ends = np.clip((s - 0.27) / 0.16, 0, 1) * np.clip((1.50 - s) / 0.25, 0, 1)
        return np.clip((here * 1.5 * patch + here * here * 0.35) * ends, 0, 1)

    def caked(self, p):
        much = self.grown(p)
        return np.where(much > 0.05, much * (0.003 + 0.020 * np.maximum(0.0, noise(p, 26.0, 42) + 0.25)), 0.0)

    def on_hide(self, at):
        """The place on the hide nearest to one that is not far off it."""
        at = np.asarray(at, np.float32)[None]
        for _ in range(14):
            at = at - self.faces(at, .008) * self.solid(at)[:, None] * 0.8
        return at[0].astype(float)

    def surface(self, s, deg):
        """The outermost point of the hide straight out from the middle of the body, and which way it faces."""
        a = math.radians(deg)
        r = np.linspace(0.03, 0.45, 260, dtype=np.float32)
        p = np.stack([r * math.cos(a), r * math.sin(a), np.full_like(r, s)], axis=1)
        d = self.solid(p, only=())
        k = np.nonzero(d < 0)[0][-1]
        at = p[k] + (p[k + 1] - p[k]) * (d[k] / (d[k] - d[k + 1]))
        return at, self.faces(at[None])[0]

    def faces(self, p, e=0.002, solid=None):
        solid = solid or self.solid
        g = np.stack([solid(p + np.eye(3, dtype=np.float32)[k] * e) - solid(p - np.eye(3, dtype=np.float32)[k] * e) for k in range(3)], axis=1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


# --- from a solid to a skin -----------------------------------------------------------------------

def cut(solid, low, high, cell, most, name):
    """The skin of a solid, in at most so many triangles, finest where it is most bent: points, triangles."""
    low, coarse = np.asarray(low, float), 5
    many = np.ceil((np.asarray(high) - low) / (cell * coarse)).astype(int)
    grid = np.full(many * coarse, 9.0, np.float32)
    mid = np.stack(np.meshgrid(*[(np.arange(n) + 0.5) * cell * coarse + low[k] for k, n in enumerate(many)], indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([solid(q) for q in np.array_split(mid, max(1, len(mid) // 200000))])
    rough = np.repeat(np.repeat(np.repeat(d.reshape(many), coarse, 0), coarse, 1), coarse, 2)
    near = np.abs(rough) < cell * coarse * 1.5 + 0.02
    grid = np.where(rough < 0, -cell * 3, cell * 3).astype(np.float32)
    ids = np.stack(np.nonzero(near), 1)
    vals = np.concatenate([solid(q * cell + low) for q in np.array_split(ids, max(1, len(ids) // 300000))])
    grid[near] = np.clip(vals, -cell * 3, cell * 3)
    vdb = openvdb.FloatGrid(cell * 3)
    vdb.copyFromArray(grid)
    pts, quads = vdb.convertToQuads(0.0)
    pts = pts * cell + low
    me = bpy.data.meshes.new(name)
    me.from_pydata([TO_BLENDER @ Vector(v) for v in pts], [], quads.tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    fine = len(quads) * 2
    ob.modifiers.new("fewer", "DECIMATE").ratio = min(1.0, most / fine)
    done = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    done.calc_loop_triangles()
    v = np.empty(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)  # back to the game's axes
    f = np.empty(len(done.loop_triangles) * 3, np.int32)
    done.loop_triangles.foreach_get("vertices", f)
    f = f.reshape(-1, 3)
    # Outward, whichever way round the grid gave them.
    if np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0:
        f = f[:, ::-1]
    bpy.data.objects.remove(ob)
    # Two triangles on the same three points are a flap with no thickness: both go.
    _, back_, times = np.unique(np.sort(f, axis=1), axis=0, return_inverse=True, return_counts=True)
    f = f[times[back_.ravel()] == 1]
    print(f"note {name}: {fine} triangles cut down to {len(f)}")
    return v, f


def openness(solid, p, n):
    """How open to the air each point is, 0 to 1: how much nearer the hide still is, a little way off it, than it ought to be."""
    out = 0.0
    for far, much in ((0.012, 0.25), (0.030, 0.30), (0.075, 0.25), (0.16, 0.20)):
        out = out + much * np.clip(solid(p + n * far) / far, 0, 1)
    return out


class Hide:
    """All its points and triangles, and what each is told: colour, place at rest, how far rubbed, which bones hold it."""
    def __init__(self):
        self.verts, self.faces, self.flat, self.paint, self.rub, self.pull, self.face_way, self.bones = [], [], [], [], [], [], [], {}

    def bone(self, name, at, axes=None):
        self.bones[name] = (Vector(at), np.eye(3) if axes is None else axes)

    def vert(self, at, paint, pull, rub=0.0, way=None):
        self.verts.append(Vector(at))
        self.paint.append(paint)
        self.pull.append(pull)
        self.rub.append(rub)
        self.face_way.append(way)
        return len(self.verts) - 1

    def face(self, ids, flat=False):
        self.faces.append(tuple(ids))
        self.flat.append(flat)

    def skin(self, rings):
        """Join rings of points, and close both ends to a point."""
        for a, b in zip(rings, rings[1:]):
            n = len(a)
            for t in range(n):
                self.face((a[t], a[(t + 1) % n], b[(t + 1) % n], b[t]))
        for ring, last in ((rings[0], False), (rings[-1], True)):
            mid = sum((self.verts[i] for i in ring), Vector()) / len(ring)
            c = self.vert(mid, self.paint[ring[0]], self.pull[ring[0]], self.rub[ring[0]])
            for t in range(len(ring)):
                q = (ring[t], ring[(t + 1) % len(ring)], c)
                self.face(q if last else tuple(reversed(q)))


def along_back(s):
    """Which bones of the back hold a point at s: the two nearest, each by how near."""
    f = min(max(s / LONG, 0.0), 1.0) * (FRAMES - 1)
    k = min(int(f), FRAMES - 2)
    t = f - k
    t = t * t * (3 - 2 * t)
    return {f"S{k}": 1 - t, f"S{k + 1}": t}


def held(beast, p, tris, soften=110):
    """Which bones hold each point of the hide, and how much: a list of dicts. Where an arm lies against the flank the change
    from one to the other is spread over the hide between them, so it draws out like a web and does not tear."""
    _, trunk, near = beast.solid(p, parts=True)
    names, hold = {}, np.zeros((len(p), FRAMES + 6 * len(beast.limbs)), np.float32)
    dist = np.stack([q[0] for q in near], 1)
    k = dist.argmin(1)
    for j, l in enumerate(beast.limbs):
        d, (d0, d1, d2, foot) = near[j]
        wide = 0.018 + 0.092 * np.exp(-(np.linalg.norm(p - l.at[0], axis=1) / 0.22) ** 4)
        a = step(-wide, wide, trunk - d)
        t1, t2 = step(-0.055, 0.055, d0 - np.minimum(d1, d2)), step(-0.050, 0.050, d1 - np.minimum(d2, foot))
        q = p - l.at[3]
        fore, side = q @ l.ahead, q @ l.right
        t3 = step(-0.045, 0.030, fore) * step(-0.10, 0.0, d2 - foot + 0.03)
        turn, out = np.arctan2(side, np.maximum(fore, 1e-4)), np.hypot(side, fore)
        # A toe turned by +a about up points away from the right hand.
        toes = [step(0.35, 0.85, turn / (-TOES[i][0] * l.side)) * step(0.045, 0.100, out) * 0.85 for i in (1, 2)]
        t1 = np.where(t2 > 0, np.maximum(t1, t2), t1)
        for i in np.nonzero(k == j)[0]:
            w = {f"L{j}_0": a[i] * (1 - t1[i]), f"L{j}_1": a[i] * t1[i] * (1 - t2[i])}
            m = a[i] * t1[i] * t2[i]
            w[f"L{j}_2"], f = m * (1 - t3[i]), m * t3[i]
            w[f"L{j}_d1"], w[f"L{j}_d2"] = f * toes[0][i], f * toes[1][i]
            w[f"L{j}_d0"] = f * (1 - toes[0][i] - toes[1][i])
            for name, much in along_back(float(p[i, 2])).items():
                w[name] = (1 - a[i]) * much
            for n, v in w.items():
                hold[i, names.setdefault(n, len(names))] = v
    # The forearms and the feet stay as they are.
    free = np.sum([hold[:, i] for n, i in names.items() if n[0] == "S" or n.endswith("_0")], axis=0)[:, None]
    ends = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    ends = np.unique(np.concatenate([ends, ends[:, ::-1]]), axis=0)
    many = np.maximum(np.bincount(ends[:, 0], minlength=len(p)), 1)[:, None]
    for _ in range(soften):
        near_by = np.stack([np.bincount(ends[:, 0], hold[ends[:, 1], c], len(p)) for c in range(hold.shape[1])], 1) / many
        hold += (near_by - hold) * free
    pulls, bones = [], list(names)
    for row in hold:
        best = [(row[c], bones[c]) for c in np.argsort(-row)[:4] if c < len(bones) and row[c] > 0.004]
        whole = sum(v for v, _ in best)
        pulls.append({n: float(v / whole) for v, n in best})
    return pulls


def rubbed(beast, p, n):
    """Where it has been worn grey: 0 to 1. Only what leans on things or slides past them."""
    out = np.zeros(len(p), np.float32)

    def spot(at, wide, much, way=None):
        d = np.exp(-(np.linalg.norm(p - np.asarray(at, np.float32), axis=1) / wide) ** 2)
        if way is not None:
            d = d * step(-0.1, 0.65, n @ unit(way))
        np.maximum(out, d * much, out=out)
    for l in beast.limbs:
        a, b, c, e = l.at
        for j in (1, 2):  # the point of the elbow, and of the joint below it, which it leans on
            tip = unit(l.at[j] - (l.at[j - 1] + l.at[j + 1]) / 2)
            spot(l.at[j] + tip * (.085 if j == 1 else .050), .085 if j == 1 else .060, 1.25 if j == 1 else 1.0, tip)
        spot(a + (b - a) * .5 + np.array([l.side * .12, .03, 0]), .12, .40, (l.side, .2, 0))
        for way, long in zip(l.toes, (.110, .100, .100)):
            spot(e + way * long * .95 + np.array([0, .012, 0]), .036, .9, way + np.array([0, .7, 0]))
        spot(e + np.array([0, .035, 0]) + l.ahead * .05, .06, .4, (0, 1, 0))
    under = step(0.35, 0.95, -n[:, 1]) * step(0.35, 0.5, p[:, 2]) * (1 - step(1.35, 1.5, p[:, 2])) * (np.abs(p[:, 0]) < 0.25) * (p[:, 1] > -0.30)
    out = np.maximum(out, under * 0.8)
    # The rims of its folds slide on one another.
    out = np.maximum(out, np.clip((beast.folds(p) - 0.0035) / 0.008, 0, 1) * 0.38)
    off, _ = beast.scar(p)
    out = np.maximum(out, np.exp(-(off / 0.010) ** 2))
    return np.minimum(out * (0.85 + 0.55 * noise(p, 13.0, 61)), 1) * (1 - beast.grown(p))


def body(h, beast):
    for k in range(FRAMES):
        h.bone(f"S{k}", (0, 0, LONG * k / (FRAMES - 1)))
    for l in beast.limbs:
        for j in range(3):
            h.bone(f"L{l.k}_{j}", l.at[j], l.axes[j])
        for j, way in enumerate(l.toes):
            h.bone(f"L{l.k}_d{j}", l.at[3], frame(-way, l.right))
    v, f = cut(beast.solid, (-0.48, -0.56, -0.16), (0.48, 0.42, 1.78), CELL, SKIN, "Hide")
    n = beast.faces(v)
    open_, rub, much, pull = openness(beast.solid, v, n), rubbed(beast, v, n), beast.grown(v), held(beast, v, f)
    # The hem along its flank is loose, and stirs.
    loose = step(-0.165, -0.235, v[:, 1]) * step(0.16, 0.20, np.abs(v[:, 0])) * np.maximum(0, 1 - (np.abs(v[:, 2] - 0.74) / 0.16) ** 2) * (np.abs(v[:, 0]) < 0.30)
    mine = np.array([max((int(n[1]) for n, w in q.items() if n[0] == "L" and w > 0.3), default=-1) for q in pull])[f]
    print("note triangles that join two limbs, which must be none:", int(((mine.max(1) != np.where(mine < 0, 9, mine).min(1)) & (mine.max(1) >= 0)).sum()))
    first = len(h.verts)
    for i in range(len(v)):
        h.vert(v[i], (float(open_[i]), float(much[i]) * 0.85, 0.1, 1.0 - 0.7 * float(loose[i])), pull[i], float(np.clip(rub[i], 0, 1)), n[i])
    for q in f:
        h.face([first + int(i) for i in q])


def flower(h, at, up, size, pull, tone, rng, blades):
    """Flat blades of mineral standing out of one spot, like a rose of ore."""
    side = up.cross(Vector((0.3, 0.2, 1.0))).normalized()
    fore = up.cross(side)
    spin = rng.random() * math.tau
    for b in range(blades):
        a, lean = spin + b * 2.4 + rng.uniform(-0.3, 0.3), 0.16 + 1.05 * math.sqrt(b / blades) + rng.uniform(-0.12, 0.12)
        out = side * math.cos(a) + fore * math.sin(a)
        way = (up * math.cos(lean) + out * math.sin(lean) + Vector((0, 0, 0.32))).normalized()
        wide = way.cross(out if abs(way.dot(out)) < 0.95 else side).normalized()
        thin = way.cross(wide).normalized()
        tall, half = size * rng.uniform(0.65, 1.15) * (1.0 - 0.25 * b / blades), size * rng.uniform(0.24, 0.40)
        foot, mid = at - up * size * 0.22, at + way * tall * rng.uniform(0.60, 0.80)
        q = [foot, mid + wide * half, mid + thin * half * 0.42, mid - wide * half * rng.uniform(0.7, 1.0), mid - thin * half * 0.42, at + way * tall]
        dark = (0.35, 0.75, 0.85, 0.75, 0.85, 1.0)
        ids = [h.vert(p, (d, 1.0, tone), pull) for p, d in zip(q, dark)]
        for k in range(4):
            i, j = ids[1 + k], ids[1 + (k + 1) % 4]
            h.face((ids[0], j, i), True)
            h.face((ids[5], i, j), True)


def crust(h, beast):
    """Ore along its back: a few great roses, many small ones crowded round them."""
    rng, put, tries = random.Random(41), [], 0
    skin = range(beast.skin)
    much = beast.grown(np.array([tuple(v) for v in h.verts[:beast.skin]], np.float32))
    while len(put) < 250 and tries < 90000:
        tries += 1
        i = rng.choice(skin)
        if rng.random() > much[i] ** 3 * 1.2 or h.face_way[i][1] < 0.25:
            continue
        p, up = h.verts[i], Vector(h.face_way[i])
        size = (0.012 + 0.034 * much[i] * rng.random() ** 2.0) * (1.7 if rng.random() < 0.10 else 1.0) * (0.55 + 0.45 * min(1.0, (1.62 - p.z) / 0.5))
        if any((p - q).length < (size + r) * 0.42 for q, r in put):
            continue
        put.append((p, size))
        flower(h, p, up, size, h.pull[i], rng.random() * 0.5, rng, rng.randint(4, 7))


def nails(h, beast):
    """A blunt plate of horn on the front of each toe, as an elephant has: worn flat by the floor, and no two the same."""
    rng = random.Random(9)
    for l in beast.limbs:
        for j, (way, long, wide) in enumerate(zip(l.toes, (.110, .100, .100), (.0315, .0300, .0295))):
            if (l.k, j) == (2, 1):
                continue  # torn off long ago
            tip = l.at[3] + way * long
            tip[1] = l.floor + wide * 0.80
            flat = unit(way - np.array([0, way[1], 0]))
            side, up = np.cross(flat, (0, 1.0, 0)), unit(np.array([0, 1.0, 0]) - flat * 0.45)
            size = wide * rng.uniform(0.66, 0.94), wide * rng.uniform(0.48, 0.70), wide * 0.34
            worn, askew = -rng.uniform(0.35, 0.85), rng.uniform(-0.35, 0.35)
            # It sits on the hide itself, wherever the folds have left that.
            line = (tip + up * wide * 0.15 + flat * np.linspace(0.0, wide * 2.2, 90)[:, None]).astype(np.float32)
            front = line[np.nonzero(beast.solid(line) < 0)[0][-1]]
            at, out, pull, rings = front - flat * wide * 0.17, np.cross(side, up), {f"L{l.k}_d{j}": 1.0}, []
            out = out * np.sign(out @ flat)
            for i in range(1, 6):
                lat = math.pi * i / 6
                ring = []
                for t in range(12):
                    a = -math.tau * t / 12
                    # Squarer than round, and cut off straight below where it wears.
                    c, u = [math.copysign(abs(v) ** 0.72, v) for v in (math.cos(a), math.sin(a))]
                    p = at + (side * c * size[0] + up * max(u, worn + askew * c) * size[1]) * math.sin(lat) ** 0.6 + out * -math.cos(lat) * size[2]
                    ring.append(h.vert(p, (0.92 if i > 2 else 0.5, 0.0, 0.62), pull))
                rings.append(ring)
            if np.dot(np.cross(side, up), out) > 0:
                rings = [list(reversed(r)) for r in rings]
            h.skin(rings)


def eyes(h, beast):
    """Seven points, set as if they had simply come up there."""
    for (at, up), (s, _, r) in zip(beast.eyes, EYES):
        at, pull, rings = Vector(at) - Vector(up) * r * 0.30, along_back(s), []
        for i in range(1, 6):
            lat = math.pi * i / 6
            rings.append([h.vert(at + Vector((math.sin(lat) * math.cos(-math.tau * t / 10), math.sin(lat) * math.sin(-math.tau * t / 10), -math.cos(lat))) * r, (1, 0, 1.0), pull) for t in range(10)])
        h.skin(rings)


def stalk(h, names, root, lengths, girth, sides, cuts, tone, soft, first, behind=False, bow=None, ridges=0.0):
    """A feeler straight out along -z: girth is (how far along, radius), and neighbouring bones share the skin round each joint."""
    whole = sum(lengths)
    joints = [sum(lengths[:k]) for k in range(1, len(lengths))]
    g = np.array(girth)
    for k, name in enumerate(names):
        if not behind:
            h.bone(name, (root[0], root[1], root[2] - sum(lengths[:k])))
    rings = []
    for i in range(cuts + 1):
        d = -first + (whole + first) * i / cuts
        pull = {names[0]: 1.0}
        for k, j in enumerate(joints):
            t = float(step(j - soft, j + soft, d))
            if t > 0:
                pull = {names[k]: 1 - t, names[k + 1]: t}
        r = float(np.interp(max(0.0, d / whole), g[:, 0], g[:, 1]))
        mid = Vector((root[0], root[1], root[2] + (d if behind else -d))) + (bow(d / whole) if bow else Vector())
        ring = []
        for t in range(sides):
            a = -math.tau * t / sides
            c, u = math.cos(a), math.sin(a)
            p = np.array([[c * 1.4 + tone * 40, u * 1.4, d * 5.0]], np.float32)
            ridge = math.sin(i * math.pi) if not ridges else ridges * (0.5 - (i % 2)) * (0.6 + 0.4 * u) * (1 + 0.8 * math.sin(i * 1.7 + k))
            q = r * (1 + 0.07 * float(noise(p, 1.0, 3)[0]) + ridge)
            ring.append(h.vert(mid + Vector((c * q, u * q * 1.08, 0)), (0.88, 0.0, tone), pull, 0.6 * float(step(0.40, 1.0, d / whole))))
        rings.append(ring)
    if not behind:
        rings.reverse()  # rings run back along +z, as the body's do
    h.skin(rings)


def hands(h, beast):
    """Two small careful hands under its throat, each with three fingers, one of them set against the others."""
    root, ways, lengths = HANDS
    for k, side in enumerate((1, -1)):
        m = np.array([side, 1, 1], float)
        at = [np.array(root) * m]
        for way, long in zip(ways, lengths):
            at.append(at[-1] + unit(way) * m * long)
        axes = [frame(at[j] - at[j + 1], (1, 0, 0)) for j in range(3)]
        for j in range(3):
            h.bone(f"A{k}_{j}", at[j], axes[j])
        a, b, c, e = at
        out, up, fore = axes[2][:, 0] * side, axes[2][:, 1], -axes[2][:, 2]

        def parts(p):
            palm = ball(p, c + fore * .030, (.024, .0165, .036), axes[2])
            fingers = [palm]
            for aside, dip, long in ((.35, -.05, .118), (-.10, .10, .138), (-.95, -.45, .098)):
                way = unit(fore + out * aside * .55 + up * dip)
                knee = c + fore * .040 + out * aside * .022 + way * long * .42 + up * .008
                tip = c + fore * .034 + out * aside * .026 * (1 if aside > -.5 else .4) + unit(fore + out * aside * .20 - up * .20) * long
                fingers.append(join(rod(p, c + fore * .030 + out * aside * .018, knee, [(0, .0115), (.8, .0092), (1, .0104)]), rod(p, knee, tip, [(0, .0104), (.3, .0085), (.8, .0082), (1, .0072)]), .006))
            hand = fingers[0]
            for f in fingers[1:]:
                hand = join(hand, f, .008)
            return rod(p, a, b, [(0, .044), (.3, .042), (.75, .029), (1, .028)]), rod(p, b, c, [(0, .028), (.2, .031), (.8, .0185), (1, .0185)]), hand

        def solid(p):
            p = p.astype(np.float32)
            d0, d1, d2 = parts(p)
            d = join(join(d0, d1, .035), d2, .016)
            for q0, q1, f in ((b, c, .55), (b, c, .74), (b, c, .86), (b, c, .95), (a, b, .55), (a, b, .75)):
                axis = unit(q1 - q0)
                q = p - (q0 + (q1 - q0) * f).astype(np.float32)
                u = q @ axis.astype(np.float32)
                d = d - lap(u + noise(p, 30.0, k) * .004, .0032, .014) * (1 - step(.03, .05, np.linalg.norm(q - u[:, None] * axis.astype(np.float32), axis=1))) * (np.abs(u) < .05)
            return d - noise(p, 60.0, 5 + k) * .0012

        lo, hi = np.min(at, 0) - .06, np.max(at, 0) + .06
        reach = fore * .10
        v, f = cut(solid, np.minimum(lo, lo + reach), np.maximum(hi, hi + reach), .0036, 1700, f"Hand{k}")
        n = beast.faces(v, .001, solid)
        d0, d1, d2 = parts(v)
        t1, t2 = step(-.022, .022, d0 - np.minimum(d1, d2)), step(-.014, .014, d1 - d2)
        open_ = openness(solid, v, n)
        shade = np.clip(beast.solid(v + n * .05) / .05, 0.25, 1)
        tips = step(.075, .115, (v - c) @ fore)
        first = len(h.verts)
        for i in range(len(v)):
            pull = {f"A{k}_0": 1 - t1[i], f"A{k}_1": t1[i] * (1 - t2[i]), f"A{k}_2": t1[i] * t2[i]}
            h.vert(v[i], (float(open_[i] * shade[i]), 0.0, 0.1, 1.0), pull, float(.25 + .55 * tips[i]) * float(t2[i] > .5), n[i])
        for q in f:
            h.face([first + int(i) for i in q])


def feelers(h):
    """The front has no face: it parts into a handful of heavy tapering arms, ringed like a worm."""
    rng = random.Random(5)
    for k in range(FEELERS):
        a = k * 2.399963
        r = FEELERS_OUT * math.sqrt((k + 0.4) / FEELERS)
        long = (0.40, 0.31, 0.36, 0.27, 0.38, 0.24, 0.33)[k]
        stalk(h, [f"F{k}_{j}" for j in range(3)], (r * math.cos(a), r * math.sin(a), 0.020), (long * 0.30, long * 0.33, long * 0.37),
              [(0, 0.0370), (0.12, 0.0330), (0.45, 0.0215), (0.8, 0.0125), (0.94, 0.0095), (0.985, 0.0065), (1.0, 0.0025)], 10, 40, rng.random() * 0.5, long * 0.13, 0.05, ridges=0.035)


def frayed(h):
    """Nor does the back of it end: a few dead threads trail from there, so that lying still it could be either way round."""
    for k, long in enumerate((0.27, 0.17, 0.22, 0.12)):
        a = k * 2.4 + 0.6
        out = Vector((math.cos(a), math.sin(a) * 0.3 + 0.55, 0))
        stalk(h, [f"S{FRAMES - 1}"], (0.010 * math.cos(a), 0.006 + 0.010 * math.sin(a), LONG - 0.03), (long,), [(0, 0.0230), (0.3, 0.0165), (0.8, 0.0090), (1.0, 0.0040)], 8, 16, 0.07 * k, 0.05, 0.03,
              behind=True, bow=lambda t, o=out, q=long: o * q * 0.38 * max(t, 0.0) ** 1.5, ridges=0.03)


def stitches(h, beast):
    """What closed the tear: six loops of brown wire, put in by a hand that was used to mending. Two have pulled out."""
    rng = random.Random(3)
    hide = BVHTree.FromPolygons(h.verts[:beast.skin], [f for f in h.faces if max(f) < beast.skin])
    for f in (0.10, 0.24, 0.37, 0.63, 0.78, 0.91):
        q = f * (len(TEAR) - 1)
        i = min(int(q), len(TEAR) - 2)
        at = TEAR[i] + (TEAR[i + 1] - TEAR[i]) * (q - i)
        at = beast.on_hide(at)
        up = beast.faces(at[None].astype(np.float32), .012)[0]
        cross = unit(np.cross(up, unit(TEAR[i + 1] - TEAR[i])) + rng.uniform(-0.25, 0.25) * unit(TEAR[i + 1] - TEAR[i]))
        rings = []
        for j in range(9):
            a = math.pi * (j / 8) * 1.24 - 0.12 * math.pi
            c = at + cross * math.cos(a) * 0.017
            c = np.array(hide.ray_cast(Vector(c + up * 0.04), Vector(-up))[0] or c) + up * (math.sin(a) * 0.0050 + 0.0010)
            near = int(np.argmin([(v - Vector(c)).length_squared for v in h.verts[:beast.skin]]))
            way = -cross * math.sin(a) + up * math.cos(a) * 0.6
            x = unit(np.cross(up, cross))
            y = np.cross(unit(way), x)
            rings.append([h.vert(c + (x * math.cos(t) + y * math.sin(t)) * 0.0028, (0.75, 0.62, 0.3), h.pull[near]) for t in (-math.tau * s / 5 for s in range(5))])
        h.skin(rings)


def build(h):
    me = bpy.data.meshes.new("Stalker")
    me.from_pydata([TO_BLENDER @ v for v in h.verts], [], h.faces)
    me.polygons.foreach_set("use_smooth", [not f for f in h.flat])
    paint = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    paint.data.foreach_set("color", [c for p in h.paint for c in (*p, 1.0)[:4]])
    me.color_attributes.active_color = paint
    one, two = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Rest")
    for l in me.loops:
        v = h.verts[l.vertex_index]
        one.data[l.index].uv, two.data[l.index].uv = (v.x, 1.0 - v.y), (v.z, 1.0 - h.rub[l.vertex_index])  # the exporter turns v over
    ways = np.zeros((len(me.loops), 3), np.float32)
    for l in me.loops:
        n = h.face_way[l.vertex_index]
        if n is not None:
            ways[l.index] = (n[0], -n[2], n[1])
    me.normals_split_custom_set(ways.tolist())  # one of no length is left as it was
    me.materials.append(bpy.data.materials.new("hide"))
    ob = bpy.data.objects.new("Stalker", me)
    bpy.context.scene.collection.objects.link(ob)
    arm = bpy.data.objects.new("Bones", bpy.data.armatures.new("Bones"))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (at, axes) in h.bones.items():
        b = arm.data.edit_bones.new(name)
        b.head, b.tail = TO_BLENDER @ at, TO_BLENDER @ (at + Vector((0, 0, -0.05)))
        turn = Matrix(axes.tolist()).to_4x4()
        b.matrix = Matrix.Translation(TO_BLENDER @ at) @ (TO_BLENDER @ turn @ TO_BLENDER.inverted()) @ b.matrix.to_3x3().to_4x4()
    bpy.ops.object.mode_set(mode="OBJECT")
    for name in h.bones:
        ob.vertex_groups.new(name=name)
    for i, pull in enumerate(h.pull):
        for name, w in pull.items():
            if w > 0.001:
                ob.vertex_groups[name].add([i], float(w), "REPLACE")
    ob.parent = arm
    ob.modifiers.new("bones", "ARMATURE").object = arm
    return sum(len(f) - 2 for f in h.faces)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--") + 1]
    start()
    hide, beast, count = Hide(), Beast(), []
    beast.eyes, lie = [], TEAR[:]
    TEAR[:] = [np.array([9.0, 0, 0]), np.array([9.0, 1, 0])]
    TEAR[:] = [beast.on_hide(q) for q in lie]
    beast.eyes = [beast.surface(s, deg) for s, deg, _ in EYES]
    body(hide, beast)
    beast.skin = len(hide.verts)
    count.append(f"body {len(hide.faces)}")
    for make in (lambda h: stitches(h, beast), lambda h: crust(h, beast), lambda h: eyes(h, beast), lambda h: hands(h, beast), lambda h: nails(h, beast), feelers, frayed):
        make(hide)
        count.append(str(sum(len(f) - 2 for f in hide.faces)))
    tris = build(hide)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_texcoords=True, export_vertex_color="NAME", export_vertex_color_name="Color", export_all_vertex_colors=False,
                              export_materials="EXPORT", export_yup=True, export_animations=False, export_skins=True, export_def_bones=False)
    print(f"wrote {out}: {tris} triangles, {len(hide.verts)} points, {len(hide.bones)} bones; running total {', '.join(count)}")
