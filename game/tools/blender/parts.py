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


def loft(p, mat, where, sections, roll=0.006, around=28, along=3):
    """A solid that swells and tapers through `sections` (see _section) along z, its ends rounded by `roll`."""
    rings = [[p.bm.verts.new(where @ _spot(s, k * 360 / around, pull)) for k in range(around)] for s, pull in _rolled(_swell(sections, along), roll)]
    _join(p, mat, rings)
    for end in (rings[0], rings[-1]):
        f = p.bm.faces.new(end)
        f.material_index, f.smooth = p._slot(mat), True


def pressed(p, mat, where, sections, start=-20, stop=200, thick=0.008, around=22, along=3):
    """A thick pressed cover lying over a loft of the same kind: it runs round from `start` to `stop`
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


def joint(p, where, r, w, mat="motor", cap="steel", sides=17):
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
