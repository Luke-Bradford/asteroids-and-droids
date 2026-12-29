"""The ship's own way of making things: details every machine, wall and droid shares.

House style. Forms are soft and heavy: big corner radii, rolled edges, nothing thinner than a
finger unless it is a wire. A body is built in layers: a dark core, painted shells over it with
an even gap between them, then handles, clamps and hoses. Fixings sit in recesses. Red is for
hands. Nothing is a plain box.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from shapes import Piece, aim, at  # noqa: E402

FACE = 90  # pitch that turns a lathe's y to face +z


def rounded(w, h, r, n=7):
    """The outline of a w by h panel with its corners rounded to r. One r, or four from top right round to bottom right."""
    rs = (r,) * 4 if isinstance(r, (int, float)) else r
    out = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        q = max(0.001, min(rs[k], w / 2 - 0.001, h / 2 - 0.001))
        out += [(sx * (w / 2 - q) + q * math.cos(math.pi / 2 * (k + t / n)), sy * (h / 2 - q) + q * math.sin(math.pi / 2 * (k + t / n))) for t in range(n + 1)]
    return out


def shell(p, mat, where, size, corner=0.06, soft=0.018):
    """A pressed cover: x by y by z, corners rounded in x and y, the front and back rims rolled."""
    p.slab(mat, where, rounded(size[0], size[1], corner), size[2], soft)


def screws(p, where, places, r=0.009, mat="steel"):
    """Socket screws sunk in dark cups, facing +z of `where`."""
    for x, y in places:
        w = where @ at(x, y, 0, 0, FACE)
        p.lathe("shadow", w, [(r * 1.9, -0.001), (r * 1.9, 0.0008), (0, 0.0008)], 14)
        p.lathe(mat, w, [(r, 0), (r, r * 0.5), (r * 0.8, r * 0.7), (r * 0.5, r * 0.7), (r * 0.42, r * 0.2), (0, r * 0.2)], 12)


def hatch(p, mat, where, w, h, corner=0.03, gap=0.008, lift=0.012, handle=None, fixings=True):
    """A cover let into a surface at `where`, facing +z: a dark seam all round, a lifted panel, screws at the corners.
    handle: None, "bar" (a grab bar across the top) or "latch" (two turn catches at the sides)."""
    shell(p, "shadow", where @ at(0, 0, 0.0005), (w + gap * 2, h + gap * 2, 0.003), corner + gap, 0)
    shell(p, mat, where @ at(0, 0, lift / 2), (w, h, lift), corner, lift * 0.42)
    top = where @ at(0, 0, lift)
    if fixings:
        d = max(0.022, corner * 0.8)
        screws(p, top, [(sx * (w / 2 - d), sy * (h / 2 - d)) for sx in (-1, 1) for sy in (-1, 1)])
    if handle == "bar":
        grab(p, top @ at(0, h / 2 - max(0.06, h * 0.16), 0), min(0.26, w * 0.5))
    if handle == "latch":
        for s in (-1, 1):
            latch(p, top @ at(s * (w / 2 - 0.035), 0, 0, 0, 0, 90))


def grab(p, where, wide=0.2, out=0.045, r=0.010, mat="steel"):
    """A handle to pull on, across x, standing out along z, on two round feet."""
    x = wide / 2
    p.pipe(mat, [where @ Vector(q) for q in ((-x, 0, 0), (-x, 0, out), (x, 0, out), (x, 0, 0))], r, out * 0.6, 10)
    for s in (-x, x):
        p.lathe(mat, where @ at(s, 0, 0, 0, FACE), [(r * 2.1, 0), (r * 2.1, 0.004), (r * 1.1, 0.010)], 14)


def latch(p, where, mat="steel"):
    """A turn catch: a thumb piece on a round boss."""
    p.lathe(mat, where @ at(0, 0, 0, 0, FACE), [(0.019, 0), (0.019, 0.006), (0.014, 0.010), (0, 0.010)], 18, 0.002)
    p.box("red", where @ at(0, 0, 0.014), (0.046, 0.013, 0.010), 0.004)


def louvres(p, where, w, h, n=6, mat="liner_dark"):
    """A vent: a dark hole with angled blades and a rolled frame."""
    shell(p, "shadow", where @ at(0, 0, 0.001), (w, h, 0.004), min(w, h) * 0.12, 0)
    for k in range(n):
        p.box(mat, where @ at(0, h * (0.5 - (k + 0.5) / n), 0.007, 0, 32), (w * 0.94, h / n * 0.74, 0.004), 0.0015)
    x, y, r = w / 2, h / 2, min(w, h) * 0.14
    line = [where @ Vector((a, b, 0.006)) for a, b in rounded(w, h, r, 4)]
    p.pipe(mat, line + line[:1], 0.007, 0.0, 8)


def hose(p, points, r=0.022, mat="rubber", rib=True, ends="steel", bend=None):
    """A flexible hose with close ribs and a crimped ferrule and nut at each end."""
    pts = [Vector(q) for q in points]
    p.pipe(mat, pts, r, r * 5 if bend is None else bend, 14)
    for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        w = aim(a, a + (b - a).normalized() * 0.02)
        p.lathe(ends, w, [(0, -0.012), (r * 1.5, -0.012), (r * 1.5, r * 0.7), (r * 1.2, r * 0.9), (r * 1.25, r * 3.0), (r * 1.02, r * 3.3)], 16, 0.002)
    if rib:
        for a, b in zip(pts, pts[1:]):
            long = (b - a).length
            lead = r * 5.5
            n = int((long - lead * 2) / (r * 1.3))
            for k in range(max(0, n)):
                c = a.lerp(b, (lead + k * r * 1.3) / long)
                p.lathe(mat, aim(c, c + (b - a).normalized() * 0.01), [(r * 0.98, -r * 0.32), (r * 1.16, 0), (r * 0.98, r * 0.32)], 14)


def clamp(p, where, r, wide=0.03, mat="steel"):
    """A band clamp round something of radius r lying along y, with its bolt standing out along x."""
    p.lathe(mat, where, [(r, -wide / 2), (r + 0.007, -wide / 2), (r + 0.007, wide / 2), (r, wide / 2)], 28, 0.002)
    p.box(mat, where @ at(r + 0.016, 0, 0), (0.026, wide * 0.8, 0.028), 0.004)
    p.lathe("steel", where @ at(r + 0.018, 0, -0.026, 0, FACE), [(0, 0), (0.007, 0), (0.007, 0.052), (0, 0.052)], 8)


def bumper(p, where, wide, r=0.03, mat="rubber"):
    """A rubber buffer along x to keep things from knocking a corner."""
    p.lathe(mat, where @ at(0, 0, 0, 0, 0, 90), [(0, -wide / 2), (r * 0.7, -wide / 2), (r, -wide / 2 + r * 0.5), (r, wide / 2 - r * 0.5), (r * 0.7, wide / 2), (0, wide / 2)], 20)


def gauge(p, where, r=0.07):
    """A round dial facing up `where`'s y: a deep rolled bezel, a pale face, marks and a needle."""
    p.lathe("steel", where, [(0, 0), (r, 0), (r * 1.06, r * 0.18), (r * 1.06, r * 0.42), (r * 0.98, r * 0.56), (r * 0.86, r * 0.52), (r * 0.84, r * 0.34), (0, r * 0.34)], 32)
    p.lathe("ceramic", where, [(r * 0.83, r * 0.36), (0, r * 0.36)], 32)
    for k in range(9):
        a = math.radians(-120 + k * 30)
        p.box("shadow", where @ at(r * 0.66 * math.sin(a), r * 0.375, -r * 0.66 * math.cos(a), -math.degrees(a)), (r * 0.05, r * 0.02, r * 0.17), 0)
    p.box("red", where @ at(r * 0.12, r * 0.40, -r * 0.22, -28), (r * 0.05, r * 0.02, r * 0.72), 0)


# --- big shapes: walls, floors and heavy machines --------------------------------------------

def soften(outline, r, n=4):
    """Any outline with each corner rounded to about r. One r, or one to each corner."""
    pts, out = [Vector((x, y)) for x, y in outline], []
    rs = [r] * len(pts) if isinstance(r, (int, float)) else r
    for k, q in enumerate(pts):
        a, b = pts[k - 1], pts[(k + 1) % len(pts)]
        d = min(rs[k], (a - q).length * 0.48, (b - q).length * 0.48)
        s, e = q + (a - q).normalized() * d, q + (b - q).normalized() * d
        out += [tuple(s.lerp(q, t / n).lerp(q.lerp(e, t / n), t / n)) for t in range(n + 1)] if d > 0.001 else [(q.x, q.y)]
    return out


def octagon(w, h, cut=0.2, r=0.06, n=3):
    """The house shape for a plate: a w by h rectangle, corners cut off, and what is left of them rounded."""
    x, y, c = w / 2, h / 2, min(cut, w * 0.4, h * 0.4)
    return soften([(x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c)], r, n)


def squared(w, h, cut=0.2, r=0.06):
    """What the mill hall's machines are cut to: a w by h rectangle with its corners just rounded, as a press or a flame leaves them. It takes
    the same four numbers as `octagon`, which it was put in place of there."""
    return rounded(w, h, min(0.045, cut * 0.35), 4)


def moved(outline, x, y):
    return [(a + x, b + y) for a, b in outline]


def moulded(p, mat, where, outline, depth, openings=(), soft=0.014):
    """A plate `depth` thick along z with openings of any outline cut right through, every rim rolled."""
    tmp, loops, sides = bmesh.new(), [], []
    for ring in [outline, *openings]:
        vs = [tmp.verts.new((x, y, 0)) for x, y in ring]
        loops += [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        sides.append(vs)
    bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=True, edges=loops, normal=(0, 0, 1))
    up, front, back, made = Vector((0, 0, depth / 2)), {}, {}, []
    for v in tmp.verts:
        front[v], back[v] = p.bm.verts.new(where @ (v.co + up)), p.bm.verts.new(where @ (v.co - up))
    for f in tmp.faces:
        vs = f.verts[:] if f.normal.z > 0 else f.verts[::-1]
        made += [p.bm.faces.new([front[v] for v in vs]), p.bm.faces.new([back[v] for v in reversed(vs)])]
    for vs in sides:
        for a, b in zip(vs, vs[1:] + vs[:1]):
            made.append(p.bm.faces.new([front[a], back[a], back[b], front[b]]))
    tmp.free()
    p._finish(made, mat, min(soft, depth * 0.45), "edge", sharp=40.0)


def lofted(p, mat, rows, ring=True, faces_to=None):
    """A skin over rows of points, each row the same count. ring: every row closes on itself. An open
    sheet must say which point it faces."""
    slot, vs = p._slot(mat), [[p.bm.verts.new(q) for q in row] for row in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a) if ring else len(a) - 1):
            j = (i + 1) % len(a)
            f = p.bm.faces.new([a[i], a[j], b[j], b[i]])
            f.material_index, f.smooth = slot, True
            if faces_to is not None:
                p.inward.append((f, Vector(faces_to)))
    if ring and faces_to is None:
        for row in (vs[0], vs[-1]):
            f = p.bm.faces.new(row)
            f.material_index, f.smooth = slot, True


def bend(p, draw, to, every=0.0, mirror=False):
    """Whatever solid shapes draw() makes, moved point by point through to(point). every: first cut across x this fine, so they can curve.
    mirror: to() turns left into right, so every face has to be turned back to look outwards."""
    whole, p.bm = p.bm, bmesh.new()
    draw()
    if every > 0:
        low, high = min(v.co.x for v in p.bm.verts), max(v.co.x for v in p.bm.verts)
        n = int((high - low) / every)
        for k in range(1, n + 1):
            bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=1e-4, plane_co=(low + (high - low) * k / (n + 1), 0, 0), plane_no=(1, 0, 0))
    for v in p.bm.verts:
        v.co = to(v.co)
    if mirror:
        bmesh.ops.reverse_faces(p.bm, faces=p.bm.faces[:], flip_multires=False)
    me = bpy.data.meshes.new("bent")
    p.bm.to_mesh(me)
    p.bm.free()
    p.bm = whole
    p.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def onto(p, corners, draw):
    """draw(w, h) works on a flat sheet round 0, 0, with z standing out of it; it is then laid over the four
    corners: a to b along the bottom, d to c along the top, facing the side they run anticlockwise from."""
    a, b, c, d = (Vector(q) for q in corners)
    w, h = max((b - a).length, (c - d).length), ((d - a).length + (c - b).length) / 2

    def to(q):
        u, v = q.x / w + 0.5, q.y / h + 0.5
        across, up = (b - a).lerp(c - d, v), (d - a).lerp(c - b, u)
        return a.lerp(b, u).lerp(d.lerp(c, u), v) + across.cross(up).normalized() * q.z
    bend(p, lambda: draw(w, h), to)


def bolt_head(p, where, r=0.03, mat="steel", sides=9):
    """A domed nut on its washer, standing along y. Cheap enough to use by the hundred."""
    p.lathe(mat, where, [(r * 1.7, -0.002), (r * 1.62, r * 0.28), (r * 1.05, r * 0.36), (r * 0.86, r * 1.08), (0, r * 1.38)], sides)


def sunk(p, where, places, r=0.03, mat="steel"):
    """Big flush fixings on a plate facing +z of `where`: a dark ring round a low dome."""
    for x, y in places:
        w = where @ at(x, y, 0, 0, FACE)
        p.lathe("shadow", w, [(r * 1.7, -0.001), (r * 1.7, 0.0015), (0, 0.0015)], 11)
        p.lathe(mat, w, [(r * 1.2, 0.001), (r * 0.95, r * 0.36), (0, r * 0.48)], 9)


def hoop(p, mat, where, r, thick, sides=24, n=8):
    """A round bar bent into a ring about `where`'s y."""
    p.lathe(mat, where, [(r + thick * math.cos(k * math.tau / n), thick * math.sin(k * math.tau / n)) for k in range(n + 1)], sides)


def eye(p, where, r=0.09, mat="steel"):
    """A lifting eye standing along y: a fat ring on a collar. The ring lies across x."""
    p.lathe(mat, where, [(r * 0.95, 0), (r * 0.95, r * 0.25), (r * 0.6, r * 0.4), (r * 0.5, r * 0.8), (0, r * 0.8)], 16)
    hoop(p, mat, where @ at(0, r * 1.6, 0, 0, 90), r * 0.95, r * 0.3, 16)


def handrail(p, points, r=0.045, mat="line"):
    """A rail a big hand closes on, with round ends."""
    pts = [Vector(q) for q in points]
    p.pipe(mat, pts, r, r * 3, 24)
    for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        p.lathe(mat, aim(a, a + (a - b).normalized() * 0.01), [(r, -0.008), (r * 0.8, r * 0.5), (0, r * 0.75)], 17)


def vent(p, where, w, h, n=4, mat="liner_dark"):
    """A big vent facing +z: a rolled frame, a dark hole, and few fat blades."""
    moulded(p, mat, where @ at(0, 0, 0.03), rounded(w, h, min(w, h) * 0.18, 4), 0.06, [rounded(w - 0.12, h - 0.12, min(w, h) * 0.12, 4)], 0.02)
    shell(p, "shadow", where @ at(0, 0, 0.0085), (w - 0.06, h - 0.06, 0.008), min(w, h) * 0.12, 0)
    for k in range(n):
        p.box(mat, where @ at(0, (h - 0.12) * (0.5 - (k + 0.5) / n), 0.03, 0, 38), (w - 0.10, (h - 0.12) / n * 0.72, 0.022), 0.009)


# --- soft bodies: forms drawn through outlines -------------------------------------------------

def up(x=0.0, y=0.0, z=0.0, yaw=0.0):
    """A place whose +z points at the ceiling: for a body drawn from the floor up. Its x stays x; its y runs to -z."""
    return at(x, y, z, yaw, -90)


class Painted(Piece):
    """A Piece whose paint rubs off only where a hand or a boot would find an edge. The plain Piece counts every
    turn of a thin pipe as an edge, and lets the wear of a sharp corner run right across the flat beside it."""

    def __init__(self, name, coat=None):
        super().__init__(name, coat)
        self.bm.verts.layers.float.new("plain")

    def smooth_from(self, first):
        """Everything made since the `first`th point is one long curve: no edges on it."""
        plain = self.bm.verts.layers.float["plain"]
        for v in list(self.bm.verts)[first:]:
            v[plain] = 1.0

    def pipe(self, mat, points, r, bend=None, sides=14):
        n = len(self.bm.verts)
        if bend == 0 and len(points) > 2:  # points close together already make the curve: one ring each is enough
            pts, side, rings = [Vector(q) for q in points], None, []
            for k, c in enumerate(pts):
                way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
                side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if side is None else side
                side = (side - way * side.dot(way)).normalized()
                rings.append([c + (side * math.cos(t * math.tau / sides) + way.cross(side) * math.sin(t * math.tau / sides)) * r for t in range(sides)])
            skin(self, mat, rings, ends=False)
        else:
            super().pipe(mat, points, r, bend, sides)
        self.smooth_from(n)

    def tube(self, *args, **more):
        n = len(self.bm.verts)
        super().tube(*args, **more)
        self.smooth_from(n)

    def lathe(self, mat, where, profile, sides=32, *args, **more):
        fine = 10 if max(r for r, _ in profile) < 0.025 else max(12, int(sides * 0.66))
        super().lathe(mat, where, profile, min(sides, fine), *args, **more)

    def _measure(self):
        super()._measure()
        plain, paint = self.bm.verts.layers.float["plain"], self.bm.verts.layers.float_color["Color"]
        broad = {f: f.calc_area() / max(e.calc_length() for e in f.edges) for f in self.bm.faces}
        for v in self.bm.verts:
            flat = min(1.0, max(0.0, (max((broad[f] for f in v.link_faces), default=0.0) - 0.015) / 0.03))
            c = v[paint]
            v[paint] = (c[0], c[1] * (1 - 0.8 * flat) * (1 - 0.85 * v[plain]), c[2], 1.0)
        self.bm.verts.layers.float.remove(plain)


def skin(p, mat, rings, ends=True, loop=False, smooth=False):
    """A surface stretched over closed outlines, each a list of the same number of points. `smooth`: it is one long
    curve, a hose or a hoop, with no edges to wear."""
    first = len(p.bm.verts)
    vs = [[p.bm.verts.new(q) for q in r] for r in rings]
    faces = []
    for a, b in list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if loop else []):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            faces.append(p.bm.faces.new((a[k], a[j], b[j], b[k])))
    if ends and not loop:
        faces += [p.bm.faces.new(list(reversed(vs[0]))), p.bm.faces.new(vs[-1])]
    p._finish(faces, mat, 0, "edge")
    if smooth and hasattr(p, "smooth_from"):
        p.smooth_from(first)


def tub(p, mat, where, foot, rim, high, thick=0.05, corner=0.08, n=4):
    """Open at the top, cast in one: (x, z) of its foot and of its rim, outside. Its foot at 0. What it holds can be seen, and tipped out."""
    t = min(thick, high * 0.4)
    rows = [(foot[0], foot[1], corner, 0.0), (rim[0], rim[1], corner, high - t * 0.3), (rim[0] - t * 0.4, rim[1] - t * 0.4, corner, high),
            (rim[0] - t * 1.6, rim[1] - t * 1.6, corner, high), (rim[0] - t * 2.0, rim[1] - t * 2.0, corner, high - t * 0.3), (foot[0] - t * 2.0, foot[1] - t * 2.0, corner, t)]
    skin(p, mat, [[(where @ at(x, h, -y)).to_translation() for x, y in rounded(w, d, min(c, w * 0.45, d * 0.45), n)] for w, d, c, h in rows])


def bar(p, mat, where, size, corner=0.02):
    """A solid length of rolled steel, x by y by z, its long edges and its ends well rounded."""
    k = max(range(3), key=lambda a: size[a])
    turn = (at(yaw=90), at(pitch=-90), at())[k]
    w, h = ((size[2], size[1]), (size[0], size[2]), (size[0], size[1]))[k]
    long, r = size[k], min(corner, w * 0.45, h * 0.45)
    loft(p, mat, where @ turn, roll(w, h, r, -long / 2, r * 0.6, 3, True) + roll(w, h, r, long / 2, r * 0.6, 3), n=4)


def broken(p, mat, foot, tip, r, seed, squash=0.45, wall=0.006, inside="shadow", n=26):
    """The end of a pipe that was torn off, not cut: pressed out of round, longer on one side than the other, its lip ragged and bright."""
    foot, tip, q = Vector(foot), Vector(tip), random.Random(seed)
    way = (tip - foot).normalized()
    x = way.orthogonal().normalized()
    x = x * math.cos(seed) + way.cross(x) * math.sin(seed)
    y, long, turn = way.cross(x), (tip - foot).length, q.uniform(0, math.tau)
    rag = [0.45 * math.cos(k * math.tau / n - turn) + 0.30 * math.sin(3 * k * math.tau / n + seed) + q.uniform(-0.16, 0.16) for k in range(n)]
    def ring(t, thin=0.0, back=0.0):
        s = t * t * (3 - 2 * t)
        out = []
        for k in range(n):
            a = k * math.tau / n
            flare = 1 + 0.16 * s * s * math.sin(2 * a + turn)
            u, v = (r * flare * (1 + 0.38 * squash * s) - thin) * math.cos(a), (r * flare * (1 - squash * s) - thin) * math.sin(a)
            out.append(foot + way * (long * t + r * rag[k] * t ** 3 - back) + x * u + y * (v + 0.22 * squash * r * s * math.cos(a) ** 2))
        return out
    skin(p, mat, [ring(t) for t in (0.0, 0.25, 0.5, 0.7, 0.85, 0.95, 1.0)], ends=False, smooth=True)
    skin(p, "steel", [ring(1.0), ring(1.0, wall, 0.001), ring(0.97, wall)], ends=False)
    rows = [ring(0.97, wall), ring(0.7, wall), ring(0.3, wall)]
    skin(p, inside, rows, ends=False)
    p.bm.faces.new([p.bm.verts.new(v) for v in rows[-1]]).material_index = p._slot("shadow")


def loft(p, mat, where, sections, ends=True, loop=False, n=6):
    """A body drawn along z through rounded outlines: each (wide, high, corner, z) or (wide, high, corner, z, x, y).
    n is how finely corners turn; 1 cuts them straight, the ship's octagon plate."""
    skin(p, mat, [[where @ Vector((x + s[4] if len(s) > 4 else x, y + s[5] if len(s) > 4 else y, s[3])) for x, y in rounded(s[0], s[1], s[2], n)]
                  for s in sections], ends, loop)


def roll(w, h, r, z, soft, turns=5, back=False):
    """The outlines that round a rim over by `soft`, ending flat at z. For loft."""
    out = []
    for t in range(turns + 1):
        a = math.pi / 2 * t / turns
        i = soft * (1 - math.cos(a))
        out.append((w - i * 2, h - i * 2, max(r - i, 0.004), z + (-soft + soft * math.sin(a)) * (-1 if back else 1)))
    return out[::-1] if back else out


def pod(p, mat, where, size, corner=0.06, soft=0.03, back=0.006, n=6, turns=5):
    """A swelling body: flat at `where`, x by y, standing z proud, its front rim rolled over by `soft`."""
    w, h, d = size
    soft = min(soft, d * 0.95 - back, w * 0.45, h * 0.45)
    loft(p, mat, where, [(w - back * 2, h - back * 2, max(corner - back, 0.004), 0)] + [(w, h, corner, back)] + roll(w, h, corner, d, soft, turns), n=n)


def bezel(p, mat, where, outer, inner, depth, soft=0.02, shift=(0.0, 0.0), n=6, lip=None):
    """A deep frame round an opening: outer and inner are (wide, high, corner). Its front is rolled both ways."""
    lip = min(soft, 0.012) if lip is None else lip
    (w, h, r), (a, b, c) = outer, inner
    out = [(w, h, r, 0)] + roll(w, h, r, depth, soft, 4)
    turn = [(a + i * 2, b + i * 2, c + i, depth - lip + lip * math.sin(t), *shift) for t, i in ((math.pi / 2 * (1 - k / 3), lip * (1 - math.cos(math.pi / 2 * (1 - k / 3)))) for k in range(4))]
    loft(p, mat, where, out + turn + [(a, b, c, 0, *shift)], loop=True, n=n)


def curve(points, step):
    """Points along a smooth line through `points`, about `step` apart."""
    q = [Vector(v) for v in points]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, round((c - b).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t * t * t))
    return out + [q[-2]]


def flex(p, points, r=0.025, mat="rubber", rib=True, ends="steel", sides=12):
    """A hose that bends smoothly through every point, ribbed all the way, with a crimped collar at each end."""
    line = curve(points, r * 0.74 if rib else r * 1.6)
    side, rings = None, []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        if side is None:
            side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0)))
        side = (side - way * side.dot(way)).normalized()
        over, big = way.cross(side), r * ((1.10 if k % 2 else 0.90) if rib else 1.0)
        rings.append([c + (side * math.cos(t * math.tau / sides) + over * math.sin(t * math.tau / sides)) * big for t in range(sides)])
    first = len(p.bm.faces)
    skin(p, mat, rings, smooth=True)
    p.ended(first, (line[0], line[0] - line[1], r), (line[-1], line[-1] - line[-2], r))
    if ends:
        for a, b in ((line[0], line[2]), (line[-1], line[-3])):
            p.lathe(ends, aim(a, a + (b - a).normalized() * 0.02) @ at(0, -0.01, 0), [(0, -0.004), (r * 1.45, -0.004), (r * 1.5, r * 0.3), (r * 1.5, r * 0.9), (r * 1.28, r * 1.2), (r * 1.28, r * 2.4), (r * 1.05, r * 2.7)], 14)


def gland(p, where, r=0.03, mat="steel"):
    """Where a cable or conduit goes into a body, standing along y: a hexagon seat, a round nut and a rubber neck."""
    p.lathe(mat, where, [(0, -0.004), (r * 1.75, -0.004), (r * 1.75, r * 0.45), (r * 1.5, r * 0.62), (0, r * 0.62)], 6, 0.002)
    p.lathe(mat, where, [(r * 1.4, r * 0.6), (r * 1.4, r * 1.3), (r * 1.2, r * 1.6), (r, r * 1.6)], 18)
    p.lathe("rubber", where, [(r * 1.16, r * 1.5), (r * 1.10, r * 2.1), (r * 1.0, r * 2.5)], 16)


def isolator(p, where, r=0.07, turn=-35.0, plate="line"):
    """The switch you turn by hand: a fat red bow handle on a round boss, on a plate let into the machine. Faces +z."""
    pod(p, "shadow", where, (r * 2.75, r * 2.75, 0.006), r * 0.7, 0.003, 0.001)
    pod(p, plate, where @ at(0, 0, 0.004), (r * 2.55, r * 2.55, 0.012), r * 0.62, 0.006, 0.001)
    screws(p, where @ at(0, 0, 0.016), [(sx * r * 0.98, sy * r * 0.98) for sx in (-1, 1) for sy in (-1, 1)], 0.006)
    p.lathe("shell_dark", where @ at(0, 0, 0.012, 0, FACE), [(r * 1.02, 0), (r * 1.02, 0.008), (r * 0.94, 0.014), (r * 0.80, 0.010), (0, 0.010)], 32)
    h = where @ at(0, 0, 0.020, 0, 0, turn)
    p.lathe("red", h @ at(0, 0, 0, 0, FACE), [(r * 0.74, 0), (r * 0.74, 0.012), (r * 0.66, 0.020), (0, 0.022)], 30)
    loft(p, "red", h, [(r * 0.60, r * 1.36, r * 0.29, 0.012), (r * 0.50, r * 1.40, r * 0.24, 0.028), (r * 0.52, r * 1.46, r * 0.25, 0.044)] + roll(r * 0.54, r * 1.50, r * 0.26, 0.060, 0.012, 4))
    p.box("ceramic", h @ at(0, r * 0.50, 0.0605), (r * 0.12, r * 0.36, 0.002), 0)


def knob(p, where, r=0.03, mat="red", seat="line"):
    """A round push button on a collar. Red for hands. Faces +z."""
    w = where @ at(0, 0, 0, 0, FACE)
    p.lathe(seat, w, [(0, 0), (r * 1.7, 0), (r * 1.7, 0.004), (r * 1.55, 0.008), (0, 0.008)], 26)
    p.lathe("steel", w, [(r * 1.22, 0.007), (r * 1.22, 0.018), (r * 1.05, 0.022), (r * 0.98, 0.014), (0, 0.014)], 24)
    p.lathe(mat, w, [(r * 0.92, 0.012), (r * 0.92, 0.026), (r * 0.84, 0.033), (r * 0.6, 0.037), (0, 0.039)], 24)


def pad(p, x, z, r=0.07, high=0.10, y=0.0):
    """A foot to stand a machine on: a rubber sole, a steel dish and a stout leg."""
    w = at(x, y, z)
    p.lathe("rubber", w, [(0, 0), (r, 0), (r * 1.02, 0.012), (r * 0.94, 0.020), (0, 0.020)], 20)
    p.lathe("steel", w, [(r * 0.90, 0.019), (r * 0.86, 0.030), (r * 0.52, 0.046), (r * 0.46, 0.055), (r * 0.46, high), (0, high)], 20)


def joint(p, a, to, r, mat="steel", wide=0.05, n=6):
    """A bolted pipe joint at `a`, facing along to `to`: two thick rounded flanges with a dark gasket between."""
    a, to = Vector(a), Vector(to)
    w = aim(a, a + (to - a).normalized() * 0.02) @ at(0, -0.01, 0)
    for s in (-1, 1):
        h = [0.004 * s, wide * s]
        p.lathe(mat, w, [(r * 1.40, h[0]), (r * 1.50, h[0] + 0.005 * s), (r * 1.50, h[1] - 0.010 * s), (r * 1.42, h[1]), (r * 1.18, h[1]), (r * 0.99, h[1] + 0.019 * s)], 20)
        p.bolts("steel", [w @ at(0, h[1], 0, k * 360 / n + 11, 0 if s > 0 else 180) @ at(r * 1.31, -0.002, 0) for k in range(n)], max(0.009, r * 0.10), max(0.012, r * 0.13))
    p.lathe("rubber", w, [(r * 1.41, -0.006), (r * 1.41, 0.006)], 20)


def flame(p, where, s=0.05, plate="ceramic", mat="shell_dark"):
    """The hydride mark: a flame on a pale round plate. On a canister, and on whatever takes one. Faces +z."""
    p.lathe(plate, where @ at(0, 0, 0, 0, FACE), [(0, 0), (s, 0), (s, 0.003), (s * 0.94, 0.006), (0, 0.006)], 30)
    drop = [(0.05, 0.78), (0.20, 0.42), (0.44, 0.14), (0.52, -0.18), (0.42, -0.46), (0.20, -0.62), (-0.08, -0.64), (-0.34, -0.52), (-0.50, -0.24), (-0.44, 0.06), (-0.26, 0.24), (-0.20, 0.02), (-0.06, 0.34)]
    p.slab(mat, where @ at(0, 0, 0.0065), [(x * s * 1.05, y * s * 1.05) for x, y in drop], 0.003, 0)


# --- grown forms: bodies and limbs that swell and taper, and the pressed covers over them --------

def _section(sec):
    """(z, wide, high, squareness, x, y): the last three may be left out. 2 is an ellipse, 4 nearly a box."""
    return tuple(sec) + (2.8, 0.0, 0.0)[len(sec) - 3:]


def _swell(sections, along):
    """The sections with `along` steps between each two, flowing smoothly through them all."""
    s = [_section(q) for q in sections]
    out = []
    for k in range(len(s) - 1):
        a, b, c, d = s[max(k - 1, 0)], s[k], s[k + 1], s[min(k + 2, len(s) - 1)]
        for j in range(along):
            t = j / along
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - u) * t * t + (3 * q - o - 3 * r + u) * t ** 3)
                             for o, q, r, u in zip(a, b, c, d)))
    return out + [s[-1]]


def _spot(sec, angle, inset=0.0):
    """The point of a section at `angle` degrees (0 is +x, 90 is up), pulled in by `inset`."""
    z, w, h, e, x, y = sec
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    a, b = max(0.0005, w / 2 - inset), max(0.0005, h / 2 - inset)
    return Vector((x + math.copysign(abs(c) ** (2 / e), c) * a, y + math.copysign(abs(s) ** (2 / e), s) * b, z))


def _rolled(sections, roll):
    """Sections with their two ends rounded off: [section, how far to pull it in]."""
    n = 3 if roll < 0.0045 else (4 if roll < 0.012 else 6)
    way = 1 if sections[-1][0] > sections[0][0] else -1
    turn = [(roll * (1 - math.sin(math.pi / 2 * t / n)), roll * (1 - math.cos(math.pi / 2 * t / n))) for t in range(n + 1)]
    inside = [s for s in sections[1:-1] if abs(s[0] - sections[0][0]) > roll * 1.2 and abs(s[0] - sections[-1][0]) > roll * 1.2]
    first, last = sections[0], sections[-1]
    out = [((first[0] + way * d,) + first[1:], pull) for pull, d in turn]
    out += [(s, 0.0) for s in inside]
    return out + [((last[0] - way * d,) + last[1:], pull) for pull, d in reversed(turn)]


def _join(p, mat, rings, unseen=None):
    """Skin over rings of points. `unseen` says of (ring, point) whether to leave that square out."""
    slot, faces = p._slot(mat), []
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for t in range(len(a)):
            if unseen and unseen(k, t):
                continue
            u = (t + 1) % len(a)
            faces.append(p.bm.faces.new([a[t], a[u], b[u], b[t]]))
    for f in faces:
        f.material_index, f.smooth = slot, True


def limb(p, mat, where, sections, roll=0.006, around=28, along=3):
    """A solid that swells and tapers through `sections` (see _section) along z, its ends rounded by `roll`."""
    rings = [[p.bm.verts.new(where @ _spot(s, k * 360 / around, pull)) for k in range(around)] for s, pull in _rolled(_swell(sections, along), roll)]
    _join(p, mat, rings)
    for end in (rings[0], rings[-1]):
        f = p.bm.faces.new(end)
        f.material_index, f.smooth = p._slot(mat), True


def pressed(p, mat, where, sections, start=-20, stop=200, thick=0.008, around=22, along=3):
    """A thick pressed cover lying over a limb of the same kind: it runs round from `start` to `stop`
    degrees and all its rims are rolled. 0 to 360 makes a sleeve. Its inside is left open but for the rims."""
    whole = stop - start >= 360
    rings = []
    for s, pull in _rolled(_swell(sections, along), thick * 0.46):
        reach = max(s[1], s[2]) / 2
        lean = math.degrees(thick * 0.5 / reach)
        outer = [p.bm.verts.new(where @ _spot(s, start + (stop - start) * k / around, pull)) for k in range(around if whole else around + 1)]
        inner = [p.bm.verts.new(where @ _spot(s, start + (stop - start) * k / around, thick - pull)) for k in range(around if whole else around + 1)]
        t = thick - pull * 2
        lip = [] if whole else [[p.bm.verts.new(where @ _spot(s, a + way * lean * bulge, pull + t * d)) for d, bulge in order]
                                for a, way, order in ((stop, 1, ((0.12, 0.6), (0.5, 0.95), (0.88, 0.6))), (start, -1, ((0.88, 0.6), (0.5, 0.95), (0.12, 0.6))))]
        rings.append((outer, inner, lip))
    edge = 4
    if whole:
        _join(p, mat, [r[0] for r in rings])
        _join(p, mat, [r[1] for r in rings], lambda k, t: edge < k < len(rings) - 2 - edge)
    else:
        _join(p, mat, [r[0] + r[2][0] + r[1][::-1] + r[2][1] for r in rings],
              lambda k, t: edge < k < len(rings) - 2 - edge and around + 5 <= t <= around * 2 + 2)
    for v in [v for r in rings for v in r[1] if not v.link_faces]:
        p.bm.verts.remove(v)
    slot = p._slot(mat)
    for outer, inner, lip in (rings[0], rings[-1]):
        pairs = list(zip(outer, inner))
        for k in range(len(pairs) if whole else len(pairs) - 1):
            (a, b), (c, d) = pairs[k], pairs[(k + 1) % len(pairs)]
            f = p.bm.faces.new([a, c, d, b])
            f.material_index, f.smooth = slot, True
        for (a, b), rim in () if whole else ((pairs[-1], lip[0]), (pairs[0], lip[1][::-1])):
            f = p.bm.faces.new([a, *rim, b])
            f.material_index, f.smooth = slot, True


def knuckle(p, where, r, w, mat="motor", cap="steel", sides=17):
    """A limb's motor lying along y: two rolled drums with a dark waist between, and a deep dish with its bolt at each end."""
    h, q, g = w / 2, r * 0.16, w * 0.07
    side = [(r * 0.50, h - r * 0.20), (r * 0.56, h - q * 0.3), (r * 0.62, h), (r - q, h), (r - q * 0.3, h - q * 0.3), (r, h - q), (r, g * 1.6), (r * 0.97, g * 1.1)]
    p.lathe(mat, where, [(0, -h + r * 0.20)] + [(a, -b) for a, b in side] + [(a, b) for a, b in reversed(side)] + [(0, h - r * 0.20)], sides)
    p.lathe("shadow", where, [(r * 0.985, -g * 1.05), (r * 0.90, -g * 0.6), (r * 0.90, g * 0.6), (r * 0.985, g * 1.05)], sides)
    for s in (-1, 1):
        end = where @ at(0, s * (h - r * 0.20), 0, 0, 0 if s > 0 else 180)
        p.lathe(cap, end, [(r * 0.34, 0), (r * 0.34, r * 0.10), (r * 0.27, r * 0.16), (r * 0.17, r * 0.16), (r * 0.15, r * 0.05), (0, r * 0.05)], 11)


def stud(p, where, r=0.009, mat="steel"):
    """One sunk screw facing +z of `where`, made of little: for things that need many."""
    w = where @ at(0, 0, 0, 0, FACE)
    p.lathe("shadow", w, [(r * 1.9, -0.001), (r * 1.9, 0.0008), (0, 0.0008)], 11)
    p.lathe(mat, w, [(r, 0), (r, r * 0.55), (r * 0.5, r * 0.7), (r * 0.42, r * 0.2), (0, r * 0.2)], 9)


def studs(p, mat, where, sections, spots, r=0.006):
    """Sunk screws on a cover made by loft or pressed, each at (which way round in degrees, z)."""
    line = _swell(sections, 6)
    for angle, z in spots:
        s = min(line, key=lambda q: abs(q[0] - z))
        a, b, c = _spot(s, angle), _spot(s, angle + 3), _spot(s, angle, 0.01)
        out = Vector((0, 0, 1)).cross(b - a).normalized()
        if out.dot(a - c) < 0:
            out = -out
        w = where @ aim((a.x, a.y, z), Vector((a.x, a.y, z)) + out)
        stud(p, w @ at(0, -0.5, 0, 0, -FACE), r, mat)


# --- heavy plant -----------------------------------------------------------------------------

def round_off(points, r=0.05, n=5):
    """A closed outline with its corners rounded. A point may carry its own radius: (x, y, r)."""
    v = [(Vector((q[0], q[1])), q[2] if len(q) > 2 else r) for q in points]
    out = []
    for k, (b, own) in enumerate(v):
        a, c = v[k - 1][0], v[(k + 1) % len(v)][0]
        d = min(own, (a - b).length * 0.48, (c - b).length * 0.48)
        if d < 1e-4:
            out.append(tuple(b))
            continue
        s, e = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        out += [tuple(s.lerp(b, t / n).lerp(b.lerp(e, t / n), t / n)) for t in range(n + 1)]
    return out


def shift(outline, x, y):
    """An outline moved over by x and y."""
    return [(a + x, b + y) for a, b in outline]


def pierced(p, mat, where, outline, holes, depth, soft=0.018, edge="edge"):
    """A plate in x and y, `depth` thick along z, with openings of any outline cut right through it."""
    tmp, loops, front, back, made = bmesh.new(), [], {}, {}, []
    for line in (outline, *holes):
        vs = [tmp.verts.new((x, y, 0)) for x, y in line]
        loops += [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=False, edges=loops, normal=(0, 0, 1))
    half = Vector((0, 0, depth / 2))
    for v in tmp.verts:
        front[v], back[v] = p.bm.verts.new(where @ (v.co + half)), p.bm.verts.new(where @ (v.co - half))
    for f in tmp.faces:
        made.append(p.bm.faces.new([front[v] for v in f.verts]))
        made.append(p.bm.faces.new([back[v] for v in reversed(f.verts)]))
    for e in loops:
        a, b = e.verts
        made.append(p.bm.faces.new([front[a], back[a], back[b], front[b]]))
    tmp.free()
    bmesh.ops.recalc_face_normals(p.bm, faces=made)
    p._finish(made, mat, min(soft, depth * 0.45), edge, sharp=40.0)


def hazard(p, where, w, h, step=0.22, lift=0.003):
    """A warning edge facing +z: yellow with black bars leaning over it, w by h."""
    shell(p, "line", where @ at(0, 0, lift / 2), (w, h, lift), min(0.012, h * 0.2), 0)
    x = -w / 2 - h
    while x < w / 2:
        bar = [(x, -h / 2), (x + step / 2, -h / 2), (x + step / 2 + h, h / 2), (x + h, h / 2)]
        for side in (-1, 1):  # cut the bar off where the band ends
            kept = []
            for a, b in zip(bar, bar[1:] + bar[:1]):
                ia, ib = a[0] * side <= w / 2, b[0] * side <= w / 2
                if ia:
                    kept.append(a)
                if ia != ib:
                    t = (side * w / 2 - a[0]) / (b[0] - a[0])
                    kept.append((side * w / 2, a[1] + (b[1] - a[1]) * t))
            bar = kept
            if len(bar) < 3:
                break
        if len(bar) >= 3:
            p.slab("shell_dark", where @ at(0, 0, lift + 0.001), bar, 0.003, 0)
        x += step


def anchor(p, where, wide=0.24, out=0.17, high=0.20, mat="frame"):
    """A foot that bolts a machine down: a thick shoe standing out along +z, two webs and two big nuts."""
    p.box("steel", where @ at(0, 0.014, out / 2), (wide, 0.028, out), 0.008)
    for s in (-1, 1):
        p.slab(mat, where @ at(s * (wide / 2 - 0.03), 0.026, 0, -90), round_off([(0, 0), (out * 0.86, 0, 0.02), (out * 0.80, high * 0.18, 0.03), (0.035, high, 0.03), (0, high, 0.01)], 0.02, 2), 0.032, 0.007)
    w = where @ at(0, 0.028, out * 0.52)
    p.lathe("steel", w, [(0, 0), (0.044, 0), (0.044, 0.008), (0, 0.008)], 11)
    p.lathe("steel", w, [(0.030, 0.006), (0.030, 0.034), (0.024, 0.040), (0.015, 0.040), (0.015, 0.062), (0, 0.064)], 6)


def lifting_eye(p, where, r=0.085, thick=0.024, mat="steel"):
    """A ring to lift a machine by, standing up along y on a stout collar. The hole looks along z."""
    p.lathe(mat, where, [(0, 0), (r * 0.95, 0), (r * 0.95, r * 0.22), (r * 0.62, r * 0.42), (r * 0.45, r * 0.75), (0, r * 0.75)], 16, 0.003)
    p.lathe(mat, where @ at(0, r * 1.55, 0, 0, FACE), [(r + thick * math.cos(k * math.tau / 9), thick * math.sin(k * math.tau / 9)) for k in range(10)], 20)


def girder(p, mat, a, b, w, h, r=0.04, soft=0.008):
    """A box beam from a to b, w by h, its long edges rounded right over so that it never looks sawn from a plank."""
    p.slab(mat, aim(a, b) @ at(0, 0, 0, 0, -90), rounded(w, h, r, 4), (Vector(b) - Vector(a)).length, soft)


def wear_rims(p, width=0.012, least=0.004):
    """Call last, before done(): gives every flat face a narrow border of its own, so that paint rubs off
    along its edges and stays on the middle of it. Without this a narrow part is worn all over.
    least is the smallest face, in square metres, worth the trouble."""
    p.bm.normal_update()
    bare = {k for k, m in enumerate(p.mats) if m in ("shadow", "glass", "screen", "window", "strip", "beam", "rubber", "cable", "plinth", "edge")}
    seen = set()
    for first in list(p.bm.faces):
        if first in seen or first.material_index in bare:
            continue
        group, todo, round_side = [], [first], False
        seen.add(first)
        while todo:  # everything that lies in one plane with it
            f = todo.pop()
            group.append(f)
            for e in f.edges:
                for o in e.link_faces:
                    if o is f:
                        continue
                    turn = f.normal.angle(o.normal, 0)
                    if turn < 0.01:
                        if o not in seen and o.material_index == f.material_index:
                            seen.add(o)
                            todo.append(o)
                    elif turn < 0.30 and o.calc_area() > 0.6 * f.calc_area():
                        round_side = True  # one flat of a drum, not a flat
        area = sum(f.calc_area() for f in group)
        if round_side or area < least:
            continue
        rim = sum(e.calc_length() for f in group for e in f.edges if sum(o in group for o in e.link_faces) == 1) if len(group) < 200 else 1.0
        if area / max(rim, 1e-6) > width * 1.3:
            bmesh.ops.inset_region(p.bm, faces=group, use_boundary=False, use_even_offset=True, thickness=width, depth=0.0)


def flanged(p, face, back, r, mat="steel", n=8):
    """The end of a pipe that bolts to the next one: a thick flange whose flat face is at `face`, the pipe running off toward `back`."""
    face, back = Vector(face), Vector(back)
    w = aim(face, face + (back - face).normalized() * 0.02) @ at(0, -0.01, 0)
    big, t = r * 1.36 + 0.012, max(0.024, r * 0.24)
    p.lathe(mat, w, [(r * 0.98, 0.002), (big, 0.002), (big, t), (r * 1.10, t), (r * 1.06, t * 2.2), (r * 0.98, t * 2.4)], 28, 0.005)
    for k in range(n):
        p.lathe(mat, w @ at(0, 0, 0, (k + 0.5) * 360 / n) @ at((r + big) / 2 + 0.006, 0, 0), [(0.014, t), (0.014, t + 0.014), (0.008, t + 0.016), (0.008, t + 0.028), (0, t + 0.028)], 6)


def coupling(p, a, to, r, mat="steel", n=8):
    """A bolted pipe joint at `a`, looking toward `to`: two thick flanges with a dark gasket between them."""
    a, to = Vector(a), Vector(to)
    w = aim(a, a + (to - a).normalized() * 0.02) @ at(0, -0.01, 0)
    big, t = r * 1.36 + 0.012, max(0.022, r * 0.22)
    for s in (-1, 1):
        lo, hi = sorted((s * 0.005, s * (0.005 + t)))
        p.lathe(mat, w, [(r * 0.98, lo), (big, lo), (big, hi), (r * 0.98, hi)], 28, 0.005)
    p.lathe("shadow", w, [(r, -0.006), (big * 0.96, -0.006), (big * 0.96, 0.006), (r, 0.006)], 24)
    for k in range(n):
        p.lathe(mat, w @ at(0, 0, 0, (k + 0.5) * 360 / n) @ at((r + big) / 2 + 0.004, 0, 0), [(0, -0.020 - t), (0.013, -0.020 - t), (0.013, 0.020 + t), (0, 0.020 + t)], 6)
