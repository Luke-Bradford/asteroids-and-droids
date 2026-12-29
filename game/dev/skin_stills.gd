extends SceneTree
## Pictures of the wheel room by itself, quickly, without the rest of the ship: SHOTS=<folder> ONLY=aisle,wall LAMPS=1 STAIR=0
## godot -s dev/skin_stills.gd . A white card lies on the floor when CARD is set, to compare with the baker.

const AT := Vector3(1.8, -9.0, 143.5)
const VIEWS := {"stair": [Vector3(7.7, -3.4, 149.4), Vector3(-0.5, -8.6, 139.5)], "aisle": [Vector3(4.6, -9, 151.8), Vector3(0.0, -7.6, 137.0)], "switch": [Vector3(4.4, -9, 137.0), Vector3(4.4, -7.4, 134.2)], "back": [Vector3(-4.6, -9, 135.0), Vector3(0.6, -7.0, 150.0)], "turn": [Vector3(3.6, -9, 146.4), Vector3(-1.4, -7.6, 138.6)], "up": [Vector3(2.8, -9, 140.0), Vector3(-1.6, -2.0, 141.0)], "wall": [Vector3(0.6, -9, 140.2), Vector3(-5.2, -7.3, 140.2)], "fore": [Vector3(2.5, -9, 142.0), Vector3(1.0, -6.5, 133.5)], "cab": [Vector3(-3.6, -9, 146.6), Vector3(-5.2, -7.5, 144.6)]}


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	var world := Node3D.new(); root.add_child(world); root.size = Vector2i(1600, 900)
	var skin := Fitted.new("wheel_room"); var room := Node3D.new(); world.add_child(room)
	for piece: String in ["WheelFloor", "WheelWalls", "WheelOver", "WheelFit", "WheelStair"]: room.add_child(skin.put(piece))
	for k in 3:
		var z: float = [-6.3, -0.2, 5.9][k]; room.add_child(skin.put("PitLid", Vector3(-2.9, 0, z))); room.add_child(skin.put("GreatWheel", Vector3(-2.9, 0, z))); room.add_child(skin.put("LidStop", Vector3(0.45, 0, z), 90))
	room.add_child(skin.put("GreatSwitch", Vector3(2.6, 0, -9.3)))
	skin.light_up(room, AABB(Vector3(-7.4, -0.8, -10.1), Vector3(14.8, 9.7, 20.2)))
	skin.by_air(OS.has_environment("AIR")); var lamps := float(OS.get_environment("LAMPS")) if OS.has_environment("LAMPS") else 1.0; skin.shine(lamps, float(OS.get_environment("STAIR"))); Air.settle(Vector3.ZERO)
	var env := WorldEnvironment.new(); env.environment = Hall.environment(true); env.environment.ambient_light_energy = 0.0; env.environment.ssr_enabled = false; env.environment.volumetric_fog_enabled = false; world.add_child(env)
	if OS.has_environment("CARD"):
		var c := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(1, 1); c.mesh = q; var w := StandardMaterial3D.new(); w.albedo_color = Color.WHITE; w.roughness = 1.0; c.material_override = w; c.position = Vector3(3.0, 0.02, 0); room.add_child(c); env.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	root.positional_shadow_atlas_size = 8192; root.use_taa = true; root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X
	var eye := Camera3D.new(); eye.fov = 72; eye.near = 0.03; world.add_child(eye); eye.current = true
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var only := OS.get_environment("ONLY").split(",", false)
	for name: String in VIEWS:
		if not only.is_empty() and name not in only: continue
		eye.position = VIEWS[name][0] + Vector3(0, 1.55, 0) - AT; eye.look_at(VIEWS[name][1] - AT)
		for k in 40: await process_frame
		var img := root.get_texture().get_image(); img.save_png(OS.get_environment("SHOTS").path_join("k-%s.png" % name)); print(name, " ", roundf(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()) * 10) / 10)
		if OS.has_environment("CARD"): var p := eye.unproject_position(Vector3(3.0, 0.02, 0)); print("card ", img.get_pixelv(Vector2i(p)).srgb_to_linear())
	quit()
