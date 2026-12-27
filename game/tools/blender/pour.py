"""The furnace house at Long Tom from inside: the hall they called the Pour, the cold pot in the middle of it, and what holds, hangs and lets go of that.

blender --background --factory-startup --python tools/blender/pour.py -- <out.glb>
Its floor is at 0, y up, and +x is the way whatever is let go of flies. mill_pour.gd has the same places.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import shapes  # noqa: E402
from droids import KEEP, lean  # noqa: E402
from parts import bar, bezel, bolt_head, broken, loft, moved, pierced, pod, rounded, shell, skin, tub, up, wear_rims  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402

X0, X1, HALF, TALL = -14.0, 19.6, 11.0, 12.6
OUT = 2.35  # where the pot stands, and the line it goes up and down by
PIT = 5.2
SILL, SLIT, WIDE = 0.86, 1.36, 7.0  # the long window they aimed through: its foot, its height, its width
KEEP |= {"TomPour": 0.75, "TomPot": 0.85, "TomArch": 0.85, "TomJaw": 0.75, "TomDoor": 0.7, "TomBent": 0.6, "TomStub": 0.6, "TomBars": 0.62, "TomSight": 0.6, "TomLever": 0.6, "TomNeck": 0.8}


def ribbon(p, mat, points, w, h, ends=True):
    """A flat bar led along points, w wide across them and h thick, turning with them. The width stays level."""
    ways = []
    for i in range(len(points)):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        d = [b[k] - a[k] for k in range(3)]
        n = math.sqrt(sum(v * v for v in d))
        ways.append([v / n for v in d])
    # Where it stands upright there is no telling which way is level, and where it leans back past that the answer turns about: it keeps the
    # side it had, or it would be wrung like a cloth.
    lead = max(ways, key=lambda d: math.hypot(d[0], d[2]))
    m = math.hypot(lead[0], lead[2])
    side = (lead[2] / m, 0.0, -lead[0] / m)
    rings = []
    for q, d in zip(points, ways):
        m = math.hypot(d[0], d[2])
        if m > 0.05:
            new = (d[2] / m, 0.0, -d[0] / m)
            turned = -1 if new[0] * side[0] + new[2] * side[2] < 0 else 1
            side = (new[0] * turned, 0.0, new[2] * turned)
        rise = (d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0])
        ring = []
        for x, y in rounded(w, h, min(w, h) * 0.3, 3):
            ring.append((q[0] + side[0] * x + rise[0] * y, q[1] + rise[1] * y, q[2] + side[2] * x + rise[2] * y))
        rings.append(ring)
    skin(p, mat, rings, ends)


def long_wall(p, s):
    """One of the two long sides: ribs cast in one with the roof, heavy plate low down, and pale tiles over that where the heat went."""
    z = s * HALF
    turn, r = 0 if s < 0 else 180, random.Random(11 + s)
    ribs = [X0 + 0.2 + k * (X1 - X0 - 0.4) / 6 for k in range(7)]
    for x in ribs:
        m = at(x, 0, z, turn)
        loft(p, "frame", m @ up(0, 0, 0.30), [(1.30, 1.30, 0.20, 0.0), (1.30, 1.30, 0.20, 0.55), (0.86, 1.00, 0.18, 1.35), (0.80, 0.94, 0.18, 6.8), (0.86, 1.30, 0.18, 8.8, 0, -0.18), (0.92, 2.30, 0.20, 11.0, 0, -0.66), (0.92, 3.40, 0.20, TALL + 0.1, 0, -1.2)], n=5)
    for a, b in zip(ribs, ribs[1:]):
        mid, w = (a + b) / 2, b - a
        m = at(mid, 0, z, turn)
        p.box("shadow", m @ at(0, TALL / 2, -0.12), (w, TALL, 0.10), 0)
        shell(p, "hull", m @ at(0, 1.62, 0.10), (w - 0.9, 2.9, 0.34), 0.30, 0.09)
        shell(p, "iron", m @ at(0, 4.10, 0.06), (w - 0.9, 1.84, 0.26), 0.30, 0.08)
        # The shields that took the heat: sheets as tall as two men, hung by their heads from the rail and each a little over the next, so that they
        # can grow when they are hot. There is no air here to carry it: what they throw back is all that keeps the wall cold. A few were changed
        # late and are still pale, some hang askew on one hook, and here and there one is gone.
        full, n = w - 0.92, 5
        for i in range(n):
            x, luck = ((i + 0.5) / n - 0.5) * full, r.random()
            for y in (5.55, 8.3, 10.6):
                bar(p, "steel", m @ at(x, y, -0.02), (full / n, 0.12, 0.07), 0.02)
            if luck < 0.10:
                continue
            slip = r.choice((-3.0, 2.4)) if luck < 0.18 else r.uniform(-0.15, 0.15)
            q = m @ at(x, 10.72, 0.13, 7) @ at(0, 0, 0, 0, 0, slip)
            shell(p, "bone" if luck > 0.88 else "liner", q @ at(0, -2.72, 0), (full / n + 0.05, 5.44, 0.05), 0.07, 0.015)
            for y in (-1.8, -3.6):  # pressed across, for stiffness
                bar(p, "bone" if luck > 0.88 else "liner", q @ at(0, y, 0.03), (full / n - 0.22, 0.10, 0.04), 0.015)
            for t in (-1, 1):
                p.cyl("steel", q @ at(t * full / n * 0.32, -0.16, 0.04, 0, 90), 0.05, 0.03, 12, 0.006)
        bar(p, "iron", m @ at(0, 11.4, 0.10), (w - 0.6, 1.1, 0.34), 0.10)
        # A cable run along the foot of it, and a rail to hold.
        for j in range(3):
            p.tube("cable", (a + 0.3, 0.30 + j * 0.13, z + (0.36 if s < 0 else -0.36)), (b - 0.3, 0.30 + j * 0.13, z + (0.36 if s < 0 else -0.36)), 0.052, 12)


def ends(p):
    """The two short sides. In the one ahead, the long window: it flares outward, to see a ship come from above."""
    # Behind: what fed the coil. Three banks in the wall, and the bars that run from them.
    m = at(X0, 0, 0, 90)
    p.box("shadow", m @ at(0, TALL / 2, -0.12), (HALF * 2, TALL, 0.10), 0)
    for k in range(3):
        q = m @ at((k - 1) * 6.2, 0, 0)
        shell(p, "hull", q @ at(0, 3.2, 0.42), (5.0, 5.8, 1.0), 0.62, 0.16)
        for j in range(5):
            pod(p, "coil", q @ at(0, 1.2 + j * 1.0, 0.86), (4.0, 0.72, 0.62), 0.30, 0.14, 0.03, 6, 6)
        for s in (-1, 1):
            loft(p, "copper", q @ up(s * 2.18, 0.7, 1.02), [(0.16, 0.10, 0.03, 0.0), (0.16, 0.10, 0.03, 5.0)], n=3)
        shell(p, "bone", q @ at(0, 8.6, 0.12), (5.6, 4.2, 0.34), 0.40, 0.10)
    for s in (-1, 1):
        loft(p, "frame", m @ up(s * 3.1, 0, 0.30), [(0.90, 1.10, 0.20, 0.0), (0.70, 0.86, 0.18, 1.2), (0.70, 0.86, 0.18, 9.0), (0.90, 1.7, 0.20, TALL)], n=5)
    # Ahead.
    m = at(X1, 0, 0, -90)
    mid = SILL + SLIT / 2
    pierced(p, "hull", m @ at(0, TALL / 2, -0.20), rounded(HALF * 2, TALL, 0.1, 2), [moved(rounded(WIDE + 0.2, SLIT + 0.2, 0.36, 7), 0, mid - TALL / 2)], 0.40, 0.03)
    bezel(p, "iron", m @ at(0, mid, 0.0), (WIDE + 0.74, SLIT + 0.74, 0.62), (WIDE, SLIT, 0.30), 0.16, 0.05, n=7)
    for y, tip, high in ((SILL + SLIT + 0.52, -24, 1), (SILL - 0.46, 18, 0)):  # its throat, above and below
        bar(p, "iron", m @ at(0, y, -0.98, 0, tip), (WIDE + 0.9, 0.24, 1.7), 0.06)
    for s in (-1, 1):
        bar(p, "iron", m @ at(s * (WIDE / 2 + 0.36), mid, -0.96, s * 14, 0), (0.24, 2.7, 1.6), 0.06)
    for s in (-1, 1):
        for y in (0.42,):
            shell(p, "hull", m @ at(s * 7.6, 2.2, 0.14), (5.6, 3.9, 0.34), 0.40, 0.10)
        loft(p, "frame", m @ up(s * 4.5, 0, 0.26), [(0.90, 1.0, 0.18, 0.0), (0.70, 0.76, 0.18, 1.0), (0.70, 0.76, 0.18, 8.6), (0.90, 1.7, 0.20, TALL, 0, -0.4)], n=5)
    for i in range(4):
        for j in range(3):
            shell(p, "bone", m @ at(-7.8 + i * 5.2, 5.4 + j * 2.4, 0.12), (4.1 if i in (0, 3) else 4.3, 2.28, 0.30), 0.18, 0.06)


def hall():
    p, r = Piece("TomPour"), random.Random(8)
    mid = (X0 + X1) / 2
    # The floor: rolled plate, each as big as two could lift in there, with the joints showing dark.
    pierced(p, "shadow", up(mid, -0.24, 0), rounded(X1 - X0, HALF * 2, 0.05, 2), [moved(rounded(PIT, PIT, 0.2, 3), OUT - mid, 0)], 0.10, 0.01)
    xs, zs = (X0, -9.6, -5.0, OUT - PIT / 2 - 0.02, OUT + PIT / 2 + 0.02, 9.8, 14.7, X1), (-HALF, -6.9, -PIT / 2 - 0.02, PIT / 2 + 0.02, 6.9, HALF)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not (a < OUT < b and c < 0 < d):
                pierced(p, "sole", up((a + b) / 2, -0.10, (c + d) / 2), rounded(b - a - 0.03, d - c - 0.03, 0.05, 2), [], 0.20, 0.012)
    # The pit under the pot, down to the letting door.
    for k in range(4):
        q = at(OUT, -2.35, 0, k * 90) @ at(0, 0, PIT / 2 + 0.16)
        shell(p, "iron", q @ at(0, 0, 0, 180), (PIT + 0.3, 4.4, 0.30), 0.1, 0.04)
        for s in (-1, 1):
            shell(p, "hull", q @ at(s * 1.22, 0.05, -0.18, 180), (2.2, 3.7, 0.16), 0.22, 0.05)
    for s in (-1, 1):  # the rails the moulds ran on
        bar(p, "steel", at(OUT, -3.05, s * 2.22), (PIT - 0.1, 0.16, 0.12), 0.03)
    # A kerb round it, to stop a boot.
    for k in range(4):
        bar(p, "line", at(OUT, 0.07, 0, k * 90) @ at(0, 0, PIT / 2 + 0.16), (PIT + 0.62, 0.17, 0.30), 0.06)
    # The ring it sat in, on four arms, with room to look down past.
    p.lathe("frame", at(OUT, -0.32, 0), [(1.30, 0.0), (1.30, 0.34), (1.38, 0.42), (1.86, 0.42), (1.94, 0.34), (1.94, 0.0), (1.30, 0.0)], 64)
    for k in range(4):
        q = at(OUT, -0.12, 0, 45 + k * 90)
        loft(p, "frame", q @ at(0, 0, 1.80), [(0.56, 0.40, 0.10, 0.0), (0.44, 0.34, 0.10, 0.6), (0.60, 0.40, 0.12, 1.72), (0.84, 0.36, 0.12, 2.12)], n=5)
    long_wall(p, -1), long_wall(p, 1), ends(p)
    # Roof: beams from rib to rib, plate between, and the round way up to the shaft.
    for k in range(7):
        x = X0 + 0.2 + k * (X1 - X0 - 0.4) / 6
        if abs(x - OUT) > 2.0:
            bar(p, "frame", at(x, TALL - 0.35, 0), (0.86, 0.90, HALF * 2 - 4.0), 0.12)
        else:
            for s in (-1, 1):
                bar(p, "frame", at(x, TALL - 0.35, s * 6.2), (0.86, 0.90, 7.0), 0.12)
    pierced(p, "hull", up(mid, TALL + 0.10, 0), rounded(X1 - X0, HALF * 2, 0.05, 2), [moved(rounded(3.84, 3.84, 1.91, 12), OUT - mid, 0)], 0.30, 0.04)
    p.lathe("frame", at(OUT, TALL - 0.12, 0), [(1.80, 0.10), (1.80, -0.34), (1.92, -0.46), (2.30, -0.46), (2.44, -0.34), (2.44, 0.10)], 72)
    # The four great leads from the wall to the pot, each as thick as an arm, laid along the floor and up to a block on the ring.
    for k in range(4):
        z = -0.63 + k * 0.42
        p.pipe("cable", [(X0 + 1.3, 0.62, z * 2.4), (X0 + 1.9, 0.60, z * 2.4), (X0 + 3.2, 0.13, z * 2.2), (-6.5, 0.13, z + r.uniform(-0.3, 0.3)), (-2.4, 0.13, z), (-0.9, 0.13, z), (-0.35, 0.42, z), (0.18, 0.40, z)], 0.115, 0.7, 14)
        p.lathe("steel", at(X0 + 1.52, 0.62, z * 2.4, 0, 0, -90), [(0, -0.16), (0.16, -0.16), (0.16, 0.10), (0.12, 0.14), (0, 0.14)], 18)
        p.lathe("steel", at(0.30, 0.40, z, 0, 0, 90), [(0, -0.16), (0.15, -0.16), (0.15, 0.10), (0, 0.10)], 18)
    pod(p, "ceramic", at(X0 + 1.02, 0.62, 0, 90), (4.0, 0.84, 0.80), 0.16, 0.06, 0.02, 5, 4)
    pod(p, "ceramic", at(0.46, 0.06, 0, 90), (2.0, 0.80, 0.36), 0.14, 0.05, 0.02, 5, 4)
    # The moulds: three to a frame, run in under the nozzle on the rails and out again, and run aside when the pot was let go of.
    q = at(OUT - 1.86, -2.93, 0)
    for s in (-1, 1):
        bar(p, "frame", q @ at(s * 0.46, 0.05, 0), (0.16, 0.20, 4.3), 0.04)
        for z in (-2.22, 2.22):
            p.lathe("steel", q @ at(s * 0.46, 0.0, z, 0, 90), [(0, -0.07), (0.13, -0.07), (0.15, -0.02), (0.12, 0.02), (0.12, 0.07), (0, 0.07)], 24)
    for z in (-1.36, 0.0, 1.36):
        tub(p, "burnt", q @ at(0, 0.16, z), (0.98, 0.92), (1.16, 1.16), 0.52, 0.09, 0.10)
        if z:
            pod(p, "fill_metal", q @ up(0, 0.30, z), (0.84, 0.80, 0.16), 0.10, 0.03, 0.01, 4, 3)
    # What it was fed from: a basket with a bail, and the last of what was sent to be melted.
    b = at(7.7, 0.0, -7.6, 24)
    tub(p, "iron", b, (1.30, 1.30), (1.74, 1.74), 1.02, 0.07, 0.40, 6)
    for k in range(8):
        loft(p, "frame", b @ at(0, 0, 0, 22.5 + 45 * k) @ at(0, 0.02, 0.66, 0, -78), [(0.12, 0.06, 0.02, 0.0), (0.12, 0.06, 0.02, 0.98)], n=3)
    p.lathe("shadow", b @ at(0, 0.34, 0), [(0, 0.0), (0.72, 0.0), (0.72, -0.05), (0, -0.05)], 24)
    for k in range(22):  # ends of joists, ends of pipe, and plate cut in squares, thrown in as they came
        low = 0.42 + 0.50 * k / 21
        q = b @ at(r.uniform(-0.32, 0.32), low, r.uniform(-0.32, 0.32), r.uniform(0, 360), r.uniform(-24, 24), r.uniform(-30, 30))
        long, mat = r.uniform(0.50, 0.95), ("steel", "iron", "burnt", "frame")[k % 4]
        if k % 3 == 0:
            for y in (-0.085, 0.085):
                p.box(mat, q @ at(0, y, 0), (long, 0.022, 0.15), 0.004)
            p.box(mat, q, (long, 0.16, 0.018), 0.003)
        elif k % 3 == 1:
            w = r.uniform(0.045, 0.085)
            p.lathe(mat, q @ at(0, 0, 0, 0, 0, 90), [(w, -long / 2), (w, long / 2), (w * 0.8, long / 2), (w * 0.8, -long / 2), (w, -long / 2)], 18)
        else:
            shell(p, mat, q @ at(0, 0, 0, 0, 90), (long * 0.75, r.uniform(0.30, 0.55), 0.03), 0.03, 0.008)
    skimmer(p), drum(p)
    wear_rims(p, 0.012, 0.014)
    return lean(p)


def skimmer(p):
    """What drew the dross off the melt: an arm on a post, swung aside as it was left, with its blade over the bin it filled."""
    x, z = -2.9, 5.4
    loft(p, "hull", up(x, 0, z), [(1.30, 1.30, 0.30, 0.0), (1.20, 1.20, 0.30, 0.16), (0.74, 0.74, 0.24, 0.55), (0.62, 0.62, 0.22, 2.3), (0.86, 0.86, 0.26, 2.6), (0.86, 0.86, 0.26, 3.3)], n=6)
    q = at(x, 2.95, z, -14)
    loft(p, "accent", q @ at(0, 0, 0.30, 0, 4), [(0.56, 0.62, 0.14, 0.0), (0.42, 0.50, 0.12, 1.4), (0.30, 0.34, 0.10, 3.6)], n=5)
    loft(p, "steel", q @ at(0, 0.0, 3.2, 0, 4), [(0.20, 0.20, 0.05, 0.0), (0.20, 0.20, 0.05, 1.5)], n=4)
    loft(p, "frame", q @ at(0, 0, -0.30, 180), [(0.60, 0.66, 0.16, 0.0), (0.90, 0.90, 0.22, 0.5), (0.90, 0.90, 0.22, 1.2)], n=5)
    loft(p, "steel", q @ up(0, -1.85, 4.45), [(0.12, 0.12, 0.03, 0.0), (0.12, 0.12, 0.03, 1.60)], n=4)
    shell(p, "burnt", q @ at(0, -1.9, 4.45, 0, 12), (0.95, 0.46, 0.09), 0.10, 0.03)
    # The bin, and what is in it: grey crust, broken in slabs.
    b = at(-4.0, 0, 9.0 - 0.35)
    tub(p, "burnt", b @ at(0, 0.10, 0), (1.90, 1.36), (2.56, 1.96), 0.98, 0.10, 0.34, 6)
    for s in (-1, 1):  # what it stood on, and what it was tipped by
        bar(p, "frame", b @ at(s * 0.62, 0.07, 0), (0.24, 0.14, 1.7), 0.04)
        p.lathe("steel", b @ at(s * 1.24, 0.74, 0, 0, 0, -90 * s), [(0.20, -0.08), (0.20, 0.02), (0.11, 0.05), (0.11, 0.20), (0.15, 0.22), (0.15, 0.27), (0, 0.27)], 28)
    r = random.Random(3)
    for k in range(26):
        pod(p, "rubble" if k % 3 else "burnt", b @ at(r.uniform(-0.95, 0.95), 0.62 + r.uniform(0, 0.36), r.uniform(-0.65, 0.65), r.uniform(0, 360), r.uniform(-70, -20), r.uniform(-20, 20)), (r.uniform(0.3, 0.75), r.uniform(0.25, 0.55), r.uniform(0.08, 0.16)), 0.08, 0.04, 0.02, 2, 2)


def drum(p):
    """The winch: a drum in the wall's foot between two cheeks, wound with what goes up to the wheel at the top of the shaft."""
    x, z = 1.2, -HALF + 1.1
    for s in (-1, 1):
        loft(p, "hull", up(x + s * 1.42, 0, z), [(0.46, 1.90, 0.12, 0.0), (0.40, 1.80, 0.12, 0.2), (0.36, 1.30, 0.12, 1.3), (0.36, 1.00, 0.12, 1.9), (0.30, 0.60, 0.10, 2.1)], n=5)
        p.lathe("steel", at(x + s * 1.62, 1.16, z, 0, 0, -90 * s), [(0.36, 0.0), (0.36, 0.05), (0.26, 0.09), (0.12, 0.09), (0.12, 0.20), (0, 0.20)], 36)
    profile = [(0.0, -1.2), (0.88, -1.2), (0.88, -1.12), (0.62, -1.10)]
    for k in range(28):
        y = -1.06 + k * 0.0757
        profile += [(0.60, y), (0.655, y + 0.028), (0.60, y + 0.056)]
    profile += [(0.62, 1.10), (0.88, 1.12), (0.88, 1.2), (0.0, 1.2)]
    p.lathe("steel", at(x, 1.16, z, 0, 0, 90), profile, 56)
    pod(p, "motor", at(x - 2.35, 1.16, z, 90), (1.10, 1.10, 1.1), 0.40, 0.14, 0.03, 6, 6)
    # Off the front of the drum and straight up. It lies in its groove all the way round to there.
    for j in range(3):
        a, on, line = j * math.tau / 3, 0.685, []
        for i in range(29):
            f = math.radians(-250 + i * 250 / 28)
            c = a + (f * on) * 2.6
            line.append((x + 0.4 - 0.075 * (1 - i / 28) + 0.026 * math.cos(c), 1.16 + (on + 0.026 * math.sin(c)) * math.sin(f), z + (on + 0.026 * math.sin(c)) * math.cos(f)))
        line += [(x + 0.4 + 0.026 * math.cos(a + t * 2.6), 1.16 + t, z + on + 0.026 * math.sin(a + t * 2.6)) for t in [i * 0.36 for i in range(1, 30)]]
        p.pipe("steel", line, 0.029, None, 6)
    # Up under the roof it turns over one wheel, runs level, and over another goes up beside the way to the shaft.
    a, b = (x + 0.4, TALL - 1.0, z + 0.685), (OUT - 0.55, TALL - 1.0, -2.75)
    yaw = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
    for (px, py, pz), way in ((a, 1), (b, -1)):
        m = at(px, py, pz, yaw) @ at(0, 0, 0.34 * way)
        p.lathe("steel", m @ at(0, 0, 0, 90, 90), [(0.08, -0.07), (0.38, -0.07), (0.39, -0.05), (0.33, -0.015), (0.33, 0.015), (0.39, 0.05), (0.38, 0.07), (0.08, 0.07)], 44)
        for s in (-1, 1):
            shell(p, "accent", m @ at(s * 0.12, 0.24, 0, 90 * s), (0.62, 1.06, 0.06), 0.22, 0.02)
            p.lathe("steel", m @ at(s * 0.14, 0, 0, 90 * s, 90), [(0.12, 0.0), (0.12, 0.05), (0.08, 0.08), (0, 0.08)], 20)
        bar(p, "frame", m @ at(0, 0.84, 0), (0.44, 0.34, 0.86), 0.05)
    d = (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
    for j in range(3):
        c = j * math.tau / 3
        line = [(a[0] + d[0] * (0.34 + t), a[1] + 0.35, a[2] + d[1] * (0.34 + t)) for t in [i * (math.dist(a, b) - 0.68) / 12 for i in range(13)]]
        p.pipe("steel", [(q[0] + 0.024 * math.cos(c + i * 0.9), q[1] + 0.024 * math.sin(c + i * 0.9), q[2]) for i, q in enumerate(line)], 0.029, None, 6)
        p.pipe("steel", [(b[0] + 0.024 * math.cos(c + i * 0.9), b[1] + 0.1 + i * 0.22, b[2] + 0.024 * math.sin(c + i * 0.9)) for i in range(6)], 0.029, None, 6)
    p.lathe("steel", at(b[0], TALL - 0.10, b[2]), [(0.09, 0.05), (0.09, -0.10), (0.16, -0.16), (0.24, -0.12), (0.26, 0.05)], 28)


def pot():
    """The cold pot, its middle at 0: copper fingers with water in them stand in a ring, close but not touching, and a coil goes round. The metal in it was
    melted by the coil and froze where it met the copper, so it lay in a skin of itself. The last of it froze slopped over to one side."""
    p = Piece("TomPot")
    n = 30
    for k in range(n):
        a = math.tau * k / n
        q = up(0.78 * math.cos(a), -0.82, 0.78 * math.sin(a), -math.degrees(a) + 90)
        loft(p, "copper", q, [(0.150, 0.12, 0.04, 0.0), (0.150, 0.12, 0.04, 1.60), (0.13, 0.10, 0.04, 1.66)], n=4)
    p.lathe("copper", at(0, -0.84, 0), [(0, 0.0), (0.84, 0.0), (0.84, 0.10), (0.70, 0.14), (0, 0.10)], 48)
    for k in range(4):  # the coil
        y = -0.60 + k * 0.34
        p.lathe("coil", at(0, y, 0), [(0.93, 0.03), (0.93, 0.23), (0.97, 0.27), (1.12, 0.27), (1.16, 0.23), (1.16, 0.03), (1.12, -0.01), (0.97, -0.01), (0.93, 0.03)], 64)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        q = up(1.17 * math.cos(a), -0.74, 1.17 * math.sin(a), -math.degrees(a) + 90)
        loft(p, "ceramic", q, [(0.17, 0.10, 0.03, 0.0), (0.17, 0.10, 0.03, 1.50)], n=4)
        for y in (-0.42, 0.26):
            bolt_head(p, at(1.225 * math.cos(a), y, 1.225 * math.sin(a), 90 - math.degrees(a), 90), 0.026, "steel", 6)
    p.lathe("frame", at(0, -1.02, 0), [(0.34, 0.0), (1.10, 0.0), (1.20, 0.06), (1.20, 0.22), (1.10, 0.28), (0.34, 0.24)], 64)
    p.lathe("steel", at(0, -1.02, 0), [(0, -0.20), (0.15, -0.20), (0.21, -0.12), (0.21, 0.02), (0, 0.02)], 28)
    p.lathe("steel", at(0, 0.80, 0), [(0.86, 0.0), (0.86, 0.10), (0.90, 0.14), (1.20, 0.14), (1.25, 0.10), (1.25, 0.02), (1.20, -0.02), (0.90, -0.02), (0.86, 0.0)], 72)
    for k in range(3):  # what the jaws had hold of
        pod(p, "steel", at(0, 0.87, 0, k * 120) @ at(0, 0, 1.26), (0.44, 0.20, 0.30), 0.06, 0.03, 0.01, 4, 3)
    for s in (-1, 1):  # the two lugs that what lifts it is pinned to
        loft(p, "steel", up(s * 1.06, 0.88, 0.0), [(0.16, 0.50, 0.05, 0.0), (0.16, 0.44, 0.05, 0.10), (0.13, 0.28, 0.05, 0.22), (0.12, 0.20, 0.05, 0.28)], n=4)
    # The last melt: tipped, wrinkled where the skin slid, thick over the lip on one side and down the coil.
    r = random.Random(12)
    rows = []
    for j in range(9):
        rad = 0.735 * (1 - (j / 8) ** 1.0) if j else 0.735
        rows.append([(rad * math.cos(t), 0.46 + 0.20 * (-rad * math.sin(t)) - 0.05 * math.cos(j * 1.9 + math.sin(t * 2) * 1.1) * (j / 8), rad * math.sin(t)) for t in [math.tau * i / 44 for i in range(44)]])
    from parts import lofted
    lofted(p, "skull", rows[::-1], True, (0, 5, 0))
    path = [(-0.42, 0.62), (-0.70, 0.80), (-0.90, 0.99), (-1.12, 1.00), (-1.27, 0.86), (-1.31, 0.52), (-1.29, 0.10), (-1.32, -0.34), (-1.30, -0.72), (-1.33, -1.04), (-1.32, -1.20)]
    wide = [0.70, 0.86, 0.94, 0.92, 0.80, 0.66, 0.60, 0.46, 0.34, 0.24, 0.12]
    thick = [0.10, 0.16, 0.17, 0.17, 0.16, 0.13, 0.12, 0.12, 0.10, 0.10, 0.07]
    rings = []
    for i, (z, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dz, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dz, dy)
        nz, ny = -dy / m, dz / m
        if ny < 0 and i < 4:
            nz, ny = -nz, -ny
        if i >= 4:
            nz, ny = -abs(nz), ny
        ring = []
        for t in range(22):
            g = math.tau * t / 22
            lump = 1 + 0.13 * math.sin(3 * g + i * 1.7) + r.uniform(-0.05, 0.05)
            u, v = math.cos(g) * wide[i] / 2 * lump, math.sin(g) * thick[i] * 0.62 * lump
            ring.append((u + 0.05 * math.sin(i * 1.3), y + ny * v, z + nz * v))
        rings.append(ring)
    skin(p, "skull", rings, True, False, True)
    wear_rims(p, 0.006, 0.007)
    return lean(p)


def arch():
    """What the pot is lifted by: one forged bow from lug to lug, and an eye at the top of it. Drawn about the pot's middle, as it is when it is on."""
    p = Piece("TomArch")
    n = 16
    bow = [(1.06 * math.cos(t), 0.98 + 0.62 * math.sin(t) ** 0.8, 0.0) for t in [math.pi * k / n for k in range(1, n)]]
    skin(p, "accent", [[(q[0] + w[0], q[1] + w[1], y) for (x, y) in rounded(0.13 + 0.05 * abs(math.cos(math.pi * (k + 1) / n)), 0.24, 0.05, 3) for w in [(x * math.cos(math.pi * (k + 1) / n), x * math.sin(math.pi * (k + 1) / n))]] for k, q in enumerate(bow)])
    for s in (-1, 1):  # its two ends, forked over the lugs, and the pins through them
        for z in (-0.17, 0.17):
            shell(p, "accent", at(s * 1.06, 1.04, z, 0 if z > 0 else 180), (0.27, 0.36, 0.09), 0.10, 0.02)
        p.lathe("steel", at(s * 1.06, 1.02, 0, 0, 90), [(0, -0.27), (0.085, -0.27), (0.085, -0.22), (0.055, -0.21), (0.055, 0.21), (0.085, 0.22), (0.085, 0.27), (0, 0.27)], 20)
    p.lathe("steel", at(0, 1.70, 0, 0, 90), [(0.075, -0.05), (0.135, -0.07), (0.175, -0.05), (0.175, 0.05), (0.135, 0.07), (0.075, 0.05), (0.075, -0.05)], 28)
    wear_rims(p, 0.006, 0.007)
    return lean(p)


def jaw():
    """One of three that hold it down. Its foot at 0 on the ring, it reaches in along -z over the pot's rim."""
    p = Piece("TomJaw")
    pod(p, "steel", at(0, 0.10, 0.02, 90), (0.40, 0.26, 0.62), 0.10, 0.04, 0.01, 4, 4)
    ribbon(p, "frame", [(0, 0.06, 0.03), (0, 0.26, 0.09), (0, 0.46, 0.12), (0, 0.66, 0.12), (0, 0.85, 0.08), (0, 1.01, 0.0), (0, 1.12, -0.11), (0, 1.17, -0.25), (0, 1.16, -0.38), (0, 1.09, -0.50)], 0.38, 0.24)
    pod(p, "steel", at(0, 1.02, -0.44, 0, 90), (0.36, 0.26, 0.16), 0.05, 0.03, 0.01, 4, 3)
    for s in (-1, 1):
        p.lathe("steel", at(s * 0.31, 0.10, 0.02, 0, 0, -90 * s), [(0.09, 0.0), (0.09, 0.05), (0, 0.05)], 20)
    wear_rims(p, 0.006, 0.008)
    return lean(p)


def door():
    """Half of the letting door, its meeting edge at x 0 and the rest of it along +x. Its top at 0."""
    p = Piece("TomDoor")
    w = PIT / 2 + 0.05
    shell(p, "hull", up(w / 2, -0.14, 0), (w - 0.02, PIT - 0.06, 0.26), 0.10, 0.04)
    for z in (-1.7, 0.0, 1.7):
        bar(p, "frame", at(w / 2, 0.04, z), (w - 0.3, 0.20, 0.42), 0.08)
    bar(p, "steel", at(0.07, -0.10, 0), (0.12, 0.34, PIT - 0.08), 0.04)
    wear_rims(p, 0.01, 0.012)
    return lean(p)


# It ends short of the rope, which hangs at x -1.65, z 0, and over the rim of a pot that comes up it.
WAY = [(0.10, 0.0, -2.35), (-0.10, 0.0, -1.95), (-0.50, -0.02, -1.55), (-1.05, -0.06, -1.24), (-1.62, -0.12, -1.02), (-2.12, -0.21, -0.86), (-2.55, -0.34, -0.66)]


def bent():
    """A fin of a window that the break tore loose at one end and bent into the shaft. Its good end is in the wall at x 0."""
    p = Piece("TomBent")
    ribbon(p, "steel", WAY, 0.19, 0.56)
    # The end was pulled apart, not sawn: tongues of unlike lengths, thinned as they gave, each bent its own way.
    r = random.Random(5)
    for y, tall, long in ((-0.215, 0.13, 0.20), (-0.105, 0.12, 0.42), (0.005, 0.13, 0.27), (0.115, 0.12, 0.55), (0.22, 0.12, 0.16)):
        bend = r.uniform(-0.10, 0.10)
        m = at(-2.53, -0.335 + y, -0.67, -65, r.uniform(-5, 9))
        loft(p, "steel", m, [(0.17, tall, 0.02, -0.10), (0.16, tall * 0.98, 0.02, long * 0.25, bend * 0.05, 0.0), (0.10, tall * 0.80, 0.02, long * 0.6, bend * 0.4, 0.01), (0.035, tall * 0.42, 0.01, long * 0.88, bend * 0.9, 0.02), (0.012, 0.02, 0.004, long, bend * 1.2, 0.03)], n=3)
    return lean(p)


def stub():
    p = Piece("TomStub")
    ribbon(p, "steel", WAY[:2] + [(-0.17, 0.0, -1.86)], 0.19, 0.56)
    ribbon(p, "edge", [(-0.166, 0.0, -1.865), (-0.185, 0.0, -1.84)], 0.17, 0.54)
    return lean(p)


def bars():
    """What they made: cast bars in a rack, five high, each a long loaf with its sides drawn in to leave the mould."""
    p, r = Piece("TomBars"), random.Random(6)
    for s in (-1, 1):
        for z in (-0.52, 0.52):
            loft(p, "frame", up(s * 1.35, 0, z), [(0.22, 0.22, 0.05, 0.0), (0.12, 0.14, 0.04, 0.12), (0.12, 0.14, 0.04, 1.50)], n=4)
        bar(p, "frame", at(s * 1.35, 0.10, 0), (0.14, 0.16, 1.1), 0.03)
    for j in range(5):
        for i in range(4):
            if j == 4 and i in (1, 3):
                continue
            q = at(r.uniform(-0.04, 0.04), 0.20 + j * 0.205, -0.375 + i * 0.25, 90 + r.uniform(-0.8, 0.8))
            loft(p, "fill_metal" if (i + j) % 5 else "steel", q @ at(0, 0.09, -1.45), [(0.17, 0.13, 0.03, 0.0), (0.225, 0.185, 0.04, 0.05), (0.225, 0.185, 0.04, 2.85), (0.17, 0.13, 0.03, 2.90)], n=3)
    return lean(p)


def sight():
    """What they aimed by. A post with a notch in it at a droid's eye, and at 5.9 m, on the sill of the long window, a bead. Its foot at 0, the notch at 1.50."""
    p = Piece("TomSight")
    loft(p, "hull", up(0, 0, 0), [(0.50, 0.40, 0.10, 0.0), (0.46, 0.36, 0.10, 0.06), (0.17, 0.15, 0.05, 0.22), (0.10, 0.09, 0.03, 1.16), (0.07, 0.10, 0.02, 1.33), (0.04, 0.17, 0.01, 1.40)], n=5)
    for s in (-1, 1):
        loft(p, "bronze", up(0, 1.385, s * 0.068), [(0.022, 0.030, 0.006, 0.0), (0.016, 0.020, 0.005, 0.10), (0.010, 0.010, 0.003, 0.17)], n=3)
    loft(p, "bronze", up(5.9, SILL - 0.05, 0), [(0.05, 0.05, 0.012, 0.0), (0.020, 0.020, 0.008, 0.08), (0.014, 0.014, 0.006, 1.32 - SILL + 0.05)], n=4)
    pod(p, "bronze", at(5.9, 1.356, 0.025), (0.05, 0.05, 0.05), 0.024, 0.02, 0.0, 6, 6)
    return lean(p)


def lever():
    """What opens the hook, when that hangs outside. Drawn standing at rest, its pivot at 0."""
    p = Piece("TomLever")
    loft(p, "steel", up(0, -0.05, 0), [(0.09, 0.05, 0.02, 0.0), (0.06, 0.035, 0.014, 0.10), (0.05, 0.03, 0.012, 0.66)], n=4)
    pod(p, "red", at(0, 0.60, 0.035), (0.085, 0.26, 0.07), 0.04, 0.03, 0.0, 6, 6)
    p.lathe("steel", at(0, 0, 0, 0, 90), [(0, -0.05), (0.075, -0.05), (0.075, 0.05), (0, 0.05)], 24)
    return lean(p)


def stand():
    """What the lever turns on, beside the sight: a cast post, and the wire from it down through the floor."""
    p = Piece("TomStand")
    loft(p, "hull", up(0, 0, 0), [(0.46, 0.46, 0.10, 0.0), (0.42, 0.42, 0.10, 0.06), (0.24, 0.24, 0.07, 0.20), (0.20, 0.22, 0.06, 0.72), (0.30, 0.30, 0.08, 0.82), (0.28, 0.26, 0.08, 0.98)], n=5)
    p.pipe("steel", [(0.10, 0.84, 0.10), (0.24, 0.80, 0.10), (0.26, 0.30, 0.10), (0.26, 0.0, 0.10)], 0.014, 0.05, 8)
    wear_rims(p, 0.006, 0.006)
    return lean(p)


def neck():
    """The round way from the foot of the shaft down through the roof of the hall. Its top at 0."""
    p = Piece("TomNeck")
    p.lathe("hull", at(0, 0, 0), [(1.72, 0.0), (1.72, -7.0), (1.90, -7.0), (1.90, 0.0), (1.72, 0.0)], 72)
    for y in (-0.9, -2.6, -4.3, -6.0):
        p.lathe("frame", at(0, y, 0), [(1.74, -0.20), (1.64, -0.14), (1.64, 0.14), (1.74, 0.20)], 72)
    wear_rims(p, 0.01, 0.012)
    return lean(p)


KEEP["TomStand"] = 0.6

if __name__ == "__main__":
    start(soft=0.04, grid=2.0, near=1.1)
    hall()
    shapes.SOFT, shapes.GRID, shapes.NEAR = 0.02, 0.8, 0.5
    neck(), door(), pot(), arch(), jaw(), bent(), stub(), bars(), sight(), lever(), stand()
    export(sys.argv[sys.argv.index("--") + 1])
