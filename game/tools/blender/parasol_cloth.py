"""How the quilts on the deck of the Parasol lie: four drawings of one panel, 2.4 m square, let fall by the engine that drapes cloth and written down
as how high each of its threads stands. tools/parasol_quilt.py sews the small things on and makes the pages of it, tools/blender/parasol_ground.py lays
the panels.

    blender --background --factory-startup --python tools/blender/parasol_cloth.py -- <folder> [A|B|C|D]

HOW IT IS MADE: coated glass cloth over a hand of wadding, sewn through every 0.4 by 0.6 m to the grit shield under it; over one of her frames down its
middle; laced to the next panel all round, by a grommet every 0.15 m. More cloth than there is room for, as in all quilts, so it puckers along
every row of stitches and pulls in stars to every grommet.
"""
import math
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np

SIDE, STEP = 2.4, 0.008
EDGE = SIDE / 2 - 0.016       # its hem: two fingers are left between two panels
HOLE = EDGE - 0.026           # the row of grommets
APART = 0.15
RIDGE = 0.052                 # how high the frame stands under it
ROWS, LINES = (-0.8, -0.4, 0.0, 0.4, 0.8), (-0.6, 0.6)
KINDS = {  # seed, how much too much cloth, how hard the wadding pushes, which stitches have gone (row, from, to)
    "A": (3, 0.020, 7.0, ()),
    "B": (5, 0.034, 5.0, ((0.4, -0.15, 0.55),)),
    "C": (9, 0.026, 9.0, ()),
    "D": (12, 0.044, 4.0, ((-0.4, -1.1, -0.35), (0.0, 0.62, 1.1))),
}


def lie(kind, frames=70):
    seed, more, push, gone = KINDS[kind]
    q = random.Random(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    n = round(2 * EDGE / STEP) + 1
    x = np.linspace(-EDGE, EDGE, n)
    X, Y = np.meshgrid(x, x)
    rng = np.random.default_rng(seed)
    Z = 0.004 * np.sin(X * 9 + seed) * np.sin(Y * 7.3 + seed * 2) + rng.normal(0, 0.0008, X.shape)
    pin = np.zeros_like(X)

    def hold(cx, cy, z, r=0.0045):
        i, j = round((cx + EDGE) / STEP), round((cy + EDGE) / STEP)
        r = max(0, round(r / STEP))
        for a in range(j - r, j + r + 1):
            for b in range(i - r, i + r + 1):
                if 0 <= a < n and 0 <= b < n:
                    pin[a, b], Z[a, b] = 1.0, z
    # The rows it is sewn along, a stitch every inch, by hand: not quite straight.
    for y in ROWS:
        bow = q.uniform(-0.012, 0.012)
        for k in range(int(2 * HOLE / 0.026)):
            cx = -HOLE + 0.02 + k * 0.026 + q.uniform(-0.004, 0.004)
            if abs(cx) < 0.07 or any(g[0] == y and g[1] < cx < g[2] for g in gone):
                continue
            hold(cx, y + bow * math.sin(cx * 2.3 + seed) + q.uniform(-0.002, 0.002), 0.0)
    for c in LINES:
        bow = q.uniform(-0.012, 0.012)
        for k in range(int(2 * HOLE / 0.026)):
            cy = -HOLE + 0.02 + k * 0.026 + q.uniform(-0.004, 0.004)
            hold(c + bow * math.sin(cy * 2.1 + seed), cy, 0.0)
    # The frame: a bar two fingers wide with its edges taken off, and not one of them was set at quite one height.
    level = np.interp(x, np.linspace(-EDGE, EDGE, 7), RIDGE * rng.uniform(0.92, 1.04, 7))
    for i in np.nonzero(np.abs(x) < 0.030)[0]:
        Z[:, i], pin[:, i] = level * (1 - 0.22 * (x[i] / 0.030) ** 2), 1.0
    # And the cloth comes down off it on both sides, or it would have to be blown up over it.
    slope = np.clip(1 - (np.abs(X) - 0.028) / 0.11, 0, 1) * (np.abs(X) >= 0.030)
    Z += (1 - pin) * slope * level[:, None] * 0.72
    # The grommets. Whoever laced it pulled some harder than others.
    m = int(2 * HOLE / APART)
    for k in range(m + 1):
        t = -HOLE + 2 * HOLE * k / m
        for s in (-1, 1):
            low = 0.004 + 0.004 * q.random()
            hold(t, s * HOLE, low if abs(t) > 0.09 else RIDGE * 0.75, 0.010)
            hold(s * HOLE, t, low, 0.010)
    me = bpy.data.meshes.new("cloth")
    idx = np.arange(n * n).reshape(n, n)
    faces = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], faces.tolist())
    ob = bpy.data.objects.new("cloth", me)
    bpy.context.scene.collection.objects.link(ob)
    g = ob.vertex_groups.new(name="held")
    g.add([int(i) for i in np.nonzero(pin.reshape(-1))[0]], 1.0, "REPLACE")
    c = ob.modifiers.new("cloth", "CLOTH")
    s = c.settings
    s.quality, s.mass, s.air_damping = 5, 0.12, 4.0
    s.vertex_group_mass, s.pin_stiffness = "held", 1.0
    s.tension_stiffness = s.compression_stiffness = 22.0
    s.shear_stiffness, s.bending_stiffness = 9.0, 0.55
    s.bending_damping, s.tension_damping, s.compression_damping, s.shear_damping = 0.5, 6, 6, 6
    s.shrink_min = -more
    s.use_pressure, s.uniform_pressure_force, s.pressure_factor = True, push, 1.0
    s.effector_weights.gravity = 0.0
    c.collision_settings.use_collision = False
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    t0 = time.time()
    for f in range(1, frames + 1):
        sc.frame_set(f)
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    co = np.zeros(len(got.vertices) * 3, np.float32)
    got.vertices.foreach_get("co", co)
    co = co.reshape(n, n, 3)
    print(f"wrote {kind}: {n} by {n}, {time.time() - t0:.0f} s, from {co[..., 2].min():.4f} to {co[..., 2].max():.4f}, aside {np.abs(co[..., 0] - X).max():.4f}", flush=True)
    return co


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    for k in a[1:] or KINDS:
        np.save(Path(a[0]) / f"cloth_{k}.npy", lie(k))
