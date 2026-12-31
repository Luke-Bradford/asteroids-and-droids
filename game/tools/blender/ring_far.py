"""The ring and its yard as they are from fifty metres and more: the shapes of tools/blender/ring.py with nothing on them that is smaller than a dot.

    blender --background --python tools/blender/ring_far.py -- assets/models/ring

Colours are on the points. What part of it a face is, kit/ring_far.gdshader reads out of its UVs, which are metres: from 100 on it is black panels,
from 200 on cloth.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from ring import BAND, BAY, FORMS, OFF, OUTER, PANEL, RAIL, STRIPS, TANK, TANKS, TUBE, WIDE, depth, drawn, formed, spot  # noqa: E402
from ring_guard import AERIAL, BEAM_Z, COLD, DEEP, FOOT, HEAD, HOOD, IN, LAMP, LOCK_GAS, OXYGEN, ROOF, SHOES, hangs  # noqa: E402
from shapes import TO_BLENDER, aim, at  # noqa: E402

SKINS = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
PANELS, CLOTH = 100.0, 200.0
# The hoop's bands seen edge on, and the rods between its posts, are less than a fifth of a dot from the ship, and came to pieces: here they are stouter
# than in ring.py (0.07 through, and 0.022).
BAND_FAR, ROD_FAR = 0.20, 0.07


class Far:
    def __init__(self, name):
        self.name, self.bm = name, bmesh.new()
        self.uv, self.paint = self.bm.loops.layers.uv.new("UVMap"), self.bm.loops.layers.float_color.new("Color")

    def face(self, points, mat, uv=None, to=None, tint=1.0):
        """`to`: a point it looks at."""
        vs = [self.bm.verts.new(q) for q in points]
        f = self.bm.faces.new(vs)
        f.smooth = True
        f.normal_update()
        c = SKINS[mat]["colour"] if isinstance(mat, str) else mat
        for k, l in enumerate(f.loops):
            l[self.uv].uv = uv[k] if uv else (0.0, 0.0)
            l[self.paint] = (*(min(1.0, v * tint) for v in c), 1.0)
        if to is not None and f.normal.dot(Vector(to) - f.calc_center_median()) < 0:
            f.normal_flip()
        return f

    def stick(self, mat, a, b, r, sides=4):
        w, a, b = aim(a, b), Vector(a), Vector(b)
        h = (b - a).length / 2
        ring = [[w @ Vector((r * math.cos(math.tau * k / sides), y, r * math.sin(math.tau * k / sides))) for k in range(sides)] for y in (-h, h)]
        for k in range(sides):
            m = (k + 1) % sides
            c = [ring[0][k], ring[0][m], ring[1][m], ring[1][k]]
            mid = sum(c, Vector()) / 4
            self.face(c, mat, to=mid + (mid - (a + (b - a).normalized() * (mid - a).dot((b - a).normalized()))) * 9)

    def box(self, mat, where, size, tint=1.0):
        x, y, z = (s / 2 for s in size)
        c = [where @ Vector((i * x, j * y, k * z)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        mid = where.translation
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            v = [c[i] for i in q]
            self.face(v, mat, to=sum(v, Vector()) / 4 * 9 - mid * 8, tint=tint)

    def pillow(self, mat, where, wide, high, deep, tint, n=4, dark=0.42):
        """A square of blanket held down along its edges: it stands out in its middle, and is dark where it goes in under the ribs."""
        spot, c = {}, SKINS[mat]["colour"]
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1
                spot[i, j] = (where @ Vector((u * wide / 2, v * high / 2, deep * (1 - u * u) * (1 - v ** 4))), tint * (dark + (1.08 - dark) * ((1 - u ** 4) * (1 - v ** 6)) ** 0.7) * (1 + 0.10 * v))
        for i in range(n):
            for j in range(n):
                q = [spot[i, j], spot[i + 1, j], spot[i + 1, j + 1], spot[i, j + 1]]
                f = self.face([a for a, _ in q], mat, to=where @ Vector((0, 0, 99)))
                tone = {tuple(a): t for a, t in q}
                for l in f.loops:
                    l[self.paint] = (*(min(1.0, x * tone[tuple(l.vert.co)]) for x in c), 1.0)

    def ring(self, mat, x, r0, r1, wide, n):
        """A hoop round the tube: its outer face and both its sides."""
        for k in range(n):
            a, b = math.tau * k / n, math.tau * (k + 1) / n
            for (ra, xa), (rb, xb), way in (((r1, -wide / 2), (r1, wide / 2), None), ((r0, -wide / 2), (r1, -wide / 2), -1), ((r0, wide / 2), (r1, wide / 2), 1)):
                c = [spot(a, ra, x + xa), spot(b, ra, x + xa), spot(b, rb, x + xb), spot(a, rb, x + xb)]
                mid = sum(c, Vector()) / 4
                self.face(c, mat, to=mid + (Vector((way, 0, 0)) if way else Vector((0, mid.y, mid.z))))

    def done(self, merge=True, sharp=40):
        if merge:
            bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        for e in self.bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(sharp)
        self.bm.transform(TO_BLENDER)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(bpy.data.materials.get("far") or bpy.data.materials.new("far"))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        print(f"{self.name}: {sum(len(f.vertices) - 2 for f in me.polygons)} triangles", flush=True)
        return ob


def bay():
    p = Far("FarBay")
    n = 24
    for k in range(n):
        a, b = math.tau * k / n, math.tau * (k + 1) / n
        c = [(a, -BAY / 2), (b, -BAY / 2), (b, BAY / 2), (a, BAY / 2)]
        p.face([spot(t, TUBE, x) for t, x in c], "ring_black", [(PANELS + x + BAY / 2, t * TUBE) for t, x in c], to=spot((a + b) / 2, 20))
    held(p, BAY / 2)
    for d in (45, 135, 225, 315):
        p.stick("ring_frame", spot(math.radians(d), OUTER + 0.09, -BAY / 2), spot(math.radians(d), OUTER + 0.09, BAY / 2), 0.095)
    for s in (-1, 1):
        p.box("ring_frame", at(0, OFF, s * RAIL), (BAY, 0.26, 0.24))
    return p.done()


def held(p, x0):
    """One hoop of the frame with the slings on it, and what holds the blind's rails off it."""
    p.ring("ring_frame", x0, 4.12, OUTER, 0.30, 20)
    for s in (-0.4, 0.4):  # the slings, on the side the burst goes to
        for k in range(16):
            a, b = math.radians(66 - 312 * k / 16), math.radians(66 - 312 * (k + 1) / 16)
            c = [spot(a, TUBE + 0.05, x0 + s - 0.13), spot(b, TUBE + 0.05, x0 + s - 0.13), spot(b, TUBE + 0.05, x0 + s + 0.13), spot(a, TUBE + 0.05, x0 + s + 0.13)]
            p.face(c, "ring_sling", to=spot((a + b) / 2, 20, x0 + s))
    for s in (-1, 1):
        for a, r in ((math.radians(45 if s > 0 else 315), 0.075), (math.radians(96) * s, 0.055)):
            p.stick("ring_frame", spot(a, OUTER, x0), Vector((x0, OFF - 0.13, s * RAIL)), r)


def post(p, x):
    z = depth(x)
    for s in (-1, 1):
        p.stick("ring_frame", (x, s * 2.05, -3.98), (x, s * 1.02, z + 0.2), 0.125, 5)
    p.box("ring_frame2", at(x, 0, z + 0.20), (0.54, 3.02, 0.20))


def middle():
    """What stands at the middle of a length, once."""
    p = Far("FarMid")
    held(p, 0.0)
    post(p, 0.0)
    return p.done()


def girth(k):
    """One bay of the hoop with the post at its outer end; see middle() for the one between two halves."""
    p = Far(f"FarGirth{k}")
    n = 3
    for y in STRIPS:
        rows = []
        for i in range(n + 1):
            x = (k + i / n) * BAY
            out = Vector((x, 0, -math.sqrt(BAND * BAND - x * x))).normalized()
            rows.append([Vector((x, y + u, depth(x))) + out * v for u, v in ((-0.32, -BAND_FAR / 2), (0.32, -BAND_FAR / 2), (0.32, BAND_FAR / 2), (-0.32, BAND_FAR / 2))])
        for a, b in zip(rows, rows[1:]):
            mid = sum((*a, *b), Vector()) / 8
            for j in range(4):
                c = [a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]]
                p.face(c, "ring_band", to=(sum(c, Vector()) / 4 - mid) * 9 + mid)
    post(p, (k + 1) * BAY)
    foot = -4.2
    for s in (-1, 1):
        p.stick("ring_alu", (k * BAY, s * 2.05, foot), ((k + 1) * BAY, s * 1.02, depth((k + 1) * BAY) + 0.42), ROD_FAR, 3)
        if k < 2:
            p.stick("ring_alu", ((k + 1) * BAY, s * 2.05, foot), (k * BAY, s * 1.02, depth(k * BAY) + 0.42), ROD_FAR, 3)
    return p.done()


def end():
    """The end of a length at +x: its cap, half the wrist, and the last of the hoop."""
    p = Far("FarEnd")
    x, n = 3 * BAY, 16
    for (r0, x0), (r1, x1), mat in (((TUBE, x), (3.0, x + 0.58), "ring_black"), ((3.0, x + 0.6), (0.0, x + 0.68), "ring_frame2")):
        for k in range(n):
            a, b = math.tau * k / n, math.tau * (k + 1) / n
            c = [spot(a, r0, x0), spot(b, r0, x0), spot(b, r1, x1), spot(a, r1, x1)]
            c = c if r1 else c[:3]
            mid = sum(c, Vector()) / len(c)
            p.face(c, mat, to=mid + Vector((3, mid.y, mid.z)))
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        r = 2.28 if k % 2 else 1.72
        y, e = r * math.cos(a), r * math.sin(a)
        far = (38.825 - e * math.tan(math.radians(15)))  # where it meets the other half
        p.stick("ring_lead", (x + 0.6, y, e), (far, y * 1.04, e), 0.15, 3)
        p.box("ring_copper", at(far - min(0.16, (far - x - 0.6) * 0.3), y * 1.04, e, 0, -math.degrees(a)), (min(0.32, (far - x - 0.6) * 0.6), 0.36, 0.40))
    for s in (-1, 1):
        p.box("ring_frame2", at(x + 0.8, s * 4.36, 0.0), (1.65, 0.13, 0.40))
    x1 = BAND * math.sin(math.radians(15))
    for y in STRIPS:
        c = Vector(((x + x1) / 2, y, (depth(x) + depth(x1)) / 2))
        p.box("ring_band", at(*c, -math.degrees(math.atan2(depth(x1) - depth(x), x1 - x))), (x1 - x + 0.05, 0.64, BAND_FAR))
    return p.done()


def blind():
    """One breadth of it with its curtains. It has no thickness: the shader makes the back of it foil."""
    p = Far("FarBlind")
    nu, nv = 5, 6

    def spot_(i, j):
        u = PANEL * (i / nu - 0.5)
        if 0 <= j <= nv:
            v = WIDE * 0.985 * (j / nv - 0.5)
            y, into = drawn(u, v, 1)
            return Vector((u, OFF + 0.02 + y, v - math.copysign(into, v)))
        q = spot_(i, 0 if j < 0 else nv)
        return q + Vector((0, -0.24, 0.02 * math.sin(u * 5) * (1 if j > 0 else -1)))
    for i in range(nu):
        for j in range(-1, nv + 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            c3 = [spot_(*q) for q in c]
            way = Vector((0, 9, 0)) if 0 <= j < nv else Vector((0, 0, -9 if j < 0 else 9))
            p.face(c3, "ring_cloth", [(CLOTH + PANEL * a / nu, WIDE * b / nv) for a, b in c], to=sum(c3, Vector()) / 4 + way)
    p.stick("ring_alu", (PANEL / 2, OFF - 0.035, -RAIL), (PANEL / 2, OFF - 0.035, RAIL), 0.04, 3)
    return p.done()


def rolled():
    """The roller with no cloth on it to speak of: two cheeks, a shaft, a thin roll. And the bar at the other end of a blind that is out."""
    p = Far("FarRoller")
    for s in (-1, 1):
        for k in range(16):
            a, b = math.tau * k / 16, math.tau * (k + 1) / 16
            for d in (-1, 1):
                z = s * (WIDE / 2 + 0.03) + d * 0.02
                c = [Vector((0, 0, z)), Vector((1.22 * math.cos(a), 1.22 * math.sin(a), z)), Vector((1.22 * math.cos(b), 1.22 * math.sin(b), z))]
                p.face(c, "ring_alu", to=sum(c, Vector()) / 3 + Vector((0, 0, d)))
    p.stick("ring_cloth", (0, 0, -WIDE / 2), (0, 0, WIDE / 2), 0.36, 10)
    return p.done()


def full():
    p = Far("FarRoll")
    p.stick("ring_cloth", (0, 0, -WIDE / 2), (0, 0, WIDE / 2), 1.08, 20)
    return p.done()


def walk():
    """The walk along the twelfth, whole, from its own middle: up is up."""
    p = Far("FarWalk")
    p.box("ring_deck", at(0, -0.06, 0), (84, 0.12, 2.2))
    for z in (-1.08, 1.08):
        p.box("ring_frame", at(0, -0.06, z), (84, 0.30, 0.06))
    p.stick("ring_red", (-42, 1.0, -1.0), (-38.2, 1.0, -1.0), 0.026)
    p.stick("ring_red", (-35.8, 1.0, -1.0), (42, 1.0, -1.0), 0.026)
    for k in range(42):
        x = -41 + 2 * k
        if abs(x + 37) > 0.9:
            p.stick("ring_frame", (x, -0.1, -1.03), (x, 1.0, -1.0), 0.022, 3)
    for x in (-41.6, 41.6):
        for y in (0.16, 1.02, 1.76):
            p.stick("ring_frame", (x, y, -1.02), (x, y, 1.02), 0.03, 3)
        for k in range(6):
            p.stick("ring_frame", (x, 0, -1.02 + 2.04 * k / 5), (x, 1.76, -1.02 + 2.04 * k / 5), 0.03, 3)
    return p.done()


def bar():
    p = Far("FarBar")
    p.stick("ring_frame", (0, -0.78, 1.21), (0, 6.49, 7.17), 0.12, 6)
    p.box("ring_iron", at(0, 0, 0), (0.16, 1.5, 1.5))
    p.stick("ring_frame", (0.1, 0, 0.6), (0, -0.7, 1.3), 0.08)
    return p.done()


def stone(form, seed, fine=1):
    """The five of tools/blender/ring.py. `fine`: 2 for one that stands in for its near one, 1 for one that is never seen from near."""
    p, q = Far(("FarStone" if fine == 1 else "Lump") + form), random.Random(seed)
    flats = [(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(0.33, 0.43)) for _ in range(FORMS[form][1])] + [(Vector((0, 0.25, 1)).normalized(), 0.36)]
    made = bmesh.ops.create_icosphere(p.bm, subdivisions=fine, radius=0.5)
    push = Vector((seed * 3.3, seed * 1.9, 0))
    for v in made["verts"]:
        c = v.co * (1.03 + 0.24 * noise.noise(v.co * 1.7 + push))
        for n, d in flats:
            c -= n * max(0.0, c.dot(n) - d) * 0.9
        v.co = formed(c, form)
    for f in p.bm.faces:
        f.smooth = True
        for l in f.loops:
            l[p.paint] = (*SKINS[FORMS[form][4]]["colour"], 1.0)
    p.bm.normal_update()
    return p.done(False, 38)  # at this size a stone has no edges but its worst


def speck():
    """A stone as it is from the ship: a dot with a lit side."""
    p = Far("SpeckStone")
    c = [Vector(v) * 0.54 for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
    for k in range(4):
        for z in (-0.5, 0.5):
            q = [c[k], c[(k + 1) % 4], Vector((0, 0, z))]
            p.face(q, "ring_stone2", to=sum(q, Vector()) * 3)
    return p.done(False)


def girder():
    p = Far("FarGirder")
    long, r = 7.5, 0.34
    cs = [Vector((0, r * math.cos(a), r * math.sin(a))) for a in (math.radians(90), math.radians(210), math.radians(330))]
    for j, c in enumerate(cs):
        p.stick("ring_frame", c - Vector((long / 2, 0, 0)), c + Vector((long / 2, 0, 0)), 0.030, 3)
        for k in range(4):
            a, b = cs[j], cs[(j + 1) % 3]
            p.stick("ring_frame", a + Vector((-long / 2 + long * k / 4, 0, 0)), b + Vector((-long / 2 + long * (k + 0.5) / 4, 0, 0)), 0.013, 3)
    return p.done()


def house():
    """The weigh house, at its own nought: its frame outside it, posts and beams, and between those bays that are not all of one cloth; a window, a door,
    a porch, a keel, what stands on its roof, and what it hangs by. No shadow is drawn so far off, so what keeps the sun off what is worked out here,
    once: see `shaded`. Where everything is, and how big, is ring_guard.py's."""
    p, q = Far("FarHouse"), random.Random(8)
    quilt, quilt2, quilt3, plate, steel, steel2 = "hu_quilt", "ring_quilt", "hu_quilt3", "ring_plate", "hu_frame", "hu_frame2"
    # Row by row from the foot, as MillRingLook.WALLS has them; a number after it is how many bays it goes over.
    walls = {
        "front": ((quilt2, 1, .72), None, None, (plate, 1, .52), (quilt2, 1, .74)), "front2": ((plate, 1, .80), (quilt2, 1, .92), (plate, 1, .78), None, None), "front3": ((quilt2, 1, .94), (quilt2, 1, .98), (quilt, 2, .96), None, (quilt2, 1, .95)),
        "left": ((plate, 1, .62), (plate, 1, .62), (quilt2, 2, .92), None, (plate, 1, .70)), "left2": ((quilt, 2, .92), None, (plate, 1, .74), (quilt2, 1, .90), (quilt2, 1, .84)), "left3": ((quilt2, 1, .92), (quilt, 2, .96), None, (quilt2, 1, .90), (plate, 1, .78)),
        "back": ((quilt2, 2, .90), None, (plate, 1, .62), (quilt2, 1, .84), (quilt2, 1, .88)), "back2": (None,) * 5, "back3": ((quilt2, 1, .9), (quilt2, 1, .86), (quilt, 2, .94), None, (quilt2, 1, .88)),
        "right": ((quilt2, 1, .9), (plate, 1, .70), (plate, 1, .62), (plate, 1, .62), (quilt2, 1, .88)), "right2": ((quilt, 2, .92), None, (quilt2, 1, .92), (plate, 1, .74), (quilt2, 1, .84)), "right3": ((plate, 1, .78), (quilt2, 2, .94), None, (quilt2, 1, .92), (quilt2, 1, .9))}
    p.box("ring_core", at(0, 7.15, 0), (14.6, 15.0, 16.6))
    for side, w, long in (("front", at(0, 0, -8.3, 180), 14.6), ("back", at(0, 0, 8.3), 14.6), ("left", at(-7.3, 0, 0, -90), 16.6), ("right", at(7.3, 0, 0, 90), 16.6)):
        for j, row in enumerate((side, side + "2", side + "3")):
            for i, bay_ in enumerate(walls[row]):
                if not bay_:
                    continue
                mat, over, tone = bay_
                x, y = (-2.5 + i + over / 2) * long / 5, -0.4 + 5.03 * (j + 0.5)
                if mat == plate:
                    p.box(mat, w @ at(x, y, 0.03), (long / 5 - 0.14, 4.9, 0.06), tone)
                    for k in (-0.82, 0.02, 0.86):
                        p.box(mat, w @ at(x + k, y, 0.07), (0.16, 4.4, 0.05), tone * 1.12)
                else:  # tied down in squares
                    nx, ny = 3 * over, 6
                    for a in range(nx):
                        for b in range(ny):
                            tw, th = (over * long / 5 - 0.14) / nx, 4.9 / ny
                            p.pillow(mat, w @ at(x + (a - (nx - 1) / 2) * tw, y + (b - (ny - 1) / 2) * th, 0.02), tw, th, 0.11, tone * q.uniform(0.96, 1.05), n=2, dark=0.86)
    # What let go: the wall behind it, and the quilt off that, rolled out at both its upper corners. Its left is towards +x, for one looks at it from outside.
    w, cx, cy = at(0, 0, -8.3, 180), 4.38, 7.145
    p.box("hu_wall", w @ at(cx, cy, 0.01), (5.7, 4.9, 0.03), 0.9)
    nx, ny = 10, 9

    def lies(i, j):
        u, v = i / nx, j / ny
        x, y = (u - 0.5) * 5.68, (v - 0.5) * 4.89
        z = 0.10 + 0.40 * math.sin(math.pi * u) ** 0.7 * math.sin(math.pi * v ** 0.75) * (0.75 + 0.35 * math.sin(i * 2.1))
        for sx, far in ((1, 2.35), (-1, 1.45)):
            d = (sx * x + y - (2.84 + 2.445 - far)) * 0.7071
            if d > 0:
                a = min(d / 0.40, 2.0)
                r = 0.40 * math.sin(a) + (d - a * 0.40) * math.cos(a) - d
                x, y, z = x + sx * 0.7071 * r, y + 0.7071 * r, z + 0.40 * (1 - math.cos(a)) + (d - a * 0.40) * math.sin(a)
        return w @ Vector((cx + x, cy + y, z))
    grid = [[lies(i, j) for i in range(nx + 1)] for j in range(ny + 1)]
    for back in (False, True):
        for j in range(ny):
            for i in range(nx):
                c = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
                p.face(c[::-1] if back else c, "hu_foil" if back else quilt, tint=0.8 if back else 0.98)
    # Its frame.
    m = (DEEP - IN) / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 7.3, sz * 8.3
            p.box(steel, at(x + sx * (m - 0.05), (FOOT + HEAD) / 2, z + sz * (m - 0.05)), (DEEP + IN - 0.12, HEAD - FOOT, DEEP + IN - 0.12), 0.72)
            for a, b in ((DEEP - 0.045, DEEP - 0.045), (DEEP - 0.045, -IN + 0.02), (-IN + 0.02, DEEP - 0.045)):
                p.box(steel, at(x + sx * a, (FOOT + HEAD) / 2, z + sz * b), (0.09, HEAD - FOOT, 0.09), 1.15)
            for y in (4.85, 10.0):
                p.box(steel2, at(x + sx * m, y, z + sz * m), (DEEP + IN + 0.03, 0.62, DEEP + IN + 0.03), 1.2)
            for y in (FOOT - 0.02, HEAD + 0.02):
                p.box(steel2, at(x + sx * m, y, z + sz * m), (0.74, 0.05, 0.74), 1.2)
    for w, long in ((at(0, 0, -8.3, 180), 14.36), (at(0, 0, 8.3), 14.36), (at(-7.3, 0, 0, -90), 16.36), (at(7.3, 0, 0, 90), 16.36)):
        for y in (HEAD - 0.5, -1.86):
            p.box(steel, w @ at(0, y + 0.25, 0.03), (long, 0.46, 0.05), 0.72)
            for e in (0.02, 0.48):
                p.box(steel, w @ at(0, y + e, 0.14), (long, 0.05, 0.28), 1.15)
        for y in (4.63, 9.66)[(1 if long < 15 else 0):]:
            p.box(steel, w @ at(0, y, 0.10), (long, 0.11, 0.14), 1.1)
    # The door: a dark hole in a plate, and the leaf that has stood open.
    p.box(plate, at(1.46, 2.1, -8.33), (5.7, 4.9, 0.06), 0.8)
    p.box("ring_core", at(0, 1.25, -8.40), (2.0, 2.5, 0.06), 0.3)
    for x in (-1.05, 1.05):
        p.box("ring_frame", at(x, 1.2, -8.36), (0.16, 2.6, 0.12), 1.2)
    p.box(plate, at(1.95, 1.25, -8.42), (1.8, 2.3, 0.10), 0.95)
    # The shutter, wrung.
    x0, x1, high, out, _, _ = HOOD
    n = 6
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        for m_ in range(4):
            if (k, m_) == (0, 2):
                continue  # the slats that were torn out
            t, u = m_ / 4, (m_ + 0.94) / 4
            c = [Vector((x, high + lift - hangs(x) * v, -8.33 - out * v)) for x, v, lift in ((a, t, 0), (b, t, 0), (b, u, 0), (a, u, 0))]
            p.face([v + Vector((0, 0.03, 0)) for v in c], "hu_slat", to=c[0] + Vector((0, 50, 0)), tint=1.0 - 0.06 * (m_ % 2))
            p.face([v - Vector((0, 0.05, 0)) for v in c], "hu_slat", to=c[0] - Vector((0, 50, 0)), tint=0.4)
        p.stick(steel, (a, high - hangs(a) - 0.05, -8.33 - out), (b, high - hangs(b) - 0.05, -8.33 - out), 0.06, 6)
    for x in (x0 + 0.06, -4.1, -1.62, 1.55, x1 - 0.06):
        p.stick(steel, (x, high - 0.10, -8.35), (x, high - hangs(x) - 0.10, -8.33 - out), 0.06)
    for x, foot in ((x1 - 0.06, 3.30), (-1.62, 3.42), (x0 + 0.06, 3.05)):
        p.stick(steel2, (x, foot, -8.43), (x, high - hangs(x) * 0.6 - 0.18, -8.33 - out * 0.6), 0.05)
    p.box(steel, at((x0 + x1) / 2, high + 0.1, -8.45), (x1 - x0, 0.30, 0.25))
    p.stick("hu_web", (-7.45, 8.6, -8.82), (x0 + 0.1, high - hangs(x0), -8.33 - out), 0.035)
    for x in TANKS:
        r, y0, y1, off = TANK
        for a, b, wide in ((y0 - 0.15, y0 + 0.25, 0.80), (y0 + 0.20, y1 - 0.20, 1.0), (y1 - 0.25, y1 + 0.15, 0.80)):
            p.stick("ring_quilt", (x, a, -8.3 - off), (x, b, -8.3 - off), r * wide, 14)
    for y in (5.06, 9.45):
        p.box(plate, at(0, y, 8.32), (14.3, 0.8, 0.10))
    for k in range(5):
        p.box("ring_frame", at(-7.0 + 3.5 * k, 7.35, 8.36), (0.22, 3.7, 0.10))
    p.box(plate, at(0, 9.42, 8.66), (14.3, 0.03, 0.68))
    # The roof, and what is on it.
    for i in range(5):
        for j in range(3):
            p.box((quilt2, "ring_quilt2", plate)[(i * 2 + j) % 3], at((i - 2) * 2.92, 14.76, (j - 1) * 5.5), (2.8, 0.10, 5.36), 0.92)
    r, a, b, y, zs = OXYGEN
    for z in zs:
        for u, v, wide in ((a - 0.02, a + 0.30, 0.78), (a + 0.25, b - 0.25, 1.0), (b - 0.30, b + 0.02, 0.78)):
            p.stick("hu_tank", (u, y, z), (v, y, z), r * wide, 14)
        for x in (a + 0.75, b - 0.75):
            p.box(steel, at(x, ROOF + 0.25, z), (0.08, 0.5, 1.1))
    cx, za, zb, ya, yb = COLD
    for k in range(4):
        long = (zb - za) / 4
        p.box("hu_cold", at(cx, (ya + yb) / 2, za + long * (k + 0.5), 0, 0, 4 if k == 2 else 0), (0.06, yb - ya, long - 0.05), 0.95)
    for k in range(4):
        z = za + (zb - za) * k / 3
        p.stick(steel, (cx, ROOF, z), (cx, yb, z), 0.035)
        for s_ in (-1, 1):
            p.stick(steel2, (cx + s_ * 0.43, ROOF, z), (cx, ya + 1.05, z), 0.03)
    x, z, many, apart, r, high = LOCK_GAS
    for k in range(many + 1):
        if k != 3:
            p.stick("hu_gas2" if k == 1 else "hu_gas", (x + k * apart, ROOF + 0.1, z), (x + k * apart, ROOF + high, z), r, 8)
    for y in (0.55, 1.30):
        p.box(steel, at(x + many * apart / 2, ROOF + y, z + r + 0.04), (many * apart + 0.6, 0.09, 0.05))
    x, z, high, r = AERIAL
    p.stick(steel, (x, ROOF, z), (x, ROOF + high, z), r, 8)
    for b in ((-7.0, ROOF + 0.26, -1.9), (-7.0, ROOF + 0.26, 3.6)):
        p.stick("hu_line", (x, ROOF + high - 0.35, z), b, 0.02)
    # The porch: an open floor, dark with what is under it, in a frame that catches the sun all round.
    p.box("hu_grate", at(-4.0, -0.03, -9.85), (11.1, 0.03, 3.0), 0.42)
    p.box("hu_grate", at(-8.47, -0.03, -3.15), (2.2, 0.03, 10.2), 0.42)
    for x, z, long, d in ((0.12, -8.98, 2.66, 1.24), (-8.42, -10.62, 2.10, 1.16)):
        p.box("hu_tread", at(x, 0.0, z), (long, 0.02, d))
    for a, b in (((1.6, -8.33), (1.6, -11.4)), ((1.6, -11.4), (-4.45, -11.4)), ((-4.45, -11.4), (-6.35, -11.4)), ((-6.35, -11.4), (-9.6, -11.4)), ((-9.6, -11.4), (-9.6, 2.0)), ((-9.6, 2.0), (-7.33, 2.0))):
        wide = math.hypot(b[0] - a[0], b[1] - a[1])
        p.box("hu_new" if a[0] == -4.45 else steel, at((a[0] + b[0]) / 2, -0.052, (a[1] + b[1]) / 2), (wide if a[1] == b[1] else 0.06, 0.255, 0.06 if a[1] == b[1] else wide), 1.1)
    for x in (-7.49, -3.1, 1.15):
        p.box(steel, at(x, -0.21, -9.85), (0.10, 0.14, 3.0))
        p.stick(steel, (x, -0.31, -11.02), (x, -1.50, -8.63), 0.062, 6)
    for z in (-3.4, 1.55):
        p.box(steel, at(-8.45, -0.21, z), (2.2, 0.14, 0.10))
        p.stick(steel, (-9.22, -0.31, z), (-7.63, -1.50, z), 0.062, 6)
    p.stick(steel, (-9.0, 0, -10.2), (-9.0, 1.5, -10.2), 0.06, 6)
    p.box("ring_keel", at(0, -0.46, 0), (14.9, 0.12, 16.9))
    for x in (-5.2, 5.2):
        p.box("ring_frame2", at(x, -1.2, 0), (0.5, 1.36, 17.2))
    for i in range(3):
        for j in range(5):
            p.stick("ring_keel", (-3.3 + 3.3 * i, -0.52, -6.5 + 3.25 * j), (-3.3 + 3.3 * i, -1.1, -6.5 + 3.25 * j), 1.4, 10)
    # What it hangs by: a shoe on the roof's beam at either side with the ring's beam in it, bars from that to the heads of the posts, and at either end of
    # the ring's beam a plate and a drum for the stay.
    for s_ in (-1, 1):
        for z in (BEAM_Z - 0.92, BEAM_Z + 0.92):
            p.box(steel, at(s_ * SHOES, 15.80, z), (0.56, 1.52, 0.08), 1.2)
        p.box(steel2, at(s_ * SHOES, 16.60, BEAM_Z), (0.44, 0.09, 2.04), 1.3)
        p.box(steel2, at(s_ * SHOES, HEAD + 0.02, BEAM_Z), (0.62, 0.06, 2.70), 1.3)
        for a, b in ((BEAM_Z - 0.98, -8.49), (BEAM_Z + 0.98, 8.49)):
            p.stick(steel, (s_ * SHOES, 16.33, a), (s_ * SHOES, HEAD + 0.20, b), 0.075)
    for x, s_ in ((-16.5, -1), (28.5, 1)):
        p.box("ring_frame2", at(x + s_ * 0.05, 15.6, 5.5), (0.10, 2.1, 2.0), 1.5)
        p.stick("ring_frame", (x + s_ * 0.1, 15.6, 5.5), (x + s_ * 0.95, 15.6, 5.5), 0.46, 10)
        p.box("ring_frame2", at(x + s_ * 0.88, 15.6, 5.5), (0.10, 1.24, 1.24), 1.5)
    shaded(p)
    # The lamp by the wire, and what it lies on: that wall, the post, and the floor under it.
    here, to = Vector(LAMP[0]), (Vector(LAMP[1]) - Vector(LAMP[0])).normalized()
    p.bm.normal_update()
    for f in p.bm.faces:
        for l in f.loops:
            d = l.vert.co - here
            far = d.length
            falls = max(0.0, -f.normal.dot(d) / max(far, 0.1)) * max(0.0, min(1.0, (d.dot(to) / max(far, 0.1) - 0.37) / 0.25)) / (1.0 + far * far * 0.10)
            if falls > 0.01 and far < 13.0 and l.vert.co.x < -7.2:
                l[p.paint] = (*(min(1.0, v * (1.0 + g * falls)) for v, g in zip(l[p.paint][:3], (9.0, 7.5, 5.5))), 1.0)
    p.box((1.0, 0.9, 0.7), at(*(here + to * 0.02)), (0.2, 0.12, 0.2))
    return p.done()


SUN_WAY = Vector((0.225, 0.613, -0.757)).normalized()  # toward it, as the place has it: the same as in kit/ring_far.gdshader


def shaded(p, cell=0.55):
    """What another part of it keeps the sun from is painted dark. Its faces are cut small first, for that is said at their corners."""
    for _ in range(6):
        long = [e for e in p.bm.edges if e.calc_length() > cell]
        if not long:
            break
        bmesh.ops.subdivide_edges(p.bm, edges=long, cuts=1, use_grid_fill=True)
    p.bm.normal_update()
    tree = BVHTree.FromBMesh(p.bm)
    for f in p.bm.faces:
        if f.normal.dot(SUN_WAY) < 0.02:
            continue
        mid = f.calc_center_median()
        for l in f.loops:
            from_ = l.vert.co.lerp(mid, 0.12) + f.normal * 0.03
            if tree.ray_cast(from_, SUN_WAY, 40.0)[0] is not None:
                l[p.paint] = (*(v * 0.05 for v in l[p.paint][:3]), 1.0)


def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bay(), middle(), [girth(k) for k in range(3)], end(), blind(), rolled(), full(), walk(), bar(), *(stone(f, s, n) for n in (1, 2) for f, s in zip("ABCDE", (1, 2, 3, 5, 8))), girder(), speck(), house()
    path = Path(folder) / "ring_far.glb"
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_apply=True, export_texcoords=True, export_normals=True, export_materials="EXPORT", export_vertex_color="NAME",
                              export_vertex_color_name="Color", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_yup=True, export_animations=False)
    print(f"wrote {path}", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
