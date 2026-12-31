"""Where everything on the ground of the Parasol lies: her steel road, what stands on steel beside it, and the panels of quilt between. Metres from the foot
of her stem, x and z. Used by parasol_ground.py, which draws it, by tools/parasol_plan.py, which wears it, and by parasol_left.py, which lies on it.

WHAT IS FIXED, and by whom: the deck's two rectangles and the rail's gaps (mill_parasol_room.gd), the house's open sides (mill_parasol_deck.gd HOUSE), the
door (MillParasol.LEAF), the trolley and its tracks, the posts, lamps, hatches, reel and boards (mill_parasol_left.gd). A foot goes at y = 0 all over. The road is
at y = 0. The quilt stands up to a hand's depth above that, and nothing of it is solid: a boot goes into it.
"""
import math

DECK = ((-9.0, -26.0, 22.0, 14.0), (22.0, -22.0, 36.0, 22.0))  # x0, z0, x1, z1
FROM, PANEL = (-9.0, -26.0), 2.4
LAID = 0.055      # how high the quilt is where it is sewn down
HEM = 0.062       # and along an edge
KERB = 0.040      # how wide the strip is that holds its edge down
ARC = 20.0        # the light has never come nearer the stem than this


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def disc(x, z, r, n=12, turn=0.0):
    r = r / math.cos(math.pi / n)
    return [(x + r * math.cos((k + 0.5) * math.tau / n + turn), z + r * math.sin((k + 0.5) * math.tau / n + turn)) for k in range(n)]


def turned(x, z, w, d, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x + a * c + b * s, z - a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def inside(p, poly, by=0.0):
    """How far inside a convex ring a place is, metres; the ring goes round either way."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    s = 1 if area > 0 else -1
    return min(s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1])) + by


def clip(poly, a, n):
    """What of a convex ring lies on the side of the line through a that n points to."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        d, e = ((v[0] - a[0]) * n[0] + (v[1] - a[1]) * n[1] for v in (p, q))
        if d >= 0:
            out.append(p)
        if (d > 0) != (e > 0) and abs(d - e) > 1e-9:
            t = d / (d - e)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    ring = []
    for p in out:
        if not ring or math.dist(p, ring[-1]) > 1e-4:
            ring.append(p)
    return ring[:-1] if len(ring) > 1 and math.dist(ring[0], ring[-1]) < 1e-4 else ring


WIDE = 1.6
ROUND = 3.70      # from the stem to the middle of any side of its floor
HOUSE = disc(0, 0, ROUND, 12, math.pi / 12)  # its corners are where the screen's posts are
LOCK, STEM = (7.30, -16.35), (2.56, -2.56)
RAIL = 23.0       # the middle of the road along the rail
CROSS = -2.5      # and of the one from the stem to it
STORE = -12.0     # and of the one from the linen room
DOOR = 14.6       # and of the one to the ward's door


def _along(a, b, wide=WIDE, step=2.4, shift=0.0):
    """Plates end to end from a to b."""
    long = math.dist(a, b)
    ux, uz = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    n = max(1, round(long / step))
    out = []
    for k in range(n):
        s, t = long * k / n, long * (k + 1) / n
        out.append([(a[0] + ux * d - uz * e, a[1] + uz * d + ux * e) for d, e in ((s, -wide / 2), (t, -wide / 2), (t, wide / 2), (s, wide / 2))])
    return out


def _roads():
    """name -> its plates, as convex rings."""
    c, s = math.cos(math.radians(-45)), math.sin(math.radians(-45))
    c2, s2 = math.cos(math.radians(-15)), math.sin(math.radians(-15))
    off_house = lambda ps: [q for q in (clip(clip(p, (ROUND * c, ROUND * s), (c, s)) if True else p, (0, 0), (c, s)) for p in ps) if len(q) > 2]
    lock = [clip(p, (0, CROSS - WIDE / 2), (0, -1)) for p in _along(LOCK, STEM)]
    cross = [clip(p, (ROUND * c, ROUND * s), (c, s)) for p in _along((1.6, CROSS), (21.87, CROSS))]
    cross = [q for p in cross for q in (clip(p, (ROUND * c2, ROUND * s2), (c2, s2)), clip(p, (ROUND * c2, ROUND * s2), (-c2, -s2)))]  # round a corner of the house's floor
    return {
        "lock": off_house(lock), "cross": [p for p in cross if len(p) > 2],
        "sill": _along((22.035, -22.0), (22.035, 22.0), 0.33, 2.75),
        "rail": _along((RAIL, STORE - WIDE / 2), (RAIL, DOOR + WIDE / 2)),
        "door": _along((RAIL + WIDE / 2, DOOR), (36.0, DOOR)),
        "store": _along((21.87, STORE), (15.4, STORE)),
        "stoop": [rect(15.4, -14.02, 17.0, STORE - WIDE / 2)],
        "spur": [rect(RAIL + WIDE / 2, -8.8, 25.3, -7.2)],
    }


ROADS = _roads()
# What else is steel: rooms, and what stands on it.
FLOORS = {
    "house": [[(0.0, 0.0), HOUSE[k], HOUSE[(k + 1) % 12]] for k in range(12)],
    "linen": [rect(12.86 + 2.33 * i, -26.1 + 3.02 * j, 12.86 + 2.33 * (i + 1), -26.1 + 3.02 * (j + 1)) for i in range(4) for j in range(4)],
    "mouth": [disc(8.0, -18.0, 1.62, 8)],
    "boards": [rect(10.62, -18.42, 12.46, -16.05)],
    "park": [rect(25.3, -10.55 + 1.71 * k, 28.75, -10.55 + 1.71 * (k + 1)) for k in range(3)],
}
HATCHES = [(0.7, -8.6, 158), (8.8, -11.2, 82), (13.7, -9.3, 0), (17.6, 2.6, 90), (27.2, -13.4, 90)]
REEL = (20.2, -4.6, 90)
LAMPS = [(7.2, -8.8), (4.4, -21.9), (19.3, -13.35), (19.0, 4.6)]
POSTS = [(32.6, 13.0), (32.7, 9.8), (32.6, 6.6), (32.7, 2.0), (32.6, -3.2), (31.7, -6.4), (30.6, -9.4), (18.3, -10.9), (14.2, -11.0), (10.2, -11.9)]
CLEATS = [(13.2, -18.6), (10.4, -7.4), (24.3, -4.4), (29.4, -11.0), (4.2, -12.1), (15.4, 5.4), (29.6, -4.6), (24.6, 7.6), (33.0, -14.9)]
WAITS = [(35.3, -11.5, 1.4, 3.0), (35.3, 3.5, 1.4, 3.0)]  # the alcoves
PANS = ([turned(x, z, 1.26, 1.26, a) for x, z, a in HATCHES] + [turned(REEL[0], REEL[1], 1.02, 0.96, REEL[2])] + [turned(x, z, 0.50, 0.50, 45) for x, z in LAMPS]
        + [rect(x - w / 2, z - d / 2, x + w / 2 + 0.05, z + d / 2) for x, z, w, d in WAITS])
CUFFS = [(x, z, 0.135) for x, z in POSTS] + [(x, z, 0.155) for x, z in CLEATS if not 23.8 < x < 25.0 and not (12.9 < x < 22.0 and z < -14.2)]  # round, and gathered: no kerb
DUCT = (0.0, 0.192, ((3.84, 21.87), (23.8, 36.0)))  # the cover over the stem's cables: z, half as wide, from where to where
TRACKS = [(3.0, -14.75, 0), (3.0, -12.25, 0), (1.6, -14.75, 0), (1.6, -12.25, 0), (14.0, 6.0, 90), (16.5, 6.0, 90), (14.0, 7.4, 90), (16.5, 7.4, 90), (33.0, -16.0, 0), (34.3, -16.0, 0)]
PRESSED = [turned(x, z, 0.16, 2.56, a) for x, z, a in TRACKS]  # what lies on the quilt and is bolted through it


def steel():
    """Every ring that is not quilt."""
    return [p for ps in [*ROADS.values(), *FLOORS.values()] for p in ps] + PANS


def holes():
    return steel() + [rect(a, DUCT[0] - DUCT[1], b, DUCT[0] + DUCT[1]) for a, b in DUCT[2]]


def on_deck(x, z, by=1e-3):
    return any(a - by < x < c + by and b - by < z < d + by for a, b, c, d in DECK)


def panels():
    """Every panel: its middle, which drawing it is, whether it is turned about, and its number."""
    out, n = [], 0
    for i in range(19):
        for j in range(20):
            x, z = FROM[0] + (i + 0.5) * PANEL, FROM[1] + (j + 0.5) * PANEL
            if not any(on_deck(x + a * 1.15, z + b * 1.15, 0.0) for a in (-1, 1) for b in (-1, 1)):
                continue
            k = (i * 7 + j * 3 + (i * j) % 5 + (i // 3) * 2) % 8
            out.append((x, z, "ABACBADC"[k], (i * 5 + j * 11 + i * j) % 3 == 0, i, j))
    return out


if __name__ == "__main__":
    for k, ps in {**ROADS, **FLOORS}.items():
        print(k, len(ps), [[tuple(round(v, 2) for v in q) for q in p] for p in ps[:2]])
    print(len(panels()), "panels")
