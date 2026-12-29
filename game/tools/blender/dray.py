"""The tender: what is seen of her, inside and out. What hands and boots find of her is in tender.py, and so is what is carried off.

blender --background --factory-startup --python tools/blender/dray.py -- <work.blend>
Her own axes: x out from the ship, y up, z to her nose; the middle of the floor of her hold is 0.

What she is for. Two people took finished metal away in her and brought food and other people back. So she is three things joined: a pod
that holds air for two, a frame that holds eighteen tonnes, and an engine as far from both as struts would put it. All of her that is not
pod is as light as it could be made, because every kilo of her was a kilo not carried. Her skin is a few millimetres on rings a stride apart;
over that, outside, cloth against the sun. Nothing in her is there twice but her straps.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import shapes  # noqa: E402
import fit  # noqa: E402
from fit import Raw, box, collar, grab_rail, hung_lamp, loom, mark, nut, quilt, run  # noqa: E402
from parts import FACE, bezel, curve, flex, hoop, knob, loft, louvres, moved, pierced, pod, rounded, screws, shell, skin, soften  # noqa: E402
from shapes import aim, at, start  # noqa: E402
from pages import lay_out  # noqa: E402
from seen import only_seen  # noqa: E402
from tender import DOOR, HATCH, LOW, PANE, TOP, X, hatch_hole, left, pane_hole, right  # noqa: E402

UP = -90
PAGES = {
    "hold": (4096, ["DrayInside"]),
    "cabin": (4096, ["DrayCabin", "DrayPlant"]),
    "small": (4096, ["DrayFit", "DrayHatch"]),
    "hull": (4096, ["DrayHull"]),
    "ends": (4096, ["DrayEnds", "DrayLeaf", "HatchBoss"]),
}
OUTSIDE = ["hull", "ends"]  # lit by the sun and by what the planet throws back, not by any lamp
AIR = "-3.0,-0.1,-9.5,3.0,3.6,8.5 0.4 384"  # the box of air whose light is worked out, how far apart, and how carefully; build_skins.sh reads it
LIGHT = "lamps stair"  # and by what: her lamps, and the sun through the open hatch and the window
SUN = [0.74, -0.22, -0.60, 6.9, 0.79, 0.89, 1.0]  # Hall.SUN in Blender's axes, how strong, its colour
IN, HIGH, BEND = 2.92, 3.42, 0.55  # her skin's inner face, and how it goes over into the roof
DEEP = 0.09  # how far her rings stand in off it
RINGS = (-5.15, -4.30, -3.45, -2.60, -1.75, -0.80, 0.25, 1.30, 2.35, 3.30)  # wider apart at the hatch, where one had to be cut
AFTER, FOREW = -5.88, 4.11  # the faces of the two walls across her, in the hold
POD = (6.14, -0.45, 3.15, 0.90)  # the outside of the cabin: how wide, its foot, its top, its corners
BLOCK = (4.70, -0.35, 2.95, 0.50)  # and of the plant's room
FACES = 0.012  # how thick the plate is


def wall(s, z, y=0.0, out=0.0):
    """On her side, -1 the hatch's or 1 the other, facing in. x runs to her nose on the 1 side, to her tail on the other."""
    return at(s * (IN - out), y, z, -90 * s)


def roof(x, z, down=0.0):
    """Under her roof, facing down; x stays x."""
    return at(x, HIGH - down, z, 0, 90)


def fine(line, step=0.24):
    out = []
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [line[-1]]


def arch(x, top, r, foot=0.0, n=8):
    """From the foot of her far side up, over, and down to the foot of the hatch's."""
    over = [(x - r + r * math.cos(math.pi / 2 * k / n), top - r + r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    return fine([(x, foot), *over, *[(-a, b) for a, b in reversed(over)], (-x, foot)])


def loop(w, y0, y1, r, n=7, shut=True):
    """Right round a body, from the top of its flat on the hatch's side, over the top. `shut`: and up that side again."""
    x = w / 2
    turn = lambda cx, cy, a: [(cx + r * math.cos(math.radians(a - 90 * k / n)), cy + r * math.sin(math.radians(a - 90 * k / n))) for k in range(n + 1)]
    line = turn(-x + r, y1 - r, 180) + turn(x - r, y1 - r, 90) + turn(x - r, y0 + r, 0) + turn(-x + r, y0 + r, -90)
    return fine(line + ([line[0]] if shut else []))


def normals(line, mid):
    """Which way is in, at each point of a line round `mid`."""
    out = []
    for k, (x, y) in enumerate(line):
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        t = Vector((b[0] - a[0], b[1] - a[1]))
        n = Vector((-t.y, t.x)).normalized()
        out.append(n if n.dot(Vector((mid[0] - x, mid[1] - y))) > 0 else -n)
    return out


def sheet(p, mat, line, z0, z1, mid=(0.0, 1.6), out=False, bow=0.004, step=0.2):
    """Plate bent along `line`, from ring to ring, drawn in a little between them as thin plate is. `out`: seen from outside her."""
    slot, n = p._slot(mat), normals(line, mid)
    nz, gone = max(2, round((z1 - z0) / step)), [0.0]
    for a, b in zip(line, line[1:]):
        gone.append(gone[-1] + math.dist(a, b))
    rows = []
    for i in range(nz + 1):
        z = z0 + (z1 - z0) * i / nz
        row = []
        for (x, y), q in zip(line, n):
            d = bow * (math.sin(math.pi * i / nz) + 0.8 * noise.noise(Vector((x * 1.3, y * 1.3, z * 1.3)))) * min(1.0, math.sin(math.pi * i / nz) * 3)
            row.append(p.bm.verts.new((x + q.x * d, y + q.y * d, z)))
        rows.append(row)
    for i in range(nz):
        for j in range(len(line) - 1):
            f = p.bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
            f.material_index, f.smooth = slot, True
            za, zb = z0 + (z1 - z0) * i / nz, z0 + (z1 - z0) * (i + 1) / nz
            p.lay(f, [(za, gone[j]), (za, gone[j + 1]), (zb, gone[j + 1]), (zb, gone[j])])
            c, q = Vector((*[(line[j][t] + line[j + 1][t]) / 2 for t in (0, 1)], (za + zb) / 2)), (n[j] + n[j + 1]).normalized()
            p.inward.append((f, c + Vector((q.x, q.y, 0)) * (-1 if out else 1)))


def sweep(p, mat, line, z, profile, mid=(0.0, 1.6), shut=False):
    """A section carried along a line round her: profile (how far in, how far along her)."""
    n = normals(line + line[:2] if shut else line, mid)[:len(line)]
    pts = line[:-1] if shut else line
    if shut:
        n[0] = (n[0] + normals([line[-2], line[0], line[1]], mid)[1]).normalized()
    skin(p, mat, [[Vector((x + q.x * a, y + q.y * a, z + b)) for a, b in profile] for (x, y), q in zip(pts, n)], ends=not shut, loop=shut)


def spots(line, pitch, start_=0.08):
    """Places along a line, `pitch` apart, and which way it runs there."""
    gone, want, out = 0.0, start_, []
    for a, b in zip(line, line[1:]):
        long = math.dist(a, b)
        while want < gone + long:
            t = (want - gone) / long
            out.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), Vector((b[0] - a[0], b[1] - a[1])) / long))
            want += pitch
        gone += long
    return out


def rivet(p, c, way, r=0.0065, mat="steel"):
    w = aim(c, Vector(c) + way * 0.01)
    p.lathe(mat, w @ at(0, -0.005, 0), [(r, 0), (r * 0.72, r * 0.42), (0, r * 0.55)], 6)


def ring(p, z, line, deep=DEEP, wide=0.046, mat="dray_rib", mid=(0.0, 1.6), holes=True, sgn=1, hole=0.024, pitch=0.24):
    """One of her rings: a web with holes in it (each `hole` round, `pitch` apart), a flange along its edge, and what holds the plate to it."""
    n = normals(line, mid)
    inner = [(x + q.x * deep * sgn, y + q.y * deep * sgn) for (x, y), q in zip(line, n)]
    cut = []
    if holes:
        for (x, y), t in spots(line, pitch, 0.16):
            q = Vector((-t.y, t.x))
            q = q if q.dot(Vector((mid[0] - x, mid[1] - y))) * sgn > 0 else -q
            cut.append([(x + q.x * deep * 0.52 + hole * math.cos(a * math.tau / 9), y + q.y * deep * 0.52 + hole * math.sin(a * math.tau / 9)) for a in range(9)])
    pierced(p, mat, at(0, 0, z), line + inner[::-1], cut, 0.006, 0)
    s = sgn
    sweep(p, mat, line, z, [((deep - 0.004) * s, -0.004), ((deep - 0.004) * s, wide), ((deep + 0.003) * s, wide), ((deep + 0.003) * s, -0.004)][::s], mid)
    sweep(p, mat, line, z, [(0.0005 * s, -0.028), (0.0005 * s, 0.0), (0.006 * s, 0.0), (0.006 * s, -0.028)][::s], mid)
    for (x, y), t in spots(line, 0.17):
        q = Vector((-t.y, t.x))
        q = (q if q.dot(Vector((mid[0] - x, mid[1] - y))) > 0 else -q) * s
        rivet(p, (x + q.x * 0.006, y + q.y * 0.006, z - 0.015), Vector((q.x, q.y, 0)))


def long_(p, mat, a, b, face, deep=0.024):
    """A stringer from a to b on plate that faces `face`: a strip turned over twice, and riveted down."""
    a, b, face = Vector(a), Vector(b), Vector(face).normalized()
    side = (b - a).normalized().cross(face)
    prof = [(-0.016, 0.0), (-0.016, 0.003), (-0.003, 0.003), (-0.003, deep), (0.014, deep), (0.014, deep - 0.003), (0.0, deep - 0.003), (0.0, 0.0)]
    skin(p, mat, [[c + side * u + face * v for u, v in prof] for c in (a, b)])


def padded(p, where, outline, r=0.034, mat="dray_pad", cord=0.13):
    """A fat roll of leather laced on round a way through, where heads and knees find it. `outline` in the x and y of `where`."""
    line = [Vector((x, y, 0)) for x, y in fine([*outline, outline[0]], 0.09)[:-1]]
    k, rings = len(line), []
    for i, c in enumerate(line):
        way = (line[(i + 1) % k] - line[i - 1]).normalized()
        side = Vector((way.y, -way.x, 0))
        fat = r * (1 + 0.05 * math.sin(i * 1.9) + 0.04 * noise.noise(c * 5))
        rings.append([where @ (c + (side * math.cos(t * math.tau / 10) + Vector((0, 0, 0.9)) * math.sin(t * math.tau / 10)) * fat) for t in range(10)])
    skin(p, mat, rings, loop=True, smooth=True)
    for (x, y), t in spots(fine([*outline, outline[0]], 0.09), cord):
        w = where @ aim((x, y, 0), (x + t.x * 0.01, y + t.y * 0.01, 0))
        p.lathe("webbing", w, [(r * 1.02, -0.006), (r * 1.07, -0.004), (r * 1.07, 0.004), (r * 1.02, 0.006)], 9)


def ribbon(p, pts, wide=0.05, mat="webbing", side=None, step=0.05, turn=0.0):
    """Webbing, lying flat to the way it bends."""
    line = curve(pts, step)
    rows, s = [], Vector(side) if side else None
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        s = s or way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0)))
        s = (s - way * s.dot(way)).normalized()
        o = way.cross(s)
        a = turn * k / len(line)
        u, v = s * math.cos(a) + o * math.sin(a), o * math.cos(a) - s * math.sin(a)
        rows.append([c + u * wide / 2 * i + v * 0.0014 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    skin(p, mat, rows)


def buckle(p, w, wide=0.05):
    """What draws a strap tight: a frame, a bar with teeth, a lever a thumb lifts."""
    bezel(p, "steel", w, (wide + 0.026, 0.074, 0.008), (wide + 0.006, 0.050, 0.004), 0.008, 0.002, n=2)
    p.box("steel", w @ at(0, 0.004, 0.008), (wide + 0.008, 0.012, 0.007), 0.002)
    p.box("alu", w @ at(0, -0.020, 0.013, 0, 14), (wide - 0.006, 0.046, 0.004), 0.0015)


def cut_strap(p, c, face, long, seed):
    """A lashing that somebody cut: round the rail, its buckle, and what is left of it, set in the curl it had."""
    q, face = random.Random(seed), Vector(face)
    c = Vector(c)
    p.lathe("webbing", aim(c, c + Vector((0, 0, 0.01))), [(0.0275, -0.025), (0.030, -0.025), (0.030, 0.025), (0.0275, 0.025)], 14)
    curl = [(0.030, 0.0), (0.034, 0.10), (0.05, 0.24), (0.11, 0.42), (0.17, 0.60), (0.15, 0.76), (0.06, 0.88), (0.02, 0.97)]
    lean = q.uniform(-0.12, 0.12)
    pts = [c + face * o * q.uniform(0.85, 1.15) + Vector((0, -max(0.0, long * d), lean * d + 0.03 * math.sin(d * 6 + seed))) for o, d in curl]
    ribbon(p, pts, 0.050, "webbing", (0, 0, 1))
    buckle(p, at(*(c + face * 0.040 + Vector((0, -0.12, 0.0))), 90 if face.x > 0 else -90))


def sock(p, pts, r, seed=1, mat="sock"):
    """Cloth duct: slack between its hoops, and pulled into folds by every bend."""
    line = curve(pts, 0.028)
    s, rings = None, []
    for k, c in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        s = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if s is None else s
        s = (s - way * s.dot(way)).normalized()
        o, row = way.cross(s), []
        hoop_ = abs(math.sin(k * 0.028 / 0.17 * math.pi))
        for t in range(22):
            a = t * math.tau / 22
            fold = 0.09 * noise.noise(Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, k * 0.33 + seed))) + 0.05 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, k * 0.8 + seed)))
            row.append(c + (s * math.cos(a) + o * math.sin(a)) * r * (1 - 0.05 * hoop_ + fold * (0.4 + hoop_)))
        rings.append(row)
    skin(p, mat, rings, smooth=True, ends=False)


def cover(p, mat, w, wide, high, deep=0.05, corner=0.05, press=True, fix=True):
    """A moulded cover: a rolled rim, a pressing that stiffens it, four screws."""
    pod(p, mat, w, (wide, high, deep), corner, min(0.022, deep * 0.7), 0.004, 4, 4)
    if press:
        loft(p, mat, w @ at(0, 0, deep - 0.0005), [(wide - 0.12, high - 0.12, corner * 0.8, 0.0), (wide - 0.135, high - 0.135, corner * 0.75, 0.006), (wide - 0.15, high - 0.15, corner * 0.7, 0.007)], n=4)
    if fix:
        screws(p, w @ at(0, 0, deep), [(a * (wide / 2 - 0.028), b * (high / 2 - 0.028)) for a in (-1, 1) for b in (-1, 1)], 0.0065)


# --- the hold ------------------------------------------------------------------------------------

def parted(line, lo, hi):
    """What of an arch is on the hatch's side between two heights, taken out of it: what is before that and what after."""
    a = [q for q in line if not (q[0] < -IN + 0.01 and q[1] < hi)]
    b = [q for q in line if q[0] < -IN + 0.01 and q[1] <= lo]
    return a, b


def hold():
    p = Raw("DrayInside")
    line = arch(IN, HIGH, BEND)
    above, _ = parted(line, 0, HATCH[2] + 0.18)
    zs = [AFTER, *[z for z in RINGS if z != 1.30], FOREW]
    for a, b in zip(zs, zs[1:]):
        if a == 0.25:  # the hatch
            sheet(p, "dray_shell", above, a, b)
            pierced(p, "dray_shell", left(0, 0, -0.156), [(a, 0.0), (b, 0.0), (b, HATCH[2] + 0.20), (a, HATCH[2] + 0.20)], [hatch_hole(0.012)], FACES, 0)
        else:
            sheet(p, "dray_shell", line, a, b)
    for z in RINGS:
        ring(p, z, above if z == 1.30 else line)
    # Where the ring at the hatch was cut, a beam over it carries what the ring did, from one whole ring to the next.
    p.box("dray_rib", at(-IN + 0.045, 2.50, 1.30), (0.082, 0.05, 2.10), 0.006)
    # The strips that run fore and aft between the rings.
    for a, b in zip(zs, zs[1:]):
        for y in (0.36, 0.78, 1.20, 1.62, 2.04, 2.46):
            long_(p, "dray_shell", (IN, y, a + 0.01), (IN, y, b - 0.03), (-1, 0, 0))
            if a != 0.25:
                long_(p, "dray_shell", (-IN, y, a + 0.01), (-IN, y, b - 0.03), (1, 0, 0))
        for x in (-1.86, -1.36, -0.46, 0.0, 0.46, 1.36, 1.86):
            long_(p, "dray_shell", (x, HIGH, a + 0.01), (x, HIGH, b - 0.03), (0, -1, 0))
    # The angle her floor is held to her side by.
    for s in (-1, 1):
        for a, b in ([(AFTER, FOREW)] if s > 0 else [(AFTER, 0.40), (2.20, FOREW)]):
            skin(p, "alu", [[Vector((s * (IN - u), v, z)) for u, v in ((0, 0), (0.085, 0), (0.085, 0.004), (0.022, 0.004), (0.022, 0.09), (0, 0.09))] for z in (a, b)])
            for k in range(int((b - a) / 0.21)):
                rivet(p, (s * (IN - 0.022), 0.055, a + 0.1 + k * 0.21), Vector((-s, 0, 0)), 0.007)
    # Her floor: plates a man could lift, and four rails let into it for a load to be locked to.
    rails = (-2.05, -0.72, 0.72, 2.05)
    edges = [-IN, *rails, IN]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        cuts = [AFTER] + [z + (0.11 if i % 2 else 0) for z in (-4.3, -2.6, -0.8, 0.9, 2.5)] + [FOREW]
        for z0, z1 in zip(cuts, cuts[1:]):
            x0, x1 = a + (0.0 if i == 0 else 0.045), b - (0.0 if i == 4 else 0.045)
            p.box("dray_deck", at((x0 + x1) / 2, -0.02, (z0 + z1) / 2), (x1 - x0, 0.04, z1 - z0 - 0.007), 0.002)
            for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
                for z in (z0 + 0.05, z1 - 0.05):
                    q = at(x, 0.0, z)
                    p.lathe("shadow", q, [(0.013, 0.0006), (0, 0.0006)], 10)
                    p.lathe("steel", q, [(0.0105, 0.0008), (0.009, 0.0018), (0.004, 0.0018), (0.0033, 0.0008), (0, 0.0008)], 9)
    for x in rails:
        p.box("shadow", at(x, -0.030, -0.885), (0.09, 0.004, FOREW - AFTER), 0)
        for s in (-1, 1):
            p.box("steel", at(x + s * 0.030, -0.012, -0.885), (0.026, 0.026, FOREW - AFTER), 0.003)
        for k in range(20):  # the bars across it that a hook goes round
            p.box("steel", at(x, -0.014, -5.6 + k * 0.5), (0.036, 0.018, 0.10), 0.003)
    # The two walls across her: one sheet each, ribbed flat on its other side, with a way through.
    w, h, c = DOOR
    way = moved(rounded(w, h, c, 6), 0, h / 2)
    outline = arch(IN - 0.001, HIGH - 0.001, BEND, -0.01)
    for z, s in ((AFTER, 1), (FOREW, -1)):
        m = at(0, 0, z, 0 if s > 0 else 180)
        pierced(p, "dray_shell", m @ at(0, 0, -FACES / 2), outline, [way], FACES, 0)
        sweep(p, "dray_rib", outline, z, [(-0.0, 0.0), (0.05, 0.0), (0.05, 0.004 * s), (0.004, 0.004 * s), (0.004, 0.05 * s), (0.0, 0.05 * s)][::s])
        for x in (-2.15, -1.45, 1.45, 2.15):  # and stiffened, so that air on one side of it alone would not bow it
            skin(p, "dray_shell", [[m @ Vector((x + u, y, v)) for u, v in ((-0.03, 0), (-0.016, 0.022), (0.016, 0.022), (0.03, 0))] for y in (0.10, 2.78 if abs(x) > 2 else 3.30)])
        for y in (2.30, 2.34 + 0.52):
            skin(p, "dray_shell", [[m @ Vector((x, y + u, v)) for u, v in ((0.03, 0), (0.016, 0.018), (-0.016, 0.018), (-0.03, 0))][::-1] for x in (-1.40, 1.40)])
        pierced(p, "dray_rib", m @ at(0, 0, 0.012), moved(rounded(w + 0.30, h + 0.14, c + 0.10, 6), 0, (h + 0.14) / 2 - 0.004), [moved(rounded(w + 0.02, h + 0.01, c, 6), 0, h / 2)], 0.024, 0.004)
        for (x, y), t in spots(moved(rounded(w + 0.24, h + 0.10, c + 0.08, 6), 0, (h + 0.10) / 2), 0.17):
            if y > 0.06:
                rivet(p, m @ Vector((x, y, 0.024)), Vector((0, 0, s)), 0.009)
        lace = [q for q in moved(rounded(w + 0.11, h + 0.055, c + 0.03, 6), 0, (h + 0.055) / 2) if q[1] > 0.05]
        k = max(range(len(lace)), key=lambda i: math.dist(lace[i], lace[(i + 1) % len(lace)]))
        lace = lace[k + 1:] + lace[:k + 1]
        lace = [(lace[0][0], 0.03), *lace, (lace[-1][0], 0.03)]
        roll_ = [m @ Vector((x, y, 0.045)) for x, y in fine(lace, 0.08)]
        p.pipe("dray_pad", roll_, 0.034, 0.05, 11)
        for (x, y), t in spots(lace, 0.13):
            p.lathe("webbing", aim(m @ Vector((x, y, 0.045)), m @ Vector((x + t.x * 0.01, y + t.y * 0.01, 0.045))), [(0.0348, -0.006), (0.0368, -0.004), (0.0368, 0.004), (0.0348, 0.006)], 11)
        p.box("steel", m @ at(0, 0.006, -0.10), (w - 0.02, 0.012, 0.24), 0.003)  # the sill, worn by boots
    return p


def fittings():
    f = Raw("DrayFit")
    # The rails along her sides, each on its brackets from the rings.
    for s, ends in ((1, (-5.6, 3.9)), (-1, (-5.6, -1.75))):
        for y in (0.95, 1.95):
            a, b = ends
            f.pipe("steel", [(s * (IN - 0.02), y, a), (s * 2.60, y, a), (s * 2.60, y, b), (s * (IN - 0.02), y, b)], 0.024, 0.07, 14)
            for z in (a, b):
                f.lathe("steel", at(s * (IN - 0.001), y, z, 0, 0, 90 * s), [(0.055, 0), (0.055, 0.008), (0.030, 0.012), (0.026, 0.02)], 16)
            for z in [q for q in RINGS if a + 0.3 < q < b - 0.3]:
                pierced(f, "dray_rib", at(s * 2.70, y, z + 0.02), soften([(-s * 0.13, -0.028), (-s * 0.13, 0.028), (s * 0.13, 0.08), (s * 0.13, -0.08)][::s], 0.012, 2), [], 0.006, 0)
                f.lathe("dray_rib", at(s * 2.60, y, z + 0.02, 0, FACE), [(0.0245, -0.016), (0.031, -0.016), (0.031, 0.016), (0.0245, 0.016)], 14)
    for k, (s, y, z, long) in enumerate(((1, 1.95, -3.05, 0.86), (1, 0.95, -1.95, 0.62), (1, 1.95, 2.72, 1.02), (1, 0.95, 1.7, 0.70), (-1, 1.95, -3.7, 0.98), (-1, 0.95, -2.2, 0.55))):
        cut_strap(f, (s * 2.60, y, z), (-s, 0, 0), long, k + 3)
    # Quilts, tied to the plate where people rubbed along it on the way through, and nowhere else.
    quilt(f, wall(1, -3.02), 0, 1.55, 0.72, 1.95, 11, tie=0.33, fat=0.034, mat="quilt_grey", z=0.028, deep=0, fine=1.2)
    quilt(f, wall(1, -2.16), 0, 1.55, 0.70, 1.95, 12, tie=0.33, fat=0.034, mat="quilt", z=0.028, deep=0, fallen=("tl", 0.42), fine=1.2)
    quilt(f, wall(-1, -3.02), 0, 1.72, 0.72, 1.60, 13, tie=0.33, fat=0.034, mat="quilt", z=0.028, deep=0, fine=1.2)
    quilt(f, wall(1, 0.78), 0, 0.60, 0.86, 0.80, 14, tie=0.33, fat=0.034, mat="quilt_old", z=0.028, deep=0, fine=1.2)
    # A net for what would not be strapped. Its near end has been let go and hangs.
    knot, cols = {}, 11
    for i in range(cols + 1):
        for j in range(7):
            t, u = i / cols, j / 6
            free = max(0.0, 1 - t * 3.2)
            z = -0.55 + 2.75 * t + free * 0.62
            y = 1.92 - 0.94 * u - free * (0.72 * (1 - u) + 0.10)
            sag = 0.10 * math.sin(math.pi * u) * (1 - free) + free * 0.10 * math.sin(3 * u + 2 * t)
            knot[i, j] = Vector((2.565 - sag - 0.02 * noise.noise(Vector((i, j, 3))), max(0.05, y), z + 0.03 * noise.noise(Vector((i, j, 8)))))
    for i in range(cols + 1):
        ribbon(f, [knot[i, j] for j in range(7)], 0.022, "strap", (0, 0, 1), 0.09)
    for j in range(7):
        ribbon(f, [knot[i, j] + Vector((-0.003, 0, 0)) for i in range(cols + 1)], 0.022, "strap", (0, 1, 0), 0.10)
    for i in range(4, cols + 1, 2):  # its hooks
        for j, y in ((0, 1.95), (6, 0.95)):
            f.lathe("alu", aim(Vector((2.60, y, knot[i, j].z)), Vector((2.60, y, knot[i, j].z + 0.01))), [(0.0245, -0.010), (0.033, -0.010), (0.033, 0.010), (0.0245, 0.010)], 12)
    sock(f, [(2.68, 1.12, 0.55), (2.66, 1.13, 1.0), (2.68, 1.10, 1.62)], 0.085, 9, "cloth")  # and what is in it still: somebody's bed, rolled
    for z, x, y, s in ((0.55, 2.68, 1.12, -1), (1.62, 2.68, 1.10, 1)):  # an end of it: the cloth goes round and round
        turns = [(0.079 - 0.0125 * k + (0.0 if j < 2 else -0.0095), (-0.012, 0.002, 0.002, -0.012)[j]) for k in range(6) for j in range(4)]
        f.lathe("cloth", aim((x, y, z), (x, y, z + s * 0.01)), [(0.085, -0.02), *turns, (0, -0.012)], 22)
    for z in (0.72, 1.42):
        f.lathe("strap", aim((2.67, 1.12, z), (2.67, 1.12, z + 0.01)), [(0.082, -0.016), (0.088, -0.014), (0.088, 0.014), (0.082, 0.016)], 18)
    # Overhead: air from the cabin's box in a cloth duct, warmth for the cabin back in a lagged pipe, and what feeds the lamps.
    sock(f, [(2.02, 3.12, FOREW + 0.02), (2.02, 3.12, 2.6), (2.05, 3.09, 0.6), (2.00, 3.12, -1.2), (2.04, 3.10, -2.45)], 0.125, 2)
    for z in (3.95, 2.38, 0.28, -0.77, -2.40):
        f.lathe("alu", aim((2.03, 3.11, z), (2.03, 3.11, z + 0.01)), [(0.124, -0.012), (0.135, -0.012), (0.135, 0.012), (0.124, 0.012)], 26)
        f.box("alu", at(2.03, 3.32, z), (0.03, 0.19, 0.012), 0.002)
    # It ends in a box that lets the air out aft and down, hung from the roof by two straps.
    f.lathe("alu", aim((2.04, 3.10, -2.44), (2.04, 3.10, -2.43)), [(0.118, -0.03), (0.150, -0.03), (0.150, -0.022), (0.132, -0.016), (0.132, 0.03), (0.118, 0.03)], 26)
    loft(f, "dray_cover", at(2.04, 3.08, -2.46, 180), [(0.30, 0.28, 0.03, 0.0), (0.44, 0.34, 0.02, 0.10), (0.44, 0.34, 0.02, 0.34)], n=3)
    louvres(f, at(2.04, 3.08, -2.80, 180), 0.36, 0.25, 6, "cast_dark")
    louvres(f, at(2.04, 2.91, -2.68, 0, 90), 0.36, 0.17, 4, "cast_dark")
    screws(f, at(2.04, 3.08, -2.80, 180), [(a * 0.203, b * 0.150) for a in (-1, 1) for b in (-1, 1)], 0.006)
    for x in (1.90, 2.18):
        f.box("alu", at(x, 3.335, -2.66), (0.030, 0.17, 0.004), 0.001)
    collar(f, (2.02, 3.12, FOREW), (0, 0, -1), 0.105)
    run(f, [(-2.28, 3.05, AFTER), (-2.28, 3.05, FOREW)], 0.050, "lagging", 0.9, [((-2.28, 3.05, z + 0.03), (0, 0, 1), (-0.12, 0.13, 0)) for z in (-5.15, -3.45, -1.75, 0.25, 2.35)])
    for z, d in ((AFTER, 1), (FOREW, -1)):
        collar(f, (-2.28, 3.05, z), (0, 0, d), 0.055)
        collar(f, (-1.62, 3.25, z), (0, 0, d), 0.045)
    loom(f, [(-1.62, 3.25, AFTER), (-1.60, 3.255, -3.0), (-1.64, 3.25, 0.4), (-1.62, 3.25, FOREW)], 9, 4, 0.040, (0.006, 0.013), tie=0.42)
    for z in RINGS:
        f.box("alu", at(-1.62, 3.306, z + 0.02), (0.13, 0.05, 0.018), 0.002)
    lamps = ((-0.92, -4.72, True), (0.92, -3.88, False), (-0.92, -1.28, False), (0.92, -0.28, True), (-0.92, 2.82, True), (0.92, 1.82, False))
    for x, z, lit in lamps:
        hung_lamp(f, at(x, HIGH - DEEP - 0.045, z, 90), 0.78, lit)
        f.pipe("cable", [(x, HIGH - DEEP - 0.05, z + 0.40), (x, HIGH - 0.045, z + 0.47), (-1.52, HIGH - 0.045, z + 0.47), (-1.60, 3.27, z + 0.47)], 0.0065, 0.04, 8)
    # The hatch's gear: a shaft through her side from the wheel, a box of cogs, and a pinion on the toothed bar the door hangs from.
    m = wall(-1, 2.65, 1.15)
    pod(f, "cast", m, (0.30, 0.34, 0.15), 0.05, 0.03, 0.006, 5, 4)
    screws(f, m @ at(0, 0, 0.15), [(a * 0.115, b * 0.135) for a in (-1, 1) for b in (-1, 1)], 0.009)
    f.lathe("steel", m @ at(0, 0, 0.15, 0, FACE), [(0.052, 0), (0.052, 0.012), (0.036, 0.018), (0.036, 0.034), (0, 0.036)], 6)
    f.tube("steel", (-IN + 0.075, 1.31, 2.65), (-IN + 0.075, 2.56, 2.65), 0.016, 14)
    for y in (1.34, 2.50):
        f.lathe("cast", at(-IN + 0.075, y, 2.65), [(0.017, -0.035), (0.034, -0.035), (0.034, 0.035), (0.017, 0.035)], 18)
        f.box("cast", at(-IN + 0.035, y, 2.65), (0.07, 0.05, 0.09), 0.006)
    f.lathe("steel", at(-IN + 0.075, 2.60, 2.65), [(0, -0.03), (0.055, -0.03), (0.055, 0.03), (0, 0.03)], 14)
    for y in (0.03, 2.62):  # the two tracks it runs in
        f.box("cast_dark", at(-2.86, y, 0.65), (0.15, 0.075, 3.80), 0.008)
        f.box("steel", at(-2.80, y + (0.044 if y < 1 else -0.044), 0.65), (0.026, 0.016, 3.76), 0.003)
    for k in range(94):  # its teeth, that nothing now is there to wear
        f.box("steel", at(-2.795, 2.668, -1.21 + k * 0.040), (0.030, 0.016, 0.018), 0.002)
    for z in (-1.0, 0.0, 2.45):
        nut(f, at(-2.783, 2.62, z, 0, 0, -90), 0.012)
    # A rubber the door shuts on, and by it on both sides something to hold, bare where they were held.
    padded(f, left(0, 0, -0.176), moved(rounded(HATCH[1] + 0.10, HATCH[2] + 0.10, HATCH[3] + 0.05, 7), HATCH[0], HATCH[2] / 2), 0.020, "rubber", 90)
    grab_rail(f, wall(-1, 3.02, 1.30, 0.0) @ at(0, 0, 0, 0, 0, 90), 0.9, "steel", 0.085)
    grab_rail(f, at(0, HIGH - DEEP, 1.36, 0, 90), 1.2, "steel", 0.075)
    # On the walls across her: what puts out a fire, what stops a leak, her switches, and what the load was counted on.
    m = at(1.86, 0, AFTER)
    for y in (0.55, 1.05):
        f.box("strap", m @ at(0, y, 0.10), (0.21, 0.045, 0.21), 0.006)
    f.lathe("drum", m @ at(0, 0.32, 0.115), [(0, 0.0), (0.07, 0.0), (0.095, 0.03), (0.095, 0.78), (0.07, 0.86), (0.035, 0.90), (0.035, 0.94), (0, 0.94)], 28)
    f.lathe("steel", m @ at(0, 1.26, 0.115), [(0, 0), (0.030, 0), (0.030, 0.05), (0, 0.05)], 12)
    f.box("tag_red", m @ at(0.03, 1.325, 0.115, 0, 0, 12), (0.17, 0.022, 0.03), 0.005)
    flex(f, [m @ Vector(v) for v in ((-0.03, 1.285, 0.12), (-0.14, 1.26, 0.13), (-0.16, 0.95, 0.12), (-0.135, 0.62, 0.11))], 0.013)
    m = at(-1.80, 0.98, AFTER)
    cover(f, "dray_cover", m, 0.50, 0.42, 0.17, 0.05)
    for s in (-1, 1):
        f.box("steel", m @ at(s * 0.13, 0.215, 0.12), (0.045, 0.03, 0.05), 0.004)
    m = at(1.80, 1.52, FOREW, 180)
    box(f, m, 0.36, 0.48, 0.13, "dray_cover", 0, 3)
    for k in range(6):
        c = m @ at(-0.10 + 0.10 * (k % 3), 0.06 - 0.13 * (k // 3), 0.13)
        f.lathe("cast_dark", c @ at(pitch=FACE), [(0.022, 0), (0.022, 0.006), (0.012, 0.008)], 14)
        f.box("tag_red" if k == 4 else "steel", c @ at(0, 0.010 if k in (0, 1, 3) else -0.010, 0.016, 0, -28 if k in (0, 1, 3) else 28), (0.010, 0.026, 0.020), 0.003)
    loom(f, [m @ Vector((0, 0.24, 0.06)), m @ Vector((0, 0.75, 0.05)), m @ Vector((0.2, 1.42, 0.05)), m @ Vector((0.6, 1.70, 0.08)), m @ Vector((3.36, 1.72, 0.09))], 5, 6, 0.020, (0.005, 0.009), tie=0.3)
    f.lathe("cast_dark", m @ at(0, 0.235, 0.06), [(0, 0), (0.035, 0), (0.035, 0.025), (0.026, 0.035), (0, 0.035)], 14)
    m = at(-1.80, 1.45, FOREW, 180)  # a board, its clip, two cards under it and a pencil on a string
    shell(f, "alu", m @ at(0, 0, 0.004), (0.30, 0.42, 0.006), 0.012, 0.002)
    f.box("steel", m @ at(0, 0.185, 0.012), (0.12, 0.03, 0.014), 0.003)
    f.pipe("strap", [m @ Vector(v) for v in ((0.13, 0.19, 0.01), (0.17, 0.05, 0.012), (0.165, -0.10, 0.012))], 0.0016, 0.05, 5)
    f.lathe("tag_yellow", m @ at(0.165, -0.17, 0.012), [(0, -0.07), (0.004, -0.055), (0.004, 0.07), (0, 0.07)], 6)
    # Lettering.
    mark(f, at(0, 2.58, AFTER), "load", 0.23)
    mark(f, at(0, 2.36, AFTER), "edge", 0.07)
    mark(f, at(1.10, 1.62, AFTER + 0.001), "lash", 0.20)
    mark(f, at(-1.12, 1.72, AFTER), "straps", 0.085, 4)
    mark(f, at(-1.13, 1.55, AFTER), "twelve", 0.13, 3)
    mark(f, at(-1.80, 0.98, AFTER + 0.18), "leak", 0.115)
    mark(f, at(2.05, 1.42, AFTER), "fire", 0.085)
    mark(f, at(0.0, 2.16, FOREW, 180), "head", 0.09, 3)
    mark(f, at(1.80, 1.70, FOREW - 0.131, 180), "box", 0.050)
    mark(f, at(-1.84, 1.43, FOREW - 0.012, 180), "trips", 0.27, 2)
    mark(f, wall(-1, 2.65, 1.42, 0.0) @ at(0.20, 0.16, 0), "gear", 0.075)
    mark(f, wall(-1, -4.72, 1.52), "tally", 0.16)
    mark(f, wall(1, -4.70, 1.45), "maker", 0.13)
    mark(f, wall(1, 3.70, 2.28), "tag3", 0.035)
    mark(f, wall(1, -1.25, 2.26), "tag6", 0.035)
    mark(f, at(2.02, 2.985, 1.4, 0, 90) @ at(0, 0, 0, 0, 0, 90), "air", 0.045)
    mark(f, at(-2.232, 3.04, 1.2, 90), "hot", 0.040)
    for k, x in enumerate((-2.05, -0.72, 0.72, 2.05), 1):
        mark(f, at(x + 0.16, 0, 3.86, 180, UP), f"rail{k}", 0.13)
        mark(f, at(x + 0.16, 0, -5.70, 0, UP), f"rail{k}", 0.13)
    # Boots came in at the hatch and went forward. None of the marks points out.
    for x, z, turn, much, what in ((-2.35, 1.30, 4, 0.62, "kick1"), (-1.75, 1.50, 30, 0.66, "kick2"), (-1.1, 2.1, 55, 0.62, "kick1"), (-0.35, 3.2, 86, 0.66, "kick2"), (0.05, 3.75, 95, 0.55, "kick1")):
        mark(f, at(x, 0, z, turn, UP), what, much)
    mark(f, at(-1.9, 0, 1.32, 0, UP), "stood1", 0.62, 90)
    mark(f, wall(-1, 3.02, 1.35), "hand1", 0.55)
    mark(f, wall(-1, 2.33, 1.1), "hand2", 0.5)
    for x in (-0.86, 0.86):
        mark(f, at(x, 1.25, FOREW, 180), "hand1", 0.55)
        mark(f, at(x, 1.15, AFTER), "hand2", 0.55)
    return f


def door():
    """The hatch's own leaf. It stands across x and slides to her tail; the face the sun sees is a piece of its own."""
    w, h = HATCH[1] + 0.22, HATCH[2] + 0.18
    outline = lambda g, c: moved(rounded(w - g, h - g, HATCH[3] + 0.09 - c, 7), 0, HATCH[2] / 2)
    p = Raw("DrayHatch")
    q = at(0, 0, 0, 90)
    pierced(p, "alu", q @ at(0, 0, 0.018), outline(0, 0), [], 0.075, 0.012)
    pierced(p, "dray_shell", q @ at(0, 0, 0.058), outline(0.16, 0.05), [], 0.008, 0.003)
    # Ribbed as a lid that has to hold ten tonnes of air is: out from the middle.
    for a in range(12):
        t = math.radians(a * 30 + 15)
        c, s = math.cos(t), math.sin(t)
        far = min((w / 2 - 0.13) / max(abs(c), 1e-6), (h / 2 - 0.13) / max(abs(s), 1e-6))
        mid = Vector((0, HATCH[2] / 2, 0.060))
        skin(p, "dray_shell", [[q @ (mid + Vector((c * d - s * u, s * d + c * u, v))) for u, v in ((-0.022, 0), (-0.011, 0.024 - k * 0.012), (0.011, 0.024 - k * 0.012), (0.022, 0))] for k, d in enumerate((0.17, far * 0.95))])
    p.lathe("dray_shell", q @ at(0, HATCH[2] / 2, 0.058, 0, FACE), [(0.23, 0), (0.21, 0.026), (0.12, 0.034), (0.11, 0.028), (0, 0.028)], 34)
    for (x, y), t in spots([*outline(0.085, 0.03), outline(0.085, 0.03)[0]], 0.16):
        rivet(p, q @ Vector((x, y, 0.0555)), Vector((1, 0, 0)), 0.009)
    grab_rail(p, q @ at(-0.52, 1.20, 0.058, 0, 0, 90), 0.62, "steel", 0.07)
    mark(p, q @ at(0, HATCH[2] / 2, 0.088), "tag5", 0.05)
    mark(p, q @ at(-0.50, 1.20, 0.062), "hand1", 0.5)
    mark(p, q @ at(0.40, 0.33, 0.062), "home", 0.085, 2)
    o = Raw("DrayLeaf")
    q = at(0, 0, 0, -90)
    pierced(o, "hull_pale", q @ at(0, 0, 0.036), outline(0.02, 0.0), [], 0.035, 0.008)
    pierced(o, "hull_pale", q @ at(0, 0, 0.056), outline(0.42, 0.10), [], 0.008, 0.003)
    for (x, y), t in spots([*outline(0.30, 0.08), outline(0.30, 0.08)[0]], 0.20):
        rivet(o, q @ Vector((x, y, 0.0535)), Vector((-1, 0, 0)), 0.010)
    mark(o, q @ at(0, 1.55, 0.062), "number", 0.34)
    mark(o, q @ at(0.0, 0.30, 0.062), "edge", 0.075)
    mark(o, q @ at(0.1, 0.62, 0.062), "rub3", 0.30)
    return p, o


# --- where the two of them sat, and what kept them warm ---------------------------------------------

def bent(x, reach=2.66):
    """How far forward the console stands at x: it bends round whoever stands at it."""
    return 8.28 - 0.34 * (x / reach) ** 2 - 0.10 * (x / reach) ** 6


def toggle(p, w, up_=True, mat="steel"):
    p.lathe("cast_dark", w @ at(pitch=FACE), [(0.009, 0), (0.009, 0.004), (0.005, 0.006)], 8)
    t = w @ at(0, 0, 0.004, 0, -26 if up_ else 26)
    p.lathe(mat, t @ at(pitch=FACE), [(0.0026, 0), (0.0045, 0.020), (0, 0.022)], 7)


def readout(p, w, wide=0.25, high=0.100):
    """A small flat glass that showed one figure, sunk in its own frame. Dead."""
    bezel(p, "cast_dark", w, (wide, high, 0.016), (wide - 0.040, high - 0.036, 0.006), 0.016, 0.004, n=4)
    p.box("screen_dead", w @ at(0, 0, 0.004), (wide - 0.036, high - 0.032, 0.004), 0)
    screws(p, w @ at(0, 0, 0.016), [(s * (wide / 2 - 0.010), 0) for s in (-1, 1)], 0.0032)


def warnings(p, w):
    """Eight small square lamps in a block, what each one warns of written on it. All out; two were for what cannot wait, and are yellow."""
    bezel(p, "cast_dark", w, (0.292, 0.166, 0.014), (0.268, 0.142, 0.004), 0.014, 0.004, n=4)
    p.box("shadow", w @ at(0, 0, 0.002), (0.272, 0.146, 0.004), 0)
    for j in range(2):
        for i in range(4):
            shell(p, "tag_yellow" if (i, j) in ((2, 0), (0, 1)) else "paper", w @ at((i - 1.5) * 0.066, (0.5 - j) * 0.070, 0.007), (0.061, 0.065, 0.008), 0.004, 0.002)
    mark(p, w @ at(0, 0, 0.0115), "warn", 0.264)


def breakers(p, w, seed, r):
    """Sixteen small levers in two rows behind a wire rail that keeps an elbow off them, what each one feeds written over it. Two were tied off."""
    shell(p, "dray_board", w @ at(0, 0, 0.004), (0.92, 0.42, 0.012), 0.02, 0.003)
    screws(p, w @ at(0, 0, 0.010), [(a * 0.44, c * 0.19) for a in (-1, 0, 1) for c in (-1, 1)], 0.005)
    off = {0: (3, 12), 4: (6, 9)}[seed]
    for j in range(2):
        mark(p, w @ at(0, 0.150 - 0.185 * j, 0.0105), f"cb{seed}{j}", 0.036)
        shell(p, "case", w @ at(0, 0.070 - 0.185 * j, 0.010), (0.82, 0.092, 0.010), 0.008, 0.002)
        for k in range(8):
            c = w @ at(-0.35 + 0.10 * k, 0.070 - 0.185 * j, 0.015)
            gone = j * 8 + k in off
            shell(p, "cast_dark", c, (0.046, 0.074, 0.014), 0.004, 0.002)
            p.box("tag_yellow" if gone else "paper", c @ at(0, -0.010 if gone else 0.010, 0.015, 0, 24 if gone else -24), (0.016, 0.026, 0.020), 0.003)
            if gone:
                shell(p, "paper", c @ at(0.012, -0.052, 0.016, 0, -8, r.uniform(-14, 14)), (0.030, 0.052, 0.0012), 0.003, 0)
        p.pipe("steel", [w @ Vector(v) for v in ((-0.405, 0.105 - 0.185 * j, 0.012), (-0.405, 0.105 - 0.185 * j, 0.050), (0.405, 0.105 - 0.185 * j, 0.050), (0.405, 0.105 - 0.185 * j, 0.012))], 0.0035, 0.015, 8)


def console(p):
    """One long board that bends round the two who stood at it, drawn in five flats: glass above, switches below, a lip to hold on by."""
    r = random.Random(17)

    def along(mat, prof, turns=24, reach=2.66):
        """A closed section (how far back from the bend, height) carried from side to side."""
        skin(p, mat, [[Vector((x, y, bent(x) - b)) for b, y in prof] for x in (-reach + 2 * reach * k / turns for k in range(turns + 1))])
    along("dray_shell", [(0.02, 0.0), (0.02, 0.84), (0.36, 0.84), (0.36, 0.10), (0.30, 0.10), (0.30, 0.0)][::-1])  # its foot, set back
    along("dray_cover", [(0.02, 0.83), (0.02, 0.985), (0.70, 0.945), (0.755, 0.93), (0.775, 0.90), (0.76, 0.87), (0.70, 0.83)][::-1])  # the shelf forearms lay on
    along("rubber", [(0.775 + 0.022 * math.cos(k * math.tau / 10), 0.915 + 0.030 * math.sin(k * math.tau / 10)) for k in range(10)])
    along("dray_board", [(0.02, 0.98), (0.02, 1.98), (0.12, 1.98), (0.12, 1.42), (0.42, 0.98)][::-1])  # the board itself: flat above, sloped below
    along("dray_cover", [(0.02, 1.90), (0.02, 2.02), (0.30, 2.00), (0.335, 1.985), (0.335, 1.955), (0.12, 1.90)][::-1])  # and a brow, to keep the lamp off the glass
    slope = math.degrees(math.atan2(0.30, 0.44))
    for i, x in enumerate((-2.08, -1.04, 0.0, 1.04, 2.08)):
        turn = math.degrees(math.atan2(-(bent(x + 0.3) - bent(x - 0.3)), 0.6))
        w = at(x, 0, bent(x), 180 + turn)  # square to the board there, so that neither end of it goes in
        # The board bends and what is on it is flat, so its ends would go into the board: it stands off that far, on a shallow box.
        off = 0.036 if i in (0, 4) else 0.014
        up_ = w @ at(0, 1.665, 0.122 + off)
        lo = w @ at(0, 1.20, 0.274, 0, -slope) @ at(0, 0, off)
        for face, high in ((up_, 0.40), (lo, 0.42)):
            for u, wide in (((-0.20, 0.44),) if face is lo and i == 0 else ((0, 0.90),)):
                p.box("cast_dark", face @ at(u, 0, -0.034), (wide, high, 0.066), 0.002)
        # Upper: glass. Each its own bezel, sunk, dead.
        if i in (1, 3):
            shell(p, "dray_board", up_ @ at(0, 0, 0.002), (0.98, 0.44, 0.012), 0.02, 0.003)
            for sx in (-1, 1):
                b = up_ @ at(sx * 0.245, 0.0, 0.008)
                bezel(p, "cast_dark", b, (0.45, 0.35, 0.03), (0.38, 0.28, 0.02), 0.022, 0.006, n=4)
                p.box("screen_dead", b @ at(0, 0, 0.004), (0.384, 0.284, 0.004), 0)
                screws(p, b @ at(0, 0, 0.016), [(a * 0.207, c * 0.157) for a in (-1, 1) for c in (-1, 1)], 0.004)
            if i == 1:  # the one somebody gave up on
                mark(p, up_ @ at(-0.245, 0.01, 0.016), "dead", 0.13, 5)
        elif i == 2:
            shell(p, "dray_board", up_ @ at(0, 0, 0.002), (0.98, 0.44, 0.012), 0.02, 0.003)
            for k, x_ in enumerate((-0.345, -0.065)):
                readout(p, up_ @ at(x_, 0.115, 0.008))
                mark(p, up_ @ at(x_, 0.043, 0.0085), ("off", "closing")[k], 0.024)
            warnings(p, up_ @ at(0.30, 0.098, 0.008))
            for k in range(8):
                fit.gauge(p, up_ @ at(-0.40 + 0.075 * k, -0.105, 0.008), 0, 0.17)
            p.box("dray_cover", up_ @ at(0.32, -0.105, 0.010), (0.22, 0.17, 0.006), 0.002)
            mark(p, up_ @ at(0.32, -0.105, 0.014), "cast", 0.155, -1)
        else:
            breakers(p, up_, i, r)
        # Lower: switches in groups, the group's name over them, and room left between.
        if i in (1, 2, 3):
            shell(p, "case", lo @ at(0, 0, 0.004), (0.98, 0.46, 0.012), 0.02, 0.003)
            screws(p, lo @ at(0, 0, 0.010), [(a * 0.465, c * 0.205) for a in (-1, 0, 1) for c in (-1, 1)], 0.005)
            mark(p, lo @ at(-0.16, 0.02, 0.0105), ("panel1", "panel2", "panel3")[i - 1], 0.27)
            for j in range(2):
                for k in range(4):
                    if (i, j, k) == (3, 1, 1):  # behind a guard, that one
                        p.box("tag_yellow", lo @ at(-0.16 + (k - 1.5) * 0.155, 0.028 - j * 0.135, 0.022), (0.036, 0.055, 0.026), 0.004)
                        continue
                    toggle(p, lo @ at(-0.16 + (k - 1.5) * 0.155 - 0.022, 0.028 - j * 0.135, 0.010), r.random() < 0.4)
                    toggle(p, lo @ at(-0.16 + (k - 1.5) * 0.155 + 0.022, 0.028 - j * 0.135, 0.010), r.random() < 0.6)
            for k in range(2):
                knob(p, lo @ at(0.26 + 0.12 * k, 0.09, 0.010), 0.026, "cast_dark", "alu")
            louvres(p, lo @ at(0.32, -0.08, 0.010), 0.22, 0.13, 5, "cast_dark")
        elif i == 0:  # what was reckoned here: keys, one glass, and a sheaf of papers under a clip beside them
            shell(p, "case", lo @ at(-0.20, 0, 0.004), (0.46, 0.44, 0.012), 0.02, 0.003)
            screws(p, lo @ at(-0.20, 0, 0.010), [(a * 0.205, c * 0.195) for a in (-1, 1) for c in (-1, 1)], 0.005)
            readout(p, lo @ at(-0.20, 0.135, 0.010), 0.34, 0.092)
            for k in range(20):
                shell(p, "tag_yellow" if k == 19 else "paper" if k % 5 != 4 else "dray_cover", lo @ at(-0.348 + 0.074 * (k % 5), 0.040 - 0.060 * (k // 5), 0.014), (0.058, 0.046, 0.012), 0.006, 0.003)
            for k in range(5):
                shell(p, "paper", lo @ at(0.235 + 0.004 * (k % 3), -0.005 - 0.004 * k, 0.003 - off + 0.0016 * k, 0, 0, r.uniform(-2.5, 2.5)), (0.25, 0.35, 0.0012), 0.003, 0)
            shell(p, "steel", lo @ at(0.235, 0.165, 0.014 - off), (0.16, 0.034, 0.010), 0.006, 0.003)
            mark(p, lo @ at(0.237, -0.03, 0.0125 - off), "trips", 0.235, 1.5)
        else:  # and what was thrown now and then: two rows more of switches, and a socket for a lead
            shell(p, "case", lo @ at(0, 0, 0.004), (0.90, 0.44, 0.012), 0.02, 0.003)
            screws(p, lo @ at(0, 0, 0.010), [(a * 0.425, c * 0.195) for a in (-1, 0, 1) for c in (-1, 1)], 0.005)
            mark(p, lo @ at(-0.12, 0.02, 0.0105), "panel4", 0.27)
            for k in range(8):
                toggle(p, lo @ at(-0.12 + (k % 4 - 1.5) * 0.155, 0.028 - k // 4 * 0.135, 0.010), k in (0, 1, 5))
            for k in range(2):
                p.lathe("steel", lo @ at(0.33, 0.09 - 0.17 * k, 0.010, 0, FACE), [(0.046, 0), (0.046, 0.004), (0.034, 0.006), (0.034, 0.020), (0.028, 0.020), (0.026, 0.004), (0, 0.004)], 22)
    # What she was flown by: a grip for each hand of each of them, on a boot, with a rest for the wrist.
    for x in (-0.98, -0.46, 0.46, 0.98):
        w = at(x, 0.945, bent(x) - 0.56, 180, 3)
        shell(p, "cast_dark", w @ at(0, 0.004, 0, 0, UP), (0.15, 0.17, 0.016), 0.03, 0.004)
        for k in range(5):
            p.lathe("rubber", w @ at(0, 0.012 + k * 0.012, 0), [(0.050 - k * 0.006, 0), (0.054 - k * 0.006, 0.006), (0.044 - k * 0.006, 0.012)], 18)
        lean = w @ at(0, 0.06, 0, 0, -6, r.uniform(-3, 3))
        loft(p, "dray_pad", lean @ at(0, 0, 0, 0, UP), [(0.030, 0.034, 0.013, 0.0), (0.036, 0.046, 0.016, 0.03), (0.034, 0.042, 0.016, 0.07), (0.040, 0.052, 0.018, 0.115), (0.034, 0.044, 0.016, 0.135), (0.018, 0.026, 0.008, 0.142)], n=4)
        p.lathe("tag_red", lean @ at(0, 0.145, 0), [(0, -0.01), (0.010, -0.01), (0.010, 0.004), (0, 0.006)], 12)
        loft(p, "dray_pad", w @ at(0, 0.012, 0.135, 0, UP), [(0.11, 0.075, 0.03, 0), (0.115, 0.08, 0.03, 0.02), (0.09, 0.055, 0.02, 0.036)], n=4)
    # On the shelf between them a book of what to do, held open by its own wire, and a card or two under a strip by whoever stood there.
    for x, z_, turn, w_, h_, what in ((-0.075, 0.42, 176, 0.145, 0.205, "lash"), (0.078, 0.42, 183, 0.145, 0.205, None), (1.52, 0.36, 171, 0.150, 0.105, "leak"), (-1.62, 0.40, 188, 0.140, 0.190, "cast")):
        m = at(x, 0.0, bent(x) - z_) @ at(0, 0.968, 0, turn, UP + 3)
        shell(p, "paper", m, (w_, h_, 0.007 if abs(x) < 0.2 else 0.002), 0.003, 0.001)
        if what:
            mark(p, m @ at(0, 0, 0.004 if abs(x) < 0.2 else 0.0015), what, h_ * (0.36 if what == "lash" else 0.80 if what == "cast" else 0.45))
    for k in range(13):
        p.lathe("steel", at(0.0, 0.974, bent(0) - 0.42 + (k - 6) * 0.015, 0, FACE), [(0.0075, -0.0012), (0.0092, -0.0012), (0.0092, 0.0012), (0.0075, 0.0012)], 12)
    for s in (-1, 1):  # a cheek at each end, that takes it into her side
        loft(p, "dray_cover", at(s * 2.74, 0, 0, -90 * s), [(1.10, 2.02, 0.16, 0.0, s * 7.94, 1.01), (1.10, 2.02, 0.16, 0.06, s * 7.94, 1.01), (1.07, 1.99, 0.14, 0.08, s * 7.94, 1.01)], n=6)


def stand(p, x, z, seed):
    """She was flown standing: a plate for the boots, two tubes up out of it, and at the top of them a dished back to be strapped against."""
    q = at(x, 0, z, 0, -8)
    f = at(x, 0, z - 0.15)
    shell(p, "cast", f @ at(0, 0.010, 0, 0, UP), (0.40, 0.40, 0.020), 0.07, 0.005)
    for a in (-1, 1):
        for b in (-1, 1):
            nut(p, f @ at(a * 0.155, 0.020, b * 0.155), 0.011)
        foot, top = Vector((x + a * 0.075, 0.02, z - 0.17)), q @ Vector((a * 0.105, 1.30, -0.085))
        p.pipe("alu", [foot, foot + Vector((0, 0.10, 0.0)), q @ Vector((a * 0.105, 0.60, -0.10)), top], 0.021, 0.10, 14)
        p.lathe("cast", aim(top, top + (q.to_3x3() @ Vector((0, 1, 0)))), [(0.0212, -0.012), (0.0236, -0.012), (0.0236, 0.004), (0.017, 0.010), (0, 0.011)], 14)  # stopped with a plug
        p.lathe("cast", at(*foot), [(0.022, 0), (0.040, 0), (0.040, 0.010), (0.028, 0.040), (0.022, 0.044)], 18)
        for y in (0.86, 1.22):
            p.box("cast", q @ at(a * 0.105, y, -0.062), (0.055, 0.045, 0.055), 0.005)
    for y in (0.42, 0.98):
        p.tube("alu", q @ Vector((-0.105, y, -0.095)), q @ Vector((0.105, y, -0.095)), 0.013, 12)
    side = [(0.17, 0.74), (0.20, 0.80), (0.20, 0.96), (0.215, 1.12), (0.26, 1.28), (0.275, 1.40), (0.24, 1.49), (0.13, 1.53)]
    back = soften(side + [(-a, b) for a, b in reversed(side)], 0.05, 4)
    slots = [moved(rounded(0.05, 0.20, 0.022, 3), s * 0.055, y) for s in (-1, 1) for y in (0.98,)] + [moved(rounded(0.20, 0.05, 0.022, 3), 0, 1.36)]
    pierced(p, "dray_shell", q @ at(0, 0, -0.030), back, slots, 0.010, 0.003)
    p.pipe("dray_rib", [q @ Vector((a, b, -0.036)) for a, b in [*back[::2], back[0], back[2]]], 0.0125, None, 10)  # its rim, rolled over a wire
    for s in (-1, 1):  # pressed ribs up the back of it, and a doubler where the tubes take hold
        loft(p, "dray_shell", q @ at(s * 0.165, 1.13, -0.034, 0, 180), [(0.050, 0.46, 0.022, 0.0), (0.038, 0.44, 0.016, 0.012), (0.020, 0.41, 0.009, 0.016)], n=4)
        for y in (0.86, 1.22):
            shell(p, "alu", q @ at(s * 0.105, y, -0.038), (0.095, 0.090, 0.006), 0.012, 0.002)
            screws(p, q @ at(s * 0.105, y, -0.0405, 180), [(a * 0.036, b * 0.034) for a in (-1, 1) for b in (-1, 1)], 0.004)
    if x < 0:  # one of them hung a pouch on theirs, and the other mended a crack
        pod(p, "webbing", q @ at(0, 1.13, -0.040, 180), (0.125, 0.17, 0.030), 0.015, 0.012, 0.003, 4, 3)
        shell(p, "webbing", q @ at(0, 1.185, -0.073, 180), (0.130, 0.075, 0.004), 0.008, 0.001)
        shell(p, "paper", q @ at(0.02, 1.25, -0.060, 180, 0, 7), (0.070, 0.090, 0.002), 0.003, 0)
    else:
        shell(p, "alu", q @ at(0.02, 1.47, -0.037, 180, 0, 24), (0.150, 0.055, 0.003), 0.008, 0.001)
        for k in range(5):
            rivet(p, q @ at(0.02, 1.47, -0.038, 180, 0, 24) @ Vector((-0.058 + 0.029 * k, 0.016 if k % 2 else -0.016, 0)), q.to_3x3() @ Vector((0, 0, -1)), 0.004)
    for y, w, h in ((0.86, 0.32, 0.19), (1.08, 0.33, 0.20), (1.33, 0.42, 0.24)):
        pod(p, "dray_pad", q @ at(0, y, -0.022), (w, h, 0.075), 0.08, 0.055, 0.010, 6, 5)
        for s in (-1, 1):
            nut(p, q @ at(s * w * 0.36, y, -0.038, 180, FACE), 0.007)
    pod(p, "dray_pad", q @ at(0, 0.70, 0.05, 0, UP), (0.34, 0.20, 0.07), 0.08, 0.045, 0.010, 6, 4)
    p.box("cast", q @ at(0, 0.685, -0.01), (0.24, 0.022, 0.13), 0.004)
    for s in (-1, 1):  # the harness, over the shoulder and left hanging
        end = 0.34 if s * x > 0 else 0.20
        path = ((1.18, -0.042), (1.44, -0.050), (1.535, -0.048), (1.560, -0.015), (1.545, 0.045), (1.46, 0.085), (1.36, 0.100), (1.36 - end * 0.5, 0.112), (1.36 - end, 0.10 + 0.03 * s))
        ribbon(p, [q @ Vector((s * 0.115, y, d)) for y, d in path], 0.045, "webbing", q.to_3x3() @ Vector((1, 0, 0)), 0.035)
        buckle(p, q @ at(s * 0.115, 1.36 - end * 0.6, 0.113), 0.045)
        nut(p, q @ at(s * 0.115, 1.20, -0.044, 180, FACE), 0.009)


def cabin():
    p = Raw("DrayCabin")
    back, fore, high, c = 4.29, 8.34, 2.56, 0.34
    line = arch(IN, high, c)
    over, _ = parted(line, 0, 2.20)
    for a, b in ((back, 5.45), (5.45, 6.95), (6.95, fore)):
        if b == 6.95:
            sheet(p, "dray_shell", over, a, b, bow=0.002)
            pierced(p, "dray_shell", left(0, 0, -0.156), [(a, 0), (b, 0), (b, 2.23), (a, 2.23)], [pane_hole(0.012)], FACES, 0)
        else:
            sheet(p, "dray_shell", line, a, b, bow=0.002)
    pierced(p, "dray_shell", at(0, 0, fore, 180), line, [], 0.01, 0)
    way = moved(rounded(*DOOR, 6), 0, DOOR[1] / 2)
    pierced(p, "dray_shell", at(0, 0, back - 0.004), line, [way], 0.008, 0)
    lace = moved(rounded(DOOR[0] + 0.11, DOOR[1] + 0.055, DOOR[2] + 0.03, 6), 0, (DOOR[1] + 0.055) / 2)
    pierced(p, "dray_rib", at(0, 0, back + 0.010), moved(rounded(DOOR[0] + 0.30, DOOR[1] + 0.14, DOOR[2] + 0.1, 6), 0, (DOOR[1] + 0.14) / 2 - 0.004), [way], 0.020, 0.004)
    padded(p, at(0, 0, back + 0.040), lace, 0.034)
    # Two of her rings are bare, the rest is lined: panels stuffed and stitched, each let in between its neighbours with a finger's gap.
    for z in (5.40, 7.00):
        ring(p, z, line, 0.07, 0.05)
    lined = lambda m, w, h, seed: quilt(p, m, 0, 0, w, h, seed, tie=0.42, fat=0.030, mat="dray_lining", z=0.014, deep=0, sag=0.004, fine=1.3)
    for k, (z, w) in enumerate(((4.84, 0.92), (6.22, 1.42), (7.62, 1.10))):
        lined(wall(1, z, 1.62), w, 1.14, 40 + k)
        for i, x in enumerate((-1.92, 0.0, 1.92)):
            lined(at(x, high, z, 0, 90), 1.84 if i != 1 else 1.90, w, 50 + k * 3 + i)
    lined(wall(-1, 7.62, 1.62), 1.10, 1.14, 60)
    lined(wall(-1, 6.22, 0.62), 1.42, 0.86, 61)
    for s in (-1, 1):
        lined(at(s * 1.86, 1.62, back), 1.55, 1.14, 63 + s)
        cover(p, "dray_cover", at(s * 1.88, 0.52, back), 1.50, 0.80, 0.035, 0.06)
    for z, w in ((4.84, 0.96), (7.62, 1.12)):
        cover(p, "dray_cover", wall(-1, z, 0.52), w, 0.80, 0.035, 0.06)
    cover(p, "dray_cover", wall(1, 7.62, 0.52), 1.12, 0.80, 0.035, 0.06)
    cover(p, "dray_cover", wall(1, 4.70, 0.52), 0.66, 0.80, 0.035, 0.06)
    p.box("crew_floor", at(0, -0.02, (back + fore) / 2), (IN * 2, 0.04, fore - back), 0)
    for x in (-1.46, 1.46):
        p.box("shadow", at(x, 0.0004, (back + fore) / 2), (0.006, 0.0008, fore - back), 0)
    for s in (-1, 1):
        skin(p, "alu", [[Vector((s * (IN - u), v, z)) for u, v in ((0, 0), (0.05, 0), (0.05, 0.004), (0.004, 0.004), (0.004, 0.08), (0, 0.08))] for z in (back, fore)])
    console(p)
    stand(p, -0.72, 6.95, 1), stand(p, 0.72, 6.95, 2)
    # The window: deep, its rim laced over, a bar each side of it that two hands wore bare.
    z, y, w, h, cc = PANE
    m = left(z, y, -0.156)
    ow = lambda g, d: (w + g, h + g, cc + d)
    bezel(p, "dray_rib", m, ow(0.28, 0.12), ow(0.02, 0.0), 0.060, 0.016, n=6)
    padded(p, m @ at(0, 0, 0.066), rounded(w + 0.15, h + 0.15, cc + 0.06, 7), 0.030)
    for (a, b), t in spots(rounded(w + 0.25, h + 0.25, cc + 0.11, 7), 0.16):
        rivet(p, m @ Vector((a, b, 0.052)), Vector((1, 0, 0)), 0.008)
    loft(p, "cast_dark", left(z, y, -0.16), [(w + 0.03, h + 0.03, cc, 0.0), (w + 0.03, h + 0.03, cc, 0.15)], ends=False, n=7)
    p.box("kettle_glass", at(-3.045, y, z), (0.02, h + 0.02, w + 0.02), 0)
    for s in (-1, 1):
        grab_rail(p, m @ at(s * (w / 2 + 0.235), 0, 0.0, 0, 0, 90), 0.56, "steel", 0.095)
    # By it a hook the size of the ring on a cup.
    hk = wall(-1, 5.33, 1.36, 0.05)
    shell(p, "alu", hk @ at(0, 0, 0.004), (0.05, 0.08, 0.006), 0.008, 0.002)
    p.pipe("crew_bronze", [hk @ Vector(v) for v in ((0, 0.015, 0.006), (0, 0.012, 0.045), (0, -0.020, 0.060), (0, -0.028, 0.078), (0, -0.008, 0.090))], 0.0045, 0.016, 8)
    # What kept two people breathing: a fan, two cans that take out what they breathe out, and oxygen beside it. LM and Mir both had one like it.
    m = wall(-1, 4.80, 1.55)
    pod(p, "dray_cover", m, (0.74, 0.86, 0.23), 0.09, 0.05, 0.008, 6, 5)
    for s, gone in ((-1, False), (1, True)):  # square tins, as Apollo's command ship had, each pushed into a box of its own
        c_ = m @ at(s * 0.170, 0.16, 0.210)
        bezel(p, "dray_cover", c_, (0.300, 0.340, 0.030), (0.250, 0.290, 0.012), 0.052, 0.012, n=5)
        if gone:  # one was drawn, and nothing was put in its place
            p.box("shadow", c_ @ at(0, 0, 0.016), (0.254, 0.294, 0.004), 0)
            for k in range(6):
                p.box("alu", c_ @ at(-0.105 + 0.042 * k, 0, 0.021), (0.0035, 0.290, 0.006), 0)
            for k in range(2):
                p.box("alu", c_ @ at(0, -0.048 + 0.096 * k, 0.0205), (0.250, 0.0035, 0.005), 0)
        else:
            shell(p, "alu", c_ @ at(0, 0, 0.030), (0.242, 0.282, 0.030), 0.010, 0.004)
            shell(p, "alu", c_ @ at(0, -0.040, 0.046), (0.190, 0.150, 0.004), 0.012, 0.0018)
            for a in (-1, 1):  # the strap it is pulled out by
                shell(p, "steel", c_ @ at(a * 0.072, 0.085, 0.048), (0.034, 0.040, 0.007), 0.006, 0.002)
            ribbon(p, [c_ @ Vector(v) for v in ((-0.080, 0.085, 0.054), (-0.050, 0.083, 0.066), (0.0, 0.080, 0.073), (0.050, 0.083, 0.066), (0.080, 0.085, 0.054))], 0.024, "tag_red", c_.to_3x3() @ Vector((0, 1, 0)), 0.03)
    louvres(p, m @ at(-0.14, -0.24, 0.228), 0.30, 0.18, 6, "cast_dark")
    for x_ in (0.15, 0.23):  # how much each tin had left to give
        fit.gauge(p, m @ at(x_, -0.18, 0.2285), 0, 0.17)
    mark(p, m @ at(0.19, -0.315, 0.2305), "scrub", 0.085)
    sock(p, [m @ Vector(v) for v in ((0.0, 0.42, 0.11), (0.0, 0.56, 0.115), (0.01, 0.70, 0.17), (0.01, 0.82, 0.33), (0.0, 0.94, 0.40), (0.0, 1.03, 0.41))], 0.085, 5)
    c_ = m @ at(0, 0.945, 0.40, 0, 90)  # up through a plate in the lining, to the hold
    shell(p, "dray_cover", c_ @ at(0, 0, 0.0), (0.34, 0.34, 0.012), 0.03, 0.004)
    screws(p, c_ @ at(0, 0, 0.006), [(a * 0.145, b * 0.145) for a in (-1, 1) for b in (-1, 1)], 0.006)
    p.lathe("alu", c_ @ at(0, 0, 0.004, 0, FACE), [(0.084, 0), (0.118, 0), (0.118, 0.008), (0.096, 0.014), (0.096, 0.045), (0.084, 0.045)], 28)
    p.lathe("alu", m @ at(0, 0.435, 0.11), [(0.084, -0.01), (0.112, -0.01), (0.112, 0.004), (0.095, 0.010), (0.095, 0.045), (0.084, 0.045)], 28)
    for k, x in enumerate((-0.17, 0.17)):
        b = m @ at(x, -1.32, 0.17)
        p.lathe("hull_plate" if k else "drum", b, [(0, 0), (0.06, 0), (0.095, 0.05), (0.105, 0.12), (0.105, 0.52), (0.09, 0.60), (0.05, 0.655), (0.028, 0.67), (0.028, 0.72), (0, 0.72)], 28)
        p.lathe("steel", b @ at(0, 0.70, 0), [(0, 0), (0.030, 0), (0.030, 0.05), (0, 0.05)], 6)
        p.lathe("tag_red", b @ at(0, 0.765, 0), [(0, 0), (0.036, 0), (0.036, 0.014), (0, 0.014)], 10)
        flex(p, [b @ Vector(v) for v in ((0.02, 0.725, 0.02), (0.05, 0.75, 0.06), (0.03, 0.84, 0.05), (0.0, 0.92, 0.02))], 0.010)
        for y_ in (0.17, 0.45):
            p.lathe("strap", b @ at(0, y_, 0), [(0.105, -0.018), (0.110, -0.017), (0.110, 0.017), (0.105, 0.018)], 26)
    # A bench, a locker under it, and somebody's bed rolled up on the end.
    m = at(2.50, 0, 6.05, -90)
    loft(p, "dray_cover", m @ at(0, 0.0, 0, 0, UP), [(2.04, 0.74, 0.05, 0.05), (2.04, 0.74, 0.05, 0.42), (2.02, 0.72, 0.045, 0.435)], n=4)
    p.box("shadow", m @ at(0, 0.025, 0), (1.98, 0.05, 0.68), 0)
    for k, x in enumerate((-0.67, 0.0, 0.67)):
        shell(p, "dray_cover", m @ at(x, 0.235, 0.373), (0.63, 0.32, 0.012), 0.03, 0.003)
        p.box("shadow", m @ at(x, 0.235, 0.3665), (0.645, 0.335, 0.002), 0)
        shell(p, "cast_dark", m @ at(x, 0.330, 0.380), (0.13, 0.034, 0.004), 0.012, 0.001)
        p.box("steel", m @ at(x, 0.333, 0.388), (0.10, 0.010, 0.012), 0.003)
        for s in (-1, 1):
            p.lathe("steel", m @ at(x + s * 0.22, 0.078, 0.380, 0, 0, 90), [(0, -0.035), (0.007, -0.035), (0.007, 0.035), (0, 0.035)], 8)
    for x, w_ in ((-0.51, 1.0), (0.51, 1.0)):
        loft(p, "crew_pad", m @ at(x, 0.435, 0, 0, UP), [(w_ - 0.02, 0.68, 0.05, 0.0), (w_, 0.70, 0.06, 0.02), (w_, 0.70, 0.06, 0.06), (w_ - 0.03, 0.66, 0.05, 0.085), (w_ - 0.16, 0.52, 0.05, 0.092)], n=5)
    sock(p, [m @ Vector(v) for v in ((-0.86, 0.66, -0.28), (-0.85, 0.665, 0.0), (-0.86, 0.66, 0.29))], 0.125, 7, "crew_wool")
    for d in (-0.16, 0.17):
        p.lathe("webbing", m @ at(-0.855, 0.662, d, 0, FACE), [(0.120, -0.018), (0.128, -0.016), (0.128, 0.016), (0.120, 0.018)], 22)
    for x in (-0.3, 0.45):  # what held whoever sat there to it
        ribbon(p, [m @ Vector(v) for v in ((x, 0.44, -0.33), (x + 0.02, 0.545, -0.20), (x + 0.05, 0.535, 0.10), (x - 0.02, 0.53, 0.30), (x + 0.03, 0.42, 0.385), (x + 0.05, 0.20, 0.40))], 0.045, "webbing", m.to_3x3() @ Vector((1, 0, 0)))
    # One mitten.
    g = m @ at(0.55, 0.532, 0.02, 28)
    loft(p, "crew_wool", g @ at(0, 0, 0, 0, 0), [(0.075, 0.020, 0.009, -0.09, 0, 0.014), (0.085, 0.030, 0.014, -0.05, 0, 0.018), (0.098, 0.036, 0.016, 0.02, 0, 0.020), (0.090, 0.032, 0.015, 0.07, 0, 0.018), (0.050, 0.018, 0.008, 0.105, 0, 0.014)], n=4)
    loft(p, "crew_wool", g @ at(0.045, 0, -0.01, 48), [(0.030, 0.020, 0.009, 0.0, 0, 0.014), (0.036, 0.026, 0.012, 0.03, 0, 0.016), (0.022, 0.016, 0.007, 0.065, 0, 0.012)], n=3)
    # Hoses for two suits, coiled where they were hung.
    for s, x in ((0, 0.95), (1, 1.32)):
        m2 = at(x + 0.55, 1.66, back + 0.06)
        shell(p, "steel", m2 @ at(0, 0.10, -0.01), (0.05, 0.10, 0.02), 0.01, 0.003)
        p.pipe("steel", [m2 @ Vector(v) for v in ((0, 0.09, 0), (0, 0.07, 0.07), (0, 0.11, 0.09))], 0.007, 0.02, 8)
        pts = [m2 @ Vector((0.17 * math.sin(a) * (1 + 0.05 * math.sin(a * 0.37)), 0.07 - 0.19 * (1 - math.cos(a)) * (1 + 0.04 * math.sin(a * 0.6 + s)), 0.022 + 0.0085 * a / 2)) for a in (k * math.tau / 14 for k in range(40))]
        flex(p, pts, 0.014, "cable_pale" if s else "rubber", False)
        mark(p, m2 @ at(0, 0.10, 0.001), f"hose{s + 1}", 0.032)
    hung_lamp(p, at(-0.5, high - 0.075, 6.2, 90), 1.0, True, "alu", "strip_warm")
    p.pipe("cable", [(-0.5, high - 0.08, 5.72), (-0.5, high - 0.03, 5.60), (-0.5, high - 0.045, 5.43), (-1.62, high - 0.045, 5.43), (-1.9, high - 0.045, 5.43), (-1.9, high - 0.045, back)], 0.007, 0.04, 8)
    grab_rail(p, at(0.75, high - 0.07, 5.43, 0, 90), 1.0, "steel", 0.075)
    for s in (-1, 1):
        mark(p, at(s * 0.72 + (0.07 if s > 0 else 0), 0.0, 7.12 if s < 0 else 7.20, 0, UP), "stood1" if s < 0 else "stood2", 0.55 if s < 0 else 0.38, 0 if s < 0 else 165)
    mark(p, at(0.0, 0.0, 5.0, 90, UP), "kick2", 0.6)
    mark(p, wall(-1, 5.18, 1.18, 0.0), "cup", 0.045, 3)
    mark(p, m @ at(0.67, 0.18, 0.380), "tag2", 0.03)
    for s in (-1, 1):
        mark(p, left(z + s * (w / 2 + 0.30), y - 0.02, -0.12), "hand1" if s < 0 else "hand2", 0.44)
    return p


def plant():
    """What kept her warm needs keeping off people: tall castings of wax and lead, each with its number, for they go back only one way."""
    p, r = Raw("DrayPlant"), random.Random(8)
    face, back, fore, high = 1.71, -9.16, -6.12, 2.50
    n = 1

    def course(m, x0, x1):
        nonlocal n
        count = round((x1 - x0) / 0.43)
        wide = (x1 - x0) / count
        for j in range(2):
            for i in range(count):
                x, y, out = x0 + (i + 0.5) * wide, 0.625 + 1.25 * j, r.uniform(-0.005, 0.005)
                q = m @ at(x, y, 0)
                w, h = wide - 0.006, 1.244
                # Fifty years beside her plant browned the wax that was nearest it. One was changed since.
                near = (q @ Vector((0, 0, 0)) - Vector((0, 0.55, -7.9))).length
                mat = "dray_block_new" if n == 12 else "dray_block_old" if near + r.uniform(-0.12, 0.12) < 1.42 else "dray_block"
                loft(p, mat, q, [(w, h, 0.020, -0.12), (w, h, 0.020, out - 0.016), (w - 0.010, h - 0.010, 0.020, out - 0.005), (w - 0.032, h - 0.032, 0.020, out)], n=3)
                for u in (-0.125, 0.125):  # the two threaded holes it was let down by
                    p.lathe("steel", q @ at(u, 0.545, out, 0, FACE), [(0.021, 0.0), (0.021, 0.0016), (0.013, 0.0016), (0.012, 0.0004)], 16)
                    p.lathe("shadow", q @ at(u, 0.545, out, 0, FACE), [(0.0125, 0.0006), (0, 0.0006)], 12)
                mark(p, q @ at(-wide / 2 + 0.085, -0.53, out), f"b{n}", 0.070)
                n += 1
    course(at(-face, 0, (back + fore) / 2, 90), -(fore - back) / 2, (fore - back) / 2)
    course(at(face, 0, (back + fore) / 2, -90), -(fore - back) / 2, (fore - back) / 2)
    course(at(0, 0, back), -face, face)
    # No daylight, and none of her own plate, between them.
    for s in (-1, 1):
        p.box("shadow", at(s * (face + 0.127), high / 2, (back + fore) / 2), (0.01, high + 0.02, fore - back + 0.25), 0)
    p.box("shadow", at(0, high / 2, back - 0.127), (face * 2 + 0.25, high + 0.02, 0.01), 0)
    # Held back by steel bands with a screw in each.
    for s in (-1, 1):
        for y in (0.78, 1.72):
            m = at(s * (face - 0.006), y, (back + fore) / 2, -90 * s)
            p.box("steel", m, (fore - back - 0.02, 0.055, 0.006), 0.001)
            for x in (-1.40, 0.35, 1.40):
                nut(p, m @ at(x, 0, 0.003, 0, FACE), 0.012)
            p.lathe("steel", m @ at(-0.55, 0, 0.018, 0, 0, 90), [(0, -0.10), (0.012, -0.10), (0.012, -0.05), (0.022, -0.05), (0.022, 0.05), (0.012, 0.05), (0.012, 0.10), (0, 0.10)], 10)
    for y in (0.78, 1.72):
        p.box("steel", at(0, y, back + 0.006), (face * 2 - 0.02, 0.055, 0.006), 0.001)
    # Front wall, floor and roof.
    way = moved(rounded(*DOOR, 6), 0, DOOR[1] / 2)
    pierced(p, "dray_shell", at(0, 0, fore + 0.002, 180), [(-face - 0.13, 0), (face + 0.13, 0), (face + 0.13, high + 0.01), (-face - 0.13, high + 0.01)], [way], 0.008, 0)
    lace = moved(rounded(DOOR[0] + 0.11, DOOR[1] + 0.055, DOOR[2] + 0.03, 6), 0, (DOOR[1] + 0.055) / 2)
    padded(p, at(0, 0, fore - 0.035, 180), lace, 0.034)
    p.box("dray_deck", at(0, -0.02, (back + fore) / 2), (face * 2, 0.04, fore - back), 0)
    for x in (-0.86, 0.86):
        p.box("shadow", at(x, 0.0004, (back + fore) / 2), (0.006, 0.0008, fore - back), 0)
        for k in range(7):
            for s in (-1, 1):
                p.lathe("steel", at(x + s * 0.045, 0.0, fore - 0.2 - k * 0.42), [(0.010, 0.0006), (0.009, 0.0018), (0.004, 0.0018), (0.003, 0.0008), (0, 0.0008)], 9)
    p.box("dray_shell", at(0, high + 0.004, (back + fore) / 2), (face * 2, 0.008, fore - back), 0)
    for z in (-6.9, -7.75, -8.55):
        p.box("dray_rib", at(0, high - 0.03, z), (face * 2, 0.06, 0.05), 0.004)
    # What carries its heat to the fins: from the two cups the drum is pushed back into, bare to the elbow, wrapped above it.
    for s in (-1, 1):
        p.lathe("bronze", at(s * 0.17, 0.42, -8.63, 0, FACE), [(0.0, 0.0), (0.075, 0.0), (0.085, 0.02), (0.085, 0.13), (0.110, 0.16), (0.110, 0.19), (0.060, 0.19), (0.055, 0.10), (0.0, 0.10)], 24)
        p.pipe("copper", [(s * 0.17, 0.42, -8.58), (s * 0.17, 0.42, -8.86), (s * 0.62, 0.42, -8.95), (s * 0.62, 1.05, -8.95)], 0.052, 0.16, 20)
        p.lathe("steel", at(s * 0.62, 0.96, -8.95), [(0.052, -0.03), (0.078, -0.03), (0.078, 0.03), (0.052, 0.03)], 20)
        for k in range(6):
            a = k * math.tau / 6
            nut(p, at(s * 0.62 + 0.066 * math.cos(a), 0.99, -8.95 + 0.066 * math.sin(a)), 0.006)
        run(p, [(s * 0.62, 1.0, -8.95), (s * 0.62, 1.72, -8.95), (s * 1.24, 1.98, -8.95), (s * 1.24, high, -8.95)], 0.082, "lagging", 0.42, [((s * 0.62, 1.40, -8.95), (0, 1, 0), (0, 0, -0.20))])
        m = at(s * 1.24, high - 0.004, -8.95, 0, 90)  # and out through her roof to the fins, by a plate with a soft joint in it
        shell(p, "alu", m, (0.36, 0.30, 0.012), 0.03, 0.003)
        for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1), (0, -1), (0, 1)):
            nut(p, m @ at(a * 0.150, b * 0.122, 0.006, 0, FACE), 0.010)
        for k in range(4):
            p.lathe("rubber", m @ at(0, 0, 0.010 + 0.020 * k, 0, FACE), [(0.084, 0), (0.112, 0.003), (0.118, 0.010), (0.112, 0.017), (0.084, 0.020)], 28)
        p.lathe("steel", m @ at(0, 0, 0.094, 0, FACE), [(0.082, 0), (0.090, 0), (0.090, 0.022), (0.082, 0.022)], 28)
        mark(p, at(s * 1.24, high - 0.26, -8.866), "fins", 0.050, 90)  # and the arrow the way it goes
    hung_lamp(p, at(0, high - 0.065, -7.42), 0.72, True, "alu", "strip_warm")  # before the plant and over it, where one looks for it
    for s in (-1, 1):
        p.box("steel", at(s * 0.26, high - 0.028, -7.42), (0.05, 0.056, 0.03), 0.004)
    p.pipe("cable", [(0.36, high - 0.095, -7.42), (0.50, high - 0.072, -7.42), (0.50, high - 0.072, fore)], 0.007, 0.03, 8)
    for z in (-7.2, -6.9, -6.4):
        p.box("alu", at(0.50, high - 0.062, z), (0.034, 0.004 if z == -6.9 else 0.02, 0.016), 0.001)
    # On the front of the post the plant is minded from, the plate that says how: that post is the ship's own, and bare.
    m = at(0.72, 0.66, -8.1 + 0.1485)
    shell(p, "case", m @ at(0, 0, 0.004), (0.235, 0.375, 0.008), 0.03, 0.002)
    screws(p, m @ at(0, 0, 0.008), [(a * 0.098, c * 0.168) for a in (-1, 1) for c in (-1, 1)], 0.006)
    mark(p, m @ at(0, 0.070, 0.0082), "seat", 0.115)
    louvres(p, m @ at(0, -0.085, 0.008), 0.15, 0.11, 5, "cast_dark")
    # Two badges that darkened with whatever got past the blocks. One hook is empty.
    m = at(-1.18, 1.55, fore - 0.004, 180)
    shell(p, "dray_cover", m @ at(0, 0, 0.006), (0.34, 0.30, 0.012), 0.02, 0.003)
    mark(p, m @ at(0, 0.085, 0.0125), "badge", 0.09)
    for k, x in enumerate((-0.075, 0.075)):
        p.pipe("steel", [m @ Vector(v) for v in ((x, -0.005, 0.012), (x, -0.010, 0.030), (x, 0.004, 0.036))], 0.003, 0.01, 6)
        if k:
            shell(p, "case", m @ at(x, -0.070, 0.022, 0, 0, 5), (0.055, 0.085, 0.008), 0.008, 0.002)
            shell(p, "screen_dead", m @ at(x, -0.060, 0.0265, 0, 0, 5), (0.030, 0.030, 0.001), 0.004, 0)
    mark(p, at(1.16, 1.62, fore - 0.002, 180), "plant", 0.17)
    mark(p, at(0.05, 0, -6.5, 90, UP), "kick1", 0.55)
    return p


# --- from outside ------------------------------------------------------------------------------------

def hatchway(p):
    """Her side between two rings with the hole in it, and the casting round that."""
    pierced(p, "hull_plate", left(0, 0, -0.012), [(0.25, LOW + 0.62), (2.35, LOW + 0.62), (2.35, TOP - 0.62), (0.25, TOP - 0.62)], [hatch_hole(0.10)], 0.024, 0)
    z, w, h, c = HATCH
    rim = lambda g, d: moved(rounded(w + g, h + g, c + d, 9), z, h / 2)
    pierced(p, "hull_dark", left(0, 0, 0.06), rim(0.44, 0.20), [rim(0.12, 0.05)], 0.12, 0.016)
    pierced(p, "hull_pale", left(0, 0, 0.13), rim(0.36, 0.17), [rim(0.16, 0.07)], 0.030, 0.008)
    # The throat of it, in to the plate she is lined with.
    skin(p, "hull_plate", [[left(0, 0, d) @ Vector((x, y, 0)) for x, y in rim(g, 0.0)] for d, g in ((-0.150, 0.0), (0.105, 0.0), (0.142, 0.04), (0.142, 0.17))], ends=False)
    for (x, y), t in spots([*rim(0.27, 0.12), rim(0.27, 0.12)[0]], 0.19):
        nut(p, left(x, y, 0.145) @ at(0, 0, 0, 0, FACE), 0.013)
    # A step of bare steel over the foot of it, for boots.
    m = left(z, -0.075, 0.150)
    shell(p, "steel", m, (0.96, 0.14, 0.012), 0.03, 0.004)
    screws(p, m @ at(0, 0, 0.006), [(a * 0.44, b * 0.045) for a in (-1, 0, 1) for b in (-1, 1)], 0.010)
    mark(p, m @ at(0, 0, 0.007), "rub3", 0.12)


def hull():
    p = Raw("DrayHull")
    frames = [-6.05, *[z for z in RINGS if z != 1.30], 4.22]
    whole, less = loop(X * 2, LOW, TOP, 0.62), loop(X * 2, LOW, TOP, 0.62, shut=False)
    mid = (0.0, (LOW + TOP) / 2)
    for k, (a, b) in enumerate(zip(frames, frames[1:])):
        sheet(p, "hull_plate", less if a == 0.25 else whole, a, b, mid, True, 0.006, 0.28)
    hatchway(p)
    for z in frames:  # her rings, that stand out through the cloth
        cap, web = 0.055, 0.115
        sweep(p, "hull_dark", whole, z, [(-0.0, -0.007), (-web, -0.007), (-web, -cap), (-web - 0.009, -cap), (-web - 0.009, cap), (-web, cap), (-web, 0.007), (0.0, 0.007)][::-1], mid, True)
        for (x, y), t in spots(whole, 0.42, 0.2):
            if y > LOW + 0.1:
                q = Vector((-t.y, t.x)) if Vector((-t.y, t.x)).dot(Vector((x - mid[0], y - mid[1]))) > 0 else Vector((t.y, -t.x))
                rivet(p, (x + q.x * (web + 0.009), y + q.y * (web + 0.009), z + 0.036), Vector((q.x, q.y, 0)), 0.010)
    # Between them cloth against the sun: tied down by the bay, changed by the bay, and here and there gone.
    cloth = lambda m, w, h, seed, mat="hull_cloth", fallen=None: quilt(p, m, 0, 0, w, h, seed, tie=0.40, fat=0.042, mat=mat, z=0.022, deep=0, sag=0.012, fine=1.55, fallen=fallen, lining="hull_lining")
    hatch_side = {0: "full", 1: "full", 2: "low", 3: "gone", 4: "full", 5: "new", 6: "top", 8: "over", 9: "low"}
    for k, (a, b) in enumerate(zip(frames, frames[1:])):
        z, w = (a + b) / 2, b - a - 0.13
        what = hatch_side.get(k, "")
        m = left(z)
        if what in ("full", "new"):
            cloth(m @ at(0, 1.55, 0), w, 2.92, 70 + k, "hull_cloth_new" if what == "new" else "hull_cloth", ("tr", 0.55) if k == 1 else None)
        elif what == "low":
            cloth(m @ at(0, 0.80, 0), w, 1.42, 70 + k)
        elif what == "top":
            cloth(m @ at(0, 2.42, 0), w, 1.18, 70 + k)
        elif what == "over":
            cloth(m @ at(0, 2.52, 0), w, 0.98, 70 + k)
        elif what == "gone":  # torn off with whatever tore it: its studs, and a rag of the foil
            for x in (-0.36, 0.0, 0.36):
                for y in range(8):
                    p.lathe("steel", m @ at(x * w / 0.85, 0.14 + y * 0.40, 0, 0, FACE), [(0.012, 0), (0.012, 0.004), (0.006, 0.005), (0.006, 0.045), (0, 0.046)], 7)
            quilt(p, m, 0.02, 2.86, w, 0.32, 5, tie=0.40, fat=0.02, mat="hull_foil", z=0.018, deep=0, sag=0.06, fine=1.4)
        m = right(-0.0, 0) @ at(-z, 0, 0)
        if k in (7,):
            cloth(m @ at(-0.52, 1.55, 0), 0.98, 2.92, 90, "hull_cloth_new")
            cloth(m @ at(0.52, 1.55, 0), 0.98, 2.92, 91)
        elif k == 4:
            cover(p, "hull_pale", m @ at(0, 1.02, 0), w, 1.72, 0.05, 0.08)
            cloth(m @ at(0, 2.50, 0), w, 1.02, 80 + k)
        elif k != 9:
            cloth(m @ at(0, 1.55, 0), w, 2.92, 80 + k, "hull_cloth_new" if k in (2,) else "hull_cloth", ("tl", 0.5) if k == 6 else None)
        for s in (-1, 1):
            if (k, s) in ((3, 1), (8, -1), (8, 1), (0, -1)):
                continue
            wide = w if k != 7 else 1.98
            quilt(p, at(s * 1.18, TOP, z, 0, UP), 0, 0, 2.22, wide, 100 + k * 2 + s, tie=0.44, fat=0.042, mat="hull_cloth", z=0.022, deep=0, sag=0.012, fine=1.7)
    # A lid to get at what fills her tanks, two joints for hoses, a plate over the gear of the hatch.
    m = left(-3.87)
    cover(p, "hull_pale", m @ at(0, 2.18, 0), 0.66, 0.92, 0.045, 0.06)
    for x in (-0.13, 0.13):
        p.lathe("steel", m @ at(x, 2.24, 0.052, 0, FACE), [(0.075, 0), (0.075, 0.012), (0.055, 0.018), (0.055, 0.055), (0.066, 0.060), (0.066, 0.080), (0, 0.084)], 22)
    mark(p, m @ at(0, 2.02, 0.053), "tag4", 0.045)
    m = left(3.76)
    cover(p, "hull_plate", m @ at(0, 2.35, 0), 0.66, 1.10, 0.035, 0.06)
    mark(p, left(2.86, 1.80, 0.0), "way", 0.17)
    mark(p, left(3.76, 2.62, 0.045), "tag1", 0.05)
    # The arm that swung four tonnes in at the hatch, folded along her side and pinned there.
    foot = Vector((-X - 0.20, 2.62, -0.28))
    for y in (2.30, 2.94):
        p.box("hull_dark", at(-X - 0.10, y, -0.28), (0.24, 0.09, 0.20), 0.012)
        p.lathe("steel", at(foot.x, y, foot.z), [(0, -0.075), (0.052, -0.075), (0.052, 0.075), (0, 0.075)], 18)
    p.tube("hull_pale", foot - Vector((0, 0.45, 0)), foot + Vector((0, 0.55, 0)), 0.062, 20)
    p.lathe("steel", at(foot.x, 2.17, foot.z), [(0, -0.030), (0.052, -0.030), (0.070, -0.016), (0.070, 0.022), (0.061, 0.026)], 20)
    p.lathe("hull_pale", at(foot.x, 3.17, foot.z), [(0.062, -0.02), (0.075, 0.0), (0.05, 0.03), (0, 0.035)], 20)
    tip = Vector((-X - 0.22, 3.05, -3.62))
    skin(p, "hull_pale", [[c + Vector((0, a, 0)) * h + Vector((b, 0, 0)) * w for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for c, h, w in ((foot + Vector((0, 0.40, 0.10)), 0.085, 0.045), (foot + Vector((0, 0.40, -0.9)), 0.085, 0.042), (tip, 0.045, 0.034))])
    p.tube("steel", foot + Vector((0, -0.30, -0.02)), foot + Vector((0, 0.34, -1.30)), 0.020, 12)  # its stay
    for d in (0.0, 0.10):
        p.lathe("steel", at(tip.x, tip.y - 0.02, tip.z + d, 0, 0, 90), [(0, -0.05), (0.055, -0.05), (0.040, -0.02), (0.040, 0.02), (0.055, 0.05), (0, 0.05)], 18)
    p.pipe("rope", [tip + Vector((0.0, 0.03, 0.05)), tip + Vector((0.0, 0.06, 1.2)), foot + Vector((0.0, 0.50, -0.5)), foot + Vector((-0.02, 0.44, 0.0))], 0.008, 0.05, 7)
    p.pipe("rope", [tip + Vector((0.01, -0.05, 0.0)), tip + Vector((0.01, -0.34, 0.02))], 0.008, 0.05, 7)
    h = at(tip.x + 0.01, tip.y - 0.42, tip.z + 0.02)
    shell(p, "tag_yellow", h, (0.13, 0.17, 0.07), 0.04, 0.01)
    p.pipe("steel", [h @ Vector(v) for v in ((0, -0.07, 0), (0, -0.14, 0), (0.06, -0.19, 0), (0.05, -0.27, 0), (-0.03, -0.28, 0), (-0.06, -0.23, 0))], 0.015, 0.03, 10)
    p.box("steel", at(-X - 0.12, 3.02, -3.47), (0.20, 0.12, 0.035), 0.006)  # the pin and its catch
    mark(p, at(foot.x - 0.046, 3.02, -0.95, -90), "sling", 0.085)
    # Bars for a hand each side of the hatch; and what she lay against her ship by: rubber on a rail, high and low, with the ship's paint on it.
    grab_rail(p, left(0.02, 1.25, 0.10) @ at(0, 0, 0, 0, 0, 90), 1.5, "tag_yellow", 0.10)
    for s in (-1, 1):
        for y in (0.02, 3.06):
            for a, b in zip(frames, frames[1:]):
                if s < 0 and (a == 0.25 or (y > 1 and -4.4 < a < 0.3)):
                    continue
                skin(p, "rubber", [[Vector((s * (X + 0.115 + u), y + v, z_)) for u, v in ((0, -0.055), (0.040, -0.045), (0.060, 0.0), (0.040, 0.045), (0, 0.055))] for z_ in (a + 0.062, b - 0.062)])
                p.box("steel", at(s * (X + 0.108), y, (a + b) / 2), (0.014, 0.135, b - a - 0.115), 0.002)
    # What the line is fast to, and one like it that holds nothing.
    for z, y, d, q in ((HATCH[0], -0.36, 0.22, 0.30), (-5.6, -0.36, 0.22, 0.26)):
        m = left(z, y, d)
        pod(p, "hull_dark", m @ at(0, 0, -0.10), (q * 2.5, q * 1.5, 0.20), 0.10, 0.03, 0.01, 5, 3)
        for s in (-1, 1):
            nut(p, m @ at(s * q * 0.95, 0, 0.10, 0, FACE), 0.030)
        loft(p, "steel", m @ at(0, -q * 0.05, 0.08), [(q * 0.95, q * 0.95, 0.08, 0), (q * 0.80, q * 0.75, 0.08, 0.08), (q * 0.72, q * 0.62, 0.08, 0.19), (q * 0.50, q * 0.40, 0.06, 0.24)], n=5)
        hoop(p, "steel", m @ at(0, -q * 1.02, 0.17, 0, FACE - 7), q, q * 0.23, 26, 10)
    # Her tanks: one long one, and on the hatch's side two short, for it was easier to have two.
    y, rr = LOW - 0.98, 0.72
    dome = lambda s: [(math.sin(t * math.pi / 14) * rr, s * math.cos(t * math.pi / 14) * 0.5) for t in range(8)]
    for x, z0, z1, mat in ((1.45, -6.3, 5.0, "hull_tank"), (-1.45, -6.3, -0.75, "hull_tank"), (-1.45, 0.75, 5.0, "hull_tank_old")):
        a = [(q, z0 + d) for q, d in dome(-1)]
        p.lathe(mat, at(x, y, 0, 0, FACE), a + [(q, z1 + d) for q, d in reversed(dome(1))], 40)
        for z in (z0 + 0.02, z1 - 0.02):
            p.lathe("steel", at(x, y, z, 0, FACE), [(rr - 0.002, -0.018), (rr + 0.006, -0.010), (rr + 0.006, 0.010), (rr - 0.002, 0.018)], 40)
        k = 0
        z = z0 + 0.7
        while z < z1 - 0.3:
            p.lathe("hull_dark", at(x, y, z, 0, FACE), [(rr, -0.05), (rr + 0.018, -0.05), (rr + 0.018, 0.05), (rr, 0.05)], 40)
            for s in (-1, 1):
                p.tube("alu", (x + s * 0.62, y + 0.40, z), (x + s * 0.40, LOW + 0.02, z), 0.026, 12)
                p.box("steel", at(x + s * (rr + 0.03), y + 0.06, z), (0.05, 0.16, 0.07), 0.006)
            z += 1.72
    p.pipe("steel", [(-1.45, y, -0.30), (-1.45, y, 0.30)], 0.05, 0.1, 16)
    mark(p, at(-1.45 - rr * 0.985 - 0.004, y + 0.10, 2.8, -90, -8), "burn", 0.24)
    mark(p, at(-1.45 - rr * 0.985 - 0.004, y + 0.10, -3.6, -90, -8), "fuel", 0.24)
    for x in (-1.45, 1.45):
        run(p, [(x, y, -6.78), (x, y, -7.5), (x, LOW - 0.30, -8.6), (x * 0.86, 0.25, -10.1), (x * 0.80, 1.45 + x * 0.0966, -12.05), (x * 0.40, 1.45 + x * 0.0966, -12.05)], 0.060, "lagging", 1.0, bend=0.22)  # and into her pumps
        p.lathe("steel", aim((x * 0.42, 1.45 + x * 0.0966, -12.05), (x * 0.5, 1.45 + x * 0.0966, -12.05)), [(0.060, -0.06), (0.095, -0.05), (0.095, 0.03), (0.066, 0.035), (0.060, 0.05)], 20)
    mark(p, left(-2.0, 0.02, 0.176), "rub1", 0.20)
    mark(p, left(-4.6, 0.02, 0.176), "rub2", 0.20)
    mark(p, left(3.1, 3.06, 0.176), "rub1", 0.16)
    return p


def ends():
    p = Raw("DrayEnds")
    w, y0, y1, c = POD
    mid = (0.0, (y0 + y1) / 2)
    whole, less = loop(w, y0, y1, c), loop(w, y0, y1, c, shut=False)
    # The step down from the hold to the pod, and to the plant's room behind.
    outer = rounded(X * 2 - 0.02, TOP - LOW - 0.02, 0.61, 7)
    for z, (ww, a, b, cc), s in ((4.235, POD, 1), (-6.065, BLOCK, -1)):
        pierced(p, "hull_plate", at(0, 0, z), moved(outer, 0, (TOP + LOW) / 2), [moved(rounded(ww - 0.02, b - a - 0.02, cc, 7), 0, (a + b) / 2)], 0.02, 0)
        for (x, y), t in spots(moved(rounded(X * 2 - 0.14, TOP - LOW - 0.14, 0.56, 7), 0, (TOP + LOW) / 2), 0.28):
            if y > 0:
                rivet(p, (x, y, z + s * 0.010), Vector((0, 0, s)), 0.011)
    for a, b in ((4.22, 5.10), (5.10, 7.30), (7.30, 8.60)):
        sheet(p, "hull_plate" if a == 4.22 else "hull_pale", less if a == 5.10 else whole, a, b, mid, True, 0.002, 0.3)
    pierced(p, "hull_pale", left(0, 0, -0.012), [(5.10, y0 + c), (7.30, y0 + c), (7.30, y1 - c), (5.10, y1 - c)], [pane_hole(0.10)], 0.024, 0)
    # Her nose comes round to the ring she met her ship by.
    cy, rings = 1.35, []
    for k in range(19):
        u = k / 18 * math.pi / 2
        e = 1 - math.cos(u)
        ww, hh = w + (3.02 - w) * e, (y1 - y0) + (3.02 - (y1 - y0)) * e
        rings.append([Vector((x, y + cy, 8.60 + 3.0 * math.sin(u))) for x, y in rounded(ww, hh, c + (1.50 - c) * min(1.0, e * 1.15), 14)])
    skin(p, "hull_pale", rings[:12], ends=False, smooth=True)
    skin(p, "hull_plate", rings[11:], ends=False, smooth=True)

    def on_nose(way, k, off=0.0, along=0.0):
        """A place on her nose: which way round it one looks, how far down it, how far off it, and how far along it from there."""
        line = rings[k]
        i = min(range(len(line)), key=lambda i: -(line[i] - Vector((0, cy, line[i].z))).normalized().dot(Vector((math.cos(way), math.sin(way), 0))))
        side = (line[(i + 1) % len(line)] - line[i - 1]).normalized()
        down = (rings[min(k + 1, 18)][i] - rings[max(k - 1, 0)][i]).normalized()
        out = side.cross(down)
        if out.dot(line[i] - Vector((0, cy, 7.0))) < 0:
            out = -out
        return line[i] + out * off + side * along, out

    for deg in (22, 62, 118, 158, 202, 338, 270):  # a strap down each joint, from the pod to the ring
        way = math.radians(deg)
        skin(p, "hull_pale", [[on_nose(way, k, o, d)[0] for o, d in ((0.0, -0.040), (0.008, -0.037), (0.008, 0.037), (0.0, 0.040))] for k in range(1, 18)], ends=False)
        for k in range(1, 18):
            for d in (-0.022, 0.022):
                c_, out = on_nose(way, k, 0.008, d)
                rivet(p, c_, out, 0.008)
    for deg in (178, 90, 2):  # what one went forward by, hand over hand, to see to the ring
        way = math.radians(deg)
        line = [on_nose(way, k, 0.0 if k in (1, 15) else 0.10)[0] for k in (1, 2, 4, 6, 8, 10, 12, 14, 15)]
        p.pipe("tag_yellow", line, 0.017, 0.06, 12)
        for k in (5, 10):
            c_, out = on_nose(way, k)
            p.tube("steel", c_, c_ + out * 0.10, 0.011, 8)
    at_ = lambda u: (w + (3.02 - w) * (1 - math.cos(u)), (y1 - y0) + (3.02 - (y1 - y0)) * (1 - math.cos(u)), c + (1.50 - c) * min(1.0, (1 - math.cos(u)) * 1.15), 8.60 + 3.0 * math.sin(u))
    for u in (0.0, 0.62, 1.02):  # a strap over each joint of her plate
        a, b = at_(max(0.0, u - 0.022) if u else 0.0), at_(u + 0.022)
        d = 0.010
        loft(p, "hull_pale", at(0, cy, 0), [(a[0], a[1], a[2], a[3] - (0.05 if not u else 0)), (a[0] + d, a[1] + d, a[2], a[3] - (0.05 if not u else 0)), (b[0] + d, b[1] + d, b[2], b[3]), (b[0], b[1], b[2], b[3])], ends=False, n=14)
        m = at_(u)
        for (x, y), t in spots(rounded(m[0] + d, m[1] + d, m[2], 14), 0.26):
            if y > -1.3:
                n = Vector((x / m[0], y / m[1], 0.8 * math.sin(u)))
                rivet(p, (x, y + cy, m[3]), n.normalized(), 0.010)
    for z in (5.10, 7.30):
        sweep(p, "hull_pale", whole, z, [(-0.001, -0.05), (-0.006, -0.05), (-0.006, 0.05), (-0.001, 0.05)][::-1], mid, True)
        for (x, y), t in spots(whole, 0.24):
            if y > 0:
                q = Vector((x - mid[0], 0, 0)).normalized() if abs(x) > w / 2 - 0.05 else Vector((0, 1, 0)) if y > y1 - 0.02 else Vector((x - math.copysign(w / 2 - c, x), y - (y1 - c), 0)).normalized()
                for d in (-0.03, 0.03):
                    rivet(p, (x + q.x * 0.006, y + q.y * 0.006, z + d), q, 0.009)
    for s in (-1, 1):  # and one down each corner of the pod, where the flat plate meets the round
        for x, y, q in ((s * w / 2, y1 - c, Vector((s, 0, 0))), (s * (w / 2 - c), y1, Vector((0, 1, 0))), (s * w / 2, y0 + c, Vector((s, 0, 0)))):
            flat = Vector((0, 1, 0)) if q.x else Vector((1, 0, 0))
            for a, b in ((4.26, 5.04), (5.16, 7.24), (7.36, 8.54)):
                c_ = Vector((x, y, (a + b) / 2)) + q * 0.002
                size = (0.010, 0.080, b - a) if q.x else (0.080, 0.010, b - a)
                p.box("hull_plate" if a == 4.26 else "hull_pale", at(*c_), size, 0.002)
                for k in range(int((b - a) / 0.12)):
                    rivet(p, c_ + q * 0.005 + flat * (0.024 if k % 2 else -0.024) + Vector((0, 0, a + 0.06 + k * 0.12 - (a + b) / 2)), q, 0.008)
    p.lathe("hull_dark", at(0, cy, 11.55, 0, FACE), [(1.44, -0.06), (1.54, -0.04), (1.54, 0.10), (1.44, 0.14), (1.40, 0.50), (1.42, 0.52), (1.42, 0.66), (1.32, 0.74), (1.08, 0.74), (0.98, 0.62), (0.98, 0.20)], 64)
    p.lathe("alu", at(0, cy, 11.55, 0, FACE), [(1.095, 0.742), (1.30, 0.742), (1.30, 0.750), (1.095, 0.750)], 64)  # the face the seal shut on
    p.lathe("hull_plate", at(0, cy, 11.55, 0, FACE), [(0.99, 0.22), (0.80, 0.26), (0.78, 0.34), (0.30, 0.42), (0, 0.42)], 48)
    for k in range(8):
        a = k * math.tau / 8
        m = at(0.52 * math.cos(a), cy + 0.52 * math.sin(a), 11.94, 0, 0, math.degrees(a))
        p.box("hull_plate", m, (0.52, 0.035, 0.05), 0.008)
    p.lathe("steel", at(0, cy, 11.97, 0, FACE), [(0, 0), (0.12, 0), (0.12, 0.03), (0.05, 0.05), (0.05, 0.08), (0, 0.08)], 24)
    for k in range(12):  # what drew the two rings together; two have gone
        if k in (4, 9):
            continue
        a = (k + 0.5) * math.tau / 12
        m = at(1.44 * math.cos(a), cy + 1.44 * math.sin(a), 12.05, 0, 0, math.degrees(a))
        shell(p, "steel", m @ at(0.02, 0, 0), (0.12, 0.11, 0.24), 0.02, 0.008)
        p.box("steel", m @ at(-0.06, 0, 0.16), (0.16, 0.06, 0.05), 0.010)
    # What she felt her way in by: one lamp, long out, and one eye, in the same housing.
    m = at(1.05, y1 - 0.04, 9.35, 4, -22)
    pod(p, "hull_dark", m @ at(0, 0, -0.10), (0.62, 0.36, 0.30), 0.10, 0.04, 0.01, 5, 4)
    for x, rr in ((-0.14, 0.115), (0.16, 0.075)):
        p.lathe("steel", m @ at(x, 0, 0.195, 0, FACE), [(rr * 1.2, 0), (rr * 1.2, 0.05), (rr, 0.055), (rr * 0.9, 0.01)], 24)
        p.lathe("screen_dead", m @ at(x, 0, 0.200, 0, FACE), [(rr * 0.92, 0.008), (rr * 0.5, 0.022), (0, 0.026)], 20)
    # The window, deep in its frame, with a lid of its own swung back against her side.
    z, y, pw, ph, pc = PANE
    rim = lambda g, d: rounded(pw + g, ph + g, pc + d, 8)
    m = left(z, y)
    pierced(p, "hull_dark", m @ at(0, 0, 0.030), rim(0.40, 0.18), [rim(0.10, 0.04)], 0.060, 0.012)
    skin(p, "hull_dark", [[m @ Vector((a, b, d)) for a, b in rim(g, g / 2)] for d, g in ((-0.012, 0.03), (0.030, 0.04), (0.064, 0.09), (0.064, 0.16))], ends=False)
    for (a, b), t in spots([*rim(0.25, 0.10), rim(0.25, 0.10)[0]], 0.17):
        nut(p, m @ at(a, b, 0.060, 0, FACE), 0.010)
    lid = m @ at(0, ph / 2 + 0.36, 0.075, 0, -58)
    pierced(p, "hull_pale", lid @ at(0, 0.10, 0.0), rim(0.24, 0.10), [], 0.035, 0.010)
    for s in (-1, 1):
        p.box("steel", lid @ at(s * 0.5, -0.38, -0.01), (0.07, 0.16, 0.05), 0.008)
        p.tube("alu", m @ Vector((s * 0.82, 0.42, 0.03)), lid @ Vector((s * 0.80, 0.25, -0.02)), 0.012, 10)
    # A rail to go forward by, her name, and her number.
    grab_rail(p, left(6.2, 0.86, 0.0), 1.9, "tag_yellow", 0.10)
    grab_rail(p, at(-1.5, y1, 6.6, 90, UP), 1.6, "tag_yellow", 0.10)
    mark(p, left(7.84, 1.38, 0.0), "name", 0.42)
    mark(p, right(7.86, 1.52, 0.0), "name", 0.40)  # under the jets, and over the lid
    mark(p, left(4.66, 1.62, 0.0), "number", 0.42)
    mark(p, at(0.6, y1, 5.7, 0, UP), "name", 0.75)
    mark(p, left(7.93, 0.62, 0.0), "lead", 0.075)
    mark(p, left(6.0, 0.52, 0.0), "rub3", 0.22)
    mark(p, left(7.9, 0.90, 0.0), "rub2", 0.24, 6)
    # The side away from the hatch had nobody's window in it: two blankets, one lid, a rail, a lead along her under clips. And cloth on her roof.
    m = right(6.2, 0.0, 0.0)
    for x, y, w_, h_, mat, down in ((0.62, 1.62, 0.86, 1.16, "hull_cloth", None), (-0.42, 1.62, 1.02, 1.16, "hull_cloth", ("tr", 0.30))):
        quilt(p, right(6.2 + x, y, 0.0), 0, 0, w_, h_, 150 + int(x * 10), tie=0.40, fat=0.040, mat=mat, z=0.022, deep=0, sag=0.012, fine=1.55, fallen=down, lining="hull_lining")
    cover(p, "hull_plate", right(4.68, 1.95, 0.0), 0.50, 0.72, 0.035, 0.06)
    mark(p, right(4.68, 2.12, 0.036), "tag2", 0.045)
    cover(p, "hull_pale", right(7.90, 0.99, 0.0), 0.62, 0.46, 0.05, 0.06)
    louvres(p, right(7.90, 0.99, 0.044), 0.40, 0.24, 6, "cast_dark")
    grab_rail(p, right(6.1, 0.80, 0.0), 2.3, "tag_yellow", 0.10)
    x_ = w / 2 + 0.028
    loom(p, [(x_, 0.62, 4.30), (x_, 0.62, 5.6), (x_, 0.60, 7.1), (x_, 0.64, 7.45), (x_, 0.80, 7.66)], 5, 9, 0.026, (0.006, 0.011), tie=0.5)
    shell(p, "hull_dark", right(4.36, 0.62, 0.030), (0.17, 0.15, 0.075), 0.02, 0.006)  # where it comes out of her
    for z in (4.55, 5.35, 6.2, 7.0):
        p.box("alu", at(w / 2 + 0.030, 0.612, z), (0.062, 0.090, 0.028), 0.004)
    for x, z, w_, h_, mat in ((-1.52, 5.92, 1.34, 1.24, "hull_cloth"), (0.02, 5.92, 1.50, 1.24, "hull_cloth_new"), (1.52, 6.62, 1.30, 1.10, "hull_cloth"), (0.10, 7.98, 1.86, 0.98, "hull_cloth")):
        if x > 0.3 or z > 7 or x < -0.3:
            quilt(p, at(x, y1, z, 0, UP), 0, 0, w_, h_, 170 + int(x * 10 + z), tie=0.42, fat=0.040, mat=mat, z=0.022, deep=0, sag=0.012, fine=1.7)
    # Small jets to turn her by, four to a block, and the soot of none of them: what they burnt leaves nothing.
    for s, z, y, x in ((-1, 7.98, 2.24, w / 2), (1, 7.98, 2.24, w / 2), (-1, -8.1, 2.1, 2.72), (1, -8.1, 2.1, 2.72)):
        q = at(s * (x + 0.02), y, z, 90 * s)
        pod(p, "hull_dark", q, (0.42, 0.42, 0.24), 0.09, 0.04, 0.01, 5, 4)
        for a in range(4):
            p.lathe("bronze", q @ at(0, 0, 0.12, 0, 0, a * 90) @ at(0, 0.19, 0), [(0.032, 0), (0.040, 0.06), (0.080, 0.20), (0.074, 0.20), (0.030, 0.07), (0.0, 0.06)], 20)
        if z < 0:
            for a in (-1, 1):
                p.tube("alu", (s * 2.74, y + a * 0.10, z), (s * 2.33, y + a * 0.55, z + a * 0.3), 0.024, 12)
        mark(p, (left if s < 0 else right)(z, y - 0.40, 0.0) if z > 0 else at(s * 2.352, 1.45, z, 90 * s), "jets", 0.11)
    # The plant's room: plate, cloth over the most of it.
    bw, b0, b1, bc = BLOCK
    line, bm_ = loop(bw, b0, b1, bc), (0.0, (b0 + b1) / 2)
    sheet(p, "hull_plate", line, -9.72, -6.06, bm_, True, 0.003, 0.4)
    pierced(p, "hull_plate", at(0, 0, -9.725), moved(rounded(bw - 0.01, b1 - b0 - 0.01, bc, 7), 0, (b0 + b1) / 2), [], 0.02, 0)
    for z in (-9.60, -7.75, -6.18):
        sweep(p, "hull_dark", line, z, [(0.0, -0.006), (-0.06, -0.006), (-0.06, -0.035), (-0.067, -0.035), (-0.067, 0.035), (-0.06, 0.035), (-0.06, 0.006), (0.0, 0.006)][::-1], bm_, True)
    for s in (-1, 1):
        for k, z in enumerate((-8.675, -6.965)):
            wide = 1.72 if k == 0 else 1.44
            if (s, k) != (-1, 0):
                quilt(p, at(s * bw / 2, 1.30, z, 90 * s), 0, 0, wide, 2.16, 130 + k + s, tie=0.42, fat=0.036, mat="hull_cloth" if s < 0 else "hull_cloth_new", z=0.020, deep=0, sag=0.012, fine=1.7)
            else:
                cover(p, "hull_pale", at(s * bw / 2, 1.42, z, 90 * s), 1.2, 1.3, 0.04, 0.10)
                for a in (-0.5, 0.0, 0.5):
                    p.box("steel", at(s * bw / 2, 2.09, z + a, 90 * s) @ at(0, 0, 0.03), (0.10, 0.06, 0.03), 0.006)
    mark(p, at(-bw / 2 - 0.041, 1.55, -8.675, -90), "plant", 0.26)
    # Its heat goes out by two fins on legs; one was bent by something, and the other never was straightened to match.
    for s in (-1, 1):
        q = at(s * 1.75, TOP + 0.95, -5.9, 90, 0, 0) @ at(0, 0, 0, 0, 14 * s + (9 if s > 0 else 0))
        if s < 0:
            shell(p, "hull_pale", q, (5.6, 1.50, 0.030), 0.10, 0.006)
        else:
            shell(p, "hull_pale", q @ at(-0.65, 0, 0), (4.3, 1.50, 0.030), 0.10, 0.006)
            shell(p, "hull_pale", q @ at(1.50, 0, 0, 24) @ at(0.62, 0, 0), (1.26, 1.50, 0.030), 0.10, 0.006)
        for k in range(8 if s > 0 else 10):
            for d in (-1, 1):
                p.box("hull_pale", q @ at(-2.55 + k * 0.56, 0, d * 0.024), (0.022, 1.42, 0.022), 0.003)
        for v in (-0.62, 0.62):
            p.pipe("copper", [q @ Vector((x, v, -0.045)) for x in (-2.7, 1.4 if s > 0 else 2.7)], 0.022, 0.1, 12)
        p.pipe("copper", [q @ Vector((-2.7, 0.62, -0.045)), q @ Vector((-2.78, 0.62, -0.045)), q @ Vector((-2.78, -0.62, -0.045)), q @ Vector((-2.7, -0.62, -0.045))], 0.022, 0.05, 12)
        for x in (-2.0, 0.2, 2.0 if s < 0 else 1.2):
            top = q @ Vector((x, -0.66, 0))
            foot = Vector((s * 1.35, TOP if top.z > -6 else b1, top.z))
            for d in (-0.22, 0.22):
                p.tube("alu", foot + Vector((s * d, 0, d * 0.6)), top, 0.024, 12)
                p.lathe("steel", at(foot.x + s * d, foot.y, foot.z + d * 0.6), [(0.05, 0), (0.05, 0.012), (0.028, 0.02), (0.026, 0.05)], 14)
        run(p, [(s * 1.24, b1 - 0.02, -8.95), (s * 1.24, b1 + 0.6, -8.95), q @ Vector((2.74 if s < 0 else 1.44, -0.62, -0.05)) + Vector((0, 0, -0.25)), q @ Vector((2.66 if s < 0 else 1.40, -0.62, -0.05))], 0.050, "lagging", 0.8, bend=0.25)
        collar(p, (s * 1.24, b1, -8.95), (0, 1, 0), 0.055)
        mark(p, q @ at(1.0 if s < 0 else -0.8, 0.0, 0.016) if s > 0 else q @ at(1.0, 0.0, -0.016, 180), "nostep", 0.12)
    # And then nothing but struts, with her engine at the end of them and four bottles hung between.
    eng = Vector((0, 1.45, -12.75))
    legs = [(sx * 2.10, sy) for sx in (-1, 1) for sy in (b0 + 0.35, b1 - 0.35)]
    for k, (x, y) in enumerate(legs):
        a = math.atan2(y - eng.y, x)
        for d in (-0.42, 0.42):
            to = eng + Vector((0.92 * math.cos(a + d), 0.92 * math.sin(a + d), 0))
            foot = Vector((x - math.copysign(0.05, x) * (d > 0), y, -9.74))
            p.tube("alu", foot, to, 0.042, 16)
            for c_, o in ((foot, to), (to, foot)):
                way = (Vector(o) - Vector(c_)).normalized()
                p.lathe("steel", aim(Vector(c_), Vector(c_) + way * 0.16), [(0, -0.08), (0.060, -0.08), (0.060, 0.02), (0.046, 0.08), (0.043, 0.09)], 14)
        shell(p, "steel", at(x, y, -9.75, 180), (0.30, 0.24, 0.05), 0.04, 0.010)
    p.lathe("hull_dark", at(*eng, 0, FACE), [(0.80, -0.07), (0.98, -0.07), (1.00, -0.05), (1.00, 0.05), (0.98, 0.07), (0.80, 0.07), (0.80, -0.07)], 56)
    for s in (-1, 1):
        for y, mat in ((0.50, "hull_tank" if s > 0 else "hull_tank_old"), (2.18, "hull_tank_old" if s > 0 else "hull_tank")):
            m = at(s * 1.42, y, -10.85)
            p.lathe(mat, m, [(math.sin(t * math.pi / 22) * 0.60, -math.cos(t * math.pi / 22) * 0.60) for t in range(23)], 44)
            p.lathe("steel", m, [(0.600, -0.022), (0.606, -0.014), (0.606, 0.014), (0.600, 0.022)], 44)
            for turn in (0, 90):
                p.lathe("webbing", m @ at(0, 0, 0, turn, FACE), [(0.602, -0.030), (0.608, -0.030), (0.608, 0.030), (0.602, 0.030)], 44)
            p.lathe("steel", m @ at(0, 0.58, 0), [(0, 0), (0.07, 0), (0.07, 0.05), (0.035, 0.06), (0.035, 0.10), (0, 0.10)], 14)
            p.tube("alu", m @ Vector((0, 0, 0.59)), Vector((s * 1.42, y, -9.74)), 0.035, 12)
            p.tube("alu", m @ Vector((-s * 0.52, 0, 0.30)), Vector((s * 0.60, y, -9.74)), 0.026, 12)
            p.pipe("steel", [m @ Vector((0, 0.66, 0)), m @ Vector((0, 0.76, 0)), Vector((s * 0.70, y + 0.76 if y < 1 else y + 0.55, -10.9)), Vector((s * 0.45, 1.45, -11.6)), Vector((s * 0.28, 1.45, -12.4))], 0.022, 0.16, 12)
    # The engine: where the two burnt, what turned them to it, and the bell.
    e = at(*eng, 180, FACE)
    p.lathe("steel", e, [(0, -0.95), (0.20, -0.95), (0.24, -0.90), (0.24, -0.55), (0.40, -0.48), (0.42, -0.42), (0.42, -0.10), (0.36, 0.02), (0.30, 0.22), (0.21, 0.42), (0.205, 0.50)], 40)
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        p.tube("steel", eng + Vector((0.40 * math.cos(a), 0.40 * math.sin(a), 0.25)), eng + Vector((0.90 * math.cos(a), 0.90 * math.sin(a), 0.0)), 0.036, 14)
    for s in (-1, 1):
        p.lathe("alu", at(s * 0.44, 1.45 + s * 0.14, -12.05, 0, FACE), [(0, -0.30), (0.10, -0.30), (0.14, -0.24), (0.14, 0.10), (0.20, 0.14), (0.20, 0.24), (0.10, 0.30), (0, 0.30)], 26)
    bell = [(0.205, 0.50), (0.27, 0.66), (0.46, 0.96), (0.72, 1.36), (0.98, 1.84), (1.20, 2.36), (1.36, 2.95)]
    p.lathe("bronze", e, [*bell, (1.352, 2.955), *[(q - 0.016, h - 0.004) for q, h in reversed(bell)], (0.0, 0.40)], 64)
    for (q, h) in ((0.60, 1.16), (0.85, 1.59), (1.09, 2.09), (1.33, 2.87)):
        p.lathe("steel", e, [(q, h - 0.02), (q + 0.030, h - 0.018), (q + 0.030, h + 0.018), (q + 0.012, h + 0.02)], 64)
    # A mast with a dish on it that still looks at the ship.
    m = Vector((2.05, y1 - 0.12, 5.1))
    p.pipe("alu", [m, m + Vector((0, 1.55, 0))], 0.028, 0.05, 12)
    p.lathe("steel", at(*m), [(0.09, 0.08), (0.09, 0.13), (0.045, 0.15), (0.03, 0.24)], 16)
    for a in (0.5, 2.6, 4.7):
        foot = m + Vector((0.55 * math.cos(a), 0.04 + 0.12 * (math.cos(a) < 0), 0.55 * math.sin(a)))
        p.tube("rope", m + Vector((0, 1.0, 0)), foot, 0.006, 6)
        p.box("steel", at(foot.x, foot.y - 0.055, foot.z, 90 - math.degrees(a)), (0.012, 0.15, 0.05), 0.003)
    d = at(m.x, m.y + 1.60, m.z, -64, 12)
    p.lathe("hull_pale", d @ at(0, 0, 0.05, 0, FACE), [(0.04, 0.0), (0.20, 0.03), (0.34, 0.10), (0.42, 0.17), (0.425, 0.165), (0.345, 0.092), (0.20, 0.018), (0.04, -0.012)], 36)
    for a in range(3):
        t = a * math.tau / 3 + 0.4
        p.tube("steel", d @ Vector((0.36 * math.cos(t), 0.36 * math.sin(t), 0.16)), d @ Vector((0, 0, 0.44)), 0.006, 6)
    p.lathe("hull_dark", d @ at(0, 0, 0.42, 0, FACE), [(0, 0), (0.035, 0), (0.035, 0.07), (0, 0.07)], 12)
    p.lathe("hull_dark", d @ at(0, 0, 0.0, 0, 0, 90), [(0, -0.08), (0.05, -0.08), (0.05, 0.08), (0, 0.08)], 14)
    p.pipe("alu", [(-2.0, y1 - 0.25, 7.7), (-2.05, y1 + 0.95, 7.72)], 0.010, 0.05, 8)  # a whip, a little off true
    p.lathe("rubber", at(-2.05, y1 + 0.94, 7.72), [(0, -0.02), (0.016, -0.02), (0.018, 0.0), (0.010, 0.016), (0, 0.018)], 10)
    return p


def boss():
    """What her wheel turns in: a casting on her side. The wheel stands 0.30 out at 1.12 up, as on any post."""
    p = Raw("HatchBoss")
    q = at(0, 1.12, 0)
    pod(p, "hull_dark", q @ at(0, 0, -0.40), (0.50, 0.54, 0.31), 0.10, 0.03, 0.01, 6, 4)
    pod(p, "cast", q @ at(0, 0, -0.10), (0.36, 0.38, 0.21), 0.12, 0.05, 0.02, 6, 5)
    p.lathe("steel", q @ at(0, 0, 0.10, 0, FACE), [(0, -0.02), (0.135, -0.02), (0.135, 0.018), (0.120, 0.030), (0.062, 0.036), (0.056, 0.115), (0.046, 0.125), (0, 0.125)], 36)
    for k in range(4):
        nut(p, q @ at((-1, 1)[k % 2] * 0.205, (-1, 1)[k // 2] * 0.225, -0.095, 0, FACE), 0.020)
    for a in range(6):
        nut(p, q @ at(0.105 * math.cos(a * math.tau / 6), 0.105 * math.sin(a * math.tau / 6), 0.128, 0, FACE), 0.009)
    return p


def eyes():
    """Where a head can be in her: all through the hold and the cabin, and in with the plant."""
    out = [(x, y, z) for x in (-2.3, -0.9, 0.6, 2.2) for y in (0.35, 1.5, 2.9) for z in (-5.3, -3.6, -1.9, -0.2, 1.3, 2.7, 3.8)]
    out += [(x, y, z) for x in (-2.2, -0.7, 0.9, 1.9) for y in (0.5, 1.4, 2.1) for z in (4.7, 5.6, 6.5, 7.3)] + [(x, y, z) for x in (-1.2, 0.0, 1.2) for y in (0.5, 1.5, 2.1) for z in (-6.5, -7.4, -8.3)]
    return [(x, -z, y) for x, y, z in out]


def looks():
    """And from outside: right round her, near and far, and close in to the hatch, the arm and the engine."""
    out = []
    for z in range(-18, 17, 3):
        for a in range(14):
            for d in (4.6, 9.0):
                t = a * math.tau / 14
                out.append((d * math.cos(t), 1.4 + d * math.sin(t), z))
    out += [(-4.0, y, z) for y in (0.4, 1.6, 2.8) for z in (0.3, 1.3, 2.3, 3.4)] + [(x, y, z) for x in (-1, 1) for y in (0.6, 2.4) for z in (-17, 14, -11.6)]
    out += [(0.0, 1.5, 0.6), (-2.2, 1.6, 0.8), (-2.2, 1.6, 2.0), (-2.0, 1.5, 5.8), (-2.0, 1.5, 6.6)]  # and by the hatch and the window from within
    return [(x, -z, y) for x, y, z in out]


STANDS = {"DrayHatch": [at(-2.75, 0, HATCH[0])], "DrayLeaf": [at(-2.75, 0, HATCH[0])], "HatchBoss": [at(-3.45, 0.03, 2.65, -90)]}  # what is not drawn where it is: the leaf, shut, and its boss


def draw():
    """Every piece of her, set down where it is."""
    start()
    fit.MARKS.clear()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/dray.json").read_text()).items()})
    leaf = door()
    made = [hold(), fittings(), cabin(), plant(), *leaf, hull(), ends(), boss()]
    obs = [p.done() for p in made]
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    for ob in obs:
        if ob.name in STANDS:
            ob.matrix_world = put @ STANDS[ob.name][0] @ back
        if ob.name in ("DrayHatch", "DrayLeaf"):
            ob["aside"] = (0.0, 1.84, 0.0)
    for ob in obs:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
    return obs


def main(out, quick=False):
    within = {"DrayInside", "DrayFit", "DrayCabin", "DrayPlant", "DrayHatch"}
    obs = draw()
    fit.settle_marks(obs)
    if not quick:
        inner, outer = [o for o in obs if o.name in within], [o for o in obs if o.name not in within]
        apart = {"DrayHatch", "DrayLeaf"}  # they move, and hide what is behind them only now and then
        only_seen([o for o in inner if o.name not in apart], eyes(), also=[o for o in outer if o.name not in apart])
        only_seen([o for o in outer if o.name not in apart], looks(), also=[o for o in inner if o.name not in apart])
    for ob in obs:
        print(f"{ob.name}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, (size, names) in PAGES.items():
        these = [bpy.data.objects[n] for n in names]
        wide = lay_out(these, size, cell=1.7, ways="xyz")
        print(f"page of {name}: {wide:.1f} m, {size / wide:.0f} dots to the metre", flush=True)
        for ob in these:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    s = bpy.context.scene
    s["lane"], s["airy"], s["reach"], s["bright"] = [0.0, 1.05], 1, 7.0, 1.2
    s["outside"], s["sun"] = OUTSIDE, SUN
    s["lit"] = json.dumps([[*(round(v, 4) for v in (*e[0], *e[1])), round(e[2], 3), *e[3:]] for e in fit.LIT])
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], len(a) > 1)
