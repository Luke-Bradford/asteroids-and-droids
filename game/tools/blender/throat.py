"""The throat: how the ship swallows an asteroid without ever touching it. A row of iron rings stands out from the hall's
side, open down the middle. The first is in the wall and takes the way off what comes in. The second holds it still. The
third shakes it to sand between six horns, and a duct takes the sand to the mill.

blender --background --factory-startup --python tools/blender/throat.py -- <out.glb>
Everything is drawn as the hall's wall pieces are: x along the wall, y up, +z into the hall, all about one line AXIS up.
Mouth takes the place of a bay of wall. RingHold and RingBreak have their own middle at z 0. Trunk is drawn in place.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from droids import KEEP, lean  # noqa: E402
from mill_hall import rock  # noqa: E402
from parts import (FACE, bolt_head, curve, flex, gauge, girder, hatch, hazard, loft, pierced,   # noqa: E402
                   pod, shell, skin, vent, wear_rims)
from rock_side import moulded, rect  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

KEEP |= {"Mouth": 0.8, "RingHold": 0.8, "RingBreak": 0.8, "Trunk": 0.8}
AXIS, BORE = 4.5, 3.1  # how high the line through the middle is, and how wide the way in
INLET = (-14.24, 8.12, 8.65)  # where the mill takes it


def ring_of(r, n=56):
    return [(r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n)) for k in range(n)]


def sector(r0, r1, a0, a1, step=4.0):
    n = max(2, int((a1 - a0) / step))
    ray = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [(r1 * math.cos(a), r1 * math.sin(a)) for a in ray] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(ray)]


def round_at(a, r, z=0.0):
    """A place on a ring, a degrees round it: +x points out from the middle."""
    a = math.radians(a)
    return at(r * math.cos(a), AXIS + r * math.sin(a), z, 0, 0, math.degrees(a))


def out_at(a, r, z=0.0):
    """The same with +z pointing out: for whatever stands on the rim."""
    return round_at(a, r, z) @ at(0, 0, 0, 90)


def way(z=0.0):
    """For lathes about the line: y of this runs along +z."""
    return at(0, AXIS, z, 0, FACE)


def windings(p, r, wide, n):
    """Copper, wound in fat turns round the core: seen only where the armour is off."""
    line, half = [(r, -wide / 2)], wide / n / 2
    for k in range(n):
        z = -wide / 2 + half * (2 * k + 1)
        line += [(r + half * 1.5 * math.sin(math.pi * j / 5), z - half * 0.92 * math.cos(math.pi * j / 5)) for j in range(6)]
    p.lathe("copper", way(), line + [(r, wide / 2)], 64, sharp=60)


def core(p, bore, out, wide, seed, bare=(), lit=((-0.22, True), (0.22, True)), odd=()):
    """One ring of the ship's grip. bare: which eighths of its armour are gone. odd: {eighth: paint} where a plate came off something else."""
    r, h, odd = random.Random(seed), wide / 2, dict(odd)
    p.lathe("iron", way(), [(bore + 0.20, -h), (out - 0.52, -h), (out - 0.46, -h + 0.06), (out - 0.46, h - 0.06), (out - 0.52, h), (bore + 0.20, h), (bore + 0.20, -h)], 72)
    windings(p, out - 0.46, wide - 0.30, 7)
    # The lining: fired blocks, each cracked, burnt or replaced on its own. Between them the glow of what does the work.
    for k in range(20):
        a, kind = k * 18, r.random()
        if kind < 0.06:
            continue
        mat = "bone" if kind < 0.40 else "plinth" if kind < 0.62 else "iron" if kind < 0.86 else "oxide"
        moulded(p, mat, at(0, AXIS, 0), sector(bore + r.uniform(0, 0.035), bore + 0.27, a + 0.6, a + 17.4), wide + 0.10 * r.random() + 0.04, (), 0.035)
    for z, on in lit:
        pierced(p, "seam" if on else "shadow", at(0, AXIS, z * wide), ring_of(bore + 0.10), [ring_of(bore - 0.018)], 0.05, 0)
        for s in (-1, 1):
            pierced(p, "frame", at(0, AXIS, z * wide + s * 0.075), ring_of(bore + 0.12), [ring_of(bore - 0.045)], 0.06, 0.015)
    # Both faces: heavy plate in eighths, no two alike.
    for s in (-1, 1):
        for k in range(8):
            a, m = k * 45, r.choice(("hull", "hull", "frame", "liner_dark", "oxide"))
            lo, hi = bore + 0.34, out - 0.34
            moulded(p, m, at(0, AXIS, s * (h + 0.05)), sector(lo + 0.02, hi, a + 5.5, a + 39.5), 0.16, (), 0.045)
            for q in (a + 9, a + 36):
                for rr in (lo + 0.13, hi - 0.13):
                    bolt_head(p, round_at(q, rr, s * (h + 0.13)) @ at(0, 0, 0, 0, FACE * s), 0.042, "steel", 8)
            what, mid = r.randrange(5), round_at(a + 22.5, (lo + hi) / 2, s * (h + 0.13)) @ at(0, 0, 0, 0 if s > 0 else 180)
            span = hi - lo - 0.34
            if what == 0:
                vent(p, mid, span, 0.9, 3, "iron")
            elif what == 1:
                hatch(p, "liner_dark", mid, span, 0.8, 0.08, 0.012, 0.03, "bar")
            elif what == 2:
                pod(p, "motor", mid, (span, 0.95, 0.24), 0.10, 0.05, 0.0, 4, 4)
            elif what == 3:
                for j in (-1, 0, 1):
                    pod(p, "iron", mid @ at(0, j * 0.30, 0), (span, 0.16, 0.10), 0.04, 0.03, 0.0, 3, 3)
    # The rim: slabs a hand thick, a gap to each, some of them long gone.
    for k in range(8):
        a = k * 45
        if k in bare:
            for q in (a + 8, a + 20, a + 33):  # what held it
                pod(p, "frame", out_at(q, out - 0.36), (wide * 0.94, 0.16, 0.18), 0.03, 0.02, 0.0, 3, 3)
            continue
        mat = odd.get(k, r.choice(("hull", "hull", "drum", "drum_dark")))
        moulded(p, mat, at(0, AXIS, 0), sector(out - 0.27, out, a + 5.2, a + 39.8), wide * 0.94, (), 0.07)
        for q in (a + 9, a + 36):
            for z in (-0.34, 0.34):
                bolt_head(p, out_at(q, out, z * wide) @ at(0, 0, 0, 0, FACE), 0.055, "steel", 8)
        if r.random() < 0.6:
            pod(p, r.choice(("iron", "liner_dark", "oxide")), out_at(a + 22.5, out - 0.01), (wide * 0.5, 1.1, 0.14), 0.10, 0.05, 0.0, 4, 4)
        elif r.random() < 0.7:
            for q in (a + 17, a + 22, a + 27):
                pod(p, "iron", out_at(q, out - 0.01), (wide * 0.7, 0.13, 0.12), 0.03, 0.02, 0.0, 3, 3)
    # Clamps over the joints, from the lining right over the rim.
    for k in range(8):
        for s in (-1, 1):
            loft(p, "frame", round_at(k * 45, 0, s * (h + 0.10)) @ at(bore + 0.16, 0, 0, 90), [(0.34, 0.46, 0.06, 0.0), (0.34, 0.52, 0.07, 0.10), (0.34, 0.44, 0.07, 0.6), (0.34, 0.44, 0.07, out - bore - 0.28), (0.26, 0.34, 0.05, out - bore - 0.10)], n=2)
            bolt_head(p, round_at(k * 45, (bore + out) / 2, s * (h + 0.27)) @ at(0, 0, 0, 0, FACE * s), 0.085, "steel", 9)
        pod(p, "frame", out_at(k * 45, out - 0.10), (wide + 0.44, 0.46, 0.26), 0.08, 0.05, 0.0, 3, 3)
        for z in (-0.3, 0.3):
            bolt_head(p, out_at(k * 45, out + 0.16, z * wide) @ at(0, 0, 0, 0, FACE), 0.075, "steel", 9)


def slag(p, bore, wide, seed, lots):
    """What did not get blown out: baked on along the bottom of the bore, and thinner up the sides."""
    r = random.Random(seed)
    for k in range(lots):
        a = -90 + r.gauss(0, 30)
        size = r.uniform(0.10, 0.34) * (1.15 - min(1.0, abs(a + 90) / 75) * 0.8)
        rock(p, round_at(a, bore + 0.02, r.uniform(-0.55, 0.55) * wide) @ at(0, 0, 0, r.uniform(0, 90), r.uniform(0, 360)), size, seed * 50 + k, 1 if size < 0.2 else 2)


def cradle(p, out, wide):
    """What a ring stands in: a cast foot let into the deck, and four rams that take the kick when something the size of a truck stops."""
    h = wide / 2 + 0.42
    foot = [(-3.9, -0.05), (3.9, -0.05), (3.9, 0.34), (3.5, 0.62), (2.75, 0.74)] + [(out * math.sin(math.radians(a)), AXIS - (out + 0.03) * math.cos(math.radians(a))) for a in (32, 24, 16, 8, 0, -8, -16, -24, -32) if AXIS - out * math.cos(math.radians(a)) > 0.06] + [(-2.75, 0.74), (-3.5, 0.62), (-3.9, 0.34)]
    for s in (-1, 1):
        moulded(p, "frame", at(0, 0, s * (h - 0.16)), foot, 0.30, (), 0.06)
        hazard(p, at(3.2 * s, 0.19, h + 0.01) if s > 0 else at(-3.2, 0.19, h + 0.01), 1.1, 0.24, 0.22, 0.004)
    for s in (-1, 1):
        p.box("iron", at(s * 3.45, 0.16, 0), (0.9, 0.36, h * 2 - 0.5), 0.05)
        for z in (-1, 1):
            a, b = Vector((s * 3.72, 0.42, z * (h - 0.50))), Vector((s * (out + 0.02) * math.cos(math.radians(-20)), AXIS + out * math.sin(math.radians(-20)), z * (h - 0.50)))
            w, long = aim(a, b), (b - a).length
            p.lathe("motor", w, [(0, -long / 2), (0.17, -long / 2), (0.19, -long / 2 + 0.04), (0.19, long * 0.10), (0.15, long * 0.14), (0, long * 0.14)], 24)
            p.lathe("steel", w, [(0.085, long * 0.1), (0.085, long / 2), (0, long / 2)], 18)
            pod(p, "frame", at(a.x, a.y - 0.16, a.z, 0, -90), (0.5, 0.42, 0.2), 0.05, 0.03, 0.0, 3, 3)
        pod(p, "frame", out_at(-90 + s * 70, out - 0.06), (wide + 0.3, 0.7, 0.30), 0.10, 0.05, 0.0, 3, 3)
        flex(p, [(s * 3.9, 0.5, h - 0.2), (s * 4.25, 0.9, h - 0.1), (s * 4.45, 2.0, h - 0.25), (s * (out - 0.02), AXIS - 0.9, h - 0.45)], 0.07, "rubber", True, "steel", 12)


def saddle(p, x, top, foot_, head, long=0.92):
    """A welded box from the deck up under one of the ring's clamps, on a bolted sole. `foot_`, `head`: half as wide as it is, and how far out into
    the hall its face stands, at the deck and at the top. The face is flush with the ring's: what walks up to it goes straight on over the lip."""
    back = -0.36
    skin(p, "frame", [[Vector((x + s * w, y, z)) for s, z in ((-1, back), (1, back), (1, out), (-1, out))] for y, (w, out) in ((0.018, foot_), (top, head))])
    wide = foot_[0] + long * 0.32
    p.box("frame", at(x, 0.0125, (back + foot_[1] + 0.09) / 2), (wide * 2 + 0.06, 0.025, foot_[1] + 0.09 - back), 0.006)
    for s in (-1, 1):
        for z in (back + 0.22, foot_[1] - 0.16):  # its webs
            moulded(p, "frame", at(x, 0, z), [(s * (head[0] - 0.02), 0.02), (s * wide, 0.02), (s * wide, 0.07), (s * (head[0] + 0.01), top * 0.80), (s * (head[0] - 0.02), top * 0.80)][::s], 0.026, (), 0.004)
        for z in (back + 0.10, (back + foot_[1]) / 2, foot_[1] - 0.02):
            bolt_head(p, at(x + s * (wide - 0.06), 0.025, z), 0.026, "steel", 8)


def mouth():
    """The bay of wall it all comes in by, and the first ring let into it."""
    p, r = Piece("Mouth"), random.Random(4)
    hole = [(x, y + AXIS) for x, y in ring_of(BORE + 0.16)]
    pierced(p, "iron", at(0, 0, -1.05), rect(-3.96, 3.96, -0.1, 8.0), [hole], 1.24, 0.05)  # hull like the rest of the side stands in front: MouthWall, in sides.py
    for k in range(20):
        kind = r.random()
        moulded(p, "bone" if kind < 0.35 else "plinth" if kind < 0.6 else "iron" if kind < 0.9 else "oxide", at(0, AXIS, -0.86), sector(BORE + r.uniform(0, 0.04), BORE + 0.24, k * 18 + 0.6, k * 18 + 17.4), 1.60, (), 0.035)
    for z, on in ((-1.36, True), (-0.86, False), (-0.36, True)):
        pierced(p, "seam" if on else "shadow", at(0, AXIS, z), ring_of(BORE + 0.10), [ring_of(BORE - 0.018)], 0.06, 0)
        for s in (-1, 1):
            pierced(p, "frame", at(0, AXIS, z + s * 0.085), ring_of(BORE + 0.12), [ring_of(BORE - 0.05)], 0.07, 0.015)
    # The collar in the hall: under the walkway, so it stops short of it.
    for k in range(8):
        a = k * 45
        if k == 6:
            continue
        moulded(p, ("hull", "oxide", "hull", "drum_dark", "hull", "hull", "hull", "liner_dark")[k], at(0, AXIS, 0.10), sector(BORE + 0.06, BORE + 0.72, a + 3.5, a + 41.5), 0.44, (), 0.07)
        for q in (a + 8, a + 22.5, a + 37):
            bolt_head(p, round_at(q, BORE + 0.40, 0.32) @ at(0, 0, 0, 0, FACE), 0.06, "steel", 8)
    for k in range(8):
        loft(p, "frame", round_at(k * 45, 0, 0.12) @ at(BORE - 0.02, 0, 0, 90), [(0.42, 0.40, 0.06, 0.0), (0.56, 0.46, 0.07, 0.12), (0.56, 0.46, 0.07, 0.62), (0.40, 0.34, 0.05, 0.80 if k % 2 else 0.72)], n=2)
        bolt_head(p, round_at(k * 45, BORE + 0.36, 0.40) @ at(0, 0, 0, 0, FACE), 0.09, "steel", 9)
    # It stands on the deck, on three feet: the middle one takes the weight.
    saddle(p, 0.0, 0.84, (0.34, 0.52), (0.30, 0.405))
    for s in (-1, 1):
        saddle(p, s * 2.74, 1.98, (0.21, 0.42), (0.15, 0.33), 0.5)
    for s in (-1, 1):
        flex(p, [(s * 3.72, 7.7, 0.32), (s * 3.80, 6.9, 0.44), (s * 3.74, 6.1, 0.46), (s * 3.52, 5.4, 0.30)], 0.08, "rubber", True, "copper", 12)
    slag(p, BORE, 1.3, 5, 34)
    wear_rims(p, 0.016, 0.05)
    return lean(p)


def hold():
    """The second ring. What comes in stops here, and hangs."""
    p, out = Piece("RingHold"), 4.55
    core(p, BORE, out, 1.8, 11, bare=(3,), odd={1: "oxide", 6: "accent"})
    cradle(p, out, 1.8)
    slag(p, BORE, 1.8, 7, 46)
    # The ways to the wall: two deep beams up high, clear of heads, cut through for lightness.
    for a in (152, 28):
        w = round_at(a, out - 0.12)
        q = Vector(w.translation)
        for s in (-1, 1):
            girder(p, "frame", (q.x, q.y, 0.86), (q.x * 0.98, q.y - 0.1, -3.25), 0.34, 0.46, 0.05)
        for z in (-1.1, -1.9, -2.7):
            pod(p, "iron", at(q.x, q.y + 0.20, z, 0, -90), (0.42, 0.3, 0.08), 0.04, 0.02, 0.0, 3, 3)
    # A box somebody bolted on, to read it by.
    b = at(-4.28, 1.30, 1.18, 0)
    shell(p, "liner", b, (0.70, 0.95, 0.26), 0.06, 0.03)
    p.box("screen", b @ at(0, 0.20, 0.135), (0.44, 0.26, 0.01), 0.002)
    gauge(p, b @ at(-0.16, -0.18, 0.13, 0, FACE), 0.085)
    gauge(p, b @ at(0.12, -0.18, 0.13, 0, FACE), 0.085)
    girder(p, "frame", (-4.28, 0.02, 1.10), (-4.28, 0.9, 1.10), 0.12, 0.12, 0.02)
    wear_rims(p, 0.014, 0.05)
    return lean(p)


def breaker():
    """The third. Six horns look in at the middle and shake what hangs there until it is sand; the fat pipe round it draws the sand off."""
    p, bore, out, wide = Piece("RingBreak"), 2.95, 4.05, 1.6
    core(p, bore, out, wide, 23, bare=(5,), lit=((-0.30, True), (0.30, False)), odd={2: "drum", 7: "oxide"})
    for k in range(6):
        a = k * 60 + 30
        w = round_at(a, bore + 0.62) @ at(0, 0, 0, -90)  # +z of this looks at the middle
        loft(p, ("frame", "frame", "oxide", "frame", "frame", "frame")[k], w, [(1.25, 1.12, 0.20, 0.0), (1.30, 1.16, 0.20, 0.20), (1.18, 1.06, 0.18, 0.62), (0.86, 0.80, 0.14, 0.84)], n=3)
        t = w @ at(0, 0, 0, 0, FACE)  # y of this looks at the middle
        p.lathe("iron", t, [(0.46, 0.80), (0.54, 0.86), (0.54, 1.02), (0.46, 1.08), (0.38, 1.68), (0.44, 1.72), (0.44, 1.84), (0.36, 1.90), (0.30, 1.80)], 30)
        for j in range(5):
            h, rr = 1.15 + j * 0.105, 0.465 - j * 0.017
            p.lathe("copper", t, [(rr - 0.05, h - 0.046), (rr, h - 0.038), (rr + 0.028, h), (rr, h + 0.038), (rr - 0.05, h + 0.046)], 28)
        for j in range(4):  # iron straps over the copper, burnt at the ends, one of them off
            if (k, j) in ((1, 2), (4, 0)):
                continue
            c, s = math.cos(math.radians(j * 90 + 45)), math.sin(math.radians(j * 90 + 45))
            girder(p, "iron", t @ Vector((c * 0.56, 0.84, s * 0.56)), t @ Vector((c * 0.47, 1.84, s * 0.47)), 0.15, 0.10, 0.02, 0.01)
            bolt_head(p, t @ at(c * 0.60, 0.95, s * 0.60) @ at(0, 0, 0, -(j * 90 + 45), 0, -90), 0.035, "steel", 7)
        for h, g in ((1.34, 0.515), (1.60, 0.485)):
            p.lathe("frame", t, [(g - 0.06, h - 0.04), (g + 0.03, h - 0.035), (g + 0.03, h + 0.035), (g - 0.06, h + 0.04)], 30)
        p.lathe("heart", t, [(0.305, 1.81), (0.18, 1.76), (0, 1.74)], 26)
        for s in (-1, 1):
            flex(p, [w @ Vector((s * 0.42, 0.40, 0.55)), w @ Vector((s * 0.62, 0.72, 0.42)), w @ Vector((s * 0.55, 0.92, -0.05)), w @ Vector((s * 0.35, 0.84, -0.40))], 0.055, "rubber", True, "steel", 10)
            for z in (0.10, 0.40):
                bolt_head(p, w @ at(s * 0.66, 0, z, 0, 0, -90 * s), 0.045, "steel", 8)
    # The pipe round it, in lengths, each bolted to the next, one of them newer.
    rr, big = out + 0.10, 0.40
    for k in range(9):
        a0, a1 = 135 - k * 38, 135 - (k + 1) * 38 + 1.5
        if a1 < -205:
            break
        n, line = 9, []
        for j in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * j / n)
            line.append((rr * math.cos(a), AXIS + rr * math.sin(a), wide / 2 + 0.42))
        if min(y for _, y, _ in line) < 0.42:
            line = [(x, max(y, 0.44), z) for x, y, z in line]
        p.pipe(("iron", "drum_dark", "hull", "iron", "oxide", "hull", "iron", "drum_dark", "iron")[k], line, big * (1.0 - 0.045 * k), None, 22)
        w = aim(line[0], line[1])
        w.translation = Vector(line[0])
        g = big * (1.0 - 0.045 * k)
        p.lathe("steel", w, [(g, -0.10), (g + 0.12, -0.09), (g + 0.12, -0.012), (g - 0.03, 0.0), (g + 0.12, 0.012), (g + 0.12, 0.09), (g, 0.10)], 28)
        for j in range(8):
            bolt_head(p, w @ at(0, 0.09, 0, j * 45) @ at(g + 0.075, 0, 0), 0.026, "steel", 7)
        for j in range(1, n):  # ribs, close together: it is held shut against what is in it
            q = aim(line[j - 1], line[j + 1])
            p.lathe("frame" if j % 3 else "steel", q, [(g - 0.02, -0.07), (g + 0.055, -0.055), (g + 0.055, 0.055), (g - 0.02, 0.07)], 26)
    w = aim(line[-1], line[-2])  # and at its far end, a plate bolted over it
    w.translation = Vector(line[-1])
    p.lathe("steel", w, [(0, -0.10), (g + 0.10, -0.10), (g + 0.12, -0.085), (g + 0.12, -0.022), (g - 0.02, -0.012), (g + 0.12, 0.0), (g + 0.12, 0.07), (g, 0.08)], 28)
    for j in range(8):
        bolt_head(p, w @ at(0, -0.09, 0, j * 45, 180) @ at(g + 0.075, 0, 0), 0.026, "steel", 7)
    for k in range(12):  # stubs from the ring into the pipe
        a = k * 30 + 15
        if a in (165, 195):
            continue  # none where there is no pipe
        q0, q1 = round_at(a, bore + 0.55, wide / 2 - 0.04).translation, round_at(a, rr - 0.1, wide / 2 + 0.44).translation
        if q1.y > 0.7 and not 100 < a < 135:
            p.pipe("iron", [q0, q0 + Vector((0, 0, 0.46)), q1], 0.13, 0.22, 14)
            p.lathe("frame", at(q0.x, q0.y, q0.z, 0, FACE), [(0.24, 0.0), (0.24, 0.085), (0.22, 0.10), (0.15, 0.10), (0.13, 0.15)], 18)
    cradle(p, out + 0.42, wide)
    slag(p, bore, wide, 13, 40)
    wear_rims(p, 0.014, 0.05)
    return lean(p)


def duct():
    """From the third ring to the mill. Slits in it show what goes by: sand, still glowing."""
    p = Piece("Trunk")
    line = curve([(-2.95, 7.42, 9.72), (-3.9, 8.45, 9.66), (-5.4, 9.10, 9.4), (-8.0, 9.35, 9.0), (-11.2, 9.45, 8.72), (-13.3, 9.42, 8.65), (-14.12, 9.0, 8.65), (-14.24, 8.1, 8.65)], 0.30)
    r, n = 0.46, len(line)
    p.pipe("iron", line, r - 0.05, None, 24)
    cuts = [0, 9, 17, 24, 31, n - 7, n - 1]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        part = [Vector(q) for q in line[a:b + 1]]
        if k in (1, 3):  # a slit length: bars over a glow
            p.pipe("ember", part, r - 0.035, None, 22)
            for j in range(0, len(part) - 1):
                w = aim(part[j], part[j + 1])
                p.lathe("frame", w, [(r - 0.05, -0.075), (r + 0.04, -0.06), (r + 0.04, 0.06), (r - 0.05, 0.075)], 26)
            for t in (30, 90, 150, 210, 270, 330):
                p.pipe("hull", [q + Vector((0, math.sin(math.radians(t)), math.cos(math.radians(t)))) * (r + 0.01) for q in part], 0.075, None, 10)
        else:
            p.pipe(("oxide", "", "hull", "", "drum_dark", "hull")[k], part, r + 0.02, None, 26)
        w = aim(part[0], part[1])
        w.translation = part[0]
        p.lathe("steel", w, [(r, -0.12), (r + 0.16, -0.11), (r + 0.16, -0.014), (r - 0.04, 0), (r + 0.16, 0.014), (r + 0.16, 0.11), (r, 0.12)], 30)
        for j in range(10):
            bolt_head(p, w @ at(0, 0.11, 0, j * 36) @ at(r + 0.10, 0, 0), 0.03, "steel", 7)
    p.lathe("steel", at(INLET[0], INLET[1], INLET[2]), [(r, -0.12), (r + 0.18, -0.11), (r + 0.18, 0.05), (r, 0.12)], 30)
    p.lathe("iron", at(INLET[0], INLET[1] - 0.45, INLET[2]), [(0.40, -0.5), (0.40, 0.5)], 24)
    for x, z in ((-7.4, 9.08), (-11.6, 8.70)):  # what carries it
        y = 9.36
        p.lathe("frame", at(x, y, z, 0, 0, 90), [(r, -0.17), (r + 0.10, -0.17), (r + 0.10, 0.17), (r, 0.17)], 28)
        for s in (-1, 1):
            girder(p, "frame", (x, y - 0.25, z + s * 0.46), (x, 0.10, z + s * 1.15), 0.30, 0.24, 0.04)
            pod(p, "iron", at(x, 0.0, z + s * 1.15, 0, -90), (0.62, 0.58, 0.12), 0.08, 0.04, 0.0, 3, 3)
            for u in (-1, 1):
                bolt_head(p, at(x + u * 0.21, 0.12, z + s * 1.15), 0.035, "steel", 8)
        for t in (0.36, 0.70):
            q = 1.15 + (0.46 - 1.15) * t
            p.tube("frame", (x, 0.1 + (y - 0.35) * t, z - q), (x, 0.1 + (y - 0.35) * t, z + q), 0.06, 12)
        flex(p, [(x + 0.2, 0.1, z + 1.3), (x + 0.22, 3.0, z + 1.1), (x + 0.2, 6.5, z + 0.85), (x + 0.3, 8.9, z + 0.62)], 0.032, "rubber", False, "steel", 10)
    wear_rims(p, 0.012, 0.04)
    return lean(p)


def check():
    for ob in bpy.data.objects:  # one bad face can fling a point a mile off, and the game sorts and lights by the box
        far = max(abs(c) for v in ob.data.vertices for c in v.co)
        print(f"wrote {ob.name:10s} reaches {far:.2f}, {sum(len(f.vertices) - 2 for f in ob.data.polygons)} triangles")
        assert far < 20.3, ob.name


if __name__ == "__main__":
    start(soft=0.03, grid=0.9, near=0.6)
    mouth(), hold(), breaker(), duct()
    check()
    export(sys.argv[sys.argv.index("--") + 1])
