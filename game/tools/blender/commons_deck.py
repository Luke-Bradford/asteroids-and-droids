"""The floor of the commons, its windows, the seats under them, and what stands about to sit on and to eat at.

blender --background --factory-startup --python tools/blender/commons_deck.py -- <work.blend>

THE FLOOR. Forty people walked on it in socks. HOW IT IS MADE: pans of folded steel, an arm's length and a bit across, set on the frames and screwed down at their
corners; and in each a mineral mix with crushed stone in it, trowelled flush, ground flat when it was hard, and sealed. Pans filled with a cement mix are how raised floors
are made ashore; the mix is an old way to cover a ship's deck: magnesia and sawdust from the first years of the twentieth century, a polymer cement now. It does not burn,
and it is warm to a foot. WHAT HOLDS IT: the rim it was poured into. A pan comes up by two keys, so that one can get at what lies under it. (That a ship had such pans is made up.) WHY NOT CARPET:
"Carpet held the damp. The first garden leaked." WHAT TOUCHES IT: feet, on six ways, tools/commons_plan.py; the sun, which has bleached every window's
shape into it; a rug that is gone and a table that is gone. WHAT WAS MENDED: steel works, so it cracked at the corners of its pans; a few were poured again,
and some had only a studded plate put in; beside the garden the water got under it, and there it lifted. What of this a page would have to say is in kit/skin_commons.gdshader.
WHAT IS LET INTO IT: a way of studded tile, where everybody went, from the lock round the garden to the galley and to the homes' door; a drain beside the garden;
and five steel lids, for the great plant lies right under this deck and its feeders, its cold water and the drain's trap have to be got at.

THE WINDOWS. HOW THEY ARE MADE: three panes, each with air between it and the next. Outside the grit pane, which is there to be hit and is; in the
middle the one that holds the air in, as thick as a hand; inside the hand pane, which is there to be leant on, wiped and scratched. WHAT HOLDS THEM: a frame that goes
back a hand's depth in three steps, a gasket on each; the outer two were put in from outside. The hand pane sits in clips that turn, so that anybody could take it
out to clean behind it. WHAT TOUCHES THEM: foreheads and hands, on the best one. WHAT WAS MENDED: one hand pane is gone, taken out with care, and its clips
are turned back as they were.

THE SEATS. Bent tube, and sheet with its edge turned over, so that it does not cut; cloth with a seam and a sag. They stand in cast shoes that let
go of the floor at a quarter turn. One pad of one couch was made anew, out of what there was.

FIXED, and counted on elsewhere to the centimetre:
  y = 0 is what is walked on, a plain box in mill/mill_solid.gd with a hole for the stair. Nothing here that a foot could meet stands over 2 mm of it.
  Floor, FloorB, FloorOpen are 5 m of the room each, their nought in the middle of the bay; Commons._kind says which stands where. The way down is
  FloorOpen's, x 6.6 to 8.8, the whole bay. FloorMix, the mix and its lids, is in the room's own place, z aft from the way in, and there is one of it.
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
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from commons import BAY, LONG, on  # noqa: E402
from fit import Raw, mark  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bend, bezel, loft, moved, pierced, rounded, skin, up  # noqa: E402
from quarters import anodised, catch, known, round_about  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import at, start  # noqa: E402
from vault import FOOT, HALF, HEAD, eyes, frame, stand_ins  # noqa: E402

PAGES = {
    "deck": (2048, ["Floor", "FloorB", "FloorOpen", "FloorMix", "WayRail"]),
    "window": (2048, ["Window", "HandPane", "HandPaneB", "Blind", "BlindB"]),
    "seats": (4096, ["Sill", "SillB", "SillC", "Couch", "CouchB", "CouchC", "Table", "TableB"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's

LINE = 9.0            # the lines of light
WAY = (6.6, 8.8)      # the way down
DOWN = 8              # and the bay it is in
SINK = 0.060          # what lies under the grilles
WARM = [(-12.49, -1.05, 0.22, 1.60), (-12.49, 1.05, 0.22, 1.60)]  # those: x, z in the bay, how wide, how long
# Lids over what has to be got at under this deck: x, z, how wide and long, and how the last one down there put it back: turned, tilted, shifted, what it says.
# The wheel room's feeders where they come in from the lock; the valve between the garden's drain and the tank; the trap of that drain, which ran over;
# the bearings' cold water, where it goes down beside the stair; and the galley's waste.
LIDS = [(-2.532, 6.10, 0.90, 0.70, 0, 0, (0, 0), ""), (-2.532, 14.55, 0.80, 0.62, 0.32, 0.07, (0.0025, -0.0020), ""), (-6.98, 29.10, 0.70, 0.70, 90, 0, (0.001, 0), ""),
        (5.063, 34.60, 0.90, 0.70, 0, 0, (0, 0.001), ""), (10.35, 13.15, 0.70, 0.50, 0, 0, (0, 0), "stay")]
OLD = [(-9.1, 16.8), (7.3, 17.4), (-9.0, 33.2), (7.2, 35.3)]  # where couches stood once, as tools/commons_plan.py has it
SHOES = [(x, z) for x in (-0.30, 0.30) for z in (-1.528, 0.0, 1.528)]  # of a couch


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
    for g in WARM:
        grille(p, *g)
    for a, b in [(-14.0, 14.0)] if way is None else [(-14.0, way[0]), (way[1], 14.0)]:  # the dark under it
        flat(p, "shadow", oblong(a, b, -L / 2, L / 2), [], -SINK)
    if way:  # a lip of steel round the hole
        for x in way:
            p.box("steel", at(x, -0.10, 0), (0.05, 0.21, L), 0.004, "steel")
        for z in (-L / 2, L / 2):
            p.box("steel", at(sum(way) / 2, -0.10, z), (way[1] - way[0], 0.21, 0.05), 0.004, "steel")
    for s in (-1, 1):
        light_line(p, s * LINE, seed, s)
    return p.done()


def mix(p):
    """The mix itself, all of it, in the room's own place: it is cut round what is let into it, and no two bays have the same let into them."""
    side, L = LINE + 0.1365, BAY
    for k in range(round(LONG / L)):
        spans = [(-13.98, -side), (-LINE * 2 + side, LINE * 2 - side), (side, 13.98)]
        if k == DOWN:
            spans[1:2] = [(spans[1][0], WAY[0] - 0.026), (WAY[1] + 0.026, spans[1][1])]
        cuts = [oblong(x - w / 2, x + w / 2, (k + 0.5) * L + z - h / 2, (k + 0.5) * L + z + h / 2) for x, z, w, h in WARM]
        cuts += [moved(rounded(w - 0.004, h - 0.004, 0.058, 5), x, z) for x, z, w, h, *_ in LIDS if k * L < z < (k + 1) * L]
        for a, b in spans:
            flat(p, "co_floor", oblong(a, b, k * L, (k + 1) * L), [c for c in cuts if a < c[0][0] < b], small=0.008)


def lid(p, x, z, a, b, turn, tilt, off, says):
    """Down to the plant, for a man with a key: an angle let in flush, and in it a plate with its corners round, eight countersunk screws, and two rings that lie in
    cups until somebody hooks a finger under one. `turn`, `tilt`, `off`: how it was put back by whoever was last down there."""
    bezel(p, "alu", up(x, -0.0090, z), (a, b, 0.060), (a - 0.030, b - 0.030, 0.045), 0.0095, 0.0012, n=5)
    p.box("shadow", at(x, -0.030, z), (a - 0.02, 0.002, b - 0.02), 0)
    w = at(x + off[0], 0.0004 + abs(math.sin(math.radians(tilt))) * a / 2, z + off[1], turn, 0, tilt)
    m, n, cup = a - 0.038, b - 0.038, 0.040
    rings = [s * (m / 2 - 0.115) for s in (-1, 1)]
    pierced(p, "co_tread", w @ up(0, -0.0040), rounded(m, n, 0.042, 5), [moved(rounded(cup * 2, cup * 2, cup, 5), c, 0) for c in rings], 0.008, 0.0010, "co_tread")
    for c in rings:
        p.lathe("co_cast", w @ at(c, 0, 0), [(cup + 0.0055, 0.0001), (cup + 0.0045, 0.0009), (cup - 0.0010, 0.0009), (cup - 0.0045, -0.0090), (cup - 0.0120, -0.0130), (0, -0.0135)], 24)
        s = 1 if c > 0 else -1
        p.box("co_cast", w @ at(c + s * 0.0290, -0.0070, 0), (0.0110, 0.0090, 0.0170), 0.0020, "co_cast")  # the eye it turns in
        p.pipe("steel", [w @ Vector((c + 0.0030 * s + 0.0265 * math.cos(math.tau * k / 24), -0.0052, 0.0265 * math.sin(math.tau * k / 24))) for k in range(25)], 0.0034, 0, 8)
    for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)):
        c = w @ at(i * (m / 2 - 0.026), 0, j * (n / 2 - 0.026), 40 * i + 25 * j)
        p.lathe("shadow", c, [(0.0106, 0.0000), (0.0100, 0.0002), (0, 0.0002)], 12)
        p.lathe("steel", c, [(0.0092, 0.0002), (0.0086, 0.0005), (0.0040, 0.0005), (0.0038, 0.0003), (0, 0.0003)], 12)
    if says:
        mark(p, w @ up(0, 0.0010), says, 0.055)


def socket(p, x, z, turn=0.0):
    """What a shoe locks into: a bronze cup let in flush, with a bar across the bottom of it."""
    p.lathe("crew_bronze", at(x, 0, z), [(0.0270, 0.0002), (0.0262, 0.0012), (0.0200, 0.0012), (0.0190, 0.0004)], 16)
    p.lathe("shadow", at(x, 0, z), [(0.0195, 0.0005), (0, 0.0006)], 16)
    p.box("crew_bronze", at(x, 0.0008, z, turn), (0.034, 0.0006, 0.0060), 0)


def once():
    """What there is one of: the mix, the lids in it, and a socket for every foot that ever stood somewhere else."""
    p = Raw("FloorMix")
    mix(p)
    for one in LIDS:
        lid(p, *one)
    for k, (x, z) in enumerate(OLD):
        for j, (a, b) in enumerate(SHOES):
            socket(p, x + (a if x < 0 else -a), z + b, (12, -8, 90, 0)[(k + j) % 4])
    return p.done()


# --- the windows ------------------------------------------------------------------------------------------------------------------------------

MIDDLE, TALL = (HEAD + FOOT) / 2, FOOT - HEAD
WIDTH = HALF * 2 - 0.30
PANES = [(-TALL / 2 + 0.16, 4.10), (-TALL / 2 + 4.42, 4.10), (-TALL / 2 + 8.68, TALL - 8.84)]  # where each of the three begins, and how tall; the last is the lowest
FRONT, MIDST, OUTER = 0.030, -0.025, -0.060  # how much wider to every side the hole in each step is than what was cut for the pane
HAND, HOLDS, GRIT = 0.0705, -0.0190, -0.1020  # how far in from the vault each pane lies


def hole(k, more, r=0.20):
    a, h = PANES[k]
    return moved(rounded(h + more * 2, WIDTH + more * 2, r + more, 6), a + h / 2, 0)


def lay(p, draw, every=0.30):
    """What is drawn flat, x along the vault and y aft, laid on it."""
    bend(p, draw, lambda v: on(MIDDLE + v.x, v.z, v.y), every, True)


def pane(p, mat, k, more, d):
    """A pane, one face thick, looking in. Its first UVs say where on it one is, in metres: aft from its middle, and up from its foot, ten on for every one."""
    a, h = PANES[k]
    s0, s1, w, r, slot = MIDDLE + a - more, MIDDLE + a + h + more, WIDTH / 2 + more, 0.20 + more, p._slot(mat)
    ends = [r * (1 - math.cos(math.pi / 2 * t / 5)) for t in range(6)]
    n = round((s1 - s0 - 2 * r) / 0.34)
    ss = [s0 + e for e in ends] + [s0 + r + (s1 - s0 - 2 * r) * t / n for t in range(1, n)] + [s1 - e for e in reversed(ends)]
    rows = []
    for s in ss:
        e = min(s - s0, s1 - s)
        half = w - (r - math.sqrt(max(0.0, r * r - (r - e) ** 2)) if e < r else 0.0)
        rows.append([(p.bm.verts.new(on(s, d, z)), z, s) for z in (-half, half)])
    for (u, v), (x, y) in zip(rows, rows[1:]):
        ring = (u, v, y, x)
        f = p.bm.faces.new([q[0] for q in ring])
        f.material_index, f.smooth = slot, True
        p.lay(f, [(q[1] * 0.03, q[2] * 0.03) for q in ring])
        for l, q in zip(f.loops, ring):
            l[p.marked].uv = (q[1], 10 * k + MIDDLE + a + h - q[2])
        p.inward.append((f, Vector((0, 4, 0))))


def bolts(p, k):
    """Round a clamp ring. Nobody had forty the same for long: some are out of another box, one was lost, and one is a stud with a nut."""
    line = hole(k, MIDST - 0.020)
    line = [Vector(v) for v in line] + [Vector(line[0])]
    long = sum((b - a).length for a, b in zip(line, line[1:]))
    n, q = round(long / 0.152), random.Random(k * 13 + 5)
    gone, run, i = 0.0, 0.0, 0
    for j in range(n):
        want = long * (j + 0.5) / n
        while run + (line[i + 1] - line[i]).length < want:
            run += (line[i + 1] - line[i]).length
            i += 1
        v = line[i].lerp(line[i + 1], (want - run) / (line[i + 1] - line[i]).length)
        c = frame(MIDDLE + v.x, v.y, -0.0035) @ at(0, 0, 0, 0, FACE) @ at(0, 0, 0, q.uniform(0, 60))
        lot = q.random()
        if k < 2:  # four metres up and more: its head is all one sees of it
            p.lathe("steel" if lot > 0.12 else "crew_bronze", c, [(0.0105, 0.0), (0.0100, 0.0065), (0, 0.0065)], 5)
        elif lot < 0.02 or j == 71:
            p.lathe("shadow", c, [(0.0065, 0.0003), (0, 0.0005)], 8)
        elif lot < 0.10:
            p.lathe("crew_bronze", c, [(0.0120, 0.0), (0.0120, 0.0050), (0.0085, 0.0072), (0, 0.0072)], 8)
        elif lot < 0.14:
            p.lathe("steel", c, [(0.0115, 0.0), (0.0115, 0.0080), (0.0050, 0.0080), (0.0050, 0.0150), (0, 0.0150)], 6)
        else:
            p.lathe("steel", c, [(0.0110, 0.0), (0.0110, 0.0066), (0.0098, 0.0076), (0, 0.0076)], 6)


def way_rail():
    """Round the way down to the wheels, on the three sides one could fall in from; the fourth is where the stair begins, and has a chain. A rail at the height
    of a hip, one at a knee, a plate at the foot so that nothing rolls over the edge on to whoever is below. Each post stands in a shoe with three bolts. The
    leaf goes in under the floor on the left, so nothing here is fast to the leaf. Its own place is the middle of the bay, as FloorOpen's."""
    p, q = Raw("WayRail"), random.Random(14)
    x0, x1, z0, z1, top, mid = WAY[0] - 0.075, WAY[1] + 0.060, -BAY / 2 - 0.050, BAY / 2 - 0.05, 1.02, 0.55
    # The posts: where, and which way its shoe reaches, away from the hole.
    last = z1 - 0.11  # the rail runs on past its last post by a hand, and is stopped there
    posts = [(x0, last, -1, 0), (x0, 1.20, -1, 0), (x0, -0.06, -1, 0), (x0, -1.30, -1, 0), (x0, z0, -0.7, -0.7), ((x0 + x1) / 2 + 0.02, z0, 0, -1), (x1, z0, 0.7, -0.7), (x1, -1.26, 1, 0), (x1, 0.02, 1, 0), (x1, 1.22, 1, 0), (x1, last, 1, 0)]
    line = [(x0, z1 - 0.02), (x0, z0), (x1, z0), (x1, z1 - 0.02)]
    p.pipe("co_rail", [Vector((x, top, z)) for x, z in line], 0.0210, 0.09, 14)
    for x in (x0, x1):  # stopped with a rubber plug at either end
        p.lathe("rubber", at(x, top, z1 - 0.022, 0, FACE), [(0.0205, 0), (0.0225, 0.003), (0.0215, 0.012), (0.012, 0.017), (0, 0.018)], 14)
    p.pipe("crew_slate", [Vector((x, mid, min(z, last))) for x, z in line], 0.0135, 0.05, 10)
    for k, (x, z, dx, dz) in enumerate(posts):
        lean = 0.012 if k == 2 else 0.0  # somebody walked into this one with something heavy
        p.pipe("crew_slate", [Vector((x + lean, 0.004, z)), Vector((x + lean * 0.4, 0.5, z)), Vector((x, top - 0.012, z))], 0.0170, 0.3, 12)
        p.lathe("alu", at(x, top - 0.040, z), [(0.0170, 0), (0.0235, 0.004), (0.0235, 0.020), (0.0180, 0.030)], 12)
        s = at(x + dx * 0.022, 0, z + dz * 0.022, math.degrees(math.atan2(dx, dz)))
        loft(p, "crew_slate", s @ at(0, 0, 0, 0, FACE), [(0.105, 0.125, 0.018, -0.012), (0.105, 0.125, 0.018, 0.009), (0.050, 0.060, 0.02, 0.020), (0.044, 0.044, 0.021, 0.055)], n=3)
        for bx, bz in ((-0.036, 0.040), (0.036, 0.040), (0.0, -0.045)):
            p.lathe("alu", s @ at(bx, 0.009, bz, q.uniform(0, 60)), [(0.0125, 0), (0.0125, 0.0018), (0.0088, 0.0020), (0.0088, 0.0085), (0, 0.0090)], 6)
    # The plate at the foot, in lengths from post to post, with a finger's gap under it for the mop, and a clip over each end.
    def plate_(a, b, n):
        a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
        out = (b - a).normalized()
        for k in range(n):
            c, d = a.lerp(b, k / n) + out * 0.012, a.lerp(b, (k + 1) / n) - out * 0.012
            m, way = (c + d) / 2, math.degrees(math.atan2(-out.z, out.x))
            p.box("crew_grey", at(m.x, 0.066, m.z, way), ((d - c).length, 0.100, 0.0035), 0.0012, "crew_grey")
            for e in (-1, 1):
                p.box("alu", at(m.x, 0.066, m.z, way) @ at(e * ((d - c).length / 2 - 0.035), 0, 0), (0.030, 0.108, 0.0085), 0.002, "alu")
    plate_((x0, last), (x0, z0), 4), plate_((x0, z0), (x1, z0), 2), plate_((x1, z0), (x1, last), 4)
    # The chain: an eye on the last post either side, and the chain left hanging from the right one, its hook on the floor side of it.
    for x, s in ((x0, 1), (x1, -1)):
        p.pipe("alu", [Vector((x + s * (0.017 + 0.016 * (1 - math.cos(t))), top - 0.10 + 0.016 * math.sin(t), last)) for t in (i * math.tau / 8 for i in range(9))], 0.0034, 0, 6)
    y, n = top - 0.118, 27
    for k in range(n):
        c, turn = Vector((x1 - 0.036 + 0.004 * math.sin(k * 0.8), y - 0.0265 * k, last + 0.005 * math.sin(k * 0.5))), 90 * (k % 2) + q.uniform(-14, 14)
        w = at(*c, turn)
        p.pipe("alu", [w @ Vector((0.0085 * math.cos(t), 0.0175 * math.sin(t), 0)) for t in (i * math.tau / 8 for i in range(9))], 0.0029, 0, 5)
    w = at(x1 - 0.036, y - 0.0265 * n - 0.012, last, 40)
    p.pipe("crew_bronze", [w @ Vector(v) for v in ((0, 0.016, 0), (0, -0.012, 0), (0.012, -0.034, 0), (0.026, -0.030, 0), (0.028, -0.012, 0))], 0.0040, 0.010, 7)
    # And what it says, on a tag the size of a hand, wired to the middle rail where one comes up to it.
    w = at(x0 - 0.024, 0.795, 0.62, -90)
    p.box("crew_cream", w, (0.300, 0.130, 0.0030), 0.001, "crew_cream")
    for e in (-0.125, 0.125):
        p.pipe("alu", [w @ Vector((e, 0.050, 0.004)), w @ Vector((e, 0.110, 0.0)), Vector((x0, top + 0.022, (w @ Vector((e, 0, 0))).z)), w @ Vector((e, 0.110, -0.040)), w @ Vector((e, 0.050, -0.003))], 0.0016, 0.012, 5)
    mark(p, w @ at(0, 0, 0.0016), "chain", 0.108, laid=True)
    return p.done()


def window():
    """The frame of three panes one above another, going back in steps, a gasket on every step; and the two panes that were put in from outside."""
    p = Raw("Window")
    whole = rounded(TALL, HALF * 2, 0.004, 1)
    for deep, back, more in ((0.120, 0.060, FRONT), (0.060, -0.032, MIDST), (-0.032, -0.150, OUTER)):
        lay(p, lambda deep=deep, back=back, more=more: pierced(p, "crew_grey", at(0, 0, (deep + back) / 2), whole, [hole(k, more) for k in range(3)], deep - back, 0.003, "crew_grey"))
    for k, (a, h) in enumerate(PANES):
        # What each pane lies on: black, square, a finger wide, and standing out past the edge of its glass, so that one sees it.
        lay(p, lambda k=k: pierced(p, "rubber", at(0, 0, 0.0645), hole(k, MIDST + 0.034), [hole(k, MIDST - 0.003)], 0.009, 0.002, "rubber"))
        lay(p, lambda k=k: pierced(p, "rubber", at(0, 0, -0.0265), hole(k, OUTER + 0.030), [hole(k, OUTER - 0.004)], 0.011, 0.002, "rubber"))
        lay(p, lambda k=k: pierced(p, "rubber", at(0, 0, -0.1000), hole(k, OUTER + 0.002), [hole(k, OUTER - 0.012)], 0.008, 0.002, "rubber"))
        pane(p, "co_mid_glass", k, MIDST - 0.002, HOLDS)
        # What holds the air in is held in by a ring of bare steel, on a black seal that it has pressed out all round; and the ring by a bolt every hand's breadth.
        lay(p, lambda k=k: pierced(p, "rubber", at(0, 0, -0.0155), hole(k, MIDST - 0.004), [hole(k, MIDST - 0.049)], 0.006, 0.0015, "rubber"))
        lay(p, lambda k=k: pierced(p, "co_clamp", at(0, 0, -0.0080), hole(k, MIDST - 0.003), [hole(k, MIDST - 0.037)], 0.009, 0.0015, "co_clamp"))
        bolts(p, k)
        pane(p, "co_grit_glass", k, OUTER - 0.004, GRIT)
    # What holds the frame: a screw an arm's length from the next, down either side and across between the panes.
    for z in (-1, 1):
        for j in range(16):
            catch(p, frame(HEAD + 0.09 + j * (TALL - 0.18) / 15, z * (HALF - 0.052), 0.1205), 0, 0, 0, 0.0095, 17 * j)
    for a in (PANES[1][0] - 0.080, PANES[2][0] - 0.080):
        for j in range(4):
            catch(p, frame(MIDDLE + a, (j - 1.5) * 1.05, 0.1205), 0, 0, 0, 0.0075, 31 * j)
    # A rail to hold, at the height of a hand, across the lowest pane.
    w = frame(LONG - 1.32, 0, 0.12)
    loft(p, "co_rail", w @ at(-HALF + 0.045, 0, 0.066, 90), [(0.034, 0.018, 0.008, 0.0), (0.034, 0.018, 0.008, HALF * 2 - 0.09)], n=3)
    for x in (-HALF + 0.060, 0.03, HALF - 0.060):
        p.lathe("alu", w @ at(x, 0, 0, 0, FACE), [(0.026, 0.0), (0.026, 0.006), (0.0115, 0.010), (0.0105, 0.060)], 12)
    mark(p, frame(FOOT - 0.066, 1.10, 0.1212), "pane", 0.052, 180)
    return p.done()


def clip(p, s, z, way, turned):
    """What holds a hand pane: a bronze tab on a stud, that a thumb turns off the edge of the glass. `way`: degrees, to where the glass is."""
    w = frame(s, z, 0.0605) @ at(0, 0, 0, 0, 0, way + turned)
    p.lathe("crew_bronze", w @ at(0, 0, 0, 0, FACE), [(0.0110, 0.0), (0.0110, 0.0165), (0.0085, 0.0185), (0, 0.0185)], 10)
    p.box("crew_bronze", w @ at(0.021, 0, 0.0132), (0.052, 0.016, 0.0030), 0.001, "crew_bronze")
    p.box("shadow", w @ at(0, 0, 0.0186, 0, 0, 25), (0.013, 0.0024, 0.0006), 0)


def hand_panes(name, gone=()):
    """The inmost panes and what holds them. Of one that is `gone` there are only the clips, turned back as whoever took it out left them."""
    p, q = Raw(name), random.Random(4)
    for k, (a, h) in enumerate(PANES):
        out = k in gone
        if not out:
            pane(p, "co_hand_glass", k, MIDST + 0.020, HAND)
        s0, s1, w = MIDDLE + a - 0.018, MIDDLE + a + h + 0.018, WIDTH / 2 + 0.018
        n = 5
        for j in range(n):
            s = s0 + 0.40 + (s1 - s0 - 0.80) * j / (n - 1)
            clip(p, s, -w, 0, (88 + q.uniform(-9, 5)) if out else q.uniform(-4, 4)), clip(p, s, w, 180, (-88 + q.uniform(-5, 9)) if out else q.uniform(-4, 4))
        for j in range(4):
            z = (j - 1.5) * 1.05
            clip(p, s0, z, 90, 86 if out else 0), clip(p, s1, z, -90, -91 if out else 0)
    return p.done()


def blind(name, drop):
    """A blind run some way down the top pane, and stuck there: pleated cloth from a rail, a bar at its foot, and cords."""
    p = Raw(name)
    loft(p, "alu", frame(HEAD + 0.24, -HALF + 0.12, 0.185) @ at(0, 0, 0, 90), [(0.10, 0.10, 0.03, 0.0), (0.10, 0.10, 0.03, HALF * 2 - 0.24)], n=4)
    for z in (-HALF + 0.10, HALF - 0.10):  # what holds its roller
        p.box("crew_slate", frame(HEAD + 0.24, z, 0.170), (0.024, 0.130, 0.110), 0.004, "crew_slate")
    # Wider than its pane and from over its top, or the sun draws lines round it on the floor.
    q, a, b, slot, half = random.Random(len(name)), HEAD + 0.05, HEAD + drop, p._slot("blind"), HALF - 0.06
    skew = 0.085 if drop > 2 else -0.045  # one cord slipped: its bar hangs askew
    n = max(8, round((b - a) / 0.050))
    # Where each fold is, from the roller down: those that were never let out lie close together at the foot.
    down = [0.0]
    for j in range(n):
        down.append(down[-1] + (0.34 if j > n - 7 else 1.0) * q.uniform(0.86, 1.14))
    fold = [a + (b - a) * v / down[-1] for v in down]
    k_ = 8
    rows = []
    for j, s in enumerate(fold):
        t, deep = j / n, 0.032 if j > n - 7 else 0.026
        rows.append([on(s + skew * t * (i / k_ - 0.5), 0.150 + (deep / 2) * (1 if j % 2 else -1) + 0.004 * math.sin(i * 1.7 + j * 0.3) * t, -half + 2 * half * i / k_) for i in range(k_ + 1)])
    for j in range(n):
        for i in range(k_):
            for back_ in (0, 1):
                f = p.bm.faces.new([p.bm.verts.new(v + Vector((0, -0.002, 0)) * back_) for v in (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])])
                f.material_index, f.smooth = slot, False
                c = f.calc_center_median()
                p.inward.append((f, c + (Vector((0, 5, 0)) - c) * (-1 if back_ else 1)))
    lie = frame(b, 0, 0.150) @ at(0, 0, 0, 0, 0, math.degrees(math.atan2(skew, 2 * half)))
    p.box("alu", lie @ at(0, 0.012, 0), (2 * half + 0.01, 0.034, 0.026), 0.005, "alu")
    for e in (-1, 1):
        p.box("rubber", lie @ at(e * (half + 0.004), 0.012, 0), (0.014, 0.038, 0.030), 0.004, "rubber")
    # Two cords go down through the folds to the bar; and one hangs at the side to pull it by, with a wooden end.
    for e in (-0.62, 0.62):
        p.pipe("blind", [on(a + (b - a) * t + skew * t * e / 2, 0.1685, e * half) for t in (0, 0.33, 0.66, 1.0)], 0.0020, 0, 5)
        p.lathe("alu", frame(b + skew * e / 2 + 0.008, e * half, 0.163) @ at(0, 0, 0, 0, FACE), [(0.008, 0), (0.008, 0.004), (0, 0.006)], 8)
    e = half - 0.10
    long = [on(HEAD + 0.24 + s, 0.205, e) for s in (0.0, 0.1)]
    long += [Vector((long[1].x, long[1].y - v, e + 0.012 * math.sin(v * 3))) for v in (0.5, 1.1, 1.7)]  # plumb, whatever the wall does
    p.pipe("blind", long, 0.0024, 0.05, 5)
    p.lathe("crew_bronze", at(*(long[-1] - Vector((0, 0.030, 0)))), [(0, -0.030), (0.011, -0.026), (0.013, -0.010), (0.007, 0.020), (0.004, 0.032)], 10)
    return p.done()


# --- to sit on, and what they sat round -----------------------------------------------------------------------------------------------------

class Used(Raw):
    """A piece some of which was sat on. How much, point by point, goes to its skin in the first of its colours (kit/skin_sat.gdshader)."""

    def __init__(self, name):
        super().__init__(name)
        self.sat = {}

    def _measure(self):
        super()._measure()
        paint = self.bm.verts.layers.float_color["Color"]
        for v, much in self.sat.items():
            if v.is_valid:
                q = v[paint]
                v[paint] = (1.0 - much, q[1], q[2], q[3])


def pad(p, w, a, d, fat, seed, mat, sat, welt="co_welt", nu=20, nv=15, r=0.060, tufts=()):
    """A loose cushion, sewn: a top, a band round its side, and piping where the two meet. It lies flat below. `sat`: where somebody sat, as
    (x, z, how deep, how wide, how long). What is sat on sinks, and pulls its own seam down with it, and never comes back all the way.
    `tufts`: where a button on a cord draws the top down to the back, as (x, z)."""
    push, slot = Vector((seed * 1.9, seed * 0.7, 0)), p._slot(mat)

    def low(x, z):
        return sum(deep * math.exp(-(((x - x0) / rx) ** 2 + ((z - z0) / rz) ** 2)) for x0, z0, deep, rx, rz in sat)

    def lies(i, j):
        """In from a square to a square with round corners."""
        x, z = -math.cos(math.pi * i / nu) * a / 2, -math.cos(math.pi * j / nv) * d / 2
        dx, dz = abs(x) - a / 2 + r, abs(z) - d / 2 + r
        if dx > 0 and dz > 0:
            k = max(dx, dz) / math.hypot(dx, dz)
            x, z = math.copysign(a / 2 - r + dx * k, x), math.copysign(d / 2 - r + dz * k, z)
        return x, z

    def seam_at(x, z):
        c = 0.004 * noise.noise(Vector((x * 7, z * 7, 4)) + push)
        return fat * 0.70 - 0.60 * low(x, z) + c

    def top(x, z):
        near = min(a / 2 - abs(x), d / 2 - abs(z))
        full = 1 - math.exp(-max(0.0, near) / 0.055)
        pull = 0.0035 * math.exp(-near / 0.05) * math.sin((x if d / 2 - abs(z) < a / 2 - abs(x) else z) * 52 + 2.5 * noise.noise(Vector((x * 5, z * 5, 0)) + push))
        fold = 0.0
        for x0, z0, deep, rx, rz in sat:  # drawn creases run out from where the weight was
            q = math.hypot((x - x0) / rx, (z - z0) / rz)
            fold += deep * 0.06 * math.exp(-((q - 1.15) / 0.45) ** 2) * math.sin(math.atan2((z - z0) / rz, (x - x0) / rx) * 9 + seed)
        for x0, z0 in tufts:
            q, t = math.hypot(x - x0, z - z0), math.atan2(z - z0, x - x0)
            fold -= 0.040 * math.exp(-(q / 0.080) ** 2) + 0.0085 * math.exp(-((q - 0.12) / 0.08) ** 2) * math.sin(t * 5 + seed + x0 * 9)
        # Slack: it has been leant on for years, and lies in long shallow creases along its low side.
        slack = 0.0100 * math.exp(-((z + d * 0.22) / (d * 0.20)) ** 2) * math.sin(z * 62 + 5 * noise.noise(Vector((x * 2.2, z * 2, 7)) + push)) * (1.0 if tufts else 0.0)
        c = slack + noise.noise(Vector((x * 8, z * 8, 1)) + push) * 0.004 + noise.noise(Vector((x * 24, z * 21, 2)) + push) * 0.0014
        return seam_at(x, z) + full * (fat * 0.32 - 0.40 * low(x, z) + c) + pull + fold
    spots = [[lies(i, j) for i in range(nu + 1)] for j in range(nv + 1)]
    vs = [[p.bm.verts.new(w @ Vector((x, top(x, z), z))) for x, z in row] for row in spots]
    most = max([deep for _, _, deep, _, _ in sat] or [1.0])
    for row, at_ in zip(vs, spots):
        for v, (x, z) in zip(row, at_):
            p.sat[v] = min(1.0, low(x, z) / most) ** 0.7 if sat else 0.0
    faces = []
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
            faces.append((f, w.to_3x3() @ Vector((0, 1, 0))))
            p.lay(f, [spots[j][i], spots[j + 1][i], spots[j + 1][i + 1], spots[j][i + 1]])
    rim = [(j, i) for j, i in [(0, i) for i in range(nu)] + [(j, nu) for j in range(nv)] + [(nv, i) for i in range(nu, 0, -1)] + [(j, 0) for j in range(nv, 0, -1)]]
    band = []
    for share, out in ((1.0, 0.0), (0.78, 0.0125), (0.42, 0.0145), (0.03, 0.0)):
        ring = []
        for j, i in rim:
            x, z = spots[j][i]
            far = Vector((x / a, 0, z / d)).normalized() * out
            ring.append(p.bm.verts.new(w @ Vector((x + far.x, max(0.0, seam_at(x, z)) * share, z + far.z))))
        band.append(ring)
    for u, v in zip(band, band[1:]):
        for k in range(len(rim)):
            m = (k + 1) % len(rim)
            f = p.bm.faces.new((u[k], u[m], v[m], v[k]))
            faces.append((f, f.calc_center_median() - w @ Vector((0, fat * 0.4, 0))))
    for f, way in faces:
        f.material_index, f.smooth = slot, True
        p.inward.append((f, f.calc_center_median() + way))
    line = [w @ Vector((spots[j][i][0] * 1.004, seam_at(*spots[j][i]) + 0.001, spots[j][i][1] * 1.006)) for j, i in rim]
    piping = [line[0]]
    for v in line[1:]:  # round the corners the squares lie closer than a cord needs
        if (v - piping[-1]).length > 0.020 and (v - line[0]).length > 0.012:
            piping.append(v)
    p.pipe(welt, [*piping, line[0]], 0.0042, 0, 4)
    for x, z in tufts:
        p.lathe(welt, w @ at(x, top(x, z) + 0.004, z), [(0.0135, 0.0), (0.0125, 0.0045), (0.0070, 0.0070), (0, 0.0075)], 12)


def tab(p, w, wide=0.045, out=0.055):
    """A loop of webbing sewn into a seam, to lift by."""
    skin(p, "co_web", [[w @ Vector((x, y, z)) for x, y, z in ((-wide / 2, a, b), (wide / 2, a, b), (wide / 2, a + n, b + m), (-wide / 2, a + n, b + m))]
                       for a, b, n, m in ((0.0, 0.0, 0.003, 0.0), (-0.004, out * 0.7, 0.003, 0.0), (-0.012, out, 0.0, 0.003), (-0.020, out * 0.7, -0.003, 0.0), (-0.018, 0.0, -0.003, 0.0))])


def sill(name, seed, kind):
    """The seat under the windows: a long box of folded sheet, its front edge turned over a rod and bare where knees and heels came; boards on it that lift,
    a cushion on each; and warm air and a line of light out of its foot."""
    p, wide = Used(name), HALF * 2 - 0.04
    p.box("co_sheet", at(-13.37, 0.205, 0), (1.14, 0.33, wide), 0.003, "co_sheet")
    p.box("rubber", at(-13.40, 0.030, 0), (1.10, 0.060, wide - 0.008), 0.002, "rubber")
    p.box("shadow", at(-12.797, 0.060, 0), (0.02, 0.055, wide - 0.04), 0)
    # Its front, in three lengths with a crack between: each is one sheet, its foot turned in and its top turned over. A key's two holes in every one, no handle.
    cuts = [-wide / 2, -0.70 + 0.09 * (seed % 3 - 1), 0.70, wide / 2]
    face = [(-12.796, 0.094), (-12.778, 0.080), (-12.771, 0.086), (-12.770, 0.300), (-12.774, 0.334), (-12.790, 0.345), (-12.800, 0.340)]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        skin(p, "co_sheet", [[Vector((x, y, z)) for x, y in face] for z in (a + 0.003, b - 0.003)])
        for z in (a + 0.09, b - 0.09):
            catch(p, at(-12.7698, 0.145, z, 90), 0, 0, 0, 0.0085, (12, 80, 41, 5)[(k + seed) % 4])
    p.box("strip", at(-12.7965, 0.0830, 0), (0.012, 0.006, wide - 0.36), 0.001)
    # The rod its edge is turned over, in a bow's length from end to end: this is what one holds on to getting up.
    roll = [(-12.777 + 0.0185 * math.cos(t), 0.3555 + 0.0185 * math.sin(t)) for t in [math.radians(-100 + 25 * k) for k in range(12)]]
    skin(p, "co_nose", [[Vector((x, y, z)) for x, y in [*roll, (-12.830, 0.371), (-12.830, 0.350)]] for z in (-wide / 2, wide / 2)])
    # Its back, up to the frame of the window, and the ledge there.
    p.box("co_sheet", at(-13.62, 0.545, 0), (0.06, 0.36, wide), 0.004, "co_sheet")
    ledge = [(-13.780, 0.731), (-13.572, 0.731), (-13.562, 0.727), (-13.559, 0.717), (-13.562, 0.706), (-13.570, 0.703), (-13.570, 0.708), (-13.566, 0.717), (-13.572, 0.723), (-13.780, 0.723)]
    skin(p, "co_ledge", [[Vector((x, y, z)) for x, y in ledge] for z in (-wide / 2, wide / 2)])
    for k in range(3):
        z = (k - 1) * (wide / 3)
        gone = kind == "read" and k == 2
        p.box("co_board", at(-13.19, 0.3745, z), (0.72, 0.009, wide / 3 - 0.010), 0.002, "co_board")
        if gone:
            y = 0.380
            for j, (mat, turn, long, deep) in enumerate((("co_patch", 88, 0.54, 0.35), ("co_wool_b", 93, 0.50, 0.37), ("co_wool", 85, 0.52, 0.33))):
                y += blanket(p, at(-13.10 + 0.012 * (j - 1), y, z - 0.10 + 0.014 * (j % 2), turn), long, deep, mat, 5 + j)
            continue
        q = random.Random(seed * 7 + k)
        sat = [(q.uniform(-0.16, 0.16), 0.10, q.uniform(0.030, 0.048) * (1.25 if kind == "read" else 1.0), 0.21, 0.22)]
        slip = q.uniform(-0.010, 0.010)
        pad(p, at(-13.185 + slip, 0.379, z, 90 + q.uniform(-0.8, 0.8)), wide / 3 - 0.022, 0.70, 0.098, seed * 3 + k, "co_wool_b" if (seed, k) in ((1, 0), (3, 1)) else "co_wool", sat)
        tab(p, at(-12.838 + slip, 0.440, z + q.uniform(-0.2, 0.2), 90))
    if kind == "read":  # a cup, and what was being read
        p.lathe("ceramic", at(-13.66, 0.732, 0.62), [(0, 0), (0.034, 0), (0.038, 0.006), (0.038, 0.085), (0.035, 0.085), (0.034, 0.010), (0, 0.010)], 16)
        lies = at(-13.12, 0.462, -0.20, 34, 2) @ up()
        for a, b in ((0.0, 0.0022), (0.0202, 0.0224)):
            loft(p, "co_hide", lies, [(0.150, 0.210, 0.003, a), (0.150, 0.210, 0.003, b)], n=2)
        loft(p, "paper", lies @ at(-0.002, 0, 0), [(0.140, 0.202, 0.001, 0.0020), (0.142, 0.203, 0.001, 0.0110), (0.140, 0.202, 0.001, 0.0204)], n=2)
        p.box("co_hide", lies @ at(-0.0745, 0, 0.0112), (0.0024, 0.208, 0.0224), 0.001, "co_hide")
        p.box("co_welt", lies @ at(0.020, 0.090, 0.0229), (0.012, 0.060, 0.0006), 0)
    mark(p, at(-12.7696, 0.115, 1.72, 90), "tag7" if kind == "read" else "tag8", 0.018)
    mark(p, at(-12.7692, 0.225, -1.25 if seed != 3 else 0.02, 90), {1: "blankets", 2: "cushions", 3: "games"}[seed], 0.050)
    return p.done()


def blanket(p, w, long, deep, mat, seed, turns=4, t=0.0105):
    """One length of thick cloth, folded back and forth on itself: from the front its folds show, from the end its edges. How high it lies is given back."""
    h, push = t * 1.22, Vector((seed * 3.1, 0, 0))
    q = random.Random(seed)
    ends = [q.uniform(0.0, 0.016) for _ in range(turns + 1)]
    way = []
    for k in range(turns):
        side = 1 if k % 2 else -1
        a, b = -side * (deep / 2 - h - ends[k]), side * (deep / 2 - h - ends[k + 1])
        way += [(a + (b - a) * v, h * (k + 0.5)) for v in (0.0, 0.2, 0.5, 0.8, 1.0)]
        if k < turns - 1:
            way += [(b + side * h * 0.62 * math.cos(v), h * (k + 1) + h * 0.5 * math.sin(v)) for v in (-0.8, 0.0, 0.8)]
    line = [Vector((x, y)) for x, y in way]
    out = []
    for k, c in enumerate(line):
        d = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        out.append(Vector((-d.y, d.x)) * t / 2)
    ring = [c + n for c, n in zip(line, out)] + [c - n for c, n in reversed(list(zip(line, out)))]
    rows = []
    for k in range(11):
        x = (k / 10 - 0.5) * long
        rows.append([w @ Vector((x + 0.006 * noise.noise(Vector((c.y * 60, c.x * 3, 1)) + push), max(0.0005, c.y) * (1.0 + 0.16 * noise.noise(Vector((x * 5, c.x * 6, 0)) + push)) - 0.010 * (c.y / (h * turns)) * max(0.0, abs(x) / (long / 2) - 0.75) * 4 * 0.4, c.x + 0.007 * noise.noise(Vector((x * 7, c.y * 30, 3)) + push))) for c in ring])
    skin(p, mat, rows, smooth=True)
    return h * turns


def shoe(p, x, z, turn=0.0, up_to=0.075, r=0.0175):
    """A cast shoe that locks into a socket in the floor: a quarter turn of its lever, and it lets go."""
    w = at(x, 0, z, turn)
    loft(p, "co_cast", w @ up(), [(0.104, 0.078, 0.022, 0.0), (0.104, 0.078, 0.022, 0.010), (0.098, 0.072, 0.020, 0.016), (0.062, 0.058, 0.022, 0.026), (0.054, 0.054, 0.022, up_to - 0.004), (0.048, 0.048, 0.020, up_to)], n=3)
    p.box("co_cast", w @ at(0.052, 0.0190, 0.0, 0, 6), (0.040, 0.0070, 0.015), 0.002, "co_cast")  # its lever, no longer than a thumb, with an eye to hook it by
    p.lathe("co_cast", w @ at(0.074, 0.0135, 0.0), [(0.0125, 0.0), (0.0125, 0.0085), (0.0110, 0.0100), (0.0055, 0.0100), (0.0055, 0.0030), (0, 0.0030)], 14)


def couch(name, other=None, turned=None, lost=None):
    """For three. Two loops of bent tube and a hoop between them carry four rails; webbing is stretched over those, and six cushions lie on it. The arms are
    lapped with hide, for hands; the tube under a thigh and at the shoulder has gone bright. `other`: a cushion that was made anew, of what there was; `turned`: one that
    lies on its face, the side up that nobody had sat through yet; `lost`: a back cushion somebody took to bed."""
    p, long, R = Used(name), 3.10, 0.0175
    end = long / 2 - 0.022
    for s in (-1, 1):
        z = s * end
        loop = [(0.300, 0.050), (0.395, 0.300), (0.452, 0.545), (0.380, 0.592), (-0.430, 0.612), (-0.545, 0.560), (-0.420, 0.300), (-0.300, 0.050)]
        p.pipe("co_tube", [Vector((x, y, z)) for x, y in loop], R, 0.075, 12)
        p.pipe("co_hide", [Vector((x, y, z)) for x, y in ((0.350, 0.5927), (-0.300, 0.6088))], R + 0.0055, 0, 14)
        for x, y in ((0.350, 0.5927), (-0.300, 0.6088)):  # whipped with cord at either end
            p.pipe("co_welt", [Vector((x - 0.006, y, z)), Vector((x + 0.006, y, z))], R + 0.0070, 0, 12)
        for x in (-0.300, 0.300):
            shoe(p, x, z, 0 if x > 0 else 180)
    p.pipe("co_tube", [Vector((x, y, 0)) for x, y in ((0.300, 0.050), (0.385, 0.252), (-0.395, 0.222), (-0.300, 0.050))], R, 0.060, 10)
    for x in (-0.300, 0.300):
        shoe(p, x, 0, 0 if x > 0 else 180)
    rails = ((0.420, 0.285), (-0.400, 0.248), (-0.452, 0.360), (-0.602, 0.845))
    for k, (x, y) in enumerate(rails):  # front, back, and the two of the back rest; the top one comes down to the loops at either end
        line = [(x, y, -end), (x, y, end)] if k < 3 else [(-0.523, 0.590, -end + 0.012), (x, y, -end + 0.012), (x, y, end - 0.012), (-0.523, 0.590, end - 0.012)]
        p.pipe("co_tube", [Vector(q) for q in line], R, 0.070, 10)
    # Webbing: over the front rail and under the back one, and up the back behind the cushions. It has stretched.
    def web(a, b, z, sag, out, w=0.052):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        n = Vector((-(b - a).y, (b - a).x, 0)).normalized() * out
        rows = [[a.lerp(b, t / 6) + n * (R + 0.002 - sag * math.sin(math.pi * t / 6)) + n * e + Vector((0, 0, z + c)) for c, e in ((-w / 2, 0), (w / 2, 0), (w / 2, -0.003), (-w / 2, -0.003))] for t in range(7)]
        skin(p, "co_web", rows)
        for q in (a, b):  # sewn round the rail
            p.pipe("co_web", [q + Vector((0, 0, z - w / 2)), q + Vector((0, 0, z + w / 2))], R + 0.0028, 0, 10)
    for k in range(13):
        z = (k - 6) * 0.232
        web(rails[1], rails[0], z, 0.020 if k % 4 else 0.010, 1)
    for k in range(10):
        web(rails[3], rails[2], (k - 4.5) * 0.300, 0.012, 1)
    for k in range(3):
        z, q = (k - 1) * 1.012, random.Random(40 + k + (9 if other else 0))
        mat = "co_patch" if other == k else "co_cloth"
        deep = (0.056, 0.038, 0.068)[k] if other != k else 0.016
        if k == turned:  # its flat back is up: no piping to it but one seam, and hardly a hollow
            pad(p, at(0.060, 0.296, z + 0.004, 91.6, 2.4), 0.985, 0.79, 0.118, 71, "co_back", [(0.16, 0.10, 0.010, 0.20, 0.20)], nu=18, nv=14, r=0.050)
        else:
            pad(p, at(0.052 + q.uniform(-0.006, 0.006), 0.296, z, 90 + q.uniform(-0.6, 0.6), 2.4), 1.000, 0.80, 0.142, 20 + k + (30 if other else 0), mat, [(q.uniform(-0.08, 0.08), 0.02, deep, 0.24, 0.23), (q.uniform(-0.05, 0.05), 0.40, deep * 0.35, 0.28, 0.12)], nu=24, nv=18)
        if k == lost:
            tab(p, at(0.448, 0.372 + 0.012, z + 0.31, 90), 0.034, 0.040)
            continue
        lean = at(-0.418, 0.640 - q.uniform(0.0, 0.016), z + q.uniform(-0.004, 0.004)) @ at(0, 0, 0, 90) @ at(0, 0, 0, 0, 72.8) @ at(0, 0, 0, q.uniform(-1.6, 1.6))
        back = [(q.uniform(-0.20, 0.20), q.uniform(-0.01, 0.07), (0.028 + deep * 0.45) * q.uniform(0.6, 1.3), q.uniform(0.20, 0.33), q.uniform(0.10, 0.15)), (q.uniform(-0.26, 0.26), -0.19, q.uniform(0.010, 0.034), q.uniform(0.12, 0.20), 0.07)]  # shoulders, and a head at the top of it
        pad(p, lean, 1.000, 0.45, 0.126, 30 + k + (30 if other else 0), "co_cloth", back, nu=30, nv=16, tufts=[(s * 0.25 + q.uniform(-0.022, 0.022), 0.02 + q.uniform(-0.020, 0.020)) for s in (-1, 1)][:1 if (k, other) == (0, 1) else 2])  # and one has lost a button
        tab(p, at(0.448, 0.372 + 0.012, z + 0.31, 90), 0.034, 0.040)
    mark(p, at(0.4388, 0.285, 1.36, 90), "tag3", 0.020)
    return p.done()


def table(name="Table", left=False):
    """To eat at: a round top in a rim of sheet that is rolled under, so that nobody cuts a wrist on it, a column that goes up and down, and a cast foot of four
    arms, each with its own shoe. `left`: at one somebody had been sewing buttons on, and meant to go on with it."""
    p = Raw(name)
    for k in range(4):
        t = math.radians(45 + 90 * k)
        c, s = math.cos(t), math.sin(t)
        loft(p, "co_cast", at(0.030 * c, 0.052, 0.030 * s, 90 - math.degrees(t), 4.5), [(0.062, 0.058, 0.018, 0.0), (0.046, 0.034, 0.014, 0.200), (0.044, 0.026, 0.012, 0.268)], n=3)
        shoe(p, 0.300 * c, 0.300 * s, -math.degrees(t), 0.034)
        # The arm ends in a boss that stands on the shoe, turned flat on top for the bolt that goes down through both.
        p.lathe("co_cast", at(0.300 * c, 0, 0.300 * s), [(0.0300, 0.0180), (0.0320, 0.0220), (0.0320, 0.0520), (0.0295, 0.0560), (0, 0.0560)], 16)
        p.lathe("steel", at(0.300 * c, 0.0560, 0.300 * s, 20 * k), [(0.0150, 0.0), (0.0150, 0.0020), (0.0095, 0.0020), (0.0090, 0.0090), (0, 0.0090)], 6)
    p.lathe("co_cast", at(), [(0.0, 0.020), (0.058, 0.020), (0.072, 0.034), (0.072, 0.070), (0.056, 0.092), (0.048, 0.100), (0.0465, 0.100)], 20)
    p.lathe("co_tube", at(), [(0.0445, 0.095), (0.0445, 0.400), (0.0500, 0.403), (0.0500, 0.452), (0.0460, 0.456), (0.0345, 0.456), (0.0345, 0.700)], 20)
    p.lathe("tag_red", at(0.050, 0.428, 0, 0, 0, -90), [(0.007, 0), (0.007, 0.026), (0.014, 0.030), (0.015, 0.056), (0.010, 0.061), (0, 0.062)], 12)
    p.lathe("co_cast", at(), [(0.0345, 0.655), (0.050, 0.665), (0.120, 0.705), (0.210, 0.7165), (0.210, 0.720)], 28)
    p.lathe("co_top", at(), [(0.560, 0.7408), (0.606, 0.7411), (0.6065, 0.7415), (0.6225, 0.7440), (0.6330, 0.7410), (0.6400, 0.7310), (0.6400, 0.7210), (0.6330, 0.7110), (0.6230, 0.7090), (0.6170, 0.7130), (0.6170, 0.7190), (0, 0.7195)], 56)
    # The top is strips of bamboo, glued up: the garden grew it, once the first tops had worn through. No two strips came out of one cane.
    q, r, wide = random.Random(12), 0.606, 0.0466
    far = lambda x: math.sqrt(max(0.0, r * r - x * x))
    for k in range(26):
        z0, z1 = -r + wide * k, -r + wide * (k + 1)
        reach = far(0.0 if z0 * z1 < 0 else min(abs(z0), abs(z1)))
        cuts = [-reach + 0.0005]
        while cuts[-1] < reach - 0.40:
            cuts.append(cuts[-1] + q.uniform(0.20, 0.48))
        for a, b in zip(cuts, [*cuts[1:], reach - 0.0005]):
            xs = [a + (b - a) * t / 6 for t in range(7)]
            rim = [(x, min(max(z1, -far(x)), far(x))) for x in xs] + [(x, min(max(z0, -far(x)), far(x))) for x in reversed(xs)]
            rim = [v for v, u in zip(rim, rim[-1:] + rim) if math.dist(u, v) > 0.0004]
            f = p.bm.faces.new([p.bm.verts.new((x, 0.7415, z)) for x, z in rim])
            f.material_index, f.smooth = p._slot("co_top"), True
            p.lay(f, rim)
            p.inward.append((f, f.calc_center_median() + Vector((0, 9, 0))))
    mark(p, up(0.16, 0.7417, -0.18), "rings1", 0.17), mark(p, up(-0.26, 0.7417, 0.10), "rings2", 0.15, 70), mark(p, up(-0.05, 0.7417, 0.32), "splash", 0.20, 120)
    if left:
        t = at(-0.20, 0.7420, -0.16, 25)
        p.lathe("alu", t, [(0.052, 0.0), (0.054, 0.002), (0.054, 0.026), (0.0525, 0.026), (0.0525, 0.003), (0, 0.003)], 24)
        p.lathe("alu", at(-0.105, 0.7420, -0.235, 0, 0, 0), [(0.0565, 0.0), (0.0565, 0.011), (0.0545, 0.013), (0, 0.0135)], 24)  # its lid, face up beside it
        q = random.Random(3)
        for k in range(11):
            a, d = q.uniform(0, math.tau), 0.040 * math.sqrt(q.random())
            r_ = q.uniform(0.0058, 0.0095)
            p.lathe(("ceramic", "co_hide", "crew_bronze", "co_board")[k % 4], t @ at(d * math.cos(a), 0.0034 + 0.0022 * (k % 3), d * math.sin(a), q.uniform(0, 90), q.uniform(-9, 9), q.uniform(-9, 9)), [(r_, 0.0), (r_, 0.0020), (r_ * 0.75, 0.0014), (0, 0.0014)], 10)
        for k, (x, z) in enumerate(((-0.262, -0.262), (-0.292, -0.236))):
            p.lathe("ceramic", at(x, 0.7415, z), [(0.0080, 0.0), (0.0084, 0.0022), (0, 0.0022)], 10)
        w = at(-0.045, 0.7415, -0.120, 70)  # a reel on its side would have rolled: it stands, and its thread has come off it over the top
        p.lathe("co_board", w, [(0.0155, 0.0), (0.0155, 0.004), (0.0090, 0.006), (0.0090, 0.030), (0.0155, 0.032), (0.0155, 0.036), (0.0035, 0.036), (0.0035, 0.030), (0, 0.030)], 14)
        p.lathe("co_wool", w, [(0.0092, 0.0065), (0.0135, 0.0075), (0.0132, 0.0285), (0.0092, 0.0295)], 14)
        p.pipe("co_wool", [Vector(v) for v in ((-0.045, 0.7760, -0.1065), (-0.030, 0.7520, -0.085), (0.010, 0.7424, -0.060), (0.075, 0.7424, -0.085), (0.120, 0.7424, -0.150), (0.090, 0.7424, -0.215), (0.030, 0.7460, -0.235))], 0.0007, 0.020, 5)
        blanket(p, at(0.045, 0.7418, -0.265, 12), 0.20, 0.17, "co_wool_b", 21, turns=2, t=0.0065)  # what it was to go on
        p.lathe("steel", at(0.030, 0.7600, -0.235, 40, 96), [(0.0008, -0.026), (0.0010, 0.0), (0.0002, 0.030)], 5)
    return p.done()


STANDS = {
    "Floor": bays(0, 2, 4, 6, 9), "FloorB": bays(1, 3, 5, 7), "FloorOpen": bays(8), "FloorMix": [at()], "WayRail": [at(0, 0, (DOWN + 0.5) * BAY)],
    "Window": bays(2, 3, 4, 5, 6, 7), "HandPane": bays(2, 3, 4, 6, 7), "HandPaneB": bays(5), "Blind": bays(4), "BlindB": bays(6),
    "Sill": bays(2, 5), "SillB": bays(3), "SillC": bays(4, 6, 7),
    "Couch": [at(-8.3, 0.02, 34)], "CouchC": [at(-5.0, 0.02, 17.2, 176)], "CouchB": [at(6.6, 0.02, 18, 172)], "Table": [at(-6.9, 0.02, 34.2)], "TableB": [at(-6.8, 0.02, 16.4, 20)],
}
ROUND = ("Couch", "CouchB", "CouchC", "Table", "TableB")  # seen from every side, and carried about
KEEP = ("strip", "mark", "shadow", "sun_stop", "co_floor", "co_hand_glass", "co_mid_glass", "co_grit_glass", "blind")


def draw():
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/commons_deck.json").read_text()).items()})
    floor("Floor", 3), floor("FloorB", 4), floor("FloorOpen", 6, WAY), once(), way_rail()
    window(), hand_panes("HandPane"), hand_panes("HandPaneB", (2,)), blind("Blind", 2.35), blind("BlindB", 1.30)
    sill("Sill", 1, ""), sill("SillB", 2, "read"), sill("SillC", 3, ""), couch("Couch"), couch("CouchB", 1), couch("CouchC", None, 0, 2), table(), table("TableB", True)
    anodised()


def hoops(c):
    """How a page's long arches are cut, so that they do not lie on it with nothing in the middle."""
    return math.floor(math.atan2(c.z, c.x) / math.radians(9)), c.y > 0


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
    told = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
    strange = {m.name for ob in obs.values() for m in ob.data.materials if m.name.startswith("co_")} - set(told)
    assert not strange, f"not in skins.json: {sorted(strange)}"
    bpy.context.view_layer.update()
    for ob in obs.values():
        fit.settle_marks([ob])
    for name in ROUND:
        only_seen([obs[name]], round_about(obs[name]), keep=KEEP, backs=False, big=0.004)
    stand_ins()
    bpy.context.view_layer.update()
    only_seen([obs[n] for n in obs if n not in ROUND], eyes(), keep=KEEP, also=[o for o in bpy.data.objects if o.type == "MESH" and "Copy" in o.name], backs=False)
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=hoops if name == "window" else 2.5)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
