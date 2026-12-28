extends SceneTree
## Pictures of the hall of the long fire by itself, quickly, without the rest of the ship. SHOTS=<folder> ONLY=fore,hoop LAMPS=1 FIRE=0 RIME=0
## PLACES=<json that names more: {"name": [[eye], [what it looks at]]}> godot -s dev/plant_stills.gd

const VIEWS := {
	"fore": [Vector3(3.8, 1.55, -31.0), Vector3(1.2, 2.4, -12.0)], "walk": [Vector3(3.7, 1.55, -13.5), Vector3(3.0, 1.9, 4.0)], "side": [Vector3(3.3, 1.55, -10.0), Vector3(5.5, 1.5, -7.6)], "hoop": [Vector3(4.4, 1.55, -7.8), Vector3(1.2, 2.2, -4.6)],
	"cold": [Vector3(-3.5, 1.55, -9.4), Vector3(-4.6, 1.9, -5.0)], "under": [Vector3(0, 1.55, -9.0), Vector3(0, 2.4, 4)], "watch": [Vector3(3.4, 1.55, -1.7), Vector3(8.0, 1.3, 0.8)], "desk": [Vector3(6.2, 1.55, 1.2), Vector3(8.4, 1.3, -0.6)], "far": [Vector3(-3.7, 1.55, 6.0), Vector3(-2.4, 2.2, 22.0)],
	"aft": [Vector3(3.4, 1.55, 22.0), Vector3(0.6, 2.6, 31.0)], "pump": [Vector3(-2.6, 1.55, -26.8), Vector3(-4.8, 1.0, -30.0)], "burnt": [Vector3(4.3, 1.55, -12.6), Vector3(2.2, 1.4, -9.7)], "cut": [Vector3(-3.6, 1.55, 7.6), Vector3(-3.7, 1.6, 10.0)], "door": [Vector3(3.9, 1.55, -36.5), Vector3(3.6, 1.7, -20.0)], "back": [Vector3(3.6, 1.55, -24.0), Vector3(3.8, 1.2, -33.0)]}


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	var world := Node3D.new(); root.add_child(world); root.size = Vector2i(1600, 900); var skin := Fitted.new("plant"); var room := Node3D.new(); world.add_child(room)
	for n: String in skin.pieces: if n.begins_with("Hull") or n.begins_with("Over") or n.begins_with("Fit") or n in ["Fore", "Aft"]: room.add_child(skin.put(n))
	var stands: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/plant/plant.json")).stands
	for n: String in stands:
		if not skin.pieces.has(n): continue
		for q: Array in stands[n]:
			var m := skin.put(n); m.transform = Transform3D(Vector3(q[3], q[4], q[5]), Vector3(q[6], q[7], q[8]), Vector3(q[9], q[10], q[11]), Vector3(q[0], q[1], q[2])); room.add_child(m)
			if OS.has_environment("RIME") and n.begins_with("Hoop"): for o in skin.own(m, ["case", "steel", "frame", "skin_pale"]): o.set_shader_parameter("rime", float(OS.get_environment("RIME"))); o.set_shader_parameter("rime_from", m.position + MillGallery.COLDEST); o.set_shader_parameter("rime_too", m.position + MillGallery.TAIL); o.set_shader_parameter("rime_reach", 2.4)
	skin.light_up(room, AABB(Vector3(-5.9, -0.1, -36.7), Vector3(14.6, 6.9, 69.9)), Vector3.ZERO, MillGallery.MIRRORS, MillGallery.MIRROR); var lamps := float(OS.get_environment("LAMPS")) if OS.has_environment("LAMPS") else 1.0
	var env := WorldEnvironment.new(); env.environment = Hall.environment(true); env.environment.ambient_light_energy = 0.0; env.environment.volumetric_fog_enabled = false; world.add_child(env)
	root.positional_shadow_atlas_size = 8192; root.use_taa = true; root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; var eye := Camera3D.new(); eye.fov = 72; eye.near = 0.03; world.add_child(eye); eye.current = true
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); var only := OS.get_environment("ONLY").split(",", false); var views := VIEWS.duplicate()
	if OS.has_environment("PLACES"):
		var more: Dictionary = JSON.parse_string(OS.get_environment("PLACES")); for n: String in more: var v: Array = more[n]; views[n] = [Vector3(v[0][0], v[0][1], v[0][2]), Vector3(v[1][0], v[1][1], v[1][2])]
	for name: String in views:
		if not only.is_empty() and name not in only: continue
		eye.position = views[name][0]; eye.look_at(views[name][1])
		for k in 40: skin.shine(lamps, float(OS.get_environment("FIRE"))); await process_frame
		root.get_texture().get_image().save_png(OS.get_environment("SHOTS").path_join("p-%s.png" % name)); print(name, " ", roundf(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()) * 10) / 10, " ms, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, " k triangles")
	quit()
