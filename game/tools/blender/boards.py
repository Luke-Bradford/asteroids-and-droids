"""What is fixed to the ship and worked by hand in the first hours: the gas pilot, the ring drive's panel, and the smaller things.

blender --background --factory-startup --python tools/blender/boards.py -- <work.blend>
Made as tools/blender/mills.py is, and with its tools. Each piece keeps the name and the origin of the older one in stations.py, mill_props.py,
sled.py, intake.py, crew_lock.py or rock_side.py, and halls/mill_hall.gd puts it in that one's place. Where a thing is held, plugged or stood in is
the game's and must not move: mill/mill_map.gd, mill/mill_pilot.gd.
How they are made: covers are folded sheet with a gap of 4 mm between them and the dark frame seen through it. What takes a load is cast, with the
line where its mould parted. Bolts are the size bolts are: 13 mm over the flats on a cover, 17 or 19 on a frame, 24 on a foot.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import Raw, mark, quilt  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, bezel, broken, loft, moved, pierced, rounded, shell, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "pilot": (4096, ["Pilot"]),
    "drive": (4096, ["Drive"]),
    "cold": (4096, ["ColdWall"]),
    "small": (4096, ["Post", "PanelLid", "Lever", "Stand", "Socket", "SocketRing", "SlotRing", "SocketCap", "Sight", "FlaskStand", "Windlass", "Wheel", "PalmMaw", "PalmGive", "SignMetal", "SignCopper", "SignChips", "SignResin"]),
    "out": (2048, ["Rig", "LinePlate"]),
}
OUTSIDE = ["out"]  # pages lit as the ship's outside is: by the planet's face, where the sun does not come
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
SHEET = 2048  # how high the sheet of marks is, in dots
SPIN = random.Random(7)  # how each bolt was left
M8, M10, M12, M16, M20 = 0.013, 0.017, 0.019, 0.024, 0.030  # over the flats of the head


# --- what they share ----------------------------------------------------------------------------------------

def head(p, w, flats=M8, mat="steel", gone=0.03):
    """The head of a bolt, standing along y, as tall as real ones are and turned as it was left. A few have been lost, and there is the hole."""
    r = flats / 1.732
    if SPIN.random() < gone:
        return p.lathe("shadow", w, [(flats * 0.33, 0.0004), (0, 0.0004)], 9)
    if SPIN.random() < gone:  # put back with what there was: a round one with a hole for a key
        p.lathe("cast_dark", w, [(r * 0.86, 0), (r * 0.86, flats * 0.66), (r * 0.78, flats * 0.72), (r * 0.46, flats * 0.72), (r * 0.46, flats * 0.40), (0, flats * 0.40)], 14)
        return None
    p.lathe(mat, w @ at(yaw=SPIN.uniform(0, 60)), [(r, 0), (r, flats * 0.54), (r - 0.0011, flats * 0.54 + 0.0011), (0, flats * 0.54 + 0.0011)], 6)


def heads(p, w, spots, flats=M8, gone=0.03, mat="steel"):
    for x, y in spots:
        head(p, w @ at(x, y, 0, 0, FACE), flats, mat, gone)


def foot(p, w, flats=M16):
    """A bolt that holds something to the deck: on a washer, with the end of its stud showing."""
    r = flats / 1.732
    p.lathe("steel", w, [(flats, 0), (flats, 0.0035), (0, 0.0035)], 16)
    p.lathe("steel", w @ at(yaw=SPIN.uniform(0, 60)), [(r, 0.0035), (r, flats * 0.85), (r - 0.0014, flats * 0.90), (flats * 0.33, flats * 0.90), (flats * 0.33, flats * 1.25), (0, flats * 1.28)], 6)


def round_(x0, x1, y0, y1, inset=0.017, every=0.15, clear=()):
    """Where bolts go round a cover: `inset` in from its edge and about `every` apart, but none in any of `clear` (x0, x1, y0, y1)."""
    a, b, c, d = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    n, m = max(1, round((b - a) / every)), max(1, round((d - c) / every))
    out = [(a + (b - a) * k / n, y) for k in range(n + 1) for y in (c, d)] + [(x, c + (d - c) * k / m) for k in range(1, m) for x in (a, b)]
    return [(x, y) for x, y in out if not any(u0 < x < u1 and v0 < y < v1 for u0, u1, v0, v1 in clear)]


def cover(p, mat, w, line, holes=(), deep=0.020):
    """A sheet folded back all round, and round every hole in it. Its face is at 0."""
    pierced(p, mat, w @ at(0, 0, -deep / 2), line, holes, deep, 0.003)


def lining(p, mat, w, size, deep, wall=0.008, front=-0.002):
    """The four sides of a hole, `size` (wide, high, corner) inside, going `deep` back from `front`."""
    a, b, r = size
    out = (a + wall * 2, b + wall * 2, r + wall)
    loft(p, mat, w, [(*out, -deep), (*out, front), (a, b, r, front), (a, b, r, -deep)], loop=True, n=5)


def folded(p, mat, w, size, deep, corner=0.006):
    """A box of sheet with its face `deep` out from where it stands."""
    a, b = size
    loft(p, mat, w, [(a, b, corner, 0), (a, b, corner, deep - 0.003), (a - 0.0018, b - 0.0018, corner, deep - 0.0009), (a - 0.006, b - 0.006, corner, deep)], n=2)


def word(p, w, name, mm, turn=0.0):
    """One line of letters whose capitals stand `mm` high."""
    dots = (fit.MARKS[name][3] - fit.MARKS[name][1]) * SHEET
    mark(p, w, name, mm / 1000 * dots / (dots - 16), turn)


def slots(p, w, wide, high, n, mat, near=True):
    """Louvres pressed out of the sheet itself: a row of lips, each over a dark slot."""
    d = high / n
    for k in range(n):
        y = high / 2 - (k + 0.5) * d
        p.box("shadow", w @ at(0, y - d * 0.12, 0.0004), (wide - 0.012, d * 0.34, 0.0008), 0)
        across = (0.0, 0.005, 0.012, 0.022) if near else (0.0, 0.015)  # a lip rises out of the sheet at each end of it
        much = (0.0, 0.50, 0.86, 1.0) if near else (0.0, 1.0)
        ends = [*((-wide / 2 + a, m) for a, m in zip(across, much)), *((wide / 2 - a, m) for a, m in zip(across[::-1], much[::-1]))]
        belly = ((0.44, 0.0, 0.0), (0.37, 0.0, 0.0022), (0.24, 0.0, 0.0060), (0.11, 0.0, 0.0084), (0.03, 0.0, 0.0090), (0.03, 0.0, 0.0078))
        skin(p, mat, [[w @ Vector((x, y + d * (0.44 - (0.44 - u) * (0.80 + 0.20 * much)), max(v * much, 0.0002 * (5 - m)))) for m, (u, _, v) in enumerate(belly)] for x, much in ends])


def conduit(p, points, r=0.020, bend=0.10, mat="alu", glands=(True, True), clips=()):
    """What a lead runs in: a tube, and at each end the hexagon that holds it, 46 mm over the flats for a tube of 40."""
    pts = [Vector(q) for q in points]
    p.pipe(mat, [q for a, b in zip(pts, pts[1:]) for q in (a, a.lerp(b, 0.30), a.lerp(b, 0.64))] + pts[-1:], r, bend, 16)  # cut across, or a clip hides the middle of it and the whole length is taken for unseen
    for on, a, b in ((glands[0], pts[0], pts[1]), (glands[1], pts[-1], pts[-2])):
        if on:
            w, h = aim(a, a + (b - a).normalized() * 0.002) @ at(0, -0.001, 0, SPIN.uniform(0, 60)), r * 1.15 * 1.1547
            p.lathe("steel", w, [(0, 0), (h, 0), (h, r * 0.62), (h - 0.0015, r * 0.70), (0, r * 0.70)], 6)
            p.lathe("steel", w, [(r * 1.12, r * 0.6), (r * 1.12, r * 1.25), (r, r * 1.32)], 16)
    for c, way, out in clips:  # a saddle over it, and a screw each side
        w = aim(Vector(c), Vector(c) + Vector(way) * 0.01)
        p.lathe("steel", w, [(r - 0.001, -0.010), (r + 0.0025, -0.010), (r + 0.0025, 0.010), (r - 0.001, 0.010)], 16)
        side, out = Vector(way).cross(Vector(out)).normalized(), Vector(out).normalized()
        for s in (-1, 1):
            c1 = Vector(c) - out * (r - 0.0015) + side * s * (r + 0.010)
            q = aim(c1, c1 + out)
            q.translation = c1
            p.box("steel", q, (0.020, 0.003, 0.020), 0)
            head(p, q @ at(0, 0.0015, 0), 0.010)


def palm(p, w, name):
    """Struck with a fist, or with an elbow when both hands are full: that is why it is three times as big as it need be. A pressed disc on a rubber
    bellows with the switch sealed in behind it, and a cheek each side so that nothing falls against it. Its face is 124 mm and stands 42 out."""
    shell(p, "hand_dark", w @ at(0, 0, 0.002), (0.200, 0.200, 0.004), 0.008, 0.001)
    heads(p, w @ at(0, 0, 0.004), [(sx * 0.0895, sy * 0.0895) for sx in (-1, 1) for sy in (-1, 1)], M8, 0)
    c = w @ at(0, 0, 0, 0, FACE)
    p.lathe("rubber", c, [(0.0530, 0.003), (0.0530, 0.007), (0.0470, 0.0115), (0.0515, 0.016), (0.0515, 0.0185), (0.0465, 0.0225), (0.0515, 0.0265), (0.0515, 0.029), (0.0470, 0.034), (0, 0.034)], 40)
    p.lathe("tag_red", c, [(0, 0.034), (0.0590, 0.034), (0.0595, 0.0325), (0.0612, 0.0325), (0.0620, 0.0345), (0.0620, 0.0392), (0.0608, 0.0412), (0.0588, 0.0420), (0, 0.0420)], 56)
    for s in (-1, 1):
        rings = []
        for y, out, z in ((-0.075, 0.0036, 0.036), (-0.0735, 0.0034, 0.041), (-0.055, 0.0002, 0.049), (0.055, 0.0002, 0.049), (0.0735, 0.0034, 0.041), (0.075, 0.0036, 0.036)):
            x = s * (0.0745 + out)
            rings.append([w @ Vector((x + s * a, y, b)) for a, b in ((0, 0.003), (0.005, 0.003), (0.005, z - 0.001), (0.004, z), (0.001, z), (0, z - 0.001))])
        skin(p, "hand_dark", rings)
        for a in (-0.0016, 0.0066):  # its weld
            p.pipe("hand_dark", [w @ Vector((s * (0.0745 + a), y, 0.0045)) for y in (-0.070, 0.070)], 0.0022, 0, 6)
    word(p, w @ at(0, 0.0865, 0.004), name, 12)
    word(p, w @ at(0, 0.0705, 0.004), "onoff", 9)
    # Its red has gone through to steel where the heel of a hand comes down, low and to the right.
    n, off, down = {"burner": (1, 10, -9), "coldfeed": (2, 14, -6), "reclaim": (3, 5, -14), "bed": (4, 13, 3)}[name]
    oval = [(q(a) * (0.0315 * math.cos(a) + 0.0080 * math.sin(a)) + off / 1000 - 0.001, q(a) * (0.0385 * math.sin(a) - 0.0060 * math.cos(a)) + down / 1000 + 0.001) for q in (lambda a: 1 + 0.05 * math.sin(3 * a + n) + 0.035 * math.sin(7 * a + n * 2) + 0.02 * math.sin(13 * a + 2),) for a in [k * math.tau / 56 for k in range(56)]]
    skin(p, "dull", [[w @ Vector((x, y, z)) for x, y in oval] for z in (0.0416, 0.0422)])
    mark(p, w @ at(0, 0, 0.0422), f"palm{n}", 0.114, lift=0.0006)
    mark(p, w @ at(0.010, -0.0640, 0.004), "grease3", 0.066, lift=0.0008)


# --- the gas pilot --------------------------------------------------------------------------------------------

PX, PZ, FRONT = 0.70, -1.05, -0.45  # as mill/mill_pilot.gd has it
MOUTHS, MOUTH_AT, MOUTH = (0.36, 1.04), 0.76, 0.370
SLIT = (0.70, 2.16, 0.20, 1.62)
DISH = (0.27, 0.215, -0.40)


def collar(p, w):
    """A mouth. A cast ring bolted through the cover: a slot each side for the canister's lugs, and an arc cast in it with what each end of it means. Then
    spring fingers that close on whatever is pushed in, and behind them the bore: scale, and four rails run bright by a hundred years of canisters."""
    line, edge = rounded(MOUTH, MOUTH, 0.115), MOUTH / 2
    notch = lambda s: [(s * edge, -s * 0.020), (s * (edge + 0.013), -s * 0.020), (s * (edge + 0.013), s * 0.020), (s * edge, s * 0.020)]  # noqa: E731
    pierced(p, "cast_dark", w @ at(0, 0, 0.007), rounded(0.445, 0.445, 0.150, 10), [line[:16] + notch(-1) + line[16:] + notch(1)], 0.014, 0.0045)
    pierced(p, "cast_dark", w @ at(0, 0, 0.0065), rounded(0.4466, 0.4466, 0.151, 10), [rounded(0.43, 0.43, 0.14, 10)], 0.0014, 0)  # where its mould parted
    n = 0.1985
    heads(p, w @ at(0, 0, 0.014), [(-n, 0.095), (-n, -0.095), (n, -0.095), (0.095, -n), (-0.095, -n), (-0.095, n), (n, 0.095), (0.095, n)], M10, 0)
    arc = [(x, y) for x, y in rounded(0.434, 0.434, 0.145, 10)[:11]]
    arc = [(arc[0][0], 0.030), *arc, (0.030, arc[-1][1])]
    p.pipe("cast_dark", [w @ Vector((x, y, 0.0143)) for x, y in arc], 0.0019, 0.0, 6)
    p.slab("cast_dark", w @ at(0.217, 0.024, 0.0150), [(-0.0065, 0.006), (0.0065, 0.006), (0, -0.009)], 0.0034, 0)
    word(p, w @ at(0, 0.2030, 0.0140), "open", 8)
    word(p, w @ at(0.2085, 0, 0.0140, 0, 0, -90), "locked", 8)
    lining(p, "cast_dark", w, (0.376, 0.376, 0.118), 0.496, 0.014)
    q = w @ at(0, 0, -0.490, 0, FACE)  # what it goes home against: a hot plate, four holes for the coolant, and the nose that opens its valve
    p.lathe("cast_dark", q, [(0.183, -0.004), (0.183, 0.0), (0.150, 0.0), (0.146, 0.004), (0.060, 0.004), (0.056, 0.010), (0.034, 0.010)], 36)
    p.lathe("steel", q, [(0.034, 0.008), (0.034, 0.018), (0.022, 0.021), (0.022, 0.040), (0.018, 0.045), (0.010, 0.045), (0.010, 0.020), (0, 0.020)], 24)
    p.box("shadow", w @ at(0, 0, -0.4985), (0.380, 0.380, 0.003), 0)
    for k in range(4):
        p.lathe("shadow", q @ at(0, 0, 0, k * 90 + 45) @ at(0.112, 0.0045, 0), [(0.017, 0), (0, 0)], 14)
        d = w @ at(0, 0, 0, 0, 0, k * 90 + 45)
        p.box("steel", d @ at(0.1800, 0, -0.262), (0.012, 0.024, 0.440), 0.002)
        p.box("cast_dark", d @ at(0.2000, 0, -0.262), (0.034, 0.010, 0.440), 0)
    ring, many = rounded(MOUTH, MOUTH, 0.115, 12), 24
    long = [(Vector(b) - Vector(a)).length for a, b in zip(ring, ring[1:] + ring[:1])]
    for k in range(many):
        go, i = (k + 0.5) / many * sum(long), 0
        while go > long[i]:
            go, i = go - long[i], i + 1
        a, b = Vector(ring[i]), Vector(ring[(i + 1) % len(ring)])
        t = (b - a).normalized()
        c, inn = a + t * go, Vector((-t.y, t.x))
        rows = []
        for into, z, half in ((0.0005, -0.002, 0.0205), (0.0040, -0.012, 0.0205), (0.0180, -0.034, 0.0190), (0.0290, -0.050, 0.0175), (0.0315, -0.058, 0.0165), (0.0290, -0.068, 0.0155)):
            m = c + inn * into
            rows.append([w @ Vector((m.x + t.x * s * half - inn.x * d, m.y + t.y * s * half - inn.y * d, z - d * 0.4)) for s, d in ((-1, 0), (1, 0), (1, 0.0011), (-1, 0.0011))])
        skin(p, "steel", rows)


def kneel(a):
    """How far a hole worn by a knee strays from an oval."""
    return 1 + 0.12 * math.sin(2 * a + 1) + 0.09 * math.sin(5 * a + 2) + 0.06 * math.sin(9 * a - 1) + 0.05 * math.sin(16 * a)


def back(p, coat):
    """What nobody was meant to look at, and so where it says how it works. It breathes: a filter as big as a door, black with ore, its last four changes written
    beside it. What comes out of the cells is made into current people can use in the cabinet under that, and goes down into the deck in three conduits. What
    must be let off now and then goes up the outside of the pillar in a pipe as thick as a finger, and out over everybody's heads."""
    z, half = -1.75, 0.770
    w = at(PX, 0, z, 180)  # its x runs the other way
    y0, y1, y2 = 0.128, 1.400, 2.925
    m = 0.190  # where the cabinet's door stops and the plate the conduits come out of begins
    gap = 0.002
    for a, b, c, d in ((-half, half, y1, y1), (m, m, y0, y1)):
        p.box("shadow", w @ at((a + b) / 2, (c + d) / 2, 0.0006), (b - a + 0.02 * (a == b), d - c + 0.02 * (c == d), 0.001), 0)
    f = w @ at(0, 0, 0.018)
    # The cabinet: one door on two hinges, that lets its warmth out at the top and draws at the foot.
    cover(p, coat, f, [(-half, y0), (m - gap, y0), (m - gap, y1 - gap), (-half, y1 - gap)], deep=0.018)
    mid = (-half + m) / 2
    slots(p, f @ at(mid, 0.262), 0.66, 0.170, 7, coat)
    slots(p, f @ at(mid, 1.268), 0.66, 0.146, 6, coat)
    for y in (0.40, 1.12):
        p.lathe("steel", f @ at(-half - 0.002, y, 0.007), [(0, -0.050), (0.0085, -0.050), (0.0085, -0.017), (0.0078, -0.017), (0.0078, -0.016), (0.0085, -0.016), (0.0085, 0.016), (0.0078, 0.016), (0.0078, 0.017), (0.0085, 0.017), (0.0085, 0.050), (0, 0.050)], 14)
        p.box("steel", f @ at(-half + 0.032, y, 0.0015), (0.052, 0.090, 0.003), 0.001)
        heads(p, f @ at(0, 0, 0.003), [(-half + 0.042, y - 0.030), (-half + 0.042, y + 0.030)], gone=0)
    c = f @ at(m - 0.066, 0.775)  # a lever that lies in a dish, and the bright place round it
    shell(p, "steel", c @ at(0, 0, 0.0015), (0.058, 0.190, 0.003), 0.010, 0.001)
    p.slab("hand_dark", c @ at(0, 0.004, 0.010), [(-0.010, -0.068), (0.010, -0.068), (0.013, 0.040), (0.009, 0.062), (-0.009, 0.062), (-0.013, 0.040)], 0.009, 0.0025)
    p.lathe("steel", c @ at(0, 0.044, 0.003, 0, FACE), [(0.0105, 0), (0.0105, 0.0150), (0.0090, 0.0165), (0, 0.0165)], 18)
    mark(p, c @ at(-0.036, -0.036), "grease2", 0.120, 14, 0.0006)
    mark(p, f @ at(mid - 0.02, 0.815), "v900", 0.190, lift=0.0005)
    # Beside it a plate, and out of it what goes to the deck.
    cover(p, coat, f, [(m + gap, y0), (half, y0), (half, y1 - gap), (m + gap, y1 - gap)], deep=0.018)
    heads(p, f, round_(m + gap, half, y0, y1, every=0.30))
    x = (m + half) / 2
    folded(p, "hand_dark", f @ at(x, 1.015), (0.420, 0.270), 0.090)
    heads(p, f @ at(x, 1.015, 0.090), [(sx * 0.194, sy * 0.119) for sx in (-1, 0, 1) for sy in (-1, 1)], gone=0)
    for k, u in enumerate((-0.130, 0.0, 0.130)):
        r = (0.0250, 0.0250, 0.0160)[k]
        c0 = f @ Vector((x + u, 0.878, 0.046))
        p1 = f @ Vector((x + u, 0.004, 0.046))
        clip = [(f @ Vector((x + u, y, 0.046)), (0, 1, 0), (0, 0, -1)) for y in (0.330, 0.640)]
        conduit(p, [c0, p1], r, clips=clip, glands=(True, False))
        for y in (0.330, 0.640):  # each saddle on its own block, for the sheet behind it is a hand's breadth away
            p.box("cast_dark", f @ at(x + u, y, 0.0115), (0.070, 0.030, 0.0235), 0.001)
        p.lathe("steel", at(p1.x, 0, p1.z), [(r + 0.030, 0), (r + 0.030, 0.006), (r + 0.010, 0.009), (r + 0.006, 0.026), (r, 0.028)], 22)
    # What it breathes through. A frame of folded sheet, a mat in pleats, and two bars across that keep it from being drawn in.
    c = f @ at(-0.120, 2.190, -0.012)
    a, b = 1.200, 1.130
    cover(p, coat, f, [(-half, y1 + gap), (half, y1 + gap), (half, y2), (-half, y2)], [moved(rounded(a - 0.050, b - 0.050, 0.008, 2), -0.120, 2.190)], deep=0.018)
    heads(p, f, round_(-half, half, y1, y2, every=0.38, inset=0.021))
    pierced(p, "hand_dark", c @ at(0, 0, 0.032), rounded(a, b, 0.012, 3), [rounded(a - 0.090, b - 0.090, 0.006, 2)], 0.040, 0.003)
    many, wide = 46, a - 0.088
    teeth = [(-wide / 2, -0.020)] + [(-wide / 2 + wide * (k + 0.5 * t) / many + (0.0022 * math.sin(k * 1.7) if t else 0.0), 0.024 + 0.003 * math.sin(k * 0.6) if t else 0.0) for k in range(many) for t in (0, 1)] + [(wide / 2, 0.0), (wide / 2, -0.020)]
    skin(p, "hand_canvas", [[c @ Vector((u, y, v + 0.004)) for u, v in teeth] for y in (-(b - 0.088) / 2, 0.0, (b - 0.088) / 2)])
    for y in (-0.180, 0.180):
        p.box("steel", c @ at(0, y, 0.0420), (a - 0.060, 0.022, 0.0040), 0.001)
    for sx, sy, turn in ((-1, -0.36, 4), (-1, 0.36, -9), (1, -0.36, 2), (1, 0.36, 78)):  # turned across it to hold it, and one nobody turned back
        q = c @ at(sx * (a / 2 - 0.004), sy, 0.052)
        p.lathe("steel", q @ at(0, 0, 0, 0, FACE), [(0.0095, -0.034), (0.0095, 0.0060), (0.0080, 0.0075), (0, 0.0075)], 16)
        p.slab("hand_dark", q @ at(0, 0, 0.004, 0, 0, turn), [(-0.036, -0.008), (0.036, -0.008), (0.040, 0.0), (0.036, 0.008), (-0.036, 0.008), (-0.040, 0.0)], 0.008, 0.002)
    word(p, f @ at(-0.120, 2.835), "airin", 46)
    mark(p, f @ at(0.655, 2.330), "changed", 0.170, 3, 0.0005)
    mark(p, f @ at(-0.120, 2.700), "soot2", 0.700, 180, 0.0004)
    # What is let off: from low on the plate, out, and up the side of the pillar to its top.
    top = 7.06
    way = [(0.560, 1.250, 0.0), (0.560, 1.250, 0.060), (0.560, 2.940, 0.060), (0.300, 3.840, -0.246), (0.300, top, -0.246)]
    way = [f @ Vector(q) for q in way]
    p.pipe("bronze", way, 0.0125, 0.060, 14)
    p.lathe("steel", f @ at(0.560, 1.250, 0, 0, FACE), [(0.028, 0), (0.028, 0.004), (0.022, 0.005), (0.022, 0.020), (0.0125, 0.021)], 6)
    p.lathe("bronze", at(way[-1].x, top, way[-1].z), [(0.0125, -0.02), (0.0190, -0.012), (0.0190, 0.030), (0.0150, 0.034), (0.0150, 0.005), (0, 0.005)], 18)
    tall = at(PX, 0, PZ - 0.360, 180)  # the pillar's back, higher up
    for y, base in ((1.95, f), (2.75, f), (4.35, tall), (5.25, tall), (6.00, tall), (6.75, tall)):
        u = 0.560 if base is f else 0.300
        far = (base.inverted() @ (f @ Vector((u, y, 0.060 if base is f else -0.246)))).z
        p.box("steel", base @ at(u, y, far / 2), (0.018, 0.016, max(0.004, far - 0.020)), 0.001)
        p.lathe("steel", base @ at(u, y, far), [(0.0123, -0.011), (0.0155, -0.011), (0.0155, 0.011), (0.0123, 0.011)], 14)
        p.box("steel", base @ at(u, y, 0.0015), (0.060, 0.026, 0.003), 0.0008)
        heads(p, base @ at(u, y, 0.003), [(-0.022, 0), (0.022, 0)], gone=0)


def chimney(p, coat):
    """The pillar above a man's reach: sheet, two lengths to a side, each with beads rolled in it so that it does not drum, and lapped at the corners."""
    for turn, wide, out in ((90, 0.72, 0.430), (-90, 0.72, 0.430), (180, 0.86, 0.360)):
        c = at(PX, 0, PZ) @ at(yaw=turn) @ at(0, 0, out)
        for a, b in ((4.040, 5.560), (5.640, 7.060)):
            u = wide / 2 - 0.012
            cover(p, coat, c @ at(0, 0, 0.006), [(-u, a), (u, a), (u, b), (-u, b)], deep=0.006)
            heads(p, c @ at(0, 0, 0.006), round_(-u, u, a, b, every=0.34), 0.010, gone=0.05)
            n = 4
            for k in range(n):
                y = a + (b - a) * (k + 0.5) / n
                if turn == 180:  # clear of the pipe that goes up it
                    x0, x1 = -u + 0.075, 0.300 - 0.075 - 0.0
                    x0, x1 = min(x0, x1), max(x0, x1)
                else:
                    x0, x1 = -u + 0.075, u - 0.075
                skin(p, coat, [[c @ Vector((x, y + v * much, 0.0058 + h * much)) for v, h in ((-0.022, 0), (-0.012, 0.0052), (0, 0.0074), (0.012, 0.0052), (0.022, 0), (0, -0.002))] for x, much in ((x0, 0.05), (x0 + 0.030, 1), (x1 - 0.030, 1), (x1, 0.05))])


def pilot():
    """It is olive, and clean about the spout, because people drank from it. A dark frame with five covers screwed on: one down each side of the slit, one
    over it, one with the two mouths in it, and one at the foot. Up behind it the pillar goes on to the roof, as it did."""
    p, coat = Raw("Pilot"), "coat_olive"
    w = at(0, 0, FRONT)
    half = 0.78
    mouths = [moved(rounded(0.404, 0.404, 0.13), x, MOUTH_AT) for x in MOUTHS]
    slit = moved(rounded(0.254, 1.674, 0.010), *SLIT[:2])
    nook = (0.27, 0.312)  # where the tray stands
    recess = moved(rounded(0.440, 0.280, 0.020), *nook)
    # The body. Its frame shows only in the gaps; past that it is the same paint.
    line = lambda d: [(PX - half + d, 0.0), (PX + half - d, 0.0), (PX + half - d, 2.94), (PX + 0.46 - d, 3.30), (PX - 0.46 + d, 3.30), (PX - half + d, 2.94)]  # noqa: E731
    holes = [*mouths, slit, moved(rounded(0.456, 0.296, 0.028), *nook)]
    pierced(p, coat, w @ at(0, 0, -0.264), line(0.010), holes, 0.472, 0.003)
    # The covers.
    y0, y1, y2 = 0.124, 0.478, 1.086  # the foot, and where one stops and the next begins
    gap = 0.002
    x0, x1, x2, x3 = PX - half, 0.530, 0.870, PX + half
    for a, b, c, d in ((x0, x3, y1, y1), (x0, x3, y2, y2), (x1, x1, y2, 3.29), (x2, x2, y2, 3.29)):  # dark, behind each gap
        p.box("shadow", w @ at((a + b) / 2, (c + d) / 2, -0.024), (b - a + 0.03 * (a == b) - 0.024 * (a != b), d - c + 0.03 * (c == d), 0.006), 0)
    cover(p, coat, w, [(x0, y0), (x3, y0), (x3, y1 - gap), (x0, y1 - gap)], [recess])
    cover(p, coat, w, [(x0, y1 + gap), (x3, y1 + gap), (x3, y2 - gap), (x0, y2 - gap)], mouths)
    cover(p, coat, w, [(x0, y2 + gap), (x1 - gap, y2 + gap), (x1 - gap, 3.30), (PX - 0.46, 3.30), (x0, 2.94)])
    cover(p, coat, w, [(x1 + gap, y2 + gap), (x2 - gap, y2 + gap), (x2 - gap, 3.30), (x1 + gap, 3.30)], [slit])
    cover(p, coat, w, [(x2 + gap, y2 + gap), (x3, y2 + gap), (x3, 2.94), (PX + 0.46, 3.30), (x2 + gap, 3.30)])
    heads(p, w, round_(x0, x3, y0, y1, clear=[(0.03, 0.51, 0.13, 0.47), (0.71, 1.41, 0.15, 0.43)]))
    heads(p, w, round_(x0, x3, y1, y2, clear=[(0.10, 0.62, 0.49, 0.52), (0.78, 1.30, 0.49, 0.52)]))
    heads(p, w, round_(x0, x1, y2, 2.92, clear=[(0.0, 0.1, 1.0, 1.28)]))
    heads(p, w, round_(x2, x3, y2, 2.92, clear=[(1.07, 1.29, 1.08, 1.32)]))
    heads(p, w, [(x, y) for x in (x1 + 0.0125, x2 - 0.0125) for y in (1.12, 3.10, 3.28)] + [(0.70, 1.12), (0.70, 3.28)])
    # Behind and above: down each side two covers more, then the pillar, drawing in over a man's reach.
    u = up(PX, 0, PZ)
    loft(p, coat, u, [(1.54, 0.80, 0.02, 0.0, 0, 0.30), (1.54, 0.80, 0.02, 2.95, 0, 0.30), (0.90, 0.75, 0.02, 3.86, 0, 0.0), (0.86, 0.72, 0.02, 4.02, 0, 0.0), (0.86, 0.72, 0.02, 7.18, 0, 0.0), (0.66, 0.66, 0.16, 7.58, 0, 0.0)], n=3)
    p.slab(coat, at(PX, 0, 0, 90), [(0.47, 3.0), (0.47, 3.28), (0.74, 3.84), (1.2, 3.84), (1.2, 3.0)], 0.90, 0.006)
    for y, a, b in ((3.90, 1.00, 0.86), (5.60, 0.94, 0.80), (7.10, 0.94, 0.80)):
        for t in (-1, 1):  # two lengths of duct, flange to flange, and the bolts through both
            loft(p, "cast_dark", up(PX, y, PZ), [(a, b, 0.012, t * 0.001), (a, b, 0.012, t * 0.011)][::t], n=2)
        for k in range(4):
            for t in (-1, 1):
                for m, n in ((t * (a / 2 - 0.028), (k / 3 - 0.5) * (b - 0.07)), ((k / 3 - 0.5) * (a - 0.07), t * (b / 2 - 0.028))):
                    p.lathe("steel", up(PX + m, y, PZ + n) @ at(pitch=FACE), [(0, -0.024), (0.0139, -0.024), (0.0139, 0.024), (0, 0.024)], 6)
    for k, y in enumerate((4.75, 6.40)):  # the warmth shows here
        c = at(PX, y, PZ + 0.360)
        slots(p, c, 0.42, 1.05, 12, coat, near=False)
        mark(p, c @ at(0, 0.70, 0), f"soot{k + 1}", 0.36)
    for s in (-1, 1):
        c = at(PX + s * (half - 0.010), 0, 0, s * 90)
        for a, b in ((y0, 1.52), (1.524, 2.93)):
            for z0, z1 in ((0.474, 1.10), (1.104, 1.74)):
                u0, u1 = sorted((z0 * s, z1 * s))
                cover(p, coat, c @ at(0, 0, 0.010), [(u0, a), (u1, a), (u1, b), (u0, b)], deep=0.010)
                heads(p, c @ at(0, 0, 0.010), round_(u0, u1, a, b, every=0.42))
    # The toe, scuffed, and the mat they knelt on, worn through to the deck in two places by knees.
    p.slab("hand_dark", at(PX, 0, 0, 90), [(0.362, 0.0), (0.362, 0.034), (0.368, 0.040), (0.446, 0.114), (0.446, 0.122), (1.752, 0.122), (1.752, 0.0)], 1.62, 0.002)
    for x, n in ((0.42, "toes1"), (1.02, "toes2")):
        mark(p, at(x, 0.0785, -0.4078, 0, -43.5), n, 0.090)
    mat = at(PX, 0, FRONT + 0.50, 0, -90)
    hole = [(0.17 + kneel(a) * 0.050 * math.cos(a), -0.05 + kneel(a) * 0.078 * math.sin(a)) for a in [k * math.tau / 44 for k in range(44)]]
    pierced(p, "hand_rubber", mat @ at(0, 0, 0.0035), rounded(1.30, 0.62, 0.05), [hole], 0.007, 0.0012)
    p.box("shadow", mat @ at(0.17, -0.05, 0.0006), (0.130, 0.190, 0.0006), 0)  # and what has packed down in it
    for k in range(27):  # ribbed, and the ribs gone first
        y = (k - 13) * 0.0222
        spans, x0 = [], -0.632
        for cx in (-0.17, 0.17):
            m = 1 - ((y + 0.04) / (0.150 if cx > 0 else 0.128)) ** 2
            if m > 0:
                e = (0.118 if cx > 0 else 0.092) * math.sqrt(m) * SPIN.uniform(0.90, 1.12)
                spans, x0 = [*spans, (x0, cx - e)], cx + e
        for u, v in (*spans, (x0, 0.632)):
            skin(p, "hand_rubber", [[mat @ Vector((x, y + b, 0.0068 + c * much)) for b, c in ((-0.0060, 0), (0.0060, 0), (0.0040, 0.0030), (-0.0040, 0.0030))] for x, much in ((u, 0.05), (u + 0.028, 1), (v - 0.028, 1), (v, 0.05))])
    # The mouths.
    for k, x in enumerate(MOUTHS):
        c = at(x, MOUTH_AT, FRONT)
        collar(p, c)
        mark(p, c @ at(-0.005, 0.2590, 0), ("stencila", "stencilb")[k], 0.062)
        mark(p, c @ at((0.030, -0.045)[k], (-0.2490, -0.2560)[k], 0), ("rested1", "rested2")[k], (0.050, 0.064)[k], lift=0.0010)  # every one was rested here first, and then lifted in
        mark(p, c @ at((0.022, -0.030)[k], -0.2045, 0.0140), ("edge1", "edge2")[k], 0.030, lift=0.0008)
    # The slit: 6 mm plate. The sooty glass and the stack behind it are the game's.
    c = at(SLIT[0], SLIT[1], FRONT)
    pierced(p, "cast_dark", c @ at(0, 0, 0.003), rounded(0.300, 1.720, 0.012, 3), [rounded(SLIT[2], SLIT[3], 0.008, 3)], 0.006, 0.0015)
    heads(p, c @ at(0, 0, 0.006), [(s * 0.1265, y) for s in (-1, 1) for y in (-0.72, -0.48, -0.24, 0.0, 0.24, 0.48, 0.72)] + [(s * 0.06, t * 0.835) for s in (-1, 1) for t in (-1, 1)], M10, 0)
    lining(p, "burnt", c, (0.238, 1.658, 0.004), 0.236, 0.008, -0.004)
    p.box("shadow", c @ at(0, 0, -0.240), (0.26, 1.68, 0.010), 0)
    mark(p, at(0.70, 3.150, FRONT), "soot1", 0.250)
    mark(p, at(0.4320, 2.36, FRONT), "heights", 0.80)  # how high it stood on good days
    # Where the tray stands, and the lip the water comes off. The tray is pressed out of one sheet and lies on two bars; the water is clean, the pipe is not.
    x, y, z = DISH
    c = at(nook[0], nook[1], FRONT)
    lining(p, coat, c, (0.440, 0.280, 0.020), 0.260)
    p.box(coat, c @ at(0, 0, -0.262), (0.452, 0.292, 0.006), 0)
    rows = ((0.330, 0.050, -0.0030), (0.346, 0.056, 0.0040), (0.352, 0.058, 0.0375), (0.386, 0.070, 0.0385), (0.390, 0.072, 0.0320), (0.3922, 0.073, 0.0320), (0.3915, 0.073, 0.0405), (0.350, 0.058, 0.0398), (0.343, 0.054, 0.0050), (0.330, 0.050, -0.0015))
    skin(p, "dull", [[at(x, y + h, z) @ Vector((a, 0, -b)) for a, b in rounded(s, s, r, 5)] for s, r, h in rows])
    mark(p, at(x, y - 0.0015, z, 0, -FACE), "dried", 0.318, lift=0.0008)
    for s in (-1, 1):
        p.box("cast_dark", at(x + s * 0.12, y - 0.006, -0.467), (0.030, 0.006, 0.480), 0.001)
        p.slab("cast_dark", at(x + s * 0.12, 0, 0, 90), [(0.450, y - 0.010), (0.250, y - 0.010), (0.250, y - 0.018), (0.450, y - 0.076)], 0.005, 0.001)
        p.box("cast_dark", at(x + s * 0.12, y - 0.0500, FRONT + 0.002), (0.034, 0.066, 0.004), 0.001)
        heads(p, at(x + s * 0.12, 0, FRONT + 0.004), [(-0.010, y - 0.070), (0.010, y - 0.034)], 0.010, 0)
    p.pipe("bronze", [(x, 0.432, FRONT - 0.262), (x, 0.432, z - 0.030), (x, 0.405, z)], 0.0115, 0.03, 14)
    p.lathe("bronze", aim((x, 0.405, z), (x, 0.432, z - 0.030)) @ at(0, -0.020, 0), [(0.0120, 0.016), (0.0150, 0.012), (0.0150, -0.001), (0.0095, -0.001), (0.0095, 0.008)], 14)
    p.lathe("steel", at(x, 0.432, FRONT - 0.259, 0, FACE), [(0.0200, 0), (0.0200, 0.012), (0.0185, 0.0135), (0, 0.0135)], 6)
    mark(p, at(x, 0.345, FRONT - 0.259), "wept1", 0.160)
    mark(p, at(0.612, 0.436, FRONT), "goodwater", 0.036, 2.5)
    # A tin cup, hung by its handle on a hook where whoever knelt there could reach it.
    c = at(0.05, 1.250, FRONT)
    p.pipe("steel", [c @ Vector(q) for q in ((0, 0, -0.02), (0, 0, 0.066), (0, 0.020, 0.074))], 0.0045, 0.010, 8)
    p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.014, 0), (0.014, 0.0025), (0, 0.0025)], 16)
    cup = c @ at(0, -0.0045, 0.0480, 0, 0, 62) @ at(-0.0725, -0.004, 0)  # +x of it is where its handle is
    p.lathe("dull", cup, [(0, -0.045), (0.036, -0.045), (0.040, -0.040), (0.043, 0.042), (0.0455, 0.0445), (0.041, 0.0455), (0.0385, -0.036), (0, -0.038)], 28)
    p.pipe("dull", [cup @ Vector(q) for q in ((0.040, 0.030, 0), (0.0725, 0.030, 0), (0.0725, -0.026, 0), (0.038, -0.028, 0))], 0.0035, 0.016, 8)
    mark(p, c @ at(0.045, -0.085, 0), "elbow", 0.060, 20, 0.0008)
    # Read and thrown on the right; sockets low down, clear of the knees, in a folded box, with a conduit from each down into the foot.
    c = at(1.18, 1.52, FRONT)
    bezel(p, "hand_dark", c, (0.310, 0.205, 0.012), (0.270, 0.165, 0.008), 0.0135, 0.002, n=3)
    p.box("screen", c @ at(0, 0, 0.004), (0.286, 0.181, 0.004), 0)
    palm(p, at(1.18, 1.20, FRONT), "burner")
    c = at(1.06, 0.293, FRONT)
    folded(p, "hand_dark", c, (0.660, 0.236), 0.040)
    heads(p, c @ at(0, 0, 0.040), [(a, b) for a in (-0.313, 0.313) for b in (-0.100, 0.0, 0.100)] + [(a, b) for a in (-0.10, 0.10) for b in (-0.100, 0.100)])
    for k, a in enumerate((0.86, 1.06, 1.26)):
        conduit(p, [(a, 0.176, FRONT + 0.0195), (a, 0.082, FRONT + 0.0195)], 0.014, glands=(True, False))
        p.lathe("steel", at(a, 0.0985, FRONT + 0.0195, 0, 43.5), [(0.0140, 0.0), (0.0270, 0.0), (0.0270, 0.004), (0.0180, 0.008), (0.0140, 0.009)], 18)
        mark(p, at(a, 0.300 - 0.0575, FRONT + 0.040), f"missed{k + 1}", 0.115, lift=0.0008)
    # Coolant, there and back: it warms the canisters. Up out of the deck, and in through the side.
    for k, z in enumerate((-0.60, -0.70)):
        a = PX - half - 0.034
        top = 1.86 + 0.16 * k
        p.pipe("copper" if k else "hand_dark", [(a, 0.0, z), (a, top, z), (PX - half + 0.01, top, z)], 0.017, 0.030, 14)
        p.lathe("steel", at(PX - half, top, z, 0, 0, 90), [(0.032, -0.002), (0.032, 0.006), (0.030, 0.008), (0.017, 0.008)], 6)
        p.lathe("steel", at(a, 0, z), [(0.040, 0), (0.040, 0.008), (0.026, 0.010), (0.024, 0.030), (0.017, 0.030)], 20)
    for y in (0.40, 0.90, 1.40):
        p.box("steel", at(PX - half - 0.026, y, -0.65), (0.052, 0.026, 0.030), 0.002)
        p.box("steel", at(PX - half - 0.053, y, -0.65), (0.004, 0.026, 0.170), 0.001)
        head(p, at(PX - half - 0.055, y, -0.65, 0, 0, 90), M8, gone=0)
    back(p, coat)
    chimney(p, coat)
    # Dirt that ran.
    for a, b, n in ((-0.020, y2 - gap, "wept2"), (0.590, 1.300, "wept3"), (1.290, 1.4175, "wept4")):
        mark(p, at(a, b - 0.11, FRONT), n, 0.22)
    p.done()


# --- the ring drive's panel -------------------------------------------------------------------------------------

def bars(p, mat, x, path, wide, thick):
    """A flat bar bent on its flat: `wide` along x, following (z, y)."""
    rings = []
    for k, (z, y) in enumerate(path):
        a, b = Vector(path[max(0, k - 1)]), Vector(path[min(len(path) - 1, k + 1)])
        d1, d2 = (Vector(path[k]) - a), (b - Vector(path[k]))
        way = ((d1.normalized() if d1.length else d2.normalized()) + (d2.normalized() if d2.length else d1.normalized())).normalized()
        own = d2.normalized() if d2.length else d1.normalized()
        n = Vector((-way.y, way.x)) / max(0.5, abs(way.dot(own)))
        rings.append([Vector((x + s * wide / 2, y + n.y * t * thick / 2, z + n.x * t * thick / 2)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    skin(p, mat, rings)


def drive():
    """What feeds the ring. A tall flat cupboard between two plates that carry the drum's weight down past it. Read from the floor up: the board three
    leads leave from, each with a conduit of its own down into the deck; then what it says, and its switch; and the bay its relay goes in."""
    p, coat = Raw("Drive"), "coat_petrol"
    z = 0.360  # its face
    w = at(0, 0, z)
    half, y0, y1, y2 = 0.826, 0.444, 1.000, 2.046
    loft(p, "hand_dark", up(), [(1.72, 1.23, 0.01, 0.0, 0, 0.335), (1.72, 1.23, 0.01, 0.112, 0, 0.335), (1.70, 1.21, 0.01, 0.120, 0, 0.335)], n=2)
    loft(p, coat, up(), [(1.64, 1.14, 0.01, 0.118, 0, 0.37), (1.64, 1.14, 0.01, 2.10, 0, 0.37), (1.62, 1.11, 0.01, 2.50, 0, 0.385), (1.60, 1.09, 0.01, 2.52, 0, 0.385)], n=2)
    bay = (0.41, 1.60)
    hole = moved(rounded(0.372, 0.432, 0.012, 3), *bay)
    pierced(p, "shadow", at(0, 0, 0.265), [(-half + 0.010, y0 + 0.006), (half - 0.010, y0 + 0.006), (half - 0.010, y2), (-half + 0.010, y2)], [hole], 0.140, 0)
    g = 0.002
    cover(p, coat, w, [(-half, y0), (half, y0), (half, y1 - g), (-half, y1 - g)])
    cover(p, coat, w, [(-half, y1 + g), (0.040 - g, y1 + g), (0.040 - g, y2), (-half, y2)])
    cover(p, coat, w, [(0.040 + g, y1 + g), (half, y1 + g), (half, y2), (0.040 + g, y2)], [hole])
    p.slab(coat, at(0, 0, 0, 90), [(-0.360, y2 + 0.004), (-0.360, y2 + 0.014), (-0.170, 2.330), (0.0, 2.330), (0.0, y2 + 0.004)], half * 2, 0.003)  # nothing can be set down on it
    heads(p, w, round_(-half, half, y0, y1, clear=[(-0.68, 0.68, 0.45, 0.94)]))
    heads(p, w, round_(0.042, half, y1, y2, clear=[(0.2, 0.62, 1.0, 1.05)]))
    # The left one is a door: two hinges, two catches, and what it says about waiting.
    for y in (1.18, 1.86):
        p.lathe("steel", at(-half - 0.002, y, z - 0.002), [(0, -0.040), (0.0075, -0.040), (0.0075, -0.001), (0.0068, 0), (0.0075, 0.001), (0.0075, 0.040), (0, 0.040)], 12)
        p.box(coat, at(-half + 0.020, y, z + 0.0015), (0.040, 0.072, 0.003), 0.0005)
        heads(p, at(-half + 0.026, y, z + 0.003), [(0, -0.022), (0, 0.022)], 0.010, 0)
    for y in (1.10, 1.94):
        q = at(0.010, y, z, 0, FACE)
        p.lathe("steel", q, [(0.0150, 0), (0.0150, 0.003), (0.0130, 0.0045), (0, 0.0045)], 20)
        p.box("shadow", q @ at(0, 0.0046, 0, SPIN.uniform(-20, 20)), (0.0035, 0.0004, 0.0190), 0)
        mark(p, at(0.006, y - 0.012, z), "grease1", 0.080, lift=0.0008)
    # Two plates carry the weight. The right one is cut away where leads go in at its flank.
    for s in (-1, 1):
        line = [(-0.405, 0.0), (-0.405, 2.10), (-0.155, 2.62), (0.95, 2.62), (0.95, 0.0)]
        pierced(p, coat, at(s * 0.896, 0, 0, 90), line, [moved(rounded(0.52, 0.30, 0.040, 4), 0, 0.55)] if s > 0 else [], 0.012, 0.002)
        for a, b in (((0.405, 0.0), (0.405, 2.104)), ((0.405, 2.096), (0.155, 2.624)), ((0.158, 2.620), (-0.95, 2.620))):
            c = aim((s * 0.896, a[1], a[0]), (s * 0.896, b[1], b[0]))
            p.box(coat, c, (0.052, math.dist(a, b), 0.012), 0.002)
        for y in (0.24, 1.10, 1.96):  # and what holds each to the cupboard
            p.box(coat, at(s * 0.855, y, 0.20), (0.072, 0.080, 0.080), 0.003)
            for d in (-0.022, 0.022):
                head(p, at(s * 0.902, y + d, 0.20 - d, 0, 0, -s * 90), M12, gone=0)
        p.box("steel", at(s * 0.896, 0.006, 0.445), (0.110, 0.012, 0.090), 0.001)
        for d in (-0.034, 0.034):
            foot(p, at(s * 0.896 + d, 0.012, 0.462), M16)
    # The board: each lead has its own colour, and the game lights it. Their order is not written down anywhere on it.
    c = at(0, 0.80, z)
    folded(p, "hand_dark", c, (1.300, 0.256), 0.029)
    shell(p, "hand_dark", c @ at(0, 0, 0.0315), (1.324, 0.280, 0.005), 0.008, 0.0012)
    heads(p, c @ at(0, 0, 0.034), [(a, b) for a in (-0.643, -0.225, 0.225, 0.643) for b in (-0.121, 0.121)] + [(-0.643, 0), (0.643, 0)], M8, 0)
    word(p, c @ at(0, 0.100, 0.034), "phasesout", 12)
    for k, x in enumerate((-0.45, 0.0, 0.45)):
        mark(p, c @ at(x, -0.0575, 0.034), f"missed{k + 1}", 0.115, lift=0.0008)
        conduit(p, [(x, 0.674, z + 0.0150), (x, 0.592, z + 0.0150)], 0.0120, glands=(False, True))
    p.box("hand_dark", at(0, 0.556, z + 0.024), (1.130, 0.072, 0.048), 0.002)
    p.box("hand_dark", at(0, 0.556, z + 0.0488), (1.110, 0.056, 0.0016), 0)
    heads(p, at(0, 0.556, z + 0.0496), [(x, 0) for x in (-0.535, -0.18, 0.18, 0.535)], 0.010, 0)
    for x in (-0.50, 0.50):  # hung on two brackets: it opens into the cupboard behind it
        p.slab("hand_dark", at(x, 0, z, 90), [(0.0, 0.520), (0.0, 0.450), (-0.006, 0.450), (-0.046, 0.514), (-0.046, 0.520)], 0.030, 0.0010)
        head(p, at(x, 0.478, z + 0.018, 0, FACE - 32), 0.010, gone=0)
    # What it says, and the switch: a flat bar one can see the place of from across the hall, and holes to lock it by.
    c = at(-0.41, 1.62, z)
    bezel(p, "hand_dark", c, (0.540, 0.400, 0.012), (0.500, 0.360, 0.008), 0.0140, 0.002, n=3)
    p.box("screen", c @ at(0, 0, 0.0035), (0.510, 0.370, 0.004), 0)
    word(p, at(-0.41, 1.932, z), "mill1", 100)
    c = at(-0.545, 1.165, z)
    shell(p, "hand_yellow", c @ at(0, 0, 0.0025), (0.235, 0.235, 0.005), 0.008, 0.0012)
    heads(p, c @ at(0, 0, 0.005), [(sx * 0.100, sy * 0.100) for sx in (-1, 1) for sy in (-1, 1)], M8, 0)
    p.lathe("hand_dark", c @ at(0, 0, 0.005, 0, FACE), [(0.052, 0), (0.052, 0.006), (0.049, 0.008), (0.031, 0.008), (0.030, 0.026), (0, 0.026)], 32)
    h = c  # it is thrown over once, when a man comes to work on it, and not to stop the mill: so it is always at I
    loft(p, "tag_red", h, [(0.026, 0.136, 0.010, 0.0285), (0.028, 0.138, 0.011, 0.0305), (0.028, 0.138, 0.011, 0.0435), (0.0255, 0.1355, 0.010, 0.0455)], n=4)
    p.lathe("steel", h @ at(0, 0, 0.0455, 0, FACE), [(0.0065, 0), (0.0065, 0.0035), (0.0050, 0.0045), (0, 0.0045)], 6)
    mark(p, h @ at(0, 0.018, 0.0455), "edge1", 0.0105, 90, 0.0006)
    word(p, c @ at(-0.086, 0.0, 0.005), "sinkO", 22)
    word(p, c @ at(0.0, 0.086, 0.005), "sinkI", 22)
    ring = lambda x: [(x + 0.0050 * math.cos(-k * math.tau / 12), 0.0050 * math.sin(-k * math.tau / 12)) for k in range(12)]  # noqa: E731
    pierced(p, "steel", c @ at(0.030, -0.085, 0.0080), rounded(0.104, 0.030, 0.004, 3), [ring(x) for x in (-0.030, 0.0, 0.030)], 0.006, 0.0008)
    p.box("shadow", c @ at(0.030, -0.085, 0.0054), (0.090, 0.016, 0.0006), 0)
    mark(p, c @ at(0.055, -0.040, 0.005), "grease2", 0.090, lift=0.0008)
    mark(p, at(-0.545, 1.334, z), "wait7", 0.0245)
    slots(p, at(-0.225, 1.165, z), 0.260, 0.176, 6, coat)
    # The bay. A round seat at the back comes through the middle of the relay; copper above and below, on ceramic; a rail each side to run it in by.
    c = at(*bay, z)
    bezel(p, "hand_dark", c, (0.392, 0.452, 0.012), (0.352, 0.412, 0.006), 0.0100, 0.002, n=3)
    lining(p, "coat_grey", c, (0.356, 0.416, 0.006), 0.128, 0.008)
    p.box("coat_grey", c @ at(0, 0, -0.130), (0.372, 0.432, 0.010), 0)
    q = at(*bay, 0.235, 0, FACE)
    p.lathe("cast_dark", q, [(0.105, 0), (0.105, 0.112), (0.102, 0.120), (0.088, 0.1385), (0.0715, 0.1405), (0.0715, 0.2110), (0.0700, 0.2135), (0.0530, 0.2135), (0.0515, 0.2120), (0.0515, 0.080), (0, 0.080)], 44)
    p.lathe("cast_dark", q, [(0.1056, 0.056), (0.1062, 0.057), (0.1056, 0.058)], 44)
    for s in (-1, 1):
        p.box("steel", c @ at(s * 0.170, 0, -0.070), (0.012, 0.400, 0.018), 0.001)
        for y in (-0.13, 0.13):
            d = c @ at(s * 0.115, y, -0.125)
            p.box("hand_ceramic", d @ at(0, 0, 0.012), (0.066, 0.104, 0.024), 0.003)
            for k in (-1, 0, 1):  # three fingers to a phase, sprung out at the tip
                skin(p, "copper", [[d @ Vector((k * 0.018 + e * 0.0065, u, v + t)) for e, t in ((-1, 0), (1, 0), (1, 0.003), (-1, 0.003))] for u, v in ((-0.040, 0.023), (-0.022, 0.024), (0.010, 0.040), (0.028, 0.041), (0.038, 0.034))])
                head(p, d @ at(k * 0.018, -0.031, 0.0265, 0, FACE), 0.008, gone=0)
    word(p, c @ at(0, 0.176, -0.125), "relay", 14)
    mark(p, at(0.46, 1.3470, z), "rested3", 0.052, lift=0.0008)  # where the last one was rested
    mark(p, at(0.655, 1.50, z), "grease3", 0.13, 40, 0.0008)
    # Two more at its flank, in a plate of their own.
    shell(p, "hand_dark", at(0.8275, 0.55, 0, 90), (0.440, 0.220, 0.015), 0.008, 0.0015)
    heads(p, at(0.835, 0.55, 0, 90), [(sx * 0.200, sy * 0.090) for sx in (-1, 1) for sy in (-1, 1)], M8, 0)
    for d in (-0.12, 0.12):
        conduit(p, [(0.8405, 0.441, d), (0.8405, 0.116, d)], glands=(True, True))
    # What it makes goes back into the mill: three flat bars, a hand apart, up out of its top and away behind on insulators.
    for x in (-0.36, 0.0, 0.36):
        bars(p, "copper", x, [(-0.30, 2.50), (-0.30, 2.62), (-0.32, 2.665), (-0.60, 2.812), (-0.66, 2.825), (-1.02, 2.825)], 0.080, 0.010)
        p.box("cast_dark", at(x, 2.524, -0.30), (0.150, 0.010, 0.090), 0.001)
        for b, y in ((-0.58, 2.795), (-0.86, 2.820)):
            n = (y - 0.02 - 2.52) / 4
            line = [(0.026, 0.0)]
            for k in range(4):
                line += [(0.026, 0.010 + k * n), (0.046, 0.016 + k * n), (0.046, 0.022 + k * n), (0.026, 0.040 + k * n)]
            p.lathe("hand_ceramic", at(x, 2.52, b), [*line, (0.026, y - 2.52), (0, y - 2.52)], 20)
    for x, n in ((-0.35, "toes3"), (0.30, "toes4")):
        mark(p, at(x, 0.058, 0.280), n, 0.090)
    mark(p, at(0.440, 1.032, z), "greased", 0.030, 1.5)  # whoever minded it, by the catch
    for x in (-0.72, 0.72):  # it came in on a hook
        p.lathe("steel", at(x, 2.330, 0.09), [(0.024, 0), (0.024, 0.005), (0.014, 0.007), (0.012, 0.020), (0, 0.022)], 18)
        p.pipe("steel", [(x + 0.021 * math.cos(a), 2.364 + 0.021 * math.sin(a), 0.09) for a in [k * math.tau / 20 for k in range(21)]], 0.0075, 0, 8)
    for a, b, n in ((0.70, y2, "wept2"), (-0.19, 1.420, "wept4"), (-0.725, y1 - g, "wept3")):
        mark(p, at(a, b - 0.11, z), n, 0.22)
    p.done()


# --- the cold windows ---------------------------------------------------------------------------------------------

LEAN = 4.9  # as mill/mill_windows.gd has it, and the next four lines too
SLOPE = math.tan(math.radians(LEAN))
LINES = (-1.0, 0.0, 1.0)
GLASS_AT, GLASS = 1.90, (0.40, 1.30)
GRIP_AT = 0.95


def face(x, y, out=0.0):
    """A place on the front of the wall, which leans back."""
    return at(x, y, 0.02 - (y - 0.60) * SLOPE, 0, -LEAN) @ at(0, 0, out)


def side(p, mat, x, line, wide, bevel=0.003):
    """What has one outline from end to end: `line` in (out, up), `wide` along x."""
    p.slab(mat, at(x, 0, 0, 90), [(-z, y) for z, y in line], wide, bevel)


def cold_back(p, coat):
    """Its other side, against the drum: what the slush came down in. A riser to each bay, lagged, for they ran colder than the hall; a pipe that gathers what
    drains from the three, and one way down into the deck. The third blanket was thrown off to get at the split and nobody tied it on again."""
    turned = SPIN.getstate()  # the bolts of what is drawn after this lie as they did before it
    w = at(0, 0, -0.478, 180)  # its x runs the other way
    for x in (-1.5, -0.5, 0.5, 1.5):
        p.box(coat, w @ at(x, 1.49, 0.006), (0.130, 2.94, 0.012), 0.002)
        heads(p, w @ at(x, 0, 0.012), [(s * 0.044, y) for y in (0.50, 0.90, 1.30, 1.70, 2.10, 2.50, 2.88) for s in (-1, 1)], M12, 0.03)
    for y in (0.36, 2.62):  # an angle from rib to rib, above the blankets and below them
        for x in LINES:
            p.box(coat, w @ at(x, y, 0.004), (0.864, 0.080, 0.008), 0.0015)
            p.box(coat, w @ at(x, y + (0.036 if y > 1 else -0.036), 0.032), (0.864, 0.008, 0.056), 0.0015)
            heads(p, w @ at(x, y, 0.008), [(a, 0) for a in (-0.36, -0.12, 0.12, 0.36)], M10, 0.03)
    for x in LINES:
        p.box(coat, w @ at(x, 1.49, 0.0015), (0.868, 2.20, 0.003), 0)
    foot_, out, r = 0.190, 0.110, 0.045
    for k, x in enumerate(LINES):
        p.pipe("dull", [w @ Vector((x, y, out)) for y in (foot_, 0.9, 1.7, 2.40)] + [w @ Vector((x, 2.76, out)), w @ Vector((x, 2.76, -0.02))], 0.030, 0.070, 18)
        p.lathe("steel", w @ at(x, 2.76, 0, 0, FACE), [(0.066, 0), (0.066, 0.010), (0.044, 0.013), (0.031, 0.020)], 24)
        heads(p, w @ at(x, 2.76, 0.010), [(0.052 * math.cos(a), 0.052 * math.sin(a)) for a in (math.pi * (q + 0.5) / 3 for q in range(6))], M8, 0)
        p.lathe("steel", w @ at(x, foot_, out), [(0.034, 0.030), (0.052, 0.050), (0.052, 0.066), (0.031, 0.072)], 24)
        if k > 0:
            quilt(p, w @ at(0, 0, out), x, 1.49, 0.845, 2.02, 71 + k, tie=0.34, mat=("quilt_old", "quilt_grey")[k - 1], z=0.040, deep=out, fat=0.052, fine=1.2, fallen=None if k == 1 else ("br", 0.34))
        else:  # the bare one: held to the plate, black where it split and white where it wept
            for y in (0.72, 1.40, 2.10):
                p.box("cast_dark", w @ at(x, y, 0.040), (0.060, 0.040, 0.080), 0.002)
                p.box("steel", w @ at(x, y, out + 0.0315), (0.120, 0.036, 0.003), 0.001)
                heads(p, w @ at(x, y, out + 0.033), [(-0.050, 0), (0.050, 0)], M8, 0)
                p.box("steel", w @ at(x - 0.050, y, 0.070), (0.008, 0.008, 0.120), 0)
                p.box("steel", w @ at(x + 0.050, y, 0.070), (0.008, 0.008, 0.120), 0)
            mark(p, w @ at(x + 0.02, 1.05, 0.003), "wept2", 0.46, 180, 0.0005)
            mark(p, w @ at(x - 0.22, 1.86, 0.003), "wept4", 0.40, 180, 0.0005)
            for a in (-0.385, 0.385):  # the pins its blanket hung on
                for y in (0.52, 0.85, 1.17, 1.49, 1.81, 2.13, 2.46):
                    p.lathe("steel", w @ at(x + a, y, 0.003, 0, FACE), [(0.006, 0), (0.006, 0.105), (0, 0.106)], 8)
    # What gathers it, on two feet, shut with a blank at one end; at the other it goes down.
    p.pipe("dull", [w @ Vector(q) for q in ((-1.40, foot_, out), (-0.5, foot_, out), (0.5, foot_, out), (1.42, foot_, out), (1.42, 0.0, out))], r, 0.110, 22)
    p.lathe("steel", w @ at(-1.43, foot_, out, 0, 0, -90), [(0, 0.0), (0.078, 0.0), (0.078, 0.014), (0.076, 0.016), (0.076, 0.018), (0.078, 0.020), (0.078, 0.034), (r, 0.036)], 28)
    p.lathe("steel", at(-1.42, 0, -0.478 - out), [(r + 0.040, 0), (r + 0.040, 0.008), (r + 0.012, 0.011), (r + 0.006, 0.030), (r, 0.032)], 26)
    for x in (-0.72, 0.62):
        p.box("cast_dark", w @ at(x, 0.074, out), (0.060, 0.148, 0.110), 0.004)
        p.box("cast_dark", w @ at(x, 0.006, out), (0.150, 0.012, 0.130), 0.002)
        for s in (-1, 1):
            foot(p, w @ at(x + s * 0.054, 0.012, out), M10)
    # The back of the shoulder: one cover, with its breath let out at the top.
    a, b = 1.604, 2.736
    c = w @ at(0, 0, 0.014)
    cover(p, coat, c, [(a, 0.060), (b, 0.060), (b, 1.270), (a, 1.270)], deep=0.014)
    heads(p, c, round_(a, b, 0.060, 1.270, every=0.29))
    slots(p, c @ at((a + b) / 2, 1.060), 0.62, 0.170, 6, coat)
    SPIN.setstate(turned)


def cold_wall():
    """The foot of a drum carried down to the deck: three bays between four ribs. Slush comes up inside, behind a strip of thick glass in each bay, and
    the hall's damp freezes on the glass as high as the line is cold. What is frozen is drawn by the game. The third line split, and tore its cover open."""
    p, coat = Raw("ColdWall"), "coat_blue"
    lean = lambda y, out=0.0: 0.02 - (y - 0.60) * SLOPE + out  # noqa: E731
    for x in LINES:
        side(p, coat, x, [(0.02, 0.0), (0.02, 0.60), (lean(2.72), 2.72), (-0.47, 2.72), (-0.47, 0.0)], 0.90)
    for x in (-1.5, -0.5, 0.5, 1.5):  # each rib a web and a flange, bolted through
        front, t = [(0.240, 0.0), (0.240, 0.42), (lean(0.62, 0.125), 0.62), (lean(2.62, 0.125), 2.62), (-0.24, 2.98), (-0.47, 2.98)], 0.014
        side(p, coat, x, [*front, (-0.47, 2.98 - t), (-0.24 - t, 2.98 - t), *[(z - t, y) for z, y in reversed(front[:4])]], 0.160, 0.0025)
        side(p, coat, x, [(z - t * 0.8, y) for z, y in front[:4]] + [(-0.25, 2.965), (-0.47, 2.965), (-0.47, 0.0)], 0.092)
        for y in (0.74, 1.06, 1.38, 1.70, 2.02, 2.34, 2.56):
            heads(p, face(x, y, 0.1252), [(-0.060, 0), (0.060, 0)], M12, 0.02)
        p.box("steel", at(x, 0.006, 0.256), (0.190, 0.012, 0.120), 0.001)
        for s in (-1, 1):
            foot(p, at(x + s * 0.066, 0.012, 0.284), M16)
    side(p, "cast_dark", 0, [(0.17, 0.0), (0.17, 0.155), (0.166, 0.163), (0.06, 0.30), (-0.40, 0.30), (-0.40, 0.0)], 3.10)
    side(p, "cast_dark", 0, [(-0.13, 2.60), (-0.13, 2.80), (-0.26, 2.92), (-0.478, 2.92), (-0.478, 2.60)], 3.10)
    for k, x in enumerate(LINES):
        # Where the glass sits: 12 mm of flange on a box, a dark well. Two threads of light run up its edges, and only frost shows them.
        w = face(x, GLASS_AT)
        loft(p, coat, w, [(0.650, 1.530, 0.008, -0.03), (0.650, 1.530, 0.008, 0.079), (0.416, 1.316, 0.008, 0.079), (0.416, 1.316, 0.008, -0.03)], loop=True, n=3)
        pierced(p, "cast_dark", w @ at(0, 0, 0.084), rounded(0.680, 1.560, 0.012, 3), [rounded(*GLASS, 0.010, 3)], 0.012, 0.002)
        heads(p, w @ at(0, 0, 0.090), round_(-0.340, 0.340, -0.780, 0.780, 0.034, 0.150), M10, 0.015)
        p.box("shadow", w @ at(0, 0, 0.0035 if k < 2 else 0.002), (GLASS[0] + 0.02, GLASS[1] + 0.02, 0.006), 0)
        word(p, w @ at(-0.200, -0.700, 0.090), f"line{k + 1}", 16)
        if k < 2:
            for s in (-1, 1):
                p.box("seam", w @ at(s * (GLASS[0] / 2 - 0.004), 0, 0.045), (0.006, GLASS[1] - 0.16, 0.010), 0)
                p.box("hand_dark", w @ at(s * (GLASS[0] / 2 + 0.002), 0, 0.045), (0.008, GLASS[1] - 0.13, 0.022), 0)
            # Which end of the drum it is for: a small pale drum, one end of it filled in.
            q = face(x, 2.692)
            shell(p, "hand_dark", q @ at(0, 0, 0.0015), (0.150, 0.046, 0.003), 0.006, 0.0005)
            shell(p, "skin_case", q @ at(0, 0, 0.0035), (0.120, 0.030, 0.0015), 0.006, 0)
            shell(p, "shadow", q @ at(0.028 if k == 0 else -0.028, 0, 0.0046), (0.056, 0.022, 0.0008), 0.004, 0)
        # Where the grip goes in: two rods, each through a collar of its own.
        g = face(x, GRIP_AT)
        shell(p, "cast_dark", g @ at(0, 0, 0.003), (0.450, 0.210, 0.006), 0.010, 0.0015)
        heads(p, g @ at(0, 0, 0.006), [(a, b) for a in (-0.206, 0.0, 0.206) for b in (-0.086, 0.086)], M8, 0.02)
        for s in (-1, 1):
            c = g @ at(s * 0.115, 0, 0.0, 0, FACE)
            p.lathe("steel", c, [(0.0235, 0.006), (0.0500, 0.006), (0.0500, 0.012), (0.0490, 0.013), (0.0320, 0.013), (0.0320, 0.033), (0.0305, 0.035), (0.0250, 0.035), (0.0235, 0.033)], 28)
            p.lathe("rubber", c, [(0.0236, 0.030), (0.0203, 0.0325), (0.0236, 0.034)], 20)
            p.lathe("shadow", c, [(0.0238, 0.014), (0, 0.014)], 16)
            for d in range(3):
                head(p, c @ at(0, 0.013, 0, d * 120 + 30) @ at(0.0412, 0, 0), 0.010, gone=0)
        mark(p, g @ at(0.0, -0.052, 0.006), f"grease{k + 1}", 0.10, lift=0.0008)
    # The third: its line burst, tore its cover open like a door, and has been empty since.
    w = face(1.0, GLASS_AT)
    low, high, r = w @ Vector((0.02, -0.72, 0.043)), w @ Vector((-0.02, 0.72, 0.041)), 0.036  # in at the foot of the box and out at the head of it
    a, b = w @ Vector((0.02, -0.22, 0.043)), w @ Vector((-0.02, 0.16, 0.041))
    for root, tip, seed, squash in ((low, a, 3, 0.25), (high, b, 8, 0.40)):
        near = root + (tip - root) * 0.55
        p.tube("dull", root, near, r, 24)
        broken(p, "dull", near, tip, r, seed, squash, 0.004)
        way = (tip - root).normalized()
        c = root + way * 0.21  # a saddle still holds what is left of it
        q = aim(c, c + way)
        q.translation = c
        p.lathe("steel", q, [(r + 0.0004, -0.016), (r + 0.0034, -0.016), (r + 0.0034, 0.016), (r + 0.0004, 0.016)], 24)
        for s in (-1, 1):
            g = w @ at(root.x - w.translation.x + s * (r + 0.020), c.y - w.translation.y, 0.007)
            p.box("steel", g, (0.044, 0.032, 0.004), 0.0005)
            head(p, g @ at(s * 0.006, 0, 0.002, 0, FACE), M8, gone=0)
    q = w @ at(0.205, 0, 0.096, 104) @ at(-0.19, 0, 0)
    pierced(p, coat, q @ at(0, 0, 0.0), [(-0.19, -0.63), (0.19, -0.63), (0.19, 0.58), (0.10, 0.63), (-0.12, 0.56), (-0.19, 0.40)], [], 0.003, 0.0008)
    for x0, y0, x1, y1 in ((-0.19, -0.6285, 0.19, -0.6285), (-0.1885, -0.63, -0.1885, 0.40)):  # its folded edge, where it is not torn
        c = aim((x0, y0, -0.009), (x1, y1, -0.009))
        p.box(coat, q @ c, (0.003, math.dist((x0, y0), (x1, y1)), 0.018) if x0 == x1 else (0.003, 0.38, 0.018), 0.0005)
    for y in (-0.40, 0.36):
        p.lathe("steel", w @ at(0.205, y, 0.096), [(0, -0.040), (0.008, -0.040), (0.008, 0.040), (0, 0.040)], 12)
        p.box("steel", w @ at(0.226, y, 0.0915), (0.040, 0.072, 0.003), 0.0005)
        heads(p, w @ at(0.232, y, 0.093), [(0, -0.022), (0, 0.022)], 0.010, 0)
    mark(p, w @ at(0.085, -0.690, 0.090), "shut4", 0.056, 1.5)
    mark(p, w @ at(-0.262, -0.30, 0.090), "melt1", 0.110)
    # The shoulder beside them, with the switch and the sockets.
    x0, x1, z = -2.746, -1.594, 0.095
    m = (x0 + x1) / 2
    side(p, coat, m, [(z - 0.022, 0.0), (z - 0.022, 1.012), (-0.47, 1.012), (-0.47, 0.0)], 1.140)
    side(p, coat, m, [(z, 1.016), (z, 1.022), (z - 0.004, 1.030), (-0.112, 1.298), (-0.120, 1.302), (-0.47, 1.302), (-0.47, 1.016)], 1.152, 0.002)
    side(p, "cast_dark", m, [(0.176, 0.0), (0.176, 0.160), (0.172, 0.168), (0.068, 0.302), (-0.40, 0.302), (-0.40, 0.0)], 1.200)
    c, split = at(0, 0, z), -2.090
    p.box("shadow", c @ at(split, 0.66, -0.021), (0.040, 0.70, 0.003), 0)
    for a, b in ((x0, split - 0.002), (split + 0.002, x1)):
        cover(p, coat, c, [(a, 0.304), (b, 0.304), (b, 1.012), (a, 1.012)])
        heads(p, c, [q for q in round_(a, b, 0.304, 1.012, clear=[(-2.52, -2.18, 0.30, 0.34)])])
    b = at(-2.35, 0.774, z)
    folded(p, "hand_dark", b, (0.440, 0.230), 0.035)
    heads(p, b @ at(0, 0, 0.035), [(s * 0.203, t * 0.098) for s in (-1, 1) for t in (-1, 1)] + [(0, 0.098), (0, -0.098)])
    for k, a in enumerate((-2.45, -2.25)):
        conduit(p, [(a, 0.660, z + 0.0170), (a, 0.226, z + 0.0170)], 0.0130, glands=(True, True), clips=[((a, 0.44, z + 0.0170), (0, 1, 0), (0, 0, 1))])
        mark(p, at(a, 0.78 - 0.0575, z + 0.035), f"missed{k + 1}", 0.115, lift=0.0008)
    palm(p, at(-1.86, 0.78, z), "coldfeed")
    slots(p, at(-1.86, 0.505, z), 0.300, 0.180, 6, coat)
    mark(p, at(-1.90, 1.056, 0.072, 0, -math.degrees(math.atan2(0.208, 0.268))), "edge1", 0.062, 1)
    cold_back(p, coat)
    # What has been written on it, and boots.
    mark(p, face(-0.16, 0.705), "chalk", 0.062, 1)
    for x, n in ((-0.95, "toes3"), (0.12, "toes1"), (0.98, "toes4")):
        mark(p, at(x, 0.075, 0.170), n, 0.120)
    mark(p, at(-2.30, 0.080, 0.176), "toes2", 0.120)
    for x, y, n in ((-1.32, 0.86, "wept2"), (0.62, 1.06, "wept4")):
        mark(p, face(x, y - 0.10), n, 0.20)
    p.done()


# --- where a cable goes in ------------------------------------------------------------------------------------------

def socket():
    """A port for a cable: a flange with four screws in it and a lug on top that says what is in it, a turned barrel, and an insert of smooth black
    moulding with two key slots in its lip. Three rings of copper stand up out of it, each in a sleeve. Its lit ring is a piece of its own."""
    p, w = Raw("Socket"), at(0, 0, 0, 0, FACE)
    line = [(0.0670 * math.cos(math.radians(a)), 0.0670 * math.sin(math.radians(a))) for a in [113.3 + k * 313.4 / 40 for k in range(41)]]
    line += [(0.0265, 0.0738), (0.0252, 0.0762), (-0.0252, 0.0762), (-0.0265, 0.0738)]  # no wider: a post has two of these close together
    pierced(p, "hand_rubber", at(0, 0, 0.0006), [(x * 1.018, y * 1.018) for x, y in line], [], 0.0012, 0)
    pierced(p, "hand_dark", at(0, 0, 0.0042), line, [], 0.0060, 0.0011)
    for a in (40, 140, 220, 320):
        head(p, at(0.0598 * math.cos(math.radians(a)), 0.0598 * math.sin(math.radians(a)), 0.0072, 0, FACE), 0.010, gone=0)
    p.lathe("dull", w, [(0.0540, 0.0070), (0.0540, 0.0092), (0.0515, 0.0104), (0.0515, 0.0240), (0.0525, 0.0250), (0.0525, 0.0283), (0.0518, 0.0290), (0.0462, 0.0290)], 34)
    p.lathe("hand_bright", w, [(0.0462, 0.0290), (0.0458, 0.0300), (0.0444, 0.0300), (0.0436, 0.0288)], 34)
    p.lathe("hand_mould", w, [(0.0436, 0.0288), (0.0428, 0.0276), (0.0418, 0.0150), (0, 0.0150)], 30)
    for a in (-120, -60):  # five and seven o'clock
        p.box("shadow", at(0, 0, 0, 0, 0, a) @ at(0.0452, 0, 0.0292), (0.0070, 0.0085, 0.0024), 0)
    for k in range(3):
        a = k * math.tau / 3 + math.pi / 2
        q = at(0.0215 * math.cos(a), 0.0215 * math.sin(a), 0, 0, FACE)
        p.lathe("hand_mould", q, [(0.0142, 0.0148), (0.0136, 0.0225), (0.0128, 0.0232), (0.0106, 0.0232), (0.0104, 0.0200)], 16)
        p.lathe("hand_copper", q, [(0.0104, 0.0195), (0.0104, 0.0248), (0.0098, 0.0254), (0.0068, 0.0254), (0.0062, 0.0246), (0.0062, 0.0170)], 14)
        p.lathe("shadow", q, [(0.0062, 0.0172), (0, 0.0172)], 10)
    dots = (fit.MARKS["sock900"][3] - fit.MARKS["sock900"][1]) * SHEET
    mark(p, at(0, 0.0649, 0.0072), "sock900", 0.0180 * dots / (dots - 16), lift=0.0008, laid=True)
    p.done()
    p = Raw("SocketRing")
    p.lathe("seam", w, [(0.0466, 0.0288), (0.0470, 0.0322), (0.0480, 0.0336), (0.0503, 0.0336), (0.0513, 0.0324), (0.0517, 0.0288)], 34)
    p.done()
    p = Raw("SlotRing")  # the same lamp round a seat for a fuse, a relay or a grip, which is as wide as it always was
    p.lathe("seam", w, [(0.0585, 0.0290), (0.0590, 0.0330), (0.0602, 0.0345), (0.0625, 0.0345), (0.0640, 0.0332), (0.0645, 0.0290)], 34)
    p.done()
    # What was meant to cover it. Few of them are left, and they hang by a chain from the flange. mill/mill_map.gd says which sockets have one.
    p = Raw("SocketCap")
    a = Vector((0.0598 * math.cos(math.radians(220)), 0.0598 * math.sin(math.radians(220)), 0.0135))
    p.lathe("steel", at(*a, 0, FACE), [(0.0082, 0), (0.0082, 0.0014), (0, 0.0014)], 12)
    many, long = 7, 0.0098
    for k in range(many):
        c = a + Vector((0.0004 * k, -0.0078 - long * k, 0.0020))
        flat = Vector((1, 0, 0)) if k % 2 else Vector((0, 0, 1))
        p.pipe("steel", [c + flat * 0.0032 * math.cos(t) + Vector((0, 0.0068 * math.sin(t), 0)) for t in [j * math.tau / 10 for j in range(11)]], 0.0011, 0, 5)
    c = at(a.x + 0.003, a.y - 0.0078 - long * many - 0.049, 0.0100, 0, -5, 4)
    f = c @ at(0, 0, 0, 0, FACE)
    p.lathe("hand_rubber", f, [(0, 0.0170), (0.0400, 0.0170), (0.0440, 0.0150), (0.0455, 0.0125), (0.0455, 0.0080), (0.0478, 0.0068), (0.0478, 0.0030), (0.0455, 0.0018), (0.0455, -0.0050), (0.0420, -0.0050), (0.0420, 0.0100), (0, 0.0100)], 30)
    p.lathe("hand_rubber", f, [(0.0300, 0.0168), (0.0300, 0.0184), (0.0270, 0.0184), (0.0270, 0.0168)], 26)
    p.box("hand_rubber", c @ at(0, 0.0485, 0.0050), (0.0110, 0.0100, 0.0050), 0.0010)
    p.done()


def post():
    """Where the hall's own power comes up through the deck: a folded case as high as a knee and a half, a door in the front of it, and an ochre lid that
    slopes so that nobody leaves a cup on it. They sat on it instead."""
    p, coat, z = Raw("Post"), "coat_grey", 0.131
    half = 0.139
    p.box("cast_dark", at(0, 0.005, 0), (0.440, 0.010, 0.440), 0.0015)
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot(p, at(sx * 0.185, 0.010, sz * 0.185), M16)
    # A foot of plate it stands in, run round with weld where that meets the base, and screwed to it from outside.
    loft(p, "cast_dark", up(), [(0.316, 0.274, 0.006, 0.009, 0, 0.013), (0.316, 0.274, 0.006, 0.054, 0, 0.013), (0.290, 0.248, 0.005, 0.068, 0, 0.013), (0.276, 0.234, 0.004, 0.068, 0, 0.013)], n=2)
    ring = [(0.159, 0.151), (0.159, -0.125), (-0.159, -0.125), (-0.159, 0.151)]
    p.pipe("cast_dark", [(x, 0.0115, y) for x, y in ring + ring[:1]], 0.0042, 0.004, 6)
    heads(p, at(0, 0.032, 0.150), [(-0.120, 0), (0, 0), (0.120, 0)], M10, 0)
    for sx in (-1, 1):
        heads(p, at(sx * 0.158, 0.032, 0.013, sx * 90), [(-0.095, 0), (0.095, 0)], M10, 0)
    loft(p, coat, up(), [(half * 2, 0.236, 0.004, 0.010, 0, 0.013), (half * 2, 0.236, 0.004, 0.850, 0, 0.013)], n=2)
    p.box("shadow", at(0, 0.44, 0.1055), (half * 2 - 0.016, 0.80, 0.002), 0)
    cover(p, coat, at(0, 0, z), [(-half + 0.002, 0.074), (half - 0.002, 0.074), (half - 0.002, 0.846), (-half + 0.002, 0.846)], deep=0.022)
    for y in (0.150, 0.500):  # its two hinges, and the catch
        p.lathe("steel", at(half + 0.003, y, z - 0.012), [(0, -0.034), (0.0070, -0.034), (0.0070, -0.001), (0.0062, 0), (0.0070, 0.001), (0.0070, 0.034), (0, 0.034)], 12)
    q = at(-half + 0.026, 0.440, z, 0, FACE)
    p.lathe("steel", q, [(0.0130, 0), (0.0130, 0.003), (0.0115, 0.0042), (0, 0.0042)], 18)
    p.box("shadow", q @ at(0, 0.0043, 0, 14), (0.0030, 0.0004, 0.0160), 0)
    slots(p, at(0, 0.245, z), 0.170, 0.160, 6, coat)
    # Two sockets in front, one on the side, each in a plate.
    shell(p, "hand_dark", at(0, 0.65, z + 0.0015), (0.244, 0.254, 0.003), 0.006, 0.0008)
    heads(p, at(0, 0.65, z + 0.003), [(-0.106, 0.110), (0.040, 0.110), (0.106, 0.110), (0.106, -0.110), (-0.040, -0.110), (-0.106, -0.110)], 0.010, 0)
    c = at(-half, 0.62, 0, -90)
    shell(p, "hand_dark", c @ at(0, 0, 0.0015), (0.176, 0.176, 0.003), 0.006, 0.0008)
    heads(p, c @ at(0, 0, 0.003), [(s * 0.074, t * 0.074) for s in (-1, 1) for t in (-1, 1)], 0.010, 0)
    for k, q in enumerate((at(-0.045, 0.70 - 0.0575, z + 0.003), at(0.045, 0.60 - 0.0575, z + 0.003), c @ at(0, -0.0575, 0.003))):
        if k != 1:
            mark(p, q, f"missed{k + 1}", 0.115, lift=0.0008)
    # The lid, bent out of one sheet, and the lamp in the front of it.
    lid = [(0.156, 0.858), (0.156, 0.932), (0.153, 0.9375), (-0.142, 0.9890), (-0.146, 0.9860), (-0.146, 0.858)]
    side(p, "mill_yellow", 0, lid, 0.302, 0.002)
    loft(p, "shadow", up(), [(0.270, 0.254, 0.004, 0.844), (0.270, 0.254, 0.004, 0.862)], n=1)
    c = at(0, 0.888, 0.156)
    bezel(p, "hand_dark", c, (0.196, 0.044, 0.008), (0.172, 0.022, 0.005), 0.0050, 0.0012, n=3)
    p.box("strip", c @ at(0, 0, 0.0020), (0.172, 0.022, 0.0030), 0)
    top = at(0, 0.9632, 0.0055, 0, -90 + math.degrees(math.atan2(0.0515, 0.295)))
    mark(p, at(0.018, 0.425, z), "v900", 0.066)
    mark(p, top @ at(0.030, -0.122, 0.0002), "edge2", 0.050, 1, 0.0010)
    mark(p, top @ at(0, 0.030, 0.0002), "busbig", 0.105, 0, 0.0008)  # on the slope, where it is read from across the hall
    # What feeds it comes up out of the deck at its flank, through its foot, and goes in at a gland. What it sends on goes down behind.
    q = Vector((0.186, 0.010, 0.062))
    p.lathe("steel", at(*q), [(0.040, 0), (0.040, 0.004), (0.026, 0.005)], 20)
    conduit(p, [q, (q.x, 0.330, q.z), (half + 0.001, 0.330, q.z)], 0.020, 0.036, glands=(True, True), clips=[((q.x, 0.190, q.z), (0, 1, 0), (1, 0, 0))])
    p.box("steel", at(0.1535, 0.190, q.z), (0.026, 0.020, 0.060), 0.001)
    # And a horn for slack cable. Somebody's tie still hangs on it.
    conduit(p, [(0.050, 0.010, -0.170), (0.050, 0.300, -0.170), (0.050, 0.300, -0.128)], 0.024, 0.040, glands=(True, True), clips=[((0.050, 0.180, -0.170), (0, 1, 0), (0, 0, -1))])
    p.box("steel", at(0.050, 0.180, -0.134), (0.050, 0.020, 0.030), 0.001)
    p.lathe("steel", at(half, 0.760, 0, 0, 0, -90), [(0.030, 0), (0.030, 0.004), (0.014, 0.005)], 20)
    p.pipe("steel", [(0.13, 0.760, 0), (0.212, 0.760, 0), (0.224, 0.812, 0)], 0.0130, 0.040, 14)
    p.lathe("rubber", aim((0.212, 0.760, 0), (0.224, 0.812, 0)) @ at(0, 0.027, 0), [(0.0131, -0.022), (0.0165, -0.022), (0.0175, -0.018), (0.0175, 0.004), (0.0150, 0.008), (0, 0.009)], 18)
    loop = [(0.180 + 0.004 * math.sin(t * 2), 0.752 + 0.024 * math.sin(t) - (0.030 if math.sin(t) < -0.2 else 0) * -math.sin(t), 0.017 * math.cos(t)) for t in [k * math.tau / 14 for k in range(14)]]
    p.pipe("strap", loop + loop[:1], 0.0028, 0.0, 6)
    p.box("strap", at(0.186, 0.688, 0.010, 0, -9, -6), (0.0050, 0.076, 0.0016), 0)
    mark(p, at(-0.030, 0.128, z), "toes1", 0.080, 0, 0.0008)
    mark(p, at(-0.045, 0.560, z + 0.003), "missed4", 0.080, 0, 0.0008)
    p.done()


# --- what the hall panel has had longest -----------------------------------------------------------------------------

def panel_parts():
    """For halls/landing's Panel, and hung where it is: the lid over a fuse bay that needs no fuse, the lever, and what it all stands on out on the floor."""
    p = Raw("PanelLid")  # it has to clear the round seat, which stands 122 out of the panel; the top hinge has gone, and it hangs by the other
    b = at(-0.2975, 0.880, 0.206, 0, 0, -1.6) @ at(0.1275, 0.140, 0)
    folded(p, "hand_dark", b, (0.250, 0.420), 0.1165, 0.008)
    p.box("rubber", b @ at(0, 0, -0.004), (0.238, 0.408, 0.010), 0.002)
    for y in (0.16, -0.14):
        c = b @ at(-0.130, y, 0.012)
        if y < 0:
            p.lathe("steel", c, [(0, -0.030), (0.0065, -0.030), (0.0065, 0.030), (0, 0.030)], 12)
            p.box("steel", c @ at(-0.016, 0, -0.012), (0.032, 0.060, 0.003), 0.0005)
        else:
            heads(p, b @ at(-0.1255, y, 0.030, -90), [(0, -0.018), (0, 0.018)], 0.010, 1.0)
    mark(p, b @ at(0, 0.128, 0.1165), "fuse", 0.062)
    c = b @ at(0.094, -0.040, 0.1165, 0, FACE)  # what shuts it: a quarter turn, in a dished plate
    p.lathe("steel", c, [(0, 0), (0.0270, 0), (0.0270, 0.0025), (0.0255, 0.0035), (0.0170, 0.0035), (0.0160, 0.0015), (0, 0.0015)], 24)
    p.lathe("steel", c, [(0.0110, 0.0015), (0.0110, 0.0090), (0, 0.0090)], 16)
    p.slab("tag_red", b @ at(0.094, -0.040, 0.1285, 0, 0, 12), [(-0.0085, -0.022), (0.0085, -0.022), (0.0070, 0.052), (0.0, 0.058), (-0.0070, 0.052)], 0.008, 0.002)
    mark(p, b @ at(0.080, -0.070, 0.1165), "grease2", 0.090, lift=0.0008)
    p.done()

    p = Raw("Lever")  # turns about its own x, at the panel's (0.18, 1.02, 0.25)
    w = at(0, 0, 0.010, 0, 0, 90)
    p.lathe("steel", w, [(0, -0.070), (0.0090, -0.070), (0.0095, -0.068), (0.0095, 0.064), (0.0165, 0.064), (0.0165, 0.070), (0.0095, 0.0705), (0, 0.0705)], 20)
    p.lathe("cast_dark", w, [(0.0095, -0.028), (0.0210, -0.028), (0.0225, -0.026), (0.0225, 0.026), (0.0210, 0.028), (0.0095, 0.028)], 24)
    loft(p, "steel", at(0, 0, 0.012), [(0.012, 0.036, 0.002, 0), (0.012, 0.034, 0.002, 0.060), (0.012, 0.028, 0.002, 0.148)], n=2)
    # Behind the pivot it is a blade, which goes in through the slot and closes on one pair of jaws or the other.
    loft(p, "hand_bright", at(0, 0, -0.046), [(0.008, 0.022, 0.001, 0), (0.010, 0.026, 0.001, 0.004), (0.010, 0.028, 0.001, 0.042)], n=2)
    g = at(0, 0, 0.172, 0, 0, 90)
    line = [(0, -0.080), (0.0190, -0.080), (0.0220, -0.0785), (0.0245, -0.0745), (0.0245, -0.0665), (0.0225, -0.0650)]
    for k in range(6):
        h = -0.0550 + k * 0.0220
        line += [(0.0218, h - 0.0080), (0.0233, h - 0.0050), (0.0233, h + 0.0050), (0.0218, h + 0.0080)]
    line += [(0.0225, 0.0650), (0.0245, 0.0665), (0.0245, 0.0745), (0.0220, 0.0785), (0.0190, 0.080), (0, 0.080)]
    p.lathe("tag_red", g, line, 18)
    p.done()

    p, coat = Raw("Stand"), "hand_dark"
    for s in (-1, 1):  # a post each side of channel, open at the back, braced from behind and bolted down
        x = s * 0.375
        p.box("cast_dark", at(x, 0.006, -0.200), (0.250, 0.012, 0.770), 0.0015)
        for z in (-0.540, -0.330, 0.140):
            for t in (-1, 1):
                foot(p, at(x + t * 0.095, 0.012, z), M16)
        skin(p, coat, [[Vector((x + a, y, -0.080 + b)) for a, b in ((-0.060, 0.066), (0.060, 0.066), (0.060, -0.066), (0.052, -0.066), (0.052, 0.058), (-0.052, 0.058), (-0.052, -0.066), (-0.060, -0.066))] for y in (0.012, 2.110)])
        p.slab(coat, at(x + s * 0.064, 0, 0, 90), [(-0.150, 0.012), (0.070, 0.012), (0.070, 0.260), (0.020, 0.260)], 0.008, 0.001)
        a, b = Vector((x, 0.060, -0.540)), Vector((x, 1.300, -0.145))
        skin(p, coat, [[c + Vector((u, 0, v)) for u, v in ((-0.032, 0.030), (0.032, 0.030), (0.032, -0.030), (0.026, -0.030), (0.026, 0.024), (-0.026, 0.024), (-0.026, -0.030), (-0.032, -0.030))] for c in (a, b)])
        for y, z in ((0.075, -0.540), (1.265, -0.152)):
            p.box(coat, at(x + 0.040, y, z), (0.010, 0.130, 0.110), 0.001)
            for d in (-0.030, 0.030):
                head(p, at(x + 0.045, y + d, z, 0, 0, -90), M12, gone=0)
        p.box(coat, at(x + 0.040, 0.030, -0.540), (0.010, 0.040, 0.110), 0.001)
    for y in (0.330, 1.050, 1.860):  # tied across with angle
        skin(p, coat, [[Vector((x, y + a, -0.140 + b)) for a, b in ((-0.030, 0.012), (0.030, 0.012), (0.030, 0.006), (-0.024, 0.006), (-0.024, -0.050), (-0.030, -0.050))] for x in (-0.330, 0.330)])
        for s in (-1, 1):
            head(p, at(s * 0.320, y + 0.005, -0.128, 0, FACE), M12, gone=0)
    c = at(0, 1.100, -0.150, 180)
    cover(p, "coat_grey", c, [(-0.310, -0.690), (0.310, -0.690), (0.310, 0.690), (-0.310, 0.690)], deep=0.008)
    heads(p, c, round_(-0.310, 0.310, -0.690, 0.690, every=0.28))
    slots(p, c @ at(0, -0.36, 0), 0.340, 0.260, 7, "coat_grey")
    # Its roof: one sheet folded to shed what drips, a lip along the front, a gutter behind, and a lamp under it.
    t = 0.004
    top = [(0.310, 2.130), (0.310, 2.146), (0.302, 2.152), (-0.170, 2.206), (-0.176, 2.190), (-0.212, 2.186), (-0.216, 2.214)]
    under = [(z + (t if z < -0.2 else -t if z > 0.3 else 0), y - t) for z, y in top]
    under[0], under[-1] = (0.306, 2.130), (-0.220, 2.214)
    side(p, "coat_grey", 0, top + under[::-1], 0.980, 0.0006)
    for s in (-1, 1):
        side(p, "coat_grey", s * 0.488, [(0.306, 2.132), (0.302, 2.150), (-0.168, 2.203), (-0.174, 2.186), (-0.174, 2.130)], 0.004, 0.0006)
        side(p, coat, s * 0.375, [(0.240, 2.150), (-0.140, 2.196), (-0.140, 2.060), (-0.020, 2.060)], 0.008, 0.001)
    heads(p, at(0, 0, 0) @ at(0, 2.179, 0.066, 0, -FACE + 6.53) @ at(0, 0, 0.0005), [(a, b) for a in (-0.375, 0.375) for b in (-0.12, 0.12)], M8, 0)
    p.box("hand_dark", at(0, 2.123, 0.110), (0.620, 0.036, 0.110), 0.002)
    p.box("hand_dark", at(0, 2.150, 0.110), (0.800, 0.024, 0.050), 0.001)
    bezel(p, "hand_dark", at(0, 2.1055, 0.110, 0, FACE), (0.600, 0.090, 0.008), (0.540, 0.050, 0.006), 0.005, 0.001, n=3)
    p.box("strip", at(0, 2.1025, 0.110), (0.542, 0.004, 0.052), 0)
    p.pipe("alu", [(0.250, 2.128, 0.056), (0.250, 2.128, -0.100), (0.250, 1.900, -0.100), (0.250, 1.900, -0.140)], 0.010, 0.030, 10)
    p.done()


# --- the lance's sight --------------------------------------------------------------------------------------------

def sight():
    """Look in here and see what the lance sees: one wide window, for two eyes or for one. Glass and prisms go down the post to it, so it wants no power.
    The hood is folded sheet on a cast post. The brow pad was worn through by people, and has been scratched since by something made of metal."""
    p, coat = Raw("Sight"), "coat_grey"
    p.lathe("cast_dark", at(), [(0, 0), (0.300, 0), (0.300, 0.016), (0.297, 0.019), (0.190, 0.022), (0.186, 0.026), (0.112, 0.120), (0.088, 0.170), (0.080, 0.200), (0.080, 1.030), (0.086, 1.036), (0.110, 1.040), (0.110, 1.060), (0, 1.060)], 40)
    for k in range(6):
        foot(p, at(yaw=k * 60 + 30) @ at(0.250, 0.019, 0), M16)
        p.slab("cast_dark", at(yaw=k * 60), [(0.080, 0.022), (0.200, 0.022), (0.196, 0.036), (0.094, 0.196), (0.080, 0.200)], 0.012, 0.003)
        head(p, at(yaw=k * 60 + 30) @ at(0.097, 1.0355, 0, 0, 180), M8, gone=0)
    for s in (-1, 1):  # where its mould parted
        p.box("cast_dark", at(s * 0.0803, 0.62, 0), (0.0020, 0.810, 0.0026), 0)
    # A cradle of 8 mm plate, and the hood hung in it by a bolt each side.
    h = at(0, 1.33, 0.02, 0, 4)
    p.box("cast_dark", at(0, 1.066, 0), (0.622, 0.012, 0.150), 0.002)
    heads(p, at(0, 1.072, 0, 0, -FACE), [(a, b) for a in (-0.060, 0.060) for b in (-0.045, 0.045)], M12, 0)
    for s in (-1, 1):
        p.slab("cast_dark", at(s * 0.307, 0, 0, 90), [(-0.075, 1.060), (0.075, 1.060), (0.075, 1.110), (0.045, 1.365), (0.030, 1.390), (-0.030, 1.390), (-0.045, 1.365), (-0.075, 1.110)], 0.008, 0.0015)
        q = at(s * 0.311, 1.33, 0.0, 0, 0, -90 * s)
        p.lathe("steel", q, [(0.026, 0), (0.026, 0.004), (0, 0.004)], 20)
        p.lathe("steel", q, [(0.0173, 0.004), (0.0173, 0.022), (0.0155, 0.024), (0.010, 0.024), (0.010, 0.034), (0, 0.035)], 6)
        p.lathe("steel", at(s * 0.303, 1.33, 0.0, 0, 0, 90 * s), [(0.026, 0), (0.026, 0.024), (0, 0.024)], 20)
        for d in (-0.050, 0.050):  # the gusset it is welded up with
            p.slab("cast_dark", at(s * 0.303, 1.072, d), [(0, 0), (0, 0.060), (-s * 0.050, 0)][::-s], 0.006, 0.0008)
    # The hood: a body, a cover over the front of it with its edges turned in, and a brow that keeps the hall's light off.
    wide, high = 0.560, 0.320
    loft(p, coat, h, [(0.46, 0.22, 0.010, -0.400), (0.46, 0.22, 0.010, -0.396), (wide, high, 0.010, -0.300), (wide, high, 0.010, 0.108)], n=2)
    loft(p, "shadow", h, [(wide - 0.014, high - 0.014, 0.008, 0.100), (wide - 0.014, high - 0.014, 0.008, 0.1115)], n=2)
    window = rounded(0.200, 0.100, 0.022, 5)
    pierced(p, coat, h @ at(0, 0, 0.1230), rounded(wide, high, 0.010, 3), [window], 0.022, 0.003)
    c = h @ at(0, 0, 0.134)
    heads(p, c, [(s * 0.262, y) for s in (-1, 1) for y in (-0.142, 0.0, 0.142)] + [(x, -0.142) for x in (-0.130, 0.130)], M8, 0)
    brow = [(-0.030, 0.1615), (0.200, 0.1615), (0.206, 0.1590), (0.206, 0.1440), (0.2035, 0.1440), (0.2035, 0.1570), (0.198, 0.1590), (-0.030, 0.1590)]
    p.slab("hand_dark", h @ at(0, 0, 0, 90), [(-z, y + 0.0012) for z, y in brow], wide + 0.004, 0.0006)
    for s in (-1, 1):
        p.slab("hand_dark", h @ at(s * (wide / 2 + 0.0015), 0, 0, 90), [(-z, y) for z, y in ((-0.030, 0.1625), (0.205, 0.1625), (0.205, 0.140), (0.128, 0.060), (-0.030, 0.060))], 0.003, 0.0006)
        for z in (0.010, 0.095):
            head(p, h @ at(s * (wide / 2 + 0.003), 0.100, z, 0, 0, -90 * s), M8, gone=0)
    lining(p, "shadow", h, (0.188, 0.088, 0.018), 0.070, 0.012, 0.128)
    p.box("hand_lens", h @ at(0, 0, 0.090), (0.196, 0.096, 0.004), 0)
    pierced(p, "hand_dark", h @ at(0, 0, 0.0945), rounded(0.196, 0.096, 0.018, 4), [rounded(0.160, 0.060, 0.012, 4)], 0.004, 0.0008)
    # The pad: one piece of rubber, moulded to a brow, 30 thick. It has cracked at the corners.
    rows = []
    for u, v, r, z in ((0.196, 0.096, 0.026, 0.000), (0.196, 0.096, 0.026, 0.020), (0.206, 0.104, 0.030, 0.029), (0.232, 0.126, 0.040, 0.032), (0.276, 0.158, 0.056, 0.027), (0.292, 0.174, 0.062, 0.016), (0.288, 0.170, 0.060, 0.006), (0.300, 0.182, 0.064, 0.004), (0.300, 0.182, 0.064, 0.000)):
        rows.append([c @ Vector((x, y - 0.006 * (abs(x) < 0.045) * (y < 0) * (z > 0.01), z - 0.010 * max(0.0, 1 - (x / 0.13) ** 2) * (z > 0.01))) for x, y in rounded(u, v, r, 4)])
    skin(p, "rubber", rows, ends=False, smooth=True)
    mark(p, c @ at(-0.004, 0.0690, 0.0285, 0, -10), "elbow", 0.030, 90, 0.0030)
    # What it is held by: a bent bar each side, sleeved in red. One sleeve has been bound up.
    for s in (-1, 1):
        line = [h @ Vector(q) for q in ((s * 0.284, -0.060, 0.020), (s * 0.470, -0.060, 0.050), (s * 0.470, -0.215, 0.140))]
        p.pipe("steel", line, 0.0110, 0.045, 14)
        w = aim(line[2], line[1])
        w.translation = line[2]
        p.lathe("tag_red", w, [(0, 0.000), (0.0165, 0.000), (0.0170, 0.0008), (0.0170, 0.0035), *[(0.0170 - 0.0012 * (k % 2), 0.012 + k * 0.0115) for k in range(9)], (0.0170, 0.1165), (0.0170, 0.1195), (0.0165, 0.1200), (0.0110, 0.1200)], 20)
        if s > 0:
            p.lathe("strap", w, [(0.0110, 0.0420), (0.0186, 0.0424), (0.0190, 0.0520), (0.0184, 0.0560), (0.0191, 0.0660), (0.0187, 0.0745), (0.0110, 0.0750)], 16)
        q = h @ at(s * 0.282, -0.060, 0.020, 0, 0, -90 * s)
        p.lathe("steel", q, [(0.030, -0.002), (0.030, 0.006), (0.0180, 0.008), (0.0165, 0.020), (0.0110, 0.021)], 20)
        for d in (45, 135, 225, 315):
            head(p, q @ at(yaw=d) @ at(0.0240, 0.006, 0), 0.007, gone=0)
        mark(p, c @ at(s * 0.224, -0.052, 0), "gripL" if s < 0 else "gripR", 0.022)
    word(p, c @ at(0, 0.1230, 0), "lance", 14)
    mark(p, c @ at(0.120, -0.112, 0), "sighttally", 0.030, 2)
    mark(p, c @ at(-0.180, 0.030, 0), "grease2", 0.120, 10, 0.0008)
    # The drive that lays the lance: a lead, out of the back of the hood and down the post in clips.
    b = h @ at(0, 0, -0.400, 180)
    heads(p, b, [(s * 0.205, t * 0.085) for s in (-1, 1) for t in (-1, 1)], M8, 0)
    slots(p, b @ at(0, 0.020, 0), 0.240, 0.110, 5, coat)
    lead = [b @ Vector((0.0, -0.070, 0.0)), b @ Vector((0.0, -0.070, 0.040)), Vector((0, 1.120, -0.420)), Vector((0, 0.960, -0.098)), Vector((0, 0.240, -0.098)), Vector((0, 0.050, -0.300)), Vector((0, 0.014, -0.380)), Vector((0, 0.014, -0.500)), Vector((0, 0.030, -0.560)), Vector((0, 0.030, -0.600))]
    p.pipe("rubber", lead, 0.0130, 0.060, 12)
    p.lathe("steel", aim(lead[0], lead[1]) @ at(0, -0.020, 0), [(0.021, 0), (0.021, 0.012), (0.018, 0.014), (0.017, 0.026), (0.013, 0.028)], 6)
    for y in (0.860, 0.660, 0.340):
        p.lathe("steel", at(0, y, -0.098), [(0.0130, -0.010), (0.0152, -0.010), (0.0152, 0.010), (0.0130, 0.010)], 14)
        p.box("steel", at(0, y, -0.0835), (0.060, 0.020, 0.003), 0.0005)
        for s in (-1, 1):
            head(p, at(s * 0.023, y, -0.085, 180, FACE), 0.010, gone=0)
    p.box("cast_dark", at(0, 0.034, -0.650), (0.150, 0.068, 0.110), 0.004)  # the box it goes into the deck by
    p.box("hand_dark", at(0, 0.0695, -0.650), (0.142, 0.003, 0.102), 0.0006)
    heads(p, at(0, 0.071, -0.650, 0, -FACE), [(a, b) for a in (-0.060, 0.060) for b in (-0.040, 0.040)], 0.010, 0)
    for s in (-1, 1):
        p.box("cast_dark", at(s * 0.092, 0.004, -0.650), (0.040, 0.008, 0.060), 0.001)
        foot(p, at(s * 0.096, 0.008, -0.650), M8)
    p.lathe("steel", at(0, 0.030, -0.594, 0, FACE), [(0, -0.004), (0.024, -0.004), (0.024, 0.014), (0.021, 0.020), (0.0135, 0.026)], 6)
    mark(p, at(0.004, 0.012, 0.235, 0, -FACE), "boots1", 0.110, 0, 0.0100)
    p.done()


# --- where a flask is filled ----------------------------------------------------------------------------------------

def flask_stand():
    """A tray let down on the deck with a drain in it, a rack of bars that the flask stands on, and a jacketed pipe that comes up behind and is bent once.
    Slush comes up it from under the deck. The last hand's breadth is the only part that is ever white."""
    p = Raw("FlaskStand")
    zs = -0.105
    q = up(0, 0, zs)
    loft(p, "dull", q, [(0.536, 0.728, 0.016, 0.000), (0.536, 0.728, 0.016, 0.004), (0.440, 0.632, 0.012, 0.004), (0.436, 0.628, 0.012, 0.034), (0.430, 0.622, 0.010, 0.034), (0.428, 0.620, 0.010, 0.005)], n=3, ends=False)
    p.box("dull", at(0, 0.004, zs), (0.430, 0.0022, 0.622), 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot(p, at(sx * 0.246, 0.004, zs + sz * 0.270), M12)
    p.lathe("steel", at(0.150, 0.005, 0.140), [(0.030, 0.0), (0.030, 0.003), (0.024, 0.0035), (0.022, 0.001)], 20)
    p.lathe("shadow", at(0.150, 0.0058, 0.140), [(0.0225, 0), (0, 0)], 18)
    for a in (0, 90):
        p.box("steel", at(0.150, 0.0068, 0.140, a), (0.046, 0.0016, 0.005), 0)
    for k in range(7):  # flat bars on edge, a rod through them
        p.box("steel", at(-0.180 + k * 0.060, 0.0385, 0.0), (0.005, 0.030, 0.400), 0.0006)
    for z in (-0.150, 0.150):
        p.pipe("steel", [(-0.190, 0.034, z), (0.190, 0.034, z)], 0.0045, 0, 8)
    for s in (-1, 1):
        for z in (-0.185, 0.185):
            p.box("steel", at(s * 0.180, 0.0135, z), (0.030, 0.018, 0.012), 0.0006)
    # What keeps it from walking: a hoop open in front, worn bright.
    ring = [(0.196 * math.sin(math.radians(a)), 0.110, 0.196 * math.cos(math.radians(a))) for a in range(55, 306, 10)]
    p.pipe("steel", ring, 0.0080, 0.0, 10)
    for a in (75, 180, 285):
        x, z = 0.196 * math.sin(math.radians(a)), 0.196 * math.cos(math.radians(a))
        p.pipe("steel", [(x, 0.006, z), (x, 0.110, z)], 0.0070, 0, 8)
    # The pipe.
    zp = -0.372
    a, b, tip = Vector((0, 0.008, zp)), Vector((0, 1.022, zp)), Vector((0, 0.868, -0.040))
    p.pipe("dull", [a, b, tip], 0.0240, 0.110, 20)
    for y in (0.030, 0.560):
        for t in (0, 1):
            p.lathe("steel", at(0, y + t * 0.013, zp), [(0.024, 0), (0.050, 0), (0.050, 0.0115), (0.024, 0.0115)], 28)
        for k in range(4):
            r = at(0, y, zp, k * 90 + 45) @ at(0.0385, 0, 0)
            head(p, r @ at(0, 0.0245, 0), M8, gone=0)
            head(p, r @ at(0, 0, 0, 0, 180), M8, gone=0)
    way = (tip - b).normalized()
    p.lathe("steel", aim(tip - way * 0.150, tip) @ at(0, -0.075, 0), [(0.0240, -0.006), (0.0285, -0.006), (0.0285, 0.006), (0.0240, 0.006)], 22)
    # Frost: thickest at the lip, thinner back up the pipe, and it leans the way the air falls.
    q, r = random.Random(4), []
    lump = lambda e, t: 0.5 + 0.28 * math.sin(3 * e + 9 * t) + 0.22 * math.sin(7 * e - 17 * t + 1) + 0.16 * math.sin(11 * e + 31 * t)  # noqa: E731
    for k in range(13):
        t = k / 12
        c = tip - way * (0.165 * (1 - t))
        side, lift = Vector((1, 0, 0)), way.cross(Vector((1, 0, 0)))
        rows = []
        for j in range(20):
            e = j * math.tau / 20  # it begins where it begins, in tongues, and sinks into the pipe above that
            thick = min(1.0, max(-0.12, (t - 0.42 * lump(e, 0.3)) * 1.7))
            fat = 0.0240 + thick * 0.0125 * (0.35 + 0.65 * max(0.0, lump(e, t))) * (1 - 0.35 * math.sin(e)) + q.uniform(0, 0.0006)
            rows.append(c + side * fat * math.cos(e) + lift * fat * math.sin(e))
        r.append(rows)
    skin(p, "hand_frost", r, ends=False, smooth=True)
    spout = Vector((0, 0.790, 0.0))
    p.pipe("steel", [tip - way * 0.010, Vector((0, 0.850, 0.0)), spout], 0.0170, 0.026, 16)
    p.lathe("bronze", at(*spout), [(0.0180, 0.030), (0.0240, 0.026), (0.0240, 0.004), (0.0220, 0.0), (0.0130, 0.0), (0.0130, 0.016), (0, 0.016)], 20)
    p.lathe("hand_frost", at(*spout), [(0.0168, 0.046), (0.0190, 0.041), (0.0186, 0.034), (0.0170, 0.030)], 18)
    # A ball valve in the riser, shut across it, and its lever.
    p.lathe("steel", at(0, 0.830, zp), [(0.0240, -0.050), (0.0330, -0.050), (0.0330, -0.032), (0.0290, -0.028), (0.0290, 0.028), (0.0330, 0.032), (0.0330, 0.050), (0.0240, 0.050)], 8)
    p.lathe("steel", at(0, 0.830, zp, 0, FACE), [(0.0150, 0.020), (0.0150, 0.044), (0.0070, 0.045), (0.0070, 0.058), (0, 0.058)], 14)
    p.slab("hand_dark", at(0.052, 0.830, zp + 0.049), [(-0.068, -0.011), (0.070, -0.009), (0.076, 0.0), (0.070, 0.009), (-0.068, 0.011)], 0.005, 0.001)
    # Its own plate, on a bracket off the pipe where it can be read.
    c = at(0, 0.690, zp + 0.034)
    p.box("steel", at(0, 0.690, zp + 0.026), (0.030, 0.050, 0.010), 0.001)
    wide = 0.062 * fit.MARKS["slush"][4]
    shell(p, "alu", c, (wide + 0.016, 0.078, 0.003), 0.005, 0.0006)
    mark(p, c @ at(0, 0, 0.0016), "slush", 0.062, lift=0.0006)
    heads(p, c @ at(0, 0, 0.0015), [(s * (wide / 2 + 0.003), 0.031 * t) for s in (-1, 1) for t in (-1, 1)], 0.0055, 0)
    p.done()


# --- the crew lock's wheels -----------------------------------------------------------------------------------------

def windlass():
    """What a crank ring is fixed to: a cast post on a plate, its shaft going down through that into the ship, a box of gears at the head of it with a cover
    bolted on, and a pawl. It faces +z."""
    p, coat = Raw("Windlass"), "coat_grey"
    q = up()
    loft(p, "cast_dark", q, [(0.440, 0.400, 0.030, 0.000), (0.440, 0.400, 0.030, 0.018), (0.434, 0.394, 0.028, 0.021), (0.262, 0.242, 0.050, 0.024), (0.206, 0.190, 0.050, 0.110), (0.186, 0.172, 0.046, 0.240), (0.176, 0.164, 0.044, 0.800), (0.206, 0.190, 0.046, 0.905), (0.300, 0.220, 0.030, 0.940), (0.300, 0.220, 0.030, 0.956)], n=4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot(p, at(sx * 0.180, 0.020, sz * 0.160), M16)
        p.box("cast_dark", at(sx * 0.0885, 0.52, 0), (0.0030, 0.540, 0.0030), 0)
        p.slab("cast_dark", at(sx * 0.090, 0, 0), [(0, 0.022), (sx * 0.090, 0.022), (sx * 0.088, 0.036), (sx * 0.004, 0.210), (0, 0.230)][::sx], 0.014, 0.003)
    # The gears are in here.
    w = at(0, 1.120, 0)
    loft(p, "cast_dark", w, [(0.330, 0.330, 0.060, -0.250), (0.350, 0.350, 0.066, -0.236), (0.352, 0.352, 0.066, 0.050), (0.372, 0.372, 0.070, 0.054), (0.372, 0.372, 0.070, 0.070)], n=5)
    for s in (-1, 1):
        for x in (-0.110, 0.110):
            head(p, at(x, 0.9563, s * 0.085), M12, gone=0)
    loft(p, coat, w, [(0.372, 0.372, 0.070, 0.0715), (0.372, 0.372, 0.070, 0.0825), (0.368, 0.368, 0.068, 0.0845)], n=5)
    f = w @ at(0, 0, 0.0845)
    heads(p, f, [(a * 0.164, b * 0.075) for a in (-1, 1) for b in (-1, 1)] + [(b * 0.075, a * 0.164) for a in (-1, 1) for b in (-1, 1)] + [(a * 0.128, b * 0.146) for a in (-1, 1) for b in (-1, 1)], M10, 0)
    c = f @ at(0, 0, 0, 0, FACE)
    p.lathe("cast_dark", c, [(0.092, -0.001), (0.092, 0.010), (0.088, 0.014), (0.056, 0.020), (0.050, 0.024), (0.050, 0.040), (0.047, 0.043), (0.024, 0.043)], 36)
    for k in range(6):
        head(p, c @ at(yaw=k * 60) @ at(0.074, 0.0145, 0), M8, gone=0)
    # A ratchet on the shaft and the pawl that drops in it: it holds what has been wound, whoever lets go.
    n, teeth = 18, []
    for k in range(n):
        a = k * math.tau / n
        teeth += [(0.052 * math.cos(a), 0.052 * math.sin(a)), (0.041 * math.cos(a + 0.05), 0.041 * math.sin(a + 0.05))]
    p.slab("steel", f @ at(0, 0, 0.051), teeth, 0.012, 0.0006)
    p.box("steel", f @ at(0, 0, 0.090), (0.022, 0.022, 0.150), 0.001)
    d = f @ at(-0.052, 0.062, 0.051)
    p.lathe("steel", d @ at(0, 0, -0.051, 0, FACE), [(0.010, 0), (0.010, 0.062), (0.0085, 0.064), (0, 0.064)], 14)
    p.slab("steel", d, [(-0.013, 0.010), (-0.013, -0.010), (0.004, -0.016), (0.021, -0.031), (0.027, -0.028), (0.016, 0.004), (0.008, 0.013)], 0.010, 0.0008)
    mark(p, f @ at(0, 0.128, 0), "winds", 0.052)
    mark(p, f @ at(0.092, -0.092, 0), "grease1", 0.110, 40, 0.0008)
    # How far it is wound: a slot in the top with a pointer in it, worn bright round the edge by thumbs.
    t = at(0, 1.2965, -0.090, 0, -FACE)
    pierced(p, "steel", t @ at(0, 0, 0.0015), rounded(0.170, 0.064, 0.008, 3), [rounded(0.130, 0.024, 0.006, 3)], 0.004, 0.0008)
    p.box("shadow", t @ at(0, 0, 0.0002), (0.134, 0.028, 0.001), 0)
    p.box("tag_red", t @ at(-0.020, 0, 0.0018), (0.005, 0.022, 0.003), 0.0004)
    heads(p, t @ at(0, 0, 0.0035), [(-0.076, 0), (0.076, 0)], 0.007, 0)
    mark(p, at(0.030, 0.0205, 0.170, 0, -FACE), "toes1", 0.060, 0, 0.0012)
    p.done()


def wheel():
    """A crank ring, not a wheel to steer by: a bar bent round and welded, three flat spokes, and a peg just inside the rim to spin it by. Its middle is where
    the shaft comes out, and it turns about z. Nothing stands out from the rim: hands go over one another round it."""
    p = Raw("Wheel")
    f = at(0, 0, 0, 0, FACE)
    p.lathe("steel", f, [(0.0115, -0.050), (0.030, -0.050), (0.031, -0.049), (0.031, 0.012), (0.030, 0.013), (0.0115, 0.013)], 24)
    p.box("steel", at(0, 0, -0.019), (0.0230, 0.0230, 0.0630), 0)
    p.lathe("steel", f, [(0.024, 0.013), (0.024, 0.0165), (0, 0.0165)], 20)
    head(p, f @ at(0, 0.0165, 0), M16, gone=0)
    p.lathe("steel", f, [(0.0078, 0.0165), (0.0078, 0.0390), (0.0065, 0.0400), (0, 0.0400)], 12)
    p.lathe("tag_red", at(0, 0, 0.030, 0, FACE), [(0.235 + 0.0175 * math.cos(k * math.tau / 14), 0.0175 * math.sin(k * math.tau / 14)) for k in range(15)], 56)
    for k in range(3):  # flat, set down from the rim to the hub, and welded at both ends
        q = at(0, 0, 0, 0, 0, k * 120 + 90)
        rows = []
        for x, z, w in ((0.026, 0.000, 0.021), (0.060, 0.000, 0.020), (0.150, 0.021, 0.017), (0.221, 0.030, 0.017)):
            rows.append([q @ Vector((x, a, z + b)) for a, b in ((-w, -0.0040), (w, -0.0040), (w, 0.0040), (-w, 0.0040))])
        skin(p, "tag_red", rows)
        p.pipe("tag_red", [q @ Vector((0.2195, a, 0.030 + 0.0065)) for a in (-0.0185, 0.0185)], 0.0030, 0, 7)
        p.pipe("tag_red", [q @ Vector((0.0315, a, 0.0052)) for a in (-0.0200, 0.0200)], 0.0028, 0, 7)
    # Where the bar's two ends were joined: a bead nobody filed.
    q = at(0, 0, 0.030, 0, 0, 38) @ at(0.235, 0, 0)
    p.lathe("steel", q, [(0.0172, -0.0050), (0.0190, -0.0035), (0.0197, 0.0), (0.0188, 0.0035), (0.0172, 0.0052)], 14)
    # The peg, bolted through the first spoke.
    q = at(0, 0, 0, 0, 0, 90) @ at(0.186, 0, 0.0295, 0, FACE)
    p.lathe("steel", q, [(0.0130, 0), (0.0130, 0.004), (0.0060, 0.005), (0.0060, 0.012)], 16)
    p.lathe("rubber", q, [(0, 0.0560), (0.0110, 0.0560), (0.0140, 0.0530), (0.0145, 0.0400), (0.0125, 0.0230), (0.0130, 0.0110), (0.0115, 0.0085), (0.0060, 0.0085)], 18)
    p.lathe("steel", q @ at(0, -0.0125, 0, 0, 180), [(0.0094, 0), (0.0094, 0.0070), (0, 0.0075)], 6)
    p.done()


# --- the light the miners stood in the cut ------------------------------------------------------------------------------

def rig():
    """A flat head of twenty four lamps, with fins behind to throw off the heat, for there is no air to take it. It is tipped in a yoke of folded strap and stands
    on three legs of square tube that slide in one another. Red is the two clamps, for a hand to tip it by."""
    p, coat = Raw("Rig"), "mill_yellow"
    h, many = at(0, 1.68, 0), (6, 4)
    wide, high = 0.640, 0.405
    loft(p, coat, h, [(wide - 0.010, high - 0.010, 0.016, -0.020), (wide, high, 0.018, -0.016), (wide, high, 0.018, 0.070), (wide - 0.004, high - 0.004, 0.017, 0.073)], n=3)
    pierced(p, "hand_dark", h @ at(0, 0, 0.0770), rounded(wide - 0.026, high - 0.026, 0.012, 3), [rounded(0.556, 0.320, 0.008, 3)], 0.010, 0.0015)
    heads(p, h @ at(0, 0, 0.0820), [(x, y) for x in (-0.286, 0.286) for y in (-0.150, 0.0, 0.150)] + [(x, y) for x in (-0.140, 0.140) for y in (-0.172, 0.172)], M8, 0.04)
    p.box("hand_dark", h @ at(0, 0, 0.0740), (0.560, 0.324, 0.004), 0)
    dx, dy = 0.0910, 0.0780
    for i in range(many[0]):
        for j in range(many[1]):
            c = h @ at((i - 2.5) * dx, (j - 1.5) * dy, 0)
            r = c @ at(0, 0, 0.0755, 0, FACE)  # a bright cup, and the lamp itself no wider than a thumb in the bottom of it
            p.lathe("alu", r, [(0.0375, 0.0), (0.0360, 0.0095), (0.0150, 0.0020)], 10)
            p.lathe("beam", r, [(0.0150, 0.0024), (0, 0.0024)], 10)
    # Behind it, the fins, and in the middle of them the box its lead goes in at.
    for k in range(21):
        x = (k - 10) * 0.029
        if abs(x) > 0.075:
            p.slab(coat, h @ at(x, 0, 0, 90), [(0.018, -0.180), (0.100, -0.160), (0.112, -0.148), (0.112, 0.148), (0.100, 0.160), (0.018, 0.180)], 0.0030, 0.0006)
    b = h @ at(0, 0, -0.018, 180)
    folded(p, "hand_dark", b, (0.136, 0.300), 0.105)
    heads(p, b @ at(0, 0, 0.105), [(s * 0.054, y) for s in (-1, 1) for y in (-0.136, 0.0, 0.136)], M8, 0)
    word(p, b @ at(0, 0.086, 0.105), "w400", 6)
    # The yoke: 5 mm strap 50 wide, folded at two corners, its clamps outside.
    y0, out, t = 1.396, 0.352, 0.005
    for s in (-1, 1):
        p.slab("cast_dark", at(s * (out - t / 2), 0, -0.010, 90), [(-0.025, y0), (0.025, y0), (0.025, 1.690), (0.015, 1.712), (-0.015, 1.712), (-0.025, 1.690)], t, 0.001)
        w = h @ at(s * out, 0, -0.010, 0, 0, -90 * s)
        p.lathe("steel", w, [(0.024, -0.034), (0.024, -0.005), (0, -0.005)], 18)
        p.lathe("steel", w, [(0.024, 0), (0.024, 0.004), (0.010, 0.004), (0.010, 0.050), (0, 0.050)], 18)
        # A clamp: a hub, and a flat lever cast on it that can be turned with a glove on.
        p.lathe("tag_red", w, [(0, 0.044), (0.019, 0.044), (0.021, 0.042), (0.021, 0.014), (0.019, 0.012), (0.010, 0.012)], 20)
        p.slab("tag_red", w @ at(0, 0.036, 0, (24, -38)[s > 0], FACE), [(-0.014, -0.012), (-0.010, 0.082), (0.0, 0.090), (0.010, 0.082), (0.014, -0.012)], 0.014, 0.003)
    p.box("cast_dark", at(0, y0 + t / 2, -0.010), (out * 2, t, 0.050), 0.001)
    # The mast and the head of the three legs.
    p.lathe("cast_dark", at(0, 1.396, -0.010), [(0, -0.052), (0.036, -0.052), (0.036, -0.016), (0.044, -0.012), (0.044, 0.0), (0, 0.0)], 26)
    head(p, at(0, y0 + t, -0.010), M16, gone=0)
    p.box("cast_dark", at(0, 1.150, -0.010), (0.040, 0.420, 0.040), 0.0015)
    p.box(coat, at(0, 0.980, -0.010), (0.050, 0.220, 0.050), 0.0015)
    pin(p, at(0, 1.060, 0.016, 0, FACE), 0.060)
    p.lathe("cast_dark", at(0, 0.880, -0.010), [(0, -0.046), (0.074, -0.046), (0.078, -0.042), (0.078, -0.030), (0.052, -0.022), (0.052, 0.030), (0.072, 0.036), (0.072, 0.046), (0, 0.048)], 30)
    for k in range(3):
        q = at(0, 0, 0, k * 120 + 90)
        a, b = Vector((0, 0.850, 0.080)), Vector((0, 0.048, 0.480))
        way, long = (b - a).normalized(), (b - a).length
        side, thick = Vector((1, 0, 0)), way.cross(Vector((1, 0, 0)))
        for r, u, v, mat in ((0.0200, 0.0, 0.56, coat), (0.0155, 0.50, 1.0, "steel")):
            rows = [[q @ (a + way * long * m + side * r * i + thick * r * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for m in (u, v)]
            skin(p, mat, rows)
        m = a + way * long * 0.535
        w = q @ at(*m) @ aim(Vector(), way).to_3x3().to_4x4()
        p.box("cast_dark", w, (0.0480, 0.0500, 0.0480), 0.002)
        pin(p, w @ at(0.0240, 0, 0, 0, 0, -90), 0.056)
        for s in (-1, 1):  # two ears, the bolt it swings on
            p.slab("cast_dark", q @ at(s * 0.0245, 0, 0, 90), [(-0.040, 0.838), (-0.100, 0.822), (-0.106, 0.850), (-0.096, 0.872), (-0.040, 0.888)], 0.007, 0.001)
        p.lathe("steel", q @ at(0, 0.850, 0.086, 0, 0, 90), [(0, -0.040), (0.0110, -0.040), (0.0110, -0.029), (0.0065, -0.028), (0.0065, 0.028), (0.0110, 0.029), (0.0110, 0.040), (0, 0.040)], 6)
        # A foot like a plate, with the ball it turns on, and a stay that stops the legs from sliding out.
        p.lathe("steel", q @ at(0, 0, 0.4835), [(0, 0), (0.092, 0), (0.095, 0.003), (0.095, 0.006), (0.040, 0.012), (0.026, 0.020), (0.026, 0.040), (0.019, 0.052), (0, 0.054)], 24)
        for d in range(3):
            head(p, q @ at(0, 0, 0.4835, d * 120 + 60) @ at(0.066, 0.0085, 0), M8, gone=0)
        c = a + way * long * 0.40
        p.box("steel", q @ aim((0, 0.560, 0.040), c), (0.020, (c - Vector((0, 0.560, 0.040))).length, 0.004), 0.0006)
    p.lathe("cast_dark", at(0, 0.560, 0), [(0, -0.012), (0.046, -0.012), (0.046, 0.012), (0, 0.012)], 6)
    # Its lead: out of the box, a slack loop, down one leg in clips, and away over the deck to a bare end.
    q = at(0, 0, 0, 210)
    a, b = Vector((0, 0.850, 0.080)), Vector((0, 0.048, 0.480))
    way = (b - a).normalized()
    off = way.cross(Vector((1, 0, 0))) * -0.030
    run = [q @ (a + (b - a) * m + off * (1.0 if off.y > 0 else -1.0)) for m in (0.10, 0.30, 0.52, 0.78, 0.95)]
    p.pipe("rubber", [Vector((0, 1.550, -0.080)), Vector((0, 1.490, -0.085)), Vector((-0.030, 1.300, -0.210)), Vector((-0.040, 1.050, -0.170)), *run, Vector((-0.300, 0.012, -0.440)), Vector((-0.300, 0.012, -0.500)), Vector((-0.300, 0.030, -0.545)), Vector((-0.300, 0.030, -0.570))], 0.0100, 0.045, 10)
    p.lathe("steel", at(0, 1.552, -0.080), [(0.017, -0.020), (0.017, -0.006), (0.020, -0.004), (0.020, 0.006), (0.010, 0.006)], 6)
    for c in (run[1], run[3]):
        w = q @ aim(Vector(), way)
        w.translation = c
        p.lathe("strap", w, [(0.0100, -0.009), (0.0118, -0.009), (0.0118, 0.009), (0.0100, 0.009)], 12)
    b = at(-0.300, 0, -0.600)  # where it is fed from: a box on the deck with a lid
    p.box("cast_dark", b @ at(0, 0.034, 0), (0.130, 0.068, 0.080), 0.004)
    p.box(coat, b @ at(0, 0.0695, 0), (0.122, 0.003, 0.072), 0.0006)
    heads(p, b @ at(0, 0.071, 0, 0, -FACE), [(x, y) for x in (-0.051, 0.051) for y in (-0.027, 0.027)], 0.010, 0)
    p.lathe("steel", b @ at(0, 0.030, 0.038, 0, FACE), [(0, 0), (0.019, 0), (0.019, 0.012), (0.017, 0.017), (0.0105, 0.022)], 6)
    p.done()


def pin(p, w, long):
    """A pin through two tubes, with a ring in its head to pull it by. It goes in along -y of `w`."""
    p.lathe("steel", w, [(0, 0.012), (0.0085, 0.012), (0.0095, 0.010), (0.0095, 0.002), (0.0055, 0.0), (0.0055, -long), (0.0040, -long - 0.003), (0, -long - 0.003)], 12)
    p.pipe("steel", [w @ Vector((0.012 * math.cos(a), 0.018 + 0.012 * math.sin(a), 0)) for a in [math.radians(-70 + 40 * k) for k in range(9)]], 0.0016, 0, 6)


# --- small plates that are put on machines of the older sort ---------------------------------------------------------------

STORES = ("Metal", "Copper", "Chips", "Resin")


def plates():
    """What is struck and what is read on the ship's own two mouths, which were drawn without words: a palm plate each, a word under every window, and the
    line reel's one rule. mill/mill_map.gd says where."""
    for n, name in (("PalmMaw", "reclaim"), ("PalmGive", "bed")):
        p = Raw(n)
        palm(p, at(), name)
        p.done()
    for n in STORES:
        p = Raw(f"Sign{n}")
        shell(p, "hand_dark", at(0, 0, 0.0015), (0.200, 0.058, 0.003), 0.004, 0.0006)
        word(p, at(0, 0, 0.003), n.lower(), 20)
        heads(p, at(0, 0, 0.003), [(-0.088, 0), (0.088, 0)], 0.007, 0)
        p.done()
    p = Raw("LinePlate")
    high = 0.082
    wide = high * fit.MARKS["clip"][4]
    shell(p, "hand_dark", at(0, 0, 0.0015), (wide + 0.022, high + 0.022, 0.003), 0.006, 0.0006)
    mark(p, at(0, 0, 0.003), "clip", high, lift=0.0006)
    heads(p, at(0, 0, 0.003), [(s * (wide / 2 + 0.005), t * (high / 2 + 0.005)) for s in (-1, 1) for t in (-1, 1)], 0.0055, 0)
    p.done()


# Where each stands in the hall (mill/mill_map.gd).
STANDS = {
    "Pilot": [(-5.0, 0, 17.5, -90)],
    "Drive": [(3.2, 0, 37.55, 0)],
    "ColdWall": [(6.95, 0, 25.2, 180)],
    "Post": [(-5.4, 0, 43.0, -90), (-11.6, 0, 66.0, 90)],
    "Stand": [(-15.4, 0, 42.4, 90)],
    "PanelLid": [(-15.4, 0, 42.4, 90)],
    "Lever": [(24.0, 1.0, 12.0, 0)],
    "Socket": [(24.5, 1.0, 12.0, 0)],
    "SocketRing": [(24.5, 1.0, 12.0, 0)],
    "SlotRing": [(24.5, 2.0, 12.0, 0)],
    "SocketCap": [(24.5, 1.0, 12.0, 0)],
    "Sight": [(14.4, 0, 49.9, -90)],
    "FlaskStand": [(4.6, 0, 24.8, 180)],
    "Windlass": [(26.0, 0, 12.0, 0)],
    "Wheel": [(28.0, 1.12, 12.0, 0)],
    "Rig": [(30.0, 0, 12.0, 0)],
    "LinePlate": [(32.0, 1.0, 12.0, 0)],
    **{n: [(24.0 + k, 1.0, 14.0, 0)] for k, n in enumerate(("PalmMaw", "PalmGive", "SignMetal", "SignCopper", "SignChips", "SignResin"))},
}


def main(out):
    start()
    marks_of("boards")
    pilot()
    drive()
    cold_wall()
    socket()
    post()
    panel_parts()
    sight()
    flask_stand()
    windlass()
    wheel()
    rig()
    plates()
    bpy.context.scene["outside"] = OUTSIDE
    finish(out, STANDS, (), PAGES, [])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
