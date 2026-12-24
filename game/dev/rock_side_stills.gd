extends SceneTree
## The pieces where the ship meets the asteroid: the torn bay and the port beside real walls, the hull from outside, the clamp, and what is carried.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/rock_side_stills.gd
const FAR := 200.0
var h := Hall.new()
var cam := Camera3D.new()
var fill := OmniLight3D.new()


func _wanted(name: String) -> bool:
	var only := OS.get_environment("ONLY"); return only == "" or Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o))


func _shot(name: String, at: Vector3, to: Vector3, fov := 55.0, near_light := 0.6) -> void:
	if not _wanted(name): return
	cam.fov = fov; cam.look_at_from_position(at, to); fill.position = at + Vector3(0, 0.4, 0); fill.light_energy = near_light; fill.omni_range = maxf(4.0, at.distance_to(to) * 2.0)
	for f in 24: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])


func _lamp(at: Vector3, to: Vector3, col: Color, energy: float, reach := 24.0, wide := 42.0) -> void:
	var l := SpotLight3D.new(); l.light_color = col; l.light_energy = energy; l.spot_range = reach; l.spot_angle = wide; l.light_size = 0.15; l.shadow_enabled = true; root.add_child(l); l.look_at_from_position(at, to)


func _slab(name: String, size: Vector3, at: Vector3) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = size; m.mesh = b; m.position = at; m.material_override = Hall.paint(name, false, 0.6); root.add_child(m)


func _measure() -> void:
	var names := h.pieces.keys(); names.sort()
	for n: String in names:
		var m: Mesh = h.pieces[n]; var tris := 0; var paints: Array[String] = []; var box := m.get_aabb()
		for k in m.get_surface_count():
			tris += (m.surface_get_arrays(k)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3; paints.append(m.surface_get_material(k).resource_name)
		for q in paints:
			if not Hall.PAINTS.has(q) and not Hall.LAMPS.has(q): print("NO SUCH PAINT ", q)
		print("%-14s %6d tris  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f  %s" % [n, tris, box.position.x, box.end.x, box.position.y, box.end.y, box.position.z, box.end.z, " ".join(paints)])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); root.use_taa = true; root.positional_shadow_atlas_size = 8192; await process_frame
	root.add_child(h); h._load("res://assets/models/rock_side/rock_side.glb"); _measure()
	h._load("res://assets/models/mill_hall/mill_hall.glb"); h.filth = 1.0
	var w := WorldEnvironment.new(); w.environment = Hall.environment(true); w.environment.volumetric_fog_enabled = false; w.environment.ambient_light_energy = 0.55; w.environment.background_color = Color(0.03, 0.033, 0.04); root.add_child(w)
	root.add_child(cam); root.add_child(fill); fill.shadow_enabled = false; cam.far = 400; cam.make_current()
	# A stretch of the hall's wall: 0, the breach, 1, the port, 4; and the courses above.
	var row := ["WallLower0", "Breach", "WallLower1", "WallPort", "WallLower4"]
	for k in 5:
		h.put(row[k], Vector3(k * 8 - 16, 0, 0)); h.put("WallUpper%d" % ([1, 0, 1, 2, 4][k]), Vector3(k * 8 - 16, 0, 0))
	for k in 6: h.put("Frame", Vector3(k * 8 - 20, 0, -19.9), 0).rotation_degrees.y = -90
	_slab("deck", Vector3(44, 0.1, 14), Vector3(0, -0.055, 6.9)); _slab("ore", Vector3(44, 0.1, 10), Vector3(0, -0.055, -6.8))
	var shut := h.put("PortLeaf", Vector3(8, 1.62, -0.89) + Vector3(0.0, 0, 0), 0, true)
	for x: float in [-9.0, 8.0]:
		_lamp(Vector3(x - 5, 9, 11), Vector3(x, 3, 0), Color(1, 0.90, 0.76), 26.0); _lamp(Vector3(x + 7, 4, 8), Vector3(x, 3, 0), Color(0.75, 0.86, 1.0), 9.0)
		_lamp(Vector3(x - 1, 4, -9), Vector3(x, 2, 0), Color(0.80, 0.9, 1.0), 14.0)
	await _shot("a-breach", Vector3(-6.5, 1.5, 8.5), Vector3(-8.2, 3.5, 0), 62)
	await _shot("a-breach-near", Vector3(-9.0, 1.35, 3.2), Vector3(-11.0, 2.6, -0.4), 62)
	await _shot("a-breach-top", Vector3(-8.0, 1.6, 4.0), Vector3(-7.6, 6.6, 0), 62)
	await _shot("a-breach-out", Vector3(-6.5, 1.5, -5.0), Vector3(-9.0, 3.2, 0), 62)
	await _shot("b-row", Vector3(-1.0, 2.6, 17), Vector3(0, 4.6, 0), 74)
	await _shot("b-port", Vector3(6.0, 1.5, 7.0), Vector3(8.1, 2.9, 0), 62)
	shut.position.x += 3.3; shut.rotation.z = -3.3 / 1.56
	await _shot("b-port-open", Vector3(6.7, 1.35, 3.4), Vector3(8.3, 1.5, -0.8), 62)
	h.put("PortLeaf", Vector3(8, 1.62, 7.0), 20, true); await _shot("b-leaf", Vector3(8.6, 1.6, 11.2), Vector3(8, 1.62, 7), 52)
	# The hull from outside, far enough off to share nothing with the rest.
	h.filth = 0.2
	var line := ["HullOut0", "HullOutBreach", "HullOut1", "HullOutPort", "HullOut2", "HullOut0"]
	for k in 6: h.put(line[k], Vector3(FAR + k * 8 - 20, 0, 0))
	h.put("Breach", Vector3(FAR - 12, 0, -1.70 + 0.0), 180).position.z = -1.70
	h.put("WallPort", Vector3(FAR + 4, 0, -1.70), 180); h.put("PortLeaf", Vector3(FAR + 4, 1.62, -0.81), 180, true)
	h.put("Jaw", Vector3(FAR + 12, 9.5, 0.6)); h.put("Jaw", Vector3(FAR + 60, 6, 0))
	_lamp(Vector3(FAR - 20, 26, 26), Vector3(FAR, 5, 0), Color(1.0, 0.95, 0.88), 60.0, 70.0, 50); _lamp(Vector3(FAR + 24, 2, 16), Vector3(FAR + 2, 4, 0), Color(0.62, 0.76, 1.0), 16.0, 50.0, 50)
	_lamp(Vector3(FAR + 50, 16, 20), Vector3(FAR + 60, 6, 6), Color(1.0, 0.95, 0.88), 40.0, 50.0, 45); _lamp(Vector3(FAR + 74, 4, 16), Vector3(FAR + 60, 5, 7), Color(0.62, 0.76, 1.0), 14.0, 50.0, 50)
	await _shot("c-hull", Vector3(FAR - 2, 6, 27), Vector3(FAR - 1, 6.5, 0), 66, 1.0)
	await _shot("c-hull-breach", Vector3(FAR - 8.5, 1.5, 9.5), Vector3(FAR - 12, 3.8, 0), 66, 1.5)
	await _shot("c-hull-port", Vector3(FAR + 1.5, 1.5, 8.5), Vector3(FAR + 4.4, 3.0, 0), 66, 1.5)
	await _shot("c-hull-near", Vector3(FAR - 23, 1.5, 6.5), Vector3(FAR - 19.5, 3.6, 0), 66, 1.5)
	await _shot("c-hull-over", Vector3(FAR - 20.5, 9.5, 7.5), Vector3(FAR - 21.8, 11.6, 0), 60, 2.5)
	await _shot("d-jaw", Vector3(FAR + 50, 8.5, 14.5), Vector3(FAR + 60, 5.8, 6.6), 52, 4.0)
	await _shot("d-jaw-claw", Vector3(FAR + 55, 5.0, 19.5), Vector3(FAR + 60, 5.4, 10.0), 46, 4.0)
	await _shot("d-jaw-root", Vector3(FAR + 54, 5.2, 7.5), Vector3(FAR + 60, 6.2, 2.0), 58, 1.5)
	# Things.
	var bench := Vector3(FAR * 2, 0, 0); _slab("deck", Vector3(14, 0.1, 10), bench + Vector3(0, -0.05, 0))
	_lamp(bench + Vector3(-3, 4.5, 4.5), bench + Vector3(0, 0.5, 0), Color(1.0, 0.94, 0.86), 16.0, 14.0, 50); _lamp(bench + Vector3(4, 2.0, -3), bench + Vector3(0, 0.6, 0), Color(0.62, 0.78, 1.0), 9.0, 14.0, 60); _lamp(bench + Vector3(3.5, 2.2, 4), bench + Vector3(0, 0.6, 0), Color(1.0, 0.9, 0.8), 4.0, 14.0, 60)
	h.put("Rig", bench + Vector3(-1.2, 0, 0), 20); h.put("Trolley", bench + Vector3(1.0, 0, 0), 48)
	await _shot("e-things", bench + Vector3(0, 1.45, 3.6), bench + Vector3(0, 0.75, 0), 50, 0.3)
	await _shot("e-rig-back", bench + Vector3(-2.8, 1.5, -2.2), bench + Vector3(-1.2, 1.0, 0), 50, 0.3)
	await _shot("e-trolley-back", bench + Vector3(2.9, 1.3, -1.7), bench + Vector3(1.0, 0.35, 0), 50, 0.3)
	bench += Vector3(0, 1.0, 3.0); _slab("deck", Vector3(3.2, 0.06, 0.9), bench + Vector3(0, -0.03, 0)); h.filth = 0.3
	for k in 3: h.put(["OreIron", "OreCopper", "OreIce"][k], bench + Vector3(k * 0.52 - 0.52, 0.17, 0), 30, true)
	await _shot("f-ores", bench + Vector3(0, 0.62, 1.25), bench + Vector3(0, 0.15, 0), 45, 0.12)
	h.put("PartDrill", bench + Vector3(-1.25, 0.16, 0), 145, true); h.put("PartSounder", bench + Vector3(1.05, 0.20, 0), 150, true); h.put("PartSounder", bench + Vector3(1.40, 0.20, 0), -30, true)
	await _shot("f-drill", bench + Vector3(-1.2, 0.40, 0.75), bench + Vector3(-1.25, 0.14, 0), 45, 0.10)
	await _shot("f-sounder", bench + Vector3(1.2, 0.45, 0.85), bench + Vector3(1.2, 0.18, 0), 45, 0.10)
	quit()
