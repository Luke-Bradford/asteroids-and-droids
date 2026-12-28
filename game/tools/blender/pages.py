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

SHARP = math.radians(35)


def _seams(me, cell=0.0):
    """Cut along every hard corner, and once down the length of every tube, so that all of it can lie flat; and every `cell` metres across the
    hall, for one cable as long as the page is wide would make everything beside it small."""
    bm = bmesh.new()
    bm.from_mesh(me)
    laid = bm.faces.layers.int.get("laid")
    for e in bm.edges:
        n = [f[laid] for f in e.link_faces] if laid else [0]
        far = cell and len({math.floor(f.calc_center_median().x / cell) for f in e.link_faces}) > 1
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


def lay_out(obs, size=4096, gap=6, cell=0.0):
    """Lay all of `obs` on one page of `size` dots across, `gap` dots between islands. `cell`: see _seams."""
    for ob in obs:
        _seams(ob.data, cell)
        ob.data.uv_layers.active = ob.data.uv_layers["page"]
        laid = ob.data.attributes.get("laid")
        loose = [not d.value for d in laid.data] if laid else [True] * len(ob.data.polygons)
        ob.data.polygons.foreach_set("select", loose)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.align_rotation(method="AUTO")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", shape_method="AABB", margin_method="ADD", margin=gap / 2 / size)
    bpy.ops.object.mode_set(mode="OBJECT")
    skin = flat = 0.0
    for ob in obs:
        uv = ob.data.uv_layers["page"].uv
        for f in ob.data.polygons:
            q = [uv[i].vector for i in f.loop_indices]
            flat += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1]))) / 2
            skin += f.area
    print(f"page of {', '.join(o.name for o in obs)}: {skin:.0f} m2, {flat * 100:.0f} % used, {size * math.sqrt(flat / skin):.0f} dots a metre", flush=True)
    return math.sqrt(skin / flat)  # how many metres the page is across
