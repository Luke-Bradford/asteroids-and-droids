"""What is seen through the glass of the crew's two doors on the mill hall's floor. docs/superpowers/specs/2026-12-28-the-hall-sides.md has who and why.

    blender --background --python tools/blender/through.py -- through.blend

A passage runs along behind the wall, two thirds of a metre from the doors to its far side. From the hall one sees it only through a pane as wide
as a hand is long, and from below, so nearly all there is of it is between a shoulder and the ceiling.
FIXED: 0 is the door's own nought (landing.py), z out into the hall; nothing may come nearer than z -0.735, where the door's frame ends, nor go
past -1.37, for behind the balcony's doors there is no more room than that.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import coats  # noqa: E402
import quarters  # noqa: E402
from fit import Raw, nut  # noqa: E402
from landing import finish  # noqa: E402
from parts import FACE, curve, loft, rounded, skin  # noqa: E402
from quarters import anodised, hook, louvre, panel, stile, strake  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {"way": (2048, ["Through"]), "left": (2048, ["ThroughCoat", "ThroughHat"])}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
NEAR, FAR, TOP, LONG = -0.740, -1.345, 2.44, 1.90
BACK = at(0, 0, FAR)  # the far side: x along it, y up, z toward the hall
RAIL = 1.965  # the hooks
PEG = -0.07  # the one that is in use
LAMP = -0.86  # along, where the lamp is over the passage
COAT = (2, 1.04, 0.62, 0.275, "crew_rust", "crew_moss", 31)


def way():
    p = Raw("Through")
    r = random.Random(4)
    # Where it stands, all round: nothing of the hull may be seen past the panels.
    p.box("shadow", at(0, TOP / 2, FAR - 0.018), (LONG * 2, TOP + 0.2, 0.004), 0)
    p.box("shadow", at(0, TOP + 0.060, (NEAR + FAR) / 2), (LONG * 2, 0.004, FAR - NEAR - 0.04), 0)
    for s in (-1, 1):
        p.box("shadow", at(s * LONG, TOP / 2, (NEAR + FAR) / 2), (0.004, TOP + 0.2, NEAR - FAR + 0.04), 0)
        p.box("shadow", at(s * 1.37, TOP / 2 + 0.03, NEAR), (1.06, TOP + 0.2, 0.004), 0)
    p.box("shadow", at(0, 2.71, NEAR), (1.70, 0.10, 0.004), 0)
    p.box("crew_slate", at(0, 0.006, (NEAR + FAR) / 2), (LONG * 2, 0.012, NEAR - FAR), 0)
    # The far side: dark to the hip, cream over it, in panels a person could take down; a strip between the two.
    edges = (-1.90, -1.24, -0.52, 0.36, 1.10, 1.90)
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        panel(p, BACK, a + 0.013, b - 0.013, 0.10, 1.16, "crew_slate", seed=k)
        panel(p, BACK, a + 0.013, b - 0.013, 1.19, 1.900, "crew_cream", seed=k + 9)
        panel(p, BACK, a + 0.013, b - 0.013, 2.020, TOP - 0.02, "crew_cream", seed=k + 20, loose=1 if k == 3 else None)
        if k:
            stile(p, BACK, a, 0.10, TOP - 0.02)
    strake(p, BACK, -LONG, LONG, 1.175)
    # The board the hooks are on, a screw either side of each.
    loft(p, "crew_slate", BACK @ at(-1.30, RAIL - 0.005, 0.008, 90), [(0.020, 0.105, 0.006, 0.0), (0.020, 0.105, 0.006, 2.60)], n=3)
    for k in range(9):
        x = PEG + (k - 4) * 0.29
        hook(p, BACK, x, RAIL - 0.008, 0.018)
        for s in (-1, 1):
            nut(p, BACK @ at(x + s * 0.060, RAIL - 0.004, 0.018, 0, FACE), 0.0035)
    # Air, and what runs along under the ceiling: two pipes and a loom, on hangers.
    louvre(p, BACK, 0.73, 2.23, 0.46, 0.20, z=0.011)
    for y, z, t, mat in ((2.345, FAR + 0.085, 0.030, "alu"), (2.275, FAR + 0.070, 0.019, "copper")):
        p.tube(mat, (-LONG, y, z), (LONG, y, z), t, 14)
        for x in (-1.38, -0.44, 0.30, 1.22):
            p.tube("steel", (x, y, z), (x + 0.018, y, z), t + 0.004, 14)
    for x in (-1.37, -0.43, 0.31, 1.23):
        p.box("steel", at(x, 2.310, FAR + 0.026), (0.030, 0.19, 0.030), 0.003)
    # Ceiling, in trays; the one the lamp is in has its glass.
    for a, b in ((-1.90, -1.30), (-0.42, 0.30), (0.30, 1.05), (1.05, 1.90)):
        p.box("crew_cream", at((a + b) / 2, TOP + 0.010, (NEAR + FAR) / 2), (b - a - 0.008, 0.020, NEAR - FAR - 0.010), 0.004)
    w = at(LAMP, TOP, (NEAR + FAR) / 2, 0, FACE + 180)
    for s in (-1, 1):
        p.box("crew_cream", at(LAMP, TOP + 0.010, (NEAR + FAR) / 2 + s * 0.20), (0.872, 0.020, 0.19), 0.004)
    loft(p, "alu", w, [(0.872, 0.21, 0.02, -0.02), (0.872, 0.21, 0.02, 0.006), (0.850, 0.19, 0.02, 0.012)], n=3)
    loft(p, "strip", w, [(0.800, 0.140, 0.02, 0.010), (0.800, 0.140, 0.02, 0.017), (0.780, 0.120, 0.02, 0.021)], n=3)
    # Its two ends: the frame of a door either way, shut, and dark but for its edge.
    for s in (-1, 1):
        x = s * (LONG - 0.06)
        for z in (NEAR - 0.05, FAR + 0.05):
            p.box("crew_grey", at(x, TOP / 2, z), (0.09, TOP, 0.09), 0.012)
        p.box("crew_grey", at(x, TOP - 0.10, (NEAR + FAR) / 2), (0.09, 0.20, NEAR - FAR), 0.012)
        p.box("crew_slate", at(s * (LONG - 0.03), 1.13, (NEAR + FAR) / 2), (0.03, 2.24, NEAR - FAR - 0.14), 0.006)
    # What nobody took down: a strap over a hook, and the loop of a lanyard.
    for k, (x, long, wide) in enumerate(((PEG + 0.58, 0.30, 0.046), (PEG - 0.87, 0.22, 0.034))):
        z = FAR + 0.060
        line = curve([(x - wide, RAIL - long, z + 0.004), (x - wide * 0.8, RAIL - long * 0.5, z), (x - 0.012, RAIL + 0.002, z), (x + 0.012, RAIL + 0.002, z), (x + wide * 0.9, RAIL - long * 0.45, z + 0.004), (x + wide * 0.3, RAIL - long * 1.04, z + 0.008), (x - wide, RAIL - long, z + 0.004)], 0.012)
        p.pipe("strap", line, 0.0042 + 0.001 * k, 0.0, 6)
    del r
    return p.done()


def coat():
    """Long, and for the cold at the lance's end of the hall: cut, hung and let fall as the three by the crew's hall are."""
    x0 = -1.72 + COAT[0] * 0.276  # where coats.py has that hook
    was, quarters.WALL = quarters.WALL, at(PEG - x0, RAIL + 0.012 - 1.915, FAR + 0.010)
    coats.HOOKS["ThroughCoat"] = COAT
    coats.coat("ThroughCoat")
    quarters.WALL = was


def hat():
    """A hard hat on the same hook, over the coat, its crown to the door. 0 is the middle of its rim; z out through the crown."""
    p = Raw("ThroughHat")
    w = at(PEG + 0.012, RAIL + 0.088, FAR + 0.120, -9, -20, 7)
    n, wide, long, high = 56, 0.112, 0.142, 0.150

    def ring(t, off=0.0):
        """Round it at a part `t` of the way from the rim to the top, `off` out from the shell."""
        a = t * math.pi / 2
        k, z = max(0.0, math.cos(a)) ** 0.62, high * math.sin(a) ** 1.05 if t > 0 else 0.0
        out = []
        for i in range(n):
            u = math.tau * i / n
            x, y = math.cos(u), math.sin(u)
            ridge = 0.0045 * max(0.0, 1 - abs(x * wide * k) / 0.012) * min(1, t * 3) + 0.0030 * max(0.0, 1 - abs(abs(x * wide * k) - 0.040) / 0.008) * min(1, t * 3)
            s = 1 + off / 0.13
            out.append(w @ Vector((x * wide * k * s, y * long * k * s, z + ridge + off * math.sin(a))))
        return out
    rows = [ring(k / 16 * 0.985) for k in range(17)]
    inner = [ring(k / 16 * 0.985, -0.0035) for k in range(16, -1, -1)]
    skin(p, "mill_orange", [*rows, *inner], ends=False, loop=True)
    # A brim all round, longer at the brow (down, as it hangs), its lip rolled.
    brim = []
    for off, z in ((0.000, 0.004), (0.55, 0.001), (1.0, -0.006), (1.02, -0.009), (0.98, -0.0095), (0.55, -0.0025), (0.000, 0.000)):
        line = []
        for i in range(n):
            u = math.tau * i / n
            x, y = math.cos(u), math.sin(u)
            far = 0.012 + 0.030 * max(0.0, -y) ** 2.5
            line.append(w @ Vector((x * (wide + far * off), y * (long + far * off), z - 0.010 * off * max(0.0, -y) ** 3)))
        brim.append(line)
    skin(p, "mill_orange", brim, ends=False, loop=True)
    # The band the lamp sits on, the lamp, dead, and its lead over the crown to the back.
    c = w @ at(0, -long * 0.80, 0.070, 0, 52)
    loft(p, "strap", c, [(0.060, 0.040, 0.008, -0.010), (0.060, 0.040, 0.008, 0.010)], n=3)
    p.lathe("steel", c, [(0.027, 0.008), (0.029, 0.012), (0.029, 0.034), (0.026, 0.037), (0.024, 0.034)], 24)
    p.lathe("lamp_dead", c, [(0, 0.031), (0.024, 0.033), (0.024, 0.030)], 24)
    lead = [ring(t, 0.006)[0 if False else (3 * n) // 4] for t in (0.52, 0.66, 0.80, 0.92)] + [ring(t, 0.006)[n // 4] for t in (0.96, 0.80, 0.60, 0.36, 0.12)]
    p.pipe("rubber", curve(lead, 0.012), 0.0032, 0.0, 7)
    for s in (-1, 1):  # slots for muffs, either side
        q = w @ at(s * (wide + 0.001), 0.0, 0.022, 0, 0, 0) @ at(0, 0, 0, 90 * s)
        loft(p, "strap", q, [(0.030, 0.034, 0.005, -0.004), (0.030, 0.034, 0.005, 0.005)], n=2)
    return p.done()


STANDS = {name: [(0, 0, 0, 0)] for name in ("Through", "ThroughCoat", "ThroughHat")}


def eyes():
    """From the hall, through the pane: and a little to every side of that, so that nothing that could be seen is missing."""
    out = [(x, y, z) for x in (-0.45, -0.15, 0.15, 0.45) for y in (1.25, 1.55, 1.85, 2.15) for z in (-0.72, -0.30)]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    start(soft=0.0)
    for make in (way, coat, hat):
        make()
    anodised()
    finish(out, STANDS, tuple(STANDS), PAGES, eyes(), {}, keep=("crew_rust", "crew_moss"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
