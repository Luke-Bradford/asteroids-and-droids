class_name Batch
extends RefCounted
## Collects many small parts into one mesh per material, so a detailed room stays cheap
## to draw. Every part has bevelled edges, tinted lighter than its faces: worn paint.

class Buffer:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var i := PackedInt32Array()

static var _faces: Array[PackedInt32Array] = []
static var _normals := PackedVector3Array()

var _buffers: Dictionary[Material, Buffer] = {}


func _buffer(mat: Material) -> Buffer:
	if not _buffers.has(mat):
		_buffers[mat] = Buffer.new()
	return _buffers[mat]


## A flat four-sided face. Corners run anticlockwise seen from the front.
func quad(mat: Material, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	var buf := _buffer(mat)
	var base := buf.v.size()
	var normal := (b - a).cross(c - a).normalized()
	buf.v.append_array([a, b, c, d])
	buf.n.append_array([normal, normal, normal, normal])
	buf.c.append_array([col, col, col, col])
	buf.i.append_array([base, base + 2, base + 1, base, base + 3, base + 2])


func tri(mat: Material, a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	var buf := _buffer(mat)
	var base := buf.v.size()
	var normal := (b - a).cross(c - a).normalized()
	buf.v.append_array([a, b, c])
	buf.n.append_array([normal, normal, normal])
	buf.c.append_array([col, col, col])
	buf.i.append_array([base, base + 2, base + 1])


## A box with bevelled edges, centred on the transform.
func box(mat: Material, xf: Transform3D, size: Vector3, col: Color, bevel := 0.008, wear := 0.35) -> void:
	if _faces.is_empty():
		_make_template()
	var half := size * 0.5
	var b := minf(bevel, minf(half.x, minf(half.y, half.z)) * 0.8)
	var inner := half - Vector3(b, b, b)
	var points := PackedVector3Array()
	points.resize(24)
	for corner in 8:
		var s := Vector3(1 if corner & 1 else -1, 1 if corner & 2 else -1, 1 if corner & 4 else -1)
		points[corner * 3] = xf * Vector3(s.x * half.x, s.y * inner.y, s.z * inner.z)
		points[corner * 3 + 1] = xf * Vector3(s.x * inner.x, s.y * half.y, s.z * inner.z)
		points[corner * 3 + 2] = xf * Vector3(s.x * inner.x, s.y * inner.y, s.z * half.z)
	var buf := _buffer(mat)
	var edge := col.lerp(Color(0.8, 0.78, 0.74), wear)
	for f in _faces.size():
		var face := _faces[f]
		var normal := (xf.basis * _normals[f]).normalized()
		var tint := col if f < 6 else edge
		var base := buf.v.size()
		for p in face:
			buf.v.append(points[p])
			buf.n.append(normal)
			buf.c.append(tint)
		buf.i.append_array([base, base + 2, base + 1])
		if face.size() == 4:
			buf.i.append_array([base, base + 3, base + 2])


## A cylinder along the transform's Y axis, centred, with bevelled rims.
func cyl(mat: Material, xf: Transform3D, radius: float, height: float, col: Color, sides := 14, bevel := 0.004, top_radius := -1.0) -> void:
	var r1 := radius if top_radius < 0.0 else top_radius
	var h := height * 0.5
	var b := minf(bevel, minf(h, minf(radius, r1)) * 0.8)
	var rings := [[-h, radius - b], [-h + b, radius], [h - b, r1], [h, r1 - b]]
	var edge := col.lerp(Color(0.8, 0.78, 0.74), 0.35)
	var buf := _buffer(mat)
	for k in 3:
		var y0: float = rings[k][0]; var r_low: float = rings[k][1]
		var y1: float = rings[k + 1][0]; var r_high: float = rings[k + 1][1]
		var base := buf.v.size()
		var tint := col if k == 1 else edge
		var slope := (r_low - r_high) / maxf(y1 - y0, 0.0001)
		for s in sides + 1:
			var angle := TAU * s / sides
			var out := Vector3(cos(angle), 0, sin(angle))
			var normal := (xf.basis * (out + Vector3(0, slope, 0))).normalized()
			buf.v.append(xf * (out * r_low + Vector3(0, y0, 0)))
			buf.v.append(xf * (out * r_high + Vector3(0, y1, 0)))
			buf.n.append(normal); buf.n.append(normal)
			buf.c.append(tint); buf.c.append(tint)
		for s in sides:
			var q := base + s * 2
			buf.i.append_array([q, q + 2, q + 1, q + 1, q + 2, q + 3])
	for top: bool in [false, true]:
		var y := h if top else -h
		var r := (r1 if top else radius) - b
		var normal := (xf.basis * Vector3(0, 1 if top else -1, 0)).normalized()
		var base := buf.v.size()
		buf.v.append(xf * Vector3(0, y, 0)); buf.n.append(normal); buf.c.append(col)
		for s in sides + 1:
			var angle := TAU * s / sides
			buf.v.append(xf * Vector3(cos(angle) * r, y, sin(angle) * r)); buf.n.append(normal); buf.c.append(col)
		for s in sides:
			if top:
				buf.i.append_array([base, base + s + 1, base + s + 2])
			else:
				buf.i.append_array([base, base + s + 2, base + s + 1])


## A shape turned on a lathe about the transform's Y axis, from (radius, height) points
## listed bottom to top.
func lathe(mat: Material, xf: Transform3D, points: PackedVector2Array, col: Color, sides := 20) -> void:
	var buf := _buffer(mat)
	for k in points.size() - 1:
		var a := points[k]; var b := points[k + 1]; var base := buf.v.size(); var lean := Vector2(b.y - a.y, a.x - b.x).normalized()
		for s in sides + 1:
			var out := Vector3(cos(TAU * s / sides), 0, sin(TAU * s / sides)); var normal := (xf.basis * (out * lean.x + Vector3(0, lean.y, 0))).normalized()
			buf.v.append(xf * (out * a.x + Vector3(0, a.y, 0))); buf.v.append(xf * (out * b.x + Vector3(0, b.y, 0))); buf.n.append(normal); buf.n.append(normal); buf.c.append(col); buf.c.append(col)
		for s in sides: var q := base + s * 2; buf.i.append_array([q, q + 2, q + 1, q + 1, q + 2, q + 3])


## A pipe or cable through a list of points, with rounded corners.
func pipe(mat: Material, points: PackedVector3Array, radius: float, col: Color, sides := 10, bend := -1.0) -> void:
	var path := _round_corners(points, bend if bend >= 0.0 else radius * 2.5)
	if path.size() < 2:
		return
	var buf := _buffer(mat)
	var forward := (path[1] - path[0]).normalized()
	var up := Vector3.UP if absf(forward.y) < 0.9 else Vector3.RIGHT
	var side := forward.cross(up).normalized()
	var base := buf.v.size()
	for p in path.size():
		var dir := (path[mini(p + 1, path.size() - 1)] - path[maxi(p - 1, 0)]).normalized()
		side = (side - dir * side.dot(dir)).normalized()
		var other := dir.cross(side)
		for s in sides + 1:
			var angle := TAU * s / sides
			var normal := side * cos(angle) + other * sin(angle)
			buf.v.append(path[p] + normal * radius)
			buf.n.append(normal)
			buf.c.append(col)
	for p in path.size() - 1:
		for s in sides:
			var q := base + p * (sides + 1) + s
			var r := q + sides + 1
			buf.i.append_array([q, r, q + 1, r, r + 1, q + 1])


## Two bolted collars, for where a pipe meets a wall or another pipe.
func flange(mat: Material, at: Vector3, along: Vector3, radius: float, col: Color) -> void:
	cyl(mat, Kit.aim_y(at, along), radius * 1.45, radius * 0.5, col, 12, radius * 0.08)


## A solid with a constant cross-section, running from z0 to z1 of the transform.
func extrude(mat: Material, xf: Transform3D, profile: PackedVector2Array, z0: float, z1: float, col: Color) -> void:
	var outline := profile
	if Geometry2D.is_polygon_clockwise(outline):
		outline = profile.duplicate(); outline.reverse()
	var count := outline.size()
	for k in count:
		var p := outline[k]; var q := outline[(k + 1) % count]
		quad(mat, xf * Vector3(p.x, p.y, z1), xf * Vector3(p.x, p.y, z0), xf * Vector3(q.x, q.y, z0), xf * Vector3(q.x, q.y, z1), col)
	var ids := Geometry2D.triangulate_polygon(outline)
	for t in range(0, ids.size(), 3):
		var a := outline[ids[t]]; var b := outline[ids[t + 1]]; var c := outline[ids[t + 2]]
		if (b - a).cross(c - a) < 0.0:
			var swap := b; b = c; c = swap
		tri(mat, xf * Vector3(a.x, a.y, z1), xf * Vector3(b.x, b.y, z1), xf * Vector3(c.x, c.y, z1), col)
		tri(mat, xf * Vector3(a.x, a.y, z0), xf * Vector3(c.x, c.y, z0), xf * Vector3(b.x, b.y, z0), col)


## Turn everything collected into one node.
func build(name: String, shadows := true) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	for mat: Material in _buffers:
		var buf := _buffers[mat]
		if buf.i.is_empty():
			continue
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = buf.v
		arrays[Mesh.ARRAY_NORMAL] = buf.n
		arrays[Mesh.ARRAY_COLOR] = buf.c
		arrays[Mesh.ARRAY_INDEX] = buf.i
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
	var node := MeshInstance3D.new()
	node.name = name
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


static func _round_corners(points: PackedVector3Array, bend: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	for k in points.size():
		if k == 0 or k == points.size() - 1:
			out.append(points[k])
			continue
		var before := points[k - 1] - points[k]
		var after := points[k + 1] - points[k]
		var reach := minf(bend, minf(before.length(), after.length()) * 0.49)
		var from := points[k] + before.normalized() * reach
		var to := points[k] + after.normalized() * reach
		for step in 6:
			var t := step / 5.0
			out.append(from.lerp(points[k], t).lerp(points[k].lerp(to, t), t))
	return out


## The 26 faces of a bevelled box as indices into its 24 points, wound to face outward.
static func _make_template() -> void:
	var sign_of := func(corner: int, axis: int) -> int: return 1 if corner & (1 << axis) else -1
	var faces: Array[PackedInt32Array] = []
	var normals := PackedVector3Array()
	for axis in 3:
		for side: int in [-1, 1]:
			var u := (axis + 1) % 3; var w := (axis + 2) % 3
			var face := PackedInt32Array()
			for pair: Vector2i in [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(1, 1), Vector2i(-1, 1)]:
				for corner in 8:
					if sign_of.call(corner, axis) == side and sign_of.call(corner, u) == pair.x and sign_of.call(corner, w) == pair.y:
						face.append(corner * 3 + axis)
			if side < 0: face.reverse()
			var n := Vector3.ZERO; n[axis] = side
			faces.append(face); normals.append(n)
	var at := func(p: int) -> Vector3:
		var corner := p / 3; var axis := p % 3
		var s := Vector3(sign_of.call(corner, 0), sign_of.call(corner, 1), sign_of.call(corner, 2))
		var r := s * 0.8; r[axis] = s[axis]
		return r
	for axis in 3:
		var u := (axis + 1) % 3; var w := (axis + 2) % 3
		for su: int in [-1, 1]:
			for sw: int in [-1, 1]:
				var low := -1; var high := -1
				for corner in 8:
					if sign_of.call(corner, u) == su and sign_of.call(corner, w) == sw:
						if sign_of.call(corner, axis) < 0: low = corner
						else: high = corner
				var face := PackedInt32Array([low * 3 + u, high * 3 + u, high * 3 + w, low * 3 + w])
				var n := Vector3.ZERO; n[u] = su; n[w] = sw
				var a: Vector3 = at.call(face[0]); var b: Vector3 = at.call(face[1]); var c: Vector3 = at.call(face[2])
				if (b - a).cross(c - a).dot(n) < 0.0: face.reverse()
				faces.append(face); normals.append(n.normalized())
	for corner in 8:
		var face := PackedInt32Array([corner * 3, corner * 3 + 1, corner * 3 + 2])
		var n := Vector3(sign_of.call(corner, 0), sign_of.call(corner, 1), sign_of.call(corner, 2))
		var a: Vector3 = at.call(face[0]); var b: Vector3 = at.call(face[1]); var c: Vector3 = at.call(face[2])
		if (b - a).cross(c - a).dot(n) < 0.0: face.reverse()
		faces.append(face); normals.append(n.normalized())
	_faces = faces
	_normals = normals
