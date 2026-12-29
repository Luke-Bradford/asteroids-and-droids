extends SceneTree
## Says where everything in a hall stands and what light hangs on which switch, for tools/blender/place.py, which works out that place's light.
## AAD_SANDBOX=1 INTO=<file.json> [PLACE=mill|commons|homes] godot --headless -s dev/tell.gd
## The great hall is told by itself. What is put in as the game goes (the homes, the crew's lock) is told from the game, with
## somebody standing there: everything of the ship's own that lies in the place's box, from the place's own nought (halls/dress.json).
func _initialize() -> void:
	await process_frame; var place := OS.get_environment("PLACE")
	if place not in ["", "mill"]: await _lived(place); quit(); return
	var v := MillView.new(); root.add_child(v); v.build(); var h: Hall = v.hall; var names := {}
	for n: String in h.pieces: if not names.has(h.pieces[n]): names[h.pieces[n]] = n
	var from := h.global_transform.affine_inverse(); var stands: Array = []; var lights: Array = []; var switch := {}
	for g: String in h.groups: for l: Light3D in h.groups[g].lights: switch[l] = g
	for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
		if not names.has(m.mesh) or not m.visible or h.fitted.has(names[m.mesh]): continue
		stands.append([names[m.mesh], m.mesh.resource_path.get_slice("::", 0).trim_prefix("res://"), _flat(from * m.global_transform)])
	var shades: Array = []
	for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
		if m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and m.mesh is BoxMesh: var size := (m.mesh as BoxMesh).size; shades.append([[size.x, size.y, size.z], _flat(from * m.global_transform)])
	for l: Light3D in h.find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D: continue
		var e := {"on": switch.get(l, ""), "kind": l.get_class(), "at": _flat(from * l.global_transform), "energy": l.light_energy, "colour": _rgb(l.light_color), "bounce": l.light_indirect_energy}
		for p: Array in ([["range", "spot_range"], ["fall", "spot_attenuation"], ["angle", "spot_angle"], ["edge", "spot_angle_attenuation"]] if l is SpotLight3D else [["range", "omni_range"], ["fall", "omni_attenuation"]]): e[p[0]] = l.get(p[1])
		lights.append(e)
	var sun := Hall.starlight(); lights.append({"on": "sun", "kind": "DirectionalLight3D", "at": _flat(sun.transform), "energy": sun.light_energy, "colour": _rgb(sun.light_color), "bounce": 1.0}); sun.free()
	_write(stands, lights, shades); print(stands.size(), " pieces, ", lights.size(), " lights on ", h.groups.size(), " switches: ", h.groups.keys()); quit()


func _write(stands: Array, lights: Array, shades: Array = []) -> void:
	var paints := {}
	for n: String in Hall.PAINTS: paints[n] = _rgb(Hall.PAINTS[n][0])
	var f := FileAccess.open(OS.get_environment("INTO"), FileAccess.WRITE); f.store_string(JSON.stringify({"pieces": stands, "lights": lights, "paints": paints, "shades": shades})); f.close()


func _lived(place: String) -> void:
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Fitted.DRESS)).halls[place]; var a: PackedStringArray = (told.air as String).get_slice(" ", 0).split(",")
	var lo := Vector3(float(a[0]), float(a[1]), float(a[2])); var box := AABB(lo, Vector3(float(a[3]), float(a[4]), float(a[5])) - lo); var nought: Vector3 = _v(told.get("nought", [0, 0, 0])); var here := nought + _v(told.stand)
	var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.dread.wait = 9999.0; g.body.position = here; g._was_at = here; for k in 40: g.body.position = here; g.body.velocity = Vector3.ZERO; await process_frame
	var halls: Array[Hall] = [g.view.hall, g.view.crew]; var names := {}; var switch := {}; var stands: Array = []; var lights: Array = []; var by := {}
	for n: String in g.view.hall.pieces: if not names.has(g.view.hall.pieces[n]): names[g.view.hall.pieces[n]] = n
	# What lies over a place on its outside has the shutters of its windows.
	for c: Node in g.find_children("*", "TomCoat", true, false): for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false): names[m.mesh] = String(m.name)
	for h in halls: for s: String in h.groups:
		for l: Light3D in h.groups[s].lights: switch[l] = s
		for e: Array in h.groups[s].lamps: switch["%d/%d" % [(e[0] as Node).get_instance_id(), e[1]]] = s
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if not names.has(m.mesh) or not m.is_visible_in_tree() or g.view.hall.fitted.has(names[m.mesh]) or _carried(m): continue
		var t := m.global_transform; t.origin -= nought; if not box.intersects(t * m.mesh.get_aabb()): continue
		var from := m.mesh.resource_path.get_slice("::", 0).trim_prefix("res://"); if not from.ends_with(".glb"): continue
		var shines: Array = []
		for k in m.mesh.get_surface_count():
			var what := m.mesh.surface_get_material(k).resource_name; if what != "strip" or from.get_file().get_basename() not in told.get("glow", []): continue
			var on: String = switch.get("%d/%d" % [m.get_instance_id(), k], ""); var now := m.get_surface_override_material(k) as StandardMaterial3D; if on == "" and (now == null or not now.emission_enabled): continue
			var tone: Array = (g.view.crew.tones if m.get_parent() == g.view.crew else g.view.hall.tones).get(what, Hall.LAMPS[what]); var c := _rgb(tone[0]); shines.append([what, on, [c[0] * tone[1] * FILM, c[1] * tone[1] * FILM, c[2] * tone[1] * FILM]])
		stands.append([names[m.mesh], from, _flat(t), shines]); by[from.get_file()] = by.get(from.get_file(), 0) + 1
	for l: Light3D in g.find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D or l is AreaLight3D or _carried(l): continue
		var t := l.global_transform; t.origin -= nought; if not box.has_point(t.origin): continue
		var full: Array = l.get_meta("full", [l.light_energy, l.light_color]); var on: String = switch.get(l, "")
		if on == "" and (not l.is_visible_in_tree() or l.light_energy <= 0.0): continue
		var e := {"on": on, "kind": l.get_class(), "at": _flat(t), "energy": full[0], "colour": _rgb(full[1]), "bounce": l.light_indirect_energy}
		for p: Array in ([["range", "spot_range"], ["fall", "spot_attenuation"], ["angle", "spot_angle"], ["edge", "spot_angle_attenuation"]] if l is SpotLight3D else [["range", "omni_range"], ["fall", "omni_attenuation"]]): e[p[0]] = l.get(p[1])
		lights.append(e); print("  ", on, " ", l.get_class(), " ", t.origin.snapped(Vector3.ONE * 0.1), " ", full[0], "  ", l.get_parent().name)
	# The sun stands still from the ship; from what turns it goes round, and is told at so many places on its way.
	var sun := Hall.starlight(); var many := int(told.get("suns", 1))
	for k in many: lights.append({"on": "sun" if many == 1 else "sun%d" % k, "kind": "DirectionalLight3D", "at": _flat(Transform3D(Basis(Vector3.BACK, -TAU * k / many) * sun.basis, Vector3.ZERO)), "energy": sun.light_energy, "colour": _rgb(sun.light_color), "bounce": 1.0})
	sun.free(); _write(stands, lights); print(place, ": ", stands.size(), " pieces ", by, ", ", lights.size(), " lights")


## How much of a lamp's light gets out through the dirt on its glass: the mean of Hall._film.
const FILM := 0.59
## What is carried about, or walks, throws no light for good.
func _carried(n: Node) -> bool:
	while n != null:
		if n is MillItem or n is DroidModel or n is CharacterBody3D or n is MillArms or n is Camera3D or n is MillFellowBody or n is MillRope: return true
		n = n.get_parent()
	return false


func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _rgb(c: Color) -> Array: var l := c.srgb_to_linear(); return [l.r, l.g, l.b]
func _flat(t: Transform3D) -> Array: var b := t.basis; return [b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z]
