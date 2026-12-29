"""Reads what dev/flicker.gd wrote and names the surfaces that fight for the same place, the worst first.
    python tools/flicker.py <folder> [how many to name]"""
import collections, json, sys, zlib
import numpy as np

said = json.load(open(sys.argv[1] + "/views.json")); wide, high = said["size"]; levels, names = said["levels"], said["numbers"]
raw = open(sys.argv[1] + "/views.bin", "rb"); fights, where = collections.Counter(), {}


def view(size):
    a = np.frombuffer(zlib.decompress(raw.read(size), 47), "u1").reshape(high, wide, 3)
    n = np.rint(a * ((levels - 1) / 255.0)).astype("i4")
    return n[..., 0] + n[..., 1] * levels + n[..., 2] * levels * levels


# What is let pass: a few hundred pixels are left where a view stands with its eye all but inside something.
MOST = 10000


def thick(mask):
    """Only where the change is a patch and not the edge of something: five or more of the nine round it."""
    m = np.pad(mask.astype("i4"), 1); s = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    return mask & (s[1:-1, 1:-1] >= 5)


views = said["views"]
for v in range(0, len(views), 3):
    a, b, c = (view(views[v + k][0]) for k in range(3))
    for x, y in ((a, b), (a, c)):
        bad = thick((x != y) & (x > 0) & (y > 0))
        if not bad.any():
            continue
        low, big = np.minimum(x, y)[bad], np.maximum(x, y)[bad]; key, n = np.unique(low.astype("i8") * 100000 + big, return_counts=True); ys, xs = np.nonzero(bad)
        for k, count in zip(key, n):
            one, two = int(k // 100000), int(k % 100000)
            if max(one, two) > len(names) or names[one - 1] == names[two - 1] and names[one - 1][1] != "?":
                continue  # the same paint on one piece looks the same whichever is in front; two pieces have each their own light baked in
            fights[(one, two)] += int(count)
            if count > where.get((one, two), (0,))[0]:
                i = np.nonzero((low == one) & (big == two))[0][0]; where[(one, two)] = (int(count), [round(q, 1) for q in views[v][1:4]], views[v][4], (int(xs[i]), int(ys[i])))
for (one, two), n in fights.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 60):
    print("%7d  %s / %s  with  %s / %s   worst %d from %s look %d at %s" % ((n, *names[one - 1], *names[two - 1]) + where[(one, two)]))
total = sum(fights.values())
print("FLICKER %d pixels, %d pairs, in %d views: %s" % (total, len(fights), len(views) // 3, "good" if total <= MOST else "TOO MANY, over %d" % MOST))
sys.exit(0 if total <= MOST else 1)
