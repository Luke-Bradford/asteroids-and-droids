"""What lies about a works that nobody has swept: ore chips, swarf, nuts, offcuts. Each is a few
centimetres across and made of very little, because hundreds are thrown down at once.

blender --background --factory-startup --python tools/blender/litter.py -- <out.glb>
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from parts import FACE, rounded  # noqa: E402
from shapes import Piece, at, export, start  # noqa: E402


def chip(name, seed, flat):
    """A broken bit of ore: a lump with its corners knocked off."""
    p = Piece(name)
    chance = random.Random(seed)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=0.03)
    for v in tmp.verts:
        v.co *= 1 + 0.5 * noise.noise(v.co * 38 + Vector((seed * 7.1, 0, 0)))
    for _ in range(4):  # clean breaks
        way = Vector([chance.uniform(-1, 1) for _ in range(3)]).normalized()
        for v in tmp.verts:
            over = v.co.dot(way) - 0.021
            if over > 0:
                v.co -= way * over
    made = {v: p.bm.verts.new((v.co.x, v.co.y * flat, v.co.z)) for v in tmp.verts}
    p._finish([p.bm.faces.new([made[v] for v in f.verts]) for f in tmp.faces], "ore", 0, None)
    tmp.free()
    p.done()


def swarf():
    """A curl of steel off a cutter."""
    p = Piece("LitterSwarf")
    turns = [(k * 0.55, 0.011 + 0.004 * math.sin(k * 0.9)) for k in range(22)]
    p.pipe("steel", [Vector((k * 0.0042 - 0.045, r + r * math.sin(a), r * math.cos(a))) for k, (a, r) in enumerate(turns)], 0.0022, 0.002, 4)
    p.done()


def nut():
    p = Piece("LitterNut")
    p.lathe("steel", at(0, 0, 0), [(0.009, 0), (0.019, 0), (0.021, 0.003), (0.021, 0.012), (0.019, 0.015), (0.009, 0.015), (0.009, 0)], 6)
    p.done()


def offcut():
    """A bent corner of plate, painted once."""
    p = Piece("LitterOffcut")
    p.slab("accent", at(0, 0.006, 0, 0, FACE - 90), [(-0.06, -0.03), (0.05, -0.035), (0.065, 0.01), (0.01, 0.04), (-0.05, 0.022)], 0.006, 0.001)
    p.slab("accent", at(-0.055, 0.018, 0, 90, 20), rounded(0.045, 0.028, 0.004, 2), 0.006, 0.001)
    p.done()


if __name__ == "__main__":
    start(soft=0.001, grid=0.5, near=0.05)
    chip("LitterChip0", 3, 0.62)
    chip("LitterChip1", 8, 0.8)
    chip("LitterChip2", 14, 0.45)
    swarf()
    nut()
    offcut()
    export(sys.argv[-1])
