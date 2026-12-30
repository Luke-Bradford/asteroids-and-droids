"""Where the ship eats and where it gives: two bays of the hull itself, not machines stood against it.

blender --background --factory-startup --python tools/blender/maw.py -- <out.glb>
Each bay is drawn as the wall pieces are: x along the wall, y up, z out into the hall, z 0 on the line of the
wall. It fits between two hull frames, under the walkway: 6.7 wide, 7.2 high. Things go toward -z.

The Lean: four plates in the deck before the mouth that tip which way is down.
The Maw: armoured frames, each set deeper than the last, round a bore that runs back through the hull. Nothing in
it bites. Rings of magnets hold a thing in the air, and light takes it apart; what it was made of goes on into the
ship by four ports round a furnace. The Give: a chamber let into the hull with a shelf at hand height, where the
ship makes what it is asked for, and four slots of thick glass that show what it has left.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix  # noqa: E402

import shapes  # noqa: E402
from parts import FACE, grab, hatch, loft, louvres, squared, pierced, rounded, shell, soften, sunk, vent, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

WIDE, HIGH = 3.36, 7.18  # half width and top of a bay
BORE = (0.0, 2.55, 2.20)  # middle of the bore, x and y, and its radius
VEINS = ("fill_metal", "fill_copper", "fill_chips", "fill_resin")
LEAN = 28  # how far a screen lies back
SILVER = {"hull": "coat_silver"}  # heat paint, on what stands nearest the fire


def gate(half, low, high, cut, foot=0.18):
    """The ship's own opening: upright sides, the top corners cut well back, the bottom ones only a little."""
    return soften([(half - foot, low), (half, low + foot), (half, high - cut), (half - cut, high),
                   (-half + cut, high), (-half, high - cut), (-half, low + foot), (-half + foot, low)], 0.07)


def frame(p, mat, inner, outer, z0, z1, soft=0.05):
    pierced(p, mat, at(0, 0, (z0 + z1) / 2), outer, [inner], z1 - z0, soft)


def armour(p, mat, where, w, h, d=0.10, cut=0.16, fixings=True):
    """One plate of the machine's own, standing d proud of `where`, on small screws all round."""
    p.slab(mat, where @ at(0, 0, d / 2), squared(w, h, cut, 0.04), d, 0.022)
    if fixings:
        n, m = max(1, round((w - 0.12) / 0.36)), max(1, round((h - 0.12) / 0.36))
        for k in range(n + 1):
            for j in range(m + 1):
                if k in (0, n) or j in (0, m):
                    p.lathe("steel", where @ at((k / n - 0.5) * (w - 0.12), (j / m - 0.5) * (h - 0.12), d - 0.001, 0, FACE), [(0.0135, 0), (0.0135, 0.007), (0.010, 0.0095), (0, 0.0095)], 6)


def shut_out(p, holes=()):
    """The dark behind a bay, right out to its frames: no starlight comes in round the edges."""
    pierced(p, "shadow", at(0, 0, -0.38), [(4.0, 0.0), (4.0, 8.0), (-4.0, 8.0), (-4.0, 0.0)], holes, 0.10, 0)
    for s in (-1, 1):
        p.box("iron", at(s * 3.68, 4.0, 0.42), (0.60, 8.0, 1.5), 0.03)
    p.box("iron", at(0, 7.62, -0.05), (7.9, 0.80, 0.55), 0.04)


def screen(p, x, y, z, w, h):
    """A dark glass in a folded box with a lip of 20 mm, lying back. Its middle is at x, y, z."""
    q = at(x, y, z, 0, -LEAN)
    pierced(p, "iron", q @ at(0, 0, -0.040), rounded(w + 0.040, h + 0.040, 0.010, 3), [rounded(w - 0.004, h - 0.004, 0.006, 3)], 0.120, 0.002)
    p.box("shadow", q @ at(0, 0, -0.030), (w + 0.010, h + 0.010, 0.020), 0)
    p.box("screen", q @ at(0, 0, -0.008), (w, h, 0.004), 0)
    for s in (-1, 1):  # what holds the box to the desk
        for y in (-h * 0.30, h * 0.30):
            p.lathe("steel", q @ at(s * (w / 2 + 0.020), y, 0.004, 0, 0, -90 * s), [(0.0060, 0), (0.0060, 0.005), (0.0050, 0.006), (0, 0.006)], 6)


def push(p, x, y, z):
    """Where the palm plate goes. It is drawn in tools/blender/boards.py, which has letters, and mill/mill_map.gd puts it here."""
    p.box("shadow", at(x, y, z), (0.180, 0.180, 0.002), 0)


def front(p, x, y0, y1, z, half):
    """The cover down the front of a desk, which comes off when its screws are out: a sheet with the dark of its gap round it. It stands 5 mm out."""
    y, h = (y0 + y1) / 2, y1 - y0
    for s in (-1, 1):  # four strips and not one sheet: dress.py throws away a face whose middle nobody can see
        p.box("shadow", at(x + s * (half + 0.0015), y, z), (0.007, h - 0.004, 0.003), 0)
        p.box("shadow", at(x, y + s * (h / 2 + 0.0015), z), (half * 2 + 0.010, 0.007, 0.003), 0)
    p.box("hull", at(x, y, z + 0.0025), (half * 2, h, 0.005), 0.0014)  # its corners are square: rounded tighter than its rim is rolled, they fold over themselves
    n = max(2, round(h / 0.21))
    a, b = half - 0.017, h / 2 - 0.017
    for u, v in [(s * a, -b + 2 * b * k / n) for s in (-1, 1) for k in range(n + 1)] + [(0, -b), (0, b)]:
        w = at(x + u, y + v, z + 0.005, 0, FACE)
        p.lathe("iron", w, [(0.0105, 0), (0.0105, 0.0008), (0, 0.0008)], 14)
        p.lathe("steel", w, [(0.0075, 0.0008), (0.0075, 0.0070), (0.0064, 0.0081), (0, 0.0081)], 6)


def socket_well(p, x, y, z, w, foot=0.0):
    """A box of folded sheet, open below, and a conduit for each half of it down through a gland into what the desk stands on, whose top is at `foot`."""
    p.box("iron", at(x, y, z), (w, 0.260, 0.070), 0.002)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe("steel", at(x + sx * (w / 2 - 0.018), y + sy * 0.112, z + 0.035, 0, FACE), [(0.0075, 0), (0.0075, 0.007), (0.0064, 0.0081), (0, 0.0081)], 6)
        c = x + sx * w * 0.24
        top = y - 0.130
        p.pipe("steel", [(c, top + 0.010, z + 0.014), (c, top * 0.62, z + 0.014), (c, top * 0.30, z + 0.014), (c, 0.0, z + 0.014)], 0.013, 0, 14)
        g = at(c, foot, z + 0.014)
        p.lathe("steel", g, [(0.0300, 0), (0.0300, 0.0035), (0.0225, 0.0045)], 18)
        p.lathe("steel", g, [(0.0225, 0.0040), (0.0225, 0.0190), (0.0210, 0.0205), (0.0165, 0.0205)], 6)
        p.lathe("steel", g, [(0.0165, 0.0200), (0.0165, 0.0290), (0.0130, 0.0310)], 14)
        p.lathe("steel", at(c, top - 0.022, z + 0.014), [(0.013, 0), (0.0195, 0.002), (0.0195, 0.022), (0.013, 0.022)], 6)
        for t in (0.28, 0.72):  # a saddle over it, a screw each side
            p.lathe("steel", at(c, top * t, z + 0.014), [(0.0132, -0.009), (0.0155, -0.009), (0.0155, 0.009), (0.0132, 0.009)], 14)
            for s in (-1, 1):
                p.box("steel", at(c + s * 0.023, top * t, z + 0.0055), (0.020, 0.018, 0.003), 0)
                p.lathe("steel", at(c + s * 0.025, top * t, z + 0.007, 0, FACE), [(0.0055, 0), (0.0055, 0.004), (0, 0.004)], 6)


def shoulder(p, s):
    """The thick of the hull to one side of the mouth. It slopes back from waist height, and the slope is where you read the ship."""
    side = [(-2.90, 0.0), (-2.90, 1.18), (-2.45, 2.03), (-2.30, 4.30), (-1.95, 4.90), (-1.3, 4.90), (-1.3, 0.0)]
    p.slab("hull", at(s * 2.94, 0, 0, 90), soften(side, 0.06), 0.80, 0.04)
    p.box("iron", at(s * 2.94, 0.13, 2.25), (0.90, 0.26, 1.46), 0.04)
    q = at(s * 2.94, 3.15, 2.392, 0, -3.8)
    armour(p, "hull", q @ at(0, 0, -0.02), 0.62, 1.85, 0.07, 0.10)
    louvres(p, q @ at(0, -0.42, 0.05), 0.40, 0.62, 6)
    p.box("steel", q @ at(0, 0.42, 0.055), (0.34, 0.05, 0.02), 0.006)
    # Conduit on the inner side, down out of the hull and into the deck.
    for k, r in enumerate((0.060, 0.042)):
        x, z = s * 2.46, 1.98 + k * 0.17
        p.pipe("rubber" if k else "pipe", [(x, 0.0, z), (x, 3.7 + k * 0.25, z), (x + s * 0.22, 4.05 + k * 0.25, z)], r, 0.2, 14)
        for y in (0.7, 1.9, 3.1):
            p.box("iron", at(x + s * 0.03, y, z), (0.16, 0.09, r * 2 + 0.05), 0.02)


def tiles(p, w, many, long, seed, cracked=None, new=None):
    """Two courses of burnt tile on the plate `w`, x along them, its y across: 22 mm thick, two countersunk screws in each, joints that do not
    meet. `cracked` and `new`: (which along, which course) has split, and which was put in since."""
    r, deep = random.Random(seed), 0.352
    p.box("shadow", w @ at(0, 0, 0.001), (many * long + 0.03, deep * 2 + 0.02, 0.006), 0)
    for j in range(2):
        edge = [-many * long / 2 + (k * long if k in (0, many) or not j else (k - 0.5) * long) for k in range(many + 1)]
        for k in range(many):
            a, b, y = edge[k] + 0.004, edge[k + 1] - 0.004, (j - 0.5) * deep
            fresh = new == (k, j)
            q = w @ at((a + b) / 2, y, 0.013 + r.uniform(-0.0025, 0.0025) + (0.004 if fresh else 0), 0, r.uniform(-0.25, 0.25), 1.1 if fresh else r.uniform(-0.25, 0.25))
            x0, y0 = (b - a) / 2, deep / 2 - 0.004
            mat = "tile_new" if fresh else ("tile_burnt" if j == 0 and r.random() < 0.72 or r.random() < 0.18 else "tile")
            if cracked == (k, j):  # one piece has slid down on its screw, and a corner is gone
                line = [(-0.03, -y0), (0.005, -y0 * 0.62), (-0.022, -y0 * 0.25), (0.018, 0.02), (0.006, y0 * 0.45), (0.045, y0)]
                p.slab(mat, q, [(-x0, -y0), *line, (-x0 + 0.075, y0), (-x0 + 0.05, y0 - 0.035), (-x0 + 0.012, y0 - 0.055), (-x0, y0 - 0.09)], 0.022, 0.0015)
                p.slab(mat, q @ at(0.007, -0.006, 0.003, 0, 0, -1.3), [(x0 - 0.007, -y0), (x0 - 0.007, y0), *line[::-1]], 0.022, 0.0015)
            else:
                p.box(mat, q, (x0 * 2, y0 * 2, 0.022), 0.0025)
            for s in (-1, 1):  # sunk, and stopped with cement: the new one's are bare
                c = q @ at(s * min(x0 * 0.55, 0.11), 0, 0.0111, 0, FACE)
                p.lathe("shadow", c, [(0.0165, 0), (0.0165, 0.0006), (0, 0.0006)], 12)
                p.lathe("steel" if fresh else "tile_burnt", c, [(0.0125, 0.0004), (0.011, 0.003 if fresh else 0.0016), (0, 0.003 if fresh else 0.0018)], 10)


# --- the maw ---------------------------------------------------------------------------------

def maw():
    p = Piece("Maw", SILVER)
    shut_out(p, [[(BORE[0] + 2.3 * math.cos(k * math.tau / 40), BORE[1] + 2.3 * math.sin(k * math.tau / 40)) for k in range(40)]])
    whole = [(WIDE, 0.0), (WIDE, HIGH), (-WIDE, HIGH), (-WIDE, 0.0)]
    # Three frames, each deeper and tighter. The hull's own face, a dark throat-piece, and the collar the magnets sit in.
    frame(p, "hull", gate(2.52, 0.10, 5.45, 1.30), whole, 1.45, 2.00)
    frame(p, "iron", gate(2.16, 0.16, 5.02, 1.12), gate(2.85, 0.02, 5.85, 1.35), 0.86, 1.48)
    frame(p, "hull", gate(1.80, 0.28, 4.62, 0.96), gate(2.50, 0.10, 5.35, 1.20), 0.10, 0.90)
    # The face is plated: a deep lintel over the mouth, gussets across the cut corners.
    armour(p, "hull", at(0, 6.36, 2.00), 3.60, 1.22, 0.16, 0.26)
    armour(p, "iron", at(0, 6.36, 2.14), 2.30, 0.46, 0.05, 0.10, False)
    for s in (-1, 1):
        armour(p, "hull", at(s * 2.62, 6.36, 2.00), 1.36, 1.22, 0.10, 0.22)
        vent(p, at(s * 2.62, 6.36, 2.10), 0.86, 0.62, 4)
        w = at(s * 2.16, 4.98, 1.98, 0, 0, -s * 45)
        p.box("iron", w @ at(0, 0.10, 0.06), (1.55, 0.30, 0.20), 0.05)
        sunk(p, w @ at(0, 0.10, 0.16), [(k * 0.52, 0) for k in (-1, 0, 1)], 0.030)
        shoulder(p, s)
        # The two leaves of the shutter that closes it, drawn back into the hull: interlocking steps, a worn warning edge.
        step = [(2.60, 0.42), (2.60, 4.30), (1.98, 4.10), (1.98, 3.20), (2.10, 3.10), (2.10, 1.75), (1.98, 1.65), (1.98, 0.42)]
        p.slab("steel", at(0, 0, 1.17), soften([(s * a, b) for a, b in (step if s > 0 else step[::-1])], 0.03), 0.20, 0.03)
        p.slab("line", at(0, 0, 1.275), soften([(s * a, b) for a, b in (((2.13, 1.80), (2.13, 3.05), (2.17, 3.05), (2.17, 1.80)) if s > 0 else ((2.13, 1.80), (2.17, 1.80), (2.17, 3.05), (2.13, 3.05)))], 0.004), 0.012, 0)
    p.box("steel", at(0, 5.32, 1.60), (1.9, 0.10, 0.20), 0.03)
    p.box("window", at(0, 5.265, 1.60), (1.5, 0.012, 0.07), 0)  # a work lamp let into the lintel, looking down
    # The collar takes the splash. It is lined with thin tiles that are changed as they burn through; the magnets are behind them.
    for s in (-1, 1):
        tiles(p, at(s * 1.80, 2.03, 0.51, -s * 90) @ at(0, 0, 0, 0, 0, s * 90), 9, 0.355, 3 + s, cracked=(5, 1) if s < 0 else None, new=(3, 0) if s > 0 else (7, 1))
        tiles(p, at(s * 1.32, 4.14, 0.51, 0, 0, -s * 45) @ at(0, 0, 0, 0, FACE), 3, 0.36, 9 + s, new=(1, 1) if s < 0 else None)
    tiles(p, at(0, 4.62, 0.51, 0, FACE), 4, 0.36, 21, cracked=(2, 0))
    # The bore, ribbed, and at its end a furnace.
    cx, cy, r = BORE
    w = at(cx, cy, 0, 0, FACE)  # y of this frame points out into the hall
    p.lathe("shadow", w, [(r, 0.12), (r, -6.3), (r + 0.22, -6.3), (r + 0.22, 0.12), (r, 0.12)], 44)
    for z in (-0.50, -1.60, -2.70, -3.80, -4.60):
        p.lathe("iron", w, [(r + 0.02, z + 0.17), (r - 0.13, z + 0.13), (r - 0.17, z + 0.10), (r - 0.17, z - 0.10), (r - 0.13, z - 0.13), (r + 0.02, z - 0.17)], 44)
    for t in range(12):  # long plates between the ribs, scorched
        for z0, z1 in ((-0.70, -1.40), (-1.80, -2.50), (-2.90, -3.60)):
            p.box("oxide" if t % 4 == 0 else "hull", w @ at(0, 0, 0, t * 30 + 15) @ at(r - 0.02, (z0 + z1) / 2, 0), (0.06, z0 - z1, 0.96), 0.02)
    p.box("iron", at(0, 0.17, 0.35), (2.95, 0.30, 0.70), 0.02)
    p.box("steel", at(0, 0.335, -0.02), (2.70, 0.05, 0.10), 0.016)
    z = -5.05
    p.lathe("shadow", w, [(0, z - 0.46), (0.86, z - 0.46), (0.86, z - 0.54), (0, z - 0.54)], 32)
    for t in range(9):  # nine throats round an iron boss, and the fire behind them
        q = at(cx, cy, z - 0.42, 0, 0, t * 40)
        p.slab("heart", q, soften([(0.30, -0.055), (0.80, -0.19), (0.80, 0.19), (0.30, 0.055)], 0.04), 0.05, 0)
        p.slab("iron", q @ at(0, 0, 0.04, 0, 0, 20), [(0.20, -0.030), (0.86, -0.055), (0.86, 0.055), (0.20, 0.030)], 0.10, 0.02)
    p.lathe("iron", w, [(0, z - 0.24), (0.10, z - 0.25), (0.22, z - 0.31), (0.27, z - 0.40), (0.27, z - 0.46), (0, z - 0.46)], 24)
    for t in range(12):
        leaf = [(0.62, -0.20), (1.95, -0.62), (2.12, 0.0), (1.95, 0.62), (0.70, 0.34)]
        p.slab("iron" if t % 2 else "steel", at(cx, cy, z - 0.24 + (t % 2) * 0.05, 0, 0, t * 30) @ at(0, 0, 0, 0, 9), soften(leaf, 0.05), 0.05, 0.015)
    p.lathe("bronze", w, [(0.74, z - 0.18), (0.70, z - 0.08), (0.60, z - 0.08), (0.56, z - 0.20), (0.62, z - 0.32), (0.74, z - 0.30), (0.74, z - 0.18)], 36)
    for t, vein in enumerate(VEINS):
        q = at(cx, cy, z, 0, 0, 45 + t * 90) @ at(1.42, 0, 0, 0, FACE)
        p.lathe("bronze", q, [(0.20, -0.25), (0.23, 0.10), (0.36, 0.34), (0.40, 0.36), (0.40, 0.31), (0.27, 0.08), (0.24, -0.02), (0, -0.02)], 26)
        p.lathe(vein, q, [(0.25, 0.02), (0, 0.02)], 22)
    # The right shoulder is where a hand comes. The left has the other socket, and a tally the crew scratched.
    screen(p, 2.94, 1.60, 2.70, 0.54, 0.42)
    for s in (-1, 1):
        front(p, s * 2.94, 0.285, 1.105, 2.90, 0.345)
    push(p, 2.94, 0.98, 2.905)
    for s in (-1, 1):  # one to each side of the plates, so that no lead need cross it
        socket_well(p, s * 2.94, 0.62, 2.90, 0.40, 0.26)
    q0, r_ = at(-2.94, 1.605, 2.678, 0, -LEAN), random.Random(3)
    shell(p, "bone", q0, (0.58, 0.62, 0.03), 0.04, 0.010)
    for row in range(5):
        for k in range(5 if row < 4 else 2):
            q = q0 @ at(-0.21 + (k * 0.036 if k < 4 else 0.054) + (row % 2) * 0.20 + r_.uniform(-0.003, 0.003), 0.21 - row * 0.105, 0.0155, 0, 0, r_.uniform(-5, 5) if k < 4 else 64)
            p.box("shadow", q, (0.008, 0.066 if k < 4 else 0.150, 0.002), 0)
    wear_rims(p, 0.014, 0.02)
    return p.done()


def maw_ring():
    """A ring of magnets that turns in the bore about z: pale shoes, and copper wound between them. It touches nothing."""
    p = Piece("MawRing", SILVER)
    w = at(0, 0, 0, 0, FACE)
    p.lathe("iron", w, [(1.86, -0.17), (1.92, -0.10), (1.92, 0.10), (1.86, 0.17), (1.66, 0.17), (1.61, 0.12), (1.61, -0.12), (1.66, -0.17), (1.86, -0.17)], 44)
    for k in range(8):
        q = at(0, 0, 0, 0, 0, k * 45)
        p.slab("iron", q, soften([(1.68, -0.30), (1.68, 0.30), (1.44, 0.24), (1.36, 0.12), (1.36, -0.12), (1.44, -0.24)], 0.02), 0.40, 0.012)
        p.box("seam", q @ at(1.354, 0, 0), (0.008, 0.10, 0.018), 0)
        for s in (-1, 1):  # a tile on each of its faces, screwed down. One was put in lately
            face = q @ at(0, 0, s * 0.20) @ (at() if s > 0 else at(0, 0, 0, 180) @ at(0, 0, 0, 0, 0, 180))
            line = [(1.655, -0.270), (1.655, 0.270), (1.452, 0.216), (1.380, 0.108), (1.380, -0.108), (1.452, -0.216)]
            p.slab("tile_new" if k == 5 else ("tile_burnt" if k % 3 else "tile"), face @ at(0, 0, 0.010), line if s > 0 else [(a, -b) for a, b in line[::-1]], 0.020, 0.0025)
            for t in (-1, 1):
                p.lathe("steel", face @ at(1.60, t * 0.19, 0.0195, 0, FACE), [(0.015, 0), (0.013, 0.004), (0, 0.005)], 9)
        for j in range(5):  # windings
            a = math.radians(-9 + j * 4.5)
            c = q @ at(0, 0, 0, 0, 0, 22.5) @ at(1.70 * math.cos(a), 1.70 * math.sin(a), 0, 0, 0, math.degrees(a))
            p.box("copper", c, (0.34, 0.095, 0.42), 0.03)
    far = max(math.hypot(v.co.x, v.co.y) for v in p.bm.verts)
    assert far < BORE[2] - 0.19, f"the ring would touch the bore: {far:.3f}"
    wear_rims(p, 0.012, 0.01)
    return p.done()


# --- the lean --------------------------------------------------------------------------------

NEAR, FAR = 2.12, 8.40  # where the plates begin, at the sill, and where they end
EACH = (FAR - NEAR) / 4


def boot(p, w):
    """One boot, standing where somebody stepped out of it. Nobody knows whose."""
    up = w @ Matrix.Scale(1.25, 4) @ at(0, 0, 0, 0, -FACE)  # drawn in slices from the sole up: x is towards the toe
    cut = [(0.030, 0.160, 0.096), (0.045, 0.167, 0.100), (0.062, 0.166, 0.100), (0.078, 0.157, 0.098), (0.092, 0.138, 0.096), (0.104, 0.110, 0.094), (0.116, 0.080, 0.092), (0.132, 0.054, 0.090),
           (0.155, 0.034, 0.090), (0.185, 0.022, 0.094), (0.220, 0.018, 0.100), (0.260, 0.020, 0.106), (0.296, 0.026, 0.110), (0.306, 0.022, 0.104), (0.306, 0.012, 0.086), (0.270, 0.008, 0.080)]
    back = [-0.128, -0.131, -0.132, -0.131, -0.129, -0.126, -0.124, -0.122, -0.121, -0.121, -0.122, -0.124, -0.128, -0.124, -0.112, -0.108]
    loft(p, "cloth", up, [(f - k, h, h * 0.46, z, (f + k) / 2, 0) for (z, f, h), k in zip(cut, back)])
    loft(p, "shadow", up, [(0.112, 0.078, 0.034, 0.2705, -0.050, 0), (0.112, 0.078, 0.034, 0.2715, -0.050, 0)])
    loft(p, "rubber", up, [(0.300, 0.104, 0.050, 0.000, 0.016, 0), (0.312, 0.114, 0.054, 0.006, 0.016, 0), (0.312, 0.114, 0.054, 0.028, 0.016, 0), (0.300, 0.104, 0.050, 0.036, 0.016, 0)])
    loft(p, "steel", up, [(0.094, 0.108, 0.050, 0.034, 0.126, 0), (0.092, 0.108, 0.050, 0.058, 0.126, 0), (0.078, 0.102, 0.046, 0.076, 0.122, 0), (0.050, 0.080, 0.036, 0.087, 0.118, 0)])
    for x, z, tip in ((0.080, 0.122, -40), (0.046, 0.146, -58), (0.032, 0.178, -78), (0.026, 0.214, -88), (0.029, 0.250, -92)):  # its straps
        p.box("rubber", up @ at(x - 0.018, 0, z, 0, 0, 0) @ at(0, 0, 0, tip + 90), (0.050, 0.104, 0.014), 0.005)


def lean():
    """Four plates let into the deck in front of the mouth. What is heavy on them can be made to weigh a little sideways, towards the
    wall: they never move, and there is nothing on them to catch. What has crept in for a hundred years lies along the sill."""
    p, r = Piece("Lean"), random.Random(11)
    p.box("shadow", at(0, -0.02, (NEAR + FAR) / 2), (2.72, 0.05, FAR - NEAR), 0)
    plates = []
    for k in range(4):
        z = NEAR + (k + 0.5) * EACH
        # One of them never lay quite level again.
        q = at(0, 0.004, z, 0, 0.35 if k == 1 else 0, 0.5 if k == 1 else 0)
        plates.append(q)
        p.slab("iron", q @ at(0, -0.011, 0, 0, -FACE), squared(2.58, EACH - 0.035, 0.12, 0.03), 0.045, 0.010)
        for s in (-1, 1):
            w = at(s * 1.42, 0, z)
            p.slab("hull", w @ at(0, -0.02, 0, 0, -FACE), squared(0.24, EACH - 0.02, 0.04, 0.015), 0.08, 0.014)
            sunk(p, w @ at(0, 0.020, 0, 0, -FACE), [(0, a * (EACH / 2 - 0.12)) for a in (-1, 1)], 0.016)
    p.slab("hull", at(0, -0.02, FAR + 0.10, 0, -FACE), squared(3.08, 0.20, 0.04, 0.015), 0.08, 0.014)
    # Scratches, all one way, closing a little on the mouth; and dust combed into streaks with them.
    def lies(x, z, long):
        """A place on the face of whichever plate is there, so that what is on it lies as crooked as it does. None over a gap."""
        k = min(3, int((z - NEAR) / EACH))
        off = z - NEAR - (k + 0.5) * EACH
        return plates[k] @ at(x, 0.0115, off) if abs(off) + long / 2 < EACH / 2 - 0.05 else None

    for k in range(170):
        z, x, long = r.uniform(NEAR + 0.2, FAR - 0.3), r.gauss(0, 0.52), r.uniform(0.15, 1.1)
        w = lies(x, z, long) if abs(x) < 1.22 else None
        if w:
            p.box("steel", w @ at(0, 0.0014, 0, x * 7 + r.uniform(-2.5, 2.5)), (r.choice((0.0015, 0.0025, 0.004)), 0.0016, long), 0)
    for k in range(90):
        z, x, long, wide = r.uniform(NEAR + 0.2, FAR - 0.5), r.uniform(-1.2, 1.2), r.uniform(0.08, 0.34), r.uniform(0.0015, 0.0045)
        w = lies(x, z, long)
        if not w:
            continue
        p.slab("dust", w @ at(0, 0.0004, 0, x * 7 + r.uniform(-4, 4), -FACE), [(-wide, -long / 2), (wide, -long / 2), (wide * 0.1, long / 2), (-wide * 0.1, long / 2)], 0.003, 0)
    # What lies along the sill, sorted by a hundred years of creeping: dust, grit, and everything anybody ever dropped.
    for k in range(420):
        x = r.uniform(-1.28, 1.28)
        out = abs(r.gauss(0, 0.17)) * (1.1 + 0.6 * math.sin(x * 3.1 + 1))
        z, big = NEAR + 0.03 + out, 0.005 + 0.030 * r.random() ** 2.4
        w = at(x, 0.018 + big * 0.4 + max(0, 0.055 - out * 0.35) * r.random(), z, r.uniform(0, 360), r.uniform(-40, 40), r.uniform(-40, 40))
        kind = r.random()
        if kind < 0.56:
            p.box(r.choice(("rubble", "dust", "ore")), w, (big * 2, big * 1.3, big * 1.6), big * 0.3)
        elif kind < 0.78:  # a washer
            big = r.uniform(0.012, 0.030)
            p.lathe(r.choice(("steel", "bronze")), w, [(big * 0.6, -0.0015), (big * 1.2, -0.0015), (big * 1.2, 0.0015), (big * 0.6, 0.0015), (big * 0.6, -0.0015)], 12)
        elif kind < 0.94:  # a screw
            big = r.uniform(0.012, 0.030)
            p.lathe("steel", w @ at(0, 0, 0, 0, 90), [(0, -big * 1.4), (big * 0.25, -big * 1.3), (big * 0.25, big), (big * 0.6, big), (big * 0.6, big * 1.4), (0, big * 1.4)], 7)
        else:
            p.box(r.choice(("red", "line", "copper")), w, (big * 2.4, big * 0.5, big), 0.002)
    for t in range(26):  # and under them the finer stuff, drifted
        x = -1.25 + t * 0.10
        p.lathe("dust", at(x, 0.010, NEAR + r.uniform(0.02, 0.10), r.uniform(0, 90)), [(0, 0.030 + 0.03 * r.random()), (0.05, 0.022), (0.10, 0.008), (r.uniform(0.13, 0.20), 0)], 11)
    boot(p, at(0.80, 0.030, NEAR + 0.27, 72, 0, 3))
    # The lamp on its cord has hung a little towards the wall for as long as anybody remembers.
    p.pipe("iron", [(-1.95, 6.55, 1.9), (-1.95, 6.55, 4.35), (-1.95, 6.40, 4.45)], 0.045, 0.14, 12)
    p.box("iron", at(-1.95, 6.55, 2.10), (0.30, 0.30, 0.12), 0.03)
    a, b = (-1.95, 6.40, 4.45), (-1.80, 4.75, 3.50)
    p.pipe("rubber", [a, b], 0.018, 0.2, 8)
    w = at(*b, 0, math.degrees(math.atan2(a[2] - b[2], a[1] - b[1])))
    p.lathe("bone", w, [(0, 0.03), (0.06, 0.03), (0.08, -0.03), (0.18, -0.10), (0.31, -0.31), (0.30, -0.32), (0.16, -0.12), (0, -0.09)], 30)
    p.lathe("window", w, [(0.0, -0.30), (0.08, -0.275), (0.115, -0.21), (0.08, -0.135), (0, -0.125)], 20)
    wear_rims(p, 0.010, 0.012)
    return p.done()


def crumb():
    """One of the crumbs that creep across it."""
    p, r = Piece("Crumb"), random.Random(5)
    p.box("rubble", at(0, 0.4, 0, 20, 25, 10), (1.0, 0.8, 1.2), 0.22)
    return p.done()


def veil():
    """The skin of held air across the mouth, drawn by a shader of its own."""
    p = Piece("Veil")
    slot = p._slot("veil")
    mid = p.bm.verts.new((0, 2.4, 0))
    ring = [p.bm.verts.new((x, y, 0)) for x, y in gate(1.78, 0.34, 4.60, 0.95)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.bm.faces.new([mid, a, b]).material_index = slot
    return p.done()


# --- the give --------------------------------------------------------------------------------

SLOTS = (-2.86, -2.14, 2.14, 2.86)


def give():
    p = Piece("Give", {"hull": "coat_sand"})
    shut_out(p)
    whole = [(WIDE, 0.0), (WIDE, HIGH), (-WIDE, HIGH), (-WIDE, 0.0)]
    mouth = rounded(2.10, 1.80, 0.16)
    mouth = [(x, y + 1.86) for x, y in mouth]
    slot = [[(x + sx, y + 2.86) for x, y in squared(0.40, 3.30, 0.10, 0.03)] for sx in SLOTS]
    pierced(p, "hull", at(0, 0, 1.60), whole, [mouth, *slot], 0.70, 0.045)
    p.box("shadow", at(0, HIGH / 2, 0.55), (WIDE * 2, HIGH, 0.10), 0)
    # The chamber: two tighter frames, then a room with light let into its corners. Its back is a bank of field fins.
    for w, h, z0, z1, mat in ((1.86, 1.62, 1.30, 1.72, "iron"), ):
        frame(p, mat, [(x, y + 1.86) for x, y in squared(w, h, 0.38, 0.05)], [(x, y + 1.86) for x, y in squared(2.30, 2.00, 0.44, 0.05)], z0, z1, 0.04)
    p.box("slat", at(0, 1.86, 0.66), (1.95, 1.75, 0.08), 0.02)
    for k in range(13):
        p.box("iron", at(0, 1.14 + k * 0.12, 0.745), (1.74, 0.045, 0.09), 0.010)
    for s in (-1, 1):
        p.box("bone", at(s * 0.97, 1.86, 1.0), (0.08, 1.75, 0.66), 0.02)
        p.box("strip", at(s * 0.915, 1.95, 0.76), (0.014, 1.10, 0.030), 0)
    p.box("bone", at(0, 2.70, 1.0), (1.95, 0.08, 0.66), 0.02)
    # The shelf comes out of the hull to meet the hand. The dish it grows on is let into it.
    p.slab("hull", at(0, 0, 0, 90), soften([(-2.42, 0.62), (-2.42, 0.90), (-2.36, 0.95), (-0.65, 0.95), (-0.65, 0.40), (-1.95, 0.40)], 0.03), 2.30, 0.03)
    p.lathe("steel", at(0, 0.95, 1.50), [(0, 0), (0.62, 0), (0.62, 0.010), (0.58, 0.022), (0.54, 0.012), (0, 0.008)], 36)
    p.lathe("iron", at(0, 0.959, 1.50), [(0.535, 0.0), (0.0, 0.0)], 36)
    p.box("steel", at(0, 0.80, 2.428), (1.70, 0.07, 0.02), 0.008)
    # Below it, the feed: panels a hand can lift off, and hoses that go straight back in.
    for s in (-1, 1):
        hatch(p, "hull", at(s * 0.52, 0.30, 1.955), 0.94, 0.42, 0.05, 0.012, 0.020, "bar")
    # To the right, where you ask. To the left, a service hatch.
    p.slab("hull", at(1.52, 0, 0, 90), soften([(-2.02, 0.0), (-2.02, 0.22), (-2.12, 0.30), (-2.12, 1.20), (-1.92, 1.80), (-1.70, 1.90), (-1.70, 0.0)], 0.03), 0.64, 0.03)
    screen(p, 1.52, 1.47, 2.075, 0.46, 0.36)
    front(p, 1.52, 0.335, 1.160, 2.12, 0.284)
    push(p, 1.52, 1.00, 2.125)
    socket_well(p, 1.52, 0.60, 2.12, 0.54)
    armour(p, "hull", at(-1.52, 1.20, 1.95), 0.56, 1.90, 0.07, 0.10)
    louvres(p, at(-1.52, 0.75, 2.02), 0.36, 0.56, 5)
    grab(p, at(-1.52, 1.62, 2.02), 0.26, 0.05, 0.014)
    # The stores: slots of thick glass sunk in the hull, a lamp up one side of each.
    for k, (x, col) in enumerate(zip(SLOTS, ("steel", "copper", "motor", "line"))):
        pierced(p, "iron", at(x, 2.86, 1.965), squared(0.58, 3.48, 0.13, 0.03), [squared(0.36, 3.26, 0.09, 0.02)], 0.09, 0.025)
        p.box("glass", at(x, 2.86, 1.90), (0.38, 3.28, 0.02), 0)
        p.box("shadow", at(x, 2.86, 1.30), (0.50, 3.4, 0.06), 0)
        p.box("window", at(x + 0.17, 2.86, 1.42), (0.012, 3.0, 0.030), 0)
        for j in range(9):
            p.box("bone", at(x - 0.145 + (0 if j % 2 else 0.012), 1.40 + j * 0.365, 1.915), (0.030 if j % 2 else 0.054, 0.010, 0.003), 0)
        p.box(col, at(x, 1.03, 1.965), (0.44, 0.035, 0.04), 0.010)
        armour(p, "hull", at(x, 0.36, 1.95), 0.60, 0.44, 0.05, 0.08, False)
    # Overhead: the hull closes over it. A trunk of feed lines crosses behind a cut-away and is gone.
    armour(p, "hull", at(0, 6.30, 1.95), 3.70, 1.36, 0.14, 0.26)
    for s in (-1, 1):
        armour(p, "hull", at(s * 2.64, 6.30, 1.95), 1.36, 1.36, 0.09, 0.22)
        vent(p, at(s * 2.64, 6.30, 2.04), 0.90, 0.70, 4)
    pierced(p, "iron", at(0, 4.20, 1.99), squared(3.10, 1.50, 0.34, 0.05), [squared(2.74, 1.14, 0.26, 0.04)], 0.14, 0.03)
    p.box("shadow", at(0, 4.20, 1.94), (2.80, 1.2, 0.03), 0)
    for k, (mat, r) in enumerate((("pipe", 0.115), ("steel", 0.085), ("copper", 0.070), ("pipe", 0.095))):
        y = 4.60 - k * 0.27
        p.tube(mat, (-1.42, y, 2.03), (1.42, y, 2.03), r, 20)
        for x in (-0.85, 0.15, 0.95):
            p.lathe("iron", at(x + k * 0.06, y, 2.03, 0, 0, 90), [(r, -0.05), (r + 0.024, -0.04), (r + 0.024, 0.04), (r, 0.05)], 20)
    p.box("steel", at(0, 3.12, 2.06), (1.70, 0.09, 0.22), 0.03)
    p.box("window", at(0, 3.072, 2.07), (1.30, 0.010, 0.06), 0)
    wear_rims(p, 0.012, 0.015)
    return p.done()


def give_ring():
    """The ring of light a part is drawn out of. The game lifts it as the part grows, and turns it about y."""
    p = Piece("GiveRing")
    p.lathe("bone", at(), [(0.60, -0.030), (0.66, -0.040), (0.69, -0.02), (0.69, 0.02), (0.66, 0.040), (0.60, 0.030), (0.590, 0.0), (0.60, -0.030)], 44)
    p.lathe("seam", at(), [(0.591, -0.005), (0.586, 0), (0.591, 0.005)], 44)
    for k in range(6):
        p.box("iron", at(0, 0, 0, k * 60) @ at(0.645, 0, 0), (0.11, 0.095, 0.12), 0.020)
    return p.done()


def fills():
    """What stands in each slot: a column of it one metre tall, its top heaped, its foot at the origin."""
    for k, mat in enumerate(VEINS):
        r = random.Random(k)
        p = Piece(f"Fill{k}")
        p.lathe(mat, at(), [(0, 0), (0.200, 0), (0.200, 0.2), (0.200, 0.4), (0.200, 0.6), (0.200, 0.8), (0.200, 0.975), (0.15, 0.985), (0.08, 0.995), (0, 1.0)], 24)
        for v in p.bm.verts:
            if v.co.y > 0.9:
                v.co.y += r.uniform(-0.006, 0.004)
        p.done()


if __name__ == "__main__":
    start(soft=0.03, grid=0.9, near=0.5)
    for make, fine in ((maw, 0.9), (maw_ring, 0.6), (lean, 0.8), (crumb, 0.5), (give, 0.8), (give_ring, 0.5), (fills, 0.5), (veil, 9.0)):
        shapes.GRID = fine
        make()
    export(sys.argv[sys.argv.index("--") + 1])
