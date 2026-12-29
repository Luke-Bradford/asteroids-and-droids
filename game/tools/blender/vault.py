"""The commons between its ribs: the floor, the skin of the vault, the windows and the seats under them, the two rings of light, and the garden's bed.
Drawn as quarters.py draws the wall under the gallery, and with its panels, so that the whole room was fitted out by one yard.

blender --background --factory-startup --python tools/blender/vault.py -- <out.blend>

It has no light in the air of its own: tools/build_dressed.sh works out the whole hall's."""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import commons  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
from commons import BAY, LONG, on  # noqa: E402
from fit import Raw, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bend, bezel, curve, loft, moved, pierced, rounded, skin, up  # noqa: E402
from quarters import MID, anodised, catch, cushion, dry_leaf, folded, known, leaf_door, lined, louvre, low_panels, panel, rail, round_about, stile, upper_pads  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402

PAGES = {
    "floor": (4096, ["Floor", "FloorB", "FloorOpen"]),
    "skin": (4096, ["ShellSolid", "ShellSolidB", "ShellDoor", "ShellWindow", "ShellWindowB", "ShellOpen"]),
    "seats": (4096, ["Sill", "SillB", "Garden", "Couch", "Table", "Halo", "FallenPanel", "Hanging"]),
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


# --- the floor --------------------------------------------------------------------------------------------

def track(p, x):
    """A rail let into the floor, as in an aircraft: whatever stands in here is locked into it, and can be moved along."""
    p.box("steel", at(x, 0.0005, 0), (0.046, 0.005, BAY - 0.004), 0.0008, "steel")
    p.box("shadow", at(x, 0.0032, 0), (0.011, 0.0005, BAY - 0.004), 0)
    for k in range(40):
        z = (k + 0.5) * BAY / 40 - BAY / 2
        p.box("shadow", at(x, 0.0033, z), (0.022, 0.0005, 0.022), 0)


def plate(p, x, z, a, b, name=None, seed=0):
    """A lid in the floor over something that has to be got at: chequered steel in a frame, two rings let into it to lift it by."""
    bezel(p, "alu", up(x, -0.004, z), (a, b, 0.020), (a - 0.050, b - 0.050, 0.012), 0.0075, 0.002, n=3)
    p.box("crew_top", at(x, -0.003, z), (a - 0.056, 0.010, b - 0.056), 0.001, "crew_top")
    for s in (-1, 1):
        c = at(x + s * (a / 2 - 0.16), 0.0022, z)
        p.lathe("shadow", c, [(0.036, 0.0013), (0, 0.0015)], 18)
        ring = [c @ Vector((0.028 * math.cos(math.tau * k / 14), 0.0025, 0.028 * math.sin(math.tau * k / 14))) for k in range(15)]
        p.pipe("steel", ring, 0.0035, 0, 6)
    for u in (-1, 1):
        for v in (-1, 0, 1):
            catch(p, up(x, 0.0035, z), u * (a / 2 - 0.013), v * (b / 2 - 0.013), 0, 0.007, 20 * v)
    if name:
        mark(p, up(x, 0.0024, z), name, 0.060)


def grille(p, x, z, a, b):
    """Where warm air comes up along the windows, to keep them dry."""
    p.box("shadow", at(x, -0.004, z), (a - 0.03, 0.002, b - 0.03), 0)
    bezel(p, "alu", up(x, -0.004, z), (a, b, 0.010), (a - 0.040, b - 0.040, 0.004), 0.0075, 0.002, n=2)
    n = round((b - 0.05) / 0.028)
    for k in range(n):
        p.box("alu", at(x, -0.0005, z - (b - 0.05) / 2 + (k + 0.5) * (b - 0.05) / n), (a - 0.042, 0.007, 0.007), 0)


def floor(name, seed, way=None):
    """Five metres of it: rubber in sheets, welded where they meet, on plates; carpet where people sat by the windows; and what is let into it.
    `way`: from where to where it is left out, for a way down."""
    p, q, L = Raw(name), random.Random(seed), BAY
    spans = [(-14.0, 14.0)] if way is None else [(-14.0, way[0]), (way[1], 14.0)]
    for a, b in spans:  # what is under it stops short of the two channels that the lines of light lie in
        ends = [a, *(x for s in (-9.0, 9.0) if a < s < b for x in (s - 0.055, s + 0.055)), b]
        for c, d in zip(ends[::2], ends[1::2]):
            p.box("shadow", at((c + d) / 2, -0.104, 0), (d - c, 0.192, L), 0)
    if way:  # a lip of steel round the hole
        for x in way:
            p.box("steel", at(x, -0.10, 0), (0.05, 0.21, L), 0.004, "steel")
        for z in (-L / 2, L / 2):
            p.box("steel", at(sum(way) / 2, -0.10, z), (way[1] - way[0], 0.21, 0.05), 0.004, "steel")

    def sheet(mat, x0, x1, z0, z1, gap=0.004):
        if way and x1 > way[0] and x0 < way[1]:
            for a, b in ((x0, way[0] - 0.026), (way[1] + 0.026, x1)):
                if b - a > 0.05:
                    sheet(mat, a, b, z0, z1, gap)
            return
        p.box(mat, at((x0 + x1) / 2, -0.010, (z0 + z1) / 2), (x1 - x0 - gap, 0.020, z1 - z0 - gap), 0.0012, mat)
    # The room's own floor, between the two lines of light. One sheet in a while was cut out and made good with what there was.
    cuts = [-8.86, -7.14, -5.42, -3.70, -1.85, 0.0, 1.85, 3.70, 5.42, 7.14, 8.86]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        z = q.choice((-0.62, 0.0, 0.62)) if k % 2 else q.choice((-1.25, 1.25))
        for z0, z1 in ((-L / 2, z), (z, L / 2)):
            sheet("crew_patch" if (k, z0 > -L / 2) in ({3: ((6, True),), 4: ((1, False),), 6: ()}[seed]) else "crew_floor", a, b, z0, z1)
    # Under the gallery, harder: it gets washed.
    for z0, z1 in ((-L / 2, -L / 6), (-L / 6, L / 6), (L / 6, L / 2)):
        sheet("crew_hard", 9.14, 11.55, z0, z1), sheet("crew_hard", 11.55, 13.98, z0, z1)
    # By the windows, carpet, in tiles, in a frame, and the grilles along the foot of the seats.
    for i in range(3):
        for k in range(4):
            a, z = -12.30 + i * 1.04, -L / 2 + k * L / 4
            sheet("crew_carpet", a, a + 1.04, z, z + L / 4, 0.0015)
    p.box("alu", at(-9.165, 0.0005, 0), (0.028, 0.008, L), 0.002, "alu")
    p.box("alu", at(-12.315, 0.0005, 0), (0.028, 0.008, L), 0.002, "alu")
    sheet("crew_floor", -13.98, -12.33, -L / 2, L / 2)
    grille(p, -12.49, -1.05, 0.22, 1.60), grille(p, -12.49, 1.05, 0.22, 1.60)
    # The two lines of light, each in its own drawn section, in lengths. A length here and there has gone.
    for s in (-1, 1):
        x = s * 9.0
        for u in (-1, 1):  # a flange to tread on, screwed down, and the side of the channel under its edge
            p.box("crew_tread", at(x + u * 0.092, 0.0008, 0), (0.084, 0.0086, L), 0.002, "crew_tread")
            p.box("crew_slate", at(x + u * 0.052, -0.012, 0), (0.004, 0.022, L), 0)
            for k in range(9):
                p.lathe("steel", at(x + u * 0.103, 0.0050, (k - 4) * L / 9), [(0.0115, 0.0), (0.0098, 0.0014), (0.0050, 0.0014), (0.0050, 0.0004), (0, 0.0004)], 10)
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
            p.box("crew_tread", at(x, 0.0002, z + L / 8), (0.0985, 0.0086, 0.165), 0.0015, "crew_tread")
            for j in (-1, 1):
                p.lathe("steel", at(x, 0.0045, z + L / 8 + j * 0.056), [(0.0115, 0.0), (0.0098, 0.0014), (0.0050, 0.0014), (0.0050, 0.0004), (0, 0.0004)], 10)
    for x in (-5.42, -3.70, 3.70, 5.42):
        track(p, x)
    if seed == 3:
        plate(p, 6.28, 0.62, 0.92, 0.92, "stay")
    elif seed == 4:
        plate(p, -6.28, -1.30, 0.92, 0.70)
        plate(p, 10.35, 0.0, 0.70, 0.50)
        mark(p, up(9.95, 0.0004, 1.7), "spilt", 0.42, 30)
    else:
        plate(p, -1.0, 1.60, 0.92, 0.92)
    return p.done()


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


def courses(p, seed, s_from, s_to, window, open_=False, side=0):
    """The skin itself, in courses of thin panels from the right over the top. Hard where hands and shoulders came, cloth above that, to keep the room
    quiet, and the crown left open."""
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
            continue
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
        for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
            bent(p, mat, a + 0.015, b - 0.015, u, v)
            for zz in (u + 0.05, v - 0.05):
                for ss in (a + 0.055, b - 0.055):
                    catch(p, frame(ss, zz), 0, 0, 0.0005, 0.0125, q.choice((0, 0, 4, -5)))
        if a < 9 and side == 0 or 17 < a < 19 or a > LONG - 9:
            louvre(p, frame((a + b) / 2, q.choice((-1.35, 1.35))), 0, 0, 0.74, 0.52, 11)
    for s in done[:-1]:
        seam(p, s)
    seam(p, max(s_from, 5.24), 0.05)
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
    mark(p, w @ at(-1.90, 2.24, 0.006), "c9" if kind == 0 else "c10", 0.090)
    upper_pads(p, w, [-2.06, -1.03, 0.0, 1.03, 2.06], seed, ("crew_wool",))


def top_shut(p):
    """Over the head of the window, from the back of the panels out to the skin: or the sun slips in above the frame, and draws a line on the floor."""
    p.box("sun_stop", frame(HEAD - 0.02, 0, -0.165), (BAY, 0.012, 0.300), 0)


def window(p, shade):
    """Glass from the seat to the shoulder: three panes to a bay, each held in by a ring of screws, in a frame deep enough to stand a cup on."""
    s0, s1 = HEAD, FOOT
    m, long = (s0 + s1) / 2, s1 - s0
    panes = [(-long / 2 + 0.16, 4.10), (-long / 2 + 4.42, 4.10), (-long / 2 + 8.68, long - 8.68 - 0.16)]
    holes = [moved(rounded(h, HALF * 2 - 0.30, 0.20, 6), a + h / 2, 0) for a, h in panes]

    def lay(draw, every=0.30):
        bend(p, draw, lambda v: on(m + v.x, v.z, v.y), every, True)
    lay(lambda: pierced(p, "crew_grey", at(0, 0, 0.02), rounded(long, HALF * 2, 0.004, 1), holes, 0.20, 0.006, "crew_grey"))
    for (a, h), hole in zip(panes, holes):
        c, wide = a + h / 2, HALF * 2 - 0.30
        lay(lambda c=c, h=h: pierced(p, "crew_slate", at(0, 0, 0.126), moved(rounded(h + 0.17, wide + 0.17, 0.26, 6), c, 0), [moved(rounded(h + 0.004, wide + 0.004, 0.20, 6), c, 0)], 0.012, 0.002, "crew_slate"))
        lay(lambda c=c, h=h: pierced(p, "rubber", at(0, 0, 0.030), moved(rounded(h + 0.02, wide + 0.02, 0.20, 6), c, 0), [moved(rounded(h - 0.05, wide - 0.05, 0.18, 6), c, 0)], 0.030, 0.006, "rubber"))
        n = round(h / 0.30)
        for k in range(n):
            for z in (-1, 1):
                nut(p, frame(m + c - h / 2 + (k + 0.5) * h / n, z * (wide / 2 + 0.042), 0.132) @ at(pitch=FACE), 0.0080)
        for k in range(12):
            for e in (-1, 1):
                nut(p, frame(m + c + e * (h / 2 + 0.042), (k - 5.5) * (wide - 0.3) / 12, 0.132) @ at(pitch=FACE), 0.0080)
    sheet_of(p, "crew_glass", s0 + 0.1, s1 - 0.1, 0.1 - HALF, HALF - 0.1, 0.022, 40, 0.3)
    top_shut(p)
    if shade:  # a blind run half way down the top pane, and stuck there
        for s in (HEAD + 0.24,):
            loft(p, "alu", frame(s, -HALF + 0.12, 0.185) @ at(0, 0, 0, 90), [(0.10, 0.10, 0.03, 0.0), (0.10, 0.10, 0.03, HALF * 2 - 0.24)], n=4)
            for z in (-HALF + 0.10, HALF - 0.10):  # what holds its roller
                p.box("crew_slate", frame(s, z, 0.170), (0.024, 0.130, 0.110), 0.004, "crew_slate")
        a, b, slot = HEAD + 0.05, HEAD + 2.35, p._slot("blind")  # wider than its pane and from over its top, or the sun draws lines round it on the floor
        n, k_ = 14, 10
        vs = [[p.bm.verts.new(on(a + (b - a) * j / n, 0.150 + 0.012 * math.sin(i * 1.9 + j * 0.35) * (j / n), -HALF + 0.06 + (HALF * 2 - 0.12) * i / k_)) for i in range(k_ + 1)] for j in range(n + 1)]
        for j in range(n):
            for i in range(k_):
                for back_ in (0, 1):
                    f = p.bm.faces.new([p.bm.verts.new(v.co + Vector((0, -0.002, 0)) * back_) for v in (vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])]) if back_ else p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
                    f.material_index, f.smooth = slot, True
                    c = f.calc_center_median()
                    p.inward.append((f, c + (Vector((0, 5, 0)) - c) * (-1 if back_ else 1)))
        p.box("alu", frame(b, 0, 0.150), (HALF * 2 - 0.11, 0.030, 0.016), 0.003, "alu")
    # A rail to hold, at the height of a hand, across the lowest pane.
    w = frame(LONG - 1.32, 0, 0.13)
    loft(p, "crew_bronze", w @ at(-HALF + 0.10, 0, 0.070, 90), [(0.034, 0.018, 0.008, 0.0), (0.034, 0.018, 0.008, HALF * 2 - 0.20)], n=3)
    for x in (-HALF + 0.14, 0.0, HALF - 0.14):
        if x:
            p.lathe("alu", w @ at(x, 0, 0, 0, FACE), [(0.030, 0.0), (0.030, 0.006), (0.012, 0.012), (0.011, 0.064)], 12)


def shell_of(name, seed, windowed=False, way=False, left=0, open_=False, shade=False):
    p = Raw(name)
    top = HEAD if windowed else LONG
    back(p, top, way)
    if windowed:
        courses(p, seed, 5.24, HEAD - 0.05, True, open_)
        seam(p, HEAD - 0.03, 0.07)
        window(p, shade)
    else:
        courses(p, seed, 5.24, LONG - 3.80, False, open_)
        left_wall(p, left, seed)
    return p.done()


# --- to sit on, and what they sat round ----------------------------------------------------------------------

def sill(name, seed, left_there=False):
    """The seat under the windows: a long box with a lid that lifts, lids on its front, three pads, and warm air out of its foot."""
    p, wide = Raw(name), HALF * 2 - 0.04
    p.box("crew_grey", at(-13.36, 0.205, 0), (1.16, 0.33, wide), 0.003, "crew_grey")
    p.box("rubber", at(-13.40, 0.030, 0), (1.10, 0.060, wide - 0.008), 0.002, "rubber")
    p.box("shadow", at(-12.797, 0.060, 0), (0.02, 0.055, wide - 0.04), 0)
    w = at(-12.776, 0, 0, 90)
    cuts = [-wide / 2, -0.70, 0.70, wide / 2]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        panel(p, w, a, b, 0.092, 0.362, ("crew_cream", "crew_cream", "crew_grey")[(k + seed) % 3], 0.006, 0.008, 0.010, 0.003, seed=seed + k)
        p.box("shadow", w @ at((a + b) / 2, 0.318, 0.0063), (0.130, 0.024, 0.001), 0)
        bezel(p, "crew_bronze", w @ at((a + b) / 2, 0.318, 0.006), (0.142, 0.036, 0.014), (0.128, 0.022, 0.010), 0.004, 0.001, n=2)
    p.box("strip", at(-12.788, 0.073, 0), (0.006, 0.016, wide - 0.36), 0.001)
    loft(p, "crew_top", at(-12.758, 0.370, -wide / 2) @ at(), [(0.030, 0.020, 0.006, 0.0), (0.030, 0.020, 0.006, wide)], n=3)
    # Its back, up to the frame of the window.
    p.box("crew_cream", at(-13.62, 0.545, 0), (0.06, 0.36, wide), 0.004, "crew_cream")
    p.box("crew_top", at(-13.66, 0.730, 0), (0.20, 0.014, wide), 0.003, "crew_top")
    for k in range(3):
        z = (k - 1) * (wide / 3)
        if left_there and k == 2:
            p.box("crew_grey", at(-13.18, 0.374, z), (0.72, 0.010, wide / 3 - 0.03), 0.002, "crew_grey")
            folded(p, at(-13.10, 0, z, 90), 0, 0.380, 0, 0.52, 0.16, 0.34, "crew_rust", 3, 4)
            continue
        cushion(p, at(-13.18, 0.371, z, 90), wide / 3 - 0.016, 0.70, 0.100, seed * 3 + k, "crew_moss" if (k + seed) % 2 else "crew_pad", (0.30, 0.44, 0.22)[k])
    if left_there:  # a cup, and what was being read
        p.lathe("ceramic", at(-13.66, 0.737, 0.62), [(0, 0), (0.034, 0), (0.038, 0.006), (0.038, 0.085), (0.035, 0.085), (0.034, 0.010), (0, 0.010)], 16)
        loft(p, "crew_rust", at(-13.10, 0.478, -0.10, 34) @ up(), [(0.150, 0.210, 0.004, 0.0), (0.150, 0.210, 0.004, 0.022)], n=2)
    mark(p, w @ at(-1.72, 0.20, 0.006), "tag7" if left_there else "tag8", 0.020)
    return p.done()


def couch():
    """For three: a frame of folded sheet on two feet that lock into the floor, a back that tips, pads strapped on, gone thin where people were."""
    p, long = Raw("Couch"), 3.10
    for s in (-1, 1):  # feet
        for x in (-0.30, 0.28):
            loft(p, "crew_slate", at(x, 0, s * 1.05) @ up(), [(0.150, 0.110, 0.012, 0.0), (0.150, 0.110, 0.012, 0.014), (0.060, 0.050, 0.010, 0.030), (0.055, 0.045, 0.010, 0.230)], n=3)
            nut(p, at(x + 0.052, 0.014, s * 1.05), 0.008), nut(p, at(x - 0.052, 0.014, s * 1.05), 0.008)
        p.box("crew_slate", at(0.0, 0.205, s * 1.05), (0.86, 0.050, 0.060), 0.004, "crew_slate")
    pan = [(-0.46, 0.225), (0.47, 0.225), (0.50, 0.255), (0.50, 0.300), (0.485, 0.300), (0.485, 0.262), (0.462, 0.240), (-0.46, 0.240)]
    skin(p, "crew_grey", [[Vector((x, y, z)) for x, y in pan] for z in (-long / 2, long / 2)])
    # The back: a tube frame and a sheet across it.
    for s in (-1, 1):
        p.pipe("alu", [(-0.40, 0.23, s * 1.45), (-0.44, 0.40, s * 1.45), (-0.60, 0.86, s * 1.45), (-0.60, 0.86, 0)], 0.016, 0.07, 10)
        # An arm each end: a pad on a bent plate.
        w = at(0, 0, s * 1.60)
        pierced(p, "crew_grey", w, [(-0.56, 0.22), (0.40, 0.22), (0.46, 0.28), (0.46, 0.52), (0.40, 0.575), (-0.56, 0.62)], [moved(rounded(0.56, 0.14, 0.05, 4), -0.06, 0.40)], 0.014, 0.003, "crew_grey")
        loft(p, "strap", at(-0.52, 0.622, s * 1.60, 90, -2.8), [(0.080, 0.026, 0.010, 0.0), (0.094, 0.040, 0.014, 0.02), (0.094, 0.040, 0.014, 0.90), (0.080, 0.026, 0.010, 0.93)], n=3)
    p.slab("crew_slate", at(0, 0, 0), [(-0.415, 0.30), (-0.427, 0.303), (-0.582, 0.812), (-0.570, 0.815)], 2.90, 0.002, edge="crew_slate")
    for k in range(3):
        z = (k - 1) * 1.015
        cushion(p, at(0.045, 0.243, z, 90) @ at(0, 0, 0), 1.000, 0.83, (0.150, 0.150, 0.150)[k], 20 + k, "crew_ochre", (0.34, 0.26, 0.44)[k])
        lean = at(-0.385, 0.395, z) @ at(0, 0, 0, 90) @ at(0, 0, 0, 0, 73)
        cushion(p, lean @ at(0, 0.0, -0.215), 1.000, 0.44, 0.130, 30 + k, "crew_ochre", 0.24)
    mark(p, at(0.5005, 0.268, 1.20, 90), "tag3", 0.018)
    return p.done()


def table():
    p = Raw("Table")
    loft(p, "crew_slate", up(), [(0.42, 0.42, 0.05, 0.0), (0.42, 0.42, 0.05, 0.014), (0.40, 0.40, 0.045, 0.018)], n=4)
    for x in (-1, 1):
        for z in (-1, 1):
            nut(p, at(x * 0.165, 0.018, z * 0.165), 0.010)
    p.lathe("alu", at(), [(0.060, 0.018), (0.060, 0.030), (0.045, 0.036), (0.045, 0.40), (0.052, 0.402), (0.052, 0.45), (0.036, 0.455), (0.036, 0.70)], 22)
    p.lathe("tag_red", at(0.052, 0.426, 0, 0, 0, -90), [(0.008, 0), (0.008, 0.030), (0.016, 0.034), (0.016, 0.060), (0, 0.064)], 12)
    for k in range(4):
        pierced(p, "crew_slate", at(0, 0, 0, k * 90), [(0.036, 0.60), (0.50, 0.700), (0.50, 0.712), (0.036, 0.712)], [], 0.012, 0.002, "crew_slate")
    p.lathe("crew_top", at(), [(0, 0.712), (0.60, 0.712), (0.606, 0.716), (0.606, 0.728), (0.60, 0.732), (0, 0.732)], 48)
    p.lathe("rubber", at(), [(0.600, 0.708), (0.632, 0.712), (0.640, 0.722), (0.640, 0.740), (0.632, 0.750), (0.612, 0.750), (0.604, 0.742), (0.602, 0.732)], 48)
    mark(p, up(0.16, 0.7322, -0.18), "rings1", 0.17), mark(p, up(-0.26, 0.7322, 0.10), "rings2", 0.15, 70), mark(p, up(-0.05, 0.7322, 0.32), "splash", 0.20, 120)
    return p.done()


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


def bed():
    """The garden: a round bed in a rim wide enough to sit on, and the tree they kept, long dead."""
    was, commons.Piece, now = commons.Piece, Raw, {}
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
        for _ in range(q.randint(8, 34)):
            turn += max(-0.30, min(0.30, q.gauss(0, 0.32)))
            line.append(line[-1] + Vector((math.cos(turn), 0, math.sin(turn))) * 0.22)
            line[-1].y = q.uniform(0.008, 0.026)
        soft = line
        for _ in range(3):  # no stem turns a corner: cut its corners, and cut them again
            soft = [soft[0], *(v for m, n in zip(soft, soft[1:]) for v in (m.lerp(n, 0.25), m.lerp(n, 0.75))), soft[-1]]
        thin = [soft[0]]
        for m, n in zip(soft[1:], soft[2:]):  # and where it runs straight a few points will do
            if (m - thin[-1]).angle(n - m, 0.0) > 0.13 or (m - thin[-1]).length > 0.30:
                thin.append(m)
        p.pipe("bark", [*thin, soft[-1]], q.uniform(0.004, 0.011), 0, 5)
        for c in line[4:]:
            for _ in range(q.randint(1, 5)):
                dry_leaf(p, at(c.x + q.uniform(-0.09, 0.09), c.y + q.uniform(0.002, 0.050), c.z + q.uniform(-0.09, 0.09), q.uniform(0, 360), q.uniform(-24, 24), q.uniform(-30, 34)), q.uniform(0.040, 0.085), q, "ivy", "leaf" if q.random() < 0.72 else "bark" if q.random() < 0.7 else "straw")
    return p.done()


# --- the whole of it, as it is baked ---------------------------------------------------------------------

def bays(*ks):
    return [at(0, 0, (k + 0.5) * BAY) for k in ks]


STANDS = {
    "Floor": bays(0, 2, 4, 6, 9), "FloorB": bays(1, 3, 5, 7), "FloorOpen": bays(8),
    "ShellSolid": bays(0, 9), "ShellSolidB": bays(8), "ShellDoor": bays(1), "ShellOpen": bays(2), "ShellWindow": bays(3, 5, 7), "ShellWindowB": bays(4, 6),
    "Sill": bays(2, 4, 5, 7), "SillB": bays(3, 6),
    "Garden": [at(0, 0, 27)], "Litter": [at(0, 0, 27)], "Creeper": [at(0, 0, 27)], "Halo": [at(0, 10.4, 27)],
    "FallenPanel": [at(3.6, 0, 11.4, 30)], "Hanging": [at(3.2, 14.80, 11.6)],
    "Couch": [at(-8.6, 0.02, 16)], "Table": [at(-6.8, 0.02, 16.4)],
}
ROUND = ("Garden", "Litter", "Creeper", "Halo", "Couch", "Table", "FallenPanel", "Hanging")  # seen from every side, and the last two are carried about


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
    floor("Floor", 3), floor("FloorB", 4), floor("FloorOpen", 6, (6.6, 8.8))
    shell_of("ShellSolid", 31, left=0), shell_of("ShellSolidB", 38, left=1), shell_of("ShellDoor", 33, way=True, left=1)
    shell_of("ShellWindow", 34, True), shell_of("ShellWindowB", 35, True, shade=True), shell_of("ShellOpen", 36, True, open_=True)
    sill("Sill", 1), sill("SillB", 2, True), couch(), table(), halo(), bed(), litter(), creeper(), fallen(), hanging()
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
