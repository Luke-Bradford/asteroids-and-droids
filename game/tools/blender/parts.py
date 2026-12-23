"""The ship's own way of making things: details every machine, wall and droid shares.

House style. Forms are soft and heavy: big corner radii, rolled edges, nothing thinner than a
finger unless it is a wire. A body is built in layers: a dark core, painted shells over it with
an even gap between them, then handles, clamps and hoses. Fixings sit in recesses. Red is for
hands. Nothing is a plain box.
"""
import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).parent))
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
