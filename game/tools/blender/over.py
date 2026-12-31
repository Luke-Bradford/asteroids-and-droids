"""What hangs over Mill Hall 4, and its far end: the lift rail over the aisle, the crane, the roof, the slopes over the walls, the lamps, what the
bridges hang from, and the great door with its wall.

blender --background --factory-startup --python tools/blender/over.py -- <work.blend>
Made as tools/blender/sides.py is, and with its tools. halls/mill_hall.gd says which piece stands where, and which of a kind stands in which bay.
docs/superpowers/specs/2026-12-31-the-hall-again.md, job F, says what each of them is for.

FIXED, because something in the game goes by it. All in the hall's own metres.
- The rail: two girders with their middles at x -8.7 and -6.1, their undersides at 13.82: the winch (MillMap.WINCH), the flue's two hangers and the
  two lamps by the bridges are fixed to those. Its magnets are higher than that. It hangs at the ring frames, every eight metres.
- The frames: their inner edge is sides.inside(1.5). They stay in sides.py. What goes along the hall goes through them.
- Lamps: LightBar's middle at x +-9, y 26.0, its glass 0.62 by 4.7 and facing down. Mill_hall.gd hangs the light under it and has its switches.
- The windows in the slope: four holes 1.90 by 0.40 of the slope, where they always were, for the sun comes in by them on to the deck.
- The crane: at y 24, z 44, its rails at x +-15, y 22.83; its hook's ropes at (-4, 23.4, 44) and all that hangs on them down to where the hook was.
- The bridges: walked on at 11.4; 1.70 from side to side; hangers at x +-2.87 and +-11.97, z -0.12 and 1.74 from its near side, 0.26 by 0.14 each.
  Their ends are at x +-16, posts at 0.90, a ladder at 1.02 with its rungs from -3.1.
- The far door: a hole 16 wide and 14.8 high. A leaf is 8 wide, its middle 0.8 behind the hall's end, slides 4.3 to the side behind the wall, and
  stands nowhere more than 0.38 proud of its middle. One is the other in a mirror, so nothing is written on it: 4 and METAL are put on by
  mill_hall.gd, 0.38 proud, over x 0.95 to 7.35 and y 6.7 to 11.3, and there the plate has to be. They slide with it (mill_view.gd).
- The wall round it: solid from x 8.0 out, 0.2 in front of its frames. What runs the length of the hall goes out through it where sides.py says.
- Names of old pieces stay, for the climber feels for them by name (mill_climb.gd), and any new kind of one is to be told there.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import fit  # noqa: E402
from fit import DEEP, Raw, mark  # noqa: E402
from landing import bays, channel, finish, hand_bar, marks_of, rib, stub  # noqa: E402
from landing import roof as roof_at  # noqa: E402
from parts import FACE, bezel, curve, loft, pierced, rounded, skin  # noqa: E402
from shapes import TO_BLENDER, aim, at  # noqa: E402
from sides import DARK, MAIN, RACK, STOPS, foot, inside, lane, pipe, strap, through  # noqa: E402
from sides import frame as ring  # noqa: E402

PAGES = {
    "rail": (4096, ["Belt", "BeltClamp", "BeltEnd", "Magnets", "MagnetsLoose", "MagnetsFew", "RailHang", "RailSway", "RailPlank", "RailStop", "LightBar", "LightBarOut", "LightBarOne", "Crane", "Hook", "Runway", "Festoon", "BridgeHanger", "BridgeHead", "BridgeUnder", "BridgeEnd"]),
    "roof": (4096, ["Crown", "CrownTorn", "CrownOld", "CrownNew", "RoofPipes", "ShoulderSolid", "ShoulderCloth", "ShoulderBare", "ShoulderPatch", "ShoulderWindow", "ShoulderShut"]),
    "end": (4096, ["EndWallOpen", "BlastLeaf", "BlastWicket", "BlastRubs"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
BAY = 8.0
SLOPE = math.hypot(8.0, 11.0)  # how long the slope over a wall is
GATE = (8.0, 14.8)  # the opening at the far end: half as wide as it is, and how high
RAIL = (-7.4, 14.0)  # the middle of the rail: x and y in the hall
GIRDER = 1.3  # from there to the middle of either girder
FOOT, HEAD = -0.18, 1.62  # its underside and its top
WIDE, THICK, WEB = 0.36, 0.034, 0.016  # its flanges, and the plate between them
JOINT = 2.0  # where in a bay two lengths meet: a quarter of the way along, where the rail is bent the least
MAGNETS = [k - 3.5 for k in range(8)]
TIES = (-3.0, -1.0, 1.0, 3.0)
BUS = 0.96  # what feeds the magnets: how far to the side it runs
END = 2.74  # the last bay stops short, against the girder over the far door


def under_frame(x):
    """How high the inner edge of a ring frame is, over x."""
    line, x = inside(1.5), abs(x)
    for (a, b), (c, d) in zip(line[1:], line[2:]):
        if c <= x <= a:
            return b + (d - b) * (a - x) / (a - c)
    return line[1][1]


def flat(p, mat, c, size, yaw=0.0, pitch=0.0, roll=0.0):
    """A plate or a bar sawn off square: six faces. Its edges are worn by the page, not by the model."""
    p.box(mat, at(*c, yaw, pitch, roll), size, 0)


def bolts(p, w, spots, r=0.022, mat="ov_bolt"):
    """Heads standing out of a plate that faces +z of w."""
    for x, y in spots:
        stub(p, w @ at(x, y, 0, 13 * (x * 7 + y * 3), FACE), r, mat)


# --- the lift rail ----------------------------------------------------------------------------------------------

def sheet_(p, mat, w, x0, x1, y0, y1, nx, ny, seed, much=0.005):
    """Welded plate lies flat only between its stiffeners' welds: one skin of it, facing +z of w, dished a little in every field."""
    push, slot = Vector((seed * 3.7, seed * 1.3, 0.5)), p._slot(mat)
    rows = [[(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    vs = [[p.bm.verts.new(w @ Vector((x, y, much * 1.6 * noise.noise(Vector((x * 0.8, y * 0.8, 0)) + push) * (0 < i < nx) * (0 < j < ny)))) for i, (x, y) in enumerate(row)] for j, row in enumerate(rows)]
    for j in range(ny):
        for i in range(nx):
            q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            f = p.bm.faces.new([vs[a][b] for a, b in q])
            f.material_index, f.smooth = slot, True
            p.inward.append((f, w @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 50))))


def girders(p, z0, z1, joint=True, half=False):
    """The two plate girders of the rail from z0 to z1: burnt out of plate, welded up on the floor, hung in lengths. `joint`: two lengths meet in
    this bay. `half`: and at one of those joints half the bolts are out."""
    mid, long, web = (z0 + z1) / 2, z1 - z0, (FOOT + HEAD) / 2
    tall = HEAD - FOOT - THICK * 2
    for s in (-1, 1):
        x = s * GIRDER
        for side in (-1, 1):
            w = at(x + side * WEB / 2, web, mid, side * 90)
            sheet_(p, "ov_girder", w, -long / 2, long / 2, -tall / 2, tall / 2, round(long * 2), 3, 7 + s + side * 3)
        for y in (FOOT + THICK / 2, HEAD - THICK / 2):
            flat(p, "ov_girder", (x, y, mid), (WIDE, THICK, long))
        # A flat across the web every metre, on both its sides, its corners cut off to clear the long welds.
        deep, h = (WIDE - WEB) / 2 - 0.012, tall / 2
        for k in range(math.ceil((z0 + 0.4) * 1 - 0.5), math.floor(z1 - 0.4 - 0.5) + 1):
            for side in (-1, 1):
                pierced(p, "ov_girder", at(x + side * WEB / 2, web, k + 0.5, 0 if side > 0 else 180), [(0, -h + 0.05), (0.04, -h), (deep, -h), (deep, h), (0.04, h), (0, h - 0.05)], [], 0.014, 0)
        if joint:
            splice(p, x, JOINT, half and s > 0)


def splice(p, x, z, half=False):
    """Two lengths of girder made one: a plate on either side of the web, one on each flange, forty bolts. A tick of chalk by each says that somebody
    pulled it up to what it should have. `half`: twenty of them went to mend something else, and a clamp holds what they held."""
    web, cols, rows = (FOOT + HEAD) / 2, (-0.33, -0.12, 0.12, 0.33), [-0.60 + 0.2 * k for k in range(7)]
    for side in (-1, 1):
        w = at(x + side * WEB / 2, web, z, side * 90)
        p.box("ov_splice", w @ at(0, 0, 0.008), (0.88, 1.46, 0.016), 0)
        spots = [(a, b) for a in cols for b in rows]
        out = {q for k, q in enumerate(spots) if (k * 5) % 9 < 5} if half else set()
        bolts(p, w @ at(0, 0, 0.016), [q for q in spots if q not in out])
        for a, b in out:
            p.box("shadow", w @ at(a, b, 0.0166, 0, 0, 45), (0.036, 0.036, 0.001), 0)
        mark(p, w @ at(0, 0, 0.0165), "ticks", 1.46, laid=True)
    # Under the foot, and on the head in two strips.
    flat(p, "ov_splice", (x, FOOT - 0.009, z), (WIDE - 0.02, 0.018, 0.88))
    flat(p, "ov_splice", (x, HEAD + 0.009, z), (WIDE - 0.02, 0.018, 0.88))
    down = at(x, FOOT - 0.018, z, 0, FACE)
    bolts(p, down, [(a, b) for a in (-0.115, 0.115) for b in (-0.36, -0.22, -0.08, 0.08, 0.22, 0.36)] if not half else [(-0.115, 0.36), (-0.115, 0.08), (0.115, -0.22), (0.115, -0.36), (-0.115, -0.36), (0.115, 0.22)])
    bolts(p, at(x, HEAD + 0.018, z, 0, -FACE), [(a, b) for a in (-0.115, 0.115) for b in (-0.33, 0.0, 0.33)])
    if half:
        clamp(p, (x, FOOT - 0.018, z + 0.02))


def clamp(p, c):
    """A fitter's screw clamp, the biggest there is: a frame like a G, a screw through its foot, and the bar it was pulled up with."""
    w = at(*c)
    line = [(0.115, 0.115), (-0.03, 0.115), (-0.03, 0.054), (0.075, 0.054), (0.075, -0.16), (-0.05, -0.16), (-0.05, -0.23), (0.115, -0.23), (0.165, -0.18), (0.165, 0.065)]
    pierced(p, "ov_clamp", w @ at(0.09, 0.0, 0), line, [], 0.052, 0.006)
    p.lathe("ov_rod", w @ at(0.07, 0, 0), [(0.020, -0.33), (0.020, -0.012), (0.036, -0.010), (0.036, 0.0), (0, 0.0)], 8)
    p.lathe("ov_rod", w @ at(0.07, 0, 0), [(0, -0.36), (0.030, -0.36), (0.030, -0.32), (0.020, -0.32)], 8)
    p.tube("ov_rod", w @ Vector((0.07 - 0.13, -0.34, 0.05)), w @ Vector((0.07 + 0.14, -0.34, -0.06)), 0.009, 6)
    for q in ((0.07 - 0.13, -0.34, 0.05), (0.07 + 0.14, -0.34, -0.06)):
        p.box("ov_rod", w @ at(*q, 22), (0.026, 0.026, 0.026), 0.006)


def ties(p, z0, z1):
    """What keeps the two girders apart, and carries the magnets: a channel from web to web every two metres, flats crossing between them, and
    under the channels two angles that run the length."""
    zs = [z for z in TIES if z0 < z < z1]
    g = GIRDER - WEB / 2
    for z in zs:
        channel(p, (-g, 1.05, z), (g, 1.05, z), 0.18, 0.07, 1, mat="ov_girder")
        for s in (-1, 1):
            flat(p, "ov_splice", (s * (g - 0.10), 1.05, z - 0.008), (0.19, 0.40, 0.014))
            bolts(p, at(s * (g - 0.10), 1.05, z - 0.015, 180), [(a, b) for a in (-0.045,) for b in (-0.05, 0.05)], 0.018)
            # An insulator under it for the two bars.
            if s > 0:
                flat(p, "ov_pot", (BUS + 0.035, 0.80, z), (0.045, 0.34, 0.07))
    for a, b in zip(zs, zs[1:]):
        for s in (-1, 1):
            c, d = Vector((-s * (g - 0.05), 1.16, a)), Vector((s * (g - 0.05), 1.16 + 0.012 * s, b))
            p.box("ov_girder", aim(c, d), (0.07, (d - c).length, 0.010), 0)
    for s in (-1, 1):
        flat(p, "ov_girder", (s * 0.262, 0.905, (z0 + z1) / 2), (0.010, 0.060, z1 - z0))
        flat(p, "ov_girder", (s * 0.30, 0.925, (z0 + z1) / 2), (0.080, 0.012, z1 - z0))
    for y in (0.72, 0.86):  # there and back: a bar each, bare but for its dirt
        flat(p, "ov_bus", (BUS, y, (z0 + z1) / 2), (0.012, 0.062, z1 - z0))


def belt():
    for name, half in (("Belt", False), ("BeltClamp", True)):
        p = Raw(name)
        girders(p, -BAY / 2, BAY / 2, True, half)
        ties(p, -BAY / 2, BAY / 2)
        if half:  # what is said here stands on one length only, read from the bridge
            for side in (-1, 1):
                w = at(side * (GIRDER + WEB / 2 + 0.001), 0.86, side * 1.0, side * 90)
                mark(p, w, "rail8t", 0.44)
                mark(p, w @ at(1.0, 0.06, 0), "tried", 0.26)
            mark(p, at(GIRDER + WEB / 2 + 0.001, 0.78, 3.0, 90), "halfout", 0.24, -4)
        p.done()
    p = Raw("BeltEnd")
    girders(p, -BAY / 2, END - 0.03, False)
    ties(p, -BAY / 2, END - 0.03)
    for s in (-1, 1):  # a plate across the end of it, bolted to the girder over the door
        w = at(s * GIRDER, 0, END - 0.015)
        p.box("ov_splice", w @ at(0, 0.98, 0), (0.46, 2.36, 0.030), 0)
        bolts(p, w @ at(0, 0, -0.015, 180), [(a, b) for a in (-0.19, 0.19) for b in (1.12, 1.36, 1.60, 1.80, 2.04)], 0.030)
    p.done()


def magnet(p, z, lost=0.0, turn=(0, 0), seed=0):
    """One of the row that did the lifting: iron and winding set in pale resin, under an iron back on four studs, and two leads to the bars beside it.
    `lost`: how far it has dropped out of its resin, till its leads held it."""
    q = random.Random(seed)
    for a in (-0.30, 0.30):
        for b in (-0.26, 0.26):
            p.tube("ov_rod", (a, 0.60, z + b), (a, 0.945, z + b), 0.011, 6)
            stub(p, at(a, 0.931, z + b), 0.018, "ov_bolt")
    flat(p, "ov_yoke", (0, 0.575, z), (0.76, 0.075, 0.90))
    w = at(0, 0, z)
    if not lost:
        loft(p, "ov_pot", w @ at(0, 0.54, 0, 0, FACE), [(0.80, 0.94, 0.045, 0.0), (0.80, 0.94, 0.045, 0.28), (0.76, 0.90, 0.045, 0.31)], n=2)
        for a in (-0.25, 0.0, 0.25):
            flat(p, "ov_pole", (a, 0.228, z), (0.085, 0.012, 0.74))
        hold = [(0.42, 0.56, z - 0.17), (0.42, 0.56, z + 0.15)]
    else:
        # What is left of the resin: a rim, with the shape of what fell out of it.
        pierced(p, "ov_pot", w @ at(0, 0.385, 0, 0, FACE), rounded(0.80, 0.94, 0.045, 2), [[(x, y) for x, y in ((-0.31, -0.40), (0.33, -0.42), (0.31, 0.39), (-0.33, 0.41))]], 0.30, 0.004)
        flat(p, "ov_yoke", (0, 0.50, z), (0.66, 0.08, 0.84))
        c = at(q.uniform(-0.04, 0.10), 0.20 - lost, z + q.uniform(-0.06, 0.06), 0, turn[0], turn[1])
        p.box("ov_yoke", c @ at(0, 0.09, 0), (0.56, 0.07, 0.74), 0)
        for a in (-0.25, 0.0, 0.25):
            p.box("ov_pole", c @ at(a, -0.03, 0), (0.085, 0.20, 0.72), 0)
        for a in (-0.125, 0.125):  # and the winding, two flat coils of it
            for b in (-1, 1):
                p.box("ov_bus", c @ at(a, -0.02, b * 0.395), (0.21, 0.13, 0.06), 0.012)
            p.box("ov_bus", c @ at(a, -0.05, 0), (0.15, 0.10, 0.74), 0.012)
        for a, b in ((-0.21, 0.2), (0.16, -0.33)):  # crumbs of resin that came with it
            p.box("ov_pot", c @ at(a, -0.13, b, 30 * b), (0.16, 0.05, 0.10), 0.01)
        hold = [c @ Vector((0.27, 0.10, -0.30)), c @ Vector((0.27, 0.10, 0.31))]
    for k, (a, y) in enumerate(zip(hold, (0.72, 0.86))):
        a, e = Vector(a), Vector((BUS - 0.004, y, z + (-0.10, 0.12)[k]))
        if lost:
            pts = [a, a.lerp(e, 0.35) + Vector((0.05, 0.03, 0)), a.lerp(e, 0.7) + Vector((0.05, 0.05, 0)), e]
        else:
            low = q.uniform(0.34, 0.48)
            pts = [a, Vector((0.50, low + 0.05, a.z)), Vector((0.66, low, (a.z + e.z) / 2)), Vector((0.84, low + 0.12, e.z)), e]
        line = curve(pts, 0.13)
        rings = []
        for i, c_ in enumerate(line):
            way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            side = way.cross(Vector((0, 0, 1))).normalized()
            up_ = side.cross(way)
            rings.append([c_ + (side * math.cos(h * math.tau / 5) + up_ * math.sin(h * math.tau / 5)) * 0.015 for h in range(5)])
        skin(p, "cable", rings, smooth=True)


def magnets():
    p = Raw("Magnets")
    for k, z in enumerate(MAGNETS):
        magnet(p, z, seed=k)
    p.done()
    p = Raw("MagnetsLoose")
    for k, z in enumerate(MAGNETS):
        magnet(p, z, {2: 0.52, 3: 0.34}.get(k, 0.0), {2: (-24, 16), 3: (11, -7)}.get(k, (0, 0)), 20 + k)
    p.done()
    p = Raw("MagnetsFew")  # the last bay is shorter
    for k, z in enumerate(MAGNETS[:6]):
        magnet(p, z, {3: 0.62}.get(k, 0.0), (19, 20), 40 + k)
    p.done()


def rail_hung():
    """What holds the rail up at a ring frame: over either girder a saddle, a rod as thick as a wrist with a turnbuckle in it to level the rail by, a
    coupling half way, and a shoe bolted under the frame. Its middle is the rail's, z the frame's."""
    p = Raw("RailHang")
    for s in (-1, 1):
        x = s * GIRDER
        top = under_frame(RAIL[0] + x) - RAIL[1] - 0.038  # under the frame's flange, not in it
        lean = math.degrees(math.atan2(2.5, 12.0))  # as the roof does here
        for side in (-1, 1):  # the web is stiffened where the load comes
            for z in (-0.06, 0.06):
                flat(p, "ov_girder", (x + side * (WIDE / 4), (FOOT + HEAD) / 2, z), (WIDE / 2 - 0.02, HEAD - FOOT - THICK * 2, 0.022))
        flat(p, "ov_splice", (x, HEAD + 0.016, 0), (0.40, 0.032, 0.46))
        bolts(p, at(x, HEAD + 0.032, 0, 0, -FACE), [(a, b) for a in (-0.14, 0.14) for b in (-0.17, 0.17)], 0.028)
        for z in (-0.055, 0.055):  # two ears and a pin
            pierced(p, "ov_splice", at(x, HEAD + 0.03, z), [(-0.11, 0), (0.11, 0), (0.075, 0.20), (0.03, 0.26), (-0.03, 0.26), (-0.075, 0.20)], [], 0.028, 0.003)
        p.lathe("ov_bolt", at(x, HEAD + 0.19, 0, 0, FACE), [(0, -0.10), (0.036, -0.10), (0.036, 0.10), (0, 0.10)], 8)
        y0 = HEAD + 0.12
        p.lathe("ov_rod", at(x, y0, 0), [(0, 0), (0.055, 0.01), (0.060, 0.12), (0.040, 0.22), (0.040, 1.40)], 9)
        # The turnbuckle: a long eye forged round nothing, a right-hand thread in one end of it and a left in the other.
        a, b = y0 + 1.40, y0 + 2.16
        for u in (-1, 1):
            p.box("ov_splice", at(x, (a + b) / 2, u * 0.062), (0.050, b - a - 0.10, 0.026), 0.006)
        for y in (a + 0.03, b - 0.03):
            p.lathe("ov_splice", at(x, y, 0), [(0, -0.055), (0.070, -0.055), (0.082, -0.03), (0.082, 0.03), (0.070, 0.055), (0, 0.055)], 9)
            p.lathe("ov_bolt", at(x, y + (0.075 if y < (a + b) / 2 else -0.075) * -1, 0), [(0, -0.02), (0.060, -0.02), (0.060, 0.02), (0, 0.02)], 6)
        for y, u in ((a + 0.14, 1), (b - 0.20, -1)):
            p.tube("ov_rod", (x, y - 0.09, 0), (x, y + 0.09 + 0.05 * (u > 0), 0), 0.032, 8)
        half = (b + top) / 2
        p.tube("ov_rod", (x, b, 0), (x, top - 0.16, 0), 0.040, 9)
        p.lathe("ov_splice", at(x, half, 0), [(0.040, -0.16), (0.066, -0.15), (0.066, 0.15), (0.040, 0.16)], 6)
        # The shoe: a plate under the frame's flange, four bolts, ears.
        w = at(x, top, 0, 0, 0, lean)
        p.box("ov_splice", w @ at(0, -0.018, 0), (0.44, 0.036, 0.62), 0)
        bolts(p, w @ at(0, -0.036, 0, 0, FACE), [(a_, b_) for a_ in (-0.16, 0.16) for b_ in (-0.24, 0.24)], 0.032)
        for z in (-0.055, 0.055):
            pierced(p, "ov_splice", at(x, top, z), [(-0.12, 0.0), (0.12, 0.0), (0.075, -0.22), (0.03, -0.28), (-0.03, -0.28), (-0.075, -0.22)], [], 0.028, 0.003)
        p.lathe("ov_bolt", at(x, top - 0.20, 0, 0, FACE), [(0, -0.10), (0.036, -0.10), (0.036, 0.10), (0, 0.10)], 8)
        p.lathe("ov_rod", at(x, top - 0.28, 0), [(0.040, -0.10), (0.060, 0.0), (0.055, 0.12), (0, 0.13)], 9)
    p.done()

    # Every third frame: a strut to the side frame of the ship, or whatever swings under the rail would set it swinging too.
    p = Raw("RailSway")
    a, b = Vector((-GIRDER - WIDE / 2 - 0.02, 1.36, 0)), Vector((-18.5 - RAIL[0], 3.55, 0))
    for z in (-0.045, 0.045):
        q = Vector((0, 0, z))
        channel(p, a + q, b + q, 0.15, 0.055, 1 if z < 0 else -1, mat="ov_girder")
    way = b - a
    for k in range(1, 7):
        p.box("ov_splice", aim(a + way * (k / 7 - 0.006), a + way * (k / 7 + 0.006)), (0.13, 0.16, 0.075), 0)
    for c, s in ((a, 1), (b, -1)):
        flat(p, "ov_splice", (c.x + s * 0.03, c.y, 0), (0.030, 0.56, 0.44))
        pierced(p, "ov_splice", at(c.x, c.y, 0), [(0, -0.20), (-s * 0.62, -0.20 + s * -0.62 * way.y / way.x + 0.08), (-s * 0.62, 0.20 + s * -0.62 * way.y / way.x - 0.08), (0, 0.20)][::s], [], 0.022, 0)
        bolts(p, at(c.x + s * 0.015, c.y, 0, -90 * s), [(u, v) for u in (-0.15, 0.15) for v in (-0.20, 0.20)], 0.026)
    p.done()


def rail_plank():
    """Two boards across the feet of the girders, under the magnets, where a fitter lay on their back. They meant to come back: the lead of their lamp is
    still tied to the board, and the sack they had under their head is there."""
    p = Raw("RailPlank")
    y = FOOT + THICK
    for k, (z, skew, long) in enumerate(((-0.160, 0.5, 2.50), (0.158, -0.3, 2.46))):
        w = at(0.01 * k, y + 0.020, z, skew)
        p.box("ov_board", w, (long, 0.038, 0.285), 0.004)
        for s in (-1, 1):
            p.box("ov_rod", w @ at(s * (long / 2 - 0.03), 0, 0), (0.045, 0.043, 0.290), 0)
    # The sack: folded over twice, flat in the middle where a head was.
    rows = []
    for i in range(9):
        t = i / 8
        fat = 0.075 * math.sin(math.pi * min(1, max(0.05, t))) ** 0.45 + 0.004
        half = 0.13 + 0.012 * math.sin(t * 9)
        rows.append([Vector((-0.86 + 0.42 * t, y + 0.040 + v * fat * (1 - 0.35 * math.exp(-((u) / 0.4) ** 2)), 0.0 + u * half)) for u, v in ((-1, 0), (-0.8, 0.8), (-0.3, 1), (0.3, 1), (0.8, 0.8), (1, 0))])
    skin(p, "ov_sack", rows, smooth=True)
    line = curve([(0.62, y + 0.045, 0.20), (0.70, y + 0.045, 0.31), (0.72, y - 0.10, 0.325), (0.71, y - 0.62, 0.32), (0.74, y - 0.80, 0.30), (0.72, y - 0.92, 0.33)], 0.12)
    p.pipe("cable_pale", line, 0.007, 0, 5)
    p.lathe("cast_dark", at(0.72, y - 0.965, 0.33), [(0, -0.055), (0.022, -0.050), (0.024, 0.02), (0.012, 0.05), (0, 0.05)], 8)
    p.done()


def rail_stop():
    """The end of the way: a beam between the girders' feet, two rubber buffers on it. z 0 is the beam, what comes comes from +z."""
    p = Raw("RailStop")
    channel(p, (-GIRDER + 0.17, -0.02, 0), (GIRDER - 0.17, -0.02, 0), 0.24, 0.09, -1, mat="mill_yellow")
    for s in (-1, 1):
        flat(p, "ov_splice", (s * (GIRDER - 0.16), FOOT + THICK + 0.01, 0), (0.20, 0.020, 0.34))
        bolts(p, at(s * (GIRDER - 0.15), FOOT + THICK + 0.02, 0, 0, -FACE), [(0, -0.12), (0, 0.12)], 0.024)
        p.lathe("ov_bolt", at(s * 0.45, -0.02, 0.0, 0, FACE), [(0.10, 0), (0.10, 0.02), (0.05, 0.022), (0.05, 0.05)], 8)
        p.lathe("rubber", at(s * 0.45, -0.02, 0.04, 0, FACE), [(0.075, 0), (0.095, 0.03), (0.085, 0.13), (0.05, 0.17), (0, 0.18)], 10)
    p.done()


# --- the roof ---------------------------------------------------------------------------------------------------------

BARS = [round(-5.4 + 1.54 * k, 2) for k in range(8)]  # the long bars of one slope, from the ridge down: how far from its middle
DEEPER = (1, 4, 7)  # of those, the ones that carry something
LIE = math.degrees(math.atan2(2.5, 12.0))
PIPES = ((10.20, 29.72, 0.25, "lagging"), (10.80, 29.62, 0.14, "mill_pipe"), (11.18, 29.55, 0.09, "ov_pipe_old"))  # x, y, how fat, and in what
LADDER = (-10.6, 29.62)  # and the cables on the other side


def slope_of(s):
    """One half of the roof from below: x down the slope from its middle, y along the hall, z down into it. The plate is at -0.12, the bars' feet at 0.15."""
    w = at(s * 6.0, 31.25, 0, 0, 0, -s * LIE)
    return w @ at(0, 0, 0, 0, FACE) @ (Matrix.Identity(4) if s > 0 else Matrix.Diagonal((-1, -1, 1, 1)))


def drape(p, w, x0, x1, ya, yb, seed, z=0.158, sag=0.12, mat="ov_cloth", pin=0.8, falls=0.0, down=Vector((0, -1, 0))):
    """A width of thick grey cloth pinned up along both its long edges, from ya to yb, slack between: it keeps the noise and the warm in. `falls`: so much of
    it, from yb back, has come off its pins and hangs, `down` being where that is as p has it."""
    long, wide, sign = abs(yb - ya), x1 - x0, 1 if yb > ya else -1
    pinned = long - falls
    n = max(1, round(pinned / pin))
    us, vs_ = (0.0, 0.045, 0.22, 0.5, 0.78, 0.955, 1.0), [k / (n * 3) for k in range(n * 3 + 1)]
    push, slot, hem = Vector((seed * 2.3, seed * 0.7, 0.4)), p._slot(mat), p._slot("ov_hem")
    say = lambda x, y, k=0.0: noise.noise(Vector((x, y, k)) + push)  # noqa: E731

    def spot(u, v):
        s = v * pinned
        k, edge = math.sin(math.pi * v * n) ** 2, math.exp(-min(u, 1 - u) * wide / 0.17)
        deep = sag * (0.75 + 0.9 * say(s * 0.45, 1.0))
        out = z + deep * math.sin(math.pi * u) ** 0.8 + 0.034 * k * edge + 0.022 * say(u * wide * 1.7, s * 2.4, 2.0) * math.sin(math.pi * u)
        return w @ Vector((x0 + wide * u + (0.030 if u < 0.5 else -0.030) * k * edge, ya + sign * s, out))

    rows = [([spot(u, v) for u in us], [(u * wide, v * pinned) for u in us]) for v in vs_]
    if falls:
        last, along = rows[-1][0], (w.to_3x3() @ Vector((0, sign, 0))).normalized()
        m = max(3, round(falls / 0.22))
        middle = (last[0] + last[-1]) / 2
        for j in range(1, m + 1):
            d = falls * j / m
            free, line = min(1.0, d / 0.7), []
            for i, u in enumerate(us):
                a = last[i].lerp(middle, 0.20 * free + 0.05 * say(d, 3.0))
                fold = 0.10 * math.sin(u * 10.5 + seed) + 0.05 * math.sin(u * 21 + seed * 2)
                line.append(a + along * (0.09 * (1 - math.exp(-d * 6)) + fold * free) + down * (d * (1 - 0.03 * say(u * 3, 5.0))))
            rows.append((line, [(u * wide, pinned + d) for u in us]))
    seen = w @ Vector(((x0 + x1) / 2, (ya + yb) / 2, 60))
    for back in ((False, True) if falls else (False,)):
        pts = [[p.bm.verts.new(q if not back else q + (w.to_3x3() @ Vector((0, 0, -0.02))) + (w.to_3x3() @ Vector((0, 0.012 * sign, 0)))) for q in line] for line, _ in rows]
        for j in range(len(rows) - 1):
            if back and j < n * 3 - 2:
                continue
            for i in range(len(us) - 1):
                ring = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                ring = ring if (sign > 0) != back else ring[::-1]
                f = p.bm.faces.new([pts[a][b] for a, b in ring])
                f.material_index, f.smooth = hem if i in (0, len(us) - 2) or j == len(rows) - 2 else slot, True
                p.lay(f, [rows[a][1][b] if (sign > 0) != back else (-rows[a][1][b][0], rows[a][1][b][1]) for a, b in ring])
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + f.normal if falls else seen))


def washers(p, w, x, ys, seed, z=0.166, lost=0.05):
    q = random.Random(seed)
    for y in ys:
        if q.random() > lost:
            p.lathe("ov_washer", w @ at(x + q.uniform(-0.012, 0.012), y + q.uniform(-0.03, 0.03), z, 0, FACE), [(0.052, -0.012), (0.044, 0.006), (0, 0.009)], 7)


def bead(p, w, a, b, wide=0.026, mat="ov_weld"):
    """A run of weld lying on plate that faces +z of w: pale, where nobody painted after it was looked at."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    way = (b - a).normalized()
    side = Vector((-way.y, way.x, 0)) * wide / 2
    skin(p, mat, [[w @ (c + side * u + Vector((0, 0, v))) for u, v in ((-1, -0.002), (-0.5, 0.007), (0.5, 0.007), (1, -0.002))] for c in (a, b)])


def roof(name, bare=(), falls=None, new=(), seed=0):
    """Eight metres of the roof, between two rings: plate, its long bars, and the cloth under them. Widths of cloth are counted from the ridge
    down, 0 to 6, on side -1 or 1, in halves 0 and 1. `bare`: which are gone; `falls`: which hang down, and by how much; `new`: where plate was let in."""
    p, falls = Raw(name), falls or {}
    q = random.Random(seed)
    for s in (-1, 1):
        w = slope_of(s)
        flat_ = lambda mat, c, size: p.box(mat, w @ at(*c), size, 0)  # noqa: E731, B023
        flat_("shadow", (0, 0, -0.26), (12.7, BAY + 0.1, 0.05))
        edges = [-6.13, *BARS, 6.13]
        for i, (a, b) in enumerate(zip(edges, edges[1:])):  # plate, welded along every bar
            k = i - 1
            for h in (0, 1):
                here = (k, s, h)
                mat = "ov_plate_new" if here in new else "ov_plate"
                sheet_(p, mat, w @ at(0, 0, -0.12), a, b, -4.0 + 4 * h, 4 * h, 3, 5, seed + i * 3 + h, 0.012)
                if here in bare or here in falls or k in (-1, 7):
                    for x in (a + 0.022, b - 0.022):
                        bead(p, w @ at(0, 0, -0.12), (x, -4 + 4 * h), (x, 4 * h))
                    bead(p, w @ at(0, 0, -0.12), (a, 0.02 - 0.04 * (1 - h)), (b, 0.02 - 0.04 * (1 - h)), 0.034)
                    if here in new:  # let in by hand: a seam all round, that nobody ground down
                        for y in (-3.55 + 4 * h, -0.40 + 4 * h):
                            bead(p, w @ at(0, 0, -0.115), (a, y), (b, y), 0.050)
        for k, x in enumerate(BARS):
            deep = 0.62 if k in DEEPER else 0.26
            flat_("ov_bar", (x, 0, -0.12 + deep / 2), (0.018, BAY, deep))
            flat_("ov_bar", (x, 0, -0.12 + deep), (0.20 if deep > 0.3 else 0.12, BAY, 0.022))
            for y in (-3.96, 3.96):  # it goes on through a notch in the ring, and a plate either side of it closes the notch
                flat_("ov_bar", (x, y, 0.03), (0.40, 0.014, 0.30))
        for k, (a, b) in enumerate(zip(BARS, BARS[1:])):
            for h in (0, 1):
                here = (k, s, h)
                if here in bare or here in new:
                    continue
                y0, y1 = (-3.62, 0.05) if h == 0 else (-0.02, 3.62)
                ends = (y0, y1) if q.random() < 0.5 else (y1, y0)
                old = q.random()
                drape(p, w, a + 0.012, b - 0.012, *ends, seed * 31 + k * 7 + h + s, 0.150 + 0.006 * h, q.uniform(0.07, 0.17), "ov_cloth" if old < 0.62 else "ov_cloth_old" if old < 0.88 else "ov_cloth_pale", falls=falls.get(here, 0.0))
        for k, x in enumerate(BARS):
            for h in (0, 1):
                if all((c, s, h) in bare or (c, s, h) in new for c in (k - 1, k) if 0 <= c < 7):
                    continue
                for u in ((-0.075, 0.075) if k in DEEPER else (0.0,)):
                    washers(p, w, x + u, [-3.52 + 4 * h * 0.9 + 0.78 * j for j in range(5)], seed * 5 + k * 2 + h + s, 0.170 if k not in DEEPER else 0.166)
    # The ridge: one deep girder down the middle of her.
    p.box("ov_bar", at(0, 31.75, 0), (0.030, 0.95, BAY), 0)
    for y, wide in ((31.36, 0.90), (32.22, 0.60)):
        p.box("ov_bar", at(0, y, 0), (wide, 0.034, BAY), 0)
    for z in (-2.0, 0.0, 2.0):
        p.box("ov_bar", at(0, 31.75, z), (0.80, 0.80, 0.016), 0)
    if new:
        k, s, h = sorted(new)[len(new) // 2]
        mark(p, slope_of(s) @ at((BARS[k] + BARS[k + 1]) / 2, -2 + 4 * h, -0.10, 0, 0, 90 if s > 0 else -90), "renewed", 0.62)
    p.done()


def crowns():
    roof("Crown", bare={(5, 1, 0)}, falls={(2, -1, 1): 0.9}, seed=1)
    roof("CrownTorn", bare={(2, -1, 0), (3, -1, 0), (3, -1, 1), (4, -1, 0), (1, 1, 1), (5, -1, 1)}, falls={(2, -1, 1): 2.6, (1, 1, 0): 1.7}, seed=2)
    roof("CrownOld", bare={(0, 1, 0), (0, 1, 1), (4, 1, 1), (5, 1, 1), (6, 1, 1)}, falls={(4, 1, 0): 2.1, (3, -1, 0): 0.7}, seed=3)
    roof("CrownNew", bare={(1, 1, 0), (1, 1, 1)}, new={(k, 1, h) for k in (2, 3, 4) for h in (0, 1)}, falls={(5, 1, 0): 1.2}, seed=4)


def roof_pipes():
    """What runs the length of the roof: three pipes to the right on one hanger, and the lamps' cables to the left in a ladder. Each goes through every ring in a
    collar of its own."""
    p = Raw("RoofPipes")
    for x, y, r, mat in PIPES:
        joint = {"lagging": 1.4, "mill_pipe": -0.4, "ov_pipe_old": 2.6}[mat]
        pipe(p, [(x, y, -4), (x, y, 4)], r, mat, [((x, y, joint), (0, 0, 1))], [((x, y, z), (0, 0, 1)) for z in (-3.2, -1.0, 2.6)] if mat == "lagging" else (), sides=10)
        for s in (-1, 1):
            p.lathe("ov_bar", at(x, y, s * 4, 0, FACE * -s), [(r + 0.16, 0.016), (r + 0.16, 0.030), (r + 0.035, 0.034), (r + 0.030, 0.09), (r - 0.002, 0.092)], 10)
    for z in (-1.9, 2.0):
        a, b = PIPES[0][0] - 0.40, PIPES[2][0] + 0.22
        low = PIPES[0][1] - 0.30
        channel(p, (a, low - 0.05, z), (b, low - 0.05, z), 0.10, 0.05, 1, mat="ov_bar")
        for x, y, r, _ in PIPES[1:]:
            p.box("ov_bar", at(x, (low + y - r) / 2, z), (0.06, max(0.02, y - r - low), 0.05), 0)
        for x in (a + 0.05, b - 0.05):
            top = 30.0 + (12.0 - x) * 2.5 / 12.0 - 0.27
            p.tube("ov_rod", (x, low - 0.125, z), (x, top + 0.07, z), 0.014, 6)
            p.box("ov_bar", at(x, top + 0.07, z, 0, 0, -LIE), (0.13, 0.012, 0.13), 0)  # a plate through the cloth, on the bars' own feet
            stub(p, at(x, low - 0.10, z, 0, 180), 0.024, "ov_bolt")
        for x, y, r, mat in PIPES:
            strap(p, (x, y, z), (0, 0, 1), r + 0.001, 0.06, sides=10)
    x, y = LADDER
    q = random.Random(9)
    for s in (-1, 1):
        p.box("alu", at(x + s * 0.24, y, 0), (0.008, 0.10, BAY), 0)
    for k in range(16):
        p.box("alu", at(x, y - 0.035, -3.75 + k * 0.5), (0.48, 0.016, 0.035), 0)
    for i in range(8):
        r, u, m = q.uniform(0.016, 0.034), (i + 0.5) / 8 - 0.5, q.uniform(0, 9)
        line = [Vector((x + u * 0.42 + 0.02 * math.sin(j * 0.9 + m) * (0 < j < 12), y - 0.02 + r, -4 + BAY * j / 12)) for j in range(13)]
        skin(p, q.choice(("cable", "cable", "cable_pale")), [[c + Vector((math.cos(h * math.tau / 5), math.sin(h * math.tau / 5), 0)) * r for h in range(5)] for c in line], smooth=True)
    for z in (-2.6, 0.4, 3.0):
        p.box("ov_bar", at(x, y - 0.07, z), (0.66, 0.045, 0.045), 0)
        for s in (-1, 1):
            top = 30.0 + (12.0 + x + s * 0.30) * 2.5 / 12.0
            p.tube("ov_rod", (x + s * 0.30, y - 0.11, z), (x + s * 0.30, top - 0.17, z), 0.011, 6)
            p.box("ov_bar", at(x + s * 0.30, top - 0.18, z, 0, 0, LIE), (0.11, 0.012, 0.11), 0)
    p.done()


# --- the slopes over the walls ---------------------------------------------------------------------------------------------

FALLS = Vector((0, -11.0, 8.0)).normalized()  # straight down, as a slope has it
UP_TO = (0.28, SLOPE / 2, SLOPE - 0.28)


def ribs(p, stops=STOPS):
    """The slope's own frames, and the three girts across them."""
    for x in stops:
        rib(p, at(), x, -0.2, SLOPE + 0.2)
    for y in UP_TO:
        p.box("mill_frame", at(0, y, 0.012), (8.0, 0.32, 0.020), 0)
        for s in (-1, 1):
            p.box("mill_frame", at(0, y + s * 0.15, -0.150), (8.0, 0.020, 0.30), 0)  # behind the flange: a lip before it catches light as a white wire


def clad_slope(p, gone=(), falls=None, seed=0, new=()):
    """Plate between the frames, and cloth over it: four widths, an upper and a lower length of each. `gone`: (width, 0 lower or 1 upper)."""
    q, falls = random.Random(seed), falls or {}
    p.box("shadow", at(0, SLOPE / 2, -0.42), (BAY + 0.1, SLOPE + 0.5, 0.04), 0)
    lines = (-3.98, *STOPS, 3.98)
    for k, (a, b) in enumerate(zip(lines, lines[1:])):
        fit.plating(p, at(), a + 0.014, b - 0.014, -0.25, SLOPE + 0.25, "ov_plate", seams=(3.1, 6.2, 10.4), fine=4.5)
        for h in (0, 1):
            if (k, h) in gone:
                continue
            y0, y1 = (UP_TO[h] + 0.20, UP_TO[h + 1] - 0.20)
            fall, old = falls.get((k, h), 0.0), q.random()
            drape(p, at(), a + (0.02 if a > -3.9 else 0.10), b - (0.02 if b < 3.9 else 0.10), y1, y0, seed * 13 + k * 3 + h, 0.012, q.uniform(0.10, 0.19), "ov_cloth" if old < 0.6 else "ov_cloth_old" if old < 0.85 else "ov_cloth_pale", 0.76, fall, FALLS)
            n = round((y1 - y0 - fall) / 0.76)
            for x in (a + 0.055 if a > -3.9 else a + 0.14, b - 0.055 if b < 3.9 else b - 0.14):
                washers(p, at(), x, [y1 - 0.03 - (y1 - y0 - fall - 0.06) * j / n for j in range(n + 1)], seed + k * 5 + h, 0.034)


def slope_pipes(p):
    for x, r, mat, y0, y1 in ((-1.35, 0.20, "lagging", 0.95, SLOPE - 1.0), (-0.62, 0.12, "mill_pipe", 1.5, SLOPE - 1.7)):  # out of the plate and back into it
        pipe(p, [(x, y0, -DEEP - 0.02), (x, y0, 0.36), (x, y1, 0.36), (x, y1, -DEEP - 0.02)], r, mat, [((x, y, 0.36), (0, 1, 0)) for y in (4.4, 9.2)], [((x, y, 0.36), (0, 1, 0)) for y in (3.3, 7.8)] if mat == "lagging" else (), 2.4, 14)
        for y in (y0, y1):
            through(p, x, y, r)
    for y in (2.2, 6.0, 11.4):
        channel(p, (-1.95, y, 0.13), (-0.02, y, 0.13), 0.12, 0.05, -1, 0.008)
        strap(p, (-1.35, y, 0.36), (0, 1, 0), 0.20, 0.06, sides=14)
        strap(p, (-0.62, y, 0.36), (0, 1, 0), 0.12, 0.05, sides=12)


def shoulders():
    p = Raw("ShoulderSolid")
    clad_slope(p, gone={(1, 0), (1, 1)}, falls={(3, 0): 0.8}, seed=11)
    ribs(p)
    slope_pipes(p)
    p.done()

    p = Raw("ShoulderCloth")
    clad_slope(p, falls={(1, 1): 0.6}, seed=14)
    ribs(p)
    p.done()

    p = Raw("ShoulderBare")  # here most of it has come away, and it can be seen how she is made
    clad_slope(p, gone={(0, 0), (1, 0), (2, 0), (2, 1)}, falls={(1, 1): 2.9, (3, 0): 2.2}, seed=12)
    ribs(p)
    lane(p, 5.55, 0.30, 21, n=6)
    fit.box(p, at(1.0, 8.5, -DEEP + 0.13), 0.60, 0.80, 0.22, "mill_grey", 3, 5, None)
    p.done()

    p = Raw("ShoulderPatch")  # and here something came through her: she was closed with one plate, thicker than she is
    clad_slope(p, gone={(1, 1), (2, 1), (2, 0)}, falls={(1, 0): 1.3}, seed=13)
    ribs(p, (-2.0, 2.0))
    w, c = 2.9, (0.35, 9.4)
    rib(p, at(), 0.0, -0.2, 7.3)
    rib(p, at(), 0.0, 11.5, SLOPE + 0.2)
    line = [(c[0] + x, c[1] + y) for x, y in rounded(w, 3.7, 0.28, 4)]
    pierced(p, "ov_plate_new", at(0, 0, -DEEP + 0.128), line, [], 0.020, 0.004)
    ring = [(c[0] + x, c[1] + y) for x, y in rounded(w + 0.02, 3.72, 0.29, 4)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        bead(p, at(0, 0, -DEEP + 0.132), a, b, 0.055)
    for x in (-0.55, 0.35, 1.25):  # and what stiffens it is what there was: channels
        channel(p, (x, 7.75, -DEEP + 0.20), (x, 11.05, -DEEP + 0.20), 0.16, 0.07, 1, mat="ov_splice")
    mark(p, at(0.80, 9.7, -DEEP + 0.139), "renewed", 0.40, 90)
    p.done()


def windows():
    """The slope where the sun comes in: four slots through the hull. Each has a coaming a hand deep, in that a frame of its own with a groove round it for what
    ran down the glass, clips that hold it in, and outside a shutter that comes down in slats. `ShoulderShut`: two of those stuck on their way."""
    high = SLOPE * 0.40
    slots = [(x, y) for x in (-1.68, 1.68) for y in (SLOPE * 0.28, SLOPE * 0.72)]
    for name, down in (("ShoulderWindow", {}), ("ShoulderShut", {1: 0.55, 2: 0.40})):
        p = Raw(name)
        hole = [[(x + a, y + b) for a, b in rounded(1.90, high, 0.42, 5)] for x, y in slots]
        pierced(p, "ov_plate", at(0, 0, -DEEP), [(-4.02, -0.32), (4.02, -0.32), (4.02, SLOPE + 0.32), (-4.02, SLOPE + 0.32)], hole, 0.05, 0.004)
        for k, (x, y) in enumerate(slots):
            bezel(p, "mill_frame", at(x, y, -DEEP), (2.06, high + 0.16, 0.50), (1.90, high, 0.42), 0.32, 0.008, n=5)
            bezel(p, "ov_sash", at(x, y, -0.335), (1.86, high - 0.04, 0.40), (1.76, high - 0.14, 0.35), 0.075, 0.006, n=5)
            p.box("glass", at(x, y, -0.32), (1.80, high - 0.08, 0.02), 0)
            for v in (-high / 6, high / 6):
                p.box("ov_sash", at(x, y + v, -0.293), (1.78, 0.055, 0.060), 0)
            for sx in (-1, 1):
                for j in range(6):
                    v = (j - 2.5) * 0.88
                    p.box("ov_clip", at(x + sx * 0.905, y + v, -0.250), (0.115, 0.075, 0.018), 0)
                    stub(p, at(x + sx * 0.925, y + v, -0.241, 0, FACE), 0.016, "ov_bolt")
                for j in range(4):  # brackets back to the plate
                    p.box("mill_frame", at(x + sx * 1.09, y + (j - 1.5) * 1.5, -DEEP + 0.12), (0.14, 0.016, 0.24), 0)
            # What gathered at the foot of the frame went out by here.
            p.box("ov_sash", at(x, y - high / 2 - 0.115, -0.07), (1.50, 0.012, 0.10), 0)
            p.box("ov_sash", at(x, y - high / 2 - 0.085, -0.022), (1.50, 0.060, 0.010), 0)
            pipe(p, [(x + 0.60, y - high / 2 - 0.12, -0.07), (x + 0.60, y - high / 2 - 0.30, -0.07), (x + 0.60, y - high / 2 - 0.30, -DEEP - 0.01)], 0.018, "steel", sides=6)
            if k in down:
                n = round(high * down[k] / 0.26)
                for j in range(n):
                    p.box("ov_shutter", at(x, y + high / 2 - 0.10 - j * 0.26, -DEEP - 0.14, 0, 9), (2.02, 0.285, 0.022), 0)
                p.box("ov_shutter", at(x, y + high / 2 - 0.10 - n * 0.26 + 0.06, -DEEP - 0.13), (2.02, 0.09, 0.05), 0)
        for x in (-3.36, 0.0, 3.36):
            rib(p, at(), x, -0.2, SLOPE + 0.2)
        for y in UP_TO:
            p.box("mill_frame", at(0, y, -0.05), (8.0, 0.30, 0.020), 0)
            for s in (-1, 1):
                p.box("mill_frame", at(0, y + s * 0.15, -0.15), (8.0, 0.020, 0.30), 0)
        p.done()


# --- the high lamps -----------------------------------------------------------------------------------------------------

def chain(p, a, b, size=0.075, mat="ov_chain"):
    """A chain pulled straight: each link crosswise in the next."""
    a, b = Vector(a), Vector(b)
    way = b - a
    n = max(2, round(way.length / (size * 1.55)))
    w = aim(a, b)
    for k in range(n):
        y = (k + 0.5) / n * way.length - way.length / 2
        p.box(mat, w @ at(0, y, 0, 90 * (k % 2)), (size, way.length / n * 1.30, size * 0.26), 0)


def lamp_bar(p, w, lit):
    """Five metres of light in a folded steel tray with its gear on its back. Its glass is where the old one's was."""
    loft(p, "ov_lamp_case", w @ at(0, 0, -2.5), [(1.20, 0.10, 0.02, 0.0, 0, 0.02), (1.20, 0.10, 0.02, 5.0, 0, 0.02)], n=2)
    rows = [[w @ Vector((x, y, z)) for x, y in ((-0.60, 0.06), (0.60, 0.06), (0.44, 0.26), (-0.44, 0.26))] for z in (-2.48, 2.48)]
    skin(p, "ov_lamp_case", rows)
    p.box("strip" if lit else "strip_dead", w @ at(0, -0.015, 0), (0.62, 0.05, 4.7), 0)  # a finger below the tray, or it lights nothing
    for s in (-1, 1):  # the lips that keep it from blinding whoever looks along the hall
        p.box("ov_lamp_case", w @ at(s * 0.345, -0.045, 0, 0, 0, s * 14), (0.012, 0.13, 4.8), 0)
        p.box("ov_lamp_case", w @ at(0, -0.035, s * 2.41), (0.70, 0.11, 0.012), 0)
    for k in range(9):
        p.box("ov_lamp_case", w @ at(0, 0.31, -1.9 + k * 0.475), (0.66, 0.10, 0.012), 0)
    p.box("ov_lamp_gear", w @ at(0.10, 0.335, -0.9), (0.30, 0.15, 1.20), 0.012)
    for z in (-1.8, 1.8):
        p.box("ov_splice", w @ at(0, 0.275, z), (0.98, 0.030, 0.10), 0)


def lamps():
    top = 30.0 + (12.0 - 9.0) * 2.5 / 12.0 - 26.0 - 0.27  # the foot of the bar it hangs from
    for name, lit in (("LightBar", True), ("LightBarOut", False), ("LightBarOne", False)):
        p = Raw(name)
        one = name == "LightBarOne"
        w = at() if not one else at(0, 0.95, 1.8) @ at(0, 0, 0, 0, 31) @ at(0, -0.95, -1.8)
        lamp_bar(p, w, lit)
        for z in (-1.8, 1.8):
            ring = Vector((0, 0.95, z))
            if one and z < 0:  # its shackle opened: the chain is still up there
                chain(p, (0.0, top, z), (0.03, 1.9, z + 0.02))
                ring = w @ ring
            else:
                chain(p, ring, (0, top, z))
            for s in (-1, 1):
                chain(p, w @ Vector((s * 0.44, 0.29, z)), ring, 0.055)
            p.lathe("ov_rod", aim(ring - Vector((0, 0, 0.02)), ring + Vector((0, 0, 0.02))), [(0.05, -0.016), (0.075, -0.016), (0.075, 0.016), (0.05, 0.016), (0.05, -0.016)], 8)
            if not (one and z < 0):
                p.box("ov_splice", at(0, top, z), (0.20, 0.03, 0.16), 0)
        # Its cable, tied to the chain here and there; and where that failed, all that weight on it.
        a = w @ Vector((0.10, 0.40, -1.45))
        if one:
            line = curve([a, a + Vector((0.02, 0.45, 0.05)), Vector((0.10, 2.3, -1.72)), Vector((0.06, 3.4, -1.80)), Vector((0.05, top, -1.8))], 0.30)
        else:
            line = curve([a, Vector((0.14, 0.75, -1.50)), Vector((0.10, 1.15, -1.74)), Vector((0.16, 1.9, -1.86)), Vector((0.05, 2.7, -1.78)), Vector((0.15, 3.5, -1.88)), Vector((0.05, top, -1.80))], 0.30)
        p.pipe("cable", line, 0.022, 0, 6)
        p.done()


# --- the crane -------------------------------------------------------------------------------------------------------------

SPAN = 15.0  # from its middle to either rail


def crane():
    """The bridge crane: two plate girders across the hall that thin toward their ends, a carriage at each end on two wheels, a crab between them with the
    winding gear, a cab under one girder, and along the other a way for whoever oiled it. y 0 is the middle of its girders."""
    p = Raw("Crane")
    top, low, ends = 0.75, -0.75, [(-14.75, -0.22), (-13.4, -0.22), (-11.2, -0.75), (11.2, -0.75), (13.4, -0.22), (14.75, -0.22)]
    foot = lambda x: next(a[1] + (b[1] - a[1]) * (abs(x) - a[0]) / (b[0] - a[0]) for a, b in zip(ends[3:], ends[4:]) if a[0] <= abs(x) <= b[0]) if abs(x) > 11.2 else low  # noqa: E731
    for s in (-1, 1):
        z = s * 1.5
        for side in (-1, 1):
            w = at(0, 0, z + side * 0.24, 0 if side > 0 else 180)
            xs = [-11.2 + 1.6 * k for k in range(15)]
            for k, (a, b) in enumerate(zip(xs, xs[1:])):
                sheet_(p, "ov_crane", w, a, b, low + 0.03, top - 0.03, 4, 3, k + 40 * s + side * 7, 0.007)
            for t in (-1, 1):
                line = [(t * 11.2, low + 0.02), (t * 13.4, -0.20), (t * 14.75, -0.20), (t * 14.75, top - 0.02), (t * 11.2, top - 0.02)]
                p.slab("ov_crane", w, line if t > 0 else line[::-1], 0.010, 0)
            for x in xs:  # where a plate inside is welded through, and flats outside where the wheels of the crab come
                p.box("ov_crane", w @ at(x, 0, 0.055), (0.012, 1.44, 0.11), 0)
            p.box("ov_crane", w @ at(0, 0.26, 0.035), (22.4, 0.012, 0.07), 0)
        # Flanges: the lower follows the web up to where it sits on its carriage.
        p.box("ov_crane", at(0, top, z), (29.5, 0.036, 0.72), 0)
        skin(p, "ov_crane", [[Vector((x, y + v, z + u)) for u, v in ((-0.34, -0.036), (0.34, -0.036), (0.34, 0), (-0.34, 0))] for x, y in ends])
        p.box("ov_wheel", at(0, top + 0.055, z), (28.4, 0.075, 0.075), 0)
        for x in (-6.4, 6.4):  # each girder came in three lengths
            p.box("ov_crane", at(x, low - 0.030, z), (0.90, 0.022, 0.62), 0)
            bolts(p, at(x, low - 0.041, z, 0, FACE), [(a, b) for a in (-0.36, -0.18, 0.18, 0.36) for b in (-0.24, 0.24)], 0.026)
            for side in (-1, 1):
                w = at(x, -0.10, z + side * 0.252, 0 if side > 0 else 180)
                p.box("ov_crane", w @ at(0, -0.12, 0), (0.88, 0.80, 0.016), 0)
                bolts(p, w @ at(0, -0.12, 0.008), [(a, b) for a in (-0.34, -0.16, 0.16, 0.34) for b in (-0.30, -0.10, 0.10, 0.30)], 0.024)
    for s in (-1, 1):  # the carriages
        x = s * SPAN
        for u in (-0.27, 0.27):
            sheet = [(-2.55, -0.42), (2.55, -0.42), (2.70, -0.20), (2.70, 0.16), (-2.70, 0.16), (-2.70, -0.20)]
            p.slab("ov_crane", at(x + u, 0, 0, 90), sheet, 0.016, 0)
        for y in (0.16, -0.30):
            p.box("ov_crane", at(x, y, 0), (0.64, 0.026, 5.40), 0)
        for z in (-1.9, 1.9):
            p.lathe("ov_wheel", at(x, -0.78, z, 0, 0, 90), [(0, -0.12), (0.10, -0.12), (0.12, -0.06), (0.36, -0.05), (0.37, -0.14), (0.47, -0.14), (0.47, -0.10), (0.42, -0.085), (0.42, 0.085), (0.47, 0.10), (0.47, 0.14), (0.37, 0.14), (0.36, 0.05), (0.12, 0.06), (0.10, 0.12), (0, 0.12)], 20)
            for u in (-0.21, 0.21):  # the box it runs in, open below
                pierced(p, "ov_crane", at(x + u, -0.62, z, 90), [(-0.56, 0.22), (0.56, 0.22), (0.56, -0.12), (0.36, -0.30), (-0.36, -0.30), (-0.56, -0.12)], [], 0.020, 0.003)
                p.lathe("ov_bolt", at(x + u + 0.012 * (1 if u > 0 else -1), -0.78, z, 0, 0, -90 if u > 0 else 90), [(0.13, 0), (0.13, 0.03), (0.06, 0.04), (0.06, 0.07), (0, 0.07)], 10)
            for t in (-1, 1):  # what pushes a dropped bolt off the rail before the wheel finds it
                p.box("ov_bolt", at(x, -0.93, z + t * 0.60, 0, t * 16), (0.30, 0.46, 0.014), 0)
                p.box("rubber", at(x, -1.13, z + t * 0.665, 0, t * 16), (0.26, 0.12, 0.022), 0)
        for t in (-1, 1):
            p.lathe("ov_bolt", at(x, -0.05, t * 2.70, 0, FACE * t), [(0.16, 0), (0.16, 0.03), (0.08, 0.035), (0.08, 0.08)], 10)
            p.lathe("rubber", at(x, -0.05, t * 2.70, 0, FACE * t), [(0.12, 0.06), (0.15, 0.10), (0.13, 0.22), (0.06, 0.28), (0, 0.29)], 11)
        # What drives it: a motor lying along the girder, and its box.
        p.lathe("ov_gear", at(x - s * 1.05, 0.98, -0.62, 0, 0, 90), [(0, -0.42), (0.17, -0.42), (0.20, -0.38), (0.20, 0.30), (0.15, 0.36), (0, 0.36)], 12)
        p.box("ov_gear", at(x - s * 0.42, 0.98, -0.62), (0.34, 0.52, 0.46), 0.02)
        p.box("ov_crane", at(x - s * 0.80, 0.73, -0.62), (1.20, 0.05, 0.60), 0)
    crab(p)
    cab(p)
    way(p)
    for s, turn in ((-1, 180), (1, 0)):  # what it is and what it lifts: on both sides of it, for whoever stands below
        w = at(0, -0.24, s * 1.5 + s * 0.2465, turn)
        mark(p, w @ at(-4.0, 0, 0), "lifts20", 0.80, laid=True)
        mark(p, w @ at(4.0, 0, 0), "crane4", 0.80, laid=True)
    p.done()


def crab(p):
    """What runs across on the girders and winds: over where the hook hangs."""
    c = -4.0
    for z in (-1.5, 1.5):
        p.box("ov_gear", at(c, 1.06, z), (3.0, 0.24, 0.30), 0)
        for x in (-1.1, 1.1):
            p.lathe("ov_wheel", at(c + x, 0.98, z, 0, FACE), [(0, -0.09), (0.19, -0.09), (0.19, 0.06), (0.235, 0.06), (0.235, 0.09), (0, 0.09)], 14)
    for x in (-1.40, 1.40):
        p.box("ov_gear", at(c + x, 1.12, 0), (0.20, 0.34, 3.0), 0)
    for a, b in ((-1.45, -0.62), (0.62, 1.45)):  # its floor, open in the middle where the ropes go down
        p.box("ov_gear", at(c + (a + b) / 2, 1.27, 0), (b - a, 0.020, 2.9), 0)
    # The drum: grooved, the rope still on it, a bearing at either end.
    turns = [(0.42 + 0.022 * (k % 2), -0.95 + k * 0.10) for k in range(20)]
    p.lathe("ov_wheel", at(c, 1.82, 0, 0, FACE), [(0, -1.16), (0.56, -1.16), (0.56, -1.10), (0.42, -1.08), *turns, (0.42, 1.08), (0.56, 1.10), (0.56, 1.16), (0, 1.16)], 20)
    for z in (-1.28, 1.28):
        pierced(p, "ov_gear", at(c, 1.27, z), [(-0.42, 0), (0.42, 0), (0.20, 0.72), (-0.20, 0.72)], [], 0.07, 0.004)
        p.lathe("ov_bolt", at(c, 1.82, z + (0.035 if z > 0 else -0.035), 0, FACE if z > 0 else -FACE), [(0.15, 0), (0.15, 0.03), (0.07, 0.05), (0, 0.05)], 10)
    p.box("ov_gear", at(c - 1.02, 1.62, 0.86), (0.62, 0.66, 0.62), 0.03)
    p.lathe("ov_gear", at(c - 1.02, 1.62, -0.18, 0, FACE), [(0, -0.62), (0.26, -0.62), (0.30, -0.56), (0.30, 0.56), (0.24, 0.64), (0.10, 0.66), (0.10, 0.76)], 16)
    for k in range(6):
        p.lathe("ov_gear", at(c - 1.02, 1.62, -0.52 + k * 0.14, 0, FACE), [(0.30, -0.012), (0.335, -0.012), (0.335, 0.012), (0.30, 0.012)], 14)
    p.box("mill_grey", at(c + 1.08, 1.60, -0.75), (0.46, 0.66, 0.80), 0.02)
    p.pipe("cable", [(c + 1.08, 1.45, -0.34), (c + 1.08, 1.45, -0.10), (c + 0.80, 1.31, 0.10), (c - 0.70, 1.31, 0.30), (c - 0.80, 1.45, 0.10)], 0.030, 0.12, 6)


def cab(p):
    """Where its driver sat: hung under the girder on the side away from the landing, glass on three sides of it and in its floor."""
    c = at(9.0, -2.05, 2.30)
    w, h, d = 2.30, 2.56, 2.0  # its outside; z is out toward the far door
    post = lambda x, z: p.box("ov_cab", c @ at(x, 0.03, z), (0.09, h - 0.10, 0.09), 0)  # noqa: E731
    for x in (-w / 2 + 0.045, w / 2 - 0.045):
        for z in (-d / 2 + 0.045, d / 2 - 0.045):
            post(x, z)
    p.box("ov_cab", c @ at(0, h / 2 + 0.02, 0), (w + 0.16, 0.09, d + 0.16), 0.02)
    p.box("ov_cab", c @ at(0, -h / 2 + 0.04, 0), (w, 0.08, d), 0)
    # Plate to the height of a knee, glass above that; its back is all plate, with a door.
    for q, long in ((c @ at(0, 0, d / 2), w), (c @ at(-w / 2, 0, 0, -90), d), (c @ at(w / 2, 0, 0, 90), d)):
        p.box("ov_cab", q @ at(0, -0.82, -0.02), (long - 0.10, 0.90, 0.020), 0)
        p.box("ov_cab", q @ at(0, -0.36, -0.03), (long - 0.10, 0.07, 0.07), 0)
        p.box("glass", q @ at(0, 0.42, -0.035), (long - 0.16, 1.52, 0.014), 0)
        p.box("ov_cab", q @ at(0, 0.42, -0.03), (0.055, 1.52, 0.06), 0)
        p.box("rubber", q @ at(0, 1.17, -0.03), (long - 0.16, 0.03, 0.03), 0)
    p.box("ov_cab", c @ at(0, 0, -d / 2 + 0.02), (w - 0.10, h - 0.10, 0.020), 0)
    p.box("mill_grey", c @ at(0.55, -0.12, -d / 2 - 0.006), (0.72, 1.98, 0.030), 0.008)
    p.box("ov_bolt", c @ at(0.28, -0.10, -d / 2 - 0.040), (0.03, 0.16, 0.04), 0)
    # In it: a seat, a stand on either side of that, a lamp that is out.
    p.box("shadow", c @ at(0, -0.74, -0.35), (0.52, 0.10, 0.50), 0.02)
    p.box("shadow", c @ at(0, -0.34, -0.58, 0, -8), (0.48, 0.74, 0.09), 0.02)
    for s in (-1, 1):
        p.box("mill_grey", c @ at(s * 0.46, -0.72, -0.20), (0.22, 0.96, 0.62), 0.02)
        p.lathe("ov_bolt", c @ at(s * 0.46, -0.24, 0.0), [(0.018, 0), (0.018, 0.16), (0.034, 0.17), (0.034, 0.22), (0, 0.23)], 7)
    p.box("ov_lamp_case", c @ at(0, h / 2 - 0.08, -0.2), (0.9, 0.05, 0.12), 0)
    # Four hangers off the girder's foot, a wiper, a floodlight's empty bracket.
    for x in (-0.95, 0.95):
        for z in (-0.95, -0.55):
            p.box("ov_crane", c @ at(x, h / 2 + 0.04, z), (0.12, 0.10, 0.03), 0)
    p.box("ov_crane", c @ at(0, h / 2 + 0.055, -0.62), (2.2, 0.060, 0.90), 0)
    p.box("ov_crane", c @ at(0, h / 2 + 0.17, 0.05), (0.08, 0.22, 1.4), 0)
    p.box("ov_bolt", c @ at(0.45, 0.55, d / 2 + 0.018, 0, 0, 34), (0.014, 0.72, 0.012), 0)


def way(p):
    """Along the girder on the landing's side: plate a boot wide on brackets, a rail, and a gap in that over the crab's ladder."""
    y, z0, z1, a, b = 0.30, -1.86, -2.52, -13.2, 13.2
    n = 11
    for k in range(n):
        x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        p.box("mill_deck", at((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0 - 0.012, 0.010, z0 - z1), 0)
        pierced(p, "ov_crane", at(x0 + 0.02, y - 0.03, -1.77, 90), [(0.0, 0.0), (0.74, 0.0), (0.74, -0.06), (0.0, -0.42)], [], 0.012, 0)
    for z in (z0 - 0.02, z1 + 0.02):
        p.box("ov_crane", at(0, y - 0.045, z), (b - a, 0.08, 0.010), 0)
    p.box("ov_crane", at(0, y + 0.05, z1), (b - a, 0.10, 0.006), 0)
    posts = [a + 0.05 + (b - a - 0.10) * k / 17 for k in range(18)]
    for k, x in enumerate(posts):
        p.box("mill_yellow", at(x, y + 0.53, z1 + 0.012, 0, 0, 7 if k == 5 else 0), (0.045, 1.10, 0.012), 0)
    for v in (0.55, 1.07):
        p.tube("mill_yellow", (a, y + v, z1 + 0.012), (b, y + v, z1 + 0.012), 0.017, 7)
    for x in (a, b):
        p.tube("mill_yellow", (x, y + 1.07, z1 + 0.012), (x, y + 1.07, z0 + 0.1), 0.017, 7)
        p.box("mill_yellow", at(x, (y + 1.09 + 0.768) / 2, z0 + 0.1), (0.045, y + 1.09 - 0.768, 0.012), 0)  # down to the girder's own top


def hook():
    """What hangs from the crab: four falls of rope, a block with its two sheaves, a forged hook. Everything where it hung before."""
    p = Raw("Hook")
    for x in (-0.35, 0.35):
        for z in (-0.14, 0.14):
            p.tube("ov_rope", (x, 2.30, z), (x * 0.9, -5.2, z), 0.026, 7)
    for z in (-0.20, 0.20):
        pierced(p, "ov_crane", at(0, -5.75, z), [(-0.60, 0.48), (0.60, 0.48), (0.72, 0.30), (0.72, -0.16), (0.34, -0.70), (-0.34, -0.70), (-0.72, -0.16), (-0.72, 0.30)], [], 0.050, 0.008)
        s = 1 if z > 0 else -1
        for x in (-0.33, 0.33):
            p.lathe("ov_bolt", at(x, -5.55, z + s * 0.025, 0, FACE * s), [(0.12, 0), (0.12, 0.025), (0.055, 0.03), (0.055, 0.06), (0, 0.06)], 10)
        for x, y in ((-0.5, 0.36), (0.5, 0.36), (0, -0.55)):
            stub(p, at(x, -5.75 + y, z + s * 0.025, 0, FACE * s), 0.030, "ov_bolt")
    for x in (-0.33, 0.33):
        p.lathe("ov_wheel", at(x, -5.55, 0, 0, FACE), [(0, -0.12), (0.30, -0.12), (0.34, -0.11), (0.28, -0.03), (0.28, 0.03), (0.34, 0.11), (0.30, 0.12), (0, 0.12)], 18)
    p.lathe("ov_wheel", at(0, -6.55, 0), [(0, -0.12), (0.18, -0.12), (0.22, 0.0), (0.18, 0.14), (0, 0.14)], 14)
    mid, rings = [Vector((0, -6.6, 0)), Vector((0, -6.86, 0)), Vector((0.02, -7.0, 0))] + [Vector((0.50 * math.sin(a) + 0.02, -7.47 + 0.50 * math.cos(a), 0)) for a in [math.radians(d) for d in range(30, 256, 15)]], []
    fat = [0.115, 0.115, 0.13] + [0.13 + 0.062 * math.sin(math.pi * min(1.0, k / 14)) if k < 12 else 0.13 - 0.030 * (k - 11) for k in range(16)]
    for k, c in enumerate(mid):  # deeper than it is wide, as they are forged, and drawn out to its point
        go = (mid[min(k + 1, len(mid) - 1)] - mid[max(k - 1, 0)]).normalized()
        side = go.cross(Vector((0, 0, 1))).normalized()
        r = max(0.03, fat[min(k, len(fat) - 1)])
        rings.append([c + side * math.cos(h * math.tau / 10) * r * 1.12 + Vector((0, 0, 1)) * math.sin(h * math.tau / 10) * r * 0.82 for h in range(10)])
    skin(p, "ov_wheel", rings, smooth=True)
    p.box("ov_bolt", at(0.16, -7.03, 0, 0, 0, 52), (0.030, 0.62, 0.05), 0.006)  # the tongue over its mouth
    p.done()


def runway():
    """Eight metres of what the crane rolls on: a rail in clips on a plate girder, that sits on a bracket at each ring frame. x 0 is the rail, +x the wall."""
    p = Raw("Runway")
    for y, wide in ((-0.18, 0.50), (-0.94, 0.42)):
        p.box("ov_girder", at(0.0, y, 0), (wide, 0.034, BAY), 0)
    for side in (-1, 1):
        sheet_(p, "ov_girder", at(side * 0.008, -0.56, 0, side * 90), -BAY / 2, BAY / 2, -0.365, 0.365, 12, 2, 60 + side)
        for k in range(8):
            p.box("ov_girder", at(side * 0.115, -0.56, k - 3.5), (0.20, 0.72, 0.012), 0)
    skin(p, "ov_wheel", [[Vector((x, y, z)) for x, y in ((-0.075, -0.163), (0.075, -0.163), (0.075, -0.145), (0.018, -0.13), (0.018, -0.085), (0.040, -0.075), (0.040, -0.030), (-0.040, -0.030), (-0.040, -0.075), (-0.018, -0.085), (-0.018, -0.13), (-0.075, -0.145))] for z in (-BAY / 2, BAY / 2)])
    for k in range(8):
        for s in (-1, 1):
            p.box("ov_splice", at(s * 0.105, -0.150, k - 3.75), (0.10, 0.028, 0.10), 0)
            stub(p, at(s * 0.125, -0.136, k - 3.75), 0.020, "ov_bolt")
    for z in (-4.12, -3.88):  # the bracket, two plates and a foot, against the ring frame
        pierced(p, "ov_girder", at(0, 0, z), [(-0.30, -0.96), (3.4, -0.96), (3.4, -1.30), (2.7, -2.30), (2.2, -2.30), (0.3, -1.42), (-0.30, -1.22)], [], 0.022, 0.003)
    skin(p, "ov_girder", [[Vector((x, y - v, -4 + u)) for u, v in ((-0.17, 0), (0.17, 0), (0.17, 0.022), (-0.17, 0.022))] for x, y in ((-0.30, -1.22), (0.3, -1.42), (2.2, -2.30), (2.7, -2.30))])
    p.box("ov_splice", at(0.0, -0.972, -4), (0.60, 0.030, 0.52), 0)
    bolts(p, at(0, -0.957, -4, 0, -FACE), [(a, b) for a in (-0.17, 0.17) for b in (-0.20, 0.20)], 0.026)
    p.done()


def festoon():
    """How the crane got its power: a flat cable in loops on little trolleys along a wire. It is all here, in this bay and the next, for the crane stopped by it."""
    p = Raw("Festoon")
    y = -0.40
    for z in (-3.6, 0.0, 3.6):  # arms off the runway to carry the wire
        p.box("ov_girder", at(-0.34, y + 0.06, z), (0.50, 0.05, 0.04), 0)
    p.tube("ov_rod", (-0.55, y, -4), (-0.55, y, 4), 0.010, 6)
    for z in (-3.97, 3.97):  # and what it is drawn tight between
        p.box("ov_girder", at(-0.34, y, z), (0.54, 0.06, 0.05), 0)
    n = 8
    for k in range(n):
        z = -3.5 + k
        p.box("ov_bolt", at(-0.55, y - 0.035, z), (0.05, 0.10, 0.09), 0)
        for u in (-0.028, 0.028):
            p.lathe("ov_wheel", at(-0.55, y + 0.025, z + u, 0, 0, 90), [(0, -0.02), (0.024, -0.02), (0.024, 0.02), (0, 0.02)], 6)
        if k == n - 1:
            break
        deep = 0.95 + 0.14 * math.sin(k * 2.3)
        line = [Vector((-0.55 + 0.012 * math.sin(k + t), y - 0.08 - deep * (1 - (2 * t / 10 - 1) ** 2) ** 0.8, z + (0.5 + 0.62 * math.sin(math.pi * (t / 10 - 0.5)) * (1 + 0.35 * math.sin(math.pi * t / 10))) * 1.0)) for t in range(11)]
        rings = []
        for i, c in enumerate(line):
            go = (line[min(i + 1, 10)] - line[max(i - 1, 0)]).normalized()
            out = Vector((1, 0, 0)).cross(go)
            rings.append([c + Vector((u, 0, 0)) + out * v for u, v in ((-0.034, -0.007), (0.034, -0.007), (0.034, 0.007), (-0.034, 0.007))])
        skin(p, "cable", rings, smooth=True)
    p.done()


# --- the bridges, from below -------------------------------------------------------------------------------------------------

def bridge_bits():
    """What the bridges hang from, what is under them, and their ends. The walk itself is in landing.py."""
    p = Raw("BridgeHanger")  # rolled sections all the way up into the roof, in lengths, a pair to each side
    for z, s in ((-0.12, -1), (1.74, 1)):
        for u in (-0.121, 0.121):
            p.box("mill_frame", at(u, 9.95, z), (0.018, 20.6, 0.14), 0)
        p.box("mill_frame", at(0, 9.95, z), (0.226, 20.6, 0.012), 0)
        for y in (3.6, 10.4, 16.8):
            for side in (-1, 1):
                p.box("ov_splice", at(0, y, z + side * 0.014), (0.215, 0.62, 0.014), 0)
                if y < 16:  # nobody gets near the topmost
                    bolts(p, at(0, y, z + side * 0.021, 0 if side > 0 else 180), [(a, b) for a in (-0.055, 0.055) for b in (-0.23, -0.08, 0.08, 0.23)], 0.018)
        # Its foot: a cleat on either side of the cross beam, and a gusset up the back.
        p.box("ov_splice", at(0, -0.10, z + s * 0.078), (0.30, 0.62, 0.016), 0)
        bolts(p, at(0, -0.10, z + s * 0.086, 0 if s > 0 else 180), [(a, b) for a in (-0.09, 0.09) for b in (-0.22, -0.05, 0.12, 0.26)], 0.020)
    for y in (-0.33, -0.55):
        p.box("mill_frame", at(0, y, 0.81), (0.34, 0.018, 2.2), 0)
    p.box("mill_frame", at(0, -0.44, 0.81), (0.014, 0.21, 2.2), 0)
    for z in (-0.10, 0.55, 1.10, 1.72):
        p.box("mill_frame", at(0, -0.44, z), (0.32, 0.20, 0.012), 0)
    p.done()

    # What the inner two hang from, for no ring is over a bridge: a header under two of the roof's long bars, on the right; turned round, on the left.
    # It stands at the hall's own height.
    p, w = Raw("BridgeHead"), slope_of(1)
    a, b = BARS[1], BARS[2]  # the deep one, and the next, that has to be packed out to it
    mid = 0.51 + 0.10
    x = (2.87 - 6.0 + mid * math.sin(math.radians(LIE))) / math.cos(math.radians(LIE))  # where on the slope the hanger comes up through it
    for z in (-0.12, 1.74):
        for side in (-1, 1):
            p.box("ov_bar", w @ at((a + b) / 2, z + side * 0.085, mid), (b - a + 0.36, 0.014, 0.20), 0)
            foot_ = w @ Vector((x, z, mid))
            p.box("ov_splice", at(2.87, foot_.y, z + side * 0.100), (0.36, 0.34, 0.016), 0)
            bolts(p, at(2.87, foot_.y, z + side * 0.108, 0 if side > 0 else 180), [(c, d) for c in (-0.08, 0.08) for d in (-0.09, 0.09)], 0.022)
        p.box("ov_bar", w @ at((a + b) / 2, z, 0.507), (b - a + 0.36, 0.26, 0.016), 0)
        p.box("ov_bar", w @ at(b, z, 0.325), (0.10, 0.18, 0.36), 0)
    p.done()

    p = Raw("BridgeUnder")  # four metres of what is under the walk: flats that cross from beam to beam, and what goes over with it in a ladder
    for a, b in (((-1.86, 0.06), (0.62, 1.56)), ((-0.62, 1.56), (1.86, 0.06))):
        c, d = Vector((a[0], -0.268, a[1])), Vector((b[0], -0.268 - 0.012 * (a[1] > 1), b[1]))
        p.box("mill_frame", aim(c, d), (0.075, (d - c).length, 0.010), 0)
    for x, z in ((-1.80, 0.10), (0.62, 1.50), (-0.62, 1.50), (1.80, 0.10)):
        p.box("ov_splice", at(x, -0.262, z), (0.24, 0.010, 0.20), 0)
        stub(p, at(x, -0.286, z, 0, 180), 0.016, "ov_bolt")
    for s in (-1, 1):
        p.box("alu", at(0, -0.345, 1.18 + s * 0.15), (4.0, 0.07, 0.006), 0)
    for k in range(8):
        p.box("alu", at(-1.75 + k * 0.5, -0.372, 1.18), (0.030, 0.012, 0.30), 0)
    for x in (-1.0, 1.0):
        for s in (-1, 1):
            p.box("ov_bolt", at(x, -0.29, 1.18 + s * 0.165), (0.030, 0.13, 0.008), 0)
    q = random.Random(5)
    for i in range(5):
        r, u, m = q.uniform(0.012, 0.024), (i + 0.5) / 5 - 0.5, q.uniform(0, 9)
        line = [Vector((-2 + 4 * j / 8, -0.364 + r, 1.18 + u * 0.25 + 0.014 * math.sin(j * 1.1 + m) * (0 < j < 8))) for j in range(9)]
        skin(p, q.choice(("cable", "cable", "cable_pale", "cable_red")), [[c + Vector((0, math.cos(h * math.tau / 5), math.sin(h * math.tau / 5))) * r for h in range(5)] for c in line], smooth=True)
    p.pipe("mill_pipe", [(-2, -0.33, 0.42), (2, -0.33, 0.42)], 0.045, 0, 9)
    for x in (-1.0, 1.0):
        strap(p, (x, -0.33, 0.42), (1, 0, 0), 0.045, 0.04, sides=9)
        p.box("ov_bolt", at(x, -0.285, 0.42), (0.036, 0.05, 0.10), 0)
    p.done()

    p = Raw("BridgeEnd")  # x 0 meets the bridge, +x is toward the wall
    p.box("mill_deck", at(0.47, -0.005, 0.81), (0.93, 0.010, 1.62), 0)
    for z, s in ((-0.002, -1), (1.622, 1)):
        channel(p, (0, -0.135, z), (0.97, -0.135, z), 0.25, 0.08, s)
    channel(p, (0.965, -0.135, 0.02), (0.965, -0.135, 1.60), 0.24, 0.07, 1)
    channel(p, (0.40, -0.10, 0.02), (0.40, -0.10, 1.60), 0.14, 0.06, 1)
    for z in (0.045, 1.575):
        for u in (-0.09, 0.09):
            p.box("mill_frame", at(0.90 + u, -1.62, z), (0.016, 3.46, 0.18), 0)
        p.box("mill_frame", at(0.90, -1.62, z), (0.17, 3.46, 0.012), 0)
        p.box("ov_splice", at(0.90, -3.375, z), (0.36, 0.030, 0.36), 0)
        bolts(p, at(0.90, -3.36, z, 0, -FACE), [(a, b) for a in (-0.135, 0.135) for b in (-0.13, 0.13)], 0.018)
        hand_bar(p, [*curve([(0.0, 1.07, z), (0.70, 1.07, z), (0.86, 1.02, z), (0.90, 0.88, z)], 0.10), (0.90, 0.50, z), (0.90, -0.02, z)])
        p.box("mill_yellow", at(0.05, 0.535, z), (0.014, 1.07, 0.045), 0)
        for v in (0.36, 0.71):
            p.tube("steel", (0.05, v, z), (0.90, v, z), 0.0105, 6)
    for v in (0.55, 1.07):
        line = curve([(1.02, 0.80, v), (1.00, 0.98, v), (0.90, 1.05, v), (0.74, 1.07, v)], 0.10)
        p.pipe("mill_yellow", [(1.02, -3.4, v), *line], 0.026, 0, 9)
        p.lathe("mill_yellow", at(0.735, 1.07, v, 0, 0, 90), [(0, -0.006), (0.024, -0.006), (0.029, 0.0), (0.024, 0.012), (0, 0.016)], 9)
    for k in range(11):
        p.tube("ov_rod", (1.02, -3.1 + k * 0.29, 0.55), (1.02, -3.1 + k * 0.29, 1.07), 0.017, 8)
    for y in (-2.6, -0.9):
        for v in (0.55, 1.07):
            p.box("mill_frame", at(0.965, y, v), (0.11, 0.05, 0.030), 0)
    # What goes over with the bridge comes together in one long box under its end, and goes down to the wall walk in one pipe.
    p.box("mill_grey", at(0.17, -0.345, 0.81), (0.30, 0.15, 1.58), 0.006)
    p.box("mill_grey", at(0.17, -0.424, 0.81), (0.33, 0.010, 1.60), 0)
    bolts(p, at(0.17, -0.429, 0.81, 0, FACE), [(a, b) for a in (-0.14, 0.14) for b in (-0.72, -0.24, 0.24, 0.72)], 0.011)
    pipe(p, [(0.31, -0.345, 0.21), (0.77, -0.345, 0.21), (0.77, -3.36, 0.21)], 0.028, "steel", straps=[((0.77, y, 0.21), (0, 1, 0)) for y in (-1.3, -2.7)], sides=8)
    for y in (-1.3, -2.7):
        p.box("ov_bolt", at(0.80, y, 0.165), (0.04, 0.04, 0.07), 0)
    p.done()


# --- the far door and its wall -------------------------------------------------------------------------------------------------

BEAMS = (3.05, 6.25, 11.65)  # how high the door's level beams are: the rubber on its jambs stops short of them
SAYS = (4.15, 8.95, 6.40, 4.55, 0.365)  # the plate its number is painted on: middle, size, and how far it stands out
DOGS = (1.95, 4.62, 8.95, 13.05)


def far_end():
    """The bulkhead at the other end, round the opening its two great leaves shut: the landing's own posts and plate, two built columns that take
    the leaves' weight, the box girder over them, the dogs that drew them on to their seal, and what was put up on it by those who worked here."""
    p = Raw("EndWallOpen")
    p.slab("shadow", at(0, 0, -0.6), [(-20.3, -0.3), (-GATE[0], -0.3), (-GATE[0], GATE[1]), (GATE[0], GATE[1]), (GATE[0], -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.3, 0)
    aside = (17.6, 15.4, 13.2, 11.0)
    for s in (-1, 1):
        stops = sorted(s * x for x in aside)
        ends = (-19.9, -8.78) if s < 0 else (8.78, 19.9)
        for x in stops:
            rib(p, at(), x, 0.0, roof_at(x) - 0.3)
            foot(p, x)
        for a, b in bays(stops, *ends):
            top = roof_at(max(abs(a), abs(b))) - 0.1
            for y0, y1, mat in ((0.0, DARK, "mill_grey"), (DARK, 11.2, "mill_pale"), (11.2, top, "mill_grey")):
                fit.plating(p, at(), a + 0.014, b - 0.014, y0, y1, mat, seams=(2.72, 5.82, 13.4, 16.3), fine=4)
        for y in (7.95, 11.2, 16.3, 21.0):
            out = min(19.9, 20.0 - (y - 19.0) * 8.0 / 11.0) if y > 19 else 19.9
            p.box("mill_frame", at(s * (out + 8.8) / 2, y, 0.012), (out - 8.8, 0.40, 0.018), 0)
            for t in (-1, 1):
                p.box("mill_frame", at(s * (out + 8.8) / 2, y + t * 0.20, -0.14), (out - 8.8, 0.022, 0.40), 0)
        # A column: two channels back to back with plate over, a splice every four metres.
        x = s * 8.4
        for u in (-0.29, 0.29):
            p.box("mill_frame", at(x + u, 14.0, 0.0), (0.022, 28.0, 0.80), 0)
        for z in (-0.41, 0.41):
            p.box("mill_frame", at(x, 14.0, z), (0.64, 28.0, 0.022), 0.004)
        for y in (6.6, 11.0, 19.0, 24.0):
            p.box("mill_frame", at(x, y, 0.427), (0.60, 0.70, 0.014), 0.004)
            bolts(p, at(x, y, 0.434), [(u, v) for u in (-0.21, 0.0, 0.21) for v in (-0.26, -0.09, 0.09, 0.26)], 0.022)
        p.box("mill_frame", at(x, 0.03, 0.05), (1.00, 0.06, 1.20), 0.006)
        # The leaf runs behind it. A jamb reaches back to within a hand of that, and a rubber lip off it lies on the plate, or the air would go out by the side.
        for u, z_, wide, deep in ((0.02, -0.60, 0.62, 0.40), (-0.33, -0.615, 0.07, 0.43)):
            p.box("mill_frame", at(x + s * u, 7.42, z_), (wide, 14.84, deep), 0.004)
        for y0, y1 in ((0.05, 2.78), (3.32, 5.98), (6.52, 11.38), (11.92, 14.40)):
            p.box("rubber", at(x - s * 0.48, (y0 + y1) / 2, -0.90, s * 24), (0.022, y1 - y0, 0.30), 0.004)
            p.box("steel", at(x - s * 0.40, (y0 + y1) / 2, -0.812), (0.12, y1 - y0 - 0.04, 0.012), 0.002)
        for u in (-0.40, 0.40):
            stub(p, at(x + u, 0.06, 0.52), 0.045)
        for v, z_, r in ((MAIN[0], MAIN[1], MAIN[2]), *((a, b, c) for a, b, c, _ in RACK)):  # what runs the length of the hall goes on through here
            p.lathe("mill_frame", at(s * (19.9 - z_), v, 0.02, 0, FACE), [(r * 1.3 + 0.05, -0.36), (r * 1.3 + 0.05, 0.012), (r + 0.02, 0.016), (r + 0.012, 0.05), (r - 0.002, 0.052)], 28)
        guard(p, s)
        for k, y in enumerate(DOGS):
            dog(p, at(x - s * 0.18, y, 0.438, 0, 0, s * 4 - s * 3 * k), s, bent=(s > 0 and k == 0))
    for x, y, r, _ in PIPES:  # and what runs along the roof
        p.lathe("mill_frame", at(-x, y, -0.33, 0, FACE), [(r + 0.20, 0), (r + 0.20, 0.022), (r + 0.05, 0.026), (r + 0.04, 0.40), (r - 0.002, 0.402)], 16)
    p.box("mill_frame", at(-LADDER[0], LADDER[1] + 0.02, -0.31), (0.72, 0.34, 0.03), 0)
    p.box("rubber", at(-LADDER[0], LADDER[1] + 0.02, -0.292), (0.52, 0.17, 0.02), 0)
    # Over the opening: plate to the roof, and the girder.
    posts_ = [-5.6, -2.8, 0.0, 2.8, 5.6]
    for x in posts_:
        rib(p, at(), x, 16.4, roof_at(x) - 0.3)
    for a, b in bays(posts_, -8.0, 8.0):
        fit.plating(p, at(), a + 0.014, b - 0.014, 16.3, roof_at(max(abs(a), abs(b))) - 0.1, "mill_grey", seams=(21.0,), fine=6)
    for y in (15.02, 16.18):
        p.box("mill_frame", at(0, y, 0.1), (17.6, 0.045, 1.44), 0.006)
    for z in (-0.52, 0.72):
        p.box("mill_frame", at(0, 15.6, z), (17.6, 1.14, 0.026), 0)
    for k in range(9):
        p.box("mill_frame", at(-8.0 + k * 2.0, 15.6, 0.775), (0.022, 1.10, 0.085), 0)
    for x in (-RAIL[0] - GIRDER, -RAIL[0] + GIRDER):  # where the lift rail ends against it
        p.box("ov_splice", at(x, 15.6, 0.775), (0.62, 1.08, 0.088), 0)
    # The channel the leaves hang and run in. It laps over their tops, or the hall would not hold its air.
    p.box("steel", at(0, 0.01, -0.55), (17.0, 0.06, 0.9), 0.01)
    p.box("mill_frame", at(0, 14.86, -0.70), (17.0, 1.02, 0.32), 0.02)
    p.box("shadow", at(0, 15.10, -1.20), (17.0, 0.50, 0.90), 0)
    p.box("ov_wheel", at(0, 14.39, -0.577), (16.96, 0.10, 0.05), 0)  # the rail that keeps their heads from leaning in
    for k in range(9):  # and the rollers on it, each in a box one can get a spanner to
        w = at(-7.6 + k * 1.9, 14.66, -0.545)
        for u in (-0.25, 0.25):
            p.box("ov_splice", w @ at(u, 0, 0.09), (0.022, 0.42, 0.20), 0)
        p.box("ov_splice", w @ at(0, 0.20, 0.09), (0.52, 0.022, 0.20), 0)
        p.lathe("ov_wheel", w @ at(0, -0.04, 0.03, 0, FACE), [(0, 0), (0.17, 0), (0.17, 0.10), (0.15, 0.115), (0.06, 0.115), (0.05, 0.15), (0, 0.15)], 14)
    for k, x in enumerate((-5.7, -1.9, 1.9, 5.7)):  # four more dogs, over their heads
        dog(p, at(x, 15.02 + 0.30, 0.735, 0, 0, 90 if x < 0 else -90), 1)
    lamp_holds(p)
    wall_runs(p)
    # What they put up on it. Seen from the hall its right is this side's left.
    reel(p, at(12.1, 1.62, -DEEP + 0.13))
    p.box("mill_frame", at(14.3, 1.72, -DEEP + 0.135), (1.62, 1.14, 0.020), 0)  # a board stands off the plate on its stiffeners
    p.box("ov_slate", at(14.3, 1.72, -DEEP + 0.150), (1.50, 1.02, 0.014), 0)
    for u, v, a, b in ((0, 0.53, 1.58, 0.05), (0, -0.53, 1.58, 0.05), (0.77, 0, 0.05, 1.10), (-0.77, 0, 0.05, 1.10)):
        p.box("alu", at(14.3 + u, 1.72 + v, -DEEP + 0.158), (a, b, 0.030), 0)
    p.box("alu", at(14.3, 1.17, -DEEP + 0.19), (1.30, 0.012, 0.09), 0)
    mark(p, at(14.3, 1.73, -DEEP + 0.160), "hours", 0.92)
    fit.box(p, at(-12.1, 1.70, -DEEP + 0.13), 0.62, 0.86, 0.24, "mill_grey", 3, 71, "lamp_dead")
    mark(p, at(-12.1, 1.86, -DEEP + 0.375), "doorgear", 0.15)
    pipe(p, [(-12.1, 2.12, -DEEP + 0.24), (-12.1, 3.05, -DEEP + 0.24), (-8.70, 3.05, -DEEP + 0.24)], 0.035, "steel", straps=[((-11.4, 3.05, -DEEP + 0.24), (1, 0, 0)), ((-10.0, 3.05, -DEEP + 0.24), (1, 0, 0))], sides=8)
    mark(p, at(-14.3, 5.0, -DEEP + 0.13), "deck1", 1.05)
    p.done()


def lamp_holds(p):
    """What the two lamps are fixed to that mill_hall.gd puts at y 9.4, half a metre out: the one before the door hangs from the girder on two rods, the
    other stands off a post and the column."""
    y, z = 9.4, 0.452
    for x in (0.0, 10.6):
        channel(p, (x - 2.12, y, z), (x + 2.12, y, z), 0.15, 0.05, 1, 0.008, "ov_splice")
    for x in (-1.75, 1.75):
        p.tube("ov_rod", (x, y - 0.06, z - 0.03), (x, 15.0, z - 0.03), 0.021, 8)
        p.box("ov_splice", at(x, 14.985, z - 0.03), (0.20, 0.024, 0.16), 0)
        p.lathe("ov_bolt", at(x, 12.3, z - 0.03), [(0.030, -0.10), (0.036, -0.10), (0.036, 0.10), (0.030, 0.10)], 7)  # a sleeve with a thread in it, to set the lamp level
    p.pipe("cable", curve([(1.30, y + 0.06, z - 0.02), (1.42, y + 0.34, z - 0.02), (1.72, y + 0.62, z + 0.01), (1.78, y + 1.9, z), (1.73, y + 3.4, z + 0.01), (1.79, 15.0, z)], 0.2), 0.013, 0, 6)
    p.box("ov_bolt", at(1.755, y + 1.9, z - 0.012), (0.075, 0.02, 0.06), 0)
    p.box("ov_bolt", at(1.755, y + 4.2, z - 0.012), (0.075, 0.02, 0.06), 0)
    for t in (-0.05, 0.05):  # off the post
        p.box("ov_splice", at(11.0, y + t, z / 2), (0.09, 0.012, z), 0)
    p.box("ov_splice", aim((11.0, y - 0.55, 0.02), (11.0, y - 0.06, z - 0.02)), (0.05, 0.66, 0.012), 0)
    p.box("ov_splice", at(8.62, y, 0.438), (0.24, 0.24, 0.022), 0)
    bolts(p, at(8.62, y, 0.449), [(a, b) for a in (-0.08, 0.08) for b in (-0.09, 0.09)], 0.014)


def wall_runs(p):
    """On the right as one comes down the hall: water for the hose, two pipes of cable to a box on a post and up to the lamp, and a plate put in new."""
    fit.box(p, at(11.0, 4.35, 0.022), 0.44, 0.56, 0.20, "mill_grey", 0, 77, None)
    pipe(p, [(11.12, 9.36, 0.45), (11.12, 9.36, 0.062), (11.12, 4.60, 0.062)], 0.024, "steel", straps=[((11.12, y, 0.062), (0, 1, 0)) for y in (5.2, 6.4, 7.6, 8.7)], sides=8)
    for y in (4.28, 4.42):
        pipe(p, [(11.20, y, 0.105), (20.25, y, 0.105)], 0.026, "steel", straps=[((x, y, 0.105), (1, 0, 0)) for x in (13.2, 15.4, 17.6)], sides=8)
    for x in (13.2, 15.4, 17.6):
        channel(p, (x, 4.16, 0.045), (x, 4.54, 0.045), 0.05, 0.05, 1, 0.006, "ov_splice")
        p.box("ov_splice", at(x, 5.52, 0.055), (0.07, 0.16, 0.085), 0)
    x, y, w, h = 14.3, 9.55, 1.74, 1.98
    where = at(x, y, -DEEP + 0.133)
    p.box("ov_plate_new", where, (w, h, 0.014), 0.002)
    ring = [(a * w / 2, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        bead(p, where @ at(0, 0, 0.004), a, b, 0.036)
    mark(p, where @ at(-0.34, 0.62, 0.0075), "renewed", 0.24, 2)


def guard(p, s):
    """Plate round the foot of a column, as high as a hauler's bed: haulers have been along it for years."""
    x = s * 8.4
    p.box("ov_guard", at(x, 0.80, 0.436), (0.66, 1.44, 0.016), 0.003)
    for t in (-1, 1):
        p.box("ov_guard", at(x + t * 0.322, 0.80, 0.18), (0.016, 1.44, 0.52), 0)
    bolts(p, at(x, 0.80, 0.444), [(u, v) for u in (-0.26, 0.26) for v in (-0.62, -0.05, 0.62)], 0.022)
    mark(p, at(x, 0.92, 0.446), "rub1" if s > 0 else "rub2", 0.32, laid=True)
    mark(p, at(x - s * 0.02, 0.52, 0.446), "rub3", 0.17, laid=True)


def dog(p, w, s, bent=False):
    """One of the claws that drew the door on to its seal: let go, all of them, and turned back along the jamb. y of w is where the claw points."""
    p.box("ov_splice", w @ at(0, 0, 0.010), (0.34, 0.34, 0.020), 0)
    bolts(p, w @ at(0, 0, 0.020), [(a, b) for a in (-0.13, 0.13) for b in (-0.13, 0.13)], 0.018)
    p.lathe("ov_bolt", w @ at(0, 0, 0.020, 0, FACE), [(0.10, 0), (0.10, 0.02), (0.075, 0.025), (0.075, 0.105), (0.085, 0.11), (0.085, 0.13), (0, 0.13)], 12)
    line = [(-0.085, -0.10), (0.085, -0.10), (0.095, 0.02), (0.060, 0.42), (0.075, 0.60), (0.030, 0.68), (-0.060, 0.66), (-0.070, 0.44)]
    if not bent:
        pierced(p, "ov_dog", w @ at(0, 0, 0.082), line, [], 0.052, 0.006)
        p.box("rubber", w @ at(0.0, 0.58, 0.050), (0.09, 0.12, 0.022), 0)
    else:  # something heavy caught this one while it was out
        rows = []
        for y, half in ((-0.10, 0.085), (0.02, 0.092), (0.16, 0.082), (0.28, 0.072), (0.40, 0.064), (0.52, 0.066), (0.64, 0.052), (0.69, 0.030)):
            t = max(0.0, y - 0.12)
            c = Vector((0.95 * t * t * -s, y - 0.55 * t * t, 0.082 + 0.62 * t ** 1.6))
            turn = Matrix.Rotation(1.1 * t * s, 3, "Y")
            rows.append([w @ (c + turn @ Vector((u * half, 0, v * 0.026))) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        skin(p, "ov_dog", rows)


def reel(p, w):
    """A hose on a drum, for whatever burned. Nobody drained it: the rubber has taken the shape of the drum."""
    p.box("ov_splice", w @ at(0, 0, 0.010), (0.50, 0.62, 0.020), 0)
    for s in (-1, 1):
        p.box("ov_splice", w @ at(s * 0.20, 0, 0.09), (0.016, 0.44, 0.16), 0)
    p.lathe("ov_reel", w @ at(0, 0, 0.12, 0, FACE), [(0.10, 0), (0.47, 0), (0.49, 0.012), (0.47, 0.022), (0.20, 0.022), (0.20, 0.26), (0.47, 0.26), (0.49, 0.27), (0.47, 0.282), (0.36, 0.282), (0.34, 0.270), (0.14, 0.270), (0.12, 0.30), (0, 0.30)], 22)
    for k in range(5):
        for r, u in ((0.40, 0.0), (0.345, 0.5)):
            if k == 4 and u:
                continue
            z, fat = 0.168 + (k + u) * 0.046, 0.024
            p.lathe("ov_hose", w @ at(0.004 * k, -0.012, z, 0, FACE), [(r + fat * math.cos(j * math.tau / 6), fat * math.sin(j * math.tau / 6)) for j in range(7)], 22)
    line = curve([w @ Vector(q) for q in ((0.42, -0.02, 0.24), (0.43, -0.30, 0.25), (0.36, -0.62, 0.22), (0.16, -0.78, 0.18), (-0.06, -0.62, 0.15), (-0.10, -0.46, 0.13))], 0.10)
    p.pipe("ov_hose", line, 0.024, 0, 8)
    p.lathe("ov_wheel", w @ at(-0.10, -0.42, 0.13), [(0, -0.09), (0.030, -0.08), (0.030, 0.0), (0.020, 0.04), (0.016, 0.16), (0.022, 0.17), (0, 0.17)], 9)
    p.box("ov_bolt", w @ at(-0.10, -0.36, 0.06), (0.09, 0.03, 0.12), 0)
    pipe(p, [w @ Vector(q) for q in ((0.0, 0.0, 0.10), (0.0, 0.0, 0.065), (0.0, 3.9, 0.065), (0.0, 3.9, 0.365), (8.15, 3.9, 0.365))], 0.036, "mill_pipe", [(w @ Vector((x, 3.9, 0.365)), (1, 0, 0)) for x in (2.4, 6.2)],
         [(w @ Vector((0, y, 0.065)), (0, 1, 0)) for y in (0.9, 2.4)] + [(w @ Vector((x, 3.9, 0.365)), (1, 0, 0)) for x in (1.1, 3.3, 5.5)], bend=1.6, sides=10)


def leaf():
    """One of the two halves of the great door, 8 wide, that meet at x = 0; this one lies to +x, the other is this one in a mirror. A box of plate with its
    frames on the outside: flats from top to bottom, three beams across, a plate that stands clear of those for its number."""
    p = Raw("BlastLeaf")
    x0, x1, y0, y1, front = 0.05, 7.95, 0.07, 14.73, 0.05
    p.box("ov_door", at(4.0, 7.4, -0.12), (7.90, 14.66, 0.30), 0)
    ups = (1.18, 2.45, 3.72, 4.99, 6.26, 7.53)
    ends = [y0, *BEAMS, y1]
    for j, (a, b) in enumerate(zip(ends, ends[1:])):
        lo, hi = a + (0.18 if j else 0.0), b - (0.18 if j < 3 else 0.0)
        if j == 2:
            continue
        for k, (c, d) in enumerate(zip((x0, *ups), (*ups, x1))):
            sheet_(p, "ov_door", at(0, 0, front), c, d, lo, hi, 4, 5, 90 + j * 9 + k, 0.016)
        for x in ups:
            p.box("ov_door", at(x, (lo + hi) / 2, front + 0.055), (0.016, hi - lo, 0.13), 0)
            p.box("ov_door", at(x, (lo + hi) / 2, front + 0.125), (0.10, hi - lo - 0.10, 0.014), 0)
            for t in (-1, 1):
                bead(p, at(x + t * 0.017, 0, front + 0.001), (0, lo + 0.03), (0, hi - 0.03), 0.030, "ov_door")
    for a, b in ((0.10, 1.26), (2.34, 6.36), (7.44, 7.90)):  # the lowest hand of it, between its rollers: a strip that was let on when that was eaten through
        p.box("ov_door_foot", at((a + b) / 2, 0.255, front + 0.010), (b - a, 0.36, 0.014), 0)
    for y in BEAMS:  # rolled joists on their sides, on cleats, spliced once
        for t in (-1, 1):
            p.box("ov_door_frame", at(4.05, y + t * 0.170, 0.19), (7.70, 0.022, 0.30), 0)
        p.box("ov_door_frame", at(4.05, y, 0.20), (7.70, 0.32, 0.014), 0)
        for x in (0.62, *ups):
            p.box("ov_door_frame", at(x, y, 0.265), (0.014, 0.32, 0.13), 0)
        p.box("ov_splice", at(5.62, y, 0.214), (0.66, 0.25, 0.014), 0)
        bolts(p, at(5.62, y, 0.221), [(u, v) for u in (-0.25, -0.09, 0.09, 0.25) for v in (-0.07, 0.07)], 0.024)
    # The plate for its number, on stools, so that it stayed flat when the rest was welded.
    x, y, w, h, out = SAYS
    p.box("ov_door", at(x, y, out - 0.012), (w, h, 0.024), 0.003)
    for u in range(6):
        p.box("ov_door_frame", at(x - w / 2 + 0.25 + u * (w - 0.5) / 5, y, 0.195), (0.10, h - 0.24, 0.29), 0)
    for u in range(14):
        for v in (-1, 1):
            p.lathe("ov_bolt", at(x - w / 2 + 0.09 + u * (w - 0.18) / 13, y + v * (h / 2 - 0.09), out, 0, FACE), [(0.032, 0), (0.028, 0.006), (0, 0.007)], 7)
    for v in range(1, 9):
        for u in (-1, 1):
            p.lathe("ov_bolt", at(x + u * (w / 2 - 0.09), y - h / 2 + 0.09 + v * (h - 0.18) / 9, out, 0, FACE), [(0.032, 0), (0.028, 0.006), (0, 0.007)], 7)
    # Where the two meet: rubber as thick as an arm in a steel shoe, a bar bolted down along it, yellow to say that it shuts.
    p.lathe("rubber", at(0.095, 7.4, 0.0), [(0, -7.30), (0.095, -7.30), (0.095, 7.30), (0, 7.30)], 11)
    p.box("ov_splice", at(0.27, 7.4, 0.075), (0.26, 14.60, 0.05), 0)
    p.box("ov_bolt", at(0.215, 7.4, 0.112), (0.10, 14.58, 0.024), 0)
    for k in range(29):
        stub(p, at(0.215, 0.40 + k * 0.50, 0.124, 0, FACE), 0.020, "ov_bolt")
    for k in range(9):
        p.box("mill_yellow", at(0.36, 0.95 + k * 1.62, 0.103), (0.075, 0.80, 0.006), 0)
    # Three bolts that shoot across into the other half, each pushed by its own ram.
    for y, back in ((1.55, 0.0), (4.65, 0.24), (13.2, 0.06)):
        p.lathe("ov_wheel", at(1.02 + back, y, 0.235, 0, 0, 90), [(0, -0.72), (0.070, -0.72), (0.070, 0.66), (0, 0.66)], 12)
        for x in (0.52, 0.98):
            pierced(p, "ov_door_frame", at(x, y, 0.05, 90), [(0.0, -0.20), (-0.17, -0.17), (-0.30, -0.09), (-0.30, 0.09), (-0.17, 0.17), (0.0, 0.20)], [], 0.070, 0.004)
        p.lathe("ov_gear" if y != 4.65 else "ov_lamp_case", at(2.12, y, 0.235, 0, 0, 90), [(0, -0.66), (0.10, -0.66), (0.115, -0.63), (0.115, 0.42), (0.10, 0.45), (0, 0.45)], 13)
        for x in (1.62, 2.62):
            p.box("ov_splice", at(x, y, 0.20), (0.07, 0.32, 0.29), 0)
        p.pipe("cable", [(2.45, y + 0.11, 0.24), (2.45, y + 0.20, 0.24), (2.88, y + 0.20, 0.14), (2.88, y + 0.20, 0.04)], 0.018, 0.06, 6)
    # What it stands and runs on: a roller in a box at either foot.
    for x in (1.80, 6.90):
        for u in (-0.46, 0.46):
            p.box("ov_door_frame", at(x + u, 0.42, 0.20), (0.030, 0.62, 0.30), 0)
        p.box("ov_door_frame", at(x, 0.74, 0.20), (0.95, 0.030, 0.30), 0)
        pierced(p, "ov_door_frame", at(x, 0.0, 0.335), [(-0.48, 0.28), (0.48, 0.28), (0.48, 0.74), (-0.48, 0.74)], [[(u * 0.15, 0.42 + v * 0.10) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 0.018, 0)
        p.lathe("ov_wheel", at(x, 0.34, 0.12, 0, FACE), [(0, 0), (0.31, 0), (0.31, 0.03), (0.27, 0.05), (0.27, 0.15), (0.24, 0.17), (0.10, 0.17), (0.09, 0.20), (0, 0.20)], 20)
        bolts(p, at(x, 0.65, 0.344), [(-0.38, 0), (-0.13, 0), (0.13, 0), (0.38, 0)], 0.020)
    p.done()


def wicket():
    """On one half only: the small door in the big one, for one person, with a sill to fall over. A flat was welded across it since. And, on the other
    half, where haulers did not wait for it to open."""
    p = Raw("BlastWicket")
    x, y, w, h = 4.355, 1.62, 0.98, 1.98
    for u in (-1, 1):
        p.box("ov_door_frame", at(x + u * (w / 2 + 0.05), y, 0.13), (0.10, h + 0.20, 0.17), 0.004)
    for v in (-1, 1):
        p.box("ov_door_frame", at(x, y + v * (h / 2 + 0.05), 0.135), (w, 0.10, 0.18), 0.004)
    p.box("shadow", at(x, y, 0.085), (w - 0.01, h - 0.01, 0.030), 0)
    p.box("ov_door_old", at(x, y, 0.125), (w - 0.035, h - 0.035, 0.050), 0.006)
    p.box("ov_door_old", at(x, y + 0.10, 0.155), (w - 0.26, h - 0.55, 0.012), 0.004)
    for v in (-0.66, 0.66):
        p.lathe("ov_bolt", at(x + w / 2 - 0.02, y + v, 0.175), [(0, -0.10), (0.026, -0.10), (0.026, 0.10), (0, 0.10)], 9)
        p.box("ov_bolt", at(x + w / 2 - 0.17, y + v, 0.157), (0.30, 0.075, 0.014), 0)
    p.box("ov_bolt", at(x - w / 2 + 0.13, y - 0.05, 0.185, 0, 0, 12), (0.24, 0.045, 0.030), 0.006)
    p.lathe("ov_bolt", at(x - w / 2 + 0.05, y - 0.05, 0.150, 0, FACE), [(0.050, 0), (0.050, 0.012), (0.025, 0.02), (0.025, 0.04), (0, 0.04)], 10)
    p.box("ov_bolt", at(x, y - h / 2 - 0.10, 0.235), (w + 0.20, 0.014, 0.16), 0)  # the sill
    p.box("mill_yellow", at(x, y - h / 2 - 0.045, 0.228), (w, 0.085, 0.006), 0)
    bar = at(x + 0.02, y + 0.34, 0.233, 0, 0, -5)
    p.box("ov_splice", bar, (w + 0.34, 0.110, 0.014), 0)
    for u in (-1, 1):
        for v in (-1, 1):
            q = bar @ at(u * (w / 2 + 0.09), v * 0.055, 0.004)
            bead(p, q, (-0.075, 0), (0.075, 0), 0.026)
    mark(p, at(x, y + 0.66, 0.163), "wicket", 0.17)
    mark(p, at(x - 0.02, y + 0.12, 0.163), "weldedup", 0.20, 3)
    mark(p, at(1.815, 1.00, 0.052), "rub2", 0.34)
    mark(p, at(6.895, 1.05, 0.052), "rub1", 0.34)
    p.done()
    p = Raw("BlastRubs")  # drawn where that half is, to -x, for this one is not in a mirror
    for x, y, name, high in ((3.085, 1.02, "rub1", 0.35), (4.355, 0.94, "rub3", 0.23), (5.625, 1.06, "rub2", 0.34), (3.085, 0.62, "rub3", 0.20)):
        mark(p, at(-x, y, 0.052), name, high, laid=True)
    mark(p, at(-5.625, 2.10, 0.054), "ride", 0.29, laid=True)
    p.done()


# --- as it stands in the hall, for the baking ------------------------------------------------------------------------

def railed(z):
    return (*RAIL, z)


def bay(k, yaw=0):
    return (0, 0, 4 + 8 * k, yaw)


def on_slope(z):
    """As halls/mill_hall.gd stands a shoulder: x along the hall, y up the slope, z in."""
    up_, along = Vector((8.0, 11.0, 0)).normalized(), Vector((0, 0, -1))
    return Matrix.Translation((-20.0, 19.0, z)) @ Matrix((along, up_, along.cross(up_))).transposed().to_4x4()


def leaning(k, s=-1):
    """A slope in bay k, on the left, or for s 1 on the right: the same turned half round the middle of the bay."""
    z = 4 + 8 * k
    return on_slope(z) if s < 0 else at(0, 0, z, 180) @ at(0, 0, -z) @ on_slope(z)


# Which roof and which slope stands in which bay is said in halls/mill_hall.gd, and is the same here, or cloth would be thrown away that shows.
ROOF = (("Crown", 0), ("CrownOld", 180), ("Crown", 180), ("CrownTorn", 0), ("Crown", 0), ("CrownOld", 0), ("Crown", 180), ("CrownNew", 0), ("CrownOld", 180), ("Crown", 0), ("CrownTorn", 180), ("Crown", 180))
LEFT = "Cloth Window Shut Bare Window Window Patch Window Shut Cloth Window Solid".split()
RIGHT = "Solid Cloth Bare Cloth Solid Bare Cloth Solid Cloth Bare Solid Cloth".split()


def rings():
    """The frames the roof lies on, that hide what is over them. They are the hall's own, from sides.py, and are not saved with these."""
    ring()
    one = bpy.data.objects["Frame"]
    one.name = "FrameCopy"
    for k in range(13):
        ob = one if k == 0 else bpy.data.objects.new("FrameCopy", one.data)
        if k:
            bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = TO_BLENDER @ at(0, 0, 8 * k) @ TO_BLENDER.inverted()


def roofs(name):
    """Where one kind stands, the first of them well inside."""
    out = [bay(k, yaw) for k, (n, yaw) in enumerate(ROOF) if n == name]
    return out[1:] + out[:1]


def slopes(name):
    out = [leaning(k, s) for s, row in ((-1, LEFT), (1, RIGHT)) for k, n in enumerate(row) if n == name]
    return out[1:] + out[:1]


ASIDE = (0, 0, 160, 180)  # a second leaf, for what is on one of the two only: it must throw no shade on the one that is painted, for that is both
STANDS = {
    "Belt": [railed(4 + 8 * k) for k in (1, 0, 2, 3, 4, 6)], "BeltClamp": [railed(44)], "BeltEnd": [railed(92)],
    "Magnets": [railed(12), railed(4), railed(20), railed(44)], "MagnetsLoose": [railed(28)], "MagnetsFew": [railed(92), railed(60)],
    "RailHang": [railed(16), railed(8), railed(24), railed(40), railed(48), railed(88)], "RailSway": [railed(24), railed(48)],
    "RailPlank": [railed(45.4)], "RailStop": [railed(1.2)],
    **{n: roofs(n) for n in ("Crown", "CrownTorn", "CrownOld", "CrownNew")}, "RoofPipes": [bay(k) for k in (4, 0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11)],
    **{"Shoulder" + n: slopes(n) for n in ("Solid", "Cloth", "Bare", "Patch", "Window", "Shut")},
    "LightBar": [(-9, 26, 28, 0), (9, 26, 36, 0)], "LightBarOut": [(-9, 26, 20, 0)], "LightBarOne": [(9, 26, 76, 0)],
    "Crane": [(0, 24, 44, 0)], "Hook": [(-4, 23.4, 44, 0)], "Runway": [(15, 22.83, 36, 0), (15, 22.83, 28, 0), (-15, 22.83, 44, 180)], "Festoon": [(15, 22.83, 28, 0)],
    "BridgeHanger": [(2.87, 11.4, 67, 0), (-2.87, 11.4, 67, 0)], "BridgeHead": [(0, 0, 67, 0), (0, 0, 68.62, 180)], "BridgeUnder": [(2, 11.4, 67, 0), (6, 11.4, 67, 0)], "BridgeEnd": [(16, 11.4, 67, 0), (-16, 11.4, 68.62, 180)],
    "EndWallOpen": [(0, 0, 95.6, 180)], "BlastLeaf": [(0, 0, 96.8, 180), ASIDE], "BlastWicket": [ASIDE], "BlastRubs": [ASIDE],
}
MOVES = ("BlastLeaf", "BlastWicket", "BlastRubs", "Hook")
FIXED = tuple(n for n in STANDS if n not in MOVES)


def eyes():
    """Where a head can be: on the deck, on the walks, the landing and the bridges, on the climber's back up the frames, along the rail and the crane."""
    out = [(x, y, z) for x in (-15, -9, -5, 0, 9, 15) for y in (0.5, 1.7) for z in range(2, 95, 6)]
    out += [(x, 9.7, z) for x in (-18, -16.6, 16.6, 18) for z in range(3, 95, 4)]
    out += [(x, 9.7, z) for x in range(-16, 17, 4) for z in (2, 4.5)]
    out += [(x, 13.0, z) for x in range(-15, 16, 2) for z in (43.3, 44.4, 67.3, 68.4)]
    out += [(x, y, z) for x in (-18, -12, -3, 4, 12, 18) for y in (14.5, 20.0, 25.0) for z in range(4, 95, 9)]
    out += [(RAIL[0] + x, y, z) for x in (-2.4, 0.0, 2.4) for y in (13.2, 14.8, 16.2) for z in range(2, 95, 3)]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    from shapes import start
    start()
    marks_of("over")
    for make in (belt, magnets, rail_hung, rail_plank, rail_stop, crowns, roof_pipes, shoulders, windows, lamps, crane, hook, runway, festoon, bridge_bits, far_end, leaf, wicket):
        make()
    rings()
    finish(out, STANDS, FIXED, PAGES, eyes(), {"end": 0.0}, eyes_of=lambda ob: [*eyes(), (0, -99, 3)], backs=False, small=("shadow",))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
