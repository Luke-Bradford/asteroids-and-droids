"""Work out the light in the air of a place, all the way through it, so that whatever is there, or comes there, can be lit by it.

blender --background --factory-startup --python tools/blender/air.py -- <work.blend> <what> <folder> x0,y0,z0,x1,y1,z1 <cell> [samples]

The place, in the game's axes and metres, is filled with points a `cell` apart. At each six tiny cards are held up, facing right, left, up,
down, aft and fore, and Cycles says how bright a white one would be. A surface that looks some way between takes its share of three of them.
`what` is as in bake.py: lamps (what comes off everything else, for the game's lamps are real), stair or fire (all of it).
A place may say in `sun` that its stair is the sun: then what comes off everything else in the light of that.
Writes <folder>/air_<what>.bin (half floats, red green blue one, the six ways one after another along z) and <folder>/air.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import bake  # noqa: E402

WAYS = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], "f4")


def to_blender(p):
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def cards(spots, size):
    """A card at every spot for every way, each with a dot of its own on a page."""
    n = len(spots) * 6
    wide = int(np.ceil(np.sqrt(n)))
    mid = np.repeat(spots, 6, 0) + np.tile(WAYS, (len(spots), 1)) * size
    a = np.tile(np.array([(0, 1, 0), (0, 0, 1), (0, 0, 1), (1, 0, 0), (1, 0, 0), (0, 1, 0)], "f4"), (len(spots), 1))
    b = np.cross(np.tile(WAYS, (len(spots), 1)), a)
    co = np.stack([mid + (-a - b) * size, mid + (a - b) * size, mid + (a + b) * size, mid + (b - a) * size], 1).reshape(-1, 3)
    me = bpy.data.meshes.new("cards")
    me.vertices.add(n * 4)
    me.vertices.foreach_set("co", to_blender(co).ravel())
    me.loops.add(n * 4)
    me.loops.foreach_set("vertex_index", np.arange(n * 4))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(n) * 4)
    me.update(calc_edges=True)
    uv = me.uv_layers.new(name="page")
    x, y = np.arange(n) % wide, np.arange(n) // wide
    corner = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], "f4")
    uv.data.foreach_set("uv", ((np.stack([x, y], -1)[:, None] + corner) / wide).ravel().astype("f4"))
    ob = bpy.data.objects.new("cards", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_shadow = ob.visible_volume_scatter = False
    return ob, wide, n


def walled_in(spots, outdoors=False):
    """Which spots are inside something: there, most ways one looks one sees the back of a face. `outdoors`: and which are outside a hall that
    stands in the open, where one sees the back of its wall and otherwise mostly nothing."""
    verts, faces = [], []
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name != "cards":
            base = len(verts)
            verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
            faces += [[base + i for i in f.vertices] for f in ob.data.polygons]
    tree = BVHTree.FromPolygons(verts, faces)
    ways = [Vector(w).normalized() for w in ((1, 0.1, 0.05), (-1, 0.05, 0.1), (0.1, 1, 0.05), (0.05, -1, 0.1), (0.1, 0.05, 1), (0.05, 0.1, -1))]
    out = np.zeros(len(spots), bool)
    for k, p in enumerate(to_blender(spots).tolist()):
        back = none = 0
        for w in ways:
            hit = tree.ray_cast(p, w)
            none += hit[0] is None
            back += hit[0] is not None and hit[1].dot(w) > 0
        out[k] = back >= 3 or (outdoors and back >= 1 and back + none >= 4)
    return out


def around(v):
    """The sum of each cell's six neighbours; `v` runs z, y, x and whatever else."""
    out = np.zeros_like(v)
    for ax in range(3):
        a, b = [slice(None)] * v.ndim, [slice(None)] * v.ndim
        a[ax], b[ax] = slice(1, None), slice(None, -1)
        out[tuple(b)] += v[tuple(a)]
        out[tuple(a)] += v[tuple(b)]
    return out


def main(what, folder, box, cell, samples):
    s = bpy.context.scene
    lo, hi = np.array(box[:3]), np.array(box[3:])
    many = np.ceil((hi - lo) / cell).astype(int)
    nx, ny, nz = many.tolist()
    grid = np.stack(np.meshgrid(*[lo[k] + (np.arange(many[k]) + 0.5) * cell for k in (2, 1, 0)], indexing="ij"), -1)[..., ::-1].reshape(-1, 3).astype("f4")
    shut = walled_in(grid).reshape(nz, ny, nx)
    bake.gpu()
    bake.paint_light(what)
    sun = s.get("sun")  # which way it shines, how strongly, and its colour; what moves is told where it is out of its way
    if what == "stair" and sun:
        for o in bpy.data.objects:
            o.matrix_world.translation += Vector(o.get("aside", (0, 0, 0)))
        l = bpy.data.lights.new("sun", "SUN")
        l.energy, l.color, l.angle = sun[3], sun[4:7], 0.004
        o = bpy.data.objects.new("sun", l)
        s.collection.objects.link(o)
        o.rotation_mode, o.rotation_quaternion = "QUATERNION", Vector(sun[:3]).to_track_quat("-Z", "Y")
    elif what == "stair":
        bake.hatch()
    for o in bake.lift_marks([o for o in bpy.data.objects if o.type == "MESH"]):
        o.hide_render = True
    ob, wide, n = cards(grid, 0.002)
    img = bpy.data.images.new("air", wide, wide, alpha=False, float_buffer=True, is_data=True)
    m = bpy.data.materials.new("air")
    nodes, link, out = bake.blank(m)
    link.new(nodes.new("ShaderNodeBsdfDiffuse").outputs[0], out.inputs["Surface"])
    t = nodes.new("ShaderNodeTexImage")
    t.image = img
    nodes.active = t
    ob.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    s.cycles.samples = samples
    b = s.render.bake
    b.margin, b.use_pass_direct, b.use_pass_indirect, b.use_pass_color, b.use_clear = 0, what != "lamps" and not sun, True, False, True  # the sun itself is the game's
    bpy.ops.object.bake(type="DIFFUSE")
    px = np.empty(wide * wide * 4, "f4")
    img.pixels.foreach_get(px)
    v = px.reshape(-1, 4)[:n, :3].reshape(nz, ny, nx, 6, 3)
    # Inside things there is no light, and it must not creep out through their faces: what is next to them goes on into them.
    good = (~shut).astype("f4")[..., None]
    v = v * good[..., None]
    for _ in range(max(many)):
        if good.all():
            break
        near = around(good)
        more = (good == 0) & (near > 0)
        v = np.where(more[..., None], around(v) / np.maximum(near, 1)[..., None], v)
        good = np.where(more, 1.0, good)
    v = (v * 2 + around(v) / np.maximum(around(np.ones_like(v)), 1) * 2) / 4  # and the grain of it smoothed a little
    # x runs quickest, then y, then z, and the six ways after one another.
    v = np.concatenate([v.transpose(3, 0, 1, 2, 4).reshape(6 * nz, ny, nx, 3), np.ones((6 * nz, ny, nx, 1), "f4")], -1).astype("<f2")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"air_{what}.bin").write_bytes(v.tobytes())
    (folder / "air.json").write_text(json.dumps({"from": lo.tolist(), "cell": cell, "many": many.tolist()}))
    print(f"wrote {folder / f'air_{what}.bin'}: {nx} x {ny} x {nz}, {shut.mean() * 100:.0f} % inside things, mean {v[..., :3].mean():.4f}", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.open_mainfile(filepath=a[0])
    main(a[1], Path(a[2]), [float(x) for x in a[3].split(",")], float(a[4]), int(a[5]) if len(a) > 5 else 256)
