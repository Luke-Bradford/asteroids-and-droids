"""The weigh house from outside: a guard post, hung on a ring that turns. ring.py draws all else that is there, and ring_far.py the same from far off.

How it was made. A tank for four people to work in, of thin plate, that could not carry its own floor. So its frame is outside: a post up each corner,
half a metre deep, beams from post to post over its roof and under its floor, and the ring's beam in two shoes on the beams of the roof, with a bar
from each shoe to the head of the post before it and of the one behind. Between the posts nothing is carried and all that is wanted is warmth: quilt.

FIXED, for others count on them: the door at x -0.93 to 0.93 and up to 2.3; all of the porch's outline and its top at nought (MillGate.SILL); the
wire's post at (-9, 1.5, -10.2), the hook at (0.95, 1.3, -10.9), the red rail 1.05 up; HOOD, POST and SHOES (solids in mill/mill_ring_room.gd).

    x  along its front, y  up, z  to the ring; its front is at z = -8.3
"""
import math
import random

from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

from fit import Raw
from parts import FACE, loft, pierced, skin
from ring import CELL, backed, bx, lay_on, nut, pipe, spun
from shapes import aim, at

HALF = (7.3, 8.3)  # its walls, to either side and to the front and back (MillRingLook.HOUSE_WALLS)
FOOT, HEAD = -1.90, 15.06  # its posts, from under the floor to over the roof
DEEP, IN = 0.50, 0.12  # how far a post stands out from both walls, and how far it reaches in over them
SHOES, BEAM_Z = 7.52, 5.5  # where the ring's beam lies on it
#: The shutter over the door and the stones: from x to x, how high at the wall, how far out, and how far it hangs down at the one end and at the other.
HOOD = (-6.95, 4.6, 5.02, 3.5, 1.42, 0.30)
#: A lamp on the post by the wire, for whoever comes home along it: where its glass is, and what it is turned to.
LAMP = ((-8.62, 4.05, -8.30), (-8.45, 0.0, -4.2))
PLANK = 1.8667  # one panel of the porch along the front, and 3 m out
BARS, BAR = 0.095, 0.014


def hangs(x):
    """How far the shutter's outer edge is let down there. Its left arm gave way and the right one held, so that it is wrung."""
    x0, x1, _, _, a, b = HOOD
    t = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
    return b + (a - b) * (1 - t) ** 1.5


def bolted(p, where, places, r=0.022, mat="hu_bolt"):
    for x, y in places:
        nut(p, where @ at(x, y, 0, 0, FACE), r, mat)


def turned_out(outline, y0, y1):
    return [[Vector((x, y, z)) for x, z in outline] for y in (y0, y1)]


# --- its frame ------------------------------------------------------------------------------------------------

def guard_post():
    """The post at a corner; the house lies towards -x and -z of nought, and nought is the corner of its walls. Two channels and an angle, riveted up."""
    p, d, i = Raw("GuardPost"), DEEP, IN
    fl, web = 0.085, 0.11
    sec = [(0.02, 0.02), (-i, 0.02), (-i, d), (-i + 0.025, d), (-i + 0.025, d - web), (d - fl, d - web), (d - fl, d), (d, d), (d, d - fl), (d - web, d - fl), (d - web, -i + 0.025), (d, -i + 0.025), (d, -i), (0.02, -i)]
    n = 12
    ys = [FOOT + (HEAD - FOOT) * k / n for k in range(n + 1)]
    skin(p, "hu_frame", [[Vector((x, y, z)) for x, z in sec] for y in ys], ends=False)  # its foot and its head are plated over
    wide = d - fl + i - 0.025
    for face in (at(0, 0, d - web), at(d - web, 0, 0, 90)):
        s = 1 if abs(face.translation.z) > 0.1 else -1
        for k in range(1, 14):
            y = FOOT + 0.02 + k * 1.21
            if abs(y - 4.85) < 0.5 or abs(y - 10.0) < 0.5:
                continue
            bx(p, "hu_frame", face @ at(s * (wide / 2 - i + 0.025), y, web / 2), (wide, 0.018, web - 0.012), 0)
        for y in (4.85, 10.0):  # where it was joined
            bx(p, "hu_frame2", face @ at(s * (d - i) / 2, y, web + 0.008), (d + i - 0.05, 0.62, 0.016), 0.003)
            bolted(p, face @ at(s * (d - i) / 2, y, web + 0.016), [(x, b) for x in (-0.24, -0.08, 0.08, 0.24) for b in (-0.23, -0.10, 0.10, 0.23)], 0.019)
    for k in range(9):  # a cleat over the edge of the quilt every so often
        y = 0.9 + k * 1.6
        bx(p, "hu_frame2", at(-i - 0.05, y, 0.125), (0.14, 0.10, 0.012), 0)
        bx(p, "hu_frame2", at(0.125, y, -i - 0.05, 90), (0.14, 0.10, 0.012), 0)
    # Its foot, and its head.
    m = (d - i) / 2
    bx(p, "hu_frame2", at(m, FOOT - 0.015, m), (0.74, 0.03, 0.74), 0.004)
    spun(p, "hu_frame2", at(m, FOOT - 0.03, m, 0, 180), [(0.20, 0), (0.20, 0.05), (0.13, 0.09), (0.13, 0.20), (0.26, 0.22), (0.26, 0.26), (0, 0.27)], 20)
    bx(p, "hu_frame2", at(m, HEAD + 0.012, m), (0.70, 0.024, 0.70), 0.003)
    return p.done()


def guard_edge(name, long, mended=False):
    """A beam between two posts: a channel, open outwards, its foot at nought and its back to the wall."""
    p, h, d = Raw(name), 0.50, 0.28
    sec = [(0.015, 0), (d, 0), (d, 0.03), (0.05, 0.04), (0.05, h - 0.04), (d, h - 0.03), (d, h), (0.015, h)]
    n = 6
    skin(p, "hu_frame", [[Vector((-long / 2 + long * k / n, y, z)) for z, y in sec] for k in range(n + 1)])
    many = round(long / 1.2)
    for k in range(many + 1):
        x = -long / 2 + 0.02 + (long - 0.04) * k / many
        bx(p, "hu_frame", at(x, h / 2, 0.045 + (d - 0.06) / 2), (0.016, h - 0.075, d - 0.06), 0)
    for s in (-1, 1):
        bx(p, "hu_frame2", at(s * (long / 2 - 0.20), h / 2, 0.056), (0.36, 0.40, 0.014), 0.002)
        bolted(p, at(s * (long / 2 - 0.20), h / 2, 0.063), [(x, y) for x in (-0.11, 0.0, 0.11) for y in (-0.13, 0.0, 0.13)], 0.018)
    if mended:  # it was hit: a plate over the place, let in with a row of bolts, and not in line
        bx(p, "hu_new", at(1.95, h / 2 + 0.01, d + 0.006, 0, 0, 1.2), (1.30, 0.56, 0.014), 0.003)
        bolted(p, at(1.95, h / 2 + 0.01, d + 0.013, 0, 0, 1.2), [(x, y) for x in (-0.58, -0.30, 0.0, 0.30, 0.58) for y in (-0.235, 0.235)], 0.018)
    return p.done()


def guard_girt():
    """What the quilts' edges are laid under, from post to post at every floor: a light channel on cleats, twelve metres and some long."""
    p, long = Raw("GuardGirt"), 14.36
    sec = [(0.03, -0.055), (0.17, -0.055), (0.17, -0.043), (0.045, -0.040), (0.045, 0.040), (0.17, 0.043), (0.17, 0.055), (0.03, 0.055)]
    skin(p, "hu_frame", [[Vector((-long / 2 + long * k / 4, y, z)) for z, y in sec] for k in range(5)])
    for k in range(11):
        x = -long / 2 + 0.25 + (long - 0.5) * k / 10
        bx(p, "hu_frame2", at(x, 0, 0.052), (0.13, 0.076, 0.012), 0)
        nut(p, at(x, 0, 0.058, 0, FACE), 0.020, "hu_bolt")
    return p.done()


def guard_hangers():
    """What it hangs by: on the roof's beam at either side a shoe with the ring's beam in it, and from the shoe a pair of flat bars to the heads of the
    posts, forward and back. The house pulls, and the bars take that to its corners."""
    p = Raw("GuardHangers")
    z0, top = BEAM_Z, HEAD
    for s in (-1, 1):
        w = at(s * SHOES, 0, 0)
        bx(p, "hu_frame2", w @ at(0, top + 0.02, z0), (0.62, 0.04, 2.70), 0.006)
        for e in (-1, 1):
            sheet = w @ at(0, 0, z0 + e * 0.92)
            pierced(p, "hu_frame", sheet, [(-0.31, top + 0.04), (0.31, top + 0.04), (0.31, 15.70), (0.20, 16.56), (-0.20, 16.56), (-0.31, 15.70)], [[(0.10 * math.cos(math.tau * k / 14), 16.0 + 0.10 * math.sin(math.tau * k / 14)) for k in range(14)]], 0.06, 0.005, edge="hu_frame")
            bx(p, "hu_frame", w @ at(0, top + 0.22, z0 + e * 1.10), (0.03, 0.36, 0.30), 0)
            bolted(p, w @ at(0, top + 0.04, z0 + e * 1.18, 0, -90), [(-0.20, 0.0), (0.20, 0.0)], 0.032)
            bx(p, "hu_block", w @ at(0, 15.13, z0 + e * 0.42), (0.44, 0.10, 0.34), 0.01)  # and what it beds on
        bx(p, "hu_frame2", w @ at(0, 16.60, z0), (0.44, 0.07, 2.02), 0.008)
        bolted(p, w @ at(0, 16.635, z0, 0, -90), [(x, y) for x in (-0.14, 0.14) for y in (-0.92, 0.92)], 0.034)
        for zp, zc in ((-HALF[1] - (DEEP - IN) / 2, z0 - 0.98), (HALF[1] + (DEEP - IN) / 2, z0 + 0.98)):
            a, b = Vector((s * SHOES, 16.33, zc)), Vector((s * SHOES, HEAD + 0.20, zp))
            way = (b - a).normalized()
            for e in (-1, 1):  # an eye at the shoe, and on the post's head another
                bx(p, "hu_frame2", at(b.x + e * 0.075, HEAD + 0.14, b.z), (0.035, 0.28, 0.26), 0.004)
                bx(p, "hu_frame", at(a.x + e * 0.075, a.y, a.z), (0.03, 0.22, 0.24), 0.004)
            for c in (a, b):
                spun(p, "hu_bright", at(*c, 0, 0, 90), [(0, -0.13), (0.045, -0.13), (0.045, 0.13), (0, 0.13)], 12)
            for e in (-1, 1):
                off = Vector((e * 0.035, 0, 0))
                turn = aim(a + off - way * 0.10, b + off + way * 0.10)
                bx(p, "hu_frame", turn, (0.022, (b - a).length + 0.20, 0.13), 0.004)
            for t in (0.10, 0.36, 0.62, 0.88) if zp < 0 else (0.5,):  # held together, or they would sing
                c = a.lerp(b, t)
                bx(p, "hu_frame2", aim(c, c + way), (0.13, 0.12, 0.16), 0.004)
    return p.done()


# --- what it wears --------------------------------------------------------------------------------------------

def curled(c, corner, way, crease, r, most):
    """A sheet that lies in z = 0 and is rolled up from a line across its corner: where `c` comes to. Nothing is stretched."""
    s = crease - (corner[0] - c[0]) * way[0] - (corner[1] - c[1]) * way[1]
    if s <= 0:
        return c
    a = min(s / r, most)
    rest = s - a * r
    along, up = r * math.sin(a) + rest * math.cos(a), r * (1 - math.cos(a)) + rest * math.sin(a)
    return Vector((c[0] + way[0] * (along - s), c[1] + way[1] * (along - s), c[2] + up))


def wadding(p, where, w, h, seed, mat, tie=0.86, sub=5, fat=0.115, gone=(), back=None, slack=0.0, straps=(), over=None):
    """Wadding in cloth, sewn in squares and tied down. `gone`: corners that have let go, as (x, y, how far along the edge, how tight it rolled, how far
    round); `slack`: how far the middle of it has crept off the wall; `over`: what it is laid on, where that is not flat."""
    q = random.Random(seed)
    nx, ny = max(1, round(w / tie)), max(1, round(h / tie))
    kx, ky = ([0.0, *(i / n + q.uniform(-0.10, 0.10) / n for i in range(1, n)), 1.0] for n in (nx, ny))
    us = [a + (b - a) * i / sub for a, b in zip(kx, kx[1:]) for i in range(sub)] + [1.0]
    vs = [a + (b - a) * i / sub for a, b in zip(ky, ky[1:]) for i in range(sub)] + [1.0]
    push = Vector((seed * 3.1, seed * 1.7, 0.3))
    n = (where.to_3x3() @ Vector((0, 0, 1))).normalized()

    def lies(u, v, i, j, under=False):
        a, b = math.sin(math.pi * (i % sub) / sub), math.sin(math.pi * (j % sub) / sub)
        x, y = (u - 0.5) * w, (v - 0.5) * h
        edge = min(1.0, min(u, 1 - u) * w / 0.10, min(v, 1 - v) * h / 0.10)
        swell = (a * b) ** 0.55 * 0.8 + 0.2 * max(a, b) ** 0.8
        pucker = noise.noise(Vector((x * 2.6, y * 2.6, 0)) + push) * 0.016 + noise.noise(Vector((x * 7, y * 7, 4)) + push) * 0.007
        z = 0.0 if under else 0.010 + edge * (0.020 + fat * swell * (0.75 + 0.6 * noise.noise(Vector((x, y, 0)) * 0.8 + push)) + pucker)
        if slack:  # it hangs off what still holds it up there: folds run down from between those, and at its foot it stands out over what it is tied to
            free_ = math.sin(math.pi * u) ** 0.7 * max(0.0, math.sin(math.pi * min(1.0, v ** 0.75))) ** 0.8
            fold = noise.noise(Vector((x * 1.15 + 0.35 * noise.noise(Vector((x, y * 0.8, 3)) + push), y * 0.28, 9)) + push)
            # Cloth this stiff does not billow: it breaks, in sharp creases that run from tie to tie.
            r1 = 1 - abs(noise.noise(Vector((x * 2.1 + y * 0.8, y * 0.7, 11)) + push)) * 2.6
            r2 = 1 - abs(noise.noise(Vector((x * 0.9, y * 2.3 - x * 0.7, 13)) + push)) * 2.6
            z += 0.034 * max(0.0, r1) ** 5 * edge + 0.026 * max(0.0, r2) ** 6 * edge
            z += free_ * slack * (0.62 + 1.5 * max(-0.35, fold) + 0.35 * noise.noise(Vector((x * 2.4, y * 0.9, 5)) + push))
            tuck = min(1.0, max(0.0, (v * h - 0.70) / 0.42))  # its foot is flat behind the shutter's housing yet
            z = 0.022 + (z - 0.022) * tuck * tuck * (3 - 2 * tuck)
        if over:
            q0 = where @ Vector((x, y, 0))
            hit = over.ray_cast(q0 + n * 0.6, -n, 0.9)[0]
            z = max(0.0, z - 0.008) + ((hit - q0).dot(n) if hit else 0.0) + 0.004
        c = Vector((x, y, z))
        for sx, sy, far, r, most in gone:
            way = Vector((sx, sy)).normalized()
            d = far * 0.7071 - (sx * w / 2 - x) * way[0] - (sy * h / 2 - y) * way[1]
            if d > 0:  # and it has taken a set of its own there
                c.z += min(d, 0.8) ** 2 * 1.2 * (0.16 * noise.noise(Vector((x * 1.9, y * 1.9, 7)) + push) + 0.05 * noise.noise(Vector((x * 5, y * 5, 1)) + push))
            c = curled(c, (sx * w / 2, sy * h / 2), way, far * 0.7071, r, most)
        return where @ c
    for under in (False, True) if back else (False,):
        slot = p._slot(back if under else mat)
        grid = [[p.bm.verts.new(lies(u, v, i, j, under)) for i, u in enumerate(us)] for j, v in enumerate(vs)]
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                x, y = (us[i] - 0.5) * w, (vs[j] - 0.5) * h
                if under and min(us[i], 1 - us[i + 1], vs[j], 1 - vs[j + 1]) > 0.06 and not any((sx * w / 2 - x) * sx + (sy * h / 2 - y) * sy < far + 0.5 for sx, sy, far, _, _ in gone):
                    continue  # nobody sees the back of it there
                f = p.bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                f.normal_update()
                f.material_index, f.smooth = slot, True
                # A sheet that has rolled over looks back at its own wall: which side a face is on goes by how it was sewn, and not by where it looks.
                p.inward.append((f, f.calc_center_median() + f.normal * (-1 if under else 1)))
    free = lambda x, y: any((sx * w / 2 - x) * sx + (sy * h / 2 - y) * sy < far for sx, sy, far, _, _ in gone)  # noqa: E731
    cloth = BVHTree.FromBMesh(p.bm) if straps or slack or over else None
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = (kx[i] - 0.5) * (w - 0.07), (ky[j] - 0.5) * (h - 0.07)
            if free(x, y):
                if (i in (0, nx) or j in (0, ny)) and back:  # what it was tied to is there yet
                    spun(p, "hu_bright", where @ at(x, y, 0.004, 0, FACE), [(0.030, 0), (0.030, 0.006), (0.010, 0.008), (0.010, 0.05), (0, 0.055)], 7)
                continue
            lift, c = 0.030, where @ Vector((x, y, 0))
            if cloth:
                if slack and 0 < i < nx and 0 < j < ny and q.random() < 0.35:
                    continue  # drawn through
                hit = cloth.ray_cast(c + n * 1.6, -n, 2.0)[0]
                lift = (hit - c).dot(n) - 0.004 if hit else lift
            spun(p, "hu_bolt", where @ at(x, y, lift, 0, FACE), [(0.030, 0), (0.025, 0.008), (0, 0.011)], 7)
    for x0, tilt, across in straps:  # webbing drawn over it from edge to edge, that has bitten in
        t, long = math.tan(math.radians(tilt)), w if across else h
        many = round(long / (0.16 if slack else 0.25))
        pts = []
        for k in range(many + 1):
            a = -long / 2 + long * k / many
            c = where @ Vector((a, x0 + t * a, 0) if across else (x0 + t * a, a, 0))
            hit = cloth.ray_cast(c + n * 0.5, -n, 0.6)[0]
            pts.append((hit - c).dot(n) if hit else 0.03)
        pts = [max(0.03, 0.55 * max(pts[max(0, k - 1):k + 2]) + 0.45 * z - 0.006) for k, z in enumerate(pts)]
        rows = []
        for k, z in enumerate(pts):
            a = -long / 2 + long * k / many
            rows.append([where @ (Vector((a, x0 + t * a + e, z + u)) if across else Vector((x0 + t * a + e, a, z + u))) for e, u in ((-0.028, 0.0), (-0.028, 0.007), (0.028, 0.007), (0.028, 0.0))])
        skin(p, "hu_web", rows)
        k = many // 3
        a = -long / 2 + long * k / many
        bx(p, "hu_bright", where @ (at(a, x0 + t * a, pts[k] + 0.012) if across else at(x0 + t * a, a, pts[k] + 0.012)), (0.10, 0.075, 0.02) if across else (0.075, 0.10, 0.02), 0)


def bare(p, w, h):
    """The house's own wall, where nothing is over it: thin plate, a seam, and the ribs that keep it from drumming."""
    bx(p, "hu_wall", at(0, h / 2, -0.004), (w - 0.13, h - 0.11, 0.012), 0)
    for x in (-w / 2 + 0.7 + 1.1 * k for k in range(int((w - 0.8) / 1.1) + 1)):
        loft(p, "hu_wall", at(x, h / 2, 0.002), [(0.10, h - 0.40, 0.01, 0.0), (0.055, h - 0.46, 0.01, 0.030)], n=1)
    bx(p, "hu_wall", at(0, h * 0.56, 0.006), (w - 0.14, 0.09, 0.008), 0)
    for k in range(int(w / 0.16)):
        spun(p, "hu_wall", at(-w / 2 + 0.12 + k * 0.16, h * 0.56 + (0.025 if k % 2 else -0.025), 0.010, 0, FACE), [(0.011, 0), (0.008, 0.005), (0, 0.006)], 5)


def guard_quilt(name, seed, kind):
    """Two bays of the house's outside at once: the quilts were cut as wide as the cloth came, and not as wide as the wall was ruled."""
    p, (w, h) = Raw(name), (CELL[0] * 2, CELL[1])
    backed(p, w, h)
    if kind == "slack":  # its upper corners have let go, and it stands off as it was rolled up in the locker it came out of
        bare(p, w, h)
        wadding(p, at(0, h / 2, 0.045), w - 0.16, h - 0.14, seed, "hu_quilt", sub=7, fat=0.095, back="hu_foil", slack=0.36, straps=((-0.92, 0.5, False), (1.02, -0.4, False)), gone=((1, 1, 2.35, 0.46, 2.3), (-1, 1, 1.45, 0.34, 1.7)))
        pipe(p, "hu_web", [Vector(c) for c in ((1.05, h - 0.05, 0.05), (1.10, h - 0.42, 0.16), (1.24, h - 0.62, 0.36), (1.20, h - 0.60, 0.52))], 0.009, 5, 0.08)
    elif kind == "strapped":
        wadding(p, at(0, h / 2, 0.012), w - 0.14, h - 0.12, seed, "hu_quilt", sub=4, straps=((-1.15, 0.6, True), (1.05, -0.9, True), (-1.62, 0.5, False)))
    else:  # patched with a lighter one
        wadding(p, at(0, h / 2, 0.012), w - 0.14, h - 0.12, seed, "hu_quilt2", sub=4)
        wadding(p, at(1.35, 1.62, 0.0, 0, 0, 3), 1.72, 1.30, seed + 1, "hu_quilt3", 0.6, 5, 0.035, over=BVHTree.FromBMesh(p.bm))
    return p.done()


# --- the shutter ----------------------------------------------------------------------------------------------

def guard_shutter():
    """It was let down over door and stones whenever stones flew: slats on five arms, hinged at the wall. The strut at its left end parted with the shutter
    half way, so that end fell in until its arms bound in their hinges. It has kept the sun off the stones ever since. Somebody has put a strap
    on the corner, and nobody has gone under it with a spanner."""
    p, (x0, x1, y, out, _, _) = Raw("GuardShutter"), HOOD
    z = -HALF[1] - 0.03
    q = random.Random(4)

    def spot(x, t, up=0.0):
        """On the arms' upper side, `t` metres out from the hinge there."""
        a = math.atan2(hangs(x), out)
        return Vector((x, y - math.sin(a) * t + math.cos(a) * up, z - math.cos(a) * t - math.sin(a) * up))
    long = math.hypot(out, 0.3) - 0.08
    # The housing over it, that its hinges are in.
    skin(p, "hu_frame", [[Vector((x, b, c)) for b, c in ((y - 0.12, z + 0.03), (y + 0.34, z + 0.03), (y + 0.34, z - 0.11), (y + 0.30, z - 0.12), (y + 0.10, z - 0.26), (y + 0.02, z - 0.26), (y + 0.02, z - 0.22), (y + 0.08, z - 0.03), (y - 0.12, z - 0.03))] for x in (x0 - 0.05, x0 + 3.8, x1 - 3.9, x1 + 0.05)])
    for k in range(13):
        nut(p, at(x0 + 0.2 + k * (x1 - x0 - 0.4) / 12, y + 0.32, z - 0.115, 180, FACE), 0.018, "hu_bolt")
    arms = [x0 + 0.06, -4.1, -1.62, 1.55, x1 - 0.06]
    for x in arms:
        a, b = spot(x, 0.02, -0.10), spot(x, long + 0.02, -0.085)
        w = aim(a, b)
        bx(p, "hu_frame", w, (0.075, (b - a).length, 0.15), 0.004)
        for s in (-1, 1):
            bx(p, "hu_frame2", at(x + s * 0.06, y - 0.10, z - 0.10), (0.02, 0.26, 0.26), 0.003)
        spun(p, "hu_bright", at(x, y - 0.10, z - 0.10, 0, 0, 90), [(0, -0.10), (0.035, -0.10), (0.035, 0.10), (0, 0.10)], 10)
    slats, pitch = 12, long / 12
    for k in range(slats):
        cuts = [x0, *arms[1:-1], x1]
        for m, (xa, xb) in enumerate(zip(cuts, cuts[1:])):
            if (k, m) in ((5, 0), (6, 0), (10, 3)):
                continue  # torn out
            sprung = 0.10 if (k, m) in ((4, 0), (7, 0), (8, 0)) else 0.0
            row, n = [], 5
            for i in range(n + 1):
                x = xa + 0.008 + (xb - xa - 0.016) * i / n
                off = sprung * (1 - i / n) ** 1.5 * (1 if k == 4 else -0.8) + q.uniform(-0.003, 0.003)
                t0 = k * pitch
                sec = [(0.0, 0.0), (0.03, 0.022), (pitch * 0.5, 0.030), (pitch - 0.03, 0.022), (pitch + 0.022, 0.004), (pitch + 0.022, -0.004), (pitch - 0.03, 0.012), (pitch * 0.5, 0.020), (0.035, 0.012), (0.0, -0.008)]
                row.append([spot(x, t0 + a, b + off) for a, b in sec])
            skin(p, "hu_slat2" if (k, m) in ((2, 1), (9, 2), (3, 3)) else "hu_slat", row)
    # Its outer edge, a tube bent to where the end of every arm has got to.
    pipe(p, "hu_frame", [spot(x0 + (x1 - x0) * k / 10, long + 0.03, -0.05) for k in range(11)], 0.055, 10)
    # What holds it up, from beneath: two struts that still do, and one that ran in and bent.
    for x, foot in ((x1 - 0.06, 3.30), (-1.62, 3.42)):
        a, b = Vector((x, foot, z - 0.10)), spot(x, long * 0.60, -0.18)
        mid = a.lerp(b, 0.55)
        pipe(p, "hu_frame2", [a, mid], 0.050, 12)
        pipe(p, "hu_bright", [mid, b], 0.028, 10)
        spun(p, "hu_frame2", aim(mid - (b - a).normalized() * 0.05, mid + (b - a).normalized() * 0.03), [(0.050, -0.05), (0.064, -0.045), (0.064, 0.045), (0.030, 0.05)], 12)
        for c in (a, b):
            spun(p, "hu_bright", at(*c, 0, 0, 90), [(0, -0.075), (0.028, -0.075), (0.028, 0.075), (0, 0.075)], 10)
        for s in (-1, 1):
            bx(p, "hu_frame2", at(x + s * 0.055, foot, z - 0.05), (0.014, 0.16, 0.18), 0)
            bx(p, "hu_frame2", at(x + s * 0.055, b.y + 0.02, b.z), (0.014, 0.16, 0.12), 0)
        bx(p, "hu_frame2", at(x, foot, z + 0.01), (0.24, 0.34, 0.03), 0.003)
        bolted(p, at(x, foot, z - 0.005, 180), [(u, v) for u in (-0.09, 0.09) for v in (-0.13, 0.13)], 0.017)
    x = x0 + 0.06
    a, b = Vector((x, 3.05, z - 0.10)), spot(x, long * 0.60, -0.18)
    m = Vector((x + 0.10, 3.42, z - 0.62))
    pipe(p, "hu_frame2", [a, m], 0.050, 12)
    pipe(p, "hu_bright", [m, m.lerp(b, 0.35) + Vector((0.17, 0.03, -0.05)), m.lerp(b, 0.7) + Vector((0.12, 0.03, -0.03)), b], 0.028, 10, 0.08)
    for c in (a, b):
        spun(p, "hu_bright", at(*c, 0, 0, 90), [(0, -0.075), (0.028, -0.075), (0.028, 0.075), (0, 0.075)], 10)
    for s in (-1, 1):
        bx(p, "hu_frame2", at(x + s * 0.055, 3.05, z - 0.05), (0.014, 0.16, 0.18), 0)
        bx(p, "hu_frame2", at(x + s * 0.055, b.y + 0.02, b.z), (0.014, 0.16, 0.12), 0)
    bx(p, "hu_frame2", at(x, 3.05, z + 0.01), (0.24, 0.34, 0.03), 0.003)
    bolted(p, at(x, 3.05, z - 0.005, 180), [(u, v) for u in (-0.09, 0.09) for v in (-0.13, 0.13)], 0.017)
    # The strap that was put on it: from an eye on the post to the corner, drawn up, with what was over tied off.
    eye, corner = Vector((-HALF[0] - 0.15, 8.6, -HALF[1] - DEEP - 0.02)), spot(x0 + 0.10, long + 0.03, 0.01)
    way = (corner - eye).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    flat = [side * 0.035 + way.cross(side) * 0.004, side * 0.035 - way.cross(side) * 0.004, side * -0.035 - way.cross(side) * 0.004, side * -0.035 + way.cross(side) * 0.004]
    skin(p, "hu_web", [[eye.lerp(corner, t) + c for c in flat] for t in (0.0, 0.5, 1.0)])
    spun(p, "hu_bright", at(*eye, 0, FACE), [(0.02, -0.02), (0.05, -0.02), (0.05, 0.03), (0.02, 0.03)], 10)
    c = eye.lerp(corner, 0.62)
    bx(p, "hu_bright", aim(c, c + way), (0.11, 0.20, 0.05), 0.006)
    for t in (long - 0.12, long + 0.10):  # round the tube
        bx(p, "hu_web", at(corner.x, spot(x0 + 0.1, t, -0.05).y, spot(x0 + 0.1, t, -0.05).z), (0.072, 0.13, 0.010), 0)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(3.0, y + 0.205, z - 0.16, 180, -45), "shutter", 0.17, 0.4, tree=tree)
    return p.done()


# --- the porch ------------------------------------------------------------------------------------------------

def guard_bars():
    """A panel of the porch's floor, PLANK along x and three metres along z: flat bars on edge, twisted rod through them, in a frame of its own."""
    p, w, long = Raw("GuardBars"), PLANK - 0.014, 2.986
    for x in (-w / 2 + 0.005, w / 2 - 0.005):
        bx(p, "hu_grate", at(x, -0.019, 0), (0.010, 0.038, long), 0)
    for z in (-long / 2 + 0.005, long / 2 - 0.005):
        bx(p, "hu_grate", at(0, -0.019, z), (w, 0.038, 0.010), 0)
    n = round(w / BARS)
    for k in range(1, n):
        bx(p, "hu_grate", at(-w / 2 + w * k / n, -0.016, 0), (BAR, 0.032, long - 0.02), 0)
    m = round(long / 0.30)
    for k in range(m):
        bx(p, "hu_grate", at(0, -0.006, -long / 2 + long * (k + 0.5) / m, 0, 45), (w - 0.02, 0.009, 0.009), 0)
    for x in (-w / 2 + 0.14, w / 2 - 0.14):  # a clip over two bars, and what draws it down
        for z in (-long / 2 + 0.12, long / 2 - 0.12):
            bx(p, "hu_frame2", at(x, 0.003, z), (0.12, 0.005, 0.045), 0)
            nut(p, at(x, 0.005, z), 0.012, "hu_bolt")
    return p.done()


def guard_sheet():
    """The same from further off than its bars can be told apart: kit/ring_grating.gdshader says how much of it there is."""
    p, w, long = Raw("GuardSheet"), PLANK - 0.014, 2.986
    vs = [p.bm.verts.new(c) for c in ((-w / 2, -0.002, -long / 2), (w / 2, -0.002, -long / 2), (w / 2, -0.002, long / 2), (-w / 2, -0.002, long / 2))]
    f = p.bm.faces.new(vs)
    f.material_index = p._slot("hu_grate")
    p.inward.append((f, Vector((0, 9, 0))))
    return p.done()


def guard_porch():
    """What stands before the door and goes round the corner to where the wire is made fast: a frame of channel with a kerb, on three braces along the
    front and two along the side; grating is laid in it. Nothing falls here. What is let go of drifts, and the kerb is what stops it going under."""
    p = Raw("GuardPorch")
    z1, rim = -HALF[1], [(1.6, -8.33), (1.6, -11.4), (-9.6, -11.4), (-9.6, 2.0), (-7.33, 2.0)]

    def edge(a, b, y=0.0, turn=0.0, mat="hu_frame", kerb=0.075, over=0.0):
        """A length of it: channel, open inwards, its web carried up to be the kerb."""
        a, b = Vector((a[0], y, a[1])), Vector((b[0], y + turn, b[1]))
        way = (b - a).normalized()
        inn = Vector((0, 1, 0)).cross(way).normalized()
        if inn.dot(Vector((-4, 0, -4)) - Vector((a.x, 0, a.z))) < 0:
            inn = -inn
        sec = [(0.0, -0.18), (0.075, -0.18), (0.075, -0.168), (0.012, -0.165), (0.012, -0.052), (0.075, -0.049), (0.075, -0.040), (0.012, -0.040), (0.012, kerb), (0.0, kerb)]
        skin(p, mat, [[c + inn * u + Vector((0, v, 0)) for u, v in sec] for c in (a - way * over, b + way * over)])
    edge(rim[0], rim[1])
    edge(rim[1], (-4.45, -11.4))
    edge((-6.35, -11.4), rim[2], over=0.0)
    # Where a boat came in too low: that length is new, and a little higher than what it is let into; the joints have straps.
    edge((-4.46, -11.40), (-6.34, -11.385), 0.012, 0.010, "hu_new", 0.070)
    for x in (-4.45, -6.35):
        bx(p, "hu_frame2", at(x, -0.045, -11.409), (0.22, 0.20, 0.014), 0.003)
        bolted(p, at(x, -0.045, -11.416, 180), [(u, v) for u in (-0.07, 0.07) for v in (-0.06, 0.06)], 0.013)
    edge(rim[2], rim[3])
    edge(rim[3], rim[4])
    for x, z in rim[1:4]:  # and its corners are folded, not mitred
        bx(p, "hu_frame2", at(x + (-0.004 if x > 0 else 0.004), -0.055, z + (0.004 if z < 0 else -0.004)), (0.030, 0.25, 0.030), 0.006)
    # The ledge along the wall that the grating lies on.
    bx(p, "hu_frame", at(-2.85, -0.09, z1 - 0.045), (8.9, 0.10, 0.09), 0.004)
    bx(p, "hu_frame", at(-HALF[0] - 0.045, -0.09, -3.0), (0.09, 0.10, 10.0), 0.004)
    for z in (-9.35, -10.38):
        bx(p, "hu_frame2", at(-4.0, -0.092, z), (11.16, 0.105, 0.055), 0.003)
    for z in (-6.6, -4.9, -3.2, -1.5, 0.2):
        bx(p, "hu_frame2", at(-8.47, -0.092, z), (2.22, 0.105, 0.055), 0.003)

    def brace(a, b, foot, side):
        """From the wall at `a` out to `b`, a beam beneath the floor; and from under its end back to `foot` on the house's frame."""
        a, b, foot = Vector(a), Vector(b), Vector(foot)
        way = (b - a).normalized()
        sec = [(-0.05, -0.145), (0.05, -0.145), (0.05, -0.155), (0.008, -0.165), (0.008, -0.255), (0.05, -0.265), (0.05, -0.28), (-0.05, -0.28), (-0.05, -0.265), (-0.008, -0.255), (-0.008, -0.165), (-0.05, -0.155)]
        skin(p, "hu_frame", [[c + side * u + Vector((0, v, 0)) for u, v in sec] for c in (a, b)])
        top = b - way * 0.34 + Vector((0, -0.31, 0))
        run = (foot - top).normalized()
        pipe(p, "hu_frame", [top - run * 0.02, foot + run * 0.02], 0.062, 12)
        for c, d in ((top, 0.02), (foot, -0.10)):  # a plate at each end, slit into the tube, and bolted
            for e in (-1, 1):
                w = at(*(c + side * e * 0.030 + Vector((0, d, 0))), 0 if abs(side.x) < 0.5 else 90)
                bx(p, "hu_frame2", w, (0.36, 0.26, 0.012), 0.003)
            for u, v in ((-0.12, 0.07), (0.12, 0.07), (0.0, -0.06)):
                c2 = c + Vector((0, d + v, 0)) + way * u
                spun(p, "hu_bolt", aim(c2 - side * 0.01, c2 + side * 0.01), [(0, -0.055), (0.026, -0.055), (0.026, 0.055), (0, 0.055)], 6)
    for x in (-HALF[0] - 0.19, -3.1, 1.15):
        brace((x, 0, z1 - 0.05), (x, 0, -11.36), (x, -1.50, z1 - 0.33), Vector((1, 0, 0)))
    for z in (-3.4, 1.55):
        brace((-HALF[0] - 0.05, 0, z), (-9.56, 0, z), (-HALF[0] - 0.33, -1.50, z), Vector((0, 0, 1)))
    # A plate to stand on before the door, where the words are; one at the wire, and one at the hook.
    for x, z, w, d in ((0.12, -8.98, 2.66, 1.24), (-8.42, -10.62, 2.10, 1.16), (1.05, -10.90, 0.90, 0.70)):
        bx(p, "hu_tread", at(x, 0.004, z), (w, 0.010, d), 0)
        for u in (-1, 1):
            for v in (-1, 0, 1):
                spun(p, "hu_bolt", at(x + u * (w / 2 - 0.05), 0.009, z + v * (d / 2 - 0.05)), [(0.017, 0), (0.015, 0.004), (0, 0.006)], 7)
    # Along the wall, from the door to where the wire goes, something to hold: short of the box, past it, out round the post, and on.
    # Every end of it comes back to the wall.
    pipe(p, "hu_red", [Vector((x, 1.05, z)) for x, z in ((-1.55, -8.31), (-1.60, -8.42), (-1.70, -8.45), (-2.68, -8.45), (-2.78, -8.42), (-2.83, -8.31))], 0.021, 9)
    hold = [(-3.86, -8.31), (-3.91, -8.42), (-4.01, -8.45), (-6.80, -8.45), (-6.98, -8.52), (-7.08, -8.98), (-7.24, -9.10), (-7.92, -9.10), (-8.08, -8.96), (-8.08, -8.20), (-7.97, -8.02), (-7.95, -7.80), (-7.95, 1.62), (-7.92, 1.74), (-7.82, 1.80), (-7.30, 1.80)]
    pipe(p, "hu_red", [Vector((x, 1.05, z)) for x, z in hold], 0.021, 9)
    for x in (-2.19, -5.1, -6.6):
        pipe(p, "hu_frame2", [Vector((x, 1.05, -8.45)), Vector((x, 1.02, z1 + 0.02))], 0.016, 7)
    for x in (-7.30, -7.72):
        pipe(p, "hu_frame2", [Vector((x, 1.05, -9.10)), Vector((x, 1.05, z1 - 0.38))], 0.016, 7)
    for z in (-7.4, -5.2, -3.0, -0.8, 1.55):
        pipe(p, "hu_frame2", [Vector((-7.95, 1.05, z)), Vector((-7.28, 1.02, z))], 0.016, 7)
    # The wire's post.
    x, y, z = -9.0, 1.5, -10.2
    pipe(p, "hu_frame", [Vector((x, 0, z)), Vector((x, y - 0.10, z))], 0.06, 14)
    bx(p, "hu_frame2", at(x, 0.02, z), (0.34, 0.03, 0.34), 0.004)
    bolted(p, at(x, 0.035, z, 0, -90), [(u, v) for u in (-0.12, 0.12) for v in (-0.12, 0.12)], 0.018)
    for e in (0, 90):
        for s in (-1, 1):
            skin(p, "hu_frame2", [[at(x, 0, z, e) @ Vector(c) for c in ((s * 0.055, 0.03, t), (s * 0.16, 0.03, t), (s * 0.055, 0.22, t))] for t in (-0.005, 0.005)])
    spun(p, "hu_bright", at(x, y, z, -18, FACE), [(0.03, -0.05), (0.12, -0.05), (0.12, -0.025), (0.095, 0), (0.12, 0.025), (0.12, 0.05), (0.03, 0.05)], 18)
    for s in (-0.07, 0.07):
        bx(p, "hu_frame2", at(x, y - 0.05, z, -18) @ at(0, 0, s), (0.09, 0.22, 0.02), 0.004)
    pipe(p, "hu_frame", [Vector((x + 0.7, 0.0, z - 0.35)), Vector((x, y - 0.30, z))], 0.028, 8)
    bx(p, "hu_frame2", at(x + 0.7, 0.014, z - 0.35), (0.14, 0.02, 0.14), 0)
    # The hook: a post, an arm, and a bent bar that three stones are strung on.
    hx, hy, hz = 0.95, 1.3, -10.9
    pipe(p, "hu_frame", [Vector((hx + 0.23, 0, hz)), Vector((hx + 0.23, hy + 0.46, hz))], 0.055, 14)
    bx(p, "hu_frame2", at(hx + 0.23, 0.02, hz), (0.32, 0.03, 0.32), 0.004)
    bolted(p, at(hx + 0.23, 0.035, hz, 0, -90), [(u, v) for u in (-0.11, 0.11) for v in (-0.11, 0.11)], 0.016)
    pipe(p, "hu_frame", [Vector((hx + 0.23, hy + 0.38, hz)), Vector((hx - 0.45, hy + 0.38, hz))], 0.036, 10)
    pipe(p, "hu_frame", [Vector((hx + 0.23, hy + 0.02, hz)), Vector((hx - 0.12, hy + 0.38, hz))], 0.022, 7)
    pipe(p, "hu_red", [Vector((hx - 0.27, hy + 0.42, hz)), Vector((hx - 0.27, hy - 1.05, hz)), Vector((hx - 0.24, hy - 1.13, hz)), Vector((hx - 0.17, hy - 1.13, hz)), Vector((hx - 0.15, hy - 1.05, hz))], 0.014, 8, 0.04)
    from parasol_deck import tag  # noqa: PLC0415
    tag(p, at(hx + 0.23, hy - 0.10, hz - 0.058, 180), "hook", 0.13)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(0, 0, -8.94, 180, -FACE), "floor", 0.44, 1.0, tree=tree)
    lay_on(p, at(-8.02, 0, -10.78, 180, -FACE), "foot", 0.18, 1.0, tree=tree)
    lay_on(p, at(-0.9, -0.10, -11.42, 180), "load", 0.105, 1.0, 0.002, tree=tree)
    return p.done()


# --- on its roof ----------------------------------------------------------------------------------------------

ROOF = 14.80  # what lies on it is on this, a hand below the top of the beams round it
#: The two tanks that lie there: how thick, from where to where along x, how high, and where; the cold plate: where it stands, from z to z, from y to y;
#: the lock's gas: where the first of it stands, how many, how far apart, how thick and how high; and the aerial.
OXYGEN = (0.60, -5.85, -2.35, 15.62, (-6.30, -4.85))
COLD = (1.05, -7.2, -0.9, 15.20, 17.55)
LOCK_GAS = (3.35, -6.9, 5, 0.40, 0.16, 1.62)
AERIAL = (-5.7, 1.2, 2.35, 0.075)


def guard_roof():
    """What keeps people alive, where the least of it is in anybody's way: air to breathe, what takes the warmth out of the house again, and gas for the
    lock. All of it was put up by whoever needed it next, on rails laid over the quilts to what is under them."""
    p, z1 = Raw("GuardRoof"), -HALF[1]
    for x in (-6.35, -1.85, 0.62, 1.48, 3.0, 5.4):  # the rails, beam to beam at the front, to a cleat behind
        bx(p, "hu_frame2", at(x, ROOF + 0.05, -4.2), (0.08, 0.10, 7.9), 0.004)
        for z in (-7.9, -4.9, -2.1, -0.5):
            bx(p, "hu_frame", at(x, ROOF + 0.012, z), (0.24, 0.024, 0.16), 0)
            for s in (-0.08, 0.08) if z in (-7.9, -0.5) else ():
                nut(p, at(x + s, ROOF + 0.024, z), 0.014, "hu_bolt")
    # Air. In blanket, on cradles, strapped.
    r, x0, x1, y, zs = OXYGEN
    for n, z in enumerate(zs):
        spun(p, "hu_tank", at((x0 + x1) / 2, y, z, 0, 0, 90), [(0.07, -(x1 - x0) / 2 - 0.06), (0.10, -(x1 - x0) / 2), (r * 0.55, -(x1 - x0) / 2 + 0.07), (r * 0.86, -(x1 - x0) / 2 + 0.24), (r, -(x1 - x0) / 2 + 0.52), (r, 0), (r, (x1 - x0) / 2 - 0.52), (r * 0.86, (x1 - x0) / 2 - 0.24), (r * 0.55, (x1 - x0) / 2 - 0.07), (0.10, (x1 - x0) / 2), (0.07, (x1 - x0) / 2 + 0.06)], 24)
        for x in (x0 + 0.75, x1 - 0.75):
            spun(p, "hu_bright", at(x, y, z, 0, 0, 90), [(r + 0.001, -0.035), (r + 0.007, -0.035), (r + 0.007, 0.035), (r + 0.001, 0.035)], 24)
            wide = r * 0.80
            line = [(-wide, ROOF + 0.10)] + [(-wide * math.cos(math.pi * k / 10), y - math.sqrt(max(0.0, r * r - (wide * math.cos(math.pi * k / 10)) ** 2)) - 0.004) for k in range(11)] + [(wide, ROOF + 0.10)]
            tops = [c for c in line[1:-1]]
            skin(p, "hu_frame", [[Vector((x + e, b, z + a)) for a, b in [(-wide - 0.05, ROOF + 0.10), *[(u, max(v, ROOF + 0.16)) for u, v in tops], (wide + 0.05, ROOF + 0.10)]] for e in (-0.03, 0.03)])
        # Its neck, its valve, and the line that both share.
        pipe(p, "hu_line", [Vector((x1 + 0.05, y, z)), Vector((x1 + 0.22, y, z)), Vector((x1 + 0.30, y - 0.10, z)), Vector((x1 + 0.30, ROOF + 0.20, z))], 0.022, 8, 0.06)
        spun(p, "hu_brass", at(x1 + 0.16, y, z, 0, 0, 90), [(0.022, -0.05), (0.040, -0.04), (0.040, 0.04), (0.022, 0.05)], 6)
        spun(p, "hu_red", at(x1 + 0.16, y + 0.10, z), [(0.0, -0.01), (0.055, -0.01), (0.055, 0.012), (0, 0.016)], 12)
        pipe(p, "hu_bright", [Vector((x1 + 0.16, y, z)), Vector((x1 + 0.16, y + 0.10, z))], 0.010, 6)
    bx(p, "hu_frame2", at((x0 + x1) / 2, ROOF + 0.13, (zs[0] + zs[1]) / 2), (0.08, 0.06, 1.45), 0.003)
    pipe(p, "hu_line", [Vector((x1 + 0.30, ROOF + 0.20, zs[0])), Vector((x1 + 0.30, ROOF + 0.20, -3.4)), Vector((x1 + 0.42, ROOF + 0.16, -3.2)), Vector((-0.6, ROOF + 0.16, -3.2)), Vector((-0.42, ROOF + 0.10, -3.2)), Vector((-0.42, ROOF, -3.2))], 0.020, 8, 0.10)

    def gland(x, z, r=0.10):
        spun(p, "hu_frame2", at(x, ROOF - 0.01, z), [(r * 1.9, 0), (r * 1.9, 0.018), (r, 0.022), (r, 0.10), (r * 0.6, 0.12), (0, 0.12)], 14)
        for k in range(6):
            nut(p, at(x + r * 1.5 * math.cos(k * math.tau / 6), ROOF + 0.008, z + r * 1.5 * math.sin(k * math.tau / 6)), 0.010, "hu_bolt")
    gland(-0.42, -3.2)
    # The cold plate: four panes of it, on edge to the sun, white, each with its loop; and the third pane shut off, which has been hit.
    cx, za, zb, ya, yb = COLD
    n = 4
    for k in range(n):
        a, b = za + (zb - za) * k / n + 0.02, za + (zb - za) * (k + 1) / n - 0.02
        lean = 4.0 if k == 2 else 0.0
        w = at(cx, (ya + yb) / 2, (a + b) / 2, 90, 0, 0) @ at(0, 0, 0.03 if k == 2 else 0, 0, lean)
        loft(p, "hu_cold", w, [(b - a, yb - ya, 0.03, -0.012), (b - a, yb - ya, 0.03, 0.012)], n=2)
        for m in range(7):  # the tubes in it show as ribs, up and down again
            u = -(b - a) / 2 + (b - a) * (m + 0.5) / 7
            for s in (-1, 1):
                loft(p, "hu_cold", w @ at(u, 0, s * 0.012, 0 if s > 0 else 180), [(0.050, yb - ya - 0.16, 0.012, 0.0), (0.022, yb - ya - 0.20, 0.008, 0.011)], n=1)
        for v in (ya + 0.02, yb - 0.02):
            bx(p, "hu_frame2", at(cx, v, (a + b) / 2), (0.05, 0.05, b - a), 0.004)
        for v, e in ((ya - 0.10, 1), (yb + 0.075, -1)):
            for z in (a + 0.10, b - 0.10):
                pipe(p, "hu_line", [Vector((cx, v, z)), Vector((cx, v + e * 0.13, z))], 0.013, 6)
    for v in (ya - 0.10, yb + 0.075):
        pipe(p, "hu_line", [Vector((cx, v, za - 0.02)), Vector((cx, v, zb + 0.10))], 0.030, 10)
    for z in (za + 0.02, za + (zb - za) / 3, za + 2 * (zb - za) / 3, zb - 0.02):
        bx(p, "hu_frame", at(cx, (ROOF + 0.10 + yb) / 2 + 0.02, z), (0.055, yb - ROOF - 0.05, 0.055), 0.003)
        for s in (-1, 1):
            pipe(p, "hu_frame2", [Vector((cx + s * 0.43, ROOF + 0.10, z)), Vector((cx, ya + 1.05, z))], 0.020, 7)
            bx(p, "hu_frame2", at(cx + s * 0.43, ROOF + 0.115, z), (0.12, 0.03, 0.10), 0)
        bx(p, "hu_frame2", at(cx, ROOF + 0.115, z), (0.90, 0.03, 0.06), 0)
    pipe(p, "hu_line", [Vector((cx, yb + 0.075, zb + 0.10)), Vector((cx, yb + 0.02, zb + 0.24)), Vector((cx, yb - 0.3, zb + 0.28)), Vector((cx, ROOF + 0.30, zb + 0.28)), Vector((cx + 0.06, ROOF + 0.1, zb + 0.40)), Vector((cx + 0.06, ROOF, zb + 0.40))], 0.030, 9, 0.10)
    pipe(p, "hu_wrap", [Vector((cx, ya - 0.10, zb + 0.10)), Vector((cx - 0.10, ya - 0.12, zb + 0.32)), Vector((cx - 0.34, ya - 0.18, zb + 0.44)), Vector((cx - 0.38, ROOF, zb + 0.44))], 0.050, 10, 0.08)
    gland(cx + 0.06, zb + 0.40)
    gland(cx - 0.38, zb + 0.44, 0.12)
    # Gas for the lock, standing in a rack against the front beam: five of six, for one was taken and not brought back.
    gx, gz, many, apart, gr, gh = LOCK_GAS
    for k in range(many + 1):
        x = gx + k * apart
        spun(p, "hu_frame2", at(x, ROOF + 0.10, gz), [(0, 0), (gr + 0.02, 0), (gr + 0.02, 0.05), (gr + 0.006, 0.05), (gr + 0.006, 0.012), (0, 0.012)], 14)
        if k == 3:
            pipe(p, "hu_line", [Vector((x, ROOF + gh + 0.42, gz + 0.12)), Vector((x, ROOF + gh + 0.30, gz + 0.03)), Vector((x + 0.01, ROOF + gh + 0.14, gz + 0.02))], 0.008, 6, 0.05)
            spun(p, "hu_brass", at(x + 0.01, ROOF + gh + 0.10, gz + 0.02), [(0, 0), (0.016, 0), (0.016, 0.05), (0, 0.05)], 6)
            continue
        spun(p, "hu_gas2" if k == 1 else "hu_gas", at(x, ROOF + 0.115, gz), [(0, 0), (gr, 0.01), (gr, gh - 0.24), (gr * 0.86, gh - 0.12), (gr * 0.40, gh - 0.04), (0.032, gh), (0.032, gh + 0.06), (0, gh + 0.06)], 14)
        spun(p, "hu_brass", at(x, ROOF + gh + 0.20, gz), [(0, -0.03), (0.026, -0.03), (0.026, 0.05), (0.014, 0.06), (0, 0.06)], 8)
        pipe(p, "hu_line", [Vector((x, ROOF + gh + 0.22, gz)), Vector((x, ROOF + gh + 0.30, gz + 0.04)), Vector((x, ROOF + gh + 0.42, gz + 0.12))], 0.008, 6, 0.05)
    x0, x1 = gx - 0.30, gx + many * apart + 0.30
    pipe(p, "hu_line", [Vector((x0 + 0.1, ROOF + gh + 0.42, gz + 0.12)), Vector((x1, ROOF + gh + 0.42, gz + 0.12)), Vector((x1 + 0.10, ROOF + gh + 0.34, gz + 0.12)), Vector((x1 + 0.10, ROOF, gz + 0.12))], 0.018, 8, 0.10)
    gland(x1 + 0.10, gz + 0.12, 0.07)
    for x in (x0, x1):
        bx(p, "hu_frame", at(x, ROOF + 0.98, gz + 0.12), (0.06, 1.80, 0.06), 0.003)
        pipe(p, "hu_frame2", [Vector((x, ROOF + 1.55, gz + 0.14)), Vector((x, ROOF + 0.10, gz + 1.05))], 0.022, 7)
        bx(p, "hu_frame2", at(x, ROOF + 0.05, gz + 0.45), (0.10, 0.10, 1.35), 0.003)
    for y in (ROOF + 0.55, ROOF + 1.30):
        bx(p, "hu_frame", at((x0 + x1) / 2, y, gz + gr + 0.035), (x1 - x0, 0.07, 0.03), 0.003)
        bx(p, "hu_web", at((x0 + x1) / 2 - 0.04, y, gz - gr - 0.006, 0, 0, 0.4), (x1 - x0 + 0.02, 0.05, 0.007), 0)
        for x in (x0, x1):
            bx(p, "hu_web", at(x, y, gz - 0.02), (0.008, 0.05, 2 * gr + 0.10), 0)
    # What it called with. They cut it down for the tube, a hand above the collar where its stays came in; two of those are left.
    ax, az, high, ar = AERIAL
    bx(p, "hu_frame2", at(ax, ROOF + 0.015, az), (0.46, 0.03, 0.46), 0.004)
    bolted(p, at(ax, ROOF + 0.03, az, 0, -90), [(u, v) for u in (-0.17, 0.17) for v in (-0.17, 0.17)], 0.020)
    for e in (0, 90):
        for s in (-1, 1):
            skin(p, "hu_frame2", [[at(ax, ROOF, az, e) @ Vector(c) for c in ((s * ar, 0.03, t), (s * 0.20, 0.03, t), (s * ar, 0.34, t))] for t in (-0.006, 0.006)])
    n, y = 16, ROOF + high
    ring_ = [(math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n)]
    jag = [0.022 * noise.noise(Vector((c * 3, s * 3, 2))) + 0.07 * c for c, s in ring_]  # not sawn straight
    skin(p, "hu_frame", [[Vector((ax + ar * c, h, az + ar * s)) for c, s in ring_] for h in (ROOF + 0.02, ROOF + 0.9, y - 0.45)] + [[Vector((ax + ar * c, y + j, az + ar * s)) for (c, s), j in zip(ring_, jag)], [Vector((ax + (ar - 0.010) * c, y + j, az + (ar - 0.010) * s)) for (c, s), j in zip(ring_, jag)], [Vector((ax + (ar - 0.010) * c, y - 0.30, az + (ar - 0.010) * s)) for c, s in ring_]])
    spun(p, "hu_frame2", at(ax, y - 0.35, az), [(ar, -0.05), (ar + 0.02, -0.05), (ar + 0.02, 0.05), (ar, 0.05)], 16)
    for k, there in enumerate((Vector((-7.0, ROOF + 0.26, -1.9)), Vector((-7.0, ROOF + 0.26, 3.6)), None)):
        a = math.radians((215, 125, 0)[k])
        eye = Vector((ax + 0.115 * math.cos(a), y - 0.35, az + 0.115 * math.sin(a)))
        spun(p, "hu_bright", at(*eye, -math.degrees(a), 0, 0) @ at(0, 0, 0, 0, FACE), [(0.012, -0.008), (0.030, -0.008), (0.030, 0.008), (0.012, 0.008)], 9)
        if there:
            pipe(p, "hu_line", [eye, there], 0.007, 5)
            spun(p, "hu_bright", aim(there, there + (eye - there).normalized() * 0.3), [(0.008, -0.16), (0.018, -0.13), (0.018, 0.13), (0.008, 0.16)], 8)
        else:  # the third was let go, and stands as it sprang back
            pipe(p, "hu_line", [eye, eye + Vector((0.12, -0.06, 0.02)), eye + Vector((0.24, -0.34, 0.10)), eye + Vector((0.20, -0.62, 0.02)), eye + Vector((0.05, -0.66, -0.16)), eye + Vector((0.16, -0.50, -0.26))], 0.007, 5, 0.06)
    # Its lead, capped off with tape.
    pipe(p, "ring_lead", [Vector((ax + 0.02, y - 0.02, az)), Vector((ax + 0.06, y + 0.10, az + 0.02)), Vector((ax + 0.16, y + 0.12, az + 0.04)), Vector((ax + 0.25, y + 0.02, az + 0.05))], 0.016, 8, 0.04)
    spun(p, "hu_web", aim((ax + 0.22, y + 0.06, az + 0.046), (ax + 0.27, y - 0.01, az + 0.052)), [(0, -0.05), (0.021, -0.05), (0.022, 0.05), (0, 0.055)], 9)
    tree = BVHTree.FromBMesh(p.bm)
    lay_on(p, at(cx - 0.02, ya + 0.62, zb - 0.24, -90), "cold", 0.20, 1.0, 0.012, tree=tree)
    return p.done()


def guard_plates():
    """Plates with words, for one post and another, and for the lines; they are each their own, and so not on what is put up four times over."""
    p = Raw("GuardPlates")
    from parasol_deck import tag  # noqa: PLC0415
    x, z, d = HALF[0], HALF[1], DEEP
    tag(p, at(-x - 0.18, 1.72, -z - d + 0.107, 180), "oxygen", 0.16)
    tag(p, at(-x - 0.20, 1.50, -z - d + 0.107, 180), "lockgas", 0.14)
    lay_on(p, at(-x - 0.19, 2.55, -z - d, 180), "post1", 0.13, 1.0, tree=BVHTree.FromPolygons([(-9, 0, -z - d + 0.110), (-6, 0, -z - d + 0.110), (-6, 9, -z - d + 0.110), (-9, 9, -z - d + 0.110)], [(0, 1, 2, 3)]))
    # The lamp by the wire, on an arm from the post, in a hood: MillRingLook lights it.
    a, b = Vector(LAMP[0]), Vector(LAMP[1])
    way = (b - a).normalized()
    turn = aim(a - way, a + way)
    skin(p, "hu_frame2", [[turn @ Vector((u * x_, v, u * z_)) for x_, z_ in ((-0.11, -0.09), (0.11, -0.09), (0.11, 0.09), (-0.11, 0.09))] for u, v in ((0.55, -0.24), (1.0, -0.16), (1.0, 0.05), (0.93, 0.05), (0.93, -0.012))])
    pipe(p, "hu_frame", [Vector((-x - d + 0.06, a.y + 0.30, a.z)), Vector((a.x + 0.05, a.y + 0.30, a.z)), Vector((a.x, a.y + 0.25, a.z)), Vector((a.x, a.y + 0.12, a.z))], 0.024, 8, 0.10)
    pipe(p, "hu_frame", [Vector((-x - d + 0.05, a.y - 0.12, a.z)), Vector((a.x + 0.28, a.y + 0.29, a.z))], 0.015, 7)
    bx(p, "hu_frame2", at(-x - d - 0.008, a.y + 0.09, a.z), (0.016, 0.58, 0.16), 0.003)
    pipe(p, "ring_lead", [Vector((-x - d - 0.02, a.y - 0.10, a.z + 0.05)), Vector((-x - d - 0.04, a.y + 0.20, a.z + 0.05)), Vector((-x - d - 0.12, a.y + 0.335, a.z + 0.02)), Vector((a.x + 0.1, a.y + 0.335, a.z)), Vector((a.x - 0.04, a.y + 0.26, a.z)), Vector((a.x - 0.02, a.y + 0.10, a.z))], 0.010, 6, 0.08)
    # What goes from the roof to beneath the floor: two lines and a cable up the front of the wall beside the post, in clips, off round the shutter's end.
    for k, (r, mat, dx) in enumerate(((0.022, "hu_line", 0.0), (0.016, "hu_line", 0.075), (0.019, "ring_lead", 0.145))):
        u, f = x - 0.42 - dx, -z - 0.155 - 0.008 * k
        pipe(p, mat, [Vector((u, 14.50, f)), Vector((u, 10.0, f)), Vector((u, 9.86, f - 0.06)), Vector((u, 9.48, f - 0.06)), Vector((u, 9.32, f)), Vector((u, 4.95 + 0.06 * k, f)), Vector((u - 0.02, 4.72, f - 0.02)), Vector((u, 4.4, f)), Vector((u, -0.30, f)), Vector((u, -1.30, f)), Vector((u, -1.42, f + 0.05))], r, 8, 0.6)
        spun(p, "hu_frame2", at(u, 14.50, f), [(r + 0.002, -0.10), (r + 0.012, -0.10), (r + 0.012, 0.07), (r + 0.002, 0.07)], 8)
    for k in range(9):
        y = 0.35 + k * 1.52
        bx(p, "hu_frame2", at(x - 0.492, y, -z - 0.115), (0.24, 0.05, 0.10), 0)
        bx(p, "hu_bright", at(x - 0.492, y, -z - 0.186), (0.25, 0.035, 0.008), 0)
    return p.done()


def pipe_ends(name, d):
    """Where the pipes that run along her wall (Pipes in ring.py) leave it again: each turns in through the quilt, and what it goes in by is bolted on.
    The run ends at nought. `d`: which way it was going."""
    p = Raw(name)
    for k, (y, r, mat) in enumerate(((3.62, 0.085, "hu_quilt"), (3.34, 0.050, "hu_line"), (3.18, 0.032, "ring_lead"))):
        x = d * (0.16 + 0.10 * k)
        pipe(p, mat, [Vector((-d * 0.05, y, 0.21)), Vector((x - d * r * 1.4, y, 0.21)), Vector((x - d * r * 0.4, y, 0.21 - r * 0.45)), Vector((x, y, 0.21 - r * 1.4)), Vector((x, y, 0.0))], r, 10 - 2 * k, 0.05)
        spun(p, "hu_frame2", at(x, y, 0.075, 0, FACE), [(r, 0.0), (r + 0.075, 0.0), (r + 0.075, 0.014), (r + 0.012, 0.018), (r + 0.012, 0.045), (r, 0.047)], 14 - 2 * k)
        for i in range((4, 2, 2)[k]):
            a = math.tau * (i + 0.5) / (4, 2, 2)[k]
            nut(p, at(x + (r + 0.045) * math.cos(a), y + (r + 0.045) * math.sin(a), 0.089, 0, FACE), 0.010, "hu_bolt")
    return p.done()


def all_of_it():
    return [guard_post(), guard_edge("GuardEdge", 14.36), guard_edge("GuardEdgeMended", 14.36, True), guard_girt(), guard_hangers(), guard_quilt("SlackQuilt", 21, "slack"), guard_quilt("QuiltWide", 22, "strapped"), guard_quilt("QuiltPatched", 24, "patched"),
            guard_shutter(), guard_bars(), guard_sheet(), guard_porch(), guard_roof(), guard_plates(), pipe_ends("PipesInA", 1), pipe_ends("PipesInB", -1)]


NAMES = ["GuardPost", "GuardEdge", "GuardEdgeMended", "GuardGirt", "GuardHangers", "SlackQuilt", "QuiltWide", "QuiltPatched", "GuardShutter", "GuardBars", "GuardSheet", "GuardPorch", "GuardRoof", "GuardPlates", "PipesInA", "PipesInB"]
