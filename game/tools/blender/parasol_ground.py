"""The ground of the Parasol: a steel road in quilted cloth. Drawn where it lies, metres from the foot of her stem.

    blender --background --factory-startup --python tools/blender/parasol_ground.py -- <parasol_ground.blend>

tools/build_ground.sh makes everything that belongs to it. Nothing of it is baked: the cloth's pages are tools/parasol_quilt.py's, what a hundred years did to
each place is tools/parasol_plan.py's, and where things lie is parasol_lay.py, which says what is fixed.

WHAT CAN BE READ OF IT, before a line was drawn
  made     quilts of coated glass cloth, 2.4 m, sewn through to a grit shield; plates of 8 mm steel, 1.6 by 2.4, on bolts
  held     quilt to quilt by a cord through grommets; quilt to road by a strip of folded alloy that its hem is laced down behind; a cuff round each post
  touched  the middle of the road by boots, both sides of that by the wheels of 24 beds on one day, the kerb and the frames' tapes by knees
  mended   by where it is and not by which drawing it is: see parasol_plan.py
UV  : x a panel's number, y which way it is turned, in radians.  UV2: a place on the cloth's page; of steel: how far in from its edge, and along it, metres.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
import parasol_lay as lay  # noqa: E402
from fit import Raw, grab_rail, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import curve, hoop, loft, rounded, shell, skin, up  # noqa: E402
from shapes import TO_BLENDER, at, start  # noqa: E402

DRAWINGS = "ABCD"
XS = [-1.2, -1.13, -0.90, -0.60, -0.32, -0.10, -0.034, 0.034, 0.10, 0.32, 0.60, 0.90, 1.13, 1.2]
ZS = [-1.2, -1.13, -1.0, -0.80, -0.60, -0.40, -0.20, 0.0, 0.20, 0.40, 0.60, 0.80, 1.0, 1.13, 1.2]
HIGH = {}


def lift(kind, x, z):
    """How high a drawing stands at a place on it, over where it is sewn down."""
    a = HIGH[kind]
    n = a.shape[0]
    u, v = (min(max((c / lay.PANEL + 0.5) * n - 0.5, 0), n - 1.001) for c in (x, z))
    i, j = int(u), int(v)
    f, g = u - i, v - j
    return float((a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g)


def page(kind, x, z):
    """Where that is on the page: four drawings, A B over C D. In Blender a page's up is up."""
    k = DRAWINGS.index(kind)
    u, v = min(max(x / lay.PANEL + 0.5, 0.0004), 0.9996), min(max(z / lay.PANEL + 0.5, 0.0004), 0.9996)
    return (k % 2 + u) / 2, 1 - (k // 2 + v) / 2


HOLES = lay.holes()
UNDER_HEM = 0.112  # so far from an edge it lies flat, with the hem over it


def near_hole(x, z, near=1.0):
    return min((max(0.0, -lay.inside((x, z), h)) for h in HOLES), default=9.0)


def settled(kind, x, z, lx, lz):
    """How high the cloth is at a place on the deck."""
    y = lay.LAID + lift(kind, lx, lz)
    d = min(near_hole(x, z), min(abs(x + 9.0), abs(z + 26.0), abs(36.0 - x), 9.0) if True else 9)
    t = min(1.0, max(0.0, d - UNDER_HEM + 0.004) / 0.14)
    y = lay.HEM + (y - lay.HEM) * t * t * (3 - 2 * t)
    for p in lay.PRESSED:
        t = min(1.0, max(0.0, -lay.inside((x, z), p)) / 0.14)
        y = min(y, lay.LAID + 0.002 + 0.06 * t)
    for cx, cz, r in lay.CUFFS:
        t = min(1.0, max(0.0, math.hypot(x - cx, z - cz) - r * 0.8) / 0.12)
        y = min(y, lay.LAID + 0.006 + 0.06 * t)
    return y


def quilts():
    """All the panels, cut where the road and everything else that is steel goes, in pieces of four by four."""
    chunks = {}
    for x, z, kind, about, i, j in lay.panels():
        chunks.setdefault((i // 4, j // 4), []).append((x, z, kind, about, i, j))
    obs = []
    for (ci, cj), some in sorted(chunks.items()):
        bm = bmesh.new()
        told, uv = bm.loops.layers.uv.new("mark"), bm.loops.layers.uv.new("page")
        paint = bm.verts.layers.float_color.new("Color")
        for x, z, kind, about, i, j in some:
            s = -1 if about else 1
            one = bmesh.new()
            vs = [[one.verts.new((x + a, 0, z + b)) for a in XS] for b in ZS]
            for r0, r1 in zip(vs, vs[1:]):
                for a in range(len(XS) - 1):
                    one.faces.new((r0[a], r1[a], r1[a + 1], r0[a + 1]))
            cut = [h for h in HOLES if any(True for _ in (0,)) and min(p[0] for p in h) < x + 1.2 and max(p[0] for p in h) > x - 1.2 and min(p[1] for p in h) < z + 1.2 and max(p[1] for p in h) > z - 1.2]

            def slice_(px, pz, nx, nz, only=None):
                faces = [f for f in one.faces if only is None or only(f)]
                geom = list({e for f in faces for e in f.edges}) + faces + list({v for f in faces for v in f.verts})
                if geom:
                    bmesh.ops.bisect_plane(one, geom=geom, plane_co=(px, 0, pz), plane_no=(nx, 0, nz), dist=1e-4)
            for h in cut:
                x0, x1, z0, z1 = min(p[0] for p in h), max(p[0] for p in h), min(p[1] for p in h), max(p[1] for p in h)
                touches = lambda f: any(True for v in f.verts) and min(v.co.x for v in f.verts) < x1 and max(v.co.x for v in f.verts) > x0 and min(v.co.z for v in f.verts) < z1 and max(v.co.z for v in f.verts) > z0
                for a, b in zip(h, h[1:] + h[:1]):
                    slice_(a[0], a[1], b[1] - a[1], a[0] - b[0], touches)
                x0, x1, z0, z1 = x0 - UNDER_HEM, x1 + UNDER_HEM, z0 - UNDER_HEM, z1 + UNDER_HEM
                for a, b in zip(h, h[1:] + h[:1]):  # and once more along the far side of the hem
                    long = math.dist(a, b)
                    n = ((b[1] - a[1]) / long, (a[0] - b[0]) / long)
                    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if lay.inside((m[0] + n[0] * 0.02, m[1] + n[1] * 0.02), h) > 0:
                        n = (-n[0], -n[1])
                    m = (m[0] + n[0] * UNDER_HEM, m[1] + n[1] * UNDER_HEM)
                    if not any(lay.inside(m, g) > 0 for g in HOLES):
                        slice_(m[0], m[1], n[0], n[1], touches)
                gone = [f for f in one.faces if lay.inside(f.calc_center_median().xz, h) > 0]
                bmesh.ops.delete(one, geom=gone, context="FACES")
            for px, nx in ((-9.0, 1), (36.0, 1)):
                if abs(px - x) < 1.2:
                    slice_(px, 0, nx, 0)
            for pz in (-26.0, 14.0, -22.0, 22.0):
                if abs(pz - z) < 1.2:
                    slice_(0, pz, 0, 1)
            if abs(22.0 - x) < 1.2:
                slice_(22.0, 0, 1, 0)
            off = [f for f in one.faces if not lay.on_deck(*f.calc_center_median().xz)]
            bmesh.ops.delete(one, geom=off, context="FACES")
            made = {}
            for f in one.faces:
                ring = []
                for v in f.verts:
                    if v not in made:
                        lx, lz = (v.co.x - x) * s, (v.co.z - z) * s
                        made[v] = (bm.verts.new((v.co.x, settled(kind, v.co.x, v.co.z, lx, lz), v.co.z)), page(kind, lx, lz))
                        made[v][0][paint] = (1, 0, ((i * 19 + j) * 0.618034) % 1.0, 1)
                    ring.append(made[v])
                try:
                    g = bm.faces.new([r[0] for r in ring])
                except ValueError:
                    continue
                g.smooth = True
                for l, r in zip(g.loops, ring):
                    l[uv].uv, l[told].uv = r[1], (float(i * 20 + j), math.pi if about else 0.0)
            one.free()
        bm.normal_update()
        for f in bm.faces:
            if f.normal.y < 0:
                f.normal_flip()
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        if not bm.faces:
            bm.free()
            continue
        obs.append(put(bm, f"Quilt{ci}{cj}", ["para_cloth"]))
    return obs


def put(bm, name, mats, page_="quilt"):
    bm.transform(TO_BLENDER)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["page"], ob["across"] = page_, 1.0
    return ob


# --- where cloth meets steel ------------------------------------------------------------------------------

def edges():
    """Every length of edge that has cloth outside it: its hole's ring, from, to, and whether each end is a corner of that ring."""
    out = []
    for n, h in enumerate(HOLES):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, h[1:] + h[:1]))
        ring = h if area > 0 else h[::-1]
        for k in range(len(ring)):
            a, b = ring[k], ring[(k + 1) % len(ring)]
            long = math.dist(a, b)
            if long < 0.02:
                continue
            ux, uz = (b[0] - a[0]) / long, (b[1] - a[1]) / long
            ox, oz = uz, -ux  # away from the hole
            m = max(1, round(long / 0.05))
            runs, open_ = [], None
            for i in range(m):
                t = (i + 0.5) / m * long
                p = (a[0] + ux * t + ox * 0.045, a[1] + uz * t + oz * 0.045)
                free = lay.on_deck(*p, -0.01) and not any(g != n and lay.inside(p, HOLES[g]) > -0.002 for g in range(len(HOLES)))
                if free and open_ is None:
                    open_ = i
                if not free and open_ is not None:
                    runs.append((open_, i))
                    open_ = None
            if open_ is not None:
                runs.append((open_, m))
            free_at = lambda q: lay.on_deck(*q, -0.01) and not any(g != n and lay.inside(q, HOLES[g]) > -0.002 for g in range(len(HOLES)))

            def end(t, w, k_):
                """In a mitre with the next edge of the same ring; cut back where something else is in the way; square where a next plate goes on."""
                c = (a[0] + ux * t, a[1] + uz * t)
                if not free_at((c[0] + ux * w * 0.05 + ox * 0.045, c[1] + uz * w * 0.05 + oz * 0.045)):
                    return -1.0
                if k_ is None:
                    return 0.0
                p_, q_ = ring[(k_ - 1) % len(ring)], ring[k_]
                r_ = ring[(k_ + 1) % len(ring)]
                far_ = r_ if w > 0 else p_
                L = math.dist(q_, far_)
                vx, vz = (far_[0] - q_[0]) / L, (far_[1] - q_[1]) / L
                nx, nz = (vz, -vx) if w > 0 else (-vz, vx)
                return corner(ring, k_) if free_at((q_[0] + vx * 0.05 + nx * 0.045, q_[1] + vz * 0.05 + nz * 0.045)) else 0.0
            for i, j in runs:
                out.append((n, (a[0] + ux * long * i / m, a[1] + uz * long * i / m), (a[0] + ux * long * j / m, a[1] + uz * long * j / m), (ox, oz),
                            end(long * i / m, -1, k if i == 0 else None), end(long * j / m, 1, (k + 1) % len(ring) if j == m else None)))
    return out


def corner(ring, k):
    """How much further along a strip has to go, for each metre it is out from the edge, to meet its neighbour in a mitre."""
    a, b, c = Vector(ring[k - 1]), Vector(ring[k]), Vector(ring[(k + 1) % len(ring)])
    turn = (b - a).angle_signed(c - b, 0.0)
    return math.tan(abs(turn) / 2) if abs(turn) < 2.2 else 0.0


PROFILE = [(0.0, -0.012), (0.0, 0.066), (0.003, 0.0705), (0.034, 0.0705), (0.0375, 0.067), (0.0375, 0.054)]  # out from the edge, and up


def kerbs(duct_holes):
    """The strip of folded alloy, and the hem of the cloth laced down behind it."""
    p = Raw("Kerbs")
    bm = bmesh.new()
    told, uv = bm.loops.layers.uv.new("mark"), bm.loops.layers.uv.new("page")
    paint = bm.verts.layers.float_color.new("Color")
    q = random.Random(4)
    for n, a, b, o, ca, cb in edges():
        a, b, o = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])), Vector((o[0], 0, o[1]))
        long, way = (b - a).length, (b - a).normalized()
        soft = n in duct_holes
        base = 0.0 if soft else PROFILE[3][0]
        if not soft:  # in lengths of 2.4 m, no two of them quite in line
            cuts = [0.0] + [k * long / max(1, round(long / 2.4)) for k in range(1, max(1, round(long / 2.4)))] + [long]
            for t0, t1 in zip(cuts, cuts[1:]):
                off, tip = q.uniform(-0.0012, 0.0012), q.uniform(-0.0012, 0.0012)
                rows = []
                for t, c, g in ((t0, -ca if t0 == 0 else 0.0, 0.0 if t0 == 0 else 0.0016), (t1, cb if t1 == long else 0.0, 0.0 if t1 == long else -0.0016)):
                    rows.append([a + way * (t + g + c * d) + o * (d + off) + Vector((0, y + tip, 0)) for d, y in PROFILE])
                strip(p, "para_kerb", rows, PROFILE, t1 - t0)
                for k in range(max(1, int((t1 - t0) / 0.60))):
                    t = t0 + (k + 0.5) * (t1 - t0) / max(1, int((t1 - t0) / 0.60))
                    c = a + way * t + o * (0.0185 + off)
                    head(p, at(c.x, 0.0705 + tip, c.z, q.uniform(0, 90)), 0.0085)
        # The hem: a hand's breadth of the page's own edge, with its grommets, and the cord that goes over the kerb.
        if long + (min(ca, 0.0) + min(cb, 0.0)) * (base + 0.104) < 0.03:
            continue  # its neighbours lie over all of it
        kind = q.choice(DRAWINGS)
        m = max(1, round(long / 0.6))
        shift = q.randrange(0, 12) * 0.15
        angle = math.atan2(way.z, way.x) - math.pi / 2   # its page runs down z as the strip runs along `way`, and out from the edge is -x
        flip = 1 if (Vector((math.cos(angle), 0, math.sin(angle))).dot(o) < 0) else -1
        for k in range(m):
            t0, t1 = long * k / m, long * (k + 1) / m
            w0 = (shift + t0) % 2.0 - 1.1
            quad = []
            for d, y in ((base - 0.002, lay.HEM + 0.0045), (base + 0.050, lay.HEM + 0.0060), (base + 0.104, lay.HEM + 0.0035)):
                for t, c, w in ((t0, -ca if k == 0 else 0.0, w0), (t1, cb if k == m - 1 else 0.0, w0 + t1 - t0)):
                    v = bm.verts.new(a + way * (t + c * d) + o * d + Vector((0, y, 0)))
                    v[paint] = (1, 0, (n * 0.37) % 1.0, 1)
                    quad.append((v, page(kind, 1.2 - (d - base), w * flip)))
            for r in (0, 2):
                f = bm.faces.new([quad[r + i][0] for i in (0, 1, 3, 2)])
                f.smooth = True
                for l, i in zip(f.loops, (0, 1, 3, 2)):
                    l[uv].uv, l[told].uv = quad[r + i][1], (-1.0, angle + (0 if flip > 0 else math.pi))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y < 0:
            f.normal_flip()
    return [done(p), put(bm, "Hems", ["para_cloth"])]


def strip(p, mat, rows, profile, long):
    """A length of a folded strip; how far each place on it is from an edge goes on its page."""
    slot = p._slot(mat)
    far = [min(math.dist(profile[1], c), math.dist(profile[4], c)) if 0 < k < 5 else 0.05 for k, c in enumerate(profile)]
    vs = [[p.bm.verts.new(c) for c in r] for r in rows]
    for k in range(len(profile) - 1):
        f = p.bm.faces.new((vs[0][k], vs[1][k], vs[1][k + 1], vs[0][k + 1]))
        f.material_index, f.smooth = slot, False
        p.lay(f, [(far[k], 0), (far[k], long), (far[k + 1], long), (far[k + 1], 0)])
        c = f.calc_center_median()
        n = (rows[0][3] - rows[0][2]).normalized() if k == 4 else (rows[0][2] - rows[0][3]).normalized() if k == 0 else Vector((0, 1, 0))
        p.inward.append((f, c + n * 5 + Vector((0, 0.5, 0))))


def head(p, where, r):
    """A bolt let in flush, with a hexagon in it."""
    slot = [p._slot("para_bolt"), p._slot("shadow")]
    rings = [(r, -0.001), (r * 0.94, 0.0012), (r * 0.46, 0.0012), (r * 0.42, -0.0024)]
    vs = [[p.bm.verts.new(where @ Vector((math.cos(k * math.tau / n) * a, y, math.sin(k * math.tau / n) * a))) for k in range(n)] for n, (a, y) in ((8, rings[0]), (8, rings[1]))]
    for k in range(8):
        f = p.bm.faces.new((vs[0][k], vs[0][(k + 1) % 8], vs[1][(k + 1) % 8], vs[1][k]))
        f.material_index, f.smooth = slot[0], False
        p.lay(f, [(0.0, 0), (0.0, 1), (0.002, 1), (0.002, 0)])
        p.inward.append((f, f.calc_center_median() + (where.to_3x3() @ Vector((0, 9, 0)))))
    for ring, mat in ((vs[1], 0), ([p.bm.verts.new(where @ Vector((math.cos(k * math.tau / 6) * rings[2][0], 0.0016, math.sin(k * math.tau / 6) * rings[2][0]))) for k in range(6)], 1)):
        f = p.bm.faces.new(ring)
        f.material_index, f.smooth = slot[mat], False
        p.lay(f, [(0.004, 0.5)] * len(ring))
        p.inward.append((f, f.calc_center_median() + (where.to_3x3() @ Vector((0, 9, 0)))))


def done(p, page_="steel"):
    ob = p.done()
    ob.modifiers.clear()
    ob["page"], ob["across"] = page_, 1.0
    return ob


# --- cloth on what stands ------------------------------------------------------------------------------------

WARD, BACK = 36.0, 0.026                              # the ward's wall, and how far off it the cloth is sewn to its frames
GONE = (8.85, 10.50, 1.28, 2.40)                       # the one that was taken to mend something with: from z to z, from y to y
SCREEN = {0: "A", 2: "C", 4: "B", 6: "D"}              # which sides of the round house wear cloth; the others are folded plate: HOUSE in mill_parasol_deck.gd


def hung(bm, number, kind, foot, out, wide, high, w0=0.0, w1=1.0, hole=None, drawn=None):
    """A panel on a wall. `foot`: the middle of its lower edge; `out`: which way it looks; `w0`, `w1`: how much of its breadth is there. UV.x from 1000 on: it stands.
    `drawn`: how much of the drawing that is, if not as much as fits."""
    told, uv = (bm.loops.layers.uv.get(n) or bm.loops.layers.uv.new(n) for n in ("mark", "page"))
    paint = bm.verts.layers.float_color.get("Color") or bm.verts.layers.float_color.new("Color")
    foot, out = Vector(foot), Vector(out).normalized()
    side, one = Vector((0, 1, 0)).cross(out), bmesh.new()
    a0, a1 = (w0 - 0.5) * 2.4, (w1 - 0.5) * 2.4
    xs = [c for c in XS if a0 < c < a1]
    xs = [a0, *[c for c in xs if a0 + 0.02 < c < a1 - 0.02], a1]
    if hole:
        xs = sorted({*[c for c in xs if min(abs(c - h) for h in hole[:2]) > 0.03 or c in (a0, a1)], *[h for h in hole[:2] if a0 < h < a1]})
    zs = sorted({*[c for c in ZS if not hole or min(abs(c - h) for h in hole[2:]) > 0.03 or abs(c) == 1.2], *([h for h in hole[2:]] if hole else [])})
    grid = []
    for z in zs:
        row = []
        for x in xs:
            edge = min(1.0, min(x - a0, a1 - x, z + 1.2, 1.2 - z, *([max(hole[0] - x, x - hole[1], hole[2] - z, z - hole[3], 0)] if hole else [9])) / 0.12)
            y = BACK + 0.006 + (lift(kind, x, z)) * (0.35 + 0.65 * edge)
            v = bm.verts.new(foot + side * (x / 2.4 * wide) + Vector((0, (0.5 - z / 2.4) * high, 0)) + out * y)
            v[paint] = (1, 0, (number * 0.618) % 1.0, 1)
            row.append((v, page(kind, x, z)))
        grid.append(row)
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if hole and hole[0] < cx < hole[1] and hole[2] < cz < hole[3]:
                continue
            f = bm.faces.new([grid[j][i][0], grid[j + 1][i][0], grid[j + 1][i + 1][0], grid[j][i + 1][0]])
            f.smooth = True
            f.normal_update()
            if f.normal.dot(out) < 0:
                f.normal_flip()
            put_ = {v: q for v, q in (grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1])}
            for l in f.loops:
                l[uv].uv, l[told].uv = put_[l.vert], (1000.0 + number, math.atan2(out.z, out.x))
    one.free()


def walls():
    """The ward's side from her door to her far end, and four sides of the screen round the stem."""
    bm = bmesh.new()
    y0, high = 0.10, 2.31
    for k in range(15):
        z0, z1 = -20.4 + 2.4 * k, min(-20.4 + 2.4 * (k + 1), 13.86)
        hole = None
        if z0 < GONE[1] and z1 > GONE[0]:
            hole = (max(-1.21, GONE[0] - z0 - 1.2), min(1.21, GONE[1] - z0 - 1.2), -1.21 if GONE[3] > y0 + high - 0.05 else (y0 + high - GONE[3]) / high * 2.4 - 1.2, (y0 + high - GONE[2]) / high * 2.4 - 1.2)
        hung(bm, k + 1, "ACBADCAB"[k % 8], (WARD, y0, z0 + 1.2), (-1, 0, 0), 2.4, high, 0.0, (z1 - z0) / 2.4, hole)
    ward = put(bm, "WardCloth", ["para_cloth"])
    bm = bmesh.new()
    for k, kind in SCREEN.items():
        a = (k + 1.5) * math.tau / 12
        n = Vector((math.cos(a), 0, math.sin(a)))
        hung(bm, 40 + k, kind, n * 3.558 + Vector((0, 0.072, 0)), n, 1.852, 2.17)
    return [ward, put(bm, "ScreenCloth", ["para_cloth"]), shutters()]


SHUTS = [-19.5, -18.3, -17.1, -14.7, -13.5, -9.1, -6.3, -5.1, -3.9, -2.7, -1.5, 0.9, 5.7, 6.9, 8.1, 11.4, 12.6]
SHUT_AT = 1.205


def shutters():
    """A row of little shutters, one to each two beds inside, all closed; and the cord through their grips, which was for whoever had to find the way along
    this wall with the light on it and their eyes shut."""
    p = Raw("Shutters")
    at_ = lambda z, y, d: Vector((WARD - d, y, z))
    q = random.Random(2)
    for z in SHUTS:
        w = at(WARD - BACK - 0.022, SHUT_AT, z, -90)
        shell(p, "para_kerb", w @ at(0, 0, 0.0), (0.44, 0.26, 0.020), 0.030, 0.003)
        shell(p, "para_ward", w @ at(0, 0, 0.012), (0.372, 0.196, 0.014), 0.022, 0.003)
        for s in (-1, 1):
            p.tube("steel", w @ Vector((s * 0.10 - 0.035, 0.098, 0.020)), w @ Vector((s * 0.10 + 0.035, 0.098, 0.020)), 0.008, 7)
            for h in (-1, 1):
                nut(p, w @ at(s * 0.203, h * 0.108, 0.010, 0, 90), 0.0055)
        p.pipe("tag_red", [w @ Vector(c) for c in ((-0.062, -0.058, 0.016), (-0.062, -0.058, 0.060), (0.062, -0.058, 0.060), (0.062, -0.058, 0.016))], 0.0075, 0.020, 7)
    line, prev = [], None
    for z in SHUTS:
        if prev is not None:
            far = z - prev
            sag = 0.012 + 0.016 * far + q.uniform(-0.004, 0.010)
            for t in (0.25, 0.5, 0.75):
                line.append(at_(prev + far * t, SHUT_AT - 0.050 - sag * 4 * t * (1 - t), 0.092))
        line.append(at_(z - 0.03, SHUT_AT - 0.048, 0.090))
        line.append(at_(z + 0.03, SHUT_AT - 0.048, 0.090))
        prev = z
    n = len(line)
    rings = []
    for k, c in enumerate(line):
        rings.append([c + Vector((math.cos(h * math.tau / 5) * 0.0042, math.sin(h * math.tau / 5) * 0.0042, 0)) for h in range(5)])
    # Nobody led it through the alcoves: it was tied off at each side of them.
    parts, cur = [], [rings[0]]
    for a, b in zip(rings, rings[1:]):
        mid = (a[0].z + b[0].z) / 2
        if -13.1 < mid < -9.6 or 1.7 < mid < 5.2:
            if len(cur) > 1:
                parts.append(cur)
            cur = [b]
        else:
            cur.append(b)
    for part in [*parts, cur]:
        if len(part) > 1:
            skin(p, "cord", part, smooth=True)
    return done(p)


# --- the road ---------------------------------------------------------------------------------------------

def inset(ring, by):
    out = []
    for k in range(len(ring)):
        a, b, c = Vector(ring[k - 1]), Vector(ring[k]), Vector(ring[(k + 1) % len(ring)])
        u, v = (b - a).normalized(), (c - b).normalized()
        n, m = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        w = (n + m)
        w = w / max(0.35, w.dot(n))
        out.append(tuple(b + w * by))
    return out


def plate(p, ring, seed, mat="para_road", bolts=True, tilt=0.0011):
    """One plate of the road, its edges ground off, on its bolts. Its top is nought, near enough."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    ring = ring if area > 0 else ring[::-1]
    q = random.Random(seed)
    cx, cz = sum(c[0] for c in ring) / len(ring), sum(c[1] for c in ring) / len(ring)
    ax, az, y0 = q.uniform(-tilt, tilt), q.uniform(-tilt, tilt), q.uniform(-0.0012, 0.0004)
    high = lambda c, d: y0 + (c[0] - cx) * ax + (c[1] - cz) * az - d
    slot, vs = p._slot(mat), []
    for by, d in ((0.0035, 0.020), (0.0035, 0.0028), (0.0062, 0.0), (0.060, 0.0)):
        r = inset(ring, by)
        vs.append([(p.bm.verts.new((c[0], high(c, d), c[1])), by) for c in r])
    n = len(ring)
    for k, (r0, r1) in enumerate(zip(vs, vs[1:])):
        for i in range(n):
            j = (i + 1) % n
            f = p.bm.faces.new((r0[i][0], r0[j][0], r1[j][0], r1[i][0]))
            f.material_index, f.smooth = slot, False
            e = (0.0, 0.0, 0.001, 0.055)
            p.lay(f, [(e[k], seed), (e[k], seed), (e[k + 1], seed), (e[k + 1], seed)])
            c = f.calc_center_median()
            p.inward.append((f, Vector((c.x + (c.x - cx) * 9, 9, c.z + (c.z - cz) * 9)) if k < 1 else c + Vector((0, 9, 0))))
    f = p.bm.faces.new([v[0] for v in vs[-1]])
    f.material_index, f.smooth = slot, False
    p.lay(f, [(0.055, seed)] * n)
    p.inward.append((f, f.calc_center_median() + Vector((0, 9, 0))))
    if bolts:
        for c in inset(ring, 0.075):
            head(p, at(c[0], high(c, 0) + 0.0002, c[1], q.uniform(0, 60)), 0.0135)
        for a, b in zip(inset(ring, 0.075), inset(ring, 0.075)[1:] + inset(ring, 0.075)[:1]):
            if math.dist(a, b) > 1.6:
                c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                head(p, at(c[0], high(c, 0) + 0.0002, c[1], q.uniform(0, 60)), 0.0135)


def under(p, ring):
    """What one sees down a joint: dark, and a hand below."""
    f = p.bm.faces.new([p.bm.verts.new((c[0], -0.021, c[1])) for c in ring])
    f.material_index = p._slot("shadow")
    p.lay(f, [(0.05, 0)] * len(ring))
    p.inward.append((f, f.calc_center_median() + Vector((0, 9, 0))))


def road():
    p, n = Raw("Road"), 0
    for name, plates in lay.ROADS.items():
        for ring in plates:
            n += 1
            under(p, ring)
            plate(p, ring, n, bolts=name != "sill")
    # A socket to stand in, by the kerb, every other plate: two hands of slot with a lip, where a heel is turned to lock.
    for (x, z, yaw) in SOCKETS:
        socket(p, at(x, 0.0, z, yaw))
    return done(p)


SOCKETS = [(5.75, -13.35, -19), (4.10, -8.55, -19), (6.9, -1.98, 0), (11.6, -3.02, 0), (16.9, -1.98, 0), (23.52, -5.9, 90), (22.48, 1.2, 90), (23.52, 6.1, 90), (22.48, 10.6, 90), (27.6, 14.12, 0), (32.4, 15.08, 0), (18.7, -12.5, 0)]


def socket(p, w):
    ring = rounded(0.30, 0.115, 0.045, 5)
    slot = p._slot("para_bolt")
    rows = []
    for k, y in ((1.0, -0.0005), (0.985, 0.0032), (0.80, 0.0032)):
        rows.append([w @ Vector((a - (1 - k) * 0.0575 * (1 if a > 0 else -1), y, b * k)) for a, b in ring])
    rows.append([w @ Vector((a * 0.88, -0.010, b * 0.74)) for a, b in ring])
    vs = [[p.bm.verts.new(c) for c in r] for r in rows]
    m = len(ring)
    for k in range(3):
        for i in range(m):
            f = p.bm.faces.new((vs[k][i], vs[k][(i + 1) % m], vs[k + 1][(i + 1) % m], vs[k + 1][i]))
            f.material_index, f.smooth = slot, False
            p.lay(f, [((0.0, 0.0, 0.004, 0.0)[k], 0)] * 2 + [((0.0, 0.0, 0.004, 0.0)[k + 1], 0)] * 2)
            p.inward.append((f, w @ Vector((0, 9, 0))))
    f = p.bm.faces.new([p.bm.verts.new(w @ Vector((a * 0.9, 0.0008, b * 0.78))) for a, b in ring])
    f.material_index = p._slot("shadow")
    p.lay(f, [(0.05, 0)] * m)
    p.inward.append((f, w @ Vector((0, 9, 0))))
    for s in (-1, 1):
        head(p, w @ at(s * 0.128, 0.0032, 0), 0.006)


def floors():
    """Steel to stand on that is not road: in the house, in the linen room, under whatever is bolted down."""
    p, n = Raw("Floors"), 200
    for name, plates in lay.FLOORS.items():
        for ring in plates:
            n += 1
            under(p, ring)
            plate(p, ring, n, "para_floor", name != "house" or n % 2 == 0)
    for ring in lay.PANS:
        n += 1
        under(p, ring)
        plate(p, ring, n, "para_floor", bolts=False)
    return done(p)


def ducts():
    """The cover over the stem's cables, in lengths, each let a finger's breadth from the next. It lies on the cloth, and goes under the road along the rail."""
    p = Raw("Ducts")
    line = [(-0.200, 0.000), (-0.165, 0.026), (-0.150, 0.030), (0.150, 0.030), (0.165, 0.026), (0.200, 0.000)]
    runs = [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n, lay.LAID, lay.LAID) for a, b in lay.DUCT[2] for n in [round((b - a) / 1.55)] for k in range(n)]
    # In the house it lies on her floor, from where the cables come out of the stem, and its last length climbs on to the cloth.
    for k, (a, b, low, high) in enumerate([(1.125, 2.21, 0.0, 0.0), (2.21, 3.30, 0.0, 0.0), (3.30, lay.DUCT[2][0][0], 0.0, lay.LAID)] + runs):
        x0, x1 = a + 0.0025, b - 0.0025
        q, tip = random.Random(k), []
        for x, on in ((x0, low), (x1, high)):
            off, up_ = q.uniform(-0.003, 0.003), q.uniform(0, 0.0015)
            tip.append([Vector((x, on + 0.001 + y + up_, z + off)) for z, y in line])
        strip(p, "para_duct", tip, [Vector((0, y, z)) for z, y in line], x1 - x0)
        for r, way in zip(tip, (-1, 1)):
            f = p.bm.faces.new([p.bm.verts.new(c) for c in r])
            f.material_index, f.smooth = p._slot("para_duct"), False
            p.lay(f, [(0.0, 0)] * 6)
            p.inward.append((f, f.calc_center_median() + Vector((way * 5, 0, 0))))
        for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
            for z in (-0.125, 0.125) if low == high else ():
                head(p, at(x, low + 0.0318, z, q.uniform(0, 60)), 0.0105)
    return done(p)


# --- what stands in it ------------------------------------------------------------------------------------

def cuffs():
    """Cloth gathered round the foot of a post, tied with a turn of cord, its skirt sewn flat."""
    p = Raw("Cuffs")
    for k, (x, z, r) in enumerate(lay.CUFFS):
        q = random.Random(k)
        rows, n = [], 22
        tall = 0.075 if r < 0.15 else 0.05
        turn = q.uniform(0, 6)
        for t, (a, y) in enumerate(((r + 0.030, lay.LAID - 0.004), (r + 0.012, lay.LAID + 0.010), (r * 0.74, lay.LAID + 0.013), (r * 0.50, lay.LAID + tall * 0.45), (0.036, lay.LAID + tall), (0.031, lay.LAID + tall + 0.008), (0.039, lay.LAID + tall + 0.022), (0.026, lay.LAID + tall + 0.019))):
            deep = (0, 0.03, 0.10, 0.16, 0.13, 0.05, 0.16, 0.10)[t]
            rows.append([Vector((x + math.sin(i * math.tau / n) * a * (1 + deep * (math.sin(i * math.tau / n * 7 + turn) * 0.6 + math.sin(i * math.tau / n * 11 + turn * 2) * 0.5)), y + (0.002 if t in (1, 2) else 0.004) * math.sin(i * 2.1 + turn) * (t > 0), z + math.cos(i * math.tau / n) * a * (1 + deep * math.sin(i * math.tau / n * 7 + turn) * 0.8))) for i in range(n)])
        skin(p, "para_cuff", rows, ends=False, smooth=True)
        hoop(p, "cord", at(x, lay.LAID + tall + 0.006, z), 0.0345, 0.0036, 10, 4)
        hoop(p, "cord", at(x, lay.LAID + tall + 0.012, z, 40, 5), 0.0345, 0.0036, 10, 4)
    return done(p)


VENTS = [(-3.6, -13.4, 20), (12.4, -5.9, 0), (9.6, 5.6, 45), (30.9, 5.0, 10), (30.6, -18.4, 0), (-4.4, 6.2, 70)]
PIPES = [(15.9, -4.35, 0), (28.9, 8.9, 90), (-2.9, -19.6, 40)]


def vents():
    """What she breathed out by: a low hat on a collar; and a standpipe with two capped mouths. Each comes up through a cuff of its own."""
    p = Raw("Vents")
    for k, (x, z, yaw) in enumerate(VENTS):
        w = at(x, 0, z, yaw)
        p.lathe("para_cuff", w, [(0.40, lay.LAID - 0.004), (0.375, lay.LAID + 0.014), (0.30, lay.LAID + 0.020), (0.246, lay.LAID + 0.050), (0.238, lay.LAID + 0.075)], 32)
        hoop(p, "strap", w @ up(0, lay.LAID + 0.064), 0.243, 0.006, 32, 5)
        p.lathe("para_pale", w, [(0.236, 0.04), (0.236, 0.168), (0.228, 0.174), (0.10, 0.174)], 32)
        for i in range(8):
            p.box("para_frame", w @ at(yaw=i * 45) @ at(0.205, 0.186, 0), (0.05, 0.030, 0.016), 0.002)
        p.lathe("para_pale", w, [(0.0, 0.196), (0.262, 0.196), (0.272, 0.192), (0.276, 0.198), (0.270, 0.212), (0.232, 0.228), (0.10, 0.238), (0.0, 0.239)], 36)
        for i in range(6):
            head(p, w @ at(yaw=i * 60 + 12) @ at(0.216, 0.2305, 0, 0, 0, -13), 0.009)
    for k, (x, z, yaw) in enumerate(PIPES):
        w = at(x, 0, z, yaw)
        p.lathe("para_cuff", w, [(0.24, lay.LAID - 0.004), (0.225, lay.LAID + 0.012), (0.13, lay.LAID + 0.022), (0.070, lay.LAID + 0.075), (0.064, lay.LAID + 0.10)], 28)
        hoop(p, "cord", w @ up(0, lay.LAID + 0.088), 0.0665, 0.004, 20, 5)
        p.lathe("para_frame", w, [(0.0, 0.03), (0.057, 0.03), (0.057, 0.36), (0.075, 0.362), (0.075, 0.384), (0.057, 0.386), (0.057, 0.44), (0.040, 0.456), (0.0, 0.458)], 20)
        for s in (-1, 1):
            c = w @ at(0, 0.30, 0, 0, 0, -90 * s)
            p.lathe("para_frame", c, [(0.040, 0.03), (0.040, 0.115), (0.056, 0.117), (0.056, 0.133), (0.0, 0.133)], 16)
            p.lathe("para_rail", c, [(0.052, 0.134), (0.054, 0.168), (0.045, 0.176), (0.0, 0.177)], 14)
            for i in range(3):
                p.box("para_rail", c @ at(yaw=i * 120) @ at(0.055, 0.152, 0), (0.020, 0.018, 0.014), 0.003)
        c = w @ at(0, 0.458, 0)
        p.tube("steel", c @ Vector((0, -0.01, 0)), c @ Vector((0, 0.045, 0)), 0.009, 8)
        hoop(p, "tag_red", c @ up(0, 0.045), 0.062, 0.0075, 24, 8)
        for i in range(3):
            v = c @ at(yaw=i * 120)
            p.tube("tag_red", v @ Vector((0.0, 0.045, 0)), v @ Vector((0.058, 0.045, 0)), 0.005, 6)
    return done(p, "steel")


GRABS = [(8.55, -13.55, 71), (4.02, -4.95, 71), (9.0, -3.345, 0), (14.4, -1.655, 0), (19.4, -3.345, 0), (23.845, -4.4, 90), (23.845, 3.1, 90), (23.845, 9.0, 90), (26.0, 13.755, 0), (30.8, 13.755, 0), (34.2, 13.755, 0), (17.5, -11.155, 0)]


def grabs():
    """Bars to hold on by, low, along the kerb, for whoever had lost his feet."""
    p = Raw("Grabs")
    for x, z, yaw in GRABS:
        grab_rail(p, at(x, 0.0715, z, yaw, -90), 0.42, "para_rail", 0.070)
    return done(p)


def draw():
    """All of it, where it lies. tools/parasol_quilt.py has to have been."""
    with np.load(Path(__file__).resolve().parents[2] / "assets/models/parasol_ground/high.npz") as f:
        HIGH.update({k: f[k].astype(np.float32) for k in DRAWINGS})
    over = range(len(HOLES) - len(lay.DUCT[2]), len(HOLES))
    return [*quilts(), *walls(), *kerbs(set(over)), road(), floors(), ducts(), cuffs(), vents(), grabs()]


def main(out):
    start()
    obs = draw()
    these = [ob for ob in obs if ob.name in ("Cuffs", "Vents", "Grabs", "Shutters")]
    wide = lay_out(these, 2048, cell=1.7, ways="xyz")
    for ob in these:
        ob["across"] = wide
    total = 0
    for ob in obs:
        n = sum(len(f.vertices) - 2 for f in ob.data.polygons)
        total += n
        if not ob.name.startswith("Quilt"):
            print(f"{ob.name}: {n} triangles", flush=True)
    print(f"wrote the ground: {total} triangles", flush=True)
    s = bpy.context.scene
    s["lane"], s["dark"], s["lit"], s["shaft"] = [0.0, 100.0], 1, "[]", 1
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
