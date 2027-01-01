class_name CaseNames
## What is written on a supply case, and what it was moulded in. tools/blender/carried.py draws one case, with one name on it; aboard there are cases of
## everything. The name is cut off the mesh where it lies and another put in its place, from a sheet of their own (tools/marks.py cases).

const KIND := "JunkCase"
const SHEET := "res://assets/marks/cases"
## Dots of that sheet to a metre, and how wide it is.
const DOTS := 3000.0
const WIDE := 2048.0
## What is the doctor's stays white. The rest came in white too, or in the drab of the galley, the works or the stores, lettered pale.
const WHITE := "med_2"
const BODIES: Array = [null, Vector3(0.235, 0.205, 0.150), Vector3(0.105, 0.130, 0.100), Vector3(0.095, 0.105, 0.115)]
const PALE := Color(0.50, 0.49, 0.45, 1.0)
static var _meshes := {}
static var _spots := {}


static func name_of(n: int) -> String: _read(); return _spots.keys()[(n * 7 + n / 3) % _spots.size()]


static func _read() -> void: if _spots.is_empty(): _spots = JSON.parse_string(FileAccess.get_file_as_string(SHEET + ".json"))


## Give the case with this number its own name and colour.
static func give(model: MeshInstance3D, n: int) -> void:
	var what := name_of(n); var was := model.mesh; var paints: Array[Material] = []
	for k in was.get_surface_count(): paints.append(model.get_surface_override_material(k) if model.get_surface_override_material(k) else was.surface_get_material(k))
	if not _meshes.has(what): _meshes[what] = _named(was, what)
	var at: int = _meshes[what][1]; if at < 0: return
	model.mesh = _meshes[what][0]; var mark: ShaderMaterial = paints[at].duplicate(); mark.set_shader_parameter("sheet", load(SHEET + ".png")); paints.append(mark)
	var body: Variant = BODIES[n % BODIES.size()] if what != WHITE else null; if body != null: mark.set_shader_parameter("inked", PALE)
	for k in paints.size():
		if body != null and k < was.get_surface_count() and was.surface_get_material(k).resource_name == "hand_white": paints[k] = paints[k].duplicate(); (paints[k] as ShaderMaterial).set_shader_parameter("colour", body)
		model.set_surface_override_material(k, paints[k])


## The same mesh with other words on it, and which of its surfaces the words were on: -1 if it has none.
static func _named(was: Mesh, what: String) -> Array:
	var old: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/marks/carried.json")) as Dictionary).case_name; var cell := Rect2(old[0], 1.0 - float(old[3]), float(old[2]) - float(old[0]), float(old[3]) - float(old[1])).grow(0.0005)
	var to: Array = _spots[what]; var size := Vector2((float(to[2]) - float(to[0])) * WIDE, 0.0) / DOTS; size.y = size.x / float(to[4]); var out := ArrayMesh.new(); var on := -1; var names: Array = []
	for k in was.get_surface_count():
		var a := was.surface_get_arrays(k); var m := was.surface_get_material(k)
		if m.resource_name == "mark":
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]; var tris: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var rest := PackedInt32Array(); var words := PackedInt32Array()
			for t in range(0, tris.size(), 3):
				var hers := cell.has_point(uv[tris[t]]) and cell.has_point(uv[tris[t + 1]]) and cell.has_point(uv[tris[t + 2]]); for j in 3: (words if hers else rest).append(tris[t + j])
			if words.size() > 0:
				on = k; names = a.duplicate(true); names[Mesh.ARRAY_INDEX] = words; a[Mesh.ARRAY_INDEX] = rest; var at: PackedVector3Array = names[Mesh.ARRAY_VERTEX]; var new_uv: PackedVector2Array = names[Mesh.ARRAY_TEX_UV]
				# One in front and one behind: each is drawn out about its own middle.
				for s: float in [-1.0, 1.0]:
					var room := AABB(); var first := true
					for v in words: if at[v].z * s > 0.0: room = AABB(at[v], Vector3.ZERO) if first else room.expand(at[v]); first = false
					if first: continue
					var mid := room.get_center(); var seen := {}
					for v in words:
						if at[v].z * s <= 0.0 or seen.has(v): continue
						seen[v] = true; at[v].x = mid.x + (at[v].x - mid.x) * size.x / room.size.x; at[v].y = mid.y + (at[v].y - mid.y) * size.y / room.size.y
				for v in new_uv.size(): var u := (new_uv[v] - cell.position) / cell.size; new_uv[v] = Vector2(lerpf(to[0], to[2], u.x), lerpf(1.0 - float(to[3]), 1.0 - float(to[1]), u.y))
				names[Mesh.ARRAY_VERTEX] = at; names[Mesh.ARRAY_TEX_UV] = new_uv
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(k, m)
	if on >= 0: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, names); out.surface_set_material(out.get_surface_count() - 1, was.surface_get_material(on))
	return [out, on]
