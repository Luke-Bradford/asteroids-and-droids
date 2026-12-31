extends SceneTree
## Does any pipe, tube or lead in the main hall stop in the air? The drawings say where each one ends without touching anything else of its own piece:
##   LOOSE_ENDS=<folder>/<set>.txt blender ... --python tools/blender/<set>.py -- <out>       for each set of the hall
## and this puts those ends where the pieces stand in the hall as it is played, and looks for something there.
## AAD_SANDBOX=1 LOOSE=<folder> godot --headless -s dev/loose_ends.gd          Ends with "0 loose" or a list.
const NEAR := 0.03
const AFT := MillHall.BAYS * MillHall.BAY
## Which drawing a piece is taken from, where two sets have one of the same name: the last named is the one that stands there (as MillHall loads them).
const SETS: Array[String] = ["mill_hall", "mill_props", "maw", "stations", "throat", "intake", "sides", "mills", "seats", "decks", "loose", "fronts", "lids", "boards", "carried", "over"]
var g: MillGame


func _initialize() -> void:
	await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	for k in 5: await process_frame
	_ask(); quit(0 if _bad == 0 else 1)


var _bad := 0
func _ask() -> void:
	var from := OS.get_environment("LOOSE"); var ends := {}
	for s in SETS:
		if not FileAccess.file_exists(from.path_join(s + ".txt")): print("nothing said of ", s); continue
		for l: String in FileAccess.get_file_as_string(from.path_join(s + ".txt")).split("\n", false): var a: Array = JSON.parse_string(l); ends.get_or_add(s + "/" + a[0], []).append(a.slice(1))
	var hall := g.view.hall; var all: Array[MeshInstance3D] = []; var boxes: Array[AABB] = []; var every: Array[Vector3] = []; var asked := 0
	for x in [-1, 0, 1]: for y in [-1, 0, 1]: for z in [-1, 0, 1]: if x or y or z: every.append(Vector3(x, y, z).normalized() * NEAR)
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if m.mesh != null and m.is_visible_in_tree() and not g.camera.is_ancestor_of(m): all.append(m); boxes.append((m.global_transform * m.mesh.get_aabb()).grow(NEAR))
	for n in all.size():
		var m := all[n]; var key := _whose(hall, m)
		for e: Array in ends.get(key, []):
			var c := m.global_transform * Vector3(e[0], e[1], e[2]); var way := (m.global_basis * Vector3(e[3], e[4], e[5])).normalized(); var r: float = e[6]; asked += 1
			if (c.y < 0.06 and way.y < -0.3) or absf(c.z - AFT) < 0.65 and way.z > 0.9: continue  # it goes into the deck, or through the bulkhead
			var side := way.cross(Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT).normalized(); var rim: Array[Vector3] = [c]; var held := false; var first := INF
			for k in 8: rim.append(c + (side * cos(k * TAU / 8) + way.cross(side) * sin(k * TAU / 8)) * r)
			for j in all.size():
				if j == n or held: continue
				var b := boxes[j]; if not b.intersects(AABB(c, Vector3.ZERO).grow(r)): continue
				var solid := _solid(all[j].mesh); var back := all[j].global_transform.affine_inverse()
				for q in rim: for d in every: if not solid.intersect_segment(back * q, back * (q + d)).is_empty(): held = true
				if b.has_point(c):
					var hit := solid.intersect_segment(back * c, back * (c + way * 6.0)); if hit.is_empty() or c.distance_to(all[j].global_transform * (hit.position as Vector3)) > absf(first): continue
					var f: PackedVector3Array = _faces[all[j].mesh]; var k: int = hit.face_index * 3; first = c.distance_to(all[j].global_transform * (hit.position as Vector3)) * (-1.0 if (f[k + 1] - f[k]).cross(f[k + 2] - f[k]).dot(back.basis * way) < 0.0 else 1.0)
			if held or first < 0.0: continue  # it touches something, or stops inside of it
			_bad += 1; print("loose  %-24s %s  drawn at %s, r %.3f" % [key, c.snapped(Vector3.ONE * 0.01), Vector3(e[0], e[1], e[2]), r])
	print("%d ends asked about, %d loose" % [asked, _bad])


## Which set a mesh in the hall is out of, and what it is called there.
var _names := {}
func _whose(hall: MillHall, m: MeshInstance3D) -> String:
	if not _names.has(m.mesh):
		_names[m.mesh] = ""
		for n: String in hall.pieces: if hall.pieces[n] == m.mesh: _names[m.mesh] = m.mesh.resource_path.get_slice("::", 0).get_base_dir().get_file().trim_suffix("_skins") + "/" + n
	return _names[m.mesh]


var _made := {}
var _faces := {}
func _solid(mesh: Mesh) -> TriangleMesh:
	if not _made.has(mesh): _faces[mesh] = mesh.get_faces(); var t := TriangleMesh.new(); t.create_from_faces(_faces[mesh]); _made[mesh] = t
	return _made[mesh]
