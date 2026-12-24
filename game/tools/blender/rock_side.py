"""Where the ship meets the asteroid: the torn bay and the round port in the hall's wall, the hull as it looks from
outside, one of the clamps that hold it there, and what is carried about in the diggings.

blender --background --factory-startup --python tools/blender/rock_side.py -- <out.glb>
Breach and WallPort are drawn as the hall's WallLower pieces are: x along the wall, y up, +z into the hall, and
they take the place of one. Behind z -0.43, where those stop, these two go on through the hull to z -1.70.
HullOut* are eight metres of the ship's skin seen from outside, their back at z 0, facing +z away from the ship;
the courses at STRAKES run through them all, so that any two stand side by side.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import parts  # noqa: E402
import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from mill_hall import BAY, flange, in_wall, rock, sleeve, trunk, wall_plate  # noqa: E402
from parts import (FACE, bend, bezel, bolt_head, clamp, curve, eye, flex, gland, grab, handrail, hatch, hoop, knuckle, limb,  # noqa: E402
                   loft, moved, octagon, pierced, pod, pressed, roll, rounded, shell, skin, soften, stud, sunk, up, vent)
from shapes import Piece, aim, at, export, start  # noqa: E402

OUT = -1.70  # the back of a wall piece that goes right through the hull
PORT = (0.0, 1.62)  # middle of the round port
CLEAR, BORE, LEAF = 1.50, 1.62, 1.60  # radius: what is kept clear, the bore, the door
TEETH, PITCH = 48, 1.56  # of the door, and the radius it rolls on
SLOT = (-1.12, -0.66)  # the door's place in the thickness of the wall
# How much of each mesh is kept: thinned as the droids are, rims and rounds last.
KEEP |= {"WallPort": 0.68, "HullOut0": 0.88, "HullOut1": 0.88, "HullOut2": 0.92, "HullOutPort": 0.80, "PortLeaf": 0.50, "Jaw": 0.92, "Rig": 0.56, "Trolley": 0.62, "PartDrill": 0.78}
STRAKES = ((-1.75, 0.80), (8.55, 1.05), (15.9, 0.70))  # rubbing courses along the hull: middle and height


def arc(x, y, r, a0, a1, n=24):
    """Points round x, y from a0 to a1, degrees from +x."""
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def ringed(x, y, r, n=40):
    return arc(x, y, r, 0, 360, n)[:-1]


def rect(x0, x1, y0, y1):
    return [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]


def sweep(p, mat, line, sizes, side=(1, 0, 0), n=3, ends=True):
    """A body drawn along a line of points through rounded outlines (wide, high, corner). `side` is which way wide goes."""
    pts, rings, s = [Vector(q) for q in line], [], Vector(side).normalized()
    for k, (c, (w, h, r)) in enumerate(zip(pts, sizes)):
        way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        x = (s - way * s.dot(way)).normalized()
        y = way.cross(x)
        rings.append([c + x * a + y * b for a, b in rounded(w, h, r, n)])
    skin(p, mat, rings, ends)


def moulded(p, mat, where, outline, depth, openings=(), soft=0.014):
    """A thick plate of any outline, its rims rolled. Unlike the one in parts it does not mind which way round it is drawn."""
    pierced(p, mat, where, outline, openings, depth, soft)


def set_down(p, where, draw):
    """Whatever solid shapes draw() makes at the origin, set down at `where`."""
    bend(p, draw, lambda q: where @ q)


def wear_rims(p, width=0.012, least=0.004):
    """As in parts, but where a face comes to a needle point the border would shoot off past its end. Such points are drawn back."""
    old = KDTree(len(p.bm.verts))
    for k, v in enumerate(p.bm.verts):
        old.insert(v.co, k)
    old.balance()
    parts.wear_rims(p, width, least)
    lost = {v for v in p.bm.verts if old.find(v.co)[2] > width * 3}
    for v in lost:
        near = [e.other_vert(v).co for e in v.link_edges if e.other_vert(v) not in lost]
        v.co = sum(near, Vector()) / len(near) if near else old.find(v.co)[0]


# --- torn metal ------------------------------------------------------------------------------

def torn_end(p, mat, line, section, seed, tear=0.12, flare=1.0, wall=0.035, side=(1, 0, 0), inside="shadow"):
    """A hollow length of anything, whole at its first point and ripped open at its last."""
    r, pts, rings, x = random.Random(seed), [Vector(q) for q in line], [], Vector(side)
    big = max(max(abs(a), abs(b)) for a, b in section)
    for k, c in enumerate(pts):
        way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        x = (x - way * x.dot(way)).normalized()
        rings.append([c + (x * a + way.cross(x) * b) for a, b in section])
    y, end, n = way.cross(x), pts[-1], len(section)
    rip, k = [], 0
    while k < n:  # the rip goes along in teeth: one deep notch, one long tongue
        rip.append(r.uniform(-1.0, -0.2) if k % 2 else r.uniform(0.2, 1.0))
        k += 1
    rip = [(rip[(k - 1) % n] * 0.3 + rip[k] * 0.7) * tear for k in range(n)]
    out = [end + (x * a + y * b) * (1 + (flare - 1) * (0.5 + 0.5 * math.sin(k * 2.1 + seed))) + way * rip[k] for k, (a, b) in enumerate(section)]
    lip = [q - (x * a + y * b).normalized() * wall for q, (a, b) in zip(out, section)]
    skin(p, mat, rings + [out, lip], ends=False)
    deep = [end - way * big * 1.2 + (x * a + y * b) * (1 - wall / big) for a, b in section]
    skin(p, inside, [lip, deep], ends=False)
    p.bm.faces.new([p.bm.verts.new(q) for q in deep]).material_index = p._slot("shadow")


def disc(r, n=14):
    return [(r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n)) for k in range(n)]


def petal(p, mat, base, along, into, wide, long, thick, lean, seed, taper=0.3, rows=9, cols=6, drift=0.0, back=None, rim="steel"):
    """A tongue of plate torn loose at one edge and pushed in toward the hall. It starts at `base`, its root lying
    along `along`; `into` is the way the plate used to run on. lean: (how far along, 0 to 1; degrees away from
    `into`, 90 straight into the hall) as many as wanted. Where it tore, the metal is bare."""
    r = random.Random(seed)
    base, along, into, hall = Vector(base), Vector(along).normalized(), Vector(into).normalized(), Vector((0, 0, 1))
    o = Vector((seed * 1.7, seed * 0.6, 3.1))
    slant, tip = r.uniform(-0.16, 0.16), [r.choice((-0.10, -0.04, 0.05, 0.16)) + r.uniform(-0.03, 0.03) for _ in range(cols + 1)]
    crease = r.uniform(-0.5, 0.5)  # it folds along one line rather than bulging
    notch = [[r.uniform(-0.07, 0.07) * (1 if k % 2 else 0.3) for k in range(rows + 1)] for _ in range(2)]

    def angle(t):
        for (t0, a0), (t1, a1) in zip(lean, lean[1:]):
            if t <= t1:
                return a0 + (a1 - a0) * (t - t0) / (t1 - t0)
        return lean[-1][1]
    fine, spine = 30, [base]
    for k in range(fine):
        a = math.radians(angle((k + 0.5) / fine))
        spine.append(spine[-1] + (into * math.cos(a) + hall * math.sin(a)) * long / fine)

    def place(t, u, k):
        n = min(fine - 1e-4, max(0.0, t * fine))
        i = int(n)
        c, a = spine[i].lerp(spine[i + 1], n - i), math.radians(angle(t))
        face = hall * math.cos(a) - into * math.sin(a)  # out of the side that faced the hall
        edge = 1 - taper * t + (notch[u > 0][k] * min(1, t * 4) if abs(u) == 1 else 0)
        fold = -0.16 * wide * abs(u - crease) * min(1.0, t * 1.6) + 0.035 * wide * noise.noise(Vector((u * 1.6, t * 2.6, 5)) + o) * min(1.0, t * 3)
        return c + along * (u * wide / 2 * edge + drift * t * t) + face * fold, face
    grid = []
    for k in range(rows + 1):
        row = []
        for c in range(cols + 1):
            u = c / cols * 2 - 1
            q, face = place(min(1.0, k / rows * (1 - (tip[c] + slant * u) * (k / rows) ** 2)), u, k)
            half = thick / 2 * (1 - 0.30 * k / rows)
            row.append((p.bm.verts.new(q + face * half), p.bm.verts.new(q - face * half)))
        grid.append(row)
    front, behind, bare = p._slot(mat), p._slot(back or mat), p._slot(rim)

    def face(slot, *vs):
        f = p.bm.faces.new(vs)
        f.material_index, f.smooth = slot, True
    for a, b in zip(grid, grid[1:]):
        for c in range(cols):
            face(front, a[c][0], a[c + 1][0], b[c + 1][0], b[c][0])
            face(behind, a[c][1], b[c][1], b[c + 1][1], a[c + 1][1])
        face(bare, a[0][0], b[0][0], b[0][1], a[0][1])
        face(bare, a[-1][0], a[-1][1], b[-1][1], b[-1][0])
    for row in (grid[0], grid[-1]):
        for a, b in zip(row, row[1:]):
            face(bare, a[0], b[0], b[1], a[1])


# The hole, up its left side, across the top and down the right. Nothing stands inside this but what is bent into it.
HOLE = [(-3.30, 0.0), (-3.24, 0.9), (-3.46, 1.7), (-3.26, 2.5), (-3.24, 3.5), (-3.50, 4.3), (-3.22, 5.0), (-2.86, 5.5), (-2.74, 6.1), (-2.30, 6.62), (-1.5, 6.68), (-0.9, 7.12), (0.1, 6.76), (1.2, 6.70),
        (1.9, 7.20), (2.35, 7.10), (2.62, 6.40), (3.02, 6.05), (3.24, 5.1), (3.52, 4.4), (3.24, 3.6), (3.22, 2.6), (3.48, 1.9), (3.26, 1.0), (3.30, 0.0)]


def ragged(seed, back=0.0, rough=0.16, step=0.36):
    """The hole's own line, torn afresh for each layer: never inside HOLE, `back` further off."""
    r, out = random.Random(seed), []
    for (ax, ay), (bx, by) in zip(HOLE, HOLE[1:]):
        long = math.hypot(bx - ax, by - ay)
        n = max(1, round(long / step * r.uniform(0.8, 1.25)))
        nx, ny = -(by - ay) / long, (bx - ax) / long  # away from the hole
        for k in range(n):
            t = (k + (r.uniform(-0.35, 0.35) if k else 0)) / n
            d = back + rough * (r.uniform(0.55, 1.0) if len(out) % 2 else r.uniform(0.0, 0.4))
            out.append((ax + (bx - ax) * t + nx * d, max(0.0, ay + (by - ay) * t + ny * d)))
    out[0] = (out[0][0], 0.0)
    return [(max(-3.70, min(3.70, a)), min(7.45, b)) for a, b in out] + [(min(3.70, 3.30 + back), 0.0)]


def layer(p, mat, line, z0, z1, x=4.0, top=8.0, soft=0.014):
    """One thickness of the hull round the hole."""
    moulded(p, mat, at(0, 0, (z0 + z1) / 2), [(-x, 0.0), *line, (x, 0.0), (x, top), (-x, top)], z1 - z0, (), soft)


def between(line, axis, a, b):
    """The part of a line where x (0) or y (1) goes from a to b, cut clean at both ends."""
    out = []
    for q, w in zip(line, line[1:]):
        lo, hi = sorted((q[axis], w[axis]))
        if hi < a or lo > b or hi == lo:
            continue
        cut = [min(1, max(0, (v - q[axis]) / (w[axis] - q[axis]))) for v in ((a, b) if w[axis] > q[axis] else (b, a))]
        for t in cut:
            s = (q[0] + (w[0] - q[0]) * t, q[1] + (w[1] - q[1]) * t)
            if not out or math.hypot(s[0] - out[-1][0], s[1] - out[-1][1]) > 0.02:
                out.append(s)
    return out


def posts(p):
    """What every bay of the lower wall ends in: a post at each side and the beam the next course stands on."""
    for x in (-3.88, 3.88):
        p.box("frame", at(x, 4.0, -0.14), (0.30, 8.0, 0.36), 0.05)
    p.box("frame", at(0, 7.95, 0.0), (BAY, 0.30, 0.62), 0.06)


def breach():
    """Something came through the hull here, from outside, and took the wall with it."""
    p = Piece("Breach")
    # The hull is a sandwich: armour, a second skin, a hand's breadth of cast shield, a tight steel plate, then a gap with the ribs in it.
    layer(p, "hull", ragged(1, 0.00, 0.20, 0.50), OUT, -1.52, soft=0.03)
    layer(p, "iron", ragged(2, 0.05, 0.22), -1.51, -1.42)
    layer(p, "plinth", ragged(3, 0.10, 0.20, 0.22), -1.41, -1.16, soft=0.02)
    layer(p, "steel", ragged(4, 0.04, 0.22, 0.42), -1.15, -1.09)
    for s in (-1, 1):
        p.box("shadow", at(s * 3.96, 4.0, -0.77), (0.06, 8.0, 0.72), 0)
        p.box("frame", at(s * 3.80, 4.0, -0.95), (0.16, 8.0, 0.24), 0.03)
    p.box("shadow", at(0, 7.95, -0.77), (BAY, 0.08, 0.72), 0)
    p.box("iron", at(0, -0.04, -0.85), (BAY, 0.10, 1.70), 0.02)
    # Inside, the skin of the hall: the plates that hung here, each torn off short.
    line = ragged(5, 0.10, 0.22, 0.30)
    layer(p, "shadow", ragged(6, 0.24, 0.10), -0.43, -0.33)
    r, turn = random.Random(12), max(range(len(line)), key=lambda k: line[k][1])
    left, right = line[:turn], line[turn:][::-1]
    for side, s, rows in ((left, -1, ((0.16, 1.70), (1.76, 3.95), (4.01, 5.75))), (right, 1, ((0.16, 2.35), (2.41, 3.80), (3.86, 5.85)))):
        for k, (y0, y1) in enumerate(rows):
            tear = between(side, 1, y0, y1)
            if len(tear) > 1:
                shape = [(s * 3.72, y0), *[(s * min(3.62, abs(a)), b) for a, b in tear], (s * 3.72, y1)]
                moulded(p, ("liner", "liner_dark", "liner")[k], at(0, 0, -0.22), shape, 0.22, (), 0.03)
    for x0, x1, mat, deep in ((-3.70, -1.42, "liner", 0.24), (-1.36, 0.94, "liner_dark", 0.20), (1.00, 3.70, "liner", 0.26)):
        tear = [(a, min(b, 7.2)) for a, b in between(line, 0, x0, x1) if b > 5.92]
        tear = [(x0, max(5.92, tear[0][1])), *tear[1:-1], (x1, max(5.92, tear[-1][1]))]
        moulded(p, mat, at(0, 0, -0.33 + deep / 2), [*tear, (x1, 7.74), (x0, 7.74)], deep, (), 0.035)
        sunk(p, at(0, 0, -0.33 + deep), [(x0 + 0.22, 7.52), (x1 - 0.22, 7.52), ((x0 + x1) / 2, 7.52)], 0.032)
    # Tongues of the outer armour, driven in through the hole and laid back over the wall inside. Between them the layers show.
    bent = ((0, 62), (0.16, 86), (0.60, 95), (0.72, 128), (1, 140))
    far = ((0, 62), (0.14, 88), (0.70, 95), (0.80, 128), (1, 146))
    for k, (x, y, wide, long, mat, way, drift) in enumerate((
            (-3.42, 0.95, 0.95, 1.95, "hull", bent, -0.12), (-3.36, 2.62, 1.45, 2.65, "hull", far, 0.30), (-3.44, 4.55, 0.80, 1.80, "oxide", bent, 0.05),
            (3.40, 1.30, 1.55, 2.45, "hull", far, -0.15), (3.44, 3.02, 0.75, 1.75, "oxide", bent, 0.10), (3.42, 4.60, 1.30, 2.60, "hull", far, 0.32))):
        petal(p, mat, (x, y, -1.60), (0, 1, 0), (-math.copysign(1, x), 0, 0), wide, long, 0.15, way, 20 + k, 0.24, drift=drift)
    for k, (x, y, wide, long, mat, way, drift) in enumerate((
            (-1.75, 6.92, 1.50, 2.35, "hull", far, -0.30), (0.32, 6.98, 1.05, 1.85, "oxide", ((0, 44), (0.2, 72), (0.6, 88), (0.75, 116), (1, 124)), 0.10), (1.55, 7.02, 0.95, 2.50, "hull", far, 0.10))):
        petal(p, mat, (x, y, -1.60), (1, 0, 0), (0, -1, 0), wide, long, 0.15, way, 40 + k, 0.28, drift=drift)
    # And of the hall's own thinner plate: painted one side, bare iron behind.
    out, flap = ((0, 40), (0.25, 78), (0.55, 92), (0.70, 135), (1, 150)), ((0, 25), (0.3, 40), (0.45, 84), (1, 96))
    for k, (x, y, wide, long, mat, way) in enumerate(((-3.50, 1.72, 0.55, 0.80, "liner_dark", flap), (-3.40, 5.30, 0.80, 1.15, "liner", out), (3.50, 0.42, 0.62, 0.85, "liner", out), (3.50, 3.70, 0.60, 0.95, "liner_dark", out))):
        petal(p, mat, (x, y, -0.22), (0, 1, 0), (-math.copysign(1, x), 0, 0), wide, long, 0.07, way, 60 + k, 0.2, 8, 4, 0.1, "iron")
    for k, (x, y, wide, long, mat, way) in enumerate(((-0.62, 7.12, 0.72, 1.15, "liner_dark", ((0, 8), (0.3, 16), (0.42, 52), (1, 66))), (2.52, 7.05, 0.70, 1.05, "liner", out))):
        petal(p, mat, (x, y, -0.22), (1, 0, 0), (0, -1, 0), wide, long, 0.07, way, 70 + k, 0.15, 8, 4, 0.12, "iron")
    for v in p.bm.verts:  # none of it may foul the ring frames to either side
        v.co.x = max(-3.88, min(3.88, v.co.x)) if v.co.z > 0.05 else v.co.x
    # Ribs and stringers, snapped where the hole took them.
    beam = rounded(0.20, 0.34, 0.05, 2)
    for k, (s, y, x, z) in enumerate(((-1, 1.62, 3.12, -0.52), (-1, 5.02, 3.00, -0.44), (1, 3.02, 3.10, -0.40), (1, 5.62, 2.92, -0.56))):
        torn_end(p, "frame", curve([(s * 3.95, y, -0.80), (s * 3.62, y, -0.80), (s * (x + 0.18), y - 0.02, -0.72), (s * x, y - 0.06, z)], 0.14), beam, 80 + k, 0.14, 1.12, side=(0, 1, 0))
    for k, (x, y, z) in enumerate(((-1.45, 6.24, -0.34), (0.55, 6.40, -0.30), (2.35, 6.12, -0.46))):
        torn_end(p, "frame", curve([(x, 7.95, -0.80), (x, 7.2, -0.80), (x + 0.03, y + 0.35, -0.70), (x + 0.10, y, z)], 0.16), beam, 90 + k, 0.16, 1.15)
    # Two pipes that ran across, burst.
    for q, d, mat, seed in (([(-3.95, 3.32, -0.78), (-3.45, 3.32, -0.78), (-3.10, 3.30, -0.66), (-2.98, 3.24, -0.36)], 0.17, "pipe", 5), ([(3.52, 7.10, -0.10), (3.52, 7.10, 0.30), (3.40, 6.65, 0.34), (3.16, 6.2, 0.42), (3.04, 5.72, 0.56)], 0.13, "motor", 9)):
        torn_end(p, mat, curve(q, 0.10), disc(d), seed, d * 0.9, 1.55, 0.022, side=(0, 0, 1))
    in_wall(p, 3.52, 7.10, 0.13)
    p.pipe("motor", [(3.52, -0.02, 0.30), (3.52, 0.42, 0.30)], 0.13, 0, 18)
    torn_end(p, "motor", [(3.52, 0.40, 0.30), (3.53, 0.62, 0.31), (3.50, 0.84, 0.35)], disc(0.13), 13, 0.10, 1.4, 0.022)
    sleeve(p, at(3.52, 0, 0.30), 0.13)
    # Leads: the trunk overhead still holds on one side; on the other its cables came down.
    trunk(p, (0.6, 7.50, 0.42), (3.9, 7.50, 0.42), 0.15, 3)
    p.box("frame", at(-3.80, 7.50, 0.42), (0.12, 0.135, 0.44), 0.03)
    for k, (z, pts) in enumerate(((0.31, [(0.62, 7.50, 0), (-0.3, 7.40, 0.03), (-0.9, 7.12, 0.12), (-1.12, 6.7, 0.20), (-1.10, 6.24, 0.22)]), (0.42, [(-3.82, 7.50, 0), (-3.4, 7.42, 0.02), (-3.08, 7.0, 0.10), (-2.98, 6.0, 0.14), (-2.96, 4.6, 0.12), (-3.02, 3.62, 0.18)]),
                                 (0.54, [(-3.82, 7.50, 0), (-3.5, 7.35, 0.05), (-3.32, 6.8, 0.12), (-3.30, 6.1, 0.16), (-3.22, 5.52, 0.22)]))):
        pts = [Vector((x, y, z + dz)) for x, y, dz in pts]
        flex(p, pts, 0.050, ("rubber", "rubber", "frame")[k], False, None, 12)
        w = aim(pts[-1], pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.02)
        p.lathe("copper", w, [(0.034, -0.05), (0.034, 0.05), (0.022, 0.09), (0, 0.10)], 8)
        p.lathe("bone", w, [(0.0505, -0.03), (0.043, 0.012), (0.034, 0.014)], 12)
    # What is left at the foot of it: here and there a stub of one layer, low enough to step over.
    r = random.Random(31)
    for mat, z0, z1, high, runs in (("hull", OUT, -1.52, 0.20, ((-3.4, -1.9), (-0.7, 0.9), (2.3, 3.4))), ("iron", -1.51, -1.42, 0.15, ((-3.4, -2.5), (-1.2, 1.7), (2.7, 3.4))),
                                   ("plinth", -1.41, -1.16, 0.13, ((-3.4, -1.1), (1.0, 3.4))), ("steel", -1.15, -1.09, 0.10, ((-3.4, -2.2), (0.2, 2.0))), ("liner", -0.36, -0.16, 0.18, ((-3.4, -2.0), (1.5, 3.4)))):
        for a, b in runs:
            x, line = a, [(a, high * (1.0 if a < -3.3 else 0.2))]
            while x < b - 0.5:
                x += r.uniform(0.12, 0.5)
                line.append((x, high * r.uniform(0.25, 1.0)))
                x += r.uniform(0.10, 0.6)
                line.append((min(x, b - 0.05), line[-1][1] * r.uniform(0.75, 1.0)))
            moulded(p, mat, at(0, 0, (z0 + z1) / 2, 0, r.uniform(-5, 5)), [(a, -0.03), *line, (b, high * (1.0 if b > 3.3 else 0.15)), (b, -0.03)], z1 - z0, (), 0.014)
    posts(p)
    wear_rims(p, 0.020, 0.05)
    return lean(p)


# --- the port --------------------------------------------------------------------------------

def wedge(a0, a1, r, x0, x1, y0, y1):
    """A plate round the port: its inner edge an arc of radius r between two angles, its outer edge the sides of a rectangle."""
    cx, cy = PORT

    def edge(a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t = min([v for v in ((x1 - cx) / c if c > 1e-6 else 1e9, (x0 - cx) / c if c < -1e-6 else 1e9, (y1 - cy) / s if s > 1e-6 else 1e9, (y0 - cy) / s if s < -1e-6 else 1e9)])
        return cx + c * t, cy + s * t
    corners = sorted((math.degrees(math.atan2(y - cy, x - cx)) % 360, (x, y)) for x in (x0, x1) for y in (y0, y1))
    lo, hi = min(a0, a1), max(a0, a1)
    outer = [edge(lo)] + [q for a, q in sorted((a + 360 * t, q) for a, q in corners for t in (-1, 0, 1)) if lo + 1 < a < hi - 1] + [edge(hi)]
    inner = arc(cx, cy, r, hi, lo, max(4, int((hi - lo) / 7)))
    return outer, inner


def floored(p, low=-0.10):
    """What would reach down through the deck is cut off under it, where nobody sees."""
    bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=1e-4, plane_co=(0, low, 0), plane_no=(0, 1, 0), clear_inner=True)


def wall_port():
    """A bay of wall with a round door in it, out to the rock."""
    p, (cx, cy) = Piece("WallPort"), PORT
    c = at(cx, cy, 0, 0, FACE)  # y of this frame points into the hall
    z0, z1 = SLOT
    p.lathe("iron", c, [(BORE, OUT), (2.02, OUT), (2.02, OUT + 0.12), (1.90, z0 - 0.02), (1.90, z0), (1.70, z0), (BORE, z0 - 0.05), (BORE, OUT)], 52)
    p.lathe("iron", c, [(BORE, z1 + 0.05), (1.70, z1), (1.95, z1), (1.95, 0.02), (BORE, 0.02), (BORE, z1 + 0.05)], 52)
    for z in (-1.50, -1.28, -0.47, -0.25):  # shoulders that stand in from the bore, as far as is allowed
        p.lathe("steel" if z in (-1.28, -0.47) else "frame", c, [(BORE + 0.01, z - 0.075), (1.54, z - 0.06), (CLEAR + 0.012, z - 0.035), (CLEAR + 0.012, z + 0.035), (1.54, z + 0.06), (BORE + 0.01, z + 0.075)], 52)
    # The collar in the hall: a dark ring, a painted one over it cut in eight, and a lamp let into each gap.
    p.lathe("iron", c, [(1.95, -0.34), (2.34, -0.34), (2.34, 0.06), (2.26, 0.14), (1.60, 0.14), (1.54, 0.10), (1.515, 0.04), (1.515, -0.02), (1.95, -0.02)], 52)
    for k in range(8):
        a = k * 45 + 22.5
        if a in (247.5, 292.5):
            continue
        ring = arc(0, 0, 2.27, a - 18.5, a + 18.5, 9) + arc(0, 0, 1.63, a + 18.5, a - 18.5, 9)
        moulded(p, "hull", at(cx, cy, 0.23), soften(ring, 0.05, 2), 0.24, (), 0.05)
        moulded(p, "liner_dark", at(cx, cy, 0.355), soften(arc(0, 0, 2.12, a - 14, a + 14, 7) + arc(0, 0, 1.78, a + 14, a - 14, 7), 0.05, 2), 0.05, (), 0.02)
        for t in (-1, 1):
            q = math.radians(a + t * 16.2)
            bolt_head(p, at(cx + 1.95 * math.cos(q), cy + 1.95 * math.sin(q), 0.345, 0, FACE), 0.032, "steel", 8)
    for k in range(8):
        a = k * 45
        if a == 270:
            continue
        w = at(cx, cy, 0, 0, 0, a) @ at(1.95, 0, 0.14)
        pod(p, "iron", w, (0.56, 0.15, 0.15), 0.05, 0.03, 0.004, 4, 3)
        pod(p, "window", w @ at(0, 0, 0.148), (0.40, 0.062, 0.012), 0.028, 0.006, 0.002, 4, 2)
        p.box("window", at(cx, cy, 0, 0, 0, a) @ at(1.588, 0, -0.36), (0.02, 0.34, 0.05), 0.006)  # and one more on the bore's own wall
    # A floor to walk on, both sides of the slot, and between them the rack the door rolls on.
    for a, b in ((OUT, z0 - 0.02), (z1 + 0.02, 0.40)):
        p.box("shadow", at(0, 0.0, (a + b) / 2), (1.40, 0.10, b - a), 0)
        n = 3
        for k in range(n):
            w = (b - a) / n
            q = at(0, 0.065, a + (k + 0.5) * w, 0, -90)
            moulded(p, "steel", q, rounded(1.30 if a > -1 and k == n - 1 else 1.12, w - 0.02, 0.03, 2), 0.06, [moved(rounded(0.22, 0.06, 0.028, 3), (i - 1.5) * 0.27, 0) for i in range(4)], 0.010)
    p.slab("steel", at(0, 0, 0.55, 90), [(-0.02, 0.0), (0.16, 0.0), (0.16, 0.095)], 1.44, 0.006)
    step = math.tau * PITCH / TEETH
    p.box("iron", at(0, -0.04, (z0 + z1) / 2), (BAY, 0.10, z1 - z0), 0)
    for k in range(-19, 20):
        p.slab("steel", at(k * step, 0, (z0 + z1) / 2), [(-0.075, 0.0), (0.075, 0.0), (0.030, 0.085), (-0.030, 0.085)], 0.30, 0.008)
    # The dark pocket the door rolls into, both ways, and the solid of the hull round it.
    hole = ringed(cx, cy, 1.70)
    for z in (z0 - 0.03, z1 + 0.03):
        pierced(p, "shadow", at(0, 0, z), rect(-4, 4, -0.1, 3.55), [hole], 0.05, 0)
    p.box("shadow", at(0, 3.50, (z0 + z1) / 2), (BAY, 0.10, z1 - z0 + 0.1), 0)
    pierced(p, "iron", at(0, 0, OUT + 0.06), rect(-4, 4, -0.1, 8.0), [ringed(cx, cy, 1.95)], 0.12, 0.02)
    pierced(p, "shadow", at(0, 0, -0.38), rect(-4, 4, -0.1, 8.0), [ringed(cx, cy, 2.0)], 0.10, 0)
    for s in (-1, 1):
        for a, b in ((OUT, z0), (z1, -0.40)):
            p.box("shadow", at(s * 3.96, 4.0, (a + b) / 2), (0.06, 8.0, b - a), 0)
    # Armour round it, cut to the ring: six plates, no two the same width.
    for a0, a1, mat, deep in ((-37, 8, "liner", 0.24), (9.6, 40, "liner_dark", 0.18), (41.6, 88, "liner", 0.26), (89.6, 131, "liner", 0.20), (132.6, 176, "liner_dark", 0.24), (177.6, 217, "liner", 0.20)):
        outer, inner = wedge(a0, a1, 2.42, -3.70, 3.70, 0.14, 4.52)
        shape = soften(outer + inner, 0.10, 2)
        moulded(p, mat, at(0, 0, -0.33 + deep / 2), shape, deep, (), 0.045)
        mid = math.radians((a0 + a1) / 2)
        outer, inner = wedge(max(a0 + 5, -26), min(a1 - 5, 206), 2.62, -3.44, 3.44, 0.40, 4.26)
        moulded(p, mat, at(0, 0, -0.33 + deep + 0.02), soften(outer + inner, 0.10, 2), 0.07, (), 0.026)
        for a in (a0 + 3.4, a1 - 3.4):
            sunk(p, at(0, 0, -0.33 + deep), [(cx + 2.53 * math.cos(math.radians(a)), cy + 2.53 * math.sin(math.radians(a)))], 0.030)
    # Over it: what drives the door, in a case, with its shaft going down into the pocket.
    pod(p, "motor", at(2.60, 4.95, -0.12), (1.50, 1.05, 0.62), 0.20, 0.09, 0.01, 5, 5)
    hatch(p, "motor", at(2.42, 4.98, 0.50), 0.72, 0.62, 0.08, 0.012, 0.025, "bar")
    p.lathe("motor", at(1.52, 5.02, 0.16, 0, 0, 90), [(0, -0.40), (0.20, -0.40), (0.27, -0.34), (0.27, 0.40), (0.18, 0.46), (0, 0.48)], 26)
    for k in range(5):
        p.lathe("motor", at(1.33 + k * 0.11, 5.02, 0.16, 0, 0, 90), [(0.26, -0.03), (0.31, -0.02), (0.31, 0.02), (0.26, 0.03)], 26)
    p.lathe("steel", at(3.05, 4.48, 0.14), [(0.09, -0.62), (0.09, 0.0), (0.16, 0.0), (0.16, 0.08)], 18)
    pod(p, "frame", at(3.05, 3.72, -0.12), (0.44, 0.42, 0.44), 0.11, 0.05, 0.01, 4, 4)
    flex(p, [(1.05, 5.05, 0.16), (0.72, 5.05, 0.20), (0.40, 5.20, 0.16), (0.30, 5.55, 0.04), (0.30, 5.9, -0.02)], 0.055, "rubber", True, "steel", 12)
    in_wall(p, 0.30, 5.9, 0.055)
    r = random.Random(8)
    for x, w, y, h, mat, kind in ((-2.60, 2.20, 5.26, 1.38, "liner", "vent"), (-0.62, 1.66, 5.26, 1.38, "liner_dark", "plain"), (1.98, 3.44, 5.26, 1.38, "liner", "plain"), (-1.86, 3.68, 6.84, 1.66, "liner", "ribs"), (1.86, 3.68, 6.84, 1.66, "liner_dark", "field")):
        wall_plate(p, r, at(x, y, -0.33), w - 0.07, h - 0.07, mat, kind, 0.20)
    trunk(p, (-3.9, 7.50, 0.42), (0.0, 7.50, 0.42), 0.18, 3)
    trunk(p, (0.0, 7.50, 0.42), (3.9, 7.50, 0.42), 0.12, 3)
    posts(p)
    wear_rims(p, 0.018, 0.05)
    floored(p)
    return lean(p)


def port_leaf():
    """The door: a wheel as thick as a safe's, that rolls. Both faces are the same."""
    p, c = Piece("PortLeaf"), at(0, 0, 0, 0, FACE)
    half, step = 0.175, 360 / TEETH
    line = []
    for k in range(TEETH):  # a gap looks straight down, where the rack has a tooth
        a = -90 + (k + 0.5) * step
        line += [(rad * math.cos(math.radians(a + d * step)), rad * math.sin(math.radians(a + d * step))) for d, rad in ((-0.34, 1.515), (-0.17, 1.60), (0.17, 1.60), (0.34, 1.515))]
    moulded(p, "steel", at(), line, 0.24, [ringed(0, 0, 1.36, 36)], 0.012)
    p.lathe("iron", c, [(0, -0.09), (1.40, -0.09), (1.40, 0.09), (0, 0.09)], 48)
    for s in (-1, 1):
        w = c if s > 0 else at(0, 0, 0, 180) @ c
        q = at() if s > 0 else at(0, 0, 0, 180)
        p.lathe("frame", w, [(1.47, 0.10), (1.47, 0.135), (1.44, 0.158), (1.30, 0.158), (1.26, 0.14), (1.26, 0.06)], 48)
        for k in range(12):
            bolt_head(p, w @ at(0, 0.155, 0, k * 30 + 9) @ at(1.37, 0, 0), 0.034, "steel", 8)
        for k in range(6):  # six pressed plates between six cast spokes
            a = k * 60 + 30
            ring = arc(0, 0, 1.225, a - 22.5, a + 22.5, 8) + arc(0, 0, 0.62, a + 15.5, a - 15.5, 4)
            moulded(p, "accent", q @ at(0, 0, 0.108), soften(ring, 0.07, 3), 0.07, (), 0.028)
            ring = arc(0, 0, 1.10, a - 15, a + 15, 6) + arc(0, 0, 0.76, a + 11, a - 11, 3)
            moulded(p, "accent", q @ at(0, 0, 0.140), soften(ring, 0.06, 3), 0.035, (), 0.015)
            v = q @ at(0, 0, 0, 0, 0, k * 60)
            loft(p, "frame", v @ at(0.90, 0, 0.08, 90), [(0.05, 0.13, 0.02, -0.38), (0.13, 0.17, 0.05, -0.34), (0.13, 0.21, 0.05, 0.0), (0.13, 0.17, 0.05, 0.34), (0.05, 0.13, 0.02, 0.38)], n=3)
        p.lathe("frame", w, [(0.60, 0.06), (0.60, 0.135), (0.55, 0.165), (0.42, 0.175), (0.38, 0.150), (0.38, 0.10)], 40)
        p.lathe("steel", w, [(0.37, 0.08), (0.37, 0.125), (0.33, 0.145), (0.14, 0.158), (0.12, 0.135), (0, 0.135)], 36)
        for k in range(3):
            pod(p, "iron", q @ at(0, 0, 0, 0, 0, k * 120 + 30) @ at(0, 0.235, 0.13), (0.10, 0.13, 0.036), 0.03, 0.012, 0.002, 3, 3)
    assert max(abs(v.co.z) for v in p.bm.verts) < half + 0.035
    wear_rims(p, 0.012, 0.01)
    return lean(p)


# --- the hull from outside -------------------------------------------------------------------

def dented(p, draw, marks, fine=0.55):
    """Whatever draw() makes, with dents pressed into its face: marks are (x, y, how wide, how deep)."""
    whole, p.bm = p.bm, bmesh.new()
    draw()
    if marks:
        for axis in (0, 1):
            low, high = min(v.co[axis] for v in p.bm.verts), max(v.co[axis] for v in p.bm.verts)
            n = int((high - low) / fine)
            for k in range(1, n + 1):
                point, way = Vector(), Vector()
                point[axis], way[axis] = low + (high - low) * k / (n + 1), 1
                bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=1e-4, plane_co=point, plane_no=way)
        for v in p.bm.verts:
            v.co.z -= sum(deep * math.exp(-((v.co.x - x) ** 2 + (v.co.y - y) ** 2) / (wide * wide) * 2.2) for x, y, wide, deep in marks)
    me = bpy.data.meshes.new("dented")
    p.bm.to_mesh(me)
    p.bm.free()
    p.bm = whole
    p.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def pit(p, where, r, seed=0):
    """Where a stone hit: a lip of bright metal round a dark burnt bowl. Faces +z."""
    n, q = 15, random.Random(seed)
    wob = [q.uniform(0.82, 1.18) for _ in range(n)]
    rows = [[where @ Vector((rad * r * wob[k] ** e * math.cos(k * math.tau / n), rad * r * wob[k] ** e * math.sin(k * math.tau / n), h * r)) for k in range(n)]
            for rad, h, e in ((1.35, -0.02, 2.2), (1.05, 0.15, 1), (0.86, 0.17, 1), (0.62, 0.05, 1), (0.25, 0.01, 0.5))]
    skin(p, "steel", rows[:4], ends=False)
    skin(p, "iron", rows[3:], ends=False)
    p.bm.faces.new([p.bm.verts.new(v) for v in rows[-1]]).material_index = p._slot("iron")


def scrape(p, where, long, wide, seed=0):
    """Where something hard was dragged along the plate: a few thin gouges side by side, down to bare metal. Faces +z, runs along x."""
    q = random.Random(seed)
    for j in range(q.randint(2, 4)):
        n, far, off, x0 = 6, long * q.uniform(0.4, 1.0), (j - 1) * wide * q.uniform(0.7, 1.3), q.uniform(-0.2, 0.2) * long
        rows = []
        for k in range(n + 1):
            t = k / n
            w = wide * 0.5 * (0.12 + min(1.0, t * 5, (1 - t) * 1.6) * q.uniform(0.6, 1.0))
            rows.append([where @ Vector((x0 + (t - 0.5) * far, off + 0.02 * far * math.sin(t * 3 + seed) + b * w, h)) for b, h in ((-0.8, -0.004), (-0.45, 0.014), (-0.1, 0.004), (0.45, 0.016), (0.85, -0.004))])
        skin(p, "steel", rows)


def tie(p, where, r=0.26):
    """A lashing point: a ring as thick as an arm that hangs from a cast lug. Faces +z."""
    pod(p, "iron", where @ at(0, 0, 0), (r * 2.5, r * 1.5, 0.10), 0.10, 0.03, 0.01, 4, 3)
    for s in (-1, 1):
        bolt_head(p, where @ at(s * r * 0.95, 0, 0.09, 0, FACE), 0.05, "steel", 8)
    loft(p, "steel", where @ at(0, -r * 0.05, 0.05), [(r * 0.95, r * 0.95, 0.08, 0), (r * 0.80, r * 0.75, 0.08, 0.10), (r * 0.72, r * 0.62, 0.08, 0.22), (r * 0.50, r * 0.40, 0.06, 0.27)], n=4)
    hoop(p, "steel", where @ at(0, -r * 1.02, 0.17, 0, FACE - 7), r, r * 0.23, 22, 9)


def marker(p, where, s=1.0):
    """A running lamp, a hundred years out. Its glass is black. Faces +z."""
    pod(p, "iron", where, (0.62 * s, 0.44 * s, 0.10 * s), 0.12 * s, 0.03 * s, 0.01, 4, 3)
    bezel(p, "line", where @ at(0, 0, 0.09 * s), (0.50 * s, 0.32 * s, 0.10 * s), (0.36 * s, 0.18 * s, 0.06 * s), 0.13 * s, 0.03 * s, n=4)
    pod(p, "wet", where @ at(0, 0, 0.09 * s), (0.37 * s, 0.19 * s, 0.085 * s), 0.07 * s, 0.05 * s, 0.004, 4, 4)
    for x in (-0.09, 0.09):
        p.pipe("steel", [where @ Vector((x * s, y * s, z * s)) for y, z in ((-0.15, 0.20), (-0.09, 0.255), (0.09, 0.255), (0.15, 0.20))], 0.014 * s, 0.03 * s, 8)


def duct(p, x, y0, y1, r, mat="pipe", z=0.50, joints=(0.5,), jog=0.0):
    """A pipe out of the hull, along it and back in, held in cast saddles."""
    ym = (y0 + y1) / 2
    line = [(x, y0, 0.1), (x, y0, z)] + ([(x, ym - abs(jog), z), (x + jog, ym + abs(jog), z)] if jog else []) + [(x + jog, y1, z), (x + jog, y1, 0.1)]
    p.pipe(mat, line, r, r * 2.4, 22)
    for a, b in ((x, y0), (x + jog, y1)):
        sleeve(p, at(a, b, 0.24, 0, FACE), r, "iron")
    for t in joints:
        y = y0 + (y1 - y0) * t
        flange(p, (x + (jog if t > 0.5 else 0), y, z), (x + (jog if t > 0.5 else 0), y + 1, z), r, "steel")
    for t in (0.22, 0.80):
        y, u = y0 + (y1 - y0) * t, x + (jog if t > 0.5 else 0)
        pod(p, "iron", at(u, y, 0.10), (r * 3.4, 0.34, z - 0.08), 0.08, 0.05, 0.01, 3, 3)
        p.lathe("iron", at(u, y, z), [(r * 0.98, -0.12), (r + 0.05, -0.10), (r + 0.05, 0.10), (r * 0.98, 0.12)], 20)


def spine(p, x, y0, y1, w=0.62, d=0.60, mat="frame", splices=(0.5,)):
    """A rib that stands out of the hull, upright: a broad foot, a deep web with a cap on it, gussets down both sides, and cast blocks where its lengths meet."""
    mid, long = (y0 + y1) / 2, y1 - y0
    p.slab("iron", at(x, mid, 0.10), octagon(w * 1.9, long, 0.16, 0.05), 0.20, 0.04)
    p.slab(mat, at(x, mid, 0) @ at(0, 0, 0, 0, FACE), soften([(-w * 0.34, 0.12), (w * 0.34, 0.12), (w * 0.27, d * 0.8), (-w * 0.27, d * 0.8)], 0.03, 2), long - 0.14, 0.04)
    joints = [y0, *[y0 + long * t for t in splices], y1]
    for a, b in zip(joints, joints[1:]):  # the cap comes in lengths
        p.slab(mat, at(x, (a + b) / 2, d - 0.07), octagon(w, b - a - 0.10, 0.12, 0.04), 0.15, 0.05)
    n = max(2, round(long / 1.15))
    for k in range(n):
        y = y0 + (k + 0.5) * long / n
        if any(abs(y - q) < 0.42 for q in joints[1:-1]):
            continue
        for s in (-1, 1):
            p.slab(mat, at(x + s * w * 0.26, y, 0, 0, FACE), soften([(0, 0.16), (s * w * 0.52, 0.16), (s * w * 0.52, 0.25), (s * w * 0.14, d - 0.16), (0, d - 0.16)], 0.03, 2), 0.10, 0.02)
            if k < n - 1:
                bolt_head(p, at(x + s * w * 0.76, y + long / n * 0.5, 0.195, 0, FACE), 0.042, "steel", 8)
    for t in splices:
        y = y0 + long * t
        pod(p, "iron", at(x, y, 0.10), (w * 1.42, 0.62, d + 0.02), 0.13, 0.08, 0.01, 3, 4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bolt_head(p, at(x + sx * w * 0.34, y + sy * 0.17, d + 0.11, 0, FACE), 0.048, "steel", 8)


def over(p, x, y, w, h, z=0.40, mat="hull", seed=0, turn=0.0):
    """A second thickness of armour, laid over the joints of the first on stout feet: its own shape, one corner long gone."""
    r = random.Random(seed)
    a, b, c = w / 2, h / 2, min(w, h) * 0.16
    line = [(a - c, b), (-a + c * 1.6, b), (-a, b - c * 1.3), (-a, -b + c), (-a + c, -b), (a - c * 2.2, -b), (a, -b + c * 2.6), (a, b - c)]
    q = at(x, y, z, 0, 0, turn)
    marks = [(r.uniform(-a, a) * 0.7, r.uniform(-b, b) * 0.7, r.uniform(0.5, 1.0), r.uniform(0.06, 0.12)) for _ in range(2)]
    set_down(p, q, lambda: dented(p, lambda: p.slab(mat, at(0, 0, 0.09), soften(line, 0.10, 3), 0.18, 0.055), marks, 0.5))
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        u, v = sx * (a - 0.34), sy * (b - (0.30 if (sx, sy) != (1, -1) else c * 2.4))
        p.lathe("iron", q @ at(u, v, 0, 0, FACE), [(0.17, -0.2), (0.17, 0.205), (0.14, 0.225), (0, 0.225)], 14)
        bolt_head(p, q @ at(u, v, 0.225, 0, FACE), 0.062, "steel", 8)
    scrape(p, q @ at(0, r.uniform(-0.2, 0.2) * h, 0.184, 0, 0, r.uniform(-60, 60)), min(w, h) * 0.6, 0.07, seed + 3)
    return q @ at(0, 0, 0.18)


def strake(p, y, h, cuts, seed):
    """One rubbing course, right along the hull and on into the next bay: a dark shoe and worn steel-faced bars on it."""
    r = random.Random(seed)
    p.box("iron", at(0, y, 0.20), (BAY, h + 0.16, 0.36), 0.05)
    xs = [-4.0, *cuts, 4.0]
    for a, b in zip(xs, xs[1:]):
        if r.random() < 0.10:
            continue
        w, d = b - a - 0.06, r.uniform(0.60, 0.70)
        prof = soften([(-0.30, -h * 0.5), (-0.30, h * 0.5), (-d + 0.10, h * 0.42), (-d, h * 0.22), (-d, -h * 0.22), (-d + 0.10, -h * 0.42)], 0.08, 3)
        mat = r.choice(("frame", "frame", "oxide", "hull"))
        mark = [(r.uniform(-w * 0.35, w * 0.35), r.uniform(-0.2, 0.2), r.uniform(0.3, 0.7), r.uniform(0.04, 0.10))] if r.random() < 0.6 else []
        q = at((a + b) / 2, y, 0)
        set_down(p, q, lambda: dented(p, lambda: p.slab(mat, at(0, 0, 0, 90), prof, w, 0.05), mark, 0.4))
        if h > 0.6:
            for u in ((-1, 1) if w > 1 else (0,)):
                bolt_head(p, q @ at(u * (w / 2 - 0.26), 0, d - 0.01, 0, FACE), 0.06, "steel", 8)
        if r.random() < 0.55:
            scrape(p, q @ at(r.uniform(-0.1, 0.1) * w, -h * 0.12, d, 0, 0, r.uniform(-3, 3)), w * r.uniform(0.3, 0.6), 0.06, r.randint(0, 99))


def scale(p, r, x0, x1, y0, y1, mat, deep=0.26, kind="plain", lap=0.10, opening=None, cut=None):
    """One plate of the ship's own armour. Its foot stands out over the top of the plate below, as slates do."""
    w, h = x1 - x0 - 0.07, y1 - y0 + 0.16
    cut = min(r.uniform(0.13, 0.34), min(w, h) * 0.22) if cut is None else cut
    lean = -math.degrees(math.atan2(lap, h))
    q = at((x0 + x1) / 2, (y0 + y1) / 2 - 0.02, 0.10 + lap * 0.5, 0, lean)
    line = octagon(w, h, cut, 0.10)
    marks = [(r.uniform(-w * 0.4, w * 0.4), r.uniform(-h * 0.4, h * 0.4), r.uniform(0.35, 0.9), r.uniform(0.05, 0.14)) for _ in range(r.choice((0, 1, 1, 2)))]
    if kind in ("vent", "hatch", "pocket"):
        marks = [m for m in marks if abs(m[0]) > w * 0.28]
    top = q @ at(0, 0, deep)

    def body():
        p.slab(mat, at(0, 0, deep / 2), line, deep, 0.055)
        if kind == "field":
            p.slab(mat, at(0, 0, deep + 0.02), octagon(w - 0.62, h - 0.62, cut * 0.8, 0.10), 0.10, 0.045)
        if kind == "step":  # thicker over part of it, along a slant
            a, b, t = w / 2 - 0.22, h / 2 - 0.22, r.uniform(-0.25, 0.35) * h
            flip = r.choice((-1, 1))
            shape = [(-a, -b), (a, -b), (a, t + 0.18 * w), (a * 0.25, t + 0.18 * w), (-a * 0.35, t - 0.16 * w), (-a, t - 0.16 * w)]
            p.slab(mat, at(0, 0, deep + 0.03), soften([(u * flip, v) for u, v in shape][::flip], 0.10, 3), 0.13, 0.05)
        if kind == "ribs":
            n = max(2, int(h / 0.62))
            for k in range(n):
                p.slab(mat, at(0, h * ((k + 0.5) / n - 0.5) * 0.78, deep + 0.02), rounded(w - 0.66, h / n * 0.44, 0.10, 3), 0.15, 0.06)
    set_down(p, q, lambda: dented(p, body, marks, 0.5))
    if kind == "vent":
        vent(p, top, min(1.9, w - 0.7), min(1.15, h - 0.7), 4, "iron")
    if kind == "hatch":
        hatch(p, "liner_dark", top, min(1.2, w - 0.7), min(1.5, h - 0.7), 0.16, 0.03, 0.05, None, False)
        grab(p, top @ at(0, min(1.5, h - 0.7) * 0.25, 0.05), 0.40, 0.10, 0.024)
    if kind == "patch":
        a, b = w * r.uniform(0.36, 0.5), h * r.uniform(0.34, 0.5)
        o = top @ at(r.uniform(-0.12, 0.12) * w, r.uniform(-0.12, 0.12) * h, 0.02, 0, 0, r.uniform(-8, 8))
        p.slab(r.choice(("oxide", "liner_dark", "frame")), o, octagon(a, b, 0.16, 0.05), 0.07, 0.025)
        for sx in (-1, 0, 1):
            for sy in (-1, 1):
                if r.random() < 0.9:
                    bolt_head(p, o @ at(sx * (a / 2 - 0.13), sy * (b / 2 - (0.13 if sx == 0 else 0.26)), 0.033, 0, FACE), 0.034, "steel", 8)
    n = max(1, round((w - 2 * cut) / 1.1))
    sunk(p, top @ at(0, 0, 0.004), [((k / n - 0.5) * (w - 2 * cut - 0.1), sy * (h / 2 - 0.15)) for k in range(n + 1) for sy in (-1, 1) if not any(math.hypot((k / n - 0.5) * (w - 2 * cut) - m[0], sy * h / 2 - m[1]) < m[2] for m in marks)], 0.042)
    return top, w, h


def scars(p, seed, spots, n=6):
    """Pits and gouges on faces that are flat enough: spots are (place, wide, high)."""
    r = random.Random(seed)
    for k in range(n):
        w, wide, high = r.choice(spots)
        q = w @ at(r.uniform(-0.38, 0.38) * wide, r.uniform(-0.36, 0.36) * high, 0.002, 0, 0, r.uniform(-40, 40))
        if k % 3 == 2:
            scrape(p, w @ at(0, r.uniform(-0.2, 0.2) * high, 0.002, 0, 0, r.uniform(-40, 40)), min(wide, high) * r.uniform(0.4, 0.75), r.uniform(0.05, 0.08), seed + k)
        else:
            pit(p, q, r.uniform(0.05, 0.15), seed + k)


def hull_out(name, seed, plates, fit, hole=(), cuts=(), skip=()):
    """A bay of the ship's side: a dark skin, lapped plate over it in courses, three rubbing strakes, and what `fit` adds."""
    p, r = Piece(name), random.Random(seed)
    pierced(p, "iron", at(0, 0, 0.06), rect(-4, 4, -6, 20), hole, 0.12, 0.02)
    smooth = []
    for x0, x1, y0, y1, mat, kind, deep in plates:
        got = scale(p, r, x0, x1, y0, y1, mat, deep, kind, r.uniform(0.08, 0.14))
        if kind == "plain":
            smooth.append(got)
    for k, (y, h) in enumerate(STRAKES):
        if k not in skip:
            strake(p, y, h, cuts[k], seed * 7 + k)
    fit(p, r)
    if smooth:
        scars(p, seed, smooth, 7)
    wear_rims(p, 0.030, 0.12)
    return lean(p)


def hull_outs():
    H, I, F, O, L = "hull", "iron", "frame", "oxide", "liner_dark"

    # The first: a wide plain flank, one deep rib off centre, a duct that jogs.
    def fit0(p, r):
        spine(p, -1.35, -0.95, 7.7, 0.66, 0.66, F, (0.36,))
        duct(p, 3.10, 9.7, 14.6, 0.24, "pipe", 0.52, (0.18, 0.62), -0.9)
        tie(p, at(1.30, 6.55, 0.42))
        tie(p, at(-3.05, 14.2, 0.40), 0.24)
        marker(p, at(2.95, 0.10, 0.40))
        vent(p, at(0.2, 18.2, 0.34), 1.9, 1.1, 4, I)
        over(p, 1.55, -3.75, 3.4, 3.0, 0.42, H, 1)
        over(p, -2.45, 11.35, 2.7, 3.1, 0.44, H, 2, 1.5)
    hull_out("HullOut0", 3, [(-4, 0.6, -6.0, -3.9, H, "step", 0.24), (0.6, 4, -6.0, -3.4, H, "plain", 0.22), (-4, 0.6, -3.9, -2.2, H, "ribs", 0.20), (0.6, 4, -3.4, -2.2, F, "plain", 0.26),
                             (-4, -1.95, -1.3, 2.2, H, "step", 0.22), (-4, -1.95, 2.2, 4.2, O, "plain", 0.28), (-4, -1.95, 4.2, 8.0, H, "vent", 0.22),
                             (-0.75, 4, -1.3, 1.1, H, "plain", 0.22), (-0.75, 2.2, 1.1, 5.0, H, "step", 0.26), (2.2, 4, 1.1, 3.6, L, "hatch", 0.20), (2.2, 4, 3.6, 8.0, H, "patch", 0.24), (-0.75, 2.2, 5.0, 8.0, H, "plain", 0.20),
                             (-4, -0.6, 9.1, 12.0, H, "plain", 0.26), (-0.6, 1.5, 9.1, 13.4, F, "step", 0.22), (1.5, 4, 9.1, 15.5, H, "plain", 0.12), (-4, -2.2, 12.0, 15.5, H, "plain", 0.22), (-2.2, -0.6, 12.0, 15.5, F, "ribs", 0.20), (-0.6, 1.5, 13.4, 15.5, H, "patch", 0.24),
                             (-4, -1.4, 16.3, 20.0, H, "step", 0.24), (-1.4, 1.8, 16.3, 20.0, H, "plain", 0.18), (1.8, 4, 16.3, 18.2, O, "plain", 0.24), (1.8, 4, 18.2, 20.0, H, "plain", 0.22)],
             fit0, cuts=((-2.1, 0.4, 1.9), (-1.6, 1.2), (-2.6, 0.2, 2.4)))

    # The second: a grating bank, two ducts, a plate gone and the ship's ribs showing.
    def fit1(p, r):
        for x, a, b in ((-3.05, 1.15, 5.05), (-2.05, 1.15, 5.05), (-1.05, 1.60, 5.05)):  # the frames a lost plate sat on
            p.slab("frame", at(x, (a + b) / 2, 0.24), octagon(0.40, b - a, 0.10, 0.04), 0.26, 0.06)
            p.slab("iron", at(x, (a + b) / 2, 0.37), octagon(0.22, b - a - 0.4, 0.06, 0.03), 0.06, 0.02)
        for y in (1.75, 3.35, 4.70):
            pod(p, "frame", at(-2.05, y, 0.10), (2.5, 0.34, 0.19), 0.09, 0.05, 0.01, 3, 4)
            for x in (-2.72, -1.40):
                bolt_head(p, at(x, y, 0.285, 0, FACE), 0.045, "steel", 8)
        p.pipe("pipe", [(-2.55, 0.9, 0.16), (-2.55, 5.2, 0.16)], 0.10, 0, 14)
        flex(p, [(-3.3, 1.6, 0.12), (-2.6, 1.75, 0.42), (-2.3, 2.7, 0.44), (-2.7, 3.7, 0.42), (-1.8, 4.5, 0.40), (-1.0, 4.6, 0.12)], 0.085, "rubber", True, "steel", 12)
        spine(p, 2.55, -5.9, -2.3, 0.58, 0.55, F, (0.55,))
        spine(p, 2.55, 9.2, 15.4, 0.70, 0.68, F, (0.30, 0.72))
        duct(p, -3.20, 9.7, 15.0, 0.20, "pipe", 0.46, (0.5,))
        duct(p, -2.45, 10.6, 14.2, 0.26, "motor", 0.52, (0.5,))
        tie(p, at(2.6, 7.35, 0.42))
        marker(p, at(-0.35, 19.0, 0.38))
        vent(p, at(1.95, 3.9, 0.36), 2.5, 0.95, 4, I)
        vent(p, at(1.95, 2.55, 0.36), 2.5, 0.95, 4, I)
        over(p, -1.55, 0.05, 3.6, 2.3, 0.44, H, 5, -1.2)
        over(p, 2.25, 17.9, 2.9, 2.7, 0.42, F, 6)
    hull_out("HullOut1", 5, [(-4, -1.0, -6.0, -2.2, H, "step", 0.24), (-1.0, 1.9, -6.0, -4.3, O, "plain", 0.24), (-1.0, 1.9, -4.3, -2.2, H, "plain", 0.26), (3.2, 4, -6.0, -2.2, H, "plain", 0.20),
                             (-4, -0.3, -1.3, 1.0, H, "plain", 0.26), (-0.3, 4, -1.3, 1.5, H, "plain", 0.24), (-0.3, 4, 1.5, 5.1, H, "plain", 0.14), (-4, -1.7, 5.2, 8.0, H, "step", 0.24), (-1.7, 1.2, 5.1, 8.0, H, "plain", 0.24), (1.2, 4, 5.1, 8.0, H, "plain", 0.18),
                             (-4, -1.6, 9.1, 15.5, H, "plain", 0.10), (-1.6, 1.85, 9.1, 11.4, H, "patch", 0.26), (-1.6, 1.85, 11.4, 15.5, H, "step", 0.24), (3.25, 4, 9.1, 15.5, O, "plain", 0.22),
                             (-4, -1.6, 16.3, 20.0, H, "ribs", 0.22), (-1.6, 0.9, 16.3, 18.2, F, "plain", 0.22), (-1.6, 0.9, 18.2, 20.0, H, "plain", 0.22), (0.9, 4, 16.3, 20.0, H, "plain", 0.26)],
             fit1, cuts=((-0.6, 1.1), (-2.7, 0.1, 2.0), (-1.2, 1.5)))

    # The third: narrow plates, a rack of dead radiators, a second rib.
    def fit2(p, r):
        for k in range(7):
            pod(p, "liner_dark", at(-3.35 + k * 0.42, 12.4, 0.20), (0.24, 5.0, 0.52), 0.10, 0.07, 0.01, 3, 4)
        for y in (10.5, 14.3):
            p.lathe("steel", at(-2.09, y, 0.66, 0, 0, 90), [(0, -1.66), (0.075, -1.66), (0.10, -1.60), (0.10, 1.60), (0.075, 1.66), (0, 1.66)], 14)
        p.pipe("pipe", [(-0.45, 10.5, 0.66), (0.05, 10.5, 0.62), (0.05, 10.5, 0.1)], 0.10, 0.22, 14)
        sleeve(p, at(0.05, 10.5, 0.30, 0, FACE), 0.10, "iron")
        spine(p, 0.55, -0.95, 7.7, 0.60, 0.60, F, (0.62,))
        duct(p, -3.30, 0.0, 6.9, 0.26, "motor", 0.52, (0.42,), 0.8)
        tie(p, at(2.35, 0.25, 0.42))
        tie(p, at(2.35, 14.6, 0.44))
        marker(p, at(2.4, 6.9, 0.38))
        over(p, -1.35, 5.75, 2.3, 3.0, 0.46, H, 7)
        over(p, 2.0, 12.0, 2.9, 2.3, 0.44, H, 8, 2)
    hull_out("HullOut2", 11, [(-4, -2.4, -6.0, -2.2, H, "ribs", 0.22), (-2.4, 0.9, -6.0, -2.2, H, "vent", 0.24), (0.9, 4, -6.0, -4.2, H, "plain", 0.24), (0.9, 4, -4.2, -2.2, H, "step", 0.22),
                              (-4, -0.1, -1.3, 4.0, H, "plain", 0.14), (-4, -0.1, 4.0, 8.0, H, "plain", 0.14), (1.2, 4, -1.3, 1.6, H, "step", 0.22), (1.2, 4, 1.6, 5.6, H, "hatch", 0.26), (1.2, 4, 5.6, 8.0, O, "plain", 0.22),
                              (0.4, 4, 9.1, 12.6, H, "patch", 0.24), (0.4, 4, 12.6, 15.5, H, "plain", 0.26),
                              (-4, 0.2, 16.3, 18.0, H, "plain", 0.24), (-4, -0.9, 18.0, 20.0, L, "plain", 0.22), (-0.9, 1.6, 18.0, 20.0, H, "step", 0.20), (0.2, 4, 16.3, 18.0, F, "plain", 0.22), (1.6, 4, 18.0, 20.0, H, "plain", 0.24)],
             fit2, cuts=((-1.4, 1.6), (-0.8, 2.8), (-2.0, 0.8)))

    # Round the port: a collar for something to dock to.
    def fit_port(p, r):
        cx, cy = PORT
        c = at(cx, cy, 0, 0, FACE)
        p.lathe("iron", c, [(1.78, 0.0), (2.62, 0.0), (2.62, 0.40), (2.54, 0.50), (1.86, 0.62), (1.80, 0.58), (1.78, 0.50), (1.78, 0.0)], 52)
        for k in range(10):
            a = k * 36 + 18
            ring = arc(0, 0, 2.56, a - 15.5, a + 15.5, 7) + arc(0, 0, 1.95, a + 15.5, a - 15.5, 6)
            moulded(p, "hull" if k not in (2, 7) else "oxide", at(cx, cy, 0.60), soften(ring, 0.06, 2), 0.24, (), 0.055)
            for d in (-10.5, 10.5):
                q = math.radians(a + d)
                bolt_head(p, at(cx + 2.32 * math.cos(q), cy + 2.32 * math.sin(q), 0.715, 0, FACE), 0.052, "steel", 8)
        p.lathe("steel", c, [(1.79, 0.52), (1.79, 0.74), (1.83, 0.80), (1.90, 0.80), (1.94, 0.74), (1.94, 0.52)], 52)
        for a in (45, 135, 225, 315):  # the four catches
            w = at(cx, cy, 0, 0, 0, a) @ at(2.62, 0, 0.30)
            pod(p, "frame", w, (0.86, 0.66, 0.50), 0.16, 0.08, 0.01, 4, 4)
            p.lathe("steel", w @ at(0.12, 0, 0.44), [(0, -0.40), (0.12, -0.40), (0.14, -0.37), (0.14, 0.37), (0.12, 0.40), (0, 0.40)], 18)
        for s in (-1, 1):
            marker(p, at(s * 3.15, 4.55, 0.40, 0, 0, s * -20))
        tie(p, at(-2.9, 6.9, 0.40))
        duct(p, 3.15, 5.35, 7.6, 0.20, "pipe", 0.46, ())
        over(p, -1.3, 18.0, 3.6, 2.7, 0.42, H, 4, -1)
        spine(p, -0.35, 9.2, 15.4, 0.66, 0.66, F, (0.5,))
    ring = ringed(PORT[0], PORT[1], 1.77, 44)
    hull_out("HullOutPort", 17, [(-4, 0.2, -6.0, -2.2, H, "step", 0.24), (0.2, 4, -6.0, -3.6, H, "plain", 0.24), (0.2, 4, -3.6, -2.2, H, "plain", 0.24),
                                 (-4, -2.35, -1.3, 1.4, H, "plain", 0.20), (-4, -2.35, 1.4, 4.0, H, "plain", 0.22), (2.35, 4, -1.3, 2.4, H, "plain", 0.22), (2.35, 4, 2.4, 4.0, O, "plain", 0.18), (-4, -1.3, 4.0, 8.0, H, "plain", 0.22), (-1.3, 1.9, 4.05, 8.0, H, "vent", 0.24), (1.9, 4, 4.0, 8.0, H, "plain", 0.16),
                                 (-4, -1.0, 9.1, 13.0, H, "patch", 0.24), (-4, -1.0, 13.0, 15.5, H, "step", 0.24), (0.3, 4, 9.1, 11.6, H, "plain", 0.26), (0.3, 4, 11.6, 15.5, H, "step", 0.22),
                                 (-4, 1.0, 16.3, 20.0, H, "plain", 0.24), (1.0, 4, 16.3, 18.6, H, "ribs", 0.20), (1.0, 4, 18.6, 20.0, F, "plain", 0.22)],
             fit_port, [ring], ((-2.7, 2.7), (-2.2, 0.8, 2.6), (-1.8, 1.4)))

    # Round the breach: the plates that stood there are gone, and what is left of them leans into the hole.
    def fit_breach(p, r):
        for k, (x, y, wide, long) in enumerate(((-3.72, 1.2, 1.3, 0.55), (-3.74, 3.0, 1.4, 0.70), (-3.70, 5.1, 1.6, 0.60), (3.72, 0.9, 1.2, 0.60), (3.74, 2.7, 1.6, 0.55), (3.70, 4.9, 1.7, 0.72))):
            s = math.copysign(1, x)
            petal(p, ("hull", "oxide", "hull")[k % 3], (x + s * 0.20, y, 0.34), (0, 1, 0), (-s, 0, 0), wide, long * 0.62, 0.16, ((0, -20), (0.4, -48), (1, -78)), 120 + k, 0.35, 6)
        for k, (x, wide, long) in enumerate(((-2.7, 1.7, 0.8), (-0.9, 1.9, 1.0), (1.1, 1.7, 0.7), (2.7, 1.6, 0.9))):
            petal(p, ("hull", "hull", "oxide", "hull")[k], (x, 7.52, 0.34), (1, 0, 0), (0, -1, 0), wide, long * 0.6, 0.17, ((0, -15), (0.4, -45), (1, -80)), 130 + k, 0.35, 6)
        for v in p.bm.verts:  # clear of the hole, and of the next bay
            v.co.z = max(0.0, v.co.z)
            if -0.05 < v.co.y < 6.9 and abs(v.co.x) > 3.0:
                v.co.x = math.copysign(min(4.0, max(3.60, abs(v.co.x))), v.co.x)
            elif abs(v.co.x) < 3.6 and v.co.y > 6.9:
                v.co.y = max(7.0, v.co.y)
        tie(p, at(-2.4, 10.8, 0.40))
        spine(p, 1.55, 9.2, 15.4, 0.66, 0.66, F, (0.42,))
        marker(p, at(-2.9, 18.9, 0.38))
        over(p, 0.2, -4.0, 3.2, 2.7, 0.42, "hull", 9)
    gap = [(-3.62, -0.02)] + [(-3.62 - q, 0.5 + k * 0.62) for k, q in enumerate((0.16, 0.02, 0.20, 0.06, 0.24, 0.03, 0.18, 0.05, 0.14, 0.02))] + [(-3.72, 6.62), (-3.63, 7.16)] + [(-3.4 + k * 0.62, 7.03 + q) for k, q in enumerate((0.10, 0.32, 0.06, 0.26, 0.10, 0.36, 0.04, 0.24, 0.08, 0.30, 0.05, 0.12))] + [(3.66, 7.04), (3.78, 6.7)] + [(3.62 + q, 6.2 - k * 0.62) for k, q in enumerate((0.05, 0.20, 0.03, 0.17, 0.06, 0.24, 0.02, 0.16, 0.05, 0.12))] + [(3.62, -0.02)]
    hull_out("HullOutBreach", 23, [(-4, -1.6, -6.0, -2.2, H, "plain", 0.24), (-1.6, 1.4, -6.0, -3.8, H, "patch", 0.24), (-1.6, 1.4, -3.8, -2.2, H, "ribs", 0.18), (1.4, 4, -6.0, -2.2, H, "step", 0.24),
                                   (-4, 0.3, -1.3, -0.12, H, "plain", 0.20), (0.3, 4, -1.3, -0.12, H, "plain", 0.24), (-4, -0.6, 7.72, 8.0, H, "plain", 0.24), (-0.6, 4, 7.72, 8.0, H, "plain", 0.20),
                                   (-4, -0.8, 9.1, 12.4, H, "plain", 0.24), (-4, -0.8, 12.4, 15.5, H, "vent", 0.22), (-0.8, 0.95, 9.1, 15.5, H, "step", 0.22), (2.15, 4, 9.1, 11.9, O, "plain", 0.24), (2.15, 4, 11.9, 15.5, H, "hatch", 0.24),
                                   (-4, -1.8, 16.3, 20.0, H, "plain", 0.24), (-1.8, 4, 16.3, 18.1, H, "plain", 0.24), (-1.8, 1.2, 18.1, 20.0, H, "step", 0.20), (1.2, 4, 18.1, 20.0, H, "plain", 0.22)],
             fit_breach, [gap], ((-1.9, 0.9), (-2.4, 1.0), (-0.4, 2.2)))


# --- the clamp -------------------------------------------------------------------------------

def jaw():
    """One of the hands the ship holds on with. Its fingers went into the rock a hundred years ago and have not moved."""
    p = Piece("Jaw")
    side = at(0, 0, 0, 0, 0, 90)  # a drum lying along x
    # The root: a foot on the hull, a dark casting, armour round it, open in front for the boom to swing in.
    p.slab("iron", at(0, 0, 0.16), octagon(4.0, 4.1, 0.95, 0.16), 0.36, 0.08)
    for x, y in [(sx * 1.05, sy * 1.86) for sx in (-1, 0, 1) for sy in (-1, 1)] + [(sx * 1.80, sy * 0.72) for sx in (-1, 1) for sy in (-1, 1)]:
        bolt_head(p, at(x * 0.98, y * 0.98, 0.33, 0, FACE), 0.10, "steel", 9)
    loft(p, "frame", at(), [(3.30, 3.40, 0.62, 0.30), (3.36, 3.46, 0.70, 0.42), (3.26, 3.30, 0.74, 1.30), (3.02, 2.96, 0.72, 1.62), (2.80, 2.70, 0.60, 1.68)], n=2)
    for s in (-1, 1):
        cheek = soften([(-0.5, -1.45), (-2.2, -1.45), (-3.55, -0.62), (-3.72, 0.25), (-3.40, 1.05), (-2.6, 1.42), (-0.5, 1.55)], [0.1, 0.4, 0.5, 0.5, 0.5, 0.4, 0.1], 4)
        p.slab("frame", at(s * 1.30, 0, 0, 90), cheek, 0.52, 0.12)
        inner = soften([(-1.2, -1.05), (-2.1, -1.05), (-2.35, -0.9), (-2.35, 0.95), (-1.2, 1.12)], 0.22, 3)
        p.slab("hull", at(s * 1.60, 0, 0, 90), inner, 0.20, 0.06)
        p.lathe("steel", at(s * 1.52, 0.10, 2.78, 0, 0, -90 * s), [(0.86, -0.02), (0.86, 0.10), (0.78, 0.18), (0.56, 0.18), (0.52, 0.12), (0.30, 0.12), (0.26, 0.24), (0, 0.26)], 34)
        for k in range(8):
            bolt_head(p, at(s * 1.69, 0.10, 2.78, 0, 0, -90 * s) @ at(0, 0, 0, k * 45 + 12) @ at(0.67, 0, 0), 0.062, "steel", 8)
        # Its armour: two broad shells over the casting and a brow.
        shell(p, "hull", at(s * 1.70, 0.08, 0.80, 90 * s), (0.72, 2.3, 0.22), 0.20, 0.07)
    shell(p, "hull", at(0, 1.72, 1.00, 0, -90) @ at(0, 0, 0.02), (2.5, 1.15, 0.24), 0.26, 0.08)
    shell(p, "oxide", at(0, -1.72, 1.00, 0, 90) @ at(0, 0, 0.02), (2.4, 1.15, 0.22), 0.26, 0.08)
    # The boom: a dark core, bowed, with plate laid along it in lengths.
    line = curve([(0, 0.10, 2.4), (0, 0.55, 3.8), (0, 1.12, 5.6), (0, 1.42, 7.4), (0, 1.32, 9.0)], 0.45)
    n = len(line) - 1

    def girth(t, grow=0.0):
        w, h = 1.86 - 0.42 * t, 1.55 + 0.50 * math.sin(math.pi * min(1, t * 1.15)) - 0.35 * t
        return w + grow, h + grow, 0.30
    sweep(p, "iron", line, [girth(k / n) for k in range(n + 1)], n=3)
    p.lathe("iron", at(0, 0.10, 2.78) @ side, [(0, -1.10), (0.92, -1.10), (1.00, -1.02), (1.00, 1.02), (0.92, 1.10), (0, 1.10)], 34)
    for a, b, mat in ((0.12, 0.36, "drum"), (0.385, 0.66, "drum"), (0.685, 0.90, "oxide")):
        m = 9
        got = []
        for k in range(m + 1):
            t = a + (b - a) * k / m
            i = min(n - 1, int(t * n))
            got.append(line[i].lerp(line[i + 1], t * n - i))
        first, last = got[0], got[-1]
        got = [first, first.lerp(got[1], 0.16), *got[1:-1], last.lerp(got[-2], 0.16), last]
        grow = [0.04, 0.16, *[0.20] * (m - 1), 0.16, 0.04]
        ts = [a, a + 0.004, *[a + (b - a) * k / m for k in range(1, m)], b - 0.004, b]
        sweep(p, mat, got, [girth(t, g) for t, g in zip(ts, grow)], n=4)
        mid = got[len(got) // 2]
        way = (got[len(got) // 2 + 1] - got[len(got) // 2 - 1]).normalized()
        tilt = math.degrees(math.atan2(way.y, way.z))
        w, h, _ = girth((a + b) / 2, 0.20)
        for s in (-1, 1):  # a stiffener let into each cheek, bolts round it
            q = at(s * w / 2, mid.y, mid.z, 90 * s) @ at(0, 0, 0, 0, 0, tilt * s)
            long = (last - first).length
            pod(p, mat, q @ at(0, 0, -0.02), (long * 0.66, h * 0.46, 0.13), 0.20, 0.06, 0.01, 3, 4)
            for u in (-1, 1):
                for v in (-1, 1):
                    bolt_head(p, q @ at(u * long * 0.40, v * h * 0.30, 0.0, 0, FACE), 0.055, "steel", 8)
    # Four rams: two thick ones below that lift, two above that hold it down.
    def ram(a, b, r, share=0.56, mat="grinder"):
        a, b = Vector(a), Vector(b)
        w, long = aim(a, b), (b - a).length
        cut = long * (share - 0.5)
        p.lathe(mat, w, [(0, -long / 2), (r * 0.9, -long / 2), (r, -long / 2 + r * 0.3), (r, cut - r * 0.5), (r * 0.9, cut - r * 0.35)], 24)
        for h in (-long / 2 + r * 0.9, cut - r * 0.6):
            p.lathe("iron", w @ at(0, h, 0), [(r * 0.98, -r * 0.34), (r * 1.16, -r * 0.28), (r * 1.16, r * 0.28), (r * 0.98, r * 0.34)], 24)
        p.lathe("steel", w, [(r * 0.80, cut - r * 0.4), (r * 0.84, cut), (r * 0.60, cut + r * 0.06), (r * 0.60, long / 2), (0, long / 2)], 24)
        for q in (a, b):
            p.lathe("iron", at(*q) @ side, [(0, -r * 1.05), (r * 1.05, -r * 1.05), (r * 1.20, -r * 0.9), (r * 1.20, r * 0.9), (r * 1.05, r * 1.05), (0, r * 1.05)], 24)
            p.lathe("steel", at(*q) @ side, [(0, -r * 1.35), (r * 0.5, -r * 1.35), (r * 0.5, r * 1.35), (0, r * 1.35)], 16)
        return w, cut
    for s in (-1, 1):
        ram((s * 1.22, -1.30, 2.35), (s * 1.12, 0.22, 6.35), 0.30)
        for y, z, t in ((-1.30, 2.35, 0), (0.22, 6.35, 1)):  # the lugs they pull on
            p.slab("iron", at(s * (0.82 if t == 0 else 0.74), 0, 0, 90), soften([(-z - 0.42, y + (0.1 if t == 0 else 0.75)), (-z + 0.42, y + (0.1 if t == 0 else 0.75)), (-z + 0.34, y - 0.26), (-z - 0.34, y - 0.26)], 0.16, 3), 0.40, 0.06)
        flex(p, [(s * 1.30, -0.4, 1.7), (s * 1.55, -0.9, 2.2), (s * 1.58, -0.62, 3.2), (s * 1.48, -0.55, 4.0)], 0.085, "rubber", True, "steel", 12)
        flex(p, [(s * 0.62, 1.72, 1.4), (s * 0.66, 2.05, 2.5), (s * 0.62, 1.85, 3.7), (s * 0.5, 1.86, 4.4)], 0.10, "rubber", True, "steel", 12)
        flex(p, [(s * 0.50, 2.26, 7.1), (s * 0.54, 2.52, 7.5), (s * 0.62, 2.72, 8.4), (s * 0.66, 2.50, 9.2), (s * 0.66, 2.02, 9.7)], 0.085, "rubber", True, "steel", 12)
    # The wrist: a drum in a fork, and a block that carries the fingers.
    hub = Vector((0, 1.30, 9.20))
    p.lathe("iron", at(*hub) @ side, [(0, -1.22), (0.90, -1.22), (1.02, -1.10), (1.02, 1.10), (0.90, 1.22), (0, 1.22)], 36)
    for s in (-1, 1):
        w = at(s * 1.18, hub.y, hub.z, 0, 0, -90 * s)
        p.lathe("frame", w, [(0.98, -0.42), (1.12, -0.36), (1.12, 0.06), (1.02, 0.16), (0.74, 0.16), (0.70, 0.10), (0.42, 0.10), (0.36, 0.24), (0, 0.26)], 34)
        for k in range(8):
            bolt_head(p, w @ at(0, 0.15, 0, k * 45) @ at(0.88, 0, 0), 0.060, "steel", 8)
    palm = at(0, 1.12, 10.15, 0, 10)
    loft(p, "frame", palm, [(2.5, 1.5, 0.45, -0.75), (3.1, 1.66, 0.50, -0.45), (3.4, 1.60, 0.50, 0.10), (3.3, 1.35, 0.45, 0.42), (3.0, 1.10, 0.36, 0.50)], n=3)
    shell(p, "hull", palm @ at(0, 0.80, -0.10, 0, -90), (2.6, 0.78, 0.20), 0.22, 0.07)
    tie(p, palm @ at(0, 0.92, -0.10, 0, -90) @ at(0, 0.2, 0), 0.24)
    # Three fingers: a knuckle, a first length in armour, a second knuckle, and a hook that thins to a worn point.
    for x, yaw, long, seed in ((-1.18, -9, 0.94, 0), (0.0, 0, 1.0, 1), (1.18, 9, 0.94, 2)):
        q = at(x, 0, 10.35, yaw)

        def put(points):
            return [q @ Vector((0, y, z * long)) for y, z in points]
        wide = q.to_3x3() @ Vector((1, 0, 0))
        w1 = q @ at(0, 1.00, 0.38 * long) @ side
        p.lathe("steel", w1, [(0, -0.52), (0.46, -0.52), (0.52, -0.46), (0.52, 0.46), (0.46, 0.52), (0, 0.52)], 26)
        bone = curve(put([(1.00, 0.38), (1.16, 0.95), (0.94, 1.52), (0.46, 1.98)]), 0.16)
        m = len(bone) - 1
        sweep(p, "iron", bone, [(0.74 - 0.10 * k / m, 0.80 - 0.10 * k / m, 0.18) for k in range(m + 1)], wide)
        cover = bone[2:-2]
        m = len(cover) - 1
        sweep(p, "hull", cover, [(0.94 - 0.10 * k / m - (0.12 if k in (0, m) else 0), 1.00 - 0.12 * k / m - (0.12 if k in (0, m) else 0), 0.24) for k in range(m + 1)], wide, 4)
        w2 = q @ at(0, 0.46, 1.98 * long)
        p.lathe("steel", w2 @ side, [(0, -0.48), (0.40, -0.48), (0.46, -0.42), (0.46, 0.42), (0.40, 0.48), (0, 0.48)], 26)
        for s in (-1, 1):
            p.lathe("frame", w2 @ at(s * 0.46, 0, 0, 0, 0, -90 * s), [(0.42, -0.10), (0.42, 0.06), (0.34, 0.12), (0.18, 0.12), (0.14, 0.06), (0, 0.06)], 22)
        hook = curve(put([(0.50, 1.86), (0.24, 2.28), (-0.42, 2.62), (-1.30, 2.78), (-2.20, 2.74), (-3.05, 2.52)]), 0.24)
        m = len(hook) - 1
        sweep(p, "iron", hook[:int(m * 0.75)], [((0.70 - 0.52 * (k / m) ** 1.5), (0.86 - 0.70 * (k / m) ** 1.6), 0.16 - 0.10 * k / m) for k in range(int(m * 0.75))], wide, 3)
        top = hook[1:int(m * 0.56)]
        t = len(top) - 1
        sweep(p, ("drum", "oxide", "drum")[seed], top, [(0.88 - 0.18 * k / t - (0.14 if k in (0, t) else 0), 1.02 - 0.20 * k / t - (0.14 if k in (0, t) else 0), 0.24) for k in range(t + 1)], wide, 4)
        point = hook[int(m * 0.60):]
        t = len(point) - 1
        sweep(p, "steel", point, [((0.62 - 0.52 * (k / t) ** 1.25) - (0.08 if k == 0 else 0), (0.72 - 0.60 * (k / t) ** 1.3) - (0.08 if k == 0 else 0), 0.13 - 0.10 * k / t) for k in range(t + 1)], wide, 3)
        # The short ram on its back that closes it.
        a, b = q @ Vector((0, 1.86, 0.30 * long)), q @ Vector((0, 1.10, 1.98 * long))
        ram(a, b, 0.15, 0.55, "motor")
        for u, y in ((0.30, 1.52), (1.98, 0.86)):
            p.slab("iron", q @ at(0, 0, 0, 90), soften([(-u * long - 0.22, y - 0.35), (-u * long + 0.22, y - 0.35), (-u * long + 0.15, y + 0.42), (-u * long - 0.15, y + 0.42)], 0.08, 2), 0.16, 0.03)
    wear_rims(p, 0.030, 0.06)
    return lean(p)


# --- what lies about in the diggings ---------------------------------------------------------

def rig():
    """A work lamp the miners stood in the cut: a fat head on a short stout tripod."""
    p = Piece("Rig")
    p.lathe("frame", at(0, 0.88, 0), [(0, -0.16), (0.085, -0.16), (0.12, -0.12), (0.12, 0.04), (0.095, 0.09), (0.075, 0.10), (0, 0.10)], 22)
    p.lathe("steel", at(0, 1.20, 0), [(0.045, -0.25), (0.045, 0.16)], 18)
    p.lathe("frame", at(0, 1.02, 0), [(0.045, -0.05), (0.072, -0.045), (0.072, 0.045), (0.045, 0.05)], 18)
    p.box("red", at(0.105, 1.02, 0), (0.085, 0.030, 0.030), 0.012)
    for k in range(3):
        q = at(0, 0, 0, k * 120 + 90)
        a, b = Vector((0, 0.86, 0.10)), Vector((0, 0.075, 0.47))
        w = aim(a, b) @ at(0, 0, 0, 0, -90)  # z of this runs up from the foot
        h = (b - a).length / 2
        limb(p, "frame", q @ w, [(-h * 0.12, 0.070, 0.080, 3), (h * 0.5, 0.082, 0.095, 3), (h * 1.0, 0.075, 0.085, 3)], 0.010, 18, 2)
        limb(p, "steel", q @ w, [(-h * 0.98, 0.050, 0.056, 3), (-h * 0.05, 0.050, 0.056, 3)], 0.006, 14, 1)
        pressed(p, "line", q @ w, [(-h * 0.16, 0.096, 0.106, 3), (h * 0.10, 0.096, 0.106, 3)], 0, 360, 0.010, 18, 1)
        knuckle(p, q @ at(0, 0.85, 0.105, 0, 0, 90), 0.052, 0.13, "iron")
        p.lathe("steel", q @ at(0, 0, 0.485), [(0, 0.03), (0.105, 0.0), (0.115, 0.006), (0.110, 0.022), (0.055, 0.040), (0.045, 0.085), (0, 0.095)], 18)
        p.pipe("steel", [q @ Vector((0, 0.50, 0.05)), q @ Vector((0, 0.50, 0.28))], 0.014, 0, 10)
    p.lathe("frame", at(0, 0.50, 0), [(0, -0.05), (0.060, -0.05), (0.070, -0.03), (0.070, 0.03), (0.060, 0.05), (0, 0.05)], 18)
    # The head, tipped a little down, in a yoke.
    p.pipe("frame", [(-0.375, 1.68, -0.02), (-0.375, 1.40, -0.02), (0.375, 1.40, -0.02), (0.375, 1.68, -0.02)], 0.030, 0.12, 14)
    h = at(0, 1.68, 0, 0, 0)
    p.lathe("frame", at(0, 1.38, -0.02), [(0, -0.05), (0.07, -0.05), (0.085, -0.02), (0.085, 0.03), (0.06, 0.055), (0, 0.055)], 20)
    loft(p, "grinder", h, [(0.36, 0.22, 0.09, -0.215), (0.48, 0.32, 0.11, -0.185), (0.60, 0.385, 0.12, -0.08), (0.640, 0.405, 0.12, 0.02), (0.640, 0.405, 0.12, 0.070)], n=5)
    bezel(p, "shell_dark", h @ at(0, 0, 0.060), (0.675, 0.435, 0.13), (0.555, 0.315, 0.075), 0.085, 0.022, n=6, lip=0.012)
    shell(p, "steel", h @ at(0, 0, 0.078), (0.56, 0.32, 0.010), 0.07, 0)
    for x in (-0.142, 0.142):
        pod(p, "beam", h @ at(x, 0, 0.083), (0.250, 0.275, 0.016), 0.055, 0.008, 0.002, 5, 3)
    for k in range(6):
        p.slab("shell_dark", h @ at(-0.175 + k * 0.07, 0, 0, 90), soften([(0.10, -0.165), (0.235, -0.12), (0.262, -0.06), (0.262, 0.06), (0.235, 0.12), (0.10, 0.165)], 0.03, 2), 0.022, 0.006)
    p.pipe("rubber", [h @ Vector(v) for v in ((-0.15, 0.19, -0.05), (-0.15, 0.245, -0.05), (0.15, 0.245, -0.05), (0.15, 0.19, -0.05))], 0.017, 0.045, 12)
    for s in (-1, 1):  # a red wheel each side to tip it by
        w = h @ at(s * 0.32, 0, -0.02, 0, 0, -90 * s)
        p.lathe("steel", w, [(0, 0), (0.045, 0), (0.045, 0.045), (0, 0.045)], 16)
        p.lathe("red", w, [(0.03, 0.075), (0.066, 0.078), (0.072, 0.092), (0.066, 0.112), (0.03, 0.118), (0, 0.118)], 16)
    gland(p, h @ at(0.21, -0.10, -0.175, 0, -90), 0.022)
    flex(p, [(0.21, 1.58, -0.20), (0.23, 1.44, -0.33), (0.16, 1.05, -0.24), (0.10, 0.62, -0.20), (0.12, 0.20, -0.30), (0.10, 0.035, -0.46), (-0.10, 0.028, -0.62), (-0.32, 0.028, -0.60)], 0.021, "rubber", False, None, 10)
    w = aim((-0.32, 0.028, -0.60), (-0.36, 0.030, -0.596))
    p.lathe("copper", w, [(0.012, -0.02), (0.012, 0.03), (0, 0.036)], 8)
    wear_rims(p, 0.006, 0.004)
    return lean(p)


def trolley():
    """An ore sled that somebody overloaded and left. It is drawn toward +z; the runner on +x has buckled."""
    p = Piece("Trolley")
    tilt = at(0, 0, 0, 0, 0, -3.0)

    def cup(y, w, d, r, dx=0.0, dz=0.0):
        return [tilt @ Vector((a + dx, y, -b + dz)) for a, b in rounded(w, d, r, 5)]
    # The tub, a thick pressing, its nose raked and its rim rolled over a bar.
    out = [cup(0.27, 0.64, 1.28, 0.12), cup(0.29, 0.70, 1.36, 0.15), cup(0.44, 0.84, 1.62, 0.18, 0, 0.02), cup(0.66, 1.00, 1.90, 0.20, 0, 0.04)]
    inn = [cup(0.665, 0.92, 1.82, 0.17, 0, 0.04), cup(0.44, 0.76, 1.54, 0.14, 0, 0.02), cup(0.34, 0.62, 1.30, 0.10)]
    skin(p, "grinder", out + inn)
    rim = cup(0.665, 1.00, 1.90, 0.20, 0, 0.04)
    mid = sum(rim, Vector()) / len(rim)
    skin(p, "steel", [[q + (q - mid).normalized() * 0.036 * math.cos(b) + Vector((0, 0.036 * math.sin(b), 0)) for b in [j * math.tau / 8 for j in range(8)]] for q in rim], loop=True)
    for s in (-1, 1):  # pressed ribs
        for z in (-0.62, -0.08, 0.46):
            pod(p, "grinder", tilt @ at(s * 0.445, 0.46, z, 90 * s) @ at(0, 0, 0, 0, 20), (0.15, 0.32, 0.07), 0.05, 0.025, 0.004, 3, 3)
    pod(p, "liner_dark", tilt @ at(0, 0.47, -0.830, 180) @ at(0, 0, 0, 0, 24), (0.42, 0.22, 0.03), 0.05, 0.012, 0.002, 4, 3)
    grab(p, tilt @ at(0, 0.485, -0.862, 180) @ at(0, 0, 0, 0, 24), 0.26, 0.055, 0.014, "red")
    # The bed it sits on: two cross-bearers, and a runner under each side.
    for z in (-0.46, 0.40):
        loft(p, "frame", tilt @ at(0, 0.235, z, 90), [(0.10, 0.07, 0.025, -0.40), (0.13, 0.10, 0.035, -0.37), (0.13, 0.10, 0.035, 0.37), (0.10, 0.07, 0.025, 0.40)], n=3)
    good = curve([(-0.36, 0.045, -0.92), (-0.36, 0.040, -0.4), (-0.36, 0.040, 0.3), (-0.36, 0.060, 0.74), (-0.36, 0.20, 0.98), (-0.36, 0.36, 1.04)], 0.09)
    bent = curve([(0.36, 0.050, -0.92), (0.36, 0.040, -0.45), (0.37, 0.040, -0.05), (0.42, 0.040, 0.30), (0.53, 0.050, 0.58), (0.56, 0.14, 0.80), (0.48, 0.30, 0.90)], 0.09)
    for line, mat in ((good, "steel"), (bent, "steel")):
        n = len(line) - 1
        sweep(p, mat, line, [(0.13 - (0.04 if k in (0, n) else 0), 0.075 - (0.03 if k in (0, n) else 0), 0.024) for k in range(n + 1)], n=3)
        sweep(p, "frame", [q + Vector((0, 0.052, 0)) for q in line[1:-5]], [(0.07, 0.055, 0.02)] * (n - 5), n=2)
    for x, z in ((-0.36, -0.46), (-0.36, 0.40), (0.36, -0.46)):
        loft(p, "frame", up(x, 0.07, z), [(0.11, 0.20, 0.035, 0), (0.10, 0.15, 0.035, 0.05), (0.10, 0.12, 0.035, 0.17)], n=3)
    torn_end(p, "frame", curve([tilt @ Vector((0.36, 0.23, 0.40)), Vector((0.375, 0.17, 0.41)), Vector((0.41, 0.12, 0.45))], 0.04), rounded(0.09, 0.11, 0.03, 2), 3, 0.03, 1.1, 0.012)
    # The drawbar, dropped on the ground, with its eye.
    p.pipe("frame", [(-0.22, 0.23, 0.42), (-0.17, 0.20, 0.86), (-0.02, 0.05, 1.18)], 0.030, 0.1, 12)
    p.pipe("frame", [(0.18, 0.21, 0.42), (0.13, 0.17, 0.86), (-0.02, 0.05, 1.18)], 0.030, 0.1, 12)
    p.lathe("steel", at(-0.02, 0.045, 1.24), [(0.040, -0.024), (0.066, -0.022), (0.078, 0.0), (0.066, 0.022), (0.040, 0.024), (0.034, 0.0), (0.040, -0.024)], 20)
    # The load: fines to the brim, piled up on one side, lumps on top and a few over the edge.
    slot, nx, nz = p._slot("dust"), 12, 20

    def heap(x, z):
        return 0.60 + 0.26 * math.exp(-((x - 0.13) / 0.26) ** 2 - ((z + 0.12) / 0.55) ** 2) + 0.05 * noise.noise(Vector((x * 5, z * 5, 2)))
    grid = [[p.bm.verts.new(tilt @ Vector((x, heap(x, z + 0.04), z + 0.04))) for x in [-0.42 + 0.84 * i / nx for i in range(nx + 1)]] for z in [-0.86 + 1.72 * k / nz for k in range(nz + 1)]]
    for a, b in zip(grid, grid[1:]):
        for i in range(nx):
            c = (a[i].co + b[i + 1].co) / 2
            if abs(c.x) > 0.33 and abs(c.z - 0.04) > 0.74 and math.hypot(abs(c.x) - 0.33, abs(c.z - 0.04) - 0.74) > 0.10:
                continue  # round the corners of the tub
            f = p.bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, Vector((0, 1000, 0))))
    for v in [v for row in grid for v in row if not v.link_faces]:
        p.bm.verts.remove(v)
    r = random.Random(4)
    for k in range(34):
        x, z = max(-0.38, min(0.43, r.gauss(0.10, 0.22))), max(-0.78, min(0.84, r.gauss(-0.05, 0.42)))
        d = r.uniform(0.05, 0.10) if k % 4 else r.uniform(0.12, 0.17)
        rock(p, tilt @ at(x, heap(x, z) + d * 0.35, z, r.uniform(0, 360), r.uniform(-30, 30), r.uniform(-30, 30)), d, 300 + k, 2 if k % 4 == 0 else 1)
    for k, (x, z, d) in enumerate(((0.66, -0.30, 0.13), (0.74, 0.02, 0.08), (0.62, 0.22, 0.06), (0.80, -0.46, 0.06))):
        rock(p, at(x, d * 0.5, z, k * 70), d, 350 + k, 2)
    wear_rims(p, 0.010, 0.01)
    return lean(p)


def lump(name, seed, body, shows, how, stretch=(1.0, 0.78, 0.90), size=0.225):
    """A broken piece of rock the size of a head, with what it is worth running through it. how: the thickness of each vein, or
    none for whole blocks bedded in it."""
    p, q = Piece(name), random.Random(seed)
    o = Vector((seed * 3.7, seed * 1.3, 0))
    seams = [(Vector((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized(), q.uniform(-0.40, 0.40), w) for w in how]

    def splits(n, low, high):
        out = []
        for _ in range(n):
            a, h = q.uniform(0, math.tau), q.uniform(-1, 1)
            s = math.sqrt(1 - h * h)
            out.append((Vector((s * math.cos(a), h, s * math.sin(a))), q.uniform(low, high)))
        return out + [(Vector(v), high) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]

    def inside(c):
        """Above 0 in a vein, below it in plain rock."""
        wander = 0.22 * noise.noise(c * 1.9 + o) + 0.07 * noise.noise(c * 6 + o)
        return max((w * (1 + 0.8 * noise.noise(c * 3.3 - o)) - abs(c.dot(n) - k + wander) for n, k, w in seams), default=-1)

    def chunk(where, big, planes, fine, hard, rough, off, mat):
        """A stone split along planes. `hard`: how crisp the edges between them stay."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1.0)
        for v in bm.verts:
            d = v.co.normalized()
            r = min(1.25, sum(max(0.0, d.dot(n) / h) ** hard for n, h in planes) ** (-1.0 / hard))
            v.co = d * r * (1 + rough * (0.5 * noise.noise(d * 3.1 + off) + 0.36 * noise.noise(d * 8 + off) + 0.26 * noise.noise(d * 19 + off)))
        if seams:  # cut the mesh along the rim of each vein
            worth = {v: inside(v.co) for v in bm.verts}
            for e in list(bm.edges):
                a, b = e.verts
                if worth[a] * worth[b] < 0:
                    t = min(0.92, max(0.08, worth[a] / (worth[a] - worth[b])))
                    worth[bmesh.utils.edge_split(e, a, t)[1]] = 0.0
            for f in list(bm.faces):
                rim = [v for v in f.verts if worth[v] == 0.0]
                if len(rim) == 2 and len(f.verts) > 3:
                    bmesh.utils.face_split(f, rim[0], rim[1])
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        rich, poor = p._slot(shows), p._slot(mat)
        for f in bm.faces:
            f.smooth, f.material_index = True, rich if seams and sum(worth[v] for v in f.verts) > 0 else poor
        if seams:
            for v in bm.verts:  # metal stands out of the rock in knots; the rock has crumbled away beside it
                if worth[v] > 0:
                    v.co *= 1 + min(0.035, worth[v] * 0.6) * (1 + 0.9 * noise.noise(v.co * 6 + off))
                elif 0 > worth[v] > -0.09:
                    v.co *= 0.975 - 0.15 * worth[v]
        for v in bm.verts:
            v.co = where @ (Vector((v.co.x * stretch[0], v.co.y * stretch[1], v.co.z * stretch[2])) * big)
        me = bpy.data.meshes.new("stone")
        bm.to_mesh(me)
        bm.free()
        p.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    if how:
        chunk(at(), size, splits(9, 0.60, 0.96), 5, 44, 0.075, o, body)
    else:  # whole blocks, clear and hard edged, in a rind of rock
        chunk(at(0, -0.035, 0, 0, 0, 0), size * 0.90, splits(8, 0.58, 0.95), 4, 36, 0.10, o, body)
        for k, (x, y, z, d) in enumerate(((-0.02, 0.075, 0.055, 0.135), (0.10, 0.05, -0.02, 0.120), (-0.11, 0.04, -0.04, 0.115), (0.07, 0.00, 0.12, 0.085), (0.02, 0.07, -0.10, 0.100), (-0.13, -0.01, 0.08, 0.080))):
            chunk(at(x, y, z, k * 77, k * 31, k * 50), d, splits(7, 0.55, 0.92), 3, 90, 0.010, o + Vector((k, 0, 0)), shows if k % 2 else "lens")
    return lean(p)


def wrist_ring(p, w, r):
    """What a droid's forearm closes on: a steel ring with three lugs, and the dark contacts inside it. y of `w` points back at the droid."""
    p.lathe("steel", w, [(r * 0.62, -0.004), (r, -0.004), (r * 1.06, 0.006), (r * 1.06, 0.026), (r, 0.034), (r * 0.80, 0.034), (r * 0.74, 0.026), (r * 0.74, 0.006), (r * 0.62, 0.006)], 26)
    p.lathe("shell_dark", w, [(r * 0.75, 0.010), (0, 0.010)], 22)
    for k in range(3):
        p.box("iron", w @ at(0, 0.016, 0, k * 120 + 30) @ at(r * 1.08, 0, 0), (0.026, 0.030, 0.042), 0.007)
        p.lathe("copper", w @ at(0, 0.010, 0, k * 120) @ at(r * 0.42, 0, 0), [(0.011, 0), (0.011, 0.012), (0.008, 0.015), (0, 0.015)], 10)


def part_drill():
    """A rock drill that takes the place of a droid's hand. It points to -z."""
    p, w = Piece("PartDrill"), at(0, 0, 0, 0, -FACE)  # y of this runs forward
    wrist_ring(p, at(0, 0, 0.215, 0, FACE), 0.072)
    p.lathe("motor", w, [(0, -0.215), (0.066, -0.215), (0.082, -0.205), (0.090, -0.185), (0.090, -0.045), (0.083, -0.030), (0.070, -0.026), (0, -0.026)], 30)
    for k in range(12):  # cooling ribs, missing where the gearbox lies
        a = k * 30 + 15
        if 60 < a < 120:
            continue
        loft(p, "motor", at(0, 0, 0, 0, 0, a) @ at(0.090, 0, 0.115), [(0.010, 0.010, 0.003, -0.064), (0.020, 0.014, 0.005, -0.056), (0.020, 0.014, 0.005, 0.056), (0.010, 0.010, 0.003, 0.064)], n=2)
    limb(p, "shell", at(0, 0.084, 0.09), [(-0.105, 0.070, 0.050, 3.2), (-0.06, 0.088, 0.066, 3.2), (0.06, 0.088, 0.066, 3.2), (0.105, 0.066, 0.046, 3.2)], 0.010, 22, 2)
    p.box("lens", at(0, 0.1175, 0.10), (0.026, 0.006, 0.050), 0.002)
    for z in (0.045, 0.150):
        for s in (-1, 1):
            stud(p, at(s * 0.025, 0.1165, z, 0, -90), 0.0055)
    p.pipe("red", [(0.0, -0.080, 0.165), (0.0, -0.130, 0.150), (0.0, -0.130, 0.060), (0.0, -0.080, 0.045)], 0.012, 0.030, 10)
    flex(p, [(0.060, 0.070, 0.175), (0.105, 0.075, 0.13), (0.112, 0.045, 0.05), (0.078, 0.030, -0.005)], 0.0115, "rubber", True, "steel", 8)
    # The chuck: a fat sleeve with six flats cut in it, and a band of yellow to say keep off.
    p.lathe("steel", w, [(0.060, -0.030), (0.084, -0.022), (0.092, -0.008), (0.092, 0.012), (0.088, 0.018)], 30)
    p.lathe("line", w, [(0.0875, 0.014), (0.0900, 0.018), (0.0900, 0.034), (0.0875, 0.038)], 30)
    p.lathe("iron", w, [(0.088, 0.032), (0.088, 0.086), (0.080, 0.100), (0.060, 0.108), (0, 0.108)], 30)
    for k in range(6):
        p.box("steel", at(0, 0, 0, 0, 0, k * 60) @ at(0.085, 0, -0.064), (0.014, 0.034, 0.040), 0.004)
    # The bit: three legs, three cones that roll on the rock, studded with hard buttons.
    p.lathe("steel", w, [(0.050, 0.104), (0.056, 0.110), (0.056, 0.140), (0.046, 0.158), (0, 0.166)], 24)
    for k in range(3):
        q = at(0, 0, 0, 0, 0, k * 120 + 90)
        limb(p, "steel", q @ at(0.050, 0, -0.158, 180), [(-0.030, 0.034, 0.046, 3), (0.0, 0.038, 0.050, 3), (0.036, 0.028, 0.044, 3)], 0.006, 14, 1)
        c = q @ aim((0.062, 0, -0.196), (0.006, 0, -0.226))  # from the leg in toward the middle and forward
        p.lathe("bronze", c, [(0, -0.034), (0.036, -0.034), (0.044, -0.026), (0.044, -0.012), (0.034, 0.002), (0.034, 0.006), (0.024, 0.018), (0.024, 0.021), (0.012, 0.032), (0, 0.034)], 18)
        for rad, h, n, turn in ((0.044, -0.019, 9, 62), (0.032, 0.004, 7, 48), (0.020, 0.022, 4, 35)):
            for j in range(n):
                p.lathe("ceramic", c @ at(0, h, 0, j * 360 / n + rad * 900) @ at(rad - 0.002, 0, 0, 0, 0, -turn), [(0.0062, 0), (0.0056, 0.005), (0.0028, 0.0085), (0, 0.009)], 6)
    wear_rims(p, 0.0025, 0.0006)
    return lean(p)


def part_sounder():
    """It knocks on rock and listens. A dished plate that goes flat against the wall, on a sprung barrel. It faces -z."""
    p, w = Piece("PartSounder"), at(0, 0, 0, 0, -FACE)
    wrist_ring(p, at(0, 0, 0.100, 0, FACE), 0.072)
    p.lathe("motor", w, [(0, -0.100), (0.066, -0.100), (0.080, -0.090), (0.084, -0.074), (0.084, -0.024), (0.074, -0.012), (0, -0.012)], 28)
    for h in (-0.004, 0.012, 0.028):  # rubber folds, so that it can lie flat to a crooked face
        p.lathe("rubber", w, [(0.060, h - 0.009), (0.078, h - 0.003), (0.078, h + 0.003), (0.060, h + 0.009)], 26)
    p.lathe("shell", w, [(0.064, 0.036), (0.080, 0.040), (0.112, 0.056), (0.160, 0.072), (0.176, 0.082), (0.180, 0.094), (0.180, 0.106), (0.172, 0.114), (0.158, 0.112)], 40)
    p.lathe("shell_dark", w, [(0.160, 0.113), (0.150, 0.098), (0.110, 0.084), (0.055, 0.076), (0.040, 0.076)], 40)
    p.lathe("rubber", w, [(0.180, 0.094), (0.187, 0.098), (0.187, 0.112), (0.178, 0.120), (0.166, 0.116), (0.164, 0.108)], 40)
    for rad, h in ((0.128, 0.090), (0.096, 0.083), (0.066, 0.079)):
        p.lathe("steel", w, [(rad - 0.007, h - 0.006), (rad - 0.004, h + 0.006), (rad + 0.004, h + 0.007), (rad + 0.007, h - 0.004)], 36)
    p.lathe("copper", w, [(0.044, 0.072), (0.044, 0.096), (0.036, 0.106), (0.014, 0.112), (0, 0.112)], 26)
    for k in range(6):  # webs behind the dish
        q = at(0, 0, 0, 0, 0, k * 60 + 30)
        p.slab("shell", q @ at(0, 0, 0, 0, FACE), soften([(0.074, -0.030), (0.156, -0.066), (0.150, -0.076), (0.080, -0.054)], 0.004, 2), 0.012, 0.003)
    p.box("lens", at(0, 0.0835, 0.050), (0.030, 0.006, 0.018), 0.002)
    p.pipe("red", [(-0.050, -0.066, 0.052), (-0.050, -0.118, 0.052), (0.050, -0.118, 0.052), (0.050, -0.066, 0.052)], 0.012, 0.030, 10)
    flex(p, [(0.062, 0.050, 0.080), (0.110, 0.072, 0.060), (0.122, 0.070, -0.010), (0.104, 0.060, -0.052)], 0.0105, "rubber", True, "steel", 8)
    wear_rims(p, 0.003, 0.0008)
    return lean(p)


def check():
    """The openings stay open and nothing strays: the game's own solids and lights count on both."""
    for ob in bpy.data.objects:  # one bad face can fling a point a mile off, and the game sorts and lights by the box
        reach, side = max(abs(c) for v in ob.data.vertices for c in v.co), max(abs(v.co.x) for v in ob.data.vertices)
        assert reach < 20.2 and side < 4.1, f"{ob.name} reaches {reach:.2f}, {side:.2f} to the side"
    cx, cy = PORT
    for name, free in (("Breach", lambda x, y: abs(x) < 2.6 and 0.25 < y < 5.8), ("HullOutBreach", lambda x, y: abs(x) < 3.59 and 0.0 < y < 6.98),
                       ("WallPort", lambda x, y: math.hypot(x - cx, y - cy) < CLEAR - 0.005 and y > 0.125), ("HullOutPort", lambda x, y: math.hypot(x - cx, y - cy) < 1.74)):
        me = bpy.data.objects[name].data
        tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
        for x in range(-360, 361, 4):
            for y in range(-20, 701, 4):
                if free(x / 100, y / 100):
                    hit = tree.ray_cast(Vector((x / 100, -5, y / 100)), Vector((0, 1, 0)))[0]
                    assert hit is None, f"{name} is blocked at {x / 100}, {y / 100}, z {-hit.y:.2f}"


if __name__ == "__main__":
    for soft, fine, near, makes in ((0.03, 1.3, 0.8, (breach, wall_port, hull_outs, jaw)), (0.03, 0.6, 0.5, (port_leaf,)), (0.02, 0.5, 0.30, (rig, trolley))):
        if makes[0] is breach:
            start(soft=soft, grid=fine, near=near)
        shapes.SOFT, shapes.GRID, shapes.NEAR = soft, fine, near
        for make in makes:
            make()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.012, 0.4, 0.08
    lump("OreIron", 5, "ore", "steel", (0.13, 0.09, 0.05))
    lump("OreCopper", 8, "ore", "copper", (0.12, 0.09, 0.05), (0.95, 0.85, 0.92))
    lump("OreIce", 13, "ore", "fill_metal", ())
    part_drill(), part_sounder()
    check()
    export(sys.argv[sys.argv.index("--") + 1])
