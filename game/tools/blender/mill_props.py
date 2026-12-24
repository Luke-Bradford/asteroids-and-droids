"""Everything in the mill hall that can be used, carried, cut up or ground down.

blender --background --python tools/blender/mill_props.py -- <out.glb>
Machines stand on y = 0 and face +z. Things that are carried are centred on their weight.

A machine is bolted down and everything that leaves it ends in the deck, a wall or another
machine. How they are told apart at a glance: teal is what drives, orange is what burns, off-white is
cover, slate is frame, red is for hands. A round hole with a collar takes a cable; a deep dark
bay with a round seat in it takes a part, and the parts carry the same amber as its light.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mathutils import Vector  # noqa: E402

from parts import (FACE, Painted, bar, bezel, flame, flex, gauge, gland, grab, hatch, isolator, joint, knob,  # noqa: E402
                   loft, louvres, pod, roll, rounded, screws, shell, skin, up)
from shapes import aim, at, export, start  # noqa: E402

Piece = Painted  # everything here is made of these


def ring(p, mat, where, r, thick, n=28, sides=8):
    """A hoop lying in x and z round `where`."""
    rows = [[where @ Vector(((r + thick * math.cos(b)) * math.cos(a), thick * math.sin(b), (r + thick * math.cos(b)) * math.sin(a))) for b in [j * math.tau / sides for j in range(sides)]]
            for a in [k * math.tau / n for k in range(n)]]
    skin(p, mat, rows, loop=True, smooth=True)


def feet(p, xs, zs, w=0.16):
    for x in xs:
        for z in zs:
            p.lathe("steel", at(x, 0, z), [(0, 0), (w / 2, 0), (w / 2, 0.02), (0.022, 0.035), (0.022, 0.12), (0, 0.12)], 16)


def arc(r0, r1, a0, a1, n=8):
    """The outline of a piece of a flat ring, degrees from +x."""
    turn = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [(r1 * math.cos(a), r1 * math.sin(a)) for a in turn] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(turn)]


def port(p, x, y, z, yaw=0.0, wide=0.165):
    """The dark seat a socket is let into, its face at z. The socket itself is a piece of its own."""
    w = at(x, y, z, yaw)
    pod(p, "shell_dark", w @ at(0, 0, -0.03), (wide, wide, 0.03), wide * 0.36, 0.008, 0.001, 5, 3)


def seat(p, x, y, back, front):
    """What a part plugs onto: two curved cheeks, with room between for the part. The amber light sits on their ends."""
    for a in (0, 180):
        p.slab("steel", at(x, y, (back + front) / 2, 0, 0, a), arc(0.0515, 0.071, -44, 44), front - back, 0.004)


def anchor(p, x, y, z, r=0.034):
    """An anchor bolt: a round washer, a nut and the end of the stud."""
    p.lathe("steel", at(x, y, z), [(0, 0), (r, 0), (r, 0.006), (r * 0.72, 0.010), (0, 0.010)], 18)
    p.lathe("steel", at(x, y, z), [(r * 0.62, 0.008), (r * 0.62, 0.028), (r * 0.50, 0.033), (0, 0.033)], 6)
    p.lathe("steel", at(x, y, z), [(r * 0.30, 0.03), (r * 0.30, 0.046), (0, 0.048)], 10)


def plinth(p, x, z, wide, deep, high=0.12, each=0.9):
    """A cast block to stand a machine on, inside a steel kerb with yellow corners, bolted to the deck at `x`, `z`."""
    w = up(x, 0, z)
    loft(p, "plinth", w, [(wide - 0.12, deep - 0.12, 0.10, 0), (wide - 0.12, deep - 0.12, 0.10, high - 0.016)])
    bezel(p, "frame", w, (wide, deep, 0.14), (wide - 0.13, deep - 0.13, 0.09), high, 0.026, lip=0.010)
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = w @ at(sx * (wide / 2 - 0.16), sz * (deep / 2 - 0.16), 0, 0, 0, {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(sx, sz)])
            p.slab("line", c @ at(0.02, 0.02, high * 0.48), [(0.144 * math.cos(t), 0.144 * math.sin(t)) for t in [math.pi / 2 * k / 6 for k in range(7)]] + [(-0.10, 0.144), (-0.10, 0.02), (0.02, 0.02), (0.02, -0.10), (0.144, -0.10)], high * 0.80, 0.006)
            anchor(p, x + sx * (wide / 2 - 0.22), high - 0.018, z + sz * (deep / 2 - 0.22))
    for k in range(1, max(2, round(wide / each))):
        for sz in (-1, 1):
            anchor(p, x - wide / 2 + k * wide / max(2, round(wide / each)), high - 0.018, z + sz * (deep / 2 - 0.13), 0.028)


def sleeve(p, x, z, r, y=0.0):
    """Where a pipe of radius r goes down through the deck: a bolted flange and a rubber collar."""
    p.lathe("steel", at(x, y, z), [(r, 0), (r * 1.75, 0), (r * 1.80, 0.006), (r * 1.80, 0.016), (r * 1.70, 0.024), (r, 0.024)], 28)
    p.bolts("steel", [at(x + r * 1.5 * math.cos(q), y + 0.022, z + r * 1.5 * math.sin(q)) for q in [k * math.tau / 6 + 0.3 for k in range(6)]], max(0.010, r * 0.13), 0.016)
    p.lathe("rubber", at(x, y, z), [(r * 1.28, 0.022), (r * 1.26, 0.045), (r * 1.10, 0.062), (r, 0.064)], 24)


# --- power -----------------------------------------------------------------------------------

def socket():
    """A port for a cable: a steel collar, a dark throat, three keyed pins. Its lit ring is a piece of its own."""
    p = Piece("Socket")
    w = at(0, 0, 0, 0, FACE)
    p.lathe("rubber", w, [(0, 0), (0.0670, 0), (0.0670, 0.008), (0.063, 0.011), (0, 0.011)], 30)
    p.lathe("steel", w, [(0.0640, 0.010), (0.0655, 0.014), (0.0655, 0.025), (0.0640, 0.030), (0.0515, 0.030), (0.0490, 0.027), (0.0445, 0.010), (0, 0.010)], 32)
    p.lathe("shadow", w, [(0.0435, 0.0112), (0, 0.0112)], 24)
    for k in range(3):
        a = k * math.tau / 3 + math.pi / 2
        p.lathe("bronze", at(0.021 * math.cos(a), 0.021 * math.sin(a), 0, 0, FACE), [(0.0075, 0.010), (0.0075, 0.026), (0.005, 0.029), (0, 0.029)], 12)
    p.done()
    p = Piece("SocketRing")
    p.lathe("seam", w, [(0.0545, 0.0290), (0.0555, 0.0335), (0.0575, 0.0350), (0.0615, 0.0350), (0.0635, 0.0335), (0.0645, 0.0290)], 36)
    p.done()


def plug():
    """The end of a cable: a fat moulded grip, a locking collar and a bare nose. The nose points to -z."""
    p = Piece("Plug")
    w = at(0, 0, 0, 0, -FACE)
    p.lathe("rubber", w, [(0, -0.16), (0.014, -0.16), (0.018, -0.150), (0.0165, -0.142), (0.0215, -0.132), (0.0195, -0.123), (0.0255, -0.112), (0.0235, -0.103), (0.031, -0.090), (0.036, -0.074), (0.0365, -0.060), (0.0335, -0.045), (0.0335, 0.010), (0.038, 0.020), (0.036, 0.030), (0, 0.030)], 26)
    for k in range(6):
        pod(p, "rubber", at(0, 0, 0, 0, 0, k * 60) @ at(0, 0.030, 0.017, 0, -90), (0.020, 0.056, 0.0125), 0.009, 0.005, 0.001, 3, 3)
    p.lathe("accent", w, [(0.034, 0.022), (0.044, 0.024), (0.0465, 0.029), (0.0465, 0.050), (0.0440, 0.056), (0.030, 0.058)], 28)
    for k in range(3):
        p.box("shell_dark", at(0, 0, 0, 0, 0, k * 120 + 30) @ at(0, 0.0455, -0.040), (0.012, 0.005, 0.017), 0.0015)
    p.lathe("bronze", w, [(0.030, 0.055), (0.030, 0.092), (0.026, 0.098), (0, 0.098)], 22)
    p.lathe("seam", w, [(0.0395, 0.0565), (0.0445, 0.0590), (0.0440, 0.0625), (0.0370, 0.0635)], 26)
    p.done()


def cell():
    """An isotope cell: a slug that has been warm for a century, in a cage of thick fins."""
    p = Piece("Cell")
    b = at(0, 0, 0, 22.5)
    # Bolted to the deck, and held to the wall 0.95 behind by a yoke; its heavy lead goes into the same wall.
    loft(p, "frame", up(), [(0.98, 0.98, 0.20, 0), (1.02, 1.02, 0.22, 0.010), (1.02, 1.02, 0.22, 0.030), (0.98, 0.98, 0.20, 0.046)], n=1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            anchor(p, sx * 0.385, 0.042, sz * 0.385)
    pod(p, "frame", at(0, 0.66, -0.95), (1.02, 0.62, 0.06), 0.16, 0.018, n=1)
    screws(p, at(0, 0.66, -0.89), [(sx * 0.44, sy * 0.20) for sx in (-1, 1) for sy in (-1, 1)], 0.018)
    for s in (-1, 1):
        p.pipe("frame", [(s * 0.36, 0.62, -0.92), (s * 0.40, 0.62, -0.50), (s * 0.40, 0.62, 0.02)], 0.050, 0.16, 16)
        p.lathe("frame", at(s * 0.36, 0.62, -0.895, 0, FACE), [(0, 0), (0.090, 0), (0.090, 0.018), (0.060, 0.034), (0, 0.034)], 22)
        pod(p, "frame", at(s * 0.385, 0.62, 0, 0), (0.075, 0.16, 0.05), 0.025, 0.014)
    flex(p, [(0, 0.24, -0.33), (0, 0.24, -0.50), (0, 0.34, -0.70), (0, 0.56, -0.80), (0, 0.60, -0.885)], 0.052, sides=16)
    p.lathe("frame", b, [(0, 0.04), (0.40, 0.04), (0.435, 0.07), (0.435, 0.125), (0.40, 0.165), (0.34, 0.18), (0, 0.18)], 8, 0.010)
    p.lathe("shell_dark", at(), [(0, 0.17), (0.31, 0.17), (0.33, 0.19), (0.33, 0.225), (0.30, 0.245), (0, 0.245)], 40)
    p.lathe("ceramic", at(), [(0, 0.24), (0.17, 0.24)] + [q for y in (0.255, 0.47, 0.685) for q in ((0.205, y), (0.218, y + 0.015), (0.218, y + 0.165), (0.205, y + 0.18), (0.175, y + 0.185), (0.175, y + 0.21))] + [(0.17, 0.92), (0, 0.92)], 40)
    for y in (0.45, 0.665):
        p.lathe("window", at(0, y, 0), [(0.179, -0.012), (0.184, 0), (0.179, 0.012)], 40)
    fin = [(0.215, 0.24), (0.335, 0.24), (0.362, 0.27), (0.365, 0.70), (0.345, 0.81), (0.30, 0.90), (0.24, 0.935), (0.215, 0.935)]
    for k in range(14):
        p.slab("motor", at(0, 0, 0, k * 360 / 14 + 360 / 28), fin, 0.026, 0.010)
    for y in (0.62,):
        p.lathe("frame", at(0, y, 0), [(0.345, -0.022), (0.372, -0.022), (0.380, -0.012), (0.380, 0.012), (0.372, 0.022), (0.345, 0.022)], 44)
    p.lathe("accent", at(0, 0.925, 0), [(0, 0), (0.255, 0), (0.272, 0.018), (0.272, 0.05), (0.250, 0.085), (0.19, 0.12), (0.12, 0.14), (0, 0.145)], 40)
    p.lathe("shell_dark", at(0, 1.06, 0), [(0, 0), (0.105, 0), (0.105, 0.03), (0.09, 0.045), (0, 0.045)], 28)
    p.bolts("steel", [at(0.225 * math.cos(a), 0.988, 0.225 * math.sin(a)) for a in [k * math.tau / 8 + 0.2 for k in range(8)]], 0.017, 0.022)
    p.pipe("line", [(-0.105, 1.07, 0), (-0.105, 1.235, 0), (0.105, 1.235, 0), (0.105, 1.07, 0)], 0.022, 0.09, 12)
    # The outlet: a box on the front with a port and a small dark screen.
    pod(p, "frame", at(0.0, 0.365, 0.24), (0.44, 0.33, 0.14), 0.07, 0.03)
    pod(p, "liner", at(0.0, 0.375, 0.375), (0.38, 0.27, 0.055), 0.055, 0.018)
    port(p, -0.08, 0.36, 0.4305, wide=0.158)
    pod(p, "shell_dark", at(0.10, 0.44, 0.425), (0.125, 0.085, 0.012), 0.018, 0.005, 0.001, 4, 3)
    p.box("screen", at(0.10, 0.44, 0.436), (0.098, 0.058, 0.004), 0)
    louvres(p, at(0.10, 0.325, 0.429), 0.10, 0.07, 3)
    p.done()


def panel():
    """A switch panel for a wall: a thick tub, and let into it a hooded screen, a deep bay for a fuse, a lever and two ports."""
    p = Piece("Panel")
    pod(p, "frame", at(0, 1.05, 0), (0.86, 1.36, 0.05), 0.12, 0.02)
    screws(p, at(0, 1.05, 0.05), [(sx * 0.385, sy * y) for sx in (-1, 1) for sy in (-1, 1) for y in (0.22, 0.52)], 0.011)
    pod(p, "shell_dark", at(0, 1.05, 0.04), (0.72, 1.22, 0.11), 0.08, 0.01)
    bezel(p, "motor", at(0, 1.05, 0.048), (0.79, 1.29, 0.13), (0.665, 1.145, 0.075), 0.205, 0.045)
    # The screen, sunk under a hood.
    bezel(p, "shell_dark", at(0, 1.4425, 0.14), (0.652, 0.345, 0.055), (0.50, 0.235, 0.030), 0.125, 0.018, (0, -0.0225), lip=0.016)
    p.box("shadow", at(0, 1.42, 0.205), (0.52, 0.25, 0.02), 0)
    p.box("screen", at(0, 1.42, 0.217), (0.492, 0.227, 0.004), 0)
    loft(p, "liner", at(0, 1.625, 0.06), [(0.70, 0.10, 0.045, 0, 0, -0.01), (0.74, 0.115, 0.05, 0.02, 0, -0.008), (0.74, 0.11, 0.05, 0.16, 0, -0.004), (0.71, 0.085, 0.04, 0.235, 0, -0.014), (0.67, 0.062, 0.030, 0.268, 0, -0.022), (0.62, 0.036, 0.017, 0.280, 0, -0.026)], n=6)
    for s in (-1, 1):
        clampish(p, s * 0.345, 1.42, 0.245)
    # The fuse bay: a deep dark well with two bronze jaws and a round seat.
    bezel(p, "liner", at(-0.17, 1.02, 0.14), (0.305, 0.465, 0.065), (0.185, 0.395, 0.045), 0.150, 0.028, lip=0.012)
    p.box("shadow", at(-0.17, 1.02, 0.148), (0.20, 0.41, 0.012), 0)
    seat(p, -0.17, 1.02, 0.15, 0.3185)
    for y in (-0.118, 0.118):
        for s in (-1, 1):
            p.slab("bronze", at(-0.17, 1.02 + y, 0.215, 0, FACE), [(s * 0.060, -0.065), (s * 0.074, -0.065), (s * 0.074, 0.055), (s * 0.052, 0.075), (s * 0.048, 0.060), (s * 0.060, 0.040)][::s], 0.030, 0.003)
        p.box("bronze", at(-0.17, 1.02 + y, 0.160), (0.13, 0.034, 0.014), 0.004)
    # The lever's plate: orange, slotted, with a cheek each side of the pivot.
    pod(p, "accent", at(0.165, 1.02, 0.14), (0.315, 0.465, 0.105), 0.065, 0.024)
    pod(p, "shadow", at(0.18, 1.02, 0.2435), (0.058, 0.325, 0.003), 0.028, 0.001, 0.0005)
    for s in (-1, 1):
        p.slab("frame", at(0.18 + s * 0.044, 1.02, 0.258, 90), [(0.030, -0.052), (0.030, 0.052)][::-1] + [(-0.030 * math.cos(t), 0.034 * math.sin(t)) for t in [math.pi / 2 * (k / 4 - 1) for k in range(9)]], 0.022, 0.006)
    p.lathe("ceramic", at(0.18, 1.222, 0.244, 0, FACE), [(0, 0), (0.014, 0), (0.014, 0.003), (0, 0.004)], 18)
    p.lathe("shell_dark", at(0.18, 0.818, 0.244, 0, FACE), [(0, 0), (0.014, 0), (0.014, 0.003), (0, 0.004)], 18)
    screws(p, at(0.165, 1.02, 0.245), [(sx * 0.118, sy * 0.195) for sx in (-1, 1) for sy in (-1, 1)], 0.008)
    # The ports, and a vent beside them.
    pod(p, "liner", at(0, 0.632, 0.14), (0.652, 0.288, 0.0905), 0.055, 0.020)
    for x in (0.26, 0.05):
        port(p, x, 0.72, 0.240, wide=0.140)
    louvres(p, at(-0.20, 0.64, 0.231), 0.19, 0.17, 5)
    knob(p, at(0.05, 0.560, 0.230), 0.012, "line", "shell_dark")
    knob(p, at(0.12, 0.560, 0.230), 0.012, "shell_dark", "shell_dark")
    # Two conduits down into the deck, strapped to a foot that ties the case to the floor.
    for x in (-0.20, 0.20):
        p.lathe("steel", at(x, 0.418, 0.125, 0, 0, 180), [(0, -0.004), (0.078, -0.004), (0.080, 0.016), (0.066, 0.030), (0.062, 0.060), (0.050, 0.070), (0, 0.070)], 24)
        p.tube("frame", (x, 0.40, 0.125), (x, 0.0, 0.125), 0.044, 20)
        sleeve(p, x, 0.125, 0.044)
    pod(p, "frame", at(0, 0.235, 0.0), (0.62, 0.10, 0.060), 0.03, 0.012)
    for x in (-0.20, 0.20):
        p.slab("steel", at(x, 0.235, 0.125, 0, FACE), arc(0.0435, 0.054, -5, 185, 12), 0.060, 0.004)
        p.box("steel", at(x, 0.235, 0.085), (0.105, 0.060, 0.085), 0.010)
    p.done()

    p = Piece("PanelLid")  # shuts the fuse bay of a panel that needs no fuse; goes where the panel goes
    pod(p, "liner", at(-0.17, 1.02, 0.286), (0.255, 0.425, 0.030), 0.052, 0.014)
    pod(p, "frame", at(-0.17, 1.11, 0.314), (0.17, 0.12, 0.010), 0.03, 0.005, 0.001)
    screws(p, at(-0.17, 1.02, 0.316), [(sx * 0.095, sy * 0.18) for sx in (-1, 1) for sy in (-1, 1)], 0.007)
    grab(p, at(-0.17, 0.93, 0.315), 0.13, 0.035, 0.010)
    p.done()

    p = Piece("Stand")
    # A pair of thick steel posts on bolted shoes, each braced from behind, tied together and plated between.
    for s in (-1, 1):
        x = s * 0.375
        loft(p, "frame", up(x, 0, -0.20), [(0.24, 0.76, 0.05, 0), (0.26, 0.78, 0.06, 0.008), (0.26, 0.78, 0.06, 0.026), (0.24, 0.76, 0.05, 0.036)], n=3)
        for z in (-0.52, -0.33, 0.12):
            anchor(p, x + s * 0.082, 0.034, z)
            anchor(p, x - s * 0.082, 0.034, z)
        loft(p, "frame", up(x, 0.03, -0.08), [(0.135, 0.145, 0.035, 0), (0.135, 0.145, 0.035, 2.12), (0.11, 0.12, 0.03, 2.135)], n=4)
        p.slab("frame", at(x, 0, -0.08, 90), [(-0.17, 0.03), (0.06, 0.03), (0.06, 0.30), (-0.06, 0.30)], 0.034, 0.008)
        brace = aim((x, 0.02, -0.54), (x, 1.30, -0.10))
        loft(p, "frame", brace @ at(0, 0, 0, 0, -90), [(0.085, 0.10, 0.025, -0.67), (0.085, 0.10, 0.025, 0.67)], n=4)
        p.slab("frame", at(x, 0, -0.50, 90), [(-0.05, 0.03), (0.13, 0.03), (0.05, 0.24), (-0.06, 0.24)], 0.120, 0.014)
    for y in (0.33, 1.05, 1.86):
        bar(p, "frame", at(0, y, -0.085), (0.66, 0.12, 0.10), 0.022)
    pod(p, "liner", at(0, 1.10, -0.125, 180), (0.60, 1.36, 0.045), 0.14, 0.018, n=1)
    screws(p, at(0, 1.10, -0.170, 180), [(sx * 0.24, sy * 0.52) for sx in (-1, 1) for sy in (-1, 1)], 0.012)
    louvres(p, at(0, 0.78, -0.169, 180), 0.34, 0.26, 6)
    # A hood with a work light, bolted across the tops of the posts.
    loft(p, "liner", at(0, 2.16, -0.20), [(0.84, 0.10, 0.045, 0, 0, 0), (0.98, 0.13, 0.06, 0.03, 0, 0), (0.98, 0.13, 0.06, 0.22, 0, 0), (0.96, 0.105, 0.05, 0.44, 0, 0.010), (0.92, 0.075, 0.035, 0.495, 0, 0.012), (0.86, 0.04, 0.019, 0.51, 0, 0.012)])
    pod(p, "shell_dark", at(0, 2.115, 0.11, 0, 90), (0.66, 0.15, 0.016), 0.05, 0.006)
    pod(p, "strip", at(0, 2.101, 0.11, 0, 90), (0.54, 0.05, 0.006), 0.024, 0.003, 0.001, 4, 3)
    p.done()

    p = Piece("Lever")  # turns about its own x, at the panel's (0.18, 1.02, 0.25)
    p.lathe("steel", at(0, 0, 0.01, 0, 0, 90), [(0, -0.072), (0.016, -0.072), (0.020, -0.068), (0.020, -0.031), (0.027, -0.030), (0.027, 0.030), (0.020, 0.031), (0.020, 0.068), (0.016, 0.072), (0, 0.072)], 20)
    loft(p, "steel", at(0, 0, 0.012), [(0.034, 0.044, 0.012, 0), (0.028, 0.032, 0.010, 0.05), (0.024, 0.026, 0.009, 0.15)], n=4)
    grip = [(0, -0.080), (0.016, -0.080), (0.0225, -0.074), (0.0245, -0.062), (0.0215, -0.040), (0.0235, -0.020), (0.0215, 0.0), (0.0235, 0.020), (0.0215, 0.040), (0.0245, 0.062), (0.0225, 0.074), (0.016, 0.080), (0, 0.080)]
    p.lathe("red", at(0, 0, 0.172, 0, 0, 90), grip, 22)
    p.done()


def clampish(p, x, y, z):
    """A small toggle on a rim, for the look of something that opens."""
    pod(p, "steel", at(x, y, z - 0.006), (0.030, 0.085, 0.016), 0.012, 0.006, 0.001, 4, 3)


def post():
    """A bus post: where the hall's own power comes up through the floor. A bollard with a lit brow."""
    p = Piece("Post")
    loft(p, "frame", up(), [(0.42, 0.42, 0.12, 0), (0.44, 0.44, 0.13, 0.015), (0.44, 0.44, 0.13, 0.04), (0.40, 0.40, 0.115, 0.06), (0.335, 0.32, 0.09, 0.075), (0.31, 0.29, 0.08, 0.13)])
    for sx in (-1, 1):
        for sz in (-1, 1):
            anchor(p, sx * 0.165, 0.055, sz * 0.165, 0.030)
    loft(p, "line", up(), [(0.268, 0.236, 0.07, 0.09), (0.280, 0.250, 0.075, 0.11), (0.280, 0.250, 0.075, 0.795)] + roll(0.280, 0.250, 0.075, 0.82, 0.022, 4))
    # The brow: a dark neck, then a cap that leans out over the ports with a lamp under its lip.
    loft(p, "shell_dark", up(), [(0.236, 0.206, 0.06, 0.80), (0.236, 0.206, 0.06, 0.86)])
    loft(p, "line", up(), [(0.262, 0.25, 0.075, 0.845, 0, -0.004), (0.290, 0.300, 0.085, 0.858, 0, -0.016), (0.290, 0.300, 0.085, 0.915, 0, -0.012), (0.270, 0.262, 0.08, 0.965, 0, 0.0), (0.22, 0.20, 0.07, 0.99, 0, 0.008), (0.13, 0.11, 0.04, 1.0, 0, 0.010)])
    pod(p, "strip", at(0, 0.888, 0.158), (0.17, 0.026, 0.010), 0.012, 0.005, 0.001, 4, 3)
    # Ports: two in front, one on the side, in dark plates.
    pod(p, "shell_dark", at(0, 0.65, 0.115), (0.250, 0.275, 0.019), 0.07, 0.009, 0.001)
    pod(p, "shell_dark", at(-0.130, 0.62, 0, -90), (0.185, 0.185, 0.012), 0.06, 0.006, 0.001)
    louvres(p, at(0, 0.33, 0.124), 0.16, 0.20, 5)
    pod(p, "ceramic", at(0.139, 0.52, 0, 90), (0.17, 0.40, 0.008), 0.05, 0.004, 0.001)
    screws(p, at(0.147, 0.52, 0, 90), [(sx * 0.058, sy * 0.170) for sx in (-1, 1) for sy in (-1, 1)], 0.007)
    # A horn to hang slack cable on.
    p.pipe("steel", [(0.13, 0.76, 0), (0.215, 0.76, 0), (0.225, 0.825, 0)], 0.017, 0.05, 12)
    p.lathe("rubber", at(0.225, 0.83, 0), [(0, -0.02), (0.023, -0.02), (0.026, -0.012), (0.026, 0.008), (0.018, 0.018), (0, 0.021)], 16)
    p.done()


def dome(r0, y0, r1, y1, n=6):
    """A quarter round from the rim (r0, y0) in to (r1, y1) on top."""
    return [(r1 + (r0 - r1) * math.cos(math.pi / 2 * k / n), y0 + (y1 - y0) * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]


def burner():
    """The burner: a fat orange pressure drum on a sled, with a hot teal end and a muffler. Two canisters stand in the
    seats in front, and everything you touch is on the pale console beside them."""
    p = Piece("Burner")
    # An island in the aisle: a kerbed block, with a bollard at each corner that a hauler could catch. The side with
    # the canisters and the sockets is left open.
    plinth(p, 0.0, -0.26, 3.5, 2.5)
    for x, z in ((-1.52, -1.28), (1.52, -1.28), (1.52, 0.70)):
        p.lathe("frame", at(x, 0.10, z), [(0, 0), (0.125, 0), (0.130, 0.010), (0.125, 0.030), (0.090, 0.045), (0, 0.045)], 28)
        p.lathe("line", at(x, 0.14, z), [(0.080, 0), (0.080, 0.70), (0.074, 0.735), (0.058, 0.760), (0.030, 0.775), (0, 0.778)], 28)
        for y in (0.50, 0.64):
            p.lathe("shell_dark", at(x, y, z), [(0.0795, -0.028), (0.0825, -0.025), (0.0825, 0.025), (0.0795, 0.028)], 28)
    for z in (-0.52, 0.32):  # the bearers the drum was lifted in on
        p.slab("frame", at(0, 0, z), [(-1.00, 0.11), (1.10, 0.11), (1.12, 0.13), (1.12, 0.21), (1.09, 0.24), (-0.99, 0.24), (-1.02, 0.21), (-1.02, 0.13)], 0.14, 0.020)
        for x in (-0.90, -0.30, 0.55, 1.03):
            anchor(p, x, 0.236, z, 0.028)
    # The drum, along x: a dark core, two thick orange shells with a gap between, pale domed cap at the cold end.
    d = at(-0.25, 0.98, -0.16, 0, 0, -90)
    p.lathe("shell_dark", d, [(0, -0.78), (0.30, -0.78), (0.485, -0.60), (0.485, 0.78), (0.36, 0.86), (0, 0.86)], 44)
    p.lathe("liner", d, [(0, -0.815)] + [(r, -h) for r, h in reversed(dome(0.525, 0.565, 0.10, 0.812))] + [(0.532, -0.555), (0.532, -0.515), (0.520, -0.500), (0.480, -0.500)], 44)
    for a, b in ((-0.478, 0.045), (0.067, 0.515)):
        p.lathe("accent", d, [(0.480, a), (0.516, a), (0.530, a + 0.014), (0.533, a + 0.05), (0.533, b - 0.05), (0.530, b - 0.014), (0.516, b), (0.480, b)], 48)
    for h in (-0.489, 0.056):
        p.box("steel", d @ at(0, h, 0) @ at(0, 0, 0, -58) @ at(0.535, 0, 0), (0.045, 0.075, 0.09), 0.010)
        p.lathe("steel", d @ at(0, h, 0), [(0.505, -0.019), (0.523, -0.019), (0.527, -0.013), (0.527, 0.013), (0.523, 0.019), (0.505, 0.019)], 48)
    for t in range(18):  # the hot end's fins
        p.slab("motor", d @ at(0, 0, 0, t * 20), [(0.44, 0.535), (0.532, 0.535), (0.545, 0.55), (0.545, 0.72), (0.52, 0.77), (0.44, 0.79)], 0.030, 0.010)
    for x in (-0.80, 0.18):  # saddles
        p.slab("frame", at(x, 0, -0.16, 90), [(-0.44, 0.12), (0.44, 0.12), (0.47, 0.20), (0.46, 0.66)] + [(0.54 * math.cos(a), 0.98 + 0.54 * math.sin(a)) for a in [math.radians(v) for v in range(-32, -149, -13)]] + [(-0.46, 0.66), (-0.47, 0.20)], 0.10, 0.022)
    p.slab("frame", at(0.90, 0, -0.16, 90), [(-0.38, 0.12), (0.38, 0.12), (0.40, 0.20), (0.36, 0.72)] + [(0.405 * math.cos(a), 0.98 + 0.405 * math.sin(a)) for a in [math.radians(v) for v in range(-40, -141, -20)]] + [(-0.36, 0.72), (-0.40, 0.20)], 0.09, 0.022)
    # On its back: a manhole cover, a relief valve and a lifting eye.
    p.lathe("liner", at(-0.55, 1.49, -0.16), [(0, 0), (0.20, 0), (0.205, 0.02), (0.205, 0.05), (0.19, 0.068), (0, 0.075)], 36)
    p.bolts("steel", [at(-0.55 + 0.165 * math.cos(a), 1.555, -0.16 + 0.165 * math.sin(a)) for a in [k * math.tau / 8 for k in range(8)]], 0.016, 0.022)
    grab(p, at(-0.55, 1.562, -0.16, 0, -90), 0.16, 0.05, 0.012)
    p.lathe("bronze", at(-0.12, 1.49, -0.16), [(0, 0), (0.055, 0), (0.055, 0.03), (0.034, 0.045), (0.034, 0.10), (0.046, 0.11), (0.046, 0.17), (0.03, 0.19), (0, 0.195)], 20)
    # The pressure dial, on the drum where it can be read from anywhere in front.
    g = at(-0.86, 1.17, 0.31, 0, FACE - 18)
    p.lathe("shell_dark", g, [(0, -0.05), (0.10, -0.05), (0.115, -0.03), (0.115, 0.004), (0, 0.004)], 32)
    gauge(p, g, 0.105)
    # The turbine housing at the hot end, its fan behind a stout guard.
    e = at(0.72, 0.98, -0.16, 0, 0, -90)
    p.lathe("motor", e, [(0.20, -0.16), (0.37, -0.15), (0.40, -0.10), (0.405, 0.02), (0.385, 0.10), (0.33, 0.17), (0.315, 0.26), (0.33, 0.33), (0.375, 0.38), (0.39, 0.42), (0.39, 0.50), (0.375, 0.53), (0.35, 0.53), (0.335, 0.50), (0.33, 0.36), (0, 0.36)], 44)
    p.lathe("frame", e, [(0.32, 0.20), (0.352, 0.205), (0.358, 0.225), (0.352, 0.245), (0.32, 0.25)], 40)
    p.lathe("shadow", e, [(0.325, 0.365), (0, 0.365)], 36)
    for k in range(9):
        p.slab("steel", e @ at(0, 0.42, 0, k * 40) @ at(0.19, 0, 0, 0, 38), [(-0.10, -0.045), (0.12, -0.075), (0.13, 0.06), (-0.10, 0.045)], 0.012, 0.004)
    p.lathe("accent", e, [(0, 0.36), (0.085, 0.36), (0.085, 0.46), (0.07, 0.50), (0.035, 0.52), (0, 0.523)], 26)
    ring(p, "frame", e @ at(0, 0.522, 0), 0.215, 0.014, 32, 8)
    for k in range(3):
        q = e @ at(0, 0.525, 0, k * 120 + 30)
        p.tube("frame", q @ Vector((0.07, 0, 0)), q @ Vector((0.365, 0, 0)), 0.016, 10)
    # The flue: a bolted cast foot behind the hot end, then a lagged stack straight up to the duct overhead.
    fx, fz, r = 0.70, -1.05, 0.205
    p.pipe("pipe", [(fx, 1.16, -0.30), (fx, 1.30, -0.52), (fx, 1.30, fz)], 0.125, 0.16, 26)
    joint(p, (fx, 1.30, -0.70), (fx, 1.30, -1.0), 0.125, wide=0.032)
    loft(p, "frame", up(fx, 0.10, fz), [(0.60, 0.60, 0.10, 0), (0.62, 0.62, 0.11, 0.01), (0.62, 0.62, 0.11, 0.04), (0.58, 0.58, 0.10, 0.055), (0.48, 0.48, 0.10, 0.075), (0.46, 0.46, 0.10, 0.50), (0.47, 0.47, 0.20, 0.62)])
    for sx in (-1, 1):
        for sz in (-1, 1):
            anchor(p, fx + sx * 0.255, 0.150, fz + sz * 0.255)
    pod(p, "liner", at(fx - 0.228, 0.42, fz, -90), (0.30, 0.34, 0.035), 0.07, 0.012)
    screws(p, at(fx - 0.263, 0.42, fz, -90), [(sx * 0.11, sy * 0.13) for sx in (-1, 1) for sy in (-1, 1)], 0.011)
    p.lathe("shell_dark", at(fx, 0.68, fz), [(0.20, 0), (r - 0.016, 0.05), (r - 0.016, 6.88), (0, 6.88)], 40)
    rows = [0.76, 1.62] + [1.64 + (7.42 - 1.64) * k / 4 for k in range(1, 5)]
    for lo, hi in zip(rows, rows[1:]):
        p.lathe("liner", at(fx, 0, fz), [(r - 0.018, lo + 0.012), (r - 0.004, lo + 0.012), (r, lo + 0.022), (r, hi - 0.022), (r - 0.004, hi - 0.012), (r - 0.018, hi - 0.012)], 40)
        p.lathe("steel", at(fx, hi, fz), [(r - 0.012, -0.030), (r + 0.010, -0.028), (r + 0.013, -0.02), (r + 0.013, 0.02), (r + 0.010, 0.028), (r - 0.012, 0.030)], 40)
        p.box("steel", at(fx, hi, fz, 160) @ at(r + 0.022, 0, 0), (0.040, 0.044, 0.060), 0.008)
    p.lathe("steel", at(fx, 0, fz), [(r - 0.02, 7.500), (r * 1.40, 7.500), (r * 1.44, 7.508), (r * 1.44, 7.542), (r * 1.40, 7.548), (r * 1.40, 7.552), (r * 1.44, 7.558), (r * 1.44, 7.592), (r * 1.40, 7.600), (0, 7.600)], 40)
    p.bolts("steel", [at(fx + r * 1.25 * math.cos(q), 7.598, fz + r * 1.25 * math.sin(q)) for q in [k * math.tau / 10 for k in range(10)]], 0.018, 0.026)
    # A damper on the stack, with its quadrant: set once, by the start-up crew.
    p.lathe("frame", at(fx, 1.95, fz + r - 0.01, 0, FACE), [(0, 0), (0.065, 0), (0.065, 0.030), (0.045, 0.045), (0, 0.045)], 24)
    p.slab("steel", at(fx, 1.95, fz + r + 0.045, 0, 0, 35), [(-0.02, -0.03), (0.02, -0.03), (0.015, 0.20), (-0.015, 0.20)], 0.016, 0.006)
    # A seat for each canister: a deep cup, a back that hugs it, a padded arm, and the hose that drinks from it.
    for x in (-0.62, -0.12):
        c = at(x, 0.140, 0.60)
        p.lathe("frame", c, [(0, 0), (0.205, 0), (0.222, 0.018), (0.222, 0.135), (0.212, 0.150), (0.192, 0.150), (0.184, 0.136), (0.178, 0.08), (0, 0.08)], 36)
        p.lathe("rubber", c, [(0.180, 0.150), (0.190, 0.158), (0.204, 0.158), (0.212, 0.149)], 36)
        p.slab("liner", up(x, 0.55, 0.60), arc(0.186, 0.230, 28, 152, 12), 0.50, 0.018)
        p.slab("rubber", up(x, 0.66, 0.60), arc(0.176, 0.192, 14, 166, 14), 0.07, 0.006)
        bar(p, "frame", at(x, 0.52, 0.355), (0.16, 0.56, 0.06), 0.022)
        flame(p, at(x, 0.52, 0.413), 0.055)
        for s in (-1, 1):
            p.lathe("frame", at(x + s * 0.194, 0.66, 0.555), [(0, -0.045), (0.022, -0.045), (0.026, -0.038), (0.026, 0.038), (0.022, 0.045), (0, 0.045)], 16)
        pod(p, "frame", at(x, 0.865, 0.335), (0.15, 0.12, 0.075), 0.035, 0.018)
        p.lathe("bronze", at(x, 0.865, 0.405, 0, FACE), [(0, 0), (0.042, 0), (0.042, 0.022), (0.030, 0.030), (0.030, 0.050), (0, 0.050)], 6, 0.003)
        flex(p, [(x, 0.925, 0.375), (x, 1.03, 0.40), (x + 0.02, 1.13, 0.37), (x + 0.03, 1.19, 0.30)], 0.027)
        p.lathe("frame", aim((x + 0.03, 1.18, 0.33), (x + 0.03, 1.19, 0.28)), [(0, -0.03), (0.055, -0.03), (0.060, 0), (0.060, 0.03), (0, 0.03)], 20)
    loft(p, "frame", up(-0.37, 0.11, 0.58), [(1.06, 0.44, 0.20, 0), (1.10, 0.48, 0.22, 0.015), (1.10, 0.48, 0.22, 0.04), (1.06, 0.44, 0.20, 0.055)])
    # The console.
    loft(p, "frame", up(0.70, 0.10, 0.50), [(0.74, 0.26, 0.07, 0), (0.80, 0.30, 0.08, 0.02), (0.76, 0.26, 0.07, 0.14)])
    loft(p, "liner", at(0.70, 0.655, 0.37), [(0.84, 0.80, 0.10, 0), (0.88, 0.84, 0.12, 0.03), (0.88, 0.84, 0.12, 0.19)] + roll(0.88, 0.84, 0.12, 0.245, 0.055, 6))
    bezel(p, "shell_dark", at(0.50, 0.84, 0.605), (0.385, 0.275, 0.055), (0.290, 0.185, 0.025), 0.058, 0.020)
    p.box("shadow", at(0.50, 0.84, 0.624), (0.31, 0.21, 0.016), 0)
    p.box("screen", at(0.50, 0.84, 0.634), (0.286, 0.181, 0.004), 0)
    loft(p, "accent", at(0.50, 0.984, 0.57), [(0.40, 0.05, 0.022, 0), (0.42, 0.055, 0.025, 0.04), (0.415, 0.05, 0.023, 0.105), (0.39, 0.026, 0.012, 0.125)])
    isolator(p, at(0.905, 0.845, 0.614), 0.082)
    pod(p, "frame", at(0.695, 0.480, 0.600), (0.425, 0.385, 0.030), 0.085, 0.014)
    for q in ((0.80, 0.58), (0.80, 0.38), (0.58, 0.45)):
        port(p, *q, 0.640, wide=0.158)
    louvres(p, at(0.375, 0.46, 0.612), 0.135, 0.28, 7)
    grab(p, at(1.02, 0.45, 0.605, 0, 0, 90), 0.24, 0.05, 0.013)
    for k, z in enumerate((0.44, 0.36)):
        gland(p, at(1.13, 0.62 + k * 0.10, z + 0.05, 0, 0, -90), 0.026)
        flex(p, [(1.17, 0.62 + k * 0.10, z + 0.05), (1.26, 0.66 + k * 0.10, z), (1.24, 0.80 + k * 0.08, 0.26), (1.12, 0.92 + k * 0.05, 0.19)], 0.024)
    p.done()


def canister():
    """Hydride fuel: a soft square bottle in an orange jacket split down the sides, with a boot, a pale crown and a red bail."""
    p = Piece("Canister")
    u = up()
    loft(p, "shell_dark", u, [(0.23, 0.23, 0.08, -0.30), (0.262, 0.262, 0.095, -0.28), (0.262, 0.262, 0.095, 0.17), (0.22, 0.22, 0.09, 0.21)])
    loft(p, "rubber", u, [(0.235, 0.235, 0.085, -0.335), (0.275, 0.275, 0.10, -0.330), (0.300, 0.300, 0.11, -0.312), (0.302, 0.302, 0.11, -0.245), (0.290, 0.290, 0.105, -0.232), (0.255, 0.255, 0.09, -0.228)])
    for s in (-1, 1):  # the jacket: front and back halves
        half = [(x, y) for x, y in rounded(0.304, 0.304, 0.112, 6)]
        body = []
        for z, k in ((-0.216, 0.962), (-0.206, 0.99), (-0.19, 1.0), (0.105, 1.0), (0.125, 0.985), (0.135, 0.95)):
            line = [(x * k, y * k) for x, y in half if y > 0.021]
            line = [(line[0][0], 0.020)] + line + [(line[-1][0], 0.020)]
            inner = [(x * 0.86, max(y * 0.86, 0.020)) for x, y in reversed(line)]
            body.append([at(0, 0, 0, 0 if s < 0 else 180) @ u @ Vector((x, y, z)) for x, y in line + inner])
        skin(p, "accent", body)
    for s in (-1, 1):  # what holds the halves together
        for y in (-0.13, 0.04):
            pod(p, "steel", at(s * 0.138, y, 0, s * 90), (0.075, 0.034, 0.018), 0.012, 0.006, 0.001, 4, 3)
            p.lathe("shell_dark", at(s * 0.156, y, 0, s * 90, FACE), [(0.008, -0.004), (0.008, 0.001), (0, 0.001)], 6)
    loft(p, "ceramic", u, [(0.262, 0.262, 0.10, 0.142), (0.290, 0.290, 0.108, 0.150), (0.294, 0.294, 0.110, 0.166), (0.286, 0.286, 0.108, 0.190), (0.255, 0.255, 0.10, 0.216), (0.20, 0.20, 0.085, 0.236), (0.13, 0.13, 0.06, 0.244)])
    # The mouth.
    p.lathe("steel", at(0, 0.240, 0), [(0, 0), (0.050, 0), (0.050, 0.010), (0.040, 0.016), (0.040, 0.028), (0.034, 0.032), (0, 0.032)], 26)
    p.lathe("bronze", at(0, 0.268, 0), [(0, 0), (0.027, 0), (0.027, 0.028), (0.020, 0.034), (0.012, 0.034), (0.011, 0.020), (0, 0.020)], 20)
    # The bail: two stout ears and a red grip across the top.
    for s in (-1, 1):
        loft(p, "frame", up(s * 0.112, 0.205, 0), [(0.050, 0.090, 0.022, 0), (0.040, 0.070, 0.018, 0.03), (0.034, 0.050, 0.015, 0.075), (0.036, 0.048, 0.016, 0.115)] + roll(0.036, 0.048, 0.016, 0.135, 0.012, 3), n=4)
    p.lathe("red", at(0, 0.318, 0, 0, 0, 90), [(0, -0.098), (0.017, -0.098), (0.0215, -0.090), (0.0225, -0.070), (0.0195, -0.045), (0.0215, -0.015), (0.0215, 0.015), (0.0195, 0.045), (0.0225, 0.070), (0.0215, 0.090), (0.017, 0.098), (0, 0.098)], 20)
    # The mark, front and back; a yellow band low down says how it stands.
    for yaw in (0, 180):
        flame(p, at(0, -0.035, 0, yaw) @ at(0, 0, 0.1515), 0.060)
    p.done()


# --- making and fitting ----------------------------------------------------------------------

def printer():
    """The printer: a glazed chamber with a gantry, on a cabinet of feedstock."""
    p = Piece("Printer")
    feet(p, (-0.95, 0.95), (-0.45, 0.45))
    p.box("liner_dark", at(0, 0.46, 0), (2.2, 0.72, 1.1), 0.03)
    for x in (-0.73, 0.0, 0.73):
        p.box("liner", at(x, 0.46, 0.56), (0.68, 0.62, 0.03), 0.012)
        p.pipe("steel", [(x - 0.12, 0.66, 0.57), (x - 0.12, 0.66, 0.61), (x + 0.12, 0.66, 0.61), (x + 0.12, 0.66, 0.57)], 0.010, 0.02, 8)
        for k in range(6):
            p.box("shadow", at(x, 0.24 + k * 0.025, 0.577), (0.44, 0.010, 0.004), 0)
    p.box("steel", at(0, 0.84, 0), (2.26, 0.05, 1.16), 0.012)
    for x in (-1.06, 0.48):
        for z in (-0.5, 0.5):
            p.box("frame", at(x, 1.42, z), (0.09, 1.12, 0.09), 0.012)
    p.box("liner_dark", at(-0.29, 2.04, 0), (1.66, 0.16, 1.12), 0.03)
    p.box("beam", at(-0.29, 1.955, 0.30), (1.3, 0.012, 0.05), 0)
    p.box("beam", at(-0.29, 1.955, -0.30), (1.3, 0.012, 0.05), 0)
    p.box("liner_dark", at(-0.29, 1.42, -0.52), (1.5, 1.1, 0.03), 0.004)
    p.box("steel", at(-0.29, 0.885, 0.0), (1.25, 0.04, 0.8), 0.008)
    for k in range(9):
        p.box("shadow", at(-0.29 - 0.56 + k * 0.14, 0.907, 0.0), (0.006, 0.004, 0.78), 0)
    for z in (-0.40, 0.40):
        p.tube("steel", (-1.02, 1.84, z), (0.44, 1.84, z), 0.018, 12)
    p.box("glass", at(0.48, 1.42, 0), (0.012, 1.02, 0.9), 0)
    p.box("glass", at(-1.06, 1.42, 0), (0.012, 1.02, 0.9), 0)
    # Its desk: a tilted screen and the feed hopper behind.
    p.slab("liner", at(0.83, 0, 0, 90), [(0.52, 0.86), (0.52, 1.70), (-0.10, 1.70), (-0.30, 1.62), (-0.52, 1.02), (-0.52, 0.86)], 0.56, 0.025)
    w = at(0.83, 1.32, 0.418, 0, -20.1)
    p.box("shadow", w, (0.46, 0.44, 0.02), 0.004)
    p.box("screen", w @ at(0, 0, 0.012), (0.41, 0.39, 0.003), 0)
    for k in range(4):
        p.lathe("steel", at(0.68 + k * 0.10, 0.95, 0.52, 0, FACE), [(0, 0), (0.022, 0), (0.022, 0.014), (0, 0.018)], 16)
    p.lathe("steel", at(0.83, 1.70, -0.22), [(0, 0), (0.12, 0), (0.12, 0.2), (0.24, 0.42), (0.255, 0.42), (0.255, 0.45), (0.225, 0.45), (0.11, 0.22), (0, 0.22)], 28)
    for k in range(3):
        p.pipe("rubber", [(0.60 - k * 0.05, 1.9 - k * 0.06, -0.38), (0.40, 2.16 + k * 0.02, -0.38), (0.0 - k * 0.2, 2.18, -0.30 + k * 0.1), (0.0 - k * 0.2, 2.12, -0.30 + k * 0.1)], 0.016, 0.08, 8)
    p.done()
    p = Piece("PrintHead")  # rides at y 1.84 between the rails
    p.box("frame", at(0, 0, 0), (0.12, 0.06, 0.92), 0.008)
    p.box("liner", at(0, -0.06, 0), (0.18, 0.16, 0.16), 0.02)
    p.lathe("bronze", at(0, -0.14, 0, 0, 180), [(0, 0), (0.035, 0), (0.035, 0.03), (0.008, 0.075), (0, 0.075)], 16, 0.002)
    p.lathe("bulb", at(0, -0.218, 0), [(0, -0.006), (0.007, 0), (0, 0.006)], 8)
    p.done()


def coolant():
    """The coolant rack: supply up out of the deck, a pump, one fat header, three risers. Each riser turns back
    through a common plate that bolts flat against the mill's base, 0.45 behind. Two dials big enough to read from
    the valves. The third riser has burst: both its torn ends are still there."""
    p = Piece("Coolant")
    r, top = 0.092, 2.16
    # A skid under all of it, bolted down.
    for z in (-0.30, 0.24):
        bar(p, "frame", at(-0.60, 0.085, z), (4.60, 0.15, 0.13), 0.028)
    for x in (-2.84, -1.62, -0.5, 0.5, 1.64):
        bar(p, "frame", at(x, 0.08, -0.03), (0.12, 0.14, 0.50), 0.022)
        for z in (-0.40, 0.34):
            loft(p, "frame", up(x, 0, z), [(0.16, 0.15, 0.03, 0), (0.16, 0.15, 0.03, 0.022)], n=3)
            anchor(p, x, 0.020, z + (0.02 if z > 0 else -0.02), 0.028)
    # The plate: a slate slab the height of the mill's base, a pale octagon over each riser's way in.
    pod(p, "frame", at(0, 1.29, -0.45), (3.30, 2.30, 0.09), 0.26, 0.022, n=1)
    screws(p, at(0, 1.29, -0.36), [(sx * x, sy * 1.06) for sx in (-1, 1) for sy in (-1, 1) for x in (0.50, 1.32)] + [(sx * 1.56, y) for sx in (-1, 1) for y in (-0.45, 0.45)], 0.018)
    for x in (-1.0, 0.0, 1.0):
        pod(p, "liner", at(x, 1.30, -0.365), (0.94, 1.96, 0.055), 0.17, 0.026, n=1)
        p.lathe("steel", at(x, top, -0.312, 0, FACE), [(0, 0), (r * 1.95, 0), (r * 2.0, 0.008), (r * 2.0, 0.026), (r * 1.9, 0.036), (r, 0.036)], 34)
        p.bolts("steel", [at(x, top, -0.278, 0, FACE) @ at(r * 1.6 * math.cos(q), 0, r * 1.6 * math.sin(q)) for q in [k * math.tau / 8 + 0.2 for k in range(8)]], 0.015, 0.020)
    # Header on its saddles, blanked at the far end.
    p.lathe("pipe", at(0, 0.45, 0, 0, 0, -90), [(0.128, -1.62), (0.128, 1.44), (0, 1.44)], 32)
    p.lathe("frame", at(1.46, 0.45, 0, 0, 0, -90), [(0, -0.03), (0.150, -0.03), (0.165, -0.02), (0.165, 0.03), (0.150, 0.045), (0.10, 0.065), (0, 0.075)], 32)
    p.bolts("steel", [at(1.50, 0.45, 0, 0, 0, -90) @ at(0.135 * math.cos(a), 0, 0.135 * math.sin(a)) for a in [k * math.tau / 8 for k in range(8)]], 0.014, 0.022)
    for x in (-0.5, 0.5, 1.28):
        loft(p, "frame", up(x, 0.13, 0), [(0.18, 0.34, 0.05, 0), (0.12, 0.26, 0.045, 0.06), (0.12, 0.26, 0.045, 0.24)])
        p.lathe("steel", at(x, 0.45, 0, 0, 0, 90), [(0.127, -0.035), (0.139, -0.032), (0.139, 0.032), (0.127, 0.035)], 32)
    for x in (-1.0, 0.0):
        p.pipe("pipe", [(x, 0.50, 0), (x, top, 0), (x, top, -0.30)], r, 0.20, 26)
        joint(p, (x, 1.86, 0), (x, 2.5, 0), r, wide=0.030)
    p.pipe("pipe", [(1.0, 0.50, 0), (1.0, 1.50, 0), (1.12, 1.66, 0.05)], r, 0.10, 26)
    p.pipe("pipe", [(1.0, top, -0.30), (1.0, top, -0.02), (0.985, 1.98, 0.005)], r, 0.17, 26)
    for x in (-1.0, 0.0, 1.0):
        p.lathe("pipe", at(x, 0.45, 0), [(0.128, 0.0), (0.118, 0.10), (0.104, 0.145), (r, 0.17)], 28)
        joint(p, (x, 0.685, 0), (x, 1.0, 0), r, wide=0.030)
        # The valve: a round teal body, a bonnet out to the front, and the stem's stepped boss a wheel hides.
        p.lathe("motor", at(x, 1.0, 0), [(0.08, -0.215), (0.125, -0.215), (0.130, -0.205), (0.130, -0.180), (0.122, -0.168), (0.105, -0.160), (0.128, -0.125), (0.155, -0.07), (0.163, 0), (0.155, 0.07), (0.128, 0.125), (0.105, 0.160), (0.122, 0.168), (0.130, 0.180), (0.130, 0.205), (0.125, 0.215), (0.08, 0.215)], 32)
        b = at(x, 1.0, 0.0, 0, FACE)
        p.lathe("motor", b, [(0.10, 0.10), (0.105, 0.150), (0.135, 0.156), (0.140, 0.164), (0.140, 0.182), (0.132, 0.190), (0.095, 0.196), (0.080, 0.225), (0.060, 0.262), (0.052, 0.285), (0, 0.285)], 32)
        p.bolts("steel", [b @ at(0.117 * math.cos(a), 0.188, 0.117 * math.sin(a)) for a in [k * math.pi / 4 for k in range(6)]], 0.012, 0.016)
        p.lathe("bronze", b, [(0, 0.280), (0.042, 0.280), (0.042, 0.300), (0.032, 0.306), (0.032, 0.345), (0, 0.345)], 6, 0.003)
        p.lathe("steel", b, [(0.026, 0.34), (0.026, 0.372), (0.048, 0.380), (0.066, 0.386), (0.068, 0.392), (0.068, 0.4275), (0.054, 0.4275), (0.050, 0.420), (0.030, 0.420), (0.030, 0.436), (0.024, 0.442), (0, 0.442)], 32)
        for t in range(5):  # five settings, marked round the bonnet on a yellow quadrant
            a = -90 + t * 45
            pod(p, "line", at(x, 1.0, 0.183, 0, 0, -a) @ at(0, 0.176, 0), (0.026, 0.050, 0.014), 0.010, 0.005, 0.001, 4, 3)
        p.slab("frame", at(x, 1.0, 0.176), arc(0.136, 0.212, -8, 188, 16), 0.014, 0.004)
    # Where the third riser burst: petals of torn pipe, scorched pale.
    for foot, tip, count, turn in (((1.075, 1.60, 0.031), (1.13, 1.675, 0.054), 7, 0), ((0.992, 2.02, 0.0), (0.983, 1.95, 0.007), 6, 20)):
        b = aim(foot, tip)
        p.lathe("steel", b, [(r, -0.03), (r + 0.010, -0.02), (r + 0.012, 0.0), (r + 0.004, 0.012), (r - 0.012, 0.012), (r - 0.012, -0.05), (0, -0.05)], 26)
        for k in range(count):
            t, long = k * 360 / count + turn, (0.075, 0.05, 0.085, 0.04, 0.07, 0.09, 0.055)[k]
            p.slab("steel", b @ at(0, 0.0, 0, t) @ at(0, 0, r - 0.004) @ at(0, 0, 0, 0, 12 + k * 7 % 24), [(-0.036, 0), (0.036, 0), (0.024, long * 0.6), (0.004, long), (-0.020, long * 0.7)], 0.012, 0.003)
    # The pump: a teal motor with a cowl, a snail of a casing, a pale terminal box with the ports and a red switch.
    loft(p, "frame", up(-2.24, 0.14, 0), [(1.02, 0.54, 0.10, 0), (1.06, 0.58, 0.12, 0.012), (1.06, 0.58, 0.12, 0.03), (0.92, 0.42, 0.09, 0.05), (0.92, 0.42, 0.09, 0.08)])
    for x in (-2.68, -1.80):
        for z in (-0.235, 0.235):
            anchor(p, x, 0.165, z, 0.026)
    m = at(-2.05, 0.45, 0, 0, 0, -90)
    p.lathe("motor", m, [(0, -0.60)] + [(0.20 * k / 4 + 0.0, -0.66 + 0.012 * k) for k in (1, 2, 3)] + [(0.20, -0.62), (0.245, -0.60), (0.262, -0.575), (0.262, -0.42), (0.252, -0.405), (0.225, -0.40), (0.225, -0.06), (0.26, -0.05), (0.27, -0.035), (0.27, 0.0), (0, 0.0)], 40)
    p.lathe("shell_dark", at(-2.713, 0.45, 0, 0, 0, 90), [(0.17, -0.02), (0.17, 0.003), (0.05, 0.010), (0, 0.010)], 28)
    for k in range(3):
        ring(p, "motor", at(-2.722, 0.45, 0, 0, 0, 90), 0.055 + k * 0.052, 0.012, 28, 8)
    for t in range(16):
        if t not in (3, 4, 5, 11, 12, 13):
            p.slab("motor", at(-2.28, 0.45, 0, 0, t * 22.5), [(-0.165, 0.215), (0.165, 0.215), (0.165, 0.250), (0.145, 0.262), (-0.145, 0.262), (-0.165, 0.250)], 0.028, 0.009)
    p.lathe("pipe", m, [(0, 0.0), (0.22, 0.0), (0.29, 0.02), (0.325, 0.06), (0.335, 0.115), (0.325, 0.17), (0.29, 0.21), (0.22, 0.232), (0.165, 0.245), (0.150, 0.29), (0.150, 0.33), (0, 0.33)], 40)
    joint(p, (-1.67, 0.45, 0), (-1.0, 0.45, 0), 0.128, wide=0.036, n=10)
    # Supply: up through the deck behind the pump and over into its casing.
    p.pipe("pipe", [(-1.93, 0.0, -0.42), (-1.93, 0.98, -0.42), (-1.93, 0.98, -0.10), (-1.93, 0.62, -0.10)], 0.092, 0.17, 26)
    sleeve(p, -1.93, -0.42, 0.092)
    joint(p, (-1.93, 0.46, -0.42), (-1.93, 1.0, -0.42), 0.092, wide=0.030)
    p.lathe("pipe", at(-1.93, 0.60, -0.10), [(0.150, 0.0), (0.150, 0.13), (0.138, 0.15), (0.092, 0.155)], 28)
    loft(p, "frame", up(-2.35, 0.64, -0.02), [(0.30, 0.18, 0.05, 0), (0.30, 0.18, 0.05, 0.10)])
    loft(p, "liner", at(-2.35, 0.915, -0.13), [(0.42, 0.46, 0.08, 0), (0.46, 0.50, 0.10, 0.025), (0.46, 0.50, 0.10, 0.19)] + roll(0.46, 0.50, 0.10, 0.238, 0.045, 6))
    pod(p, "frame", at(-2.35, 0.785, 0.10), (0.405, 0.205, 0.030), 0.07, 0.012)
    for x in (-2.45, -2.25):
        port(p, x, 0.78, 0.130, wide=0.158)
    isolator(p, at(-2.35, 1.015, 0.107), 0.064)
    gland(p, at(-2.35, 1.16, -0.03), 0.030)
    p.pipe("frame", [(-2.35, 1.20, -0.03), (-2.35, 1.38, -0.03), (-1.72, 1.38, -0.28), (-1.60, 1.38, -0.37)], 0.030, 0.12, 14)
    # Dials: two deep hooded faces, each on a stout neck from the riser it reads.
    for x in (-1.0, 0.0):
        p.tube("frame", (x, 1.52, 0.02), (x, 1.52, 0.13), 0.062, 20)
        w = at(x, 1.52, 0.17, 0, FACE)
        p.lathe("frame", w, [(0, -0.085), (0.11, -0.085), (0.165, -0.065), (0.198, -0.030), (0.205, 0.0), (0.205, 0.050), (0.198, 0.064), (0.186, 0.070), (0.178, 0.064), (0.175, 0.032), (0, 0.032)], 48)
        p.lathe("ceramic", w, [(0.1745, 0.0335), (0, 0.0335)], 44)
        p.slab("accent", at(x, 1.52, 0.225), arc(0.192, 0.222, 28, 152, 14), 0.12, 0.012)
        for t in range(11):
            a = math.radians(-120 + t * 24)
            p.box("shell_dark", at(x + 0.158 * math.sin(a), 1.52 + 0.158 * math.cos(a), 0.2045, 0, 0, -math.degrees(a)), (0.007 if t % 5 else 0.014, 0.020, 0.002), 0)
    p.done()

    p = Piece("Needle")  # turns about z, points up at rest
    p.slab("red", at(0, 0, 0), [(-0.013, -0.045), (0.013, -0.045), (0.009, 0.0), (0.004, 0.128), (-0.004, 0.128), (-0.009, 0.0)], 0.006, 0.0015)
    p.lathe("shell_dark", at(0, 0, 0, 0, FACE), [(0, 0), (0.024, 0), (0.024, 0.010), (0.019, 0.015), (0, 0.016)], 22)
    p.done()

    p = Piece("Wheel")  # a valve wheel, facing +z: a fat lobed rim, three webbed spokes and a deep hub that swallows the boss
    w = at(0, 0, 0, 0, FACE)
    rows = []
    for k in range(60):
        a = k * math.tau / 60
        big = 0.0215 + 0.0035 * math.cos(a * 10)
        rows.append([w @ Vector(((0.150 + big * math.cos(b)) * math.cos(a), big * 0.95 * math.sin(b), (0.150 + big * math.cos(b)) * math.sin(a))) for b in [j * math.tau / 10 for j in range(10)]])
    skin(p, "red", rows, loop=True)
    for k in range(3):
        p.slab("red", at(0, 0, 0.004, 0, 0, k * 120 + 180), [(-0.036, 0.055), (0.036, 0.055), (0.021, 0.095), (0.024, 0.142), (-0.024, 0.142), (-0.021, 0.095)], 0.024, 0.009)
    p.lathe("red", w, [(0.0715, -0.020), (0.080, -0.020), (0.0825, -0.014), (0.0825, 0.020), (0.076, 0.036), (0.060, 0.047), (0.036, 0.050), (0.034, 0.047), (0, 0.047)], 34)
    p.lathe("shell_dark", w, [(0.0712, -0.019), (0.0700, 0.030), (0, 0.030)], 28)
    p.lathe("steel", w, [(0.026, 0.047), (0.026, 0.056), (0.020, 0.060), (0, 0.060)], 6, 0.002)
    pod(p, "ceramic", at(0, 0.150, 0.0185), (0.022, 0.032, 0.008), 0.008, 0.004, 0.001, 4, 3)
    p.done()


def drive():
    """The drive cabinet for a ring motor. Read it from the floor up: air in, three leads out on an orange belt, then
    a screen and a switch on the left and a deep bay for its relay on the right. What it makes leaves by the
    busbar duct on its roof, back to the mill."""
    p = Piece("Drive")
    plinth(p, 0, -0.02, 2.06, 1.14, 0.10)
    loft(p, "frame", up(), [(1.62, 0.68, 0.10, 0.08), (1.66, 0.72, 0.12, 0.09), (1.66, 0.72, 0.12, 0.115), (1.58, 0.64, 0.10, 0.13), (1.58, 0.64, 0.10, 0.15)])
    loft(p, "shell_dark", up(), [(1.56, 0.60, 0.10, 0.13), (1.56, 0.60, 0.10, 2.0)])
    # Pressed covers over the dark core, with a finger's gap between each.
    pod(p, "ceramic", at(0, 0.385, 0.18), (1.60, 0.465, 0.185), 0.10, 0.060)
    for s in (-1, 1):
        louvres(p, at(s * 0.37, 0.385, 0.363), 0.60, 0.27, 7, "frame")
    screws(p, at(0, 0.385, 0.365), [(x, y) for x in (-0.72, 0, 0.72) for y in (-0.15, 0.15)], 0.011)
    loft(p, "accent", at(0, 0.80, 0.15), [(1.62, 0.30, 0.09, 0), (1.70, 0.33, 0.11, 0.05), (1.70, 0.33, 0.11, 0.17)] + roll(1.70, 0.33, 0.11, 0.232, 0.052, 6))
    pod(p, "frame", at(0, 0.80, 0.375), (1.30, 0.215, 0.0165), 0.09, 0.008)
    for x in (-0.45, 0.0, 0.45):
        port(p, x, 0.80, 0.394, wide=0.19)
    # Left: the screen under its brow, and the main switch below.
    pod(p, "ceramic", at(-0.405, 1.50, 0.18), (0.79, 1.03, 0.180), 0.11, 0.055)
    bezel(p, "shell_dark", at(-0.41, 1.62, 0.345), (0.64, 0.50, 0.075), (0.515, 0.375, 0.035), 0.070, 0.024)
    p.box("shadow", at(-0.41, 1.62, 0.352), (0.54, 0.40, 0.02), 0)
    p.box("screen", at(-0.41, 1.62, 0.3655), (0.508, 0.368, 0.004), 0)
    loft(p, "accent", at(-0.41, 1.868, 0.30), [(0.66, 0.065, 0.030, 0), (0.69, 0.075, 0.034, 0.04), (0.68, 0.066, 0.030, 0.155), (0.65, 0.034, 0.016, 0.180)])
    isolator(p, at(-0.545, 1.165, 0.359), 0.092)
    for k in range(3):
        p.lathe(("frame", "shell_dark", "liner_dark")[k], at(-0.31 + k * 0.085, 1.20, 0.359, 0, FACE), [(0, 0), (0.028, 0), (0.028, 0.012), (0.022, 0.018), (0, 0.018)], 20)
    pod(p, "liner_dark", at(-0.225, 1.115, 0.359), (0.25, 0.045, 0.006), 0.018, 0.003, 0.001)
    # Right: the bay. A dark well with a round seat at the back that comes through the middle of the relay.
    bezel(p, "ceramic", at(0.405, 1.50, 0.18), (0.79, 1.03, 0.11), (0.40, 0.46, 0.065), 0.180, 0.055, (0.005, 0.10), lip=0.014)
    bezel(p, "frame", at(0.41, 1.60, 0.35), (0.50, 0.56, 0.095), (0.352, 0.412, 0.055), 0.085, 0.030, lip=0.016)
    bezel(p, "shell_dark", at(0.41, 1.60, 0.20), (0.42, 0.48, 0.07), (0.340, 0.400, 0.050), 0.16, 0.004, lip=0.004)
    p.box("shadow", at(0.41, 1.60, 0.226), (0.40, 0.46, 0.03), 0)
    p.lathe("frame", at(0.41, 1.60, 0.24, 0, FACE), [(0, 0), (0.105, 0), (0.105, 0.112), (0.098, 0.128), (0.088, 0.138), (0.071, 0.140), (0.071, 0.2085), (0.0515, 0.2085), (0.0515, 0.080), (0, 0.080)], 40)
    for s in (-1, 1):
        for y in (-0.13, 0.13):
            p.box("bronze", at(0.41 + s * 0.115, 1.60 + y, 0.262), (0.05, 0.10, 0.045), 0.008)
    hatch(p, "liner", at(0.41, 1.165, 0.359), 0.52, 0.235, 0.05, handle=None)
    # The flanks: ports low on one side, a grip and a vent on both.
    for s in (-1, 1):
        pod(p, "ceramic", at(s * 0.765, 1.29, 0, s * 90), (0.56, 1.42, 0.065), 0.10, 0.026)
        pod(p, "frame", at(s * 0.765, 0.375, 0, s * 90), (0.58, 0.40, 0.045), 0.10, 0.020)
        louvres(p, at(s * 0.830, 1.62, 0, s * 90), 0.36, 0.44, 8, "frame")
        grab(p, at(s * 0.829, 1.10, 0, s * 90), 0.26, 0.055, 0.014)
    pod(p, "shell_dark", at(0.765, 0.55, 0, 90), (0.46, 0.22, 0.058), 0.08, 0.012)
    for z in (0.12, -0.12):
        port(p, 0.835, 0.55, z, 90, wide=0.17)
    for s in (-1, 1):  # two doors behind, for whoever came to change the coils
        w = at(s * 0.385, 1.10, -0.29, 180)
        pod(p, "ceramic", w, (0.745, 1.70, 0.07), 0.12, 0.030)
        louvres(p, w @ at(0, 0.45, 0.070), 0.44, 0.40, 7, "frame")
        louvres(p, w @ at(0, -0.52, 0.070), 0.44, 0.30, 5, "frame")
        grab(p, w @ at(s * 0.27, 0.02, 0.070, 0, 0, 90), 0.30, 0.05, 0.013)
        screws(p, w @ at(0, 0, 0.070), [(a * 0.30, b * 0.77) for a in (-1, 1) for b in (-1, 1)], 0.011)
    # The roof leans out over the face. The duct stands on it, turns, and ends in a flange 0.95 behind.
    loft(p, "frame", up(0, 2.0, 0.0), [(1.56, 0.62, 0.10, 0), (1.70, 0.79, 0.14, 0.018, 0, -0.005), (1.70, 0.79, 0.14, 0.050, 0, -0.005), (1.64, 0.73, 0.13, 0.080, 0, -0.005), (1.40, 0.50, 0.10, 0.100, 0, 0.0)])
    loft(p, "frame", up(0, 2.085, -0.03), [(0.88, 0.44, 0.08, 0), (0.90, 0.46, 0.09, 0.008), (0.90, 0.46, 0.09, 0.028), (0.88, 0.44, 0.08, 0.036)])
    for x in (-0.40, 0.0, 0.40):
        for z in (-0.225, 0.165):
            p.bolts("steel", [at(x, 2.118, z - 0.0)], 0.017, 0.020)
    turn, mid = 0.24, Vector((0, 2.235, -0.27))
    path = [((0, 2.11, -0.03), 0)] + [((0, mid.y + turn * math.sin(q), mid.z + turn * math.cos(q)), math.degrees(q)) for q in [math.pi / 2 * k / 7 for k in range(8)]] + [((0, 2.475, -0.93), 90)]
    skin(p, "liner", [[at(*c, 0, -90 - q) @ Vector((x, y, 0)) for x, y in rounded(0.72, 0.30, 0.085, 5)] for c, q in path])
    for z in (-0.42, -0.70):
        bezel(p, "frame", at(0, 2.475, z - 0.035), (0.78, 0.36, 0.11), (0.70, 0.28, 0.075), 0.07, 0.016)
    pod(p, "shell_dark", at(0, 2.50, -0.56, 0, -90) @ at(0, 0, 0.115), (0.52, 0.16, 0.022), 0.04, 0.008)
    bezel(p, "steel", at(0, 2.475, -0.95), (0.92, 0.48, 0.12), (0.69, 0.27, 0.07), 0.055, 0.012)
    p.bolts("steel", [at(x, 2.475 + y, -0.898, 0, FACE) for x in (-0.40, -0.20, 0.0, 0.20, 0.40) for y in (-0.195, 0.195)], 0.016, 0.020)
    p.done()

    p = Piece("RingPort")  # three ports on the ring's junction box
    pod(p, "accent", at(0, 0, -0.06), (1.34, 0.40, 0.080), 0.13, 0.034)
    pod(p, "frame", at(0, 0, 0.012), (1.20, 0.235, 0.016), 0.09, 0.008)
    for x in (-0.42, 0.0, 0.42):
        port(p, x, 0, 0.040, wide=0.19)
    screws(p, at(0, 0, 0.020), [(sx * 0.60, sy * 0.13) for sx in (-1, 1) for sy in (-1, 1)], 0.010)
    p.done()


def cradle():
    """Where M-1 has been hanging: a tall pale shell with a droid-shaped hollow, two padded arms, a brow of dead lamps."""
    p = Piece("Cradle")
    loft(p, "frame", up(0, 0, 0.35), [(1.24, 1.24, 0.22, 0), (1.30, 1.30, 0.25, 0.012), (1.30, 1.30, 0.25, 0.026), (1.24, 1.24, 0.23, 0.038)])
    for k in range(6):
        pod(p, "rubber", up(0, 0.034, 0.30 + k * 0.115), (0.92 - max(0, k - 3) * 0.10, 0.080, 0.012), 0.036, 0.006, 0.001, 4, 3)
    for x in (-0.54, 0.54):
        p.lathe("steel", at(x, 0.034, 0.86), [(0, 0), (0.036, 0), (0.036, 0.004), (0.026, 0.010), (0, 0.010)], 20)
    # The shell: a thick pale frame round a dark padded hollow, broad at the shoulder and drawn in at the foot.
    first = len(p.bm.verts)
    v = at(0, 0.99, -0.13)
    loft(p, "frame", v, [(1.12, 1.84, 0.26, -0.02), (1.18, 1.90, 0.28, 0.01), (1.18, 1.90, 0.28, 0.06)])
    bezel(p, "ceramic", v @ at(0, 0, 0.03), (1.24, 1.94, 0.31), (0.80, 1.56, 0.26), 0.245, 0.095, (0, -0.03), n=9, lip=0.060)
    p.box("shell_dark", v @ at(0, -0.02, 0.055), (0.92, 1.68, 0.05), 0.01)
    for y, w, h in ((-0.46, 0.62, 0.40), (-0.02, 0.66, 0.42), (0.43, 0.56, 0.40)):
        pod(p, "cloth", v @ at(0, y - 0.03, 0.075), (w, h, 0.055), 0.11, 0.042, n=7, turns=6)
    for s in (-1, 1):
        pod(p, "strip", at(s * 0.485, 0.93, 0.140), (0.026, 0.96, 0.010), 0.013, 0.005, 0.001, 4, 3)
        pod(p, "accent", at(s * 0.610, 0.98, -0.03, s * 90), (0.13, 0.90, 0.020), 0.05, 0.010)
    for q in list(p.bm.verts)[first:]:
        t = min(1.0, max(0.0, (q.co.y - 0.15) / 1.15))
        q.co.x *= 0.70 + 0.30 * t * t * (3 - 2 * t)
    loft(p, "frame", up(0, 0.03, -0.10), [(0.90, 0.40, 0.12, 0), (0.94, 0.44, 0.14, 0.012), (0.90, 0.40, 0.12, 0.05), (0.72, 0.28, 0.10, 0.11), (0.70, 0.26, 0.10, 0.20)])
    for s in (-1, 1):
        # An arm: a shoulder, and a bent limb that ends in a thick pad.
        p.lathe("frame", at(s * 0.375, 0.99, 0.0, 0, FACE), [(0, 0), (0.085, 0), (0.085, 0.12), (0.075, 0.145), (0.05, 0.16), (0, 0.16)], 26)
        p.pipe("frame", [(s * 0.375, 0.99, 0.12), (s * 0.475, 0.975, 0.27), (s * 0.465, 0.965, 0.40), (s * 0.31, 0.955, 0.55)], 0.044, 0.13, 18)
        g = aim((s * 0.445, 0.962, 0.425), (s * 0.275, 0.953, 0.580))  # it closes in front, under the droid's arm
        p.lathe("rubber", g, [(0.044, -0.105), (0.060, -0.100), (0.070, -0.080), (0.072, -0.02), (0.072, 0.05), (0.066, 0.085), (0.046, 0.108), (0.020, 0.116), (0, 0.117)], 26)
        p.lathe("accent", g, [(0.044, -0.135), (0.062, -0.133), (0.066, -0.122), (0.062, -0.106), (0.044, -0.104)], 26)
        # Two feeds that hung in M-1's back, let go.
        flex(p, [(s * 0.17, 1.60, 0.02), (s * 0.20, 1.52, 0.18), (s * 0.22, 1.30, 0.24), (s * 0.18, 1.08, 0.20), (s * 0.10, 0.96, 0.26)], 0.021)
        p.lathe("bronze", aim((s * 0.10, 0.96, 0.26), (s * 0.085, 0.94, 0.27)), [(0, 0), (0.017, 0), (0.017, 0.04), (0.012, 0.046), (0, 0.046)], 14)
    # The brow, leaning out, with its lamps under it.
    loft(p, "ceramic", at(0, 1.835, 0.02, 0, 9), [(0.86, 0.15, 0.07, 0), (0.92, 0.17, 0.08, 0.04), (0.92, 0.16, 0.075, 0.30, 0, 0.004), (0.88, 0.12, 0.055, 0.46, 0, 0.012), (0.82, 0.07, 0.034, 0.525, 0, 0.018), (0.74, 0.03, 0.014, 0.54, 0, 0.018)])
    pod(p, "shell_dark", at(0, 1.765, 0.24, 0, 99), (0.72, 0.34, 0.018), 0.09, 0.008)
    for x in (-0.18, 0.18):
        pod(p, "strip", at(x, 1.748, 0.24, 0, 99), (0.27, 0.12, 0.007), 0.05, 0.003, 0.001)
    pod(p, "shell_dark", at(0, 1.575, 0.005), (0.34, 0.14, 0.022), 0.04, 0.010)
    # It hangs from the wall 0.56 behind on two beams, and its feeds go into the same wall.
    for y in (0.55, 1.55):
        bar(p, "frame", at(0, y, -0.53), (1.10, 0.20, 0.06), 0.022)
        for s in (-1, 1):
            loft(p, "frame", at(s * 0.42, y, -0.52), [(0.18, 0.18, 0.04, 0), (0.12, 0.13, 0.035, 0.06), (0.12, 0.13, 0.035, 0.42)], n=4)
        screws(p, at(0, y, -0.50), [(sx * x, 0) for sx in (-1, 1) for x in (0.22, 0.28)], 0.014)
    for x in (-0.14, 0.14):
        flex(p, [(x, 1.12, -0.13), (x, 1.12, -0.28), (x * 0.9, 1.05, -0.40), (x * 0.9, 1.05, -0.55)], 0.038)
    p.done()


def ramp():
    """Up to the grinder's mouth, wide enough for a hauler. Its top is 1.4 up, z -1.9 to 0; it runs down to z -6."""
    p = Piece("Ramp")
    # The landing: thick planks with gaps to let the fines fall through.
    for k in range(10):
        pod(p, "deck", up(0, 1.345, -0.095 - k * 0.190), (2.92, 0.170, 0.050), 0.030, 0.010, 0.002, 3, 3)
    for x in (-1.2, 0.0, 1.2):
        bar(p, "frame", at(x, 1.28, -0.95), (0.14, 0.13, 1.88), 0.022)
    a, b = Vector((0, 1.375, -1.9)), Vector((0, 0.0, -6.0))
    way = b - a
    p.box("deck", aim(a, b), (2.96, way.length, 0.05), 0.012)
    for k in range(13):  # rounded treads to push against
        q = a.lerp(b, (k + 0.75) / 13.6)
        pod(p, "steel", at(0, q.y + 0.018, q.z, 0, -90 - 18.5), (2.60, 0.085, 0.026), 0.040, 0.012, 0.002, 3, 3)
    loft(p, "steel", up(0, 0, -5.93), [(2.90, 0.30, 0.06, 0), (2.90, 0.30, 0.06, 0.012), (2.86, 0.18, 0.05, 0.03, 0, -0.04)], n=3)
    for s in (-1, 1):
        x = s * 1.485
        # A deep side: pressed yellow stringer over a slate skirt with round lightening holes.
        side = [(0.04, 1.44), (-1.94, 1.44), (-6.02, 0.07), (-6.02, 0.0), (-5.55, 0.0), (-1.88, 1.20), (0.04, 1.20)]
        p.slab("line", at(x, 0, 0, -90), side, 0.10, 0.022)
        skirt = [(-0.02, 1.22), (-1.90, 1.22), (-5.0, 0.19), (-5.0, 0.03), (-4.4, 0.0), (-0.12, 0.0), (-0.02, 0.10)]
        p.slab("frame", at(s * 1.45, 0, 0, -90), skirt, 0.09, 0.020)
        for z, h, w in ((-0.55, 0.62, 0.62), (-1.36, 0.62, 0.62), (-2.17, 0.54, 0.62), (-2.98, 0.42, 0.62), (-3.72, 0.30, 0.50)):
            pod(p, "shell_dark", at(s * 1.494, h, z, s * 90), (w, h * 1.18, 0.006), 0.10, 0.003, 0.001)
            pod(p, "liner_dark", at(s * 1.494, h, z, s * 90), (w - 0.06, h * 1.18 - 0.06, 0.016), 0.08, 0.008, 0.001)
        # Rails as thick as an arm, with a mid bar, on cast feet.
        for z in (-0.12, -1.0, -1.88):
            p.tube("line", (x, 1.40, z), (x, 2.30, z), 0.032, 16)
            p.lathe("frame", at(x, 1.43, z), [(0, 0), (0.062, 0), (0.066, 0.012), (0.060, 0.03), (0.040, 0.05), (0.038, 0.085), (0, 0.085)], 20)
        p.pipe("line", [(x, 1.42, -0.12), (x, 2.30, -0.12), (x, 2.30, -1.90), (x, 1.12, -5.42), (x, 0.18, -5.42)], 0.034, 0.17, 16)
        p.pipe("line", [(x, 1.87, -0.12), (x, 1.87, -1.90), (x, 0.68, -5.42)], 0.024, 0.14, 12)
        q = a.lerp(b, 0.44)
        p.tube("line", (x, q.y, q.z), (x, q.y + 0.93, q.z), 0.032, 16)
        p.lathe("rubber", aim((x, 2.30, -0.45), (x, 2.30, -1.55)), [(0.033, -0.55), (0.040, -0.545), (0.042, -0.53), (0.042, 0.53), (0.040, 0.545), (0.033, 0.55)], 18)
    p.done()

    p = Piece("Tray")  # what comes down the chute lands here: a deep pressed tub on two skids
    t = up()
    loft(p, "grinder", t, [(1.56, 0.92, 0.10, 0.075), (1.60, 0.96, 0.12, 0.085), (1.74, 1.10, 0.17, 0.44), (1.76, 1.12, 0.18, 0.465), (1.80, 1.16, 0.20, 0.468), (1.83, 1.19, 0.21, 0.480), (1.83, 1.19, 0.21, 0.505), (1.80, 1.16, 0.20, 0.520), (1.70, 1.06, 0.15, 0.520), (1.675, 1.035, 0.14, 0.505), (1.66, 1.02, 0.14, 0.45), (1.54, 0.90, 0.09, 0.120), (1.50, 0.86, 0.07, 0.108)])
    for s in (-1, 1):
        p.slab("frame", at(s * 0.52, 0, 0, 90), [(-0.50, 0.0), (0.50, 0.0), (0.55, 0.05), (0.55, 0.095), (-0.55, 0.095), (-0.55, 0.05)], 0.18, 0.022)
        for z in (-1, 1):  # ribs pressed into the long sides
            for x in (-0.55, 0.0, 0.55) if s > 0 else ():
                pod(p, "grinder", at(x, 0.265, z * 0.505, 0 if z > 0 else 180) @ at(0, 0, 0, 0, 10.7), (0.30, 0.28, 0.040), 0.09, 0.020)
        pod(p, "shell_dark", at(s * 0.835, 0.30, 0, s * 90) @ at(0, 0, 0, 0, 10.7), (0.42, 0.17, 0.018), 0.07, 0.008)
        grab(p, at(s * 0.852, 0.31, 0, s * 90) @ at(0, 0, 0, 0, 10.7), 0.28, 0.055, 0.016, "frame")
    p.done()


# --- things to carry -------------------------------------------------------------------------

def hoop(p, mat, where, line, thick, sides=10):
    """A tube bent round a closed line in x and y of `where`."""
    pts, rows = [Vector((x, y, 0)) for x, y in line], []
    pts = [q for k, q in enumerate(pts) if (q - pts[k - 1]).length > 1e-5]
    for k, q in enumerate(pts):
        way = (pts[(k + 1) % len(pts)] - pts[k - 1]).normalized()
        out = Vector((way.y, -way.x, 0))
        rows.append([where @ (q + (out * math.cos(b) + Vector((0, 0, 1)) * math.sin(b)) * thick) for b in [j * math.tau / sides for j in range(sides)]])
    skin(p, mat, rows, loop=True, smooth=True)


def gyre():
    """A flywheel to carry by hand: a mill's ring drive made small. A heavy wheel in an open cage, two red bars to lift
    it by, one plug on its back towards -z. The wheel is a piece of its own and turns about z."""
    p = Piece("Gyre")
    # Two thick cast plates with a round opening, held apart by four fat posts: the wheel shows from every side.
    bezel(p, "motor", at(0, 0, 0.092), (0.400, 0.400, 0.125), (0.292, 0.292, 0.1455), 0.050, 0.020, n=8, lip=0.014)
    bezel(p, "motor", at(0, 0, -0.050, 180), (0.400, 0.400, 0.125), (0.250, 0.250, 0.1245), 0.046, 0.020, n=8, lip=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe("frame", at(sx * 0.129, sy * 0.129, 0, 0, FACE), [(0.026, -0.060), (0.026, -0.044), (0.020, -0.034), (0.020, 0.078), (0.026, 0.088), (0.026, 0.100)], 20)
            for z, t in ((0.1405, FACE), (-0.0945, -FACE)):
                p.lathe("steel", at(sx * 0.129, sy * 0.129, z, 0, t), [(0, 0), (0.017, 0), (0.017, 0.006), (0.013, 0.009), (0.009, 0.009), (0.008, 0.002), (0, 0.002)], 16)
    # The back: a deep teal stator with its copper showing at the rim, webbed to the rear hoop.
    p.lathe("frame", at(0, 0, 0, 0, FACE), [(0, -0.122), (0.070, -0.122), (0.105, -0.115), (0.126, -0.100), (0.134, -0.080), (0.134, -0.056), (0.128, -0.050), (0, -0.050)], 36)
    for k in range(12):
        q = at(0, 0, -0.066, 0, 0, k * 30 + 15) @ at(0, 0.128, 0)
        pod(p, "copper", q @ at(0, 0, 0, 0, -90) @ at(0, 0, -0.008), (0.044, 0.026, 0.018), 0.010, 0.007, 0.002, 3, 3)
    # The plug, seated as a cable's is, with its middle at z -0.11.
    w = at(0, 0, -0.11, 0, -FACE)
    p.lathe("rubber", w, [(0.055, 0.004), (0.058, 0.010), (0.052, 0.020), (0.036, 0.026), (0, 0.026)], 26)
    p.lathe("accent", w, [(0.034, 0.022), (0.044, 0.024), (0.0465, 0.029), (0.0465, 0.050), (0.0440, 0.056), (0.030, 0.058)], 28)
    p.lathe("bronze", w, [(0.030, 0.055), (0.030, 0.092), (0.026, 0.098), (0, 0.098)], 22)
    # The front: a bearing on a stout three-legged bridge, the wheel plain to see behind it.
    for k in range(3):
        a = math.radians(90 + k * 120)
        reach = 0.170
        p.pipe("frame", [(reach * math.cos(a), reach * math.sin(a), 0.116), (0.10 * math.cos(a), 0.10 * math.sin(a), 0.136), (0, 0, 0.138)], 0.017, 0.05, 12)
    p.lathe("frame", at(0, 0, 0, 0, FACE), [(0, 0.112), (0.034, 0.112), (0.042, 0.120), (0.042, 0.146), (0.034, 0.156), (0, 0.158)], 26)
    p.lathe("steel", at(0, 0, 0, 0, FACE), [(0.020, 0.156), (0.020, 0.162), (0.015, 0.165), (0, 0.165)], 6)
    # Lifting bars, one each side, fat enough for a droid's hand.
    for s in (-1, 1):
        for y in (-0.095, 0.095):
            p.pipe("frame", [(s * 0.176, y, 0.030), (s * 0.206, y, 0.030)], 0.019, 0, 14)
            p.lathe("frame", at(s * 0.206, y, 0.030), [(0, -0.026), (0.018, -0.026), (0.023, -0.018), (0.023, 0.018), (0.018, 0.026), (0, 0.026)], 18)
            loft(p, "frame", at(s * 0.183, y, -0.060), [(0.036, 0.040, 0.012, 0), (0.036, 0.040, 0.012, 0.165)], n=3)
        p.lathe("red", at(s * 0.206, 0, 0.030), [(0.015, -0.074), (0.0185, -0.068), (0.0200, -0.050), (0.0175, -0.030), (0.0195, -0.010), (0.0195, 0.010), (0.0175, 0.030), (0.0200, 0.050), (0.0185, 0.068), (0.015, 0.074)], 18)
    # Rubber feet, so that it can be stood on its edge.
    for x in (-0.085, 0.085):
        pod(p, "rubber", at(x, -0.190, 0.029, 0, 90), (0.080, 0.235, 0.030), 0.020, 0.012, 0.002, 4, 3)
    p.done()

    p = Piece("GyreWheel")  # a solid rim 0.145 out and 0.13 deep, turning about z with 1 cm to spare all round
    w = at(0, 0, 0.032, 0, FACE)
    p.lathe("steel", w, [(0.112, -0.058), (0.138, -0.058), (0.145, -0.050), (0.145, -0.012), (0.139, -0.006), (0.139, 0.006), (0.145, 0.012), (0.145, 0.050), (0.138, 0.058), (0.112, 0.058), (0.106, 0.050), (0.106, -0.050), (0.112, -0.058)], 48)
    p.lathe("seam", w, [(0.118, 0.0575), (0.119, 0.0605), (0.131, 0.0605), (0.132, 0.0575)], 48)
    p.lathe("shell_dark", w, [(0.108, -0.020), (0.030, -0.030), (0, -0.030)], 36)
    p.lathe("shell_dark", w, [(0.108, 0.020), (0.030, 0.030), (0, 0.030)], 36)
    for k in range(5):  # webs, and a weight let into the rim beside each, so that turning shows
        q = at(0, 0, 0.032, 0, 0, k * 72)
        p.slab("motor", q, [(-0.018, 0.026), (0.018, 0.026), (0.026, 0.110), (-0.026, 0.110)], 0.088, 0.010)
        p.lathe("bronze", at(0, 0, 0.032, 0, 0, k * 72 + 36) @ at(0, 0.088, 0.0, 0, FACE), [(0, 0.0), (0.017, 0.0), (0.017, 0.030), (0.013, 0.034), (0, 0.034)], 16)
    p.lathe("steel", w, [(0, -0.070), (0.026, -0.070), (0.034, -0.060), (0.034, 0.060), (0.026, 0.072), (0, 0.072)], 26)
    p.done()


def junk():
    p = Piece("JunkChair")  # an operator's seat, torn off its post
    base = up(0, -0.155, 0.02)
    loft(p, "shell_dark", base, [(0.40, 0.40, 0.10, 0), (0.50, 0.49, 0.14, 0.018), (0.54, 0.53, 0.16, 0.050), (0.55, 0.54, 0.16, 0.072), (0.53, 0.52, 0.15, 0.080)])
    pod(p, "cloth", base @ at(0, -0.02, 0.060), (0.46, 0.44, 0.075), 0.13, 0.050, n=7, turns=6)
    for s in (-1, 1):  # raised thigh rolls
        p.lathe("cloth", at(s * 0.215, -0.050, 0.03, 0, FACE), [(0, -0.20), (0.026, -0.195), (0.040, -0.17), (0.044, -0.10), (0.044, 0.12), (0.040, 0.17), (0.026, 0.195), (0, 0.20)], 20)
    b = at(0, 0.24, -0.245, 0, -13)
    loft(p, "shell_dark", b @ at(0, 0, -0.05), [(0.36, 0.52, 0.12, 0), (0.46, 0.61, 0.16, 0.015), (0.49, 0.64, 0.17, 0.045), (0.48, 0.63, 0.165, 0.062)])
    for y, w, h in ((-0.155, 0.37, 0.24), (0.095, 0.39, 0.22)):
        pod(p, "cloth", b @ at(0, y, 0.005), (w, h, 0.070), 0.09, 0.046, n=7, turns=6)
    for x in (-0.07, 0.07):
        p.tube("steel", b @ Vector((x, 0.28, -0.02)), b @ Vector((x, 0.40, -0.02)), 0.012, 10)
    pod(p, "cloth", b @ at(0, 0.40, -0.055), (0.27, 0.13, 0.085), 0.055, 0.036)
    for s in (-1, 1):
        p.pipe("frame", [(s * 0.23, -0.12, -0.12), (s * 0.315, -0.11, -0.12), (s * 0.315, 0.085, -0.10)], 0.022, 0.06, 12)
        loft(p, "rubber", at(s * 0.315, 0.098, -0.17), [(0.052, 0.034, 0.015, 0), (0.066, 0.046, 0.021, 0.012), (0.074, 0.048, 0.022, 0.16), (0.066, 0.046, 0.021, 0.318), (0.050, 0.034, 0.015, 0.33)], n=5)
    pod(p, "frame", at(0, -0.150, 0.01, 0, 90), (0.26, 0.24, 0.05), 0.06, 0.018)
    p.lathe("steel", at(0, -0.36, 0), [(0, 0), (0.030, 0.004), (0.034, 0.02), (0.034, 0.10), (0.050, 0.105), (0.050, 0.165), (0, 0.165)], 22)
    flex(p, [(0.10, -0.18, -0.06), (0.14, -0.26, -0.10), (0.12, -0.32, -0.02), (0.18, -0.35, 0.05)], 0.011, rib=False, ends="bronze")
    p.done()

    p = Piece("JunkFan")  # an axial fan in its square shroud
    bezel(p, "liner_dark", at(0, 0, -0.10), (0.80, 0.80, 0.17), (0.690, 0.690, 0.345), 0.20, 0.034, n=9, lip=0.022)
    p.lathe("shadow", at(0, 0, 0, 0, FACE), [(0.344, 0.02), (0.336, 0.0), (0.344, -0.02)], 48)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe("rubber", at(sx * 0.325, sy * 0.325, 0.094, 0, FACE), [(0, 0), (0.030, 0), (0.030, 0.014), (0.022, 0.022), (0, 0.022)], 18)
    p.lathe("motor", at(0, 0, 0, 0, FACE), [(0, -0.115), (0.075, -0.115), (0.100, -0.105), (0.108, -0.08), (0.108, 0.01), (0, 0.01)], 32)
    p.lathe("liner", at(0, 0, 0, 0, FACE), [(0.104, 0.0), (0.112, 0.02), (0.110, 0.05), (0.092, 0.085), (0.055, 0.108), (0, 0.115)], 32)
    for k in range(6):
        p.slab("liner", at(0, 0, 0.012, 0, 0, k * 60) @ at(0, 0.215, 0, 30), [(-0.045, -0.125), (0.045, -0.125), (0.085, 0.02), (0.092, 0.095), (0.070, 0.118), (-0.055, 0.118), (-0.075, 0.04)], 0.016, 0.006)
    for k in range(3):
        a = math.radians(k * 120 + 30)
        p.pipe("frame", [(0.09 * math.cos(a), 0.09 * math.sin(a), -0.085), (0.352 * math.cos(a), 0.352 * math.sin(a), -0.085)], 0.022, 0, 12)
    flex(p, [(0.06, 0.05, -0.112), (0.14, 0.12, -0.155), (0.26, 0.22, -0.150), (0.36, 0.28, -0.12), (0.44, 0.24, -0.06), (0.45, 0.14, -0.02)], 0.013, rib=False, ends="bronze")
    p.done()

    p = Piece("JunkMotor")  # a motor off something
    w = at(0, 0, 0, 0, 0, 90)  # the lathe's y runs to -x
    p.lathe("motor", w, [(0, -0.255), (0.09, -0.255), (0.145, -0.240), (0.168, -0.215), (0.172, -0.165), (0.155, -0.155), (0.150, -0.145), (0.150, 0.135), (0.165, 0.145), (0.170, 0.165), (0.170, 0.195), (0.158, 0.215), (0.10, 0.235), (0.062, 0.240), (0.062, 0.262), (0, 0.262)], 40)
    for k in range(20):
        a = k * 18
        if 65 < a < 120 or 245 < a < 300:
            continue
        p.slab("motor", at(0.005, 0, 0, 0, a), [(-0.138, 0.140), (0.138, 0.140), (0.138, 0.166), (0.126, 0.174), (-0.126, 0.174), (-0.138, 0.166)], 0.017, 0.005)
    p.lathe("shadow", at(0.257, 0, 0, 0, 0, -90), [(0.075, -0.003), (0.075, 0.001), (0, 0.001)], 24)
    for k in range(6):
        p.box("motor", at(0.258, 0, 0, 0, k * 30), (0.006, 0.15, 0.012), 0.002)
    p.lathe("steel", w, [(0, 0.255), (0.030, 0.255), (0.030, 0.330), (0.026, 0.336), (0, 0.336)], 22)
    p.box("steel", at(-0.300, 0.028, 0), (0.055, 0.012, 0.012), 0.002)
    pod(p, "liner", up(0.01, 0.150, 0.0), (0.19, 0.145, 0.085), 0.035, 0.018)
    pod(p, "frame", up(0.01, 0.233, 0.0), (0.16, 0.115, 0.012), 0.026, 0.006)
    gland(p, at(0.01, 0.190, 0.072, 0, FACE), 0.017)
    flex(p, [(0.01, 0.190, 0.110), (0.015, 0.165, 0.175), (0.05, 0.09, 0.205), (0.10, 0.02, 0.195)], 0.0145, rib=False, ends=None)
    p.lathe("copper", aim((0.10, 0.02, 0.195), (0.112, -0.005, 0.190)), [(0, -0.008), (0.008, -0.008), (0.008, 0.022), (0, 0.022)], 8)
    for x in (-0.095, 0.105):  # cast feet
        p.slab("motor", at(x, 0, 0, 90), [(-0.165, -0.205), (0.165, -0.205), (0.165, -0.178), (0.13, -0.165), (0.105, -0.09), (-0.105, -0.09), (-0.13, -0.165), (-0.165, -0.178)], 0.050, 0.010)
    p.done()

    p = Piece("JunkPanel")  # a wall panel, bent when it came down: a thick pressed skin on three bowed ribs
    n = 12

    def bow(x):
        return 0.105 * math.sin((x + 0.49) / 0.98 * math.pi * 0.86) + 0.012 * math.sin(x * 11)
    rows = []
    for k in range(n + 1):
        x = -0.49 + 0.98 * k / n
        edge = max(0.0, abs(x) - 0.40) / 0.09
        h = 0.345 - 0.10 * edge ** 2
        rows.append([Vector((x, y * h / 0.345, bow(x) + z)) for y, z in [(-0.345, -0.010), (-0.340, 0.004), (-0.318, 0.013), (0.318, 0.013), (0.340, 0.004), (0.345, -0.010), (0.33, -0.014), (-0.33, -0.014)]])
    skin(p, "liner", rows)
    rows = [[Vector((x, y, bow(x) + z)) for y, z in ((-0.20, 0.010), (-0.19, 0.022), (0.19, 0.022), (0.20, 0.010))] for x in [-0.33 + 0.66 * k / 8 for k in range(9)]]
    skin(p, "liner", rows)
    for y in (-0.24, 0.0, 0.24):
        line = [-0.44 + 0.88 * k / 10 for k in range(11)]
        skin(p, "frame", [[Vector((x, y + a, bow(x) + b)) for a, b in ((-0.035, -0.012), (0.035, -0.012), (0.026, -0.052), (-0.026, -0.052))] for x in line])
    pod(p, "shell_dark", at(0.16, 0.03, bow(0.16) + 0.012, 8), (0.20, 0.22, 0.026), 0.045, 0.010)
    for k, to in enumerate((((0.13, -0.14, 0.165), (0.05, -0.30, 0.150), (0.10, -0.40, 0.090)), ((0.22, -0.13, 0.150), (0.24, -0.27, 0.135), (0.19, -0.36, 0.100)))):
        flex(p, [(0.13 + k * 0.06, 0.02, bow(0.16) + 0.030), (0.13 + k * 0.06, -0.05, bow(0.16) + 0.065), *to], 0.0125, rib=False, ends="bronze")
    screws(p, at(0, 0, bow(-0.4) + 0.013), [(-0.42, -0.21), (-0.42, 0.21)], 0.010)
    p.done()

    p = Piece("JunkPipe")  # an elbow with both its flanges, half its lagging still on
    p.pipe("pipe", [(-0.46, -0.16, 0), (0.24, -0.16, 0), (0.24, 0.36, 0)], 0.085, 0.24, 26)
    joint(p, (-0.455, -0.16, 0), (0, -0.16, 0), 0.085, wide=0.026)
    joint(p, (0.24, 0.355, 0), (0.24, 0, 0), 0.085, wide=0.026)
    p.lathe("cloth", at(-0.17, -0.16, 0, 0, 0, 90), [(0.084, -0.13), (0.108, -0.128), (0.118, -0.115), (0.121, -0.04), (0.117, 0.03), (0.122, 0.09), (0.112, 0.118), (0.084, 0.125)], 26)
    for x in (-0.255, -0.095):
        p.lathe("steel", at(x, -0.16, 0, 0, 0, 90), [(0.112, -0.012), (0.1245, -0.010), (0.1245, 0.010), (0.112, 0.012)], 26)
    p.lathe("bronze", at(0.12, -0.085, 0), [(0.032, 0), (0.032, 0.035), (0.024, 0.040), (0.024, 0.070), (0, 0.070)], 6, 0.003)
    p.lathe("shadow", at(-0.482, -0.16, 0, 0, 0, 90), [(0.080, -0.004), (0.080, 0.002), (0, 0.002)], 24)
    p.lathe("shadow", at(0.24, 0.380, 0), [(0.080, -0.004), (0.080, 0.003), (0, 0.003)], 24)
    p.done()

    p = Piece("JunkBox")  # an instrument case with its lid gone: thick cards in a rack, a coil, a dead dial
    bezel(p, "liner_dark", at(0, 0, -0.195), (0.52, 0.34, 0.075), (0.445, 0.265, 0.040), 0.36, 0.032)
    pod(p, "liner_dark", at(0, 0, -0.205), (0.48, 0.30, 0.10), 0.06, 0.01)
    p.box("shadow", at(0, 0, -0.085), (0.46, 0.28, 0.02), 0)
    for k in range(4):
        x = -0.175 + k * 0.062
        pod(p, "green", at(x, 0, -0.075, 90) @ at(-0.12, 0, -0.006), (0.24, 0.235, 0.014), 0.012, 0.004, 0.002, 3, 2)
        p.box("ceramic", at(x, 0.0, 0.150), (0.024, 0.20, 0.018), 0.005)
        for y in (-0.06, 0.06):
            p.box("shell_dark", at(x + 0.012, y, 0.105), (0.020, 0.07, 0.045), 0.004)
    pod(p, "liner", at(0.135, 0.0, 0.08), (0.155, 0.250, 0.075), 0.03, 0.014)
    p.lathe("frame", at(0.135, 0.050, 0.154, 0, FACE), [(0, 0), (0.054, 0), (0.054, 0.010), (0.046, 0.016), (0.042, 0.006), (0, 0.006)], 26)
    p.lathe("ceramic", at(0.135, 0.050, 0.154, 0, FACE), [(0.041, 0.0065), (0, 0.0065)], 24)
    p.box("shell_dark", at(0.147, 0.062, 0.1615, 0, 0, -40), (0.006, 0.040, 0.002), 0)
    for x in (0.10, 0.17):
        p.lathe("shell_dark", at(x, -0.070, 0.153, 0, FACE), [(0, 0), (0.021, 0), (0.021, 0.016), (0.016, 0.022), (0, 0.022)], 18)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe("rubber", at(sx * 0.205, sy * 0.125, -0.206, 0, -FACE), [(0, 0), (0.024, 0), (0.024, 0.010), (0.018, 0.016), (0, 0.016)], 14)
    p.pipe("rubber", [(-0.11, 0.165, -0.02), (-0.11, 0.215, -0.02), (0.11, 0.215, -0.02), (0.11, 0.165, -0.02)], 0.016, 0.045, 12)
    for k in range(2):
        flex(p, [(-0.05 + k * 0.05, -0.10, 0.12), (-0.04 + k * 0.06, -0.15, 0.20), (0.03 + k * 0.08, -0.20, 0.23), (0.10 + k * 0.09, -0.185, 0.17 + k * 0.04)], 0.0105, rib=False, ends="bronze")
    p.done()

    p = Piece("JunkDrum")  # a keg of resin, long since set: square-shouldered, with a clamped lid and a dribble down one side
    u = up()
    loft(p, "liner", u, [(0.44, 0.44, 0.15, -0.44), (0.52, 0.52, 0.19, -0.43), (0.555, 0.555, 0.20, -0.40), (0.565, 0.565, 0.205, -0.34), (0.565, 0.565, 0.205, 0.26), (0.55, 0.55, 0.20, 0.30), (0.50, 0.50, 0.19, 0.325)], n=7)
    for z, k in ((-0.20, 0.0), (0.10, 0.0)):
        loft(p, "frame", u, [(0.562, 0.562, 0.204, z - 0.030), (0.582, 0.582, 0.212, z - 0.022), (0.582, 0.582, 0.212, z + 0.022), (0.562, 0.562, 0.204, z + 0.030)], ends=False, n=7)
    loft(p, "line", u, [(0.52, 0.52, 0.19, 0.316), (0.570, 0.570, 0.21, 0.322), (0.580, 0.580, 0.214, 0.335), (0.580, 0.580, 0.214, 0.362), (0.565, 0.565, 0.208, 0.378), (0.51, 0.51, 0.19, 0.386), (0.49, 0.49, 0.18, 0.374), (0.20, 0.20, 0.07, 0.374)], n=7)
    for yaw in (0, 90, 180, 270):
        pod(p, "steel", at(0, 0, 0, yaw) @ at(0, 0.325, 0.285), (0.085, 0.100, 0.022), 0.022, 0.010, 0.002, 4, 3)
    p.lathe("steel", at(0.13, 0.372, 0.10), [(0, 0), (0.052, 0), (0.052, 0.016), (0.040, 0.022), (0.040, 0.038), (0.034, 0.044), (0, 0.044)], 22)
    p.pipe("frame", [(-0.11, 0.37, -0.08), (-0.11, 0.420, -0.08), (0.11, 0.420, -0.08), (0.11, 0.37, -0.08)], 0.015, 0.04, 12)
    loft(p, "shell", at(0.20, 0, 0.279), [(0.085, 0.60, 0.040, -0.01, 0, 0.02), (0.080, 0.59, 0.040, 0.008, 0, 0.02), (0.045, 0.55, 0.022, 0.018, 0, 0.02)])
    p.lathe("shell", at(0.20, -0.255, 0.283), [(0, -0.050), (0.026, -0.040), (0.036, -0.018), (0.030, 0.010), (0.014, 0.034), (0, 0.040)], 16)
    pod(p, "ceramic", at(0, -0.055, 0.2815), (0.24, 0.17, 0.006), 0.03, 0.003, 0.001)
    p.slab("accent", at(0, -0.055, 0.289), [(-0.05, -0.045), (0.05, -0.045), (0, 0.048)], 0.003, 0)
    p.done()

    p = Piece("JunkCoil")  # the winding out of a transformer: fat turns, clamped between pale blocks
    w = at(0, 0, 0, 0, FACE)
    for k in range(4):
        for j in range(2):
            ring(p, "copper", w @ at(0, -0.081 + k * 0.054, 0), 0.190 + j * 0.054, 0.0285, 40, 9)
    p.lathe("shell_dark", w, [(0.166, -0.10), (0.166, 0.10), (0.186, 0.10), (0.186, -0.10), (0.166, -0.10)], 40)
    for k in range(4):
        q = at(0, 0, 0, 0, 0, k * 90 + 20)
        for s in (-1, 1):
            pod(p, "ceramic", q @ at(0, 0.219, s * 0.098, 0 if s > 0 else 180), (0.066, 0.150, 0.034), 0.018, 0.010, 0.002, 4, 3)
        pod(p, "ceramic", q @ at(0, 0.262, 0, 0, -90), (0.060, 0.205, 0.028), 0.016, 0.010, 0.002, 4, 3)
        p.lathe("steel", q @ at(0, 0.255, 0.130, 0, FACE), [(0, 0), (0.014, 0), (0.014, 0.010), (0, 0.012)], 6)
    p.pipe("copper", [(0.20, -0.10, 0.075), (0.29, -0.17, 0.10), (0.37, -0.13, 0.05)], 0.024, 0.08, 12)
    p.lathe("bronze", aim((0.37, -0.13, 0.05), (0.392, -0.118, 0.036)), [(0, -0.01), (0.030, -0.01), (0.030, 0.022), (0, 0.022)], 6, 0.002)
    p.done()

    p = Piece("JunkRack")  # a control rack, heavy, half its trays gone
    bezel(p, "liner_dark", at(0, 0, -0.27), (0.66, 1.41, 0.10), (0.555, 1.290, 0.045), 0.525, 0.040)
    pod(p, "frame", at(0, 0, -0.275), (0.62, 1.36, 0.03), 0.08, 0.01)
    p.box("shadow", at(0, 0, -0.225), (0.57, 1.31, 0.02), 0)
    for x in (-0.262, 0.262):
        bar(p, "frame", at(x, 0, 0.205), (0.036, 1.29, 0.03), 0.022)
    for y, high, out in ((-0.545, 0.180, 0.0), (-0.345, 0.180, 0.0), (0.30, 0.180, 0.055), (0.535, 0.200, 0.0)):
        z = 0.02 + out
        pod(p, "liner", at(0, y, z - 0.15), (0.535, high, 0.360), 0.030, 0.014)
        pod(p, "shell_dark", at(-0.085, y, z + 0.209), (0.29, high * 0.56, 0.007), 0.022, 0.003, 0.001)
        for j in range(3):
            p.lathe("frame", at(0.115 + j * 0.042, y - high * 0.12, z + 0.208, 0, FACE), [(0, 0), (0.014, 0), (0.014, 0.010), (0.010, 0.014), (0, 0.014)], 14)
        for s in (-1, 1):
            grab(p, at(s * 0.238, y, z + 0.208, 0, 0, 90), high * 0.62, 0.038, 0.0095)
    for k in range(4):  # what the missing trays were wired to
        x = -0.18 + k * 0.12
        flex(p, [(x, 0.17, -0.10), (x + 0.02, 0.06, 0.06), (x - 0.02, -0.06, 0.14 + k * 0.02), (x + 0.03, -0.18 - (k % 2) * 0.05, 0.12)], 0.0135, rib=False, ends="bronze")
    pod(p, "liner", at(0.10, -0.185, 0.03, 0, -90, 8), (0.30, 0.34, 0.03), 0.02, 0.010)
    for sx in (-1, 1):
        for z in (-0.18, 0.16):
            p.lathe("rubber", at(sx * 0.25, -0.702, z, 0, 180), [(0, 0), (0.034, 0), (0.034, 0.014), (0.026, 0.022), (0, 0.022)], 16)
    p.done()

    p = Piece("JunkCase")  # a supply case: two pressed halves, corner bumpers, toggles
    loft(p, "shell", up(), [(0.52, 0.34, 0.07, -0.195), (0.58, 0.39, 0.09, -0.186), (0.605, 0.415, 0.10, -0.160), (0.615, 0.425, 0.10, 0.052)], n=5)
    loft(p, "shell_dark", up(), [(0.590, 0.400, 0.09, 0.050), (0.590, 0.400, 0.09, 0.072)], n=5)
    loft(p, "shell", up(), [(0.615, 0.425, 0.10, 0.070), (0.605, 0.415, 0.10, 0.155), (0.58, 0.39, 0.09, 0.182), (0.52, 0.34, 0.07, 0.192)], n=5)
    for y, h in ((-0.075, 0.105), (0.122, 0.040)):
        pod(p, "shell", at(0, y, 0.200), (0.36, h, 0.020), 0.03, 0.010)
        pod(p, "shell", at(0, y, -0.200, 180), (0.36, h, 0.020), 0.03, 0.010)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for y, h in ((-0.115, 0.13), (0.130, 0.09)):
                loft(p, "rubber", up(sx * 0.256, y, sz * 0.160), [(0.100, 0.100, 0.045, -h / 2), (0.122, 0.122, 0.055, -h / 2 + 0.012), (0.122, 0.122, 0.055, h / 2 - 0.012), (0.100, 0.100, 0.045, h / 2)], n=5)
    for x in (-0.13, 0.13):
        pod(p, "steel", at(x, 0.062, 0.205), (0.062, 0.115, 0.024), 0.018, 0.009, 0.002, 4, 3)
        p.box("steel", at(x, 0.035, 0.232), (0.046, 0.046, 0.012), 0.004)
    p.pipe("rubber", [(-0.105, 0.185, 0), (-0.105, 0.232, 0), (0.105, 0.232, 0), (0.105, 0.185, 0)], 0.017, 0.042, 12)
    p.done()

    p = Piece("JunkBeam")  # a length of walkway frame, sawn at one end and torn at the other
    web = [(-0.75, -0.052), (0.74, -0.052), (0.755, -0.02), (0.72, 0.005), (0.75, 0.03), (0.735, 0.052), (-0.75, 0.052)]
    p.slab("line", at(), web, 0.020, 0.004, holes=[(x, 0, 0.030) for x in (-0.55, -0.32, -0.09, 0.14, 0.37)])
    for y in (-0.060, 0.060):
        bar(p, "line", at(0, y, 0), (1.49, 0.024, 0.13), 0.022)
    for x in (-0.66, -0.205, 0.255, 0.60):
        bar(p, "line", at(x, 0, 0), (0.024, 0.10, 0.118), 0.022)
    for z in (-0.020, 0.020):
        pod(p, "steel", at(-0.665, 0, 0.010 if z > 0 else -0.010, 0 if z > 0 else 180), (0.15, 0.090, 0.022), 0.02, 0.008)
        for u in (-0.042, 0.042):
            p.lathe("steel", at(-0.665 + u, 0, 0.031 if z > 0 else -0.031, 0, FACE if z > 0 else -FACE), [(0, 0), (0.014, 0), (0.014, 0.012), (0, 0.014)], 6)
    p.done()


def winch():
    """The hoist's winch, under the belt frame. The chain goes in at the origin."""
    p = Piece("Winch")
    p.box("frame", at(0.8, 0.56, 0), (2.90, 0.16, 0.44), 0.05)
    p.box("frame", at(0, 0.44, 0), (0.86, 0.12, 0.62), 0.04)
    for s in (-1, 1):
        shell(p, "accent", at(0, 0.18, s * 0.17), (0.66, 0.52, 0.06), 0.16, 0.02)
        p.lathe("steel", at(0, 0.18, s * 0.20, 0, 90 * s), [(0, 0), (0.105, 0), (0.105, 0.022), (0.090, 0.034), (0.045, 0.036), (0.040, 0.050), (0, 0.050)], 28)
        p.bolts("steel", [at(x, 0.18 + y, s * 0.202, 0, 90 * s) for x in (-0.25, 0.25) for y in (-0.17, 0.17)], 0.020, 0.018)
    p.lathe("iron", at(0, 0.18, 0, 0, 90), [(0, -0.14), (0.215, -0.14), (0.215, -0.105), (0.150, -0.075), (0.150, 0.075), (0.215, 0.105), (0.215, 0.14), (0, 0.14)], 32)
    p.lathe("motor", at(0.50, 0.20, 0, 0, 0, 90), [(0, -0.30), (0.150, -0.30), (0.165, -0.28), (0.165, 0.10), (0.150, 0.13), (0, 0.13)], 28)
    for k in range(5):
        p.lathe("motor", at(0.50, 0.20, 0, 0, 0, 90), [(0.16, -0.075 * k + 0.045), (0.186, -0.075 * k + 0.045), (0.186, -0.075 * k + 0.015), (0.16, -0.075 * k + 0.015)], 28)
    p.lathe("frame", at(0, 0.0, 0), [(0.055, -0.05), (0.105, -0.05), (0.125, -0.03), (0.125, 0.0), (0.085, 0.05), (0.055, 0.05)], 24)
    p.done()


def parts():
    p = Piece("PartFuse")  # a fat pale barrel in two brass cups, with a tab to pull it by and an amber band
    p.lathe("ceramic", at(), [(0, -0.095), (0.036, -0.095), (0.036, -0.078), (0.043, -0.072), (0.0455, -0.060), (0.0455, 0.060), (0.043, 0.072), (0.036, 0.078), (0.036, 0.095), (0, 0.095)], 32)
    for s in (-1, 1):
        p.lathe("copper", at(0, s * 0.118, 0), [(0, -0.040), (0.044, -0.040), (0.0485, -0.034), (0.0485, 0.026), (0.044, 0.034), (0.030, 0.040), (0, 0.040)], 32)
        p.lathe("rubber", at(0, s * 0.118, 0), [(0.048, -0.008), (0.0500, -0.005), (0.0500, 0.005), (0.048, 0.008)], 32)
        pod(p, "copper", at(0, s * 0.150, 0, 0, -90 * s), (0.046, 0.020, 0.030), 0.007, 0.005, 0.001, 3, 3)
    p.lathe("window", at(), [(0.0450, -0.010), (0.0468, -0.006), (0.0468, 0.006), (0.0450, 0.010)], 32)
    pod(p, "red", at(0, 0.0, 0.040), (0.030, 0.092, 0.030), 0.013, 0.008, 0.001, 4, 3)
    p.done()

    p = Piece("PartRelay")  # a cartridge with a hole through its middle: the seat in the drive comes through it
    back = at(0, 0, -0.036)
    bezel(p, "shell_dark", back, (0.300, 0.360, 0.050), (0.150, 0.150, 0.0745), 0.040, 0.012, n=9, lip=0.006)
    bezel(p, "liner", back @ at(0, 0, 0.034), (0.284, 0.344, 0.046), (0.158, 0.158, 0.0785), 0.052, 0.022, n=9, lip=0.014)
    p.lathe("window", at(0, 0, 0, 0, FACE), [(0.0790, 0.036), (0.0800, 0.0445), (0.0860, 0.0500), (0.0900, 0.0500), (0.0915, 0.0470)], 40)
    for y in (0.128, -0.128):  # three sealed switches above, three below
        for x in (-0.078, 0.0, 0.078):
            pod(p, "motor" if y > 0 else "ceramic", at(x, y, 0.045), (0.066, 0.056, 0.022), 0.016, 0.008, 0.001, 4, 3)
    for s in (-1, 1):  # a red grip down each side
        p.pipe("red", [(s * 0.122, -0.058, 0.044), (s * 0.122, -0.058, 0.078), (s * 0.122, 0.058, 0.078), (s * 0.122, 0.058, 0.044)], 0.0105, 0.022, 10)
        for y in (-0.13, 0.13):
            pod(p, "bronze", at(s * 0.115, y, -0.034, 180), (0.034, 0.075, 0.012), 0.008, 0.004, 0.001, 3, 3)
    p.done()

    p = Piece("PartCell")  # a droid's cell: a pale block in a dark cradle, a red grip, two fat studs
    loft(p, "shell_dark", at(-0.195, 0, 0, 90), [(0.20, 0.17, 0.05, 0), (0.235, 0.205, 0.06, 0.012), (0.235, 0.205, 0.06, 0.378), (0.20, 0.17, 0.05, 0.390)])
    for x0, x1 in ((-0.180, -0.068), (-0.056, 0.056), (0.068, 0.180)):
        d = x1 - x0
        loft(p, "ceramic", at(x0, 0, 0, 90), [(0.235, 0.205, 0.060, 0), (0.248, 0.218, 0.066, 0.004), (0.254, 0.224, 0.069, 0.014), (0.254, 0.224, 0.069, d - 0.014), (0.248, 0.218, 0.066, d - 0.004), (0.235, 0.205, 0.060, d)])
    pod(p, "window", at(0, -0.02, 0.1262), (0.070, 0.018, 0.005), 0.008, 0.002, 0.001, 4, 2)
    for s in (-1, 1):
        loft(p, "frame", up(s * 0.110, 0.100, 0), [(0.050, 0.070, 0.02, 0), (0.036, 0.046, 0.015, 0.022), (0.034, 0.042, 0.014, 0.062)] + roll(0.034, 0.042, 0.014, 0.076, 0.010, 3), n=4)
    p.lathe("red", at(0, 0.160, 0, 0, 0, 90), [(0, -0.096), (0.015, -0.096), (0.019, -0.088), (0.020, -0.066), (0.0175, -0.042), (0.0190, -0.014), (0.0190, 0.014), (0.0175, 0.042), (0.020, 0.066), (0.019, 0.088), (0.015, 0.096), (0, 0.096)], 18)
    for z in (-0.055, 0.055):
        p.lathe("bronze", at(0.193, 0, z, 0, 0, -90), [(0, 0), (0.030, 0), (0.030, 0.006), (0.021, 0.010), (0.021, 0.026), (0.017, 0.030), (0, 0.030)], 18)
    for z in (-0.07, 0.07):
        pod(p, "rubber", at(0, -0.108, z, 0, 90), (0.30, 0.045, 0.012), 0.018, 0.006, 0.001, 4, 3)
    p.done()

    p = Piece("CableCoil")  # fifteen metres of heavy rubber lead, laid up by hand and tied in three places, a plug on each end
    random.seed(5)
    pts, turns = [], 6
    for k in range(turns * 24 + 1):
        a, t = k * math.tau / 24, k / 24
        lay = int(t) % 6
        base = ((0.0, -0.026), (0.036, -0.026), (0.018, 0.004), (-0.018, 0.006), (0.004, 0.034), (0.042, 0.012))[lay]
        nxt = ((0.0, -0.026), (0.036, -0.026), (0.018, 0.004), (-0.018, 0.006), (0.004, 0.034), (0.042, 0.012))[min(5, lay + 1)]
        f = max(0.0, (t % 1.0 - 0.75) * 4) if t < turns - 1 else 0.0
        f = f * f * (3 - 2 * f)
        r = 0.190 + base[0] * (1 - f) + nxt[0] * f + 0.006 * math.sin(k * 0.23 + lay)
        pts.append((r * math.cos(a), base[1] * (1 - f) + nxt[1] * f + 0.004 * math.sin(k * 0.31), r * math.sin(a)))
    rows = []
    for k, q in enumerate(pts):
        q, way = Vector(q), (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        side = way.cross(Vector((0, 1, 0))).normalized()
        rows.append([q + (side * math.cos(t * math.tau / 9) + way.cross(side) * math.sin(t * math.tau / 9)) * 0.0175 for t in range(9)])
    skin(p, "cable", rows, smooth=True)
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        hoop(p, "line", at(0.205 * math.cos(a), 0.002, 0.205 * math.sin(a), -math.degrees(a)), rounded(0.118, 0.112, 0.045, 5), 0.0065, 8)
        bar(p, "line", at(0.268 * math.cos(a), 0.0, 0.268 * math.sin(a), -math.degrees(a)), (0.016, 0.030, 0.026), 0.022)
    p.done()

    p = Piece("Billet")  # cast metal: draughted sides, a hollow in the top
    ingot(p, "steel", 0.16, 0.08, 0.055)
    p.done()
    p = Piece("BilletCopper")
    ingot(p, "copper", 0.14, 0.07, 0.048)
    p.done()
    p = Piece("BilletChip")  # a chip in its carrier
    pod(p, "green", up(0, -0.012, 0), (0.10, 0.10, 0.014), 0.014, 0.004, 0.001, 4, 3)
    pod(p, "shell_dark", up(0, 0.001, 0), (0.054, 0.054, 0.014), 0.008, 0.005, 0.001, 4, 3)
    for k in range(4):
        pod(p, "bronze", at(0, 0, 0, k * 90) @ up(0, 0.001, 0.0385), (0.056, 0.010, 0.006), 0.003, 0.002, 0.001, 2, 2)
    p.done()
    p = Piece("BilletResin")  # a puck of resin
    p.lathe("shell", at(), [(0, -0.028), (0.040, -0.028), (0.050, -0.022), (0.055, -0.008), (0.055, 0.008), (0.050, 0.022), (0.042, 0.027), (0.034, 0.022), (0, 0.020)], 24)
    p.done()


def ingot(p, mat, w, d, h):
    loft(p, mat, up(0, -h / 2, 0), [(w - 0.008, d - 0.008, 0.008, 0), (w, d, 0.012, 0.005), (w - 0.020, d - 0.020, 0.014, h - 0.006), (w - 0.028, d - 0.028, 0.012, h),
                                   (w - 0.044, d - 0.040, 0.010, h), (w - 0.052, d - 0.048, 0.008, h - 0.007)], n=4)
    pod(p, mat, up(0, h / 2 - 0.009, 0), (w * 0.30, d * 0.22, 0.006), 0.006, 0.003, 0.001, 3, 2)


def wreck():
    """An ore car that left the rails: four pieces that fit together, cut apart where they meet."""
    def cup(y, long, deep, r, s, thick):
        """Half a tub at height y: out along one side, round the far end and back, then the same again inside."""
        def line(l, d, q):
            pts = [(0.02, -d)]
            for cx, cy, a0 in ((l - q, -d + q, -90), (l - q, d - q, 0)):
                pts += [(cx + q * math.cos(math.radians(a0 + 90 * k / 6)), cy + q * math.sin(math.radians(a0 + 90 * k / 6))) for k in range(7)]
            return pts + [(0.02, d)]
        return [Vector((x * s, y, z)) for x, z in line(long, deep, r) + line(long - thick, deep - thick, max(r - thick, 0.02))[::-1]]

    def tub(name, s):
        p = Piece(name)
        skin(p, "grinder", [cup(0.70, 0.92, 0.36, 0.13, s, 0.05), cup(0.72, 0.96, 0.40, 0.15, s, 0.05), cup(1.56, 1.22, 0.74, 0.22, s, 0.05), cup(1.60, 1.235, 0.755, 0.23, s, 0.05)])
        lip = cup(1.615, 1.265, 0.785, 0.24, s, 0.05)[:16]
        skin(p, "grinder", [[q + Vector((0, 0.055 * math.cos(b), 0)) + (q - Vector((0.6 * s, q.y, 0))).normalized() * 0.045 * math.sin(b)
                             for b in [j * math.tau / 10 for j in range(10)]] for q in lip])
        # The floor, and pressed ribs up the sides.
        inside = cup(0.735, 0.93, 0.37, 0.12, s, 0.05)[:16]
        skin(p, "steel", [inside, [q + Vector((0, 0.03, 0)) for q in inside]])
        for z in (-1, 1):
            for x in (0.24, 0.70):
                a, b = Vector((x * 0.95 * s, 0.78, z * 0.435)), Vector((x * 1.10 * s, 1.52, z * 0.735))
                turn = math.degrees(math.atan2(0.30, 0.74)) * z
                pod(p, "grinder", at(*((a + b) / 2), 0 if z > 0 else 180, 0, 0) @ at(0, 0, 0, 0, abs(turn)) @ at(0, 0, -0.03), (0.17, 0.74, 0.085), 0.06, 0.030)
        w = at(1.085 * s, 1.15, 0, 90 * s) @ at(0, 0, 0, 0, 17.2)
        pod(p, "grinder", w @ at(0, 0, -0.02), (0.72, 0.52, 0.055), 0.12, 0.026)
        grab(p, w @ at(0, 0.02, 0.034), 0.34, 0.07, 0.018, "frame")
        w = at(0.47 * s, 1.17, 0.605) @ at(0, 0, 0, 0, 22)
        pod(p, "shell_dark", w, (0.21, 0.30, 0.018), 0.05, 0.008)
        for k in range(3):  # its number, in bars
            pod(p, "ceramic", w @ at(0, 0.075 - k * 0.075, 0.017), (0.13, (0.040, 0.040, 0.018)[k], 0.005), 0.008, 0.002, 0.001, 3, 2)
        random.seed(3 if s > 0 else 8)
        for k in range(24):  # what is left of the load
            r = random.uniform(0.10, 0.20)
            where = at(random.uniform(0.17, 0.84) * s, 0.80 + random.uniform(0, 0.26), random.uniform(-0.34, 0.34), random.uniform(0, 360), random.uniform(0, 360))
            q = [random.uniform(0.78, 1.12) for _ in range(5)]
            p.lathe("ore", where, [(0, -r * q[0]), (r * 0.62, -r * 0.74 * q[1]), (r * q[2], -r * 0.2), (r * 0.94 * q[3], r * 0.34), (r * 0.52, r * 0.76 * q[4]), (0, r * 0.84)], 8, 0.010)
        p.done()
    tub("SkipLeft", -1)
    tub("SkipRight", 1)
    p = Piece("SkipFrame")
    for z in (-0.36, 0.36):
        p.slab("frame", at(0, 0, z), [(-1.22, 0.52), (-0.98, 0.49), (-0.60, 0.50), (-0.40, 0.55), (0.40, 0.55), (0.60, 0.50), (0.98, 0.49), (1.22, 0.52), (1.25, 0.56), (1.25, 0.62), (1.22, 0.665), (-1.22, 0.665), (-1.25, 0.62), (-1.25, 0.56)], 0.13, 0.024)
    for x in (-1.02, -0.36, 0.36, 1.02):
        p.lathe("frame", at(x, 0.59, 0, 0, FACE), [(0.060, -0.34), (0.060, 0.34)], 18)
    for s in (-1, 1):
        loft(p, "frame", at(s * 1.18, 0.585, 0, s * 90), [(0.80, 0.14, 0.05, 0), (0.86, 0.17, 0.07, 0.02), (0.86, 0.17, 0.07, 0.08), (0.80, 0.12, 0.05, 0.10)])
        for z in (-0.27, 0.27):
            p.lathe("steel", at(s * 1.27, 0.585, z, 0, 0, -90 * s), [(0, 0), (0.060, 0), (0.060, 0.03), (0.045, 0.04), (0.045, 0.09), (0.085, 0.10), (0.095, 0.115), (0.090, 0.140), (0.05, 0.155), (0, 0.158)], 26)
        loft(p, "steel", at(s * 1.27, 0.575, 0, s * 90), [(0.13, 0.15, 0.04, 0), (0.11, 0.12, 0.04, 0.05), (0.11, 0.12, 0.04, 0.12), (0.17, 0.12, 0.05, 0.15), (0.16, 0.11, 0.05, 0.21), (0.10, 0.08, 0.035, 0.235)])
    p.done()
    p = Piece("SkipAxle")
    p.lathe("steel", at(0, 0.30, 0, 0, FACE), [(0.052, -0.46), (0.052, -0.20), (0.042, -0.16), (0.042, 0.16), (0.052, 0.20), (0.052, 0.46)], 22)
    for s in (-1, 1):
        p.lathe("steel", at(0, 0.30, s * 0.50, 0, 90 * s), [(0, -0.050), (0.275, -0.050), (0.296, -0.044), (0.300, -0.034), (0.292, -0.022), (0.268, -0.012), (0.262, 0.0), (0.262, 0.052), (0.252, 0.062), (0.222, 0.062), (0.210, 0.050), (0.195, 0.018), (0.120, 0.004), (0.098, 0.012), (0.090, 0.062), (0.078, 0.074), (0, 0.078)], 44)
        for k in range(5):
            pod(p, "shadow", at(0, 0.30, s * 0.5085, 0 if s > 0 else 180, 0, k * 72) @ at(0, 0.157, -0.002), (0.066, 0.052, 0.006), 0.024, 0.002, 0.001, 4, 2)
        p.lathe("accent", at(0, 0.30, s * 0.572, 0, 90 * s), [(0, 0), (0.058, 0), (0.058, 0.010), (0.048, 0.022), (0, 0.026)], 24)
        loft(p, "frame", up(0, 0.20, s * 0.35), [(0.20, 0.10, 0.03, 0), (0.24, 0.13, 0.045, 0.02), (0.24, 0.13, 0.045, 0.17), (0.17, 0.12, 0.04, 0.22), (0.17, 0.12, 0.04, 0.29)])
    p.done()


# --- the way out -----------------------------------------------------------------------------

def way_out():
    """A great door that opens, and behind it the lock between the works and the crew."""
    wide, high = 8.0, 14.8
    p = Piece("EndWallOpen")
    p.slab("shadow", at(0, 0, -0.6), [(-20.3, -0.3), (-wide, -0.3), (-wide, high), (wide, high), (wide, -0.3), (20.3, -0.3), (20.3, 19.1), (12.1, 30.2), (0, 32.8), (-12.1, 30.2), (-20.3, 19.1)], 0.3, 0)
    for ix in range(-5, 5):
        for iy in range(8):
            x, y = ix * 4 + 2, iy * 4 + 2
            if (abs(x) < 8 and y < 15) or (y > 19 and abs(x) > 20 - (y + 2 - 19) * 0.75) or (y > 28 and abs(x) > 7):
                continue
            pod(p, "liner_dark", at(x, y, -0.46), (3.88, 3.88, 0.20), 0.62, 0.07, 0.02, 1, 3)
            pod(p, "liner_dark", at(x, y, -0.28), (3.0, 3.0, 0.07), 0.44, 0.03, 0.01, 1, 3)
    for x in (-18, -8.4, 8.4, 18):
        tall = 28 if abs(x) < 10 else 21
        loft(p, "frame", up(x, 14 - tall / 2, 0), [(0.62, 0.84, 0.16, 0), (0.62, 0.84, 0.16, tall)], n=3)
    loft(p, "frame", at(-8.8, 15.6, 0.1, 90), [(1.24, 1.44, 0.30, 0), (1.24, 1.44, 0.30, 17.6)], n=3)
    p.box("steel", at(0, 0.01, -0.55), (17.0, 0.06, 0.9), 0.01)
    p.done()

    p = Piece("BlastLeaf")  # one of two, 8 wide, meeting at x = 0; this one lies to +x
    p.box("shell_dark", at(4.0, 7.4, -0.10), (7.90, 14.66, 0.30), 0.04)
    # Four courses of thick pressed plate over the dark core, a hand's gap between, stiffened by round-backed beams.
    rows = ((0.10, 2.95), (3.15, 3.00), (6.35, 5.20), (11.75, 2.90))
    for low, tall in rows:
        for x, w in ((2.42, 3.84), (6.17, 3.50)):
            pod(p, "accent", at(x, low + tall / 2, 0.02), (w, tall, 0.17), 0.42, 0.075, 0.02, 1, 5)
            if tall < 4:
                pod(p, "accent", at(x, low + tall / 2, 0.17), (w - 0.95, tall - 0.95, 0.085), 0.30, 0.045, 0.01, 1, 4)
                screws(p, at(x, low + tall / 2, 0.19), [(sx * (w / 2 - 0.30), sy * (tall / 2 - 0.30)) for sx in (-1, 1) for sy in (-1, 1)], 0.055)
    for y in (3.05, 6.25, 11.65):
        p.lathe("frame", at(4.05, y, 0.17, 0, 0, 90), [(0, -3.86), (0.12, -3.86), (0.16, -3.80), (0.16, 3.80), (0.12, 3.86), (0, 3.86)], 18)
        for x in (0.75, 4.30, 7.55):
            pod(p, "frame", at(x, y, 0.10), (0.46, 0.56, 0.27), 0.12, 0.05, 0.01, 3, 4)
            screws(p, at(x, y, 0.37), [(0, -0.17), (0, 0.17)], 0.045)
    # The plate the ship's lettering is painted on, 0.36 proud.
    pod(p, "accent", at(4.15, 8.95, 0.15), (6.4, 4.55, 0.215), 0.55, 0.055, 0.01, 1, 5)
    # The meeting edge: a rubber seal, a steel nose with yellow blocks, and three bolts that shoot into the other leaf.
    p.lathe("rubber", at(0.10, 7.4, 0.0), [(0, -7.30), (0.10, -7.30), (0.10, 7.30), (0, 7.30)], 14)
    loft(p, "steel", up(0.26, 0.08, 0.14), [(0.30, 0.34, 0.09, 0), (0.30, 0.34, 0.09, 14.60)], n=4)
    for k in range(9):
        pod(p, "line", at(0.26, 0.95 + k * 1.62, 0.29), (0.24, 0.78, 0.035), 0.06, 0.014, 0.004, 4, 3)
    for y in (4.62, 1.55, 13.2):
        p.lathe("steel", at(2.42, y, 0.24, 0, FACE), [(0, 0), (0.46, 0), (0.48, 0.02), (0.48, 0.07), (0.44, 0.10), (0.30, 0.11), (0.26, 0.14), (0.26, 0.20), (0.22, 0.23), (0, 0.24)], 36)
        for k in range(8):
            p.lathe("steel", at(2.42 + 0.375 * math.cos(k * math.pi / 4 + 0.39), y + 0.375 * math.sin(k * math.pi / 4 + 0.39), 0.335, 0, FACE), [(0, 0), (0.040, 0), (0.040, 0.03), (0, 0.035)], 6)
        p.lathe("steel", at(1.35, y, 0.335, 0, 0, 90), [(0, -1.0), (0.085, -1.0), (0.095, -0.97), (0.095, 0.97), (0.085, 1.0), (0, 1.0)], 22)
        for x in (0.62, 1.60):
            pod(p, "frame", at(x, y, 0.16), (0.26, 0.44, 0.31), 0.08, 0.05, 0.01, 4, 4)
    p.done()

    p = Piece("Lock")  # the lock between, 17 wide, 15 high, 10 long from z 0
    for s in (-1, 1):
        p.box("shadow", at(s * 8.8, 7.4, 5.0), (0.1, 15.2, 10.2), 0)
        for k in range(4):
            z = 1.25 + k * 2.5
            for j, (low, tall) in enumerate(((0.95, 2.55), (3.62, 3.60), (7.34, 3.60), (11.06, 3.70))):
                w = at(s * 8.74, low + tall / 2, z, -90 * s)
                pod(p, "liner", w, (2.16, tall, 0.17), 0.34, 0.055, 0.01, 1, 4)
                pod(p, "liner_dark" if j != 1 else "ceramic", w @ at(0, 0, 0.165), (1.50, tall - 0.70, 0.045), 0.24, 0.022, 0.006, 1, 3)
                screws(p, w @ at(0, 0, 0.17), [(sx * 0.92, sy * (tall / 2 - 0.19)) for sx in (-1, 1) for sy in (-1, 1)], 0.026)
            pod(p, "frame", at(s * 8.74, 0.45, z, -90 * s), (2.40, 0.90, 0.24), 0.10, 0.08, 0.01, 3, 4)
        for k in range(5):  # ribs, each with a lamp let into its face
            z = 2.5 * k if 0 < k < 4 else (0.16 if k == 0 else 9.84)
            loft(p, "ceramic", up(s * 8.56, 0, z), [(0.40, 0.30, 0.10, 0), (0.40, 0.30, 0.10, 14.8)], n=4)
            if 0 < k < 4:
                pod(p, "shell_dark", at(s * 8.363, 6.4, z, -90 * s), (0.13, 10.2, 0.006), 0.05, 0.002, 0.001, 4, 2)
                pod(p, "strip", at(s * 8.359, 6.4, z, -90 * s), (0.055, 10.0, 0.008), 0.026, 0.003, 0.001, 4, 2)
        for y, r in ((0.40, 0.13), (0.72, 0.085)):
            p.pipe("pipe", [(s * 8.22, y, 0.0), (s * 8.22, y, 10.0)], r, 0, 22)
            for k in range(4):
                joint(p, (s * 8.22, y, 1.25 + k * 2.5), (s * 8.22, y, 9.9), r, wide=0.03)
        for k in range(1, 4):
            loft(p, "frame", up(s * 8.24, 0, 2.5 * k), [(0.34, 0.20, 0.05, 0), (0.30, 0.16, 0.05, 0.92)], n=3)
    for k in range(4):
        z = 1.25 + k * 2.5
        for x in range(-4, 5):
            pod(p, "deck", up(x * 1.92, -0.10, z), (1.86, 2.42, 0.10), 0.10, 0.014, 0.004, 3, 3)
        for x in (-6.2, -2.07, 2.07, 6.2):
            pod(p, "liner", at(x, 15.0, z, 0, 90), (3.95, 2.30, 0.16), 0.40, 0.055, 0.01, 1, 4)
    for k in range(1, 4):
        loft(p, "ceramic", at(-8.5, 14.80, 2.5 * k, 90), [(0.32, 0.42, 0.10, 0), (0.32, 0.42, 0.10, 17.0)], n=4)
    p.box("shadow", at(0, -0.15, 5.0), (17.6, 0.1, 10.2), 0)
    p.box("shadow", at(0, 15.1, 5.0), (17.6, 0.1, 10.2), 0)
    for x in (-1.6, 1.6):
        p.box("line", at(x, 0.003, 5.0), (0.10, 0.008, 9.6), 0)
    p.done()

    p = Piece("LockEnd")  # the crew's side: pale, smooth, one doorway. Faces -z.
    p.slab("shell_dark", at(0, 0, 0.0), [(-8.7, -0.1), (-1.50, -0.1), (-1.50, 2.80), (-1.10, 3.20), (1.10, 3.20), (1.50, 2.80), (1.50, -0.1), (8.7, -0.1), (8.7, 15.0), (-8.7, 15.0)], 0.28, 0)
    def tile(x, y, w, h, corner=0.42, mat="ceramic", lift=0.13):
        pod(p, mat, at(x, y, -0.13, 180), (w, h, lift), corner, 0.055, 0.01, 2, 5)
    for s in (-1, 1):
        for x, w in ((3.52, 2.72), (6.80, 3.72)):
            tile(s * x, 2.42, w, 4.30)
            tile(s * x, 6.90, w, 4.46)
            tile(s * x, 11.90, w, 5.34)
            pod(p, "liner_dark", at(s * x, 2.42, -0.255, 180), (w - 0.9, 3.30, 0.030), 0.30, 0.014, 0.004, 2, 3)
        p.box("frame", at(s * 5.3, 0.12, -0.20), (6.6, 0.24, 0.20), 0.05)
    tile(0, 11.90, 4.22, 5.34)
    tile(0, 6.90, 4.22, 4.46)
    # The door's own frame: a thick pale collar with a lamp all the way round it, under a small brow.
    def gate(w, h, c):
        return [(-w, -0.1), (-w, h - c), (-w + c * 0.12, h - c * 0.62), (-w + c * 0.62, h - c * 0.12), (-w + c, h), (w - c, h), (w - c * 0.62, h - c * 0.12), (w - c * 0.12, h - c * 0.62), (w, h - c), (w, -0.1)]
    def collar(mat, rows, z):
        skin(p, mat, [[Vector((x, y, z(k))) for x, y in gate(*g)] for k, g in enumerate(rows)], ends=False)
    collar("ceramic", ((2.10, 4.42, 0.60), (2.08, 4.40, 0.60), (2.03, 4.35, 0.58), (1.80, 3.66, 0.50), (1.74, 3.58, 0.48)), lambda k: (-0.10, -0.24, -0.29, -0.31, -0.30)[k])
    collar("shell_dark", ((1.745, 3.585, 0.48), (1.74, 3.575, 0.48), (1.62, 3.38, 0.46), (1.61, 3.37, 0.46)), lambda k: (-0.302, -0.255, -0.255, -0.300)[k])
    collar("strip", ((1.712, 3.525, 0.47), (1.70, 3.51, 0.47), (1.668, 3.45, 0.465), (1.656, 3.43, 0.465)), lambda k: (-0.254, -0.272, -0.272, -0.254)[k])
    collar("ceramic", ((1.615, 3.375, 0.46), (1.605, 3.365, 0.46), (1.49, 3.20, 0.42), (1.455, 3.16, 0.41), (1.45, 3.15, 0.40), (1.45, 3.15, 0.40)), lambda k: (-0.29, -0.312, -0.312, -0.29, -0.25, 0.14)[k])
    p.box("steel", at(0, 0.005, -0.05), (2.94, 0.03, 0.46), 0.008)
    for s in (-1, 1):
        pod(p, "shell_dark", at(s * 1.93, 1.25, -0.298, 180), (0.16, 0.30, 0.022), 0.05, 0.008)
    p.done()

    p = Piece("CrewDoor")  # one leaf, to +x of the middle
    leaf = [(0.012, 0.02), (1.42, 0.02), (1.42, 2.72), (1.34, 2.88), (1.19, 3.03), (1.03, 3.10), (0.012, 3.10)]
    p.slab("ceramic", at(0, 0, 0), leaf, 0.080, 0.012)
    for s in (-1, 1):  # both faces: a tall pale panel cut round a window, and a kick plate
        w = at(0.70, 0, s * 0.030, 0 if s > 0 else 180)
        x = 0.0
        bezel(p, "ceramic", w @ at(x, 1.72, 0), (1.24, 2.50, 0.30), (0.40, 1.02, 0.16), 0.046, 0.022, (0.10 * -s, 0.22), n=6, lip=0.012)
        pod(p, "shell_dark", w @ at(0.10 * -s, 1.94, 0.002), (0.42, 1.04, 0.010), 0.17, 0.002, 0.001)
        pod(p, "liner_dark", w @ at(x, 0.245, 0), (1.24, 0.36, 0.040), 0.10, 0.018)
        grab(p, at(0.165, 1.10, s * 0.076, 0 if s > 0 else 180, 0, 90), 0.42, 0.045, 0.015)
    p.lathe("rubber", at(0.018, 1.56, 0), [(0, -1.53), (0.016, -1.53), (0.016, 1.53), (0, 1.53)], 12)
    p.done()


def shoot():
    """The thing nobody planted: two hands high, and green."""
    p = Piece("Shoot")
    p.pipe("sprout", [(0, 0, 0), (0.01, 0.10, 0.01), (-0.01, 0.22, 0.02), (0.02, 0.34, 0.03)], 0.006, 0.05, 6)
    for k in range(9):
        y, a, big = 0.08 + k * 0.032, k * 137.5, 0.11 - k * 0.006
        w = at(0.0, y, 0.015, a, 0, 0) @ at(0, 0, 0, 0, -35 - k * 3)
        p.slab("sprout", w, [(0, 0), (big * 0.22, big * 0.45), (big * 0.12, big * 0.85), (0, big * 1.15), (-big * 0.12, big * 0.85), (-big * 0.22, big * 0.45)], 0.002, 0)
    p.lathe("wet", at(0, -0.002, 0), [(0.34, 0), (0.24, 0.012), (0, 0.016)], 24)
    p.done()


if __name__ == "__main__":
    start()
    for make in (socket, plug, cell, panel, post, burner, canister, gyre, printer, coolant, drive, cradle, ramp, junk, parts, wreck, way_out, shoot, winch):
        make()
    export(sys.argv[sys.argv.index("--") + 1])
