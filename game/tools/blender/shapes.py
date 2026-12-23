"""Shapes for modelling the ship in Blender by script.

Everything is written in the game's own axes: metres, x right, y up, z toward the viewer.
A Piece gathers many shapes into one mesh, one surface to each material. Each edge is
bevelled, and the bevel gets the material "edge", so paint wears where hands and boots
would wear it.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def at(x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    """A place and a turn, degrees: yaw about y, pitch about x, roll about z."""
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Y")
            @ Matrix.Rotation(math.radians(pitch), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Z"))


def aim(a, b):
    """At the middle of a and b, with y along the line between them."""
    a, b = Vector(a), Vector(b)
    turn = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    return Matrix.Translation((a + b) / 2) @ turn


class Piece:
    def __init__(self, name):
        self.name, self.bm, self.mats = name, bmesh.new(), []
        self.inward = []  # open sheets, and the point each has to face

    def _slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _finish(self, faces, mat, bevel, edge, segments=1, smooth=False, sharp=35.0):
        slot = self._slot(mat)
        for f in faces:
            f.material_index, f.smooth = slot, smooth
        if bevel <= 0:
            return
        edges = [e for e in {e for f in faces for e in f.edges}
                 if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]
        if edges:
            out = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=segments, affect="EDGES",
                                  profile=0.5, clamp_overlap=True, material=self._slot(edge))
            for f in out["faces"]:
                f.smooth = segments > 1

    def box(self, mat, where, size, bevel=0.015, edge="edge"):
        x, y, z = (s / 2 for s in size)
        v = [self.bm.verts.new(where @ Vector((sx * x, sy * y, sz * z)))
             for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [self.bm.faces.new([v[i] for i in q]) for q in
                 ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        self._finish(faces, mat, min(bevel, min(size) * 0.4), edge)

    def lathe(self, mat, where, profile, sides=32, bevel=0.0, edge="edge", sharp=25.0):
        """Turn a line of (radius, height) about y. Close it by starting and ending at radius 0."""
        rings = []
        for r, h in profile:
            if r <= 1e-6:
                rings.append([self.bm.verts.new(where @ Vector((0, h, 0)))])
            else:
                rings.append([self.bm.verts.new(where @ Vector((r * math.cos(t * math.tau / sides), h,
                                                               r * math.sin(t * math.tau / sides)))) for t in range(sides)])
        faces = []
        for a, b in zip(rings, rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            for t in range(sides):
                u = (t + 1) % sides
                q = [a[0], b[t], b[u]] if len(a) == 1 else ([a[t], b[0], a[u]] if len(b) == 1 else [a[t], b[t], b[u], a[u]])
                faces.append(self.bm.faces.new(q))
        self._finish(faces, mat, 0, edge, smooth=True)
        if bevel > 0:
            edges = [e for e in {e for f in faces for e in f.edges}
                     if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]
            if edges:
                out = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5,
                                      clamp_overlap=True, material=self._slot(edge))
                for f in out["faces"]:
                    f.smooth = True

    def cyl(self, mat, where, r, h, sides=24, bevel=0.012, edge="edge"):
        self.lathe(mat, where, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], sides, bevel, edge)

    def tube(self, mat, a, b, r, sides=12):
        w = aim(a, b)
        h = (Vector(b) - Vector(a)).length
        self.lathe(mat, w, [(r, -h / 2), (r, h / 2)], sides)

    def pipe(self, mat, points, r, bend=None, sides=14):
        """A pipe through points, with real bends at the corners."""
        p = [Vector(q) for q in points]
        bend = r * 2.5 if bend is None else bend
        line = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            d = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
            s, e = b + (a - b).normalized() * d, b + (c - b).normalized() * d
            line += [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        line.append(p[-1])
        prev, side, slot = None, None, self._slot(mat)
        for k, q in enumerate(line):
            way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            if side is None:
                side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
            side = (side - way * side.dot(way)).normalized()
            up = way.cross(side)
            ring = [self.bm.verts.new(q + (side * math.cos(t * math.tau / sides) + up * math.sin(t * math.tau / sides)) * r)
                    for t in range(sides)]
            if prev:
                for t in range(sides):
                    f = self.bm.faces.new([prev[t], prev[(t + 1) % sides], ring[(t + 1) % sides], ring[t]])
                    f.material_index, f.smooth = slot, True
            prev = ring

    def slab(self, mat, where, outline, depth, bevel=0.015, holes=(), edge="edge"):
        """A flat shape in x and y, `depth` thick along z, with round holes (x, y, r) cut through."""
        tmp = bmesh.new()
        vs = [tmp.verts.new((x, y, 0)) for x, y in outline]
        loops = [tmp.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        for hx, hy, r in holes:
            n = max(12, int(r * 24))
            ring = [tmp.verts.new((hx + r * math.cos(t * math.tau / n), hy + r * math.sin(t * math.tau / n), 0)) for t in range(n)]
            loops += [tmp.edges.new((ring[i], ring[(i + 1) % n])) for i in range(n)]
        bmesh.ops.triangle_fill(tmp, use_beauty=True, use_dissolve=True, edges=loops, normal=(0, 0, 1))
        half = Vector((0, 0, depth / 2))
        front, back, made = {}, {}, []
        for v in tmp.verts:
            front[v], back[v] = self.bm.verts.new(where @ (v.co + half)), self.bm.verts.new(where @ (v.co - half))
        for f in tmp.faces:
            up = f.normal.z > 0
            made.append(self.bm.faces.new([front[v] for v in (f.verts if up else reversed(f.verts))]))
            made.append(self.bm.faces.new([back[v] for v in (reversed(f.verts) if up else f.verts)]))
        for e in loops:
            if not e.is_valid or not e.link_faces:
                continue
            f = e.link_faces[0]
            for l in f.loops:
                if l.edge == e:
                    a, b = l.vert, l.link_loop_next.vert
                    q = [front[a], back[a], back[b], front[b]]
                    made.append(self.bm.faces.new(q if f.normal.z > 0 else list(reversed(q))))
        tmp.free()
        self._finish(made, mat, bevel, edge, sharp=40.0)

    def bolts(self, mat, places, r=0.03, h=0.025):
        """Six-sided bolt heads at the given places, standing along each one's y."""
        for w in places:
            self.lathe(mat, w, [(r, 0), (r, h * 0.8), (r * 0.8, h), (0, h)], 6)

    def done(self, scene_collection=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        for f, to in self.inward:
            if f.normal.dot(to - f.calc_center_median()) < 0:
                f.normal_flip()
        self.bm.transform(TO_BLENDER)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        ob = bpy.data.objects.new(self.name, me)
        (scene_collection or bpy.context.scene.collection).objects.link(ob)
        mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        mod.keep_sharp, mod.weight = True, 60
        return ob


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_texcoords=False,
                              export_materials="EXPORT", export_yup=True, export_animations=False)
    tris = sum(len(p.vertices) - 2 for m in bpy.data.meshes for p in m.polygons)
    print(f"wrote {path}: {len(bpy.data.objects)} pieces, {tris} triangles before modifiers")
