"""Write on a page what a hundred years did there and what light does there, worked out by Cycles the way a film is lit.

blender --background --factory-startup --python tools/blender/bake.py -- <work.blend> <page> <what> <folder> [samples]

what:  marks   red: how near a corner; green: how much a corner shelters dirt; blue: how open to the room it is      <page>_marks.png
       folds   which way cloth faces, crease by crease, from a finer one named <piece>High, in the piece's own axes as the game has them   <page>_folds.png
       lamps   the light that comes off everything else when the room's own lamps burn, not what comes straight from them   <page>_lamps.exr
       stair   all the light that comes down the stair from the garden when the hatch is open, straight or not            <page>_stair.exr
       fire    all the light from the slits the fire is seen by, where a place has one                                    <page>_fire.exr
       glb     no page: the pieces themselves, for the game                                                               <folder>/<work>.glb
              and beside it which page each is on, how many metres that is across, and where the lamps are                  <folder>/<work>.json
"""
import json
import sys
import warnings
from pathlib import Path

import bmesh
import bpy
import numpy as np

SKINS = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
# How bright a lit strip is in the baker, which counts in watts, so that the game's lamps and what is baked from them agree.
STRIP = 70.0


def gpu():
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device, s.cycles.use_auto_tile = "GPU", False
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 6, 5, 2
    s.cycles.sample_clamp_indirect = 1.0
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    if not s.world:
        s.world = bpy.data.worlds.new("dark")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)


def blank(m):
    m.use_nodes = True
    m.node_tree.nodes.clear()
    out = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    return m.node_tree.nodes, m.node_tree.links, out


def paint_marks():
    """Every material says, as light, what the page is to hold."""
    for m in bpy.data.materials:
        n, link, out = blank(m)
        glow, mix = n.new("ShaderNodeEmission"), n.new("ShaderNodeCombineColor")
        for slot, far in (("Green", 0.28), ("Blue", 3.2)):
            ao = n.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = far
            less = n.new("ShaderNodeMath")
            less.operation = "SUBTRACT"
            less.inputs[0].default_value = 1.0
            link.new(ao.outputs["AO"], less.inputs[1])
            link.new(ao.outputs["AO"] if slot == "Blue" else less.outputs[0], mix.inputs[slot])
        # Where the way a face looks changes within a finger's breadth, there is a corner, and hands and boots find corners.
        round_, face, turn, much = n.new("ShaderNodeBevel"), n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMath")
        round_.samples, turn.operation, much.operation, much.use_clamp = 8, "DOT_PRODUCT", "MULTIPLY_ADD", True
        round_.inputs["Radius"].default_value = 0.014
        link.new(round_.outputs[0], turn.inputs[0])
        link.new(face.outputs["Normal"], turn.inputs[1])
        link.new(turn.outputs["Value"], much.inputs[0])
        much.inputs[1].default_value, much.inputs[2].default_value = -4.0, 4.0
        link.new(much.outputs[0], mix.inputs["Red"])
        link.new(mix.outputs[0], glow.inputs["Color"])
        link.new(glow.outputs[0], out.inputs["Surface"])


SHINES = {"lamps": "strip", "fire": "fire"}  # which kind of lamp, in skins.json, burns while what is worked out


def paint_light(what):
    """Every material as plain as its colour, and only what shines shining."""
    for m in bpy.data.materials:
        n, link, out = blank(m)
        skin = SKINS[m.name]
        dull = n.new("ShaderNodeBsdfDiffuse")
        # Metal throws light on too, if not evenly; for what a wall beside it gets, that comes to nearly the same.
        dull.inputs["Color"].default_value = (*skin["colour"], 1)
        link.new(dull.outputs[0], out.inputs["Surface"])
        if skin.get("lamp", "-") == SHINES.get(what):
            glow = n.new("ShaderNodeEmission")
            glow.inputs["Color"].default_value, glow.inputs["Strength"].default_value = (*skin["colour"], 1), STRIP * skin.get("throws", skin.get("bright", 1.0))
            link.new(glow.outputs[0], out.inputs["Surface"])


def hatch():
    """The garden's light, as much of it as the hole in the floor lets by: 1.9 by 4.4 m at the head of the stair."""
    l = bpy.data.lights.new("hatch", "AREA")
    l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", 1.9, 4.4, 700, (1.0, 0.86, 0.68)
    o = bpy.data.objects.new("hatch", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = (5.8, -7.0, 9.1)


def soften(px, path):
    """Take the grain out of a lit page and keep it. First the sparks, dots many times as bright as what is round them, that one lucky ray
    leaves; then what Blender has for a film's grain, which it will not use on a page by itself."""
    img = px[:, :, :3]
    grey = img.mean(2)
    around = np.stack([np.roll(grey, (dy, dx), (0, 1)) for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2) if dy or dx])
    around[around <= 0] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a dot with nothing round it
        most = np.nan_to_num(np.nanmedian(around, 0), nan=0.0) * 2.0 + 0.001
    over = grey > most
    img[over] *= (most[over] / grey[over])[:, None]
    size = px.shape[0]
    print(f"{over.mean() * 100:.2f} % sparks", flush=True)
    raw = bpy.data.images.new("raw", size, size, alpha=False, float_buffer=True, is_data=True)
    raw.pixels.foreach_set(px.ravel())
    raw.pack()
    s = bpy.data.scenes.new("grain")
    g = bpy.data.node_groups.new("grain", "CompositorNodeTree")
    s.compositing_node_group = g
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    src, less, out = g.nodes.new("CompositorNodeImage"), g.nodes.new("CompositorNodeDenoise"), g.nodes.new("NodeGroupOutput")
    src.image = raw
    g.links.new(src.outputs[0], less.inputs["Image"])
    g.links.new(less.outputs[0], out.inputs[0])
    s.camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    s.collection.objects.link(s.camera)
    r = s.render
    r.engine, r.use_compositing, r.film_transparent = "BLENDER_WORKBENCH", True, False
    r.resolution_x = r.resolution_y = size
    r.resolution_percentage, r.filepath = 100, str(path)
    f = r.image_settings
    f.file_format, f.color_mode, f.color_depth, f.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"
    bpy.ops.render.render(write_still=True, scene=s.name)
    print(f"wrote {path} {size}", flush=True)


def spread_out(px, far):
    """Carry what lies along every edge on for `far` dots into the empty page beside it, and never on to what lies there already."""
    full = px[..., 3] > 0.5
    print(f"{full.mean() * 100:.0f} % of the page is written on", flush=True)
    for _ in range(far):
        total, many = np.zeros_like(px[..., :3]), np.zeros(full.shape, "f4")
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            total += np.roll(px[..., :3] * full[..., None], (dy, dx), (0, 1))
            many += np.roll(full, (dy, dx), (0, 1))
        new = ~full & (many > 0)
        px[new, :3] = total[new] / many[new][:, None]
        full |= new
    px[..., 3] = 1.0
    return px


def lift_marks(obs):
    """Paint and stains lie on things and are cut out by the game, so they may not shade what is under them: they go to pieces of their own."""
    lifted = []
    for ob in obs:
        k = ob.data.materials.find("mark")
        if k < 0:
            continue
        top = bpy.data.objects.new(ob.name + "Marks", ob.data.copy())
        bpy.context.scene.collection.objects.link(top)
        top.matrix_world = ob.matrix_world
        for o, keep in ((ob, False), (top, True)):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == k) != keep], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
        lifted.append(top)
    return lifted


def drop_fine():
    """What is finer than the game can use is there for its creases only."""
    for o in [o for o in bpy.data.objects if o.name.endswith("High")]:
        bpy.data.meshes.remove(o.data)


def folds(page, folder):
    """Every crease of a cloth too fine to have been modelled for the game, seen from the coarse one that was."""
    gpu()
    s = bpy.context.scene
    obs = [o for o in bpy.data.objects if o.get("page") == page and "Copy" not in o.name]
    size = obs[0]["dots"]
    img = bpy.data.images.new(page, size, size, alpha=True, float_buffer=True, is_data=True)
    img.pixels.foreach_set(np.zeros(size * size * 4, "f4"))
    for m in bpy.data.materials:
        n, link, out = blank(m)
        link.new(n.new("ShaderNodeBsdfDiffuse").outputs[0], out.inputs["Surface"])
        n.active = n.new("ShaderNodeTexImage")
        n.active.image = img
    s.cycles.samples = 16
    b = s.render.bake
    b.margin, b.use_clear, b.cage_extrusion, b.max_ray_distance = 0, False, 0.020, 0.045
    for fine in (False, True):  # first as each faces itself, so that nothing is left out, and over that its creases
        b.use_selected_to_active = fine
        for ob in obs:
            other = bpy.data.objects.get(ob.name + "High")
            if fine and not other:
                continue
            for o in bpy.data.objects:
                o.hide_render = o not in ((ob, other) if fine else (ob,))
            bpy.ops.object.select_all(action="DESELECT")
            if fine:
                other.hide_set(False)
                other.select_set(True)
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            ob.data.uv_layers.active = ob.data.uv_layers["page"]
            ob.data.uv_layers["page"].active_render = True
            # What goes over into other shapes takes its creases along: they are told from how it lies there, not from the piece's own axes.
            moves = ob.data.shape_keys is not None
            b.normal_space = "TANGENT" if moves else "OBJECT"
            b.normal_r, b.normal_g, b.normal_b = ("POS_X", "POS_Y", "POS_Z") if moves else ("POS_X", "POS_Z", "NEG_Y")
            bpy.ops.object.bake(type="NORMAL")
        px = np.empty(size * size * 4, "f4")
        img.pixels.foreach_get(px)
        px = px.reshape(size, size, 4)
        if not fine:
            own = px
    # Where a cloth lies close over itself, what was found was the other layer of it, facing some other way: there it keeps its own.
    # The less the two agree the more of its own it keeps, or there would be a hard edge round every such place.
    same = np.clip((((px[..., :3] * 2 - 1) * (own[..., :3] * 2 - 1)).sum(2, keepdims=True) - 0.50) / 0.35, 0, 1)
    px[..., :3] = own[..., :3] * (1 - same) + px[..., :3] * same
    px = spread_out(px, 8)
    px[..., :3][px[..., :3].sum(2) == 0] = 0.5
    plain = bpy.data.images.new("plain", size, size, alpha=False, is_data=True)
    plain.pixels.foreach_set(px.ravel())
    write(plain, folder / f"{page}_folds.png", "PNG", size)


def write(img, path, kind, size):
    img.filepath_raw, img.file_format = str(path), kind
    img.save()
    print(f"wrote {path} {size}", flush=True)


def bake(page, what, folder, samples):
    gpu()
    s = bpy.context.scene
    obs = [o for o in bpy.data.objects if o.get("page") == page and "Copy" not in o.name]
    size = obs[0]["dots"] if what == "marks" else obs[0]["dots"] // 2
    img = bpy.data.images.new(page, size, size, alpha=True, float_buffer=what != "marks", is_data=True)
    img.pixels.foreach_set(np.zeros(size * size * 4, "f4"))  # what is still see-through afterwards, nothing lies on
    if what == "marks":
        paint_marks()
    else:
        paint_light(what)
        if what == "stair":
            hatch()
    for m in bpy.data.materials:  # where to write
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.nodes.active = t
    every = lift_marks([o for o in bpy.data.objects if o.type == "MESH" and "Copy" not in o.name])
    marks = [o for o in every if o.get("page") == page and o.data.polygons or o.name[:-5] in [x.name for x in obs] and o.data.polygons]
    obs = [o for o in obs if o.data.polygons]  # some are nothing but marks
    s.cycles.samples = samples or {"marks": 12, "lamps": 256, "stair": 128, "fire": 128}[what]
    b = s.render.bake
    b.margin = 0  # its own goes round each piece in turn, over the edges of those it did before
    b.use_pass_direct, b.use_pass_indirect, b.use_pass_color = what != "lamps", True, False
    # What stands before a piece in one of its many places only would be printed on it in all of them.
    away = tuple(json.loads(s.get("passing", "{}")).get(page, ())) or ()
    for o in bpy.data.objects:
        if o.name.startswith(away) and o not in obs:
            o.hide_render = True
    for which in (obs, marks):  # first with nothing lying on anything, then what lies there
        for o in every:
            o.hide_render = which is obs or o.name.startswith(away)
        if not which:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in which:
            ob.select_set(True)
            ob.data.uv_layers.active = ob.data.uv_layers["page"]
            ob.data.uv_layers["page"].active_render = True
        bpy.context.view_layer.objects.active = which[0]
        b.use_clear = False
        bpy.ops.object.bake(type="EMIT" if what == "marks" else "DIFFUSE")
    px = np.empty(size * size * 4, "f4")
    img.pixels.foreach_get(px)
    px = px.reshape(size, size, 4)
    if what == "marks":
        plain = bpy.data.images.new("plain", size, size, alpha=False, is_data=True)
        plain.pixels.foreach_set(spread_out(px, 8).ravel())
        write(plain, folder / f"{page}_marks.png", "PNG", size)
        return
    lit = px[..., :3].sum(2) > 0
    print(f"{page} {what}: mean {px[lit][:, :3].mean(0).round(3) if lit.any() else 0}", flush=True)
    soften(spread_out(px, 8), folder / f"{page}_{what}.exr")


def pieces(path):
    """For the game: one of each, standing at its own nought, with both lots of UVs."""
    for o in [o for o in bpy.data.objects if "Copy" in o.name or o.type != "MESH"]:
        bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        o.matrix_world.identity()
        o.data.color_attributes.active_color = o.data.color_attributes["Color"]
        o.data.uv_layers["mark"].active_render = True
    # What goes over from one shape into another cannot have its modifiers applied on the way out: if there is such a piece, the rest get theirs here.
    bends = [o for o in bpy.data.objects if o.data.shape_keys]
    for o in bpy.data.objects if bends else ():
        for m in list(o.modifiers):
            if o in bends:
                o.modifiers.remove(m)
            else:
                bpy.context.view_layer.objects.active = o
                bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_apply=not bends, export_texcoords=True, export_normals=True, export_materials="EXPORT",
                              export_vertex_color="NAME", export_vertex_color_name="Color", export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=False, export_yup=True, export_animations=False)
    told = {"pieces": {o.name: [o["page"], round(o["across"], 3)] for o in bpy.data.objects}, "lit": json.loads(bpy.context.scene["lit"]), "lane": list(bpy.context.scene["lane"])}
    # Too long for pages of light, it is lit by its air; and its lamps, of which it has many, reach only so far.
    told |= {k: bpy.context.scene[k] for k in ("airy", "reach", "lent", "bright", "outside", "dark", "shaft", "ring") if k in bpy.context.scene}
    if "stands" in bpy.context.scene:
        told["stands"] = json.loads(bpy.context.scene["stands"])
    path.with_suffix(".json").write_text(json.dumps(told, indent=1))
    print(f"wrote {path}: {len(bpy.data.objects)} pieces, {sum(len(f.vertices) - 2 for m in bpy.data.meshes for f in m.polygons)} triangles", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.open_mainfile(filepath=a[0])
    into = Path(a[3])
    into.mkdir(parents=True, exist_ok=True)
    if a[2] == "folds":
        folds(a[1], into)
        sys.exit()
    drop_fine()
    if a[2] == "glb":
        pieces(into / (Path(a[0]).stem + ".glb"))
    else:
        bake(a[1], a[2], into, int(a[4]) if len(a) > 4 else 0)
