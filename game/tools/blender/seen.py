"""Throw away what nobody can ever see: the backs of cupboards, hull behind a blanket, the inside of a box."""
import math

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def round_about(ob, many=64):
    """Places to look at one thing from, on every side of it."""
    low, high = (Vector(f(v.co[k] for v in ob.data.vertices) for k in range(3)) for f in (min, max))
    mid, far, out = (low + high) / 2, max(high - low), []
    for k in range(many):
        a, z = k * 2.399963, 1 - (2 * k + 1) / many
        flat = math.sqrt(1 - z * z)
        out.append(mid + Vector((math.cos(a) * flat, math.sin(a) * flat, z)) * (far * 0.6 + 1.0))
    return [ob.matrix_world @ v for v in out]


LEAN = 1.0  # how far a head may be from the nearest of the places it is said to be


def only_seen(obs, eyes, keep=("strip", "sole", "tread"), also=(), spare=1, near=0.0, backs=True, big=0.02):
    """Drop from `obs` every face that none of `eyes` (places a head can be, in Blender's axes) has a clear line to. `also`: other objects that stand
    in the way; those that are a piece of `obs` set down a second time count as places it is seen in, too. `spare`: how many faces round a seen one stay, so that no rim is nibbled; of
    plate and cloth, which are cut fine, three times as many. `backs`: whether a rim may be made of faces that turn away
    from every eye; without them a long lined hall is a third smaller. `big`: a face of so many square metres is looked
    for near its corners too, and not only at its middle. `near`: in a very long place, how far off an eye still counts. What is left has no hole anybody can find; but it is one face thick, so its shadow has to be
    cast from both sides."""
    verts, tris = [], []
    for ob in [*obs, *also]:
        base, m = len(verts), ob.matrix_world
        verts += [m @ v.co for v in ob.data.vertices]
        clear = [x.name == "mark" or x.name.endswith("glass") for x in ob.data.materials]  # one sees past paint and through a pane, to what is behind
        tris += [[base + i for i in f.vertices] for f in ob.data.polygons if not clear[f.material_index]]
    tree = BVHTree.FromPolygons(verts, tris)
    eyes = [Vector(e) for e in eyes]
    for ob in obs:
        me = ob.data
        names, seen, lucky = [x.name for x in me.materials], set(), 0
        places = [(o.matrix_world, o.matrix_world.to_3x3()) for o in [ob, *(o for o in also if o.data == me)]]
        for f in me.polygons:
            if names[f.material_index] in keep:
                seen.add(f.index)
                continue
            # From its middle, and for a big one from near its corners too.
            spots = [f.center] if f.area < big else [f.center, *(f.center.lerp(me.vertices[i].co, 0.85) for i in f.vertices)]
            for c, m, turned in [(c, *place) for place in places for c in spots]:
                c, n = m @ c, (turned @ f.normal).normalized()
                first = lucky
                for k in range(-1, len(eyes)):  # the eye that saw the last one very likely sees this one
                    e = eyes[first if k < 0 else k]
                    way = e - c
                    if way.dot(n) <= 0:
                        continue
                    long = way.length
                    if near and long > near:
                        continue
                    if tree.ray_cast(c + n * 0.0006 + way * (0.0006 / long), way / long, long)[0] is None:
                        seen.add(f.index)
                        lucky = first if k < 0 else k
                        break
                if f.index in seen:
                    break
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        held = {bm.faces[i] for i in seen}
        told = {}

        def shows(f):  # a face with its back to every eye, and to wherever one can lean or step from there, is of no use to a rim
            if backs:
                return True
            if f not in told:
                told[f] = any((e - m @ v.co).dot((turned @ f.normal).normalized()) > -LEAN for m, turned in places for v in f.verts for e in eyes)
            return told[f]
        for _ in range(spare):
            held |= {o for f in held for v in f.verts for o in v.link_faces if o.material_index == f.material_index and shows(o)}
        laid = bm.faces.layers.int.get("laid")
        for _ in range(spare * 2 if laid else 0):
            held |= {o for f in held if f[laid] for v in f.verts for o in v.link_faces if o[laid] and shows(o)}
        drop = [f for f in bm.faces if f not in held]
        print(f"{ob.name}: {len(bm.faces)} faces, {len(drop)} never seen", flush=True)
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        bm.to_mesh(me)
        bm.free()
