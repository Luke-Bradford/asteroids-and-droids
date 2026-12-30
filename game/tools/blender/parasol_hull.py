"""The *Parasol* from outside: what hangs behind her deck, as it is seen from the *Harrow* and on the way over. The card is in
docs/superpowers/specs/2026-12-27-the-bright.md.

blender --background --factory-startup --python tools/blender/parasol_hull.py -- <parasol_hull.glb> [folder to leave the bakes in]
Then: python tools/parasol_skin.py <that folder>, which paints the pages.
Metres from the foot of her stem, as in mill/mill_parasol.gd: y up, towards the sun. What may not move: her deck, and what stands on it; and to the
-z side of her, between x 0 and x 60, nothing reaches past z -32, for that is the way in. What is in the section Copy stands for what others draw
when somebody is on her deck, and is put away then.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hullbake  # noqa: E402
from hullkit import BIG, FINE, SMALL, Ship, to_b  # noqa: E402

rnd = random.Random(12)
STEM = (5.0, 0.0)  # x and z of the trunk under the deck, and so of the push
SHADE = 60.0
#: The deck: its slab, and the tongue of it that goes out under the open side.
SLAB, TONGUE, TOP, FOOT = (-8.7, 43.3, -26.0, 18.0), (22.0, 36.0, 18.0, 22.2), -0.3, -1.9
#: The long wards: which way each points (degrees from +x, about the foot of the stem), and how many bays of eight it has.
WARDS = [(62.0, 4), (84.0, 5), (106.0, 5), (128.0, 3), (150.0, 3)]
WALK, LEVEL, WIDE, BAY, HEAD = 16.0, -6.0, 2.9, 5.0, 3.0  # how far out the round walk is; how far down; a ward's half width; a bay; and a ward's near end
CAPED = (1, 2)  # those that were still full when the seam went
FORKS, ARM_Z, ARM_Y, FIRST, NEXT = 6, -17.0, -5.2, -13.6, 6.3
WAYS = [(0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]


class Her(Ship):
    """A ship some parts of which are drawn lying straight and then turned to where they go."""
    m = Matrix.Identity(4)

    def put(self, v, f, mat, kind=BIG, uv=None, out=True):
        super().put(v, f, mat, kind, uv, out)
        s = self.sections[(self.at, kind)]
        for k in range(len(s["v"]) - len(v), len(s["v"])):
            s["v"][k] = self.m @ s["v"][k]

    def sign(self, mark, at, right, up, high):
        t = self.m.to_3x3()
        super().sign(mark, self.m @ Vector(at), t @ Vector(right), t @ Vector(up), high)

    def turned(self, at, way, profile, mat, n=40, kind=BIG, solid=True):
        """As hullkit has it, but which side is out is told by what it holds, and not by the line alone: a waist is a solid thing too."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(profile, profile[1:] + profile[:1]))
        holds = sum((b[1] - a[1]) * (a[0] ** 2 + a[0] * b[0] + b[0] ** 2) for a, b in zip(profile, profile[1:]))
        super().turned(at, way, profile, mat, n, kind, solid if (area > 0) == (holds > 0) else not solid)

    # --- small things there are many of

    def bolt(self, at, out, r=0.028):
        self.turned(at, out, [(r, -0.01), (r, r * 0.8), (r * 0.75, r), (0.0, r)], "frame", 6, SMALL)

    def strut(self, a, b, r, cable=True):
        """What pushes on something: a shoe at either end, a collar every few metres, and one cable strapped along it."""
        a, b = Vector(a), Vector(b)
        way, long = (b - a).normalized(), (b - a).length
        for x in (STEM[0] - 7.45, STEM[0] + 7.45):  # the two tanks that are still there
            for k in range(101):
                p = a.lerp(b, k / 100)
                assert not (-28.9 < p.y < -8.8) or math.hypot(p.x - x, p.z - STEM[1]) > 2.94 + 0.14 + r, ("through a tank", a, b, p)
        self.tube([a, b], r, "strut", 24, SMALL)
        for p, w in ((a, -way), (b, way)):
            self.turned(p, w, [(r, -1.1), (r + 0.05, -1.05), (r + 0.07, -0.55), (r + 0.26, -0.12), (r + 0.28, 0.04), (0.0, 0.05)], "steel", 24, SMALL)
            for k in range(8):
                o = way.cross(Vector((0, 1, 0))).normalized()
                q = k * math.tau / 8
                self.bolt(p + (o * math.cos(q) + o.cross(way) * math.sin(q)) * (r + 0.19) - w * 0.22, -w, 0.032)
        side = way.cross(Vector((0, 1, 0))).normalized()
        n = max(2, round(long / 3.6))
        for k in range(1, n):
            c = a + way * long * k / n
            wide = 0.5 if k == n // 2 else 0.16
            self.ring(c, way, r + 0.03, wide, 0.09, "steel" if wide > 0.3 else "strap", 24, SMALL)
            if k % 2 == 1:  # something to go up it by
                o = side.cross(way)
                self.grab(c + way * 0.35 - o * r, c + way * 0.80 - o * r, -o, "rail", 0.022, 0.13)
            if cable:
                self.beam(c + side * (r + 0.02), c + side * (r + 0.15), 0.10, 0.12, "steel")
        if cable:
            self.tube([a + way * 1.0 + side * (r - 0.02)] + [a + way * long * k / (2 * n) + side * (r + (0.10 if k % 2 == 0 else 0.075)) for k in range(1, 2 * n)] + [b - way * 1.0 + side * (r - 0.02)], 0.035, "rubber", 6, SMALL)


    def grab(self, a, b, out, mat="rail", r=0.026, off=0.16):
        """A handle, with its two feet."""
        a, b, o = Vector(a), Vector(b), Vector(out).normalized() * off
        self.wire(a, a + o, r, mat)
        self.wire(a + o, b + o, r, mat)
        self.wire(b + o, b, r, mat)

    def hatch(self, at, out, r, mat="door", dogs=8, glass=0.0):
        """A round door: a coaming, a leaf domed a little, dogs round it, and a handle."""
        at, out = Vector(at), Vector(out).normalized()
        n = 64 if r > 1 else 32
        self.turned(at, out, [(r + 0.02, 0.0), (r + 0.30, 0.0), (r + 0.30, 0.16), (r + 0.22, 0.24), (r + 0.06, 0.24), (r + 0.02, 0.18), (r + 0.02, 0.06)], "bare" if r > 1 else "frame", n, SMALL)
        step = [(r * 0.94, 0.11), (r * 0.74, 0.15), (r * 0.73, 0.19), (r * 0.67, 0.20), (r * 0.66, 0.165), (r * 0.6, 0.17)] if r > 1 else [(r * 0.94, 0.11), (r * 0.6, 0.17)]
        self.turned(at, out, [(r, 0.05)] + step + [(max(glass, 0.0), 0.19)] + ([(0.0, 0.19)] if not glass else []), mat, n, SMALL)
        if glass:
            self.turned(at, out, [(glass + 0.07, 0.17), (glass + 0.07, 0.24), (glass, 0.24), (glass, 0.17)], "frame", 24, SMALL)
            self.pane(at, out, glass, 0.18)
        s = out.cross(Vector((0, 1, 0)) if abs(out.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t = s.cross(out)
        for k in range(dogs):
            a = (k + 0.5) * math.tau / dogs
            o = s * math.cos(a) + t * math.sin(a)
            p, q = at + o * (r - 0.14) + out * 0.20, at + o * (r + 0.22) + out * 0.27
            if r > 1:
                if k == 2:  # one was never turned home
                    p = q + (o.cross(out) * 0.85 + o * 0.1) * 0.36
                self.turned(q - o * 0.06 + out * 0.02, out, [(0.07, 0.0), (0.07, 0.05), (0.04, 0.07), (0.0, 0.07)], "bare", 10, SMALL)
            self.beam(p, q, 0.10, 0.07, "steel")
        if r > 1:
            self.leaf(at, out, s, t, r)
            return
        e = t * (r * 0.62)
        self.grab(at + e - s * 0.22 + out * 0.15, at + e + s * 0.22 + out * 0.15, out)

    def leaf(self, at, out, s, t, r):
        """What a door as wide as a stretcher has on it besides: the two arms it swings on, a bar to pull it by at either hand, and the valve that is
        opened first, with its red grip."""
        for e in (-0.42, 0.42):
            a, b = at + t * e + s * (r + 0.42), at + t * e * 0.8 + s * r * 0.30
            self.beam(a + out * 0.14, b + out * 0.26, 0.20, 0.10, "frame")
            self.beam(b + out * 0.10 - s * 0.10, b + out * 0.27 + s * 0.10, 0.26, 0.20, "steel")
            self.beam(a - t * 0.20 + out * 0.14, a + t * 0.20 + out * 0.14, 0.17, 0.17, "steel")
            self.beam(a - t * 0.26 + out * 0.02, a + t * 0.26 + out * 0.02, 0.34, 0.05, "bare", SMALL, out)
            for x in (-0.12, 0.12):
                for y in (-0.21, 0.21):
                    self.bolt(a + s * x + t * y + out * 0.045, out)
        for e in (-1, 1):
            self.grab(at + t * e * r * 0.56 - s * 0.42 + out * 0.16, at + t * e * r * 0.56 + s * 0.42 + out * 0.16, out, "rail", 0.034, 0.17)
        for k in range(48):  # what the ring is held on by
            q = (k + 0.5) * math.tau / 48
            self.bolt(at + (s * math.cos(q) + t * math.sin(q)) * (r + 0.14) + out * 0.24, out, 0.024)
        v = at - s * r * 0.52
        self.turned(v, out, [(0.15, 0.10), (0.15, 0.24), (0.11, 0.28), (0.0, 0.29)], "steel", 20, SMALL)
        self.beam(v + out * 0.31 - t * 0.04, v + out * 0.31 + t * 0.30, 0.05, 0.04, "steel")
        self.beam(v + out * 0.31 + t * 0.20, v + out * 0.31 + t * 0.44, 0.07, 0.07, "grip")

    def pane(self, at, out, r, h):
        self.turned(at, out, [(r, h), (r * 0.6, h + 0.004), (0.0, h + 0.006)], "glass", 24, SMALL)

    def port(self, at, out, r=0.34):
        self.turned(at, out, [(r, 0.0), (r + 0.14, 0.0), (r + 0.14, 0.09), (r + 0.09, 0.13), (r, 0.10)], "frame", 20, SMALL)
        self.pane(at, out, r, 0.04)

    def arc(self, mid, a, b, r, frm, to, thick, mat, n=10, band=0.36):
        """A bent band: about `mid`, in the plane of `a` and `b`, from one angle to another (degrees)."""
        mid, a, b = Vector(mid), Vector(a), Vector(b)
        at = lambda d: mid + (a * math.cos(math.radians(d)) + b * math.sin(math.radians(d))) * r
        up = a.cross(b)
        for k in range(n):
            self.beam(at(frm + (to - frm) * k / n), at(frm + (to - frm) * (k + 1) / n), thick, band, mat, SMALL, up)

    def line(self, points, mat="rope", r=0.022):
        for a, b in zip(points, points[1:]):
            self.wire(a, b, r, mat)


def pod(s, wide, y0, y1, long, r, mat, belts=(), nose=1.0):
    """A house with air in it: flat where it may be and round where it must be, drawn along z about its middle, with hoops where it is told."""
    def ring(grow, w=wide / 2, a=y0, b=y1):
        out, q = [], max(0.1, r + grow)
        for cx, cy, frm in ((w + grow - q, b + grow - q, 0), (-w - grow + q, b + grow - q, 90), (-w - grow + q, a - grow + q, 180), (w + grow - q, a - grow + q, 270)):
            out += [(cx + q * math.cos(math.radians(frm + 90 * i / 6)), cy + q * math.sin(math.radians(frm + 90 * i / 6))) for i in range(7)]
        return out
    ends = [(math.sin(i * math.pi / 10), math.cos(i * math.pi / 10)) for i in range(6)]
    cut = [(-long / 2 + nose * (1 - u), ring(-nose * (1 - c))) for u, c in [(a, b) for b, a in ends]]
    s.loft(cut + [(-z, q) for z, q in cut[::-1]], mat, True, BIG)
    for z in belts:
        s.loft([(z - 0.17, ring(0.02)), (z - 0.17, ring(0.13)), (z + 0.17, ring(0.13)), (z + 0.17, ring(0.02))], "frame", False, SMALL)
        # Where its two ends are drawn together.
        x = -wide * 0.22
        for e in (-0.16, 0.16):
            s.box(x + e - 0.07, x + e + 0.07, y0 - 0.34, y0 - 0.08, z - 0.15, z + 0.15, "steel", 0.02, SMALL)
        s.wire((x - 0.34, y0 - 0.25, z), (x + 0.34, y0 - 0.25, z), 0.035, "bare")


# --- the deck from below -------------------------------------------------------------------------

def deck(s):
    s.on("Deck")
    x0, x1, z0, z1 = SLAB
    s.box(x0, x1, FOOT, TOP, z0, z1, "under", 0.16, BIG)
    a, b, c, d = TONGUE
    s.box(a, b, FOOT + 0.3, TOP - 0.01, c - 0.2, d, "under", 0.14, BIG)
    # What it is stiffened by. Where a house is hung under it these run into the roof of that.
    for k in range(9):
        z = z0 + 2.0 + k * 5.0
        s.beam((x0 + 0.5, FOOT - 0.30, z), (x1 - 0.5, FOOT - 0.30, z), 0.30, 0.62, "frame")
    for x in (-4.0, 19.6, 21.6, 30.0, 38.0):
        s.beam((x, FOOT - 0.20, z0 + 0.12), (x, FOOT - 0.20, z1 - 0.12), 0.24, 0.42, "frame")
        for z in (z0 + 0.10, z1 - 0.10):
            s.box(x - 0.34, x + 0.34, FOOT - 0.46, FOOT + 0.05, z - 0.05, z + 0.05, "steel", 0.02, SMALL)
    # Pipes and cables from the plant to wherever they go, clipped up under it.
    for k, (z, r, mat) in enumerate(((14.8, 0.16, "lag"), (15.3, 0.10, "pipe"), (15.7, 0.10, "pipe"), (16.4, 0.20, "lag"))):
        s.tube([(41.0 - k, FOOT - 0.75, z), (17.0, FOOT - 0.75, z), (10.0 - k, FOOT - 0.75, z), (10.0 - k, LEVEL + 1.4, 13.6)], r, mat, 8, SMALL)
    for x in range(12, 42, 4):
        s.beam((x, FOOT - 0.62, 14.4), (x, FOOT - 0.62, 16.8), 0.12, 0.10, "steel")
    # Lines to go along her edge by, on the two sides one comes from.
    for p, q, o in (((x0 + 1, -1.0, z0), (x1 - 1, -1.0, z0), (0, 0, -1)), ((x0, -1.0, z0 + 1), (x0, -1.0, z1 - 1), (-1, 0, 0)), ((x1, -1.0, z1 - 1), (x1, -1.0, z0 + 1), (1, 0, 0))):
        p, q, o = Vector(p), Vector(q), Vector(o) * 0.2
        n = round((q - p).length / 3.2)
        for k in range(n + 1):
            c = p.lerp(q, k / n)
            s.wire(c, c + o, 0.03, "rail")
            if k:
                s.wire(p.lerp(q, (k - 1) / n) + o, c + o, 0.024, "rail")


# --- where people were brought -------------------------------------------------------------------

def receiving(s):
    s.on("Door")
    x0, x1, y0, y1, z0, z1 = -8.0, 16.0, -7.4, FOOT, -25.6, -13.0
    s.m = Matrix.Translation(((x0 + x1) / 2, 0, (z0 + z1) / 2)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    pod(s, z1 - z0, y0, y1 + 0.1, x1 - x0, 0.85, "hull", (-10.75, 2.6, 10.55), 0.85)
    s.m = Matrix.Identity(4)
    out = Vector((0, 0, -1))
    mid = Vector((11.6, -4.75, z0))
    s.hatch(mid, out, 1.55, "door", 12, 0.24)
    # The board: where whoever brought somebody laid them down. It folds up over the door, and was left out.
    y = -6.75
    for i in range(6):  # in pieces, for a small thing has its light only at its corners, and these lie in the dark
        for j in range(4):
            s.box(9.7 + 3.8 / 6 * i, 9.7 + 3.8 / 6 * (i + 1), y - 0.06, y, z0 - 2.9 + 0.6625 * j, z0 - 2.9 + 0.6625 * (j + 1), "board", 0, SMALL)
    for x in (10.33, 10.97, 11.6, 12.23, 12.87):  # its back: ribs, and a frame round it
        s.beam((x, y - 0.10, z0 - 2.86), (x, y - 0.10, z0 - 0.29), 0.06, 0.09, "steel")
    for z in (z0 - 2.86, z0 - 1.55, z0 - 0.29):
        s.beam((9.74, y - 0.09, z), (13.46, y - 0.09, z), 0.07, 0.07, "steel")
    for k in (0, 1, 2, 4):  # a mat on it, in five pieces, of which one was taken
        a = 10.02 + k * 0.634
        s.box(a, a + 0.625, y - 0.01, y + 0.055, z0 - 2.72, z0 - 0.42, "cloth", 0.03, SMALL)
    for j in range(5):  # what it lay on, clear of its neighbours, whose shade at two far corners would be drawn right across
        s.box(11.96, 12.51, y - 0.01, y + 0.012, z0 - 2.70 + 0.452 * j, z0 - 2.70 + 0.452 * (j + 1), "board", 0, SMALL)
    for x in (9.7, 13.5):
        s.beam((x, y - 0.05, z0 - 0.05), (x, y - 0.05, z0 - 3.0), 0.12, 0.22, "frame")
        s.beam((x, y - 0.42, z0 + 0.32), (x, y - 0.12, z0 - 2.2), 0.09, 0.09, "steel")
        s.box(x - 0.13, x + 0.13, y - 0.60, y - 0.24, z0 + 0.02, z0 + 0.34, "bare", 0.03, SMALL)
        for q in (-0.35, -0.65, -2.6):
            s.bolt((x + (0.06 if x > 11 else -0.06), y - 0.05, z0 + q), (1 if x > 11 else -1, 0, 0))
        s.tube([(x, y - 0.02, z0 - 0.4), (x, y + 0.66, z0 - 0.49), (x, y + 0.73, z0 - 0.52), (x, y + 0.75, z0 - 0.60), (x, y + 0.75, z0 - 2.60), (x, y + 0.73, z0 - 2.68), (x, y + 0.66, z0 - 2.71), (x, y - 0.02, z0 - 2.85)], 0.03, "rail", 8, SMALL)
    for k in range(4):  # straps to hold them on it, laid out straight
        z = z0 - 0.75 - k * 0.62
        ways = [(9.88, y + 0.045)] + [(10.05 + 0.17 * i, y + 0.075 + 0.05 * max(0.0, noise.noise((i * 0.31, k * 3.7, 2.0)))) for i in range(20)] + [(13.36, y + 0.045)]
        for (xa, ya), (xb, yb) in zip(ways, ways[1:]):
            s.slab([(xa, ya, z - 0.05), (xa, ya, z + 0.05), (xb, yb, z + 0.05), (xb, yb, z - 0.05)], 0.012, "webbing", SMALL)
        for x in (9.88, 13.36):
            s.tube([(x, y + 0.045, z - 0.10), (x, y + 0.045, z + 0.10)], 0.022, "bare", 8, SMALL)
            for e in (-0.10, 0.10):
                s.box(x - 0.035, x + 0.035, y - 0.01, y + 0.075, z + e - 0.015, z + e + 0.015, "bare", 0, SMALL)
        c = 11.3 + 0.45 * math.sin(k * 2.3)  # each let go of where whoever was under it was let out
        for e in (-0.09, 0.0, 0.09):
            s.beam((c + e, y + 0.13, z - 0.085), (c + e, y + 0.13, z + 0.085), 0.025, 0.025, "bare")
        for e in (-0.085, 0.085):
            s.beam((c - 0.10, y + 0.13, z + e), (c + 0.10, y + 0.13, z + e), 0.022, 0.03, "bare")
        tail = [(c + 0.08 + 0.09 * i, y + 0.13 + 0.05 * i - 0.006 * i * i, z + 0.012 * i * (1 if k % 2 else -1)) for i in range(6)]
        for q, w in zip(tail, tail[1:]):
            s.slab([(q[0], q[1], q[2] - 0.045), (q[0], q[1], q[2] + 0.045), (w[0], w[1], w[2] + 0.045), (w[0], w[1], w[2] - 0.045)], 0.008, "webbing", SMALL)
    s.tube([(9.9, y + 0.12, z0 - 3.0), (13.3, y + 0.12, z0 - 3.0)], 0.032, "grip", 10, SMALL)
    for x in (9.93, 11.03, 12.17, 13.27):
        s.box(x - 0.03, x + 0.03, y - 0.05, y + 0.17, z0 - 3.05, z0 - 2.95, "steel", 0.01, SMALL)
        s.box(x - 0.07, x + 0.07, y - 0.08, y + 0.02, z0 - 2.98, z0 - 2.88, "steel", 0.01, SMALL)
        for e in (-0.045, 0.045):
            s.bolt((x + e, y + 0.02, z0 - 2.93), (0, 1, 0), 0.014)
    s.sign("name", (0.7, -4.1, z0 - 0.012), (-1, 0, 0), (0, 1, 0), 2.25)
    s.sign("board", (0.9, -6.0, z0 - 0.012), (-1, 0, 0), (0, 1, 0), 0.55)
    s.sign("line", (8.55, -6.28, z0 - 0.012), (-1, 0, 0), (0, 1, 0), 0.23)  # at the foot of them
    s.port((7.62, -4.75, z0), out, 0.30)  # from where somebody looked out for whoever was coming
    s.port((x1, -4.6, -21.6), (1, 0, 0), 0.30)
    # The one lamp of hers there still is, on its neck under the edge of the deck, and the dark plate that it runs off.
    s.tube([(5.4, -1.1, -26.0), (5.4, -1.1, -27.1), (5.2, -1.45, -27.7), (5.0, -1.8, -27.9)], 0.055, "steel", 6, SMALL)
    way = Vector((3.6, -4.9, -25.6)) - Vector((5.0, -1.8, -27.9))
    s.turned((5.0, -1.8, -27.9), way, [(0.0, -0.16), (0.10, -0.16), (0.14, -0.06), (0.26, 0.10), (0.28, 0.24), (0.265, 0.24), (0.24, 0.10), (0.0, 0.04)], "steel", 20, SMALL)
    s.turned((5.0, -1.8, -27.9), way, [(0.20, 0.09), (0.12, 0.13), (0.0, 0.14)], "lamp", 14, SMALL)
    s.lamps.append({"at": tuple(Vector((5.0, -1.8, -27.9)) + way.normalized() * 0.26), "way": tuple(way.normalized()), "watts": 90.0, "cone": 128, "group": 2, "wide": 0.22})
    s.box(5.24, 5.56, -1.26, -0.94, -26.06, -25.98, "steel", 0.02, SMALL)
    for a in (-1, 1):
        for b in (-1, 1):
            s.bolt((5.4 + a * 0.11, -1.1 + b * 0.11, -26.06), (0, 0, -1), 0.022)
    s.slab([(6.1, -0.52, -26.05), (7.1, -0.52, -26.05), (7.1, -0.40, -26.55), (6.1, -0.40, -26.55)], 0.05, "fin", SMALL)
    s.tube([(6.6, -0.55, -26.1), (6.5, -0.80, -26.05), (6.2, -0.98, -26.04), (5.85, -1.05, -26.04), (5.5, -1.08, -26.05)], 0.022, "rubber", 5, SMALL)
    # The way in: two lines from the board up the face of her and over the edge, on stand-offs, with a paddle at each to be found by in the dark.
    for x in (8.45, 9.45):
        pts = [(x, -5.7, z0 - 0.30), (x, -4.2, z0 - 0.42), (x, -2.4, z0 - 0.80), (x, -1.1, -26.55), (x, -0.42, -26.50)]
        s.line(pts, "rope", 0.024)
        for q in pts:
            q = Vector(q)
            to = z0 + 0.08 if q.y < FOOT else -26.0
            s.wire(q, (q.x, q.y, to), 0.030, "rail")
            s.box(q.x - 0.09, q.x + 0.09, q.y - 0.09, q.y + 0.09, min(to, z0 if q.y < FOOT else to) - 0.03, to + 0.02, "bare", 0.01, SMALL)
            for e in (-0.055, 0.055):
                s.bolt((q.x + e, q.y - e, min(to, z0 if q.y < FOOT else to) - 0.028), (0, 0, -1), 0.018)
            s.box(q.x - 0.07, q.x + 0.07, q.y - 0.11, q.y + 0.11, q.z - 0.035, q.z - 0.015, "paddle", 0, SMALL)
    # And a line that hangs out from the board for whoever comes in short of it, with a float at the end.
    pts = [(12.9, y, z0 - 2.95)]
    for k in range(1, 23):
        u = k / 22
        pts.append((12.9 + 1.5 * math.sin(u * 4.4) * u, y - 9.5 * u, z0 - 2.95 - 1.1 * math.sin(u * 2.6) - 0.35 * math.sin(u * 9) * u))
    s.line(pts, "rope", 0.022)
    s.turned(pts[-1], (0, -1, 0), [(0.05, -0.30), (0.05, -0.20)] + [(0.05 + 0.17 * math.cos(q), 0.20 * math.sin(q)) for q in [(-80 + 16 * i) * math.pi / 180 for i in range(11)]] + [(0.05, 0.20), (0.05, 0.30), (0.0, 0.31)], "paddle", 28, SMALL)
    s.ring(pts[-1], (0, -1, 0), 0.222, 0.07, 0.02, "strap", 28)
    for a, b, o in (((-7.2, -7.05, z0 + 0.0), (8.0, -7.05, z0), (0, -0.3, -1)), ((x0, -6.2, -24.4), (x0, -6.2, -20.0), (-1, 0, 0))):
        a, b = Vector(a), Vector(b)
        n = max(1, round((b - a).length / 1.7))
        for k in range(n):
            s.grab(a.lerp(b, (k + 0.12) / n), a.lerp(b, (k + 0.88) / n), o)
    # Underneath: two lids over what is worked on from outside.
    for x in (-3.0, 4.0):
        s.box(x - 0.72, x + 0.72, y0 - 0.06, y0 + 0.05, -20.62, -18.38, "frame", 0.03, SMALL)
        s.box(x - 0.55, x + 0.55, y0 - 0.10, y0 + 0.05, -20.45, -18.55, "hull", 0.06, SMALL)
        s.grab((x - 0.25, y0 - 0.10, -20.25), (x + 0.25, y0 - 0.10, -20.25), (0, -1, 0))
        for z in (-20.1, -19.5, -18.9):
            for e in (-1, 1):
                s.beam((x + e * 0.46, y0 - 0.12, z), (x + e * 0.68, y0 - 0.08, z), 0.09, 0.05, "steel")
        for e in (-1, 1):  # and the rails one held on by there
            s.grab((x + e * 1.0, y0, -20.3), (x + e * 1.0, y0, -18.7), (0, -1, 0), "rail", 0.03, 0.2)
    # What feeds the arm goes along her belly, clipped down, by way of three boxes.
    for w in (0.0, 0.14):
        s.tube([(-7.0, y0 - 0.02, -15.2 + w), (-6.6, y0 - 0.09, -15.2 + w), (5.0, y0 - 0.09, -15.2 + w), (5.3, y0 - 0.09, -15.5 + w), (14.2, y0 - 0.09, -15.5 + w), (14.5, y0 - 0.02, -15.5 + w)], 0.045 if w else 0.065, "lag" if w else "pipe", 6, SMALL)
    for k in range(24):
        x, z = -6.4 + k * 0.86, -15.13 if k < 13 else -15.43
        s.box(x - 0.05, x + 0.05, y0 - 0.16, y0 + 0.02, z - 0.20, z + 0.20, "steel", 0.02, SMALL)
    for x, z, w in ((-3.4, -14.6, 0.9), (1.7, -14.7, 0.6), (10.2, -14.9, 1.1)):
        s.box(x - w / 2, x + w / 2, y0 - 0.26, y0 + 0.02, z - 0.35, z + 0.30, "tank", 0.05, SMALL)
        s.tube([(x, y0 - 0.12, z - 0.33), (x, y0 - 0.12, z - 0.62)], 0.05, "pipe", 6, SMALL)
        for a in (-1, 1):
            for b in (-0.27, 0.22):
                s.bolt((x + a * (w / 2 - 0.08), y0 - 0.26, z + b), (0, -1, 0), 0.022)
    s.tube([(STEM[0], -5.0, z1 + 0.2), (STEM[0], -5.0, -3.0)], 1.5, "quilt", 20, BIG)
    for z in (-12.2, -9.2, -6.2):
        s.ring((STEM[0], -5.0, z), (0, 0, 1), 1.52, 0.30, 0.22, "frame", 24)


# --- the stem goes on down: plant, tanks and the bell ---------------------------------------------

def trunk(s):
    s.on("Stem")
    x, z = STEM
    down = (0, -1, 0)
    s.turned((x, 0, z), down, [(0.0, 1.8), (4.2, 1.8), (4.2, 8.0)], "hull", 48)
    s.turned((x, 0, z), down, [(4.2, 8.0), (4.05, 8.25), (4.05, 13.4), (4.2, 13.65)], "quilt", 48)
    s.turned((x, 0, z), down, [(4.2, 13.65), (4.2, 20.4), (3.3, 22.6), (3.3, 27.4), (2.5, 29.0), (0.0, 29.0)], "hull", 48)
    for y in (4.9, 8.0, 13.65, 17.0, 20.4, 22.6, 27.4):
        r = 4.2 if y < 21 else 3.3
        s.ring((x, -y, z), down, r + 0.05, 0.34, 0.20, "frame", 48)
    for k in range(10):  # stringers over the waist, where the push goes up into her
        a = k * math.tau / 10 + 0.2
        c, d = math.cos(a), math.sin(a)
        s.beam((x + c * 4.24, -14.0, z + d * 4.24), (x + c * 4.24, -20.2, z + d * 4.24), 0.16, 0.16, "frame", SMALL, (c, 0, d))
        s.beam((x + c * 4.2, -20.4, z + d * 4.2), (x + c * 3.36, -22.6, z + d * 3.36), 0.16, 0.16, "frame", SMALL, (c, 0, d))
    bell = [(1.5, 28.9), (1.55, 30.0), (0.95, 31.0), (1.25, 32.0), (2.2, 33.7), (3.2, 35.9), (3.95, 38.0), (4.35, 39.6)]
    s.turned((x, 0, z), down, bell + [(r - 0.09, h) for r, h in bell[:1:-1]] + [(0.0, 30.9)], "bell", 48)
    for r, h in ((1.32, 32.0), (2.26, 33.7), (3.26, 35.9), (3.99, 38.0), (4.37, 39.5)):
        s.ring((x, -h, z), down, r + 0.04, 0.16, 0.13, "bell", 48)
    for k in range(6):  # what fed it
        a = k * math.tau / 6 + 0.5
        c, d = math.cos(a), math.sin(a)
        s.tube([(x + c * 2.4, -28.4, z + d * 2.4), (x + c * 2.5, -29.9, z + d * 2.5), (x + c * 1.7, -31.0, z + d * 1.7), (x + c * 1.35, -32.0, z + d * 1.35)], 0.13, "pipe", 8, SMALL)
    # Four tanks came with her. Two are dry, and two were let go on the way in; their arms were never shut again.
    for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        o, t = Vector((dx, 0, dz)), Vector((-dz, 0, dx))
        c = Vector((x, 0, z)) + o * 7.45
        full = k < 2
        if full:
            r, y0, y1 = 2.9, 9.0, 28.6
            dome = [(0.0, 0.0), (r * 0.42, 0.14), (r * 0.74, 0.55), (r * 0.94, 1.25), (r, 2.1)]
            s.turned(c, down, [(q, y0 + h) for q, h in dome] + [(q, y1 - h) for q, h in dome[::-1]], "tank", 40)
            s.turned(c, down, [(0.0, y1 - 0.02), (0.5, y1 - 0.02), (0.5, y1 + 0.32), (0.0, y1 + 0.32)], "steel", 16, SMALL)
            s.tube([c + Vector((0, -y1 - 0.25, 0)), c + Vector((0, -y1 - 0.9, 0)), c - o * 3.4 + Vector((0, -y1 - 1.0, 0)), c - o * 4.9 + Vector((0, -y1 + 0.4, 0))], 0.22, "lag", 8, SMALL)
            s.tube([c - o * 2.96 + t * 0.5 + Vector((0, -10.6, 0)), c - o * 2.96 + t * 0.5 + Vector((0, -26.6, 0))], 0.10, "pipe", 6, SMALL)
        for y in (12.4, 18.7, 25.0):
            m = c + Vector((0, -y, 0))
            hub = 4.2 if y < 21 else 3.3
            for e in (-1, 1):  # two struts to each
                s.beam(Vector((x, -y, z)) + o * hub * 0.93 + t * e * 1.5, m - o * 2.35 + t * e * 1.95, 0.24, 0.30, "frame")
            if full:
                s.ring(m, down, 2.94, 0.30, 0.14, "frame", 40)
            else:  # the two halves of the strap, swung back
                s.arc(m, -o, t, 3.0, -48, 48, 0.12, "frame", 8)
                swing = rnd.uniform(24, 34)
                for e in (-1, 1):
                    hinge = m - o * 3.0 * math.cos(math.radians(48)) + t * e * 3.0 * math.sin(math.radians(48))
                    turn = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(e * swing), 4, Vector((0, 1, 0))) @ Matrix.Translation(-hinge)
                    s.m, was = turn, s.m
                    s.arc(m, -o, t * e, 3.0, 50, 104, 0.18, "frame", 8, 0.46)
                    # The jaw that held it to its other half.
                    q, w = math.radians(103), math.radians(112)
                    end, on = m + (-o * math.cos(q) + t * e * math.sin(q)) * 3.0, m + (-o * math.cos(w) + t * e * math.sin(w)) * 3.0
                    s.beam(end, on, 0.34, 0.60, "steel", SMALL, Vector((0, 1, 0)))
                    s.wire(on - Vector((0, 0.30, 0)), on + Vector((0, 0.30, 0)), 0.07, "bare")
                    s.m = was
                    s.beam(hinge + Vector((0, 0.2, 0)), hinge - Vector((0, 0.2, 0)), 0.30, 0.30, "steel")
    # Small jets to turn her by, four and four.
    for k in range(4):
        a = math.radians(45 + 90 * k)
        o = Vector((math.cos(a), 0, math.sin(a)))
        for e in (-1, 1):
            c = Vector((x, -25.2, z)) + o * 3.35
            w = (Vector((-o.z, 0, o.x)) * e + o * 0.35).normalized()
            s.turned(c + w * 0.18, w, [(0.10, 0.0), (0.14, 0.12), (0.26, 0.52), (0.23, 0.52), (0.10, 0.14), (0.0, 0.10)], "bell", 12, SMALL)
        s.box(c.x - 0.25, c.x + 0.25, -25.5, -24.9, c.z - 0.25, c.z + 0.25, "frame", 0.05, SMALL)
    for a, y0, y1 in ((-100, 2.6, 13.4), (-100, 14.2, 28.4)):  # up her side
        o = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        r = 4.2 if y1 < 14 else 4.2
        s.ladder(Vector((x, -y1 if y1 < 14 else -20.2, z)) + o * r, Vector((x, -y0, z)) + o * r, o, "rail", False)
    s.hatch(Vector((x, -10.8, z)) + Vector((-0.62, 0, -0.785)) * 4.05, (-0.62, 0, -0.785), 0.62, "door", 8, 0.16)


# --- air, water, warmth, and the nurses ------------------------------------------------------------

def plant(s):
    s.on("Plant")
    x0, x1, z0, z1 = 22.6, 42.4, -20.6, 13.6
    s.m = Matrix.Translation(((x0 + x1) / 2, 0, (z0 + z1) / 2))
    pod(s, x1 - x0, -6.7, FOOT + 0.1, z1 - z0, 1.5, "hull", (-13.4, -6.8, -0.2, 6.4, 13.0), 1.1)
    s.m = Matrix.Translation((32.5, 0, -2.7))
    pod(s, 13.0, -8.1, -5.6, 26.4, 0.7, "under", (-9.9, 0.0, 9.9), 0.6)
    s.m = Matrix.Identity(4)
    # Pads laid on it where somebody has to kneel, and what runs along its belly.
    for z in (-18.6, 11.6):
        for x in (27.0, 32.5, 38.0):
            s.box(x - 2.0, x + 2.0, -6.76, -6.6, z - 1.0, z + 1.0, "frame", 0.03, SMALL)
            for k in range(4):
                s.box(x - 1.88 + k * 0.945, x - 0.955 + k * 0.945, -6.86, -6.6, z - 0.88, z + 0.88, "cloth", 0.06, SMALL)
            for q in (z - 0.5, z + 0.5):
                s.box(x - 1.98, x + 1.98, -6.875, -6.70, q - 0.05, q + 0.05, "webbing", 0, SMALL)
    for x, r in ((23.9, 0.13), (24.3, 0.08), (24.6, 0.08)):
        s.tube([(x, -6.62, -17.6), (x, -6.86, -17.2), (x, -6.86, 10.6), (x, -6.62, 11.0)], r, "lag" if r > 0.1 else "pipe", 7, SMALL)
    for z in (-17.75, 11.15):  # and what they go in by
        s.box(23.6, 24.85, -6.98, -6.55, z - 0.28, z + 0.28, "steel", 0.04, SMALL)
    for k in range(6):
        s.port((26.2 + 2.5 * k, -4.2, z0), (0, 0, -1), 0.36)
    for k in range(5):
        s.port((x1, -4.2, -15.0 + 5.6 * k), (1, 0, 0), 0.36)
    s.hatch((40.6, -4.9, z0), (0, 0, -1), 0.72, "door", 8, 0.15)
    for k in range(4):
        s.grab((38.9 + k * 0.02, -5.9 + k * 0.62, z0), (39.5 + k * 0.02, -5.9 + k * 0.62, z0), (0, 0, -1))
    s.line([(24.2, -5.3, z0 - 0.35), (39.2, -5.3, z0 - 0.35)], "rail", 0.028)
    for k in range(6):
        s.wire((24.2 + 3 * k, -5.3, z0), (24.2 + 3 * k, -5.3, z0 - 0.35), 0.028, "rail")
    s.tube([(8.6, LEVEL, 2.5), (x0 + 0.2, LEVEL + 0.6, 2.5)], 1.4, "quilt", 20, BIG)
    for x in (10.0, 13.2, 16.4, 19.6):
        s.ring((x, LEVEL + 0.6 * (x - 8.6) / 14, 2.5), (1, 0, 0), 1.42, 0.28, 0.2, "frame", 24)
    # Bottles, white and round, each in a ring.
    for k, z in enumerate((-13.8, -9.6, -5.4, -1.2)):
        c = Vector((18.9, -5.0, z))
        r = 1.9
        s.turned(c, (0, -1, 0), [(r * math.sin(a), -r * math.cos(a)) for a in (i * math.pi / 14 for i in range(15))], "tank", 28)
        s.ring(c, (0, -1, 0), r + 0.05, 0.22, 0.12, "frame", 28)
        for a in range(4):
            q = a * math.tau / 4 + 0.785
            s.beam(c + Vector((math.cos(q) * 1.95, 0, math.sin(q) * 1.95)), (c.x + math.cos(q) * 1.6, FOOT - 0.1, c.z + math.sin(q) * 1.6), 0.12, 0.12, "steel")
        s.tube([c + Vector((0, -r + 0.02, 0)), c + Vector((0, -r - 0.35, 0)), c + Vector((1.5, -r - 0.35, 0)), (x0 + 0.1, -6.0, z)], 0.08, "pipe", 6, SMALL)
    # Three fins, edge on to the sun. One does. One was never needed, and is folded still.
    for k, z in enumerate((-12.6, -2.7, 7.2)):
        wide, one, n = (26.2, 38.8), 2.15, 5
        if k == 1:
            for i in range(n):
                s.box(wide[0], wide[1], -8.75 - i * 0.17, -8.63 - i * 0.17, z - one / 2 + 0.03 * i, z + one / 2 + 0.03 * i, "fin", 0.03, SMALL if i < n - 1 else BIG)
            for x in (28.4, 32.5, 36.6):
                s.box(x - 0.09, x + 0.09, -9.62, -8.05, z - one / 2 - 0.10, z + one / 2 + 0.14, "strap", 0, SMALL)
            continue
        y = -8.6
        for x in (28.0, 32.5, 37.0):
            s.tube([(x, -8.0, z), (x, y + 0.02, z)], 0.11, "steel", 8, SMALL)
        s.tube([(wide[0] - 0.2, y, z), (wide[1] + 0.2, y, z)], 0.17, "pipe", 10, SMALL)
        lean = 0.0
        for i in range(n):  # as a screen stands, never quite straight
            to = (0.17 if i % 2 else -0.17) + rnd.uniform(-0.03, 0.03)
            a, b = z + lean, z + lean + to
            s.slab([(wide[0], y - 0.12, a), (wide[1], y - 0.12, a), (wide[1], y - one + 0.06, b), (wide[0], y - one + 0.06, b)], 0.07, "fin", BIG)
            y, lean = y - one, lean + to
            s.tube([(wide[0] - 0.1, y, z + lean), (wide[1] + 0.1, y, z + lean)], 0.10, "pipe", 8, SMALL)
            for x in (wide[0] - 0.06, wide[1] + 0.06):
                s.tube([(x, y + one, a), (x, y, b)], 0.07, "pipe", 6, SMALL)
    for z in (-9.0, 9.0):  # held off from the trunk
        s.strut((STEM[0] + 0.9, -21.2, STEM[1] + math.copysign(3.75, z)), (25.6, -6.8, z), 0.24)
        s.box(24.9, 26.4, -6.84, -6.6, z - 0.6, z + 0.6, "frame", 0.04, SMALL)


# --- the hand -------------------------------------------------------------------------------------

def out_at(deg, r, y=LEVEL):
    a = math.radians(deg)
    return Vector((math.cos(a) * r, y, math.sin(a) * r))


def round_walk(s):
    s.on("Wards")
    pts = [out_at(52 + k * 9, WALK) for k in range(13)]
    s.tube(pts, 1.75, "quilt", 24, BIG)
    for k, p in enumerate(pts):
        a = math.radians(52 + k * 9)
        s.ring(p, (-math.sin(a), 0, math.cos(a)), 1.79, 0.30, 0.22, "frame", 28)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        way = (p - q).normalized()
        s.turned(p, way, [(1.72, -0.02), (1.6, 0.35), (1.1, 0.62), (0.0, 0.72)], "hull", 28)
        s.hatch(p + way * 0.55, way, 0.66, "door", 8, 0.15)
    s.tube([(STEM[0] - 1.6, LEVEL, 3.4), out_at(90, WALK - 0.6)], 1.45, "quilt", 20, BIG)
    a, b = Vector((STEM[0] - 1.6, LEVEL, 3.4)), out_at(90, WALK - 0.6)
    for k in range(1, 4):
        s.ring(a.lerp(b, k / 4), b - a, 1.48, 0.28, 0.2, "frame", 24)


def ward(s, k):
    s.on(f"Ward{k + 1}")
    deg, bays = WARDS[k]
    long = HEAD + bays * BAY
    a = math.radians(deg)
    # Drawn along z from the round walk, with the deck over it, and then turned.
    s.m = Matrix.Translation(out_at(deg, WALK + 1.3)) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y")
    seg = 48
    s.turned((0, 0, 0), (0, 0, 1), [(1.9, -0.6), (1.9, 0.5), (2.55, 1.0), (WIDE, 1.7), (WIDE, HEAD)], "hull", seg)
    s.ring((0, 0, 0.45), (0, 0, 1), 1.95, 0.36, 0.26, "frame", seg)
    for b in range(bays):
        z = HEAD + b * BAY
        # Each quilt is drawn in at the hoops, and stands out between them.
        s.turned((0, 0, 0), (0, 0, 1), [(WIDE - 0.10, z), (WIDE + 0.02, z + 0.45), (WIDE + 0.09, z + BAY / 2), (WIDE + 0.02, z + BAY - 0.45), (WIDE - 0.10, z + BAY)], "quilt", seg)
        s.ring((0, 0, z), (0, 0, 1), WIDE + 0.06, 0.34, 0.24, "frame", seg)
        louvres(s, z, k * 7 + b)
    s.ring((0, 0, long), (0, 0, 1), WIDE + 0.06, 0.34, 0.24, "frame", seg)
    s.turned((0, 0, 0), (0, 0, 1), [(WIDE, long), (WIDE - 0.10, long + 0.40), (WIDE - 0.55, long + 0.95), (1.5, long + 1.28), (0.0, long + 1.36)], "hull", seg)
    s.hatch((0, 0, long + 1.24), (0, 0, 1), 0.72, "door", 8, 0.17)
    for x in (-1.45, 1.45):
        s.port((x, 0.55, long + 1.16), (x * 0.24, 0.1, 1), 0.24)
    for e in (-1, 1):  # the line along it, and its feet; and handles at the far end
        n = round((long - 1.2) / 2.5)
        for i in range(n + 1):
            u, w = [1.4 + (long - 1.75) * min(j, n) / n for j in (i, i + 1)]
            s.wire((e * (WIDE + 0.36), -0.5, u), (e * (WIDE + 0.36), -0.5, w), 0.034, "rail")
            s.wire((e * (WIDE - 0.1), -0.5, u), (e * (WIDE + 0.36), -0.5, u), 0.034, "rail")
            s.box(e * (WIDE + 0.02) - 0.07, e * (WIDE + 0.02) + 0.07, -0.62, -0.38, u - 0.12, u + 0.12, "steel", 0.02, SMALL)
        s.grab((e * 1.15, -0.6, long + 1.22), (e * 1.15, 0.6, long + 1.22), (0, 0, 1))
        s.tube([(e * 0.95, 2.86, 0.9), (e * 0.95, WIDE - 0.02, 1.7), (e * 0.95, WIDE + 0.02, long - 0.6)], 0.09, "pipe", 6, SMALL)
    # A flat plate under the near end, with its number.
    s.box(-1.25, 1.25, -WIDE - 0.16, -WIDE + 0.6, 1.05, HEAD - 0.12, "hull", 0.05, SMALL)
    s.sign(f"ward{k + 1}", (0, -WIDE - 0.175, 2.0), (-1, 0, 0), (0, 0, -1), 1.45)
    s.sign(f"long{k + 1}", (0, -1.75, long + 1.17), (-1, 0, 0), (0, 1, 0), 0.30)
    if k in CAPED:
        cape(s, k, long)
    s.m = Matrix.Identity(4)
    # What holds it when she is pushed: as an umbrella holds its ribs.
    r = WALK + 1.3 + HEAD + (bays - (2 if bays > 3 else 1)) * BAY
    foot, head = Vector((STEM[0], -21.2, STEM[1])), out_at(deg, r, LEVEL - WIDE - 0.1)
    o = Vector((head.x - foot.x, 0, head.z - foot.z)).normalized()
    o = (o + Vector((0, 0, 0.8))).normalized()  # their feet are drawn together, to go by the tanks
    s.strut(foot + o * 3.75, head, 0.24)
    s.beam(foot + o * 3.3, foot + o * 3.95 + Vector((0, 0.25, 0)), 0.55, 0.55, "steel")
    s.beam(head - Vector((0, 0.12, 0)), head + Vector((0, 0.42, 0)), 1.0, 1.0, "frame", SMALL, o)


def louvres(s, z, seed):
    """Two shutters to a bay, low on either side of its belly, over a black plate, each with its red grip."""
    q = random.Random(seed)
    for e in (-1, 1):
        tilt = Matrix.Rotation(math.radians(e * 33), 4, "Z")
        keep, s.m = s.m, s.m @ tilt
        y, w, a, b = -WIDE - 0.10, 0.82, z + 0.45, z + BAY - 0.45
        s.box(-w, w, y - 0.02, y + 0.35, a, b, "black", 0, SMALL)
        for x in (-w - 0.05, w + 0.05):
            s.box(x - 0.07, x + 0.07, y - 0.26, y + 0.3, a - 0.08, b + 0.08, "steel", 0.02, SMALL)
        for c in (a - 0.04, b + 0.04):
            s.box(-w, w, y - 0.26, y + 0.3, c - 0.05, c + 0.05, "steel", 0, SMALL)
        n, stuck = 9, q.random() < 0.10
        turn = q.choice((0.10, 0.14, 0.30, 0.55, 0.62, 1.05)) + q.uniform(-0.03, 0.03)
        pitch = (b - a) / n
        for i in range(n):
            t = turn if not stuck or i < 5 else 1.35
            m = Vector((0, y - 0.15, a + (i + 0.5) * pitch))
            d = Vector((0, -math.sin(t), math.cos(t))) * pitch * 0.53
            u = Vector((w - 0.02, 0, 0))
            s.slab([m - d - u, m - d + u, m + d + u, m + d - u], 0.018, "slat", SMALL)
        # The grip, out at the side where the line goes by.
        g = Vector((e * (w + 0.14), y - 0.05, a + 0.9))
        s.wire(g, g + Vector((e * 0.24, -0.02, 0)), 0.03, "rail")
        dy, dz = -math.sin(turn), math.cos(turn)  # it lies as they do
        s.beam(g + Vector((e * 0.24, -0.02 - dy * 0.17, -dz * 0.17)), g + Vector((e * 0.24, -0.02 + dy * 0.17, dz * 0.17)), 0.07, 0.07, "grip")
        s.m = keep


def cape(s, k, long):
    """Film out of the store, hung over a ward from about its middle to past its end, tied down with cord, and burnt since."""
    z0, z1, nz, nu = HEAD + 5.6, long + 1.9, 96, 64
    v, f, ties = [], [], [d + 0.9 * k - 0.5 * (i % 2) for i, d in enumerate((0.9, 5.3, 10.6, 14.2))]
    for i in range(nz + 1):
        z = z0 + (z1 - z0) * i / nz + 0.7 * (noise.noise((3.1 * k, i * 0.024, 9.0)))
        # It is drawn in where a cord goes round, and hangs lower at some places than at others.
        tied = min(abs((z - z0) - d) for d in ties)
        for j in range(nu + 1):
            u = j / nu * 2 - 1
            low = 118 + 26 * noise.noise((z * 0.33, 4.0 + k, 2.0 if u > 0 else -2.0)) + 12 * noise.noise((z * 1.9, 1.0 + k, 5.0 if u > 0 else -5.0)) + 5 * noise.noise((z * 5.3, 2.0 + k, 5.0 if u > 0 else -5.0))
            a = math.radians(u * low)
            fold = noise.noise((z * 0.42, u * 3.2, 7.0 * k)) * 0.30 + abs(noise.noise((z * 1.1, u * 6.0, 3.0 + k))) * 0.26 + noise.noise((z * 3.1, u * 13.0, k)) * 0.07
            free = max(0.0, abs(a) - 1.45)
            r = WIDE + 0.17 + (0.16 + fold) * min(1.0, tied / 1.1) * (1 + free * 1.8) + 0.03
            r = max(r, WIDE + 0.13)
            if z > long:  # past the end it has nothing under it, and has curled in
                r *= 1 - 0.10 * (z - long) ** 2 * (0.5 + abs(fold) * 2)
            v.append((math.sin(a) * r, math.cos(a) * r, z + 0.25 * noise.noise((u * 5, z * 0.2, 1.0)) + (0.22 * noise.noise((u * 17, 3.0 * k, 1.0)) if i in (0, nz) else 0)))
    w = nu + 1
    uv = []
    for i in range(nz):
        for j in range(nu):
            f.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
            uv.append([(z0 + (z1 - z0) * p / nz, q * 12.6 / nu) for p, q in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
    # Turned to look away from the ward.
    n = (Vector(v[f[nu // 2][1]]) - Vector(v[f[nu // 2][0]])).cross(Vector(v[f[nu // 2][3]]) - Vector(v[f[nu // 2][0]]))
    if n.y < 0:
        f, uv = [q[::-1] for q in f], [q[::-1] for q in uv]
    s.put(v, f, "cape", BIG, uv, False)
    for i, d in enumerate(ties):
        if z0 + d < long - 0.3:  # over the top from the line on one side to the line on the other, and round it
            r, slant = WIDE + 0.27, 0.35 * math.sin(i * 2.1 + k)
            pts = [(math.sin(math.radians(q)) * r, math.cos(math.radians(q)) * r, z0 + d + slant * q / 98) for q in range(-98, 99, 7)]
            ends = [(e * (WIDE + 0.36), -0.5, z0 + d + slant * e) for e in (-1, 1)]
            s.line([ends[0]] + pts + [ends[1]], "rope", 0.024)
            for x, y, z in ends:
                s.box(x - 0.055, x + 0.055, y - 0.06, y + 0.06, z - 0.05, z + 0.05, "rope", 0.02, SMALL)
                s.line([(x, y - 0.04, z), (x * 1.02, y - 0.22, z + 0.05), (x * 1.01, y - 0.40, z + 0.02 + 0.05 * i)], "rope", 0.018)


# --- what they left by ----------------------------------------------------------------------------

def arm(s):
    s.on("Arm")
    y, z, end = ARM_Y, ARM_Z, FIRST - NEXT * (FORKS - 1) - 3.6
    s.tube([(-7.8, y, z), (end, y, z)], 1.22, "quilt", 24, BIG)
    s.turned((end, y, z), (-1, 0, 0), [(1.2, -0.02), (1.1, 0.30), (0.6, 0.52), (0.0, 0.58)], "hull", 24)
    s.hatch((end - 0.42, y, z), (-1, 0, 0), 0.60, "door", 8, 0.15)
    for k in range(FORKS * 2 + 1):
        x = -8.3 + (end + 8.6) * k / (FORKS * 2)
        s.ring((x, y, z), (1, 0, 0), 1.25, 0.26, 0.2, "frame", 24)
    # A chord over it, and braces, for it is long.
    top = y + 2.5
    s.tube([(-8.0, top, z), (end + 1.0, top, z)], 0.16, "frame", 8, SMALL)
    step = NEXT / 2
    n = int((-8.4 - end - 1.0) / step)
    for k in range(n):
        x = -8.4 - k * step
        a, b = (y + 1.2, top) if k % 2 else (top, y + 1.2)
        for e in (-0.5, 0.5):
            s.tube([(x, a, z + (e if a < top else 0)), (x - step, b, z + (e if b < top else 0))], 0.075, "frame", 5, FINE)
    for e in (-1, 1):
        s.wire((-8.6, y - 0.9, z + e * 1.45), (end + 0.6, y - 0.9, z + e * 1.45), 0.028, "rail")
        for k in range(15):
            x = -8.6 + (end + 9.2) * k / 14
            s.wire((x, y - 0.75, z + e * 0.95), (x, y - 0.9, z + e * 1.45), 0.028, "rail")
    for k in range(FORKS):
        for i, e in enumerate((-1, 1)):
            fork(s, FIRST - NEXT * k, e, k * 2 + i + 1)
    for x, w in ((FIRST - NEXT * 2.5, -26.0), (FIRST - NEXT * 4.5, -23.5)):
        foot = Vector((STEM[0], w, STEM[1]))
        head = Vector((x, y - 1.3, z))
        s.strut(foot + Vector((-1.45, 0, -2.95)), head, 0.22)
        s.ring((x, y, z), (1, 0, 0), 1.27, 0.62, 0.30, "steel", 28)


def fork(s, x, e, number):
    """Where a boat lay: a collar to go in by, two arms under it, and two straps, thrown open."""
    y, z = ARM_Y, ARM_Z + e * 1.15
    out = Vector((0, 0, e))
    s.turned((x, y, z), out, [(0.72, 0.0), (1.12, 0.0), (1.12, 0.34), (1.0, 0.46), (0.86, 0.46), (0.80, 0.30), (0.72, 0.30)], "steel", 28, SMALL)
    s.turned((x, y, z), out, [(0.80, 0.26), (0.40, 0.34), (0.0, 0.36)], "door", 24, SMALL)
    s.grab((x - 0.3, y, z + e * 0.32), (x + 0.3, y, z + e * 0.32), out)
    tips = []
    for i in (-1, 1):
        a, b, c = Vector((x + i * 1.35, y - 0.55, z)), Vector((x + i * 1.35, y - 1.15, z + e * 1.0)), Vector((x + i * 1.35, y - 1.15, z + e * 6.0))
        d = c + Vector((-i * 0.35, 0.55, e * 0.55))
        for p, q in ((a, b), (b, c), (c, d)):
            s.beam(p, q, 0.22, 0.32, "frame")
        s.box(x + i * 1.35 - 0.16, x + i * 1.35 + 0.16, y - 0.99, y - 0.90, z + e * 1.6, z + e * 5.6, "rubber", 0.02, SMALL)
        tips.append(d)
    for q in (2.1, 5.0):
        s.beam((x - 1.35, y - 1.2, z + e * q), (x + 1.35, y - 1.2, z + e * q), 0.16, 0.22, "frame")
        swing = rnd.uniform(38, 62)
        for i in (-1, 1):  # the strap's two halves, as they sprang back
            hinge = Vector((x + i * 1.42, y - 0.95, z + e * q))
            s.m = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-i * swing), 4, "Z") @ Matrix.Translation(-hinge)
            s.arc((x, y + 0.15, z + e * q), (i, 0, 0), (0, 1, 0), 1.80, -38, 14, 0.11, "steel", 6, 0.24)
            s.arc((x, y + 0.15, z + e * q), (i, 0, 0), (0, 1, 0), 1.72, -30, 10, 0.05, "rubber", 5, 0.20)
            c = Vector((x, y + 0.15, z + e * q))
            a, b = [c + Vector((i * math.cos(w), math.sin(w), 0)) * 1.80 for w in (math.radians(12), math.radians(21))]
            s.beam(a, b, 0.20, 0.32, "bare", SMALL, Vector((0, 0, 1)))  # its catch
            s.m = Matrix.Identity(4)
    s.box(x - 0.62, x + 0.62, y - 1.62, y - 1.36, z + e * 1.7, z + e * 2.5, "hull", 0.03, SMALL)
    s.sign(f"boat{number}", (x, y - 1.63, z + e * 2.1), (-1, 0, 0), (0, 0, -1), 0.62)
    # What each was fed by till it went. Eleven were coiled.
    root = Vector((x + 1.0, y + 0.55, z + e * 0.15))
    if number < FORKS * 2:
        for t in range(2):
            s.turned(root + Vector((0.18, 0.35, e * (0.10 + 0.11 * t))), out, [(0.40 + 0.055 * math.cos(q * math.tau / 5), 0.055 * math.sin(q * math.tau / 5)) for q in range(6)], "hose", 18, SMALL)
        s.box(root.x + 0.10, root.x + 0.26, root.y + 0.66, root.y + 0.86, root.z - 0.05, root.z + e * 0.32, "strap", 0.01, SMALL)
    else:
        pts = [root]
        for t in range(1, 26):
            u = t / 25
            pts.append(root + Vector((1.1 * math.sin(u * 3.4) + 0.5 * math.sin(u * 8.0) * u, 0.9 * math.sin(u * 2.4) - 1.5 * u * u, e * 7.6 * u)))
        s.tube(pts, 0.065, "hose", 7, SMALL)
        s.turned(pts[-1], pts[-1] - pts[-2], [(0.0, -0.02), (0.13, -0.02), (0.13, 0.16), (0.09, 0.22), (0.0, 0.2)], "steel", 12, SMALL)


# --- what stands on her deck, as it is seen from afar ----------------------------------------------

def copy(s):
    s.on("Copy")
    x0, x1, z0, z1 = SLAB
    s.box(x0 - 0.2, 22.0, TOP, 0.0, z0, z1, "deck", 0.05, BIG)
    s.box(22.0, 36.0, TOP, 0.0, -22.0, 22.2, "pale", 0.05, BIG)
    s.box(36.0, 43.75, TOP, 3.35, -20.4, 18.0, "hull", 0.12, BIG)
    s.box(39.15, 40.25, 3.30, 3.42, -17.2, 11.0, "frame", 0.03, SMALL)
    s.box(39.25, 40.15, 3.40, 3.44, -17.1, 10.9, "glass", 0, SMALL)
    s.box(34.4, 36.0, 2.9, 3.2, 12.4, 18.0, "hull", 0.05, SMALL)
    for z in (-13.0, 2.0):
        s.box(34.6, 36.1, 2.6, 2.9, z, z + 3.0, "hull", 0.05, SMALL)
        for q in (z, z + 2.92):
            s.box(34.7, 36.0, 0.0, 2.6, q, q + 0.08, "hull", 0.02, SMALL)
    s.box(13.0, 22.3, TOP, 3.0, -26.3, -14.0, "hull", 0.10, BIG)
    s.box(20.4, 20.65, 2.98, 3.03, -22.5, -17.5, "black", 0, SMALL)
    s.turned((8, 0, -18), (0, 1, 0), [(1.32, -0.02), (1.32, 2.2), (1.20, 2.36), (0.0, 2.42)], "hull", 28, SMALL)
    s.turned((0, 0, 0), (0, 1, 0), [(1.5, 0.0), (1.4, 0.12), (0.66, 0.2), (0.62, 2.4), (1.0, 2.5), (1.0, 3.1), (0.6, 3.2), (0.45, 3.3)], "hull", 24, SMALL)
    s.tube([(0, 3.2, 0), (0, SHADE - 1.5, 0)], 0.45, "hull", 14, BIG)
    for k in range(1, 12):
        s.ring((0, 3.3 + k * 4.6, 0), (0, 1, 0), 0.47, 0.18, 0.08, "steel", 14)
    s.rail([(22.3, 0, -13.6), (22.3, 0, 21.8), (35.6, 0, 21.8), (35.6, 0, 18.4)], 1.05)
    s.rail([(22.6, 0, -21.8), (35.8, 0, -21.8)], 1.05)


# --- how she is lit --------------------------------------------------------------------------------

def lit(ship):
    """The shade over all of her, lit from her own deck; the *Harrow's* stern a long way below; her one lamp; and straight down through the tear."""
    made = hullbake.lights(ship)

    def lamp(kind, group, at, way, watts, **more):
        l = bpy.data.lights.new("lamp", kind)
        l.energy = watts
        for k, v in more.items():
            setattr(l, k, v)
        o = bpy.data.objects.new("lamp", l)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.hide_render = to_b(at), True
        o.rotation_euler = to_b(way).to_track_quat("-Z", "Y").to_euler()
        made[group].append(o)
    lamp("AREA", 0, (0, SHADE - 0.5, 0), (0, -1, 0), 60000.0, shape="DISK", size=SHADE * 2 - 2)
    lamp("SUN", 1, (0, -60, 0), (0.10, 1, -0.03), 1.0, angle=0.35)
    return made


def clear(s):
    every = [q for part in s.sections.values() for q in part["v"]]
    lo, hi = [min(p[k] for p in every) for k in range(3)], [max(p[k] for p in every) for k in range(3)]
    print("line", [round(q, 1) for q in lo], "to", [round(q, 1) for q in hi], "| furthest from the stem", round(max(math.hypot(p.x, p.z) for p in every), 1))
    inway = [tuple(round(c, 1) for c in p) for p in every if p.z < -32 and -2 < p.x < 60]
    assert not inway, inway[:5]
    assert max(math.hypot(p.x, p.z) for p in every) < 56, "out in the sun"


def build():
    s = Her()
    deck(s)
    receiving(s)
    trunk(s)
    plant(s)
    round_walk(s)
    for k in range(len(WARDS)):
        ward(s, k)
    arm(s)
    copy(s)
    return s


if __name__ == "__main__":
    out, *rest = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ship = build()
    clear(ship)
    made = ship.meshes()
    count = lambda kind: sum(len(p.vertices) - 2 for (_, k), o in made.items() for p in o.data.polygons if k == kind)
    print("line triangles: big", count(BIG), "small", count(SMALL), "fine", count(FINE), "| lamps", len(ship.lamps), "| signs", len(ship.signs))
    hullbake.SUN = Vector((0.0, -1.0, 0.0))
    hullbake.LESS |= {"under": 0.8, "deck": 0.5, "pale": 0.5, "fin": 0.6, "bell": 0.7}
    hullbake.finish(ship, made, out, rest[0] if rest else None, "parasol", lit)
