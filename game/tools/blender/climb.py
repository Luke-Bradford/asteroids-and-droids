"""S-6 drawn again, the climber the player can be; and C-2, a dead one of another make. A piece to each moving part, every pivot at its origin.

blender --background --factory-startup --python tools/blender/climb.py -- <work.blend>
       ... -- <picture.png> look own|foot|stand|side|top|behind|face|husk|husk2|awkward     a quick picture of it put together, to draw by
Every piece here takes the place of the one of its name in climber.py: mill/climber_model.gd joins them and moves them, so pivots, lengths and the way
each looks are theirs. Forward is -z; every bone of a leg runs along -z with its back to +y. An M5 head is 8 mm.
docs/superpowers/specs/2026-12-31-the-droids.md has the card (5.5 and 5.6).

NAME          S-6. Climbs the outside of things and the inside of others.
WHAT IT DOES  Walks up steel with a coil in each foot, on a line of its own, and cuts what is in the way.
HOW IT IS BUILT  Each leg is a machine by itself: two flanks of plate with a pump between them, a ram under the knee, a cover bolted on where it knocks on
              things. Nothing runs from one leg to the next but two wires, so a leg can be changed in an hour. They are numbered, and have been changed.
A HUNDRED YEARS LATER   Paint gone where knees rub and toes land. Leg 2 has a plate over a split. Leg 3 is bound with tape.
LEAVES OUT    Rolled ends. Cream plastic. A face.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import repair  # noqa: E402
import shapes  # noqa: E402
from landing import marks_of  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import curve, loft, pierced, rounded, skin  # noqa: E402
from repair import bore, over_it  # noqa: E402
from seen import only_seen, round_about  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "all": 2048,
}
HIP, THIGH, SHIN, SOLE = 0.075, 0.30, 0.36, 0.064  # swing to thigh, thigh to knee, knee to ankle, ankle to deck
HIPS = [(0.125, -0.036, -0.185), (0.145, -0.025, 0.0), (0.125, -0.025, 0.185)]
STAND = [(0.35, 0, -0.58), (0.50, 0, -0.02), (0.36, 0, 0.47)]
SPLAY, HIGH, SWING = (0.62, 0.0, 0.18), 0.30, 1.25
NECK, CHIN, JAWS = (0, 0.060, -0.158), (0, -0.070, -0.225), (0.036, -0.036, -0.268)
RAM_TOP, RAM_FOOT = (0, -0.044, -0.100), (0, -0.040, -0.050)
AHEAD = (0, 0, 0, 0, -90)  # what stands along y laid along -z
# What M-1's small things are made of, here.
OURS = {"m1_bright": "s6_bright", "m1_steel": "s6_steel", "m1_rubber": "s6_rubber", "m1_dark": "s6_cast", "m1_cast": "s6_cast", "m1_bush": "s6_bronze", "m1_rod": "s6_rod"}
# And what the dead one is made of. Nothing on it shines any more.
DEAD = {"s6_yellow": "c2_green", "s6_grey": "c2_green", "s6_oxide": "c2_green", "s6_jaw": "c2_green", "s6_box": "c2_cast", "s6_beak": "c2_steel", "s6_tooth": "c2_steel", "s6_pin": "c2_steel", "s6_cast": "c2_cast", "s6_steel": "c2_steel", "s6_bright": "c2_steel", "s6_rod": "c2_steel", "s6_shoe": "c2_steel", "s6_bronze": "c2_steel",
        "s6_rubber": "c2_rubber", "s6_hose": "c2_rubber", "s6_wire": "c2_steel", "s6_copper": "c2_copper", "s6_eye": "c2_eye", "lens": "c2_eye", "beam": "c2_eye", "lamp": "c2_eye"}


class Own(repair.Own):
    """`far`: carried about whole and never taken apart, so it has half the points and none of the smallest things."""

    def __init__(self, name, far=False):
        super().__init__(name)
        self.far = far
        self.soft = self.bm.edges.layers.int.new("soft")

    def done(self, *rest):
        ob = super().done(*rest)
        soft = ob.data.attributes.get("soft")
        if soft:
            for k in [k for k, v in enumerate(soft.data) if v.value]:
                ob.data.edges[k].use_edge_sharp = False
            ob.data.attributes.remove(ob.data.attributes["soft"])
        return ob

    def _slot(self, mat):
        mat = OURS.get(mat, mat)
        return super()._slot(DEAD.get(mat, mat) if self.far else mat)

    def lathe(self, mat, where, profile, sides=14, *rest, **more):
        wide = max(r for r, _ in profile)
        if self.far:
            if wide < 0.0062:
                return
            sides, kept = 9 if wide > 0.028 else 6 if wide > 0.012 else 5, profile[:1]
            for q in profile[1:-1]:  # and no edge of it taken off
                if math.dist(q, kept[-1]) > 0.0044:
                    kept.append(q)
            profile = kept + [profile[-1]]
        had, back = set(self.bm.verts) if self.far else (), where.inverted()
        super().lathe(mat, where, profile, sides, *rest, **more)
        if self.far:
            at_ = {v: back @ v.co for v in self.bm.verts if v not in had}
            for e in {e for v in at_ for e in v.link_edges}:  # those along it and not those round it
                a, b = (at_[v] for v in e.verts)
                e[self.soft] = int(abs(a.y - b.y) > 1e-6 or abs(math.hypot(a.x, a.z) - math.hypot(b.x, b.z)) > 1e-6)

    def pipe(self, mat, points, r, bend=None, sides=6):
        """As in shapes.py, but a bend of thirty degrees is made in one: a hose no thicker than a finger, and there are sixty of them."""
        if self.far:
            if r < 0.0046:
                return
            sides, bend = 5, 0.0
        q, bend = [Vector(v) for v in points], r * 2.5 if bend is None else bend
        line = [q[0]]
        for a, b, c in zip(q, q[1:], q[2:]):
            d = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
            u, v = (a - b).normalized(), (c - b).normalized()
            half = u.angle(v, math.pi) / 2
            if d < 1e-5 or half > math.pi / 2 - 0.06:
                line.append(b)
                continue
            hub, n = b + (u + v).normalized() * d / math.cos(half), max(1, round((math.pi - 2 * half) / math.radians(30)))
            from_ = b + u * d - hub
            axis = from_.cross(b + v * d - hub).normalized()
            line += [hub + Matrix.Rotation((math.pi - 2 * half) * k / n, 3, axis) @ from_ for k in range(n + 1)]
        line.append(q[-1])
        rings, side = [], None
        for k, c in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            side = way.orthogonal().normalized() if side is None else (side - way * side.dot(way)).normalized()
            up = way.cross(side)
            rings.append([c + (side * math.cos(t * math.tau / sides) + up * math.sin(t * math.tau / sides)) * r for t in range(sides)])
        vs = [[self.bm.verts.new(v) for v in ring] for ring in rings]
        for a, b, u, v in zip(vs, vs[1:], line, line[1:]):
            made_ = [self.bm.faces.new((a[t], a[(t + 1) % sides], b[(t + 1) % sides], b[t])) for t in range(sides)]
            for x, y in zip(a, b):
                self.bm.edges.get((x, y))[self.soft] = 1
            self._finish(made_, mat, 0, "edge")
            self.inward += [(f, f.calc_center_median() * 2 - (u + v) / 2) for f in made_]
            for f in made_:
                f[self.whose] = self.pipes + 1
        self.ended(len(self.bm.faces), (q[0], q[0] - q[1], r), (q[-1], q[-1] - q[-2], r))

    def box(self, mat, where, size, bevel=0.0, edge=None):
        if self.far and sorted(size)[1] < 0.0145:
            return
        super().box(mat, where, size, 0 if self.far else bevel, edge or mat)


# --- small things ----------------------------------------------------------------------------------------

def head(p, w, r=0.0040, mat="s6_bright", washer=False, turn=None):
    """A bolt's six flats, along y. `r`: half of what a spanner takes: 0.0035 for an M4, 0.0040 for an M5, 0.0050 for an M6."""
    if p.far:
        return
    if washer:
        p.lathe("s6_steel", w, [(r * 1.70, 0), (r * 1.55, r * 0.24), (r * 1.0, r * 0.26)] if r > 0.0042 else [(r * 1.70, 0), (r * 1.1, r * 0.30)], 9)
    flats = w @ at(0, 0, 0, random.uniform(0, 60) if turn is None else turn)
    if r < 0.0042:
        p.lathe(mat, flats, [(r * 1.155, 0), (r * 1.08, r * 0.90), (0, r * 0.92)], 6)
    else:
        p.lathe(mat, flats, [(r * 1.155, 0), (r * 1.155, r * 0.72), (r * 0.95, r * 0.92), (0, r * 0.92)], 6)


def lump(p, mat, w, sizes):
    """A casting with its corners off, end to end through these sections; four corners to one that is not looked at twice."""
    loft(p, mat, w, sizes, n=1) if not p.far else skin(p, mat, [[w @ Vector((x + (q[4] if len(q) > 4 else 0), y + (q[5] if len(q) > 5 else 0), q[3])) for x, y in ((q[0] / 2, q[1] / 2), (-q[0] / 2, q[1] / 2), (-q[0] / 2, -q[1] / 2), (q[0] / 2, -q[1] / 2))] for q in (sizes[0], sizes[-1])])


def heads(p, w, ring, n, r=0.0028, first=0.0, skip=(), mat="s6_bright"):
    """A ring of them, standing along w's y."""
    for k in range(n):
        if k not in skip:
            a = first + k * math.tau / n
            head(p, w @ at(ring * math.cos(a), 0, ring * math.sin(a)), r, mat, turn=k * 17)


def cut(p, mat, w, outline, holes, thick, soft, out=1):
    """A plate of `thick`, as pierced(), with its edges taken off on the side that shows alone: w's +z, or -z if `out` is -1."""
    had = set(p.bm.faces)  # not a number: once an edge has been taken off, new faces go in the places of old ones
    pierced(p, mat, w, outline, [] if p.far else list(holes), thick, 0.0, mat)
    if p.far or soft <= 0:
        return
    way, mid = w.to_3x3() @ Vector((0, 0, out)), w.translation
    shows = lambda v: (v.co - mid).dot(way) > thick * 0.4
    edges = {e for f in p.bm.faces if f not in had for e in f.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.7 and all(shows(v) for v in e.verts)}
    p._round(list(edges), soft, p._slot(mat))


def flank(p, mat, x, outline, holes=(), thick=0.005, soft=0.0010):
    """A plate on edge along a bone, at x: its outline as (how far along, y)."""
    cut(p, mat, at(x, 0, 0, 90), outline, holes, thick, soft, 1 if x > 0 else -1)


def slot_(a, y, long, high, r=None):
    """A hole with round corners, for `flank`."""
    return [(a + u, y + v) for u, v in rounded(long, high, min(long, high) * 0.42 if r is None else r, 1)]


def folded(p, mat, rows, t=0.0024, e=0.0018):
    """Sheet that was bent on a press: rows of (z, its outside as (x, y) from one edge round to the other). The bends have a radius, and it has a
    thickness, inward."""
    rings = []
    for z, line in rows if not p.far else [rows[0]] + rows[2:-1:2] + [rows[-1]]:
        q = [Vector(v) for v in line]
        turn = 1 if sum((b - a).cross(c - b) for a, b, c in zip(q, q[1:], q[2:])) > 0 else -1  # which side of the line is in
        def run(d):
            pts = []
            for a, b in zip(q, q[1:]):
                n = (b - a).normalized()
                n = Vector((-n.y, n.x)) * turn * d
                pts.append((a + n, b + n))
            out = [pts[0][0]]
            for (a, b), (c, f) in zip(pts, pts[1:]):
                u, v, w = b - a, f - c, c - a
                m = u.cross(v)
                k = b if abs(m) < 1e-10 else a + u * (w.cross(v) / m)
                out += [k] if p.far else [k - u.normalized() * min(e, (k - a).length * 0.4), k + v.normalized() * min(e, (f - k).length * 0.4)]
            return out + [pts[-1][1]]
        rings.append([Vector((v.x, v.y, z)) for v in run(0) + run(t)[::-1]])
    skin(p, mat, rings)


def arched(half, top, low, dx, dy):
    """Upright flanks, sloped shoulders, a flat top."""
    return [(half, low), (half, top - dy), (half - dx, top), (-half + dx, top), (-half, top - dy), (-half, low)]


def cable(p, points, r=0.0050, mat="s6_hose", ends=(True, True), bend=None, sides=6):
    """A hose, and at each of its ends the hexagon and the ferrule it is made off with."""
    p.pipe(mat, points, r, r * 3.0 if bend is None else bend, sides)
    q = [Vector(v) for v in points]
    for yes, a, b in ((ends[0], q[0], q[1]), (ends[1], q[-1], q[-2])):
        if yes and not p.far:
            w = aim(a, a + (b - a).normalized() * 0.02) @ at(0, -0.01, 0)
            p.lathe("s6_steel", w, [(r * 1.75, -0.0010), (r * 1.75, r * 0.9), (r * 1.2, r * 1.2)], 6)
            p.lathe("s6_bright", w, [(r * 1.32, r * 1.1), (r * 1.26, r * 2.8), (r * 0.95, r * 2.9)], 7)


def saddle(p, w, r, mat="s6_bright"):
    """What holds a hose of r down on a plate: w's +y out of the plate, the hose along w's z."""
    if p.far:
        return
    skin(p, mat, [[w @ Vector((x, y, z)) for x, y in ((-r * 1.25, 0), (-r * 1.25, r * 1.5), (-r * 0.7, r * 2.2), (r * 0.7, r * 2.2), (r * 1.25, r * 1.5), (r * 1.25, 0.0012), (r * 3.4, 0.0012), (r * 3.4, 0))] for z in (-0.0045, 0.0045)])
    head(p, w @ at(r * 2.4, 0.0012, 0), 0.0024)


def pin(p, half, z, r, y=0.0, mat="s6_rod"):
    """A pin along x with a head at one end and a ring in a groove at the other."""
    p.lathe(mat, at(0, y, z, 0, 0, 90), [(0, -half), (r * 0.8, -half), (r, -half + r * 0.2), (r, half - r * 0.2), (r * 0.8, half), (0, half)], 8)


# --- a leg -----------------------------------------------------------------------------------------------

def hip(p):
    """Turns about y in the hull's lugs, and holds the motor that lifts the thigh."""
    p.lathe("s6_cast", at(), [(0.0200, -0.0370), (0.0300, -0.0370), (0.0335, -0.0345), (0.0335, -0.0050), (0.0312, -0.0045), (0.0312, 0.0045), (0.0335, 0.0050), (0.0335, 0.0345), (0.0300, 0.0370), (0.0200, 0.0370)] if not p.far else [(0, -0.0370), (0.0300, -0.0370), (0.0335, -0.0325), (0.0335, 0.0325), (0.0300, 0.0370), (0, 0.0370)], 15)
    for s in (-1, 1):
        p.lathe("s6_rubber", at(0, 0, 0, 0, 0 if s > 0 else 180), [(0.0300, 0.0368), (0.0285, 0.0386)], 14)
    for a in range(0 if p.far else 5):  # ribs: it gets hot when it hangs
        t = math.radians(-64 + a * 32)
        o, u = Vector((math.sin(t), 0, math.cos(t))), Vector((math.cos(t), 0, -math.sin(t)))
        skin(p, "s6_cast", [[o * r + u * h + Vector((0, y, 0)) for r, y in ((0.0330, 0.0090), (0.0362, 0.0105), (0.0362, 0.0310), (0.0330, 0.0325))] for h in (-0.0011, 0.0011)])
    lump(p, "s6_cast", at(0, 0, 0), [(0.0520, 0.0600, 0.006, -0.0180), (0.0600, 0.0620, 0.007, -0.0360), (0.0600, 0.0540, 0.007, -0.0440)])
    # The fork, and between its cheeks the drum the thigh hangs on.
    for s in (-1, 1):
        flank(p, "s6_steel", s * 0.0320, [(0.0340, -0.0270), (0.0340, 0.0270), (0.0560, 0.0240)] + [(HIP + 0.0245 * math.cos(math.radians(t)), 0.0245 * math.sin(math.radians(t))) for t in ((70, 35, 0, -35, -70) if not p.far else (60, 0, -60))] + [(0.0560, -0.0240)], (), 0.0085)
        w = at(s * 0.0360, 0, -HIP, 0, 0, -90 * s)
        p.lathe("s6_cast", w, [(0.0215, 0), (0.0215, 0.0040), (0.0195, 0.0055), (0.0080, 0.0055)], 14)
        heads(p, w @ at(0, 0.0055, 0), 0.0155, 5, 0.0024, 0.2)
        p.lathe("s6_rod", w, [(0.0080, 0.0050), (0.0070, 0.0085), (0, 0.0085)], 10)
        head(p, at(s * 0.0362, 0.0170, -0.0420, 0, 0, -90 * s), 0.0035)
        head(p, at(s * 0.0362, -0.0170, -0.0420, 0, 0, -90 * s), 0.0035)
    p.lathe("s6_cast", at(0, 0, -HIP, 0, 0, 90), [(0.0220, -0.0265), (0.0303, -0.0262), (0.0315, -0.0240), (0.0315, 0.0240), (0.0303, 0.0262), (0.0220, 0.0265)], 16)
    # Its cable, over the top with enough to spare, into the cap of that motor.
    cable(p, [(0.0140, 0.0300, -0.0330), (0.0140, 0.0480, -0.0350), (0.0350, 0.0500, -0.0500), (0.0460, 0.0350, -0.0680), (0.0460, 0.0130, -0.0750)], 0.0044, bend=0.014, sides=6)
    p.box("s6_cast", at(0.0445, 0.0060, -HIP), (0.0110, 0.0160, 0.0150), 0.0014)


# where the cover of a thigh runs: (z, half its width, how high)
COVER = [(-0.0580, 0.0350, 0.0330), (-0.0960, 0.0385, 0.0425), (-0.1360, 0.0390, 0.0435), (-0.2320, 0.0350, 0.0300), (-0.2420, 0.0345, 0.0290)]


def thigh(p):
    """Two flanks of plate, a pump between them, the knee's fork at the end; and over the top of it a cover, where it goes through holes first."""
    w = at(*AHEAD)
    p.lathe("s6_rod", w, [(0.0195, 0.0180), (0.0195, 0.0360)], 16)
    p.lathe("s6_rubber", w, [(0.0195, 0.0335), (0.0240, 0.0345), (0.0230, 0.0400)], 14)
    p.lathe("s6_steel", w, [(0.0200, 0.0390), (0.0275, 0.0390), (0.0275, 0.0460), (0.0240, 0.0510)], 16)
    heads(p, at(0, 0, -0.0390, 0, 90), 0.0238, 5, 0.0022, 0.5)
    lump(p, "s6_cast", at(), [(0.0530, 0.0460, 0.006, -0.0500), (0.0530, 0.0520, 0.006, -0.0560), (0.0530, 0.0520, 0.006, -0.0660)])
    knee = [(THIGH + 0.0270 * math.cos(math.radians(t)), 0.0270 * math.sin(math.radians(t))) for t in ((66, 33, 0, -33, -66) if not p.far else (66, 0, -66))]
    out = [(0.0520, -0.0220), (0.0520, 0.0140), (0.0950, 0.0270), (0.1500, 0.0270), (0.2340, 0.0120), (0.2460, 0.0120), (0.2740, 0.0200)] + knee + [(0.2700, -0.0200), (0.2350, -0.0180), (0.1500, -0.0280), (0.0900, -0.0300)]
    for s in (-1, 1):
        flank(p, "s6_steel", s * 0.0295, out, [slot_(0.1200, -0.0120, 0.0560, 0.0190), slot_(0.2000, -0.0060, 0.0600, 0.0150)], 0.0060)
        w = at(s * 0.0325, 0, -THIGH, 0, 0, -90 * s)
        p.lathe("s6_cast", w, [(0.0205, 0), (0.0205, 0.0040), (0.0190, 0.0052), (0.0090, 0.0052)], 14)
        heads(p, w @ at(0, 0.0052, 0), 0.0148, 5, 0.0026, 0.1)
        if s < 0 or p.far:
            p.lathe("s6_rod", w, [(0.0085, 0.0045), (0.0075, 0.0085), (0, 0.0085)], 10)
        head(p, at(s * 0.0325, -0.0130, -0.0590, 0, 0, -90 * s), 0.0040, "s6_steel", True)
    # The pump: a can with a ribbed end, a band about it, and the pipe that takes its oil to the ram.
    p.lathe("s6_cast", at(0, 0.0020, 0, 0, -90), [(0.0200, 0.0710), (0.0242, 0.0740), (0.0242, 0.1480), (0.0225, 0.1510), (0.0150, 0.1520), (0.0150, 0.1660), (0, 0.1680)], 14)
    p.lathe("s6_bright", at(0, 0.0020, 0, 0, -90), [(0.0242, 0.1240), (0.0254, 0.1246), (0.0254, 0.1320), (0.0242, 0.1326)], 14)
    for z in (-0.0880, -0.2520) if p.far else (-0.0880, -0.1950, -0.2520):
        p.box("s6_steel", at(0, -0.0150 if z > -0.1 else 0.0080, z), (0.0540, 0.0110, 0.0090), 0.0010)
    p.pipe("s6_bronze", [(0.0100, -0.0040, -0.1640), (0.0100, -0.0040, -0.1790), (0.0100, -0.0330, -0.1790), (0.0120, -0.0400, -0.1400), (0.0120, -0.0440, -0.1080)], 0.0030, 0.008, 6)
    # Where the ram takes hold.
    x, y, z = RAM_TOP
    p.box("s6_steel", at(0, -0.0280, z), (0.0640, 0.0070, 0.0380), 0.0014)
    for s in (-1, 1):
        flank(p, "s6_steel", s * 0.0155, [(-z + 0.0170, -0.0270), (-z + 0.0110, y - 0.0040), (-z + 0.0050, y - 0.0105), (-z - 0.0050, y - 0.0105), (-z - 0.0110, y - 0.0040), (-z - 0.0170, -0.0270)], (), 0.0050)
    pin(p, 0.0215, z, 0.0050, y)
    # What stops the knee: a block with rubber on it.
    p.box("s6_steel", at(0, -0.0130, -0.2560), (0.0540, 0.0100, 0.0100), 0.0010)
    p.box("s6_rubber", at(0, -0.0130, -0.2630), (0.0300, 0.0110, 0.0060), 0.0010)
    # The cover: folded sheet on four distance pieces, open at both ends.
    folded(p, "s6_yellow", [(z, arched(h, t, -0.0020, 0.0160, 0.0150)) for z, h, t in COVER])
    for s in (-1, 1):
        for z, half in ((-0.0790, 0.0369), (-0.2160, 0.0357)):
            p.box("s6_steel", at(s * 0.0340, 0.0080, z), (0.0040, 0.0120, 0.0120), 0)
            head(p, at(s * half, 0.0080, z, 0, 0, -90 * s), 0.0045, "s6_bright", True)
    # And its hose, outside where it can be got at: from the block at the root, under three saddles, to the hollow pin of the knee.
    x, y = 0.0385, -0.0160
    cable(p, [(0.0250, -0.0230, -0.0600), (x, -0.0230, -0.0640), (x, y, -0.0900), (x, y, -0.2360)][2 * p.far:] + [ (x + 0.0030, -0.0230, -0.2620), (x + 0.0130, -0.0120, -0.2860), (x + 0.0130, 0, -THIGH), (0.0350, 0, -THIGH)], 0.0050, bend=0.013, sides=6)
    for z in (-0.1020, -0.1560, -0.2140):
        saddle(p, at(0.0327, y, z, 0, 0, -90), 0.0050)


CALF = [(-0.0360, 0.0285, 0.0290), (-0.0700, 0.0335, 0.0375), (-0.1050, 0.0345, 0.0385), (-0.1960, 0.0285, 0.0300), (-0.2060, 0.0280, 0.0290)]


def shin(p, cover=True):
    """What the player sees most: from the inside and above, a hand's breadth off. A channel of two flanks, open on the inside, a strut out of its end,
    and the box where the magnet's current is switched."""
    w = at(0, 0, 0, 0, 0, 90)
    p.lathe("s6_cast", w, [(0.0268, -0.0218), (0.0278, -0.0200), (0.0278, -0.0050), (0.0258, -0.0046), (0.0258, 0.0046), (0.0278, 0.0050), (0.0278, 0.0200), (0.0268, 0.0218)] if not p.far else [(0.0268, -0.0218), (0.0278, -0.0180), (0.0278, 0.0180), (0.0268, 0.0218)], 18)
    for s in (-1, 1):
        p.lathe("s6_rubber", at(s * 0.0215, 0, 0, 0, 0, -90 * s), [(0.0262, 0), (0.0246, 0.0030), (0.0180, 0.0034)], 14)
    out = [(0.0180, -0.0150), (0.0180, 0.0120), (0.0440, 0.0150), (0.0680, 0.0230), (0.1050, 0.0250), (0.1960, 0.0140), (0.2080, 0.0140), (0.2080, -0.0170), (0.1500, -0.0230), (0.0600, -0.0240)]
    for s in (-1, 1):
        flank(p, "s6_steel", s * 0.0225, out, [slot_(0.1040, -0.0080, 0.0640, 0.0140)], 0.0045)
    p.box("s6_steel", at(0, -0.0010, -0.2080), (0.0490, 0.0320, 0.0070), 0.0012)
    p.box("s6_steel", at(0, 0.0120, -0.0420), (0.0430, 0.0220, 0.0060), 0.0010)
    # The cover, outside, where it knocks on things.
    if cover:
        folded(p, "s6_grey", [(z, arched(h, t, 0.0020, 0.0150, 0.0140)) for z, h, t in CALF])
    for s in (-1, 1):
        for z, half in ((-0.0800, 0.0338), (-0.1840, 0.0293)):
            p.box("s6_steel", at(s * 0.0268, 0.0110, z), (0.0050, 0.0110, 0.0110), 0)
            head(p, at(s * half, 0.0110, z, 0, 0, -90 * s), 0.0040, "s6_bright", True)
    # The ram's lug.
    _, y, z = RAM_FOOT
    p.box("s6_steel", at(0, -0.0220, z), (0.0490, 0.0060, 0.0340), 0.0012)
    for s in (-1, 1):
        flank(p, "s6_steel", s * 0.0150, [(-z + 0.0150, -0.0210), (-z + 0.0100, y - 0.0040), (-z + 0.0045, y - 0.0095), (-z - 0.0045, y - 0.0095), (-z - 0.0100, y - 0.0040), (-z - 0.0150, -0.0210)], (), 0.0045)
    pin(p, 0.0205, z, 0.0045, y)
    # The switch box: its lid on four screws, and set down in it three small lamps in a row, one to each phase of the coil.
    q = at(0, -0.0240, -0.1620, 0, 90)  # its +z is out, toward -y; its +y is up the leg
    lump(p, "s6_cast", q, [(0.0390, 0.0560, 0.004, -0.0060), (0.0390, 0.0560, 0.004, 0.0060)])
    if not p.far:
        pierced(p, "s6_box", q @ at(0, 0, 0.0076), rounded(0.0420, 0.0590, 0.0040, 1), [[(a - 0.0060, b) for a, b in rounded(0.0110, 0.0380, 0.0020, 1)]], 0.0032, 0.0, "s6_box")
        p.box("shadow", q @ at(-0.0060, 0, 0.0062), (0.0110, 0.0380, 0.0006))
        for k in range(3):
            p.box("lamp", q @ at(-0.0060, (k - 1) * 0.0118, 0.0070), (0.0066, 0.0078, 0.0010))
        for a in (-0.0165, 0.0165):
            for b in (-0.0245, 0.0245):
                head(p, q @ at(a, b, 0.0092, 0, 90), 0.0022, "s6_steel")
    # In from the knee's hollow pin, and out to the strut: one thick, two thin.
    cable(p, [(0.0090, -0.0120, -0.0250), (0.0090, -0.0180, -0.0700), (0.0090, -0.0190, -0.0900), (0.0090, -0.0240, -0.1160), (0.0090, -0.0240, -0.1360)], 0.0050, ends=(False, True))
    for x, mat in ((-0.0120, "s6_bronze"), (0.0100, "s6_hose")) if not p.far else ():
        p.pipe(mat, [(x, -0.0240, -0.1880), (x, -0.0262, -0.2020), (x, -0.0262, -0.2170)], 0.0032, 0.008, 6)
        p.box("s6_cast", at(x, -0.0235, -0.2245), (0.0110, 0.0130, 0.0150), 0.0016)
        p.lathe("s6_steel", at(x, -0.0262, -0.2130, *AHEAD[3:]), [(0.0046, 0), (0.0046, 0.0050)], 6)
    p.box("s6_steel", at(0, -0.0240, -0.1980), (0.0380, 0.0110, 0.0070), 0.0010)
    # A sprung strut: a split collar with its two screws, a wiper, a bright rod, a rubber boot in two clips, and the ball that sits in the foot.
    w = at(*AHEAD)
    p.lathe("s6_cast", w, [(0.0180, 0.2060), (0.0250, 0.2068), (0.0262, 0.2085), (0.0262, 0.2380), (0.0250, 0.2395), (0.0180, 0.2400)], 22)
    p.box("s6_cast", at(0, 0.0270, -0.2240), (0.0200, 0.0110, 0.0260), 0.0016)
    p.box("shadow", at(0, 0.0290, -0.2240), (0.0022, 0.0082, 0.0264))
    for z in (-0.2170, -0.2310):
        p.lathe("s6_bright", at(0.0100, 0.0290, z, 0, 0, -90), [(0.0034, 0), (0.0034, 0.0034), (0, 0.0034)], 6)
    p.lathe("s6_bronze", w, [(0.0182, 0.2395), (0.0200, 0.2400), (0.0200, 0.2440), (0.0152, 0.2450)], 16)
    p.lathe("s6_rod", w, [(0.0150, 0.2440), (0.0150, 0.2720)], 16)
    folds = [(0.0165, 0.2640), (0.0190, 0.2645)]
    for k in range(6):
        a, r = 0.2745 + k * 0.0102, 0.0236 + 0.0010 * k - 0.0009 * max(0, k - 3) ** 2
        folds += [(r - 0.0060, a), (r, a + 0.0048)]
    folds += [(0.0180, 0.3370), (0.0186, 0.3450), (0.0150, 0.3460)]
    p.lathe("s6_rubber", w, folds if not p.far else [folds[0], (0.0200, 0.2650), (0.0236, 0.3050), folds[-1]], 13)
    for a, r in ((0.2680, 0.0192), (0.3420, 0.0188)):
        p.lathe("s6_bright", w, [(r - 0.0010, a - 0.0030), (r + 0.0012, a - 0.0026), (r + 0.0012, a + 0.0026), (r - 0.0010, a + 0.0030)], 14)
        p.box("s6_bright", at(0, -r - 0.0022, -a), (0.0085, 0.0050, 0.0050), 0.0008)
    p.lathe("s6_rod", w, [(0.0150, 0.3440), (0.0178, 0.3480), (0.0205, 0.3540), (0.0213, 0.3600), (0.0194, 0.3688), (0.0130, 0.3769), (0, 0.3813)], 16)


def _shut(p, mat, line):
    """The lid on a bent strip: its middle in quads, for a fan of corners would be shaded like one."""
    n = len(line) // 2
    a, b = [p.bm.verts.new(q) for q in line[:n][::-1]], [p.bm.verts.new(q) for q in line[n:]]
    made_ = [p.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])) for k in range(n - 1)]
    p._finish(made_, mat, 0, "edge")
    p.inward += [(f, f.calc_center_median() + Vector((0, 1, 0))) for f in made_]


TOES = (0.092, 0.085, 0.074, 0.072, 0.074, 0.085)


def foot(p):
    """A ring of iron shoes round a coil. They lie flat, each on a hinge of its own, and the coil holds them to anything steel."""
    deck = -SOLE
    # The socket: a cup round the ball, in two halves; a rubber lip; the box its wires end in.
    p.lathe("s6_rubber", at(), [(0.0250, 0.0040), (0.0238, 0.0072), (0.0200, 0.0062)], 16)
    p.lathe("s6_cast", at(), [(0.0262, -0.0260), (0.0292, -0.0170), (0.0292, -0.0080), (0.0288, 0.0022), (0.0270, 0.0042), (0.0218, 0.0040), (0.0218, -0.0100)], 20)
    for a in (35, 155, 275):
        w = at(0, 0, 0, a)
        p.box("s6_cast", w @ at(0.0322, -0.0078, 0), (0.0110, 0.0120, 0.0130), 0.0014)
        head(p, w @ at(0.0335, -0.0018, 0), 0.0030)
    # The coil between its flanges, varnished once; its two wires, and the block they go to.
    p.lathe("s6_steel", at(0, -0.0275, 0), [(0.0356, -0.0014), (0.0356, 0.0012), (0.0350, 0.0026), (0.0250, 0.0030)], 18)
    coil = [(0.0300, -0.0290)]
    for k in range(4):
        y = -0.0292 - k * 0.0040
        coil += [(0.0312, y), (0.0336, y - 0.0020)] if not p.far else ([(0.0330, y)] if k in (0, 3) else [])
    p.lathe("s6_copper", at(), [(0.0312, -0.0452)] + coil[::-1], 11)
    p.box("s6_cast", at(0, -0.0330, 0.0372), (0.0200, 0.0140, 0.0110), 0.0012)
    for x in (-0.0055, 0.0055):
        p.pipe("s6_hose", [(x, -0.0300, 0.0370), (x, -0.0220, 0.0400), (x * 0.8, -0.0130, 0.0350), (x * 0.8, -0.0130, 0.0270)], 0.0020, 0.006, 5)
    # The pot it stands in, and the pole in the middle, that rubs on the deck.
    p.lathe("s6_steel", at(0, deck, 0), [(0.0420, 0.0050), (0.0420, 0.0216), (0.0400, 0.0236), (0.0290, 0.0240)], 20)
    p.lathe("s6_shoe", at(0, deck, 0), [(0, 0.0025), (0.0100, 0.0025), (0.0110, 0.0004), (0.0270, 0.0004), (0.0275, 0.0030), (0.0400, 0.0030), (0.0420, 0.0050)] if not p.far else [(0, -0.0010), (0.0230, -0.0010), (0.0240, 0.0040), (0.0360, 0.0044), (0.0420, 0.0060)], 14)
    for k, long in enumerate(TOES):
        t, spread, n = at(0, deck, 0, -k * 60), 25.5 if k in (0, 1, 5) else 24.0, 1 if p.far else 3

        def rim(r, y, cut=0.0):
            s = math.radians(spread) - cut / r
            return [t @ Vector((r * math.sin(s * (2 * j / n - 1)), y, -r * math.cos(s * (2 * j / n - 1)))) for j in range(n + 1)]

        def sector(a, b, y, cut=0.0):
            return rim(a, y, cut)[::-1] + rim(b, y, cut)
        # The iron, its upper edge taken off all round, and most in front, where it lands. It is a thick casting: the magnet needs it, and the ship's
        # loose deck plates are drawn as much as 18 mm above what the game stands on.
        skin(p, "s6_shoe", [sector(0.0440, long, 0.0004)] + [sector(0.0440, long + 0.0004, 0.0190)] * (not p.far) + [sector(0.0452, long - 0.0055, 0.0252, 0.0014)])
        # A plate on it that takes the knocks, painted, on two screws.
        mat = "s6_yellow"
        plate_ = [sector(0.0480, long - 0.0085, 0.0250, 0.0040), sector(0.0484, long - 0.0092, 0.0278, 0.0044)]
        skin(p, mat, plate_, ends=False)
        _shut(p, mat, plate_[-1])
        wide = (long - 0.02) * math.sin(math.radians(spread)) - 0.0110
        for s in (-1, 1):
            head(p, t @ at(s * wide, 0.0279, -long + 0.0180), 0.0028)
        # A web up to the hinge, two ears on the pot, a pin, and the leaf that lifts the toe when the coil lets go.
        flank_ = [(0.0400, 0.0190), (0.0390, 0.0310), (0.0440, 0.0342), (0.0490, 0.0328), (0.0540, 0.0272), (0.0540, 0.0240)] if not p.far else [(0.0400, 0.0190), (0.0420, 0.0340), (0.0560, 0.0260)]
        pierced(p, "s6_steel", t @ at(0, 0, 0, 90), flank_, [], 0.0060, 0.0, "s6_steel")
        for s in (-1, 1) if not p.far else ():
            pierced(p, "s6_steel", t @ at(s * 0.0072, 0, 0, 90), [(0.0390, 0.0250), (0.0400, 0.0338), (0.0470, 0.0338), (0.0488, 0.0295), (0.0430, 0.0190)], [], 0.0046, 0.0, "s6_steel")
        p.lathe("s6_bright", t @ at(0, 0.0295, -0.0438, 0, 0, 90), [(0, -0.0125), (0.0036, -0.0122), (0.0036, 0.0122), (0, 0.0125)], 6)
        if k % 2 == 0 and not p.far:  # a strap of braid takes the current home: flat under a bolt at both its ends, slack between them
            x = 0.0118 if k else -0.0118
            line = [(0.0325, 0.0242), (0.0385, 0.0244), (0.0425, 0.0318), (0.0500, 0.0336), (0.0560, 0.0292), (0.0655, 0.0280)]
            skin(p, "s6_copper", [[t @ Vector((x + a, y + d, -z)) for a, d in ((-0.0034, 0), (0.0034, 0), (0.0034, 0.0012), (-0.0034, 0.0012))] for z, y in line])
            for z, y in ((0.0355, 0.0254), (0.0618, 0.0296)):
                head(p, t @ at(x, y, -z), 0.0024)


def cylinder(p):
    """The knee's ram: this half hangs under the thigh, 0.12 along -z."""
    w = at(*AHEAD)
    p.lathe("s6_cast", at(0, 0, 0, 0, 0, 90), [(0.0050, -0.0120), (0.0112, -0.0120), (0.0112, 0.0120), (0.0050, 0.0120)], 14)
    p.lathe("s6_cast", w, [(0.0100, 0.0060), (0.0128, 0.0120), (0.0128, 0.0220), (0.0112, 0.0230), (0.0112, 0.0960)], 14)
    p.lathe("s6_steel", w, [(0.0112, 0.0950), (0.0146, 0.0955), (0.0146, 0.1080), (0.0130, 0.1095)], 6)
    p.lathe("s6_bronze", w, [(0.0125, 0.1090), (0.0110, 0.1140), (0.0066, 0.1150)], 12)
    # Oil comes in at the pin and goes along it to the other end.
    p.pipe("s6_bronze", [(0, -0.0090, -0.0180), (0, -0.0175, -0.0180), (0, -0.0175, -0.0920), (0, -0.0090, -0.0920)], 0.0024, 0.006, 6)
    for z in (-0.0180, -0.0920):
        p.lathe("s6_steel", at(0, -0.0100, z, 0, 180), [(0.0050, 0), (0.0050, 0.0050), (0.0034, 0.0060)], 6)


def rod(p):
    """And this half, bright, is pinned to the shin: 0.125 along -z."""
    w = at(*AHEAD)
    p.lathe("s6_rod", w, [(0.0064, 0.0140), (0.0064, 0.1250), (0, 0.1250)], 12)
    p.lathe("s6_steel", w, [(0.0070, 0.0060), (0.0092, 0.0090), (0.0092, 0.0190), (0.0066, 0.0210)], 6)
    p.lathe("s6_cast", at(0, 0, 0, 0, 0, 90), [(0.0046, -0.0112), (0.0102, -0.0112), (0.0102, 0.0112), (0.0046, 0.0112)], 14)


# --- under the chin --------------------------------------------------------------------------------------

def jaw(p):
    """The right half of the pincers: two cheeks on a pin and a hard beak bolted between them, that can be changed when its teeth are gone. It swings about
    y; its teeth face -x."""
    plan = lambda y: at(0, y, 0, 0, -90)  # x, and how far ahead
    p.lathe("s6_cast", at(), [(0, -0.0160), (0.0110, -0.0160), (0.0110, 0.0160), (0, 0.0160)], 14)
    round_ = [(0.0150 * math.cos(math.radians(t)), 0.0150 * math.sin(math.radians(t))) for t in (180, 216, 252, 288, 324, 360)]
    for y in (-0.0098, 0.0098):
        cheek_ = [(0.0195, 0.0220), (0.0236, 0.0330), (0.0232, 0.0520), (0.0190, 0.0640), (0.0060, 0.0660), (0.0035, 0.0480), (0.0010, 0.0320), (-0.0105, 0.0130)]
        cut(p, "s6_jaw", plan(y), round_ + cheek_, [[(0.0118 + a, 0.0270 + b) for a, b in rounded(0.0085, 0.0170, 0.0038, 1)]], 0.0056, 0.0009, 1 if y > 0 else -1)
    inner = [(-0.0205, 0.1130)]
    for k in range(6):  # its teeth, ground square once
        a = k / 6
        x, f = -0.0140 + 0.0172 * a, 0.1020 - 0.0070 * k
        if k == 2:  # chipped
            inner += [(x - 0.0006, f + 0.0008), (x + 0.0006, f - 0.0014), (x + 0.0010, f - 0.0054)]
            continue
        inner += [(x - 0.0026, f + 0.0012), (x - 0.0022, f - 0.0024), (x, f - 0.0032), (x + 0.0006, f - 0.0054)]
    outer = [(0.0040, 0.0400), (0.0200, 0.0400), (0.0200, 0.0620), (0.0165, 0.0740), (0.0090, 0.0880), (-0.0020, 0.1010), (-0.0170, 0.1140)]
    had = set(p.bm.faces)
    cut(p, "s6_beak", plan(0), (inner if not p.far else inner[::4]) + outer, [], 0.0135, 0.0014)
    p.bm.normal_update()
    for f in p.bm.faces:  # what bites is bare
        c = f.calc_center_median()
        if f not in had and -c.z > 0.0590 and abs(f.normal.y) < 0.9 and c.x < -0.0085 + 0.0172 * (0.1020 + c.z) / 0.042:
            f.material_index = p._slot("s6_tooth")
    for x, z in ((0.0128, -0.0470), (0.0112, -0.0585)):
        for s in (-1, 1):
            head(p, at(x, s * 0.0126, z, 0, 0 if s > 0 else 180), 0.0036, "s6_pin", s > 0)
    # What it feels, on a wire down its back.
    if not p.far:
        p.pipe("s6_hose", [(0.0060, 0.0130, -0.0060), (0.0165, 0.0142, -0.0220), (0.0205, 0.0142, -0.0380), (0.0195, 0.0142, -0.0560), (0.0150, 0.0060, -0.0680)], 0.0016, 0.006, 5)
        p.box("s6_pin", at(0.0205, 0.0140, -0.0400, 4), (0.0075, 0.0040, 0.0050), 0.0006)


def torch(p):
    """A stub of a cutter: a bottle of a body, cooling rings, a copper tip."""
    w = at(*AHEAD)
    p.lathe("s6_cast", w, [(0, -0.0260), (0.0125, -0.0260), (0.0140, -0.0240), (0.0140, 0.0140), (0.0115, 0.0200), (0.0115, 0.0250), (0, 0.0250)], 16)
    p.lathe("s6_yellow", w, [(0.0142, -0.0060), (0.0152, -0.0056), (0.0152, 0.0060), (0.0142, 0.0064)], 16)
    rings = [(0.0080, 0.0240)]
    for k in range(4):
        a = 0.0262 + k * 0.0062
        rings += [(0.0080, a), (0.0126, a + 0.0002), (0.0126, a + 0.0024), (0.0080, a + 0.0026)]
    p.lathe("s6_steel", w, rings + [(0.0080, 0.0540)], 11)
    p.lathe("s6_bronze", w, [(0.0080, 0.0520), (0.0112, 0.0540), (0.0112, 0.0620), (0.0090, 0.0680), (0.0074, 0.0750)], 6 if not p.far else 12)
    p.lathe("s6_copper", w, [(0.0068, 0.0745), (0.0062, 0.0820), (0.0050, 0.0840), (0.0036, 0.0840), (0.0034, 0.0770), (0, 0.0770)], 12)
    p.box("s6_steel", at(0, 0.0150, 0), (0.0200, 0.0120, 0.0260), 0.0014)
    for z in (-0.0080, 0.0080):
        head(p, at(0.0100, 0.0160, z, 0, 0, -90), 0.0024)


# --- the hull --------------------------------------------------------------------------------------------

FRONT = [(-0.2340, [(0.0720, 0.0270), (0.0790, 0.0270), (0.0920, 0.0130), (0.0926, 0.0060)]),
         (-0.2060, [(0.0730, 0.0400), (0.0820, 0.0400), (0.1030, 0.0240), (0.1036, 0.0180)]),
         (-0.1580, [(0.0730, 0.0590), (0.0890, 0.0590), (0.1190, 0.0300), (0.1198, 0.0180)]),
         (-0.1000, [(0.0680, 0.0830), (0.0980, 0.0830), (0.1360, 0.0460), (0.1374, 0.0100)]),
         (-0.0520, [(0.0580, 0.1000), (0.1040, 0.1000), (0.1470, 0.0580), (0.1490, 0.0060)])]
REAR = [(-0.0430, [(0.0550, 0.1060), (0.1070, 0.1060), (0.1500, 0.0650), (0.1525, 0.0310)]),
        (0.0300, [(0.0550, 0.1065), (0.1075, 0.1065), (0.1505, 0.0655), (0.1530, 0.0310)]),
        (0.1100, [(0.0550, 0.1000), (0.1040, 0.1000), (0.1450, 0.0610), (0.1475, 0.0310)]),
        (0.1500, [(0.0550, 0.0900), (0.0980, 0.0900), (0.1350, 0.0550), (0.1375, 0.0310)])]


def slope(rows, z, a, t):
    """A place on a cover: at z, on its fold number `a`, `t` of the way across it. +y out of it."""
    for (z0, l0), (z1, l1) in zip(rows, rows[1:]):
        if z0 - 1e-6 <= z <= z1 + 1e-6:
            f = (z - z0) / (z1 - z0)
            q = [Vector((*Vector(l0[k]).lerp(Vector(l1[k]), f), z)) for k in (a, a + 1)]
            along = Vector((*(Vector(l1[a]).lerp(Vector(l1[a + 1]), t) - Vector(l0[a]).lerp(Vector(l0[a + 1]), t)), z1 - z0)).normalized()
            across = (q[1] - q[0]).normalized()
            out = along.cross(across).normalized()
            out = out if out.dot(Vector((1, 1, 0))) > 0 else -out
            m = Matrix((across, out, across.cross(out))).transposed().to_4x4()
            return Matrix.Translation(q[0].lerp(q[1], t)) @ m


def lugs(p, s, x, y, z, inner):
    """What a leg hangs in: a plate over and a plate under, a web between, a pin with a cap on."""
    n = 4 if p.far else 6
    arc = [(x + 0.0340 * math.sin(math.radians(t)), z - 0.0340 * math.cos(math.radians(t))) for t in [k * 180 / (n - 1) for k in range(n)]]
    plan = [(s * a, -b) for a, b in arc + [(x - 0.0300, z + 0.0390), (inner, z + 0.0390), (inner, z - 0.0390), (x - 0.0300, z - 0.0390)]]
    for v in (-1, 1):
        cut(p, "s6_steel", at(0, y + v * 0.0445, 0, 0, -90), plan, [], 0.0095, 0.0014, v)
        w = at(s * x, y + v * 0.0492, z, 0, 0 if v > 0 else 180)
        p.lathe("s6_cast", w, [(0.0190, 0), (0.0190, 0.0036), (0.0175, 0.0046), (0, 0.0046)], 16)
        heads(p, w @ at(0, 0.0046, 0), 0.0130, 4, 0.0026, 0.4 + z * 7, mat="s6_steel")
    p.box("s6_steel", at(s * (x - 0.0440), y, z), (0.0070, 0.0820, 0.0700), 0.0010)


def body(p, over=True):
    random.seed(6)
    # The keel: a welded box, and behind it the block the last pair of legs hangs on.
    loft(p, "s6_cast", at(), [(0.1500, 0.0800, 0.012, -0.1600, 0, -0.0180), (0.2000, 0.1000, 0.014, -0.1400, 0, -0.0150), (0.2300, 0.1200, 0.014, -0.0500, 0, 0.0050), (0.2300, 0.1200, 0.014, 0.1400, 0, 0.0050), (0.2100, 0.1000, 0.014, 0.1480, 0, 0.0050)], n=1)
    loft(p, "s6_cast", at(), [(0.1700, 0.0580, 0.010, 0.1400, 0, -0.0560), (0.1700, 0.0580, 0.010, 0.2160, 0, -0.0560), (0.1240, 0.0440, 0.010, 0.2380, 0, -0.0520)], n=1)
    for k, (x, y, z) in enumerate(HIPS):
        for s in (-1, 1):
            lugs(p, s, x, y, z, (0.0560, 0.1000, 0.0720)[k])
    # Two covers a side, four bends in each, and an open gutter down the spine between them.
    for s in (-1, 1):
        for rows in (FRONT, REAR):
            folded(p, "s6_yellow", [(z, [(s * x, y) for x, y in line]) for z, line in rows], 0.0026, 0.0022)
        flip = Matrix.Diagonal((s, 1, 1, 1))
        for rows, z, a, t in ((FRONT, -0.0640, 0, 0.5), (FRONT, -0.0640, 1, 0.62), (FRONT, -0.1700, 0, 0.55), (FRONT, -0.1420, 1, 0.75), (REAR, -0.0300, 0, 0.3), (REAR, -0.0300, 1, 0.75), (REAR, 0.1360, 0, 0.3), (REAR, 0.1360, 1, 0.75)):
            if (s, z, a) != (1, 0.1360, 1):  # that one went over the side
                q = flip @ slope(rows, z, a, t)
                head(p, Matrix.Translation(q.translation) @ Vector((0, 1, 0)).rotation_difference((q.to_3x3() @ Vector((0, 1, 0))).normalized()).to_matrix().to_4x4(), 0.0045, "s6_bright", True)
    # Between the hips, a plate on each side with its name, held off the keel; in front of the middle pair the vent of its works.
    for s in (-1, 1):
        q = at(s * 0.1560, 0.0100, 0.0930, 90 * s, -3)
        cut(p, "s6_yellow", q, rounded(0.0900, 0.1080, 0.0060, 1), [], 0.0030, 0.0008)
        for u in (-0.0370, 0.0370):
            for v in (-0.0460, 0.0460):
                head(p, q @ at(u, v, 0.0015, 0, 90), 0.0035, "s6_bright", True)
            p.box("s6_steel", at(s * 0.1350, -0.0320, 0.0930 + u), (0.0420, 0.0100, 0.0120), 0.0010)
        q = at(s * 0.1160, -0.0220, -0.0900, 90 * s)
        p.box("s6_steel", q, (0.0860, 0.0560, 0.0060), 0.0010)
        for k in range(0 if p.far else 6):
            p.box("shadow", q @ at((k - 2.5) * 0.0120, 0, 0.0032), (0.0050, 0.0420, 0.0006))
    # Somebody's plate over a burn.
    q = slope(FRONT, -0.0900, 1, 0.45)
    pierced(p, "s6_oxide", Matrix.Translation(q.to_3x3() @ Vector((0, 0.0002, 0))) @ q @ at(0, 0, 0, 4, 90), [(-0.0200, -0.0260), (0.0190, -0.0260), (0.0210, 0.0120), (0.0120, 0.0260), (-0.0200, 0.0260)], [], 0.0026, 0.0 if p.far else 0.0006, "s6_oxide")
    for a, b in ((-0.0150, -0.0200), (0.0140, -0.0200), (-0.0150, 0.0200), (0.0110, 0.0170)):
        head(p, q @ at(0, 0.0014, 0, 4) @ at(a, 0, -b), 0.0032, "s6_steel")
    # The gutter: a floor, a block at either end that everything goes into, three lines and a bright pipe, straps over them.
    p.box("s6_cast", at(0, 0.0700, 0.0450), (0.1060, 0.0060, 0.2100))
    for z in (-0.0660, 0.1430):
        p.box("s6_steel", at(0, 0.0800, z), (0.1040, 0.0260, 0.0180), 0.0016)
    for x, r, mat, q in ((-0.0340, 0.0075, "s6_hose", 0.005), (-0.0130, 0.0056, "s6_hose", -0.004), (0.0060, 0.0040, "s6_bronze", 0.002), (0.0300, 0.0085, "s6_hose", -0.004)):
        y = 0.0730 + r
        cable(p, [(x, 0.0830, -0.0570), (x, 0.0830, -0.0400), (x + q, y, -0.0100), (x - q * 0.6, y, 0.0700), (x, 0.0830, 0.1180), (x, 0.0830, 0.1340)], r, mat, ends=(False, True), bend=0.02, sides=7 if r > 0.007 else 5)
    for z in (-0.0220, 0.0380, 0.1000):
        p.box("s6_steel", at(0, 0.0925, z), (0.1000, 0.0030, 0.0140), 0.0008)
        for x in (-0.0440, 0.0440):
            p.box("s6_steel", at(x, 0.0820, z), (0.0080, 0.0200, 0.0120))
            head(p, at(x, 0.0940, z), 0.0032)
    for s in (-1, 1):  # to lift it by
        p.pipe("s6_steel", [(s * 0.0500, 0.0800, -0.0640), (s * 0.0500, 0.1130, -0.0580), (s * 0.0500, 0.1130, 0.1300), (s * 0.0500, 0.0800, 0.1420)], 0.0050, 0.016, 7)
    # Where the head sits, right under the player's eye: a deck, a turning ring, its bolts, a race with a wiper, and what comes up through it.
    cut(p, "s6_cast", at(0, 0.0270, -0.1620, 0, -90), [(-0.0790, 0.0800), (0.0790, 0.0800), (0.0900, 0.0400), (0.0900, -0.0900), (-0.0900, -0.0900), (-0.0900, 0.0400)], [], 0.0060, 0.0010)
    w = at(0, NECK[1] - 0.0240, NECK[2])
    p.lathe("s6_cast", w, [(0.0675, -0.0080), (0.0675, 0.0070), (0.0655, 0.0095), (0.0535, 0.0095), (0.0520, 0.0070)], 28)
    p.lathe("s6_rod", w, [(0.0500, 0.0070), (0.0495, 0.0130), (0.0480, 0.0148), (0.0405, 0.0148), (0.0390, 0.0130)], 28)
    p.lathe("s6_rubber", w, [(0.0392, 0.0100), (0.0365, 0.0115), (0.0350, 0.0040), (0, 0.0040)], 20)
    heads(p, w @ at(0, 0.0095, 0), 0.0596, 9, 0.0042, 0.31, (6,))
    p.lathe("s6_bronze", w, [(0.0150, 0.0040), (0.0150, 0.0100), (0.0120, 0.0120), (0.0080, 0.0120), (0.0070, 0.0050), (0, 0.0050)], 12)
    # The belly: a plate, and two flasks of cutting gas strapped along it, each with its valve and its line to the torch.
    pierced(p, "s6_cast", at(0, -0.0580, 0.0080, 0, -90), rounded(0.1900, 0.2500, 0.0200, 2), [], 0.0040, 0.0, "s6_cast")
    for s in (-1, 1):
        w = at(s * 0.0360, -0.0860, 0.0200, *AHEAD[3:])
        p.lathe("s6_grey" if s > 0 else "s6_oxide", w, [(0, -0.0980), (0.0130, -0.0950), (0.0210, -0.0860), (0.0240, -0.0740), (0.0240, 0.0640), (0.0205, 0.0760), (0.0120, 0.0820), (0.0100, 0.0820)], 16)
        p.lathe("s6_bronze", w, [(0.0100, 0.0800), (0.0100, 0.0900), (0.0082, 0.0910), (0.0082, 0.1040), (0, 0.1040)], 8)
        p.lathe("s6_steel", at(s * 0.0360 + s * 0.0060, -0.0860, -0.0780, 0, 0, -90 * s), [(0.0040, 0), (0.0040, 0.0060), (0.0100, 0.0062), (0.0100, 0.0110), (0, 0.0110)], 10)
        cable(p, [(s * 0.0360, -0.0860, -0.0820), (s * 0.0360, -0.0860, -0.1100), (s * 0.0200, -0.0760, -0.1500), (s * 0.0060, -0.0700, -0.1800), (s * 0.0060, -0.0700, -0.1980)], 0.0046, "s6_hose" if s > 0 else "s6_rubber", ends=(True, False), bend=0.02, sides=5)
    for z in (-0.0260, 0.0680):
        skin(p, "s6_bright", [[Vector((x, y, z + d)) for x, y in ((-0.0700, -0.0600), (-0.0640, -0.0860), (-0.0560, -0.1020), (-0.0360, -0.1112), (0.0360, -0.1112), (0.0560, -0.1020), (0.0640, -0.0860), (0.0700, -0.0600), (0.0686, -0.0600), (0.0626, -0.0854), (0.0552, -0.1008), (0.0356, -0.1100), (-0.0356, -0.1100), (-0.0552, -0.1008), (-0.0626, -0.0854), (-0.0686, -0.0600))] for d in (-0.0070, 0.0070)])
    nose(p)
    winch(p)


def nose(p):
    """A block that carries the jaws and the torch: two plates bolted over and under it, a motor below each jaw, and the box their wires go to."""
    x, y, z = JAWS
    loft(p, "s6_cast", at(), [(0.1360, 0.0480, 0.008, -0.1500, 0, -0.0360), (0.1300, 0.0460, 0.008, -0.2050, 0, -0.0360), (0.1000, 0.0334, 0.006, -0.2500, 0, -0.0360)], n=1)
    n = 4 if p.far else 6
    ear = [(x + 0.0175 * math.cos(math.radians(t)), z + 0.0175 * -math.sin(math.radians(t))) for t in [-10 + k * 180 / (n - 1) for k in range(n)]]
    half = [(0.0560, -0.2050), (0.0560, -0.2480)] + ear + [(0.0165, -0.2470)]
    plan = [(a, -b) for a, b in half] + [(-a, -b) for a, b in half[::-1]]
    for v in (-1, 1):
        cut(p, "s6_steel", at(0, y + v * 0.0205, 0, 0, -90), plan, [], 0.0075, 0.0012, v)
    for s in (-1, 1):
        p.lathe("s6_steel", at(s * x, y + 0.0242, z), [(0.0128, 0), (0.0128, 0.0014), (0.0070, 0.0014)], 14)
        head(p, at(s * x, y + 0.0256, z, 13), 0.0085, "s6_bright")
        p.lathe("s6_cast", at(s * x, y - 0.0242, z, 0, 180), [(0.0160, 0), (0.0160, 0.0050), (0.0140, 0.0060), (0.0140, 0.0400), (0.0120, 0.0430), (0, 0.0430)], 14)
        for a, b in ((0.0480, -0.2140), (0.0480, -0.2360)):
            head(p, at(s * a, y + 0.0242, b), 0.0040, "s6_bright", True)
        # Buffers, for it finds walls with its nose.
        p.box("s6_steel", at(s * 0.0700, -0.0340, -0.2160), (0.0300, 0.0200, 0.0260), 0.0014)
        p.lathe("s6_rubber", at(s * 0.0780, -0.0340, -0.2250, *AHEAD[3:]), [(0.0110, 0), (0.0110, 0.0060), (0.0125, 0.0090), (0.0125, 0.0230), (0.0105, 0.0270), (0, 0.0275)], 12)
        # To the motor, down the side of the block.
        cable(p, [(s * 0.0230, -0.0020, -0.2210), (s * 0.0620, -0.0020, -0.2230), (s * 0.0640, -0.0300, -0.2440), (s * 0.0620, -0.0850, -0.2560), (s * 0.0500, -0.0850, -0.2660)], 0.0036, ends=(False, True), bend=0.012, sides=5)
    p.box("s6_cast", at(0, -0.0040, -0.2200), (0.0480, 0.0160, 0.0300), 0.0020)
    p.box("s6_grey", at(0, 0.0048, -0.2200), (0.0500, 0.0030, 0.0320), 0.0008)
    for a in (-0.0210, 0.0210):
        for b in (-0.0120, 0.0120):
            head(p, at(a, 0.0063, -0.2200 + b), 0.0022)
    p.box("s6_steel", at(0, CHIN[1] + 0.0170, CHIN[2]), (0.0300, 0.0240, 0.0340), 0.0016)
    if "jaws" in fit.MARKS and not p.far:
        over_it(p, at(0, 0.0150, -0.2200, 0, -90), "jaws", 0.0170, (2, 1), 0.0003, 0.02)
        over_it(p, at(0, 0.0000, -0.2440, 180, -90), "scrape_b", 0.0140, (8, 2), 0.0003, 0.03)


def winch(p):
    """Behind: thirty metres of line on a drum between two cheeks, a bar over it, and its end through the rollers to a hook made fast under the tail."""
    y0, z0 = 0.0340, 0.2060
    w = at(0, y0, z0, 0, 0, 90)
    p.lathe("s6_steel", w, [(0.0430, -0.0545), (0.0430, 0.0545)], 16)
    turns, n, r, x0 = 17, 20, 0.0455, 0.0478
    if p.far:
        p.lathe("s6_wire", w, [(0.0430, -0.0500), (0.0480, -0.0480), (0.0480, 0.0480), (0.0430, 0.0500)], 16)
        p.pipe("s6_wire", [(0.0100, y0 - 0.0420, z0 + 0.0200), (0, -0.0100, 0.2700)], 0.0030)
    else:
        # One line, wound: a groove and a crown to each turn, and after a time round each comes out where the next one is.
        rings, step = [], 2 * x0 / turns
        for k in range(n + 1):
            a, ring = k * math.tau / n - 0.9, []
            for j in range(turns * 2 + 1):
                x = -x0 + step * (j / 2 + k / n) + 0.0006 * noise.noise(Vector((j * 0.7, 1.0, math.sin(a))))
                q = (r + 0.0030 + 0.0009 * noise.noise(Vector((x * 60, math.cos(a), math.sin(a))))) if j % 2 else r + 0.0008
                ring.append(Vector((min(x, x0 + 0.004), y0 + q * math.sin(a), z0 + q * math.cos(a))))
            rings.append(ring)
        vs = [[p.bm.verts.new(q) for q in ring] for ring in rings]
        made_ = [p.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])) for a, b in zip(vs, vs[1:]) for j in range(turns * 2)]
        p._finish(made_, "s6_wire", 0, "edge")
        for f in made_:
            c = f.calc_center_median()
            f.smooth = True
            p.inward.append((f, c * 2 - Vector((c.x, y0, z0))))
        # Two loose turns that somebody wound on over the rest, by hand.
        m = 14
        over_ = [Vector((0.0100 - 0.0420 * k / (2 * m), y0 + (r + 0.0062) * math.sin(-0.9 - k * math.tau / m), z0 + (r + 0.0062) * math.cos(-0.9 - k * math.tau / m))) for k in range(2 * m + 1)]
        p.pipe("s6_wire", over_[::-1] + [Vector((0.0080, -0.0060, 0.2540)), Vector((0, -0.0110, 0.2700)), Vector((0, -0.0110, 0.2840))], 0.0027, 0.0, 5)
        p.lathe("s6_bright", at(0, -0.0110, 0.2800, 0, 90), [(0.0030, 0), (0.0046, 0.0010), (0.0046, 0.0130), (0.0030, 0.0140)], 8)
    for s in (-1, 1):
        disc = [(z0 - 0.0560 * math.cos(k * math.tau / 16), y0 + 0.0560 * math.sin(k * math.tau / 16)) for k in range(16)][::2 if p.far else 1]
        flank(p, "s6_steel", s * 0.0560, [(-a, b) for a, b in disc], [slot_(-z0 - 0.0330 * math.cos(q), y0 + 0.0330 * math.sin(q), 0.0190, 0.0190) for q in (0.7, 3.4)], 0.0044, 0.0008)
        flank(p, "s6_cast", s * 0.0640, [(-0.1480, 0.0600), (-0.1480, -0.0450), (-0.2300, -0.0450), (-0.2620, -0.0260), (-0.2620, 0.0040), (-0.2300, 0.0500), (-0.2000, 0.0600)], [], 0.0070)
        p.pipe("s6_yellow", [(s * 0.0690, 0.0400, 0.1600), (s * 0.0690, 0.0990, 0.1720), (s * 0.0690, 0.0960, 0.2440), (s * 0.0690, 0.0100, 0.2620)], 0.0062, 0.026, 8)
        for q in (at(s * 0.0680, 0.0440, 0.1610), at(s * 0.0680, 0.0120, 0.2590)):
            p.box("s6_steel", q, (0.0170, 0.0160, 0.0200), 0.0014)
            head(p, q @ at(s * 0.0085, 0, 0, 0, 0, -90 * s), 0.0030)
        # A tail lamp, down in a cup.
        q = at(s * 0.0840, -0.0180, 0.2380, 0, 90)
        p.box("s6_steel", at(s * 0.0760, -0.0180, 0.2300), (0.0180, 0.0130, 0.0120), 0.0010)
        p.lathe("s6_cast", q, [(0, -0.0140), (0.0130, -0.0140), (0.0140, 0.0080), (0.0118, 0.0100), (0.0106, 0.0090), (0.0100, 0.0010)], 14)
        p.lathe("lamp", q, [(0.0101, 0.0010), (0.0060, 0.0030), (0, 0.0036)], 10)
    p.pipe("s6_yellow", [(-0.0690, 0.0950, 0.2360), (0.0690, 0.0950, 0.2360)], 0.0056, 0.0, 9)
    # Its motor on the one side, its brake on the other, with a lever to let the line run.
    w = at(0.0660, y0, z0, 0, 0, -90)
    p.lathe("s6_cast", w, [(0.0330, 0), (0.0330, 0.0060), (0.0270, 0.0080), (0.0270, 0.0340), (0.0250, 0.0360), (0.0120, 0.0360), (0.0120, 0.0400), (0, 0.0400)], 18)
    heads(p, w @ at(0, 0.0060, 0), 0.0300, 6, 0.0026, 0.3)
    cable(p, [(0.0880, y0 + 0.0250, z0), (0.0880, y0 + 0.0400, z0 - 0.0060), (0.0900, y0 + 0.0300, 0.1600), (0.0900, 0.0560, 0.1420)], 0.0040, ends=(True, False), bend=0.012)
    w = at(-0.0660, y0, z0, 0, 0, 90)
    p.lathe("s6_steel", w, [(0.0380, 0), (0.0380, 0.0090), (0.0360, 0.0105), (0.0140, 0.0105), (0.0140, 0.0180), (0, 0.0180)], 20)
    p.box("s6_oxide", at(-0.0860, y0 + 0.0220, z0 + 0.0060, 0, 14), (0.0050, 0.0560, 0.0120), 0.0014)
    if not p.far:
        p.lathe("s6_rubber", at(-0.0860, y0 + 0.0480, z0 + 0.0125, 0, 14), [(0.0080, -0.0080), (0.0090, 0), (0.0080, 0.0080), (0, 0.0090)], 8)
    # The rollers it comes out through, and what its hook is made fast to.
    for s in (-1, 1):
        p.lathe("s6_rod", at(s * 0.0125, -0.0100, 0.2660), [(0, -0.0200), (0.0060, -0.0200), (0.0060, 0.0200), (0, 0.0200)], 9)
        p.box("s6_steel", at(0, -0.0100 + s * 0.0230, 0.2640), (0.0560, 0.0060, 0.0200), 0.0010)
        p.box("s6_steel", at(s * 0.0480, -0.0200, 0.2540), (0.0260, 0.0260, 0.0100), 0.0010)
        p.box("s6_steel", at(s * 0.0300, -0.0100, 0.2620), (0.0050, 0.0520, 0.0160), 0.0008)
    if not p.far:
        p.pipe("s6_bright", [(0.0000, -0.0110, 0.2930), (0.0060, -0.0170, 0.2990), (0.0040, -0.0400, 0.3000), (0, -0.0520, 0.2920), (-0.0010, -0.0560, 0.2770), (0, -0.0440, 0.2690)], 0.0042, 0.012, 7)
        p.pipe("s6_steel", [(-0.0150, -0.0480, 0.2360), (-0.0150, -0.0480, 0.2790), (0.0150, -0.0480, 0.2790), (0.0150, -0.0480, 0.2360)], 0.0044, 0.012, 7)


# --- the head --------------------------------------------------------------------------------------------

def head_(p):
    """A squat turret. It looks through three holes, each for a thing of its own, and a lamp was put beside them later."""
    random.seed(4)
    p.lathe("s6_cast", at(), [(0, -0.0080), (0.0410, -0.0080), (0.0440, -0.0050), (0.0440, 0.0060), (0.0410, 0.0090), (0.0340, 0.0090)], 22)
    p.lathe("s6_rubber", at(), [(0.0340, 0.0060), (0.0380, 0.0120), (0.0350, 0.0160), (0.0380, 0.0200), (0.0340, 0.0240)], 16)
    H = 0.0480
    def ring(z, half, high, c):
        return [Vector((x, H + y, z)) for x, y in ((half, high - c), (half - c, high), (-half + c, high), (-half, high - c), (-half, -high + c), (-half + c, -high), (half - c, -high), (half, -high + c))]
    skin(p, "s6_cast", [ring(0.0660, 0.0440, 0.0170, 0.0080), ring(0.0500, 0.0560, 0.0215, 0.0090), ring(0.0200, 0.0655, 0.0300, 0.0100), ring(-0.0700, 0.0680, 0.0300, 0.0090), ring(-0.0850, 0.0680, 0.0300, 0.0090), ring(-0.0850, 0.0650, 0.0270, 0.0080), ring(-0.0660, 0.0650, 0.0270, 0.0080)])
    # The face, set back in the box.
    far_, near_, small = (0.0330, H - 0.0010), (-0.0090, H + 0.0100), (-0.0100, H - 0.0150)
    circle = lambda x, y, r, n: [(-x + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]
    pierced(p, "s6_steel", at(0, 0, -0.0790, 180), [(-v.x, v.y) for v in ring(0, 0.0648, 0.0268, 0.0080)], [] if p.far else [circle(*far_, 0.0190, 10), [(-near_[0] + a, near_[1] + b) for a, b in rounded(0.0280, 0.0130, 0.0020, 1)], circle(*small, 0.0050, 10)], 0.0030, 0.0 if p.far else 0.0004, "s6_steel")
    # Far sight: a tube with a hood, and the glass deep in it.
    w = at(*far_, -0.0790, 0, -90)
    p.lathe("s6_cast", w, [(0.0245, 0.0010), (0.0245, 0.0050), (0.0218, 0.0065), (0.0210, 0.0250), (0.0196, 0.0258)], 20)
    p.lathe("s6_cast", w, [(0.0196, 0.0258), (0.0170, 0.0120), (0.0170, 0.0060), (0.0150, 0.0060), (0.0150, 0.0010)], 20)
    p.lathe("s6_eye", w, [(0.0152, 0.0020), (0.0110, 0.0044), (0.0055, 0.0060), (0, 0.0064)], 18)
    heads(p, w @ at(0, 0.0050, 0), 0.0230, 5, 0.0014, 0.4)
    # Near sight: a flat pane in a frame that was filed to fit.
    for x, y, sx, sy in ((0, 0.0085, 0.0360, 0.0050), (0, -0.0085, 0.0360, 0.0050), (0.0160, 0, 0.0050, 0.0130), (-0.0160, 0, 0.0050, 0.0130)):
        p.box("s6_oxide", at(near_[0] + x, near_[1] + y, -0.0840), (sx, sy, 0.0080), 0.0008)
    p.box("s6_eye", at(near_[0], near_[1], -0.0760), (0.0300, 0.0140, 0.0010))
    # How far off: a hole no wider than a pencil, with something burning at the bottom.
    if not p.far:
        bore(p, at(*small, -0.0806, 0, -90), 0.0042, 0.0080, "s6_steel", "lens", 9, 0.0052)
        p.lathe("s6_steel", at(*small, -0.0800, 0, -90), [(0.0080, 0), (0.0080, 0.0020), (0.0056, 0.0024)], 10)
    # The lamp: square, its glass at the bottom of a grid.
    c = Vector((-0.0460, H - 0.0010, -0.0830))
    skin(p, "s6_cast", [[Vector((c.x + x, c.y + y, c.z + z)) for x, y in rounded(2 * h, 2 * h, 0.0035, 1)] for z, h in ((0.0080, 0.0160), (-0.0120, 0.0175), (-0.0128, 0.0170), (-0.0128, 0.0152), (0.0040, 0.0140))])
    p.box("beam", at(c.x, c.y, c.z + 0.0030), (0.0276, 0.0276, 0.0008))
    for k in range(0 if p.far else 3):
        d = (k - 1) * 0.0100
        p.box("s6_cast", at(c.x + d, c.y, c.z - 0.0040), (0.0018, 0.0290, 0.0090))
        p.box("s6_cast", at(c.x, c.y + d, c.z - 0.0040), (0.0290, 0.0018, 0.0090))
    for x, y in ((0.0590, 0.0210), (-0.0250, 0.0220), (0.0590, -0.0210), (-0.0240, -0.0220), (0.0080, -0.0225)):
        head(p, at(x, H + y, -0.0806, 0, -90), 0.0022)
    # The cover, and its peak over the glass.
    folded(p, "s6_yellow", [(z, arched(h, t, low, 0.0230, 0.0170)) for z, h, t, low in ((-0.1010, 0.0730, 0.0840, 0.0600), (-0.0830, 0.0755, 0.0850, 0.0480), (0.0000, 0.0770, 0.0860, 0.0470), (0.0420, 0.0670, 0.0820, 0.0500), (0.0700, 0.0500, 0.0720, 0.0560))], 0.0024)
    for s in (-1, 1):
        for z, half in ((-0.0700, 0.0757), (0.0240, 0.0713)):
            p.box("s6_steel", at(s * (half - 0.0080), 0.0560, z), (0.0100, 0.0100, 0.0100))
            head(p, at(s * half, 0.0560, z, 0, 0, -90 * s), 0.0035, "s6_bright", True)
    # Behind: fins, and the cable that goes down through the neck with a turn to spare.
    for k in range(0 if p.far else 6):
        p.box("s6_cast", at(-0.0300 + k * 0.0090, H, 0.0700), (0.0026, 0.0340, 0.0140))
    cable(p, [(0.0340, H - 0.0050, 0.0560), (0.0340, H - 0.0080, 0.0780), (0.0420, 0.0200, 0.0720), (0.0400, 0.0040, 0.0480), (0.0260, 0.0030, 0.0360)], 0.0046, bend=0.014, sides=6)
    if "scrape_a" in fit.MARKS and not p.far:
        over_it(p, at(-0.0200, 0.1000, -0.0930, 180, -90), "scrape_b", 0.0130, (8, 2), 0.0004, 0.03)
        over_it(p, at(-0.0420, 0.1000, -0.0620, 60, -90), "bare_b", 0.0300, (6, 5), 0.0004, 0.05)
        over_it(p, at(0.0500, 0.1000, 0.0300, 200, -90), "bare_a", 0.0260, (6, 5), 0.0004, 0.05)


# --- what happened to each leg ---------------------------------------------------------------------------

def reads(p, w, name, high, cuts, odd, **more):
    """A word on a leg. Those on the left are hung there mirrored, so there it is written backwards."""
    over_it(p, w, name, high, cuts, back=odd, **more)


def upper(k):
    """On the thigh of leg k and no other: its number, and where it has been knocked."""
    p, odd, under = Own(f"S6_Upper{k}"), k % 2 == 1, Own("under")
    thigh(under)
    top = lambda x, z, turn=0.0: at(x, 0.0600, z, 0, -90) @ at(0, 0, 0, 0, 0, turn)  # its +y is ahead, down the leg
    if "leg1" in fit.MARKS:
        on = {"on": under, "lift": 0.0004, "deep": 0.05}
        reads(p, top(0, -0.1130 - 0.0040 * (k % 3), 180 + (2, -3, 1, 5, -2, 3)[k]), f"leg{k + 1}", 0.0460, (3, 3), odd, **on)
        # The knee's end, that is pushed through holes: rubbed bare there and nowhere else, all the scratches down the leg, none in the same way.
        name, x, z, turn, high = (("bare_a", 0.0120, -0.2330, 84, 0.0420), ("bare_b", -0.0100, -0.2370, 97, 0.0560), ("bare_c", 0.0000, -0.2300, 92, 0.0360), ("bare_b", 0.0160, -0.2300, 86, 0.0480), ("bare_a", -0.0140, -0.2380, 95, 0.0600), ("bare_c", 0.0080, -0.2360, 88, 0.0500))[k]
        over_it(p, top(x, z, turn), name, high, (7, 6), back=k in (2, 4), **on)
        side, z, y, high, name = ((1, -0.1600, 0.0100, 0.0220, "scrape_a"), (-1, -0.1200, 0.0120, 0.0300, "bare_c"), (1, -0.1000, 0.0100, 0.0260, "bare_a"), (1, -0.1800, 0.0140, 0.0200, "scrape_b"), (-1, -0.1500, 0.0080, 0.0260, "scrape_a"), (1, -0.1250, 0.0120, 0.0240, "bare_b"))[k]
        over_it(p, at(side * 0.0600, y, z, 90 * side), name, high, (7, 3), back=k > 2, **on)
    if k == 1:  # split, and a piece of something red bolted over it
        pierced(p, "s6_oxide", at(0.0050, 0.0404, -0.1760, 0, -90 - 7.9) @ at(0, 0, 0, 0, 0, 8), [(-0.0200, -0.0250), (0.0180, -0.0250), (0.0210, 0.0160), (0.0120, 0.0250), (-0.0200, 0.0230)], [], 0.0026, 0.0006, "s6_oxide")
        for a, b in ((-0.0150, -0.0190), (0.0140, -0.0190), (-0.0150, 0.0170), (0.0120, 0.0160)):
            head(p, at(0.0050, 0.0404, -0.1760, 0, -7.9) @ at(a, 0.0014, -b), 0.0034, "s6_bright")
    if k == 4:  # and one that has lost its own bolt has a clip off a hose round it
        for z in (-0.0700,):
            ring = [(0.0372, -0.0310), (0.0385, 0.0220), (0.0232, 0.0382), (-0.0232, 0.0382), (-0.0385, 0.0220), (-0.0372, -0.0310)]
            skin(p, "s6_bright", [[Vector((x * m, y * m, z + d)) for x, y in ring] for m, d in ((0.985, 0.0050), (1.0, 0.0050), (1.0, -0.0050), (0.985, -0.0050))], ends=False)
            p.box("s6_bright", at(0.0405, 0.0100, z), (0.0060, 0.0120, 0.0110), 0.0010)
    return p


def lower(k):
    """And on its shin."""
    p, odd, under = Own(f"S6_Lower{k}"), k % 2 == 1, Own("under")
    shin(under)
    if "leg1" in fit.MARKS:
        on = {"on": under, "lift": 0.0004, "deep": 0.05}
        name, x, z, turn, high = (("scrape_a", 0.0000, -0.1960, 0, 0.0200), ("bare_c", 0.0060, -0.1240, 90, 0.0420), ("scrape_b", 0.0000, -0.1980, 0, 0.0160), ("bare_a", -0.0080, -0.1500, 70, 0.0500), ("bare_b", 0.0000, -0.0800, 100, 0.0440), ("scrape_a", 0.0000, -0.0560, 180, 0.0180))[k]
        over_it(p, at(x, 0.0600, z, 0, -90) @ at(0, 0, 0, 0, 0, turn), name, high, (7, 5), back=k > 2, **on)
        for side in (-1, 1):  # what its foot throws up
            over_it(p, at(side * 0.0600, 0.0130, -0.1900 + 0.0040 * k, 90 * side, 0, 90 * side), "mud", 0.0420, (3, 5), back=(side > 0) == (k % 3 == 0), **on)
        if k in (0, 1):  # beside the lamps, where the player looks: what each switches
            reads(p, at(0.0090, -0.0600, -0.1620, 0, 90) @ at(0, 0, 0, 0, 0, 90), "coil", 0.0090, (2, 1), odd, **on)
    if k in (1, 4):  # one of its lamps has been out for years
        p.box("s6_eye", at(0, -0.0240, -0.1620, 0, 90) @ at(-0.0060, 0.0118 if k == 1 else 0, 0.0074), (0.0072, 0.0084, 0.0012))
    if k in (2, 5):  # bound, where the cover split
        for j, z in enumerate((-0.1200, -0.1310, -0.1425) if k == 2 else (-0.0900, -0.1010)):
            rows = [arched(0.0355 + 0.0006 * j + h, 0.0395 + 0.0005 * j + h, -0.0250, 0.0150, 0.0140) for h in (-0.0014, 0, 0, -0.0014)]
            skin(p, "s6_tape", [[Vector((x, y, z + d + 0.05 * x * (1 if j % 2 else -1))) for x, y in r] for d, r in zip((0.0072, 0.0068, -0.0068, -0.0072), rows)], ends=False)
        z, j = (-0.1200, 1) if k == 2 else (-0.0900, 1)  # drawn tight through a buckle, its end left over
        p.box("s6_bright", at(0.0368, 0.0060, z + 0.0018), (0.0040, 0.0150, 0.0170), 0.0010)
        p.box("s6_tape", at(0.0382, -0.0070, z + 0.0016, 0, 0, -7), (0.0016, 0.0240, 0.0120))
    return p


# --- the dead one ----------------------------------------------------------------------------------------

def graft(p, draw, where):
    """Whatever draw(q) makes, put down at `where` in p."""
    q = Own("graft", p.far)
    q.mats = p.mats
    draw(q)
    had = set(p.bm.faces)
    if where.determinant() < 0:
        for f in q.bm.faces:
            f.normal_flip()
    q.bm.transform(where)
    q.bm.faces.ensure_lookup_table()
    q.bm.faces.index_update()
    said = [(f.index, where @ to) for f, to in q.inward if f.is_valid]
    me = bpy.data.meshes.new("graft")
    q.bm.to_mesh(me)
    p.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    q.bm.free()
    new = [f for f in p.bm.faces if f not in had]
    p.inward += [(new[i], to) for i, to in said]
    p.ends += [(who, where @ c, where.to_3x3() @ w, r) for who, c, w, r in q.ends]


def stump(p):
    """Where a leg was: two empty rings with the ends of a sheared pin in them, and what ran down it torn out of its gland and hanging."""
    for s in (-1, 1):
        w = at(0, 0.0398 * s, 0, 0, 0 if s < 0 else 180)
        p.lathe("s6_steel", w, [(0.0300, -0.0010), (0.0300, 0.0070), (0.0215, 0.0070), (0.0205, -0.0005)], 14)
        p.lathe("s6_cast", w, [(0.0130, -0.0010), (0.0130, 0.0150 if s < 0 else 0.0060), (0.0080, 0.0200 if s < 0 else 0.0080), (0, 0.0170 if s < 0 else 0.0050)], 10)
    p.box("s6_cast", at(0.0020, 0, 0.0330), (0.0400, 0.0440, 0.0160))
    p.lathe("s6_steel", at(0.0020, 0.0020, 0.0260, 0, -90), [(0.0170, 0), (0.0170, 0.0080), (0.0130, 0.0090)], 10)
    for (a, b, c, d), r in (((( -0.005, 0.008, 0.026), (-0.006, 0.010, 0.000), (0.014, 0.010, -0.048), (0.040, -0.006, -0.100)), 0.0050), (((0.009, 0.004, 0.026), (0.012, 0.002, 0.000), (-0.008, -0.002, -0.042), (-0.034, 0.018, -0.084)), 0.0042), (((0.002, -0.006, 0.026), (0.002, -0.012, 0.000), (0.004, -0.024, -0.032), (-0.006, -0.040, -0.054)), 0.0040)):
        line = curve([a, b, c, d], 0.022)
        rings, side = [], None
        for k, q in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            side = way.orthogonal() if side is None else side
            side = (side - way * side.dot(way)).normalized()
            rings.append([q + (side * math.cos(t * math.tau / 5) + way.cross(side) * math.sin(t * math.tau / 5)) * r for t in range(5)])
        skin(p, "s6_copper" if r == 0.0042 else "s6_hose", rings)
        way = (line[-1] - line[-2]).normalized()
        side = way.orthogonal().normalized()
        for t in range(5):  # the copper in it, pulled out and spread
            o = side * math.cos(t * 1.256) + way.cross(side) * math.sin(t * 1.256)
            u = way.cross(o)
            tip = line[-1] + way * (0.0170 + 0.0040 * (t % 3)) + o * (0.0070 + 0.0030 * (t % 2))
            foot_ = line[-1] - way * 0.001 + o * r * 0.45
            skin(p, "s6_copper", [[foot_ + u * 0.0011, foot_ - u * 0.0011, foot_ + o * 0.0014], [tip + u * 0.0005, tip - u * 0.0005, tip + o * 0.0006]])


def husk():
    """The same work, another maker, a long time dead: on its back, five legs drawn in, the sixth gone at the hip."""
    p = Own("Husk", True)
    lie = at(0, 0, 0, 0, 7, 158)
    graft(p, body, lie)
    graft(p, head_, lie @ at(*NECK) @ at(0, 0, 0, 38))
    graft(p, torch, lie @ at(*CHIN))
    for s, open_ in ((1, 34), (-1, 6)):
        graft(p, jaw, lie @ at(s * JAWS[0], *JAWS[1:]) @ Matrix.Diagonal((s, 1, 1, 1)) @ at(yaw=-open_))
    # Swing of the hip from straight out, thigh, knee, ankle: degrees. Dead legs draw in like a spider's.
    # Drawn in, but no iron through another's: found by trying (they went through each other as first drawn).
    pose = {(0, 1): (45, -64, -134, -10), (0, -1): (29, -76, -108, 5), (1, 1): (12, -69, -129, 80), (1, -1): None, (2, 1): (-18, -82, -102, 18), (2, -1): (-18, -44, -143, 60)}
    for (row, s), bent in pose.items():
        root = lie @ Matrix.Diagonal((s, 1, 1, 1)) @ at(*HIPS[row])
        if bent is None:
            graft(p, stump, root @ at(yaw=-90))
            continue
        swing, a, b, c = bent
        h = root @ at(yaw=-90 + swing)
        t = h @ at(0, 0, -HIP, 0, a)
        k = t @ at(0, 0, -THIGH, 0, b)
        graft(p, hip, h)
        graft(p, thigh, t)
        graft(p, (lambda q: shin(q, False)) if (row, s) == (0, -1) else shin, k)  # one has lost its cover
        graft(p, foot, k @ at(0, 0, -SHIN, 0, 90) @ at(0, 0, 0, 0, c))
        A, B = t @ Vector(RAM_TOP), k @ Vector(RAM_FOOT)
        x = (t.to_3x3() @ Vector((1, 0, 0))).normalized()
        graft(p, cylinder, along(A, B, x))
        graft(p, rod, along(B, A, x))
    v = [q.co for q in p.bm.verts]
    low, high = ([f(q[k] for q in v) for k in range(3)] for f in (min, max))
    print("husk", [round(b - a, 3) for a, b in zip(low, high)], flush=True)
    move = Vector((-(low[0] + high[0]) / 2, -low[1], -(low[2] + high[2]) / 2))
    p.bm.transform(Matrix.Translation(move))
    p.inward = [(f, to + move) for f, to in p.inward]
    p.ends = [(who, c + move, w, r) for who, c, w, r in p.ends]
    if "c2" in fit.MARKS:
        lie = Matrix.Translation(move) @ lie
        for q, name, high_ in ((lie @ at(-0.1700, 0.0100, 0.0930, -90), "c2", 0.0480), (lie @ at(0.1700, 0.0100, 0.0930, 90), "c2", 0.0480)):
            over_it(p, q, name, high_, (1, 1), 0.0006, 0.05)
        settle_dust(p)
        # And under its tail, now on top, one that somebody has wiped with a thumb.
        over_it(p, lie @ at(0, -0.1100, 0.1880, 0, 90) @ at(0, 0, 0, 0, 0, -90), "c2", 0.0480, (2, 2), 0.0010, 0.05)
    return p


def settle_dust(p):
    """A hundred years of it. A film on all that looks up is the paint's own doing, by how steep it is and how near a corner; where most of it lay, on
    the broadest things that had nothing over them, there are drifts besides."""
    p.bm.normal_update()
    tree, broad = BVHTree.FromBMesh(p.bm), []
    for f in p.bm.faces:
        n, c = f.normal if f.normal.y > 0 else -f.normal, f.calc_center_median()
        if n.y > 0.86 and p.mats[f.material_index] in ("c2_green", "c2_cast", "c2_steel") and tree.ray_cast(c + n * 0.002, Vector((0, 1, 0)), 0.3)[0] is None:
            broad.append((f.calc_area(), c))
    broad.sort(key=lambda q: -q[0])
    laid = []
    for size, c in broad:
        if len(laid) < 6 and all((c - o).length > 0.085 for o in laid):
            laid.append(c)
            over_it(p, at(c.x, c.y + 0.0200, c.z, 0, -90) @ at(0, 0, 0, 0, 0, 47 * len(laid)), "dust", min(0.17, max(0.10, math.sqrt(size) * 1.8)), (6, 6), 0.0006, 0.06, back=len(laid) % 2 == 0)


def made(name, draw):
    def make():
        random.seed(name)
        p = Own(name)
        draw(p)
        return p
    return make


NAMES = (("s6_name", 0.0400),)


def hull():
    p = Own("S6_Body")
    body(p)
    if "name" in fit.MARKS:
        for s in (-1, 1):
            q = at(s * 0.1800, 0.0140, 0.0930, 90 * s, -3)
            over_it(p, q, "name", 0.0480, (2, 2), 0.0004, 0.05)
        over_it(p, at(0.1800, -0.0330, 0.0930, 90), "scrape_a", 0.0150, (6, 2), 0.0004, 0.05)
        over_it(p, at(-0.1800, 0.0540, 0.0960, -90), "scrape_b", 0.0150, (6, 2), 0.0004, 0.05)
        # Where it squeezes under things: the crowns of the covers; where a line and a hook have lain across them; what ran from the straps.
        up = lambda x, z, turn=0.0: at(x, 0.1400, z, 0, -90) @ at(0, 0, 0, 0, 0, turn)
        for x, z, turn, name, high, back in ((0.1020, -0.0600, 84, "bare_a", 0.0360, False), (-0.1060, -0.0330, 95, "bare_b", 0.0400, False), (0.1000, 0.0700, 96, "scrape_a", 0.0260, True), (-0.1000, 0.1420, 88, "bare_c", 0.0420, True)):
            over_it(p, up(x, z, turn), name, high, (7, 5), 0.0005, 0.16, back=back)
        for s, x, z in ((1, 0.1280, 0.0900), (-1, 0.1280, -0.0080)):
            over_it(p, at(s * 0.1500, 0.1000, z, 90 * s, -45), "ran", 0.0520, (4, 4), 0.0005, 0.10, back=s < 0)
    return p


PIECES = {
    "S6_Body": hull,
    "S6_Head": made("S6_Head", head_),
    "S6_Hip": made("S6_Hip", hip),
    "S6_Thigh": made("S6_Thigh", thigh),
    "S6_Shin": made("S6_Shin", shin),
    "S6_Foot": made("S6_Foot", foot),
    "S6_Cyl": made("S6_Cyl", cylinder),
    "S6_Rod": made("S6_Rod", rod),
    "S6_Jaw": made("S6_Jaw", jaw),
    "S6_Torch": made("S6_Torch", torch),
    **{f"S6_Upper{k}": (lambda k=k: upper(k)) for k in range(6)},
    **{f"S6_Lower{k}": (lambda k=k: lower(k)) for k in range(6)},
    "Husk": husk,
}


# --- put together, to look at ----------------------------------------------------------------------------

def along(a, b, hinge):
    """ClimberModel._bone."""
    z = (a - b).normalized()
    x = (hinge - z * hinge.dot(z)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    return Matrix.Translation(a) @ m


def leg(k, to=None):
    """ClimberModel.foot, for a sole flat on a deck, to a place its knee can reach: every piece of leg k and where it goes, in the droid's own space."""
    row, s = k // 2, 1 if k % 2 == 0 else -1
    lift = Vector((0, HIGH, 0))
    to = Vector(to) if to else Vector((STAND[row][0] * s, 0, STAND[row][2]))
    a = to + Vector((0, SOLE, 0)) - lift
    h = Vector((HIPS[row][0] * s, *HIPS[row][1:]))
    plain = Vector((STAND[row][0] * s, 0, STAND[row][2])) - h
    plain.y = 0
    plain.normalize()
    flat = a - h
    flat.y = 0
    turn = math.atan2(plain.cross(flat).y, plain.dot(flat))
    wide = SPLAY[row] * s * (1 if k < 2 else -1)
    far = (a - (h + (Matrix.Rotation(turn, 3, "Y") @ plain) * HIP)).length
    f = min(max((far - 0.42) / 0.18, 0), 1)
    wide *= 1 - f * f * (3 - 2 * f)
    best = None
    for part in [1 - j / 40 for j in range(41)]:
        out = Matrix.Rotation(max(-SWING, min(SWING, turn - wide * part)), 3, "Y") @ plain
        root = h + out * HIP
        line = a - root
        u, v, d = line.dot(out), line.y, line.length
        flatly, need = THIGH * math.hypot(u, v), (THIGH ** 2 + d * d - SHIN ** 2) / 2
        if abs(need) <= flatly:
            pitch = math.atan2(v, u) + math.acos(need / flatly)
            best = out, root, root + (out * math.cos(pitch) + Vector((0, 1, 0)) * math.sin(pitch)) * THIGH
            break
    if best is None:
        n = line.normalized()
        pole = out * u + Vector((0, v, 0))
        pole = (pole - n * pole.dot(n)).normalized()
        q = need / d
        best = out, root, root + n * q + pole * math.sqrt(max(0, THIGH ** 2 - q * q))
    out, root, knee = best
    hinge = (a - knee).cross(knee - root).normalized()
    own, up = Matrix.Diagonal((s, 1, 1, 1)), Vector((0, 1, 0))
    foot_ = own @ at(yaw=(0, 120, -60, 180, 60, -120)[k])  # as mill/climber_model.gd turns them
    U, L = along(root, knee, hinge), along(knee, a, hinge)
    A, B = U @ Vector(RAM_TOP), L @ Vector(RAM_FOOT)
    turned = Matrix((up.cross(-out), up, -out)).transposed().to_4x4()
    w = Matrix.Translation(lift)
    return [("S6_Hip", w @ Matrix.Translation(h) @ turned @ own), ("S6_Thigh", w @ U @ own), (f"S6_Upper{k}", w @ U @ own), ("S6_Shin", w @ L @ own), (f"S6_Lower{k}", w @ L @ own), ("S6_Foot", w @ Matrix.Translation(a) @ turned @ foot_),
            ("S6_Cyl", w @ along(A, B, hinge) @ own), ("S6_Rod", w @ along(B, A, hinge) @ own)]


def standing(what):
    b = at(0, HIGH, 0)
    out = [("S6_Body", b), ("S6_Torch", b @ at(*CHIN))] + ([] if what in ("own", "foot", "jaws") else [("S6_Head", b @ at(*NECK))])
    for s in (-1, 1):
        out.append(("S6_Jaw", b @ at(s * JAWS[0], *JAWS[1:]) @ Matrix.Diagonal((s, 1, 1, 1)) @ Matrix.Rotation(0.10 - 0.85 * 0.25, 4, "Y")))
    for k in range(6):
        out += leg(k, {0: (0.26, 0.20, -0.42), 4: (0.30, 0.0, 0.75), 2: (0.40, 0.05, -0.05)}.get(k) if what == "awkward" else None)
    return out


VIEWS = {"own": ((0, 0.50, -0.20), (0, 0.0, -0.88), 18), "foot": ((0.05, 0.46, -0.24), (0.33, 0.12, -0.54), 34), "stand": ((-0.95, 0.62, -1.15), (0, 0.20, 0), 42), "side": ((1.35, 0.42, -0.1), (0, 0.20, 0), 42), "top": ((0.0, 1.5, 0.35), (0, 0.2, 0), 42),
         "behind": ((0.65, 0.70, 0.90), (0, 0.24, 0), 42), "face": ((-0.12, 0.36, -0.85), (0, 0.31, -0.2), 50), "awkward": ((-0.35, 0.85, -1.35), (0, 0.22, -0.1), 40), "leg": ((0.95, 0.42, -0.55), (0.34, 0.20, -0.30), 50), "winch": ((0.30, 0.55, 0.62), (0, 0.32, 0.18), 50),
         "jaws": ((0.0, 0.52, -0.12), (0, 0.28, -0.32), 40), "sole": ((0.60, 0.02, -0.90), (0.35, 0.05, -0.58), 60), "husk": ((0.7, 0.72, 0.95), (0, 0.24, 0), 50), "husk2": ((-0.7, 0.60, -0.85), (0, 0.24, 0), 50), "husk3": ((0.9, 1.1, -0.5), (0, 0.24, 0), 50)}


def look(out, what):
    """By the light of a lamp on the watcher's brow. On the processor, so it stands in nobody's way."""
    put_ = shapes.TO_BLENDER
    places = [("Husk", at())] if "husk" in what else standing(what)
    made_ = {n: PIECES[n]().done() for n in {n for n, _ in places}}
    for n, w in places:
        ob = bpy.data.objects.new(n + "At", made_[n].data)
        bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        ob.matrix_world = put_ @ w @ put_.inverted()
    print(json.dumps({n: sum(len(f.vertices) - 2 for f in o.data.polygons) for n, o in made_.items()}), flush=True)
    for o in made_.values():
        o.hide_render = True
    root = Path(__file__).resolve().parents[2]
    skins = json.loads((root / "halls/skins.json").read_text(encoding="utf8"))
    for m in bpy.data.materials:
        m.use_nodes = True
        b, s = m.node_tree.nodes.get("Principled BSDF"), skins.get(m.name, {"colour": (0.9, 0.6, 0.3) if m.name in ("lamp", "lens", "beam") else (0.8, 0.1, 0.6)})
        if m.name not in skins and m.name not in ("lens", "beam"):
            print("no such skin:", m.name)
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (*s["colour"], 1), s.get("rough", 0.5), s.get("metal", 0)
        if m.name in ("lamp", "lens", "beam"):
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1, 0.7, 0.42, 1), 1.0
        if m.name == "mark":
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(root / "assets/marks/climb.png"))
            u = m.node_tree.nodes.new("ShaderNodeUVMap")
            u.uv_map = "mark"
            m.node_tree.links.new(u.outputs[0], t.inputs[0])
            m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
            m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    eye, to, lens = VIEWS[what]
    eye, to = put_ @ Vector(eye), put_ @ Vector(to)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.location, cam.data.lens, cam.data.clip_start = eye, lens, 0.01
    cam.rotation_euler = (to - eye).to_track_quat("-Z", "Y").to_euler()
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    near = (to - eye).length
    lamp.data.energy, lamp.data.size = 16 * near * near, 0.18
    lamp.location, lamp.rotation_euler = eye + Vector((0.14, 0, 0.16)), (to - eye - Vector((0.14, 0, 0.16))).to_track_quat("-Z", "Y").to_euler()
    floor = bpy.data.meshes.new("floor")
    floor.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    s = bpy.context.scene
    for o in (cam, lamp, bpy.data.objects.new("floor", floor)):
        s.collection.objects.link(o)
    s.camera, s.world = cam, bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.11, 0.12, 1)
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 32, True
    s.render.threads_mode, s.render.threads = "FIXED", 8
    s.render.resolution_x, s.render.resolution_y, s.render.filepath = 1400, 900, out
    s.view_settings.view_transform = "AgX"
    bpy.ops.render.render(write_still=True)
    print("wrote", out, flush=True)


def main(out):
    start()
    marks_of("climb")
    if "look" in sys.argv:
        look(out, sys.argv[sys.argv.index("look") + 1])
        return
    obs = {n: make().done() for n, make in PIECES.items()}
    for ob in obs.values():
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    for ob in obs.values():  # each by itself, seen from all round: what its neighbours hide now shows when a joint bends
        only_seen([ob], round_about(ob), keep=("lamp", "window", "lens", "beam", "mark"), big=0.0)
    wide = lay_out(list(obs.values()), PAGES["all"])
    for ob in obs.values():
        ob["page"], ob["dots"], ob["across"] = "all", PAGES["all"], wide
    for n, ob in obs.items():
        print(f"wrote {n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for k, ob in enumerate(obs.values()):  # all are drawn about the same nought: for the bake each stands out of the others' shade
        ob.location.x = 10.0 * k
    s = bpy.context.scene
    s["lane"], s["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
