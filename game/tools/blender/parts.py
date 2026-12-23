"""The ship's own way of making things: details every machine, wall and droid shares.

House style. Forms are soft and heavy: big corner radii, rolled edges, nothing thinner than a
finger unless it is a wire. A body is built in layers: a dark core, painted shells over it with
an even gap between them, then handles, clamps and hoses. Fixings sit in recesses. Red is for
hands. Nothing is a plain box.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from shapes import aim, at  # noqa: E402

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


def moved(outline, x, y):
    return [(a + x, b + y) for a, b in outline]


def pressed(p, mat, where, outline, depth, openings=(), soft=0.014):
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


def loft(p, mat, rows, ring=True, faces_to=None):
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


def bend(p, draw, to, every=0.0):
    """Whatever solid shapes draw() makes, moved point by point through to(point). every: first cut across x this fine, so they can curve."""
    whole, p.bm = p.bm, bmesh.new()
    draw()
    if every > 0:
        low, high = min(v.co.x for v in p.bm.verts), max(v.co.x for v in p.bm.verts)
        n = int((high - low) / every)
        for k in range(1, n + 1):
            bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=1e-4, plane_co=(low + (high - low) * k / (n + 1), 0, 0), plane_no=(1, 0, 0))
    for v in p.bm.verts:
        v.co = to(v.co)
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


def stud(p, where, r=0.03, mat="steel", sides=9):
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
    pressed(p, mat, where @ at(0, 0, 0.03), rounded(w, h, min(w, h) * 0.18, 4), 0.06, [rounded(w - 0.12, h - 0.12, min(w, h) * 0.12, 4)], 0.02)
    shell(p, "shadow", where @ at(0, 0, 0.006), (w - 0.06, h - 0.06, 0.008), min(w, h) * 0.12, 0)
    for k in range(n):
        p.box(mat, where @ at(0, (h - 0.12) * (0.5 - (k + 0.5) / n), 0.03, 0, 38), (w - 0.10, (h - 0.12) / n * 0.72, 0.022), 0.009)
