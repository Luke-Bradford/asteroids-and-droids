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
	var out: Array[String] = []
	for v: Array in [["corridor", Vector2(0, 21.6), 0.0], ["hold", Vector2(0, 24.2), PI], ["chair", null, 0], ["mining", null, 2]]:
		if v[1] != null: g.mode = Main.Mode.WALK; g.me().at = v[1]; g.me().facing = v[2]; g._place_player()
		else:
			g.sit()
			if v[0] == "mining": g.focus(2)
		for k in 40: await process_frame
		var t := Time.get_ticks_usec(); var n := 0
		while Time.get_ticks_usec() - t < 1800000: await process_frame; n += 1
		out.append("%s %d" % [v[0], n * 1000000 / (Time.get_ticks_usec() - t)])
	print("QUALITY ", OS.get_environment("AAD_QUALITY"), " fps: ", ", ".join(out)); quit()
