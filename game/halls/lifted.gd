class_name Lifted
## One thing out of a piece that was drawn with everything that lay about in it, so that it can be taken in the hand. Its skin stays on the page it
## was baked on. In a box round it, the biggest lump of its paints is the thing; of the rest, what sits in the room that lump takes up belongs to it.

const WELDS := 2000.0
const NEAR := 0.03


## A door cut out of a wall: all of the wall that lies in a box, and the wall with a hole there. What crosses the box's sides is cut in two. Only
## what lies wholly within the wall's own thickness, which is along `thin`, is the wall's. The door's origin is `foot`.
static func door(from: ArrayMesh, room: AABB, foot: Vector3, thin := Vector3.AXIS_X) -> Array[ArrayMesh]:
	var rest := ArrayMesh.new(); var leaf := ArrayMesh.new(); var sides: Array[Plane] = []
	for n in 3: if n != thin: var out := Vector3.ZERO; out[n] = 1.0; sides.append(Plane(out, room.end[n])); sides.append(Plane(-out, -room.position[n]))
	for k in from.get_surface_count():
		var a := from.surface_get_arrays(k); var at: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var stays := PackedInt32Array(); var goes := PackedInt32Array()
		for i in range(0, at.size(), 3):
			var t := PackedInt32Array([at[i], at[i + 1], at[i + 2]]); var b := AABB(a[Mesh.ARRAY_VERTEX][t[0]], Vector3.ZERO).expand(a[Mesh.ARRAY_VERTEX][t[1]]).expand(a[Mesh.ARRAY_VERTEX][t[2]])
			if b.position[thin] < room.position[thin] or b.end[thin] > room.end[thin] or not room.intersects(b.grow(0.0001)): stays.append_array(t); continue
			var left := t
			for s in sides:
				var inside := PackedInt32Array()
				for j in range(0, left.size(), 3): _halve(a, left[j], left[j + 1], left[j + 2], s, inside, stays)
				left = inside; if left.is_empty(): break
			goes.append_array(left)
		if not stays.is_empty(): _add(rest, a, stays, Vector3.ZERO, from.surface_get_material(k))
		if not goes.is_empty(): _add(leaf, a, goes, foot, from.surface_get_material(k))
	return [rest, leaf]


## One corner on one side of the plane and two on the other make three triangles. `under` has what is behind it.
static func _halve(a: Array, i: int, j: int, k: int, by: Plane, under: PackedInt32Array, over: PackedInt32Array) -> void:
	var t := [i, j, k]; var d: Array[float] = []; for q: int in t: d.append(by.distance_to(a[Mesh.ARRAY_VERTEX][q]))
	if d[0] <= 0.0 and d[1] <= 0.0 and d[2] <= 0.0: under.append_array(t); return
	if d[0] >= 0.0 and d[1] >= 0.0 and d[2] >= 0.0: over.append_array(t); return
	var one := 0 if (d[1] > 0.0) == (d[2] > 0.0) else 1 if (d[0] > 0.0) == (d[2] > 0.0) else 2; var b := (one + 1) % 3; var c := (one + 2) % 3
	var e := MillShards._between(a, t[one], t[b], d[one] / (d[one] - d[b])); var f := MillShards._between(a, t[one], t[c], d[one] / (d[one] - d[c]))
	(over if d[one] > 0.0 else under).append_array([t[one], e, f]); (under if d[one] > 0.0 else over).append_array([e, t[b], t[c], e, t[c], f])


## A room with what stood about in it carried out: every lump of one paint that lies wholly within `room`, and all there is of the paints in `all`.
static func cleared(from: ArrayMesh, room: AABB, all: Array[String]) -> ArrayMesh:
	var rest := ArrayMesh.new()
	for k in from.get_surface_count():
		if from.surface_get_material(k).resource_name in all: continue
		var a := from.surface_get_arrays(k); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var at: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var head := {}; var key: Array[Vector3i] = []
		for p in v: var c := Vector3i((p * WELDS).round()); key.append(c); head[c] = c
		var find := func(c: Vector3i) -> Vector3i:
			while head[c] != c: head[c] = head[head[c]]; c = head[c]
			return c
		for i in range(0, at.size(), 3): for q in [1, 2]: head[find.call(key[at[i + q]])] = find.call(key[at[i]])
		var out := {}
		for c: Vector3i in head: if not room.has_point(Vector3(c) / WELDS): out[find.call(c)] = true
		var stays := PackedInt32Array(); for i in range(0, at.size(), 3): if out.has(find.call(key[at[i]])): stays.append_array([at[i], at[i + 1], at[i + 2]])
		if not stays.is_empty(): _add(rest, a, stays, Vector3.ZERO, from.surface_get_material(k))
	return rest


## The piece without it, and it by itself, with its origin under its middle. `near`: how far outside the lump the rest of it may sit.
static func out_of(from: ArrayMesh, where: AABB, paints: Array[String], near := NEAR) -> Array[ArrayMesh]:
	var head := {}; var all := []; var some := []
	var find := func(v: Vector3i) -> Vector3i:
		while head[v] != v: head[v] = head[head[v]]; v = head[v]
		return v
	for k in from.get_surface_count():
		var a := from.surface_get_arrays(k); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var at: PackedInt32Array = a[Mesh.ARRAY_INDEX]; all.append(a); var inside := PackedInt32Array()
		for i in range(0, at.size() if from.surface_get_material(k).resource_name in paints else 0, 3):
			if not (where.has_point(v[at[i]]) and where.has_point(v[at[i + 1]]) and where.has_point(v[at[i + 2]])): continue
			inside.append(i); var first := Vector3i((v[at[i]] * WELDS).round())
			for q in 3:
				var c := Vector3i((v[at[i + q]] * WELDS).round())
				if not head.has(c): head[c] = c
				head[find.call(c)] = find.call(first)
		some.append(inside)
	var rooms := {}
	for c: Vector3i in head: var h: Vector3i = find.call(c); var p := Vector3(c) / WELDS; rooms[h] = (rooms[h] as AABB).expand(p) if rooms.has(h) else AABB(p, Vector3.ZERO)
	if rooms.is_empty(): return [from, ArrayMesh.new()]
	var lump := AABB()
	for h: Vector3i in rooms:
		if (rooms[h] as AABB).get_volume() > lump.get_volume(): lump = rooms[h]
	var whole := lump; var ours := {}
	for h: Vector3i in rooms:
		if lump.grow(near).has_point((rooms[h] as AABB).get_center()): ours[h] = true; whole = whole.merge(rooms[h])
	var foot := Vector3(whole.get_center().x, whole.position.y, whole.get_center().z); var rest := ArrayMesh.new(); var part := ArrayMesh.new()
	for k in all.size():
		var a: Array = all[k]; var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var at: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var goes := PackedInt32Array(); var stays := PackedInt32Array(); var of := {}
		for i: int in some[k]: if ours.has(find.call(Vector3i((v[at[i]] * WELDS).round()))): of[i] = true
		for i in range(0, at.size(), 3): (goes if of.has(i) else stays).append_array([at[i], at[i + 1], at[i + 2]])
		if not stays.is_empty(): _add(rest, a, stays, Vector3.ZERO, from.surface_get_material(k))
		if not goes.is_empty(): _add(part, a, goes, foot, from.surface_get_material(k))
	return [rest, part]


static func _add(to: ArrayMesh, a: Array, at: PackedInt32Array, foot: Vector3, paint: Material) -> void:
	var out := []; out.resize(Mesh.ARRAY_MAX); var new := {}; var olds := PackedInt32Array(); var index := PackedInt32Array()
	for i in at:
		if not new.has(i): new[i] = olds.size(); olds.append(i)
		index.append(new[i])
	for q: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
		if a[q] == null: continue
		var some: Variant = a[q].slice(0, olds.size())
		for i in olds.size(): some[i] = a[q][olds[i]] - foot if q == Mesh.ARRAY_VERTEX else a[q][olds[i]]
		out[q] = some
	if a[Mesh.ARRAY_TANGENT] != null:
		var t := PackedFloat32Array(); var was: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]
		for i in olds: t.append(was[i * 4]); t.append(was[i * 4 + 1]); t.append(was[i * 4 + 2]); t.append(was[i * 4 + 3])
		out[Mesh.ARRAY_TANGENT] = t
	out[Mesh.ARRAY_INDEX] = index; to.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out); to.surface_set_material(to.get_surface_count() - 1, paint)
