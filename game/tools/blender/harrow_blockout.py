"""TEMPORARY. Three outlines for the outside of the Harrow, in simple shapes, to choose one from. Nothing here goes into the game.

blender --background --factory-startup --python tools/blender/harrow_blockout.py -- <A|B|C> <folder> [view,view]
Game axes, metres, as harrow.py has them: z along her, bow at -450, engines at +z, y up, +x the side with the deck on it. A place in the
hall's own space is 24, 10, -100 less than here (MillYards.SHIP).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

AXIS = (24.2, 3.9)  # x and y of the long fire's own line, and so of the push
SIDE = 45.7  # the plane of her side where the deck is
SUN = Vector((0.74, -0.60, 0.22)).normalized()  # the way the light goes, as in halls/hall.gd


class Block:
    """Everything of one outline, kept in lists till it is done."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def _add(self, v, f, m=0):
        n = len(self.v)
        self.v += [tuple(q) for q in v]
        self.f += [tuple(n + i for i in q) for q in f]
        self.m += [m] * len(f)

    def loft(self, cuts, m=0, caps=True):
        """Outlines [(z, [(x, y), ...])] of as many points each, joined up."""
        n = len(cuts[0][1])
        v = [(x, y, z) for z, ring in cuts for x, y in ring]
        f = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(cuts) - 1) for k in range(n)]
        if caps:
            f += [tuple(range(n)), tuple(range((len(cuts) - 1) * n, len(cuts) * n))]
        self._add(v, f, m)

    def box(self, x0, x1, y0, y1, z0, z1, c=0.0, m=0):
        if c:
            self.loft([(z, chamfered(x0, x1, y0, y1, c)) for z in (z0, z1)], m)
        else:
            self.loft([(z, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) for z in (z0, z1)], m)

    def rod(self, a, b, r, n=4, m=0, r1=None):
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        s = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t = way.cross(s)
        v = [c + (s * math.cos(q) + t * math.sin(q)) * k for c, k in ((a, r), (b, r if r1 is None else r1)) for q in ((i + 0.5) * math.tau / n for i in range(n))]
        self._add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))], m)

    def turned(self, at, way, profile, n=40, m=0):
        """A line of (radius, along) turned about `way`."""
        at, way = Vector(at), Vector(way).normalized()
        s = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t = way.cross(s)
        v = [at + way * h + (s * math.cos(q) + t * math.sin(q)) * max(r, 0.01) for r, h in profile for q in (i * math.tau / n for i in range(n))]
        self._add(v, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(profile) - 1) for i in range(n)], m)

    def ring(self, at, way, r, wide, thick, n=40, m=0):
        w, t = wide / 2, thick / 2
        self.turned(at, way, [(r - t, -w), (r + t, -w), (r + t, w), (r - t, w), (r - t, -w)], n, m)

    def drum(self, at, way, r, long, n=36, m=0):
        """A tank with domed ends and its two straps."""
        h = long / 2
        self.turned(at, way, [(0, -h), (r * 0.5, -h + r * 0.07), (r * 0.8, -h + r * 0.24), (r, -h + r * 0.55), (r, h - r * 0.55), (r * 0.8, h - r * 0.24), (r * 0.5, h - r * 0.07), (0, h)], n, m)
        for k in (-0.26, 0.26):
            self.ring(Vector(at) + Vector(way).normalized() * long * k, way, r + 0.3, 2.2, 1.4, n, m)

    def plate(self, corners, thick, m=0):
        """A flat panel through its corners."""
        c = [Vector(q) for q in corners]
        up = (c[1] - c[0]).cross(c[2] - c[0]).normalized() * thick / 2
        n = len(c)
        self._add([q - up for q in c] + [q + up for q in c], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)

    def truss(self, x0, x1, y0, y1, z0, z1, bays, r=0.9, thin=0.5, tops=None):
        """An open girder along z: four chords, a frame at every bay, and one brace to a face."""
        step = (z1 - z0) / bays
        for x in (x0, x1):
            for y in (y0, y1):
                self.rod((x, y, z0), (x, y, z1), r)
        for k in range(bays + 1):
            z = z0 + k * step
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                self.rod((*a, z), (*b, z), r * 0.75)
            if k < bays:
                q, w = (z, z + step) if k % 2 == 0 else (z + step, z)
                for x in (x0, x1):
                    self.rod((x, y0, q), (x, y1, w), thin)
                for y in (y0, y1):
                    self.rod((x0, y, q), (x1, y, w), thin)

    def done(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x, -z, y) for x, y, z in self.v], [], self.f)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        for k in range(3):
            me.materials.append(GREYS[k])
        for poly, m in zip(me.polygons, self.m):
            poly.material_index = m
        me.validate()
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        return ob


def chamfered(x0, x1, y0, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


# --- what may not move ---------------------------------------------------------------------------

def section(low=-14.0, side=31.0, top=43.5, x0=3.0, lean=9.0):
    """Across the works: a flat side where the deck is, shoulders that slope as the hall's own roof does, and a crown."""
    return [(x0 + 7, low), (SIDE - 7, low), (SIDE, low + 8), (SIDE, side), (SIDE - lean, top), (x0 + lean, top), (x0, side), (x0, low + 8)]


def works(b, z0=-104.0, z1=62.0):
    """Mill Hall 4 under its high roof, and then the garden, lower and plain and once the best part of her; and all that is fixed on their side."""
    b.loft([(z, section()) for z in (z0, 3.0)])
    # Web frames stand out of the shoulders and the crown, and stop short of the side the deck is on.
    for k in range(6):
        z = z0 + 3 + k * 20
        b.loft([(z + s, [(2.2, 14), (2.2, 31.4), (11.6, 44.6), (37.1, 44.6), (45.9, 32.2), (45.9, 30.6), (36.4, 43.0), (12.4, 43.0), (3.4, 30.8), (3.4, 14)]) for s in (-1.1, 1.1)])
    def crew(z, low, top, x0=5.0, x1=SIDE, c=2.5):
        return z, [(x0 + 7, low), (x1 - 7, low), (x1, low + 8), (x1, top - c), (x1 - c * 0.3, top - c * 0.3), (x1 - c * 1.2, top), (x0 + 9, top), (x0, top - 8)]
    b.loft([crew(3, -14, 33.5), crew(52, -14, 33.5), crew(z1, -12, 30.5, 6.5, SIDE - 1.5)])
    b.box(9, 42, 33, 34.2, 26, 48, 0.5)
    outside(b)


def outside(b):
    """What the game has at fixed places along her side."""
    for a, z in ((-92, -19.5), (-11.5, 20)):  # the deck, with the gap the crew cut in it
        b.box(SIDE, 51.8, 9.2, 10.0, a, z)
        k = a + 4
        while k < z:
            b.plate([(SIDE, 9.2, k), (51.0, 9.2, k), (SIDE, 3.4, k)], 0.6)
            k += 8
        for y in (10.6, 11.2):
            b.rod((51.7, y, a), (51.7, y, z), 0.09)
    b.ring((46.3, 14.5, -56), (1, 0, 0), 3.9, 2.6, 1.3)  # the throat
    b.ring((48.2, 14.5, -56), (1, 0, 0), 3.5, 1.2, 0.8)
    b.turned((45.9, 14.5, -56), (1, 0, 0), [(3.2, 0), (0, 0.1)], 32, 1)
    b.rod((SIDE, 20.4, -56), (48.9, 20.4, -56), 1.0, 8)  # the lance over it
    for k in range(3):
        b.ring((49.4 + k * 1.6, 20.4, -56), (1, 0, 0), 1.2, 0.7, 0.5, 20)
    b.ring((46.0, 11.6, -80), (1, 0, 0), 1.9, 0.8, 0.6, 24)  # the port
    b.rod((50.4, 10, -32), (50.4, 11.6, -32), 0.5, 6)  # the reel and its jib
    b.rod((50.5, 11.5, -32), (62.5, 14.2, -32), 0.25, 6)
    b.turned((50.6, 10, -42.6), (0, 1, 0), [(0, 0), (1.3, 0), (1.5, 2.2), (0, 2.6)], 16)  # the cold pot
    b.box(SIDE, 46.6, 9.8, 13.2, 13.6, 17.4)  # the crew's lock
    for k in range(5):  # the garden's windows, clear of the lock's own door under the first of them
        b.box(SIDE - 0.4, SIDE + 0.15, 14.2, 26.6, 10.6 + 10.5 * k, 17.4 + 10.5 * k, 0.8, 2)
        b.box(SIDE - 0.4, SIDE + 0.1, 13.4, 27.4, 9.7 + 10.5 * k, 18.3 + 10.5 * k, 1.2)


def fire_house(b, z1=124.0):
    """Over the long fire and round it, from the garden's last wall to the aft plug; the sleepers lie in the top of it."""
    b.loft([(z, chamfered(9, 40, -11, y, 6)) for z, y in ((61, 26), (100, 24), (110, 17), (z1, 17))])
    b.ring((*AXIS, z1 + 1), (0, 0, 1), 9.5, 5, 4)


def line(b, z0, z1, every=30.0, r=7.0):
    """The rings that lead what leaks from the fire out to the stern."""
    z = z0
    while z <= z1:
        b.ring((*AXIS, z), (0, 0, 1), r, 3.0, 1.7, 28)
        z += every


def bells(b, z, great=17.0):
    """One great bell on the fire's own line, and the two she was built with beside it, long dead."""
    x, y = AXIS
    b.turned((x, y, z), (0, 0, 1), [(6.5, -12), (6.5, 0), (8.5, 8), (12.5, 22), (great, 44), (great - 0.8, 44), (11.6, 22), (7.6, 8), (5.0, 0), (0, -1)], 48)
    for k, t in ((0.45, 1.6), (0.72, 1.4), (0.98, 2.0)):
        b.ring((x, y, z + 44 * k), (0, 0, 1), 6.5 + (great - 6.5) * k ** 1.1 + 0.4, 2.0, t, 40)


def old_bell(b, x, y, z, r):
    b.turned((x, y, z), (0, 0, 1), [(r * 0.34, -r), (r * 0.36, 0), (r * 0.62, r * 0.7), (r * 0.86, r * 1.6), (r, r * 2.4), (r * 0.94, r * 2.4), (r * 0.55, r * 0.7), (0, 0)], 32)


def port(b, z, y=9.0, x=SIDE):
    b.box(x - 0.3, x + 0.2, y - 0.8, y + 0.8, z - 1.3, z + 1.3, 0.3, 2)


# --- what more than one of them has ----------------------------------------------------------------

def roof(b, bins=True):
    """What the mills need over them and under them: a lid each that the drum is drawn by, a trunk of lines, and rounded stores for the grain."""
    for k, z in enumerate((-70, -46, -22)):
        b.loft([(z - 9, chamfered(9, 27 + 3 * k, 42, 47.5, 2)), (z + 9, chamfered(9, 27 + 3 * k, 42, 47.5 + 1.5 * k, 2))])
    for x, y, r in ((33.5, 45.4, 1.5), (30, 45.0, 0.9)):
        b.rod((x, y, -100), (x, y, 0), r, 10)
        b.rod((x, y, 0), (x, 34.6, 7), r, 10)
        b.rod((x, 34.6, 7), (x, 34.6, 50), r, 10)
    if bins:
        for k, z in enumerate((-74, -42, -10)):
            b.turned((22, -13, z), (0, -1, 0), [(13.6, -2), (13.6, 5 + k * 2), (11.5, 9 + k * 2), (6, 12 + k * 2), (0, 12.6 + k * 2)], 32)


def berth(b, z, x=44.0, y=0.0):
    """Where the tender should be: two arms, open, and the collar her hatch goes up to."""
    for s in (-1, 1):
        a, c = z + s * 13, z + s * 10
        b.rod((x - 1, y + 9, a), (x + 13, y + 11, a), 1.1)
        b.rod((x - 1, y - 7, a), (x + 13, y + 11, a), 0.7)
        b.rod((x + 13, y + 11, a), (x + 19, y + 3, a), 1.0)
        b.box(x + 17, x + 20, y - 3, y + 4, a - 2, a + 2, 0.8)
    b.rod((x + 12, y + 10.8, z - 13), (x + 12, y + 10.8, z + 13), 0.6)
    b.ring((x + 1.5, y + 2, z), (1, 0, 0), 2.2, 4, 0.7, 20)


def wheelhouse(b, z=11.0, y=36.5):
    """A long low house behind the hall's roof that carries on out past her side, so that whoever steers can see her throat."""
    b.loft([(z - 8, chamfered(14, 52, y + 1.5, y + 9.5, 2)), (z - 6, chamfered(13, 58, y, y + 11, 2.4)), (z + 6, chamfered(13, 58, y, y + 11, 2.4)), (z + 14, chamfered(15, 40, y, y + 8, 2.4))])
    b.box(18, 38, 32, y + 1, z - 5, z + 8)
    b.rod((56, y + 1, z), (SIDE, 27, z), 0.8)


def mast(b, z, y, high, x=20):
    b.rod((x, y, z), (x, y + high, z), 0.8, 6, 0, 0.35)
    b.rod((x, y + high * 0.6, z - 5), (x, y + high * 0.6, z + 5), 0.3)
    b.turned((x, y + high * 0.42, z), (0.5, 0.5, -0.7), [(0, 0), (3, 0.6), (5, 2), (4.8, 2.1), (0, 0.4)], 20)


def gantry(b, z, x0, x1, y, high, deep=16.0):
    """A crane that runs along her on two rails, over whatever is stowed, and stopped where it was."""
    for x in (x0, x1):
        for q in (z - deep / 2, z + deep / 2):
            b.rod((x, y, q), (x, y + high, z + (q - z) * 0.45), 1.0)
        b.rod((x, y + 1, z - deep / 2 - 3), (x, y + 1, z + deep / 2 + 3), 1.4)
    for q in (-0.225, 0.225):
        b.box(x0 - 5, x1 + 9, y + high - 2, y + high + 2.4, z + deep * q - 1.1, z + deep * q + 1.1)
    b.box(x1 - 12, x1 - 3, y + high - 5, y + high + 4, z - 5, z + 5, 1)


# --- A: the tines --------------------------------------------------------------------------------

def tines(b):
    works(b)
    roof(b)
    fire_house(b)
    # Forward: one long low open hold, a plain side to it, some of its lids on, some stacked, some gone. A barge's own square bow.
    def hold(z, low=-16.0, top=13.0, x0=1.0, x1=45.0):
        return z, [(x0 + 7, low), (x1 - 7, low), (x1, low + 7), (x1, top), (x1 - 2.5, top), (x1 - 2.5, top - 9), (x0 + 2.5, top - 9), (x0 + 2.5, top), (x0, top), (x0, low + 7)]
    b.loft([hold(-450, 3), hold(-438, -5), hold(-408), hold(-103)])
    b.box(1, 45, 2, 16.5, -450, -443, 1.5)
    for x in (9, 37):
        b.box(x - 2.5, x + 2.5, -3, 18.5, -453, -446, 1.2)
    b.box(44, 45.8, 5, 7.4, -440, -108)
    lids = {0: 0, 1: 0, 2: None, 3: 2, 4: None, 5: 0, 6: 0, 7: 0}
    for k in range(8):
        z = -432 + k * 40.4
        b.box(2, 44, 4, 14, z - 1.2, z + 1.2)
        if lids[k] is None:
            b.box(9, 37, 2, 8 + k, z + 5, z + 33, 0)
            continue
        for q in range(1 + lids[k]):
            b.box(2.6, 43.4, 13 + q * 3.6, 16 + q * 3.6, z + 2 + q, z + 38 + q, 1.0)
        for q in (11, 20, 29):
            b.box(2.0, 44.0, 16 + lids[k] * 3.6, 17.2 + lids[k] * 3.6, z + q - 0.8, z + q + 0.8)
    gantry(b, -330, 1, 45, 13, 27)
    berth(b, -152, 45, -4)
    b.loft([(-126, chamfered(8, 38, 3, 13, 1)), (-104, chamfered(8, 38, 3, 38, 6))])
    # The barrel the waste stone is thrown out by, along her keel and down.
    p, q = Vector((12, -20, -60)), Vector((4, -46, -205))
    b.rod(p, q, 3.0, 12)
    for k in range(9):
        b.ring(p.lerp(q, k / 8), q - p, 4.0, 3.4, 1.8, 20)
    for t in (0.3, 0.62):
        c = p.lerp(q, t)
        b.rod(c, (8, -14, c.z + 8), 0.9)
        b.rod(c, (26, -15, c.z), 0.9)
    # Aft: an open girder round the line the fire leaks out by, and nothing else.
    b.truss(10.5, 37.9, -10, 18, 124, 390, 14, 1.4, 0.6)
    line(b, 143, 372, 38)
    b.box(8, 40, -12, 20, 388, 402, 5)
    bells(b, 404)
    old_bell(b, 5.5, 18, 402, 8)
    old_bell(b, 41.5, -7, 402, 6.5)
    # Six drums of ice on her back, in the shade of a long awning, that has torn away over the last of them.
    for k in range(3):
        for x in (10.6, 37.8):
            z = 164 + k * 70
            b.drum((x, 32.6, z), (0, 0, 1), 12.7, 62)
        for q in (-31, 31):
            for x in (24.2,):
                b.rod((x, 18, z + q), (x, 49.6, z + q), 0.8)
            b.rod((-6, 49.4, z + q), (54, 49.4, z + q), 0.6)
    b.plate([(-6, 50, 128), (54, 50, 128), (54, 50, 262), (31, 50, 270), (26, 50, 300), (22, 50, 338), (-6, 50, 338)], 0.4)
    # Her heat goes off below, from one row of blades, always in her shade: one gone, one broken short, one hung since from another ship.
    b.box(20.5, 28, -17, -10, 126, 392)
    for k in range(10):
        z, long, wide, rake = 131 + k * 26, 108 - 3.4 * k, 19.5, 0.22
        if k == 7:
            b.rod((24.2, -14, z + 3), (24.2, -36, z + 7), 1.3)
            continue
        if k == 4:
            b.plate([(24.2, -17, z), (24.2, -17, z + wide), (24.2, -52, z + wide + 5), (24.2, -44, z + 14), (24.2, -58, z + 9), (24.2, -47, z + 6)], 1.4)
            b.rod((24.2, -12, z + 2), (24.2, -71, z + 14), 1.3)
            continue
        if k == 8:
            long, wide, rake = 62, 23, 0.02
        blade(b, z, long, wide, rake)
    wheelhouse(b)
    mast(b, -8, 44, 34, 34)
    for z in (171, 263):
        b.box(33, 39, -5, 4, z - 5, z + 5, 1)
        port(b, z, 0, 39)


def blade(b, z, long, wide, rake, y=-17.0, x=24.2):
    """One of them: a pipe down its leading edge, a panel cut off square, and ribs across it."""
    s, slim = long * rake, 0.72
    b.plate([(x, y, z), (x, y, z + wide), (x, y - long, z + wide * slim + s), (x, y - long, z + s)], 1.2)
    b.rod((x, y + 5, z), (x, y - long - 2, z + s), 1.4, 6)
    for t in (0.0, 0.25, 0.5, 0.75, 0.99):
        w = wide * (1 - (1 - slim) * t)
        b.rod((x, y - long * t, z + s * t), (x, y - long * t, z + s * t + w), 0.95)


# --- B: the long barrel ----------------------------------------------------------------------------

def boom(b):
    works(b)
    roof(b, False)
    fire_house(b, 124)

    def trough(z, low, top, x0=0.0, x1=45.0):
        return z, [(x0 + 10, low), (x1 - 10, low), (x1, low + 12), (x1, top), (x1 - 2, top), (x1 - 2, top - 6), (x0 + 2, top - 6), (x0 + 2, top), (x0, top), (x0, low + 12)]
    # One low trough of a hull from end to end, that everything else is stood in.
    b.loft([(-128, chamfered(6, 40, 2, 10, 2)), (-103, chamfered(6, 40, 2, 38, 7))])
    b.loft([trough(-436, -2, 12), trough(-396, -18, 6), trough(-104, -18, 6)])
    b.loft([trough(-106, -18, 4), trough(376, -18, 4)])
    b.box(7, 41, -18, 6, 372, 400, 7)
    for k, (z, long, y) in enumerate(((-392, 34, 15), (-350, 34, 17), (-308, 34, 12), (-236, 34, 18), (-198, 34, 16), (-162, 30, 17))):
        b.loft([(z, chamfered(4, 41, -2, y - 4, 5)), (z + 6, chamfered(4, 41, -2, y, 8)), (z + long - 5, chamfered(4, 41, -2, y - 1, 8)), (z + long, chamfered(4, 41, -2, y - 5, 5))])
    berth(b, -254, 45, -8)
    for k in range(4):
        b.drum((22.5, 6, 162 + 63 * k), (0, 0, 1), 15.2, 60)
    bells(b, 400)
    old_bell(b, 6, -8, 400, 7)
    old_bell(b, 41, 12, 400, 7)
    # Her heat goes off from the lids over those drums: hinged on the sunny side and propped up, black beneath, no two at one angle.
    for k in range(9):
        z, turn = 128 + 27 * k, (56, 54, 57, 55, None, 56, 53, 30, 57)[k]
        for q in (0, 26):
            b.rod((-1, 5, z + q), (44, 5, z + q), 0.9)
        if turn is None:
            continue
        c, w = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        b.plate([(-1, 5, z + 0.4), (-1 + 60 * c, 5 + 60 * w, z + 0.4), (-1 + 60 * c, 5 + 60 * w, z + 26), (-1, 5, z + 26)], 1.4)
        for q in (1, 13, 25.4):
            b.rod((-1, 5, z + q), (-1 + 61 * c, 5 + 61 * w, z + q), 1.0)
        for q in (3, 23):
            b.rod((44, 5, z + q), (-1 + 44 * c, 5 + 44 * w, z + q), 0.7)
    # The arm the waste stone goes out along, hung from a pair of legs: turned up and away from whatever she is cutting, and its weight behind.
    foot, tip = Vector((20, 57, -84)), Vector((-40, 128, -404))
    way = (tip - foot).normalized()
    back = foot - way * 62
    lift = (Vector((0, 1, 0)) - way * way.y).normalized()
    across = way.cross(lift)
    n, long = 24, (tip - back).length
    deep = lambda u: 5.0 + 5.0 * math.sin(min(1.0, u * 1.25 + 0.12) * math.pi)
    for k in range(n):
        u, v = k / n, (k + 1) / n
        p, q, d, e = back + way * long * u, back + way * long * v, deep(u), deep(v)
        for a in (-1, 1):
            b.rod(p + across * a * 5, q + across * a * 5, 1.3)
            b.rod(p + across * a * 5, (p + q) / 2 + lift * (d + e) / 2, 0.55)
            b.rod(q + across * a * 5, (p + q) / 2 + lift * (d + e) / 2, 0.55)
        if k < n - 1:
            b.rod((p + q) / 2 + lift * (d + e) / 2, q + way * long / n / 2 + lift * (e + deep(v + 1 / n)) / 2, 1.1)
        b.rod(p + across * -5, p + across * 5, 0.8)
    b.rod(back + lift * 1.2, tip + lift * 1.2, 2.2, 8)
    b.rod(tip - way * 4, tip + way * 16 - lift * 15, 4.2, 8, 0, 3.0)
    b.box(back.x - 11, back.x + 11, back.y - 8, back.y + 7, back.z - 9, back.z + 9, 2.5)
    b.turned((22, 43, -80), (0, 1, 0), [(17, 0), (17, 5), (13, 7), (0, 7)], 40)
    peak = Vector((20, 122, -72))
    for x in (5, 39):
        b.rod((x, 44, -86), peak + Vector((0.12 * (x - 20), 0, 0)), 2.6)
        b.rod((x, 44, -44), peak + Vector((0.12 * (x - 20), 0, 0)), 1.5)
    for y in (76, 100):
        f = (y - 44) / 78
        b.rod((5 + 13 * f, y, -86 + 14 * f), (39 - 17 * f, y, -86 + 14 * f), 1.2)
    b.box(14, 26, 118, 125, -78, -66, 2)
    for u in (0.46, 0.72, 0.97):
        for a in (-3, 3):
            b.rod(peak + Vector((a, 0, 0)), back + way * long * u + lift * deep(u) + across * a, 0.45)
    for a in (-6, 6):
        b.rod(peak, back + across * a, 0.7)
    wheelhouse(b)
    port(b, 171, -4, 45.2)
    port(b, 263, -4, 45.2)


# --- C: the sail ---------------------------------------------------------------------------------

def sail(b):
    works(b)
    roof(b, False)
    fire_house(b)
    # Forward: the older halls, one long back that comes down to her bow, taken apart from the far end for its plate: whole, then holed, then
    # frames alone, with what is still to be fetched lashed in the bottom of them.
    many, z0, z1, low, x0, x1 = 25, -424.0, -104.0, -14.0, 4.0, 44.0
    w = (z1 - z0) / many
    top = lambda q: 16 + 20 * max(0.0, (q - z0) / (z1 - z0)) ** 1.25
    keep = lambda k: k >= 19
    for k in range(many + 1):
        z = z0 + k * w
        t, thick = top(z), 1.5 if k % 5 else 2.3
        for x in (x0, x1):
            b.box(x - thick, x + thick, low, t, z - 1.0, z + 1.0)
        for y in (low, t):
            b.box(x0, x1, y - thick, y + thick, z - 1.0, z + 1.0)
        for x, a in ((x0, 1), (x1, -1)):
            b.plate([(x, t - 9, z), (x, t, z), (x + a * 9, t, z)], 1.4)
        if k % 5 == 0 and k < 19:
            b.plate([(x0, low, z), (x1, low, z), (x1, low + 12, z), (x0, low + 12, z)], 1.0)
    for k in range(many):
        a, c = z0 + k * w, z0 + (k + 1) * w
        p, q = top(a), top(c)
        for x in (x0, x1):
            b.rod((x, p, a), (x, q, c), 1.5)
            b.rod((x, 4, a), (x, 4, c), 1.1)
        for x in (15, 33):
            b.rod((x, p, a), (x, q, c), 0.9)
        if keep(k):
            b.loft([(a, [(x0, low), (x1, low), (x1, p), (x0, p)]), (c, [(x0, low), (x1, low), (x1, q), (x0, q)])])
        if k in (11, 12, 14, 15, 17, 18):  # plate still on her deck side above, and on her back
            b.plate([(x1, 4, a), (x1, 4, c), (x1, q, c), (x1, p, a)], 0.8)
        if k in (13, 14, 16, 17, 18):
            b.plate([(x0, p, a), (x1, p, a), (x1, q, c), (x0, q, c)], 0.8)
        if k in (17, 18):
            b.plate([(x0, low, a), (x0, low, c), (x0, q, c), (x0, p, a)], 0.8)
        if k in (4, 5, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18):
            b.plate([(x1, low, a), (x1, low, c), (x1, 4, c), (x1, 4, a)], 0.8)
        if k in (1, 2, 5, 6, 9, 12, 13):
            b.box(12, 36, low, low + 5 + (k * 7) % 5, a + 1.5, c - 1.5)
    b.box(x0, x1, low - 2, low + 0.5, z0, z1)
    b.loft([(-450, chamfered(10, 38, -6, 9, 2)), (-444, chamfered(5, 43, -10, 14, 2)), (-424, chamfered(3, 45, -16, 17.5, 2))])
    berth(b, -146, 45, 2)
    # Aft: a long thin spine, far more nothing than ship.
    b.truss(16.4, 32, -4, 11.8, 124, 384, 20, 1.0, 0.45)
    line(b, 150, 380, 39, 5.6)
    b.loft([(382, chamfered(12, 36, -8, 16, 4)), (390, chamfered(4, 44, -14, 22, 7)), (404, chamfered(4, 44, -14, 22, 7))])
    bells(b, 406, 18)
    old_bell(b, 5, 20, 404, 8)
    old_bell(b, 42, -12, 404, 6.5)
    # Her drums hang under it.
    for k in range(3):
        for x in (10.8, 37.8):
            b.drum((x, -18.5, 168 + 70 * k), (0, 0, 1), 12.7, 62)
    # One sail for all her heat, stood along the spine: tall black leaves side by side on their pipes, peaked forward, and gaps where some were.
    x, n, z0, wide = 14.0, 15, 130, 16.4
    gone, short = {4, 9, 13}, {5: 0.55, 10: 0.7}
    foot = 21.0
    top = lambda q: 118 - 62 * ((q - 130) / 246) ** 1.25
    for i in range(n):
        q0, q1 = z0 + i * wide, z0 + (i + 1) * wide
        t0, t1 = top(q0), top(q1)
        if i in short:
            t0 = t1 = foot + (t1 - foot) * short[i]
        if i not in gone:
            b.plate([(x, foot, q0 + 0.9), (x, t0, q0 + 0.9), (x, t1, q1 - 0.9), (x, foot, q1 - 0.9)], 1.0)
    for i in range(n + 1):
        q = z0 + i * wide
        b.rod((x, 5, q), (x, top(q) + 2.5, q), 0.9, 6)
        if i % 3 == 0:
            b.rod((x + 1, foot + (top(q) - foot) * 0.62, q), (31.8, 11.8, q), 0.6)
    b.rod((x, foot - 2, z0), (x, foot - 2, z0 + n * wide), 1.5, 8)
    for f in (0.36, 0.7):
        for i in range(n):
            q0, q1 = z0 + i * wide, z0 + (i + 1) * wide
            b.rod((x, foot + (top(q0) - foot) * f, q0), (x, foot + (top(q1) - foot) * f, q1), 0.7)
    wheelhouse(b)
    for z in (171, 263):
        b.box(29, 34, 0, 8, z - 5, z + 5, 1)
        port(b, z, 4, 34)


# --- pictures ------------------------------------------------------------------------------------

def to_b(v):
    return Vector((v[0], -v[2], v[1]))


def grey(name, shade, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.get("Principled BSDF")
    n.inputs["Base Color"].default_value = (shade, shade, shade, 1)
    n.inputs["Roughness"].default_value = 0.75
    if glow:
        n.inputs["Emission Color"].default_value = (*glow, 1)
        n.inputs["Emission Strength"].default_value = 3.0
    return m


VIEWS = {  # eye, looks at, upright field of view (0: flat), the way the light goes, how strong, how light the shade is, how light the sky, size
    "side": ((900, 10, 0), (0, 10, 0), 0, None, 0, 1.0, 1.0, (2400, 860)),
    "bow": ((420, 170, -660), (22, -5, -110), 28, (-0.42, -0.72, 0.55), 6.0, 0.10, 0.035, (1800, 900)),
    "home": ((250, 23.6, -76.5), (34, 10, -30), 72, tuple(SUN), 9.0, 0.10, 0.055, (1600, 900)),
    "yards": ((494, 50, -56), (24, 10, -20), 72, tuple(SUN), 9.0, 0.10, 0.055, (1600, 900)),
    "far": ((-430, 230, 700), (24, -8, 95), 29, tuple(SUN), 5.0, 0.10, 0.035, (1800, 900)),
}


def heaven(shade, sky):
    """What lights her a little from all round, and what is seen behind her, which are not the same."""
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("w")
    s.world, w.use_nodes = w, True
    t = w.node_tree
    t.nodes.clear()
    out, mix, path = t.nodes.new("ShaderNodeOutputWorld"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeLightPath")
    t.links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    for k, v in ((1, shade), (2, sky)):
        g = t.nodes.new("ShaderNodeBackground")
        g.inputs[0].default_value = (0.8, 0.88, 1.0, 1) if v < 1 else (1, 1, 1, 1)
        g.inputs[1].default_value = v
        t.links.new(g.outputs[0], mix.inputs[k])
    t.links.new(mix.outputs[0], out.inputs[0])


def picture(name, out):
    eye, to, fov, sun, strong, shade, sky, size = VIEWS[name]
    s = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o)
    cam = bpy.data.cameras.new("eye")
    o = bpy.data.objects.new("eye", cam)
    s.collection.objects.link(o)
    s.camera = o
    o.location = to_b(eye)
    o.rotation_euler = (to_b(to) - to_b(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.clip_end = 5000
    if fov:
        cam.sensor_fit, cam.angle_y = "VERTICAL", math.radians(fov)
    else:
        cam.type, cam.ortho_scale = "ORTHO", 960
    s.render.resolution_x, s.render.resolution_y = size
    heaven(shade, sky)
    ob = bpy.data.objects["ship"]
    for k in range(3):
        ob.material_slots[k].material = BLACK if not sun else GREYS[k]
    if sun:
        l = bpy.data.lights.new("sun", "SUN")
        l.energy, l.angle = strong, 0.004
        q = bpy.data.objects.new("sun", l)
        s.collection.objects.link(q)
        q.rotation_euler = to_b(sun).to_track_quat("-Z", "Y").to_euler()
    s.view_settings.view_transform = "Standard" if not sun else "AgX"
    s.render.film_transparent = False
    s.render.filepath = str(Path(out).resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    which, folder, *rest = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GREYS = [grey("hull", 0.30), grey("dark", 0.03), grey("lit", 0.5, (1.0, 0.72, 0.42))]
    BLACK = grey("black", 0.0)
    BLACK.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    b = Block()
    {"A": tines, "B": boom, "C": sail}[which](b)
    b.done("ship")
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 96, True, 3
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "OPTIX"
        p.get_devices()
        for d in p.devices:
            d.use = d.type == "OPTIX"
        s.cycles.device = "GPU"
    except Exception as e:
        print("no gpu", e)
    for name in (rest[0].split(",") if rest else VIEWS):
        picture(name, f"{folder}/{which}-{name}.png")
    # Nothing may stand in the way of the tender's line, of the lance as it turns, or further out than the rocks and the Kettle allow.
    line_of = [Vector((50.35, 11.02, 19)).lerp(Vector((120.5, 147.3, 66.3)), u / 60) for u in range(3, 61)]
    seat = Vector((48.9, 20.4, -56))
    near = min((q - Vector(v)).length for q in line_of for v in b.v)
    lance = [v for v in b.v if v[0] > 53 and abs(math.atan2(v[2] - seat.z, v[0] - seat.x)) < 1.35 and -0.45 < math.atan2(v[1] - seat.y, math.hypot(v[0] - seat.x, v[2] - seat.z)) < 0.40]
    lo, hi = [min(v[k] for v in b.v) for k in range(3)], [max(v[k] for v in b.v) for k in range(3)]
    print("File from", lo, "to", hi, "nearest to the tender's line", round(near, 1), "in the lance's way", len(lance), lance[:3])
    print("tris", sum(len(f) - 2 for f in b.f))
