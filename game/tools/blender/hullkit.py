"""What the outside of the *Harrow* is put together from: shapes that carry their own skin.

Game axes, metres: z along her, bow at -z, y up, +x the side with the deck on it. Every shape goes to one of three meshes of the section
it is in, for the three are drawn in three ways:
  big    has a second set of UVs of its own, for the page of shade, dirt and lamplight that is baked for it;
  small  keeps shade and lamplight at its corners;
  fine   rods too thin to be drawn from afar as they are: they carry how thick they are, so that they can be faded instead of flickering.
The first UVs are metres on the plate: u along her, v round her, so that strakes run as strakes do.
"""
import math

import bmesh
import bpy
from mathutils import Vector

BIG, SMALL, FINE = "", "Small", "Fine"
UP = Vector((0, 1, 0))


def to_b(v):
    return Vector((v[0], -v[2], v[1]))


def across(way):
    s = way.cross(UP if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
    return s, way.cross(s)


def chamfered(x0, x1, y0, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def soft(ring, r, n=2):
    """An outline with its corners rolled."""
    out = []
    for k, p in enumerate(ring):
        p, a, b = Vector(p), Vector(ring[k - 1]), Vector(ring[(k + 1) % len(ring)])
        cut = min(r, (a - p).length * 0.45, (b - p).length * 0.45)
        q, w = p + (a - p).normalized() * cut, p + (b - p).normalized() * cut
        for i in range(n + 1):
            t = i / n
            out.append(tuple((1 - t) ** 2 * q + 2 * t * (1 - t) * p + t * t * w))
    return out


def cuts(a, b, r):
    """Where to cut a rod that keeps its light at its corners: close to both ends, for those are mostly inside something and so dark, and every
    few metres between."""
    long, end = (b - a).length, max(r * 3.0, 0.5)
    if long < end * 4:
        return [a, b]
    n = max(1, round((long - 2 * end) / 9.0))
    return [a, *[a.lerp(b, (end + (long - 2 * end) * k / n) / long) for k in range(n + 1)], b]


class Ship:
    def __init__(self):
        self.sections, self.at, self.parts = {}, "Works", 0
        self.lamps, self.stains, self.patches, self.signs, self.torn = [], [], [], [], []
        self.laid = {}

    def on(self, section):
        self.at = section

    def put(self, v, f, mat, kind=BIG, uv=None, out=True):
        """Corners and faces. `out`: it is a closed lump, so its faces are turned to look away from its middle."""
        v = [Vector(q) for q in v]
        s = self.sections.setdefault((self.at, kind), {"v": [], "f": [], "m": [], "uv": [], "p": []})
        mid, n0 = sum(v, Vector()) / len(v), len(s["v"])
        self.parts += 1
        s["v"] += v
        for k, face in enumerate(f):
            c = [v[i] for i in face]
            normal = Vector()
            for i in range(len(c)):
                normal += c[i].cross(c[(i + 1) % len(c)])
            if normal.length < 1e-9:
                continue
            if uv:
                w = uv[k]
            else:
                a = [abs(q) for q in normal]
                w = [(q.x, q.y) for q in c] if a[2] == max(a) else [(q.z, q.y) for q in c] if a[0] == max(a) else [(q.z, q.x) for q in c]
            face = tuple(face)
            if out and normal.dot(sum(c, Vector()) / len(c) - mid) < 0:
                face, w = face[::-1], list(w)[::-1]
            s["f"].append(tuple(n0 + i for i in face))
            s["uv"].append(w)
            s["m"].append(mat)
            s["p"].append(self.parts)

    # --- lumps

    def loft(self, cuts, mat, caps=True, kind=BIG, out=True):
        n = len(cuts[0][1])
        v = [(x, y, z) for z, ring in cuts for x, y in ring]
        girth = [0.0]
        for k in range(n):
            girth.append(girth[-1] + max((Vector(r[(k + 1) % n]) - Vector(r[k])).length for _, r in cuts))
        f, uv = [], []
        for a in range(len(cuts) - 1):
            for k in range(n):
                j = (k + 1) % n
                f.append((a * n + k, a * n + j, (a + 1) * n + j, (a + 1) * n + k))
                uv.append([(cuts[a][0], girth[k]), (cuts[a][0], girth[k + 1]), (cuts[a + 1][0], girth[k + 1]), (cuts[a + 1][0], girth[k])])
        if caps:
            for a in (0, len(cuts) - 1):
                f.append(tuple(range(a * n, a * n + n)))
                uv.append([tuple(q) for q in cuts[a][1]])
        self.put(v, f, mat, kind, uv, out)

    def box(self, x0, x1, y0, y1, z0, z1, mat, c=0.0, kind=None):
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        if kind is None:
            kind = BIG if sorted((x1 - x0, y1 - y0, z1 - z0))[1] >= 3.0 else SMALL
        if c:
            c = min(c, (x1 - x0) * 0.45, (y1 - y0) * 0.45, (z1 - z0) * 0.45)
            end = chamfered(x0 + c * 0.8, x1 - c * 0.8, y0 + c * 0.8, y1 - c * 0.8, c * 0.3)
            whole = chamfered(x0, x1, y0, y1, c)
            self.loft([(z0, end), (z0 + c, whole), (z1 - c, whole), (z1, end)], mat, True, kind)
        else:
            v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            self.put(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, kind)

    def slab(self, corners, thick, mat, kind=BIG):
        c = [Vector(q) for q in corners]
        up = (c[1] - c[0]).cross(c[2] - c[0]).normalized() * thick / 2
        n = len(c)
        self.put([q - up for q in c] + [q + up for q in c], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, kind)

    def beam(self, a, b, wide, high, mat, kind=SMALL, up=UP):
        """A square bar from one place to another."""
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        s = way.cross(up if abs(way.dot(up)) < 0.95 else Vector((1, 0, 0))).normalized()
        t = s.cross(way)
        at = cuts(a, b, max(wide, high) / 2) if kind == SMALL else [a, b]
        e = 4 * (len(at) - 1)
        self.put([p + s * i * wide / 2 + t * j * high / 2 for p in at for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                 [(0, 1, 2, 3), (e, e + 1, e + 2, e + 3)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for k in range(0, e, 4) for i in range(4)], mat, kind)

    def tube(self, points, r, mat, n=None, kind=None, caps=True, r1=None):
        """A pipe through some places, mitred where it turns."""
        p = [Vector(q) for q in points]
        if kind is None:
            kind = FINE if r <= 0.11 else SMALL if r < 1.0 else BIG
        if kind == FINE:
            return [self.wire(p[k], p[k + 1], r, mat) for k in range(len(p) - 1)]
        if kind == SMALL and r1 is None:
            p = [p[0]] + [q for a, b in zip(p, p[1:]) for q in cuts(a, b, r)[1:]]
        n = n or (6 if r < 0.35 else 8 if r < 0.8 else 12 if r < 2 else 20)
        s, t = across((p[1] - p[0]).normalized())
        v, uv, run = [], [], [0.0]
        for k in range(len(p)):
            a = (p[k] - p[k - 1]).normalized() if k else (p[1] - p[0]).normalized()
            b = (p[k + 1] - p[k]).normalized() if k < len(p) - 1 else a
            m = (a + b).normalized()
            if k:
                s = (s - a * s.dot(a)).normalized()
                t = a.cross(s)
                run.append(run[-1] + (p[k] - p[k - 1]).length)
            rr = r if r1 is None else r + (r1 - r) * k / (len(p) - 1)
            for i in range(n):
                q = i * math.tau / n
                o = (s * math.cos(q) + t * math.sin(q)) * rr
                v.append(p[k] + o - a * (o.dot(m) / max(a.dot(m), 0.3)))
        f = []
        for k in range(len(p) - 1):
            for i in range(n):
                j = (i + 1) % n
                f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
                w = math.tau * r / n
                uv.append([(run[k], i * w), (run[k], (i + 1) * w), (run[k + 1], (i + 1) * w), (run[k + 1], i * w)])
        if caps:
            for e in (0, len(p) - 1):
                f.append(tuple(range(e * n, e * n + n)))
                uv.append([(v[e * n + i] @ s, v[e * n + i] @ t) for i in range(n)])
        # Told outright which way each face looks, for a bent pipe has no one middle.
        turned = []
        for k, face in enumerate(f):
            c = [v[i] for i in face]
            seg = min(face[0] // n, len(p) - 2)
            mid = (p[seg] + p[seg + 1]) / 2
            if (c[1] - c[0]).cross(c[2] - c[0]).dot(sum(c, Vector()) / len(c) - mid) < 0:
                face, uv[k] = face[::-1], uv[k][::-1]
            turned.append(face)
        self.put(v, turned, mat, kind, uv, False)

    def wire(self, a, b, r, mat):
        """Four flat sides and no ends; u is how thick it is, and that is all the skin it has."""
        a, b = Vector(a), Vector(b)
        if (b - a).length < 1e-4:
            return
        s, t = across((b - a).normalized())
        at = cuts(a, b, r)
        v = [p + (s * math.cos(q) + t * math.sin(q)) * r for p in at for q in (0, math.tau / 3, math.tau * 2 / 3)]
        f = [(k + i, k + (i + 1) % 3, k + 3 + (i + 1) % 3, k + 3 + i) for k in range(0, 3 * len(at) - 3, 3) for i in range(3)]
        self.put(v, f, mat, FINE, [[(r, 0), (r, 0), (r, 1), (r, 1)]] * len(f))

    def turned(self, at, way, profile, mat, n=40, kind=BIG, solid=True):
        """A line of (radius, along) turned about `way`. `solid`: it is seen from without."""
        at, way = Vector(at), Vector(way).normalized()
        s, t = across(way)
        top, run = max(r for r, _ in profile), [0.0]
        for k in range(1, len(profile)):
            run.append(run[-1] + math.dist(profile[k], profile[k - 1]))
        base = at.z if abs(way.z) > 0.7 else 0.0
        v = [at + way * h + (s * math.cos(q) + t * math.sin(q)) * max(r, 0.002) for r, h in profile for q in (i * math.tau / n for i in range(n))]
        f, uv, w = [], [], math.tau * top / n
        area = sum(profile[k][0] * profile[(k + 1) % len(profile)][1] - profile[(k + 1) % len(profile)][0] * profile[k][1] for k in range(len(profile)))
        for a in range(len(profile) - 1):
            for i in range(n):
                j = (i + 1) % n
                face = (a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i)
                m = [(base + run[a], i * w), (base + run[a], (i + 1) * w), (base + run[a + 1], (i + 1) * w), (base + run[a + 1], i * w)]
                if (area > 0) != solid:
                    face, m = face[::-1], m[::-1]
                f.append(face)
                uv.append(m)
        self.put(v, f, mat, kind, uv, False)

    def ring(self, at, way, r, wide, thick, mat, n=40, kind=None):
        w, t, c = wide / 2, thick / 2, min(wide, thick) * 0.18
        prof = [(r - t, -w), (r + t - c, -w), (r + t, -w + c), (r + t, w - c), (r + t - c, w), (r - t, w), (r - t, -w)]
        self.turned(at, way, prof, mat, n, kind if kind is not None else SMALL)  # its flat sides would each want a square as wide as itself on the page

    # --- plate

    def wall(self, x, z0, z1, y0, y1, mat, holes=(), looks=1):
        """A flat side, with places let into it: [z0, z1, y0, y1, how deep, what the back is or None]."""
        zs = sorted({z0, z1, *(h[0] for h in holes), *(h[1] for h in holes)})
        ys = sorted({y0, y1, *(h[2] for h in holes), *(h[3] for h in holes)})
        v, f = [], []

        def quad(a, b, c, d, m, out):
            n = Vector(b) - Vector(a)
            n = n.cross(Vector(d) - Vector(a))
            face = (0, 1, 2, 3) if n.dot(Vector(out)) > 0 else (3, 2, 1, 0)
            self.put([a, b, c, d], [face], m, BIG, None, False)
        for a, b in zip(zs, zs[1:]):
            run = None
            for c, d in zip(ys, ys[1:]):
                inside = any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + d) / 2 <= h[3] for h in holes)
                if not inside:
                    run = (run[0], d) if run else (c, d)
                if run and (inside or d == ys[-1]):
                    quad((x, run[0], a), (x, run[0], b), (x, run[1], b), (x, run[1], a), mat, (looks, 0, 0))
                    run = None
        for h in holes:
            a, b, c, d, deep, back = h
            q = x - looks * deep
            quad((x, c, a), (x, d, a), (q, d, a), (q, c, a), mat, (0, 0, 1))
            quad((x, c, b), (x, d, b), (q, d, b), (q, c, b), mat, (0, 0, -1))
            quad((x, c, a), (x, c, b), (q, c, b), (q, c, a), mat, (0, 1, 0))
            quad((x, d, a), (x, d, b), (q, d, b), (q, d, a), mat, (0, -1, 0))
            if back:
                quad((q, c, a), (q, c, b), (q, d, b), (q, d, a), back, (looks, 0, 0))

    def shell(self, zs, ring, here, mat, inner, thick=0.35, lining=True):
        """Plate along her, a cell to each bay and strake, [(x, y)] once round from gunwale to gunwale: only the cells that `here(z, k)` says are left,
        with their own thickness where the next one is gone."""
        n = len(ring) - 1
        pts = [Vector(q) for q in ring]
        mid = sum(pts, Vector((0, 0))) / len(pts)
        ins = []
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, n)] - pts[max(k - 1, 0)]).normalized()
            o = Vector((-d.y, d.x))
            ins.append(p + o * thick * (1 if o.dot(mid - p) > 0 else -1))
        girth = [0.0]
        for k in range(n):
            girth.append(girth[-1] + (pts[k + 1] - pts[k]).length)
        have = [[bool(here((zs[i] + zs[i + 1]) / 2, k)) for k in range(n)] for i in range(len(zs) - 1)]
        get = lambda i, k: 0 <= i < len(have) and 0 <= k < n and have[i][k]
        for side, line, m in ((1, pts, mat), (-1, ins, inner)):
            if side < 0 and not lining:
                continue
            v = [(p.x, p.y, z) for z in zs for p in line]
            f, uv = [], []
            for i in range(len(zs) - 1):
                for k in range(n):
                    if not have[i][k]:
                        continue
                    a, w = i * (n + 1) + k, n + 1
                    face = [a, a + 1, a + 1 + w, a + w]
                    m2 = [(zs[i], girth[k]), (zs[i], girth[k + 1]), (zs[i + 1], girth[k + 1]), (zs[i + 1], girth[k])]
                    c = [Vector(v[q]) for q in face]
                    nrm = (c[1] - c[0]).cross(c[3] - c[0])
                    if nrm.dot(Vector(((pts[k] - ins[k]).x, (pts[k] - ins[k]).y, 0))) * side < 0:
                        face, m2 = face[::-1], m2[::-1]
                    f.append(tuple(face))
                    uv.append(m2)
            self.put(v, f, m, BIG, uv, False)
        for i in range(len(zs) - 1):
            for k in range(n):
                if not have[i][k]:
                    continue
                P = lambda q, z: (q.x, q.y, z)
                edges = []
                if not get(i - 1, k): edges.append(((pts[k], pts[k + 1], ins[k + 1], ins[k]), zs[i], zs[i], (0, 0, -1)))
                if not get(i + 1, k): edges.append(((pts[k], pts[k + 1], ins[k + 1], ins[k]), zs[i + 1], zs[i + 1], (0, 0, 1)))
                for (a, b, c, d), z, _, o in edges:
                    q = [P(a, z), P(b, z), P(c, z), P(d, z)]
                    nn = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0]))
                    self.put(q, [(0, 1, 2, 3) if nn.dot(Vector(o)) > 0 else (3, 2, 1, 0)], "edge", SMALL, None, False)
                for j, e in ((k - 1, k), (k + 1, k + 1)):
                    if not get(i, j):
                        q = [P(pts[e], zs[i]), P(pts[e], zs[i + 1]), P(ins[e], zs[i + 1]), P(ins[e], zs[i])]
                        nn = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0]))
                        o = pts[e] - pts[k + 1 if e == k else k]
                        self.put(q, [(0, 1, 2, 3) if nn.dot(Vector((o.x, o.y, 0))) > 0 else (3, 2, 1, 0)], "edge", SMALL, None, False)

    # --- what people use, all of it their own size

    def rail(self, points, high=1.1, up=(0, 1, 0), every=2.0, mat="rail", lines=(1.0, 0.55, 0.12)):
        up = Vector(up).normalized()
        p = [Vector(q) for q in points]
        for a, b in zip(p, p[1:]):
            n = max(1, round((b - a).length / every))
            for h in lines:
                self.wire(a + up * high * h, b + up * high * h, 0.026 if h < 1 else 0.034, mat)
            for k in range(n + 1):
                q = a.lerp(b, k / n)
                self.wire(q, q + up * high, 0.032, mat)

    def ladder(self, a, b, out, mat="rail", cage=True):
        """Rungs at every foot, and hoops over them from head height up. `out` is the way one's back is."""
        a, b, out = Vector(a), Vector(b), Vector(out).normalized()
        way = (b - a).normalized()
        s = way.cross(out).normalized() * 0.23
        a, b = a + out * 0.2, b + out * 0.2
        for q in (s, -s):
            self.wire(a + q, b + q, 0.035, mat)
        n = int((b - a).length / 0.32)
        for k in range(n):
            c = a + way * (k + 0.5) * 0.32
            self.wire(c - s, c + s, 0.016, mat)
        if cage and (b - a).length > 5:
            hoop = [(-1.0, 0.0), (-1.5, 0.35), (-0.9, 0.72), (0.9, 0.72), (1.5, 0.35), (1.0, 0.0)]
            z = 2.4
            while z < (b - a).length:
                c = a + way * z
                pts = [c + s * i + out * j for i, j in hoop]
                for p, q in zip(pts, pts[1:]):
                    self.wire(p, q, 0.022, mat)
                z += 1.2
            for i, j in hoop[1:5]:
                self.wire(a + way * 2.4 + s * i + out * j, b + s * i + out * j, 0.02, mat)

    def walk(self, a, b, wide, side, mat="grate", rails=True, struts=2.5, under=None):
        """A gangway along a line, hung on brackets from the plate it runs by. `side`: which way it stands out."""
        a, b, side = Vector(a), Vector(b), Vector(side).normalized()
        w = side * wide
        self.slab([a, b, b + w, a + w], 0.10, mat, SMALL)
        if rails:
            self.rail([a + w * 0.97, b + w * 0.97])
        n = max(1, round((b - a).length / struts))
        for k in range(n + 1):
            q = a.lerp(b, k / n)
            self.wire(q + w * 0.95, q - UP * wide * 0.9, 0.05, "frame")

    def door(self, at, out, mat="door", lit=True, wide=1.0, high=2.05):
        """A door somebody goes through: a coaming, a leaf with a wheel on it, a step and a lamp over it."""
        at, out = Vector(at), Vector(out).normalized()
        s = UP.cross(out).normalized()

        def bit(u0, u1, y0, y1, d0, d1, m):
            self.put([at + s * u + UP * y + out * d for d in (d0, d1) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))],
                     [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, SMALL)
        w = wide / 2
        for u in (-1, 1):
            bit(u * w, u * (w + 0.16), 0.1, high + 0.36, 0, 0.26, "frame")
        for y in (0.1, high + 0.2):
            bit(-w - 0.16, w + 0.16, y, y + 0.18, 0, 0.27, "frame")
        bit(-w, w, 0.28, high + 0.2, 0, 0.12, mat)
        bit(-w - 0.3, w + 0.3, -0.05, 0.05, 0, 0.8, "grate")
        for q in range(6):
            a = [at + UP * 1.25 + out * 0.24 + (s * math.cos(t) + UP * math.sin(t)) * 0.2 for t in (q * math.tau / 6, (q + 1) * math.tau / 6)]
            self.wire(a[0], a[1], 0.018, "rail")
        self.bulkhead(at + UP * (high + 0.75), out, lit)

    def bulkhead(self, at, out, lit=True, watts=60.0):
        """The small round lamp that is over every door on a ship."""
        at, out = Vector(at), Vector(out).normalized()
        self.turned(at, out, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.1), (0.13, 0.12)], "frame", 8, SMALL)
        self.turned(at, out, [(0.13, 0.1), (0.10, 0.2), (0.0, 0.24)], "lamp" if lit else "dead", 8, SMALL)
        if lit:
            self.lamps.append({"at": tuple(at + out * 0.45), "way": tuple(out), "watts": watts, "cone": 0, "group": 0, "wide": 0.17})

    def flood(self, at, to, watts=2200.0, cone=100.0, lit=True, foot=None, size=0.55, group=0):
        """A floodlight on its bracket, aimed at a place."""
        at, to = Vector(at), Vector(to)
        way = (to - at).normalized()
        s, t = across(way)
        w, h = size / 2, size * 0.36
        back = at - way * size * 0.55
        v = [back + s * i * w * 0.6 + t * j * h * 0.6 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [at + s * i * w + t * j * h for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.put(v, [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], "frame", SMALL)
        e = way * 0.02
        self.put([at + e + s * i * w * 0.86 + t * j * h * 0.82 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [at + way * 0.0], [(0, 1, 2, 3)], "lamp" if lit else "dead", SMALL)
        if foot:
            self.tube([foot, back], 0.09, "frame", kind=FINE)
        if lit:
            self.lamps.append({"at": tuple(at + way * 0.12), "way": tuple(way), "watts": watts, "cone": cone, "group": group, "wide": size})

    def work_lamp(self, at, to, foot, watts, cone=118.0, size=1.15):
        """A big lamp hung up to work by: a can with a deep hood over it, in a yoke, on a drop pipe, with its cable looped beside. The hood is what
        one sees of it from behind, and why it does not blind anybody."""
        at, to, foot = Vector(at), Vector(to), Vector(foot)
        way = (to - at).normalized()
        s = way.cross(UP).normalized()
        t = s.cross(way)
        self.flood(at, to, watts, cone, True, None, size)
        w, h, back = size * 0.62, size * 0.48, at - way * size * 0.5
        for e, g in ((1, 1.0), (-1, 0.45)):  # over it, and a lip under it
            self.slab([back + s * w + t * h * e, back - s * w + t * h * e, at + way * size * g - s * w * 1.25 + t * h * 1.25 * e, at + way * size * g + s * w * 1.25 + t * h * 1.25 * e], 0.05, "ochre", SMALL)
        for i in (-1, 1):
            self.slab([back + s * w * i + t * h, back + s * w * i - t * h, at + way * size * 0.5 + s * w * 1.2 * i - t * h * 1.2, at + way * size * 0.95 + s * w * 1.25 * i + t * h * 1.25], 0.05, "ochre", SMALL)
            self.tube([at + s * w * 1.45 * i, at + s * w * 1.45 * i + UP * size, at + UP * size * 1.05], 0.06, "frame", 6, SMALL)
        self.tube([at + UP * size * 1.05, foot], 0.11, "frame", 8, SMALL)
        self.box(foot.x - 0.35, foot.x + 0.35, foot.y - 0.12, foot.y + 0.12, foot.z - 0.35, foot.z + 0.35, "frame", 0.04, SMALL)
        self.tube([back, back - UP * size * 0.7 + s * 0.3, back + UP * size * 0.4 + s * 0.5, foot + s * 0.25], 0.05, "rubber", 5, SMALL)

    def beacon(self, at, watts=500.0):
        """Red, and slow."""
        at = Vector(at)
        self.turned(at, UP, [(0.0, 0.0), (0.22, 0.0), (0.22, 0.18), (0.18, 0.2)], "frame", 8, SMALL)
        self.turned(at, UP, [(0.18, 0.2), (0.17, 0.48), (0.08, 0.6), (0.0, 0.62)], "red", 8, SMALL)
        self.lamps.append({"at": tuple(at + UP * 0.75), "way": (0, 1, 0), "watts": watts, "cone": 0, "group": 2, "wide": 0.3})

    def vent(self, x, y, z, wide, high, looks=1, slats=5, stain=14.0, mat="frame", deep=0.55):
        """A louvred box on her side, and what a hundred years of its breath has left on the plate, as much above it as below: nothing falls out here."""
        q = x + looks * deep
        self.box(x, q, y + high, y + high + 0.2, z - wide / 2 - 0.2, z + wide / 2 + 0.2, mat, kind=SMALL)
        self.box(x, q, y - 0.14, y, z - wide / 2 - 0.2, z + wide / 2 + 0.2, mat, kind=SMALL)
        for s in (-1, 1):
            self.box(x, q, y, y + high, z + s * wide / 2, z + s * (wide / 2 + 0.2), mat, kind=SMALL)
        for k in range(slats):
            a = y + high * (k + 0.9) / slats
            self.slab([(x, a, z - wide / 2), (x, a, z + wide / 2), (q, a - high / slats * 0.7, z + wide / 2), (q, a - high / slats * 0.7, z - wide / 2)], 0.05, mat, SMALL)
        self.box(x, x + looks * 0.05, y, y + high, z - wide / 2, z + wide / 2, "dark", kind=SMALL)
        self.stains.append({"at": (x, y, z), "n": (looks, 0, 0), "wide": wide, "long": stain, "way": (0, -1, 0), "much": 0.55, "round": high})

    def stain(self, at, n, wide, long, way=(0, -1, 0), much=0.8):
        self.stains.append({"at": tuple(at), "n": tuple(n), "wide": wide, "long": long, "way": tuple(way), "much": much})

    def doubler(self, x, z0, z1, y0, y1, mat, looks=1, tone=0.0):
        """Plate laid over plate, where it had gone thin. `tone`: 0, painted over since; a half, still in its primer; 1, still in another ship's paint."""
        a, b, t = z0, z1, x + looks * 0.09
        self.box(x - looks * 0.05, t, y0, y1, a, b, mat, kind=BIG)
        self.patches.append({"x": x, "looks": looks, "z": (a, b), "y": (y0, y1), "tone": tone})

    def sign(self, mark, at, right, up, high, lies=None):
        """Something painted: which, the middle of it, the way it reads, up, and how high it is in metres. `lies`: puts a place on it down on plate that is not flat."""
        if lies:
            self.laid[len(self.signs)] = lies
        self.signs.append((mark, Vector(at), Vector(right).normalized(), Vector(up).normalized(), high))

    def truss(self, x0, x1, y0, y1, z0, z1, bays, r, thin, mat, skip=()):
        step = (z1 - z0) / bays

        def bar(a, b, r, n):  # in four lengths: it is lit where its corners are, and it is long
            a, b = Vector(a), Vector(b)
            self.tube([a.lerp(b, i / 4) for i in range(5)], r, mat, n, SMALL)
        for x in (x0, x1):
            for y in (y0, y1):
                self.tube([(x, y, z0), (x, y, z1)], r, mat, 12, BIG)
        for k in range(bays + 1):
            z = z0 + k * step
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                bar((*a, z), (*b, z), r * 0.62, 8)
                self.box(a[0] - r * 1.25, a[0] + r * 1.25, a[1] - r * 1.25, a[1] + r * 1.25, z - r * 1.5, z + r * 1.5, mat, 0.3, SMALL)
            if k < bays:
                q, w = (z, z + step) if k % 2 == 0 else (z + step, z)
                for x in (x0, x1):
                    if (k, x) not in skip:
                        bar((x, y0, q), (x, y1, w), thin, 6)
                    self.tube([(x, (y0 + y1) / 2, z), (x, y1 if k % 2 == 0 else y0, z + step / 2)], thin * 0.55, mat, 4, SMALL)
                for y in (y0, y1):
                    bar((x0, y, q), (x1, y, w), thin, 6)

    def lattice(self, a, b, wide, mat, r=0.12, thin=0.05, every=None, sides=3, wide1=None):
        """A mast or an arm of three or four thin legs."""
        a, b = Vector(a), Vector(b)
        way, long = (b - a).normalized(), (b - a).length
        s, t = across(way)
        n = max(2, round(long / (every or wide * 1.1)))
        at = lambda k, i: a + way * long * k / n + (s * math.cos(i * math.tau / sides) + t * math.sin(i * math.tau / sides)) * (wide + ((wide1 or wide) - wide) * k / n) * 0.58
        for i in range(sides):
            self.tube([at(0, i), at(n, i)], r, mat, 5)
            for k in range(n):
                self.wire(at(k, i), at(k, i + 1), thin, mat)
                self.wire(at(k, i), at(k + 1, i + 1), thin, mat)

    # --- into Blender

    def meshes(self):
        made = {}
        for (section, kind), s in self.sections.items():
            me = bpy.data.meshes.new(section + kind)
            me.from_pydata([to_b(q) for q in s["v"]], [], s["f"])
            names = sorted(set(s["m"]))
            for name in names:
                me.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
            slot = {name: k for k, name in enumerate(names)}
            me.polygons.foreach_set("material_index", [slot[m] for m in s["m"]])
            layer = me.uv_layers.new(name="UVMap")
            layer.uv.foreach_set("vector", [c for face in s["uv"] for q in face for c in q])
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            if kind != FINE:
                me.set_sharp_from_angle(angle=math.radians(32))
            me["part"] = 0
            ob = bpy.data.objects.new(section + kind, me)
            bpy.context.collection.objects.link(ob)
            made[(section, kind)] = ob
            tone = me.attributes.new("part", "FLOAT", "FACE")
            tone.data.foreach_set("value", [(p * 0.618034) % 1.0 for p in s["p"]])
        return made
