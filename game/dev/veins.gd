extends SceneTree
## Checks that ore veins are drawn where the rules say they are: looks straight at each
## seam and compares its brightness with the rock on either side.
func _initialize() -> void:
	root.size = Vector2i(400, 400); await process_frame
	var sim := Sim.new(); var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR
	root.add_child(env); var cam := Camera3D.new(); cam.fov = 22; root.add_child(cam); cam.make_current()
	var bad := 0; var n := 0
	for id: int in [0, 1, 3]:
		var r := sim.rocks[id]; r.known = 2; r.spin = Vector3.ZERO; sim.pos = r.pos; r.y = 0.0; sim.heading = 0.0
		var v := RockView.new(); v.setup(r); root.add_child(v)
		var t := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t < 1800: v.follow(sim, 0.1); await process_frame
		for s: Dictionary in r.seams:
			var p: Vector3 = RockShape.variant(r.shape).surface(s.dir) * r.radius
			cam.position = p * 1.0 + (p.normalized()) * 90.0; cam.look_at(p, Vector3.UP if absf(p.normalized().y) < 0.9 else Vector3.RIGHT)
			for k in 3: await process_frame
			await RenderingServer.frame_post_draw
			var img := root.get_texture().get_image(); var mid := 0.0; var out := 0.0
			var c := img.get_size() / 2
			for x in range(-20, 20, 4):
				for y in range(-20, 20, 4):
					mid += img.get_pixel(c.x + x, c.y + y).get_luminance()
					out += img.get_pixel(c.x + x - 190, c.y + y).get_luminance() + img.get_pixel(c.x + x + 190, c.y + y).get_luminance()
			n += 1
			if mid < 1.0 or mid < out / 2.0: bad += 1; print("vein not drawn at its place: rock ", id, " ", mid, " vs ", out / 2.0)
		v.queue_free()
	print("VEINS %d checked, %d wrong" % [n, bad]); quit(1 if bad else 0)
