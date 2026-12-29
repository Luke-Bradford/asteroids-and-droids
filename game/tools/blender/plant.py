"""The hall of the long fire: sixty-five metres of the ship, eleven hoops round one vessel, and what nine people kept it cold by.

blender --background --factory-startup --python tools/blender/plant.py -- <work.blend>
Drawn round the middle of the floor, x across the ship, y up, z aft; hoops and vessels round their own foot. mill_fire.gd and mill_gallery.gd
have the same places, and fire.py has what is bumped into, what is carried off, and the fire itself.

What it is for. The hoops are one string: forty thousand amps go in at the first, from each to the next under the floor, and home again along the
shaded wall in bare copper. Each hoop hangs in a jacket with nothing in it. So the shaded wall has what is cold (out, back, and a third pipe
for what boils off) and the copper; the other wall has people: a cupboard to each hoop that opens the string if it warms, the wires that tell
it so, air to breathe if a line lets go, and somewhere to put a coat. The vessel is wrapped in heated cloth, for it was baked before it was
ever cold. Whatever on these walls is none of those was left there by somebody.
"""
import json
import math
import random
import sys
from bisect import bisect
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import fire  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
import wheels  # noqa: E402
from fire import AXIS, INNER, OUTER, TERM, TUBE, round_z  # noqa: E402
from fit import DEEP, Raw, box, cabinet, collar, grab_rail, hooks, hung_lamp, loom, mark, nut, plating, quilt, run, tray  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bar, bezel, curve, flex, gland, hatch, loft, louvres, pierced, pod, rounded, screws, shell, skin, soften, up  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402

# Which pieces share a page, and how many dots across it is.
PAGES = {
    "hulla": (4096, ["Hull0", "Hull1", "Hull2", "Hull3", "Hull4", "Hull5"]),
    "hullb": (4096, ["Hull7", "Hull8", "Hull9", "Hull10", "Hull11", "Hull12", "Fore", "Aft"]),
    "over": (4096, [f"Over{k}" for k in range(13)]),
    "fit": (4096, [f"Fit{k}" for k in range(13) if k != 6]),
    "hoops": (4096, ["Hoop", "HoopBurnt", "VesselA", "VesselB", "VesselC", "VesselOpen", "Cover", "Link", "ColdFeed", "ColdFeedCut"]),
    "ends": (4096, ["PlugFore", "PlugAft", "Beams", "ColdPump", "Tanks", "Passage", "FireWindlass"]),
    "watch": (4096, ["Hull6", "Fit6", "WatchChair", "StrikeDesk", "StrikeHandle", "Drawing"]),
    "door": (1024, ["FireDoor", "DoorRail"]),
}
AIR = "-5.9,-0.3,-36.8,9.1,6.9,33.4 0.6"  # what of it is filled with points of light, and how far apart; build_skins.sh reads it
LIGHT = "lamps fire"  # what throws light in it; so does it that

LONG, N = 5.0, 13
W, H, HIP = 5.5, 6.42, 3.70  # the frames' inner face: half across, the underside of the beams, and where the side starts to lean in
LEAN = 29.36
TIP = W - (H - HIP) * math.tan(math.radians(LEAN))
STEEP = (H - HIP) / math.cos(math.radians(LEAN))
END = 32.5
BUS = ((-5.24, 3.02), (-5.24, 3.24))
COLD = ((-4.98, 1.62, 0.135, "dull"), (-4.98, 2.02, 0.095, "lagging"), (-4.98, 2.34, 0.045, "copper"))
ROOF = ((-2.10, 6.20, 0.045, "lagging"), (-1.96, 6.22, 0.026, "copper"), (2.22, 6.20, 0.034, "pipe"))  # thin ones, under the roof from end to end
LAMP = (3.92, 4.72)  # over either walk
LIT = {1: (0, 1, 3, 4, 5, 7, 9, 11, 12), -1: (0, 2, 3, 5, 7, 8, 10, 12)}  # of the twelve on each side, those that still burn
SOLID = []  # what stands out from the walls far enough to be walked into: middle and size


def star(z=0.0):
    return at(W, 0, z, -90)  # its x runs aft


def port(z=0.0):
    return at(-W, 0, z, 90)  # its x runs forward


def leaning(q):
    return q @ at(0, HIP, 0, 0, LEAN)


def ring(r, x=0.0, y=0.0, n=56):
    return [(x + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]


def band(p, mat, r, a0, a1, z0, z1, thick, n=20):
    """A strip bent round the bottle's own line, from one angle to another."""
    rows = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        rows.append([Vector((q * math.cos(a), AXIS + q * math.sin(a), z)) for q, z in ((r, z0), (r + thick, z0), (r + thick, z1), (r, z1))])
    skin(p, mat, rows)


def facing(p, draw, to):
    """What `draw` makes is one sheet, and looks towards `to` of its own middle."""
    n = len(p.bm.faces)
    draw()
    p.bm.faces.ensure_lookup_table()
    p.inward += [(f, to(f.calc_center_median())) for f in p.bm.faces[n:]]


def about(r, a, z, turn=0.0):
    """A place on something round: out from it is y."""
    b = math.radians(a)
    return at(r * math.cos(b), AXIS + r * math.sin(b), z, 0, 0, a - 90) @ at(yaw=turn)


# --- the ship round it -----------------------------------------------------------------------------

def rib(p, z, wide=0.20, left=0.0, right=0.0):
    """One of her frames, right round: a web standing in off the plate with holes cut in it to save weight, and a flange along its inner edge.
    `left`, `right`: how high up it starts on either side, where something else carries it."""
    into, out = W, W + DEEP
    top = H + DEEP
    tip2 = TIP + DEEP * math.tan(math.radians((90 - LEAN) / 2))
    hip2 = HIP + DEEP * math.tan(math.radians(LEAN / 2))
    inner = [(into, right), (into, HIP), (TIP, H), (-TIP, H), (-into, HIP), (-into, left)]
    outer = [(-out, left), (-out, hip2), (-tip2, top), (tip2, top), (out, hip2), (out, right)]
    cut = []
    for s, low in ((1, right), (-1, left)):
        for k in range(4):
            y = 0.98 + k * 0.62
            if y > low + 0.3:
                cut.append([(s * (W + DEEP / 2 + 0.01) + a, y + b) for a, b in rounded(0.15, 0.30, 0.074, 3)])
        m = leaning(star(0) if s > 0 else port(0))
        for k in range(4):
            c = m @ Vector((0, 0.42 + k * 0.62, -DEEP / 2 - 0.01))
            t = math.radians(LEAN) * s
            cut.append([(c.x + a * math.cos(t) - b * math.sin(t), c.y + a * math.sin(t) + b * math.cos(t)) for a, b in rounded(0.15, 0.30, 0.074, 3)])
    for k in range(-5, 6):
        cut.append([(k * 0.66 + a, H + DEEP / 2 + 0.01 + b) for a, b in rounded(0.34, 0.16, 0.078, 3)])
    pierced(p, "frame", at(0, 0, z), inner + outer, cut, 0.026, 0.004)
    rows = []
    t = 0.022
    for (x, y), (nx, ny) in zip(inner, ((-1, 0), (-1, -math.tan(math.radians(LEAN / 2))), (-math.tan(math.radians((90 - LEAN) / 2)), -1), (math.tan(math.radians((90 - LEAN) / 2)), -1), (1, -math.tan(math.radians(LEAN / 2))), (1, 0))):
        rows.append([Vector((x + nx * d, y + ny * d, z + e)) for d, e in ((0, -wide / 2), (t, -wide / 2), (t, wide / 2), (0, wide / 2))])
    skin(p, "frame", rows)
    for s, low in ((1, right), (-1, left)):  # knees at the floor, a plate over each bend
        q = star(z) if s > 0 else port(z)
        if low == 0:
            for side in (-1, 1):
                if s > 0 and abs(z) < 2.6 and side * z < 0:
                    continue  # it would come through the lining of the cab
                pierced(p, "frame", q @ at(side * 0.013, 0, -0.17), [(0, 0), (side * 0.30, 0), (side * 0.30, 0.05), (side * 0.05, 0.34), (0, 0.34)], [], 0.018, 0.004)
            p.box("frame", q @ at(0, 0.012, -0.17), (wide + 0.10, 0.024, 0.40), 0.005)
            for a in (-1, 1):
                for b in (-0.06, -0.28):
                    nut(p, q @ at(a * (wide / 2 + 0.018), 0.024, b), 0.013)
        for b in (-1, 1):
            for c in (0.09, 0.20):
                for m in ((leaning(q) @ at(b * (wide / 2 - 0.035), c, t + 0.001, 0, FACE)), q @ at(b * (wide / 2 - 0.035), HIP - c, t + 0.001, 0, FACE)):
                    if low < HIP - 0.5 or m.translation.y > HIP:
                        nut(p, m, 0.011)


def floor(p, f, k, z0, z1, watch=False):
    """Plates a man could lift between two, screwed down: treaded where boots go, plain and pale under the cold, where whatever ran off the hoops was to
    be seen. Between the two, covers over the trench that the leads run in."""
    q, mid = random.Random(40 + k), (z0 + z1) / 2
    for s in (-1, 1):
        zs = [z0, mid + q.choice((-0.62, 0.0, 0.0, 0.62)), z1]
        for a, b in zip(zs, zs[1:]):
            for x0, x1 in ((2.80, 4.16), (4.16, W + 0.02 if not (watch and s > 0) else 5.02)):
                pierced(p, "tread", up(s * (x0 + x1) / 2, -0.07, (a + b) / 2), rounded(x1 - x0 - 0.006, b - a - 0.006, 0.02, 2), [], 0.14, 0.004)
                n = 4
                for i in range(n):
                    for z in (a + 0.06, b - 0.06):
                        if q.random() < 0.06:
                            continue
                        c = at(s * (x0 + 0.07 + i * (x1 - x0 - 0.14) / (n - 1)), 0.0, z)
                        f.lathe("shadow", c, [(0.017, 0.0008), (0, 0.0008)], 10)
                        f.lathe("steel", c, [(0.013, 0.001), (0.011, 0.0022), (0.005, 0.0022), (0.004, 0.001), (0, 0.001)], 9)
        # The trench covers: short, so that one man can lift one, with a slot at each end for his fingers.
        cuts = [z0, z0 + 1.28, mid - 0.40, mid + 0.40, z1 - 1.28, z1]
        for a, b in zip(cuts, cuts[1:]):
            slots = [[(u * 0.10 + x, v * ((b - a) / 2 - 0.10) + y) for x, y in rounded(0.075, 0.022, 0.0105, 3)] for u in (-1, 1) for v in (-1, 1)]
            pierced(p, "alu", up(s * 2.44, -0.07, (a + b) / 2), rounded(0.70, b - a - 0.008, 0.015, 2), slots, 0.14, 0.003)
        p.box("walkline", at(s * 3.02, 0.001, mid), (0.09, 0.0025, z1 - z0 - 0.012), 0)
        p.box("shadow", at(s * 3.9, -0.16, mid), (3.4, 0.03, z1 - z0), 0)
        p.box("shadow", at(s * 2.44, -0.17, mid), (0.76, 0.03, z1 - z0), 0)
        if not (watch and s > 0):
            p.box("primer", at(s * (W + DEEP / 2 + 0.01), -0.055, mid), (DEEP + 0.04, 0.02, z1 - z0), 0)
        if not (watch and s > 0):  # what runs off the floor goes to a gutter at the foot of the wall, and there it stays
            loft(p, "frame", (star(mid) if s > 0 else port(mid)) @ at(-(z1 - z0) / 2, 0.05, -0.02, 90), [(0.05, 0.10, 0.008, 0.0), (0.05, 0.10, 0.008, z1 - z0)], n=2)
    # Under the ring: a dished tray in two halves, and a drain down the middle of it.
    for s in (-1, 1):
        for a, b in ((z0, mid), (mid, z1)):
            pierced(p, "pipe", up(s * 1.09, -0.09, (a + b) / 2), rounded(1.99, b - a - 0.006, 0.02, 2), [], 0.14, 0.004)
            for z in (a + 0.07, b - 0.07):
                for x in (0.16, 0.78, 1.40, 2.0):
                    nut(f, at(s * x, -0.02, z), 0.007)
        p.box("steel", at(s * 0.085, -0.012, mid), (0.012, 0.03, z1 - z0), 0.003)
    p.box("shadow", at(0, -0.10, mid), (0.17, 0.02, z1 - z0), 0)
    for i in range(int((z1 - z0) / 0.042)):
        p.box("steel", at(0, -0.018, z0 + 0.021 + i * 0.042), (0.158, 0.018, 0.005), 0)


def hull(k):
    """Five metres of her, a frame at its fore end and a heavier one in its middle, where the hoop is braced."""
    p, f = Raw(f"Hull{k}"), Raw(f"Fit{k}")
    z0, z1, mid = -END + k * LONG, -END + (k + 1) * LONG, -END + (k + 0.5) * LONG
    watch = k == N // 2
    floor(p, f, k, z0, z1, watch)
    if k:
        rib(p, z0, 0.20)
    rib(p, mid, 0.30, 0.0, 3.36 if watch else 0.0)
    ends = (z0 - (0.40 if k == 0 else 0.0), z1 + (0.40 if k == N - 1 else 0.0))
    for a, b in ((ends[0], mid), (mid, ends[1])):
        for s in (-1, 1):
            q = star() if s > 0 else port()
            x0, x1 = (a, b) if s > 0 else (-b, -a)
            low = 3.30 if watch and s > 0 else 0.0
            plating(p, q, x0, x1, low, HIP + 0.10, seams=(2.72,), fine=1.0)
            plating(p, leaning(q), x0, x1, -0.10, STEEP + 0.22, seams=(1.9,), fine=1.5)
        plating(p, at(0, H, 0, 0, FACE), -TIP - 0.25, TIP + 0.25, a, b, seams=(), fine=1.8)
    if 0 < k < N - 1:
        braces(p, f, mid)
    return p, f


def braces(p, f, z):
    """What keeps the hoop from walking off: from the heavy frame, two girders level with its shoulders and two struts from the deck head,
    each ending in a pin, with a block of glass and resin between the ship's warmth and the hoop."""
    for s in (-1, 1):
        a, b = Vector((s * 5.50, 3.55, z)), Vector((s * 2.86, AXIS + 0.70, z))
        long, m = (b - a).length, aim(a, b)
        n = s  # which way its y runs
        web = [(-0.20, -long / 2), (0.20, -long / 2), (0.11, -long / 2 + 0.75), (0.09, long / 2), (-0.09, long / 2), (-0.11, -long / 2 + 0.75)]
        holes = [[(u, -long / 2 + 0.55 + i * 0.42 + v) for u, v in rounded(0.13 - 0.010 * i, 0.22, 0.06, 3)] for i in range(4)]
        turn = m if abs((m.to_3x3() @ Vector((0, 0, 1))).z) > 0.5 else m @ at(yaw=90)
        pierced(p, "frame", turn, web, holes, 0.024, 0.004)
        for side in (-1, 1):
            rows = [[turn @ Vector((side * (x + d), y, e)) for d, e in ((0, -0.085), (0.018, -0.085), (0.018, 0.085), (0, 0.085))] for x, y in ((0.20, -long / 2), (0.11, -long / 2 + 0.75), (0.09, long / 2))]
            skin(p, "frame", rows)
        p.box("frame", at(s * 5.475, 3.55, z), (0.030, 0.62, 0.34), 0.004)
        for y in (-0.25, -0.08, 0.08, 0.25):
            for e in (-1, 1):
                nut(f, at(s * 5.460, 3.55 + y, z + e * 0.13, 0, 0, 90 * s), 0.014)
        end = b
        p.box("frame", at(end.x, end.y, z), (0.030, 0.30, 0.30), 0.004)
        p.box("ceramic", at(end.x - s * 0.055, end.y, z), (0.075, 0.26, 0.26), 0.008)
        p.box("steel", at(end.x - s * 0.115, end.y, z), (0.040, 0.30, 0.30), 0.005)
        for y in (-1, 1):
            for e in (-1, 1):
                nut(f, at(end.x + s * 0.016, end.y + y * 0.115, z + e * 0.115, 0, 0, -90 * s), 0.012)
        c, d = Vector((s * 3.02, 6.40, z)), Vector((s * 1.30, AXIS + 2.23, z))
        way = (d - c).normalized()
        p.tube("frame", c + way * 0.28, d - way * 0.30, 0.055, 14)
        for spot, w in ((c, way), (d, -way)):
            e = aim(spot + w * 0.10, spot + w * 0.34)
            f.lathe("steel", e, [(0, 0.17), (0.040, 0.17), (0.040, 0.08), (0.062, 0.08), (0.062, 0.0), (0.040, 0.0), (0.040, -0.06), (0, -0.06)], 6)
            for u in (-1, 1):
                p.box("steel", aim(spot - w * 0.02, spot + w * 0.16) @ at(0, 0, u * 0.045), (0.10, 0.20, 0.020), 0.005)
            f.lathe("steel", at(spot.x, spot.y, z, 0, FACE), [(0, -0.085), (0.032, -0.085), (0.032, -0.068), (0.020, -0.068), (0.020, 0.068), (0.032, 0.068), (0.032, 0.085), (0, 0.085)], 12)
        p.box("frame", at(c.x, H - 0.02, z), (0.34, 0.03, 0.26), 0.004)
    placard(f, round((z + END) / LONG - 0.5), z)


HANGS = {3: 4.0, 7: -21.0, 8: -3.0, 11: 6.0}  # those that have let go at one corner, and how far each has swung


def placard(f, n, z):
    """Whose hoop it is, a hand and a half high, hung under the girder over either walk: whoever comes in by the door reads all eleven, one behind another."""
    for s in (-1, 1):
        lean = HANGS.get(n, 0.0) if s > 0 else 0.0
        m = at(s * 3.34, 3.375, z) @ at(-0.13 if lean < 0 else 0.13, 0, 0) @ at(0, 0, 0, 0, 0, lean) @ at(0.13 if lean < 0 else -0.13, -0.17, 0)
        shell(f, "skin_pale", m, (0.32, 0.32, 0.005), 0.024, 0.0015)
        for x in (-0.13, 0.13):
            if abs(lean) < 10 or x * lean > 0:
                f.box("steel", at(s * 3.34 + x, 3.415, z + 0.006), (0.022, 0.13, 0.004), 0.001)
                nut(f, at(s * 3.34 + x, 3.365, z + 0.008, 0, FACE), 0.006)
        for yaw in (0, 180):
            mark(f, m @ at(yaw=yaw) @ at(0, 0, 0.0026), f"num{n}", 0.30)


# --- what hangs on it --------------------------------------------------------------------------------

def saddle(p, x, y, z, r, wall):
    """What holds a cold pipe off a frame: a steel arm, and between it and the pipe a block of something that lets no warmth by."""
    s = 1 if x > wall else -1
    p.box("steel", at((wall + x) / 2, y - r - 0.050, z), (abs(x - wall) + r, 0.030, 0.085), 0.004)
    p.box("steel", at(wall + s * 0.008, y - r - 0.05, z), (0.014, 0.17, 0.13), 0.003)
    p.box("ceramic", at(x, y - r - 0.012, z), (r * 1.5, 0.050, 0.075), 0.005)
    p.lathe("steel", round_z(x, y, z), [(r, -0.020), (r + 0.005, -0.020), (r + 0.005, 0.020), (r, 0.020)], 22)


def joint(p, x, y, z, r, bolts=10):
    """Two flanges and the ring that seals them, of a jacketed line."""
    for s in (-1, 1):
        p.lathe("steel", round_z(x, y, z), [(r, s * 0.004), (r + 0.052, s * 0.004), (r + 0.052, s * 0.022), (r + 0.006, s * 0.022), (r, s * 0.034)][::s], 26)
    p.lathe("copper", round_z(x, y, z), [(r + 0.044, -0.004), (r + 0.044, 0.004)], 26)
    for k in range(bolts):
        a = (k + 0.5) * math.tau / bolts
        for s in (-1, 1):
            nut(p, at(x + (r + 0.031) * math.cos(a), y + (r + 0.031) * math.sin(a), z + s * 0.022, 0, FACE * s), 0.0075)


def bellows(p, mat, where, r, long, n=9, high=0.022):
    prof = [(r, -long / 2)]
    for k in range(n * 2 + 1):
        prof.append((r + (high if k % 2 else 0.003), -long / 2 + long * (k + 0.5) / (n * 2 + 1)))
    p.lathe(mat, where, [*prof, (r, long / 2)], 30)


def cold_lines(p, f, k, z0, z1):
    """Out, back, and what boils off. The first has a jacket with nothing in it and so is bare steel and never white; the other two were lagged."""
    first, last = k == 0, k == N - 1
    a, b = z0 - (0.25 if first else 0), z1 + (0.25 if last else 0)
    mid = (z0 + z1) / 2
    for x, y, r, m in COLD:
        p.tube(m, (x, y, a), (x, y, b), r, 24)
    x, y, r, _ = COLD[0]
    joint(f, x, y, z0 + 1.02 if not first else z0 + 1.6, r)
    if k % 3 == 1:
        bellows(f, "steel", round_z(x, y, z1 - 1.05), r, 0.36)
        for a_ in (45, 135, 225, 315):
            c = Vector((x + (r + 0.045) * math.cos(math.radians(a_)), y + (r + 0.045) * math.sin(math.radians(a_)), 0))
            f.lathe("steel", round_z(c.x, c.y, z1 - 1.05), [(0, -0.232), (0.006, -0.23), (0.006, 0.23), (0, 0.232)], 8)
            for s in (-1, 1):
                nut(f, at(c.x, c.y, z1 - 1.05 + s * 0.214, 0, FACE * s), 0.012)
        for s in (-1, 1):  # what they pull on: a ring either side of it
            f.lathe("steel", round_z(x, y, z1 - 1.05 + s * 0.205), [(r, -0.007), (r + 0.070, -0.007), (r + 0.070, 0.007), (r, 0.007)], 30)
    elif k % 3 == 2:  # where they pumped the jacket out, and shut it off for good
        w = at(x, y, z1 - 1.0, 0, 0, -38)
        f.lathe("steel", w, [(0.045, r - 0.01), (0.045, r + 0.05), (0.068, r + 0.05), (0.068, r + 0.075), (0.040, r + 0.080), (0.040, r + 0.13), (0, r + 0.135)], 20)
        f.lathe("tag_yellow", w, [(0.042, r + 0.10), (0.047, r + 0.10), (0.047, r + 0.132), (0, r + 0.139)], 16)
    x, y, r, _ = COLD[1]
    for z in (z0 + 0.45, z0 + 1.55, z1 - 1.5, z1 - 0.5):
        f.lathe("strap", round_z(x, y, z), [(r, -0.026), (r + 0.003, -0.025), (r + 0.003, 0.025), (r, 0.026)], 22)
    for z in ([z0] if k else []) + [mid]:
        for x, y, r, _ in COLD:
            saddle(f, x, y, z, r, -W)
    if 0 < k < N - 1:  # to each hoop its own tap off either line
        for (x, y, r, _), z in ((COLD[0], mid - 0.16), (COLD[1], mid + 0.16)):
            f.lathe("steel", at(x, y, z, 0, 0, -90), [(r * 0.8, 0.0), (0.112, r * 0.7), (0.112, r + 0.03), (0.150, r + 0.03), (0.150, r + 0.052), (0.09, r + 0.052)], 24)
            for j in range(8):
                t = (j + 0.5) * math.tau / 8
                nut(f, at(x + r + 0.052, y + 0.131 * math.cos(t), z + 0.131 * math.sin(t), 0, 0, -90), 0.0075)
    for (x, y, r, _), name, z, way in ((COLD[0], "cold_out", z0 + 1.55, 1), (COLD[1], "cold_back", z1 - 1.0, -1), (COLD[2], "breather", z0 + 0.75, -1)):
        if (k + (0 if name == "cold_out" else 1 if name == "cold_back" else 2)) % 3 == 0:
            f.lathe("skin_white", round_z(x, y, z), [(r, -0.15), (r + 0.002, -0.15), (r + 0.002, 0.15), (r, 0.15)], 24)
            mark(f, at(x, y, z, 90) @ at(0, 0, r + 0.0025), name, min(0.052, r * 0.9), 0 if way < 0 else 180)


def bus(p, f, k, z0, z1):
    """The way home for what the string carries: two bars of bare copper on blocks, from the last hoop back to the wheels."""
    end = z1 if k < N - 2 else z0 + 2.9
    a = z0 - (0.35 if k == 0 else 0)
    for x, y in BUS:
        for o in (0, 0.036):
            bar(p, "copper", at(x + o, y, (a + end) / 2), (0.022, 0.13, end - a - 0.004), 0.004)
        lap = z0 + (1.15 if k % 2 else 3.85)
        if lap < end - 0.3:
            p.box("copper", at(x + 0.018, y, lap), (0.100, 0.138, 0.28), 0.005)
            for s in (-1, 1):
                for t in (-1, 1):
                    nut(f, at(x + 0.068, y + s * 0.036, lap + t * 0.085, 0, 0, -90), 0.014)
    for z in ([z0] if k else []) + [(z0 + z1) / 2]:
        loft(p, "ceramic", at(-W - 0.002, 3.13, z, 90), [(0.17, 0.50, 0.02, 0.0), (0.17, 0.50, 0.02, 0.05), (0.10, 0.44, 0.02, 0.065), (0.10, 0.44, 0.02, 0.17)], n=3)
        for x, y in BUS:
            loft(p, "ceramic", at(-W + 0.16, y, z, 90), [(0.09, 0.11, 0.02, 0.0), (0.13, 0.165, 0.02, 0.012), (0.13, 0.165, 0.02, 0.024), (0.09, 0.11, 0.02, 0.036), (0.09, 0.15, 0.02, 0.048), (0.09, 0.15, 0.02, 0.080)], n=3)
    if k == N - 2:  # down off the wall, and under the floor to the last hoop
        for (x, y), o in zip(BUS, (-0.10, 0.10)):
            p.box("copper", at(x + 0.06, y, end - 0.05), (0.09, 0.14, 0.10), 0.006)
            lead(f, [(x + 0.10, y, end - 0.05), (x + 0.24, y - 0.16, end + o), (x + 0.10, 2.72, end + 0.10 + o), (x + 0.02, 2.0, end + 0.30 + o), (x + 0.10, 0.9, end + 0.30 + o), (x + 0.16, 0.25, end + 0.30 + o), (x + 0.16, -0.05, end + 0.30 + o)], 0.052)
            gland(f, at(x + 0.16, 0.0, end + 0.30 + o), 0.060)


def ladder(f, k, z0, z1):
    """What tells the watch how it goes: every hoop's wires, along the wall over people's heads. There are fewer of them the farther aft one goes. At either
    end it goes on through the wall, in a frame packed with rubber."""
    a, b = z0 - (0.215 if k == 0 else 0), z1 + (0.215 if k == N - 1 else 0)
    tray(f, (W - 0.27, 3.36, a), (W - 0.27, 3.36, b), 0.40, 70 + k, max(5, 14 - k), [z - a for z in ((z0,) if k else ()) + ((z0 + z1) / 2,)], out=(-1, 0, 0), mat="alu")


def trunk(p, f, k, z0, z1):
    """Air: one round trunk down the walk's side, a mouth over every other length."""
    x, y, r = 4.36, 5.36, 0.17
    p.lathe("alu", round_z(x, y, 0), [(r, z0 - (0.3 if k == 0 else 0)), (r, z1 + (0.3 if k == N - 1 else 0))], 34)
    for z in (z0 + 0.95, z0 + 2.95, z1 - 0.35):
        f.lathe("alu", round_z(x, y, z), [(r, -0.045), (r + 0.018, -0.040), (r + 0.018, -0.010), (r + 0.011, -0.007), (r + 0.011, 0.007), (r + 0.018, 0.010), (r + 0.018, 0.040), (r, 0.045)], 34)
        f.box("steel", at(x - r - 0.02, y - 0.02, z), (0.03, 0.045, 0.045), 0.004)
    for z in ([z0] if k else []) + [(z0 + z1) / 2]:
        f.lathe("steel", round_z(x, y, z), [(r, -0.018), (r + 0.005, -0.018), (r + 0.005, 0.018), (r, 0.018)], 34)
        f.tube("steel", (x, y + r, z), (x, y + r + 0.42, z), 0.008, 8)
    if k % 2:
        z = z0 + 1.95
        loft(p, "alu", up(x, y - r - 0.20, z), [(0.24, 0.62, 0.03, 0.0), (0.24, 0.62, 0.03, 0.03), (0.20, 0.34, 0.08, 0.24)], n=4)
        for j in range(9):
            f.box("alu", at(x, y - r - 0.197, z - 0.26 + j * 0.065, 0, 40), (0.21, 0.003, 0.058), 0)


def over(p, f, k, z0, z1):
    """What there is to see by, and pipes that go the length of her."""
    mid = (z0 + z1) / 2
    for s in (1, -1):
        z = mid - 1.25 if (k + (s > 0)) % 2 else mid + 1.25
        x, y = s * LAMP[0], LAMP[1]
        hung_lamp(f, at(x, y, z, 90), 1.9, k in LIT[s])
        if k in LIT[s]:  # open along its top too, or the roof would be black
            p.box("strip", at(x, y + 0.003, z), (0.028, 0.004, 1.30), 0)
        for q in (-0.68, 0.68):  # on two drop rods from a channel between frames
            f.tube("steel", (x, y + 0.03, z + q), (x, H + DEEP, z + q), 0.007, 8)
            f.box("steel", at(x, H + DEEP - 0.008, z + q), (0.09, 0.016, 0.09), 0.003)
        f.pipe("cable", [(x, y + 0.02, z + 0.86), (x, y + 0.16, z + 0.90), (x + s * 0.06, y + 0.40, z + 0.70), (x + s * 0.02, H + DEEP + 0.02, z + 0.69)], 0.008, 0.10, 7)
    for x, y, r, m in ROOF:
        p.tube(m, (x, y, z0 - (0.25 if k == 0 else 0)), (x, y, z1 + (0.25 if k == N - 1 else 0)), r, 16)
        for z in ([z0] if k else []) + [mid]:
            f.lathe("steel", round_z(x, y, z), [(r, -0.016), (r + 0.005, -0.016), (r + 0.005, 0.016), (r, 0.016)], 16)
            f.box("steel", at(x, (y + r + H) / 2, z), (0.030, H - y - r, 0.008), 0.001)
        if m != "copper":
            f.lathe("strap" if m == "lagging" else "steel", round_z(x, y, z0 + 1.4 + (k * 0.7) % 2), [(r, -0.03), (r + 0.012, -0.03), (r + 0.012, 0.03), (r, 0.03)], 16)


def quiet(f, q, x, y, w, h, seed, **more):
    quilt(f, q, x, y, w, h, seed, **{"fine": 1.35, "tie": 0.34 + 0.05 * (seed % 4), **more})


def slope(q, x):
    """The leaning part of a wall, seen from its own middle, for something to be hung on."""
    return leaning(q) @ at(x, 0, 0)


def guard(p, f, z, n):
    """One hoop's own cupboard: it feels the hoop, and opens the string if that warms. Its feet are wet with nothing and its lamp is out."""
    q = star()
    r = random.Random(n)
    cabinet(p, q @ at(z, 0, -DEEP + 0.05), 0.92, 1.74, 0.40, 200 + n, "skin_pale" if n % 4 else "skin_white", True, (("lamp_dead", "lamp_green"), ("lamp_dead", "lamp_dead"), ("lamp_green",))[n % 3], meters=1 + n % 2, ajar=26.0 if n == 4 else 0.0)
    mark(f, q @ at(z + 0.06, 1.74, 0.10), f"qd{n}", 0.085)
    loom(f, [q @ Vector(v) for v in ((z - 0.2, 1.80, -0.12), (z - 0.18, 2.1, -0.16), (z - 0.05, 2.7, -0.14), (z, 3.2, -0.02), (z, 3.38, 0.10))], 6 + n % 4, 230 + n, 0.032)
    if r.random() < 0.6:
        mark(f, q @ at(z - 0.22, 1.35, 0.10), f"tag{1 + n % 12}", 0.032, r.uniform(-4, 4))


def bottle(f, q, x, y, r, high, mat="tag_yellow"):
    c = q @ at(x, y, -DEEP + r + 0.05)
    f.lathe(mat, c, [(0, 0), (r * 0.8, 0.0), (r, 0.03), (r, high - r * 0.8), (r * 0.85, high - r * 0.35), (r * 0.45, high), (0, high)], 24)
    f.lathe("steel", c @ at(0, high, 0), [(0.026, 0), (0.026, 0.06), (0.036, 0.07), (0.036, 0.095), (0, 0.095)], 14)
    return c


def breathers(p, f, z, gone=()):
    """Six sets of ten minutes' air on a board, for if the cold ever lets go: it takes all the air there is and puts something in its place."""
    q = star()
    shell(f, "skin_white", q @ at(z, 1.28, -DEEP + 0.055), (1.74, 0.86, 0.018), 0.03, 0.004)
    screws(f, q @ at(z, 1.28, -DEEP + 0.064), [(a * 0.82, b * 0.38) for a in (-1, -0.33, 0.33, 1) for b in (-1, 1)], 0.008)
    for j in range(6):
        x = z - 0.70 + j * 0.28
        f.box("alu", q @ at(x, 1.00, -DEEP + 0.13), (0.17, 0.012, 0.13), 0.003)
        f.box("strap", q @ at(x, 1.36, -DEEP + 0.205), (0.17, 0.035, 0.004), 0)
        if j in gone:
            continue
        c = bottle(f, q @ at(0, 0, 0.012), x, 1.01, 0.062, 0.46, "tag_yellow")
        f.pipe("rubber", [c @ Vector(v) for v in ((0.02, 0.52, 0), (0.07, 0.56, 0.05), (0.07, 0.40, 0.09), (0.02, 0.22, 0.10), (-0.03, 0.34, 0.09))], 0.012, 0.05, 8)
        pod(f, "rubber", c @ at(-0.03, 0.38, 0.080), (0.11, 0.13, 0.07), 0.045, 0.03, 0.008, 4, 3)
    mark(f, q @ at(z - 0.30, 1.90, -DEEP + 0.05), "sets", 0.24)


def lockers(p, f, z, n, seed):
    """Where the coats were, and the boots."""
    q, r = star(), random.Random(seed)
    for j in range(n):
        x = z + (j - (n - 1) / 2) * 0.56
        cabinet(p, q @ at(x, 0, -DEEP + 0.05), 0.55, 1.92, 0.38, seed + j, "skin_white" if j else "skin_pale", False, None, ajar=(0, 34, 0, 0)[(j + seed) % 4])
        mark(f, q @ at(x + 0.04, 1.72, 0.08), f"tag{1 + (seed + j) % 12}", 0.040, r.uniform(-2, 2))


def rail(f, z, long, worn=False):
    grab_rail(f, star() @ at(z, 1.10, 0.012), long, "steel" if worn else "tag_yellow")


def repair(p, q, x, y, w, h):
    """A patch somebody welded on in a hurry, over whatever is behind it: bare plate, a fat bead round it, and what the heat did to the paint."""
    c = q @ at(x, y, -DEEP + 0.010)
    pierced(p, "steel", c, soften([(-w / 2, -h / 2 + 0.02), (w / 2, -h / 2), (w / 2 - 0.03, h / 2), (-w / 2 + 0.01, h / 2 - 0.03)], 0.05, 3), [], 0.010, 0.002)
    r = random.Random(round(x * 100))
    line = soften([(-w / 2, -h / 2 + 0.02), (w / 2, -h / 2), (w / 2 - 0.03, h / 2), (-w / 2 + 0.01, h / 2 - 0.03)], 0.05, 3)
    beads = []
    for a, b in zip(line, line[1:] + line[:1]):
        n = max(1, round(math.dist(a, b) / 0.012))
        beads += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    rings = []
    for i, (a, b) in enumerate(beads):
        c_, d = beads[(i + 1) % len(beads)]
        way = Vector((c_ - a, d - b, 0)).normalized()
        side = Vector((way.y, -way.x, 0))
        g = 0.0085 + r.uniform(-0.002, 0.002)
        rings.append([c @ (Vector((a, b, 0.001)) + side * g * math.cos(t) + Vector((0, 0, g * 0.8 * math.sin(t)))) for t in (k * math.tau / 7 for k in range(7))])
    skin(p, "cast_dark", rings, loop=True)


def socket(f, s, z, top, seed):
    w = (star() if s > 0 else port()) @ at(s * z + 0.055, 0, 0.012)
    box(f, w @ at(0, 1.32), 0.085, 0.13, 0.055, "skin_white", 0, seed, "lamp_dead" if seed % 3 else "lamp_green")
    f.pipe("pipe", [w @ Vector(v) for v in ((0, 1.38, 0.022), (0, 1.60, 0.014), (0, top, 0.014))], 0.0095, 0.06, 8)
    for y in (1.75, 2.37, 2.99):
        if y < top:
            f.box("steel", w @ at(0, y, 0.012), (0.052, 0.016, 0.026), 0.002)


def walls(p, f, k, z0, z1):
    """Length by length, what hangs there and why. The fore half of each is `a`, the after half `b`; no two lengths are the same length."""
    q, o, mid = star(), port(), (z0 + z1) / 2
    a, b = z0 + 1.25, z0 + 3.75
    wide = 2.20
    fr = 156 + k * 4  # her frames are numbered from the stem
    for z, n in ((z0, fr - 2), (mid, fr)):
        if f"fr{n}" in fit.MARKS and not (k == 0 and z == z0) and not (k == 6 and z == mid):
            mark(f, q @ at(z, 2.62, 0.0225), f"fr{n}", 0.05, 90)
        if f"fr{n}" in fit.MARKS and k:
            mark(f, o @ at(-z, 1.12, 0.0225), f"fr{n}", 0.05, 90)
    # The shaded side: cloth behind the cold, most of it, from the pipes up to where she leans in; and nobody troubled below that.
    for i, z in enumerate((a, b)):
        j = k * 2 + i
        if k == 0 and i == 0 or k == N - 1:
            continue
        if j not in (5, 12, 19):
            quiet(f, o, -z, 1.92, wide, 1.42, 300 + j, fallen={9: ("br", 0.45), 16: ("tl", 0.55)}.get(j))
        if j % 5 != 2:
            quiet(f, leaning(o), -z, 1.42 - 0.20 * (j % 2), wide, (2.05, 1.60, 2.30)[j % 3], 340 + j, tie=0.44, fallen={7: ("br", 0.5), 14: ("tr", 0.8)}.get(j), fine=1.7)
        if j % 4 == 1:  # and over the walk, where a man could knock his head
            quiet(f, leaning(q), z, 1.62, wide, 1.50, 380 + j, tie=0.44, fine=1.7)
    if k % 3 == 0 and k:
        mark(f, o @ at(-a, 2.76, -DEEP + 0.05), "bus", 0.19)
    if k % 4 == 1:
        mark(f, o @ at(-b + 0.4, 0.82, -DEEP + 0.05), "nocut", 0.17)
    if k in (2, 5, 8, 11):
        socket(f, -1, z0, 2.9, k)
    if k in (1, 4, 9, 11):
        socket(f, 1, z0, 3.1, k + 1)
    # The side one walks.
    if k == 0:
        hooks(f, q @ at(a + 0.30, 1.52, -DEEP + 0.045), 5, 1.10)
        mark(f, q @ at(a + 0.30, 2.20, -DEEP + 0.047), "magnet", 0.44)
        mark(f, up(3.9, 0.0, z0 + 1.0), "deck", 0.36)
    elif k == 1:
        guard(p, f, b - 0.45, 1)
        breathers(p, f, a, (2, 5))
        box(f, q @ at(b + 0.62, 1.45, -DEEP + 0.045), 0.30, 0.40, 0.15, "skin_white", 3, 5, "lamp_dead")
        mark(f, q @ at(b + 0.62, 1.86, -DEEP + 0.05), "watchair", 0.080)
    elif k == 2:
        guard(p, f, a - 0.35, 2)
        cabinet(p, q @ at(b, 0, -DEEP + 0.05), 1.90, 2.12, 0.42, 221, "skin_pale", True, ("lamp_dead", "lamp_dead", "lamp_green"), leaf=3, meters=2)
        mark(f, q @ at(b - 0.62, 2.02, 0.12), "string", 0.13)
        mark(f, q @ at(b + 0.05, 1.10, 0.12), "note_tape", 0.09, -3)
        for j in range(2):
            f.pipe("rubber", [q @ Vector(v) for v in ((b - 0.4 + j * 0.16, 2.18, -0.1), (b - 0.4 + j * 0.16, 2.7, -0.12), (b - 0.3 + j * 0.2, 3.7, -0.16), (b - 0.3 + j * 0.2, 4.2, -0.30))], 0.040, 0.18, 12)
    elif k == 3:  # the third hoop: whoever had the watch stood here, for it was always the last to be cold
        guard(p, f, b + 0.50, 3)
        rail(f, a, 2.1, True)
        quiet(f, q, a, 2.02, wide, 1.42, 401, fallen=("tr", 0.75))
        mark(f, q @ at(b - 0.55, 1.55, -DEEP + 0.047), "tally", 0.20, 2)
        mark(f, q @ at(b - 0.52, 1.30, -DEEP + 0.047), "note_slow", 0.050, -2)
    elif k == 4:
        guard(p, f, a + 0.40, 4)
        cabinet(p, q @ at(b + 0.1, 0, -DEEP + 0.05), 1.25, 1.60, 0.40, 222, "skin_white", True, ("lamp_dead",), leaf=2, meters=1)
        mark(f, q @ at(b - 0.20, 1.56, 0.10), "dump", 0.10)
        for j in range(11):  # what it all goes into when the string opens: ribbons of steel in a cage, hung where the heat can go
            f.box("cast_dark", slope(q, b - 0.55 + j * 0.13) @ at(0, 1.45, -0.20), (0.008, 0.95, 0.16), 0)
        for y in (0.94, 1.96):
            bar(f, "frame", slope(q, b + 0.1) @ at(0, y, -0.20), (1.55, 0.05, 0.22), 0.006)
        for s_ in (-1, 1):
            bar(f, "frame", slope(q, b + 0.1 + s_ * 0.76) @ at(0, 1.45, -0.20), (0.04, 1.06, 0.22), 0.006)
    elif k == 5:
        guard(p, f, b + 0.55, 5)
        lockers(p, f, a, 3, 60)
        cabinet(p, q @ at(b - 0.62, 0, -DEEP + 0.05), 0.95, 1.35, 0.40, 223, "skin_pale", True, ("lamp_green", "lamp_dead"), meters=2)
        mark(f, q @ at(b - 0.62, 1.38, 0.10), "vac", 0.080)
    elif k == 7:
        guard(p, f, b - 0.55, 7)
        quiet(f, q, a, 1.62, wide, 2.05, 402)
        rail(f, a, 1.5)
        box(f, q @ at(b + 0.52, 1.52, -DEEP + 0.045), 0.42, 0.55, 0.18, "skin_pale", 4, 9, None)
    elif k == 8:
        guard(p, f, a - 0.45, 8)
        cabinet(p, q @ at(b - 0.2, 0, -DEEP + 0.05), 1.30, 1.90, 0.42, 224, "skin_pale", True, ("lamp_dead", "lamp_green"), leaf=2)
        mark(f, q @ at(b - 0.52, 1.84, 0.12), "bake", 0.11)
        repair(p, q, a + 0.62, 1.55, 0.62, 0.74)
    elif k == 9:
        guard(p, f, b + 0.35, 9)
        breathers(p, f, a + 0.05, (0, 1, 4))
        quiet(f, q, b - 0.62, 1.60, 0.92, 1.9, 403)
    elif k == 10:
        guard(p, f, a + 0.25, 10)
        rail(f, b, 1.8)
        quiet(f, q, b, 2.05, wide, 1.30, 404, fallen=("bl", 0.35))
        for j, y in enumerate((0.42, 0.62)):
            run(f, [q @ Vector(v) for v in ((b - 0.98, y, -DEEP), (b - 0.98, y, -0.12), (b + 0.98, y, -0.12), (b + 0.98, y, -DEEP))], 0.034, ("lagging", "pipe")[j], 1.0)
    elif k == 11:
        guard(p, f, a - 0.42, 11)
        box(f, q @ at(a + 0.55, 1.50, -DEEP + 0.045), 0.32, 0.42, 0.15, "skin_white", 3, 11, "lamp_dead")
    elif k == 12:
        quiet(f, q, a + 0.2, 1.9, 1.8, 1.8, 405)
    if k not in (0, 6, 12):  # and to the hoop, from its cupboard, by way of the ladder and the deck: a box where the two meet
        y = 0.62 if k % 2 else 0.70
        box(f, o @ at(-(mid + 0.62), y, -DEEP + 0.045), 0.34, 0.26, 0.13, "skin_pale", 2, 40 + k, "lamp_green" if k % 3 == 0 else "lamp_dead")
        mark(f, o @ at(-(mid + 0.62), y, -DEEP + 0.18), f"box{k}", 0.060)
    if k in (1, 4, 8, 11):  # what a man with a glass looked along the hall at, to see that she had not bent
        w = q @ at(z0, 1.92, 0.024)
        f.lathe("steel", w @ at(pitch=FACE), [(0.055, 0), (0.055, 0.006), (0.030, 0.010), (0.030, 0.05), (0.046, 0.055), (0.046, 0.062), (0, 0.062)], 20)
        mark(f, w @ at(0, -0.105, -0.001), "survey", 0.042)
    # What has run down it since.
    for i, (s, x, y, h) in enumerate((((-1, a + 0.4, 0.60, 0.55), (1, b + 1.0, 2.55, 0.42)), ((-1, b - 0.5, 0.50, 0.7),), ((1, a - 0.9, 2.85, 0.6), (-1, a, 0.55, 0.5)))[k % 3]):
        if not (k == 6 and s > 0) and k:
            mark(f, (q @ at(x) if s > 0 else o @ at(-x)) @ at(0, y, -DEEP + 0.05), f"wept{1 + (k + i) % 3}", h)


def ground(p, f, k, z0, z1):
    """What is on the floor: numbers for whoever cannot see the hoop, and what was spilt."""
    mid, r = (z0 + z1) / 2, random.Random(k + 5)
    if 0 < k < N - 1:
        mark(f, up(3.62, 0.0, mid, 180), f"walk{k}", 0.42)  # the right way up for whoever comes in
        if k % 3 == 1:
            mark(f, up(3.40, 0.0, z0 + 0.6, 90), "clear", 0.10)
        mark(f, up(-3.60, 0.0, z0 + r.uniform(0.6, 4.2), r.uniform(0, 360)), f"ring{1 + k % 2}", r.uniform(0.5, 1.0))
        for i in range(2):
            mark(f, up(r.uniform(-1.3, 1.3), -0.02, z0 + r.uniform(0.5, 4.5), r.uniform(0, 360)), f"ring{1 + (k + i) % 2}", r.uniform(0.6, 1.3))
    trolley(f, k, z0, z1)
    if k in (2, 7, 9):
        mark(f, up(4.4, 0.0, z0 + 2.0, 60 * k), f"spilt{1 + k % 2}", 0.55)
    if k in (4, 8, 11):
        mark(f, up(-4.4, 0.0, z0 + 3.0, 50 * k), f"spilt{1 + k % 2}", 0.8)


def length(k):
    p, f = hull(k)
    z0, z1 = -END + k * LONG, -END + (k + 1) * LONG
    cold_lines(p, f, k, z0, z1)
    if k < N - 1:
        bus(p, f, k, z0, z1)
    ladder(f, k, z0, z1)
    trunk(p, f, k, z0, z1)
    over(p, f, k, z0, z1)
    walls(p, f, k, z0, z1)
    ground(p, f, k, z0, z1)
    if k == N // 2:
        watch(p, f)
    return p, f


# --- the hoops, and what runs through them -----------------------------------------------------------

CASE = 2.50  # how far out the jacket goes between its rims
HALF = 0.50


def cheek(a0, a1, r0, r1, n=6):
    """A flat piece cut to the round of the hoop, as an outline."""
    out = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n)), AXIS + r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return out + [(r0 * math.cos(math.radians(a1 + (a0 - a1) * k / n)), AXIS + r0 * math.sin(math.radians(a1 + (a0 - a1) * k / n))) for k in range(n + 1)]


def foot(p, s):
    """What twenty-eight tons stand on: plate and web up from the deck, a hand's breadth of glass and resin that keeps the ship's warmth out,
    then web again, cut to the round of the jacket."""
    x = s * 1.62
    p.box("cast_dark", at(x, 0.0, 0), (1.30, 0.03, 1.40), 0.004)  # what it was levelled on
    p.box("frame", at(x, 0.030, 0), (1.22, 0.036, 1.32), 0.006)
    for a in (-0.54, 0.54):
        for b in (-0.58, -0.20, 0.20, 0.58):
            nut(p, at(x + a, 0.048, b, 17 * b), 0.021)
    for z in (-0.38, 0.38):
        p.box("frame", at(x, 0.19, z), (1.02, 0.29, 0.028), 0.004)
    for a in (-0.40, 0.0, 0.40):
        p.box("frame", at(x + a, 0.19, 0), (0.024, 0.29, 0.76), 0.004)
    p.box("frame", at(x, 0.350, 0), (1.10, 0.030, 0.98), 0.005)
    p.box("ceramic", at(x, 0.400, 0), (1.04, 0.070, 0.92), 0.004)
    p.box("steel", at(x, 0.450, 0), (1.10, 0.030, 0.98), 0.005)
    for a in (-0.49, 0.49):
        for b in (-0.43, 0.43):
            nut(p, at(x + a, 0.465, b), 0.018)
            p.lathe("steel", at(x + a, 0.335, b, 0, 180), [(0.030, 0), (0.030, 0.018), (0, 0.018)], 6)

    def under(x_, r=CASE + 0.006):
        return AXIS - math.sqrt(max(0.0, r * r - x_ * x_))
    for z in (-0.40, 0.40):
        xs = [s * (1.62 + 0.46 * (1 - 2 * k / 8)) for k in range(9)]
        out = [(s * 1.12, 0.465), (s * 2.12, 0.465), (s * 2.10, 0.60)] + [(x_, under(x_)) for x_ in xs if under(x_) > 0.62]
        out = out if s > 0 else out[::-1]
        pierced(p, "frame", at(0, 0, z), out, [[(s * 1.83 + a, 0.80 + b) for a, b in rounded(0.22, 0.26, 0.10, 4)]], 0.030, 0.004)
    for x_ in (1.30, 1.62, 1.96):
        top = under(x_)
        p.box("frame", at(s * x_, (0.465 + top) / 2, 0), (0.024, top - 0.465, 0.78), 0.004)
    rows = []
    for k in range(9):
        a = math.radians(-62 + 28 * k / 8)
        rows.append([Vector((s * q * math.cos(a), AXIS + q * math.sin(a), z)) for q, z in ((CASE, -0.46), (CASE + 0.026, -0.46), (CASE + 0.026, 0.46), (CASE, 0.46))])
    skin(p, "frame", rows)


def hoop(name="Hoop", burnt=False):
    """One of the eleven. What one sees is its jacket, a steel box bent round, with nothing in it but the winding hung in the middle; a rim
    bolted up at each side of it, inside and out; and eight clamps right over the lot, for when it fires it tries to burst itself."""
    p = Raw(name)
    h = HALF
    facing(p, lambda: p.lathe("case", round_z(0, AXIS), [(INNER, -h + 0.036), (INNER, h - 0.036)], 110), lambda c: Vector((0, AXIS, c.z)))
    p.lathe("case", round_z(0, AXIS), [(CASE, -h + 0.02), (CASE, h - 0.02)], 110)
    for s in (-1, 1):
        facing(p, lambda: p.lathe("case", round_z(0, AXIS, s * (h - 0.035)), [(INNER, 0), (CASE, 0)], 110), lambda c: c + Vector((0, 0, s)))
        for r0, r1, n, b in ((INNER, INNER + 0.115, 44, 0.013), (CASE - 0.115, CASE + 0.045, 64, 0.016)):
            p.lathe("steel", round_z(0, AXIS, s * h), [(r0, -0.036 * s), (r0, 0.018 * s), (r0 + 0.004, 0.022 * s), (r1 - 0.004, 0.022 * s), (r1, 0.018 * s), (r1, -0.036 * s), (r0, -0.036 * s)][::s], 110)
            for k in range(n):
                a = (k + 0.5) * math.tau / n
                q = (r0 + r1) / 2 - (0.012 if r0 > 2 else 0)
                nut(p, at(q * math.cos(a), AXIS + q * math.sin(a), s * (h + 0.022), 0, FACE * s), b)
        for k in range(24):  # flats on edge from rim to rim, or the dark outside of it would push its face in
            a = (k + 0.5) * 15.0
            if min(abs(a - c) for c in fire.CLAMPS) < 7.4:
                continue
            m = at(0, AXIS, s * (h - 0.036), 0, 0, a)
            p.box("case", m @ at((INNER + CASE) / 2, 0, s * 0.022), (CASE - INNER - 0.24, 0.014, 0.044), 0.003)
    for z in (-0.24, 0.24):  # two flats bent round the outside
        p.lathe("case", round_z(0, AXIS, z), [(CASE, -0.009), (CASE + 0.040, -0.009), (CASE + 0.040, 0.009), (CASE, 0.009)], 110)
    for k, a in enumerate(fire.CLAMPS):
        for s in (-1, 1):
            hole = [((2.02 + u) * math.cos(math.radians(a)) - v * math.sin(math.radians(a)), AXIS + (2.02 + u) * math.sin(math.radians(a)) + v * math.cos(math.radians(a))) for u, v in rounded(0.42, 0.15, 0.07, 4)]
            pierced(p, "frame", at(0, 0, s * (h + 0.040)), cheek(a - 5.2, a + 5.2, INNER + 0.005, OUTER - 0.045), [hole], 0.034, 0.005)
            for r in (1.68, 2.38):
                for w in (-0.105, 0.105):
                    c = at(0, AXIS, 0, 0, 0, a) @ at(r, w, s * (h + 0.057), 0, FACE * s)
                    nut(p, c, 0.021)
        for r, t in ((OUTER - 0.050, 0.040), (INNER - 0.034, 0.034)):
            band(p, "frame", r, a - 5.2, a + 5.2, -h - 0.057, h + 0.057, t, 5)
        if k not in (4, 5, 6, 7):
            for w in (-0.13, 0.13):
                for z in (-0.40, -0.13, 0.13, 0.40):
                    nut(p, about(OUTER - 0.010, a, z) @ at(w, 0, 0), 0.015)
    for s in (-1, 1):
        foot(p, s)
        m = about(CASE + 0.03, 90 - s * 9.5, 0)  # where a crane took hold of it, once
        pierced(p, "tag_yellow", m @ at(yaw=90), [(-0.13, -0.03), (0.13, -0.03), (0.06, 0.13), (-0.06, 0.13)], [ring(0.036, 0, 0.065, 16)], 0.034, 0.005)
    turret(p, burnt)
    # The cold comes in on the other side, high up: a box with its own bolted lid, where pipe goes through jacket and touches it nowhere.
    b = math.radians(180 + 24)
    q = (OUTER * math.cos(b), AXIS + OUTER * math.sin(b))
    loft(p, "skin_pale", at(q[0] + 0.14, q[1], 0, -90), [(0.60, 0.48, 0.05, 0), (0.60, 0.48, 0.05, 0.30)], n=5)
    loft(p, "steel", at(q[0] + 0.14, q[1], 0, -90), [(0.66, 0.54, 0.06, 0.300), (0.66, 0.54, 0.06, 0.324), (0.66, 0.54, 0.06, 0.348), (0.655, 0.535, 0.06, 0.352)], n=5)
    for i in range(5):
        for t in (-1, 1):
            nut(p, at(q[0] - 0.212, q[1] + t * 0.243, (i - 2) * 0.145, 0, 0, 90), 0.0105)
    for i in (-1, 0, 1):
        for t in (-1, 1):
            nut(p, at(q[0] - 0.212, q[1] + i * 0.13, t * 0.305, 0, 0, 90), 0.0105)
    # A small valve at its top, for the day the winding boils: it lets go into the third pipe and not into the room.
    m = about(CASE, 118, 0.0)
    p.lathe("steel", m, [(0.075, -0.02), (0.075, 0.10), (0.110, 0.10), (0.110, 0.135), (0.050, 0.140), (0.050, 0.26), (0.062, 0.265), (0.062, 0.33), (0.030, 0.35), (0, 0.352)], 22)
    # Its nerves: a dozen wires as thin as string, out through one plug, down the flank and into the deck.
    n = at(0, AXIS, 0, 0, 0, -58) @ at(CASE - 0.30, 0, h - 0.035)
    box(p, n, 0.20, 0.16, 0.075, "skin_white", 0, 3, None)
    loom(p, [n @ Vector((0.11, 0, 0.04)), n @ Vector((0.24, 0.02, 0.075)), (1.72, 0.98, h + 0.09), (1.84, 0.52, h + 0.05), (2.24, 0.30, h + 0.02), (2.32, 0.03, h - 0.02), (2.32, -0.05, h - 0.02)], 7, 5, 0.022, (0.004, 0.008), sides=6)
    collar(p, (2.32, 0.0, h - 0.02), (0, 1, 0), 0.030)
    made = at(0, AXIS, 0, 0, 0, -20) @ at(2.03, 0.0, h - 0.0345, 0, 0, 20)
    p.box("steel", made @ at(0, 0.02, 0.002), (0.300, 0.182, 0.006), 0.0015)
    screws(p, made @ at(0, 0.02, 0.005), [(a * 0.138, c * 0.080) for a in (-1, 1) for c in (-1, 1)], 0.006)
    mark(p, made @ at(0, 0.02, 0.007), "maker", 0.155)
    p.done()
    return p


def lead(p, points, r=0.058):
    """Forty thousand amps' worth: bare rope of copper in a hose with water in it, smooth, laced round with cord so that it does not kick apart when
    the string opens."""
    flex(p, points, r, "rubber", False, None, 18)
    line = curve(points, 0.02)
    for a, b in ((line[0], line[2]), (line[-1], line[-3])):  # a lug pressed on over either end
        p.lathe("steel", aim(a, a + (b - a).normalized() * 0.02), [(0, -0.062), (r * 0.9, -0.062), (r * 1.16, -0.048), (r * 1.16, 0.020), (r * 1.09, 0.030), (r * 1.09, 0.052), (r * 1.15, 0.060), (r * 1.15, 0.080), (r * 1.08, 0.090), (r * 1.08, 0.125), (r, 0.130)], 28)
    gone, last = 0.0, 0.0
    for a, b in zip(line, line[1:]):
        gone += (b - a).length
        if gone - last > 0.21 and gone < sum((d - c).length for c, d in zip(line, line[1:])) - 0.18:
            last = gone
            p.lathe("strap", aim(a, b), [(r, -0.014), (r + 0.004, -0.012), (r + 0.004, 0.012), (r, 0.014)], 16)


def stool(p, z, w, r):
    """What one hoop of a plug stands on: two feet, as the great ones have, but low."""
    def under(x):
        return AXIS - math.sqrt(r * r - x * x)
    for s in (-1, 1):
        a, b = 0.70, 1.52
        mid = s * (a + b) / 2
        p.box("cast_dark", at(mid, 0.0, z), (b - a + 0.16, 0.03, w + 0.04), 0.004)
        p.box("frame", at(mid, 0.030, z), (b - a + 0.10, 0.032, w), 0.004)
        p.box("ceramic", at(mid, 0.073, z), (b - a + 0.03, 0.055, w - 0.05), 0.003)
        p.box("steel", at(mid, 0.112, z), (b - a + 0.08, 0.024, w - 0.02), 0.004)
        for x in (a - 0.015, b + 0.015):
            for e in (-1, 1):
                nut(p, at(s * x, 0.124, z + e * (w / 2 - 0.06)), 0.014)
        xs = [b - (b - a) * k / 8 for k in range(9)]
        out = [(s * a, 0.122), (s * b, 0.122)] + [(s * x, under(x)) for x in xs]
        c = (a + b) / 2 + 0.10
        tall = under(c) - 0.122
        hole = [[(s * c + u, 0.122 + tall * 0.48 + v) for u, v in rounded(min(0.22, tall * 0.5), min(0.34, tall * 0.5), 0.09 if tall > 0.4 else 0.05, 4)]]
        for e in (-1, 1):
            pierced(p, "frame", at(0, 0, z + e * (w / 2 - 0.09)), out if s > 0 else out[::-1], hole, 0.026, 0.004)
        for x in (a + 0.02, (a + b) / 2 - 0.08, b - 0.02):
            p.box("frame", at(s * x, (0.122 + under(x)) / 2, z), (0.022, under(x) - 0.122, w - 0.20), 0.003)
        t0, t1 = (math.degrees(math.acos(x / r)) for x in (a - 0.05, b + 0.05))
        band(p, "frame", r - 0.001, *((-t0, -t1) if s > 0 else (180 + t1, 180 + t0)), z - w / 2 + 0.04, z + w / 2 - 0.04, 0.022, 9)


def plug(name, aft):
    """The end of the bottle, where the field is wound tight: three hoops, each smaller and thicker than the last. Fore, what leaks through is
    caught on plates and is power. Aft, there is a way out. Its mouth is at 0 and it goes on along +z."""
    p = Raw(name)
    for k, (r0, r1, z, w) in enumerate(((1.36, 2.72, 0.42, 0.74), (1.20, 2.44, 1.24, 0.66), (1.04, 2.14, 1.98, 0.58))):
        h, c = w / 2, r1 - 0.045
        facing(p, lambda: p.lathe("case", round_z(0, AXIS, z), [(r0, -h + 0.036), (r0, h - 0.036)], 88), lambda q: Vector((0, AXIS, q.z)))
        p.lathe("case", round_z(0, AXIS, z), [(c, -h + 0.02), (c, h - 0.02)], 110)
        for s in (-1, 1):
            facing(p, lambda: p.lathe("case", round_z(0, AXIS, z + s * (h - 0.035)), [(r0, 0), (c, 0)], 110), lambda q: q + Vector((0, 0, s)))
            for a0, a1, n in ((r0, r0 + 0.105, 34 - 4 * k), (c - 0.105, c + 0.040, 56 - 6 * k)):
                p.lathe("steel", round_z(0, AXIS, z + s * h), [(a0, -0.036 * s), (a0, 0.016 * s), (a0 + 0.004, 0.020 * s), (a1 - 0.004, 0.020 * s), (a1, 0.016 * s), (a1, -0.036 * s), (a0, -0.036 * s)][::s], 110)
                for j in range(n):
                    a = (j + 0.5) * math.tau / n
                    q = (a0 + a1) / 2
                    nut(p, at(q * math.cos(a), AXIS + q * math.sin(a), z + s * (h + 0.020), 0, FACE * s), 0.0145)
            for j in range(16):  # ribs, and over every other one a clamp
                m = at(0, AXIS, z + s * (h - 0.036), 0, 0, 22.5 * j)
                p.box("case", m @ at((r0 + c) / 2, 0, s * 0.022), (c - r0 - 0.23, 0.014, 0.044), 0.003)
        p.lathe("case", round_z(0, AXIS, z), [(c, -0.009), (c + 0.034, -0.009), (c + 0.034, 0.009), (c, 0.009)], 110)
        half = 4.6 + k * 0.5
        for j in range(8):
            a = 11.25 + 45 * j
            for s in (-1, 1):
                pierced(p, "frame", at(0, 0, z + s * (h + 0.032)), cheek(a - half, a + half, r0 + 0.01, c + 0.050), [], 0.024, 0.004)
                for r in (r0 + 0.17, c - 0.17):
                    for u in (-0.075, 0.075):
                        nut(p, at(0, AXIS, z, 0, 0, a) @ at(r, u, s * (h + 0.044), 0, FACE * s), 0.018)
            band(p, "frame", c + 0.042, a - half, a + half, z - h - 0.044, z + h + 0.044, 0.034, 5)
            if not 215 < a < 325:
                for u in (-0.10, 0.10):
                    for v in (-1, 0, 1):
                        nut(p, at(0, AXIS, z, 0, 0, a - 90) @ at(u, c + 0.076, v * (h - 0.09)), 0.013)
        stool(p, z, w, c)
    p.lathe("dull", round_z(0, AXIS), [(TUBE, -0.6), (TUBE, 2.3), (0.90, 2.5), (0.90, 2.62)], 64)
    # The gap between, where the cold and the string go in, and out again.
    for x in (-0.95, -0.80):
        p.pipe("lagging" if x < -0.9 else "steel", [(x, AXIS + 2.40, 0.42), (x, AXIS + 2.95, 0.42), (x, AXIS + 2.95, 1.98), (x, AXIS + 1.86, 1.98)], 0.045, 0.14, 14)
        for z, y in ((0.42, 2.52), (1.98, 1.95)):
            p.lathe("steel", at(x, AXIS + y, z), [(0.045, -0.03), (0.082, -0.028), (0.082, 0.028), (0.045, 0.03)], 20)
    if not aft:  # What leaks out is caught on plates, one behind another, each fed off to a bar of its own.
        for k in range(7):
            r = 1.95 - 0.09 * k
            p.lathe("copper", round_z(0, AXIS, 2.72 + k * 0.155), [(0, -0.02), (r - 0.04, -0.02), (r, 0.0), (r - 0.04, 0.02), (0, 0.02)], 72)
            for a in (35, 145, 215, 325):
                b = math.radians(a + (k - 3) * 3.0 * (1 if a < 180 else -1))
                p.lathe("ceramic", round_z((r - 0.12) * math.cos(b), AXIS + (r - 0.12) * math.sin(b), 2.795 + k * 0.155), [(0.05, -0.055), (0.075, -0.03), (0.05, 0.0), (0.075, 0.03), (0.05, 0.055)], 16)
        for j in range(4):
            a = math.radians(45 + 90 * j)
            p.tube("steel", (1.62 * math.cos(a), AXIS + 1.62 * math.sin(a), 2.2), (1.245 * math.cos(a), AXIS + 1.245 * math.sin(a), 3.65), 0.06, 14)
            p.lathe("steel", round_z(1.245 * math.cos(a), AXIS + 1.245 * math.sin(a), 3.67), [(0.095, 0.0), (0.095, 0.020), (0.055, 0.022), (0.050, 0.060), (0, 0.062)], 20)  # through the last of them, and held there
        for x in (-0.55, 0.0, 0.55):
            bar(p, "copper", at(x, AXIS + 2.75, 3.25), (0.22, 1.9, 0.07), 0.015)
            bar(p, "copper", at(x, AXIS + 1.80, 3.04), (0.16, 0.10, 0.62), 0.015)
            for y in (1.98, 2.10):
                for u in (-0.06, 0.06):
                    nut(p, at(x + u, AXIS + y, 3.285, 0, FACE), 0.015)
        return p.done()
    # A throat that opens again, ribbed, out through the end of the ship.
    p.lathe("cast_dark", round_z(0, AXIS), [(0.90, 2.60), (0.98, 2.62), (1.10, 2.90), (1.34, 3.3), (1.66, 3.7), (2.02, 4.1), (2.02, 4.3), (1.94, 4.3), (1.60, 3.76), (1.27, 3.35), (1.03, 2.95), (0.90, 2.70)], 80)
    # Bellows, between the throat and the ship's own end: the one shifts as it warms and the other does not, and the dark is outside.
    p.lathe("steel", round_z(0, AXIS), [(1.96, 4.22), (2.10, 4.24)] + [(2.12 if j % 2 else 2.24, 4.30 + 0.043 * j) for j in range(15)] + [(2.10, 4.96), (1.90, 4.99)], 88)
    for z in (4.25, 4.94):
        p.lathe("steel", round_z(0, AXIS, z), [(2.06, -0.05), (2.30, -0.05), (2.32, -0.03), (2.32, 0.03), (2.30, 0.05), (2.06, 0.05)], 88)
        for k in range(40):
            a = (k + 0.5) * math.tau / 40
            nut(p, at(2.27 * math.cos(a), AXIS + 2.27 * math.sin(a), z - 0.05, 0, -FACE), 0.016)
    for k in range(5):
        fire.round_bar(p, "steel", round_z(0, AXIS, 2.92 + 0.27 * k), 1.12 + 0.22 * k + 0.015 * k * k, 0.045, 72)
    for j in range(8):
        a = math.radians(22.5 + 45 * j)
        i, o = Vector((1.73 * math.cos(a), AXIS + 1.73 * math.sin(a), 2.25)), Vector((1.98 * math.cos(a), AXIS + 1.98 * math.sin(a), 4.0))
        p.tube("frame", i, o, 0.050, 14)
        p.lathe("steel", aim(i.lerp(o, 0.45), o), [(0, -0.15), (0.075, -0.15), (0.075, 0.15), (0, 0.15)], 6)
    # Where the watch could look at what was going out: four small windows round the throat, between two of its hoops.
    for a, kind in ((-14, "clear"), (24, "clear"), (158, "clear"), (200, "brown")):
        window(p, at(0, AXIS, 3.605, 0, 0, a) @ at(1.575, 0, 0, 90) @ at(yaw=38.7), kind, 0.64)
    # The valve in its neck, and the shaft from the wheel that works it.
    q = at(0.94, AXIS, 2.60, 90)
    loft(p, "skin_pale", q, [(0.52, 0.62, 0.10, 0.0), (0.52, 0.62, 0.10, 0.26)], n=5)
    loft(p, "steel", q, [(0.62, 0.72, 0.12, 0.26), (0.62, 0.72, 0.12, 0.282), (0.62, 0.72, 0.12, 0.306)], n=5)
    for u in (-1, 1):
        for v in (-1, 0, 1):
            nut(p, q @ at(u * 0.27, v * 0.24, 0.306, 0, FACE), 0.014)
            nut(p, q @ at(v * 0.17, u * 0.32, 0.306, 0, FACE), 0.014)
    p.lathe("steel", q @ at(0, 0, 0.306, 0, FACE), [(0.10, 0), (0.10, 0.05), (0.066, 0.06), (0.066, 0.15), (0, 0.15)], 20)
    p.pipe("steel", [(1.38, AXIS, 2.60), (2.95, AXIS, 2.60), (2.95, 1.12, 2.60), (3.20, 1.12, 2.60)], 0.034, 0.16, 16)
    for y, way in ((1.95, at(2.95, 1.95, 2.60)), (0, at(2.2, AXIS, 2.60, 0, 0, 90))):
        p.lathe("cast_dark", way, [(0.034, -0.10), (0.085, -0.08), (0.085, 0.08), (0.034, 0.10)], 20)
    return p.done()


def turret(p, burnt):
    """Where its leads come out, towards whoever walks by: a box at the height of a hand, its lid bolted on, two white posts through it, a stud on each."""
    a = math.radians(TERM)
    x, y = OUTER * math.cos(a), AXIS + OUTER * math.sin(a)
    loft(p, "skin_pale", at(x - 0.18, y, 0, 90), [(0.80, 0.56, 0.05, 0.0), (0.80, 0.56, 0.05, 0.385)], n=5)
    loft(p, "steel", at(x - 0.18, y, 0, 90), [(0.86, 0.62, 0.06, 0.385), (0.86, 0.62, 0.06, 0.410), (0.86, 0.62, 0.06, 0.438), (0.852, 0.612, 0.06, 0.442)], n=5)
    for i in range(7):
        for t in (-1, 1):
            nut(p, at(x + 0.262, y + t * 0.285, (i - 3) * 0.122, 0, 0, -90), 0.0105)
    for i in (-1, 0, 1):
        for t in (-1, 1):
            nut(p, at(x + 0.262, y + i * 0.14, t * 0.405, 0, 0, -90), 0.0105)
    for s in (-1, 1):
        prof = [(0, 0), (0.115, 0), (0.115, 0.012), (0.080, 0.018)]
        for j in range(3):
            prof += [(0.078, 0.024 + j * 0.038), (0.106, 0.032 + j * 0.038), (0.108, 0.038 + j * 0.038), (0.080, 0.050 + j * 0.038)]
        p.lathe("ceramic", at(x + 0.262, y + 0.10, s * 0.27, 0, 0, -90), [*prof, (0.066, 0.150), (0, 0.150)], 24)
        p.lathe("copper", at(x + 0.42, y + 0.10, s * 0.27, 0, 0, -90), [(0, -0.01), (0.052, -0.01), (0.052, 0.10), (0.045, 0.11), (0, 0.11)], 22)
        if burnt and s > 0:  # its lower half is sound, and lies where it fell away; what is left of the one that went: run copper, and the soot up the box
            p.pipe("copper", [(x + 0.47, y + 0.10, 0.27), (x + 0.50, y + 0.02, 0.36), (x + 0.49, y - 0.09, 0.37)], 0.030, 0.05, 10)
            r = random.Random(3)
            p.lathe("burnt", at(x + 0.49, y - 0.12, 0.37), [(0, -0.055), (0.024, -0.036), (0.042, 0.006), (0.030, 0.05), (0, 0.06)], 12)
            for _ in range(9):  # beads of it, where they fell and stuck
                c = (x + r.uniform(0.29, 0.62), 0.003, 0.37 + r.uniform(-0.3, 0.3))
                p.lathe("copper", at(*c), [(0, 0.010), (0.013, 0.006), (0.017, 0)], 9)
            lead(p, [(x + 0.33, 0.80, 0.71), (x + 0.33, 0.55, 0.74), (x + 0.33, 0.20, 0.80), (x + 0.33, -0.05, 0.82)])
            p.lathe("copper", at(x + 0.33, 0.80, 0.71), [(0, -0.04), (0.062, -0.04), (0.062, 0.05), (0, 0.05)], 20)
            gland(p, at(x + 0.33, 0.0, 0.82), 0.066)
            mark(p, at(x + 0.262, y + 0.06, 0.24, 90), "arc", 0.62)
            mark(p, up(x + 0.42, 0.0, 0.40, 30), "arc", 0.62)
            continue
        lead(p, [(x + 0.47, y + 0.10, s * 0.27), (x + 0.54, y + 0.02, s * 0.40), (x + 0.44, 0.55, s * 0.62), (x + 0.34, 0.12, s * 0.80), (x + 0.33, -0.05, s * 0.82)])
        gland(p, at(x + 0.33, 0.0, s * 0.82), 0.066)
    for s in (-1, 1):  # what the link turns in: two lugs off the top of the box, over the studs
        p.slab("steel", at(x + 0.33, y + 0.36, s * 0.335), soften([(-0.24, -0.12), (-0.02, -0.12), (0.19, -0.01), (0.19, 0.08), (0.10, 0.09), (-0.24, 0.0)], 0.02, 2), 0.03, 0.005)
    mark(p, at(x + 0.262, y - 0.13, 0.0, 90), "burns" if burnt else "heat", 0.115 if burnt else 0.034)


def own(k):
    """What is one hoop's and no other's: its number on both faces, its name by the box, and what nine people came to think of it."""
    f = bpy_piece[f"Fit{k}"]
    z = -END + (k + 0.5) * LONG
    for s in (-1, 1):
        m = at(0, AXIS, z, 0, 0, 45) @ at(2.02, 0, s * (HALF - 0.034), 0, 0, -45)
        mark(f, m if s > 0 else m @ at(yaw=180), f"walk{k}", 0.30)
    m = at(0, AXIS, z, 0, 0, 3) @ at(2.02, 0, -(HALF - 0.034), 0, 0, -3) @ at(yaw=180)
    mark(f, m, f"tag{1 + (k * 5) % 12}", 0.060)
    a = math.radians(TERM)
    x, y = OUTER * math.cos(a), AXIS + OUTER * math.sin(a)
    if k != 4:
        mark(f, at(x + 0.262, y - 0.04, z, 90), f"tag{1 + k}" if k == 12 else ("burns" if k in (3, 9) else "heat"), 0.10 if k in (3, 9) else 0.036)
    # No two were mended with the same thing.
    if k in (2, 9):  # a hose that chafed, and what was laced over it: cloth on the one, a split pipe on the other
        s = -1 if k == 2 else 1
        line = [Vector((0, 0, z)) + c for c in curve([(x + 0.54, y + 0.02, s * 0.40), (x + 0.44, 0.55, s * 0.62), (x + 0.34, 0.12, s * 0.80)], 0.03)][2:-3]
        sleeve(f, line, 0.069, "lagging" if k == 2 else "tag_yellow")
    if k == 7:  # and one that wept from a seam nobody could find: a blanket roped over its shoulder till there was time
        quilt(f, Bent(CASE + 0.046, 45, z), 0, 0, 0.92, 1.50, 77, z=0.0, fine=1.25, sag=0.02, fat=0.050, tie=0.31, mat="quilt_grey")
        for e in (-0.27, 0.27):
            band(f, "strap", CASE + 0.092, 27, 63, z + e - 0.022, z + e + 0.022, 0.004, 9)


def sleeve(p, line, r, mat):
    """Something wrapped round a hose, and tied."""
    rings = []
    for i, c in enumerate(line):
        w = aim(c, c + (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]))
        rings.append([w @ Vector(((r + 0.002 * math.sin(i * 1.7)) * math.cos(t), 0, (r + 0.002 * math.sin(i * 1.7)) * math.sin(t))) for t in (-k * math.tau / 18 for k in range(18))])
    skin(p, mat, rings)
    for i in range(1, len(line) - 1, 5):
        p.lathe("strap", aim(line[i], line[i + 1]), [(r, -0.012), (r + 0.006, -0.010), (r + 0.006, 0.010), (r, 0.012)], 16)


bpy_piece = {}


class Bent:
    """A flat place bent round the bottle's own line, for what is drawn flat to be drawn on: x runs forward, y round it, z out."""

    def __init__(self, r, a, z):
        self.r, self.a, self.z = r, math.radians(a), z

    def __matmul__(self, q):
        if isinstance(q, Vector):
            b, r = self.a + q.y / self.r, self.r + q.z
            return Vector((r * math.cos(b), AXIS + r * math.sin(b), self.z - q.x))
        t = q.to_translation()
        b = self.a + t.y / self.r
        c = self @ t
        turn = at(0, 0, 0, 0, 0, math.degrees(b)) @ at(yaw=90)
        rest = q.copy()
        rest.translation = (0, 0, 0)
        out = turn @ rest
        out.translation = c
        return out

    def into(self, co):
        way = Vector((co.x, co.y - AXIS, 0)).normalized()
        return co - way * 0.022


# Where there is something to see the fire by, and what became of it: some have clear glass, some went brown with what came through them, over some a
# lid was swung and screwed down, and some never had glass at all. For each kind of vessel, how far along and how far round.
WINDOWS = {
    "VesselA": {(-1.35, 18): "clear", (-1.35, -17): "shut", (1.35, 18): "brown", (1.35, -17): "blank", (-1.35, 162): "clear", (-1.35, 197): "blank", (1.35, 162): "shut", (1.35, 197): "clear"},
    "VesselB": {(-1.35, 18): "shut", (-1.35, -17): "clear", (1.35, 18): "clear", (1.35, -17): "clear", (-1.35, 162): "brown", (1.35, 162): "clear", (1.35, 197): "shut"},
    "VesselC": {(-1.35, 18): "brown", (-1.35, -17): "blank", (1.35, 18): "clear", (1.35, -17): "shut", (-1.35, 162): "clear", (-1.35, 197): "clear", (1.35, 162): "blank"},
    "VesselOpen": {(-1.35, 18): "clear", (-1.35, -17): "brown", (-1.35, 162): "clear", (-1.35, 197): "shut"},
}


def disc(p, mat, m, r, n=28):
    """A round of glass, and on it how far each part is from its middle, for the one who draws the fire behind it. See kit/porthole.gdshader."""
    ring_ = [(math.cos(k * math.tau / n), math.sin(k * math.tau / n)) for k in range(n)]
    f = p.bm.faces.new([p.bm.verts.new(m @ Vector((x * r, y * r, 0))) for x, y in ring_])
    f.material_index, f.smooth = p._slot(mat), False
    p.inward.append((f, m @ Vector((0, 0, 1))))
    for l, c in zip(f.loops, ring_):
        l[p.marked].uv = c


def window(p, m, kind, size=1.0):
    """A hole a fist wide in the vessel, on a neck, with glass as thick as a wrist between two rings: looking out along +z. The rays that come through it
    brown it in time, and then there is a lid."""
    q, u = m @ at(0, 0, 0, 0, FACE), size
    p.lathe("steel", q, [(0.128 * u, -0.030), (0.128 * u, 0.004), (0.110 * u, 0.018 * u), (0.106 * u, 0.066 * u), (0.176 * u, 0.066 * u), (0.180 * u, 0.070 * u), (0.180 * u, 0.090 * u), (0.176 * u, 0.094 * u), (0.10 * u, 0.094 * u)], 40)
    p.lathe("copper", q, [(0.168 * u, 0.094 * u), (0.168 * u, 0.100 * u)], 40)
    top = 0.126 * u
    for k in range(10):
        a = (k + 0.5) * math.tau / 10
        for z, way in ((top, FACE), (0.066 * u, -FACE)):
            nut(p, m @ at(0.142 * u * math.cos(a), 0.142 * u * math.sin(a), z, 0, way), 0.0105 * u)
    if kind == "blank":
        p.lathe("steel", q, [(0.176 * u, 0.100 * u), (0.180 * u, 0.104 * u), (0.180 * u, 0.122 * u), (0.176 * u, top), (0, top)], 40)
        return
    p.lathe("steel", q, [(0.176 * u, 0.100 * u), (0.180 * u, 0.104 * u), (0.180 * u, 0.122 * u), (0.176 * u, top), (0.092 * u, top), (0.082 * u, 0.116 * u), (0.080 * u, 0.074 * u)], 40)
    disc(p, "haze_brown" if kind == "brown" else "haze", m @ at(0, 0, 0.082 * u), 0.082 * u)
    if kind == "shut":  # on a pin at one side, and drawn down by one nut with ears at the other
        p.lathe("skin_pale", q, [(0.118 * u, top + 0.004), (0.122 * u, top + 0.008), (0.122 * u, top + 0.020), (0.116 * u, top + 0.026), (0.040 * u, top + 0.030), (0, top + 0.030)], 36)
        p.box("skin_pale", m @ at(-0.138 * u, 0, top + 0.015), (0.075 * u, 0.050 * u, 0.018), 0.003)
        p.lathe("steel", m @ at(-0.168 * u, 0, top + 0.016), [(0, -0.036), (0.011, -0.036), (0.011, 0.036), (0, 0.036)], 12)
        p.box("skin_pale", m @ at(0.128 * u, 0, top + 0.015), (0.060 * u, 0.040 * u, 0.014), 0.003)
        p.lathe("steel", m @ at(0.142 * u, 0, top + 0.022, 0, FACE), [(0.013, 0), (0.013, 0.012), (0.008, 0.026), (0, 0.027)], 12)
        p.box("steel", m @ at(0.142 * u, 0, top + 0.034, 0, 0, 25), (0.052, 0.009, 0.016), 0.003)


def jacket(p, a0, a1, z0, z1, seed, r=TUBE + 0.006, **more):
    """Heated cloth strapped round the vessel, with its wires hanging out of one end."""
    mid, q = math.radians((a1 - a0) / 2) * r * 2, random.Random(seed)
    quilt(p, Bent(r, (a0 + a1) / 2, (z0 + z1) / 2), 0, 0, z1 - z0, mid, seed, z=0.0, fine=1.25, sag=0.012, fat=0.050, **{"tie": 0.33, "mat": "quilt_grey" if seed % 3 == 0 else "quilt", **more})
    if more.get("fallen"):
        return
    for z in (z0 + 0.16, z1 - 0.16):
        band(p, "strap", r + 0.040, a0 + 1, a1 - 1, z - 0.020, z + 0.020, 0.004, max(6, int((a1 - a0) / 7)))
        m = about(r + 0.046, a0 + (a1 - a0) * q.uniform(0.15, 0.3) if a0 > 90 or a0 < 0 else a0 + 8, z, 90)
        p.box("steel", m, (0.055, 0.008, 0.050), 0.002)


def vessel(name, seed, opening=False):
    """Five metres of what the fire is held in: steel no thicker than a thumb. It touches nothing hot: the magnets keep it off. A bolted joint in the
    middle of each gap, windows to see by, and the rest of it wrapped."""
    if opening:
        p = fire.vessel(name, True, False)
        p.mats[p.mats.index("steel")] = "dull"
    else:
        p = Raw(name)
        r = TUBE - 0.045
        p.lathe("dull", round_z(0, AXIS), [(r, -2.5), (r, 2.5)], 72)
    r = TUBE - 0.045
    for z in (-2.37, 2.37):
        for s in (-1, 1):
            p.lathe("steel", round_z(0, AXIS, z), [(r, s * 0.005), (TUBE + 0.17, s * 0.005), (TUBE + 0.174, s * 0.009), (TUBE + 0.174, s * 0.042), (TUBE + 0.168, s * 0.047), (r + 0.010, s * 0.047), (r, s * 0.062)][::s], 72)
        p.lathe("copper", round_z(0, AXIS, z), [(TUBE + 0.155, -0.005), (TUBE + 0.155, 0.005)], 72)
        for k in range(36):
            a = (k + 0.5) * math.tau / 36
            for s in (-1, 1):
                nut(p, at((TUBE + 0.110) * math.cos(a), AXIS + (TUBE + 0.110) * math.sin(a), z + s * 0.047, 0, FACE * s), 0.0135)
    for (z, a), kind in WINDOWS[name].items():
        window(p, at(0, AXIS, z, 0, 0, a) @ at(TUBE - 0.045, 0, 0, 90), kind)
    # Cloth over and under, and nothing where there is glass, or where the hoop hides it.
    for j, (z0, z1) in enumerate(((-2.28, -0.62), (0.62, 2.28))):
        for i, (a0, a1) in enumerate(((33, 90), (91.5, 147), (213, 269), (270.5, 327))):
            n = seed * 10 + j * 4 + i
            if opening and j == 1 and i in (0, 3) or n % 11 == 7:
                continue
            jacket(p, a0, a1, z0, z1, n)
    q = random.Random(seed)
    for z in (-1.35, 1.35):  # each jacket's wires, to a box under it
        if opening and z > 0:
            continue
        c = about(r, 270, z)
        p.box("skin_pale", about(r + 0.10, 262, z), (0.16, 0.075, 0.22), 0.006)
        p.pipe("cable_pale", [about(r + 0.13, 262, z + 0.1) @ Vector((0, 0, 0)), about(r + 0.22, 255, z + 0.3) @ Vector((0, 0, 0)), about(r + 0.05, 240, z + (end := q.uniform(0.3, 0.6))) @ Vector((0, 0, 0))], 0.007, 0.10, 7)
        p.box("ceramic", about(r + 0.030, 240, z + end), (0.060, 0.030, 0.040), 0.004)  # where it goes in
    for s in (-1, 1):  # Its hangers from the hoop's own case: struts with a turnbuckle each, thin, for every one of them is a road for warmth
        for a in (45, 135, 225, 315):
            b = math.radians(a)
            i, o = Vector((TUBE * 0.98 * math.cos(b), AXIS + TUBE * 0.98 * math.sin(b), s * 0.86)), Vector((1.58 * math.cos(b), AXIS + 1.58 * math.sin(b), s * 0.50))
            p.tube("steel", i, o, 0.018, 10)
            m = i.lerp(o, 0.5)
            p.lathe("steel", aim(m, o), [(0, -0.09), (0.030, -0.09), (0.030, 0.09), (0, 0.09)], 6)
            p.lathe("steel", aim(i, i + (o - i) * 0.1), [(0.05, -0.03), (0.05, 0.02), (0.03, 0.05), (0.018, 0.06)], 12)
    p.done()
    return p


def lid():
    """What shuts the hole in the vessel: a bent plate that sits over the bolts' ring, with a plug on its inside that fills the hole flush, so
    that what burns in there meets no step. It hangs by its fore edge and turns about y there. Shut at 0."""
    p = Raw("Cover")
    mid, r = 1.32, TUBE + 0.172
    band(p, "steel", TUBE + 0.124, -38, 38, mid - 0.655, mid + 0.655, 0.048, 26)
    band(p, "steel", TUBE - 0.010, -33.5, 33.5, mid - 0.605, mid + 0.605, 0.140, 24)
    # The seal, a wire of soft copper lying in the land; it is used once, and this one never was.
    for s in (-1, 1):
        band(p, "copper", TUBE + 0.117, -35.8, 35.8, mid + s * 0.630 - 0.005, mid + s * 0.630 + 0.005, 0.012, 24)
        band(p, "copper", TUBE + 0.117, s * 35.8 - 0.25, s * 35.8 + 0.25, mid - 0.630, mid + 0.630, 0.012, 2)
    # Its inside, tiled, each tile on four screws; they have faced it for years and gone the colours that metal goes.
    for i in range(4):
        for j in range(3):
            a, z = -24.6 + 16.4 * i, mid + (j - 1) * 0.395
            if (i, j) != (3, 0):  # this one they had off, and the pins it sat on are what is left
                band(p, "burnt" if (i + j) % 3 else "cast_dark", TUBE - 0.030, a - 7.95, a + 7.95, z - 0.191, z + 0.191, 0.016, 7)
            for u in (-5.9, 5.9):
                for v in (-0.145, 0.145):
                    nut(p, about(TUBE - (0.030 if (i, j) != (3, 0) else 0.010), a + u, z + v) @ at(0, 0, 0, 0, 180), 0.009)
    # Its back: two strongbacks round it and three along it, and in the middle what a chain takes hold of.
    for s in (-1, 1):
        for x0, wide, thick in ((r - 0.004, 0.018, 0.075), (r + 0.068, 0.090, 0.014)):
            band(p, "frame", x0, -35, 35, mid + s * 0.36 - wide / 2, mid + s * 0.36 + wide / 2, thick, 20)
    for a in (-27, 0, 27):
        p.box("frame", about(r + 0.028, a, mid), (0.016, 0.064, 0.70), 0.002)
    for k in range(9):  # what draws it down on to the seal
        a = -34 + 8.5 * k
        for s in (-1, 1):
            nut(p, about(r, a, mid + s * 0.590), 0.0155)
    for a in (-16, 16):
        m = about(r + 0.002, a, mid)
        p.pipe("tag_red", [m @ Vector(v) for v in ((0, 0.0, -0.16), (0, 0.085, -0.16), (0, 0.085, 0.16), (0, 0.0, 0.16))], 0.013, 0.03, 12)
        for v in (-0.16, 0.16):
            p.lathe("steel", m @ at(0, 0, v), [(0.030, 0.0), (0.030, 0.008), (0.014, 0.010)], 14)
    mark(p, about(r, 8, mid) @ at(0, 0.0, 0.27, 90, -90), "tag7", 0.05)
    mark(p, about(r, -9, mid) @ at(0, 0.0, -0.24, 90, -90), "vac", 0.05)
    for y in (-0.42, 0.42):  # hinge: a pin through two knuckles, and an arm bent back on to the plate
        p.lathe("steel", at(TUBE + 0.17, AXIS + y, 0.56), [(0, -0.095), (0.040, -0.095), (0.044, -0.090), (0.044, 0.090), (0.040, 0.095), (0, 0.095)], 20)
        for q in (-0.055, 0.055):
            p.lathe("shadow", at(TUBE + 0.17, AXIS + y + q, 0.56), [(0.0445, -0.003), (0.0445, 0.003)], 20)
        bar(p, "steel", at(TUBE + 0.182, AXIS + y, 0.70), (0.045, 0.10, 0.30), 0.010)
        for z in (0.74, 0.81):
            nut(p, at(TUBE + 0.2045, AXIS + y, z, 0, 0, -90), 0.012)
    ob = p.done()
    ob.data.transform(Matrix.Translation(shapes.TO_BLENDER @ Vector((-TUBE - 0.17, -AXIS, -0.56))))


def feed(name, cut=False):
    """What takes the cold from the wall to one hoop, out by one pipe and home by the other. Where one was sawn it can be seen what it is: a pipe in cloth
    in foil in cloth in foil, in a pipe."""
    p = Raw(name)
    b = math.radians(180 + 24)
    q = (OUTER * math.cos(b) - 0.20, AXIS + OUTER * math.sin(b))
    for z, y, rad in ((-0.16, 1.62, 0.080), (0.16, 2.02, 0.080)):
        m = "steel" if z < 0 else "lagging"
        line = [(-4.98, y, z), (-4.98 + 0.34, y, z), (-3.62, y, z), (q[0] - 0.28, q[1], z), (q[0], q[1], z)]
        if cut and z < 0:
            p.pipe(m, [line[0], (-4.36, y, z)], rad, 0.2, 22)
            p.pipe(m, [(-3.62, y, z), (-3.40, y + 0.02, z), *line[3:]], rad, 0.2, 22)
            for x, s in ((-4.36, 1), (-3.62, -1)):  # sawn, and square: somebody did this on purpose
                w = at(x, y, z, 0, 0, -90 * s)
                p.lathe("edge", w, [(rad, -0.03), (rad, 0.0), (rad - 0.005, 0.0), (rad - 0.005, -0.03)], 24)
                for j, (r0, mm) in enumerate(((rad - 0.009, "foil"), (rad - 0.017, "lagging"), (rad - 0.024, "foil"), (rad - 0.031, "lagging"))):
                    p.lathe(mm, w, [(r0, -0.05), (r0 + 0.002 * (j % 2), 0.004 + 0.009 * ((j * 7) % 3)), (r0 - 0.005, 0.002 + 0.009 * ((j * 7) % 3)), (r0 - 0.006, -0.05)], 20)
                p.lathe("edge", w, [(0.034, -0.05), (0.034, 0.012), (0.029, 0.012), (0.029, -0.08)], 20)
                p.lathe("shadow", w, [(rad - 0.004, -0.045), (0, -0.045)], 16)
        else:
            p.pipe(m, line, rad, 0.24, 22)
        for x in (-4.72, -3.30):
            if cut and z < 0 and x < -3.5:
                x = -4.80
            yy = y if x < -3.62 else y + (q[1] - y) * ((x + 3.62) / (q[0] - 0.28 + 3.62))
            way = Vector((1, 0, 0)) if x < -3.62 else (Vector((q[0] - 0.28, q[1], 0)) - Vector((-3.62, y, 0))).normalized()
            w = aim(Vector((x, yy, z)), Vector((x, yy, z)) + way * 0.01)
            if m == "steel":
                for s in (-1, 1):
                    p.lathe("steel", w, [(rad, s * 0.004), (rad + 0.042, s * 0.004), (rad + 0.042, s * 0.018), (rad, s * 0.022)][::s], 22)
                    for j in range(8):
                        nut(p, w @ at(0, 0, 0, j * 45 + 20) @ at(rad + 0.024, s * 0.018, 0, 0, 0 if s > 0 else 180), 0.0065)
            else:
                p.lathe("strap", w, [(rad, -0.026), (rad + 0.003, -0.025), (rad + 0.003, 0.025), (rad, 0.026)], 22)
        x = q[0] + 0.02
        p.lathe("steel", at(x, q[1], z, 0, 0, -90), [(rad, -0.05), (rad + 0.045, -0.045), (rad + 0.045, 0.02), (rad, 0.025)], 22)
    x = -4.36 if not cut else -4.60  # the one thing on it for a hand: it shuts, and has a long neck, so that a hand does not freeze to it
    p.lathe("steel", at(x, 1.62, -0.16, 0, -FACE), [(0.075, 0.06), (0.075, 0.105), (0.030, 0.11), (0.026, 0.16), (0.016, 0.165), (0.016, 0.20)], 18)
    p.lathe("tag_red", at(x, 1.62, -0.352, 0, FACE), [(0.092 + 0.013 * math.cos(t), 0.013 * math.sin(t)) for t in (-k * math.tau / 10 for k in range(11))], 26)
    for a in range(3):
        p.box("tag_red", at(x, 1.62, -0.352, 0, 0, a * 120 + 30) @ at(0.046, 0, 0), (0.092, 0.020, 0.008), 0.002)
    p.lathe("steel", at(x, 1.62, -0.352, 0, -FACE), [(0.020, -0.012), (0.020, 0.012), (0, 0.014)], 12)
    # Held up half way, off the floor, by a leg no thicker than it need be.
    x = -3.80 if not cut else -4.78
    p.tube("frame", (x, 0.0, 0.0), (x, 1.86, 0.0), 0.026, 12)
    p.box("frame", at(x, 0.008, 0), (0.17, 0.016, 0.17), 0.003)
    for s in (-1, 1):
        for t in (-1, 1):
            nut(p, at(x + s * 0.06, 0.016, t * 0.06), 0.009)
    p.box("steel", at(x, 1.62 - 0.080 - 0.02, -0.09), (0.06, 0.028, 0.26), 0.004)
    p.box("ceramic", at(x, 1.62 - 0.080, -0.16), (0.055, 0.024, 0.10), 0.003)
    p.box("steel", at(x, 1.90, 0.08), (0.06, 0.028, 0.26), 0.004)
    p.box("ceramic", at(x, 1.925, 0.16), (0.055, 0.024, 0.10), 0.003)
    p.done()
    return p


# --- the watch --------------------------------------------------------------------------------------

BACK, DEPTH, TALL = 8.60, 2.28, 2.90


def mug(p, x, y, z, turn=0.0, mat="skin_white"):
    m = at(x, y, z, turn)
    p.lathe(mat, m, [(0, 0), (0.036, 0), (0.040, 0.006), (0.041, 0.085), (0.039, 0.088), (0.036, 0.085), (0.035, 0.010), (0, 0.010)], 20)
    p.pipe(mat, [m @ Vector(v) for v in ((0.040, 0.070, 0), (0.066, 0.068, 0), (0.066, 0.026, 0), (0.040, 0.022, 0))], 0.0055, 0.02, 7)
    p.lathe("burnt", m, [(0.0345, 0.022), (0, 0.022)], 16)


def book(p, where, thick, high, deep, mat, label=None, tall=0.05):
    """One book: two boards, a round back, and the leaves let in between. Its middle is at `where`, it stands along y and its back looks along z."""
    for s in (-1, 1):
        p.box(mat, where @ at(s * (thick / 2 - 0.0015), 0, 0), (0.003, high, deep), 0.0008)
    n, rings = 8, []
    for y in (-high / 2, high / 2):
        arc = [(thick / 2 * math.cos(math.pi * i / n), deep / 2 - 0.004 + (0.004 + thick * 0.16) * math.sin(math.pi * i / n)) for i in range(n + 1)]
        rings.append([where @ Vector((x, y, z)) for x, z in arc])
    skin(p, mat, rings)
    p.box("paper", where @ at(0, 0, -0.004), (thick - 0.006, high - 0.009, deep - 0.012), 0.0006)
    for y in (-0.36, 0.36):  # where the back is tooled, a thread's depth proud
        p.box("binding", where @ at(0, y * high, deep / 2 + thick * 0.16 - 0.0012), (thick * 0.55, 0.0035, 0.004), 0.0006)
    if label:
        mark(p, where @ at(0, high * 0.14, deep / 2 + thick * 0.16), label, min(tall, thick * 0.80 / fit.MARKS[label][4]))


def curtain(p, x, z0, z1, top, long, seed):
    """Wadded cloth on hooks, drawn back as far as it goes and tied to the post: it was to keep the warm in and the light of the fire out. No two of its
    folds are as deep as each other, they wander on their way down, and one hook has gone."""
    r, n, m = random.Random(seed), 132, 40
    wide = [r.uniform(0.6, 1.5) for _ in range(9)]
    ends = [sum(wide[:k]) / sum(wide) for k in range(len(wide) + 1)]
    deep = [r.uniform(0.030, 0.078) for _ in range(len(wide) + 1)]
    tie, to, gone = (top - 1.05) / long, z1 - 0.18, 6  # how far down it is tied, towards what, and which hook is lost

    def spot(u, t):
        k = min(len(wide) - 1, bisect(ends, u) - 1)
        a = (u - ends[k]) / (ends[k + 1] - ends[k])
        held = math.exp(-((t - tie) / 0.15) ** 2)
        turn = (k + a) * math.tau + 1.7 * (noise.noise(Vector((u * 2.6, t * 2.2, seed))) + 0.4 * noise.noise(Vector((u * 6, t * 4.5, seed + 3)))) * min(1, t * 5)
        size = (deep[k] * (1 - a) + deep[k + 1] * a) * (0.28 + 0.72 * min(1, t / 0.14)) * (1 - 0.52 * held) * (1 + 0.25 * max(0, t - tie))
        out = size * (math.sin(turn) + 0.22 * math.sin(2 * turn + 0.8)) + 0.010 * noise.noise(Vector((u * 11, t * 7, seed + 5)))
        along = z0 + (z1 - z0) * u + 0.35 * size * math.sin(2 * turn)
        along = to + (along - to) * (1 - 0.44 * held + 0.10 * max(0, t - tie))
        slack = 0.012 * math.sin(math.pi * a) ** 2 + (0.050 * max(0, 1 - abs(k + a - gone)) if t < 0.3 else 0) * (1 - t / 0.3)
        return Vector((x + out, top - t * long - slack + 0.010 * noise.noise(Vector((u * 5, 0, seed + 9))) * t, along))
    hem = 0.97  # turned up and sewn, with a cord in it for the weight
    ts = sorted({*(j / m for j in range(m + 1)), 0.018, hem - 0.004, hem, hem + 0.004})
    rows = [[spot(i / n, t) for i in range(n + 1)] for t in ts]

    def out(j, i):  # which way the cloth looks there
        r0, r1 = rows[max(j - 1, 0)][i], rows[min(j + 1, len(ts) - 1)][i]
        c0, c1 = rows[j][max(i - 1, 0)], rows[j][min(i + 1, n)]
        return (c1 - c0).cross(r1 - r0).normalized()
    fat = [0.0065 if t > hem + 0.002 else 0.0018 if t > hem - 0.002 else 0.0042 for t in ts]
    cloth, tape = p._slot("curtain"), p._slot("binding")
    flat = [0.0]  # how far along the cloth itself each of its threads is, for its page: laid out by its own measure it is one piece, with no seams in it
    for a, b in zip(rows[len(ts) // 3], rows[len(ts) // 3][1:]):
        flat.append(flat[-1] + (b - a).length)
    for side in (-1, 1):
        vs = [[p.bm.verts.new(v + out(j, i) * side * fat[j]) for i, v in enumerate(row)] for j, row in enumerate(rows)]
        for j in range(len(ts) - 1):
            for i in range(n):
                f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
                f.material_index, f.smooth = tape if ts[j + 1] <= 0.0181 else cloth, True
                p.lay(f, [(side * flat[a], -ts[b] * long) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
                p.inward.append((f, f.calc_center_median() + out(j, i) * side))
        edge = [vs[-1][i] for i in range(n + 1)]
        if side < 0:
            last = edge
        else:  # the foot of the hem is closed
            for i in range(n):
                f = p.bm.faces.new((last[i], last[i + 1], edge[i + 1], edge[i]))
                f.material_index, f.smooth = cloth, True
                p.inward.append((f, f.calc_center_median() - Vector((0, 1, 0))))
    for k in range(len(wide) + 1):  # its hooks, over the rail
        if k != gone:
            c = spot(min(1, max(0, ends[k])), 0.004)
            y = top + 0.055
            p.pipe("steel", [(x + 0.020 - 0.017, y - 0.012, c.z), (x + 0.020 - 0.017, y + 0.0165, c.z), (x + 0.020 + 0.0165, y + 0.0165, c.z), (x + 0.020 + 0.0165, y - 0.020, c.z), (c.x + 0.010, c.y + 0.012, c.z), (c.x, c.y - 0.020, c.z)], 0.0022, 0.010, 7)
    # The strap, round it and away to an eye in the post.
    ring_ = [spot(i / n, tie) for i in range(n + 1)]
    lo, hi = min(q.z for q in ring_), max(q.z for q in ring_)
    fore, aft = min(q.x for q in ring_), max(q.x for q in ring_)
    c, a, b = Vector(((fore + aft) / 2, top - tie * long, (lo + hi) / 2)), (aft - fore) / 2 + 0.010, (hi - lo) / 2 + 0.012
    band_ = []
    for i in range(37):
        t = i * math.tau / 36
        way = Vector((math.cos(t), 0, math.sin(t)))
        e = c + Vector((a * math.copysign(abs(way.x) ** 0.75, way.x), 0.018 * way.z, b * math.copysign(abs(way.z) ** 0.75, way.z)))
        band_.append([e + way * d + Vector((0, h, 0)) for d, h in ((-0.002, -0.021), (0.002, -0.021), (0.002, 0.021), (-0.002, 0.021))])
    skin(p, "strap", band_)
    bar(p, "strap", at(c.x, c.y + 0.018, (hi + DEPTH + 0.02) / 2 + 0.004), (0.004, 0.040, DEPTH + 0.02 - hi), 0.001)


def trail(p, line, wide, name, gone):
    """What a wheel left along `line` (x, z), a strip of the sheet of marks laid end to end, every other length of it back to front so that no join shows.
    `gone`: how many metres of it lie before."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    slot, tile = p._slot("mark"), wide * shape
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        long = math.hypot(x1 - x0, z1 - z0)
        length_ = int(gone / tile)
        a, b = gone / tile - length_, min(1.0, (gone + long) / tile - length_)
        gone += long
        if length_ % 2:
            a, b = 1 - a, 1 - b
        ox, oz = -(z1 - z0) / long * wide / 2, (x1 - x0) / long * wide / 2
        f = p.bm.faces.new([p.bm.verts.new((x, 0.0015, z)) for x, z in ((x0 - ox, z0 - oz), (x1 - ox, z1 - oz), (x1 + ox, z1 + oz), (x0 + ox, z0 + oz))])
        f.material_index, f.smooth = slot, False
        p.inward.append((f, Vector((x0, 1.0, z0))))
        for l, (u, v) in zip(f.loops, ((a, 0), (b, 0), (b, 1), (a, 1))):
            l[p.marked].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)


TURNS = ((-12.1, 105, 1), (-3.0, 150, -1), (25.6, 200, 1))  # where the trolley was swung round on one wheel: how far aft, how many degrees, on which wheel
GAUGE = 0.46


def trolley(p, k, z0, z1):
    """One trolley, one way down the walk with whatever they had to carry: in at the fore door, wandering, and as far as the tanks. It is darker where it was swung round."""
    def x(z):
        return 3.72 + 0.33 * math.sin(z * 0.19 + 0.5) + 0.16 * math.sin(z * 0.47 + 2.0) + 0.04 * math.sin(z * 1.3)
    stop = min(z1, TURNS[-1][0])
    if stop > z0:
        n = round((stop - z0) / 0.14)
        for s in (-1, 1):
            line = []
            for i in range(n + 1):
                z = z0 + (stop - z0) * i / n
                lean = (x(z + 0.05) - x(z - 0.05)) / 0.1
                line.append((x(z) + s * GAUGE / 2, z - s * GAUGE / 2 * lean))
            trail(p, line, 0.044, "wheel", z0 + END + (0.4 if s > 0 else 0))
    for z, turn, s in TURNS:
        if z0 <= z < z1:
            foot = Vector((x(z) + s * GAUGE / 2, 0, z))
            n = round(turn / 12)
            for r, much in ((GAUGE, turn), (GAUGE - 0.030, turn * 0.6), (0.035, turn)):
                m = max(4, round(n * much / turn))
                a0 = 180 if s > 0 else 0
                trail(p, [(foot.x + r * math.cos(math.radians(a0 + much * i / m)), foot.z + r * math.sin(math.radians(a0 + much * i / m))) for i in range(m + 1)], 0.050, "wheelturn", r * 3)


def watch(p, f):
    """Where nine people sat, three at a time: a cab let into the wall beside the middle hoop, the only warm place on this deck, and its three chairs
    looking away from the fire at a wall of dead glass. Lined like any cab, in sheet a man could unscrew; and whatever they could carry down."""
    x0, x1, h, z = 5.10, BACK, TALL, DEPTH
    p.box("shadow", at((x0 + x1) / 2, -0.12, 0), (x1 - x0 + 0.4, 0.10, 5.0), 0)
    # Sheet floor off a roll, three widths of it, its seams run together with a hot rod; it turns up at the walls, so that a spilt cup stays in the cab.
    for a, b in ((-z, -0.72), (-0.72, 0.72), (0.72, z)):
        p.box("lino", at((x0 + 0.06 + x1) / 2, -0.03, (a + b) / 2), (x1 - x0 - 0.06, 0.10, b - a), 0)
    for e in (-0.72, 0.72):
        p.box("lino_seam", at((x0 + 0.06 + x1) / 2, 0.0204, e), (x1 - x0 - 0.14, 0.0012, 0.0065), 0)
    bar(p, "alu", at(x0 + 0.088, 0.022, 0), (0.044, 0.007, z * 2 - 0.02), 0.003)
    for k in range(17):
        f.lathe("steel", at(x0 + 0.088, 0.0255, -z + 0.14 + k * 0.25), [(0.0075, 0.0), (0.006, 0.0016), (0.003, 0.0016), (0.0025, 0.0004), (0, 0.0004)], 9)
    bar(p, "steel", at(x0 + 0.03, 0.004, 0), (0.075, 0.040, z * 2), 0.008)  # the step, rubbed bright

    def lining(m, long, cols, skip=()):
        w = long / cols
        for c in range(cols):
            x = -long / 2 + w * (c + 0.5)
            shell(p, "drum", m @ at(x, 0.49, -0.012), (w - 0.006, 0.94, 0.024), 0.012, 0.004)
            shell(p, "skin_white", m @ at(x, 1.92, -0.012), (w - 0.006, 1.86, 0.024), 0.012, 0.004)
            screws(f, m @ at(x, 0.49, 0.0005), [(a * (w / 2 - 0.05), b) for a in (-1, 1) for b in (-0.42, 0.42)], 0.007)
            screws(f, m @ at(x, 1.92, 0.0005), [(a * (w / 2 - 0.05), b) for a in (-1, 1) for b in (-0.88, 0.0, 0.88)], 0.007)
        p.box("steel", m @ at(0, 0.975, 0.004), (long - 0.01, 0.030, 0.014), 0.003)
        edge = [(0.0, 0.0), (0.052, 0.0), (0.052, 0.0012), (0.036, 0.0040), (0.022, 0.0115), (0.0125, 0.024), (0.0085, 0.040), (0.0075, 0.100), (0.0, 0.100)]
        skin(p, "lino", [[m @ Vector((e * long / 2, b + 0.02, a)) for a, b in edge] for e in (-1, 1)])
        p.box("alu", m @ at(0, 0.123, 0.005), (long - 0.01, 0.014, 0.012), 0.002)
        screws(f, m @ at(0, 0.123, 0.0112), [((k + 0.5) * long / round(long / 0.42) - long / 2, 0) for k in range(round(long / 0.42))], 0.004)
        p.box("shadow", m @ at(0, h / 2, -0.06), (long + 0.2, h + 0.3, 0.04), 0)
    fwd, aft_, back = at((x0 + x1) / 2, 0, -z), at((x0 + x1) / 2, 0, z, 180), at(x1, 0, 0, -90)
    lining(fwd, x1 - x0, 3), lining(aft_, x1 - x0, 3), lining(back, z * 2, 4)
    for q in range(3):
        shell(p, "skin_white", at((x0 + x1) / 2, h + 0.012, (q - 1) * z * 0.667, 0, 90), (x1 - x0 - 0.004, z * 0.667 - 0.006, 0.024), 0.012, 0.004)
        screws(f, at((x0 + x1) / 2, h - 0.0005, (q - 1) * z * 0.667, 0, 90), [(a, b * 0.70) for a in (-1.68, -0.56, 0.56, 1.68) for b in (-1, 1)], 0.007)
    p.box("shadow", at((x0 + x1) / 2, h + 0.09, 0), (x1 - x0 + 0.3, 0.05, z * 2 + 0.3), 0)
    for m, long in ((fwd, x1 - x0), (aft_, x1 - x0), (back, z * 2)):
        bar(p, "alu", m @ at(0, h - 0.027, 0.006), (long - 0.004, 0.066, 0.030), 0.006)
    # Over the opening a lintel, cut out of her heavy frame and plated round; and a post to either side.
    bar(p, "frame", at(5.31, h + 0.21, 0), (0.42, 0.40, 5.0), 0.012)
    for s in (-1, 1):
        bar(p, "frame", at(5.31, h / 2, s * 2.40), (0.42, h + 0.02, 0.22), 0.012)
        for y in (0.10, 0.34):
            for a in (-0.13, 0.13):
                nut(f, at(5.31 + a, y, s * 2.29, 0, FACE * -s), 0.012)
    for j in range(12):
        nut(f, at(5.10, h + 0.06, -2.3 + j * 0.418, 0, 0, 90), 0.012)
    mark(f, at(5.10, h + 0.20, -1.55, -90), "fr180", 0.09)
    # Light the colour of a room at home, which is not the colour of any other lamp down here.
    c = at((x0 + x1) / 2 + 0.2, h - 0.002, 0, 90, 0)
    loft(f, "alu", c @ at(0, 0, 0, 0, 90), [(1.70, 0.17, 0.02, 0.0), (1.70, 0.17, 0.02, 0.035), (1.68, 0.15, 0.02, 0.045)], n=3)
    p.box("strip_warm", c @ at(0, -0.050, 0), (1.56, 0.012, 0.085), 0.003)
    fit.LIT.append((c @ Vector((0, -0.068, 0)), (c.to_3x3() @ Vector((1, 0, 0))).normalized(), 1.5, "strip_warm"))
    # The shelf three could lean on, gone through to the metal where their arms lay; and the glass over it, all dead.
    loft(p, "skin_pale", at(x1 - 0.30, 0.86, -z + 0.02), [(0.60, 0.045, 0.018, 0.0), (0.60, 0.045, 0.018, z * 2 - 0.04)], n=4)
    bar(p, "steel", at(x1 - 0.605, 0.86, 0), (0.014, 0.050, z * 2 - 0.05), 0.004)
    for q in (-z + 0.42, -0.72, 0.72, z - 0.42):
        pierced(p, "frame", at(x1 - 0.28, 0.835, q), [(0.26, 0), (-0.25, 0), (-0.25, -0.05), (0.20, -0.42), (0.26, -0.42)], [], 0.022, 0.003)
    for q in (-1.42, 1.42):
        bezel(p, "cast_dark", at(x1 - 0.002, 1.66, q, -90), (1.26, 0.86, 0.05), (1.14, 0.74, 0.03), 0.055, 0.010, n=5)
        shell(p, "screen_dead", at(x1 - 0.030, 1.66, q, -90), (1.14, 0.74, 0.012), 0.03, 0)
        screws(f, at(x1 - 0.057, 1.66, q, -90), [(a * 0.603, b) for a in (-1, 1) for b in (-0.38, 0.0, 0.38)] + [(a, b * 0.402) for a in (-0.3, 0.3) for b in (-1, 1)], 0.007)
        loom(f, [(x1 - 0.03, 1.25, q + 0.3), (x1 - 0.05, 1.08, q + 0.32), (x1 - 0.04, 0.90, q + 0.33)], 5, 9, 0.020, (0.004, 0.008), sides=6)
    # Each chair turns on a post of its own, bolted down through the sheet; and there is a bar where three pairs of feet went.
    for q in (-1.4, 0.1, 1.5):
        p.lathe("cast_dark", at(7.2, 0, q), [(0, 0.02), (0.175, 0.02), (0.178, 0.024), (0.178, 0.034), (0.172, 0.040), (0.085, 0.046), (0.062, 0.050), (0.054, 0.075), (0.054, 0.225), (0.075, 0.232), (0.085, 0.245), (0.085, 0.355), (0.075, 0.372), (0, 0.372)], 32)
        p.lathe("steel", at(7.2, 0, q), [(0.0545, 0.10), (0.058, 0.104), (0.058, 0.196), (0.0545, 0.20)], 24)
        for k in range(6):
            nut(p, at(7.2 + 0.142 * math.cos(k * math.tau / 6), 0.0405, q + 0.142 * math.sin(k * math.tau / 6)), 0.011)
    for k, (x, q, high, turn) in enumerate(((7.36, -1.38, 0.60, 12), (7.34, 0.12, 0.66, -30), (7.36, 1.48, 0.60, 95), (5.42, 0.25, 0.46, 90))):  # where feet turned under each seat, and just inside the step
        mark(f, up(x, 0.02, q, turn), f"rub{1 + k % 2}", high)
    for a, b in ((-1.70, -0.66), (0.66, 1.70)):
        p.lathe("steel", round_z(x1 - 0.66, 0.16, 0), [(0, a), (0.016, a + 0.002), (0.020, a + 0.008), (0.020, b - 0.008), (0.016, b - 0.002), (0, b)], 14)
        for q in (a + 0.10, b - 0.10):
            p.tube("steel", (x1 - 0.66, 0.16, q), (x1 - 0.01, 0.12, q), 0.014, 10)
    # What they left. Two cups of the nine, a book of readings and its pencil on a string, something to listen with, a flask.
    mug(f, 8.24, 0.8825, -1.86, 40)
    mug(f, 8.31, 0.8825, 1.02, 200, "tag_yellow")
    c = at(8.20, 0.8825 + 0.017, 0.84, 171, 0, 90)
    book(f, c, 0.034, 0.30, 0.215, "cloth", "spine3")
    mark(f, c @ at(0.017, 0.055, -0.005, 90), "logbook", 0.085)
    f.pipe("rope", [(8.17, 0.912, 0.935), (8.16, 0.898, 0.972), (8.10, 0.890, 1.12), (8.14, 0.886, 1.24), (8.10, 0.886, 1.30)], 0.0018, 0.04, 5)
    f.tube("tag_yellow", (8.10, 0.887, 1.30), (8.05, 0.887, 1.43), 0.004, 6)
    f.lathe("cast_dark", at(8.40, 0.8825, -2.08), [(0, 0), (0.048, 0), (0.050, 0.01), (0.050, 0.21), (0.040, 0.235), (0.040, 0.28), (0.036, 0.285), (0, 0.285)], 22)
    f.pipe("rubber", [(8.26, 0.89, 1.86), (8.22, 0.93, 1.80), (8.23, 0.95, 1.92), (8.26, 0.89, 1.98)], 0.007, 0.05, 7)
    for q in (1.85, 1.99):
        f.lathe("rubber", at(8.255, 0.900, q, 0, 80), [(0, -0.016), (0.034, -0.016), (0.038, 0.0), (0.034, 0.016), (0, 0.018)], 18)
    for j, (x, w) in enumerate(((5.92, 0.30), (6.28, 0.30))):
        mark(f, fwd @ at(x - (x0 + x1) / 2, 1.72, 0.002), f"plot{j + 1}", 0.46, (1.2, -1.6)[j])
    mark(f, fwd @ at(7.36 - (x0 + x1) / 2, 1.76, 0.002), "roster", 0.36, -0.8)
    mark(f, fwd @ at(7.86 - (x0 + x1) / 2, 1.70, 0.002), "tea", 0.22, 1.4)
    mark(f, fwd @ at(7.36 - (x0 + x1) / 2, 1.44, 0.002), "note_seven", 0.050, 2)
    mark(f, aft_ @ at((x0 + x1) / 2 - 5.72, 1.72, 0.002), "note_warm", 0.12, -1.5)
    hooks(f, fwd @ at(6.62 - (x0 + x1) / 2, 2.12, 0.010), 4, 0.66)
    # A heater under the shelf by the end chair, its fins bent by boots.
    q = at(x1 - 0.06, 0.40, 2.0, -90)
    r = random.Random(4)
    for j in range(16):
        f.box("alu", q @ at((j - 7.5) * 0.026, 0, 0.02, r.uniform(-7, 7)), (0.0025, 0.38, 0.09), 0)
    # One tube, there and back through the fins, and at the fore end down to a cock and into the wall.
    f.pipe("copper", [q @ Vector(v) for v in ((-0.315, -0.225, -0.10), (-0.315, -0.225, 0.02), (-0.315, 0.12, 0.02), (0.248, 0.12, 0.02), (0.248, -0.12, 0.02), (-0.252, -0.12, 0.02), (-0.252, -0.225, 0.02), (-0.252, -0.225, -0.10))], 0.011, 0.030, 12)
    for x in (-0.315, -0.252):
        f.lathe("steel", q @ at(x, -0.225, -0.060, 0, FACE), [(0.027, 0.0), (0.027, 0.003), (0.013, 0.008), (0.011, 0.010)], 16)
    c = q @ at(-0.315, -0.045, 0.02)
    f.lathe("steel", c, [(0.011, -0.034), (0.0175, -0.034), (0.0175, -0.016), (0.0205, -0.010), (0.0205, 0.010), (0.0175, 0.016), (0.0175, 0.034), (0.011, 0.034)], 12)
    f.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.0105, 0.014), (0.0105, 0.034), (0.006, 0.036), (0.006, 0.050), (0, 0.050)], 12)
    loft(f, "tag_red", c @ at(-0.012, 0, 0.044, 0, 0, 90), [(0.014, 0.060, 0.005, 0.0), (0.014, 0.060, 0.005, 0.006)], n=2)
    # Overhead the air comes in, out of a flat duct with a grille that somebody has half stopped with a rag; and what the glass was fed by.
    c = at(6.25, h - 0.002, -1.10, 0, FACE)
    loft(p, "alu", c, [(0.62, 0.62, 0.03, 0.0), (0.62, 0.62, 0.03, 0.012), (0.56, 0.56, 0.03, 0.020)], n=3)
    p.box("shadow", c @ at(0, 0, 0.021), (0.50, 0.50, 0.002), 0)
    for j in range(11):
        f.box("alu", c @ at(0, -0.225 + j * 0.045, 0.022, 0, 38), (0.50, 0.036, 0.003), 0)
    screws(f, c @ at(0, 0, 0.012), [(a * 0.285, b * 0.285) for a in (-1, 1) for b in (-1, 1)], 0.007)
    f.box("cloth", c @ at(0.12, 0.10, 0.034, 0, 0, 8), (0.24, 0.20, 0.018), 0.008)
    for q, k in ((-1.42, 5), (1.42, 7)):
        loom(f, [(x1 - 0.03, 2.07, q - 0.42), (x1 - 0.035, 2.35, q - 0.42), (x1 - 0.035, 2.62, q - 0.40), (x1 - 0.035, 2.72, q * 0.5), (x1 - 0.035, 2.72, 0.0)], k, 30 + k, 0.022, (0.005, 0.010), sides=6)
    loft(p, "alu", at(x1 - 0.002, 2.745, 0, -90) @ at(0, 0, 0), [(z * 2 - 0.10, 0.115, 0.008, 0.0), (z * 2 - 0.10, 0.115, 0.008, 0.052), (z * 2 - 0.11, 0.105, 0.008, 0.056)], n=2)
    screws(f, at(x1 - 0.058, 2.745, 0, -90), [(j * 0.62, 0) for j in range(-3, 4)], 0.007)
    # A shelf over the hooks, with a lip, for she rolled: the logs of forty years, a tin, a lamp that needs winding.
    q = fwd @ at(7.40 - (x0 + x1) / 2, 2.32, 0.002)
    bar(f, "skin_pale", q @ at(0, 0, 0.13), (1.50, 0.018, 0.26), 0.004)
    bar(f, "steel", q @ at(0, 0.045, 0.255), (1.50, 0.022, 0.006), 0.002)
    for a in (-0.60, 0.0, 0.60):
        pierced(f, "frame", q @ at(a, 0, 0.0, 90), [(0, -0.010), (-0.22, -0.010), (-0.22, -0.030), (0, -0.20)], [], 0.012, 0.002)
    r, x = random.Random(12), -0.70
    for j in range(13):
        t, tall, deep = r.uniform(0.018, 0.052), r.choice((0.215, 0.235, 0.275, 0.297)) + r.uniform(-0.004, 0.004), r.uniform(0.155, 0.205)
        lean = {5: 7.0, 6: 9.0, 9: -13.0}.get(j, 0.0)
        if j == 9:
            x += 0.075
        foot = 0.010 + abs(math.sin(math.radians(lean))) * t / 2
        book(f, q @ at(x + t / 2, foot, 0.232 - deep / 2 - r.uniform(0, 0.022), 0, 0, lean) @ at(0, tall / 2, 0), t, tall, deep, ("cloth", "quilt_old", "cloth", "cloth", "drum", "quilt_grey", "cloth", "cloth", "binding", "quilt_old", "drum", "cloth", "cloth")[j], f"spine{1 + j % 5}" if j not in (4, 8) else None)
        x += t + (0.032 if j == 6 else r.uniform(0.001, 0.004))
    f.lathe("tag_yellow", q @ at(0.24, 0.010, 0.13), [(0, 0), (0.062, 0), (0.064, 0.004), (0.064, 0.15), (0.060, 0.156), (0, 0.157)], 24)
    f.lathe("cast_dark", q @ at(0.52, 0.010, 0.13), [(0, 0), (0.05, 0), (0.05, 0.03), (0.036, 0.05), (0.036, 0.15), (0.05, 0.17), (0.02, 0.20), (0, 0.20)], 20)
    # By the way out: what opened the cab's own circuits, and a box of dressings.
    box(f, aft_ @ at((x0 + x1) / 2 - 7.35, 1.62, 0.002), 0.46, 0.62, 0.14, "skin_pale", 0, 7, "lamp_green")
    m = aft_ @ at((x0 + x1) / 2 - 7.35, 1.62, 0.142)
    mark(f, m @ at(0, -0.045, 0.002), "cab", 0.115)
    for y in (-0.20, 0.20):  # its door has hinges, and one catch worn bright
        f.lathe("steel", m @ at(-0.224, y, -0.004), [(0, -0.034), (0.008, -0.034), (0.008, 0.034), (0, 0.034)], 10)
    f.lathe("steel", m @ at(0.185, -0.045, 0, 0, FACE), [(0.019, 0), (0.019, 0.004), (0.015, 0.006), (0, 0.006)], 16)
    f.box("steel", m @ at(0.185, -0.045, 0.010, 0, 0, 90), (0.007, 0.030, 0.010), 0.002)
    mark(f, m @ at(0.02, -0.215, 0.002), "note_tape", 0.085, -4)
    for j, u in enumerate((-0.10, 0.10)):
        run(f, [aft_ @ Vector(((x0 + x1) / 2 - 7.35 + u, y, 0.05)) for y in (1.94, h - 0.03)], 0.014, "pipe", 0.6)
    box(f, aft_ @ at((x0 + x1) / 2 - 8.05, 1.70, 0.002), 0.34, 0.26, 0.13, "skin_white", 0, 8, None)
    mark(f, aft_ @ at((x0 + x1) / 2 - 8.05, 1.715, 0.134), "dress", 0.105)
    mark(f, aft_ @ at((x0 + x1) / 2 - 8.05, 1.42, 0.002), "note_ok2", 0.05, 2)
    mark(f, aft_ @ at((x0 + x1) / 2 - 8.08, 2.14, 0.002), "drill", 0.24, -0.6)
    mark(f, aft_ @ at((x0 + x1) / 2 - 6.36, 1.74, 0.002), "almanac", 0.24, 1.2)
    for j, (x, y, w) in enumerate(((6.95, 0.42, 0.5), (8.12, 0.36, 0.42), (6.1, 0.30, 0.4))):
        mark(f, aft_ @ at((x0 + x1) / 2 - x, y, 0.002), "kick", w * 0.6, (4, -9, 12)[j])
    mark(f, aft_ @ at((x0 + x1) / 2 - 7.95, h - 0.34, 0.002), "wept2", 0.55)
    # What they spoke to the wheels' room by: a horn on a hook, its cord gone stiff.
    m = aft_ @ at((x0 + x1) / 2 - 6.02, 1.42, 0.002)
    loft(f, "cast_dark", m, [(0.105, 0.230, 0.012, 0.0), (0.105, 0.230, 0.012, 0.038), (0.095, 0.220, 0.010, 0.044)], n=3)
    for y in (-0.078, 0.078):
        f.lathe("rubber", m @ at(0, y, 0.044, 0, FACE), [(0.031, 0.0), (0.033, 0.010), (0.031, 0.030), (0.022, 0.040), (0, 0.042)], 20)
    f.pipe("rubber", [m @ Vector(v) for v in ((0, -0.078, 0.082), (0, -0.050, 0.094), (0, 0.050, 0.094), (0, 0.078, 0.082))], 0.014, 0.03, 10)
    f.pipe("cable", [m @ Vector(v) for v in ((0.02, -0.115, 0.02), (0.03, -0.24, 0.03), (0.0, -0.33, 0.035), (-0.06, -0.24, 0.03), (-0.035, -0.115, 0.02))], 0.0055, 0.05, 8)
    f.pipe("pipe", [m @ Vector(v) for v in ((0, 0.115, 0.016), (0, h - 1.45, 0.016))], 0.0085, 0.02, 8)
    # The curtain, on its rail inside the lintel.
    f.tube("steel", (5.62, 2.795, -z + 0.02), (5.62, 2.795, z - 0.02), 0.013, 10)
    curtain(f, 5.60, z - 0.62, z - 0.04, 2.740, 2.47, 3)
    # What the hall tells them comes down out of the ladder and through the lintel in one bunch.
    loom(f, [(W - 0.24, 3.38, -1.9), (W - 0.42, 3.36, -1.88), (W - 0.45, 3.15, -1.86), (W - 0.40, 2.98, -1.86), (W - 0.1, 2.96, -1.86)], 14, 17, 0.045)


# --- her ends, and the way in -------------------------------------------------------------------------

DOOR = fire.DOOR


def upright(p, f, q, x, low, high, wide=0.18):
    """A stiffener of an end wall: a flat on edge with a flat along it."""
    p.box("frame", q @ at(x, (low + high) / 2, 0.095), (0.024, high - low, 0.17), 0.003)
    p.box("frame", q @ at(x, (low + high) / 2, 0.19), (wide, high - low, 0.022), 0.004)
    if low < 0.1:
        for a in (-0.11, 0.11):
            nut(f, q @ at(x + a, 0.03, 0.10), 0.013)
        p.box("frame", q @ at(x, 0.014, 0.10), (0.34, 0.028, 0.26), 0.004)


def end_wall(name, aft):
    """The wall across an end of the hall. Its plate stands 0.20 behind where the hall is said to end."""
    p = Raw(name)
    f = p
    q = (at(0, 0, 32.72, 180) if aft else at(0, 0, -32.72))
    s = -1 if aft else 1  # which way its x runs
    big = [(-W - 0.3, -0.1), (W + 0.3, -0.1), (W + 0.3, HIP + 0.2), (TIP + 0.2, H + 0.34), (-TIP - 0.2, H + 0.34), (-W - 0.3, HIP + 0.2)]
    hole = ring(1.98, 0, AXIS, 48) if aft else [(DOOR[0] + x, y) for x, y in ((-DOOR[1] - 0.04, -0.06), (DOOR[1] + 0.04, -0.06), (DOOR[1] + 0.04, DOOR[2] + 0.04), (-DOOR[1] - 0.04, DOOR[2] + 0.04))]  # wider than the way through, whose lining its edge would lie in
    pierced(p, "shadow", q @ at(0, 0, -0.10), big, [hole], 0.08, 0.004)
    posts = [-4.60, -3.02, 3.02, 4.60] if aft else [-4.40, -2.90, -1.45, 0.0, 1.45, 2.62]
    for x in posts:
        upright(p, f, q, x, 0.0, H + 0.2 if abs(x) < TIP else HIP + (W - abs(x)) / math.tan(math.radians(LEAN)) + 0.1)
    spans = list(zip([-W - 0.2, *posts], [*posts, W + 0.2]))
    for a, b in spans:
        if aft and a < 0 < b:
            plating(p, q, a, b, 5.32, H + 0.3, z=0.0, seams=())
            plating(p, q, a, -2.36, 0, 5.32, z=0.0)
            plating(p, q, 2.36, b, 0, 5.32, z=0.0)
            pierced(p, "primer", q @ at(0, 0, -0.012), [(-2.37, 0), (2.37, 0), (2.37, 5.33), (-2.37, 5.33)], [hole], 0.02, 0.004)
        elif not aft and a > 2:
            plating(p, q, a, b, DOOR[2] + 0.16, H + 0.3, z=0.0, seams=(4.6,))
            plating(p, q, DOOR[0] + DOOR[1] + 0.02, b, 0, DOOR[2] + 0.16, z=0.0, seams=())
            plating(p, q, a, DOOR[0] - DOOR[1] - 0.02, 0, DOOR[2] + 0.16, z=0.0, seams=())
        else:
            plating(p, q, a, b, 0, H + 0.3, z=0.0)
    side = 1 if aft else -1  # the cold goes on through it, to the shaded side
    for x, y, r, _ in COLD:
        collar(p, (x, y, q.translation.z), (0, 0, s), r)
        p.lathe("steel", round_z(x, y, q.translation.z), [(r + 0.09, 0), (r + 0.09, s * 0.012), (r, s * 0.012)], 26)
    for x, y, r, _ in ROOF:
        z = q.translation.z
        p.lathe("steel", round_z(x, y, z), [(r + 0.045, 0), (r + 0.045, s * 0.010), (r + 0.006, s * 0.010), (r, s * 0.022)][::s], 24)
        for j in range(4):
            a = (j + 0.5) * math.tau / 4
            nut(p, at(x + (r + 0.028) * math.cos(a), y + (r + 0.028) * math.sin(a), z + s * 0.010, 0, FACE * s), 0.007)
    # The air trunk, and the ladder of wires: a ring welded round the one, and for the other a frame bolted over the hole, packed with blocks of rubber.
    p.lathe("alu", round_z(4.36, 5.36, q.translation.z), [(0.27, 0.0), (0.27, s * 0.014), (0.266, s * 0.018), (0.19, s * 0.018), (0.175, s * 0.05), (0.17, s * 0.05)][::s], 36)
    for k in range(12):
        nut(p, at(4.36 + 0.235 * math.cos((k + 0.5) * math.tau / 12), 5.36 + 0.235 * math.sin((k + 0.5) * math.tau / 12), q.translation.z + s * 0.018, 0, FACE * s), 0.010)
    m = at(W - 0.27, 3.405, q.translation.z, 0 if s > 0 else 180)
    pierced(p, "frame", m @ at(0, 0, 0.030), rounded(0.64, 0.30, 0.025, 3), [rounded(0.47, 0.15, 0.012, 2)], 0.060, 0.005)
    for i in range(7):
        for j in (-1, 1):
            p.box("rubber", m @ at((i - 3) * 0.067, j * 0.037, 0.026), (0.0655, 0.0725, 0.056), 0.004)
    for x in (-0.275, 0.0, 0.275):
        for y in (-0.112, 0.112):
            nut(p, m @ at(x, y, 0.060, 0, FACE), 0.011)
    if aft:
        p.lathe("steel", round_z(0, AXIS, 32.58), [(1.96, 0.16), (2.32, 0.16), (2.32, 0.0), (2.30, -0.05), (2.02, -0.05), (1.96, 0.0), (1.96, 0.16)], 80)
        for k in range(48):
            a = (k + 0.5) * math.tau / 48
            nut(p, at(2.17 * math.cos(a), AXIS + 2.17 * math.sin(a), 32.53, 0, -FACE), 0.022)
        for i, x in enumerate((-3.8, 3.8)):
            quilt(p, q, x, 2.0, 1.36, 2.5, 500 + i, z=0.142, fine=1.3)
        mark(p, q @ at(3.8, 0.55, 0.012), "note_leaks", 0.055, 2)
    else:
        for i, x in enumerate((-3.65, -2.17, 0.72)):
            quilt(p, q, x, (2.4, 1.5, 1.7)[i], 1.24, (1.5, 2.4, 2.6)[i], 510 + i, z=0.142, fine=1.3, fallen=("tr", 0.5) if i == 2 else None)
        # The string comes home through a plate of something that is not metal.
        loft(p, "ceramic", q @ at(BUS[0][0] + 0.02, 3.13, 0.0), [(0.34, 0.62, 0.03, 0.0), (0.34, 0.62, 0.03, 0.035)], n=3)
        for a in (-0.13, 0.13):
            for b in (-0.26, 0.0, 0.26):
                nut(p, q @ at(BUS[0][0] + 0.02 + a, 3.13 + b, 0.035, 0, FACE), 0.011)
        mark(p, q @ at(2.62 - 0.55, 1.86, 0.012), "gas", 0.23)
        mark(p, q @ at(2.62 - 0.55, 1.52, 0.012), "clear", 0.055)
        mark(p, q @ at(-0.75, 2.2, 0.012), "beam", 0.24)
        mark(p, q @ at(DOOR[0], 3.12, 0.012), "deck", 0.36)
        for s_ in (-1, 1):  # the doorway's own frame
            bar(p, "frame", at(DOOR[0] + s_ * (DOOR[1] + 0.10), DOOR[2] / 2 + 0.05, -32.64), (0.20, DOOR[2] + 0.30, 0.26), 0.012)
        bar(p, "frame", at(DOOR[0], DOOR[2] + 0.22, -32.64), (DOOR[1] * 2 + 0.40, 0.20, 0.26), 0.012)
        mark(p, at(DOOR[0], DOOR[2] + 0.215, -32.508), "edge", 0.085)
    p.done()
    return p


def passage():
    """The short way between the wheels and the long fire: through two hulls and what lies between. Its floor's middle is at 0, it is 3.9 long."""
    p = Raw("Passage")
    w, h, n = DOOR[1], DOOR[2], 3.90
    # The wheels' room has a floor as far as -1.80 of ours and a wall as far as -1.655: nothing of this lies in one plane with either before it
    # is past both. A frame standing a finger's breadth proud hides the step, and a plate underfoot bridges it.
    a, b = -1.63, 1.92
    p.box("tread", at(0, -0.06, (a + 2.20) / 2), (w * 2, 0.12, 2.20 - a), 0.004)
    p.box("skin_pale", at(0, h + 0.06, (a + 1.95) / 2), (w * 2 + 0.24, 0.12, 1.95 - a), 0.006)
    for s in (-1, 1):
        bar(p, "frame", at(s * (w + 0.085), h / 2, a + 0.055), (0.20, h + 0.06, 0.14), 0.010)
    bar(p, "frame", at(0, h + 0.085, a + 0.055), (w * 2 + 0.37, 0.20, 0.138), 0.010)
    p.box("steel", at(0, -0.004, a - 0.07), (w * 2 - 0.012, 0.022, 0.36), 0.004)
    for x in (-0.98, -0.33, 0.33, 0.98):
        for z in (-0.21, 0.07):
            p.lathe("steel", at(x, 0.007, a + z), [(0.013, 0.0), (0.011, 0.0014), (0.005, 0.0014), (0.004, 0.0004), (0, 0.0004)], 9)
    q = random.Random(2)
    for s in (-1, 1):
        m = at(s * w, 0, 0, -90 * s)
        p.box("shadow", at(s * (w + 0.14), h / 2, (a + b) / 2), (0.05, h, b - a), 0)
        wide = (b - a) / 3
        for j in range(3):  # sheet, on studs, over the wadding; one sheet of it is not the one that was there
            x = s * (a + wide * (j + 0.5))
            shell(p, "skin_white" if (j, s) != (1, 1) else "primer", m @ at(x, 1.42, 0.0), (wide - 0.018, 2.34, 0.020), 0.012, 0.004)
            shell(p, "drum", m @ at(x, 0.125, 0.0), (wide - 0.018, 0.21, 0.020), 0.008, 0.004)
            screws(p, m @ at(x, 1.42, 0.0105), [(u * (wide / 2 - 0.05), v) for u in (-1, 1) for v in (-1.10, -0.55, 0.0, 0.55, 1.10) if q.random() > 0.05], 0.008)
        grab_rail(p, m @ at(0.0, 1.10, 0.010), 2.7)
        p.box("strip" if s > 0 else "strip_dead", at(s * (w - 0.18), h - 0.010, 0.05), (0.05, 0.020, n - 1.4), 0.004)
        bezel(p, "alu", at(s * (w - 0.18), h - 0.001, 0.05, 90, 90), (n - 1.32, 0.11, 0.02), (n - 1.40, 0.05, 0.004), 0.026, 0.004, n=3)
        if s > 0:
            fit.LIT.append((WAY @ Vector((s * (w - 0.18), h - 0.03, 0.05)), Vector((0, 0, 1)), n - 1.4))
        # Two hulls meet here, and each moves by itself: a strip of thick rubber across the joint, held down by a flat along either side.
        seam = a + wide
        p.box("rubber", at(s * (w - 0.004), h / 2 + 0.004, seam), (0.024, h - 0.012, 0.17), 0.004)
        for e in (-1, 1):
            p.box("steel", at(s * (w - 0.017), h / 2 + 0.004, seam + e * 0.075), (0.012, h - 0.014, 0.034), 0.002)
            for j in range(15):
                nut(p, at(s * (w - 0.023), 0.10 + j * 0.172, seam + e * 0.075, 0, 0, 90 * s), 0.0085)
        # And at a man's height what he needs on his way through.
        if s < 0:
            box(p, m @ at(1.30, 1.52, 0.010), 0.24, 0.32, 0.12, "skin_pale", 0, 5, "lamp_green")
            run(p, [m @ Vector(v) for v in ((1.30, 1.68, 0.05), (1.30, h - 0.22, 0.05), (0.60, h - 0.22, 0.05), (0.60, h + 0.03, 0.05))], 0.012, "pipe", 0.7)
            hooks(p, m @ at(0.96, 1.72, 0.012), 3, 0.34)
            mark(p, m @ at(1.32, 1.24, 0.012), "note_ok", 0.045, -3)
        else:
            c = bottle(p, m @ at(0, 0, DEEP - 0.035), 1.55, 0.36, 0.085, 0.60, "tag_yellow")
            p.box("strap", m @ at(1.55, 0.62, 0.10), (0.20, 0.035, 0.18), 0.004)
            p.box("alu", m @ at(1.55, 0.352, 0.10), (0.21, 0.014, 0.19), 0.003)
            p.pipe("rubber", [c @ Vector(v) for v in ((0.0, 0.68, 0.0), (0.05, 0.73, 0.05), (0.11, 0.60, 0.05), (0.10, 0.25, 0.05), (0.06, 0.12, 0.08))], 0.012, 0.06, 8)
            mark(p, m @ at(-0.05, 0.62, 0.012), "wept2", 0.55)
    p.box("rubber", at(0, h - 0.002, a + wide), (w * 2 - 0.03, 0.020, 0.17), 0.004)
    for e in (-1, 1):
        p.box("steel", at(0, h - 0.014, a + wide + e * 0.075), (w * 2 - 0.05, 0.012, 0.034), 0.002)
    bar(p, "steel", at(0, 0.003, a + wide), (w * 2 - 0.03, 0.012, 0.20), 0.004)
    # A pipe and a loom that go through with whoever goes through, along the corner overhead.
    run(p, [(-w + 0.075, h + 0.04, a + 0.24), (-w + 0.075, h - 0.12, a + 0.24), (-w + 0.075, h - 0.12, n / 2 - 0.22), (-w + 0.075, h + 0.04, n / 2 - 0.22)], 0.030, "lagging", 1.0)
    loom(p, [(w - 0.06, h + 0.04, a + 0.22), (w - 0.06, h - 0.07, a + 0.26), (w - 0.06, h - 0.10, a + 0.40), (w - 0.06, h - 0.11, 0), (w - 0.06, h - 0.10, n / 2 - 0.40), (w - 0.06, h - 0.07, n / 2 - 0.26), (w - 0.06, h + 0.04, n / 2 - 0.22)], 7, 12, 0.026, (0.005, 0.011))
    mark(p, at(-w, 1.72, 0.15, 90) @ at(0, 0, 0.012), "magnet", 0.36)
    mark(p, at(w, 1.80, 1.20, -90) @ at(0, 0, 0.012), "gas", 0.20, 1)
    mark(p, up(0, 0.0, 1.30), "clear", 0.085)
    mark(p, up(0.2, 0.0, 0.1, 70), "spilt1", 0.40)
    p.done()
    return p


WAY = at(DOOR[0], 0, -34.7)  # where the passage stands


# --- what stood here before, in the paint of its time --------------------------------------------------

PAINT = {"hull": "cast", "iron": "cast_dark", "bone": "skin_pale", "line": "tag_yellow", "deck": "sole", "red": "tag_red", "coil": "case", "pad": "cloth", "grinder": "tag_yellow", "fibre": "screen_dead"}


def strike_desk():
    """What it is struck from, set into the back wall between the dead glass: a cupboard folded out of sheet, its corners no rounder than a thumb. A door
    below on hinges, for whoever saw to its works; a strip of switches; the handle's two bearings; and the one glass that still lights. It faces +z.
    The glass and the bearings stand where fire.py had them, for the game writes on the one and hangs the handle in the other."""
    p = Raw("StrikeDesk")
    face = 0.285
    p.box("shadow", at(0, 0.052, 0.07), (0.99, 0.104, 0.36), 0.003)
    loft(p, "skin_pale", at(0, 1.170, -0.12), [(1.06, 2.14, 0.012, 0.0), (1.06, 2.14, 0.012, face + 0.117), (1.055, 2.135, 0.010, face + 0.120)], n=3)
    p.box("shadow", at(0, 1.170, face + 0.0008), (1.044, 2.116, 0.0016), 0)
    for y, high in ((1.757, 0.942), (1.090, 0.380), (0.488, 0.756)):  # three sheets, and a dark line between any two
        shell(p, "skin_pale", at(0, y, face + 0.007), (1.034, high, 0.014), 0.011, 0.004)
    top = face + 0.014
    bezel(p, "steel", at(0, 1.72, 0.292), (0.93, 0.69, 0.022), (0.82, 0.58, 0.012), 0.040, 0.006, n=3)
    shell(p, "screen", at(0, 1.72, 0.302), (0.82, 0.58, 0.012), 0.012, 0)
    screws(p, at(0, 1.72, 0.3325), [(u * 0.437, v) for u in (-1, 1) for v in (-0.30, 0.0, 0.30)] + [(u, v * 0.318) for u in (-0.22, 0.22) for v in (-1, 1)], 0.007)
    screws(p, at(0, 1.72, top + 0.0005), [(u * 0.495, v) for u in (-1, 1) for v in (-0.40, 0.0, 0.40)], 0.006)
    mark(p, at(-0.36, 2.140, top + 0.002), "tag1", 0.040)
    # Six switches with their names cut over them. The last is not a switch but a bell, for the wheels' room.
    shell(p, "alu", at(0, 1.222, top + 0.002), (0.880, 0.092, 0.004), 0.004, 0.001)
    screws(p, at(0, 1.222, top + 0.0045), [(u * 0.425, 0) for u in (-1, 1)], 0.005)
    mark(p, at(0, 1.243, top + 0.006), "toggles", 0.034 * 1.45)
    for k in range(6):
        c = at((k - 2.5) * 0.119, 1.200, top + 0.004)
        p.lathe("steel", c @ at(pitch=FACE), [(0.013, 0.0), (0.013, 0.003), (0.0085, 0.004), (0.0085, 0.009), (0, 0.009)], 6 if k < 5 else 18)
        if k < 5:
            d = 1 if k in (0, 3) else -1
            p.pipe("steel", [c @ Vector((0, 0, 0.006)), c @ Vector((0, d * 0.010, 0.022)), c @ Vector((0, d * 0.017, 0.032))], 0.0036, 0.004, 9)
        else:
            p.lathe("rubber", c @ at(pitch=FACE), [(0.008, 0.008), (0.008, 0.013), (0.006, 0.015), (0, 0.0155)], 16)
    for s in (-1, 1):  # what the handle turns in: a foot, two cheeks, a cap over the end of the shaft
        shell(p, "cast_dark", at(s * 0.36, 1.06, top + 0.006), (0.110, 0.190, 0.012), 0.010, 0.003)
        for u in (-0.040, 0.040):
            for v in (-0.078, 0.078):
                nut(p, at(s * 0.36 + u, 1.06 + v, top + 0.012, 0, FACE), 0.0075)
        out = soften([(-0.055, 0.0), (0.055, 0.0), (0.030, 0.100), (0.012, 0.127), (-0.012, 0.127), (-0.030, 0.100)], 0.008, 2)
        for u in (-0.024, 0.024):
            pierced(p, "cast_dark", at(s * 0.36 + u, 1.06, top + 0.012) @ at(yaw=90) @ at(0, 0, 0, 0, 0, -90), out, [], 0.011, 0.003)
        p.lathe("steel", at(s * 0.36, 1.06, 0.40, 0, 0, 90), [(0, -0.040), (0.019, -0.040), (0.021, -0.036), (0.021, 0.036), (0.019, 0.040), (0, 0.040)], 20)
    # The door: hinges down its left, two catches, somewhere to breathe, and who made it.
    for y in (0.20, 0.72):
        p.lathe("steel", at(-0.519, y, top + 0.004), [(0, -0.040), (0.0095, -0.040), (0.0095, -0.014), (0.0088, -0.013), (0.0088, 0.013), (0.0095, 0.014), (0.0095, 0.040), (0, 0.040)], 12)
        p.box("steel", at(-0.488, y, top + 0.001), (0.050, 0.074, 0.003), 0.001)
        screws(p, at(-0.486, y, top + 0.0028), [(0, -0.024), (0, 0.024)], 0.005)
    for y, turn in ((0.20, 4), (0.72, 90)):
        c = at(0.468, y, top)
        p.lathe("steel", c @ at(pitch=FACE), [(0.020, 0), (0.020, 0.004), (0.016, 0.006), (0, 0.006)], 18)
        p.box("steel", c @ at(0, 0, 0.010, 0, 0, turn), (0.007, 0.030, 0.010), 0.002)
    shell(p, "skin_pale", at(0, 0.488, top + 0.002), (0.90, 0.60, 0.005), 0.020, 0.002)  # the pressing that keeps it flat
    louvres(p, at(0, 0.330, top + 0.005), 0.46, 0.15, 7, "skin_pale")
    p.box("steel", at(0.250, 0.665, top + 0.0055), (0.230, 0.096, 0.002), 0.0008)
    screws(p, at(0.250, 0.665, top + 0.0068), [(u * 0.106, v * 0.040) for u in (-1, 1) for v in (-1, 1)], 0.0045)
    mark(p, at(0.250, 0.665, top + 0.008), "deskmaker", 0.082)
    mark(p, at(-0.22, 0.690, top + 0.006), "string", 0.105, 0.8)
    p.done()


def strike_handle():
    """The handle itself, long enough for two droids side by side: a rod no thicker than a thumb, and red only where the four hands go. It turns about x
    and hangs down until it is thrown."""
    p = Raw("StrikeHandle")
    p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -0.325), (0.013, -0.325), (0.013, 0.325), (0, 0.325)], 18)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.29, 0, 0, 0, 0, 90), [(0.013, -0.018), (0.024, -0.016), (0.024, 0.016), (0.013, 0.018)], 20)
        p.pipe("steel", [(s * 0.29, -0.015, 0.002), (s * 0.29, -0.10, 0.03), (s * 0.29, -0.30, 0.05)], 0.0115, 0.06, 14)
        p.lathe("steel", at(s * 0.29, -0.30, 0.05, 0, 0, 90), [(0.015, -0.019), (0.021, -0.017), (0.021, 0.017), (0.015, 0.019)], 20)
    p.lathe("steel", at(0, -0.30, 0.05, 0, 0, 90), [(0, -0.372), (0.012, -0.372), (0.0155, -0.368), (0.0155, 0.368), (0.012, 0.372), (0, 0.372)], 20)
    for a, b in ((-0.262, -0.135), (-0.127, -0.006), (0.006, 0.127), (0.135, 0.262)):
        p.lathe("tag_red", at(0, -0.30, 0.05, 0, 0, 90), [(0.0155, a), (0.0195, a + 0.003), (0.0205, (a + b) / 2), (0.0195, b - 0.003), (0.0155, b)], 22)
    p.done()


def machines():
    """What fire.py, wheels.py and the lock's own drawings have, without the skins they used to have, and with what was wanting on them."""
    import crew_lock
    for m in (fire, crew_lock):
        m.Piece, m.wear_rims = Raw, lambda *a: None
    fire.lean, crew_lock.lean = lambda p: p, lambda p: p.done()
    lid()
    fire.link().done()
    plug("PlugFore", False), plug("PlugAft", True)
    p = fire.beams()
    for s in (-1, 1):
        for q in (1.3, 3.5):
            for j in range(12):
                a = (j + 0.5) * math.tau / 12
                for t in (-1, 1):
                    nut(p, at(s * 3.42 + 0.305 * math.cos(a), 5.02 + 0.305 * math.sin(a), q + t * 0.072, 0, FACE * t), 0.010)
        if s < 0:  # what the pair that carries the heat off is bolted to: a block clamped over the edges of the plates that catch it
            c = at(-1.33, AXIS - 0.70, 1.46)
            bar(p, "frame", c, (0.38, 0.84, 0.70), 0.03)
            for u in (-1, 1):
                for v in (-1, 1):
                    nut(p, c @ at(u * 0.13, v * 0.34, -0.35, 0, FACE + 180), 0.018)
            for j, y in enumerate((AXIS - 0.95, AXIS - 0.45)):
                p.lathe("steel", at(-1.52, y, 1.28 + 0.36 * j, 0, 0, 90), [(0.19, 0.0), (0.19, 0.022), (0.135, 0.026), (0.125, 0.04)], 28)
        mark(p, at(s * 3.42, 5.02, 2.4, 0, 0, 180 if s > 0 else 0) @ at(0.27, 0, 0, 90, 0, 0), "beam", 0.16)
    p.done()
    p = fire.pump()
    for s in (-1, 1):
        for y in (0.4, 0.62):
            nut(p, at(s * 1.2, y - 0.38, 0.40), 0.018)
        m = at(s * 0.68, 1.62 if s < 0 else 2.02, 0.02, 0, 0, 90)  # each goes up into its own line, by a tee cast round the line
        p.lathe("skin_pale", m, [(0.10, -0.20), (0.19, -0.19), (0.20, -0.17), (0.20, 0.17), (0.19, 0.19), (0.10, 0.20)], 40)
        mark(p, at(s * 0.68, 0.96, 0.445), "tag3" if s < 0 else "tag8", 0.050)
        for e in (-1, 1):  # its ends come off, and it stands on four pads
            m = at(s * 0.68, 1.02, -0.06, 0, 0, 90)
            p.lathe("frame", m @ at(0, e * 0.465, 0), [(0.46, -0.028), (0.560, -0.028), (0.566, -0.022), (0.566, 0.022), (0.560, 0.028), (0.46, 0.028)], 60)
            for j in range(20):
                a = (j + 0.5) * math.tau / 20
                nut(p, m @ at(0.535 * math.cos(a), e * 0.465 + 0.028 * e, 0.535 * math.sin(a), 0, 0 if e > 0 else 180), 0.013)
            pierced(p, "frame", at(s * 0.68 + e * 0.30, 0, -0.06, 90), [(-0.36, 0.34), (0.36, 0.34), (0.30, 0.66), (-0.30, 0.66)], [], 0.024, 0.004)
        p.lathe("steel", at(s * 1.20, 1.02, -0.06, 0, 0, -90 * s), [(0, 0.030), (0.19, 0.030), (0.19, 0.052), (0.145, 0.055), (0.140, 0.075), (0, 0.075)], 30)
    mark(p, at(0, 0.62, 0.462), "pumpmaker", 0.20)
    for k in range(5):
        for s in (-1, 1):
            nut(p, at(-1.28 + k * 0.64, 0.022, s * 0.44), 0.020)
    p.done()
    p = fire.tanks()
    for y, name in ((0.72, "dt"), (1.86, "tt")):
        mark(p, at(-0.10, y, 0.46), name, 0.30)
        for s in (-1, 1):  # where the ends were welded on, and a lid to get a hand in by
            m = at(s * 1.02, y, -0.02, 0, 0, 90)
            p.lathe("skin_pale", m, [(0.478, -0.012), (0.484, -0.006), (0.485, 0.0), (0.484, 0.006), (0.478, 0.012)], 60)
            m = at(s * 1.30, y, -0.02, 0, 0, -90 * s)
            p.lathe("skin_pale", m, [(0.125, -0.10), (0.125, 0.015), (0.185, 0.015), (0.185, 0.038), (0.10, 0.038)], 32)
            p.lathe("steel", m, [(0.10, 0.040), (0.185, 0.040), (0.185, 0.064), (0.180, 0.068), (0, 0.068)], 32)
            for j in range(10):
                a = (j + 0.5) * math.tau / 10
                nut(p, m @ at(0.160 * math.cos(a), 0.068, 0.160 * math.sin(a)), 0.012)
        p.lathe("steel", at(1.52, 2.60, -0.855, 0, FACE), [(0.085, 0.0), (0.085, 0.010), (0.045, 0.012), (0.036, 0.026)], 24)  # into the wall
        for s in (-1, 1):
            for u in (-1, 1):  # what draws each strap tight
                p.box("steel", at(s * 0.74 + u * 0.045, y + 0.0, 0.52), (0.022, 0.13, 0.05), 0.004)
                nut(p, at(s * 0.74 + u * 0.056, y, 0.525, 0, 0, -90 * u), 0.014)
    mark(p, at(0, 1.126, 0.58), "full", 0.046)
    p.done()
    p = fire.chair()  # what holds the shell up, bolted through it from behind; and the strap for when she turned
    p.pipe("steel", [(0, 0.375, 0.02), (0, 0.375, 0.20), (0, 0.46, 0.265), (0, 0.72, 0.325), (0, 0.90, 0.362)], 0.019, 0.05, 14)
    for y, z, w in ((0.60, 0.295, 0.30), (0.86, 0.350, 0.24)):
        bar(p, "cast_dark", at(0, y, z, 0, -13), (w, 0.070, 0.012), 0.012)
        for s in (-1, 1):
            nut(p, at(s * (w / 2 - 0.03), y, z + 0.006, 0, FACE - 13), 0.009)
    # A roll of rubber over the end of the shell for the neck, and on the back of each a strap to swing it round by.
    p.pipe("rubber", [(-0.146, 1.10, 0.338), (-0.128, 1.176, 0.349), (0.128, 1.176, 0.349), (0.146, 1.10, 0.338)], 0.036, 0.04, 14)
    p.pipe("strap", [(-0.10, 1.075, 0.352), (-0.07, 1.085, 0.392), (0.07, 1.085, 0.392), (0.10, 1.075, 0.352)], 0.010, 0.03, 8)
    p.done()
    strike_desk(), strike_handle()
    p = fire.door()
    for s in (-1, 1):
        m = at(0, 0, s * 0.19, 0 if s > 0 else 180)
        mark(p, m @ at(-0.10, 1.95, 0.02), "magnet", 0.46)
        mark(p, m @ at(0, 0.30, 0.02), "edge", 0.075)
    p.done()
    fire.door_rail().done()
    crew_lock.windlass().name = "FireWindlass"
    fire.drawing().done()


def dressed():
    """The old names of paint, in what was drawn with them, turned to the new."""
    for ob in bpy.data.objects:
        for k, m in enumerate(ob.data.materials if ob.type == "MESH" else ()):
            to = PAINT.get(m.name)
            if to:
                ob.data.materials[k] = bpy.data.materials.get(to) or bpy.data.materials.new(to)


STANDS = {  # what is not drawn where it stands: where one of it does, and where the rest do
    "Hoop": [at(0, 0, z) for z in (5, -25, -20, -15, -5, 0, 10, 15, 20, 25)],
    "HoopBurnt": [at(0, 0, -10)],
    "VesselA": [at(0, 0, z) for z in (5, -25, -10, 20)],
    "VesselB": [at(0, 0, z) for z in (10, -20, 25)],
    "VesselC": [at(0, 0, z) for z in (0, -15, 15)],
    "VesselOpen": [at(0, 0, -5)],
    "Cover": [at(1.19, AXIS, -5 + 0.56, 104)],
    "Link": [at(2.667, 1.873, z, 0, 0, math.degrees(-0.55)) for z in (5, -25, -20, -15, -10, -5, 0, 10, 15, 20, 25)],
    "ColdFeed": [at(0, 0, z) for z in (5, -25, -20, -15, -10, -5, 0, 15, 20, 25)],
    "ColdFeedCut": [at(0, 0, 10)],
    "PlugFore": [at(0, 0, -27.5, 180)], "PlugAft": [at(0, 0, 27.5)], "Beams": [at(0, 0, -32.5)],
    "ColdPump": [at(-5.0, 0, -30, 90)], "Tanks": [at(5.0, 0, 26.4, -90)],
    "FireWindlass": [at(2.0, 0, -3.68, 90), at(2.95, 0, 30.1, 90), at(-3.4, 0, 30.1, -90)],
    "Passage": [WAY], "StrikeDesk": [at(8.4, 0, 0, -90)], "StrikeHandle": [at(8.4, 0, 0, -90) @ at(0, 1.06, 0.40)],
    "WatchChair": [at(7.2, 0.02, -1.4, -90), at(7.2, 0.02, 0.1, -66), at(7.2, 0.02, 1.5, -98)],
    "Drawing": [at(6.85, 1.62, 2.27, 180)],
    "DoorRail": [at(DOOR[0], 0, -37.12)], "FireDoor": [at(DOOR[0] - 2.54, 0, -37.12)],
}
SHUT = ("FireDoor", "DoorRail")  # baked by themselves: they stand in the wheels' room
MOVES = ("Cover", "Link", "StrikeHandle")  # stand another way later on, and then show what cannot be seen of them now


def eyes():
    """Where a head can be: down either walk, under the ring, in the cab, and up the walls on a climber's feet."""
    out = [(x, y, -31.5 + 2.5 * k) for k in range(26) for x, y in ((3.7, 1.5), (4.7, 0.5), (-3.8, 1.5), (0.0, 0.9), (3.4, 5.0), (-3.4, 5.0), (0.0, 6.0), (-4.6, 3.6), (4.7, 2.6))]
    out += [(x, y, z) for x in (5.8, 6.9, 7.9) for z in (-1.8, -0.4, 0.8, 1.9) for y in (1.5, 0.5)]
    out += [(3.9, 1.5, z) for z in (-37.6, -36.0, -34.5, -33.2)] + [(1.45, y, z) for z in (-7.3, -2.8) for y in (1.6, 2.9, 4.2)]
    # Close in round either plug, where one looks between the hoops of it at the works behind.
    out += [(x, y, s * z) for s in (-1, 1) for z in (26.4, 27.6, 28.6, 29.6, 30.6, 31.6) for x, y in ((3.2, 0.7), (3.2, 1.7), (3.3, 3.0), (3.0, 4.4), (-3.2, 0.7), (-3.2, 1.7), (-3.3, 3.0), (-3.0, 4.4))]
    out += [(x, y, z) for z in (-7.0, -5.6, -4.4, -3.2) for x, y in ((2.2, 1.4), (2.4, 2.9), (2.2, 4.4))]  # and at the open lid, before and behind it
    return [(x, -z, y) for x, y, z in out]


def split(ob, name, high):
    """What of `ob` is higher than that becomes a piece of its own: nobody stands near it, and it wants no such fine page."""
    top = bpy.data.objects.new(name, ob.data.copy())
    bpy.context.scene.collection.objects.link(top)
    top.data.name, top.matrix_world = name, ob.matrix_world
    for o, over_ in ((ob, False), (top, True)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median().z > high) != over_], context="FACES")
        bm.to_mesh(o.data)
        bm.free()


def draw(only=()):
    """Every piece, and every one of them set down wherever it stands. What it gives back: the walls, by length, and each piece once."""
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/plant.json").read_text()).items()})
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    pairs = {}
    for k in range(N):
        if not only or k in only:
            pairs[k] = length(k)
            bpy_piece[f"Fit{k}"] = pairs[k][1]
            if 0 < k < N - 1:
                own(k)
    for p, f in pairs.values():
        p.done(), f.done()
    end_wall("Fore", False), end_wall("Aft", True), passage()
    machines()
    hoop(), hoop("HoopBurnt", True), vessel("VesselA", 1), vessel("VesselB", 2), vessel("VesselC", 3), vessel("VesselOpen", 4, True), feed("ColdFeed"), feed("ColdFeedCut", True)
    dressed()
    print("drawn", sum(len(o.data.polygons) for o in bpy.data.objects), "faces", flush=True)
    for name, places in STANDS.items():
        ob = bpy.data.objects[name]
        for i, where in enumerate(places):
            o = ob
            if i:
                o = bpy.data.objects.new(name + "Copy", ob.data)
                bpy.context.scene.collection.objects.link(o)
            o.matrix_world = put @ where @ back
    return pairs, [o for o in bpy.data.objects if o.type == "MESH" and "Copy" not in o.name]


def main(out, only=()):
    pairs, every = draw(only)
    for ob in every:  # weigh the normals before anything is thrown away
        if ob.modifiers:
            bpy.context.view_layer.objects.active = ob
            for o in bpy.data.objects:
                if o != ob and o.data == ob.data:
                    o["of"] = ob.name
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.ops.object.convert(target="MESH")
            for o in bpy.data.objects:
                if o.get("of") == ob.name:
                    o.data = ob.data
    fit.settle_marks(every, [o for o in bpy.data.objects if "Copy" in o.name])
    if not only:
        only_seen([o for o in every if o.name not in (*SHUT, *MOVES)], eyes(), keep=("strip", "sole", "tread", "curtain"), also=[o for o in bpy.data.objects if "Copy" in o.name or o.name in MOVES], near=11.0)
    for k in pairs:
        split(bpy.data.objects[f"Hull{k}"], f"Over{k}", 3.55)
    for name, (size, obs) in PAGES.items():
        obs = [bpy.data.objects[o] for o in obs if o in bpy.data.objects]
        if not obs:
            continue
        wide = lay_out(obs, size, cell=1.6 if name in ("hoops", "ends") else 0.0)
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in obs:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    s["lane"], s["airy"], s["reach"] = [3.62, 0.75], 1, 8.0  # where people walked, and that light comes to it out of the air
    s["bright"] = 1.45  # an eye that has got used to it
    s["lent"] = "door"  # what stands in the next room, and takes its light from there
    s["lit"] = json.dumps([[*(round(v, 4) for v in (*e[0], *e[1])), round(e[2], 3), *e[3:]] for e in fit.LIT])
    s["stands"] = json.dumps({n: [[round(v, 4) for v in (*q.translation, *(c for r in range(3) for c in q.col[r].to_3d()))] for q in places] for n, places in STANDS.items()})
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], [int(k) for k in a[1].split(",")] if len(a) > 1 else ())
