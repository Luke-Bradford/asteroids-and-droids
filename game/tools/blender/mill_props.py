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

from parts import (FACE, Painted, bar, bezel, flame, flex, gland, grab, hatch, isolator, joint, knob,  # noqa: E402
                   loft, louvres, moved, octagon, pierced, pod, roll, rounded, screws, shell, skin, soften, sunk, up)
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


def belt(p, where, w, h, corner, z, lever="red", n=1):
    """How everything aboard that must keep dust out is shut: a steel belt drawn tight over the joint by one lever. `where` looks along
    the case, z is how far along the joint is."""
    loft(p, "steel", where, [(w, h, corner, z - 0.034), (w + 0.030, h + 0.030, corner + 0.010, z - 0.026), (w + 0.030, h + 0.030, corner + 0.010, z - 0.006), (w + 0.018, h + 0.018, corner + 0.006, z),
                             (w + 0.030, h + 0.030, corner + 0.010, z + 0.006), (w + 0.030, h + 0.030, corner + 0.010, z + 0.026), (w, h, corner, z + 0.034)], ends=False, n=n)


def drive():
    """What feeds the ring: a shoulder of the mill's own foot, brought forward and hollowed out where hands have business. Read from
    the floor up: the trough three leads leave from, then what it says and its switch on the left, and the seat for its relay on the right."""
    p = Piece("Drive")
    # One casting, wider at the floor, that runs back under the drum.
    loft(p, "hull", up(), [(2.02, 1.44, 0.20, 0.0, 0, 0.30), (2.02, 1.44, 0.20, 0.22, 0, 0.30), (1.66, 1.16, 0.16, 0.50, 0, 0.37), (1.66, 1.16, 0.16, 2.02, 0, 0.37), (1.36, 0.92, 0.16, 2.40, 0, 0.47), (1.24, 0.80, 0.16, 2.52, 0, 0.53)], n=1)
    face = soften([(-0.83, 0.44), (0.83, 0.44), (0.83, 1.90), (0.68, 2.05), (-0.68, 2.05), (-0.83, 1.90)], 0.05)
    holes = [moved(octagon(0.56, 0.42, 0.06, 0.02), -0.41, 1.62), moved(octagon(0.40, 0.46, 0.07, 0.02), 0.41, 1.60), moved(octagon(1.36, 0.27, 0.08, 0.02), 0, 0.80)]
    pierced(p, "hull", at(0, 0, 0.285), face, holes, 0.15, 0.028)
    for s in (-1, 1):  # two ribs carry the drum's weight down past it
        p.slab("hull", at(s * 0.90, 0, 0, 90), soften([(-0.52, 0.0), (-0.52, 0.34), (-0.41, 0.52), (-0.41, 2.02), (-0.10, 2.62), (0.95, 2.62), (0.95, 0.0)], 0.05), 0.17, 0.03)
        for y in (0.72, 1.30, 1.88):
            sunk(p, at(s * 0.90, y, 0.412), [(0, 0)], 0.026)
    # The trough: each lead has its own colour, and the plate behind them is scorched.
    p.box("iron", at(0, 0.80, 0.35), (1.40, 0.31, 0.06), 0)
    for x in (-0.45, 0.0, 0.45):
        port(p, x, 0.80, 0.394, wide=0.19)
    # Left: what it says, sunk behind an iron lip, and the main switch.
    p.box("shadow", at(-0.41, 1.62, 0.33), (0.58, 0.44, 0.02), 0)
    pierced(p, "iron", at(-0.41, 1.62, 0.355), octagon(0.66, 0.52, 0.09, 0.02), [octagon(0.50, 0.36, 0.05, 0.015)], 0.045, 0.014)
    p.box("screen", at(-0.41, 1.62, 0.3635), (0.51, 0.37, 0.004), 0)
    isolator(p, at(-0.545, 1.165, 0.361), 0.092)
    louvres(p, at(-0.24, 1.165, 0.361), 0.26, 0.17, 3, "iron")
    # Right: the bay. A dark well with a round seat at the back that comes through the middle of the relay.
    pierced(p, "iron", at(0.41, 1.60, 0.375), octagon(0.52, 0.58, 0.10, 0.02), [octagon(0.352, 0.412, 0.055, 0.015)], 0.07, 0.020)
    p.box("shadow", at(0.41, 1.60, 0.226), (0.42, 0.48, 0.03), 0)
    p.lathe("frame", at(0.41, 1.60, 0.24, 0, FACE), [(0, 0), (0.105, 0), (0.105, 0.112), (0.098, 0.128), (0.088, 0.138), (0.071, 0.140), (0.071, 0.2085), (0.0515, 0.2085), (0.0515, 0.080), (0, 0.080)], 40)
    for s in (-1, 1):
        for y in (-0.13, 0.13):
            p.box("bronze", at(0.41 + s * 0.115, 1.60 + y, 0.262), (0.05, 0.10, 0.045), 0.008)
    shell(p, "oxide", at(0.41, 1.165, 0.366, 0, 0, 1.2), (0.50, 0.20, 0.012), 0.03, 0.004)  # a repair, not quite straight
    screws(p, at(0.41, 1.165, 0.373), [(sx * 0.215, sy * 0.07) for sx in (-1, 1) for sy in (-1, 1)], 0.011)
    # Two ports low on its flank, in a well of their own.
    pod(p, "iron", at(0.80, 0.55, 0, 90), (0.50, 0.26, 0.032), 0.08, 0.012)
    for z in (0.12, -0.12):
        port(p, 0.835, 0.55, z, 90, wide=0.17)
    # And what it makes goes back into the mill: three flat bars, a hand apart, out of its shoulder and up behind.
    for x in (-0.36, 0.0, 0.36):
        p.slab("bronze", at(x, 0, 0, 90), soften([(0.30, 2.30), (0.30, 2.64), (0.62, 2.86), (1.02, 2.86), (1.02, 2.78), (0.66, 2.78), (0.40, 2.60), (0.40, 2.30)], 0.03), 0.055, 0.010)
        for z, y in ((-0.58, 2.80), (-0.86, 2.82)):
            p.lathe("ceramic", at(x, y - 0.16, z), [(0.075, -0.16), (0.075, -0.06), (0.095, -0.05), (0.075, -0.02), (0.095, 0.0), (0.075, 0.03), (0.095, 0.05), (0.070, 0.10), (0.070, 0.14)], 20)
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


def cores():
    """A prospector's cores: rods of rock as the drill gave them, broken where they broke, racked in the order they came up.
    Each has its number in chalk on its end. One place is empty."""
    p = Piece("Cores")
    chance = random.Random(40)
    for x in (-0.155, 0.155):  # the two combs they lie in
        loft(p, "hull", at(x - 0.011, 0, 0, 90), [(0.36, 0.268, 0.03, 0), (0.372, 0.28, 0.034, 0.004), (0.372, 0.28, 0.034, 0.018), (0.36, 0.268, 0.03, 0.022)], n=3)
    for s in (-1, 1):  # what joins them, and what it stands on
        bar(p, "frame", at(0, -0.132, s * 0.168), (0.45, 0.026, 0.030), 0.007)
        bar(p, "frame", at(0, 0.130, s * 0.168), (0.34, 0.018, 0.022), 0.005)
    for j in range(4):
        for k in range(6):
            y, z = -0.090 + j * 0.056, -0.135 + k * 0.054
            if (j, k) == (3, 5):
                continue
            x, end = -0.235 + chance.uniform(0, 0.012), 0.235 + chance.uniform(-0.03, 0.012)
            mat = chance.choice(("ore", "rubble", "rubble"))
            while x < end - 0.02:  # rock comes up in lengths
                to = min(end, x + chance.uniform(0.09, 0.30))
                if end - to < 0.05:
                    to = end
                r = 0.0205 + chance.uniform(-0.0008, 0.0005)
                p.lathe(mat, at(x, y, z, 0, 0, -90), [(0, 0), (r - 0.003, 0), (r, 0.004), (r, to - x - 0.006), (r - 0.004, to - x - 0.002), (0, to - x - 0.002)], 13)
                x = to
            # The number, in three or four strokes.
            face = at(end - 0.0012, y, z, 90)
            for n in range(chance.randint(2, 4)):
                p.box("bone", face @ at(chance.uniform(-0.010, 0.010), chance.uniform(-0.006, 0.006), 0, 0, 0, chance.choice((0, 0, 90, 35, -30))), (0.0042, chance.uniform(0.013, 0.021), 0.0014), 0)
    # Carried by a strap that has gone hard.
    flex(p, [(-0.155, 0.132, 0), (-0.13, 0.185, 0.004), (-0.05, 0.207, 0.010), (0.05, 0.205, 0.008), (0.13, 0.183, 0.0), (0.155, 0.132, 0)], 0.0095, mat="cloth", rib=False, ends="steel")
    p.done()


def glove(p, where, hand):
    """One pressure glove, fingers along +z, a little curled as the last hand left it. hand: 1 right, -1 left."""
    def on(*q):
        return where @ at(*q)
    # The ring that locks to a sleeve, then the gauntlet, then the hand.
    p.lathe("steel", on(0, 0, -0.150, 0, FACE), [(0.046, 0), (0.058, 0), (0.061, 0.003), (0.061, 0.012), (0.055, 0.015), (0.055, 0.020), (0.061, 0.023), (0.061, 0.031), (0.056, 0.034), (0.046, 0.034), (0.046, 0)], 26)
    p.lathe("liner_dark", on(0, 0, -0.128, 0, FACE), [(0, 0), (0.047, 0)], 20)
    loft(p, "cloth", where, [(0.106, 0.106, 0.052, -0.122), (0.112, 0.112, 0.054, -0.108), (0.098, 0.094, 0.046, -0.092), (0.106, 0.098, 0.047, -0.078), (0.090, 0.080, 0.039, -0.062), (0.094, 0.078, 0.038, -0.048), (0.086, 0.064, 0.031, -0.030),
                             (0.096, 0.062, 0.030, -0.010), (0.106, 0.060, 0.029, 0.018), (0.110, 0.056, 0.027, 0.046), (0.104, 0.048, 0.023, 0.066), (0.084, 0.030, 0.014, 0.076)], n=5)
    pod(p, "rubber", on(0, -0.026, 0.022, 0, 90), (0.076, 0.070, 0.009), 0.022, 0.006, 0.001, 5, 3)  # the palm's grip
    bar(p, "rubber", on(0, 0.004, -0.040), (0.098, 0.074, 0.016), 0.034)  # the strap at the wrist
    for k in range(4):
        x, long, r = (-0.040 + k * 0.0265) * hand, (0.066, 0.080, 0.075, 0.058)[k], (0.0125, 0.0135, 0.0130, 0.0115)[k]
        a, b, c = (x, 0.004, 0.060), (x * 1.06, 0.000, 0.066 + long * 0.55), (x * 1.08, -0.026, 0.066 + long * 0.98)
        p.pipe("cloth", [where @ Vector(q) for q in (a, b, c)], r, 0.022, 10)
        for q in (0.35, 0.62):  # where it folds
            p.tube("cloth", where @ Vector(a).lerp(Vector(b), q), where @ Vector(a).lerp(Vector(b), q + 0.09), r + 0.0016, 10)
        d = (Vector(c) - Vector(b)).normalized()
        p.lathe("rubber", where @ aim(Vector(c) - d * 0.012, Vector(c)), [(r + 0.0012, 0), (r + 0.0016, 0.012), (r * 0.86, 0.020), (r * 0.5, 0.025), (0, 0.0265)], 12)
    a, b, c = (-0.044 * hand, -0.004, 0.004), (-0.070 * hand, -0.016, 0.036), (-0.066 * hand, -0.030, 0.068)
    p.pipe("cloth", [where @ Vector(q) for q in (a, b, c)], 0.0145, 0.022, 10)
    p.lathe("rubber", where @ aim(Vector(c), Vector(c) + Vector((0.01 * hand, -0.35, 1.0)) * 0.02), [(0.0158, -0.012), (0.0160, 0.002), (0.012, 0.010), (0, 0.0145)], 12)


def small():
    """What one person kept by them."""
    p = Piece("Gloves")
    glove(p, at(-0.066, 0.006, 0.0, 6, 0, 8), -1)
    glove(p, at(0.066, -0.004, -0.006, -8, 4, -10), 1)
    flex(p, [(-0.052, 0.058, -0.132), (-0.03, 0.082, -0.137), (0.02, 0.086, -0.142), (0.046, 0.056, -0.138)], 0.0045, mat="accent", rib=False)
    p.done()

    p = Piece("Cup")  # a lid that drinks, a soft grip, and a magnet in its foot
    p.lathe("rubber", at(0, -0.062, 0), [(0, 0), (0.033, 0), (0.036, 0.003), (0.036, 0.011), (0.034, 0.013)], 26)
    p.lathe("ceramic", at(0, -0.062, 0), [(0.033, 0.012), (0.0365, 0.018), (0.0385, 0.050), (0.0400, 0.092), (0.0415, 0.096), (0.0415, 0.101), (0.038, 0.103)], 30)
    p.lathe("accent", at(0, -0.062, 0), [(0.0375, 0.030), (0.0392, 0.031), (0.0400, 0.046), (0.0388, 0.047)], 30)
    p.lathe("shell_dark", at(0, 0.038, 0), [(0.0425, 0), (0.0435, 0.003), (0.0435, 0.012), (0.039, 0.017), (0.018, 0.019), (0, 0.019)], 30)
    p.lathe("shell_dark", at(0.022, 0.055, 0, 0, 0, -14), [(0.0085, 0), (0.0070, 0.006), (0.0075, 0.019), (0.0055, 0.021), (0.0045, 0.012), (0, 0.012)], 12)
    p.pipe("ceramic", [(-0.037, 0.022, 0), (-0.070, 0.020, 0), (-0.066, -0.032, 0), (-0.036, -0.036, 0)], 0.0055, 0.016, 10)
    p.done()

    p = Piece("Tally")  # a cover plate off something, hung on two bolts; days scratched through its paint in fives
    p.slab("line", at(0, 0, 0), rounded(0.44, 0.30, 0.022, 4), 0.004, 0.0015)
    chance = random.Random(131)
    for x in (-0.195, 0.195):
        p.lathe("steel", at(x, 0.125, 0.002, 0, FACE), [(0.013, 0), (0.013, 0.003), (0.008, 0.004), (0.008, 0.010), (0.006, 0.012), (0, 0.012)], 6)
    left = 128
    for row in range(5):
        for five in range(6):
            x0, y = -0.168 + five * 0.060 + chance.uniform(-0.003, 0.003), 0.088 - row * 0.050 + chance.uniform(-0.002, 0.002)
            for n in range(min(left, 5)):
                w, long = (at(x0 + n * 0.0095, y, 0.0026, 0, 0, chance.uniform(-7, 5)), chance.uniform(0.026, 0.034)) if n < 4 else (at(x0 + 0.014, y, 0.0028, 0, 0, chance.uniform(-66, -56)), 0.044)
                p.box("ceramic", w, (chance.uniform(0.0022, 0.0036), long, 0.0008), 0)
            left -= min(left, 5)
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

    p = Piece("JunkBox")  # one of the ship's cores: sealed, so finned all round to lose its heat; its cap gone, a slab half drawn out
    loft(p, "iron", at(0, 0, -0.205), [(0.34, 0.20, 0.05, 0), (0.42, 0.27, 0.07, 0.018), (0.42, 0.27, 0.07, 0.36)], n=1)
    for k in range(9):
        z = -0.165 + k * 0.034
        loft(p, "frame", at(), [(0.40, 0.25, 0.065, z - 0.007), (0.505, 0.340, 0.095, z - 0.005), (0.511, 0.346, 0.097, z), (0.505, 0.340, 0.095, z + 0.005), (0.40, 0.25, 0.065, z + 0.007)], ends=False, n=1)
    bezel(p, "hull", at(0, 0, 0.140), (0.505, 0.340, 0.095), (0.350, 0.195, 0.045), 0.062, 0.016, n=1)
    p.box("shadow", at(0, 0, 0.150), (0.37, 0.215, 0.006), 0)
    for k in range(5):
        y, out = -0.066 + k * 0.033, 0.085 if k == 3 else 0.0
        bar(p, "shell_dark", at(-0.045, y, 0.115 + out), (0.235, 0.020, 0.150), 0.004)
        p.box("green", at(-0.045, y + 0.0115, 0.112 + out), (0.215, 0.003, 0.140), 0)
        p.box("bronze", at(-0.045, y, 0.1915 + out), (0.150, 0.008, 0.004), 0)
    for y in (-0.045, 0.045):  # where the ship talked to it
        p.lathe("steel", at(0.122, y, 0.150, 0, FACE), [(0.024, 0), (0.036, 0), (0.036, 0.034), (0.031, 0.040), (0.026, 0.040), (0.026, 0.008), (0, 0.008)], 22)
    p.pipe("red", [(-0.150, 0.150, 0.150), (-0.150, 0.150, 0.232), (0.150, 0.150, 0.232), (0.150, 0.150, 0.150)], 0.0125, 0.030, 12)
    for s in (-1, 1):  # the runners it slid home on
        bar(p, "steel", at(s * 0.13, -0.180, -0.03), (0.045, 0.026, 0.33), 0.006)
    flex(p, [(0.122, -0.045, 0.185), (0.135, -0.075, 0.245), (0.175, -0.150, 0.250), (0.235, -0.186, 0.190)], 0.017, rib=False, ends="bronze")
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
    lie = at(0, 0, 0, 0, -90)  # flat, as anything that shape ends up
    w = lie @ at(0, 0, 0, 0, FACE)
    for k in range(4):
        for j in range(2):
            ring(p, "copper", w @ at(0, -0.081 + k * 0.054, 0), 0.190 + j * 0.054, 0.0285, 40, 9)
    p.lathe("shell_dark", w, [(0.166, -0.10), (0.166, 0.10), (0.186, 0.10), (0.186, -0.10), (0.166, -0.10)], 40)
    for k in range(4):
        q = lie @ at(0, 0, 0, 0, 0, k * 90 + 20)
        for s in (-1, 1):
            pod(p, "ceramic", q @ at(0, 0.219, s * 0.098, 0 if s > 0 else 180), (0.066, 0.150, 0.034), 0.018, 0.010, 0.002, 4, 3)
        pod(p, "ceramic", q @ at(0, 0.262, 0, 0, -90), (0.060, 0.205, 0.028), 0.016, 0.010, 0.002, 4, 3)
        p.lathe("steel", q @ at(0, 0.255, 0.130, 0, FACE), [(0, 0), (0.014, 0), (0.014, 0.010), (0, 0.012)], 6)
    p.pipe("copper", [lie @ Vector(v) for v in ((0.20, -0.10, 0.075), (0.29, -0.17, 0.10), (0.37, -0.13, 0.05))], 0.024, 0.08, 12)
    p.lathe("bronze", lie @ aim((0.37, -0.13, 0.05), (0.392, -0.118, 0.036)), [(0, -0.01), (0.030, -0.01), (0.030, 0.022), (0, 0.022)], 6, 0.002)
    p.done()

    p = Piece("JunkRack")  # a stack of the ship's cores in the frame that held them, two of them taken
    for y, h in ((-0.655, 0.10), (0.660, 0.10)):
        loft(p, "iron", up(0, y, 0), [(0.60, 0.52, 0.09, -h / 2), (0.66, 0.58, 0.11, -h / 2 + 0.018), (0.66, 0.58, 0.11, h / 2 - 0.018), (0.60, 0.52, 0.09, h / 2)], n=1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            loft(p, "hull", up(sx * 0.285, 0, sz * 0.245), [(0.075, 0.075, 0.022, -0.62), (0.075, 0.075, 0.022, 0.62)], n=1)
    pod(p, "hull", at(0, 0, -0.262, 180), (0.50, 1.24, 0.022), 0.04, 0.008, n=1)
    for k, y in enumerate((-0.505, -0.285, 0.155, 0.375, 0.555)):
        h = 0.20 if k < 4 else 0.12
        if k == 2:
            continue
        z = 0.075 if k == 3 else 0.0
        loft(p, "iron", at(0, y, z - 0.23), [(0.46, h - 0.045, 0.03, 0), (0.46, h - 0.045, 0.03, 0.46)], n=1)
        for j in range(11):
            u = z - 0.20 + j * 0.036
            loft(p, "frame", at(0, y, 0), [(0.45, h - 0.05, 0.03, u - 0.006), (0.500, h - 0.014, 0.04, u - 0.004), (0.500, h - 0.014, 0.04, u + 0.004), (0.45, h - 0.05, 0.03, u + 0.006)], ends=False, n=1)
        pod(p, "hull", at(0, y, z + 0.215), (0.495, h - 0.012, 0.036), 0.035, 0.010, n=1)
        grab(p, at(-0.10, y, z + 0.251), 0.22, 0.036, 0.011, "red" if k != 1 else "steel")
        p.lathe("steel", at(0.145, y, z + 0.249, 0, FACE), [(0.022, 0), (0.034, 0), (0.034, 0.026), (0.025, 0.030), (0.025, 0.006), (0, 0.006)], 20)
        if k in (0, 3):
            p.box("bone", at(0.145, y + 0.058, z + 0.2515), (0.10, 0.028, 0.003), 0)
    for k in range(3):  # what the missing ones were wired to
        x = -0.14 + k * 0.13
        flex(p, [(x, 0.10, -0.20), (x + 0.02, 0.04, 0.02), (x - 0.02, -0.06, 0.12 + k * 0.03), (x + 0.03, -0.155 - (k % 2) * 0.02, 0.20)], 0.0155, rib=False, ends="bronze")
    for sx in (-1, 1):
        for z in (-0.19, 0.19):
            p.lathe("rubber", at(sx * 0.24, -0.702, z, 0, 180), [(0, 0), (0.040, 0), (0.040, 0.010), (0.032, 0.016), (0, 0.016)], 16)
    p.done()

    p = Piece("JunkCase")  # a stores flask: a short barrel with flats to stack it by, one end shut with a belt
    q = at(0, 0, 0, 90)  # it lies along x
    loft(p, "bone", q, [(0.30, 0.30, 0.085, -0.305), (0.375, 0.375, 0.110, -0.285), (0.395, 0.395, 0.116, -0.255), (0.395, 0.395, 0.116, 0.120)], n=1)
    for z in (-0.215, -0.045):  # two ribs pressed out of it
        loft(p, "bone", q, [(0.392, 0.392, 0.115, z - 0.030), (0.425, 0.425, 0.125, z - 0.018), (0.425, 0.425, 0.125, z + 0.018), (0.392, 0.392, 0.115, z + 0.030)], ends=False, n=1)
    loft(p, "rubber", q, [(0.385, 0.385, 0.112, 0.118), (0.385, 0.385, 0.112, 0.142)], n=1)
    loft(p, "hull", q, [(0.395, 0.395, 0.116, 0.140), (0.395, 0.395, 0.116, 0.245), (0.370, 0.370, 0.108, 0.285), (0.290, 0.290, 0.080, 0.305)], n=1)
    belt(p, q, 0.398, 0.398, 0.117, 0.130)
    bar(p, "steel", at(0.130, 0.105, 0.228), (0.075, 0.085, 0.040), 0.010)  # what draws the belt tight
    p.slab("red", at(0.130, -0.020, 0.246), soften([(-0.022, -0.105), (0.022, -0.105), (0.017, 0.115), (-0.017, 0.115)], 0.008), 0.018, 0.005)
    p.pipe("steel", [(-0.215, 0.196, 0), (-0.215, 0.232, 0), (-0.045, 0.232, 0), (-0.045, 0.196, 0)], 0.0125, 0.028, 12)
    pod(p, "accent", at(-0.130, 0.0, 0.1955), (0.105, 0.170, 0.006), 0.010, 0.003, 0.001)
    p.lathe("steel", at(-0.302, 0, 0, 0, 0, 90), [(0, 0), (0.045, 0), (0.045, 0.014), (0.030, 0.022), (0, 0.022)], 20)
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
    # The channel the leaves hang and run in. It laps over their tops, or the hall would not hold its air.
    p.box("frame", at(0, 14.86, -0.70), (17.0, 1.02, 0.32), 0.05)
    p.box("shadow", at(0, 15.10, -1.20), (17.0, 0.50, 0.90), 0)
    for k in range(9):
        p.box("steel", at(-7.6 + k * 1.9, 14.62, -0.52), (0.42, 0.34, 0.07), 0.02)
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
    for make in (socket, plug, cell, panel, post, canister, gyre, printer, drive, cradle, ramp, cores, small, junk, parts, way_out, shoot, winch):
        make()
    export(sys.argv[sys.argv.index("--") + 1])
