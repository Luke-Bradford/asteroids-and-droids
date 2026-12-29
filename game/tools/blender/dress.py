"""Give the pieces of an older hall skins of their own, so that they are painted, worn and dirtied by the same shader as the rooms made since.

blender --background --factory-startup --python tools/blender/dress.py -- <pieces.glb> <place.json> <out.blend> <hall>

`place.json` is what dev/tell.gd wrote: which piece stands where. From that it is known from where each can be seen, and what nobody could see is
thrown away. The rest is laid out on pages, finer for what one walks past than for what hangs overhead, and saved for bake.py, which writes the
marks and the pieces. What each old paint is made of now is in halls/dress.json. The light is not worked out here: see place.py.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from pages import lay_out  # noqa: E402
from seen import only_seen  # noqa: E402

DRESS = json.loads((Path(__file__).resolve().parents[2] / "halls/dress.json").read_text(encoding="utf8"))
PAGE = 4096
SETS = {s for h in DRESS["halls"].values() for s in h["sets"]}  # every .glb that is dressed


def table(name):
    """What each old paint of one set of pieces is made of: what everybody shares, then what its hall says, then what it says itself. None: it
    keeps its old paint."""
    out = dict(DRESS["as"])
    for h in DRESS["halls"].values():
        if name in h["sets"]:
            out |= h.get("as", {})
    return out | DRESS["places"].get(name, {}).get("as", {})


FULL = 0.52  # how much of a page is really used, near enough
TURN = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # the game's axes to Blender's


def stand(flat):
    """Where a piece stands, in Blender's axes, for a mesh that is in Blender's axes too."""
    return TURN @ Matrix([flat[0:4], flat[4:8], flat[8:12], (0, 0, 0, 1)]) @ TURN.inverted()


def eyes_for(where, heads, big):
    """Places a head can be, as a piece that stands at each of `where` sees them. A few of its stands are enough. What stands nowhere is
    carried about, or comes later: it can be seen from all round."""
    rnd, out = random.Random(len(where)), []
    for m in where if len(where) <= 3 else rnd.sample(where, 3):
        back, here = m.inverted(), m.translation
        near = sorted(heads, key=lambda e: (e - here).length)
        few, more = (40, 80) if len(where) == 1 and big > 6.0 else (14, 18)  # what is as big as the room is walked about in
        some = near[:few] + rnd.sample(near[few:], min(more, max(0, len(near) - few)))
        out += [back @ e for e in some]
    for k in range(26 if big < 4.0 or not where else 0):  # what is small may be walked round, picked up or knocked over
        a, up = k * 2.399, 1 - (k + 0.5) / 13
        flat, far = math.sqrt(1 - up * up), max(2.0, big * 1.6)
        out.append(Vector((math.cos(a) * flat, math.sin(a) * flat, up)) * far)
    return out


def main(glb, place, out, hall):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    told = json.loads(Path(place).read_text(encoding="utf8"))
    name = Path(glb).stem
    here = {}
    for piece, path, flat, *_ in told["pieces"]:
        if Path(path).stem == name:
            here.setdefault(piece, []).append(stand(flat))
    rule = {"far": [], "leave": []} | DRESS["places"].get(name, {})
    heads = [TURN.to_3x3() @ Vector((x, y, z)) for lo, hi, step in DRESS["halls"][hall]["heads"] for x in _run(lo[0], hi[0], step[0]) for y in _run(lo[1], hi[1], step[1]) for z in _run(lo[2], hi[2], step[2])]
    bpy.ops.import_scene.gltf(filepath=glb, merge_vertices=True)
    for o in list(bpy.data.objects):
        keep = o.type == "MESH" and not any(o.name.startswith(n) for n in rule["leave"]) and o.name in rule.get("only", [o.name])
        if not keep:
            bpy.data.objects.remove(o)
    obs = sorted(bpy.data.objects, key=lambda o: o.name)
    for o in obs:
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        me = o.data
        label = [tuple(c.uv) for c in me.uv_layers[0].data] if me.uv_layers and me.materials.find("mark") >= 0 else None
        for v in list(me.uv_layers):
            me.uv_layers.remove(v)
        me.uv_layers.new(name="mark")
        if label:  # where on the sheet of marks what is written on it lies
            me.uv_layers["mark"].data.foreach_set("uv", [c for uv in label for c in uv])
        me.uv_layers.new(name="page")
        me.color_attributes[0].name = "Color"
        only_seen([o], eyes_for(here.get(o.name, []), heads, max(o.dimensions)), keep=tuple(DRESS["lamps"]), spare=2)
    # Pages: what is far off gets a quarter as many dots, and what one holds in one's hands ten times.
    heap = {"near": [], "far": [], "small": []}
    for o in obs:
        heap["far" if any(o.name.startswith(n) for n in rule["far"]) else "small" if max(o.dimensions) < 2.6 else "near"].append(o)
    for kind, dots in zip(("near", "far", "small"), DRESS["dots"]):
        room, page, k = PAGE * PAGE * FULL / dots**2, [], 0
        for o in [*sorted(heap[kind], key=area, reverse=True), None]:
            if page and (o is None or sum(map(area, page)) + area(o) > room):
                size = min(PAGE, 2 ** math.ceil(math.log2(max(512, dots * math.sqrt(sum(map(area, page)) / FULL)))))
                wide = lay_out(page, size)
                for q in page:
                    q["page"], q["dots"], q["across"] = f"{kind}{k}", size, wide
                page, k = [], k + 1
            if o is not None:
                page.append(o)
    # Each by itself, far from the others, so that none shades another while its corners are looked for.
    x = 0.0
    for o in obs:
        big = max(o.dimensions) + 12.0
        x += big
        o.location = (x, 0, 0)
        x += big
    bpy.context.scene["lit"], bpy.context.scene["lane"] = "[]", [0.0, 100.0]
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, " ".join(sorted({o["page"] for o in obs})), flush=True)


def _run(a, b, step):
    n = max(1, round((b - a) / step) + 1) if step else 1
    return [a + (b - a) * k / max(1, n - 1) for k in range(n)]


def area(o):
    return sum(f.area for f in o.data.polygons)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1:][:4])
