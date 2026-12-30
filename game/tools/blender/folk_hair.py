"""Hair for the Forty: strips of a few dozen hairs each, that grow out of the scalp and lie the way they were combed or slept on; and knitted caps.

strands() draws the hairs themselves. grow(body, style) gives back corners, which way each faces, where on the strands, and its shade.
"""
import math

import numpy as np

import folk_cut as F

V = lambda *a: np.array(a, float)
LANES = 8  # strips of hair side by side on the page


def strands(path, w=512, h=1024, seed=5):
    """Hairs, drawn: how much of them there is (alpha), how light each is (red), and how deep in the bunch (green)."""
    from PIL import Image
    rng = np.random.default_rng(seed)
    k = 2
    a, lum, deep = np.zeros((h * k, w * k)), np.zeros((h * k, w * k)), np.zeros((h * k, w * k))
    lane = w * k / LANES
    y = np.arange(h * k)
    v = y / (h * k)  # nought at the root
    for q in range(LANES):
        many = [52, 46, 40, 34, 28, 20, 13, 9][q]
        for i in range(many):
            u0 = rng.normal(0.5, 0.17) if q > 3 else rng.uniform(0.09, 0.91)
            u0 = np.clip(u0, 0.07, 0.93)
            end = rng.uniform(0.70, 1.0) if q < 6 else rng.uniform(0.45, 1.0)
            start = rng.uniform(0.0, 0.16)
            bend, wave = rng.normal(0, 0.10), rng.normal(0, 0.018)
            x = u0 + bend * v ** 2 + wave * np.sin(v * rng.uniform(4, 11) + rng.uniform(0, 6)) + (0.5 - u0) * 0.35 * v ** 3
            x = np.clip(x, 0.04, 0.96)
            wide = rng.uniform(1.0, 1.9) * k * np.clip((end - v) / 0.22, 0, 1) ** 0.6 * np.clip((v - start) / 0.05, 0, 1)
            z, tone = rng.uniform(0, 1), rng.uniform(0.55, 1.0)
            cx = (q + x) * lane
            for o in range(-4 * k, 4 * k + 1):
                px = np.round(cx + o).astype(int)
                c = np.clip(wide - np.abs(px + 0.5 - cx), 0, 1) * (v < end)
                on = (c > 0) & (px >= 0) & (px < w * k)
                yy, xx, cc = y[on], px[on], c[on]
                over = z >= deep[yy, xx]
                shade = tone * (1 - 0.35 * (np.abs(xx + 0.5 - cx[on]) / np.maximum(wide[on], 0.5)) ** 2)
                lum[yy, xx] = np.where(over, lum[yy, xx] * (1 - cc) + shade * cc, lum[yy, xx])
                deep[yy, xx] = np.where(over & (cc > 0.4), z, deep[yy, xx])
                a[yy, xx] = np.maximum(a[yy, xx], cc)
    f = lambda m: m.reshape(h, k, w, k).mean((1, 3))
    a, lum, deep = f(a), f(lum), f(deep)
    # Where there is no hair the page is still hair coloured, or it would show as a dark rim.
    for _ in range(12):
        s = np.zeros_like(lum)
        n = np.zeros_like(lum)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            g = np.roll(lum, (dy, dx), (0, 1))
            s += g * (g > 0)
            n += g > 0
        lum = np.where(lum > 0.02, lum, s / np.maximum(n, 1))
    Image.fromarray((np.stack([lum, deep, np.zeros_like(a), a], -1) * 255 + 0.5).clip(0, 255).astype(np.uint8)).save(path)


class Skull:
    def __init__(self, b, canon):
        c = F._skin(canon)
        keep = [canon.co[f, 2].min() > canon.head[canon.at["neck_01"], 2] - 0.02 for f in c.faces]
        c.keep(keep)
        c.main()
        self.b, self.s = b, b.tall / 1.83
        co = c.on(b.co)
        nose = canon.co[canon.group["ears"]]
        on = np.zeros(len(canon.co))
        on[canon.group["ears"]] = 1.0
        ear = c.on(on)
        self.co = F.smoothed(co, c.faces, 6, 0.5)
        self.n = F.normals(self.co, c.faces)
        self.ear = ear
        self.mid = b.head[b.at["head"]] + V(0, 0.0, 0.075) * self.s
        self.high = b.tall
        s = np.zeros(len(canon.co))
        s[canon.group["scalp"]] = 1.0
        self.scalp = [f for f in canon.faces.tolist() if s[f].all()]
        self.k = self.s * 0.93 + 0.07  # heads differ less than people do

    def near(self, p):
        """The skull nearest to each point: the spot, which way it faces, and how far out the point is."""
        out_p, out_n, out_h = np.empty_like(p), np.empty_like(p), np.empty(len(p))
        for i in range(0, len(p), 2000):
            q = p[i:i + 2000]
            d = ((q[:, None] - self.co[None]) ** 2).sum(-1)
            j = np.argpartition(d, 4, axis=1)[:, :4]
            w = 1 / (np.take_along_axis(d, j, 1) + 1e-7)
            w /= w.sum(1, keepdims=True)
            s, n = (self.co[j] * w[..., None]).sum(1), (self.n[j] * w[..., None]).sum(1)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            out_p[i:i + 2000], out_n[i:i + 2000], out_h[i:i + 2000] = s, n, ((q - s) * n).sum(1)
        return out_p, out_n, out_h

    def roots(self, many, rng, where=None):
        b = self.b
        f = np.array(self.scalp)
        q = b.co[f]
        area = np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1)
        pick = rng.choice(len(f), many * 3, p=area / area.sum())
        u, v = rng.random((2, many * 3, 1))
        q = q[pick]
        p = (q[:, 0] * (1 - u) + q[:, 1] * u) * (1 - v) + (q[:, 3] * (1 - u) + q[:, 2] * u) * v
        h = (p - self.mid) / self.k
        if where is not None:
            p = p[where(h) > rng.random(len(p))]
        # Even, not bunched: of three thrown, those that lie furthest from the rest.
        keep = [0]
        for i in range(1, len(p)):
            if len(keep) >= many:
                break
            if ((p[keep] - p[i]) ** 2).sum(1).min() > (0.34 * math.sqrt(area.sum() / many)) ** 2:
                keep.append(i)
        return p[keep]


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


# Told from the middle of the head, metres: x to its left, -y ahead, z up.
STYLES = {
    # Cut close, all over: down and away from the crown, forward on top.
    "short": dict(many=640, long=(0.026, 0.045), wide=0.014, lift=0.30, comb="crown", falls=0.25, steps=4),
    "thick": dict(many=620, long=(0.045, 0.075), wide=0.016, lift=0.50, comb="crown", falls=0.35, steps=5, wave=0.010),
    # Gone back from the forehead at both sides, and thin on the crown.
    "back": dict(many=470, long=(0.040, 0.065), wide=0.014, lift=0.15, comb="back", falls=0.35, steps=5, where=lambda h: np.clip((h[:, 1] + 0.055 + 0.35 * np.abs(h[:, 0])) / 0.05, 0, 1) * np.where((h[:, 2] > 0.07) & (h[:, 1] > 0.02), 0.45, 1.0)),
    # What an old man has left: the sides and the back, and a few across.
    "thin": dict(many=430, long=(0.022, 0.040), wide=0.013, lift=0.15, comb="crown", falls=0.5, steps=4, lanes=(4, 8), where=lambda h: np.where(h[:, 2] > 0.045, 0.07, 1.0) * np.where(h[:, 1] < -0.075, 0.1, 1.0)),
    "low": dict(many=460, long=None, wide=0.018, comb="knot", knot=V(0, 0.105, -0.055), tail="bun", steps=9),
    "high": dict(many=460, long=None, wide=0.018, comb="knot", knot=V(0, 0.098, 0.030), tail="tail", steps=9),
    "plait": dict(many=440, long=None, wide=0.018, comb="knot", knot=V(0, 0.085, -0.075), tail="plait", steps=9),
    "jaw": dict(many=520, long=(0.17, 0.24), wide=0.019, lift=0.10, comb="part", falls=1.0, steps=10, cling=0.8),
}


def _march(skull, p, d, long, steps, falls, lift, comb, rng, wave=0.0, floor=0.0016, over=None, cling=0.0):
    """Hairs that start at `p` and lie on whatever is under them."""
    k = skull.k
    line, face = [p.copy()], []
    _, n, _ = skull.near(p)
    d = unit(d - n * (d * n).sum(1, keepdims=True) + n * lift)
    lay = rng.uniform(0.0, 1.0, (len(p), 1))
    step = (long / steps)[:, None]
    side = rng.normal(0, 1, (len(p), 1))
    q = p + n * 0.0006
    line = [q.copy()]
    face = [n]
    for j in range(steps):
        pull = comb(q)
        d = unit(d * (1.0 - 0.45) + pull * 0.45 + V(0, 0, -1) * falls * 0.30 * (j + 1) / steps + unit(np.cross(n, d)) * side * wave * 8 * math.sin(j * 1.7 + 1))
        q = q + d * step
        s, n, h = skull.near(q)
        low = floor + lay[:, 0] * (0.010 if over is None else over) * min(1.0, (j + 1) / 2.0)
        # It lies down on what is under it, and hangs free once past the widest part of the head.
        off = np.clip(h - low - 0.004, 0, 0.05) * cling * np.clip(n[:, 2] * 2.5 + 0.75, 0, 1)
        q = q - n * off[:, None]
        h = h - off
        sunk = h < low
        q = np.where(sunk[:, None], q + n * (low - h)[:, None], q)
        d = unit(q - line[-1])
        line.append(q.copy())
        face.append(n)
    return np.stack(line, 1), np.stack(face, 1)


def _strips(line, face, wide, lanes, rng, shade, tilt=0.35):
    """A strip along each line, thinner to its end, turned a little out of the way of the next."""
    n, m = line.shape[:2]
    along = unit(np.gradient(line, axis=1))
    a = unit(np.cross(along, face))
    t = rng.normal(0, tilt, (n, 1, 1))
    a = unit(a * np.cos(t) + face * np.sin(t))
    v = np.linspace(0, 1, m)[None, :, None]
    w = np.asarray(wide)
    w = (w[:, None, None] if w.ndim else w) * (1.0 - 0.45 * v ** 2) * rng.uniform(0.75, 1.2, (n, 1, 1)) / 2
    lane = rng.integers(lanes[0], lanes[1], n)
    flip = rng.random(n) < 0.5
    u0, u1 = lane / LANES, (lane + 1) / LANES
    u0, u1 = np.where(flip, u1, u0), np.where(flip, u0, u1)
    co = np.stack([line - a * w, line + a * w], 2).reshape(-1, 3)
    # A bunch of hair shines like something round, not like a strip of paper.
    nn = np.stack([unit(face * 1.0 - a * 0.55), unit(face * 1.0 + a * 0.55)], 2).reshape(-1, 3)
    vv = np.broadcast_to(v[..., 0], (n, m))
    uv = np.stack([np.stack([np.broadcast_to(u0[:, None], (n, m)), vv], -1), np.stack([np.broadcast_to(u1[:, None], (n, m)), vv], -1)], 2).reshape(-1, 2)
    tone = np.repeat(np.asarray(shade, float) * np.ones(n), m * 2)
    root = np.stack([vv, vv], 2).reshape(-1)
    faces = [(i * m * 2 + j * 2, i * m * 2 + j * 2 + 1, i * m * 2 + j * 2 + 3, i * m * 2 + j * 2 + 2) for i in range(n) for j in range(m - 1)]
    return co, nn, uv, np.stack([tone, root], -1), faces


def _join(parts):
    co, nn, uv, sh, faces, at = [], [], [], [], [], 0
    for p in parts:
        co.append(p[0]), nn.append(p[1]), uv.append(p[2]), sh.append(p[3])
        faces += [tuple(i + at for i in f) for f in p[4]]
        at += len(p[0])
    return dict(co=np.concatenate(co), n=np.concatenate(nn), uv=np.concatenate(uv), shade=np.concatenate(sh), faces=np.array(faces))


def grow(skull, style, seed=1, under=None):
    """`under`: a cap, given as what says of a point whether it is below its edge."""
    rng = np.random.default_rng(seed)
    how = STYLES[style]
    k, mid = skull.k, skull.mid
    p = skull.roots(how["many"], rng, how.get("where"))
    if under is not None:
        p = p[under(p) < 0.006]
    h = (p - mid) / k
    crown = mid + V(0.012, 0.045, 0.085) * k
    parts = []
    if how["comb"] == "knot":
        knot = mid + how["knot"] * k
        far = np.linalg.norm(p - knot, axis=1)
        way = lambda q: unit(knot - q)
        long = far * 1.10 + 0.006
        line, face = _march(skull, p, way(p), long, how["steps"], 0.0, 0.05, way, rng, 0.0012, 0.0018, 0.0075)
        # All of them go in at the knot.
        t = np.linspace(0, 1, line.shape[1])[None, :, None] ** 3
        line = line * (1 - t) + (knot + (line[:, -1:] - knot) * 0.25) * t
        parts.append(_strips(line, face, how["wide"] * k, (0, 5), rng, rng.uniform(0.8, 1.05, len(p)), 0.18))
        # Short ones that would not be tied, at the nape and before the ears.
        loose = skull.roots(60, rng, lambda h: ((h[:, 2] < -0.045) | (h[:, 1] < -0.080)) * 1.0)
        if under is not None:
            loose = loose[under(loose) < 0.006]
        if len(loose):
            l2, f2 = _march(skull, loose, way(loose) + rng.normal(0, 0.6, loose.shape), rng.uniform(0.02, 0.05, len(loose)), 4, 0.5, 0.35, way, rng, 0.02)
            parts.append(_strips(l2, f2, 0.010 * k, (5, 8), rng, 1.0, 0.5))
        out = unit(knot - mid)
        if how["tail"] == "bun":
            c, r, tube = knot + out * 0.016 * k, 0.0165 * k, 0.0125 * k
            e1 = unit(np.cross(out, V(1, 0, 0)))
            e2 = np.cross(out, e1)
            n, m = 74, 8
            a0, b0 = rng.uniform(0, math.tau, n), rng.uniform(0, math.tau, n)
            t = np.linspace(0, 1, m)[None]
            a, bb = a0[:, None] + t * 1.9, b0[:, None] + t * 1.5
            ring = np.cos(a)[..., None] * e1 + np.sin(a)[..., None] * e2
            nn = unit(ring * np.cos(bb)[..., None] + out * np.sin(bb)[..., None])
            line = c + ring * r + nn * tube * rng.uniform(0.85, 1.12, (n, 1, 1))
            parts.append(_strips(line, nn, 0.016 * k, (0, 5), rng, rng.uniform(0.75, 1.0, n), 0.12))
        else:
            n, m = (58, 11) if how["tail"] == "tail" else (90, 14)
            long = (0.20 if how["tail"] == "tail" else 0.26) * k
            t = np.linspace(0, 1, m)
            # Out from the knot, over, and down the back, clear of the neck.
            spine = np.stack([np.zeros(m), knot[1] + 0.030 * k * np.sin(np.clip(t * 5, 0, 1.45)) + 0.012 * t, knot[2] + 0.010 * k * np.sin(np.clip(t * 9, 0, math.pi)) - long * np.clip(t - 0.07, 0, 1)], 1)
            a = rng.uniform(0, math.tau, n)
            r = np.sqrt(rng.uniform(0.15, 1, n))
            if how["tail"] == "tail":
                fat = 0.017 * k * np.interp(t, [0, 0.1, 0.35, 1], [0.45, 0.8, 1.0, 0.45])
                off = np.stack([np.cos(a), np.sin(a) * 0.8, 0 * a], 1)[:, None] * (r[:, None] * fat[None])[..., None]
                line = spine[None] + off
                nn = np.broadcast_to(unit(off + V(0, 0.002, 0)), line.shape)
                parts.append(_strips(line, nn, 0.015 * k, (1, 6), rng, 0.8 + 0.25 * r, 0.3))
            else:
                lock = rng.integers(0, 3, n)
                ph = t[None] * math.tau * 2.6 + lock[:, None] * math.tau / 3
                fat = 0.0115 * k * np.interp(t, [0, 0.08, 0.8, 1], [0.6, 1.0, 0.75, 0.3])
                c = np.stack([np.sin(ph) * 0.95, np.cos(2 * ph) * 0.45, 0 * ph], -1) * fat[None, :, None]
                o = np.stack([np.cos(a), np.sin(a), 0 * a], 1)[:, None] * (r[:, None] * fat[None] * 0.62)[..., None]
                line = spine[None] + c + o
                nn = unit(o + V(0, 0.004, 0) * fat[None, :, None] * 60)
                parts.append(_strips(line, nn, 0.0105 * k, (0, 5), rng, 0.8 + 0.25 * r, 0.25))
    else:
        # Shorter down the neck and round the ears, where the scissors went last.
        long = rng.uniform(*how["long"], len(p)) * k * np.interp(h[:, 2], [-0.09, -0.03, 0.04], [0.45, 0.75, 1.0])
        if how["comb"] == "crown":
            def way(q):
                g = (q - mid) / k
                d = unit(q - crown) + V(0, 0, -0.5)
                top = np.clip((g[:, 2] - 0.03) / 0.05, 0, 1)[:, None]
                return unit(d * (1 - top * 0.6) + V(0.25, -1.0, -0.1) * top * 0.9)
        elif how["comb"] == "back":
            way = lambda q: unit(V(0, 1.0, 0) * np.clip(((q - mid) / k)[:, 2:3] * 9 + 0.6, 0.15, 1) + V(0, 0.15, -0.75) + unit(q - mid) * V(0.5, 0, 0))
        else:
            # Parted to one side, and straight down from there.
            def way(q):
                g = (q - mid) / k
                s = np.sign(g[:, 0:1] - 0.016 + 1e-6)
                top = np.clip((g[:, 2:3] - 0.02) / 0.05, 0, 1)
                return unit(V(1, 0, 0) * s * top + V(0, 0.18, 0) * np.sign(g[:, 1:2] + 0.05) + V(0, 0, -1) * (1.15 - top * 0.7))
            low = mid[2] - 0.135 * k
            long = np.clip((p[:, 2] - low) * 1.12 + 0.05 * np.clip(h[:, 2] / 0.09, 0, 1), 0.05, 0.27) * rng.uniform(0.93, 1.04, len(p))
        line, face = _march(skull, p, way(p), long, how["steps"], how["falls"], how["lift"], way, rng, how.get("wave", 0.004), 0.0020, 0.014 if how["comb"] == "part" else 0.009, how.get("cling", 0.45))
        parts.append(_strips(line, face, how["wide"] * k, how.get("lanes", (0, 6)), rng, rng.uniform(0.88, 1.06, len(p)), 0.30))
    return _join(parts)


def brows(skull, seed=1, thick=1.0):
    """Two eyebrows, a little rough."""
    rng = np.random.default_rng(seed + 90)
    b, k = skull.b, skull.k
    parts = []
    for x, g in ((1, "helper-l-eye"), (-1, "helper-r-eye")):
        eye = b.co[b.group[g]].mean(0)
        n = int(46 * thick)
        t = rng.uniform(0, 1, n)
        p = eye + np.stack([x * (-0.017 + 0.043 * t), np.full(n, -0.03), 0.0195 + 0.0055 * np.sin(np.clip(t * 1.35, 0, 1) * math.pi * 0.62) - 0.008 * np.clip(t - 0.7, 0, 1) + rng.normal(0, 0.0014, n) * (1.2 - t)], 1) * k
        s, nn, h = skull.near(p)
        p = s
        d = unit(np.stack([np.full(n, x * 1.0), np.full(n, 0.12), 0.55 - 0.95 * t + rng.normal(0, 0.15, n)], 1))
        line, face = _march(skull, p, d, rng.uniform(0.007, 0.012, n), 2, 0.0, 0.10, lambda q: d, rng, 0.0, 0.0010, 0.0010)
        parts.append(_strips(line, face, 0.0045 * k, (4, 8), rng, 0.8, 0.2))
    return _join(parts)


def nap(skull, canon, deep=0.007, layers=5):
    """Hair cut nearly to the skin: thin skins one over another, each with fewer hairs left in it."""
    c = F.Cut(skull.scalp, len(canon.co))
    c.keep([True] * len(c.faces))
    c.finer()
    co = c.on(skull.b.co)
    co = F.smoothed(co, c.faces, 2)
    n = F.normals(co, c.faces)
    edge = np.zeros(c.n)
    for r in c.rims():
        edge[r] = 1
    edge = np.clip(F.spread(edge, c.faces, 3) * 2.2, 0, 1)
    parts = []
    h = (co - skull.mid) / skull.k
    uv = np.stack([np.arctan2(h[:, 0], h[:, 1]) * 0.09, h[:, 2] + np.hypot(h[:, 0], h[:, 1]) * -0.6], 1)
    for j in range(layers):
        t = (j + 0.4) / layers
        lean = V(0, -0.25, -0.5) * deep * t * t
        parts.append((co + n * (0.0006 + deep * t)[..., None] * (1 - edge * 0.75)[:, None] + lean if False else co + n * ((0.0006 + deep * t) * (1 - edge * 0.75))[:, None] + lean, n, uv, np.stack([1 - edge * 0.9, np.full(len(co), t)], -1), c.faces))
    return _join(parts)


def cap(skull, low=-0.048, tall=0.012, roll=0.055):
    """A knitted cap pulled down over the tops of the ears, its edge turned up. Worked out going round and up, so that ears do not come into it."""
    k, mid = skull.k, skull.mid
    on = skull.ear < 0.02
    p = (skull.co[on] - mid) / k
    r = np.linalg.norm(p, axis=1)
    p = p / r[:, None]
    M, R = 72, 20
    a = np.arange(M) / M * math.tau
    under = lambda h: h[..., 2] - (0.012 + low) + h[..., 1] * 0.42

    def head(d):
        w = np.exp((np.einsum("...i,ji->...j", d, p) - 1) / 0.006)
        return (w * r).sum(-1) / w.sum(-1)
    # How far down it comes, all the way round.
    lo, hi = np.full(M, -1.2), np.full(M, 1.2)
    way = lambda e: np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1)
    for _ in range(22):
        e = (lo + hi) / 2
        f = under(way(e) * head(way(e))[:, None])
        lo, hi = np.where(f < 0, e, lo), np.where(f < 0, hi, e)
    first = (lo + hi) / 2
    t = np.linspace(0, 1, R)
    e = first[None] + (math.pi / 2 - 0.02 - first[None]) * t[:, None]
    d = np.stack([way(x) for x in e])
    rad = head(d)
    for _ in range(3):
        rad = rad * 0.5 + (np.roll(rad, 1, 1) + np.roll(rad, -1, 1)) * 0.25
    up = np.clip((d[..., 2] * rad + 0.02) / 0.10, 0, 1)
    # Wool that stands up by itself never does so evenly.
    rad = rad + 0.0085 + 0.007 * up + (np.sin(a * 5 + 1) * 0.0022 + np.sin(a * 3 + 4 * up) * 0.0026) * up
    co = d * rad[..., None] + V(0, 0.016, 0.012 + tall) * (up ** 2)[..., None]
    ring, out = co[0], unit(d[0] * V(1, 1, 0.2))
    grid = lambda n: [(j * (M + 1) + i, j * (M + 1) + i + 1, (j + 1) * (M + 1) + i + 1, (j + 1) * (M + 1) + i) for j in range(n - 1) for i in range(M)]
    shut = lambda q: np.concatenate([q, q[:, :1]], 1).reshape(-1, 3)
    whole = np.append(a, math.tau) * 0.088 * 7 / math.tau / 0.088 * 0.088
    parts = []

    def add(q, along, shade, rib):
        c, f = shut(q) * k + mid, grid(len(q))
        n = F.normals(c, f)
        if (n * (c - mid)).sum() < 0:
            f, n = [x[::-1] for x in f], -n
        # Both ends of the way round are the same place.
        n = n.reshape(len(q), M + 1, 3)
        n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
        parts.append((c, n.reshape(-1, 3), np.stack([np.tile(whole, len(q)), np.repeat(along, M + 1)], 1), np.stack([np.repeat(shade, M + 1), np.full(len(c), rib)], -1), f))
    add(co, t * 0.15, 1 - 0.55 * np.clip(1 - t / 0.30, 0, 1), 0.0)
    # The turned up edge: a band of its own, thick, a little uneven.
    prof = [(0.0008, 0.004, 0.45), (0.0055, -0.001, 0.8), (0.0085, 0.006, 1.0), (0.0090, 0.3, 1.0), (0.0085, 0.75, 1.0), (0.0065, 0.97, 0.95), (0.0010, 0.985, 0.5)]
    rows = []
    for o, u, s in prof:
        w = roll * (1 + 0.10 * np.sin(a * 2 + 1))
        z = ring[:, 2] + u * w
        # Out as far as the cap is at that height.
        j = np.argmax(co[..., 2] > z[None], axis=0)
        j = np.maximum(j, 1)
        i = np.arange(M)
        q = (z - co[j - 1, i, 2]) / np.maximum(co[j, i, 2] - co[j - 1, i, 2], 1e-6)
        c = co[j - 1, i] + (co[j, i] - co[j - 1, i]) * np.clip(q, 0, 1)[:, None]
        c[:, 2] = z
        rows.append(c + out * (o + 0.0015))
    add(np.array(rows), np.array([x[1] for x in prof]) * roll, np.array([x[2] for x in prof]), 1.0)
    got = _join(parts)
    got["under"] = lambda q: under((q - mid) / k)
    return got


if __name__ == "__main__":
    import sys
    strands(sys.argv[1])
