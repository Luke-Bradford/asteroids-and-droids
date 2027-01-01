"""What droids pick up in Mill Hall 4, and what lies about loose in it. Drawn over the older pieces of the same names, as tools/blender/loose.py is.

blender --background --factory-startup --python tools/blender/carried.py -- <work.blend>
Each keeps the hull, the middle and the sockets the game knows it by, to the millimetre: a hull is what a thing collides with, and its middle is
where it is held. docs/superpowers/specs/2026-12-30-things-for-hands.md has the sizes. All of it is seen at arm's length in the hand lamp, so
no coat here is paler than 0.33 and nothing shines but where metal rubs on metal.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, bezel, curve, loft, pierced, rounded, shift, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "hands": (4096, ["Canister", "PartRelay", "Plug", "PartFuse"]),
    "more": (4096, ["Grip", "Flask", "CableCoil", "Gyre", "GyreWheel"]),
    "big": (4096, ["Crate"]),
    "wide": (4096, ["Bin", "Lockers"]),
    "scrap": (4096, ["JunkDrum", "JunkCase", "JunkFan", "JunkChair", "JunkMotor", "JunkBox", "JunkPipe"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
SHEET = 2048  # how many dots high the sheet of marks is


# --- what all of them are put together with -----------------------------------------------------------

def put(p, w, name, dots=8.0, turn=0.0, **more):
    """A mark at the size it was drawn for: `dots` of the sheet to the millimetre."""
    mark(p, w, name, (fit.MARKS[name][3] - fit.MARKS[name][1]) * SHEET / dots / 1000, turn, **more)


def wrap(p, w, name, r, y=0.0, turn=0.0, dots=8.0, n=9, lift=0.0004, upright=True):
    """A mark laid round a barrel of radius r that stands along w's y: its middle at height y, `turn` degrees round from +z. Not `upright`: it reads up the barrel."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    high = (v1 - v0) * SHEET / dots / 1000
    wide, r = high * shape, r + lift
    slot, laid = p._slot("mark"), p.bm.faces.layers.int["laid"]
    round_, along = (wide, high) if upright else (high, wide)
    rows = []
    for k in range(n + 1):
        s = k / n - 0.5
        a = math.radians(turn) + s * round_ / r
        rows.append((s + 0.5, [p.bm.verts.new(w @ Vector((r * math.sin(a), y + t * along / 2, r * math.cos(a)))) for t in (-1, 1)]))
    for (s, a), (t, b) in zip(rows, rows[1:]):
        f = p.bm.faces.new((a[0], b[0], b[1], a[1]))
        f.material_index, f.smooth, f[laid] = slot, True, 1
        c = f.calc_center_median()
        hub = w @ Vector((0, y, 0))
        p.inward.append((f, c * 2 - hub))
        for l, (i, j) in zip(f.loops, ((s, 0), (t, 0), (t, 1), (s, 1))):
            i, j = (i, j) if upright else (j, 1 - i)
            l[p.marked].uv = (u0 + (u1 - u0) * i, v0 + (v1 - v0) * j)


def hexed(p, w, r=0.0065, h=0.0055, mat="hand_steel", turn=None):
    """A bolt's head: six flats, a hair off their edge, standing along y. Each came to rest where it was tight."""
    w = w @ at(0, 0, 0, random.uniform(0, 60) if turn is None else turn)
    p.lathe(mat, w, [(r * 1.155, 0), (r * 1.155, h - 0.0008), (r * 1.02, h), (0, h)], 6)


def slotted(p, w, r=0.0055, h=0.003, mat="hand_steel"):
    """A screw with a flat head and a slot a driver has slipped out of. Along y."""
    p.lathe(mat, w, [(r, 0), (r, h * 0.7), (r * 0.86, h), (0, h)], 12)
    p.box("shadow", w @ at(0, h, 0, random.uniform(0, 180)), (r * 1.7, 0.0003, r * 0.30), 0)


def rivet(p, w, r=0.0055, h=0.0016, mat="hand_steel"):
    """Hammered flat. Along y."""
    p.lathe(mat, w, [(r, 0), (r * 0.80, h), (0, h * 0.85)], 9)


def strip(p, mat, line, outs, across, wide, t=0.0025, soft=0.0008):
    """A strap `wide` across and t thick, its back along `line`. `outs`: which way its face looks at each point of that; `across`: its width's way."""
    a = Vector(across).normalized() * wide / 2
    k = 1 - soft / (wide / 2)
    skin(p, mat, [[c - a, c - a + o * (t - soft), c - a * k + o * t, c + a * k + o * t, c + a + o * (t - soft), c + a] for c, o in zip(line, outs)])


def outs_of(line, across, hub=(0, 0, 0)):
    """Away from `hub`, square to a line and to its width."""
    n, out = len(line), []
    for k, c in enumerate(line):
        o = (line[min(k + 1, n - 1)] - line[max(k - 1, 0)]).cross(Vector(across)).normalized()
        out.append(o if o.dot(c - Vector(hub)) > 0 else -o)
    return out


def tapped(where, seed, w=0.05, n=7):
    """Where and how a thing was struck: a number for a place, 0 to 1."""
    q = random.Random(seed)
    hits = [(Vector(where) + Vector((q.gauss(0, w), q.gauss(0, w), q.gauss(0, w))), q.uniform(0.3, 1.0)) for _ in range(n)]
    return lambda c: max(much * math.exp(-((c - h).length / (w * 0.45)) ** 2) for h, much in hits)


# --- the canister -------------------------------------------------------------------------------------

def windowed(p, mat, rings, holes, depth=0.008):
    """What is stretched over outlines, but open where `holes` says: (ring, side) of each four-cornered face left out. Its edge there is `depth` thick."""
    vs = [[p.bm.verts.new(q) for q in r] for r in rings]
    n, faces, mid = len(rings[0]), [], sum((sum(r, Vector()) for r in rings), Vector()) / len(rings) / len(rings[0])
    for j, (a, b) in enumerate(zip(vs, vs[1:])):
        for k in range(n):
            i = (k + 1) % n
            if (j, k) not in holes:
                faces.append(p.bm.faces.new((a[k], a[i], b[i], b[k])))
                continue
            rim = [a[k], a[i], b[i], b[k]]
            c = sum((v.co for v in rim), Vector()) / 4
            inn = Vector((mid.x - c.x, 0, mid.z - c.z)).normalized() * depth
            deep = [p.bm.verts.new(v.co + inn) for v in rim]
            faces += [p.bm.faces.new((rim[m], rim[(m + 1) % 4], deep[(m + 1) % 4], deep[m])) for m in range(4)]
    p._finish(faces, mat, 0, "edge")


def hoop_half(y, s, side, wide=0.304, r=0.112, t=0.0025):
    """Half of one of the cage's hoops at height y, in front (s 1) or behind: the back of the strap, from one side round to the other, and which way
    its face looks. At the sides it steps in, so that what shuts it lies no further out than the rest."""
    h = wide / 2 - t
    c = h - (r - t)
    pts = [(0.1385, 0.0045), (0.1385, 0.034), (0.1410, 0.0385), (h - 0.0025, 0.0445), (h, 0.049)]
    pts += [(c + (r - t) * math.cos(a), c + (r - t) * math.sin(a)) for a in (math.radians(90 * k / 8) for k in range(9))][1:]
    line = [Vector((x, y, z * s)) for x, z in pts]
    line += [Vector((-q.x, y, q.z)) for q in reversed(line)]
    return line


def canister():
    """Hydride 12. Seven steel tubes in a basket of folded strap: they all meet in one cast head with one mouth, and stand in one cast boot."""
    p = Raw("Canister")
    random.seed(12)
    u = up()
    # The tubes. Each was closed with a weld a hand above the boot, and is brown there yet.
    for k in range(7):
        a, r = math.radians(60 * (k - 1) + 30), 0.0 if k == 0 else 0.1025
        w = at(r * math.cos(a), 0, r * math.sin(a), k * 47)
        p.lathe("hand_steel", w, [(0.030, -0.268), (0.038, -0.258), (0.038, -0.172)], 12)
        p.lathe("hand_tint", w, [(0.038, -0.172), (0.0381, -0.1585), (0.0395, -0.1565), (0.0401, -0.1535), (0.0395, -0.1505), (0.0381, -0.1485), (0.038, -0.139 + 0.004 * (k % 3))], 12)
        p.lathe("hand_steel", w, [(0.038, -0.139 + 0.004 * (k % 3)), (0.038, 0.160)], 12)
    # The boot: cast, its corners as they came out of the sand, a window low in each side to let wet out, a rubber sole.
    def ring(wide, deep, y, r):
        return [u @ Vector((a, b, y)) for a, b in rounded(wide, deep, r, 6)]
    foot = [(0.284, 0.102, -0.3215), (0.296, 0.108, -0.3195), (0.302, 0.110, -0.3135), (0.302, 0.110, -0.294), (0.302, 0.110, -0.258), (0.302, 0.110, -0.2475), (0.3005, 0.1093, -0.2470), (0.3005, 0.1093, -0.2460),
            (0.302, 0.110, -0.2455), (0.302, 0.110, -0.2370), (0.300, 0.109, -0.2320), (0.294, 0.106, -0.2290), (0.284, 0.101, -0.2280), (0.281, 0.100, -0.2300), (0.280, 0.100, -0.300)]
    flats = [k for k in range(28) if k % 7 == 6]
    windowed(p, "hand_cast", [ring(wide, wide, y, r) for wide, r, y in foot], {(3, k) for k in flats})
    loft(p, "rubber", u, [(0.262, 0.262, 0.092, -0.335), (0.276, 0.276, 0.098, -0.3335), (0.287, 0.287, 0.103, -0.329), (0.287, 0.287, 0.103, -0.3205)], n=5)
    loft(p, "shadow", u, [(0.276, 0.276, 0.098, -0.3190), (0.276, 0.276, 0.098, -0.3180)], n=4)
    # The basket: four uprights down its corners, three hoops round them in halves, and what the halves shut on.
    bent, thump = {}, tapped((0.118, -0.085, 0.118), 3)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        out = Vector((sx, 0, sz)).normalized()
        across = out.cross(Vector((0, 1, 0)))
        ys = [-0.250, -0.205, -0.165, -0.135, -0.110, -0.088, -0.070, -0.045, 0.0, 0.06, 0.115, 0.152]
        base = Vector((0.0373, 0, 0.0373)).length + 0.1095 - 0.0025 - 0.0026 - 0.0022
        line = []
        for y in ys:
            c = out * base + Vector((0, y, 0))
            if i == 0:  # this one was bent right in, and hammered out again as near straight as made no matter
                c -= out * 0.0075 * math.exp(-((y + 0.105) / 0.030) ** 2) + across * 0.0045 * math.exp(-((y + 0.085) / 0.035) ** 2)
            line.append(c)
        strip(p, "hand_ochre", line, outs_of(line, across, (0, line[0].y, 0)), across, 0.045)
        bent[i] = (out, across, base)
    for y in (-0.203, -0.045, 0.1175):
        for s in (1, -1):
            line = hoop_half(y, s, 0)
            outs = outs_of(line, (0, 1, 0), (0, y, 0))
            line = [c - o * 0.0028 * thump(c) if s > 0 else c for c, o in zip(line, outs)]
            strip(p, "hand_ochre", line, outs, (0, 1, 0), 0.045)
        for i, (out, across, base) in bent.items():
            for q in (-0.0115, 0.0115):
                c = out * 0.1688 + across * q * 0.95 + Vector((0, y + q, 0))
                rivet(p, aim(c - out * 0.0011, c + out * 0.01) @ at(0, -0.005, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            strip(p, "hand_ochre_kept", [Vector((sx * 0.1360, y, sz * 0.0130)) for y in (-0.245, 0.150)], [Vector((sx, 0, 0))] * 2, (0, 0, 1), 0.017)
        for y in (-0.130, 0.040):  # what shuts it: a hook of wire over a lip, drawn tight by a lever that goes past its middle and lies flat
            w = at(sx * 0.1385, y, 0, 90 * sx)
            loft(p, "hand_steel", w @ at(-0.0235, 0, 0), [(0.022, 0.034, 0.002, 0), (0.022, 0.034, 0.002, 0.002), (0.018, 0.030, 0.002, 0.0026)], n=1)
            for q in (-0.0125, 0.0125):
                p.box("hand_steel", w @ at(-0.0205, q, 0.0065), (0.013, 0.0022, 0.010), 0.0006, "hand_steel")
            p.tube("hand_steel", w @ Vector((-0.0190, -0.0158, 0.0085)), w @ Vector((-0.0190, 0.0158, 0.0085)), 0.0024, 7)
            loft(p, "hand_steel", w @ at(0.0235, 0, 0), [(0.024, 0.034, 0.002, 0), (0.024, 0.034, 0.002, 0.0022), (0.020, 0.030, 0.002, 0.0028)], n=1)
            skin(p, "hand_steel", [[w @ Vector((x, q, z)) for x, z in ((0.0120, 0.002), (0.0145, 0.002), (0.0160, 0.0095), (0.0125, 0.0115), (0.0105, 0.0095))] for q in (-0.0105, 0.0105)])
            lever = [(-0.0225, 0.0095), (-0.0120, 0.0138), (0.0020, 0.0140), (0.0125, 0.0150), (0.0245, 0.0181)]
            strip(p, "hand_steel", [w @ Vector((x, 0, z)) - w.to_3x3() @ Vector((0, 0, 0.0016)) for x, z in lever], [w.to_3x3() @ Vector((0, 0, 1))] * 5, w.to_3x3() @ Vector((0, 1, 0)), 0.0205, 0.0018, 0.0005)
            for q in (-0.0135, 0.0135):
                p.pipe("hand_bright", [w @ Vector(c) for c in ((-0.0190, q, 0.0085), (0.0100, q, 0.0112), (0.0172, q, 0.0085), (0.0172, 0, 0.0085))], 0.0013, 0.002, 6)
    # The head: one casting, dished toward the edge as the pilot's collar wants it, the line round it where the two halves of the mould met.
    head = [(0.268, 0.100, 0.1360), (0.284, 0.106, 0.1385), (0.2925, 0.1092, 0.1430), (0.294, 0.110, 0.1480), (0.294, 0.110, 0.1590), (0.2950, 0.1104, 0.1595), (0.2950, 0.1104, 0.1605), (0.2938, 0.110, 0.1610), (0.2938, 0.110, 0.1660),
            (0.2895, 0.1085, 0.1785), (0.2860, 0.107, 0.1885), (0.2660, 0.100, 0.2065), (0.2610, 0.098, 0.2105), (0.2540, 0.095, 0.2135), (0.2450, 0.091, 0.2145)]
    loft(p, "hand_cast", u, [(a, a, r, y) for a, r, y in head], n=6)
    p.lathe("hand_cast", at(), [(0.0830, 0.2135), (0.0805, 0.2155), (0.0745, 0.2290), (0.0715, 0.2325), (0.0670, 0.2340), (0.0480, 0.2340)], 26)
    # What the shoe in the pilot finds its way by: a collar with two ways cut in it, and over that the ring its fingers close on, worn bright.
    a0 = math.asin(0.007 / 0.050)
    rim = []
    for s in (1, -1):
        rim += [(0.050 * math.cos(a), 0.050 * math.sin(a)) for a in ((a0 + (math.pi - 2 * a0) * k / 13) - math.pi / 2 + (0 if s > 0 else math.pi) for k in range(14))]
        rim += [(-0.007 * -s, 0.041 * s), (0.007 * -s, 0.041 * s)] if s > 0 else [(-0.007, -0.041), (0.007, -0.041)]
    pierced(p, "hand_steel", up(0, 0.2475, 0), rim, [], 0.0290, 0.0012, "hand_steel")
    p.lathe("hand_bright", at(), [(0.0400, 0.2600), (0.0400, 0.2650), (0.0370, 0.2660), (0.0370, 0.2690), (0.0392, 0.2700), (0.0392, 0.2725), (0.0375, 0.2740), (0.0270, 0.2740)], 26)
    p.lathe("bronze", at(), [(0.0270, 0.2730), (0.0270, 0.2790), (0.0250, 0.2800), (0.0250, 0.2825), (0.0270, 0.2835), (0.0270, 0.2965), (0.0245, 0.3005), (0.0215, 0.3020), (0.0135, 0.3020), (0.0115, 0.3000)], 22)
    p.lathe("rubber", at(), [(0.0250, 0.2796), (0.0268, 0.2812), (0.0250, 0.2829)], 20)
    p.lathe("shadow", at(), [(0.0115, 0.3000), (0.0110, 0.2840), (0, 0.2840)], 14)
    # Low ribs from the collar out to the lugs that carry the bail: the whole weight of it hangs there.
    for s in (-1, 1):
        for q in (-0.026, 0.026):
            pierced(p, "hand_cast", at(0, 0, q), [(s * x, y) for x, y in ((0.062, 0.210), (0.107, 0.210), (0.107, 0.2330), (0.098, 0.2290), (0.062, 0.2290))][::s], [], 0.012, 0.0022, "hand_cast")
    # The bail: two forged lugs, the bar bolted through them, and the red grip on it, thick enough for a glove. Or a claw.
    lug = [(-0.0450, 0.206), (0.0450, 0.206), (0.0440, 0.222), (0.0330, 0.238), (0.0252, 0.262), (0.0225, 0.300)]
    lug += [(0.0225 * math.cos(a), 0.318 + 0.0225 * math.sin(a)) for a in (math.radians(-10 + 200 * k / 11) for k in range(12))] + [(-0.0225, 0.300), (-0.0252, 0.262), (-0.0330, 0.238), (-0.0440, 0.222)]
    for s in (-1, 1):
        pierced(p, "hand_cast", at(s * 0.1125, 0, 0, 90), lug, [], 0.017, 0.0022, "hand_cast")
        w = at(s * 0.1208, 0.318, 0, 0, 0, -90 * s)
        p.lathe("hand_steel", w, [(0.0125, 0), (0.0125, 0.0016), (0, 0.0016)], 14)
        hexed(p, w @ at(0, 0.0014, 0), 0.0075, 0.0062)
    grip = [(0.0170, -0.1035), (0.0205, -0.0980), (0.0225, -0.0955), (0.0225, -0.0880), (0.0205, -0.0860), (0.0215, -0.0835)]
    for k in range(9):  # the waves of it, one for each finger of two hands, hardly to be seen now
        y = -0.0800 + k * 0.0200
        grip += [(0.0218, y), (0.0208, y + 0.0100)] if k < 8 else [(0.0218, y)]
    grip += [(r, -y) for r, y in reversed(grip[:6])]
    p.lathe("hand_red", at(0, 0.318, 0, 0, 0, 90), grip, 16)
    wrap(p, at(0, 0.318, 0, 0, 0, 90) @ at(0, 0, 0, 90), "grease", 0.0224, -0.045, 10, 5.0, 8, 0.0004, False)
    wrap(p, at(0, 0.318, 0, 0, 0, 90) @ at(0, 0, 0, 90), "grease", 0.0224, 0.040, -8, 4.6, 8, 0.0004, False)
    # What it says. The plate is riveted to the middle hoop, front; the number is on a bit of sheet welded on behind.
    f = at(0, -0.045, 0.1520)
    for x in (-0.043, 0.043):
        p.box("hand_ochre", f @ at(x, 0, 0.0016), (0.014, 0.040, 0.0036), 0.0006, "hand_ochre")
    loft(p, "hand_alu", f @ at(0, 0, 0.0034), [(0.110, 0.060, 0.004, 0), (0.110, 0.060, 0.004, 0.0012), (0.1088, 0.0588, 0.0035, 0.0018)], n=2)
    put(p, f @ at(0, 0, 0.0054), "can_plate", 8.0, lift=0.0004, laid=True)
    for x in (-0.0505, 0.0505):
        for y in (-0.0255, 0.0255):
            rivet(p, f @ at(x, y, 0.0051, 0, FACE), 0.0026, 0.0016, "hand_steel")
    b = at(0, -0.045, -0.1520, 180)
    loft(p, "hand_ochre", b, [(0.100, 0.082, 0.006, 0), (0.100, 0.082, 0.006, 0.0068), (0.0985, 0.0805, 0.0055, 0.0075)], n=3)
    put(p, b @ at(0, 0, 0.0075), "can_12", 4.0, lift=0.0004, laid=True)
    put(p, up(0, 0.2146, 0.1015), "can_stamp", 11.0, lift=0.0006)
    put(p, up(0, 0.2146, -0.1025, 180), "can_filled", 9.5, lift=0.0006)
    p.done()


# --- the phase relay ----------------------------------------------------------------------------------

def bottle(p, w, mat="hand_glaze", sick=False):
    """A sealed bottle 50 across and 110 long, standing along y: two dished caps of steel, and the bellows its stem works in."""
    p.lathe("hand_steel", w, [(0.0100, -0.0590), (0.0100, -0.0550), (0.0190, -0.0550), (0.0245, -0.0520), (0.0245, -0.0420), (0.0232, -0.0405)], 16)
    p.lathe(mat, w, [(0.0232, -0.0410), (0.0250, -0.0385), (0.0250, -0.0080), (0.0238, -0.0065), (0.0238, 0.0065), (0.0250, 0.0080), (0.0250, 0.0385), (0.0232, 0.0410)], 16)
    p.lathe("hand_steel", w, [(0.0232, 0.0405), (0.0245, 0.0420), (0.0245, 0.0520), (0.0190, 0.0550), (0.0100, 0.0550), (0.0100, 0.0590)], 16)


def relay():
    """Three sealed bottles in a frame of folded aluminium that slides on over a tube in the drive. Line in at the top fingers, load out at the bottom."""
    p = Raw("PartRelay")
    random.seed(33)
    circle = lambda r, n=36, x=0.0, y=0.0: [(x + r * math.cos(k * math.tau / n), y + r * math.sin(k * math.tau / n)) for k in range(n)]
    # The front: one sheet, open over each bottle and over each pair of fingers. Its top and foot are folded back; its sides stop at the fins.
    window = [(0.0862 * math.cos(a), 0.0862 * math.sin(a)) for a in (math.radians(-54 + 108 * k / 12) for k in range(13))]
    window += [(0.0560, 0.0755), (0.0600, 0.0790), (0.1035, 0.0790), (0.1075, 0.0750), (0.1075, 0.0460), (0.1115, 0.0415), (0.1240, 0.0415), (0.1275, 0.0380), (0.1275, -0.0380), (0.1240, -0.0415), (0.1115, -0.0415), (0.1075, -0.0460), (0.1075, -0.0750), (0.1035, -0.0790), (0.0600, -0.0790), (0.0560, -0.0755)]
    slots = [[(s * x, y) for x, y in window] for s in (-1, 1)] + [shift(rounded(0.128, 0.040, 0.008, 3), 0, 0.1130)]
    slots += [shift(rounded(0.026, 0.044, 0.005, 2), s * 0.1130, t * 0.1290) for s in (-1, 1) for t in (-1, 1)]
    pierced(p, "hand_green", at(0, 0, 0.0425), rounded(0.268, 0.3540, 0.003, 1), [circle(0.0795), *slots], 0.003, 0.0009, "hand_green")
    for s in (-1, 1):
        fold = [(0.1770, 0.0440), (0.1784, 0.0436), (0.1794, 0.0426), (0.1800, 0.0410), (0.1800, -0.0300), (0.1770, -0.0300), (0.1770, 0.0395)]
        skin(p, "hand_green", [[Vector((x, y * s, z)) for y, z in fold] for x in (-0.134, 0.134)])
    # The back sheet, and a lip turned in round each hole: the tube slides on those.
    pierced(p, "hand_green", at(0, 0, -0.0285), rounded(0.268, 0.3540, 0.003, 1), [circle(0.0795)], 0.003, 0.0009, "hand_green")
    for z0, z1 in ((0.0410, 0.0330), (-0.0270, -0.0190)):
        p.lathe("hand_green", at(0, 0, 0, 0, FACE), [(0.0795, z0), (0.0790, z0 + (z1 - z0) * 0.2), (0.0790, z1), (0.0815, z1), (0.0815, z0)], 26)
    # Its sides are what lose the heat: drawn metal, a web and nine fins, one pushed over where it was dropped.
    for s in (-1, 1):
        web = [(0.1310, 0.0405), (0.1310, -0.0355), (0.1345, -0.0355), (0.1345, 0.0405)]
        skin(p, "hand_fins", [[Vector((s * x, y, z)) for x, z in web] for y in (-0.1800, 0.1800)])
        for t in (-1, 1):  # in two banks, a plate across the outer end of each to keep a boot from folding them, and a bare hand's breadth between
            p.box("hand_fins", at(s * 0.1420, t * 0.1785, 0.0025), (0.0160, 0.0030, 0.0770), 0.0007, "hand_fins")
            for k in range(9):
                z = -0.0345 + k * 0.0092
                push = {(1, 1, 3): 0.0044, (1, 1, 4): 0.0030, (1, -1, 7): -0.0040, (-1, 1, 1): 0.0042, (-1, -1, 5): 0.0036, (-1, -1, 6): 0.0050}.get((s, t, k), 0.0)
                rows = []
                for y in (0.0330, 0.0360, 0.0640, 0.0860, 0.1080, 0.1770):
                    give = push if y == 0.0860 else 0.0
                    out = 0.1455 if y == 0.0330 else 0.1500 - abs(give) * 0.45
                    rows.append([Vector((s * x, t * y, v)) for x, v in ((0.1340, z), (out, z + give), (out, z + 0.0020 + give), (0.1340, z + 0.0020))])
                skin(p, "hand_fins", rows)
        for z in (-0.0220, 0.0270):
            hexed(p, at(s * 0.1343, 0.0, z, 0, 0, -90 * s), 0.0050, 0.0042)
        for y in (-0.150, 0.150):
            slotted(p, at(s * 0.1250, y, 0.0440, 0, FACE), 0.0048, 0.0022)
    # The bottles, one of them brown: it leaked, and its arc could not go out.
    for x, mat, w in ((0.1065, "hand_smoked", at(0.1055, 0, 0.0120)), (-0.1055, "hand_glaze", at(-0.1055, 0, 0.0120)), (0, "hand_glaze", at(0, 0.1135, 0.0120, 0, 0, 90))):
        bottle(p, w, mat)
    # Copper from cap to finger, tinned where it is bare; at the back each folds over into the two fingers that bite the drive's bars.
    for s in (-1, 1):
        for t in (-1, 1):
            pts = [(0.0585, 0.012), (0.0610, 0.0150), (0.0930, 0.0200), (0.1080, 0.0260), (0.1520, 0.0260), (0.1560, 0.0220), (0.1560, -0.0280), (0.1530, -0.0330)]
            line = [Vector((s * 0.1130, t * y, z)) for y, z in pts]
            strip(p, "hand_tin", line, outs_of(line, (1, 0, 0), (s * 0.113, 0, -0.01)), (1, 0, 0), 0.018, 0.004, 0.0008)
            p.box("hand_tin", at(s * 0.1090, t * 0.0585, 0.012), (0.024, 0.005, 0.022), 0.001, "hand_tin")
            slotted(p, at(s * 0.1130, t * 0.1160, 0.0302, 0, FACE), 0.0052, 0.003, "bronze")
            p.box("hand_dark", at(s * 0.1150, t * 0.1300, -0.0352), (0.040, 0.080, 0.0112), 0.0020, "hand_dark")
            for q in (-0.0098, 0.0098):
                bow = [(-0.0375, -0.0355), (-0.0300, -0.0390), (-0.0150, -0.0430), (0.0, -0.0460 + 0.0040 * 0), (0.0150, -0.0430), (0.0300, -0.0390), (0.0375, -0.0355)]
                line = [Vector((s * 0.1150 + q, t * 0.1300 + y, z + 0.0028)) for y, z in bow]
                strip(p, "hand_copper", line, [Vector((0, 0, -1))] * 7, (1, 0, 0), 0.0165, 0.0028, 0.0006)
        line = [Vector((s * x, y, 0.0120)) for x, y in ((0.0600, 0.1135), (0.0800, 0.1135), (0.0920, 0.1290), (0.1090, 0.1290))]
        strip(p, "hand_tin", line, outs_of(line, (0, 0, 1), (0, 0, 0.012)), (0, 0, 1), 0.016, 0.003, 0.0006)
    # Pressed so that the back does not drum; a screw at each corner; the lead that works it comes out through a bush.
    back = at(0, 0, -0.0300, 180)
    for y in (-0.1350, 0.1200):
        loft(p, "hand_green", back @ at(0, y, 0), [(0.130, 0.026, 0.010, -0.0005), (0.122, 0.018, 0.008, 0.0040), (0.118, 0.014, 0.007, 0.0046)], n=3)
    for sx in (-1, 1):
        for y in (-0.068, 0.068):
            slotted(p, back @ at(sx * 0.1150, y, 0, 0, FACE), 0.0048, 0.0022)
    p.lathe("rubber", back @ at(-0.050, -0.1000, 0, 0, FACE), [(0.0090, 0), (0.0090, 0.0030), (0.0070, 0.0050), (0.0050, 0.0050), (0.0045, 0.0010), (0, 0.0010)], 11)
    put(p, back @ at(0.0, -0.0990, 0), "relay_name", 13.0, lift=0.0004)
    put(p, back @ at(0.088, 0.010, 0), "scrapes", 10.0, 90, lift=0.0003)
    put(p, back @ at(-0.088, -0.015, 0), "scrapes", 12.0, 86, lift=0.0003)
    for x in (-0.096, 0.096):
        slotted(p, at(x, 0.1799, 0.0060), 0.0048, 0.0007)
    p.box("shadow", at(0, 0.1800, -0.0215), (0.266, 0.0008, 0.0012), 0)  # the lap where front and back were folded together
    put(p, up(-0.070, 0.1800, 0.010), "grease", 7.0, 0, lift=0.0003, laid=True)
    # What pulls the three stems: a flat box under the hole, its cover on two screws, and the lead out of it to the plug in its foot.
    loft(p, "hand_dark", at(0, -0.1330, -0.0270), [(0.168, 0.074, 0.005, 0), (0.168, 0.074, 0.005, 0.062), (0.164, 0.070, 0.004, 0.064)], n=2)
    # Two red bars to take it by, each on a pair of feet screwed down.
    for s in (-1, 1):
        for y in (-0.058, 0.058):
            loft(p, "hand_steel", at(s * 0.1220, y, 0.0440), [(0.0230, 0.0300, 0.004, 0), (0.0230, 0.0300, 0.004, 0.0040), (0.0205, 0.0275, 0.003, 0.0055)], n=2)
            p.lathe("hand_steel", at(s * 0.1220, y, 0.0440, 0, FACE), [(0.0092, 0.004), (0.0092, 0.0200)], 12)
        p.pipe("hand_red", [(s * 0.1220, -0.0580, 0.0590), (s * 0.1220, -0.0580, 0.0775), (s * 0.1220, 0.0580, 0.0775), (s * 0.1220, 0.0580, 0.0590)], 0.0105, 0.016, 12)
    # Four screws that cannot be lost: knurled, their slots opened out by the wrong driver.
    for sx in (-1, 1):
        for sy in (-1, 1):
            w = at(sx * 0.0720, sy * 0.1620, 0.0440, 0, FACE)
            p.lathe("hand_steel", w, [(0.0110, 0), (0.0110, 0.0012), (0.0085, 0.0012), (0.0085, 0.0070), (0.0076, 0.0082), (0, 0.0082)], 16)
            p.box("shadow", w @ at(0, 0.0083, 0, 25 + sx * 40 + sy * 13), (0.0150, 0.0003, 0.0024), 0)
    put(p, at(0, -0.1050, 0.0440), "relay_name", 8.0, lift=0.0004)
    put(p, at(0, 0.1620, 0.0440), "relay_line", 8.0, lift=0.0004)
    put(p, at(0, -0.1620, 0.0440), "relay_load", 8.0, lift=0.0004)
    put(p, at(0.004, -0.1300, 0.0440), "relay_pen", 11.0, 3, lift=0.0004)
    put(p, at(-0.045, -0.1480, 0.0440), "scrapes", 9.0, -24, lift=0.0003)
    put(p, at(-0.050, 0.0830, 0.0440), "bare2", 16.0, 35, lift=0.0003)
    wrap(p, at(0.1220, 0, 0.0775), "bare_dark", 0.0105, 0.021, 24, 8.0, 8, 0.0004, False)  # the right hand did the work
    wrap(p, at(-0.1220, 0, 0.0775), "grease", 0.0105, -0.010, -10, 6.0, 8, 0.0004, False)
    p.done()


# --- the plug -----------------------------------------------------------------------------------------

def plug_on(p, w, tail=True, sides=18, plain=False, head=False):
    """The end of a lead, its nose along w's y. One grip moulded on, ten ribs round it and a flat where it says what it is; a collar with two pins that
    turn into the socket; a boot of five rings that closes on the lead. `plain`: one of two on a coil,
    where less will do. `head`: the collar and nose alone, for what has a plug and no lead."""
    k0 = 0.6 if plain else 1.0
    # The nose: a sleeve, and in it the three holes that the socket's pins go up.
    p.lathe("bronze", w, [(0.0290, 0.054), (0.0300, 0.057), (0.0300, 0.0890)], round(16 * k0))
    p.lathe("hand_bright", w, [(0.0300, 0.0890), (0.0290, 0.0910), (0.0290, 0.0935), (0.0300, 0.0950), (0.0300, 0.0965), (0.0288, 0.0980), (0.0262, 0.0980), (0.0255, 0.0970)], round(16 * k0))
    p.lathe("shadow", w, [(0.0255, 0.0970), (0.0255, 0.0885)], round(16 * k0))
    p.box("shadow", w @ at(0, 0.0800, 0.0297), (0.0060, 0.0300, 0.0012), 0)  # the way for the socket's key
    p.lathe("hand_cast", w, [(0.0256, 0.0885), (0.0245, 0.0905), (0, 0.0905)], round(14 * k0))
    for k in range(3):  # what the socket's pins go up
        a = k * math.tau / 3 + 0.4
        q = w @ at(0.0130 * math.cos(a), 0.0905, 0.0130 * math.sin(a))
        p.lathe("bronze", q, [(0.0070, 0), (0.0066, 0.0012), (0.0052, 0.0012), (0.0050, 0.0002)], round(11 * k0))
        p.lathe("shadow", q, [(0.0050, 0.0003), (0, 0.0003)], round(9 * k0))
    p.lathe("seam", w, [(0.0395, 0.0565), (0.0445, 0.0590), (0.0440, 0.0625), (0.0370, 0.0635), (0.0290, 0.0635)], round(20 * k0))
    # The collar turns on the grip behind it; four flats for a strap wrench, and two pins.
    p.lathe("hand_steel", w, [(0.0300, 0.0560), (0.0430, 0.0560), (0.0452, 0.0545), (0.0464, 0.0520), (0.0464, 0.0400), (0.0440, 0.0385), (0.0440, 0.0345), (0.0464, 0.0330), (0.0464, 0.0220), (0.0450, 0.0205), (0.0380, 0.0205)], round(20 * k0))
    for k in range(0 if plain else 20):  # cut to be turned with a wet hand
        p.box("hand_steel", w @ at(0, 0.0275, 0, k * 18 + 9) @ at(0.0461, 0, 0), (0.0012, 0.0100, 0.0032), 0)
    for s in (0, 180):
        p.lathe("hand_bright", w @ at(0, 0.0365, 0, s) @ at(0.0430, 0, 0, 0, 0, -90), [(0.0072, 0), (0.0072, 0.0014), (0.0058, 0.0016), (0.0058, 0.0034), (0.0048, 0.0041), (0, 0.0041)], round(9 * k0))
    p.lathe("hand_ochre", w, [(0.0360, 0.0205), (0.0408, 0.0200), (0.0412, 0.0190), (0.0412, 0.0095), (0.0405, 0.0083), (0.0350, 0.0080)], round(20 * k0))
    if head:
        return
    p.lathe("hand_cast", w, [(0.0395, 0.0084), (0.0250, 0.0084)], round(14 * k0))
    # The grip.
    rows = []
    prof = [(0.0335, 0.0085), (0.0335, 0.0060)]
    for k in range(10):
        y = 0.0050 - k * 0.0072
        prof += [(0.0365, y - 0.0008), (0.0365, y - 0.0036), (0.0335, y - 0.0046)]
    prof += [(0.0335, -0.0690), (0.0315, -0.0730)]
    for r, y in prof:
        row = []
        for t in range(sides):
            a = t * math.tau / sides
            q = min(r, 0.0338 / abs(math.sin(a))) if abs(math.sin(a)) > 0.86 and -0.0600 < y < 0.0040 else r
            if abs(math.sin(a)) > 0.86 and -0.0600 < y < 0.0040:
                q = 0.0338 / abs(math.sin(a))
            row.append(w @ Vector((q * math.cos(a), y, -q * math.sin(a))))
        rows.append(row)
    skin(p, "rubber", rows, ends=False)
    # The boot, and the lead in it.
    boot = [(0.0315, -0.0725)]
    for k in range(5):
        r, y = 0.0300 - 0.0027 * k, -0.0760 - k * 0.0156
        boot += [(r, y), (r + 0.0003, y - 0.0060), (r - 0.0022, y - 0.0082), (r - 0.0045, y - 0.0100), (r - 0.0045, y - 0.0140)]
    boot = boot[:-2] + [(0.0180, -0.1545), (0.0180, -0.1590), (0.0174, -0.1600), (0.0100, -0.1600)]
    p.lathe("hand_lead", w, boot + ([(0, -0.1600)] if tail else []), round(16 * k0))


def plug():
    p = Raw("Plug")
    w = at(0, 0, 0, 0, -FACE)
    plug_on(p, w)
    for y in (0, 180):
        put(p, at(0, 0, 0, 0, 0, y) @ up(0, 0.0338, 0.0290), "plug_rate", 10.0, 0, lift=0.0003, laid=True)
    for y, r_, name, dots, turn in ((0.0285, 0.0466, "scrapes", 15.0, -80), (0.0470, 0.0466, "scrapes", 17.0, 60), (0.0142, 0.0413, "scrapes", 19.0, 10),
                                    (0.0142, 0.0413, "bare1", 17.0, 150), (-0.0300, 0.0367, "scuffs", 15.0, 90), (-0.0350, 0.0367, "scuffs", 15.0, -95)):
        wrap(p, w, name, r_, y, turn, dots, 9)
    # Somebody's tape, where the grip meets the boot: this lead was mended, or lent.
    p.lathe("hand_canvas", w, [(0.0300, -0.0668), (0.0341, -0.0674), (0.0343, -0.0700), (0.0325, -0.0745), (0.0312, -0.0790), (0.0290, -0.0796)], 12)
    p.done()


# --- the hall's fuse ----------------------------------------------------------------------------------

def fuse():
    """A body of glazed ceramic full of sand between two tinned caps. Bright only where the jaws bite."""
    p = Raw("PartFuse")
    random.seed(9)
    p.lathe("hand_glaze", at(), [(0.0440, -0.0790), (0.0455, -0.0740), (0.0455, -0.0055)], 18)
    p.lathe("hand_amber", at(), [(0.0455, -0.0055), (0.0457, -0.0050), (0.0457, 0.0050), (0.0455, 0.0055)], 18)
    p.lathe("hand_glaze", at(), [(0.0455, 0.0055), (0.0455, 0.0740), (0.0440, 0.0790)], 18)
    for s in (-1, 1):
        w = at(0, 0, 0, 0, 0, 0 if s > 0 else 180)
        p.lathe("hand_tin", w, [(0.0440, 0.0770), (0.0478, 0.0775), (0.0497, 0.0790), (0.0497, 0.0830), (0.0478, 0.0850), (0.0470, 0.0870), (0.0484, 0.0890), (0.0484, 0.1100), (0.0462, 0.1112)], 18)
        p.lathe("hand_bright", w, [(0.0462, 0.1112), (0.0460, 0.1125), (0.0460, 0.1235), (0.0462, 0.1248)], 18)
        p.lathe("hand_tin", w, [(0.0462, 0.1248), (0.0484, 0.1260), (0.0484, 0.1530), (0.0470, 0.1565), (0.0430, 0.1580), (0.0380, 0.1572), (0.0290, 0.1572), (0.0275, 0.1590), (0, 0.1590)], 18)
        pierced(p, "hand_tin", w @ at(0, 0.1680, 0), [(-0.0330, -0.0100), (0.0330, -0.0100), (0.0330, 0.0070), (0.0280, 0.0120), (-0.0280, 0.0120), (-0.0330, 0.0070)], [[(0.0045 * math.cos(k * math.tau / 12), 0.0010 + 0.0045 * math.sin(k * math.tau / 12)) for k in range(12)]], 0.009, 0.0008, "hand_tin")
        for x in (-0.0200, 0.0200):
            for q in (-0.0150, 0.0150):
                rivet(p, w @ at(x, 0.1586, q), 0.0040, 0.0014, "hand_tin")
    # A band round the body and the red pull moulded on it, a hole through that for one finger.
    for y in (-0.0330, 0.0330):
        p.lathe("hand_cast", at(), [(0.0450, y - 0.0050), (0.0470, y - 0.0046), (0.0470, y + 0.0046), (0.0450, y + 0.0050)], 18)
        for s in (-1, 1):  # each band ends in an ear beside the pull, and one screw through both draws it tight
            p.box("hand_cast", at(s * 0.0165, y, 0.0485), (0.0035, 0.0120, 0.0150), 0.0008, "hand_cast")
        p.tube("hand_steel", (-0.0205, y, 0.0520), (0.0205, y, 0.0520), 0.0021, 7)
        hexed(p, at(0.0182, y, 0.0520, 0, 0, -90), 0.0038, 0.0032)
        hexed(p, at(-0.0182, y, 0.0520, 0, 0, 90), 0.0038, 0.0032)
    for y in (-0.0775, 0.0775):  # the cement the caps were set in
        p.lathe("hand_smoked", at(), [(0.0454, y - 0.0022), (0.0462, y - 0.0012), (0.0462, y + 0.0020)], 18)
    outer = [(0.0400, -0.0460), (0.0480, -0.0460), (0.0600, -0.0445), (0.0665, -0.0400), (0.0700, -0.0310), (0.0700, 0.0310), (0.0665, 0.0400), (0.0600, 0.0445), (0.0480, 0.0460), (0.0400, 0.0460)]
    hole = [(0.0545 + x, y) for x, y in rounded(0.0150, 0.0560, 0.0070, 4)]
    pierced(p, "hand_red", at(0, 0, 0, -90), outer, [hole], 0.0260, 0.0040, "hand_red")
    wrap(p, at(), "fuse_rate", 0.0455, 0.0592, -66, 8.0)
    wrap(p, at(), "chip", 0.0455, -0.0610, -96, 9.0, 5)
    wrap(p, at(), "grease", 0.0455, -0.022, 48, 6.0, 7, 0.0003)
    wrap(p, at(), "grease", 0.0455, 0.022, -104, 5.0, 7, 0.0003)
    wrap(p, at(), "wept", 0.0455, 0.0560, -122, 9.0, 5, 0.0003)
    p.done()


# --- the grip ------------------------------------------------------------------------------------------

def grip():
    """What a cold line is worked with: a bar for two fists on two rods. Its middle is where it meets the wall, pushed home. A line is cut in the rods
    for every pull there is in it, so that whoever pulls can count."""
    p = Raw("Grip")
    random.seed(4)
    for s in (-1, 1):
        w = at(s * 0.115, 0, 0, 0, FACE)  # its y runs to +z
        line = [(0.0155, -0.3400), (0.0195, -0.3360)]
        for k in range(4, 0, -1):
            z = -0.0675 * k
            line += [(0.0195, z - 0.0013), (0.0182, z - 0.0008), (0.0182, z + 0.0008), (0.0195, z + 0.0013)]
        p.lathe("hand_rod", w, line + [(0.0195, 0.0850)], 12)
        p.lathe("bronze", w, [(0, -0.3480), (0.0120, -0.3480), (0.0155, -0.3450), (0.0155, -0.3380)], 12)
        for k in range(1, 5):
            wrap(p, at(s * 0.115, 0, 0, 0, FACE) @ at(0, 0, 0, 180), f"grip_{k}", 0.0195, -0.0675 * k + 0.0095, 0, 10.0, 3)
        # The collar that stops it at the wall: two bolts through a rubber face.
        p.lathe("rubber", w, [(0.0200, -0.0030), (0.0330, -0.0030), (0.0330, 0.0010), (0.0200, 0.0010)], 16)
        p.lathe("hand_cast", w, [(0.0200, 0.0010), (0.0345, 0.0010), (0.0355, 0.0025), (0.0355, 0.0100), (0.0345, 0.0115), (0.0255, 0.0125), (0.0240, 0.0240), (0.0195, 0.0245)], 13)
        for a in (40, 220):
            hexed(p, w @ at(0, 0.0112, 0, a) @ at(0.0295, 0, 0), 0.0045, 0.0045)
        # Where rod meets bar: a clamp cast in two halves, drawn together by a bolt above and one below.
        g = at(s * 0.115, 0, 0.115, 0, 0, 90)
        p.lathe("hand_cast", g, [(0.0355, -0.0225), (0.0395, -0.0220), (0.0405, -0.0205), (0.0405, 0.0205), (0.0395, 0.0220), (0.0355, 0.0225)], 16)
        p.lathe("hand_cast", w, [(0.0265, 0.0700), (0.0275, 0.0720), (0.0290, 0.0950)], 16)
    b = at(0, 0, 0.115, 0, 0, 90)  # its y runs along the bar, to -x
    for s in (-1, 1):
        c = at(0, 0, 0.115, 0, 0, 90 if s > 0 else -90)
        p.lathe("hand_red", c, [(0.0345, 0.1365), (0.0358, 0.1375), (0.0358, 0.1660), (0.0345, 0.1670)], 14)
        p.lathe("hand_steel", c, [(0.0352, 0.1668), (0.0352, 0.1688), (0.0338, 0.1700), (0.0070, 0.1700), (0.0070, 0.1690), (0, 0.1690)], 14)
    # The sleeve: rubber moulded on canvas over a steel tube, ribbed.
    sides, prof, n = 26, [], 15
    prof.append((-0.0930, 0.0345))
    for k in range(n):
        y = -0.0840 + k * 0.0120
        prof += [(y - 0.0034, 0.0360), (y + 0.0034, 0.0360), (y + 0.0060, 0.0340)]
    prof.append((0.0930, 0.0345))

    skin(p, "rubber", [[b @ Vector((r * math.sin(t * math.tau / sides), y, r * math.cos(t * math.tau / sides))) for t in range(sides)] for y, r in prof], ends=False)
    wrap(p, b, "worn_pad", 0.0360, 0.0, 28, 10.0, 9, 0.0003, False)  # on the side the palms are
    p.done()


# --- the flask -----------------------------------------------------------------------------------------

def flask():
    """Two walls of spun aluminium with nothing between them, and slush of nitrogen inside. Its plug lies loose, for what boils has to get out."""
    p = Raw("Flask")
    random.seed(63)
    prof = [(0.1300, -0.2920), (0.1460, -0.2900), (0.1535, -0.2820), (0.1550, -0.2700)]
    prof += [(0.1550, y) for y in (-0.240, -0.205, -0.170, -0.135, -0.100, -0.065, -0.030, 0.005, 0.040, 0.075, 0.098)]
    for r, y in ((0.1546, 0.106), (0.1535, 0.114), (0.1512, 0.123), (0.1480, 0.132), (0.1438, 0.141), (0.1390, 0.150), (0.1333, 0.158), (0.1270, 0.166), (0.1198, 0.1738), (0.1120, 0.181), (0.1037, 0.1877), (0.0950, 0.194), (0.0862, 0.2002), (0.0770, 0.206), (0.0685, 0.2112), (0.0600, 0.216)):
        prof += [(r, y)]  # the line the spinner's roller left, going round
    prof += [(0.0470, 0.2240), (0.0390, 0.2330), (0.0368, 0.2440)]
    sides = 44
    dents = [(200, -0.150, 0.048, 0.0075), (150, -0.030, 0.034, 0.0045), (330, 0.020, 0.040, 0.0060), (30, -0.215, 0.036, 0.0050), (85, -0.120, 0.050, 0.0040), (280, -0.190, 0.030, 0.0050)]
    rows = []
    for r, y in prof:
        row = []
        for t in range(sides):
            a = t * math.tau / sides
            push = sum(deep * math.exp(-((math.remainder(a - math.radians(d), math.tau) * 0.155 / wide) ** 2 + ((y - h) / wide) ** 2)) for d, h, wide, deep in dents) if r > 0.12 else 0.0
            row.append(Vector(((r - push) * math.sin(a), y, (r - push) * math.cos(a))))
        rows.append(row)
    skin(p, "hand_alu", rows, ends=False)
    # Neck and lip, bare and rimed; inside it a plug of foam in a tin cap, tipped over by what came out under it.
    p.lathe("hand_frost", at(), [(0.0368, 0.2440), (0.0360, 0.2500), (0.0360, 0.2780), (0.0395, 0.2830), (0.0415, 0.2860), (0.0410, 0.2895), (0.0385, 0.2905), (0.0320, 0.2890), (0.0300, 0.2840), (0.0300, 0.2500)], 24)
    lid = at(0.0008, 0.2935, 0, 0, 0, -4.0)
    p.lathe("hand_canvas", lid, [(0.0280, -0.0350), (0.0286, 0.0010)], 16)
    p.lathe("hand_steel", lid, [(0.0286, 0.0005), (0.0470, 0.0000), (0.0480, 0.0012), (0.0480, 0.0060), (0.0465, 0.0078), (0.0300, 0.0100), (0.0140, 0.0110)], 22)
    for a in (20, 140, 260):  # it breathes by three slots
        p.box("shadow", lid @ at(0, 0.0091, 0, a) @ at(0.0380, 0, 0, 0, 0, -6), (0.0120, 0.0006, 0.0040), 0)
    p.lathe("hand_red", lid, [(0.0100, 0.0105), (0.0100, 0.0145), (0.0085, 0.0155), (0, 0.0155)], 10)
    p.pipe("hand_red", [lid @ Vector(c) for c in ((-0.0310, 0.0080, 0), (-0.0270, 0.0480, 0), (0.0270, 0.0480, 0), (0.0310, 0.0080, 0))], 0.0055, 0.012, 9)
    p.pipe("hand_steel", [lid @ Vector((-0.0440, 0.0060, 0.0100)), (-0.0560, 0.2920, 0.0200), (-0.0620, 0.2550, 0.0300), (-0.0480, 0.2390, 0.0240), (-0.0350, 0.2400, 0.0170)], 0.0014, 0.012, 5)  # and cannot be lost
    # The foot: a ring of rubber it stands in, ground away on the side it is always tipped over.
    ring = []
    for r, y in ((0.1420, -0.3050), (0.1500, -0.3100), (0.1660, -0.3100), (0.1700, -0.3060), (0.1700, -0.2560), (0.1660, -0.2520), (0.1555, -0.2510)):
        row = []
        for t in range(32):
            a = t * math.tau / 32
            worn = max(0.0, math.cos(a - math.radians(35))) ** 6
            row.append(Vector(((r - worn * (0.010 if y < -0.30 and r > 0.15 else 0.0)) * math.sin(a), y + worn * (0.009 if y < -0.30 and r > 0.16 else 0.0), (r - worn * (0.010 if y < -0.30 and r > 0.15 else 0.0)) * math.cos(a))))
        ring.append(row)
    skin(p, "rubber", ring, ends=False)
    p.lathe("rubber", at(), [(0, -0.3000), (0.1420, -0.3050)], 23)
    # Two straps, and a loop bolted to both on each side. The upper is steel. The lower was lost, and is somebody's belt cut short.
    def band(y, mat, r=0.1555, t=0.004, wide=0.025, n=40):
        pts = [Vector(((r + 0.0002) * math.sin(k * math.tau / n), y, (r + 0.0002) * math.cos(k * math.tau / n))) for k in range(n + 1)]
        strip(p, mat, pts, [Vector((c.x, 0, c.z)).normalized() for c in pts], (0, 1, 0), wide, t)
    band(0.0700, "hand_steel")
    band(-0.0580, "hand_belt")
    f = at(0, 0.0700, 0.1595)  # drawn tight by one bolt through two ears
    for s in (-1, 1):
        p.box("hand_steel", f @ at(s * 0.0110, 0, 0.0055), (0.0030, 0.0240, 0.0130), 0.0007, "hand_steel")
    p.tube("hand_steel", f @ Vector((-0.0200, 0, 0.0070)), f @ Vector((0.0200, 0, 0.0070)), 0.0028, 7)
    hexed(p, f @ at(0.0125, 0, 0.0070, 0, 0, -90), 0.0050, 0.0050)
    hexed(p, f @ at(-0.0125, 0, 0.0070, 0, 0, 90), 0.0050, 0.0050)
    f = at(0, -0.0580, 0.1600)  # its buckle, the tongue in the last hole but one, and the end sticking out
    pierced(p, "bronze", f @ at(0.0100, 0, 0.0040), rounded(0.0340, 0.0400, 0.006, 3), [rounded(0.0240, 0.0290, 0.003, 2)], 0.0040, 0.0012, "bronze")
    p.box("bronze", f @ at(0.0080, 0, 0.0068), (0.0300, 0.0036, 0.0028), 0.0008, "bronze")
    tail = [Vector((x, -0.0580 - 0.05 * max(0, -x - 0.02) ** 1.0, z)) for x, z in ((0.0240, 0.1620), (0.0000, 0.1650), (-0.0200, 0.1652), (-0.0400, 0.1610), (-0.0600, 0.1570), (-0.0760, 0.1530))]
    strip(p, "hand_belt", tail, outs_of(tail, (0, 1, 0), (0, -0.058, 0)), (0, 1, 0), 0.0240, 0.0035)
    for x in (-0.030, -0.046, -0.062):
        p.lathe("shadow", at(x, -0.0590, 0.1660 + (x + 0.03) * 0.27, -14, FACE), [(0.0022, 0), (0, 0.0002)], 7)
    b = at(0, 0.0060, 0, 180)  # behind: a rail it hangs by on a sled
    pierced(p, "hand_steel", b @ at(0, 0, 0.1660), rounded(0.050, 0.170, 0.006, 2), [rounded(0.022, 0.060, 0.010, 3)], 0.0040, 0.0010, "hand_steel")
    for y in (-0.064, 0.064):
        p.box("hand_steel", b @ at(0, y, 0.1600), (0.030, 0.020, 0.010), 0.001, "hand_steel")
        hexed(p, b @ at(0, y, 0.1680, 0, FACE), 0.0065, 0.0060)
    for y in (-0.040, 0.050):
        p.box("rubber", b @ at(0.0, y, 0.1735), (0.034, 0.016, 0.0110), 0.002) if y > 0 else None
    for s in (-1, 1):
        for y in (-0.0580, 0.0700):
            loft(p, "hand_steel", at(s * 0.1585, y, 0, 90 * s), [(0.034, 0.024, 0.003, 0), (0.034, 0.024, 0.003, 0.0045), (0.030, 0.020, 0.002, 0.0055)], n=2)
            hexed(p, at(s * 0.1640, y, 0.0110, 0, 0, -90 * s), 0.0040, 0.0036)
            hexed(p, at(s * 0.1640, y, -0.0110, 0, 0, -90 * s), 0.0040, 0.0036)
        p.pipe("hand_red" if s > 0 else "hand_red", [(s * 0.1600, -0.0580, 0.0), (s * 0.2195, -0.0480, 0.0), (s * 0.2195, 0.0600, 0.0), (s * 0.1600, 0.0700, 0.0)], 0.0095, 0.026, 10)
    wrap(p, at(0.2195, 0.006, 0), "bare_dark", 0.0095, 0.0, 70, 9.0, 8, 0.0004, False)
    wrap(p, at(-0.2195, 0.006, 0), "bare_dark", 0.0095, -0.01, -70, 10.0, 8, 0.0004, False)
    wrap(p, at(), "flask_name", 0.1550, 0.0060, 0, 8.0, 9)
    for turn, dots, y in ((-70, 4.6, -0.226), (48, 5.4, -0.230), (165, 4.2, -0.224)):
        wrap(p, at(), "bloom", 0.1550, y, turn, dots, 7, 0.0003)
    for turn in (0, 180):
        wrap(p, at(), "rime", 0.0362, 0.2640, turn, 5.6, 9, 0.0004)
    p.done()


# --- a lead, coiled ------------------------------------------------------------------------------------

def coil():
    """Fifteen metres of lead laid up by hand, held by three ties of webbing. Its two ends are tucked in where nobody treads on them."""
    p = Raw("CableCoil")
    random.seed(5)
    # Five turns, three on the deck and two in the hollows of those; the last climbs over them and comes in to its plug. u: turns gone, the way it was laid.
    low, mid, start = -0.0418, -0.0113, 148.6

    def eased(v, a, b):
        v = min(1.0, max(0.0, (v - a) / (b - a)))
        return v * v * (3 - 2 * v)

    def lay(r, y, u):  # where that is, a hair out of true: it was done by hand
        a = math.radians(start - 360 * u)
        r += 0.0022 * math.sin(a * 3 + 1) - 0.0085 * max(0.0, -math.cos(a)) ** 2
        return Vector((r * math.cos(a), y + 0.0010 * math.sin(a * 5), r * math.sin(a)))
    pts = []
    for k in range(int(4.85 * 32) + 1):
        u = k / 32
        n, v = int(u), u % 1.0
        out, bump = eased(v, 0.85, 1.0), 0.0045 * (eased(v, 0.80, 0.86) - eased(v, 0.99, 1.0))
        r, y = ((0.164 + 0.036 * out, low), (0.200 + 0.036 * out, low), (0.236 - 0.018 * eased(v, 0.56, 0.68), low + (mid - low) * eased(v, 0.56, 0.68) + bump),
                (0.218 - 0.036 * eased(v, 0.44, 0.56), mid + bump + 0.0045 * eased(v, 0.42, 0.48) * (1 - eased(v, 0.52, 0.58))),
                (0.182 + 0.018 * eased(v, 0.35, 0.45), mid + 0.0316 * eased(v, 0.33, 0.44) + 0.0070 * eased(v, 0.40, 0.46) * (1 - eased(v, 0.55, 0.64))))[n]
        pts.append(lay(r, y, u))

    def lead(line, n=8):
        rows, side = [], None
        for k, c in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            side = way.cross(Vector((0, 1, 0))).normalized()
            rows.append([c + (side * math.cos(t * math.tau / n) + way.cross(side) * math.sin(t * math.tau / n)) * 0.0177 for t in range(n)])
        skin(p, "hand_lead", rows, smooth=True)
    for s in (1, -1):  # each end comes off the top of the coil, over the other's nose, and lies in the middle
        turn = at(0, 0, 0, 0 if s > 0 else 180)
        lie = turn @ at(0.0190, -0.0135, 0.0480, -90, 0, 0)
        plug_on(p, lie @ at(0, 0, 0, 0, -FACE) @ at(0, 0, 0, 25), tail=False, sides=12, plain=True)
        tail = lie @ Vector((0, 0, 0.1540))
        way = (lie @ Vector((0, 0, 0.16)) - lie @ Vector((0, 0, 0.10))).normalized()
        over = [tail + way * -0.012, tail + way * -0.002, tail + way * 0.012 + Vector((0, 0.004, 0))]
        over += [turn @ Vector(c) for c in ((-0.1655, 0.0200, 0.0330), (-0.1810, 0.0416, 0.0020), (-0.1890, 0.0462, -0.0330))]
        if s > 0:  # the last turn's own end
            lead(pts + curve([pts[-1]] + over[::-1], 0.016)[1:], 9)
        else:  # the first turn's, brought up inside and out over the rest; where the two pass is under a tie
            top = [lay(0.200, 0.0195, k / 32) for k in range(0, 10)]
            lead(top + curve([top[-1]] + over[::-1], 0.016)[1:], 9)
    for k in range(3):
        a = k * math.tau / 3 + 0.525
        w = at(0.2030 * math.cos(a), -0.0092, 0.2030 * math.sin(a), -math.degrees(a) + (3, 0, -3)[k])
        line = [w @ Vector((x, y, 0)) for x, y in rounded(0.1185, 0.0998, 0.036, 4)]
        line.append(line[0])
        strip(p, "hand_web", line, outs_of(line, w.to_3x3() @ Vector((0, 0, 1)), w.translation), w.to_3x3() @ Vector((0, 0, 1)), 0.025, 0.0018, 0.0005)
        c = at(0.268 * math.cos(a), 0.0, 0.268 * math.sin(a), -math.degrees(a) + 90)  # a buckle of bent wire, and the end left over
        pierced(p, "hand_steel", c @ at(0, 0, 0.0010), rounded(0.030, 0.034, 0.004, 2), [rounded(0.022, 0.020, 0.002, 2)], 0.0040, 0.0010, "hand_steel")
        end = [c @ Vector((0.0, y, z)) for y, z in ((0.012, 0.0010), (0.0, 0.0050), (-0.020, 0.0060), (-0.040, 0.0010 - 0.002 * k), (-0.052, -0.0060))]
        strip(p, "hand_web", end, outs_of(end, c.to_3x3() @ Vector((1, 0, 0)), (0, 0, 0)), c.to_3x3() @ Vector((1, 0, 0)), 0.021, 0.0016, 0.0005)
    p.done()


# --- the flywheel --------------------------------------------------------------------------------------

def gyre():
    """A flywheel to carry: it runs in a vacuum in a sealed steel can, hung by two bolts in a stirrup of plate. The only part that turns where it can be
    seen is the end of its shaft, in front (GyreWheel). Behind is a plug that goes in any socket."""
    p = Raw("Gyre")
    random.seed(22)
    z = at(0, 0, 0, 0, FACE)  # its y runs to +z
    # The can, in two halves: the back spun deep, the front a dished lid; a weld round the back, and a bolted flange where they meet.
    p.lathe("hand_can", z, [(0.0600, -0.1010), (0.0900, -0.0960), (0.1180, -0.0840), (0.1360, -0.0660), (0.1440, -0.0440), (0.1440, -0.0310)], 30)
    p.lathe("hand_tint", z, [(0.1440, -0.0310), (0.1440, -0.0240), (0.1455, -0.0225), (0.1462, -0.0200), (0.1455, -0.0175), (0.1440, -0.0160), (0.1440, -0.0090)], 30)
    p.lathe("hand_can", z, [(0.1440, -0.0090), (0.1440, 0.0210)], 30)
    for a, b in ((0.0210, 0.0300), (0.0325, 0.0415)):
        p.lathe("hand_cast", z, [(0.1430, a), (0.1640, a), (0.1650, a + 0.0010), (0.1650, b - 0.0010), (0.1640, b), (0.1430, b)], 30)
    p.lathe("shadow", z, [(0.1630, 0.0300), (0.1630, 0.0325)], 24)
    p.lathe("hand_can", z, [(0.1440, 0.0415), (0.1440, 0.0830), (0.1405, 0.0930), (0.1320, 0.1000), (0.1200, 0.1040), (0.0560, 0.1060), (0.0520, 0.1080), (0.0500, 0.1130), (0.0440, 0.1130), (0.0440, 0.1080), (0, 0.1080)], 30)
    # A guard round the end of the shaft, so that nobody is caught by it: a ring on six posts.
    p.lathe("hand_cast", z, [(0.0430, 0.1590), (0.0430, 0.1640), (0.0440, 0.1650), (0.0510, 0.1650), (0.0520, 0.1640), (0.0520, 0.1590), (0.0510, 0.1580), (0.0440, 0.1580), (0.0430, 0.1590)], 24)
    for k in range(6):
        p.box("hand_cast", z @ at(0, 0, 0, k * 60 + 15) @ at(0.0475, 0.1355, 0), (0.0060, 0.0470, 0.0130), 0.0010)
    for k in range(16):
        w = z @ at(0, 0, 0, k * 22.5 + 11.25)
        if k == 6:  # one never came back from the bench
            p.lathe("shadow", w @ at(0.1545, 0.0416, 0), [(0.0040, 0), (0, 0.0001)], 8)
        else:
            hexed(p, w @ at(0.1545, 0.0415, 0), 0.0050, 0.0060)
        hexed(p, w @ at(0.1545, 0.0210, 0, 0, 180), 0.0050, 0.0055)
    # The stirrup: 6 mm plate bent up both sides from under it, a tie across the top that is the red handle, and two trunnion bolts.
    line = [Vector((s * x, y, 0.0310)) for s, x, y in ((1, 0.2050, 0.1965), (1, 0.2050, 0.1200), (1, 0.2050, 0.0), (1, 0.2050, -0.1500), (1, 0.1960, -0.1800), (1, 0.1700, -0.1980), (1, 0.1300, -0.2040))]
    line += [Vector((-c.x, c.y, c.z)) for c in reversed(line)]
    strip(p, "hand_cast", line, outs_of(line, (0, 0, 1), (0, 0.02, 0.031)), (0, 0, 1), 0.090, 0.006, 0.0014)
    for s in (-1, 1):
        w = at(s * 0.1430, 0, 0.0310, 0, 0, -90 * s)
        p.lathe("hand_cast", w, [(0.0360, -0.0060), (0.0360, 0.0080), (0.0290, 0.0200), (0.0290, 0.0610), (0, 0.0610)], 18)
        p.lathe("hand_steel", at(s * 0.2110, 0, 0.0310, 0, 0, -90 * s), [(0.0240, 0), (0.0240, 0.0030), (0, 0.0030)], 16)
        hexed(p, at(s * 0.2140, 0, 0.0310, 0, 0, -90 * s), 0.0150, 0.0150)
        hexed(p, at(s * 0.2105, 0.1825, 0.0310, 0, 0, -90 * s), 0.0080, 0.0070)
        for y, r in ((-0.120, 0.0055), (-0.120, 0.0055)):  # and a stop, so that it does not swing
            hexed(p, at(s * 0.2105, y, 0.0310 + 0.022, 0, 0, -90 * s), r, 0.0055)
        p.box("rubber", at(s * 0.1080, -0.2140, 0.0310), (0.060, 0.0120, 0.100), 0.003)
        p.box("hand_cast", at(s * 0.1800, -0.110, 0.0310), (0.046, 0.030, 0.012), 0.003, "hand_cast")
    p.lathe("hand_red", at(0, 0.1825, 0.0310, 0, 0, 90), [(0.0120, -0.2040), (0.0120, -0.1000), (0.0165, -0.0980), (0.0175, -0.0960), (0.0175, 0.0960), (0.0165, 0.0980), (0.0120, 0.1000), (0.0120, 0.2040)], 16)
    wrap(p, at(0, 0.1825, 0.0310, 0, 0, 90) @ at(0, 0, 0, 90), "bare_dark", 0.0175, 0.0, 0, 5.4, 8, 0.0004, False)
    # What it gives, it gives by a plug: the same collar and nose as a lead's, on a boss with four bolts.
    p.lathe("hand_cast", at(0, 0, 0, 0, -FACE), [(0.0820, 0.0960), (0.0820, 0.1060), (0.0800, 0.1080), (0.0560, 0.1080), (0.0520, 0.1120), (0.0500, 0.1310), (0.0360, 0.1330)], 22)
    for k in range(4):
        hexed(p, at(0, 0, 0, 0, -FACE) @ at(0, 0, 0, k * 90 + 45) @ at(0.0680, 0.1080, 0), 0.0065, 0.0060)
    plug_on(p, at(0, 0, -0.1100, 0, -FACE), head=True)
    put(p, at(0, 0.0800, 0.1060), "gyre_name", 8.0, lift=0.0005)
    for s in (-1, 1):  # what is in it when it runs, on both sides of the stirrup
        put(p, at(s * 0.2110, 0.095, 0.0310, 90 * s), "gyre_side", 6.4, lift=0.0004)
        put(p, at(s * 0.2110, -0.060, 0.0350, 90 * s), "scrapes", 11.0, 80, lift=0.0004)
    put(p, at(-0.030, -0.0840, 0.1060), "grease", 5.0, 30, lift=0.0004)
    put(p, at(0.055, -0.0700, 0.1060), "scrapes", 10.0, -38, lift=0.0004)
    p.done()

    # The end of the shaft: a cap with a slot for a key, and a bright line across it, so that a glance says whether it runs, and which way.
    p = Raw("GyreWheel")
    p.lathe("hand_bright", z, [(0.0330, 0.1090), (0.0330, 0.1240), (0.0300, 0.1270), (0.0230, 0.1280)], 22)
    p.lathe("seam", z, [(0.0230, 0.1278), (0.0225, 0.1300), (0.0180, 0.1300), (0.0175, 0.1278)], 22)
    p.lathe("hand_cast", z, [(0.0175, 0.1280), (0.0160, 0.1300), (0.0160, 0.1440), (0.0140, 0.1460), (0, 0.1460)], 16)
    for k in range(3):
        a = k * math.tau / 3
        p.lathe("shadow", at(0.0270 * math.cos(a), 0.0270 * math.sin(a), 0, 0, FACE), [(0.0032, 0.1272), (0, 0.1290)], 8)
    p.box("hand_bright", at(0, 0, 0.1500), (0.0290, 0.0070, 0.0180), 0.0012, "hand_bright")
    p.done()


# --- the crate -----------------------------------------------------------------------------------------

def crate():
    """A stores case: thin sheet with ribs pressed in it so that it does not drum, cast corners that take the knocks, a lid that laps over a seal and is
    held by six catches, two skids a fork goes under, and angle on the lid where the next one stands."""
    p = Raw("Crate")
    random.seed(38)
    hx, hz = 0.680, 0.460

    def round_(y, out, much):  # once round its wall at height y: flat, or with the ribs `much` pressed out
        side = []
        for half, across, ribs in ((hz, hx, (-0.26, 0.26)), (hx, hz, (-0.52, -0.40, -0.28, 0.28, 0.40, 0.52))):
            for turn in (0,):
                line = [(-half + 0.012, 0.0)]
                for c in ribs:
                    for d, o in ((-0.032, 0.0), (-0.022, 1.0), (0.022, 1.0), (0.032, 0.0)):
                        line.append((c + d, o * 0.006 * much))
                line.append((half - 0.012, 0.0))
                side.append([(a, across + o + out) for a, o in line])
        ends, longs = side
        ring = [(x, z) for x, z in [(o, a) for a, o in ends]]  # +x wall, z rising
        ring += [(-a, o) for a, o in longs]  # +z wall, x falling
        ring += [(-o, -a) for a, o in ends]
        ring += [(a, -o) for a, o in longs]
        return [Vector((x, y, z)) for x, z in ring]
    body = [(0.118, -0.004, 0), (0.122, 0.0, 0), (0.200, 0.0, 0), (0.212, 0.0, 1), (0.540, 0.0, 1), (0.552, 0.0, 0), (0.640, 0.0, 0), (0.664, 0.0, 0), (0.667, 0.012, 0), (0.671, 0.012, 0)]
    skin(p, "hand_crate", [round_(y, o, m) for y, o, m in body])
    # Its foot: a frame of angle welded round, and the skids.
    for s in (-1, 1):
        p.box("hand_cast", at(0, 0.132, s * 0.4640), (1.366, 0.032, 0.004), 0.0008)
        p.box("hand_cast", at(s * 0.6840, 0.132, 0), (0.004, 0.032, 0.930), 0.0008)
        for t in (-1, 1):
            p.box("hand_cast", at(s * 0.46 + t * 0.062, 0.004, 0), (0.060, 0.008, 0.90), 0.002)
            for c in (-0.36, -0.12, 0.12, 0.36):
                hexed(p, at(s * 0.46 + t * 0.066, 0.008, c), 0.0065, 0.0060)
        p.slab("hand_cast", at(s * 0.46, 0.061, 0, 90), [(-0.440, -0.055), (0.440, -0.055), (0.462, -0.020), (0.462, 0.056), (-0.462, 0.056), (-0.462, -0.020)], 0.096, 0.003)
    # The seal, and the lid: a tray turned over it, its top stiffened by one broad pressing.
    u = up()
    loft(p, "rubber", u, [(1.350, 0.910, 0.014, 0.6705), (1.350, 0.910, 0.014, 0.6775)], n=2)
    loft(p, "hand_crate", u, [(1.396, 0.956, 0.022, 0.6770), (1.400, 0.960, 0.024, 0.6785), (1.400, 0.960, 0.024, 0.6940), (1.396, 0.956, 0.022, 0.6955), (1.378, 0.938, 0.016, 0.6970), (1.376, 0.936, 0.016, 0.7000), (1.376, 0.936, 0.016, 0.8480),
                              (1.374, 0.934, 0.016, 0.8545), (1.366, 0.926, 0.014, 0.8590), (1.358, 0.918, 0.012, 0.8600)], n=3)
    loft(p, "hand_crate", u, [(1.080, 0.640, 0.040, 0.8595), (1.064, 0.624, 0.034, 0.8670), (1.054, 0.614, 0.030, 0.8680)], n=3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            # Cast corners, 8 thick: one low, one on the lid that stands up past it, for the skids of the next. Two bolts each way.
            for y0, y1, out in ((0.118, 0.250, 0.0), (0.700, 0.922, 0.0036)):
                a, b, t = sx * (0.6845 if y0 < 0.5 else 0.6920), sz * (0.4640 if y0 < 0.5 else 0.4715), 0.008
                k, r = 0.105, 0.012
                line = [(a, b - sz * k), (a, b - sz * r), (a - sx * r * 0.29, b - sz * r * 0.29), (a - sx * r, b), (a - sx * k, b), (a - sx * k, b - sz * t), (a - sx * t * 1.4, b - sz * t * 1.4), (a - sx * t, b - sz * k)]
                m = [(x * 1.0, z) for x, z in line]
                skin(p, "hand_cast", [[Vector((x, y0, z)) for x, z in m], [Vector((x, y1 - 0.004, z)) for x, z in m]])
                for y in (y0 + 0.028, y0 + 0.102):
                    hexed(p, at(a - sx * 0.074, y, b, 0, 90 * sz), 0.0065, 0.0060)
                    hexed(p, at(a, y, b - sz * 0.074, 0, 0, -90 * sx), 0.0065, 0.0060)
    places = [(at(x, 0, s * 0.4600, 0 if s > 0 else 180), s) for x in (-0.18, 0.18) for s in (-1, 1)] + [(at(s * 0.6800, 0, 0, 90 * s), s) for s in (-1, 1)]
    for q, s in places:  # what holds the lid down: a keep on the lid, a plate on the case, a lever that lies flat and a loop of wire
        p.box("hand_steel", q @ at(0, 0.6000, 0.0020), (0.062, 0.110, 0.004), 0.0008, "hand_steel")
        p.box("hand_steel", q @ at(0, 0.7280, 0.0110), (0.056, 0.050, 0.004), 0.0008, "hand_steel")
        skin(p, "hand_steel", [[q @ Vector((x, y, z)) for y, z in ((0.7180, 0.0120), (0.7300, 0.0120), (0.7320, 0.0270), (0.7260, 0.0312), (0.7220, 0.0262))] for x in (-0.020, 0.020)])
        for e in (-1, 1):
            p.box("hand_steel", q @ at(e * 0.0245, 0.6250, 0.0110), (0.003, 0.030, 0.016), 0.0006, "hand_steel")
            hexed(p, q @ at(e * 0.0200, 0.5580, 0.0040, 0, FACE), 0.0050, 0.0045)
            p.pipe("hand_bright", [q @ Vector((e * 0.0180, 0.6300, 0.0170)), q @ Vector((e * 0.0180, 0.7150, 0.0230)), q @ Vector((e * 0.0180, 0.7290, 0.0210)), q @ Vector((0, 0.7290, 0.0210))], 0.0026, 0.006, 6)
        lever = [q @ Vector((0, y, z)) for y, z in ((0.6400, 0.0150), (0.6250, 0.0190), (0.5900, 0.0170), (0.5600, 0.0160), (0.5400, 0.0230))]
        strip(p, "hand_steel", lever, [q.to_3x3() @ Vector((0, 0, 1))] * 5, q.to_3x3() @ Vector((1, 0, 0)), 0.034, 0.003, 0.0008)
    for s in (-1, 1):  # a dished plate at each end with a bar across it, to drag it by
        q = at(s * 0.6800, 0.375, 0, 90 * s)
        loft(p, "hand_cast", q, [(0.300, 0.170, 0.020, 0), (0.300, 0.170, 0.020, 0.0040), (0.297, 0.167, 0.019, 0.0050)], n=3)
        loft(p, "shadow", q @ at(0, 0, 0.0051), [(0.235, 0.105, 0.030, 0), (0.233, 0.103, 0.029, 0.0004)], n=3)
        for x in (-0.128, 0.128):
            for y in (-0.062, 0.062):
                hexed(p, q @ at(x, y, 0.0050, 0, FACE), 0.0065, 0.0060)
        p.pipe("hand_steel", [q @ Vector(c) for c in ((-0.095, 0.010, 0.004), (-0.095, 0.010, 0.0390), (0.095, 0.010, 0.0390), (0.095, 0.010, 0.004))], 0.0080, 0.020, 10)
    # What it is and what it weighs, both long sides; and what a hundred years of skids, boots and bars did.
    for s, yaw in ((1, 0), (-1, 180)):
        f = at(0, 0, s * hz, yaw)
        put(p, f @ at(-0.150, 0.440, 0), "crate_name", 4.0, lift=0.0006)
        put(p, f @ at(-0.082, 0.330, 0), "crate_load", 4.0, lift=0.0006)
        put(p, f @ at(0.10, 0.215, 0), "scuffs", 2.4, 5, lift=0.0005)
        put(p, f @ at(0.115, 0.420, 0), "scrapes", 3.0, -4 * s, lift=0.0005)
        put(p, f @ at(-0.185, 0.520, 0.001), "wept", 4.0, lift=0.0005)
        put(p, at(0.05 * s, 0.790, s * 0.468, yaw), "bare_long", 5.0, lift=0.0005)
    for s in (-1, 1):
        put(p, at(s * 0.6800, 0.515, 0.20, 90 * s), "crate_name", 5.0, lift=0.0006)
    put(p, at(0.680, 0.250, 0.02, 90), "scuffs", 3.0, -10, lift=0.0005)
    put(p, at(-0.680, 0.235, -0.06, -90), "scuffs2", 2.6, 8, lift=0.0005)
    put(p, up(0.12, 0.868, 0.05, 15), "scrapes", 1.8, lift=0.0005)
    put(p, up(-0.30, 0.868, -0.12, 70), "scuffs2", 1.8, lift=0.0005)
    p.done()


# --- the offcut bin ------------------------------------------------------------------------------------

def bin_():
    """A tub of 5 mm plate welded to a rim of square tube, on two boxed runners. Metal was thrown at it for years: its rim is scraped bare and is knocked
    in where the barrow hit it, so the lid no longer meets it there."""
    p = Raw("Bin")
    random.seed(91)

    def round_(w, d, r, y, knock=0.0):
        line = rounded(w, d, r, 9)
        out = []
        for k, (x, z) in enumerate(line):  # cut the two long walls finer: it is there that they give
            out.append((x, z))
            x2, z2 = line[(k + 1) % len(line)]
            if abs(x2 - x) > 0.4:
                out += [(x + (x2 - x) * t / 10, z) for t in range(1, 10)]
        ring = []
        for x, z in out:
            hit = math.exp(-((x - 0.13) / 0.17) ** 2) * knock if z > 0.3 else 0.0
            ring.append(Vector((x, y - hit * 0.55, z - hit)))
        return ring
    k = 0.052
    walls = [(1.000, 0.960, 0.140, 0.104, 0), (1.020, 0.980, 0.150, 0.112, 0), (1.105, 1.065, 0.160, 0.500, 0.010), (1.185, 1.145, 0.170, 0.868, k * 0.85),
             (1.284, 1.244, 0.215, 0.8690, k), (1.294, 1.254, 0.220, 0.8715, k), (1.300, 1.260, 0.223, 0.8765, k), (1.300, 1.260, 0.223, 0.9190, k), (1.294, 1.254, 0.220, 0.9240, k), (1.284, 1.244, 0.215, 0.9260, k),
             (1.200, 1.160, 0.176, 0.9260, k), (1.190, 1.150, 0.172, 0.9240, k), (1.184, 1.144, 0.170, 0.9190, k), (1.176, 1.136, 0.168, 0.8600, k), (1.130, 1.090, 0.165, 0.6600, 0.02)]
    skin(p, "hand_tub", [round_(*w) for w in walls[:10]], ends=False)
    skin(p, "hand_tub", [round_(*w) for w in walls[9:13]], ends=False)
    skin(p, "shadow", [round_(*w) for w in walls[12:]], ends=False)
    loft(p, "shadow", up(), [(1.130, 1.090, 0.165, 0.698), (1.130, 1.090, 0.165, 0.700)], n=5)
    loft(p, "hand_tub", up(), [(0.990, 0.950, 0.140, 0.105), (0.990, 0.950, 0.140, 0.108)], n=5)
    for s in (-1, 1):
        # Runners, boxed in and their toes cut back, to ride up over whatever lies on a floor; a flat let in under each, and worn bright.
        p.slab("hand_cast", at(s * 0.33, 0.0550, 0, 90), [(-0.440, -0.046), (0.440, -0.046), (0.492, 0.012), (0.492, 0.050), (-0.492, 0.050), (-0.492, 0.012)], 0.150, 0.004)
        p.box("hand_steel", at(s * 0.33, 0.0050, 0), (0.110, 0.010, 0.850), 0.002)
        for z in (-1, 1):
            p.lathe("hand_cast", at(s * 0.33, 0.0860, z * 0.4915, 0, z * FACE), [(0.034, 0), (0.034, 0.005), (0.021, 0.006), (0.021, -0.001)], 20)
            p.lathe("shadow", at(s * 0.33, 0.0860, z * 0.4920, 0, z * FACE), [(0.021, 0.0005), (0, 0.0005)], 20)
        for x in (-0.365, 0.365):  # two ribs of folded plate welded up each long wall
            f = at(x, 0.490, s * 0.5310, 0 if s > 0 else 180, 6.2)
            loft(p, "hand_tub", f, [(0.066, 0.700, 0.004, -0.010), (0.066, 0.700, 0.004, 0.0060), (0.046, 0.676, 0.004, 0.0220), (0.042, 0.672, 0.003, 0.0230)], n=1)
        for z in (-0.27, 0.27):  # an ear of 12 mm plate on a pad, a hole through it for the bar
            e = at(s * 0.638, 0.620, z)
            line = [(-0.082, 0.105), (0.020, 0.052), (0.050, 0.040), (0.068, 0.018), (0.072, 0.0), (0.068, -0.018), (0.050, -0.040), (0.020, -0.052), (-0.100, -0.105)]
            line = [(s * x, y) for x, y in line]
            pierced(p, "hand_cast", e, line if s < 0 else list(reversed(line)), [], 0.012, 0.0015, "hand_cast")
            p.lathe("hand_steel", at(s * 0.660, 0.620, z + math.copysign(0.0060, z), 0, math.copysign(FACE, z)), [(0.0300, 0), (0.0300, 0.0050), (0.0175, 0.0070), (0.0175, 0.0140), (0, 0.0150)], 12)
        p.tube("hand_steel", (s * 0.660, 0.620, -0.27), (s * 0.660, 0.620, 0.27), 0.0170, 12)
    # The lid: one sheet, folded down all round and creased corner to corner, thrown on.
    u = at(0.004, 0, -0.012, 1.8) @ up()
    loft(p, "hand_lid", u, [(1.232, 1.176, 0.190, 0.9290), (1.236, 1.180, 0.192, 0.9290), (1.236, 1.180, 0.192, 0.9530), (1.233, 1.177, 0.190, 0.9560), (1.226, 1.170, 0.187, 0.9575), (0.840, 0.790, 0.120, 0.9790), (0.820, 0.770, 0.110, 0.9795), (0.100, 0.080, 0.010, 0.9900)], n=8)
    for x in (-0.150, 0.150):
        p.box("hand_steel", u @ at(x, 0, 0.9890), (0.050, 0.070, 0.006), 0.001, "hand_steel")
    p.pipe("hand_steel", [u @ Vector(c) for c in ((-0.150, 0, 0.990), (-0.150, 0, 1.0621), (0.150, 0, 1.0621), (0.150, 0, 0.990))], 0.0100, 0.030, 10)
    # What it says, and what it has been through.
    for s, yaw in ((1, 0), (-1, 180)):
        f = at(0, 0.655, s * 0.5505, yaw, 6.2)
        put(p, f, "bin_name", 3.0, lift=0.0006)
        for x, y, name, dots, turn in ((-0.18, -0.37, "scuffs", 2.2, 4), (0.17, -0.27, "scuffs2", 2.6, -8)):
            put(p, f @ at(x, y, 0), name, dots, turn, lift=0.0006)
        for x, dots in ((-0.27, 2.6), (0.235, 3.0)):
            put(p, f @ at(x, 0.125, 0), "wept", dots, lift=0.0007)
        for x, dots in ((-0.40, 7.0), (0.36, 4.2)):
            put(p, at(x, 0.9010, s * 0.6300, yaw), "bare_long", dots, 0, lift=0.0004, laid=True)
    for s in (-1, 1):
        put(p, at(s * 0.6500, 0.9000, 0.14 * s, 90 * s), "bare_long", 4.8, 0, lift=0.0004, laid=True)
        put(p, at(s * 0.5270, 0.360, 0.06, 90 * s, 6.2), "scuffs2", 2.2, 10 * s, lift=0.0007)
        put(p, at(s * 0.5800, 0.800, -0.05, 90 * s, 6.2), "wept", 2.4, lift=0.0007)
    for x, z, turn, dots in ((0.30, 0.603, 0, 4.4), (-0.12, -0.603, 0, 5.6)):  # and along its top, where what is thrown in lands
        put(p, up(x, 0.9260, z, turn), "bare_long", dots, lift=0.0004)
    put(p, up(0.22, 0.9800, 0.20, 30), "scrapes", 2.0, lift=0.0006)
    put(p, up(-0.24, 0.9800, -0.14, -50), "scuffs2", 1.6, lift=0.0006)
    p.done()


# --- the lockers ---------------------------------------------------------------------------------------

def lockers():
    """Four tall lockers of 1 mm sheet, spot-welded into one, on a plinth. A door is a tray folded at its edges, on three knuckles; one was leaned on
    from inside, or fallen on, and stands off its frame at the foot."""
    p = Raw("Lockers")
    random.seed(12)
    face = 0.2000
    loft(p, "hand_locker", up(0, 0, -0.0100), [(2.392, 0.412, 0.006, 0.1100), (2.400, 0.420, 0.008, 0.1130), (2.400, 0.420, 0.008, 1.9760), (2.396, 0.416, 0.007, 1.9790), (2.390, 0.410, 0.006, 1.9800)], n=2)
    p.box("hand_cast", at(0, 0.0550, -0.0200), (2.300, 0.110, 0.360), 0.002)
    y0, y1, wide = 0.150, 1.940, 0.553
    for k in range(4):
        x = -0.870 + k * 0.580
        q = at(x, (y0 + y1) / 2, face)
        high = y1 - y0
        p.box("shadow", q @ at(0, 0, 0.0004), (wide, high, 0.0010), 0)
        # A frame of folded sheet stands round each door, as proud as the door is.
        for s in (-1, 1):
            p.box("hand_locker", q @ at(s * (wide / 2 + 0.0068), 0, 0.0070), (0.0136, high + 0.028, 0.0140), 0.0012)
            p.box("hand_locker", q @ at(0, s * (high / 2 + 0.0068), 0.0070), (wide, 0.0136, 0.0140), 0.0012)
        w, h = wide - 0.008, high - 0.008
        rows, nx, ny = [], 5, 9
        bent = k == 2
        mat = "hand_locker" if k != 2 else "hand_locker_b"

        def off(u, v):  # how far the bent one stands out: u from its hinges, v up it, 0 to 1
            return (0.044 * max(0.0, 1 - v / 0.42) ** 1.6 * u ** 1.4 + 0.006 * math.exp(-((v - 0.30) / 0.16) ** 2) * math.sin(u * math.pi)) if bent else 0.0
        for j in range(ny + 1):  # its face, and its edge turned in
            v = j / ny
            row = []
            for i in range(nx + 1):
                t = i / nx
                row.append(q @ Vector(((t - 0.5) * (w - 0.004), (v - 0.5) * (h - 0.004), 0.0095 + off(t, v))))
            rows.append(row)
        vs = [[p.bm.verts.new(c) for c in row] for row in rows]
        faces = [p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(vs, vs[1:]) for i in range(nx)]
        rim = [vs[0][i] for i in range(nx)] + [vs[j][nx] for j in range(ny)] + [vs[ny][i] for i in range(nx, 0, -1)] + [vs[j][0] for j in range(ny, 0, -1)]
        c = q @ Vector((0, 0, 0))
        soft, deep = [], []
        for e in rim:
            d = e.co - c
            sx, sy = (1 if d.x > w / 2 - 0.003 else -1 if d.x < -w / 2 + 0.003 else 0), (1 if d.y > h / 2 - 0.003 else -1 if d.y < -h / 2 + 0.003 else 0)
            soft.append(p.bm.verts.new(e.co + Vector((sx * 0.002, sy * 0.002, -0.002))))
            deep.append(p.bm.verts.new(e.co + Vector((sx * 0.002, sy * 0.002, -0.0085 if not bent else -0.0085))))
        for a, b in ((rim, soft), (soft, deep)):
            for i in range(len(rim)):
                j = (i + 1) % len(rim)
                faces.append(p.bm.faces.new((a[j], a[i], b[i], b[j])))
        p._finish(faces, mat, 0, "edge")
        # Three slots to breathe by, each with its lip pressed out.
        for y in (0.800, 0.772, 0.744):
            p.box("shadow", q @ at(0, y, 0.0096), (0.170, 0.0070, 0.0006), 0)
            skin(p, mat, [[q @ Vector((s * (0.090 - i), y + a, 0.0093 + b)) for a, b in ((0.0085, 0), (0.0075, 0.0060), (0.0010, 0.0072), (0.0012, 0.0060), (0.0060, 0.0048), (0.0065, 0))] for s, i in ((-1, 0), (-1, 0.004), (1, 0.004), (1, 0))])
        for y in (-0.690, 0.0, 0.690):  # its hinges
            p.lathe("hand_steel", q @ at(-wide / 2 - 0.0005, y, 0.0155), [(0, -0.0320), (0.0050, -0.0315), (0.0050, 0.0315), (0, 0.0320)], 8)
        # The card of whoever had it, in a holder of bent tin. The last one's was taken.
        pierced(p, "hand_steel", q @ at(0, 0.648, 0.0107), rounded(0.084, 0.036, 0.002, 1), [rounded(0.068, 0.0205, 0.001, 1)], 0.0024, 0.0004, "hand_steel")
        if k < 3:
            p.box("hand_card", q @ at(0, 0.648, 0.0101), (0.074, 0.026, 0.0008), 0)
            put(p, q @ at(0, 0.648, 0.0105), "card_" + ("Marsh", "Anders", "Pell")[k], 8.4, lift=0.0002, laid=True)
        # The pull: flat bar bent to a stirrup, red, on two bolts; under it the lock.
        g = q @ at(0.205, 0.010, 0.0095 + off(0.87, 0.5))
        line = [g @ Vector((0, y, z)) for y, z in ((-0.098, 0.0030), (-0.076, 0.0030), (-0.0700, 0.0065), (-0.0640, 0.0465), (-0.0580, 0.0525), (0.0580, 0.0525), (0.0640, 0.0465), (0.0700, 0.0065), (0.076, 0.0030), (0.098, 0.0030))]
        strip(p, "hand_red", line, outs_of(line, (1, 0, 0), g @ Vector((0, 0, -0.05))), (1, 0, 0), 0.026, 0.0030, 0.0008)
        strip(p, "hand_red", list(reversed([c - Vector((0, 0, 0.0001)) for c in line])), [-o for o in reversed(outs_of(line, (1, 0, 0), g @ Vector((0, 0, -0.05))))], (1, 0, 0), 0.026, 0.0004, 0.0002)
        for y in (-0.087, 0.087):
            hexed(p, g @ at(0, y, 0.0055, 0, FACE), 0.0050, 0.0042)
        p.lathe("hand_steel", g @ at(0, -0.150, 0, 0, FACE), [(0.0150, 0), (0.0150, 0.0020), (0.0110, 0.0030), (0.0110, 0.0100), (0.0100, 0.0110), (0, 0.0110)], 12)
        p.box("shadow", g @ at(0, -0.150, 0.0110), (0.0022, 0.0090, 0.0006), 0)
        # Hands wore it by the pull, boots at the foot.
        if k in (1, 2):  # behind the pull, and down the edge it is pushed shut by
            put(p, q @ at(0.214, (0.02, -0.03)[k - 1], 0.0095), "grease", (1.7, 2.1)[k - 1], (0, 90)[k - 1], lift=0.0005)
        put(p, q @ at((-0.08, 0.06, -0.12, 0.03)[k], (-0.76, -0.79, -0.60, -0.74)[k], 0.0095 + off(0.3, 0.17)), ("scuffs", "scuffs2", "scuffs2", "scuffs")[k], (2.6, 2.2, 3.0, 2.1)[k], (4, -10, 16, 175)[k], lift=0.0008)
        if k == 2:
            put(p, q @ at((0.05, 0, -0.10, 0.09)[k], (0.30, 0, 0.36, -0.36)[k], 0.0095), "scrapes", (4.2, 0, 3.6, 3.0)[k], (18, 0, -30, 64)[k], lift=0.0006)
    for s in (-1, 1):
        put(p, at(s * 1.200, 0.60, 0.0, 90 * s), "scuffs", 2.2, 20, lift=0.0004, laid=True)
        put(p, at(s * 1.200, 1.35, 0.03, 90 * s), "scrapes", 2.6, -70, lift=0.0004, laid=True)
    p.done()


# --- scrap ---------------------------------------------------------------------------------------------

def drum():
    """A steel drum: two hoops rolled out of its wall to roll it on, both heads folded over at the rim. It was let run dry on its side, and what was in it set."""
    p = Raw("JunkDrum")
    random.seed(71)
    prof = [(0.2830, -0.4330), (0.2860, -0.4390), (0.2920, -0.4400), (0.2985, -0.4370), (0.2990, -0.4240), (0.2950, -0.4180), (0.2945, -0.4100)]
    prof += [(0.2945, y) for y in (-0.350, -0.290, -0.220)]
    for y in (-0.150, 0.130):
        prof += [(0.2945, y - 0.022), (0.2975, y - 0.014), (0.3050, y - 0.0065), (0.3070, y), (0.3050, y + 0.0065), (0.2975, y + 0.014), (0.2945, y + 0.022)]
        if y < 0:
            prof += [(0.2945, -0.060), (0.2945, 0.000), (0.2945, 0.060)]
    prof += [(0.2945, y) for y in (0.200, 0.260, 0.320, 0.380, 0.404)]
    prof += [(0.2950, 0.4120), (0.2990, 0.4180), (0.2985, 0.4290), (0.2920, 0.4315), (0.2860, 0.4305), (0.2830, 0.4250), (0.2810, 0.4060)]
    dents = [(75, 0.300, 0.085, 0.030), (205, -0.010, 0.095, 0.034), (320, -0.320, 0.075, 0.022), (150, 0.330, 0.060, 0.014), (260, 0.040, 0.050, 0.009), (110, -0.260, 0.050, 0.010), (75, 0.425, 0.060, 0.012)]
    rows = []
    for r, y in prof:
        row = []
        for t in range(48):
            a = t * math.tau / 48
            push = sum(deep * math.exp(-((math.remainder(a - math.radians(d), math.tau) * 0.295 / wide) ** 2 + ((y - h) / wide) ** 2)) for d, h, wide, deep in dents)
            row.append(Vector(((r - push) * math.sin(a), y, (r - push) * math.cos(a))))
        rows.append(row)
    skin(p, "hand_drum", rows, ends=False)
    p.lathe("hand_drum", at(), [(0.2845, 0.4070), (0.2600, 0.4050), (0.2560, 0.4085), (0.2480, 0.4085), (0.2440, 0.4050), (0, 0.4050)], 30)
    p.lathe("hand_drum", at(), [(0, -0.4300), (0.2840, -0.4330)], 24)
    b = at(0.030, 0.4050, 0.182)  # the big bung, 60 across, two lugs a key turns; and the small one across from it
    p.lathe("hand_steel", b, [(0.0420, 0), (0.0420, 0.0030), (0.0380, 0.0060), (0.0340, 0.0070), (0.0340, 0.0120), (0.0300, 0.0140), (0.0300, 0.0210), (0.0280, 0.0225), (0.0230, 0.0225), (0.0220, 0.0100), (0, 0.0100)], 18)
    for s in (-1, 1):
        p.box("hand_steel", b @ at(s * 0.0165, 0.0150, 0, 0), (0.0090, 0.0100, 0.0070), 0.0008, "hand_steel")
    p.lathe("hand_steel", at(-0.030, 0.4050, -0.182), [(0.0230, 0), (0.0230, 0.0030), (0.0180, 0.0050), (0.0180, 0.0130), (0.0165, 0.0145), (0.0100, 0.0145), (0.0100, 0.0060), (0, 0.0060)], 14)
    pool = [Vector((0.022 + (0.052 + 0.010 * math.sin(k * 3 * math.tau / 22 + 1) + 0.006 * math.sin(k * 5 * math.tau / 22)) * math.cos(k * math.tau / 22), 0, 0.222 + (0.044 + 0.006 * math.sin(k * 2 * math.tau / 22)) * math.sin(k * math.tau / 22))) for k in range(22)]
    mid = sum(pool, Vector()) / 22
    skin(p, "hand_resin", [[mid + (c - mid) * f + Vector((0, h, 0)) for c in pool] for f, h in ((1.0, 0.4045), (0.99, 0.4085), (0.92, 0.4108), (0.6, 0.4120))])
    # What ran out of it: out of the bung, over the rim and down the wall in tongues, and a pool of it left on the head.
    for turn, low, wide, fat in ((3.0, 0.352, 0.029, 0.0062), (0, -0.215, 0.019, 0.0050), (6.5, 0.215, 0.013, 0.0036), (-6.5, 0.012, 0.011, 0.0036), (11.5, 0.300, 0.017, 0.0040)):
        q = at(0, 0, 0, turn)
        path = [(0.2100, 0.4055, 0.6, 0.3), (0.2500, 0.4090, 0.9, 0.5), (0.2780, 0.4170, 1.0, 0.5), (0.2860, 0.4305, 1.0, 0.45), (0.2930, 0.4330, 1.0, 0.36), (0.2995, 0.4280, 1.0, 0.5), (0.3000, 0.4160, 1.0, 0.6), (0.2950, 0.4000, 0.9, 0.7), (0.2945, 0.3600, 0.95, 0.7), (0.2945, 0.3300, 0.80, 0.6), (0.2945, 0.2900, 0.70, 0.6), (0.2945, 0.2500, 0.85, 0.7), (0.2945, 0.2100, 0.62, 0.55), (0.2945, 0.1800, 0.60, 0.55)]
        path = [c for c in path if c[1] > low + 0.05]
        path += [(0.2990, 0.146, 0.60, 0.6), (0.3070, 0.131, 1.00, 2.70 if turn == 0 else 1.0), (0.2990, 0.114, 0.6, 0.7)] if low < 0.1 else []
        path += [(0.2945, y, w, 0.6) for y, w in ((0.080, 0.66), (0.040, 0.80), (0.000, 0.62), (-0.050, 0.56), (-0.100, 0.60)) if y > low + 0.06]
        path += [(0.2990, -0.134, 0.55, 0.6), (0.3070, -0.150, 0.56, 0.7), (0.2990, -0.166, 0.55, 0.7)] if low < -0.17 else []
        path += [(0.2945, low + 0.030, 0.55, 0.6), (0.2945, low + 0.012, 0.66, 0.95), (0.2945, low, 0.60, 1.0), (0.2945, low - 0.007, 0.40, 0.6), (0.2945, low - 0.011, 0.12, 0.1)]
        rows = []
        for k, (r, y, w, h) in enumerate(path):
            r0, y0 = path[max(k - 1, 0)][:2]
            r1, y1 = path[min(k + 1, len(path) - 1)][:2]
            n = Vector((0, r1 - r0, -(y1 - y0))).normalized()
            row = []
            for m in range(7):
                a = math.pi * m / 6
                row.append(q @ (Vector((wide * w * math.cos(a) + 0.0035 * math.sin(y * 31 + turn) * (r > 0.29), y, r - 0.0015)) + n * fat * h * math.sin(a)))
            rows.append(row)
        skin(p, "hand_resin", rows)
    wrap(p, at(), "drum_name", 0.2945, 0.0, -46, 4.0, 14, 0.0005)
    wrap(p, at(), "drum_name", 0.2945, 0.0, 176, 4.0, 14, 0.0005)
    for turn, y, name, dots in ((-90, -0.30, "scuffs", 2.6), (60, -0.32, "scrapes", 3.0), (-48, 0.29, "scuffs2", 2.6), (110, 0.05, "scuffs2", 2.0)):
        wrap(p, at(), name, 0.2945, y, turn, dots, 8, 0.0006)
    for turn in (0, 72, 140, 215, 300):
        for y in (-0.150, 0.130):
            wrap(p, at(), "bare_long", 0.3070, y, turn + y * 90, 9.0, 9, 0.0003)
    p.done()


def case():
    """A moulded stores case: lid and body alike, a black seal between them, two latches and two hinges. It takes a grown person's kick."""
    p = Raw("JunkCase")
    random.seed(29)
    u = up(-0.004, 0, 0.0)
    w, d, r = 0.592, 0.410, 0.075
    foot = [(w - 0.090, d - 0.090, 0.040, -0.2130), (w - 0.052, d - 0.052, 0.052, -0.2080), (w - 0.026, d - 0.026, 0.064, -0.1950), (w - 0.012, d - 0.012, 0.071, -0.1750), (w - 0.008, d - 0.008, 0.073, -0.150)]
    loft(p, "hand_white", u, foot + [(w - 0.002, d - 0.002, r, 0.0560), (w + 0.014, d + 0.014, r + 0.008, 0.0610), (w + 0.018, d + 0.018, r + 0.010, 0.0650), (w + 0.018, d + 0.018, r + 0.010, 0.0800), (w + 0.015, d + 0.015, r + 0.008, 0.0830)], n=5)
    loft(p, "shadow", u, [(w + 0.004, d + 0.004, r, 0.0820), (w + 0.004, d + 0.004, r, 0.0860)], n=5)
    loft(p, "hand_white", u, [(w + 0.015, d + 0.015, r + 0.008, 0.0850), (w + 0.018, d + 0.018, r + 0.010, 0.0880), (w + 0.018, d + 0.018, r + 0.010, 0.1010), (w + 0.014, d + 0.014, r + 0.008, 0.1050), (w - 0.002, d - 0.002, r, 0.1090), (w - 0.006, d - 0.006, r, 0.1350), (w - 0.012, d - 0.012, 0.071, 0.1480), (w - 0.026, d - 0.026, 0.064, 0.1630), (w - 0.052, d - 0.052, 0.052, 0.1735), (w - 0.090, d - 0.090, 0.040, 0.1780)], n=5)
    for x in (-0.215, 0.215):  # two ribs moulded over the lid and down it, that the next one's foot sits between
        rows = []
        for y, z in ((0.1120, 0.2020), (0.1360, 0.2000), (0.1510, 0.1940), (0.1665, 0.1820), (0.1765, 0.1620), (0.1810, 0.1400)):
            rows.append((y, z))
        rows += [(y, -z) for y, z in reversed(rows)]
        line = [Vector((x - 0.004, y, z)) for y, z in rows]
        strip(p, "hand_white", line, outs_of(line, (1, 0, 0), (x, 0, 0)), (1, 0, 0), 0.046, 0.0060, 0.0040)
    # The handle on the lid, let down into a dish; and one of rope at the end, pulled through and knotted.
    for s in (-1, 1):
        p.box("hand_cast", at(-0.004 + s * 0.100, 0.1830, 0), (0.030, 0.012, 0.050), 0.003, "hand_cast")
        hexed(p, at(-0.004 + s * 0.100, 0.1890, 0.0150), 0.0050, 0.0045)
        hexed(p, at(-0.004 + s * 0.100, 0.1890, -0.0150), 0.0050, 0.0045)
    p.pipe("hand_red", [(-0.104, 0.1860, 0), (-0.100, 0.2347, 0), (0.092, 0.2347, 0), (0.096, 0.1860, 0)], 0.0098, 0.018, 10)
    p.pipe("hand_lead", [(-0.296, 0.012, 0.080), (-0.3165, 0.006, 0.076), (-0.3165, -0.050, 0.030), (-0.3165, -0.050, -0.030), (-0.3165, 0.006, -0.076), (-0.296, 0.012, -0.080)], 0.0074, 0.020, 7)
    for z in (-0.080, 0.080):
        p.lathe("hand_steel", at(-0.2985, 0.012, z, 0, 0, 90), [(0.0150, -0.002), (0.0150, 0.0010), (0.0110, 0.0026), (0.0075, 0.0026)], 12)
    # Latches: a keep on the lid, a base on the body, a lever and its wire between. One hangs undone.
    for k, x in enumerate((-0.170, 0.162)):
        f = at(x, 0.0, 0.2130)
        p.box("hand_steel", f @ at(0, 0.0250, -0.0030), (0.060, 0.056, 0.016), 0.0015, "hand_steel")
        p.box("hand_steel", f @ at(0, 0.1230, -0.0030), (0.054, 0.026, 0.016), 0.0015, "hand_steel")
        skin(p, "hand_bright", [[f @ Vector((a, y, z)) for y, z in ((0.1200, 0.0040), (0.1300, 0.0040), (0.1310, 0.0180), (0.1240, 0.0210), (0.1210, 0.0170))] for a in (-0.019, 0.019)])
        for s in (-1, 1):
            p.box("hand_steel", f @ at(s * 0.0250, 0.0330, 0.0130), (0.003, 0.030, 0.018), 0.0006, "hand_steel")
            hexed(p, f @ at(s * 0.0180, 0.0060, 0.0050, 0, FACE), 0.0045, 0.0040)
            p.pipe("hand_bright", [f @ Vector(c) for c in (((s * 0.0190, 0.0420, 0.0180), (s * 0.0190, 0.1180, 0.0240), (s * 0.0180, 0.1320, 0.0225), (0, 0.1330, 0.0225)) if k == 0 else ((s * 0.0190, 0.0300, 0.0260), (s * 0.0190, -0.0280, 0.0370), (s * 0.0180, -0.0400, 0.0380), (0, -0.0410, 0.0380)))], 0.0024, 0.006, 6)
        lever = [f @ Vector((0, y, z)) for y, z in (((0.0500, 0.0180), (0.0350, 0.0225), (0.0000, 0.0200), (-0.0350, 0.0190), (-0.0520, 0.0270)) if k == 0 else ((0.0520, 0.0170), (0.0380, 0.0230), (0.0100, 0.0290), (-0.0200, 0.0330), (-0.0380, 0.0388)))]
        strip(p, "hand_bright", lever, [Vector((0, 0, 1))] * 5, (1, 0, 0), 0.034, 0.003, 0.0008)
    for x in (-0.170, 0.162):
        p.lathe("hand_steel", at(x, 0.0840, -0.2090, 0, 0, 90), [(0, -0.040), (0.0050, -0.040), (0.0050, 0.040), (0, 0.040)], 8)
        p.box("hand_steel", at(x, 0.0840, -0.2065), (0.072, 0.052, 0.012), 0.001, "hand_steel")
    # A plate let into its other end where a strap was riveted on, and is not.
    e = at(0.2895, -0.030, 0, 90)
    loft(p, "hand_cast", e, [(0.150, 0.090, 0.012, -0.004), (0.150, 0.090, 0.012, 0.0110), (0.146, 0.086, 0.011, 0.0140)], n=3)
    for a in (-0.058, 0.058):
        for b in (-0.030, 0.030):
            hexed(p, e @ at(a, b, 0.0140, 0, FACE), 0.0050, 0.0015 + (0.0 if (a, b) == (0.058, 0.030) else 0.0))
    put(p, at(-0.018, -0.098, 0.2040), "case_name", 4.0, lift=0.0006)
    put(p, at(-0.004, -0.075, -0.2040, 180), "case_name", 4.0, lift=0.0006)
    put(p, up(0.06, 0.1780, 0.08, 20), "scuffs", 3.6, lift=0.0006)
    put(p, at(-0.205, -0.140, 0.2030), "scuffs2", 4.4, 6, lift=0.0006)
    put(p, at(0.10, 0.020, -0.2045, 180), "scrapes", 4.4, 22, lift=0.0006)
    p.done()


def fan():
    """An axial fan out of a duct: a square plate with a bell mouth pressed in it, a short ring behind, a motor on three arms, six blades of 2 mm sheet
    set steep at the root and flat at the tip. Something went through it once."""
    p = Raw("JunkFan")
    random.seed(55)
    z = at(0, 0, 0, 0, FACE)
    # The plate, folded back all round, and the mouth in it.
    pierced(p, "hand_motor", at(0, 0, 0.0520), rounded(0.794, 0.794, 0.020, 2), [[(0.372 * math.cos(-k * math.tau / 40), 0.372 * math.sin(-k * math.tau / 40)) for k in range(40)]], 0.0030, 0.0005, "hand_motor")
    for k in range(4):
        q = at(0, 0, 0, 0, 0, 90 * k)
        p.box("hand_motor", q @ at(0, 0.3985, 0.0300), (0.7985, 0.0030, 0.0460), 0.0008)
        for x in (-0.300, 0.0, 0.300):
            p.lathe("shadow", q @ at(x + 0.075, 0.3770, 0.0536, 0, FACE), [(0.0055, 0), (0, 0.0001)], 8)
        w = q @ at(0.3500, 0.3500, 0.0535, 0, FACE)  # it was held by four bolts, sheared or left in
        p.lathe("hand_steel", w, [(0.0150, 0), (0.0150, 0.0025), (0.0065, 0.0025)], 14)
        if k != 1:
            hexed(p, w @ at(0, 0.0025, 0), 0.0085, 0.0085)
        else:
            p.lathe("shadow", w, [(0.0070, 0.0026), (0, 0.0026)], 9)
    n = 40
    p.lathe("hand_motor", z, [(0.3800, 0.0535), (0.3700, 0.0550), (0.3580, 0.0510), (0.3500, 0.0420), (0.3465, 0.0280), (0.3460, -0.0800), (0.3480, -0.0830), (0.3700, -0.0835), (0.3700, -0.0865), (0.3490, -0.0870), (0.3490, 0.0200), (0.3530, 0.0400), (0.3650, 0.0490), (0.3740, 0.0500)], n)
    p.lathe("hand_bright", z, [(0.3458, 0.0220), (0.3456, 0.0200), (0.3456, -0.0140), (0.3458, -0.0160)], n)  # where the tips have run on it
    # Hub, pressed out of two sheets, and the motor behind.
    p.lathe("hand_alu", z, [(0.1060, -0.0300), (0.1080, -0.0280), (0.1080, 0.0420), (0.1050, 0.0480), (0.0960, 0.0520), (0.0560, 0.0530), (0.0520, 0.0560), (0.0500, 0.0800), (0.0460, 0.0850), (0.0300, 0.0860), (0.0300, 0.0820), (0, 0.0820)], 24)
    p.lathe("hand_steel", z, [(0.0125, 0.0820), (0.0125, 0.1120), (0.0110, 0.1150), (0, 0.1160)], 12)
    hexed(p, z @ at(0, 0.0820, 0), 0.0190, 0.0160)
    for k in range(6):
        hexed(p, z @ at(0, 0, 0, k * 60 + 30) @ at(0.0760, 0.0525, 0), 0.0065, 0.0060)
    p.lathe("hand_cast", z, [(0, -0.1240), (0.0600, -0.1240), (0.0780, -0.1200), (0.0840, -0.1100), (0.0840, -0.0320), (0, -0.0320)], 22)
    for k in range(18):
        a = k * 20
        p.box("hand_cast", at(0, 0, 0, 0, 0, a) @ at(0.0870, 0, -0.0720), (0.0110, 0.0035, 0.0680), 0.0008)
    for k in range(6):  # the blades
        q, bent = at(0, 0, 0, 0, 0, k * 60), k == 4
        rows = []
        for j in range(7):
            t = j / 6
            r = 0.104 + t * (0.340 - 0.104)
            lean = math.radians(47 - 27 * t ** 0.8)
            chord = 0.100 + 0.055 * math.sin(t * 2.0)
            give = 0.0 if not bent else max(0.0, t - 0.45) ** 1.5 * 0.085
            if bent:
                lean += max(0.0, t - 0.4) * 0.45
            front, back = [], []
            for m in range(6):
                s = m / 5 - 0.5
                camber = 0.012 * (1 - (2 * s) ** 2)
                x, h = chord * s, camber
                cx, cz = x * math.cos(lean) - h * math.sin(lean), x * math.sin(lean) + h * math.cos(lean)
                nx, nz = -math.sin(lean) * 0.001, math.cos(lean) * 0.001
                low = 0.012 * (1 - abs(2 * s) ** 3) if t == 1 else 0.0
                y = r + low - 0.012 * (t == 1) - give * 0.25
                front.append(q @ Vector((cx + nx, y, 0.010 + cz + nz + give)))
                back.append(q @ Vector((cx - nx, y, 0.010 + cz - nz + give)))
            rows.append(front + back[::-1])
        skin(p, "hand_alu", rows)
        for s in (-0.018, 0.018):  # riveted to the hub
            rivet(p, q @ at(s * 0.68, 0.1080, 0.010 + s * 0.73), 0.0060, 0.0030)
    for k in range(3):  # arms of flat bar on edge
        q = at(0, 0, 0, 0, 0, k * 120 + 30)
        p.box("hand_motor", q @ at(0.2160, 0, -0.0760), (0.264, 0.0060, 0.0260), 0.001)
        p.box("hand_motor", q @ at(0.3440, 0, -0.0760), (0.0050, 0.0500, 0.0260), 0.001)
        for y in (-0.016, 0.016):
            hexed(p, q @ at(0.3492, y, -0.0650, 0, 0, -90), 0.0050, 0.0050)
    loft(p, "hand_alu", at(0.262, 0.362, 0.0535), [(0.066, 0.032, 0.002, 0), (0.066, 0.032, 0.002, 0.0008)], n=1)
    put(p, at(0.262, 0.362, 0.0543), "fan_plate", 6.0, lift=0.0003)
    lead = [Vector(c) for c in ((0.050, 0.040, -0.118), (0.090, 0.075, -0.150), (0.190, 0.150, -0.1610), (0.300, 0.235, -0.1450), (0.395, 0.250, -0.090), (0.4600, 0.170, -0.040), (0.440, 0.120, -0.020))]
    line = curve(lead, 0.022)
    p.pipe("hand_lead", line, 0.0095, 0, 9)
    for k in range(3):  # cut through, its cores bare
        e = line[-1] + Vector((0, 0, 0))
        way = Vector((-0.017, -0.050, 0.020)).normalized()
        side = Vector((math.cos(k * 2.1), 0.2 * k - 0.2, math.sin(k * 2.1)))
        p.tube(("hand_red", "hand_drum", "hand_canvas")[k], e + side * 0.0035, e + way * 0.022 + side * 0.0100, 0.0028, 6)
        p.tube("hand_copper", e + way * 0.022 + side * 0.0100, e + way * 0.030 + side * 0.0125, 0.0016, 5)
    put(p, at(-0.318, -0.290, 0.0535), "scuffs2", 6.0, 75, lift=0.0005)
    put(p, at(0.120, -0.385, 0.0535), "scrapes", 9.0, 2, lift=0.0005)
    put(p, at(0.10, 0.4000, 0.032, 0, -FACE), "bare_long", 6.0, lift=0.0003, laid=True)
    put(p, at(-0.4000, 0.05, 0.032, -90), "scrapes", 5.0, lift=0.0002, laid=True)
    p.done()


def chair():
    """The seat of whoever ran a machine: a pan pressed from sheet, three pads of black cloth-backed plastic, flat arms, on a post that was bolted to the
    deck. The flange tore: part of it is still down there."""
    p = Raw("JunkChair")
    random.seed(33)

    def pad(w, wide, high, r, t, mat="hand_vinyl"):  # stitched box: side wall, a bead round the edge, a crowned face with a seam pulled down across it
        loft(p, mat, w, [(wide - 0.006, high - 0.006, r, 0), (wide, high, r, 0.004), (wide + 0.002, high + 0.002, r, t - 0.014)], n=4)
        loft(p, "hand_lead", w, [(wide + 0.001, high + 0.001, r, t - 0.0145), (wide + 0.007, high + 0.007, r + 0.003, t - 0.0115), (wide + 0.001, high + 0.001, r, t - 0.0085)], n=4, ends=False)
        loft(p, mat, w, [(wide, high, r, t - 0.0090), (wide - 0.012, high - 0.012, r - 0.004, t - 0.0030), (wide - 0.045, high - 0.045, max(r - 0.016, 0.006), t + 0.0020), (wide - min(0.130, high * 0.62), high - min(0.130, high * 0.62), max(r - 0.030, 0.004), t + 0.0050)], n=4)
    base = up(0, -0.150, 0.042)
    loft(p, "hand_motor", base, [(0.380, 0.360, 0.060, -0.004), (0.400, 0.380, 0.070, 0.0), (0.505, 0.485, 0.080, 0.030), (0.516, 0.496, 0.084, 0.034), (0.516, 0.496, 0.084, 0.050), (0.512, 0.492, 0.082, 0.052)], n=5)
    pad(base @ at(0, 0.112, 0.048), 0.462, 0.225, 0.050, 0.070)
    pad(base @ at(0, -0.122, 0.048), 0.462, 0.225, 0.050, 0.074)
    # The back: a pressed shell on two bars, and two pads.
    b = at(0, 0.245, -0.2425, 0, -16)
    loft(p, "hand_motor", b @ at(0, 0.02, -0.040), [(0.400, 0.520, 0.060, -0.004), (0.430, 0.550, 0.070, 0.0), (0.446, 0.566, 0.076, 0.020), (0.446, 0.566, 0.076, 0.026)], n=4)
    pad(b @ at(0, -0.118, -0.016), 0.408, 0.250, 0.045, 0.058)
    pad(b @ at(0, 0.147, -0.016), 0.408, 0.250, 0.045, 0.054)
    for x in (-0.110, 0.110):  # up behind the shell, and down under the pan
        line = [b @ Vector((x, 0.18, -0.0560)), b @ Vector((x, -0.20, -0.0560)), Vector((x, -0.085, -0.236)), Vector((x, -0.1660, -0.180)), Vector((x, -0.1660, 0.080))]
        p.pipe("hand_steel", line, 0.0130, 0.050, 9)
        for y in (0.16, -0.14):
            q = b @ at(x, y, -0.0560, 0, -FACE)
            p.box("hand_motor", b @ at(x, y, -0.0650), (0.050, 0.034, 0.010), 0.002)
            hexed(p, b @ at(x, y, -0.0700, 0, -FACE), 0.0065, 0.0055)
        p.tube("hand_steel", b @ Vector((x * 0.62, 0.27, -0.026)), b @ Vector((x * 0.62, 0.405, -0.026)), 0.0070, 8)
    pad(b @ at(0, 0.3992, -0.0300), 0.262, 0.118, 0.034, 0.054)
    loft(p, "hand_motor", b @ at(0, 0.3992, -0.0360), [(0.246, 0.102, 0.028, 0), (0.262, 0.118, 0.034, 0.0030), (0.262, 0.118, 0.034, 0.0070)], n=4)
    # Arms: flat bar bent up from the pan, a slab of hard rubber on each. The left one's end has been chewed off.
    for s in (-1, 1):
        line = [Vector((s * x, y, -0.080)) for x, y in ((0.200, -0.1220), (0.285, -0.1220), (0.303, -0.1130), (0.3120, -0.0950), (0.3120, 0.085))]
        strip(p, "hand_steel", line, [Vector((0, 1, 0)), Vector((0, 1, 0)), Vector((-s * 0.7, 0.7, 0)), Vector((-s, 0, 0)), Vector((-s, 0, 0))], (0, 0, 1), 0.050, 0.008, 0.001)
        strip(p, "hand_steel", line[::-1], [Vector((s, 0, 0)), Vector((s, 0, 0)), Vector((s * 0.7, -0.7, 0)), Vector((0, -1, 0)), Vector((0, -1, 0))], (0, 0, 1), 0.050, 0.0006, 0.0003)
        for z in (-0.095, -0.065):
            hexed(p, at(s * 0.262, -0.1140, z), 0.0065, 0.0055)
        long = 0.300 if s > 0 else 0.262
        loft(p, "hand_steel", up(s * 0.3120, 0, -0.030), [(0.050, 0.250, 0.004, 0.0850), (0.050, 0.250, 0.004, 0.0890)], n=1)
        loft(p, "rubber", up(s * 0.3140, 0, -0.030 - (0.300 - long) / 2), [(0.068, long - 0.008, 0.012, 0.0890), (0.076, long, 0.016, 0.0930), (0.076, long, 0.016, 0.1080), (0.071, long - 0.005, 0.014, 0.1130), (0.058, long - 0.018, 0.010, 0.1150)], n=4)
    # The post, its swivel, the lever that let it turn, and what is left of the flange.
    p.lathe("hand_cast", at(0, 0, 0.010), [(0.0950, -0.1560), (0.0950, -0.1680), (0.0900, -0.1720), (0.0520, -0.1740), (0.0480, -0.1800), (0.0480, -0.2150), (0.0360, -0.2180)], 20)
    for k in range(4):
        hexed(p, at(0, -0.1715, 0.010, k * 90 + 45) @ at(0.0750, 0, 0, 0, 180), 0.0065, 0.0060)
    p.lathe("hand_steel", at(0, 0, 0.010), [(0.0340, -0.2160), (0.0340, -0.3540)], 18)
    p.lathe("hand_cast", at(0, 0, 0.010), [(0.0340, -0.3300), (0.0400, -0.3480), (0.0420, -0.3540)], 18)
    torn = random.Random(8)
    ring = [(0.092 * math.cos(math.radians(a)), 0.092 * math.sin(math.radians(a))) for a in range(-60, 151, 15)]
    ring += [((0.050 + 0.018 * torn.random()) * math.cos(math.radians(a)), (0.050 + 0.018 * torn.random()) * math.sin(math.radians(a))) for a in range(162, 294, 12)]
    pierced(p, "hand_cast", up(0, -0.3600, 0.010), ring, [[(0.070 * math.cos(math.radians(a)) + 0.0075 * math.cos(-t * math.tau / 8), 0.070 * math.sin(math.radians(a)) + 0.0075 * math.sin(-t * math.tau / 8)) for t in range(8)] for a in (0, 90)], 0.0120, 0.0010, "hand_bright")
    p.pipe("hand_steel", [(0.044, -0.196, 0.020), (0.120, -0.196, 0.060), (0.190, -0.190, 0.100)], 0.0060, 0.030, 8)
    p.lathe("hand_red", aim((0.180, -0.1908, 0.0945), (0.240, -0.1862, 0.1285)), [(0, 0), (0.0095, 0.002), (0.0105, 0.010), (0.0105, 0.056), (0.0090, 0.064), (0, 0.066)], 10)
    # A lap strap: one half hangs over the edge, the other was cut.
    line = [Vector(c) for c in ((-0.200, -0.040, -0.150), (-0.215, -0.020, -0.100), (-0.242, -0.030, -0.040), (-0.2650, -0.075, -0.010), (-0.2700, -0.150, 0.000), (-0.2660, -0.230, 0.004), (-0.2700, -0.290, 0.000))]
    outs = outs_of(line, (0.12, 0.10, 1), (0, -0.2, 0))
    strip(p, "hand_web", line, outs, (0.12, 0.10, 1), 0.046, 0.0020, 0.0006)
    strip(p, "hand_web", line[::-1], [-o for o in outs[::-1]], (0.12, 0.10, 1), 0.046, 0.0010, 0.0005)
    q = at(-0.2700, -0.300, 0.000, -90)
    p.box("hand_steel", q, (0.054, 0.034, 0.010), 0.002, "hand_steel")
    p.box("hand_red", q @ at(0, -0.002, 0.0055), (0.022, 0.014, 0.003), 0.0008)
    # Split along the front edge, the foam out of it, and somebody's tape on that.
    pierced(p, "hand_canvas", base @ at(-0.080, -0.186, 0.1262), [(-0.075, -0.004), (-0.040, -0.013), (0.0, -0.010), (0.035, -0.016), (0.078, -0.002), (0.040, 0.008), (0.010, 0.012), (-0.035, 0.007)][::-1], [], 0.0030, 0.0006, "hand_canvas")
    for x in (-0.030, 0.022):
        p.box("hand_tape", base @ at(-0.080 + x, -0.186, 0.1274, 0, 0, 8 + x * 300), (0.024, 0.062, 0.0016), 0.0003)
    put(p, base @ at(0.02, 0.112, 0.1235), "scuffs", 3.4, 20, lift=0.0006)
    put(p, b @ at(-0.03, -0.10, 0.0480), "scuffs2", 3.4, 70, lift=0.0006)
    p.done()


def motor():
    """Eleven kilowatts, cast, foot-mounted: fins along it to lose its heat, a tin cowl over the fan at its tail, a box on its back for the wires."""
    p = Raw("JunkMotor")
    random.seed(44)
    w = at(0, 0, 0, 0, 0, 90)  # the lathe's y runs to -x
    p.lathe("hand_motor", w, [(0.1480, -0.1300), (0.1480, 0.1400)], 36)
    for k in range(30):  # cast fins, 6 at the root, 4 at the tip
        a = k * 12 + 6
        if 174 < a < 186:
            continue
        q = at(0.005, 0, 0, 0, a)
        t = [(0.0030, 0.1460), (0.0022, 0.1700), (0.0010, 0.1720), (-0.0010, 0.1720), (-0.0022, 0.1700), (-0.0030, 0.1460)]
        skin(p, "hand_motor", [[q @ Vector((x, y if x in (-0.134, 0.134) else y, z)) for z, y in t] for x in (-0.134, 0.134)])
    # End shields, four bolts through each into the frame.
    p.lathe("hand_motor", w, [(0.1480, 0.1330), (0.1690, 0.1360), (0.1720, 0.1390), (0.1720, 0.1580), (0.1690, 0.1610), (0.1500, 0.1700), (0.1200, 0.2020), (0.1000, 0.2140), (0.0720, 0.2180), (0.0700, 0.2380), (0.0660, 0.2420), (0.0320, 0.2420)], 36)
    p.lathe("hand_motor", w, [(0.1690, -0.1610), (0.1720, -0.1580), (0.1720, -0.1390), (0.1690, -0.1360), (0.1480, -0.1330)], 36)
    for a in (45, 135, 225, 315):
        q = at(0, 0, 0, 0, a)
        for x, turn in ((-0.1600, 90), (0.1600, -90)):
            p.box("hand_motor", q @ at(math.copysign(0.1490, x), 0.1700, 0), (0.0220, 0.0240, 0.0300), 0.003)
            if x < 0:
                hexed(p, q @ at(x, 0.1700, 0, 0, 0, turn), 0.0085, 0.0085)
    for k in range(6):
        hexed(p, at(0, 0, 0, 0, k * 60) @ at(-0.2420, 0.0520, 0, 0, 0, 90), 0.0050, 0.0050)
    p.lathe("rubber", w, [(0.0330, 0.2415), (0.0330, 0.2440), (0.0260, 0.2450)], 14)
    # The cowl: thin sheet over the tail, pierced at the end, stove in on one side.
    rows = []
    for r, x in ((0.1660, 0.1580), (0.1660, 0.1700), (0.1660, 0.2000), (0.1655, 0.2300), (0.1610, 0.2480), (0.1500, 0.2570), (0.1380, 0.2590)):
        rows.append([Vector((x - 0.020 * math.exp(-((math.remainder(t * math.tau / 40 - 1.0, math.tau)) / 0.45) ** 2) * (x > 0.22), (r - 0.026 * math.exp(-((math.remainder(t * math.tau / 40 - 1.0, math.tau)) / 0.40) ** 2) * (x > 0.18)) * math.cos(t * math.tau / 40), (r - 0.026 * math.exp(-((math.remainder(t * math.tau / 40 - 1.0, math.tau)) / 0.40) ** 2) * (x > 0.18)) * math.sin(t * math.tau / 40))) for t in range(40)])
    skin(p, "hand_cast", rows, ends=False)
    p.lathe("shadow", at(0, 0, 0, 0, 0, -90), [(0.1400, 0.2480), (0, 0.2480)], 24)
    for r0, r1 in ((0.1390, 0.1280), (0.1130, 0.1050), (0.0880, 0.0800), (0.0630, 0.0550), (0.0380, 0)):
        p.lathe("hand_cast", at(0, 0, 0, 0, 0, -90), [(r0, 0.2500), (r0, 0.2590), (r1, 0.2590)] + ([(r1, 0.2500)] if r1 else []), 28)
    for k in range(3):
        p.box("hand_cast", at(0.2592, 0, 0, 0, k * 60 + 10), (0.0030, 0.2700, 0.0140), 0.0006)
    # The shaft, its key, and rust where the coupling was dragged off.
    p.lathe("hand_steel", w, [(0.0240, 0.2430), (0.0240, 0.2900), (0.0228, 0.2905), (0.0240, 0.2910), (0.0240, 0.3330), (0.0215, 0.3360), (0.0060, 0.3360), (0.0045, 0.3300), (0, 0.3300)], 18)
    p.box("hand_bright", at(-0.3000, 0.0235, 0), (0.0560, 0.0080, 0.0080), 0.0008, "hand_bright")
    # The box on its back.
    u = up(0.010, 0, 0)
    loft(p, "hand_motor", u, [(0.130, 0.110, 0.012, 0.130), (0.130, 0.110, 0.012, 0.1720), (0.176, 0.138, 0.014, 0.1800), (0.176, 0.138, 0.014, 0.2250), (0.174, 0.136, 0.013, 0.2262)], n=3)
    loft(p, "shadow", u, [(0.170, 0.132, 0.012, 0.2255), (0.170, 0.132, 0.012, 0.2275)], n=3)
    loft(p, "hand_motor", u, [(0.180, 0.142, 0.015, 0.2270), (0.180, 0.142, 0.015, 0.2350), (0.176, 0.138, 0.014, 0.2380), (0.168, 0.130, 0.012, 0.2390)], n=3)
    for x in (-0.074, 0.074):
        for z in (-0.055, 0.055):
            if (x, z) != (0.074, -0.055):
                slotted(p, at(0.010 + x, 0.2390, z), 0.0065, 0.0055)
            else:
                p.lathe("shadow", at(0.010 + x, 0.2390, z), [(0.0045, 0), (0, 0.0001)], 8)
    p.lathe("bronze", at(0.010, 0.2020, 0.0690, 0, FACE), [(0.0210, 0), (0.0210, 0.0080), (0.0170, 0.0090)], 6)
    p.lathe("bronze", at(0.010, 0.2020, 0.0690, 0, FACE), [(0.0160, 0.0080), (0.0160, 0.0150), (0.0190, 0.0160), (0.0190, 0.0260), (0.0140, 0.0290)], 12)
    line = curve([(0.010, 0.2020, 0.090), (0.012, 0.198, 0.140), (0.020, 0.170, 0.186), (0.048, 0.100, 0.2075), (0.082, 0.040, 0.1990), (0.098, 0.020, 0.192)], 0.024)
    p.pipe("hand_lead", line, 0.0115, 0, 10)
    way = Vector((0.016, -0.022, -0.010)).normalized()
    for k in range(4):
        side = Vector((math.cos(k * 1.57), 0.5 * math.sin(k * 1.57), math.sin(k * 1.57))) * 0.0055
        p.tube(("hand_red", "hand_canvas", "hand_drum", "hand_green")[k], line[-1] + side, line[-1] + way * 0.026 + side * 2.2, 0.0035, 6)
        p.tube("hand_copper", line[-1] + way * 0.026 + side * 2.2, line[-1] + way * 0.038 + side * 2.6, 0.0022, 5)
    # Its feet, cast with it, a slot through each; one still has its bolt.
    for s in (-1, 1):  # one long foot each side, a wall up from it to the barrel, and three webs
        p.box("hand_motor", at(0.005, -0.1960, s * 0.128), (0.268, 0.0180, 0.074), 0.004)
        skin(p, "hand_motor", [[Vector((x, y, s * z)) for y, z in ((-0.1900, 0.112), (-0.1900, 0.100), (-0.0980, 0.098), (-0.0980, 0.110))] for x in (-0.124, 0.134)])
        for x in (-0.118, -0.050, 0.005, 0.060, 0.128):
            skin(p, "hand_motor", [[Vector((x + a, y, s * z)) for y, z in ((-0.1880, 0.156), (-0.1880, 0.108), (-0.1000, 0.100), (-0.0900, 0.116))] for a in (-0.0045, 0.0045)])
    for x in (-0.095, 0.105):
        for s in (-1, 1):
            q = at(x, 0, s * 0.128)
            if (x, s) != (0.105, 1):
                p.lathe("shadow", q @ at(0, -0.1868, 0.0100), [(0.0085, 0), (0, 0.0001)], 10)
            else:
                p.lathe("hand_steel", q @ at(0, -0.1870, 0.0100), [(0.0150, 0), (0.0150, 0.0025), (0.0080, 0.0025)], 12)
                hexed(p, q @ at(0, -0.1845, 0.0100), 0.0085, 0.0085)
    p.lathe("hand_steel", at(-0.070, 0.1480, 0, 0, 0, 0), [(0.0100, 0), (0.0100, 0.0280)], 9)  # an eye to lift it by
    ring_ = [Vector((-0.070, 0.1960 + 0.0210 * math.sin(t * math.tau / 16), 0.0210 * math.cos(t * math.tau / 16))) for t in range(17)]
    p.pipe("hand_steel", ring_, 0.0060, 0, 7)
    f = up(0.010, 0.2390, 0.0230)
    loft(p, "hand_alu", f, [(0.098, 0.044, 0.004, 0), (0.098, 0.044, 0.004, 0.0008), (0.097, 0.043, 0.0035, 0.0010)], n=2)
    put(p, f @ at(0, 0, 0.0010), "motor_plate", 8.0, lift=0.0003, laid=True)
    for x in (-0.0445, 0.0445):
        rivet(p, f @ at(x, 0, 0.0010, 0, FACE), 0.0020, 0.0008)
    put(p, up(0.004, 0.2390, -0.0300, 3), "seized", 4.4, lift=0.0004)
    for turn, x, name, dots in ((35, -0.215, "scuffs", 6.0), (150, -0.100, "scrapes", 7.0)):
        wrap(p, w, name, 0.1725 if name == "scrapes" else 0.0705, 0.1490 if name == "scrapes" else 0.2280, turn, 11.0, 7, 0.0004)
    p.done()


def box_():
    """The works of a weigher: sealed, so it is finned all round to lose its heat. Its cover is gone and one of its boards is half drawn out."""
    p = Raw("JunkBox")
    random.seed(16)
    loft(p, "hand_cast", at(0, 0, -0.205), [(0.440, 0.276, 0.056, 0.0040), (0.452, 0.288, 0.062, 0.0060), (0.456, 0.292, 0.064, 0.0100), (0.456, 0.292, 0.064, 0.0180), (0.398, 0.236, 0.050, 0.0200), (0.398, 0.236, 0.050, 0.350)], n=4)
    # Its back: a plate on six screws, the mouths of three leads, two of them shut with caps.
    b = at(0, 0, -0.2010, 180)
    for x in (-0.190, 0.0, 0.190):
        for y in (-0.118, 0.118):
            if (x, y) != (0.190, -0.118):
                hexed(p, b @ at(x, y, 0, 0, FACE), 0.0050, 0.0040)
            else:
                p.lathe("shadow", b @ at(x, y, 0, 0, FACE), [(0.0045, 0.0002), (0, 0.0003)], 8)
    for x, r_ in ((-0.120, 0.0300), (-0.040, 0.0300), (0.030, 0.0210)):
        w = b @ at(x, 0.040, 0, 0, FACE)
        p.lathe("hand_steel", w, [(r_, 0), (r_, 0.0030), (r_ - 0.002, 0.0040), (r_ - 0.005, 0.0040)] + ([(r_ - 0.0055, 0.0005)] if x == -0.040 else []), 18)
        if x == -0.040:
            p.lathe("shadow", w, [(r_ - 0.0050, 0.0008), (0, 0.0008)], 16)
            for k in range(5):
                p.lathe("bronze", w @ at(0.0140 * math.cos(k * math.tau / 5), 0.0008, 0.0140 * math.sin(k * math.tau / 5)), [(0.0024, 0), (0.0020, 0.0028), (0, 0.0030)], 6)
        else:
            p.lathe("hand_red" if x == 0.030 else "hand_lead", w, [(r_ - 0.0050, 0.0036), (0, 0.0036)], 16)
    put(p, b @ at(0.0, -0.055, 0), "box_name", 5.0, lift=0.0004, laid=True)
    pierced(p, "hand_steel", b @ at(0.135, 0.040, 0.0008), rounded(0.110, 0.070, 0.004, 2), [rounded(0.090, 0.050, 0.003, 2)], 0.0030, 0.0005, "hand_steel")
    p.box("shadow", b @ at(0.135, 0.040, 0.0004), (0.092, 0.052, 0.0008), 0)
    for k in range(9):  # plates cast in one with it, 50 deep
        z = -0.158 + k * 0.0345
        loft(p, "hand_fins", at(), [(0.396, 0.234, 0.050, z - 0.0040), (0.508, 0.343, 0.090, z - 0.0018), (0.511, 0.346, 0.092, z), (0.508, 0.343, 0.090, z + 0.0018), (0.396, 0.234, 0.050, z + 0.0040)], ends=False, n=4)
    bezel(p, "hand_cast", at(0, 0, 0.1420), (0.505, 0.340, 0.092), (0.350, 0.190, 0.030), 0.0500, 0.0060, n=4, lip=0.004)
    p.box("shadow", at(0, 0, 0.1480), (0.366, 0.206, 0.004), 0)
    for x, y in ((-0.215, 0.0), (0.215, 0.0), (0.0, 0.1335), (-0.176, 0.125), (0.176, 0.125), (-0.196, -0.110), (0.196, -0.110)):
        if (x, y) == (0.0, 0.1335):
            continue
        p.lathe("shadow", at(x, y, 0.1921, 0, FACE), [(0.0045, 0), (0, 0.0001)], 8)
    pierced(p, "rubber", at(0, 0, 0.1925), rounded(0.384, 0.224, 0.040, 3), [rounded(0.372, 0.212, 0.036, 3)], 0.0030, 0.0004, "rubber")  # the seal the cover sat on
    for k in range(6):  # its boards: glass and resin, a row of chips, a pull at each end
        y, out = -0.075 + k * 0.030, 0.0700 if k == 3 else 0.0
        if k == 1:
            continue
        q = at(-0.050, y, 0.1180 + out)
        p.box("hand_green", q, (0.225, 0.0022, 0.140), 0.0002)
        for x, z, a, b in ((-0.070, 0.030, 0.034, 0.034), (-0.020, 0.040, 0.022, 0.030), (0.030, 0.034, 0.044, 0.026), (0.080, 0.040, 0.020, 0.030)):
            p.box("hand_lead", q @ at(x, 0.0036, z), (a, 0.0050, b), 0.0006)
        p.box("hand_bright", q @ at(0, 0.0034, 0.0665), (0.150, 0.0046, 0.0060), 0.0004, "hand_bright")
        for s in (-1, 1):
            p.box("hand_canvas" if k != 3 else "hand_red", q @ at(s * 0.1040, 0.0020, 0.0740), (0.0150, 0.0080, 0.0180), 0.0010)
    for s in (-1, 1):
        for k in range(6):
            p.box("hand_steel", at(-0.050 + s * 0.1160, -0.075 + k * 0.030 - 0.0050, 0.1700), (0.0050, 0.0030, 0.0320), 0)
    for y in (-0.045, 0.045):  # where the ship talked to it
        w = at(0.122, y, 0.1500, 0, FACE)
        p.lathe("hand_steel", w, [(0.0350, 0), (0.0350, 0.0300), (0.0335, 0.0320), (0.0300, 0.0320), (0.0300, 0.0420), (0.0285, 0.0435), (0.0255, 0.0435), (0.0255, 0.0200)], 18)
        p.lathe("shadow", w, [(0.0256, 0.0200), (0, 0.0200)], 14)
        for k in range(5):
            p.lathe("bronze", w @ at(0.0140 * math.cos(k * math.tau / 5), 0.0200, 0.0140 * math.sin(k * math.tau / 5)), [(0.0022, 0), (0.0022, 0.0140), (0, 0.0150)], 6)
    p.pipe("hand_red", [(-0.150, 0.1500, 0.1700), (-0.150, 0.1500, 0.2320), (0.150, 0.1500, 0.2320), (0.150, 0.1500, 0.1700)], 0.0110, 0.024, 10)
    for s in (-1, 1):  # the runners it slid home on, scraped bright
        p.box("hand_steel", at(s * 0.130, -0.1840, -0.030), (0.040, 0.0180, 0.330), 0.0015, "hand_steel")
        p.box("hand_bright", at(s * 0.130, -0.1925, -0.030), (0.030, 0.0030, 0.328), 0.0006, "hand_bright")
        for z in (-0.160, 0.100):
            p.box("hand_cast", at(s * 0.130, -0.1700, z), (0.030, 0.024, 0.040), 0.002)
    w = at(0.122, -0.045, 0.1500, 0, FACE)
    p.lathe("hand_cast", w, [(0.0250, 0.0300), (0.0275, 0.0440), (0.0310, 0.0450), (0.0310, 0.0620), (0.0270, 0.0660), (0.0170, 0.0680), (0.0160, 0.0780)], 14)
    line = curve([(0.122, -0.045, 0.2240), (0.127, -0.066, 0.2560), (0.165, -0.140, 0.2660), (0.206, -0.188, 0.2360), (0.233, -0.1975, 0.196)], 0.022)
    p.pipe("hand_lead", line, 0.0125, 0, 9)
    way = Vector((0.020, -0.004, -0.030)).normalized()
    for k in range(5):
        side = Vector((math.sin(k * 1.26), math.cos(k * 1.26) * 0.55, 0.3 * math.sin(k * 1.26))) * 0.0065
        p.tube(("hand_red", "hand_canvas", "hand_drum", "hand_green", "bronze")[k], line[-1] + side * 0.7, line[-1] + way * 0.020 + side * 1.25, 0.0028, 6)
    put(p, at(-0.020, -0.1335, 0.1920), "box_name", 4.6, lift=0.0005)
    put(p, at(-0.160, 0.0, 0.1920), "scrapes", 9.0, 86, lift=0.0004)
    put(p, at(0.06, 0.1200, 0.1920), "scuffs", 9.0, 6, lift=0.0004)
    p.done()


def elbow():
    """A bend out of a coolant line with both its flanges, half its lagging still on. Its bolts went through with the saw, all but three."""
    p = Raw("JunkPipe")
    random.seed(62)
    # The bend is a bought fitting: a weld where it meets each straight.
    line = [Vector((-0.470, -0.160, 0)), Vector((-0.340, -0.160, 0)), Vector((-0.300, -0.160, 0)), Vector((-0.115, -0.160, 0)), Vector((-0.080, -0.160, 0)), Vector((-0.050, -0.160, 0)), Vector((-0.020, -0.160, 0)), Vector((0.020, -0.160, 0))]
    line += [Vector((0.020 + 0.220 * math.sin(a), -0.160 + 0.220 * (1 - math.cos(a)), 0)) for a in (math.radians(90 * k / 18) for k in range(1, 19))]
    line += [Vector((0.240, 0.200, 0)), Vector((0.240, 0.370, 0))]
    p.pipe("hand_pipe", line, 0.0800, 0, 26)
    for w in (at(0.020, -0.160, 0, 0, 0, 90), at(0.240, 0.060, 0), at(-0.4400, -0.160, 0, 0, 0, 90), at(0.240, 0.3400, 0)):
        p.lathe("hand_pipe", w, [(0.0800, -0.0090), (0.0812, -0.0060), (0.0826, -0.0030), (0.0828, 0.0010), (0.0815, 0.0060), (0.0800, 0.0090)], 24)
    for w, spare in ((at(-0.500, -0.160, 0, 0, 0, 90), (1, 5)), (at(0.240, 0.400, 0), (3,))):  # y runs out of the pipe's end
        w = w if spare != (1, 5) else at(-0.500, -0.160, 0, 0, 0, 90)
        p.lathe("hand_pipe", w, [(0.0800, -0.0560), (0.0870, -0.0380), (0.0900, -0.0270), (0.1250, -0.0260), (0.1266, -0.0240), (0.1266, -0.0060), (0.1250, -0.0040), (0.1010, -0.0040)], 32)
        p.lathe("hand_steel", w, [(0.1010, -0.0040), (0.1010, -0.0010), (0.1000, 0.0000), (0.0720, 0.0000), (0.0710, -0.0010), (0.0710, -0.0600)], 32)  # its face is turned, and rusts at once
        p.lathe("shadow", w, [(0.0712, -0.0500), (0, -0.0500)], 20)
        for k in range(8):
            q = w @ at(0, 0, 0, k * 45 + 22.5) @ at(0.1130, 0, 0)
            if k in spare:
                hexed(p, q @ at(0, -0.0270, 0, 0, 180), 0.0085, 0.0085)
                p.lathe("hand_steel", q, [(0.0060, -0.0050), (0.0060, -0.0005), (0, 0.0)], 8)
            else:
                p.lathe("shadow", q @ at(0, -0.0036, 0), [(0.0070, 0), (0, 0.0001)], 9)
                p.lathe("shadow", q @ at(0, -0.0266, 0, 0, 180), [(0.0070, 0), (0, 0.0001)], 9)
    # Lagging: cloth over glass wool, two bands of tin round it, torn off at the bend.
    q, rows = random.Random(3), []
    ragged = [0.013 * math.sin(k * math.tau / 44 * 2 + 1) + 0.009 * math.sin(k * math.tau / 44 * 5) + q.uniform(-0.005, 0.005) for k in range(44)]
    for j, (x, r) in enumerate(((-0.328, 0.0805), (-0.326, 0.1040), (-0.318, 0.1100), (-0.290, 0.1135), (-0.268, 0.1075), (-0.244, 0.1080), (-0.200, 0.1145), (-0.150, 0.1130), (-0.120, 0.1070), (-0.096, 0.1080), (-0.070, 0.1120), (-0.052, 0.1080), (-0.050, 0.0980))):
        row = []
        for t in range(44):
            a = t * math.tau / 44
            sag = 0.0085 * max(0.0, -math.cos(a)) * (1 if j not in (4, 5, 8, 9) else 0.2)
            rr = r + (sag + 0.0026 * math.sin(a * 5 + j * 1.3) + 0.0014 * math.sin(a * 11 + j * 2.1)) * (1 if 1 < j else 0)
            row.append(Vector((x + (ragged[t] if j > 9 else 0), -0.160 + rr * math.cos(a), rr * math.sin(a))))
        rows.append(row)
    skin(p, "hand_canvas", rows, ends=False)
    wool = [[c + Vector((d, 0, 0)) + Vector((0, (c.y + 0.160) * m, c.z * m)) for c in rows[-1]] for d, m in ((-0.004, 0.0), (0.012, -0.05), (0.016, -0.12), (0.004, -0.178))]
    skin(p, "hand_wool", wool, ends=False)
    for x in (-0.256, -0.108):
        w = at(x, -0.160, 0, 0, 0, 90)
        p.lathe("hand_steel", w, [(0.1060, -0.0100), (0.1105, -0.0098), (0.1112, -0.0088), (0.1112, 0.0088), (0.1105, 0.0098), (0.1060, 0.0100)], 28)
        p.box("hand_steel", at(x, -0.160, 0, 0, 35) @ at(0, 0, 0.1130), (0.0250, 0.0300, 0.0050), 0.0008, "hand_steel")
    # A drain boss with its plug in.
    w = at(0.1000, -0.0700, 0, 0, 0, 32)
    w = at(0.020 + 0.0, -0.0820, 0) @ at(0.055, 0.0, 0)
    p.lathe("hand_steel", at(-0.4000, -0.0820, 0), [(0.0190, -0.004), (0.0190, 0.0140), (0.0175, 0.0160), (0.0120, 0.0160)], 14)
    p.lathe("bronze", at(-0.4000, -0.0660, 0, 20), [(0.0150, 0), (0.0150, 0.0110), (0.0135, 0.0125), (0, 0.0125)], 6)
    wrap(p, at(0.240, 0.250, 0), "scuffs", 0.0800, 0.0, 20, 5.0, 9, 0.0006)
    wrap(p, at(0, -0.160, 0, 0, 0, 90), "grease", 0.0800, 0.392, 60, 4.4, 6, 0.0006)
    p.done()


STANDS = {name: [(1.5 * k, 1.0, 0, 0)] for k, name in enumerate(name for _, names in PAGES.values() for name in names)}
STANDS.update({"Crate": [(40, 0, 0, 0)], "Bin": [(43, 0, 0, 0)], "Lockers": [(47, 0, 0, 0)]})


def main(out):
    start()
    marks_of("carried")
    for make in (canister, relay, plug, fuse, grip, flask, coil, gyre, crate, bin_, lockers, drum, case, fan, chair, motor, box_, elbow):
        make()
    finish(out, STANDS, (), PAGES, [])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
