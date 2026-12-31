"""The floor of the commons, its windows, the seats under them, and what stands about to sit on and to eat at.

blender --background --factory-startup --python tools/blender/commons_deck.py -- <work.blend>

THE FLOOR. Forty people walked on it in socks. HOW IT IS MADE: a mineral mix, trowelled on to the steel wet, in bays between bronze strips, ground
flat when it was hard, and sealed. That is an old way to cover a ship's deck: magnesia and sawdust from the first years of the twentieth century, a
polymer cement on a primer now, 6 to 12 mm of it. It does not burn, and it is warm to a foot. WHAT HOLDS IT: it sticks; the strips are there so that
it shrinks where it was told to. (Strips are how such floors are laid ashore. No ship is known to have had them: that much is made up.) WHY NOT CARPET:
"Carpet held the damp. The first garden leaked." WHAT TOUCHES IT: feet, on six ways, tools/commons_plan.py; the sun, which has bleached every window's
shape into it; a rug that is gone and a table that is gone. WHAT WAS MENDED: steel works, so it cracked along the frames under it, and was filled out of
another tin; beside the garden the water got under it, and there it lifted. What of this a page would have to say is in kit/skin_commons.gdshader.
Lids are trays filled with the same mix, so of most one sees two thin lines and two holes for a key. One was lost, and is steel.

THE WINDOWS. HOW THEY ARE MADE: three panes, each with air between it and the next. Outside the grit pane, which is there to be hit and is; in the
middle the one that holds the air in, as thick as a hand; inside the hand pane, which is there to be leant on, wiped and scratched. WHAT HOLDS THEM: a frame that goes
back a hand's depth in three steps, a gasket on each; the outer two were put in from outside. The hand pane sits in clips that turn, so that anybody could take it
out to clean behind it. WHAT TOUCHES THEM: foreheads and hands, on the best one. WHAT WAS MENDED: one hand pane is gone, taken out with care, and its clips
are turned back as they were.

THE SEATS. Bent tube, and sheet with its edge turned over, so that it does not cut; cloth with a seam and a sag. They stand in cast shoes that let
go of the floor at a quarter turn. One pad of one couch was made anew, out of what there was.

FIXED, and counted on elsewhere to the centimetre:
  y = 0 is what is walked on, a plain box in mill/mill_solid.gd with a hole for the stair. Nothing here that a foot could meet stands over 4 mm of it.
  Floor, FloorB, FloorOpen are 5 m of the room each, their nought in the middle of the bay; Commons._kind says which stands where. The way down is
  FloorOpen's, x 6.6 to 8.8, the whole bay. DeckOnce is in the room's own place, z aft from the way in, and there is one of it.
  The lines of light at x = -9 and 9 and which of their lengths burn: tools/blender/place.py has them in the room's light.
  Window: what is glass of it lies between HEAD and FOOT up the vault and HALF to either side; the sun comes in by what the outermost step leaves
  open, and tools/commons_plan.py bleaches that shape. vault.py's ShellWindow leaves the hole.
  Sill: MillSolid.like gives it the shape it is drawn in, and folk and the creature go by that: 0.47 m high, its front at x = -12.77. Couch and Table are loose
  (mill/mill_map.gd, ITEMS): 3.2 m by 1.1, and 1.28 across; 0.75 m high; what is solid of them is the hull round what is drawn here.
  The garden's rim, the creepers, the weld, the wreck and the wall are other files'.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from commons import BAY, LONG, on  # noqa: E402
from fit import Raw, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bend, bezel, curve, loft, moved, pierced, rounded, skin, up  # noqa: E402
from quarters import anodised, catch, cushion, folded, known, panel, round_about  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import at, start  # noqa: E402
from vault import FOOT, HALF, HEAD, eyes, frame, sheet_of, stand_ins  # noqa: E402

PAGES = {
    "deck": (2048, ["Floor", "FloorB", "FloorOpen", "DeckOnce"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's

LINE = 9.0            # the lines of light
WAY = (6.6, 8.8)      # the way down
SINK = 0.060          # what lies under the grilles
OLD = [(-9.1, 16.8), (7.3, 17.4), (-9.0, 33.2), (7.2, 35.3)]  # where couches stood once, as tools/commons_plan.py has it
SHOES = [(x, z) for x in (-0.30, 0.28) for z in (-1.05, 1.05)]


def bays(*ks):
    return [at(0, 0, (k + 0.5) * BAY) for k in ks]


# --- the floor --------------------------------------------------------------------------------------------------------------------------------

def flat(p, mat, outline, holes, y=0.0, small=0.03):
    """A flat piece of floor with holes in it, one face thick. `small`: how much of its due it gets of the page, which it does not read."""
    tmp, loops, slot = bmesh.new(), [], p._slot(mat)
    for line in (outline, *holes):
        vs = [tmp.verts.new((x, z, 0)) for x, z in line]
        loops += [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=False, edges=loops, normal=(0, 0, 1))
    got = {v: p.bm.verts.new((v.co.x, y, v.co.y)) for v in tmp.verts}
    for f in tmp.faces:
        q = p.bm.faces.new([got[v] for v in f.verts])
        q.material_index, q.smooth = slot, True
        p.lay(q, [(v.co.x * small, v.co.y * small) for v in f.verts])
        p.inward.append((q, q.calc_center_median() + Vector((0, 9, 0))))
    tmp.free()


def oblong(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def grille(p, x, z, a, b):
    """Where warm air comes up along the windows, to keep them dry: a frame let in flush, and bars across it."""
    for u, v, m, n in ((a / 2, 0, 0.003, b), (-a / 2, 0, 0.003, b), (0, b / 2, a, 0.003), (0, -b / 2, a, 0.003)):
        p.box("shadow", at(x + u, -SINK / 2 - 0.012, z + v), (m, SINK - 0.012, n), 0)
    bezel(p, "alu", up(x, -0.011, z), (a, b, 0.006), (a - 0.022, b - 0.022, 0.003), 0.012, 0.0015, n=2)
    n = round((b - 0.03) / 0.028)
    for k in range(n):
        p.box("alu", at(x, -0.005, z - (b - 0.03) / 2 + (k + 0.5) * (b - 0.03) / n), (a - 0.022, 0.010, 0.007), 0)
    for k in (-1, 1):
        p.box("alu", at(x + k * 0.045, -0.011, z), (0.004, 0.006, b - 0.03), 0)


def light_line(p, x, seed, s):
    """A line of light let into the floor, in lengths, in a drawn section with a flange to tread on that the mix was ground flush to. A length here and there has gone."""
    L = BAY
    for u in (-1, 1):
        p.box("crew_tread", at(x + u * 0.092, -0.0033, 0), (0.084, 0.0086, L), 0.0015, "crew_tread")
        p.box("crew_slate", at(x + u * 0.052, -0.015, 0), (0.004, 0.022, L), 0)
        for k in range(9):
            p.lathe("steel", at(x + u * 0.103, 0.0008, (k - 4) * L / 9), [(0.0115, 0.0), (0.0098, 0.0012), (0.0050, 0.0012), (0.0050, 0.0002), (0, 0.0002)], 10)
    p.box("crew_slate", at(x, -0.021, 0), (0.108, 0.004, L), 0)
    for k in range(4):  # each length: a lens sunk below the tread, bars across it for heels, and a cap where the next begins
        z = (k - 1.5) * L / 4
        p.box("strip" if s < 0 and (seed, k) not in ((4, 0), (6, 2)) or (seed, s, k) in ((4, 1, 1), (4, 1, 2)) else "strip_dead", at(x, -0.0135, z), (0.070, 0.0090, L / 4 - 0.150), 0.002)
        for j in range(-1, 2):  # as wide as a thumb: thinner ones come and go as one walks
            p.box("crew_tread", at(x, -0.0030, z + j * 0.290), (0.099, 0.0070, 0.024), 0.0015, "crew_tread")
        for u in (-1, 1):  # down either side of the lens, what a broom never got out: deepest in the corners
            long = L / 4 - 0.165
            rows = [[Vector((x + u * a, -0.0186 + h * (0.35 + 0.65 * noise.noise(Vector((z * 3 + t * 9, u * 5 + seed, s))) ** 2 * 2.2 + 0.5 * abs(2 * t - 1) ** 6), z + (t - 0.5) * long)) for a, h in ((0.0300, 0.0050), (0.0400, 0.0062), (0.0498, 0.0125))] for t in [k_ / 22 for k_ in range(23)]]
            slot, vs = p._slot("dust"), [[p.bm.verts.new(v) for v in row] for row in rows]
            for m_, n_ in zip(vs, vs[1:]):
                for i in (0, 1):
                    f = p.bm.faces.new((m_[i], m_[i + 1], n_[i + 1], n_[i]))
                    f.material_index, f.smooth = slot, True
                    p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
        p.box("crew_tread", at(x, -0.0033, z + L / 8), (0.0985, 0.0086, 0.165), 0.0015, "crew_tread")
        for j in (-1, 1):
            p.lathe("steel", at(x, 0.0008, z + L / 8 + j * 0.056), [(0.0115, 0.0), (0.0098, 0.0012), (0.0050, 0.0012), (0.0050, 0.0002), (0, 0.0002)], 10)


def floor(name, seed, way=None):
    """Five metres of it. `way`: from where to where it is left out, for a way down."""
    p, L = Raw(name), BAY
    side = LINE + 0.1365
    spans = [(-13.98, -side), (-LINE * 2 + side, LINE * 2 - side), (side, 13.98)]
    if way:
        spans[1:2] = [(spans[1][0], way[0] - 0.026), (way[1] + 0.026, spans[1][1])]
    warm = [(-12.49, -1.05, 0.22, 1.60), (-12.49, 1.05, 0.22, 1.60)]
    for a, b in spans:
        flat(p, "co_floor", oblong(a, b, -L / 2, L / 2), [oblong(x - w / 2, x + w / 2, z - h / 2, z + h / 2) for x, z, w, h in warm if a < x < b])
    for g in warm:
        grille(p, *g)
    for a, b in [(-14.0, 14.0)] if way is None else [(-14.0, way[0]), (way[1], 14.0)]:  # the dark under it
        p.box("shadow", at((a + b) / 2, -SINK - 0.07, 0), (b - a, 0.14, L), 0)
    if way:  # a lip of steel round the hole
        for x in way:
            p.box("steel", at(x, -0.10, 0), (0.05, 0.21, L), 0.004, "steel")
        for z in (-L / 2, L / 2):
            p.box("steel", at(sum(way) / 2, -0.10, z), (way[1] - way[0], 0.21, 0.05), 0.004, "steel")
    for s in (-1, 1):
        light_line(p, s * LINE, seed, s)
    return p.done()


def socket(p, x, z, turn=0.0):
    """What a shoe locks into: a bronze cup let in flush, with a bar across the bottom of it."""
    p.lathe("crew_bronze", at(x, 0, z), [(0.0270, 0.0002), (0.0262, 0.0012), (0.0200, 0.0012), (0.0190, 0.0004)], 16)
    p.lathe("shadow", at(x, 0, z), [(0.0195, 0.0005), (0, 0.0006)], 16)
    p.box("crew_bronze", at(x, 0.0008, z, turn), (0.034, 0.0006, 0.0060), 0)


def once():
    """What there is one of: a socket for every foot that ever stood somewhere else, and the lid that was lost and made good in steel."""
    p = Raw("DeckOnce")
    for k, (x, z) in enumerate(OLD):
        for j, (a, b) in enumerate(SHOES):
            socket(p, x + (a if x < 0 else -a), z + b, (12, -8, 90, 0)[(k + j) % 4])
    x, z, a, b = 10.35, 13.15, 0.70, 0.50
    bezel(p, "alu", up(x, -0.004, z), (a, b, 0.006), (a - 0.030, b - 0.030, 0.004), 0.0062, 0.0015, n=2)
    p.box("co_tread", at(x, -0.0035, z), (a - 0.036, 0.010, b - 0.036), 0.0008, "co_tread")
    for s in (-1, 1):
        c = at(x + s * (a / 2 - 0.12), 0.0016, z)
        p.lathe("shadow", c, [(0.030, 0.0003), (0, 0.0005)], 16)
        p.pipe("steel", [c @ Vector((0.023 * math.cos(math.tau * k / 14), 0.0013, 0.023 * math.sin(math.tau * k / 14))) for k in range(15)], 0.0030, 0, 6)
    mark(p, up(x, 0.0021, z), "stay", 0.055)
    return p.done()


STANDS = {
    "Floor": bays(0, 2, 4, 6, 9), "FloorB": bays(1, 3, 5, 7), "FloorOpen": bays(8), "DeckOnce": [at()],
}
ROUND = ()  # seen from every side, and carried about
KEEP = ("strip", "mark", "sun_stop", "co_floor")


def draw():
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/vault.json").read_text()).items()})
    floor("Floor", 3), floor("FloorB", 4), floor("FloorOpen", 6, WAY), once()
    anodised()


def main(out):
    draw()
    put, obs = shapes.TO_BLENDER, {n: bpy.data.objects[n] for n in STANDS}
    for ob in obs.values():  # weigh the normals before anything is thrown away
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier="wn")
        ob.select_set(False)
    for name, places in STANDS.items():
        for k, where in enumerate(places):
            ob = obs[name]
            if k:
                ob = bpy.data.objects.new(name + "Copy", ob.data)
                bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = put @ where @ put.inverted()
    known(obs.values())
    bpy.context.view_layer.update()
    for ob in obs.values():
        fit.settle_marks([ob])
    for name in ROUND:
        only_seen([obs[name]], round_about(obs[name]), keep=KEEP, backs=False)
    stand_ins()
    bpy.context.view_layer.update()
    only_seen([obs[n] for n in obs if n not in ROUND], eyes(), keep=KEEP, also=[o for o in bpy.data.objects if o.type == "MESH" and "Copy" in o.name], backs=False)
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=2.5)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
