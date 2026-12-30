extends SceneTree
## What the ward is lined with: that it was drawn round the beds where the game has them, that it costs no more than it was given, that nobody walks
## into anything they cannot feel, and that light has no way in but its own.

## Triangles for all of it.
const MOST := 63000  # 60000 until the roof light got its shoes and straps and the felt its joint plates
## Where people go, and where nothing may stand that is not also a body: down the aisle and in through the lobby, to the height of a head.
const CLEAR: Array[AABB] = [AABB(Vector3(38.7, 0.05, -19.0), Vector3(2.0, 1.9, 32.0)), AABB(Vector3(36.6, 0.05, 13.6), Vector3(5.6, 1.9, 2.4))]

## A joint may be as wide as this, in metres, before it is a hole: what a sliding door needs to clear its frame.
const JOINT := 0.025
const SIDES: Array[Vector2] = [Vector2.ZERO, Vector2(JOINT, 0) / 2, Vector2(-JOINT, 0) / 2, Vector2(0, JOINT) / 2, Vector2(0, -JOINT) / 2]

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func _init() -> void:
	var room := Node3D.new(); var leaf := Node3D.new(); var shell := WardShell.new(); shell.fill(room, leaf)
	var many := 0; var bays := {}; var dark: Array[AABB] = []
	for m: Node in room.get_children() + leaf.get_children():
		if not m is MeshInstance3D: continue
		var it := m as MeshInstance3D
		if it.mesh is BoxMesh: dark.append(AABB(it.position - it.mesh.size * 0.5, it.mesh.size)); continue
		var points := it.mesh.get_faces(); many += points.size() / 3
		if points.size() > 0 and it.mesh in [shell.skin.pieces.Floor, shell.skin.pieces.FloorPit]: bays[snappedf(it.position.z, 0.001)] = true
		var inside := 0
		for p in points: var at := it.transform * p; for box in CLEAR: if box.has_point(at): inside += 1
		ok(inside == 0 or it.get_parent() == leaf, "%s stands in nobody's way: %d points of it do" % [it.name, inside])
	print("  %d triangles" % many); ok(many <= MOST, "it costs what it may: %d" % many)
	for n in range(1, WardSet.BEDS + 1): ok(bays.has(snappedf(WardSet.place(n).origin.z, 0.001)), "a bay of floor for bed %d" % n)
	# From beside every third bed, any way that is not the roof light, the way in or the bay with its lining gone, there is something between one and the sun.
	var open := 0
	for n in range(1, WardSet.BEDS + 1, 3):
		var from := Vector3(39.7, 1.4, WardSet.place(n).origin.z)
		for k in 64:
			var way := Vector3(cos(k * TAU / 64.0), 0.15 + 0.1 * (k % 5), sin(k * TAU / 64.0)).normalized()
			if not dark.any(func(b: AABB) -> bool: return b.intersects_ray(from, way) != null) and absf((from + way * 1.6 / way.y).x - 39.7) > 0.75 and absf(way.x) > 0.2: open += 1
	ok(open == 0, "no light through her side: %d ways" % open)
	# With the door shut, whichever way one looks there is lining: nothing of what is outside shows in a joint.
	var skins: Array = []; var gaps := {}
	for m: Node in room.get_children() + leaf.get_children():
		if m is MeshInstance3D and not (m as MeshInstance3D).mesh is BoxMesh: var it := m as MeshInstance3D; skins.append([it.transform.affine_inverse(), it.mesh.generate_triangle_mesh(), it.transform * it.get_aabb()])
	for eye in [Vector3(39.7, 1.3, 15.2), Vector3(37.4, 1.3, 13.4), Vector3(37.4, 1.3, 17.0), Vector3(39.7, 1.3, 11.0), Vector3(39.7, 1.3, 0.3), Vector3(39.7, 1.3, -17.5)]:
		for turn in 240: for tilt in 60:
			var a := turn * TAU / 240.0; var way := Vector3(cos(a), 0, sin(a)) * cos(-1.2 + tilt * 0.034) + Vector3.UP * sin(-1.2 + tilt * 0.034)
			if SIDES.all(func(o: Vector2) -> bool: return not _shut(skins, eye + Vector3(-sin(a), 0, cos(a)) * o.x + Vector3.UP * o.y, way)): gaps[_leaves(eye, way).snappedf(0.1)] = eye
	ok(gaps.is_empty(), "it is shut all round: %d places, such as %s" % [gaps.size(), gaps.keys().slice(0, 6)])
	room.free(); leaf.free(); print("WARD SHELL %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)


## Whether there is anything that way.
func _shut(skins: Array, eye: Vector3, way: Vector3) -> bool:
	return skins.any(func(q: Array) -> bool: return (q[2] as AABB).grow(0.01).intersects_ray(eye, way) != null and not (q[1] as TriangleMesh).intersect_ray(q[0] * eye, (q[0] as Transform3D).basis * way).is_empty())


## Where a look from here goes out of the room, by its measures.
func _leaves(eye: Vector3, way: Vector3) -> Vector3:
	var room := AABB(Vector3(36.3, 0, -20.2), Vector3(7.1, 3.1, 38.0)); var far := INF
	for k in 3: if absf(way[k]) > 0.0001: far = minf(far, ((room.end[k] if way[k] > 0.0 else room.position[k]) - eye[k]) / way[k])
	return eye + way * far
