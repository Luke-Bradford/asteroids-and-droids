"""M-1's make drawn again: the player's own arms and hands, the second player, Tuck and K-2. A piece to each moving part, every pivot at its origin.

blender --background --factory-startup --python tools/blender/repair.py -- <work.blend>
       ... -- <picture.png> look hand|back|palm|arm     a quick picture of it put together, to draw by
Every piece here takes the place of the one of its name in droids.py: halls/droid_model.gd and mill/mill_arms.gd join them and move them, so pivots,
lengths and the way each looks are theirs. Forward is -z. All of it is drawn small and made 1.3 times bigger by the game: an M4 head is 5.4 mm here.
docs/superpowers/specs/2026-12-31-the-droids.md has the cards.

NAME          Work hand.
WHAT IT DOES  Holds a fuse without crushing it and hangs a droid's weight from a rail.
HOW IT IS BUILT  Every motor sits in the forearm and pulls the fingers by cords, so a finger is only two steel cheeks with a gap between them, a pin
              through each end, and a cord over a wheel on the pin. A rubber pad is screwed on under it.
A HUNDRED YEARS LATER   Pins bright. The first two fingers' pads worn flat and shiny. The thumb's was cut from a drive belt and is held by a hose clip.
              The lid on the back of the hand has lost its paint where it knocks on things: along its front edge. One of its corners is bent.
LEAVES OUT    White tubes. Black balls. A glove.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import marks_of  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, _swell, curve, limb, loft, pierced, pressed, rounded, skin  # noqa: E402
from seen import only_seen, round_about  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "hands": 2048,
    "body": 2048,
}
WIRE = 0.060  # how long the picture of a cord is
SHEET = 2048  # how many dots high the sheet of marks is
ALONG = (0, 0, 0, 0, 0, 90)  # what stands along y laid along x
AHEAD = (0, 0, 0, 0, -90)  # and laid along -z


class Own(Raw):
    """Seen at arm's length and hung on many joints: a round thing gets as many sides as it is told to and no more."""

    def lathe(self, mat, where, profile, sides=14, bevel=0.0, edge="edge", sharp=25.0):
        rings = [[self.bm.verts.new(where @ Vector((r * math.cos(t * math.tau / sides), h, r * math.sin(t * math.tau / sides)))) for t in range(sides)] if r > 1e-6 else [self.bm.verts.new(where @ Vector((0, h, 0)))] for r, h in profile]
        faces = []
        for a, b in zip(rings, rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            for t in range(sides):
                u = (t + 1) % sides
                faces.append(self.bm.faces.new([a[0], b[t], b[u]] if len(a) == 1 else [a[t], b[0], a[u]] if len(b) == 1 else [a[t], b[t], b[u], a[u]]))
        self._finish(faces, mat, 0, edge)
        if profile[0][0] > 1e-6 or profile[-1][0] > 1e-6:  # open: which side of it is out has to be said
            hub, way = where.translation, (where.to_3x3() @ Vector((0, 1, 0))).normalized()
            for (r, h), (r2, h2), k in zip(profile, profile[1:], range(len(profile))):
                for f in faces[k * sides:(k + 1) * sides] if len(faces) == sides * (len(profile) - 1) else ():
                    c = f.calc_center_median()
                    side = c - hub - way * (c - hub).dot(way)
                    out = side.normalized() * (h2 - h) - way * (r2 - r)  # a line drawn up the outside of a thing has the thing on its left
                    self.inward.append((f, c + out.normalized()))

    def pipe(self, mat, points, r, bend=None, sides=8):
        """Open at both ends too, so here also it is said which side of it is out."""
        n = len(self.bm.faces)
        super().pipe(mat, points, r, bend, sides)
        self.bm.faces.ensure_lookup_table()
        new = self.bm.faces[n:]
        for k in range(0, len(new), sides):
            every = [v.co for f in new[k:k + sides] for v in f.verts]
            mid = sum(every, Vector()) / len(every)
            self.inward += [(f, f.calc_center_median() * 2 - mid) for f in new[k:k + sides]]

    def wire(self, points, r, bend=None, sides=5):
        """A cord laid up of strands: round it lies the picture of them, for so many are not worth modelling."""
        n = len(self.bm.faces)
        self.pipe("m1_wire", points, r, bend, sides)
        if "wire" not in fit.MARKS:
            return
        u0, v0, u1, v1, _ = fit.MARKS["wire"]
        along, slot, laid = 0.0, self._slot("mark"), self.bm.faces.layers.int.get("laid") or self.bm.faces.layers.int.new("laid")
        self.bm.faces.ensure_lookup_table()
        new = self.bm.faces[n:]
        for k in range(0, len(new), sides):
            some = new[k:k + sides]
            corners = [[v.co.copy() for v in f.verts] for f in some]
            near, far = (sum((c[i] for c in corners), Vector()) / sides for i in (0, 3))
            step = (far - near).length / WIRE
            for t, c in enumerate(corners):
                f = self.bm.faces.new([self.bm.verts.new(q + (q - m).normalized() * 0.00007) for q, m in zip(c, (near, near, far, far))])
                f.material_index, f.smooth, f[laid] = slot, True, 1
                self.inward.append((f, sum(c, Vector()) / 2 - (near + far) / 2))
                for l, (a, b) in zip(f.loops, ((along, t), (along, t + 1), (along + step, t + 1), (along + step, t))):
                    l[self.marked].uv = (u0 + (u1 - u0) * min(a, 1), v0 + (v1 - v0) * b / sides)
            along += step

    def _cut_fine(self):
        """Which side of a thin closed plate is out Blender guesses from its farthest face, and that one stands edge-on to the guess. What a shut thing
        holds, counted with its sign, does not guess."""
        left = set(self.bm.faces)
        while left:
            part, todo = [], [left.pop()]
            while todo:
                f = todo.pop()
                part.append(f)
                for e in f.edges:
                    for o in e.link_faces:
                        if o in left:
                            left.discard(o)
                            todo.append(o)
            if all(len(e.link_faces) == 2 for f in part for e in f.edges):
                middle = part[0].verts[0].co
                if sum((f.calc_center_median() - middle).dot(f.normal) * f.calc_area() for f in part) < 0:
                    for f in part:
                        f.normal_flip()

    def over(self):
        """Turn a right-hand piece into a left-hand one, before anything is written on it."""
        self.bm.transform(Matrix.Diagonal((-1, 1, 1, 1)))
        self.inward = [(f, Vector((-c.x, c.y, c.z))) for f, c in self.inward]
        self.ends = [(who, Vector((-c.x, c.y, c.z)), Vector((-w.x, w.y, w.z)), r) for who, c, w, r in self.ends]
        return self


# --- small things ----------------------------------------------------------------------------------------

def put(p, w, name, dots=8.0, turn=0.0, **more):
    """A mark at the size it was drawn for: `dots` of the sheet to the millimetre."""
    mark(p, w, name, (fit.MARKS[name][3] - fit.MARKS[name][1]) * SHEET / dots / 1000, turn, **more)


def socket(p, w, r=0.0027, h=0.0024, mat="m1_bright"):
    """A screw with a hole for a key in its head, standing along y."""
    if r < 0.0025:  # nobody looks into one so small
        p.lathe(mat, w, [(r, 0), (r, h * 0.8), (r * 0.8, h), (0, h)], 8)
        p.lathe("shadow", w, [(r * 0.5, h + 0.0001), (0, h + 0.0001)], 6)
        return
    p.lathe(mat, w, [(r, 0), (r, h * 0.78), (r * 0.84, h), (r * 0.52, h)], 10)
    p.lathe("shadow", w, [(r * 0.52, h), (r * 0.52, h * 0.35), (0, h * 0.35)], 6)


def hexed(p, w, r=0.0038, h=0.0030, mat="m1_steel", turn=None, washer=True):
    """A bolt's head on its washer: six flats, standing along y. `r`: half of what a spanner takes."""
    if washer:
        p.lathe("m1_bright", w, [(r * 1.55, 0), (r * 1.55, 0.0007), (r * 0.8, 0.0007)], 10)
    p.lathe(mat, w @ at(0, 0, 0, random.uniform(0, 60) if turn is None else turn), [(r * 1.155, 0.0007), (r * 1.155, h * 0.85), (r * 0.98, h), (0, h)], 6)


def over_it(p, w, name, high, cuts=(8, 6), lift=0.0002, deep=0.05, on=None, back=False):
    """A mark laid down over whatever is under it, bent as that is, and cut off where that ends. `w`: its middle, +z out of the thing. `on`: another
    piece, that this one goes over. `back`: the other way round, so that no two need be the same."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    if back:
        u0, u1 = u1, u0
    under = (on or p).bm
    under.normal_update()
    tree, wide, way, vs = BVHTree.FromBMesh(under), high * shape, (w.to_3x3() @ Vector((0, 0, 1))).normalized(), {}
    for j in range(cuts[1] + 1):
        for i in range(cuts[0] + 1):
            spot, normal, _, _ = tree.ray_cast(w @ Vector(((i / cuts[0] - 0.5) * wide, (j / cuts[1] - 0.5) * high, 0.012)), -way, deep)
            if spot is not None and abs(normal.dot(way)) > 0.3:
                vs[i, j] = p.bm.verts.new(spot + way * lift)
    laid, slot = p.bm.faces.layers.int["laid"], p._slot("mark")
    for i, j in [q for q in vs if all((q[0] + a, q[1] + b) in vs for a, b in ((1, 0), (0, 1), (1, 1)))]:
        around = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
        if max((vs[a].co - vs[b].co).length for a, b in zip(around, around[1:])) > 1.8 * max(wide / cuts[0], high / cuts[1]):
            continue  # it would hang down over an edge
        f = p.bm.faces.new([vs[q] for q in around])
        f.material_index, f.smooth, f[laid] = slot, True, 1
        p.inward.append((f, f.calc_center_median() + way))
        for l, (a, b) in zip(f.loops, around):
            l[p.marked].uv = (u0 + (u1 - u0) * a / cuts[0], v0 + (v1 - v0) * b / cuts[1])
    for v in [v for v in vs.values() if not v.link_faces]:
        p.bm.verts.remove(v)


def rubbed(p, n):
    """Of what was drawn since there were `n` faces, the broken upper edges: there the black has gone, for they knock on everything."""
    p.bm.faces.ensure_lookup_table()
    slot = p._slot("m1_edge")
    for f in p.bm.faces[n:]:
        f.normal_update()
        if abs(f.normal.x) > 0.4 and abs(f.normal.y) > 0.4 and f.calc_center_median().y > 0:
            f.material_index = slot


def cheek(p, mat, line, soft=0.0010):
    """A plate on edge that runs along z: (z, lowest, highest, its face toward the middle, its outer face) at each place along it. The outer corners are broken."""
    rings = []
    for z, lo, hi, a, b in line:
        o = math.copysign(soft, b - a)
        rings.append([Vector((a, lo, z)), Vector((b - o, lo, z)), Vector((b, lo + soft, z)), Vector((b, hi - soft, z)), Vector((b - o, hi, z)), Vector((a, hi, z))])
    n = len(p.bm.faces)
    skin(p, mat, rings)
    rubbed(p, n)


def lobe(z, r, a, b, angles, y=0.0):
    """The round end of a cheek, about a pin at z: `angles` from straight across the pin, forward the more negative."""
    return [(z + r * math.sin(math.radians(t)), y - r * math.cos(math.radians(t)), y + r * math.cos(math.radians(t)), a, b) for t in angles]


def drawn(p, mat, profile, xs, squeeze=None):
    """A shape cut from the side, as (z, y), and as thick in x as `xs` says: (x, how far its edge is drawn in there)."""
    n, rings = len(profile), []
    mid = Vector((sum(z for z, _ in profile) / n, sum(y for _, y in profile) / n))
    for x, pull in xs:
        ring = []
        for k, (z, y) in enumerate(profile):
            a, b, c = Vector(profile[k - 1]), Vector((z, y)), Vector(profile[(k + 1) % n])
            out = Vector(((c - a).y, -(c - a).x)).normalized()
            if out.dot(b - mid) < 0:
                out = -out
            q = b - out * pull
            ring.append(Vector((x * (squeeze(q.x) if squeeze else 1), q.y, q.x)))
        rings.append(ring)
    skin(p, mat, rings)


# --- the fingers -----------------------------------------------------------------------------------------

LINK, TIP = 0.052, 0.050
PIN = 0.0086  # how big round the end of a link is


def tongue(p):
    """The root of a finger's bone: narrow, to turn in the fork of the one before; and in its middle the wheel its cord goes over."""
    p.lathe("m1_bush", at(*ALONG), [(0.0046, -0.0016), (0.0062, -0.0015), (0.0056, 0), (0.0062, 0.0015), (0.0046, 0.0016)], 12)


THUMB = Vector((-0.043, -0.012, -0.040))
CUP = Vector((-0.17, -0.44, -0.86)).normalized()  # halfway between the thumb out and the thumb shut


def finger(name="M1_Finger", steel="m1_steel", worn=False, thumb=False):
    """Between two joints: two cheeks, spread to a fork at the far end, and air between them. One was made new, and nobody blackened it."""
    p = Own(name)
    if thumb:  # it swings two ways, so it hangs in a ball; the cords and the lead come up through that
        p.lathe("m1_rod", at(*AHEAD), [(0.0070, -0.0092), (0.0098, -0.0062), (0.0114, -0.0020), (0.0114, 0.0022), (0.0098, 0.0062), (0.0078, 0.0086)], 18)
        p.lathe("m1_steel", at(*AHEAD), [(0.0078, 0.0084), (0.0088, 0.0090), (0.0088, 0.0122), (0.0080, 0.0130), (0, 0.0130)], 14)
        p.box("m1_steel", at(0, 0.0004, -0.0136), (0.0176, 0.0128, 0.0030), 0.0005, "m1_steel")
    else:
        tongue(p)
    for s in (-1, 1):
        a, b, a2, b2 = (s * v for v in (0.0018, 0.0057, 0.0061, 0.0100))
        root = [(-0.0128, -0.0050, 0.0062, a2, b2), (-0.0168, -0.0050, 0.0062, a2, b2), (-0.0195, -0.0050, 0.0066, a2, b2)] if thumb else lobe(0, 0.0081, a, b, (58, 34, 10, -14, -38)) + [(-0.0092, -0.0050, 0.0058, a, b), (-0.0112, -0.0048, 0.0058, a, b), (-0.0168, -0.0050, 0.0062, a2, b2), (-0.0195, -0.0050, 0.0066, a2, b2)]
        cheek(p, steel, root)
        cheek(p, steel, [(-0.0190, 0.0024, 0.0066, a2, b2), (-0.0340, 0.0024, 0.0066, a2, b2)])
        cheek(p, steel, [(-0.0190, -0.0050, -0.0016, a2, b2), (-0.0340, -0.0050, -0.0016, a2, b2)])
        cheek(p, steel, [(-0.0335, -0.0050, 0.0066, a2, b2), (-0.0400, -0.0050, 0.0066, a2, b2), (-0.0440, -0.0056, 0.0070, a2, b2)] + lobe(-LINK, PIN, a2, b2, (36, 12, -12, -36, -60)))
        # The pin's end: a wheel for the outer cord, a washer, a flat head worn bright.
        w = at(s * 0.0100, 0, -LINK, 0, 0, -90 * s)
        p.lathe("m1_bush", w, [(0.0064, 0), (0.0054, 0.0011), (0.0064, 0.0022), (0.0038, 0.0022)], 14)
        p.lathe("m1_bright", w, [(0.0040, 0.0022), (0.0036, 0.0032), (0, 0.0032)], 12)
        p.lathe("shadow", w, [(0.0016, 0.0033), (0, 0.0033)], 6)
        # The outer cord comes out of the cheek through an eye and goes forward to that wheel.
        eye = Vector((s * 0.0100, 0.0046, -0.0208))
        p.lathe("m1_bush", aim(eye, eye + Vector((s, 0, 0))), [(0.0022, -0.5), (0.0020, -0.4988), (0, -0.4988)], 7)
        p.wire([(s * 0.0098, 0.0046, -0.0208), (s * 0.0111, 0.0047, -0.0236), (s * 0.0111, 0.0053, -LINK)], 0.0008, 0.0, 4)
        # The ears of the pad's shoe, a screw through each.
        p.box(steel, at(s * 0.0106, -0.0046, -0.0270), (0.0013, 0.0066, 0.0080), 0.0005, steel)
        socket(p, at(s * 0.0112, -0.0036, -0.0270, 0, 0, -90 * s), 0.0019, 0.0013)
    for z, y in ((-0.0215, -0.0030), (-0.0365, 0.0030)):  # what keeps the cheeks apart
        p.lathe(steel, at(0, y, z, 0, 0, 90), [(0.0019, -0.0062), (0.0019, 0.0062)], 8)
    p.wire([(0, 0.0052, -0.0150), (0, 0.0064, -0.0240), (0, 0.0064, -LINK)] if thumb else [(0, 0.0064, 0.0000), (0, 0.0064, -LINK)], 0.0008, 0.004 if thumb else 0.0)
    if thumb:
        p.lathe("m1_bright", at(0, 0.0052, 0, 0, -90), [(0.0022, 0.0148), (0.0022, 0.0176), (0.0011, 0.0184)], 8)
    p.pipe("m1_lead", [(-0.0036, 0.0020, -0.0115), (-0.0042, 0.0034, -0.0165), (-0.0044, 0.0020, -0.0270), (-0.0036, -0.0030, -0.0330)], 0.0010, 0.0, 5)  # what the pad feels, from its plug to a hole in the root
    p.box("m1_rubber_sheath", at(-0.0036, -0.0040, -0.0332), (0.0042, 0.0030, 0.0044), 0.0004, "m1_rubber_sheath")
    p.box(steel, at(0, 0.0008, -0.0118), (0.0118, 0.0060, 0.0022), 0.0004, steel) if not thumb else None
    # The shoe, and the pad vulcanised on it.
    p.box(steel, at(0, -0.0060, -0.0265), (0.0212, 0.0014, 0.0290), 0.0004, steel)
    n = len(p.bm.verts)
    if worn:  # to nothing but a skin, and a piece torn out of it
        drawn(p, "m1_rubber_worn", [(-0.0122, -0.0067), (-0.0124, -0.0104), (-0.0138, -0.0114), (-0.0230, -0.0117), (-0.0262, -0.0118), (-0.0284, -0.0118), (-0.0310, -0.0117), (-0.0396, -0.0114), (-0.0407, -0.0105), (-0.0408, -0.0067)],
              ((-0.0119, 0.0008), (-0.0111, 0), (0.0111, 0), (0.0119, 0.0008)))
        p.bm.verts.ensure_lookup_table()
        for v in p.bm.verts[n:]:
            if v.co.x > 0.01 and -0.0290 < v.co.z < -0.0255:
                v.co.x -= 0.0034
    else:
        drawn(p, "m1_rubber", [(-0.0122, -0.0067), (-0.0122, -0.0115), (-0.0132, -0.0125), (-0.0208, -0.0125), (-0.0214, -0.0110), (-0.0226, -0.0110), (-0.0232, -0.0125), (-0.0308, -0.0125), (-0.0314, -0.0110), (-0.0326, -0.0110), (-0.0332, -0.0125), (-0.0398, -0.0125), (-0.0408, -0.0115), (-0.0408, -0.0067)],
              ((-0.0120, 0.0008), (-0.0112, 0), (0.0112, 0), (0.0120, 0.0008)))
    return p


BODY = [(-0.0132, 0.0084, -0.0050, 0.0064), (-0.0230, 0.0084, -0.0050, 0.0066), (-0.0330, 0.0080, -0.0050, 0.0064), (-0.0400, 0.0076, -0.0050, 0.0058), (-0.0400, 0.0076, -0.0050, 0.0058), (-0.0452, 0.0066, -0.0050, 0.0044), (-0.0476, 0.0050, -0.0046, 0.0022)]


def pad_line(ribs, flat=0.0):
    """The side of a finger end's pad: under it, and up round its blunt end. `ribs`: how deep what is left of them is; `flat`: how far it is worn at its fullest."""
    under = [(-0.0098, -0.0064), (-0.0098, -0.0112), (-0.0108, -0.0125)]
    for k in range(5):
        z = -0.0165 - k * 0.0058
        low = -0.0125 + flat * math.sin(math.pi * (k + 0.7) / 5.6)
        if ribs:
            under += [(z, low), (z - 0.0006, low + ribs), (z - 0.0016, low + ribs), (z - 0.0022, low)]
        else:
            under += [(z, low)]
    return under + [(-0.0440, -0.0125 + flat * 0.6), (-0.0478, -0.0112), (-0.0500, -0.0082), (-0.0505, -0.0040), (-0.0502, 0.0002), (-0.0492, 0.0014), (-0.0474, 0.0010), (-0.0466, -0.0050)]


def tip(name, kind, more=0.0):
    """`more`: how much longer it is than the common one. No three fingers end level."""
    p = tip_end(name, kind)
    for v in p.bm.verts:
        if v.co.z < -0.0268:
            v.co.z -= more
    p.inward = [(f, Vector((c.x, c.y, c.z - (more if c.z < -0.0268 else 0)))) for f, c in p.inward]
    return p


def tip_end(name, kind):
    """The end of a finger: a small forging with a pad under it and round its end. kind: "worn" flat, "new" enough to have its ribs, or "cut" from a belt."""
    p = Own(name)
    tongue(p)
    for s in (-1, 1):
        a, b = s * 0.0018, s * 0.0057
        cheek(p, "m1_steel", lobe(0, 0.0081, a, b, (58, 34, 10, -14, -38)) + [(-0.0092, -0.0050, 0.0060, a, b), (-0.0145, -0.0050, 0.0062, a, b)])
    def ring(z, half, lo, hi, c=0.0020):
        return [Vector((x, y, z)) for x, y in ((half, lo + c), (half, hi - c), (half - c, hi), (-half + c, hi), (-half, hi - c), (-half, lo + c), (-half + c, lo), (half - c, lo))]
    n = len(p.bm.faces)
    skin(p, "m1_steel", [ring(*q) for q in BODY[:4]])
    rubbed(p, n)
    skin(p, "m1_edge", [ring(*q) for q in BODY[4:]])  # it finds its way in the dark by knocking on things
    p.wire([(0, 0.0064, 0.0), (0, 0.0062, -0.0110), (0, 0.0040, -0.0145)], 0.0008, 0.004)
    if kind == "cut":
        # A piece of drive belt, sawn off by eye: too wide, not square, its canvas showing at the edges.
        w = at(0.0006, 0.0, 0.0, 4.0)
        for y0, y1, wide, mat in ((-0.0064, -0.0082, 0.0252, "m1_belt"), (-0.0082, -0.0090, 0.0246, "m1_canvas"), (-0.0090, -0.0108, 0.0254, "m1_belt"), (-0.0108, -0.0114, 0.0247, "m1_canvas"), (-0.0114, -0.0126, 0.0252, "m1_belt")):
            loft(p, mat, w @ at(0, 0, -0.0296, 0, 90), [(wide, 0.0400, 0.0012, -y0), (wide - (0.0008 if y1 < -0.012 else 0), 0.0400 - (0.0014 if y1 < -0.012 else 0), 0.0012, -y1)], n=1)
        # And the clip off a hose, that has held it on ever since.
        for z in (-0.0262,):
            out = [(0.0088, -0.0052), (0.0088, 0.0050), (0.0070, 0.0071), (-0.0070, 0.0071), (-0.0088, 0.0050), (-0.0088, -0.0052), (-0.0132, -0.0076), (-0.0132, -0.0122), (-0.0120, -0.0130), (0.0120, -0.0130), (0.0132, -0.0122), (0.0132, -0.0076)]
            skin(p, "m1_bright", [[Vector((x * k, y + (0.0008 * (1 if y > 0 else -1) if k < 1 else 0) * 0, z + dz)) for x, y in out] for k, dz in ((0.955, 0.0040), (1.0, 0.0038), (1.0, -0.0038), (0.955, -0.0040))], ends=False)
            loft(p, "m1_bright", at(0.0010, 0.0070, z, 0, -90), [(0.0105, 0.0088, 0.0010, 0), (0.0105, 0.0088, 0.0010, 0.0030), (0.0090, 0.0070, 0.0010, 0.0040)], n=1)
            p.lathe("m1_bright", at(0.0092, 0.0092, z, 0, 0, -90), [(0.0025, -0.004), (0.0025, 0.0012), (0.0021, 0.0018), (0, 0.0018)], 8)
            p.box("shadow", at(0.0110, 0.0092, z, 0, 25), (0.0003, 0.0008, 0.0044), 0)
        return p
    p.box("m1_steel", at(0, -0.0058, -0.0275), (0.0206, 0.0014, 0.0330), 0.0004, "m1_steel")
    line = pad_line(0.0014) if kind == "new" else pad_line(0.0, 0.0010)
    squeeze = lambda z: 1.0 if z > -0.036 else 1.0 - 0.13 * ((-0.036 - z) / 0.0145) ** 2
    drawn(p, "m1_rubber" if kind == "new" else "m1_rubber_worn", line, ((-0.0120, 0.0009), (-0.0111, 0), (0.0111, 0), (0.0120, 0.0009)), squeeze)
    for z in (-0.0200, -0.0335):  # the two screws a pad is changed by, let into the back
        p.lathe("shadow", at(0, 0.00665, z), [(0.0034, 0), (0, 0)], 12)
        p.lathe("m1_bright", at(0, 0.0061, z), [(0.0028, 0), (0.0028, 0.0009), (0.0024, 0.0012), (0.0013, 0.0012)], 10)
        p.lathe("shadow", at(0, 0.0061, z), [(0.0013, 0.0012), (0.0013, 0.0008), (0, 0.0008)], 6)
    return p


# --- the hand --------------------------------------------------------------------------------------------

STOP = 0.86  # the stops of the sheaths stand nearer the middle than the knuckles do, for the lid has to shut over them
KNUCKLES = (-0.031, 0.0, 0.031)
LID = ((0.0165, 0.0280), (0.0240, 0.0305), (0.0720, 0.0352), (0.0745, 0.0352))  # how far forward, and half how wide it is there


def lid(p):
    """Folded from sheet: flat on top, sloped to either side, its lips turned down. It stands off on four posts, and one sees in under it all round."""
    def across(f, half, y=0.0, bent=0.0):
        k = half / 0.0352
        out = [(-half, 0.0085), (-half, 0.0135), (-half + 0.0012, 0.0152), (-0.0215 * k, 0.0212), (-0.0200 * k, 0.0216), (0.0200 * k, 0.0216), (0.0215 * k, 0.0212), (half - 0.0012, 0.0152), (half, 0.0135), (half, 0.0085)]
        inn = [(half - 0.0017, 0.0085), (half - 0.0017, 0.0130), (0.0208 * k, 0.0195), (-0.0208 * k, 0.0195), (-half + 0.0017, 0.0130), (-half + 0.0017, 0.0085)]
        # The corner over the last finger was caught under something once.
        return [Vector((x, v + y - bent * max(0.0, (x - 0.012) / 0.023) ** 1.6, -f)) for x, v in out + inn]
    skin(p, "m1_lid", [across(0.0165, 0.0280, -0.0004), across(0.0180, 0.0286), across(0.0440, 0.0320), across(0.0600, 0.0340, 0, 0.0004), across(0.0680, 0.0350, 0, 0.0010), across(0.0732, 0.0352, 0, 0.0020), across(0.0745, 0.0352, -0.0004, 0.0024)])
    for x, f, top in ((-0.0155, 0.0235, 0.0216), (0.0155, 0.0235, 0.0216), (-0.0165, 0.0665, 0.0216), (0.0165, 0.0665, 0.0213)):
        p.lathe("m1_bush", at(x, 0.0, -f), [(0.0030, 0.0030), (0.0030, 0.0196)], 8)
        if (x > 0) != (f > 0.05) or x < 0:
            socket(p, at(x, top, -f), 0.0030, 0.0022)
        else:  # not one of its own: longer, and it stands crooked on two washers
            p.lathe("m1_bright", at(x, top, -f), [(0.0042, 0), (0.0042, 0.0013), (0, 0.0013)], 18)
            hexed(p, at(x, top + 0.0012, -f, 0, 3), 0.0030, 0.0030, "m1_steel", 17)


def palm(name):
    """From the ball of the wrist to the knuckles, palm down, thumb to -x: a plate with everything bolted to it."""
    p, left = Own(name), name.endswith("L")
    random.seed(7 if left else 5)
    # The ball it turns on, run bright, and the flange that bolts it to the plate. The cords go through its middle, so that a bent wrist does not pull them.
    p.lathe("m1_rod", at(*AHEAD), [(0.0170, -0.0140), (0.0204, -0.0082), (0.0218, -0.0020), (0.0218, 0.0030), (0.0200, 0.0088), (0.0150, 0.0152)], 22)
    p.lathe("m1_steel", at(*AHEAD), [(0.0150, 0.0150), (0.0185, 0.0156), (0.0200, 0.0166), (0.0200, 0.0205), (0.0185, 0.0218), (0, 0.0218)], 20)
    bolts(p, at(0, 0, -0.0163, 0, FACE), 0.0158, 6, 0.0023)
    # The plate of the hand.
    out = [(-0.0185, 0.0170), (0.0185, 0.0170), (0.0250, 0.0290), (0.0420, 0.0600), (0.0432, 0.0880), (0.0390, 0.0905), (0.0226, 0.0905), (0.0200, 0.0870), (0.0110, 0.0870), (0.0085, 0.0905), (-0.0085, 0.0905), (-0.0110, 0.0870), (-0.0200, 0.0870), (-0.0226, 0.0905), (-0.0390, 0.0905), (-0.0432, 0.0880), (-0.0420, 0.0640), (-0.0300, 0.0540), (-0.0275, 0.0300)]
    pierced(p, "m1_plate", at(0, 0, 0, 0, -90), out, [], 0.0060, 0.0007, "m1_plate")
    # The forks the fingers turn in, each with its pin.
    for x in KNUCKLES:
        for s in (-1, 1):
            a, b = x + s * 0.0061, x + s * 0.0100
            cheek(p, "m1_steel", [(-0.0790, -0.0062, 0.0058, a, b), (-0.0860, -0.0066, 0.0070, a, b)] + lobe(-0.098, PIN, a, b, (30, 4, -22, -46, -66)))
            w = at(b, 0, -0.098, 0, 0, -90 * s)
            p.lathe("m1_bush", w, [(0.0060, 0), (0.0060, 0.0009), (0.0036, 0.0009)], 10)
            p.lathe("m1_bright", w, [(0.0040, 0.0009), (0.0036, 0.0021), (0, 0.0021)], 10)
            p.lathe("shadow", w, [(0.0016, 0.0022), (0, 0.0022)], 6)
        # Three cords to a finger: each comes in its own sheath as far as a stop screwed to the plate, and goes on bare.
        for d, y in ((0, 0.0094), (-0.0046, 0.0074), (0.0046, 0.0074)):
            p.pipe("m1_rubber_sheath", [(x * 0.30 + d * 0.7, 0.0100 + (0.002 if d else 0.0035), -0.0200), (x * 0.80 + d, 0.0092 if d else 0.0112, -0.0600), (x * STOP + d, y, -0.0755)], 0.0021, 0.0, 4)
            p.lathe("m1_bright", at(x * STOP + d, y, 0, 0, -90), [(0.0027, 0.0740), (0.0027, 0.0790), (0.0010, 0.0800)], 6)
            p.wire([(x * STOP + d, y, -0.0795), (x + d * 0.35, 0.0062, -0.0955)], 0.0008, 0.0)
        p.box("m1_steel", at(x * STOP, 0.0062, -0.0768), (0.0166, 0.0104, 0.0030), 0.0006, "m1_steel")
    lid(p)
    # Under the plate a cast box, that takes the load of whatever lies in the hand; and the pad on that.
    loft(p, "m1_cast", at(0.002, 0, -0.0520, 0, 90), [(0.0640, 0.0600, 0.008, 0.0028), (0.0690, 0.0650, 0.009, 0.0060), (0.0690, 0.0650, 0.009, 0.0100), (0.0640, 0.0610, 0.009, 0.0200), (0.0560, 0.0560, 0.009, 0.0238)], n=3)
    for x, f in ((-0.022, 0.0820), (0.026, 0.0820), (0.0275, 0.0245)):
        socket(p, at(x, -0.0140, -f + (0.0030 if f > 0.05 else -0.0030), 0, -90 if f > 0.05 else 90), 0.0024, 0.0022)
    p.box("m1_steel", at(0.002, -0.0236, -0.0530), (0.0600, 0.0018, 0.0560), 0.0005, "m1_steel")
    for k in range(4):  # four bars of rubber on one sole; the two in the middle are worn to a shine
        f = 0.0325 + k * 0.0138
        loft(p, "m1_rubber_worn" if k in (1, 2) else "m1_rubber", at(0.002, 0, -f, 0, 90), [(0.0620, 0.0126, 0.002, 0.0244), (0.0620, 0.0126, 0.002, 0.0298), (0.0600, 0.0104, 0.002, 0.0310)], n=1)
    # The thumb's cup: a housing on a bracket at the side, its ring held on by screws, a rubber lip against the ball.
    look = THUMB.copy()
    w = Matrix.Translation(look) @ Vector((0, 1, 0)).rotation_difference(CUP).to_matrix().to_4x4()
    p.lathe("m1_steel", w, [(0, -0.0158), (0.0060, -0.0158), (0.0064, -0.0146), (0.0100, -0.0146), (0.0138, -0.0124), (0.0150, -0.0090), (0.0152, -0.0070)], 20)
    p.lathe("shadow", w, [(0.0149, -0.0072), (0.0149, -0.0058)], 20)
    p.lathe("m1_edge", w, [(0.0152, -0.0062), (0.0163, -0.0058), (0.0163, -0.0024), (0.0155, -0.0020), (0.0155, -0.0004), (0.0160, 0.0000), (0.0160, 0.0010)], 20)
    for k in range(4):  # what holds the two halves together
        a = math.radians(k * 90 + 40)
        p.lathe("m1_bright", w @ at(0.0118 * math.cos(a), -0.0136, 0.0118 * math.sin(a), 0, 180), [(0.0019, -0.0010), (0.0019, 0.0012), (0.0014, 0.0016), (0, 0.0016)], 6)
    p.lathe("m1_steel", w, [(0.0158, 0.0008), (0.0172, 0.0008), (0.0172, 0.0044), (0.0164, 0.0052), (0.0128, 0.0052)], 20)
    p.lathe("m1_rubber", w, [(0.0130, 0.0050), (0.0124, 0.0064), (0.0108, 0.0060), (0.0104, 0.0040)], 18)
    for k in range(5):
        a = math.radians(k * 72 + 20)
        p.lathe("m1_bright", w @ at(0.0150 * math.cos(a), 0.0052, 0.0150 * math.sin(a)), [(0.0015, 0), (0.0015, 0.0012), (0, 0.0012)], 6)
    loft(p, "m1_cast", at(-0.0315, -0.0100, -0.0310, 0, 0, 90), [(0.0150, 0.0230, 0.003, -0.0040), (0.0190, 0.0260, 0.004, 0.0030), (0.0160, 0.0200, 0.005, 0.0110)], n=2)
    if left:
        p.over()
    k = -1 if left else 1
    if "hand_r" in fit.MARKS:
        over_it(p, at(k * 0.0035, 0.0230, -0.0450, 0, -90), "hand_l" if left else "hand_r", 0.0280, (3, 3), 0.0002)
        over_it(p, at(0, 0.0230, -0.0684, 0, -90), "lid_front", 0.0118, (16, 5), 0.0003, 0.0215)
        over_it(p, at(k * -0.0148, 0.0230, -0.0440, 0, -90, 90), "tally", 0.0107, (4, 2), 0.0004)
    return p


def wrist():
    """The wrist's own motor, that whole drum turns: a flange of bolts, a gap, the housing, and the ring that keeps the ball of the hand in."""
    p = Own("M1_Wrist")
    random.seed(3)
    w = at(*AHEAD)
    p.lathe("m1_edge", w, [(0.0200, -0.0040), (0.0355, -0.0040), (0.0355, 0.0040), (0.0345, 0.0050), (0.0300, 0.0050)], 22)
    for k in range(8):
        a = math.radians(k * 45 + 10)
        p.lathe("m1_bright", at(0.0325 * math.cos(a), 0.0325 * math.sin(a), -0.0050, 0, -90), [(0.0023, 0), (0.0023, 0.0020), (0, 0.0020)], 6)
    p.lathe("shadow", w, [(0.0300, 0.0050), (0.0300, 0.0085)], 18)
    p.lathe("m1_rubber", w, [(0.0300, 0.0082), (0.0338, 0.0086), (0.0326, 0.0104), (0.0310, 0.0108)], 20)
    p.lathe("m1_cast", w, [(0.0310, 0.0100), (0.0322, 0.0112), (0.0322, 0.0300), (0.0312, 0.0318), (0.0290, 0.0322)], 22)
    for k in range(24):  # cooling ribs, cast on, with a bare place where the lead goes in
        a = math.radians(k * 15 + 7)
        if k % 8 == 5:
            continue
        o, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        skin(p, "m1_cast", [[o * r + t * h + Vector((0, 0, -z)) for r, z in ((0.0315, 0.0128), (0.0342, 0.0142), (0.0342, 0.0272), (0.0315, 0.0286))] for h in (-0.0011, 0.0011)])
    p.lathe("m1_edge", w, [(0.0290, 0.0318), (0.0322, 0.0328), (0.0322, 0.0382), (0.0290, 0.0424), (0.0236, 0.0432)], 22)
    for k in range(6):
        a = math.radians(k * 60 + 45)
        p.lathe("m1_bright", at(0.0268 * math.cos(a), 0.0268 * math.sin(a), -0.0424, 0, -90), [(0.0022, 0), (0.0022, 0.0020), (0, 0.0020)], 6)
    p.lathe("m1_rubber", w, [(0.0238, 0.0428), (0.0236, 0.0452), (0.0222, 0.0462), (0.0206, 0.0456), (0.0200, 0.0430)], 20)
    p.box("m1_line", at(0, 0.0357, -0.0005), (0.0030, 0.0006, 0.0088), 0)  # where nought is, in white, on this and on what it turns in
    return p


# --- the arm behind it -----------------------------------------------------------------------------------

def folded(p, mat, line, low=-0.010, t=0.0026):
    """Sheet folded over the arm as the lid is over the hand: (z, half its width, how high its top is) at each place along it."""
    def ring(z, half, top):
        def side(k, d):
            h, u = half - d, top - d
            return [(k * h, low), (k * h, u - 0.0310), (k * (h - 0.0022), u - 0.0250), (k * (h * 0.62 + 0.0030), u - 0.0024), (k * (h * 0.62 - 0.0030), u)]
        return [Vector((x, y, z)) for x, y in side(1, 0) + side(-1, 0)[::-1] + side(-1, t) + side(1, t)[::-1]]
    skin(p, mat, [ring(*q) for q in line])


def bolts(p, w, r, n, size=0.0024, first=0.0, skip=(), mat="m1_bright"):
    """A ring of them standing along w's y."""
    for k in range(n):
        if k not in skip:
            a = first + k * math.tau / n
            p.lathe(mat, w @ at(r * math.cos(a), 0, r * math.sin(a), k * 23), [(size, 0), (size, size * 0.9), (0, size * 0.9)], 6)


def joint(p, half, r, mat="m1_cast"):
    """What turns on a pin through the origin, along x: a drum with a bolted flange at either end, a dark gap, a rubber lip, and the pin's own head."""
    for s in (-1, 1):
        w = at(0, 0, 0, 0, 0, -90 * s)
        p.lathe(mat, w, [(r * 0.86, 0), (r * 0.86, half * 0.58), (r, half * 0.60), (r, half * 0.92), (r * 0.60, half * 0.92)], 18)
        bolts(p, w @ at(0, half * 0.92, 0), r * 0.79, 6, 0.0021, 0.3 * s)
        p.lathe("m1_rubber", w, [(r * 0.62, half * 0.90), (r * 0.56, half * 0.98), (r * 0.44, half * 0.94)], 14)
        p.lathe("m1_rod", w, [(r * 0.45, half * 0.90), (r * 0.42, half * 1.05), (0, half * 1.05)], 12)


def lug(p, x, y, z, foot, mat="m1_steel"):
    """Where the elbow's ram takes hold: two ears that stand out of `foot`, x of what they are bolted to, and a pin through them."""
    for s in (-1, 1):
        e = x + s * 0.0128
        cheek(p, mat, [(z + 0.0120, y - 0.0100, y + 0.0100, e - s * 0.0012, e + s * 0.0022), (z + 0.0060, y - 0.0130, y + 0.0130, e - s * 0.0012, e + s * 0.0022), (z - 0.0060, y - 0.0130, y + 0.0130, e - s * 0.0012, e + s * 0.0022), (z - 0.0120, y - 0.0100, y + 0.0100, e - s * 0.0012, e + s * 0.0022)])
    p.box(mat, at((foot + x + 0.012) / 2, y - 0.0150, z), (x + 0.015 - foot, 0.0050, 0.0260), 0.0008, mat)
    p.lathe("m1_bright", at(x, y, z, 0, 0, -90), [(0.0058, 0.0148), (0.0058, 0.0172), (0.0048, 0.0180), (0, 0.0180)], 12)


FORE = [(-0.0680, 0.0480, 0.0490), (-0.0700, 0.0482, 0.0492), (-0.1200, 0.0530, 0.0530), (-0.1960, 0.0500, 0.0505), (-0.2030, 0.0497, 0.0502), (-0.2045, 0.0490, 0.0496)]


def fore(name):
    """From the elbow to the mouth of the ram. A barrel with a frame round it; every motor that pulls a finger lies under it, and one cover over the top."""
    p, left = Own(name), name.endswith("L")
    random.seed(11 if left else 9)
    joint(p, 0.0270, 0.0215)
    loft(p, "m1_cast", at(0, 0, -0.0130, 0, -90), [(0.0360, 0.0360, 0.008, 0), (0.0460, 0.0440, 0.010, 0.0200), (0.0760, 0.0740, 0.022, 0.0370), (0.0800, 0.0780, 0.024, 0.0430)], n=3)
    w = at(*AHEAD)
    p.lathe("m1_turned", w, [(0.0372, 0.0540), (0.0372, 0.2420), (0.0364, 0.2424), (0.0364, 0.2440), (0.0372, 0.2444), (0.0372, 0.2680), (0.0362, 0.2686), (0.0362, 0.2752)], 24)
    p.lathe("m1_edge", w, [(0.0362, 0.2752), (0.0400, 0.2756), (0.0410, 0.2768), (0.0410, 0.2900), (0.0396, 0.2920), (0.0350, 0.2920)], 26)
    p.lathe("m1_rubber", w, [(0.0350, 0.2910), (0.0346, 0.2950), (0.0332, 0.2956), (0.0326, 0.2900)], 22)
    bolts(p, at(0, 0, -0.2915, 0, -90), 0.0378, 7, 0.0021, 0.2, (4,))
    # Two rings of the frame, that the cover is screwed to and the motors hang from.
    for f in (0.0640, 0.2080):
        half = 0.0465 if f < 0.1 else 0.0475
        outer = [(-half, -0.0100), (-half, 0.0180), (-half * 0.60, 0.0455), (half * 0.60, 0.0455), (half, 0.0180), (half, -0.0100), (half * 0.72, -0.0560), (-half * 0.72, -0.0560)]
        pierced(p, "m1_steel", at(0, 0, -f), outer, [[(0.0372 * math.cos(-k * math.tau / 13), 0.0372 * math.sin(-k * math.tau / 13)) for k in range(13)]], 0.0050, 0.0, "m1_steel")
    for s in (-1, 1):  # and the rails between them
        p.box("m1_steel", at(s * 0.0330, -0.0540, -0.1360), (0.0060, 0.0040, 0.1400), 0.0006, "m1_steel")
    # The motors: each a can with a grooved drum on its end, and its cord off to the front.
    for k in range(4):
        f, s = 0.0880 + k * 0.0300, 1 if k % 2 else -1
        w = at(0, -0.0485, -f, 0, 0, -90 * s)
        p.lathe("m1_dark", w, [(0, -0.0290), (0.0112, -0.0290), (0.0112, 0.0060), (0.0092, 0.0066)], 8)
        p.lathe("m1_bush", w, [(0.0118, 0.0070), (0.0118, 0.0084), (0.0088, 0.0088), (0.0088, 0.0238), (0.0118, 0.0240), (0, 0.0250)], 8)
        p.lathe("m1_wire", w, [(0.0088, 0.0104), (0.0100, 0.0112), (0.0100, 0.0130 + 0.0024 * (k * 5 % 3)), (0.0088, 0.0138 + 0.0024 * (k * 5 % 3))], 8)
        p.wire([(s * (0.0120 + 0.0024 * k), -0.0585, -f), (s * (0.0190 + 0.0022 * (k // 2)), -0.0565, -0.2060), (s * (0.0150 + 0.0040 * (k // 2)), -0.0360, -0.2300)], 0.0010, 0.0, 4)
        p.pipe("m1_rubber_sheath", [(s * -0.0290, -0.0485, -f), (s * -0.0350, -0.0470, -f - 0.0060), (s * -0.0370, -0.0400, -0.2000)], 0.0014, 0.0, 4)
    p.box("m1_steel", at(-0.0055, 0.0352, -0.2585), (0.0430, 0.0085, 0.0130), 0.0012, "m1_steel")
    for x in (-0.0055, 0.0125, -0.0235):
        p.lathe("m1_bright", at(x, 0.0393, -0.2600), [(0.0024, 0), (0.0024, 0.0020), (0, 0.0020)], 6)
    for x in (-0.0150, 0.0040):  # two more come over the top, and go in to the barrel through a bronze lip in a block of its own
        y = math.sqrt(0.0372 ** 2 - x * x)
        tilt = math.degrees(math.atan2(-x, y))
        w = at(0, 0, 0, 0, 0, tilt) @ at(0, 0.0370, -0.2560, 0, -62)
        p.lathe("m1_bush", w, [(0.0085, -0.0060), (0.0085, 0.0010), (0.0066, 0.0036), (0.0036, 0.0036)], 12)
        p.lathe("shadow", w, [(0.0037, 0.0035), (0, 0.0035)], 6)
        end = w @ Vector((0, 0.0034, 0))
        for d in (-0.0013, 0.0013):
            p.wire([(x + d, 0.0440, -0.2030), (end.x + d, end.y + 0.0004, end.z + 0.0004)], 0.0010, 0.0)
    band = at(0, 0, -0.2220, 0, -90)
    p.lathe("m1_bright", band, [(0.0374, -0.0040), (0.0382, -0.0036), (0.0382, 0.0036), (0.0374, 0.0040)], 24)
    p.box("m1_bright", at(0.0270, 0.0290, -0.2220, 0, 0, -44), (0.0130, 0.0060, 0.0090), 0.0010, "m1_bright")
    p.lathe("m1_bright", at(0.0330, 0.0236, -0.2220, 0, 0, -136), [(0.0030, 0), (0.0030, 0.0040), (0, 0.0040)], 6)
    # What feeds the ram, out from under the cover, held by one clamp.
    p.pipe("m1_bush", [(-0.0400, 0.0100, -0.2020), (-0.0415, 0.0110, -0.2200), (-0.0412, 0.0110, -0.2510)], 0.0026, 0.010, 7)
    p.lathe("m1_bush", at(-0.0412, 0.0110, 0, 0, -90), [(0.0030, 0.2440), (0.0048, 0.2442), (0.0048, 0.2500), (0.0040, 0.2512)], 6)
    p.box("m1_steel", at(-0.0385, 0.0104, -0.2575, 0, 0, -15), (0.0140, 0.0130, 0.0130), 0.0012, "m1_steel")
    p.box("m1_steel", at(-0.0405, 0.0105, -0.2340, 0, 0, 14), (0.0080, 0.0100, 0.0080), 0.0008, "m1_steel")
    # Where the hose for the hand comes out.
    a, b = (0.0400, -0.0290, -0.1880), (0.0570, -0.0410, -0.2170)
    p.lathe("m1_steel", aim(a, b), [(0.0100, -0.0180), (0.0100, 0.0040), (0.0128, 0.0050), (0.0128, 0.0130), (0.0112, 0.0150), (0.0112, 0.0220), (0.0080, 0.0220)], 14)
    lug(p, 0.0660, 0.0200, -0.0520, 0.0380)
    # The cover; and over an old hole in it a plate cut out of something else, with half a word on it.
    folded(p, "m1_limb", FORE)
    p.box("shadow", at(0.0520, 0.0140, -0.1300), (0.0030, 0.0130, 0.0620), 0)
    for k in range(3):
        p.box("lamp", at(0.0528, 0.0140, -0.1300 + (k - 1) * 0.0175), (0.0024, 0.0062, 0.0104), 0.0008, "lamp")
    top = lambda f: 0.0492 + (0.0530 - 0.0492) * (f - 0.07) / 0.05 if f < 0.12 else 0.0530 - (f - 0.12) * 0.0025 / 0.076
    patch = "m1_dark" if left else "m1_oxide"
    cut = [(-0.0290, -0.0190), (0.0270, -0.0215), (0.0270, 0.0230), (-0.0100, 0.0230), (-0.0290, 0.0110)] if left else [(-0.0290, -0.0270), (0.0270, -0.0285), (0.0285, 0.0260), (0.0200, 0.0290), (-0.0275, 0.0280)]
    pierced(p, patch, at(-0.0040, top(0.1550) + 0.0012, -0.1550, -4 if left else 3, -88), cut, [], 0.0030, 0.0004, patch)
    for x, f in ((-0.0270, 0.1430), (0.0180, 0.1400), (0.0190, 0.1720)) if left else ((-0.0270, 0.1330), (0.0180, 0.1320), (-0.0250, 0.1770), (0.0190, 0.1770)):
        hexed(p, at(x, top(f) + 0.0026, -f), 0.0026 if left else 0.0030, 0.0028, "m1_steel" if x < 0 else "m1_bright")
    for x, f in ((-0.0240, 0.0780), (0.0240, 0.1980)) if left else ((-0.0240, 0.0780), (0.0240, 0.0780), (0.0240, 0.1980)):
        socket(p, at(x, top(f) - 0.0004, -f), 0.0028, 0.0022)
    if left:  # one was lost, and what was to hand went in
        hexed(p, at(-0.0240, top(0.1980) - 0.0004, -0.1980, 0, 4), 0.0030, 0.0034, "m1_bush", 11)
    x, f = (0.0240, 0.0780) if left else (-0.0240, 0.1980)
    p.lathe("shadow", at(x, top(f), -f), [(0.0026, 0.0002), (0, 0.0002)], 10)  # and one that is not there
    if left:
        p.over()
    k = -1 if left else 1
    if "fore_front" in fit.MARKS:
        over_it(p, at(0, 0.0560, -0.1965, 0, -90), "fore_front", 0.0160, (20, 4), 0.0003, 0.040)
        over_it(p, at(0, 0.0560, -0.1040, 0, -90), "arm_no", 0.0170, (3, 3), 0.0003, 0.030)
        over_it(p, at(k * -0.0040, 0.0600, -0.1550, 3 * k, -90), "half_other" if left else "half_word", 0.0360 if left else 0.0480, (4, 4), 0.0003, 0.030)
        if not left:
            over_it(p, at(-0.0560, 0.0120, -0.1650, -90, 0), "fore_rub", 0.0360, (8, 4), 0.0003, 0.050)
    return p


def upper(name):
    """Shoulder to elbow: one beam, milled out where it can spare it, and its cables tied down along the top."""
    p, left = Own(name), name.endswith("L")
    joint(p, 0.0460, 0.0260)
    for s in (-1, 1):  # two flanks
        cheek(p, "m1_steel", [(-0.0180, -0.0220, 0.0220, s * 0.0160, s * 0.0220), (-0.0500, -0.0270, 0.0270, s * 0.0160, s * 0.0220), (-0.2000, -0.0230, 0.0230, s * 0.0160, s * 0.0220), (-0.2120, -0.0230, 0.0230, s * 0.0280, s * 0.0330), (-0.2380, -0.0240, 0.0240, s * 0.0280, s * 0.0330)] + [(z, a, b, s * 0.0280, s * 0.0330) for z, a, b, _, _ in lobe(-0.270, 0.0300, 0, 0, (40, 15, -10, -35, -60))], 0.0014)
        w = at(s * 0.0330, 0, -0.2700, 0, 0, -90 * s)
        p.lathe("m1_cast", w, [(0.0240, 0), (0.0240, 0.0050), (0.0130, 0.0050)], 18)
        bolts(p, w @ at(0, 0.0050, 0), 0.0190, 8, 0.0021, 0.4)
        p.lathe("m1_rod", w, [(0.0125, 0.0040), (0.0115, 0.0085), (0, 0.0085)], 12)
    for z, y in ((-0.0700, 0), (-0.1300, 0), (-0.1900, 0)):
        p.box("m1_steel", at(0, y, z), (0.0330, 0.0360, 0.0060), 0.0006, "m1_steel")
    # The motor of the elbow lies in it.
    p.lathe("m1_dark", at(0, 0, -0.1000, 0, -90), [(0, -0.0240), (0.0145, -0.0240), (0.0150, -0.0230), (0.0150, 0.0560), (0.0130, 0.0580), (0, 0.0580)], 14)
    # Its cover: on the outside only.
    line = [(-0.0560, 0.0215, 0.0320), (-0.0580, 0.0220, 0.0330), (-0.1960, 0.0220, 0.0290), (-0.1980, 0.0215, 0.0280)]
    skin(p, "m1_dark", [[Vector((x, y, z)) for x, y in ((0.0245, -h), (0.0245, h - 0.0080), (0.0200, h - 0.0010), (0.0160, h), (-0.0120, h), (-0.0120, h - 0.0022), (0.0150, h - 0.0022), (0.0185, h - 0.0036), (0.0223, h - 0.0088), (0.0223, -h))] for z, _, h in line])
    for z in (-0.0700, -0.1850):
        socket(p, at(0.0245, -0.0100, z, 0, 0, -90), 0.0028, 0.0022)
        socket(p, at(0.0060, 0.0322 if z > -0.1 else 0.0290, z), 0.0028, 0.0022)
    for k in range(3):  # what goes on to the forearm
        p.pipe("m1_rubber_sheath" if k else "m1_lead", [(-0.0240 - k * 0.0002, 0.0050 - k * 0.0060, -0.0350), (-0.0255, 0.0050 - k * 0.0060, -0.0600), (-0.0255, 0.0050 - k * 0.0060, -0.2000), (-0.0360, 0.0080 - k * 0.0060, -0.2250), (-0.0400, 0.0120 - k * 0.0050, -0.2450)], 0.0024, 0.0, 5)
    for z in (-0.0800, -0.1700):
        p.box("m1_bright", at(-0.0260, -0.0010, z), (0.0072, 0.0240, 0.0070), 0.0010, "m1_bright")
        socket(p, at(-0.0296, 0.0085, z, 0, 0, 90), 0.0017, 0.0014)
    lug(p, 0.0660, 0.0200, -0.0800, 0.0200)
    if left:
        p.over()
    return p


def eye(p, r, half):
    w = at(*ALONG)
    p.lathe("m1_steel", w, [(r * 0.70, -half), (r * 0.94, -half), (r, -half * 0.85), (r, half * 0.85), (r * 0.94, half), (r * 0.70, half)], 16)
    for s in (-1, 1):
        p.lathe("m1_bush", at(0, 0, 0, 0, 0, -90 * s), [(r * 0.72, half * 1.03), (r * 0.48, half * 1.03)], 12)


def cylinder():
    p = Own("M1_Cyl")
    eye(p, 0.0120, 0.0110)
    p.lathe("m1_dark", at(*AHEAD), [(0.0080, 0.0090), (0.0150, 0.0130), (0.0155, 0.0150), (0.0155, 0.0860)], 16)
    p.lathe("m1_steel", at(*AHEAD), [(0.0172, 0.0840), (0.0178, 0.0850), (0.0178, 0.0990), (0.0166, 0.1005), (0.0086, 0.1005)], 6)
    p.lathe("m1_bush", at(*AHEAD), [(0.0105, 0.1000), (0.0100, 0.1030), (0.0080, 0.1030)], 12)
    for z in (-0.0220, -0.0780):  # a pipe in at either end
        p.lathe("m1_steel", at(0, 0.0140, z), [(0.0046, 0), (0.0046, 0.0060), (0.0034, 0.0075), (0, 0.0075)], 6)
    p.pipe("m1_bush", [(0, 0.0190, -0.0220), (0.0010, 0.0215, -0.0300), (0.0010, 0.0215, -0.0700), (0, 0.0190, -0.0780)], 0.0020, 0.005, 6)
    return p


def rod():
    p = Own("M1_Rod")
    eye(p, 0.0130, 0.0100)
    p.lathe("m1_steel", at(*AHEAD), [(0.0092, 0.0110), (0.0092, 0.0190), (0.0078, 0.0196)], 6)
    p.lathe("m1_rod", at(*AHEAD), [(0.0078, 0.0190), (0.0078, 0.1100), (0, 0.1100)], 14)
    return p


REACH = 0.30


def ram(k):
    """One stage of the ram that is the forearm's other half: bright where it slides, a wiper on its mouth, and a key so that it cannot turn."""
    r, p = (0.0325, 0.0280, 0.0235)[k], Own(f"M1_Ram{k + 1}")
    w = at(*AHEAD)
    p.lathe("m1_rod", w, [(r, 0), (r, REACH - 0.0170)], 24)
    p.lathe("m1_steel", w, [(r, REACH - 0.0180), (r + 0.0022, REACH - 0.0172), (r + 0.0022, REACH - 0.0020), (r + 0.0010, REACH), (r - 0.0030, REACH)], 24)
    p.lathe("m1_rubber", w, [(r - 0.0010, REACH - 0.0004), (r - 0.0016, REACH + 0.0018), (r - 0.0036, REACH + 0.0018)], 20)
    p.box("shadow", at(0, r - 0.0002, -0.1420), (0.0032, 0.0008, 0.2780), 0)
    return p


def collar(name):
    """Rides on the end of the ram: the wrist turns in it, the cutter hangs on it, and the hose ends in it."""
    p, left = Own(name), name.endswith("L")
    p.lathe("m1_cast", at(*AHEAD), [(0.0240, -0.0260), (0.0300, -0.0260), (0.0345, -0.0220), (0.0345, -0.0130), (0.0385, -0.0110), (0.0385, 0.0040), (0.0370, 0.0058), (0.0300, 0.0058)], 22)
    bolts(p, at(0, 0, -0.0056, 0, -90), 0.0345, 8, 0.0019, 0.15)
    p.lathe("shadow", at(*AHEAD), [(0.0300, 0.0056), (0.0300, 0.0100)], 20)
    for s in (-1, 1):  # the cutter's two ears
        cheek(p, "m1_steel", [(0.0200, 0.0300, 0.0400, s * 0.0206, s * 0.0242), (0.0130, 0.0290, 0.0660, s * 0.0206, s * 0.0242)] + [(z, 0.0290, y, s * 0.0206, s * 0.0242) for z, y in ((0.0090, 0.0710), (0.0040, 0.0725), (-0.0010, 0.0710), (-0.0050, 0.0660))] + [(-0.0090, 0.0300, 0.0460, s * 0.0206, s * 0.0242)])
        hexed(p, at(s * 0.0242, 0.0635, 0.0040, 0, 0, -90 * s), 0.0036, 0.0034, "m1_bright")
    p.box("m1_steel", at(0, 0.0370, 0.0060), (0.0480, 0.0040, 0.0230), 0.0008, "m1_steel")
    p.lathe("m1_steel", aim((0.0270, -0.0200, 0.0080), (0.0490, -0.0370, 0.0380)), [(0.0095, -0.0180), (0.0095, 0.0030), (0.0122, 0.0040), (0.0122, 0.0110), (0.0108, 0.0130), (0.0108, 0.0190), (0.0080, 0.0190)], 14)
    if left:
        p.over()
    return p


def cutter():
    """A torch such as any yard has, that somebody took the handle off and clamped to a hinge."""
    p = Own("M1_Cutter")
    p.lathe("m1_steel", at(*ALONG), [(0.0060, -0.0190), (0.0105, -0.0190), (0.0115, -0.0175), (0.0115, 0.0175), (0.0105, 0.0190), (0.0060, 0.0190)], 16)
    w = at(0, -0.0060, 0, 0, -90)
    for f in (0.0180, 0.0520):  # the two halves of a clamp, twice
        loft(p, "m1_steel", at(0, -0.0060, -f, 0, -90), [(0.0360, 0.0300, 0.006, 0), (0.0380, 0.0320, 0.007, 0.0010), (0.0380, 0.0320, 0.007, 0.0090), (0.0360, 0.0300, 0.006, 0.0100)], n=2)
        for s in (-1, 1):
            socket(p, at(s * 0.0152, 0.0096, -f - 0.0050), 0.0022, 0.0020)
    p.box("m1_steel", at(0, 0.0060, -0.0180), (0.0200, 0.0080, 0.0260), 0.0010, "m1_steel")
    p.lathe("m1_oxide", w, [(0, 0.0080), (0.0100, 0.0090), (0.0128, 0.0120), (0.0128, 0.0660), (0.0112, 0.0680)], 18)
    for k in range(4):
        p.lathe("m1_cast", w, [(0.0112, 0.0680 + k * 0.0048), (0.0152, 0.0684 + k * 0.0048), (0.0152, 0.0704 + k * 0.0048), (0.0112, 0.0708 + k * 0.0048)], 16)
    p.lathe("m1_line", w, [(0.0112, 0.0868), (0.0124, 0.0880), (0.0116, 0.1040), (0.0088, 0.1120), (0.0074, 0.1120)], 16)  # its cup, of white clay
    p.lathe("m1_bush", w, [(0.0070, 0.1080), (0.0062, 0.1230), (0.0044, 0.1300), (0.0020, 0.1300)], 12)
    p.lathe("shadow", w, [(0.0022, 0.1302), (0, 0.1302)], 8)
    p.pipe("m1_rubber_sheath", [(0.0060, -0.0060, -0.0100), (0.0080, -0.0100, 0.0020), (0.0120, -0.0170, 0.0060), (0.0150, -0.0220, -0.0060), (0.0140, -0.0200, -0.0200)], 0.0030, 0.007, 7)
    return p


# --- the droid that they are on ---------------------------------------------------------------------------

def hood(p, mat, line, low, slope, t=0.0030, narrow=0.0):
    """A cover folded from sheet: flanks upright, shoulders sloped by `slope` (in, down), flat on top. (z, half its width, how high) at each place along
    it. `narrow`: how far its lower edges are drawn in."""
    (dx, dy), e = slope, 0.0016
    def ring(z, half, top):
        def side(k, d):
            h, u = half - d, top - d
            c, s = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
            return [(k * (h - narrow), low), (k * h, low + narrow * 1.5 + 0.004), (k * h, u - dy - e), (k * (h - e * c), u - dy + e * s), (k * (h - dx + e * c), u - e * s), (k * (h - dx - e), u)]
        return [Vector((x, y, z)) for x, y in side(1, 0) + side(-1, 0)[::-1] + side(-1, t) + side(1, t)[::-1]]
    skin(p, mat, [ring(*q) for q in line])


def bore(p, w, r, deep, mat="m1_dark", back=None, sides=20, wide=None):
    """A hole one looks into: its wall, seen from inside, and what is at the bottom. Its mouth is at w's origin and faces w's +y."""
    p.lathe(mat, w, [(wide or r, 0), (r, -deep)], sides)
    p.lathe(back or "shadow", w, [(r, -deep), (0, -deep)], sides)


def clip(p, w, r, mat="m1_bright"):
    """What holds a hose of r to a plate, w's +y out of the plate, the hose along w's z."""
    p.box(mat, w @ at(0, r, 0), (r * 2.7, r * 2.3, 0.0090), 0.0014, mat)
    for s in (-1, 1):
        p.box(mat, w @ at(s * r * 1.9, 0.0010, 0), (r * 1.5, 0.0020, 0.0090), 0, mat)
        p.lathe("m1_steel", w @ at(s * r * 2.1, 0.0020, 0), [(0.0026, 0), (0.0026, 0.0022), (0, 0.0022)], 6)


HIPS = [(s, z) for s in (-1, 1) for z in (-0.40, 0.40)]
HIPS_AS_BUILT = [(s, z) for z in (-0.40, 0.40) for s in (-1, 1)]  # as DroidModel counts them


def body():
    """A bench with legs: two rails, four bulkheads, a battery slung under them, and three covers of sheet laid over."""
    p = Own("M1_Body")
    random.seed(21)
    for s in (-1, 1):
        for y, x in ((0.0880, 0.1480), (-0.0760, 0.1250)):
            p.box("m1_steel", at(s * x, y, 0), (0.0260, 0.0340, 0.9100), 0.0030, "m1_steel")
    for z in (-0.4300, -0.1720, 0.1720, 0.4300):
        half = 0.1660
        pierced(p, "m1_steel", at(0, 0, z), [(-half, -0.0900), (half, -0.0900), (half + 0.0300, -0.0600), (half + 0.0300, 0.0700), (half - 0.0300, 0.1240), (-half + 0.0300, 0.1240), (-half - 0.0300, 0.0700), (-half - 0.0300, -0.0600)],
                [[(x + a, b + 0.0100) for a, b in rounded(0.1000, 0.1100, 0.0200, 2)] for x in (-0.0740, 0.0740)], 0.0070, 0.0010, "m1_steel")
    # The battery, in a tray under all that: a rib every so often, two straps, a plug.
    loft(p, "m1_case", at(0, -0.1240, 0.0200), [(0.2100, 0.0860, 0.012, -0.2500), (0.2200, 0.0960, 0.014, -0.2440), (0.2200, 0.0960, 0.014, 0.2440), (0.2100, 0.0860, 0.012, 0.2500)], n=2)
    for z in (-0.1500, 0.1900):
        loft(p, "m1_bright", at(0, -0.1240, z), [(0.2270, 0.1030, 0.016, -0.0120), (0.2270, 0.1030, 0.016, 0.0120)], ends=False, n=2)
        for s in (-1, 1):
            p.box("m1_steel", at(s * 0.1180, -0.0880, z), (0.0100, 0.0260, 0.0300), 0.0020, "m1_steel")
            hexed(p, at(s * 0.1230, -0.0880, z, 0, 0, -90 * s), 0.0060, 0.0050, "m1_bright")
    for k in range(6):
        p.box("m1_case", at(0, -0.1240, -0.0980 + k * 0.0470), (0.2260, 0.1020, 0.0090), 0.0020, "m1_case")
    p.lathe("m1_steel", at(0.0600, -0.1240, -0.2300, 0, -90), [(0.0180, 0), (0.0180, 0.0140), (0.0150, 0.0170), (0.0150, 0.0300), (0, 0.0300)], 14)
    p.pipe("m1_rubber_sheath", [(0.0600, -0.1240, -0.2560), (0.0600, -0.1240, -0.2900), (0.0700, -0.0600, -0.3300), (0.0700, 0.0200, -0.4100)], 0.0090, 0.030, 8)
    # What the hips hang on: a fork at each corner, its pin fore and aft.
    for s, z in HIPS:
        for e in (-1, 1):
            w = at(s * 0.1700, -0.0300, z + e * 0.0520, 0, 90 * e)
            p.lathe("m1_cast", w, [(0.0260, -0.0080), (0.0420, -0.0080), (0.0420, 0.0060), (0.0400, 0.0080), (0.0190, 0.0080)], 16)
            bolts(p, w @ at(0, 0.0080, 0), 0.0320, 6, 0.0034, 0.2 * e)
            p.lathe("m1_rod", w, [(0.0180, 0.0060), (0.0180, 0.0120), (0.0160, 0.0140), (0, 0.0140)], 12)
            loft(p, "m1_cast", at(s * 0.1300, -0.0300, z + e * 0.0520, 0, 0), [(0.0760, 0.0780, 0.010, -0.0070), (0.0760, 0.0780, 0.010, 0.0070)], n=1)
    # The covers. The one behind came off another machine: it is another colour, and does not quite meet the others.
    slope = (0.0620, 0.0440)
    hood(p, "m1_pale", [(-0.4930, 0.1700, 0.1140), (-0.4900, 0.1760, 0.1180), (-0.4300, 0.2140, 0.1480), (-0.1800, 0.2225, 0.1530), (-0.1780, 0.2215, 0.1520)], 0.0300, slope)
    hood(p, "m1_pale", [(-0.1640, 0.2215, 0.1520), (-0.1620, 0.2225, 0.1530), (0.1620, 0.2225, 0.1530), (0.1640, 0.2215, 0.1520)], -0.0560, slope, narrow=0.0200)
    hood(p, "m1_dark", [(0.1780, 0.2215, 0.1500), (0.1800, 0.2225, 0.1510), (0.4300, 0.2140, 0.1450), (0.4900, 0.1800, 0.1180), (0.4930, 0.1740, 0.1140)], 0.0300, slope)
    for z, half in ((-0.4500, 0.2040), (-0.2000, 0.2220), (-0.1400, 0.2225), (0.1400, 0.2225), (0.2000, 0.2220), (0.4400, 0.2100)):
        for s in (-1, 1):
            if (s, z) != (1, 0.1400):  # that one has been gone for a long time
                hexed(p, at(s * half, 0.0480 if abs(z) > 0.15 else -0.0220, z, 0, 0, -90 * s), 0.0050, 0.0044, "m1_bright" if (s, z) != (-1, -0.2000) else "m1_steel")
    p.lathe("shadow", at(0.2226, -0.0220, 0.1400, 0, 0, -90), [(0.0040, 0.0002), (0, 0.0002)], 10)
    # On the right a plate over a hole; on the left the door to its works, with a latch that a glove can turn.
    pierced(p, "m1_oxide", at(0.2243, 0.0280, -0.0300, 90, 0, 2), [(-0.0950, -0.0560), (0.0700, -0.0560), (0.0850, -0.0400), (0.0850, 0.0520), (-0.0950, 0.0560)], [], 0.0030, 0.0006, "m1_oxide")
    for z, y in ((0.0560, -0.0180), (-0.1050, -0.0200), (0.0530, 0.0730), (-0.1060, 0.0700), (-0.0250, 0.0740)):
        hexed(p, at(0.2256, y, z, 0, 0, -90), 0.0046, 0.0042, "m1_steel" if y > 0 else "m1_bright")
    pierced(p, "m1_pale", at(-0.2246, 0.0000, -0.0300, 90), rounded(0.1500, 0.0920, 0.0120, 3), [], 0.0040, 0.0010, "m1_pale")
    p.box("shadow", at(-0.2228, 0.0000, -0.0300), (0.0010, 0.0990, 0.1570), 0)
    for z in (-0.0850, 0.0250):
        p.lathe("m1_steel", at(-0.2270, 0.0470, z, 0, 0, 90) @ at(0, 0, 0, 0, 90), [(0, -0.0110), (0.0042, -0.0110), (0.0042, 0.0110), (0, 0.0110)], 8)
    p.lathe("m1_bright", at(-0.2266, -0.0220, -0.0300, 0, 0, 90), [(0.0140, 0), (0.0140, 0.0020), (0.0120, 0.0034), (0, 0.0034)], 16)
    p.box("m1_bright", at(-0.2320, -0.0220, -0.0300, 0, 24), (0.0060, 0.0060, 0.0250), 0.0014, "m1_bright")
    # The tray it was made to carry on: folded steel, five strips of rubber, and a rail either side of pipe that hands have polished.
    p.box("m1_steel", at(0, 0.1600, 0.1000), (0.3080, 0.0050, 0.5300), 0.0012, "m1_steel")
    for s in (-1, 1):
        p.box("m1_steel", at(s * 0.1540, 0.1660, 0.1000), (0.0030, 0.0160, 0.5300), 0.0010, "m1_steel")
        p.box("m1_steel", at(0, 0.1660, 0.1000 + s * 0.2650), (0.3080, 0.0160, 0.0030), 0.0010, "m1_steel")
        for z in (-0.1100, 0.3100):
            p.box("m1_steel", at(s * 0.1300, 0.1555, z), (0.0300, 0.0070, 0.0300), 0.0010, "m1_steel")
    for k in range(5):
        loft(p, "m1_rubber_tray" if k in (1, 2, 3) else "m1_rubber", at((k - 2) * 0.0560, 0.1625, 0.1000, 0, -90), [(0.0300, 0.4900, 0.004, 0), (0.0300, 0.4900, 0.004, 0.0060), (0.0260, 0.4860, 0.003, 0.0080)], n=1)
    for s in (-1, 1):
        p.pipe("m1_edge", [(s * 0.1680, 0.1560, -0.1300), (s * 0.1680, 0.2320, -0.1300), (s * 0.1680, 0.2320, 0.3300), (s * 0.1680, 0.1560, 0.3300)], 0.0100, 0.0400, 10)
        for z in (-0.1300, 0.3300):
            p.lathe("m1_steel", at(s * 0.1680, 0.1500, z), [(0.0220, -0.0040), (0.0220, 0.0060), (0.0150, 0.0100), (0.0100, 0.0100)], 14)
    # A strap somebody wound round the right rail, for next time, and its buckle.
    for k in range(5):
        p.lathe("m1_canvas", at(0.1680, 0.2320, 0.1450 + k * 0.0125, 0, 90, 0) @ at(0, 0, 0, 0, 4), [(0.0100, -0.0070), (0.0136 + 0.0010 * (k % 2), -0.0062), (0.0136 + 0.0010 * (k % 2), 0.0062), (0.0100, 0.0070)], 12)
    p.box("m1_canvas", at(0.1830, 0.2060, 0.1960, 0, 4), (0.0024, 0.0560, 0.0250), 0, "m1_canvas")
    p.box("m1_bright", at(0.1836, 0.1760, 0.1940, 0, 4), (0.0060, 0.0200, 0.0310), 0.0014, "m1_bright")
    for k in range(3):  # it is on: three lamps by the tray's front edge, set down in a block
        p.box("lamp", at((k - 1) * 0.0300, 0.1600, -0.2050), (0.0160, 0.0060, 0.0100), 0.0008, "lamp")
    p.box("m1_dark", at(0, 0.1555, -0.2050), (0.1000, 0.0080, 0.0220), 0.0020, "m1_dark")
    # In front: the ring the neck turns on, the tube the arms hang from, a closed plate between.
    p.lathe("m1_cast", at(0, 0.1480, -0.4200), [(0.0680, -0.0060), (0.0680, 0.0080), (0.0650, 0.0110), (0.0440, 0.0110), (0.0440, 0.0040)], 24)
    bolts(p, at(0, 0.1590, -0.4200), 0.0570, 10, 0.0034, 0.1, (7,))
    w = at(*(0, 0.0300, -0.5200), 0, 0, 90)
    p.lathe("m1_steel", w, [(0.0310, -0.1060), (0.0310, 0.1060)], 18)
    for s in (-1, 1):
        q = at(s * 0.1060, 0.0300, -0.5200, 0, 0, -90 * s)
        p.lathe("m1_cast", q, [(0.0310, -0.0160), (0.0420, -0.0140), (0.0420, 0.0060), (0.0200, 0.0060)], 20)
        bolts(p, q @ at(0, 0.0060, 0), 0.0340, 8, 0.0028, 0.3)
        loft(p, "m1_cast", at(s * 0.0600, 0.0250, -0.4750), [(0.0260, 0.0760, 0.006, -0.0420), (0.0300, 0.1100, 0.006, 0.0420)], n=1)
    pierced(p, "m1_dark", at(0, 0.0250, -0.4500), [(-0.1600, -0.0800), (0.1600, -0.0800), (0.1600, 0.0500), (0.1300, 0.0800), (-0.1300, 0.0800), (-0.1600, 0.0500)], [], 0.0040, 0.0008, "m1_dark")
    for s in (-1, 1):  # the arms' cables, out of the plate and over the tube
        p.lathe("m1_steel", at(s * 0.0950, 0.0560, -0.4520, 0, -90), [(0.0130, 0), (0.0130, 0.0100), (0.0105, 0.0130), (0.0105, 0.0200), (0, 0.0200)], 6)
        p.pipe("m1_rubber_sheath", [(s * 0.0950, 0.0560, -0.4660), (s * 0.0950, 0.0640, -0.5000), (s * 0.1020, 0.0720, -0.5250), (s * 0.0900, 0.0640, -0.5860), (s * 0.0800, 0.0300, -0.5940), (s * 0.0800, 0.0300, -0.5600)], 0.0070, 0.014, 7)
        p.lathe("m1_steel", at(s * 0.0800, 0.0300, -0.5470, 0, -90), [(0.0130, 0), (0.0130, 0.0120), (0.0100, 0.0140), (0.0100, 0.0220), (0.0070, 0.0230)], 6)
    # Behind: a grille over the fan, the plug it feeds by with its cap on a chain, a handle to lift by.
    pierced(p, "m1_dark", at(0, 0.0200, 0.4500), [(-0.1600, -0.0850), (0.1600, -0.0850), (0.1600, 0.0500), (0.1300, 0.0900), (-0.1300, 0.0900), (-0.1600, 0.0500)], [[(x + 0.0110, y) for x, y in rounded(0.1500, 0.1000, 0.0140, 2)]], 0.0040, 0.0008, "m1_dark")
    p.box("shadow", at(0.0110, 0.0200, 0.4420), (0.1540, 0.1040, 0.0020), 0)
    for k in range(6):
        p.box("m1_steel", at(0.0110, 0.0610 - k * 0.0165, 0.4520, 0, 34), (0.1540, 0.0140, 0.0020), 0, "m1_steel")
    p.lathe("m1_steel", at(-0.0980, 0.0100, 0.4520, 0, 90), [(0.0290, 0), (0.0290, 0.0060), (0.0220, 0.0080), (0.0220, 0.0220), (0.0190, 0.0230)], 16)
    bore(p, at(-0.0980, 0.0100, 0.4750, 0, 90), 0.0190, 0.0180, "m1_bush", sides=14)
    p.pipe("m1_wire", [(-0.0740, 0.0000, 0.4560), (-0.0600, -0.0350, 0.4640), (-0.0680, -0.0620, 0.4660)], 0.0016, 0.012, 5)
    p.lathe("m1_rubber", at(-0.0690, -0.0800, 0.4640, 0, 70), [(0, -0.0060), (0.0210, -0.0060), (0.0230, 0), (0.0230, 0.0070), (0.0200, 0.0090), (0, 0.0090)], 14)
    p.pipe("m1_edge", [(-0.0650, 0.1050, 0.4500), (-0.0650, 0.1240, 0.5000), (0.0650, 0.1240, 0.5000), (0.0650, 0.1050, 0.4500)], 0.0080, 0.0140, 8)
    for s in (-1, 1):
        p.box("m1_steel", at(s * 0.0650, 0.1030, 0.4560), (0.0300, 0.0240, 0.0080), 0.0016, "m1_steel")
    # One hose to each leg, along the lower rail as far as its hip.
    for s, z in HIPS:
        e = 1 if z < 0 else -1
        p.pipe("m1_rubber_sheath", [(s * 0.1100, -0.0900, z + e * 0.2100), (s * 0.1480, -0.0900, z + e * 0.1800), (s * 0.1500, -0.0920, z + e * 0.0850), (s * 0.1850, -0.0880, z + e * 0.0400), (s * 0.2060, -0.0700, z + e * 0.0100)], 0.0070, 0.022, 7)
        clip(p, at(s * 0.1500, -0.0850, z + e * 0.1300, 0, 180), 0.0070)
    if "load" in fit.MARKS:
        over_it(p, at(0, 0.1900, -0.2480, 180, -90), "load_big", 0.0440, (4, 2), 0.0005, 0.07)
        over_it(p, at(-0.2400, 0.0800, -0.2700, -90), "lift", 0.0460, (3, 3), 0.0005, 0.05)
        over_it(p, at(0.2400, 0.0800, -0.2700, 90), "lift_b", 0.0460, (3, 3), 0.0005, 0.05)
        over_it(p, at(0.2400, 0.0290, -0.0300, 90, 0, 2), "half_long", 0.0620, (4, 3), 0.0005, 0.05)
        over_it(p, at(-0.2400, -0.0300, 0.0900, -90), "fore_rub", 0.0400, (6, 4), 0.0005, 0.05)
        for x, y, z, w_, turn, name in ((1, 0.0380, -0.2950, 0, 0, "row_a"), (-1, 0.0380, -0.3000, 0, 0, "row_b"), (1, 0.0360, 0.3000, 0, 0, "row_b"), (-1, 0.0360, 0.3000, 0, 0, "row_a"), (-1, 0.0040, 0.1530, 0, 90, "row_b"), (1, 0.0060, -0.1530, 0, 90, "row_a")):
            over_it(p, at(x * 0.2400, y, z, 90 * x, 0, turn), name, 0.0100 if turn == 0 else 0.0074, (2, 1), 0.0004, 0.05)  # what holds the covers down
        for x, y, turn in ((0.0110, 0.0800, 0), (0.0110, -0.0550, 0)):
            over_it(p, at(x, y, 0.4700, 0, 0, turn), "row_a" if y > 0 else "row_b", 0.0072, (2, 1), 0.0004, 0.03)
        # Where loads went over the edge of the tray; and where doorways took the corners.
        for x, y, z, turn, high in ((0.24, 0.0400, -0.4000, 0, 0.0170), (-0.24, 0.0390, -0.3500, 180, 0.0140), (0.24, 0.0000, 0.1530, 90, 0.0150), (-0.24, 0.0300, -0.1540, -90, 0.0170), (-0.24, 0.0400, 0.3800, 180, 0.0170), (0.24, -0.0260, -0.1000, 0, 0.0130)):
            over_it(p, at(x, y, z, 90 if x > 0 else -90, 0, turn), "fore_front", high, (12, 2), 0.0005, 0.05)
        over_it(p, at(0.0400, 0.1900, -0.4840, 180, -90), "fore_front", 0.0170, (12, 2), 0.0005, 0.08)
        over_it(p, at(-0.0700, 0.1900, -0.1870, 0, -90), "fore_front", 0.0150, (12, 2), 0.0005, 0.06)
        over_it(p, at(-0.0980, 0.0540, 0.4700, 0, 0), "feed", 0.0200, (2, 2), 0.0005, 0.06)
    return p


def head():
    """A cast box hung in a fork. It has three kinds of sight, so it has three holes, and no two are alike."""
    p = Own("M1_Head")
    random.seed(8)
    # The neck: what turns, a gap, a lip, and the cable wound round it so that it may.
    p.lathe("m1_steel", at(), [(0.0400, -0.0180), (0.0430, -0.0160), (0.0430, 0.0060), (0.0400, 0.0080), (0.0300, 0.0080)], 22)
    p.lathe("m1_cast", at(), [(0.0290, 0.0060), (0.0290, 0.0560), (0.0360, 0.0600), (0.0360, 0.0700), (0, 0.0700)], 20)
    line = [Vector(((0.0350 + 0.0006 * k / 14) * math.cos(k * math.tau / 14), 0.0140 + k * 0.0090 / 14, (0.0350 + 0.0006 * k / 14) * math.sin(k * math.tau / 14))) for k in range(14 * 4 + 1)]
    p.pipe("m1_rubber_sheath", line, 0.0042, 0.0, 6)
    p.pipe("m1_rubber_sheath", [line[-1], line[-1] + Vector((0.0060, 0.0060, 0.0180)), (0.0420, 0.0800, 0.0480), (0.0440, 0.1350, 0.0800), (0.0440, 0.1790, 0.0800), (0.0440, 0.1640, 0.0535)], 0.0042, 0.012, 6)
    p.box("window", at(0, -0.0050, -0.0436), (0.0300, 0.0060, 0.0014), 0, "window")  # it is awake
    p.box("m1_dark", at(0, -0.0050, -0.0424), (0.0360, 0.0110, 0.0020), 0.0004, "m1_dark")
    # The fork, and what it nods on.
    H = Vector((0, 0.1720, -0.0650))
    loft(p, "m1_cast", at(0, 0.0780, -0.0250, 0, 0), [(0.2300, 0.0160, 0.004, -0.0420), (0.2640, 0.0180, 0.004, -0.0300), (0.2640, 0.0180, 0.004, 0.0260), (0.2300, 0.0160, 0.004, 0.0340)], n=1)
    for s in (-1, 1):
        pierced(p, "m1_cast", at(s * 0.1290, 0, 0, 90), [(-z, y) for z, y in ((-0.0550, 0.0700), (0.0040, 0.0700), (-0.0060, 0.1250), (-0.0380, 0.1850), (-0.0520, 0.1980), (-0.0780, 0.1980), (-0.0920, 0.1850), (-0.0920, 0.1600))], [], 0.0070, 0.0012, "m1_cast")
        w = at(s * 0.1320, H.y, H.z, 0, 0, -90 * s)
        p.lathe("m1_steel", w, [(0.0220, 0), (0.0220, 0.0050), (0.0200, 0.0065), (0.0120, 0.0065)], 18)
        bolts(p, w @ at(0, 0.0065, 0), 0.0160, 6, 0.0022, 0.2)
        p.lathe("m1_rod", w, [(0.0115, 0.0050), (0.0105, 0.0100), (0, 0.0100)], 12)
        p.lathe("m1_rubber", at(s * 0.1200, H.y, H.z, 0, 0, -90 * s), [(0.0240, 0), (0.0250, 0.0030), (0.0230, 0.0056)], 16)
    # The box: four walls you see the thickness of, corners cut flat, its face set back in them.
    def ring(z, half, high, c):
        return [Vector((x, H.y + y, z)) for x, y in ((half, high - c), (half - c, high), (-half + c, high), (-half, high - c), (-half, -high + c), (-half + c, -high), (half - c, -high), (half, -high + c))]
    skin(p, "m1_dark", [ring(0.0350, 0.1080, 0.0540, 0.0140), ring(0.0290, 0.1180, 0.0640, 0.0170), ring(-0.1640, 0.1200, 0.0650, 0.0180), ring(-0.1650, 0.1192, 0.0642, 0.0178), ring(-0.1650, 0.1160, 0.0610, 0.0165), ring(-0.1300, 0.1160, 0.0610, 0.0165)])  # shut behind the glass and not in front of it
    long_, wide = (-0.0620, H.y + 0.0080), (0.0560, H.y - 0.0120)
    circle = lambda x, y, r, n: [(x + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]
    pierced(p, "m1_cast", at(0, 0, -0.1520, 180), [(-v.x, v.y) for v in ring(0, 0.1150, 0.0600, 0.0165)], [circle(-long_[0], long_[1], 0.0300, 20), [(-wide[0] + a, wide[1] + b) for a, b in rounded(0.0900, 0.0340, 0.0040, 1)], circle(-0.0560, H.y - 0.0440, 0.0070, 10)], 0.0040, 0.0004, "m1_cast")
    # Far sight: a tube with a hood that stands out of the face, and the glass deep in it.
    w = at(long_[0], long_[1], -0.1520, 0, -90)
    p.lathe("m1_steel", w, [(0.0365, 0.0010), (0.0365, 0.0040), (0.0330, 0.0060), (0.0318, 0.0220), (0.0300, 0.0230)], 26)
    p.lathe("m1_dark", w, [(0.0300, 0.0230), (0.0262, 0.0060), (0.0262, 0.0010), (0.0232, 0.0010), (0.0232, -0.0060)], 24)
    p.lathe("m1_eye", w, [(0.0232, -0.0030), (0.0160, 0.0010), (0.0080, 0.0030), (0, 0.0036)], 24)
    bolts(p, w @ at(0, 0.0040, 0), 0.0345, 6, 0.0018, 0.4)
    # Near sight, from other stores: a flat pane in a housing of its own, on a bracket that was made for it by hand.
    for sx, sy, x, y in ((0.1060, 0.0080, 0, 0.0210), (0.1060, 0.0080, 0, -0.0210), (0.0080, 0.0340, 0.0490, 0), (0.0080, 0.0340, -0.0490, 0)):
        p.box("m1_oxide", at(wide[0] + x, wide[1] + y, -0.1570), (sx, sy, 0.0120), 0.0012, "m1_oxide")
        p.box("m1_dark", at(wide[0] + x * 0.96, wide[1] + y * 0.94, -0.1430), (sx, sy, 0.0200), 0, "m1_dark")
    p.box("m1_eye", at(wide[0], wide[1], -0.1390), (0.0940, 0.0380, 0.0020), 0, "m1_eye")
    for s in (-1, 1):
        for t in (-1, 1):
            p.lathe("m1_bright", at(wide[0] + s * 0.0490, wide[1] + t * 0.0210, -0.1630, 0, -90), [(0.0028, 0), (0.0028, 0.0020), (0, 0.0020)], 6)
    p.box("m1_steel", at(0.1020, wide[1] + 0.0440, -0.1560), (0.0120, 0.0440, 0.0020), 0.0004, "m1_steel")
    p.box("m1_steel", at(0.1020, H.y + 0.0660, -0.1450), (0.0120, 0.0024, 0.0240), 0.0004, "m1_steel")
    hexed(p, at(0.1020, H.y + 0.0670, -0.1420), 0.0036, 0.0032)
    # How far off it is: a hole no wider than a finger.
    bore(p, at(0.0560, H.y - 0.0440, -0.1545, 0, -90), 0.0055, 0.0100, "m1_steel", "lens", 10, 0.0070)
    p.lathe("m1_steel", at(0.0560, H.y - 0.0440, -0.1540, 0, -90), [(0.0100, 0), (0.0100, 0.0020), (0.0070, 0.0024)], 14)
    for x, y in ((-0.1040, 0.0420), (-0.0100, 0.0500), (0.1050, -0.0420), (0.0030, -0.0500), (-0.1040, -0.0400), (-0.0560, -0.0510)):  # six, and one is not like the rest
        if x == 0.0030:
            hexed(p, at(x, H.y + y, -0.1540, 0, -90), 0.0042, 0.0040, "m1_bright")
        else:
            socket(p, at(x, H.y + y, -0.1540, 0, -90), 0.0028, 0.0020)
    # A brow of sheet over it, against drips; behind it what keeps it cool, and where the cable goes in.
    skin(p, "m1_dark", [[Vector((x, H.y + y, z)) for x, y in ((-0.1080, 0.0590), (-0.0990, 0.0680), (0.0880, 0.0680), (0.0880, 0.0660), (-0.0982, 0.0660), (-0.1066, 0.0576))] for z in (-0.0900, -0.1840, -0.1860)])
    for x, z in ((-0.0900, -0.1050), (0.0700, -0.1050)):
        socket(p, at(x, H.y + 0.0680, z), 0.0030, 0.0022)
    for k in range(7):
        p.box("m1_cast", at(-0.0520 + k * 0.0110, H.y + 0.0060, 0.0400), (0.0030, 0.0840, 0.0180), 0.0004, "m1_cast")
    p.lathe("m1_steel", at(0.0440, H.y - 0.0180, 0.0360, 0, 60), [(0.0110, -0.0080), (0.0110, 0.0080), (0.0090, 0.0110), (0.0090, 0.0220), (0, 0.0220)], 6)
    # A plate over an old wound, on top.
    pierced(p, "m1_oxide", at(0.0550, H.y + 0.0660, -0.0400, 12, -90), [(-0.0400, -0.0300), (0.0360, -0.0300), (0.0400, 0.0200), (0.0100, 0.0300), (-0.0400, 0.0260)], [], 0.0030, 0.0005, "m1_oxide")
    for x, z in ((0.0230, -0.0220), (0.0840, -0.0360), (0.0300, -0.0640)):
        hexed(p, at(x, H.y + 0.0672, z), 0.0036, 0.0032)
    # The work lamp on its left cheek: a square one with a finned back, its glass deep behind a grid.
    c = Vector((-0.1760, 0.1760, -0.0950))
    skin(p, "m1_cast", [[Vector((c.x + x, c.y + y, c.z + z)) for x, y in rounded(2 * h, 2 * h, 0.0060, 1)] for z, h in ((0.0300, 0.0240), (0.0240, 0.0290), (-0.0260, 0.0320), (-0.0270, 0.0312), (-0.0270, 0.0285), (0.0010, 0.0262))])
    p.box("beam", at(c.x, c.y, c.z), (0.0520, 0.0520, 0.0010), 0, "beam")
    for k in range(4):
        d = (k - 1.5) * 0.0140
        p.box("m1_dark", at(c.x + d, c.y, c.z - 0.0070), (0.0022, 0.0540, 0.0120), 0, "m1_dark")
        p.box("m1_dark", at(c.x, c.y + d, c.z - 0.0070), (0.0540, 0.0022, 0.0120), 0, "m1_dark")
    for k in range(5):
        p.box("m1_cast", at(c.x, c.y + (k - 2) * 0.0110, c.z + 0.0360), (0.0480, 0.0026, 0.0140), 0, "m1_cast")
    p.box("m1_steel", at(-0.1390, 0.1660, -0.0720), (0.0200, 0.0260, 0.0220), 0.0014, "m1_steel")
    p.pipe("m1_rubber_sheath", [(-0.1760, 0.1500, -0.0560), (-0.1740, 0.1280, -0.0420), (-0.1430, 0.1120, -0.0280), (-0.1400, 0.0880, -0.0260)], 0.0036, 0.012, 6)
    p.lathe("m1_steel", at(-0.1400, 0.0780, -0.0260), [(0.0100, 0), (0.0100, 0.0080), (0.0076, 0.0100), (0.0076, 0.0170), (0.0040, 0.0180)], 6)
    p.box("m1_steel", at(-0.1380, 0.0760, -0.0260), (0.0180, 0.0060, 0.0240), 0.0010, "m1_steel")
    if "lip" in fit.MARKS:
        over_it(p, at(-0.0060, H.y + 0.0900, -0.1790, 180, -90), "lip", 0.0140, (10, 2), 0.0004, 0.030)
        for s in (-1, 1):  # the cover of it goes on from behind
            over_it(p, at(s * 0.1300, H.y, 0.0120, 90 * s, 0, 90), "row_a" if s > 0 else "row_b", 0.0040, (2, 1), 0.0004, 0.020)
        over_it(p, at(0, H.y - 0.0500, 0.0440, 0, 0), "row_b", 0.0044, (2, 1), 0.0004, 0.020)
        over_it(p, at(-0.1300, H.y - 0.0100, -0.0040, -90), "maker", 0.0300, (2, 2), 0.0004, 0.020)
    return p


def hip(name):
    """Swings a leg out, and holds the motor that swings it on. Its own nought is 0.05 outside the pin it hangs by."""
    p, left = Own(name), name.endswith("L")
    w = at(-0.0500, 0, 0, 0, 90)
    p.lathe("m1_cast", w, [(0.0200, -0.0420), (0.0360, -0.0420), (0.0360, 0.0420), (0.0200, 0.0420)], 20)
    for e in (-1, 1):
        p.lathe("m1_rubber", at(-0.0500, 0, e * 0.0420, 0, 90 * e), [(0.0330, -0.0010), (0.0320, 0.0024), (0.0260, 0.0024)], 16)
    loft(p, "m1_cast", at(0, 0, 0, 90), [(0.0720, 0.0560, 0.010, -0.0500), (0.0800, 0.0760, 0.014, -0.0180), (0.0800, 0.0760, 0.014, -0.0060)], n=1)
    # A flat flange, its bolts sunk; then the drum of the motor on that.
    pierced(p, "m1_steel", at(0.0000, 0, 0, 90), rounded(0.1040, 0.0960, 0.0240, 1), [], 0.0100, 0.0014, "m1_steel")
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        q = at(0.0052, 0.0415 * math.sin(a), 0.0440 * math.cos(a), 0, 0, -90)
        p.lathe("shadow", q, [(0.0052, 0.0001), (0, 0.0001)], 8)
        p.lathe("m1_bright", q, [(0.0036, 0), (0.0036, 0.0012), (0, 0.0012)], 6)
    w = at(0, 0, 0, 0, 0, -90)
    p.lathe("shadow", w, [(0.0350, 0.0040), (0.0350, 0.0090)], 18)
    p.lathe("m1_alu", w, [(0.0330, 0.0080), (0.0380, 0.0090), (0.0380, 0.0600), (0.0350, 0.0640)], 22)
    for k in range(9):  # cooling ribs on the upper side only: below they would fill with dirt
        a = math.radians(10 + k * 20)
        o, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
        skin(p, "m1_alu", [[o * r + t * h + Vector((x, 0, 0)) for r, x in ((0.0370, 0.0160), (0.0420, 0.0180), (0.0420, 0.0540), (0.0370, 0.0560))] for h in (-0.0012, 0.0012)])
    p.lathe("m1_steel", w, [(0.0350, 0.0630), (0.0430, 0.0640), (0.0430, 0.0720), (0.0410, 0.0740), (0.0300, 0.0740)], 22)
    bolts(p, w @ at(0, 0.0740, 0), 0.0370, 8, 0.0032, 0.1, (3,))
    p.lathe("m1_steel", w, [(0.0300, 0.0735), (0.0300, 0.1180)], 16)
    p.box("m1_steel", at(0.0740, 0.0440, -0.0120), (0.0130, 0.0100, 0.0140), 0.0014, "m1_steel")  # so far and no further
    # Its cable, over the joint in two clamps with enough to spare.
    p.pipe("m1_rubber_sheath", [(-0.0300, 0.0300, -0.0100), (-0.0260, 0.0620, -0.0100), (0.0000, 0.0760, -0.0060), (0.0380, 0.0740, 0.0000), (0.0400, 0.0520, 0.0000)], 0.0060, 0.016, 7)
    p.box("m1_bright", at(0.0000, 0.0640, -0.0070), (0.0100, 0.0330, 0.0170), 0.0014, "m1_bright")
    p.lathe("m1_steel", at(0.0400, 0.0360, 0), [(0.0120, 0), (0.0120, 0.0090), (0.0095, 0.0110), (0.0095, 0.0180), (0.0060, 0.0200)], 6)
    p.lathe("m1_steel", at(-0.0290, 0.0340, -0.0100), [(0.0110, 0), (0.0110, 0.0070), (0.0085, 0.0090), (0.0085, 0.0140), (0.0060, 0.0150)], 6)
    if left:
        p.over()
    return p


def thigh(name):
    """A flat box between two joints, and one guard, where it walks into things."""
    p, left = Own(name), name.endswith("L")
    w = at(0, 0, 0, 0, 0, -90)
    p.lathe("m1_rubber", w, [(0.0300, -0.0370), (0.0330, -0.0360), (0.0320, -0.0320)], 18)
    p.lathe("m1_cast", w, [(0.0320, -0.0330), (0.0350, -0.0300), (0.0350, 0.0260), (0.0320, 0.0300), (0.0180, 0.0300)], 20)
    bolts(p, at(0.0300, 0, 0, 0, 0, -90), 0.0260, 6, 0.0032, 0.2)
    p.lathe("m1_rod", w, [(0.0160, 0.0290), (0.0150, 0.0340), (0, 0.0340)], 14)
    # The box: two flanks, milled out, with the knee's own motor lying between them.
    outline = [(-0.0270, -0.0240), (0.0270, -0.0240), (0.0275, -0.1500), (0.0250, -0.2420), (0.0260, -0.3000), (0.0180, -0.3180), (0, -0.3260), (-0.0180, -0.3180), (-0.0260, -0.3000), (-0.0250, -0.2420), (-0.0275, -0.1500)]
    for s in (-1, 1):
        holes = [[(a, b - 0.0900) for a, b in rounded(0.0300, 0.0560, 0.0080, 2)], [(a, b - 0.1900) for a, b in rounded(0.0280, 0.0700, 0.0080, 2)]] if s > 0 else []
        pierced(p, "m1_steel", at(s * 0.0330, 0, 0, 90), outline, holes, 0.0060, 0.0012, "m1_steel")
        q = at(s * 0.0360, -0.3000, 0, 0, 0, -90 * s)
        p.lathe("m1_cast", q, [(0.0240, 0), (0.0240, 0.0050), (0.0100, 0.0050)], 18)
        bolts(p, q @ at(0, 0.0050, 0), 0.0190, 6, 0.0024, 0.1)
        p.lathe("m1_rod", q, [(0.0105, 0.0040), (0.0095, 0.0080), (0, 0.0080)], 12)
    p.lathe("m1_dark", at(0, 0, 0), [(0, -0.2540), (0.0200, -0.2540), (0.0215, -0.2520), (0.0215, -0.0560), (0.0190, -0.0540), (0, -0.0540)], 14)
    for y in (-0.0560, -0.1400, -0.2560):
        p.box("m1_steel", at(0, y, 0), (0.0620, 0.0070, 0.0460), 0.0008, "m1_steel")
    # The guard, in front.
    skin(p, "m1_limb", [[Vector((x, y, -z + d)) for x, z in ((-0.0400, 0.0180), (-0.0400, 0.0290), (-0.0300, 0.0400), (0.0300, 0.0400), (0.0400, 0.0290), (0.0400, 0.0180), (0.0374, 0.0180), (0.0374, 0.0278), (0.0290, 0.0374), (-0.0290, 0.0374), (-0.0374, 0.0278), (-0.0374, 0.0180))] for y, d in ((-0.0440, 0.0030), (-0.0470, 0), (-0.2300, 0.0010), (-0.2560, 0.0080), (-0.2580, 0.0090))])
    for y in (-0.0650, -0.2250):
        for s in (-1, 1):
            hexed(p, at(s * 0.0220, y, -0.0404, 0, -90), 0.0040, 0.0036, washer=False)
    # One hose, down the back of it.
    p.pipe("m1_rubber_sheath", [(-0.0180, 0.0140, 0.0300), (-0.0180, 0.0140, 0.0620), (-0.0170, -0.0180, 0.0600), (-0.0140, -0.0600, 0.0350), (-0.0140, -0.2100, 0.0330), (-0.0140, -0.2360, 0.0380), (-0.0140, -0.2360, 0.0180)], 0.0060, 0.013, 7)
    p.lathe("m1_bush", at(-0.0180, 0.0140, 0.0270, 0, 90), [(0.0120, 0), (0.0120, 0.0110), (0.0090, 0.0130), (0.0090, 0.0200), (0.0060, 0.0210)], 6)
    p.lathe("m1_bush", at(-0.0140, -0.2360, 0.0140, 0, 90), [(0.0110, 0), (0.0110, 0.0090), (0.0086, 0.0110), (0.0060, 0.0120)], 6)
    for y in (-0.0780, -0.1360, -0.1940):
        p.box("m1_steel", at(-0.0140, y, 0.0320), (0.0190, 0.0100, 0.0180), 0.0014, "m1_steel")
        p.lathe("m1_bright", at(0.0010, y, 0.0270, 0, 90), [(0.0032, 0), (0.0032, 0.0030), (0, 0.0030)], 6)
        p.box("m1_steel", at(0.0010, y, 0.0250), (0.0140, 0.0100, 0.0040), 0, "m1_steel")
    if left:
        p.over()
    return p


def knocks(k):
    """What has happened to each leg's guard and to no other's: left and right in front, left and right behind."""
    p, left = Own(f"M1_Guard{k}"), k % 2 == 0
    under = thigh("M1_ThighL" if left else "M1_Thigh")
    marked = "guard" in fit.MARKS
    if k == 0:  # it walks into things with this one
        for x in (-0.0100, 0.0120):
            p.lathe("m1_bright", at(x, -0.1420, -0.0400, 0, -90), [(0.0036, 0), (0.0030, 0.0012), (0, 0.0016)], 8)
        if marked:
            over_it(p, at(-0.0140, -0.0900, -0.0600, 180, 0, 74), "guard", 0.0480, (6, 5), 0.0005, 0.045, under)
            over_it(p, at(0.0020, -0.2500, -0.0600, 180, 0, 180), "fore_front", 0.0110, (8, 1), 0.0005, 0.045, under)
    elif k == 1:  # split once, and a piece of something red bolted over it
        pierced(p, "m1_oxide", at(-0.0020, -0.1450, -0.0414, 180, 0, 4), [(-0.0270, -0.0340), (0.0230, -0.0340), (0.0280, -0.0280), (0.0280, 0.0330), (-0.0270, 0.0300)], [], 0.0026, 0.0004, "m1_oxide")
        for x, y in ((-0.0200, -0.1220), (0.0190, -0.1200), (0.0170, -0.1700)):
            hexed(p, at(x, y, -0.0426, 0, -90), 0.0040, 0.0034, "m1_bright" if x > 0 else "m1_bush")
        if marked:
            over_it(p, at(0.0100, -0.2360, -0.0600, 180, 0, 12), "guard", 0.0440, (4, 4), 0.0005, 0.045, under, True)
    elif k == 2:  # split too, and only bound
        for y, x in ((-0.1760, 0.0006), (-0.1880, 0.0012), (-0.1990, 0.0004)):
            ring = [(-0.0412, 0.0160), (-0.0412, 0.0294), (-0.0304, 0.0412), (0.0304, 0.0412), (0.0412, 0.0294), (0.0412, 0.0160)]
            skin(p, "m1_canvas", [[Vector((a * (1 + x * 14), y + dy + a * 0.06, -b - x)) for a, b in ring] for dy in (0.0075, 0.0, -0.0075)], ends=False)
        if marked:
            over_it(p, at(0.0060, -0.1000, -0.0600, 180, 0, -30), "guard", 0.0360, (4, 4), 0.0005, 0.045, under, True)
    else:  # something dragged along it, once
        socket(p, at(0.0000, -0.0700, -0.0402, 0, -90), 0.0030, 0.0022)
        if marked:
            over_it(p, at(0.0020, -0.2500, -0.0600, 180, 0, 180), "lip", 0.0100, (8, 1), 0.0005, 0.045, under, True)
            over_it(p, at(0.0260, -0.1000, -0.0600, 160, 0, 90), "fore_front", 0.0110, (6, 1), 0.0005, 0.045, under)
    return p


def shin():
    """A bare tube, a boot of rubber over the ankle, and a foot like a crutch's."""
    p = Own("M1_Shin")
    w = at(*ALONG)
    p.lathe("m1_cast", w, [(0.0100, -0.0280), (0.0290, -0.0280), (0.0300, -0.0260), (0.0300, 0.0260), (0.0290, 0.0280), (0.0100, 0.0280)], 18)
    for s in (-1, 1):
        p.lathe("m1_rubber", at(s * 0.0270, 0, 0, 0, 0, -90 * s), [(0.0270, 0), (0.0255, 0.0032), (0.0200, 0.0032)], 16)
    p.lathe("m1_cast", at(), [(0.0170, -0.0820), (0.0230, -0.0800), (0.0230, -0.0520), (0.0270, -0.0260), (0.0270, 0)], 14)
    for y in (-0.0600, -0.0730):  # the clamp that lets its length be set
        p.box("m1_steel", at(0, y, 0.0220), (0.0260, 0.0080, 0.0160), 0.0012, "m1_steel")
        p.lathe("m1_bright", at(0.0130, y, 0.0250, 0, 0, -90), [(0.0036, 0), (0.0036, 0.0036), (0, 0.0036)], 6)
    p.lathe("m1_tube", at(), [(0.0160, -0.3260), (0.0160, -0.0800)], 16)
    for k in range(3):  # rings cut in it to set that by
        p.lathe("shadow", at(0, -0.0960 - k * 0.0120, 0), [(0.0162, -0.0006), (0.0162, 0.0006)], 14)
    # The boot, a clip at either end of it.
    folds = [(0.0190, -0.3240)]
    for k in range(4):
        y = -0.3180 + k * 0.0160
        folds += [(0.0290 - 0.0012 * k, y), (0.0290 - 0.0012 * k, y + 0.0040), (0.0205, y + 0.0100)]
    p.lathe("m1_sole", at(), folds + [(0.0170, -0.2520)], 14)
    p.lathe("m1_bright", at(), [(0.0176, -0.2600), (0.0186, -0.2596), (0.0186, -0.2540), (0.0176, -0.2536)], 16)
    p.box("m1_bright", at(0.0190, -0.2568, 0.0040), (0.0060, 0.0060, 0.0100), 0.0008, "m1_bright")
    p.lathe("m1_steel", at(), [(0.0440, -0.3560), (0.0440, -0.3500), (0.0400, -0.3460), (0.0230, -0.3300), (0.0190, -0.3240)], 16)
    bolts(p, at(0, -0.3440, 0), 0.0350, 5, 0.0030, 0.6)
    p.lathe("m1_sole", at(), [(0, -0.3960), (0.0360, -0.3958), (0.0450, -0.3920), (0.0480, -0.3840), (0.0470, -0.3640), (0.0440, -0.3550)], 16)
    p.pipe("m1_rubber_sheath", [(-0.0060, -0.0420, 0.0200), (-0.0060, -0.0440, 0.0420), (-0.0060, -0.0700, 0.0420), (-0.0060, -0.1100, 0.0240), (-0.0060, -0.2700, 0.0215)], 0.0050, 0.012, 6)
    p.lathe("m1_steel", at(-0.0060, -0.0420, 0.0220, 0, 90), [(0.0088, 0), (0.0088, 0.0080), (0.0060, 0.0100)], 6)
    for y in (-0.1200, -0.2050):
        p.lathe("m1_bright", at(0, y, 0), [(0.0162, -0.0040), (0.0176, -0.0036), (0.0176, 0.0036), (0.0162, 0.0040)], 14)
        p.box("m1_bright", at(-0.0060, y, 0.0220), (0.0150, 0.0080, 0.0150), 0.0014, "m1_bright")
    return p


def mast():
    """The aerial: a whip in a spring, because it is what hits the door first."""
    p = Own("M1_Head_Mast")
    x, y, z = 0.1040, 0.2350, 0.0050
    p.lathe("m1_steel", at(x, y, z), [(0.0130, 0), (0.0130, 0.0040), (0.0090, 0.0070), (0.0090, 0.0120), (0, 0.0120)], 6)
    line = [Vector((x + 0.0062 * math.cos(k * math.tau / 8), y + 0.0110 + k * 0.0044 / 8, z + 0.0062 * math.sin(k * math.tau / 8))) for k in range(8 * 7 + 1)]
    p.pipe("m1_bright", line, 0.0015, 0.0, 4)
    p.lathe("m1_steel", at(x, y + 0.0400, z), [(0.0076, 0), (0.0076, 0.0050), (0.0040, 0.0120), (0, 0.0120)], 10)
    p.pipe("m1_rod", [(x, y + 0.0480, z), (x + 0.0010, 0.3500, z + 0.0060), (x + 0.0050, 0.4460, z + 0.0220)], 0.0018, 0.05, 5)
    p.lathe("m1_rubber", at(x + 0.0050, 0.4460, z + 0.0220), [(0, -0.0030), (0.0030, -0.0030), (0.0030, 0.0050), (0, 0.0050)], 6)
    return p


def link():
    """One rib of the hose that feeds a hand; the game lays them end to end."""
    p = Own("M1_Link")
    p.lathe("m1_rubber_hose", at(), [(0.0074, -0.0060), (0.0076, -0.0030), (0.0092, -0.0022), (0.0092, 0.0014), (0.0076, 0.0024), (0.0074, 0.0060)], 10)
    return p


def hose(name):
    """And the whole of it, for one whose ram stays in: from the forearm round to the collar."""
    p = Own(name)
    a, b, c, d = (Vector(v) for v in ((0.0570, -0.0410, -0.2170), (0.1000, -0.0760, -0.2500), (0.0980, -0.0790, -0.2540), (0.0490, -0.0370, -0.2800)))
    n, rows = 14, []
    for k in range(n + 1):
        t = k / n
        u = 1 - t
        o, way = a * u ** 3 + b * 3 * u * u * t + c * 3 * u * t * t + d * t ** 3, ((b - a) * u * u + (c - b) * 2 * u * t + (d - c) * t * t).normalized()
        side = way.cross(Vector((0, 1, 0))).normalized()
        up_ = side.cross(way)
        for e, q in (((-0.0016, 0.0076), (0.0, 0.0092), (0.0016, 0.0076)) if 0 < k < n else ((0.0, 0.0086),)):
            rows.append([o + way * e + (side * math.cos(i * math.tau / 8) + up_ * math.sin(i * math.tau / 8)) * q for i in range(8)])
    skin(p, "m1_rubber_hose", rows)
    if name.endswith("L"):
        p.over()
    return p


# --- what a life has put on it ---------------------------------------------------------------------------

def eight(z, half, lo, hi, c):
    """A square with its corners off, across z."""
    return [Vector((x, y, z)) for x, y in ((half, lo + c), (half, hi - c), (half - c, hi), (-half + c, hi), (-half, hi - c), (-half, lo + c), (-half + c, lo), (half - c, lo))]


def thimble(name, more=0.0, half=0.0140):
    """Felt over the end of a finger, tied on: it handles other people's cups."""
    p, c = Own(name), 0.0038
    skin(p, "m1_felt", [eight(*q) for q in ((-0.0146, half + 0.0008, -0.0150, 0.0094, c), (-0.0200, half - 0.0002, -0.0140, 0.0086, c), (-0.0262, half + 0.0010, -0.0152, 0.0104, c),
                                            (-0.0400 - more, half + 0.0006, -0.0154, 0.0096, 0.0046), (-0.0500 - more, half - 0.0014, -0.0144, 0.0074, 0.0052), (-0.0540 - more, half - 0.0056, -0.0110, 0.0036, 0.0044))])
    skin(p, "m1_cord", [eight(*q) for q in ((-0.0190, half - 0.0002, -0.0140, 0.0086, c), (-0.0200, half + 0.0012, -0.0153, 0.0099, c), (-0.0210, half - 0.0002, -0.0140, 0.0086, c))], ends=False)
    p.wire([(0.0010, 0.0094, -0.0200), (0.0060, 0.0112, -0.0160), (0.0084, 0.0100, -0.0120)], 0.0007, 0.0, 3)
    return p


def slipper():
    """And over its foot, so that nobody is woken."""
    p = Own("M1_Shin_House")
    p.lathe("m1_felt", at(), [(0, -0.3966), (0.0420, -0.3966), (0.0520, -0.3850), (0.0505, -0.3600), (0.0446, -0.3430), (0.0446, -0.3400), (0.0510, -0.3270), (0.0440, -0.3380)], 15)
    for v in p.bm.verts:  # gathered: it was cut flat
        r, a = math.hypot(v.co.x, v.co.z), math.atan2(v.co.z, v.co.x)
        if v.co.y > -0.3700 and r > 0.01:
            k = 1 + (0.030 if v.co.y > -0.3380 else 0.014) * math.sin(a * 9) + 0.010 * math.sin(a * 4 + 1)
            v.co.x, v.co.z = v.co.x * k, v.co.z * k
            v.co.y += 0.0030 * math.sin(a * 3 + 2) if v.co.y > -0.3380 else 0
    p.lathe("m1_cord", at(), [(0.0440, -0.3438), (0.0466, -0.3426), (0.0466, -0.3404), (0.0440, -0.3392)], 10)
    for s in (-1, 1):
        p.wire([(0, -0.3415, -0.0462), (s * 0.0060, -0.3540, -0.0540), (s * 0.0090, -0.3640, -0.0560)], 0.0010, 0.0, 3)
    return p


def shade():
    """A piece of curtain round its lamp: people sleep where it works."""
    p, c, n = Own("M1_Head_House"), Vector((-0.1760, 0.1760, -0.0950)), 20
    def ring(z, half, wave, drop=0.0):
        row = []
        for k in range(n):
            a = k * math.tau / n
            x, y = math.cos(a), math.sin(a)
            r = half / (abs(x) ** 5 + abs(y) ** 5) ** 0.2 + wave * math.sin(a * 7 + 0.6) + wave * 0.5 * math.sin(a * 3)
            row.append(Vector((c.x + r * x, c.y + r * y, c.z + z - drop * y + wave * math.sin(a * 5))))
        return row
    skin(p, "m1_cloth", [ring(0.0210, 0.0350, 0.0016), ring(0.0080, 0.0320, 0.0006), ring(-0.0220, 0.0365, 0.0014, 0.002), ring(-0.0560, 0.0410, 0.0026, 0.008), ring(-0.0760, 0.0430, 0.0034, 0.014), ring(-0.0764, 0.0414, 0.0034, 0.014), ring(-0.0280, 0.0350, 0.0014, 0.003)], ends=False)
    skin(p, "m1_cord", [ring(z, h, 0.0006) for z, h in ((0.0100, 0.0318), (0.0094, 0.0336), (0.0066, 0.0336), (0.0060, 0.0318))], ends=False)
    for s in (-1, 1):
        p.wire([(c.x, c.y + 0.0340, c.z + 0.0080), (c.x + s * 0.0100, c.y + 0.0400, c.z + 0.0100), (c.x + s * 0.0190, c.y + 0.0350, c.z + 0.0080)], 0.0010, 0.0, 3)
    return p


def linen():
    """A towel over its left rail, and where children have held on to it."""
    p = Own("M1_Body_House")
    line = [(-0.1520, 0.1790), (-0.1518, 0.2000), (-0.1530, 0.2300), (-0.1560, 0.2400), (-0.1625, 0.2462), (-0.1700, 0.2466), (-0.1775, 0.2420), (-0.1815, 0.2320), (-0.1830, 0.2000), (-0.1840, 0.1640), (-0.1900, 0.1465), (-0.2080, 0.1330), (-0.2240, 0.1190), (-0.2292, 0.1040), (-0.2296, 0.0820), (-0.2294, 0.0760), (-0.2290, 0.0640), (-0.2290, 0.0590), (-0.2286, 0.0480)]
    def ring(k):
        a, b = Vector(line[max(k - 1, 0)]), Vector(line[min(k + 1, len(line) - 1)])
        way = (b - a).normalized()
        out, u = Vector((way.y, -way.x)), k / (len(line) - 1)
        zs = [0.1830 + 0.0040 * math.sin(k * 0.8), 0.2240, 0.2650, 0.3060 + 0.0060 * u + 0.0030 * math.sin(k * 0.7 + 1)]
        bow = [0.0, 0.0040 * u * math.sin(k * 0.6 + 1), 0.0034 * u * math.sin(k * 0.5 + 3), 0.0010 * u]
        half = 0.0013 if 1 < k < len(line) - 2 else 0.0024  # and a hem at either end
        pts = [(z, w - half) for z, w in zip(zs, bow)] + [(zs[-1] + 0.0020, 0.0)] + [(z, w + half) for z, w in zip(zs[::-1], bow[::-1])] + [(zs[0] - 0.0020, 0.0)]
        return [Vector((line[k][0] + out.x * d, line[k][1] + out.y * d, z)) for z, d in pts]
    for a, b, mat in ((0, 14, "m1_towel"), (14, 15, "m1_towel_band"), (15, 16, "m1_towel"), (16, 17, "m1_towel_band"), (17, 18, "m1_towel")):
        skin(p, mat, [ring(k) for k in range(a, b + 1)], ends=a == 0 or b == 18)
    if "small_hands" in fit.MARKS:
        under = body()
        over_it(p, at(-0.2400, 0.0060, 0.1240, -90), "small_hands", 0.0800, (4, 4), 0.0006, 0.05, under)
        over_it(p, at(0.2400, -0.0080, 0.1060, 90, 0, 24), "small_hands", 0.0800, (4, 4), 0.0006, 0.05, under)
    return p


def unwashed():
    """What those have on them that nobody cleans: a hall's worth of mud and what has run down since. And a yard's tag, on a loop of wire round the rail."""
    p = Own("M1_Body_Mast")
    p.pipe("m1_wire", [(0.1680 + 0.0118 * math.cos(a), 0.2050 - 0.0050 * math.cos(a), -0.1300 + 0.0118 * math.sin(a)) for a in (k * math.tau / 8 for k in range(9))], 0.0009, 0.0, 4)
    p.pipe("m1_wire", [(0.1798, 0.2000, -0.1300), (0.1812, 0.1920, -0.1300)], 0.0009, 0.0, 4)
    pierced(p, "m1_oxide", at(0.1812, 0.1720, -0.1300, 90, 0, 6), [(-0.0130, -0.0210), (0.0130, -0.0210), (0.0130, 0.0150), (0.0070, 0.0210), (-0.0070, 0.0210), (-0.0130, 0.0150)], [], 0.0014, 0.0, "m1_oxide")
    if "runs" in fit.MARKS:
        under = body()
        for s, z, high in ((1, 0.3260, 0.1050), (-1, -0.1240, 0.0850)):  # from under two of the feet of the rails
            over_it(p, at(s * (0.1760 + high * 0.38), 0.1500 - high * 0.36, z, 90 * s, -42), "runs", high, (4, 6), 0.0005, 0.06, under, s < 0)
        for s, z, y, high in ((1, -0.3300, 0.0300, 0.0560), (-1, -0.3150, 0.0300, 0.0500), (1, 0.0500, -0.0560, 0.0500), (-1, 0.0400, -0.0560, 0.0620), (1, 0.3150, 0.0300, 0.0520), (-1, 0.3400, 0.0300, 0.0600)):  # mud off its own feet
            over_it(p, at(s * 0.2400, y + high * 0.5 + 0.0010, z, 90 * s), "splash", high, (7, 3), 0.0006, 0.05, under, (s > 0) == (z > 0.1))
        for s, z in ((1, -0.1420), (-1, -0.1400), (-1, 0.1400)):  # and from under three of the bolts
            over_it(p, at(s * 0.2400, -0.0400, z, 90 * s), "runs", 0.0320, (2, 2), 0.0005, 0.05, under)
    return p


def scraper():
    """What it does all day, clipped to its left rail: a blade ground so often that half of it is gone."""
    p, x, y = Own("M1_Body_Ice"), -0.1915, 0.2360
    p.lathe("m1_steel", at(x, y, 0, 0, -90), [(0, -0.2150), (0.0070, -0.2150), (0.0070, 0.1300), (0, 0.1300)], 12)
    p.lathe("m1_rubber", at(x, y, 0, 0, -90), [(0.0070, -0.0500), (0.0112, -0.0480), (0.0104, 0.0100), (0.0110, 0.0400), (0.0104, 0.0900), (0.0116, 0.1240), (0.0116, 0.1300), (0, 0.1340)], 14)
    p.lathe("m1_bright", at(x, y, 0, 0, -90), [(0.0072, -0.2080), (0.0092, -0.2070), (0.0092, -0.1880), (0.0072, -0.1870)], 12)
    # The blade, on a foot that is bolted through it. Its edge is not straight any more.
    p.box("m1_steel", at(x - 0.0020, y, 0.2240), (0.0060, 0.0260, 0.0440), 0.0012, "m1_steel")
    pierced(p, "m1_bare", at(x + 0.0030, y, 0, 90), [(-0.2100, -0.0480), (-0.2100, 0.0480), (-0.2560, 0.0560), (-0.2640, 0.0400), (-0.2670, 0.0100), (-0.2660, -0.0200), (-0.2600, -0.0480), (-0.2540, -0.0560)], [], 0.0026, 0.0003, "m1_rod")
    skin(p, "m1_rod", [[Vector((x + d, y + v, z)) for v, z in ((0.0560, 0.2550), (0.0400, 0.2632), (0.0100, 0.2664), (-0.0200, 0.2654), (-0.0480, 0.2594), (-0.0560, 0.2532))] + [Vector((x + 0.0030 + (d - 0.0030) * 0.04, y + v * 0.97, z + 0.0070)) for v, z in ((-0.0560, 0.2540), (-0.0480, 0.2600), (-0.0200, 0.2660), (0.0100, 0.2670), (0.0400, 0.2640), (0.0560, 0.2560))] for d in (0.0018, 0.0042)])
    for v in (-0.0080, 0.0080):
        hexed(p, at(x - 0.0050, y + v, 0.2300 - 0.0060 * (v > 0), 0, 0, 90), 0.0036, 0.0030, "m1_bright")
    # Ice took the paint off where the passage is narrowest: the corners of its front cover, and one flank.
    if "guard" in fit.MARKS:
        under = body()
        for q, name, high, cuts, back in ((at(0.2300, 0.1100, -0.4300, 60, -30, 80), "guard", 0.0900, (6, 6), False), (at(-0.2300, 0.1000, -0.4000, -60, -30, -84), "guard", 0.1100, (6, 6), True), (at(0.2400, 0.0700, 0.2700, 90, 0, 4), "fore_rub", 0.0700, (7, 4), False), (at(-0.2400, 0.0560, 0.0400, -90, 0, -3), "fore_rub", 0.0560, (7, 4), True)):
            over_it(p, q, name, high, cuts, 0.0007, 0.09, under, back)
    # Two clips of spring steel, bent round both.
    for z in (-0.1050, 0.1500):
        for cx, cy, r, a0, a1 in ((-0.1680, 0.2320, 0.0116, -150, 110), (x, y, 0.0128 if z < 0 else 0.0086, 60, 320)):
            row = [(math.radians(a0 + (a1 - a0) * k / 9)) for k in range(10)]
            skin(p, "m1_bright", [[Vector((cx + q * math.cos(a), cy + q * math.sin(a), z + e)) for q, e in ((r, -0.0070), (r + 0.0014, -0.0070), (r + 0.0014, 0.0070), (r, 0.0070))] for a in row])
    return p


PIECES = {
    "M1_Finger": finger,
    "M1_FingerBare": lambda: finger("M1_FingerBare", "m1_bare"),
    "M1_FingerWorn": lambda: finger("M1_FingerWorn", worn=True),
    "M1_FingerThumb": lambda: finger("M1_FingerThumb", thumb=True),
    "M1_Tip": lambda: tip("M1_Tip", "worn"),
    "M1_TipNew": lambda: tip("M1_TipNew", "new", -0.0033),
    "M1_TipLong": lambda: tip("M1_TipLong", "worn", 0.0060),
    "M1_TipCut": lambda: tip("M1_TipCut", "cut"),
    "M1_Palm": lambda: palm("M1_Palm"),
    "M1_PalmL": lambda: palm("M1_PalmL"),
    "M1_Wrist": wrist,
    "M1_Fore": lambda: fore("M1_Fore"),
    "M1_ForeL": lambda: fore("M1_ForeL"),
    "M1_Arm": lambda: upper("M1_Arm"),
    "M1_ArmL": lambda: upper("M1_ArmL"),
    "M1_Cyl": cylinder,
    "M1_Rod": rod,
    "M1_Ram1": lambda: ram(0),
    "M1_Ram2": lambda: ram(1),
    "M1_Ram3": lambda: ram(2),
    "M1_Collar": lambda: collar("M1_Collar"),
    "M1_CollarL": lambda: collar("M1_CollarL"),
    "M1_Cutter": cutter,
    "M1_Link": link,
}
BODY_PIECES = {
    "M1_Body": body,
    "M1_Head": head,
    "M1_Hip": lambda: hip("M1_Hip"),
    "M1_HipL": lambda: hip("M1_HipL"),
    "M1_Thigh": lambda: thigh("M1_Thigh"),
    "M1_ThighL": lambda: thigh("M1_ThighL"),
    "M1_Shin": shin,
    "M1_Guard0": lambda: knocks(0),
    "M1_Guard1": lambda: knocks(1),
    "M1_Guard2": lambda: knocks(2),
    "M1_Guard3": lambda: knocks(3),
    "M1_Head_Mast": mast,
    "M1_Hose": lambda: hose("M1_Hose"),
    "M1_HoseL": lambda: hose("M1_HoseL"),
    "M1_Body_Mast": unwashed,
    "M1_Body_House": linen,
    "M1_Head_House": shade,
    "M1_Shin_House": slipper,
    "M1_Tip_House": lambda: thimble("M1_Tip_House"),
    "M1_TipNew_House": lambda: thimble("M1_TipNew_House", -0.0033),
    "M1_TipLong_House": lambda: thimble("M1_TipLong_House", 0.0060),
    "M1_TipCut_House": lambda: thimble("M1_TipCut_House", 0.0, 0.0150),
    "M1_Body_Ice": scraper,
}


# --- put together, to look at ---------------------------------------------------------------------------

def basis(x, y, z):
    return Matrix((x, y, z)).transposed().to_4x4()


def looking(way, up):
    z = -Vector(way).normalized()
    x = Vector(up).cross(z).normalized()
    return basis(x, z.cross(x), z)


def bones(k, c):
    """MillArms.finger, word for word."""
    lerp = lambda a, b, t: a + (b - a) * t
    bend = lerp(0.06, 1.30, c)
    if k < 3:
        root = Matrix.Translation(((k - 1) * 0.031, 0, -0.098)) @ Matrix.Rotation((1 - k) * 0.10 * (1 - min(max(c, 0), 1)), 4, "Y") @ Matrix.Rotation(-lerp(0.02, 1.22, c), 4, "X")
    else:
        a, b = looking((-0.62, -0.18, -0.76), (-0.55, 0.75, 0.2)), looking((0.40, -0.62, -0.68), (-0.55, -0.70, 0.30))
        root = Matrix.Translation((-0.043, -0.012, -0.040)) @ a.to_quaternion().slerp(b.to_quaternion(), min(max(c, -0.2), 1)).to_matrix().to_4x4()
        bend = lerp(0.10, 0.85, c)
    return root, root @ Matrix.Translation((0, 0, -0.052)) @ Matrix.Rotation(-bend, 4, "X")


LINKS, TIPS = ("M1_FingerWorn", "M1_FingerBare", "M1_Finger", "M1_FingerThumb"), ("M1_Tip", "M1_TipLong", "M1_TipNew", "M1_TipCut")  # as DroidModel.bone has them


def standing(lives=("Mast",)):
    """DroidModel._repair, standing: every piece and where it goes."""
    out, b = [], at(0, 0.615, 0)
    def add(n, w):
        out.extend((q, w) for q in (n, *(f"{n}_{l}" for l in lives)) if q in {**PIECES, **BODY_PIECES})
    add("M1_Body", b)
    add("M1_Head", b @ at(0, 0.18, -0.42))
    for s, z in HIPS:
        l, turn = "" if s > 0 else "L", 0.42 if z < 0 else 0.42
        h = b @ at(s * 0.17, -0.03, z)
        add("M1_Hip" + l, h @ at(s * 0.05, 0, 0))
        t = h @ at(s * 0.20, 0, 0) @ Matrix.Rotation(turn, 4, "X")
        add("M1_Thigh" + l, t)
        add(f"M1_Guard{HIPS_AS_BUILT.index((s, z))}", t)
        add("M1_Shin", t @ at(0, -0.30, 0) @ Matrix.Rotation(-2 * turn, 4, "X"))
    for s in (-1, 1):
        l = "" if s > 0 else "L"
        u = b @ at(s * 0.155, 0.03, -0.52) @ Matrix.Rotation(-1.0, 4, "X") @ Matrix.Scale(0.86, 4)
        f = u @ at(0, 0, -0.27) @ Matrix.Rotation(1.2, 4, "X")
        add("M1_Arm" + l, u)
        for n, w in (("M1_Fore" + l, at()), ("M1_Ram1", at(0, 0, -0.02)), ("M1_Collar" + l, at(0, 0, -0.318)), ("M1_Wrist", at(0, 0, -0.328))):
            add(n, f @ w)
        add("M1_Hose" + l, f)
        p = f @ at(0, 0, -0.38) @ Matrix.Rotation(-0.5, 4, "X") @ Matrix.Rotation(s * -1.1, 4, "Z")
        add("M1_Palm" + l, p)
        flip = Matrix.Diagonal((s, 1, 1, 1))
        for k in range(4):
            for n, w in zip((LINKS[k], TIPS[k]), bones(k, 0.45)):
                add(n, p @ flip @ w @ flip)
    return out


def look(out, what):
    """A picture of a hand or an arm by the light of a lamp on the watcher's brow. On the processor, so it stands in nobody's way."""
    put_ = shapes.TO_BLENDER
    places = []
    droid = "m1" in what
    curl = {"hand": 0.35, "back": 0.10, "palm": 0.15, "fist": 0.85}.get(what, 0.3)
    hand = at(0, 0, 0, 0, {"hand": 12, "palm": 0}.get(what, 0))
    places.append(("M1_Palm", hand))
    places.append(("M1_Wrist", at(0, 0, 0.052)))
    for k in range(4):
        a, b = bones(k, curl + 0.03 * k)
        places += [(LINKS[k], hand @ a), (TIPS[k], hand @ b)]
    if droid:
        places = standing(("House",) if "tuck" in what else ("Ice", "Mast") if "k2" in what else ("Mast",))
    made = {n: {**PIECES, **BODY_PIECES}[n]().done() for n in {n for n, _ in places}}
    fit.settle_marks([o for o in made.values() if o.data.materials.find("mark") >= 0])
    for n, w in places:
        ob = bpy.data.objects.new(n + "At", made[n].data)
        bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        ob.matrix_world = put_ @ w @ put_.inverted()
    print({n: sum(len(f.vertices) - 2 for f in o.data.polygons) for n, o in made.items()}, flush=True)
    for o in made.values():
        o.hide_render = True
    skins = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
    for m in bpy.data.materials:
        m.use_nodes = True
        b, s = m.node_tree.nodes.get("Principled BSDF"), skins.get(m.name, {"colour": (0.8, 0.1, 0.6)})
        if m.name not in skins:
            print("no such skin:", m.name)
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (*s["colour"], 1), s.get("rough", 0.5), s.get("metal", 0)
        if m.name == "mark":
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(Path(__file__).resolve().parents[2] / "assets/marks/repair.png"))
            u = m.node_tree.nodes.new("ShaderNodeUVMap")
            u.uv_map = "mark"
            m.node_tree.links.new(u.outputs[0], t.inputs[0])
            m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
            m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    eye, to = {"hand": ((-0.03, 0.30, 0.20), (0, 0, -0.085)), "back": ((0.05, 0.36, -0.02), (0, 0, -0.085)), "palm": ((-0.10, -0.32, 0.03), (0, 0, -0.08)), "side": ((-0.32, 0.06, -0.05), (0, 0, -0.08)), "fist": ((-0.12, 0.26, 0.22), (0, 0, -0.06)),
               "m1": ((0.95, 1.25, -1.75), (0, 0.58, -0.10)), "m1side": ((-2.1, 0.95, -0.15), (0, 0.55, -0.05)), "m1back": ((1.0, 1.35, 1.6), (0, 0.6, 0.05)), "m1head": ((0.16, 1.08, -1.20), (-0.01, 0.95, -0.50)),
               "m1leg": ((1.05, 0.62, -1.0), (0.30, 0.42, -0.40)), "m1rail": ((-1.0, 1.10, 0.75), (-0.17, 0.80, 0.16)), "m1top": ((-0.5, 1.75, 0.35), (0, 0.75, 0.0))}[what.replace("tuck", "").replace("k2", "")]
    eye, to = put_ @ Vector(eye), put_ @ Vector(to)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.location, cam.data.lens = eye, 50
    cam.rotation_euler = (to - eye).to_track_quat("-Z", "Y").to_euler()
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    lamp.data.energy, lamp.data.size = (45 if droid else 1.6), (0.35 if droid else 0.06)
    lamp.location, lamp.rotation_euler = eye + Vector((0.14, 0, 0.10)), (to - eye - Vector((0.14, 0, 0.10))).to_track_quat("-Z", "Y").to_euler()
    s = bpy.context.scene
    for o in (cam, lamp):
        s.collection.objects.link(o)
    s.camera, s.world = cam, bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.11, 0.12, 1)
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 40, True
    s.render.resolution_x, s.render.resolution_y, s.render.filepath = 1100, 900, out
    s.view_settings.view_transform = "AgX"
    bpy.ops.render.render(write_still=True)
    print("wrote", out, flush=True)


def main(out):
    start()
    marks_of("repair")
    if "look" in sys.argv:
        look(out, sys.argv[sys.argv.index("look") + 1])
        return
    obs = {n: make().done() for n, make in {**PIECES, **BODY_PIECES}.items()}
    for ob in obs.values():
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    fit.settle_marks([o for o in obs.values() if o.data.materials.find("mark") >= 0])
    for ob in obs.values():  # each by itself, seen from all round: what its neighbours hide now shows when a joint bends
        only_seen([ob], round_about(ob), keep=("lamp", "window", "lens", "beam", "mark"), big=0.0)  # a clamp round the middle of a tube does not hide the tube
    for name, size in PAGES.items():
        some = [obs[n] for n in (PIECES if name == "hands" else BODY_PIECES)]
        wide = lay_out(some, size)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for k, ob in enumerate(obs.values()):  # all are drawn about the same nought: for the bake each stands out of the others' shade
        ob.location.x = 10.0 * k
    s = bpy.context.scene
    s["lane"], s["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
