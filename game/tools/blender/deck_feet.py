"""How low the lowest thing over each spot of the mill hall's deck hangs: the hall seen from under its own floor. For tools/deck_plan.py.

blender --background --factory-startup --python tools/blender/deck_feet.py -- <mill.json> <out.npy>

`mill.json` is what dev/tell.gd wrote. A dot is 2 cm across the hall and 2.34 along it; what hangs over nothing is 99. The deck itself, what is
spilt on it, and what lies about loose are left out.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import place  # noqa: E402

WIDE, LONG, ACROSS, DOWN = 40.96, 96.0, 2048, 4096
OWN = ("Deck", "Plate", "Spill", "Mound", "Drift", "Heap", "Litter", "Crown", "Shoulder", "Runway", "Track", "Run")
FAR = 99.0

told, out = sys.argv[sys.argv.index("--") + 1:][:2]
told = json.loads(Path(told).read_text(encoding="utf8"))
bpy.ops.wm.read_factory_settings(use_empty=True)
told["pieces"] = [p for p in told["pieces"] if not p[0].startswith(OWN) and p[2][11] < 104 and abs(p[2][3]) < 30 and p[2][7] > -3]
place.build({**told, "shades": []})
s = bpy.context.scene
m = bpy.data.materials.new("low")
n, link, end = place.bake.blank(m)
where, part, glow = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeEmission")
link.new(where.outputs["Position"], part.inputs[0])
over = n.new("ShaderNodeMath")
over.operation, over.inputs[1].default_value = "ADD", 5.0
link.new(part.outputs["Z"], over.inputs[0])
link.new(over.outputs[0], glow.inputs["Strength"])
link.new(glow.outputs[0], end.inputs["Surface"])
bpy.context.view_layer.material_override = m
w = bpy.data.worlds.new("none")
s.world = w
c = bpy.data.cameras.new("up")
c.type, c.ortho_scale, c.clip_start, c.clip_end = "ORTHO", LONG, 0.01, 12.0
o = bpy.data.objects.new("up", c)
s.collection.objects.link(o)
o.location, o.rotation_euler = (0, -LONG / 2, -4.0), (3.141592653589793, 0, 0)
s.camera = o
s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.filter_width, s.cycles.max_bounces = "CYCLES", "CPU", 1, False, 0.01, 0
s.render.resolution_x, s.render.resolution_y, s.render.pixel_aspect_y = ACROSS, DOWN, 1.0
s.render.pixel_aspect_x, s.render.pixel_aspect_y = 1.0, (LONG / DOWN) / (WIDE / ACROSS)
s.view_settings.view_transform = "Raw"
s.render.image_settings.file_format, s.render.image_settings.color_depth, s.render.image_settings.color_mode = "OPEN_EXR", "32", "RGB"
tmp = str(Path(out).with_suffix(".exr"))
s.render.filepath = tmp
bpy.ops.render.render(write_still=True)
i = bpy.data.images.load(tmp)
a = np.empty(ACROSS * DOWN * 4, "f4")
i.pixels.foreach_get(a)
a = a.reshape(DOWN, ACROSS, 4)[..., 0]  # first row at the bottom of the picture
a = np.where(a <= 0.6, FAR, a - 5.0)  # the world behind it all is a dim grey
np.save(out, a.astype("f4"))
os.remove(tmp)
print("wrote", out, a.shape, "on the deck", float((a < 0.1).mean()))
