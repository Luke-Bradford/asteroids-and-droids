"""The thing that came aboard with the ore: one skinned mesh and the loose bones that bend it.

blender --background --factory-startup --python tools/blender/stalker.py -- <out.glb>
Same axes as the rest: metres, x right, y up, forward -z. Its front is at the origin, the body lies
back along +z, and every limb and feeler is modelled straight out along -z from where it is
rooted. No bone has a parent: the game places each one itself (mill/stalker_model.gd), and reads
every length and root from where the bones lie here.
Bones: S0.. along the back; L<limb>_0..2 and its fingers L<limb>_d0..2; A<hand>_0..2; F<feeler>_0..2.
A point's colour, for kit/hide.gdshader: red, how open it is; green, how much mineral has grown on
it; blue, a number of its own up to a half, or one for an eye; alpha, how firmly it is held, none at
a loose hem. Its place at rest is in the two UVs.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

from shapes import TO_BLENDER, start  # noqa: E402

LONG, FRAMES = 1.66, 9
# How wide and how high the body is, from the front back: s, half width, half height.
GIRTH = [(0.0, 0.052, 0.046), (0.07, 0.076, 0.066), (0.18, 0.108, 0.092), (0.32, 0.150, 0.126), (0.45, 0.188, 0.156), (0.60, 0.176, 0.146),
         (0.76, 0.158, 0.132), (0.90, 0.166, 0.142), (1.02, 0.156, 0.134), (1.17, 0.112, 0.100), (1.32, 0.074, 0.068), (1.50, 0.040, 0.038), (1.66, 0.018, 0.018)]
WAISTS = (0.27, 0.565, 0.80, 1.09, 1.27, 1.43)
# Limbs: root x, y, s, the three lengths, and how stout.
LIMBS = [(0.118, 0.040, 0.43, (0.50, 0.74, 0.80), 1.0), (0.104, 0.026, 0.96, (0.54, 0.76, 0.70), 0.92)]
FEELERS, FEELERS_OUT = 7, 0.036
HANDS = (0.062, -0.050, 0.20, (0.17, 0.21, 0.15))


def span(table, s):
    for a, b in zip(table, table[1:]):
        if s <= b[0]:
            t = max(0.0, (s - a[0]) / (b[0] - a[0]))
            t = t * t * (3 - 2 * t) * 0.5 + t * 0.5
            return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return list(table[-1][1:])


class Hide:
    def __init__(self):
        self.verts, self.faces, self.flat, self.paint, self.rest, self.pull, self.bones = [], [], [], [], [], [], {}

    def bone(self, name, x, y, z):
        self.bones[name] = Vector((x, y, z))

    def vert(self, at, paint, pull):
        self.verts.append(at)
        self.paint.append(paint)
        self.pull.append(pull)
        return len(self.verts) - 1

    def face(self, ids, flat=False):
        self.faces.append(ids)
        self.flat.append(flat)

    def skin(self, rings):
        """Join rings of points, and close both ends to a point."""
        for a, b in zip(rings, rings[1:]):
            n = len(a)
            for t in range(n):
                self.face((a[t], a[(t + 1) % n], b[(t + 1) % n], b[t]))
        for ring, last in ((rings[0], False), (rings[-1], True)):
            mid = sum((self.verts[i] for i in ring), Vector()) / len(ring)
            c = self.vert(mid, self.paint[ring[0]], self.pull[ring[0]])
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


def back(s, a):
    """A point on the hide: a is the angle round from the right side, a quarter turn being straight up."""
    w, h = span(GIRTH, s)
    pinch = sum(math.exp(-((s - q) / 0.030) ** 2) for q in WAISTS)
    c, up = math.cos(a), math.sin(a)
    r = 1.0 - 0.25 * pinch * (0.55 + 0.45 * max(0.0, up * 0.5 + 0.5)) + 0.10 * max(0.0, up) ** 3 - 0.20 * max(0.0, -up) ** 2
    # Long cords under the skin, running back and slowly winding round, and nothing quite even.
    cord = noise.noise(Vector((c * 2.6 + s * 0.8, up * 2.6 - s * 0.5, s * 2.2 + 4.0)))
    lump = noise.noise(Vector((c * 1.1 + 9.0, up * 1.1, s * 6.5)))
    r += (0.5 - abs(cord) * 2.6) * 0.075 + lump * 0.12
    # Shoulders and haunches swell where the limbs root.
    for root in LIMBS:
        r += 0.17 * math.exp(-((s - root[2]) / 0.085) ** 2) * math.exp(-((abs(c) - 0.92) / 0.35) ** 2) * (1 if up > -0.6 else 0.4)
    # Under the flowers the hide itself is caked and knobbly.
    much = grown(s, a)
    cake = much * (0.004 + 0.022 * max(0.0, noise.noise(Vector((c * w * 42, up * h * 42, s * 42))) + 0.25)) if much > 0.05 else 0.0
    return Vector((c * (w * r + cake), up * (h * r + cake), s)), pinch


def grown(s, a):
    """How thickly the mineral has flowered there, 0 to 1: along the back, in patches, more to one side."""
    off = abs(math.atan2(math.sin(a - 1.72), math.cos(a - 1.72)))
    here = max(0.0, 1.0 - off / 1.25)
    patch = noise.noise(Vector((math.cos(a) * 1.2, 3.0, s * 4.6))) * 0.9 + 0.55
    ends = min(1.0, max(0.0, (s - 0.20) / 0.18)) * min(1.0, max(0.0, (1.50 - s) / 0.25))
    return min(1.0, max(0.0, here * 1.5 * patch + here * here * 0.35) * ends)


def body(h):
    for k in range(FRAMES):
        h.bone(f"S{k}", 0, 0, LONG * k / (FRAMES - 1))
    rings, n, cuts = [], 28, 104
    for i in range(cuts + 1):
        s = LONG * i / cuts
        ring = []
        for t in range(n):
            a = -math.tau * t / n
            p, pinch = back(s, a)
            low = max(0.0, -math.sin(a))
            ring.append(h.vert(p, (1.0 - 0.45 * low - 0.45 * min(1.0, pinch) * (1 - low), grown(s, a) * 0.85, 0.1), along_back(s)))
        rings.append(ring)
    h.skin(rings)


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


def crust(h):
    rng, put, tries = random.Random(41), [], 0
    while len(put) < 400 and tries < 60000:
        tries += 1
        s, a = rng.uniform(0.2, 1.6), rng.gauss(1.72, 0.42)
        much = grown(s, a)
        if rng.random() > much * much * much * 1.2:
            continue
        p, _ = back(s, a)
        size = (0.009 + 0.030 * much * rng.random() ** 2.2) * (1.6 if rng.random() < 0.08 else 1.0) * (0.55 + 0.45 * min(1.0, (1.62 - s) / 0.5))
        if any((p - q).length < (size + r) * 0.34 for q, r in put):
            continue
        put.append((p, size))
        u, v = back(s, a + 0.02)[0] - back(s, a - 0.02)[0], back(s + 0.01, a)[0] - back(s - 0.01, a)[0]
        up = v.cross(u).normalized()
        if up.dot(p - Vector((0, 0, s))) < 0:
            up = -up
        flower(h, p, up, size, along_back(s), rng.random() * 0.5, rng, rng.randint(4, 7))


def eyes(h):
    """Seven points, set as if they had simply come up there."""
    for s, deg, r in ((0.055, 62, 0.0080), (0.085, 148, 0.0066), (0.110, 24, 0.0094), (0.150, 118, 0.0108), (0.185, 44, 0.0070), (0.215, 160, 0.0090), (0.260, 76, 0.0076)):
        a = math.radians(deg)
        p, _ = back(s, a)
        up = (p - Vector((0, 0, s))).normalized()
        at, pull, rings = p - up * r * 0.1, along_back(s), []
        for i in range(1, 6):
            lat = math.pi * i / 6
            rings.append([h.vert(at + Vector((math.sin(lat) * math.cos(-math.tau * t / 10), math.sin(lat) * math.sin(-math.tau * t / 10), -math.cos(lat))) * r, (1, 0, 1.0), pull) for t in range(10)])
        h.skin(rings)


def stalk(h, names, root, lengths, girth, sides, cuts, tone, bow=None, soft=0.055, ropey=0.10, first=None, behind=False):
    """A limb straight out along -z: girth is (how far along, radius), and neighbouring bones share the skin round each joint."""
    whole = sum(lengths)
    joints = [sum(lengths[:k]) for k in range(1, len(lengths))]
    for k, name in enumerate(names):
        if not behind:
            h.bone(name, root[0], root[1], root[2] - sum(lengths[:k]))
    rings = []
    lead = first if first is not None else 0.0
    for i in range(cuts + 1):
        d = -lead + (whole + lead) * i / cuts
        pull = {names[0]: 1.0}
        for k, j in enumerate(joints):
            t = min(1.0, max(0.0, (d - j + soft) / (2 * soft)))
            t = t * t * (3 - 2 * t)
            if t > 0:
                pull = {names[k]: 1 - t, names[k + 1]: t}
        r = span([(g, q) for g, q in girth], max(0.0, d / whole))[0]
        mid = Vector((root[0], root[1], root[2] + (d if behind else -d))) + (bow(d / whole) if bow else Vector())
        ring = []
        for t in range(sides):
            a = -math.tau * t / sides
            c, u = math.cos(a), math.sin(a)
            q = r * (1 + ropey * 2.0 * noise.noise(Vector((c * 1.4 + tone * 40, u * 1.4, d * 5.0))) + ropey * (0.5 - abs(noise.noise(Vector((c * 2.2, u * 2.2 + tone * 9, d * 3.0)))) * 2.5))
            ring.append(h.vert(mid + Vector((c * q, u * q * 1.12, 0)), (0.95, 0.0, tone), pull))
        rings.append(ring)
    if not behind:
        rings.reverse()  # rings run back along +z, as the body's do
    h.skin(rings)
    return whole


def jointed(h, names, root, lengths, girths, sides, cuts, tone, bows=(0.0, 0.0, 0.0)):
    """A limb of separate bones, round at both ends, each buried in the next: it can fold right back on itself and never pinch."""
    at = 0.0
    for name, long, g, bow in zip(names, lengths, girths, bows):
        h.bone(name, root[0], root[1], root[2] - at)
        a, b = g[0][1], g[-1][1]
        rings = []
        for i in range(-4, cuts + 5):
            if i < 0:
                t = math.radians(90 * -i / 4.4)
                d, r = -a * math.sin(t), a * math.cos(t)
            elif i > cuts:
                t = math.radians(90 * (i - cuts) / 4.4)
                d, r = long + b * math.sin(t), b * math.cos(t)
            else:
                f = i / cuts
                f = f * f * (3 - 2 * f) * 0.6 + f * 0.4  # finer toward the ends, where the shape is
                d, r = long * f, span(g, f)[0]
            # No bone grows straight.
            f = min(1.0, max(0.0, d / long))
            rise, aside = bow * math.sin(f * math.pi), bow * 0.45 * math.sin(f * math.tau + tone * 20) * math.sin(f * math.pi)
            ring = []
            for t in range(sides):
                w = -math.tau * t / sides
                c, u = math.cos(w), math.sin(w)
                q = r * (1 + 0.10 * noise.noise(Vector((c * 1.4 + tone * 40, u * 1.4, (d + at) * 5.0))) + 0.12 * (0.4 - abs(noise.noise(Vector((c * 2.0, u * 2.0 + tone * 9, (d + at) * 2.4)))) * 2.0))
                ring.append(h.vert(Vector((root[0] + aside + c * q, root[1] + rise + u * q, root[2] - at - d)), (0.95, 0.0, tone), {name: 1.0}))
            rings.append(ring)
        rings.reverse()
        h.skin(rings)
        at += long
    return at


def limbs(h):
    rng = random.Random(7)
    for k in range(4):
        x, y, s, lengths, stout = LIMBS[k // 2]
        side = 1 if k % 2 == 0 else -1
        root = (side * x, y, s)
        # It carries itself on these all day: haunch, calf and forearm, thick where they pull and never thin.
        upper = [(0.0, 0.092), (0.12, 0.116), (0.32, 0.112), (0.55, 0.088), (0.78, 0.066), (0.92, 0.060), (1.0, 0.064)]
        mid = [(0.0, 0.064), (0.06, 0.064), (0.24, 0.088), (0.48, 0.076), (0.75, 0.052), (0.92, 0.044), (1.0, 0.048)]
        lower = [(0.0, 0.048), (0.05, 0.049), (0.22, 0.064), (0.46, 0.052), (0.75, 0.036), (0.90, 0.034), (1.0, 0.042)]
        g = [[(a, r * stout) for a, r in part] for part in (upper, mid, lower)]
        whole = jointed(h, [f"L{k}_{j}" for j in range(3)], root, lengths, g, 12, 18, 0.12 + 0.07 * k, (0.016, 0.034, 0.030))
        # Three broad fingers, laid along what they touch, each with a knuckle and a blunt end.
        for d, (long, thick) in enumerate(((0.200, 0.0290), (0.160, 0.0270), (0.140, 0.0260))):
            stalk(h, [f"L{k}_d{d}"], (root[0], root[1], s - whole), (long,), [(0, thick), (0.36, thick * 0.80), (0.42, thick * 1.02), (0.52, thick * 0.78), (0.90, thick * 0.52), (1.0, thick * 0.22)], 8, 14, 0.3, bow=lambda t: Vector((0, 0.017 * math.sin(min(max(t, 0.0), 1.0) * math.pi), 0)), ropey=0.05, first=0.006)
        # A little ore on the shoulder.
        for j in range(11):
            d = rng.uniform(0.02, 0.6)
            r = span(g[0], d)[0]
            a = rng.gauss(math.pi / 2, 0.8)
            up = Vector((math.cos(a), math.sin(a), 0))
            flower(h, Vector((root[0], root[1], s - d * lengths[0])) + up * r * 0.9, up, rng.uniform(0.007, 0.018), {f"L{k}_0": 1.0}, rng.random() * 0.5, rng, 4)


def hands(h):
    x, y, s, lengths = HANDS
    for k, side in enumerate((1, -1)):
        root, names = (side * x, y, s), [f"A{k}_{j}" for j in range(3)]
        jointed(h, names, root, lengths, [[(0, 0.030), (0.2, 0.031), (0.7, 0.019), (1.0, 0.021)], [(0, 0.020), (0.2, 0.021), (0.8, 0.012), (1.0, 0.014)], [(0, 0.0135), (0.12, 0.0105), (0.50, 0.0088), (0.58, 0.0100), (0.68, 0.0074), (1.0, 0.0024)]], 9, 12, 0.41)
        for turn, long in ((1.0, 0.13), (-1.15, 0.115)):
            # Two more fingers beside the last bone, bowed apart and closing at their ends.
            keep = dict(h.bones)
            stalk(h, [names[2]], (root[0], root[1], s - lengths[0] - lengths[1]), (long,), [(0, 0.0110), (0.45, 0.0088), (0.5, 0.0100), (0.6, 0.0074), (1.0, 0.0024)], 7, 11, 0.41, bow=lambda t, w=turn: Vector((0.030 * w * math.sin(t * math.pi * 0.9), -0.012 * t, 0)), ropey=0.05)
            h.bones = keep


def feelers(h):
    """The front has no face: it parts into a handful of heavy tapering arms."""
    rng = random.Random(5)
    for k in range(FEELERS):
        a = k * 2.399963
        r = FEELERS_OUT * math.sqrt((k + 0.4) / FEELERS)
        long = (0.40, 0.31, 0.36, 0.27, 0.38, 0.24, 0.33)[k]
        stalk(h, [f"F{k}_{j}" for j in range(3)], (r * math.cos(a), r * math.sin(a), 0.020), (long * 0.30, long * 0.33, long * 0.37), [(0, 0.0250), (0.12, 0.0225), (0.45, 0.0140), (0.8, 0.0068), (0.93, 0.0044), (1.0, 0.0018)], 10, 28, rng.random() * 0.5, soft=long * 0.13, ropey=0.05, first=0.05)


def flap(h, lines, thick, pulls, tone, bared=0.9):
    """Hanging skin: lines are rows of points from where it is rooted to its hem, running back; made two-sided and closed."""
    rings = []
    for line, pull in zip(lines, pulls):
        m, front, rear = len(line) - 1, [], []
        for j, c in enumerate(line):
            along = line[min(j + 1, m)] - line[max(j - 1, 0)]
            n = Vector((-along.y, along.x, 0)).normalized() * thick * (1.0 - 0.62 * j / m) * 0.5
            loose = 1.0 - (j / m) ** 1.5
            front.append((c + n, bared, loose))
            rear.append((c - n, bared, loose))
        rings.append([h.vert(p, (o * (0.55 + 0.45 * min(1.0, j / 3)), 0.0, tone, held), pull) for j, (p, o, held) in enumerate(front)]
                     + [h.vert(p, (o * (0.55 + 0.45 * min(1.0, j / 3)), 0.0, tone, held), pull) for j, (p, o, held) in reversed(list(enumerate(rear)))])
    h.skin(rings)


def torn(at, seed):
    """How much of its length is left to a hanging edge there: worn unevenly, with a few deep rents."""
    slow = noise.noise(Vector((at * 5.0, seed, 1.7)))
    rent = max(0.0, noise.noise(Vector((at * 12.0, seed, 5.1))) - 0.18) * 1.1
    return min(1.0, max(0.34, 0.88 + slow * 0.30 - rent))


def mantle(h):
    """Heavy loose skin off its back, down to just clear of the ground, parted where each limb comes out. It is what is seen first."""
    for side in (1, -1):
        for a, b, high, drop, wide in ((0.16, 0.395, 30, 0.225, 0.115), (0.475, 0.915, 38, 0.285, 0.170), (1.005, 1.45, 34, 0.215, 0.130)):
            lines, pulls, n = [], [], max(8, int((b - a) / 0.0060))
            for i in range(n + 1):
                f = i / n
                s = a + (b - a) * f
                turn = math.radians(high if side > 0 else 180 - high)
                root = back(s, turn)[0] * 0.94
                root.z = s
                ends = min(1.0, math.sin(math.pi * min(max(f, 0.0), 1.0)) * 1.9 + 0.22)
                long = torn(s, 3.0 * side + high) * ends * (1.0 - 0.45 * max(0.0, (s - 0.95) / 0.5))
                line = []
                for j in range(15):
                    t = j / 14
                    # Out over the flank, then straight down, gathering into folds as it goes.
                    fold = math.sin(s * 74.0 + 5.0 * noise.noise(Vector((s * 6.0, side, 0.0)))) * 0.013 * t * t + math.sin(s * 31.0 + side) * 0.020 * t
                    out = wide * (1.0 - (1.0 - min(1.0, t * 1.5)) ** 2.0) + fold
                    line.append(Vector((root.x + side * out * (0.45 + 0.55 * ends), root.y - drop * long * (0.25 * t + 0.75 * t * t) - 0.02 * t, s + 0.05 * t * t)))
                lines.append(line)
                pulls.append(along_back(s))
            flap(h, lines, 0.020, pulls, 0.16 if side > 0 else 0.23)


def rags(h):
    """The same skin under its upper limbs, torn to strips further out."""
    for k in range(4):
        x, y, s, lengths, _ = LIMBS[k // 2]
        side = 1 if k % 2 == 0 else -1
        at = 0.0
        for part, (a, b, drop) in enumerate(((0.10, 0.93, 0.120), (0.04, 0.62, 0.080))):
            long, lines, n = lengths[part], [], 64
            down = 1 if part == 0 else -1  # the first bone of a limb runs up and back, and hangs the other way over
            for i in range(n + 1):
                f = i / n
                d = at + long * (b + (a - b) * f)
                left = torn(d, 11.0 * k + part) * min(1.0, 0.12 + 2.2 * math.sin(math.pi * f)) * drop
                lines.append([Vector((side * x + 0.012 * t * math.sin(d * 40.0 + k), y + down * (0.018 + left * t), s - d + 0.05 * t * t)) for t in (j / 7 for j in range(8))])
            flap(h, lines, 0.015, [{f"L{k}_{part}": 1.0}] * len(lines), 0.12 + 0.07 * k)
            at += long


def frayed(h):
    """Nor does the back of it end: a few dead threads trail from there, so that lying still it could be either way round."""
    for k, long in enumerate((0.27, 0.17, 0.22, 0.12)):
        a = k * 2.4 + 0.6
        out = Vector((math.cos(a), math.sin(a) * 0.5 - 0.2, 0))
        stalk(h, [f"S{FRAMES - 1}"], (0.005 * math.cos(a), 0.005 * math.sin(a), LONG - 0.02), (long,), [(0, 0.0130), (0.3, 0.0095), (0.8, 0.0045), (1.0, 0.0016)], 7, 14, 0.07 * k, bow=lambda t, o=out, q=long: o * q * 0.38 * max(t, 0.0) ** 1.5, ropey=0.05, first=0.03, behind=True)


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
        one.data[l.index].uv, two.data[l.index].uv = (v.x, 1.0 - v.y), (v.z, 0.0)  # the exporter turns v over
    me.materials.append(bpy.data.materials.new("hide"))
    ob = bpy.data.objects.new("Stalker", me)
    bpy.context.scene.collection.objects.link(ob)
    arm = bpy.data.objects.new("Bones", bpy.data.armatures.new("Bones"))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, at in h.bones.items():
        b = arm.data.edit_bones.new(name)
        b.head, b.tail = TO_BLENDER @ at, TO_BLENDER @ (at + Vector((0, 0, -0.05)))
    bpy.ops.object.mode_set(mode="OBJECT")
    for name in h.bones:
        ob.vertex_groups.new(name=name)
    for i, pull in enumerate(h.pull):
        for name, w in pull.items():
            if w > 0.001:
                ob.vertex_groups[name].add([i], w, "REPLACE")
    ob.parent = arm
    ob.modifiers.new("bones", "ARMATURE").object = arm
    return sum(len(f) - 2 for f in h.faces)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--") + 1]
    start()
    hide = Hide()
    count = []
    for make in (body, crust, eyes, limbs, hands, feelers, mantle, rags, frayed):
        make(hide)
        count.append(f"{make.__name__} {sum(len(f) - 2 for f in hide.faces)}")
    tris = build(hide)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_texcoords=True, export_vertex_color="NAME", export_vertex_color_name="Color", export_all_vertex_colors=False,
                              export_materials="EXPORT", export_yup=True, export_animations=False, export_skins=True, export_def_bones=False)
    print(f"wrote {out}: {tris} triangles, {len(hide.verts)} points, {len(hide.bones)} bones; running total {', '.join(count)}")
