"""Where the crew lived, built again: the wall under the gallery, the galley, the gallery itself, the ribs, and what stands along that wall.

blender --background --factory-startup --python tools/blender/quarters.py -- <work.blend>
Drawn as landing.py draws: each piece round its own nought, stood where halls/commons.gd stands it, so that what is baked is what will be seen.
Its light is the hall's, out of the air. What is not here yet is still commons.py's.

What it is. Good engineers lined a pressure hull for people to live in, as an aircraft or a sleeping car is lined: thin panels on a frame, a
gasket in every seam, a quarter-turn catch wherever somebody might have to get behind one. The pipes and the cable stay in one open channel at
hip height, because in the first year each of them had to be got at. Each length of the wall belonged to whatever people did there, and what
they left on it says who they were. Forty-one lived here. Forty lay down behind the last door, and number 17 stayed up to mind them.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import commons  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
from commons import BAY, LINE, LONG, on  # noqa: E402
from fit import Raw, loom, mark, nut  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, bend, bezel, curve, flex, loft, moulded, moved, pierced, rounded, shell, skin, soften, up  # noqa: E402
from seen import only_seen  # noqa: E402
from shapes import aim, at, start  # noqa: E402

# Which pieces share a page, and how many dots across it is.
PAGES = {
    "one": (4096, ["Wall0", "Wall1", "Wall2", "Wall3"]),
    "two": (4096, ["Wall5", "Wall6", "Wall7", "Wall8", "Wall9"]),
    "galley": (4096, ["Wall4", "Counter", "Cups", "Kept"]),
    "stood": (2048, ["Bench", "BenchBare", "Planter", "PlanterLow", "Trail0", "Trail1"]),
    "ends": (2048, ["End", "EndOpen"]),
    "low": (4096, ["EndLow", "EndOpenLow"]),
    "door": (4096, ["Portal", "PortalFrame", "Weld"]),
    "gallery": (4096, ["Balcony", "BalconyVent", "BalconyOpen"]),
    "ribs": (2048, ["Rib"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's

# The wall under the gallery, from the floor up. Its panels stand here across the room, and behind it is what they hide.
FACE_X, HALF = 13.56, 2.13
KICK, LOW, CHANNEL, MID, HIGH = 0.115, (0.200, 1.060), (1.085, 1.275), (1.300, 2.360), (2.385, 3.660)
WALL = at(FACE_X, 0, 0, -90)  # x runs aft down the room, y up, z out into it


# --- how the lining is made ----------------------------------------------------------------------

def catch(p, w, x, y, z=0.0, r=0.0105, turn=0.0):
    """A quarter-turn catch: a steel button with a slot in it, flush, a coin's work to open."""
    c = w @ at(x, y, z, 0, FACE)
    p.lathe("steel", c, [(r * 1.35, 0.0), (r * 1.35, 0.0014), (r, 0.0026), (0, 0.0022)], 9)
    p.box("shadow", w @ at(x, y, z + 0.0026, 0, 0, turn), (r * 1.5, 0.0026, 0.0008), 0)


def panel(p, w, x0, x1, y0, y1, mat="crew_cream", z=0.0, t=0.010, r=0.016, gap=0.004, holes=(), seed=0, inset=0.034, loose=None):
    """A thin panel with a gap all round it, held at its corners and along any long side. `loose`: which catch is not done up."""
    q = random.Random(seed + round(x0 * 100) * 7 + round(y0 * 100))
    x, y, a, b = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - gap * 2, y1 - y0 - gap * 2
    pierced(p, mat, w @ at(0, 0, z - t / 2), moved(rounded(a, b, r, 3), x, y), list(holes), t, 0.0022, mat)
    nx, ny = max(1, round((a - inset * 2) / 0.62)), max(1, round((b - inset * 2) / 0.72))
    spots = [(x0 + gap + inset + (a - inset * 2) * i / nx, y0 + gap + inset + (b - inset * 2) * j / ny) for i in range(nx + 1) for j in range(ny + 1) if i in (0, nx) or j in (0, ny)]
    for k, (u, v) in enumerate(spots):
        catch(p, w, u, v, z, turn=q.choice((0, 0, 0, 3, -4)) if k != loose else 62)


def strake(p, w, x0, x1, y, high=0.024, z=0.010, mat="alu", every=0.36):
    """The drawn section two rows of panels tuck behind: a flat with a groove down it, screwed through the groove."""
    h = high / 2
    line = [(-0.004, -h), (z - 0.002, -h), (z, -h + 0.002), (z, -0.0035), (z - 0.003, -0.0025), (z - 0.003, 0.0025), (z, 0.0035), (z, h - 0.002), (z - 0.002, h), (-0.004, h)]
    skin(p, mat, [[w @ Vector((x, y + v, u)) for u, v in line] for x in (x0, x1)])
    n = max(1, round((x1 - x0) / every))
    for k in range(n):
        p.lathe("steel", w @ at(x0 + (x1 - x0) * (k + 0.5) / n, y, z - 0.003, 0, FACE), [(0.0048, 0.0), (0.0040, 0.0020), (0, 0.0012)], 7)


def stile(p, w, x, y0, y1, wide=0.026, z=0.010, mat="alu"):
    p.box(mat, w @ at(x, (y0 + y1) / 2, z / 2 - 0.002), (wide, y1 - y0, z + 0.004), 0.002, mat)
    n = max(1, round((y1 - y0) / 0.42))
    for k in range(n):
        p.lathe("steel", w @ at(x, y0 + (y1 - y0) * (k + 0.5) / n, z, 0, FACE), [(0.0048, 0.0), (0.0040, 0.0016), (0, 0.0008)], 7)


def padded(p, w, x0, x1, y0, y1, mat="crew_felt", seed=0, bays=3, fat=0.026, sag=0.012, z=0.0, near=True):
    """Cloth over wadding, sewn down in upright rolls, to keep a room of forty people quiet. It has slipped a little on its stitches."""
    W, H, push = x1 - x0 - 0.010, y1 - y0 - 0.010, Vector((seed * 2.3, seed * 0.7, 0.4))
    fold = 6 if near else 4  # `near`: is it ever within reach?
    nu, nv, slot = bays * fold, max(4, round(H / (0.11 if near else 0.26))), p._slot(mat)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def spot(i, j):
        u, v = i / nu, j / nv
        roll, rim = abs(math.sin(math.pi * u * bays)) ** 0.55, min(1.0, min(u, 1 - u) * W / 0.02, min(v, 1 - v) * H / 0.035)
        low = 1 + 0.35 * (0.5 - v)  # the wadding has gone down
        n = noise.noise(Vector((u * W * 5, v * H * 3, 0)) + push)
        return w @ Vector((cx + (u - 0.5) * W, cy + (v - 0.5) * H - sag * roll * (1 - v) * math.sin(math.pi * u), z - 0.012 + rim ** 0.5 * (0.010 + fat * (0.25 + 0.75 * roll) * low + n * 0.006)))
    vs = [[p.bm.verts.new(spot(i, j)) for i in range(nu + 1)] for j in range(nv + 1)]
    out = w.to_3x3() @ Vector((0, 0, 1))
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            f.material_index, f.smooth = slot, True
            p.lay(f, [(a / nu * W + x0, b / nv * H + y0) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
            p.inward.append((f, f.calc_center_median() + out))
    for i in range(1, bays if near else 1):  # the thread
        for j in range(nv):
            c = w.inverted() @ vs[j][i * fold].co
            p.box("binding", w @ at(c.x, c.y, c.z + 0.001), (0.0035, H / nv * 1.1, 0.002), 0)


def louvre(p, w, x, y, wide, high, n=None, mat="crew_grey", z=0.0):
    """Where the room breathes in: a frame, the dark behind it, and thin blades leaning down."""
    n = n or max(4, round(high / 0.032))
    p.box("shadow", w @ at(x, y, z + 0.0008), (wide - 0.02, high - 0.02, 0.001), 0)  # a millimetre before the plate it sits on, or the two flicker
    bezel(p, mat, w @ at(x, y, z), (wide, high, 0.018), (wide - 0.052, high - 0.052, 0.010), 0.014, 0.004, n=3)
    for k in range(n):
        p.box(mat, w @ at(x, y + ((k + 0.5) / n - 0.5) * (high - 0.056), z + 0.006, 0, 38), (wide - 0.054, 0.0016, 0.021), 0)
    for a in (-1, 1):
        for b in (-1, 1):
            catch(p, w, x + a * (wide / 2 - 0.013), y + b * (high / 2 - 0.013), z + 0.014, 0.006, 20 * a * b)


def rail(p, w, x0, x1, y, mat="crew_bronze", out=0.066):
    """Something to take hold of: a flat bar on feet, bright where hands have been."""
    loft(p, mat, w @ at(x0, y, out, 90), [(0.010, 0.022, 0.004, 0.0), (0.018, 0.034, 0.008, 0.010), (0.018, 0.034, 0.008, x1 - x0 - 0.010), (0.010, 0.022, 0.004, x1 - x0)], n=3)
    n = max(2, round((x1 - x0) / 0.7) + 1)
    for k in range(n):
        x = x0 + 0.06 + (x1 - x0 - 0.12) * k / (n - 1)
        loft(p, "alu", w @ at(x, y, 0), [(0.070, 0.046, 0.010, 0.0), (0.070, 0.046, 0.010, 0.006), (0.028, 0.022, 0.007, 0.014), (0.024, 0.020, 0.007, out - 0.007)], n=3)
        for s in (-1, 1):
            nut(p, w @ at(x + s * 0.025, y, 0.006, 0, FACE), 0.0042)


def saddle(p, w, x, y, r, z):
    """What holds a pipe up: a strap over it with a screw either side."""
    c = w @ at(x, y, z)
    skin(p, "alu", [[c @ Vector((s * 0.011, math.sin(a) * (r + e), math.cos(a) * (r + e))) for a, e in [*((math.radians(t), 0.0015) for t in (-96, -48, 0, 48, 96)), *((math.radians(t), 0.0045) for t in (96, 48, 0, -48, -96))]] for s in (-1, 1)])
    for s in (-1, 1):
        p.lathe("steel", w @ at(x, y + s * (r + 0.010), z - r * 0.4, 0, FACE), [(0.0052, -0.004), (0.0052, 0.003), (0, 0.004)], 6)
        p.box("alu", w @ at(x, y + s * (r + 0.009), z - r * 0.5), (0.022, 0.017, 0.003), 0)


def channel(p, w, x0, x1, seed, short=()):
    """The open channel the services run in, and what runs in it: water, warm water, what goes back to the garden, and the room's own cable.
    `short`: where a strap has gone."""
    y0, y1 = CHANNEL
    q = random.Random(seed)
    m, a = (x0 + x1) / 2, x1 - x0
    p.box("crew_slate", w @ at(m, (y0 + y1) / 2, -0.118), (a, y1 - y0 + 0.05, 0.004), 0)
    for y, s in ((y0, 1), (y1, -1)):  # its lips, turned in
        line = [(0.010, -0.013), (0.010, 0.006), (0.007, 0.009), (-0.116, 0.009), (-0.116, 0.006), (0.0, 0.004), (0.0, -0.013)]
        skin(p, "alu", [[w @ Vector((x, y + v * s, u)) for u, v in line] for x in (x0, x1)])
    for y, r, z, mat in ((y0 + 0.042, 0.017, -0.070, "crew_grey"), (y0 + 0.086, 0.0105, -0.078, "copper"), (y0 + 0.119, 0.0105, -0.078, "copper")):
        p.tube(mat, w @ Vector((x0, y, z)), w @ Vector((x1, y, z)), r, 12)
        n = round(a / 0.62)
        for k in range(n):
            x = x0 + a * (k + 0.5) / n + 0.04
            if not any(abs(x - s) < 0.3 for s in short):
                saddle(p, w, x, y, r, z)
    pts = [w @ Vector((x0 + a * k / 8, y1 - 0.030 + q.uniform(-0.004, 0.003) - (0.010 if k % 2 else 0), -0.082)) for k in range(9)]
    loom(p, pts, 6, seed, 0.013, (0.0032, 0.0062), ("cable", "cable", "cable_pale", "cable", "crew_grey"), 0.31, 0.0, 6, 0.10)


FOOTLIT = (12, 16)  # by the galley, and by the shelves further down: the rest of the lights at the foot of the wall went out one by one


def lined(p, w, seed, x0=-HALF, x1=HALF, mid=None, high=True, foot=True, short=(), cove=True):
    """What every length of the wall has: its foot, a line of light under a nose, the channel, the drawn sections, and the dark behind."""
    m, a = (x0 + x1) / 2, x1 - x0
    p.box("shadow", w @ at(m, 1.90, -0.340), (a, 3.80, 0.006), 0)
    p.box("crew_grey", w @ at(m, 4.46, -0.300), (a, 1.54, 0.006), 0)
    p.box("crew_slate", w @ at(m, HIGH[1] + 0.060, -0.150), (a, 0.006, 0.300), 0)
    for x in (x0, x1):
        p.box("crew_grey", w @ at(x, 1.86, -0.150), (0.008, 3.72, 0.310), 0)
        stile(p, w, x + (0.015 if x == x0 else -0.015), LOW[0], HIGH[1])
    if foot:
        p.box("rubber", w @ at(m, KICK / 2, -0.030), (a, KICK, 0.040), 0.004, "rubber")
        nose = [(-0.05, 0.198), (0.012, 0.198), (0.018, 0.192), (0.018, 0.166), (0.012, 0.160), (-0.004, 0.160), (-0.010, 0.120), (-0.05, 0.120)]
        skin(p, "alu", [[w @ Vector((x, v, u)) for u, v in nose] for x in (x0, x1)])
        p.box("strip" if seed in FOOTLIT else "strip_dead", w @ at(m, 0.143, -0.0005, 0, 0), (a - 0.24, 0.024, 0.006), 0.001)
        ends = (x0 + 0.106, x1 - 0.106)
        for x in ends:  # a cap over each end of it, screwed on, and clips between that it was pushed into
            loft(p, "crew_cream", w @ at(x, 0.1425, -0.008), [(0.062, 0.034, 0.005, 0.0), (0.062, 0.034, 0.005, 0.0285), (0.0525, 0.027, 0.004, 0.0345)], n=2)
            p.lathe("steel", w @ at(x - math.copysign(0.008, x - m), 0.1425, 0.0265, 0, FACE), [(0.0050, 0.0), (0.0040, 0.0020), (0, 0.0012)], 7)
        n = max(2, round((ends[1] - ends[0]) / 1.1))
        for k in range(1, n):
            loft(p, "crew_cream", w @ at(ends[0] + (ends[1] - ends[0]) * k / n, 0.1425, -0.004), [(0.058, 0.031, 0.004, 0.0), (0.058, 0.031, 0.004, 0.0167), (0.045, 0.027, 0.003, 0.0220)], n=2)
    channel(p, w, x0, x1, seed, short)
    strake(p, w, x0, x1, HIGH[1] + 0.022, 0.044, 0.016)
    if a > 2.0:  # along the top of it, out of sight from the floor, a lamp that shines up at what runs under the gallery
        p.box("alu", w @ at(m, HIGH[1] + 0.071, -0.075), (a - 0.26, 0.016, 0.110), 0.003, "alu")
        p.box("strip" if cove else "strip_dead", w @ at(m, HIGH[1] + 0.0815, -0.075), (a - 0.36, 0.005, 0.070), 0)
    if mid:
        strake(p, w, x0 + 0.03, x1 - 0.03, (MID[1] + HIGH[0]) / 2, 0.026)


def open_shelf(p, w, x0, x1, y0, y1, rows=(), ups=(), deep=0.29, lamp=True, bar=True):
    """A bay to put things in, let into the wall: its boards, a rod along each so that nothing slides off when she turns, a lamp under its lid.
    `rows`: how high its shelves are above its floor. `ups`: where it is parted."""
    m, a, b = (x0 + x1) / 2, x1 - x0, y1 - y0
    p.box("crew_slate", w @ at(m, (y0 + y1) / 2, -deep), (a, b, 0.004), 0)
    for y in (y0, y1):
        p.box("crew_grey", w @ at(m, y, -deep / 2), (a, 0.012, deep), 0)
    for x in (x0, x1, *ups):
        p.box("crew_grey", w @ at(x, (y0 + y1) / 2, -deep / 2 - 0.004), (0.012, b, deep - 0.008), 0)
    bezel(p, "alu", w @ at(m, (y0 + y1) / 2, -0.004), (a + 0.044, b + 0.044, 0.014), (a, b, 0.006), 0.014, 0.003, n=2)
    for h in rows:
        p.box("crew_grey", w @ at(m, y0 + h, -deep / 2 - 0.010), (a, 0.012, deep - 0.020), 0)
        p.box("alu", w @ at(m, y0 + h, -0.018), (a, 0.024, 0.005), 0.001, "alu")
    if bar:
        for h in (0.0, *rows):
            p.tube("steel", w @ Vector((x0, y0 + h + 0.075, -0.020)), w @ Vector((x1, y0 + h + 0.075, -0.020)), 0.0042, 7)
    if lamp:
        p.box("alu", w @ at(m, y1 - 0.016, -0.046), (a - 0.06, 0.022, 0.060), 0.003, "alu")
        p.box("strip", w @ at(m, y1 - 0.0285, -0.046), (a - 0.12, 0.004, 0.030), 0)
        p.box("alu", w @ at(m, y1 - 0.0245, -0.0135), (a - 0.06, 0.039, 0.003), 0.001, "alu")  # its shade: from across the room one sees what it lights and not the tube


def leaf_door(p, w, x0, x1, y0, y1, mat="crew_cream", ajar=0.0, z=0.0, label=None, small=0.05, pull="bronze"):
    """A locker's door: a folded sheet on a long hinge, a finger's hollow to pull at, a catch."""
    a, b = x1 - x0 - 0.008, y1 - y0 - 0.008
    h = w @ at(x0 + 0.004, (y0 + y1) / 2, z) @ at(yaw=-ajar) @ at(a / 2)
    loft(p, mat, h @ at(0, 0, -0.018), [(a, b, 0.012, 0.0), (a, b, 0.012, 0.016), (a - 0.005, b - 0.005, 0.010, 0.0185)], n=3)
    p.lathe("steel", h @ at(-a / 2 - 0.001, 0, 0.001), [(0.0045, -b * 0.46), (0.0045, b * 0.46)], 6)
    x = a / 2 - 0.045
    p.box("shadow", h @ at(x, 0, 0.0008), (0.026, 0.100, 0.0012), 0)
    bezel(p, "crew_bronze" if pull == "bronze" else "alu", h @ at(x, 0, 0.0004), (0.040, 0.118, 0.012), (0.022, 0.098, 0.006), 0.007, 0.002, n=3)
    if label:
        mark(p, h @ at(-a * 0.12, b * 0.33, 0.002), label, small)
    return h


# --- what they kept --------------------------------------------------------------------------------

def book(p, w, x, y, z, t, h, d, mat, lean=0.0, band=False):
    c = w @ at(x, y, z, 0, 0, lean) @ at(0, h / 2, 0)
    p.box("lagging", c @ at(0, 0, -0.002), (t - 0.005, h - 0.008, d - 0.008), 0)
    for s in (-1, 1):
        p.box(mat, c @ at(s * (t / 2 - 0.0015), 0, 0), (0.003, h, d), 0)
    p.box(mat, c @ at(0, 0, d / 2 - 0.0015), (t, h, 0.003), 0)
    if band:  # what it is called, on its back: a slip narrower than the back is, and not always at one height
        p.box("lagging", c @ at(0, h * (0.30 if h > 0.19 else 0.24), d / 2 + 0.0003), (t * 0.62, h * (0.20 if t < 0.03 else 0.09), 0.0008), 0)


def books(p, w, x0, x1, y, seed, z=-0.13, gaps=()):
    """No two as thick, and here and there one gone and the next leaning into the place."""
    q, x = random.Random(seed), x0
    mats = ("crew_slate", "crew_wool", "crew_rust", "crew_pad", "strap", "skin_pale", "quilt_old", "crew_felt", "cloth", "copper")
    while x < x1:
        t, h, d = q.uniform(0.014, 0.046), q.choice((0.155, 0.185, 0.185, 0.205, 0.240)) + q.uniform(-0.006, 0.006), q.uniform(0.11, 0.17)
        if any(a < x < b for a, b in gaps):
            x += 0.02
            continue
        lean = 0.0
        if any(0 < a - x < 0.05 for a, _ in gaps) or q.random() < 0.05:
            lean = -q.uniform(8, 15)
            x += h * 0.16
        book(p, w, x + t / 2, y, z + (0.17 - d) / 2 + q.uniform(-0.008, 0.008), t, h, d, q.choice(mats), lean, q.random() < 0.28)
        x += t + 0.0015


def pile(p, w, x, y, z, seed, n=3, turn=0.0):
    """Books laid down flat, one on another."""
    q = random.Random(seed)
    for _ in range(n):
        t, h, d = q.uniform(0.018, 0.042), q.uniform(0.18, 0.24), q.uniform(0.12, 0.17)
        book(p, w @ at(x, y + t / 2, z, turn + q.uniform(-14, 14), 0, 90) @ at(0, -h / 2, 0), 0, 0, 0, t, h, d, q.choice(("crew_slate", "crew_rust", "crew_wool", "strap", "crew_pad")))
        y += t + 0.001


def jar(p, w, x, y, z, r, h, mat="ceramic", lid="steel"):
    c = w @ at(x, y, z)
    p.lathe(mat, c, [(0, 0), (r * 0.90, 0), (r, r * 0.12), (r, h * 0.78), (r * 0.80, h * 0.90), (r * 0.80, h * 0.93), (0, h * 0.93)], 14)
    if lid:
        p.lathe(lid, c, [(r * 0.88, h * 0.90), (r * 0.88, h), (r * 0.80, h * 1.02), (0, h * 1.02)], 14)


def bowls(p, w, x, y, z, r, n, mat="ceramic"):
    for k in range(n):
        c = w @ at(x, y + k * r * 0.20, z)
        p.lathe(mat if k % 3 != 1 else "skin_white", c, [(0, 0), (r * 0.42, 0), (r * 0.46, r * 0.06), (r * 0.86, r * 0.34), (r, r * 0.52), (r * 0.97, r * 0.53), (r * 0.80, r * 0.34), (r * 0.40, r * 0.10), (0, r * 0.08)], 18)


def crate(p, w, x, y, z, a, h, d, mat="crew_grey", label=None, high=0.03):
    """A folded box with a hand hole in its end and its edge turned over."""
    c = w @ at(x, y, z)
    pierced(p, mat, c @ at(0, h / 2, d / 2), rounded(a, h, 0.008, 2), [moved(rounded(min(0.10, a * 0.4), 0.028, 0.013, 4), 0, h * 0.24)], 0.003, 0.0008, mat)
    p.box(mat, c @ at(0, h / 2, -d / 2), (a, h, 0.003), 0)
    for s in (-1, 1):
        p.box(mat, c @ at(s * a / 2, h / 2, 0), (0.003, h, d), 0)
    p.box("shadow", c @ at(0, h * 0.55, 0), (a - 0.01, 0.003, d - 0.01), 0)
    bezel(p, mat, c @ at(0, h, 0, 0, -90), (a + 0.012, d + 0.012, 0.010), (a - 0.004, d - 0.004, 0.006), 0.005, 0.002, n=2)
    if label:
        mark(p, c @ at(0, h * 0.30, d / 2 + 0.002), label, high)


def folded(p, w, x, y, z, a, h, d, mat, seed=0, n=4):
    """A blanket somebody folded, in so many turns, each lying a little out over the next."""
    q = random.Random(seed)
    for k in range(n):
        t = h / n
        c = w @ at(x + q.uniform(-0.006, 0.006), y + (k + 0.5) * t, z + q.uniform(-0.006, 0.006), q.uniform(-1.5, 1.5), 90)
        loft(p, mat, c @ at(0, 0, -t / 2), [(a - t, d - t * 0.6, t * 0.6, 0.0), (a - 0.004, d, t * 0.8, t * 0.28), (a, d, t * 0.8, t * 0.6), (a - t * 0.7, d - t * 0.5, t * 0.6, t * 0.98)], n=3)


def pinned(p, w, x, y, name, high, turn=0.0):
    """A sheet of paper held up by a pin at its head, its foot come away from the wall."""
    a = high * fit.MARKS[name][4]
    c = w @ at(x, y, 0.004, 0, 0, turn)
    mark(p, c @ at(0, 0, 0.002), name, high)
    p.lathe("steel", c @ at(0, high * 0.46, 0.002, 0, FACE), [(0.0055, 0), (0.0050, 0.004), (0, 0.005)], 8)
    return a


def hook(p, w, x, y, z=0.0, mat="crew_bronze"):
    p.lathe(mat, w @ at(x, y, z, 0, FACE), [(0.013, 0), (0.013, 0.003), (0.006, 0.005)], 10)
    p.pipe(mat, [w @ Vector((x, y + v, z + u)) for u, v in ((0.0, 0.0), (0.020, 0.0), (0.028, -0.030), (0.050, -0.032), (0.058, -0.004))], 0.0045, 0.012, 7)
    p.lathe(mat, w @ at(x, y - 0.004, z + 0.058), [(0, -0.007), (0.005, -0.005), (0.007, 0.0), (0.005, 0.005), (0, 0.007)], 10)


def coat(p, w, x, y, long, seed, mat, wide=0.40):
    """It hangs from one point, so it falls in folds from there and closes over itself."""
    q, rows, n = random.Random(seed), [], 40
    a0 = q.uniform(0, 6)
    for j in range(17):
        t = j / 16
        half = 0.030 + (wide / 2 - 0.030) * min(1, t / 0.16) ** 0.7 * (1 + 0.10 * t)
        thick = 0.030 + 0.050 * min(1, t / 0.2) - 0.012 * t
        ring = []
        for k in range(n):
            a = math.tau * k / n
            fold = 1 + (0.10 + 0.26 * t) * math.sin(a * 7 + a0 + 0.8 * math.sin(t * 3 + a0)) * (0.4 + 0.6 * abs(math.cos(a)))
            ring.append(w @ Vector((x + half * math.cos(a) * (1 + 0.04 * math.sin(a * 5 + t * 4)), y - long * t - 0.012 * math.sin(a * 3 + a0) * t, 0.050 + thick * 0.9 + thick * fold * math.sin(a))))
        rows.append(ring)
    skin(p, mat, rows)
    p.pipe("strap", [w @ Vector((x - 0.02, y - 0.01, 0.07)), w @ Vector((x, y + 0.035, 0.050)), w @ Vector((x + 0.02, y - 0.01, 0.07))], 0.003, 0.02, 5)


def boot(p, w, x, y, z, turn, mat="strap", over=0.0):
    c = w @ at(x, y, z, turn, 0, over)
    loft(p, mat, c @ at(0, 0, 0, 0, -90), [(0.094, 0.270, 0.045, 0.014, 0, -0.030), (0.098, 0.272, 0.046, 0.050, 0, -0.030), (0.088, 0.200, 0.043, 0.088, 0, 0.004), (0.090, 0.126, 0.043, 0.125, 0, 0.040), (0.104, 0.130, 0.050, 0.250, 0, 0.042), (0.094, 0.120, 0.046, 0.252, 0, 0.042), (0.084, 0.106, 0.040, 0.200, 0, 0.042)], n=4)
    loft(p, "rubber", c @ at(0, 0, 0, 0, -90), [(0.104, 0.284, 0.050, 0.0, 0, -0.030), (0.104, 0.284, 0.050, 0.018, 0, -0.030)], n=4)


# --- the wall, bay by bay ----------------------------------------------------------------------------

def low_panels(p, w, cuts, seed, mats=None, vents=()):
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        panel(p, w, a, b, *LOW, (mats or {}).get(k, "crew_cream"), seed=seed + k, loose=2 if (seed + k) % 5 == 0 else None)
        if k in vents:
            louvre(p, w, (a + b) / 2, 0.50, min(b - a - 0.20, 0.66), 0.36)


def upper_pads(p, w, cuts, seed, mats=("crew_felt",), leave=()):
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if k not in leave:
            padded(p, w, a, b, *HIGH, mats[k % len(mats)], seed + k, max(2, round((b - a) / 0.26)))
        if 0 < k:
            stile(p, w, a, HIGH[0], HIGH[1], 0.014, 0.006)


def behind(p, w, a, b, y0, y1, seed):
    """What a panel hides, where one has gone: bare hull with its stiffeners, foil wadding, and a cable that was put in later."""
    fit.plating(p, w @ at(0, 0, 0.0), a, b, y0, y1, "primer", -0.20, True, (), 1.6)
    for x in (a, b):
        p.box("alu", w @ at(x, (y0 + y1) / 2, -0.090), (0.010, y1 - y0, 0.150), 0.001, "alu")
    for y in (y0, y1):
        p.box("alu", w @ at((a + b) / 2, y, -0.090), (b - a, 0.010, 0.150), 0.001, "alu")
    m, h = (a + b) / 2, y1 - y0
    way = [((a + 0.10, y0 + 0.02), (a + 0.16, y0 + h * 0.35), (a + 0.42, y0 + h * 0.58), (b - 0.12, y1 - h * 0.25), (b - 0.10, y1 - 0.02)), ((m + 0.08, y0 + 0.02), (m + 0.08, y0 + h * 0.35), (m + 0.075, y0 + h * 0.65), (m + 0.075, y1 - 0.02)),
           ((a + 0.02, y0 + h * 0.70), (a + 0.30, y0 + h * 0.62), (b - 0.30, y0 + h * 0.66), (b - 0.02, y0 + h * 0.72)), ((b - 0.09, y0 + 0.02), (b - 0.09, y0 + h * 0.35), (b - 0.095, y0 + h * 0.65), (b - 0.095, y1 - 0.02))][seed % 4]
    pts = [w @ Vector((x, y, -0.14 if k in (0, len(way) - 1) else -0.11)) for k, (x, y) in enumerate(way)]
    loom(p, pts, 4 + seed % 3, seed, 0.012, (0.004, 0.008), ("cable", "cable_pale", "cable"), 0.24, 0.0, 6, 0.08)
    if seed % 4 == 1:  # a box somebody joined them in
        loft(p, "crew_grey", w @ at(m - 0.20, y0 + h * 0.55, -0.196), [(0.16, 0.11, 0.012, 0.0), (0.16, 0.11, 0.012, 0.055), (0.15, 0.10, 0.010, 0.060)], n=3)


def wall0(p, w):
    """By the way in. Coats and boots: forty-one hooks would not go on it, so they were shared by the watch."""
    lined(p, w, 10, mid=MID)
    low_panels(p, w, [-2.10, -1.02, 0.0], 3, vents=(0,))
    open_shelf(p, w, 0.03, 2.08, LOW[0] + 0.02, LOW[1] - 0.02, (0.42,), (0.72, 1.40), lamp=False, bar=False)
    boot(p, w, 0.22, LOW[0] + 0.03, -0.13, 6)
    boot(p, w, 0.36, LOW[0] + 0.03, -0.12, -3)
    boot(p, w, 0.95, LOW[0] + 0.45, -0.13, 4, "crew_pad")
    boot(p, w, 1.10, LOW[0] + 0.45, -0.10, 22, "crew_pad")
    boot(p, w, 1.62, LOW[0] + 0.03, -0.13, 2)
    panel(p, w, -2.10, 0.35, *MID, "crew_cream", seed=1)
    panel(p, w, 0.35, 2.10, *MID, "crew_cream", seed=2)
    p.box("crew_slate", w @ at(-0.20, 1.92, 0.008), (3.30, 0.115, 0.016), 0.003, "crew_slate")
    for k in range(12):
        x = -1.72 + k * 0.276
        hook(p, w, x, 1.915, 0.016)
        mark(p, w @ at(x, 1.965, 0.018), f"n{k + 1}", 0.022)
    coat(p, w, -1.72 + 2 * 0.276, 1.91, 0.98, 4, "crew_rust")
    coat(p, w, -1.72 + 3 * 0.276, 1.91, 1.06, 7, "crew_wool", 0.44)
    coat(p, w, -1.72 + 8 * 0.276, 1.91, 0.92, 9, "crew_slate", 0.38)
    mark(p, w @ at(-1.86, 2.20, 0), "c1", 0.090)
    mark(p, w @ at(0.55, 1.50, 0), "hand1", 0.30)
    upper_pads(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 30, ("crew_felt", "crew_felt", "crew_wool"))


def wall1(p, w):
    """The way to the crew's own lock. Its frame is a real door's: a plate with a hole, a seal, clamps."""
    for x0, x1, seed in ((-HALF, -1.40, 21), (1.40, HALF, 22)):
        lined(p, w, seed, x0, x1, MID)
        m = (x0 + x1) / 2
        panel(p, w, x0 + 0.03, x1 - 0.03, *LOW, "crew_cream", seed=seed)
        panel(p, w, x0 + 0.03, x1 - 0.03, *MID, "crew_cream", seed=seed + 1)
        upper_pads(p, w, [x0 + 0.03, x1 - 0.03], seed)
        for s in (-0.16, 0.0, 0.16):  # what comes to the lock comes down from overhead
            p.tube("crew_grey" if s else "copper", w @ Vector((m + s * 0.5, CHANNEL[1] - 0.02, -0.02)), w @ Vector((m + s * 0.5, CHANNEL[1] + 0.02, -0.02)), 0.010, 8)
    mark(p, w @ at(-1.78, 1.86, 0), "suits", 0.21)
    rail(p, w, 1.52, 2.04, 0.98)
    # The frame stands where it always stood; only how it is made has changed.
    g = w @ at(0, 0, 0)
    hole = moved(rounded(2.10, 2.50, 0.42, 8), 0, 1.25)
    moulded(p, "crew_grey", at(13.80, 0, 0, -90), moved(rounded(2.74, 3.00, 0.30, 6), 0, 1.35), 0.44, [hole], 0.012)
    pierced(p, "rubber", g @ at(0, 0, 0.018), moved(rounded(2.26, 2.66, 0.50, 8), 0, 1.25), [moved(rounded(2.13, 2.53, 0.435, 8), 0, 1.25)], 0.020, 0.005, "rubber")
    for y in (0.42, 1.25, 2.08):  # clamps, thrown back
        for s in (-1, 1):
            c = g @ at(s * 1.235, y, 0.004)
            loft(p, "crew_slate", c, [(0.080, 0.150, 0.012, 0.0), (0.080, 0.150, 0.012, 0.020), (0.060, 0.130, 0.010, 0.026)], n=3)
            p.lathe("steel", c @ at(0, 0, 0.026, 0, FACE), [(0.020, 0), (0.020, 0.018), (0.012, 0.022), (0, 0.022)], 12)
            loft(p, "tag_red", c @ at(0, 0, 0.034, 0, 0, 180 + s * 14) @ at(0, 0.055, 0), [(0.030, 0.150, 0.012, 0.0), (0.030, 0.150, 0.012, 0.010), (0.022, 0.140, 0.010, 0.014)], n=3)
    p.slab("steel", at(13.62, 0, 0), soften([(-0.52, -0.02), (0.60, -0.02), (0.60, 0.035), (-0.40, 0.035), (-0.52, 0.0)], 0.01, 2), 2.26, 0.006)
    for x in (-0.95, -0.32, 0.32, 0.95):
        p.lathe("steel", at(13.18, 0.034, x), [(0.012, 0), (0.010, 0.004), (0, 0.004)], 8)
    panel(p, w, -1.40, 1.40, 2.90, HIGH[1], "crew_cream", seed=5)
    p.box("rubber", w @ at(0, 3.28, -0.016), (2.78, 0.78, 0.006), 0)
    p.box("shadow", w @ at(0, 3.28, -0.030), (2.78, 0.80, 0.006), 0)
    pierced(p, "crew_slate", w @ at(0, 0, -0.030), moved(rounded(2.80, 2.98, 0.01, 1), 0, 1.47), [moved(rounded(2.50, 2.72, 0.30, 6), 0, 1.33)], 0.010, 0.002, "crew_slate")  # round the frame, or one sees out past its corners
    strake(p, w, -1.40, 1.40, HIGH[1] + 0.022, 0.044, 0.016)
    for x in (-0.30, 0.0, 0.30):
        p.tube("crew_grey", w @ Vector((x, 3.70, -0.10)), w @ Vector((x, 5.17, -0.10)), 0.016, 10)
    mark(p, w @ at(1.30, 3.44, 0), "c2", 0.090)
    p.box("crew_slate", w @ at(0, 4.46, -0.296), (2.9, 1.54, 0.006), 0)


def wall2(p, w):
    """The seed bay: what the garden grew, dry in drawers, each named in somebody's hand. And who watered."""
    lined(p, w, 12, mid=MID, short=(0.62,))
    low_panels(p, w, [-2.10, -0.70, 0.70, 2.10], 7, {1: "crew_grey"}, (2,))
    names, cols, rows = ["beans", "greens", "wheat", "onion", "dill", "chard", "flax", "what"], 5, 4
    a, b = (1.62 + 0.0) / cols, (MID[1] - MID[0] - 0.02) / rows
    x0, y0 = -2.08, MID[0] + 0.01
    p.box("shadow", w @ at(x0 + 0.81, (MID[0] + MID[1]) / 2, -0.018), (1.66, MID[1] - MID[0], 0.004), 0)
    for j in range(rows):
        for i in range(cols):
            x, y, out = x0 + (i + 0.5) * a, y0 + (j + 0.5) * b, 0.0
            if (i, j) == (3, 1):
                out = 0.17
            elif (i, j) in ((0, 2), (4, 0)):
                out = 0.012
            c = w @ at(x, y, out)
            loft(p, "crew_cream", c @ at(0, 0, -0.012), [(a - 0.008, b - 0.008, 0.008, 0.0), (a - 0.008, b - 0.008, 0.008, 0.010), (a - 0.012, b - 0.012, 0.006, 0.012)], n=2)
            bezel(p, "crew_bronze", c @ at(0, b * 0.10, 0), (a * 0.56, 0.062, 0.006), (a * 0.56 - 0.012, 0.050, 0.004), 0.004, 0.001, n=2)
            p.pipe("crew_bronze", [c @ Vector(v) for v in ((-0.035, -b * 0.20, 0), (-0.035, -b * 0.20, 0.022), (0.035, -b * 0.20, 0.022), (0.035, -b * 0.20, 0))], 0.0036, 0.010, 6)
            mark(p, c @ at(0, b * 0.10, 0), "s_" + names[(i * 3 + j * 5) % 8] if (i, j) != (4, 3) else "s_what", 0.042)
            if out > 0.1:
                for s in (-1, 1):
                    p.box("crew_grey", c @ at(s * (a / 2 - 0.012), -0.01, -0.09), (0.004, b * 0.7, 0.16), 0)
                p.box("soil", c @ at(0, b * 0.10, -0.09), (a - 0.03, 0.004, 0.16), 0)
    stile(p, w, -0.44, *MID)
    panel(p, w, -0.43, 0.62, *MID, "crew_cream", seed=9)
    pinned(p, w, -0.08, 1.86, "round", 0.46, -1.2)
    pinned(p, w, 0.36, 1.92, "tree", 0.24, 2.0)
    mark(p, w @ at(0.30, 1.52, 0), "hand2", 0.24)
    stile(p, w, 0.63, *MID)
    open_shelf(p, w, 0.68, 2.06, MID[0] + 0.03, MID[1] - 0.03, (0.48,))
    y = MID[0] + 0.036
    for x, r, h, m in ((0.80, 0.055, 0.20, "ceramic"), (0.92, 0.042, 0.15, "copper"), (1.03, 0.055, 0.17, "skin_pale"), (1.62, 0.07, 0.24, "crew_slate"), (1.80, 0.048, 0.13, "ceramic")):
        jar(p, w, x, y, -0.15, r, h, m)
    crate(p, w, 1.34, y + 0.48, -0.15, 0.40, 0.17, 0.22, "crew_grey", "s_flax", 0.05)
    crate(p, w, 0.90, y + 0.48, -0.15, 0.34, 0.17, 0.22, "crew_pad", "s_beans", 0.05)
    flex(p, [w @ Vector(v) for v in ((1.66, y + 0.52, -0.16), (1.78, y + 0.51, -0.08), (1.96, y + 0.52, -0.10), (2.00, y + 0.53, -0.19), (1.82, y + 0.54, -0.22), (1.70, y + 0.55, -0.15), (1.84, y + 0.555, -0.07), (1.97, y + 0.56, -0.15))], 0.010, "cable_pale", False)
    # The bed's own water: a branch off the channel, a valve, and down through the wall to the planter's foot.
    v = w @ at(0.62, CHANNEL[0] + 0.042, 0)
    p.pipe("crew_grey", [v @ Vector(q) for q in ((0, 0, -0.070), (0, 0, 0.030), (0, -0.30, 0.030), (0, -0.30, -0.06))], 0.013, 0.03, 10)
    p.lathe("crew_bronze", v @ at(0, 0, -0.01, 0, FACE), [(0.013, 0), (0.024, 0.004), (0.024, 0.034), (0.013, 0.040)], 12)
    p.lathe("crew_bronze", v @ at(0, -0.15, 0.030), [(0.013, -0.040), (0.021, -0.034), (0.021, 0.034), (0.013, 0.040)], 12)
    loft(p, "tag_red", v @ at(0, -0.15, 0.052, 0, 0, 38), [(0.090, 0.018, 0.006, 0.0), (0.090, 0.018, 0.006, 0.008), (0.084, 0.012, 0.004, 0.011)], n=3)
    mark(p, w @ at(0.86, 0.93, 0), "bedwater", 0.085)
    mark(p, w @ at(0.66, 0.70, 0), "scale1", 0.34)
    mark(p, w @ at(0.50, 2.27, 0), "c3", 0.075)
    upper_pads(p, w, [-2.10, -0.70, 0.70, 2.10], 40, ("crew_felt",))


def wall3(p, w):
    """The books, over a bench, with a lamp to read by. Bring them back: nearly everybody did."""
    lined(p, w, 13, mid=MID, cove=False)
    low_panels(p, w, [-2.10, -1.05, 0.02, 1.08, 2.10], 13)
    open_shelf(p, w, -2.05, 0.86, MID[0] + 0.03, MID[1] - 0.03, (0.33, 0.66), (-0.62,))
    y = MID[0] + 0.036
    books(p, w, -2.03, -0.66, y, 1, gaps=((-1.30, -1.12),))
    books(p, w, -2.03, -1.02, y + 0.33, 2)
    pile(p, w, -0.80, y + 0.33, -0.15, 3, 4, 20)
    books(p, w, -1.86, -0.66, y + 0.66, 4, gaps=((-1.52, -1.38),))
    books(p, w, -0.60, 0.34, y, 5)
    jar(p, w, 0.62, y, -0.15, 0.075, 0.19, "crew_slate", None)
    books(p, w, -0.36, 0.84, y + 0.33, 6, gaps=((0.08, 0.36),))
    pile(p, w, -0.36, y + 0.66, -0.14, 8, 2, -12)
    books(p, w, 0.18, 0.80, y + 0.66, 9)
    stile(p, w, 0.90, *MID)
    panel(p, w, 0.91, 2.10, *MID, "crew_cream", seed=8)
    mark(p, w @ at(1.50, 2.14, 0), "books", 0.115)
    mark(p, w @ at(1.62, 1.72, 0), "h_first", 0.055, 4)
    # The lamp: a jointed arm, still pulled down to where somebody's lap was.
    c = w @ at(1.16, 1.74, 0)
    p.lathe("crew_slate", c @ at(pitch=FACE), [(0.050, 0), (0.050, 0.012), (0.022, 0.018), (0.022, 0.045), (0, 0.045)], 18)
    arm = [c @ Vector(v) for v in ((0, 0, 0.04), (0.02, 0.27, 0.10), (0.20, 0.10, 0.34))]
    for a, b in zip(arm, arm[1:]):
        p.tube("alu", a, b, 0.008, 8)
    for a in arm[1:]:
        p.lathe("steel", at(*a, 0, 0, 90), [(0, -0.014), (0.015, -0.014), (0.015, 0.014), (0, 0.014)], 12)
    h = aim(arm[2], arm[2] + (w.to_3x3() @ Vector((0.25, -0.85, 0.40))))
    p.lathe("crew_slate", h @ at(0, -0.44, 0), [(0.018, -0.02), (0.022, 0.02), (0.060, 0.090), (0.057, 0.090), (0.020, 0.024)], 18)
    p.lathe("strip_dead", h @ at(0, -0.44, 0), [(0.040, 0.066), (0, 0.066)], 14)
    rail(p, w, -1.95, -0.62, 0.965)
    mark(p, w @ at(1.88, 2.24, 0), "c4", 0.090)
    upper_pads(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 50, ("crew_wool", "crew_felt", "crew_felt"))


def wall4(p, w):
    """Behind the galley counter: a steel splash, the board the cups hang on, and cupboards with a lamp under them."""
    lined(p, w, 14, short=(-1.2,))
    low_panels(p, w, [-2.10, -0.70, 0.70, 2.10], 17)
    p.box("rubber", w @ at(0, 2.24, -0.016), (4.20, 1.90, 0.006), 0)
    for a, b, seed in ((-2.10, -1.36, 1), (1.36, 2.10, 2)):
        panel(p, w, a, b, MID[0], 1.96, "crew_cream", seed=seed)
    p.box("crew_slate", w @ at(0, 1.63, -0.004), (2.70, 0.654, 0.012), 0.002, "crew_slate")
    for x in (-1.355, 1.355):
        stile(p, w, x, MID[0], 1.96, 0.016)
    # Cupboards, a hand deep in front of the wall. One has lost its door, and nobody made another.
    y0, y1, d = 2.00, 2.62, 0.17
    cuts = [-2.10, -1.40, -0.70, 0.0, 0.70, 1.40, 2.10]
    for y in (y0, y1):
        p.box("crew_grey", w @ at(0, y, d / 2 - 0.06), (4.20, 0.014, d + 0.10), 0.002, "crew_grey")
    for x in cuts:
        p.box("crew_grey", w @ at(x * 0.998, (y0 + y1) / 2, d / 2 - 0.06), (0.014, y1 - y0, d + 0.09), 0)
    p.box("crew_slate", w @ at(0, (y0 + y1) / 2, -0.10), (4.19, y1 - y0, 0.004), 0)
    p.box("strip", w @ at(-0.1, y0 - 0.0215, d - 0.060), (3.30, 0.004, 0.034), 0)
    p.box("alu", w @ at(-0.1, y0 - 0.013, d - 0.060), (3.42, 0.012, 0.060), 0.002, "alu")
    p.box("alu", w @ at(0, y0 - 0.022, d - 0.012), (4.20, 0.054, 0.010), 0.002, "alu")
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if k == 3:
            p.box("crew_grey", w @ at((a + b) / 2, y0 + 0.31, 0.03), (b - a - 0.02, 0.010, 0.22), 0)
            bowls(p, w, a + 0.16, y0 + 0.010, 0.05, 0.075, 6)
            bowls(p, w, a + 0.35, y0 + 0.010, 0.05, 0.085, 4, "crew_slate")
            bowls(p, w, a + 0.55, y0 + 0.010, 0.04, 0.062, 7)
            jar(p, w, a + 0.14, y0 + 0.316, 0.05, 0.050, 0.18, "ceramic", None)
            jar(p, w, a + 0.27, y0 + 0.316, 0.04, 0.045, 0.14, "copper")
            jar(p, w, a + 0.40, y0 + 0.316, 0.05, 0.058, 0.20, "skin_pale")
            mark(p, w @ at(a + 0.40, y0 + 0.40, 0.110), "t_salt", 0.030, -3)
            for y in (0.08, 0.40):
                p.tube("steel", w @ Vector((a, y0 + y, d - 0.01)), w @ Vector((b, y0 + y, d - 0.01)), 0.004, 7)
            continue
        leaf_door(p, w, a, b, y0 + 0.004, y1 - 0.004, "crew_grey" if k != 5 else "crew_cream", 24 if k == 1 else 0, d + 0.010)
        if k == 1:
            jar(p, w, a + 0.3, y0 + 0.01, 0.04, 0.06, 0.22, "ceramic")
    mark(p, w @ at(1.05, y0 + 0.30, d + 0.012), "hand1", 0.26)
    mark(p, w @ at(-1.72, 1.66, 0), "water", 0.165)
    mark(p, w @ at(1.72, 1.66, 0), "hob", 0.165)
    mark(p, w @ at(1.90, 2.94, 0.03), "c5", 0.090)
    # Over them, where steam went: a hood's grille and hard panels, no cloth.
    for a, b in ((-2.10, -0.70), (-0.70, 0.70), (0.70, 2.10)):
        panel(p, w, a, b, 2.66, HIGH[1], "crew_cream", seed=round(a * 10))
    louvre(p, w, 1.24, 3.05, 0.72, 0.30)
    mark(p, w @ at(1.24, 3.26, 0), "air", 0.075)


def wall5(p, w):
    """Where one washed, and what was kept for whoever got hurt."""
    lined(p, w, 15, mid=MID, short=(1.3,))
    low_panels(p, w, [-2.10, -1.20, 0.35, 2.10], 23, vents=())
    louvre(p, w, -0.42, 0.62, 1.18, 0.62, 16)
    mark(p, w @ at(-1.66, 0.88, 0), "air2", 0.085)
    panel(p, w, -2.10, -0.10, *MID, "crew_cream", seed=3)
    # A mirror of polished plate, a shelf under it, a basin no bigger than two hands that folds up.
    bezel(p, "alu", w @ at(-1.05, 1.90, 0), (0.94, 0.72, 0.03), (0.90, 0.68, 0.02), 0.012, 0.004, n=4)
    p.box("mirror", w @ at(-1.05, 1.90, 0.002), (0.91, 0.69, 0.004), 0)
    p.box("alu", w @ at(-1.05, 1.475, 0.050), (0.94, 0.006, 0.10), 0.001, "alu")
    p.tube("steel", w @ Vector((-1.50, 1.505, 0.094)), w @ Vector((-0.60, 1.505, 0.094)), 0.0035, 7)
    for x, r, h, m in ((-1.40, 0.028, 0.10, "ceramic"), (-1.31, 0.020, 0.13, "crew_slate"), (-0.76, 0.034, 0.05, "copper")):
        jar(p, w, x, 1.478, 0.05, r, h, m, None if h < 0.12 else "steel")
    loft(p, "skin_white", w @ at(-1.05, 1.345, 0.0), [(0.52, 0.050, 0.02, 0.0), (0.52, 0.050, 0.02, 0.05), (0.44, 0.040, 0.018, 0.24), (0.40, 0.030, 0.014, 0.25)], n=4)
    stile(p, w, -0.09, *MID)
    # The first-aid locker, left open.
    x0, x1 = -0.05, 0.95
    open_shelf(p, w, x0 + 0.02, x1, MID[0] + 0.03, MID[1] - 0.03, (0.34, 0.66), lamp=True)
    y = MID[0] + 0.036
    for x, a, h, m in ((0.14, 0.18, 0.12, "skin_white"), (0.34, 0.14, 0.09, "skin_white"), (0.70, 0.30, 0.15, "crew_grey")):
        crate(p, w, x, y, -0.15, a, h, 0.20, m)
    for k in range(5):
        jar(p, w, 0.10 + k * 0.085, y + 0.34, -0.16 + 0.02 * (k % 2), 0.026, 0.09 + 0.02 * (k % 3), ("skin_white", "copper", "ceramic")[k % 3])
    folded(p, w, 0.72, y + 0.34, -0.15, 0.26, 0.12, 0.20, "lagging", 2, 5)
    folded(p, w, 0.24, y + 0.66, -0.15, 0.30, 0.14, 0.20, "lagging", 3, 4)
    leaf_door(p, w, x1 + 0.03, 2.08, *MID, "crew_cream", 0, 0.004)
    mark(p, w @ at(1.46, 1.94, 0.006), "aid", 0.20)
    mark(p, w @ at(1.96, 1.62, 0.006), "hand2", 0.26)
    mark(p, w @ at(1.92, 2.24, 0.006), "c6", 0.090)
    # The strap that gave, the joint that let go after it, and what was done about it.
    for k in range(9):
        p.lathe("strap", w @ at(1.24 + k * 0.012, CHANNEL[0] + 0.086, -0.078, 0, 0, 90), [(0.0105, -0.007), (0.0150 + 0.001 * (k % 3), -0.005), (0.0150, 0.006), (0.0105, 0.008)], 10)
    mark(p, w @ at(1.62, 0.96, 0), "t_leak", 0.060, -2.5)
    mark(p, w @ at(1.27, 0.80, 0), "scale3", 0.44)
    rail(p, w, 0.50, 1.10, 0.965)
    upper_pads(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 60, ("crew_felt", "crew_wool", "crew_felt"))


def wall6(p, w):
    """Games and one thing with strings, over the second bench. A game was left where it stood."""
    lined(p, w, 16, mid=MID)
    low_panels(p, w, [-2.10, -0.72, 0.72, 2.10], 31, {2: "crew_grey"})
    panel(p, w, -2.10, -0.60, *MID, "crew_cream", seed=4)
    # A lute somebody made out of a cable tray, a hatch lid, and four winding wires.
    g = w @ at(-1.42, 1.80, 0.03, 0, 0, 11)
    loft(p, "crew_pad", g @ at(0, -0.20, 0), [(0.27, 0.34, 0.12, 0.0), (0.29, 0.36, 0.13, 0.012), (0.29, 0.36, 0.13, 0.055), (0.27, 0.34, 0.12, 0.062)], n=6)
    p.lathe("shadow", g @ at(0, -0.17, 0.0625, 0, FACE), [(0.036, 0), (0.036, 0.0006), (0, 0.0006)], 18)
    loft(p, "alu", g @ at(0, 0.20, 0.030), [(0.036, 0.50, 0.006, 0.0), (0.040, 0.50, 0.006, 0.030), (0.036, 0.49, 0.005, 0.034)], n=2)
    loft(p, "crew_slate", g @ at(0, 0.47, 0.024), [(0.056, 0.11, 0.010, 0.0), (0.056, 0.11, 0.010, 0.022)], n=2)
    p.box("crew_slate", g @ at(0, -0.29, 0.066), (0.10, 0.012, 0.010), 0.001, "crew_slate")
    for k in range(4):
        x = (k - 1.5) * 0.009
        p.tube("steel", g @ Vector((x * 1.5, -0.29, 0.073)), g @ Vector((x, 0.44, 0.069)), 0.0007, 4)
        p.lathe("steel", g @ at((-1 if k % 2 else 1) * 0.034, 0.45 + 0.022 * (k // 2), 0.034, 0, 0, 90), [(0.005, -0.012), (0.005, 0.012), (0, 0.012)], 6)
    hook(p, w, -1.52, 2.22, 0.0)
    mark(p, w @ at(-0.86, 1.62, 0), "tally", 0.10)
    stile(p, w, -0.59, *MID)
    open_shelf(p, w, -0.54, 1.40, MID[0] + 0.03, MID[1] - 0.03, (0.50,), (0.50,))
    y = MID[0] + 0.036
    # The board, tipped a little to be seen, and the men on it: nuts on one side, ends of copper pipe on the other.
    b = w @ at(-0.04, y + 0.014, -0.135, 6)
    p.box("crew_slate", b, (0.30, 0.024, 0.25), 0.002, "crew_slate")
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                p.box("skin_pale", b @ at((i - 3.5) * 0.031, 0.0125, (j - 3.5) * 0.029), (0.031, 0.001, 0.029), 0)
    q = random.Random(5)
    for k, (i, j) in enumerate(((1, 6), (2, 5), (4, 6), (5, 4), (6, 7), (3, 7), (0, 2), (3, 1), (4, 2), (5, 0), (6, 1), (2, 2), (7, 3))):
        r = q.choice(((0.0085, 0.016), (0.0085, 0.024), (0.0075, 0.034)))
        p.lathe("steel" if k < 6 else "copper", b @ at((i - 3.5) * 0.031, 0.013, (j - 3.5) * 0.029), [(r[0], 0), (r[0], r[1] * 0.4), (r[0] * 0.6, r[1] * 0.55), (r[0] * 0.75, r[1]), (0, r[1] * 1.05)], 6 if k < 6 else 9)
    crate(p, w, 0.30, y, -0.16, 0.24, 0.13, 0.20, "crew_pad")
    crate(p, w, 0.78, y, -0.15, 0.40, 0.20, 0.24, "crew_grey", "tag2", 0.036)
    crate(p, w, 1.18, y, -0.15, 0.30, 0.16, 0.24, "crew_rust")
    books(p, w, -0.50, 0.02, y + 0.50, 14)
    jar(p, w, 0.24, y + 0.50, -0.14, 0.06, 0.12, "ceramic", None)
    folded(p, w, 0.86, y + 0.50, -0.15, 0.46, 0.13, 0.24, "crew_wool", 5, 3)
    pile(p, w, 1.24, y + 0.50, -0.15, 6, 3)
    mark(p, w @ at(-0.42, y + 0.40, -0.283), "h_move", 0.045)
    stile(p, w, 1.44, *MID)
    panel(p, w, 1.45, 2.10, *MID, "crew_cream", seed=6)
    mark(p, w @ at(1.78, 2.22, 0), "c7", 0.090)
    c = w @ at(1.78, 1.72, 0)
    fit.box(p, c, 0.20, 0.26, 0.07, "crew_grey", 0, 3)
    mark(p, c @ at(0, 0.05, 0.07), "lamps1", 0.050)
    p.pipe("cable", [c @ Vector(v) for v in ((0.0, -0.13, 0.035), (0.0, -0.22, 0.035), (0.02, -0.34, 0.010), (0.02, -0.46, -0.07))], 0.007, 0.05, 7)
    rail(p, w, -0.60, 0.62, 0.965)
    mark(p, w @ at(-1.50, 0.34, 0), "kick", 0.22, 180)
    upper_pads(p, w, [-2.10, -0.70, 0.70, 2.10], 70, ("crew_felt", "crew_wool"))


def wall7(p, w):
    """Lockers, for whatever one person might call their own. One pad overhead was taken down to get at a cable, and never put back."""
    lined(p, w, 17, cove=False)
    low_panels(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 41, vents=(1,))
    p.box("shadow", w @ at(0, 1.83, -0.016), (4.20, 1.08, 0.006), 0)
    cuts = [-2.10 + k * 0.525 for k in range(9)]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if k == 5:  # gone, with whoever it was
            open_shelf(p, w, a + 0.03, b - 0.03, MID[0] + 0.03, MID[1] - 0.03, (0.62,), lamp=False, bar=False)
            jar(p, w, a + 0.16, MID[0] + 0.036, -0.14, 0.04, 0.10, "ceramic", None)
            pinned(p, w @ at(0, 0, -0.290), (a + b) / 2, 1.76, "tree", 0.20, -3)
            continue
        c = leaf_door(p, w, a, b, *MID, "crew_cream" if k != 2 else "crew_grey", 17 if k == 1 else 0, 0.004, f"n{k + 21}", 0.050)
        if k in (0, 6):
            mark(p, c @ at(0.17, -0.02, 0.001), f"hand{1 + k % 2}", 0.22)
    p.box("shadow", w @ at(-1.31, 1.83, -0.2), (0.50, 1.0, 0.004), 0)
    folded(p, w, -1.31, MID[0] + 0.02, -0.12, 0.38, 0.16, 0.20, "crew_rust", 8, 3)
    mark(p, w @ at(2.0, 0.88, 0), "c8", 0.090)
    upper_pads(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 80, ("crew_wool", "crew_felt", "crew_felt"), leave=(2,))
    behind(p, w, 0.012, 1.038, *HIGH, 5)


def wall8(p, w):
    """The bedding. A hole for each of forty-one, and in forty of them nothing."""
    lined(p, w, 18, mid=MID)
    low_panels(p, w, [-2.10, -0.70, 0.70, 2.10], 51)
    x0, x1, cols, rows = -2.06, 1.20, 11, 4
    a, b = (x1 - x0) / cols, (MID[1] - MID[0] - 0.06) / rows
    y0 = MID[0] + 0.03
    p.box("crew_slate", w @ at((x0 + x1) / 2, (MID[0] + MID[1]) / 2, -0.29), (x1 - x0, b * rows, 0.004), 0)
    for i in range(cols + 1):
        p.box("crew_grey", w @ at(x0 + i * a, y0 + b * rows / 2, -0.143), (0.008, b * rows, 0.29), 0)
        p.box("alu", w @ at(x0 + i * a, y0 + b * rows / 2, 0.003), (0.014, b * rows + 0.02, 0.008), 0.001, "alu")
    for j in range(rows + 1):
        p.box("crew_grey", w @ at((x0 + x1) / 2, y0 + j * b, -0.143), (x1 - x0, 0.008, 0.29), 0)
        p.box("alu", w @ at((x0 + x1) / 2, y0 + j * b, 0.003), (x1 - x0 + 0.014, 0.022, 0.010), 0.001, "alu")
    for n in range(41):
        i, j = n % cols, rows - 1 - n // cols
        x, y = x0 + (i + 0.5) * a, y0 + j * b
        mark(p, w @ at(x, y + 0.0005, 0.008), f"n{n + 1}", 0.016)
        if n == 16:
            folded(p, w, x, y + 0.006, -0.13, a - 0.03, 0.135, 0.25, "crew_rust", 11, 4)
        if n == 29:  # a strap that was round one
            p.pipe("strap", [w @ Vector(v) for v in ((x - 0.07, y + 0.010, -0.10), (x + 0.02, y + 0.012, -0.03), (x + 0.06, y - 0.01, 0.012), (x + 0.065, y - 0.16, 0.014))], 0.006, 0.03, 5)
    p.box("crew_slate", w @ at(x0 + 9.5 * a, y0 + b / 2, 0.0), (a * 3 - 0.012, b - 0.024, 0.006), 0.001, "crew_slate")
    stile(p, w, 1.225, *MID)
    panel(p, w, 1.235, 2.10, *MID, "crew_cream", seed=7)
    pinned(p, w, 1.64, 1.86, "beds", 0.60, 1.0)
    mark(p, w @ at(1.98, 2.28, 0), "c9", 0.072)
    mark(p, w @ at(-1.40, 0.90, 0), "bed1", 0.062)
    mark(p, w @ at(0.0, 0.90, 0), "bed2", 0.062)
    mark(p, w @ at(1.62, 0.84, 0), "stay", 0.17)
    louvre(p, w, 1.40, 0.44, 0.62, 0.30)
    rail(p, w, -0.62, 0.62, 0.78)
    upper_pads(p, w, [-2.10, -1.05, 0.0, 1.05, 2.10], 90, ("crew_felt", "crew_felt", "crew_wool"))


def wall9(p, w):
    """Mending: a leaf of steel that lets down, a lamp over it, and every tool drawn round, so that one that is gone can be seen to be."""
    lined(p, w, 19, mid=MID)
    low_panels(p, w, [-2.10, -1.05, 0.0, 2.10], 61, {0: "crew_grey"})
    x0, x1 = -1.90, 0.55
    p.box("crew_felt", w @ at((x0 + x1) / 2, 1.94, -0.004), (x1 - x0, 0.80, 0.012), 0.001, "crew_felt")
    bezel(p, "alu", w @ at((x0 + x1) / 2, 1.83, -0.004), (x1 - x0 + 0.05, 1.06, 0.014), (x1 - x0, 1.02, 0.008), 0.014, 0.003, n=2)
    # Tools: what each is matters less than that no two are alike.
    for x, long, wide, m in ((-1.76, 0.26, 0.030, "steel"), (-1.62, 0.22, 0.022, "steel"), (-1.50, 0.18, 0.020, "steel"), (-1.12, 0.30, 0.040, "steel"), (-0.94, 0.20, 0.026, "copper"), (-0.44, 0.24, 0.018, "steel")):
        c = w @ at(x, 2.24, 0.004)
        p.lathe("steel", c @ at(0, 0, 0, 0, FACE), [(0.004, 0), (0.004, 0.03), (0, 0.031)], 6)
        loft(p, m, c @ at(0, -long * 0.30, 0.008), [(wide, long * 0.62, wide * 0.3, 0.0), (wide, long * 0.62, wide * 0.3, 0.008)], n=2)
        loft(p, "crew_slate" if x < -1 else "crew_rust", c @ at(0, -long * 0.82, 0.003), [(wide * 1.1, long * 0.44, wide * 0.45, 0.0), (wide * 1.3, long * 0.44, wide * 0.5, 0.010), (wide * 1.1, long * 0.44, wide * 0.45, 0.020)], n=3)
    for x, long, wide in ((-1.34, 0.24, 0.034), (-0.70, 0.27, 0.030)):  # only their shapes are left
        for s, e in ((0.004, "skin_pale"), (0.0, "crew_felt")):
            loft(p, e, w @ at(x, 2.24 - long / 2, 0.0021 + (0.0004 if s == 0 else 0)), [(wide + s * 2, long + s * 2, wide * 0.4, 0.0), (wide + s * 2, long + s * 2, wide * 0.4, 0.0006)], n=3)
    loft(p, "crew_grey", w @ at(0.24, 1.94, 0.0), [(0.44, 0.34, 0.014, 0.0), (0.44, 0.34, 0.014, 0.075), (0.43, 0.33, 0.012, 0.080)], n=3)
    for j in range(3):
        for i in range(3):
            c = w @ at(0.24 + (i - 1) * 0.142, 1.94 + (j - 1) * 0.108, 0.080 + (0.05 if (i, j) == (1, 0) else 0))
            loft(p, "crew_cream", c, [(0.134, 0.100, 0.006, 0.0), (0.134, 0.100, 0.006, 0.006)], n=2)
            p.lathe("steel", c @ at(0, -0.02, 0.006, 0, FACE), [(0.005, 0), (0.005, 0.008), (0.008, 0.012), (0, 0.013)], 8)
    mark(p, w @ at(0.24, 2.20, 0.004), "mend", 0.085)
    # The leaf, let down on two stays, and on it what was being mended.
    p.box("crew_top", w @ at(-0.67, 1.372, 0.150), (2.10, 0.012, 0.32), 0.003, "crew_top")
    p.box("alu", w @ at(-0.67, 1.360, 0.306), (2.10, 0.034, 0.010), 0.002, "alu")
    for x in (-1.66, 0.32):
        p.tube("steel", w @ Vector((x, 1.366, 0.28)), w @ Vector((x, 1.60, 0.010)), 0.005, 7)
        nut(p, w @ at(x, 1.60, 0.006, 0, FACE), 0.007)
    p.box("strap", w @ at(-0.92, 1.381, 0.16, 5), (0.46, 0.005, 0.22), 0.001, "strap")
    p.lathe("crew_slate", w @ at(-1.02, 1.384, 0.16), [(0, 0), (0.062, 0), (0.066, 0.012), (0.066, 0.050), (0.058, 0.060), (0.050, 0.060), (0.048, 0.030), (0, 0.030)], 20)
    for x, z, r in ((-0.86, 0.12, 0.020), (-0.80, 0.19, 0.012), (-0.77, 0.14, 0.012), (-0.72, 0.21, 0.008)):
        p.lathe("copper" if r > 0.015 else "steel", w @ at(x, 1.384, z), [(r * 0.5, 0), (r, 0), (r, 0.006), (r * 0.5, 0.006)], 12)
    c = w @ at(-0.36, 1.378, 0.14)
    p.lathe("ceramic", c, [(0, 0), (0.036, 0), (0.038, 0.004), (0.038, 0.085), (0.034, 0.085), (0.034, 0.010), (0, 0.010)], 16)
    for k in range(4):
        p.tube(("steel", "crew_rust", "steel", "copper")[k], c @ Vector((0.010 * math.cos(k * 1.7), 0.01, 0.010 * math.sin(k * 1.7))), c @ Vector((0.034 * math.cos(k * 1.7), 0.15 + 0.012 * k, 0.034 * math.sin(k * 1.7))), 0.0035, 6)
    mark(p, w @ at(0.10, 1.379, 0.15, 0, -90), "rings1", 0.16)
    p.box("alu", w @ at(-0.67, 2.318, 0.030), (1.60, 0.022, 0.060), 0.003, "alu")
    p.box("strip", w @ at(-0.67, 2.3055, 0.032), (1.52, 0.004, 0.030), 0)
    stile(p, w, 0.60, *MID)
    panel(p, w, 0.61, 2.10, *MID, "crew_cream", seed=11)
    louvre(p, w, 1.36, 1.66, 0.86, 0.34)
    mark(p, w @ at(1.90, 2.20, 0), "c10", 0.090)
    c = w @ at(1.05, 2.06, 0)
    fit.box(p, c, 0.22, 0.20, 0.06, "crew_grey", 0, 3)
    mark(p, c @ at(0, 0.03, 0.06), "lamps2", 0.050)
    mark(p, w @ at(0.86, 0.36, 0), "kick", 0.22)
    upper_pads(p, w, [-2.10, -0.70, 0.70, 2.10], 100, ("crew_wool", "crew_felt"))


# --- the galley --------------------------------------------------------------------------------------

EMPTY = 16  # whose cup stands at the last door, counted from nought


def cups():
    """Forty-one hooks, a number under each, and forty cups. They came out of one mould, and no two of them were left as they came."""
    p, keep = Raw("Cups"), random.Random(41)
    w = WALL
    glaze = ("ceramic", "ceramic", "skin_white", "skin_pale", "crew_slate", "crew_grey", "ceramic", "tag_yellow", "copper", "skin_white")
    n = 0
    for row, many in enumerate((14, 14, 13)):
        y = 1.875 - row * 0.198
        p.box("alu", w @ at(0, y + 0.012, 0.006), (2.62, 0.030, 0.008), 0.002, "alu")
        for k in range(many):
            x = (k - 6.5) * 0.182
            p.pipe("steel", [w @ Vector((x, y + 0.012, 0.008)), w @ Vector((x, y + 0.012, 0.072)), w @ Vector((x, y + 0.030, 0.086))], 0.0036, 0.008, 7)
            p.lathe("steel", w @ at(x, y + 0.030, 0.086), [(0, -0.006), (0.004, -0.004), (0.006, 0.0), (0.004, 0.004), (0, 0.006)], 8)
            mark(p, w @ at(x + 0.052, y + 0.012, 0.0105), f"n{n + 1}", 0.017)
            if n != EMPTY:
                r, h, m = keep.uniform(0.033, 0.039), keep.uniform(0.076, 0.092), keep.choice(glaze)
                # It hangs by its handle, so that is on top; it lies on its side below it, its mouth turned out into the room.
                b = w @ at(x, y - r + 0.002, 0.072, keep.uniform(-72, -26), 0, -90)
                p.lathe(m, b @ at(0, -h / 2, 0), [(0, 0.0), (r * 0.80, 0.0), (r, h * 0.16), (r, h), (r * 0.92, h), (r * 0.90, h * 0.20), (0, h * 0.10)], 16)
                if keep.random() < 0.45:
                    p.lathe(keep.choice(("tag_yellow", "crew_slate", "copper", "skin_white")), b @ at(0, -h / 2, 0), [(r * 1.004, h * 0.62), (r * 1.014, h * 0.63), (r * 1.014, h * 0.74), (r * 1.004, h * 0.75)], 16)
                p.pipe(m, [b @ Vector(v) for v in ((-r * 0.94, h * 0.26, 0), (-r - 0.026, h * 0.20, 0), (-r - 0.026, -h * 0.20, 0), (-r * 0.94, -h * 0.26, 0))], 0.0050, 0.014, 7)
            n += 1
    return p.done()


def counter():
    """Four metres of steel to wash, cut and cook on, with a rod along its front so that a pan stays where it was put when she turns."""
    p = Raw("Counter")
    wide, top, back, front = 3.90, 0.902, -0.578, 0.330
    half = wide / 2
    bowl = moved(rounded(0.60, 0.36, 0.07, 6), -0.90, 0.02)
    pierced(p, "crew_top", at(0, top - 0.015, (back + front) / 2, 0, -90), rounded(wide, front - back, 0.012, 3), [moved(bowl, 0, (back + front) / 2)], 0.030, 0.004, "crew_top")
    rows = [[Vector((-0.90 + x * k, y, -0.02 - z * k)) for x, z in rounded(0.60, 0.36, 0.07, 6)] for k, y in ((1.0, 0.888), (0.985, 0.800), (0.93, 0.735), (0.70, 0.722), (0.10, 0.716))]
    commons.lofted(p, "steel", rows, True, (-0.9, 60, 0))
    p.lathe("shadow", at(-0.90, 0.7165, -0.02), [(0.030, 0.0), (0.030, 0.002), (0, 0.002)], 16)
    p.lathe("steel", at(-0.90, 0.7165, -0.02), [(0.036, 0.0), (0.036, 0.004), (0.029, 0.004)], 16)
    # The tap: one spout, a dose at a time, and a red lever to ask for it.
    t = at(-0.90, top, -0.315)
    p.lathe("steel", t, [(0.036, 0), (0.036, 0.008), (0.024, 0.016), (0.022, 0.10), (0.018, 0.106), (0, 0.106)], 18)
    p.pipe("steel", [t @ Vector(v) for v in ((0, 0.09, 0), (0, 0.30, 0), (0, 0.30, 0.22), (0, 0.23, 0.24))], 0.0125, 0.075, 12)
    p.lathe("crew_slate", t @ at(0, 0.222, 0.2415), [(0.0125, -0.014), (0.0165, -0.012), (0.0165, 0.012), (0.0125, 0.014)], 12)
    loft(p, "tag_red", t @ at(0.024, 0.066, 0, 90), [(0.016, 0.016, 0.005, 0.0), (0.016, 0.012, 0.004, 0.030), (0.022, 0.009, 0.004, 0.090)], n=3)
    # The rod, on posts.
    posts = [-half + 0.06, -1.32, -0.48, 0.30, 1.05, half - 0.06]
    for x in posts:
        p.lathe("steel", at(x, top, front - 0.022), [(0.011, 0), (0.011, 0.004), (0.0055, 0.007), (0.0055, 0.040), (0, 0.040)], 9)
    for a, b in ((posts[0], posts[1]), (posts[2], posts[5])):  # none in front of the basin
        p.tube("steel", (a, top + 0.036, front - 0.022), (b, top + 0.036, front - 0.022), 0.0058, 9)
        for x in (a, b):
            p.lathe("steel", at(x, top + 0.036, front - 0.022, 0, 0, 90), [(0, -0.010), (0.0058, -0.007), (0.0058, 0.007), (0, 0.010)], 9)
    # The hot plate: black glass let into the steel, four stops round the pan that is still on it.
    h = at(1.36, top, -0.10)
    p.box("screen_dead", h @ at(0, 0.0015, 0), (0.62, 0.007, 0.44), 0.001, "screen_dead")
    bezel(p, "steel", h @ at(0, 0.0, 0, 0, -90), (0.645, 0.465, 0.014), (0.618, 0.438, 0.008), 0.0065, 0.002, n=3)
    p.lathe("crew_slate", h @ at(-0.14, 0.005, -0.02), [(0, 0.0), (0.112, 0.0), (0.120, 0.012), (0.122, 0.128), (0.127, 0.131), (0.127, 0.136), (0.117, 0.136), (0.114, 0.016), (0, 0.012)], 26)
    p.lathe("steel", h @ at(-0.14, 0.141, -0.02, 0, 0, 2.2), [(0.128, 0), (0.127, 0.006), (0.08, 0.020), (0, 0.026)], 26)
    p.lathe("crew_slate", h @ at(-0.14, 0.166, -0.02), [(0.007, 0), (0.007, 0.014), (0.018, 0.020), (0.017, 0.030), (0, 0.033)], 12)
    for s in (-1, 1):
        p.pipe("crew_slate", [h @ Vector((-0.14 + s * v, 0.108, -0.02 + u)) for v, u in ((0.118, -0.035), (0.150, -0.035), (0.150, 0.035), (0.118, 0.035))], 0.0065, 0.012, 7)
    # What was left out: a tin of spoons, a board, a jar.
    c = at(0.66, top, -0.36)
    p.lathe("ceramic", c, [(0, 0), (0.048, 0), (0.050, 0.004), (0.050, 0.120), (0.046, 0.120), (0.046, 0.010), (0, 0.010)], 18)
    q = random.Random(8)
    for k in range(7):
        a, lean = k * 0.9, q.uniform(0.02, 0.05)
        foot, tip = c @ Vector((0.018 * math.cos(a), 0.012, 0.018 * math.sin(a))), c @ Vector(((0.018 + lean) * math.cos(a), q.uniform(0.17, 0.23), (0.018 + lean) * math.sin(a)))
        m = q.choice(("steel", "steel", "crew_pad"))
        p.tube(m, foot, tip, 0.0032, 6)
        loft(p, m, aim(tip, tip + (tip - foot).normalized() * 0.01) @ at(0, 0, 0, a * 57, -90), [(0.006, 0.004, 0.0015, -0.004), (0.030, 0.007, 0.003, 0.018), (0.032, 0.007, 0.003, 0.034), (0.014, 0.004, 0.0015, 0.052)], n=2)
    loft(p, "crew_pad", at(0.98, top + 0.17, back + 0.045, 0, -10), [(0.24, 0.34, 0.02, 0.0), (0.24, 0.34, 0.02, 0.016)], n=4)
    jar(p, at(0, 0, 0), 0.52, top, -0.44, 0.062, 0.21, "skin_pale")
    # The carcase: a frame on feet over a dark kick, and fronts let into it, no two alike in what is behind them.
    p.box("rubber", at(0, 0.055, -0.06), (wide - 0.10, 0.110, 0.62), 0)
    for k in range(5):
        p.lathe("steel", at(-half + 0.12 + k * (wide - 0.24) / 4, 0, front - 0.05), [(0, 0), (0.026, 0), (0.026, 0.008), (0.012, 0.012), (0.012, 0.11)], 12)
    p.box("crew_grey", at(0, 0.495, (back + front) / 2 - 0.012), (wide - 0.004, 0.755, front - back - 0.028), 0.003, "crew_grey")
    y0, y1, z = 0.128, 0.858, front - 0.022
    cuts = [-half + 0.012, -1.30, -0.46, 0.30, 1.04, half - 0.012]
    w = at(0, 0, z)
    p.box("shadow", w @ at(0, (y0 + y1) / 2, 0.0), (wide - 0.024, y1 - y0, 0.004), 0)
    leaf_door(p, w, cuts[0], cuts[1], y0, y1, "crew_slate", 0, 0.020)
    leaf_door(p, w, cuts[1], cuts[2], y0, y1, "crew_slate", 0, 0.020)
    louvre(p, w, (cuts[1] + cuts[2]) / 2 - 0.04, 0.27, 0.46, 0.17, 5, "crew_slate", 0.0215)
    ys = [y0, 0.40, 0.63, y1]
    for j, (a, b) in enumerate(zip(ys, ys[1:])):  # drawers; the middle one came out of another ship's galley
        out = 0.020 + (0.055 if j == 2 else 0)
        m = w @ at((cuts[2] + cuts[3]) / 2, (a + b) / 2, out)
        ww = cuts[3] - cuts[2] - 0.008
        loft(p, "crew_slate" if j != 1 else "crew_cream", m @ at(0, 0, -0.018), [(ww, b - a - 0.008, 0.010, 0.0), (ww, b - a - 0.008, 0.010, 0.016), (ww - 0.005, b - a - 0.013, 0.008, 0.0185)], n=3)
        p.pipe("crew_bronze", [m @ Vector(v) for v in ((-0.12, (b - a) * 0.22, 0), (-0.12, (b - a) * 0.22, 0.030), (0.12, (b - a) * 0.22, 0.030), (0.12, (b - a) * 0.22, 0))], 0.0062, 0.014, 8)
        if j == 2:
            for s in (-1, 1):
                p.box("alu", m @ at(s * (ww / 2 - 0.012), 0, -0.05), (0.003, 0.13, 0.08), 0)
    leaf_door(p, w, cuts[3], cuts[4], y0, y1, "crew_slate", 0, 0.020)
    mark(p, w @ at(0.62, 0.72, 0.0225), "tag4", 0.030)
    # Two ovens under the plate, let into one steel front: shut boxes with a gasket and a lever, for a pot must stay in when she turns.
    m = w @ at((cuts[4] + cuts[5]) / 2, (y0 + y1) / 2, 0.020)
    a, b = cuts[5] - cuts[4] - 0.008, y1 - y0 - 0.008
    p.box("crew_top", m @ at(0, 0, -0.012), (a, b, 0.012), 0.002, "crew_top")
    for y, h in ((0.100, 0.330), (-0.215, 0.250)):
        loft(p, "rubber", m @ at(0, y, -0.007), [(a - 0.070, h + 0.014, 0.034, 0.0), (a - 0.070, h + 0.014, 0.034, 0.005)], n=4)
        loft(p, "steel", m @ at(0, y, -0.006), [(a - 0.084, h, 0.028, 0.0), (a - 0.084, h, 0.028, 0.020), (a - 0.092, h - 0.008, 0.025, 0.024)], n=4)
        c = m @ at(a / 2 - 0.105, y + 0.015, 0.018)
        p.lathe("steel", c @ at(pitch=FACE), [(0.026, 0), (0.026, 0.004), (0.014, 0.007), (0.014, 0.022), (0, 0.022)], 16)
        loft(p, "tag_red", c @ at(0, 0.018, 0.020) @ at(0, 0, 0, 0, 90), [(0.018, 0.010, 0.004, 0.0), (0.026, 0.012, 0.005, 0.060), (0.022, 0.010, 0.004, 0.105)], n=3)
        for k in range(4):
            p.box("shadow", m @ at(-a / 2 + 0.10 + k * 0.016, y + h / 2 - 0.034, 0.0185), (0.007, 0.026, 0.001), 0)
    p.box("crew_slate", m @ at(0, b / 2 - 0.040, -0.004), (a - 0.10, 0.040, 0.006), 0.002, "crew_slate")
    mark(p, m @ at(-0.16, b / 2 - 0.040, -0.0008), "hob", 0.026)
    p.pipe("crew_bronze", [m @ Vector(v) for v in ((-a / 2 + 0.07, b * 0.36, 0), (-a / 2 + 0.07, b * 0.36, 0.045), (a / 2 - 0.07, b * 0.36, 0.045), (a / 2 - 0.07, b * 0.36, 0))], 0.0085, 0.02, 10)
    rows = []
    for j in range(13):  # the cloth over it
        t = j / 12
        d, yy = (0.057 if j < 6 else 0.036), b * 0.36 + 0.010 - (abs(j - 6) / 6) * (0.34 if j < 6 else 0.26)
        rows.append([m @ Vector((-0.05 + (u - 0.5) * 0.24 + 0.006 * math.sin(yy * 20 + u * 6), yy, d + 0.005 * math.sin(u * 13 + yy * 9))) for u in [k / 12 for k in range(13)]])
    slot, vs = p._slot("lagging"), [[p.bm.verts.new(q_) for q_ in r] for r in rows]
    for r0, r1 in zip(vs, vs[1:]):
        for k in range(12):
            f = p.bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + m.to_3x3() @ Vector((0, 0.3, 1.0 if r0 in vs[:6] else -1.0))))
    mark(p, w @ at(-0.82, 0.62, 0.0225), "hand1", 0.22)
    mark(p, w @ at(-1.62, 0.22, 0.0225), "kick", 0.17)
    # Behind: steel up the wall as far as the channel, and what spat at it.
    p.box("crew_top", at(0, (top + CHANNEL[0]) / 2 - 0.004, back + 0.004), (wide, CHANNEL[0] - top - 0.010, 0.006), 0.001, "crew_top")
    mark(p, at(1.30, top + 0.095, back + 0.008), "splash", 0.17)
    mark(p, at(-0.20, top, 0.12, 0, -90), "rings2", 0.16)
    # The ends are closed with the lining's own panel.
    for s in (-1, 1):
        e = at(s * (half - 0.001), 0, 0, 90 * s)
        for x, y in ((0.27, 0.80), (-0.42, 0.80), (0.27, 0.18), (-0.42, 0.18)):
            catch(p, e, -s * x if s > 0 else x, y, 0.001)
    return p.done()


def kept():
    """What was left on purpose: a cloth folded in four, and beside it the ring of a wet cup."""
    p, top = Raw("Kept"), 0.9025
    folded(p, at(), 0.02, top, 0.08, 0.80, 0.014, 0.36, "crew_wool", 3, 2)
    p.lathe("ceramic", at(-0.47, top + 0.0004, 0.12), [(0.030, 0.0), (0.0315, 0.0006), (0.0335, 0.0006), (0.035, 0.0)], 26)
    return p.done()


# --- what stands along the wall --------------------------------------------------------------------

def cushion(p, w, a, d, fat, seed, mat="crew_pad", dip=0.35):
    """A seat pad sewn in leather: flat below, full above, piped round, sat down in the middle."""
    push, nu, nv, slot = Vector((seed * 1.9, 0, 0)), 28, 22, p._slot(mat)
    turn = max(0.038, min(0.085, (fat - 0.018) * 0.72))  # over how much of it the edge comes round

    def spot(i, j):
        u, v = (1 - math.cos(math.pi * i / nu)) / 2, (1 - math.cos(math.pi * j / nv)) / 2  # close together where it turns, wide apart over the middle
        x, z = (u - 0.5) * a, (v - 0.5) * d
        near = (min(u, 1 - u) * a, min(v, 1 - v) * d)
        rim = math.prod(math.sqrt(1 - (1 - min(1.0, e / turn)) ** 2) for e in near)
        # Leather that has been sat on goes slack, and is drawn into small folds along the sewing.
        pull = 0.0030 * sum(math.exp(-e / 0.055) * math.sin(o * f + 2.2 * math.sin(o * 11 + seed + f)) for e, o, f in ((near[0], z, 47.0), (near[1], x, 39.0)))
        sat = dip * math.exp(-((x / (a * 0.30)) ** 2 + (z / (d * 0.32)) ** 2))
        c = noise.noise(Vector((x * 9, z * 9, 0)) + push) * 0.0045 + noise.noise(Vector((x * 26, z * 22, 2)) + push) * 0.0018 + pull
        return w @ Vector((x, 0.018 + (fat - 0.018) * rim * (1 - sat) + c * rim, z))
    vs = [[p.bm.verts.new(spot(i, j)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
    loft(p, mat, w @ at(0, 0, 0, 0, -90), [(a - 0.012, d - 0.012, 0.012, 0.0), (a, d, 0.014, 0.006), (a, d, 0.014, 0.016), (a - 0.006, d - 0.006, 0.012, 0.020)], n=3)
    for y in (0.018,):
        ring = [w @ Vector((x, y, z)) for x, z in rounded(a + 0.002, d + 0.002, 0.016, 5)]
        p.pipe("strap", [*ring, ring[0]], 0.0035, 0.004, 5)


def bench(name, bare=False):
    """A plank to sit on: a folded pan on two cast feet, bolted down, three pads strapped to it."""
    p, long = Raw(name), 1.96
    pan = [(-0.255, 0.330), (-0.255, 0.372), (0.255, 0.372), (0.255, 0.330), (0.249, 0.330), (0.249, 0.366), (-0.249, 0.366), (-0.249, 0.330)]
    skin(p, "crew_grey", [[Vector((x, y, z)) for z, y in pan] for x in (-long / 2, long / 2)])
    for s in (-1, 1):
        p.box("crew_grey", at(s * (long / 2 - 0.003), 0.351, 0), (0.006, 0.042, 0.51), 0.001, "crew_grey")
        c = at(s * 0.66, 0, 0)
        loft(p, "crew_slate", c @ up(), [(0.16, 0.44, 0.016, 0.0), (0.16, 0.44, 0.016, 0.012)], n=3)
        loft(p, "crew_slate", c @ up(0, 0.012), [(0.070, 0.36, 0.018, 0.0), (0.050, 0.24, 0.016, 0.05), (0.046, 0.20, 0.016, 0.20), (0.056, 0.40, 0.018, 0.31), (0.090, 0.46, 0.018, 0.354)], n=3)
        for a in (-1, 1):
            for b in (-1, 1):
                nut(p, c @ at(a * 0.055, 0.012, b * 0.195), 0.0085)
    for k in range(3):
        x = (k - 1) * 0.645
        if bare and k == 2:
            for z in (-0.12, 0.12):  # what the pad was strapped by
                p.pipe("strap", [(x - 0.20, 0.374, z), (x - 0.06, 0.376, z + 0.03), (x + 0.05, 0.390, z - 0.01), (x + 0.15, 0.376, z + 0.02)], 0.004, 0.02, 5)
            continue
        cushion(p, at(x, 0.373, 0, 0.6 * (k - 1)), 0.632, 0.500, 0.092, k + (7 if bare else 1), "crew_ochre", (0.42, 0.18, 0.36)[k])
        for z in (-1, 1):
            p.box("strap", at(x + 0.18, 0.375, z * 0.257), (0.030, 0.085, 0.003), 0)
    p.box("alu", at(0, 0.345, 0.2575), (long - 0.10, 0.012, 0.003), 0)
    mark(p, at(-0.62, 0.352, 0.2560), "tag6" if bare else "tag5", 0.020)
    return p.done()


def dry_leaf(p, w, size, q, kind="bean", mat="leaf"):
    """One leaf that dried where it hung: a stalk, a rib it is folded along, a blade that has curled in on itself and down at the tip."""
    slot = p._slot(mat)
    wide = {"bean": (0.0, 0.26, 0.43, 0.50, 0.47, 0.38, 0.26, 0.12, 0.0), "ivy": (0.0, 0.34, 0.47, 0.27, 0.40, 0.24, 0.25, 0.10, 0.0),
            "beech": (0.0, 0.17, 0.29, 0.35, 0.36, 0.31, 0.22, 0.10, 0.0), "blade": (0.02, 0.07, 0.10, 0.12, 0.12, 0.11, 0.09, 0.06, 0.0)}[kind]
    curl, cup, skew = q.uniform(0.2, 1.5), q.uniform(0.2, 1.1), q.uniform(-0.25, 0.25)
    mid, turn, c = [], 0.15, Vector((0, 0, 0))
    for k in range(9):
        mid.append((c.copy(), turn))
        turn -= curl * (0.050 + 0.040 * k)
        c = c + Vector((math.cos(turn), math.sin(turn), skew * 0.125 * k)) * 0.125
    rows = []
    for (c, t), a in zip(mid, wide):
        n = Vector((-math.sin(t), math.cos(t), 0))
        rag = 1 + q.uniform(-0.12, 0.12)
        rows.append([p.bm.verts.new(w @ ((c + Vector((0, 0, s * a * rag * math.cos(cup * abs(s)))) + n * a * math.sin(cup) * 0.8) * size)) if a > 0.03 else None for s in (-1, 1)] + [p.bm.verts.new(w @ (c * size))])
    for a, b in zip(rows, rows[1:]):
        for s in (0, 1):
            ring = [v for v in ((a[2], b[2], b[s], a[s]) if s else (a[2], a[s], b[s], b[2])) if v is not None]
            if len(ring) > 2:
                f = p.bm.faces.new(ring)
                f.material_index, f.smooth = slot, True


def planter(name, seed, lit_bar=True):
    """A trough to grow food in where people sat: folded sheet on a frame, water along its back, a lamp on a bar over it, long dead."""
    p, q, a, d = Raw(name), random.Random(seed), 2.40, 0.62
    for s in (-1, 1):
        for t in (-1, 1):
            c = at(s * (a / 2 - 0.05), 0, t * (d / 2 - 0.05))
            p.lathe("rubber", c, [(0, 0), (0.030, 0), (0.030, 0.010), (0.016, 0.014)], 12)
            p.lathe("steel", c, [(0.009, 0.010), (0.009, 0.075)], 8)
    p.box("shadow", at(0, 0.050, 0), (a - 0.16, 0.05, d - 0.16), 0)
    loft(p, "crew_slate", up(0, 0.070), [(a - 0.012, d - 0.012, 0.012, 0.0), (a - 0.012, d - 0.012, 0.012, 0.46)], n=2)
    for z, yaw in ((d / 2, 0), (-d / 2, 180)):
        w = at(0, 0, z * (1 - 0.012 / d * 2 * 0), yaw)
        cuts = [-a / 2 + 0.012, -0.40, 0.42, a / 2 - 0.012] if yaw == 0 else [-a / 2 + 0.012, 0.0, a / 2 - 0.012]
        for k, (u, v) in enumerate(zip(cuts, cuts[1:])):
            panel(p, w, u, v, 0.082, 0.500, "crew_grey" if (k, yaw) != (1, 0) else "crew_cream", 0.004, 0.008, 0.008, 0.003, seed=seed + k)
    for s in (-1, 1):
        panel(p, at(s * a / 2, 0, 0, 90 * s), -d / 2 + 0.012, d / 2 - 0.012, 0.082, 0.500, "crew_grey", 0.004, 0.008, 0.008, 0.003, seed=seed)
        for t in (-1, 1):
            p.box("alu", at(s * (a / 2 - 0.006), 0.30, t * (d / 2 - 0.006)), (0.022, 0.46, 0.022), 0.003, "alu")
    bezel(p, "alu", up(0, 0.505), (a + 0.024, d + 0.024, 0.016), (a - 0.060, d - 0.060, 0.012), 0.030, 0.005, n=3)
    # Soil, shrunk away from its sides.
    n, m = 44, 12
    vs = [[p.bm.verts.new(Vector(((i / n - 0.5) * (a - 0.07), 0.462 + 0.028 * noise.noise(Vector((i * 0.34, j * 0.42, seed))) + 0.014 * noise.noise(Vector((i * 0.9, j * 1.1, seed + 3))) - 0.03 * (max(abs(i / n - 0.5), abs(j / m - 0.5)) * 2) ** 8, (j / m - 0.5) * (d - 0.07)))) for i in range(n + 1)] for j in range(m + 1)]
    slot = p._slot("soil")
    for j in range(m):
        for i in range(n):
            f = p.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
            f.material_index, f.smooth = slot, True
            p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
    # Water: along the back edge, a drip to each plant.
    z = -d / 2 + 0.060
    p.pipe("crew_grey", [(-a / 2 + 0.06, 0.10, -d / 2 - 0.022), (-a / 2 + 0.06, 0.560, -d / 2 - 0.022), (-a / 2 + 0.06, 0.560, z), (a / 2 - 0.08, 0.556, z)], 0.0085, 0.03, 8)
    for x in (-0.7, 0.1, 0.9):
        p.box("alu", at(x, 0.548, z - 0.018), (0.020, 0.030, 0.046), 0.001, "alu")
    top = 1.42
    if lit_bar:
        for s in (-1, 1):
            p.pipe("alu", [(s * (a / 2 - 0.09), 0.50, -d / 2 + 0.030), (s * (a / 2 - 0.09), top, -d / 2 + 0.030), (s * (a / 2 - 0.09), top, 0.02)], 0.011, 0.08, 9)
        loft(p, "crew_slate", at(-a / 2 + 0.05, top - 0.012, 0.03, 90), [(0.105, 0.030, 0.010, 0.0), (0.105, 0.030, 0.010, a - 0.10)], n=3)
        p.box("strip_dead", at(0, top - 0.029, 0.03), (a - 0.22, 0.006, 0.074), 0.001)
        for x in (-0.6, 0.0, 0.6):  # fins to cool it by
            for k in range(9):
                p.box("alu", at(x + (k - 4) * 0.018, top + 0.012, 0.03), (0.0016, 0.026, 0.080), 0)
    # What it grew. Beans went up strings to the lamp; the rest fell over.
    for k in range(9 if lit_bar else 14):
        x, zz = (k - (4 if lit_bar else 6.5)) * (0.245 if lit_bar else 0.16) + q.uniform(-0.05, 0.05), q.uniform(-0.12, 0.16)
        if lit_bar:
            tip = Vector((x + q.uniform(-0.06, 0.06), top - 0.04, 0.03))
            root = Vector((x, 0.455, zz))
            tip.y = top - 0.0275  # tied: a turn of it about the lamp, and the knot
            p.tube("lagging", root, tip, 0.0024, 5)
            p.pipe("lagging", [(tip.x, top - 0.029, -0.026), (tip.x, top - 0.029, 0.086), (tip.x, top + 0.0055, 0.086), (tip.x, top + 0.0055, -0.026), (tip.x, top - 0.029, -0.026)], 0.0024, 0.004, 5)
            p.lathe("lagging", at(tip.x, top - 0.040, 0.03), [(0, -0.008), (0.006, -0.004), (0.006, 0.004), (0, 0.009)], 7)
            much = 1.0 if k % 4 else q.uniform(0.55, 0.85)  # what lived long enough got to the top
            line = []
            for j in range(int(26 * much)):
                t = j / 25
                c = root.lerp(tip, t)
                line.append(c + Vector((0.013 * math.cos(j * 1.25 + k), 0, 0.013 * math.sin(j * 1.25 + k))))
            p.pipe("bark", line, 0.0032, 0, 5)
            for c in line[3:]:
                if q.random() < 0.62:
                    dry_leaf(p, at(*c, q.uniform(0, 360), q.uniform(-25, 25), q.uniform(-95, -20)), q.uniform(0.055, 0.105), q)
            for _ in range(q.randint(0, 3)):
                c = q.choice(line)
                p.pipe("straw", [c, c + Vector((0.01, -0.05, 0.015)), c + Vector((0.014, -0.12, 0.010))], 0.0042, 0.02, 5)
        else:
            root, h = Vector((x, 0.452, zz)), q.uniform(0.22, 0.52)
            lean = Vector((q.uniform(-0.22, 0.22), 0, q.uniform(-0.10, 0.24)))
            line = curve([root, root + Vector((0, h * 0.55, 0)) + lean * 0.2, root + Vector((0, h, 0)) + lean, root + Vector((0, h * 0.72, 0)) + lean * 1.8], 0.05)
            p.pipe("bark", line, q.uniform(0.003, 0.006), 0, 5)
            for c in line[2:]:
                for _ in range(q.randint(0, 2)):
                    dry_leaf(p, at(*c, q.uniform(0, 360), q.uniform(-20, 20), q.uniform(-100, -30)), q.uniform(0.08, 0.17), q)
    for _ in range(46):  # and what came down
        x, zz = q.uniform(-1.1, 1.1), q.uniform(-0.24, 0.24)
        dry_leaf(p, at(x, 0.480, zz, q.uniform(0, 360), q.uniform(-14, 14), q.uniform(-10, 14)), q.uniform(0.05, 0.10), q)
    mark(p, at(-0.86, 0.43, d / 2 + 0.004), "s_beans" if lit_bar else "s_greens", 0.040, 2)
    mark(p, at(0.80, 0.24, d / 2 + 0.004), "scale2", 0.30)
    return p.done()


def trails():
    """What came over the gallery's edge from the boxes up there, and dried as it hung."""
    q = random.Random(23)
    for n in range(2):
        p = Raw(f"Trail{n}")
        for _ in range(22):
            z, d = q.choice((-1.6, -0.3, 1.1, 1.9)) + q.gauss(0, 0.34), abs(q.gauss(0, 0.95)) + 0.25
            z = max(-2.45, min(2.45, z))
            line = [Vector((2.6, 0.05, z + q.uniform(-0.3, 0.3))), Vector((3.02, 0.10, z)), Vector((3.36, 0.36, z)), Vector((3.545, 0.30, z)), Vector((3.55, -0.10, z))]
            sway = 0.0
            while line[-1].y > -d:
                sway = sway * 0.7 + q.uniform(-0.03, 0.03)
                line.append(line[-1] + Vector((q.uniform(-0.012, 0.016), -0.16, sway)))
            p.pipe("bark", curve(line, 0.08), q.uniform(0.0022, 0.0048), 0, 4)
            for k, c in enumerate(line[2:]):
                for _ in range(q.randint(1, 4) if k > 1 else 1):
                    dry_leaf(p, at(c.x + q.uniform(0, 0.03), c.y + q.uniform(-0.08, 0.08), c.z + q.uniform(-0.02, 0.02), q.uniform(0, 360), q.uniform(-30, 30), q.uniform(-100, -35)), q.uniform(0.045, 0.105), q, "ivy")
        p.done()


# --- the gallery ---------------------------------------------------------------------------------------

def balcony(name, vent=False, opened=False):
    """Five metres of the gallery, its nought at the wall and its floor's top, x out into the room. Under it the ceiling panels run from the lamp
    at its lip back to the wall, and there stop short, so that whoever walks below can see and reach what runs along her."""
    p, L = Raw(name), BAY
    # Floor: rubber in sheets, over a plate.
    p.box("crew_slate", at(1.42, -0.030, 0), (3.74, 0.036, L), 0)
    for a, b in ((-0.40, 1.42), (1.42, 3.24)):
        p.box("crew_floor", at((a + b) / 2, 0.002, 0), (b - a - 0.006, 0.028, L - 0.008), 0.002, "crew_floor")
    # The edge: a deep folded channel, a rubbing strip along it, and the glass let into its top.
    edge = [(3.290, -0.400), (3.505, -0.400), (3.520, -0.385), (3.520, 0.300), (3.508, 0.312), (3.310, 0.312), (3.300, 0.302), (3.300, 0.020), (3.290, 0.010)]
    skin(p, "crew_cream", [[Vector((x, y, z)) for x, y in edge] for z in (-L / 2 + 0.003, L / 2 - 0.003)])
    p.box("crew_slate", at(3.40, -0.04, L / 2 - 0.001), (0.21, 0.68, 0.0035), 0)
    line = [(3.520, -0.215), (3.532, -0.212), (3.536, -0.200), (3.536, -0.170), (3.532, -0.158), (3.520, -0.155)]
    skin(p, "rubber", [[Vector((x, y, z)) for x, y in line] for z in (-L / 2 + 0.01, L / 2 - 0.01)])
    for k in range(8):
        z = (k - 3.5) * L / 8
        for y in (-0.330, 0.262):
            p.lathe("steel", at(3.520, y, z, 90, FACE), [(0.0105, 0), (0.0095, 0.0025), (0, 0.0018)], 8)
    for z in (-1.25, 1.25):
        shell(p, "crew_glass", at(3.405, 0.700, z, 90), (L / 2 - 0.09, 0.700, 0.016), 0.012, 0)
        for u in (-0.75, 0.75):
            loft(p, "alu", at(3.405, 0.312, z + u) @ up(), [(0.050, 0.110, 0.008, 0.0), (0.050, 0.110, 0.008, 0.075), (0.044, 0.104, 0.007, 0.080)], n=2)
    for z in (-2.5 + 0.02, 0.0):
        pierced(p, "crew_slate", at(3.405, 0.312, z), [(-0.070, 0.0), (0.070, 0.0), (0.026, 0.42), (0.022, 0.790), (-0.022, 0.790), (-0.026, 0.42)], [], 0.012, 0.002, "crew_slate")
    rail_ = [(x + 3.405, y + 1.115) for x, y in rounded(0.062, 0.036, 0.015, 3)]
    skin(p, "crew_bronze", [[Vector((x, y, z)) for x, y in rail_] for z in (-L / 2, L / 2)])
    # Cantilevers: tapered webs with holes, one to each frame's side and two between.
    for z in (-2.06, -0.83, 0.83, 2.06):
        foot = lambda x: -0.46 - 0.62 * (max(0.0, 3.28 - x) / 3.6) ** 1.5  # noqa: E731
        xs = [-0.42 + 3.70 * k / 9 for k in range(10)]
        holes = [[(x + r * math.cos(j * math.tau / 14), y + r * math.sin(j * math.tau / 14)) for j in range(14)] for x, y, r in ((0.52, -0.46, 0.10), (0.88, -0.42, 0.08))]
        pierced(p, "crew_grey", at(0, 0, z), [(xs[0], -0.050), *((x, foot(x)) for x in xs), (xs[-1], -0.050)], holes, 0.010, 0.002, "crew_grey")
        skin(p, "crew_grey", [[Vector((x, foot(x) - v, z + s)) for s, v in ((-0.045, 0), (0.045, 0), (0.045, 0.010), (-0.045, 0.010))] for x in xs[:4]])
    # The ceiling, hung under them.
    slope = lambda x: -0.470 - 0.105 * (max(0.0, 3.28 - x) / 2.3) ** 1.3  # noqa: E731
    cuts = [-2.5, -1.25, 0.0, 1.25, 2.5]
    for x0, x1 in ((1.02, 2.52), (2.94, 3.29)):
        flat = math.degrees(math.atan2(slope(x1) - slope(x0), x1 - x0))
        wide = math.hypot(x1 - x0, slope(x1) - slope(x0))
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            w = at((x0 + x1) / 2, (slope(x0) + slope(x1)) / 2, (a + b) / 2) @ at(0, 0, 0, 0, 0, flat) @ at(0, 0, 0, 0, 90)
            if opened and k == 1 and x1 < 2.6:  # let down on its last two catches
                w = at(x0, slope(x0), (a + b) / 2) @ at(0, 0, 0, 0, 0, flat - 34) @ at(wide / 2, 0, 0, 0, 90)
            panel(p, w, -wide / 2, wide / 2, -(b - a) / 2, (b - a) / 2, "crew_cream", 0.0, 0.008, 0.012, 0.0035, seed=k)
            if vent and k == 2 and x1 < 2.6:
                louvre(p, w, 0.10, 0.0, 0.62, 0.50, 13)
    if not opened:
        p.box("shadow", at(2.10, -0.430, 0), (2.36, 0.004, L), 0)
    else:  # over the one that is down one sees up between the cantilevers: the plate the floor lies on, its stiffeners, and wadding still in one bay
        for x0, x1, z0, z1 in ((0.92, 3.28, -2.5, -1.27), (0.92, 3.28, 0.02, 2.5), (2.54, 3.28, -1.27, 0.02)):
            p.box("shadow", at((x0 + x1) / 2, -0.430, (z0 + z1) / 2), (x1 - x0, 0.004, z1 - z0), 0)
        p.box("crew_cream", at(1.90, -0.054, -0.625), (2.00, 0.008, 1.40), 0, "crew_cream")
        for x in (1.30, 1.72, 2.14, 2.56):
            p.box("primer", at(x, -0.082, -0.625), (0.006, 0.050, 1.40), 0.001, "primer")
            p.box("primer", at(x + 0.018, -0.105, -0.625), (0.040, 0.005, 1.40), 0.001, "primer")
        for z in (-1.30, 0.05):
            p.box("crew_grey", at(1.90, -0.245, z), (2.00, 0.375, 0.006), 0, "crew_grey")
        p.box("crew_grey", at(2.60, -0.245, -0.625), (0.006, 0.375, 1.40), 0, "crew_grey")
        p.pipe("crew_grey", [(1.02, -0.150, -0.36), (2.58, -0.150, -0.36)], 0.016, 0, 10)
        for x in (1.30, 1.72, 2.14):
            p.lathe("alu", at(x + 0.02, -0.150, -0.36, 0, 0, 90), [(0.016, -0.010), (0.021, -0.010), (0.021, 0.010), (0.016, 0.010)], 12)
        for k_, x in enumerate((1.51, 1.93)):
            p.box("crew_felt", at(x, -0.100, -1.06, 0, 0, 2 - 3 * k_), (0.37, 0.060, 0.42), 0.016, "crew_felt")
            p.box("strap", at(x, -0.133, -1.06), (0.37, 0.003, 0.026), 0.001, "strap")
    p.box("crew_grey", at(1.012, -0.500, 0), (0.010, 0.170, L), 0)
    # The lamp: a deep reflector in a drawn body, its glass sunk.
    y = slope(2.73) - 0.010
    body = [(2.545, y + 0.055), (2.545, y - 0.012), (2.553, y - 0.020), (2.600, y - 0.020), (2.640, y + 0.024), (2.820, y + 0.024), (2.860, y - 0.020), (2.907, y - 0.020), (2.915, y - 0.012), (2.915, y + 0.055)]
    skin(p, "alu", [[Vector((x, v, z)) for x, v in body] for z in (-L / 2 + 0.004, L / 2 - 0.004)])
    p.box("strip", at(2.73, y + 0.018, 0), (0.150, 0.008, L - 0.40), 0.001)
    for z in (-L / 2 + 0.11, L / 2 - 0.11):
        p.box("crew_slate", at(2.73, y + 0.006, z), (0.200, 0.030, 0.150), 0.003, "crew_slate")
    # What runs along her: a duct with joints, a cable tray, and three pipes under them, all on the cantilevers.
    for a, b in ((-2.5, -0.30), (-0.30, 2.5)):
        loft(p, "crew_grey", at(0.20, -0.235, a), [(0.36, 0.215, 0.02, 0.004), (0.36, 0.215, 0.02, b - a - 0.004)], n=3)
    for z in (-2.44, -0.30, 1.45):
        loft(p, "alu", at(0.20, -0.235, z - 0.018), [(0.40, 0.255, 0.022, 0.0), (0.40, 0.255, 0.022, 0.036)], n=3)
    for x, y, r, m in ((0.02, -0.735, 0.042, "lagging"), (0.150, -0.755, 0.024, "crew_grey"), (0.235, -0.765, 0.016, "copper"), (0.290, -0.765, 0.016, "copper")):
        y += 0.0
        p.tube(m, (x, y, -2.5), (x, y, 2.5), r, 14)
        for z in (-2.06, -0.83, 0.83, 2.06):
            p.lathe("rubber", at(x, y, z, 0, 90), [(r, -0.030), (r + 0.006, -0.028), (r + 0.006, 0.028), (r, 0.030)], 14)  # where it goes through the web
        if m == "lagging":
            for z in (-1.7, -0.4, 0.4, 1.4, 2.3):
                p.lathe("strap", at(x, y, z, 0, 90), [(r, -0.018), (r + 0.002, -0.017), (r + 0.002, 0.017), (r, 0.018)], 14)
    for z in (-2.06, -0.83, 0.83, 2.06):  # a plate bolted on either side of the web packs them all where they go through it
        rings_ = [[(x + (r + 0.0062) * math.cos(j * math.tau / 14), y + (r + 0.0062) * math.sin(j * math.tau / 14)) for j in range(14)] for x, y, r in ((0.02, -0.735, 0.042), (0.150, -0.755, 0.024), (0.235, -0.765, 0.016), (0.290, -0.765, 0.016))]
        for s in (-1, 1):
            pierced(p, "alu", at(0, 0, z + s * 0.0085), moved(rounded(0.440, 0.150, 0.020, 4), 0.148, -0.742), rings_, 0.007, 0.0012, "alu")
            for x, y in ((-0.052, -0.688), (0.092, -0.690), (0.200, -0.690), (0.345, -0.690), (-0.052, -0.796), (0.092, -0.796), (0.200, -0.796), (0.345, -0.796)):
                nut(p, at(x, y, z + s * 0.012) @ at(0, 0, 0, 0, FACE * s), 0.0075)
    fit.tray(p, (0.62, -0.62, -2.5), (0.62, -0.62, 2.5), 0.26, len(name), 9, [0.44, 1.67, 3.33, 4.56], (1, 0, 0), "alu")
    for s in (-1, 1):  # where two lengths of it meet, the cables go through a packed block, and come out in another order
        loft(p, "crew_slate", at(0.62, -0.600, s * 2.5 - (0.10 if s > 0 else 0)), [(0.285, 0.115, 0.010, 0.0), (0.300, 0.130, 0.012, 0.008), (0.300, 0.130, 0.012, 0.099)] if s > 0 else [(0.300, 0.130, 0.012, 0.001), (0.300, 0.130, 0.012, 0.092), (0.285, 0.115, 0.010, 0.10)], n=2)
    if opened:  # and what came down with the panel: a lead that somebody was tracing
        pts = curve([(1.30, -0.44, -0.9), (1.42, -0.80, -0.7), (1.50, -1.02, -0.45), (1.44, -0.86, -0.2), (1.30, -0.46, -0.05)], 0.06)
        p.pipe("cable", pts, 0.009, 0, 7)
        p.pipe("cable_pale", [v + Vector((0.03, 0.10 * math.sin(k * 0.4), 0.02)) for k, v in enumerate(pts)], 0.006, 0, 6)
    mark(p, at(0.150, -0.752, 1.2) @ at(0.0245, 0, 0, 90), "p_grey", 0.030)
    mark(p, at(0.02, -0.735, -1.2) @ at(0.0425, 0, 0, 90), "p_warm", 0.044)
    return p.done()


# --- the ribs -------------------------------------------------------------------------------------------

def rib():
    """A frame of the pressure hull, boxed in where people live: a broad flat foot that the lining closes on, a deep web with holes in it, a flange
    along its inner edge, and a lamp down each side."""
    p, o = Raw("Rib"), on(1.0, 0.0, 0.0)
    hand = 1 if (on(1.1, 0.0, 0.0) - o).cross(on(1.0, 0.1, 0.0) - o).dot(on(1.0, 0.0, 0.1) - o) > 0 else -1  # the flank that comes out as it was drawn; the other is its mirror image

    n = 12
    joints, every = [LONG * k / n for k in range(n + 1)], LONG / n / round(LONG / n / 0.30)

    def sweep(mat, line, a, b):
        """All of it is broken at the same places along the rib, or what lies on a plate would dip under it where the line curves."""
        ss = [a] + [every * k for k in range(math.ceil(a / every), math.floor(b / every) + 1) if a + 0.02 < every * k < b - 0.02] + [b]
        skin(p, mat, [[on(s, d, z) for z, d in line] for s in ss])

    for a, b in zip(joints, joints[1:]):
        a, b = a + 0.004, b - 0.004
        for s in (-1, 1):
            sweep("crew_cream", [(s * z, d) for z, d in ((0.120, -0.08), (0.385, -0.08), (0.385, 0.158), (0.378, 0.165), (0.120, 0.165))], a, b)
        sweep("crew_cream", [(-0.170, 0.868), (0.170, 0.868), (0.170, 0.926), (0.162, 0.934), (-0.162, 0.934), (-0.170, 0.926)], a, b)
        sweep("rubber", [(-0.011, 0.934), (0.011, 0.934), (0.009, 0.9375), (-0.009, 0.9375)], a, b)
        # Its flanks. Within reach they are closed with covers; above that they are holed.
        long = b - a
        low = a < 2.5 or b > LONG - 2.5
        holes = [] if low else [moved(rounded(0.62, 0.34, 0.165, 5), (k + 0.5) * long / 3, 0.52) for k in range(3)]
        for s in (-1, 1):
            bend(p, lambda: pierced(p, "crew_grey", at(), [(0, 0.160), (long, 0.160), (long, 0.872), (0, 0.872)], holes, 0.010, 0.003, "crew_grey"), lambda q, s=s, a=a: on(a + q.x, q.y, s * (0.135 + q.z)), 0.30, s != hand)
    sweep("sun_stop", [(-0.46, -0.125), (0.46, -0.125), (0.46, -0.120), (-0.46, -0.120)], 0.0, LONG)  # nobody sees it, but the sun would get in past the web
    sweep("crew_slate", [(-0.085, 0.10), (0.085, 0.10), (0.085, 0.872), (-0.085, 0.872)], 0.0, LONG)
    for s in (-1, 1):
        sweep("alu", [(s * 0.165, 0.150), (s * 0.260, 0.150), (s * 0.260, 0.180), (s * 0.252, 0.180), (s * 0.252, 0.172), (s * 0.173, 0.172), (s * 0.173, 0.180), (s * 0.165, 0.180)], 5.60, LONG - 0.40)  # under the gallery there are lamps enough
        tubes, dead = 18, {-1: (3, 4, 13), 1: (7, 15)}[s]  # the lamps are as long as a man can hand up, and some have gone
        for k in range(tubes):
            a, b = (5.75 + (LONG - 6.30) * (k + e) / tubes for e in (0, 1))
            sweep("strip_dead" if k in dead else "strip", [(s * 0.180, 0.1715), (s * 0.245, 0.1715), (s * 0.245, 0.1755), (s * 0.180, 0.1755)], a + 0.045, b - 0.045)
    # Where it comes down: covers held by catches, a rubber boot, and the shoe that takes the load, bolted through the floor.
    for side in (0, 1):
        def put(s, d, z, side=side):
            return on(s if side == 0 else LONG - s, d, z)
        for s in (-1, 1):
            for a, b in ((0.16, 1.18), (1.20, 2.24)):
                bend(p, lambda: pierced(p, "crew_cream", at(), moved(rounded(b - a, 0.632, 0.03, 4), (a + b) / 2, 0.516), [], 0.006, 0.002, "crew_cream"), lambda q, s=s: put(q.x, q.y, s * (0.143 + q.z)), 0.5, s != (hand if side == 0 else -hand))
                for u in (a + 0.05, b - 0.05):
                    for d in (0.245, 0.516, 0.787):
                        c, out = put(u, d, s * 0.146), Vector((0, 0, s))
                        p.lathe("steel", aim(c, c + out * 0.01) @ at(0, -0.005, 0), [(0.0145, 0), (0.0145, 0.0014), (0.0105, 0.0026), (0, 0.0022)], 9)
        x = on(0.0).x if side == 0 else on(LONG).x
        inn = -1 if side == 0 else 1
        c = at(x + inn * 0.455, 0.0, 0)
        loft(p, "rubber", c @ up(0, 0.0), [(1.020, 0.360, 0.030, 0.0), (1.020, 0.360, 0.030, 0.110), (1.004, 0.344, 0.026, 0.118)], n=3)
        p.box("crew_slate", c @ at(0.0, 0.007, 0), (1.10, 0.014, 0.60), 0.003, "crew_slate")
        for u in (-0.32, 0.0, 0.32, 0.50):
            for v in (-0.245, 0.245):
                nut(p, c @ at(inn * u, 0.014, v), 0.012)
    return p.done()


# --- what of the old room is still in the way ---------------------------------------------------------

def room():
    """The rest of the room, as plainly as can be: only there to stand in the way and to shade. What is called a Copy is not written out."""
    p = Raw("RoomCopy")
    bend(p, lambda: p.box("shadow", at(0, 10 * BAY / 2, -0.22), (LONG - 5.3, 10 * BAY, 0.10), 0), lambda v: on((LONG + 5.3) / 2 + v.x, v.z, v.y), 0.5)
    p.box("shadow", at(0, -0.0515, 10 * BAY / 2), (28, 0.1, 10 * BAY), 0)
    ob = p.done()
    ob.modifiers.clear()


# --- the two ends of the room ------------------------------------------------------------------------------

DEEP_X = (2.10, 6.38, 10.66)  # where the deep frames of an end stand, either side of its door
TOP = 3.76  # over the lining the bulkhead is bare


def arch(w, h, r, n=9):
    """From the floor on the right, up, over and down to the floor on the left."""
    pts = [(w, 0.0)] + [(w - r + r * math.cos(q), h - r + r * math.sin(q)) for q in [math.pi / 2 * k / n for k in range(n + 1)]]
    return pts + [(-x, y) for x, y in reversed(pts)]


def crown(x):
    """How high the vault is over x, less what the last rib hides of it."""
    return min((abs(q.x - abs(x)), q.y) for q in LINE[:3001])[1] - 0.50


def bulkhead(p, seed, bare=()):
    """The flat end of the pressure hull: plate, a deep frame every four metres, flats between them, one girder across. Wadding is hung between the
    flats as high as a voice carries. `bare`: which lengths of wadding have been taken down, and not put back."""
    n = 44
    edge = [(x, crown(x)) for x in [12.86 - 25.72 * k / n for k in range(n + 1)]]
    p.slab("crew_grey", at(0, 0, -0.170), [(-12.86, TOP - 0.10), (12.86, TOP - 0.10)] + edge, 0.012, 0, edge="crew_grey")
    for y in (5.55, 9.60):  # where one plate is welded to the next
        p.box("crew_grey", at(0, y, -0.163), (24.6 if y < 8 else 20.0, 0.016, 0.004), 0.0015, "crew_grey")
    frames = [s * x for x in DEEP_X for s in (-1, 1)]
    for x in frames:
        top = crown(x)
        holes = [moved(rounded(0.105, 0.30, 0.052, 5), 0.028, TOP + 0.62 + 0.70 * k) for k in range(int((top - TOP - 0.9) / 0.70)) if abs(TOP + 0.62 + 0.70 * k - 7.45) > 0.32]
        pierced(p, "crew_slate", at(x, 0, 0, 90), [(-0.110, TOP - 0.08), (0.164, TOP - 0.08), (0.164, top), (-0.110, top)], holes, 0.012, 0.002, "crew_slate")
        p.box("crew_slate", at(x, (TOP + top) / 2 - 0.04, 0.112), (0.150, top - TOP + 0.08, 0.014), 0.003, "crew_slate")
        for s in (-1, 1):  # the knee it stands on
            pierced(p, "crew_slate", at(x, 0, -0.030), [(0.006 * s, TOP - 0.06), (0.30 * s, TOP - 0.06), (0.30 * s, TOP - 0.01), (0.006 * s, TOP + 0.34)], [], 0.010, 0.002, "crew_slate")
    flats = []
    for a, b in zip(sorted(frames), sorted(frames)[1:]):
        m = max(1, round((b - a) / 0.86))
        flats += [a + (b - a) * k / m for k in range(1, m)]
    flats += [s * 11.75 for s in (-1, 1)]
    for x in flats:
        lo = TOP - 0.08
        p.box("crew_grey", at(x, (lo + crown(x)) / 2, -0.114), (0.010, crown(x) - lo, 0.104), 0.0015, "crew_grey")
    # The girder: a web on its back with a face to it, over every flat and through the frames.
    p.box("crew_slate", at(0, 7.45, -0.040), (25.0, 0.012, 0.240), 0.002, "crew_slate")
    p.box("crew_slate", at(0, 7.45, 0.083), (25.0, 0.120, 0.012), 0.003, "crew_slate")
    # Wadding, on two battens.
    lots = sorted(set(frames + flats))
    k = 0
    for a, b in zip(lots, lots[1:]):
        if b - a < 0.4:
            continue
        k += 1
        if k in bare:
            continue
        for y0, y1 in ((TOP + 0.10, 5.52), (5.58, 7.34)):
            if crown(max(abs(a), abs(b))) < y1 + 0.4:
                continue
            padded(p, at(0, 0, -0.030), a + 0.050, b - 0.050, y0, y1, ("crew_felt", "crew_felt", "crew_wool")[(k * 5 + int(y0)) % 3], seed + k, 3, 0.034, near=False)
            for y in (y0 + 0.030, y1 - 0.030):
                p.box("alu", at((a + b) / 2, y, 0.004), (b - a - 0.09, 0.026, 0.004), 0.001, "alu")
                for u in (a + 0.10, b - 0.10):
                    p.lathe("steel", at(u, y, 0.006, 0, FACE), [(0.0075, 0.0), (0.0060, 0.0024), (0, 0.0016)], 8)


def batten(p, x, y0, y1, lit=True):
    """A lamp on a deep frame: a drawn body on two feet, its glass sunk between the lips."""
    for y in (y0 + 0.25, y1 - 0.25):
        p.box("alu", at(x, y, 0.132), (0.070, 0.090, 0.028), 0.004, "alu")
    body = [(-0.062, 0.146), (0.062, 0.146), (0.062, 0.205), (0.054, 0.213), (0.044, 0.213), (0.040, 0.200), (-0.040, 0.200), (-0.044, 0.213), (-0.054, 0.213), (-0.062, 0.205)]
    skin(p, "alu", [[Vector((x + u, y, v)) for u, v in body] for y in (y0, y1)])
    p.box("strip" if lit else "strip_dead", at(x, (y0 + y1) / 2, 0.2035), (0.072, y1 - y0 - 0.10, 0.005), 0)
    for y in (y0 + 0.025, y1 - 0.025):
        p.box("crew_slate", at(x, y, 0.182), (0.128, 0.056, 0.070), 0.004, "crew_slate")
    p.pipe("cable", [(x + 0.03, y0 + 0.03, 0.17), (x + 0.03, y0 - 0.12, 0.17), (x + 0.03, y0 - 0.22, 0.125), (x + 0.03, y0 - 0.38, 0.125), (x + 0.03, y0 - 0.38, 0.09)], 0.007, 0.04, 7)


def side(p, w, seed, cuts, mats, short=()):
    """One length of the lining, as along the sides of the room."""
    lined(p, w, seed, -2.09, 2.09, MID, short=short)
    low_panels(p, w, cuts, seed)
    upper_pads(p, w, [-2.06, -1.03, 0.0, 1.03, 2.06], seed, mats)


def narrow(p, s, seed):
    """What is left of the width, out where the vault comes down."""
    w = at(s * 11.72, 0, 0)
    lined(p, w, seed, -0.99, 0.99, MID)
    for y0, y1 in (LOW, MID):
        panel(p, w, -0.96, 0.96, y0, y1, "crew_cream", seed=seed)
    upper_pads(p, w, [-0.96, 0.0, 0.96], seed)


def tallies(p, w):
    """A tag for each of forty-one, as at a pit head: you turn yours to its blank side as you go in. Forty are blank."""
    p.box("crew_slate", w @ at(0, 0, 0.008), (1.02, 0.56, 0.016), 0.003, "crew_slate")
    bezel(p, "alu", w, (1.05, 0.59, 0.012), (1.00, 0.54, 0.006), 0.024, 0.003, n=2)
    mark(p, w @ at(0, 0.205, 0.016), "tags", 0.070)
    q, n = random.Random(17), 0
    for row, many in enumerate((14, 14, 13)):
        for k in range(many):
            n += 1
            x, y = (k - 6.5) * 0.068, 0.120 - row * 0.122
            p.lathe("steel", w @ at(x, y, 0.016, 0, FACE), [(0.0022, 0), (0.0022, 0.013), (0.0042, 0.014), (0, 0.017)], 7)
            c = w @ at(x, y, 0.0245, q.uniform(-5, 5), q.uniform(-4, 1), q.gauss(0, 5)) @ at(0, -0.0195, 0)
            p.lathe("crew_bronze", c @ at(pitch=FACE), [(0, -0.001), (0.0235, -0.001), (0.0245, 0.0), (0.0235, 0.001), (0, 0.001)], 18)
            if n == 17:
                mark(p, c @ at(0, -0.004, 0.0012), "n17", 0.022, 0, 0.0006)


def cold_lines(p, w, x, y, two=0.24):
    """What kept them cold: a line in and a line back, thick with lagging, down the wall and through the bulkhead, a cock on each at the height of a hand."""
    up = crown((w @ Vector((x, 0, 0))).x) - 0.1
    for k, (dx, name) in enumerate(((0.0, "cold_in"), (two, "cold_out"))):
        c = x + dx
        p.pipe("lagging", [w @ Vector(v) for v in ((c, up, 0.19), (c, 2.02, 0.19))], 0.066, 0, 16)
        for j in range(int((up - 2.3) / 0.62)):
            yy = up - 0.2 - j * 0.62
            p.lathe("strap", w @ at(c, yy, 0.19, 0, 0, 0), [(0.066, -0.013), (0.0685, -0.012), (0.0685, 0.012), (0.066, 0.013)], 16)
        for yy in (12.4, 10.6, 8.6, 6.6, 5.0, 3.72, 2.60):  # held off the frame by a clamp on a foot
            p.lathe("steel", w @ at(c, yy, 0.19), [(0.067, -0.020), (0.074, -0.020), (0.074, 0.020), (0.067, 0.020)], 18)
        p.lathe("steel", w @ at(c, 2.02, 0.19), [(0.030, -0.03), (0.060, -0.022), (0.068, -0.010), (0.068, 0.004), (0.030, 0.006)], 18)
        p.pipe("steel", [w @ Vector(v) for v in ((c, 2.03, 0.19), (c, 1.12, 0.19), (c, 1.12, -0.10))], 0.027, 0.09, 14)
        for yy in (1.80, 1.36):
            p.lathe("steel", w @ at(c, yy, 0.19), [(0.028, -0.016), (0.052, -0.016), (0.052, 0.016), (0.028, 0.016)], 16)
            for a in range(4):
                p.lathe("steel", w @ at(c + 0.041 * math.cos(a * math.pi / 2 + 0.785), yy - 0.026, 0.19 + 0.041 * math.sin(a * math.pi / 2 + 0.785)), [(0, 0), (0.0062, 0), (0.0062, 0.052), (0, 0.052)], 6)
        loft(p, "steel", w @ at(c, 1.58, 0.19) @ at(0, 0, -0.045), [(0.070, 0.100, 0.020, 0.0), (0.092, 0.120, 0.026, 0.014), (0.092, 0.120, 0.026, 0.076), (0.070, 0.100, 0.020, 0.090)], n=4)
        v = w @ at(c, 1.58, 0.235)
        p.lathe("steel", v @ at(pitch=FACE), [(0.020, 0), (0.020, 0.030), (0.013, 0.034), (0.013, 0.052), (0, 0.052)], 14)
        loft(p, "tag_red", v @ at(0, 0.020, 0.044) @ at(0, 0, 0, 0, 90), [(0.024, 0.010, 0.004, -0.040), (0.030, 0.012, 0.005, 0.030), (0.026, 0.012, 0.005, 0.190), (0.018, 0.010, 0.004, 0.196)], n=3)  # open, both
        mark(p, w @ at(c, 2.30, 0.256), name, 0.040)
        # The plate it goes through, and frost that went for good when the room warmed: all it left is the line of it.
        p.lathe("crew_slate", w @ at(c, 1.12, -0.012, 0, FACE), [(0.030, 0.0), (0.092, 0.0), (0.092, 0.014), (0.086, 0.018), (0.030, 0.018)], 20)
        for a in range(6):
            nut(p, w @ at(c + 0.074 * math.cos(a * 1.0472), 1.12 + 0.074 * math.sin(a * 1.0472), 0.004, 0, FACE), 0.0052)
    for yy in (12.4, 10.6, 8.6, 6.6, 5.0, 3.72, 2.60):
        p.box("alu", w @ at(x + two / 2, yy, 0.108), (two + 0.18, 0.042, 0.020), 0.003, "alu")
        for u in (-0.09, two / 2, two + 0.09):
            p.box("alu", w @ at(x + u * 0.98, yy, 0.048), (0.030, 0.034, 0.110), 0.002, "alu")


def end_wall(name, way_in):
    """An end of the room: the bulkhead, and as a piece of its own the lower part, lined like the sides."""
    p, s0 = Raw(name), 71 if way_in else 83
    bulkhead(p, s0, (4, 13) if way_in else (3, 4, 12))
    for s in (-1, 1):  # the lamps on the frames; one of them has gone
        batten(p, s * DEEP_X[1], 4.15, 7.00, not (way_in and s > 0))
    p.done()
    p = Raw(name + "Low")
    for s in (-1, 1):
        p.box("crew_slate", at(s * DEEP_X[0], TOP / 2, -0.17), (0.110, TOP, 0.330), 0.003, "crew_slate")  # what the frame of the door closes on
        for x, wide in zip(DEEP_X[1:], (0.096, 0.114)):  # and between one length of the lining and the next the foot of a frame, or one sees through to nothing
            p.box("crew_slate", at(s * x, TOP / 2, -0.17), (wide, TOP, 0.324), 0.003, "crew_slate")
        # Out in the corner the lining stops short of the last rib. What closes that is a plain cover, scribed to the wall, on a row of screws.
        p.box("crew_slate", at(s * 12.94, 1.94, -0.075), (0.50, 3.88, 0.012), 0.002, "crew_slate")
        for k in range(8):
            nut(p, at(s * 12.80, 0.30 + k * 0.48, -0.069, 0, FACE), 0.009)
        narrow(p, s, s0 + s)
        for j, x in enumerate(DEEP_X[:2]):
            w, seed = at(s * (x + 2.14), 0, 0), s0 + 7 * j + 3 * s
            if way_in or j:
                side(p, w, seed, [(-2.06, -0.70, 0.70, 2.06), (-2.06, -1.03, 1.03, 2.06), (-2.06, 0.0, 2.06)][seed % 3], (("crew_felt", "crew_wool"), ("crew_felt",), ("crew_wool", "crew_felt", "crew_felt"))[seed % 3])
                for a, b in (((-2.06, -0.40), (-0.40, 2.06)) if (seed // 2) % 2 else ((-2.06, 0.0), (0.0, 1.10), (1.10, 2.06))):
                    panel(p, w, a, b, *MID, "crew_cream" if (seed + round(a * 10)) % 5 else "crew_grey", seed=seed + round(b * 9))
            if (s, j) in (((1, 1), (-1, 0)) if way_in else ((-1, 1),)):
                louvre(p, w, 1.0, 0.52, 0.66, 0.36)
    if way_in:
        w = at(-(DEEP_X[0] + 2.14), 0, 0)
        mark(p, w @ at(1.30, 1.90, 0), "to_mill", 0.24)
        rail(p, w, 0.20, 1.90, 0.985)
        w = at(DEEP_X[0] + 2.14, 0, 0)
        mark(p, w @ at(-1.55, 2.22, 0), "c0", 0.10)
        rail(p, w, -1.90, -0.40, 0.985)
        return p.done()
    # Right of the door: the tags, and what to know before you go in.
    w = at(DEEP_X[0] + 2.14, 0, 0)
    lined(p, w, 91, -2.09, 2.09, MID)
    low_panels(p, w, [-2.06, -0.68, 0.68, 2.06], 92)
    panel(p, w, -2.06, -0.68, *MID, "crew_grey", seed=4)
    panel(p, w, -0.68, 0.68, *MID, "crew_cream", seed=5)
    panel(p, w, 0.68, 2.06, *MID, "crew_cream", seed=6)
    upper_pads(p, w, [-2.06, -1.03, 0.0, 1.03, 2.06], 93, ("crew_felt",), (2,))
    behind(p, w, 0.02, 1.01, *HIGH, 6)
    tallies(p, w @ at(-1.37, 1.80, 0))
    mark(p, w @ at(0.0, 1.98, 0), "hold", 0.30)
    mark(p, w @ at(-0.02, 1.56, 0), "hand1", 0.24)
    rail(p, w, -1.90, -0.80, 0.985)
    louvre(p, w, 1.37, 0.60, 0.80, 0.42)
    mark(p, w @ at(1.88, 2.24, 0), "c11", 0.090)
    # On the next length, by itself: who lies in which bed, the same list as hangs by the blankets, for whoever stood here to count them in.
    b = at(DEEP_X[1] + 2.14 - 0.42, 1.81, 0)
    p.box("crew_slate", b @ at(0, 0, 0.008), (0.52, 0.74, 0.016), 0.003, "crew_slate")
    bezel(p, "alu", b, (0.55, 0.77, 0.012), (0.50, 0.72, 0.006), 0.024, 0.003, n=2)
    pinned(p, b @ at(0, 0, 0.013), 0.012, -0.012, "beds", 0.60, 1.4)
    # Left of it: the cold. She had the panels off here more than on.
    w = at(-(DEEP_X[0] + 2.14), 0, 0)
    lined(p, w, 95, -2.09, 2.09, MID, short=(0.9,))
    panel(p, w, -2.06, -0.60, *LOW, "crew_cream", seed=7)
    panel(p, w, -2.06, -0.60, *MID, "crew_cream", seed=8)
    behind(p, w, -0.58, 0.60, *MID, 9)
    behind(p, w, -0.58, 0.60, *LOW, 11)
    panel(p, w, 0.62, 2.06, *LOW, "crew_grey", seed=9)
    panel(p, w, 0.62, 2.06, *MID, "crew_grey", seed=10)
    upper_pads(p, w, [-2.06, -0.60, 0.62, 2.06], 96, ("crew_felt", "crew_wool"), (1,))
    behind(p, w, -0.58, 0.60, *HIGH, 12)
    cold_lines(p, w, 1.26, 0.0)
    mark(p, w @ at(1.40, 0.62, 0), "scale2", 0.42)
    # The panel that belongs there, stood against the wall beside its hole, its catches in a tin.
    lean = at(-(DEEP_X[0] + 2.14) - 1.36, 0.004, 0.265, 0, -13)
    pierced(p, "crew_cream", lean @ at(0, 0.53, 0), rounded(1.17, 1.05, 0.016, 3), [], 0.010, 0.002, "crew_cream")
    for u in (-0.55, 0.0, 0.55):
        for v in (0.04, 1.02):
            catch(p, lean, u, v, 0.005)
    mark(p, lean @ at(-0.06, 0.82, 0.005), "h_open", 0.072, -2)
    p.lathe("copper", at(-(DEEP_X[0] + 2.14) - 0.42, 0, 0.21), [(0, 0.002), (0.045, 0.002), (0.045, 0.050), (0.042, 0.050), (0.042, 0.006), (0, 0.006)], 20)
    for a in range(7):
        p.lathe("steel", at(-(DEEP_X[0] + 2.14) - 0.42 + 0.024 * math.cos(a * 2.4), 0.010 + 0.004 * (a % 3), 0.21 + 0.022 * math.sin(a * 2.4), a * 50, 30 * (a % 3)), [(0, 0), (0.013, 0), (0.013, 0.004), (0, 0.005)], 9)
    return p.done()


def portal(name, leaves=True):
    """The frame of a door in a bulkhead: a deep box, a flange bolted to it all round, a gasket, and over it the case its gear is in. And the last
    door's two leaves, which nobody has slid apart for sixty years."""
    p = Raw(name)
    u = lambda a, b: a + b[::-1]  # noqa: E731
    pierced(p, "crew_slate", at(0, 0, -0.010), u(arch(2.10, 3.70, 0.10, 4), arch(1.360, 3.060, 0.700)), [], 0.380, 0.006, "crew_slate")
    pierced(p, "crew_grey", at(0, 0, 0.189), u(arch(2.045, 3.645, 0.085, 4), arch(1.500, 3.200, 0.800)), [], 0.018, 0.003, "crew_grey")
    pierced(p, "steel", at(0, 0, 0.186), u(arch(1.462, 3.162, 0.775), arch(1.352, 3.052, 0.695)), [], 0.012, 0.003, "steel")
    line = [Vector((*v, 0)) for v in arch(1.772, 3.422, 0.440)]
    run, way = [], 0.0
    for a, b in zip(line, line[1:]):
        long = (b - a).length
        while way < long:
            run.append(a.lerp(b, way / long))
            way += 0.285
        way -= long
    for c in run:
        if c.y > 0.10:
            nut(p, at(c.x, c.y, 0.198, 0, FACE), 0.0125)
    for s in (-1, 1):  # where it stands on the deck
        p.box("crew_slate", at(s * 1.735, 0.008, 0.070), (0.62, 0.016, 0.62), 0.003, "crew_slate")
        for x, z in ((-0.24, 0.30), (0.0, 0.30), (0.24, 0.30)):
            nut(p, at(s * 1.735 + x, 0.016, z + 0.02), 0.012)
    for s in (-1, 1):  # something to take hold of, either side
        q = at(s * 1.90, 0, 0.198)
        p.pipe("crew_bronze", [q @ Vector(v) for v in ((0, 0.86, 0), (0, 0.86, 0.066), (0, 1.52, 0.066), (0, 1.52, 0))], 0.0125, 0.030, 10)
        for y in (0.86, 1.52):
            p.lathe("steel", q @ at(0, y, 0, 0, FACE), [(0.026, 0), (0.026, 0.004), (0.0125, 0.007)], 14)
    # The tread: steel, dished.
    p.box("steel", at(0, 0.006, 0.0), (2.70, 0.012, 0.36), 0.002, "steel")
    # The box that opened it, dead.
    c = at(1.690, 1.25, 0.198)
    loft(p, "crew_slate", c, [(0.150, 0.270, 0.012, 0.0), (0.150, 0.270, 0.012, 0.050), (0.136, 0.256, 0.010, 0.058)], n=3)
    for y, m in ((0.055, "crew_grey"), (-0.045, "crew_grey")):
        loft(p, "rubber", c @ at(0, y, 0.056), [(0.088, 0.078, 0.012, 0.0), (0.088, 0.078, 0.012, 0.005)], n=3)
        loft(p, m, c @ at(0, y, 0.056), [(0.068, 0.058, 0.010, 0.0), (0.066, 0.056, 0.010, 0.012), (0.056, 0.046, 0.008, 0.015)], n=3)
    p.pipe("cable", [c @ Vector(v) for v in ((0, 0.13, 0.025), (0, 0.30, 0.025), (0.09, 0.42, 0.020), (0.215, 0.60, 0.014), (0.215, 1.9, 0.014), (0.215, 2.33, 0.014))], 0.008, 0.06, 8)
    for y in (0.72, 1.20, 1.70, 2.15):
        p.box("alu", c @ at(0.215, y, 0.012), (0.044, 0.014, 0.022), 0.001, "alu")
    if not leaves:
        return p.done()
    p.box("shadow", at(0, 1.55, -0.120), (2.80, 3.10, 0.006), 0)
    for s in (-1, 1):
        half = [(0.010, 0.014), (1.345, 0.014), (1.345, 2.350), *[(0.655 + 0.690 * math.cos(q), 2.355 + 0.690 * math.sin(q)) for q in [math.pi / 2 * k / 8 for k in range(1, 9)]], (0.010, 3.045)]
        half = [(s * x, y) for x, y in half]
        half = half if s > 0 else half[::-1]
        x = s * 0.690
        holes = [moved(rounded(0.880, 1.00, 0.070, 5), x, 1.90)]
        pierced(p, "crew_grey", at(0, 0, 0.018), half, holes, 0.024, 0.004, "crew_grey")
        p.box("crew_grey", at(x, 1.90, -0.020), (0.92, 1.04, 0.040), 0.002, "crew_grey")
        p.box("shadow", at(x, 1.55, -0.044), (1.28, 2.95, 0.004), 0)
        for k in range(4):  # swages pressed into the thinner sheet, to keep it flat
            loft(p, "crew_grey", at(x, 1.555 + k * 0.23, -0.002), [(0.740, 0.090, 0.040, 0.0), (0.700, 0.050, 0.024, 0.014)], n=4)
        p.box("crew_top", at(x, 0.175, 0.0315), (1.24, 0.270, 0.004), 0.001, "crew_top")
        for a in range(5):
            for y in (0.060, 0.290):
                p.lathe("steel", at(x - 0.56 + a * 0.28, y, 0.0335, 0, FACE), [(0.0085, 0.0), (0.0065, 0.0026), (0, 0.0016)], 8)
        # The bar a hand pulls on.
        q = at(s * 0.170, 0, 0.030)
        for y in (0.92, 1.46):
            loft(p, "steel", q @ at(0, y, 0), [(0.052, 0.080, 0.012, 0.0), (0.052, 0.080, 0.012, 0.008), (0.030, 0.036, 0.010, 0.016), (0.026, 0.032, 0.010, 0.060)], n=3)
        loft(p, "tag_red", q @ at(0, 0.86, 0.066) @ up(), [(0.026, 0.020, 0.006, 0.0), (0.034, 0.026, 0.010, 0.012), (0.034, 0.026, 0.010, 0.648), (0.026, 0.020, 0.006, 0.660)], n=3)
    mark(p, at(0.690, 2.10, 0.012), "cold", 0.150)
    mark(p, at(0.690, 0.86, 0.030), "h_knock", 0.120, 2)
    mark(p, at(-0.860, 0.180, 0.0335), "kick", 0.160)
    return p.done()


def weld():
    """The last door, seen from the side it was not welded on: paint burnt off along every joint, the bead come through in lumps, what ran down and froze.
    Low on one leaf a patch no bigger than a hand is worn to bright metal. Laid over a Portal, in its space."""
    p, q = Raw("Weld"), random.Random(19)
    edge = arch(1.330, 3.030, 0.680, 12)

    def fine(line, step):
        out = []
        for a, b in zip(line, line[1:]):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            n = max(1, round((b - a).length / step))
            out += [a.lerp(b, k / n) for k in range(n)]
        return out + [Vector((*line[-1], 0))]

    def burnt(line):
        """The paint either side of it: gone, then blistered, then brown. Laid in lengths, each as long as the line is straight."""
        c, k = fine(line, 0.34), 0
        for a, b in zip(c, c[1:]):
            k += 1
            turn = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
            m = (a + b) / 2
            mark(p, at(m.x, m.y, 0.030), f"burn{1 + k % 3}", 0.180, turn + (180 if k % 2 else 0), 0.0012 + 0.0006 * (k % 3))

    def bead(line, z, r):
        """Metal that came through hot: ripple on ripple, thick and thin, missed here and there."""
        c, k = fine(line, 0.009), 0
        while k < len(c) - 8:
            n = q.randint(30, 150)
            part, rows = c[k:k + n], []
            for j, v in enumerate(part):
                b = (part[min(j + 1, len(part) - 1)] - part[max(j - 1, 0)]).normalized()
                out, fat = Vector((-b.y, b.x, 0)), r * (0.80 + 0.45 * noise.noise(v * 9)) * (1 + (0.16 if j % 2 else -0.10)) * min(1.0, 0.35 + min(j, len(part) - 1 - j) / 5)
                rows.append([v + out * math.cos(t) * fat * 1.25 + Vector((0, 0, z + math.sin(t) * fat * 0.62)) for t in [math.tau * i / 7 for i in range(7)]])
            skin(p, "weld", rows)
            for v in part[::5]:
                if q.random() < 0.10:
                    long, t = q.uniform(0.02, 0.10), r * q.uniform(0.32, 0.5)
                    p.pipe("weld", [v + Vector((0, 0, z)), v + Vector((0, -long * 0.6, z + 0.001)), v + Vector((q.uniform(-0.004, 0.004), -long, z))], t, 0.02, 7)
                    p.lathe("weld", at(v.x, v.y - long, z), [(0, -t * 1.7), (t * 1.4, -t * 0.7), (t * 1.4, t * 0.4), (0, t * 1.6)], 9)
            k += n + q.choice((0, 0, 2, 9))
    seam = [(0.0, 0.03), (0.0, 3.03)]
    burnt([(0.022, 0.03), (0.022, 3.0)]), burnt(arch(1.295, 2.995, 0.660, 12))  # just inside the joints, to lie on metal and not over a gap
    bead(seam, 0.033, 0.0105), bead(edge, 0.033, 0.0105)
    for _ in range(40):  # beads of it on the tread
        r = q.uniform(0.002, 0.007)
        p.lathe("weld", at(q.gauss(0, 0.45), 0.012, 0.05 + abs(q.gauss(0, 0.06))), [(0, 0), (r, r * 0.3), (r * 0.8, r * 1.2), (0, r * 1.5)], 8)
    # Where somebody knocked, three times, every day for as long as there was anybody to teach it.
    for r, z, mat, seed in ((0.116, 0.0303, "crew_slate", 3), (0.092, 0.0309, "crew_frame", 5), (0.070, 0.0315, "edge", 7)):
        e = random.Random(seed)
        ring = [(r * (1 + 0.13 * math.sin(k * 0.9 + seed) + e.uniform(-0.04, 0.04)) * math.cos(math.tau * k / 30), r * 0.82 * (1 + e.uniform(-0.04, 0.04)) * math.sin(math.tau * k / 30)) for k in range(30)]
        p.slab(mat, at(-0.62, 0.72, z), ring, 0.0008, 0, edge=mat)
    # Over the frame, the one lamp in here that never went out: its lead comes through the bulkhead, for it is fed from the far side.
    h = at(0, 3.420, 0.198)
    loft(p, "crew_bronze", h, [(0.620, 0.190, 0.022, 0.0), (0.620, 0.190, 0.022, 0.012), (0.540, 0.130, 0.020, 0.016)], n=4)
    hood = [(0.066, 0.010), (0.066, 0.110), (0.052, 0.136), (0.010, 0.150), (0.010, 0.140), (0.046, 0.126), (0.056, 0.106), (0.056, 0.010)]
    skin(p, "crew_bronze", [[h @ Vector((x, y, z)) for y, z in hood] for x in (-0.275, 0.275)])
    for s in (-1, 1):
        p.slab("crew_bronze", h @ at(s * 0.277, 0, 0, 90), [(-0.010, 0.066), (-0.110, 0.066), (-0.136, 0.052), (-0.150, 0.010), (-0.120, -0.040), (-0.010, -0.052)], 0.005, 0.001, edge="crew_bronze")
    shell(p, "lamp", h @ at(0, 0.004, 0.046), (0.500, 0.062, 0.050), 0.020, 0.012)
    for x in (-0.22, -0.11, 0.0, 0.11, 0.22):
        p.pipe("steel", [h @ Vector(v) for v in ((x, 0.050, 0.016), (x, 0.044, 0.088), (x, -0.036, 0.088), (x, -0.046, 0.016))], 0.0030, 0.02, 6)
    p.pipe("cable", [h @ Vector(v) for v in ((0.30, 0.0, 0.020), (0.42, 0.0, 0.020), (0.52, 0.05, 0.020), (0.52, 0.170, 0.020), (0.52, 0.215, -0.02))], 0.0085, 0.05, 8)
    p.lathe("crew_bronze", h @ at(0.52, 0.215, 0.0, 0, FACE), [(0.009, 0.0), (0.030, 0.0), (0.030, 0.008), (0.018, 0.018), (0.009, 0.018)], 14)
    return p.done()


def ends():
    end_wall("End", False), end_wall("EndOpen", True), portal("Portal"), portal("PortalFrame", False), weld()


# --- the whole of it, as it is baked ---------------------------------------------------------------------

def bay(k):
    return (k + 0.5) * BAY


STANDS = {
    **{f"Wall{k}": [(0, 0, bay(k), 0)] for k in range(10)},
    "Counter": [(12.98, 0, bay(4), -90)], "Kept": [(12.98, 0, bay(4), -90)], "Cups": [(0, 0, bay(4), 0)],
    "Bench": [(12.3, 0, bay(3), -90), (-12.3, 0, bay(8), 90)], "BenchBare": [(12.3, 0, bay(6), -90)],
    "Planter": [(12.5, 0, bay(2), -90), (-12.5, 0, bay(9), 90)], "PlanterLow": [(12.5, 0, bay(7), -90), (-12.5, 0, bay(1), 90)],
    "Balcony": [(13.4, 5.2, bay(k), 180) for k in (0, 2, 3, 6, 8)], "BalconyVent": [(13.4, 5.2, bay(k), 180) for k in (1, 4, 7)], "BalconyOpen": [(13.4, 5.2, bay(k), 180) for k in (5, 9)],
    "Trail0": [(13.4, 5.2, bay(4), 180)], "Trail1": [(13.4, 5.2, bay(5), 180)],
    "Rib": [(0, 0, k * BAY, 0) for k in range(11)], "End": [(0, 0, 49.9, 180)], "EndOpen": [(0, 0, 0.1, 0)], "EndLow": [(0, 0, 49.9, 180)], "EndOpenLow": [(0, 0, 0.1, 0)],
    "Portal": [(0, 0, 49.75, 180)], "PortalFrame": [(0, 0, 0.25, 0)], "Weld": [(0, 0, 49.75, 180)],
}
STANDS = {name: [at(*w) for w in places] for name, places in STANDS.items()}
LOOSE = ("Trail0", "Trail1", "Planter", "PlanterLow", "Bench", "BenchBare", "Kept")  # small, or leaves: only what is truly inside them goes


def eyes():
    """Where a head can be: over the floor, along the wall, on a climber's feet higher up, and on the gallery."""
    out = [(x, y, z) for x in (-10, -4, 2, 7) for y in (0.5, 1.7) for z in range(2, 50, 6)]
    out += [(x, y, z) for x in (9.2, 11.4) for y in (0.4, 1.6, 3.2) for z in [1.5 + k * 1.8 for k in range(27)]]
    out += [(x, y, z) for x in (12.7,) for y in (0.9, 1.7, 2.6) for z in [1.0 + k * 1.25 for k in range(39)]]
    out += [(x, y, z) for x, y in ((-9, 9), (0, 12), (8, 9), (11, 7), (12.2, 6.4), (8.6, 5.3)) for z in range(2, 50, 4)]
    return [(x, -z, y) for x, y, z in out]


def round_about(ob):
    low, high = (Vector(f(v.co[k] for v in ob.data.vertices) for k in range(3)) for f in (min, max))
    mid, far, out = (low + high) / 2, max(high - low), []
    for k in range(64):
        a, z = k * 2.399963, 1 - (k + 0.5) / 32
        flat = math.sqrt(1 - z * z)
        out.append(mid + Vector((math.cos(a) * flat, math.sin(a) * flat, z)) * (far * 0.6 + 1.0))
    return [ob.matrix_world @ v for v in out]


def anodised():
    """What is drawn section in a workshop is the same section here, but it was finished to be lived beside."""
    bpy.data.materials["alu"].name = "crew_alu"


def known(obs):
    """What has no skin comes out in the game in a bare colour of Blender's own. The paints not called crew_ are the hall's, which knows them."""
    told = json.loads((Path(__file__).resolve().parents[2] / "halls/skins.json").read_text(encoding="utf8"))
    strange = {m.name for ob in obs for m in ob.data.materials if m.name.startswith("crew_")} - set(told)
    assert not strange, f"not in skins.json: {sorted(strange)}"


def draw():
    """Every piece, and each of them set down wherever it stands."""
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/quarters.json").read_text()).items()})
    for k in range(10):
        p = Raw(f"Wall{k}")
        globals()[f"wall{k}"](p, WALL)
        p.done()
    for make in (cups, counter, kept, trails, rib, room, ends):
        make()
    bench("Bench"), bench("BenchBare", True), planter("Planter", 3), planter("PlanterLow", 8, False)
    balcony("Balcony"), balcony("BalconyVent", True), balcony("BalconyOpen", False, True)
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
    for name, ob in obs.items():
        if name != "Weld":  # what is burnt there lies on the Portal, and was laid on it to the millimetre
            fit.settle_marks([ob])
    keep = ("strip", "mark", "leaf", "bark", "straw", "crew_glass", "sun_stop")
    for name in LOOSE:
        only_seen([obs[name]], round_about(obs[name]), keep=keep, backs=False)
    fixed = [n for n in obs if n not in LOOSE]
    only_seen([obs[n] for n in fixed], eyes(), keep=keep, also=[o for o in bpy.data.objects if o.type == "MESH" and "Copy" in o.name and o.name.split("Copy")[0] not in LOOSE], backs=False)
    for name, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size, cell=(lambda c: math.floor(math.atan2(c.z, c.x) / math.radians(9))) if name == "ribs" else 0.0)  # an arch lies badly on a page
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = name, size, wide
    for n, ob in obs.items():
        print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    bpy.context.scene["lane"], bpy.context.scene["lit"] = [0.0, 100.0], "[]"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
