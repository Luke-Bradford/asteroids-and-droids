"""Cloth that lies as cloth does: Blender lets it fall over whatever is there, and it is kept as it came to rest.

Nothing falls aboard the Parasol, but every blanket there was laid by somebody and has a hem that holds to steel; and what has lain a hundred
years at ninety degrees over nothing keeps the shape it was left in. So it is made to fall once, here, gently.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

import shapes

PUT = shapes.TO_BLENDER
BACK = PUT.inverted()


def solid(obs, name, voxel=0.012, faces=9000, fat=0.0):
    """One shut skin over many pieces that run into each other, for cloth to lie on; `fat` metres outside them, so that coarse cloth cuts no corners."""
    bm, deps = bmesh.new(), bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        me = ob.evaluated_get(deps).to_mesh()
        me.transform(ob.matrix_world)
        bm.from_mesh(me)
        ob.evaluated_get(deps).to_mesh_clear()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    out = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(out)
    m = out.modifiers.new("skin", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    out.modifiers.new("even", "SMOOTH").iterations = 3
    if fat:
        d = out.modifiers.new("fat", "DISPLACE")
        d.strength, d.mid_level = fat, 0.0
    if len(me.polygons):
        n = len(out.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2
        d = out.modifiers.new("thin", "DECIMATE")
        d.ratio = min(1.0, faces / max(n, 1))
    bpy.context.view_layer.objects.active = out
    for m in list(out.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return out


def filled(ob):
    """Without the hollows inside it, whose skins face inwards: cloth that got in there would stay."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen, gone = set(), []
    for first in bm.faces:
        if first in seen:
            continue
        isle, todo = [], [first]
        seen.add(first)
        while todo:
            f = todo.pop()
            isle.append(f)
            for e in f.edges:
                for o in e.link_faces:
                    if o not in seen:
                        seen.add(o)
                        todo.append(o)
        if sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in isle) < 0:
            gone += isle
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    print(f"{ob.name}: {len(gone)} faces of hollows filled in, {len(bm.faces)} left") if gone else None
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def tree(ob):
    me = ob.data
    return BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me.vertices], [f.vertices[:] for f in me.polygons])


def fall(name, spots, over, pins=None, moves=(), frames=120, weight=0.35, stiff=1.2, pull=9.81, thick=0.007, rub=12.0, own=True, firm=18):
    """Let a sheet of cloth fall. `spots`: rows of places it starts from, in the game's axes, and it must lie there unstretched; `over`: what it
    falls on; `pins`: {(row, column): how firmly it is held, 0 to 1}; `moves`: [(frame, {(row, column): where that point has been carried to by
    then})]. Gives back the rows as they came to rest, as an array."""
    n, m = len(spots), len(spots[0])
    me = bpy.data.meshes.new(name)
    me.from_pydata([PUT @ Vector(q) for r in spots for q in r], [], [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n - 1) for i in range(m - 1)])
    ob = bpy.data.objects.new(name, me)
    s = bpy.context.scene
    s.collection.objects.link(ob)
    if moves:
        ob.shape_key_add(name="Basis")
        stops = [1, *[f for f, _ in moves]]
        for k, (f, to) in enumerate(moves, 1):
            key = ob.shape_key_add(name=f"at{f}", from_mix=False)
            for (j, i), q in to.items():
                key.data[j * m + i].co = PUT @ Vector(q)
            for g, v in [(stops[k - 1], 0.0), (f, 1.0)] + ([(stops[k + 1], 0.0)] if k + 1 < len(stops) else []):
                key.value = v
                key.keyframe_insert("value", frame=g)
    for o in over:
        if "hit" not in o.modifiers:
            o.modifiers.new("hit", "COLLISION")
            c = o.collision
            c.thickness_outer, c.thickness_inner, c.cloth_friction, c.damping, c.use_culling = thick, 0.02, rub, 0.6, False
    if pins:
        g = ob.vertex_groups.new(name="held")
        for (j, i), w in pins.items():
            g.add([j * m + i], w, "REPLACE")
    mod = ob.modifiers.new("cloth", "CLOTH")
    c, h = mod.settings, mod.collision_settings
    c.quality, c.mass, c.air_damping = 10, weight, 2.0
    c.tension_stiffness = c.compression_stiffness = firm
    c.shear_stiffness, c.bending_stiffness, c.bending_model = firm / 3, stiff, "ANGULAR"
    c.tension_damping = c.compression_damping = c.shear_damping = 8
    c.bending_damping = 0.8
    if pins:
        c.vertex_group_mass, c.pin_stiffness = "held", 1.0
    h.use_collision, h.distance_min, h.collision_quality, h.use_self_collision, h.self_distance_min, h.self_friction = True, thick * 0.6, 4, own, 0.006, 8
    s.gravity, s.frame_start, s.frame_end = (0, 0, -pull), 1, frames
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        s.frame_set(f)
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    out = np.array([tuple(BACK @ (ob.matrix_world @ v.co)) for v in got.vertices]).reshape(n, m, 3)
    long = np.linalg.norm(np.diff(out, axis=1), axis=2).sum(1)
    was = sum((Vector(b) - Vector(a)).length for a, b in zip(spots[-1], spots[-1][1:]))
    bpy.data.objects.remove(ob)
    s.frame_set(1)
    print(f"{name}: {n} by {m} came to rest between {out.min((0, 1)).round(2)} and {out.max((0, 1)).round(2)}, its foot drawn out to {long[-1] / was:.2f}", flush=True)
    return out


def settle(rows, step, solids, pins, frames, stops=(), pull=6.0, stiff=0.12, slant=0.35, thick=0.004, apart=0.024, rub=0.03, sub=6, times=5):
    """The same for cloth that is put round something and pulled about, where Blender's own catches and tears: threads that do not stretch, moved a
    little at a time. `rows`: where it starts, each thread `step` from the next; `solids`: [(tree, frame -> where that stands)], shut skins;
    `pins`: frame -> {(row, column): place}, and what is no longer in there is let go; `stops`: at which frames to keep how it lies;
    `slant`: how hard it is to pull askew: the softer the weave, the straighter it hangs."""
    n, m = len(rows), len(rows[0])
    x = np.array([[tuple(PUT @ Vector(q)) for q in r] for r in rows])
    was, out = x.copy(), []
    grid = np.arange(n * m).reshape(n, m)
    lots = []

    def lot(a, b, long, much):
        lots.append((a.ravel(), b.ravel(), long, much))
    for k in (0, 1):
        lot(grid[:, k:-1:2], grid[:, k + 1::2], step, 1.0)
        lot(grid[k:-1:2], grid[k + 1::2], step, 1.0)
    for k in (0, 1):
        lot(grid[:-1, k:-1:2], grid[1:, k + 1::2], step * math.sqrt(2), slant)
        lot(grid[1:, k:-1:2], grid[:-1, k + 1::2], step * math.sqrt(2), slant)
    for k in (0, 2):
        across, down = [i for i in range(m - 2) if i % 4 in (k, k + 1)], [j for j in range(n - 2) if j % 4 in (k, k + 1)]
        lot(grid[:, across], grid[:, [i + 2 for i in across]], step * 2, stiff)
        lot(grid[down], grid[[j + 2 for j in down]], step * 2, stiff)
    where_ = np.stack(np.meshgrid(np.arange(n), np.arange(m), indexing="ij"), 2).reshape(-1, 2)
    x, was = x.reshape(-1, 3), was.reshape(-1, 3)
    dt = 1 / 25 / sub
    for f in range(1, frames + 1):
        held = pins(f)
        ids = np.array([grid[q] for q in held], int)
        spots = np.array([tuple(PUT @ Vector(q)) for q in held.values()])
        free = np.ones(n * m)
        free[ids] = 0
        begin = x[ids].copy()
        stood = [(t, w(f)) for t, w in solids]
        stood = [(t, w, w.inverted(), w.to_3x3(), w @ w0.inverted()) for (t, w), (_, w0) in zip(stood, [(t, w(f - 1)) for t, w in solids])]
        # which threads are near which others that they do not belong beside
        kd = KDTree(n * m)
        for i, q in enumerate(x):
            kd.insert(q, i)
        kd.balance()
        near = [(i, j) for i, q in enumerate(x) for _, j, _ in kd.find_range(q, apart * 1.6) if j > i and max(abs(where_[i] - where_[j])) > 1]
        near = np.array(near, int).reshape(-1, 2)
        close = [i for i in np.nonzero(free)[0] if any(t.find_nearest(back @ Vector(x[i]), 0.09)[0] is not None for t, _, back, _, _ in stood)]
        for s in range(sub):
            speed = np.clip((x - was) * 0.975, -0.012, 0.012)
            was = x.copy()
            x = x + speed * free[:, None]
            x[:, 2] -= pull * dt * dt * free
            x[ids] = begin + (spots - begin) * (s + 1) / sub
            touched = {}
            for turn_ in range(times):
                for a, b, long, much in lots:
                    d = x[b] - x[a]
                    far = np.linalg.norm(d, axis=1)
                    wa, wb = free[a], free[b]
                    push = (d * (much * (far - long) / np.maximum(far, 1e-9) / np.maximum(wa + wb, 1e-9))[:, None])
                    x[a] += push * wa[:, None]
                    x[b] -= push * wb[:, None]
                if len(near):
                    a, b = near[:, 0], near[:, 1]
                    d = x[b] - x[a]
                    far = np.linalg.norm(d, axis=1)
                    k = far < apart
                    push = d[k] * (0.4 * (apart - far[k]) / np.maximum(far[k], 1e-6))[:, None]
                    np.add.at(x, a[k], -push * free[a[k]][:, None])
                    np.add.at(x, b[k], push * free[b[k]][:, None])
                # Out of whatever it was drawn into, every time, or it is through before it is noticed.
                for i in close:
                    c = Vector(x[i])
                    for t, w, back, turn, gone in stood:
                        q = back @ c
                        spot, normal, _, far = t.find_nearest(q, 0.07)
                        if spot is None:
                            continue
                        high = (q - spot).dot(normal)
                        if high < thick and (far < thick or high < 0):
                            c += turn @ normal * (thick - high)
                            touched[i] = (turn @ normal, gone)
                    x[i] = c
            for i, (normal, gone) in touched.items():  # it drags on what it lies on, and goes with it
                before = Vector(was[i])
                slid = Vector(x[i]) - before.lerp(gone @ before, 1 / sub)
                x[i] -= np.array((slid - normal * slid.dot(normal)) * rub)
        if f in (stops or (frames,)):
            got = x.reshape(n, m, 3)
            out.append(np.stack([got[..., 0], got[..., 2], -got[..., 1]], 2))
            long = max(np.linalg.norm(np.diff(got, axis=k), axis=2).max() for k in (0, 1)) / step
            print(f"at {f} it lies between {out[-1].min((0, 1)).round(2)} and {out[-1].max((0, 1)).round(2)}, drawn out at worst to {long:.2f}", flush=True)
    return out


def smoothed(rows, times=2, much=0.5):
    """Wool this thick will not crease as sharp as the threads it was worked out by."""
    q = rows.copy()
    for _ in range(times):
        a = np.pad(q, ((1, 1), (1, 1), (0, 0)), "reflect", reflect_type="odd")
        q = q * (1 - much) + (a[2:, 1:-1] + a[:-2, 1:-1] + a[1:-1, 2:] + a[1:-1, :-2]) / 4 * much
    return q


def clear_of(rows, tree_, by, times=1):
    """Move whatever has sunk into what it lies on, or lies nearer to it than `by`, back out."""
    q = rows.copy()
    for _ in range(times):
        for j in range(q.shape[0]):
            for i in range(q.shape[1]):
                c = PUT @ Vector(q[j, i])
                spot, n, _, far = tree_.find_nearest(c, 0.08)
                if spot is None:
                    continue
                high = (c - spot).dot(n)
                if high < by and (far < by * 2.5 or high < 0):
                    q[j, i] = BACK @ (spot + n * by)
    return q


def out_of(rows, ways, tree_, by, reach):
    """Whatever has something solid still before it, on its way out (`ways`, one for each point), goes on to the far side of that and `by` beyond; what
    is beside it goes along. Not further than `reach`."""
    q, n, m = rows.copy(), *rows.shape[:2]
    for _ in range(5):
        push = np.zeros((n, m, 1))
        for j in range(n):
            for i in range(m):
                a, d, far = PUT @ Vector(q[j, i]), PUT.to_3x3() @ Vector(ways[j, i]), 0.0
                if d.length < 0.5:
                    continue
                a -= d * by
                while True:
                    spot, face, _, on = tree_.ray_cast(a + d * far, d, reach - far)
                    if spot is None:
                        break
                    far += on + 0.0005
                    if face.dot(d) > 0:
                        push[j, i] = far
                    if far >= reach:
                        break
        if not push.any():
            break
        q += ways * np.maximum(push, smoothed(push, 12))
    return q


def over(rows, flap, under, gap, much, reach=0.06, times=6):
    """What hangs over the rest of the same cloth lies outside all of it, by `gap`: the threads of `flap` over those of `under` (slices across it),
    as far as `much` says for each point. It goes through nowhere, and comes out of its fold in one clean line."""
    q, (n, m, _) = rows.copy(), rows.shape
    a, b = under.start, min(under.stop, m)
    for _ in range(times):
        spots = [Vector(c) for c in q[:, a:b].reshape(-1, 3)]
        w = b - a
        below = BVHTree.FromPolygons(spots, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n - 1) for i in range(w - 1)])
        push = np.zeros_like(q)
        for j in range(n):
            for i in range(flap.start, flap.stop):
                if much[j, i] <= 0:
                    continue
                spot, out, _, _ = below.find_nearest(Vector(q[j, i]), reach)
                if spot is not None:
                    off = Vector(q[j, i]) - spot
                    high = off.dot(out)
                    if high < gap and (off - out * high).length < 0.02:  # only over it, and not beyond its edge
                        push[j, i] = out * (gap - high)
        if not push.any():
            break
        q += np.maximum(np.abs(push), np.abs(smoothed(push, 6))) * np.sign(np.where(push != 0, push, smoothed(push, 6))) * much[..., None]
    return q


def flat_edge(rows, step, much, cuts=5):
    """The first `cuts` threads along its short edge lie on from those beside them, as far apart as they are woven: a bound edge does not crumple.
    `much` for each row."""
    q = rows.copy()
    way = smoothed(q[:, cuts:cuts + 1] - q[:, cuts + 5:cuts + 6], 0)[:, 0]
    for _ in range(12):
        way[1:-1] = way[1:-1] * 0.5 + (way[2:] + way[:-2]) * 0.25
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    for i in range(cuts):
        q[:, i] = q[:, i] * (1 - much) + (q[:, cuts] + way * step * (cuts - i)) * much
    return q


def tangled(rows, apart=3):
    """1 where the cloth goes through itself, and less the further from there."""
    n, m, _ = rows.shape
    t = BVHTree.FromPolygons([Vector(c) for c in rows.reshape(-1, 3)], [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n - 1) for i in range(m - 1)])
    at_, many = np.zeros((n, m, 1)), 0
    for a, b in t.overlap(t):
        (j, i), (l, k) = divmod(a, m - 1), divmod(b, m - 1)
        if a < b and max(abs(j - l), abs(i - k)) > apart:
            at_[j:j + 2, i:i + 2] = at_[l:l + 2, k:k + 2] = 1
            many += 1
    return np.clip(smoothed(at_, 6) * 3, 0, 1), many


def moved(p, k):
    """How far every point of a piece goes from where it is to where it is at the `k`th other time. A layer of its own: it lives through whatever
    is done to the piece until it is laid out, and `ways_of` makes shapes of it."""
    return p.bm.verts.layers.float_vector.get(f"to{k}") or p.bm.verts.layers.float_vector.new(f"to{k}")


def ways_of(ob, names):
    """The shapes a piece goes over into, for the game to mix, under these names."""
    me, turn = ob.data, PUT.to_3x3()
    ob.shape_key_add(name="Basis")
    for k, name in enumerate(names):
        key, far = ob.shape_key_add(name=name, from_mix=False), me.attributes[f"to{k}"].data
        for v, a in zip(me.vertices, far):
            key.data[v.index].co = v.co + turn @ a.vector
        key.value = 0.0
    for k in range(len(names)):
        me.attributes.remove(me.attributes[f"to{k}"])


def threads(n, step, hem, fine=0, also=()):
    """Which rows of `n` are kept: every `step`th, one more close to either edge where it has a hem, all of the first `fine`, and these `also`."""
    if step == 1:
        return [*range(n)]
    return sorted({0, *range(fine), *also, *range(1 if hem else 0, n - 1, step), *([n - 2] if hem else []), n - 1})


def patch(p, rows, step, wide, high, u, v, w, h, name, off, turn=0.0, cuts=(6, 5), fine=0, ways=(), also=(), sunk=None):
    """Something sewn on the cloth, out of the sheet of marks: `u`, `v` metres across and down it, `w` by `h`, bent as the cloth is there. `sunk`: how far off the cloth it is in the last of `ways`, if that is not seen there."""
    import fit
    n, m = rows.shape[:2]
    js, is_ = threads(n, step, True, fine, also), threads(m, step, True)
    lies = [(r[np.ix_(js, is_)], facing(r)[np.ix_(js, is_)]) for r in (rows, *ways)]

    def spot(a, b, way=0):
        low, face = lies[way]
        x, y = np.interp(a / wide * (m - 1), is_, range(len(is_))), np.interp(b / high * (n - 1), js, range(len(js)))
        i, j = min(int(x), len(is_) - 2), min(int(y), len(js) - 2)
        s, t = x - i, y - j
        mix = lambda g: (g[j, i] * (1 - s) + g[j, i + 1] * s) * (1 - t) + (g[j + 1, i] * (1 - s) + g[j + 1, i + 1] * s) * t
        return Vector(mix(low) + mix(face) * (off if sunk is None or way < len(ways) else sunk))
    u0, v0, u1, v1, _ = fit.MARKS[name]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at_ = [[(u + (x * c - y * s), v + (x * s + y * c)) for x in ((i / cuts[0] - 0.5) * w for i in range(cuts[0] + 1))] for y in ((j / cuts[1] - 0.5) * h for j in range(cuts[1] + 1))]
    vs = [[p.bm.verts.new(spot(*q)) for q in r] for r in at_]
    for k in range(len(ways)):
        to = moved(p, k)
        for r, qs in zip(vs, at_):
            for x, q in zip(r, qs):
                x[to] = spot(*q, k + 1) - spot(*q)
    for j in range(cuts[1]):
        for i in range(cuts[0]):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = p._slot("mark"), True
            f.normal_update()
            p.inward.append((f, f.calc_center_median() + f.normal))
            p.lay(f, [(q[0] * 0.3, q[1] * 0.3) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[p.marked].uv = (u0 + (u1 - u0) * a / cuts[0], v1 + (v0 - v1) * b / cuts[1])


def stitched(p, rows, name, cells, off, ways=(), rim_=1, bare=None, sunk=None):
    """The yarn that holds the binding on, round the three edges that have one: a strip out of the sheet of marks, `cells` squares of the cloth long,
    over and over, and `rim_` wide. Its upper edge is the one towards the middle of the cloth. `bare`: the first
    row has it too, but for what is between these two shares of its length. `sunk`: see `patch`."""
    import fit
    n, m = rows.shape[:2]
    lies = [r + facing(r) * (off if sunk is None or k < len(ways) else sunk) for k, r in enumerate((rows, *ways))]
    u0, v0, u1, v1, _ = fit.MARKS[name]
    slot, seen = p._slot("mark"), {}

    def corner(j, i):
        if (j, i) not in seen:
            seen[j, i] = v = p.bm.verts.new(lies[0][j, i])
            for k in range(len(ways)):
                v[moved(p, k)] = lies[k + 1][j, i] - lies[0][j, i]
        return seen[j, i]
    edges = [(h, [((n - 1 - h - 1, i), (n - 1 - h - 1, i + 1), (n - 1 - h, i + 1), (n - 1 - h, i)) for i in range(rim_, m - 1 - rim_)]) for h in range(rim_)]
    edges += [(h, [((j, a), (j + 1, a), (j + 1, b), (j, b)) for j in range(0, n - 1)]) for h in range(rim_) for a, b in ((h + 1, h), (m - 2 - h, m - 1 - h))]
    if bare:
        edges += [(h, [((h + 1, i), (h + 1, i + 1), (h, i + 1), (h, i)) for i in some]) for h in range(rim_) for some in (range(rim_, int(bare[0] * (m - 1))), range(int(bare[1] * (m - 1)) + 1, m - 1 - rim_))]
    for h, line in edges:
        for k, q in enumerate(line):
            a, b = u0 + (u1 - u0) * (k % cells) / cells, u0 + (u1 - u0) * (k % cells + 1) / cells
            top, low = v0 + (v1 - v0) * (h + 1) / rim_, v0 + (v1 - v0) * h / rim_
            flat = [(a, top), (b, top), (b, low), (a, low)]
            (j0, i0), (j1, i1) = min(q), max(q)
            first = (j0, i0), (j1, i1)
            second = (j0, i1), (j1, i0)
            far = lambda e: np.linalg.norm(rows[e[0]] - rows[e[1]])
            across = second if far(first) < far(second) else first  # cut as the sheet under it is
            s = q.index(across[0])
            for t in ((s, (s + 1) % 4, (s + 2) % 4), (s, (s + 2) % 4, (s + 3) % 4)):
                f = p.bm.faces.new([corner(*q[x]) for x in t])
                f.material_index, f.smooth = slot, True
                f.normal_update()
                (j, i) = q[0]
                p.inward.append((f, f.calc_center_median() + Vector(facing(rows)[j, i])))
                p.lay(f, [(q[x][1] * 0.02, q[x][0] * 0.02) for x in t])
                for l, x in zip(f.loops, t):
                    l[p.marked].uv = flat[x]


def on_drawn(rows, js, is_, v, u):
    """Where the cloth is as it is drawn, with only these of its threads: at each of the rows `v` and columns `u`, told in threads and parts of one."""
    g = rows[np.ix_(js, is_)]
    y, x = np.interp(v, js, range(len(js))), np.interp(u, is_, range(len(is_)))
    j, i = np.minimum(y.astype(int), len(js) - 2), np.minimum(x.astype(int), len(is_) - 2)
    t, s = (y - j)[:, None, None], (x - i)[None, :, None]
    at_ = lambda a, b: g[np.ix_(j + a, i + b)]
    return (at_(0, 0) * (1 - s) + at_(0, 1) * s) * (1 - t) + (at_(1, 0) * (1 - s) + at_(1, 1) * s) * t


def nearest(rows, spot, wide, high):
    """Where on the cloth, across and down it in metres, it lies nearest to `spot`."""
    j, i = np.unravel_index(np.argmin(np.linalg.norm(rows - np.array(spot), axis=2)), rows.shape[:2])
    return i / (rows.shape[1] - 1) * wide, j / (rows.shape[0] - 1) * high


def finer(rows, by):
    """The same cloth with `by` cuts where there was one, curving through the points it had."""
    def along(a):
        n = len(a)
        q = np.concatenate([a[:1] * 2 - a[1:2], a, a[-1:] * 2 - a[-2:-1]])
        out = []
        for k in range(n - 1):
            p0, p1, p2, p3 = q[k:k + 4]
            for j in range(by):
                t = j / by
                out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        return np.array(out + [a[-1]])
    return np.swapaxes(along(np.swapaxes(along(rows), 0, 1)), 0, 1)


def facing(rows):
    """Which way each point of it faces."""
    du, dv = np.gradient(rows, axis=1), np.gradient(rows, axis=0)
    n = np.cross(du, dv)
    return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)


def creased(rows, wide, high, seed, much=0.0016):
    """Small wrinkles, finer than what fell: along the cloth's own threads, and more of them where it is bent."""
    n, m = rows.shape[:2]
    face, push = facing(rows), Vector((seed * 3.7, seed * 1.3, 0.5))
    out = rows.copy()
    for j in range(n):
        for i in range(m):
            u, v = i / (m - 1) * wide, j / (n - 1) * high
            a = noise.noise(Vector((u * 9 + v * 3, v * 7 - u * 2, 0)) + push)
            b = 1 - abs(noise.noise(Vector((u * 16 + v * 7, v * 11, 4)) + push)) * 3
            c = noise.noise(Vector((u * 45, v * 45, 9)) + push)
            out[j, i] += face[j, i] * much * (a * 1.6 + max(0.0, b) * 1.0 + c * 0.35)
    return out


def rounded(x):
    """A fold as thick wool lays it: round on top and wide, and narrow at its foot. From -1 to 1, as a sine is."""
    return 1 - 2 * ((1 - np.sin(x)) / 2) ** 1.8


def gathered(rows, wide, high, spots, much=0.0055, reach=0.17, folds=(11, 23)):
    """Folds that run out from where it is held in a fist, or caught; `spots`: across and down it, in metres; `folds`: how many great and small ones
    there are all the way round."""
    n, m = rows.shape[:2]
    v, u = np.mgrid[0:n, 0:m].astype(float)
    u, v, up = u / (m - 1) * wide, v / (n - 1) * high, np.zeros((n, m))
    for k, (a, b) in enumerate(spots):
        far, turn = np.hypot(u - a, v - b), np.arctan2(v - b, u - a)
        bent = turn + 0.10 * np.sin(far * 21 + k)
        up += np.exp(-far / reach) * np.clip(far / 0.05, 0, 1) * (rounded(bent * folds[0] + k * 2) + 0.5 * np.sin(bent * folds[1] + k * 5) * np.exp(-far / 0.09))
    return rows + facing(rows) * (up * much)[..., None]


def sheet(p, rows, wide, high, cloth, step=1, turned=False, off=0.0, stripes=(), hem=None, keep=None, fine=0, folded=False, ways=(), rim_=1, also=()):
    """Lay the finished cloth into a piece, every `step`th thread of it. `turned`: its other side. `stripes`: (from, to, what), measured down it in
    metres. `hem`: what the outermost `rim_` rows are bound with. `keep`: told where a square of it is and which way that faces, says whether it is wanted.
    `folded`: its first row is where it was folded over, and has no hem; or from where to where across it, in metres, that has none. `ways`: the same cloth as it lies at other times; see `moved`.
    Gives back its corners."""
    face = facing(rows)
    n, m = rows.shape[:2]
    bare = lambda i: folded is True or bool(folded) and folded[0] <= i / (m - 1) * wide <= folded[1]
    js, is_ = threads(n, step, hem, fine, also), threads(m, step, hem)
    vs = [[p.bm.verts.new(Vector(rows[j, i] + face[j, i] * off)) for i in is_] for j in js]
    for k, other in enumerate(ways):
        to, far = moved(p, k), other + facing(other) * off - rows - face * off
        for r, j in zip(vs, js):
            for v, i in zip(r, is_):
                v[to] = far[j, i]
    for a, (j0, j1) in enumerate(zip(js, js[1:])):
        mat = cloth
        v = (j0 + j1) / 2 / (n - 1) * high
        for lo, hi, what in stripes:
            if lo <= v < hi:
                mat = what
        for b, (i0, i1) in enumerate(zip(is_, is_[1:])):
            if keep and not keep(rows[(j0 + j1) // 2, (i0 + i1) // 2], face[(j0 + j1) // 2, (i0 + i1) // 2] * (-1 if turned else 1)):
                continue
            rim = hem and (a > len(js) - 2 - rim_ or a < rim_ and not bare((i0 + i1) / 2) or b < rim_ or b > len(is_) - 2 - rim_)
            q = [(vs[a][b], i0, j0), (vs[a][b + 1], i1, j0), (vs[a + 1][b + 1], i1, j1), (vs[a + 1][b], i0, j1)]
            # Cut along the longer way: a fold runs along that one, and the shorter goes over it. And the same on both sides, or one comes through the other.
            long = np.linalg.norm(rows[j0, i0] - rows[j1, i1]) < np.linalg.norm(rows[j0, i1] - rows[j1, i0])
            for t in ((q[0], q[1], q[3]), (q[1], q[2], q[3])) if long else ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                t = t[::-1] if turned else t
                f = p.bm.faces.new([x[0] for x in t])
                f.material_index, f.smooth = p._slot(hem if rim else mat), True
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + f.normal))
                p.lay(f, [((-1 if turned else 1) * x[1] / (m - 1) * wide, x[2] / (n - 1) * high) for x in t])
    return vs, js, is_


def bound(p, top, under, mat, fold=None, bare=(0.0, 1.0)):
    """The edge of a blanket: from the rim of its one side to the rim of the other. `fold`: what its first row is of, where that is a fold and no hem,
    which is between these two shares of its length."""
    ring = lambda v: v[0] + [r[-1] for r in v[1:]] + v[-1][-2::-1] + [r[0] for r in v[-2:0:-1]]
    a, b = ring(top), ring(under)
    if len(a) != len(b):
        return
    slot, first = p._slot(mat), p._slot(fold or mat)
    for k in range(len(a)):
        n = (k + 1) % len(a)
        f = p.bm.faces.new((a[n], a[k], b[k], b[n]))
        f.material_index, f.smooth = first if k < len(top[0]) - 1 and bare[0] <= (k + 0.5) / (len(top[0]) - 1) <= bare[1] else slot, True
        f.normal_update()
        p.inward.append((f, f.calc_center_median() + f.normal))
