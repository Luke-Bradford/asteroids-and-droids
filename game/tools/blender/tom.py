"""Long Tom from outside: the shaft, the old dock half way along it, the torn end, the furnace house and the two wings that rid it of its heat.

blender --background --factory-startup --python-exit-code 1 --python tools/blender/tom.py -- <out.glb>
The game's axes, metres, y up, and the still point at 0, so every piece is hung at nought. What one walks in and takes hold of is yards.py and
pour.py: the coat lies on the outside of that to within a hand's breadth, and leaves every window and door of it open. Its look is
kit/tom.gdshader. Each corner carries: red, which part it is; green, soot; blue, how open to the sky; alpha, what the one lamp throws on it.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))

import hullbake  # noqa: E402
from hullkit import BIG, FINE, SMALL, Ship, chamfered, to_b  # noqa: E402
from tom_home import home  # noqa: E402

BAY, BAYS = 12.0, 8
WALL, POST, IN = 4.50, 4.30, 3.93  # the outside of a wall, the middle of a column, and how far a wall runs to either side
FOOT = -102.0
ROOF, KEEL, WIDE, DEEP = -108.7, -126.95, 21.0, 15.0  # the furnace house: its top, its underside, half of it in x and in z
PAINTED = -118.2  # above this it is painted, and below it is heat plate
PIT = (2.35, 2.75)  # the letting door in its floor: where, and half its width
SLIT = (-120.6, 1.8, 4.3)  # the long window they aimed by: its height, half of it up and half across
BOOM = Vector((-6.0, -113.0, 0))  # what the wings hang on
STAY = 1.75  # how far to either side of the leaves their stays go
LAMP = Vector((11.0, -138.4, 0.0))  # MillTom.LIGHTS
DOCK = -24.0
CLAD = {2: "lagging", 4: "worn", 5: "lagging", 7: "lagging"}  # by the number of the bay: which of the shut sides wear cloth, and which were left bare
CELL = 2.6  # no side of a face is longer: what lies on it is kept at its corners


class Tom(Ship):
    def __init__(self):
        super().__init__()
        self.stays = []
        self.place, self.turn = (lambda q: q), Matrix.Identity(3)

    def over(self, at, turn):
        """What comes next is told as another place has it: turned over, and hung there."""
        self.place, self.turn = (lambda q: at + turn @ Vector(q)), turn

    def put(self, v, f, mat, kind=BIG, uv=None, out=True):
        super().put([self.place(q) for q in v], f, mat, kind, uv, out)

    def flat(self, o, u, v, us, vs, mat, here=lambda a, b: True):
        """A flat plate cut in a grid: from `o`, along `u` and `v`, facing u x v. `here`: is the plate there at all, by the middle of a cell."""
        o, u, v = Vector(o), Vector(u), Vector(v)
        p = [o + u * a + v * b for b in vs for a in us]
        n, f, uv = len(us), [], []
        for j in range(len(vs) - 1):
            for i in range(n - 1):
                if here((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2):
                    q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    f.append(tuple(b * n + a for a, b in q))
                    uv.append([(vs[b], us[a]) for a, b in q])
        self.put(p, f, mat, BIG, uv, False)

    def pierced(self, o, u, v, w, h, hole, mat, thick=0.14):
        """A plate w by h about `o` with a hole in it, its outline [(u, v)] going round by the left, and the cut edge of that."""
        o, u, v = Vector(o), Vector(u), Vector(v)
        n = u.cross(v)
        out = []
        for a, b in hole:
            k = min(w / 2 / max(abs(a), 1e-6), h / 2 / max(abs(b), 1e-6))
            out.append((a * k, b * k))
        # The corners themselves, or the plate would be cut off there.
        for c in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)):
            k = min(range(len(out)), key=lambda i: math.dist(out[i], c))
            out[k] = c
        m = len(hole)
        P = lambda q, d: o + u * q[0] + v * q[1] + n * d
        # A ring close round the hole, and one half way: the shade at its lip is kept at the corners, and must not be smeared all over the plate.
        far = lambda f: [(b[0] + (a[0] - b[0]) * f(math.dist(a, b)), b[1] + (a[1] - b[1]) * f(math.dist(a, b))) for a, b in zip(out, hole)]
        rings = [out, far(lambda d: 0.55), far(lambda d: min(0.35, 0.45 / max(d, 1e-6))), hole]
        flat = [q for g in rings for q in g]
        faces = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(3) for i in range(m)]
        self.put([P(q, 0) for q in flat], faces, mat, BIG, [[(flat[j][1], flat[j][0]) for j in f] for f in faces], False)
        self.put([P(q, 0) for q in hole] + [P(q, -thick) for q in hole], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], "edge", SMALL, None, False)
        self.put([P(q, 0) for q in out] + [P(q, -thick) for q in out], [((i + 1) % m, i, m + i, m + (i + 1) % m) for i in range(m)], "edge", SMALL, None, False)

    def rim(self, o, u, v, outline, wide, deep, mat):
        """A frame standing up round a hole."""
        o, u, v = Vector(o), Vector(u), Vector(v)
        n, m = u.cross(v), len(outline)
        ring = lambda k, d: [o + u * a * (1 + k / max(math.hypot(a, b), 1e-6)) + v * b * (1 + k / max(math.hypot(a, b), 1e-6)) + n * d for a, b in outline]
        c = min(wide, deep) * 0.2
        rows = [ring(wide, 0), ring(wide, deep - c), ring(wide - c, deep), ring(c, deep), ring(0, deep - c), ring(0, 0)]  # no deeper: the cut edge of the plate begins there
        self.put([q for r in rows for q in r], [(a * m + i, a * m + (i + 1) % m, (a + 1) * m + (i + 1) % m, (a + 1) * m + i) for a in range(len(rows) - 1) for i in range(m)], mat, SMALL, None, False)

    def plug(self, a, b, r, mat, n=6):
        """A bolt's head, or anything else short and round."""
        a, b = Vector(a), Vector(b)
        way = b - a
        self.turned(a, way.normalized(), [(0.0, 0.0), (r, 0.0), (r, way.length * 0.8), (r * 0.8, way.length), (0.0, way.length)], mat, n, SMALL)

    def sheet(self, foot, along, up, out, wide, long, mat, r, steps=8, thick=0.05, curl=1.0, rag=0.4, back="torn", col=0.26, nick=0.05):
        """A piece of plate pulled in two: it stands at `foot`, and it did not break as a board does. It stretched, and buckled across as it was let go, tore
        in tongues between the frames that held it, and each tongue rolled over as it sprang back. Bare inside, where the paint was not.
        `col`: how wide what is drawn as one piece of it is; `nick`: how far its edge jumps from one to the next."""
        foot, along, up, out = Vector(foot), Vector(along).normalized(), Vector(up), Vector(out)
        many, rows_ = max(2, round(wide / col)), max(steps, round(long / 0.30))
        knots = lambda n, a, b: [r.uniform(a, b) for _ in range(n + 2)]

        def smooth(k, x):
            i = min(int(x), len(k) - 2)
            f = x - i
            return k[i] + (k[i + 1] - k[i]) * f * f * (3 - 2 * f)
        held = max(1, round(wide / 1.45))  # frames behind it: the plate tore upward from between them
        roll, bend_, phase, slack = knots(held * 2, -0.5, 2.6), knots(held, -0.12, 0.30), knots(held, 0.0, 2.2), knots(held, 0.10, 0.42)
        tips, dips, slant = knots(held * 2, -0.2, 1.0), knots(held, 0.25, 1.0), r.uniform(-1.0, 1.0) * min(0.9, wide * 0.35)
        ends = []
        for i in range(many + 1):
            u = i / many
            w = u * held
            near = abs(w - round(w)) * 2  # 0 at a frame, 1 half way between two
            notch = smooth(dips, w) * near ** 2.2 * rag * (1.7 if held > 1 else 0.7)
            ends.append(max(0.45, long + slant * (u - 0.5) + rag * smooth(tips, w * 2) - notch + r.uniform(-nick, nick)))
        grid = []
        for i in range(many + 1):
            u = i / many
            w, tall = u * held, ends[i]
            p, line = foot + along * (u - 0.5) * wide, []
            side = 0.0
            for k in range(rows_ + 1):
                t = k / rows_
                line.append(p + along * side)
                fold = math.sin((t * tall / 0.95 + smooth(phase, w)) * math.tau) * smooth(slack, w) * t * 1.5
                a = curl * (smooth(bend_, w) * t + max(0.0, (t - 0.55) / 0.45) ** 1.6 * smooth(roll, w * 2)) + fold * min(1.0, curl + 0.3)
                p = p + (up * math.cos(a) + out * math.sin(a)) * tall / rows_
                side += math.sin(t * 5 + smooth(phase, w) * 2) * 0.02 * t * wide / many
            grid.append(line)
        m = many + 1
        front = [grid[i][k] for k in range(rows_ + 1) for i in range(m)]
        # Which way it looks at each place, so that its back lies behind it however it rolls.
        look = []
        for k in range(rows_ + 1):
            for i in range(m):
                a = grid[min(i + 1, many)][k] - grid[max(i - 1, 0)][k]
                b = grid[i][min(k + 1, rows_)] - grid[i][max(k - 1, 0)]
                q = a.cross(b).normalized()
                look.append(q)
        if along.cross(up).dot(out) < 0:
            look = [-q for q in look]
        rear, top = [q - n * thick for q, n in zip(front, look)], len(front)
        q = [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for k in range(rows_) for i in range(many)]
        uv = [[(foot.y + b // m * long / rows_, wide * (b % m) / many) for b in f] for f in q]
        if along.cross(up).dot(out) < 0:
            q, uv = [f[::-1] for f in q], [f[::-1] for f in uv]
        self.put(front, q, mat, BIG, uv, False)
        self.put(rear, [f[::-1] for f in q], back, BIG, [f[::-1] for f in uv], False)
        rim = [(k * m, (k + 1) * m) for k in range(rows_)] + [((k + 1) * m + many, k * m + many) for k in range(rows_)] + [(rows_ * m + i, rows_ * m + i + 1) for i in range(many)]
        self.put(front + rear, [(a, b, top + b, top + a) for a, b in rim] + [(a, top + a, top + b, b) for a, b in rim], "steel", SMALL, None, False)
        return grid

    def tube(self, points, r, mat, n=None, kind=None, caps=True, r1=None):
        """A pipe is bent and not folded: each corner is taken in two halves. (Taken in one, a ring that is told by the way it goes next has no width.)"""
        p = [Vector(q) for q in points]
        if r > 0.11 or kind in (BIG, SMALL):
            out = [p[0]]
            for a, b, c in zip(p, p[1:], p[2:]):
                u, w = a - b, c - b
                if u.angle(w, math.pi) < math.radians(115):
                    d = min(r * 1.4, u.length * 0.3, w.length * 0.3)
                    out += [b + u.normalized() * d, b + w.normalized() * d]
                else:
                    out.append(b)
            p = [*out, p[-1]]
        super().tube(p, r, mat, n, kind, caps, r1)

    def quilt(self, o, t, up, n, w, h, r, mat="lagging", deep=0.12):
        """Cloth over wadding, laced down to the plate all round and stitched through in squares, so that it stands up between the stitches."""
        o, t, up, n = Vector(o), Vector(t), Vector(up), Vector(n)
        many, rows_ = max(1, round(w / 0.85)) * 3, max(1, round(h / 0.75)) * 3
        v = []
        for k in range(rows_ + 1):
            for i in range(many + 1):
                edge = i in (0, many) or k in (0, rows_)
                fat = 0.0 if edge else deep * ((0.45 if i % 3 == 0 or k % 3 == 0 else 1.0) + r.uniform(-0.10, 0.10))
                v.append(o + t * (i / many - 0.5) * w + up * (k / rows_ - 0.5) * h + n * fat)
        q = [(k * (many + 1) + i, k * (many + 1) + i + 1, (k + 1) * (many + 1) + i + 1, (k + 1) * (many + 1) + i) for k in range(rows_) for i in range(many)]
        if t.cross(up).dot(n) < 0:
            q = [f[::-1] for f in q]
        self.put(v, q, mat, BIG, None, False)

    def mesh(self, a, b, drop, r, cell=0.16):
        """Expanded metal that hangs from what is left of its frame: from `a` to `b`, `drop` down at most, and torn away along the foot of it."""
        a, b = Vector(a), Vector(b)
        n, m = max(3, round((b - a).length / cell)), max(3, round(drop / cell))
        gone = [m - r.randrange(0, max(1, m // 2) + 1) for _ in range(n + 1)]
        sway = [r.uniform(-0.10, 0.10) for _ in range(4)]
        P = lambda i, k: a.lerp(b, i / n) - UP * (k * cell + 0.10 * math.sin(i / n * math.pi)) + Vector((sway[0] * k * cell * math.sin(i * 0.7), 0, sway[1] * k * cell * 2 + 0.08 * math.sin(i * 1.1 + k * 0.4)))
        for i in range(n + 1):
            for k in range(gone[i]):
                self.wire(P(i, k), P(i, k + 1), 0.007, "edge")
                if i < n and k <= gone[i + 1]:
                    self.wire(P(i, k), P(i + 1, k), 0.007, "edge")


def rounded(w, h, r, n=6):
    """Once round by the left, from the right hand side up."""
    out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a + 90 * k / n)), cy + r * math.sin(math.radians(a + 90 * k / n))) for k in range(n + 1)]
    return out


def steps(a, b, most=CELL, also=()):
    """From a to b in even steps, and through whatever else is named."""
    at = sorted({a, b, *also})
    out = [at[0]]
    for p, q in zip(at, at[1:]):
        n = max(1, math.ceil((q - p) / most - 1e-6))
        out += [p + (q - p) * (k + 1) / n for k in range(n)]
    return out


SIDES = [(Vector((1, 0, 0)), Vector((0, 0, -1))), (Vector((0, 0, 1)), Vector((1, 0, 0))), (Vector((-1, 0, 0)), Vector((0, 0, 1))), (Vector((0, 0, -1)), Vector((-1, 0, 0)))]
UP = Vector((0, 1, 0))
WINDOW = rounded(4.5, 7.4, 1.6, 6)


def post(s, y0, y1):
    """The four columns over one bay: cased, with a splice where it is bolted to the next, and a doubling plate at the foot of it."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 4.40, sz * 4.40
            v = chamfered(-0.53, 0.53, -0.53, 0.53, 0.10)  # clear of the old column, which comes out to 4.88
            rows = [y0 + (y1 - y0) * k / 5 for k in range(6)]
            pts = [(x + a, y, z + b) for y in rows for a, b in v]
            girth = [0, 0.86, 1.0, 1.86, 2.0, 2.86, 3.0, 3.86, 4.0]
            s.put(pts, [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(5) for i in range(8)], "post", SMALL,
                  [[(rows[k], girth[i]), (rows[k], girth[i + 1]), (rows[k + 1], girth[i + 1]), (rows[k + 1], girth[i])] for k in range(5) for i in range(8)])


def splice(s, y, heavy, r):
    """Where one bay is bolted to the next: a flange on each column with its bolts, and a belt between them."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z, w = sx * 4.42, sz * 4.42, 0.94 if heavy else 0.88
            rows = [(-1.25, 0.50), (-0.66, 0.79), (0.66, 0.79), (1.25, 0.50)]
            pts = [(x + a, y + h, z + b) for h, e in rows for a, b in chamfered(-e, e, -e, e, e * 0.16)]
            s.put(pts, [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(3) for i in range(8)], "post", SMALL)
            for d in (-1, 1):
                s.box(x - w, x + w, y + d * 0.03, y + d * 0.17, z - w, z + w, "frame", 0.05, SMALL)
                for k in range(4):  # webs from the flange back to the column
                    ox, oz = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
                    if ox * sx < 0 or oz * sz < 0:
                        continue
                    for off in (-0.3, 0.3):
                        a = Vector((x + ox * 0.77 + abs(oz) * off, y + d * 0.17, z + oz * 0.77 + abs(ox) * off))
                        s.slab([a, a + Vector((ox, 0, oz)) * (w - 0.80), a + UP * d * 0.46], 0.04, "frame", SMALL)
            for k in range(3):
                for e in (-0.55, 0.0, 0.55):
                    q = [(sx * (w - 0.07), e), (e, sz * (w - 0.07))][k % 2] if k < 2 else None
                    if q:
                        s.plug((x + q[0], y - 0.24, z + q[1]), (x + q[0], y + 0.24, z + q[1]), 0.045, "steel", 6)
    for n, t in SIDES:
        a, b = n * (WALL + 0.16) - t * IN + UP * y, n * (WALL + 0.16) + t * IN + UP * y
        high = 1.06 if heavy else 0.96  # the plates stop 0.45 short of the joint, above and below: with less than this the sun came in along the sills
        s.beam(a, b, high, 0.34, "girder", SMALL, n)
        s.beam(a + UP * (high / 2 - 0.04) + n * 0.24, b + UP * (high / 2 - 0.04) + n * 0.24, 0.08, 0.22, "girder", SMALL, n)
        s.beam(a - UP * (high / 2 - 0.04) + n * 0.24, b - UP * (high / 2 - 0.04) + n * 0.24, 0.08, 0.22, "girder", SMALL, n)
        for k in range(5):
            q = n * (WALL + 0.40) + t * (-3.0 + 1.5 * k) + UP * y
            s.slab([q - UP * high * 0.42 - n * 0.1, q + UP * high * 0.42 - n * 0.1, q + UP * high * 0.42 + n * 0.17, q - UP * high * 0.42 + n * 0.17], 0.04, "girder", SMALL)


def lit_wall(s, k, y, state, r):
    """A side the sun comes in by. The window's own fins are the bay's; out here are its frame, the runners of its shutter, and the shutter if it
    is down. `state`: how far down, 0 to 1; or "blank", plated over."""
    n, t = SIDES[k]
    o = n * (WALL + 0.12) + UP * y
    s.pierced(o, t, UP, IN * 2, BAY - 0.9, WINDOW, "works" if k % 2 == 0 else "crew")
    s.rim(o, t, UP, WINDOW, 0.20, 0.20, "frame")
    for e in (-1, 1):
        s.beam(o + t * e * 2.72 - UP * 4.6 + n * 0.12, o + t * e * 2.72 + UP * 4.9 + n * 0.12, 0.16, 0.24, "frame", SMALL, n)
    a, b = o - t * 2.86 + UP * 4.72, o + t * 2.86 + UP * 4.72
    s.tube([a + n * 0.34, b + n * 0.34], 0.33, "stores", 12, SMALL)  # the shutter's roll
    for e in (a, b):
        s.beam(e, e + n * 0.70, 0.12, 0.80, "frame", SMALL)
    if state == "blank":
        s.flat(o + n * 0.70 - t * 2.75 - UP * 4.05, t, UP, steps(0, 5.5), steps(0, 8.1), "worn")
        s.beam(o + n * 0.62 - t * 2.75 - UP * 4.05, o + n * 0.62 + t * 2.75 - UP * 4.05, 0.16, 0.16, "edge", SMALL, n)
        for e in (-1, 1):
            s.beam(o + n * 0.62 + t * e * 2.75 - UP * 4.05, o + n * 0.62 + t * e * 2.75 + UP * 4.05, 0.16, 0.16, "edge", SMALL, n)
            for j in range(9):
                s.plug(o + n * 0.70 + t * e * 2.62 + UP * (j - 4) * 0.95, o + n * 0.76 + t * e * 2.62 + UP * (j - 4) * 0.95, 0.05, "steel")
    elif state:
        many = int(8.6 * state / 0.34)
        slip = r.uniform(-0.03, 0.03)
        for j in range(many):
            q = o + n * 0.60 + UP * (4.40 - j * 0.34)
            s.beam(q - t * 2.62 - UP * slip * j / many, q + t * 2.62 + UP * slip * j / many, 0.31, 0.06, "stores", SMALL, n)
        q = o + n * 0.60 + UP * (4.40 - many * 0.34)
        s.beam(q - t * 2.70, q + t * 2.70, 0.16, 0.14, "girder", SMALL, n)


def shut_wall(s, k, y, r):
    """A side with the pipes behind it: plate, a cross of flat bar, and a hatch to get at them."""
    n, t = SIDES[k]
    o = n * (WALL + 0.08) + UP * y
    s.flat(o - t * IN - UP * (BAY / 2 - 0.45), t, UP, steps(0, IN * 2), steps(0, BAY - 0.9), CLAD.get(round(-y / BAY), "works"))
    for e in (-1, 1):
        for f in (-1, 1):
            a, b = o + t * e * 3.5 + UP * f * 5.1 + n * 0.10, o + n * 0.10 + UP * f * 0.5 + t * e * 0.4
            s.beam(a, b, 0.34, 0.07, "girder", SMALL, n)
            s.slab([a - t * e * 0.0 + UP * f * 0.25, a - t * e * 0.95 + UP * f * 0.25, a - t * e * 0.2 - UP * f * 0.85, a + t * e * 0.15 - UP * f * 0.85], 0.06, "girder", SMALL)
    s.turned(o + n * 0.02, n, [(0.0, 0.16), (0.62, 0.16), (0.70, 0.10), (0.70, 0.0)][::-1], "girder", 24, SMALL)
    if r.random() < 0.6:
        h = o + t * r.choice((-1, 1)) * 2.2 + UP * r.uniform(-1.2, 1.2)
        s.slab([h - t * 0.55 - UP * 0.8 + n * 0.08, h + t * 0.55 - UP * 0.8 + n * 0.08, h + t * 0.55 + UP * 0.8 + n * 0.08, h - t * 0.55 + UP * 0.8 + n * 0.08], 0.10, "door", SMALL)
        s.wire(h + t * 0.35 - UP * 0.3 + n * 0.2, h + t * 0.35 + UP * 0.3 + n * 0.2, 0.025, "rail")


def shaft(s, r):
    s.on("Shaft")
    # Shutters, bay by bay from the still point out: one each for +x and -x. Those that were working when it froze are as they were left.
    left = [(0, 0.22), (0, 0), (0.55, 0), (0, "blank"), (0, 0.16), (0.34, 0), (0, 1.0), (0.12, 0)]
    for k in range(BAYS):
        y = -BAY * (k + 1.0)
        post(s, y - BAY / 2, y + BAY / 2)
        for side in range(4):
            if side % 2 == 0:
                lit_wall(s, side, y, left[k][side // 2], r)
            elif (k % 2 == 1) == (side == 1):
                if side == 1 and k == 1:
                    continue  # the dock is there
                lit_wall(s, side, y, 0.0 if r.random() < 0.7 else 0.3, r)
            else:
                shut_wall(s, side, y, r)
    for k in range(BAYS + 1):
        splice(s, -BAY * (k + 0.5), k % 3 == 1, r)
        for side, n in ((0, 1), (2, -1)):
            s.sign(str(k + 1), (n * (WALL + 0.14), y - 4.55, n * 2.85), (0, 0, -n), UP, 1.0)
    # Down the +z side a pair of rails, and on them the car that took the bars up to the dock. It is where it stopped, half way, with bars in it.
    top, low, z = DOCK - 5.0, FOOT - 0.6, 5.62
    for x in (-2.95, 2.95):
        s.beam((x, top, z), (x, low, z), 0.10, 0.44, "girder", SMALL, Vector((0, 0, 1)))
        s.beam((x, top, z + 0.22), (x, low, z + 0.22), 0.30, 0.06, "steel", SMALL, Vector((0, 0, 1)))
        for k in range(25):
            y = top - 0.6 - k * (top - low - 1.2) / 24
            s.beam((x, y, 4.55), (x, y, z), 0.24, 0.24, "frame", SMALL)
    car(s, -68.0, r)
    # The mains, down the -z side in a trough with its lids on, but for two.
    for x in (3.15,):
        for k in range(24):
            y0 = -31.0 - k * 2.95
            s.box(x - 0.36, x + 0.36, y0 - 2.88, y0, -5.30, -4.62, "stores" if k not in (7, 15) else "guts", 0.05, SMALL)
            if k in (7, 15):
                for e in (-0.2, 0.0, 0.2):
                    s.tube([(x + e, y0, -5.34), (x + e, y0 - 2.9, -5.34)], 0.08, "rubber", 6, SMALL)
        s.box(x - 0.8, x + 0.6, -31.2, -29.0, -5.6, -4.6, "stores", 0.08, SMALL)
        s.box(x - 0.6, x + 0.6, -103.4, -101.5, -5.7, -4.6, "stores", 0.08, SMALL)
    # A way down for hands: rungs from the dock to the house, in the corner by the mains.
    s.ladder((-3.2, -30.6, -4.75), (-3.2, FOOT, -4.75), (0, 0, -1))


def car(s, y, r):
    """The car: a floor and a head, four posts, shoes round the rails, and six bars chained down in it."""
    w, z0, z1, h = 3.55, 6.0, 8.9, 4.4
    for q in (0.0, h):
        for x in (-w, w):
            s.beam((x, y + q, z0), (x, y + q, z1), 0.34, 0.26, "ochre", SMALL)
        for z in (z0, (z0 + z1) / 2, z1):
            s.beam((-w, y + q, z), (w, y + q, z), 0.30, 0.20, "ochre", SMALL)
    s.box(-w, w, y + 0.14, y + 0.20, z0, z1, "worn", 0, SMALL)
    for x in (-w, w):
        for z in (z0, z1):
            s.beam((x, y, z), (x, y + h, z), 0.24, 0.24, "ochre", SMALL)
        s.beam((x, y, z0), (x, y + h, z1), 0.14, 0.08, "ochre", SMALL)
        for q in (0.4, h - 0.4):
            s.box(math.copysign(2.55, x), math.copysign(3.35, x), y + q - 0.4, y + q + 0.4, 5.70, 6.15, "steel", 0.08, SMALL)
    for i in range(3):
        for j in range(2):
            bar(s, (0, y + 0.46 + j * 0.50, 6.75 + i * 0.72 + r.uniform(-0.04, 0.04)), Vector((1, 0, 0)), 5.6)
    for x in (-1.7, 1.7):
        s.wire((x, y + 0.2, 6.3), (x, y + 1.32, 6.55), 0.03, "steel")
        s.wire((x, y + 1.32, 6.55), (x, y + 1.32, 8.4), 0.03, "steel")
        s.wire((x, y + 1.32, 8.4), (x, y + 0.2, 8.7), 0.03, "steel")
    # Two ropes up to the wheels under the dock.
    for x in (-1.4, 1.4):
        s.wire((x, y + h + 0.1, 7.4), (x, DOCK - 5.6, 7.4), 0.045, "rope")
        s.plug((x, y + h, 7.4), (x, y + h + 0.5, 7.4), 0.16, "steel", 10)
        s.turned((x - 0.12, DOCK - 5.2, 7.0), (1, 0, 0), [(0.0, 0.0), (0.46, 0.0), (0.38, 0.12), (0.46, 0.24), (0.0, 0.24)], "steel", 24, SMALL)
        s.beam((x, DOCK - 5.2, 6.98), (x, DOCK - 4.4, 5.0), 0.46, 0.30, "frame", SMALL)


def bar(s, at, way, long, w=0.46):
    """What they made: a long loaf of steel with its sides drawn in, to leave the mould."""
    at, way = Vector(at), Vector(way)
    t = way.cross(UP).normalized()
    v = [at + way * e * (long / 2 - d) + t * a * q + UP * b for e, d in ((-1, 0.0), (1, 0.0)) for a, b, q in ((-1, -w / 2, w * 0.5), (1, -w / 2, w * 0.5), (1, w * 0.42, w * 0.38), (-1, w * 0.42, w * 0.38))]
    s.put(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "ingot", SMALL)


def dock(s, r):
    """Where the ships used to lie: the one place on it that did not move, until it broke and the still point went elsewhere. A frame right round the
    shaft, a throat out to either side with a flange as wide as a hold's hatch, a cabin for whoever had the watch, and the gas that steadied it."""
    s.on("Dock")
    y = DOCK
    R = 8.6
    ring = [(R * math.cos(math.radians(22.5 + 45 * k)), R * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    for q in (y - 3.6, y + 3.6):
        for k in range(8):
            a, b = ring[k], ring[(k + 1) % 8]
            s.beam((a[0], q, a[1]), (b[0], q, b[1]), 0.42, 0.34, "girder", SMALL)
            s.box(a[0] - 0.36, a[0] + 0.36, q - 0.32, q + 0.32, a[1] - 0.36, a[1] + 0.36, "frame", 0.08, SMALL)
        for sx in (-1, 1):
            for sz in (-1, 1):
                for a in ring:
                    if a[0] * sx > 0 and a[1] * sz > 0:
                        s.beam((sx * 4.7, q, sz * 4.7), (a[0], q, a[1]), 0.30, 0.26, "girder", SMALL)
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        s.tube([(a[0], y - 3.6, a[1]), (a[0], y + 3.6, a[1])], 0.17, "girder", 8, SMALL)
        if k not in (0, 4):
            s.tube([(a[0], y - 3.6, a[1]), (b[0], y + 3.6, b[1])], 0.09, "girder", 6, SMALL)
    # A deck of open bars on the lower ring, but for the way down past it on +z, and a rail round that.
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        if k in (1, 5):
            continue
        q = y - 3.38
        s.slab([(a[0], q, a[1]), (b[0], q, b[1]), (b[0] * 0.62, q, b[1] * 0.62), (a[0] * 0.62, q, a[1] * 0.62)], 0.07, "grate", SMALL)
        s.rail([(a[0], q, a[1]), (b[0], q, b[1])])
    for sz in (-1, 1):
        n, t = Vector((0, 0, sz)), Vector((sz, 0, 0))
        o = Vector((0, y, sz * (WALL + 0.12)))
        hole = [(2.15 * math.cos(q), 2.15 * math.sin(q)) for q in (k * math.tau / 40 for k in range(40))]
        s.pierced(o, t, UP, IN * 2, BAY - 0.9, hole, "crew")
        m = o.copy()
        m.z = sz * 4.4
        s.turned(m, n, [(2.55, 0.0), (2.55, 3.3), (3.05, 3.4), (3.05, 3.95), (2.95, 4.05), (2.45, 4.05), (2.45, 3.9), (2.15, 3.9), (2.15, 0.0)], "crew", 48, BIG)
        for k in range(8):  # webs along the throat
            a = k * math.tau / 8 + 0.2
            d = t * math.cos(a) + UP * math.sin(a)
            s.slab([m + d * 2.55 + n * 0.2, m + d * 3.0 + n * 0.2, m + d * 3.0 + n * 3.4, m + d * 2.55 + n * 3.4], 0.09, "frame", SMALL)
        for k in range(16):  # what took hold of a ship
            a = (k + 0.5) * math.tau / 16
            d = t * math.cos(a) + UP * math.sin(a)
            e = n.cross(d)
            c = m + d * 2.72 + n * 4.05
            s.slab([c - e * 0.13, c + e * 0.13, c + e * 0.13 + n * 0.26 - d * 0.06, c - e * 0.13 + n * 0.26 - d * 0.06], 0.20, "steel", SMALL)
        for k in range(3):  # three leaves to bring it in true
            a = math.radians(90 + 120 * k)
            d = t * math.cos(a) + UP * math.sin(a)
            e = n.cross(d)
            c = m + d * 3.0 + n * 3.6
            if sz < 0 and k == 1:
                c, d = c, (d * 0.7 - n * 0.7).normalized()  # and that one somebody hit
            s.slab([c - e * 1.0, c + e * 1.0, c + e * 0.55 + n * 1.9 + d * 0.75, c - e * 0.55 + n * 1.9 + d * 0.75], 0.10, "ochre", SMALL)
            s.beam(c - n * 1.2 + d * 0.1, c + n * 1.2 + d * 0.62, 0.16, 0.20, "frame", SMALL)
        if sz > 0:  # its door: a dish, and a wheel on it
            s.turned(m + n * 2.6, n, [(2.16, 0.0), (2.10, 0.20), (1.5, 0.46), (0.8, 0.60), (0.0, 0.64)], "door", 40, BIG)
            for k in range(6):
                a = k * math.tau / 6
                d = t * math.cos(a) + UP * math.sin(a)
                s.beam(m + n * 3.14 + d * 0.15, m + n * 2.86 + d * 1.95, 0.16, 0.16, "frame", SMALL)
            s.ring(m + n * 3.36, n, 0.55, 0.07, 0.07, "rail", 24)
        else:
            s.turned(m + n * 0.4, n, [(2.16, -0.02), (2.16, 0.0), (0.0, 0.06)], "guts", 32, BIG)
            s.turned(m + n * 0.46, n, [(1.0, 0.0), (1.0, 0.12), (0.9, 0.18), (0.0, 0.18)], "door", 24, SMALL)
    # The cabin, in the corner of the frame, with a door on the deck and a strip of glass on two sides.
    c = Vector((6.6, y - 3.3, -6.6))
    s.box(c.x - 1.9, c.x + 1.9, c.y, c.y + 3.0, c.z - 1.9, c.z + 1.9, "crew", 0.18, BIG)
    s.box(c.x - 2.05, c.x + 2.05, c.y + 2.98, c.y + 3.14, c.z - 2.05, c.z + 2.05, "frame", 0.05, SMALL)
    for q in range(3):
        s.box(c.x + 1.86, c.x + 1.93, c.y + 1.15, c.y + 2.2, c.z - 1.55 + q * 1.06, c.z - 0.62 + q * 1.06, "glass", 0.02, SMALL)
        s.box(c.x - 1.55 + q * 1.06, c.x - 0.62 + q * 1.06, c.y + 1.15, c.y + 2.2, c.z - 1.93, c.z - 1.86, "glass", 0.02, SMALL)
    s.box(c.x + 1.88, c.x + 2.0, c.y + 2.22, c.y + 2.34, c.z - 1.7, c.z + 1.7, "frame", 0.02, SMALL)
    s.box(c.x + 1.88, c.x + 2.0, c.y + 1.02, c.y + 1.13, c.z - 1.7, c.z + 1.7, "frame", 0.02, SMALL)
    s.door(c + Vector((-0.4, 0, 1.9)), (0, 0, 1), "door", False)
    # Bottles of gas in two of the other corners, strapped in a frame, and from each its pipe to a pair of small bells that kept it from wandering.
    for sx, sz in ((-1, -1), (-1, 1)):
        for k in range(4):
            x, z = sx * (6.1 + (k % 2) * 1.15), sz * (6.1 + (k // 2) * 1.15)
            s.turned((x, y - 3.1, z), UP, [(0.0, 0.0), (0.30, 0.06), (0.50, 0.30), (0.50, 4.6), (0.30, 4.86), (0.10, 4.95), (0.10, 5.2), (0.0, 5.2)], "lagging" if sz < 0 else "crew", 16, SMALL)
            s.tube([(x, y + 2.1, z), (x, y + 2.45, z), (sx * 6.7, y + 2.45, sz * 6.7)], 0.05, "steel", 5, SMALL)
        for q in (-2.0, 0.6):
            s.box(sx * 6.7 - 1.3, sx * 6.7 + 1.3, y + q, y + q + 0.16, sz * 6.7 - 1.3, sz * 6.7 + 1.3, "frame", 0.03, SMALL)
        s.tube([(sx * 6.7, y + 2.45, sz * 6.7), (sx * 8.6, y + 2.45, sz * 6.7), (sx * 8.6, y + 3.4, sz * 6.7)], 0.07, "steel", 6, SMALL)
        s.box(sx * 8.6 - 0.35, sx * 8.6 + 0.35, y + 3.3, y + 4.0, sz * 6.7 - 0.35, sz * 6.7 + 0.35, "frame", 0.06, SMALL)
        for d in (-1, 1):
            s.turned((sx * 8.6, y + 3.65, sz * 6.7 + d * 0.3), (0, 0, d), [(0.10, 0.0), (0.12, 0.10), (0.30, 0.62), (0.27, 0.62), (0.06, 0.1)], "bell", 16, SMALL)
    for n in (1, -1):
        s.sign("DOCK", (n * 8.52, y + 2.6, 0), (0, 0, -n), UP, 1.0)
        s.slab([(n * 8.4, y + 1.95, -2.6), (n * 8.4, y + 1.95, 2.6), (n * 8.4, y + 3.25, 2.6), (n * 8.4, y + 3.25, -2.6)], 0.08, "crew", SMALL)
    # A boom that handed cargo across. It took the shock when the shaft parted, and hangs by one pin.
    a = Vector((-8.4, y + 3.9, 3.0))
    b, c = a + Vector((-1.6, 5.2, 7.0)), a + Vector((-3.0, 1.4, 14.5))
    s.box(a.x - 0.7, a.x + 0.7, y + 3.4, y + 4.4, a.z - 0.7, a.z + 0.7, "frame", 0.10, SMALL)
    s.lattice(a, b, 0.95, "ochre", 0.07, 0.035)
    s.lattice(b, c, 0.95, "ochre", 0.07, 0.035, wide1=0.6)
    s.box(b.x - 0.5, b.x + 0.5, b.y - 0.5, b.y + 0.5, b.z - 0.5, b.z + 0.5, "frame", 0.12, SMALL)
    s.box(c.x - 0.45, c.x + 0.45, c.y - 0.7, c.y + 0.3, c.z - 0.45, c.z + 0.45, "steel", 0.10, SMALL)


def still(s, r):
    """The bay with the still point in it. Its two rings are yards.py's: here are only its two sides, its columns and its belts."""
    s.on("End")
    post(s, -6.0, 6.0)
    splice(s, 6.0, True, r)
    hole = [(1.66 * math.cos(q), 1.66 * math.sin(q)) for q in (k * math.tau / 40 for k in range(40))]
    for k in (0, 2):
        n, t = SIDES[k]
        o = n * (WALL + 0.12)
        s.pierced(o, t, UP, IN * 2, BAY - 0.9, hole, "crew")
        s.rim(o, t, UP, hole, 0.26, 0.24, "frame")
        for q in range(16):
            a = q * math.tau / 16
            d = t * math.cos(a) + UP * math.sin(a)
            s.plug(o + d * 1.79 + n * 0.22, o + d * 1.79 + n * 0.30, 0.045, "steel")
        for q in (-4.0, 4.0):
            s.beam(o - t * 3.7 + UP * q + n * 0.10, o + t * 3.7 + UP * q + n * 0.10, 0.26, 0.18, "girder", SMALL, n)
        for e in (-1, 1):  # grips, for whoever comes in from outside
            for q in range(5):
                a = o + t * e * 2.75 + UP * (q * 0.62 - 1.25)
                s.wire(a - t * 0.22 + n * 0.13, a + t * 0.22 + n * 0.13, 0.022, "rail")
                for f in (-0.22, 0.22):
                    s.wire(a + t * f, a + t * f + n * 0.13, 0.022, "rail")


def torn(s, r):
    """Where the shaft parted. Steel that is pulled in two draws thin first and lets go last at its corners; plate tears along its welds."""
    s.on("End")
    y = 6.0
    tall = random.Random(4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            h = 9.0 * tall.uniform(0.35, 1.0)
            tall.uniform(0, 1), tall.uniform(0, 1)
            x, z = sx * 4.40, sz * 4.40
            for (ox, oz), long in (((sx, 0), h), ((0, sz), h * r.uniform(0.70, 0.95)), ((-sx, 0), h * r.uniform(0.6, 0.9)), ((0, -sz), h * r.uniform(0.6, 0.9))):
                along = Vector((abs(oz), 0, abs(ox)))
                s.sheet((x + ox * 0.48, y + 0.2, z + oz * 0.48), along, UP, (ox, 0, oz), 0.95, long, "post", r, 8, 0.07, 0.35, 0.45)
            for k in range(5):  # the bars inside it, that held longest
                a = Vector((x + r.uniform(-0.3, 0.3), y + h * 0.55, z + r.uniform(-0.3, 0.3)))
                b = a + Vector((r.uniform(-0.1, 0.1), h * 0.45 + r.uniform(0.1, 0.5), r.uniform(-0.1, 0.1)))
                c = b + Vector((r.uniform(-0.35, 0.35) + sx * 0.1, r.uniform(0.25, 0.7), r.uniform(-0.35, 0.35) + sz * 0.1))
                s.tube([a, b, c], 0.045, "edge", 5, SMALL)
    for k, (n, t) in enumerate(SIDES):
        o = n * (WALL + 0.02) + UP * (y + 0.35)
        # Each side was two or three plates, welded edge to edge. They parted from one another first.
        cut = [-IN, *([r.uniform(-1.9, -0.6), r.uniform(1.0, 2.3)] if k % 2 else [r.uniform(-0.8, 1.2)]), IN]
        tall_ = [r.uniform(1.6, 6.4) for _ in cut[1:]]
        for (a, b), h in zip(zip(cut, cut[1:]), tall_):
            s.sheet(o + t * (a + b) / 2, t, UP, n, b - a - 0.02, h, "crew" if k % 2 == 0 else "works", r, 10, 0.035, r.uniform(0.7, 1.35), 0.55)
        ribs = []
        for j in range(8):  # the frames behind them, each parted at a place of its own, and pulled over the way it went
            u = -IN + 0.42 + j * (IN * 2 - 0.84) / 7
            h = next(q for q, e in zip(tall_, cut[1:]) if u <= e + 1e-6) + r.uniform(-1.0, 1.5)
            p, lean, way = o - n * 0.20 + t * u, r.uniform(-0.12, 0.45), r.uniform(-0.55, 0.55)
            line = [p]
            for q in range(7):
                f = (q / 6) ** 2.2
                line.append(line[-1] + (UP * math.cos(lean * f * 2.2) + n * math.sin(lean * f * 2.2) + t * math.sin(way * f)).normalized() * max(0.9, h) / 7)
            for q, (c, d) in enumerate(zip(line, line[1:])):
                s.beam(c, d, 0.035, 0.17, "girder", SMALL, n), s.beam(c - n * 0.085, d - n * 0.085, 0.12, 0.03, "girder", SMALL, n)
            s.beam(line[-1], line[-1] + (line[-1] - line[-2]).normalized() * r.uniform(0.08, 0.35), 0.03, 0.09, "steel", SMALL, n)
            ribs.append(line)
        for f in (0.30, 0.62):  # stringers across them, where two still stand side by side
            for c, d in zip(ribs, ribs[1:]):
                if r.random() < 0.6:
                    a, b = c[int(f * 7)], d[int(f * 7)]
                    s.beam(a, a.lerp(b, 1.0 if r.random() < 0.7 else r.uniform(0.3, 0.7)), 0.05, 0.09, "girder", SMALL, n)
        i = r.randrange(1, 5)
        s.mesh(ribs[i][5] - n * 0.12, ribs[i + 2][5] - n * 0.12, r.uniform(1.2, 2.4), r)
        for _ in range(7):  # and wires out of the back of it, that go nowhere now
            c = ribs[r.randrange(8)][r.randrange(3, 7)] - n * 0.1
            way, bow = Vector((r.uniform(-1, 1), r.uniform(-0.2, 1.0), r.uniform(-1, 1))).normalized(), Vector((r.uniform(-1, 1), r.uniform(-1.4, 0.2), r.uniform(-1, 1)))
            long, last = r.uniform(0.7, 2.1), c
            for q in range(1, 9):
                f = q / 8
                at_ = c + way * long * f + bow * long * 0.5 * f * f + Vector((math.sin(f * 7), 0, math.cos(f * 6) - 1)) * 0.07
                s.wire(last, at_, 0.013, "rubber" if _ % 3 else "strand")
                last = at_
    # What came down it: two pipes drawn out and split, and the cables, which only stretched and frayed.
    for x, h in ((-1.6, 3.4), (-0.6, 5.1)):
        s.tube([(x, y + 0.3, -4.95), (x, y + h, -4.95), (x + 0.1, y + h + 0.6, -5.15)], 0.20, "pipe", 10, SMALL, False)
        s.box(x - 0.35, x + 0.35, y + 1.2, y + 1.36, -5.2, -4.5, "frame", 0.03, SMALL)
        s.turned((x, y + 0.24, -4.95), UP, [(0.0, 0.0), (0.34, 0.0), (0.34, 0.12), (0.0, 0.12)], "steel", 16, SMALL)
    for k in range(7):
        x, h = 1.4 + k * 0.16, r.uniform(3.5, 6.5)
        p = Vector((x, y + 0.3, -4.92))
        pts = [p, p + UP * h * 0.6]
        for _ in range(3):
            pts.append(pts[-1] + Vector((r.uniform(-0.3, 0.3), h * 0.2, r.uniform(-0.45, 0.1))))
        s.tube(pts, 0.05, "rubber", 5, SMALL)
    s.box(1.1, 2.7, y + 0.2, y + 0.7, -5.2, -4.5, "stores", 0.05, SMALL)
    # What the four ropes are made fast to: two box beams across from column to column, and a socket for each rope with its pin through.
    for sz in (-1, 1):
        z = sz * 2.7
        s.box(-4.1, 4.1, y - 0.49, y + 0.07, z - 0.27, z + 0.27, "girder", 0, SMALL)
        for q in (y - 0.52, y + 0.07):  # its covers stand out past its sides, and are welded there
            s.box(-4.1, 4.1, q, q + 0.03, z - 0.34, z + 0.34, "girder", 0.008, SMALL)
        for x in (-3.72, -2.7, 2.7, 3.72):  # it is bolted up to the columns, and doubled where a rope pulls
            half = 0.44 if abs(x) < 3 else 0.22
            s.box(x - half, x + half, y - 0.555, y - 0.52, z - 0.29, z + 0.29, "frame", 0.008, SMALL)
            for u in (-half + 0.08, 0.0, half - 0.08) if half > 0.3 else (-half + 0.08, half - 0.08):
                for e in (-0.21, 0.21):
                    s.plug((x + u, y - 0.555, z + e), (x + u, y - 0.60, z + e), 0.032, "steel")
        for x in (-1.35, 0.0, 1.35):
            s.box(x - 0.03, x + 0.03, y - 0.485, y + 0.065, z - 0.33, z + 0.33, "girder", 0, SMALL)
        for sx in (-1, 1):
            x = sx * 2.7
            for e in (-0.26, 0.26):
                s.box(x - 0.36, x + 0.36, y + 0.08, y + 0.86, z + e - 0.05, z + e + 0.05, "frame", 0.02, SMALL)
            s.plug((x, y + 0.52, z - 0.44), (x, y + 0.52, z + 0.44), 0.15, "steel", 14)
            s.turned((x, y + 0.30, z), UP, [(0.0, 0.0), (0.19, 0.0), (0.21, 0.3), (0.31, 0.62), (0.31, 0.86), (0.24, 1.30), (0.19, 1.34), (0.0, 1.34)], "steel", 20, SMALL)


def house(s, r):
    """The furnace house. It hangs: straps come down off the shaft's columns and go right under it, and between them is its plate."""
    s.on("House")
    # The way down, cased, and the four straps that carry it all, each two flat links side by side.
    s.flat((-4.7, FOOT - 7.3, 4.75), (1, 0, 0), UP, steps(0, 9.4), steps(0, 6.9), "lagging")
    s.flat((4.7, FOOT - 7.3, -4.75), (-1, 0, 0), UP, steps(0, 9.4), steps(0, 6.9), "works")
    s.flat((4.75, FOOT - 7.3, 4.7), (0, 0, -1), UP, steps(0, 9.4), steps(0, 6.9), "works")
    s.flat((-4.75, FOOT - 7.3, -4.7), (0, 0, 1), UP, steps(0, 9.4), steps(0, 6.9), "works")
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, b = Vector((sx * 5.0, FOOT + 1.2, sz * 5.0)), Vector((sx * 16.4, ROOF + 0.5, sz * 11.6))
            side = (b - a).cross(UP).normalized()
            for e in (-0.42, 0.42):
                s.beam(a + side * e, b + side * e, 0.16, 1.0, "post", SMALL)
            for q in (a, b):
                s.plug(q - side * 0.85, q + side * 0.85, 0.34, "steel", 16)
            s.box(b.x - 1.0, b.x + 1.0, ROOF - 0.1, ROOF + 0.35, b.z - 1.0, b.z + 1.0, "frame", 0.08, SMALL)
            s.box(a.x - 0.75, a.x + 0.75, a.y - 0.8, a.y + 0.8, a.z - 0.75, a.z + 0.75, "frame", 0.10, SMALL)
    body(s, r)
    roof(s, r)
    small_things(s, r)
    under(s, r)


def body(s, r):
    c = 4.2  # its corners are cut off, for a strap to lie across
    y0, y1, mid = KEEL, ROOF, PAINTED
    rows = steps(y0 + 1.0, y1 - 0.8, also=(mid,))
    slit = lambda a, b: not (abs(a) < SLIT[2] and abs(b - SLIT[0]) < SLIT[1])
    # Two tones, for two reasons: paint above, and below, where the hearth is, bare heat plate that no paint stayed on.
    for lo, hi, mat in ((mid, y1 - 0.8, "works"), (y0 + 1.0, mid, "scoured")):
        v = [q for q in rows if lo - 1e-6 <= q <= hi + 1e-6]
        cut = sorted({*v, *(q for q in (SLIT[0] - SLIT[1], SLIT[0] + SLIT[1]) if lo < q < hi)})
        s.flat((WIDE, 0, 0), (0, 0, -1), UP, steps(-DEEP + c, DEEP - c, also=(-SLIT[2], SLIT[2])), cut, mat, lambda a, b: slit(a, b))
        s.flat((-WIDE, 0, 0), (0, 0, 1), UP, steps(-DEEP + c, DEEP - c), v, mat)
        s.flat((0, 0, DEEP), (1, 0, 0), UP, steps(-WIDE + c, WIDE - c), v, mat)
        s.flat((0, 0, -DEEP), (-1, 0, 0), UP, steps(-WIDE + c, WIDE - c), v, mat)
        d = math.sqrt(0.5)
        for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            o = Vector((sx * (WIDE - c / 2), 0, sz * (DEEP - c / 2)))
            n = Vector((sx, 0, sz)) * d
            s.flat(o, UP.cross(n), UP, steps(-c * d, c * d), v, mat)
    # Rolled over at top and bottom.
    ring = lambda e: chamfered(-WIDE + e, WIDE - e, -DEEP + e, DEEP - e, c - e * 0.4)
    for (ya, ea), (yb, eb), mat in (((y1 - 0.8, 0.0), (y1 - 0.25, 0.22), "works"), ((y1 - 0.25, 0.22), (y1, 0.8), "works"), ((y0 + 1.0, 0.0), (y0 + 0.3, 0.3), "scoured"), ((y0 + 0.3, 0.3), (y0, 1.0), "scoured")):
        a, b = ring(ea), ring(eb)
        for k in range(8):
            j = (k + 1) % 8
            p, q, u, w = Vector((a[k][0], ya, a[k][1])), Vector((a[j][0], ya, a[j][1])), Vector((b[j][0], yb, b[j][1])), Vector((b[k][0], yb, b[k][1]))
            n = (q - p).cross(w - p)
            m = (p + q) / 2
            face = (0, 1, 2, 3) if n.dot(Vector((m.x / WIDE, 0, m.z / DEEP))) > 0 else (3, 2, 1, 0)
            s.put([p, q, u, w], [face], mat, BIG, None, False)
    # Its roof and its floor, each with the way through it.
    def lid(y, e, up, x0, x1, z0, z1, mat):
        xs, zs = steps(-WIDE + e, WIDE - e, also=(x0, x1, -WIDE + c + e, WIDE - c - e)), steps(-DEEP + e, DEEP - e, also=(z0, z1, -DEEP + c + e, DEEP - c - e))
        here = lambda a, b: not (x0 < a < x1 and z0 < b < z1) and abs(a) + abs(b) < WIDE + DEEP - e * 2 - c + 0.6 * e
        if up:
            s.flat((0, y, 0), (0, 0, 1), (1, 0, 0), zs, xs, mat, lambda b, a: here(a, b))
        else:
            s.flat((0, y, 0), (1, 0, 0), (0, 0, 1), xs, zs, mat, here)
    lid(y1, 0.8, True, -4.7, 4.7, -4.7, 4.7, "lid")
    lid(y0, 1.0, False, PIT[0] - PIT[1], PIT[0] + PIT[1], -PIT[1], PIT[1], "scoured")
    # The straps go on round it: four belts up and down in x, and two more to either side of the window. A belt between them at the edge of the paint.
    def rib(p, n, wide=0.34, deep=0.42, mat="girder"):
        """A bent T of bar along some places, standing off the plate the way `n` says."""
        for a, b in zip(p, p[1:]):
            a, b = Vector(a), Vector(b)
            s.beam(a + n * deep * 0.45, b + n * deep * 0.45, 0.07, deep, mat, SMALL, n)
            s.beam(a + n * deep, b + n * deep, wide, 0.07, mat, SMALL, n)
    for x in (-15.6, -10.4, -5.2, 0.0, 5.2, 10.4, 15.6):
        big = abs(x) > 15
        for sz in (-1, 1):
            rib([(x, y1 - 0.4, sz * DEEP), (x, y0 + 0.5, sz * DEEP)], Vector((0, 0, sz)), 0.7 if big else 0.34, 0.62 if big else 0.40, "post" if big else "girder")
    for z in (-10.0, -6.2, 6.2, 10.0):
        for sx in (-1, 1):
            rib([(sx * WIDE, y1 - 0.4 if abs(z) > 8 else mid - 0.3, z), (sx * WIDE, y0 + 0.5, z)], Vector((sx, 0, 0)), 0.5, 0.46)
    for y, deep in ((mid, 0.5), (y0 + 1.7, 0.36)):
        for sz in (-1, 1):
            rib([(-WIDE + c, y, sz * DEEP), (WIDE - c, y, sz * DEEP)], Vector((0, 0, sz)), 0.44, deep)
        for sx in (-1, 1):
            rib([(sx * WIDE, y, -DEEP + c), (sx * WIDE, y, DEEP - c)], Vector((sx, 0, 0)), 0.44, deep)
            for sz in (-1, 1):
                rib([(sx * WIDE, y, sz * (DEEP - c)), (sx * (WIDE - c), y, sz * DEEP)], Vector((sx, 0, sz)).normalized(), 0.44, deep)
    # The brow over the long window, its two cheeks, and a sill. They kept the sun off whoever was aiming.
    x, top, low, z = WIDE, SLIT[0] + SLIT[1] + 0.2, SLIT[0] - SLIT[1] - 0.1, SLIT[2] + 0.2
    s.slab([(x, top, -z), (x + 2.7, top + 0.75, -z - 0.5), (x + 2.7, top + 0.75, z + 0.5), (x, top, z)], 0.16, "crew", SMALL)
    s.beam((x + 2.7, top + 0.72, -z - 0.5), (x + 2.7, top + 0.72, z + 0.5), 0.12, 0.34, "steel", SMALL)
    for e in (-1, 1):
        s.slab([(x, low, e * z), (x, top, e * z), (x + 2.7, top + 0.75, e * (z + 0.5)), (x + 1.0, low, e * (z + 0.2))], 0.12, "crew", SMALL)
        for q in (0.9, 1.9):
            s.slab([(x, top + 1.5, e * z * q / 2.0), (x + 2.2, top + 0.70, e * z * q / 2.0), (x, top + 0.1, e * z * q / 2.0)], 0.08, "frame", SMALL)
    s.box(x - 0.1, x + 1.05, low - 0.28, low, -z - 0.1, z + 0.1, "steel", 0.06, SMALL)
    # Two floodlights on the brow. Dead.
    for e in (-1, 1):
        s.flood((x + 2.9, top + 1.35, e * 3.2), (x + 30, top - 8, e * 3.2), lit=False, foot=(x + 2.5, top + 0.8, e * 3.2), size=0.8)
    # The other end: a gallery along it, with a door into the house, two small windows, and a ladder up to the roof.
    g = mid + 0.75
    s.walk((-WIDE, g, -9.4), (-WIDE, g, 9.4), 1.5, (-1, 0, 0))
    s.door((-WIDE, g + 0.05, 3.2), (-1, 0, 0), "door", False)
    s.door((-WIDE, g + 0.05, -5.0), (-1, 0, 0), "door", False)
    for z in (0.4, 1.4):
        s.turned((-WIDE, g + 1.7, z), (-1, 0, 0), [(0.36, 0.0), (0.36, 0.14), (0.26, 0.16), (0.26, 0.06)], "frame", 20, SMALL)
        s.turned((-WIDE, g + 1.7, z), (-1, 0, 0), [(0.27, 0.0), (0.27, 0.05), (0.0, 0.05)], "glass", 20, SMALL)
    s.ladder((-WIDE, g, -8.6), (-WIDE, y1 + 1.0, -8.6), (-1, 0, 0))
    # On the long sides: louvres low down, a hatch as big as a cart, small doors, and the boxes where the mains come in.
    for sz in (-1, 1):
        n = Vector((0, 0, sz))
        for x in ((-13.0, 7.8) if sz > 0 else (-2.6, 13.0)):
            for k in range(7):
                a = Vector((x - 1.9, -124.3 + k * 0.62, sz * DEEP))
                s.slab([a, a + Vector((3.8, 0, 0)), a + Vector((3.8, 0.50, 0)) + n * 0.34, a + Vector((0, 0.50, 0)) + n * 0.34], 0.05, "worn", SMALL)
            for e in (-2.0, 2.0):
                s.beam((x + e, -124.6, sz * (DEEP + 0.17)), (x + e, -119.6, sz * (DEEP + 0.17)), 0.16, 0.38, "frame", SMALL)
            s.stain((x, -122.0, sz * DEEP), n, 4.4, 6.0, much=0.5)
        x = 7.8 if sz < 0 else -2.6
        s.box(x - 2.0, x + 2.0, -124.6, -119.8, sz * DEEP, sz * (DEEP + 0.22), "lid", 0.10, SMALL)
        for e in (-1.2, 1.2):
            s.beam((x + e, -124.4, sz * (DEEP + 0.28)), (x + e, -120.0, sz * (DEEP + 0.28)), 0.22, 0.14, "girder", SMALL)
            for q in (-124.9, -119.5):
                s.box(x + e - 0.2, x + e + 0.2, q - 0.22, q + 0.22, sz * DEEP, sz * (DEEP + 0.42), "steel", 0.05, SMALL)
    s.box(1.6, 4.4, -116.6, -111.4, -DEEP - 0.9, -DEEP + 0.1, "stores", 0.12, SMALL)
    for k in range(3):
        s.box(1.75 + k * 0.9, 2.45 + k * 0.9, -116.2, -111.8, -DEEP - 0.97, -DEEP - 0.88, "lid", 0.03, SMALL)
    s.tube([(3.0, -111.4, -DEEP - 0.45), (3.0, ROOF + 0.5, -DEEP - 0.45), (3.0, ROOF + 0.5, -9.0), (3.0, FOOT - 1.2, -5.2)], 0.30, "rubber", 10, SMALL)
    for q in (-14.0, -11.5, -9.4):
        s.box(2.55, 3.45, ROOF, ROOF + 0.85, q - 0.12, q + 0.12, "frame", 0.03, SMALL)
    for text, at, right, high in (("LONG TOM", (WIDE + 0.03, -114.2, 0.0), (0, 0, -1), 3.2), ("LONG TOM", (-WIDE - 0.03, -112.3, 1.0), (0, 0, 1), 2.4)):
        s.sign(text, at, right, UP, high)


def roof(s, r):
    y = ROOF
    # A rail along the edge people came to, and a walk across to the shaft.
    p = [(-WIDE + 1.2, y, -DEEP + 4.6), (-WIDE + 1.2, y, DEEP - 4.6), (-WIDE + 4.9, y, DEEP - 1.2), (WIDE - 4.9, y, DEEP - 1.2), (WIDE - 1.2, y, DEEP - 4.6), (WIDE - 1.2, y, -DEEP + 4.6), (WIDE - 4.9, y, -DEEP + 1.2), (4.0, y, -DEEP + 1.2)]
    s.rail(p[:3])
    s.rail(p[3:])
    s.slab([(-WIDE + 1.6, y + 0.08, -1.0), (-WIDE + 1.6, y + 0.08, 1.0), (-4.9, y + 0.08, 1.0), (-4.9, y + 0.08, -1.0)][::-1], 0.08, "grate", SMALL)
    s.door((-4.75, y + 0.12, 0.0), (-1, 0, 0), "door", False)
    # What it breathed out by. Out here it is enough to let it go: two wide low mouths under a plate each, and soot flung out all round.
    for x, z in ((-14.5, 8.6), (-14.5, -8.4)):
        s.turned((x, y - 0.1, z), UP, [(0.0, 0.05), (1.8, 0.05), (1.8, 0.9), (2.0, 0.95), (2.0, 0.0)][::-1], "old", 32, SMALL)
        s.turned((x, y + 1.35, z), UP, [(0.0, 0.0), (2.4, 0.0), (2.45, 0.12), (2.2, 0.26), (0.0, 0.42)], "old", 32, SMALL)
        for k in range(8):
            a = k * math.tau / 8
            s.box(x + 1.9 * math.cos(a) - 0.08, x + 1.9 * math.cos(a) + 0.08, y, y + 1.4, z + 1.9 * math.sin(a) - 0.08, z + 1.9 * math.sin(a) + 0.08, "frame", 0, SMALL)
        s.stain((x, y, z), UP, 4.0, 13.0, (1, 0, 0), 1.0)
        for k in range(12):
            a = (k + 0.5) * math.tau / 12
            s.beam((x + 0.5 * math.cos(a), y + 1.72, z + 0.5 * math.sin(a)), (x + 2.3 * math.cos(a), y + 1.60, z + 2.3 * math.sin(a)), 0.07, 0.12, "old", SMALL)
            s.plug((x + 2.32 * math.cos(a), y + 1.50, z + 2.32 * math.sin(a)), (x + 2.32 * math.cos(a), y + 1.68, z + 2.32 * math.sin(a)), 0.06, "steel")
    # The house of the winch, with a door and a window, and beside it what was wanted up here: a rack of rope and a crate.
    s.box(11.0, 16.6, y, y + 3.2, -4.0, 1.6, "crew", 0.25, BIG)
    s.box(10.8, 16.8, y + 3.18, y + 3.38, -4.2, 1.8, "frame", 0.05, SMALL)
    s.door((11.0, y + 0.1, -0.4), (-1, 0, 0), "door", False)
    for z in (-3.0, -2.0):
        s.box(16.58, 16.68, y + 1.4, y + 2.2, z - 0.4, z + 0.4, "glass", 0.02, SMALL)
        s.box(16.56, 16.72, y + 1.3, y + 1.4, z - 0.5, z + 0.5, "frame", 0.02, SMALL)
    s.tube([(11.0, y + 2.2, -2.4), (7.6, y + 2.2, -2.4), (4.7, y + 2.2, -2.4)], 0.22, "pipe", 10, SMALL)
    s.box(12.0, 14.6, y, y + 1.3, 6.4, 8.2, "stores", 0.08, SMALL)
    s.box(15.0, 16.2, y, y + 0.9, 6.6, 7.8, "worn", 0.06, SMALL)
    # The water for the copper: two drums in their lagging, across the roof, with a pipe out to the wings.
    for z0, z1 in ((-11.6, -6.6), (6.6, 11.6)):
        s.turned((-8.2, y + 2.0, z0), (0, 0, 1), [(0.0, 0.0), (1.0, 0.10), (1.6, 0.6), (1.6, z1 - z0 - 0.6), (1.0, z1 - z0 - 0.1), (0.0, z1 - z0)], "lagging", 28, BIG)
        for q in (z0 + 1.0, z1 - 1.0):
            s.box(-9.7, -6.7, y, y + 1.1, q - 0.14, q + 0.14, "frame", 0.04, SMALL)
            s.ring((-8.2, y + 2.0, q), (0, 0, 1), 1.63, 0.18, 0.06, "steel", 28)
        sz = 1 if z0 > 0 else -1
        e = z1 if sz > 0 else z0
        s.tube([(-8.2, y + 1.0, e - sz * 0.4), (-8.2, y + 1.0, sz * (DEEP + 0.8)), (-6.9, BOOM.y + 0.5, sz * (DEEP + 0.8)), (-6.9, BOOM.y + 0.5, sz * 17.0)], 0.24, "pipe", 10, SMALL)
        s.tube([(-6.6, y + 1.6, e - sz * 1.4), (-5.1, y + 1.6, e - sz * 1.4), (-5.1, y + 1.6, sz * (DEEP + 0.8)), (-5.1, BOOM.y + 0.5, sz * (DEEP + 0.8)), (-5.1, BOOM.y + 0.5, sz * 17.0)], 0.24, "pipe", 10, SMALL)


def small_things(s, r):
    """What hands had put on the roof and the sides of it by the end: hatches with their dogs, cleats, a tray of cables, a davit, two whips."""
    y = ROOF
    for x, z, w, d in ((8.0, 9.8, 1.0, 1.0), (4.6, 9.8, 1.0, 1.0), (1.2, 9.8, 1.0, 1.0), (-2.2, 9.8, 1.0, 1.0), (7.8, -9.6, 1.6, 1.1), (0.0, -10.4, 1.1, 1.1), (18.6, 4.2, 0.8, 1.2)):
        s.box(x - w, x + w, y - 0.05, y + 0.16, z - d, z + d, "frame", 0.05, SMALL)
        s.box(x - w + 0.12, x + w - 0.12, y, y + 0.24, z - d + 0.12, z + d - 0.12, "stores", 0.05, SMALL)
        for a in (-1, 1):
            for b in (-1, 1):
                s.beam((x + a * (w - 0.32), y + 0.27, z + b * (d - 0.05)), (x + a * (w - 0.32), y + 0.27, z + b * (d - 0.36)), 0.09, 0.07, "steel", SMALL)
        s.wire((x - 0.2, y + 0.36, z), (x + 0.2, y + 0.36, z), 0.022, "rail")
        for a in (-0.2, 0.2):
            s.wire((x + a, y + 0.22, z), (x + a, y + 0.36, z), 0.022, "rail")
    for k in range(11):  # cleats along both long edges, for whatever was lashed down there
        for sz in (-1, 1):
            x = -15.0 + k * 3.0
            s.box(x - 0.06, x + 0.06, y - 0.05, y + 0.20, sz * 13.55 - 0.05, sz * 13.55 + 0.05, "steel", 0, SMALL)
            s.beam((x - 0.26, y + 0.22, sz * 13.55), (x + 0.26, y + 0.22, sz * 13.55), 0.07, 0.07, "steel", SMALL)
    # The tray from the winch house round to the way down, and one more to the vents.
    for a, b in (((11.0, 1.0), (4.8, 1.0)), ((-4.8, 3.4), (-14.5, 3.4)), ((-14.5, 3.4), (-14.5, 6.6)), ((-14.5, 3.4), (-14.5, -6.4))):
        p, q = Vector((a[0], y + 0.12, a[1])), Vector((b[0], y + 0.12, b[1]))
        s.beam(p, q, 0.44, 0.06, "frame", SMALL)
        for e in (-0.12, 0.0, 0.12):
            t = (q - p).normalized().cross(UP) * e
            s.tube([p + t + UP * 0.08, q + t + UP * 0.08], 0.05, "rubber", 5, SMALL)
    # The davit over the gallery, folded inboard, with its block still on it.
    s.tube([(-19.4, y, 6.4), (-19.4, y + 3.4, 6.4), (-18.8, y + 4.1, 5.6), (-17.6, y + 4.4, 3.6)], 0.14, "ochre", 10, SMALL)
    s.box(-19.8, -19.0, y - 0.02, y + 0.24, 6.0, 6.8, "frame", 0.05, SMALL)
    s.wire((-17.6, y + 4.3, 3.6), (-17.6, y + 2.6, 3.6), 0.02, "rope")
    s.box(-17.72, -17.48, y + 2.2, y + 2.6, 3.48, 3.72, "steel", 0.04, SMALL)
    for x, h in ((16.2, 7.0), (12.0, 5.2)):
        s.wire((x, y + 3.3, -3.6), (x + 0.1, y + 3.3 + h, -3.7), 0.03, "steel")
        s.box(x - 0.15, x + 0.15, y + 3.3, y + 3.7, -3.75, -3.45, "stores", 0.03, SMALL)
    # On the plate of the long sides: a run of pipe with its clamps, rungs up to the roof, small boxes, a second pair of doors with nothing under them.
    for sz in (-1, 1):
        z = sz * (DEEP + 0.24)
        for h, x0, x1 in ((-110.0, -9.6, 14.6), (-110.45, -4.4, 14.6)):
            s.tube([(x0, h, sz * DEEP), (x0, h, z + sz * 0.3), (x1, h, z + sz * 0.3), (x1, KEEL + 3.0, z + sz * 0.3), (x1, KEEL + 3.0, sz * DEEP)], 0.13, "pipe", 8, SMALL)
            for k in range(6):
                x = x0 + 1.2 + (x1 - x0 - 2.4) * k / 5
                s.box(x - 0.08, x + 0.08, h - 0.2, h + 0.2, sz * DEEP, z + sz * 0.46, "frame", 0, SMALL)
        # Cloth over what ran hot behind the plate, and two plates that were changed for whatever was in the yard.
        for x0, x1, y0, y1, mat in (((-15.15, -10.85, -117.6, -109.7, "lagging"), (-4.75, -0.45, -117.6, -113.4, "old"), (10.85, 15.15, -117.6, -112.0, "worn")) if sz > 0 else
                                    ((5.65, 9.95, -117.6, -109.7, "lagging"), (-15.15, -10.85, -114.4, -109.7, "old"), (-9.9, -5.7, -117.6, -113.0, "lagging"))):
            s.box(x0, x1, y0, y1, sz * (DEEP - 0.02), sz * (DEEP + (0.13 if mat == "lagging" else 0.05)), mat, 0.05, BIG)
            for q in (y0 + 0.7, (y0 + y1) / 2, y1 - 0.7) if mat == "lagging" else ():
                s.beam((x0 - 0.05, q, sz * (DEEP + 0.15)), (x1 + 0.05, q, sz * (DEEP + 0.15)), 0.07, 0.03, "frame", SMALL, UP)
        s.ladder((sz * 12.9, PAINTED - 0.4, sz * DEEP), (sz * 12.9, y + 1.0, sz * DEEP), (0, 0, sz))
        s.door((sz * 9.0, PAINTED + 0.55, sz * DEEP), (0, 0, sz), "door", False)
        s.walk((sz * 7.4, PAINTED + 0.5, sz * DEEP), (sz * 13.6, PAINTED + 0.5, sz * DEEP), 1.2, (0, 0, sz))
        for x, h, w in ((-7.8, -112.6, 0.8), (2.4, -115.6, 0.5) if sz > 0 else (-12.6, -113.0, 0.6)):
            s.box(x - w, x + w, h - 0.7, h + 0.7, sz * (DEEP - 0.1), sz * (DEEP + 0.42), "stores", 0.06, SMALL)
            s.wire((x + w * 0.6, h - 0.2, sz * (DEEP + 0.47)), (x + w * 0.6, h + 0.2, sz * (DEEP + 0.47)), 0.02, "rail")


def under(s, r):
    """Beneath it: to one side the rack where bars waited, to the other the settling drum, a walk between them round the letting door, and the lamp."""
    y = KEEL
    # The rack. Three shelves; it was half full.
    x0, x1, z0, z1, deep = -19.0, -8.2, -9.0, 9.0, 5.6
    for z in (z0, -3.0, 3.0, z1):
        for x in (x0, x1):
            s.beam((x, y + 0.3, z), (x, y - deep, z), 0.36, 0.36, "ochre", SMALL)
        for k in range(1, 4):
            s.beam((x0, y - deep * k / 3, z), (x1, y - deep * k / 3, z), 0.22, 0.34, "ochre", SMALL)
    for x in (x0, x1):
        for k in range(1, 4):
            s.beam((x, y - deep * k / 3, z0), (x, y - deep * k / 3, z1), 0.22, 0.34, "ochre", SMALL)
        for a, b in ((z0, -3.0), (3.0, z1)):
            s.tube([(x, y, a), (x, y - deep, b)], 0.08, "ochre", 6, SMALL)
    for k, full in ((1, 0.35), (2, 0.8), (3, 1.0)):
        for z in (-6.0, 0.0, 6.0):
            for j in range(16):
                for up in range(2):
                    if r.random() < full * (1.0 if up == 0 else 0.62) and not (z == 6.0 and k == 1):
                        bar(s, (x0 + 0.75 + j * 0.62, y - deep * k / 3 + 0.44 + up * 0.46, z + r.uniform(-0.12, 0.12)), Vector((0, 0, 1)), 5.4)
    # The drum where the gas and dross of the melt settled out before it was let go: lagged, on two saddles, with a hatch at its end.
    c = Vector((14.6, y - 3.9, 0))
    s.turned(c - Vector((0, 0, 8.6)), (0, 0, 1), [(0.0, 0.0), (1.9, 0.25), (3.0, 1.2), (3.25, 2.4), (3.25, 14.8), (3.0, 16.0), (1.9, 16.95), (0.0, 17.2)], "scoured", 48, BIG)
    for z in (-5.4, 5.4):
        s.box(c.x - 2.9, c.x + 2.9, y - 3.2, y + 0.1, z - 0.35, z + 0.35, "girder", 0.08, SMALL)
        s.ring(c + Vector((0, 0, z)), (0, 0, 1), 3.30, 0.55, 0.10, "steel", 48)
    for z in (-2.6, 0.0, 2.6):
        s.ring(c + Vector((0, 0, z)), (0, 0, 1), 3.27, 0.16, 0.06, "girder", 48)
    for e in (-1, 1):
        q = c + Vector((0, 0, e * 8.6))
        s.turned(q, (0, 0, e), [(1.1, -0.5), (1.1, 0.12), (1.0, 0.20), (0.0, 0.24)], "door", 28, SMALL)
        for k in range(12):
            a = k * math.tau / 12
            s.plug(q + Vector((0.95 * math.cos(a), 0.95 * math.sin(a), e * 0.18)), q + Vector((0.95 * math.cos(a), 0.95 * math.sin(a), e * 0.30)), 0.05, "steel")
    s.tube([(9.2, y + 0.2, 4.0), (9.2, y - 1.8, 4.0), (11.6, y - 3.0, 4.0)], 0.5, "pipe", 14, SMALL)
    s.tube([(9.2, y + 0.2, -4.0), (9.2, y - 1.8, -4.0), (11.6, y - 3.0, -4.0)], 0.5, "pipe", 14, SMALL)
    # The walk about the letting door, and a ladder up to it.
    a0, a1, b = PIT[0] - PIT[1] - 0.5, PIT[0] + PIT[1] + 0.5, PIT[1] + 0.5
    for sz in (-1, 1):
        s.slab([(a0 - 4.6, y - 1.1, sz * b), (a1 + 1.0, y - 1.1, sz * b), (a1 + 1.0, y - 1.1, sz * (b + 1.3)), (a0 - 4.6, y - 1.1, sz * (b + 1.3))], 0.08, "grate", SMALL)
        for q in (b, b + 1.3):
            s.rail([(a0 - 4.6, y - 1.1, sz * q), (a1 + 1.0, y - 1.1, sz * q)])
        for x in (a0 - 4.4, a0 - 0.8, a1 - 2.6, a1 + 0.8):
            for q in (b + 0.1, b + 1.2):
                s.wire((x, y, sz * q), (x, y - 1.1, sz * q), 0.05, "frame")
    s.stain((PIT[0], y, 0), (0, -1, 0), 5.5, 6.0, (1, 0, 0), 0.9)
    # The lamp: so that nothing should run into it in the dark. A mast down from the drum's saddles, two leaves that drink the sun once in every turn,
    # and the lantern in its cage.
    m = LAMP + Vector((0, 0.9, 0))
    for z in (-5.4, 5.4):
        s.tube([(c.x, y - 7.0, z), (LAMP.x, m.y + 1.0, 0)], 0.11, "frame", 8, SMALL)
    s.tube([(c.x - 2.8, y - 3.0, 0), (LAMP.x, m.y + 1.0, 0)], 0.11, "frame", 8, SMALL)
    s.box(LAMP.x - 0.55, LAMP.x + 0.55, m.y + 0.1, m.y + 1.2, -0.55, 0.55, "stores", 0.10, SMALL)
    for e in (-1, 1):
        s.slab([(LAMP.x - 0.1, m.y + 0.95, e * 0.7), (LAMP.x - 0.1, m.y + 0.95, e * 3.3), (LAMP.x + 0.1, m.y - 0.35, e * 3.3), (LAMP.x + 0.1, m.y - 0.35, e * 0.7)], 0.06, "cells", SMALL)
        s.beam((LAMP.x, m.y + 0.3, e * 0.5), (LAMP.x, m.y + 0.3, e * 3.4), 0.10, 0.10, "frame", SMALL)
    s.turned(LAMP + Vector((0, 1.0, 0)), (0, -1, 0), [(0.0, 0.0), (0.52, 0.0), (0.52, 0.22), (0.40, 0.30), (0.0, 0.30)], "frame", 20, SMALL)
    s.turned(LAMP + Vector((0, 0.72, 0)), (0, -1, 0), [(0.36, 0.0), (0.40, 0.25), (0.40, 0.95), (0.28, 1.22), (0.0, 1.32)], "lantern", 20, SMALL)
    for k in range(6):
        a = k * math.tau / 6
        d = Vector((math.cos(a), 0, math.sin(a)))
        s.wire(LAMP + d * 0.50 + UP * 0.8, LAMP + d * 0.50 - UP * 0.35, 0.022, "frame")
        s.wire(LAMP + d * 0.50 - UP * 0.35, LAMP - UP * 0.72, 0.022, "frame")
    for q in (0.45, 0.05, -0.35):
        for k in range(12):
            a, b2 = k * math.tau / 12, (k + 1) * math.tau / 12
            s.wire(LAMP + Vector((0.5 * math.cos(a), q, 0.5 * math.sin(a))), LAMP + Vector((0.5 * math.cos(b2), q, 0.5 * math.sin(b2))), 0.018, "frame")
    s.lamps.append({"at": tuple(LAMP), "way": (0, -1, 0), "watts": 9000.0, "cone": 0, "group": 0, "wide": 0.45})


def wings(s, r):
    """What a furnace needs most where there is no air: somewhere to shine its heat away to. Water at a hundred degrees under
    pressure, nine hundred square metres of pale leaves on two booms, and nothing on either side of them but the dark."""
    s.on("Wings")
    wide, high, gap = 3.05, 11.0, 0.12
    for sz in (-1, 1):
        z0, many = sz * 18.0, 7
        end = sz * (18.0 + many * (wide + gap) + 0.6)
        n = Vector((0, 0, sz))
        # The boom: four thin legs, two pipes in the middle of it, and a stay from its end up to the shaft and down to the keel.
        a, b = Vector((BOOM.x, BOOM.y, sz * (DEEP + 0.2))), Vector((BOOM.x, BOOM.y, end))
        s.box(BOOM.x - 1.5, BOOM.x + 1.5, BOOM.y - 1.5, BOOM.y + 1.5, sz * DEEP, sz * (DEEP + 0.5), "frame", 0.10, SMALL)
        for ex in (-1, 1):
            for ey in (-1, 1):
                p = Vector((ex * 0.85, ey * 0.85, 0))
                s.tube([a + p, b + p], 0.11, "girder", 8, SMALL)
            bays = 11
            for k in range(bays):
                q0, q1 = a.lerp(b, k / bays), a.lerp(b, (k + 1) / bays)
                e = 1 if k % 2 else -1
                s.tube([q0 + Vector((ex * 0.85, -e * 0.85, 0)), q1 + Vector((ex * 0.85, e * 0.85, 0))], 0.055, "girder", 5, SMALL)
                s.tube([q0 + Vector((-e * 0.85, ex * 0.85, 0)), q1 + Vector((e * 0.85, ex * 0.85, 0))], 0.055, "girder", 5, SMALL)
                s.tube([q1 + Vector((ex * 0.85, -0.85, 0)), q1 + Vector((ex * 0.85, 0.85, 0))], 0.07, "girder", 5, SMALL)
                s.tube([q1 + Vector((-0.85, ex * 0.85, 0)), q1 + Vector((0.85, ex * 0.85, 0))], 0.07, "girder", 5, SMALL)
        for x in (-6.9, -5.1):
            s.tube([(x + (0.35 if x < -6 else -0.35), BOOM.y + 0.5, sz * 17.0), (x + (0.35 if x < -6 else -0.35), BOOM.y + 0.5, end - sz * 0.3)], 0.20, "pipe", 10, SMALL)
            s.tube([(x, BOOM.y + 0.5, sz * 16.9), (x + (0.35 if x < -6 else -0.35), BOOM.y + 0.5, sz * 17.05)], 0.24, "pipe", 10, SMALL)
        s.box(BOOM.x - 1.1, BOOM.x + 1.1, BOOM.y - 1.1, BOOM.y + 1.1, end - sz * 0.2, end + sz * 0.3, "frame", 0.10, SMALL)
        # The stays go up and down beside the leaves and never between them: each from an arm across the end of the boom that holds it clear.
        tip = end + sz * 0.05
        for y in (BOOM.y + 1.25, BOOM.y - 1.25):
            s.beam((BOOM.x - STAY, y, tip), (BOOM.x + STAY, y, tip), 0.16, 0.22, "frame"), s.beam((BOOM.x, BOOM.y, tip), (BOOM.x, y, tip), 0.30, 0.30, "frame", SMALL, Vector((1, 0, 0)))
            for x in (BOOM.x - STAY, BOOM.x + STAY):
                s.box(x - 0.13, x + 0.13, y - 0.16, y + 0.16, tip - 0.10, tip + 0.10, "steel", 0.03, SMALL)
        for x, top in ((BOOM.x - STAY, Vector((-4.4, -81.4, sz * 5.32))), (BOOM.x + STAY, Vector((4.4, -76.6, sz * 5.32)))):
            s.stays.append(((x, BOOM.y + 1.35, tip), lug(s, top, Vector((x, BOOM.y + 1.35, tip)), n), 0.07))
            s.stays.append(((x, BOOM.y - 1.35, tip), (x, KEEL + 1.2, sz * (DEEP + 0.2)), 0.07))
            s.box(x - 0.2, x + 0.2, KEEL + 1.0, KEEL + 1.4, sz * DEEP, sz * (DEEP + 0.3), "steel", 0.04, SMALL)
        for k in range(many):
            z = z0 + sz * (k + 0.5) * (wide + gap)
            for e in (-1, 1):
                gone = {(-1, 4, 1), (-1, 5, 1), (-1, 6, -1)}
                hangs = (sz, k, e) == (-1, 6, 1)
                torn_ = (sz, k, e) == (1, 2, -1)
                foot = Vector((BOOM.x, BOOM.y + e * 1.15, z))
                for q in (-1.1, 1.1):  # its two pipes, whether there is a leaf on them or not
                    s.tube([foot + Vector((math.copysign(0.55, q), -e * 0.55, q)), foot + Vector((0, 0, q)), foot + Vector((0, e * 0.42, q))], 0.07, "pipe", 6, SMALL)
                    s.plug(foot + Vector((0, e * 0.38, q)), foot + Vector((0, e * 0.54, q)), 0.12, "steel", 8)
                if (sz, k, e) in gone:
                    continue
                turn = Matrix.Rotation(math.radians(r.uniform(-1.6, 1.6)), 3, "Y") @ Matrix.Rotation(math.radians(r.uniform(-0.8, 0.8)), 3, "Z")
                if hangs:
                    turn = Matrix.Rotation(math.radians(38), 3, "X") @ Matrix.Rotation(math.radians(-6), 3, "Z")
                leaf(s, foot + Vector((0, e * 0.5, 0)), turn, e, wide, high * (0.55 if torn_ else 1.0), r, torn_)


def lug(s, at, to, n):
    """What a stay is made fast to on a column: a pad bolted to its flat face, two cheeks, a pin, and a socket and a screw to draw it tight. Where the
    stay itself begins."""
    face = at - n * 0.39
    s.box(at.x - 0.36, at.x + 0.36, at.y - 0.52, at.y + 0.52, *sorted((face.z - n.z * 0.02, face.z + n.z * 0.06)), "works", 0.02, SMALL)
    for a in (-0.27, 0.27):
        for b in (-0.42, 0.0, 0.42):
            s.plug(Vector((at.x + a, at.y + b, face.z)) + n * 0.05, Vector((at.x + a, at.y + b, face.z)) + n * 0.11, 0.045, "steel")
    for a in (-0.13, 0.13):
        s.slab([Vector((at.x + a, at.y - 0.30, face.z)), Vector((at.x + a, at.y + 0.30, face.z)), at + Vector((a, 0.14, 0)) + n * 0.12, at + Vector((a, -0.14, 0)) + n * 0.12], 0.05, "works", SMALL)
    s.plug(at - Vector((0.22, 0, 0)), at + Vector((0.22, 0, 0)), 0.075, "steel", 10)
    way = (to - at).normalized()
    s.turned(at - way * 0.10, way, [(0.0, 0.0), (0.085, 0.02), (0.085, 0.34), (0.055, 0.40), (0.055, 0.62), (0.115, 0.66), (0.115, 1.30), (0.055, 1.34), (0.055, 1.52), (0.09, 1.56), (0.075, 1.95), (0.0, 1.95)], "pipe", 12, SMALL)
    return at + way * 0.10


def strung(s):
    """The stays, if nothing is in their way. One that goes through a leaf stops the work."""
    q = s.sections[("Wings", BIG)]
    tree = BVHTree.FromPolygons(q["v"], q["f"])
    for a, b, r in s.stays:
        a, b = Vector(a), Vector(b)
        way, n = b - a, 0
        for x in (-0.12, 0.0, 0.12):
            for z in (-0.12, 0.0, 0.12):
                hit = tree.ray_cast(a + Vector((x, 0, z)) + way * 0.004, way.normalized(), way.length * 0.99)
                n += hit[0] is not None
        if n:
            raise SystemExit(f"a stay from {a[:]} to {b[:]} goes through a leaf")
        s.wire(a, b, r, "rope")
    print("line", len(s.stays), "stays, all clear", flush=True)


def leaf(s, foot, turn, e, wide, high, r, cut=False):
    """One leaf: a pale skin over flat tubes that run its length, a header at each end and a bent edge down each side."""
    P = lambda x, y, z: foot + turn @ Vector((x, e * y, z))
    t = 0.045
    ys = steps(0.25, high - (0.25 if not cut else 0.0), 2.2)
    for f in (-1, 1):
        zs = [-wide / 2 + wide * i / 7 for i in range(8)]
        v, fa, uv = [P(f * t, y, z) for j, y in enumerate(ys) for i, z in enumerate(zs)], [], []
        for j in range(len(ys) - 1):
            for i in range(7):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if f * e > 0:
                    q = q[::-1]
                fa.append(tuple(b * 8 + a for a, b in q))
                uv.append([(ys[b], zs[a]) for a, b in q])
        s.put(v, fa, "leaf", BIG, uv, False)
    for z in (-wide / 2, wide / 2):
        s.beam(P(0, 0.2, z), P(0, high - 0.2, z), 0.14, 0.05, "frame", SMALL, turn @ Vector((1, 0, 0)))
    for y in (0.16, high - 0.16) if not cut else (0.16,):
        s.tube([P(0, y, -wide / 2 - 0.02), P(0, y, wide / 2 + 0.02)], 0.10, "pipe", 8, SMALL)
    for y in (high * r.uniform(0.44, 0.52),) if not cut else (high * 0.5,):
        s.beam(P(0.09, y, -wide / 2), P(0.09, y, wide / 2), 0.14, 0.08, "frame", SMALL, turn @ Vector((1, 0, 0)))
    if cut:
        ragged(s, P, turn, e, wide, high, r)
    if not cut and r.random() < 0.22:  # where a tube split, a sleeve was clamped over it
        z, y = (r.randrange(6) - 2.5) * 0.436, r.uniform(1.5, high - 2.5)
        for f in (-1, 1):
            s.slab([P(f * 0.055, y, z - 0.24), P(f * 0.055, y, z + 0.24), P(f * 0.055, y + 0.9, z + 0.24), P(f * 0.055, y + 0.9, z - 0.24)], 0.03, "worn", SMALL)


def on_seams(s):
    """What gets fixed to the plate where there is a frame behind it to take a screw, and nowhere else: eyes to clip on to, covers over a tap, small
    boxes with a wire out of one and into the next, a bar for one hand, a plate with writing worn off it."""
    r = random.Random(41)

    def one(o, t, n, kind):
        P = lambda a, b, c=0.0: o + t * a + UP * b + n * c
        if kind == "eye":
            s.beam(P(-0.11, 0, 0.012), P(0.11, 0, 0.012), 0.16, 0.024, "steel", SMALL, n)
            for a, b in (((-0.05, 0.0), (-0.045, 0.11)), ((-0.045, 0.11), (0.045, 0.11)), ((0.045, 0.11), (0.05, 0.0))):
                s.wire(P(a[0], 0, a[1]), P(b[0], 0, b[1]), 0.013, "steel")
        elif kind == "port":
            s.turned(P(0, 0), n, [(0.19, 0.0), (0.19, 0.035), (0.14, 0.05), (0.14, 0.075), (0.0, 0.085)], "frame", 14, SMALL)
            for k in range(6):
                a = k * math.tau / 6
                s.plug(P(0.165 * math.cos(a), 0.165 * math.sin(a), 0.035), P(0.165 * math.cos(a), 0.165 * math.sin(a), 0.055), 0.014, "steel")
        elif kind == "hand":
            s.wire(P(0, -0.24, 0.10), P(0, 0.24, 0.10), 0.018, "rail")
            for e in (-0.24, 0.24):
                s.wire(P(0, e, 0), P(0, e, 0.10), 0.018, "rail")
                s.beam(P(-0.05, e, 0.008), P(0.05, e, 0.008), 0.10, 0.016, "steel", SMALL, n)
        elif kind == "plate":
            s.beam(P(-0.17, 0, 0.007), P(0.17, 0, 0.007), 0.22, 0.014, "steel", SMALL, n)
        elif kind == "box":
            s.beam(P(0, -0.21, 0.09), P(0, 0.21, 0.09), 0.30, 0.18, "stores", SMALL, n)
            s.beam(P(0, -0.24, 0.185), P(0, 0.24, 0.185), 0.33, 0.02, "lid", SMALL, n)

    def wired(o, t, n, a, b):
        """Two boxes, one over the other, and the wire between them in its pipe, held as it goes."""
        one(o + UP * a, t, n, "box"), one(o + UP * b, t, n, "box")
        s.tube([o + UP * (a - 0.2) + n * 0.07, o + UP * (b + 0.2) + n * 0.07], 0.028, "pipe", 6, SMALL)
        for k in range(1, max(2, int((a - b) / 1.1))):
            q = o + UP * (a - k * (a - b) / max(2, int((a - b) / 1.1))) + n * 0.03
            s.beam(q - t * 0.08, q + t * 0.08, 0.05, 0.06, "steel", SMALL, n)

    s.on("Shaft")
    for k in range(BAYS):
        for side, (n, t) in enumerate(SIDES):
            pale = side % 2 == 0 or (k % 2 == 1) == (side == 1)
            if side == 1 and k in (0, 1, 2) or side == 3:
                continue  # the dock, the rails and the trough with the mains have that side
            o = n * (WALL + (0.12 if pale else 0.08)) - UP * BAY * (k + 1.0)
            for e in (-1, 1):
                q = o + t * e * 3.42
                for y in (-5.1, 5.15):
                    one(q + UP * y, t, n, "eye")
                if r.random() < 0.34:
                    wired(q, t, n, r.uniform(2.6, 3.9), r.uniform(-3.6, -1.0))
                    continue
                for y in (3.2, 1.0, -1.3, -3.4):
                    if r.random() < 0.5:
                        one(q + UP * (y + r.uniform(-0.25, 0.25)), t, n, r.choice(("port", "hand", "plate", "eye", "port")))
    s.on("House")
    for sz in (-1, 1):
        n, t = Vector((0, 0, sz)), Vector((sz, 0, 0))
        for x in (-15.6, -10.4, -5.2, 0.0, 5.2, 10.4, 15.6):
            for e in (-1, 1):
                if abs(x + e * 0.6) > WIDE - 4.4 or (sz < 0 and 0.6 < x + e * 0.6 < 5.4):
                    continue
                q = Vector((x + e * 0.62, 0, sz * DEEP))
                one(q - UP * 109.95, t, n, "eye")
                if r.random() < 0.25:
                    wired(q, t, n, -111.3, r.uniform(-117.0, -114.0))
                else:
                    for y in (-111.6, -113.4, -115.2, -117.1):
                        if r.random() < 0.36:
                            one(q + UP * (y + r.uniform(-0.3, 0.3)), t, n, r.choice(("port", "plate", "hand", "eye")))


def ragged(s, P, turn, e, wide, high, r):
    """Where a leaf was struck and the rest of it carried away. The skin went between its tubes and rolled up; the bent edges held on longest, and the
    tubes drew thin and stand out of it; what is left of the mesh that kept the wadding in hangs in between."""
    along, out_, side = turn @ Vector((0, e, 0)), turn @ Vector((1, 0, 0)), turn @ Vector((0, 0, 1))
    z, of = -wide / 2 + 0.03, s.sections[(s.at, BIG)]["p"]
    skin = of[-1]
    for k, (tubes, long, curl) in enumerate(((2, 1.5, 0.75), (1, 0.7, 1.7), (3, 2.3, 0.55), (1, 1.1, 1.3))):
        w, had = tubes * (wide - 0.06) / 7, len(of)
        o = out_ * (1 if k % 2 else -1)
        s.sheet(P(0, high - 0.02, z + w / 2) + o * 0.045, side, along, o, w - 0.03, long, "leaf", r, 9, 0.085, curl, 0.75)
        of[had:] = [skin] * (len(of) - had)  # one sheet, and one paint
        z += w
    tips = []
    for f, long, lean, yaw in ((-1, 2.1, 0.55, 0.25), (1, 3.0, -0.30, -0.5)):
        line = [P(0, high - 0.25, f * wide / 2)]
        for q in range(7):
            t = (q / 6) ** 1.8
            line.append(line[-1] + (along + out_ * lean * t * 1.6 + side * yaw * t * 1.4).normalized() * long / 7)
        for a, b in zip(line, line[1:]):
            s.beam(a, b, 0.14, 0.05, "frame", SMALL, out_)
        s.beam(line[-1], line[-1] + (line[-1] - line[-2]).normalized() * 0.22, 0.05, 0.03, "steel", SMALL, out_)
        tips.append(line)
    a, b = tips[0][4], tips[1][5]  # the bar that went across: it let go at the one end, and swung
    s.beam(b, b.lerp(a, 0.42) + along * 0.3 + out_ * 0.18, 0.12, 0.07, "frame", SMALL, out_)
    s.beam(tips[0][2], tips[0][2].lerp(tips[1][2], 0.55) + along * 0.12, 0.10, 0.06, "frame", SMALL, out_)
    s.mesh(tips[0][1].lerp(tips[1][1], 0.06), tips[0][1].lerp(tips[1][1], 0.62), 1.9, r, 0.13)
    for k in range(7):
        q = P(0, high - 0.3, -wide / 2 + wide * (k + 0.5) / 7)
        long, bow = r.uniform(0.5, 2.0), Vector((r.uniform(-0.5, 0.5), 0, r.uniform(-0.45, 0.45)))
        s.tube([q, q + along * (0.3 + long * 0.45), q + along * (0.3 + long * 0.8) + bow * 0.25 * long, q + along * (0.3 + long) + bow * 0.7 * long], 0.038, "pipe", 6, SMALL, False)
    for k in range(6):  # wires that ran along it, to the feelers in every leaf
        c, way = P(0, high + 0.1, r.uniform(-wide / 2, wide / 2)), (along + out_ * r.uniform(-0.9, 0.9) + side * r.uniform(-0.9, 0.9)).normalized()
        bow, last, long = Vector((r.uniform(-1, 1), r.uniform(-1.2, 0.2), r.uniform(-1, 1))), c, r.uniform(1.0, 2.4)
        for q in range(1, 9):
            f = q / 8
            now = c + way * long * f + bow * long * 0.45 * f * f
            s.wire(last, now, 0.014, "rubber" if k % 3 else "strand")
            last = now


def inside(s):
    """What is seen in at the windows from so far off that the bays themselves are not drawn: dark walls, and a floor at every landing."""
    s.on("Far")
    w = 3.95
    for n, t in SIDES:
        for k in range(BAYS):
            y = -BAY * (k + 1.0)
            a = [-w, -2.25, 2.25, w]
            open_ = n.x != 0 or (k % 2 == 1) == (n.z > 0)
            s.flat(n * w + UP * y, -t, UP, a, [-6.0, -3.7, 3.7, 6.0], "inner", lambda p, q, o=open_: not (o and abs(p) < 2.2 and abs(q) < 3.6))
    for k in range(BAYS):
        s.box(-3.9, 0.9, -BAY * (k + 1.5) - 0.3, -BAY * (k + 1.5), -3.9, 3.9, "deck", 0, BIG)


def ropes(s):
    """The four hoist ropes from the torn end to the homes, for whoever is too far off to see how they are laid: yards.py has them for near by."""
    s.on("Ropes")
    for x in (-2.7, 2.7):
        for z in (-2.7, 2.7):
            s.wire((x, 6.5, z), (x, 6.5 + 2 * 109.25, z), 0.16, "strand")


def letters(s):
    """What is painted on it, as thin sheets a hand's breadth clear of the plate."""
    obs = []
    font = bpy.data.fonts.load(str(Path(__file__).resolve().parent.parent.parent / "assets" / "fonts" / "B612Mono-Bold.ttf"))
    for text, at, right, up, high in s.signs:
        c = bpy.data.curves.new("sign", "FONT")
        c.body, c.font, c.size, c.align_x, c.align_y, c.resolution_u = text, font, high / 0.73, "CENTER", "CENTER", 4
        o = bpy.data.objects.new("sign", c)
        bpy.context.collection.objects.link(o)
        r_, u_ = to_b(right), to_b(up)
        o.matrix_world = Matrix.Translation(to_b(at)) @ Matrix((r_, u_, r_.cross(u_))).transposed().to_4x4()
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.transform(o.matrix_world)
        bpy.data.objects.remove(o)
        obs.append(me)
    bm = bmesh.new()
    for me in obs:
        bm.from_mesh(me)
    me = bpy.data.meshes.new("Signs")
    bm.to_mesh(me)
    me.materials.clear()
    me.materials.append(bpy.data.materials.get("paint") or bpy.data.materials.new("paint"))
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    layer = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    layer.name = "UVMap"
    for p in me.polygons:
        for i in p.loop_indices:
            q = me.vertices[me.loops[i].vertex_index].co
            layer.uv[i].vector = (q.x + q.y, q.z)  # it is on a side that looks along the one or along the other
    ob = bpy.data.objects.new("Signs", me)
    bpy.context.collection.objects.link(ob)
    return ob


def finer(ob):
    """No face is longer than CELL, for what falls on it is kept at its corners."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(5):
        long = [e for e in bm.edges if e.calc_length() > CELL * 1.25]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()


def soot(s, p, n):
    """How black each corner is: what came out by a louvre or a door went every way alike, and lies on what looked at it."""
    out = np.zeros(len(p), np.float32)
    for e in s.stains:
        a, w = np.array(e["at"], np.float32), np.array(e["n"], np.float32)
        d = p - a
        off = d @ w
        flat = np.linalg.norm(d - off[:, None] * w, axis=1)
        k = np.exp(-(np.maximum(flat - e["wide"] / 2, 0) / (e["long"] * 0.42)) ** 2) * (np.abs(off) < 3.0) * np.clip(n @ w * 1.2 + 0.3, 0, 1)
        out = np.maximum(out, k * e["much"])
    return out


def finish(s, made, out):
    for o in made.values():
        o.data.validate()
    obs = [o for (_, k), o in made.items()] + [letters(s)]
    for (_, k), o in made.items():
        if k != FINE:
            finer(o)
    hullbake.start_cycles()
    mats = list(bpy.data.materials)
    for m in mats:
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        d, o = t.nodes.new("ShaderNodeBsdfDiffuse"), t.nodes.new("ShaderNodeOutputMaterial")
        g = {"leaf": 0.7, "crew": 0.45, "dark": 0.02}.get(m.name, 0.25)
        d.inputs[0].default_value = (g, g, g, 1)
        t.links.new(d.outputs[0], o.inputs[0])
    lamps = hullbake.lights(s)[0]
    scene = bpy.context.scene
    scene.world.light_settings.distance = 9.0
    scene.render.bake.target = "VERTEX_COLORS"
    for (_, k), o in made.items():
        o.visible_shadow = o.visible_diffuse = k != FINE
    obs[-1].visible_shadow = obs[-1].visible_diffuse = False
    # The lantern's own glass does not shade what it lights.
    kept = {o.name: {} for o in obs}
    far = [o for o in obs if o.name.startswith("Far")]
    for o in obs:
        o.data.color_attributes.active_color = o.data.color_attributes.new("told", "FLOAT_COLOR", "CORNER")
    for what, kind, samples, passes in (("open", "AO", 96, None), ("lamp", "DIFFUSE", 128, {"DIRECT"})):
        for q in lamps:
            q.hide_render = what != "lamp"
        for o in far:
            o.hide_render = False
        scene.cycles.samples = samples
        hullbake.only(obs)
        bpy.ops.object.bake(type=kind, **({"pass_filter": passes} if passes else {}))
        for o in obs:
            a = np.empty(len(o.data.loops) * 4, np.float32)
            o.data.color_attributes["told"].data.foreach_get("color", a)
            a = a.reshape(-1, 4)[:, :3].mean(1)
            if what == "open" and len(o.data.polygons):
                # A corner that a frame happens to cover is quite black, and would carry that half way across its plate.
                first, many, big = np.empty(len(o.data.polygons), np.int32), np.empty(len(o.data.polygons), np.int32), np.empty(len(o.data.polygons), np.float32)
                o.data.polygons.foreach_get("loop_start", first), o.data.polygons.foreach_get("loop_total", many), o.data.polygons.foreach_get("area", big)
                a = np.maximum(a, np.repeat(np.maximum.reduceat(a, first) * np.where(big > 0.25, 0.88 if o.name.startswith("Home") else 0.62, 0.0), many))
                if o.name.startswith("Home"):  # and where every corner of a side is covered, the plate would be darker than its neighbour for that alone
                    of = np.empty(len(o.data.polygons), np.int32)
                    o.data.polygons.foreach_get("material_index", of)
                    a = np.maximum(a, np.repeat(np.where((of == o.data.materials.find("shell")) & (big > 0.25), 0.85, 0.0), many))
            kept[o.name][what] = a
        print("line baked", what, flush=True)
    most = max(float(np.percentile(np.concatenate([kept[o.name]["lamp"] for o in obs if o.name.startswith("House")]), 99.0)), 1e-6)
    for o in obs:
        me = o.data
        co, nr = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        me.corner_normals.foreach_get("vector", nr)
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        game = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
        p, n = game(co.reshape(-1, 3))[idx], game(nr.reshape(-1, 3))
        part = np.zeros(len(me.loops), np.float32)
        if "part" in me.attributes:
            q, many = np.empty(len(me.polygons), np.float32), np.empty(len(me.polygons), np.int32)
            me.attributes["part"].data.foreach_get("value", q)
            me.polygons.foreach_get("loop_total", many)
            part = np.repeat(q, many)
            me.attributes.remove(me.attributes["part"])
        c = np.stack([part, soot(s, p, n), np.clip(kept[o.name]["open"], 0, 1), np.sqrt(np.clip(kept[o.name]["lamp"] / most, 0, 1))], -1)
        me.color_attributes.remove(me.color_attributes["told"])
        me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", c.astype(np.float32).ravel())
        print("line", o.name, "triangles", sum(len(q.vertices) - 2 for q in me.polygons), flush=True)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
        else:
            o.name = "Tom" + o.name + "Out"
    for m in bpy.data.materials:
        m.node_tree.nodes.clear()
        t = m.node_tree
        t.links.new(t.nodes.new("ShaderNodeBsdfPrincipled").outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_texcoords=True, export_normals=True, export_materials="EXPORT",
                              export_vertex_color="NAME", export_vertex_color_name="Color", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, export_yup=True, export_animations=False)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s, r = Tom(), random.Random(9)
    shaft(s, r), dock(s, r), still(s, r), torn(s, r), house(s, r), wings(s, r), strung(s), on_seams(s), inside(s), ropes(s)
    s.over(Vector((0, 231.0, 0)), Matrix.Rotation(math.pi, 3, "Z"))  # MillHome.DECK, and MillTurn.OVER
    home(s)
    finish(s, s.meshes(), sys.argv[sys.argv.index("--") + 1])
