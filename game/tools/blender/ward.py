"""The ward: twenty-four beds in which 160 people were put to sleep, twenty-four at a time or all together, and woken; the stool beside each, the chalk
on every rail, and what was left on the last pillow. Not its walls, floor or roof.

blender --background --factory-startup --python tools/blender/ward.py -- <work.blend>
Everything that belongs to a bed is drawn round the same nought: on the deck, at the middle of its head end, against the wall. It runs from its head at
z = 0 to its foot at z = 2.05, its rail to the aisle. A stool is drawn round its own foot, its front to -z. halls/ward_set.gd puts them where they go.

NAME          Cold bed.
WHAT IT DOES  Takes 19 degrees out of somebody in half a day, holds them at 18 C for as long as is wanted, and lets the heat back in, a degree an hour.
WHERE THE COLD COMES FROM  The dark side of her hull, which is why the beds stand in a double row along it. A copper post stands up through the deck
              at the foot of each; from it copper strips run up under the pan to the head. 70 kg cooled by 19 K is 4.6 MJ. Forty millimetres of
              copper half a metre long, with 130 K across it, carries 130 W: fourteen hours, or 1.3 degrees an hour, which is just what the
              cooling blankets of a real intensive ward do (PMC2852683). At 18 C a body makes some 10 W, and that is all it then takes to hold.
              Real: deep hypothermic arrest at 18 C, for under an hour. Stretched: that it can be kept up for years.
HOW IT IS WORKED  Between post and pan is a gap with a copper tongue in it on a slide. In: cold. Drawn out by its red loop: no more cold, and
              whoever lies there warms by themselves. Nobody could wake a ward by accident, and it needs no current. All 24 are drawn out.
THE LID       A hood on hoops, quilted, foil on its inner side, that runs on the rims of the pan to the foot; each hoop has a shoe that seats on
              a copper cleat, so what is inside is cold all round. For waking it is pushed up to the head, like a pram's.
HOW IT IS BUILT  Its foot is cast in one with the deck; at the head one web of the ship's own framing, holes and all, is welded down. Nothing falls
              here, so there is a strap to each side, and every hem has a wire in it that holds to steel.
A HUNDRED YEARS LATER  Unmade as they were left. The hems still hold. Rims bare where hoods ran; copper gone brown, bright where the tongue slides.
LEAVES OUT    A glass lid. A light in it. A screen. Tubes, jars, a red cross.
THE CHALK     Whoever had just been woken sat by the next and counted their hours, so the name on each rail made the strokes on the one after
              it. See WOKEN in tools/marks.py. The first was counted by the nurse, the last by the Sitter, that stopped at thirteen.
THE LAST PILLOW  The stub of chalk all the strokes were made with, pinned to the pillow in a scrap of blanket. It went from hand to hand down
              the ward. The last one woke with nobody left to count for, wrote her own name with it, and gave it to the one who had counted hers.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import drape  # noqa: E402
import fit  # noqa: E402
import shapes  # noqa: E402
from fit import Raw, mark  # noqa: E402
from pages import lay_out  # noqa: E402
from parts import FACE, curve, loft, pierced, rounded, skin, soften  # noqa: E402
from seen import only_seen, round_about  # noqa: E402
from shapes import aim, at, start  # noqa: E402

BEDS = 24
WIDE, LONG = 0.94, 2.05
PAN, PAD = 0.500, 0.556  # how high the pan's floor and the top of the pad lie
RIM = 0.538  # the rails the hood runs on
SLATE = at(0, 0.745, 2.050, 0, -14)  # the middle of the slate on its rail, facing the aisle and a little up
PILLOW = (0.0, 0.545)  # the middle of it, x and z
COVERS, BEDDINGS = ("WardCover", "WardCoverOut"), ("BedStripped", "BedMade", "BedThrown", "BedChild", "BedLast")
STOOLS = ("WardStool", "WardStoolWorn", "WardStoolBare")
PAGES = {
    "hard": (2048, ["WardBed", *STOOLS, "FoilBoat", "LastChalk", *(f"Chalk{k:02d}" for k in range(1, BEDS + 1))]),
    "cloth": (4096, [*COVERS, *BEDDINGS]),
}
FOLDS = "cloth"
FINE = 3  # how many times as fine the cloth is that its creases are taken from


def plate(p, mat, where, size, corner, soft):
    """parts.shell with fewer points round its corners."""
    p.slab(mat, where, rounded(size[0], size[1], corner, 3), size[2], soft)


def bolt(p, where, r=0.007, mat="steel"):
    """One plain bolt head standing along y. There are many."""
    p.lathe(mat, where, [(r * 1.5, 0), (r * 1.5, r * 0.18), (0, r * 0.18)], 7)
    p.lathe(mat, where, [(r, r * 0.18), (r * 0.94, r * 0.95), (0, r * 0.95)], 6)


# --- the frame -------------------------------------------------------------------------------------

def bed():
    p = Raw("WardBed")
    # Its foot, cast in one with the deck: it spreads as it goes down, and a bead runs round it where it was made fast.
    z = 1.79
    foot = [(0.66, 0.40, 0.10, 0.004), (0.57, 0.34, 0.09, 0.018), (0.40, 0.25, 0.075, 0.034), (0.29, 0.20, 0.060, 0.080), (0.235, 0.175, 0.050, 0.150), (0.220, 0.165, 0.045, 0.262)]
    loft(p, "ward_web", at(0, 0, z, 0, -90), foot, n=3)
    ring = rounded(0.655, 0.395, 0.10, 4)
    skin(p, "ward_web", [[at(0, 0, z) @ Vector((x * (1 + r), y, zz * (1 + r * 1.6))) for r, y in ((-0.012, 0.0055), (0.002, 0.0060), (0.016, 0.0035), (0.026, -0.001))] for x, zz in ring], loop=True)
    for x in (-0.075, 0.075):  # webs that stiffen it
        pierced(p, "ward_web", at(x, 0, z + 0.075, 90), [(-0.13, 0.012), (0, 0.030), (0, 0.235), (-0.020, 0.235)], [], 0.014, 0.003)
    # The post comes up through it, copper; round its neck, what keeps the wet of the room off it, and a clamp.
    p.box("ward_copper", at(0, 0.292, z), (0.176, 0.074, 0.126), 0.006)
    loft(p, "sit_knit", at(0, 0, z, 0, -90), [(0.200, 0.148, 0.030, 0.258), (0.212, 0.160, 0.034, 0.266), (0.212, 0.160, 0.034, 0.288), (0.198, 0.146, 0.030, 0.298)], n=2)
    for s in (-1, 1):
        bolt(p, at(s * 0.107, 0.277, z, 0, 0, -90 * s), 0.0085)
    mark(p, at(0, 0.196, z + 0.0885, 0, -2), "post", 0.030)
    mark(p, at(0.14, 0.055, z + 0.115, 0, -58), "cast1", 0.20)
    # Under the pan, the block the cold went up into; between the two, a gap, and the tongue that filled it drawn out toward whoever stands there.
    p.box("ward_copper", at(0, 0.391, z), (0.176, 0.050, 0.150), 0.005)
    for x in (-0.115, 0.115):
        p.box("ward_web", at(x, 0.348, z), (0.022, 0.150, 0.110), 0.004)  # what holds the pan up where the copper does not touch
        bolt(p, at(x + math.copysign(0.011, x), 0.395, z, 0, 0, -90 * math.copysign(1, x)), 0.008)
    p.box("ward_copper", at(0, 0.3475, z + 0.180), (0.150, 0.030, 0.150), 0.004)
    for x in (-0.089, 0.089):
        p.box("steel", at(x, 0.3475, z + 0.115), (0.012, 0.020, 0.310), 0.003)
        p.box("steel", at(x, 0.3475, z + 0.273), (0.020, 0.032, 0.010), 0.002)
    p.box("steel", at(0, 0.3475, z + 0.258), (0.176, 0.026, 0.008), 0.002)
    p.pipe("tag_red", [(-0.048, 0.3475, z + 0.262), (-0.044, 0.330, z + 0.318), (0.044, 0.330, z + 0.318), (0.048, 0.3475, z + 0.262)], 0.0075, 0.024, 7)
    # The pan: one pressing, its rims rolled over a tube each side, stiff with three ribs across underneath.
    w, t = WIDE / 2, 0.003
    line = [(-w + 0.012, RIM - 0.004), (-w + 0.022, RIM - 0.016), (-w + 0.030, PAN + 0.010), (-w + 0.052, PAN), (-0.16, PAN - 0.004), (0.16, PAN - 0.004), (w - 0.052, PAN), (w - 0.030, PAN + 0.010), (w - 0.022, RIM - 0.016), (w - 0.012, RIM - 0.004)]
    outer = [(-w + 0.010, RIM - 0.020), (-w + 0.018, PAN + 0.004), (-w + 0.046, PAN - 0.012), (-0.16, PAN - 0.016), (0.16, PAN - 0.016), (w - 0.046, PAN - 0.012), (w - 0.018, PAN + 0.004), (w - 0.010, RIM - 0.020)]
    skin(p, "ward_pan", [[Vector((x, y, zz)) for x, y in line + outer[::-1]] for zz in (0.045, 0.7, 1.35, LONG - 0.045)])
    for s in (-1, 1):
        p.pipe("steel", [(s * (w - 0.008), RIM, 0.025), (s * (w - 0.008), RIM, LONG - 0.030)], 0.0105, 0.01, 7)
        for k in range(8):  # where a hoop's shoe sat
            p.box("ward_copper", at(s * (w - 0.004), RIM - 0.019, 0.17 + k * 0.245), (0.012, 0.022, 0.050), 0.002)
    for zz, tall in ((0.045, 0.070), (LONG - 0.045, 0.084)):
        side = 1 if zz > 1 else -1
        plate(p, "ward_pan", at(0, RIM - tall / 2 + 0.004, zz + side * 0.006), (WIDE - 0.022, tall, 0.012), 0.022, 0.004)
        for x in (-0.40, 0.40):
            bolt(p, at(x, RIM - tall / 2 + 0.004, zz + side * 0.012, 0 if side > 0 else 180) @ at(0, 0, 0, 0, FACE), 0.0060)
    for zz in (0.50, 0.98, 1.46):
        loft(p, "ward_pan", at(-w + 0.05, PAN - 0.030, zz, 90), [(0.050, 0.034, 0.010, 0), (0.050, 0.034, 0.010, WIDE - 0.10)], n=1)
    # The copper that took the cold on, from the post to the head, let out to nothing on the way.
    for x, long in ((-0.13, 1.62), (0.0, 1.70), (0.13, 1.62)):
        p.box("ward_copper", at(x, PAN - 0.050, z + 0.05 - long / 2), (0.084, 0.007, long), 0.002)
        for zz in (0.50, 0.98, 1.46):
            bolt(p, at(x, PAN - 0.053, zz, 0, 180), 0.0065)
    p.box("ward_copper", at(0, PAN - 0.052, z), (0.35, 0.034, 0.150), 0.004)
    # At the head: a web out of the same shop as her frames.
    edge = [(-0.43, 0), (0.43, 0), (0.43, 0.030), (0.335, 0.15), (0.335, 0.34), (0.43, 0.470), (-0.43, 0.470), (-0.335, 0.34), (-0.335, 0.15), (-0.43, 0.030)]
    holes = [[(a + x, b + 0.245) for a, b in rounded(0.135, 0.235, 0.062, 4)] for x in (-0.205, 0.0, 0.205)]
    pierced(p, "ward_web", at(0, 0, 0.16), soften(edge, [0.004, 0.004, 0.01, 0.08, 0.08, 0.01, 0.01, 0.08, 0.08, 0.01], 3), holes, 0.014, 0.003)
    for y, wide in ((0.006, 0.90), (0.466, 0.86)):
        p.box("ward_web", at(0, y, 0.16), (wide, 0.012, 0.085), 0.003)
    for s in (-1, 1):
        p.pipe("ward_web", [(-0.42, 0.013, 0.16 + s * 0.010), (0.42, 0.013, 0.16 + s * 0.010)], 0.006, 0.01, 5)
    # The rail at its foot, and the slate on it.
    x = 0.415
    p.pipe("steel", [(-x, 0.452, LONG - 0.012), (-x, 0.872, LONG - 0.012), (x, 0.872, LONG - 0.012), (x, 0.452, LONG - 0.012)], 0.0135, 0.075, 9)
    for s in (-1, 1):
        p.box("ward_web", at(s * x, 0.487, LONG - 0.020), (0.044, 0.052, 0.040), 0.005)
        bolt(p, at(s * x, 0.487, LONG) @ at(0, 0, 0, 0, FACE), 0.0060)
        q = SLATE @ at(s * 0.382, 0.0, -0.014)
        p.box("steel", q, (0.030, 0.050, 0.018), 0.003)
    plate(p, "ward_slate", SLATE @ at(0, 0, -0.004), (0.800, 0.200, 0.008), 0.016, 0.0025)
    loft(p, "alu", SLATE @ at(-0.402, -0.103, 0.004, 90), [(0.026, 0.006, 0.002, 0), (0.026, 0.006, 0.002, 0.804)], n=1)  # where the chalk lay
    p.box("alu", SLATE @ at(0, -0.099, 0.0165), (0.804, 0.010, 0.002), 0.0005)
    for s in (-1, 1):
        bolt(p, SLATE @ at(s * 0.386, 0.080, 0) @ at(0, 0, 0, 0, FACE), 0.0044)
    mark(p, at(0.335, RIM - 0.036, LONG - 0.0325), "cold", 0.066)
    # A strap to each side, wound up on its keeper.
    for s in (-1, 1):
        q = at(s * (w - 0.016), 0.452, 1.06, 90 * s)
        for a in (-1, 1):
            p.box("binding", q @ at(a * 0.002, -0.004 + a * 0.012, 0.020 + a * 0.003), (0.050, 0.070 - a * 0.012, 0.018), 0.007)
        p.box("steel", q @ at(0, 0.030, 0.026), (0.062, 0.010, 0.012), 0.003)
        p.box("steel", q @ at(0, -0.050, 0.024), (0.058, 0.030, 0.007), 0.003)
        p.box("ward_pan", q @ at(0, 0.036, 0.006), (0.070, 0.026, 0.034), 0.004)
    return p


# --- cloth, that is laid over things and not let fall --------------------------------------------------

def grid(put, n, m):
    """Rows of points: `put(u, v)` for every u across, from its right to its left so that it faces up, and v along; 0 to 1."""
    return np.array([[tuple(put(1 - i / (m - 1), j / (n - 1))) for i in range(m)] for j in range(n)])


def wave(x, z, seed):
    return noise.noise(Vector((x, z, seed * 7.31)))


def turned(t, over=0.05, down=0.07):
    """A cloth that goes along something flat and over both of its ends: how far along it is, 0 to 1, and how far down, for t from 0 to 1. The turn
    is where the threads are closest."""
    e = over * 2
    s = min(t, 1 - t)
    if s < over:
        a = s / over * math.pi / 2
        q, d = (1 - math.cos(a)) * 0.022, (1 - math.sin(a)) * down
    else:
        q, d = 0.022 + (s - over) / (1 - e) * (1 - 0.044), 0.0
    return (q if t < 0.5 else 1 - q), d


def hollow(x, z, small=0.0):
    """How deep somebody lay, there: head, shoulders, hips, heels."""
    k, d = 1.0 - 0.38 * small, 0.0
    for zz, wide, long, deep in ((0.62, 0.17, 0.12, 0.004), (0.88, 0.22, 0.17, 0.011), (1.20, 0.19, 0.20, 0.014), (1.58, 0.13, 0.26, 0.005), (1.86, 0.11, 0.09, 0.006)):
        d += deep * math.exp(-((x / (wide * k)) ** 2 + ((z - (0.42 + (zz - 0.42) * k)) / (long * k)) ** 2))
    return d


def lies(seed, sheet, small, lain):
    """How high the top of a pad is, away from its edges: stitched in rows across; or with a sheet over it, drawn into folds toward wherever weight had been."""
    def high(x, z):
        y = PAD - lain * hollow(x, z, small)
        if sheet:
            far, turn = math.hypot(x / 0.9, z - 1.15), math.atan2(z - 1.15, x)
            y += lain * 0.0042 * max(0.0, 0.25 + noise.noise(Vector((math.cos(turn) * 4.6, math.sin(turn) * 4.6, seed + far * 0.8)))) * min(1, far * 2.4)
            return y + 0.0022 * wave(x * 5, z * 4, seed)
        return y - 0.0065 * abs(math.cos(math.pi * z / 0.155)) ** 7 + 0.0015 * wave(x * 6, z * 6, seed)
    return high


def pad(seed, sheet, small=0.0, lain=1.0, fine=False):
    """What one lay on, or the sheet over it, and round its edges."""
    x0, x1, z0, z1 = -0.425, 0.425, 0.085, 1.955
    high = lies(seed, sheet, small, lain)

    def put(u, v):
        a, da = turned(u, 0.19)  # two threads of the game's to each turn, or it is a sharp edge there
        b, db = turned(v, 0.09)
        x, z = x0 + (x1 - x0) * a, z0 + (z1 - z0) * b
        flat = 1 - min(1, max(da, db) / 0.02)
        y = PAD - max(da, db) + flat * (high(x, z) - PAD)
        if sheet and fine:  # it lay folded in a store for years, in half and in half and in six: up along one line, down along the next
            for k, off in enumerate((x + 0.012, x - 0.205, x + 0.228, z - 0.41, z - 0.72, z - 1.03, z - 1.345, z - 1.655)):
                y += (0.0016 if k in (0, 3, 5, 7) else -0.0012) * max(0.0, 1 - abs(off + 0.004 * wave(x * 3, z * 3, k)) / 0.011) * (0.55 + 0.9 * wave(x * 4, z * 4, k + 20))
        return x, y, z
    return put


def pillow(seed, dent=1.0, on=lambda x, z: PAD):
    """Its top and sides, down to what it lies on: fat in the middle, pinched toward its corners, and the hollow of a head."""
    cx, cz = PILLOW

    def put(u, v):
        a, b = u * 2 - 1, v * 2 - 1
        s = lambda q: math.sin(q * math.pi / 2)
        x, z = 0.262 * s(a), 0.172 * s(b)
        fat = max(0.0, (1 - s(a) ** 6) * (1 - s(b) ** 4)) ** 0.5
        x *= 1 - 0.05 * (1 - abs(b)) * abs(a)
        y = 0.104 * fat - dent * 0.040 * math.exp(-((x + 0.01) / 0.105) ** 2 - ((z - 0.015) / 0.090) ** 2)
        turn, far = math.atan2(z, x), math.hypot(x, z * 1.4)
        y += fat * dent * 0.0085 * noise.noise(Vector((math.cos(turn) * 3.4, math.sin(turn) * 3.4, seed * 3.1 + far * 2))) * min(1, far / 0.09)
        y += fat * 0.003 * wave(x * 16, z * 16, seed)
        t = math.radians(3.5 * math.sin(seed * 12.9))
        x, z = cx + x * math.cos(t) + z * math.sin(t), cz + z * math.cos(t) - x * math.sin(t)
        foot = max(0.0, 1 - fat * 3)  # its edge comes down to what it lies on, wherever that is
        return x, (PAD - 0.006 + y) * (1 - foot) + (on(x, z) - 0.0025) * foot, z
    return put


def laid(p, fine, put, n, m, cloth, wide, high, seed, much=0.0014, **more):
    """A cloth that says itself where it lies: coarse for the game, or as fine as bake.py wants it."""
    if fine:
        rows = drape.creased(grid(put, (n - 1) * 8 + 1, (m - 1) * 8 + 1), wide, high, seed, much)
    else:
        rows = grid(put, n, m)
    return drape.sheet(p, rows, wide, high, cloth, **more)


def fallen(p, fine, got, wide, high, cloth, stripes, seed):
    """A blanket that did fall."""
    rows = drape.creased(drape.finer(got, FINE), wide, high, seed) if fine else drape.finer(got, 2)
    step = 1 if fine else 4
    top, _, _ = drape.sheet(p, rows, wide, high, cloth, step, False, 0.0045, stripes, None if fine else "wool_dark")
    # Of its other side, only where one could look under it.
    lifted = lambda c, n: UNDER[0].ray_cast(drape.PUT @ Vector(c), (drape.PUT @ Vector(n)).normalized(), 0.030)[0] is None
    under, _, _ = drape.sheet(p, rows, wide, high, cloth, step, True, -0.0025, stripes, None if fine else "wool_dark", keep=None if fine else lifted)
    drape.bound(p, top, under, "wool_dark")


def folded(p, x, y, z, w, d, layers, seed, cloth="wool_grey", yaw=0.0):
    """A blanket somebody folded: each layer runs into the next at alternate sides, and the whole of it is a little out of square."""
    q, h = random.Random(seed), 0.0125
    put = at(x, y, z, yaw)
    for k in range(layers):
        a, b, turn, lift = q.uniform(-0.006, 0.006), q.uniform(-0.005, 0.005), q.uniform(-1.2, 1.2), h * k
        side = [(-w / 2 + a, 0.0), (w / 2 + a - 0.006, 0.0005), (w / 2 + a, h * 0.5), (w / 2 + a - 0.006, h * 0.97), (-w / 2 + a, h * 0.97), (-w / 2 + a - 0.005, h * 0.5)]
        n = 6
        rows = [[put @ at(0, lift, b, turn) @ Vector((u * (1 - 0.006 * (t in (0, n))), v + 0.0016 * wave(u * 7, t * 0.9, seed + k), (t / n - 0.5) * d)) for u, v in side] for t in range(n + 1)]
        skin(p, cloth, rows, smooth=True)


# --- the beds as they were left --------------------------------------------------------------------------

# Wide, long, and how far down the bed its top edge lay. The child's was made for a child.
BLANKETS = {"BedThrown": (1.36, 1.54, 0.42), "BedChild": (1.18, 1.36, 0.50)}
STRIPES = ((0.10, 0.145, "wool_dark"), (0.165, 0.180, "wool_dark"))
THREAD = 0.030
THROWN, UNDER = {}, []


def throw(obs):
    """Let two blankets fall as two people threw them off: one toward the foot, one aside from a corner."""
    p = Raw("lain on")
    laid(p, False, pad(3, True), 30, 16, "ward_sheet", 0.85, 1.87, 1)
    p.box("ward_sheet", at(0, 0.49, 1.02), (0.84, 0.10, 1.86), 0)
    cx, cz = PILLOW
    p.box("ward_sheet", at(cx, PAD + 0.03, cz), (0.48, 0.07, 0.30), 0.02)
    f = Raw("floor")
    f.box("ward_web", at(0, -0.05, 1), (5, 0.1, 6), 0)
    deck, lain = f.done(), p.done()
    body = drape.solid([obs["WardBed"], obs["WardCover"], lain], "body", voxel=0.014, faces=16000, fat=0.010)
    near = drape.tree(body)
    for name, (wide, high, z0) in BLANKETS.items():
        n, m = round(high / THREAD) + 1, round(wide / THREAD) + 1
        side = lambda i: (0.5 - i / (m - 1)) * wide
        spots = [[Vector((side(i) + 0.02, PAD + 0.075, z0 + j / (n - 1) * high)) for i in range(m)] for j in range(n)]
        if name == "BedThrown":  # up by its top edge, over, and down toward the foot, further on one side than the other
            held = {(0, i): 1.0 for i in range(m)}
            top = lambda put: {(0, i): put(side(i)) for i in range(m)}
            moves = [(18, top(lambda x: (x * 0.94 + 0.02, 1.02, 0.70))), (42, top(lambda x: (x * 0.90 + 0.05, 1.08, 1.15 + x * 0.10))), (66, top(lambda x: (x * 0.86 + 0.09, 0.78 - max(0, abs(x) - 0.36) * 0.4, 1.48 + x * 0.22 + 0.03 * math.sin(x * 9))))]
        else:  # by one corner, right over to the far side: whoever it was got out where the stool was not
            held = {(j, m - 1 - i): 1.0 for j in range(3) for i in range(3)}
            corner = lambda x, y, z: {(j, m - 1 - i): (x + i * THREAD * 0.8, y, z + j * THREAD * 0.8) for j in range(3) for i in range(3)}
            # Its foot stayed where it was: that hem still had hold of the pan.
            foot = {(n - 1, i): (spots[n - 1][i].x, PAD + 0.016 - 0.9 * max(0.0, abs(spots[n - 1][i].x) - 0.43), z0 + high - 0.01) for i in range(m)}
            held |= {k: 1.0 for k in foot}
            moves = [(20, corner(-0.30, 0.98, 0.72)), (48, corner(0.02, 1.00, 1.10)), (74, corner(0.24, 0.72, 1.38))]
        got = drape.fall(name, spots, [body, deck], held, [(f, to | foot) for f, to in moves] if name == "BedChild" else moves, 140, stiff=2.0, firm=25, rub=40)
        THROWN[name] = drape.clear_of(drape.smoothed(got, 2), near, 0.003, 2)
    UNDER.append(near)
    for ob in (body, deck, lain):
        bpy.data.objects.remove(ob)


def bedding(name, fine=False):
    p = Raw(name + ("High" if fine else ""))
    seed = BEDDINGS.index(name) + 1
    sheet, small, lain = name != "BedStripped", float(name == "BedChild"), float(name != "BedMade")
    laid(p, fine, pad(seed, sheet, small, lain, fine), 38 if not sheet else 24, 12, "ward_sheet" if sheet else "ward_tick", 0.95, 1.97, seed, 0.0017 if sheet else 0.0006)
    if name != "BedStripped":
        laid(p, fine, pillow(seed, {"BedMade": 0.12, "BedLast": 1.15}.get(name, 0.9), lies(seed, sheet, small, lain)), 10, 13, "ward_sheet", 0.56, 0.40, seed + 9, 0.0018)
    if name == "BedStripped":
        # Folded square, and put at the foot, with the pillow on it out of its case.
        folded(p, 0.02, PAD - 0.004, 1.62, 0.52, 0.40, 6, 4, yaw=3)
        low = pillow(8, 0.25)
        put = at(0.03, PAD + 0.070, 1.60, 6) @ at(-PILLOW[0], -PAD, -PILLOW[1])
        laid(p, fine, lambda u, v: put @ Vector(low(u, v)), 10, 13, "ward_tick", 0.56, 0.40, 17, 0.0010)
    elif name == "BedMade":
        made(p, fine)
    elif name in THROWN:
        fallen(p, fine, THROWN[name], *BLANKETS[name][:2], "wool_grey", STRIPES, seed)
    return p


def made(p, fine):
    """Made again by somebody who had been taught how: smooth, tucked in under the pad, its top turned down over itself by a hand's breadth."""
    x0, x1, z0, z1 = -0.436, 0.436, 0.80, 1.968

    def over(lift, za, zb, down):
        def put(u, v):
            a, da = turned(u, 0.12, down)
            x, z = x0 + (x1 - x0) * a, za + (zb - za) * v
            end = max(0.0, (z - (z1 - 0.03)) / 0.03)
            y = PAD + lift - da - end ** 2 * 0.05 * (zb == z1)
            flat = 1 - min(1, da / 0.02)
            y += flat * (0.0035 * wave(x * 3.1, z * 2.3, 4) + 0.0018 * max(0, 1 - abs(noise.noise(Vector((x * 2.2 + z * 3.1, z * 1.3, 2)))) * 7) * (1 - v))
            return x * (1 + lift * 0.4), y, z
        return put
    laid(p, fine, over(0.0085, z0, z1, 0.062), 22, 15, "wool_grey", 1.0, 1.17, 6, 0.0012)
    laid(p, fine, over(0.0165, z0 - 0.012, z0 + 0.20, 0.060), 6, 15, "wool_grey", 1.0, 0.21, 7, 0.0012, stripes=((0.05, 0.10, "wool_dark"),))
    # The fold itself, and the cut edge of what was turned down.
    for za, y0, y1, bulge in ((z0 - 0.012, 0.0085, 0.0165, -0.006), (z0 + 0.20, 0.0085, 0.0165, 0.001)):
        a, b = over(y0, z0, z1, 0.062), over(y1, z0 - 0.012, z0 + 0.20, 0.060)
        v = 0.0 if bulge < 0 else 1.0

        def put(u, t):
            q0, q1 = Vector(a(u, 0.0 if v == 0 else (za - z0) / (z1 - z0))), Vector(b(u, v))
            q = q0.lerp(q1, t)
            return q.x, q.y, q.z + bulge * math.sin(t * math.pi)
        laid(p, fine, put, 4 if bulge < 0 else 2, 15, "wool_grey", 1.0, 0.016, 8, 0.0, turned=bulge > 0)


# --- the hood ---------------------------------------------------------------------------------------------

HOOPS = 8


def cover(name, fine=False):
    """Hoops on the pan's rims with quilted cloth between them, foil inside. Pushed up to the head it is a pack of deep folds."""
    out = name == "WardCoverOut"
    p, q = Raw(name + ("High" if fine else "")), random.Random(5 if out else 3)
    if out:
        stand_ = [0.050, 0.098, 0.150, 0.262, 0.345, 0.480, 0.565, 0.735]
        lean = [0, 1, 3, 5, 4, 7, 5, 3]
    else:
        stand_ = [0.050 + k * 0.040 for k in range(HOOPS)]
        lean = [0, 0.6, 1.8, 2.5, 4.0, 5.2, 7.5, 9.0]
    lean = [a + q.uniform(-0.6, 0.6) for a in lean]
    high, w = 0.420, WIDE / 2 - 0.010

    def hoop(k, turn, push=0.0):
        """A place on the way from hoop k (3.5: half way to the next), `turn` round it from 0 to 1, `push` metres out from it."""
        i = min(int(k), HOOPS - 2)
        t = k - i
        z, a = stand_[i] * (1 - t) + stand_[i + 1] * t, math.radians(lean[i] * (1 - t) + lean[i + 1] * t)
        # It stands up straight off the rim for a hand's breadth before it goes over.
        c, s = math.cos(math.pi * (1 - turn)), math.sin(math.pi * turn)
        x, y = math.copysign(abs(c) ** 0.62, c) * w, s ** 0.80 * high
        n = Vector((x / w ** 2, y / high ** 2, 0)).normalized()
        x, y = x + n.x * push, y + n.y * push * (1 if y > 0.01 else 0)
        return Vector((x, RIM + 0.012 + y * math.cos(a), z + y * math.sin(a)))

    # The cloth goes out and round between two hoops, and sags where they are far apart.
    n, m = (HOOPS - 1) * 4 + 1, 18

    def outside(inner):
        def put(u, v):
            k = v * (HOOPS - 1)
            t = k - int(k) if k < HOOPS - 1 else 0.0
            i = min(int(k), HOOPS - 2)
            gap = stand_[i + 1] - stand_[i]
            belly = math.sin(math.pi * t) ** 0.8
            slack = max(0.0, 0.034 - gap * 0.10)
            push = 0.007 + belly * slack * (1 + 0.35 * wave(u * 5, i * 3.7, 2))
            push -= belly * max(0.0, gap - 0.06) * 0.30 * math.sin(math.pi * u) * (1 + 0.5 * wave(u * 4, i * 1.9, 6))
            push += 0.004 * wave(u * 11, k * 2.1, 3) * belly
            quilt = abs(math.sin(math.pi * u * 9)) ** 0.35
            push -= (1 - quilt) * 0.006 * belly
            return hoop(k, u, push - (0.010 if inner else 0.0))
        return put
    wide, long = 1.55, 0.95 if out else 0.62
    laid(p, fine, outside(False), n, m, "ward_cover", wide, long, 3, 0.0013)
    if not fine:
        laid(p, False, outside(True), (HOOPS - 1) * 2 + 1, 11, "ward_lining", wide, long, 4, turned=True)
    else:
        laid(p, True, outside(True), (HOOPS - 1) * 2 + 1, 11, "ward_lining", wide, long, 4, 0.0009, turned=True)
    # Its back, a flat quilt laced to the first hoop.
    middle = Vector((0, RIM + 0.15, stand_[0] - 0.012))
    back = lambda inner: lambda u, v: hoop(0, u, 0.004).lerp(middle + Vector(((u - 0.5) * 0.10, -0.14, 0)), v) + Vector((0, 0, (0.010 if inner else 0.0) - 0.010 * math.sin(math.pi * v)))
    laid(p, fine, back(False), 5, 13, "ward_cover", wide, 0.4, 5, 0.0010, turned=True)
    laid(p, fine, back(True), 5, 13, "ward_lining", wide, 0.4, 6, 0.0010)
    # The hoops themselves, inside but for the first and the last, and their shoes on the rim.
    for k in range(HOOPS):
        last = k == HOOPS - 1
        r, sides, bits = (0.0100, 7, 24) if last else (0.0055, 3, 9)
        line = [hoop(k, t / bits, 0.006 if last else -0.006) for t in range(bits + 1)]
        rings = []
        for t, c in enumerate(line):
            way = (line[min(t + 1, bits)] - line[max(t - 1, 0)]).normalized()
            a = way.cross(Vector((0, 0, 1))).normalized()
            b = way.cross(a)
            rings.append([c + (a * math.cos(s * math.tau / sides) + b * math.sin(s * math.tau / sides)) * r for s in range(sides)])
        skin(p, "ward_pan" if last else "alu", rings, smooth=True)
        for s in (-1, 1):
            foot = hoop(k, 0.0 if s < 0 else 1.0)
            p.box("ward_copper" if last else "alu", at(foot.x, RIM + 0.004, foot.z), (0.030, 0.034, 0.026 if last else 0.018), 0.004)
    # Two loops of webbing to push it by; red, for hands.
    for s in (-0.17, 0.17):
        a = hoop(HOOPS - 1, 0.5 + s, 0.006)
        q = at(a.x, a.y, a.z, 0, 0, -s * 150)
        line = curve([Vector((0, y, z)) for y, z in ((0.0112, -0.006), (0.0116, 0.003), (0.0080, 0.018), (0.0085, 0.044), (0.0030, 0.066), (-0.0090, 0.075), (-0.0200, 0.066), (-0.0190, 0.042), (-0.0125, 0.016), (-0.0116, 0.0), (-0.0100, -0.007))], 0.010)
        skin(p, "ward_loop", [[q @ (c + Vector((x * 0.015, y * 0.0009, 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in line], smooth=False)
    return p


# --- the stool ------------------------------------------------------------------------------------------------

def stool(name):
    """One post on a wide foot that grips the deck, a bar to hook one's toes under, and a seat. Somebody sat on each for eighteen hours."""
    p, worn, bare = Raw(name), name == "WardStoolWorn", name == "WardStoolBare"
    p.lathe("ward_web", at(), [(0.176, 0.0), (0.178, 0.006), (0.168, 0.015), (0.110, 0.022), (0.052, 0.040), (0.034, 0.075), (0.028, 0.110), (0.027, 0.118), (0, 0.118)], 20)
    p.lathe("rubber", at(), [(0, 0.001), (0.180, 0.0), (0.186, 0.002), (0.186, 0.008), (0.176, 0.012), (0, 0.010)], 20)
    for y0, y1 in ((0.100, 0.237), (0.269, 0.385)):
        p.tube("steel", (0, y0, 0), (0, y1, 0), 0.0215, 9)
    p.lathe("ward_web", at(), [(0, 0.236), (0.030, 0.238), (0.030, 0.268), (0, 0.270)], 12)
    # The toe bar goes half way round, in front.
    r, ring = 0.128, [math.radians(a) for a in range(-78, 79, 13)]
    p.pipe("steel", [(0.026, 0.253, -0.006), (r * 0.98, 0.200, -r * 0.10), *[(r * math.sin(a), 0.196, -r * math.cos(a)) for a in ring[::-1]], (-r * 0.98, 0.200, -r * 0.10), (-0.026, 0.253, -0.006)], 0.0085, 0.012, 7)
    p.lathe("steel", at(), [(0, 0.370), (0.0215, 0.372), (0.060, 0.378), (0.150, 0.394), (0.168, 0.398), (0.171, 0.404), (0.168, 0.410), (0.150, 0.406 if not bare else 0.401), (0.0, 0.402 if not bare else 0.394)], 24)
    knob = at(0.0, 0.388, 0.0, 0) @ at(0.120, -0.004, -0.045, 20)
    p.pipe("steel", [knob @ Vector(q) for q in ((-0.03, 0.0, 0), (0.030, -0.004, 0), (0.062, -0.012, 0))], 0.005, 0.01, 6)
    p.lathe("tag_red", knob @ at(0.066, -0.013, 0, 0, 0, -100), [(0, -0.012), (0.008, -0.010), (0.010, 0.0), (0.008, 0.010), (0, 0.012)], 8)
    if bare:
        # The pad went for something else. A blanket's end folded in four and tied on through the holes.
        folded(p, 0.004, 0.407, 0.0, 0.250, 0.225, 2, 31, "wool_moss", 12)
        for a, yaw in ((0.055, 12), (-0.060, 9)):
            q = at(0, 0, 0, yaw) @ at(a, 0, 0)
            line = curve([q @ Vector(v) for v in ((0, 0.396, -0.158), (0, 0.418, -0.146), (0, 0.434, -0.100), (0, 0.4345, 0.0), (0, 0.434, 0.100), (0, 0.418, 0.146), (0, 0.396, 0.158))], 0.03)
            skin(p, "binding", [[c + (q.to_3x3() @ Vector((s * 0.007, 0, 0))) + Vector((0, h, 0)) for s, h in ((-1, 0), (1, 0), (1, 0.003), (-1, 0.003))] for c in line])
        return p
    # A round pad, buttoned, sat down on one side of where it was always sat on.
    n, m = 9, 26
    rows = []
    for j in range(n):
        t = j / (n - 1)
        row = []
        for i in range(m):
            a = i / m * math.tau
            r = 0.171 * math.sin(min(1.0, t * 1.12) * math.pi / 2) if t < 0.89 else 0.171 - (t - 0.89) * 0.05
            x, z = r * math.sin(a), r * math.cos(a)
            y = 0.436 - 0.040 * max(0.0, (r / 0.171)) ** 7 * (1 if t < 0.89 else 1) - (max(0, t - 0.80) / 0.20) * 0.014
            y -= 0.010 * math.exp(-(r / 0.018) ** 2) + (0.012 if worn else 0.006) * math.exp(-((x / 0.10) ** 2 + ((z - 0.02) / 0.075) ** 2))
            y += 0.0018 * math.cos(a * 6) * (r / 0.171) ** 2 * (1 - (r / 0.171) ** 4)
            row.append(Vector((x, y, z)))
        rows.append(row)
    skin(p, "ward_seat", rows[1:], ends=True, smooth=True)
    p.lathe("ward_seat", at(), [(0, 0.4035), (0.170, 0.4035), (0.1745, 0.4065), (0.170, 0.4095), (0, 0.4095)], 24)
    p.lathe("ward_web", at(0, 0.4255 if not worn else 0.420, 0.0), [(0, -0.004), (0.0085, -0.004), (0.0065, 0.002), (0, 0.003)], 9)
    if worn:
        # Split along the front, and taped, and the tape worn through.
        for a, turn, long in ((-14, 8, 0.115), (9, -11, 0.090)):
            q = at(0, 0, 0, a) @ at(0, 0, -0.118) @ at(0, 0, 0, turn)
            line = [q @ Vector((0, y, z)) for y, z in ((0.4335, long * 0.55), (0.4345, long * 0.2), (0.4325, 0.0), (0.4270, -0.022), (0.4165, -0.040))]
            skin(p, "binding", [[c + (q.to_3x3() @ Vector((s * 0.021, 0, 0))) + Vector((0, h, 0)) for s, h in ((-1, 0), (1, 0), (1, 0.0014), (-1, 0.0014))] for c in line])
    return p


# --- small things ------------------------------------------------------------------------------------------------

def chalk(k):
    """What is written on the slate of bed k, and its number in paint. It has the bed's own nought."""
    p = Raw(f"Chalk{k:02d}")
    mark(p, SLATE @ at(-0.338, 0.004, 0), f"bed{k}", 0.084, 0, 0.0006, True)
    if k % 7 in (2, 5):  # somebody had written something else first
        mark(p, SLATE @ at(0.20 + 0.06 * math.sin(k * 2.4), 0.006, 0), f"rubbed{k % 3 + 1}", 0.150, (k % 2) * 180, 0.0005, True)
    mark(p, SLATE @ at(0.056, 0.001, 0), f"chalk{k}", 0.176, 0, 0.0011, True)
    return p


def boat():
    """Folded by a child out of a corner of shade foil, as one folds one out of paper. Its nought is under its keel, its bows to +x."""
    p = Raw("FoilBoat")
    a, h, b = 0.070, 0.040, 0.030
    end = lambda s: Vector((s * a, h + 0.004 * s, 0.002 * s))
    low = lambda s, d: Vector((s * 0.034, 0.0, d * 0.007))
    top = lambda d: Vector((0.002, h * 0.66, d * b))
    slot, t = p._slot("ward_foil"), 0.0012

    def leaf(pts, out):
        f = p.bm.faces.new([p.bm.verts.new(q) for q in pts])
        f.material_index, f.smooth = slot, False
        f.normal_update()
        p.inward.append((f, f.calc_center_median() + out))
    for d in (-1, 1):
        for shift, face in ((0.0, 1), (t, -1)):
            m = Vector((0, 0, -d * shift))
            out = Vector((0, -0.3, d)) * face
            leaf([end(-1), low(-1, d) + m, top(d) + m], out)
            leaf([low(-1, d) + m, low(1, d) + m, top(d) + m], out)
            leaf([low(1, d) + m, end(1), top(d) + m], out)
        leaf([Vector((-0.033, 0.010, d * 0.0008)), Vector((0.034, 0.010, d * 0.0008)), Vector((0.003, 0.064, d * 0.0008 + 0.002))], Vector((0, 0, d)))
    leaf([low(-1, -1), low(1, -1), low(1, 1), low(-1, 1)], Vector((0, -1, 0)))
    return p


CHALK = (0.015, 0.560, 0.40)  # where on the last pillow, across and along, and how far turned: halls/ward_set.gd has the same


def last(under):
    """The stub of chalk, on the scrap of blanket it was pinned to the pillow with. Its nought is on the pillow under the middle of the scrap, +y up,
    and the scrap lies in the hollow a head left: `under` is that bed's linen."""
    p = Raw("LastChalk")
    w, d = 0.128, 0.104
    tree, put = drape.tree(under), at(CHALK[0], 0, CHALK[1], math.degrees(CHALK[2]))

    def down(x, z):
        v = put @ Vector((x, 0, z))
        return tree.ray_cast(drape.PUT @ Vector((v.x, 1.0, v.z)), Vector((0, 0, -1)))[0].z
    nought = down(0, 0)
    low = lambda x, z: down(x, z) - nought

    def cloth(u, v):
        x, z = (u - 0.5) * w, (v - 0.5) * d
        ragged = 0.004 * wave(x * 90, z * 90, 3)
        x, z = x + ragged * (abs(u - 0.5) > 0.49), z + ragged * (abs(v - 0.5) > 0.49)
        curl = 0.010 * max(0.0, (u - 0.80) / 0.20) ** 2 * (1 - v) + 0.007 * max(0.0, (0.2 - u) / 0.2) ** 2 * v
        return x, max(low(x + a, z + b) for a in (-0.006, 0, 0.006) for b in (-0.006, 0, 0.006)) + 0.0022 + curl + 0.0012 * abs(wave(x * 40, z * 40, 5)), z
    rows = grid(cloth, 11, 13)
    top, _, _ = drape.sheet(p, rows, w, d, "wool_grey", 1, False, 0.0011)
    back, _, _ = drape.sheet(p, rows, w, d, "wool_grey", 1, True, -0.0009)
    drape.bound(p, top, back, "wool_dark")
    # Worn round at the end that wrote, broken off square at the other, and a turn of paper tape where fingers held it. It lies across the hollow on its two ends.
    ends = [low(x, 0.004) + 0.0115 for x in (-0.024, 0.024)]
    q = at(0.0, sum(ends) / 2, 0.004, 0, 0, 90 + math.degrees(math.atan2(ends[1] - ends[0], 0.048)))
    p.lathe("ward_chalk", q, [(0, -0.0270), (0.0034, -0.0266), (0.0062, -0.0236), (0.0075, -0.0190), (0.0078, 0.0225), (0.0072, 0.0238), (0, 0.0232)], 12)
    p.lathe("ward_tick", q, [(0, 0.0095), (0.0084, 0.0096), (0.0084, 0.0190), (0, 0.0191)], 12)
    # The pin, through a corner of the scrap and into the pillow.
    pin = lambda x, z, y=0.0050: (x, low(x, z) + y, z)
    p.pipe("alu", [pin(-0.030, 0.038, 0.002), pin(-0.036, 0.036), pin(-0.050, 0.034), pin(-0.054, 0.037), pin(-0.050, 0.041), pin(-0.036, 0.042), pin(-0.030, 0.039, 0.002)], 0.0011, 0.002, 5)
    p.box("alu", at(*pin(-0.029, 0.0385, 0.0055)), (0.0080, 0.0040, 0.0110), 0.001)
    return p


# --- all of it ------------------------------------------------------------------------------------------------------

def ready(p):
    ob = p.done()
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="wn")
    ob.select_set(False)
    return ob


def main(out):
    start()
    fit.MARKS.update({k: tuple(v) for k, v in json.loads((Path(__file__).resolve().parents[2] / "assets/marks/ward.json").read_text()).items()})
    obs = {"WardBed": ready(bed())}
    fit.settle_marks([obs["WardBed"]])
    for name in COVERS:
        obs[name] = ready(cover(name))
    throw(obs)
    for name in BEDDINGS:
        obs[name] = ready(bedding(name))
    for name in STOOLS:
        obs[name] = ready(stool(name))
    obs["FoilBoat"], obs["LastChalk"] = ready(boat()), ready(last(obs["BedLast"]))
    for k in range(1, BEDS + 1):
        obs[f"Chalk{k:02d}"] = ready(chalk(k))
    fine = [ready(cover(n, True)) for n in COVERS] + [ready(bedding(n, True)) for n in BEDDINGS]
    # Nobody looks at any of it from under the deck, nor at a bed from inside the wall.
    for name, ob in obs.items():
        if not name.startswith("Chalk"):
            eyes = [e for e in round_about(ob, 90) if e.z > 0.12 and (name not in ("WardBed", *COVERS, *BEDDINGS) or e.y < 0.0)]
            by = [obs["WardBed"]] if name in (*COVERS, *BEDDINGS) else []
            only_seen([ob], eyes, keep=("mark",), also=by, backs=False)
    for page, (size, names) in PAGES.items():
        some = [obs[n] for n in names]
        wide = lay_out(some, size)
        for ob in some:
            ob["page"], ob["dots"], ob["across"] = page, size, wide
    for n, ob in obs.items():
        if n not in [f"Chalk{k:02d}" for k in range(2, BEDS + 1)]:
            print(f"{n}: {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles", flush=True)
    for name, x, z in (("BedLast", *CHALK[:2]), ("BedChild", 0.085, 0.470)):  # how high the small things lie: halls/ward_set.gd
        hit = drape.tree(obs[name]).ray_cast(drape.PUT @ Vector((x, 1.0, z)), Vector((0, 0, -1)))
        print(f"{name}: at {x}, {z} its pillow is {hit[0].z:.4f} high, and faces {tuple(round(v, 3) for v in drape.BACK @ hit[1])}", flush=True)
    s = bpy.context.scene
    s["lane"], s["lit"], s["dark"] = [0.0, 100.0], "[]", 1
    # What stands in one bed does not shade what stands in another: they are baked side by side, each cloth in a frame like the one it lies in.
    for k, name in enumerate(obs):
        if name != "WardBed" and not name.startswith("Chalk"):
            for ob in (obs[name], bpy.data.objects.get(name + "High")):
                if ob:
                    ob.matrix_world.translation.x = 6.0 * (k + 1)
            if name in BEDDINGS:
                o = bpy.data.objects.new(f"{name}FrameCopy", obs["WardBed"].data)
                s.collection.objects.link(o)
                o.matrix_world.translation.x = 6.0 * (k + 1)
    for ob in fine:
        ob.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
