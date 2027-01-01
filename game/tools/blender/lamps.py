"""The lamp one makes for oneself: "candle" to the crew. docs/superpowers/specs/2027-01-01-the-lamp.md has who and why.

    blender --background --factory-startup --python tools/blender/lamps.py -- lamps.blend

FIXED: 0 is the floor it stands on, y up; the glass is round (0, 0.395, 0), as mill/mill_lamps.gd has it, and has a coat of its own, which burns.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

from fit import Raw  # noqa: E402
from landing import finish  # noqa: E402
from parts import FACE, pierced, rounded  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {"lamp": (2048, ["Lamp"])}
AIR = ""  # no light of its own in the bake: the game lights it


def hexed(p, w, r=0.0055, h=0.0045, mat="hand_steel"):
    p.lathe(mat, w, [(r * 1.5, 0), (r * 1.5, r * 0.2), (r, r * 0.22)], 12)
    p.lathe(mat, w, [(r, r * 0.2), (r, h), (r * 0.84, h * 1.15), (0, h * 1.15)], 6)


def lamp():
    p = Raw("Lamp")
    random.seed(11)
    # Three feet of rubber on cast toes, a magnet in each: where nothing weighs anything they hold to steel. Wide enough that a knee does not send it over.
    for k in range(3):
        w = at(0, 0, 0, k * 120 + 30)
        p.lathe("rubber", w @ at(0.138, 0, 0), [(0.0, 0.0), (0.0215, 0.0), (0.0240, 0.0030), (0.0225, 0.0150), (0.0190, 0.0185)], 20)
        toe = [(0.050, 0.019), (0.146, 0.019), (0.157, 0.024), (0.157, 0.033), (0.146, 0.040), (0.112, 0.062), (0.050, 0.078)]
        pierced(p, "hand_cast", w, toe, [], 0.026, 0.0035, "hand_cast")
        p.lathe("hand_cast", w @ at(0.138, 0.016, 0), [(0.0195, 0), (0.0205, 0.002), (0.0205, 0.018), (0.0180, 0.0215)], 20)
        hexed(p, w @ at(0.138, 0.0365, 0), 0.0050, 0.0042)
    # The cell, and round it the ribs its heat goes out by: one casting, turned on its outside.
    p.lathe("hand_cast", at(), [(0, 0.026), (0.088, 0.026), (0.094, 0.030), (0.094, 0.052), (0.0875, 0.056), (0.0875, 0.196), (0.094, 0.200), (0.094, 0.214), (0.088, 0.220), (0.0, 0.222)], 40)
    for k in range(30):
        a = k * 12 + 6
        if min(a, 360 - a) < 24:  # the button's plate is here
            continue
        pierced(p, "hand_fins", at(0, 0, 0, a - 90), [(0.085, 0.058), (0.1085, 0.058), (0.1130, 0.064), (0.1130, 0.186), (0.1060, 0.195), (0.085, 0.195)], [], 0.0034, 0.0008, "hand_fins")
    # A flat in front: a plate, a round button a thumb wide, sunk in a ring so that nothing leans on it by chance.
    f = at(0, 0.128, 0.0885)
    pierced(p, "hand_cast", f @ at(0, 0, 0.011), rounded(0.064, 0.118, 0.012, 4), [], 0.026, 0.0025, "hand_cast")
    b = f @ at(0, 0.020, 0.0240, 0, FACE)
    p.lathe("hand_steel", b, [(0.0215, 0), (0.0215, 0.0040), (0.0200, 0.0052), (0.0170, 0.0052), (0.0165, 0.0046), (0.0165, 0.0)], 28)
    p.lathe("hand_red", b, [(0.0155, 0.0), (0.0155, 0.0022), (0.0142, 0.0034), (0.0080, 0.0026), (0, 0.0022)], 24)
    for y in (-0.046, 0.046):
        for x in (-0.021, 0.021):
            hexed(p, f @ at(x, y, 0.0240, 0, FACE), 0.0030, 0.0024)
    # Two bolted terminals under a cap, where the rack used to fill it.
    c = f @ at(0, -0.026, 0.0240, 0, FACE)
    p.lathe("rubber", c, [(0.0150, 0), (0.0150, 0.0035), (0.0135, 0.0050), (0, 0.0055)], 24)
    p.box("rubber", f @ at(0.0, -0.0425, 0.0255), (0.0090, 0.0060, 0.0030), 0.0008, "rubber")
    # The collar over the cell, with its seal, and the dish the glass stands in.
    p.lathe("rubber", at(), [(0.080, 0.2205), (0.0850, 0.2215), (0.0850, 0.2265), (0.080, 0.2275)], 40)
    p.lathe("hand_cast", at(), [(0.070, 0.2260), (0.1010, 0.2260), (0.1040, 0.2290), (0.1040, 0.2420), (0.1005, 0.2460), (0.0660, 0.2520), (0.0610, 0.2570), (0.0565, 0.2900), (0.0540, 0.2920)], 40)
    # Four blades guard the glass, standing edge on to it: so they take next to none of its light. Two of them go on up and are the bail.
    for k in range(4):
        w = at(0, 0, 0, k * 90)
        tall = k % 2 == 0
        top = 0.572 if tall else 0.530
        line = [(0.0640, 0.2440), (0.0985, 0.2440), (0.1000, 0.2600), (0.0960, 0.3000), (0.0960, top - 0.0160), (0.0900 if not tall else 0.0960, top), (0.0740 if tall else 0.0560, top), (0.0740 if tall else 0.0500, 0.5340 if tall else 0.5180), (0.0560, 0.5340) if tall else (0.0600, 0.5120), (0.0560, 0.5060) if tall else (0.0640, 0.5000), (0.0640, 0.4960)]
        slots = [[(0.0760, y), (0.0880, y), (0.0880, y + 0.066), (0.0760, y + 0.066)] for y in (0.300, 0.388)]
        pierced(p, "hand_cast", w, line, slots, 0.0060, 0.0010, "hand_cast")
        for s in (-1, 1):  # its root, cast on to the collar
            p.box("hand_cast", w @ at(0.0810, 0.2490, s * 0.0052), (0.0330, 0.0120, 0.0060), 0.0022, "hand_cast")
    # The glass: frosted, a hand's breadth of it, closed above by a cap that carries its other end.
    p.lathe("lamp_tube", at(), [(0.0480, 0.2880), (0.0500, 0.2900), (0.0505, 0.3000), (0.0505, 0.4900), (0.0500, 0.5000), (0.0480, 0.5020)], 40)
    p.lathe("hand_cast", at(), [(0.0505, 0.4960), (0.0560, 0.4965), (0.0580, 0.4990), (0.0580, 0.5200), (0.0555, 0.5245), (0.0340, 0.5300), (0.0325, 0.5290), (0.0200, 0.5290), (0, 0.5290)], 40)
    p.lathe("rubber", at(), [(0.0505, 0.2880), (0.0555, 0.2885), (0.0560, 0.2930), (0.0508, 0.2960)], 36)
    for k in range(4):
        hexed(p, at(0, 0, 0, k * 90 + 45) @ at(0.0440, 0.5265, 0), 0.0036, 0.0030)
    # The bail: one flat hoop let over the two blades and bolted through, as wide as the widest hand aboard, with a pad where that goes.
    out = [(0.0985, 0.5420), (0.0985, 0.6280), (0.0930, 0.6430), (0.0780, 0.6500)]
    inn = [(0.0560, 0.6260), (0.0690, 0.6210), (0.0735, 0.6100), (0.0735, 0.5420)]
    hoop = [*out, *[(-x, y) for x, y in out[::-1]], *[(-x, y) for x, y in inn[::-1]], *inn]
    pierced(p, "hand_red", at(), hoop, [], 0.0190, 0.0040, "hand_red")
    p.lathe("rubber", at(-0.0500, 0.6380, 0, 0, 0, -90), [(0.0120, 0), (0.0160, 0.0015), (0.0168, 0.0040), (0.0168, 0.0960), (0.0160, 0.0985), (0.0120, 0.1000)], 20)
    for s in (-1, 1):
        for z in (-1, 1):
            hexed(p, at(s * 0.0860, 0.5570, z * 0.0095, 0, 90 * z), 0.0048, 0.0040)
    return p.done()


STANDS = {"Lamp": [(0, 1.0, 0, 0)]}


def main(out):
    start()
    lamp()
    finish(out, STANDS, (), PAGES, [])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
