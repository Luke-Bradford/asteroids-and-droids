"""How much iron has settled where in the Pour: every heat some of it boiled off, and went in straight lines, as light does, until something was in its way.
So it is worked out as light is, from a disc that lies where the melt lay open, with nothing thrown on from where it struck.

blender --background --factory-startup --python tools/blender/bloom.py -- <work.blend> <page> <folder> [samples]      <page>_bloom.png: the root of it
Pieces called ...CopyHigh stood there while the pot was hot and are gone: they leave their shadows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

from bake import blank, gpu, lift_marks, spread_out, write  # noqa: E402

OPEN, MELT, RIM = 0.92, (2.35, 0.0, 0.82), (1.14, 1.24)  # how wide the melt was and where, in Blender's axes; how wide the pot's rim is and how high
MOST = 0.00022  # what comes to 1: a little over what the walls got at the worst place


def main(work, page, folder, samples):
    bpy.ops.wm.open_mainfile(filepath=work)
    gpu()
    s = bpy.context.scene
    every = lift_marks([o for o in bpy.data.objects if o.type == "MESH" and "Copy" not in o.name])
    obs = [o for o in bpy.data.objects if o.get("page") == page and "Copy" not in o.name]
    marks = [o for o in every if o.name.removesuffix("Marks") in [x.name for x in obs] and o.data.polygons]
    obs = [o for o in obs if o.data.polygons]
    size = 1024 if page in ("ground", "aloft") else obs[0]["dots"] // 2  # next to nothing of it falls on the floor
    img = bpy.data.images.new("bloom", size, size, alpha=True, float_buffer=True, is_data=True)
    img.pixels.foreach_set(np.zeros(size * size * 4, "f4"))
    for m in bpy.data.materials:
        n, link, out = blank(m)
        dull = n.new("ShaderNodeBsdfDiffuse")
        dull.inputs["Color"].default_value = (1, 1, 1, 1)
        link.new(dull.outputs[0], out.inputs["Surface"])
        n.active = n.new("ShaderNodeTexImage")
        n.active.image = img
    for o in bpy.data.objects:  # the pot as it stands now has slag in it, higher than the melt ever stood: a ring says where its rim was
        if o.name.startswith("PourPot") or o.name.endswith("Marks"):
            o.hide_render = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=RIM[0], depth=1.2, end_fill_type="NOTHING", location=(MELT[0], MELT[1], RIM[1] - 0.6))
    l = bpy.data.lights.new("melt", "AREA")
    l.shape, l.size, l.energy = "DISK", OPEN * 2, 1.0
    o = bpy.data.objects.new("melt", l)
    s.collection.objects.link(o)
    o.location, o.rotation_euler = MELT, (3.14159265, 0, 0)
    s.cycles.samples = samples
    b = s.render.bake
    b.margin, b.use_clear, b.use_pass_direct, b.use_pass_indirect, b.use_pass_color = 0, False, True, False, False
    for which in (obs, marks):  # first with nothing painted on anything, then the paint
        for o in every:
            o.hide_render = which is obs
        if not which:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in which:
            ob.select_set(True)
            ob.data.uv_layers.active = ob.data.uv_layers["page"]
            ob.data.uv_layers["page"].active_render = True
        bpy.context.view_layer.objects.active = which[0]
        bpy.ops.object.bake(type="DIFFUSE")
    px = np.empty(size * size * 4, "f4")
    img.pixels.foreach_get(px)
    px = px.reshape(size, size, 4)
    on = px[px[..., 3] > 0.5][:, 0]
    print(f"{page} bloom: page of {size}, 50 90 97 99.5 % at {np.percentile(on, (50, 90, 97, 99.5))}", flush=True)
    px = spread_out(px, 8)
    px[..., :3] = np.sqrt(np.clip(px[..., :3] / MOST / 1.5, 0, 1))  # the shader squares it, and counts to 1.5
    plain = bpy.data.images.new("plain", size, size, alpha=False, is_data=True)
    plain.pixels.foreach_set(px.ravel())
    write(plain, Path(folder) / f"{page}_bloom.png", "PNG", size)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 48)
