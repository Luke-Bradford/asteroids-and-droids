"""The plates, the deck and the machines of the *Harrow*'s deck side, made plain enough to be seen from afar.

Close to, her side by the deck is made of the game's own pieces (assets/models: rock_side, crew_lock, intake, reel, heart, tender). From further
off she is drawn whole, and that part of her must be the same wall: so it is made here out of the same pieces, standing where the game says they
do (harrow_near.json, from dev/harrow_near.gd), without what is too small to see from there and with what is flat made of fewer corners.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

from hullkit import SMALL

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent.parent / "assets" / "models"
#: What each stuff of theirs is called on her. mill/mill_rock.gd paints the near ones by the same table (PAINTED).
STUFF = {"hull": "works", "liner_dark": "door", "frame": "frame", "iron": "guts", "pipe": "pipe", "line": "ochre", "oxide": "girder", "deck": "tread_dark", "steel": "steel", "edge": "steel", "rubber": "rubber", "cable": "rubber",
         "motor": "door", "shadow": "dark", "wet": "dark", "seam": "dark", "ember": "dark", "shell_dark": "dark", "grinder": "ochre", "red": "signal", "accent": "signal", "copper": "copper", "bone": "crew", "ceramic": "crew", "rope": "rope",
         "window": "glass", "lens": "glass", "beam": "frame", "lamp": "dead", "heart": "dead"}
#: And what is walked on, which is scuffed darker.
TRODDEN = {**STUFF, "hull": "tread", "oxide": "tread", "deck": "tread_dark"}
SEEN, LONG = 0.30, 1.2  # metres: how wide a part must be, or how long if it is thinner, to be worth drawing
APART = 1.7  # and how far apart two corners may be, for lamplight is kept at the corners
_made = {}


def _islands(bm):
    bm.faces.index_update()
    bm.faces.ensure_lookup_table()
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        todo, isle = [f], []
        seen.add(f.index)
        while todo:
            g = todo.pop()
            isle.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        todo.append(h)
        yield isle


def _plain(ob, keep, wall, stuff, deck=False):
    """One piece, in its own space and Blender's axes: corners, faces, and what each face is made of."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    names = [m.name.split(".")[0] for m in ob.data.materials]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    small = []
    for isle in _islands(bm):
        at = [v.co for f in isle for v in f.verts]
        d = sorted(max(p[i] for p in at) - min(p[i] for p in at) for i in range(3))
        if not (d[1] > SEEN or (d[1] > 0.12 and d[2] > LONG)):
            small += isle
    # Whatever looks back at the ship is never seen. A wall stands with its own back to -y there: +z of the game's piece looks out.
    if wall:
        gone = set(small)
        small += [f for f in bm.faces if f not in gone and f.normal.y > 0.8]
    # A deck is one strip from as far off as this: plates, bars and joints would only be thinned to a few cracks, as if it were paved.
    strip = None
    if deck:
        flat = []
        for isle in _islands(bm):
            if names[isle[0].material_index] != "line" and all(-0.16 < v.co.z < 0.05 for f in isle for v in f.verts):
                flat += isle
        xs, ys = [v.co.x for f in flat for v in f.verts], [v.co.y for f in flat for v in f.verts]
        strip = min(xs), max(xs), min(ys), max(ys)
        small = list(set(small) | set(flat))
    bmesh.ops.delete(bm, geom=small, context="FACES")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(9), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    me = bpy.data.meshes.new("plain")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("plain", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("fewer", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = keep, True
    bm = bmesh.new()
    bm.from_object(o, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(o)
    if strip:
        x0, x1, y0, y1 = strip
        for a, b, mat in ((y0, y0 + 0.16, "steel"), (y0 + 0.16, y1 - 0.16, "deck"), (y1 - 0.16, y1, "steel")):
            n = max(1, round((x1 - x0) / 2))
            for k in range(n):
                p, q = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
                for z, way in ((0.0, 1), (-0.10, -1)):
                    bm.faces.new([bm.verts.new((u, v, z)) for u, v in ((p, a), (q, a), (q, b), (p, b))][::way]).material_index = names.index(mat)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(4):
        long = [e for e in bm.edges if e.calc_length() > APART * 1.35]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    v = [p.co.copy() for p in bm.verts]
    f = [(tuple(p.index for p in q.verts), stuff[names[q.material_index]]) for q in bm.faces]
    bm.free()
    return v, f


def _piece(what, keep):
    if what not in _made:
        glb = next(p.name for p in MODELS.iterdir() if what.startswith(p.name + "_"))
        name = what[len(glb) + 1:]
        had = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(MODELS / glb / f"{glb}.glb"))
        new = [o for o in bpy.data.objects if o not in had]
        ob = next(o for o in new if o.name.split(".")[0] == name)
        _made[what] = _plain(ob, keep, "HullOut" in what, TRODDEN if "Apron" in what else STUFF, "Apron" in what and "End" not in what)
        for o in new:
            bpy.data.objects.remove(o)
        for m in list(bpy.data.materials):
            if not m.users:
                bpy.data.materials.remove(m)
    return _made[what]


def stand(ship, which, keep, skip=()):
    """Put all of one list where they stand."""
    count = defaultdict(int)
    for what, *t in json.loads((HERE / "harrow_near.json").read_text())[which]:
        if what in skip:
            continue
        v, f = _piece(what, keep)
        x, y, z, o = [Vector(q) for q in t]
        turn = Matrix((x, y, z)).transposed()
        # From Blender's axes back to the game's, and then to her place for it.
        at = [turn @ Vector((p.x, p.z, -p.y)) + o for p in v]
        mirrored = turn.determinant() < 0
        for stuff in sorted({m for _, m in f}):
            ship.put(at, [q[::-1] if mirrored else q for q, m in f if m == stuff], stuff, SMALL, None, False)
        count[what] += len(f)
    print("line near", which, sum(count.values()), dict(count))
