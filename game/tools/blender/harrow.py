"""The *Harrow* from outside: 900 m of mining barge, as she is seen from the Yards, the Kettle, the tender and her own deck.

blender --background --factory-startup --python tools/blender/harrow.py -- <harrow.glb> [folder to leave the bakes in]
Then: python tools/harrow_skin.py <that folder>, which paints the pages. A place in the hall's own space is 24, 10, -100 less than here
(MillYards.SHIP). What may not move, for the game has it there: her side at x 45.7, the deck, the throat, the lance, the port, the reel, the
cold pot, the crew's lock, the tender's line, and the garden's windows.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hullbake  # noqa: E402
import hullnear  # noqa: E402
from hullkit import BIG, FINE, SMALL, Ship, chamfered, soft  # noqa: E402

AXIS = (24.2, 3.9)  # x and y of the long fire's own line, and so of the push
SIDE, FAR = 45.7, 3.0  # the plane of her side where the deck is, and of the other
FRAME = 2.5  # one web frame to the next, all along the hold
random.seed(7)
rnd = random.uniform


# --- forward: the bow and the open hold ----------------------------------------------------------

LOW, TOP, X0, X1 = -16.0, 13.0, 1.0, 45.0
HOLDS, HOLD0, HOLD1 = 8, -431.5, -104.0
PITCH = (HOLD1 - HOLD0) / HOLDS
#: Where plate has been cut out of her for a hundred years, three long bays of it, each from one frame to another as anybody would do it who
#: wants whole plates: from, to, and the strakes that are gone, counted from the gunwale on the far side round under her to the one on the deck
#: side. Her bottom is stripped for less of the way than her sides are.
SKINNED = [(HOLD0 + 13 * FRAME, HOLD0 + 28 * FRAME, set(range(16, 22))), (HOLD0 + 62 * FRAME, HOLD0 + 85 * FRAME, set(range(0, 7)) | set(range(16, 23))), (HOLD0 + 67 * FRAME, HOLD0 + 80 * FRAME, set(range(7, 16))),
           (HOLD0 + 97 * FRAME, HOLD0 + 105 * FRAME, set(range(1, 6)))]
#: What the cutters left on: plate that was let go half cut and bent as it went. From which end of a bay, which strakes, how long, how far it has
#: come round (radians), and whether outward.
CURLED = [(0, 0, (16, 18), 5.2, 1.5, 1), (0, 1, (19, 21), 3.4, 1.0, 1), (0, 1, (16, 17), 6.4, 0.7, -1), (1, 0, (17, 20), 7.0, 1.3, 1), (1, 1, (16, 17), 4.2, 2.0, 1), (1, 1, (20, 22), 5.6, 0.8, 1), (1, 0, (2, 4), 6.6, 1.4, 1), (1, 1, (5, 6), 4.0, 0.9, -1),
          (3, 0, (2, 4), 4.6, 1.5, 1), (3, 1, (1, 2), 3.2, 1.9, 1)]
#: And strips still held at their top end, under the gunwale: which bay, how far along it, which side, how wide, how long, how far bent.
STRIPS = [(0, 0.30, 1, 0.9, 7.5, 0.7), (0, 0.62, 1, 0.5, 4.2, 1.4), (1, 0.18, 1, 1.1, 9.5, 0.5), (1, 0.47, 1, 0.6, 6.0, 1.1), (1, 0.80, 1, 0.8, 11.0, 0.35), (1, 0.35, -1, 0.9, 8.0, 0.8), (3, 0.55, -1, 0.7, 5.0, 1.0)]


#: How strong the lamps in the holds and along the girder are, beside the others of hers.
INSIDE, ALONG = 24000, 26000


def hold_ring():
    """Once round from gunwale to gunwale under her, a strake at a time."""
    side = [TOP - (TOP - LOW - 6) * k / 7 for k in range(8)]
    a = [(X0, y) for y in side] + [(X0 + 2.2, LOW + 2.2)] + [(X0 + 6 + (X1 - X0 - 12) * k / 5, LOW) for k in range(6)] + [(X1 - 2.2, LOW + 2.2)] + [(X1, y) for y in side[::-1]]
    return a


def there(z, k):
    return not any(k in rows and a < z < b for a, b, rows in SKINNED)


def bent(s, root, along, across_, out, long, turn, mat="hull", steps=9, twist=0.0, thick=0.05):
    """A piece of plate still fast along one edge, from `root` (one end of that edge) `across_` (the other end of it from there), that goes on
    `along` and comes round toward `out` as it goes, more and more."""
    root, along, across_, out = Vector(root), Vector(along).normalized(), Vector(across_), Vector(out).normalized()
    at, way, rows = Vector(), 0.0, []
    for k in range(steps + 1):
        u = k / steps
        way = turn * u * u
        lean = across_ * (1 - 0.22 * u) + out * twist * u * u * across_.length
        rows.append((root + at, root + at + lean, along * -math.sin(way) + out * math.cos(way)))
        at = at + (along * math.cos(way) + out * math.sin(way)) * long / steps
    wide, m = across_.length, 4
    for side, stuff in ((1, mat), (-1, "guts")):
        v = [a.lerp(b, i / m) + n * thick / 2 * side for a, b, n in rows for i in range(m + 1)]
        f, uv = [], []
        for k in range(steps):
            for i in range(m):
                q, w = k * (m + 1) + i, m + 1
                c = [q, q + 1, q + 1 + w, q + w]
                nrm = (v[c[1]] - v[c[0]]).cross(v[c[3]] - v[c[0]])
                uvs = [(k * long / steps, i * wide / m), (k * long / steps, (i + 1) * wide / m), ((k + 1) * long / steps, (i + 1) * wide / m), ((k + 1) * long / steps, i * wide / m)]
                if nrm.dot(rows[k][2]) * side < 0:
                    c, uvs = c[::-1], uvs[::-1]
                f.append(tuple(c))
                uv.append(uvs)
        s.put(v, f, stuff, BIG if wide > 2.0 and side > 0 else SMALL, uv, False)
    # The cut edge of it is bright and ragged by a hand's width.
    for k in range(steps):
        for e in (0, 1):
            a, b, n = rows[k][e], rows[k + 1][e], rows[k][2]
            s.put([a - n * thick, b - n * thick, b + n * thick, a + n * thick], [(0, 1, 2, 3)], "edge", SMALL, None, False)
            s.put([a - n * thick, b - n * thick, b + n * thick, a + n * thick], [(3, 2, 1, 0)], "edge", SMALL, None, False)


def left_on(s):
    """Round the bays that were stripped: what was bent back and never taken, and what still hangs by one end."""
    ring = [Vector(p) for p in hold_ring()]
    for n, end, (k0, k1), long, turn, way in CURLED:
        a, b, _ = SKINNED[n]
        p, q = ring[k0], ring[k1]
        o = Vector((-(q - p).y, (q - p).x, 0)).normalized()
        o = o if o.dot(Vector((p.x - 23, p.y + 1, 0))) > 0 else -o
        s.on("Fore" if a < -300 else "Hold")
        bent(s, (p.x, p.y, a if end == 0 else b), (0, 0, 1 if end == 0 else -1), (q.x - p.x, q.y - p.y, 0), o * way, long, turn, twist=0.12 * way)
    for n, u, side, wide, long, turn in STRIPS:
        a, b, _ = SKINNED[n]
        s.on("Fore" if a < -300 else "Hold")
        x, y = (X1, TOP - 0.5) if side > 0 else (X0, TOP - 0.5 if n != 3 else ring[1].y)
        bent(s, (x, y, a + (b - a) * u), (0, -1, 0), (0, 0, wide), (side, 0, 0), long, turn, twist=0.3)


def web(s, z, deep=1.0, thick=0.16, mat="bones", flange=0.45):
    """One frame of her, right round: a plate on edge and a flange along the inside of it."""
    ring = [Vector(p) for p in hold_ring()]
    mid = Vector(((X0 + X1) / 2, 2))
    ins = []
    for k, p in enumerate(ring):
        d = (ring[min(k + 1, len(ring) - 1)] - ring[max(k - 1, 0)]).normalized()
        o = Vector((-d.y, d.x))
        ins.append(p + o * (deep if o.dot(mid - p) > 0 else -deep))
    n = len(ring)
    for line, line2, t in ((ring, ins, thick), (ins, [i + (i - r) * 0.16 for i, r in zip(ins, ring)], flange)):
        v = [(p.x, p.y, z + e * t / 2) for e in (-1, 1) for q in (line, line2) for p in q]
        f = []
        for k in range(n - 1):
            f += [(k, k + 1, n + k + 1, n + k), (2 * n + k, 3 * n + k, 3 * n + k + 1, 2 * n + k + 1), (n + k, n + k + 1, 3 * n + k + 1, 3 * n + k)]
        s.put(v, [q if i % 3 else q for i, q in enumerate(f)], mat, SMALL, None, False)


def hold(s):
    s.on("Hold")
    zs = [HOLD0 + FRAME * k for k in range(int((HOLD1 - HOLD0) / FRAME) + 1)]
    zs[-1] = HOLD1
    for sec, a, b in (("Fore", 0, 64), ("Hold", 64, len(zs) - 1)):
        s.on(sec)
        s.shell(zs[a:b + 1], hold_ring(), there, "hull", "inner")
    bare = [z for z in zs if any(a - 7 < z < b + 7 for a, b, _ in SKINNED)]
    for z in bare:
        s.on("Fore" if z < zs[64] else "Hold")
        web(s, z, 1.5 if round((z - HOLD0) / FRAME) % 4 == 0 else 0.8)
    left_on(s)
    for a, b in ((-284, -212), (-406, -356), (-196, -162)):
        s.on("Fore" if a < -300 else "Hold")
        for x, y in ((X0 + 0.5, 6), (X0 + 0.5, -4), (X1 - 0.5, 6), (X1 - 0.5, -4), (14, LOW + 0.5), (32, LOW + 0.5)):
            for q in range(a, b, 6):  # in lengths, for it is lit where its corners are
                s.beam((x, y, q), (x, y, min(q + 6, b)), 0.35, 0.9, "bones")
    for k in range(HOLDS + 1):
        z = HOLD0 + PITCH * k
        s.on("Fore" if k < 4 else "Hold")
        # Bulkheads between them, folded for stiffness, and the coaming the lids sit on.
        if 0 < k < HOLDS:
            n, v = 15, []
            for y in (LOW + 0.4, TOP - 1.2):
                v += [(X0 + 0.4 + (X1 - X0 - 0.8) * i / n, y, z + (0.7 if (i // 2) % 2 else -0.7)) for i in range(n + 1)]
            f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
            for e, back in ((0, True), (0.25, False)):  # each looks away from the other: inside out they shade each other black
                s.put([(x, y, q + e) for x, y, q in v], [q[::-1] if back else q for q in f], "inner", BIG, None, False)
            s.box(X0, X1, TOP - 1.4, TOP + 0.5, z - 1.0, z + 1.0, "hull", 0.15)
    for x, o in ((X0, -1), (X1, 1)):
        for a, b in ((HOLD0, -399.0), (-399.0, -276.0), (-276.0, -219.0), (-219.0, HOLD1)):
            s.on("Fore" if a < -290 else "Hold")
            # What is left of the gunwale over the bare places is the one long member they had to leave.
            s.box(x - o * 1.3, x + o * 0.55, TOP - 0.5, TOP + 0.45, a, b, "hull", 0.12)
    # Whoever cut there had light to cut by, and nobody took it down: two lamps to each of the open bays, under the gunwale, one
    # either side of the bulkhead in it, looking across her and aft: on to the frames of her other side and the face of the next bulkhead.
    for z, x, o in ((-397, X1, 1), (-378, X1, 1), (-275, X1, 1), (-249, X1, 1), (-188, X0, -1), (-176, X0, -1)):
        s.on("Fore" if z < -290 else "Hold")
        s.work_lamp((x - o * 2.6, 7.4, z), (24 - o * 15, -4.0, z + 24), (x - o * 0.4, TOP - 0.9, z), INSIDE)
    gunwales(s)
    lids(s)
    cargo(s)


def gunwales(s):
    """Along the top of both her sides: a walk with a rail, and what a crew needs on it; and the rubbing strake under it."""
    for a, b in ((-431, -400), (-398, -339), (-321, -277), (-218, -128)):
        s.on("Fore" if a < -290 else "Hold")
        s.walk((X1 + 0.5, TOP + 0.35, a), (X1 + 0.5, TOP + 0.35, b), 1.3, (1, 0, 0))
    for a, b in ((-428, -345), (-318, -280), (-214, -192), (-166, -108)):  # and on the far side one lower down, with its lamps
        s.on("Fore" if a < -290 else "Hold")
        s.walk((X0 - 0.1, 7.4, a), (X0 - 0.1, 7.4, b), 1.3, (-1, 0, 0))
        for z in range(int(a) + 3, int(b), 14):
            s.bulkhead((X0, 9.9, z), (-1, 0, 0), (z // 14) % 4 != 1, 90.0)
        s.ladder((X0, 7.4, a + 2), (X0, TOP + 1.2, a + 2), (-1, 0, 0))
    for a, b in ((-431, -339), (-321, -190), (-168, -128)):
        s.on("Fore" if a < -290 else "Hold")
        s.rail([(X0 - 0.4, TOP + 0.45, a), (X0 - 0.4, TOP + 0.45, b)])
    for a, b in ((-436, -400), (-362, -277), (-218, -106)):
        s.on("Fore" if a < -290 else "Hold")
        s.box(X1 - 0.1, X1 + 0.7, 4.7, 6.0, a, b, "worn", 0.25, BIG)
        for z in range(int(a) + 4, int(b), 10):
            s.box(X1, X1 + 0.5, 3.6, 7.1, z - 0.12, z + 0.12, "hull", kind=SMALL)
    for a, b in ((-436, -276), (-219, -106)):
        s.on("Fore" if a < -290 else "Hold")
        s.box(X0 - 0.7, X0 + 0.1, 4.7, 6.0, a, b, "worn", 0.25, BIG)
    # Fresh lines run aft from the bow along her deck side: a family of four, clamped, one of them lagged. Cut off and capped at the bare place.
    for a, b in ((-430, -400), (-360, -277.5), (-217, -106)):
        s.on("Fore" if a < -290 else "Hold")
        for j, (r, m) in enumerate(((0.32, "pipe"), (0.2, "pipe"), (0.14, "pipe"), (0.42, "lagging"))):
            y = 11.2 - [0, 0.75, 1.25, 2.1][j]
            s.tube([(X1 + 0.55, y, a + j), (X1 + 0.55, y, b - j * 0.8)], r, m)
        z = a + 2
        while z < b:
            s.box(X1, X1 + 0.95, 8.5, 11.7, z - 0.08, z + 0.08, "frame", kind=SMALL)
            z += 5.0
    s.on("Fore")
    for z in (-424, -310):
        s.ladder((X1, LOW + 7, z), (X1, TOP + 1.2, z), (1, 0, 0))
    s.on("Hold")
    for z in (-207, -118):
        s.ladder((X1, LOW + 7, z), (X1, TOP + 1.2, z), (1, 0, 0))
    for sec, z, y in (("Fore", -345, -6), ("Hold", -207.9, -9.2), ("Hold", -121, 1.0)):
        s.on(sec)
        s.door((X1, y, z), (1, 0, 0), lit=z != -345)
    # Her own lamps out on arms, that look back down along her plate; some have gone.
    for z, on in ((-412, 1), (-352, 1), (-292, 1), (-205, 1), (-176, 0), (-134, 1)):
        s.on("Fore" if z < -290 else "Hold")
        s.tube([(X1, TOP + 1.2, z), (X1 + 3.4, TOP + 2.6, z), (X1 + 4.6, TOP + 2.2, z)], 0.12, "frame", kind=SMALL)
        s.flood((X1 + 4.6, TOP + 1.9, z), (X1 - 1, LOW + 3, z + (9 if on else 3)), 5200, 118, bool(on), size=0.9)
    s.on("Fore")
    for z in (-340, -326, -312):  # three of them for her name, out on longer arms and turned back flat on it
        s.tube([(X1, TOP + 1.2, z), (X1 + 5.4, TOP + 3.0, z), (X1 + 7.6, TOP + 2.0, z)], 0.14, "frame", kind=SMALL)
        s.flood((X1 + 7.6, TOP + 1.7, z), (X1, -3.0, z), 9000, 88, True, size=0.9)
    for z, on in ((-420, 1), (-300, 0), (-205, 1), (-140, 1)):
        s.on("Fore" if z < -290 else "Hold")
        s.tube([(X0, TOP + 1.2, z), (X0 - 3.6, TOP + 2.6, z)], 0.12, "frame", kind=SMALL)
        s.flood((X0 - 3.8, TOP + 2.2, z), (X0 + 1, LOW + 4, z + 8), 4200, 115, bool(on), size=0.9)
    # Sea chests of another kind: where the holds are blown clear, each with its scorch.
    s.on("Fore")
    for z in (-415, -330):
        s.vent(X1, -8.6, z, 2.6, 1.8)
    s.on("Hold")
    for z in (-292, -196, -150):
        s.vent(X1, -8.6, z, 2.6, 1.8)
    for z in (-411, -308, -207, -133):
        s.on("Fore" if z < -300 else "Hold")
        s.vent(X0, -8.6, z, 2.6, 1.8, -1)
    for sec, z0, z1, y0, y1, tone in (("Fore", -360, -352, -9.6, -3.4, 0), ("Fore", -296, -284, -6.4, 0.2, 0.5), ("Fore", -437, -428, -3, 0.4, 0), ("Hold", -212, -199, -6.6, 3.4, 1.0), ("Hold", -139, -127, -9.8, -6.6, 0), ("Hold", -169, -163, 0.2, 3.4, 0.0)):
        s.on(sec)
        s.doubler(X1, z0, z1, y0, y1, "hull", 1, tone)
    for sec, z0, z1, y0, y1, tone in (("Fore", -390, -362, -6.6, 0.2, 1.0), ("Fore", -330, -318, -3.4, 3.2, 0), ("Hold", -160, -141, -9.8, -3.2, 0.0)):
        s.on(sec)
        s.doubler(X0, z0, z1, y0, y1, "hull", -1, tone)


def lids(s):
    """Three to a hold. On, askew, stacked two high on the next, or gone."""
    # hold: what became of its three
    now = {0: "aaa", 1: "a-b", 2: "---", 3: "sts", 4: "---", 5: "aab", 6: "a-a", 7: "aaa"}
    for k in range(HOLDS):
        s.on("Fore" if k < 4 else "Hold")
        z0, w = HOLD0 + PITCH * k + 1.2, (PITCH - 2.4) / 3
        for j, c in enumerate(now[k]):
            if c == "-":
                continue
            for q in range({"s": 2, "t": 3}.get(c, 1)):
                a = z0 + w * j + 0.12 + 0.7 * q * (-1) ** (j + q)
                x = 0.55 * q * (1 if j % 2 else -1) + (0.8 if c == "b" else 0)
                lid(s, X0 + 1.0 + x, X1 - 1.0 + x, TOP + 0.5 + q * 2.7, a, a + w - 0.24, k * 3 + j + q)
    s.on("Fore")
    # One leans in the hold it fell in when its last lug went.
    s.slab([(5, LOW + 1.5, -336), (30, LOW + 1.5, -336), (30, 6.5, -328), (5, 6.5, -328)], 1.8, "lid")


def lid(s, x0, x1, y, z0, z1, n):
    s.box(x0, x1, y, y + 2.1, z0, z1, "lid", 0.35)
    m = (z0 + z1) / 2
    for i in range(7):  # the ribs across the top of it, and the lugs it is lifted by
        x = x0 + 2.2 + (x1 - x0 - 4.4) * i / 6
        s.box(x - 0.14, x + 0.14, y + 2.0, y + 2.62, z0 + 0.7, z1 - 0.7, "lid", kind=SMALL)
    for x in (x0 + 4.5, x1 - 4.5):
        for z in (z0 + 2.4, z1 - 2.4):
            s.box(x - 0.4, x + 0.4, y + 2.0, y + 3.1, z - 0.12, z + 0.12, "ochre", kind=SMALL)
    for x, o in ((x0, -1), (x1, 1)):  # dogs that hold it down
        for z in (z0 + 1.5, m, z1 - 1.5):
            s.box(x - 0.1 * o, x + 0.35 * o, y - 0.9, y + 1.1, z - 0.22, z + 0.22, "worn", kind=SMALL)
    if n % 4 == 1:
        s.box(x0 + 9, x0 + 11, y + 2.1, y + 2.5, m - 1, m + 1, "worn", 0.1, SMALL)


def cargo(s):
    """What she was for. Metal in cast bars, stacked and lashed where it can be seen, and not much of it left."""
    s.on("Fore")
    rng = random.Random(3)
    for x in range(6, 40, 5):
        for z in range(-349, -313, 5):
            high = rng.choice([0, 0, 1, 2, 3, 4, 5, 5]) if z < -326 else rng.choice([0, 0, 0, 1, 1])
            for q in range(high):
                s.box(x + 0.15, x + 4.6, LOW + 0.8 + q * 2.2, LOW + 2.8 + q * 2.2, z + 0.1, z + 4.5, "ingot", 0.25, BIG)
    for x in (12, 27):
        s.box(x, x + 9, LOW + 0.6, LOW + 5.6, -384, -376, "ingot", 0.3)
    s.on("Hold")
    for x, z in ((8, -186), (14, -184), (30, -188), (34, -176)):
        s.box(x, x + 5, LOW + 0.8, LOW + 4.6, z, z + 5, "ingot", 0.25)


def bow(s):
    s.on("Fore")

    def cut(z, low, x0=X0, x1=X1, top=TOP):
        c = min(6.0, (top - low) * 0.4)
        return z, soft([(x0 + c * 0.4, low + c * 0.4), (x0 + c, low), (x1 - c, low), (x1 - c * 0.4, low + c * 0.4), (x1, low + c), (x1, top), (x0, top), (x0, low + c)], 0.6, 2)
    s.loft([cut(-452, 1.5, X0 + 2.5, X1 - 2.5, TOP - 0.6), cut(-451, 0.6, X0 + 1.6, X1 - 1.6), cut(-447, -3.4, X0 + 0.4, X1 - 0.4), cut(-442, -8.0), cut(-437, -12.6), cut(HOLD0, LOW)], "hull")
    # Four knees to push with, faced with blocks, and the blocks worn hollow where the tugs, and the rocks before them, bore on them.
    for x, wide in ((7.5, 4.0), (17.0, 2.0), (29.0, 2.0), (38.5, 4.0)):
        low, high = (-3.5, 20.5) if wide > 3 else (0.5, 15.5)
        s.box(x - wide / 2, x + wide / 2, low, high, -455.4, -451.4, "hull", 0.5)
        s.slab([(x, high - 0.4, -451.6), (x, high - 0.4, -454.6), (x, low + 1, -454.6), (x, low - 1.5, -444)], wide * 0.35, "hull")
        n = 9 if wide > 3 else 6
        for k in range(n):
            y0 = low + 0.4 + (high - low - 0.8) * k / n
            if (k, wide) in ((3, 4.0),) and x > 20:
                continue  # one is gone, and its bolts are there
            s.box(x - wide * 0.42, x + wide * 0.42, y0 + 0.06, y0 + (high - low - 0.8) / n - 0.06, -456.3 + 0.35 * math.sin(k * 0.9), -455.3, "rubber", 0.18, SMALL)
    # Between them, what is left of the drive she was built with: one great ring let into her, and blank plate welded over the hole.
    c, z = (23.0, 5.6), -452.0
    s.ring((*c, z - 1.2), (0, 0, 1), 10.4, 3.2, 1.7, "old", 64)
    s.ring((*c, z - 2.4), (0, 0, 1), 9.3, 1.0, 0.7, "worn", 64)
    for k in range(24):
        q = k * math.tau / 24
        a = Vector((c[0] + 10.4 * math.cos(q), c[1] + 10.4 * math.sin(q), z - 1.2))
        o = Vector((math.cos(q), math.sin(q), 0))
        if k not in (5, 6, 17):
            s.beam(a + o * 0.7 + Vector((0, 0, -1.7)), a + o * 0.7 + Vector((0, 0, 1.4)), 0.7, 0.7, "old", SMALL, o)
    s.turned((*c, z - 1.0), (0, 0, -1), [(8.9, 0), (8.6, 0.5), (4.5, 0.9), (0, 1.05)], "blank", 48)
    for k in range(3):
        q = k * math.pi / 3 + 0.2
        o = Vector((math.cos(q), math.sin(q), 0)) * 9.6
        s.beam(Vector((*c, z - 2.0)) - o, Vector((*c, z - 2.0)) + o, 0.5, 0.9, "hull", SMALL, Vector((0, 0, 1)))
    for k, (x, y) in enumerate(((13.1, 15.6), (33.0, 14.9), (34.6, -2.0))):  # its leads, cut off short
        s.tube([(x, y, z + 1), (x, y, z - 1.4 - 0.5 * k), (x + 0.6, y - 0.9, z - 2.4 - 0.5 * k)], 0.4, "rubber")
    # The fore deck: bollards in pairs, two winches, and the cable locker with its pipes going down through her.
    s.box(X0 + 1, X1 - 1, TOP - 0.2, TOP + 0.5, -450.5, HOLD0, "deck", 0.1)
    for x in (4.5, 41.5):
        for z in (-446.5, -437.5):
            for d in (-0.9, 0.9):
                s.turned((x, TOP + 0.5, z + d), (0, 1, 0), [(0.42, 0), (0.42, 1.25), (0.58, 1.3), (0.58, 1.55), (0, 1.6)], "worn", 14, SMALL)
            s.box(x - 0.8, x + 0.8, TOP + 0.45, TOP + 0.65, z - 1.8, z + 1.8, "frame", kind=SMALL)
    for x in (12.0, 34.0):
        s.turned((x - 2.6, TOP + 2.2, -441), (1, 0, 0), [(0, 0), (1.5, 0), (1.5, 0.25), (0.7, 0.3), (0.7, 4.9), (1.5, 4.95), (1.5, 5.2), (0, 5.2)], "worn", 20, BIG)
        s.turned((x - 2.0, TOP + 2.2, -441), (1, 0, 0), [(0.7, 0), (1.15, 0.05), (1.15, 3.9), (0.7, 3.95)], "rope", 18, BIG)
        for d in (-3.0, 3.0):
            s.box(x + d - 0.25, x + d + 0.25, TOP + 0.4, TOP + 3.0, -442.3, -439.7, "frame", 0.1, SMALL)
        s.box(x + 3.3, x + 5.2, TOP + 0.5, TOP + 2.6, -442, -440, "ochre", 0.2, SMALL)
    s.box(18, 28, TOP + 0.4, TOP + 4.6, -447, -437, "crew", 0.5)
    s.door((28, TOP + 0.5, -441.5), (1, 0, 0), wide=1.0)
    for x in (20.5, 25.5):
        s.tube([(x, TOP + 4.4, -443), (x, TOP + 6.0, -443), (x, TOP + 6.4, -444.0), (x, TOP + 6.0, -445.0)], 0.35, "frame")
    s.rail([(X0 + 1.2, TOP + 0.5, HOLD0), (X0 + 1.2, TOP + 0.5, -450), (6, TOP + 0.5, -450)])
    s.rail([(40.0, TOP + 0.5, -450), (X1 - 1.2, TOP + 0.5, -450), (X1 - 1.2, TOP + 0.5, HOLD0)])
    s.rail([(19, TOP + 0.5, -450.2), (27, TOP + 0.5, -450.2)])
    for x, o in ((X1, 1), (X0, -1)):  # hawse holes, one each side, lipped, and a chain still hanging from hers
        s.ring((x + 0.2 * o, 6.5, -444), (1, 0, 0), 1.1, 0.9, 0.5, "worn", 20)
        s.turned((x + 0.05 * o, 6.5, -444), (o, 0, 0), [(0.95, 0), (0, 0.02)], "dark", 16, SMALL)
        s.stain((x, 6.0, -444), (o, 0, 0), 2.0, 9.0, much=0.7)
    p = [Vector((X1 + 0.6, 6.2 - 0.42 * k, -444 + 0.05 * math.sin(k))) for k in range(26)]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        s.beam(a + Vector((0, 0.1, 0)), b - Vector((0, 0.1, 0)), 0.34 if k % 2 else 0.12, 0.12 if k % 2 else 0.34, "worn")
    s.lattice((23, TOP + 4.4, -438.5), (23, TOP + 19, -438.5), 1.0, "frame", 0.09, 0.04)
    s.beacon((23, TOP + 19, -438.5), 700)
    s.tube([(20, TOP + 15, -438.5), (26, TOP + 15, -438.5)], 0.08, "frame")
    s.flood((20.2, TOP + 14.8, -438.7), (14, TOP, -447), 5200, 110)
    s.flood((25.8, TOP + 14.8, -438.3), (30, TOP + 2, -418), 6000, 105)
    for x, y in ((12.2, 13.2), (33.8, 13.2)):  # one each side on the face of her, down over the ring
        s.flood((x, y, -455.6), (23, 3, -453), 2600, 125, x < 20, (x, y + 0.6, -452), 0.7)


def gantry(s, z=-330.0, y=TOP + 0.9, high=26.0):
    """A crane that runs along her on two rails, over whatever is stowed, and stopped where it was, with a lid half lifted."""
    s.on("Fore")
    x0, x1, top = X0, X1, y + high
    for a, b in ((-431, -277), (-218, -106)):
        s.on("Fore" if a < -290 else "Hold")
        for x in (x0 + 0.2, x1 - 0.2):
            s.box(x - 0.18, x + 0.18, TOP + 0.4, TOP + 0.85, a, b, "worn", kind=SMALL)
    s.on("Fore")
    for x, o in ((x0, -1), (x1, 1)):
        for d in (-1, 1):
            s.box(x - 0.8, x + 0.8, y + 1.6, y + 3.0, z + d * 7.4 - 0.8, z + d * 7.4 + 0.8, "ochre", 0.1, SMALL)
            s.beam((x, y + 2.5, z + d * 7.4), (x, top - 1.5, z + d * 3.0), 1.5, 1.7, "ochre", BIG, Vector((1, 0, 0)))
            for q in (-2.4, -0.8, 0.8, 2.4):  # the wheels it goes on
                s.turned((x - 0.35, y + 0.55, z + d * 7.4 + q), (1, 0, 0), [(0, 0), (0.62, 0), (0.62, 0.7), (0, 0.7)], "worn", 12, SMALL)
            s.box(x - 0.6, x + 0.6, y + 0.8, y + 1.9, z + d * 7.4 - 3.4, z + d * 7.4 + 3.4, "ochre", 0.15)
        s.beam((x, y + 11, z - 5.8), (x, y + 11, z + 5.8), 0.9, 1.1, "ochre", BIG)
        s.tube([(x, y + 11, z - 5.8), (x, top - 2, z + 3.2)], 0.3, "ochre")
    for d in (-3.0, 3.0):
        s.box(x0 - 7, x1 + 11, top - 1.8, top + 1.4, z + d - 0.8, z + d + 0.8, "ochre", 0.12)
        s.rail([(x0 - 7, top + 1.4, z + d * 1.24), (x1 + 11, top + 1.4, z + d * 1.24)])
    for x in (x0 - 6.5, x1 + 10.5):
        s.box(x - 0.5, x + 0.5, top - 1.4, top + 1.0, z - 3.8, z + 3.8, "ochre", 0.1)
    # The trolley and the house for its ropes, the man's cab under it, and four falls to a spreader that has let one corner go.
    s.box(26, 35, top + 1.6, top + 6.2, z - 4.4, z + 4.4, "crew", 0.35)
    s.box(25, 36, top + 1.3, top + 1.75, z - 5, z + 5, "frame", kind=BIG)
    s.door((35, top + 1.7, z + 2), (1, 0, 0))
    for k in range(3):
        s.box(27.2 + k * 2.4, 28.8 + k * 2.4, top + 6.1, top + 6.9, z - 2, z + 2, "frame", 0.1, SMALL)
    s.box(36.5, 40.0, top - 5.2, top - 2.0, z + 3.9, z + 7.4, "crew", 0.25)
    s.box(36.8, 40.05, top - 4.4, top - 2.7, z + 4.2, z + 7.45, "glass", 0.05, SMALL)
    drop = [(27.0, -2.5), (34.0, -2.5), (27.0, 2.5), (34.0, 2.5)]
    foot = [Vector((25.0, 4.6, z - 4.0)), Vector((37.0, 5.2, z - 4.0)), Vector((25.0, 4.9, z + 4.0)), Vector((37.0, 7.4, z + 4.4))]
    for (x, q), f in zip(drop, foot):
        s.tube([(x, top + 1.4, z + q), f + Vector((0, 1.4, 0))], 0.06, "rope")
    s.beam(foot[0] + Vector((0, 1, 0)), foot[1] + Vector((0, 1, 0)), 0.8, 1.0, "ochre", BIG)
    s.beam(foot[2] + Vector((0, 1, 0)), foot[3] + Vector((0, 1, 0)), 0.8, 1.0, "ochre", BIG)
    s.beam((31, 5.9, z - 4), (31, 7.2, z + 4.2), 0.8, 0.8, "ochre")
    s.ladder((x1 + 0.8, y + 2, z + 7.0), (x1 + 0.8, top + 1.4, z + 3.2), (1, 0, 0.0))
    s.beacon((x0 - 5, top + 1.5, z), 800)
    for x, on in ((10, 1), (22, 0), (41, 1), (x1 + 9, 1)):
        s.flood((x, top - 2.2, z - 3.0), (x - 1 if x < 45 else X1, TOP - 9, z - 7 if x < 45 else z - 14), 7000, 105, bool(on), (x, top - 1.6, z - 3.0), 0.9)
    s.sign("four", (19, top - 0.2, z - 3.82), (-1, 0, 0), (0, 1, 0), 1.3)


def berth(s, z=-152.0, x=X1, y=-4.0):
    """Where the tender should be: two arms, open, and the collar her hatch goes up to."""
    s.on("Hold")
    for d in (-1, 1):
        a = z + d * 13
        s.box(x, x + 1.2, y + 5, y + 12, a - 2.4, a + 2.4, "hull", 0.3)
        s.lattice((x + 0.6, y + 9.5, a), (x + 13, y + 12, a), 1.7, "ochre", 0.26, 0.1)
        s.tube([(x + 0.6, y + 5.5, a), (x + 9.5, y + 10.4, a)], 0.32, "worn")
        s.tube([(x + 13, y + 12, a), (x + 18.2, y + 4, a)], 0.55, "ochre")
        s.turned((x + 13, y + 12, a - 0.8), (0, 0, 1), [(0, 0), (1.1, 0), (1.1, 1.6), (0, 1.6)], "worn", 14, SMALL)
        s.box(x + 17, x + 19.6, y - 1.6, y + 4.2, a - 1.6, a + 1.6, "rubber", 0.4)
        s.flood((x + 12.6, y + 10.6, a - d * 1.2), (x + 2, y + 1, z), 3000, 100, d > 0, size=0.7)
    s.box(x - 0.1, x + 0.35, y - 3.4, y + 7.4, z - 6.5, z + 6.5, "hull", 0.12)
    s.ring((x + 1.1, y + 2, z), (1, 0, 0), 2.4, 2.4, 0.8, "worn", 32)
    s.ring((x + 2.2, y + 2, z), (1, 0, 0), 2.0, 0.6, 0.35, "rubber", 32)
    s.turned((x + 0.3, y + 2, z), (1, 0, 0), [(2.1, 0), (1.9, 0.25), (0, 0.3)], "door", 24, SMALL)
    for q in range(8):
        t = q * math.tau / 8 + 0.2
        s.box(x + 0.3, x + 1.6, y + 2 + 2.95 * math.sin(t) - 0.25, y + 2 + 2.95 * math.sin(t) + 0.25, z + 2.95 * math.cos(t) - 0.25, z + 2.95 * math.cos(t) + 0.25, "frame", kind=SMALL)
    s.tube([(x + 0.4, y + 6.4, z + 4), (x + 1.6, y + 6.4, z + 4), (x + 2.6, y + 4.0, z + 3.4), (x + 2.4, y - 1.0, z + 3.7), (x + 1.0, y - 3.0, z + 4.6)], 0.16, "rubber", 6, SMALL)
    s.walk((x + 0.3, y - 2.2, z - 6), (x + 0.3, y - 2.2, z + 6), 1.6, (1, 0, 0))
    s.sign("berth", (x + 0.38, y + 5.6, z - 3.8), (0, 0, -1), (0, 1, 0), 0.9)
    s.stain((x + 0.35, y + 0.5, z), (1, 0, 0), 6, 7, (0, 0, 1), 0.5)


# --- amidships: the works -----------------------------------------------------------------------

def section(low=-14.0, side=31.0, top=43.5, x0=FAR, lean=9.0):
    """Across the works: a flat side where the deck is, shoulders that slope as the hall's own roof does, and a crown."""
    return soft([(x0 + 7, low), (SIDE - 7, low), (SIDE, low + 8), (SIDE, side), (SIDE - lean, top), (x0 + lean, top), (x0, side), (x0, low + 8)], 0.8, 2)


def works(s, z0=-104.0, z1=3.0):
    s.on("Works")
    s.loft([(z0, section()), (z1, section())], "works")
    # Web frames stand out of the shoulders and the crown, a deep one and then a shallow one.
    for k in range(14):
        z, t, d = z0 + 1.6 + k * 8, 0.45 if k % 2 == 0 else 0.22, 1.3 if k % 2 == 0 else 0.7
        e = d * 1.25  # on the side the sun is on they were built deeper, to keep it off the plate
        a = [(FAR - e, 17.2), (FAR - e, 31 + d * 0.3), (FAR + 9 - d * 0.3, 43.5 + d), (SIDE - 9 + d * 0.3, 43.5 + d), (SIDE + d * 0.35, 31 + d * 0.5), (SIDE - 0.4, 30), (SIDE - 9.4, 42.6), (FAR + 9.4, 42.6), (FAR + 0.6, 30.6), (FAR + 0.6, 16.0)]
        s.loft([(z - t, a), (z + t, a)], "works", True, BIG)
        if k % 2 == 0:
            s.slab([(FAR - e, 17.4, z), (FAR + 0.3, 17.4, z), (FAR + 0.3, 13.0, z)], t * 2, "works", SMALL)
    forward_face(s, z0)
    deck_side(s)
    sunny_side(s)
    roof(s)
    stores(s)
    thrower(s)


def forward_face(s, z0):
    """From the lids of the hold up to the roof: the works come down to it in one long slope, with the stair that everybody took."""
    s.loft([(z0 - 24, soft(chamfered(8, 38, 3, 13.4, 1), 0.4, 1)), (z0 - 21, soft(chamfered(8, 38, 3, 17.5, 1.5), 0.4, 1)), (z0 + 0.5, soft(chamfered(8, 38, 3, 38, 6), 0.4, 1))], "works")
    up = lambda z: 17.6 + (z - (z0 - 21)) * (38 - 17.5) / 21.5
    for x, w in ((14.0, 1.1),):
        for d in (-w, w):
            s.beam((x + d, up(z0 - 20.5) + 0.35, z0 - 20.5), (x + d, up(z0) + 0.35, z0), 0.12, 0.35, "frame")
            s.rail([(x + d, up(z0 - 20.5) + 0.4, z0 - 20.5), (x + d, up(z0) + 0.4, z0)])
        for k in range(70):
            z = z0 - 20.5 + 20.5 * k / 70
            s.box(x - w, x + w, up(z) + 0.3, up(z) + 0.36, z, z + 0.26, "grate", kind=SMALL)
    s.door((14, 13.6, z0 - 24), (0, 0, -1), lit=True, wide=1.4, high=2.4)
    s.door((30, 13.6, z0 - 24), (0, 0, -1), lit=False)
    # A pair of wide doors for what went from the works to the hold, one of them jammed half across.
    s.box(18, 28, 13.5, 17.2, z0 - 24.15, z0 - 23.8, "door", 0.1)
    s.box(21, 27.5, 13.6, 17.0, z0 - 24.35, z0 - 24.1, "worn", 0.08)
    s.box(16.5, 29.5, 17.2, 17.8, z0 - 25.4, z0 - 23.8, "frame", 0.1, SMALL)
    for k, x in enumerate((20.0, 25.5, 33.5)):
        z = z0 - 12
        s.box(x - 1.6, x + 1.6, up(z) - 0.5, up(z) + 1.9, z - 2, z + 2, "frame", 0.3)
        for q in range(5):
            s.slab([(x - 1.5, up(z) + 0.1 + q * 0.34, z - 2.08), (x + 1.5, up(z) + 0.1 + q * 0.34, z - 2.08), (x + 1.5, up(z) - 0.12 + q * 0.34, z - 2.4), (x - 1.5, up(z) - 0.12 + q * 0.34, z - 2.4)], 0.05, "frame", SMALL)
        s.stain((x, up(z) - 1, z - 2), (0, 0.72, -0.7), 3.2, 9, (0, -0.7, -0.72), 1.0)
    s.flood((14, up(z0 - 2) + 4.5, z0 - 2), (15, up(z0 - 14), z0 - 13), 2600, 110, True, (14, up(z0 - 2), z0 - 1), 0.7)
    s.flood((26, 19.6, z0 - 26), (24, 13, z0 - 31), 3400, 120, True, (26, 18, z0 - 24), 0.7)
    s.sign("hall4", (34.0, up(z0 - 5.5) + 0.12, z0 - 5.5), (-1, 0, 0), (0, 0.69, 0.725), 3.4)


def deck_side(s):
    """The side the deck is on. Above it a heavy brow with lamps under that rake down the plate; in the middle the throat and the lance, and round
    them nothing, for nobody was let near; and everything that serves it crowded into the two ends."""
    brow_y = 27.2
    for a, b in ((-103, 2.4),):
        s.loft([(z, [(SIDE - 0.3, brow_y), (SIDE + 2.6, brow_y + 0.5), (SIDE + 2.9, brow_y + 0.9), (SIDE + 2.9, brow_y + 1.8), (SIDE - 0.3, brow_y + 3.4)]) for z in (a, b)], "works")
        k = a + 3.5
        while k < b:
            s.slab([(SIDE, brow_y + 0.1, k), (SIDE + 2.6, brow_y + 0.5, k), (SIDE, brow_y - 2.4, k)], 0.16, "works", SMALL)
            k += 5.0
        s.rail([(SIDE + 2.8, brow_y + 1.8, a), (SIDE + 2.8, brow_y + 1.8, b)])
        for y, r, m in ((brow_y + 2.6, 0.34, "lagging"), (brow_y + 3.35, 0.2, "pipe"), (brow_y + 2.45, 0.16, "pipe")):
            s.tube([(SIDE + 1.0 + r * 1.5, y, a + 1), (SIDE + 1.0 + r * 1.5, y, b + 3)], r, m)
    for k, z in enumerate((-97, -85, -73, -62, -49, -38, -27, -15, -4)):
        s.flood((SIDE + 2.1, brow_y - 0.2, z), (SIDE - 2.2, 9, z + 1.5), 2400, 112, k not in (2, 6), (SIDE + 1.6, brow_y + 0.4, z), 0.7)
    # By the lock too, on arms of their own, for her brow ends short of it.
    for z in (7.0, 17.0):
        s.on("Stay")
        for q in (-0.5, 0.5):
            s.tube([(SIDE - 0.1, 29.0, z + q), (SIDE + 1.7, 27.75, z + q * 0.6)], 0.12, "frame", kind=SMALL)
        s.box(SIDE - 0.1, SIDE + 0.16, 28.5, 29.4, z - 0.9, z + 0.9, "frame", 0.04, SMALL)
        s.box(SIDE + 1.4, SIDE + 2.0, 27.55, 27.85, z - 0.55, z + 0.55, "frame", 0.05, SMALL)
        s.flood((SIDE + 2.1, 27.2, z), (SIDE - 2.2, 9, z + 1.5), 2400, 112, True, (SIDE + 1.7, 27.6, z), 0.8)
        s.tube([(SIDE + 0.1, 29.3, z), (SIDE + 0.1, 30.4, z), (SIDE + 0.1, 30.4, 3.0)], 0.06, "rubber", 6, SMALL)
    s.on("Works")
    for a, z in ((-92, -19.5), (-11.5, 20)):  # under the deck: its own lamps, on the plate and what hangs there
        s.rail([(51.7, 10, a), (51.7, 10, z)])
        for i in range(int((z - a) / 12)):
            k = a + 6 + i * 12
            s.on("Stay")  # whoever stands at her side sees them too: UNDER in mill/mill_rock.gd says which burn
            s.flood((50.6, 7.6, k), (SIDE - 1.5, -4, k), 1000, 120, (i + int(a)) % 3 != 1, size=0.45)
            s.on("Works")
    # The wall and the deck themselves are the ones whoever stands there has round them, made plain; and so is all that is bolted to the deck,
    # which is a piece of its own, for beside the ship herself the true ones are there to be seen.
    s.on("Deck")
    for z0, z1, y0, y1 in ((-92, -59.3, 4, 30), (-59.3, -52.7, 4, 11.2), (-59.3, -52.7, 17.8, 30), (-52.7, 20, 4, 30)):
        s.box(SIDE - 0.2, SIDE + 0.03, y0, y1, z0, z1, "guts", kind=BIG)
    s.turned((SIDE - 0.1, 14.5, -56), (1, 0, 0), [(3.4, 0), (0, 0.05)], "dark", 40, SMALL)
    hullnear.stand(s, "wall", 0.42)
    gratings(s)
    runs_aft(s)
    s.on("Kit")
    hullnear.stand(s, "kit", 0.6, ("reel_Jib", "reel_Foot"))
    s.lattice((50.5, 11.5, -32), (62.5, 14.2, -32), 0.5, "ochre", 0.07, 0.03)
    s.on("Works")
    # Forward end: the trunk for the hold's lines, the stair up it, doors at three heights, and the vents of the forward mill, black beneath.
    s.box(SIDE, 47.8, -5, 27.4, -103, -98.6, "works", 0.3)
    for y in (-2.0, 3.6, 21.4):
        s.door((47.8, y, -100.8), (1, 0, 0), lit=y != 3.6)
        s.walk((47.8, y - 0.02, -103), (47.8, y - 0.02, -96.5), 1.2, (1, 0, 0))
    s.ladder((47.8, -2.0, -97.2 - 1.7), (47.8, 27.4, -97.2 - 1.7), (1, 0, 0))
    for j, (r, m) in enumerate(((0.45, "lagging"), (0.3, "pipe"), (0.3, "pipe"), (0.18, "pipe"))):
        z = -97.6 + [0, 1.0, 1.75, 2.4][j]
        s.tube([(46.3, 27.4, z), (46.3, 1.5 - j * 0.7, z), (46.3, 0.6 - j * 0.7, z - 0.9), (46.3, 0.6 - j * 0.7, -106 + j)], r, m)
    for y in range(3, 27, 3):
        s.box(SIDE, 46.9, y - 0.1, y + 0.1, -98.3, -94.8, "frame", kind=SMALL)
    # Below the deck: frames show at every other one, big plain plate between, two hatches and the mended place.
    for k in range(13):
        z = -92 + k * 8
        s.box(SIDE - 0.1, SIDE + 0.42, -5.6, 3.9, z - 0.14, z + 0.14, "works", kind=SMALL)
        s.box(SIDE + 0.3, SIDE + 0.46, -5.6, 3.9, z - 0.42, z + 0.42, "works", kind=SMALL)
    s.doubler(SIDE, -51.6, -28.4, -5.4, 2.2, "works", 1, 1.0)
    s.doubler(SIDE, -75.5, -68.5, -2.2, 1.0, "works")
    for z in (-79.8, -8.0):
        s.box(SIDE, SIDE + 0.3, -1.6, 2.4, z - 2.4, z + 2.4, "door", 0.12)
        s.box(SIDE, SIDE + 0.45, 2.3, 2.7, z - 2.7, z + 2.7, "frame", kind=SMALL)
        for q in (-1.8, 1.8):
            s.box(SIDE + 0.2, SIDE + 0.5, -1.2, 2.0, z + q - 0.1, z + q + 0.1, "frame", kind=SMALL)
    s.vent(SIDE, -0.4, -62.2, 3.0, 2.0, stain=8.0)
    s.vent(SIDE, 0.4, -20.2, 2.4, 1.6, stain=8.0)
    s.sign("other", (SIDE + 0.12, -1.0, -40.0), (0, 0, -1), (0, 1, 0), 4.6)


def runs_aft(s):
    """What the works send the garden, along the wall by the lock and then under her windows: water, warmth and power. It ends where each was
    wanted, in a box."""
    s.on("Stay")

    def bits(line, step=2.0):  # with a corner every two metres, for lamplight is kept at the corners
        out = [Vector(line[0])]
        for a, b in zip(line, line[1:]):
            a, b = Vector(a), Vector(b)
            n = max(1, round((b - a).length / step))
            out += [a.lerp(b, i / n) for i in range(1, n + 1)]
        return out

    def bent_round(line, r=0.5):
        out = [Vector(line[0])]
        for a, b, c in zip(line, line[1:], line[2:]):
            a, b, c = Vector(a), Vector(b), Vector(c)
            u, w = (a - b).normalized() * r, (c - b).normalized() * r
            out += [b + u * (1 - q) ** 2 + w * q * q for q in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        return out + [Vector(line[-1])]
    x = SIDE + 0.85
    for r, high, low, turn, start, end, mat in ((0.24, 15.1, 12.35, 20.1, 3.2, 34.8, "lagging"), (0.15, 14.35, 11.7, 19.65, 5.6, 31.6, "pipe")):
        s.tube(bits(bent_round([(x, high, start), (x, high, turn), (x, low, turn), (x, low, end), (SIDE, low, end)])), r, mat, 16, SMALL)
        for z in (end,):
            s.turned((SIDE + 0.02, low, z), (1, 0, 0), [(r * 2.1, 0), (r * 2.1, 0.1), (r * 1.2, 0.14), (r * 1.2, 0.3)], "worn", 12, SMALL)
    # The tray: a floor, two lips and what lies in it.
    for (y0, a, y1, b) in ((13.6, 4.4, 13.6, 19.2), (13.6, 19.2, 10.95, 19.2), (10.95, 19.2, 10.95, 33.2)):
        n = max(1, round((abs(b - a) + abs(y1 - y0)) / 2.0))
        for i in range(n):
            q, w = (y0 + (y1 - y0) * i / n, a + (b - a) * i / n), (y0 + (y1 - y0) * (i + 1) / n, a + (b - a) * (i + 1) / n)
            if y0 == y1:
                s.box(SIDE + 0.45, SIDE + 1.0, y0 - 0.05, y0, q[1], w[1], "frame", kind=SMALL)
                s.box(SIDE + 0.95, SIDE + 1.0, y0 - 0.05, y0 + 0.16, q[1], w[1], "frame", kind=SMALL)
            else:
                s.box(SIDE + 0.45, SIDE + 0.5, w[0], q[0], a - 0.3, a + 0.3, "frame", kind=SMALL)
        for k in range(3):
            o = SIDE + 0.56 + k * 0.15
            s.tube(bits([(o, y0 + 0.07, a - 0.1 + k * 0.1), (o, y1 + 0.07, b - 0.1 + k * 0.1)]), 0.06, "rubber", 5, SMALL)
    for z in range(5, 19, 3):
        s.box(SIDE, SIDE + 1.0, 13.42, 13.54, z - 0.06, z + 0.06, "frame", kind=SMALL)
        s.box(SIDE, SIDE + 0.62, 14.0, 15.45, z - 0.07, z + 0.07, "frame", kind=SMALL)
    for z in (21.6, 24.4, 27.2, 29.9, 32.6):
        s.box(SIDE, SIDE + 1.0, 10.77, 10.89, z - 0.06, z + 0.06, "crew", kind=SMALL)
        s.box(SIDE, SIDE + 0.62, 11.4, 12.7, z - 0.07, z + 0.07, "crew", kind=SMALL)
    for y, z, high, wide in ((13.0, 3.5, 1.3, 1.4), (10.3, 33.9, 1.5, 1.5)):
        s.box(SIDE, SIDE + 0.75, y, y + high, z - wide / 2, z + wide / 2, "frame", 0.06, SMALL)
        s.box(SIDE + 0.74, SIDE + 0.79, y + 0.15, y + high - 0.15, z - wide * 0.36, z + wide * 0.36, "door", kind=SMALL)


def gratings(s, step=0.5, high=9.955):
    """The open bars of the deck are too fine for this, so wherever no plate lies there is one dark sheet: in pieces, each wholly in the open,
    for a corner that is under a plate would have its light from there."""
    part = s.sections[("Deck", SMALL)]
    deck = BVHTree.FromPolygons(part["v"], part["f"])
    down = Vector((0, -1, 0))
    for a, z in ((-92, -19.5), (-11.5, 20)):
        m = round((z - a) / step)
        for j in range(11):
            x = 46.0 + j * step
            run = None
            for i in range(m + 1):
                q = a + i * step
                bare = i < m and all((deck.ray_cast(Vector((x + u, 10.4, q + w)), down, 0.44)[0] is None) for u in (0.1, 0.4) for w in (0.1, 0.4))
                if bare and run is None:
                    run = q
                if run is not None and (not bare or q - run >= 2.0):
                    s.put([(x, high, run + 0.04), (x + step, high, run + 0.04), (x + step, high, q - 0.04), (x, high, q - 0.04)], [(3, 2, 1, 0)], "grate", SMALL, None, False)
                    run = q if bare else None


def sunny_side(s):
    """The other side of the works, that the sun has had for a hundred years. Mostly plate, bleached; one trunk, one row of ports, one big door."""
    for a, b in ((-104, 0),):
        s.box(FAR - 0.55, FAR + 0.1, 11.6, 12.9, a, b, "works", 0.15, BIG)
        s.box(FAR - 0.45, FAR + 0.1, -2.6, -1.6, a, b, "works", 0.12, BIG)
    s.box(FAR - 0.4, FAR + 0.1, -4, 11, -60, -38, "works", 0.15)
    s.box(FAR - 0.7, FAR - 0.3, -3.4, 10.4, -59.4, -49.2, "door", 0.12)
    s.box(FAR - 0.7, FAR - 0.3, -3.4, 10.4, -48.8, -38.6, "door", 0.12)
    for z in (-57, -51.6, -46.4, -41):
        for y in (-1, 3.5, 8):
            s.box(FAR - 1.0, FAR - 0.6, y - 0.2, y + 0.2, z - 1.2, z + 1.2, "worn", kind=SMALL)
    s.box(FAR - 1.6, FAR, -5, 30, -99.5, -95.2, "works", 0.3)
    s.ladder((FAR - 1.6, -4, -97.3), (FAR - 1.6, 31, -97.3), (-1, 0, 0))
    for z in (-88, -80, -72, -28, -20, -12):
        s.ring((FAR - 0.1, 21, z), (1, 0, 0), 0.75, 0.5, 0.22, "worn", 16)
        s.turned((FAR + 0.02, 21, z), (-1, 0, 0), [(0.68, 0), (0, 0.06)], "glass", 14, SMALL)
    for j, r in enumerate((0.3, 0.3, 0.18)):
        s.tube([(FAR - 0.9, 14.2 + j * 0.9, -94), (FAR - 0.9, 14.2 + j * 0.9, 14)], r, "pipe")
    for z in range(-92, 14, 6):
        s.box(FAR - 1.3, FAR, 13.7, 16.5, z - 0.08, z + 0.08, "frame", kind=SMALL)
    for z, y, w, h in ((-84, 5.4, 4.6, 3.0), (-34, 6.2, 3.6, 2.2), (-6.5, 22.6, 3.4, 2.4), (-17.5, 25.0, 2.6, 1.8)):
        s.vent(FAR, y, z, w, h, -1, stain=12, deep=1.5)
    s.door((FAR, 0.0, -66), (-1, 0, 0), lit=False)
    s.walk((FAR, -0.05, -70), (FAR, -0.05, -62), 1.3, (-1, 0, 0))
    # The way along her on this side: a gangway under the pipes from end to end, doors on it, ladders down from it and up to her shoulder.
    for a, b in ((-94.5, -61.0), (-37.0, 2.0)):
        s.walk((FAR, 11.2, a), (FAR, 11.2, b), 1.5, (-1, 0, 0))
    s.walk((FAR - 0.75, 11.5, -61.0), (FAR - 0.75, 11.5, -37.0), 1.4, (-1, 0, 0))
    for z, lit in ((-90.5, True), (-69.0, False), (-22.0, True), (-3.0, True)):
        s.door((FAR, 11.2, z), (-1, 0, 0), lit=lit)
    for z, y0, y1 in ((-63.2, 0.0, 11.2), (-25.5, 11.2, 30.6), (-73.5, 11.2, 30.6), (-1.0, -5.0, 11.2)):
        s.ladder((FAR, y0, z), (FAR, y1, z), (-1, 0, 0))
    scaffold(s, FAR, -30.5, -10.5, -4.2, 4)
    # What it takes to run her that would not go inside: boxes on the plate, each with its own cable down to the pipes.
    for z, y, w, h, d in ((-79.6, 23.2, 2.2, 2.6, 1.7), (-66.4, 21.4, 1.4, 1.8, 0.8), (-55.0, 24.6, 3.6, 1.6, 1.9), (-36.6, 21.8, 1.6, 2.4, 1.3), (-9.6, 18.2, 1.2, 1.5, 0.7)):
        s.box(FAR - d, FAR, y, y + h, z - w / 2, z + w / 2, "frame", 0.1, SMALL)
        s.tube([(FAR - 0.25, y, z), (FAR - 0.25, 16.6, z)], 0.12, "pipe", 6, SMALL)
    # A way along her shoulder, as wide as a cart, and all the shade there is on this side: it keeps the sun off the plate where the mills are
    # hottest. Its plates are gone over one stretch, and what held them up is not.
    for a, b in ((-94.6, -70.6), (-70.4, -46.6), (-34.2, -14.6), (-14.4, 0.6)):
        s.box(FAR - 2.9, FAR + 0.3, 30.2, 30.42, a, b, "works", 0.06, BIG)
        s.box(FAR - 3.0, FAR - 2.82, 29.85, 30.62, a, b, "works", 0.04, BIG)
        s.rail([(FAR - 2.85, 30.6, a + 0.2), (FAR - 2.85, 30.6, b - 0.2)])
    for k in range(24):
        z = -92.6 + k * 4.0
        if abs(z + 97.3) > 2:
            s.slab([(FAR - 2.8, 30.18, z), (FAR + 0.1, 30.18, z), (FAR + 0.1, 27.7, z), (FAR - 0.35, 27.7, z), (FAR - 2.8, 29.8, z)], 0.16, "works", BIG)
    s.beam((FAR - 2.7, 30.0, -46.6), (FAR - 2.7, 30.0, -34.2), 0.16, 0.24, "frame")
    s.doubler(FAR, -30, -11, -1.4, 4.6, "works", -1, 1.0)
    s.sign("four", (FAR - 0.1, 22.4, -46.0), (0, 0, 1), (0, 1, 0), 11.0)


def scaffold(s, x, z0, z1, y0, levels, looks=-1, bay=2.5):
    """Tubes and boards against her side, put up for a job nobody came back to. Every level is as high as whoever stood on it."""
    n = round((z1 - z0) / bay)
    o = lambda d: x + looks * d
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        gone = 1 if i in (0, n) else 0  # the top lift is only half there
        for d in (0.35, 1.5):
            s.tube([(o(d), y0 - 0.6, z), (o(d), y0 + (levels - gone) * 2.1 + 1.1, z)], 0.055, "rail")
        for k in range(levels - gone):
            s.tube([(x, y0 + k * 2.1, z), (o(1.7), y0 + k * 2.1, z)], 0.055, "rail")
    for k in range(levels):
        a, b = (z0, z1) if k < levels - 1 else (z0 + bay, z1 - bay * 3)
        s.box(o(0.3), o(1.5), y0 + k * 2.1 + 0.05, y0 + k * 2.1 + 0.12, a, b, "blank", kind=SMALL)
        s.rail([(o(1.55), y0 + k * 2.1, a), (o(1.55), y0 + k * 2.1, b)], every=bay)
        if k < levels - 1:
            i = (k * 3 + 1) % n
            s.tube([(o(1.5), y0 + k * 2.1, z0 + i * bay), (o(1.5), y0 + (k + 1) * 2.1, z0 + (i + 1) * bay)], 0.055, "rail")
            s.ladder((o(0.5), y0 + k * 2.1, z0 + (i + 1.5) * bay), (o(0.5), y0 + (k + 1) * 2.1 + 0.9, z0 + (i + 1.5) * bay), (looks, 0, 0), cage=False)


def roof(s):
    """What the mills need over them: a lid each that the drum is drawn by, and the lines that serve them; and a crew's way along it all."""
    for k, z in enumerate((-86, -58, -26)):
        w, h = (9.0, 8.0, 9.0)[k], (2.6, 4.2, 3.4)[k]
        s.box(9, 29 + 1.5 * k, 42.5, 44.6, z - w - 1, z + w + 1, "works", 0.4)
        s.loft([(z - w, soft(chamfered(10, 28 + 1.5 * k, 44, 44 + h, 1.4), 0.3, 1)), (z + w, soft(chamfered(10, 28 + 1.5 * k, 44, 44 + h + 0.8, 1.4), 0.3, 1))], "lid")
        for q in range(4):
            x = 12.5 + q * 4.4
            s.box(x - 0.16, x + 0.16, 44 + h - 0.4, 44 + h + 1.4, z - w + 0.6, z + w - 0.6, "lid", kind=SMALL)
        for q in (-w - 1.6, w + 1.6):
            s.box(11, 27, 43.4, 44.5, z + q - 0.4, z + q + 0.4, "worn", 0.1, SMALL)
    # Vents: each hall breathes out through a row of cowls, tall ones, not two at one height.
    for i, (x, z, h, r) in enumerate(((33.4, -96, 4.6, 1.0), (30.4, -93, 3.2, 0.8), (33.6, -72, 6.8, 1.25), (33.4, -67.5, 5.4, 1.0), (34.0, -42, 3.4, 0.8), (33.0, -39.4, 7.6, 1.25))):
        s.turned((x, 43, z), (0, 1, 0), [(r * 1.4, 0), (r * 1.4, 0.8), (r, 1.0), (r, h - 0.6), (r * 1.5, h - 0.5), (r * 1.5, h), (r * 0.9, h + 0.3), (0, h + 0.3)], "frame" if i % 3 else "worn", 18, BIG if r > 0.9 else SMALL)
        s.stain((x, 43.5, z), (0, 1, 0), r * 3, 7, (0, 0, 1), 0.7)
    for x, y, r, m in ((36.2, 44.4, 0.7, "lagging"), (34.6, 44.2, 0.4, "pipe"), (37.4, 43.9, 0.25, "pipe")):
        s.tube([(x, y, -99), (x, y, -1.5), (x, y - 1.6, 1.8), (x, 34.4 + r, 6), (x, 34.4 + r, 60)], r, m)
    for z in range(-96, 0, 8):
        s.box(33.8, 38.0, 43.3, 44.0, z - 0.15, z + 0.15, "frame", kind=SMALL)
    s.rail([(12.2, 43.5, -103), (36.5, 43.5, -103)])
    s.rail([(12.4, 43.6, -102), (12.4, 43.6, -99)])
    s.box(30.5, 31.7, 44.0, 44.08, -100, -10, "grate", kind=SMALL)
    s.rail([(31.7, 44.05, -100), (31.7, 44.05, -10)])
    s.sign("four", (SIDE - 4.4, 37.45, -80.0), (0, 0, -1), (-9 / 15.4, 12.5 / 15.4, 0), 9.4)
    mast(s)


def mast(s, x=33.0, z=-11.0, y=43.0, high=36.0):
    s.box(x - 3, x + 3, y, y + 4.2, z - 3.4, z + 3.4, "crew", 0.4)
    s.door((x + 3, y + 0.6, z), (1, 0, 0), lit=True)
    s.lattice((x, y + 4, z), (x, y + high, z), 2.6, "frame", 0.15, 0.06, 2.4, 4, 0.8)
    s.ladder((x + 1.6, y + 4, z), (x + 0.7, y + high * 0.7, z), (1, 0, 0), cage=False)
    for h, w in ((0.52, 5.0), (0.78, 3.2)):
        s.beam((x, y + high * h, z - w), (x, y + high * h, z + w), 0.16, 0.22, "frame")
        for d in (-w, -w * 0.5, w * 0.6, w):
            s.wire((x, y + high * h, z + d), (x, y + high * h + 1.8 + d * 0.1, z + d), 0.035, "frame")
    c = Vector((x + 1.2, y + 13.5, z - 1.6))
    way = Vector((0.45, 0.42, -0.79)).normalized()
    s.turned(c + way * 1.2, way, [(0.4, 0), (2.2, 0.5), (3.9, 1.5), (4.9, 2.6), (4.85, 2.75), (3.8, 1.7), (2.1, 0.7), (0, 0.25)], "crew", 32)
    s.tube([(x, y + 13.5, z), c + way * 1.3], 0.5, "frame")
    for q in range(3):
        t = q * math.tau / 3
        a, b = way.cross(Vector((0, 1, 0))).normalized(), None
        b = way.cross(a)
        s.wire(c + way * 3.6 + (a * math.cos(t) + b * math.sin(t)) * 4.6, c + way * 6.4, 0.05, "frame")
    s.tube([c + way * 5.9, c + way * 6.7], 0.28, "frame")
    for dx, dz in ((-14, -14), (4, -16), (-14, 12), (6, 11)):
        s.wire((x, y + high * 0.72, z), (x + dx, 43.8 if z + dz < 2 else 37, z + dz), 0.03, "rope")
    s.beacon((x, y + high, z), 1100)
    s.beacon((x, y + high * 0.52, z - 5.0), 60)
    s.flood((x + 1.8, y + high * 0.4, z - 0.6), (24, 44, z - 30), 7000, 95, True, (x, y + high * 0.4, z), 0.9)
    s.flood((x + 1.8, y + high * 0.4, z + 0.6), (40, 34, z + 38), 5200, 95, True, (x, y + high * 0.4, z), 0.9)


def stores(s):
    """Three round bins under her for what the mills have ground, not one as deep as the next."""
    for k, z in enumerate((-76, -45, -13)):
        d = (3.0, 7.5, 5.2)[k]
        s.turned((22, -13, z), (0, -1, 0), [(13.8, -2), (13.8, 4 + d), (13.2, 5.4 + d), (11.2, 8 + d), (6.4, 10.4 + d), (2.4, 11.2 + d), (2.4, 12.2 + d), (0, 12.2 + d)], "stores", 56)
        for y in (0.6, 2.4 + d * 0.5, 3.6 + d):
            s.ring((22, -13 - y, z), (0, 1, 0), 13.9, 0.5, 0.7, "frame", 56)
        for q in range(16):
            t = q * math.tau / 16
            a, b = Vector((22 + 13.95 * math.cos(t), -14.0, z + 13.95 * math.sin(t))), Vector((22 + 13.95 * math.cos(t), -16.8 - d, z + 13.95 * math.sin(t)))
            s.beam(a, b, 0.18, 0.4, "stores", SMALL, Vector((math.cos(t), 0, math.sin(t))))
        s.tube([(22, -25.4 - d, z), (22, -27 - d, z), (18, -27.8 - d, z - 1.5), (14, -26 - d, z - 4), (12, -18, z - 9)], 0.75, "worn", 10)
        s.ladder((22 + 13.9 * math.cos(0.5), -16 - d, z + 13.9 * math.sin(0.5)), (22 + 13.9 * math.cos(0.5), -9.5, z + 13.9 * math.sin(0.5)), (math.cos(0.5), 0, math.sin(0.5)))
        s.sign(f"bin{k + 1}", (22 + 14.05, -15.8 - d * 0.3, z), (0, 0, -1), (0, 1, 0), 1.9)
    for x, z, on in ((44.0, -61, 1), (44.0, -29, 1), (4.6, -61, 0)):
        s.flood((x, -8.6, z), (24, -21, z - 9), 5200, 125, bool(on), (x, -7.8, z), 0.8)


def thrower(s):
    """What waste stone goes out by: a long run of coils on a keel of its own, down and forward and away from her. Its mouth is scorched."""
    p, q = Vector((12, -20, -60)), Vector((4, -46, -205))
    way = (q - p).normalized()
    s.tube([p, q], 1.7, "dark", 16, BIG)
    n = 20
    for k in range(n + 1):
        if k != 13:
            s.ring(p.lerp(q, k / n), way, 2.8, 2.4 if k % 4 else 3.6, 1.6, "coil" if k % 4 else "frame", 24)
    up = Vector((0, 1, 0))
    for d in (-1.5, 1.5):
        o = up * 3.6 + Vector((d, 0, 0))
        s.tube([p + o, q + o - way * 4], 0.42, "frame", 8)
        for k in range(n):
            a, b = p.lerp(q, k / n), p.lerp(q, (k + 1) / n)
            s.tube([a + o, b + up * 2.4 + Vector((d * 0.6, 0, 0))], 0.16, "frame", 5)
    s.tube([p + Vector((2.8, 1.5, 0)), q.lerp(p, 0.08) + Vector((2.8, 1.5, 0))], 0.3, "rubber", 8)
    s.turned(q - way * 1.0, way, [(1.75, 0), (3.6, 0.2), (3.9, 2.8), (3.5, 3.6), (1.75, 3.7)], "scoured", 28)
    s.turned(q + way * 2.0, way, [(1.75, 0), (0, 0.05)], "dark", 20)
    for t in (0.3, 0.62):
        c = p.lerp(q, t) + up * 3.4
        s.tube([c, (8, -14, c.z + 8)], 0.5, "frame", 8)
        s.tube([c, (26, -15.5, c.z)], 0.5, "frame", 8)
        s.tube([c, (6, -12, c.z - 6)], 0.3, "frame", 6)
    # The house over its near end, where the stone is let down into it: hung from her belly by its frames, belted, and with two doors in the side.
    x0, x1, y0, y1, z0, z1 = 6.0, 18.0, -26.0, -13.0, -66.0, -50.0
    s.box(x0, x1, y0, y1, z0, z1, "hull", 0.8)
    for z in (z0 + 0.9, -60.7, -55.3, z1 - 0.9):
        for x, d in ((x0, -1), (x1, 1)):
            s.box(min(x, x + d * 0.42), max(x, x + d * 0.42), y0 + 0.7, y1 + 0.6, z - 0.22, z + 0.22, "hull", 0.05, BIG)
            s.beam((x + d * 0.2, -17.6, z), (x + d * 3.4, -12.4 if d < 0 else -13.6, z), 0.34, 0.44, "frame")
        s.box(x0 + 0.5, x1 - 0.5, y0 - 0.4, y0 + 0.1, z - 0.22, z + 0.22, "hull", 0.05, BIG)
    for y in (-24.9, -16.4):
        s.box(x0 - 0.28, x0 + 0.1, y - 0.18, y + 0.18, z0 + 0.8, z1 - 0.8, "frame", 0.04, SMALL)
    for a, b, hung in ((-60.2, -58.05, -1), (-57.95, -55.8, 1)):
        s.box(x0 - 0.24, x0 + 0.1, -23.9, -17.4, a, b, "door", 0.05, SMALL)
        for y in (-22.9, -20.6, -18.3):
            z = a if hung < 0 else b
            s.tube([(x0 - 0.3, y - 0.35, z), (x0 - 0.3, y + 0.35, z)], 0.13, "worn", 8, SMALL)
            s.box(x0 - 0.36, x0 - 0.2, y - 0.1, y + 0.1, min(z, z - hung * 1.5), max(z, z - hung * 1.5), "worn", kind=SMALL)
        s.box(x0 - 0.5, x0 - 0.2, -21.3, -20.3, (b if hung < 0 else a) - 0.12, (b if hung < 0 else a) + 0.12, "worn", kind=SMALL)
    s.walk((x0, -24.2, -63.5), (x0, -24.2, -52.5), 1.3, (-1, 0, 0))
    s.ladder((x0 - 0.4, -24.1, -53.4), (x0 - 0.4, -13.4, -53.4), (-1, 0, 0))
    s.vent(x0, -20.6, -63.0, 2.4, 2.0, -1, stain=6.0)
    for d, r in ((0.0, 0.26), (0.7, 0.16)):
        s.tube([(x0 - 0.45, -11.5, z1 - 2.6 + d), (x0 - 0.45, -16.0, z1 - 2.6 + d), (x0 - 0.45, -19.0, z1 - 1.6 + d * 0.5), (x0 + 0.4, -19.0, z1 - 1.6 + d * 0.5)], r, "pipe", 8, SMALL)
    s.beacon(q + up * 4.1 - way * 2, 350)


# --- the garden, the wheelhouse and the fire -----------------------------------------------------

#: The five windows to the deck side: where each begins, all aft of the crew's lock, and how wide one is.
WINDOWS, PANE = [21.0 + 7.75 * k for k in range(5)], 6.0


#: FIXED on this wall, for the game or the rest of her goes by it: its plane (SIDE); its foot at -6 and the sills of the windows at 13.15 (WINDOWS, PANE); the
#: door at 34.5 with its walk from 29 to 41 and the ladder at 40.2; what the works send along under the sills as far as 34.8 (runs_aft, ended); the
#: tender's line, that goes out from (50.35, 11, 19), so nothing here is more than a metre and a half off the plate. Forward of 20 and above 4 the near
#: plates of mill/mill_rock.gd stand before it.
#: How it is made: seven strakes on frames 2.58 m apart, every other one lapped over its neighbours. There is a room's air behind it and none before, so in
#: a hundred years it has gone out between the frames. For a strip clamped at both edges, w^3 = 3 q a^4 / 64 E t: with 100 kPa, 2.58 m, 200 GPa and
#: plate of 20 mm that is 37 mm the day she was filled. It has crept since, here more and there less.
STEP = 7.75 / 3
FRAME0, OVER, BULGE = 20.13, 0.032, 0.037
LAID = [(-6.0, -3.1, 0), (-3.3, -0.5, 1), (-0.6, 2.2, 0), (2.0, 4.9, 1), (4.8, 7.5, 0), (7.3, 10.2, 1), (10.1, 13.1, 0)]
POSTS = [FRAME0 + 7.75 * k for k in range(5)]


def lies(y):
    """How far off the plane of her side the plate is at that height."""
    return max(OVER * up for a, b, up in LAID if a <= y <= b)


SWELL = {}


def out_at(z, y, j=None):
    """Where the outside of the plate is at that place, dished as it is: of strake `j`, or of whichever lies outermost there."""
    if j is None:
        return max(out_at(z, y, j) for j, (a, b, _) in enumerate(LAID) if a <= y <= b)
    y0, y1, up = LAID[j]
    k, u = divmod((z - FRAME0) / STEP, 1.0)
    return SIDE + OVER * up + SWELL.get((j, int(k)), BULGE) * math.sin(math.pi * u) ** 2 * max(0.0, math.sin(math.pi * (y - y0) / (y1 - y0))) ** 0.8


def lies_on(p):
    """For what is painted on this wall: it lies where the plate does."""
    return Vector((out_at(p.z, p.y) + 0.004, p.y, p.z))


def bead(s, line, way, off, r, seed=0):
    """A weld laid along a line, as a hand lays one: never quite straight, never quite as thick. `way`: across it on the plate; `off`: away from the plate."""
    q, way, off, v, uv, run = random.Random(seed), Vector(way), Vector(off), [], [], 0.0
    for i, p in enumerate(line):
        run += (Vector(p) - Vector(line[i - 1])).length if i else 0.0
        w, h, c = r * q.uniform(0.85, 1.2), r * q.uniform(0.45, 0.7), Vector(p) + way * r * q.uniform(-0.25, 0.25)
        v += [c - way * w - off * 0.004, c - way * w * 0.5 + off * h * 0.85, c + way * w * 0.5 + off * h * 0.85, c + way * w - off * 0.004]
        uv.append(run)
    f, t = [], []
    for i in range(len(line) - 1):
        for k in range(3):
            f.append((i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4))
            t.append([(k * r, uv[i]), (k * r + r, uv[i]), (k * r + r, uv[i + 1]), (k * r, uv[i + 1])])
    a, b, c = v[0], v[1], v[4]
    if (b - a).cross(c - a).dot(off) < 0:
        f, t = [g[::-1] for g in f], [g[::-1] for g in t]
    s.put(v, f, "bead", SMALL, t, False)


def grip_bar(s, points, r, mat, n=8):
    """A bar for hands, round, that is never drawn thinner than a dot: a handrail is less than two of them wide from the tender."""
    p = [Vector(q) for q in points]
    v, f = [], []
    for k, c in enumerate(p):
        w = ((c - p[k - 1]).normalized() if k else Vector()) + ((p[k + 1] - c).normalized() if k < len(p) - 1 else Vector())
        w.normalize()
        a = w.cross(Vector((0, 1, 0) if abs(w.y) < 0.8 else (1, 0, 0))).normalized()
        b = w.cross(a)
        v += [c + (a * math.cos(q * math.tau / n) + b * math.sin(q * math.tau / n)) * r for q in range(n)]
    for k in range(len(p) - 1):
        f += [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for i in range(n)]
    s.put(v, f, mat, FINE, [[(r, 0), (r, 0), (r, 1), (r, 1)]] * len(f), False)


def plating(s, z0, z1):
    r = random.Random(41)
    frames = [FRAME0 + STEP * k for k in range(-7, 17)]
    SWELL.clear()
    SWELL.update({(j, k): r.uniform(0.75, 1.7) * BULGE for j in range(len(LAID)) for k in range(-8, 17)})
    SWELL[4, 9], SWELL[2, 4], SWELL[1, 11] = -0.055, -0.035, 0.075  # two were stove in by something, and one has gone further than it should
    for j, (y0, y1, up) in enumerate(LAID):
        # A yard puts the ends of a plate between two frames, never on one, and never two of them one over the other.
        ends, k = [z0], -7 + (j * 2) % 3
        while True:
            z = FRAME0 + STEP * (k + 0.28)
            if z > z1 - 3:
                break
            if z > z0 + 2:
                ends.append(z)
            k += r.choice((2, 3, 3))
        ends.append(z1)
        for n, (a, b) in enumerate(zip(ends, ends[1:])):
            zs = sorted({round(q, 3) for q in [a, b, *(f + STEP * i / 5 for f in frames for i in range(5))] if a <= q <= b})
            ys = [y0 + (y1 - y0) * i / 5 for i in range(6)]

            v = [(out_at(z, y, j), y, z) for z in zs for y in ys]
            w = len(ys)
            f = [(i * w + q, i * w + q + 1, (i + 1) * w + q + 1, (i + 1) * w + q) for i in range(len(zs) - 1) for q in range(w - 1)]
            s.put(v, f, "newplate" if (j, n) in ((3, 5), (1, 2)) else "crewplate", BIG, [[(v[c][2] - FRAME0, v[c][1]) for c in q] for q in f], False)
            if n:  # the bead down its end, ground where somebody could reach and left where not
                s.on("Reach")
                line = [(out_at(a, y, j), y, a) for y in (y0 + (y1 - y0) * i / 6 for i in range(7))]
                bead(s, line, (0, 0, 1), (1, 0, 0), 0.014, j * 20 + n)
                s.on("Garden")
        if up:  # its two edges, each with the weld along it
            for a, b in zip([z0, *frames], [*frames, z1]):
                a, b = max(a, z0), min(b, z1)
                if b - a < 0.05:
                    continue
                for y, d in ((y0, -1), (y1, 1)):
                    c = [(SIDE + OVER + 0.001, y, a), (SIDE + OVER + 0.001, y, b), (SIDE - 0.01, y, b), (SIDE - 0.01, y, a)]
                    s.put(c, [(0, 1, 2, 3)[::-d]], "crewplate", SMALL, None, False)
                    s.on("Reach")
                    m = max(1, round((b - a) / 0.65))
                    bead(s, [(SIDE + 0.007, y + d * 0.006, a + (b - a) * i / m) for i in range(m + 1)], (-0.5, d, 0), (0.5, d, 0), 0.016, round(a * 7) + j)
                    s.on("Garden")


def rib(s, z, y0, y1, k):
    """One frame that stands outside: a web with holes in it to save weight, a flange along that, and a knee to either side at every other lap."""
    x, n = SIDE - 0.02, max(1, round((y1 - y0) / 1.9))
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        # In two breadths: its light is kept at its corners, and those behind the plate have none.
        for c, d in ((x, SIDE + 0.12), (SIDE + 0.12, SIDE + 0.409)):
            s.box(c, d, a, b, z - 0.025, z + 0.025, "works", kind=SMALL)
        s.box(SIDE + 0.41, SIDE + 0.46, a, b, z - 0.17, z + 0.17, "works", kind=SMALL)
        for d in (-1, 1):
            s.turned((SIDE + 0.27, (a + b) / 2, z + d * 0.024), (0, 0, d), [(0.10, 0.004), (0, 0.004)], "dark", 14, SMALL)
    for i, y in enumerate((-3.2, 2.1, 7.4)):
        if y0 < y < y1 - 0.6:
            for d in (-1, 1):
                s.slab([(SIDE + 0.08, y, z + d * 0.02), (SIDE + 0.40, y, z + d * 0.02), (SIDE + 0.08, y, z + d * 0.46)], 0.03, "works", SMALL)


def bolts(s, at, way, r, n, mat="worn", size=0.018, turn=0.0):
    a, b = [Vector(q) for q in ((0, 1, 0), (0, 0, 1))]
    for i in range(n):
        t = turn + math.tau * i / n
        s.turned(Vector(at) + (a * math.cos(t) + b * math.sin(t)) * r, way, [(size, 0), (size * 0.92, size * 0.9), (0, size * 0.9)], mat, 6, SMALL)


def round_cornered(y, z, w, h, r):
    return soft([(z - w / 2, y - h / 2), (z + w / 2, y - h / 2), (z + w / 2, y + h / 2), (z - w / 2, y + h / 2)], r, 7)


def lid_on(s, x, y, z, w, h, r, d0, d1, mat, kind=SMALL):
    """A plate with rounded corners lying on her side, from d0 to d1 off it, its rim broken."""
    e = min(0.02, (d1 - d0) * 0.45)
    a = [(q[1], q[0]) for q in round_cornered(y, z, w, h, r)]
    b = [(q[1], q[0]) for q in round_cornered(y, z, w - e * 2, h - e * 2, max(r - e, 0.01))]
    n = len(a)
    v = [(x + d0, *q) for q in a] + [(x + d1 - e, *q) for q in a] + [(x + d1, *q) for q in b]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(2 * n, 3 * n))]
    s.put(v, f, mat, kind)


def cover(s, z, y, w, h, mark=None, mat="crew", hung=1, gone=()):
    """What one gets at the pipes behind by: a coaming, a lid on two hinges, dogs round it, a grip, and its number on a dark plate."""
    x = SIDE + lies(y)
    s.on("Garden")
    lid_on(s, x, y, z, w + 0.26, h + 0.26, 0.20, -0.02, 0.075, "crew")
    lid_on(s, x, y, z, w + 0.045, h + 0.045, 0.15, 0.07, 0.082, "dark")  # what it shuts on: a cord of grey rubber, gone hard
    lid_on(s, x, y, z, w, h, 0.13, 0.07, 0.125, mat)
    s.on("Reach")
    for q in (-0.28, 0.28):  # hinges
        s.box(x + 0.07, x + 0.16, y + q * h - 0.07, y + q * h + 0.07, z - hung * (w / 2 - 0.10), z - hung * (w / 2 + 0.11), "frame", kind=SMALL)
        s.tube([(x + 0.15, y + q * h - 0.10, z - hung * (w / 2 + 0.02)), (x + 0.15, y + q * h + 0.10, z - hung * (w / 2 + 0.02))], 0.028, "worn", 8, SMALL)
    dogs = [(i * (w / 2 - 0.02), d * (h / 2 + 0.02), d, 0) for i in (-0.55, 0.0, 0.55) for d in (-1, 1)] + [(hung * (w / 2 + 0.02), j * h, 0, hung) for j in (-0.26, 0.26)]
    for n, (dz, dy, uy, uz) in enumerate(dogs):
        if n in gone:
            continue
        c = Vector((x + 0.14, y + dy, z + dz))
        s.box(c.x - 0.02, c.x + 0.012, c.y - (0.09 if uy else 0.03), c.y + (0.09 if uy else 0.03), c.z - (0.09 if uz else 0.03), c.z + (0.09 if uz else 0.03), "worn", kind=SMALL)
        s.turned(c + Vector((0.012, 0, 0)), (1, 0, 0), [(0.017, 0), (0.017, 0.016), (0.014, 0.019), (0, 0.019)], "steel", 6, SMALL)
    g = z + hung * w * 0.24
    s.tube([(x + 0.12, y - 0.15, g), (x + 0.20, y - 0.13, g), (x + 0.20, y + 0.13, g), (x + 0.12, y + 0.15, g)], 0.014, "signal", 6, SMALL)
    if mark:
        s.box(x + 0.12, x + 0.129, y + h * 0.10, y + h * 0.10 + 0.24, z - hung * w * 0.10 - 0.30, z - hung * w * 0.10 + 0.30, "frame", kind=SMALL)
        s.sign(mark, (x + 0.134, y + h * 0.10 + 0.12, z - hung * w * 0.10), (0, 0, -1), (0, 1, 0), 0.20)
        s.sign("dogs", (x + 0.127, y - h * 0.5 + 0.11, z - hung * w * 0.16), (0, 0, -1), (0, 1, 0), 0.085)


def wadding(s, y, z, w, h, mat="lagging", tie=0.42, fat=0.07, loose=None, seed=1, hole=None, x=None):
    """Quilted cloth tied down in squares. `loose`: the corner of it, as (z, y) goes, that has come off its ties, and how far down it. It stands off as it
    came off, for there is nothing here to hang by. `hole`: what it is packed round, middle and radius."""
    r, x = random.Random(seed), SIDE + lies(y) if x is None else x
    nz, ny, sub = max(2, round(w / tie)), max(2, round(h / tie)), 4
    v = []
    for j in range(ny * sub + 1):
        for i in range(nz * sub + 1):
            u, t = i / (nz * sub) - 0.5, j / (ny * sub) - 0.5
            p = abs(math.sin(math.pi * i / sub) * math.sin(math.pi * j / sub)) ** 0.55 * 0.7 + 0.3 * max(abs(math.sin(math.pi * i / sub)), abs(math.sin(math.pi * j / sub)))
            rim = i in (0, nz * sub) or j in (0, ny * sub)
            q = 0.01 if rim else 0.03 + fat * p * r.uniform(0.85, 1.15)
            a, b = z + u * w, y + t * h
            if hole:
                d = math.hypot(a - hole[1], b - hole[0])
                q += 0.20 * math.exp(-((d - hole[2]) / 0.13) ** 2)  # it is drawn up round the pipe and bound there
            if loose:
                far = max(0.0, u * w * loose[0] + t * h * loose[1] - (w / 2 + h / 2 - loose[2])) * 0.7
                q += far * far * 0.9 / loose[2] + far * 0.12
                a, b = a - loose[0] * far * far * 0.28, b - loose[1] * far * far * 0.28
            v.append((x + q, b, a))
    m = nz * sub + 1
    f = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(ny * sub) for i in range(nz * sub)]
    s.put(v, f, mat, SMALL, [[(v[c][2], v[c][1]) for c in q] for q in f], False)
    if loose:  # and its back
        s.put([(p[0] - 0.012, p[1], p[2]) for p in v], [q[::-1] for q in f if sum(v[c][0] - x for c in q) > 0.6], "inner", SMALL, None, False)


def grabbed(s, y, z0, z1, gone=False, bent_=False):
    """A length of handrail on its stand-offs, that comes back to the plate at both ends. `gone`: only what held it is left."""
    x, off = SIDE + lies(y), 0.17
    n = max(1, round((z1 - z0) / 1.45))
    s.on("Reach")
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        s.turned((x, y, z), (1, 0, 0), [(0.075, 0), (0.075, 0.012), (0.026, 0.02), (0.020, off - 0.03), (0.034, off - 0.02), (0.034, off + 0.028), (0, off + 0.032)], "worn", 8, SMALL)
    if gone:
        grip_bar(s, [(x + off, y, z0 - 0.05), (x + off, y, z0 + 0.5), (x + off + 0.10, y - 0.03, z0 + 0.9), (x + off + 0.34, y - 0.10, z0 + 1.15)], 0.021, "rail")
        return
    # It keeps its light at its corners, and a corner inside what holds it would be black: so there is one to each side of that.
    at = [z0 + (z1 - z0) * i / n + d for i in range(n + 1) for d in (-0.075, 0.075, (z1 - z0) / n / 2)][:-1]
    grip_bar(s, [(x + off, y, z) for z in at], 0.021, "rail")


def held(s, z, runs, y0, y1, mat="frame"):
    """One bracket for a family of pipes: a foot on her side, an arm, and a strap over each. `runs`: how far off, how high, how thick."""
    x = SIDE + min(lies(y0), lies(y1))
    deep = max(a for a, _, _ in runs)
    s.box(x - 0.02, x + 0.03, y0, y1, z - 0.09, z + 0.09, mat, kind=SMALL)
    s.box(x + 0.032, SIDE + deep - runs[0][2] - 0.042, y0 + 0.05, y1 - 0.05, z - 0.02, z + 0.02, mat, kind=SMALL)  # clear of both: a corner inside another thing is black
    s.box(SIDE + deep - runs[0][2] - 0.04, SIDE + deep - runs[0][2], y0, y1, z - 0.06, z + 0.06, mat, kind=SMALL)
    for a, y, r in runs:
        s.turned((SIDE + a, y, z - 0.035), (0, 0, 1), [(r, 0), (r + 0.016, 0), (r + 0.016, 0.07), (r, 0.07)], "steel", 12, SMALL)
        for d in (-1, 1):
            s.box(SIDE + a - r * 0.5, SIDE + a + 0.02, y + d * (r + 0.008), y + d * (r + 0.05), z - 0.035, z + 0.035, "steel", kind=SMALL)


def stepped(points, each=1.25):
    """A line with corners often enough to keep its light at."""
    p = [Vector(q) for q in points]
    out = [p[0]]
    for a, b in zip(p, p[1:]):
        n = max(1, round((b - a).length / each))
        out += [a.lerp(b, i / n) for i in range(1, n + 1)]
    return out


def rounded_off(points, r):
    """A pipe's line with its corners bent and not mitred."""
    p = [Vector(q) for q in points]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * w for t in (i / 6 for i in range(7))]
    return out + [p[-1]]


def heat(s):
    """What keeps the garden warm comes out here, wrapped, runs aft under the last two windows and goes in again. Cloth is packed round where it goes
    through, and what was near the pipes has gone yellow. One length has lost its cloth."""
    z0, z1, x = 38.6, 57.2, SIDE + 0.86
    runs = [(0.86, 12.15, 0.20), (0.86, 11.45, 0.20)]
    wadding(s, 11.72, z0, 2.9, 2.7, mat="baked", seed=3, loose=(1, -1, 1.2))
    wadding(s, 11.72, z1 + 0.1, 2.6, 2.7, mat="baked", seed=4, loose=(-1, -1, 0.8))
    for n, (_, y, r) in enumerate(runs):
        a, b = z0 - 0.35 * n, z1 + 0.30 * n
        line = rounded_off([(SIDE, y, a), (x, y, a), (x, y, b), (SIDE, y, b)], 0.42)
        bare = (44.6, 48.1) if n == 1 else (0, 0)
        long = stepped(line[1:-1])
        s.tube([line[0], line[1]], r * 0.72, "pipe", 12, SMALL)
        s.tube([line[-2], line[-1]], r * 0.72, "pipe", 12, SMALL)
        if n == 1:
            s.tube(stepped([(x, y, bare[0] - 0.6), (x, y, bare[1] + 0.6)]), r * 0.72, "pipe", 16, SMALL)
        run = []
        for q in long:
            if bare[0] < q.z < bare[1]:
                if len(run) > 1:
                    s.tube(run, r, "baked", 18, SMALL)
                run = []
            else:
                run.append(q)
        s.tube(run, r, "baked", 18, SMALL)
        for q in (a, b):  # bound where it goes through
            for k, (h, e) in enumerate(((0.13, 0.10), (0.24, 0.06), (0.33, 0.035))):
                s.turned((SIDE + h, y, q), (1, 0, 0), [(r, -0.06), (r + e, -0.045), (r + e, 0.045), (r, 0.06)], "baked", 18, SMALL)
        z = a + 0.75
        while z < b - 0.5:  # and tied round every hand's breadth or so, as somebody had the patience
            if not bare[0] - 0.7 < z < bare[1] + 0.5:
                s.turned((x, y, z - 0.02), (0, 0, 1), [(r - 0.002, 0), (r + 0.008, 0.004), (r + 0.007, 0.040)], "steel", 12, SMALL)
            z += 0.62
    for z in (40.8, 43.0, 45.5, 48.0, 50.7, 53.2, 55.6):
        held(s, z, runs, 11.1, 12.5)


def lines_low(s):
    """The other family: three bare lines and a cable, water and what steers the shutters. Out by the first frame, up over the door's way, in by the fourth."""
    way = [(0.66, 1.02, 0.095), (0.62, 0.74, 0.065), (0.60, 0.53, 0.050), (0.59, 0.36, 0.034)]
    a, b, mid = 23.0, 39.3, 33.0
    for n, (d, y, r) in enumerate(way):
        up = y + 1.6 - n * 0.0
        z0, z1 = a + n * 0.34, b - n * 0.32
        line = rounded_off([(SIDE, y, z0), (SIDE + d, y, z0), (SIDE + d, y, mid - 0.8 + n * 0.12), (SIDE + d, up, mid + 0.8 + n * 0.12), (SIDE + d, up, z1), (SIDE, up, z1)], 0.26)
        s.tube(stepped(line), r, "rubber" if n == 3 else "pipe", (16, 14, 12, 10)[n], SMALL)
    for y, q, d in ((0.66, a + 0.5, -1), (2.26, b - 0.48, 1)):
        x = SIDE + lies(y)
        lid_on(s, x, y + 0.02, q, 1.7, 1.15, 0.10, -0.02, 0.05, "worn")
        for n, (_, yy, r) in enumerate(way):
            z = a + n * 0.34 if d < 0 else b - n * 0.32
            s.turned((x + 0.05, yy + (0 if d < 0 else 1.6), z), (1, 0, 0), [(r + 0.055, 0), (r + 0.055, 0.045), (r + 0.015, 0.06), (r + 0.015, 0.12), (r, 0.125)], "frame", 12, SMALL)
        s.on("Reach")
        for dz in (-0.75, -0.25, 0.25, 0.75):
            for dy in (-0.48, 0.52):
                s.turned((x + 0.05, y + dy, q + dz), (1, 0, 0), [(0.018, 0), (0.018, 0.016), (0, 0.018)], "steel", 6, SMALL)
        s.on("Garden")
    for z in (24.9, 26.6, 29.2, 31.1):
        held(s, z, way, 0.24, 1.2)
    for z in (34.6, 36.6, 38.0):
        held(s, z, [(d, y + 1.6, r) for d, y, r in way], 1.84, 2.8)


def blanks(s):
    """Nine holes in a row, where cooling came out when there was more to cool: a flange each, and a blank bolted on. Out of one a stub still stands. One
    lost its blank, and is a hole."""
    y = 8.75
    x = SIDE + lies(y)
    for k in range(9):
        z = 44.9 + 1.28 * k + (0.62 if k > 4 else 0)  # clear of the frame between
        s.on("Garden")
        s.turned((x - 0.01, y, z), (1, 0, 0), [(0.36, 0), (0.36, 0.07), (0.33, 0.085), (0.22, 0.085)] + ([(0.22, 0.0)] if k == 6 else []), "crew", 18, SMALL)
        if k == 6:
            s.turned((x, y, z), (1, 0, 0), [(0.225, 0.004), (0, 0.004)], "dark", 20, SMALL)
        elif k == 2:
            s.turned((x + 0.07, y, z), (1, 0, 0), [(0.33, 0), (0.33, 0.04), (0.15, 0.05), (0.13, 0.30), (0.19, 0.31), (0.19, 0.37), (0, 0.375)], "worn", 18, SMALL)
        else:
            s.turned((x + 0.07, y, z), (1, 0, 0), [(0.33, 0), (0.33, 0.035), (0.315, 0.05), (0.05, 0.05), (0.04, 0.09), (0, 0.09)], "worn" if k in (3, 7) else "crew", 18, SMALL)
        s.on("Reach")
        for i in range(8):
            if k == 6 and i % 3:
                continue
            t = math.tau * (i + 0.5) / 8
            s.turned((x + (0.085 if k == 6 else 0.118), y + 0.275 * math.cos(t), z + 0.275 * math.sin(t)), (1, 0, 0), [(0.019, 0), (0.019, 0.017), (0, 0.019)], "steel", 6, SMALL)


def burnt(s, z=31.4, y=6.1):
    """Something was welded on here once: a davit, by its feet. It was burnt off and nobody ground the stumps."""
    x = SIDE + lies(y)
    r = random.Random(6)
    for dz, dy in ((-1.0, -0.7), (1.0, -0.7), (-1.0, 0.72), (1.0, 0.72)):
        c, h = Vector((x, y + dy, z + dz)), 0.17
        s.patches.append({"x": SIDE, "looks": 1, "z": (c.z - 0.7, c.z + 0.7), "y": (c.y - 0.7, c.y + 0.7), "tone": 0.5, "ragged": r.uniform(0.20, 0.29)})
        ground = (dz, dy) == (1.0, 0.72)  # they began with this one, and thought better of it
        for a, b in (((-h, -h), (-h, h)), ((h, -h), (h, h)), ((-h, 0), (h, 0))):  # an H of plate, cut by hand
            n = 5
            low = [(c.x + 0.02, c.y + a[1] + (b[1] - a[1]) * i / n, c.z + a[0] + (b[0] - a[0]) * i / n) for i in range(n + 1)]
            top = [(p[0] + (r.uniform(-0.012, -0.006) if ground else r.uniform(0.04, 0.17)), p[1], p[2]) for p in low]
            t = Vector((0, 0, 0.012)) if a[0] == b[0] else Vector((0, 0.012, 0))
            v = [Vector(p) + t * e for e in (-1, 1) for p in (*low, *top)]
            m = n + 1
            f = []
            for i in range(n):
                f += [(i, i + 1, m + i + 1, m + i), (2 * m + i, 3 * m + i, 3 * m + i + 1, 2 * m + i + 1), (m + i, m + i + 1, 3 * m + i + 1, 3 * m + i)]
            s.put(v, f + [q[::-1] for q in f], "worn", SMALL, None, False)
        s.stains.append({"at": (SIDE, c.y - 0.15, c.z), "n": (1, 0, 0), "wide": 0.2, "long": r.uniform(1.0, 2.1), "way": (0, -1, 0), "much": r.uniform(0.7, 0.95), "round": 0.2, "ragged": 1})
    s.stains.append({"at": (SIDE, y - 0.6, z), "n": (1, 0, 0), "wide": 1.2, "long": 4.6, "way": (0, -1, 0), "much": 0.42, "round": 1.0, "ragged": 1})


def way_in(s, y, z):
    """The door on the walk. Its leaf shuts from outside over a coaming, so that the air behind it can only push it off: hence so many dogs."""
    x = SIDE
    s.on("Garden")
    lid_on(s, x, y + 1.32, z, 1.46, 2.56, 0.24, -0.02, 0.17, "frame")
    lid_on(s, x, y + 1.32, z, 1.17, 2.27, 0.17, 0.16, 0.185, "dark")
    lid_on(s, x, y + 1.32, z, 1.12, 2.22, 0.15, 0.17, 0.245, "door")
    for q, h in ((0.62, 0.62), (1.42, 0.50), (2.06, 0.46)):  # pressed, for stiffness
        lid_on(s, x, y + q, z, 0.80, h, 0.08, 0.235, 0.262, "door")
    s.on("Reach")
    for q in (0.55, 1.35, 2.12):
        s.box(x + 0.15, x + 0.275, y + q - 0.05, y + q + 0.05, z + 0.42, z + 0.60, "frame", kind=SMALL)
        s.box(x + 0.15, x + 0.27, y + q - 0.09, y + q + 0.09, z + 0.60, z + 0.70, "frame", kind=SMALL)
        s.tube([(x + 0.262, y + q - 0.12, z + 0.60), (x + 0.262, y + q + 0.12, z + 0.60)], 0.022, "steel", 10, SMALL)
    for dz, dy, way in ((-0.60, 0.55, 0), (-0.60, 1.0, 0), (-0.60, 1.65, 0), (-0.60, 2.1, 0), (-0.25, 0.16, 1), (0.25, 0.16, 1), (-0.25, 2.48, 1), (0.25, 2.48, 1)):
        a, b = (0.03, 0.085) if way else (0.085, 0.03)
        s.box(x + 0.235, x + 0.262, y + dy - (b if way else a) * (1 if way else 0.36), y + dy + (b if way else a) * (1 if way else 0.36), z + dz - (a if way else b * 2.6), z + dz + (a if way else b * 2.6), "frame" if dy > 2.4 else "steel", kind=SMALL)
        s.turned((x + 0.262, y + dy, z + dz), (1, 0, 0), [(0.017, 0), (0.017, 0.016), (0, 0.018)], "steel", 6, SMALL)
    c = Vector((x + 0.245, y + 1.30, z - 0.02))
    s.turned(c, (1, 0, 0), [(0.075, 0), (0.075, 0.035), (0.03, 0.045), (0.03, 0.13), (0.045, 0.135), (0.045, 0.155), (0, 0.16)], "steel", 16, SMALL)
    s.ring(c + Vector((0.13, 0, 0)), (1, 0, 0), 0.20, 0.028, 0.028, "signal", 24, SMALL)
    for k in range(4):
        w = Vector((0, math.sin(k * math.tau / 4 + 0.4), math.cos(k * math.tau / 4 + 0.4))) * 0.195
        s.tube([c + Vector((0.14, 0, 0)), c + Vector((0.142, 0, 0)) + w], 0.011, "signal", 6, SMALL)
    for d in (-1, 1):  # and something to hang on by while one turns it
        q = z + d * 0.92
        for h in (0.75, 1.85):
            s.turned((x + 0.02, y + h, q), (1, 0, 0), [(0.05, 0), (0.05, 0.035), (0.02, 0.045), (0.02, 0.15), (0, 0.155)], "steel", 10, SMALL)
        grip_bar(s, [(x + 0.17, y + 0.68 + 0.311 * k, q) for k in range(5)], 0.018, "signal")
    s.on("Garden")
    s.box(x + 0.02, x + 0.44, y + 0.09, y + 0.13, z - 0.62, z + 0.62, "grate", kind=SMALL)  # a step, on two knees
    for d in (-0.5, 0.5):
        s.slab([(x + 0.02, y + 0.085, z + d), (x + 0.40, y + 0.085, z + d), (x + 0.02, y - 0.02, z + d)], 0.03, "frame", SMALL)
    s.turned((x, y + 2.80, z), (1, 0, 0), [(0.17, 0.0), (0.17, 0.10), (0.13, 0.12)], "frame", 18, SMALL)
    s.turned((x, y + 2.80, z), (1, 0, 0), [(0.13, 0.10), (0.12, 0.17), (0.08, 0.22), (0.0, 0.24)], "dead", 18, SMALL)


def below(s):
    """What is under her windows, from the foot of her side to the sills."""
    z0, z1 = 3.0, 60.0
    plating(s, z0, z1)
    for k, z in enumerate(POSTS):
        rib(s, z, (-5.75, -5.75, -5.75, -5.75, -0.4)[k], 12.9 if k else 8.6, k)
    rib(s, POSTS[0] - 7.75, -5.75, 3.7, 9)
    # The third cracked and was fished with a plate to each side; the last was cut short, and what is left of its foot is a line of weld.
    for d in (-1, 1):
        s.box(SIDE + 0.06, SIDE + 0.40, 3.0, 5.2, POSTS[2] + d * 0.026, POSTS[2] + d * 0.055, "works", kind=SMALL)
        s.on("Reach")
        for y in (3.2, 3.55, 3.9, 4.3, 4.65, 5.0):
            for e in (0.13, 0.33):
                s.turned((SIDE + e, y, POSTS[2] + d * 0.055), (0, 0, d), [(0.018, 0), (0.018, 0.016), (0, 0.018)], "steel", 6, SMALL)
        s.on("Garden")
    s.box(SIDE - 0.02, SIDE + 0.155, -5.7, -0.4, POSTS[4] - 0.03, POSTS[4] + 0.03, "edge", kind=SMALL)
    s.stains.append({"at": (SIDE, -1.0, POSTS[4]), "n": (1, 0, 0), "wide": 0.4, "long": 3.4, "way": (0, -1, 0), "much": 0.8, "round": 0.8})
    # A guard along her foot, that takes the knocks from boats: in lengths, and one of them went.
    for k in range(9):
        a = z0 + 0.3 + k * 6.3
        for z in (a + 0.3, a + 3.0, a + 5.75):
            s.box(SIDE - 0.05, SIDE + 0.20, -5.98, -5.62, z - 0.07, z + 0.07, "frame", kind=SMALL)
        if k != 7:
            s.tube(stepped([(SIDE + 0.24, -5.8, a), (SIDE + 0.24, -5.8, a + 6.1)], 1.6), 0.13, "worn" if k == 5 else "crew", 10, SMALL)
    heat(s)
    lines_low(s)
    blanks(s)
    burnt(s)
    # Lids, no two of them for the same thing.
    cover(s, 25.4, 6.1, 1.25, 1.55, "g7")
    cover(s, 32.6, 9.0, 1.7, 1.0, "g8", hung=-1)
    cover(s, 47.4, 1.0, 1.35, 1.75, "g9", "works", 1, (1, 4))
    cover(s, 38.0, 6.2, 1.0, 1.3, "g10", hung=-1)
    cover(s, 56.0, 0.7, 1.5, 1.1, "g11")
    cover(s, 24.6, -2.0, 1.1, 1.1, "g12", hung=-1)
    cover(s, 47.3, 6.1, 2.1, 1.1, "g14", hung=1, gone=(2,))
    # The other way out, for whoever the door was shut on: a hatch one goes through head first, with bars to stop by.
    z, y = 55.0, -3.0
    x = SIDE + 0.06
    s.on("Garden")
    s.turned((SIDE - 0.02, y, z), (1, 0, 0), [(0.86, 0), (0.86, 0.10), (0.80, 0.20), (0.66, 0.20), (0.66, 0.12)], "crew", 28, SMALL)
    s.turned((SIDE, y, z), (1, 0, 0), [(0.65, 0.05), (0.65, 0.13), (0.58, 0.17), (0.20, 0.20), (0, 0.20)], "door", 28, SMALL)
    s.on("Reach")
    s.ring((SIDE + 0.27, y, z), (1, 0, 0), 0.21, 0.03, 0.03, "signal", 18, SMALL)
    for t in range(3):
        w = Vector((0, math.sin(t * math.tau / 3), math.cos(t * math.tau / 3))) * 0.2
        s.tube([Vector((SIDE + 0.20, y, z)), Vector((SIDE + 0.27, y, z)) + w], 0.014, "signal", 5, SMALL)
    bolts(s, (SIDE + 0.18, y, z), (1, 0, 0), 0.73, 12)
    for d in (-1, 1):
        s.tube([(SIDE, y - 0.45, z + d * 1.1), (SIDE + 0.2, y - 0.42, z + d * 1.1), (SIDE + 0.2, y + 0.42, z + d * 1.1), (SIDE, y + 0.45, z + d * 1.1)], 0.019, "signal", 8, SMALL)
    s.sign("way_out", (0, y + 1.42, z), (0, 0, -1), (0, 1, 0), 0.42, lies_on)
    # What a hand needs to be told, where the hand is.
    for mark, q, h, high in (("in_cold", 22.1, 1.55, 0.11), ("press", 41.3, 2.75, 0.11), ("lift", 14.2, -1.35, 0.13), ("lift", 46.0, -1.35, 0.13), ("heat", 41.9, 10.45, 0.20), ("test", 28.7, 6.9, 0.10), ("test", 44.6, 3.4, 0.10), ("blank", 46.9, 8.05, 0.10)):
        s.sign(mark, (0, h, q), (0, 0, -1), (0, 1, 0), high, lies_on)
    # From the one to the other something to hold, a length between every two frames.
    for k, (a, b) in enumerate(((6.4, 11.6), (13.1, 19.4), (21.0, 27.2), (28.6, 34.9), (36.4, 39.6), (44.2, 50.4), (51.9, 58.4), (40.8, 42.7))):
        grabbed(s, -0.95, a, b, k == 5)
    # Water in: two couplings behind a lip, capped, by the words.
    s.on("Garden")
    for z, r in ((9.0, 0.17), (9.7, 0.12)):
        s.turned((SIDE + lies(1.6), 1.6, z), (1, 0, 0), [(r + 0.10, 0), (r + 0.10, 0.04), (r, 0.05), (r, 0.22), (r + 0.05, 0.23), (r + 0.05, 0.30), (0, 0.31)], "worn", 16, SMALL)
    s.box(SIDE, SIDE + 0.42, 2.02, 2.07, 8.5, 10.2, "crew", kind=SMALL)
    # Knees under the sills, and lamps on the frames between them that rake down the plate. One is out.
    for z in WINDOWS:
        for q in (0.4, 2.1, 3.9, 5.6):
            s.slab([(SIDE - 0.02, 13.17, z + q), (SIDE + 0.42, 13.17, z + q), (SIDE - 0.02, 12.55, z + q)], 0.04, "crew", SMALL)
    for k, z in enumerate((24.6, 38.4, 47.6, 56.6)):
        q = SIDE + 2.25
        s.box(SIDE - 0.02, SIDE + 0.06, 12.25, 13.6, z - 0.14, z + 0.14, "frame", kind=SMALL)
        s.beam((SIDE, 13.4, z), (q, 13.4, z), 0.09, 0.12, "frame")
        s.beam((SIDE, 12.4, z), (SIDE + 1.35, 13.36, z), 0.06, 0.06, "frame")
        s.flood((q, 13.1, z), (SIDE - 0.4, 2.0, z + 0.7), 1450, 96, k != 1, None, 0.5)
        if k != 1:  # frosted: the pipes under the sills would throw a hard edge
            s.lamps[-1]["wide"] = 1.5
        s.tube([(SIDE, 13.52, z + 0.08), (q - 0.2, 13.49, z + 0.07), (q + 0.05, 13.35, z + 0.05), (q, 13.2, z)], 0.022, "rubber", 6, SMALL)


def garden(s, z0=3.0, z1=62.0):
    """Lower than the works, calm, and once the best part of her."""
    s.on("Garden")
    x0, x1, top = 5.0, SIDE, 33.5
    # Its own side is flat plate with five tall windows let into it, and the lock's place below the first of them kept clear.
    five = [(z, z + PANE, 13.6, 27.2, 1.0, None) for z in WINDOWS]
    s.wall(x1, z0, z1 - 2, 13.0, 30.6, "crew", five)
    six = [(17.6, 48.4, 9.0, 25.4, 4.2, "crew")]
    s.wall(x0, z0, z1 - 2, -6, 26, "crew", six, -1)
    # The crew's cabins looked out on this side under it: two rows of round ports, a bunk's length apart.
    for j, y in enumerate((1.4, 4.4)):
        for k in range(17):
            z = 8.0 + k * 3.0
            if (j, k) in ((0, 5), (0, 6), (1, 11)):
                continue
            s.ring((x0 - 0.06, y, z), (1, 0, 0), 0.36, 0.3, 0.12, "worn", 12)
            s.turned((x0 - 0.02, y, z), (-1, 0, 0), [(0.33, 0), (0, 0.05)], "glass", 10, SMALL)
    s.walk((x0, -0.4, 8), (x0, -0.4, 58), 1.4, (-1, 0, 0))
    s.door((x0, -0.35, 24.6), (-1, 0, 0), lit=True)
    s.door((x0, -0.35, 54.5), (-1, 0, 0), lit=True)
    s.ladder((x0, -0.4, 56.8), (x0, 26, 56.8), (-1, 0, 0))
    s.box(x0 - 1.3, x0, 25.6, 26.4, 16.6, 49.4, "crew", 0.1)  # a brow over the great windows, for the sun is on them too
    for k in range(9):
        s.slab([(x0 - 1.2, 25.7, 17.4 + k * 3.9), (x0, 25.7, 17.4 + k * 3.9), (x0, 27.6, 17.4 + k * 3.9)], 0.16, "crew", SMALL)
    under = [(x0, -6), (x0 + 3, -10.6), (x0 + 7, -13.4), (x1 - 7, -13.4), (x1 - 3, -10.6), (x1, -6)]
    over = [(x1, 30.6), (x1 - 0.8, 32.2), (x1 - 3.2, top), (x0 + 9, top), (x0 + 3, 30.6), (x0, 26)]
    for ring, in ((under,), (over,)):
        v = [(x, y, z) for z in (z0, z1 - 2) for x, y in ring]
        n = len(ring)
        f = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]
        mid = Vector((25, 12, 30))
        f = [q if (Vector(v[q[1]]) - Vector(v[q[0]])).cross(Vector(v[q[3]]) - Vector(v[q[0]])).dot(Vector(v[q[0]]) - mid) > 0 else q[::-1] for q in f]
        s.put(v, f, "crew", BIG, None, False)
    whole = [(x0, -6), (x0 + 3, -10.6), (x0 + 7, -13.4), (x1 - 7, -13.4), (x1 - 3, -10.6), (x1, -6), (x1, 30.6), (x1 - 0.8, 32.2), (x1 - 3.2, top), (x0 + 9, top), (x0 + 3, 30.6), (x0, 26)]
    s.loft([(z1 - 2.1, whole), (z1, [(25 + (x - 25) * 0.94, 10 + (y - 10) * 0.94) for x, y in whole])], "post")
    windows(s)
    # The ship's best paint, and a band round her at the crew's deck that somebody used to keep up.
    s.box(x1 - 0.05, x1 + 0.3, 29.2, 29.7, z0, z1 - 2, "crew", kind=SMALL)
    for z, high in ((6.2, 3.9), (59.0, 30.4)):
        s.box(x1 - 0.05, x1 + 0.5, -6, high, z - 0.5, z + 0.5, "post", 0.12, BIG)
    below(s)
    # Its roof: skylights shuttered over, a tank for water, a walk, and the boxes the air is dried in.
    s.box(12, 30, top - 0.2, top + 1.0, 27, 47, "crew", 0.3)
    for k in range(4):
        s.box(13, 29, top + 0.9, top + 1.35, 28 + k * 4.7, 32 + k * 4.7, "lid", 0.12, BIG)
    for z in (51.0, 56.5):
        s.turned((10, top + 2.4, z), (1, 0, 0), [(0, 0), (1.4, 0.15), (2.1, 0.8), (2.1, 13.2), (1.4, 13.85), (0, 14)], "blanket", 24)
        for x in (12.5, 21.5):
            s.box(x - 0.3, x + 0.3, top - 0.1, top + 1.2, z - 1.6, z + 1.6, "frame", kind=SMALL)
    for x, z in ((40.5, 24), (40.5, 30), (39.8, 41)):
        s.box(x - 1.5, x + 1.5, top - 0.2, top + 1.7, z - 2, z + 2, "frame", 0.2, SMALL)
        s.turned((x, top + 1.65, z), (0, 1, 0), [(1.1, 0), (1.1, 0.35), (0.95, 0.35), (0, 0.2)], "dark", 18, SMALL)
    s.rail([(42.3, top, 20), (42.3, top, 59.5), (14.5, top, 59.5)])
    s.vent(x1, 4.05, 22.0, 1.7, 1.15, slats=4, stain=4.0)
    s.vent(x1, 3.6, 53.4, 2.6, 1.6, slats=6, stain=7.0)
    # The lamp over it is dead, and somebody has put up another before it on an arm, turned down on the leaf and the wheel.
    way_in(s, -4.6, 34.5)
    s.box(x1 - 0.02, x1 + 0.09, -1.62, -1.30, 34.36, 34.64, "frame", kind=SMALL)
    s.beam((x1, -1.42, 34.5), (x1 + 0.98, -1.42, 34.5), 0.05, 0.07, "frame")
    s.beam((x1 + 0.05, -1.60, 34.5), (x1 + 0.62, -1.44, 34.5), 0.03, 0.03, "frame")
    s.flood((x1 + 0.95, -1.62, 34.5), (x1 + 0.12, -3.6, 34.5), 58, 118, True, None, 0.30)
    s.lamps[-1]["wide"] = 0.5
    s.walk((x1, -4.65, 29), (x1, -4.65, 41), 1.4, (1, 0, 0))
    for k in range(9):  # laid in lengths, each on a flat
        s.box(x1 + 0.10, x1 + 1.36, -4.605, -4.588, 29.03 + 1.4925 * k - 0.03, 29.03 + 1.4925 * k + 0.03, "worn", kind=SMALL)
    s.ladder((x1, -4.6, 40.2), (x1, 9.8, 40.2), (1, 0, 0))
    s.sign("garden", (0, 2.95, 9.68), (0, 0, -1), (0, 1, 0), 0.78, lies_on)
    # Under it the wheels turn, and there is a way in for one to be brought.
    s.box(17, 34, -15.2, -13.2, 32, 55, "works", 0.5)
    for z in (36, 43.5, 51):
        s.turned((25.5, -15.1, z), (0, -1, 0), [(3.1, 0), (3.1, 0.7), (2.6, 1.0), (0, 1.1)], "worn", 28)


def windows(s):
    """Five to the deck side and six to the sun, and every pane of them a size somebody could have carried."""
    x1 = SIDE
    for k in range(5):
        z0, z1, y0, y1 = WINDOWS[k], WINDOWS[k] + PANE, 13.6, 27.2
        s.box(x1 - 0.8, x1 + 0.45, y0 - 0.45, y0 + 0.1, z0 - 0.4, z1 + 0.4, "crew", 0.1, SMALL)
        s.box(x1 - 0.8, x1 + 0.6, y1 - 0.1, y1 + 0.5, z0 - 0.4, z1 + 0.4, "crew", 0.1, SMALL)
        for z in (z0, z1):
            s.box(x1 - 0.8, x1 + 0.45, y0, y1, z - 0.3, z + 0.1 if z == z0 else z + 0.3, "crew", 0.08, SMALL)
        x = x1 - 0.72
        s.put([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], [(3, 2, 1, 0)], "window", BIG, [[(k, 1), (k + 1, 1), (k + 1, 0), (k, 0)]], False)
        for i in range(1, 4):
            z = z0 + (z1 - z0) * i / 4
            s.box(x + 0.02, x + (0.34 if i == 2 else 0.2), y0, y1, z - (0.14 if i == 2 else 0.07), z + (0.14 if i == 2 else 0.07), "crew", kind=SMALL)
        for i in range(1, 7):
            y = y0 + (y1 - y0) * i / 7
            s.box(x + 0.02, x + (0.3 if i == 4 else 0.17), y - 0.06, y + 0.06, z0, z1, "crew", kind=SMALL)
        s.lamps.append({"at": (x1 - 0.66, (y0 + y1) / 2, (z0 + z1) / 2), "way": (1, 0, 0), "watts": 3800.0, "cone": -1, "group": 1, "wide": z1 - z0 - 0.6, "high": y1 - y0 - 0.6})
        # Shutters, folded back beside each; the third has come down on its track and stays there.
        drop = y1 - 3.4 if k == 2 else y1 + 0.5
        s.box(x1 + 0.1, x1 + 0.42, drop, drop + 2.3, z0 - 0.1, z1 + 0.1, "frame", 0.08, SMALL)
        for z in (z0 - 0.55, z1 + 0.55):
            s.box(x1, x1 + 0.3, y0 - 0.4, y1 + 2.6, z - 0.09, z + 0.09, "frame", kind=SMALL)
    curve = lambda y: 9.2 + 3.6 * max(0.0, (y - 12.0) / 13.2) ** 2.0
    for k in range(6):
        z0, z1 = 18.0 + 5.0 * k + 0.35, 23.0 + 5.0 * k - 0.35
        ys = [9.4 + 15.6 * i / 8 for i in range(9)]
        v = [(curve(y) - 0.4, y, z) for y in ys for z in (z0, z1)]
        s.put(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], "window", BIG, [[(5 + k, 1 - i / 8), (6 + k, 1 - i / 8), (6 + k, 1 - (i + 1) / 8), (5 + k, 1 - (i + 1) / 8)] for i in range(8)], False)
        for z in (z0, (z0 + z1) / 2, z1):
            for a, b in zip(ys, ys[1:]):
                w = 0.35 if z != (z0 + z1) / 2 else 0.14
                s.beam((curve(a) - 0.5, a, z), (curve(b) - 0.5, b, z), w, 0.4, "crew")
        for y in ys[1:-1]:
            s.box(curve(y) - 0.62, curve(y) - 0.3, y - 0.07, y + 0.07, z0, z1, "crew", kind=SMALL)
    s.lamps.append({"at": (8.2, 16, 33), "way": (-1, 0, 0), "watts": 5200.0, "cone": -1, "group": 1, "wide": 29.0, "high": 13.0})


def wheelhouse(s, z=11.0, y=36.5):
    """A long low house behind the hall's roof that carries on out past her side, so that whoever steers can see her throat."""
    s.on("Garden")
    s.loft([(z - 7.4, soft(chamfered(14, 57.4, y + 0.6, y + 7.8, 1.6), 0.4, 1)), (z - 6, soft(chamfered(13, 58, y, y + 8.6, 2.0), 0.4, 1)), (z + 5, soft(chamfered(13, 58, y, y + 8.6, 2.0), 0.4, 1)), (z + 6, soft(chamfered(13.4, 57.4, y + 0.6, y + 7.8, 1.6), 0.4, 1))], "crew")
    s.loft([(z + 5.8, soft(chamfered(15, 40, y, y + 6.4, 1.6), 0.4, 1)), (z + 15, soft(chamfered(15, 40, y, y + 6.0, 1.6), 0.4, 1))], "crew")
    s.box(18, 38, 32.5, y + 0.6, z - 5, z + 8, "crew", 0.4)
    # The windows go right round the end of it that hangs out, leaning out at the top, under a brow.
    a, b = y + 4.0, y + 6.5
    s.box(33, 58.5, b, b + 0.4, z - 8.6, z + 6.5, "crew", 0.1, BIG)
    for k in range(19):
        x = 34 + k * 1.24
        s.slab([(x, a, z - 7.5), (x + 1.08, a, z - 7.5), (x + 1.08, b, z - 8.05), (x, b, z - 8.05)], 0.06, "glass", SMALL)
    for k in range(8):
        q = z - 6.0 + k * 1.42
        s.slab([(58.08, a, q), (58.08, a, q + 1.24), (58.5, b, q + 1.24), (58.5, b, q)], 0.06, "glass", SMALL)
    for x in (48.2, 54.6):
        s.tube([(x, y + 0.6, z - 3), (SIDE, y - 6.5, z - 3)], 0.42, "crew")
        s.tube([(x, y + 0.6, z + 3), (SIDE, y - 6.5, z + 3)], 0.42, "crew")
    s.rail([(47, y + 8.6, z - 5.6), (57.6, y + 8.6, z - 5.6), (57.6, y + 8.6, z + 4.6), (16, y + 8.6, z + 4.6)])
    s.walk((47, y - 0.1, z + 6), (57.8, y - 0.1, z + 6), 1.2, (0, 0, 1))
    s.door((52, y + 0.4, z + 6.0), (0, 0, 1))
    s.lattice((27, y + 8.5, z), (27, y + 14, z), 1.0, "frame", 0.08, 0.035)
    s.beam((24.4, y + 14.2, z - 0.8), (29.6, y + 14.2, z + 0.8), 0.5, 0.7, "crew")
    for x, h in ((43, 6.5), (44.4, 4.2), (37, 5.2)):
        s.wire((x, y + 8.5, z + 3), (x, y + 8.5 + h, z + 3), 0.045, "frame")
    s.turned((49.5, y + 8.5, z - 1.5), (0, 1, 0), [(0.9, 0), (0.9, 0.8), (1.3, 1.2), (1.35, 1.9), (0.9, 2.7), (0, 3.0)], "crew", 18, SMALL)
    s.tube([(57.4, y + 8.5, z), (57.4, y + 11.2, z)], 0.08, "frame", kind=SMALL)
    s.beacon((57.4, y + 11.2, z), 90)
    s.flood((56.6, y - 0.4, z - 5.4), (47, 12, -24), 7000, 80, True, (56.6, y + 0.5, z - 5), 0.9)
    s.flood((56.6, y - 0.4, z + 5.0), (45, 16, 52), 4200, 95, False, (56.6, y + 0.5, z + 5), 0.9)
    s.sign("name2", (36.0, y + 2.4, z - 7.05), (-1, 0, 0), (0, 0.97, -0.2), 1.7)


def fire_house(s, z1=124.0):
    """Over the long fire and round it, from the garden's last wall to the aft plug; the sleepers lie in the top of it. Ribs and lagging."""
    s.on("Fire")
    s.loft([(z, soft(chamfered(9, 40, -11, y, 6), 0.8, 2)) for z, y in ((61, 26), (99, 24), (110, 17), (z1, 17))], "works")
    for k in range(8):
        z = 66 + k * 7.6
        y = 26 - 2 * (z - 61) / 38 if z < 99 else 24 - 7 * min(1, (z - 99) / 11)
        ring = lambda o: chamfered(9 - o, 40 + o, -11 - o, y + o, 6 + o * 0.4)
        s.loft([(z - 0.5, ring(0.75)), (z + 0.5, ring(0.75))], "works", True)
    s.ring((*AXIS, z1 + 1), (0, 0, 1), 9.5, 5, 4, "coil", 48)
    s.ring((*AXIS, z1 + 4.2), (0, 0, 1), 8.2, 1.4, 2.0, "worn", 48)
    # Heat comes off the fire's own coils in lagged pipes as thick as a man is tall, over her side and down to the blades.
    for j, z in enumerate((70, 77.6, 85.2, 92.8)):
        s.tube([(33 + j * 0.4, 25, z + 3.6), (41.4, 23.6, z + 3.6), (42.4, 20, z + 3.6), (42.4, -8 - j * 0.6, z + 3.6), (40.4, -12.6 - j * 0.6, z + 3.6), (30, -14.2, z + 5), (25 + j, -14.2, z + 12)], 0.85, "lagging", 14, BIG)
        for y in (16, 8, 0):
            s.box(39.6, 43.6, y - 0.2, y + 0.2, z + 3.6 - 1.05, z + 3.6 + 1.05, "frame", kind=SMALL)
    s.box(13, 34, 23.5, 27.6, 66, 92, "crew", 0.6)
    for k in range(4):  # the sleepers' own lids, and by the last a lamp somebody left
        s.box(15 + k * 4.6, 18.6 + k * 4.6, 27.4, 28.1, 72, 86, "lid", 0.2, BIG)
    s.door((34, 24.4, 82), (1, 0, 0), lit=True)
    s.rail([(36.5, 24.9, 64), (36.5, 24.2, 97)])
    s.ladder((40, -3, 106.5), (40, 12, 106.5), (1, 0, 0))
    s.door((40, -2.8, 104), (1, 0, 0), lit=False)
    s.walk((40, -2.85, 101), (40, -2.85, 109), 1.3, (1, 0, 0))
    for z in (100, 114):
        s.vent(40, 6.5, z, 2.8, 2.0, stain=9)
        s.vent(9, 6.5, z, 2.8, 2.0, -1, stain=9)
    for z, on in ((63.5, 1), (98.5, 1), (118, 0)):
        s.flood((44.2, 16.5, z), (39, 0, z + 8), 3000, 115, bool(on), (40, 17, z), 0.7)
    s.flood((6.5, 14, 80), (10, 0, 92), 2600, 115, True, (9, 15, 80), 0.7)
    s.doubler(40, 101, 110, -0.4 + 9, 12.6, "works")
    s.sign("fire", (40.1, 12.2, 118.6), (0, 0, -1), (0, 1, 0), 1.4)


# --- aft: the girder, the drums, the blades, the bells --------------------------------------------

G0, G1, BAYS = 124.0, 390.0, 14


def girder(s):
    """An open girder round the line the fire leaks out by. Nobody was meant to live here."""
    s.on("Girder")
    s.truss(10.5, 37.9, -10, 18, G0, G1, BAYS, 1.25, 0.55, "girder", {(9, 37.9)})
    step = (G1 - G0) / BAYS
    # One brace has gone, and two thin bars are welded in for it.
    a = G0 + 9 * step
    s.tube([(38.3, -9, a + step), (38.3, 17, a + 2)], 0.2, "worn", 6)
    s.tube([(38.5, -9, a + step - 2), (38.5, 17, a)], 0.2, "worn", 6)
    for k in range(7):  # the rings that lead what leaks from the fire out to the stern
        z = 143 + k * 38
        s.ring((*AXIS, z), (0, 0, 1), 7.0, 3.0, 1.9, "coil", 44)
        for d in (-1.9, 1.9):
            s.ring((*AXIS, z + d), (0, 0, 1), 7.1, 0.5, 2.7, "worn", 44)
        for q in range(4):
            t = q * math.tau / 4 + math.pi / 4
            o = Vector((math.cos(t), math.sin(t), 0))
            corner = Vector((10.5 if o.x < 0 else 37.9, -10 if o.y < 0 else 18, z))
            s.tube([Vector((*AXIS, z)) + o * 8.2, corner], 0.32, "girder", 6)
        s.tube([(AXIS[0] + 5, AXIS[1] + 6.0, z), (34, 14, z), (37.0, 16.4, z + 1)], 0.25, "rubber", 6)
    # Propellant, power and the crew's way, all along one side of it.
    for x, y, r, m in ((35.6, 16.0, 0.6, "lagging"), (35.4, 14.4, 0.35, "pipe"), (35.6, 13.4, 0.22, "pipe")):
        s.tube([(x, y, G0 - 2), (x, y, G1)], r, m)
    s.box(35.8, 37.4, 11.6, 11.9, G0, G1, "frame", kind=SMALL)
    for k in range(5):
        s.tube([(36.0 + k * 0.3, 12.0, G0), (36.0 + k * 0.3, 12.0, G1)], 0.11, "rubber", 4, SMALL)
    s.box(33.6, 35.0, -8.9, -8.8, G0, G1, "grate", kind=SMALL)
    s.rail([(33.6, -8.8, G0), (33.6, -8.8, G1)], every=2.4)
    s.rail([(35.0, -8.8, G0), (35.0, -8.8, G1)], every=2.4)
    for z in (171, 263):  # two huts on it, and in each somebody left the light on
        s.box(32, 39, -8.7, -2.2, z - 6, z + 6, "crew", 0.5)
        s.box(33, 38, -2.4, -1.6, z - 4, z + 4, "frame", 0.15, BIG)
        s.ring((39.05, -4.9, z), (1, 0, 0), 0.72, 0.3, 0.2, "worn", 20)
        s.put([Vector((39.08, -4.9 + 0.66 * math.sin(q * math.tau / 12), z + 0.66 * math.cos(q * math.tau / 12))) for q in range(12)], [tuple(range(12))[::-1]], "window", BIG, [[(20.5 + 0.4 * math.cos(q * math.tau / 12), 0.5 - 0.4 * math.sin(q * math.tau / 12)) for q in range(12)]], False)
        s.door((39.0, -8.6, z + 3.6), (1, 0, 0), lit=z == 171)
        s.walk((39.0, -8.65, z - 4), (39.0, -8.65, z + 5.6), 1.2, (1, 0, 0))
        s.lamps.append({"at": (39.5, -4.9, z), "way": (1, 0, 0), "watts": 60.0, "cone": -1, "group": 1, "wide": 1.0, "high": 1.0})
    for k in (1, 4, 7, 10, 12):
        z = G0 + k * step
        s.flood((36.6, 17.2, z), (26, -8, z + 13), 5200, 110, k != 10, size=0.8)
        s.flood((11.8, -8.8, z), (22, 16, z - 10), 3600, 110, k in (1, 7, 12), size=0.8)
    # Four more, on arms, that whoever walks to the stern lights the way ahead by: they look forward along her, so from astern she is not black.
    for z in (188.0, 245.0, 302.0, 359.0):
        s.tube([(37.9, 18.0, z), (41.5, 18.6, z), (44.0, 17.6, z)], 0.16, "frame", kind=SMALL)
        s.tube([(37.9, 13.0, z), (41.5, 18.6, z)], 0.10, "frame", kind=SMALL)
        s.work_lamp((44.0, 16.2, z), (27.0, -9.0, z - 17), (44.0, 17.6, z), ALONG)
    for k in (2, 8):
        s.ladder((37.9, -8.6, G0 + k * step + 1.2), (37.9, 18.6, G0 + k * step + 1.2), (1, 0, 0))
    drums(s)
    awning(s)
    stern(s)


DRUM = 13.2


def drums(s):
    """Six of ice, each 29,000 cubic metres: ribbed, strapped, and wrapped in cloth that has gone yellow and come away."""
    s.on("Drums")
    r, h = DRUM, 31.5
    for k in range(3):
        for j, x in enumerate((10.2, 38.2)):
            c = Vector((x, 33.4, 164 + k * 70))
            prof = [(0, -h), (r * 0.36, -h + r * 0.03), (r * 0.62, -h + r * 0.12), (r * 0.82, -h + r * 0.27), (r * 0.95, -h + r * 0.45), (r, -h + r * 0.66), (r, h - r * 0.66), (r * 0.95, h - r * 0.45), (r * 0.82, h - r * 0.27), (r * 0.62, h - r * 0.12), (r * 0.36, h - r * 0.03), (0, h)]
            s.turned(c, (0, 0, 1), prof, "blanket", 56)
            for q in range(9):
                s.ring(c + Vector((0, 0, -20.8 + q * 5.2)), (0, 0, 1), r + 0.16, 0.42 if q % 4 else 1.3, 0.45 if q % 4 else 0.7, "frame" if q % 4 == 0 else "blanket", 56)
            for e in (-1, 1):  # the man-hole in each end, and what she drinks through
                s.turned(c + Vector((0, 0, e * (h - 0.3))), (0, 0, e), [(2.2, 0), (2.2, 0.5), (1.7, 0.5), (1.6, 0.9), (0, 1.1)], "worn", 24)
            s.tube([c + Vector((0, 0, h + 0.6)), c + Vector((0, 0, h + 1.8)), c + Vector((0, -6, h + 2.2)), Vector((24 + (x - 24) * 0.8, 18.8, c.z + h + 2.0)), Vector((35.4, 15.6, c.z + h + 2.0))], 0.45, "lagging", 8)
            for z in (-20.8, 0, 20.8):  # the cradles it lies in
                for d in (-1, 1):
                    s.slab([(x + d * 1.5, 18.6, c.z + z), (x + d * 9.6, 18.6, c.z + z), (x + d * 9.6, 24.6, c.z + z), (x + d * 5.6, 21.9, c.z + z), (x + d * 1.5, 20.4, c.z + z)], 0.7, "girder")
            o = 1 if j else -1
            for y in (30.8, 32.6, 34.4, 36.2):
                s.wire(c + Vector((o * (r + 0.55), y - 33.4, -21)), c + Vector((o * (r + 0.55), y - 33.4, 21)), 0.09, "pipe")
            s.sign(f"drum{k * 2 + j + 1}", c + Vector((o * (r * math.cos(-0.12) + 0.12), r * math.sin(-0.12) - 2.2, 7.8 * (1 if k != 1 else -1))), (0, 0, -o), (-0.25 * o, 1, 0), 4.6)
    s.torn += [{"at": (38.2 + 12.4, 38, 186), "r": 8.5}, {"at": (38.2 + 13, 31, 214), "r": 6.0}, {"at": (38.2 + 9.4, 24, 254), "r": 9.0}, {"at": (38.2 + 6, 45, 318), "r": 12.0}, {"at": (38.2 + 12.5, 36, 296), "r": 7.0}, {"at": (10.2 - 11, 40, 160), "r": 7.0}, {"at": (10.2 - 8, 43, 309), "r": 14.0}, {"at": (10.2 - 12, 27, 238), "r": 6.5}, {"at": (38.2, 33, 132.5), "r": 7.0}]
    # Cloth that has come right away and stands out from it, stiff.
    rng = random.Random(5)
    for t in s.torn[:6]:
        c = Vector(t["at"])
        mid = Vector((38.2 if c.x > 24 else 10.2, 33.4, c.z))
        o = (c - mid).normalized()
        for i in range(3):
            z = c.z + rng.uniform(-1, 1) * t["r"] * 0.8
            w = rng.uniform(1.2, 2.6)
            down = Vector((o.y, -o.x, 0)) * (1 if o.x > 0 else -1)
            # It curls off the drum further and further down, and is torn along its foot.
            turn = lambda d: mid + (o * math.cos(d / DRUM) + down * math.sin(d / DRUM)) * (DRUM + 0.25 + 0.035 * d ** 2.2) + Vector((0, 0, z - c.z))
            row = [[turn(d) + Vector((0, 0, w * e * (1 - 0.05 * d))) for e in (-1, 0, 1)] for d in (0, 1.4, 2.7, 3.8)]
            row[3] = [q + (turn(3.8 + e) - turn(3.8)) for q, e in zip(row[3], (0.8, -0.7, 0.3))]
            for a, b in zip(row, row[1:]):
                for i in range(2):
                    s.slab([a[i], a[i + 1], b[i + 1], b[i]], 0.09, "blanket", SMALL)


def awning(s):
    """What keeps the sun off them: one long cloth on hoops, slack between them, and gone in rags over the last."""
    s.on("Awning")
    y0, x0, x1, z0, step = 50.4, -7.0, 55.0, 128.0, 3.0
    nx, nz = 20, 70

    def left(i, j):
        z, x = z0 + (j + 0.5) * step, x0 + (i + 0.5) * (x1 - x0) / nx
        rag = 9 * math.sin(i * 1.3) + 5 * math.sin(i * 3.1 + 1)
        end = 268 + rag + max(0.0, 26 - x) * 2.6
        if z > end:
            return False
        for a, b, r in ((44, 176, 7.5), (12, 231, 10.0), (36, 247, 6.0)):
            if math.hypot(x - a, (z - b) * 0.8) < r + 2.2 * math.sin(i * 2.1 + j * 1.7):
                return False
        return True
    v = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            z, x = z0 + j * step, x0 + i * (x1 - x0) / nx
            sag = -1.1 * math.sin(math.pi * ((z - z0) % 17.5) / 17.5) - 0.5 * math.sin(math.pi * (i % 5) / 5) + 0.25 * math.sin(i * 2.3 + j * 1.1)
            v.append((x, y0 + sag, z))
    f = []  # in threes, or its two faces would be bent across different corners and go through each other
    for j in range(nz):
        for i in range(nx):
            if left(i, j):
                a, b, c, d = j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i
                f += [(a, b, c), (a, c, d)]
    n = len(v)
    top = [q[::-1] for q in f]
    s.put(v + [(x, y - 0.05, z) for x, y, z in v], top + [tuple(n + k for k in q) for q in f], "cloth", BIG, None, False)
    for k in range(13):
        z = z0 + k * 17.5
        s.tube([(x0 - 1, y0 + 0.2, z), (x1 + 1, y0 + 0.2, z)], 0.28, "girder", 6)
        if k % 2 == 0 or k == 11:
            for a, b in ((24.2, 18.5), ):
                s.lattice((a, b, z), (a, y0, z), 1.6, "girder", 0.16, 0.07)
            for x in (x0, x1):
                s.tube([(24.2 + (x - 24.2) * 0.05, 40, z), (x, y0, z)], 0.16, "girder", 5)
    for x in (x0, 24.2, x1):
        s.tube([(x, y0 + 0.4, z0 - 1), (x, y0 + 0.4, z0 + 211)], 0.2, "girder", 6)
    s.tube([(24.2, y0 + 0.4, z0), (24.2, y0 + 3.4, z0)], 0.1, "girder", kind=SMALL)
    s.beacon((24.2, y0 + 3.4, z0), 80)


def blades(s):
    """Her heat goes off below, from one row of blades, always in her shade: one gone, one broken short, one hung since from another ship."""
    s.on("Blades")
    s.box(20.6, 27.8, -17, -10.6, 126, 392, "works", 0.5)
    for z in range(130, 392, 9):
        s.box(20.2, 28.2, -17.3, -10.4, z - 0.25, z + 0.25, "works", kind=SMALL)
    for x, r in ((29.0, 0.9), (30.7, 0.6)):  # out and back
        s.tube([(x, -12.4, 112), (x, -12.4, 392)], r, "lagging", 12, BIG)
    for k in range(10):
        blade(s, k, 131 + k * 26, 108 - 3.4 * k, 19.5, 0.22)


#: Panels that are gone, and panels that have gone dead and pale: blade, row, which of the two.
GONE = {(0, 9, 1), (1, 3, 0), (3, 11, 0), (3, 11, 1), (3, 10, 1), (5, 6, 1), (6, 9, 0), (6, 10, 0), (9, 2, 1), (9, 8, 0), (9, 8, 1)}
DEAD = {(0, 4, 0), (0, 5, 0), (1, 10, 1), (2, 7, 0), (2, 7, 1), (2, 8, 1), (5, 2, 0), (5, 3, 0), (6, 1, 1), (9, 5, 1), (3, 5, 0)}


def blade(s, k, z, long, wide, rake, x=24.2, y=-17.0):
    """Two columns of thin black panels, held between a feed pipe down the front of them and the return behind, with a tie across at every joint."""
    slim, rows = 0.74, 12
    if k == 7:  # gone: the stub of its feed, blanked
        s.tube([(x, y + 1, z + 2), (x, y - 15, z + 5)], 0.75, "worn", 10, BIG)
        s.ring((x, y - 14, z + 4.8), (0, -1, 0.2), 0.9, 0.5, 0.5, "worn", 16)
        return
    other = k == 8
    if other:
        long, wide, rake, slim, rows = 62.0, 23.0, 0.02, 0.95, 7
    short = 5 if k == 4 else rows

    def at(u, t):  # u across it, t down it, both 0 to 1
        return Vector((x, y - long * t, z + long * rake * t + wide * (1 - (1 - slim) * t) * u))
    end = short / rows + (0.09 if k == 4 else 0)
    s.tube([at(0, -0.02), at(0, end)], 0.72, "worn" if other else "lagging", 12, BIG)
    s.tube([at(1, -0.02), at(1, end - (0.1 if k == 4 else 0))], 0.42, "pipe", 8, BIG)
    s.beam(at(0.5, 0), at(0.5, end if k != 4 else 0.36), 0.5, 0.5, "frame", SMALL, Vector((1, 0, 0)))
    s.beam(at(-0.06, 0.0) + Vector((0, 0.6, 0)), at(1.06, 0.0) + Vector((0, 0.6, 0)), 1.5, 1.3, "frame", BIG)
    for r in range(short + 1):
        t = r / rows
        if k == 4 and r == short:
            continue
        for o in (-0.42, 0.42):
            s.beam(at(-0.04, t) + Vector((o, 0, 0)), at(1.04, t) + Vector((o, 0, 0)), 0.14, 0.5, "frame")
        for u in (0.0, 0.5, 1.0):
            c = at(u, t)
            s.box(c.x - 0.8, c.x + 0.8, c.y - 0.35, c.y + 0.35, c.z - 0.5, c.z + 0.5, "worn", kind=SMALL)
        if r < rows:
            for u in (0.06, 0.52):  # the small pipes from the header into each panel
                s.tube([at(u, t + 0.004) + Vector((0.34, 0, 0)), at(u + 0.42, t + 0.004) + Vector((0.34, 0, 0))], 0.13, "pipe", 5, SMALL)
    gap = 0.045 / (wide / 19.5)
    for r in range(short):
        for c in (0, 1):
            if (k, r, c) in GONE:
                continue
            u0, u1, t0, t1 = 0.045 + 0.48 * c, 0.045 + 0.48 * c + 0.48 - gap, (r + 0.05) / rows, (r + 0.95) / rows
            q = [at(u0, t0), at(u1, t0), at(u1, t1), at(u0, t1)]
            if k == 4 and r == short - 1:
                q = [q[0], q[1], at(u1, t1 - 0.05 * (2 - c)), at((u0 + u1) / 2, t1 + 0.012), at(u0, t1 - 0.03)]
            m = "leaf_other" if other else "leaf_dead" if (k, r, c) in DEAD else "leaf"
            s.slab([Vector((x + (0.05 if (r + c) % 2 else -0.05), p.y, p.z)) for p in q], 0.16, m)
    if k not in (4, 8):
        for o in (-1, 1):
            s.wire((x + o * 5, y + 3, z + 6), at(0.5, 0.42) + Vector((o * 0.6, 0, 0)), 0.05, "rope")
    s.sign(f"leaf{k + 1}", at(0.3, 0.04) + Vector((0.75, -2.6, 0)), (0, 0, -1), (0, 1, 0), 2.6)


def stern(s):
    s.on("Stern")
    x, y = AXIS
    s.box(9, 39.4, -11.4, 19.4, 388, 392, "girder", 1.0)
    s.loft([(391.5, soft(chamfered(8.4, 40, -12, 20, 5), 0.6, 1)), (398, soft(chamfered(8.4, 40, -12, 20, 5), 0.6, 1)), (402, soft(chamfered(12, 36.4, -8.3, 16.1, 5), 0.6, 1))], "works")
    s.turned((x, y, 401), (0, 0, 1), [(15.6, 0), (16.4, 0.8), (16.4, 1.6), (6.5, 2.4)], "scoured", 56)
    z, great, n = 406, 17.0, 64
    prof = [(5.2, -9), (6.0, -5), (5.4, -1), (5.0, 1), (6.4, 5), (8.8, 12), (11.6, 22), (14.2, 33), (great, 47)]
    s.turned((x, y, z), (0, 0, 1), prof + [(great - 0.35, 47), (13.8, 33), (11.2, 22), (8.4, 12), (6.0, 5), (4.6, 1), (0, 0)], "bell", n)
    for h, r in ((3, 5.7), (7, 7.1), (12, 8.9), (17, 10.4), (22.5, 11.8), (28, 13.1), (33.5, 14.4), (39, 15.6), (46.6, 17.1)):
        s.ring((x, y, z + h), (0, 0, 1), r + 0.25, 0.7 if h < 46 else 1.0, 0.6, "worn" if h > 5 else "coil", n)
    s.ring((x, y, z - 5), (0, 0, 1), 7.4, 2.6, 2.4, "coil", 40)
    s.ring((x, y, z + 9.4), (0, 0, 1), 8.9, 1.5, 1.5, "lagging", 40)  # what the cooling goes in by
    for q in range(6):
        t = q * math.tau / 6 + 0.3
        o = Vector((math.cos(t), math.sin(t), 0))
        s.tube([Vector((x, y, 402)) + o * 13.5, Vector((x, y, z + 12)) + o * 9.3], 0.4, "frame", 8)
        s.tube([Vector((x, y, 401)) + o * 9.0, Vector((x, y, z + 2)) + o * 9.4, Vector((x, y, z + 9.4)) + o * 9.2], 0.42, "lagging", 8)
    for bx, by, r, m in ((5.6, 18, 8.0, "old"), (42.0, -8, 6.5, "old")):  # the two she was built with
        s.turned((bx, by, 402), (0, 0, 1), [(r * 0.5, -r * 1.3), (r * 0.5, -r * 0.5), (r * 0.36, 0), (r * 0.62, r * 0.7), (r * 0.86, r * 1.6), (r, r * 2.4), (r * 0.96, r * 2.4), (r * 0.55, r * 0.7), (0, 0)], m, 40)
        for h in (0.75, 1.35, 1.95, 2.38):
            s.ring((bx, by, 402 + r * h), (0, 0, 1), r * (0.36 + 0.64 * (h / 2.4) ** 0.75) + 0.12, 0.5, 0.5, "worn", 40)
        s.tube([(bx, by, 402 - r), (x + (bx - x) * 0.6, y + (by - y) * 0.6, 396)], 1.4, "worn", 12, BIG)
    s.rail([(12, 20, 392), (36, 20, 392)])
    s.rail([(40, 14, 392.5), (40, 14, 397.5)], up=(1, 0, 0))
    s.door((40, 6, 394.6), (1, 0, 0), lit=False)
    s.lattice((36, 20, 396), (36, 31, 396), 0.9, "frame", 0.08, 0.035)
    s.beacon((36, 31, 396), 900)
    s.flood((37.0, 29, 396.2), (30, 12, 425), 9000, 100, True, (36, 29, 396), 0.9)
    s.flood((44.5, 0, 399.5), (30, -4, 432), 7000, 105, True, (39, 0, 396), 0.9)
    s.flood((3.5, 2, 399.5), (18, 0, 428), 6000, 105, False, (9, 2, 396), 0.9)


# --- what is painted on her ----------------------------------------------------------------------

def paint(s):
    s.on("Fore")
    s.sign("name", (X1 + 0.12, -1.6, -327.0), (0, 0, -1), (0, 1, 0), 9.6)
    s.sign("number", (X1 + 0.12, -8.4, -436.0), (0, 0, -1), (0, 1, 0), 2.4)
    s.sign("name", (X0 - 0.12, -1.6, -341.0), (0, 0, 1), (0, 1, 0), 9.6)
    for k in range(HOLDS):
        z = HOLD0 + PITCH * (k + 0.5)
        s.on("Fore" if k < 4 else "Hold")
        if k not in (1, 2, 4, 5):  # those went with the plate they were on
            s.sign(f"hold{k + 1}", (X1 + 0.12, 2.0, HOLD0 + PITCH * k + 4.5), (0, 0, -1), (0, 1, 0), 2.6)
        if k not in (4, 5, 6):
            s.sign(f"hold{k + 1}", (X0 - 0.12, 2.0, HOLD0 + PITCH * k + 4.5), (0, 0, 1), (0, 1, 0), 2.6)
    # Frames are counted from the bow, one in ten painted, as anybody mending her needs.
    for n in range(1, 13):
        z = HOLD0 + n * 25
        if any(a - 2 < z < b + 2 for a, b, rows in SKINNED if 20 in rows):
            continue
        s.on("Fore" if z < -290 else "Hold")
        s.sign(f"fr{n * 10}", (X1 + 0.12, -9.4 if n % 2 else -9.0, z), (0, 0, -1), (0, 1, 0), 0.9)
    s.on("Works")
    for n, z in ((140, -88), (150, -64), (160, -34), (170, -14)):
        s.sign(f"fr{n}", (SIDE + 0.12, 3.2, z + 2.0), (0, 0, -1), (0, 1, 0), 0.9)


# --- last, for nothing on her may move from its place on the pages: small things only -------------

def into(s, at, way, r, reach=0.5, wide=None):
    """Where a pipe goes into a wall: a plate bolted over the hole as far out as `reach`, a flange on that and a collar the pipe stands in."""
    at, way = Vector(at), Vector(way).normalized()
    w = wide or r * 2 + 0.95
    a, b = [Vector(q) for q in ((0, 1, 0), (0, 0, 1)) ] if abs(way.x) > 0.5 else [Vector(q) for q in ((1, 0, 0), (0, 0, 1))]
    s.slab([at + way * (reach / 2) + (a * i + b * j) * w / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], reach, "worn", SMALL)
    s.turned(at + way * reach, way, [(r + 0.30, 0), (r + 0.30, 0.10), (r + 0.10, 0.12), (r + 0.10, 0.26), (r, 0.28)], "frame", 14, SMALL)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.turned(at + way * reach + (a * i + b * j) * (w / 2 - 0.13), way, [(0.07, 0), (0.07, 0.07), (0, 0.07)], "frame", 6, SMALL)


def blind(s, at, way, r, m="worn"):
    """The end of a line that goes no further: a flange, the blank bolted over it, and the ring one lifts that off by."""
    s.turned(at, way, [(r * 0.9, -0.16), (r + 0.17, -0.16), (r + 0.17, 0.10), (r * 0.6, 0.12), (0, 0.12)], m, 14, SMALL)


def ended(s):
    """No line of hers just stops: it goes in through her side, or it has a blank on it."""
    s.on("Stay")
    for r, high, low, start, end in ((0.24, 15.1, 12.35, 3.2, 34.8), (0.15, 14.35, 11.7, 5.6, 31.6)):
        x = SIDE + 0.85
        into(s, (SIDE, low, end), (1, 0, 0), r)
        for q in (0.62, 0.78):  # and the elbow can be taken off
            s.turned((x, low, end - q), (0, 0, -1), [(r, 0), (r + 0.13, 0), (r + 0.13, 0.12), (r, 0.12)], "worn", 14, SMALL)
        # Forward it fed what is not there now. It was shut off at a valve, and a blank with a tag was bolted over its end.
        blind(s, (x, high, start), (0, 0, -1), r * 1.25, "frame")
        z = start + 0.95
        s.turned((x, high, z - 0.42), (0, 0, 1), [(r, 0), (r + 0.17, 0), (r + 0.17, 0.12), (r + 0.10, 0.20), (r + 0.10, 0.64), (r + 0.17, 0.72), (r + 0.17, 0.84), (r, 0.84)], "frame", 14, SMALL)
        s.tube([(x, high, z), (x + r + 0.62, high, z)], 0.07, "worn", 8, SMALL)
        s.ring((x + r + 0.60, high, z), (1, 0, 0), 0.26 + r * 0.8, 0.08, 0.08, "signal", 16, SMALL)
        for q in range(3):
            w = Vector((0, math.sin(q * math.pi / 3), math.cos(q * math.pi / 3))) * (0.26 + r * 0.8)
            c = Vector((x + r + 0.60, high, z))
            s.tube([c - w, c + w], 0.03, "signal", 4, SMALL)
        s.box(SIDE - 0.1, x + 0.1, high - r - 0.22, high - r - 0.02, start + 0.12, start + 0.32, "frame", kind=SMALL)  # what holds it off her side
        s.box(x - 0.03, x + 0.03, high - r - 0.75, high - r - 0.2, start - 0.02, start + 0.38, "crew", kind=SMALL)
    for a, b in ((-430, -400), (-360, -277.5), (-217, -106)):
        s.on("Fore" if a < -290 else "Hold")
        for j, r in enumerate((0.32, 0.2, 0.14, 0.42)):
            y = 11.2 - [0, 0.75, 1.25, 2.1][j]
            blind(s, (X1 + 0.55, y, a + j), (0, 0, -1), r)
            blind(s, (X1 + 0.55, y, b - j * 0.8), (0, 0, 1), r)
    s.on("Works")
    for y, r, m in ((29.8, 0.34, "lagging"), (30.55, 0.2, "pipe"), (29.65, 0.16, "pipe")):
        x = SIDE + 1.0 + r * 1.5
        blind(s, (x, y, -102), (0, 0, -1), r)
        blind(s, (x, y, 5.4), (0, 0, 1), r)
    for j, r in enumerate((0.3, 0.3, 0.18)):
        for z, d in ((-94, -1), (14, 1)):
            blind(s, (FAR - 0.9, 14.2 + j * 0.9, z), (0, 0, d), r)
    for x, r in ((36.2, 0.7), (34.6, 0.4), (37.4, 0.25)):
        blind(s, (x, 34.4 + r, 60), (0, 0, 1), r)


def caged(s, at, way, foot, wide=1.5):
    """Round a floodlight, so that from far off one sees what it is: a deep can with a hood, bars over its mouth, and a stout arm to her side."""
    at, way, foot = Vector(at), Vector(way).normalized(), Vector(foot)
    a = way.cross(Vector((0, 1, 0))).normalized()
    u = a.cross(way)
    w, h = wide / 2, wide * 0.38
    back, lip = at - way * wide * 0.75, at + way * 0.10
    ring = lambda c, k: [c + a * i * w * k + u * j * h * k for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    p, q = ring(back, 0.62), ring(lip, 1.0)
    for i in range(4):
        j = (i + 1) % 4
        s.slab([p[i], p[j], q[j], q[i]], 0.06, "frame", SMALL)
    s.slab(p, 0.08, "frame", SMALL)
    s.slab([q[2], q[3], q[3] + way * wide * 0.5 + u * 0.05, q[2] + way * wide * 0.5 + u * 0.05], 0.05, "frame", SMALL)
    for t in (-0.6, -0.2, 0.2, 0.6):
        c = lip + a * w * t
        s.tube([c - u * h, c - u * h * 0.9 + way * 0.24, c + u * h * 0.9 + way * 0.24, c + u * h], 0.035, "frame", 4, SMALL)
    s.tube([back, foot], 0.15, "frame", 8, SMALL)
    s.box(foot.x - 0.4, foot.x + 0.4, foot.y - 0.4, foot.y + 0.4, foot.z - 0.4, foot.z + 0.4, "worn", 0.06, SMALL)


def seen_lamps(s):
    """Her lamps on the side the sun is on, where whatever is thin or white is lost from a hundred metres."""
    for a, b in ((-428, -345), (-318, -280), (-214, -192), (-166, -108)):
        s.on("Fore" if a < -290 else "Hold")
        for z in range(int(a) + 3, int(b), 14):
            s.box(X0 - 0.12, X0 + 0.05, 9.2, 10.6, z - 0.6, z + 0.6, "frame", 0.04, SMALL)
            s.slab([(X0, 10.62, z - 0.62), (X0, 10.62, z + 0.62), (X0 - 0.85, 10.42, z + 0.52), (X0 - 0.85, 10.42, z - 0.52)], 0.06, "frame", SMALL)
            for k in range(6):
                q, w = k * math.tau / 6, Vector((0, math.sin(k * math.tau / 6), math.cos(k * math.tau / 6))) * 0.36
                c = Vector((X0 - 0.1, 9.9, z))
                s.tube([c + w, c + w + Vector((-0.42, 0, 0)), c + w * 0.2 + Vector((-0.52, 0, 0))], 0.035, "frame", 4, SMALL)
    for z in (-420, -300, -205, -140):
        s.on("Fore" if z < -290 else "Hold")
        at = Vector((X0 - 3.8, TOP + 2.2, z))
        caged(s, at, Vector((X0 + 1, LOW + 4, z + 8)) - at, (X0 - 0.3, TOP + 0.9, z))
    s.on("Fire")
    at = Vector((6.5, 14, 80))
    caged(s, at, Vector((10, 0, 92)) - at, (8.9, 14.6, 79.4))


def build():
    s = Ship()
    hold(s)
    bow(s)
    gantry(s)
    berth(s)
    works(s)
    garden(s)
    wheelhouse(s)
    fire_house(s)
    girder(s)
    blades(s)
    paint(s)
    ended(s)
    seen_lamps(s)
    return s


def clear(s):
    """Nothing may stand in the way of the tender's line, of the lance as it turns, or further out than the rocks and the Kettle allow."""
    every = [q for part in s.sections.values() for q in part["v"]]
    line = [Vector((50.35, 11.02, 19)).lerp(Vector((120.5, 147.3, 66.3)), u / 60) for u in range(3, 61)]
    seat = Vector((48.9, 20.4, -56))
    near = min((q - p).length for q in line for p in every)
    lance = [p for p in every if p.x > 55 and abs(math.atan2(p.z - seat.z, p.x - seat.x)) < 1.35 and -0.45 < math.atan2(p.y - seat.y, math.hypot(p.x - seat.x, p.z - seat.z)) < 0.40]
    lo, hi = [min(p[k] for p in every) for k in range(3)], [max(p[k] for p in every) for k in range(3)]
    print("line", [round(q) for q in lo], "to", [round(q) for q in hi], "| nearest to the tender's rope", round(near, 1), "| in the lance's way", len(lance), [tuple(round(c, 1) for c in p) for p in lance[:4]])


if __name__ == "__main__":
    out, *rest = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ship = build()
    clear(ship)
    made = ship.meshes()
    count = lambda kind: sum(len(p.vertices) - 2 for (_, k), o in made.items() for p in o.data.polygons if k == kind)
    print("line triangles: big", count(BIG), "small", count(SMALL), "fine", count(FINE), "| lamps", len(ship.lamps), "| signs", len(ship.signs))
    hullbake.finish(ship, made, out, rest[0] if rest else None)
