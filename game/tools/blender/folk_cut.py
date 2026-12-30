"""Cutting clothes out of a body: all ten have the same corners in the same order, so what is cut once, on one of them, fits every one.

A cut is kept as the steps that made it, each new corner lying so far along between two old ones. `Cut.on(values)` carries anything known at the
body's corners (places, what bone holds them) to the corners of the piece.
"""
import json
import os

import numpy as np

WORK = os.environ.get("FOLK_WORK", "")
CANON = "i"


class Body:
    def __init__(self, k):
        z = np.load(f"{WORK}/bodies/{k}.npz")
        self.k, self.co, self.w, self.faces, self.uv = k, z["co"].astype(float), z["w"].astype(float), z["faces"], z["uv"]
        self.w /= np.maximum(self.w.sum(1, keepdims=True), 1e-6)
        b = json.loads(str(z["bones"]))
        self.names = [x[0] for x in b]
        self.at = {n: i for i, n in enumerate(self.names)}
        self.up = [self.at.get(x[1], -1) for x in b]
        self.head, self.tail = np.array([x[2:5] for x in b]), np.array([x[5:8] for x in b])
        self.group = {n[2:]: z[n] for n in z.files if n.startswith("g_")}
        self.tall = self.co[self.group["body"], 2].max()

    def holds(self, *names):
        """How firmly these bones, and what hangs from them, hold each corner."""
        want = set()
        for i, n in enumerate(self.names):
            j = i
            while j >= 0 and self.names[j] not in names:
                j = self.up[j]
            if j >= 0:
                want.add(i)
        return self.w[:, sorted(want)].sum(1)

    def along(self, bone, end):
        """How far along a bone each corner is: nought at its head, one at the head of `end`."""
        a, b = self.head[self.at[bone]], self.head[self.at[end]]
        return ((self.co - a) @ (b - a)) / ((b - a) @ (b - a))


class Cut:
    def __init__(self, faces, n):
        self.steps, self.faces, self.n = [], [list(f) for f in faces], n
        self.seams = set()

    # --- what is known at the corners

    def on(self, v):
        for kind, data in self.steps:
            if kind == "mix":
                i, j, t = data
                v = v[i] * (1 - t)[:, None] + v[j] * t[:, None] if v.ndim > 1 else v[i] * (1 - t) + v[j] * t
            else:
                edges, faces, many = data
                mids = [np.mean([v[c] for c in f], axis=0) for f in faces]
                v = np.concatenate([v, (v[edges[:, 0]] + v[edges[:, 1]]) / 2, np.array(mids)])
        return v

    def _mix(self, rows):
        a = np.array(rows, float)
        self.steps.append(("mix", (a[:, 0].astype(int), a[:, 1].astype(int), a[:, 2])))
        self.n = len(rows)

    # --- cutting

    def split(self, f, snap=0.22):
        """New edges wherever `f`, known at the corners of the piece as it is now, passes through nought. Gives back which side each face is on."""
        f = np.array(f, float)
        rows = [[i, i, 0.0] for i in range(self.n)]
        edges = {(a, b) if a < b else (b, a) for p in self.faces for a, b in zip(p, p[1:] + p[:1])}
        cross = {}
        for a, b in sorted(edges):
            if f[a] * f[b] < 0:
                cross[(a, b)] = f[a] / (f[a] - f[b])
        # A corner that lies close to the line is moved on to it, or there would be slivers.
        near = {}
        for (a, b), t in cross.items():
            for v, o, far in ((a, b, t), (b, a, 1 - t)):
                if far < snap and far < near.get(v, (None, 9))[1]:
                    near[v] = (o, far)
        for v, (o, far) in near.items():
            rows[v] = [v, o, far]
            f[v] = 0.0
        made = {}
        for (a, b), t in cross.items():
            if f[a] * f[b] < 0:
                made[(a, b)] = len(rows)
                rows.append([a, b, t])
        faces, side, old = [], [], self.seams
        self.seams = set()
        for (a, b) in old:
            m = made.get((min(a, b), max(a, b)))
            self.seams |= {(min(a, m), max(a, m)), (min(b, m), max(b, m))} if m is not None else {(a, b)}
        for p in self.faces:
            for s in (1, -1):
                q = []
                for a, b in zip(p, p[1:] + p[:1]):
                    if f[a] * s >= 0:
                        q.append(a)
                    m = made.get((min(a, b), max(a, b)))
                    if m is not None:
                        q.append(m)
                if len(q) >= 3 and any((f[c] if c < len(f) else 0.0) * s > 0 for c in q):
                    faces.append(q)
                    side.append(s)
        self._mix(rows)
        self.faces = faces
        return np.array(side), {i for i in range(len(rows)) if i >= len(f) or f[i] == 0.0}

    def keep(self, which):
        """Only these faces, and only the corners they have."""
        self.faces = [p for p, k in zip(self.faces, which) if k]
        used = sorted({v for p in self.faces for v in p})
        to = {v: i for i, v in enumerate(used)}
        self.faces = [[to[v] for v in p] for p in self.faces]
        self.seams = {(to[a], to[b]) for a, b in self.seams if a in to and b in to}
        self._mix([[v, v, 0.0] for v in used])
        return used

    def main(self):
        """Only the biggest piece of what is left hanging together."""
        up = list(range(self.n))

        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for p in self.faces:
            for v in p[1:]:
                up[root(v)] = root(p[0])
        r = [root(p[0]) for p in self.faces]
        most = max(set(r), key=r.count)
        self.keep([x == most for x in r])

    def seam(self, line, where=None):
        """The edges both of whose ends lie on `line` are sewn."""
        for p in self.faces:
            for a, b in zip(p, p[1:] + p[:1]):
                if a in line and b in line and (where is None or (where[a] and where[b])):
                    self.seams.add((min(a, b), max(a, b)))

    def finer(self):
        """Every face into quads, once."""
        edges = sorted({(min(a, b), max(a, b)) for p in self.faces for a, b in zip(p, p[1:] + p[:1])})
        at = {e: self.n + i for i, e in enumerate(edges)}
        first = self.n + len(edges)
        faces = []
        for i, p in enumerate(self.faces):
            m = len(p)
            for k in range(m):
                a, b, c = p[k - 1], p[k], p[(k + 1) % m]
                faces.append([b, at[(min(b, c), max(b, c))], first + i, at[(min(a, b), max(a, b))]])
        self.seams = {tuple(sorted(x)) for a, b in self.seams for x in ((a, at[(a, b)]), (at[(a, b)], b))}
        self.steps.append(("finer", (np.array(edges), self.faces, self.n)))
        self.n, self.faces = first + len(self.faces), faces

    def rims(self):
        """The open edges, as loops of corners."""
        count = {}
        for p in self.faces:
            for a, b in zip(p, p[1:] + p[:1]):
                count[(a, b)] = 1
        go = {a: b for (a, b) in count if (b, a) not in count}
        loops = []
        while go:
            a = next(iter(go))
            loop = [a]
            while (b := go.pop(loop[-1], None)) is not None and b != a:
                loop.append(b)
            loops.append(loop)
        return loops


def tris(faces):
    return np.array([(p[0], p[i], p[i + 1]) for p in faces for i in range(1, len(p) - 1)])


def normals(co, faces):
    t = tris(faces) if not isinstance(faces, np.ndarray) else faces
    n = np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]])
    out = np.zeros_like(co)
    for k in range(3):
        np.add.at(out, t[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


_SIDES = {}


def sides(faces, n):
    """Which corners are next to which, and how many each has beside it. Kept, for it is asked for again and again."""
    got = _SIDES.get(id(faces))
    if got is None or got[0] is not faces or len(got[2]) != n:
        e = np.array(sorted({(min(a, b), max(a, b)) for p in faces for a, b in zip(p, list(p[1:]) + [p[0]])}))
        got = _SIDES[id(faces)] = (faces, e, np.bincount(e.ravel(), minlength=n))
    return got[1], got[2]


def smoothed(co, faces, times, much=0.5, fixed=None):
    e, many = sides(faces, len(co))
    many = np.maximum(many, 1)
    free = np.ones(len(co)) if fixed is None else 1 - np.asarray(fixed, float)
    co = np.array(co, float)
    for _ in range(times):
        for c in range(co.shape[1]):
            v = co[:, c]
            s = np.bincount(e[:, 0], v[e[:, 1]], len(v)) + np.bincount(e[:, 1], v[e[:, 0]], len(v))
            co[:, c] = v + (s / many - v) * much * free
    return co


def spread(v, faces, times, much=0.5):
    return smoothed(np.asarray(v, float)[:, None], faces, times, much)[:, 0]


# --- the pieces ---------------------------------------------------------------------------------------

ARMS = {s: (f"upperarm_{s}", f"lowerarm_{s}", f"hand_{s}") for s in "lr"}


def _skin(b):
    on = np.zeros(len(b.co), bool)
    on[b.group["body"]] = True
    return Cut([f for f in b.faces.tolist() if on[f].all()], len(b.co))


def jumper(b, neck=0.0, tight=False):
    """From the root of the neck to the hips and the wrists. `neck`: so much further up the neck, for a roll."""
    c = _skin(b)
    s = b.tall / 1.83
    arm = {k: b.holds(ARMS[k][0]) for k in "lr"}
    far = np.full(len(b.co), 1.0)
    for k in "lr":
        far = np.where(arm[k] > 0.5, 0.97 - b.along(ARMS[k][1], ARMS[k][2]), far)
    side, _ = c.split(far)
    c.keep(side > 0)
    n0 = b.head[b.at["neck_01"]]
    back, front = n0 + np.array([0, 0.075, -0.012 + neck]) * s, n0 + np.array([0, -0.055, -0.085 + neck * 0.9]) * s
    up = np.cross(front - back, (1.0, 0, 0))
    up /= np.linalg.norm(up)
    up *= np.sign(up[2])
    q = c.on(b.co)
    round_ = 1 - np.hypot((q[:, 0] - n0[0]) / (0.088 * s), (q[:, 1] - (back[1] + front[1]) / 2) / (0.100 * s))
    side, _ = c.split(-np.minimum((q - back) @ up, round_ * 0.09 * s))
    c.keep(side > 0)
    c.main()
    hip = b.head[b.at["thigh_l"], 2] - 0.045 * s
    side, _ = c.split(np.where(c.on(arm["l"] + arm["r"]) > 0.5, 1.0, c.on(b.co)[:, 2] - hip))
    c.keep(side > 0)
    # Sewn where a jumper is: round the arms, down the sides, over the shoulders and under the sleeves.
    for k in "lr":
        x = 1 if k == "l" else -1
        q, a = c.on(b.co), c.on(b.along(ARMS[k][0], ARMS[k][1]))
        head = b.head[b.at[ARMS[k][0]]]
        cut = np.where(q[:, 0] * x > head[0] * x * 0.72, a * 0.30 - 0.036 + np.maximum(0, head[2] - 0.12 * s - q[:, 2]) * 0.0, -1.0)
        side, line = c.split(cut)
        c.seam(line)
    q = c.on(b.co)
    arms = c.on(arm["l"] + arm["r"])
    sew = [e for e in c.seams]
    # The side of the body, and the under side of each sleeve: both where the skin faces neither forward nor back.
    mid = b.head[b.at["spine_03"], 1] - 0.012 * s
    f = q[:, 1] - mid
    for k in "lr":
        m = np.array([b.head[b.at[x]] for x in ARMS[k]])
        t = np.clip(((q - m[0]) @ (m[1] - m[0])) / ((m[1] - m[0]) @ (m[1] - m[0])), 0, 1)[:, None]
        u = np.clip(((q - m[1]) @ (m[2] - m[1])) / ((m[2] - m[1]) @ (m[2] - m[1])), 0, 1)[:, None]
        line = np.where(t < 1, m[0] + t * (m[1] - m[0]), m[1] + u * (m[2] - m[1]))
        ahead = np.cross(m[1] - m[0], (0, 0, 1.0)) * (1 if k == "l" else -1)
        ahead /= np.linalg.norm(ahead)
        f = np.where((c.on(arm[k]) > 0.5), (q - line) @ -ahead, f)
    side, line = c.split(f)
    c.seam(line, None)
    return c


def trousers(b, down=0.995):
    c = _skin(b)
    s = b.tall / 1.83
    arms = b.holds(ARMS["l"][0], ARMS["r"][0])
    top = b.head[b.at["spine_01"], 2] + 0.01 * s
    side, _ = c.split(np.where(arms > 0.5, -1.0, top - b.co[:, 2]))
    c.keep(side > 0)
    far = np.full(c.n, 1.0)
    for k in "lr":
        far = np.where(c.on(b.holds(f"calf_{k}")) > 0.5, down - c.on(b.along(f"calf_{k}", f"foot_{k}")), far)
    side, _ = c.split(far)
    c.keep(side > 0)
    q = c.on(b.co)
    side, line = c.split(q[:, 0])
    c.seam(line)
    q = c.on(b.co)
    f = np.zeros(c.n)
    for k in "lr":
        a, m, e = (b.head[b.at[x]] for x in (f"thigh_{k}", f"calf_{k}", f"foot_{k}"))
        z = q[:, 2]
        y = np.where(z > a[2], a[1] + 0.02 * s, np.where(z > m[2], np.interp(z, [m[2], a[2]], [m[1], a[1]]), np.interp(z, [e[2], m[2]], [e[1], m[1]])))
        f = np.where((q[:, 0] > 0) == (k == "l"), q[:, 1] - y, f)
    side, line = c.split(f)
    c.seam(line)
    return c


def bare(b, what):
    """What of the skin is seen: the head and neck, or the hands with a little of the wrist."""
    c = _skin(b)
    s = b.tall / 1.83
    if what == "head":
        low = b.head[b.at["neck_01"], 2] - 0.13 * s
        away = np.hypot(b.co[:, 0], b.co[:, 1] - b.head[b.at["neck_01"], 1]) / (0.125 * s)
        side, _ = c.split(np.minimum(b.co[:, 2] - low, np.where(b.co[:, 2] > b.head[b.at["neck_01"], 2] - 0.005 * s, 1.0, 1 - away)))
    else:
        far = np.full(len(b.co), -1.0)
        for k in "lr":
            far = np.where(b.holds(ARMS[k][0]) > 0.5, b.along(ARMS[k][1], ARMS[k][2]) - 0.72, far)
        side, _ = c.split(far)
    c.keep(side > 0)
    if what == "head":
        c.main()
    return c
