"""How the metal leaves: a rail of magnets let into the deck, and the slab that hangs over it.

blender --background --factory-startup --python tools/blender/sled.py -- <out.glb>
The rail is drawn in place. The sled is five pieces that fit together about one middle, x along it, its underside where it rides.
What it is after: a tray of superconductor chilled over a rail of permanent magnets. It locks to the rail where it was chilled, so it is
chilled standing on feet, a few centimetres up, and the feet are folded after. The rail wants no power.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import FACE, squared, shell, soften  # noqa: E402
from shapes import Piece, Vector, at, export, start  # noqa: E402

UP = -90
# The run, as mill/mill_run.gd has it: up the aisle past the mouth of every drum, then over to the middle of the door.
LANE, FROM, BENDS, MEETS, TO = -6.3, 21.0, 80.0, 93.0, 95.3
TOP, RIDES = 0.030, 0.065  # the rail's face over the deck, and the sled's underside: the gap is what a real one keeps
LONG, WIDE = 2.40, 1.24
BAR, BAR_LONG = 0.08, 0.45


def run_line(step):
    """Places along the run and which way it goes there."""
    over, on = -LANE, MEETS - BENDS
    turn = 2 * math.atan2(over, on)
    r = on / (2 * math.sin(turn))
    lengths = (BENDS - FROM, r * turn, r * turn, TO - MEETS)
    out, s, whole = [], 0.0, sum(lengths)
    while s <= whole:
        a, q = 0, s
        while a < 3 and q > lengths[a]:
            q -= lengths[a]
            a += 1
        if a == 0:
            out.append((LANE, FROM + q, 0.0))
        elif a == 1:
            t = q / r
            out.append((LANE + r * (1 - math.cos(t)), BENDS + r * math.sin(t), t))
        elif a == 2:
            t = turn - q / r
            out.append((-r * (1 - math.cos(t)), MEETS - r * math.sin(t), t))
        else:
            out.append((0.0, MEETS + q, 0.0))
        s += step
    return out


def run():
    """Two rows of magnet stones, each in an iron trough, flush but for a finger's width. Nothing on it moves."""
    p, r = Piece("Run"), random.Random(5)
    for k, (x, z, t) in enumerate(run_line(0.5)):
        q = at(x, 0, z, math.degrees(t))
        p.box("shadow", q @ at(0, 0.004, 0), (0.62, 0.008, 0.53), 0)
        for s in (-1, 1):
            w = q @ at(s * 0.36, 0, 0)
            p.box("iron", w @ at(0, 0.008, 0), (0.44, 0.030, 0.525), 0)
            gone = r.random() < 0.03
            for u in (-1, 1):
                p.box("iron", w @ at(u * 0.185, 0.020, 0), (0.05, 0.034, 0.525), 0.006)
                if not gone:
                    p.box("ceramic" if (k // 2) % 9 == 0 and s > 0 else "steel", w @ at(u * 0.077, 0.018, 0), (0.142, 0.024, 0.488), 0.006)
            # A century of what iron things shed: washers and screws, stood on edge where the pull holds them up.
            if r.random() < 0.34:
                for _ in range(r.randint(1, 3)):
                    e = w @ at(r.uniform(-0.15, 0.15), TOP + 0.013, r.uniform(-0.22, 0.22), r.uniform(-14, 14), 0, 90)
                    if r.random() < 0.6:
                        p.lathe("oxide", e, [(0.006, -0.002), (0.014, -0.002), (0.014, 0.002), (0.006, 0.002)], 10)
                    else:
                        p.lathe("steel", e @ at(0, 0, 0, 0, 0, 90), [(0, -0.012), (0.008, -0.012), (0.008, -0.006), (0.004, -0.006), (0.004, 0.018), (0, 0.018)], 8)
        if k % 6 == 0:  # a tie across, with the paces cut in it
            p.box("frame", q @ at(0, 0.012, 0.25), (1.22, 0.026, 0.09), 0.008)
    # Where it starts and where it stops: a low stop, bruised.
    for x, z, s in ((LANE, FROM - 0.12, 1), (0.0, TO + 0.10, -1)):
        p.slab("frame", at(x, 0.0, z, 90 * s), soften([(-0.12, 0), (0.16, 0), (0.10, 0.20), (0.02, 0.30), (-0.12, 0.30)], 0.03), 1.10, 0.02)
        shell(p, "rubber", at(x, 0.20, z + s * 0.10, 0 if s > 0 else 180, -14), (0.84, 0.13, 0.05), 0.05, 0.015)
    p.done()


MARKS = json.loads((Path(__file__).resolve().parents[2] / "assets/marks/sled.json").read_text(encoding="utf8"))  # drawn by tools/marks.py


def label(p, w, name, high, round_=0.0, r=0.0):
    """What is painted or rubbed on it, out of the sled's own sheet, facing +z of `w`. With `r` it is laid round a bar of that radius that lies along x,
    `round_` degrees of it."""
    u0, v0, u1, v1, shape = MARKS[name]
    uv, wide, n = p.bm.loops.layers.uv.verify(), high * shape, 8 if r else 1
    rows = []
    for k in range(n + 1):
        t = k / n
        a = math.radians((t - 0.5) * round_)
        y, z = (r * math.sin(a), r * math.cos(a)) if r else ((t - 0.5) * high, 0.0)
        rows.append((t, [p.bm.verts.new(w @ Vector((s * wide / 2, y, z))) for s in (-1, 1)]))
    for (s, a), (t, b) in zip(rows, rows[1:]):
        f = p.bm.faces.new((a[0], a[1], b[1], b[0]))
        f.material_index, f.smooth = p._slot("mark"), bool(r)
        c = f.calc_center_median()
        p.inward.append((f, c * 2 - w.translation if r else w @ Vector((0, 0, 1))))
        for l, (i, j) in zip(f.loops, ((0, s), (1, s), (1, t), (0, t))):
            l[uv].uv = (u0 + (u1 - u0) * i, v0 + (v1 - v0) * j)


def sled():
    """No wheels. Two sealed trays of cold underneath, a keel between them with the mouth they are filled by, and a bed of two plates."""
    # The trays: vacuum round them, so black, plain and thick, with a thin pale window below that the field goes through.
    p = Piece("SledCell")
    p.slab("iron", at(0, 0.150, 0, 0, UP), squared(1.10, 1.12, 0.10, 0.03), 0.13, 0.022)
    p.slab("ceramic", at(0, RIDES + 0.012, 0, 0, UP), squared(1.02, 1.04, 0.09, 0.03), 0.024, 0.006)
    for s in (-1, 1):
        for x in (-0.30, 0.30):
            shell(p, "liner_dark", at(x, 0.150, s * 0.562, 0 if s > 0 else 180), (0.42, 0.075, 0.014), 0.03, 0.005)
        p.lathe("steel", at(0, 0.150, s * 0.560, 0 if s > 0 else 180, FACE), [(0, 0), (0.030, 0), (0.030, 0.016), (0.020, 0.022), (0, 0.022)], 16)
    p.done()

    p = Piece("SledKeel")
    for s in (-1, 1):  # two long members, turned up into a buffer beam at each end
        p.box("frame", at(0, 0.262, s * 0.52), (LONG - 0.16, 0.085, 0.12), 0.02)
        p.slab("frame", at(s * (LONG / 2 - 0.05), 0.235, 0, 90), soften([(-0.60, -0.10), (0.60, -0.10), (0.62, 0.02), (0.56, 0.16), (-0.56, 0.16), (-0.62, 0.02)], 0.04), 0.13, 0.025)
        for z in (-0.36, 0.36):  # both ends bruised at one height, from the door
            shell(p, "steel", at(s * (LONG / 2 + 0.02), 0.255, z, 90 * s), (0.34, 0.15, 0.03), 0.05, 0.010)
            p.lathe("shadow", at(s * (LONG / 2 + 0.036), 0.26, z + 0.06 * s, 90 * s, FACE), [(0, 0), (0.035, 0), (0.05, 0.001), (0, 0.002)], 12)
    for x in (-0.58, 0.0, 0.58):
        p.box("frame", at(x, 0.255, 0), (0.12, 0.06, 1.02), 0.015)
    # The cold goes round by this; its mouth looks out at the middle of one side, with the burn it has had there every morning.
    p.pipe("bone", [(-0.62, 0.262, 0.0), (-0.12, 0.262, 0.0), (0.0, 0.262, 0.12), (0.0, 0.262, 0.60)], 0.042, 0.10, 16)
    p.pipe("bone", [(0.62, 0.262, 0.0), (0.12, 0.262, 0.0), (0.0, 0.262, 0.12)], 0.042, 0.10, 16)
    shell(p, "liner", at(0, 0.262, 0.585), (0.34, 0.20, 0.05), 0.09, 0.014)
    f = at(0, 0.262, 0.612, 0, FACE)
    p.lathe("bone", f, [(0.052, -0.02), (0.088, -0.01), (0.090, 0.006), (0.078, 0.020), (0.052, 0.022), (0.046, 0.010), (0.046, -0.03)], 32)
    p.lathe("shadow", f, [(0.047, -0.02), (0, -0.02)], 20)
    p.lathe("bronze", f, [(0, -0.018), (0.020, -0.018), (0.016, 0.008), (0, 0.010)], 14)
    p.done()

    for name, s in (("SledLeft", -1), ("SledRight", 1)):
        p = Piece(name)
        # Half of one thick sealed slab, blunt at the nose: it was built to be hit.
        body = [(0.006, 0.205), (1.10, 0.205), (1.225, 0.245), (1.262, 0.30), (1.240, 0.365), (1.150, 0.402), (0.006, 0.402)]
        p.slab("hull", at(0, 0, 0), soften([(s * x, y) for x, y in (body if s > 0 else body[::-1])], 0.03), WIDE, 0.045)
        shell(p, "oxide" if s < 0 else "ceramic", at(s * 1.252, 0.302, 0, 90 * s), (0.92, 0.085, 0.030), 0.035, 0.012)
        for z in (-1, 1):  # skirts, that keep the grit out of the gap; one has been changed
            w = at(s * 0.52, 0.180, z * 0.622, 0 if z > 0 else 180)
            shell(p, "steel" if (s, z) == (1, 1) else "liner_dark", w @ at(0, 0, -0.012), (0.66, 0.200, 0.006), 0.012, 0.002)
            for x, y in [(x, y) for x in (-0.300, 0.300) for y in (-0.075, 0.005)] + [(x + d, -0.035) for x in (-0.185, 0.185) for d in (-0.030, 0.030)]:
                p.lathe("steel", w @ at(x, y, -0.009 if abs(x) > 0.25 else -0.003, 0, FACE), [(0.0075, 0), (0.0075, 0.007), (0.0064, 0.008), (0, 0.008)], 6)
            # What it is drawn by: a bar bent out from the slab and sleeved, where a hand finds it without looking.
            p.pipe("steel", [w @ Vector(q) for q in ((-0.185, -0.035, -0.009), (-0.185, -0.035, 0.030), (-0.185, 0.045, 0.052), (0.185, 0.045, 0.052), (0.185, -0.035, 0.030), (0.185, -0.035, -0.009))], 0.0095, 0.026, 12)
            p.lathe("red", w @ at(0, 0.045, 0.052, 0, 0, 90), [(0.0095, -0.128), (0.0135, -0.127), (0.0140, -0.124), (0.0140, 0.124), (0.0135, 0.127), (0.0095, 0.128)], 16)
            for x in (-0.185, 0.185):
                shell(p, "steel", w @ at(x, -0.035, -0.006), (0.088, 0.044, 0.006), 0.006, 0.001)  # a foot for each end, bolted through the plate, and its weld
                p.lathe("steel", w @ at(x, -0.035, -0.003, 0, FACE), [(0.0150, 0), (0.0095, 0.0060)], 14)
            k = (s > 0) * 2 + (z > 0)  # what hands have done: grease on the sleeve and about it, the plate rubbed bright below, and it says so above
            label(p, w @ at(0.012 - 0.008 * k, 0.045, 0.052), f"held{k}", 0.088, 250, 0.0146)
            label(p, w @ at(0.0, 0.020, -0.0082), f"held{3 - k}", 0.150)
            label(p, w @ at(0.03 - 0.02 * k, -0.062, -0.0076), f"rubbed{k % 2}", 0.058)
            label(p, at(s * 0.52, 0.304, z * (WIDE / 2 + 0.0014), 0 if z > 0 else 180), f"lift{k // 2 ^ k % 2}", 0.058)
            p.box("iron", at(s * 1.02, 0.45, z * 0.575), (0.12, 0.13, 0.045), 0.015)  # a stake, to keep a load on
        for x in (0.14, 0.42, 0.70, 0.98):  # low ribs bars lie across, worn bright
            p.slab("steel", at(s * x, 0.398, 0), soften([(-0.036, 0), (0.036, 0), (0.026, 0.038), (-0.026, 0.038)], 0.008), 1.02, 0.008)
        # The count, rubbed out and written over.
        rnd = random.Random(3 + s)
        for k in range(6):
            q = at(s * 0.56 + (k - 2.5) * 0.030, 0.4025, rnd.uniform(-0.03, 0.03) + 0.36, 0, UP) @ at(0, 0, 0, 0, 0, rnd.uniform(-9, 9) - (50 if k == 4 else 0))
            shell(p, "bone", q, (0.008, 0.14 if k != 4 else 0.20, 0.0015), 0.003, 0)
        p.done()

    # One of its four feet, hung from its own hinge at 0. Down, the sled stands just as high as it will ride.
    p = Piece("SledFoot")
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0, -0.05), (0.026, -0.05), (0.026, 0.05), (0, 0.05)], 16)
    p.slab("accent", at(0, 0, 0), soften([(-0.032, 0.03), (0.032, 0.03), (0.024, -0.20), (0.060, -0.232), (-0.060, -0.232), (-0.024, -0.20)], 0.01), 0.055, 0.008)
    p.done()


def bars():
    """Twelve bars off the cold face, banded: grey, square-cut, with the ring of every pull still on them."""
    p, r = Piece("Bars"), random.Random(12)
    for i in range(4):
        for j in range(3):
            x, y = (i - 1.5) * (BAR + 0.004), BAR / 2 + j * (BAR + 0.002)
            q, o = at(x, y, r.uniform(-0.012, 0.012), 0, FACE), r.uniform(0, 0.03)
            line = [(0, -BAR_LONG / 2), (BAR / 2 - 0.004, -BAR_LONG / 2), (BAR / 2, -BAR_LONG / 2 + 0.004)]
            for k in range(1, 9):
                h = -BAR_LONG / 2 + k * 0.048 + o
                line += [(BAR / 2, h - 0.004), (BAR / 2 - 0.0022, h), (BAR / 2, h + 0.004)]
            line += [(BAR / 2, BAR_LONG / 2 - 0.004), (BAR / 2 - 0.004, BAR_LONG / 2), (0, BAR_LONG / 2)]
            p.lathe("steel", q, line, 18)
    w, h = 4 * (BAR + 0.004) + 0.006, 3 * (BAR + 0.002) + 0.004
    for z in (-0.13, 0.13):
        for s in (-1, 1):
            p.box("frame", at(s * w / 2, h / 2, z), (0.005, h, 0.030), 0)
            p.box("frame", at(0, h / 2 + s * h / 2, z), (w, 0.005, 0.030), 0)
        p.box("steel", at(0.05, h + 0.006, z), (0.05, 0.012, 0.038), 0.003)
    p.done()


def flask():
    """What cold is carried in: a tall double-walled bottle in a cage, with a loose cap that lets it breathe. Its middle is at 0."""
    p = Piece("Flask")
    p.lathe("ceramic", at(), [(0, -0.29), (0.125, -0.29), (0.150, -0.265), (0.155, -0.22), (0.155, 0.10), (0.140, 0.16), (0.085, 0.205), (0.050, 0.225), (0.046, 0.285), (0, 0.285)], 40)
    p.lathe("bone", at(), [(0.046, 0.268), (0.062, 0.272), (0.064, 0.300), (0.052, 0.318), (0.018, 0.324), (0.014, 0.345), (0, 0.347)], 28)
    for y in (-0.255, 0.075):
        p.lathe("frame", at(0, y, 0), [(0.156, -0.016), (0.172, -0.014), (0.172, 0.014), (0.156, 0.016)], 36)
    for k in range(3):
        a = math.radians(k * 120 + 30)
        c, s = math.cos(a), math.sin(a)
        p.pipe("frame", [(0.168 * c, -0.31, 0.168 * s), (0.168 * c, 0.12, 0.168 * s), (0.120 * c, 0.27, 0.120 * s)], 0.011, 0.06, 10)
    p.lathe("frame", at(0, 0.272, 0), [(0.112, -0.012), (0.124, -0.012), (0.128, 0.0), (0.124, 0.012), (0.112, 0.012), (0.108, 0.0), (0.112, -0.012)], 36)
    for s in (-1, 1):  # grips, padded, one worn through
        p.pipe("rubber" if s > 0 else "steel", [(s * 0.170, -0.06, 0.0), (s * 0.215, -0.04, 0.0), (s * 0.215, 0.05, 0.0), (s * 0.170, 0.07, 0.0)], 0.014, 0.03, 12)
    p.done()

    # Where it stands to be filled: a cup in the deck beside the rack, with a nozzle bent over it.
    p = Piece("FlaskStand")
    p.lathe("frame", at(), [(0, 0), (0.27, 0), (0.27, 0.05), (0.24, 0.09), (0.195, 0.09), (0.185, 0.05), (0, 0.05)], 40)
    p.pipe("bone", [(0, 0, -0.36), (0, 0.95, -0.36), (0, 1.02, -0.18), (0, 0.98, 0.0), (0, 0.84, 0.0)], 0.046, 0.14, 18)
    for y in (0.22, 0.60):
        p.lathe("iron", at(0, y, -0.36), [(0.046, -0.03), (0.062, -0.026), (0.062, 0.026), (0.046, 0.03)], 20)
    p.lathe("bronze", at(0, 0.84, 0), [(0.030, 0.03), (0.036, 0.0), (0.024, -0.05), (0.018, -0.05), (0.018, 0.02)], 18)
    p.slab("frame", at(0, 0.0, -0.36), soften([(-0.13, 0), (0.13, 0), (0.09, 0.10), (-0.09, 0.10)], 0.02), 0.22, 0.02)
    p.done()


if __name__ == "__main__":
    start(soft=0.02)
    run(), sled(), bars(), flask()
    export(sys.argv[sys.argv.index("--") + 1], marks=True)
