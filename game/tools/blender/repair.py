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
    "hands": (2048, []),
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
        p.lathe("m1_bright", w, [(r * 1.55, 0), (r * 1.55, 0.0007), (r * 0.8, 0.0007)], 12)
    p.lathe(mat, w @ at(0, 0, 0, random.uniform(0, 60) if turn is None else turn), [(r * 1.155, 0.0007), (r * 1.155, h * 0.85), (r * 0.98, h), (0, h)], 6)


def over_it(p, w, name, high, cuts=(8, 6), lift=0.0002, deep=0.05):
    """A mark laid down over whatever is under it, bent as that is, and cut off where that ends. `w`: its middle, +z out of the thing."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    p.bm.normal_update()
    tree, wide, way, vs = BVHTree.FromBMesh(p.bm), high * shape, (w.to_3x3() @ Vector((0, 0, 1))).normalized(), {}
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


def finger(name="M1_Finger", steel="m1_steel", worn=False):
    """Between two joints: two cheeks, spread to a fork at the far end, and air between them. One was made new, and nobody blackened it."""
    p = Own(name)
    tongue(p)
    for s in (-1, 1):
        a, b, a2, b2 = (s * v for v in (0.0018, 0.0057, 0.0061, 0.0100))
        root = lobe(0, 0.0081, a, b, (58, 34, 10, -14, -38)) + [(-0.0092, -0.0050, 0.0058, a, b), (-0.0112, -0.0048, 0.0058, a, b), (-0.0168, -0.0050, 0.0062, a2, b2), (-0.0195, -0.0050, 0.0066, a2, b2)]
        cheek(p, steel, root)
        cheek(p, steel, [(-0.0190, 0.0024, 0.0066, a2, b2), (-0.0340, 0.0024, 0.0066, a2, b2)])
        cheek(p, steel, [(-0.0190, -0.0050, -0.0016, a2, b2), (-0.0340, -0.0050, -0.0016, a2, b2)])
        cheek(p, steel, [(-0.0335, -0.0050, 0.0066, a2, b2), (-0.0400, -0.0050, 0.0066, a2, b2), (-0.0440, -0.0056, 0.0070, a2, b2)] + lobe(-LINK, PIN, a2, b2, (36, 12, -12, -36, -60)))
        # The pin's end: a wheel for the outer cord, a washer, a flat head worn bright.
        w = at(s * 0.0100, 0, -LINK, 0, 0, -90 * s)
        p.lathe("m1_bush", w, [(0.0064, 0), (0.0052, 0.0010), (0.0064, 0.0018), (0.0064, 0.0022), (0.0036, 0.0022)], 18)
        p.lathe("m1_bright", w, [(0.0040, 0.0022), (0.0040, 0.0028), (0.0034, 0.0032), (0, 0.0032)], 14)
        p.lathe("shadow", w, [(0.0016, 0.0033), (0, 0.0033)], 6)
        # The outer cord comes out of the cheek through an eye and goes forward to that wheel.
        eye = Vector((s * 0.0100, 0.0044, -0.0150))
        p.lathe("m1_bush", aim(eye, eye + Vector((s, 0, 0))), [(0.0022, -0.5), (0.0020, -0.4988), (0, -0.4988)], 7)
        p.wire([(s * 0.0096, 0.0044, -0.0150), (s * 0.0111, 0.0046, -0.0185), (s * 0.0111, 0.0053, -LINK)], 0.0008, 0.001)
        # The ears of the pad's shoe, a screw through each.
        p.box(steel, at(s * 0.0106, -0.0046, -0.0270), (0.0013, 0.0066, 0.0080), 0.0005, steel)
        socket(p, at(s * 0.0112, -0.0036, -0.0270, 0, 0, -90 * s), 0.0019, 0.0013)
    for z, y in ((-0.0215, -0.0030), (-0.0365, 0.0030)):  # what keeps the cheeks apart
        p.lathe(steel, at(0, y, z, 0, 0, 90), [(0.0019, -0.0062), (0.0019, 0.0062)], 8)
    p.wire([(0, 0.0064, 0.0000), (0, 0.0064, -LINK)], 0.0008, 0.0)
    p.pipe("m1_lead", [(-0.0036, 0.0020, -0.0115), (-0.0042, 0.0034, -0.0165), (-0.0044, 0.0020, -0.0270), (-0.0036, -0.0030, -0.0330)], 0.0010, 0.006, 5)  # what the pad feels, from its plug to a hole in the root
    p.box("m1_sheath", at(-0.0036, -0.0040, -0.0332), (0.0042, 0.0030, 0.0044), 0.0004, "m1_sheath")
    p.box(steel, at(0, 0.0008, -0.0118), (0.0118, 0.0060, 0.0022), 0.0004, steel)
    # The shoe, and the pad vulcanised on it.
    p.box(steel, at(0, -0.0060, -0.0265), (0.0212, 0.0014, 0.0290), 0.0004, steel)
    n = len(p.bm.verts)
    if worn:  # to nothing but a skin, and a piece torn out of it
        drawn(p, "m1_pad_worn", [(-0.0122, -0.0067), (-0.0124, -0.0104), (-0.0138, -0.0114), (-0.0230, -0.0117), (-0.0262, -0.0118), (-0.0284, -0.0118), (-0.0310, -0.0117), (-0.0396, -0.0114), (-0.0407, -0.0105), (-0.0408, -0.0067)],
              ((-0.0119, 0.0008), (-0.0111, 0), (0.0111, 0), (0.0119, 0.0008)))
        p.bm.verts.ensure_lookup_table()
        for v in p.bm.verts[n:]:
            if v.co.x > 0.01 and -0.0290 < v.co.z < -0.0255:
                v.co.x -= 0.0034
    else:
        drawn(p, "m1_pad", [(-0.0122, -0.0067), (-0.0122, -0.0115), (-0.0132, -0.0125), (-0.0208, -0.0125), (-0.0214, -0.0110), (-0.0226, -0.0110), (-0.0232, -0.0125), (-0.0308, -0.0125), (-0.0314, -0.0110), (-0.0326, -0.0110), (-0.0332, -0.0125), (-0.0398, -0.0125), (-0.0408, -0.0115), (-0.0408, -0.0067)],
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
    drawn(p, "m1_pad" if kind == "new" else "m1_pad_worn", line, ((-0.0120, 0.0009), (-0.0111, 0), (0.0111, 0), (0.0120, 0.0009)), squeeze)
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
    p.lathe("m1_rod", at(*AHEAD), [(0.0118, -0.0186), (0.0170, -0.0140), (0.0204, -0.0082), (0.0218, -0.0020), (0.0218, 0.0030), (0.0200, 0.0088), (0.0172, 0.0134), (0.0150, 0.0152)], 24)
    p.lathe("m1_steel", at(*AHEAD), [(0.0150, 0.0150), (0.0185, 0.0156), (0.0200, 0.0166), (0.0200, 0.0205), (0.0185, 0.0218), (0, 0.0218)], 20)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        hexed(p, at(0.0158 * math.cos(a), 0.0158 * math.sin(a), -0.0163) @ at(0, 0, 0, 0, FACE), 0.0021, 0.0022, washer=False)
    # The plate of the hand.
    out = [(-0.0185, 0.0170), (0.0185, 0.0170), (0.0250, 0.0290), (0.0420, 0.0600), (0.0432, 0.0880), (0.0390, 0.0905), (0.0226, 0.0905), (0.0200, 0.0870), (0.0110, 0.0870), (0.0085, 0.0905), (-0.0085, 0.0905), (-0.0110, 0.0870), (-0.0200, 0.0870), (-0.0226, 0.0905), (-0.0390, 0.0905), (-0.0432, 0.0880), (-0.0420, 0.0640), (-0.0300, 0.0540), (-0.0275, 0.0300)]
    pierced(p, "m1_steel", at(0, 0, 0, 0, -90), out, [], 0.0060, 0.0007, "m1_steel")
    # The forks the fingers turn in, each with its pin.
    for x in KNUCKLES:
        for s in (-1, 1):
            a, b = x + s * 0.0061, x + s * 0.0100
            cheek(p, "m1_steel", [(-0.0790, -0.0062, 0.0058, a, b), (-0.0860, -0.0066, 0.0070, a, b)] + lobe(-0.098, PIN, a, b, (30, 4, -22, -46, -66)))
            w = at(b, 0, -0.098, 0, 0, -90 * s)
            p.lathe("m1_bush", w, [(0.0060, 0), (0.0060, 0.0009), (0.0036, 0.0009)], 16)
            p.lathe("m1_bright", w, [(0.0040, 0.0009), (0.0040, 0.0017), (0.0034, 0.0021), (0, 0.0021)], 10)
            p.lathe("shadow", w, [(0.0016, 0.0022), (0, 0.0022)], 6)
        # Three cords to a finger: each comes in its own sheath as far as a stop screwed to the plate, and goes on bare.
        for d, y in ((0, 0.0094), (-0.0046, 0.0074), (0.0046, 0.0074)):
            p.pipe("m1_sheath", [(x * 0.30 + d * 0.7, 0.0100 + (0.002 if d else 0.0035), -0.0200), (x * 0.80 + d, 0.0092 if d else 0.0112, -0.0600), (x * STOP + d, y, -0.0755)], 0.0021, 0.003, 6)
            p.lathe("m1_bright", at(x * STOP + d, y, 0, 0, -90), [(0.0021, 0.0738), (0.0027, 0.0742), (0.0027, 0.0790), (0.0010, 0.0800)], 8)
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
        loft(p, "m1_pad_worn" if k in (1, 2) else "m1_pad", at(0.002, 0, -f, 0, 90), [(0.0620, 0.0126, 0.002, 0.0244), (0.0620, 0.0126, 0.002, 0.0298), (0.0600, 0.0104, 0.002, 0.0310)], n=1)
    # The thumb hangs on a turret at the side, its joint shut in a rubber boot.
    t = Vector((-0.043, -0.012, -0.040))
    p.lathe("m1_cast", at(-0.0330, -0.0120, -0.0400, 0, 0, 90), [(0, -0.0060), (0.0140, -0.0060), (0.0160, -0.0040), (0.0160, 0.0040), (0.0145, 0.0060), (0.0125, 0.0068)], 26)
    p.lathe("m1_pad", at(*t, 0, 0, 90), [(0.0150, -0.0052), (0.0152, -0.0030), (0.0140, -0.0022), (0.0136, -0.0014), (0.0146, 0.0000), (0.0142, 0.0016), (0.0129, 0.0024), (0.0126, 0.0032), (0.0133, 0.0046), (0.0126, 0.0062), (0.0108, 0.0072), (0.0104, 0.0080), (0.0100, 0.0094), (0.0070, 0.0114), (0, 0.0122)], 24)  # shut all round, folded so that it can follow
    p.lathe("m1_bright", at(*t, 0, 0, 90), [(0.0150, -0.0056), (0.0156, -0.0054), (0.0156, -0.0026), (0.0150, -0.0024)], 24)
    p.box("m1_bright", at(-0.0390, 0.0044, -0.0400), (0.0030, 0.0030, 0.0070), 0.0004, "m1_bright")
    socket(p, at(-0.0390, 0.0044, -0.0434, 0, -90), 0.0016, 0.0014)
    for k in range(5):
        a = math.radians(k * 60 - 30)
        socket(p, at(-0.0382, -0.0120 + 0.0142 * math.sin(a), -0.0400 + 0.0142 * math.cos(a), 0, 0, 90), 0.0016, 0.0014)
    if left:
        p.over()
    k = -1 if left else 1
    if "hand_r" in fit.MARKS:
        over_it(p, at(k * 0.0035, 0.0230, -0.0450, 0, -90), "hand_l" if left else "hand_r", 0.0280, (3, 3), 0.0002)
        over_it(p, at(0, 0.0230, -0.0687, 0, -90), "lid_front", 0.0118, (16, 5), 0.0003, 0.0215)
        over_it(p, at(k * -0.0148, 0.0230, -0.0440, 0, -90, 90), "tally", 0.0107, (4, 2), 0.0004)
    return p


def wrist():
    """The wrist's own motor, that whole drum turns: a flange of bolts, a gap, the housing, and the ring that keeps the ball of the hand in."""
    p = Own("M1_Wrist")
    random.seed(3)
    w = at(*AHEAD)
    p.lathe("m1_steel", w, [(0.0200, -0.0040), (0.0355, -0.0040), (0.0355, 0.0040), (0.0345, 0.0050), (0.0300, 0.0050)], 26)
    for k in range(8):
        a = math.radians(k * 45 + 10)
        socket(p, at(0.0325 * math.cos(a), 0.0325 * math.sin(a), -0.0050) @ at(0, 0, 0, 0, -90), 0.0021, 0.0020)
    p.lathe("shadow", w, [(0.0300, 0.0050), (0.0300, 0.0085)], 24)
    p.lathe("m1_pad", w, [(0.0300, 0.0082), (0.0338, 0.0086), (0.0326, 0.0104), (0.0310, 0.0108)], 24)
    p.lathe("m1_cast", w, [(0.0310, 0.0100), (0.0322, 0.0112), (0.0322, 0.0300), (0.0312, 0.0318), (0.0290, 0.0322)], 24)
    for k in range(24):  # cooling ribs, cast on, with a bare place where the lead goes in
        a = math.radians(k * 15 + 7)
        if k % 8 == 5:
            continue
        o, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        skin(p, "m1_cast", [[o * r + t * h + Vector((0, 0, -z)) for r, z in ((0.0315, 0.0128), (0.0342, 0.0142), (0.0342, 0.0272), (0.0315, 0.0286))] for h in (-0.0011, 0.0011)])
    p.lathe("m1_steel", w, [(0.0290, 0.0318), (0.0322, 0.0328), (0.0322, 0.0382), (0.0290, 0.0424), (0.0236, 0.0432)], 26)
    for k in range(6):
        a = math.radians(k * 60 + 45)
        socket(p, at(0.0268 * math.cos(a), 0.0268 * math.sin(a), -0.0424) @ at(0, 0, 0, 0, -90), 0.0020, 0.0020)
    p.lathe("m1_pad", w, [(0.0238, 0.0428), (0.0236, 0.0452), (0.0222, 0.0462), (0.0206, 0.0456), (0.0200, 0.0430)], 24)
    p.box("m1_line", at(0, 0.0357, -0.0005), (0.0030, 0.0006, 0.0088), 0)  # where nought is, in white, on this and on what it turns in
    return p


PIECES = {
    "M1_Finger": finger,
    "M1_FingerBare": lambda: finger("M1_FingerBare", "m1_bare"),
    "M1_FingerWorn": lambda: finger("M1_FingerWorn", worn=True),
    "M1_Tip": lambda: tip("M1_Tip", "worn"),
    "M1_TipNew": lambda: tip("M1_TipNew", "new", -0.0033),
    "M1_TipLong": lambda: tip("M1_TipLong", "worn", 0.0060),
    "M1_TipCut": lambda: tip("M1_TipCut", "cut"),
    "M1_Palm": lambda: palm("M1_Palm"),
    "M1_PalmL": lambda: palm("M1_PalmL"),
    "M1_Wrist": wrist,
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


TIPS = ("M1_Tip", "M1_Tip", "M1_TipNew", "M1_TipCut")  # DroidModel.HANDS


def look(out, what):
    """A picture of a hand or an arm by the light of a lamp on the watcher's brow. On the processor, so it stands in nobody's way."""
    put_ = shapes.TO_BLENDER
    places = []
    curl = {"hand": 0.35, "back": 0.10, "palm": 0.15, "fist": 0.85}.get(what, 0.3)
    hand = at(0, 0, 0, 0, {"hand": 12, "palm": 0}.get(what, 0))
    places.append(("M1_Palm", hand))
    places.append(("M1_Wrist", at(0, 0, 0.052)))
    for k in range(4):
        a, b = bones(k, curl + 0.03 * k)
        places += [("M1_Finger", hand @ a), (TIPS[k], hand @ b)]
    made = {n: PIECES[n]().done() for n in {n for n, _ in places}}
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
    eye, to = {"hand": ((-0.03, 0.30, 0.20), (0, 0, -0.085)), "back": ((0.05, 0.36, -0.02), (0, 0, -0.085)), "palm": ((-0.10, -0.32, 0.03), (0, 0, -0.08)), "side": ((-0.32, 0.06, -0.05), (0, 0, -0.08)), "fist": ((-0.12, 0.26, 0.22), (0, 0, -0.06))}[what]
    eye, to = put_ @ Vector(eye), put_ @ Vector(to)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.location, cam.data.lens = eye, 50
    cam.rotation_euler = (to - eye).to_track_quat("-Z", "Y").to_euler()
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    lamp.data.energy, lamp.data.size = 1.6, 0.06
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
    obs = {n: make().done() for n, make in PIECES.items()}
    for ob in obs.values():
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    fit.settle_marks([o for o in obs.values() if o.data.materials.find("mark") >= 0])
    for ob in obs.values():  # each by itself, seen from all round: what its neighbours hide now shows when a joint bends
        only_seen([ob], round_about(ob), keep=("lamp", "window", "lens", "beam", "mark"))
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names] if names else list(obs.values())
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
