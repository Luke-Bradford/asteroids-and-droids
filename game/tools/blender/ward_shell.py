"""What the ward of the Parasol is lined with: walls, roof, floor, the light in the roof, the lobby and the inner face of its door.

blender --background --factory-startup --python tools/blender/ward_shell.py -- <work.blend>
Nought is on the deck in the middle of the aisle (MID across), and z is the ward's own, so what is used once is drawn where it is. What is used
over and over is drawn round the middle of its bay, for the wall one sees at -x; turned half round it is the wall opposite. Where everything goes is
worked out here, in `stands`, and written beside the pieces for halls/ward_shell.gd. The boxes that light and bodies meet are in MillParasol.

NAME          The long room.
WHAT IT DOES  Kept twenty-four people cold and quiet, and let somebody sit beside each of them.
REAL TRADE    A night ward, inside a ship. A ship's side is frames, a gap, and a lining that takes no load; a cold store is the same with more in the
              gap. Real: both. Stretched: only how cold the deck under it is.
HOW           The cold comes from underneath. Below her deck is the dark side of the hull, at some 90 K; a copper root goes down to it under the foot
              of each bed, and stands a hand's breadth clear of the deck all round, packed with foil. Round each root the floor sheet has gone pale
              and cracked, for it was cold on one side and warm on the other for years. The air was kept as in any cool bedroom. It came along the
              one long duct in the shoulder of the roof, on both sides, and down through a flat slot over each bed's head, too slow to hear.
              Nothing else comes to a bed: no pipe, no wire but the one that is pulled by hand.
THE ROOF LIGHT  Nobody was woken by a lamp. For the last of the eighteen hours a strip of day was let in over the aisle, sent down by a mirror at
              the rim of the shade, so that the first thing anybody saw was the far side of a sunny floor. It is a metre wide and 28 long, in panes
              between her rafters.
HOW IT WAS SHUT  By boards faced with foil on the sun's side and felt on the other, one to a bay, that slide across on the lower lips of the
              rafters. Each has a cord, down the frame to a cleat at the height of a chest. All stand open now, for the last thing they did here
              was wake people; one has come off its lip.
AT NIGHT      Nine nurses, one always sitting down. So: felt overhead; a floor in one sheet, turned up at the walls, with nothing to trip on; lamps no
              higher than a knee; a wire along each wall with a red loop to each bed, that drops a flag on a board by the door, without a bell.
WHY SO        Painted plate rings, and people half awake hear everything. The first winter there were carpets of felt on the deck and they held the
              damp of breath, and froze to it.
WHO MINDED IT They went round by touch in the dark, from frame to frame. Every frame on the aisle's side is bare to the metal at one height.
A HUNDRED YEARS LATER   No air and no damp, so nothing has rusted and nothing has fallen but what was knocked. A metre of floor down the middle has gone
              pale in the sun, all but the bars of the roof light, which lie across it in dark lines. Lockers stand open as they were emptied.
THE PLAYER    Comes in under a low roof between coats, and then the roof goes up. Follows the pale strip, and the lights and darks across it, down
              to somebody sitting at the end.
SEEN FROM 20 M   A row of thin arches going away, and a slot of brightness down the spine of them.
SEEN FROM 1 M    Paint gone where hands closed. A pencilled pulse on the wall beside a bed. One floor plate up, and copper going down into foil.
SOUND         None. Awake: feet on sheet floor, a board running on felt.
LEAVES OUT    Tiles, a painted band at the height of a hand, curtains on rails round beds, tubes, jars, a red cross, a clock, a screen.

    The walker went in under the coats and stopped, because the roof had gone. It was only higher. Thin ribs went up both walls and met over a slot
    of black sky, one after another after another, and under the slot lay a pale road with dark lines across it. It put a foot on the pale part and
    took it off again. On the nearest rib the paint was gone, at the height of its own hand. It laid its hand there, and it fitted; so it went to the
    next, and that was worn as well, and the next. Somebody had gone down this room every night with their eyes shut, so as not to wake anybody. By a
    bed they had stopped and written on the wall, very small: *pulse 3. pulse 3. pulse 4!* Nothing had been written after that. The hand went on to
    the next rib. At the end of the road, on the left, somebody was sitting.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, curve, lofted, moulded, pierced, rounded, skin  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from ward import ready  # noqa: E402

MID = 39.7  # of the aisle, across the ship, in the measures of the spec
PITCH, FIRST, BAYS = 2.5, 9.3, 12  # the beds' own: halls/ward_set.gd
WALL, RIB = 3.63, 3.43  # from the middle to the lining, and to the edge of a frame
TOP, KNEE, SLOT = 2.84, 0.60, 0.50  # under a rafter at the wall, how round its corner is, half the roof light
LINING = 3.045  # the roof between rafters
OPEN = (-17.2, 11.0)  # from where to where there is a slot in the roof
END, DOOR, BACK = -20.2, 12.6, 17.8  # the far wall, the near face of the wall with the opening, and the lobby's last
LOW = 2.52  # the lobby's roof
GAP = (-1.1, 1.1)  # the way through, across
SEAMS = (-1.86, -0.62, 0.62, 1.86)  # where one length of floor was welded to the next
ROOT = WALL - 0.03 - 1.79  # how far from the middle a bed's copper goes down
SHELL, ROOM, SIGNS = "bays", "room", "signs"
CREAM, FRAME, FELT, SHEET, COVE, LOCKER = "long_cream", "long_frame", "long_felt", "long_floor", "long_cove", "long_locker"


# --- how it is made ------------------------------------------------------------------------------------------

def dot(p, where, r=0.0055):
    """The head of a screw, sunk flush, facing +z. There are a thousand, so each is painted."""
    x, y = where.translation.x + where.translation.z, where.translation.y
    mark(p, where, f"screw{int(abs(x * 97 + y * 61)) % 4 + 1}", r * 2.6, 57.0 * x + 131.0 * y, 0.0004, laid=True)


def bolt(p, where, r, mat="steel"):
    """One that stands up, facing +z."""
    skin(p, mat, [[where @ Vector((math.cos(k * math.tau / 6) * r * a, math.sin(k * math.tau / 6) * r * a, z * r)) for k in range(6)] for a, z in ((1.0, 0.0), (0.9, 0.62))], ends=False)
    f = p.bm.faces.new([p.bm.verts.new(where @ Vector((math.cos(k * math.tau / 6) * r * 0.9, math.sin(k * math.tau / 6) * r * 0.9, 0.62 * r))) for k in range(6)])
    f.material_index = p._slot(mat)
    p.inward.append((f, where @ Vector((0, 0, 4))))


def cord(p, mat, pts, r, sides=4):
    """What is thin and hangs: a rope, a wire, a loop."""
    pts, side, rings = [Vector(q) for q in pts], None, []
    for k, c in enumerate(pts):
        way = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if side is None else side
        side = (side - way * side.dot(way)).normalized()
        rings.append([c + (side * math.cos(a) + way.cross(side) * math.sin(a)) * r for a in (t * math.tau / sides for t in range(sides))])
    skin(p, mat, rings, smooth=True)


def behind(p, w, wide, y0, y1, cuts=(), flat_=(), z=-0.003):
    """The dark there is between two sheets of lining and round the edge of them: only so much of it as can be seen."""
    for x in (-wide / 2, *cuts, wide / 2):
        flat(p, w @ at(x, (y0 + y1) / 2), 0.030, y1 - y0, "shadow", z)
    for y in (y0, *flat_, y1):
        flat(p, w @ at(0, y), wide, 0.030, "shadow", z)


def sheet(p, where, w, h, seed, mat=CREAM, corner=0.05, rim=0.034, rise=0.012, bow=0.0045, every=0.62, n=1, dots=True):
    """One sheet of lining facing +z, screwed down round its rim, its middle pressed up so that it does not drum. It was flat when it was made; it is
    not now."""
    push = Vector((seed * 1.31, seed * 0.77, 2.0))
    lines = [(w, h, 0.004, -0.004), (w - 0.002, h - 0.002, 0.004, 0.003), (w - rim * 2, h - rim * 2, corner, 0.003),
             (w - rim * 2 - rise * 3.4, h - rim * 2 - rise * 3.4, corner * 0.8, 0.003 + rise * 0.88), (w - rim * 2 - rise * 5.6, h - rim * 2 - rise * 5.6, corner * 0.7, 0.003 + rise)]
    rows = [[Vector((x, y, z)) for x, y in rounded(a, b, c, n)] for a, b, c, z in lines]
    last = rows[-1]
    for t in (0.72, 0.36) if w * h > 1.2 else (0.55,):
        rows.append([Vector((q.x * t, q.y * t, q.z - bow * (1 - t * t) + bow * 0.9 * noise.noise(Vector((q.x * t * 1.3, q.y * t * 1.3, 0)) + push))) for q in last])
    lofted(p, mat, [[where @ q for q in r] for r in rows], True, where @ Vector((0, 0, 40)))
    # The middle is of one piece with what is round it, or its edge would show in the light.
    p.bm.verts.ensure_lookup_table()
    mine = [min(p.bm.verts[-3 * len(last):], key=lambda v: (v.co - where @ q).length_squared) for q in rows[-1]]
    f = p.bm.faces.new(mine)
    f.material_index, f.smooth = p._slot(mat), True
    p.inward.append((f, where @ Vector((0, 0, 40))))
    if dots:
        a, b = w / 2 - rim * 0.5, h / 2 - rim * 0.5
        nx, ny = max(1, round(a * 2 / every)), max(1, round(b * 2 / every))
        for x, y in {(round(-a + a * 2 * k / nx, 4), s * b) for k in range(nx + 1) for s in (-1, 1)} | {(s * a, round(-b + b * 2 * k / ny, 4)) for k in range(1, ny) for s in (-1, 1)}:
            dot(p, where @ at(x, y, 0.003))


def flat(p, where, w, h, mat, z=0.0):
    f = p.bm.faces.new([p.bm.verts.new(where @ Vector((x * w / 2, y * h / 2, z))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    f.material_index, f.smooth = p._slot(mat), False
    p.inward.append((f, where @ Vector((0, 0, 40))))


def cased(p, mat, w, rows):
    """The outside of a case and the rim round its mouth, that is open: rows of points in `w`'s own measures, its mouth to +z."""
    slot, vs = p._slot(mat), [[p.bm.verts.new(w @ q) for q in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            f = p.bm.faces.new([a[i], a[j], b[j], b[i]])
            f.material_index, f.smooth = slot, True
            c = f.calc_center_median()
            mid = sum((v.co for v in vs[0]), Vector()) / len(vs[0])
            up = w.to_3x3() @ Vector((0, 0, 1))
            p.inward.append((f, c + (c - mid - up * (c - mid).dot(up)).normalized() + up * 1.2))


def drawn(p, mat, line, z0, z1, to, cuts=1):
    """One line, across the ship and up, drawn out along her; seen from the side `to` is on."""
    rows = [[Vector((x, y, z0 + (z1 - z0) * k / cuts)) for x, y in line] for k in range(cuts + 1)]
    lofted(p, mat, rows, False, Vector((*to, (z0 + z1) / 2)))


def arch(n=8):
    """The inner edge of a frame, from the deck up the wall at -x and over to the roof light."""
    c = (-RIB + KNEE, TOP - KNEE)
    turn = [(c[0] - KNEE * math.cos(k * math.pi / 2 / n), c[1] + KNEE * math.sin(k * math.pi / 2 / n)) for k in range(n + 1)]
    return [(-RIB, 0.0), *turn, (-SLOT, TOP + 0.06)]


def out_of(line, k):
    """Which way is out of the room there."""
    a, b = Vector(line[max(0, k - 1)]), Vector(line[min(len(line) - 1, k + 1)])
    d = (b - a).normalized()
    return Vector((-d.y, d.x))


def rib():
    """One of her frames as it goes up the wall and over: a web with holes, to be light, and a lip along its edge, folded back and spot-welded."""
    p, line = Raw("Rib"), arch()
    lip = [(-0.056, 0.0), (0.056, 0.0), (0.063, 0.004), (0.063, 0.024), (-0.063, 0.024), (-0.063, 0.004)]
    skin(p, FRAME, [[Vector((*(Vector(line[k]) + out_of(line, k) * d), z)) for z, d in lip] for k in range(len(line))], ends=False)
    edge = [Vector(line[k]) + out_of(line, k) * 0.008 for k in range(len(line))]
    outline = [tuple(q) for q in edge] + [(-SLOT, LINING + 0.03), (-WALL - 0.01, LINING + 0.03), (-WALL - 0.01, 0.0)]
    holes = [[(-RIB - 0.098 + a, y + b) for a, b in rounded(0.076, h, 0.030, 1)] for y, h in ((0.66, 0.36), (1.30, 0.36), (1.94, 0.36))]
    holes += [[(x + a, 2.958 + b) for a, b in rounded(0.30, 0.078, 0.030, 1)] for x in (-2.25, -1.75, -1.25, -0.83)]
    pierced(p, FRAME, at(), outline, holes, 0.012, 0.0)
    p.box(FRAME, at(-RIB - 0.085, 0.007, 0), (0.25, 0.014, 0.25), 0)
    for z in (-0.09, 0.09):
        bolt(p, at(-RIB + 0.012, 0.014, z, 0, -90), 0.012)
    return p


DUCT = [(-WALL + 0.005, 2.215), (-WALL + 0.11, 2.205), (-RIB - 0.062, 2.212), (-RIB - 0.044, 2.24)]
DUCT += [(-RIB + KNEE - (KNEE + 0.044) * math.cos(a), TOP - KNEE + (KNEE + 0.044) * math.sin(a)) for a in (math.radians(d) for d in (15, 30, 45, 60, 75, 90))]
DUCT += [(-2.62, TOP + 0.049), (-2.605, TOP + 0.066), (-2.602, LINING + 0.005)]


def duct(p, z0, z1, strap=(), mouth=None):
    """The shoulder of the roof, with the air in it. `strap`: where two lengths meet. `mouth`: over whose head it comes out."""
    drawn(p, COVE, DUCT, z0, z1, (0, 1.2))
    seam(p, (z0 + z1) / 2, z1 - z0)
    for z in strap:
        band = [Vector(q) for q in DUCT[2:-2]]
        for a, b, d in ((z - 0.026, z + 0.026, 0.004),):
            rows = [[Vector((*(q + (Vector((0, 1.2)) - q).normalized() * e), t)) for q in band] for t, e in ((a, 0.0), (a + 0.003, d), (b - 0.003, d), (b, 0.0))]
            lofted(p, COVE, rows, False, Vector((0, 1.2, z)))
        for k in (2, 5):
            q = DUCT[k + 1]
            w = Vector((0, 1.2)) - Vector(q)
            dot(p, at(q[0], q[1], z, 0, 0) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ at(pitch=-math.degrees(math.atan2(w.y, w.x))) @ at(0, 0, 0.004), 0.006)
    if mouth is not None:
        x = -WALL + 0.10
        flat(p, at(x, 2.2035, mouth, 90, 90), 0.86, 0.052, "shadow")
        for s in (-1, 1):
            p.box("alu", at(x + s * 0.030, 2.202, mouth), (0.008, 0.012, 0.90), 0)
            p.box("alu", at(x, 2.202, mouth + s * 0.445), (0.068, 0.012, 0.010), 0)
        for k in range(3):
            p.box("alu", at(x, 2.206, mouth + (k - 1) * 0.225), (0.052, 0.010, 0.003), 0)
        p.box("alu", at(x + 0.012, 2.193, mouth + 0.30), (0.012, 0.022, 0.030), 0)  # what turns it down


def row(p, w, high, long):
    """The screws along a strip `long` metres long: as much of the mark as that takes."""
    much = min(1.0, long / (high * fit.MARKS["row"][4]))
    mark(p, w, "row", high, 0, 0.0004, laid=True)
    f = p.inward[-1][0]
    u0, u1 = fit.MARKS["row"][0], fit.MARKS["row"][2]
    for l, x in zip(f.loops, (-1, 1, 1, -1)):
        l.vert.co = l.vert.co - (w.to_3x3() @ Vector((x * high * fit.MARKS["row"][4] / 2 * (1 - much), 0, 0)))
        l[p.marked].uv.x = u0 + (u1 - u0) * (much if x > 0 else 0)


def seam(p, z, long):
    """Where the shoulder meets the wall: a strip over the joint with a row of screws in it, and the one pipe there is, with the wires for the lamps in."""
    x, y = -WALL + 0.018, 2.168
    p.box("alu", at(x - 0.008, y, z), (0.010, 0.040, long), 0)
    row(p, at(x - 0.0028, y, z, 90), 0.036, long)
    cord(p, "alu", [(x + 0.016, 2.132, z - long / 2), (x + 0.016, 2.132, z + long / 2)], 0.0105, 5)
    for k in range(max(1, round(long / 1.7))):
        c = z - long / 2 + long * (k + 0.5) / max(1, round(long / 1.7))
        p.box("steel", at(x + 0.014, 2.136, c + 0.11), (0.030, 0.044, 0.022), 0)


def skirt(p, z0, z1):
    """The floor turned up at the wall, a strip along its edge, and over that the trunk the wires for the night lamps are in."""
    drawn(p, SHEET, [(-WALL + 0.075, 0.002), (-WALL + 0.040, 0.010), (-WALL + 0.016, 0.034), (-WALL + 0.010, 0.070), (-WALL + 0.010, 0.128)], z0, z1, (0, 1.2))
    drawn(p, "alu", [(-WALL, 0.124), (-WALL + 0.040, 0.124), (-WALL + 0.044, 0.130), (-WALL + 0.044, 0.196), (-WALL + 0.040, 0.202), (-WALL, 0.202)], z0, z1, (0, 0.164))


def wall_at(z=0.0, y=0.0, off=0.0):
    """On the lining of the wall at -x, facing the aisle: x runs to -z, toward the far end."""
    return at(-WALL + off, y, z, 90)


def locker(p, w, open_=True, seed=1, left=None):
    """Where they kept what each had on when they came: flat, over the bed's head. Its front lets down on two tapes."""
    wide, high, deep = 1.06, 0.40, 0.150
    outer = lambda s, z: [Vector((x, y, z)) for x, y in rounded(wide - s * 2, high - s * 2, 0.030 - s * 0.5, 2)]
    if not open_:
        cased(p, LOCKER, w, [outer(0, 0), outer(0, deep - 0.008), outer(0.003, deep - 0.002), outer(0.010, deep), outer(0.030, deep)])
        sheet(p, w @ at(0, 0.004, deep + 0.004), wide - 0.034, high - 0.040, seed, LOCKER, rim=0.012, rise=0.004, corner=0.02, bow=0.002, n=1, dots=False)
        for s in (-1, 1):
            p.box("steel", w @ at(s * 0.36, -high / 2 + 0.018, deep + 0.004), (0.070, 0.014, 0.010), 0)
        flat(p, w @ at(0, high / 2 - 0.052, deep + 0.0165), 0.16, 0.030, "shadow")
        p.box("long_loop", w @ at(0, high / 2 - 0.066, deep + 0.021, 0, 8), (0.036, 0.060, 0.005), 0)
        return
    inside = lambda z: [Vector((x, y, z)) for x, y in rounded(wide - 0.040, high - 0.040, 0.020, 2)]
    rows = [outer(0, 0), outer(0, deep - 0.006), outer(0.004, deep), outer(0.016, deep), inside(deep - 0.004)]
    cased(p, LOCKER, w, rows)
    lofted(p, LOCKER, [[w @ q for q in inside(deep - 0.004)], [w @ q for q in inside(0.012)]], True, w @ Vector((0, 0, 0.08)))
    flat(p, w @ at(0, 0, 0.012), wide - 0.05, high - 0.05, LOCKER)
    p.box(LOCKER, w @ at(0.17, 0, 0.074), (0.008, high - 0.042, 0.124), 0)
    q = w @ at(0, -high / 2 + 0.012, deep + 0.006, 0, 5 + seed % 3)  # down it hangs
    sheet(p, q @ at(0, -0.19, 0.010), wide - 0.034, high - 0.044, seed + 5, LOCKER, rim=0.026, rise=-0.004, corner=0.02, bow=0.002, n=1, dots=False)
    p.box("long_loop", q @ at(0, -0.374, 0.006, 0, 0), (0.036, 0.058, 0.005), 0)
    for s in (-1, 1):  # the tapes, slack
        a, b = w @ Vector((s * (wide / 2 - 0.045), -0.02, deep - 0.02)), q @ Vector((s * (wide / 2 - 0.045), -0.13, 0.016))
        line = [a, a.lerp(b, 0.35) + (w.to_3x3() @ Vector((s * 0.006, -0.035, 0.048))), a.lerp(b, 0.75) + (w.to_3x3() @ Vector((0, -0.055, 0.036))), b]
        side = w.to_3x3() @ Vector((0.009, 0, 0))
        lofted(p, "long_tape", [[c - side, c + side] for c in curve(line, 0.11)], False, w @ Vector((0, 0, 3)))
    if left:
        left(w @ at(0, -high / 2 + 0.020, 0.078))


def bundle(p, where, w, d, layers, seed, mat):
    """A blanket folded square, `layers` thick, its folds to +z."""
    q, h = random.Random(seed), 0.0145
    line = [(-d / 2, 0.0)]
    for k in range(layers):
        o = q.uniform(-0.006, 0.004)
        line += [(d / 2 - 0.008 + o, h * k + 0.001), (d / 2 + 0.002 + o, h * (k + 0.55))]
    line += [(d / 2 - 0.008, h * layers), (-d / 2, h * layers)]
    turn = q.uniform(-1.6, 1.6)
    rows = [[where @ at(0, 0, 0, turn) @ Vector((x * w / 2, y + 0.003 * math.sin(x * 2.3 + seed) * (y > 0.01), z + 0.004 * math.sin(x * 3.1 + seed * 1.7))) for z, y in line] for x in (-1.0, 0.0, 1.0)]
    skin(p, mat, rows)


def wire(p, z0, z1, drop=0.66):
    """Pulled at a bed, it lets a flag fall by the door. It needs no current and rings no bell."""
    x, y = -WALL + 0.078, 2.10
    cord(p, "cable_pale", [(x, y, z0), (x, y - 0.006, (z0 + z1) / 2), (x, y, z1)], 0.0032, 3)
    if drop is None:
        return
    p.box("steel", at(-WALL + 0.045, y + 0.002, drop), (0.080, 0.046, 0.020), 0)
    cord(p, "cable_pale", [(x, y, drop), (x + 0.004, 1.62, drop + 0.006), (x, 1.235, drop)], 0.0028, 3)
    c = [(0.0, 0.0), (0.020, -0.035), (0.036, -0.078), (0.030, -0.112), (0.003, -0.126), (-0.027, -0.113), (-0.035, -0.080), (-0.019, -0.036), (0.0, 0.0)]
    cord(p, "long_loop", [(x + 0.002, 1.238 + b, drop + a) for a, b in c], 0.0062)


EDGE = PITCH / 2 - 0.010  # a bay's own, short of the webs
PANELS = (0.206, 2.196)  # from the trunk to the duct


def bay(name, kind, seed):
    p = Raw(name)
    q = random.Random(seed)
    skirt(p, -EDGE, EDGE)
    low, high = PANELS
    mid, tall = (low + high) / 2, high - low
    cuts, flats = {"shut": ((-0.36,), ()), "split": ((), (1.335,)), "gone": ((0.0,), ())}.get(kind, ((), ()))
    behind(p, wall_at(), EDGE * 2, low, high, cuts, flats)
    if kind == "whole":
        sheet(p, wall_at(0, mid), EDGE * 2 - 0.008, tall - 0.006, seed, n=2)
        locker(p, wall_at(0, 1.700, 0.014), True, seed)
    elif kind == "shut":
        for z0, z1 in ((-EDGE, 0.36), (0.36, EDGE)):
            sheet(p, wall_at((z0 + z1) / 2, mid), z1 - z0 - 0.008, tall - 0.006, seed + z0, n=2)
        locker(p, wall_at(0, 1.700, 0.014), False, seed)
    elif kind == "split":
        for y0, y1 in ((low, 1.335), (1.335, high)):
            sheet(p, wall_at(0, (y0 + y1) / 2), EDGE * 2 - 0.008, y1 - y0 - 0.006, seed + y0, n=2)

        def cap(w):  # somebody's folded scarf, not wanted any more
            bundle(p, w @ at(-0.26, 0, 0), 0.24, 0.10, 3, seed, "wool_blue")
        locker(p, wall_at(0, 1.700, 0.014), True, seed, cap)
    else:  # taken down: they were short of flat things to carry people on
        sheet(p, wall_at(-0.62, mid), EDGE - 0.012, tall - 0.006, seed, n=2)
        for y in (0.62, 1.24, 1.86):
            p.box(FRAME, wall_at(0.62, y, 0.0) @ at(0, 0, -0.022), (EDGE - 0.01, 0.040, 0.018), 0.003)
        w = wall_at(0.62, mid, -0.020)
        push = Vector((seed, 3.0, 1.0))
        rows = [[w @ Vector(((i / 12 - 0.5) * (EDGE - 0.01), (j / 14 - 0.5) * tall, 0.012 * noise.noise(Vector((i * 0.55, j * 0.5, 0)) + push) - 0.004)) for i in range(13)] for j in range(15)]
        lofted(p, "long_foil", rows, False, w @ Vector((0, 0, 40)))
        for k in range(4):
            for s in (-1, 1):
                dot(p, wall_at(0.62 + s * (EDGE / 2 - 0.02), low + 0.10 + k * 0.60, 0.002), 0.004)
        locker(p, wall_at(-0.62, 1.700, 0.014) @ at(0, 0, 0), False, seed)
    duct(p, -EDGE, EDGE, (0.58 if kind in ("whole", "split") else -0.44,), 0.0 if kind != "gone" else -0.40)
    wire(p, -PITCH / 2, PITCH / 2, 0.68 if kind != "gone" else 0.30)
    # The wear of one bay is on every wall made like it, so what is easily known again is in `signs` and not here.
    return p


def lamp():
    """A night lamp: under a hood at the height of a knee, so that it lit a floor and not a face. Out."""
    p = Raw("NightLamp")
    w = at(-RIB, 0.36, 0, 90)
    cased(p, "alu", w, [[Vector((x, y, z)) for x, y in rounded(0.084 - s, 0.120 - s, 0.010, 1)] for s, z in ((0, 0.0), (0.002, 0.005), (0.070, 0.005))])
    hood = [(-0.050, 0.004), (0.030, 0.050), (0.052, 0.052), (0.056, 0.004)]
    skin(p, FRAME, [[w @ Vector((x, y, z)) for y, z in hood] for x in (-0.036, 0.036)])
    flat(p, w @ at(0, -0.012, 0.0275, 0, 60), 0.060, 0.070, "strip_dead")
    cord(p, "cable_pale", [(-RIB - 0.004, 0.30, 0.070), (-RIB - 0.05, 0.25, 0.074), (-WALL + 0.060, 0.215, 0.080), (-WALL + 0.040, 0.190, 0.080)], 0.004)
    return p


def overhead(name, z0, z1, seed, halves=False, full=False, sags=False):
    """Felt in trays between the rafters, so that a step stays where it was made."""
    p, w = Raw(name), (2.602 - SLOT - 0.052)
    long, c = z1 - z0 - 0.020, (z0 + z1) / 2
    for x, wide in (((0.0, 5.20),) if full else ((-SLOT - 0.052 - w / 2, w),)):
        n = 3 if full else 2 if halves else 1
        for k in range(n):
            each = wide / n
            low = at(0, -0.020, 0, 0, 0, 1.7) @ at(0, 0, 0, 0, -0.55) if sags and k == 0 else at()  # one that has let go at its far corner
            sheet(p, at(x + (k + 0.5) * each - wide / 2, LINING, c) @ low @ at(pitch=90), each - 0.008, long, seed + k, FELT, corner=0.03, rim=0.030, rise=0.016, bow=-0.014 if full else -0.021, n=1, dots=False)
        for k in range(1, n):
            p.box("alu", at(x + k * wide / n - wide / 2, LINING - 0.004, c), (0.030, 0.006, long), 0)
        for s in (-1, 1):
            if not (sags and s < 0):
                p.box("alu", at(x + s * (wide / 2 - 0.014), LINING - 0.005, c), (0.040, 0.008, long), 0)
                row(p, at(x + s * (wide / 2 - 0.014), LINING - 0.0092, c, 90) @ at(pitch=90), 0.036, long)
            p.box("alu", at(x, LINING - 0.005, c + s * (long / 2 - 0.006)), (wide - 0.05, 0.008, 0.030), 0)
        for k in range(1, n):  # the two sheets are drawn up to one joint between them, by plates with a screw in each
            for z in (-0.90, -0.30, 0.30, 0.90):
                w_ = at(x + k * wide / n - wide / 2, LINING - 0.0075, c + z * long / 2.4, 0, 90)
                skin(p, FRAME, [[w_ @ Vector((x, y, z_)) for x, z_ in ((-0.031, -0.003), (-0.030, 0.0025), (0.030, 0.0025), (0.031, -0.003))] for y in (-0.022, 0.022)], ends=False)
                dot(p, w_ @ at(0, 0, 0.0025), 0.0065)
    return p


SILL = [(0.560, LINING + 0.004), (0.556, 2.990), (0.546, 2.978), (0.524, 2.976), (0.508, 2.986), (0.5025, 3.004), (0.5025, 3.360), (0.486, 3.364), (0.486, 3.382), (0.5025, 3.386), (0.5025, 3.50)]


def light():
    """One bay of the roof light: its two sides, painted white once to send down what they could, the bar half way, and the tie at its far end."""
    p = Raw("RoofLight")
    for s in (-1, 1):
        drawn(p, "long_white", [(s * x, y) for x, y in SILL], -PITCH / 2, PITCH / 2, (0, 1.2))
        for z in (-0.92, -0.30, 0.30, 0.92):
            dot(p, at(s * 0.5025, 3.05, z, -90 * s), 0.0055)
        # Its lip is one length of rolled sheet from rafter to rafter: a cast shoe takes either end of it, and two straps hold it up between.
        for z, long, mat, out in ((-PITCH / 2 + 0.092, 0.068, FRAME, 0.006), (PITCH / 2 - 0.092, 0.068, FRAME, 0.006), (-0.40, 0.034, "steel", 0.0022), (0.40, 0.034, "steel", 0.0022)):
            hold = [(0.560 + out, 3.040), (0.557 + out, 2.989 - out * 0.4), (0.547, 2.977 - out), (0.524, 2.975 - out), (0.507 - out * 0.4, 2.985 - out * 0.7), (0.5025 - out, 3.004), (0.5025 - out, 3.052)]
            skin(p, mat, [[Vector((s * x, y, z + a * long / 2)) for x, y in hold] for a in (-1, 1)], smooth=mat == "steel")
            dot(p, at(s * 0.5355, 2.976 - out, z, 0, 90), 0.0065)
    tie(p, -PITCH / 2)
    p.box("long_white", at(0, 3.386, 0), (SLOT * 2 + 0.006, 0.052, 0.034), 0)
    return p


def tie(p, z):
    """Where a rafter crosses the slot."""
    y = TOP + 0.06
    p.box(FRAME, at(0, y + 0.007, z), (SLOT * 2 + 0.03, 0.014, 0.112), 0)
    p.box(FRAME, at(0, y + 0.080, z), (SLOT * 2 + 0.01, 0.145, 0.012), 0)
    p.box("long_white", at(0, 3.386, z), (SLOT * 2 + 0.006, 0.052, 0.070), 0)
    for s in (-1, 1):
        for a in (-0.032, 0.032):
            dot(p, at(s * (SLOT - 0.045), y, z + a, 0, 90), 0.008)


def end_of_light():
    """Where the slot stops, a little past a rafter: its two sides and a wall across, at -z. Made half a metre long, and squeezed to what is wanted."""
    p = Raw("RoofLightEnd")
    for s in (-1, 1):
        drawn(p, "long_white", [(s * x, y) for x, y in SILL], -0.25, 0.25, (0, 1.2))
    flat(p, at(0, 3.24, -0.2475), 1.0, 0.54, "long_white")
    p.box("long_white", at(0, 2.99, -0.262), (1.10, 0.030, 0.030), 0.004)
    return p


def panes():
    p = Raw("RoofPanes")
    for z in (-0.625, 0.625):
        flat(p, at(0, 3.374, z, 0, 90), SLOT * 2 - 0.03, 1.19, "long_glass")
    return p


def board(name, off=False, loose=False):
    """What shut a bay of it: a board that runs on the lips of the rafters, and its cord."""
    p = Raw(name)
    wide, long, x, y = 1.05, PITCH - 0.045, -1.115, TOP + 0.060
    w = at(x, y + 0.026 + 0.012, 0, 0, 90)
    if off:  # one corner down off its lip
        w = at(x - 0.02, y + 0.012, 0.01, 1.6, 0, 0) @ at(0, 0, 0, 0, 90, 0) @ Matrix.Rotation(math.radians(-1.3), 4, "X") @ Matrix.Rotation(math.radians(2.0), 4, "Y")
    sheet(p, w, wide - 0.036, long - 0.036, 31 + off, FELT, corner=0.012, rim=0.020, rise=0.004, bow=0.010, dots=False, n=1)
    for s in (-1, 1):  # foil turned over the edges
        p.box("long_foil", w @ at(s * (wide / 2 - 0.012), 0, -0.006), (0.026, long, 0.028), 0)
        p.box("long_foil", w @ at(0, s * (long / 2 - 0.012), -0.006), (wide - 0.05, 0.026, 0.028), 0)
    p.box("long_loop", w @ at(-wide / 2 + 0.05 if not off else wide / 2 - 0.05, long / 2 - 0.34, 0.014), (0.05, 0.16, 0.006), 0)
    # Out along the rafter, over the knee and down the frame.
    z = -PITCH / 2 + 0.071
    line = arch(4)
    run = [Vector((*(Vector(line[k]) - out_of(line, k) * 0.012), z)) for k in range(len(line))]
    run[0].y = 1.31
    run[-1] = Vector((x - wide / 2 + 0.02, y + 0.004, z))
    cord(p, "rope", run, 0.0045)
    for k in (2, 4):
        p.box("steel", Matrix.Translation(run[k]), (0.022, 0.022, 0.012), 0)
    c = at(-RIB + 0.004, 1.28, -PITCH / 2 + 0.030, 90)
    p.box("steel", c @ at(0, 0, 0.010), (0.034, 0.060, 0.020), 0)
    cord(p, "steel", [c @ Vector(q) for q in ((0, -0.086, 0.040), (0, -0.040, 0.026), (0, 0.040, 0.026), (0, 0.086, 0.040))], 0.0070, 5)
    for a, k in () if loose else ((0.004, 1.5),):  # what is over, hung up in a hank
        hank = [(-0.006 * k, 0.030, 0.034 + a), (-0.034 * k, -0.06, 0.032 + a), (-0.026 * k, -0.24 - 0.03 * k, 0.026 + a), (0.018 * k, -0.255 - 0.02 * k, 0.026 + a), (0.034, -0.07, 0.034 + a), (0.004, 0.034, 0.036 + a)]
        cord(p, "rope", curve([c @ Vector(q) for q in hank], 0.10), 0.0055, 3)
    if loose:  # or let fall, by somebody who had their hands full
        z_ = -PITCH / 2
        tail = [c @ Vector((0.004, 0.03, 0.036)), c @ Vector((0.020, -0.30, 0.040)), c @ Vector((0.010, -0.95, 0.050)), Vector((-RIB + 0.09, 0.010, z_ + 0.07)), Vector((-RIB + 0.21, 0.007, z_ + 0.16)), Vector((-RIB + 0.16, 0.007, z_ + 0.30)), Vector((-RIB + 0.05, 0.009, z_ + 0.21)), Vector((-RIB + 0.13, 0.012, z_ + 0.10)), Vector((-RIB + 0.27, 0.007, z_ + 0.05))]
        cord(p, "rope", curve(tail, 0.13), 0.0045, 3)
    p.lathe("long_red", c @ at(-0.030, -0.36, 0.028, 0, 0, 4), [(0, -0.030), (0.011, -0.026), (0.014, 0.0), (0.009, 0.026), (0, 0.030)], 7)
    cord(p, "rope", [c @ Vector((-0.012, 0.0, 0.034)), c @ Vector((-0.030, -0.18, 0.030)), c @ Vector((-0.030, -0.335, 0.028))], 0.0045, 3)
    return p


def sheets(p, x0, x1, z0, z1, holes=()):
    """A floor in long lengths, welded edge to edge so that there is nothing to catch a toe or hold dirt."""
    cuts = [x0, *[s for s in SEAMS if x0 + 0.1 < s < x1 - 0.1], x1]
    for a, b in zip(cuts, cuts[1:]):
        mine = [h for h in holes if a < h[0] < b]
        w = at((a + b) / 2, 0, (z0 + z1) / 2, 0, -90)
        if mine:
            moulded(p, SHEET, w @ at(0, 0, -0.002), [(-(b - a) / 2, -(z1 - z0) / 2), ((b - a) / 2, -(z1 - z0) / 2), ((b - a) / 2, (z1 - z0) / 2), (-(b - a) / 2, (z1 - z0) / 2)], 0.004,
                    [[(h[0] - (a + b) / 2 + u, -(h[1] - (z0 + z1) / 2) + v) for u, v in rounded(h[2], h[3], 0.03, 2)] for h in mine], 0.0)
        else:
            flat(p, w, b - a, z1 - z0, SHEET)
    for s in cuts[1:-1]:
        flat(p, at(s, 0.0008, (z0 + z1) / 2, 0, -90), 0.011, z1 - z0, "long_seam")


def root(p, x, z, up=False):
    """Where the cold comes through her deck: a copper plate round the foot of the bed, let into the sheet, screwed down all round."""
    w = at(x, 0.0, z, 0, -90)
    outline = lambda s, h: [w @ Vector((a, b, h)) for a, b in rounded(0.86 - s, 0.60 - s, max(0.004, 0.07 - s * 0.3), 2)]
    lofted(p, "long_copper", [outline(0, 0.0), outline(0.006, 0.0045), outline(0.42, 0.0045)], True, w @ Vector((0, 0, 9)))
    for k in range(10):
        a = (k + 0.5) * math.tau / 10
        dot(p, w @ at(max(-0.392, min(0.392, math.cos(a) * 0.52)), max(-0.262, min(0.262, math.sin(a) * 0.36)), 0.0045), 0.008)


PIT = (-ROOT + 0.02 - 0.56, 0.30, 0.34, 0.42)  # the plate that is up: x, z, how wide, how long


def floor(name, pit=False):
    p = Raw(name)
    a, b = -WALL + 0.074, WALL - 0.074
    sheets(p, a, b, -PITCH / 2, PITCH / 2, (PIT,) if pit else ())
    root(p, -ROOT, 0)
    root(p, ROOT, 0)
    if pit:
        x, z, w, d = PIT
        ring = lambda s, y: [Vector((x + u, y, z - v)) for u, v in rounded(w - s, d - s, 0.03, 2)]
        lofted(p, "alu", [ring(-0.03, 0.001), ring(-0.026, 0.004), ring(0.004, 0.004), ring(0.004, -0.03)], True, Vector((x, 1.0, z)))
        lofted(p, "long_foil", [ring(0.004, -0.03), ring(-0.10, -0.08), ring(-0.08, -0.17), ring(-0.02, -0.235)], True, Vector((x, -0.1, z)))
        flat(p, at(x, -0.235, z, 0, -90), 0.6, 0.6, "shadow")
        # The root itself: a slab of copper that comes from under the bed, and turns down.
        p.box("long_copper", at(x + 0.12, -0.075, z - 0.09), (0.26, 0.040, 0.13), 0.004)
        p.box("long_copper", at(x - 0.02, -0.16, z - 0.09), (0.040, 0.21, 0.13), 0.004)
        for s in (-1, 1):
            dot(p, at(x + 0.05, -0.055, z - 0.09 + s * 0.04, 0, -90), 0.009)
        # And its lid, leant on the bed's own web.
        lid = at(x - 0.36, 0.0, z + 0.10, 78, 0) @ at(0, 0, 0, 0, -16) @ at(0, d / 2, 0)
        moulded(p, SHEET, lid, rounded(w - 0.008, d - 0.008, 0.03, 2), 0.010, (), 0.002)
    return p


# --- what there is one of -------------------------------------------------------------------------------------

def far_end():
    """The wall the aisle runs at: where the blankets were. Two doors that slide; one was left back."""
    p = Raw("FarEnd")
    z = END
    last = FIRST - PITCH * BAYS + PITCH / 2  # the last frame
    for s in (-1, 1):
        turn = at(yaw=0 if s < 0 else 180)
        q = Raw("x")
        skirt(q, *sorted((s * -last, s * -z)) if s > 0 else (z, last - 0.01))
        a, b = (z, last - 0.01) if s < 0 else (-last + 0.01, -z)
        sheet(q, wall_at((a + b) / 2, sum(PANELS) / 2), b - a - 0.008, PANELS[1] - PANELS[0] - 0.006, 90 + s)
        behind(q, wall_at((a + b) / 2), b - a, *PANELS)
        duct(q, a, b)
        add(p, q, turn)
    w = at(0, 0, z)
    side = (WALL + 1.36) / 2
    for s in (-1, 1):
        wide = WALL - 1.36 - 0.02
        behind(p, w @ at(s * side, 0, 0.004), wide + 0.02, PANELS[0], LINING, (), (2.21,))
        sheet(p, w @ at(s * side, sum(PANELS) / 2, 0.006), wide, PANELS[1] - PANELS[0] - 0.006, 95 + s)
        sheet(p, w @ at(s * side, 2.63, 0.006), wide, 0.80, 97 + s, every=0.75)
        p.box("alu", w @ at(s * side, 0.163, 0.022), (wide, 0.078, 0.044), 0.002)
        lofted(p, SHEET, [[w @ Vector((s * side + x * wide / 2, y, d)) for x in (-1, 1)] for y, d in ((0.002, 0.075), (0.010, 0.040), (0.034, 0.016), (0.128, 0.010))], False, (0, 1.2, 0))
    # The press: a case let into the wall, its frame standing out as far as a frame does.
    wide, high, deep = 2.62, 2.20, 0.17
    rows = [[Vector((x, y + high / 2 + 0.05, d)) for x, y in rounded(a, b, c, 3)] for a, b, c, d in
            ((wide + 0.10, high + 0.10, 0.05, 0.0), (wide + 0.10, high + 0.10, 0.05, deep - 0.012), (wide + 0.08, high + 0.08, 0.05, deep), (wide + 0.004, high + 0.004, 0.03, deep), (wide, high, 0.03, deep - 0.004), (wide, high, 0.03, -0.24))]
    cased(p, FRAME, w, rows[:4])
    lofted(p, CREAM, [[w @ q for q in r] for r in rows[3:]], True, w @ Vector((0, 1.2, 0.0)))
    flat(p, w @ at(0, high / 2 + 0.05, -0.238), wide, high, CREAM)
    p.box(FRAME, w @ at(0, 0.026, 0.05), (wide + 0.08, 0.052, 0.20), 0.004)
    sheet(p, w @ at(0, 2.66, 0.006), wide + 0.08, 0.72, 99, every=0.8)
    shelves = (0.42, 0.80, 1.18, 1.56, 1.92)
    for y in shelves:
        p.box(CREAM, w @ at(-0.66, y, -0.105), (1.28, 0.016, 0.262), 0.002)
        p.box("alu", w @ at(-0.66, y - 0.004, 0.028), (1.28, 0.026, 0.006), 0.001)
    q = random.Random(12)
    for y, row in zip((0.068, *shelves), (("grey", 6), ("moss", 6), ("blue", 5), ("grey", 4), ("", 0), ("blue", 3))):
        for k in range(3):
            n = row[1] - q.randint(0, 3) * (y > 0.1)
            if row[0] and not (y > 0.7 and k == 2) and n > 0:
                bundle(p, w @ at(-1.08 + k * 0.42, y + 0.008, -0.10), 0.37, 0.235, n, int(y * 100) + k, "wool_" + row[0])
    for x, d, s in ((0.655, 0.075, 1), (0.60, 0.118, 2)):  # the two leaves, one behind the other
        c = w @ at(x, high / 2 + 0.05, d)
        p.box(CREAM, c @ at(0, 0, -0.012), (1.315, high - 0.02, 0.022), 0.002)
        sheet(p, c, 1.31, high - 0.03, 110 + s, rim=0.030, rise=0.006, bow=0.003, dots=False)
    c = w @ at(-0.012, 1.12, 0.128)
    p.box("shadow", c, (0.052, 0.21, 0.004), 0)
    cord(p, "long_loop", [c @ Vector(v) for v in ((-0.004, 0.072, 0.0), (0.0, 0.062, 0.024), (0.0, 0.045, 0.034), (0.0, -0.045, 0.034), (0.0, -0.062, 0.024), (-0.004, -0.072, 0.0))], 0.0075, 5)
    for y in (0.056, high + 0.044):
        p.box("alu", w @ at(0, y, 0.10), (wide, 0.008, 0.09), 0)
    # The last hoop is whole: no light comes in over it, so its two halves are joined by a plate.
    y = TOP + 0.06
    p.box(FRAME, at(0, y + 0.010, last), (SLOT * 2 + 0.02, 0.020, 0.126), 0)
    p.box(FRAME, at(0, y + 0.075, last), (SLOT * 2 + 0.02, 0.110, 0.012), 0)
    for s in (-1, 1):
        p.box(FRAME, at(s * SLOT, y - 0.004, last), (0.30, 0.010, 0.110), 0)
        for a in (-0.10, 0.10):
            for b in (-0.032, 0.032):
                bolt(p, at(s * SLOT + a, y - 0.009, last + b, 0, 90), 0.010)
    # The floor to there, and the roof from where the light stops.
    sheets(p, -WALL + 0.074, WALL - 0.074, z + 0.01, FIRST - PITCH * BAYS + PITCH / 2)
    felt_roof(p, z + 0.004, last - 0.012, 120)
    felt_roof(p, last + 0.012, OPEN[0] - 0.024, 124)
    return p


def felt_roof(p, z0, z1, seed):
    """Right across, where there is no light in it."""
    other = overhead("x", z0, z1, seed, full=True)
    add(p, other, at())


def add(p, q, turn):
    """What was drawn as another piece, turned, becomes a part of this one."""
    me = bpy.data.meshes.new("part")
    names = q.mats
    slots = [p._slot(m) for m in names]
    for f in q.bm.faces:
        f.normal_update()
    faces = {f: v for f, v in q.inward}
    first = len(p.bm.faces)
    q.bm.faces.ensure_lookup_table()
    q.bm.faces.index_update()
    said = {f.index: v for f, v in faces.items()}
    for f in q.bm.faces:
        f.material_index = slots[f.material_index]
    q.bm.transform(turn)
    q.bm.to_mesh(me)
    q.bm.free()
    p.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    p.bm.faces.ensure_lookup_table()
    for i, v in said.items():
        p.inward.append((p.bm.faces[first + i], turn @ Vector(v)))


def pleated(p, where, wide, high, folds, seed, mat, depth=0.045, gather=0.0):
    """Cloth hung from a rail and drawn together: deep folds at the top, that wander and open a little toward the hem."""
    q, n, m = random.Random(seed), folds * 4, 5
    phase = [q.uniform(-0.5, 0.5) for _ in range(folds + 1)]
    rows = []
    for j in range(m + 1):
        t = j / m
        row = []
        for i in range(n + 1):
            u = i / n
            k = u * folds
            a = k * math.tau + phase[int(min(k, folds - 1))] * 0.8 + math.sin(t * 2.4 + k) * 0.5 * t
            w = wide * (1 - gather * math.sin(t * math.pi) * 0.5)
            row.append(where @ Vector(((u - 0.5) * w + 0.010 * math.sin(a * 2), high * (1 - t), depth * math.sin(a) * (0.65 + 0.35 * t) * (0.75 + 0.5 * abs(phase[int(min(k, folds - 1))])))))
        rows.append(row)
    for s in (0, 1):
        got = rows if s == 0 else [[v - (where.to_3x3() @ Vector((0, 0, 0.006))) for v in r] for r in rows]
        lofted(p, mat, got, False, where @ Vector((0, high / 2, 60 if s == 0 else -60)))


def entry():
    """From the last frame to the wall with the way through: a stretch with no beds, and a felt curtain that kept the lobby's light and noise out."""
    p = Raw("Entry")
    first = FIRST + PITCH / 2 + 0.010
    low, high = PANELS
    for s in (-1, 1):
        a, b = (first, DOOR) if s < 0 else (-DOOR, -first)
        q = Raw("x")
        skirt(q, a, b)
        cut = a + (b - a) * (0.42 if s < 0 else 0.60)
        for z0, z1 in ((a, cut), (cut, b)):
            sheet(q, wall_at((z0 + z1) / 2, (low + high) / 2), z1 - z0 - 0.008, high - low - 0.006, 140 + s + z0)
        behind(q, wall_at((a + b) / 2), b - a, low, high, ((a + b) / 2 - cut,))
        duct(q, a, b, ((a + b) / 2,))
        wire(q, a, b, None)
        add(p, q, at(yaw=0 if s < 0 else 180))
    w = at(0, 0, DOOR, 180)  # facing down the ward; its x runs to -x
    side = (GAP[1] + 0.10 + WALL) / 2
    wide = WALL - GAP[1] - 0.10
    for s in (-1, 1):
        behind(p, w @ at(s * side, 0, 0.004), wide, low, LINING, (), (2.21,))
        sheet(p, w @ at(s * side, (low + high) / 2, 0.006), wide - 0.01, high - low - 0.006, 150 + s)
        sheet(p, w @ at(s * side, 2.63, 0.006), wide - 0.01, 0.80, 152 + s, every=0.75)
        p.box("alu", w @ at(s * side, 0.163, 0.022), (wide - 0.01, 0.078, 0.044), 0.002)
    sheet(p, w @ at(0, 2.78, 0.006), GAP[1] * 2 + 0.18, 0.50, 156, every=0.8)
    way_through(p)
    rail = [(1.70, 2.44, DOOR - 0.10), (-1.90, 2.44, DOOR - 0.10)]
    p.pipe("steel", rail, 0.013, 0.01, 8)
    for x in (-1.88, -0.4, 1.15, 1.68):
        p.box("steel", at(x, 2.445, DOOR - 0.052), (0.020, 0.030, 0.104), 0.002)
    pleated(p, at(1.40, 0.05, DOOR - 0.10, 180), 0.50, 2.375, 9, 3, "long_curtain", 0.050, 0.5)
    c = at(1.40, 1.12, DOOR - 0.10)  # tied back
    p.lathe("long_loop", c @ Matrix.Diagonal((1.9, 1, 0.62, 1)), [(0.112, -0.022), (0.118, -0.020), (0.118, 0.020), (0.112, 0.022)], 12)
    sheets(p, -WALL + 0.074, WALL - 0.074, FIRST + PITCH / 2, DOOR + 0.1)
    felt_roof(p, OPEN[1] + 0.024, DOOR - 0.002, 160)
    return p


def way_through(p):
    """The frame of the opening, through the thickness of the wall and round on to both sides of it: gone at the height of a hand, and a shin."""
    x, y, z0, z1 = GAP[1], LOW - 0.06, DOOR - 0.022, DOOR + 0.222
    path = [Vector((-x, 0.0, 0)), Vector((-x, y - 0.16, 0)), *[Vector((-x + 0.16 - 0.16 * math.cos(a), y - 0.16 + 0.16 * math.sin(a), 0)) for a in (math.pi / 8 * k for k in range(1, 4))], Vector((-x + 0.16, y, 0))]
    path += [Vector((-q.x, q.y, 0)) for q in path[::-1]]
    ring = [(0.0, z0 + 0.012), (0.0, z1 - 0.012), (0.010, z1), (0.092, z1), (0.098, z1 - 0.006), (0.098, z1 - 0.022), (0.098, z0 + 0.022), (0.098, z0 + 0.006), (0.092, z0), (0.010, z0)]
    rows = []
    for k, q in enumerate(path):
        way = (path[min(k + 1, len(path) - 1)] - path[max(0, k - 1)]).normalized()
        out = Vector((-way.y, way.x, 0))
        rows.append([q + out * d + Vector((0, 0, z)) for d, z in ring])
    skin(p, FRAME, rows)


def coat(p, where, long, seed, mat, arms=True):
    """A quilted wrap on its hook: it hangs from one loop at the neck, so its shoulders fall forward and all its folds run up to there."""
    q = random.Random(seed)
    n, push = 16, Vector((seed * 2.1, 0.7, seed))
    secs = [(0.0, 0.030, 0.026), (0.045, 0.075, 0.045), (0.11, 0.150, 0.064), (0.22, 0.186, 0.078), (0.42, 0.192, 0.088), (0.70, 0.205, 0.096), (0.94, 0.222, 0.104), (1.0, 0.224, 0.100)]
    rows = []
    for t, w, d in secs:
        row = []
        for k in range(n):
            a = k * math.tau / n
            fold = 1 + (0.10 + 0.20 * t) * math.sin(a * 5 + seed + 1.2 * math.sin(t * 2.0 + seed)) * min(1, t * 3) + 0.12 * noise.noise(Vector((math.cos(a) * 1.4, t * 2.2, math.sin(a) * 1.4)) + push)
            row.append(where @ Vector((w * math.cos(a) * fold + 0.012 * math.sin(t * 3 + seed), -t * long, max(0.006, d * (0.92 + math.sin(a) * fold)))))
        rows.append(row)
    skin(p, mat, rows, ends=True, smooth=True)
    if arms:
        for s in (-1, 1):
            line = [Vector((s * 0.150, -0.14 * long, 0.075)), Vector((s * 0.205, -0.30 * long, 0.085)), Vector((s * (0.212 + q.uniform(0, 0.02)), -0.50 * long, 0.088)), Vector((s * 0.200, -(0.66 + q.uniform(-0.02, 0.03)) * long, 0.100))]
            rings = []
            for k, c in enumerate(curve(line, 0.09)):
                r = 0.050 + 0.004 * math.sin(k * 1.9 + seed)
                rings.append([where @ (c + Vector((math.cos(b) * r * 0.82, 0.006 * math.sin(b * 2 + k), math.sin(b) * r))) for b in (j * math.tau / 9 for j in range(9))])
            skin(p, mat, rings, smooth=True)
    cord(p, "long_tape", [where @ Vector(v) for v in ((-0.018, -0.012, 0.030), (-0.010, 0.036, 0.022), (0.010, 0.036, 0.022), (0.018, -0.012, 0.030))], 0.004)


def turned_up(p, w, wide):
    """The lobby's floor where it goes up the foot of a wall that faces +z of `w`."""
    lofted(p, SHEET, [[w @ Vector((x * wide / 2, y, d)) for x in (-1, 1)] for y, d in ((0.002, 0.075), (0.010, 0.040), (0.034, 0.016), (0.128, 0.010))], False, w @ Vector((0, 1.2, 40)))


DOOR_WALL = ((DOOR + 0.2, 13.93), (15.27, BACK))  # either side of the door, from z to z


def lobby():
    """Low, and lined like the rest: coats on one side, the slate and the flags on the other two sides of the way through, a bench to sit and pull boots on."""
    p = Raw("Lobby")
    x0, x1, z0, z1 = -MID + 36.30, WALL, DOOR + 0.2, BACK
    long, mid = z1 - z0, (z0 + z1) / 2
    low, high = 0.206, LOW - 0.028

    def lined(w, wide, cuts, seed, sill=low, top=high):
        """A wall facing +z of `w`, whose x nought is its middle, in sheets that meet at `cuts`."""
        behind(p, w, wide, sill, top, cuts)
        edges = [-wide / 2, *cuts, wide / 2]
        for k, (a, b) in enumerate(zip(edges, edges[1:])):
            sheet(p, w @ at((a + b) / 2, (sill + top) / 2), b - a - 0.008, top - sill - 0.006, seed + k, every=0.7, rim=0.024, rise=0.005, corner=0.03)
        p.box("alu", w @ at(0, 0.163, 0.022), (wide - 0.01, 0.078, 0.044), 0.002)
        p.box("alu", w @ at(0, LOW - 0.014, 0.010), (wide - 0.01, 0.028, 0.020), 0.002)
        turned_up(p, w, wide)
    out = at(x1, 0, mid, -90)  # the wall across from the door; its x runs to +z
    lined(out, long, (-1.0, 1.1), 200)
    lined(at((x0 + x1) / 2, 0, z1, 180), x1 - x0, (-1.4, 1.3), 210)
    for s in (-1, 1):  # beside the way through
        a, b = sorted((s * (GAP[1] + 0.10), x0 if s < 0 else x1))
        lined(at((a + b) / 2, 0, z0), b - a, (), 220 + s)
    sheet(p, at(0, LOW - 0.02 + 0.03, z0 - 0.0), GAP[1] * 2 + 0.18, 0.06, 226, dots=False, rim=0.008, rise=0.0)
    # The door's own wall: either side of it, and over it. Its leaf runs in behind the sheet on the side of the ward.
    d0, d1 = 14.0, 15.2
    w = lambda z: at(x0, 0, z, 90)
    for k, (a, b) in enumerate(DOOR_WALL):
        q = at(x0, 0, (a + b) / 2, 90)
        behind(p, q, b - a, low, high)
        sheet(p, q @ at(0, (low + high) / 2), b - a - 0.008, high - low - 0.006, 230 + k, every=0.7, rim=0.024, rise=0.005, corner=0.03)
        p.box("alu", q @ at(0, 0.163, 0.022), (b - a - 0.01, 0.078, 0.044), 0.002)
    sheet(p, w((d0 + d1) / 2) @ at(0, (2.27 + high) / 2), d1 - d0 + 0.13, high - 2.27 - 0.004, 234, rise=0.004, every=0.7)
    frame = [(0, 0.0), (0, 2.2 - 0.06), (0.018, 2.2 - 0.018), (0.06, 2.2)]
    path = [(d0 + a, y) for a, y in frame] + [(d1 - a, y) for a, y in frame[::-1]]
    ring = [(-0.004, -0.115), (-0.004, 0.012), (0.004, 0.022), (0.066, 0.022), (0.072, 0.016), (0.072, -0.012)]
    rows = []
    for k, (z, y) in enumerate(path):
        a, b = Vector(path[max(0, k - 1)]), Vector(path[min(len(path) - 1, k + 1)])
        t = (b - a).normalized()
        n = Vector((-t.y, t.x))
        rows.append([Vector((x0 + d, y + n.y * o, z + n.x * o)) for o, d in ring])
    lofted(p, FRAME, rows, True, None)
    # Roof: four trays of felt and what holds them. Floor.
    for i in range(3):
        for j in range(2):
            wide, deep = (x1 - x0) / 3, long / 2
            sheet(p, at(x0 + (i + 0.5) * wide, LOW, z0 + (j + 0.5) * deep, 0, 90), wide - 0.010, deep - 0.010, 240 + i * 3 + j, FELT, corner=0.03, rim=0.030, rise=0.016, bow=-0.014, n=1, dots=False)
    for i in (1, 2):
        p.box("alu", at(x0 + i * (x1 - x0) / 3, LOW - 0.004, mid), (0.044, 0.010, long), 0.002)
    p.box("alu", at((x0 + x1) / 2, LOW - 0.005, mid), (x1 - x0, 0.010, 0.044), 0.002)
    sheets(p, x0 + 0.07, x1 - 0.07, DOOR + 0.1, z1 - 0.07)
    flat(p, at(x0 + 0.02, -0.001, (d0 + d1) / 2, 0, -90), 0.26, d1 - d0, "alu")
    # Coats: a rail with nine hooks, a name to each. Three were left.
    rail = out @ at(0, 1.70, 0.020)
    p.box("long_wood", rail @ at(0, 0, 0.008), (3.90, 0.110, 0.020), 0.004)
    for k in range(5):
        dot(p, rail @ at(-1.80 + k * 0.90, 0.036, 0.018), 0.008)
    for k in range(9):
        h = rail @ at(-1.68 + k * 0.42, -0.010, 0.018)
        cord(p, "steel", [h @ Vector(v) for v in ((0, 0.020, 0.0), (0, 0.012, 0.026), (0, -0.018, 0.040), (0, -0.034, 0.052), (0, -0.030, 0.070), (0, 0.006, 0.084))], 0.0062, 4)
        mark(p, rail @ at(-1.68 + k * 0.42, 0.036, 0.018), f"hook{k + 1}", 0.030)
    for k, (i, long_, mat) in enumerate(((1, 0.98, "long_coat"), (2, 1.06, "quilt_grey"), (6, 0.92, "long_coat_blue"))):
        coat(p, rail @ at(-1.68 + i * 0.42, -0.060, 0.026), long_, 5 + k * 3, mat)
    # The bench under them.
    bench = out @ at(0.0, 0.43, 0.24)
    p.box("long_wood", bench, (3.90, 0.034, 0.34), 0.008)
    for x in (-1.75, 0.0, 1.75):
        pierced(p, FRAME, bench @ at(x, -0.017, 0, 90), [(-0.150, 0.0), (-0.110, -0.200), (-0.140, -0.4125), (0.225, -0.4125), (0.225, 0.0)][::-1], [[(0.075 + a, -0.18 + b) for a, b in rounded(0.13, 0.20, 0.05, 3)]], 0.012, 0.002)
        p.box(FRAME, bench @ at(x, -0.408, -0.04), (0.09, 0.010, 0.36), 0.002)
    # Felt overshoes, to go about in at night: two pair left, and one shoe.
    for k, (x, turn) in enumerate(((-1.30, 4), (-1.19, -3), (-0.52, 10), (-0.40, 2), (0.86, -24))):
        c = out @ at(x, 0.002, 0.27, turn)
        skin(p, "long_curtain" if k < 2 else "crew_felt", [[c @ Vector((a * (1 + 0.10 * (a > 0) * (k % 2 * 2 - 1)), y + b * 0.5 * e, z)) for a, b in rounded(w_, e, r, 1)] for w_, e, r, y, z in
                                                          ((0.050, 0.10, 0.020, 0.050, -0.135), (0.080, 0.125, 0.026, 0.0625, -0.115), (0.084, 0.120, 0.028, 0.060, -0.040), (0.098, 0.072, 0.030, 0.036, 0.030), (0.100, 0.060, 0.028, 0.030, 0.100), (0.060, 0.034, 0.016, 0.017, 0.140))])
        flat(p, c @ at(0, 0.1262, -0.082, 0, -90), 0.056, 0.060, "shadow")
    # What people were carried in on, rolled round its own poles and stood in clips. There were three; the lining of a bay went the same way after it.
    for k, x in enumerate((0.55, 0.95, 1.35)):
        c = at(x, 0, z1, 180)
        for y in (0.42, 1.86):
            p.box("steel", c @ at(0, y, 0.020), (0.235, 0.030, 0.006), 0)
            for s in (-1, 1):
                p.box("steel", c @ at(s * 0.112, y, 0.052), (0.006, 0.030, 0.064), 0)
        if k == 1:
            continue
        for s in (-1, 1):
            cord(p, "alu", [c @ Vector((s * 0.072, 0.235, 0.062)), c @ Vector((s * (0.072 + 0.004 * k), 2.20, 0.062))], 0.0165, 7)
        roll = [(0.52, 0.150, 0.070), (0.60, 0.182, 0.094), (1.10, 0.186, 0.102), (1.74, 0.180, 0.092), (1.84, 0.146, 0.066)]
        skin(p, "long_curtain" if k else "long_coat", [[c @ Vector((a, y + 0.012 * math.sin(a * 30 + k), 0.066 + b)) for a, b in rounded(w_, d, 0.030, 1)] for y, w_, d in roll], smooth=True)
        for y in (0.82, 1.52):
            cased(p, "long_tape", c @ at(0, y + 0.02 * k, 0.066, 0, -90), [[Vector((a, b, h)) for a, b in rounded(0.196, 0.112, 0.034, 1)] for h in (-0.020, 0.020)])
    # One lamp, set in the roof, with a grid under it so that it shone nowhere but down. Out.
    c = at((x0 + x1) / 2, LOW - 0.018, 14.62, 0, 90)
    cased(p, FRAME, c, [[Vector((x, y, z)) for x, y in rounded(1.24 - a, 0.26 - a, 0.03, 1)] for a, z in ((0.0, -0.01), (0.0, 0.026), (0.008, 0.032), (0.044, 0.032))])
    lofted(p, "long_white", [[c @ Vector((x, y, z)) for x, y in rounded(1.196, 0.216, 0.02, 1)] for z in (0.032, -0.03)], True, c @ Vector((0, 0, 0.0)))
    flat(p, c @ at(0, 0, -0.006), 1.196, 0.216, "strip_dead")
    for k in range(9):
        flat(p, c @ at(-0.48 + k * 0.12, 0, 0.012, 90), 0.036, 0.21, "alu")
        flat(p, c @ at(-0.48 + k * 0.12, 0, 0.012, -90), 0.036, 0.21, "alu")
    # A slate for whose night it is, with a ledge for the chalk.
    s = at(-2.26, 1.50, z0 + 0.018)
    p.box("long_wood", s @ at(0, 0, 0.004), (1.40, 0.98, 0.020), 0.004)
    flat(p, s @ at(0, 0, 0.0145), 1.32, 0.90, "ward_slate")
    mark(p, s @ at(0, 0, 0.0150), "nights", 0.86, laid=True)
    p.box("long_wood", s @ at(0, -0.505, 0.034), (1.40, 0.018, 0.070), 0.004)
    for x, y in ((-0.34, 3), (0.12, -8)):
        p.lathe("ceramic", s @ at(x, -0.490, 0.040, y, 0, 90), [(0, -0.026), (0.005, -0.026), (0.005, 0.026), (0, 0.026)], 6)
    p.box("long_curtain", s @ at(0.48, -0.482, 0.038, 9), (0.115, 0.028, 0.050), 0.006)
    # The flags: one for each bed, all put up again but the last.
    b = at(2.12, 1.52, z0 + 0.018)
    p.box(FRAME, b @ at(0, 0, 0.012), (1.24, 0.56, 0.036), 0.006)
    flat(p, b @ at(0, 0, 0.0306), 1.19, 0.51, "shadow")
    for k in range(24):
        c = b @ at(-0.5125 + (k // 2 % 12) * 0.0932, 0.115 - (k % 2) * 0.235, 0.031)
        down = k == 23
        p.box("long_red" if down else CREAM, c @ at(0, -0.075 if down else 0.012, 0.004, 0, 4 if down else 0), (0.066, 0.074, 0.005), 0)
        p.box("steel", c @ at(0, 0.055 if not down else -0.034, 0.005), (0.074, 0.007, 0.009), 0)
        mark(p, c @ at(0, -0.066 if not down else 0.022, 0.0008), f"flag{k + 1}", 0.026, laid=True)
    mark(p, b @ at(-0.30, -0.36, -0.015), "calls", 0.105)
    cord(p, "cable_pale", [b @ Vector(v) for v in ((0.50, 0.28, 0.010), (0.50, 0.50, 0.006), (0.56, 0.60, 0.004), (0.58, 1.0, 0.004))], 0.004)
    return p


def leaf():
    """The inner face of the door. The other is parasol_deck.py's, and so is what is between."""
    p = Raw("LeafInside")
    w, h = 1.196, 2.192
    f = at(0, 0, 0.080)
    sheet(p, f @ at(0, h / 2 + 0.004, 0.0), w - 0.012, h - 0.010, 300, rim=0.075, rise=0.008, corner=0.07, dots=False, bow=0.003, n=4)
    for s in (-1, 1):  # felt, so that it could be shut without a sound
        p.box("long_curtain", f @ at(s * (w / 2 - 0.022), h / 2, 0.006), (0.032, h - 0.03, 0.012), 0.003)
    p.box("long_curtain", f @ at(0, h - 0.018, 0.006), (w - 0.09, 0.030, 0.012), 0.003)
    p.box("steel", f @ at(0, 0.150, 0.011), (w - 0.18, 0.20, 0.004), 0.001)
    for x in (-0.46, -0.15, 0.15, 0.46):
        for y in (0.068, 0.232):
            dot(p, f @ at(x, y, 0.013), 0.005)
    c = f @ at(-0.40, 1.06, 0.010)  # as far from its edge as the one outside
    skin(p, "long_red", [[c @ Vector((x, y, 0.050 + z)) for x, z in rounded(a, b, 0.010, 2)] for y, a, b in ((-0.24, 0.018, 0.020), (-0.225, 0.030, 0.032), (0.225, 0.030, 0.032), (0.24, 0.018, 0.020))])
    for s in (-1, 1):
        p.box("alu", c @ at(0, s * 0.17, 0.020), (0.022, 0.030, 0.044), 0.003)
        p.box("alu", c @ at(0, s * 0.17, 0.003), (0.054, 0.086, 0.006), 0.002)
    mark(p, c @ at(-0.001, -0.02, 0.0662), "grip1", 0.165)  # red once all along it
    mark(p, f @ at(0.02, 1.64, 0.012), "softly", 0.150, 0.6)
    mark(p, f @ at(0.30, 1.48, 0.012), "listen", 0.052, 2)
    mark(p, f @ at(-0.32, 1.02, 0.011), "palm1", 0.40)
    mark(p, f @ at(0.26, 1.22, 0.011), "palm2", 0.34)
    mark(p, f @ at(0.10, 0.19, 0.013), "toe1", 0.22)
    return p


def signs():
    """What nobody made twice: numbers, and where hands, heads and heels went."""
    p, q = Raw("Signs"), random.Random(77)
    # And what shuts the door's wall in the lobby at floor and roof: in here, for it is hardly seen and needs no place on a page.
    for a, b in DOOR_WALL:
        w = at(-MID + 36.30, 0, (a + b) / 2, 90)
        turned_up(p, w, b - a)
    a, b = DOOR_WALL[0][0], DOOR_WALL[1][1]
    p.box("alu", at(-MID + 36.30, 0, (a + b) / 2, 90) @ at(0, LOW - 0.014, 0.010), (b - a, 0.028, 0.020), 0)
    # The roof between the last rafter but one and where the slot stops, either side of the slot.
    for s in (-1, 1):
        flat(p, at(s * 1.577, LINING - 0.004, (OPEN[0] - 16.94) / 2) @ at(pitch=90), 2.10, -16.94 - OPEN[0] + 0.02, FELT)
    ends = lambda n: (1 if n % 2 == 0 else -1, FIRST - PITCH * ((n - 1) // 2))
    wall = lambda s, z, y, off=0.03: at(s * (WALL - off), y, z, -90 * s)
    for n in range(1, 2 * BAYS + 1):
        s, z = ends(n)
        mark(p, wall(s, z + q.uniform(-0.01, 0.01), 2.035), f"no{n}", 0.115, q.uniform(-0.6, 0.6))
        if q.random() < 0.7:
            mark(p, wall(s, z + q.uniform(-0.06, 0.06), 0.98 + q.uniform(-0.05, 0.05)), f"rest{q.randint(1, 3)}", q.uniform(0.40, 0.54), q.uniform(-4, 4))
        if q.random() < 0.45:
            mark(p, wall(s, z + q.choice((-1, 1)) * q.uniform(0.70, 0.95), 0.34), f"boots{q.randint(1, 3)}", 0.17, q.uniform(-6, 6))
    # Beside whom somebody wrote something down, and on which side of the bed: the stool's.
    for k, n in enumerate((3, 6, 9, 13, 16, 19, 22), 1):
        s, z = ends(n)
        mark(p, wall(s, z - 0.84 + q.uniform(-0.08, 0.08), 1.18 + q.uniform(-0.10, 0.14)), f"note{k}", 0.030 * (1 + 1.1 * (k in (1, 4))) * (1.45 if k == 5 else 1), q.uniform(-3, 3))
    for k in range(BAYS + 1):
        z = FIRST + PITCH / 2 - PITCH * k
        for s in (-1, 1):
            mark(p, at(s * (RIB - 0.002), 1.22 + q.uniform(-0.09, 0.09), z, -90 * s), f"grip{q.randint(1, 6)}", q.uniform(0.54, 0.62), q.choice((0, 180)))  # no wider than the flat of the lip
    for s, z, y, k in ((-1, 11.7, 0.62, 1), (1, 12.0, 0.80, 2)):
        mark(p, wall(s, z, y), f"scrape{k}", 0.10, q.uniform(-1, 1))
    # On the floor.
    for k in range(BAYS - 1):
        mark(p, at(0, 0.0012, FIRST - PITCH * k, 0, -90), f"bleach{(k * 2) % 3 + 1}", PITCH, laid=True)
    for n in range(1, 2 * BAYS + 1):
        s, z = ends(n)
        mark(p, at(s * ROOT, 0.0016, z, 0, -90), f"craze{q.randint(1, 3)}", 1.24, q.choice((0, 180)), laid=True)
        if n % 3:
            mark(p, at(s * (ROOT + 0.42), 0.0020, z - 0.98, 0, -90), f"trod{q.randint(1, 3)}", 0.62, q.uniform(0, 360), laid=True)
    for x, z, k, turn in ((-2.95, 14.6, 3, 90), (-2.05, 14.2, 1, 60), (-1.1, 13.6, 2, 40), (-0.2, 13.0, 1, 10), (0.1, 12.2, 3, 0), (2.95, 14.9, 2, 200)):
        mark(p, at(x, 0.0020, z, 0, -90), f"trod{k}", 0.95, turn, laid=True)
    x, z, _, _ = PIT
    mark(p, at(-(-1) * ROOT + 0.05, 0.0062, FIRST - PITCH * 2 + 0.235, 0, -90), "coldfloor", 0.075, laid=True)
    mark(p, at(-ROOT - 0.05, 0.0062, FIRST - PITCH * 5 + 0.235, 0, -90), "coldfloor", 0.075, laid=True)
    mark(p, at(0.66, 1.62, END + 0.14), "linen", 0.20)
    mark(p, at(-0.10, 1.12, END + 0.14), "palm2", 0.34)
    mark(p, at(RIB - 0.030, 1.66, FIRST + PITCH / 2, -90), "roofcord", 0.052)
    mark(p, at(-RIB + 0.030, 1.62, FIRST - PITCH * 4.5, 90), "roofcord", 0.052)
    # The frame of the way through.
    for s in (-1, 1):
        mark(p, at(s * (GAP[1] + 0.05), 1.25, DOOR + 0.24, 0), f"grip{2 + s}", 0.75)
        mark(p, at(s * (GAP[1] + 0.05), 1.20, DOOR - 0.04, 180), f"grip{4 + s}", 0.70)
    return p


# --- where it all goes -----------------------------------------------------------------------------------------

WALLS = "BayWhole BaySplit BayShut BayWhole BayShut BaySplit BayWhole BayGone BaySplit BayWhole BayShut BayWhole".split(), "BaySplit BayWhole BayWhole BayShut BaySplit BayWhole BayShut BayWhole BaySplit BayShut BayWhole BaySplit".split()
OPENED = (-1, 1, 1, -1, 1, -1, -1, 1, -1, 1, 1)  # to which side each board was pushed; the ninth has come off
PITTED, FALLEN, SAGGED = 6, 8, 3


def stands():
    """[piece, x, y, z, turned, squeezed along her]: from the middle of the aisle."""
    out = []
    for k in range(BAYS + 1):
        z = FIRST + PITCH / 2 - PITCH * k
        out += [["Rib", 0, 0, z, 0, 1], ["Rib", 0, 0, z, 180, 1]]
        if 0 < k < BAYS and k % 2 == 0:
            out.append(["NightLamp", 0, 0, z, 0, 1])
        elif 0 < k < BAYS:
            out.append(["NightLamp", 0, 0, z, 180, 1])
    for k in range(BAYS):
        z = FIRST - PITCH * k
        out += [[WALLS[0][k], 0, 0, z, 0, 1], [WALLS[1][k], 0, 0, z, 180, 1], ["FloorPit" if k == PITTED else "Floor", 0, 0, z, 0, 1]]
        if k < BAYS - 1:
            out += [["RoofA" if (k * 2 + 1) % 3 else "RoofB", 0, 0, z, 0, 1], ["RoofSag" if k == SAGGED else "RoofB" if k % 3 == 1 else "RoofA", 0, 0, z, 180, 1], ["RoofLight", 0, 0, z, 0, 1], ["RoofPanes", 0, 0, z, 0, 1]]
            out.append(["BoardOff" if k == FALLEN else "BoardLoose" if k in (1, 6) else "Board", 0, 0, z, 0 if OPENED[k] < 0 else 180, 1])
    a = FIRST + PITCH / 2
    out += [["RoofLightEnd", 0, 0, (a + OPEN[1]) / 2, 180, (OPEN[1] - a) / 0.5], ["RoofLightEnd", 0, 0, (OPEN[0] - 16.95) / 2, 0, (-16.95 - OPEN[0]) / 0.5]]
    out.append(["RoofTie", 0, 0, a, 0, 1])
    out += [[n, 0, 0, 0, 0, 1] for n in ("FarEnd", "Entry", "Lobby", "Signs")]
    return out


def last_tie():
    """The rafter at the near end, that has no bay beyond it; and the roof between it and where the light stops."""
    p = Raw("RoofTie")
    tie(p, 0.0)
    long = OPEN[1] - FIRST - PITCH / 2
    for s in (-1, 1):
        sheet(p, at(s * 1.577, LINING, long / 2 + 0.012, 0, 90), 2.05, long - 0.004, 170 + s, FELT, corner=0.02, rim=0.026, rise=0.012, bow=-0.006, n=1, dots=False)
    return p


PAGES = {
    SHELL: (4096, ["Rib", "BayWhole", "BaySplit", "BayShut", "BayGone", "NightLamp", "RoofA", "RoofB", "RoofSag", "RoofLight", "RoofLightEnd", "RoofTie", "RoofPanes", "Board", "BoardLoose", "BoardOff", "LeafInside", "Floor", "FloorPit", "FarEnd"]),
    ROOM: (4096, ["Entry", "Lobby"]),
    SIGNS: (64, ["Signs"]),  # paint has no page of its own to wear; this only says so
}


def placed(ob, x, y, z, turn, squeeze):
    ob.matrix_world = shapes.TO_BLENDER @ at(x, y, z, turn) @ Matrix.Diagonal((1, 1, squeeze, 1)) @ shapes.TO_BLENDER.inverted()


def eyes():
    """Where a head can be: on the aisle, between beds, in the lobby, down beside a stool."""
    out = []
    for k in range(-39, 25):
        z = k * 0.5
        out += [(x, y, z) for x in (-1.1, 0.0, 1.1) for y in (1.05, 1.65)]
    for k in range(BAYS):
        z = FIRST - PITCH * k
        out += [(s * x, y, z - 1.0) for s in (-1, 1) for x in (2.0, 2.9) for y in (0.7, 1.6)]
    out += [(x, y, z) for x in (-3.0, -1.6, 0.0, 1.6, 2.8) for y in (0.6, 1.1, 1.7) for z in (13.3, 14.5, 15.7, 17.2)] + [(-4.6, 1.5, 14.6), (-3.6, 1.2, 14.6)]
    return [shapes.TO_BLENDER @ Vector(e) for e in out]


def draw():
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/ward_shell.json").read_text()).items()})
    h = PITCH / 2
    all_ = [rib(), bay("BayWhole", "whole", 1), bay("BaySplit", "split", 2), bay("BayShut", "shut", 3), bay("BayGone", "gone", 4), lamp(), overhead("RoofA", -h, h, 21), overhead("RoofB", -h, h, 23, True), overhead("RoofSag", -h, h, 27, True, sags=True),
            light(), end_of_light(), last_tie(), panes(), board("Board"), board("BoardLoose", loose=True), board("BoardOff", True), leaf(), floor("Floor"), floor("FloorPit", True), far_end(), entry(), lobby(), signs()]
    return {p.name: ready(p) for p in all_}


def main(out):
    start()
    obs = draw()
    s = bpy.context.scene
    table, copies, seen_ = stands(), [], set()
    for name, *spot in sorted(table, key=lambda r: r[4]):  # the one that is baked stands as it was drawn, not turned round
        if name in seen_:
            o = bpy.data.objects.new(name + "Copy", obs[name].data)
            s.collection.objects.link(o)
            copies.append(o)
        else:
            o = obs[name]
            seen_.add(name)
        placed(o, *spot)
    placed(obs["LeafInside"], 36.10 - MID, 0, 14.6, 90, 1)
    # Beds, to the light no more than a tray on a foot: they keep it off the floor under them.
    for n in range(2 * BAYS):
        p = Raw("Bed")
        sign, z = (1 if n % 2 else -1), FIRST - PITCH * (n // 2)
        p.box("steel", at(sign * (WALL - 0.03 - 1.02), 0.50, z), (2.05, 0.09, 0.92), 0)
        p.box("steel", at(sign * ROOT, 0.24, z), (0.30, 0.46, 0.22), 0)
        o = p.done()
        o.name = "BedCopy"
        copies.append(o)
    bpy.context.view_layer.update()
    fit.settle_marks([obs["Signs"], obs["LeafInside"], obs["Lobby"]], [o for n, o in obs.items() if n not in ("Signs", "LeafInside", "Lobby")] + [c for c in copies if not c.name.startswith("BedCopy")])
    only_seen([o for n, o in obs.items() if n != "Signs"], eyes(), keep=("mark", "long_glass"), also=copies, backs=False)
    total = 0
    for name, ob in obs.items():
        many, tris = max(1, sum(r[0] == name for r in table)), sum(len(f.vertices) - 2 for f in ob.data.polygons)
        total += many * tris
        print(f"{name}: {tris} triangles, {many} of it", flush=True)
    print(f"the whole shell: {total} triangles", flush=True)
    for page, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=0.0) if page != SIGNS else 10.0
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = page, size, wide
    s["lane"], s["lit"], s["dark"], s["stands"] = [0.0, 1.5], "[]", 1, json.dumps(table)
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
