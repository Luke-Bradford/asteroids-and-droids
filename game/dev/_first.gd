extends SceneTree
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var world := Node3D.new(); root.add_child(world); root.size = Vector2i(1600, 900)
	var s := SitterModel.new(); world.add_child(s)
	var env := WorldEnvironment.new(); env.environment = Hall.environment(true); env.environment.volumetric_fog_enabled = false; world.add_child(env)
	var f := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(8, 8); f.mesh = q; var w := StandardMaterial3D.new(); w.albedo_color = Color(0.4, 0.4, 0.4); f.material_override = w; world.add_child(f)
	var sun := DirectionalLight3D.new(); sun.basis = Basis.looking_at(Vector3(0.35, -1, 0.7)); sun.light_energy = 2.6; sun.light_color = Color(1, .95, .88); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 12; sun.shadow_bias = 0.02; world.add_child(sun)
	var om := OmniLight3D.new(); om.position = Vector3(1, 2.2, -2.2); om.light_energy = 0.7; om.omni_range = 9; world.add_child(om)
	root.use_taa = true; root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; root.positional_shadow_atlas_size = 8192
	var eye := Camera3D.new(); eye.near = 0.03; world.add_child(eye); eye.current = true
	for k in OS.get_environment("SPOTS").split(";", false).size():
		var v := Array(OS.get_environment("SPOTS").split(";", false)[k].split(",")).map(func(s: String) -> float: return s.to_float())
		eye.fov = v[6]; eye.position = Vector3(v[0], v[1], v[2]); eye.look_at(Vector3(v[3], v[4], v[5]))
		for i in 40: await process_frame
		root.get_texture().get_image().save_png(OS.get_environment("SHOTS").path_join("f%d.png" % k))
	quit()
