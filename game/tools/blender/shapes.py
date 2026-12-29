"""Shapes for modelling the ship in Blender by script.

Everything is written in the game's own axes: metres, x right, y up, z toward the viewer.
A Piece gathers many shapes into one mesh, one surface to each material. Edges are rounded
to suit the size of the part, and every point of the finished mesh carries three numbers in
its colour for the paint shader: red, how open it is to the room (dirt gathers where it is
not); green, how far it sticks out as an edge (paint rubs off there); blue, a number of its
own for each separate part, so no two are quite the same shade.
"""
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# Set by start(): how soft edges are, how fine big faces are cut so shade can vary across
# them, and how far away a neighbour still shades a surface. Metres.
SOFT, GRID, NEAR = 0.022, 0.16, 0.35
# However fine GRID is, no piece is cut into more than so many along its length. A whole room in one piece wants more.
MOST = 16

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
    def __init__(self, name, coat=None):
        """`coat`: what this one machine is painted with, where the set it belongs to says something else: {"hull": "coat_olive"}."""
        self.name, self.bm, self.mats, self.coat = name, bmesh.new(), [], coat or {}
        self.inward = []  # open sheets, and the point each has to face
        self.ends, self.pipes = [], 0  # where every pipe stops, for `loose_ends`; its own faces carry its number
        self.whose = self.bm.faces.layers.int.new("whose")

    def ended(self, first, *ends):
        """The faces from `first` on are one pipe, that stops at each of `ends`: (where, the way it was going, how fat)."""
        self.pipes += 1
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[first:]:
            f[self.whose] = self.pipes
        self.ends += [(self.pipes, Vector(c), Vector(way).normalized(), r) for c, way, r in ends]

    def say_loose(self):
        """LOOSE_ENDS=<file>: a line for every pipe of this piece that ends in nothing, for dev/loose_ends.gd to look for what else stands there."""
        if "LOOSE_ENDS" in os.environ:
            with open(os.environ["LOOSE_ENDS"], "a", encoding="utf8") as f:
                f.writelines(json.dumps([self.name, *(round(v, 4) for v in (*c, *way, r))]) + "\n" for c, way, r in self.loose_ends())

    def loose_ends(self, near=0.03):
        """Every place where a pipe stops and touches nothing else of the piece within `near`, nor is buried in it."""
        if not self.ends:
            return []
        self.bm.faces.ensure_lookup_table()
        faces, tree, out = self.bm.faces, BVHTree.FromBMesh(self.bm), []
        shut = {who for who, c, _, _ in self.ends if sum(1 for w, q, _, _ in self.ends if w == who and (q - c).length < 0.01) > 1}  # a coil, a link
        for who, c, way, r in self.ends:
            if who in shut:
                continue
            side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
            rim = [c] + [c + (side * math.cos(k * math.tau / 8) + way.cross(side) * math.sin(k * math.tau / 8)) * r for k in range(8)]
            if any(faces[i][self.whose] != who for q in rim for _, _, i, _ in tree.find_nearest_range(q, near)):
                continue
            _, normal, i, _ = tree.ray_cast(c + way * 0.001, way)
            if i is not None and normal.dot(way) > 0 and faces[i][self.whose] != who:
                continue  # inside of something shut
            out.append((c, way, r))
        return out

    def _slot(self, mat):
        mat = self.coat.get(mat, mat)
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _finish(self, faces, mat, bevel, edge, segments=1, smooth=False, sharp=35.0):
        slot = self._slot(mat)
        for f in faces:
            f.material_index, f.smooth = slot, True
        if bevel <= 0:
            return
        edges = [e for e in {e for f in faces for e in f.edges}
                 if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]
        if edges:
            self._round(edges, bevel, slot if edge == "edge" else self._slot(edge))

    def _round(self, edges, r, slot):
        out = bmesh.ops.bevel(self.bm, geom=edges, offset=r, segments=3 if r >= 0.009 else (2 if r >= 0.004 else 1),
                              affect="EDGES", profile=0.5, clamp_overlap=True, material=slot)
        for f in out["faces"]:
            f.smooth = True

    def box(self, mat, where, size, bevel=0.015, edge="edge"):
        x, y, z = (s / 2 for s in size)
        v = [self.bm.verts.new(where @ Vector((sx * x, sy * y, sz * z)))
             for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [self.bm.faces.new([v[i] for i in q]) for q in
                 ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        r = min(max(bevel, min(min(size) * 0.24, SOFT)), min(size) * 0.45) if bevel > 0 else 0
        self._finish(faces, mat, r, edge)

    def lathe(self, mat, where, profile, sides=32, bevel=0.0, edge="edge", sharp=25.0):
        """Turn a line of (radius, height) about y. Close it by starting and ending at radius 0."""
        if sides >= 12:
            sides = max(int(sides * 1.4), 40 if max(r for r, _ in profile) > 0.2 else 0)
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
                self._round(edges, bevel * 1.35, self._slot(mat) if edge == "edge" else self._slot(edge))

    def cyl(self, mat, where, r, h, sides=24, bevel=0.012, edge="edge"):
        self.lathe(mat, where, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], sides, bevel, edge)

    def tube(self, mat, a, b, r, sides=12):
        w = aim(a, b)
        h, first = (Vector(b) - Vector(a)).length, len(self.bm.faces)
        self.lathe(mat, w, [(r, -h / 2), (r, h / 2)], sides)
        way = Vector(b) - Vector(a)
        self.ended(first, (a, -way, r), (b, way, r))

    def pipe(self, mat, points, r, bend=None, sides=14):
        """A pipe through points, with real bends at the corners: each a part of a circle, `bend` from its corner to where it runs straight again."""
        p, first = [Vector(q) for q in points], len(self.bm.faces)
        bend = r * 2.5 if bend is None else bend
        line = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            d = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
            s, e = b + (a - b).normalized() * d, b + (c - b).normalized() * d
            u, v = (s - b).normalized(), (e - b).normalized()
            half = u.angle(v, math.pi) / 2
            if d < 1e-6 or half < 0.02 or half > math.pi / 2 - 0.002:  # it hardly turns, or turns right back
                line += [s, e]
                continue
            hub, n = b + (u + v).normalized() * d / math.cos(half), max(2, round((math.pi - 2 * half) / math.radians(18 if r < 0.05 else 11.25)))
            axis = (s - hub).cross(e - hub).normalized()
            line += [hub + Matrix.Rotation((math.pi - 2 * half) * k / n, 3, axis) @ (s - hub) for k in range(n + 1)]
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
        self.ended(first, (p[0], p[0] - p[1], r), (p[-1], p[-1] - p[-2], r))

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
        self._finish(made, mat, min(max(bevel, min(depth * 0.24, SOFT)), depth * 0.45) if bevel > 0 else 0, edge, sharp=40.0)

    def bolts(self, mat, places, r=0.03, h=0.025):
        """Six-sided bolt heads at the given places, standing along each one's y."""
        for w in places:
            self.lathe(mat, w, [(r, 0), (r, h * 0.8), (r * 0.8, h), (0, h)], 6)

    def _cut_fine(self):
        """Cut faces much bigger than GRID, so that shade has somewhere to change."""
        spans = [[q.co[a] for q in self.bm.verts] for a in range(3)]
        grid = max(GRID, max(max(v) - min(v) for v in spans) / MOST)
        for axis, v in enumerate(spans):
            low, n = min(v), int((max(v) - min(v)) / grid)
            for k in range(1, n + 1):
                c = low + k * (max(v) - low) / (n + 1)
                faces = [f for f in self.bm.faces if min(q.co[axis] for q in f.verts) < c - grid * 0.3 and max(q.co[axis] for q in f.verts) > c + grid * 0.3]
                if not faces:
                    continue
                point, up = Vector((0, 0, 0)), Vector((0, 0, 0))
                point[axis], up[axis] = c, 1
                geom = faces + list({e for f in faces for e in f.edges}) + list({q for f in faces for q in f.verts})
                bmesh.ops.bisect_plane(self.bm, geom=geom, dist=1e-5, plane_co=point, plane_no=up)

    def _hem(self):
        """Wear is kept at the corners of faces and shaded between them, so a broad face with
        corners only at its rim would look worn right across. Give such a face a narrow border."""
        self.bm.normal_update()
        rim = {v for v in self.bm.verts if any(len(e.link_faces) == 2 and e.calc_face_angle_signed(0) > math.radians(12) for e in v.link_edges)}
        for f in [f for f in self.bm.faces if all(v in rim for v in f.verts)]:
            across = 2 * f.calc_area() / max(e.calc_length() for e in f.edges) / (1 if len(f.verts) == 3 else 2)
            if across > 0.16:
                bmesh.ops.inset_individual(self.bm, faces=[f], thickness=min(0.04, across * 0.2), use_even_offset=True)

    def _measure(self):
        """Openness, edge and part number for every point: see the top of this file."""
        bm = self.bm
        bm.verts.ensure_lookup_table()
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm)
        n = 18
        ways = []
        for k in range(n):  # spread over the half sphere, thicker toward straight up
            r, a = math.sqrt((k + 0.5) / n), k * 2.399963
            ways.append(Vector((r * math.cos(a), r * math.sin(a), math.sqrt(max(0.0, 1 - r * r)))))
        part, seen = [0.0] * len(bm.verts), [False] * len(bm.verts)
        count = 0
        for v in bm.verts:
            if seen[v.index]:
                continue
            count += 1
            number, todo = (count * 0.618034) % 1.0, [v]
            seen[v.index] = True
            while todo:
                q = todo.pop()
                part[q.index] = number
                for e in q.link_edges:
                    o = e.other_vert(q)
                    if not seen[o.index]:
                        seen[o.index] = True
                        todo.append(o)
        paint = bm.verts.layers.float_color.new("Color")
        for v in bm.verts:
            up = v.normal if v.normal.length > 0.5 else Vector((0, 1, 0))
            turn = up.to_track_quat("Z", "Y")
            start_at, shut = v.co + up * NEAR * 0.02, 0.0
            for w in ways:
                hit = tree.ray_cast(start_at, turn @ w, NEAR)
                if hit[0] is not None:
                    shut += 1.0 - hit[3] / NEAR * 0.6
            bend = 0.0
            for e in v.link_edges:
                if len(e.link_faces) == 2:
                    bend = max(bend, math.degrees(e.calc_face_angle_signed(0)))
            v[paint] = (1.0 - shut / n, min(1.0, max(0.0, (bend - 10.0) / 14.0)), part[v.index], 1.0)

    def done(self, scene_collection=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self._cut_fine()
        self._hem()
        self._measure()
        for e in self.bm.edges:
            e.smooth = e.calc_face_angle(0) < math.radians(50) if len(e.link_faces) == 2 else True
        for f, to in self.inward:
            if f.normal.dot(to - f.calc_center_median()) < 0:
                f.normal_flip()
        self.say_loose()
        self.bm.faces.layers.int.remove(self.whose)
        self.bm.transform(TO_BLENDER)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        me.color_attributes.active_color = me.color_attributes["Color"]
        self.bm.free()
        for m in self.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        ob = bpy.data.objects.new(self.name, me)
        (scene_collection or bpy.context.scene.collection).objects.link(ob)
        mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        mod.keep_sharp, mod.weight = True, 60
        return ob


def start(soft=0.022, grid=0.16, near=0.35):
    global SOFT, GRID, NEAR
    SOFT, GRID, NEAR = soft, grid, near
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(path, marks=False):
    """`marks`: some piece has a label on it, and says where on the sheet that is."""
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_texcoords=marks,
                              export_materials="EXPORT", export_vertex_color="NAME", export_vertex_color_name="Color",
                              export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, export_yup=True, export_animations=False)
    tris = sum(len(p.vertices) - 2 for m in bpy.data.meshes for p in m.polygons)
    print(f"wrote {path}: {len(bpy.data.objects)} pieces, {tris} triangles before modifiers")
