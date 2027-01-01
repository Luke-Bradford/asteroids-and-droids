"""The Pour as a place where metal is cast: its walls and what is hung on them, its floor, the walk along one side and the flue of slips over the pot.
The machines that stand in it are tools/blender/melt.py's, and what is felt of it is tools/blender/pour.py's; these lie over that and beside those.

blender --background --factory-startup --python tools/blender/casting.py -- <work.blend>
Its floor is at 0, y up. docs/superpowers/specs/2026-12-31-the-hall-again.md, job I, says why everything here is there. Up to 35 kg of iron boiled off
every heat and went in straight lines until something was in its way: tools/blender/bloom.py works out where it lies, kit/skin_cast.gdshader draws it.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import fit  # noqa: E402
import melt  # noqa: E402
from fit import Raw, mark  # noqa: E402
from landing import finish, marks_of  # noqa: E402
from melt import BAY, HALF, HEARTH, IN, KERB, OUT, RIBS, X0, X1, lump, side_of  # noqa: E402
from parts import FACE, pierced, skin, up  # noqa: E402
from shaft import DEEP, nut  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "port": (4096, ["CastPort0", "CastPort1", "CastPort2", "CastPort3", "CastPort4", "CastPort5", "CastBack", "CastAhead", "CastHood"]),
    "star": (4096, ["CastStar0", "CastStar1", "CastStar2", "CastStar3", "CastStar4", "CastStar5"]),
    "ground": (4096, ["CastDeck", "CastTray"]),
    "aloft": (2048, ["CastFlue", "CastWalk", "CastRank", "CastSpare", "CastFlood"]),
}
AIR = ""  # its light is worked out with the rest of the Pour: tools/build_dressed.sh melt light
BLOOM = True  # tools/blender/bloom.py, a page of it for each
SLIP, LATE, NEW, LOWER, UPPER, FRAME, POST = "cs_slip", "cs_slip_late", "cs_slip_new", "cs_lower", "cs_upper", "cs_frame", "cs_post"
BLACK, DECK, FRESH, GRIT, BLOCK, SPILL, CAST = "cs_black", "cs_deck", "cs_deck_new", "cs_grit", "cs_block", "cs_spill", "cs_trough"
WALK = 5.0  # how high the walk is
WIDE = 1.20  # and how far it stands out from the frames
SPAN = BAY - 0.80  # between two ribs
MELT = Vector((OUT, 0.82, 0.0))  # the middle of what was open
TIERS = {"top": (10.86, 2.75), "mid": (8.22, 2.75), "low": (5.58, 2.40)}
KIND = {"new": NEW, "late": LATE, "old": SLIP}


def stud(p, w, r=0.012):
    """A bolt's round head, standing along y, made of as little as can be: there are thousands of them."""
    p.lathe("steel", w, [(r, 0.0), (r * 0.80, r * 0.55), (0, r * 0.66)], 7)


# --- sheets ----------------------------------------------------------------------------------------------------------------

def sheet_of(p, mat, w, us, vs, spot, thick=0.004, back=True):
    """A thin sheet through spot(i, j) for every column i and row j, its two faces `thick` apart and a rim between them. y runs down it."""
    nu, nv, slot = len(us), len(vs), p._slot(mat)
    grid = [[Vector(spot(u, v)) for u in us] for v in vs]
    normal = [[(grid[min(j + 1, nv - 1)][i] - grid[max(j - 1, 0)][i]).cross(grid[j][min(i + 1, nu - 1)] - grid[j][max(i - 1, 0)]).normalized() for i in range(nu)] for j in range(nv)]
    far = [[0.0] * nu for _ in vs]
    for j in range(nv):
        for i in range(1, nu):
            far[j][i] = far[j][i - 1] + (grid[j][i] - grid[j][i - 1]).length
    down = [0.0]
    for j in range(1, nv):
        down.append(down[-1] + (grid[j][nu // 2] - grid[j - 1][nu // 2]).length)
    for side in (1, -1) if back else (1,):
        g = [[p.bm.verts.new(w @ (grid[j][i] - normal[j][i] * (0 if side > 0 else thick))) for i in range(nu)] for j in range(nv)]
        for j in range(nv - 1):
            for i in range(nu - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)][::side]
                f = p.bm.faces.new([g[b][a] for a, b in q])
                f.material_index, f.smooth = slot, True
                p.lay(f, [(side * far[b][a], -down[b]) for a, b in q])
                p.inward.append((f, f.calc_center_median() + (w.to_3x3() @ normal[j][i]) * side))


def slip(p, w, seed, mat=SLIP, wide=1.0, tall=2.75, curl=0.0, corner=0, round_=0.0, hooks=(1, 1), number=None, hang=0.10, fine=1.0):
    """One slip, hung by its top edge at `w`: pressed steel, its long edges folded back, two swages across it so that it keeps flat, and flat it has
    not kept. `curl`: how far its foot has come out, `corner`: which side of it the more. `round_`: rolled to that radius."""
    r = random.Random(seed)
    sag, cup, dent = r.uniform(0.006, 0.026), r.uniform(-0.014, 0.022), [(r.uniform(-0.35, 0.35) * wide, r.uniform(0.35, 0.92), r.uniform(0.08, 0.2), r.uniform(-0.02, 0.012)) for _ in range(r.choice((0, 1, 1, 2)))]
    swages = (0.13, 0.80) if seed % 3 else (0.13, 0.47, 0.80)
    vs = sorted({0.0, 0.02, 0.30, 0.38, 0.56, 0.64, 0.72, 0.88, 0.94, 1.0, *(round(c + e, 4) for c in swages for e in (-0.012, -0.004, 0.004, 0.012))}) if fine >= 1 else [0.0, 0.13, 0.4, 0.62, 0.8, 0.9, 1.0]
    us = [(-0.5, -0.020), (-0.5, 0.0), (-0.36, 0.0), (-0.18, 0.0), (0.0, 0.0), (0.18, 0.0), (0.36, 0.0), (0.5, 0.0), (0.5, -0.020)]

    def spot(u, t):
        x, y = u[0] * wide, -t * tall
        z = u[1] + sag * lump((x, y, 0), 0.8, seed) * min(1, t * 6) + cup * (1 - (2 * x / wide) ** 2) * math.sin(math.pi * min(1, t * 1.1))
        for c in swages:
            z += 0.014 * max(0.0, 1 - max(0.0, abs(t - c) - 0.004) / 0.008) * (1 if abs(x) < wide * 0.45 else 0)
        for dx, dt, big, deep in dent:
            z += deep * math.exp(-((x - dx) ** 2 + ((t - dt) * tall) ** 2) / big ** 2)
        far = max(0.0, t - 0.58) / 0.42
        z += curl * far ** 2.1 * (1.0 + 0.9 * corner * x / wide)
        y += abs(curl) * 0.35 * far ** 3
        if round_:
            a = x / round_
            return ((round_ + z) * math.sin(a), y, (round_ + z) * math.cos(a) - round_)
        return (x, y, z)
    sheet_of(p, mat, w, us, vs, spot)
    for s, there in zip((-1, 1), hooks):
        if not there:
            continue
        x = s * 0.30 * wide
        c = w @ at(x, 0, 0) if not round_ else w @ at(round_ * math.sin(x / round_), 0, round_ * math.cos(x / round_) - round_, math.degrees(x / round_))
        line = [(-0.15, 0.010), (-0.02, 0.012), (0.030, 0.0), (0.042, -hang * 0.5), (0.030, -hang), (-0.05, -hang - 0.004)]
        skin(p, "steel", [[c @ Vector((a * 0.022, y, z + b * 0.003)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z in line])
        stud(p, c @ at(0, -0.11, 0.012, 0, FACE), 0.013)
    if number:
        for k, name in enumerate(number):
            mark(p, w @ at(0.02 - k * 0.10, -tall * 0.62 - k * 0.24, 0.03), name, 0.15 if name.startswith("n") else 0.20, turn=r.uniform(-1.5, 1.5))


def lining(p, w, x0, x1, y0, y1, mat, seed, z=0.013, bow=0.006, bolts=True, dents=(), frames=None):
    """A plate as big as two could lift, bolted flat on the frames: it has been pulled in at every bolt and stands a little proud between."""
    n, m = max(2, round((x1 - x0) / 0.42)), max(2, round((y1 - y0) / 0.42))
    us, vs = [x0 + (x1 - x0) * k / n for k in range(n + 1)], [y1 - (y1 - y0) * k / m for k in range(m + 1)]

    def spot(x, y):
        a = math.sin(math.pi * (x - x0) / (x1 - x0)) * math.sin(math.pi * (y - y0) / (y1 - y0))
        d = sum(-deep * math.exp(-((x - dx) ** 2 + (y - dy) ** 2) / big ** 2) for dx, dy, big, deep in dents)
        return (x, y, z + (bow * lump((x, y, 0), 0.7, seed) + bow * 0.7) * min(1.0, a * 3) + d)
    sheet_of(p, mat, w, us, vs, spot, 0.008, False)
    for (ax, ay), (bx, by) in (((x0, y0), (x0, y1)), ((x1, y1), (x1, y0)), ((x0, y1), (x1, y1)), ((x1, y0), (x0, y0))):  # its edges
        f = p.bm.faces.new([p.bm.verts.new(w @ Vector(q)) for q in ((ax, ay, z), (bx, by, z), (bx, by, z - 0.010), (ax, ay, z - 0.010))])
        f.material_index, f.smooth = p._slot(mat), False
        out = Vector(((ax + bx) / 2 - (x0 + x1) / 2, (ay + by) / 2 - (y0 + y1) / 2, 0))
        p.inward.append((f, w @ (Vector(((ax + bx) / 2, (ay + by) / 2, z)) + out)))
    if bolts:
        for x in frames or FRAMES:
            if x0 + 0.03 < x < x1 - 0.03:
                for k in range(m + 1):
                    y = y0 + 0.07 + (y1 - y0 - 0.14) * k / m
                    stud(p, w @ at(x, y, spot(x, y)[2], 0, FACE), 0.013)


FRAMES = (-1.875, -1.125, -0.375, 0.375, 1.125, 1.875)


def strip(p, w, x, y0, y1, mat=FRAME, z=0.013, wide=0.085):
    """What covers the joint of two plates: a flat bar, bolted through both."""
    p.box(mat, w @ at(x, (y0 + y1) / 2, z + 0.008), (wide, y1 - y0, 0.012), 0.002)
    n = max(2, round((y1 - y0) / 0.38))
    for k in range(n):
        stud(p, w @ at(x, y0 + 0.08 + (y1 - y0 - 0.16) * k / (n - 1), z + 0.014, 0, FACE), 0.013)


def rough(p, w, seed, mat, wide, high, z, n=11, lean=0.0):
    """Metal that splashed and set where it struck: a flat lump, thick at its lip, thin where it came from."""
    r = random.Random(seed)
    outer, inner = [], []
    for k in range(n):
        a = k * math.tau / n
        f = r.uniform(0.62, 1.0) * (1.25 if r.random() < 0.18 else 1.0)
        outer.append((math.cos(a) * wide * f + lean * math.sin(a) * high, math.sin(a) * high * f))
        inner.append((outer[-1][0] * 0.70, outer[-1][1] * 0.70))
    c = p.bm.verts.new(w @ Vector((0, 0, z * 0.62)))
    a, b = [p.bm.verts.new(w @ Vector((*q, -0.004))) for q in outer], [p.bm.verts.new(w @ Vector((*q, z * r.uniform(0.7, 1.15)))) for q in inner]
    slot, top = p._slot(mat), w @ Vector((0, 0, 1))
    for k in range(n):
        j = (k + 1) % n
        for q in ([a[k], a[j], b[j], b[k]], [b[k], b[j], c]):
            f = p.bm.faces.new(q)
            f.material_index, f.smooth = slot, True
            p.inward.append((f, top))


# --- the walls -----------------------------------------------------------------------------------------------------------------

LOWS = 2.42  # up to here the lower lining goes
BAND = (2.50, 3.12)  # and here the lines run that go the length of the hall

# Each side of the hall, bay by bay from the banks to the window. low: where the joints of its lower plates are. slips: tier by tier what hangs in it from the
# left, None where one is gone: (its kind, how far its foot has curled, which corner the more).
O, L, N = ("old", 0.0, 0), ("late", 0.0, 0), ("new", 0.0, 0)
WALLS = {
    (-1, 0): {"low": (-0.62, 1.05), "open": 3, "slips": {"top": [O, O, ("old", 0.10, 1), O, O], "mid": [O, O, L, O, ("old", 0.07, -1)]}},
    (-1, 1): {"low": (-0.75, 0.52), "slips": {"top": [O, O, ("old", 0.13, -1), None, None], "mid": [("old", 0.05, 1), O, L, None, None]}},
    (-1, 2): {"low": (0.40,), "slips": {"top": [O, ("old", 0.06, 1), O, O, L], "mid": [O, ("old", 0.22, 1), O, None, O], "low": [O, O, L, O, O]}},
    (-1, 3): {"low": (-0.30, 1.42), "slips": {"top": [O, O, O, ("old", 0.09, -1), O], "mid": [L, O, ("fallen", 0, 0), O, ("old", 0.12, 1)], "low": [O, N, O, ("old", 0.16, -1), O]}},
    (-1, 4): {"low": (-1.30, 0.75), "slips": {"top": [N, O, O, O, ("old", 0.08, 1)], "mid": [N, N, O, O, O]}},
    (-1, 5): {"low": (0.10,), "slips": {"top": [O, O, L, O, O], "mid": [O, O, O, L, O]}},
    (1, 0): {"low": (0.62,), "slips": {"top": [O, O, O, L, O], "mid": [O, O, ("old", 0.06, 1), O, O]}},
    (1, 1): {"low": (-1.02, 0.95), "slips": {"top": [O, ("old", 0.10, -1), O, O, O], "mid": [O, L, O, None, O]}},
    (1, 2): {"low": (-0.40, 1.30), "slips": {"top": [O, O, ("old", 0.17, 1), O, O], "mid": [O, O, O, ("old", 0.09, -1), L]}},
    (1, 3): {"low": (0.95,), "slips": {"top": [O, L, O, O, ("old", 0.12, 1)], "mid": [O, None, O, O, ("old", 0.05, 1)]}},
    (1, 4): {"low": (-0.85, 0.60), "slips": {"top": [O, O, None, O, O], "mid": [O, O, N, ("old", 0.10, 1), O]}},
    (1, 5): {"low": (-0.20, 1.55), "slips": {"top": [L, O, O, O, O], "mid": [O, O, O, O, L]}},
}


def bay(s, k):
    """One bay, from rib to rib. Its frames first, then what has been bolted over them, then what has been hung over that."""
    p, w, r = Raw(f"Cast{'Port' if s < 0 else 'Star'}{k}"), melt.HERE, random.Random(700 + k * 7 + (s > 0) * 100)
    told = WALLS[s, k]
    x0, x1 = -SPAN / 2 - 0.02, SPAN / 2 + 0.02
    behind(p, w, told, x0, x1)
    p.box(FRAME, w @ at(0, 5.24, -0.012), (BAY - 0.8, 0.16, 0.020), 0.003)
    # The beam under the eaves.
    for y in (11.02, 11.92):
        p.box(POST, w @ at(0, y, 0.05), (BAY, 0.03, 0.50), 0.004)
    p.box(POST, w @ at(0, 11.47, 0.05), (BAY, 0.90, 0.020), 0.003)
    for x in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        p.box(POST, w @ at(x, 11.47, 0.17), (0.014, 0.87, 0.23), 0.002)
    lower(p, w, s, k, told, x0, x1, r)
    lines(p, w, s, k)
    # Over the lines plain plate, two to a bay, as far as a ladder goes; and over that the slips.
    low = "low" in told["slips"]
    if not low:
        cut = (-0.35, 0.55, 0.2, -0.6, 0.35, -0.15)[(k + (s > 0) * 2) % 6]
        cut = min(FRAMES, key=lambda f: abs(f - cut))
        lining(p, w, x0, cut - 0.004, BAND[1] + 0.05, 5.50, UPPER, 40 + k), lining(p, w, cut + 0.004, x1, BAND[1] + 0.05, 5.50, UPPER, 50 + k)
        strip(p, w, cut, BAND[1] + 0.05, 5.50)
    for tier, all_ in told["slips"].items():
        top, tall = TIERS[tier]
        depth = {"top": 0.20, "mid": 0.13, "low": 0.075}[tier]
        p.box("steel", w @ at(0, top + 0.035, depth - 0.055), (SPAN - 0.04, 0.060, 0.010), 0.002)  # the bar they hang from, on its brackets
        for x in FRAMES[::2] if k % 2 else FRAMES[1::2]:
            p.box(FRAME, w @ at(x, top + 0.035, (depth - 0.06) / 2 - 0.005), (0.05, 0.09, depth - 0.05), 0.003)
        for i, one in enumerate(all_):
            if one is None:
                continue
            kind, curl, corner = one
            seed = (s > 0) * 400 + k * 60 + i * 3 + len(tier) * 17 + ord(tier[0])
            x = ((i + 0.5) / 5 - 0.5) * (SPAN - 0.04) + r.uniform(-0.006, 0.006)
            z = depth + (0.026 if i % 2 else 0.0)
            tilt, hooks = r.gauss(0, 0.28), (1, 1)
            if kind == "fallen":  # it let go of one hook
                kind, tilt, hooks, x = "old", 9.5, (1, 0), x + 0.03
            wide = (SPAN - 0.04) / 5 + 0.045
            q = w @ at(x, top + r.uniform(-0.012, 0.012), z, 0, -1.4) if hooks == (1, 1) else w @ at(x - 0.30, top, z + 0.03, 0, -1.4) @ at(0, 0, 0, 0, 0, -tilt) @ at(0.30, 0, 0)
            if hooks == (1, 1):
                q = q @ at(0, 0, 0, 0, 0, tilt)
            slip(p, q, seed, KIND[kind], wide, tall, curl or max(0.0, r.gauss(0.0, 0.018)), corner or r.uniform(-0.5, 0.5), 0.0, hooks, numbered(r, tier), depth - 0.03)
    return p.done()


def back():
    """Over the banks: fewer, for it is far from the pot, and nobody went up there but once in ten years."""
    p, r = Raw("CastBack"), random.Random(47)
    for j, top in enumerate((10.62, 8.32)):
        for a in (-9.05, -1.96, 4.50):
            for i in range(5):
                if (j, a, i) in ((0, -1.96, 3), (1, 4.50, 0), (1, 4.50, 1), (1, -9.05, 4)):
                    continue
                w = at(X0 + IN, top, a + i * 0.985, 90) @ at(0, 0, 0.17 - 0.07 * j + 0.012 * (i % 2), 0, -1.4, r.gauss(0, 0.4))
                slip(p, w, 1500 + j * 40 + i * 5 + int(a), SLIP, 1.02, 2.75 if j == 0 else 2.0, abs(r.gauss(0, 0.05)), r.uniform(-1, 1), hang=0.12 - 0.06 * j)
    return p.done()


def before():
    """The wall with the window. What was thrown that way went out by it or lay thin, so it was covered only where somebody had a reason: plate as high as a
    hand reaches, some to keep a draught of grit off the works of the sill, slips over what was struck worst. One place was holed and has a plate welded on."""
    p, w, r = Raw("CastAhead"), at(X1 - IN, 0, 0, -90), random.Random(171)
    near = (-9.75, -9.0, -8.25, -7.5, -6.75, -6.0, 6.0, 6.75, 7.5, *[k * 0.75 for k in range(-4, 5)])
    plate_ = lambda x0, x1, y0, y1, mat, seed, **more: lining(p, w, x0 + 0.004, x1 - 0.004, y0, y1, mat, seed, frames=near, **more)  # noqa: E731
    plate_(-9.92, -8.25, 0.13, LOWS, LOWER, 301), plate_(-8.25, -6.0, 0.13, LOWS, LOWER, 302, dents=((-7.0, 0.7, 0.2, 0.02),)), strip(p, w, -8.25, 0.13, LOWS)
    p.box(FRAME, w @ at(-7.96, LOWS + 0.012, -0.030), (3.92, 0.012, 0.10), 0.002), p.box(FRAME, w @ at(-7.96, 0.075, 0.016), (3.92, 0.15, 0.030), 0.004)
    plate_(5.10, 7.5, 0.13, LOWS, LOWER, 303), p.box(FRAME, w @ at(6.30, LOWS + 0.012, -0.030), (2.40, 0.012, 0.10), 0.002)
    # Over the sill, on the side the wind of it came from: two plates, and a third that was taken down.
    plate_(-3.72, -2.25, 2.72, 5.10, UPPER, 304), plate_(-2.25, -0.75, 2.72, 5.10, "cs_slip_late", 305, dents=((-1.4, 3.3, 0.25, 0.022),)), strip(p, w, -2.25, 2.72, 5.10)
    # Higher up on the one side plate again, three and a gap.
    for k, (a, b) in enumerate(((-9.92, -8.25), (-8.25, -6.75))):
        plate_(a, b, 6.10, 8.55, UPPER, 306 + k)
    strip(p, w, -8.25, 6.10, 8.55), plate_(-9.92, -7.5, 8.56, 10.95, UPPER, 309)
    # And before the window, as high as the mouth of the pot could see past its own rim: slips.
    for j, (top, tall, many) in enumerate(((11.10, 2.75, (("old", 0.04, 1), ("old", 0.0, 0), ("late", 0.0, 0), None, ("old", 0.13, -1))), (8.52, 2.40, (("old", 0.0, 0), ("old", 0.18, 1), None, None, None)))):
        p.box("steel", w @ at(-1.05, top + 0.035, 0.115 - 0.05 * j), (4.90, 0.060, 0.010), 0.002)
        for x in (-3.0, -1.5, 0.0, 1.0 if j else 0.75):
            p.box(FRAME, w @ at(x, top + 0.035, 0.050 - 0.025 * j), (0.05, 0.09, 0.115 - 0.05 * j), 0.003)
        for i, one in enumerate(many):
            if one:
                kind, curl, corner = one
                slip(p, w @ at(-3.0 + i * 0.975, top + r.uniform(-0.012, 0.012), 0.170 - 0.05 * j + 0.026 * (i % 2), 0, -1.4, r.gauss(0, 0.4)), 1700 + j * 20 + i * 3, KIND[kind], 1.02, tall, curl or abs(r.gauss(0, 0.02)), corner, hang=0.08)
    # The plate that was welded on: thicker than what is under it, its corners cut off so that no crack starts there. It has never had a second coat.
    x0, x1, y0, y1, c = 0.42, 2.58, 6.55, 7.85, 0.16
    line = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    pierced(p, "cs_primer", w @ at(0, 0, 0.0075), line, [], 0.015, 0.002)
    n = w.to_3x3() @ Vector((0, 0, 1))
    for (ax, ay), (bx, by) in zip(line, line[1:] + line[:1]):
        bead(p, w @ Vector((ax, ay, 0.006)), w @ Vector((bx, by, 0.006)), n, 0.030)
    for x in (0.75, 1.5, 2.25):  # and plugged through to the frames
        for y in (6.85, 7.2, 7.55):
            p.lathe("cs_weld", w @ at(x, y, 0.015, 0, FACE), [(0.026, 0.0), (0.018, 0.004), (0, 0.003)], 9)
    return p.done()


def hood():
    """The board by the winch stands where the pot could see it: a slip was laid over its roof and down the one side, and tied on with wire. And what holds the pipes over it."""
    p = Raw("CastHood")
    w = at(-2.2, 0, -8.6)
    way = [Vector((-0.545, 2.204, 0)), Vector((0.0, 2.207, 0)), Vector((0.49, 2.204, 0)), Vector((0.548, 2.175, 0)), Vector((0.570, 2.09, 0)), Vector((0.582, 1.60, 0)), Vector((0.625, 1.06, 0))]
    from parts import curve
    line = curve(way, 0.09)
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + (b - a).length)

    def spot(u, t):
        at_ = t * far[-1]
        k = min(len(line) - 2, max(0, sum(f <= at_ for f in far) - 1))
        c = line[k].lerp(line[k + 1], (at_ - far[k]) / max(1e-6, far[k + 1] - far[k]))
        out = Vector((line[k + 1] - line[k]).normalized().yxz)
        out = Vector((-out.x, out.y, 0))
        return c + out * (0.012 * lump((u, t * 2, 0), 0.4, 77) + 0.010 * math.sin(u * 5) * t) + Vector((0, -0.1144 * (u * 0.70 + 0.04) * max(0.0, 1 - t / 0.52), u * 0.70 + 0.04 + 0.02 * lump((t * 2, 1, 0), 0.5, 5)))
    sheet_of(p, SLIP, w, [-0.5, -0.48, -0.25, 0.0, 0.25, 0.48, 0.5], [k / 22 for k in range(23)], spot, 0.004)
    for y in (1.74, 1.26):  # round the post behind it
        p.pipe("steel", [w @ Vector(v) for v in ((0.605, y, 0.02), (0.600, y + 0.008, -0.335), (0.52, y, -0.335), (0.44, y - 0.01, -0.150), (0.36, y, -0.150))], 0.0024, 0.03, 5)
    mark(p, w @ at(0.625, 1.62, 0.05, 90), "n5", 0.15, 90)
    # And over it the three pipes: what they go through the roof by, and what they hang in on the way to the wall.
    flat, mid = HALF - IN - 0.24, sum(x for x, _, _ in melt.PIPES) / 3
    p.box("cs_pale", at(mid, 12.482, -3.84), (1.66, 0.026, 0.64), 0.004)
    for xs, z in (([x for x, _, _ in melt.PIPES], -5.55), (melt.PIPE_AT, -8.85)):  # a bar under all three, on two hangers; the lowest lies on it and the others on a foot
        low, a, b = 10.98 - melt.PIPES[1][1] - 0.004, xs[0] - 0.32, xs[2] + 0.32
        p.box("cs_pale", at((a + b) / 2, low - 0.005, z), (b - a, 0.010, 0.10), 0.002)
        for e in (-0.046, 0.046):
            p.box("cs_pale", at((a + b) / 2, low - 0.040, z + e), (b - a, 0.060, 0.008), 0.001)
        for x in (a + 0.05, b - 0.05):
            p.box("cs_pale", at(x, (low - 0.06 + 12.51) / 2, z), (0.012, 12.57 - low, 0.070), 0.001), nut(p, at(x + 0.03, low, z), 0.016)
            p.box("cs_pale", at(x, 12.506, z), (0.20, 0.014, 0.14), 0.002), nut(p, at(x + 0.065, 12.499, z, 0, 180), 0.018), nut(p, at(x - 0.065, 12.499, z, 0, 180), 0.018)
        for k, high in ((0, 11.42), (2, 11.46)):
            top = high - melt.PIPES[k][1] - 0.006
            p.box("cs_pale", at(xs[k], (low + top) / 2, z), (0.10, top - low, 0.070), 0.002), p.box("cs_pale", at(xs[k], top, z), (0.20, 0.010, 0.10), 0.002)
    for k in range(18):
        x, z = (mid + (k % 7 - 3) * 0.26, -3.84 + (0.275 if k < 7 else -0.275)) if k < 14 else (mid + (0.785 if k < 16 else -0.785), -3.84 + (0.10 if k % 2 else -0.10))
        nut(p, at(x, 12.469, z, 0, 180), 0.017)
    for (x, rad, _), to, high in zip(melt.PIPES, melt.PIPE_AT, (11.42, 10.98, 11.46)):
        p.lathe("cs_pale", at(x, 12.470, -3.84, 0, 0, 180), [(rad + 0.050, 0.0), (rad + 0.036, 0.010), (rad + 0.032, 0.130), (rad + 0.006, 0.134)], 20)
        for c, way in ((Vector(((x + to) / 2, high, -7.2)), Vector((x - to, 0, 1.6)).normalized()),):
            melt.strap(p, c, tuple(way), rad + 0.007, 0.07, "cs_pale", 16)
            turn = math.degrees(math.atan2(way.x, way.z))
            for e in (-1, 1):
                q = at(c.x, 0, c.z, turn) @ at(e * (rad + 0.016), 0, 0)
                p.box("cs_pale", q @ at(0, (high + 12.51) / 2, 0), (0.010, 12.51 - high, 0.06), 0.001)
                p.box("cs_pale", q @ at(e * 0.055, 12.508, 0), (0.12, 0.012, 0.08), 0.002), nut(p, q @ at(e * 0.075, 12.502, 0, 0, 180), 0.016)
    return p.done()


def behind(p, w, told, x0, x1):
    """The wall itself, frames and plate, where anything lets one see it: along the lines, where a plate is off, and where slips are gone. The rest is only shut off."""
    holes = [(x0, x1, 2.30, 3.30)] + ([(1.05, x1, 0.0, 2.30)] if told.get("open") else [])
    for tier, all_ in told["slips"].items():
        top, tall = TIERS[tier]
        for i, one in enumerate(all_):
            if one is None or one[0] == "fallen":
                x = ((i + 0.5) / 5 - 0.5) * (SPAN - 0.04)
                holes.append((max(x0, x - 0.75), min(x1, x + 0.75), max(5.3, top - tall - 0.35), top + 0.25))
    for a, b, y0, y1 in holes:
        fit.plating(p, w, a, b, y0, y1, "cs_plate", -DEEP, True, (2.9, 6.0, 9.1), 2.2)
        for x in FRAMES:
            if a < x < b:
                melt.web(p, w, x, y0, y1, 0.15 if y0 < 5 else 0.11, y1 - y0 > 2, FRAME)
    f = p.bm.faces.new([p.bm.verts.new(w @ Vector((x, y, -DEEP - 0.02))) for x, y in ((-BAY / 2, 0), (BAY / 2, 0), (BAY / 2, melt.ROOF), (-BAY / 2, melt.ROOF))])
    f.material_index = p._slot("shadow")
    p.lay(f, [(0, 0), (0.05, 0), (0.05, 0.05), (0, 0.05)])  # black: it needs no room on its page
    p.inward.append((f, w @ Vector((0, 6, 1))))


GIVEN = []


def numbered(r, tier):
    """What is painted on a slip. Hung again wherever there was a gap, they are out of order; some were struck out and numbered anew."""
    if not GIVEN:
        GIVEN.extend(random.Random(3).sample(range(1, 97), 96))
    if len(GIVEN) < 3 or (tier == "top" and r.random() < 0.45):
        return None
    n = f"n{GIVEN.pop()}"
    return ("struck1" if r.random() < 0.5 else "struck2", n) if r.random() < 0.13 else (n,)


def lower(p, w, s, k, told, x0, x1, r):
    """As high as a hand reaches: plate, and what was done against it."""
    cuts = [x0, *(min(FRAMES, key=lambda f: abs(f - c)) for c in told["low"]), x1]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if told.get("open") == i + 1 and (s, k) == (-1, 0) and i == len(cuts) - 2:
            continue
        dents = {(-1, 3): [(1.6, 0.75, 0.22, 0.030), (2.0, 1.05, 0.16, 0.022), (1.2, 0.60, 0.13, 0.016)] if i == 2 else (), (1, 1): [(-0.5, 0.42, 0.16, 0.014)] if i == 1 else ()}.get((s, k), ())
        lining(p, w, a + 0.004, b - 0.004, 0.13, LOWS, LOWER, 10 * k + i, dents=dents)
        if i:
            strip(p, w, a, 0.13, LOWS)
    # A folded angle to finish it at the top, and at the foot a strip that takes the brooms and boots.
    p.box(FRAME, w @ at(0, LOWS + 0.012, -0.030), (SPAN + 0.02, 0.012, 0.10), 0.002)
    p.box(FRAME, w @ at(0, 0.075, 0.016), (SPAN + 0.02, 0.15, 0.030), 0.004)
    if (s, k) == (-1, 0):  # one plate off: what is behind all the others
        q = w @ at(1.78, 0, 0)
        for x, rad, mat in ((-0.44, 0.062, "lagging"), (-0.22, 0.045, "lagging"), (0.30, 0.034, "mill_pipe")):
            z = -DEEP + 0.13
            p.pipe(mat, [q @ Vector((x, 0.05, z)), q @ Vector((x, 5.2, z))], rad, None, 12)
            for y in (0.55, 1.5, 2.45):
                p.box("steel", q @ at(x, y, z + rad - 0.002), (rad * 2 + 0.07, 0.035, 0.012), 0.003)
        p.box(FRAME, q @ at(-0.05, 0.55, -DEEP + 0.075), (1.3, 0.05, 0.03), 0.003), p.box(FRAME, q @ at(-0.05, 1.5, -DEEP + 0.075), (1.3, 0.05, 0.03), 0.003)
        # That plate stands past the rib, out of the way of the cabinet doors.
        g = w @ at(4.06, 0.0, 0.175, 0, -3.0)
        lining(p, g, -0.62, 0.62, 0.012, 2.20, LOWER, 91, 0.013, 0.008, False)
        mark(p, g @ at(0.06, 1.45, 0.03), "off", 0.20), mark(p, g @ at(-0.30, 0.42, 0.03), "frame", 0.10)
    if (s, k) == (1, 2):  # where what was skimmed was knocked off the spoons: thick plate, hung there to be spoilt
        for i, (x, wide) in enumerate(((-1.30, 1.02), (-0.22, 0.98), (0.84, 1.04))):
            p.box("cs_splash", w @ at(x, 1.02, 0.045, 0, 0, (0.4, -0.3, 0.2)[i]), (wide, 1.55, 0.028), 0.006)
            for e in (-1, 1):
                p.box("steel", w @ at(x + e * wide * 0.3, 1.83, 0.034), (0.05, 0.14, 0.012), 0.002), nut(p, w @ at(x + e * wide * 0.3, 1.86, 0.040, 0, FACE), 0.014)
        for i in range(26):
            x, y = r.gauss(-0.35, 0.75), 0.25 + abs(r.gauss(0.35, 0.36))
            if -1.7 < x < 1.25 and y < 1.65:
                a = r.uniform(0.02, 0.085)
                rough(p, w @ at(x, y, 0.059, 0, 0, r.uniform(-25, 25)), i + 60, SPILL, a, a * r.uniform(0.9, 2.3), r.uniform(0.006, 0.018), 9)
    if (s, k) == (1, 4):  # by the hooks an apron, silver outside, that somebody did up again
        apron(p, w @ at(-1.18, 1.571, 0.075))
    if (s, k) == (-1, 5):  # brought in through the wall once, whatever it was: a plate cut out, and put back
        q = w @ at(-1.15, 1.25, 0.013)
        for a, b in (((-0.55, -0.62), (0.55, -0.62)), ((0.55, -0.62), (0.55, 0.62)), ((0.55, 0.62), (-0.55, 0.62)), ((-0.55, 0.62), (-0.55, -0.62))):
            bead(p, q @ Vector((*a, 0.004)), q @ Vector((*b, 0.004)), q.to_3x3() @ Vector((0, 0, 1)), 0.014)
    for name, x, y, high in {(1, 0): (("tally1", 0.9, 1.92, 0.30), ("tally2", -1.4, 1.86, 0.24)), (1, 1): (("tally3", 1.5, 1.95, 0.30), ("cooling", -0.2, 1.98, 0.22)), (-1, 2): (("winchman", -1.62, 1.88, 0.16),), (-1, 4): (("spares", 0.62, 1.78, 0.17),),
                                (1, 5): (("wayout", 0.9, 1.75, 0.30),), (1, 2): (("dross", 1.86, 1.62, 0.17),), (1, 3): (("rank", 1.45, 1.80, 0.17),)}.get((s, k), ()):
        mark(p, w @ at(x, y, 0.03), name, high)


def bead(p, a, b, n, wide=0.016, mat="cs_weld"):
    """A weld laid by hand: along from a to b, standing proud along n, no two finger's breadths of it alike."""
    way = b - a
    long = way.length
    if long < 0.02:
        return
    way, side = way / long, way.normalized().cross(n).normalized()
    m = max(1, round(long / 0.8))
    skin(p, mat, [[a + way * (long * k / m) + side * u * wide + n * v for u, v in ((-0.5, -0.002), (-0.22, 0.0035), (0.22, 0.0035), (0.5, -0.002))] for k in range(m + 1)], ends=False)


def lines(p, w, s, k):
    """Three leads, a tray of small ones and a pipe of argon: from the banks to the lamps, the winch and the window, through every rib on the way."""
    half = BAY / 2
    for j, y in enumerate((2.61, 2.73, 2.85)):
        p.pipe("cable", [w @ Vector((-half + 0.37, y, -0.02)), w @ Vector((half - 0.37, y, -0.02))], 0.044, None, 8)
        for e in (-1, 1):
            p.lathe("steel", w @ at(e * (half - 0.42), y, -0.02, 0, 0, 90 * e), [(0.046, -0.02), (0.062, -0.02), (0.062, 0.022), (0.046, 0.024)], 10)
    for x in FRAMES[::2] if (k + (s > 0)) % 2 else FRAMES[1::2]:
        p.box("steel", w @ at(x, 2.73, 0.030), (0.06, 0.42, 0.010), 0.002)
        for y in (2.545, 2.67, 2.79, 2.915):
            stud(p, w @ at(x, y, 0.035, 0, FACE), 0.010)
    if s < 0:
        p.pipe("mill_pipe", [w @ Vector((-half + 0.37, 3.03, -0.01)), w @ Vector((half - 0.37, 3.03, -0.01))], 0.030, None, 8)
        for x in FRAMES[1::2]:
            p.box("steel", w @ at(x, 3.03, 0.022), (0.035, 0.10, 0.008), 0.002)
    else:
        for z in (-0.085, 0.045):
            p.box("alu", w @ at(0, 3.02, z), (SPAN, 0.060, 0.005), 0.001)
        for x in range(12):
            p.box("alu", w @ at(-2.2 + x * 0.4, 3.0, -0.02), (0.028, 0.010, 0.125), 0.001)
        fit.loom(p, [w @ Vector(q) for q in ((-half + 0.37, 3.045, -0.02), (-0.8, 3.04, -0.01), (0.9, 3.045, -0.03), (half - 0.37, 3.045, -0.02))], 6, 5 + k, 0.040, (0.008, 0.016), sides=5, step=0.45)
    # Where they go into the rib.
    for e in (-1, 1):
        p.box("cs_frame", w @ at(e * (half - 0.392), 2.80, -0.01), (0.030, 0.64, 0.20), 0.004)


def apron(p, w):
    """Silvered cloth on a hook, by the loop that went round a neck: a bib, a waist, and below that a skirt split for the legs. A hundred years in the same
    weight have set its folds, and most of the silver has cracked off along them."""
    us, vs = [k / 26 - 0.5 for k in range(27)], [k / 20 for k in range(21)]

    def spot(u, t):
        bib = 0.27 + 0.05 * math.sin(min(1, t / 0.30) * math.pi / 2)
        wide = bib + 0.34 * min(1, max(0, t - 0.27) / 0.13) ** 1.6
        # It hangs from the middle of its top, so its corners droop and the rest gathers in under the hook.
        droop = 0.05 * (abs(u) * 2) ** 1.6 * (1 - 0.6 * t)
        fold = (0.030 * math.sin(u * 15 + 0.7 + 0.8 * t) + 0.013 * math.sin(u * 33 + 2 - 1.3 * t)) * min(1, t * 1.6) * (0.55 + 0.45 * math.cos(u * 2))
        crush = 0.010 * lump((u * 0.6, t * 1.1, 0), 0.10, 31) + 0.006 * lump((u * 0.6, t * 1.1, 2), 0.045, 9)
        belt = -0.016 * math.exp(-((t - 0.40) / 0.022) ** 2)
        split = 0.012 * math.exp(-(u / 0.03) ** 2) * max(0, t - 0.55)
        return (u * wide * (1 - 0.24 * t) + 0.016 * math.sin(t * 5), -t * 1.10 - droop + 0.02 * math.sin(u * 9 + 1) * max(0, t - 0.9) * 10 * 0.4, 0.045 + fold + crush + belt - split)
    sheet_of(p, "cs_silver", w, us, vs, spot, 0.003)
    top = [w @ Vector(q) for q in ((-0.125, -0.055, 0.035), (-0.10, 0.030, 0.020), (-0.030, 0.112, 0.012), (0.0, 0.126, 0.010), (0.030, 0.112, 0.012), (0.10, 0.030, 0.020), (0.125, -0.055, 0.035))]
    p.pipe("strap", top, 0.007, 0.05, 6)
    for s, long in ((-1, 0.42), (1, 0.57)):  # the ties
        p.pipe("strap", [w @ Vector(q) for q in ((s * 0.24, -0.50, 0.050), (s * 0.275, -0.54, 0.060), (s * 0.268, -0.54 - long * 0.6, 0.050), (s * 0.255, -0.54 - long, 0.058))], 0.005, 0.03, 5)


# --- the floor --------------------------------------------------------------------------------------------------------------------

def deck():
    """Long plates with sand in their paint, laid along the hall and welded: a trolley ran on it. Four have been changed. Tread only where a slip would kill."""
    p, r = Raw("CastDeck"), random.Random(23)
    hx0, hx1, hz0, hz1 = HEARTH
    zs = [-HALF + (hz0 + HALF) * k / 4 for k in range(4)] + [hz0 + (hz1 - hz0) * k / 6 for k in range(6)] + [hz1 + (HALF - hz1) * k / 4 for k in range(5)]
    cells = []
    for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
        spans = [(X0, hx0), (hx1, X1)] if z0 >= hz0 - 0.01 and z1 <= hz1 + 0.01 else [(X0, X1)]
        for a, b in spans:
            x = a
            first = r.uniform(1.6, 4.0) if b - a > 9 else r.uniform(2.0, 3.6)
            while x < b - 0.05:
                n = min(b, x + (first if x == a else r.uniform(3.0, 4.2)))
                if b - n < 1.4:
                    n = b
                cells.append((x, n, z0, z1))
                x = n
    fresh = {q for q in range(len(cells)) if any(cells[q][0] < x < cells[q][1] and cells[q][2] < z < cells[q][3] for x, z in ((-6.8, 6.1), (10.2, -8.2), (14.6, 3.2)))}
    for q, (a, b, c, d) in enumerate(cells):
        new, tip = q in fresh, r.uniform(-0.0010, 0.0010)
        gap = 0.012 if new else 0.0
        p.box(FRESH if new else DECK, at((a + b) / 2, -0.008 + tip, (c + d) / 2), (b - a - gap, 0.016, d - c - gap), 0.003 if new else 0.0)
        if new:  # let in in a hurry: tacked, not run
            for x, z, turn, long in ((a, (c + d) / 2, 90, d - c), (b, (c + d) / 2, 90, d - c), ((a + b) / 2, c, 0, b - a), ((a + b) / 2, d, 0, b - a)):
                p.box("shadow", at(x, -0.013, z, turn), (long, 0.002, 0.03), 0)
                for i in range(int(long / 0.42)):
                    u = -long / 2 + 0.2 + i * 0.42 + r.uniform(-0.05, 0.05)
                    p.lathe("cs_weld", at(x, 0, z, turn) @ at(u, -0.001, 0), [(0.017, 0.0), (0.011, 0.004), (0, 0.005)], 7)
        else:
            for ax, az, bx, bz in ((a, c, b, c), (b, c, b, d)):
                if abs(ax) < 90 and not (bx > X1 - 0.1 and ax == bx) and not az == bz == -HALF:
                    bead(p, Vector((ax, 0, az)), Vector((bx, 0, bz)), Vector((0, 1, 0)))
            # And plugged down to the beams, before it was welded: a sunk head every half metre along both long sides, but where one is gone and has left its hole.
            n = max(3, round((b - a) / 0.55))
            for i in range(n):
                for z in (c + 0.055, d - 0.055):
                    if r.random() < 0.06:
                        p.lathe("shadow", at(a + (b - a) * (i + 0.5) / n, tip, z), [(0.013, 0.0006), (0, 0.0006)], 7)
                    else:
                        p.lathe("cs_weld", at(a + (b - a) * (i + 0.5) / n, tip, z), [(0.017, 0.0), (0.013, 0.0022), (0, 0.0016)], 7)
    # Tread: at the lever, by the skimmer, and before the two boards.
    for x, z, wide, long in ((12.35, 0.75, 1.5, 2.2), (-3.4, 6.45, 2.0, 1.1), (-10.4, -9.15, 3.6, 0.95), (2.0, -7.55, 2.6, 0.9)):
        p.box("mill_deck", at(x, 0.004, z), (wide, 0.010, long), 0.003)
        for u in (-1, 1):
            for v in (-1, 0, 1):
                p.lathe("steel", at(x + u * (wide / 2 - 0.06), 0.009, z + v * (long / 2 - 0.06)), [(0.014, 0.0004), (0.011, 0.0024), (0, 0.0020)], 7)
    # A trench for the water, with covers over it: from the foot of the pipes on the wall to the valves at the pit.
    for k in range(5):
        melt.trench(p, r, -4.05, -10.05 + 0.72 + k * 1.44, 1.30, 1.42)
    melt.trench(p, r, -4.05, -2.42, 1.30, 1.30)
    mark(p, up(-4.05, 0.014, -7.17, 90), "trench", 0.17)
    # The line nobody was to stand inside while the nozzle ran, and the word by it.
    q = 6.05
    for ax, az, bx, bz in ((-q, -q, q, -q), (q, -q, q, q), (q, q, -q, q), (-q, q, -q, -q)):
        long, n = math.dist((ax, az), (bx, bz)), 3
        for k in range(n):
            f = (k + 0.5) / n
            x, z = OUT + ax + (bx - ax) * f, az + (bz - az) * f
            mark(p, up(x, 0.004, z, 0 if az == bz else 90), f"line{k + 1}", 0.13 * 1.0)
    mark(p, up(OUT + 6.5, 0.004, 1.9, 90), "standoff", 0.34), mark(p, up(-1.7, 0.004, 6.55, 0), "standoff", 0.30)
    bed(p)
    beaten(p)
    leaves(p)
    for k, (x, z, high, turn) in enumerate(((-9.7, 7.9, 0.9, 200), (9.5, -4.6, 0.8, 35), (15.2, 1.7, 0.9, 80), (-6.2, -6.0, 0.8, 300), (6.3, 7.4, 0.9, 10))):
        mark(p, up(x, 0.003, z, turn), f"feet{k % 2 + 1}", high)
    return p.done()


def bed(p):
    """Where bars lay till they had stopped shining, before they went on the stack: old rails on edge, so that iron touched iron along a line and no more.
    The last three are there still, and one more that nobody had set straight."""
    for z in (2.62, 4.98):
        p.box(FRAME, at(-9.1, 0.012, z), (3.3, 0.022, 0.09), 0.003)
    for k in range(6):
        x = -10.5 + k * 0.56
        p.box("steel", at(x, 0.052, 3.8, 0.5 * math.sin(k * 4.1)), (0.030, 0.060, 2.55), 0.004), p.box(CAST, at(x, 0.028, 3.8, 0.5 * math.sin(k * 4.1)), (0.11, 0.012, 2.55), 0.002)
        for z in (2.62, 4.98):
            for s in (-1, 1):
                nut(p, at(x + s * 0.072, 0.023, z), 0.012)
    for k, (x, z, turn) in enumerate(((-9.06, 2.98, 90.6), (-9.14, 3.40, 89.5), (-9.02, 3.83, 90.2), (-9.22, 4.60, 85.0))):
        melt.ingot(p, at(x, 0.082, z, turn), 860 + k, "cs_ingot")


def beaten(p):
    """Where a slip was laid down to have its crust knocked off: on two timbers, near the wall it leaned on afterwards. One lies there half done."""
    w = at(12.3, 0, -7.05, 9)
    for x in (-0.95, 0.92):
        p.box("cs_wood", w @ at(x, 0.08, 0.02 * x, 3 * x), (0.14, 0.16, 1.30), 0.006)
    slip(p, w @ at(-1.36, 0.188, 0.0, 0, 0, 90) @ at(0, 0, 0, -90), 1290, "cs_slip_off", 1.0, 2.75, 0.05, 0.6, 0.0, (1, 1), ("n5",), 0.02)


def leaves(p):
    """What came off the walls in leaves, thin as paper, and lies where nobody went: along the foot of them, and round the place where slips were beaten."""
    r = random.Random(61)
    spots = [(r.uniform(-13.0, 18.6), s * (HALF - IN - 0.12 - abs(r.gauss(0, 0.42))), 1.0) for s in (-1, 1) for _ in range(58)]
    spots += [(12.3 + r.gauss(0, 1.15), -7.05 + r.gauss(0, 0.75), 1.25) for _ in range(46)] + [(X1 - IN - 0.1 - abs(r.gauss(0, 0.4)), r.uniform(-9.5, 7.5), 0.9) for _ in range(16)]
    for x, z, much in spots:
        a, b, curl, turn = r.uniform(0.015, 0.085) * much, r.uniform(0.012, 0.045) * much, r.uniform(0.15, 0.9), r.uniform(0, 360)
        rag = [r.uniform(0.7, 1.0) for _ in range(4)]
        sheet_of(p, SPILL, at(x, 0.003, z, turn), [-1, 0, 1], [0, 1 / 3, 2 / 3, 1], lambda u, v: (u * a * rag[int(v * 3)], b * curl * (2 * v - 1) ** 2 * (0.6 + 0.4 * u), (v - 0.5) * 2 * b), 0.0015)


BARE = ((OUT - 5.02, OUT - 2.2, 2.4, 5.02), (OUT + 2.75, OUT + 5.02, -0.75, 1.25), (OUT - 5.02, OUT - 2.7, -1.15, 1.15))  # kept clear of grit: by the skimmer, on the way from the pit to the lever, and under the leads


def lies(x, z):
    """How high the grit lies there. Where the basket was dragged and where people stood it has been swept off; against the curb it is heaped."""
    h = 0.018 + 0.010 * lump((x, 0, z), 0.9, 5) + 0.006 * lump((x, 0, z), 0.32, 8)
    e = min(x - HEARTH[0], HEARTH[1] - x, z - HEARTH[2], HEARTH[3] - z)
    h += 0.016 * math.exp(-e / 0.22) + 0.014 * math.exp(-max(0.0, max(abs(x - OUT), abs(z)) - KERB) / 0.16)
    a, b = Vector((6.75, -6.45)), Vector((OUT + 1.35, -KERB))
    way = (b - a).normalized()
    d = abs((Vector((x, z)) - a).dot(Vector((-way.y, way.x))))
    clear = max(0.0, 1.0 - max(0.0, d - 0.50) / 0.25) if z < -KERB + 0.2 else 0.0
    for x0, x1, z0, z1 in BARE:
        out = max(x0 - x, x - x1, z0 - z, z - z1) + 0.16 * lump((x, 0, z), 0.5, 3)
        clear = max(clear, min(1.0, max(0.0, (0.10 - out) / 0.35)))
    return h - 0.062 * clear


def tray():
    """Round the pit: blocks of iron, and over them grit, dry since the hall was built, that whatever is spilt sets in without taking hold of the floor."""
    p, r = Raw("CastTray"), random.Random(29)
    hx0, hx1, hz0, hz1 = HEARTH
    k = KERB - 0.02
    n = 13
    step = (hx1 - hx0) / n
    p.box("shadow", at(OUT, -0.078, (hz0 - k) / 2), (hx1 - hx0, 0.002, -k - hz0), 0), p.box("shadow", at(OUT, -0.078, (hz1 + k) / 2), (hx1 - hx0, 0.002, hz1 - k), 0)
    for s in (-1, 1):
        p.box("shadow", at(OUT + s * (5.02 + k) / 2, -0.078, 0), (5.02 - k, 0.002, k * 2), 0)
    for i in range(n):
        for j in range(n):
            x, z = hx0 + (i + 0.5) * step, hz0 + (j + 0.5) * step
            u0, u1, v0, v1 = x - step / 2, x + step / 2, z - step / 2, z + step / 2
            if abs(x - OUT) < k and abs(z) < k:  # cut to the edge of the pit
                m, which = max((abs(u0 - OUT), 0), (abs(u1 - OUT), 1), (abs(v0), 2), (abs(v1), 3))
                if m <= k + 0.06:
                    continue
                u0, u1, v0, v1 = (u0, OUT - k, v0, v1) if which == 0 else (OUT + k, u1, v0, v1) if which == 1 else (u0, u1, v0, -k) if which == 2 else (u0, u1, k, v1)
            if min(lies(u, v) for u in (u0, (u0 + u1) / 2, u1) for v in (v0, (v0 + v1) / 2, v1)) > 0.006:
                continue  # nobody has seen that one since
            w = at((u0 + u1) / 2, -0.032 + r.uniform(-0.004, 0.003), (v0 + v1) / 2, 0, r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25))
            p.box(BLOCK, w, (u1 - u0 - 0.014, 0.06, v1 - v0 - 0.014), 0.007)
            if r.random() < 0.8 and u1 - u0 > 0.5 and v1 - v0 > 0.5:  # a hole to lift it by
                p.lathe("shadow", w @ at(0, 0.0302, 0), [(0.026, 0.0), (0, 0.0)], 10)
    # The grit.
    m, slot, made = 82, p._slot(GRIT), {}
    c = (hx1 - hx0 - 0.02) / m

    def point(i, j):
        if (i, j) not in made:
            x, z = hx0 + 0.01 + i * c, hz0 + 0.01 + j * c
            made[i, j] = p.bm.verts.new((x, lies(x, z), z))
        return made[i, j]
    for i in range(m):
        for j in range(m):
            x, z = hx0 + 0.01 + (i + 0.5) * c, (j + 0.5) * c + hz0 + 0.01
            if max(abs(x - OUT), abs(z)) < k + 0.02 or max(lies(hx0 + 0.01 + (i + a) * c, hz0 + 0.01 + (j + b) * c) for a in (0, 1) for b in (0, 1)) < -0.010:
                continue
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            f = p.bm.faces.new([point(*v) for v in q])
            f.material_index, f.smooth = slot, True
            p.lay(f, [(a * c, -b * c) for a, b in q])
            p.inward.append((f, f.calc_center_median() + Vector((0, 1, 0))))
    # The curb round it: a flat bar, both edges taken off so that a foot slides over.
    for a, b, turn in (((OUT, hz0), 5.02, 0), ((OUT, hz1), 5.02, 0), ((hx0, 0), 5.02, 90), ((hx1, 0), 5.02, 90)):
        w = at(a[0], 0, a[1], turn)
        skin(p, "cs_curb", [[w @ Vector((x, y, z)) for z, y in ((-0.065, -0.002), (-0.040, 0.034), (0.040, 0.034), (0.065, -0.002))] for x in (-b - 0.06, b + 0.06)])
        for i in range(9):
            p.lathe("steel", w @ at(-4.6 + i * 1.15, 0.034, 0), [(0.018, 0.0), (0.014, 0.003), (0, 0.003)], 8)
    # What the basket was dragged along: two flat bars, worn bright, countersunk, from where it was filled to the edge of the pit.
    a, b = Vector((6.75, 0, -6.45)), Vector((OUT + 1.35, 0, -KERB - 0.03))
    way = (b - a).normalized()
    side_ = Vector((-way.z, 0, way.x))
    for s in (-1, 1):
        q0, q1 = a + side_ * 0.42 * s, b + side_ * 0.42 * s
        q1 += way * ((-KERB - 0.03 - q1.z) / way.z)
        skin(p, "cs_drag", [[c_ + side_ * u + Vector((0, v, 0)) for u, v in ((-0.05, 0.0), (-0.044, 0.040), (0.044, 0.040), (0.05, 0.0))] for c_ in (q0, q1)])
        for i in range(8):
            c_ = q0.lerp(q1, (i + 0.3) / 8)
            p.lathe("shadow", at(c_.x, 0.0402, c_.z), [(0.016, 0.0), (0, 0.0)], 9)
    # Under it plate, for the grit was dragged off with every basket.
    def along_(u, f):  # f of the way down the lane, u aside of it; at the end cut off along the pit
        c_ = a + side_ * u
        return c_.lerp(c_ + way * ((-KERB - 0.03 - c_.z) / way.z), f)
    for f0, f1 in ((0.0, 0.345), (0.349, 0.668), (0.672, 1.0)):
        skin(p, DECK, [[along_(u, f) + Vector((0, v, 0)) for u, v in ((-0.66, 0.001), (-0.655, 0.013), (0.655, 0.013), (0.66, 0.001))] for f in (f0, f1)])
    # What fell and set. It went outward from the pit, large by the lip and fine further off.
    for i in range(74):
        a = r.uniform(0, math.tau)
        c_, s = math.cos(a), math.sin(a)
        off = 0.10 + abs(r.gauss(0, 0.95))
        big = r.uniform(0.02, 0.05) + 0.15 * math.exp(-off / 0.8) * r.random() ** 2
        off = max(off, 0.24 + big * 2.6)  # the frame round the pit was wiped
        f = (KERB + off) / max(abs(c_), abs(s))
        x, z = OUT + c_ * f, s * f
        y = max(lies(x, z), 0.0) if off < 5.0 - KERB else 0.0
        rough(p, at(x, y - 0.002, z, -math.degrees(a)) @ at(0, 0, 0, 0, -FACE), i + 900, SPILL, big * r.uniform(1.0, 2.4), big, min(0.022, big * 0.30), 11)
    # One run-out: it came over the lip at the corner nearest the skimmer and set as a tongue, and somebody chalked its day beside it.
    for i, (x, z, big, long, turn) in enumerate(((-1.42, 3.28, 0.32, 0.50, 40), (-1.80, 3.70, 0.26, 0.42, 52), (-2.08, 4.00, 0.17, 0.28, 34), (-1.98, 3.42, 0.13, 0.22, 15))):
        rough(p, at(x, max(0.0, lies(x, z)), z, 180 + turn) @ at(0, 0, 0, 0, -FACE), 970 + i, SPILL, long, big, 0.034 - i * 0.005, 15)
    mark(p, up(-1.55, 0.006, 4.52, 8), "runout", 0.24)
    for x, z, turn, k in ((5.9, -2.0, 60, 1), (4.0, 3.9, 200, 2), (0.6, 4.2, 95, 1), (6.4, 2.6, 330, 2)):
        mark(p, up(x, 0.03, z, turn), f"trod{k}", 0.80)
    mark(p, up(OUT + 4.1, 0.03, 0.2, 90), "openpit", 0.26)
    return p.done()


# --- overhead -----------------------------------------------------------------------------------------------------------------------

FLUE = 2.0  # how wide it is, from the middle; the rail for the bars passes just outside it


def flue():
    """What went straight up out of the pot was to go up the shaft, and not on the lamps and the rail: three rings of slips, rolled, hung round the way by hooks.
    They had three times what the walls had and the heat besides, and with the pot full nobody could come at them."""
    p, r = Raw("CastFlue"), random.Random(31)
    c = at(OUT, 0, 0)
    rings = ((12.02, 1.75), (10.42, 1.75), (8.82, 1.55))
    for j, (y, tall) in enumerate(rings):
        rad = FLUE - 0.035 * j
        # A hoop, open to the side where the works' rope goes through; and what holds it up.
        path = [math.radians(-72 + k * 324 / 40) + math.pi / 2 for k in range(41)] if j == 0 else [k * math.tau / 40 for k in range(41)]
        skin(p, "cs_hoop", [[Vector((OUT + (rad + 0.030 + u) * math.cos(a), y + 0.035 + v, (rad + 0.030 + u) * math.sin(a))) for u, v in ((-0.006, -0.035), (0.006, -0.035), (0.006, 0.035), (-0.006, 0.035))] for a in path], ends=j == 0, loop=False)
        for k in range(12):
            a = math.radians(k * 30 + (0, 15, 5)[j])
            deg = 90 - math.degrees(a)
            gone = {0: (9,), 1: (4, 5), 2: (0, 3, 4, 7, 8, 10)}[j]
            if j == 0 and math.sin(a) < -0.86:
                continue  # the works' rope
            if k in gone:
                continue
            w = c @ at(math.cos(a) * rad, y, math.sin(a) * rad, deg)
            curl = r.uniform(0.02, 0.16) * (1.0 + 0.7 * j) if r.random() < 0.75 else -r.uniform(0.02, 0.05)
            hooks = (1, 1)
            if (j, k) in ((1, 7), (2, 2)):  # by one corner still
                w = w @ at(-0.30, 0, 0.05) @ at(0, 0, 0, 0, 0, (-17, 23)[j - 1]) @ at(0.30, 0, 0)
                hooks = (1, 0)
            slip(p, w, 800 + j * 20 + k, BLACK, 1.09, tall * r.uniform(0.94, 1.03), curl, r.uniform(-1, 1), rad, hooks, None, 0.03)
    for k in range(6):  # six rods from the trimmers, hoop to hoop
        a = math.radians(k * 60 + 20)
        x, z = OUT + math.cos(a) * (FLUE + 0.052), math.sin(a) * (FLUE + 0.052)
        p.tube("cs_hoop", (x, 8.82, z), (x, 12.20, z), 0.011, 6)
        for y, _ in rings:
            nut(p, at(x, y + 0.072, z), 0.016)
    return p.done()


def walk():
    """Where the shield hand worked: along the wall over the troughs, from the third rib to the window wall and round to its ladder. Slips were let down from
    it and lamps changed, and it is the one place from which one looks down into the pot."""
    p = Raw("CastWalk")
    x0, x1, z0, z1 = RIBS[2] + 0.46, X1 - IN - 0.02, HALF - IN - 0.02, HALF - IN - WIDE
    z_rib = HALF - IN - 0.56
    # Its deck: in lengths, on two channels. Between the ribs it goes back to the wall.
    cuts = [x0, 1.1, 3.9, 6.7, 9.5, 12.3, 15.1, x1]
    for a, b in zip(cuts, cuts[1:]):
        p.box("cs_tread", at((a + b) / 2, WALK - 0.005, (z_rib + z1) / 2), (b - a - 0.008, 0.010, z_rib - z1), 0.002)
    for k in range(2, 6):
        a, b = max(x0, RIBS[k] + 0.44), RIBS[k + 1] - 0.44
        p.box("cs_tread", at((a + b) / 2, WALK - 0.005, (z0 + z_rib + 0.004) / 2), (b - a, 0.010, z0 - z_rib - 0.004), 0.002)
    for z in (z1 + 0.03, z_rib - 0.03):
        channel(p, (x0, z), (x1 - (0.0 if z > z1 + 0.1 else 0.95), z), 1 if z < z1 + 0.1 else -1)
    # Round the corner to the ladder.
    far, turn = 8.34, x1 - 0.95
    p.box("cs_tread", at((turn + x1) / 2, WALK - 0.005, (z1 + far) / 2 - 0.004), (x1 - turn, 0.010, z1 - far - 0.008), 0.002)
    for x in (turn + 0.03, x1 - 0.05):
        channel(p, (x, far), (x, z1 + 0.05), 1 if x < x1 - 0.1 else -1)
    channel(p, (turn, far + 0.03), (x1, far + 0.03), 1)
    # What carries it: a bracket off every third frame, cut out of plate, and one off each rib.
    spots = [(RIBS[k] + RIBS[k + 1]) / 2 + e for k in range(2, 6) for e in (-1.125, 1.125)]
    for x in spots:
        w = at(x, WALK - 0.13, HALF - IN, 180)
        pierced(p, POST, w @ at(0, 0, 0, -90), [(0.02, 0.0), (WIDE - 0.02, 0.0), (WIDE - 0.02, -0.09), (0.16, -0.74), (0.02, -0.74)], [[(0.20 + 0.10 * math.cos(t * math.tau / 10), -0.24 + 0.10 * math.sin(t * math.tau / 10)) for t in range(10)]], 0.012, 0.002)
        n = Vector((0, -0.65, WIDE - 0.18)).normalized()
        skin(p, POST, [[w @ (Vector((u, q[1], q[0])) + Vector((0, v * n.z, -v * n.y))) for u, v in ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.010), (-0.05, 0.010))] for q in ((WIDE - 0.02, -0.095), (0.16, -0.75))])
        p.box(POST, w @ at(0, -0.37, 0.018), (0.16, 0.80, 0.014), 0.002)
        for u in (-0.055, 0.055):
            for v in (-0.05, -0.36, -0.68):
                nut(p, w @ at(u, v, 0.026, 0, FACE), 0.012)
    # A rail: posts, two bars, a strip along the foot so that nothing is kicked off on to somebody.
    line = [(x0, z1 + 0.02), (turn - 0.02, z1 + 0.02), (turn - 0.02, far)]
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        long = math.dist((ax, az), (bx, bz))
        n = max(1, round(long / 1.55))
        for k in range(n + 1):
            x, z = ax + (bx - ax) * k / n, az + (bz - az) * k / n
            if (k == 0 and ax != x0) or abs(x - 9.02) < 0.4 and az == bz:
                continue
            p.box("cs_rail", at(x, WALK + 0.51, z), (0.045, 1.14, 0.045), 0.004), p.box("cs_rail", at(x, WALK - 0.055, z), (0.10, 0.11, 0.055), 0.003)
        # One length can be lifted out: that is where slips were handed down. It is out.
        spans = [(ax, bx)] if ax == bx else [(ax, 7.36), (9.02 + 1.55, bx)]
        for u, v in spans:
            for y, rad in ((1.08, 0.021), (0.58, 0.016)):
                a, b = ((u, az), (v, bz)) if ax != bx else ((ax, az), (bx, bz))
                p.pipe("cs_rail", [Vector((a[0], WALK + y, a[1])), Vector((b[0], WALK + y, b[1]))], rad, None, 8)
            a, b = ((u, az), (v, bz)) if ax != bx else ((ax, az), (bx, bz))
            p.box("cs_rail", at((a[0] + b[0]) / 2, WALK + 0.065, (a[1] + b[1]) / 2), (max(abs(b[0] - a[0]), 0.008), 0.12, max(abs(b[1] - a[1]), 0.008)), 0.002)
    # The length that was lifted out leans on the wall behind, and a slip lies ready across the deck with a line on it.
    w = at(6.3, WALK + 0.002, HALF - IN - 0.10, 180, -5)
    for y in (0.60, 1.08):
        p.pipe("cs_rail", [w @ Vector((-0.78, y, 0.05)), w @ Vector((0.78, y, 0.05))], 0.019, None, 8)
    for x in (-0.74, 0.74):
        p.box("cs_rail", w @ at(x, 0.55, 0.05), (0.045, 1.10, 0.045), 0.004)
    # What lights the rank, and the way under it.
    for x in (4.2, 6.9, 11.1):
        under(p, at(x, WALK - 0.020, HALF - IN - 0.78), x != 11.1)
    p.pipe("mill_pipe", [Vector((x0 + 0.1, WALK - 0.055, HALF - IN - 0.62)), Vector((x1 - 0.1, WALK - 0.055, HALF - IN - 0.62))], 0.014, None, 6)
    for s in (0, 1):
        p.box("yard_grey", at((x0 + 0.08, x1 - 0.10)[s], WALK - 0.06, HALF - IN - 0.62), (0.16, 0.09, 0.12), 0.006)
    mark(p, at(-0.6, WALK - 0.06, z1 + 0.012, 180), "walkload", 0.085)
    return p.done()


def channel(p, a, b, side, y=WALK - 0.012, high=0.12, wide=0.055, mat=POST):
    """Rolled channel lying on its edge from a to b in plan, its back towards `side`."""
    a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
    way = (b - a).normalized()
    n = Vector((way.z, 0, -way.x)) * side
    prof = [(0, 0), (0, -high), (-wide, -high), (-wide, -high + 0.008), (-0.007, -high + 0.012), (-0.007, -0.012), (-wide, -0.008), (-wide, 0)]
    skin(p, mat, [[c + n * u + Vector((0, y + v, 0)) for u, v in prof] for c in (a, b)])


def under(p, w, lit):
    """A lamp under the walk: a flat box with a grid over its glass."""
    p.box("yard_grey", w @ at(0, -0.045, 0), (0.62, 0.075, 0.20), 0.010)
    p.box("strip" if lit else "yard_iron", w @ at(0, -0.0845, 0), (0.54, 0.006, 0.13), 0.0)
    for x in (-0.18, 0.0, 0.18):
        p.box("steel", w @ at(x, -0.094, 0), (0.008, 0.010, 0.19), 0)
    for z in (-0.085, 0.085):
        p.box("steel", w @ at(0, -0.094, z), (0.60, 0.012, 0.012), 0)


LEANS = [(-1.62, 1.6, 0), (-1.21, -0.9, 0), (-0.80, 0.4, 1), (-0.02, -2.6, 2), (0.42, 0.7, 0), (0.86, 1.4, 3)]  # where each trough of the rank stands, how far out of true, and what is the matter with it


def rank():
    """Under the walk: spare troughs on end, a hundred heats in each before its face is all fine cracks, and then it goes in the pot as metal."""
    p = Raw("CastRank")
    w = side_of(1, (RIBS[3] + RIBS[4]) / 2)
    prof = [(-0.150, 0.0), (0.150, 0.0), (0.158, 0.02), (0.166, 0.235), (0.170, 0.265), (0.116, 0.265), (0.093, 0.058), (0.080, 0.050), (-0.080, 0.050), (-0.093, 0.058), (-0.116, 0.265), (-0.170, 0.265), (-0.166, 0.235), (-0.158, 0.02)]
    p.box(FRAME, w @ at(-0.38, 0.045, 0.52), (3.1, 0.09, 0.16), 0.006), p.box(FRAME, w @ at(-0.38, 0.045, 0.30), (3.1, 0.09, 0.12), 0.006)
    for x, tilt, what in LEANS:
        q = w @ at(x, 0.09, 0.40, 0, -4.6, tilt)
        long = 3.04
        skin(p, CAST, [[q @ Vector((u, y, v)) for u, v in prof] for y in (0.0, long * 0.33, long * 0.66, long)])
        for y, up_ in ((0.0, 1), (long, -1)):
            p.box(CAST, q @ at(0, y + up_ * 0.024, 0.135), (0.30, 0.05, 0.215), 0.006)
        p.lathe(CAST, q @ at(0, long, 0.17), [(0.05, 0.0), (0.042, 0.08), (0.060, 0.085), (0.060, 0.11), (0, 0.11)], 12)
        if what == 1:  # cracked from end to end
            line = [(-0.02, 0.1), (0.03, 0.7), (-0.03, 1.1), (0.02, 1.7), (-0.02, 2.3), (0.03, 2.9)]
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                m = at((ax + bx) / 2, (ay + by) / 2, 0.0515, 0, 0, -math.degrees(math.atan2(bx - ax, by - ay)))
                p.box("shadow", q @ m, (0.012, math.dist((ax, ay), (bx, by)) + 0.01, 0.002), 0)
            mark(p, q @ at(0.0, 1.75, 0.054), "cross", 0.16)
        if what in (2, 0):
            k = abs(int(tilt * 10)) % 4  # up along it, that is as wide as a hand
            mark(p, q @ at(0.0, 0.72 + 0.2 * tilt, 0.053), f"cast{1 + k}" if k else "tally2", 0.105, 90)
        if what == 3:  # a skin of the last bar in it still
            p.box(SPILL, q @ at(0.01, 1.2, 0.056, 0, 0, 0.6), (0.13, 1.5, 0.010), 0.002)
    # A chain would let them shift: a flat bar goes across all six, drawn back to the frames by a rod at either end and one between.
    y, z = 2.38, 0.516
    p.box("steel", w @ at(-0.38, y, z + 0.007), (3.24, 0.070, 0.012), 0.003)
    for x in (-1.994, 1.234):  # bent back to the wall at both ends, and a foot on each
        p.box("steel", w @ at(x, y, z / 2 + 0.004), (0.012, 0.070, z - 0.004), 0.002)
        p.box("steel", w @ at(x + math.copysign(0.062, x), y, 0.020), (0.13, 0.070, 0.012), 0.002), p.box(FRAME, w @ at(x + math.copysign(0.062, x), y, 0.0075), (0.16, 0.100, 0.015), 0.002), nut(p, w @ at(x + math.copysign(0.080, x), y, 0.026, 0, FACE), 0.016)
    for x in (-1.93, -0.41, 1.17):
        p.tube("steel", w @ Vector((x, y, -0.01)), w @ Vector((x, y, z + 0.045)), 0.010, 8), nut(p, w @ at(x, y, z + 0.013, 0, FACE), 0.018), p.box("steel", w @ at(x, y, 0.006), (0.13, 0.13, 0.012), 0.003)
    return p.done()


def spare():
    """In the bay by the bins, on edge and leaning: slips somebody had beaten flat and rubbed clean, with a strap round them. And the mallet."""
    p, w = Raw("CastSpare"), side_of(-1, (RIBS[4] + RIBS[5]) / 2)
    for k in range(6):
        slip(p, w @ at(-1.30 + 0.02 * (k % 3), 2.80, 0.055 + 0.028 * k, 0, -5.0 - 0.5 * k), 1200 + k, (SLIP, LATE, SLIP, NEW, NEW, NEW)[k], 1.0, 2.75, 0.0, 0, 0.0, (1, 1), (f"n{GIVEN.pop() if GIVEN else 5}",) if k == 5 else None, 0.02, 1.0 if k == 5 else 0.5)
    p.box("cs_wood", w @ at(-1.30, 0.03, 0.36), (1.3, 0.06, 0.10), 0.006)
    q = w @ at(0.10, 0.0, 0.10, 0, -7, -6)
    p.tube("cs_wood", q @ Vector((0, 0.10, 0)), q @ Vector((0, 0.92, 0)), 0.017, 8), p.lathe("rubber", q @ at(0, 0.10, 0, 0, 0, 90), [(0, -0.10), (0.052, -0.10), (0.056, 0.0), (0.052, 0.10), (0, 0.10)], 12)
    return p.done()


FLOOD = ((5.2, 6.42, 9.62), (OUT + 0.3, 0.4, -0.4))  # where the lamp on the walk's rail is, and what it was turned on


def flood():
    """On the walk's rail, in a yoke, turned down on the pot by whoever looked in last: a big lamp with two leaves to keep it out of their eyes."""
    p = Raw("CastFlood")
    a, b = Vector(FLOOD[0]), Vector(FLOOD[1])
    way = (b - a).normalized()
    yaw, pitch = math.degrees(math.atan2(way.x, way.z)), -math.degrees(math.asin(way.y))
    w = at(*a, yaw, pitch)  # +z is the way it shines
    p.lathe("cast_dark", w @ at(0, 0, 0, 0, FACE), [(0, -0.30), (0.10, -0.30), (0.13, -0.26), (0.20, -0.02), (0.215, 0.0), (0.215, 0.03), (0.195, 0.03), (0.185, -0.01), (0, -0.02)], 24)
    for k in range(5):
        p.lathe("cast_dark", w @ at(0, 0, -0.24 + k * 0.035, 0, FACE), [(0.10, -0.004), (0.185, -0.004), (0.185, 0.004), (0.10, 0.004)], 20)
    p.lathe("strip", w @ at(0, 0, 0.004, 0, FACE), [(0, 0.004), (0.180, 0.004), (0.180, -0.004), (0, -0.004)], 24)
    for s in (-1, 1):
        g = w @ at(0, s * 0.205, 0.03, 0, s * 32)
        p.box("cs_frame", g @ at(0, 0, 0.13), (0.34, 0.004, 0.26), 0.001)
        p.box("steel", w @ at(s * 0.24, 0, -0.08), (0.012, 0.07, 0.30), 0.003), nut(p, w @ at(s * 0.248, 0, -0.06, 0, 0, -90 * s), 0.024)
    p.box("steel", w @ at(0, 0, -0.34), (0.50, 0.07, 0.012), 0.003)
    foot = w @ Vector((0, 0, -0.35))
    p.box("steel", at(foot.x, foot.y, foot.z), (0.06, 0.06, 0.06), 0.006)
    p.tube("steel", foot, (foot.x, WALK + 1.09, HALF - IN - WIDE + 0.02), 0.018, 8), p.box("steel", at(foot.x, WALK + 1.08, HALF - IN - WIDE + 0.02), (0.10, 0.09, 0.09), 0.006)
    p.pipe("cable", [w @ Vector((0.05, -0.10, -0.28)), w @ Vector((0.08, -0.30, -0.42)), Vector((foot.x + 0.14, WALK + 0.62, HALF - IN - WIDE + 0.06)), Vector((foot.x + 0.16, WALK + 0.03, HALF - IN - WIDE + 0.12)), Vector((foot.x + 0.3, WALK + 0.016, HALF - IN - 0.12))], 0.010, 0.10, 6)
    p.box("yard_grey", at(foot.x + 0.3, WALK + 0.066, HALF - IN - 0.08), (0.20, 0.12, 0.10), 0.006)
    return p.done()


# --- where it all stands ------------------------------------------------------------------------------------------------------------

def stands():
    out = {}
    for s, side in ((-1, "Port"), (1, "Star")):
        for k in range(6):
            out[f"Cast{side}{k}"] = [((RIBS[k] + RIBS[k + 1]) / 2, 0.0, s * (HALF - IN), 0 if s < 0 else 180)]
    for n in ["CastBack", "CastAhead", "CastHood"] + PAGES["ground"][1] + PAGES["aloft"][1]:
        out[n] = [(0.0, 0.0, 0.0, 0)]
    return out


def eyes_of(ob):
    here = [Vector((x, -z, h)) for x in (-12.6, -9.6, -6.5, -3.5, -0.8, 2.35, 5.6, 8.5, 11.5, 14.5, 18.0) for z in (-9.4, -7.0, -3.5, 0.0, 3.5, 7.0, 9.2) for h in (0.5, 1.7, 3.6, 7.0)]
    over = [Vector((OUT + x, -z, h)) for x in (-1.1, 0, 1.1) for z in (-1.1, 0, 1.1) for h in (6.0, 9.0, 11.0, 13.0, 17.0)]
    return here + over


def build():
    for s, k in WALLS:
        bay(s, k)
    back(), deck(), tray(), flue(), walk(), rank(), spare(), flood(), before(), hood()


def copies(made, places):
    """Set pieces down only to stand in the way of light: nobody will see them, for they belong to another set."""
    from shapes import TO_BLENDER as put
    for name in made:
        ob = bpy.data.objects[name]
        for k, place in enumerate(places.get(name, [])):
            o = bpy.data.objects.new(f"{name}Copy{k}", ob.data)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = put @ at(*place) @ put.inverted()
        bpy.data.objects.remove(ob)


def ghosts():
    """What stood there while the pot was hot and does so no more. bloom.py lets it throw its shadow; the name keeps it out of everything else."""
    p, w = Raw("GhostCopyHigh"), side_of(-1, (RIBS[4] + RIBS[5]) / 2)
    for x, y, a, b in ((1.3, 4.35, 0.62, 0.86), (1.3, 3.70, 0.05, 0.6)):  # a box and what fed it
        p.box(FRAME, w @ at(x, y, 0.16), (a, b, 0.24), 0)
    w = side_of(1, (RIBS[0] + RIBS[1]) / 2)
    p.tube(FRAME, w @ Vector((-2.2, 4.6, 0.10)), w @ Vector((2.2, 4.6, 0.10)), 0.055, 10)  # a pipe
    for x in (-1.5, 0.0, 1.5):
        p.box(FRAME, w @ at(x, 4.6, 0.06), (0.05, 0.22, 0.12), 0)
    w = side_of(1, (RIBS[1] + RIBS[2]) / 2)
    for k in range(9):  # a ladder that leant there
        p.tube(FRAME, w @ Vector((0.75, 3.2 + k * 0.28, 0.30 - k * 0.02)), w @ Vector((1.15, 3.2 + k * 0.28, 0.30 - k * 0.02)), 0.014, 6)
    for x in (0.75, 1.15):
        p.tube(FRAME, w @ Vector((x, 0.0, 0.52)), w @ Vector((x, 5.7, 0.13)), 0.024, 6)
    return p.done()


def main(out):
    start()
    marks_of("melt"), marks_of("casting")
    build()
    theirs = {"PourRibA": lambda: melt.rib("PourRibA", 0), "PourRibB": lambda: melt.rib("PourRibB", 1), "PourBeam": melt.roof_beam, "PourRound": melt.round_hole, "PourPipes": melt.pipes, "PourRail": melt.rail, "PourOdds": melt.odds, "PourLeads": melt.leads,
              "PourWinch": melt.winch, "PourRoofA": lambda: melt.roof("PourRoofA", 0), "PourRoofB": lambda: melt.roof("PourRoofB", 1), "PourSkimmer": melt.skimmer, "PourBasket": melt.basket, "PourBarsA": lambda: melt.bars("PourBarsA", 0), "PourBarsB": lambda: melt.bars("PourBarsB", 1), "PourPit": melt.pit, "PourPot": melt.pot, "PourSight": melt.sight, "PourStand": melt.stand,
              "PourBanks": melt.banks, "PourAhead": melt.ahead}
    for make in theirs.values():
        make()
    places = stands()
    finish(out, places, (), PAGES, [], {}, eyes_of, ("shadow",))
    copies(theirs, {**melt.stands(), "PourPot": [melt.MOVED["PourPot"]]} if "PourPot" in melt.MOVED else melt.stands())
    ghosts()
    bpy.ops.wm.save_as_mainfile(filepath=out)
    into = Path(__file__).resolve().parents[2] / "assets/models/casting"
    into.mkdir(parents=True, exist_ok=True)
    (into / "stands.json").write_text(json.dumps(places))
    print("wrote", into / "stands.json", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
