"""Droid bodies, a piece to each moving part, every pivot at the origin of its piece.

blender --background --factory-startup --python tools/blender/droids.py -- <out.glb>
Forward is -z. The game joins the pieces and moves them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector  # noqa: E402

from parts import _swell, bumper, grab, hatch, hose, knuckle, limb, louvres, pressed, rounded, shell, stud, studs  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

SIDE = (0, 0, 0, 0, 0, 90)  # a lathe lying along x
# How much of each piece's mesh is kept. What the player sees at arm's length keeps most, what there are six of least, and a face or a lamp must stay round.
KEEP = {"M1_Body": 0.55, "M1_Head": 0.85, "M1_Hip": 0.55, "M1_Thigh": 0.45, "M1_Shin": 0.42, "M1_Arm": 0.60, "M1_Fore": 0.80, "M1_Palm": 0.75, "M1_Finger": 0.75, "M1_Tip": 0.75,
        "H4_Body": 0.58, "H4_Bed": 0.58, "H4_Gate": 0.58, "H4_Head": 0.85, "H4_Ear": 0.85, "H4_Link": 0.36, "H4_Tyre": 0.30, "H4_Arm": 0.50, "H4_Fore": 0.50, "H4_Hand": 0.65, "H4_Claw": 0.55, "H4_Tip": 0.55}


def lean(p):
    """Finish a piece, then thin its mesh where the surface hardly bends: rolled rims and drums stay round, flat runs give up their cuts."""
    keep = KEEP.get(p.name.removesuffix("L"), 1.0)
    ob = p.done()
    if keep < 1.0:
        thin = ob.modifiers.new("thin", "DECIMATE")
        thin.ratio = keep
        # The clean points beside a worn rim stay, or the wear would run right across the panel.
        worn, held = [c.color[1] > 0.05 for c in ob.data.color_attributes["Color"].data], set()
        for e in ob.data.edges:
            i, j = e.vertices
            if worn[i] != worn[j]:
                held.add(j if worn[i] else i)
        ob.vertex_groups.new(name="held").add(list(held), 1.0, "REPLACE")
        thin.vertex_group, thin.invert_vertex_group, thin.vertex_group_factor = "held", True, 10.0
        ob.modifiers.move(len(ob.modifiers) - 1, 0)  # before the normals are weighed


def repair():
    """M-1's kind: a low wide back to carry on, four short thick legs, a flat head with one slit to see from."""
    p = Piece("M1_Body")
    b = at(0, -0.005, 0)
    limb(p, "shell_dark", b, [(-0.485, 0.24, 0.15, 3), (-0.40, 0.31, 0.20, 3), (0.40, 0.31, 0.20, 3), (0.485, 0.25, 0.16, 3)], 0.012, 20, 1)
    limb(p, "motor", at(0, -0.115, 0.03), [(-0.24, 0.22, 0.09, 3), (-0.18, 0.27, 0.115, 3), (0.20, 0.27, 0.115, 3), (0.26, 0.22, 0.09, 3)], 0.016, 20, 1)
    for z in (-0.13, 0.03, 0.19):
        pressed(p, "steel", at(0, -0.115, 0.03), [(z - 0.045, 0.279, 0.124, 3), (z - 0.015, 0.279, 0.124, 3)], 184, 356, 0.007, 16, 1)
    # Three covers with a gap between them: the front one lifts over the shoulders, the middle one wraps low.
    pressed(p, "shell", b, [(-0.505, 0.27, 0.19, 3, 0, 0.004), (-0.455, 0.36, 0.265, 3, 0, 0.008), (-0.34, 0.41, 0.30, 3.2, 0, 0.008), (-0.175, 0.43, 0.305, 3.2, 0, 0.008)], 12, 168, 0.014, 24, 2)
    pressed(p, "shell", b, [(-0.163, 0.435, 0.308, 3.2, 0, 0.008), (0.0, 0.445, 0.315, 3.2, 0, 0.008), (0.163, 0.435, 0.308, 3.2, 0, 0.008)], -42, 222, 0.014, 28, 1)
    pressed(p, "accent", b, [(0.175, 0.43, 0.305, 3.2, 0, 0.008), (0.34, 0.41, 0.30, 3.2, 0, 0.008), (0.45, 0.36, 0.265, 3, 0, 0.008), (0.505, 0.28, 0.19, 3, 0, 0.004)], 12, 168, 0.014, 24, 2)
    side = [(-0.163, 0.435, 0.308, 3.2, 0, 0.003), (0.163, 0.435, 0.308, 3.2, 0, 0.003)]
    studs(p, "steel", b, side, [(a, z) for a in (-24, 204, 22, 158) for z in (-0.135, 0.135)], 0.0065)
    # One flank has been patched in teal; the other has the hatch to its works.
    pressed(p, "motor", b, [(-0.105, 0.452, 0.322, 3.2, 0, 0.008), (0.045, 0.456, 0.326, 3.2, 0, 0.008)], -20, 21, 0.009, 14, 2)
    studs(p, "steel", b, [(-0.105, 0.458, 0.328, 3.2, 0, 0.008), (0.045, 0.462, 0.332, 3.2, 0, 0.008)], [(a, z) for a in (-15, 16) for z in (-0.088, 0.028)], 0.0055)
    hatch(p, "shell", at(-0.2185, 0.005, 0.0, -90), 0.17, 0.11, 0.024, 0.005, 0.008, "latch", False)
    # The tray: rubber ribs to lay things on, and two fat rails to stop them sliding.
    limb(p, "frame", at(0, 0.166, 0.10), [(-0.265, 0.32, 0.030, 4), (0.265, 0.32, 0.030, 4)], 0.008, 24, 1)
    for k in range(9):
        limb(p, "rubber", at(0, 0.182, 0.10 + (k - 4) * 0.054), [(-0.019, 0.27, 0.014, 4), (0.019, 0.27, 0.014, 4)], 0.004, 12, 1)
    for s in (-1, 1):
        p.pipe("line", [(s * 0.168, 0.160, -0.13), (s * 0.168, 0.232, -0.13), (s * 0.168, 0.232, 0.33), (s * 0.168, 0.160, 0.33)], 0.0125, 0.045, 12)
        for z in (-0.13, 0.33):
            p.lathe("steel", at(s * 0.168, 0.166, z), [(0.024, -0.006), (0.024, 0.008), (0.017, 0.015), (0.0125, 0.015)], 16)
        hose(p, [(s * 0.13, -0.045, -0.30), (s * 0.235, -0.060, -0.235), (s * 0.235, -0.105, -0.10), (s * 0.13, -0.115, -0.02)], 0.0105)
        for z in (-0.40, 0.40):
            knuckle(p, at(s * 0.17, -0.03, z, 0, 90), 0.078, 0.135)
    # Shoulders for the arms, a breather and a handle behind, three lamps between the rails.
    p.lathe("frame", at(0, 0.03, -0.52, *SIDE[3:]), [(0, -0.115), (0.040, -0.115), (0.044, -0.108), (0.044, 0.108), (0.040, 0.115), (0, 0.115)], 22)
    limb(p, "frame", at(0, 0.02, 0), [(-0.53, 0.13, 0.07, 3), (-0.44, 0.17, 0.11, 3)], 0.01, 20, 1)
    louvres(p, at(0, 0.01, 0.487), 0.17, 0.10, 4, "frame")
    grab(p, at(0, 0.115, 0.468, 0, -40), 0.13, 0.040, 0.0095)
    for k in range(3):
        limb(p, "lamp", at((k - 1) * 0.030, 0.1615, -0.205), [(-0.008, 0.018, 0.010, 3), (0.008, 0.018, 0.010, 3)], 0.003, 12, 1)
    lean(p)

    p = Piece("M1_Head")  # the neck pivots at the origin
    knuckle(p, at(0, 0, 0), 0.052, 0.066)
    for k in range(4):
        p.lathe("rubber", at(0, 0.044 + k * 0.016, -0.010 - k * 0.004), [(0, -0.009), (0.030, -0.009), (0.038, -0.002), (0.038, 0.002), (0.030, 0.009), (0, 0.009)], 20)
    h = at(0, 0.172, -0.065)
    limb(p, "shell_dark", h, [(-0.105, 0.270, 0.098, 3.2), (-0.03, 0.295, 0.122, 3), (0.060, 0.268, 0.114, 3), (0.112, 0.205, 0.080, 2.8)], 0.016, 28, 2)
    louvres(p, h @ at(0, 0, 0.110), 0.13, 0.048, 3, "frame")
    pressed(p, "shell", h, [(-0.128, 0.292, 0.124, 3.2, 0, 0.004), (-0.09, 0.312, 0.140, 3), (-0.02, 0.322, 0.150, 3), (0.055, 0.302, 0.142, 2.8), (0.100, 0.250, 0.112, 2.6)], 4, 176, 0.011, 26, 2)
    pressed(p, "accent", h, [(-0.118, 0.292, 0.122, 3.2, 0, -0.003), (-0.06, 0.312, 0.142, 3), (0.055, 0.300, 0.140, 2.8), (0.092, 0.254, 0.114, 2.6)], 186, 354, 0.011, 26, 2)
    # One slit right across, and behind it whatever eyes were in the stores that day.
    shell(p, "shadow", h @ at(0, 0.012, -0.108, 180), (0.246, 0.052, 0.012), 0.024, 0.004)
    line = [h @ Vector((x, y + 0.012, -0.114)) for x, y in rounded(0.250, 0.056, 0.026, 5)]
    p.pipe("frame", line + line[:1], 0.0055, 0.0, 8)
    for x, r in ((-0.070, 0.0205), (-0.024, 0.0140), (0.082, 0.0155)):
        p.lathe("steel", h @ at(x, 0.012, -0.113, 0, -90), [(r + 0.004, 0), (r + 0.004, 0.005), (r, 0.007), (r * 0.94, 0.002)], 20)
        p.lathe("lens", h @ at(x, 0.012, -0.113, 0, -90), [(r * 0.95, 0.001), (r * 0.7, 0.005), (r * 0.3, 0.0075), (0, 0.008)], 18)
    limb(p, "window", h @ at(0.032, 0.012, -0.116), [(-0.003, 0.042, 0.013, 3), (0.004, 0.042, 0.013, 3)], 0.002, 14, 1)
    # A work lamp on one cheek, a rubber-footed aerial on the other, a plate over an old wound.
    w = at(-0.176, 0.176, -0.095, 0, -90)
    p.lathe("motor", w, [(0, -0.050), (0.024, -0.050), (0.034, -0.040), (0.036, 0.010), (0.034, 0.018), (0.029, 0.020), (0.027, 0.010), (0, 0.010)], 24)
    p.lathe("beam", w, [(0.027, 0.010), (0.018, 0.015), (0, 0.017)], 20)
    limb(p, "frame", at(-0.150, 0.172, -0.065), [(-0.024, 0.040, 0.040, 3), (0.024, 0.040, 0.040, 3)], 0.006, 16, 1)
    p.lathe("rubber", at(0.112, 0.238, -0.005), [(0, -0.012), (0.018, -0.012), (0.019, 0.0), (0.012, 0.012), (0.010, 0.040), (0.007, 0.046), (0, 0.046)], 16)
    p.pipe("rubber", [(0.112, 0.270, -0.005), (0.114, 0.36, 0.008), (0.120, 0.44, 0.030)], 0.0052, 0.05, 10)
    p.lathe("red", at(0.120, 0.444, 0.031), [(0, -0.009), (0.007, -0.007), (0.009, 0), (0.007, 0.007), (0, 0.009)], 14)
    pressed(p, "motor", h, [(-0.052, 0.325, 0.154, 3), (0.018, 0.324, 0.1545, 2.95)], 96, 142, 0.006, 12, 1)
    studs(p, "steel", h, [(-0.052, 0.329, 0.158, 3), (0.018, 0.328, 0.1585, 2.95)], [(a, z) for a in (101, 137) for z in (-0.041, 0.007)], 0.0046)
    lean(p)

    for name in ("M1_Hip", "M1_HipL"):  # swings the leg out; the origin is on the body's side
        p = Piece(name)
        limb(p, "frame", at(0.012, 0, 0, 90), [(-0.045, 0.090, 0.090, 2.4), (0.045, 0.075, 0.075, 2.4)], 0.012, 20, 1)
        knuckle(p, at(0.082, 0, 0, *SIDE[3:]), 0.076, 0.092, "frame")
        lean(left(p) if name.endswith("L") else p)
    down = at(0.012, 0, 0, 0, -90)  # -z of a shape runs down the leg, its top to the front
    for name in ("M1_Thigh", "M1_ThighL"):
        p = Piece(name)
        knuckle(p, at(0.004, 0, 0, *SIDE[3:]), 0.060, 0.074)
        limb(p, "frame", down, [(-0.03, 0.050, 0.070), (-0.16, 0.050, 0.064), (-0.27, 0.044, 0.050)], 0.008, 20, 2)
        pressed(p, "shell", down, [(-0.050, 0.082, 0.108, 2.8), (-0.110, 0.090, 0.116, 2.8), (-0.185, 0.080, 0.100, 2.8), (-0.246, 0.066, 0.078, 2.8)], -58, 238, 0.010, 22, 2)
        pressed(p, "line", down, [(-0.142, 0.092, 0.115, 2.8), (-0.166, 0.089, 0.110, 2.8)], -56, 236, 0.006, 20, 1)
        studs(p, "steel", down, [(-0.05, 0.082, 0.108, 2.8), (-0.246, 0.066, 0.078, 2.8)], [(0, -0.075), (0, -0.215)], 0.006)
        knuckle(p, at(0.004, -0.30, 0, *SIDE[3:]), 0.049, 0.082)
        hose(p, [(-0.018, -0.030, 0.046), (-0.022, -0.120, 0.074), (-0.018, -0.235, 0.050)], 0.0085)
        lean(left(p) if name.endswith("L") else p)
    p = Piece("M1_Shin")
    down = at(0, 0, 0, 0, -90)
    limb(p, "frame", down, [(-0.018, 0.036, 0.046), (-0.10, 0.044, 0.052), (-0.20, 0.036, 0.040)], 0.006, 18, 2)
    pressed(p, "shell", down, [(-0.050, 0.058, 0.074, 2.8), (-0.105, 0.064, 0.080, 2.8), (-0.190, 0.052, 0.060, 2.6)], -30, 210, 0.008, 18, 1)
    p.lathe("steel", aim((0, -0.19, 0), (0, -0.335, 0)), [(0.0175, -0.072), (0.0175, 0.06), (0.024, 0.066), (0.024, 0.0725), (0, 0.0725)], 18)
    for k in range(4):
        p.lathe("rubber", at(0, -0.262 - k * 0.0135, 0), [(0, -0.0075), (0.0215, -0.0075), (0.0265, -0.002), (0.0265, 0.002), (0.0215, 0.0075), (0, 0.0075)], 18)
    p.lathe("rubber", at(0, -0.36, 0), [(0, -0.036), (0.022, -0.034), (0.038, -0.024), (0.044, -0.008), (0.043, 0.006), (0.034, 0.022), (0.022, 0.030), (0, 0.032)], 26)
    p.lathe("frame", at(0, -0.36, 0), [(0.0425, 0.006), (0.0455, 0.008), (0.0455, 0.015), (0.038, 0.020)], 26)
    lean(p)


# M-1's forearm, wrist and hand. The player sees these every second of the game.
FORE = [(-0.030, 0.080, 0.080), (-0.075, 0.104, 0.100, 2.8, 0, 0.002), (-0.130, 0.112, 0.106, 2.8, 0, 0.002), (-0.205, 0.098, 0.092, 2.8, 0, 0.001)]
CUFF = [(-0.213, 0.100, 0.094, 2.7), (-0.245, 0.094, 0.090, 2.6), (-0.288, 0.082, 0.080, 2.4)]
REACH = 0.30  # how long each of the three stages of the ram is


def left(p):
    """Turn a right-hand piece into a left-hand one."""
    p.bm.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    return p


def rib(p, where, r, mat="rubber"):
    """One link of a ribbed hose, along y."""
    p.lathe(mat, where, [(0, -0.0062), (r * 0.80, -0.0062), (r * 0.84, -0.0045), (r, -0.0025), (r, 0.0025), (r * 0.84, 0.0045), (r * 0.80, 0.0062), (0, 0.0062)], 10)


def finger(name, long, w, h, tip, plate="shell"):
    """One bone of a finger, hinged about x at its root and pointing to -z, its back to +y."""
    p = Piece(name)
    p.lathe("motor", at(0, 0, 0, *SIDE[3:]), [(0, -w * 0.46), (h * 0.34, -w * 0.46), (h * 0.40, -w * 0.52), (h * 0.50, -w * 0.52), (h * 0.55, -w * 0.46), (h * 0.55, w * 0.46), (h * 0.50, w * 0.52), (h * 0.40, w * 0.52), (h * 0.34, w * 0.46), (0, w * 0.46)], 11)
    if tip:
        # Rubber round the end and under it, ribbed where it grips, with a small cap over the back.
        p_ = [(-0.006, w * 0.74, h * 0.74), (-long * 0.55, w * 0.90, h * 0.86, 2.6, 0, -0.001), (-long * 0.85, w * 0.84, h * 0.74, 2.4, 0, -0.002), (-long, w * 0.60, h * 0.48, 2.2, 0, -0.003)]
        limb(p, "rubber", at(), p_, 0.006, 14, 1)
        for k in range(4):
            p.lathe("rubber", at(0, -h * 0.40 + k * 0.0006, -long * (0.34 + k * 0.155), *SIDE[3:]), [(0, -w * 0.40), (0.0028, -w * 0.38), (0.0034, -w * 0.32), (0.0034, w * 0.32), (0.0028, w * 0.38), (0, w * 0.40)], 6)
        pressed(p, plate, at(), [(-0.011, w * 0.98, h * 0.98), (-long * 0.40, w * 1.04, h * 1.02), (-long * 0.66, w * 0.98, h * 0.94, 2.6, 0, -0.0005)], 8, 172, 0.0038, 11, 1)
    else:
        limb(p, "shell_dark", at(), [(-0.004, w * 0.66, h * 0.66), (-long + 0.004, w * 0.62, h * 0.62)], 0.004, 10, 1)
        pressed(p, plate, at(), [(-0.012, w * 1.00, h * 1.02), (-long * 0.5, w * 1.06, h * 1.10), (-long + 0.012, w * 0.98, h * 1.00)], -18, 198, 0.0042, 14, 1)
        p.tube("steel", (0, -h * 0.42, -0.008), (0, -h * 0.40, -long + 0.008), 0.0026, 8)
    lean(p)


def arm():
    for name, band in (("M1_Arm", "accent"), ("M1_ArmL", "motor")):  # shoulder to elbow, 0.27 along -z
        p = Piece(name)
        knuckle(p, at(0, 0, 0, *SIDE[3:]), 0.050, 0.092)
        limb(p, "frame", at(), [(-0.030, 0.050, 0.054), (-0.245, 0.044, 0.048)], 0.006, 14, 1)
        pressed(p, "shell", at(), [(-0.052, 0.076, 0.084), (-0.100, 0.088, 0.096), (-0.170, 0.080, 0.086), (-0.222, 0.068, 0.072)], -32, 212, 0.008, 20, 1)
        pressed(p, band, at(), [(-0.118, 0.092, 0.099), (-0.142, 0.090, 0.096)], -34, 214, 0.006, 18, 1)
        for s in (-1, 1):  # the fork the elbow turns in
            limb(p, "frame", at(s * 0.036, 0, 0), [(-0.215, 0.014, 0.044, 4), (-0.262, 0.015, 0.062, 3), (-0.298, 0.014, 0.040, 2.4)], 0.005, 16, 2)
        limb(p, "steel", at(0.050, 0.020, -0.080, 0, 0, 0), [(-0.016, 0.024, 0.024, 2.2), (0.016, 0.024, 0.024, 2.2)], 0.005, 14, 1)
        lean(left(p) if name.endswith("L") else p)

    p = Piece("M1_Cyl")  # the elbow's ram: a cylinder on the upper arm, along -z
    p.lathe("motor", at(0, 0, -0.050, 0, -90), [(0, -0.052), (0.013, -0.052), (0.0155, -0.049), (0.0155, 0.036), (0.0175, 0.038), (0.0175, 0.050), (0.0150, 0.053), (0.0085, 0.053)], 18)
    p.lathe("steel", at(0, 0, 0, *SIDE[3:]), [(0, -0.011), (0.011, -0.011), (0.012, -0.009), (0.012, 0.009), (0.011, 0.011), (0, 0.011)], 16)
    lean(p)
    p = Piece("M1_Rod")  # and its bright rod on the forearm
    p.lathe("steel", at(0, 0, -0.055, 0, -90), [(0.0078, -0.055), (0.0078, 0.055), (0, 0.055)], 14)
    p.lathe("steel", at(0, 0, 0, *SIDE[3:]), [(0, -0.010), (0.012, -0.010), (0.013, -0.008), (0.013, 0.008), (0.012, 0.010), (0, 0.010)], 16)
    lean(p)

    for name, cover, cuff, patch in (("M1_Fore", "shell", "accent", "motor"), ("M1_ForeL", "shell", "motor", "accent")):
        p = Piece(name)  # elbow to the mouth of the ram
        knuckle(p, at(0, 0, 0, *SIDE[3:]), 0.040, 0.054)
        limb(p, "shell_dark", at(), [(-0.026, 0.056, 0.058), (-0.10, 0.078, 0.076), (-0.20, 0.072, 0.068), (-0.284, 0.060, 0.058)], 0.006, 16, 1)
        pressed(p, cover, at(), FORE, -34, 214, 0.009, 24, 2)
        pressed(p, cuff, at(), CUFF, -62, 242, 0.009, 24, 2)
        # Somebody else's plate, screwed on over an old hole.
        pressed(p, patch, at(), [(z, w + 0.007, h + 0.007, *rest) for z, w, h, *rest in [(-0.092, 0.107, 0.103, 2.8, 0, 0.002), (-0.130, 0.112, 0.106, 2.8, 0, 0.002), (-0.160, 0.108, 0.102, 2.8, 0, 0.002)]], 52, 124, 0.006, 14, 2)
        studs(p, "steel", at(), [(-0.092, 0.1145, 0.1105, 2.8, 0, 0.002), (-0.160, 0.1155, 0.1095, 2.8, 0, 0.002)], [(a, z) for a in (61, 115) for z in (-0.101, -0.151)], 0.0042)
        studs(p, "steel", at(), FORE, [(-8, -0.072), (-8, -0.180), (188, -0.180)], 0.0045)
        # Under it all: ribs, and a feed line that never quite fitted.
        for k in range(6):
            limb(p, "frame", at(), [(-0.066 - k * 0.026, 0.074, 0.090, 3), (-0.078 - k * 0.026, 0.074, 0.090, 3)], 0.003, 12, 1)
        for s in (-1, 1):
            p.pipe("copper", [(s * 0.020, -0.034, -0.050), (s * 0.022, -0.050, -0.075), (s * 0.022, -0.050, -0.205), (s * 0.016, -0.036, -0.235)], 0.0048, 0.02, 10)
        # Three small lamps in a dark slot on the outside, and the anchor of the elbow's ram.
        limb(p, "shadow", at(0.0525, 0.018, -0.130, 0, 0, 14), [(0.030, 0.008, 0.016, 3), (-0.030, 0.008, 0.016, 3)], 0.004, 14, 1)
        for k in range(3):
            limb(p, "lamp", at(0.0545, 0.0182, -0.130 + (k - 1) * 0.0175, 0, 0, 14), [(0.0055, 0.007, 0.008, 2.6), (-0.0055, 0.007, 0.008, 2.6)], 0.002, 12, 1)
        limb(p, "steel", at(0.050, 0.020, -0.052), [(0.012, 0.022, 0.024, 2.4), (-0.012, 0.022, 0.024, 2.4)], 0.005, 14, 1)
        # The mouth of the ram: a collar, a wiper, and where the hose goes in.
        p.lathe("steel", at(0, 0, -0.292, 0, -90), [(0.033, -0.012), (0.0375, -0.012), (0.0395, -0.009), (0.0395, 0.004), (0.036, 0.008), (0.0345, 0.008)], 28)
        p.lathe("rubber", at(0, 0, -0.300, 0, -90), [(0.0335, -0.004), (0.0345, 0.0), (0.0340, 0.005), (0.0328, 0.005)], 28)
        p.lathe("steel", aim((0.040, -0.028, -0.185), (0.056, -0.040, -0.215)), [(0, -0.020), (0.0125, -0.020), (0.0125, 0.004), (0.0145, 0.006), (0.0145, 0.014), (0.0115, 0.018), (0, 0.018)], 16)
        lean(left(p) if name.endswith("L") else p)

    # Three stages of a telescoping ram, each sliding out of the last. They start at their own back end.
    for k, r in enumerate((0.0325, 0.0280, 0.0235)):
        p = Piece(f"M1_Ram{k + 1}")
        p.lathe("steel", at(0, 0, -REACH / 2, 0, -90), [(r, -REACH / 2), (r, REACH / 2 - 0.016)], 24)
        p.lathe("bronze", at(0, 0, -REACH, 0, -90), [(r, -0.018), (r + 0.0022, -0.016), (r + 0.0022, 0.0), (r - 0.001, 0.002), (0, 0.002)], 24)
        lean(p)

    for name in ("M1_Collar", "M1_CollarL"):  # rides on the end of the ram: carries the cutter's hinge and the hose
        p = Piece(name)
        p.lathe("frame", at(0, 0, 0, 0, -90), [(0, -0.026), (0.030, -0.026), (0.035, -0.022), (0.035, 0.006), (0.032, 0.010), (0, 0.010)], 26)
        p.lathe("steel", at(0, 0, 0, 0, -90), [(0.034, -0.018), (0.0385, -0.017), (0.0385, -0.003), (0.034, -0.002)], 26)
        limb(p, "steel", at(0, 0.040, 0.010), [(0.008, 0.030, 0.022, 3), (-0.012, 0.030, 0.022, 3)], 0.004, 16, 1)
        p.lathe("steel", aim((0.028, -0.020, 0.012), (0.048, -0.036, 0.036)), [(0, -0.018), (0.0115, -0.018), (0.0115, 0.006), (0.0135, 0.008), (0.0135, 0.015), (0.011, 0.018), (0, 0.018)], 16)
        lean(left(p) if name.endswith("L") else p)

    p = Piece("M1_Wrist")  # the wrist's own motor: this whole drum turns
    p.lathe("motor", at(0, 0, 0, 0, -90), [(0, 0.004), (0.030, 0.004), (0.035, 0.007), (0.037, 0.011), (0.037, 0.038), (0.034, 0.043), (0.024, 0.045), (0, 0.045)], 30)
    for k in range(12):
        p.box("motor", at(0, 0, -0.0245, 0, 0, k * 30) @ at(0.0372, 0, 0), (0.004, 0.0085, 0.020), 0.0014)
    p.box("line", at(0, 0.0385, -0.0245), (0.0085, 0.0040, 0.021), 0.0012)
    lean(p)

    for name in ("M1_Palm", "M1_PalmL"):  # from the wrist's ball to the knuckles, palm down, thumb to -x
        p = Piece(name)
        p.lathe("steel", at(0, 0, 0.004), [(0, -0.024), (0.014, -0.022), (0.021, -0.014), (0.024, 0), (0.021, 0.014), (0.014, 0.022), (0, 0.024)], 22)
        limb(p, "shell_dark", at(), [(-0.012, 0.050, 0.038), (-0.050, 0.084, 0.040, 3), (-0.094, 0.090, 0.030, 3.4)], 0.006, 16, 1)
        pressed(p, "shell", at(), [(-0.014, 0.060, 0.054, 2.6, 0, 0.002), (-0.040, 0.092, 0.062, 2.8, 0, 0.001), (-0.066, 0.102, 0.058, 3.0), (-0.090, 0.102, 0.046, 3.2)], 2, 178, 0.0075, 22, 2)
        pressed(p, "motor" if name.endswith("L") else "accent", at(), [(-0.045, 0.1005, 0.0655, 2.85, 0, 0.001), (-0.060, 0.1065, 0.0635, 2.9)], 40, 140, 0.005, 16, 2)
        limb(p, "rubber", at(0, -0.018, 0), [(-0.024, 0.052, 0.014, 3), (-0.052, 0.076, 0.018, 3), (-0.086, 0.078, 0.014, 3)], 0.005, 14, 1)
        for k in range(4):
            limb(p, "rubber", at(0, -0.0265, -0.036 - k * 0.0135), [(0.0035, 0.060, 0.006, 3), (-0.0035, 0.060, 0.006, 3)], 0.002, 14, 1)
        for x in (-0.031, 0.0, 0.031):  # knuckle seats
            for s in (-1, 1):
                limb(p, "steel", at(x + s * 0.0145, 0, -0.098), [(0.010, 0.0036, 0.026, 3), (-0.004, 0.0036, 0.022, 2.6), (-0.010, 0.0036, 0.012, 2.4)], 0.0012, 12, 1)
        p.lathe("motor", at(-0.041, -0.008, -0.036, 0, 0, 14), [(0, -0.017), (0.0125, -0.017), (0.0155, -0.013), (0.0155, 0.013), (0.0125, 0.017), (0, 0.017)], 18)
        lean(left(p) if name.endswith("L") else p)

    finger("M1_Finger", 0.052, 0.0268, 0.0270, False)
    finger("M1_Tip", 0.050, 0.0262, 0.0250, True)

    p = Piece("M1_Cutter")  # hinged at the back, along -z when it is out
    p.lathe("motor", at(0, 0, 0, *SIDE[3:]), [(0, -0.019), (0.0095, -0.019), (0.0115, -0.016), (0.0115, 0.016), (0.0095, 0.019), (0, 0.019)], 16)
    limb(p, "accent", at(0, -0.006, 0), [(-0.006, 0.022, 0.022, 3), (-0.022, 0.032, 0.032, 2.8), (-0.066, 0.034, 0.034, 2.8), (-0.080, 0.028, 0.028, 2.4)], 0.005, 22, 2)
    for k in range(4):
        p.lathe("shell_dark", at(0, -0.006, -0.032 - k * 0.0095, 0, -90), [(0.0150, -0.0022), (0.0188, -0.0018), (0.0188, 0.0018), (0.0150, 0.0022)], 20)
    p.lathe("copper", at(0, -0.006, -0.080, 0, -90), [(0.0125, -0.004), (0.0125, 0.010), (0.0105, 0.013), (0.0105, 0.018), (0.0118, 0.020), (0.0118, 0.026), (0.0085, 0.034), (0.0065, 0.050), (0.0048, 0.050), (0.0048, 0.044), (0, 0.044)], 20)
    lean(p)
    p = Piece("M1_Link")
    rib(p, at(), 0.0092)
    lean(p)


def arch(p, mat, where, r, thick, wide, start, stop, n=18, soft=0.016, long=0.0):
    """A thick curved plate standing over something round, seen from its end: a mudguard. `long` is a flat run in the middle, over two."""
    turn = [math.radians(start + (stop - start) * k / n) for k in range(n + 1)]
    turn = [(t, long / 2 if k <= n // 2 else -long / 2) for k, t in enumerate(turn)]
    if long:
        turn.insert(n // 2 + 1, (math.pi / 2, -long / 2))
    p.slab(mat, where, [((r + thick) * math.cos(t) + d, (r + thick) * math.sin(t)) for t, d in turn] + [(r * math.cos(t) + d, r * math.sin(t)) for t, d in reversed(turn)], wide, soft)


HUMP = [(-1.36, 0.98, 0.46, 3.0, 0, 1.03), (-1.24, 1.20, 0.60, 3.0, 0, 1.045), (-0.98, 1.31, 0.68, 3.0, 0, 1.05), (-0.64, 1.28, 0.64, 3.0, 0, 1.035), (-0.43, 1.18, 0.54, 3.2, 0, 1.01)]


def between(sections, a, b, more=0.0):
    """The part of a swell from z = a to b, and how much bigger all round."""
    line = _swell(sections, 8)
    return [(z, w + more, h + more, *rest) for z, w, h, *rest in (min(line, key=lambda s: abs(s[0] - (a + (b - a) * t / 4))) for t in range(5))]


def hauler():
    """H-4 carries for everyone. An ox: all shoulder, a low broad head, a bed behind, and two arms that could lift a car."""
    p = Piece("H4_Body")
    limb(p, "frame", at(), [(-1.26, 0.86, 0.26, 4, 0, 0.72), (-1.10, 1.04, 0.36, 4, 0, 0.72), (1.36, 1.04, 0.36, 4, 0, 0.72), (1.54, 0.92, 0.28, 4, 0, 0.74)], 0.03, 22, 1)
    limb(p, "shell_dark", at(), [(z, w - 0.09, h - 0.09, *r) for z, w, h, *r in HUMP], 0.03, 24, 1)
    # The shoulders: three great covers, an even gap between them.
    pressed(p, "accent", at(), between(HUMP, -1.36, -1.135), -14, 194, 0.034, 30, 1)
    pressed(p, "accent", at(), between(HUMP, -1.115, -0.665), -24, 204, 0.034, 30, 1)
    pressed(p, "shell", at(), between(HUMP, -0.645, -0.43), -24, 204, 0.034, 30, 1)
    studs(p, "steel", at(), HUMP, [(a, z) for a in (4, 176, 48, 132) for z in (-1.04, -0.73)], 0.013)
    pressed(p, "motor", at(), between(HUMP, -1.03, -0.80, 0.014), 98, 128, 0.014, 14, 1)  # a patch
    studs(p, "steel", at(), [(z, w + 0.02, h + 0.02, *r) for z, w, h, *r in HUMP], [(a, z) for a in (101, 125) for z in (-0.995, -0.835)], 0.010)
    # Its breast: a deep grille of thick bars, two lamps sunk beside it, a buffer below that has met many walls.
    shell(p, "shadow", at(0, 0.985, -1.352), (0.70, 0.30, 0.03), 0.10, 0.008)
    line = [Vector((x, y + 0.985, -1.366)) for x, y in rounded(0.74, 0.34, 0.12, 6)]
    p.pipe("frame", line + line[:1], 0.026, 0.0, 12)
    for k in range(4):
        p.lathe("steel", at(0, 0.886 + k * 0.066, -1.372, *SIDE[3:]), [(0, -0.335), (0.014, -0.332), (0.020, -0.32), (0.020, 0.32), (0.014, 0.332), (0, 0.335)], 14)
    for s in (-1, 1):
        w = at(s * 0.455, 1.035, -1.335, 0, -90)
        p.lathe("frame", w, [(0, -0.03), (0.080, -0.03), (0.090, 0.0), (0.090, 0.040), (0.082, 0.052), (0.070, 0.050), (0.064, 0.024), (0, 0.024)], 28)
        p.lathe("beam", w, [(0.064, 0.024), (0.045, 0.036), (0, 0.042)], 24)
        limb(p, "frame", at(s * 0.42, 0.665, 0), [(-1.38, 0.10, 0.10, 3), (-1.16, 0.15, 0.16, 3)], 0.02, 14, 1)
    bumper(p, at(0, 0.655, -1.385), 1.34, 0.088)
    for x in (-0.42, 0.42):
        p.lathe("steel", at(x, 0.655, -1.385, *SIDE[3:]), [(0.087, -0.042), (0.094, -0.036), (0.094, 0.036), (0.087, 0.042)], 28)
    # The bed: a tread floor in a tub with rolled sides, a rail round it, hatches along it. It tips, on a hinge at the back.
    b, g = Piece("H4_Bed"), Piece("H4_Gate")
    b.box("deck", at(0, 0.915, 0.60), (1.14, 0.05, 1.92), 0.012)
    for k in range(5):
        limb(b, "frame", at(0, 0.945, 0.60 + (k - 2) * 0.36), [(-0.045, 1.08, 0.030, 5), (0.045, 1.08, 0.030, 5)], 0.010, 18, 1)
    for s in (-1, 1):
        limb(b, "accent", at(s * 0.612, 1.03, 0), [(-0.40, 0.09, 0.30, 4), (1.56, 0.09, 0.30, 4)], 0.030, 18, 1)
        b.pipe("frame", [(s * 0.612, 1.10, -0.34), (s * 0.612, 1.225, -0.34), (s * 0.612, 1.225, 1.50), (s * 0.612, 1.10, 1.50)], 0.036, 0.13, 14)
        for z in (-0.06, 0.58, 1.22):
            limb(b, "steel", at(s * 0.612, 1.195, z), [(-0.045, 0.092, 0.09, 3), (0.045, 0.092, 0.09, 3)], 0.0115, 14, 1)
        for z, mat, handle in ((-0.03, "shell", "latch"), (0.60, "accent" if s > 0 else "motor", None), (1.23, "shell", "latch")):
            hatch(b, mat, at(s * 0.655, 1.035, z, s * 90), 0.50, 0.19, 0.055, 0.010, 0.022, handle, False)
            for x, y in ((-0.205, -0.055), (-0.205, 0.055), (0.205, -0.055), (0.205, 0.055)):
                stud(b, at(s * 0.677, 1.035 + y, z + x, s * 90), 0.011)
    for z in (-0.10, 0.45, 1.00):
        b.box("steel", at(0, 0.880, z), (0.96, 0.045, 0.09), 0.012)
    p.box("shadow", at(0, 0.899, 0.42), (0.62, 0.008, 1.30), 0.0)
    for s in (-1, 1):
        # Guards over the wheels: one in front, one long one over the back pair. A length of it came off something white.
        for k, z in enumerate((-0.72, 0.36, 1.18)):
            limb(p, "frame", at(s * 0.60, 0.90, z), [(-0.10, 0.14, 0.12, 3), (0.10, 0.14, 0.12, 3)], 0.02, 14, 1)
            knuckle(p, at(s * 0.575, 0.60, z + 0.30, *SIDE[3:]), 0.115, 0.13)
        arch(p, "accent", at(s * 0.815, 0.44, -0.72, 90), 0.485, 0.042, 0.37, 24, 156)
        arch(p, "rubber", at(s * 1.004, 0.44, -0.72, 90), 0.476, 0.060, 0.030, 22, 158, 18, 0.012)
        arch(p, "accent", at(s * 0.815, 0.44, 0.77, 90), 0.485, 0.042, 0.37, 24, 156, 18, 0.016, 0.82)
        arch(p, "rubber", at(s * 1.004, 0.44, 0.77, 90), 0.476, 0.060, 0.030, 22, 158, 18, 0.012, 0.82)
        for z in (0.48, 1.06):
            limb(p, "steel", at(s * 0.815, 0.969, z), [(-0.026, 0.392, 0.026, 5), (0.026, 0.392, 0.026, 5)], 0.008, 24, 1)
        if s > 0:
            limb(p, "shell", at(s * 0.815, 0.968, 0.77), [(-0.235, 0.384, 0.022, 6), (0.235, 0.384, 0.022, 6)], 0.008, 26, 1)
        knuckle(p, at(s * 0.745, 1.08, -1.04, *SIDE[3:]), 0.205, 0.26)
        hose(p, [(s * 0.50, 1.31, -0.70), (s * 0.66, 1.36, -0.78), (s * 0.76, 1.33, -0.94), (s * 0.76, 1.20, -1.02)], 0.026)
    shell(g, "accent", at(0, 1.03, 1.585), (1.22, 0.32, 0.08), 0.08, 0.026)
    hatch(g, "shell", at(0, 1.03, 1.625), 0.70, 0.20, 0.05, 0.010, 0.022, "bar", False)
    for x in (-0.31, 0.31):
        for y in (-0.06, 0.06):
            stud(g, at(x, 1.03 + y, 1.647), 0.011)
    for s in (-1, 1):
        limb(g, "lamp", at(s * 0.50, 1.055, 1.632), [(-0.012, 0.11, 0.042, 4), (0.012, 0.11, 0.042, 4)], 0.006, 16, 1)
        knuckle(b, at(s * 0.40, 0.885, 1.555, *SIDE[3:]), 0.040, 0.20)
    bumper(p, at(0, 0.74, 1.58), 1.10, 0.060)
    # Its own few things: a bedroll nobody has unrolled for a century, a power pack, a stack with a cowl.
    b.lathe("cloth", at(0, 1.075, -0.255, *SIDE[3:]), [(0, -0.44), (0.030, -0.455), (0.060, -0.445), (0.088, -0.462), (0.118, -0.445), (0.130, -0.41), (0.124, -0.27), (0.132, 0), (0.124, 0.27), (0.130, 0.41), (0.118, 0.445), (0.088, 0.462), (0.060, 0.445), (0.030, 0.455), (0, 0.44)], 26)
    for x in (-0.27, 0.27):
        b.lathe("rubber", at(x, 1.075, -0.255, *SIDE[3:]), [(0.120, -0.026), (0.132, -0.024), (0.132, 0.024), (0.120, 0.026)], 28)
        limb(b, "steel", at(x, 1.205, -0.255), [(-0.028, 0.066, 0.016, 4), (0.028, 0.066, 0.016, 4)], 0.005, 14, 1)
    limb(p, "motor", at(0.27, 1.385, -0.60), [(-0.17, 0.32, 0.15, 3.4), (-0.10, 0.38, 0.19, 3.4), (0.12, 0.38, 0.19, 3.4), (0.17, 0.33, 0.15, 3.4)], 0.03, 22, 1)
    grab(p, at(0.27, 1.470, -0.60, 0, -90), 0.22, 0.05, 0.014, "red")
    louvres(p, at(0.27, 1.375, -0.428), 0.22, 0.10, 3, "frame")
    p.lathe("steel", at(-0.36, 1.30, -0.56), [(0.085, 0), (0.085, 0.03), (0.062, 0.045), (0.062, 0.20), (0.074, 0.21), (0.074, 0.30), (0.066, 0.31), (0.052, 0.31), (0.048, 0.22), (0, 0.22)], 28)
    pressed(p, "shell", at(-0.36, 1.60, -0.56, 0, 90), [(-0.055, 0.19, 0.19, 2), (-0.035, 0.14, 0.14, 2), (-0.028, 0.03, 0.03, 2)], 0, 360, 0.010, 24, 1)
    lean(p)
    for q, y, z in ((b, 0.90, 1.50), (g, 0.885, 1.585)):
        q.bm.transform(Matrix.Translation((0, -y, -z)))
        q.inward = [(f, to - Vector((0, y, z))) for f, to in q.inward]
        lean(q)
    for k, r in enumerate((0.052, 0.040, 0.028)):  # the ram that lifts it, one length in another, 0.42 along -z
        p = Piece("H4_Ram%d" % k)
        p.lathe("motor" if k == 0 else "steel", at(0, 0, 0, 0, -90), [(0, 0), (r, 0), (r, 0.395), (r + 0.007, 0.40), (r + 0.007, 0.415), (r, 0.42), (0, 0.42)], 20)
        lean(p)

    p = Piece("H4_Pulse")  # the one light that never goes out
    p.lathe("frame", at(0, 0, 0, 0, -90), [(0, -0.02), (0.044, -0.02), (0.048, 0.0), (0.044, 0.012), (0.034, 0.013), (0.032, 0.004)], 24)
    p.lathe("lamp", at(0, 0, 0, 0, -90), [(0.032, 0.004), (0.026, 0.016), (0.012, 0.022), (0, 0.023)], 20)
    lean(p)

    p = Piece("H4_Head")  # the neck pivots at the origin
    knuckle(p, at(0, 0.02, 0), 0.150, 0.10)
    for k in range(4):
        r = 0.115 - k * 0.004
        p.lathe("rubber", at(0, 0.082 + k * 0.026, -0.008 * k), [(0, -0.016), (r * 0.82, -0.016), (r, -0.004), (r, 0.004), (r * 0.82, 0.016), (0, 0.016)], 26)
    h = at(0, 0.265, -0.06)
    limb(p, "shell_dark", h, [(-0.215, 0.48, 0.175, 3.2), (-0.08, 0.53, 0.215, 3), (0.10, 0.47, 0.200, 3), (0.205, 0.36, 0.140, 2.8)], 0.03, 32, 2)
    louvres(p, h @ at(0, 0, 0.203), 0.22, 0.085, 3, "frame")
    pressed(p, "shell", h, [(-0.262, 0.50, 0.215, 3.2, 0, 0.010), (-0.20, 0.55, 0.250, 3, 0, 0.004), (-0.06, 0.575, 0.275, 3), (0.10, 0.52, 0.250, 2.8), (0.185, 0.42, 0.19, 2.6)], 4, 176, 0.020, 28, 2)
    pressed(p, "accent", h, [(-0.235, 0.51, 0.215, 3.2, 0, -0.008), (-0.14, 0.555, 0.255, 3), (0.08, 0.525, 0.250, 2.8), (0.165, 0.44, 0.20, 2.6)], 186, 354, 0.020, 28, 2)
    shell(p, "shadow", h @ at(0, 0.018, -0.218, 180), (0.425, 0.082, 0.020), 0.040, 0.006)
    line = [h @ Vector((x, y + 0.018, -0.228)) for x, y in rounded(0.435, 0.092, 0.044, 6)]
    p.pipe("frame", line + line[:1], 0.0105, 0.0, 10)
    for x, r in ((-0.165, 0.021), (0.165, 0.021), (0.122, 0.014)):
        p.lathe("steel", h @ at(x, 0.018, -0.227, 0, -90), [(r + 0.006, 0), (r + 0.006, 0.006), (r, 0.009), (r * 0.94, 0.002)], 20)
        p.lathe("lens", h @ at(x, 0.018, -0.227, 0, -90), [(r * 0.95, 0.001), (r * 0.7, 0.006), (0, 0.010)], 18)
    bumper(p, h @ at(0, -0.092, -0.225), 0.36, 0.026)
    studs(p, "steel", h, [(-0.262, 0.50, 0.215, 3.2, 0, 0.010), (-0.06, 0.575, 0.275, 3), (0.185, 0.42, 0.19, 2.6)], [(a, z) for a in (58, 122) for z in (-0.17, 0.10)], 0.009)
    pressed(p, "motor", h, [(-0.10, 0.578, 0.279, 3), (0.03, 0.560, 0.272, 2.9)], 52, 84, 0.010, 12, 1)
    for s in (-1, 1):
        p.lathe("motor", h @ at(s * 0.275, 0.02, -0.02, *SIDE[3:]), [(0, -0.03), (0.046, -0.03), (0.056, -0.020), (0.056, 0.020), (0.046, 0.03), (0, 0.03)], 22)
    lean(p)

    p = Piece("H4_Eye")  # what shows in the slit: it slides to where H-4 looks, and shuts
    limb(p, "window", at(), [(-0.006, 0.125, 0.040, 3), (0.006, 0.125, 0.040, 3)], 0.004, 20, 1)
    lean(p)

    for name in ("H4_Ear", "H4_EarL"):  # a lamp on a stalk either side of the head, like horns
        p = Piece(name)
        limb(p, "frame", at(0, 0, 0, 90), [(0.0, 0.062, 0.062, 2.6), (0.055, 0.050, 0.050, 2.6), (0.10, 0.060, 0.060, 2.6)], 0.010, 18, 2)
        w = at(0.135, 0.012, -0.020, 0, -90)
        p.lathe("accent", w, [(0, -0.105), (0.040, -0.102), (0.068, -0.080), (0.078, -0.045), (0.080, 0.020)], 28)
        p.lathe("rubber", w, [(0.076, 0.012), (0.090, 0.016), (0.094, 0.028), (0.090, 0.042), (0.078, 0.046), (0.068, 0.040), (0.066, 0.022)], 28)
        p.lathe("beam", w, [(0.068, 0.022), (0.048, 0.034), (0, 0.042)], 26)
        lean(left(p) if name.endswith("L") else p)

    p = Piece("H4_Link")  # a swing arm from the frame to a hub, 0.33 along -z
    limb(p, "frame", at(), [(0.04, 0.075, 0.12, 3), (-0.16, 0.085, 0.13, 3), (-0.36, 0.075, 0.12, 3)], 0.02, 20, 2)
    knuckle(p, at(0.02, 0, -0.33, *SIDE[3:]), 0.125, 0.16)
    lean(p)

    p = Piece("H4_Tyre")
    w = at(0, 0, 0, 0, 0, 90)
    p.lathe("rubber", w, [(0.235, -0.115), (0.262, -0.142), (0.315, -0.150), (0.365, -0.138), (0.396, -0.105), (0.405, -0.05), (0.407, 0), (0.405, 0.05), (0.396, 0.105), (0.365, 0.138), (0.315, 0.150), (0.262, 0.142), (0.235, 0.115)], 28)
    for t in range(20):
        for s in (-1, 1):
            limb(p, "rubber", w @ at(0, s * 0.072, 0, t * 18 + s * 4.5) @ at(0.402, 0, 0, 0, s * 24), [(-0.026, 0.040, 0.142, 5), (0.026, 0.040, 0.142, 5)], 0.0044, 8, 1)
    for s in (-1, 1):
        p.lathe("accent", w, [(0.242, s * 0.118), (0.252, s * 0.128), (0.238, s * 0.134), (0.222, s * 0.122), (0.205, s * 0.075), (0.150, s * 0.062)], 24)
        p.lathe("shell", w, [(0.155, s * 0.058), (0.150, s * 0.085), (0.135, s * 0.098), (0.085, s * 0.100), (0.075, s * 0.125), (0.062, s * 0.134), (0, s * 0.134)], 20)
        p.bolts("steel", [w @ at(0, s * 0.097, 0, a * 60) @ at(0.112, 0, 0, 0, 0 if s > 0 else 180) for a in range(6)], 0.016, 0.018)
    lean(p)

    p = Piece("H4_Arm")  # shoulder to elbow, 0.72 along -z
    knuckle(p, at(0, 0, 0, *SIDE[3:]), 0.190, 0.21)
    limb(p, "frame", at(), [(-0.06, 0.15, 0.20), (-0.62, 0.13, 0.15)], 0.02, 16, 1)
    ARM = [(-0.165, 0.215, 0.285, 2.8), (-0.30, 0.245, 0.310, 2.8), (-0.46, 0.220, 0.265, 2.8), (-0.585, 0.180, 0.205, 2.8)]
    pressed(p, "accent", at(), between(ARM, -0.165, -0.395), -44, 224, 0.026, 24, 1)
    pressed(p, "shell", at(), between(ARM, -0.412, -0.585), -44, 224, 0.026, 24, 1)
    studs(p, "steel", at(), ARM, [(a, z) for a in (4, 176) for z in (-0.20, -0.36, -0.55)], 0.012)
    for s in (-1, 1):
        limb(p, "frame", at(s * 0.098, 0, 0), [(-0.58, 0.036, 0.11, 4), (-0.70, 0.040, 0.16, 3), (-0.80, 0.036, 0.10, 2.4)], 0.014, 18, 2)
    limb(p, "steel", at(0, -0.150, -0.23), [(0.050, 0.085, 0.085, 3), (-0.050, 0.085, 0.085, 3)], 0.014, 18, 1)
    lean(p)
    p = Piece("H4_Fore")  # elbow to wrist, 0.60 along -z
    knuckle(p, at(0, 0, 0, *SIDE[3:]), 0.120, 0.150)
    limb(p, "frame", at(), [(-0.05, 0.14, 0.15), (-0.30, 0.16, 0.16), (-0.56, 0.13, 0.13)], 0.02, 16, 1)
    ARM = [(-0.125, 0.205, 0.215, 2.8), (-0.24, 0.240, 0.250, 2.8), (-0.40, 0.215, 0.220, 2.8), (-0.535, 0.185, 0.185, 2.6)]
    pressed(p, "accent", at(), between(ARM, -0.125, -0.385), -44, 224, 0.024, 24, 1)
    pressed(p, "motor", at(), between(ARM, -0.402, -0.535), -70, 250, 0.024, 26, 1)
    studs(p, "steel", at(), ARM, [(a, z) for a in (4, 176) for z in (-0.165, -0.345)], 0.012)
    limb(p, "steel", at(0, -0.125, -0.23), [(0.050, 0.080, 0.080, 3), (-0.050, 0.080, 0.080, 3)], 0.014, 18, 1)
    p.lathe("steel", at(0, 0, -0.565, 0, -90), [(0, -0.02), (0.075, -0.02), (0.085, -0.010), (0.085, 0.020), (0.075, 0.035), (0, 0.035)], 28)
    hose(p, [(0.085, -0.085, -0.10), (0.150, -0.150, -0.22), (0.140, -0.130, -0.44), (0.070, -0.070, -0.55)], 0.022)
    lean(p)
    p = Piece("H4_Hand")  # the wrist's motor and three knuckles round it
    p.lathe("motor", at(0, 0, 0, 0, -90), [(0, -0.012), (0.095, -0.012), (0.118, 0.0), (0.124, 0.015), (0.124, 0.070), (0.112, 0.085), (0.080, 0.090), (0, 0.090)], 34)
    for k in range(12):
        p.box("motor", at(0, 0, -0.042, 0, 0, k * 30 + 15) @ at(0.124, 0, 0), (0.012, 0.026, 0.046), 0.004)
    p.lathe("shell_dark", at(0, 0, 0, 0, -90), [(0.080, 0.088), (0.086, 0.13), (0.070, 0.150), (0, 0.152)], 28)
    p.lathe("rubber", at(0, 0, 0, 0, -90), [(0, 0.150), (0.052, 0.150), (0.050, 0.166), (0, 0.170)], 24)
    for a in (90, 210, 330):
        for s in (-1, 1):
            limb(p, "steel", at(0, 0, 0, 0, 0, a - 90) @ at(s * 0.043, 0.098, 0), [(-0.150, 0.016, 0.050, 2.6), (-0.115, 0.018, 0.068, 3), (-0.070, 0.016, 0.050, 3)], 0.005, 14, 1)
    lean(p)
    p = Piece("H4_Claw")  # one finger's first bone, 0.17 along -z, its back to +y
    p.lathe("motor", at(0, 0, 0, *SIDE[3:]), [(0, -0.034), (0.020, -0.034), (0.030, -0.028), (0.030, 0.028), (0.020, 0.034), (0, 0.034)], 12)
    limb(p, "shell_dark", at(), [(-0.01, 0.046, 0.048), (-0.165, 0.044, 0.046)], 0.008, 16, 1)
    pressed(p, "shell", at(), [(-0.036, 0.072, 0.076, 2.8), (-0.09, 0.080, 0.084, 2.8), (-0.140, 0.070, 0.072, 2.8)], -30, 210, 0.012, 16, 1)
    lean(p)
    p = Piece("H4_Tip")
    p.lathe("motor", at(0, 0, 0, *SIDE[3:]), [(0, -0.032), (0.018, -0.032), (0.027, -0.027), (0.027, 0.027), (0.018, 0.032), (0, 0.032)], 12)
    limb(p, "rubber", at(), [(-0.012, 0.050, 0.050), (-0.10, 0.062, 0.058, 2.8, 0, -0.004), (-0.155, 0.050, 0.040, 2.6, 0, -0.010), (-0.178, 0.034, 0.024, 2.4, 0, -0.012)], 0.0115, 14, 1)
    for k in range(4):
        p.lathe("rubber", at(0, -0.031, -0.052 - k * 0.028, *SIDE[3:]), [(0, -0.026), (0.008, -0.024), (0.010, -0.018), (0.010, 0.018), (0.008, 0.024), (0, 0.026)], 7)
    pressed(p, "steel", at(), [(-0.030, 0.066, 0.066, 2.8), (-0.09, 0.072, 0.066, 2.8, 0, -0.002), (-0.135, 0.062, 0.052, 2.8, 0, -0.005)], 10, 170, 0.010, 14, 1)
    lean(p)


if __name__ == "__main__":
    start(soft=0.018, grid=0.10, near=0.22)
    repair(), arm(), hauler()
    export(sys.argv[sys.argv.index("--") + 1])
