"""The commons between its ribs: the skin of the vault, the two rings of light, and the garden's bed.
Drawn as quarters.py draws the wall under the gallery, and with its panels, so that the whole room was fitted out by one yard.

blender --background --factory-startup --python tools/blender/vault.py -- <out.blend>

It has no light in the air of its own: tools/build_dressed.sh works out the whole hall's."""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import commons  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
from commons import BAY, LONG, on  # noqa: E402
from fit import Raw, mark  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bend, curve, loft, pierced, rounded, skin, up  # noqa: E402
from quarters import HIGH, MID, anodised, catch, dry_leaf, folded, known, leaf_door, lined, louvre, low_panels, panel, rail, round_about, saddle, stile, upper_pads  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "skin": (4096, ["ShellSolid", "ShellSolidB", "ShellDoor", "ShellWindow", "ShellWindowB", "ShellWindowC", "ShellWindowD", "ShellWindowE", "ShellOpen"]),
    "seats": (4096, ["Garden", "Halo", "FallenPanel", "Hanging", *(f"ShellFoot{k}" for k in range(2, 9))]),
    "grown": (1024, ["Litter", "Creeper"]),
}
AIR = ""
HALF = 2.115  # from the middle of a bay to where the foot of a rib begins
GLASS = 14.0  # how far up the left-hand wall the windows go
HEAD, FOOT = LONG - GLASS, LONG - 0.66
q0 = random.Random(5)


def frame(s, z=0.0, d=0.0, turn=0.0):
    """A place on the vault to draw on: x runs aft, y up along the vault from the right-hand floor, z into the room."""
    a, b = on(s - 0.05), on(s + 0.05)
    tall = (b - a).normalized()
    out = Vector((0, 0, 1)).cross(tall)
    m = Matrix((Vector((0, 0, 1)), tall, out)).transposed().to_4x4()
    m.translation = on(s, d, z)
    return m @ at(0, 0, 0, 0, 0, turn)


# --- the skin between the ribs ------------------------------------------------------------------------------

def bent(p, mat, s0, s1, z0, z1, d=0.0, t=0.010, r=0.016, gap=0.004, holes=()):
    """A thin panel that follows the vault, from s0 to s1 up it and z0 to z1 along the room."""
    a, b, m = s1 - s0 - gap * 2, z1 - z0 - gap * 2, (s0 + s1) / 2
    bend(p, lambda: pierced(p, mat, at(0, 0, 0), rounded(a, b, r, 3), list(holes), t, 0.002, mat), lambda v: on(m + v.x, d - t / 2 + v.z, (z0 + z1) / 2 + v.y), 0.36, True)


def wadding(p, mat, s0, s1, z0, z1, seed, rolls=4, fat=0.050):
    """Cloth over wadding on the vault, in rolls that run up it, under a batten at either end."""
    push, nu, nv, slot, W, H = Vector((seed * 2.1, seed * 0.9, 1.0)), rolls * 5, max(3, round((s1 - s0) / 0.20)), p._slot(mat), z1 - z0 - 0.012, s1 - s0 - 0.012

    def spot(i, j):
        u, v = i / nu, j / nv
        roll, rim = abs(math.sin(math.pi * u * rolls)) ** 0.55, min(1.0, min(u, 1 - u) * W / 0.02, min(v, 1 - v) * H / 0.05)
        n = noise.noise(Vector((u * W * 4, v * H * 2.4, 0)) + push)
        return on(s0 + 0.006 + v * H, -0.014 + rim ** 0.5 * (0.010 + fat * (0.25 + 0.75 * roll) + n * 0.010), z0 + 0.006 + u * W)
    vs = [[p.bm.verts.new(spot(i, j)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [(z0 + x / nu * W, s0 + y / nv * H) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            c = f.calc_center_median()
            p.inward.append((f, Vector((c.x * 0.5, 4.0, c.z))))


def sheet_of(p, mat, s0, s1, a, b, d, n, small=1.0):
    """One face thick, following the vault from s0 to s1 and from a to b along the room. `small`: how much of its due it gets of the page."""
    slot = p._slot(mat)
    rows = [[p.bm.verts.new(on(s0 + (s1 - s0) * k / n, d, z)) for z in (a, b)] for k in range(n + 1)]
    for k, ((u, v), (x, y)) in enumerate(zip(rows, rows[1:])):
        f = p.bm.faces.new((u, v, y, x))
        f.material_index, f.smooth = slot, True
        p.lay(f, [(z * small, (s0 + (s1 - s0) * j / n) * small) for z, j in ((a, k), (b, k), (b, k + 1), (a, k + 1))])
        p.inward.append((f, Vector((0, 4, 0))))


def seam(p, s, wide=0.030, mat="alu", d=0.010, screws=True):
    """The drawn section where two courses of panels meet, all the way from rib to rib."""
    w = frame(s)
    p.box(mat, w @ at(0, 0, d / 2), (HALF * 2 - 0.004, wide, d + 0.004), 0.002, mat)
    p.box("shadow", w @ at(0, 0, d + 0.0022), (HALF * 2 - 0.02, 0.004, 0.0005), 0)
    if screws:
        for k in range(9):
            p.lathe("steel", w @ at((k - 4) * HALF * 2 / 9.3, 0.009 * (-1) ** k, d + 0.002, 0, FACE), [(0.0065, 0.0), (0.0050, 0.0018), (0, 0.0010)], 7)


def cleats(p, s, seed, d=0.010):
    """What the seams hang by: plates across one, two bolts in each, wherever a batten runs behind. They go by the frames and not by the panels, and nobody put them back alike."""
    q = random.Random(seed * 31 + round(s * 10))
    for z in q.sample((-1.86, -1.05, -0.52, 0.31, 0.98, 1.72), q.choice((1, 2, 2))):
        w = frame(s, z + q.uniform(-0.06, 0.06), 0, q.choice((0, 0, 0, 3, -4)))
        p.box("alu" if q.random() < 0.7 else "crew_slate", w @ at(0, 0, d + 0.0085), (0.052, 0.150, 0.0075), 0, "alu")
        for y in (-0.052, 0.052):
            if q.random() < 0.93:
                p.lathe("steel", w @ at(0, y, d + 0.0120, 0, FACE), [(0.0125, 0.0), (0.0115, 0.0085), (0, 0.0085)], 5)


def small_box(p, w, a, b, d, seed):
    """A small box with a lid on four screws, `w` the middle of its back."""
    p.box("crew_grey", w @ at(0, 0, d / 2 - 0.004), (a - 0.008, b - 0.008, d - 0.008), 0, "crew_grey")
    p.box("crew_grey", w @ at(0, 0, d - 0.006), (a, b, 0.012), 0.002, "crew_grey")
    for k in range(4):
        p.lathe("steel", w @ at((a / 2 - 0.016) * (1 if k % 2 else -1), (b / 2 - 0.016) * (1 if k > 1 else -1), d, 0, FACE) @ at(0, 0, 0, seed * 17 + k * 31), [(0.0075, 0.0), (0.0065, 0.0028), (0, 0.0028)], 6)


def supply(p, z, seed):
    """Every window is kept from freezing over by a wire in its glass: what feeds it comes out of the crown, along the vault, and into a box over the window's head."""
    a, b, r = LONG / 2 - 0.35 + 0.42, HEAD - 1.80, 0.0125  # short of the cloth
    d = 0.010 + r + 0.012
    n = round((b - a) / 0.45)
    p.pipe("alu", [on(a, -0.05, z), on(a + 0.05, d, z), *(on(a + 0.05 + (b - a - 0.05) * k / n, d, z) for k in range(1, n + 1))], r, 0.03, 7)
    for k in range(5):
        s = a + 0.62 + (b - a - 0.9) * k / 4
        w = frame(s, z, 0.0, 90)
        p.box("alu", w @ at(0, 0, 0.0100), (0.024, 0.070, 0.0200), 0, "alu")  # a block under it, for it to clear the seams
        saddle(p, w, 0, 0, r, d)
    w = frame(HEAD - 1.70, z, 0.0, 180)
    small_box(p, w, 0.170, 0.230, 0.075, seed)
    p.lathe("steel", w @ at(0, 0.115, d), [(0.021, 0.0), (0.021, 0.012), (0.016, 0.014), (0.016, 0.026)], 8)
    c = w @ at(0.045, -0.115, 0.036, 0, 180)  # and on, into the head of the frame
    p.lathe("steel", c, [(0.017, 0.0), (0.017, 0.010), (0.012, 0.012), (0.012, 0.024)], 8)
    p.pipe("cable", [on(HEAD - 1.60, 0.036, z - 0.045), on(HEAD - 1.38, 0.040, z - 0.048), on(HEAD - 1.20, 0.044, z - 0.044), on(HEAD - 0.90, 0.066, z - 0.035), on(HEAD - 0.50, 0.066, z - 0.045), on(HEAD - 0.18, 0.056, z - 0.035), on(HEAD - 0.05, 0.030, z - 0.03), on(HEAD - 0.03, 0.0, z - 0.03)], 0.0085, 0.05, 7)
    p.box("alu", frame(HEAD - 1.20, z - 0.044) @ at(0, 0, 0.032), (0.050, 0.030, 0.050), 0, "alu")


def upright(p, s0, s1, z, wide=0.022):
    for k in range(n := max(1, round((s1 - s0) / 0.5))):
        a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
        p.box("alu", frame((a + b) / 2, z) @ at(0, 0, 0.004), (wide, b - a + 0.001, 0.010), 0.0015, "alu")


def duct(p, s, r, mat, seed, straps=5):
    """A round trunk along the ceiling, in lengths with a band where they meet, hung on straps."""
    c = on(s, 0.02 - r)
    for a, b in ((-2.5, -0.4), (-0.4, 2.5)):
        p.lathe(mat, at(c.x, c.y, (a + b) / 2, 0, 90), [(r, -(b - a) / 2 + 0.002), (r, (b - a) / 2 - 0.002)], 22)
    for z in (-2.42, -0.4, 1.5):
        p.lathe("alu", at(c.x, c.y, z, 0, 90), [(r, -0.030), (r + 0.010, -0.028), (r + 0.010, 0.028), (r, 0.030)], 22)


def spine(p, s0, s1, seed):
    """The crown of the vault is open: what the room breathes and burns goes along up there, and somebody has to be able to get at it."""
    m = (s0 + s1) / 2
    for s in (s0, s1):
        w = frame(s)
        p.box("crew_grey", w @ at(0, 0, -0.10), (HALF * 2, 0.008, 0.23), 0.0015, "crew_grey")
        p.box("alu", w @ at(0, 0, 0.012), (HALF * 2, 0.034, 0.012), 0.002, "alu")
    for k in range(4):  # bars across, that all of it hangs from
        z = (k - 1.5) * 1.12
        bend(p, lambda z=z: p.box("crew_slate", at(0, 0, -0.012), (s1 - s0, 0.050, 0.026), 0.002, "crew_slate"), lambda v, z=z: on(m + v.x, v.z, z + v.y), 0.36, True)
    c = on(m - 0.40, -0.17)
    for a, b in ((-2.5, 0.3), (0.3, 2.5)):
        p.lathe("crew_grey", at(c.x, c.y, (a + b) / 2, 0, 90), [(0.135, -(b - a) / 2 + 0.002), (0.135, (b - a) / 2 - 0.002)], 20)
    for z in (-2.42, -1.1, 0.3, 1.6):
        p.lathe("alu", at(c.x, c.y, z, 0, 90), [(0.135, -0.026), (0.144, -0.024), (0.144, 0.024), (0.135, 0.026)], 20)
    for j, (o, r, mat) in enumerate(((-0.10, 0.030, "crew_grey"), (0.00, 0.020, "copper"), (0.07, 0.020, "copper"))):
        c = on(m + o, -0.075)
        p.tube(mat, (c.x, c.y, -2.5), (c.x, c.y, 2.5), r, 10)
        for k in range(4):
            p.lathe("steel", at(c.x, c.y, (k - 1.5) * 1.12, 0, 90), [(r, -0.012), (r + 0.004, -0.012), (r + 0.004, 0.012), (r, 0.012)], 10)
    c = on(m + 0.36, -0.10)
    out = (on(m + 0.41) - on(m + 0.31)).normalized()
    fit.tray(p, (c.x, c.y, -2.5), (c.x, c.y, 2.5), 0.30, seed, 9, [], tuple(out), "alu")


def soaked(p, s, z, high, turn, name, n=9):
    """A stain too big to lie flat on a vault: it follows it."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rows = [[((i / n - 0.5) * high * shape, (j / n - 0.5) * high) for i in range(n + 1)] for j in range(n + 1)]
    slot, laid = p._slot("mark"), p.bm.faces.layers.int.get("laid") or p.bm.faces.layers.int.new("laid")
    spots = [[p.bm.verts.new(on(s + x * k + y * c, 0.0016, z + x * c - y * k)) for x, y in row] for row in rows]
    for j in range(n):
        for i in range(n):
            f = p.bm.faces.new((spots[j][i], spots[j][i + 1], spots[j + 1][i + 1], spots[j + 1][i]))
            f.material_index, f.smooth, f[laid] = slot, False, 1
            p.inward.append((f, on(s, 1.0, z)))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[p.marked].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / n)


def hung(p, mat, s0, s1, z0, z1, deg, low=True):
    """A panel whose catches along one edge have let go: it hangs from the others, and one sees in where it was."""
    a, b, edge = s1 - s0 - 0.03, z1 - z0 - 0.008, s1 if low else s0
    way = 1 if low else -1
    w = frame(edge - 0.02 * way, (z0 + z1) / 2, 0.0) @ at(0, 0, 0, 0, -deg * way)
    pierced(p, mat, w @ at(0, -way * a / 2, 0), rounded(b, a, 0.016, 3), [], 0.008, 0.002, mat)
    for x in (-b / 2 + 0.07, 0.0, b / 2 - 0.07):  # its back has ribs, and the catches are still on it
        p.box("primer", w @ at(x, -way * a / 2, -0.020), (0.030, a - 0.10, 0.030), 0.002, "primer")
        catch(p, w @ at(x, -way * (a - 0.06), 0.004), 0, 0, 0.0005, 0.0125, 30)
    hollow(p, s0, s1, z0, z1)


def hollow(p, s0, s1, z0, z1):
    """What is behind a panel that is not there: the hull, and the battens it was caught to."""
    m = (s0 + s1) / 2
    bend(p, lambda: p.box("primer", at(0, 0, -0.18), (s1 - s0, z1 - z0, 0.006), 0), lambda v: on(m + v.x, v.z, (z0 + z1) / 2 + v.y), 0.36, True)
    n = max(2, round((z1 - z0) / 0.55))
    for k in range(n + 1):
        z = z0 + 0.03 + (z1 - z0 - 0.06) * k / n
        bend(p, lambda z=z: p.box("primer", at(0, 0, -0.10), (s1 - s0, 0.012, 0.16), 0.001, "primer"), lambda v, z=z: on(m + v.x, v.z, z + v.y), 0.36, True)
    c0, c1 = on(m - 0.2, -0.10, z0 + 0.03), on(m + 0.1, -0.12, z1 - 0.03)
    p.pipe("cable", [c0, c0.lerp(c1, 0.4) + Vector((0, -0.05, 0)), c1], 0.013, 0.1, 8)


def crown_lid(p, a, b, seed):
    """Where nobody had been at it for years it was shut, with a slotted plate."""
    m, q = (a + b) / 2, random.Random(seed)
    for z0, z1 in ((-HALF + 0.02, -0.02), (0.02, HALF - 0.02)):
        holes = [moved_(rounded(b - a - 0.30, 0.030, 0.0149, 4), 0, (k - 5) * 0.155) for k in range(11)]
        bend(p, lambda: pierced(p, "crew_slate", at(0, 0, 0.004), rounded(b - a - 0.02, z1 - z0, 0.012, 3), holes, 0.006, 0.001, "crew_slate"), lambda v, z0=z0, z1=z1: on(m + v.x, v.z, (z0 + z1) / 2 + v.y), 0.40, True)
        for s in (a + 0.05, b - 0.05):
            for z in (z0 + 0.06, z1 - 0.06):
                catch(p, frame(s, z), 0, 0, 0.0085, 0.0125, q.choice((0, 9, 50)))


def moved_(line, x, y):
    return [(u + x, v + y) for u, v in line]


def courses(p, seed, s_from, s_to, window, open_=False, side=0, odd=()):
    """The skin itself, in courses of thin panels from the right over the top. Hard where hands and shoulders came, cloth above that, to keep the room
    quiet, and the crown left open. `odd`: what has happened to this bay and to no other, as (what, how far up the vault, which panel along it, ..):
    "paint", another; "gone"; "hung", degrees; "lid" over the crown; "hard", panels where there was cloth; "vent" and "none"; "damp", how high, how far along, turned;
    "says", a mark, how high, how far along."""
    def told(what, a, b):
        return [o for o in odd if o[0] == what and a < o[1] < b]
    q = random.Random(seed)
    mid = LONG / 2 - 0.35
    plan = [(5.24, 6.62, "crew_cream", 3), (6.62, 8.00, "crew_wool", 0), (8.00, 9.75, "crew_cream", 2), (9.75, 11.50, "crew_cream", 3), (11.50, 13.35, "crew_felt", 0), (13.35, 15.20, "crew_felt", 0),
            (15.20, 17.05, "crew_grey", 3), (17.05, 18.90, "crew_grey", 2), (18.90, 20.75, "crew_grey", 3), (20.75, 22.60, "crew_grey", 2), (22.60, mid - 0.70, "crew_wool", 0), (mid - 0.70, mid + 0.70, "spine", 0)]
    top = [(LONG - b, LONG - a, m, n) for a, b, m, n in reversed(plan[:-1])]
    top[0] = (mid + 0.70, *top[0][1:])
    done = []
    for a, b, mat, n in plan + top:
        if b <= s_from + 0.1 or a >= s_to - 0.1:
            continue
        a, b = max(a, s_from), min(b, s_to)
        done.append(b)
        if mat == "spine":
            spine(p, a, b, seed)
            if told("lid", a, b):
                crown_lid(p, a, b, seed)
            continue
        for o in told("hard", a, b):
            mat, n = o[2], o[3]
        if open_ and a < 21.6 < b:  # the one that came down: its battens, and the hull behind it
            bend(p, lambda: p.box("primer", at(0, 0, -0.20), (b - a, HALF * 2, 0.006), 0), lambda v: on((a + b) / 2 + v.x, v.z, v.y), 0.36, True)
            for z in (-1.6, -0.8, 0.0, 0.8, 1.6):
                bend(p, lambda z=z: p.box("primer", at(0, 0, -0.15), (b - a, 0.010, 0.10), 0.001, "primer"), lambda v, z=z: on((a + b) / 2 + v.x, v.z, z + v.y), 0.36, True)
            z = 0.35
            bent(p, mat, a + 0.015, b - 0.015, z, HALF)
            upright(p, a + 0.02, b - 0.02, z)
            continue
        if n == 0:
            for k in range(2):
                wadding(p, mat, a + 0.013, b - 0.013, -HALF + k * HALF, k * HALF, seed + round(a) + k, 5)
            upright(p, a, b, 0.0, 0.030)
            continue
        cuts = [-HALF + 2 * HALF * k / n for k in range(n + 1)]
        if n == 3:
            cuts[1] += q.choice((-0.25, 0.0, 0.2))
        paint, gone, hangs = {o[2]: o[3] for o in told("paint", a, b)}, [o[2] for o in told("gone", a, b)], {o[2]: o[3] for o in told("hung", a, b)}
        for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
            if k in gone:
                hollow(p, a + 0.015, b - 0.015, u, v)
                continue
            if k in hangs:
                hung(p, mat, a + 0.015, b - 0.015, u, v, hangs[k])
                continue
            bent(p, paint.get(k, mat), a + 0.015, b - 0.015, u, v)
            for zz in (u + 0.05, v - 0.05):
                for ss in (a + 0.055, b - 0.055):
                    catch(p, frame(ss, zz), 0, 0, 0.0005, 0.0125, q.choice((0, 0, 4, -5)))
        z_ = q.choice((-1.35, 1.35))
        if told("vent", a, b) or not told("none", a, b) and (a < 9 and side == 0 or 17 < a < 19 or a > LONG - 9):
            how = [*told("vent", a, b), (0, 0, z_, 0.74, 0.52)][0]
            w, e = frame((a + b) / 2, how[2]), how[4] / 2 - 0.028
            louvre(p, w, 0, 0, how[3], how[4], round(how[4] * 21))
            rise = max((w.inverted() @ on((a + b) / 2 + y, 0, how[2])).z for y in (-e, e))
            if rise > 0.0005:  # a tall one is flat and the vault is not: the panel would come up through the dark at both its ends
                p.box("shadow", w @ at(0, 0, rise + 0.0014), (how[3] - 0.050, how[4] - 0.050, 0.001), 0)
    for s in done[:-1]:
        seam(p, s)
        if s > (8 if window else LONG / 2):
            cleats(p, s, seed)
    seam(p, max(s_from, 5.24), 0.05)
    for _, s, z, high, turn, name in [o for o in odd if o[0] == "damp"]:
        soaked(p, s, z, high, turn, name)
    for _, z in [o for o in odd if o[0] == "feed"]:
        supply(p, z, seed)
    return done


def back(p, top, way):
    """Behind it all, dark, so that no crack shows the stars. Kept as it was, hole and all, where the way to the crew's lock goes through."""
    def flat(s0, s1, a, b):
        sheet_of(p, "sun_stop", s0, s1, a, b, -0.30, round((s1 - s0) / 0.6), 0.12)
    if way:
        flat(commons.LINTEL, top, -BAY / 2, BAY / 2)
        flat(0, commons.LINTEL, -BAY / 2, commons.DOOR[0] + 0.1), flat(0, commons.LINTEL, commons.DOOR[1] - 0.1, BAY / 2)
    else:
        flat(0, top, -BAY / 2, BAY / 2)


LEFT = at(-13.56, 0, 0, 90)  # the lining of the left-hand wall, where it has one: x runs forward down the room


def left_wall(p, kind, seed):
    """Where there is no window the left side is lined as the right is."""
    w = LEFT
    lined(p, w, seed, -2.09, 2.09, MID)
    if kind == 0:  # what a crew of forty has to put away: folding tables, spare chairs, and the lid that never shuts
        low_panels(p, w, [-2.06, -0.70, 0.70, 2.06], seed, None, (1,))
        cuts = [-2.06, -1.372, -0.684, 0.004, 0.692, 1.380, 2.06]
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            leaf_door(p, w, a, b, *MID, "crew_grey" if k in (1, 2) else "crew_cream", 16 if k == 4 else 0, 0.006, f"n{k + 29}")
        folded(p, w, 1.04, MID[0] + 0.02, -0.15, 0.50, 0.30, 0.24, "crew_wool", 4, 5)
    elif kind == 2:
        low_panels(p, w, [-2.06, 0.0, 2.06], seed, None, (0,))
        panel(p, w, -2.06, -0.90, *MID, "crew_grey", seed=seed)
        panel(p, w, -0.90, 0.60, *MID, "crew_cream", seed=seed + 1)
        stile(p, w, 0.61, *MID)
        for k, (a, b) in enumerate(((0.62, 1.34), (1.34, 2.06))):
            leaf_door(p, w, a, b, *MID, "crew_cream", 0, 0.006)
    else:
        low_panels(p, w, [-2.06, -1.03, 1.03, 2.06], seed, None, ())
        panel(p, w, -2.06, -0.35, *MID, "crew_cream", seed=seed)
        stile(p, w, -0.34, *MID)
        panel(p, w, -0.33, 1.10, *MID, "crew_cream", seed=seed + 1)
        panel(p, w, 1.10, 2.06, *MID, "crew_grey", seed=seed + 2)
        louvre(p, w, 1.58, 1.82, 0.70, 0.60)
        rail(p, w, -1.90, -0.50, 0.985)
        mark(p, w @ at(0.38, 1.90, 0), "tree2", 0.42, 1.5)
        mark(p, w @ at(-0.02, 1.52, 0), "h_tree", 0.055, 2)
    if kind:  # which bay it is; the first and the last are one piece, and say it on their ends
        mark(p, w @ at(-1.90, 2.24, 0.006), "c9" if kind == 1 else "c2", 0.090)
    # Over that it was cloth once, all of it, against the noise. In one bay it got wet, and they closed most of that with what they had.
    if kind == 0:
        upper_pads(p, w, [-2.06, -1.03, 0.0, 1.03, 2.06], seed, ("crew_wool",))
    elif kind == 1:
        panel(p, w, -2.06, -0.62, *HIGH, "crew_cream", seed=seed + 5)
        panel(p, w, -0.62, 1.03, *HIGH, "crew_grey", seed=seed + 6)
        upper_pads(p, w, [1.03, 2.06], seed, ("crew_felt",))
        stile(p, w, 1.03, HIGH[0], HIGH[1], 0.014, 0.006)
    else:
        upper_pads(p, w, [-2.06, -1.03, 0.0], seed, ("crew_felt", "crew_wool"))
        panel(p, w, 0.0, 2.06, *HIGH, "crew_cream", seed=seed + 5)


# What a hundred years did to each bay. How far up the vault: 5.2 to 8 is over the gallery's wall, 11.5 to 15.2 cloth, 15.2 to 22.6 the pale panels,
# 24.4 the crown, and from there down the other side to the glass at 35.4. Panels are counted from forward.
BAYS_OWN = {
    "ShellSolid": [("paint", 43.5, 1, "crew_slate"), ("vent", 43.5, 1.32, 0.74, 0.30), ("none", 42.1, 0), ("paint", 38.8, 0, "crew_grey"), ("damp", 40.3, 0.9, 1.3, 30, "damp2"), ("paint", 16.1, 2, "crew_cream")],
    "ShellSolidB": [("hard", 42.1, "crew_cream", 3), ("paint", 42.1, 2, "primer"), ("none", 42.1, 0), ("paint", 43.5, 0, "crew_grey"), ("paint", 43.5, 1, "crew_grey"), ("none", 43.5, 0), ("vent", 40.5, 1.05, 0.52, 0.74), ("hard", 38.8, "crew_grey", 2), ("paint", 38.8, 1, "crew_slate"), ("none", 38.8, 0), ("hard", 37.0, "crew_grey", 3), ("none", 37.0, 0), ("paint", 29.6, 1, "crew_cream"), ("none", 18, 0), ("damp", 36.4, -0.8, 1.5, 70, "damp1")],
    "ShellDoor": [("hard", 42.1, "crew_grey", 2), ("none", 42.1, 0), ("none", 43.5, 0), ("paint", 40.5, 1, "crew_slate"), ("none", 40.5, 0), ("vent", 38.8, 0.62, 0.52, 0.52), ("hard", 35.1, "crew_grey", 2), ("paint", 27.8, 0, "crew_cream"), ("damp", 40.1, -1.1, 1.2, 200, "damp2")],
    "ShellOpen": [("paint", 9, 1, "crew_grey"), ("none", 18, 0), ("damp", 27.6, -0.9, 1.5, 8, "damp1"), ("feed", -1.4)],
    "ShellWindow": [("lid", 24.4), ("paint", 28.2, 1, "crew_cream"), ("vent", 18, -1.1, 0.52, 0.74), ("damp", 16.4, 0.7, 1.2, 90, "damp2"), ("hard", 12.4, "crew_grey", 3), ("hard", 6.0, "crew_grey", 2), ("feed", -1.62)],
    "ShellWindowB": [("hung", 19.8, 1, 50), ("hard", 14.2, "crew_cream", 3), ("paint", 14.2, 0, "crew_grey"), ("paint", 8.8, 0, "crew_grey"), ("none", 18, 0), ("vent", 26.6, 0.4, 0.74, 0.30), ("damp", 31.0, -1.2, 1.0, 200, "damp2"), ("feed", -1.45)],
    "ShellWindowC": [("hard", 12.4, "crew_cream", 2), ("hard", 14.2, "crew_grey", 3), ("gone", 14.2, 2), ("hard", 7.2, "crew_slate", 2), ("hard", 23.1, "crew_grey", 2), ("paint", 16.1, 0, "primer"), ("vent", 21.6, 1.2, 0.52, 0.52), ("none", 18, 0), ("damp", 26.6, 0.6, 1.9, 60, "damp1"), ("feed", -0.28)],
    "ShellWindowD": [("gone", 26.9, 0), ("paint", 30.6, 2, "crew_cream"), ("paint", 30.6, 1, "crew_cream"), ("hard", 14.2, "crew_slate", 2), ("paint", 14.2, 1, "crew_cream"), ("paint", 10.6, 2, "primer"), ("damp", 19.6, 1.3, 1.4, 150, "damp2"), ("feed", 1.52)],
    "ShellWindowE": [("lid", 24.4), ("hard", 12.4, "crew_grey", 2), ("paint", 12.4, 0, "crew_cream"), ("hard", 14.2, "crew_grey", 3), ("vent", 14.2, 0.3, 0.52, 0.52), ("paint", 8.8, 1, "crew_slate"), ("hard", 25.6, "crew_cream", 2), ("none", 18, 0), ("vent", 16.2, -0.7, 0.74, 0.52), ("paint", 21.6, 1, "crew_slate"), ("damp", 29.3, -0.2, 1.7, 0, "damp1"), ("feed", 0.66)],
}


def top_shut(p):
    """Over the head of the window, from the back of the panels out to the skin: or the sun slips in above the frame, and draws a line on the floor."""
    p.box("sun_stop", frame(HEAD - 0.02, 0, -0.165), (BAY, 0.012, 0.300), 0)


def shell_of(name, seed, windowed=False, way=False, left=0, open_=False, odd=()):
    p = Raw(name)
    top = HEAD if windowed else LONG
    back(p, top, way)
    if windowed:
        courses(p, seed, 5.24, HEAD - 0.05, True, open_, odd=odd)
        seam(p, HEAD - 0.03, 0.07)
        top_shut(p)
    else:
        courses(p, seed, 5.24, LONG - 3.80, False, open_, odd=odd)
        left_wall(p, left, seed)
    return p.done()


# --- the feet of the ribs between the windows ------------------------------------------------------------------

# On which flank of each rib what warms the windows comes up, fore or aft; and on which the number of a bay stands: which bay, how high, how far out, turned.
FEEDS = {2: 1, 3: 1, 4: -1, 5: 1, 6: -1, 7: 1, 8: -1}
SAYS = {2: [(1, 3, 1.93, 0.64, 0)], 4: [(-1, 4, 1.99, 0.62, 0), (1, 5, 1.86, 0.52, -1.0)], 5: [(-1, 0, 1.9, 0.52, 0)], 6: [(-1, 6, 2.0, 0.64, 1.2)], 7: [(-1, 7, 1.88, 0.52, -1.5)], 8: [(-1, 8, 2.0, 0.64, 0)]}


def flank(side, u, d, lift=0.0, turn=0.0):
    """A place on the flank of a rib where it comes down between two windows: u up from the floor, d in from the skin; x runs level, y up, z off the plate."""
    tall, out = (on(LONG - u - 0.05) - on(LONG - u + 0.05)).normalized(), Vector((0, 0, side))
    m = Matrix((tall.cross(out), tall, out)).transposed().to_4x4()
    m.translation = on(LONG - u, d, side * (0.146 + lift))
    return m @ at(0, 0, 0, 0, 0, turn)


def foot(k):
    """What is screwed to the foot of rib k, where one stands beside it at a window. The covers' bolts. A conduit out of the floor, into a box as high as a chest, and on
    up to the first hole in the web: it feeds the wire that keeps the glass clear, by a tail that goes in through the cover. The number of the bay. And up both edges
    the dogs that hold the window's frame to the rib's foot: the frame was put in from outside, and these are what it was pulled home by."""
    p, q = Raw(f"ShellFoot{k}"), random.Random(k * 7 + 2)
    for side in (-1, 1):
        for a, b in ((0.16, 1.18), (1.20, 2.24)):  # as quarters.rib has its covers
            for u in (a + 0.05, b - 0.05):
                for d in (0.245, 0.516, 0.787):
                    p.lathe("steel" if q.random() < 0.85 else "crew_bronze", flank(side, u, d) @ at(0, 0, 0, 0, FACE) @ at(0, 0, 0, q.uniform(0, 60)), [(0.0190, 0.0020), (0.0124, 0.0060), (0.0114, 0.0145), (0, 0.0145)], 6)
        if (k, side) in ((2, -1), (8, 1)):
            continue  # there is a wall beside that one
        for j in range(7):
            u = 0.95 + j * 1.42 + q.uniform(-0.05, 0.05)
            if q.random() < 0.06:
                continue
            w = frame(LONG - u, side * 0.372, 0.165, q.choice((0, 0, 0, 0, 5, -7)))
            p.box("alu", w @ at(0, 0, 0.0042), (0.112, 0.046, 0.0080), 0, "alu")
            p.box("alu", w @ at(side * 0.044, 0, -0.0205), (0.022, 0.046, 0.0415), 0, "alu")
            p.lathe("steel", w @ at(-side * 0.020, 0, 0.0080, 0, FACE), [(0.0135, 0.0), (0.0125, 0.0100), (0, 0.0100)], 6)
    side = FEEDS[k]
    high, d = (1.62, 1.50, 1.56, 1.70, 1.44, 1.60, 1.52)[k - 2], 0.405
    r = 0.0115
    p.pipe("alu", [on(LONG - u, d, side * (0.146 + r + 0.002)) for u in (0.10, high - 0.11)], r, 0.05, 7)
    up_ = [(high + 0.11, d, 0.0135), (2.20, d, 0.0135), (2.34, d, 0.0075), (4.20, d, 0.0075), (4.45, 0.50, 0.0075), (4.66, 0.52, 0.0075), (4.80, 0.52, -0.075)]
    p.pipe("alu", [on(LONG - u, e, side * (0.146 + lift)) for u, e, lift in up_], r, 0.06, 7)
    for u in (0.34, 0.92, high + 0.30, 2.95, 4.05):
        saddle(p, flank(side, u, d, 0, 90), 0, 0, r, 0.0135 if u < 2.24 else 0.0075)
    w = flank(side, high, d)
    small_box(p, w, 0.156, 0.216, 0.068, k)
    for y, turn in ((0.108, 0), (-0.108, 180)):
        p.lathe("steel", w @ at(0, y, 0.0140, 0, 0, turn), [(0.0195, 0.0), (0.0195, 0.011), (0.0150, 0.013), (0.0150, 0.024)], 8)
    e = 0.050 * side
    p.lathe("steel", w @ at(e, -0.108, 0.036, 0, 0, 180), [(0.0155, 0.0), (0.0155, 0.010), (0.0110, 0.012), (0.0110, 0.022)], 8)
    far = 0.62
    tail = [w @ Vector((e, -0.12, 0.036)), w @ Vector((e, -0.19, 0.036)), w @ Vector(((far - d) * side * 0.75, -0.235, 0.042)), w @ Vector(((far - d) * side, -0.170, 0.030)), w @ Vector(((far - d) * side, -0.165, 0.0))]
    p.pipe("cable", tail, 0.0080, 0.035, 7)
    p.lathe("rubber", w @ at((far - d) * side, -0.165, 0.0005, 0, FACE), [(0.0200, 0.0), (0.0185, 0.0060), (0.0100, 0.0110), (0.0080, 0.0110)], 10)
    p.box("shadow", w @ at(0, 0.030, 0.0683), (0.092, 0.040, 0.0006), 0)
    p.box("alu", w @ at(0, 0.030, 0.0689), (0.088, 0.036, 0.0010), 0, "alu")  # a plate, worn blank
    for side, bay, u, e, turn in SAYS.get(k, ()):
        w = flank(side, u, e, 0.0, turn)
        if bay:
            p.box("alu", w @ at(0, 0, 0.0022), (0.300, 0.176, 0.0036), 0.001, "alu")
            mark(p, w @ at(0, 0, 0.0041), f"bay{bay}", 0.112)
        for i, (x, y) in enumerate(((-0.135, -0.073), (0.135, -0.073), (-0.135, 0.073), (0.135, 0.073))):
            if bay and (k, i) != (7, 3):
                p.lathe("steel", w @ at(x, y, 0.0040, 0, FACE), [(0.0070, 0.0), (0.0050, 0.0026), (0, 0.0030)], 7)
            else:  # the plate has gone, or a rivet of it: where one was there is a hole
                c = flank(side, u, e, 0.0, turn) @ at(x, y, 0.0042 if bay else 0.0004, 0, FACE)
                p.lathe("shadow", c, [(0.0048, 0.0003), (0, 0.0003)], 7)
    return p.done()


# --- what they sat round ----------------------------------------------------------------------

def halo():
    """The light the room was built round: two great rings, each bent up in twelve lengths, a sleeve at every joint, hung on rods."""
    p = Raw("Halo")
    for j, (r, y, tilt) in enumerate(((4.6, 0.0, 5), (3.1, -1.3, -7))):
        w = at(0, y, 0, 0, tilt, tilt * 0.6)
        body = [(-0.100, -0.075), (-0.108, -0.066), (-0.108, 0.050), (-0.080, 0.080), (0.080, 0.080), (0.108, 0.050), (0.108, -0.066), (0.100, -0.075), (0.086, -0.075), (0.080, -0.045), (-0.080, -0.045), (-0.086, -0.075)]
        n = 84
        ring = [[w @ Vector(((r + u) * math.cos(math.tau * k / n), v, (r + u) * math.sin(math.tau * k / n))) for u, v in body] for k in range(n + 1)]
        skin(p, "alu", ring[:-1] + [ring[0]], ends=False)
        for k in range(12):  # each length of the lamp by itself; two of them are dead
            a0, a1 = math.tau * k / 12 + 0.030, math.tau * (k + 1) / 12 - 0.030
            rows = [[w @ Vector(((r + u) * math.cos(a0 + (a1 - a0) * i / 7), v, (r + u) * math.sin(a0 + (a1 - a0) * i / 7))) for u, v in ((-0.078, -0.060), (0.078, -0.060), (0.078, -0.052), (-0.078, -0.052))] for i in range(8)]
            skin(p, "strip" if (j, k) not in ((0, 4), (1, 9)) else "strip_dead", rows)
            c = w @ at(r * math.cos(math.tau * k / 12), 0, r * math.sin(math.tau * k / 12), -360 * k / 12 + 90)
            loft(p, "crew_slate", c @ at(-0.055, 0, 0, 90), [(0.236, 0.176, 0.012, 0.0), (0.236, 0.176, 0.012, 0.110)], n=2)
        for a in range(3):
            m = w @ at(0, 0, 0, a * 120 + tilt * 6) @ Vector((r, 0.085, 0))
            top = Vector((m.x * 0.5, 4.50, m.z * 0.5))
            p.tube("steel", m, top, 0.009, 8)
            way = (top - m).normalized()
            p.lathe("steel", aim(m, m + way) @ at(0, 0.25, 0), [(0.009, -0.16), (0.020, -0.14), (0.020, 0.14), (0.009, 0.16)], 8)
            p.lathe("crew_slate", aim(m, m + way) @ at(0, -0.48, 0), [(0.045, -0.02), (0.045, 0.03), (0.020, 0.06), (0.009, 0.07)], 12)
            if a == 0:
                side = way.cross(Vector((0, 0, 1))).normalized() * 0.022
                p.pipe("cable", [m + side, m + way * 1.2 + side, m + way * 2.6 + side * 1.4, top + side], 0.007, 0.05, 6)
            p.lathe("crew_slate", at(top.x, top.y, top.z), [(0.0, -0.05), (0.030, -0.05), (0.070, -0.02), (0.070, 0.10)], 14)
    return p.done()


SOIL = ((0.0, 0.62), (0.7, 0.58), (1.8, 0.47), (2.76, 0.40))  # how high it lies, out from the middle: commons.tree


def soil(r):
    for (a, h), (b, k) in zip(SOIL, SOIL[1:]):
        if r <= b:
            return h + (k - h) * (r - a) / (b - a)
    return SOIL[-1][1]


class Grown(Raw):
    """The tree as commons.py grows it, but for its stem and the sticks that stood for roots: those are drawn below."""

    def __init__(self, name):
        super().__init__(name)
        self.stem, self.limbs = [], []

    def pipe(self, mat, *more, **named):
        if mat != "bark":
            super().pipe(mat, *more, **named)

    def lathe(self, mat, where, profile, *more, **named):
        if mat == "bark" and len(self.stem) < 4:
            self.stem.append((where @ Vector((0, profile[0][1] + profile[0][0] * 0.2, 0)), where @ Vector((0, profile[-1][1] - profile[-1][0] * 0.2, 0)), profile[0][0], profile[-1][0]))
            Grown.last = self
            return
        if mat == "bark" and profile[0][0] > 0.028:  # a limb: it is grown on to what bears it, below
            (r0, y0), (r1, y1) = profile[0], profile[-1]
            self.limbs.append([[where @ Vector((r * math.cos(math.tau * i / 12), y, r * math.sin(math.tau * i / 12))) for i in range(12)] for r, y in ((r0 * 0.9, y0 + r0 * 0.1), (r0 + (r1 - r0) * 0.3, y0 + (y1 - y0) * 0.3), (r0 + (r1 - r0) * 0.7, y0 + (y1 - y0) * 0.7), (r1, y1))])
            return
        super().lathe(mat, where, profile, *more, **named)


ROOTS = [(0.15, 0.30, 0.100, 2.2), (1.05, 0.19, 0.074, 1.5), (1.72, 0.34, 0.112, 2.3), (2.75, 0.22, 0.080, 1.7), (3.55, 0.31, 0.104, 2.1), (4.30, 0.17, 0.066, 1.4), (5.20, 0.33, 0.108, 2.3)]  # which way, how far the stem swells out to it, how thick, how far it runs


def stem_and_roots(p, stem, limbs):
    """A stem that swells to its roots; and roots that come out of it, lie half in the soil, fork, wander, and go under."""
    q, push = random.Random(23), Vector((3.1, 7.7, 1.9))
    pts = [stem[0][0], *(s[1] for s in stem)]
    thick = [stem[0][2], *(s[3] for s in stem)]
    line = [(pts[0] + (pts[0] - pts[1]) * 0.35, thick[0])]
    for k in range(4):
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, 4)]
        n = 9 if k == 0 else 6
        for j in range(n):
            t = j / n
            line.append((0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3), thick[k] + (thick[k + 1] - thick[k]) * t))
    line.append((pts[4] + (pts[4] - pts[3]).normalized() * 0.03, thick[4]))
    sides, rings = 44, []
    for c, r in line:
        high = max(0.0, c.y - 0.46)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            out = r * (1 + 0.13 * noise.noise(Vector((math.cos(a) * 1.7, c.y * 0.9, math.sin(a) * 1.7)) + push) + 0.05 * noise.noise(Vector((math.cos(a) * 6, c.y * 1.6, math.sin(a) * 6)) + push))
            for way, far, wide, _ in ROOTS:  # a swelling runs down to each, and slackens upwards
                off = (a - way - 0.16 * high + math.pi) % math.tau - math.pi
                out += 0.8 * far * math.exp(-high / (0.24 + 0.55 * far)) * math.exp(-(off * (0.30 + far * 0.35) / (wide * 1.05)) ** 2)
            ring.append(Vector((c.x + out * math.cos(a), c.y, c.z + out * math.sin(a))))
        rings.append(ring)
    tubes = [rings, *limbs]

    def root(at_, way, r, long, deep, dips):
        path, c, turn, n = [], Vector(at_), way, max(5, round(long / 0.085))
        came, stood = 0.0, at_[1] - soil(math.hypot(at_[0], at_[2]))
        bias = q.uniform(-0.05, 0.05)
        for k in range(n + 1):
            t = k / n
            path.append((c.copy(), r * (1 - t) ** 0.85 * ((1 + 0.55 * math.exp(-came / 0.30)) if deep == 0 else 0.5 if k == 0 else 1) + 0.004))
            turn += bias + q.gauss(0, 0.13)
            c = c + Vector((math.cos(turn), 0, math.sin(turn))) * long / n
            came += long / n
            far = math.hypot(c.x, c.z)
            if far > 2.60:  # it met the wall of its bed, and went along that
                c.x, c.z = c.x * 2.60 / far, c.z * 2.60 / far
                turn += 0.5 * (1 if math.sin(math.atan2(c.z, c.x) - turn) < 0 else -1)
            now = r * (1 - t) ** 0.85
            lies = soil(far) + now * (0.30 - 0.75 * t) + dips * 0.45 * r * math.sin(came * 6.5 + way * 5) * min(1, came * 1.5) - 0.06 * max(0.0, t - 0.68) / 0.32
            c.y = lies + (stood * math.exp(-(came / 0.34) ** 1.3) if deep == 0 else 0)
        rows = []
        for k, (c, w) in enumerate(path):
            fore = (path[min(k + 1, n)][0] - path[max(k - 1, 0)][0]).normalized()
            across = Vector((0, 1, 0)).cross(fore).normalized()
            over = fore.cross(across)
            m = 10 if deep == 0 else 7
            rows.append([c + across * math.cos(math.tau * i / m) * w * (1.08 + 0.16 * noise.noise(c * 5 + Vector((i, 0, 0)))) + over * math.sin(math.tau * i / m) * w * (0.92 + 0.22 * noise.noise(c * 6 + Vector((0, i, 0)))) for i in range(m)])
        tubes.append(rows)
        if deep < 2:
            for _ in range(q.randint(1, 2) if deep == 0 else q.randint(0, 1)):
                k = q.randint(max(2, round(n * 0.28)), round(n * 0.72))
                fore = path[k][0] - path[k - 1][0]
                root(path[k][0] - Vector((0, path[k][1] * 0.15, 0)), math.atan2(fore.z, fore.x) + q.choice((-1, 1)) * q.uniform(0.35, 0.70), path[k][1] * q.uniform(0.55, 0.80), long * q.uniform(0.32, 0.55), deep + 1, dips)
    foot = line[1][0]
    for way, far, wide, long in ROOTS:
        root((foot.x + 0.13 * math.cos(way), 0.66 + wide * 1.9, foot.z + 0.13 * math.sin(way)), way, wide, long, 0, q.uniform(0.4, 1.0))
    grown_together(p, "bark", tubes)


def grown_together(p, mat, tubes, grain=0.015, keep=0.075):
    """Closed tubes that run into each other, made one skin, with the crotch between any two of them filled as wood fills it."""
    bm = bmesh.new()
    for rings in tubes:
        rows = [[bm.verts.new(v) for v in ring] for ring in rings]
        n = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(rows[0]), bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("grown")
    bm.to_mesh(me), bm.free()
    ob = bpy.data.objects.new("grown", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("one", "REMESH")
    m.mode, m.voxel_size = "VOXEL", grain
    m = ob.modifiers.new("soft", "SMOOTH")
    m.factor, m.iterations = 0.5, 9
    m = ob.modifiers.new("less", "DECIMATE")
    m.ratio = keep
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = got.to_mesh()
    slot, now = p._slot(mat), [p.bm.verts.new(v.co) for v in out.vertices]
    for f in out.polygons:
        # What is under the soil nobody will ever see.
        if all(out.vertices[i].co.y < soil(math.hypot(out.vertices[i].co.x, out.vertices[i].co.z)) - 0.03 for i in f.vertices):
            continue
        ring = [now[i] for i in f.vertices]
        if p.bm.faces.get(ring):  # thinning leaves a flap or two folded shut
            continue
        g = p.bm.faces.new(ring)
        g.material_index, g.smooth = slot, True
        p.inward.append((g, g.calc_center_median() + f.normal))
    for v in now:
        if not v.link_faces:
            p.bm.verts.remove(v)
    print("grown together:", len(out.polygons), flush=True)
    got.to_mesh_clear()
    bpy.data.objects.remove(ob)


def bed():
    """The garden: a round bed in a rim wide enough to sit on, and the tree they kept, long dead."""
    was, commons.Piece, now = commons.Piece, Grown, {}
    commons.rnd.seed(11)  # the tree that was always there, which grew after the furniture did
    commons.furniture()
    ob = commons.tree()
    commons.Piece = was
    for n in ("Planter", "Bench", "Counter"):
        bpy.data.objects.remove(bpy.data.objects[n])
    names = [m.name for m in ob.data.materials]  # the tree and its soil stay as they grew; the rim is made anew
    keep = [f.index for f in ob.data.polygons if names[f.material_index] in ("bark", "soil")]
    verts, faces = [v.co.copy() for v in ob.data.vertices], [(tuple(ob.data.polygons[i].vertices), names[ob.data.polygons[i].material_index]) for i in keep]
    bpy.data.objects.remove(ob)
    p, back_ = Raw("Garden"), shapes.TO_BLENDER.inverted()
    for vs, mat in faces:
        for i in vs:
            if i not in now:
                now[i] = p.bm.verts.new(back_ @ verts[i])
        f = p.bm.faces.new([now[i] for i in vs])
        f.material_index, f.smooth = p._slot(mat), True
    stem_and_roots(p, Grown.last.stem, Grown.last.limbs)
    n = 72

    def ring(mat, line, a0=0.0, a1=math.tau, m=n):
        whole = a1 - a0 > 6.28
        k_ = m if whole else max(2, round(m * (a1 - a0) / math.tau))
        rows = [[Vector((r * math.cos(a0 + (a1 - a0) * k / k_), y, r * math.sin(a0 + (a1 - a0) * k / k_))) for r, y in line] for k in range(k_ + 1)]
        skin(p, mat, rows if not whole else rows[:-1] + [rows[0]], ends=not whole)
    # The wall of the bed, with a rolled rim; the seat round it on brackets; and a foot in shadow with a lamp in it.
    ring("crew_slate", [(2.760, 0.36), (2.760, 0.618), (2.772, 0.630), (2.930, 0.630), (2.942, 0.618), (2.942, 0.430), (2.926, 0.430), (2.926, 0.612), (2.776, 0.612), (2.776, 0.36)])
    ring("rubber", [(2.900, 0.0), (3.020, 0.0), (3.020, 0.110), (2.900, 0.110)])
    ring("strip", [(3.420, 0.338), (3.500, 0.338), (3.500, 0.344), (3.420, 0.344)], m=72)
    ring("alu", [(3.400, 0.334), (3.412, 0.334), (3.412, 0.350), (3.508, 0.350), (3.508, 0.334), (3.520, 0.334), (3.520, 0.362), (3.400, 0.362)])
    ring("crew_grey", [(2.940, 0.402), (3.640, 0.402), (3.662, 0.390), (3.662, 0.330), (3.674, 0.330), (3.674, 0.396), (3.648, 0.414), (2.940, 0.414)])
    for k in range(12):
        a0, a1 = math.tau * k / 12 + 0.004, math.tau * (k + 1) / 12 - 0.004
        ring("crew_cream" if k != 7 else "crew_grey", [(3.010, 0.112), (3.022, 0.112), (3.022, 0.398), (3.010, 0.398)], a0, a1)
        for a in (a0 + 0.03, (a0 + a1) / 2, a1 - 0.03):
            for y in (0.15, 0.36):
                p.lathe("steel", at(3.022 * math.cos(a), y, 3.022 * math.sin(a), 90 - math.degrees(a), FACE), [(0.0125, 0.0), (0.0095, 0.0024), (0, 0.0018)], 8)
        a = math.tau * (k + 0.5) / 12
        w = at(0, 0, 0, -math.degrees(a))
        pierced(p, "crew_slate", w, [(3.020, 0.10), (3.120, 0.10), (3.630, 0.335), (3.630, 0.402), (3.020, 0.402)], [[(3.12 + 0.05 * math.cos(t), 0.29 + 0.05 * math.sin(t)) for t in [math.tau * i / 14 for i in range(14)]]], 0.010, 0.002, "crew_slate")
        ring("steel", [(3.655, 0.3985), (3.678, 0.3985), (3.678, 0.4005), (3.655, 0.4005)], a - 0.02, a + 0.02)
    # Pads to sit on, each on its own length of the ring, and one place where somebody took theirs away.
    slot, pipe = p._slot("crew_moss"), "strap"
    for k in range(6):
        a0, a1 = k * math.tau / 6 + 0.3 - 0.485, k * math.tau / 6 + 0.3 + 0.485
        if k == 2:
            for a in (a0 + 0.2, a1 - 0.25):
                c = Vector((3.32 * math.cos(a), 0.416, 3.32 * math.sin(a)))
                p.pipe("strap", [c, c + Vector((0.05, 0.004, 0.03)), c + Vector((0.09, 0.010, -0.02))], 0.004, 0.01, 5)
            continue
        # Close together by the seams and the edges, where it turns; wide apart over the middle.
        us = [(t + (1 - math.cos(math.pi * i / 26)) / 2) / 3 for t in range(3) for i in range(26)] + [1.0]
        vv = [(1 - math.cos(math.pi * j / 16)) / 2 for j in range(17)]
        nu, nv = len(us) - 1, len(vv) - 1

        def spot(i, j, k=k, a0=a0, a1=a1):
            u, v = us[i], vv[j]
            a, r = a0 + (a1 - a0) * u, 2.985 + 0.640 * v
            seam_ = min(abs(u - 1 / 3), abs(u - 2 / 3)) * 3.2  # sewn across in two places, metres from the nearer
            edge = min(min(u, 1 - u) * 3.2, min(v, 1 - v) * 0.64)
            t_ = min(1.0, edge / 0.055)
            rim = math.sqrt(1 - (1 - t_) ** 2) * (1 - 0.34 * math.exp(-(seam_ / 0.030) ** 2))
            # Cloth that has been sat on goes slack: it is drawn into small folds at every seam, and they die out over a hand's breadth.
            pull = math.exp(-seam_ / 0.10) * math.sin(v * 41 + 3 * math.sin(v * 9 + k)) + 0.8 * math.exp(-edge / 0.07) * math.sin((u * 3.2 * 27 if edge == min(v, 1 - v) * 0.64 else v * 30) + 2 * math.sin(u * 23 + k))
            sat = 0.34 * math.exp(-(((u * 3 + k * 0.37) % 1.0 - 0.5) / 0.26) ** 2 - ((v - 0.55) / 0.34) ** 2)
            n_ = noise.noise(Vector((r * math.cos(a) * 7, r * math.sin(a) * 7, k))) * 0.006 + pull * 0.0042 + noise.noise(Vector((u * 31, v * 7, k + 5))) * 0.004
            return Vector((r * math.cos(a), 0.436 + 0.080 * rim * (1 - sat) + n_ * rim, r * math.sin(a)))
        vs = [[p.bm.verts.new(spot(i, j)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
                f.material_index, f.smooth = slot, True
                p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
        ring("crew_moss", [(2.985, 0.414), (3.625, 0.414), (3.629, 0.420), (3.629, 0.436), (2.981, 0.436), (2.981, 0.420)], a0, a1)
        for r in (2.983, 3.627):
            p.pipe(pipe, [Vector((r * math.cos(a0 + (a1 - a0) * i / 24), 0.437, r * math.sin(a0 + (a1 - a0) * i / 24))) for i in range(25)], 0.004, 0, 5)
    return p.done()


def fallen():
    """The panel of the ceiling that let go, on its face, as they land: a thin sheet with folded ribs on its back, what is left of its wadding between
    them, and two of its corners wrung up off the floor."""
    p, q = Raw("FallenPanel"), random.Random(41)
    lie = at(0, 0, 0, 24)

    def to(v, drop=0.0):
        far = max(0.0, v.x - 0.45)  # it came down on this end, and that is creased
        return lie @ Vector((v.x, -v.z + 0.115 * v.x * v.y + 0.20 * far * far + drop, v.y))
    low = min(to(Vector((x / 10, y / 10, 0.003))).y for x in range(-12, 13) for y in range(-9, 10))

    def draw():
        pierced(p, "crew_cream", at(0, 0, 0), rounded(2.44, 1.83, 0.016, 3), [], 0.006, 0.0015, "crew_cream")
        for y in (-0.62, 0.0, 0.62):  # ribs, folded of the same sheet
            p.box("primer", at(0, y, -0.027), (2.30, 0.034, 0.048), 0.003, "primer")
            for x in (-0.95, -0.35, 0.25, 0.85):
                p.lathe("steel", at(x, y, -0.050, 0, -FACE), [(0.0085, 0.0), (0.0085, 0.003), (0, 0.0045)], 10)
        for x in (-1.21, 1.21):
            p.box("alu", at(x, 0, -0.016), (0.010, 1.80, 0.030), 0.001, "alu")
        for y in (-0.905, 0.905):
            p.box("alu", at(0, y, -0.016), (2.42, 0.010, 0.030), 0.001, "alu")
        for j, y in enumerate((-0.76, -0.31, 0.31, 0.76)):  # the wadding that stayed, torn off short
            high, x = (0.25 if j in (0, 3) else 0.56), -1.18
            for long in ((0.55, 0.62), (0.55, 0.60, 0.42), (0.55, 0.30), (0.55, 0.60, 0.58))[j]:
                wide = high * q.uniform(0.90, 0.98)
                p.box("crew_felt" if j != 2 else "lagging", at(x + long / 2, y + q.uniform(-0.01, 0.01), -0.020 - q.uniform(0.0, 0.006), 0, 0, q.uniform(-1.6, 1.6)), (long - 0.012, wide, 0.030), 0.011, "crew_felt")
                x += long
            for u in (-0.90, -0.05):
                p.box("strap", at(u, y, -0.040), (0.026, high + 0.03, 0.003), 0.001, "strap")
    bend(p, draw, lambda v: to(v, 0.001 - low), 0.14)
    for u in (-1, 1):  # the catches it hung by, sprung
        for v in (-0.80, 0.0, 0.80):
            c = to(Vector((u * 1.17, v, -0.004)), 0.001 - low)
            p.lathe("steel", Matrix.Translation(c) @ lie.to_3x3().to_4x4(), [(0.017, 0.0), (0.017, 0.012), (0.009, 0.016), (0.009, 0.030), (0, 0.032)], 10)
    c = to(Vector((0.80, -0.30, -0.0015)), 0.001 - low)
    mark(p, Matrix.Translation(c) @ lie @ up(0, 0.004, 0, 0), "tag7", 0.032)
    for k in range(34):  # wadding, gone to crumbs, thick by the side it came down on
        a, r, s = q.uniform(0, math.tau), abs(q.gauss(0, 0.62)), q.uniform(0.015, 0.060) * (1.8 if k < 5 else 1)
        n, w = q.randint(6, 9), at(0.55 + r * math.cos(a) * 1.4, 0, 0.55 + r * math.sin(a), q.uniform(0, 360))
        rag = [q.uniform(0.6, 1.1) for _ in range(n)]
        rows = [[w @ Vector((s * g * rag[i] * math.cos(i * math.tau / n), y * s, s * g * rag[i] * math.sin(i * math.tau / n) * 0.8)) for i in range(n)] for g, y in ((0.8, 0.0), (1.0, 0.22), (0.86, 0.46), (0.4, 0.62))]
        skin(p, "crew_felt" if q.random() < 0.6 else "lagging", rows)
    return p.done()


def hanging():
    """What the panel covered: a branch of the trunk that brings the air, its soft end slipped off, and cable that has come out of its clips."""
    p, q = Raw("Hanging"), random.Random(43)
    p.lathe("crew_grey", at(-0.55, 0.06, 0.0, 0, 90), [(0.115, -1.36), (0.115, 1.40)], 22)
    for z in (-0.9, -0.1, 0.8):
        p.lathe("alu", at(-0.55, 0.06, z, 0, 90), [(0.115, -0.022), (0.123, -0.020), (0.123, 0.020), (0.115, 0.022)], 22)
    p.lathe("alu", at(-0.55, -0.085, 0.42), [(0.078, 0.0), (0.078, 0.10)], 20)  # the stub it slipped off
    line = curve([Vector(v) for v in ((0.70, 0.14, -1.36), (0.62, 0.04, -1.02), (0.40, -0.16, -0.70), (0.05, -0.34, -0.20), (-0.12, -0.62, 0.16), (-0.16, -1.02, 0.30))], 0.030)
    rings = []
    for k, c in enumerate(line):  # soft duct, wire in cloth
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        a = way.cross(Vector((0.3, 0.2, 1))).normalized()
        b, r = way.cross(a), 0.080 + (0.007 if k % 2 else 0.0)
        rings.append([c + (a * math.cos(t * math.tau / 18) + b * math.sin(t * math.tau / 18)) * r for t in range(18)])
    skin(p, "cloth", rings, ends=False)
    skin(p, "shadow", [[c + (v - c) * 0.93 for v in r] for r, c in zip(rings[-6:], line[-6:])][::-1], ends=False)
    p.bm.faces.new([p.bm.verts.new(line[-6] + (v - line[-6]) * 0.93) for v in rings[-6]]).material_index = p._slot("shadow")
    pts = [Vector((-0.10 + 0.05 * math.sin(k), 0.10 - 1.20 * 4 * t * (1 - t) * (0.8 + 0.2 * t), -1.36 + 2.76 * t)) for k, t in enumerate([i / 9 for i in range(10)])]
    fit.loom(p, pts, 7, 5, 0.020, (0.005, 0.010), ("cable", "cable", "cable_pale", "cable"), 0.42, 0.0, 7, 0.08)
    for x, z, d, r in ((0.30, 0.55, 1.75, 0.008), (0.18, 0.30, 0.95, 0.006), (0.38, 0.80, 0.60, 0.008), (0.02, 0.62, 2.20, 0.006)):  # these parted
        a = Vector((x, 0.16, z))
        line = curve([a, a + Vector((0.03, -d * 0.3, 0.02)), a + Vector((q.uniform(-0.10, 0.10), -d * 0.75, q.uniform(-0.08, 0.08))), a + Vector((q.uniform(-0.2, 0.2), -d, q.uniform(-0.15, 0.15)))], 0.06)
        p.pipe("cable", line, r, 0, 7)
        way = (line[-1] - line[-2]).normalized()
        for _ in range(5):
            p.tube("copper", line[-1] - way * 0.01, line[-1] + (way + Vector((q.uniform(-0.4, 0.4), q.uniform(-0.3, 0.1), q.uniform(-0.4, 0.4)))) * 0.030, 0.0012, 4)
    return p.done()


def litter():
    """Leaves gone to paper, over the bed and the floor about it: thick where they fell, blown thin further off."""
    p, q = Raw("Litter"), random.Random(31)
    for k in range(900):
        a, r = q.uniform(0, math.tau), 1.0 + abs(q.gauss(0, 2.4))
        y = 0.60 - 0.05 * r if r < 2.7 else 0.010
        if 2.7 < r < 3.7:
            y = 0.638 if r < 2.95 else 0.520
        dry_leaf(p, at(r * math.cos(a), y + q.uniform(0, 0.012), r * math.sin(a), q.uniform(0, 360), q.uniform(-12, 12), q.uniform(-10, 10)), q.uniform(0.035, 0.075), q, "beech", "straw" if q.random() < 0.14 else "bark" if q.random() < 0.7 else "leaf")
    return p.done()


def creeper():
    """What the garden did when nobody cut it back: out over the rim and the floor, as far as the water went."""
    p, q = Raw("Creeper"), random.Random(37)
    for k in range(26):
        a = q.uniform(0, math.tau)
        turn = a
        line = [Vector((d * math.cos(a), y, d * math.sin(a))) for d, y in ((2.30, 0.40), (2.50, 0.455), (2.67, 0.560), (2.73, 0.668), (2.86, 0.654), (2.985, 0.664), (3.03, 0.585), (3.10, 0.545), (3.36, 0.535), (3.62, 0.542), (3.725, 0.46), (3.745, 0.20), (3.81, 0.060), (3.95, 0.018))]  # up out of the soil, over the rim, across the seat and down
        slack, slip = 0.13 * abs(math.sin(k * 2.7 + 0.5)), 0.30 * math.sin(k * 1.9)  # no two hang over the edge alike: one is taut, one has sagged off it and leans
        for i, much in ((10, 0.35), (11, 1.0), (12, 0.8), (13, 0.7)):
            c, t = math.hypot(line[i].x, line[i].z) + slack * much, a + slip * much * 0.4
            line[i] = Vector((c * math.cos(t), line[i].y, c * math.sin(t)))
        for _ in range(q.randint(8, 34)):
            turn += max(-0.30, min(0.30, q.gauss(0, 0.32)))
            line.append(line[-1] + Vector((math.cos(turn), 0, math.sin(turn))) * 0.22)
            line[-1].y = q.uniform(0.008, 0.026)
        soft = line
        for _ in range(3):  # no stem turns a corner: cut its corners, and cut them again
            soft = [soft[0], *(v for m, n in zip(soft, soft[1:]) for v in (m.lerp(n, 0.25), m.lerp(n, 0.75))), soft[-1]]
        wide = q.uniform(0.004, 0.011)
        for m in soft[4 * 8:]:  # it lies on the floor and not in it: two faces in one plane flicker
            m.y = max(m.y, wide + 0.005)
        thin = [soft[0]]
        for m, n in zip(soft[1:], soft[2:]):  # and where it runs straight a few points will do
            if (m - thin[-1]).angle(n - m, 0.0) > 0.13 or (m - thin[-1]).length > 0.30:
                thin.append(m)
        p.pipe("bark", [*thin, soft[-1]], wide, 0, 5)
        # Every leaf sits on a stalk of its own that comes out of the stem, left and right by turns. On the floor most have sunk down flat.
        run, want, side, gone = 0.0, 0.05, 1, q.uniform(0.25, 0.60)
        for m, n in zip(soft[4 * 8:], soft[4 * 8 + 1:]):
            run += (n - m).length
            if run < want:
                continue
            run, want, side = 0.0, q.uniform(0.035, 0.125), -side
            if q.random() < gone:
                continue  # it has dropped: vault.py's litter
            way = (n - m).normalized()
            low = n.y < 0.05
            across = Vector((0, 1, 0)).cross(way)
            if across.length < 0.3:
                across = Vector((n.x, 0, n.z)).normalized().cross(Vector((0, 1, 0)))  # where it hangs down over the rim
            across = across.normalized() * side
            out = (across + way * q.uniform(-0.1, 0.9)).normalized()
            long = q.uniform(0.022, 0.055)
            up_ = q.uniform(0.0, 0.010) if low and q.random() < 0.62 else q.uniform(0.010, 0.034)
            base = n + out * wide * 0.7
            tip = n + out * long + Vector((0, up_, 0))
            tip.y = max(tip.y, 0.007) if low else tip.y
            ivy_leaf(p, base, tip, out, q.uniform(0.040, 0.085), q, "leaf" if q.random() < 0.70 else "bark" if q.random() < 0.7 else "straw", 0.006 if low else None)
    return p.done()


def ivy_leaf(p, base, tip, out, size, q, mat, floor):
    """A stalk from `base` to `tip` and the blade it carries, dry, curled in along its rib; one that lies on a `floor` lies on it, and not through it."""
    way = (tip - base).normalized()
    aside = way.cross(Vector((0, 1, 0)))
    aside = aside.normalized() if aside.length > 0.05 else Vector((1, 0, 0))
    lift = aside.cross(way).normalized()
    slot = p._slot("bark")
    a = [p.bm.verts.new(base + aside * math.cos(t) * 0.0014 + lift * math.sin(t) * 0.0014) for t in (0.5, 2.6, 4.7)]
    b = [p.bm.verts.new(tip + aside * math.cos(t) * 0.0010 + lift * math.sin(t) * 0.0010) for t in (0.5, 2.6, 4.7)]
    for i in range(3):
        f = p.bm.faces.new((a[i], a[(i + 1) % 3], b[(i + 1) % 3], b[i]))
        f.material_index, f.smooth = slot, True
        p.inward.append((f, f.calc_center_median() * 2 - (base + tip) / 2))
    slot = p._slot(mat)
    turn = q.uniform(-0.6, 0.6)
    fore = Vector((out.x * math.cos(turn) - out.z * math.sin(turn), 0, out.x * math.sin(turn) + out.z * math.cos(turn)))
    if fore.length < 0.2:
        fore = Vector((1, 0, 0))
    fore.normalize()
    side = Vector((-fore.z, 0, fore.x))
    flat_ = floor is not None and tip.y < 0.016
    curl, cup, tilt = q.uniform(0.0, 0.5) if flat_ else q.uniform(0.3, 1.5), q.uniform(0.05, 0.4) if flat_ else q.uniform(0.3, 1.1), q.uniform(-0.12, 0.12) if flat_ else q.uniform(-0.5, 0.5)
    side = (side + Vector((0, tilt, 0))).normalized()
    c, pitch, rows = tip.copy(), 0.12 if flat_ else q.uniform(-0.5, 0.3), []
    for k, half in enumerate((0.05, 0.40, 0.47, 0.27, 0.36, 0.20, 0.0)):  # five points, the two at the shoulders the widest
        n = Vector((0, 1, 0)) * math.cos(pitch) - fore * math.sin(pitch)
        rag = half * q.uniform(0.88, 1.12) * size
        ring = [c + side * s * rag * math.cos(cup) + n * rag * math.sin(cup) * 0.8 for s in ((-1, 1) if half else ())] + [c.copy()]
        for v in ring:
            if floor is not None:
                v.y = max(v.y, floor + 0.0004 * k)
        rows.append([p.bm.verts.new(v) for v in ring])
        pitch -= curl * 0.22
        c = c + (fore * math.cos(pitch) + Vector((0, 1, 0)) * math.sin(pitch)) * size * 0.165
    for u, v in zip(rows, rows[1:]):
        for ring in (((u[0], u[2], v[2], v[0]), (u[2], u[1], v[1], v[2])) if len(v) == 3 else ((u[0], u[2], v[0]), (u[2], u[1], v[0]))):
            f = p.bm.faces.new(ring)
            f.material_index, f.smooth = slot, True


# --- the whole of it, as it is baked ---------------------------------------------------------------------

def bays(*ks):
    return [at(0, 0, (k + 0.5) * BAY) for k in ks]


STANDS = {
    "ShellSolid": bays(0, 9), "ShellSolidB": bays(8), "ShellDoor": bays(1), "ShellOpen": bays(2), "ShellWindow": bays(3), "ShellWindowB": bays(4), "ShellWindowC": bays(5), "ShellWindowD": bays(6), "ShellWindowE": bays(7),
    **{f"ShellFoot{k}": [at(0, 0, k * BAY)] for k in range(2, 9)},
    "Garden": [at(0, 0, 27)], "Litter": [at(0, 0, 27)], "Creeper": [at(0, 0, 27)], "Halo": [at(0, 10.4, 27)],
    "FallenPanel": [at(3.6, 0, 11.4, 30)], "Hanging": [at(3.2, 14.80, 11.6)],
}
ROUND = ("Garden", "Litter", "Creeper", "Halo", "FallenPanel", "Hanging")  # seen from every side, and the last two are carried about


def eyes():
    """Where a head can be: about the floor, low by the windows, along the gallery, and up where a climber gets."""
    out = [(x, y, z) for x in (-11.6, -8, -3.5, 0, 3.5, 8, 11) for y in (0.5, 1.7) for z in [0.8 + k * 1.75 for k in range(28)]]
    out += [(-12.95, y, z) for y in (0.95, 1.6) for z in [10.6 + k * 1.2 for k in range(25)]]  # up on the seats, with its nose to the glass
    out += [(x, y, z) for x, y in ((-9, 7), (0, 10), (7, 8), (11.4, 6.9), (9.2, 5.9)) for z in [1.2 + k * 2.5 for k in range(20)]]
    return [(x, -z, y) for x, y, z in out]


def stand_ins():
    """A block where each rib goes, or an eye would see in behind the skin through the place it stands in."""
    p = Raw("Stop")
    for k in range(11):
        bend(p, lambda: p.box("shadow", at(0, 0, -0.15), (LONG - 0.02, 0.76, 0.42), 0), lambda v, k=k: on(LONG / 2 + v.x, v.z, k * BAY + v.y), 0.5, True)
    p.box("shadow", at(13.85, 2.4, 25), (0.60, 4.8, 50), 0)
    for k in range(2, 9):  # and the foot itself, for what is screwed to that
        bend(p, lambda: p.box("shadow", at(LONG - 2.6, 0, 0.51), (5.0, 0.270, 0.70), 0), lambda v, k=k: on(v.x, v.z, k * BAY + v.y), 0.5, True)
    ob = p.done()
    ob.modifiers.clear()
    ob.name = "StopCopy"  # which is not written out, and shades the rest while that is worked out


def lots(name):
    """How a page's long hoops and arches are cut, so that they do not lie on it with nothing in the middle."""
    if name == "seats":
        return lambda c: math.floor(math.atan2(c.y, c.x) / (math.tau / 12))
    return (lambda c: math.floor(math.atan2(c.z, c.x) / math.radians(9))) if name == "skin" else 0.0


def draw():
    """Every piece, and each of them set down wherever it stands."""
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/vault.json").read_text()).items()})
    shell_of("ShellSolid", 31, left=0, odd=BAYS_OWN["ShellSolid"]), shell_of("ShellSolidB", 38, left=1, odd=BAYS_OWN["ShellSolidB"]), shell_of("ShellDoor", 33, way=True, left=2, odd=BAYS_OWN["ShellDoor"])
    for k in range(2, 9):
        foot(k)
    for name, seed, open_ in (("ShellOpen", 36, True), ("ShellWindow", 34, False), ("ShellWindowB", 35, False), ("ShellWindowC", 37, False), ("ShellWindowD", 39, False), ("ShellWindowE", 40, False)):
        shell_of(name, seed, True, open_=open_, odd=BAYS_OWN[name])
    halo(), bed(), litter(), creeper(), fallen(), hanging()
    anodised()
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
    return obs


def main(out):
    obs = draw()
    known(obs.values())
    bpy.context.view_layer.update()
    for ob in obs.values():
        fit.settle_marks([ob])
    keep = ("strip", "mark", "leaf", "bark", "straw", "crew_glass", "blind", "sun_stop")
    for name in ROUND:
        if name not in ("Litter", "Creeper"):
            only_seen([obs[name]], round_about(obs[name]), keep=keep, backs=False)
    fixed = [n for n in obs if n not in ROUND]
    stand_ins()
    bpy.context.view_layer.update()
    only_seen([obs[n] for n in fixed], eyes(), keep=keep, also=[o for o in bpy.data.objects if o.type == "MESH" and "Copy" in o.name], backs=False)
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=lots(name))
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
