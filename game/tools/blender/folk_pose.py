"""How the Forty stand, sit, get up and walk. Every way of standing is a handful of figures (where the hips, feet and hands are, how far each part of
the back is bent), so that one can be turned into another by going from the one lot of figures to the other. Metres of a body 1.83 tall, front -y, left +x.
"""
import math

import numpy as np

V = lambda *a: np.array(a, float)
UP = V(0, 0, 1)
PACE = 0.75  # as MillPeople.PACE
SEAT = 0.455


def turn(axis, deg):
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + s * k + (1 - c) * (k @ k)


def bent(p):
    """Forward, to the left side, and turned to the left: degrees."""
    return turn(UP, p[2]) @ turn(V(0, 1, 0), p[1]) @ turn(V(1, 0, 0), p[0])


def frame(d, h):
    d = d / np.linalg.norm(d)
    h = h - d * (h @ d)
    h = h / np.linalg.norm(h)
    return np.column_stack([d, h, np.cross(d, h)])


def part_turn(r, share):
    """So much of a turn."""
    a = math.degrees(math.acos(np.clip((np.trace(r) - 1) / 2, -1, 1)))
    ax = V(r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1])
    return np.eye(3) if np.linalg.norm(ax) < 1e-9 or a < 1e-3 else turn(ax, a * share)


# Bending an elbow or a knee: the end is wanted at `to`, and the joint goes toward `pole`.
def two(a, to, pole, l1, l2):
    d = to - a
    far = np.linalg.norm(d)
    r = min(far, (l1 + l2) * 0.9995)
    u = d / far
    p = pole - u * (pole @ u)
    p /= np.linalg.norm(p)
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    return a + u * x + p * math.sqrt(max(0.0, l1 * l1 - x * x)), a + u * r


STAND = dict(
    hips=V(0, 0, 0), pelvis=V(0, 0, 0), spine=V(3, 0, 0), chest=V(5, 0, 0), neck=V(12, 0, 0), head=V(-8, 0, 0),
    foot_l=V(0.105, 0.0, 0), foot_r=V(-0.105, 0.0, 0), way_l=V(0, 0, 10), way_r=V(0, 0, -10), sink=V(0.004, 0, 0), knee_l=V(0.12, -1, 0), knee_r=V(-0.12, -1, 0),
    # Hands are told from the breastbone; which way the fingers point, and which way the palm looks.
    hand_l=V(0.27, -0.02, -0.52), hand_r=V(-0.27, -0.02, -0.52), elbow_l=V(0.5, 0.8, -0.2), elbow_r=V(-0.5, 0.8, -0.2),
    point_l=V(0.02, -0.12, -1), point_r=V(-0.02, -0.12, -1), palm_l=V(-1, 0.25, 0), palm_r=V(1, 0.25, 0),
    curl_l=V(22, 28, 18), curl_r=V(22, 28, 18), thumb_l=V(8, 10, 10), thumb_r=V(8, 10, 10), shrug=V(0, 0, 0), sat=V(0, 0, 0),
    # How far the fingers are drawn together; and a hand that is put on something: where its wrist is, in the room, and how much it goes by that.
    shut_l=V(0, 0, 0), shut_r=V(0, 0, 0), put=V(-0.20, -0.45, 0.94), leans=V(0, 0, 0))


def but(p, **k):
    q = {n: v.copy() for n, v in p.items()}
    q.update({n: np.asarray(v, float) for n, v in k.items()})
    return q


def between(p, q, t):
    return {n: p[n] * (1 - t) + q[n] * t for n in p}


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# What the arms do. A fist on the blanket's edges at the breast; both arms round oneself; a cup.
FIST = V(62, 78, 45)
ARMS = {
    # The right hand has both edges of the blanket; the left is inside it, under the other elbow.
    "holds": dict(hand_r=V(0.035, -0.205, -0.075), point_r=V(0.85, -0.25, 0.45), palm_r=V(0.1, 1, 0.1), elbow_r=V(-0.62, 0.05, -1), curl_r=FIST, thumb_r=V(18, 35, 40),
                  hand_l=V(-0.055, -0.165, -0.275), point_l=V(-1, -0.12, 0.12), palm_l=V(0.05, 1, 0.1), elbow_l=V(0.75, 0.1, -1), curl_l=V(30, 35, 20)),
    # Each hand has its own edge, one over the other.
    "both": dict(hand_r=V(0.03, -0.20, -0.13), point_r=V(0.8, -0.2, 0.5), palm_r=V(0.1, 1, 0.15), elbow_r=V(-0.7, 0.1, -1), curl_r=FIST, thumb_r=V(18, 35, 40),
                 hand_l=V(-0.03, -0.225, -0.04), point_l=V(-0.8, -0.2, 0.5), palm_l=V(-0.1, 1, 0.15), elbow_l=V(0.7, 0.1, -1), curl_l=FIST, thumb_l=V(18, 35, 40)),
    # The blanket is folded over the left forearm, and the right hand holds the left wrist or hangs.
    "over": dict(hand_l=V(0.02, -0.27, -0.27), point_l=V(-0.75, -0.75, 0.05), palm_l=V(-0.3, 0.55, 0.75), elbow_l=V(0.6, 0.35, -1), curl_l=V(35, 45, 30), thumb_l=V(10, 15, 15)),
    # Arms round oneself: cold.
    "hugs": dict(hand_r=V(0.135, -0.175, -0.175), point_r=V(0.85, 0.30, 0.35), palm_r=V(-0.35, 0.95, 0.0), elbow_r=V(-0.6, -0.35, -1), curl_r=V(42, 40, 24),
                 hand_l=V(-0.125, -0.150, -0.265), point_l=V(-0.85, 0.30, 0.10), palm_l=V(0.35, 0.95, 0.0), elbow_l=V(0.6, -0.35, -1), curl_l=V(42, 40, 24)),
    # Both hands round a cup, close under the chin.
    "cup": dict(hand_r=V(-0.052, -0.255, -0.135), point_r=V(0.42, -0.82, 0.35), palm_r=V(1, 0.45, 0.1), elbow_r=V(-0.55, 0.15, -1), curl_r=V(32, 42, 28), thumb_r=V(5, 12, 12),
                hand_l=V(0.052, -0.255, -0.135), point_l=V(-0.42, -0.82, 0.35), palm_l=V(-1, 0.45, 0.1), elbow_l=V(0.55, 0.15, -1), curl_l=V(32, 42, 28), thumb_l=V(5, 12, 12)),
    # The blanket gathered up in front, one forearm across it and the other hand under.
    "front": dict(hand_r=V(0.09, -0.215, -0.15), point_r=V(0.9, -0.3, 0.2), palm_r=V(0.15, 1, 0.05), elbow_r=V(-0.65, 0.05, -1), curl_r=V(45, 55, 35), thumb_r=V(10, 20, 20),
                  hand_l=V(-0.09, -0.20, -0.24), point_l=V(-0.9, -0.3, 0.15), palm_l=V(-0.15, 1, 0.05), elbow_l=V(0.65, 0.05, -1), curl_l=V(45, 55, 35), thumb_l=V(10, 20, 20)),
}
# The same arms when sat: lower, and further from the chest.
SAT_ARMS = {
    "holds": dict(hand_r=V(0.03, -0.21, -0.12), hand_l=V(-0.03, -0.24, -0.33), point_l=V(-0.9, -0.5, 0.0), elbow_l=V(0.8, 0.1, -1)),
    "both": dict(hand_r=V(0.03, -0.215, -0.17), hand_l=V(-0.03, -0.24, -0.08)),
    "over": dict(hand_l=V(0.0, -0.30, -0.27), hand_r=V(-0.10, -0.33, -0.31), point_r=V(0.45, -0.85, 0.0), palm_r=V(0.2, 0.1, -1), elbow_r=V(-0.6, 0.35, -1), curl_r=V(12, 20, 15)),
    "hugs": dict(hand_r=V(0.12, -0.21, -0.19), hand_l=V(-0.11, -0.20, -0.27)),
    "cup": dict(hand_r=V(-0.05, -0.33, -0.27), hand_l=V(0.05, -0.33, -0.27)),
    "front": dict(hand_r=V(0.08, -0.29, -0.30), hand_l=V(-0.08, -0.27, -0.33), palm_r=V(0.1, 0.8, -0.6), palm_l=V(-0.1, 0.8, -0.6)),
}


# And when they are on their feet: shoulders let hang, elbows in at the ribs, and no hand that has nothing to hold.
UPRIGHT = {
    "holds": dict(hand_r=V(0.030, -0.185, -0.085), elbow_r=V(-0.30, 0.22, -1), elbow_l=V(0.34, 0.25, -1)),
    "both": dict(hand_r=V(0.03, -0.185, -0.135), elbow_r=V(-0.34, 0.20, -1), elbow_l=V(0.34, 0.20, -1)),
    # The right hand lies round the left sleeve above the elbow; the left one is under the right arm.
    "hugs": dict(hand_r=V(0.118, -0.158, -0.115), point_r=V(0.96, 0.06, 0.20), palm_r=V(0.10, 1, -0.05), elbow_r=V(-0.42, -0.10, -1), curl_r=V(34, 40, 24), thumb_r=V(12, 14, 12), shut_r=V(1.5, 0, 0),
                 hand_l=V(-0.108, -0.150, -0.170), point_l=V(-0.66, 0.68, 0.30), palm_l=V(0.70, 0.62, 0), elbow_l=V(0.42, -0.10, -1), curl_l=V(38, 45, 30), shut_l=V(1, 0, 0)),
}
SLOPE = V(-0.013, 0, 0)
# How high a counter is.
COUNTER = 0.90


class Way:
    """One person's way of standing, sitting and walking. `stoop`: how far bent; `rests`: which leg they stand on, 1 the left; `wide`: their feet;
    `down`: how far they look down; `side`: how far the head hangs to one side."""

    def __init__(self, arms, stoop=0.0, rests=1, wide=1.0, down=0.0, side=0.0, lean=0.0, knees=1.0, step=0.47, free=None, leans=False):
        r = rests
        a = ARMS[arms]
        self.arms, self.stoop, self.step, self.rests = arms, stoop, step, rests
        s = but(STAND, hips=V(0.028 * r, 0.005 + 0.01 * stoop, 0), pelvis=V(1.5 + 2 * stoop, -2.6 * r, 3.0 * r), spine=V(3 + 9 * stoop, 2.4 * r, -1.5 * r), chest=V(5 + 14 * stoop, 1.6 * r + side * 0.3, -2.5 * r),
                neck=V(7 + 14 * stoop + down * 0.5, side * 0.5, 0), head=V(-4 - 20 * stoop + down * 0.7, side * 0.7, 2 * r), sink=V(0.006 + 0.012 * stoop, 0, 0))
        on, off = ("foot_l", "foot_r") if r > 0 else ("foot_r", "foot_l")
        s[on] = V(0.078 * r * wide, 0.012, 0)
        s[off] = V(-0.115 * r * wide, -0.055, 0)
        s["way_l"], s["way_r"] = V(0, 0, 13), V(0, 0, -13)
        s["way_l" if r < 0 else "way_r"] = V(0, 0, -22 * r)
        self.stand = but(s, **a)
        if free:
            self.stand = but(self.stand, **free)
        # Sitting: the hips are at nought, and so are the feet when they have got up, further on.
        d = 0.14 * knees
        self.ahead = 0.40
        q = but(self.stand, hips=V(0, 0.0, 0), pelvis=V(-9 + 8 * lean, 0.8 * r, 0), spine=V(12 + 6 * stoop + 6 * lean, 0.6 * r, 0), chest=V(11 + 9 * stoop + 3 * lean, 1.0 * r, -1.5 * r),
                neck=V(15 + 10 * stoop + down * 0.4, side * 0.5, 0), head=V(-14 - 18 * stoop - 4 * lean + down * 0.6, side, 3 * r), foot_l=V(d + 0.01, -self.ahead - 0.02 * r, 0), foot_r=V(-d - 0.01, -self.ahead + 0.02 * r, 0),
                way_l=V(0, 0, 9), way_r=V(0, 0, -11), sat=V(1, 0, 0), knee_l=V(0.16 * knees, -1, 0.9), knee_r=V(-0.16 * knees, -1, 0.9))
        self.sit = but(q, **{**a, **SAT_ARMS[arms]})
        self.stand = but(self.stand, shrug=SLOPE, **UPRIGHT.get(arms, {}))
        self.leans_ = leans

    # --- the four things they do, `u` from nought to one

    def stands(self, u):
        """Eight seconds of it: two and a half breaths would not come round, so it is two; and once over on to the other leg and back, or nearly."""
        w = TAU * u
        go = 0.5 - 0.5 * math.cos(w)
        p = self.stand
        r = self.rests
        s = but(p, hips=p["hips"] + V(-0.034 * r * go + 0.004 * math.sin(2 * w + 1), 0.006 * math.sin(w + 0.6), 0), pelvis=p["pelvis"] * (1, 1 - 1.15 * go, 1 - 0.7 * go), spine=p["spine"] * (1, 1 - 1.15 * go, 1 - 0.7 * go) + V(0.8 * math.sin(w + 2), 0, 0),
                chest=p["chest"] * (1, 1 - 0.8 * go, 1 - 0.5 * go) + V(-1.5 * self.breath(2 * u), 0, 0), neck=p["neck"] + V(0.7 * self.breath(2 * u), 0, 0), head=p["head"] + V(1.4 * math.sin(w + 4), 0.8 * math.sin(w + 1), 2.6 * math.sin(w + 2.4)), shrug=p["shrug"] + V(0.007 * self.breath(2 * u), 0, 0))
        return s

    def leans(self, u):
        """The right hand flat on the edge of a counter, and whoever it is hangs on that arm, on one leg, and looks at nothing. The feet are where they were."""
        w = TAU * u
        p, b = self.stand, self.breath(2 * u)
        return but(p, hips=p["hips"] + V(0.014 * self.rests, 0.030, 0), pelvis=V(13, -4.0 * self.rests, 5), spine=V(13 + 0.6 * math.sin(w), -2.5, 3), chest=V(12 - 1.4 * b, -3.0, 5), neck=V(17 + 0.7 * b, -2, 0), head=V(13 + 1.6 * math.sin(w + 4), -4 + 0.8 * math.sin(w + 1), 4 + 2.4 * math.sin(w + 2.4)),
                   shrug=V(0.004 + 0.007 * b, 0, 0), leans=V(1, 0, 0), put=V(-0.215, -0.455, COUNTER + 0.036), point_r=V(0.10, -1, 0.06), palm_r=V(0, 0, -1), elbow_r=V(-0.75, 0.55, -0.35), curl_r=V(2, 6, 5), thumb_r=V(-6, 2, 2), shut_r=V(0.35, 0, 0),
                   **(dict(hand_l=V(0.25, -0.33, -0.40), point_l=V(0.0, -0.72, -0.75), palm_l=STAND["palm_l"], elbow_l=STAND["elbow_l"], curl_l=V(24, 32, 20), shut_l=V(0.6, 0, 0)) if self.arms == "hugs" else {}))

    def offers(self, u):
        """The left hand held out to somebody, wrist up. The right one keeps the cup."""
        t = ease(u / 0.8)
        p = self.stand
        q = but(p, hand_l=V(0.095, -0.50, -0.10), point_l=V(-0.05, -1, 0.10), palm_l=V(-0.25, 0.1, 1), elbow_l=V(0.45, 0.25, -1), curl_l=V(12, 18, 12), thumb_l=V(2, 6, 6),
                chest=p["chest"] + V(2.5, 0, -5), neck=p["neck"] + V(3, 0, 0), head=p["head"] + V(4, 0, 6))
        q = between(p, q, t)
        q["hand_l"] = q["hand_l"] + V(0, 0, -0.03 * math.sin(math.pi * t))
        return q

    def sits(self, u):
        w = TAU * u
        p = self.sit
        return but(p, spine=p["spine"] + V(1.0 * math.sin(w), 0.6 * math.sin(w + 1), 0), chest=p["chest"] + V(-1.4 * self.breath(2 * u), 0, 0), neck=p["neck"] + V(0.8 * self.breath(2 * u), 0, 0), head=p["head"] + V(1.6 * math.sin(w + 2), 0.8 * math.sin(w), 3 * math.sin(w + 1)), shrug=V(0.006 * self.breath(2 * u), 0, 0))

    @staticmethod
    def breath(u):
        u = u % 1.0
        return 0.5 - 0.5 * math.cos(math.pi * u / 0.4) if u < 0.4 else 0.5 + 0.5 * math.cos(math.pi * (u - 0.4) / 0.6)

    def rises(self, u):
        """From the seat: forward over the feet first, and slowly up out of that; the head last."""
        a, b = self.sit, but(self.stand)
        for k in ("hips", "foot_l", "foot_r"):
            b[k] = b[k] + V(0, -self.ahead, 0)
        over, up = ease(u / 0.42), ease((u - 0.26) / 0.62)
        p = between(a, b, up)
        lean = over * (1 - ease((u - 0.45) / 0.55))
        p["pelvis"] = p["pelvis"] + V(27 * lean, 0, 0)
        p["spine"] = p["spine"] + V(9 * lean, 0, 0)
        p["head"] = p["head"] + V(-12 * lean, 0, 0)
        # The hips go forward before they go up.
        p["hips"] = V(p["hips"][0], a["hips"][1] + (b["hips"][1] - a["hips"][1]) * ease((u - 0.10) / 0.62), 0)
        # One foot is drawn back a little to get up from, and then stands where it will stand.
        for k in ("foot_l", "foot_r"):
            p[k] = a[k] + (b[k] - a[k]) * ease((u - (0.70 if k == "foot_l" else 0.82)) / 0.18)
            p[k][2] = 0.022 * math.sin(math.pi * min(1, max(0, (u - (0.70 if k == "foot_l" else 0.82)) / 0.18)))
        p["sat"] = V(1 - up, 0, 0)
        return p

    def walks(self, u):
        """A whole pace of each foot. Short steps, flat feet, both of them down for a good part of it: they have lain a long time."""
        w = TAU * u
        s, p = self.step, self.stand
        q = but(p, hips=V(0.022 * math.cos(w), 0.0, 0.0), pelvis=V(1 + 1.5 * self.stoop, -1.6 * math.cos(w), 4 * math.sin(w)), spine=p["spine"] * (0.5, 0, 0) + V(0.5, 1.0 * math.cos(w), -3 * math.sin(w)), chest=p["chest"] * (1, 0, 0) + V(1.0, 1.0 * math.cos(w), -3.5 * math.sin(w)),
                neck=p["neck"] * (1, 1, 0), head=p["head"] * (1, 1, 0) + V(1.0 * math.sin(2 * w), 0, 2.0 * math.sin(w)), sink=V(0.002 + 0.004 * self.stoop, 0, 0))
        for k, o, x in (("foot_l", 0.0, 1), ("foot_r", 0.5, -1)):
            t = (u + o + 0.33) % 1.0
            down = 0.66
            long = s * 2 * down
            if t < down:  # on the floor, and going back with it
                y, z, pitch = -long / 2 + long * t / down, 0.0, 10 * (1 - ease(t / 0.10)) - 24 * ease((t - 0.50) / 0.16)
            else:
                v = (t - down) / (1 - down)
                y, z = long / 2 - long * (v - math.sin(TAU * v) / TAU * 0.55), 0.046 * math.sin(math.pi * v)
                pitch = -24 * (1 - ease(v / 0.55)) + 10 * ease((v - 0.45) / 0.55)
            q[k] = V(0.085 * x, y - 0.03, z)
            q["way_l" if x > 0 else "way_r"] = V(pitch, 0, 8 * x)
        for k, x in (("hand_l", 1), ("hand_r", -1)):
            if p[k][2] < -0.42:  # a hand that hangs swings, a little
                q[k] = p[k] + V(0, -0.045 * math.sin(w) * x - 0.02, 0.01)
        return q


TAU = math.tau


class Rig:
    def __init__(self, body):
        self.b, self.s = body, body.tall / 1.83
        self.hinge = {}
        H, at = body.head, body.at
        for k in "lr":
            up, low = H[at[f"lowerarm_{k}"]] - H[at[f"upperarm_{k}"]], H[at[f"hand_{k}"]] - H[at[f"lowerarm_{k}"]]
            self.hinge["arm_" + k] = np.cross(up, low)
            f = H[at[f"middle_01_{k}"]] - H[at[f"hand_{k}"]]
            across = H[at[f"index_01_{k}"]] - H[at[f"pinky_01_{k}"]]
            palm = np.cross(f, across) * (1 if k == "l" else -1)
            down = H[at[f"middle_03_{k}"]] - H[at[f"middle_01_{k}"]]  # fingers at rest are bent toward the palm already
            palm = palm if palm @ (down / np.linalg.norm(down) - f / np.linalg.norm(f)) > 0 else -palm
            self.hinge["hand_" + k] = frame(f, palm)
        self.low = None

    def pose(self, p, drop=None):
        """Where every bone's head is and how it is turned. `drop`: how high the hips are, if that is not to be worked out."""
        b, s = self.b, self.s
        H, at = b.head, b.at
        G, P = [np.eye(3)] * len(b.names), H.copy()
        hang = H[at["pelvis"]].copy()
        legs = {k: (np.linalg.norm(H[at[f"calf_{k}"]] - H[at[f"thigh_{k}"]]), np.linalg.norm(H[at[f"foot_{k}"]] - H[at[f"calf_{k}"]])) for k in "lr"}
        pel = bent(p["pelvis"])
        ankle = {}
        for k in "lr":
            f = bent(p[f"way_{k}"] * (-1, 1, 1))  # more than nought: toes up
            rest = H[at[f"foot_{k}"]]
            heel = V(rest[0], rest[1] + 0.035 * s, 0)
            ball = H[at[f"ball_{k}"]] * (1, 1, 0)
            pivot = heel if p[f"way_{k}"][0] > 0 else ball  # up on the heel, or on the ball of the foot
            flat = turn(UP, p[f"way_{k}"][2])
            under = p[f"foot_{k}"] * s
            # `foot` is where the ankle is over, with the foot flat.
            spot = under + flat @ (pivot - rest * (1, 1, 0))
            ankle[k] = (spot + f @ (rest - pivot), f)
        # As high as the straighter leg lets them be, less a little; or the seat's height.
        hip = {k: pel @ (H[at[f"thigh_{k}"]] - H[at["pelvis"]]) for k in "lr"}
        base = V(p["hips"][0] * s, p["hips"][1] * s, 0)
        tall = []
        for k in "lr":
            d = ankle[k][0] - (base + hip[k])
            r = (sum(legs[k]) - p["sink"][0] * s) ** 2 - d[0] ** 2 - d[1] ** 2
            tall.append(ankle[k][0][2] - hip[k][2] + math.sqrt(max(r, 0.01)))
        z = min(tall)
        if p["sat"][0] > 0:
            z = z * (1 - p["sat"][0]) + (SEAT + self.under()) * p["sat"][0]
        P[at["pelvis"]] = base + V(0, 0, z + p["hips"][2] * s)
        G[at["pelvis"]] = pel

        def after(n, r=None):
            i = at[n]
            u = b.up[i]
            P[i] = P[u] + G[u] @ (H[i] - H[u])
            G[i] = G[u] if r is None else r
        sp = part_turn(bent(p["spine"]), 0.5)
        after("spine_01", G[at["pelvis"]] @ sp)
        after("spine_02", G[at["spine_01"]] @ sp)
        after("spine_03", G[at["spine_02"]] @ bent(p["chest"]))
        after("neck_01", G[at["spine_03"]] @ bent(p["neck"]))
        after("head", G[at["neck_01"]] @ bent(p["head"]))
        chest, c = G[at["spine_03"]], at["spine_03"]
        breast = P[c] + chest @ (V(0, H[c][1] - 0.02 * s, H[at["upperarm_l"]][2] - 0.055 * s) - H[c])
        for k in "lr":
            x = 1 if k == "l" else -1
            after(f"clavicle_{k}", chest @ turn(V(0, 1, 0), -x * math.degrees(p["shrug"][0] * 6)))
            sh, el, ha = (at[n] for n in (f"upperarm_{k}", f"lowerarm_{k}", f"hand_{k}"))
            after(f"upperarm_{k}")
            l1, l2 = np.linalg.norm(H[el] - H[sh]), np.linalg.norm(H[ha] - H[el])
            put = p["leans"][0] if k == "r" else 0.0
            by = part_turn(chest, 1 - put) if put else chest
            e, w = two(P[sh], (breast + chest @ (p[f"hand_{k}"] * s)) * (1 - put) + p["put"] * put, chest @ p[f"elbow_{k}"], l1, l2)
            h = np.cross(e - P[sh], w - e)
            h0 = self.hinge["arm_" + k]
            G[sh] = frame(e - P[sh], h) @ frame(H[el] - H[sh], h0).T
            P[el], P[ha] = e, w
            low = frame(w - e, h) @ frame(H[ha] - H[el], h0).T
            hand = frame(by @ p[f"point_{k}"], by @ p[f"palm_{k}"]) @ self.hinge["hand_" + k].T
            # The forearm turns with the hand, most of the way, about its own length.
            d = (w - e) / np.linalg.norm(w - e)
            r = hand @ low.T
            v = V(r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1])
            q0 = math.sqrt(max(0.0, 1 + np.trace(r))) / 2
            twist = 2 * math.degrees(math.atan2(v @ d / max(4 * q0, 1e-6), q0)) if q0 > 1e-3 else 0.0
            twist = (twist + 180) % 360 - 180
            G[el] = turn(d, twist * 0.55) @ low
            G[ha] = hand
            fing, palm = self.hinge["hand_" + k][:, 0], self.hinge["hand_" + k][:, 1]
            bend = np.cross(fing, palm)
            along = {n: H[at[f"{n}_02_{k}"]] - H[at[f"{n}_01_{k}"]] for n in ("index", "middle", "ring", "pinky")}
            aside = {n: math.degrees(math.atan2(v @ bend, v @ fing)) for n, v in along.items()}
            for n, more in (("index", 0.92), ("middle", 1.0), ("ring", 1.05), ("pinky", 1.10)):
                r = hand @ turn(np.cross(fing, bend), (aside["middle"] - aside[n]) * p[f"shut_{k}"][0])
                for j in range(3):
                    r = r @ turn(bend, p[f"curl_{k}"][j] * more)
                    after(f"{n}_0{j + 1}_{k}", r)
            r = hand
            # A thumb goes across the palm and then bends the way a finger does, but sideways.
            t0 = H[at[f"thumb_02_{k}"]] - H[at[f"thumb_01_{k}"]]
            side = np.cross(t0, np.cross(palm, t0) * 0 + fing * 0.6 + palm * 0.8)
            for j in range(3):
                r = r @ turn(side, p[f"thumb_{k}"][j])
                after(f"thumb_0{j + 1}_{k}", r)
        for k in "lr":
            th, ca, fo = (at[n] for n in (f"thigh_{k}", f"calf_{k}", f"foot_{k}"))
            after(f"thigh_{k}")
            to, f = ankle[k]
            kn, an = two(P[th], to, p[f"knee_{k}"], *legs[k])
            ahead = V(0, -1, 0)
            h = np.cross(an - P[th], kn - P[th])
            h = np.cross(an - P[th], p[f"knee_{k}"]) if np.linalg.norm(h) < 1e-6 else -np.cross(an - P[th], kn - P[th]) * np.sign(-(np.cross(an - P[th], kn - P[th]) @ np.cross(an - P[th], p[f"knee_{k}"])))
            G[th] = frame(kn - P[th], h) @ frame(H[ca] - H[th], np.cross(H[ca] - H[th], ahead)).T
            P[ca] = kn
            G[ca] = frame(an - kn, h) @ frame(H[fo] - H[ca], np.cross(H[fo] - H[ca], ahead)).T
            P[fo] = an
            G[fo] = f
            after(f"ball_{k}", f if p[f"way_{k}"][0] >= 0 else turn(V(*(f @ V(1, 0, 0))), p[f"way_{k}"][0]) @ f)
        return np.array(P), np.array(G)

    def under(self):
        """How far the seat is below the middle of the hips, for this much of them."""
        if self.low is None:
            b = self.b
            q = b.co[b.group["body"]]
            hip = b.head[b.at["thigh_l"]]
            behind = q[(np.abs(q[:, 0]) < 0.16 * self.s) & (np.abs(q[:, 2] - hip[2]) < 0.10 * self.s)]
            self.low = b.head[b.at["pelvis"], 2] - hip[2] + (behind[:, 1].max() - hip[1]) * 0.78
        return self.low

    def skin(self, co, w, posed):
        P, G = posed
        out = np.zeros_like(co)
        for i in range(len(P)):
            k = w[:, i]
            on = k > 1e-4
            if on.any():
                out[on] += k[on, None] * (P[i] + (co[on] - self.b.head[i]) @ G[i].T)
        return out / np.maximum(w.sum(1, keepdims=True), 1e-6)


# --- who does what -----------------------------------------------------------------------------------

OPEN = dict(hand_l=V(0.255, -0.06, -0.50), point_l=V(0.0, -0.2, -1), palm_l=V(-1, 0.3, 0), elbow_l=V(0.5, 0.8, -0.2), curl_l=V(25, 32, 20))
WAYS = {
    "a": Way("holds", stoop=0.15, rests=1, wide=1.25, down=4),
    "b": Way("both", stoop=0.45, rests=-1, wide=0.85, down=8, side=3, lean=0.6, knees=0.6),
    "c": Way("cup", stoop=0.2, rests=-1, wide=1.1, down=10, lean=0.8),
    "d": Way("holds", stoop=0.25, rests=1, wide=0.75, down=12, side=-4, knees=0.5),
    "e": Way("holds", stoop=0.85, rests=-1, wide=1.2, down=6, side=2, lean=0.3, knees=1.3, step=0.40),
    "f": Way("over", stoop=0.2, rests=1, wide=1.1, down=3, leans=True),
    "g": Way("both", stoop=0.7, rests=1, wide=1.0, down=12, side=-3, lean=0.9, knees=1.1),
    "h": Way("over", stoop=0.05, rests=-1, wide=0.8, down=5, side=5, knees=0.6),
    "i": Way("hugs", stoop=0.1, rests=1, wide=1.3, down=8, lean=0.7, knees=1.3, leans=True),
    "j": Way("holds", stoop=0.2, rests=-1, wide=0.8, down=10, side=4, knees=0.5),
}
