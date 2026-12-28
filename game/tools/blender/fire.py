"""The long fire: a bottle of magnets sixty metres long under the crew's quarters, the hall it lies in, and what nine people minded it by.

blender --background --factory-startup --python tools/blender/fire.py -- <out.glb>
Drawn round the middle of a length's floor: x across the ship, y up, z aft. The bottle's middle is AXIS above the floor. A length is five
metres, with its hoop in the middle of it. mill_fire.gd and mill_gallery.gd have the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix, Vector  # noqa: E402

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from mill_hall import cog  # noqa: E402
from parts import FACE, bar, bezel, bolt_head, flex, gland, handrail, hoop as round_bar, loft, pierced, pod, rounded, shell, soften, up, wear_rims  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

AXIS = 2.9
LONG = 5.0
OUTER, INNER, THICK = 2.62, 1.50, 1.04
TUBE = 1.02
# The hall's inside, from the middle of the floor out and up to the middle of the ceiling.
SECTION = [(5.10, 0.0), (5.50, 0.55), (5.50, 3.70), (4.15, 6.10), (0.0, 6.90)]
KEEP |= {"Length0": 0.7, "Length1": 0.7, "Length2": 0.7, "Watch": 0.7, "Hoop": 0.7, "HoopBurnt": 0.7, "Vessel": 0.8, "VesselOpen": 0.8, "Cover": 0.8, "PlugFore": 0.7, "PlugAft": 0.7, "Beams": 0.8, "Fore": 0.8, "Aft": 0.8, "Passage": 0.8, "ColdPump": 0.8, "Tanks": 0.8, "StrikeDesk": 0.8, "WatchChair": 0.8}


def round_z(x=0.0, y=0.0, z=0.0):
    """A place whose y runs aft: what is turned there is turned about the bottle's own line."""
    return at(x, y, z, 0, 90)


def on_wall(a, b, z, s):
    """A place in the middle of the wall between two points of SECTION, facing in, its y up the wall and its x along the ship. s: which side."""
    a, b = Vector((a[0] * s, a[1], z)), Vector((b[0] * s, b[1], z))
    y = (b - a).normalized()
    x = Vector((0, 0, s))  # so that x cross y points into the hall
    n = x.cross(y).normalized()
    m = Matrix((x, y, n)).transposed().to_4x4()
    return Matrix.Translation((a + b) / 2) @ m, (b - a).length


def ribs(p, z):
    """A frame of the ship right round the hall, broad at the foot, its inside face a hand proud of the pads."""
    for s in (-1, 1):
        for a, b, wide, deep in ((SECTION[0], SECTION[1], 0.78, 0.40), (SECTION[1], SECTION[2], 0.52, 0.34), (SECTION[2], SECTION[3], 0.52, 0.34), (SECTION[3], SECTION[4], 0.52, 0.34)):
            m, long = on_wall(a, b, z, s)
            loft(p, "frame", m @ up(0, -long / 2 - 0.09, 0.02), [(wide, deep, 0.09, 0.0), (wide, deep, 0.09, long + 0.18)], n=4)


def bay_walls(p, r, z0, z1, open_side=None):
    """Pads between two frames, up both walls and over: iron at the foot, the hull's own plate, and pale stuff overhead."""
    w, mid = z1 - z0 - 0.50, (z0 + z1) / 2
    for s in (-1, 1):
        if s == open_side:
            continue
        for a, b, mat in ((SECTION[0], SECTION[1], "iron"), (SECTION[1], SECTION[2], "hull"), (SECTION[2], SECTION[3], "bone"), (SECTION[3], SECTION[4], "hull")):
            m, long = on_wall(a, b, mid, s)
            p.box("shadow", m @ at(0, 0, -0.22), (z1 - z0, long + 0.4, 0.05), 0)
            if mat == "hull" and b == SECTION[2]:
                shell(p, mat, m @ at(0, -long * 0.25 + 0.01, -0.10), (w, long * 0.5 - 0.05, 0.18), 0.20, 0.07)
                shell(p, mat, m @ at(0, long * 0.25 + 0.01, -0.10), (w, long * 0.5 - 0.05, 0.18), 0.20, 0.07)
            else:
                shell(p, mat, m @ at(0, 0, -0.10), (w, long - 0.06, 0.18), 0.12 if mat == "iron" else 0.22, 0.07)


def lamps(p, z, s):
    """A long lamp let into the slope over the walk."""
    m, _ = on_wall(SECTION[2], SECTION[3], z, s)
    bezel(p, "steel", m @ at(0, 0.62, -0.02), (1.72, 0.30, 0.10), (1.58, 0.17, 0.06), 0.06, 0.02, n=4)
    p.box("strip", m @ at(0, 0.62, 0.005), (1.58, 0.17, 0.02), 0.005)


def ground(p):
    """Whole plates, sealed at their joints: a walk down either side, and a shallow dished one between for whatever might drip off the cold."""
    p.box("shadow", at(0, -0.20, 0), (10.6, 0.06, LONG), 0)
    for s in (-1, 1):
        pierced(p, "sole", up(s * 3.63, -0.07, 0), rounded(3.10, LONG - 0.015, 0.04, 2), [], 0.14, 0.012)
        p.box("line", at(s * 2.32, 0.003, 0), (0.09, 0.006, LONG - 0.3), 0.002)
    pierced(p, "iron", up(0, -0.09, 0), rounded(4.12, LONG - 0.015, 0.04, 2), [], 0.14, 0.012)


def length(name, seed, kind):
    """Five metres of the hall. Every third is alike, and what hangs on their walls is not."""
    p, r = Piece(name), random.Random(seed)
    ground(p)
    ribs(p, 0.0)
    bay_walls(p, r, -2.5, 0.0)
    bay_walls(p, r, 0.0, 2.5)
    for s in (-1, 1):
        lamps(p, 1.25 * (1 if kind != 1 else -1), s)
    # What braces the hoop off the ship: four arms, cast in one with the frame.
    for s in (-1, 1):
        for a, b, w in (((s * 5.42, 3.55), (s * 2.42, AXIS + 0.72), 0.34), ((s * 3.05, 6.28), (s * 1.30, AXIS + 2.20), 0.30)):
            m = aim((a[0], a[1], 0), (b[0], b[1], 0))
            long = (Vector((b[0], b[1], 0)) - Vector((a[0], a[1], 0))).length
            loft(p, "frame", m @ up(0, -long / 2, 0), [(w * 1.9, w * 1.7, 0.08, 0.0), (w, w, 0.07, long * 0.28), (w * 0.9, w * 0.9, 0.07, long * 0.72), (w * 1.7, w * 1.7, 0.08, long)], n=4)
    # The cold, along the wall away from the walk: out, back, and what they breathe through. It never stops for a frame, it goes by in saddles.
    for y, rad, mat in ((1.62, 0.135, "bone"), (2.02, 0.095, "bone"), (2.34, 0.045, "copper")):
        p.pipe(mat, [(-4.98, y, -2.5), (-4.98, y, 2.5)], rad, None, 20)
    for z in (-1.7, 1.7):
        pod(p, "iron", at(-5.42, 1.92, z, 90), (0.26, 1.10, 0.36), 0.06, 0.03, 0.01, 4, 3)
        for y, rad in ((1.62, 0.135), (2.02, 0.095)):
            p.lathe("steel", round_z(-4.98, y, z), [(rad, -0.07), (rad + 0.028, -0.06), (rad + 0.028, 0.06), (rad, 0.07)], 24)
    if kind == 0:  # a locker for what they wore against the cold
        m, _ = on_wall(SECTION[1], SECTION[2], -1.25, 1)
        bezel(p, "iron", m @ at(0, -0.35, 0.0), (1.42, 2.06, 0.10), (1.28, 1.92, 0.06), 0.06, 0.02, n=5)
        for q in (-0.32, 0.32):
            shell(p, "bone", m @ at(q, -0.35, 0.018), (0.615, 1.89, 0.03), 0.05, 0.010)
            pod(p, "steel", m @ at(q - math.copysign(0.22, q), -0.35, 0.032), (0.05, 0.26, 0.04), 0.018, 0.012, 0.004, 4, 3)
    elif kind == 1:  # a trunk for the leads up into the ship
        m, _ = on_wall(SECTION[1], SECTION[2], 1.30, 1)
        loft(p, "hull", m @ up(0.1, -1.55, 0.05), [(0.62, 0.16, 0.04, 0.0), (0.62, 0.30, 0.04, 0.08), (0.62, 0.30, 0.04, 3.02), (0.62, 0.16, 0.04, 3.10)], n=4)
        for y in (-1.0, 0.0, 1.0):
            p.box("steel", m @ at(0.1, y, 0.07), (0.68, 0.06, 0.34), 0.012)
    else:  # slots it breathes by
        m, _ = on_wall(SECTION[1], SECTION[2], -1.25, 1)
        bezel(p, "frame", m @ at(0, 0.85, 0.0), (1.46, 0.72, 0.09), (1.30, 0.56, 0.05), 0.05, 0.018, n=5)
        shell(p, "shadow", m @ at(0, 0.85, 0.004), (1.30, 0.56, 0.012), 0.04, 0)
        for k in range(6):
            p.box("hull", m @ at(0, 0.62 + k * 0.092, 0.024, 0, 34), (1.30, 0.076, 0.009), 0.002)
    # A rail by the walk, let into the frames.
    handrail(p, [(5.36, 1.02, -2.28), (5.22, 1.02, -2.20), (5.22, 1.02, -0.42), (5.36, 1.02, -0.34)], 0.030, "steel")
    wear_rims(p, 0.010, 0.012)
    return lean(p)


def sector(p, mat, r0, r1, z0, z1, mid, wide, corner=0.05, n=14):
    """A block bent round the bottle: from r0 to r1, z0 to z1, `wide` degrees about `mid`."""
    rows = []
    prof = [(r0 + corner * 0.4, z0), (r1 - corner, z0), (r1 - corner * 0.3, z0 + corner * 0.3), (r1, z0 + corner), (r1, z1 - corner), (r1 - corner * 0.3, z1 - corner * 0.3), (r1 - corner, z1), (r0 + corner * 0.4, z1), (r0, z1 - corner * 0.4), (r0, z0 + corner * 0.4)]
    for k in range(n + 1):
        a = math.radians(mid + wide * (k / n - 0.5))
        rows.append([Vector((r * math.cos(a), AXIS + r * math.sin(a), z)) for r, z in prof])
    from parts import skin
    skin(p, mat, rows, True, False)


CLAMPS = [22.5 + 45 * k for k in range(8)]
TERM = -33.0  # where round the hoop its leads come out, on the side one walks


def hoop(name="Hoop", burnt=False):
    """One of the eleven: black windings in a steel case, eight clamps round it, two broad feet, and a box at hand height where its leads come out."""
    p = Piece(name)
    h = THICK / 2
    # The case, in one piece all round, and the winding bare between its lips on the outside.
    p.lathe("coil", round_z(0, AXIS), [(INNER, -h + 0.07), (INNER + 0.07, -h), (OUTER - 0.20, -h), (OUTER - 0.13, -h + 0.07), (OUTER - 0.13, -0.20), (OUTER - 0.05, -0.17), (OUTER - 0.05, 0.17), (OUTER - 0.13, 0.20), (OUTER - 0.13, h - 0.07), (OUTER - 0.20, h), (INNER + 0.07, h), (INNER, h - 0.07), (INNER, -h + 0.07)], 96)
    for s in (-1, 1):  # a bright band let into either face
        p.lathe("steel", round_z(0, AXIS, s * (h + 0.001)), [(1.86, -0.012), (1.86, 0.010), (1.875, 0.016), (1.975, 0.016), (1.99, 0.010), (1.99, -0.012), (1.86, -0.012)] if s > 0 else [(1.99, 0.012), (1.99, -0.010), (1.975, -0.016), (1.875, -0.016), (1.86, -0.010), (1.86, 0.012), (1.99, 0.012)], 80)
    for a in CLAMPS:
        sector(p, "coil", INNER - 0.05, OUTER, -h - 0.075, h + 0.075, a, 11.5, 0.06, 4)
        for s in (-1, 1):
            for r in (1.68, 2.18, 2.46):
                b = math.radians(a)
                bolt_head(p, at(r * math.cos(b), AXIS + r * math.sin(b), s * (h + 0.075), 0, 90 * s), 0.036, "steel", 8)
    for s in (-1, 1):  # feet
        loft(p, "frame", up(s * 1.62, 0, 0), [(1.24, 1.34, 0.10, 0.0), (1.20, 1.30, 0.10, 0.12), (0.86, 1.06, 0.12, 0.30, -s * 0.03, 0), (0.80, 0.98, 0.12, 1.02, -s * 0.10, 0)], n=5)
        for q in (-0.52, 0.52):
            for x in (-0.46, 0.46):
                bolt_head(p, at(s * 1.62 + x, 0.115, q), 0.038, "steel", 8)
    # Where its leads come out, towards whoever walks by.
    a = math.radians(TERM)
    x, y = OUTER * math.cos(a), AXIS + OUTER * math.sin(a)
    pod(p, "bone", at(x - 0.16, y, 0, 90), (0.86, 0.62, 0.44), 0.10, 0.05, 0.02, 5, 4)
    for s in (-1, 1):
        p.lathe("ceramic", at(x + 0.27, y + 0.10, s * 0.27, 0, 0, -90), [(0, 0), (0.10, 0), (0.12, 0.02), (0.10, 0.05), (0.08, 0.07), (0.08, 0.10), (0.10, 0.12), (0.08, 0.15), (0, 0.15)], 26)
        p.lathe("copper", at(x + 0.42, y + 0.10, s * 0.27, 0, 0, -90), [(0, -0.01), (0.052, -0.01), (0.052, 0.10), (0.045, 0.11), (0, 0.11)], 22)
        if burnt and s > 0:  # its lower half is sound, and lies where it fell away; what is left of the one that went: run copper, and the soot up the box
            p.pipe("copper", [(x + 0.47, y + 0.10, 0.27), (x + 0.50, y + 0.02, 0.36), (x + 0.49, y - 0.09, 0.37)], 0.030, 0.05, 10)
            p.lathe("burnt", at(x + 0.49, y - 0.12, 0.37), [(0, -0.05), (0.030, -0.03), (0.042, 0.01), (0.030, 0.05), (0, 0.06)], 12)
            flex(p, [(x + 0.33, 0.80, 0.71), (x + 0.33, 0.55, 0.74), (x + 0.33, 0.20, 0.80), (x + 0.33, -0.05, 0.82)], 0.058, "rubber", True, "steel", 12)
            p.lathe("copper", at(x + 0.33, 0.80, 0.71), [(0, -0.04), (0.062, -0.04), (0.062, 0.05), (0, 0.05)], 20)
            gland(p, at(x + 0.33, 0.0, 0.82), 0.066)
            shell(p, "burnt", at(x + 0.282, y + 0.14, 0.26, 90), (0.32, 0.36, 0.006), 0.12, 0)
            continue
        # down through the floor plates, and on to the next
        flex(p, [(x + 0.47, y + 0.10, s * 0.27), (x + 0.54, y + 0.02, s * 0.40), (x + 0.44, 0.55, s * 0.62), (x + 0.34, 0.12, s * 0.80), (x + 0.33, -0.05, s * 0.82)], 0.058, "rubber", True, "steel", 12)
        gland(p, at(x + 0.33, 0.0, s * 0.82), 0.066)
    for s in (-1, 1):  # what the link turns in: two lugs off the top of the box, over the studs
        p.slab("steel", at(x + 0.33, y + 0.36, s * 0.335), soften([(-0.24, -0.12), (-0.02, -0.12), (0.19, -0.01), (0.19, 0.08), (0.10, 0.09), (-0.24, 0.0)], 0.02, 2), 0.03, 0.005)
    # The cold comes in on the other side, high up.
    b = math.radians(180 + 24)
    q = (OUTER * math.cos(b), AXIS + OUTER * math.sin(b))
    pod(p, "bone", at(q[0] + 0.14, q[1], 0, -90), (0.62, 0.50, 0.36), 0.08, 0.04, 0.02, 5, 4)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def feed(name="ColdFeed", cut=False):
    """What takes the cold from the wall to one hoop: two lagged pipes over the walk's far side, a grip on the first. `cut`: a length of it is gone."""
    p = Piece(name)
    b = math.radians(180 + 24)
    q = (OUTER * math.cos(b) - 0.20, AXIS + OUTER * math.sin(b))
    for z, y, rad in ((-0.16, 1.62, 0.085), (0.16, 2.02, 0.085)):
        line = [(-4.98, y, z), (-4.98 + 0.34, y, z), (-3.62, y, z), (q[0] - 0.28, q[1], z), (q[0], q[1], z)]
        if cut and z < 0:
            p.pipe("bone", [line[0], (-4.36, y, z)], rad, 0.2, 18)
            p.pipe("bone", [(-3.62, y, z), (-3.40, y + 0.02, z), *line[3:]], rad, 0.2, 18)
            for x, s in ((-4.36, 1), (-3.62, -1)):  # sawn, and square: somebody did this on purpose
                p.lathe("steel", at(x, y, z, 0, 0, -90 * s), [(0.040, -0.03), (0.040, 0.012), (0.052, 0.014), (0.052, -0.03)], 20)
                p.lathe("shadow", at(x, y, z, 0, 0, -90 * s), [(0.041, 0.0), (0, 0.0)], 16)
        else:
            p.pipe("bone", line, rad, 0.24, 18)
        for x in (-4.62, -3.0):
            if not (cut and z < 0 and x < -3.5):
                yy = y if x < -3.4 else y + (q[1] - y) * ((x + 3.62) / (q[0] - 0.28 + 3.62))
                p.lathe("steel", at(x, yy, z, 0, 0, 90), [(rad, -0.045), (rad + 0.022, -0.035), (rad + 0.022, 0.035), (rad, 0.045)], 20)
    p.lathe("red", at(-4.36 if not cut else -4.60, 1.62, -0.335, 0, 90), [(0, -0.02), (0.115, -0.02), (0.13, 0.0), (0.115, 0.02), (0, 0.02)], 26)
    p.tube("steel", (-4.36 if not cut else -4.60, 1.62, -0.33), (-4.36 if not cut else -4.60, 1.62, -0.16), 0.022, 10)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def pipe_part():
    """A length of cold pipe with a union at either end: what the cut one wants."""
    p = Piece("PartPipe")
    p.tube("bone", (-0.30, 0, 0), (0.30, 0, 0), 0.085, 20)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.30, 0, 0, 0, 0, -90 * s), [(0, -0.05), (0.098, -0.05), (0.112, -0.035), (0.112, 0.055), (0.098, 0.07), (0.045, 0.07), (0.045, 0.02), (0, 0.02)], 8)
    wear_rims(p, 0.004, 0.004)
    return lean(p)


def lead_part():
    """A braided lead as thick as a wrist, a lug at either end."""
    p = Piece("PartLead")
    flex(p, [(0.0, 0.0, 0.0), (0.07, -0.08, 0.13), (-0.03, -0.32, 0.30), (-0.13, -0.62, 0.42)], 0.058, "copper", True, "steel", 14)
    p.lathe("copper", at(0, 0, 0, 0, 0, -90), [(0, -0.05), (0.066, -0.05), (0.066, 0.05), (0, 0.05)], 20)
    p.lathe("copper", at(-0.14, -0.66, 0.44), [(0, -0.07), (0.066, -0.07), (0.066, 0.05), (0, 0.05)], 20)
    return lean(p)


def link():
    """What takes a hoop out of the string: a bar on a hinge, with a grip. Down, it lies across both studs and the hoop is passed by. It turns about z."""
    p = Piece("Link")
    p.lathe("ceramic", at(0, 0, 0, 0, 90), [(0, -0.36), (0.042, -0.36), (0.042, 0.36), (0, 0.36)], 22)
    for s in (-1, 1):
        p.slab("copper", at(0, 0.15, s * 0.27), soften([(-0.055, -0.20), (0.055, -0.20), (0.055, 0.17), (-0.055, 0.17)], 0.03, 3), 0.04, 0.006)
    p.box("copper", at(0, 0.29, 0), (0.05, 0.09, 0.60), 0.012)
    p.pipe("steel", [(0, 0.31, -0.16), (0.02, 0.46, -0.16), (0.02, 0.46, 0.16), (0, 0.31, 0.16)], 0.020, 0.05, 12)
    p.lathe("red", at(0.02, 0.46, 0, 0, 90), [(0, -0.12), (0.028, -0.12), (0.032, -0.10), (0.032, 0.10), (0.028, 0.12), (0, 0.12)], 18)
    return lean(p)


def vessel(name="Vessel", opening=False, slits=True):
    """Five metres of what the fire is held in. It touches nothing hot: the magnets keep it off. Slits to see by, a flange in the middle of each gap."""
    p = Piece(name)
    prof = [(TUBE, -2.5), (TUBE, -2.44), (TUBE + 0.17, -2.42), (TUBE + 0.17, -2.32), (TUBE, -2.30), (TUBE, 2.30), (TUBE + 0.17, 2.32), (TUBE + 0.17, 2.42), (TUBE, 2.44), (TUBE, 2.5)]
    if not opening:
        p.lathe("steel", round_z(0, AXIS), prof, 72)
    else:  # the side towards the walk is left out between two rings, and a frame goes round the hole
        for a, b in ((-2.5, 0.62), (2.02, 2.5)):
            keep = [q for q in prof if a - 1e-6 <= q[1] <= b + 1e-6]
            line = ([(TUBE, a)] if a > -2.5 else []) + keep + ([(TUBE, b)] if b < 2.5 else [])
            p.lathe("steel", round_z(0, AXIS), line, 72)
        n = 40
        rows = [[Vector((TUBE * math.cos(t), AXIS + TUBE * math.sin(t), z)) for t in (math.radians(36 + (360 - 72) * k / n) for k in range(n + 1))] for z in (0.62, 1.32, 2.02)]
        from parts import lofted
        lofted(p, "steel", rows, False, Vector((-9, AXIS, 1.32)))
        inside = [[Vector(((TUBE - 0.03) * math.cos(t), AXIS + (TUBE - 0.03) * math.sin(t), z)) for t in (math.radians(37 + (360 - 74) * k / n) for k in range(n + 1))] for z in (0.60, 1.32, 2.04)]
        lofted(p, "burnt", inside, False, Vector((0, AXIS, 1.32)))
        for s in (-1, 1):
            p.lathe("burnt", round_z(0, AXIS, 1.32 + s * 0.75), [(0, 0), (TUBE - 0.02, 0)], 48)  # it is dark either way
        # the frame, bent as the vessel is
        for s in (-1, 1):
            sector(p, "iron", TUBE - 0.03, TUBE + 0.12, 1.32 + s * 0.70 - 0.07, 1.32 + s * 0.70 + 0.07, 0, 84, 0.03, 14)
            a = math.radians(s * 39)
            p.box("iron", at(1.065 * math.cos(a), AXIS + 1.065 * math.sin(a), 1.32, 0, 0, s * 39), (0.15, 0.13, 1.40), 0.02)
        for k in range(6):
            a = math.radians(-32 + k * 12.8)
            for s in (-1, 1):
                bolt_head(p, at(1.135 * math.cos(a), AXIS + 1.135 * math.sin(a), 1.32 + s * 0.70, 0, 0, math.degrees(a) - 90), 0.020, "steel", 6)
    for z in (-2.37, 2.37):
        for k in range(20):
            a = (k + 0.5) * math.tau / 20
            bolt_head(p, at((TUBE + 0.17) * math.cos(a), AXIS + (TUBE + 0.17) * math.sin(a), z, 0, 0, math.degrees(a) - 90), 0.022, "steel", 6)
    # Three slits either side of the hoop, with thick glass in them.
    for z in ((-1.35, 1.35) if not opening else (-1.35,)) if slits else ():
        for a in (18, -18, 162, 198):
            m = at(0, AXIS, z, 0, 0, a) @ at(TUBE - 0.02, 0, 0, 90)
            bezel(p, "iron", m, (0.96, 0.24, 0.11), (0.80, 0.085, 0.04), 0.065, 0.02, n=5)
            shell(p, "haze", m @ at(0, 0, 0.026), (0.80, 0.085, 0.006), 0.04, 0)
            for long, wide, deep in ((0.70, 0.030, 0.031), (0.46, 0.046, 0.034)):  # brightest in the middle of its length, and thin
                shell(p, "plasma", m @ at(0, 0, deep), (long, wide, 0.004), wide * 0.48, 0)
    # Its hangers from the hoop's own case.
    for s in (-1, 1):
        for a in (45, 135, 225, 315):
            b = math.radians(a)
            p.tube("frame", (TUBE * 0.98 * math.cos(b), AXIS + TUBE * 0.98 * math.sin(b), s * 0.86), (1.62 * math.cos(b), AXIS + 1.62 * math.sin(b), s * 0.50), 0.045, 12)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def cover():
    """What shuts the hole in the vessel: a bent plate as thick as a hand, on a hinge at its fore edge. It turns about y, there. Shut at 0."""
    p = Piece("Cover")
    # Drawn round the bottle's own line, then moved so that the hinge is at nought.
    hinge = Vector((TUBE + 0.17, AXIS, 0.56))
    q = Piece("tmp")
    sector(q, "steel", TUBE + 0.03, TUBE + 0.15, 0.66, 1.98, 0, 74, 0.035, 14)
    for s in (-1, 1):
        sector(q, "hull", TUBE + 0.14, TUBE + 0.21, 1.32 + s * 0.40 - 0.06, 1.32 + s * 0.40 + 0.06, 0, 60, 0.02, 10)
    for k in range(5):
        a = math.radians(-28 + 14 * k)
        for s in (-1, 1):
            bolt_head(q, at(1.17 * math.cos(a), AXIS + 1.17 * math.sin(a), 1.32 + s * 0.58, 0, 0, math.degrees(a) - 90), 0.024, "steel", 8)
    q.bm.transform(Matrix.Translation(-hinge))
    p.bm, p.mats = q.bm, q.mats
    pod(p, "hull", at(0.02, 0, 0.76, 90), (0.34, 0.30, 0.13), 0.06, 0.03, 0.01, 5, 4)
    for y in (-0.42, 0.42):
        p.lathe("steel", at(0, y, 0), [(0, -0.09), (0.045, -0.09), (0.045, 0.09), (0, 0.09)], 18)
        p.box("steel", at(-0.02, y, 0.10), (0.05, 0.12, 0.22), 0.01)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def plug(name, aft):
    """The end of the bottle, where the field is wound tight: a stack of hoops each smaller and thicker than the last. Fore, what leaks through
    is caught on plates and is power. Aft, there is a way out. Its mouth is at 0 and it goes on along +z."""
    p = Piece(name)
    s = 1
    for k, (r0, r1, z, w) in enumerate(((1.36, 2.72, 0.42, 0.74), (1.20, 2.44, 1.24, 0.66), (1.04, 2.14, 1.98, 0.58))):
        h = w / 2
        p.lathe("coil", round_z(0, AXIS, z), [(r0, -h + 0.06), (r0 + 0.06, -h), (r1 - 0.10, -h), (r1, -h + 0.10), (r1, h - 0.10), (r1 - 0.10, h), (r0 + 0.06, h), (r0, h - 0.06), (r0, -h + 0.06)], 88)
        for j in range(8):
            a = math.radians(22.5 + 45 * j)
            m = at(r1 * math.cos(a), AXIS + r1 * math.sin(a), z, 0, 0, 22.5 + 45 * j)
            pod(p, "steel", m @ at(-0.05, 0, 0, 90), (w + 0.06, 0.26, 0.12), 0.04, 0.03, 0.01, 4, 3)
        loft(p, "frame", up(0, 0, z), [(2.7 - 0.3 * k, w * 0.92, 0.08, 0.0), (2.4 - 0.3 * k, w * 0.86, 0.08, AXIS - r1 + 0.36)], n=4)
    p.lathe("steel", round_z(0, AXIS), [(TUBE, -0.6), (TUBE, 2.3), (0.90, 2.5), (0.90, 2.62)], 64)
    if not aft:
        # What leaks out is caught on eleven plates, one behind another, each fed off to a bar of its own.
        for k in range(7):
            r = 1.95 - 0.09 * k
            p.lathe("copper", round_z(0, AXIS, 2.72 + k * 0.155), [(0, -0.02), (r - 0.04, -0.02), (r, 0.0), (r - 0.04, 0.02), (0, 0.02)], 64)
            for a in (35, 145):
                b = math.radians(a + (k - 3) * 3.0)
                p.lathe("ceramic", round_z((r - 0.12) * math.cos(b), AXIS + (r - 0.12) * math.sin(b), 2.795 + k * 0.155), [(0.05, -0.055), (0.075, -0.03), (0.05, 0.0), (0.075, 0.03), (0.05, 0.055)], 16)
        for j in range(4):
            a = math.radians(45 + 90 * j)
            p.tube("steel", (1.62 * math.cos(a), AXIS + 1.62 * math.sin(a), 2.2), (1.62 * math.cos(a) * 0.72, AXIS + 1.62 * math.sin(a) * 0.72, 3.95), 0.06, 14)
        for x in (-0.55, 0.0, 0.55):
            bar(p, "copper", at(x, AXIS + 2.75, 3.25), (0.22, 1.9, 0.07), 0.015)
            bar(p, "copper", at(x, AXIS + 1.80, 3.04), (0.16, 0.10, 0.62), 0.015)
    else:
        # A throat that opens again, ribbed, out through the end of the ship.
        p.lathe("iron", round_z(0, AXIS), [(0.90, 2.60), (0.98, 2.62), (1.10, 2.90), (1.34, 3.3), (1.66, 3.7), (2.02, 4.1), (2.02, 4.3), (1.94, 4.3), (1.60, 3.76), (1.27, 3.35), (1.03, 2.95), (0.90, 2.70)], 72)
        # Bellows, between the throat and the ship's own end: the one shifts as it warms and the other does not, and the dark is outside.
        fold = [(1.96, 4.22), (2.10, 4.24)] + [(2.12 if j % 2 else 2.24, 4.30 + 0.085 * j) for j in range(8)] + [(2.10, 4.96), (1.90, 4.99)]
        p.lathe("steel", round_z(0, AXIS), fold, 80)
        for z in (4.25, 4.94):
            p.lathe("iron", round_z(0, AXIS, z), [(2.06, -0.05), (2.30, -0.05), (2.32, -0.03), (2.32, 0.03), (2.30, 0.05), (2.06, 0.05)], 80)
        for k in range(5):
            z = 2.92 + 0.27 * k
            r = 1.12 + 0.22 * k + 0.015 * k * k
            round_bar(p, "steel", round_z(0, AXIS, z), r, 0.045, 64)
        for j in range(8):
            a = math.radians(22.5 + 45 * j)
            p.tube("frame", (1.02 * math.cos(a) * 1.7, AXIS + 1.02 * 1.7 * math.sin(a), 2.25), (1.98 * math.cos(a), AXIS + 1.98 * math.sin(a), 4.0), 0.055, 12)
        # The valve in its neck, and the shaft from the wheel that works it.
        pod(p, "hull", at(1.02, AXIS, 2.60, 90), (0.56, 0.62, 0.42), 0.10, 0.05, 0.02, 5, 4)
        p.pipe("steel", [(1.42, AXIS, 2.60), (2.95, AXIS, 2.60), (2.95, 1.12, 2.60), (3.20, 1.12, 2.60)], 0.045, 0.16, 16)
        p.lathe("frame", at(2.95, 1.95, 2.60), [(0.045, -0.10), (0.10, -0.08), (0.10, 0.08), (0.045, 0.10)], 20)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def end(name, way=None, hole=None, side=-1):
    """The wall across an end of the hall, facing +z. `way`: the middle and half width of a doorway in it, `hole`: how wide a round one is, on the bottle's line."""
    p = Piece(name)
    line = [(x, y) for x, y in SECTION] + [(-x, y) for x, y in reversed(SECTION[:-1])]
    big = [(x * 1.05, max(-0.1, AXIS + (y - AXIS) * 1.05)) for x, y in line]
    holes = []
    if way:
        c, w, h = way
        holes.append(soften([(c - w, 0.02), (c + w, 0.02), (c + w, h), (c - w, h)], 0.12, 3))
    if hole:
        holes.append([(hole * math.cos(k * math.tau / 48), AXIS + hole * math.sin(k * math.tau / 48)) for k in range(48)])
    pierced(p, "iron", at(0, 0, -0.30), big, holes, 0.20, 0.02)
    # Broad ribs up it, and pads between.
    for x in (-4.55, -3.05, 3.05, 4.95):
        if way and abs(x - way[0]) < way[1] + 0.3:
            continue
        top = 3.9 if abs(x) > 4 else 5.9
        loft(p, "frame", up(x, 0, -0.10), [(0.50, 0.44, 0.08, 0.0), (0.34, 0.34, 0.08, 0.4), (0.34, 0.34, 0.08, top)], n=4)
    for y, rad, mat in ((1.62, 0.135, "bone"), (2.02, 0.095, "bone"), (2.34, 0.045, "copper")):  # the cold goes on through it, to the shaded side
        p.pipe(mat, [(side * 4.98, y, -0.24), (side * 4.98, y, 0.0)], rad, None, 20)
        p.lathe("steel", round_z(side * 4.98, y, -0.16), [(rad, -0.06), (rad + 0.05, -0.05), (rad + 0.05, 0.03), (rad + 0.02, 0.06), (rad, 0.06)], 24)
    shell(p, "hull", at(0, 6.05, -0.14), (4.6, 0.80, 0.20), 0.2, 0.06)
    if not hole:
        shell(p, "hull", at(0, 2.75, -0.14), (5.6, 5.3, 0.20), 0.3, 0.07)
    else:
        p.lathe("steel", round_z(0, AXIS, -0.06), [(hole - 0.02, -0.16), (hole + 0.34, -0.16), (hole + 0.34, 0.02), (hole + 0.30, 0.06), (hole + 0.04, 0.06), (hole - 0.02, 0.0), (hole - 0.02, -0.16)], 72)
        for k in range(24):
            a = (k + 0.5) * math.tau / 24
            bolt_head(p, at((hole + 0.17) * math.cos(a), AXIS + (hole + 0.17) * math.sin(a), 0.0, 0, 90), 0.036, "steel", 8)
    wear_rims(p, 0.012, 0.012)
    return lean(p)


def beams():
    """How the shove gets in. Two guns, one a side, each fed by a trunk out of the wheel room: what the wheels hold goes down these in a breath, and leaves
    as a beam of the fuel itself, into the bottle just behind its fore plug. Also the pair that carries off the heat it cannot use. 0 is the
    foot of the fore wall, and it is drawn along +z."""
    p = Piece("Beams")
    for s in (-1, 1):
        x, y, z = s * 3.42, 5.02, 6.25
        way = Vector((s * -1, (AXIS + 0.50 - y) / (3.42 - 0.86), 0)).normalized()  # from the elbow to the bottle
        a = math.degrees(math.atan2(way.y, way.x))
        p.lathe("steel", round_z(x, y, 0), [(0.27, -0.10), (0.46, -0.08), (0.46, 0.04), (0.40, 0.09), (0.27, 0.10)], 40)
        p.pipe("hull", [(x, y, -0.2), (x, y, z - 0.42)], 0.27, None, 32)
        for q in (1.3, 3.5):
            p.lathe("steel", round_z(x, y, q), [(0.27, -0.08), (0.33, -0.07), (0.33, 0.07), (0.27, 0.08)], 40)
        gun = at(x, y, z, 0, 0, a - 90)  # its y runs down the beam
        p.lathe("iron", gun, [(0, -0.62), (0.30, -0.62), (0.44, -0.54), (0.50, -0.42), (0.50, 0.42), (0.44, 0.56), (0.30, 0.68), (0.24, 0.80), (0.24, 2.05), (0.34, 2.08), (0.34, 2.20), (0.22, 2.22), (0.22, 2.60), (0, 2.60)], 48)
        for q in (-0.30, 0.0, 0.30):  # what fires it, ring over ring, and what keeps the rings apart
            p.lathe("ceramic", gun @ at(0, q, 0), [(0.50, -0.07), (0.57, -0.05), (0.60, 0.0), (0.57, 0.05), (0.50, 0.07)], 48)
            p.lathe("copper", gun @ at(0, q + 0.15, 0), [(0.50, -0.025), (0.62, -0.02), (0.62, 0.02), (0.50, 0.025)], 48)
        for j in range(10):
            b = j * math.tau / 10
            bolt_head(p, gun @ at(0.29 * math.cos(b), 2.075, 0.29 * math.sin(b), 0, -90), 0.022, "steel", 6)
        loft(p, "frame", at(x + s * 0.12, y + 0.34, z), [(0.44, 0.62, 0.08, 0.0), (0.34, 0.44, 0.08, 0.20), (0.34, 0.44, 0.08, 1.10)], n=4)  # hung from the slope of the hall
    for k, y in enumerate((0.62, 1.02)):  # out hot and back warm, and through the hull
        p.pipe("iron", [(-1.35, AXIS - 0.95 + 0.5 * k, 1.28 + 0.36 * k), (-2.55, AXIS - 0.95 + 0.5 * k, 1.28 + 0.36 * k), (-3.05, y, 1.28 + 0.36 * k), (-5.62, y, 1.28 + 0.36 * k)], 0.125, 0.22, 20)
        p.lathe("steel", at(-5.36, y, 1.28 + 0.36 * k, 0, 0, 90), [(0.125, -0.06), (0.20, -0.05), (0.20, 0.05), (0.125, 0.06)], 26)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


DOOR = (3.9, 1.10, 2.62)  # the doorway: its middle across, half its width, its height


def passage():
    """The short way between the wheels and the long fire: a tunnel through what keeps the one from the other. Its floor's middle is at 0, it is 3.9 long."""
    p = Piece("Passage")
    w, h, n = DOOR[1], DOOR[2], 3.90
    # The room of the wheels carries its own floor and lintel 0.15 into this end, so ours begin where those stop.
    p.box("sole", at(0, -0.06, 0.08), (w * 2, 0.12, n - 0.16), 0.004)
    p.box("iron", at(0, h + 0.06, 0.08), (w * 2 + 0.24, 0.12, n - 0.16), 0.01)
    for s in (-1, 1):
        p.box("shadow", at(s * (w + 0.14), h / 2, 0), (0.05, h, n), 0)
        for k in range(2):
            shell(p, "bone", at(s * (w + 0.045), 0.78 + k * 1.24, 0, -90 * s), (n - 0.16, 1.18, 0.12), 0.14, 0.04)
        p.box("strip", at(s * (w - 0.16), h - 0.012, 0), (0.05, 0.02, n - 0.6), 0.004)
        for z in (-n / 2, n / 2):
            loft(p, "frame", up(s * (w + 0.13), 0, z), [(0.36, 0.34, 0.06, 0.0), (0.30, 0.30, 0.06, 0.3), (0.30, 0.30, 0.06, h + 0.18)], n=4)
    for z in (-n / 2, n / 2):
        loft(p, "frame", at(-w - 0.28, h + 0.14, z, 90), [(0.34, 0.30, 0.06, 0.0), (0.34, 0.30, 0.06, w * 2 + 0.56)], n=4)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def door():
    """The door: a slab as thick as an arm is long, that rolls aside along the wall. Its foot's middle is at 0 and it faces -z, where the wheels are."""
    p = Piece("FireDoor")
    w, h = DOOR[1] * 2 + 0.34, DOOR[2] + 0.20
    shell(p, "iron", at(0, h / 2 + 0.02, 0.0), (w, h, 0.34), 0.16, 0.05)
    for s in (-1, 1):
        shell(p, "bone", at(0, h / 2 + 0.02, s * 0.165, 0 if s > 0 else 180), (w - 0.34, h - 0.34, 0.05), 0.14, 0.02)
        pod(p, "steel", at(0.72, 1.12, s * 0.185, 0 if s > 0 else 180), (0.12, 0.62, 0.09), 0.04, 0.03, 0.01, 5, 4)
        for y in (0.42, h - 0.42):
            for x in (-w / 2 + 0.36, w / 2 - 0.36):
                bolt_head(p, at(x, y, s * 0.188, 0, 90 * s), 0.030, "steel", 8)
    for x in (-0.72, 0.72):  # what it hangs by
        pod(p, "steel", at(x, h + 0.05, -0.12), (0.26, 0.24, 0.24), 0.05, 0.03, 0.01, 4, 3)
        p.lathe("steel", at(x, h + 0.17, -0.22, 0, 90), [(0, -0.05), (0.12, -0.05), (0.10, -0.02), (0.10, 0.02), (0.12, 0.05), (0, 0.05)], 26)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def door_rail():
    """What the door runs on, over it and a door's width along. Drawn round the doorway's foot."""
    p = Piece("DoorRail")
    w, h = DOOR[1] * 2 + 0.34, DOOR[2] + 0.20
    bar(p, "steel", at(-w / 2, h + 0.03, -0.22), (w * 2 + 0.3, 0.14, 0.06), 0.012)
    for x in (-w * 1.42, -w * 0.62, w * 0.42):
        pod(p, "frame", at(x, h + 0.03, 0.02, 180), (0.20, 0.34, 0.20), 0.04, 0.03, 0.01, 4, 3)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def watch():
    """Where nine people sat, three at a time: a room let into the wall beside the middle hoop, the only warm one, and its three chairs looking away
    from the fire at a wall of dead glass. It takes the place of a length's right-hand wall. Its floor's middle is as a length's."""
    p, r = Piece("Watch"), random.Random(5)
    ground(p)
    ribs_left(p)
    bay_walls(p, r, -2.5, 0.0, 1)
    bay_walls(p, r, 0.0, 2.5, 1)
    lamps(p, 1.25, -1)
    x0, x1, h, z = 5.10, 8.60, 2.90, 2.28
    for y, rad, mat in ((1.62, 0.135, "bone"), (2.02, 0.095, "bone"), (2.34, 0.045, "copper")):
        p.pipe(mat, [(-4.98, y, -2.5), (-4.98, y, 2.5)], rad, None, 20)
    # Its floor is a step up, soft underfoot, and it goes back three metres and a half.
    p.box("shadow", at((x0 + x1) / 2, -0.12, 0), (x1 - x0 + 0.4, 0.10, 5.0), 0)
    pierced(p, "cloth", up((x0 + x1) / 2 + 0.05, 0.02, 0), rounded(x1 - x0 - 0.12, z * 2 - 0.04, 0.04, 2), [], 0.10, 0.02)
    pod(p, "steel", up(x0 + 0.02, -0.06, 0), (0.16, z * 2, 0.14), 0.03, 0.02, 0.004, 4, 3)
    # Walls and lid, padded as the rooms upstairs are: something soft to the height of a chair's back, pale above that, and no square corner.
    def pads(m, long, cols, up_from=0.0):
        w = long / cols
        for c in range(cols):
            x = -long / 2 + w * (c + 0.5)
            shell(p, "cloth", m @ at(x, 0.50, 0), (w - 0.022, 0.94, 0.20), 0.06, 0.04)
            shell(p, "pad", m @ at(x, 1.88, 0), (w - 0.022, 1.76, 0.20), 0.07, 0.045)
        p.box("steel", m @ at(0, 0.985, 0.085), (long - 0.02, 0.026, 0.02), 0.004)
    for s in (-1, 1):
        pads(at((x0 + x1) / 2, 0, s * (z + 0.10), 0 if s < 0 else 180), x1 - x0 + 0.1, 3)
        loft(p, "pad", up(x1 + 0.02, 0, s * (z + 0.02)), [(0.52, 0.52, 0.24, 0.0), (0.52, 0.52, 0.24, h)], n=8)  # the back corners, rounded off
        loft(p, "pad", at(x0 - 0.02, h + 0.02, s * (z + 0.02), 0, 0, -90), [(0.44, 0.44, 0.20, 0.0), (0.44, 0.44, 0.20, x1 - x0)], n=8)  # and where they meet the lid
        p.box("shadow", at((x0 + x1) / 2, h / 2, s * (z + 0.23)), (x1 - x0 + 0.4, h + 0.4, 0.06), 0)
    pads(at(x1 + 0.10, 0, 0, -90), z * 2 + 0.1, 5)
    loft(p, "pad", at(x1 + 0.02, h + 0.02, -z, 90, 90), [(0.44, 0.44, 0.20, 0.0), (0.44, 0.44, 0.20, z * 2)], n=8)
    p.box("shadow", at(x1 + 0.24, h / 2, 0), (0.06, h + 0.4, 5.0), 0)
    for q in range(3):
        for c in (-1, 1):
            shell(p, "pad", at((x0 + x1) / 2 + 0.2 + c * 0.98, h + 0.08, (q - 1) * z * 0.667, 0, 90), (1.70, z * 0.667 - 0.022, 0.20), 0.07, 0.045)
    p.box("shadow", at((x0 + x1) / 2, h + 0.12, 0), (x1 - x0 + 0.3, 0.05, z * 2 + 0.3), 0)
    p.box("window", at((x0 + x1) / 2 + 0.2, h - 0.026, 0), (0.10, 0.02, z * 2 - 0.8), 0.004)
    bezel(p, "steel", at((x0 + x1) / 2 + 0.2, h - 0.02, 0, 90, 90), (z * 2 - 0.66, 0.22, 0.06), (z * 2 - 0.80, 0.10, 0.03), 0.03, 0.01, n=4)
    # Over the opening the hall's own wall goes on: a deep lintel, then its slope and its lid.
    loft(p, "frame", at(5.32, h + 0.40, -2.5), [(0.62, 0.66, 0.12, 0.0), (0.62, 0.66, 0.12, 5.0)], n=5)
    for s in (-1, 1):
        loft(p, "frame", up(5.32, 0, s * 2.44), [(0.70, 0.40, 0.09, 0.0), (0.50, 0.30, 0.09, 0.35), (0.50, 0.30, 0.09, h + 0.3)], n=4)
    for q in (-1.25, 1.25):
        for a, b, mat in ((SECTION[2], SECTION[3], "bone"), (SECTION[3], SECTION[4], "hull")):
            m, long = on_wall(a, b, q, 1)
            p.box("shadow", m @ at(0, 0, -0.22), (2.5, long + 0.4, 0.05), 0)
            shell(p, mat, m @ at(0, 0, -0.10), (2.0, long - 0.06, 0.18), 0.22, 0.07)
    # A shelf along the back that three could lean on, and the glass over it, all of it dead but one.
    # Each chair hangs on an arm that swings out from under the wall. Nothing stands on the floor, and there is a bar where three pairs of feet went.
    for q, foot in ((-1.4, -1.12), (0.1, 0.92), (1.5, 1.22)):
        p.tube("steel", (x1 - 0.12, 0.30, foot), (7.0 + 0.20, 0.30, q), 0.042, 16)
        p.lathe("steel", at(7.2, 0.30, q), [(0, -0.075), (0.085, -0.075), (0.095, -0.06), (0.095, 0.06), (0.085, 0.075), (0, 0.075)], 28)
        pod(p, "iron", at(x1 - 0.05, 0.30, foot, -90), (0.26, 0.34, 0.16), 0.06, 0.03, 0.01, 5, 4)
        p.lathe("steel", at(x1 - 0.16, 0.30, foot), [(0, -0.13), (0.06, -0.13), (0.06, 0.13), (0, 0.13)], 22)
    for a, b in ((-1.70, -0.66), (0.66, 1.70)):
        p.tube("steel", (x1 - 0.66, 0.16, a), (x1 - 0.66, 0.16, b), 0.024, 14)
        for q in (a + 0.10, b - 0.10):
            p.tube("steel", (x1 - 0.66, 0.16, q), (x1 - 0.02, 0.12, q), 0.018, 10)
    loft(p, "pad", at(x1 - 0.30, 0.86, -z + 0.06), [(0.62, 0.12, 0.05, 0.0), (0.62, 0.12, 0.05, z * 2 - 0.12)], n=5)
    for q in (-z + 0.5, 0.0, z - 0.5):
        loft(p, "hull", up(x1 - 0.22, 0.04, q), [(0.34, 0.20, 0.05, 0.0), (0.24, 0.14, 0.05, 0.12), (0.24, 0.14, 0.05, 0.80)], n=4)
    for q in (-1.42, 1.42):
        bezel(p, "steel", at(x1 - 0.01, 1.66, q, -90), (1.26, 0.86, 0.10), (1.14, 0.74, 0.06), 0.05, 0.018, n=5)
        shell(p, "fibre", at(x1 - 0.03, 1.66, q, -90), (1.14, 0.74, 0.012), 0.05, 0)
    wear_rims(p, 0.010, 0.010)
    return lean(p)


def ribs_left(p):
    for a, b, wide, deep in ((SECTION[0], SECTION[1], 0.78, 0.40), (SECTION[1], SECTION[2], 0.52, 0.34), (SECTION[2], SECTION[3], 0.52, 0.34), (SECTION[3], SECTION[4], 0.52, 0.34)):
        m, long = on_wall(a, b, 0.0, -1)
        loft(p, "frame", m @ up(0, -long / 2 - 0.09, 0.02), [(wide, deep, 0.09, 0.0), (wide, deep, 0.09, long + 0.18)], n=4)
    m, long = on_wall(SECTION[3], SECTION[4], 0.0, 1)
    loft(p, "frame", m @ up(0, -long / 2 - 0.09, 0.02), [(0.52, 0.34, 0.09, 0.0), (0.52, 0.34, 0.09, long + 0.18)], n=4)


def chair():
    """A watch chair: one shell for back and seat on a pin that turns, padding gone through at the front edge. It faces -z."""
    p = Piece("WatchChair")
    p.lathe("steel", at(), [(0, 0.34), (0.055, 0.34), (0.055, 0.38), (0.16, 0.39), (0.17, 0.405), (0, 0.41)], 36)
    line = [(0.27, 0.40, -0.30), (0.05, 0.41, -0.27), (-0.02, 0.44, 0.0), (0.0, 0.50, 0.20), (0.10, 0.72, 0.29), (0.18, 0.96, 0.33), (0.20, 1.16, 0.36)]
    side = [(0.50, -0.31, 0.44), (0.53, -0.10, 0.43), (0.52, 0.14, 0.45), (0.50, 0.24, 0.62), (0.47, 0.29, 0.84), (0.38, 0.33, 1.06), (0.26, 0.35, 1.18)]
    from parts import skin
    for grow, mat, lift in ((0.0, "bone", 0.0), (-0.07, "cloth", 0.045)):
        rings = []
        for k, (w, z, y) in enumerate(side):
            a, b = side[max(k - 1, 0)], side[min(k + 1, len(side) - 1)]
            way = Vector((0, b[2] - a[2], b[1] - a[1])).normalized()
            n = Vector((0, way.z, -way.y))  # up off the seat, forward off the back
            c = Vector((0, y, z)) + n * lift
            if mat == "cloth" and k in (0, len(side) - 1):
                c += (way if k == 0 else -way) * 0.03  # the padding stops short of the shell's edge
            t = 0.030 if mat == "bone" else 0.035
            rings.append([c + Vector((x, 0, 0)) + n * d for x, d in rounded((w + grow), t * 2, t * 0.9, 3)])
        skin(p, mat, rings, True, False)
    for s in (-1, 1):
        p.pipe("steel", [(s * 0.20, 0.42, 0.10), (s * 0.31, 0.44, 0.10), (s * 0.31, 0.66, 0.06), (s * 0.31, 0.68, -0.18)], 0.016, 0.06, 12)
        pod(p, "rubber", up(s * 0.31, 0.68, -0.06), (0.07, 0.30, 0.035), 0.03, 0.015, 0.004, 4, 3)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def desk():
    """What it is struck from: a slab set into the back wall between the dead glass, one screen over it, and a handle under a lid that two hands
    can take or four. It faces +z."""
    p = Piece("StrikeDesk")
    loft(p, "hull", up(0, 0, 0.10), [(1.16, 0.56, 0.08, 0.0), (1.10, 0.50, 0.08, 0.10), (1.06, 0.40, 0.08, 0.60), (1.06, 0.34, 0.08, 2.16), (0.98, 0.26, 0.08, 2.24)], n=5)
    bezel(p, "steel", at(0, 1.72, 0.292), (0.94, 0.70, 0.07), (0.82, 0.58, 0.04), 0.05, 0.018, n=5)
    shell(p, "screen", at(0, 1.72, 0.302), (0.82, 0.58, 0.012), 0.04, 0)
    pod(p, "bone", at(0, 1.06, 0.262), (0.92, 0.44, 0.05), 0.08, 0.03, 0.01, 5, 4)
    for s in (-1, 1):
        pod(p, "iron", at(s * 0.36, 1.06, 0.30), (0.10, 0.22, 0.13), 0.03, 0.02, 0.006, 4, 3)
        p.lathe("steel", at(s * 0.36, 1.06, 0.40, 0, 0, 90), [(0, -0.06), (0.036, -0.06), (0.036, 0.06), (0, 0.06)], 18)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def handle():
    """The handle itself, long enough for two droids side by side. It turns about x and hangs down until it is thrown."""
    p = Piece("StrikeHandle")
    for s in (-1, 1):
        p.pipe("steel", [(s * 0.29, 0, 0), (s * 0.29, -0.10, 0.03), (s * 0.29, -0.30, 0.05)], 0.022, 0.06, 14)
    p.lathe("red", at(0, -0.30, 0.05, 0, 0, 90), [(0, -0.36), (0.034, -0.36), (0.040, -0.34), (0.035, 0.0), (0.040, 0.34), (0.034, 0.36), (0, 0.36)], 24)
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.31), (0.020, -0.31), (0.020, 0.31), (0, 0.31)], 16)
    return lean(p)


def pump():
    """What sends the cold round: two round compressors lying in a cast bed, plumbed into the three lines along the wall. It faces +x from the
    wall it grew out of: drawn facing +z."""
    p = Piece("ColdPump")
    loft(p, "hull", up(0, 0, -0.10), [(3.00, 1.10, 0.12, 0.0), (2.94, 1.04, 0.12, 0.12), (2.70, 0.80, 0.12, 0.30), (2.70, 0.80, 0.12, 0.44)], n=5)
    for s in (-1, 1):
        m = at(s * 0.68, 1.02, -0.06, 0, 0, 90)
        p.lathe("iron", m, [(0, -0.58), (0.30, -0.58), (0.42, -0.52), (0.50, -0.42), (0.50, 0.42), (0.42, 0.52), (0.30, 0.58), (0, 0.58)], 56)
        for k in range(7):
            p.lathe("steel", m @ at(0, -0.36 + 0.12 * k, 0), [(0.50, -0.012), (0.545, -0.012), (0.55, 0.0), (0.545, 0.012), (0.50, 0.012)], 56)
        p.pipe("bone", [(s * 0.68, 1.48, -0.06), (s * 0.68, 1.62 if s < 0 else 2.02, -0.06), (s * 0.68, 1.62 if s < 0 else 2.02, -0.44)], 0.10, 0.14, 18)
        p.lathe("steel", at(s * 0.68, 1.50, -0.06), [(0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.10, 0.06)], 24)
    pod(p, "bone", at(0, 0.62, 0.30), (0.62, 0.42, 0.16), 0.06, 0.03, 0.01, 5, 4)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def tanks():
    """What it burned. Two long bottles in the wall by the aft plug, and a glass that tells what is in them. It faces +z."""
    p = Piece("Tanks")
    for k, y in enumerate((0.72, 1.86)):
        m = at(0, y, -0.02, 0, 0, 90)
        p.lathe("bone", m, [(0, -1.32), (0.20, -1.30), (0.38, -1.20), (0.48, -1.02), (0.48, 1.02), (0.38, 1.20), (0.20, 1.30), (0, 1.32)], 60)
        for x in (-0.74, 0.74):
            p.lathe("frame", at(x, y, -0.02, 0, 0, 90), [(0.48, -0.09), (0.53, -0.08), (0.53, 0.08), (0.48, 0.09)], 60)
        p.pipe("steel", [(1.30, y, -0.02), (1.52, y, -0.02), (1.52, 2.60, -0.02), (1.52, 2.60, -0.50)], 0.035, 0.10, 14)
    for x in (-0.74, 0.74):
        loft(p, "frame", up(x, 0, -0.24), [(0.46, 0.80, 0.08, 0.0), (0.30, 0.50, 0.08, 0.30), (0.30, 0.40, 0.08, 2.50)], n=4)
    pod(p, "hull", at(0, 1.30, 0.42), (0.86, 0.42, 0.14), 0.06, 0.03, 0.01, 5, 4)
    bezel(p, "steel", at(0, 1.30, 0.555), (0.72, 0.28, 0.06), (0.62, 0.19, 0.03), 0.03, 0.012, n=5)
    shell(p, "screen", at(0, 1.30, 0.562), (0.62, 0.19, 0.008), 0.03, 0)
    wear_rims(p, 0.008, 0.008)
    return lean(p)


def drawing():
    """A child's drawing, on the wall where whoever sat with their back to the fire would see it: a ship, and a yellow line out of the back of it.
    A sheet as big as two hands, taped at the corners, its foot curling. It faces +z."""
    p, r = Piece("Drawing"), random.Random(8)
    w, h, n = 0.42, 0.30, 8
    from parts import lofted
    def lift(x, y): return 0.004 + 0.030 * max(0.0, -(y / h) - 0.18) ** 2 * (1.4 if x > 0 else 0.6)
    lofted(p, "paper", [[Vector((x, y, lift(x, y))) for x in [w * (i / n - 0.5) for i in range(n + 1)]] for y in [h * (j / n - 0.5) for j in range(n + 1)]], False, Vector((0, 0, 9)))
    def stroke(mat, pts, wide=0.006):
        for (a, b), (c, d) in zip(pts, pts[1:]):
            for k in range(3):
                x0, y0 = a + (c - a) * k / 3 + r.uniform(-1, 1) * 0.0015, b + (d - b) * k / 3 + r.uniform(-1, 1) * 0.0015
                x1, y1 = a + (c - a) * (k + 1.1) / 3, b + (d - b) * (k + 1.1) / 3
                m = math.degrees(math.atan2(y1 - y0, x1 - x0))
                p.box(mat, at((x0 + x1) / 2, (y0 + y1) / 2, lift((x0 + x1) / 2, (y0 + y1) / 2) + 0.0012, 0, 0, m), (math.hypot(x1 - x0, y1 - y0), wide, 0.0010), 0)
    stroke("crayon", [(-0.05, 0.03), (0.13, 0.035), (0.165, 0.005), (0.135, -0.03), (-0.05, -0.028), (-0.05, 0.03)])  # the ship
    stroke("crayon", [(-0.05, 0.03), (-0.075, 0.055), (-0.075, -0.05), (-0.05, -0.028)])
    for k in range(4):
        x = -0.02 + 0.036 * k
        stroke("crayon", [(x, 0.008), (x + 0.013, 0.008), (x + 0.013, -0.008), (x, -0.008), (x, 0.008)], 0.004)
    for q in (0.0, 0.007, -0.008):
        stroke("grinder", [(-0.08, q), (-0.12, q + 0.006), (-0.155, q - 0.004), (-0.195, q + 0.003)], 0.009)  # and the yellow line
    for k, (x, y) in enumerate(((0.10, 0.105), (-0.03, 0.115), (-0.14, 0.09), (0.17, 0.085))):
        stroke("crayon", [(x - 0.008, y), (x + 0.008, y)], 0.004)
        stroke("crayon", [(x, y - 0.008), (x, y + 0.008)], 0.004)
    stroke("crayon", [(0.02, -0.075), (0.02, -0.105)], 0.005)  # somebody small, waving
    stroke("crayon", [(0.005, -0.075), (0.02, -0.088), (0.038, -0.070)], 0.004)
    stroke("crayon", [(0.010, -0.125), (0.02, -0.105), (0.030, -0.125)], 0.004)
    for x in (-0.19, 0.19):
        p.box("cloth", at(x, 0.137, 0.006, 0, 0, 40 if x < 0 else -36), (0.05, 0.018, 0.001), 0)
    return lean(p)


if __name__ == "__main__":
    start(soft=0.03, grid=1.3, near=0.8)
    length("Length0", 3, 0), length("Length1", 7, 1), length("Length2", 12, 2), watch()
    end("Fore", DOOR), end("Aft", None, 1.98, 1)
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.02, 0.6, 0.35
    hoop(), hoop("HoopBurnt", True), vessel(), vessel("VesselOpen", True), cover(), plug("PlugFore", False), plug("PlugAft", True)
    feed(), feed("ColdFeedCut", True), beams(), passage(), door(), door_rail(), chair(), desk(), pump(), tanks()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.01, 0.4, 0.15
    pipe_part(), lead_part(), link(), handle(), drawing()
    export(sys.argv[sys.argv.index("--") + 1])
