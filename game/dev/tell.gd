extends SceneTree
## Says where everything in a hall stands and what light hangs on which switch, for tools/blender/place.py, which works out that place's light.
## AAD_SANDBOX=1 INTO=<file.json> [PLACE=mill|commons] godot --headless -s dev/tell.gd
func _initialize() -> void:
	await process_frame
	var v := MillView.new(); root.add_child(v); v.build(); var h: Hall = v.crew if OS.get_environment("PLACE") == "commons" else v.hall; var names := {}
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
	var paints := {}
	for n: String in Hall.PAINTS: paints[n] = _rgb(Hall.PAINTS[n][0])
	var f := FileAccess.open(OS.get_environment("INTO"), FileAccess.WRITE); f.store_string(JSON.stringify({"pieces": stands, "lights": lights, "paints": paints, "shades": shades})); f.close()
	print(stands.size(), " pieces, ", lights.size(), " lights on ", h.groups.size(), " switches: ", h.groups.keys()); quit()


func _rgb(c: Color) -> Array: var l := c.srgb_to_linear(); return [l.r, l.g, l.b]
func _flat(t: Transform3D) -> Array: var b := t.basis; return [b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z]
