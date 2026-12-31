"""The second skin of the *Harrow*: every big piece gets a place of its own on one page, and then what falls on it is worked out once.

The sun stands still beside her wherever she goes and her lamps are screwed to her, so her own shadow, the pools her lamps make, the glow of
the garden and the red of the beacons need no working out while the game runs. Big pieces keep theirs on the page, small ones at their corners.
Left in the folder for tools/harrow_skin.py: at.npy (where each spot of the page is on her, metres), way.npy (which way it looks), edge, open,
sun, flood, window, red (.npy, one number each), and harrow.json with what stains, patches and lamps there are.
"""
import json
import math
import os
import time
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
import numpy as np
from bpy_extras.mesh_utils import mesh_linked_uv_islands
from mathutils import Vector

from hullkit import BIG, FINE, to_b

PAGE = 4096
SUN = Vector((0.74, -0.60, 0.22)).normalized()  # the way its light goes, as in halls/hall.gd
#: How big a piece is on the page beside its size on her: what is black, or never seen near, or all one thing, needs less, and what boats go close by, more.
LESS = {"leaf": 0.5, "leaf_dead": 0.5, "leaf_other": 0.5, "guts": 0.55, "inner": 0.55, "cloth": 0.6, "dark": 0.4, "glass": 0.4, "window": 0.05, "bell": 0.8, "pipe": 0.7, "lagging": 0.7, "stores": 0.9, "blanket": 0.85, "crewplate": 3.6, "newplate": 3.6}
GROUPS = ("flood", "window", "red")


def cut_seams(me, sharp=35.0):
    """A seam at every hard edge, and one more down the back of anything that closes on itself, without which it will not lie flat."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    lim = math.radians(sharp)
    for e in bm.edges:
        e.seam = not e.is_manifold or e.calc_face_angle(0) > lim
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        isle, todo = [], deque([f])
        seen.add(f.index)
        while todo:
            g = todo.popleft()
            isle.append(g)
            for e in g.edges:
                if not e.seam:
                    for h in e.link_faces:
                        if h.index not in seen:
                            seen.add(h.index)
                            todo.append(h)
        es, vs = {e for g in isle for e in g.edges}, {v for g in isle for v in g.verts}
        if len(vs) - len(es) + len(isle) >= 1:
            continue
        rim = {e for e in es if e.seam}
        if not rim:
            continue
        inner, ends = defaultdict(list), {v for e in rim for v in e.verts}
        for e in es - rim:
            for v in e.verts:
                inner[v].append(e)
        # From one rim to the other by the shortest way there is.
        adj, loop = defaultdict(list), {}
        for e in rim:
            for v in e.verts:
                adj[v].append(e)
        for n, v in enumerate(ends):
            if v not in loop:
                loop[v], q = n, deque([v])
                while q:
                    a = q.popleft()
                    for e in adj[a]:
                        b = e.other_vert(a)
                        if b not in loop:
                            loop[b] = n
                            q.append(b)
        start = min(ends, key=lambda v: (v.co.z, v.co.x))
        done = {loop[start]}
        while len(done) < len(set(loop.values())):
            prev = {v: None for v in ends if loop[v] in done}
            q, hit = deque([start] + [v for v in prev if v is not start]), None
            while q and hit is None:
                a = q.popleft()
                for e in inner[a]:
                    b = e.other_vert(a)
                    if b in prev:
                        continue
                    prev[b] = e
                    if b in loop:
                        hit = b
                        break
                    q.append(b)
            if hit is None:
                break
            done.add(loop[hit])
            v = hit
            while prev[v] is not None:
                e = prev[v]
                e.seam = True
                v = e.other_vert(v)
    bm.to_mesh(me)
    bm.free()


def only(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def places(obs, gap=4):
    """Give every big piece its own place on the page."""
    for o in obs:
        o.data.uv_layers.active = o.data.uv_layers.new(name="Own")
        cut_seams(o.data)
    only(obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in obs:
        me = o.data
        less = [LESS.get(m.name, 1.0) for m in me.materials]
        uv = np.empty(len(me.loops) * 2, "f4")
        me.uv_layers["Own"].uv.foreach_get("vector", uv)
        uv = uv.reshape(-1, 2)
        for isle in mesh_linked_uv_islands(me):
            k = less[me.polygons[isle[0]].material_index]
            if k != 1.0:
                i = [q for p in isle for q in me.polygons[p].loop_indices]
                mid = uv[i].mean(0)
                uv[i] = mid + (uv[i] - mid) * k
        me.uv_layers["Own"].uv.foreach_set("vector", uv.ravel())
    only(obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.align_rotation(method="AUTO")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", shape_method="AABB", margin_method="ADD", margin=gap / 2 / PAGE)
    bpy.ops.object.mode_set(mode="OBJECT")


def measure(obs):
    own = area = 0.0
    for o in obs:
        me = o.data
        uv = np.empty(len(me.loops) * 2, "f4")
        me.uv_layers["Own"].uv.foreach_get("vector", uv)
        uv = uv.reshape(-1, 2)
        for p in me.polygons:
            q = uv[p.loop_start:p.loop_start + p.loop_total]
            own += abs(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))) / 2
            area += p.area
    print(f"line page: {own * 100:.0f}% used, {area:.0f} m2, {PAGE * math.sqrt(own / area):.1f} px/m in the middle")


def lights(ship):
    """Every lamp of hers, in the three groups they are switched in."""
    made = defaultdict(list)
    for e in ship.lamps:
        at, way = to_b(e["at"]), to_b(e["way"])
        kind = "AREA" if e["cone"] < 0 else "SPOT" if e["cone"] else "POINT"
        l = bpy.data.lights.new("lamp", kind)
        l.energy = e["watts"]
        if kind == "SPOT":
            l.spot_size, l.spot_blend, l.shadow_soft_size = math.radians(e["cone"]), 0.75, e["wide"] / 2
        elif kind == "AREA":
            l.shape, l.size, l.size_y = "RECTANGLE", e["wide"], e["high"]
        else:
            l.shadow_soft_size = e["wide"]
        o = bpy.data.objects.new("lamp", l)
        bpy.context.scene.collection.objects.link(o)
        o.location = at
        o.rotation_euler = way.to_track_quat("-Z", "Y").to_euler()
        o.hide_render = True
        made[e["group"]].append(o)
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.angle = 1.0, 0.004
    o = bpy.data.objects.new("sun", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = to_b(SUN).to_track_quat("-Z", "Y").to_euler()
    o.hide_render = True
    made["sun"].append(o)
    return made


def start_cycles():
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "OPTIX"
        p.get_devices()
        for d in p.devices:
            d.use = d.type == "OPTIX"
        s.cycles.device = "GPU"
    except Exception as e:
        print("no graphics card for it:", e)
    s.cycles.use_adaptive_sampling, s.cycles.max_bounces, s.cycles.diffuse_bounces = False, 3, 2
    s.world = s.world or bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes.clear()
    s.world.light_settings.distance = 14.0
    b = s.render.bake
    # No margin: each mesh is baked in its turn, and the margin of one goes over what the last one left. tools/harrow_skin.py makes its own.
    b.margin, b.use_clear = 0, True


def dress(mats, image):
    """One plain grey over everything, with a way to give out its own place, or which way it looks, or how near an edge it is."""
    for m in mats:
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        out, plain, tell = t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeBsdfDiffuse"), t.nodes.new("ShaderNodeEmission")
        pale = {"crew": 0.5, "crewplate": 0.5, "bead": 0.5, "baked": 0.4, "newplate": 0.3, "post": 0.5, "works": 0.3, "blanket": 0.5, "cloth": 0.5, "leaf": 0.03, "dark": 0.02}.get(m.name, 0.18)
        plain.inputs[0].default_value = (pale, pale, pale, 1)
        geo, bevel, dot, less = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeBevel"), t.nodes.new("ShaderNodeVectorMath"), t.nodes.new("ShaderNodeMath")
        bevel.samples, dot.operation, less.operation = 8, "DOT_PRODUCT", "SUBTRACT"
        bevel.inputs["Radius"].default_value = 0.45
        t.links.new(bevel.outputs[0], dot.inputs[0])
        t.links.new(geo.outputs["True Normal"], dot.inputs[1])
        less.inputs[0].default_value = 1.0
        t.links.new(dot.outputs["Value"], less.inputs[1])
        pic = t.nodes.new("ShaderNodeTexImage")
        pic.image = image
        t.nodes.active = pic
        t.links.new(plain.outputs[0], out.inputs[0])
        m["nodes"] = [out.name, plain.name, tell.name, geo.name, less.name]


def tell(mats, what):
    for m in mats:
        t = m.node_tree
        out, plain, say, geo, less = [t.nodes[n] for n in m["nodes"]]
        for l in list(out.inputs[0].links) + list(say.inputs[0].links):
            t.links.remove(l)
        if what is None:
            t.links.new(plain.outputs[0], out.inputs[0])
            continue
        t.links.new({"at": geo.outputs["Position"], "way": geo.outputs["Normal"], "edge": less.outputs[0]}[what], say.inputs[0])
        t.links.new(say.outputs[0], out.inputs[0])


def shades(groups, mats, bake):
    """Go through what is to be known, one after another. `bake(name, kind, samples, passes)` does the work."""
    for name in ("at", "way", "edge"):
        tell(mats, name)
        bake(name, "EMIT", 1 if name != "edge" else 24, None)
    tell(mats, None)
    bake("open", "AO", 72, None)
    for g, name in (("sun", "sun"), (0, "flood"), (1, "window"), (2, "red")):
        for o in groups[g]:
            o.hide_render = False
        bake(name, "DIFFUSE", 32 if g == "sun" else 112, {"DIRECT"} if g == "sun" else {"DIRECT", "INDIRECT"})
        for o in groups[g]:
            o.hide_render = True


def signs(ship, name="harrow"):
    """What is painted, as thin sheets lying on the plate, cut fine enough to take the light as the plate does."""
    where = json.loads((Path(__file__).parent / f"{name}_marks.json").read_text())
    v, f, uv = [], [], []
    for k, (mark, at, right, up, high) in enumerate(ship.signs):
        a, b, c, d, shape = where[mark]
        wide, lies = high * shape, ship.laid.get(k, lambda p: p)
        fine = 0.4 if k in ship.laid else 1.5
        nx, ny = max(2, min(24, round(wide / fine))), max(2, min(8, round(high / fine)))
        n0 = len(v)
        for j in range(ny + 1):
            for i in range(nx + 1):
                v.append(to_b(lies(at + right * wide * (i / nx - 0.5) + up * high * (0.5 - j / ny))))
        for j in range(ny):
            for i in range(nx):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                f.append([n0 + y * (nx + 1) + x for x, y in q])
                uv += [(a + (c - a) * x / nx, 1 - (b + (d - b) * y / ny)) for x, y in q]
    me = bpy.data.meshes.new("Signs")
    me.from_pydata(v, [], f)
    me.materials.append(bpy.data.materials.new("marks"))
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", [c for q in uv for c in q])
    ob = bpy.data.objects.new("Signs", me)
    bpy.context.collection.objects.link(ob)
    return ob


def glints(ship):
    """The lamps as they are seen from far off: a point each, that the game draws as big as it must to be seen. Its size and group and the
    strength of it go with it, and which way it shines is its normal."""
    for group in range(3):
        v, f, uv, own, nrm = [], [], [], [], []
        for e in ship.lamps:
            if e["group"] != group or e["cone"] < 0:
                continue
            n = len(v)
            v += [to_b(e["at"])] * 4
            f.append((n, n + 1, n + 2, n + 3))
            uv += [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            own += [(e["wide"], (e["watts"] if e["cone"] else e["watts"] * 3) / 5000.0)] * 4
            nrm += [to_b(e["way"]) if e["cone"] else Vector((0, 0, 1))] * 4
        me = bpy.data.meshes.new("Glint")
        me.from_pydata(v, [], f)
        me.materials.append(bpy.data.materials.new(("glint", "glint_window", "glint_red")[group]) if v else None)
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", [c for q in uv for c in q])
        me.uv_layers.new(name="Own").uv.foreach_set("vector", [c for q in own for c in q])
        me.normals_split_custom_set([tuple(q) for q in nrm]) if v else None
        # Whether the red ones or the white: a different material each. Points alone would be thrown away, so they are given a hair's width.
        if v:
            me.vertices.foreach_set("co", [c for k, q in enumerate(v) for c in (q + Vector(((-1, 1, 1, -1)[k % 4] * 0.01, 0, (-1, -1, 1, 1)[k % 4] * 0.01)))])
            bpy.context.collection.objects.link(bpy.data.objects.new(f"Glint{group}", me))


def finish(ship, made, out, folder, name="harrow", lit=lights):
    """`name`: whose marks are painted on her, and what is said of her is called after her. `lit`: what puts her lamps up, in their groups."""
    began = time.time()
    says = lambda what: print(f"line {time.time() - began:5.0f} s  {what}", flush=True)
    big = [o for (_, k), o in made.items() if k == BIG]
    small = [o for (_, k), o in made.items() if k != BIG] + [signs(ship, name)]
    # KEEP=1 in the environment: her shape is as it was, so the pages in the folder still hold, and so does where everything is on them.
    own = Path(folder) / "own.npz" if folder else None
    keep = os.environ.get("KEEP") == "1" and own and own.exists()
    if keep:
        had = np.load(own)
        for o in big:
            o.data.uv_layers.new(name="Own").uv.foreach_set("vector", had[o.name])
    else:
        places(big)
        if folder:
            Path(folder).mkdir(parents=True, exist_ok=True)
            took = {}
            for o in big:
                took[o.name] = np.empty(len(o.data.loops) * 2, "f4")
                o.data.uv_layers["Own"].uv.foreach_get("vector", took[o.name])
            np.savez(own, **took)
    for o in big:
        o.data.uv_layers.active = o.data.uv_layers["Own"]
    measure(big)
    says("has places")
    mats = [m for m in bpy.data.materials]
    if folder:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        image = bpy.data.images.new("page", PAGE, PAGE, alpha=False, float_buffer=True)
        start_cycles()
        dress(mats, image)
        groups = lit(ship)
        s = bpy.context.scene
        for (_, k), o in made.items():  # what is too thin to throw a shadow anybody sees only makes noise
            o.visible_shadow = o.visible_diffuse = k != FINE
        small[-1].visible_shadow = small[-1].visible_diffuse = False
        px = np.empty(PAGE * PAGE * 4, np.float32)

        def page(name, kind, samples, passes):
            if keep and (folder / f"{name}.npy").exists():
                return
            s.cycles.samples = samples
            only(big)
            args = {"pass_filter": passes} if passes else {}
            bpy.ops.object.bake(type=kind, **args)
            image.pixels.foreach_get(px)
            a = px.reshape(PAGE, PAGE, 4)
            np.save(folder / f"{name}.npy", a[..., :3].astype(np.float32 if name == "at" else np.float16) if name in ("at", "way") else a[..., :3].mean(-1).astype(np.float16))
            says(f"page: {name}")
        shades(groups, mats, page)
        s.render.bake.target = "VERTEX_COLORS"
        kept = defaultdict(dict)
        for o in small:
            o.data.color_attributes.active_color = o.data.color_attributes.new("told", "FLOAT_COLOR", "CORNER")

        def corners(name, kind, samples, passes):
            if name in ("at", "edge"):
                return
            s.cycles.samples = samples
            only(small)
            args = {"pass_filter": passes} if passes else {}
            bpy.ops.object.bake(type=kind, **args)
            for o in small:
                a = np.empty(len(o.data.loops) * 4, np.float32)
                o.data.color_attributes["told"].data.foreach_get("color", a)
                kept[o.name][name] = a.reshape(-1, 4)[:, :3].copy()
            says(f"corners: {name}")
        shades(groups, mats, corners)
        np.savez(folder / "corners.npz", **{f"{o}|{n}": a for o, d in kept.items() for n, a in d.items()})
        scale = {}
        for g in GROUPS:
            a = np.load(folder / f"{g}.npy").astype(np.float32)
            scale[g] = float(np.percentile(a[a > 1e-4], 99.6)) if (a > 1e-4).any() else 1.0
        up = to_b(-SUN)
        for o in small:
            d, me = kept[o.name], o.data
            n = np.empty(len(me.loops) * 3, np.float32)
            me.corner_normals.foreach_get("vector", n)
            facing = n.reshape(-1, 3) @ np.array(up)
            sun = np.where(facing > 0.05, np.clip(d["sun"].mean(-1) * math.pi / np.maximum(facing, 0.05), 0, 1), 1.0)
            if np.median(sun[facing > 0.3]) < 0.4 and (facing > 0.3).any():  # Blender tells sunlight without the pi
                sun = np.where(facing > 0.05, np.clip(d["sun"].mean(-1) / np.maximum(facing, 0.05), 0, 1), 1.0)
            c = np.stack([np.sqrt(np.clip(d["flood"].mean(-1) / scale["flood"], 0, 1)), np.sqrt(np.clip(d["window"].mean(-1) / scale["window"], 0, 1)), np.clip(d["open"].mean(-1), 0, 1), sun], -1)
            me.color_attributes.remove(me.color_attributes["told"])
            me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", c.astype(np.float32).ravel())
        (folder / f"{name}.json").write_text(json.dumps({"scale": scale, "sun": tuple(SUN), "stains": ship.stains, "patches": ship.patches, "torn": ship.torn}))
    for o in big:
        me = o.data
        part = np.empty(len(me.polygons), np.float32)
        me.attributes["part"].data.foreach_get("value", part)
        c = np.ones((len(me.loops), 4), np.float32)
        many = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("loop_total", many)
        c[:, 0] = np.repeat(part, many)
        me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", c.ravel())
    for o in [*big, *small]:
        for name in ("part", "told"):
            if name in o.data.attributes:
                o.data.attributes.remove(o.data.attributes[name])
    glints(ship)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    for m in bpy.data.materials:  # only the names matter to the game
        m.use_nodes = True
        m.node_tree.nodes.clear()
        t = m.node_tree
        t.links.new(t.nodes.new("ShaderNodeBsdfPrincipled").outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_texcoords=True, export_normals=True, export_materials="EXPORT",
                              export_vertex_color="NAME", export_vertex_color_name="Color", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, export_yup=True, export_animations=False)
    says("wrote " + str(out))
