"""The homes at Long Tom, drawn anew with skins of their own: what is seen of the rooms homes.py laid out. What is walked on, bumped into and
climbed is still homes.py's, piece for piece; every place a hand goes is where it was.

blender --background --factory-startup --python tools/blender/berths.py -- <work.blend>
Drawn as the homes stand: the deck at y 0, the still point over x 0, z 0. Light comes from the homes' air (tools/build_dressed.sh homes light).

Who lived here, and what that did to the place.
  The people who built a refinery built it, out of what a refinery has: the lining is enamelled steel, like a stove or a hospital wall, cream above
  and green below, pressed in pans and held by buttons cast in the yard. No two joints are as far apart, because the frames behind are the ship's
  and not the lining's. Enamel does not fade. It chips, and where it has chipped the dark coat it was fired on shows. What hands use is cast metal,
  left bare, and is bright only where they used it.
  Sixty people had forty beds. Twenty beds were slept in twice a day, by one who worked days and one who worked nights: the second name is on tape.
  They left with two boats and a list of what to take, so what is here is what nobody could carry, or what somebody chose to leave.
  The droid of the house has made the beds every day since. The beds are all alike, drawn tight by the same hand; everything round them is not.
  Whoever had the bed by the paint pot was painting the end wall: a lake, as far as it got.
  Nobody died here. They tidied up, and left the lamp on.
"""
import functools
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import fit  # noqa: E402
from fit import Raw, mark, nut, quilt  # noqa: E402
from homes import HALF, P1, P2, P3, PANE, STAIR, WELL, WELLS, X0, X1  # noqa: E402
from parts import FACE, bezel, curve, flex, loft, moved, pierced, rounded, shell, skin, up  # noqa: E402
from landing import finish  # noqa: E402
from shapes import TO_BLENDER, at, start  # noqa: E402

AIR = ""  # no light of its own
# Where the old lining stands, and so how far in anything here may come. Behind the long walls there is a hand's breadth and no more.
SIDE, WEST, EAST, THICK = 7.45, -14.95, 17.35, 0.18
SKIRT, DADO, CAP, FRIEZE, TOP = 0.10, 0.96, 1.02, 2.56, 2.97
BEAM, DECKHEAD = 3.02, 3.22  # the underside of the beams, and what they carry
ROWS = ((-6.95, 0.0), (-3.2, 0.0), (3.2, 180.0), (6.95, 180.0))  # as in mill/mill_homes.gd, with FIRST and EVERY
FIRST, EVERY, IN_ROW = -4.80, 2.18, 5
NAMES = re.findall(r'"([A-Z]+)"', re.search(r"const NAMES[^=]*= \[(.*?)\]", (Path(__file__).resolve().parents[2] / "mill/mill_homes.gd").read_text(encoding="utf8")).group(1))
TABLES = (-4.7, 4.7)

# Every wall by its own frame: x along it, y up, z out into the room.
NORTH, SOUTH = at(0, 0, -SIDE), at(0, 0, SIDE, 180)  # along them x is the room's own, and the other way about
END, LAST = at(WEST, 0, 0, 90), at(EAST, 0, 0, -90)  # along them x is -z, and z


def face(wall, way):
    """One face of a wall across: way 1 looks toward +x, and its x is the room's -z; way -1 looks toward -x, and its x is z."""
    return at(wall + way * THICK, 0, 0, 90 * way)


# --- the lining --------------------------------------------------------------------------------------------------------------------------------

def button(p, w, x, y, z=0.0, r=0.0105, mat="tom_cast"):
    """What holds a pan: a screw with a low flat head and a socket in it, so that no sleeve was caught on one."""
    r *= 0.86
    p.lathe(mat, w @ at(x, y, z, 0, FACE), [(r, 0.0), (r, 0.0020), (r * 0.86, 0.0030), (r * 0.42, 0.0030), (r * 0.36, 0.0006), (0, 0.0006)], 10)


def faceplate(p, mat, where, sections, n=3):
    """What parts.loft draws, but for its back, that lies on a wall: a room's lining is as much again behind, and nobody is ever there to see it."""
    slot, inside = p._slot(mat), where @ Vector((0, 0, -0.5))
    rings = [[p.bm.verts.new(where @ Vector((x, y, s[3]))) for x, y in rounded(s[0], s[1], s[2], n)] for s in sections]
    faces = [p.bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k])) for a, b in zip(rings, rings[1:]) for k in range(len(a))] + [p.bm.faces.new(rings[-1])]
    for f in faces:
        f.material_index, f.smooth = slot, True
        c = f.calc_center_median()
        p.inward.append((f, c * 2 - inside))


def small(p):
    """What is only there to be black in a crack needs no room on the page: it is laid down a fiftieth of its size."""
    if "shadow" in p.mats:
        k = p.mats.index("shadow")
        for f in p.bm.faces:
            if f.material_index == k and f.calc_area() > 0.05:
                f.normal_update()
                a, b = [i for i in range(3) if i != max(range(3), key=lambda i: abs(f.normal[i]))]
                p.lay(f, [(l.vert.co[a] / 50, l.vert.co[b] / 50) for l in f.loops])


def pan(p, w, x0, x1, y0, y1, mat, q, z=0.0, t=0.013, gap=0.003, holds=True, c=0.012):
    """Sheet steel with its edge turned back, dipped and fired. It never lies quite flat."""
    a, b, belly = x1 - x0 - gap * 2, y1 - y0 - gap * 2, q.uniform(-1, 1) * 0.0024
    d = min(a, b)
    faceplate(p, mat, w @ at((x0 + x1) / 2, (y0 + y1) / 2, z - t), [(a, b, c, 0.0), (a, b, c, t - 0.005), (a - 0.003, b - 0.003, c, t - 0.0016), (a - 0.010, b - 0.010, c * 0.8, t),
         (a - d * 0.5, b - d * 0.5, c, t + belly * 0.7), (a - d * 0.86, b - d * 0.86, c * 0.5, t + belly)])
    if holds:
        nx, ny, i = max(1, round((a - 0.07) / 0.66)), max(1, round((b - 0.07) / 0.76)), 0.034
        for j in range(nx + 1):
            for k in range(ny + 1):
                if j in (0, nx) or k in (0, ny):
                    button(p, w, x0 + i + (x1 - x0 - i * 2) * j / nx, y0 + i + (y1 - y0 - i * 2) * k / ny, z - 0.0004)


def strip(p, w, x, y0, y1, z=0.0):
    """A cover over a joint, and its own buttons."""
    p.box("tom_cast", w @ at(x, (y0 + y1) / 2, z + 0.0026), (0.032, y1 - y0, 0.0052), 0.0012)
    n = max(1, round((y1 - y0) / 0.52))
    for k in range(n + 1):
        button(p, w, x, y0 + 0.05 + (y1 - y0 - 0.10) * k / n, z + 0.005, 0.0085)


def bead(p, w, x, y0, y1, q):
    """Where no cover lies over a joint it was filled, by thumb. It has gone the colour of old teeth and shrunk, and in two or three places it has let go."""
    gone = sorted((q.uniform(y0 + 0.06, y1 - 0.06), q.choice((0.03, 0.05, 0.09, 0.16))) for _ in range(q.choice((2, 3)) if y1 - y0 > 0.9 else 1))
    a = y0 + 0.004
    for y, long in [*gone, (y1 - 0.004, 0.0)]:
        if y - a > 0.03:
            p.box("tom_bead", w @ at(x + q.uniform(-0.0006, 0.0006), (a + y) / 2, 0.0002, 0, 0, q.uniform(-0.05, 0.05)), (q.uniform(0.0085, 0.0115), y - a, 0.0032), 0.0012)
        a = max(a, y + long)


def rib(p, w, x, y0=0.0, y1=TOP, wide=0.088, out=0.028):
    """Where a frame of the ship comes through: the casting that covers it, from the deck to the deckhead."""
    loft(p, "tom_paint", w @ up(x, y0, -0.002), [(wide + 0.030, 0.060, 0.010, 0.0), (wide + 0.030, 0.060, 0.010, 0.030), (wide, out * 2, 0.012, 0.075), (wide, out * 2, 0.012, y1 - y0 - 0.075),
         (wide + 0.030, 0.060, 0.010, y1 - y0 - 0.030), (wide + 0.030, 0.060, 0.010, y1 - y0)], n=3)
    for y in (0.22, 0.86, 1.52, 2.18, 2.80):
        if y0 < y < y1:
            button(p, w, x, y, out - 0.002)


def skirting(p, w, x0, x1):
    """The floor turned up at the wall, so that there is no corner to clean."""
    line = [(0.003, SKIRT), (0.007, SKIRT - 0.004), (0.007, 0.050), (0.012, 0.028), (0.024, 0.012), (0.048, 0.0022), (0.050, -0.006), (-0.004, -0.006), (-0.004, SKIRT)]
    skin(p, "tom_lino", [[w @ Vector((x, y, z)) for z, y in line] for x in (x0, x1)])


def behind(p, w, x0, x1, y0, y1, q, z=-0.062):
    """What is behind a pan that somebody took down and did not put back: wadding under straps, and whatever they were after."""
    a, b = x1 - x0, y1 - y0
    p.box("lagging", w @ at((x0 + x1) / 2, (y0 + y1) / 2, z + 0.008), (a, b, 0.012), 0)
    for k in range(1, max(2, round(b / 0.42))):
        p.box("strap", w @ at((x0 + x1) / 2, y0 + b * k / max(2, round(b / 0.42)), z + 0.0155), (a, 0.032, 0.003), 0.0008)
    for k in range(3):
        x = x0 + a * (0.22 + 0.09 * k)
        p.tube(("cable", "steel", "cable_pale")[k], w @ Vector((x, y0 - 0.02, z + 0.026)), w @ Vector((x, y1 + 0.02, z + 0.026)), (0.008, 0.011, 0.006)[k], 8)
        for y in (y0 + b * 0.3, y0 + b * 0.75):
            p.box("steel", w @ at(x, y, z + 0.030), (0.030, 0.014, 0.017), 0.002)
    for x in (x0 + 0.034, x1 - 0.034):
        for y in (y0 + 0.034, y1 - 0.034):
            p.lathe("steel", w @ at(x, y, z + 0.010, 0, FACE), [(0.0045, 0), (0.0045, 0.050), (0, 0.051)], 6)


def wall(p, w, stops, seed, ribs=(), odd=None, frieze=TOP, dado="tom_green", number=None, bare=()):
    """One wall. `stops`: where its joints are. `ribs`: which of them (by number) have a frame of the ship behind. `odd`: by pan, what became of it: a
    height below which there is something else instead, "gone" (its upper pan is down), "low" (its lower one is), or the paint of what it was mended with.
    `bare`: from where to where no strip lies over a joint."""
    q, thumb, odd = random.Random(seed), random.Random(seed + 500), odd or {}
    x0, x1 = stops[0], stops[-1]
    p.box("shadow", w @ at((x0 + x1) / 2, frieze / 2 + 0.02, -0.069), (x1 - x0 + 0.04, frieze + 0.04, 0.010), 0)
    spans = []  # where the foot of the wall is not somebody else's
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        how, low = odd.get(k), 0.0
        if isinstance(how, float):
            low = how
        else:
            spans.append((a, b))
        lift = 0.0
        for y0, y1, mat, what in ((SKIRT, DADO, dado, "low"), (CAP, FRIEZE, "tom_enamel", "gone"), (FRIEZE, frieze, "tom_enamel", "")):
            y0 = max(y0, low)
            if y1 - y0 < 0.06:
                continue
            if how == what and what:
                behind(p, w, a, b, y0, y1, q)
            elif isinstance(how, str) and how not in ("gone", "low") and what == "gone":
                pan(p, w, a - 0.012, b + 0.012, y0 - 0.004, y1 + 0.008, how, q, 0.007, 0.004, c=0.004)
            else:
                pan(p, w, a, b, y0, y1, mat, q, lift)
    # A flat casting along the top of the green, that a chair back or a hip meets first.
    runs = []
    for a, b in spans:
        if runs and abs(runs[-1][1] - a) < 1e-6:
            runs[-1][1] = b
        else:
            runs.append([a, b])
    for a, b in runs:
        skirting(p, w, a, b)
        loft(p, "tom_cast", w @ at(a, (DADO + CAP) / 2, 0, 90), [(0.022, 0.058, 0.005, 0.0), (0.022, 0.058, 0.005, b - a)], n=2)
        n = max(1, round((b - a) / 0.55))
        for k in range(n):
            button(p, w, a + (b - a) * (k + 0.5) / n, (DADO + CAP) / 2, 0.0105, 0.008)
    for k, x in enumerate(stops):
        beside = [odd.get(j) for j in (k - 1, k) if 0 <= j < len(stops) - 1]
        low = max([0.0] + [h for h in beside if isinstance(h, float)])
        if k in ribs:
            rib(p, w, x, 0.0 if low == 0.0 else low, frieze)
        elif 0 < k < len(stops) - 1 and "gone" not in beside and (k + seed) % 2 == 0 and not (bare and bare[0] < x < bare[1]):
            strip(p, w, x, max(CAP + 0.004, low + 0.01), frieze - 0.01)
            if low == 0.0 and "low" not in beside:
                strip(p, w, x, SKIRT + 0.01, DADO - 0.004)
            elif low > CAP and None in beside:  # what stands on the other side of it had no strip to give
                bead(p, w, x, CAP, low, thumb), bead(p, w, x, SKIRT, DADO, thumb)
        elif 0 < k < len(stops) - 1 and not {"gone", "low"} & {h for h in beside if isinstance(h, str)} and not (bare and bare[0] < x < bare[1]):
            bead(p, w, x, max(CAP, low), FRIEZE, thumb)
            if low == 0.0:
                bead(p, w, x, SKIRT, DADO, thumb)
    if number:
        for k, (a, b) in enumerate(zip(stops, stops[1:])):
            if (k * 7 + number) % 4 == 0:
                mark(p, w @ at(a + 0.13, FRIEZE + 0.055, 0.004), f"p{(number + k) % 24 + 1}", 0.045)


def corner(p, x, z, sx, sz, high=DECKHEAD, r=0.075):
    """Two walls meet in a cove, for the same reason as the floor does. `sx`, `sz`: which way the room lies."""
    line = [(-0.02, -0.02), (r + 0.004, -0.02), (r + 0.004, 0.0035)] + [(r - r * math.sin(t * math.pi / 12), r - r * math.cos(t * math.pi / 12)) for t in range(1, 6)] + [(0.0035, r + 0.004), (-0.02, r + 0.004)]
    for y0, y1, mat in ((0.0, SKIRT, "tom_lino"), (SKIRT, (DADO + CAP) / 2, "tom_green"), ((DADO + CAP) / 2, high, "tom_enamel")):
        skin(p, mat, [[Vector((x + a * sx, y, z + b * sz)) for a, b in line] for y in (y0, y1)])


LEG = (0.577, 0.083)  # a leg of the house comes up in each outer corner: how thick its well is, and how far past both walls the middle of it stands


def leg(p, x, z, sx, sz):
    """A corner of the ship's own: the well of a leg stands in it from deck to deckhead, and the lining goes round that as it goes along a wall."""
    r, back = LEG
    r += 0.012
    c, a0 = Vector((x - sx * back, 0, z - sz * back)), math.asin(back / r)
    def ring(more):
        arc = [a0 - 0.06 + (math.pi / 2 - 2 * a0 + 0.12) * k / 16 for k in range(17)]
        return [(c.x + sx * (r + more) * math.cos(a), c.z + sz * (r + more) * math.sin(a)) for a in arc] + [(c.x, c.z)]
    for mat, line in (("tom_lino", [(0.0, 0.010), (SKIRT, 0.004)]), ("tom_green", [(SKIRT + 0.001, 0.0), (DADO, 0.0)]), ("tom_cast", [(DADO + 0.001, 0.0), (DADO + 0.001, 0.010), (CAP - 0.001, 0.010), (CAP - 0.001, 0.0)]),
                      ("tom_enamel", [(CAP, 0.0), (FRIEZE - 0.003, 0.0)]), ("shadow", [(FRIEZE - 0.003, -0.004), (FRIEZE + 0.003, -0.004)]), ("tom_enamel", [(FRIEZE + 0.003, 0.0), (DECKHEAD, 0.0)])):
        skin(p, mat, [[Vector((a, y, b)) for a, b in ring(more)] for y, more in line])
    for a in (a0 + 0.10, math.pi / 4, math.pi / 2 - a0 - 0.10):
        w = at(c.x + sx * r * math.cos(a), 0, c.z + sz * r * math.sin(a), math.degrees(math.atan2(sx * math.cos(a), sz * math.sin(a))))
        for y in (SKIRT + 0.036, DADO - 0.036, CAP + 0.036, 1.80, FRIEZE - 0.036, FRIEZE + 0.036):
            button(p, w, 0, y, 0.0)


def rail(p, w, x0, x1, y=1.075, out=0.042, every=0.95):
    """Something to walk along the wall by, in the dark or on a bad day: flat to the palm, let back into the wall at either end."""
    r = [(0.0185 * math.cos(t * math.tau / 12), 0.0125 * math.sin(t * math.tau / 12)) for t in range(12)]
    skin(p, "tom_cast", [[w @ Vector((x, y + a, z + b)) for a, b in r] for x, z in ((x0, -0.006), (x0 + 0.030, out * 0.75), (x0 + 0.075, out), (x1 - 0.075, out), (x1 - 0.030, out * 0.75), (x1, -0.006))])
    n = max(1, round((x1 - x0) / every))
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        loft(p, "tom_cast", w @ at(x, y - 0.004, 0), [(0.046, 0.070, 0.016, 0.0), (0.046, 0.070, 0.016, 0.005), (0.018, 0.024, 0.008, 0.013), (0.016, 0.020, 0.007, out - 0.008)], n=3)


def portal(p, x, gap, tall, seal=True):
    """The frame of a way through a wall: cast in one, the wall's lining tucked in under its lip, a rubber round the inside where a door shut on it."""
    c, half, n = 0.30, gap / 2, 7
    path = [((half, -0.01), (1, 0)), ((half, tall * 0.5), (1, 0))] + [((half - c + c * math.cos(math.pi / 2 * k / n), tall - c + c * math.sin(math.pi / 2 * k / n)), (math.cos(math.pi / 2 * k / n), math.sin(math.pi / 2 * k / n))) for k in range(n + 1)]
    path += [((-a, b), (-u, v)) for (a, b), (u, v) in reversed(path)]
    line = [(0.006, -0.196), (0.012, -0.216), (0.030, -0.226), (0.120, -0.226), (0.145, -0.214), (0.150, -0.180), (0.150, 0.180), (0.145, 0.214), (0.120, 0.226), (0.030, 0.226), (0.012, 0.216), (0.006, 0.196)]
    w = at(x, 0, 0, 90)
    skin(p, "tom_paint", [[w @ Vector((a + u * o, b + v * o, z)) for o, z in line] for (a, b), (u, v) in path])
    if seal:
        skin(p, "rubber", [[w @ Vector((a + u * o, b + v * o, z)) for o, z in ((0.008, -0.030), (-0.006, -0.022), (-0.011, 0.0), (-0.006, 0.022), (0.008, 0.030))] for (a, b), (u, v) in path])
    for (a, b), (u, v) in path[2:-2:2] + [((s * half, y), (s, 0)) for s in (-1, 1) for y in (0.35, 0.95, 1.55)]:
        for z in (-0.226, 0.226):
            button(p, w @ at(0, 0, 0, 0 if z > 0 else 180), (a + u * 0.075) * (1 if z > 0 else -1), b + v * 0.075, abs(z) - 0.001, 0.012)
    r = c + 0.10
    for s in (-1, 1):  # the corners it leaves, plated over
        for z in (-0.190, 0.190):
            arc = [(s * (half - c + r * math.sin(math.pi / 2 * k / n)), tall - c + r * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
            pierced(p, "tom_paint", w @ at(0, 0, z), [(s * (half + 0.16), tall - c), (s * (half + 0.16), tall + 0.16), (s * (half - c), tall + 0.16), *arc], [], 0.012, 0)
    # What feet go over.
    loft(p, "tom_cast", up(x, -0.004, 0), [(0.44, gap + 0.004, 0.02, 0.0), (0.44, gap + 0.004, 0.02, 0.010), (0.40, gap + 0.004, 0.02, 0.0125)], n=2)
    for k in range(9):
        p.box("shadow", at(x + (k - 4) * 0.042, 0.0086, 0), (0.007, 0.0006, gap - 0.10), 0)


def louvre(p, w, x, y, wide, high, z=0.0, n=5):
    """Slats that a hand can shut, let into a pan."""
    p.box("shadow", w @ at(x, y, z + 0.0012), (wide - 0.012, high - 0.012, 0.0012), 0)
    bezel(p, "tom_cast", w @ at(x, y, z), (wide, high, 0.010), (wide - 0.036, high - 0.036, 0.004), 0.009, 0.003, n=2)
    for k in range(n):
        p.box("tom_cast", w @ at(x, y + ((k + 0.5) / n - 0.5) * (high - 0.036), z + 0.0055, 0, 38), (wide - 0.036, (high - 0.036) / n * 1.05, 0.0014), 0)


def outlet(p, w, x, y, z=0.0, wire=None, seed=0):
    """Where a thing was plugged in: a cast box, a round lid on a spring hinge. `wire`: how far down something still hangs from it."""
    loft(p, "tom_cast", w @ at(x, y, z), [(0.086, 0.110, 0.014, 0.0), (0.086, 0.110, 0.014, 0.024), (0.078, 0.102, 0.012, 0.030)], n=3)
    p.lathe("cast_dark", w @ at(x, y + 0.004, z + 0.030, 0, FACE), [(0.027, 0), (0.027, 0.005), (0.023, 0.007), (0, 0.007)], 16)
    p.lathe("steel", w @ at(x, y + 0.036, z + 0.036, 0, 0, 90), [(0, -0.018), (0.0035, -0.018), (0.0035, 0.018), (0, 0.018)], 7)
    for s in (-1, 1):
        button(p, w, x + s * 0.031, y - 0.043, z + 0.029, 0.005)
    p.tube("steel", w @ Vector((x, y + 0.050, z + 0.013)), w @ Vector((x, DECKHEAD + 0.01, z + 0.013)), 0.0085, 8)
    p.lathe("tom_cast", w @ at(x, DECKHEAD - 0.018, z + 0.013), [(0.0085, 0.0), (0.019, 0.004), (0.019, 0.020)], 12)
    for v in (0.45, 0.95, 1.42, 1.90, 2.30):
        if y + v < DECKHEAD - 0.10:
            p.box("steel", w @ at(x, y + v, z + 0.012), (0.036, 0.012, 0.022), 0.002)


# --- overhead ----------------------------------------------------------------------------------------------------------------------------------

DUCTS = (-5.07, 5.07)
WATER = ((-2.36, 0.024, "tom_white", "cold"), (-2.52, 0.036, "lagging", "hot"), (2.30, 0.019, "tom_cast", ""), (2.52, 0.012, "steel", ""), (2.58, 0.012, "steel", ""), (2.64, 0.012, "steel", ""))
HANGS = 3.115  # how high they all go


def over_frame(x=0.0, y=DECKHEAD):
    return at(x, y, 0, 0, 90)  # looks down; its x is the room's and its y the room's z


def collars(p, w, way, z0=-HALF, z1=HALF):
    """The pale plates the small pipes go through, one for the fire's and one for the three that run together. `way`: which way along `w` the room's z is."""
    for z, wide in ((2.30, 0.100), (2.58, 0.215)):
        if z0 < z < z1:
            p.box("tom_enamel", w @ at(way * z, HANGS, 0.002), (wide, 0.092, 0.004), 0.0015)
            for v in (-1, 1):
                button(p, w, way * z + v * (wide / 2 - 0.012), HANGS - v * 0.034, 0.004, 0.007)


def beam(p, x, z0=-HALF + 0.02, z1=HALF - 0.02, mat="tom_paint"):
    """A beam of the deckhead, holes in it for all that goes past."""
    w = at(x, 0, 0, -90)  # its x is z
    cut = [moved(rounded(0.335, 0.150, 0.045, 4), z, HANGS) for z in DUCTS if z0 < z < z1]
    cut += [moved(rounded(r * 2 + 0.024, r * 2 + 0.024, r + 0.011, 4), z, HANGS) for z, r, _, _ in WATER if z0 < z < z1]
    cut += [moved(rounded(0.30, 0.10, 0.049, 4), z, HANGS + 0.01) for z in (-6.6, -4.0, -1.0, 1.0, 4.0, 6.6) if z0 + 0.2 < z < z1 - 0.2]
    pierced(p, mat, w, [(z0, BEAM + 0.006), (z1, BEAM + 0.006), (z1, DECKHEAD), (z0, DECKHEAD)], cut, 0.010, 0.002)
    for s in (-1, 1):  # and on both its faces a flange round each, for a pipe that goes into a hole in the dark looks cut
        collars(p, at(x + s * 0.005, 0, 0, 90 * s), -s, z0, z1)
        for z, r, _, _ in WATER:
            if z0 < z < z1:
                p.lathe("tom_cast", at(x + s * 0.005, HANGS, z, 0, 0, -90 * s), [(r + 0.020, -0.002), (r + 0.020, 0.007), (r + 0.006, 0.010), (r + 0.004, 0.020), (r, 0.021)], 16)
        for z in DUCTS:
            if z0 < z < z1:
                bezel(p, "tom_cast", at(x + s * 0.005, HANGS, z, 90 * s), (0.36, 0.180, 0.055), (0.302, 0.128, 0.037), 0.010, 0.003, n=4)
    loft(p, mat, w @ at(z0, BEAM + 0.006, 0, 90), [(0.130, 0.012, 0.004, 0.0), (0.130, 0.012, 0.004, z1 - z0)], n=2)


def ball(p, x, z, turn=0.0, lean=20.0):
    """A louvre one could turn on one's own face: a ball in a ring, under the trunk."""
    c = at(x, HANGS - 0.063, z, 0, 180)
    p.lathe("tom_cast", c, [(0.058, -0.004), (0.058, 0.006), (0.050, 0.012), (0.044, 0.012)], 18)
    b = at(x, HANGS - 0.060, z, turn, 180 + lean)
    p.lathe("tom_cast", b, [(0.046, 0.0), (0.043, 0.018), (0.034, 0.032), (0.024, 0.040), (0.021, 0.040), (0.017, 0.020), (0, 0.020)], 18)


def dead_lamp(p, x, z, along=True, cover=True):
    """The lamps they lived by: a white tray under the deckhead, frosted glass in a cast ring. None has burned for a hundred years."""
    w = over_frame(x, DECKHEAD) @ at(0, z, 0, 0, 0, 0 if along else 90)
    loft(p, "tom_white", w, [(0.98, 0.20, 0.03, 0.0), (0.98, 0.20, 0.03, 0.050), (0.94, 0.16, 0.03, 0.074)], n=3)
    if cover:
        bezel(p, "tom_cast", w @ at(0, 0, 0.070), (0.90, 0.135, 0.030), (0.852, 0.088, 0.024), 0.016, 0.004, n=3)
        loft(p, "strip_dead", w @ at(0, 0, 0.066), [(0.856, 0.092, 0.026, 0.0), (0.850, 0.086, 0.026, 0.014), (0.80, 0.05, 0.02, 0.022)], n=3)
    else:  # somebody had a tube out of it, for one that still burned. The cover hangs down by its one long edge, as it was let go of
        loft(p, "dull", w @ at(0, 0, 0.0735), [(0.87, 0.105, 0.026, 0.0), (0.87, 0.105, 0.026, 0.0012)], n=3)
        for s in (-1, 1):
            for v in (-0.026, 0.026):
                p.box("tom_white", w @ at(s * 0.405, v, 0.092), (0.018, 0.034, 0.036), 0.004)
                p.box("shadow", w @ at(s * 0.3955, v, 0.094), (0.0012, 0.016, 0.012), 0)
        p.tube("strip_dead", w @ Vector((-0.396, 0.026, 0.094)), w @ Vector((0.396, 0.026, 0.094)), 0.0125, 14)
        for s in (-1, 1):
            p.tube("steel", w @ Vector((s * 0.397, 0.026, 0.094)), w @ Vector((s * 0.366, 0.026, 0.094)), 0.0132, 14)
        p.pipe("cable", [w @ Vector(v) for v in ((-0.385, -0.026, 0.080), (-0.22, -0.034, 0.082), (0.10, -0.006, 0.080), (0.385, -0.026, 0.080))], 0.0028, 0.05, 6)
        c = w @ at(0, 0.082, 0.078, 0, 97) @ at(0, 0.0675, 0)
        bezel(p, "tom_cast", c, (0.90, 0.135, 0.030), (0.852, 0.088, 0.024), 0.016, 0.004, n=3)
        loft(p, "strip_dead", c @ at(0, 0, -0.004), [(0.80, 0.05, 0.02, -0.006), (0.856, 0.092, 0.026, 0.0), (0.850, 0.086, 0.026, 0.014), (0.80, 0.05, 0.02, 0.022)], n=3)
        for x in (-0.36, 0.36):
            p.box("steel", w @ at(x, 0.079, 0.076), (0.030, 0.014, 0.008), 0.001)


def head(p, x):
    """One head of the pipe that is there for a fire."""
    z, r = WATER[2][0], WATER[2][1]
    c = at(x, HANGS, z)
    p.lathe("tom_cast", at(x, HANGS, z, 0, 0, 90), [(r, -0.030), (r * 1.4, -0.028), (r * 1.4, 0.028), (r, 0.030)], 12)
    p.lathe("tom_cast", c, [(0.011, -0.018), (0.011, -0.052), (0.007, -0.056), (0.007, -0.074), (0.017, -0.078), (0.017, -0.081), (0, -0.081)], 10)


def runs(p, x0, x1, names, skip=()):
    """What goes the length of the homes over everybody's heads."""
    for z in DUCTS:
        loft(p, "tom_white", at(x0, HANGS, z, 90), [(0.30, 0.126, 0.036, 0.0), (0.30, 0.126, 0.036, x1 - x0)], n=4)
        n = max(1, round((x1 - x0) / 1.9))
        for k in range(1, n):
            x = x0 + (x1 - x0) * k / n
            loft(p, "tom_cast", at(x - 0.02, HANGS, z, 90), [(0.312, 0.138, 0.040, 0.0), (0.312, 0.138, 0.040, 0.040)], n=4)
    for z, r, mat, name in WATER:
        p.tube(mat, (x0, HANGS, z), (x1, HANGS, z), r, 12)
        if mat == "lagging":
            n = int((x1 - x0) / 0.9)
            for k in range(1, n):
                p.lathe("strap", at(x0 + (x1 - x0) * k / n, HANGS, z, 0, 0, 90), [(r, -0.012), (r + 0.002, -0.011), (r + 0.002, 0.011), (r, 0.012)], 12)
        if name and names:
            mark(p, over_frame(x0 + names, HANGS - r) @ at(0, z, 0.001, 0, 0, 180), name, min(0.045, r * 1.6))


def through(p, wall):
    """Where all that goes through a wall across, above its lining: plate, and a ring welded round each."""
    for way in (1, -1):
        w = face(wall, way)
        p.box("tom_paint", w @ at(0, (TOP + DECKHEAD) / 2, -0.012), (HALF * 2 - 0.04, DECKHEAD - TOP, 0.024), 0)
        for z in DUCTS:
            bezel(p, "tom_cast", w @ at(-way * z, HANGS, 0.0), (0.37, 0.196, 0.06), (0.302, 0.128, 0.037), 0.012, 0.003, n=4)
        collars(p, w, -way)
        for z, r, _, _ in WATER:
            p.lathe("tom_cast", w @ at(-way * z, HANGS, 0, 0, FACE), [(r + 0.018, 0), (r + 0.018, 0.008), (r + 0.004, 0.012), (r, 0.012)], 14)


def deckhead(p, x0, x1, beams, seed, soft=(), cuts=None, mat="tom_white", glare=lambda x, z: False):
    """Pans between the beams; `soft`: in which bays somebody tied up a quilt instead, because of who slept under it. `cuts`: how each bay is parted. `glare`: where
    the sun comes up through the floor, and it was all painted out in dead black so that anybody could sit under it."""
    q, w = random.Random(seed), over_frame()
    p.box("shadow", w @ at((x0 + x1) / 2, 0, -0.020), (x1 - x0, HALF * 2 - 0.04, 0.012), 0)
    stops = [x0, *beams, x1]
    for x in beams:
        beam(p, x, mat="tom_glare" if glare(x, 0) else "tom_paint")
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        zs = [-HALF + 0.03]
        while zs[-1] < HALF - 2.6:
            zs.append(zs[-1] + q.uniform(1.25, 2.35))
        zs = zs[:-1] + [HALF - 0.03] if HALF - zs[-1] < 1.1 else zs + [HALF - 0.03]
        for j, (c, d) in enumerate(zip(zs, zs[1:])):
            m = q.choice((mat, mat, mat, mat, "tom_enamel"))
            if any(glare(x, c + (d - c) * i / 6) for x in (a, (a + b) / 2, b) for i in range(7)):
                m = "tom_glare"
            pan(p, w, a + 0.008, b - 0.008, c, d, m, q, 0.0)
        if k in soft:
            for c, d in ((-6.9, -5.35), (-4.75, -2.75), (2.85, 4.75), (5.35, 6.9)):
                if q.random() < 0.8:
                    quilt(p, w, (a + b) / 2, (c + d) / 2, b - a - 0.22, d - c, seed * 13 + k * 5 + int(c * 3), 0.62, 0.050, mat=q.choice(("quilt_grey", "quilt_old", "quilt_grey")), z=0.022, sag=0.01, fine=1.7)


# --- the ground --------------------------------------------------------------------------------------------------------------------------------

def lino(p, x0, x1, z0, z1, wide, holes_=(), mat="tom_lino", start_at=0.0, seams=True):
    """Lengths of floor cloth, welded edge to edge with a cord of the same stuff. Along x."""
    outline, first = [(x0, -z1), (x1, -z1), (x1, -z0), (x0, -z0)], len(p.bm.faces)
    pierced(p, mat, up(0, -0.004, 0), outline, [[(x, -z) for x, z in h] for h in holes_], 0.008, 0)
    p.bm.faces.ensure_lookup_table()
    for f in p.bm.faces[first:]:
        f.normal_update()
    bmesh.ops.delete(p.bm, geom=[f for f in p.bm.faces[first:] if f.calc_center_median().y < -0.0079], context="FACES")
    z = z0 + start_at + wide
    while seams and z < z1 - 0.05:
        cuts = sorted((min(x for x, _ in h), max(x for x, _ in h)) for h in holes_ if min(v for _, v in h) - 0.01 < z < max(v for _, v in h) + 0.01)
        a = x0
        for c, d in [*cuts, (x1, x1)]:
            if c - a > 0.02:
                p.box("tom_seam", at((a + c) / 2, 0.0002, z), (c - a, 0.0016, 0.010), 0)
                many = max(1, round((c - a) / 0.42))
                for k in range(many):  # and screwed down on both sides of it, after the glue let go
                    for s in (-1, 1):
                        p.lathe("steel", at(a + (c - a) * (k + 0.5) / many, 0, z + s * 0.040), [(0.0125, 0.0004), (0.0100, 0.0020), (0.0045, 0.0022), (0.0035, 0.0008), (0, 0.0008)], 9)
            a = d
        z += wide


def plug(x, z, r, n=36):
    return [(x + r * math.cos(k * math.tau / n), z + r * math.sin(k * math.tau / n)) for k in range(n)]


def runner(p, x0, x1, seed, wide=1.44):
    """Wool, woven aboard of what the blankets left over; two dark stripes, and it has crept and rucked where people turned."""
    q, n, m = random.Random(seed), round((x1 - x0) / 0.045), 36
    push, thick = Vector((seed * 2.7, 0.0, 1.3)), 0.011
    rucks = ((x1 - 1.55, 0.030, 0.105, 0.22, 0.30), (x0 + 3.10, 0.016, 0.060, -0.30, -0.45))  # where; how high, how wide; how far askew; to which side

    def spot(i, j):
        x, v = x0 + (x1 - x0) * i / n, (j / m - 0.5) * wide
        y = thick + max(0.0, noise.noise(Vector((x * 1.4, v * 1.1, 0)) + push)) * 0.012 + noise.noise(Vector((x * 6, v * 6, 4)) + push) * 0.0025
        for at_, high, broad, skew, side in rucks:
            # Wool pushed along a floor comes up in a bow, and not all of it as far.
            off = (x - at_ - skew * v + 0.55 * (v - side * wide * 0.4) ** 2 - 0.16 * noise.noise(Vector((v * 2.3, at_, 7)))) / (broad * (1.0 + 0.5 * noise.noise(Vector((v * 2.9, at_, 3)))))
            y += (0.75 + 0.6 * noise.noise(Vector((v * 3.7, at_, 5)))) * high * math.exp(-off * off) * max(0.0, 1 - ((v - side * wide) / wide) ** 2 * 1.3)
        for end, s in ((x0, 1), (x1, -1)):  # an end that has been trodden on for years lies uneven, and lifts a little
            y += 0.007 * math.exp(-abs(x - end) / 0.10) * (0.5 + noise.noise(Vector((v * 5, end, 9)))) if abs(x - end) < 0.5 else 0.0
        ragged = 0.030 * noise.noise(Vector((v * 6, i > n / 2, 2)) + push) if i in (0, n) else 0.0
        return Vector((x + ragged + 0.02 * noise.noise(Vector((v * 3, 0, i > n / 2)) + push), y, v + 0.035 * noise.noise(Vector((x * 0.5, 5.0, 0)) + push) + (0.004 * noise.noise(Vector((x * 14, j, 3))) if j in (0, m) else 0.0)))

    vs = [[p.bm.verts.new(spot(i, j)) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            f = p.bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
            f.material_index, f.smooth = p._slot("tom_stripe" if j in (2, 4, m - 5, m - 3) else "tom_runner"), True
            p.inward.append((f, Vector((x0, 50, 0))))
            p.lay(f, [(x0 + (x1 - x0) * a / n, wide * b / m) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
    # Down its middle it is grey from two hundred days of sixty people, and from nobody since. That lies on it as it lies.
    u0, v0, u1, v1, _ = fit.MARKS["trod"]
    j0, j1 = 8, m - 8
    for i in range(n):
        for j in range(j0, j1):
            four = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
            f = p.bm.faces.new([p.bm.verts.new(vs[a][b].co + Vector((0, 0.0022, 0))) for a, b in four])
            f.material_index, f.smooth = p._slot("mark"), True
            p.inward.append((f, Vector((x0, 50, 0))))
            for l, (a, b) in zip(f.loops, four):
                l[p.marked].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * (b - j0) / (j1 - j0))
    # It is as thick as a blanket: what one sees of that is its edge, bound over at the sides and open at the ends.
    rim = [vs[i][0] for i in range(n + 1)], [vs[i][m] for i in range(n + 1)], vs[0], vs[n]
    for k, line in enumerate(rim):
        out = Vector(((0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0))[k])
        low = [p.bm.verts.new(Vector((v.co.x, max(0.0008, v.co.y - thick), v.co.z)) + out * 0.003) for v in line]
        for g in range(len(line) - 1):
            f = p.bm.faces.new((line[g], line[g + 1], low[g + 1], low[g]))
            f.material_index, f.smooth = p._slot("tom_runner"), False
            p.inward.append((f, f.calc_center_median() + out))
            p.lay(f, [(0.05 * g, 0), (0.05 * (g + 1), 0), (0.05 * (g + 1), thick), (0.05 * g, thick)])
    for x, s, line in ((x0, -1, vs[0]), (x1, 1, vs[n])):  # the ends of the warp: knotted off once, and since then trodden loose
        for k in range(104):
            if q.random() < 0.12:
                continue
            u = k / 103 * m
            a, b = line[min(m, int(u))].co, line[min(m, int(u) + 1)].co
            c, long, bent = a.lerp(b, u - int(u)), q.uniform(0.045, 0.095) * (1.6 if q.random() < 0.12 else 1.0), q.uniform(-0.6, 0.6)
            p.pipe("tom_runner", [c + Vector((-s * 0.004, -0.004, 0)), Vector((c.x + s * long * 0.45, 0.0040, c.z + long * 0.2 * bent)), Vector((c.x + s * long, 0.0026, c.z + long * 0.6 * bent))], 0.0026, 0.006, 5)


def ground():
    """The floor of all four rooms, and down from it round the window and the wells to the underside. What is stood on is still homes.py's."""
    p = Raw("HomeDeck")
    window = [(x, -y) for x, y in moved(rounded(PANE[2] + 0.10, PANE[3] + 0.10, 0.54, 7), PANE[0], 0)]
    lino(p, X0, P1, -HALF, HALF, 1.83, start_at=-0.75)
    lino(p, P1, P2, -HALF, HALF, 1.83, start_at=-0.10)
    lino(p, P2, P3, -HALF, HALF, 1.83, [window], start_at=-0.40)
    # The lock had water and boots on it, and was plate from the first.
    lino(p, P3, X1, -HALF, HALF, 9, [plug(x, z, WELL + 0.03) for x, z in WELLS], "mill_deck", seams=False)
    for z in (-5.2, 0.0, 5.2):
        p.box("rubber", at((P3 + X1) / 2, 0.0003, z), (X1 - P3, 0.0018, 0.008), 0)
    for x in (13.05, 16.72):
        for z0, z1 in ((-7.3, -5.2), (-5.2, 0), (0, 5.2), (5.2, 7.3)):
            n = max(1, round((z1 - z0) / 0.4))
            for k in range(n):
                p.lathe("steel", at(x, 0, z0 + (z1 - z0) * (k + 0.5) / n), [(0.013, 0.0006), (0.010, 0.0022), (0, 0.0018)], 7)
    # A piece let in where a bunk's foot had gone through, of what there was.
    p.box("tom_top", at(-8.02, 0.0008, -5.15), (0.86, 0.0030, 0.52), 0.0010)
    p.box("tom_seam", at(-8.02, 0.0004, -5.15), (0.88, 0.0022, 0.54), 0)
    runner(p, -14.55, -3.95, 3)
    # Where they all walked: the length of each aisle, round the stair, and both ways round the window to the table and the boats. Its shine is gone there,
    # and it is drawn over with what sixty pairs of boots left. `turn`: the way they went.
    lanes = [(x, z, 0 if k % 2 else 180, 0.92 + 0.07 * (k % 3)) for z in (-5.02, 5.10) for k, x in enumerate((-13.3, -11.5, -9.8, -7.9, -6.1, -4.4))]
    lanes += [(-2.55, -0.62, 32, 0.95), (-0.75, -1.42, 176, 0.90), (1.10, -1.40, 4, 0.98), (2.75, -0.55, -30, 0.92), (-2.45, 0.70, -38, 0.90), (-0.60, 1.46, 0, 0.94), (1.20, 1.44, 184, 0.90), (0.35, 3.10, 86, 0.95), (0.15, 4.85, 272, 0.90)]
    lanes += [(4.75, -1.25, 48, 0.95), (6.30, -2.45, 8, 0.98), (8.15, -2.55, 180, 0.92), (9.95, -2.45, -6, 0.96), (11.30, -1.25, -52, 0.92), (4.80, 1.30, -46, 0.92), (6.40, 2.50, 184, 0.95), (8.25, 2.55, 0, 0.90)]
    for k, (x, z, turn, big) in enumerate(lanes):
        mark(p, at(x, 0.0024 + 0.0006 * (k % 4), z, turn, -90), "lane", big)
    for x, z, turn, what, big in ((3.02, 1.10, 60, "rub1", 0.50), (11.62, 0.55, 66, "rub2", 0.52)):  # and where all of them turned
        mark(p, at(x, 0.0052, z, turn, -90), what, big)
    # A mat of rubber at the foot of the stair, for boots, and one at the last door.
    for x, z, a, b in ((2.55, 0.0, 0.62, 1.30), (11.62, 0.0, 0.70, 1.24)):
        loft(p, "rubber", up(x, -0.002, z), [(a, b, 0.05, 0.0), (a, b, 0.05, 0.010), (a - 0.016, b - 0.016, 0.045, 0.013)], n=3)
        n = int((b - 0.10) / 0.045)
        for k in range(n + 1):
            p.box("rubber", at(x, 0.0125, z + (k / n - 0.5) * (b - 0.12)), (a - 0.08, 0.006, 0.014), 0.002)
    x, z, w, d = PANE
    loft(p, "tom_paint", up(x, -1.30, z), [(w + 0.16, d + 0.16, 0.58, 0.0), (w + 0.16, d + 0.16, 0.58, 1.20), (w, d, 0.50, 1.20), (w, d, 0.50, 0.0)], ends=False, loop=True, n=7)
    for s in (-1, 1):  # two rings of the ship go round it on the way down, and a pipe that kept it from icing over
        p.pipe("tom_cast", [(x + a, -0.24, b) for a, b in [(c * 0.992, e * 0.992) for c, e in rounded(w, d, 0.50, 6)]][::s], 0.014, 0, 8) if s > 0 else None
    for y in (-0.55, -0.92):
        loft(p, "tom_paint", up(x, y, z), [(w + 0.02, d + 0.02, 0.50, 0.0), (w - 0.07, d - 0.07, 0.47, 0.0), (w - 0.07, d - 0.07, 0.47, 0.035), (w + 0.02, d + 0.02, 0.50, 0.035)], ends=False, loop=True, n=7)
    for i, (a, b) in enumerate(WELLS):
        p.lathe("tom_paint", at(a, 0, b), [(WELL, -1.5), (WELL, -0.02), (WELL + 0.018, 0.028)], 40)
        p.lathe("tom_cast", at(a, 0, b), [(WELL + 0.018, 0.028), (WELL + 0.030, 0.055), (WELL + 0.060, 0.076), (WELL + 0.16, 0.080), (WELL + 0.215, 0.072), (WELL + 0.245, 0.050), (WELL + 0.255, 0.018), (WELL + 0.275, 0.006), (WELL + 0.29, -0.004), (WELL + 0.29, -0.03)], 48)
        p.lathe("rubber", at(a, 0, b), [(WELL + 0.085, 0.0795), (WELL + 0.092, 0.084), (WELL + 0.108, 0.084), (WELL + 0.115, 0.0795)], 48)
        for k in range(12):
            nut(p, at(a, 0, b, k * 30 + 8) @ at(WELL + 0.265, 0.010, 0), 0.010)
        p.lathe("tag_yellow", at(a, 0, b), [(WELL + 0.31, 0.0010), (WELL + 0.42, 0.0010)], 48)
        for y in (-0.42, -0.98):
            p.lathe("tom_paint", at(a, y, b), [(WELL + 0.003, -0.020), (WELL - 0.022, -0.018), (WELL - 0.022, 0.018), (WELL + 0.003, 0.020)], 40)
        for k in range(4):  # rungs, for who came up out of a boat
            y = -0.30 - 0.32 * k
            p.pipe("steel", [(a - 0.20, y, b - WELL - 0.01), (a - 0.20, y, b - WELL + 0.14), (a + 0.20, y, b - WELL + 0.14), (a + 0.20, y, b - WELL - 0.01)], 0.016, 0.04, 10)
    small(p)
    return p.done()


# --- where they slept: the room ------------------------------------------------------------------------------------------------------------------

def painted(p, w, stops, x0, x1, y, name="horizon"):
    """A picture somebody painted straight on the pans: each has its own part of it, and the joints go through."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    high, slot = (x1 - x0) / shape, p._slot("mark")
    for a, b in zip(stops, stops[1:]):
        a, b = max(a + 0.007, x0), min(b - 0.007, x1)
        n = max(1, math.ceil((b - a) / 1.4))
        for k in range(n) if b > a else ():
            c, d = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            f = p.bm.faces.new([p.bm.verts.new(w @ Vector(v)) for v in ((c, y - high / 2, 0.003), (d, y - high / 2, 0.003), (d, y + high / 2, 0.003), (c, y + high / 2, 0.003))])
            f.material_index, f.smooth = slot, False
            p.inward.append((f, w @ Vector(((c + d) / 2, y, 1.0))))
            for l, (e, v) in zip(f.loops, ((c, v0), (d, v0), (d, v1), (c, v1))):
                l[p.marked].uv = (u0 + (u1 - u0) * (e - x0) / (x1 - x0), v)


def beside(p, w, tall, half, stops_l, stops_r, seed, **more):
    """A wall across, on both sides of the way through it, and over it."""
    q = random.Random(seed)
    wall(p, w, stops_l, seed, **{k[2:]: v for k, v in more.items() if k.startswith("l_")})
    wall(p, w, stops_r, seed + 1, **{k[2:]: v for k, v in more.items() if k.startswith("r_")})
    a, b, c = -half, half, q.uniform(-0.25, 0.25) * half
    p.box("shadow", w @ at(0, (tall + 0.1 + TOP) / 2, -0.040), (b - a + 0.04, TOP - tall - 0.1, 0.030), 0)
    for x0, x1 in ((a, c), (c, b)):
        pan(p, w, x0, x1, tall + 0.14, TOP, "tom_enamel", q)


def slipper(p, w, x, y, mat, turn=0.0):
    """Felt, sewn aboard: hung by the heel, sole to the wall."""
    c = w @ at(x, y, 0.012, 0, 0, turn)
    loft(p, mat, c @ at(0, -0.13, 0), [(0.066, 0.255, 0.032, 0.0), (0.078, 0.268, 0.038, 0.012), (0.074, 0.262, 0.036, 0.022)], n=4)
    loft(p, mat, c @ at(0, -0.185, 0.020), [(0.076, 0.155, 0.036, 0.0), (0.070, 0.148, 0.034, 0.030), (0.050, 0.125, 0.024, 0.044), (0.020, 0.095, 0.009, 0.048)], n=4)
    loft(p, "shadow", c @ at(0, -0.075, 0.0225), [(0.052, 0.110, 0.024, 0.0), (0.052, 0.110, 0.024, 0.0012)], n=4)
    p.pipe("strap", [c @ Vector(v) for v in ((-0.010, -0.010, 0.016), (-0.006, 0.020, 0.018), (0.006, 0.020, 0.018), (0.010, -0.010, 0.016))], 0.0022, 0.008, 5)


def peg(p, w, x, y, z=0.0, long=0.052, mat="tom_cast"):
    """A cast peg with a knob to it, and a collar where it is screwed to the wall."""
    p.lathe(mat, w @ at(x, y, z, 0, FACE - 14), [(0.017, 0), (0.016, 0.004), (0.0075, 0.009), (0.0065, long - 0.012), (0.010, long - 0.004), (0.0085, long + 0.003), (0, long + 0.005)], 10)


def bunk_room():
    p = Raw("HomeWallsA")
    n = [-14.93, -14.02, -12.92, -11.70, -10.86, -9.74, -8.62, -7.86, -6.66, -5.56, -4.40, -3.58]
    wall(p, NORTH, n, 11, ribs=(2, 6, 9), number=3, frieze=DECKHEAD)
    wall(p, SOUTH, [-x for x in reversed([-14.93, -13.66, -12.60, -11.92, -10.66, -9.52, -8.74, -7.40, -6.40, -5.20, -4.34, -3.58])], 12, ribs=(3, 7), odd={5: "tom_paint"}, number=9, frieze=DECKHEAD)
    e = [-7.43, -6.38, -5.62, -4.36, -3.16, -2.12, -0.94, 0.36, 1.26, 2.52, 3.44, 4.62, 5.18, 6.30, 7.43]
    wall(p, END, e, 13, ribs=(3, 12), number=16, bare=(-4.3, 5.1), frieze=DECKHEAD)
    painted(p, END, e, -4.22, 5.08, 1.80)
    w = face(P1, -1)  # its x is z
    beside(p, w, 2.35, 1.14, [-7.43, -6.44, -5.30, -4.42, -3.42, -2.36, -1.14], [1.14, 2.76, 3.60, 4.86, 6.02, 7.43], 14, l_ribs=(3,), r_ribs=(3,), r_odd={2: "gone"}, l_number=5)
    for z in (-1, 1):
        leg(p, WEST, z * SIDE, 1, -z), corner(p, P1 - THICK, z * SIDE, -1, -z)
    # Low, by the end wall: what warmed the room. And the word at the door for who came off the late watch.
    for x in (-1.54, 1.92):
        louvre(p, END, x, 0.50, 0.62, 0.34, 0.001, 9)
    # The leaf of the door, thrown back on its hook. There were two; the droid's stall went where the other lay.
    leaf(p, w @ at(-1.70, 0, 0.018))
    # Slippers, since boots stayed by the stair.
    for k, (m, t) in enumerate((("tom_grey", 3), ("tom_grey", -4), ("tom_ochre", 2), ("tom_ochre", -1), ("tom_navy", -5))):
        x = -5.98 + 0.115 * k + 0.13 * (k // 2)
        slipper(p, w, x, 0.0 + 1.36, m, t)
    for k in range(8):
        x = -5.98 + 0.115 * k + 0.13 * (k // 2)
        peg(p, w, x, 1.375, 0.001, 0.040)
    p.box("tom_cast", w @ at(-5.40, 1.378, 0.002), (1.42, 0.036, 0.006), 0.0015)
    aid(p, w @ at(5.44, 1.44, 0))
    outlet(p, w, 6.86, 0.62, seed=1)
    outlet(p, END, 6.05, 0.62)
    outlet(p, END, -5.95, 0.62)
    mark(p, w @ at(0.0, 2.72, 0.004), "quiet" if "quiet" in fit.MARKS else "sleep", 0.12)
    mark(p, END @ at(0.42, 0.52, 0.004), "kick", 0.30)
    mark(p, w @ at(3.05, 0.42, 0.004), "kick2", 0.34)
    small(p)
    return p.done()


def aid(p, w):
    """A box on the wall with a green plate on its lid; the lid is not quite shut."""
    loft(p, "tom_white", w, [(0.40, 0.30, 0.02, 0.0), (0.40, 0.30, 0.02, 0.066)], n=3)
    c = w @ at(-0.20, 0, 0.068, -5) @ at(0.20, 0, 0)
    loft(p, "tom_white", c, [(0.406, 0.306, 0.022, 0.0), (0.406, 0.306, 0.022, 0.016), (0.396, 0.296, 0.018, 0.021)], n=3)
    p.box("shadow", w @ at(0, 0, 0.0655), (0.39, 0.29, 0.002), 0)
    for y in (-0.10, 0.10):
        p.lathe("steel", w @ at(-0.203, y, 0.072), [(0, -0.026), (0.006, -0.026), (0.006, 0.026), (0, 0.026)], 9)
    p.box("steel", c @ at(0.18, 0, 0.024), (0.026, 0.060, 0.008), 0.002)
    mark(p, c @ at(-0.02, 0.05, 0.022), "aid", 0.105)


def leaf(p, w):
    """A door of the bunk room, folded flat to the wall: felt on the side that is hidden, and on this one what forty people wrote with their shoulders."""
    loft(p, "tom_paint", w @ at(0, 1.17, 0), [(0.97, 2.28, 0.06, 0.0), (0.97, 2.28, 0.06, 0.030), (0.96, 2.27, 0.056, 0.036)], n=4)
    for y, h in ((0.62, 0.86), (1.68, 1.02)):
        loft(p, "tom_enamel", w @ at(0, y, 0.036), [(0.80, h, 0.04, 0.0), (0.80, h, 0.04, 0.004), (0.785, h - 0.015, 0.034, 0.007)], n=3)
    p.box("tom_cast", w @ at(0, 0.10, 0.038), (0.88, 0.13, 0.004), 0.001)
    for y in (0.36, 1.17, 1.98):
        loft(p, "tom_cast", w @ at(0.44, y, 0.034), [(0.15, 0.09, 0.02, 0.0), (0.15, 0.09, 0.02, 0.008)], n=3)
        p.lathe("tom_cast", w @ at(0.505, y, 0.028), [(0, -0.052), (0.014, -0.050), (0.014, 0.050), (0, 0.052)], 10)
    p.pipe("tom_cast", [w @ Vector(v) for v in ((-0.40, 1.05, 0.038), (-0.40, 1.05, 0.078), (-0.40, 1.29, 0.078), (-0.40, 1.29, 0.038))], 0.0095, 0.025, 9)
    for y in (1.05, 1.29):
        p.lathe("tom_cast", w @ at(-0.40, y, 0.036, 0, FACE), [(0.022, 0), (0.021, 0.005), (0.010, 0.010)], 12)
    # The hook that has held it all this time.
    p.lathe("steel", w @ at(-0.62, 1.52, -0.016, 0, FACE), [(0.016, 0), (0.016, 0.004), (0.005, 0.006), (0.005, 0.040), (0, 0.040)], 10)
    p.pipe("steel", [w @ Vector(v) for v in ((-0.62, 1.52, 0.020), (-0.54, 1.505, 0.050), (-0.45, 1.50, 0.050), (-0.445, 1.50, 0.034))], 0.0042, 0.02, 7)
    mark(p, w @ at(0.02, 1.62, 0.044), "note_quiet", 0.050, 3)
    mark(p, w @ at(-0.05, 0.86, 0.044), "rub1", 0.34, 80)


def ways():
    p = Raw("HomeWays")
    portal(p, P1, 2.0, 2.35), portal(p, P2, 2.0, 2.35), portal(p, P3, 1.5, 2.20, False)
    for x in (P1, P2, P3):
        through(p, x)
    small(p)
    return p.done()


def over_bunks():
    p = Raw("HomeOverA")
    beams = [-12.72, -10.44, -8.26, -6.02]
    deckhead(p, X0 + 0.02, P1 - 0.02, beams, 21, soft=(1, 3))
    runs(p, X0 + 0.03, P1, 0.75)
    for k in range(IN_ROW):
        for z, s in ((-5.07, -1), (5.07, 1)):
            for a in (-0.55, 0.45):
                ball(p, FIRST - k * EVERY + a, z, (90 if s > 0 else -90) + a * 30, (24, 14, 33, 8, 28)[(k * 2 + (a > 0)) % 5])
    for x, z, a, c in ((-13.8, 0.0, False, True), (-11.55, 0.0, False, True), (-9.35, 0.0, False, False), (-7.15, 0.0, False, True), (-4.72, 0.0, False, True), (-11.55, -4.55, True, True), (-7.15, -4.55, True, True), (-11.55, 4.50, True, False), (-7.15, 4.50, True, True)):
        dead_lamp(p, x, z, a, c)
    for x in (-13.6, -9.3, -4.9):
        head(p, x)
    for z, r, _, _ in WATER:
        p.lathe("tom_cast", at(WEST + 0.004, HANGS, z, 0, 0, -90), [(r, 0.050), (r + 0.004, 0.048), (r + 0.004, 0.018), (r + 0.018, 0.012), (r + 0.018, 0.0), (0, 0.0)], 14)
    for z in DUCTS:
        bezel(p, "tom_cast", at(WEST, HANGS, z, 90), (0.37, 0.196, 0.05), (0.302, 0.128, 0.037), 0.012, 0.003, n=4)
    small(p)
    return p.done()


# --- where they slept: the berths ----------------------------------------------------------------------------------------------------------------

LOW, HIGH_ = 0.52, 1.60  # the top of either mattress
HEAD, FOOT = -1.045, 1.045  # inside the end panels
BACK, FRONT = -0.432, 0.430
LINE = [(0.408, -0.128), (0.424, -0.110), (0.431, -0.070), (0.430, -0.030), (0.420, -0.004), (0.398, 0.011), (0.350, 0.017), (0.27, 0.019), (0.18, 0.020), (0.09, 0.0205), (0.0, 0.021)]
LINE = LINE + [(-z, h) for z, h in reversed(LINE[:-1])]  # over a mattress from tuck to tuck: (across, up from its top)


def cloth(p, mat, spots, flat, two=0.0):
    """A sheet of cloth through rows of points, its weave lying as it was woven: `flat` is where each point was on the bolt. `two`: how thick, if its
    other side shows too."""
    slot, first = p._slot(mat), []
    for side in (0, 1) if two else (0,):
        vs = [[p.bm.verts.new(c) for c in row] for row in spots]
        faces = []
        for i in range(len(vs) - 1):
            for j in range(len(vs[0]) - 1):
                f = p.bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
                f.material_index, f.smooth = slot, True
                faces.append(f)
                p.lay(f, [flat[a][b] if not side else (-flat[a][b][0], flat[a][b][1]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
        yield faces, vs
        if two:
            for row in vs:
                for v in row:
                    v.normal_update()
            if side:
                for row, was in zip(vs, first):
                    for v, o in zip(row, was):
                        v.co = v.co - o.normal * two
            first = vs


def faced(p, faces, way):
    """Which side of a sheet is out: told, for nobody can guess it."""
    for f in faces:
        f.normal_update()
        n = f.normal if way > 0 else -f.normal
        p.inward.append((f, f.calc_center_median() + n))


def drawn(p, mat, y, x0, x1, seed, line=LINE, thick=0.0, rumple=0.0016, end=0.09, fine=0.05):
    """A sheet or a blanket drawn tight over a bed and tucked under: `x0` is its turned edge, and at `x1` it goes down over the foot."""
    push, n = Vector((seed * 1.9, 0, 2.0)), max(3, round((x1 - x0) / fine))
    down, arc, s = [], [], 0.0
    for k, (z, h) in enumerate(line):
        s += math.hypot(z - line[k - 1][0], h - line[k - 1][1]) if k else 0.0
        arc.append(s)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        row = []
        for z, h in line:
            pull = 0.0010 * math.sin((x * 9 + abs(z) * 14)) * min(1, abs(z) * 3) + rumple * noise.noise(Vector((x * 5, z * 7, 0)) + push) * 2
            foot = max(0.0, 1 - (x1 - x) / 0.10) if end else 0.0
            row.append(Vector((x - 0.012 * foot ** 2, y + h + thick + pull - end * (1 - math.sqrt(max(0.0, 1 - foot * foot))) * (1 if h > -0.02 else 0.2), z)))
        down.append(row)
    for faces, _ in cloth(p, mat, down, [[(x0 + (x1 - x0) * i / n, a) for a in arc] for i in range(n + 1)]):
        for f in faces:
            f.normal_update()
            c = f.calc_center_median()
            p.inward.append((f, c + (c - Vector((c.x, y - 0.30, 0)))))


def puff(p, mat, w, a, b, t, seed, n=34, m=44, under=0.35):
    """A pillow: two sheets sewn round, stuffed, and patted square by somebody who does it every day."""
    push, q = Vector((seed * 1.3, seed * 0.7, 0)), random.Random(seed * 7 + 1)
    head = q.uniform(-0.10, 0.10) * a, q.uniform(-0.12, 0.12) * b  # where a head lay, and the feathers never came back
    folds = []  # creases: out of the corners, and round the hollow; from where, which way, how long, how deep
    for k in range(13):
        if k < 6:
            sx, sz = (-1, -1, 1, 1, -1, 1)[k], (-1, 1, -1, 1, 1, -1)[k]
            c = Vector((sx * a * 0.44, sz * b * 0.45, 0))
            way = Vector((-sx * q.uniform(0.35, 1.0), -sz * q.uniform(0.35, 1.0), 0)).normalized()
            folds.append((c, way, q.uniform(0.09, 0.19), q.uniform(0.008, 0.015)))
        else:
            turn = q.uniform(0, math.tau)
            c = Vector((head[0] + a * 0.27 * math.cos(turn), head[1] + b * 0.25 * math.sin(turn), 0))
            folds.append((c, Vector((math.cos(turn + q.uniform(-0.7, 0.7)), math.sin(turn + q.uniform(-0.7, 0.7)), 0)).normalized(), q.uniform(0.06, 0.13), q.uniform(0.005, 0.011)))

    def creased(x, z):
        deep = 0.0
        for c, way, long, much in folds:
            d = Vector((x, z, 0)) - c
            along = d.dot(way) / long
            across = (d.x * way.y - d.y * way.x) - 0.012 * math.sin(along * 2.2 + long * 40)
            if -0.15 < along < 1:
                deep += much * math.exp(-(across / 0.012) ** 2) * math.sin(math.pi * min(1.0, along + 0.15) / 1.15) - 0.45 * much * math.exp(-((abs(across) - 0.025) / 0.013) ** 2) * math.sin(math.pi * min(1.0, along + 0.15) / 1.15)
        return deep

    for s in (1, -1):
        rows, flat = [], []
        if s < 0:
            n, m = 8, 10  # nobody sees what it lies on
        for i in range(n + 1):
            u = -math.cos(math.pi * i / n)
            row = []
            for j in range(m + 1):
                v = -math.cos(math.pi * j / m)
                h = ((1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.6)) ** 0.5
                x, z = u * a / 2 * (1 - 0.05 * (1 - v * v) * abs(u) ** 6), v * b / 2 * (1 - 0.04 * (1 - u * u) * abs(v) ** 6)
                y = t * h * (1 if s > 0 else -under) + (0.006 * noise.noise(Vector((x * 7, z * 7, s)) + push) + 0.004 * noise.noise(Vector((x * 19, z * 19, s)) + push)) * h
                if s > 0:
                    y -= t * 0.36 * h * math.exp(-(((x - head[0]) / (a * 0.25)) ** 2 + ((z - head[1]) / (b * 0.22)) ** 2)) + creased(x, z) * h
                row.append(w @ Vector((x, y, z)))
            rows.append(row)
            flat.append([(u * a / 2 + (0 if s > 0 else 3), -math.cos(math.pi * j / m) * b / 2) for j in range(m + 1)])
        up_ = (w.to_3x3() @ Vector((0, s, 0))).normalized()
        for faces, _ in cloth(p, mat, rows, flat):
            for f in faces:
                f.normal_update()
                p.inward.append((f, f.calc_center_median() + (f.normal if f.normal.dot(up_) > 0 else -f.normal)))


def drape(p, mat, x0, x1, top, foot, seed, tie=None, z=0.402, width=None, gone=()):
    """A curtain on rings along the front of a berth, from `x0` to `x1`; `tie`: how high a band holds it, and to which end. No two folds are alike."""
    q = random.Random(seed)
    width = width or max(1.25, (x1 - x0) * 1.35)
    folds = max(4, round(width / 0.19))
    wide = [q.uniform(0.7, 1.35) for _ in range(folds)]
    ends = [sum(wide[:k]) / sum(wide) for k in range(folds + 1)]
    n, m, push = folds * (8 if tie else 14), 18, Vector((seed * 1.1, 0, 0))

    def wave(u, v):
        """Hanging free it is one sheet, and no fold has an edge: how far along its ripple it is here, and further down they have wandered."""
        return math.pi * (folds * u + 0.75 * noise.noise(Vector((u * 3.7, 0.0, 1.0)) + push) + 0.35 * noise.noise(Vector((u * 9.1, 0.0, 2.0)) + push) + 0.9 * v * noise.noise(Vector((u * 3.1, v * 1.3, 3.0)) + push))

    if not tie:  # a ring wherever it comes forward or goes back
        at_, found = [wave(j / 2000, 0) / math.pi for j in range(2001)], [0.0]
        for j in range(1, 2001):
            if math.floor(at_[j]) > math.floor(max(at_[:j])) and j / 2000 - found[-1] > 0.02:
                found.append(j / 2000)
        ends = [*found, 1.0] if 1.0 - found[-1] > 0.02 else [*found[:-1], 1.0]
    spots, flat = [], []
    for i in range(m + 1):
        v = i / m
        y = top + (foot - top) * v
        pinch = math.exp(-(((y - tie[0]) / 0.16) ** 2)) if tie else 0.0
        row = []
        for j in range(n + 1):
            u = j / n
            k = min(folds - 1, sum(1 for e in ends[1:folds + 1] if e <= u)) if tie else 0
            t = (u - ends[k]) / (ends[k + 1] - ends[k])
            deep = min(0.034, 0.19 * (x1 - x0) / folds + 0.012) * (0.55 + 0.45 * min(1, v * 3)) * (0.75 + 0.5 * ((k * 0.618) % 1.0))
            deep *= 1 - 0.55 * pinch
            bulge = deep * (-1) ** k * math.sin(math.pi * t)
            if not tie:
                r = wave(u, v)
                bulge = (0.026 + 0.012 * min(1, v * 2)) * (1 + 0.75 * noise.noise(Vector((u * 5.3, v * 1.1, 4.0)) + push)) * (math.sin(r) + 0.16 * math.sin(2 * r + 0.8))
            wander = (0.010 if tie else 0.026) * noise.noise(Vector((u * 5, y * 3, 0)) + push) * v
            x = x0 + (x1 - x0) * u
            if tie:
                x += (tie[1] - x) * 0.72 * pinch
            row.append(Vector((x + wander, y - (0.010 * math.sin(math.pi * u * folds) ** 2 if i == 0 else 0), z + bulge + wander * 0.6)))
        spots.append(row)
        flat.append([(width * j / n, y) for j in range(n + 1)])
    for side, (faces, _) in enumerate(cloth(p, mat, spots, flat, 0.0022)):
        for f in faces:
            f.normal_update()
        faced(p, faces, (1 if side == 0 else -1) * (1 if sum(f.normal.z * f.calc_area() for f in faces) > 0 else -1))
    for k in range(len(ends)):
        if k in gone:
            continue
        x = x0 + (x1 - x0) * ends[k]
        p.lathe("tom_cast", at(x, top + 0.013, 0.440 - 0.012, 0, 0, 90), [(0.0135, -0.0015), (0.016, 0.0), (0.0135, 0.0015)], 9)
        p.tube("steel", (x, top + 0.004, 0.428), (x, top - 0.012, z), 0.0016, 5)
    if tie:
        c = Vector((x0 + (x1 - x0) * 0.5 + (tie[1] - (x0 + x1) / 2) * 0.72, tie[0], z))
        a, b = (x1 - x0) * 0.5 * 0.34 + 0.012, 0.036
        skin(p, "strap", [[c + Vector(((a + o) * math.cos(t), h + 0.010 * math.sin(t), (b + o) * math.sin(t))) for o, h in ((0, -0.013), (0.0022, -0.013), (0.0022, 0.013), (0, 0.013))] for t in [k * math.tau / 20 for k in range(20)]], loop=True)


def carcass(p, q, b, light=True):
    """What every pair of berths is: four uprights, two ends, a back, two trays, and two drawers under. Cast, pressed and bolted, two to a bay."""
    for s in (-1, 1):
        for z in (0.4395, -0.450):
            loft(p, "tom_paint", up(s * 1.0735, 0, z), [(0.050, 0.044 if z > 0 else 0.036, 0.010, 0.0), (0.050, 0.044 if z > 0 else 0.036, 0.010, 0.012), (0.040, 0.034, 0.010, 0.030), (0.040, 0.034, 0.010, 2.125), (0.032, 0.026, 0.008, 2.140)], n=3)
        pan(p, at(s * 1.068, 0, 0, 90 * s), -0.422, 0.422, 0.055, 2.115, "tom_enamel", q, 0.012, 0.008, 0.0, False, 0.03)
        pan(p, at(s * 1.064, 0, 0, -90 * s), -0.422, 0.422, 0.055, 2.115, "tom_enamel", q, 0.012, 0.008, 0.0, False, 0.03)
        p.box("tom_paint", at(s * 1.0735, 2.122, 0), (0.030, 0.026, 0.86), 0.004)
        for y in (0.30, 1.04, 1.90):
            for z in (-0.40, 0.40):
                button(p, at(s * 1.079, 0, 0, 90 * s), -s * z, y, 0.0, 0.009)
    p.box("tom_enamel", at(0, 1.16, -0.446), (2.12, 1.92, 0.006), 0.001)
    p.box("tom_paint", at(0, 0.102, -0.446), (2.12, 0.196, 0.008), 0.001)
    back = at(0, 0, -0.449, 180)
    for y in (0.24, 1.06, 2.06):
        loft(p, "tom_paint", back @ at(-1.06, y, 0, 90), [(0.030, 0.050, 0.006, 0.0), (0.030, 0.050, 0.006, 2.12)], n=2)
        for k in range(5):
            button(p, back, (k - 2) * 0.50, y, 0.0145, 0.008)
    for x in (-0.36, 0.36):
        p.box("tom_paint", back @ at(x, 1.12, 0.002), (0.040, 1.86, 0.006), 0.0015)
    for y in (LOW, HIGH_):
        if y == LOW:
            p.box("tom_paint", at(0, y - 0.155, -0.005), (2.11, 0.010, 0.86), 0.002)
        else:  # its underside is what the one below looks at: a pressed tray with holes to let the damp out
            cut = [moved(rounded(0.060, 0.034, 0.0165, 3), (i - 5) * 0.18 + (0.09 if j % 2 else 0) - 0.045, (j - 2) * 0.155) for i in range(11) for j in range(5)]
            pierced(p, "tom_paint", up(0, y - 0.155, -0.005), rounded(2.11, 0.86, 0.01, 1), cut, 0.008, 0.0015)
            p.box("tom_tick", at(0, y - 0.120, -0.005), (2.04, 0.050, 0.83), 0)
            for x in (-0.70, 0.0, 0.70):
                p.box("tom_paint", at(x, y - 0.172, -0.005), (0.046, 0.026, 0.86), 0.003)
        # The board that kept them in when she burned: cast, its top rolled over for a hand, and a holder on it for a name.
        loft(p, "tom_cast", at(-1.055, y - 0.080, 0.446, 90), [(0.020, 0.120, 0.006, 0.0), (0.020, 0.120, 0.006, 2.11)], n=2)
        skin(p, "tom_cast", [[Vector((x, y - 0.018 + 0.0135 * math.cos(t * math.tau / 10), 0.446 + 0.0155 * math.sin(t * math.tau / 10))) for t in range(10)] for x in (-1.055, 1.055)])
        bezel(p, "tom_cast", at(0.12, y - 0.142, 0.455), (0.300, 0.052, 0.006), (0.280, 0.034, 0.003), 0.0185, 0.0015, n=2)
        p.box("paper", at(0.12, y - 0.142, 0.4705), (0.282, 0.036, 0.0030), 0)
        for x in (-0.95, -0.40, 0.62, 0.97):
            button(p, at(0, 0, 0.456), x, y - 0.085, 0.0, 0.009)
        top = y + (0.86 if y == LOW else 0.50)
        p.tube("steel", (-1.058, top + 0.010, 0.440), (1.058, top + 0.010, 0.440), 0.0065, 8)
    # Two drawers.
    p.box("shadow", at(0, 0.190, -0.02), (2.08, 0.30, 0.80), 0)
    p.box("tom_paint", at(0, 0.028, 0.355), (2.10, 0.056, 0.012), 0.002)
    for s in (-1, 1):
        out = q.choice((0.0, 0.0, 0.0, 0.0, 0.024, 0.052)) if light else 0.0
        c = at(s * 0.525, 0.198, 0.384 + out)
        if out:
            p.box("tom_paint", c @ at(0, -0.02, -0.12), (0.98, 0.20, 0.22), 0)
        loft(p, "tom_paint", c, [(1.030, 0.268, 0.014, -0.004), (1.030, 0.268, 0.014, 0.012), (1.020, 0.258, 0.012, 0.018)], n=3)
        bezel(p, "tom_cast", c @ at(0, 0.030, 0.016), (0.196, 0.062, 0.016), (0.164, 0.034, 0.010), 0.008, 0.003, n=3)
        p.box("shadow", c @ at(0, 0.030, 0.0186), (0.166, 0.036, 0.001), 0)
        p.box("tom_cast", c @ at(0, 0.041, 0.0215, 0, 24), (0.162, 0.018, 0.003), 0.0008)
        button(p, c, -0.47, -0.10, 0.017, 0.008), button(p, c, 0.47, -0.10, 0.017, 0.008)
        if s == 1 and light:  # the ladder comes down over this one
            mark(p, c @ at(0.225 + (b * 7 % 5 - 2) * 0.012, 0.000 + (b * 3 % 4) * 0.012, 0.0184), f"toes{b % 3 + 1}", 0.19, (b * 5 % 7 - 3) * 3)
    # Three rungs, and the two bars they are cast on.
    for x in (0.630, 0.870):
        loft(p, "tom_cast", up(x, 0.565, 0.4605), [(0.026, 0.014, 0.005, 0.0), (0.026, 0.014, 0.005, 0.86)], n=2)
    for y in (0.72, 1.00, 1.28):
        loft(p, "tom_cast", at(0.622, y, 0.491, 90), [(0.030, 0.020, 0.007, 0.0), (0.030, 0.020, 0.007, 0.256)], n=3)
        for x in (0.630, 0.870):
            p.box("tom_cast", at(x, y, 0.475), (0.018, 0.020, 0.030), 0.003)


def bedding(p, seed, y, made=True, wool="tom_grey", pillows=1, bare=False):
    """Ticking, a sheet turned down a hand's breadth, a blanket tucked in square, and a pillow with its crease out. The droid's work, and all the same."""
    puff_ = [(1.98, 0.80, 0.05, 0.0), (2.035, 0.842, 0.06, 0.018), (2.035, 0.842, 0.06, 0.082), (1.985, 0.79, 0.05, 0.099)]
    loft(p, "tom_tick", up(0, y - 0.098, -0.002), puff_, n=4)
    for h in (0.016, 0.084):  # the piping along its edges
        skin(p, "strap" if bare else "tom_tick", [[Vector((x, y - 0.098 + h, z)) + Vector((0, 0.0035 * math.sin(t * math.tau / 5), 0.0035 * math.cos(t * math.tau / 5) * (1 if z > 0 else -1))) for t in range(5)] for x, z in [(a, -b) for a, b in rounded(2.037, 0.844, 0.06, 4)]], loop=True)
    if bare:
        return
    if made:
        drawn(p, wool, y, -0.46, 1.012, seed)
        drawn(p, "tom_sheet", y, -0.66, -0.36, seed + 3, line=[(z * 1.004, h + 0.0045) for z, h in LINE[2:-2]], end=0.0, rumple=0.0010)
        drawn(p, "tom_sheet", y, -1.005, -0.60, seed + 4, line=[(z * 0.992, h - 0.012) for z, h in LINE], end=0.0, rumple=0.0020)
    else:
        drawn(p, "tom_sheet", y, -1.005, 1.012, seed + 4, line=[(z * 1.002, h - 0.003) for z, h in LINE], end=0.05, rumple=0.0018)
    for k in range(pillows):
        puff(p, "tom_sheet", at(-0.815 + 0.02 * k, y + 0.036 + 0.075 * k, -0.005, seed % 5 - 2), 0.36, 0.60, 0.085, seed + k)


def reading(p, q, y, how):
    """A lamp by the pillow, on a joint. `how`: 0 as it was left, 1 turned to the wall, 2 gone, its wires taped."""
    w = at(HEAD + 0.004, y + 0.36, 0.10, 90)
    loft(p, "tom_cast", w, [(0.070, 0.100, 0.018, 0.0), (0.070, 0.100, 0.018, 0.012), (0.056, 0.086, 0.014, 0.020)], n=3)
    if how == 2:
        for s in (-1, 1):
            p.pipe("cable_pale", [w @ Vector(v) for v in ((s * 0.010, 0.01, 0.018), (s * 0.014, 0.01, 0.040), (s * 0.018, -0.045, 0.046))], 0.0022, 0.01, 6)
            p.lathe("tag_yellow", w @ at(s * 0.018, -0.052, 0.046), [(0, -0.010), (0.0042, -0.008), (0.0042, 0.010), (0, 0.011)], 7)
        return
    p.tube("tom_cast", w @ Vector((0, 0.01, 0.018)), w @ Vector((0, 0.01, 0.060)), 0.008, 8)
    c = w @ at(0, 0.01, 0.062, *((q.uniform(-20, 20), q.uniform(100, 140)) if how == 0 else (170, 80)))
    p.lathe("tom_white", c, [(0, -0.030), (0.016, -0.028), (0.022, -0.012), (0.038, 0.030), (0.041, 0.034), (0.038, 0.034), (0.020, -0.004), (0, -0.004)], 16)
    p.lathe("strip_dead", c, [(0, 0.016), (0.010, 0.012), (0.014, 0.002), (0.010, -0.006), (0, -0.006)], 10)


def shelf(p, y, x0=-1.04, x1=-0.42, deep=0.125, h=0.50, lip=True):
    """A shelf along the back at the head, a wire before it so that nothing slid off."""
    w = at(0, y + h, -0.4425)
    p.box("tom_paint", w @ at((x0 + x1) / 2, 0, deep / 2), (x1 - x0, 0.010, deep), 0.0025)
    p.box("tom_paint", w @ at((x0 + x1) / 2, -0.018, 0.003), (x1 - x0, 0.030, 0.005), 0.001)
    if lip:
        p.pipe("steel", [w @ Vector(v) for v in ((x0 + 0.02, 0.004, deep - 0.010), (x0 + 0.02, 0.040, deep - 0.010), (x1 - 0.02, 0.040, deep - 0.010), (x1 - 0.02, 0.004, deep - 0.010))], 0.0032, 0.012, 6)
    return w @ at(0, 0.005, 0.060)


def locker(p, q, y, how=0, x0=0.50, x1=1.035, h=0.42, tall=0.24, deep=0.155):
    """A small cupboard at the foot, one to each. `how`: 0 shut, 1 its door open on nothing, 2 no door, 3 a wire net instead."""
    w = at((x0 + x1) / 2, y + h + tall / 2, -0.4425)
    a = x1 - x0
    bezel(p, "tom_paint", w, (a, tall, 0.014), (a - 0.028, tall - 0.028, 0.008), deep, 0.003, n=2)
    p.box("tom_paint", w @ at(0, 0, -0.002), (a - 0.004, tall - 0.004, 0.004), 0)
    p.box("shadow", w @ at(0, 0, 0.004), (a - 0.02, tall - 0.02, 0.004), 0)
    if how in (0, 1):
        turn = w @ at(-a / 2 + 0.012, 0, deep, -(0 if how == 0 else q.uniform(38, 105))) @ at(a / 2 - 0.012, 0, 0)
        loft(p, "tom_enamel", turn, [(a - 0.020, tall - 0.020, 0.012, -0.004), (a - 0.020, tall - 0.020, 0.012, 0.007), (a - 0.028, tall - 0.028, 0.010, 0.010)], n=3)
        p.lathe("tom_cast", turn @ at(a / 2 - 0.050, 0, 0.010, 0, FACE), [(0.014, 0), (0.014, 0.004), (0.007, 0.007), (0.007, 0.014), (0.012, 0.018), (0.010, 0.023), (0, 0.024)], 12)
    if how == 3:
        for k in range(9):
            p.tube("strap", w @ Vector((-a / 2 + 0.02 + (a - 0.04) * k / 8, -tall / 2 + 0.014, deep - 0.004)), w @ Vector((-a / 2 + 0.02 + (a - 0.04) * ((k + 2) % 9) / 8, tall / 2 - 0.014, deep - 0.004)), 0.0022, 5)
    return w @ at(0, -tall / 2 + 0.014, deep * 0.5)


# --- and whose they were -------------------------------------------------------------------------------------------------------------------------
# Each of these puts one person's things in their berth: `w` stands on the shelf at the head, x along the berth; `y` is the top of the mattress.

BEHIND = at(0, 0, -0.4425)  # the back of a berth, from inside


def book(p, w, x, t, h, d, mat, lean=0.0, y=0.0, z=0.0):
    c = w @ at(x, y, z, 0, 0, lean) @ at(0, h / 2, 0)
    p.box("paper", c @ at(0, 0, -0.002), (t - 0.005, h - 0.008, d - 0.008), 0)
    for s in (-1, 1):
        p.box(mat, c @ at(s * (t / 2 - 0.0015), 0, 0), (0.003, h, d), 0.0006)
    p.box(mat, c @ at(0, 0, d / 2 - 0.0015), (t, h, 0.003), 0.0006)


def jar(p, w, x, z, r, h, mat="ceramic", lid="steel"):
    c = w @ at(x, 0, z)
    p.lathe(mat, c, [(0, 0), (r * 0.90, 0), (r, r * 0.12), (r, h * 0.78), (r * 0.80, h * 0.90), (r * 0.80, h * 0.93), (0, h * 0.93)], 12)
    if lid:
        p.lathe(lid, c, [(r * 0.88, h * 0.90), (r * 0.88, h), (r * 0.80, h * 1.02), (0, h * 1.02)], 12)


def cup(p, w, x, z, turn=0.0, mat="tom_white", y=0.0):
    c = w @ at(x, y, z, turn)
    p.lathe(mat, c, [(0, 0), (0.034, 0), (0.038, 0.006), (0.040, 0.078), (0.0385, 0.080), (0.036, 0.077), (0.034, 0.010), (0, 0.008)], 14)
    p.pipe(mat, [c @ Vector(v) for v in ((0.037, 0.064, 0), (0.062, 0.062, 0), (0.062, 0.024, 0), (0.036, 0.020, 0))], 0.0045, 0.018, 6)


def ghosts(p, y, names, seed):
    """Where pictures were: the tape, and a paler place."""
    q = random.Random(seed)
    for k, n in enumerate(names):
        mark(p, BEHIND @ at(-0.22 + 0.27 * k + q.uniform(-0.03, 0.03), y + 0.36 + q.uniform(-0.05, 0.07), 0.002), n, 0.20 if fit.MARKS[n][4] < 1.2 else 0.145, q.uniform(-4, 4))


def rope_work(p, q, y, w):
    """OKAFOR: plaited what the cutters threw out. Three finished, and a hank."""
    for k, (x, long) in enumerate(((-0.12, 0.27), (0.02, 0.21), (0.15, 0.30))):
        for s in range(3):
            line = [BEHIND @ Vector((x + 0.012 * math.sin(t * 0.9 + s * math.tau / 3), y + 0.62 - long * t / 22, 0.016 + 0.007 * math.cos(t * 1.8 + s * 2.1))) for t in range(23)]
            p.pipe(("lagging", "strap", "lagging")[(s + k) % 3], line, 0.0062, 0, 6)
        p.lathe("tom_cast", BEHIND @ at(x, y + 0.628, 0.006, 0, FACE), [(0.012, 0), (0.012, 0.010), (0, 0.012)], 9)
        p.lathe("strap", BEHIND @ at(x, y + 0.62 - long, 0.016), [(0, -0.030), (0.016, -0.028), (0.011, -0.006), (0.016, 0.0), (0.011, 0.006), (0, 0.007)], 9)
    for k in range(5):
        p.pipe("lagging", [w @ Vector((-0.80 + 0.052 * math.cos(t * math.tau / 16), 0.010 + 0.0125 * k + 0.002 * math.sin(3 * t), 0.052 * math.sin(t * math.tau / 16))) for t in range(17)], 0.0068, 0, 6)


def cooks(p, q, y, w):
    """REYES: what makes it taste of something."""
    x = -0.99
    for r, h, m, l in ((0.026, 0.085, "ceramic", "steel"), (0.030, 0.110, "tom_white", "tom_cast"), (0.022, 0.070, "copper", "steel"), (0.033, 0.095, "ceramic", "tom_cast"), (0.024, 0.120, "tom_paint", "steel"), (0.028, 0.080, "ceramic", None)):
        jar(p, w, x + r, q.uniform(-0.012, 0.012), r, h, m, l)
        x += r * 2 + 0.010
    p.pipe("steel", [BEHIND @ Vector((-0.30, y + 0.60, 0.004)), BEHIND @ Vector((-0.30, y + 0.60, 0.030)), BEHIND @ Vector((0.42, y + 0.60, 0.030)), BEHIND @ Vector((0.42, y + 0.60, 0.004))], 0.004, 0.015, 7)
    for k, (x, m) in enumerate(((-0.20, "tom_ochre"), (-0.08, "tom_moss"), (0.09, "tom_rust"), (0.26, "tom_moss"))):  # dry bunches, heads down
        for j in range(7):
            a = j * 2.4 + k
            p.pipe(m, [BEHIND @ Vector((x, y + 0.60, 0.030)), BEHIND @ Vector((x + 0.010 * math.cos(a), y + 0.52, 0.032 + 0.008 * math.sin(a))), BEHIND @ Vector((x + 0.034 * math.cos(a), y + 0.41 - 0.02 * (j % 3), 0.036 + 0.024 * math.sin(a)))], 0.0034, 0.02, 5)
        p.lathe("strap", BEHIND @ at(x, y + 0.565, 0.031), [(0.008, -0.008), (0.011, 0.0), (0.008, 0.008)], 8)


def buttons(p, q, y, w):
    """HADDAD: one bead of metal from every pour he weighed, set in a rail."""
    for j in range(2):
        r = BEHIND @ at(0.0, y + 0.40 + j * 0.07, 0.008)
        p.box("tom_cane", r, (0.86, 0.040, 0.016), 0.003)
        for k in range(17):
            if q.random() < 0.88:
                m = q.choice(("steel", "steel", "dull", "copper", "tom_cast"))
                p.lathe(m, r @ at((k - 8) * 0.049, 0, 0.007, 0, FACE), [(0.0125, 0), (0.0120, 0.005), (0.008, 0.009), (0, 0.0105)], 10)
            else:
                p.lathe("shadow", r @ at((k - 8) * 0.049, 0, 0.0082, 0, FACE), [(0.011, 0), (0, 0.0002)], 10)


def reader(p, q, y, w, gone=(0.42, 0.56), mats=("tom_navy", "tom_moss", "strap", "tom_grey", "tom_rust", "tom_ochre", "tom_paint")):
    """Books are heavy, and stayed."""
    x = -1.01
    while x < -0.46:
        t, h, d = q.uniform(0.016, 0.044), q.choice((0.150, 0.175, 0.175, 0.205)) + q.uniform(-0.005, 0.005), q.uniform(0.085, 0.112)
        u = (x + 1.01) / 0.55
        if gone[0] < u < gone[1]:
            x += 0.05
            continue
        lean = q.uniform(8, 14) if gone[1] <= u < gone[1] + 0.09 else 0.0
        x += h * 0.20 if lean else 0.0
        book(p, w, x + t / 2, t, h, d, q.choice(mats), lean, 0.0, (0.105 - d) / 2)
        x += t + 0.0015


def stones(p, q, y, w):
    """TANAKA: three, off three different rocks, and room round them."""
    for k, (x, r, m) in enumerate(((-0.90, 0.030, "burnt"), (-0.75, 0.022, "tom_grey"), (-0.58, 0.026, "tom_rust"))):
        rows = []
        for i in range(1, 8):
            a = math.pi * i / 8
            rows.append([w @ Vector((x + r * math.sin(a) * math.cos(t * math.tau / 11) * (1.25 + 0.2 * noise.noise(Vector((t * 0.7, i * 0.6, k * 9)))), r * 0.72 * (1 - math.cos(a)) * 0.98, r * math.sin(a) * math.sin(t * math.tau / 11) * (1 + 0.25 * noise.noise(Vector((i, t * 0.5, k * 5)))))) for t in range(11)])
        skin(p, m, rows, smooth=True)


def fiddle(p, q, y, w):
    """ACHTERBERG: made from a crate and the lining of a wall. It is on the list of what to leave."""
    c = BEHIND @ at(0.06, y + 0.415, 0.020, 0, 0, 82)
    half = [(0.0, -0.180), (0.055, -0.176), (0.092, -0.150), (0.104, -0.110), (0.098, -0.072), (0.074, -0.044), (0.056, -0.034), (0.053, -0.004), (0.058, 0.024), (0.070, 0.036), (0.083, 0.066), (0.084, 0.100), (0.070, 0.136), (0.040, 0.156), (0.0, 0.160)]
    line = [c2.to_tuple()[:2] for c2 in curve([(a, b, 0) for a, b in half], 0.02)]
    line = line + [(-a, b) for a, b in reversed(line[1:-1])]
    loft_ = [[c @ Vector((a * k, b * k, z)) for a, b in line] for k, z in ((0.96, -0.018), (0.975, -0.015), (0.975, 0.015), (1.0, 0.0155), (1.0, 0.0190), (0.98, 0.0205), (0.6, 0.0265))]
    skin(p, "tom_cane", loft_)
    for s in (-1, 1):  # its two holes
        p.pipe("shadow", [c @ Vector((s * (0.030 + 0.006 * math.sin(t * 1.2)), -0.045 + 0.011 * t, 0.0262)) for t in range(6)], 0.0022, 0, 5)
        for k in range(2):
            p.lathe("tom_cane", c @ at(s * 0.026, 0.358 + k * 0.026 + (0.010 if s > 0 else 0), 0.018, 0, 0, 90), [(0, -0.013), (0.003, -0.012), (0.004, 0.006), (0.008, 0.013), (0, 0.016)], 7)
    loft(p, "strap", c @ up(0, 0.02, 0.031), [(0.030, 0.006, 0.002, 0.0), (0.022, 0.006, 0.002, 0.290)], n=2)
    loft(p, "tom_cane", c @ up(0, 0.15, 0.018), [(0.034, 0.024, 0.008, 0.0), (0.023, 0.020, 0.008, 0.05), (0.022, 0.018, 0.008, 0.17), (0.030, 0.026, 0.006, 0.19), (0.026, 0.024, 0.006, 0.25), (0.016, 0.014, 0.005, 0.275)], n=3)
    p.box("tom_cane", c @ at(0, -0.052, 0.034), (0.040, 0.004, 0.026), 0.001)
    loft(p, "strap", c @ up(0, -0.172, 0.033), [(0.016, 0.005, 0.002, 0.0), (0.030, 0.006, 0.002, 0.075)], n=2)
    for k in range(4):  # one string has let go in a hundred years, and curled
        x = (k - 1.5) * 0.0065
        if k != 3:
            p.tube("steel", c @ Vector((x * 1.1, -0.10, 0.0375)), c @ Vector((x * 1.2, -0.052, 0.0475)), 0.0006, 4)
            p.tube("steel", c @ Vector((x * 1.2, -0.052, 0.0475)), c @ Vector((x * 0.7, 0.315, 0.036)), 0.0006, 4)
        else:
            p.pipe("steel", [c @ Vector((x + 0.016 * math.sin(t) * t / 9, -0.10 + 0.012 * t, 0.040 + 0.010 * math.cos(t * 1.7))) for t in range(10)], 0.0006, 0, 4)
    p.pipe("tom_cane", [BEHIND @ Vector((-0.34, y + 0.585, 0.020)), BEHIND @ Vector((0.05, y + 0.592, 0.026)), BEHIND @ Vector((0.40, y + 0.585, 0.020))], 0.0038, 0.3, 6)
    p.box("tom_sheet", BEHIND @ at(0.03, y + 0.576, 0.022), (0.70, 0.0012, 0.006), 0)
    for x, v in ((-0.27, 0.570), (0.34, 0.570), (0.22, 0.490), (-0.05, 0.345), (0.10, 0.345)):
        p.pipe("tom_cast", [BEHIND @ Vector((x, y + v, 0.0)), BEHIND @ Vector((x, y + v, 0.046)), BEHIND @ Vector((x, y + v + 0.022, 0.050))], 0.0035, 0.01, 6)


def quiet(p, q, y, w):
    """NOVAK, over the drawers of somebody who came in at four: wadding on every side."""
    quilt(p, BEHIND, 0.06, y + 0.30, 0.92, 0.42, 5, 0.23, 0.030, mat="quilt_old", z=0.006, sag=0.01, fine=1.2)
    quilt(p, at(FOOT + 0.004, 0, 0, -90), 0.0, y + 0.28, 0.72, 0.40, 6, 0.24, 0.028, mat="quilt_grey", z=0.004, sag=0.01, fine=1.2)


def wired(p, q, y, w):
    """DUARTE: a second lamp and a fan, off the first lamp's wires, joints and all."""
    c = BEHIND @ at(0.10, y + 0.52, 0.0)
    p.box("tom_cane", c @ at(0, 0, 0.006), (0.14, 0.16, 0.012), 0.002)
    p.lathe("tom_cast", c @ at(0, 0, 0.012, 0, FACE), [(0.030, 0), (0.030, 0.030), (0.022, 0.040), (0.008, 0.042), (0.006, 0.062), (0, 0.062)], 14)
    for k in range(3):
        b = c @ at(0, 0, 0.062) @ at(0, 0, 0, 0, 0, k * 120 + 17) @ at(0.045, 0, 0, 0, 28)
        loft(p, "dull", b, [(0.060, 0.040, 0.016, -0.001), (0.060, 0.040, 0.016, 0.001)], n=3)
    for r in (0.045, 0.070, 0.088):
        p.pipe("steel", [c @ Vector((r * math.cos(t * math.tau / 24), r * math.sin(t * math.tau / 24), 0.082 - r * 0.15)) for t in range(25)], 0.0018, 0, 5)
    for k in range(4):
        a = k * math.tau / 4 + 0.4
        p.pipe("steel", [c @ Vector((0.034 * math.cos(a), 0.034 * math.sin(a), 0.020)), c @ Vector((0.088 * math.cos(a), 0.088 * math.sin(a), 0.045)), c @ Vector((0.088 * math.cos(a), 0.088 * math.sin(a), 0.069)), c @ Vector((0.030 * math.cos(a), 0.030 * math.sin(a), 0.078))], 0.0018, 0.012, 5)
    d = BEHIND @ at(0.44, y + 0.60, 0.0)
    p.lathe("tom_cast", d @ at(0, 0, 0, 0, FACE), [(0.030, 0), (0.030, 0.006), (0.014, 0.010), (0.014, 0.034), (0, 0.034)], 14)
    p.lathe("strip_dead", d @ at(0, 0, 0.034, 0, FACE), [(0.013, 0), (0.026, 0.018), (0.030, 0.036), (0.022, 0.056), (0, 0.064)], 14)
    p.pipe("cable_pale", [Vector((HEAD + 0.02, y + 0.42, 0.10)), Vector((HEAD + 0.02, y + 0.60, 0.02)), Vector((HEAD + 0.03, y + 0.645, -0.40)), BEHIND @ Vector((-0.40, y + 0.640, 0.006)), BEHIND @ Vector((0.10, y + 0.634, 0.006)), BEHIND @ Vector((0.44, y + 0.640, 0.006)), d @ Vector((0, 0.028, 0.006))], 0.0036, 0.05, 6)
    p.tube("cable_pale", BEHIND @ Vector((0.10, y + 0.634, 0.006)), c @ Vector((0, 0.030, 0.020)), 0.0032, 6)
    for x in (-0.62, -0.30, 0.02, 0.27):
        p.box("tag_yellow", BEHIND @ at(x, y + 0.638, 0.007), (0.022, 0.016, 0.010), 0.003)


def gutter(p, q, y, w):
    """OYELARAN: half a pipe with earth in it, under what light there was. What grew in it is still tied to its strings."""
    c = BEHIND @ at(0.06, y + 0.24, 0.050)
    n = 8
    line = [(0.046 * math.cos(math.pi + math.pi * k / n), 0.046 * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)] + [(0.0425 * math.cos(-math.pi * k / n), 0.0425 * math.sin(-math.pi * k / n)) for k in range(n + 1)]
    skin(p, "tom_white", [[c @ Vector((x, v, u)) for u, v in line] for x in (-0.36, 0.36)])
    for x in (-0.36, 0.36):
        p.lathe("tom_white", c @ at(x, 0, 0, 0, 0, 90), [(0, -0.002), (0.045, -0.002), (0.045, 0.002), (0, 0.002)], 14)
    p.box("burnt", c @ at(0, -0.014, 0), (0.715, 0.008, 0.080), 0.002)
    for x in (-0.25, 0.25):
        p.box("tom_cast", c @ at(x, -0.030, -0.028), (0.020, 0.040, 0.046), 0.003)
    for k in range(6):
        x = -0.29 + 0.115 * k
        if k == 3:
            continue
        top = 0.30 + 0.04 * (k % 3)
        p.tube("strap", c @ Vector((x, -0.012, 0)), c @ Vector((x + 0.01, 0.40, -0.044)), 0.0009, 4)
        p.pipe("tom_ochre", [c @ Vector((x + 0.010 * math.sin(t * 1.4 + k), -0.012 + top * t / 7, -0.040 * (t / 7) * top / 0.4 + 0.004 * math.cos(t * 2))) for t in range(8)], 0.0022, 0, 5)
        for t in range(2, 7):
            a = t * 2.4 + k
            b = c @ at(x + 0.010 * math.sin(t * 1.4 + k), -0.012 + top * t / 7, -0.040 * (t / 7) * top / 0.4, math.degrees(a) if abs(math.sin(a)) > 0.5 else 0, 50) @ at(0, -0.022, 0.004)
            loft(p, "tom_ochre", b, [(0.018, 0.044, 0.009, 0.0), (0.012, 0.036, 0.006, 0.0022)], n=2)


def beast(p, w, x, z, long, high, legs, neck, turn=0.0, mat="tom_cast"):
    """A small animal, cast in sand from something whittled."""
    c = w @ at(x, 0, z, turn)
    loft(p, mat, c @ at(-long / 2, high * 0.62, 0, 90), [(0.010, 0.012, 0.004, 0.0), (0.017, 0.020, 0.007, long * 0.12), (0.016, 0.018, 0.007, long * 0.55), (0.018, 0.022, 0.008, long * 0.85), (0.010, 0.012, 0.004, long)], n=3)
    for s in (-1, 1):
        for a in (-0.36, 0.36):
            loft(p, mat, c @ up(a * long, 0, s * 0.0055), [(0.0062, 0.0062, 0.002, 0.0), (0.0055, 0.0055, 0.002, legs)], n=2)
    loft(p, mat, c @ at(long * 0.42, high * 0.62, 0, 0, -90), [(0.012, 0.011, 0.004, 0.0, 0.0, 0.0), (0.008, 0.008, 0.003, neck, neck * 0.35, 0.0), (0.017, 0.008, 0.003, neck + 0.004, neck * 0.35 + 0.006, 0.0), (0.014, 0.007, 0.003, neck + 0.012, neck * 0.35 + 0.006, 0.0)], n=2)


def childs(p, q, y, w):
    """KIM: somebody small slept here. A rail that lets down, drawings at the height of a head on a pillow, and a herd with one gone from it."""
    for x in (-0.42, 0.34):
        p.tube("tom_cast", (x, y - 0.02, 0.440), (x, y + 0.245, 0.440), 0.0075, 8)
    for h in (0.105, 0.245):
        p.pipe("tom_cast", [Vector((-0.44, y + h, 0.440)), Vector((0.36, y + h, 0.440))], 0.0075, None, 8)
    for k in range(6):
        p.tube("tom_cast", (-0.31 + 0.108 * k, y - 0.01, 0.440), (-0.31 + 0.108 * k, y + 0.245, 0.440), 0.0045, 6)
    for k, (n, x, h, t) in enumerate((("crayon1", -0.28, 0.33, 3), ("crayon3", 0.02, 0.36, -4), ("crayon2", 0.31, 0.31, 2))):
        mark(p, BEHIND @ at(x, y + h, 0.002), n, 0.185, t)
    for x, long, high, legs, neck, t in ((-0.985, 0.070, 0.052, 0.030, 0.024, 8), (-0.885, 0.052, 0.036, 0.020, 0.010, -20), (-0.795, 0.062, 0.070, 0.042, 0.046, 15), (-0.585, 0.044, 0.030, 0.016, 0.008, 160), (-0.505, 0.066, 0.048, 0.026, 0.016, 5)):
        beast(p, w, x, 0.0, long, high, legs, neck, t)
    p.lathe("tom_paint", w @ at(-0.690, 0, 0), [(0.030, 0.0004), (0, 0.0006)], 14)  # and where that one stood, no dust


def rolls(p, q, y, w):
    """FERRARI: tools in a roll, each in its own pocket, and two pockets empty. Tools were on the list of what to take."""
    c = BEHIND @ at(0.02, y + 0.42, 0.006)
    loft(p, "strap", c, [(0.62, 0.27, 0.01, 0.0), (0.62, 0.27, 0.01, 0.004)], n=2)
    loft(p, "tom_moss", c @ at(0, -0.055, 0.004), [(0.62, 0.16, 0.01, 0.0), (0.612, 0.152, 0.01, 0.012)], n=2)
    for k in range(9):
        x = -0.27 + 0.0675 * k
        p.box("binding", c @ at(x - 0.034, -0.055, 0.0165), (0.003, 0.152, 0.0012), 0)
        if k in (2, 3, 6, 7, 8):
            continue
        r = 0.006 + 0.002 * (k % 3)
        p.lathe("steel", c @ at(x, 0.020 + 0.012 * (k % 2), 0.011), [(0, -0.05), (r, -0.05), (r, 0.030), (r * 1.7, 0.034), (r * 1.7, 0.060), (0, 0.062)], 8)
    for x in (-0.29, 0.29):
        button(p, c, x, 0.118, 0.004)


def medic(p, q, y, w):
    """WALSH: a small green-lidded box within reach of a hand in the dark, and a bell on a cord to whoever was next."""
    c = w @ at(-0.80, 0.055, 0)
    loft(p, "tom_white", c @ at(0, 0, -0.052), [(0.24, 0.11, 0.012, 0.0), (0.24, 0.11, 0.012, 0.100), (0.232, 0.102, 0.010, 0.104)], n=3)
    mark(p, c @ at(0, 0.006, 0.0525), "aid", 0.056)
    p.box("steel", c @ at(0.10, 0.02, 0.055), (0.014, 0.034, 0.006), 0.0015)
    b = BEHIND @ at(0.50, y + 0.60, 0.036)
    p.lathe("tom_cast", b, [(0.0, 0.0), (0.012, -0.002), (0.017, -0.018), (0.024, -0.038), (0.030, -0.044), (0.027, -0.044), (0.015, -0.020), (0, -0.010)], 14)
    p.pipe("tom_cast", [BEHIND @ Vector((0.50, y + 0.622, 0.0)), BEHIND @ Vector((0.50, y + 0.622, 0.036)), BEHIND @ Vector((0.50, y + 0.598, 0.036))], 0.0035, 0.012, 6)
    p.pipe("strap", [b @ Vector((0, -0.02, 0)), b @ Vector((0.004, -0.10, 0.006)), b @ Vector((-0.05, -0.22, 0.012)), BEHIND @ Vector((0.40, y + 0.28, 0.012)), BEHIND @ Vector((0.40, y + 0.28, 0.0))], 0.0018, 0.03, 5)


def mat_roll(p, q, y, w):
    """IBRAHIM: a small rug, rolled, in two loops of strap."""
    c = BEHIND @ at(0.04, y + 0.36, 0.060, 0, 0, 90)
    rows = []
    for k in range(41):
        a, r = k * 0.62, 0.014 + 0.00092 * k
        rows.append((r * math.cos(a), r * math.sin(a)))
    slot_ = [(r[0], r[1]) for r in rows]
    thick = [(x * 1.055 + 0.0008, y_ * 1.055) for x, y_ in slot_]
    skin(p, "tom_rust", [[c @ Vector((a, h, b)) for a, b in slot_ + thick[::-1]] for h in (-0.33, 0.33)])
    for h in (-0.2, 0.2):
        p.lathe("strap", c @ at(0, h, 0), [(0.0545, -0.014), (0.0565, -0.013), (0.0565, 0.013), (0.0545, 0.014)], 18)
        p.box("strap", c @ at(0, h, -0.056), (0.03, 0.028, 0.012), 0.002)
    for h in (-0.33, 0.33):
        for k in range(9):
            a = k * 0.70
            p.box("tom_ochre", c @ at(0.042 * math.cos(a), h + math.copysign(0.014, h), 0.042 * math.sin(a)), (0.003, 0.030, 0.003), 0)


PIECES = {0: (0.0125, 0.026), 1: (0.0125, 0.034), 2: (0.013, 0.040), 3: (0.014, 0.047)}


def man(p, c, kind, dark):
    """One of the set: turned from bar, no two quite the same height; the dark ones were blacked over a lamp."""
    r, h = PIECES[kind]
    mat = "cast_dark" if dark else "tom_cast"
    p.lathe(mat, c, [(0, 0), (r, 0), (r, 0.004), (r * 0.72, 0.008), (r * 0.42, h * 0.55), (r * (0.62 if kind != 1 else 0.85), h * 0.72), (r * (0.55, 0.85, 0.36, 0.62)[kind], h * 0.92), (r * 0.18, h), (0, h * (1.0 if kind != 1 else 0.90))], 9)


def chess(p, q, y, w):
    """PETROV, over CHAUDHRY's head and with him: a board on two chains, let down between them. It is somebody's move."""
    c = at(0.20, y + 0.235, -0.250)
    p.box("tom_cane", c, (0.33, 0.012, 0.33), 0.002)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                p.box("strap", c @ at((i - 3.5) * 0.038, 0.0062, (j - 3.5) * 0.038), (0.037, 0.0008, 0.037), 0)
    for s in (-1, 1):
        for t in (-1, 1):
            p.tube("steel", c @ Vector((s * 0.158, 0.004, t * 0.158)), Vector((0.20 + s * 0.158, y + (0.905 if y == LOW else 0.505), -0.250 + t * 0.158)), 0.0014, 5) if y == LOW else p.tube("tom_cast", c @ Vector((s * 0.15, 0, t * 0.15)), c @ Vector((s * 0.15, -0.21, t * 0.15)), 0.006, 7)
    for i, j, k, d in ((0, 0, 1, 0), (6, 0, 3, 0), (5, 0, 1, 0), (0, 1, 0, 0), (1, 1, 0, 0), (5, 1, 0, 0), (6, 2, 0, 0), (2, 3, 2, 0), (3, 3, 0, 0), (4, 4, 0, 0), (3, 4, 0, 1), (6, 7, 3, 1), (3, 7, 1, 1), (5, 6, 0, 1), (6, 6, 0, 1), (7, 5, 0, 1), (4, 5, 2, 1), (0, 6, 0, 1), (1, 5, 0, 1), (2, 6, 2, 1)):
        man(p, c @ at((i - 3.5) * 0.038 + q.uniform(-0.003, 0.003), 0.0066, (j - 3.5) * 0.038 + q.uniform(-0.003, 0.003)), k, d)
    mark(p, BEHIND @ at(0.20, y + 0.43, 0.002), "note_move", 0.045, -2)


def taken(p, q, y, w):
    """CHAUDHRY: the ones that are out of the game, in the order they went."""
    for k, (kind, d) in enumerate(((0, 0), (0, 1), (2, 0), (2, 1), (0, 1), (1, 0), (0, 0), (0, 1), (2, 0), (3, 0), (3, 1))):
        man(p, w @ at(-0.98 + 0.040 * k, 0, 0.012 * (-1) ** k), kind if k < 9 else 1, d)
    cup(p, w, -0.50, 0.0, 200)


def spools(p, q, y, w):
    """LAMB: mended for sixty. What was left of the thread, by colour."""
    for k in range(10):
        c = w @ at(-1.00 + 0.055 * k, 0, 0.018 * (-1) ** k)
        m = ("tom_navy", "tom_rust", "lagging", "tom_moss", "tom_ochre", "tom_grey", "tom_sheet", "strap", "tom_navy", "tom_rust")[k]
        full = q.uniform(0.012, 0.019)
        p.lathe("tom_cane", c, [(0, 0), (0.021, 0), (0.021, 0.005), (0.009, 0.007), (0.009, 0.049), (0.021, 0.051), (0.021, 0.056), (0, 0.056)], 10)
        p.lathe(m, c, [(0.009, 0.007), (full, 0.008), (full, 0.048), (0.009, 0.049)], 12)


def tally(p, q, y, w):
    """ESTEVEZ kept count of what he poured, and Brandt of nothing."""
    mark(p, BEHIND @ at(0.02, y + 0.36, 0.002), "castings", 0.20, 1)
    for k in range(5):
        c = w @ at(-0.96 + 0.10 * k, 0, 0)
        loft(p, ("tom_cast", "dull", "copper", "tom_cast", "dull")[k], c @ up(), [(0.052, 0.040, 0.004, 0.0), (0.044, 0.032, 0.004, 0.018 + 0.004 * (k % 3)), (0.040, 0.028, 0.003, 0.020 + 0.004 * (k % 3))], n=2)


def lanterns(p, q, y, w):
    """NGUYEN: cut from wrapping, folded, strung over the bed for a day that was kept here every year."""
    line = [BEHIND @ Vector((-0.36 + 0.10 * t, y + 0.60 - 0.055 * math.sin(math.pi * t / 8), 0.055)) for t in range(9)]
    p.pipe("strap", [BEHIND @ Vector((-0.36, y + 0.60, 0.0)), *line, BEHIND @ Vector((0.44, y + 0.60, 0.0))], 0.0012, 0.0, 4)
    for k, m in ((1, "tom_ochre"), (3, "tom_rust"), (4, "tom_sheet"), (5, "tom_ochre"), (7, "tom_moss")):
        c = Vector(line[k])
        n, h, r = 10, 0.095, 0.030
        rows = []
        for i in range(7):
            v = i / 6
            rows.append([Vector((c.x + (0.012 + r * math.sin(math.pi * v) ** 0.8 * (1 if j % 2 else 0.80)) * math.cos(j * math.tau / (n * 2)), c.y - 0.008 - h * v, c.z + (0.012 + r * math.sin(math.pi * v) ** 0.8 * (1 if j % 2 else 0.80)) * math.sin(j * math.tau / (n * 2)))) for j in range(n * 2)])
        skin(p, m, rows)


def razor(p, q, y, w):
    """BRANDT: a mirror on a pin, a brush, a cup. Everything squared to the edge of the shelf."""
    c = BEHIND @ at(-0.16, y + 0.46, 0.010)
    bezel(p, "tom_cast", c, (0.19, 0.25, 0.020), (0.165, 0.225, 0.012), 0.010, 0.003, n=3)
    p.box("steel", c @ at(0, 0, 0.004), (0.168, 0.228, 0.002), 0)
    cup(p, w, -0.96, 0, 90)
    b = w @ at(-0.84, 0, 0)
    p.lathe("tom_cane", b, [(0, 0), (0.015, 0), (0.012, 0.018), (0.016, 0.034), (0.014, 0.042), (0, 0.042)], 12)
    p.lathe("lagging", b, [(0.012, 0.042), (0.020, 0.080), (0.010, 0.094), (0, 0.095)], 12)
    p.box("tom_cast", w @ at(-0.72, 0.006, 0), (0.11, 0.012, 0.022), 0.003)


def paint_pot(p, q, y, w):
    """KAMARA: who got as far with the lake as this. The pots are dry; the black was opened last, for a board."""
    for x, r, h, m, z in ((-0.99, 0.036, 0.085, "tom_cast", 0.0), (-0.905, 0.034, 0.075, "dull", 0.008), (-0.825, 0.036, 0.085, "tom_cast", -0.006), (-0.74, 0.030, 0.060, "dull", 0.0)):
        c = w @ at(x, 0, z)
        p.lathe(m, c, [(0, 0), (r, 0), (r, h), (r - 0.002, h), (r - 0.002, h * 0.5), (0, h * 0.5)], 14)
        p.lathe({-0.99: "tom_navy", -0.905: "tom_moss", -0.825: "tom_sheet", -0.74: "burnt"}[x], c, [(r - 0.003, h * 0.52), (0, h * 0.52)], 12)
    p.lathe("cast_dark", w @ at(-0.62, 0.0, 0.01), [(0, 0), (0.040, 0), (0.040, 0.010), (0.037, 0.011), (0, 0.010)], 14)
    for k in range(4):
        a = w @ at(-0.905, 0.070, 0.008) @ at(0, 0, 0, k * 80, 0, 8 + 5 * k)
        p.tube("tom_cane", a @ Vector((0, -0.03, 0)), a @ Vector((0, 0.10, 0)), 0.0036, 6)
        p.lathe("steel", a @ at(0, 0.108, 0), [(0.0040, -0.012), (0.0046, 0.0), (0.0042, 0.010)], 7)
        p.lathe("strap", a @ at(0, 0.118, 0), [(0.0042, 0.0), (0.0052, 0.012), (0.001, 0.030)], 7)
    p.tube("tom_cane", w @ Vector((-0.67, 0.004, 0.040)), w @ Vector((-0.53, 0.012, 0.028)), 0.0040, 6)
    p.lathe("burnt", fit.aim(w @ Vector((-0.53, 0.012, 0.028)), w @ Vector((-0.50, 0.013, 0.025))), [(0.0048, -0.014), (0.0056, 0.004), (0.001, 0.018)], 7)
    mark(p, BEHIND @ at(-0.42, y + 0.25, 0.002), "lake", 0.20, -2.5)


def birds(p, q, y, w):
    """DOYLE: a wire, and on it whatever flew."""
    for k in range(4):
        x, h = -0.25 + 0.21 * k, 0.50 - 0.05 * (k % 2)
        c = BEHIND @ at(x, y + h, 0.085, (30, -20, 70, 10)[k], 0, (6, -8, 12, 0)[k])
        p.tube("steel", c @ Vector((0, 0.008, 0)), BEHIND @ Vector((x, y + 0.70, 0.085)) if y > 1 else BEHIND @ Vector((x, y + 0.895, 0.085)), 0.0008, 4)
        loft(p, "tom_cane", c @ at(-0.055, 0, 0, 90), [(0.004, 0.004, 0.0015, 0.0), (0.016, 0.018, 0.007, 0.032), (0.018, 0.020, 0.008, 0.055), (0.011, 0.013, 0.005, 0.085), (0.003, 0.003, 0.001, 0.112)], n=3)
        for s in (-1, 1):
            loft(p, "tom_cane", c @ at(0.0, 0.006, s * 0.010, 0 if s > 0 else 180, -16), [(0.040, 0.004, 0.0015, 0.0), (0.032, 0.0035, 0.0015, 0.055, -0.010 * s, 0), (0.010, 0.002, 0.0008, 0.095, -0.026 * s, 0)], n=2)


def beads(p, q, y, w):
    """RAHMAN: a string of them over the lamp, and a bearing scratched on the shelf's edge."""
    c = Vector((HEAD + 0.055, y + 0.33, 0.10))
    for k in range(33):
        a = k * math.tau / 33
        p.lathe("tom_cane", at(c.x + 0.012 * math.cos(a * 2), c.y - 0.085 + 0.090 * math.cos(a), c.z + 0.034 * math.sin(a)), [(0, -0.0068), (0.0055, -0.004), (0.0068, 0), (0.0055, 0.004), (0, 0.0068)], 7)
    reader(p, q, y, w, (0.30, 1.0))


def teas(p, q, y, w):
    """YILMAZ: a small pot with a second pot on it, and the two glasses that went with them."""
    c = w @ at(-0.94, 0, 0)
    p.lathe("copper", c, [(0, 0), (0.040, 0), (0.052, 0.022), (0.046, 0.052), (0.034, 0.064), (0.036, 0.068), (0.030, 0.070), (0.040, 0.092), (0.034, 0.116), (0.024, 0.124), (0.006, 0.130), (0.008, 0.140), (0, 0.143)], 16)
    p.pipe("copper", [c @ Vector((0.046, 0.030, 0)), c @ Vector((0.074, 0.040, 0)), c @ Vector((0.084, 0.066, 0))], 0.0062, 0.016, 7)
    p.pipe("tom_cane", [c @ Vector((-0.036, 0.084, 0)), c @ Vector((-0.085, 0.092, 0))], 0.0065, None, 7)
    for x in (-0.80, -0.735):
        p.lathe("tom_white", w @ at(x, 0, 0.004), [(0, 0), (0.030, 0.002), (0.034, 0.006), (0.012, 0.007), (0.016, 0.008), (0.019, 0.026), (0.015, 0.042), (0.020, 0.060), (0.018, 0.060), (0.013, 0.042), (0.016, 0.026), (0, 0.012)], 12)
    ghosts(p, y, ("ghost7",), 41)


def dry_tree(p, q, y, w):
    """MORITA: a tree in a tin, a hand high, kept small on purpose for thirty years and then by nobody."""
    c = w @ at(-0.72, 0, 0)
    loft(p, "tom_paint", c @ up(), [(0.115, 0.075, 0.01, 0.0), (0.130, 0.090, 0.012, 0.034), (0.124, 0.084, 0.012, 0.034), (0.120, 0.080, 0.012, 0.028)], n=3)
    r = random.Random(8)

    def limb(a, way, long, fat, deep):
        b = a + way * long
        p.tube("strap", a, b, fat, 6)
        for _ in range(3 if deep else 0):
            limb(b - way * r.uniform(0, long * 0.4), (way + Vector((r.uniform(-1, 1), r.uniform(-0.1, 0.5), r.uniform(-0.8, 0.8)))).normalized(), long * 0.68, fat * 0.62, deep - 1)
    limb(c @ Vector((0, 0.026, 0)), Vector((0.45, 0.9, 0)).normalized(), 0.052, 0.0072, 3)


def drum(p, q, y, w):
    """ADEYEMI: a drum from a length of pipe, laced. The skin has gone slack."""
    c = BEHIND @ at(0.02, y + 0.42, 0.012, 0, FACE)
    p.lathe("tom_cane", c, [(0.105, 0.0), (0.118, 0.004), (0.118, 0.070), (0.112, 0.074)], 22)
    p.lathe("tom_sheet", c, [(0.121, 0.052), (0.121, 0.072), (0.116, 0.077), (0.060, 0.073), (0, 0.071)], 22)
    n = 12
    for k in range(n):
        a, b = k * math.tau / n, (k + 0.5) * math.tau / n
        for e in (b, b - math.tau / n):
            p.tube("strap", c @ Vector((0.1225 * math.cos(a), 0.054, 0.1225 * math.sin(a))), c @ Vector((0.1205 * math.cos(e), 0.008, 0.1205 * math.sin(e))), 0.0016, 4)
    p.pipe("strap", [BEHIND @ Vector((0.02, y + 0.60, 0.0)), BEHIND @ Vector((0.02, y + 0.60, 0.020)), BEHIND @ Vector((0.02, y + 0.538, 0.030))], 0.003, 0.012, 5)


def burnt_pot(p, q, y, w):
    """BLOM: Wednesday's. It was given back to him with a ribbon on it."""
    c = w @ at(-0.80, 0, 0.006)
    p.lathe("cast_dark", c, [(0, 0), (0.052, 0), (0.060, 0.008), (0.060, 0.072), (0.064, 0.076), (0.060, 0.076), (0.056, 0.072), (0.056, 0.010), (0, 0.008)], 18)
    p.lathe("burnt", c, [(0.0555, 0.014), (0.030, 0.022), (0, 0.016)], 12)
    p.lathe("tom_ochre", c, [(0.0605, 0.040), (0.0622, 0.041), (0.0622, 0.056), (0.0605, 0.057)], 18)
    for s in (-1, 1):
        loft(p, "tom_ochre", c @ at(s * 0.020, 0.048, 0.064, 0, 0, s * 18), [(0.034, 0.018, 0.007, 0.0), (0.030, 0.014, 0.006, 0.004)], n=2)
    p.tube("cast_dark", c @ Vector((0.058, 0.062, 0)), c @ Vector((0.19, 0.074, 0)), 0.0075, 7)


def charts(p, q, y, w):
    """SORENSEN: rolls in a rack made of rings, and one ring empty."""
    for k in range(4):
        z, h = 0.030 + 0.028 * (k % 2), y + 0.34 + 0.056 * k
        for x in (-0.24, 0.40):
            p.pipe("steel", [BEHIND @ Vector((x, h + 0.027 * math.cos(t * math.tau / 12), z + 0.027 * math.sin(t * math.tau / 12))) for t in range(13)], 0.0018, 0, 5)
            p.tube("steel", BEHIND @ Vector((x, h, 0.0)), BEHIND @ Vector((x, h, z - 0.027)), 0.0018, 5) if z > 0.04 else None
        if k != 2:
            r = 0.018 + 0.002 * k
            p.lathe("paper", BEHIND @ at(0.08 + q.uniform(-0.03, 0.03), h - 0.027 + r + 0.002, z, 0, 0, 90), [(r - 0.003, -0.37), (r, -0.37), (r, 0.37), (r - 0.003, 0.37), (r - 0.004, 0.33)], 12)


def line_of(p, q, y, w):
    """SANTOS: a line to dry things on, with pegs on it and a pair of socks nobody claimed."""
    a, b = BEHIND @ Vector((-0.40, y + 0.56, 0.09)), BEHIND @ Vector((0.94, y + 0.57, 0.09))
    line = [a + (b - a) * (t / 10) - Vector((0, 0.030 * math.sin(math.pi * t / 10), 0)) for t in range(11)]
    p.pipe("strap", [BEHIND @ Vector((-0.40, y + 0.56, 0)), *line, BEHIND @ Vector((0.94, y + 0.57, 0))], 0.0014, 0, 4)
    for k in (1, 2, 4, 5, 8):
        c = line[k]
        for s in (-1, 1):
            p.box("tom_cane", at(c.x, c.y + 0.002, c.z + s * 0.0042, 0, s * 4), (0.009, 0.058, 0.005), 0.001)
        if k in (4, 5):
            loft(p, "tom_grey", at(c.x, c.y - 0.012, c.z, 90 + 8 * k, 90), [(0.012, 0.075, 0.005, 0.0), (0.016, 0.078, 0.007, 0.10), (0.018, 0.074, 0.008, 0.19), (0.020, 0.100, 0.009, 0.215, 0, 0.014), (0.018, 0.150, 0.008, 0.245, 0, 0.040), (0.010, 0.130, 0.004, 0.262, 0, 0.044)], n=3)


def irons(p, q, y, w):
    """KOWALSKI: two weights that were billets, and a bar. On the list of what to leave, too."""
    for x in (-0.95, -0.62):
        c = w @ at(x, 0.034, 0.0, 0, FACE)
        for s in (-1, 1):
            p.lathe("cast_dark", c @ at(0, s * 0.036, 0), [(0, -0.016), (0.030, -0.016), (0.034, -0.012), (0.034, 0.012), (0.030, 0.016), (0, 0.016)], 8)
        p.lathe("steel", c, [(0.0095, -0.03), (0.0105, 0.0), (0.0095, 0.03)], 10)


def tapes(p, q, y, w):
    """PRICE and another shared this one and did not like each other: a line down the middle of everything."""
    p.box("tag_yellow", BEHIND @ at(0.0, y + 0.34, 0.0008), (0.028, 0.64, 0.0010), 0)
    p.box("tag_yellow", w @ at(-0.73, 0.0004, 0), (0.024, 0.0010, 0.118), 0)
    reader(p, q, y, w, (0.0, 0.60))
    cup(p, w, -0.95, 0, 40, "tom_cast")
    ghosts(p, y, ("ghost1",), 77)


def bare(p, q, y, w):
    """Nothing, and there never was much."""
    mark(p, BEHIND @ at(0.30, y + 0.40, 0.002), "note_wake", 0.040, 2)


def pictures(*names):
    def put(p, q, y, w):
        ghosts(p, y, names, len(names[0]) + len(names))
    return put


def shelf_of(p, q, y, w):
    reader(p, q, y, w, (0.62, 0.74))
    ghosts(p, y, ("ghost4",), 13)


# By who it was, in the order of mill/mill_homes.gd's NAMES: what they left, their wool, what became of their curtain (tied back at the foot, at the
# head, half drawn, drawn, gone), their lamp, their locker, and pillows.
WHO = {
    "OKAFOR": (rope_work, "tom_grey", "foot", 0, 0), "LINDQVIST": (pictures("ghost1", "ghost3", "ghost2"), "tom_navy", "foot", 1, 1),
    "REYES": (cooks, "tom_moss", "head", 0, 0), "HADDAD": (buttons, "tom_grey", "gone", 0, 2),
    "MBEKI": (reader, "tom_navy", "foot", 0, 0), "TANAKA": (stones, "tom_grey", "foot", 1, 0),
    "PRICE": (tapes, "tom_grey", "half", 0, 1), "SORENSEN": (charts, "tom_navy", "foot", 0, 0),
    "ACHTERBERG": (fiddle, "tom_rust", "foot", 0, 3), "NOVAK": (quiet, "tom_moss", "half", 1, 0),
    "DUARTE": (wired, "tom_grey", "gone", 2, 1), "OYELARAN": (gutter, "tom_moss", "foot", 0, 0),
    "KIM": (childs, "tom_ochre", "foot", 0, 0), "FERRARI": (rolls, "tom_grey", "head", 0, 2),
    "WALSH": (medic, "tom_grey", "foot", 0, 0), "IBRAHIM": (mat_roll, "tom_navy", "foot", 1, 0),
    "PETROV": (chess, "tom_grey", "head", 0, 3), "CHAUDHRY": (taken, "tom_rust", "foot", 0, 0),
    "LAMB": (spools, "patch", "foot", 0, 0), "ESTEVEZ": (tally, "tom_grey", "foot", 2, 1),
    "NGUYEN": (lanterns, "tom_navy", "foot", 0, 0), "BRANDT": (razor, "tom_grey", "foot", 0, 0),
    "KAMARA": (paint_pot, "", "foot", 0, 1), "SILVA": (pictures("ghost5", "ghost8"), "tom_moss", "head", 1, 0),
    "DOYLE": (birds, "tom_grey", "gone", 0, 0), "RAHMAN": (beads, "tom_moss", "foot", 0, 3),
    "HOLT": (shelf_of, "tom_rust", "foot", 0, 0), "YILMAZ": (teas, "tom_grey", "half", 0, 0),
    "COHEN": (bare, "tom_navy", "drawn", 0, 0), "ABARA": (pictures("ghost2", "ghost6", "ghost7"), "tom_grey", "foot", 0, 1),
    "FOURNIER": (reader, "tom_grey", "head", 2, 0), "GILL": (stones, "patch", "foot", 0, 0),
    "MORITA": (dry_tree, "tom_navy", "foot", 0, 0), "SANTOS": (line_of, "tom_grey", "foot", 0, 2),
    "VANCE": (bare, "bare", "gone", 1, 1), "KOWALSKI": (irons, "tom_grey", "foot", 0, 0),
    "ADEYEMI": (drum, "tom_ochre", "foot", 0, 0), "BLOM": (burnt_pot, "tom_moss", "head", 0, 3),
    "TORRES": (rolls, "tom_navy", "foot", 0, 1), "QUILL": (bare, "tom_grey", "foot", 2, 0),
}
LAST_BED = 11  # the one that was never made: Kamara's, and the droid's next
SHARED = {"PRICE": 0, "KIM": 1, "OKAFOR": 2, "TANAKA": 3, "WALSH": 4, "SORENSEN": 5, "LAMB": 6, "DOYLE": 7, "COHEN": 8, "SANTOS": 9, "TORRES": 10, "QUILL": 11, "DUARTE": 12, "HADDAD": 13, "FOURNIER": 14, "GILL": 15, "BRANDT": 16, "NGUYEN": 17, "ABARA": 18, "HOLT": 19}


def patchwork(p, y, seed):
    """Made of what sixty people had worn out."""
    q = random.Random(seed)
    slot = [p._slot(m) for m in ("tom_navy", "tom_rust", "tom_moss", "tom_grey", "tom_ochre", "tom_sheet", "tom_tick")]
    first = len(p.bm.faces)
    drawn(p, "tom_grey", y, -0.46, 1.012, seed, thick=0.002, rumple=0.0030)
    p.bm.faces.ensure_lookup_table()
    pick = {}
    for f in p.bm.faces[first:]:
        c = f.calc_center_median()
        key = (int((c.x + 2) / 0.148), int((c.z + 2) / 0.142))
        f.material_index = slot[pick.setdefault(key, q.randrange(len(slot)))]


def bunk(b):
    """One pair of berths of the forty, and the two people whose it was."""
    r, k = divmod(b, IN_ROW)
    p, q = Raw(f"HomeBunk{b:02d}"), random.Random(b * 31 + 7)
    carcass(p, q, b)
    for n, y in ((b * 2, LOW), (b * 2 + 1, HIGH_)):
        name = NAMES[n]
        left, wool, hung, lamp, cupboard = WHO[name]
        empty = b == LAST_BED and y == LOW
        bedding(p, n * 5 + 1, y, not empty and wool not in ("patch",), wool if wool.startswith("tom") else "tom_grey", 1 if n % 7 else 2, wool == "bare")
        if wool == "patch":
            patchwork(p, y, n)
            drawn(p, "tom_sheet", y, -0.66, -0.36, n + 3, line=[(z * 1.004, h + 0.0065) for z, h in LINE[2:-2]], end=0.0, rumple=0.0010)
        reading(p, q, y, lamp)
        w = shelf(p, y)
        locker(p, q, y, cupboard)
        left(p, q, y, w)
        top, mat = y + (0.86 if y == LOW else 0.50), ("tom_ochre", "curtain", "tom_moss", "curtain", "tom_ochre", "tom_navy")[(n * 5 + r) % 6]
        foot = y + 0.030
        if hung == "foot":
            drape(p, mat, 0.885, 1.050, top, foot, n, (y + 0.30, 1.035), width=1.3)
        elif hung == "head":
            drape(p, mat, -1.050, -0.870, top, foot, n, (y + 0.32, -1.035), width=1.3)
        elif hung == "half":
            drape(p, mat, 0.18, 1.045, top, foot, n)
        elif hung == "drawn":
            drape(p, mat, -1.045, 1.045, top, foot, n, gone=(5,))
        else:  # the rings only, all at one end
            for j in range(5):
                p.lathe("tom_cast", at(1.02 - 0.012 * j, top + 0.001, 0.440, 0, 0, 90 + 6 * (j % 3)), [(0.0135, -0.0015), (0.016, 0.0), (0.0135, 0.0015)], 9)
        if name in SHARED:  # the other one's name, on tape
            mark(p, at(-0.235, y - 0.082, 0.4565, 0, 0, q.uniform(-2.5, 2.5)), f"t_{SHARED[name]}", 0.040)
    mark(p, at(1.0735, 1.60, 0.4575), f"b{b + 1}", 0.030)
    for s in (-1, 1):
        mark(p, at(s * 1.0805, 0, 0, 90 * s) @ at(s * 0.30, 1.84, 0.003), f"b{b + 1}", 0.085)
    if r in (1, 2):  # its back is to the aisle that the next row looks out on
        backs(p, at(0, 0, -0.449, 180), b, q)
    if b % 3 == 1:
        mark(p, at(-0.52, 0.15, 0.402), ("kick", "kick2")[b % 2], 0.17)
    small(p)
    return p.done()


def backs(p, w, b, q):
    """What a row has on the back of it, for whoever sleeps across the way. `w` looks out; there is a hand's breadth."""
    k = b % 10
    n = 6
    for x in ((-0.72, 0.72) if k % 2 else (0.72,)):  # coats went to the lock; what one slept in hung here
        p.box("tom_cast", w @ at(x, 1.70, 0.012), (0.46, 0.030, 0.010), 0.002)
        for j in range(n):
            peg(p, w, x + (j - (n - 1) / 2) * 0.074, 1.70, 0.016, 0.044)
    if k in (1, 6, 8):
        shirt(p, w @ at(0.72 + 0.037, 1.68, 0.03), k, ("tom_sheet", "tom_ochre", "tom_grey")[k % 3])
    if k == 5:  # and two that were left, for they were nobody's size
        shirt(p, w @ at(0.72 - 0.111, 1.68, 0.03), 5, "tom_navy", True)
        shirt(p, w @ at(0.72 + 0.111, 1.68, 0.03), 14, "tom_moss", True)
    if k == 9:
        shirt(p, w @ at(-0.72 - 0.037, 1.68, 0.03), 23, "tom_grey", True)
    if k % 2:  # one put out a hand here in the dark, to go round
        mark(p, w @ at(-1.008, 1.30, 0.0045), "push1", 0.46), mark(p, w @ at(1.012, 1.22, 0.0045, 0, 0, 180), "push2", 0.42)
    if k in (0, 3, 7):
        quilt(p, w, 0.0, 1.10, 0.98, 1.22, b * 3 + 1, 0.33, 0.034, mat=("quilt_grey", "quilt_old", "quilt_grey")[k % 3], z=0.016, sag=0.012, fine=1.4)
    if k in (2, 5, 9):  # a board with a cord across it, for whatever came for one
        loft(p, "tom_paint", w @ at(0.0, 1.40, 0.008), [(0.62, 0.46, 0.02, 0.0), (0.62, 0.46, 0.02, 0.012), (0.61, 0.45, 0.018, 0.014)], n=3)
        for a in (-1, 1):
            p.tube("strap", w @ Vector((-0.29, 1.40 + a * 0.19, 0.0245)), w @ Vector((0.29, 1.40 - a * 0.19, 0.0245)), 0.0024, 5)
        for x, y in ((-0.29, 0.19), (0.29, 0.19), (-0.29, -0.19), (0.29, -0.19), (0, 0)):
            button(p, w, x, 1.40 + y, 0.024, 0.008)
        mark(p, w @ at(-0.15, 1.44, 0.022), ("turnsheet", "rota", "ghost5")[k % 3], 0.17, 3)
        mark(p, w @ at(0.17, 1.36, 0.022), ("ghost3", "crayon2", "ghost6")[k % 3], 0.13, -4)
    if k in (4, 6):
        mark(p, w @ at(-0.10, 1.35, 0.004), ("crayon1", "note_back")[k == 6], 0.20 if k == 4 else 0.055, -3)
    if k in (1, 7):
        for j in range(3):  # stools that fold, on two hooks
            c = w @ at(-0.62, 0.62, 0.020 + 0.017 * j)
            loft(p, "tom_cane", c @ at(0, 0.17, 0), [(0.34, 0.12, 0.02, -0.005), (0.34, 0.12, 0.02, 0.005)], n=3)
            for s in (-1, 1):
                p.tube("tom_cast", c @ Vector((s * 0.13, 0.20, 0)), c @ Vector((-s * 0.13, -0.26, 0)), 0.0075, 7)
        for s in (-1, 1):
            p.pipe("tom_cast", [w @ Vector((-0.62 + s * 0.06, 0.735, 0.0)), w @ Vector((-0.62 + s * 0.06, 0.735, 0.074)), w @ Vector((-0.62 + s * 0.06, 0.760, 0.080))], 0.005, 0.012, 6)


def shirt(p, w, seed, mat, coat=False):
    """A nightshirt on its peg by the loop in its collar: thin, all of it fallen into folds that start from there, and its sleeves with it. Or a coat, that
    is longer and thicker and falls in fewer."""
    q, n = random.Random(seed), 84
    def hang(top, half, deep, long, many, lean, lag):
        a0, b0, rows = q.uniform(0, 6), q.uniform(0, 6), []
        for j in range(19):
            t = j / 18
            s = min(1.0, t / 0.34) ** 0.75
            fold = 0.10 + 0.34 * min(1.0, t / 0.5)
            row = []
            for a in (math.tau * k / n for k in range(n)):
                u = fold * math.sin(a * many + a0 + 0.5 * math.sin(a * 2 + b0) + 0.7 * math.sin(t * 4.2 + a * 2 + b0)) + 0.35 * fold * math.sin(a * (many * 2 + 1) + b0 + t)
                r = 1 + u * (0.55 + 0.45 * abs(math.sin(a)))
                x = (0.012 + (half - 0.012) * s * (1 - 0.10 * t)) * math.cos(a) * r
                z = (0.010 + (deep - 0.010) * s) * math.sin(a) * r
                row.append(w @ (top + Vector((x + lean * t, -long * t + (0.022 * math.sin(a * 2 + b0) + 0.010 * math.sin(a * many + a0)) * t * t, max(-0.012, z + lag * t)))))
            rows.append(row)
        c = sum(rows[-1], Vector()) / n  # its hem is turned in, and it is hollow
        for k, up_ in ((0.93, 0.004), (0.88, 0.05)):
            rows.append([c + (v - c) * k + Vector((0, up_, 0)) for v in rows[18]])
        skin(p, mat, rows, smooth=True)
    if coat:
        hang(Vector((0, 0, 0.044)), 0.118, 0.050, 0.98 + 0.05 * (seed % 3), 5, 0.010, 0.0)
        for s in (-1, 1):
            hang(Vector((s * 0.042, -0.05, 0.056)), 0.046, 0.030, 0.62, 3, s * 0.070, 0.014)
        p.pipe("strap", [w @ Vector(v) for v in ((-0.016, -0.012, 0.040), (-0.010, 0.022, 0.030), (0.010, 0.022, 0.030), (0.016, -0.012, 0.040))], 0.0026, 0.010, 5)
        return
    hang(Vector((0, 0, 0.034)), 0.098, 0.036, 0.78 + 0.05 * (seed % 3), 7, 0.012, 0.0)
    for s in (-1, 1):
        hang(Vector((s * 0.030, -0.05, 0.040)), 0.036, 0.020, 0.50, 4, s * 0.072, 0.012)


def spread():
    """The last blanket, laid. It stands where the bed does, and is drawn out from the foot."""
    p = Raw("HomeSpread")
    drawn(p, "tom_navy", LOW, -0.46, 1.012, 9)
    drawn(p, "tom_sheet", LOW, -0.66, -0.36, 12, line=[(z * 1.004, h + 0.0045) for z, h in LINE[2:-2]], end=0.0, rumple=0.0010)
    small(p)
    return p.done()


def fold():
    """The same one, folded in eight, square enough to bounce a coin on."""
    p, q = Raw("HomeFold"), random.Random(4)
    for k in range(5):
        t = 0.024
        loft(p, "tom_navy" if k < 4 else "tom_sheet", up(q.uniform(-0.003, 0.003), 0.024 * k, q.uniform(-0.003, 0.003), q.uniform(-0.7, 0.7)),
             [(0.440, 0.350, 0.012, 0.0), (0.458, 0.360, 0.016, t * 0.3), (0.458, 0.360, 0.016, t * 0.7), (0.440, 0.350, 0.012, t * 0.98)], n=3)
    p.box("paper", at(0.12, 0.060, 0.181), (0.060, 0.022, 0.002), 0)
    small(p)
    return p.done()


# --- the bay of the stair ------------------------------------------------------------------------------------------------------------------------

def wash_door(p, w, x, k):
    """The doors to where they washed: shut, and behind them nothing a droid would want. Four, and they had different lives."""
    c = w @ at(x, 0, 0)
    loft(p, "tom_paint", c @ at(0, 1.10, -0.02), [(1.240, 2.250, 0.10, 0.0), (1.240, 2.250, 0.10, 0.075), (1.215, 2.225, 0.09, 0.092), (1.000, 2.010, 0.055, 0.092), (0.980, 1.990, 0.05, 0.080), (0.980, 1.990, 0.05, 0.0)], loop=True, ends=False, n=4)
    p.box("shadow", c @ at(0, 1.10, 0.006), (0.99, 2.0, 0.006), 0)
    mat = ("tom_white", "tom_enamel", "tom_white", "tom_green")[k]
    d = c @ at(0, 1.10, 0.012)
    loft(p, mat, d, [(0.966, 1.976, 0.045, 0.0), (0.966, 1.976, 0.045, 0.028), (0.954, 1.964, 0.040, 0.034)], n=4)
    for y, h in ((-0.46, 0.78), (0.44, 0.86)):
        loft(p, mat, d @ at(0, y, 0.033), [(0.780, h, 0.05, 0.0), (0.768, h - 0.012, 0.044, 0.006)], n=4)
    s = 1 if k % 2 else -1
    for y in (-0.75, 0.0, 0.75):
        p.lathe("tom_cast", d @ at(s * 0.485, y, 0.040), [(0, -0.055), (0.012, -0.053), (0.012, 0.053), (0, 0.055)], 10)
        p.box("tom_cast", d @ at(s * 0.445, y, 0.036), (0.085, 0.070, 0.006), 0.0015)
    # A lever and a shutter that says whether somebody is in.
    h = d @ at(-s * 0.405, -0.02, 0.034)
    loft(p, "tom_cast", h, [(0.060, 0.200, 0.028, 0.0), (0.060, 0.200, 0.028, 0.006), (0.052, 0.192, 0.024, 0.009)], n=4)
    p.pipe("tom_cast", [h @ Vector(v) for v in ((0, -0.030, 0.006), (0, -0.030, 0.046), (s * 0.118, -0.034, 0.046))], 0.0085, 0.020, 9)
    p.box("shadow", h @ at(0, 0.052, 0.0092), (0.034, 0.018, 0.001), 0)
    p.box(("tom_white", "tag_yellow", "tom_white", "tom_white")[k], h @ at(-0.005, 0.052, 0.0098), (0.020, 0.016, 0.0012), 0)
    louvre(p, d, 0, -0.66, 0.44, 0.20, 0.039, 6)
    if k == 0:
        mark(p, d @ at(0.10, 0.62, 0.040), "wash", 0.105)
    if k == 1:  # a rail put on it for a towel, and the towel
        p.pipe("tom_cast", [d @ Vector(v) for v in ((-0.27, 0.35, 0.036), (-0.27, 0.35, 0.074), (0.27, 0.35, 0.074), (0.27, 0.35, 0.036))], 0.0075, 0.022, 8)
        line = [(0.066, 0.10), (0.064, 0.24), (0.064, 0.345), (0.070, 0.3585), (0.076, 0.3585), (0.085, 0.345), (0.085, 0.16), (0.087, -0.08)]
        rows = [[d @ Vector((-0.17 + 0.34 * j / 12 + 0.004 * math.sin(i * 1.3 + j), y, z + 0.0030 * math.sin(j * 1.9 + i * 0.4) * (y < 0.3))) for j in range(13)] for i, (z, y) in enumerate(line)]
        for side, (faces, _) in enumerate(cloth(p, "tom_sheet", rows, [[(0.34 * j / 12, i * 0.1) for j in range(13)] for i in range(len(line))], 0.003)):
            for f in faces:
                f.normal_update()
            front = max(faces, key=lambda f: (w.inverted() @ f.calc_center_median()).z)
            out = front.normal.dot(w.to_3x3() @ Vector((0, 0, 1))) > 0
            faced(p, faces, 1 if out == (side == 0) else -1)
    if k == 2:  # its lower half went in once, and was beaten out and painted
        mark(p, d @ at(0.02, 0.62, 0.040), "b3", 0.115)
        loft(p, "tom_paint", d @ at(0.02, -0.40, 0.038), [(0.62, 0.40, 0.02, 0.0), (0.62, 0.40, 0.02, 0.003)], n=3)
        for i in range(4):
            for j in (-1, 1):
                nut(p, d @ at(-0.25 + 0.18 * i, -0.40 + j * 0.175, 0.041, 0, FACE), 0.006)
    if k == 3:
        mark(p, d @ at(-0.02, 0.36, 0.040), "ghost5", 0.24, 2)
        mark(p, d @ at(0.0, 0.70, 0.040), "note_quiet", 0.045, -2)
    mark(p, d @ at(-0.10, -0.86, 0.035), ("kick", "kick2")[k % 2], 0.17)


def wrapped(p, c, name, high, r):
    """A mark on something round: `c` stands in its middle, y up it, the mark facing +z."""
    u0, v0, u1, v1, shape = fit.MARKS[name]
    n, half = 6, high * shape / 2 / r
    row = [[p.bm.verts.new(c @ Vector((r * math.sin(half * (2 * k / n - 1)), y, r * math.cos(half * (2 * k / n - 1))))) for k in range(n + 1)] for y in (-high / 2, high / 2)]
    for k in range(n):
        f = p.bm.faces.new((row[0][k], row[0][k + 1], row[1][k + 1], row[1][k]))
        f.material_index, f.smooth = p._slot("mark"), True
        p.inward.append((f, c @ Vector((0, 0, 5))))
        for l, uv in zip(f.loops, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1))):
            l[p.marked].uv = (u0 + (u1 - u0) * uv[0] / n, v0 + (v1 - v0) * uv[1])


def fire_point(p, w):
    """What one took off the wall for a fire: four kilos of powder in a red bottle, strapped to a plate, and a sign over it. `w`: its foot, on the wall."""
    loft(p, "tom_paint", w @ at(0, 0.235, 0.0), [(0.150, 0.560, 0.012, 0.0), (0.150, 0.560, 0.012, 0.005)], n=3)
    for y in (-0.025, 0.495):
        button(p, w, 0, y, 0.005, 0.009)
    c = w @ at(0, 0, 0.080)
    p.box("tom_paint", w @ at(0, -0.004, 0.066), (0.100, 0.006, 0.124), 0.002), p.box("tom_paint", w @ at(0, 0.006, 0.128), (0.100, 0.026, 0.005), 0.001)
    p.lathe("tag_red", c, [(0, 0.0), (0.046, 0.0), (0.058, 0.006), (0.0625, 0.020), (0.0625, 0.318), (0.058, 0.342), (0.044, 0.364), (0.026, 0.376), (0.020, 0.384), (0.020, 0.392), (0, 0.392)], 40)
    p.lathe("steel", c @ at(0, 0.235, 0), [(0.0626, -0.012), (0.0645, -0.011), (0.0645, 0.011), (0.0626, 0.012)], 40)
    p.box("steel", c @ at(0.0, 0.235, 0.068), (0.034, 0.030, 0.009), 0.002)
    wrapped(p, c @ at(0, 0.130, 0), "powder", 0.072, 0.0630)
    p.lathe("tom_cast", c @ at(0, 0.390, 0), [(0.023, 0.0), (0.023, 0.014), (0.016, 0.018), (0.016, 0.044), (0.010, 0.050), (0, 0.050)], 16)
    for y, lean, long in ((0.418, 4, 0.104), (0.447, 20, 0.112)):  # what was squeezed, and what it was carried by
        p.box("steel", c @ at(0, y, 0.0, 0, -lean) @ at(0, 0, long / 2 - 0.018), (0.020, 0.0045, long), 0.0015)
    p.pipe("tag_yellow", [c @ Vector((0.012 + 0.011 * math.cos(t), 0.432 + 0.011 * math.sin(t), 0.030)) for t in (i * math.tau / 10 for i in range(11))], 0.0014, 0, 5)
    p.pipe("rubber", [c @ Vector(v) for v in ((-0.014, 0.412, 0.0), (-0.062, 0.418, 0.010), (-0.086, 0.360, 0.022), (-0.080, 0.200, 0.030), (-0.074, 0.100, 0.026))], 0.0085, 0.045, 9)
    p.lathe("cast_dark", c @ at(-0.074, 0.100, 0.026), [(0.0085, 0.014), (0.0125, 0.010), (0.0145, -0.046), (0.0110, -0.046), (0, -0.030)], 12)
    p.box("steel", c @ at(-0.070, 0.150, 0.026), (0.030, 0.010, 0.022), 0.002)
    mark(p, w @ at(0, 0.640, 0.0), "firepoint", 0.115)


def in_bed(p, w):
    """Forty discs on forty pins, white one side and black the other: who was asleep. They went round it on the last day and turned them all back, but one."""
    loft(p, "tom_paint", w, [(1.02, 0.66, 0.02, 0.0), (1.02, 0.66, 0.02, 0.014), (1.01, 0.65, 0.016, 0.018)], n=3)
    mark(p, w @ at(0, 0.255, 0.020), "turns", 0.115)
    for k in range(40):
        i, j = k % 10, k // 10
        c = w @ at(-0.427 + 0.095 * i, 0.125 - 0.108 * j, 0.018)
        still = k == 22
        p.lathe("steel", c @ at(0, 0.022, 0, 0, FACE), [(0.0022, 0), (0.0022, 0.010), (0.004, 0.011), (0, 0.013)], 6)
        p.lathe("cast_dark" if still else "tom_white", c @ at(0, 0, 0.004, (4 if k % 3 else -5), FACE + (k * 7 % 5 - 2)), [(0, -0.0012), (0.029, -0.0012), (0.029, 0.0012), (0, 0.0012)], 18)
        p.box("shadow" if not still else "tom_white", c @ at(0, -0.006, 0.0056), (0.016, 0.0030, 0.0004), 0)


def stair_bay():
    p = Raw("HomeWallsB")
    n = [-3.22, -2.23, -0.97, 0.03, 0.97, 2.23, 3.22]
    wall(p, NORTH, n, 31, odd={1: 2.215, 4: 2.215}, frieze=DECKHEAD, number=2)
    wall(p, SOUTH, n, 32, odd={1: 2.215, 4: 2.215, 2: 1.372, 3: 1.372}, frieze=DECKHEAD, number=6)
    for k, (w, x) in enumerate(((NORTH, -1.6), (NORTH, 1.6), (SOUTH, -1.6), (SOUTH, 1.6))):
        wash_door(p, w, x, k)
    a, b = face(P1, 1), face(P2, -1)  # x is -z; and z
    beside(p, a, 2.35, 1.14, [-7.43, -6.62, -5.40, -4.50, -3.04, -2.24, -1.14], [1.14, 2.86, 3.50, 4.92, 6.06, 7.43], 33, l_ribs=(2,), r_ribs=(2, 4), r_number=4)
    beside(p, b, 2.35, 1.14, [-7.43, -5.94, -5.10, -3.86, -2.78, -1.14], [1.14, 1.96, 3.40, 4.30, 5.86, 7.43], 34, l_ribs=(1, 3), r_ribs=(3,), l_odd={2: "tom_paint"}, l_number=8)
    for x, s in ((P1 + THICK, 1), (P2 - THICK, -1)):
        for z in (-1, 1):
            corner(p, x, z * SIDE, s, -z)
    in_bed(p, a @ at(2.05, 1.62, 0.002))
    mark(p, a @ at(1.86, 2.18, 0.004), "bunks", 0.135)
    mark(p, a @ at(-1.86, 1.72, 0.004), "sleep", 0.24)
    mark(p, NORTH @ at(0.0, 1.78, 0.004), "maker", 0.24)
    bezel(p, "tom_cast", NORTH @ at(0.0, 1.78, 0.0), (0.60, 0.36, 0.010), (0.50, 0.26, 0.005), 0.012, 0.003, n=2)
    # Water, by name and by the minute.
    mark(p, NORTH @ at(-2.72, 1.70, 0.004), "rota", 0.24, 1.5)
    mark(p, NORTH @ at(2.72, 1.66, 0.004), "water", 0.17)
    mark(p, SOUTH @ at(0.0, 2.02, 0.004), "plantlabel", 0.20)
    rail(p, a, 3.40, 7.20), rail(p, a, -7.20, -2.60), rail(p, b, -7.20, -2.40), rail(p, b, 3.50, 7.20)
    # On the frame of the way to the table: how much somebody grew in two hundred days.
    mark(p, b @ at(1.44, 1.05, 0.004), "grew", 1.05)
    mark(p, b @ at(2.70, 0.55, 0.004), "crayon2", 0.21, -5)
    mark(p, b @ at(-1.90, 2.12, 0.004), "table", 0.15)
    mark(p, b @ at(2.36, 2.12, 0.004), "boats", 0.15)
    for x, y, v in ((-3.30, 1.56, 0.62), ):  # a glass to look in before one went to the table, of polished plate
        c = b @ at(x, y, 0)
        bezel(p, "tom_cast", c, (0.44, v, 0.018), (0.40, v - 0.04, 0.012), 0.012, 0.003, n=3)
        p.box("steel", c @ at(0, 0, 0.004), (0.405, v - 0.035, 0.002), 0)
    p.box("tom_paint", b @ at(-3.30, 1.20, 0.045), (0.50, 0.010, 0.085), 0.002)
    for x in (-0.20, 0.20):
        p.box("tom_paint", b @ at(-3.30 + x, 1.176, 0.030), (0.010, 0.045, 0.055), 0.001)
    p.lathe("tom_cane", b @ at(-3.42, 1.205, 0.045), [(0, 0), (0.028, 0), (0.030, 0.012), (0.020, 0.016), (0, 0.016)], 12)
    for k in range(9):
        p.box("tom_cane", b @ at(-3.24 + 0.0075 * k, 1.211, 0.045), (0.0035, 0.004, 0.050), 0)
    p.box("tom_cane", b @ at(-3.21, 1.2125, 0.024), (0.076, 0.006, 0.014), 0.001)
    outlet(p, a, -5.95, 0.62), outlet(p, b, 6.62, 0.62, seed=2)
    # Boots by the stair: a peg for each, two and two, and under every pair what came off them.
    q = random.Random(77)
    p.box("tom_cane", a @ at(-4.20, 0.60, 0.012), (2.10, 0.070, 0.018), 0.004)
    for x in (-5.12, -4.20, -3.28):
        button(p, a, x, 0.60, 0.021, 0.006)
    for k in range(9):
        for s in (-1, 1):
            peg(p, a, -5.05 + 0.2125 * k + 0.045 * s, 0.60, 0.020, 0.105)
    for k in (0, 3, 6):
        mark(p, a @ at(-4.95 + 0.62 * k / 3 + q.uniform(-0.05, 0.05), 0.33, 0.004), ("kick", "kick2")[k % 2], 0.16, q.uniform(60, 120))
    louvre(p, b, 5.06, 2.76, 0.52, 0.22, 0.001), louvre(p, a, 5.48, 2.76, 0.52, 0.22, 0.001)
    fire_point(p, a @ at(-3.77, 1.24, 0.002))
    # Everybody came down that stair with a bag on one shoulder and turned for a door: over the rail, and the most of it by the door.
    for w, x, k in ((a, -1.76, 1), (a, 1.76, 2), (b, -1.76, 3), (b, 1.76, 4)):
        mark(p, w @ at(x, CAP + 0.140, 0.004), f"bags{k}", 0.27)
    small(p)
    return p.done()


def over_stair():
    p = Raw("HomeOverB")
    q, w = random.Random(41), over_frame()
    sx, long, wide = STAIR
    p.box("shadow", w @ at(0, 4.2, -0.020), (P2 - P1, 6.4, 0.012), 0), p.box("shadow", w @ at(0, -4.2, -0.020), (P2 - P1, 6.4, 0.012), 0)
    for x in (-2.86, 2.34):
        beam(p, x)
    a, b = sx - long / 2 - 0.09, sx + long / 2 + 0.09
    for z0, z1 in ((-7.47, -6.20), (-6.20, -4.30), (-4.30, -2.86), (-2.86, -1.02), (1.02, 2.40), (2.40, 4.36), (4.36, 5.72), (5.72, 7.47)):
        for x0, x1 in ((P1 + 0.02, -2.86), (-2.86, -0.22), (-0.22, 2.34), (2.34, P2 - 0.02)):
            pan(p, w, x0 + 0.004, x1 - 0.004, z0, z1, "tom_white" if q.random() < 0.85 else "tom_enamel", q, holds=x1 - x0 > 0.7)
    for x0, x1 in ((P1 + 0.02, a), (b, P2 - 0.02)):
        p.box("shadow", w @ at((x0 + x1) / 2, 0, -0.020), (x1 - x0, 2.3, 0.012), 0)
        pan(p, w, x0, x1, -1.02, 1.02, "tom_white", q)
    pierced(p, "tom_paint", w @ at((a + b) / 2, 0, 0.004), rounded(b - a + 0.04, 2.08, 0.01, 1), [moved(rounded(long + 0.16, wide + 0.16, 0.43, 6), sx - (a + b) / 2, 0)], 0.008, 0)
    # The way up: a coaming through the roof, a bar round it to hang by, and a brush for the soles of boots.
    loft(p, "tom_paint", up(sx, DECKHEAD - 0.085, 0), [(long + 0.20, wide + 0.20, 0.44, 0.0), (long + 0.22, wide + 0.22, 0.45, 0.012), (long + 0.20, wide + 0.20, 0.44, 0.10), (long + 0.14, wide + 0.14, 0.42, 0.10), (long + 0.14, wide + 0.14, 0.42, 0.90),
         (long, wide, 0.35, 0.90), (long, wide, 0.35, 0.012), (long + 0.02, wide + 0.02, 0.36, 0.0)], ends=False, loop=True, n=6)
    for t in range(18):
        u = rounded(long + 0.17, wide + 0.17, 0.43, 6)[int(t * 28 / 18)]
        button(p, over_frame(sx, DECKHEAD - 0.085), u[0], u[1] * 1.0, 0.0, 0.010)
    # What goes along is led round the hole: it is well clear of it.
    runs(p, P1, P2, 0)
    for x, z, al, c in ((-0.2, -3.6, True, True), (-0.2, 3.7, True, True), (-0.2, -6.7, True, True)):
        dead_lamp(p, x, z, al, c)
    head(p, 0.8)
    for x, z, t in ((-1.6, -5.07, -90), (1.6, -5.07, -70), (0.3, 5.07, 80)):
        ball(p, x, z, t, 22)
    small(p)
    return p.done()


def stair():
    """Down from the roof. Two channels, sixteen treads cast with a grip in them and polished in the middle, and a rail that forty years of palms
    took the skin off. It goes down toward +x."""
    p = Raw("HomeStair")
    x0, x1, top, n = -2.25, 2.15, 3.90, 16
    slope = math.degrees(math.atan2(top, x1 - x0))
    long = math.hypot(top, x1 - x0)
    for s in (-1, 1):
        c = at((x0 + x1) / 2, top / 2 - 0.10, s * 0.70, 0, 0, -slope)
        line = [(-0.150, -0.020), (0.150, -0.020), (0.150, 0.034), (0.140, 0.034), (0.137, -0.006), (0.128, -0.011), (-0.128, -0.011), (-0.137, -0.006), (-0.140, 0.034), (-0.150, 0.034)]
        skin(p, "tom_paint", [[c @ Vector((x, a, s * b)) for a, b in line] for x in (-long / 2 - 0.02, long / 2 + 0.02)])
        rail_ = [(x0 + 0.35, top - 0.42, s * 0.70), (x0 + 0.35, top + 0.75, s * 0.70), (x0 + 0.85, top + 0.30, s * 0.70), (x1 - 0.35, 1.15, s * 0.70), (x1 - 0.02, 0.95, s * 0.70), (x1 - 0.02, 0.0, s * 0.70)]
        p.pipe("tom_cast", rail_, 0.0215, 0.16, 14)
        for t in (0.34, 0.62):  # what stays it to the channel
            a, b = Vector(rail_[2]), Vector(rail_[3])
            u = a.lerp(b, t)
            p.tube("tom_cast", u, (u.x - 0.07, u.y - 0.70, s * 0.70), 0.0125, 10)
            p.lathe("tom_cast", fit.aim(u, b), [(0.0215, -0.030), (0.0265, -0.026), (0.0265, 0.026), (0.0215, 0.030)], 14)
        loft(p, "tom_paint", up(x1 - 0.02, 0, s * 0.70), [(0.13, 0.11, 0.02, 0.0), (0.13, 0.11, 0.02, 0.012), (0.056, 0.056, 0.027, 0.020), (0.052, 0.052, 0.026, 0.060)], n=4)
        for a in (-0.045, 0.045):
            nut(p, at(x1 - 0.02 + a, 0.012, s * 0.70 + a * 0.75), 0.007)
        p.box("tom_paint", at(x1 + 0.03, 0.055, s * 0.70), (0.20, 0.110, 0.030), 0.004)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, top * (1 - t)
        cut = [moved(rounded(0.026, 0.20, 0.0125, 3), a, b) for a in (-0.090, -0.035, 0.020) for b in (-0.46, -0.23, 0.0, 0.23, 0.46)]
        pierced(p, "tom_cast", up(x, y - 0.012, 0), rounded(0.292, 1.350, 0.012, 2), cut, 0.018, 0.0022)
        loft(p, "tom_cast", at(x + 0.137, y - 0.010, -0.672), [(0.026, 0.040, 0.009, 0.0), (0.026, 0.040, 0.009, 1.344)], n=3)
        for a in (0.076, 0.094, 0.112):
            p.box("rubber", at(x + a, y - 0.0022, 0), (0.008, 0.004, 1.20), 0.0008)
        for s in (-1, 1):
            p.box("tom_paint", at(x, y - 0.045, s * 0.668), (0.24, 0.050, 0.010), 0.002)
            for a in (-0.08, 0.08):
                nut(p, at(x + a, y - 0.045, s * 0.663, 0, -90 * s), 0.0055)
    small(p)
    return p.done()


# --- where they ate ------------------------------------------------------------------------------------------------------------------------------

def mess():
    p = Raw("HomeWallsC")
    q = random.Random(51)
    n = [3.58, 4.44, 5.24, 6.22, 7.04, 8.30, 9.54, 10.38, 11.40, 12.22]
    wall(p, NORTH, n, 51, ribs=(2, 7), odd={3: 2.215, 4: 2.215, 5: 2.215}, frieze=DECKHEAD, number=11)
    skirting(p, NORTH, 6.22, 10.38)
    wall(p, SOUTH, [-x for x in reversed([3.58, 4.86, 5.62, 6.90, 7.74, 9.02, 9.94, 10.72, 12.22])], 52, ribs=(3, 5), frieze=DECKHEAD, number=14)
    a, b = face(P2, 1), face(P3, -1)
    beside(p, a, 2.35, 1.14, [-7.43, -6.20, -5.48, -4.14, -3.24, -2.26, -1.14], [1.14, 2.60, 3.38, 4.66, 5.74, 7.43], 53, l_ribs=(2,), r_ribs=(2,), l_odd={3: "low"}, r_number=7)
    beside(p, b, 2.20, 0.89, [-7.43, -6.34, -4.98, -4.20, -2.04, -0.89], [0.89, 1.86, 3.10, 3.92, 5.30, 6.40, 7.43], 54, l_ribs=(1, 3), r_ribs=(4,), l_number=13)
    for x, s in ((P2 + THICK, 1), (P3 - THICK, -1)):
        for z in (-1, 1):
            corner(p, x, z * SIDE, s, -z)
    # The hatch to the galley: a shutter of slats, down, its bar across it.
    c = NORTH @ at(8.30, 0, 0)
    p.box("shadow", c @ at(0, 1.62, -0.050), (4.12, 1.24, 0.010), 0)
    pan(p, c, -2.08, -1.36, 0.90, 2.215, "tom_enamel", q), pan(p, c, 1.36, 2.08, 0.90, 2.215, "tom_enamel", q), pan(p, c, -1.36, 1.36, 0.90, 1.02, "tom_enamel", q)
    pan(p, c, -2.08, -1.26, SKIRT, 0.90, "tom_green", q), pan(p, c, -1.26, 1.30, SKIRT, 0.90, "tom_green", q), pan(p, c, 1.30, 2.08, SKIRT, 0.90, "tom_green", q)
    bezel(p, "tom_cast", c @ at(0, 1.60, -0.02), (2.74, 1.24, 0.050), (2.58, 1.08, 0.020), 0.032, 0.006, n=4)
    for k in range(20):
        y = 1.07 + 0.054 * k
        loft(p, "tom_white", c @ at(-1.30, y, -0.012, 90), [(0.012, 0.052, 0.004, 0.0), (0.012, 0.052, 0.004, 2.60)], n=2)
    p.box("tom_cast", c @ at(0, 1.086, 0.004), (2.56, 0.046, 0.022), 0.004)
    p.pipe("tom_cast", [c @ Vector(v) for v in ((-0.12, 1.115, 0.008), (-0.12, 1.115, 0.040), (0.12, 1.115, 0.040), (0.12, 1.115, 0.008))], 0.008, 0.020, 8)
    for x in (-1.20, 1.20):
        p.lathe("steel", c @ at(x, 1.086, 0.012, 0, FACE), [(0.013, 0), (0.013, 0.010), (0.009, 0.014), (0, 0.014)], 10)
    mark(p, c @ at(-1.72, 1.62, 0.004), "turnsheet", 0.27, -1.5)
    mark(p, c @ at(-1.615, 1.055, 0.004), "limed", 0.31)  # beside the basin, off forty years of hands
    # What went in every pot and was not worth carrying: four tins, on a shelf by the hatch.
    s = NORTH @ at(5.73, 1.46, 0)
    p.box("tom_paint", s @ at(0, 0, 0.066), (0.64, 0.010, 0.128), 0.002), p.box("tom_paint", s @ at(0, 0.014, 0.1285), (0.64, 0.032, 0.004), 0.001), p.box("tom_paint", s @ at(0, 0.030, 0.003), (0.64, 0.068, 0.005), 0.001)
    for x in (-0.24, 0.24):
        loft(p, "tom_cast", s @ at(x, -0.045, 0.003, 90), [(0.012, 0.080, 0.003, -0.003), (0.012, 0.080, 0.003, 0.003)], n=2)
        p.pipe("tom_cast", [s @ Vector((x, -0.080, 0.006)), s @ Vector((x, -0.008, 0.104))], 0.0055, None, 7)
    for k, (x, r, h, m, turn) in enumerate(((-0.235, 0.050, 0.150, "dull", 8), (-0.118, 0.044, 0.118, "tom_white", -14), (0.030, 0.052, 0.165, "dull", 5), (0.215, 0.047, 0.105, "tom_moss", -22))):
        t = s @ at(x, 0.005, 0.062 + 0.006 * (k % 2), turn)
        p.lathe("dull" if m == "tom_moss" else m, t, [(0, 0), (r - 0.002, 0.0), (r, 0.003), (r, h * 0.33), (r - 0.0012, h * 0.35), (r, h * 0.37), (r, h - 0.020), (r - 0.001, h - 0.018), (0, h - 0.018)], 30)
        p.lathe("steel" if m == "tom_white" else m if m == "dull" else "tom_cast", t, [(r + 0.0012, h - 0.022), (r + 0.0016, h - 0.004), (r - 0.002, h), (r * 0.80, h), (r * 0.77, h - 0.003), (0, h - 0.003)], 30)
        wrapped(p, t @ at(0, h * 0.60, 0), f"tin{k + 1}", 0.034, r + 0.0006)
    mark(p, c @ at(1.72, 1.74, 0.004), "ghost8", 0.18, 2)
    mark(p, c @ at(1.72, 1.38, 0.004), "ghost2", 0.13, -3)
    # Sixty cups had sixty pegs. What is left is what was cracked.
    for j in range(3):
        y = 1.36 + 0.23 * j
        p.box("tom_cane", a @ at(4.02, y, 0.006), (1.14, 0.050, 0.014), 0.003)
        for k in range(10):
            peg(p, a, 4.02 + (k - 4.5) * 0.113, y, 0.012, 0.046)
            if (j, k) in ((0, 7), (1, 2), (2, 8)):
                m = a @ at(4.02 + (k - 4.5) * 0.113, y - 0.040, 0.075, 0, 0, 96 - j * 5)
                p.lathe(("tom_white", "tom_green", "tom_enamel")[j], m @ at(-0.045, -0.040, 0), [(0, 0), (0.034, 0), (0.038, 0.006), (0.040, 0.078), (0.0385, 0.080), (0.036, 0.077), (0.034, 0.010), (0, 0.008)], 14)
                p.pipe(("tom_white", "tom_green", "tom_enamel")[j], [m @ Vector(v) for v in ((-0.008, 0.026, 0), (0.017, 0.024, 0), (0.017, -0.016, 0), (-0.009, -0.020, 0))], 0.0045, 0.018, 6)
    # The way to the boats, over the door; and by it, a hundred and one mornings twice over and ten.
    mark(p, b @ at(0, 2.66, 0.004), "boats", 0.19)
    mark(p, b @ at(-3.12, 1.66, 0.004), "days", 0.86)
    mark(p, b @ at(1.42, 1.50, 0.004), "hand", 0.11)
    p.tube("steel", b @ Vector((1.42, 1.735, 0.013)), b @ Vector((1.42, DECKHEAD + 0.01, 0.013)), 0.0085, 8)  # what fed the plate for the hand
    for y in (2.02, 2.58, 2.98):
        p.box("steel", b @ at(1.42, y, 0.012), (0.036, 0.012, 0.022), 0.002)
    p.lathe("tom_cast", b @ at(1.42, DECKHEAD - 0.018, 0.013), [(0.0085, 0.0), (0.019, 0.004), (0.019, 0.020)], 12)
    # Who went in which: a board for each boat, and the lists gone with them.
    for k, (x, turn) in enumerate(((2.32, -2.0), (2.72, 1.5))):
        c = b @ at(x, 1.62, 0.006, 0, 0, turn)
        p.box("tom_cane", c, (0.245, 0.345, 0.006), 0.002)
        loft(p, "steel", c @ at(0, 0.142, 0.003), [(0.110, 0.034, 0.005, 0.0), (0.110, 0.034, 0.005, 0.006), (0.100, 0.016, 0.005, 0.013)], n=2)
        p.lathe("steel", b @ at(x, 1.803, 0.002, 0, FACE), [(0.0055, 0), (0.0050, 0.016), (0, 0.017)], 8)
        mark(p, b @ at(x, 1.905, 0.004), f"b{k + 1}", 0.085)
    c = b @ at(2.72, 1.62, 0.0102, 0, 0, 1.5)  # it was torn off in a hurry, and a corner is still in the clip
    f = p.bm.faces.new([p.bm.verts.new(c @ Vector((x, y, 0.0012 if y < 0.11 else 0.0))) for x, y in ((-0.086, 0.146), (-0.086, 0.112), (-0.078, 0.071), (-0.066, 0.078), (-0.057, 0.096), (-0.040, 0.101), (-0.026, 0.113), (-0.004, 0.117), (0.018, 0.127), (0.041, 0.128), (0.050, 0.146))])
    f.material_index, f.smooth = p._slot("paper"), False
    p.inward.append((f, c @ Vector((0, 0.1, 1))))
    # What was going to be a garden: three gutters, a string to every plant, two lamps that had hung over somebody's berth.
    g = SOUTH @ at(-8.20, 0, 0)
    for j, long in enumerate((2.9, 2.9, 2.1)):
        y, x = 1.16 + 0.40 * j, (0.0, 0.0, -0.40)[j]
        line = [(0.052 * math.cos(math.pi + math.pi * k / 8), 0.052 * math.sin(math.pi + math.pi * k / 8)) for k in range(9)] + [(0.0485 * math.cos(-math.pi * k / 8), 0.0485 * math.sin(-math.pi * k / 8)) for k in range(9)]
        skin(p, ("tom_white", "dull", "tom_white")[j], [[g @ Vector((u, y + v, 0.058 + z)) for z, v in line] for u in (x - long / 2, x + long / 2)])
        for s in (-1, 1):
            p.lathe("tom_cast", g @ at(x + s * long / 2, y, 0.058, 0, 0, 90), [(0, -0.003), (0.052, -0.003), (0.052, 0.003), (0, 0.003)], 14)
        p.box("burnt", g @ at(x, y - 0.018, 0.058), (long - 0.01, 0.010, 0.088), 0.002)
        for u in (-0.42, 0.0, 0.42):
            p.box("tom_cast", g @ at(x + u * long, y - 0.054, 0.030), (0.024, 0.010, 0.064), 0.002)
        for k in range(int(long / 0.17)):
            u = x - long / 2 + 0.10 + 0.17 * k
            if q.random() < 0.25:
                continue
            p.tube("strap", g @ Vector((u, y - 0.012, 0.058)), g @ Vector((u + 0.01, y + 0.33, 0.012)), 0.0009, 4)
            if q.random() < 0.72:
                tall, m = q.uniform(0.10, 0.30), q.choice(("tom_ochre", "tom_ochre", "strap"))
                spine = [g @ Vector((u + 0.009 * math.sin(t * 1.3 + k), y - 0.012 + tall * t / 6, 0.058 - 0.040 * (t / 6) * tall / 0.34)) for t in range(7)]
                p.pipe(m, spine, 0.0021, 0, 5)
                for t in range(2, 7):
                    loft(p, m, at(*spine[t], q.uniform(0, 360), 50) @ at(0, -0.020, 0.0), [(0.016, 0.040, 0.008, 0.0), (0.010, 0.032, 0.005, 0.002)], n=2)
    p.pipe("rubber", [g @ Vector(v) for v in ((1.50, 0.54, 0.004), (1.50, 0.54, 0.034), (1.50, 1.98, 0.034), (0.66, 1.98, 0.052), (0.66, 1.985, 0.058), (0.66, 1.945, 0.058))], 0.0065, 0.03, 7)  # and what watered it, from a tap
    p.lathe("tom_cast", g @ at(1.50, 0.54, 0.0, 0, FACE), [(0.026, 0), (0.026, 0.006), (0.012, 0.010), (0.012, 0.030), (0, 0.030)], 12)
    for x in (-0.75, 0.55):
        w = g @ at(x, 2.40, 0.0)
        loft(p, "tom_white", w, [(0.90, 0.13, 0.03, 0.0), (0.90, 0.13, 0.03, 0.030), (0.86, 0.10, 0.03, 0.044)], n=3)
        loft(p, "strip_dead", w @ at(0, 0, 0.040), [(0.80, 0.060, 0.026, 0.0), (0.79, 0.050, 0.024, 0.016)], n=3)
    p.pipe("cable_pale", [g @ Vector(v) for v in ((-1.18, 2.40, 0.012), (-1.40, 2.42, 0.008), (-1.62, 2.50, 0.008), (-1.72, 2.72, 0.008), (-1.72, 2.72, -0.02))], 0.0042, 0.04, 6)
    p.tube("cable_pale", g @ Vector((-0.31, 2.40, 0.012)), g @ Vector((0.12, 2.40, 0.012)), 0.0042, 6)
    # Pictures at the height of the one who drew them, by the end of the table.
    mark(p, a @ at(-3.72, 1.30, 0.004), "crayon1", 0.22, 3), mark(p, a @ at(-3.42, 1.22, 0.004), "crayon3", 0.21, -5)
    aid(p, NORTH @ at(11.82, 1.50, 0))
    outlet(p, NORTH, 4.04, 0.62), outlet(p, a, 5.24, 0.62), outlet(p, SOUTH, -11.10, 0.62)
    louvre(p, b, -5.66, 2.77, 0.52, 0.20, 0.001), louvre(p, NORTH, 5.72, 2.86, 0.52, 0.22, 0.001), louvre(p, SOUTH, -5.24, 2.86, 0.52, 0.22, 0.001)
    mark(p, NORTH @ at(5.72, 2.26, 0.004), "wept2", 0.60)
    mark(p, a @ at(-1.72, 1.66, 0.004), "glass", 0.13)
    mark(p, SOUTH @ at(-6.4, 0.55, 0.004), "kick2", 0.30), mark(p, SOUTH @ at(-9.4, 0.62, 0.004), "rub2", 0.36), mark(p, b @ at(4.6, 0.50, 0.004), "kick", 0.32)
    rail(p, b, -7.20, -4.40), rail(p, SOUTH, -12.05, -10.85), rail(p, SOUTH, -5.45, -3.75)
    small(p)
    return p.done()


def over_mess():
    p = Raw("HomeOverC")
    deckhead(p, P2 + 0.02, P3 - 0.02, [5.24, 7.18, 9.42, 11.40], 61, glare=lambda x, z: abs(x - PANE[0]) < PANE[2] / 2 + 1.0 and abs(z) < PANE[3] / 2 + 1.2)
    runs(p, P2, P3, 1.0)
    for x, z, al, c in ((6.2, 0.0, False, True), (10.4, 0.0, False, True), (6.2, -3.6, True, True), (8.3, -3.7, True, False), (10.4, -3.6, True, True), (6.2, 3.7, True, True), (8.3, 3.7, True, True), (10.4, 3.7, True, True), (8.3, -6.5, True, True)):
        dead_lamp(p, x, z, al, c)
    for x in (4.3, 8.3):
        head(p, x)
    for x, z, t in ((4.4, -5.07, -80), (8.0, -5.07, -90), (10.9, -5.07, -120), (6.4, 5.07, 90), (9.8, 5.07, 60)):
        ball(p, x, z, t, 20)
    small(p)
    return p.done()


def counter():
    """The end of the galley that was on this side of the hatch: four metres of steel top with a basin in it, hollowed where forty years of knives were
    wiped. Its foot at 0, its front +z."""
    p, q = Raw("HomeCounter"), random.Random(71)
    p.box("cast_dark", at(0, 0.045, -0.04), (3.74, 0.090, 0.52), 0.004)
    loft(p, "tom_enamel", up(0, 0.09, -0.005), [(3.90, 0.64, 0.03, 0.0), (3.90, 0.64, 0.03, 0.765)], n=3)
    bowl = moved(rounded(0.56, 0.36, 0.07, 5), -0.90, -0.005)
    pierced(p, "steel", up(0, 0.879, 0), rounded(3.948, 0.716, 0.05, 4), [bowl], 0.032, 0.006)
    rows = [[Vector((-0.90 + x, y, 0.005 + z)) for x, z in rounded(0.56 * k, 0.36 * k, 0.07, 5)] for k, y in ((1.0, 0.893), (0.985, 0.862), (0.955, 0.735), (0.90, 0.716), (0.30, 0.709), (0.12, 0.706))]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            f = p.bm.faces.new([p.bm.verts.new(v) for v in (a[i], a[j], b[j], b[i])])
            f.material_index, f.smooth = p._slot("steel"), True
            p.inward.append((f, Vector((-0.90, 5.0, 0))))
    p.lathe("shadow", at(-0.90, 0.7062, 0.005), [(0.040, 0.0), (0, 0.0005)], 14)
    p.lathe("tom_cast", at(-0.90, 0.7065, 0.005), [(0.047, 0.0), (0.045, 0.003), (0.034, 0.0032), (0.034, 0.0)], 16)
    c = at(-0.90, 0.895, -0.27)
    p.lathe("tom_cast", c, [(0.040, 0.0), (0.038, 0.012), (0.022, 0.018), (0.020, 0.060), (0.0145, 0.066)], 14)
    p.pipe("tom_cast", [(-0.90, 0.95, -0.27), (-0.90, 1.222, -0.27), (-0.90, 1.222, -0.06), (-0.90, 1.130, -0.06)], 0.0145, 0.085, 12)
    p.lathe("tom_cast", at(-0.90, 1.128, -0.06), [(0.0145, 0.0), (0.0175, 0.0), (0.0175, 0.022), (0.0145, 0.022)], 12)
    for s, m in ((-1, "tag_red"), (1, "tag_red")):
        p.tube("tom_cast", (-0.90 + s * 0.016, 0.930, -0.27), (-0.90 + s * 0.055, 0.930, -0.27), 0.009, 9)
        loft(p, m, at(-0.90 + s * 0.055, 0.930, -0.27, 90 * s), [(0.020, 0.060, 0.009, 0.0), (0.018, 0.058, 0.008, 0.011)], n=3)
    # Cupboards. One of them has not shut since somebody took its hinge for something that mattered more.
    for k in range(4):
        x, wide = (k - 1.5) * 0.955, 0.93
        d = at(x, 0.48, 0.316)
        if k == 2:
            d = d @ at(wide / 2, 0, 0, 7) @ at(-wide / 2, 0, 0)
            p.box("shadow", at(x, 0.48, 0.3155), (wide, 0.70, 0.002), 0)
        loft(p, "tom_green", d, [(wide, 0.70, 0.03, 0.0), (wide, 0.70, 0.03, 0.013), (wide - 0.012, 0.688, 0.026, 0.019)], n=3)
        loft(p, "tom_green", d @ at(0, 0, 0.0185), [(wide - 0.14, 0.52, 0.04, 0.0), (wide - 0.152, 0.508, 0.036, 0.004)], n=3)
        p.pipe("tom_cast", [d @ Vector(v) for v in ((-0.12, 0.292, 0.018), (-0.12, 0.292, 0.052), (0.12, 0.292, 0.052), (0.12, 0.292, 0.018))], 0.0080, 0.020, 8)
        for y in (-0.24, 0.24):
            if (k, y) != (2, 0.24):
                p.lathe("tom_cast", d @ at((1 if k % 2 == 0 else -1) * (wide / 2 - 0.004), y, 0.012), [(0, -0.030), (0.0085, -0.029), (0.0085, 0.029), (0, 0.030)], 8)
    mark(p, at(-1.45, 0.20, 0.340), "kick", 0.20), mark(p, at(0.62, 0.17, 0.340), "kick2", 0.20)
    # One pot was left, by the list. And the bowls: thirty, nested, too heavy to take.
    c = at(1.28, 0.895, -0.06)
    p.lathe("dull", c, [(0, 0), (0.125, 0), (0.138, 0.010), (0.138, 0.190), (0.146, 0.196), (0.138, 0.198), (0.133, 0.192), (0.133, 0.012), (0, 0.010)], 24)
    for s in (-1, 1):
        p.pipe("tom_cast", [c @ Vector((s * 0.137, 0.150, -0.045)), c @ Vector((s * 0.180, 0.158, -0.035)), c @ Vector((s * 0.180, 0.158, 0.035)), c @ Vector((s * 0.137, 0.150, 0.045))], 0.0062, 0.016, 7)
    for j, (x, z, n) in enumerate(((0.36, -0.12, 9), (0.55, -0.10, 7), (0.45, 0.07, 5))):
        for k in range(n):
            p.lathe("tom_white" if (k * 3 + j) % 7 else "tom_enamel", at(x + q.uniform(-0.002, 0.002), 0.895 + k * 0.0145, z), [(0, 0), (0.034, 0), (0.038, 0.005), (0.070, 0.030), (0.080, 0.046), (0.0775, 0.047), (0.066, 0.031), (0.033, 0.009), (0, 0.007)], 18)
    mark(p, at(-0.30, 0.897, 0.10, 0, -90), "cup2", 0.085)
    small(p)
    return p.done()


def table(k):
    """Five metres, on two pedestals, and a bench down each side. One has kept its top of floor cloth. The other wore through, and was planked with cane
    out of the garden, which took somebody a winter."""
    p, q = Raw(f"HomeTable{'AB'[k]}"), random.Random(81 + k)
    if k == 0:
        loft(p, "tom_top", up(0, 0.694, 0), [(4.985, 0.825, 0.29, 0.0), (4.985, 0.825, 0.29, 0.0535)], n=7)
        loft(p, "tom_cast", up(0, 0.690, 0), [(4.985, 0.825, 0.29, 0.0), (5.000, 0.840, 0.30, 0.006), (5.000, 0.840, 0.30, 0.056), (4.990, 0.830, 0.292, 0.0585), (4.962, 0.802, 0.28, 0.0585), (4.960, 0.800, 0.279, 0.0570)], ends=False, n=7)
    else:
        y = 0.7185
        loft(p, "tom_cast", up(0, 0.690, 0), [(4.96, 0.80, 0.02, 0.0), (4.96, 0.80, 0.02, 0.012)], n=2)
        for j in range(9):
            z, last = (j - 4) * 0.0930, 0.0
            for a, b in ((-2.49 + 0.02 * (j in (0, 8)), q.uniform(-0.9, 0.9)), (None, 2.49 - 0.02 * (j in (0, 8)))):
                a = last if a is None else a
                last = b + 0.002
                p.box("tom_cane", at((a + b) / 2, y + q.uniform(-0.0008, 0.0008), z), (b - a, 0.055, 0.0905), 0.0035)
                for u in (a + 0.05, b - 0.05):
                    p.lathe("tom_cast", at(u, y + 0.0272, z), [(0.0060, 0.0), (0.0055, 0.0012), (0, 0.0014)], 7)
    p.box("tom_paint", at(0, 0.676, 0), (4.70, 0.028, 0.30), 0.004)
    for x in (-1.75, 1.75):
        loft(p, "tom_paint", up(x, 0, 0), [(0.62, 0.50, 0.08, 0.0), (0.62, 0.50, 0.08, 0.022), (0.57, 0.45, 0.07, 0.034), (0.22, 0.24, 0.07, 0.150), (0.18, 0.21, 0.07, 0.500), (0.40, 0.50, 0.08, 0.640), (0.42, 0.52, 0.08, 0.664)], n=5)
        for s in (-1, 1):
            loft(p, "tom_paint", at(x, 0.10, s * 0.10, 0 if s > 0 else 180), [(0.19, 0.10, 0.03, 0.0), (0.15, 0.08, 0.03, 0.40), (0.16, 0.08, 0.03, 0.62)], n=4)
            loft(p, "tom_paint", up(x, 0.06, s * 0.68), [(0.15, 0.14, 0.04, 0.0), (0.11, 0.12, 0.04, 0.18), (0.24, 0.24, 0.05, 0.34)], n=4)
            for a in (-0.255, 0.255):
                nut(p, at(x + a, 0.022, s * 0.195), 0.012)
    for s in (-1, 1):
        loft(p, "tom_paint", up(0, 0.395, s * 0.68), [(4.68, 0.34, 0.05, 0.0), (4.70, 0.36, 0.05, 0.008), (4.70, 0.36, 0.05, 0.040), (4.69, 0.35, 0.05, 0.046)], n=4)
        for j in range(6):
            x = -1.95 + 0.78 * j
            if k == 0:
                if (s, j) in ((1, 4), ):  # a pad that went to somebody's berth
                    for a in (-0.30, 0.30):
                        button(p, up(x + a, 0.441, s * 0.68), 0, 0, 0.0)
                    continue
                loft(p, "tom_moss" if (s, j) != (-1, 1) else "tom_grey", up(x + q.uniform(-0.006, 0.006), 0.439, s * 0.68, q.uniform(-0.8, 0.8)), [(0.715, 0.300, 0.05, 0.0), (0.730, 0.314, 0.06, 0.012), (0.722, 0.306, 0.056, 0.024), (0.660, 0.250, 0.05, 0.0325), (0.40, 0.10, 0.03, 0.0315)], n=4)
            else:
                for i in range(4):
                    p.box("tom_cane", at(x, 0.4555, s * 0.68 + (i - 1.5) * 0.080), (0.774, 0.026, 0.074), 0.004)
    if k == 0:
        for n, x, z in (("cup1", -1.32, 0.20), ("cup2", -0.42, -0.24), ("cup3", 0.36, 0.26), ("cup4", 1.22, -0.18), ("cup1", 1.62, 0.23), ("cup3", -2.0, -0.22), ("cup2", -1.86, 0.03), ("cup4", -0.03, -0.27), ("cup2", 1.98, -0.05)):
            mark(p, at(x, 0.7480, z, x * 90, -90), n, 0.088)
        mark(p, at(0.88, 0.7480, 0.05, 20, -90), "rub1", 0.42)
        # A cup turned over on something, and a slip of paper under its edge.
        p.lathe("tom_white", at(0.62, 0.7485, 0.205), [(0.040, 0.0), (0.038, 0.074), (0.034, 0.080), (0, 0.080)], 16)
        p.pipe("tom_white", [at(0.62, 0.7485, 0.205, 35) @ Vector(v) for v in ((0.037, 0.016, 0), (0.062, 0.018, 0), (0.062, 0.056, 0), (0.036, 0.060, 0))], 0.0045, 0.018, 6)
        p.box("paper", at(0.775, 0.7484, 0.190, 8), (0.26, 0.0008, 0.085), 0)
        mark(p, at(0.785, 0.7490, 0.190, 8, -90), "note_back", 0.058)
    else:
        for n, x, z in (("cup4", -0.72, 0.22), ("cup1", 1.05, -0.25), ("cup2", 1.9, 0.18)):
            mark(p, at(x, 0.7470, z, x * 70, -90), n, 0.088)
        # What somebody was in the middle of: a boot last, thread, a heel with no boot to it.
        p.box("tom_top", at(-1.36, 0.7475, -0.10, 6), (0.52, 0.003, 0.36), 0.001)
        loft(p, "tom_cane", at(-1.42, 0.749, -0.12, 24, -90), [(0.070, 0.235, 0.032, 0.0), (0.078, 0.245, 0.036, 0.030), (0.060, 0.150, 0.030, 0.062, 0, 0.040), (0.052, 0.074, 0.026, 0.110, 0, 0.082)], n=4)
        p.lathe("tom_cane", at(-1.20, 0.749, -0.02), [(0, 0), (0.021, 0), (0.021, 0.005), (0.016, 0.007), (0.016, 0.049), (0.021, 0.051), (0.021, 0.056), (0, 0.056)], 10)
        loft(p, "strap", at(-1.22, 0.749, -0.19, -30, -90), [(0.070, 0.075, 0.030, 0.0), (0.066, 0.071, 0.028, 0.016)], n=4)
        p.tube("tom_cast", (-1.30, 0.754, 0.04), (-1.20, 0.754, 0.075), 0.006, 7), p.tube("steel", (-1.20, 0.754, 0.075), (-1.13, 0.7535, 0.099), 0.0018, 5)
    small(p)
    return p.done()


def pane():
    """The window in the floor. A cast coaming to sit on, two bars under the glass, a rail for a hand at either end; round it the wool of trousers has
    done in forty years what a file does in a day."""
    p = Raw("HomePane")
    w, d = PANE[2], PANE[3]
    loft(p, "tom_paint", up(0, -0.02, 0), [(w + 0.62, d + 0.62, 0.76, 0.0), (w + 0.62, d + 0.62, 0.76, 0.085), (w + 0.60, d + 0.60, 0.75, 0.108), (w + 0.54, d + 0.54, 0.72, 0.122), (w + 0.40, d + 0.40, 0.66, 0.127)], ends=False, n=7)
    loft(p, "tom_cast", up(0, -0.02, 0), [(w + 0.40, d + 0.40, 0.66, 0.122), (w + 0.40, d + 0.40, 0.66, 0.129), (w + 0.38, d + 0.38, 0.65, 0.131), (w + 0.06, d + 0.06, 0.52, 0.131), (w - 0.03, d - 0.03, 0.485, 0.121), (w - 0.06, d - 0.06, 0.47, 0.095), (w - 0.06, d - 0.06, 0.47, -0.02)], ends=False, n=7)
    skin(p, "rubber", [[Vector((x, y, -z)) for x, z in rounded(w - 0.06 - i * 2, d - 0.06 - i * 2, 0.47, 7)] for i, y in ((-0.002, 0.010), (0.020, 0.008), (0.030, -0.014), (0.030, -0.060), (-0.002, -0.060))], ends=False)
    shell(p, "glass", up(0, -0.035, 0), (w - 0.02, d - 0.02, 0.04), 0.49, 0)
    for x in (-w / 6, w / 6):
        loft(p, "tom_paint", at(x, -0.175, -d / 2 + 0.01), [(0.066, 0.22, 0.010, 0.0), (0.066, 0.22, 0.010, d - 0.02)], n=3)
        p.box("rubber", at(x, -0.060, 0), (0.050, 0.010, d - 0.10), 0)
    out = rounded(w + 0.51, d + 0.51, 0.70, 7)
    long = [math.dist(out[k], out[(k + 1) % len(out)]) for k in range(len(out))]
    for k in range(44):  # what holds it down, every hand's length
        s, j = sum(long) * k / 44, 0
        while s > long[j]:
            s, j = s - long[j], j + 1
        a, b = out[j], out[(j + 1) % len(out)]
        button(p, up(0, 0.1035, 0), a[0] + (b[0] - a[0]) * s / long[j], a[1] + (b[1] - a[1]) * s / long[j], 0.0, 0.0125)
    for s in (-1, 1):
        x = s * (w / 2 + 0.20)
        p.pipe("tom_cast", [(x, 0.10, -0.9), (x, 0.62, -0.9), (x, 0.62, 0.9), (x, 0.10, 0.9)], 0.0205, 0.18, 13)
        for z in (-0.9, 0.0, 0.9):
            if z == 0.0:
                p.tube("tom_cast", (x, 0.10, z), (x, 0.61, z), 0.0145, 10)
                p.lathe("tom_cast", at(x, 0.62, z, 0, FACE), [(0.0205, -0.030), (0.0250, -0.026), (0.0250, 0.026), (0.0205, 0.030)], 13)
            p.lathe("tom_cast", at(x, 0.108, z), [(0.052, 0), (0.050, 0.008), (0.028, 0.016), (0.024, 0.034), (0.0205, 0.036)], 14)
    small(p)
    return p.done()


def lamp():
    """The one that was left on. It is a lamp for working on hulls by, on a cast foot with its cell in it, bent over the edge of the glass and pointed down
    and out. Somebody has lashed it to the rail, so that nobody should knock it. Its foot at 0, its glass over +x 1.10."""
    p = Raw("HomeLamp")
    loft(p, "tag_yellow", up(0, 0, 0), [(0.56, 0.46, 0.08, 0.0), (0.56, 0.46, 0.08, 0.020), (0.54, 0.44, 0.075, 0.034), (0.42, 0.34, 0.07, 0.070)], n=5)
    loft(p, "tag_yellow", up(0, 0.066, 0), [(0.42, 0.34, 0.05, 0.0), (0.42, 0.34, 0.05, 0.36), (0.40, 0.32, 0.045, 0.385), (0.30, 0.24, 0.04, 0.440)], n=5)
    for y in (0.150, 0.375):
        loft(p, "cast_dark", up(0, y, 0), [(0.428, 0.348, 0.052, 0.0), (0.428, 0.348, 0.052, 0.012)], n=5)
    for x in (-0.24, 0.24):
        for z in (-0.19, 0.19):
            nut(p, at(x, 0.028, z), 0.009)
    louvre(p, at(0, 0, 0.170), 0.0, 0.30, 0.18, 0.075, 0.0, 4)
    for s in (-1, 1):  # where a line goes in
        loft(p, "cast_dark", at(s * 0.10, 0.26, 0.150), [(0.125, 0.125, 0.03, 0.0), (0.125, 0.125, 0.03, 0.036), (0.110, 0.110, 0.028, 0.048)], n=4)
    p.pipe("steel", [(0, 0.50, 0), (0, 1.18, 0), (0.34, 1.62, 0), (0.94, 1.50, 0)], 0.0235, 0.16, 14)
    p.lathe("tag_yellow", at(0, 0.50, 0), [(0.075, 0.0), (0.070, 0.030), (0.040, 0.050), (0.036, 0.090), (0.0235, 0.095)], 18)
    p.lathe("cast_dark", at(0, 1.10, 0), [(0.0235, -0.060), (0.038, -0.052), (0.038, 0.052), (0.0235, 0.060)], 14)
    p.tube("tag_red", (0, 1.10, 0.030), (0, 1.10, 0.075), 0.007, 8), loft(p, "tag_red", at(0, 1.10, 0.075), [(0.075, 0.018, 0.008, 0.0), (0.075, 0.018, 0.008, 0.012)], n=3)
    head_ = at(1.06, 1.42, 0, 0, 0, -8)
    p.lathe("tag_yellow", head_, [(0.0, 0.17), (0.075, 0.17), (0.082, 0.164), (0.100, 0.12), (0.135, 0.06), (0.255, -0.05), (0.272, -0.118), (0.276, -0.130), (0.268, -0.132)], 34)
    p.lathe("tom_white", head_, [(0.268, -0.132), (0.262, -0.118), (0.244, -0.054), (0.110, 0.03), (0, 0.03)], 34)
    for k in range(5):  # fins behind the glass, for the heat of it
        p.lathe("cast_dark", head_ @ at(0, 0.115 + 0.013 * k, 0), [(0.085, -0.002), (0.112 - 0.006 * k, -0.002), (0.112 - 0.006 * k, 0.002), (0.08, 0.002)], 24)
    p.lathe("bulb", head_, [(0.0, -0.075), (0.20, -0.075), (0.222, -0.06), (0.10, 0.02), (0, 0.02)], 30)
    for k in range(3):
        a = k * math.tau / 3
        p.tube("steel", head_ @ Vector((0.268 * math.cos(a), -0.128, 0.268 * math.sin(a))), head_ @ Vector((0.0, -0.165, 0.0)), 0.0045, 7)
    for r in (0.09, 0.18):
        p.pipe("steel", [head_ @ Vector((r * math.cos(t * math.tau / 24), -0.165 + 0.037 * r / 0.268, r * math.sin(t * math.tau / 24))) for t in range(25)], 0.0032, 0, 6)
    flex(p, [(0.06, 0.46, 0.05), (0.045, 0.70, 0.050), (0.035, 1.02, 0.045), (0.05, 1.26, 0.040), (0.36, 1.655, 0.030), (0.80, 1.590, 0.026), (0.97, 1.575, 0.012), (1.02, 1.560, 0.0)], 0.0095, "cable", False, None, 8)
    for v in ((0.0, 0.80, 0.0), (0.17, 1.40, 0.0), (0.62, 1.564, 0.0)):
        p.lathe("strap", at(*v, 0, 0, 0 if v[0] == 0 else (-38 if v[0] < 0.4 else -101)) @ at(0, 0, 0.012), [(0.034, -0.011), (0.0375, -0.010), (0.0375, 0.010), (0.034, 0.011)], 12)
    # Cord: four turns about the foot, then to the rail and four about that.
    for k in range(4):
        y = 0.205 + 0.0125 * k
        line = [(x * 1.0, -z) for x, z in rounded(0.436, 0.356, 0.055, 4)]
        p.pipe("lagging", [(x, y + 0.004 * math.sin(3 * j + k), z) for j, (x, z) in enumerate([*line, line[0]])], 0.0062, 0, 6)
    for k in range(3):
        p.pipe("lagging", [(0.222, 0.212 + 0.012 * k, -0.02 + 0.02 * k), (0.34, 0.40 + 0.01 * k, 0.0), (0.440, 0.596 + 0.004 * k, -0.012 + 0.012 * k)], 0.0058, 0.05, 6)
    for k in range(5):
        p.pipe("lagging", [(0.450 + 0.0262 * math.cos(t * math.tau / 12), 0.62 + 0.0262 * math.sin(t * math.tau / 12), -0.026 + 0.0125 * (k + t / 12)) for t in range(13)], 0.0058, 0, 6)
    small(p)
    return p.done()


def plant():
    """What the ship's own mind gave them: a small plant of the sort that never goes out, taken from the works and let into the wall here. A ribbed cask on
    its side, half of it in the wall. A plate on top, where hands were warmed. Faces +z, its foot at 0, the wall's face at z -0.60."""
    p = Raw("HomePlant")
    y, back = 0.62, -0.60
    p.box("shadow", at(0, 0.686, back - 0.030), (1.92, 1.36, 0.012), 0)
    # The hole was cut by hand, and edged with four lengths of angle by somebody who could weld.
    for (x, h, a, b) in ((0, 0.040, 1.94, 0.080), (0, 1.330, 1.94, 0.084), (-0.930, 0.685, 0.080, 1.210), (0.930, 0.685, 0.080, 1.210)):
        p.box("tom_paint", at(x, h, back + 0.016), (a, b, 0.040), 0.004)
    for k in range(6):
        for h in (0.040, 1.330):
            nut(p, at(-0.86 + 0.344 * k, h, back + 0.036, 0, FACE), 0.010)
    p.box("lagging", at(0, 0.686, back - 0.012), (1.78, 1.21, 0.014), 0)
    for k in range(5):
        p.box("strap", at(-0.72 + 0.36 * k, 0.686, back - 0.003), (0.030, 1.21, 0.004), 0.001)
    turn = at(0, y, -0.20, 0, 0, 90)
    p.lathe("tom_white", turn, [(0, -0.66), (0.10, -0.657), (0.22, -0.635), (0.305, -0.585), (0.338, -0.53), (0.345, -0.48), (0.345, 0.48), (0.338, 0.53), (0.305, 0.585), (0.22, 0.635), (0.10, 0.657), (0, 0.66)], 36)
    for k in range(17):
        p.lathe("cast_dark", turn @ at(0, -0.448 + 0.056 * k, 0), [(0.34, -0.0042), (0.428, -0.0030), (0.430, 0.0), (0.428, 0.0030), (0.34, 0.0042)], 36)
    for s in (-1, 1):
        p.lathe("tom_cast", turn @ at(0, s * 0.545, 0), [(0.325, -0.034), (0.452, -0.034), (0.462, -0.026), (0.462, 0.026), (0.452, 0.034), (0.300, 0.034)][::1], 36)
        for k in range(16):
            nut(p, turn @ at(0, s * 0.579, 0, k * 22.5) @ at(0.415, 0, 0, 0, 0, 0 if s > 0 else 180), 0.009)
        p.lathe("tom_cast", turn @ at(0, s * 0.655, 0), [(0.060, -0.02), (0.060, 0.006), (0.040, 0.012), (0, 0.012)] if s > 0 else [(0.060, 0.02), (0.060, -0.006), (0.040, -0.012), (0, -0.012)], 14)
        # A saddle at either end, on a plate that spreads it over a floor that was never meant for it.
        p.box("tom_paint", at(s * 0.535, 0.011, -0.18), (0.26, 0.022, 0.78), 0.003)
        arc = [(-0.20 + 0.455 * math.cos(math.radians(t)), y + 0.455 * math.sin(math.radians(t))) for t in range(208, 333, 8)]
        pierced(p, "tom_paint", at(s * 0.535, 0, 0, -90), [(0.150, 0.022), *[(u, v) for u, v in reversed(arc)], (-0.535, 0.022)], [], 0.030, 0.003)
        for z in (-0.50, 0.15):
            for a in (-0.09, 0.09):
                nut(p, at(s * 0.535 + a, 0.022, z), 0.012)
        p.pipe("steel", [(s * 0.545, y + 0.440, -0.27), (s * 0.545, y + 0.545, -0.27), (s * 0.545, y + 0.545, -0.13), (s * 0.545, y + 0.440, -0.13)], 0.0165, 0.05, 10)
    # The plate on top is worn through its paint to the metal, in the shape of two hands put down side by side.
    loft(p, "tom_cast", up(-0.02, y + 0.428, -0.20), [(0.62, 0.30, 0.04, 0.0), (0.62, 0.30, 0.04, 0.010), (0.606, 0.286, 0.036, 0.0145)], n=4)
    for x in (-0.29, 0.25):
        for z in (-0.32, -0.08):
            button(p, up(x, y + 0.4425, z), 0, 0, 0.0, 0.009)
    # Where a line goes in: a box made for this by hand, its lid not quite square.
    p.box("tom_paint", at(0, 0.60, 0.24), (0.30, 0.20, 0.12), 0.004)
    c = at(0, 0.60, 0.30, 0, 0, 1.2)
    loft(p, "cast_dark", c, [(0.46, 0.30, 0.022, 0.0), (0.46, 0.30, 0.022, 0.110), (0.448, 0.288, 0.018, 0.120)], n=4)
    loft(p, "tom_paint", c @ at(0, 0, 0.119), [(0.430, 0.270, 0.016, 0.0), (0.430, 0.270, 0.016, 0.006), (0.424, 0.264, 0.014, 0.009)], n=3)
    for x in (-0.195, 0.195):
        for v in (-0.115, 0.115):
            button(p, c, x, v, 0.127, 0.008)
    flex(p, [(-0.23, 0.56, 0.36), (-0.33, 0.52, 0.35), (-0.380, 0.34, 0.24), (-0.385, 0.20, 0.00), (-0.385, 0.16, -0.30), (-0.385, 0.16, back - 0.01)], 0.017, "cable", False, None, 9)
    p.lathe("cast_dark", at(-0.232, 0.558, 0.36, 0, 0, 90), [(0.030, -0.012), (0.030, 0.010), (0.024, 0.016), (0.017, 0.018)], 12)
    p.lathe("tom_cast", at(-0.385, 0.16, back - 0.004, 0, FACE), [(0.036, 0.0), (0.036, 0.008), (0.022, 0.014), (0.017, 0.014)], 12)
    small(p)
    return p.done()


def stall():
    """Where the droid of the house stood when nobody wanted it: a padded back, two plates for its feet, an arm that fed it. Its feet have worn the plates,
    and its shoulders the pads. Backs on a wall and faces +z."""
    p = Raw("HomeStall")
    loft(p, "tom_paint", at(0, 1.05, 0.0), [(1.24, 2.08, 0.10, 0.0), (1.24, 2.08, 0.10, 0.016), (1.23, 2.07, 0.096, 0.020)], n=4)
    for s in (-1, 1):  # two uprights, pressed, with a foot each
        loft(p, "tom_paint", up(s * 0.555, 0, 0.135), [(0.090, 0.24, 0.018, 0.0), (0.090, 0.24, 0.018, 1.98), (0.080, 0.19, 0.016, 2.06), (0.070, 0.10, 0.014, 2.09)], n=3)
        for y in (0.30, 0.86, 1.42, 1.92):
            button(p, at(s * 0.601, 0, 0, 90 * s), -0.135 * s, y, 0.0, 0.011)
    p.box("tom_paint", at(0, 2.050, 0.110), (1.06, 0.050, 0.180), 0.006)
    for y, h, m in ((0.72, 0.34, "tom_moss"), (1.14, 0.34, "tom_moss"), (1.50, 0.24, "tom_grey")):
        loft(p, m, at(0, y, 0.018), [(0.600, h, 0.06, 0.0), (0.610, h + 0.010, 0.07, 0.030), (0.596, h - 0.004, 0.066, 0.064), (0.52, h - 0.08, 0.05, 0.086), (0.24, h * 0.3, 0.03, 0.080)], n=5)
        p.box("tom_paint", at(0, y - h / 2 - 0.028, 0.030), (0.66, 0.018, 0.026), 0.003)
    loft(p, "tom_paint", up(0, 0.0, 0.50), [(1.20, 0.98, 0.06, 0.0), (1.20, 0.98, 0.06, 0.036), (1.186, 0.966, 0.055, 0.043)], n=4)
    for x in (-0.24, 0.24):
        for z in (0.24, 0.72):
            loft(p, "steel", up(x, 0.041, z), [(0.250, 0.230, 0.04, 0.0), (0.250, 0.230, 0.04, 0.010), (0.240, 0.220, 0.036, 0.0145)], n=4)
            for a in (-0.09, 0.09):
                for b in (-0.08, 0.08):
                    p.lathe("shadow", at(x + a, 0.0556, z + b), [(0.006, 0.0), (0, 0.0002)], 8)
    # The arm that came round to it, folded home. Two sockets beside it, where the lamp's line was made fast.
    loft(p, "cast_dark", at(0.515, 1.06, 0.245), [(0.10, 0.17, 0.02, 0.0), (0.10, 0.17, 0.02, 0.024), (0.09, 0.16, 0.018, 0.030)], n=3)
    p.pipe("tom_cast", [(0.515, 1.10, 0.262), (0.515, 1.10, 0.400), (0.300, 1.06, 0.500)], 0.0165, 0.07, 11)
    p.lathe("tom_cast", at(0.515, 1.10, 0.300, 0, FACE), [(0.0165, -0.02), (0.028, -0.016), (0.028, 0.016), (0.0165, 0.02)], 14)
    p.lathe("cast_dark", fit.aim((0.32, 1.0637, 0.4907), (0.27, 1.0544, 0.5140)), [(0.0165, -0.03), (0.026, -0.026), (0.026, 0.022), (0.020, 0.030), (0.012, 0.030), (0.012, 0.012), (0, 0.012)], 14)
    flex(p, [(0.515, 1.02, 0.265), (0.505, 0.985, 0.330), (0.470, 0.985, 0.420), (0.395, 1.030, 0.462), (0.350, 1.055, 0.478)], 0.0065, "cable", False, None, 7)
    for x in (-0.44, -0.65):
        p.box("cast_dark", at(x, 0.72, 0.120), (0.13, 0.13, 0.14), 0.008)
        loft(p, "cast_dark", at(x, 0.72, 0.186), [(0.140, 0.140, 0.03, 0.0), (0.140, 0.140, 0.03, 0.038), (0.126, 0.126, 0.026, 0.050)], n=4)
    p.tube("cable", (-0.545, 0.72, 0.12), (-0.50, 0.72, 0.12), 0.010, 8)
    mark(p, at(0.0, 1.80, 0.0205), "stall", 0.115)
    mark(p, at(0.0, 0.40, 0.0205), "rub3", 0.30)
    small(p)
    return p.done()


# --- the lock ------------------------------------------------------------------------------------------------------------------------------------

def hanger(p, w, n, turn):
    """For a suit that stood up by itself: a cast peg, a hook on it, and two broad shoulders of cane. `w`: where the peg is."""
    peg(p, w, 0, 0, 0.0, 0.075)
    p.box("tom_paint", w @ at(0, 0.115, 0.002), (0.082, 0.062, 0.003), 0.001)
    mark(p, w @ at(0, 0.115, 0.0036), f"b{n}", 0.040)
    for s in (-1, 1):
        button(p, w, s * 0.034, 0.115 + s * 0.023, 0.0034, 0.005)
    c = w @ at(0, 0.012, 0.046, 0, 0, turn)
    p.pipe("steel", [c @ Vector(v) for v in ((-0.022, -0.012, 0), (-0.020, 0.006, 0), (0, 0.010, 0), (0.021, 0.002, 0), (0.014, -0.030, 0), (0, -0.046, 0), (0, -0.092, 0))], 0.0036, 0.012, 8)
    rows = []
    for k in range(15):
        t = k / 14 * 2 - 1
        x, y, deep, high = 0.255 * t, -0.092 - 0.075 * abs(t) ** 1.7, 0.012 + 0.020 * abs(t) ** 1.5, 0.017 - 0.004 * abs(t)
        rows.append([c @ Vector((x, y + high * math.sin(a), deep * math.cos(a) - 0.010 * t * t)) for a in (i * math.tau / 12 for i in range(12))])
    skin(p, "tom_cane", rows, smooth=True)
    p.pipe("steel", [c @ Vector(v) for v in ((-0.205, -0.150, -0.004), (-0.200, -0.215, -0.004), (0.200, -0.215, -0.004), (0.205, -0.150, -0.004))], 0.0036, 0.018, 8)


def lock():
    p = Raw("HomeWallsD")
    n = [12.58, 13.42, 14.36, 15.52, 16.30, 17.33]
    wall(p, NORTH, n, 71, ribs=(2,), frieze=DECKHEAD, number=18)
    wall(p, SOUTH, [-x for x in reversed([12.58, 13.84, 14.70, 15.98, 16.62, 17.33])], 72, ribs=(3,), odd={1: "tom_paint"}, frieze=DECKHEAD, number=20)
    e = [-7.43, -6.36, -5.44, -4.08, -3.18, -2.30, -0.98, 0.72, 1.62, 2.88, 3.72, 5.02, 6.24, 7.43]
    wall(p, LAST, e, 73, ribs=(4, 9), odd={10: "gone"}, frieze=DECKHEAD, number=21)
    w = face(P3, 1)  # its x is -z
    beside(p, w, 2.20, 0.89, [-7.43, -6.10, -5.24, -4.02, -2.46, -0.89], [0.89, 2.12, 2.94, 4.30, 5.38, 6.22, 7.43], 74, l_ribs=(2,), r_ribs=(3,), r_number=17, r_odd={4: "low"})
    for z in (-1, 1):
        corner(p, P3 + THICK, z * SIDE, 1, -z), leg(p, EAST, z * SIDE, -1, -z)
    mark(p, LAST @ at(-1.64, 0.55, 0.004), "boat1", 0.30), mark(p, LAST @ at(2.11, 0.55, 0.004), "boat2", 0.30)
    mark(p, w @ at(2.52, 1.62, 0.004), "well", 0.15)
    mark(p, w @ at(3.62, 1.56, 0.004), "take", 0.40, 1.2), mark(p, w @ at(4.08, 1.51, 0.004), "leave", 0.34, -2)
    for x, y in ((3.62, 1.745), (4.085, 1.668)):
        p.lathe("steel", w @ at(x, y, 0.004, 0, FACE), [(0.0055, 0), (0.0050, 0.004), (0, 0.005)], 8)
    # Two lines that went out to a boat with whoever was making it fast, coiled as they came in.
    for k, (z, r) in enumerate(((3.10, 0.235), (3.98, 0.225))):
        c = w @ at(-z, 1.42, 0.0)
        p.lathe("tom_cast", c @ at(0, 0.17, 0.0, 0, FACE), [(0.060, 0), (0.060, 0.006), (0.036, 0.012), (0.036, 0.085), (0.050, 0.090), (0.050, 0.096), (0, 0.098)], 16)
        for j in range(5):
            line = [c @ Vector(((r - 0.012 * (j % 2) + 0.006 * math.sin(3 * t + j)) * math.cos(t), (r + 0.030 - 0.010 * j) * math.sin(t) - 0.030 - 0.012 * j, 0.022 + 0.015 * j)) for t in (i * math.tau / 26 for i in range(27))]
            p.pipe("tag_yellow" if k == 0 else "rope", line, 0.0095, 0, 7)
        p.pipe("tag_yellow" if k == 0 else "rope", [c @ Vector((0.03 + r * 0.5, -r * 0.86 - 0.03, 0.062)), c @ Vector((0.05, -r - 0.06, 0.090)), c @ Vector((-0.02, -r - 0.10, 0.080)), c @ Vector((-0.02, -r - 0.30 - 0.05 * k, 0.060))], 0.0095, 0.05, 7)
        p.lathe("tom_cast", c @ at(-0.02, -r - 0.33 - 0.05 * k, 0.060), [(0, -0.050), (0.013, -0.046), (0.013, 0.020), (0.0165, 0.024), (0.0165, 0.040), (0.0095, 0.046)], 12)
    # A gauge of what is on the other side of the lid; it is dead. A handle to let it by.
    c = w @ at(1.40, 1.40, 0.0)
    loft(p, "tom_cast", c, [(0.17, 0.32, 0.02, 0.0), (0.17, 0.32, 0.02, 0.020), (0.16, 0.31, 0.018, 0.026)], n=3)
    fit.gauge(p, c @ at(0, 0.03, 0.026), 0.0, 0.19)
    p.tube("tom_cast", c @ Vector((0, -0.16, 0.012)), c @ Vector((0, -0.44, 0.012)), 0.010, 9)
    p.lathe("tom_cast", w @ at(1.40, 0.96, 0.012), [(0.010, 0.0), (0.018, 0.004), (0.018, 0.030), (0.010, 0.036)], 10)
    outlet(p, w, -6.62, 0.62), outlet(p, LAST, 6.70, 0.62)
    # Boat suits hung here, to be got into at a run: four hangers, broad in the shoulder, each with its number over it. Under them, at the height of a
    # shoulder, the line that sixty people leaned on to get a leg in.
    for k, (f, x, y, turn) in enumerate(((LAST, 1.95, 1.95, 2), (LAST, 2.53, 1.95, -3), (w, -2.80, 2.08, -2), (w, -3.60, 2.08, 5))):
        hanger(p, f @ at(x, y, 0.0), k + 1, turn)
    mark(p, LAST @ at(2.24, 1.40, 0.004), "lean1", 0.095), mark(p, w @ at(-1.72, 1.40, 0.004), "lean2", 0.105)
    # The deck, for whoever was new to it, framed.
    c = LAST @ at(1.17, 1.89, 0.0)
    p.box("paper", c @ at(0, 0, 0.004), (0.600, 0.386, 0.002), 0)
    mark(p, c @ at(0, 0, 0.0052), "plan", 0.374)
    bezel(p, "tom_cast", c, (0.634, 0.420, 0.008), (0.586, 0.372, 0.003), 0.016, 0.003, n=2)
    for x in (-1, 1):
        button(p, c, x * 0.305, 0.0, 0.0155, 0.007)
    # Grips either side of each well, for a droid that was seeing somebody off, and for the somebody.
    for x in (-2.74, 0.94, 3.34):
        fit.grab_rail(p, LAST @ at(x, 1.30, 0.0, 0, 0, 90), 0.50, "tag_yellow", 0.060)
    louvre(p, LAST, -5.90, 2.86, 0.52, 0.22, 0.001), louvre(p, w, -4.60, 2.78, 0.52, 0.20, 0.001)
    mark(p, LAST @ at(-5.90, 2.24, 0.004), "wept1", 0.66)
    mark(p, w @ at(-1.70, 0.45, 0.004), "kick", 0.30), mark(p, SOUTH @ at(-13.2, 0.50, 0.004), "kick2", 0.32)
    small(p)
    return p.done()


def over_lock():
    p = Raw("HomeOverD")
    deckhead(p, P3 + 0.02, X1 - 0.02, [14.98], 91, mat="tom_enamel", glare=lambda x, z: any(math.hypot(x - a, z - b) < 1.7 for a, b in WELLS))
    runs(p, P3, EAST, 0)
    for z, r, _, _ in WATER:  # here is where all of it turned down to the boats, and was shut off
        p.lathe("tom_cast", at(EAST - 0.004, HANGS, z, 0, 0, 90), [(r, 0.060), (r + 0.004, 0.058), (r + 0.004, 0.020), (r + 0.018, 0.012), (r + 0.018, 0.0), (0, 0.0)], 14)
    for z in DUCTS:
        bezel(p, "tom_cast", at(EAST, HANGS, z, -90), (0.37, 0.196, 0.05), (0.302, 0.128, 0.037), 0.012, 0.003, n=4)
    for x, z, al, c in ((14.0, 0.0, False, True), (16.2, 0.0, False, True), (14.0, -4.3, False, True), (14.0, 4.4, False, False)):
        dead_lamp(p, x, z, al, c)
    # Over each well, an eye in the beam and a block, that a boat's lid was lifted by.
    for _, z in WELLS:
        c = Vector((14.98, BEAM, z))
        loft(p, "tom_cast", up(c.x, c.y - 0.022, c.z), [(0.22, 0.12, 0.02, 0.0), (0.22, 0.12, 0.02, 0.022)], n=3)
        p.pipe("steel", [c + Vector((0.036 * math.cos(t), -0.052 + 0.036 * math.sin(t), 0)) for t in (i * math.tau / 16 for i in range(17))], 0.0085, 0, 8)
        for s in (-1, 1):
            nut(p, at(c.x + s * 0.085, c.y - 0.022, c.z, 0, 180), 0.010)
    head(p, 13.4)
    small(p)
    return p.done()


def hooks(k):
    """Two rows of ten, on a board as long as the wall, and a coat on none of them. Under them a rack for thirty pairs of boots. Each board was put up by
    somebody else. Faces +z; its middle at 0, the deck at 0."""
    p, q = Raw(f"HomeHooks{'ABC'[k]}"), random.Random(101 + k)
    for j, y in enumerate((1.36, 1.80)):
        if k == 1:  # planked with cane, in two lengths
            for a, b in ((-1.95, 0.24), (0.243, 1.95)):
                p.box("tom_cane", at((a + b) / 2, y, 0.003), (b - a, 0.125, 0.024), 0.004)
        else:
            loft(p, ("tom_paint", "", "tom_enamel")[k], at(0, y, -0.012), [(3.90, 0.125, 0.012, 0.0), (3.90, 0.125, 0.012, 0.022), (3.89, 0.115, 0.010, 0.027)], n=2)
        for x in (-1.86, -0.62, 0.62, 1.86):
            button(p, at(0, 0, 0.0145), x, y + 0.040, 0.0, 0.010)
        for i in range(10):
            x = -1.755 + 0.39 * i
            if (k, j, i) in ((0, 0, 6), (1, 1, 2), (2, 1, 8)):  # one is gone from each, and its two holes are left
                for v in (-0.012, 0.016):
                    p.lathe("shadow", at(x, y + v, 0.0151, 0, FACE), [(0.0035, 0), (0, 0.0002)], 7)
                continue
            m = "tom_cast" if (k, i) != (2, 3) else "steel"
            loft(p, m, at(x, y + 0.004, 0.014), [(0.026, 0.066, 0.012, 0.0), (0.026, 0.066, 0.012, 0.004), (0.018, 0.056, 0.009, 0.007)], n=3)
            bend = q.uniform(-0.004, 0.004) + (0.018 if (k, j, i) == (0, 1, 3) else 0)
            p.pipe(m, [(x, y + 0.012, 0.018), (x + bend * 0.4, y - 0.010, 0.072), (x + bend * 0.8, y - 0.060, 0.080), (x + bend, y - 0.066, 0.112), (x + bend, y - 0.026, 0.126)], 0.0062, 0.022, 8)
            p.lathe(m, at(x + bend, y - 0.026, 0.126), [(0, -0.009), (0.0075, -0.005), (0.009, 0.001), (0.0065, 0.008), (0, 0.010)], 9)
            # A name in a slot under each. Most of the slips have gone with who they said.
            if (i * 3 + j * 5 + k) % 4 == 0:
                p.box("paper", at(x + q.uniform(-0.004, 0.004), y - 0.106, 0.004, 0, 0, q.uniform(-3, 3)), (0.112, 0.038, 0.002), 0)
            p.box("tom_cast", at(x, y - 0.127, 0.0040), (0.124, 0.006, 0.009), 0.001)
    for y in (0.16, 0.42):
        for z in (0.06, 0.24):
            h = y + (0.05 if z < 0.1 else 0.0)
            p.pipe("tom_cast", [(-1.9, h, z), (1.9, h, z)], 0.0095, None, 9)
    for x in (-1.9, -0.63, 0.63, 1.9):
        w = at(x, 0.28, 0.14, 90)
        loft(p, "tom_paint", w @ at(0, 0, -0.012), [(0.32, 0.56, 0.05, 0.0), (0.32, 0.56, 0.05, 0.024)], n=4)
        loft(p, "tom_paint", w @ at(0, 0, 0.012), [(0.24, 0.48, 0.04, 0.0), (0.232, 0.472, 0.036, 0.003)], n=3)
    if k == 0:
        p.tube("steel", (-1.10, 0.445, 0.05), (-0.80, 0.445, 0.055), 0.0045, 7), loft(p, "tom_cast", at(-0.80, 0.445, 0.055, 90), [(0.034, 0.010, 0.004, 0.0), (0.040, 0.004, 0.002, 0.10)], n=2)  # what boots were pulled on by
    if k == 2:
        p.box("tom_cane", at(1.24, 0.500, 0.15, 6), (0.20, 0.030, 0.060), 0.004)  # a brush
        p.box("lagging", at(1.24, 0.476, 0.15, 6), (0.185, 0.022, 0.050), 0.002)
    small(p)
    return p.done()


def last_door():
    """It goes aside along +z into the wall. Drawn shut, its middle at the way's own, its foot at 0. What it is cut on has no mark and no line."""
    p = Raw("HomeLeaf")
    w = at(0, 1.13, 0, 90)
    loft(p, "tom_paint", w @ at(0, 0, -0.040), [(1.700, 2.285, 0.06, 0.0), (1.716, 2.300, 0.066, 0.008), (1.716, 2.300, 0.066, 0.072), (1.700, 2.285, 0.06, 0.080)], n=4)
    for s in (-1, 1):
        f = at(0, 0, 0, 90 * s) @ at(0, 0, 0.040)
        for y, h in ((0.445, 0.62), (1.40, 1.16)):
            loft(p, "tom_paint", f @ at(0, y, 0), [(1.44, h, 0.10, 0.0), (1.425, h - 0.015, 0.094, 0.007), (1.38, h - 0.06, 0.08, 0.008)], n=5)
        p.box("tom_cast", f @ at(0, 0.075, 0.002), (1.62, 0.130, 0.005), 0.001)
        for k in range(7):
            button(p, f, -0.75 + 0.25 * k, 0.105, 0.004, 0.009)
        for x in (-0.79, 0.79):
            for y in (0.32, 1.13, 1.98):
                button(p, f, x, y, 0.0, 0.013)
        p.pipe("tom_cast", [f @ Vector(v) for v in ((s * 0.56, 1.00, 0.006), (s * 0.56, 1.00, 0.036), (s * 0.56, 1.30, 0.036), (s * 0.56, 1.30, 0.006))], 0.0095, 0.018, 9)
    for z in (-0.857, 0.857):
        p.box("rubber", at(0, 1.13, z), (0.044, 2.18, 0.012), 0.003)
    mark(p, at(0, 0, 0, -90) @ at(-0.12, 0.52, 0.049), "kick2", 0.34)
    small(p)
    return p.done()


def palm():
    """What opens it: a plate with the shape of a droid's hand in it, worn bright. It was never meant for people."""
    p = Raw("HomePalm")
    loft(p, "tom_paint", at(), [(0.300, 0.380, 0.045, 0.0), (0.300, 0.380, 0.045, 0.036), (0.288, 0.368, 0.040, 0.046), (0.232, 0.312, 0.03, 0.047)], n=5)
    loft(p, "steel", at(0, -0.01, 0.044), [(0.214, 0.284, 0.026, 0.0), (0.214, 0.284, 0.026, 0.005), (0.206, 0.276, 0.024, 0.0075)], n=4)
    for x, h in ((-0.055, 0.105), (0.0, 0.125), (0.055, 0.105)):
        c = at(x, 0.02 + h / 2 - 0.04, 0.0515)
        bezel(p, "steel", c, (0.042, h + 0.006, 0.021), (0.034, h - 0.002, 0.017), 0.0025, 0.001, n=4)
        shell(p, "cast_dark", c @ at(0, 0, 0.0004), (0.035, h - 0.001, 0.0008), 0.017, 0)
    c = at(0, -0.075, 0.0515)
    bezel(p, "steel", c, (0.136, 0.106, 0.043), (0.128, 0.098, 0.039), 0.0025, 0.001, n=5)
    shell(p, "cast_dark", c @ at(0, 0, 0.0004), (0.129, 0.099, 0.0008), 0.039, 0)
    for x in (-0.124, 0.124):
        for y in (-0.163, 0.163):
            button(p, at(0, 0, 0.045), x, y, 0.0, 0.009)
    p.tube("steel", (0, 0.186, 0.018), (0, 0.560, 0.018), 0.0095, 9)
    p.lathe("tom_cast", at(0, 0.186, 0.018), [(0.018, -0.004), (0.018, 0.014), (0.0095, 0.022)], 10)
    p.lathe("tom_cast", at(0, 0.572, -0.030, 0, FACE), [(0.026, 0), (0.026, 0.052), (0.018, 0.062), (0, 0.062)], 12)
    p.box("steel", at(0, 0.38, 0.012), (0.036, 0.012, 0.022), 0.002)
    small(p)
    return p.done()


def nail():
    """What the board hung on. Its head at 0, and the wall behind it."""
    p = Raw("HomeNail")
    p.tube("steel", (0, 0, -0.065), (0, 0, 0.0), 0.0055, 9)
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, 0.008), (0.011, 0.0065), (0.0135, 0.0), (0, 0.0)], 12)
    small(p)
    return p.done()


def board():
    """What hung over the last hooks: a locker's door, off its hinges, painted on the back. Faces +z, its middle at 0."""
    p = Raw("Board")
    loft(p, "tom_enamel", at(0, 0, -0.011), [(1.056, 0.736, 0.022, 0.0), (1.060, 0.740, 0.024, 0.003), (1.060, 0.740, 0.024, 0.0185), (1.055, 0.735, 0.022, 0.0215), (1.046, 0.726, 0.02, 0.022)], n=4)
    for s in (-1, 1):
        shell(p, "tom_cast", at(-0.50, s * 0.24, 0.0), (0.10, 0.09, 0.030), 0.015, 0.004)
        for v in (-0.026, 0.026):
            p.lathe("shadow", at(-0.485, s * 0.24 + v, 0.0151, 0, FACE), [(0.005, 0), (0, 0.0002)], 8)
        p.lathe("shadow", at(s * 0.42, 0.33, 0.0112, 0, FACE), [(0.0105, 0.0), (0, 0.0002)], 12)
    p.pipe("lagging", [(-0.42, 0.33, 0.004), (-0.42, 0.40, -0.004), (0.0, 0.47, -0.006), (0.42, 0.40, -0.004), (0.42, 0.33, 0.004)], 0.0045, 0.02, 7)
    small(p)
    return p.done()


# --- the lamps they strung afterwards ------------------------------------------------------------------------------------------------------------

STRING = ((2.34, 2.66, -1.26, True), (-4.55, 2.42, -1.316, True), (-8.26, 2.74, -1.52, False), (-12.72, 2.74, -1.40, True), (-6.02, 2.74, -4.55, True), (-10.44, 2.74, 4.60, True), (14.98, 2.74, -0.30, True), (11.40, 2.74, 1.05, True), (14.98, 2.74, 4.10, True), (2.34, 2.74, 4.30, True), (7.18, 2.74, -4.30, True), (-2.86, 2.74, 4.30, True))  # where each hangs, and whether it burns


def caged(p, x, y, z, lit):
    """A work lamp from the yard, in its cage, hung by its own flex over a hook."""
    c = at(x, y, z)
    p.lathe("rubber", c, [(0.0, 0.066), (0.012, 0.064), (0.020, 0.050), (0.022, 0.006), (0.030, 0.0), (0.030, -0.012), (0, -0.012)], 14)
    p.lathe("bulb" if lit else "strip_dead", c, [(0.014, -0.012), (0.027, -0.032), (0.030, -0.052), (0.022, -0.074), (0, -0.082)], 16)
    for k in range(6):
        a = k * math.tau / 6
        p.pipe("steel", [c @ Vector((r * math.cos(a), h, r * math.sin(a))) for r, h in ((0.030, -0.006), (0.047, -0.030), (0.049, -0.070), (0.026, -0.108), (0.004, -0.114))], 0.0019, 0.012, 5)
    for r, h in ((0.0485, -0.050),):
        p.pipe("steel", [c @ Vector((r * math.cos(t * math.tau / 20), h, r * math.sin(t * math.tau / 20))) for t in range(21)], 0.0019, 0, 5)


def strings():
    """When the plant could carry no more than a kilowatt, the lamps of the ceiling went out and these went up: one flex, off the foot of the lamp that is
    left on, over the doors and along the beams to the far end of the bunks."""
    p = Raw("HomeString")
    r = 0.0062
    jamb = -1.105
    points = [(5.13, 0.19, -0.05), (5.02, 0.10, -0.09), (4.90, 0.012, -0.22), (4.30, 0.010, -0.72), (3.80, 0.012, -1.00), (3.660, 0.030, jamb), (3.650, 0.40, jamb), (3.650, 1.30, jamb - 0.004), (3.650, 2.20, jamb), (3.660, 2.660, jamb - 0.05), (3.640, 2.900, -1.18)]
    flex(p, points, r, "cable", False, None, 7)
    for y in (0.40, 1.30, 2.20):
        p.box("steel", at(3.645, y, jamb), (0.012, 0.014, 0.030), 0.002)
    # Up through the plate over the door with the rest of what goes through, and then from beam to beam.
    along = [(3.640, 2.900, -1.18), (3.60, 3.04, -1.18), (P2, 3.055, -1.18), (3.05, 3.045, -1.20)]
    hung = [(2.34, 3.000, -1.26), (-0.10, 2.990, -1.30), (-2.86, 3.000, -1.26), (-3.05, 3.045, -1.20), (P1, 3.055, -1.18), (-3.78, 3.045, -1.22), (-6.02, 3.000, -1.50), (-8.26, 3.000, -1.52), (-10.44, 3.000, -1.46), (-12.72, 3.000, -1.40)]
    line = [*along]
    for a, b in zip([along[-1], *hung], hung):
        far = abs(a[0] - b[0])
        if far > 1.2:
            line.append(((a[0] + b[0]) / 2, min(a[1], b[1]) - 0.022 * far, (a[2] + b[2]) / 2))
        line.append(b)
    flex(p, line, r, "cable", False, None, 7)
    every = [*hung]
    # And one the other way, over the table to the boats, so that whoever was last out saw what they were doing.
    hung = [(5.24, 3.000, -1.34), (7.18, 3.000, -1.42), (9.42, 3.000, -1.38), (11.40, 3.000, -1.26), (12.12, 3.045, -1.20), (P3, 3.055, -1.18), (12.72, 3.045, -1.16), (14.98, 3.000, -0.30)]
    line = [(3.640, 2.900, -1.18), (3.70, 3.02, -1.20)]
    for a, b in zip([line[-1], *hung], hung):
        far = abs(a[0] - b[0])
        if far > 1.2:
            line.append(((a[0] + b[0]) / 2, min(a[1], b[1]) - 0.022 * far, (a[2] + b[2]) / 2))
        line.append(b)
    flex(p, line, r, "cable", False, None, 7)
    every += hung
    # And one off to each side, along a beam, so that nobody had to feel for a bed.
    for x, zs in ((-6.02, (-1.50, -2.30, -3.35, -4.55)), (-10.44, (-1.46, -0.20, 1.10, 2.15, 3.40, 4.60)), (11.40, (-1.24, -0.20, 1.05)), (14.98, (-0.28, 0.90, 2.05, 3.20, 4.10)), (2.34, (-1.24, -0.10, 1.00, 2.05, 3.20, 4.30)), (7.18, (-1.44, -2.10, -3.20, -4.30)), (-2.86, (-1.24, -0.10, 1.00, 2.05, 3.20, 4.30))):
        flex(p, [(x, 2.996, z) for z in zs], r, "cable", False, None, 7)
        every += [(x, 3.000, z) for z in zs[1:]]
    for wall_ in (P1, P2, P3):
        for s in (-1, 1):
            p.lathe("rubber", at(wall_ + s * (THICK + 0.001), 3.052, -1.18, 0, 0, 90), [(0.019, -0.006), (0.019, 0.006), (0.012, 0.010), (0.006, 0.010)] if s < 0 else [(0.019, 0.006), (0.019, -0.006), (0.012, -0.010), (0.006, -0.010)], 12)
    for x, _, z in [h for h in every if h[1] == 3.000]:  # tied up to each beam with whatever tape there was
        p.box("tag_yellow", at(x, 3.012, z, 12), (0.050, 0.026, 0.018), 0.003)
    for x, y, z, lit in STRING:
        top = 2.984 if x == -4.55 else 3.0
        p.pipe("cable", [(x + 0.004, top - 0.004, z), (x, y + 0.20, z), (x, y + 0.060, z)], 0.0048, 0.06, 6)
        p.lathe("tag_yellow", at(x, top - 0.020, z), [(0.0, 0.026), (0.012, 0.022), (0.013, -0.016), (0.006, -0.026), (0, -0.026)], 8)
        caged(p, x, y, z, lit)
    small(p)
    return p.done()


# --- all of it ---------------------------------------------------------------------------------------------------------------------------------

def bed_at(b):
    r, k = divmod(b, IN_ROW)
    return (FIRST - k * EVERY, 0, *ROWS[r])


STANDS = {f"HomeBunk{b:02d}": [bed_at(b)] for b in range(len(ROWS) * IN_ROW)}
ALONE = {"HomeStair": (0, 0, 0, 0), "HomeTableA": (PANE[0] - 0.4, 0, TABLES[0], 0), "HomeTableB": (PANE[0] - 0.4, 0, TABLES[1], 0), "HomePane": (PANE[0], 0, 0, 0), "HomeCounter": (PANE[0], 0, -7.02, 0), "HomeHooksA": (14.9, 0, -7.38, 0),
         "HomeHooksB": (14.9, 0, 7.38, 180), "HomeHooksC": (17.28, 0, -4.4, -90), "HomePalm": (12.20, 1.16, 1.42, -90), "HomeNail": (17.235, 2.078, 0, -90), "HomeLamp": (5.35, 0, 0, 0), "HomePlant": (0, 0, 6.85, 180), "HomeStall": (-3.60, 0, 2.05, -90)}
ROOMS = ("HomeDeck", "HomeWays", "HomeString", *(f"Home{a}{b}" for a in ("Walls", "Over") for b in "ABCD"))
STANDS |= {n: [(0, 0, 0, 0)] for n in ROOMS} | {n: [w] for n, w in ALONE.items()}
STANDS |= {"HomeLeaf": [(P3, 0, 0, 0)], "HomeSpread": [(40.0, 0, 0, 0)], "HomeFold": [(44.0, 0.8, 0.0, 30)], "Board": [(17.19, 1.62, 0, -90)]}  # what is carried off leaves no shade
DRAWS = [ground, bunk_room, stair_bay, mess, lock, ways, over_bunks, over_stair, over_mess, over_lock, stair, functools.partial(table, 0), functools.partial(table, 1), pane, counter, lamp, plant, stall,
         functools.partial(hooks, 0), functools.partial(hooks, 1), functools.partial(hooks, 2), last_door, palm, nail, board, strings, *(functools.partial(bunk, b) for b in range(len(ROWS) * IN_ROW)), spread, fold]


def draw(only=()):
    """Every piece, stood where it stands."""
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/berths.json").read_text()).items()})
    for make in DRAWS:
        name = getattr(make, "__name__", "") or f"{make.func.__name__}{make.args[0]}"
        if not only or name in only:
            make()
    every = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in every:
        o.matrix_world = TO_BLENDER @ at(*STANDS[o.name][0]) @ TO_BLENDER.inverted()
    return every


# Which pieces share a page, and how many dots across it is.
PAGES = {
    "floor": (4096, ["HomeDeck", "HomeStair"]),
    "wallsa": (4096, ["HomeWallsA", "HomeWallsB"]),
    "wallsb": (4096, ["HomeWallsC", "HomeWallsD", "HomeWays"]),
    "over": (4096, ["HomeOverA", "HomeOverB", "HomeOverC", "HomeOverD"]),
    "bunksa": (4096, [f"HomeBunk{b:02d}" for b in range(10)]),
    "bunksb": (4096, [f"HomeBunk{b:02d}" for b in range(10, 20)]),
    "fit": (4096, ["HomeTableA", "HomeTableB", "HomePane", "HomeCounter", "HomeHooksA", "HomeHooksB", "HomeHooksC", "HomePalm", "HomeNail", "HomeLamp", "HomePlant", "HomeStall", "HomeString", "HomeLeaf", "HomeSpread", "HomeFold", "Board"]),
}
MOVE = ("HomeLeaf", "HomeSpread", "HomeFold", "Board")
CLOTH = ("curtain", "tom_ochre", "tom_moss", "tom_navy", "tom_grey", "tom_rust", "tom_sheet", "tom_runner", "tom_stripe", "tom_lino")


def eyes():
    """Where a droid's head can be: on its feet or on its climbing legs, along every aisle, leaning in over every bed, and out under the window and the wells."""
    out = [(x, y, z) for x in (-14.4, -12.6, -10.8, -9.0, -7.2, -5.4, -3.9) for z in (-6.0, -4.6, -1.9, 0.0, 1.9, 4.6, 6.0) for y in (0.35, 1.2, 1.7, 2.8)]
    out += [(x, y, z) for x in (-2.8, -1.4, 0.0, 1.4, 2.8) for z in (-6.8, -4.0, -1.4, 1.4, 4.0, 6.2) for y in (0.4, 1.5, 2.8)]
    out += [(x, y, z) for x in (3.8, 5.2, 7.0, 8.9, 10.8, 12.0) for z in (-6.2, -3.4, -1.2, 1.2, 3.4, 6.6) for y in (0.3, 1.1, 1.7, 2.8)]
    out += [(x, y, z) for x in (12.8, 14.2, 15.8, 17.0) for z in (-6.8, -4.0, 0.0, 4.0, 6.8) for y in (0.4, 1.5, 2.8)]
    out += [(P1, 1.6, 0), (P2, 1.6, 0), (P3, 1.4, 0), (STAIR[0], 3.5, 0), (-2.0, 5.0, 0.0), (1.2, 5.2, 0.3), (0, 4.6, -0.5)]
    out += [(x, y, z) for x in (6.4, 8.3, 10.2) for z in (-1.2, 1.2) for y in (-0.6, -2.5)] + [(a + u, y, b + v) for a, b in WELLS for u, v, y in ((0, 0, -0.4), (0.5, 0, 0.4), (-0.5, 0.3, -1.6), (0, -0.5, -1.2))]
    for r, (z, yaw) in enumerate(ROWS):
        for k in range(IN_ROW):
            out += [tuple(at(FIRST - k * EVERY, 0, z, yaw) @ Vector(v)) for v in ((-0.6, 0.95, 0.35), (0.5, 0.95, 0.30), (0.0, 1.30, 0.10), (-0.6, 2.0, 0.35), (0.6, 2.2, 0.30), (0.0, 0.25, 0.9))]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    draw()
    finish(out, STANDS, [n for n in STANDS if n not in MOVE], PAGES, eyes(), {"floor": 0.0, "over": 0.0, "wallsa": 0.0, "wallsb": 0.0, "fit": 1.7}, keep=CLOTH, taken=MOVE)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
