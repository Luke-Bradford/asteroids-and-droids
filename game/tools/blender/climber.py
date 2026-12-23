"""S-6, the climber: a low hull slung between six thick legs, each ending in a magnet that lets go by hand.

blender --background --factory-startup --python tools/blender/climber.py -- <out.glb>
Forward is -z. Every pivot is at the origin of its piece, and every bone of a leg runs along -z with its back to +y.
The game joins the pieces and moves them; the numbers it needs are the ones just below.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from mathutils import noise  # noqa: E402

from parts import _spot, _swell, curve, skin, up  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

SIDE = (0, 0, 0, 0, 0, 90)  # a lathe lying along x
AHEAD = (0, -90)  # yaw and pitch that turn a lathe's y to -z
HIP, THIGH, SHIN, SOLE = 0.075, 0.30, 0.36, 0.064  # swing to thigh, thigh to knee, knee to ankle, ankle to deck
HIPS = [(0.125, -0.036, -0.185), (0.145, -0.025, 0.0), (0.125, -0.025, 0.185)]
NECK, CHIN, JAWS = (0, 0.060, -0.158), (0, -0.070, -0.225), (0.036, -0.036, -0.268)
KEEP = {"S6_Body": 0.60, "S6_Head": 0.70, "S6_Hip": 0.55, "S6_Thigh": 0.58, "S6_Shin": 0.64, "S6_Jaw": 0.8, "S6_Torch": 0.8, "Husk": 0.48}
SOFT = ("rubber", "cable", "copper", "shadow", "wet", "lens", "lamp", "beam")  # nothing on these to rub off


class Own(Piece):
    """A Piece of little: drums and pipes with only the points they need, no bright wear on what is not painted,
    and a hundred years of dirt that lies in patches. `far`: drawn for a distance, without its small fixings."""

    def __init__(self, name, far=False):
        super().__init__(name)
        self.far = far

    def few(self, n, least=6):
        return max(least, round(n * 0.55)) if self.far else n

    def lathe(self, mat, where, profile, sides=16, bevel=0.0, edge="edge", sharp=25.0):
        n, rings = self.few(sides), []
        for r, h in profile:
            rings.append([self.bm.verts.new(where @ Vector((r * math.cos(t * math.tau / n), h, r * math.sin(t * math.tau / n)))) for t in range(n if r > 1e-6 else 1)])
        slot = self._slot(mat)
        for a, b in zip(rings, rings[1:]):
            for t in range(n):
                q = [a[t % len(a)], b[t % len(b)], b[(t + 1) % len(b)], a[(t + 1) % len(a)]]
                q = [v for k, v in enumerate(q) if v is not q[k - 1]]
                if len(q) > 2:
                    f = self.bm.faces.new(q)
                    f.material_index, f.smooth = slot, True

    def pipe(self, mat, points, r, bend=None, sides=8):
        p = [Vector(q) for q in points]
        bend, line = r * 2.5 if bend is None else bend, [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            d = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
            s, e = b + (a - b).normalized() * d, b + (c - b).normalized() * d
            line += [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in ((0, 1) if self.far else (0, 0.33, 0.67, 1.0))]
        self.run(mat, line + [p[-1]], r, sides)

    def run(self, mat, line, r, sides=8):
        """A pipe with one ring at each point of a line that already curves."""
        n, side, rings = self.few(sides, 5), None, []
        for k, c in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))) if side is None else side
            side = (side - way * side.dot(way)).normalized()
            rings.append([c + (side * math.cos(t * math.tau / n) + way.cross(side) * math.sin(t * math.tau / n)) * r for t in range(n)])
        skin(self, mat, rings)

    def _measure(self):
        super()._measure()
        paint, soft = self.bm.verts.layers.float_color["Color"], {k for k, m in enumerate(self.mats) if m in SOFT}
        for v in self.bm.verts:
            c, bare = v[paint], all(f.material_index in soft for f in v.link_faces)
            old = max(0.0, noise.noise(v.co * 17.0) + 0.25) * 0.42 + max(0.0, noise.noise(v.co * 48.0)) * 0.22
            v[paint] = (c[0] * (1 - old), 0.0 if bare else c[1], c[2], 1.0)


def limb(p, mat, where, sections, roll=0.006, around=16, along=1):
    """parts.limb with fewer cuts: a solid that swells through `sections` along z, its two ends rounded by `roll`."""
    s, n = _swell(sections, 1 if p.far else along), p.few(around)
    way = 1 if s[-1][0] > s[0][0] else -1
    ends = ((0.0, 0.7),) if p.far else (((0.0, 0.8),) if roll < 0.0026 else ((0.0, 1.0), (0.30, 0.30)))
    line = [((s[0][0] + way * roll * d, *s[0][1:]), roll * i) for d, i in ends] + [((s[0][0] + way * roll, *s[0][1:]), 0.0)] * (not p.far)
    line += [(q, 0.0) for q in s[1:-1]]
    line += [((s[-1][0] - way * roll, *s[-1][1:]), 0.0)] * (not p.far) + [((s[-1][0] - way * roll * d, *s[-1][1:]), roll * i) for d, i in ends[::-1]]
    skin(p, mat, [[where @ _spot(q, k * 360 / n, pull) for k in range(n)] for q, pull in line])


def pressed(p, mat, where, sections, start_=-20, stop=200, thick=0.008, around=18, along=1):
    """parts.pressed with fewer cuts: a thick cover lying over a limb from `start_` to `stop` degrees, all its rims rolled."""
    s, n = _swell(sections, 1 if p.far else along), p.few(around)
    way, back = 1 if s[-1][0] > s[0][0] else -1, max(3, n // 2)
    turn = ((0.0, 0.40), (0.14, 0.12), (0.48, 0.0)) if not p.far else ((0.0, 0.2),)
    line = [((s[0][0] + way * thick * d, *s[0][1:]), thick * i) for d, i in turn] + [(q, 0.0) for q in s[1:-1]] + [((s[-1][0] - way * thick * d, *s[-1][1:]), thick * i) for d, i in turn[::-1]]
    rings = []
    for q, pull in line:
        lean_ = math.degrees(thick * 0.45 / (max(q[1], q[2]) / 2))
        ring = [_spot(q, start_ + (stop - start_) * k / n, pull) for k in range(n + 1)] + [_spot(q, stop + lean_, thick * 0.5)]
        ring += [_spot(q, stop - (stop - start_) * k / back, thick - pull) for k in range(back + 1)] + [_spot(q, start_ - lean_, thick * 0.5)]
        rings.append([where @ v for v in ring])
    skin(p, mat, rings)


def knuckle(p, where, r, w, mat="motor", cap="steel", sides=16):
    """parts.knuckle, lighter: two rolled drums with a dark waist, and a dish with its bolt at each end."""
    h, q, g = w / 2, r * 0.16, w * 0.07
    side = [(r * 0.52, h - r * 0.16), (r * 0.62, h), (r - q, h), (r, h - q), (r, g * 1.6), (r * 0.95, g)] if not p.far else [(r - q, h), (r, h - q)]
    p.lathe(mat, where, [(0, -side[0][1])] + [(a, -b) for a, b in side] + [(a, b) for a, b in reversed(side)] + [(0, side[0][1])], sides)
    if p.far:
        return
    p.lathe("shadow", where, [(r * 0.95, -g), (r * 0.88, 0), (r * 0.95, g)], sides)
    for s in (-1, 1):
        p.lathe(cap, where @ at(0, s * (h - r * 0.16), 0, 0, 0 if s > 0 else 180), [(r * 0.34, 0), (r * 0.30, r * 0.14), (r * 0.16, r * 0.14), (0, r * 0.06)], 8)


def stud(p, where, r=0.004, mat="steel"):
    """One sunk screw facing +z of `where`."""
    if p.far:
        return
    w = where @ at(0, 0, 0, 0, 90)
    p.lathe("shadow", w, [(r * 1.75, -0.0012), (r * 1.35, 0.0006), (0, 0.0006)], 9)
    p.lathe(mat, w, [(r * 1.05, 0), (r * 0.95, r * 0.6), (r * 0.40, r * 0.45), (0, r * 0.2)], 6)


def studs(p, mat, where, sections, spots, r=0.004):
    """parts.studs with this file's own screw: each at (which way round in degrees, z)."""
    for angle, z in spots:
        s = _swell([between(sections, z, z, 0, 1)[0]] * 2, 1)[0]
        a, b, c = _spot(s, angle), _spot(s, angle + 3), _spot(s, angle, 0.01)
        out = Vector((0, 0, 1)).cross(b - a).normalized()
        out = -out if out.dot(a - c) < 0 else out
        stud(p, where @ aim((a.x, a.y, z), Vector((a.x, a.y, z)) + out) @ at(0, -0.5004, 0, 0, -90), r, mat)


def bolts(p, places, r=0.004, h=0.0035):
    """Plain hexagon heads standing along each place's y."""
    for w in () if p.far else places:
        p.lathe("steel", w, [(r, 0), (r * 0.92, h), (0, h)], 6)


def tile(p, mat, where, w, h, lift, square=5.0, around=16):
    """A small soft-cornered plate standing `lift` proud of `where`, facing its +z."""
    limb(p, mat, where, [(-0.001, w, h, square), (lift, w, h, square)], min(lift * 0.6, 0.003), around)


def grille(p, where, w, h, n=3):
    """A vent facing +z: a cast frame round a dark hole with blades across it."""
    tile(p, "frame", where, w, h, 0.006, 4.0, 18)
    tile(p, "shadow", where, w * 0.82, h * 0.74, 0.0066, 4.0, 14)
    for k in range(0 if p.far else n):
        limb(p, "steel", where @ at(0, h * 0.70 * ((k + 0.5) / n - 0.5), 0.0068, 90, 0), [(-w * 0.38, 0.0045, h * 0.10, 2.5), (w * 0.38, 0.0045, h * 0.10, 2.5)], 0.001, 8)


def hose(p, points, r, mat="rubber", step=0.018, sides=9):
    """A hose bending smoothly through every point, crimped into a collar at each end."""
    line = curve(points, step * (2.2 if p.far else 1.0))
    p.run(mat, line, r, sides)
    for a, b in () if p.far else ((line[0], line[1]), (line[-1], line[-2])):
        p.lathe("steel", aim(a, a + (b - a).normalized() * 0.02) @ at(0, -0.01, 0), [(0, -0.003), (r * 1.45, -0.003), (r * 1.45, r * 1.0), (r * 1.2, r * 1.3), (r * 1.2, r * 2.2), (r, r * 2.5)], 10)


def lean(p):
    """Finish a piece, then thin its mesh where the surface hardly bends. The clean points beside a worn rim stay."""
    ob = p.done()
    if p.name not in KEEP:
        return
    thin = ob.modifiers.new("thin", "DECIMATE")
    thin.ratio = KEEP[p.name]
    worn, held = [c.color[1] > 0.05 for c in ob.data.color_attributes["Color"].data], set()
    for e in ob.data.edges:
        i, j = e.vertices
        if worn[i] != worn[j]:
            held.add(j if worn[i] else i)
    if p.name == "S6_Body":  # the neck ring and the nose: the camera sits a hand's breadth from them (these points are in Blender's axes)
        held |= {v.index for v in ob.data.vertices if v.co.y > 0.085 and v.co.z > 0.012}
    ob.vertex_groups.new(name="held").add(list(held), 1.0, "REPLACE")
    thin.vertex_group, thin.invert_vertex_group, thin.vertex_group_factor = "held", True, 10.0
    ob.modifiers.move(len(ob.modifiers) - 1, 0)


def between(sections, a, b, more=0.0, steps=3):
    """The part of a straight-sided swell from z = a to b, and how much bigger all round."""
    def cut(z):
        for s, t in zip(sections, sections[1:]):
            if min(s[0], t[0]) - 1e-6 <= z <= max(s[0], t[0]) + 1e-6:
                f = (z - s[0]) / (t[0] - s[0])
                return tuple(q + (r - q) * f for q, r in zip(s, t))
        return min(sections, key=lambda s: abs(s[0] - z))
    return [(z, w + more, h + more, *rest) for z, w, h, *rest in (cut(a + (b - a) * t / steps) for t in range(steps + 1))]


# --- the hull ------------------------------------------------------------------------------------

HULL = [(-0.262, 0.146, 0.070, 2.6, 0, -0.012), (-0.235, 0.180, 0.092, 2.5, 0, -0.012), (-0.200, 0.208, 0.114, 2.5, 0, -0.010), (-0.160, 0.236, 0.136, 2.5, 0, -0.006), (-0.110, 0.268, 0.162, 2.6, 0, 0.002), (-0.055, 0.296, 0.186, 2.8, 0, 0.010), (0.0, 0.306, 0.196, 2.8, 0, 0.010), (0.110, 0.296, 0.184, 2.8, 0, 0.010), (0.150, 0.276, 0.168, 2.8, 0, 0.010)]


def body(p):
    limb(p, "shell_dark", at(), [(-0.250, 0.110, 0.040, 3, 0, -0.012), (-0.200, 0.180, 0.080, 3, 0, -0.008), (-0.085, 0.230, 0.082, 3, 0, -0.004), (0.0, 0.246, 0.140, 3, 0, 0), (0.170, 0.226, 0.120, 3, 0, 0), (0.245, 0.180, 0.080, 3, 0, 0)], 0.010, 18)
    # Two covers a side, hinged on nothing now, and an open gutter down the spine between them.
    for lo, hi, a, b, mat in ((-6, 62, -0.262, -0.052, "line"), (118, 186, -0.262, -0.052, "line"), (-6, 68, -0.043, 0.150, "line"), (112, 186, -0.043, 0.150, "bone")):
        pressed(p, mat, at(), between(HULL, a, b, 0, 7 if a < -0.1 else 3), lo, hi, 0.0085, 17)
        side = 0 if lo < 0 else 180
        studs(p, "steel", at(), HULL, [(abs(side - q), z) for q in (3, 60 if a > -0.1 else 54) for z in ((a + 0.036, b - 0.016) if a < -0.1 else (a + 0.016, b - 0.018))], 0.0042)
    # Somebody's plate over a burn.
    pressed(p, "motor", at(), between(HULL, -0.165, -0.085, 0.009, 2), 26, 54, 0.005, 6)
    studs(p, "steel", at(), between(HULL, -0.165, -0.085, 0.011), [(q, z) for q in (30, 50) for z in (-0.156, -0.094)], 0.0032)
    # The gutter: straps across a dark floor, three feed lines and a bright pipe under them, a rail each side.
    limb(p, "shadow", at(0, 0.070, 0), [(-0.108, 0.092, 0.026, 4, 0, -0.018), (-0.060, 0.092, 0.030, 4, 0, 0), (0.125, 0.092, 0.030, 4, 0, 0)], 0.004, 12)
    for x, r, mat, q in ((-0.028, 0.0085, "rubber", 0.006), (-0.009, 0.0065, "rubber", -0.004), (0.010, 0.0048, "copper", 0.003), (0.027, 0.0085, "rubber", -0.005)):
        p.pipe(mat, [(x, 0.052, -0.108), (x, 0.074, -0.094), (x + q, 0.092, -0.050), (x - q * 0.6, 0.092, 0.040), (x, 0.080, 0.132)], r, 0.016, 10)
    for z in (-0.050, 0.020, 0.092):
        limb(p, "steel", at(0, 0.0985, z), [(-0.0085, 0.094, 0.012, 4), (0.0085, 0.094, 0.012, 4)], 0.003, 12)
        for x in (-0.038, 0.038):
            stud(p, at(x, 0.1045, z, 0, -90), 0.0038)
    for x in (-0.050, 0.050):
        p.pipe("frame", [(x, 0.062, -0.108), (x, 0.084, -0.100), (x, 0.102, -0.062), (x, 0.103, 0.118), (x, 0.080, 0.138)], 0.0052, 0.012, 9)
    # Where the head sits, right under the player's eye: a turning ring, its bolts, a race with a wiper, a dark plate.
    w = at(0, NECK[1] - 0.024, NECK[2])
    p.lathe("frame", w, [(0.0675, -0.030), (0.0675, 0.006), (0.0660, 0.0095), (0.0630, 0.0115), (0.0535, 0.0115), (0.0515, 0.009), (0.0515, -0.002)], 40)
    p.lathe("steel", w, [(0.0495, -0.002), (0.0495, 0.0135), (0.0480, 0.0155), (0.0400, 0.0155), (0.0385, 0.0140), (0.0385, 0.006)], 36)
    p.lathe("rubber", w, [(0.0388, 0.0100), (0.0365, 0.0115), (0.0350, 0.0095), (0.0350, 0.004), (0, 0.004)], 32)
    bolts(p, [w @ at(0, 0, 0, k * 45 + 22) @ at(0.0586, 0.0112, 0) for k in range(8)], 0.0042, 0.0034)
    for k in range(4):
        limb(p, "frame", w @ at(0, 0.0045, 0, k * 90 + 45), [(-0.0315, 0.008, 0.005, 3), (-0.012, 0.007, 0.005, 3)], 0.0015, 8)
    p.lathe("bronze", w, [(0.0125, 0.003), (0.0125, 0.0085), (0.0105, 0.0100), (0.0070, 0.0100), (0.0060, 0.0060), (0, 0.0060)], 16)
    # Six brackets: a lug over and under each hip's drum.
    for x, y, z in HIPS:
        for s in (-1, 1):
            for v in (-1, 1):
                limb(p, "frame", at(s * x, y + v * 0.0445, z, -90 * s), [(0.075, 0.080, 0.012, 3), (0.010, 0.076, 0.012, 2.6), (-0.018, 0.068, 0.0115, 2.4), (-0.034, 0.044, 0.011, 2.2)], 0.004, 14)
                p.lathe("steel", at(s * x, y + v * 0.050, z, 0, 0, 0 if v > 0 else 180), [(0.0155, 0), (0.0145, 0.0045), (0.0075, 0.0045), (0, 0.002)], 11)
    # The belly: a teal pan, and two flasks of cutting gas strapped along it.
    pressed(p, "motor", at(), [(-0.180, 0.170, 0.135, 3), (-0.080, 0.205, 0.165, 3), (0.080, 0.205, 0.165, 3), (0.190, 0.170, 0.135, 3)], 206, 334, 0.008, 12)
    for s in (-1, 1):
        w = at(s * 0.036, -0.086, 0.030, *AHEAD)
        p.lathe("bone" if s > 0 else "red", w, [(0, -0.098), (0.013, -0.095), (0.022, -0.083), (0.024, -0.072), (0.024, 0.066), (0.020, 0.081), (0.009, 0.090), (0.009, 0.104), (0, 0.104)], 13)
        hose(p, [(s * 0.036, -0.086, -0.076), (s * 0.034, -0.085, -0.110), (s * 0.022, -0.074, -0.150), (s * 0.012, -0.066, -0.190)], 0.0055)
    for z in (-0.026, 0.078):
        pressed(p, "steel", at(0, -0.086, 0), [(z - 0.009, 0.128, 0.056, 4), (z + 0.009, 0.128, 0.056, 4)], 176, 364, 0.004, 14)
    # The nose: a cast yoke that carries the jaws and the torch, with a rubber lip that has met many walls.
    limb(p, "frame", at(0, -0.036, 0), [(-0.284, 0.104, 0.036, 3), (-0.262, 0.128, 0.050, 3), (-0.205, 0.150, 0.066, 3), (-0.160, 0.140, 0.062, 3)], 0.008, 20)
    p.pipe("rubber", [(-0.098, -0.010, -0.214), (-0.078, -0.008, -0.262), (-0.040, -0.006, -0.284), (0.040, -0.006, -0.284), (0.078, -0.008, -0.262), (0.098, -0.010, -0.214)], 0.0105, 0.035, 11)
    for x in (-0.045, 0.045):
        p.lathe("steel", at(x, -0.006, -0.283, *SIDE[3:]), [(0.0100, -0.006), (0.0128, -0.005), (0.0128, 0.005), (0.0100, 0.006)], 12)
    for s in (-1, 1):
        for v in (-1, 1):
            limb(p, "steel", at(s * JAWS[0], JAWS[1] + v * 0.0205, JAWS[2]), [(0.024, 0.036, 0.0075, 3), (0.0, 0.034, 0.0075, 2.6), (-0.017, 0.020, 0.0075, 2.2)], 0.0025, 11)
    limb(p, "steel", at(0, CHIN[1] + 0.016, CHIN[2]), [(0.026, 0.040, 0.034, 3), (-0.024, 0.036, 0.030, 3)], 0.006, 12)
    # Behind: the winch. A drum of line between two cheeks, a bar over it, and the hook stowed under the fairlead.
    w, wound = at(0, 0.034, 0.206, *SIDE[3:]), [(0.030, -0.052), (0.040, -0.051)]
    for k in range(8):
        y, r = -0.0455 + k * 0.013, 0.0465 + 0.0018 * ((k * 5) % 3 == 1)
        wound += [(r - 0.0015, y - 0.0035), (r, y), (r - 0.0015, y + 0.0035), (0.0415, y + 0.0065)]
    p.lathe("cable", w @ at(0, 0, 0, 0, 0.8, 0.8), wound[:-1] + [(0.030, 0.052)], 18)
    for s in (-1, 1):
        p.lathe("frame", w, [(0, s * 0.052), (0.053, s * 0.052), (0.056, s * 0.056), (0.053, s * 0.064), (0.030, s * 0.065), (0.025, s * 0.069), (0, s * 0.069)], 22)
        limb(p, "frame", at(s * 0.061, 0.004, 0), [(0.130, 0.015, 0.110, 4), (0.215, 0.015, 0.082, 3.4), (0.262, 0.015, 0.046, 3)], 0.004, 12)
        bolts(p, [w @ at(0, s * 0.0645, 0, a * 60) @ at(0.041, 0, 0, 0, 0 if s > 0 else 180) for a in range(6)], 0.0042, 0.0034)
        p.pipe("line", [(s * 0.066, 0.040, 0.158), (s * 0.066, 0.099, 0.172), (s * 0.066, 0.096, 0.244), (s * 0.066, 0.010, 0.270)], 0.0068, 0.03, 9)
        q = at(s * 0.092, 0.000, 0.246, 0, 90)  # a tail lamp in a cup
        p.lathe("frame", q, [(0, -0.02), (0.013, -0.02), (0.0145, 0.004), (0.012, 0.0065), (0.0105, 0.002)], 12)
        p.lathe("lamp", q, [(0.0106, 0.002), (0.006, 0.0050), (0, 0.0058)], 10)
    p.pipe("line", [(-0.066, 0.094, 0.232), (0.066, 0.094, 0.232)], 0.0062, 0.0, 9)
    p.lathe("motor", w, [(0, 0.066), (0.026, 0.066), (0.031, 0.070), (0.031, 0.092), (0.027, 0.097), (0.016, 0.098), (0.014, 0.094), (0, 0.094)], 16)
    limb(p, "steel", at(0, -0.010, 0), [(0.225, 0.122, 0.034, 3), (0.262, 0.096, 0.030, 3), (0.280, 0.062, 0.024, 3)], 0.005, 14)
    p.lathe("bronze", at(0, -0.010, 0.279, 0, 90), [(0.014, 0), (0.014, 0.005), (0.010, 0.007), (0.0065, 0.004)], 11)
    p.pipe("steel", [(0, -0.010, 0.282), (0, -0.012, 0.296), (0, -0.034, 0.298), (0, -0.052, 0.290), (0, -0.054, 0.272), (0, -0.040, 0.268)], 0.0042, 0.011, 7)


# --- the head ------------------------------------------------------------------------------------

def head(p):
    """A squat turret. Its eyes were fitted one at a time, over many years, from whatever fitted the holes."""
    p.lathe("motor", at(), [(0, -0.008), (0.040, -0.008), (0.044, -0.005), (0.044, 0.008), (0.041, 0.012), (0, 0.012)], 20)
    p.lathe("rubber", at(0, 0.014, 0), [(0.036, -0.004), (0.041, -0.001), (0.041, 0.002), (0.036, 0.005)], 18)
    h = at(0, 0.050, -0.006)
    CROWN = [(-0.093, 0.150, 0.066, 3.6, 0, 0.003), (-0.060, 0.156, 0.074, 3, 0, 0.001), (0.0, 0.160, 0.078, 2.8, 0, 0), (0.045, 0.136, 0.068, 2.6, 0, 0), (0.072, 0.098, 0.050, 2.4, 0, 0)]
    limb(p, "shell_dark", h, [(-0.066, 0.122, 0.052, 3.2), (0.0, 0.142, 0.062, 3), (0.050, 0.116, 0.054, 2.8), (0.076, 0.074, 0.036, 2.6)], 0.007, 18)
    pressed(p, "line", h, CROWN, 10, 170, 0.0065, 20)
    pressed(p, "bone", h, [(-0.030, 0.154, 0.074, 3, 0, 0), (0.0, 0.157, 0.075, 2.8), (0.050, 0.128, 0.062, 2.6)], 184, 356, 0.006, 16)
    studs(p, "steel", h, CROWN, [(q, z) for q in (40, 140) for z in (-0.070, 0.040)], 0.0042)
    pressed(p, "motor", h, [(-0.030, 0.1665, 0.0845, 2.85), (0.016, 0.1655, 0.0835, 2.75)], 74, 112, 0.0045, 6)
    # The front: a cast block, square below, and four barrels of different makes standing out by different lengths.
    limb(p, "frame", h, [(-0.080, 0.132, 0.056, 5, 0, -0.004), (-0.036, 0.138, 0.064, 5, 0, -0.004)], 0.004, 24)
    for x, y, r, out in ((0.034, -0.006, 0.0200, 0.026), (-0.0015, 0.0090, 0.0110, 0.013), (0.0000, -0.0175, 0.0088, 0.019), (-0.0195, -0.0205, 0.0062, 0.009)):
        w = h @ at(x, y, -0.079, *AHEAD)
        p.lathe("steel", w, [(r * 1.24, -0.003), (r * 1.22, out * 0.42), (r * 1.10, out * 0.50), (r * 1.10, out * 0.92), (r * 1.02, out), (r * 0.90, out), (r * 0.84, out - 0.006)], 18)
        p.lathe("rubber", w, [(r * 1.11, out * 0.58), (r * 1.20, out * 0.66), (r * 1.20, out * 0.80), (r * 1.11, out * 0.86)], 18)
        p.lathe("wet", w, [(r * 0.89, out - 0.0065), (r * 0.62, out - 0.0035), (r * 0.20, out - 0.0014)], 16)
        p.lathe("lens", w, [(r * 0.20, out - 0.0014), (0, out - 0.0010)], 9)
    for x, y in ((-0.057, 0.0165), (0.060, 0.0165), (-0.057, -0.0245), (0.060, -0.0255)):
        stud(p, h @ at(x, y, -0.0800, 180), 0.0032)
    # One small lamp, caged.
    w = h @ at(-0.0400, 0.0020, -0.079, *AHEAD)
    p.lathe("motor", w, [(0.0140, -0.004), (0.0155, 0.003), (0.0155, 0.010), (0.0137, 0.013), (0.0120, 0.011), (0.0112, 0.004)], 16)
    p.lathe("beam", w, [(0.0114, 0.004), (0.0080, 0.0080), (0, 0.0095)], 12)
    for s in (-1, 1):
        x = -0.0400 + s * 0.0065
        p.pipe("steel", [h @ Vector((x, 0.0215, -0.078)), h @ Vector((x, 0.0195, -0.097)), h @ Vector((x, -0.0155, -0.097)), h @ Vector((x, -0.0175, -0.078))], 0.0018, 0.005, 6)
    grille(p, h @ at(0, 0.0, 0.074), 0.058, 0.030)
    for s in (-1, 1):
        p.lathe("frame", h @ at(s * 0.079, -0.001, -0.004, *SIDE[3:]), [(0.018, s * 0.006), (0.018, -s * 0.005), (0.015, -s * 0.008), (0.006, -s * 0.008), (0, -s * 0.005)], 14)
    hose(p, [(0.052, 0.040, 0.046), (0.064, 0.034, 0.070), (0.050, 0.014, 0.074), (0.028, 0.004, 0.044)], 0.0052)


# --- a leg ---------------------------------------------------------------------------------------

def hip(p):
    """Turns about y in the hull's lugs. The drum in its fork pitches the thigh, which swivels in it on a neck."""
    knuckle(p, at(), 0.034, 0.074)
    limb(p, "frame", at(), [(-0.018, 0.058, 0.062, 3), (-0.036, 0.066, 0.056, 3), (-0.044, 0.070, 0.050, 3)], 0.005, 14)
    knuckle(p, at(0, 0, -HIP, *SIDE[3:]), 0.0325, 0.052)
    for s in (-1, 1):
        limb(p, "frame", at(s * 0.0335, 0, 0), [(-0.030, 0.012, 0.050, 4), (-0.062, 0.013, 0.056, 3), (-HIP - 0.012, 0.013, 0.050, 2.4), (-HIP - 0.026, 0.012, 0.030, 2.2)], 0.004, 13)
        p.lathe("steel", at(s * 0.0395, 0, -HIP, *SIDE[3:]), [(0.0145, 0), (0.0145, -s * 0.0065), (0.0125, -s * 0.0080), (0, -s * 0.0080)], 10)
    p.pipe("rubber", [(0.018, 0.026, -0.022), (0.022, 0.040, -0.042), (0.020, 0.024, -0.066)], 0.0058, 0.015, 8)


LEG = [(-0.052, 0.060, 0.066, 2.8, 0, 0), (-0.095, 0.075, 0.085, 2.8, 0, 0.001), (-0.130, 0.077, 0.087, 2.8, 0, 0.001), (-0.180, 0.070, 0.078, 2.8, 0, 0.001), (-0.242, 0.054, 0.060, 2.8, 0, 0)]


def thigh(p):
    p.lathe("steel", at(0, 0, 0, *AHEAD), [(0.0200, 0.020), (0.0200, 0.036), (0.0255, 0.038), (0.0275, 0.041), (0.0275, 0.048), (0.0240, 0.051), (0.0180, 0.053)], 18)
    limb(p, "shell_dark", at(), [(-0.045, 0.046, 0.050), (-0.110, 0.054, 0.060), (-0.250, 0.042, 0.044)], 0.005, 12)
    pressed(p, "line", at(), LEG, -34, 214, 0.0075, 18)
    pressed(p, "shell_dark", at(), between(LEG, -0.176, -0.196, 0.007, 1), -36, 216, 0.0045, 16)
    studs(p, "steel", at(), LEG, [(q, z) for q in (4, 176) for z in (-0.072, -0.214)], 0.0042)
    # The fork the knee turns in, and the ram's seat below.
    for s in (-1, 1):
        limb(p, "frame", at(s * 0.0315, 0, 0), [(-0.222, 0.011, 0.040, 4), (-0.262, 0.013, 0.050, 3), (-THIGH + 0.006, 0.013, 0.057, 2.4), (-THIGH - 0.016, 0.013, 0.050, 2.2), (-THIGH - 0.029, 0.011, 0.028, 2.2)], 0.004, 14)
        p.lathe("steel", at(s * 0.0375, 0, -THIGH, *SIDE[3:]), [(0.0160, 0), (0.0160, -s * 0.0045), (0.0140, -s * 0.0065), (0.0065, -s * 0.0065), (0.0050, -s * 0.0035), (0, -s * 0.0035)], 12)
    limb(p, "steel", at(0, -0.032, -0.100), [(0.015, 0.030, 0.034, 3), (-0.015, 0.030, 0.034, 3)], 0.005, 11)
    for k in range(3):
        limb(p, "frame", at(0, -0.026, -0.150 - k * 0.022), [(0.006, 0.046, 0.018, 3), (-0.006, 0.046, 0.018, 3)], 0.003, 9)
    hose(p, [(0.019, -0.022, -0.058), (0.026, -0.036, -0.095), (0.026, -0.036, -0.170), (0.018, -0.020, -0.228)], 0.0058, "rubber", 0.024, 8)


CALF = [(-0.036, 0.054, 0.058, 2.8, 0, 0.001), (-0.060, 0.065, 0.069, 2.8, 0, 0.002), (-0.095, 0.071, 0.075, 2.8, 0, 0.002), (-0.140, 0.066, 0.068, 2.8, 0, 0.001), (-0.200, 0.052, 0.054, 2.7, 0, 0)]


def shin(p):
    """What the player sees most: from the inside and above, a hand's breadth off."""
    knuckle(p, at(0, 0, 0, *SIDE[3:]), 0.0300, 0.049, sides=18)
    limb(p, "shell_dark", at(), [(-0.018, 0.038, 0.040), (-0.080, 0.050, 0.052), (-0.208, 0.040, 0.040)], 0.005, 12)
    pressed(p, "bone", at(), CALF, -40, 220, 0.0070, 22)
    pressed(p, "line", at(), between(CALF, -0.150, -0.176, 0.0065, 1), -42, 222, 0.0045, 20)
    studs(p, "steel", at(), CALF, [(q, z) for q in (-26, 206, 90) for z in (-0.060, -0.190)], 0.0036)
    # The inside, open to the works: ribs, a narrow cover with three lamps in it, and the ram's seat.
    for k in range(4):
        limb(p, "frame", at(0, -0.0245, -0.090 - k * 0.0105), [(0.0032, 0.040, 0.012, 3), (-0.0032, 0.040, 0.012, 3)], 0.0016, 8)
    limb(p, "steel", at(0, -0.026, -0.050), [(0.013, 0.026, 0.030, 3), (-0.013, 0.026, 0.030, 3)], 0.004, 11)
    q = at(0, -0.0245, -0.164, 0, 90)
    tile(p, "motor", q, 0.031, 0.052, 0.0070)
    for y in (-0.019, 0.019):
        stud(p, q @ at(0.0085, y, 0.0070), 0.0030)
    tile(p, "shadow", q @ at(-0.0060, 0, 0.0068), 0.0092, 0.034, 0.0010, 3.0, 12)
    for k in range(3):
        tile(p, "lamp", q @ at(-0.0060, (k - 1) * 0.0098, 0.0072), 0.0056, 0.0068, 0.0020, 2.6, 9)
    # The magnet's own feed: two lines in clips down either side, into the collar.
    for s in (-1, 1):
        p.run("bronze" if s > 0 else "cable", curve([(s * 0.017, -0.014, -0.040), (s * 0.0235, -0.0275, -0.070), (s * 0.0235, -0.0265, -0.150), (s * 0.0205, -0.0200, -0.206), (s * 0.0165, -0.0150, -0.232)], 0.022), 0.0040, 8)
        for z in (-0.092, -0.140, -0.194):
            limb(p, "steel", at(s * 0.0225, -0.0265 + (0.0045 if z < -0.18 else 0), z), [(0.0036, 0.0115, 0.0115, 2.6), (-0.0036, 0.0115, 0.0115, 2.6)], 0.0014, 8)
    # A sprung strut under a gaiter: collar, wiper, bright rod, rubber, and the ball that sits in the foot.
    w = at(0, 0, -0.222, *AHEAD)
    p.lathe("frame", w, [(0.0190, -0.020), (0.0240, -0.019), (0.0260, -0.016), (0.0260, 0.004), (0.0238, 0.007), (0.0238, 0.012), (0.0262, 0.0145), (0.0262, 0.0205), (0.0235, 0.0235), (0.0150, 0.0245)], 22)
    bolts(p, [w @ at(0, 0, 0, k * 60 + 30) @ at(0.0200, 0.0236, 0) for k in range(6)], 0.0030, 0.0024)
    p.lathe("steel", at(0, 0, -0.258, *AHEAD), [(0.0150, -0.015), (0.0150, 0.014)], 18)
    p.lathe("bronze", at(0, 0, -0.247, *AHEAD), [(0.0150, -0.002), (0.0178, -0.001), (0.0178, 0.004), (0.0150, 0.006)], 18)
    gaiter = [(0.0150, 0.0), (0.0195, 0.0008), (0.0195, 0.0058)]
    for k in range(6):
        z, r = 0.0070 + k * 0.0098, 0.0232 + 0.0011 * k - 0.0009 * max(0, k - 3) ** 2
        gaiter += [(r - 0.0055, z), (r - 0.0006, z + 0.0034), (r - 0.0006, z + 0.0060)]
    gaiter += [(0.0170, 0.0670), (0.0190, 0.0700), (0.0190, 0.0745), (0.0150, 0.0765)]
    p.lathe("rubber", at(0, 0, -0.268, *AHEAD), gaiter if not p.far else gaiter[::3], 15)
    p.lathe("steel", at(0, 0, -0.2712, *AHEAD), [(0.0194, -0.0022), (0.0210, -0.0014), (0.0210, 0.0014), (0.0194, 0.0022)], 18)
    p.lathe("steel", at(0, 0, -SHIN, *AHEAD), [(0.0135, -0.0180), (0.0175, -0.0125), (0.0205, -0.0060), (0.0213, 0), (0.0200, 0.0075), (0.0150, 0.0150), (0.0075, 0.0200), (0, 0.0213)], 18)


def foot(p):
    """A ring of iron toes round a coil. The toes lie flat, and the coil holds them to anything steel."""
    deck = -SOLE
    # The socket: a cup round the ankle's ball, clamped by a split ring.
    p.lathe("frame", at(), [(0.0218, 0.0035), (0.0262, 0.0040), (0.0284, 0.0010), (0.0290, -0.0080), (0.0290, -0.0200), (0.0265, -0.0250)], 22)
    p.lathe("rubber", at(), [(0.0205, 0.0058), (0.0236, 0.0066), (0.0244, 0.0034)], 18)
    p.lathe("steel", at(0, -0.0125, 0), [(0.0288, -0.0042), (0.0314, -0.0032), (0.0314, 0.0032), (0.0288, 0.0042)], 22)
    limb(p, "steel", at(0.0345, -0.0125, 0), [(0.0085, 0.0105, 0.0090, 3), (-0.0085, 0.0105, 0.0090, 3)], 0.0020, 8)
    # The coil: copper wound between two flanges, a century of heat on it.
    p.lathe("steel", at(0, -0.0275, 0), [(0.0290, -0.0030), (0.0330, -0.0030), (0.0347, -0.0012), (0.0347, 0.0016), (0.0325, 0.0034), (0.0250, 0.0034)], 24)
    coil = [(0.0290, -0.0310)]
    for k in range(4):
        y = -0.0312 - k * 0.0036
        coil += [(0.0300, y), (0.0319, y - 0.0010), (0.0319, y - 0.0026)]
    p.lathe("copper", at(), coil if not p.far else [coil[0], coil[2], coil[-1]], 20)
    p.lathe("frame", at(0, deck, 0), [(0.0290, 0.0190), (0.0395, 0.0185), (0.0420, 0.0155), (0.0420, 0.0060), (0.0390, 0.0030), (0.0270, 0.0030)], 24)
    p.lathe("steel", at(0, deck, 0), [(0.0275, 0.0035), (0.0270, 0.0004), (0.0110, 0.0004), (0.0100, 0.0025), (0, 0.0025)], 18)
    for k in range(6):
        long, t = (0.092, 0.085, 0.074, 0.072, 0.074, 0.085)[k], at(0, deck, 0, -k * 60)
        spread = 25.5 if k in (0, 1, 5) else 24.0

        def rim(r, y, n):
            return [t @ Vector((r * math.sin(math.radians(spread * (2 * j / n - 1))), y, -r * math.cos(math.radians(spread * (2 * j / n - 1))))) for j in range(n + 1)]
        # The iron: a wedge flat to the deck, chamfered above. Then rubber round its end, a painted back, a hinge and a bolt.
        root, end, n = 0.034, long - 0.007, 2 if p.far else 4
        skin(p, "steel", [rim(root, y, n)[::-1] + rim(end, y, n) for y in (0.0006, 0.0085)] + [[a.lerp(t @ Vector((0, 0.0112, -(root + end) / 2)), 0.10) + Vector((0, 0.0025, 0)) for a in rim(root, 0.0085, n)[::-1] + rim(end, 0.0085, n)]])
        profile = [(-0.0100, 0.0002), (0.0010, 0.0), (0.0034, 0.0022), (0.0034, 0.0085), (0.0008, 0.0128), (-0.0060, 0.0138), (-0.0100, 0.0122)]
        profile = profile[::2] if p.far else profile
        skin(p, "rubber", [[q[j] for q in [rim(long + r, y, 2 if p.far else 6) for r, y in profile]] for j in range(3 if p.far else 7)])
        wide = 2 * long * math.sin(math.radians(spread))
        limb(p, "bone" if k == 2 else "line", t, [(-0.0410, 0.0260, 0.0170, 3, 0, 0.0140), (-0.0540, wide * 0.60, 0.0165, 3, 0, 0.0125), (-long + 0.0190, wide * 0.80, 0.0130, 3.6, 0, 0.0115), (-long + 0.0095, wide * 0.83, 0.0090, 4, 0, 0.0100)], 0.0024, 12)
        p.lathe("steel", t @ at(0, 0.0190, -0.0405, *SIDE[3:]), [(0, -0.0145), (0.0052, -0.0140), (0.0052, 0.0140), (0, 0.0145)], 8)
        stud(p, t @ at(0, 0.0186 - (long - 0.07) * 0.03, -long + 0.0270, 0, -90 - 5), 0.0036)


def cylinder(p):
    """The knee's ram: this half hangs under the thigh, 0.12 along -z."""
    p.lathe("motor", at(0, 0, -0.062, *AHEAD), [(0, -0.052), (0.0100, -0.052), (0.0122, -0.049), (0.0122, 0.040), (0.0138, 0.042), (0.0138, 0.052), (0.0115, 0.055), (0.0070, 0.055)], 12)
    p.lathe("steel", at(0, 0, 0, *SIDE[3:]), [(0, -0.0115), (0.0108, -0.0105), (0.0108, 0.0105), (0, 0.0115)], 10)


def rod(p):
    """And this half, bright, is pinned to the shin: 0.125 along -z."""
    p.lathe("steel", at(0, 0, -0.063, *AHEAD), [(0.0064, -0.063), (0.0064, 0.062), (0, 0.062)], 10)
    p.lathe("steel", at(0, 0, 0, *SIDE[3:]), [(0, -0.0105), (0.0105, -0.0095), (0.0105, 0.0095), (0, 0.0105)], 10)


# --- under the chin ------------------------------------------------------------------------------

def jaw(p):
    """The right half of the pincers: a cast arm ending in a worn steel beak. It swings about y; its teeth face -x."""
    p.lathe("motor", at(), [(0, -0.0165), (0.0115, -0.0165), (0.0140, -0.0140), (0.0140, 0.0140), (0.0115, 0.0165), (0, 0.0165)], 13)
    limb(p, "frame", at(), [(-0.006, 0.019, 0.025, 3, 0.002), (-0.030, 0.021, 0.025, 3, 0.012), (-0.056, 0.018, 0.022, 3, 0.012), (-0.072, 0.014, 0.018, 3, 0.007)], 0.003, 12)
    pressed(p, "line", at(), [(-0.016, 0.025, 0.030, 3, 0.007), (-0.032, 0.027, 0.030, 3, 0.012), (-0.050, 0.024, 0.027, 3, 0.012)], -80, 80, 0.0035, 8)
    limb(p, "steel", at(), [(-0.062, 0.015, 0.020, 3, 0.009), (-0.080, 0.014, 0.018, 2.8, 0.002), (-0.098, 0.010, 0.013, 2.6, -0.009), (-0.112, 0.0055, 0.008, 2.4, -0.021)], 0.002, 11, 2)
    for k in range(3):
        limb(p, "steel", at((0.0035, -0.0015, -0.0085)[k], 0, -0.060 - k * 0.0125, 24 + k * 9), [(0.0042, 0.0130, 0.016 - k * 0.002, 3), (-0.0042, 0.0095, 0.012 - k * 0.002, 3)], 0.0012, 8)
    stud(p, at(0.0255, 0, -0.033, 90), 0.0036)


def torch(p):
    """A stub of a cutter: a bottle of a body, cooling rings, a copper tip."""
    p.lathe("motor", at(0, 0, 0, *AHEAD), [(0, -0.026), (0.0105, -0.026), (0.0140, -0.022), (0.0155, -0.012), (0.0155, 0.020), (0.0115, 0.026), (0, 0.026)], 15)
    p.lathe("line", at(0, 0, 0, *AHEAD), [(0.0150, -0.002), (0.0166, -0.001), (0.0166, 0.010), (0.0150, 0.011)], 15)
    rings = [(0.0082, 0.024)]
    for k in range(4):
        rings += [(0.0082, 0.0275 + k * 0.0062), (0.0128, 0.0282 + k * 0.0062), (0.0128, 0.0308 + k * 0.0062), (0.0082, 0.0315 + k * 0.0062)]
    p.lathe("steel", at(0, 0, 0, *AHEAD), rings + [(0.0082, 0.054)], 14)
    p.lathe("bronze", at(0, 0, -0.055, *AHEAD), [(0.0082, -0.003), (0.0108, 0.0), (0.0108, 0.007), (0.0088, 0.012), (0.0074, 0.020)], 14)
    p.lathe("copper", at(0, 0, -0.055, *AHEAD), [(0.0068, 0.0195), (0.0062, 0.027), (0.0050, 0.029), (0.0036, 0.029), (0.0034, 0.022), (0, 0.022)], 12)
    limb(p, "steel", at(0, 0.0155, 0), [(0.012, 0.018, 0.012, 3), (-0.012, 0.018, 0.012, 3)], 0.003, 9)


# --- the dead one --------------------------------------------------------------------------------

def graft(p, draw, where):
    """Whatever draw(p) makes, put down at `where`."""
    whole, p.bm = p.bm, bmesh.new()
    draw(p)
    p.bm.transform(where)
    me = bpy.data.meshes.new("graft")
    p.bm.to_mesh(me)
    p.bm.free()
    p.bm = whole
    p.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def husk():
    """The same droid, a long time dead: on its back, five legs drawn in, the sixth gone at the hip."""
    p = Own("Husk", True)
    lie = at(0, 0, 0, 0, 7, 158)
    graft(p, body, lie)
    graft(p, head, lie @ at(*NECK) @ at(0, 0, 0, 38))
    graft(p, torch, lie @ at(*CHIN))
    for s, open_ in ((1, 34), (-1, 6)):
        graft(p, jaw, lie @ at(s * JAWS[0], *JAWS[1:]) @ Matrix.Diagonal((s, 1, 1, 1)) @ at(yaw=-open_))
    # Swing of the hip from straight out, thigh, knee, ankle: degrees. Dead legs draw in like a spider's.
    pose = {(0, 1): (34, -58, -137, 40), (0, -1): (22, -70, -130, 15), (1, 1): (-4, -62, -141, 30), (1, -1): None, (2, 1): (-34, -68, -124, 35), (2, -1): (-26, -44, -148, 10)}
    for (row, s), bent in pose.items():
        x, y, z = HIPS[row]
        root = lie @ Matrix.Diagonal((s, 1, 1, 1)) @ at(x, y, z)
        if bent is None:
            graft(p, hip, root @ at(yaw=-70))
            graft(p, lambda q: q.pipe("cable", [(0, 0, -0.050), (0.004, 0.010, -0.090), (0.012, -0.012, -0.118)], 0.0050, 0.02, 7), root @ at(yaw=-70))
            graft(p, lambda q: q.pipe("copper", [(0.010, 0, -0.050), (0.018, 0.004, -0.082), (0.030, 0.016, -0.096)], 0.0030, 0.02, 7), root @ at(yaw=-70))
            continue
        swing, a, b, c = bent
        h = root @ at(yaw=-90 + swing)
        t = h @ at(0, 0, -HIP, 0, a)
        k = t @ at(0, 0, -THIGH, 0, b)
        graft(p, hip, h)
        graft(p, thigh, t)
        graft(p, shin, k)
        graft(p, foot, k @ at(0, 0, -SHIN, 0, 90) @ at(0, 0, 0, 0, c))
    v = [q.co for q in p.bm.verts]
    low = [min(q[k] for q in v) for k in range(3)]
    high = [max(q[k] for q in v) for k in range(3)]
    print("husk", [round(b - a, 2) for a, b in zip(low, high)])
    p.bm.transform(Matrix.Translation((-(low[0] + high[0]) / 2, -low[1], -(low[2] + high[2]) / 2)))
    lean(p)


if __name__ == "__main__":
    start(soft=0.008, grid=0.25, near=0.09)
    for name, draw in (("S6_Body", body), ("S6_Head", head), ("S6_Hip", hip), ("S6_Thigh", thigh), ("S6_Shin", shin), ("S6_Foot", foot), ("S6_Cyl", cylinder), ("S6_Rod", rod), ("S6_Jaw", jaw), ("S6_Torch", torch)):
        piece = Own(name)
        draw(piece)
        lean(piece)
    if os.environ.get("NOHUSK") is None:
        husk()
    kept = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        me = ob.evaluated_get(kept).to_mesh()
        print("wrote", ob.name, sum(len(f.vertices) - 2 for f in me.polygons), "of", sum(len(f.vertices) - 2 for f in ob.data.polygons))
    export(sys.argv[sys.argv.index("--") + 1])
