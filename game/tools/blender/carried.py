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

import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from parts import FACE, bezel, curve, loft, pierced, rounded, shift, skin, up  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "hands": (4096, ["Canister", "PartRelay", "Plug", "PartFuse"]),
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


def rivet(p, w, r=0.0055, h=0.0016, mat="hand_ochre_kept"):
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
            face = at() @ aim((0, y, 0), out + Vector((0, y, 0)))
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
    # Where hands, straps and doorposts were.
    for (x, y, z, yaw), name, dots, turn in (((0.056, 0.1175, 0.1535, 0), "bare0", 9, 4), ((-0.075, -0.203, 0.1535, 0), "bare1", 11, -8), ((-0.05, 0.1175, -0.1535, 180), "bare2", 9, 0), ((0.03, -0.203, -0.1535, 180), "bare0", 11, 180)):
        put(p, at(x, y, z, yaw), name, dots, turn, lift=0.0006)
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
            p.box("hand_dark", at(s * 0.1150, t * 0.1300, -0.0325), (0.040, 0.076, 0.006), 0.0015, "hand_dark")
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
        slotted(p, at(x, 0.1800, 0.0060), 0.0048, 0.0009)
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

def plug_on(p, w, tail=True, sides=18):
    """The end of a lead, its nose along w's y. One grip moulded on, ten ribs round it and a flat where it says what it is; a collar with two pins that
    turn into the socket; a boot of five rings that closes on the lead."""
    # The nose: a sleeve, and in it the three holes that the socket's pins go up.
    p.lathe("bronze", w, [(0.0290, 0.054), (0.0300, 0.057), (0.0300, 0.0890)], 16)
    p.lathe("hand_bright", w, [(0.0300, 0.0890), (0.0290, 0.0910), (0.0290, 0.0935), (0.0300, 0.0950), (0.0300, 0.0965), (0.0288, 0.0980), (0.0262, 0.0980), (0.0255, 0.0970)], 16)
    p.lathe("shadow", w, [(0.0255, 0.0970), (0.0255, 0.0885)], 16)
    p.box("shadow", w @ at(0, 0.0800, 0.0297), (0.0060, 0.0300, 0.0012), 0)  # the way for the socket's key
    p.lathe("hand_cast", w, [(0.0256, 0.0885), (0.0245, 0.0905), (0, 0.0905)], 14)
    for k in range(3):  # what the socket's pins go up
        a = k * math.tau / 3 + 0.4
        q = w @ at(0.0130 * math.cos(a), 0.0905, 0.0130 * math.sin(a))
        p.lathe("bronze", q, [(0.0070, 0), (0.0066, 0.0012), (0.0052, 0.0012), (0.0050, 0.0002)], 11)
        p.lathe("shadow", q, [(0.0050, 0.0003), (0, 0.0003)], 9)
    p.lathe("seam", w, [(0.0395, 0.0565), (0.0445, 0.0590), (0.0440, 0.0625), (0.0370, 0.0635), (0.0290, 0.0635)], 20)
    # The collar turns on the grip behind it; four flats for a strap wrench, and two pins.
    p.lathe("hand_steel", w, [(0.0300, 0.0560), (0.0430, 0.0560), (0.0452, 0.0545), (0.0464, 0.0520), (0.0464, 0.0400), (0.0440, 0.0385), (0.0440, 0.0345), (0.0464, 0.0330), (0.0464, 0.0220), (0.0450, 0.0205), (0.0380, 0.0205)], 20)
    for k in range(20):  # cut to be turned with a wet hand
        p.box("hand_steel", w @ at(0, 0.0275, 0, k * 18 + 9) @ at(0.0461, 0, 0), (0.0012, 0.0100, 0.0032), 0)
    for s in (0, 180):
        p.lathe("hand_bright", w @ at(0, 0.0365, 0, s) @ at(0.0430, 0, 0, 0, 0, -90), [(0.0072, 0), (0.0072, 0.0014), (0.0058, 0.0016), (0.0058, 0.0034), (0.0048, 0.0041), (0, 0.0041)], 9)
    p.lathe("hand_ochre", w, [(0.0360, 0.0205), (0.0408, 0.0200), (0.0412, 0.0190), (0.0412, 0.0095), (0.0405, 0.0083), (0.0350, 0.0080)], 20)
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
    p.lathe("rubber", w, boot + ([(0, -0.1600)] if tail else []), 11)


def plug():
    p = Raw("Plug")
    w = at(0, 0, 0, 0, -FACE)
    plug_on(p, w)
    for y in (0, 180):
        put(p, at(0, 0, 0, 0, 0, y) @ up(0, 0.0338, 0.0290), "plug_rate", 10.0, 0, lift=0.0003, laid=True)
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


STANDS = {"Canister": [(0, 1.0, 0, 0)], "PartRelay": [(1.5, 1.0, 0, 0)], "Plug": [(3, 1.0, 0, 0)], "PartFuse": [(4.5, 1.0, 0, 0)]}


def main(out):
    start()
    marks_of("carried")
    for make in (canister, relay, plug, fuse):
        make()
    finish(out, STANDS, (), PAGES, [])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
