"""Work out the light that comes off everything in an older hall, for each of its switches by itself, at points all through its air.

blender --background --factory-startup --python tools/blender/place.py -- <place.json> <folder> x0,y0,z0,x1,y1,z1 <cell> [samples] [switch,..]

`place.json` is what dev/tell.gd wrote: where every piece stands and what light hangs on which switch. The hall is put together from the game's
own models, each lamp is made to fall off as the game's does, and air.py's six cards at every point say how bright a white thing there would be,
by what comes off other things only: what comes straight from a lamp the game works out itself. halls/air.gd adds up what is switched on.
Writes <folder>/air.bin, and <folder>/air.json that says what is where in it. In the bin a colour is 32 bits, nine for each of red, green and
blue and five for how bright they all are.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import bake  # noqa: E402
from air import around, cards, walled_in  # noqa: E402
from dress import DRESS, SETS, TURN, stand, table  # noqa: E402

GAME = Path(__file__).resolve().parents[2]
LEAST = 0.0004  # what is dimmer than this everywhere is not kept


def thrown(skin):
    """What light finds there: `thrown`, where something has settled on the paint since."""
    return skin.get("thrown", skin["colour"])


def colour_of(stem, what, paints):
    if stem in SETS and table(stem).get(what):
        return thrown(bake.SKINS[table(stem)[what]])
    if stem in DRESS["own"] and what not in DRESS["lamps"]:  # modelled for these skins, and names them itself
        now = bake.SKINS.get(DRESS["as"].get(what, what))
        if now:
            return thrown(now)
    return paints.get(what, [0.1, 0.1, 0.1])


def dull(name, colour):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    n, link, out = bake.blank(m)
    if colour is None:
        s = n.new("ShaderNodeBsdfTransparent")
    else:
        s = n.new("ShaderNodeBsdfDiffuse")
        s.inputs["Color"].default_value = (*colour, 1)
    link.new(s.outputs[0], out.inputs["Surface"])
    return m


def build(told):
    """Every piece where it stands, as plain as its colour."""
    made = {}
    for path in sorted({p[1] for p in told["pieces"]}):
        stem = Path(path).stem
        was = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(GAME / path), merge_vertices=False)
        for o in set(bpy.data.objects) - was:
            if o.type == "MESH":
                me = o.data
                for k, m in enumerate(me.materials):
                    what = m.name.split(".")[0]
                    me.materials[k] = dull(f"{stem}/{what}", None if what == "mark" or what.endswith("glass") else colour_of(stem, what, told["paints"]))
                made[(o.name.split(".")[0], path)] = me
            bpy.data.objects.remove(o)
    glows = {}  # switch -> what of it shines by itself, and how brightly
    for name, path, flat, *shines in told["pieces"]:
        if (name, path) not in made:
            print(f"no {name} in {path}", flush=True)
            continue
        o = bpy.data.objects.new(name, made[(name, path)])
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = stand(flat)
        for what, on, colour in shines[0] if shines else []:
            for slot in o.material_slots:
                if slot.material.name == f"{Path(path).stem}/{what}":
                    slot.link = "OBJECT"
                    slot.material = shining(on, colour, glows)
    for size, flat in told.get("shades", ()):  # what stands there only to throw a shadow
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.matrix_world = stand(flat) @ Matrix.Diagonal((size[0], size[2], size[1], 1))
        o.data.materials.append(dull("shade/shadow", (0.0, 0.0, 0.0)))
    return glows


def shining(on, colour, glows):
    """A lamp's own glass, that lights what is round it. It is as dark as any other until its switch is baked."""
    key = f"{on}|{'|'.join(f'{c:.3f}' for c in colour)}"
    m = bpy.data.materials.get(key)
    if m is None:
        m = bpy.data.materials.new(key)
        n, link, out = bake.blank(m)
        glow = n.new("ShaderNodeEmission")
        glow.inputs["Color"].default_value, glow.inputs["Strength"].default_value = (*colour, 1), 0.0
        link.new(glow.outputs[0], out.inputs["Surface"])
        glows.setdefault(on, []).append(glow)
    return m


def math_(n, link, op, a, b=None, clamp=False):
    q = n.new("ShaderNodeMath")
    q.operation, q.use_clamp = op, clamp
    for k, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            q.inputs[k].default_value = v
        elif v is not None:
            link.new(v, q.inputs[k])
    return q.outputs[0]


def lamp(e):
    """One of the game's lamps, falling off with distance and towards the edge of its cone by the game's own rule."""
    sun = e["kind"] == "DirectionalLight3D"
    l = bpy.data.lights.new(e["on"] or "always", "SUN" if sun else "POINT")
    o = bpy.data.objects.new("lamp", l)
    bpy.context.scene.collection.objects.link(o)
    f = e["at"]
    # The game's lamps look along their own -z, as Blender's do: only the frame they stand in is turned.
    o.matrix_world = TURN @ Matrix([f[0:4], f[4:8], f[8:12], (0, 0, 0, 1)])
    l.color = e["colour"]
    if sun:
        l.energy, l.angle = math.pi * e["energy"], 0.0
        return o
    l.energy, l.shadow_soft_size, l.use_nodes = 4 * math.pi**2 * e["energy"], 0.02, True
    n, link = l.node_tree.nodes, l.node_tree.links
    glow = next(x for x in n if x.type == "EMISSION")
    flat, path = n.new("ShaderNodeLightFalloff"), n.new("ShaderNodeLightPath")
    flat.inputs["Strength"].default_value = 1.0
    d = path.outputs["Ray Length"]
    edge = math_(n, link, "SUBTRACT", 1.0, math_(n, link, "POWER", math_(n, link, "DIVIDE", d, e["range"]), 4.0), True)
    s = math_(n, link, "MULTIPLY", math_(n, link, "MULTIPLY", edge, edge), math_(n, link, "POWER", math_(n, link, "MAXIMUM", d, 0.05), -e["fall"]))
    if e["kind"] == "SpotLight3D":
        way, part = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        link.new(way.outputs["Normal"], part.inputs[0])
        cone = math.cos(math.radians(e["angle"]))
        along = math_(n, link, "MAXIMUM", math_(n, link, "MULTIPLY", part.outputs["Z"], AHEAD), cone)
        rim = math_(n, link, "MAXIMUM", math_(n, link, "DIVIDE", math_(n, link, "SUBTRACT", 1.0, along), 1.0 - cone), 0.0001)
        s = math_(n, link, "MULTIPLY", s, math_(n, link, "SUBTRACT", 1.0, math_(n, link, "POWER", rim, e["edge"]), True))
    link.new(math_(n, link, "MULTIPLY", flat.outputs["Constant"], s), glow.inputs["Strength"])
    return o


AHEAD = -1.0  # which way along its own z a lamp's light goes, as its nodes are told it


def page(ob, wide, n, samples, straight=False):
    s = bpy.context.scene
    img = bpy.data.images.new("air", wide, wide, alpha=False, float_buffer=True, is_data=True)
    m = bpy.data.materials.new("air")
    nodes, link, out = bake.blank(m)
    link.new(nodes.new("ShaderNodeBsdfDiffuse").outputs[0], out.inputs["Surface"])
    t = nodes.new("ShaderNodeTexImage")
    t.image = img
    nodes.active = t
    ob.data.materials.clear()
    ob.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    s.cycles.samples = samples
    b = s.render.bake
    b.margin, b.use_pass_direct, b.use_pass_indirect, b.use_pass_color, b.use_clear = 0, straight, not straight, False, True
    bpy.ops.object.bake(type="DIFFUSE")
    px = np.empty(wide * wide * 4, "f4")
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(-1, 4)[:n, :3]


def spread(v, good):
    """Inside things there is no light, and outside the glass there is the sun's; neither must creep in through a thin wall: what is next to them in
    the room goes on into them."""
    good = good.astype("f4")[..., None]
    v = v * good[..., None]
    for _ in range(max(v.shape[:3])):
        if good.all():
            break
        near = around(good)
        more = (good == 0) & (near > 0)
        v = np.where(more[..., None], around(v) / np.maximum(near, 1)[..., None], v)
        good = np.where(more, 1.0, good)
    return (v + around(v) / np.maximum(around(np.ones_like(v)), 1)) / 2


def packed(v):
    """Red, green and blue in nine bits each and what they are all multiplied by in five."""
    v = np.clip(v, 0, 65408.0)
    top = np.maximum(v.max(-1), 1e-9)
    e = np.clip(np.floor(np.log2(top)) + 16, 0, 31)
    step = np.exp2(e - 24)
    over = np.floor(top / step + 0.5) >= 512
    e = np.where(over, e + 1, e)
    step = np.exp2(e - 24)[..., None]
    q = np.clip(np.floor(v / step + 0.5), 0, 511).astype("u4")
    return (q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | e.astype("u4") << 27).astype("<u4")


def main(place, folder, box, cell, samples, only):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    told = json.loads(Path(place).read_text(encoding="utf8"))
    glows = build(told)
    lo, hi = np.array(box[:3]), np.array(box[3:])
    many = np.ceil((hi - lo) / cell).astype(int)

    def points(a, b):
        return np.stack(np.meshgrid(*[lo[k] + (np.arange(a[k], b[k]) + 0.5) * cell for k in (2, 1, 0)], indexing="ij"), -1)[..., ::-1].astype("f4")

    shut = walled_in(points([0, 0, 0], many).reshape(-1, 3), True).reshape(many[2], many[1], many[0])
    print(f"{many.tolist()} points, {shut.mean() * 100:.0f} % inside things", flush=True)
    bake.gpu()
    folder.mkdir(parents=True, exist_ok=True)
    parts, blob, at = [], [], 0
    for on in sorted({e["on"] for e in told["lights"]} | set(glows)):
        if only and on not in only:
            continue
        mine = [e for e in told["lights"] if e["on"] == on]
        a, b = np.zeros(3, int), many.copy()
        if on not in glows and all("range" in e for e in mine):  # light goes a good way past where a lamp's own ends
            spots = np.array([[e["at"][3], e["at"][7], e["at"][11]] for e in mine])
            far = np.array([e["range"] for e in mine])[:, None] * 1.3 + 5.0
            a = np.clip(np.floor(((spots - far).min(0) - lo) / cell).astype(int), 0, many - 1)
            b = np.clip(np.ceil(((spots + far).max(0) - lo) / cell).astype(int), a + 1, many)
        n3 = (b - a).tolist()
        lamps = [lamp(e) for e in mine]
        ob, wide, n = cards(points(a, b).reshape(-1, 3), 0.002)
        v = np.zeros((n, 3), "f4")
        if mine:
            v += page(ob, wide, n, samples)
        for o in lamps:
            bpy.data.objects.remove(o)
        if on in glows:  # what comes straight from the glass counts too: the game has no lamp for it
            for g in glows[on]:
                g.inputs["Strength"].default_value = 1.0
            v += page(ob, wide, n, samples * 3, True)
            for g in glows[on]:
                g.inputs["Strength"].default_value = 0.0
        v = v.reshape(n3[2], n3[1], n3[0], 6, 3)
        bpy.data.objects.remove(ob)
        v = spread(v, ~shut[a[2] : b[2], a[1] : b[1], a[0] : b[0]])
        lit = v.max((3, 4)) > LEAST * (1 if n3 != many.tolist() else 0.5)
        if not lit.any():
            print(f"{on or '-'}: nothing comes off anything", flush=True)
            continue
        cut = [(int(w.min()), int(w.max()) + 1) for w in np.nonzero(lit)]
        v = v[cut[0][0] : cut[0][1], cut[1][0] : cut[1][1], cut[2][0] : cut[2][1]]
        a = a + np.array([cut[2][0], cut[1][0], cut[0][0]])
        n3 = [cut[2][1] - cut[2][0], cut[1][1] - cut[1][0], cut[0][1] - cut[0][0]]
        # x runs quickest, then y, then z, and the six ways after one another.
        q = packed(v.transpose(3, 0, 1, 2, 4)).tobytes()
        parts.append({"on": on, "from": a.tolist(), "many": n3, "at": at})
        blob.append(q)
        at += len(q) // 4
        print(f"{on or '-'}: {n3}, mean {v.mean():.4f}, most {v.max():.2f}", flush=True)
    (folder / "air.bin").write_bytes(b"".join(blob))
    (folder / "air.json").write_text(json.dumps({"from": lo.tolist(), "cell": cell, "many": many.tolist(), "parts": parts}))
    print(f"wrote {folder / 'air.bin'} {at * 4 / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], Path(a[1]), [float(x) for x in a[2].split(",")], float(a[3]), int(a[4]) if len(a) > 4 else 128, a[5].split(",") if len(a) > 5 else None)
