extends SceneTree
## What the ward is lined with: that it was drawn round the beds where the game has them, that it costs no more than it was given, that nobody walks
## into anything they cannot feel, and that light has no way in but its own.

## Triangles for all of it.
const MOST := 60000
## Where people go, and where nothing may stand that is not also a body: down the aisle and in through the lobby, to the height of a head.
const CLEAR: Array[AABB] = [AABB(Vector3(38.7, 0.05, -19.0), Vector3(2.0, 1.9, 32.0)), AABB(Vector3(36.6, 0.05, 13.6), Vector3(5.6, 1.9, 2.4))]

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
	room.free(); leaf.free(); print("WARD SHELL %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
