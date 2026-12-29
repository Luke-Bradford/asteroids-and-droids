"""What ran out of the split pipe in the Kettle's long way and froze there.

blender --background --factory-startup --python tools/blender/burst.py -- <folder>        -> <folder>/burst.glb

Nothing weighs anything in there, so it did not drip: it was pushed out, clung to whatever was nearest and crept along that in fat lobes, one over the
other, each frozen before the next. BurstPipe is what holds on to the pipe and hangs from it. BurstRun is where that came down on the ice below, and
belongs to the block it lies on. Drawn in the game's own places: from the sill of the hatch, x into her, y up, z from the middle of the way.
"""
import math
import random
import sys

import bpy
from mathutils import Vector, noise

PIPE = (-0.30, 2.19)


def lobes(name, balls, fine):
    """Balls that flow into one another: (x, y, z, how big, how long along x, how flat)."""
    m = bpy.data.metaballs.new(name)
    m.resolution, m.threshold = fine, 0.75
    for x, y, z, r, long_, flat in balls:
        e = m.elements.new(type="ELLIPSOID")
        e.co, e.radius, e.stiffness = (x, -z, y), r * 1.42, 3.2
        e.size_x, e.size_y, e.size_z = long_, 1.0, flat
    ob = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    out = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(out)
    for f in me.polygons:
        f.use_smooth = True
    print(name, len(me.polygons), "faces", [round(v, 2) for c in zip(*(v.co for v in me.vertices)) for v in (min(c), max(c))], flush=True)
    return out


def main(folder):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    r, (pz, py) = random.Random(7), PIPE
    on = []
    # Lobe over lobe along the under side of it, thick by the split and thinning out both ways.
    for k in range(46):
        t = r.uniform(-1, 1)
        x = 14.26 + (0.62 if t > 0 else 0.26) * t
        a = math.radians(-80 + r.gauss(0, 30 if t > 0 else 16))
        fat = (1 - abs(t) ** 1.6) * 0.052 + 0.026
        d = 0.105 + fat * 0.25
        on.append((x, py + math.sin(a) * d, pz + math.cos(a) * d, fat * r.uniform(0.75, 1.25), r.uniform(1.2, 2.6), 1.0))
    # And what was pushed clear of it, down to the ice, wider the further it went.
    for k in range(60):
        t = r.random()
        wide = 0.05 + 0.17 * t * t
        on.append((14.24 + r.gauss(0, 0.4) * (0.10 + 0.12 * t), 2.06 - 0.27 * t, pz + 0.04 + r.uniform(-1, 1) * wide, r.uniform(0.034, 0.058), r.uniform(1.0, 1.6), r.uniform(1.2, 2.0)))
    lobes("BurstPipe", on, 0.012)
    # The pool of it, bead against bead, and what went on over the front: more of them, one over the other, that end unevenly.
    run = []
    for k in range(60):
        run.append((r.uniform(14.02, 14.52), 1.80 + r.uniform(-0.006, 0.010), pz + 0.04 + r.uniform(-1, 1) * r.uniform(0.2, 0.33), r.uniform(0.040, 0.066), 1.25, 0.6))
    for k in range(64):
        z = pz + 0.02 + r.uniform(-0.30, 0.30)
        most = 0.05 + (0.09 + 0.30 * max(0.0, 0.4 + noise.noise(Vector((z * 4.6, 5.2, 0.4))))) * (1 - abs((z - pz - 0.02) / 0.30) ** 3)
        down = most * r.random() ** 0.8
        run.append((14.03 - 0.060 * math.sin(min(1.0, down / 0.28) * math.pi / 2), 1.80 - down, z, r.uniform(0.030, 0.050), 0.62, r.uniform(1.1, 1.6)))
    lobes("BurstRun", run, 0.012)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/burst.glb", export_format="GLB", export_materials="NONE", export_yup=True)


main(sys.argv[sys.argv.index("--") + 1])
