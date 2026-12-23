extends SceneTree
## Frames a second in the heaviest views at the quality in AAD_QUALITY. Takes about 12 seconds.
func _initialize() -> void:
	root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await process_frame
	var g := (load("res://main.tscn") as PackedScene).instantiate() as Main; root.add_child(g); g._resume()
	g.sim.restart_reactor(); g.sim.wake(1); g.sim.wake(2)
	for id in Sim.SYSTEMS: g.sim.condition[id] = 100.0
	g._power = 1.0; g._seen = g.sim.sight(); g.sim.scan()
	if OS.has_environment("FULL"): g.sim.hold.merge({"iron": 60.0, "nickel": 40.0, "crystal": 20.0}, true)
	var out: Array[String] = []
	for v: Array in [["corridor", Vector2(0, 21.6), 0.0], ["hold", Vector2(0, 24.2), PI], ["chair", null, 0], ["mining", null, 2], ["forge", Vector2(-2.6, 16.0), 0.9], ["link-droids", Vector2(-2.6, 16.0), 0.9], ["link-helm", Vector2(-2.6, 16.0), 0.9]]:
		if v[1] != null: g.mode = Main.Mode.WALK; g.me().at = v[1]; g.me().facing = v[2]; g._place_player(); g.linked = false
		else:
			g.sit()
			if v[0] == "mining": g.focus(2)
		if (v[0] as String).begins_with("link"): g.sim.flags["seated"] = true; g.open_link(); g.focus(0 if v[0] == "link-droids" else 3)
		for k in 40: await process_frame
		var t := Time.get_ticks_usec(); var n := 0
		while Time.get_ticks_usec() - t < 1800000: await process_frame; n += 1
		out.append("%s %d (%.1fM)" % [v[0], n * 1000000 / (Time.get_ticks_usec() - t), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
	# Parked off a rock: working out its surface, lit, measured, and cut. The slowest single frame matters most here.
	g.linked = false; g.sit(); g.focus(2); var f := g.sim.field; f.set_course(0); f.wait = true
	for id: String in Sim.POWERED: g.sim.power[id] = 2
	for k in 3000:
		f.step(0.05, g.sim.gear())
		if f.holding == 0: break
	f.wait = false; g.stations[2].call("point_at_target")
	for name: String in ["rock-arrive", "rock-lamps", "rock-lidar", "rock-cut"]:
		f.lamps = name != "rock-arrive"; f.lidar = name == "rock-lidar"; f.target = 0; var toward := f.to_ship(f.place(f.rocks[0])).normalized()
		var t := Time.get_ticks_usec(); var n := 0; var worst := 0; var last := t
		while Time.get_ticks_usec() - t < 3000000:
			if name == "rock-cut": g.stations[2].pointer = Vector2(-1, -1); f.fire(toward, true); f.heat = 0.3; f._cut(0.016, 1.0, false); g.space._show_beams(f)
			await process_frame; n += 1; var now := Time.get_ticks_usec(); worst = maxi(worst, now - last); last = now
		out.append("%s %d, slowest frame %.0f ms" % [name, n * 1000000 / (Time.get_ticks_usec() - t), worst / 1000.0])
	print("QUALITY ", OS.get_environment("AAD_QUALITY"), " fps: ", ", ".join(out)); quit()
