extends SceneTree
## Pictures of the mill hall. SHOTS=<folder> [ONLY=a,b] [DARK=1] godot -s dev/hall_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); root.use_taa = true; root.positional_shadow_atlas_size = 8192; RenderingServer.environment_set_volumetric_fog_volume_size(160, 128)
	RenderingServer.directional_shadow_atlas_set_size(8192, true)
	await process_frame
	var on := not OS.has_environment("DARK"); var t := Time.get_ticks_msec(); var crew := OS.get_environment("HALL") == "commons"; var h: Hall = Commons.new() if crew else MillHall.new(); root.add_child(h); h.call("build", on); print("built ms ", Time.get_ticks_msec() - t)
	var w := WorldEnvironment.new(); w.environment = Hall.environment(on); root.add_child(w); var sun := Hall.starlight(); root.add_child(sun)
	if crew:
		var sky := Sky.new(); var m := ShaderMaterial.new(); m.shader = load("res://space/sky.gdshader"); m.set_shader_parameter("sun_dir", sun.basis.z); sky.sky_material = m; w.environment.background_mode = Environment.BG_SKY; w.environment.sky = sky; w.environment.volumetric_fog_density = 0.0035; w.environment.ambient_light_energy = 0.05; w.environment.glow_intensity = 0.4; w.environment.tonemap_exposure = 0.95; w.environment.volumetric_fog_sky_affect = 0.0
		sun.basis = Basis.looking_at(Vector3(0.80, -0.42, 0.34).normalized()); sun.light_color = Color(1.0, 0.93, 0.82); sun.light_energy = 5.0
	t = Time.get_ticks_msec(); h.bake(Vector3(0, 7, 25) if crew else Vector3(0, 16.2, 48), Vector3(32, 19, 54) if crew else Vector3(42, 35, 100)); (h.get_child(-1) as VoxelGI).data.energy = 1.3 if crew else 2.6; print("baked ms ", Time.get_ticks_msec() - t); h.call("probes")
	for d: Array in ([["repair", Vector3(-2.6, 0, 7.6), 205], ["repair", Vector3(5.2, 0, 29), 60]] if crew else [["repair", Vector3(-10.6, 8, 4.2), 150], ["repair", Vector3(-10.9, 0, 17.4), 60], ["hauler", Vector3(-9.3, 0, 27.0), 25], ["repair", Vector3(-8.6, 0, 60), 200]]):
		var m := DroidModel.make(d[0]); m.position = d[1]; m.rotation_degrees.y = d[2]; root.add_child(m)
		if m.kind == "repair": m.pose(0.15, 0.6)
	var c := Camera3D.new(); c.fov = 62; c.far = 400; root.add_child(c); c.make_current(); var only := OS.get_environment("ONLY")
	for s: Array in ([["c1-entrance", Vector3(-4.6, 1.55, 3.2), Vector3(1.0, 4.2, 27)], ["c2-garden", Vector3(6.8, 1.3, 22.5), Vector3(-5, 3.4, 29.5)], ["c3-gallery", Vector3(11.0, 6.7, 8), Vector3(-6, 3.5, 32)], ["c4-window", Vector3(-3.0, 1.3, 33), Vector3(-13, 3.6, 24)]] if crew else [["1-entrance", Vector3(-11.8, 9.5, 1.6), Vector3(2.0, 7.4, 40)], ["2-floor", Vector3(-9.0, 1.2, 12), Vector3(1.5, 6.6, 34)], ["3-under", Vector3(13.5, 1.2, 22), Vector3(2, 7.5, 36)], ["4-high", Vector3(-17.2, 9.4, 64), Vector3(4, 6.5, 38)], ["5-grinder", Vector3(-10.4, 1.5, 16.6), Vector3(-13.9, 1.5, 21.5)], ["7-droid", Vector3(-12.2, 0.75, 15.6), Vector3(-10.8, 0.62, 17.5)], ["8-hauler", Vector3(-12.6, 1.5, 22.9), Vector3(-9.3, 0.9, 26.8)], ["6-back", Vector3(-12, 1.3, 88), Vector3(-2, 9, 40)]]):
		if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return (s[0] as String).contains(o)): continue
		c.look_at_from_position(s[1], s[2]); for k in 30: await process_frame
		var a := Time.get_ticks_usec(); for k in 30: await process_frame
		print(s[0], " fps ", snappedf(30e6 / (Time.get_ticks_usec() - a), 0.1)); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/hall%s-%s.png" % [OS.get_environment("SHOTS"), "" if on else "-dark", s[0]])
	quit()
