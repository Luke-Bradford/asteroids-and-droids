"""The commons: where the crew lived. Smooth, pale and quiet, and a century out of care.

blender --background --factory-startup --python tools/blender/commons.py -- <out.glb>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector  # noqa: E402
from shapes import Piece, aim, at, export, start  # noqa: E402

BAY, WIDE, HIGH = 5.0, 14.0, 15.0
rnd = random.Random(11)


def curve(t, d=0.0):
    """The vault, t from 0 at the right-hand floor to 1 at the left, d metres in from the skin."""
    a = math.pi * t
    c, s = math.cos(a), math.sin(a)
    e = 0.62
    return ((WIDE - d) * math.copysign(abs(c) ** e, c), (HIGH - d) * abs(s) ** e)


def rib():
    """A structural rib in one clean sweep, with a line of light let into each flank."""
    p = Piece("Rib")
    n = 56
    out = [curve(k / n) for k in range(n + 1)]
    for a in range(0, n, 8):  # in lengths, so each joint shows as a fine seam
        ks = range(a, a + 9)
        p.slab("ceramic", at(), [out[k] for k in ks] + [curve(k / n, 0.95) for k in reversed(ks)], 0.62, 0.05)
    for k in range(n):
        a, b = Vector((*curve(k / n, 0.62), 0)), Vector((*curve((k + 1) / n, 0.62), 0))
        if k < 3 or k >= n - 3:
            continue
        for s in (-1, 1):
            p.box("strip", aim(a + Vector((0, 0, s * 0.315)), b + Vector((0, 0, s * 0.315))), (0.07, (b - a).length + 0.01, 0.012), 0)
        c, e = Vector((*curve(k / n, 0.96), 0)), Vector((*curve((k + 1) / n, 0.96), 0))
        p.box("bronze", aim(c, e), (0.02, (e - c).length + 0.01, 0.16), 0)
    for s in (-1, 1):
        p.box("bronze", at(s * 13.5, 0.09, 0), (1.3, 0.18, 0.8), 0.03)
    return p.done()


def shell(name, window):
    """The skin between two ribs: broad panels with shadow gaps, or glass from knee to crown."""
    p = Piece(name)
    n, seams = 48, (0, 7, 14, 20, 28, 34, 41, 48)
    for a, b in zip(seams, seams[1:]):
        glass = window and a in (34, 41)  # the left-hand side, floor to shoulder
        half = BAY / 2 - 0.33
        if glass:
            for k in range(a, b):
                q0, q1 = Vector((*curve(k / n, 0.12), 0)), Vector((*curve((k + 1) / n, 0.12), 0))
                if q1.y < 0.9:
                    p.box("ceramic", aim(q0, q1), (0.3, (q1 - q0).length + 0.02, half * 2), 0.0)
                    continue
                p.box("glass", aim(q0, q1), (0.03, (q1 - q0).length, half * 2), 0)
            q0, q1 = Vector((*curve(a / n, 0.2), 0)), Vector((*curve((a + 0.4) / n, 0.2), 0))
            p.box("bronze", aim(q0, q1), (0.34, 0.22, half * 2), 0.03)
            continue
        slot = p._slot("ceramic")
        # A panel: a curved sheet with a soft raised field, its edges turned back.
        for x0, x1 in ((-half, -0.03), (0.03, half)) if a not in (20,) else ((-half, half),):
            rows = []
            for k in range(a, b + 1):
                t = k + (0.10 if k == a else (-0.10 if k == b else 0))
                prof = [(x0, 0.02), (x0 + 0.05, 0.12), (x1 - 0.05, 0.12), (x1, 0.02)]
                edge = k in (a, b)
                rows.append([p.bm.verts.new(Vector((*curve(t / n, d if not edge else 0.02), x))) for x, d in prof])
            for r0, r1 in zip(rows, rows[1:]):
                for i in range(3):
                    f = p.bm.faces.new([r0[i], r0[i + 1], r1[i + 1], r1[i]])
                    f.material_index, f.smooth = slot, True
                    p.inward.append((f, Vector((0, 5, 0))))
        for k in range(a, b):
            q0, q1 = Vector((*curve(k / n, -0.12), 0)), Vector((*curve((k + 1) / n, -0.12), 0))
            p.box("shadow", aim(q0, q1), (0.1, (q1 - q0).length + 0.05, BAY), 0)
    return p.done()


def floor():
    p = Piece("Floor")
    p.box("shadow", at(0, -0.3, 0), (28, 0.2, BAY), 0)
    for ix in range(-6, 6):
        for iz in (-1, 1):
            p.box("stone", at(ix * 2.2 + 1.1, -0.05, iz * BAY / 4), (2.185, 0.1, BAY / 2 - 0.015), 0.006, "stone")
    for s in (-1, 1):
        p.box("strip", at(s * 9.0, 0.002, 0), (0.05, 0.012, BAY - 0.02), 0)
        p.box("bronze", at(s * 9.0, 0.0, 0), (0.16, 0.012, BAY), 0)
    return p.done()


def balcony():
    """Five metres of gallery: a deep curved edge, a glass balustrade, light washing down."""
    p = Piece("Balcony")
    edge = [(0, 0), (3.2, 0), (3.42, -0.10), (3.46, -0.30), (3.30, -0.52), (2.7, -0.66), (0, -0.80)]
    p.slab("ceramic", at(), edge, BAY - 0.02, 0.03)
    p.box("stone", at(1.6, 0.01, 0), (3.1, 0.02, BAY - 0.03), 0.004, "stone")
    p.box("strip", at(2.85, -0.645, 0, 0, 0, 13), (0.10, 0.02, BAY - 0.1), 0)
    p.box("bronze", at(3.30, 0.05, 0), (0.10, 0.12, BAY), 0.012)
    for z in (-1.25, 1.25):
        p.box("glass", at(3.32, 0.60, z), (0.02, 1.0, BAY / 2 - 0.05), 0)
    p.box("bronze", at(3.32, 1.10, 0), (0.07, 0.04, BAY), 0.012)
    return p.done()


def halo():
    """The light the whole room was built round: two great rings hung in the vault."""
    p = Piece("Halo")
    for r, y, tilt in ((4.6, 0.0, 5), (3.1, -1.3, -7)):
        w = at(0, y, 0, 0, tilt, tilt * 0.6)
        p.lathe("ceramic", w, [(r - 0.16, 0.10), (r + 0.16, 0.10), (r + 0.22, 0.0), (r + 0.16, -0.10), (r - 0.16, -0.10), (r - 0.22, 0.0), (r - 0.16, 0.10)], 96)
        p.lathe("strip", w, [(r - 0.10, -0.112), (r + 0.10, -0.112)], 96)
        p.lathe("strip", w, [(r - 0.228, 0.02), (r - 0.228, -0.02)], 96)
        for a in range(3):
            q = w @ at(0, 0, 0, a * 120 + tilt * 6) @ Vector((r, 0.1, 0))
            p.tube("steel", q, (q.x * 0.5, 4.6, q.z * 0.5), 0.012, 6)
    return p.done()


def tree():
    """The garden: a round bed with a seat about it, and the tree they kept, long dead."""
    p = Piece("Garden")
    p.lathe("ceramic", at(), [(2.9, 0.0), (3.0, 0.10), (3.05, 0.40), (3.6, 0.44), (3.66, 0.50), (3.6, 0.56), (2.85, 0.58), (2.75, 0.52), (2.7, 0.30)], 72)
    p.lathe("strip", at(), [(3.12, 0.415), (3.40, 0.425)], 72)
    p.lathe("bronze", at(), [(2.95, 0.03), (3.12, 0.03), (3.12, 0.0)], 72)
    p.lathe("soil", at(), [(2.76, 0.40), (1.8, 0.47), (0.7, 0.58), (0, 0.62)], 40)

    def grow(q, way, r, long, deep):
        pts, w = [q], Vector(way).normalized()
        for k in range(4):
            w = (w + Vector((rnd.uniform(-0.30, 0.30), rnd.uniform(-0.05, 0.22), rnd.uniform(-0.30, 0.30)))).normalized()
            pts.append(pts[-1] + w * long / 4)
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            r0, r1 = r * (1 - k * 0.12), r * (1 - (k + 1) * 0.12)
            h = (b - a).length
            p.lathe("bark", aim(a, b), [(r0, -h / 2 - r0 * 0.2), (r1, h / 2 + r1 * 0.2)], max(5, int(12 - deep * 2)))
        if deep >= 5:
            return
        for k in range(3 if deep < 3 else 2):
            t = pts[-1] if k == 0 else pts[rnd.choice((2, 3))]
            grow(t, w + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.1, 0.45), rnd.uniform(-0.9, 0.9))), r * rnd.uniform(0.48, 0.62), long * rnd.uniform(0.62, 0.80), deep + 1)

    grow(Vector((0, 0.5, 0)), (0.12, 1, 0.05), 0.26, 2.5, 0)
    for k in range(9):
        a = k * 0.7
        p.pipe("bark", [(0.1 * math.cos(a), 0.9, 0.1 * math.sin(a)), (0.45 * math.cos(a), 0.66, 0.45 * math.sin(a)), (rnd.uniform(0.9, 1.5) * math.cos(a + 0.2), 0.48, 1.2 * math.sin(a + 0.2))], 0.055, 0.2, 7)
    return p.done()


def litter():
    """Leaves gone to paper, over the bed and the floor about it."""
    p = Piece("Litter")
    slot = p._slot("bark")
    for k in range(700):
        a, r = rnd.uniform(0, math.tau), 1.0 + abs(rnd.gauss(0, 2.6))
        y = 0.60 - 0.05 * r if r < 2.7 else 0.012
        if 2.7 < r < 3.7:
            y = 0.59
        w = at(r * math.cos(a), y + rnd.uniform(0, 0.02), r * math.sin(a), rnd.uniform(0, 360), rnd.uniform(-14, 14), rnd.uniform(-14, 14))
        v = [p.bm.verts.new(w @ Vector(q)) for q in ((-0.05, 0, 0), (0, 0.008, 0.022), (0.055, 0, 0), (0, 0.008, -0.022))]
        f = p.bm.faces.new(v)
        f.material_index = slot
    return p.done()


def leaf(p, w, slot, size):
    v = [p.bm.verts.new(w @ (Vector(q) * size)) for q in ((0, 0, 0), (0.05, 0.012, 0.035), (0.13, 0, 0), (0.05, 0.012, -0.035))]
    p.bm.faces.new(v).material_index = slot


def creeper():
    """What the garden did when nobody cut it back: out over the floor, as far as the water went."""
    p = Piece("Creeper")
    slot = p._slot("leaf")
    for k in range(34):
        a = rnd.uniform(0, math.tau)
        q, turn = Vector((3.0 * math.cos(a), 0.56, 3.0 * math.sin(a))), a
        line = [q, Vector((3.75 * math.cos(a), 0.5, 3.75 * math.sin(a))), Vector((3.9 * math.cos(a), 0.03, 3.9 * math.sin(a)))]
        for _ in range(rnd.randint(6, 24)):
            turn += rnd.uniform(-0.5, 0.5)
            line.append(line[-1] + Vector((math.cos(turn), 0, math.sin(turn))) * 0.32 + Vector((0, rnd.uniform(-0.01, 0.012), 0)))
            line[-1].y = max(0.015, line[-1].y)
        p.pipe("bark", line, rnd.uniform(0.008, 0.022), 0.08, 5)
        for q in line[2:]:
            for _ in range(rnd.randint(1, 5)):
                leaf(p, at(q.x + rnd.uniform(-0.12, 0.12), q.y + rnd.uniform(0.0, 0.07), q.z + rnd.uniform(-0.12, 0.12), rnd.uniform(0, 360), rnd.uniform(-30, 30), rnd.uniform(-10, 40)), slot, rnd.uniform(0.7, 1.7))
    p.done()
    for n in range(2):
        p = Piece(f"Trail{n}")  # five metres of it, hanging over the gallery's edge
        slot = p._slot("leaf")
        for k in range(30):
            z, d = rnd.uniform(-2.4, 2.4), abs(rnd.gauss(0, 1.3)) + 0.3
            line = [Vector((2.4, 0.06, z + rnd.uniform(-0.4, 0.4))), Vector((3.44, 0.10, z)), Vector((3.52, -0.3, z))]
            while line[-1].y > -d:
                line.append(line[-1] + Vector((rnd.uniform(-0.03, 0.03), -0.22, rnd.uniform(-0.05, 0.05))))
            p.pipe("bark", line, rnd.uniform(0.005, 0.012), 0.06, 5)
            for q in line:
                for _ in range(rnd.randint(1, 4)):
                    leaf(p, at(q.x + rnd.uniform(-0.05, 0.08), q.y + rnd.uniform(-0.1, 0.1), q.z + rnd.uniform(-0.1, 0.1), rnd.uniform(0, 360), rnd.uniform(-60, 30), rnd.uniform(-70, 0)), slot, rnd.uniform(0.6, 1.4))
        p.done()


def seat():
    """A long couch poured in one piece, its cushions gone thin."""
    p = Piece("Couch")
    p.slab("ceramic", at(), [(-0.5, 0.10), (0.42, 0.10), (0.52, 0.22), (0.50, 0.36), (-0.22, 0.34), (-0.44, 0.86), (-0.56, 0.90), (-0.62, 0.80), (-0.60, 0.20)], 3.4, 0.045)
    p.box("bronze", at(-0.05, 0.05, 0), (0.8, 0.1, 3.0), 0.01)
    for k in range(3):
        z = -1.1 + k * 1.1
        p.box("cloth", at(0.13, 0.42, z, rnd.uniform(-2, 2)), (0.68, 0.14, 1.04), 0.05, "cloth")
        p.box("cloth", at(-0.30, 0.66, z, 0, 0, 24), (0.13, 0.46, 1.04), 0.05, "cloth")
    p.done()
    p = Piece("Table")
    p.lathe("ceramic", at(), [(0, 0.0), (0.34, 0.0), (0.30, 0.03), (0.09, 0.10), (0.07, 0.32), (0.22, 0.38), (0.62, 0.40), (0.64, 0.42), (0.62, 0.44), (0, 0.44)], 48)
    p.lathe("ceramic", at(0.2, 0.44, 0.1), [(0, 0.005), (0.03, 0.005), (0.042, 0.09), (0.036, 0.09), (0.026, 0.015), (0, 0.015)], 20)
    p.done()


def doorway(name="Portal", leaves=True):
    """A door for people: a tall soft-cornered portal, light all round it."""
    p = Piece(name)

    def soft(w, h, r, n=8):
        pts = [(-w, 0), (w, 0)]
        pts += [(w - r + r * math.cos(q), h - r + r * math.sin(q)) for q in [math.pi / 2 * k / n for k in range(n + 1)]]
        pts += [(-w + r - r * math.sin(q), h - r + r * math.cos(q)) for q in [math.pi / 2 * k / n for k in range(n + 1)]]
        return pts
    a, b = soft(1.9, 3.6, 0.9), soft(1.35, 3.05, 0.7)
    for k in range(1, len(a)):  # the frame, as a band between two outlines
        m = (k + 1) % len(a)
        p.slab("ceramic", at(0, 0, 0.1), [a[k], a[m], b[m], b[k]], 0.5, 0)
        d = math.hypot(b[m][0] - b[k][0], b[m][1] - b[k][1])
        if k >= 1 and d > 0.01:
            p.box("strip", aim((b[k][0], b[k][1], 0.33), (b[m][0], b[m][1], 0.33)), (0.05, d, 0.02), 0)
    if not leaves:
        return p.done()
    p.slab("ceramic", at(-0.68, 0, -0.02), [(-0.66, 0), (0.665, 0), (0.665, 3.04), (-0.05, 3.04), (-0.66, 2.4)], 0.12, 0.02)
    p.slab("ceramic", at(0.68, 0, -0.02), [(0.66, 0), (0.66, 2.4), (0.05, 3.04), (-0.665, 3.04), (-0.665, 0)], 0.12, 0.02)
    for s in (-1, 1):
        p.box("bronze", at(s * 0.09, 1.2, 0.05), (0.05, 0.7, 0.03), 0.01)
    p.box("screen", at(1.62, 1.35, 0.36), (0.22, 0.34, 0.015), 0)
    return p.done()


def wreck():
    """A ceiling panel that let go, the works hanging out of the hole above it."""
    p = Piece("FallenPanel")
    q = at(0, 0.42, 0, 24, 9, 17)
    p.box("ceramic", q, (2.6, 0.09, 1.9), 0.03)
    p.box("shadow", q @ at(0, -0.09, 0), (2.4, 0.07, 1.7), 0.01)
    for k in range(4):
        p.box("bronze", q @ at(-0.9 + k * 0.6, -0.15, 0), (0.06, 0.06, 1.7), 0.008)
    for k in range(14):
        p.box("ceramic", at(rnd.uniform(-1.9, 1.9), 0.02, rnd.uniform(-1.6, 1.6), rnd.uniform(0, 360), rnd.uniform(-9, 9)), (rnd.uniform(0.05, 0.3), 0.03, rnd.uniform(0.04, 0.2)), 0.004)
    p.done()
    p = Piece("Hanging")
    p.box("shadow", at(0, 0, 0), (2.4, 0.1, 1.7), 0)
    p.box("bronze", at(0.2, -0.2, 0.1), (1.6, 0.24, 0.3), 0.02)
    for k in range(11):
        x, z, d = rnd.uniform(-1, 1), rnd.uniform(-0.7, 0.7), rnd.uniform(0.8, 3.6)
        p.pipe("rubber" if k % 3 else "line", [(x, 0, z), (x + rnd.uniform(-0.1, 0.1), -d * 0.5, z), (x + rnd.uniform(-0.3, 0.3), -d, z + rnd.uniform(-0.3, 0.3))], rnd.uniform(0.012, 0.035), 0.3, 7)
    p.pipe("steel", [(-0.7, 0, -0.4), (-0.7, -0.6, -0.4), (0.5, -1.0, -0.3)], 0.09, 0.2)
    p.done()


def end(name="End", way_in=False):
    p = Piece(name)
    n = 48
    pts = [curve(k / n) for k in range(n + 1)]
    if way_in:
        pts = pts + [(-1.4, 0), (-1.4, 3.1), (1.4, 3.1), (1.4, 0)]
    p.slab("ceramic", at(0, 0, -0.3), pts, 0.2, 0)
    for k in range(-3, 4):
        x = k * 3.7
        top = max((y for px, y in pts if abs(px - x) < 1.0), default=5) - 1.2
        if k == 0:
            continue
        p.box("ceramic", at(x, top / 2 + 0.2, -0.12), (3.5, top, 0.12), 0.05)
        p.box("strip", at(x + 1.85, top / 2, -0.17), (0.05, top - 0.6, 0.02), 0)
    p.box("ceramic", at(0, 8.6, -0.12), (3.5, 8.6, 0.12), 0.05)
    return p.done()


if __name__ == "__main__":
    start(soft=0.045, grid=0.5, near=0.9)
    rib(), shell("ShellSolid", False), shell("ShellWindow", True), floor(), balcony(), halo(), tree(), litter(), creeper()
    seat(), doorway(), doorway("PortalFrame", False), wreck(), end(), end("EndOpen", True)
    export(sys.argv[sys.argv.index("--") + 1])
