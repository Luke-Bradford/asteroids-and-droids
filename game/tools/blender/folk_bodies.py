"""Ten bodies for the Forty, out of MakeHuman's base mesh (CC0), by way of MPFB 2, which is only a tool here: nothing of it goes in the game.

FOLK_WORK=<folder> BLENDER_USER_RESOURCES=<a profile with MPFB in it> blender -b -P folk_bodies.py [-- a b ..]
Writes FOLK_WORK/bodies/<letter>.npz: the skin, its pages, who is where on it, the bones and what each holds. See docs/art/the-forty.md.
"""
import json
import os
import sys

import addon_utils
import bpy
import numpy as np

addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

WORK = os.environ["FOLK_WORK"]
# gender: 0 woman, 1 man. age: 0.19 is eleven, 0.5 twenty-five, 1 ninety. Then how tall, metres, and what is their own.
WHO = {
    "a": (dict(gender=1.0, age=0.66, muscle=0.72, weight=0.66, proportions=0.5, race=(0, 0, 1)), 1.80, {"torso-scale-horiz-incr": 0.35, "neck-scale-horiz-incr": 0.3, "head-square": 0.5}),
    "b": (dict(gender=0.0, age=0.80, muscle=0.40, weight=0.28, proportions=0.5, race=(0, 1, 0)), 1.73, {"head-rectangular": 0.6, "neck-scale-vert-incr": 0.4, "nose-scale-vert-incr": 0.5, "head-fat-decr": 0.6}),
    "c": (dict(gender=1.0, age=0.56, muscle=0.62, weight=0.62, proportions=0.4, race=(0.55, 0.45, 0)), 1.64, {"torso-scale-horiz-incr": 0.4, "head-round": 0.6, "nose-hump-incr": 0.4}),
    "d": (dict(gender=0.0, age=0.60, muscle=0.42, weight=0.40, proportions=0.45, race=(1, 0, 0)), 1.57, {"head-oval": 0.6}),
    "e": (dict(gender=1.0, age=0.84, muscle=0.45, weight=0.86, proportions=0.4, race=(0.1, 0.75, 0.15)), 1.71, {"head-fat-incr": 0.5, "nose-scale-vert-incr": 0.6, "nose-hump-incr": 0.6, "stomach-pregnant-incr": 0.22, "neck-double-incr": 0.4}),
    "f": (dict(gender=0.0, age=0.71, muscle=0.55, weight=0.78, proportions=0.45, race=(0, 0, 1)), 1.68, {"head-round": 0.4, "torso-scale-horiz-incr": 0.2}),
    "g": (dict(gender=1.0, age=0.76, muscle=0.44, weight=0.28, proportions=0.5, race=(0, 1, 0)), 1.88, {"head-rectangular": 0.7, "head-fat-decr": 0.7, "neck-scale-vert-incr": 0.5, "chin-prominent-incr": 0.4}),
    "h": (dict(gender=0.0, age=0.49, muscle=0.50, weight=0.42, proportions=0.6, race=(1, 0, 0)), 1.66, {"head-oval": 0.4}),
    "i": (dict(gender=1.0, age=0.51, muscle=0.80, weight=0.55, proportions=0.6, race=(0, 1, 0)), 1.83, {"torso-vshape-incr": 0.4, "head-square": 0.3, "chin-width-incr": 0.3}),
    "j": (dict(gender=0.0, age=0.29, muscle=0.45, weight=0.36, proportions=0.5, race=(0.4, 0.4, 0.2)), 1.50, {}),
}
KEEP = ("body", "helper-tights", "helper-skirt", "helper-hair", "helper-l-eye", "helper-r-eye", "helper-l-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-1", "helper-r-eyelashes-2", "scalp", "ears", "lips", "fingernails")


def make(k):
    bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    how, tall, own = WHO[k]
    m = TargetService.get_default_macro_info_dict()
    for n, v in how.items():
        m[n] = dict(zip(("asian", "caucasian", "african"), v)) if n == "race" else v
    m["height"] = 0.5
    m["cupsize"], m["firmness"] = (0.0 if k == "j" else 0.45), 0.4
    b = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=m)
    for t, v in own.items():
        path = TargetService.target_full_path(t)
        if not path:
            for p in ("l-", "r-"):
                if TargetService.target_full_path(p + t):
                    TargetService.load_target(b, TargetService.target_full_path(p + t), weight=v)
            print(k, "no such target:", t)
            continue
        TargetService.load_target(b, path, weight=v)
    # Nobody who has slept so long opens their eyes all the way, and they look at the floor.
    kin = ("asian", "caucasian", "african")[int(np.argmax(how["race"]))]
    for x in ("left", "right"):
        TargetService.load_target(b, os.path.join(os.path.dirname(TargetService.target_full_path("head-oval")), "..", "expression", "units", kin, f"eye-{x}-closure.target.gz"), weight=0.72)
    # So tall and no other: longer legs or a longer back come from the figures above, and this only sets the measure.
    if b.data.shape_keys:
        b.shape_key_add(name="all", from_mix=True)
        got = np.empty(len(b.data.vertices) * 3)
        b.data.shape_keys.key_blocks["all"].data.foreach_get("co", got)
        b.shape_key_clear()
    else:
        got = np.empty(len(b.data.vertices) * 3)
        b.data.vertices.foreach_get("co", got)
    got = got.reshape(-1, 3)
    names = [g.name for g in b.vertex_groups]
    groups = {n: [] for n in KEEP}
    for v in b.data.vertices:
        for g in v.groups:
            if names[g.group] in groups:
                groups[names[g.group]].append(v.index)
    body = np.array(groups["body"])
    low, high = got[body, 2].min(), got[body, 2].max()
    s = tall / (high - low)
    got = (got - (0, 0, low)) * s
    b.data.vertices.foreach_set("co", got.ravel())
    b.data.update()
    rig = HumanService.add_builtin_rig(b, "game_engine")
    bones = [(x.name, x.parent.name if x.parent else "", *x.head_local, *x.tail_local) for x in rig.data.bones]
    names = [g.name for g in b.vertex_groups]
    at = {x[0]: i for i, x in enumerate(bones)}
    w = np.zeros((len(b.data.vertices), len(bones)), np.float32)
    for v in b.data.vertices:
        for g in v.groups:
            if names[g.group] in at:
                w[v.index, at[names[g.group]]] = g.weight
    uv = np.empty(len(b.data.loops) * 2)
    b.data.uv_layers[0].data.foreach_get("uv", uv)
    faces = np.array([list(p.vertices) for p in b.data.polygons if len(p.vertices) == 4])
    luv = np.array([[uv.reshape(-1, 2)[i] for i in p.loop_indices] for p in b.data.polygons if len(p.vertices) == 4])
    np.savez_compressed(f"{WORK}/bodies/{k}.npz", co=got.astype(np.float32), faces=faces, uv=luv.astype(np.float32), w=w, bones=np.array(json.dumps(bones)), **{"g_" + n: np.array(v) for n, v in groups.items()})
    print(f"{k}: {len(got)} corners, {len(faces)} faces of {len(b.data.polygons)}, scaled {s:.3f}, unheld {int((w[body].sum(1) < 0.5).sum())}", flush=True)


os.makedirs(WORK + "/bodies", exist_ok=True)
for k in (sys.argv[sys.argv.index("--") + 1:] or WHO) if "--" in sys.argv else WHO:
    make(k)
