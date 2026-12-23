extends SceneTree
## Every piece of a model file on a lit bench, a few to a picture. SHOTS=<folder> FILE=mill_props [ONLY=a,b] godot -s dev/prop_stills.gd
func _initialize() -> void:
	var across := 4; var down := 3; root.size = Vector2i(1800, 1240); root.use_taa = true; await process_frame
	var h := Hall.new(); root.add_child(h); var file := OS.get_environment("FILE"); h._load("res://assets/models/%s/%s.glb" % [file, file])
	var w := WorldEnvironment.new(); w.environment = Hall.environment(true); w.environment.volumetric_fog_enabled = false; w.environment.ambient_light_energy = 0.5; w.environment.background_color = Color(0.06, 0.065, 0.07); root.add_child(w)
	var key := DirectionalLight3D.new(); key.rotation_degrees = Vector3(-42, 35, 0); key.light_energy = 2.4; key.light_color = Color(1, 0.94, 0.86); key.shadow_enabled = true; root.add_child(key); var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, 200, 0); rim.light_energy = 1.4; rim.light_color = Color(0.7, 0.85, 1); root.add_child(rim)
	var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = down * 1.25; c.position = Vector3((across - 1) * 0.65, -(down - 1) * 0.62 + 0.05, 12); root.add_child(c); c.make_current()
	var names := h.pieces.keys(); names.sort(); var only := OS.get_environment("ONLY"); if only != "": names = Array(only.split(","))
	for page in ceili(names.size() / float(across * down)):
		var shown: Array[Node] = []
		for k in across * down:
			var n := page * across * down + k
			if n >= names.size(): break
			var box: AABB = (h.pieces[names[n]] as Mesh).get_aabb(); var s := 0.92 / box.size.length() * 1.25; var turn := Node3D.new(); turn.position = Vector3((k % across) * 1.3, -(k / across) * 1.24, 0); turn.rotation_degrees = Vector3(20, -32, 0); turn.scale = Vector3.ONE * s; root.add_child(turn)
			var m := h.put(names[n], Vector3.ZERO, 0, true); m.reparent(turn, false); m.position = -box.get_center(); shown.append(turn)
			var l := Label3D.new(); l.text = "%s  %.2f %.2f %.2f" % [names[n], box.size.x, box.size.y, box.size.z]; l.font_size = 20; l.pixel_size = 0.0032; l.position = turn.position + Vector3(0, -0.58, 3); root.add_child(l); shown.append(l)
		for f in 30: await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-%d.png" % [OS.get_environment("SHOTS"), file, page])
		for n in shown: n.free()
	quit()
