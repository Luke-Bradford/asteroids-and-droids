"""Lay every face of a set of pieces out flat on a page of its own, so that bake.py can write on it what the light and a hundred years did there.

A page is square and holds as many pieces as are given it. No two faces share a place, every one lies at the same scale, and between any two
islands there is a gap, so that what is written on one does not leak on to the next when the page is seen from far off and small.
Tried and measured before it was written: seams at every hard corner and one cut along every tube, unrolled by angle, beats what Blender
offers by itself (no stretch at all, and a quarter fewer seams).
"""
import math
from collections import defaultdict, deque

import bmesh
import bpy
import numpy as np

SHARP = math.radians(35)
PULLED = 1.15  # longer one way than the other by more than this, and a texture shows it
LEAN = math.cos(math.radians(50))


def _seams(me, cell=0.0, ways="x"):
    """Cut along every hard corner, and once down the length of every tube, so that all of it can lie flat; and every `cell` metres across the
    hall, or whichever `ways` there are, for one cable as long as the page is wide would make everything beside it small. `cell` can also say for
    itself which lot the middle of a face is in: a hoop lies flat as a hoop, with nothing in the middle of it, and is better cut by its angle."""
    lot = cell if callable(cell) else lambda c: tuple(math.floor(getattr(c, w) / cell) for w in ways)
    bm = bmesh.new()
    bm.from_mesh(me)
    laid = bm.faces.layers.int.get("laid")
    for e in bm.edges:
        n = [f[laid] for f in e.link_faces] if laid else [0]
        far = cell and len({lot(f.calc_center_median()) for f in e.link_faces}) > 1
        e.seam = far or len(e.link_faces) != 2 or (n[0] != n[-1] if any(n) else e.calc_face_angle(0) > SHARP)
    seen = set()
    for first in bm.faces:
        if first.index in seen or (laid and first[laid]):
            continue
        isle, todo = [], deque([first])
        seen.add(first.index)
        while todo:
            f = todo.popleft()
            isle.append(f)
            for e in f.edges:
                if not e.seam:
                    for o in e.link_faces:
                        if o.index not in seen:
                            seen.add(o.index)
                            todo.append(o)
        edges, verts = {e for f in isle for e in f.edges}, {v for f in isle for v in f.verts}
        if len(verts) - len(edges) + len(isle) >= 1:
            continue  # it lies flat as it is
        rim, across = defaultdict(list), defaultdict(list)
        for e in edges:
            for v in e.verts:
                (rim if e.seam else across)[v].append(e)
        ring, rings = {}, 0
        for v in rim:
            if v in ring:
                continue
            ring[v], todo = rings, deque([v])
            while todo:
                q = todo.popleft()
                for e in rim[q]:
                    o = e.other_vert(q)
                    if o not in ring:
                        ring[o] = rings
                        todo.append(o)
            rings += 1
        joined = {0}
        while len(joined) < rings:  # the shortest way over from what is cut already to an edge that is not
            came = {v: None for v in ring if ring[v] in joined}
            todo, hit = deque(came), None
            while todo and hit is None:
                q = todo.popleft()
                for e in across[q]:
                    o = e.other_vert(q)
                    if o in came:
                        continue
                    came[o] = e
                    if o in ring:
                        hit = o
                        break
                    todo.append(o)
            if hit is None:
                break
            joined.add(ring[hit])
            while came[hit] is not None:
                e = came[hit]
                e.seam = True
                hit = e.other_vert(hit)
    bm.to_mesh(me)
    bm.free()


def _pulled(me):
    """For each face, how much further its texture is drawn out one way than the other; and how much skin that is, in m2, past PULLED."""
    me.calc_loop_triangles()
    tris = me.loop_triangles
    n = len(tris)
    v, u = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops) * 2, np.float32)
    tv, tl, face = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(n, np.int32)
    me.vertices.foreach_get("co", v)
    me.uv_layers["page"].uv.foreach_get("vector", u)
    tris.foreach_get("vertices", tv)
    tris.foreach_get("loops", tl)
    tris.foreach_get("polygon_index", face)
    a, b, c = (v.reshape(-1, 3).astype(np.float64)[tv.reshape(-1, 3)[:, k]] for k in range(3))
    p, q, r = (u.reshape(-1, 2).astype(np.float64)[tl.reshape(-1, 3)[:, k]] for k in range(3))
    long = np.linalg.norm(b - a, axis=1) + 1e-12
    x, n3 = (b - a) / long[:, None], np.cross(b - a, c - a)
    twice = np.linalg.norm(n3, axis=1) + 1e-15
    y = np.cross(n3 / twice[:, None], x)
    along, high = ((c - a) * x).sum(1), ((c - a) * y).sum(1) + 1e-15
    j0 = (q - p) / long[:, None]
    j1 = ((r - p) - j0 * along[:, None]) / high[:, None]
    both, det = (j0 ** 2).sum(1) + (j1 ** 2).sum(1), np.abs(j0[:, 0] * j1[:, 1] - j0[:, 1] * j1[:, 0])
    gap = np.sqrt(np.maximum(0, both ** 2 - 4 * det ** 2))
    ratio = np.sqrt((both + gap) / np.maximum(both - gap, 1e-12))
    ratio[twice < 2e-8] = 1.0  # a sliver nobody can see
    out = np.ones(len(me.polygons))
    np.maximum.at(out, face, ratio)
    return out, float((twice[ratio > PULLED] / 2).sum())


def _again(obs, loose):
    """Unroll once more, another way, every island that came out pulled."""
    for ob in obs:
        ob.data.polygons.foreach_set("select", (_pulled(ob.data)[0] > PULLED) & loose[ob.name])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_linked(delimit={"SEAM"})
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="CONFORMAL", margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")


def _isle(first, seen):
    """All that hangs together with `first` without crossing a seam."""
    isle, todo = [], [first]
    seen.add(first.index)
    while todo:
        f = todo.pop()
        isle.append(f)
        for e in f.edges:
            if not e.seam:
                for o in e.link_faces:
                    if o.index not in seen:
                        seen.add(o.index)
                        todo.append(o)
    return isle


def _cast(me, loose):
    """Any island still pulled is parted into what looks roughly one way: from its biggest face outward, each face that is within LEAN of it.
    So the rolled edge of a plate goes with the plate. Cut along every fold instead and the roll is strips narrower than a dot of the page,
    which come out as black bars. Each part will be laid down as its biggest face lies; see _flat."""
    bad = (_pulled(me)[0] > PULLED) & loose
    kept = me.attributes.get("cast") or me.attributes.new("cast", "BOOLEAN", "FACE")
    if not bad.any():
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    cast, seen = bm.faces.layers.bool[kept.name], set()
    for i in np.flatnonzero(bad):
        if int(i) in seen:
            continue
        isle = _isle(bm.faces[int(i)], seen)
        part, inside = {}, set(isle)
        for big in sorted(isle, key=lambda f: -f.calc_area()):
            if big in part:
                continue
            part[big], todo = big, [big]
            while todo:
                for e in todo.pop().edges:
                    if not e.seam:
                        for o in e.link_faces:
                            if o in inside and o not in part and o.normal.dot(big.normal) > LEAN:
                                part[o] = big
                                todo.append(o)
        for f in isle:
            f[cast] = True
            for e in f.edges:
                if len({part.get(o) for o in e.link_faces}) > 1:
                    e.seam = True
    bm.to_mesh(me)
    bm.free()


def _flat(me):
    """What is flat needs no unrolling: it is laid down as it is, the longest edge of its outline level. The solver shears what is long and
    thin (nine metres of bar five centimetres high came out with its texture running aslant), and most of a ship is flat."""
    bm = bmesh.new()
    bm.from_mesh(me)
    page, laid, cast = bm.loops.layers.uv["page"], bm.faces.layers.int.get("laid"), bm.faces.layers.bool.get("cast")
    seen = set()
    for first in bm.faces:
        if first.index in seen or (laid and first[laid]):
            continue
        isle = _isle(first, seen)
        n = max(isle, key=lambda f: f.calc_area()).normal
        if not (cast and first[cast]) and any(f.normal.dot(n) < 0.9995 for f in isle):
            continue
        e = max((e for f in isle for e in f.edges if e.seam), key=lambda e: e.calc_length(), default=None)
        if e is None or e.calc_length() < 1e-5:
            continue
        x = e.verts[1].co - e.verts[0].co
        x = (x - n * x.dot(n)).normalized()
        y, o = n.cross(x), e.verts[0].co.copy()
        for f in isle:
            for c in f.loops:
                c[page].uv = ((c.vert.co - o).dot(x), (c.vert.co - o).dot(y))
    bm.to_mesh(me)
    bm.free()


def _used(obs, but=()):
    """How much skin there is, in m2, and how much of the page it covers. `but`: skins that do not count."""
    skin = flat = 0.0
    for ob in obs:
        uv, names = ob.data.uv_layers["page"].uv, [m.name for m in ob.data.materials]
        for f in ob.data.polygons:
            if names[f.material_index] in but:
                continue
            q = [uv[i].vector for i in f.loop_indices]
            flat += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1]))) / 2
            skin += f.area
    return skin, flat


def _corners(obs, put=None):
    """Where every corner lies on the page; or lay them all where `put` says."""
    out = []
    for k, ob in enumerate(obs):
        uv = ob.data.uv_layers["page"].uv
        if put:
            uv.foreach_set("vector", put[k])
        else:
            out.append(np.empty(len(ob.data.loops) * 2, np.float32))
            uv.foreach_get("vector", out[-1])
    return out


def lay_out(obs, size=4096, gap=2, cell=0.0, ways="x", small=()):
    """Lay all of `obs` on one page of `size` dots across, `gap` dots between islands. `cell`, `ways`: see _seams. `small`: skins on which nothing
    can be read, such as what is black; they lie there at an eighth of the scale."""
    free = {}
    for ob in obs:
        _seams(ob.data, cell, ways)
        ob.data.uv_layers.active = ob.data.uv_layers["page"]
        laid = ob.data.attributes.get("laid")
        loose = [not d.value for d in laid.data] if laid else [True] * len(ob.data.polygons)
        ob.data.polygons.foreach_set("select", loose)
        free[ob.name] = np.array(loose, bool)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    was = [sum(_pulled(ob.data)[1] for ob in obs)]
    _again(obs, free)
    for ob in obs:
        _flat(ob.data)
    was.append(sum(_pulled(ob.data)[1] for ob in obs))
    for ob in obs:
        _cast(ob.data, free[ob.name])
        _flat(ob.data)
    was.append(sum(_pulled(ob.data)[1] for ob in obs))
    print("pulled out of shape, m2: " + ", then ".join(f"{w:.1f}" for w in was), flush=True)
    for ob in obs:
        ob.data.polygons.foreach_set("select", free[ob.name])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.align_rotation(method="AUTO")
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs:  # that turns what is flat by the mean of its edges, and round a hole that is anything
        _flat(ob.data)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs if small else ():
        uv, names = ob.data.uv_layers["page"].uv, [m.name for m in ob.data.materials]
        for f in ob.data.polygons:
            if names[f.material_index] in small:
                for i in f.loop_indices:
                    uv[i].vector = uv[i].vector / 8
    start, best = _corners(obs), None
    for shape in ("AABB", "CONCAVE"):  # by the box round each, or by its outline: now one is the fuller, now the other
        _corners(obs, start)
        bpy.ops.object.mode_set(mode="EDIT")
        # FRACTION and no other: ADD counts the gap before everything is shrunk to fit, so what is left of it is anybody's guess.
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", shape_method=shape, margin_method="FRACTION", margin=gap / 2 / size)
        bpy.ops.object.mode_set(mode="OBJECT")
        flat = _used(obs)[1]
        if best is None or flat > best[0]:
            best = flat, _corners(obs), shape
    _corners(obs, best[1])
    skin, flat = _used(obs, small)
    print(f"page of {', '.join(o.name for o in obs)}: {skin:.0f} m2, {flat * 100:.0f} % used, {size * math.sqrt(flat / skin):.0f} dots a metre, {best[2].lower()}", flush=True)
    return math.sqrt(skin / flat)  # how many metres the page is across
