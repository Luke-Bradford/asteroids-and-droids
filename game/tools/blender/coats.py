"""The three coats left on the hooks by the way into the crew's hall. Each is cut as a coat is cut (a body, two sleeves, a collar, open down the front),
hung on its hook by the loop at its neck, and let fall: Blender's cloth finds the folds, and it is kept as it came to rest.

    blender --background --python tools/blender/coats.py -- coats.blend

FIXED: each stands as its bay of the wall does (quarters.py), whose hooks are where `HOOKS` says. 0 is that bay's own nought.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import quarters  # noqa: E402
import shapes  # noqa: E402
from fit import Raw  # noqa: E402
from landing import finish  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "coats": (2048, ["Coat0", "Coat1", "Coat2"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
# Which hook, how long from the nape down, how long in the sleeve, how wide, of what, lined with what, and which of the ways it could fall. The second is a woman's or a boy's.
HOOKS = {"Coat0": (2, 1.02, 0.60, 0.27, "crew_rust", "crew_moss", 5), "Coat1": (3, 0.90, 0.54, 0.245, "crew_wool", "crew_felt", 6), "Coat2": (8, 1.08, 0.62, 0.285, "co_wool", "crew_rust", 15)}
STANDS = {name: [(0, 0, quarters.bay(0), 0)] for name in HOOKS}
PUT = shapes.TO_BLENDER
BACK = PUT.inverted()
DOT = 0.021  # metres between two threads of it, while it falls; it is made finer once it hangs


def rest(long, arm, wide, seed):
    """The coat as it is cut, filled out as if somebody stood in it, its nape at 0: closed, for a moment, so that it can be drawn all in one."""
    r = random.Random(seed)
    bm = bmesh.new()

    def tube(rows):
        rings = [[bm.verts.new(PUT @ v) for v in row] for row in rows]
        for a, b in zip(rings, rings[1:]):
            for k in range(len(a)):
                bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])

    def ring(c, x, z, turn=0.0, n=40):
        """An oval round `c`, `x` by `z`, leant over by `turn` in the plane of the wall."""
        out = []
        for k in range(n):
            a = math.tau * k / n
            p = Vector((x * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0, z * math.sin(a)))
            out.append(c + Vector((p.x * math.cos(turn), p.x * math.sin(turn), p.z)))
        return out
    mid = 0.085  # how far before the nape the middle of it is
    body = [(-long, wide * 1.10, 0.150), (-long * 0.62, wide * 1.0, 0.140), (-0.30, wide * 0.97, 0.132), (-0.16, wide * 0.98, 0.120), (-0.075, wide * 0.84, 0.100), (-0.030, wide * 0.50, 0.085), (-0.004, 0.092, 0.078), (0.030, 0.082, 0.072), (0.085, 0.092, 0.080)]
    tube([ring(Vector((0, y, mid)), x, z) for y, x, z in body])
    for s in (-1, 1):
        lean = math.radians(r.uniform(16, 22))
        way = Vector((s * math.sin(lean), -math.cos(lean), 0.10)).normalized()
        top = Vector((s * (wide * 0.80), -0.135, mid))
        tube([ring(top + way * d, a, b, s * lean * 0.9, 28) for d, a, b in ((-0.03, 0.070, 0.075), (0.06, 0.092, 0.092), (arm * 0.5, 0.082, 0.084), (arm - 0.05, 0.070, 0.072))])
    me = bpy.data.meshes.new("cut")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("cut", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("one", "REMESH")
    m.mode, m.voxel_size, m.adaptivity, m.use_smooth_shade = "VOXEL", DOT, 0.0, True
    m = ob.modifiers.new("soft", "SMOOTH")
    m.factor, m.iterations = 0.5, 6
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    # Then the scissors: the hem, the cuffs and the neck are open, and so is the front.
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = []
    for f in bm.faces:
        c, n = BACK @ f.calc_center_median(), BACK.to_3x3() @ f.normal
        low, cuff = c.y < -long + 0.012 and n.y < -0.5, abs(c.x) > wide * 0.72 and n.y < -0.75 and -0.135 - arm - 0.03 < c.y < -arm * 0.80 - 0.05
        if low or cuff or (c.y > 0.065 and n.y > 0.3) or (abs(c.x - 0.006) < DOT * 0.62 and c.z > mid and c.y < 0.2):
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # Nothing that hangs by less than a hand's breadth of itself, and no thread out of line at a hem.
    left = set(bm.verts)
    while left:
        one, some = [left.pop()], []
        while one:
            v = one.pop()
            some.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.discard(w)
                    one.append(w)
        if len(some) < 400:
            bmesh.ops.delete(bm, geom=some, context="VERTS")
    for _ in range(6):
        to = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / 2 for v in bm.verts if v.is_boundary and sum(e.is_boundary for e in v.link_edges) == 2}
        for v, c in to.items():
            v.co = v.co.lerp(c, 0.5)
    me = bpy.data.meshes.new("coat")
    bm.to_mesh(me)
    bm.free()
    return me


def hung(me, peg, seed, frames=110):
    """Let it fall from `peg`, in front of the wall it hangs on. Gives back where each of its points came to rest."""
    r = random.Random(seed + 50)
    ob = bpy.data.objects.new("hung", me.copy())
    s = bpy.context.scene
    s.collection.objects.link(ob)
    ob.matrix_world = PUT @ at(peg.x, peg.y, peg.z, r.uniform(-7, 7)) @ BACK
    wall = bpy.data.meshes.new("wall")
    q = [PUT @ Vector(v) for v in ((-3, -1, 0.004), (3, -1, 0.004), (3, 4, 0.004), (-3, 4, 0.004), (-3, 1.86, 0.018), (3, 1.86, 0.018), (3, 1.98, 0.018), (-3, 1.98, 0.018))]
    wall.from_pydata(q, [], [(0, 1, 2, 3), (4, 5, 6, 7)])
    wo = bpy.data.objects.new("wall", wall)
    s.collection.objects.link(wo)
    wo.modifiers.new("hit", "COLLISION")
    c = wo.collision
    c.thickness_outer, c.thickness_inner, c.cloth_friction, c.damping, c.use_culling = 0.004, 0.05, 6.0, 0.4, False
    g = ob.vertex_groups.new(name="held")
    nape = [v.index for v in ob.data.vertices if (BACK @ v.co - Vector((0, 0.030, 0.010))).length < 0.024]
    assert nape, "nothing to hang it by"
    g.add(nape, 1.0, "REPLACE")
    mod = ob.modifiers.new("cloth", "CLOTH")
    c, h = mod.settings, mod.collision_settings
    c.quality, c.mass, c.air_damping = 7, 0.30, 1.2
    c.tension_stiffness = c.compression_stiffness = 22
    c.shear_stiffness, c.bending_stiffness, c.bending_model = 5, 6.0, "ANGULAR"
    c.tension_damping = c.compression_damping = c.shear_damping = 6
    c.bending_damping = 0.6
    c.vertex_group_mass, c.pin_stiffness = "held", 1.0
    h.use_collision, h.distance_min, h.collision_quality, h.use_self_collision, h.self_distance_min, h.self_friction = True, 0.004, 2, True, 0.006, 6
    s.gravity, s.frame_start, s.frame_end = (0, 0, -9.81), 1, frames
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        s.frame_set(f)
        if f % 20 == 0:
            print(f"coat {seed}, frame {f}", flush=True)
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    out = [BACK @ (ob.matrix_world @ v.co) for v in got.vertices]
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(wo)
    s.frame_set(1)
    lo, hi = (Vector(f(v[k] for v in out) for k in range(3)) for f in (min, max))
    print(f"coat {seed}: {len(out)} threads, came to rest between {tuple(round(v, 2) for v in lo)} and {tuple(round(v, 2) for v in hi)}", flush=True)
    return out


def eased(lies, faces, times):
    """Without the small crumples that are only the threads' own, and no smaller for it."""
    near = [set() for _ in lies]
    for f in faces:
        for a, b in zip(f, (*f[1:], f[0])):
            near[a].add(b)
            near[b].add(a)
    for k in range(times * 2):
        by = 0.55 if k % 2 == 0 else -0.50
        mid = [sum((lies[j] for j in n), Vector()) / len(n) if n else v for v, n in zip(lies, near)]
        lies = [v + (m - v) * by for v, m in zip(lies, mid)]
    return lies


def finer(spots, faces, how):
    """Every square of it cut in four. `how`: as round as it can be, or as flat as it was."""
    me = bpy.data.meshes.new("fine")
    me.from_pydata([tuple(v) for v in spots], [], faces)
    ob = bpy.data.objects.new("fine", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("fine", "SUBSURF")
    m.subdivision_type, m.levels, m.boundary_smooth = how, 1, "ALL"
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return [v.co.copy() for v in out.vertices], [tuple(f.vertices) for f in out.polygons]


def coat(name):
    k, long, arm, wide, mat, lining, seed = HOOKS[name]
    p = Raw(name)
    w = quarters.WALL
    me = rest(long, arm, wide, seed)
    peg = Vector((-1.72 + k * 0.276, 1.915 - 0.050, 0.016 + 0.045))
    lies = hung(me, peg, seed)
    faces = [tuple(f.vertices) for f in me.polygons]
    cut = [BACK @ v.co for v in me.vertices]
    lies, more = finer(eased(lies, faces, 7), faces, "CATMULL_CLARK")
    cut, faces = finer(cut, faces, "SIMPLE")
    assert more == faces, "the coat as it was cut and as it lies are not the same squares"
    normals = [Vector() for _ in lies]
    for f in faces:
        n = (lies[f[2]] - lies[f[0]]).cross(lies[f[3 % len(f)]] - lies[f[1]])
        for i in f:
            normals[i] += n
    normals = [n.normalized() if n.length else Vector((0, 0, 1)) for n in normals]
    if sum((cut[f[2]] - cut[f[0]]).cross(cut[f[3 % len(f)]] - cut[f[1]]).dot(sum((cut[i] for i in f), Vector()) / len(f) - Vector((0, -0.4, 0.085))) for f in faces) < 0:
        faces, normals = [f[::-1] for f in faces], [-n for n in normals]
    # Worn cloth is never quite even.
    lies = [v + n * 0.0016 * noise.noise(c * 21 + Vector((seed, 0, 0))) for v, n, c in zip(lies, normals, cut)]
    thick, bm = 0.0032, p.bm
    count = {}
    for f in faces:
        for a, b in zip(f, (*f[1:], f[0])):
            count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
    top = [bm.verts.new(w @ (v + n * thick / 2)) for v, n in zip(lies, normals)]
    under = [bm.verts.new(w @ (v - n * thick / 2)) for v, n in zip(lies, normals)]
    a_, b_ = p._slot(mat), p._slot(lining)
    for f in faces:
        for verts, slot in (([top[i] for i in f], a_), ([under[i] for i in f[::-1]], b_)):
            g = bm.faces.new(verts)
            g.smooth, g.material_index = True, slot
        for a, b in zip(f, (*f[1:], f[0])):
            if count[frozenset((a, b))] == 1:
                g = bm.faces.new((top[b], top[a], under[a], under[b]))
                g.smooth, g.material_index = True, a_
    # What is sewn on it goes where the cloth went: laid on the coat as it was cut, and carried along.
    tree = BVHTree.FromPolygons([tuple(v) for v in cut], faces)

    def goes(q, off):
        spot, _, i, _ = tree.find_nearest(Vector(q))
        f = faces[i]
        weigh = [1 / max(1e-5, (cut[j] - spot).length) ** 2 for j in f]
        t = sum(weigh)
        return w @ (sum((lies[j] * v for j, v in zip(f, weigh)), Vector()) / t + sum((normals[j] * v for j, v in zip(f, weigh)), Vector()).normalized() * off)

    def sewn(rows, off, paint, hem=0.004):
        """A piece of cloth on top of it, as rows of places on the coat as it was cut, its edge turned under."""
        n, m = len(rows), len(rows[0])
        on = [[bm.verts.new(goes(q, off if 0 < j < n - 1 and 0 < i < m - 1 else off * 0.86)) for i, q in enumerate(r)] for j, r in enumerate(rows)]
        slot = p._slot(paint)
        around = [(0, i) for i in range(m)] + [(j, m - 1) for j in range(1, n)] + [(n - 1, i) for i in range(m - 2, -1, -1)] + [(j, 0) for j in range(n - 2, 0, -1)]
        foot = {q: bm.verts.new(goes(rows[q[0]][q[1]], 0.0005)) for q in around}
        some = []
        for j in range(n - 1):
            for i in range(m - 1):
                some.append(bm.faces.new((on[j][i], on[j][i + 1], on[j + 1][i + 1], on[j + 1][i])))
        for a, b in zip(around, (*around[1:], around[0])):
            some.append(bm.faces.new((on[b[0]][b[1]], on[a[0]][a[1]], foot[a], foot[b])))
        mid, out = some[len(some) // 3], goes(rows[n // 2][m // 2], 0.05)
        mid.normal_update()
        turned = mid.normal.dot(out - mid.calc_center_median()) < 0
        for g in some:
            g.smooth, g.material_index = True, slot
            if turned:
                g.normal_flip()

    def grid(x0, x1, y0, y1, z, n=9, m=9):
        return [[Vector((x0 + (x1 - x0) * i / (m - 1), y0 + (y1 - y0) * j / (n - 1), z)) for i in range(m)] for j in range(n)]
    before = 0.30
    for s in (-1, 1):  # a pocket either side, and its flap
        x0, x1 = sorted((s * 0.065, s * 0.205))
        sewn(grid(x0, x1, -long * 0.60, -long * 0.60 - 0.175, before, 11, 9), 0.0062, mat)
        sewn(grid(x0 - 0.006, x1 + 0.006, -long * 0.60 + 0.010, -long * 0.60 - 0.048, before, 4, 9), 0.0105, mat)
    sewn(grid(0.018, 0.052, -0.02, -long + 0.03, before, 44, 3), 0.0058, mat)  # where it does up
    for j in range(5):
        c = goes((-0.022 if name != "Coat1" else 0.034, -0.10 - j * (long - 0.34) / 4, before), 0.006)
        n = (goes((-0.022, -0.10 - j * (long - 0.34) / 4, before), 0.05) - goes((-0.022, -0.10 - j * (long - 0.34) / 4, before), 0.0)).normalized()
        u = n.cross(Vector((0, 1, 0))).normalized()
        v = n.cross(u)
        ring = [c + (u * math.cos(a) + v * math.sin(a)) * 0.0105 for a in [math.tau * i / 12 for i in range(12)]]
        rows = [[q - n * 0.004 for q in ring], [q for q in ring], [c + (q - c) * 0.80 + n * 0.0016 for q in ring], [c + (q - c) * 0.50 + n * 0.0004 for q in ring], [c + (q - c) * 0.02 + n * 0.0004 for q in ring]]
        vs = [[bm.verts.new(q) for q in r] for r in rows]
        slot = p._slot("crew_bronze")
        for a, b in zip(vs, vs[1:]):
            for i in range(12):
                g = bm.faces.new((a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]))
                g.smooth, g.material_index = True, slot
                g.normal_update()
                if g.normal.dot(g.calc_center_median() - (c - n * 0.01)) < 0:
                    g.normal_flip()
    # The loop, and the hook through it.
    nape = [peg + Vector(v) for v in ((-0.030, 0.012, -0.006), (-0.020, 0.030, 0.000), (0.0, 0.046, 0.004), (0.020, 0.030, 0.000), (0.030, 0.012, -0.006))]
    p.pipe("strap", [w @ v for v in nape], 0.0028, 0.02, 6)
    bpy.data.meshes.remove(me)
    return p.done()


def eyes():
    z0 = quarters.bay(0)
    out = [(x, y, z0 + z) for x in (9.2, 11.0, 12.2, 12.9) for y in (0.35, 0.9, 1.5, 2.2) for z in (-3.0, -2.0, -1.2, -0.4, 0.4, 1.2, 2.0, 3.0)]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    start(soft=0.0)
    for name in HOOKS:
        coat(name)
    finish(out, STANDS, tuple(HOOKS), PAGES, eyes(), {}, keep=("crew_rust", "crew_wool", "co_wool", "crew_moss", "crew_felt"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
