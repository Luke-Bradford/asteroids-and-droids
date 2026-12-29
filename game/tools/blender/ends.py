"""Pipes that stop in the air. Draws a room as its own script does, writes down where every pipe, rod, hose and cable begins and ends, and
says which of those ends touch nothing at all and could be seen by somebody.

    blender --background --factory-startup --python tools/blender/ends.py -- plant

An end is held when something that is not the pipe itself, nor another that stops beside it, is within NEAR of its middle or its rim. A solid
rod may stick out past what holds it, as a handrail does, so long as something does; a pipe or a cable may not.
The script of the room must have draw(), which sets every piece down, STANDS and eyes(); looks(), if it has them, are eyes outside it."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import fit  # noqa: E402
import parts  # noqa: E402
import shapes  # noqa: E402

NEAR = 0.03
FAR = 11.0  # nobody makes out the end of a pipe from further off
BUNDLES = ("flex", "hose", "run", "loom")  # one thing each, whatever they are made of
SOFT = ("cable", "cable_pale", "cable_red", "rubber", "lagging")
ENDS = []  # piece, spot, the way out of it, thickness, what of, whose, the line of it if it is a solid rod, who asked for it
FIRST = {}  # where the first corner of each piece was when it was done, for some are moved after
now = [0, 0]  # the last number given out, and how deep in calls we are


def thing(draw, tell):
    """`draw`, with all that it draws given one number, and its two ends written down."""
    def wrapped(p, *a, **k):
        if now[1] == 0:
            now[0] += 1
        now[1] += 1
        try:
            old = len(p.bm.faces)
            got = draw(p, *a, **k)
        finally:
            now[1] -= 1
        own = p.bm.faces.layers.int.get("own") or p.bm.faces.layers.int.new("own")
        p.bm.faces.ensure_lookup_table()
        for f in p.bm.faces[old:]:
            f[own] = now[0]
        for spot, way, r, mat, rod in tell(*a, **k) if tell else ():
            f, asked = sys._getframe(1), ""
            while f and f.f_code.co_name not in ("draw", "main"):
                if Path(f.f_code.co_filename).stem != "ends":
                    asked = f"{Path(f.f_code.co_filename).stem}:{f.f_lineno} " + asked
                f = f.f_back
            ENDS.append((p.name, Vector(spot), Vector(way).normalized(), r, mat, now[0], () if mat in SOFT else rod, asked))
        return got
    return wrapped


def of_pipe(mat, points, r, bend=None, sides=14):
    q = [Vector(v) for v in points]
    return (q[0], q[0] - q[1], r, mat, ()), (q[-1], q[-1] - q[-2], r, mat, ())


def of_skin(mat, rings, ends=True, loop=False, smooth=False):
    if loop or len(rings) < 3:
        return ()
    m = [sum((Vector(v) for v in ring), Vector()) / len(ring) for ring in rings]
    r = max((Vector(v) - m[0]).length for v in rings[0])
    long = sum((b - a).length for a, b in zip(m, m[1:]))
    if r > 0.12 or long < r * 5 or (m[1] - m[0]).length < 1e-6 or (m[-1] - m[-2]).length < 1e-6:
        return ()
    rod = [a.lerp(b, j / 8) for a, b in zip(m, m[1:]) for j in range(9)] if ends else ()
    return (m[0], m[0] - m[1], r, mat, rod), (m[-1], m[-1] - m[-2], r, mat, rod)


def of_lathe(mat, where, profile, sides=32, bevel=0.0, edge="edge", sharp=25.0):
    low, high, r = min(h for _, h in profile), max(h for _, h in profile), max(r for r, _ in profile)
    if high - low < r * 5 or r > 0.2:
        return ()
    a, b = where @ Vector((0, low, 0)), where @ Vector((0, high, 0))
    rod = [a.lerp(b, k / 12) for k in range(13)]
    return (a, a - b, r, mat, rod if profile[0][0] < 1e-6 else ()), (b, b - a, r, mat, rod if profile[-1][0] < 1e-6 else ())


def watch(room):
    def patch(name, tell):
        old = getattr(parts, name, None) or getattr(fit, name)
        new = thing(old, tell)
        for m in list(sys.modules.values()):
            if getattr(m, name, None) is old:
                setattr(m, name, new)
    def done(p, *a, old=shapes.Piece.done):
        p.bm.verts.ensure_lookup_table()
        FIRST[p.name] = p.bm.verts[0].co.copy()
        return old(p, *a)
    def begin(p, *a, old=shapes.Piece.__init__, **k):
        old(p, *a, **k)
        p.bm.faces.layers.int.new("own")  # now, for a new layer makes every face that somebody kept hold of a dead one
    shapes.Piece.__init__ = begin
    shapes.Piece.done = done
    def begun(p, *a, old=shapes.Piece.__init__, **k):  # numbered from the start: adding the numbers later loses every face somebody still holds
        old(p, *a, **k)
        p.bm.faces.layers.int.new("own")
    shapes.Piece.__init__ = begun
    patch("skin", of_skin)
    for name in BUNDLES:
        patch(name, None)
    shapes.Piece.lathe = thing(shapes.Piece.lathe, of_lathe)
    fit.Raw.tube = thing(fit.Raw.tube, None)  # it draws with lathe, which tells
    shapes.Piece.pipe = thing(shapes.Piece.pipe, of_pipe)
    return room


def main(name):
    room = watch(importlib.import_module(name))
    room.draw()
    put, back = shapes.TO_BLENDER, shapes.TO_BLENDER.inverted()
    verts, tris, own = [], [], []
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        base, m, me = len(verts), ob.matrix_world, ob.data
        verts += [m @ v.co for v in me.vertices]
        clear = [x.name == "mark" for x in me.materials]
        mine = me.attributes.get("own")
        for f in me.polygons:
            if not clear[f.material_index]:
                tris.append([base + i for i in f.vertices])
                own.append(mine.data[f.index].value if mine else 0)
    tree = BVHTree.FromPolygons(verts, tris)
    eyes = [Vector(e) for e in [*room.eyes(), *(room.looks() if hasattr(room, "looks") else ())]]
    moved = {who: Matrix.Translation(back @ bpy.data.meshes[who].vertices[0].co - co) for who, co in FIRST.items()}
    ends = [(who, put @ q @ spot, (put @ q).to_3x3() @ way, r, mat, k, q @ spot, [put @ q @ c for c in rod], asked)
            for who, spot, way, r, mat, k, rod, asked in ENDS for q in ((t if isinstance(t, Matrix) else shapes.at(*t)) @ moved[who] for t in room.STANDS.get(who, [Matrix()]))]
    beside = {}
    for e in ends:
        beside.setdefault(tuple(int(v // 0.5) for v in e[1]), []).append(e)
    loose = {}
    for who, c, way, r, mat, k, spot, rod, asked in ends:
        cell = tuple(int(v // 0.5) for v in c)
        too = {k}
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    too |= {e[5] for e in beside.get((cell[0] + x, cell[1] + y, cell[2] + z), ()) if e[2].dot(way) > 0.8 and (e[1] - c).length < 0.08 + r + e[3] and abs((e[1] - c).dot(way)) < NEAR}
        side = way.orthogonal().normalized()
        rim = [c] + [c + (Matrix.Rotation(t * 0.7854, 3, way) @ side) * r for t in range(8)]
        if any(own[i] not in too for q in rim for _, _, i, _ in tree.find_nearest_range(q, NEAR)):
            continue
        if any(own[i] != k for q in rod for _, _, i, _ in tree.find_nearest_range(q, r + NEAR)):
            continue
        sees = 0
        for e in eyes:
            if (e - c).length < FAR:
                for q in rim:
                    q = q + way * 0.002
                    if tree.ray_cast(q + (e - q).normalized() * 0.002, (e - q).normalized(), (e - q).length)[0] is None:
                        sees += 1
                        break
        if sees:
            loose.setdefault(asked, []).append((who, spot, r, mat, sees))
    print(f"LOOSE {sum(len(v) for v in loose.values())} of {len(ends)} ends", flush=True)
    for asked, all_ in sorted(loose.items()):
        print(f"{len(all_)} from {asked}")
        for who, spot, r, mat, sees in sorted(all_, key=lambda e: -e[4])[:4]:
            print(f"    {who} {mat} r {r:.3f} at ({spot.x:.2f}, {spot.y:.2f}, {spot.z:.2f}), seen from {sees} places", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
