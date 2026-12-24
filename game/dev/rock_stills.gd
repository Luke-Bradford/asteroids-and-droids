extends "res://dev/mill_stills.gd"
## Pictures of outside as it is played: the deck along the hull, the rocks adrift, the beam, the sight.
## SHOTS=<folder> [ONLY=..] godot -s dev/rock_stills.gd

func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; var t := Time.get_ticks_msec(); g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	print("ready in %d ms" % (Time.get_ticks_msec() - t)); await wait(40); g.hud.title = ""; var s := g.sim; s.port = 1.0
	for id: String in ["lance", "intake"]: s.on[id] = true
	await shot("r0-hall", Vector3(-9.8, 8, 14.0), Vector3(22.0, 5.0, 44.0)); await shot("r1-through", Vector3(16.5, 0, 20.0), Vector3(30.0, 1.6, 20.6)); await shot("r2-step", Vector3(23.4, 0.05, 20.0), Vector3(117.0, 14.0, 44.0)); await shot("r3-along", Vector3(24.6, 0.05, 16.0), Vector3(24.0, 1.6, 44.0))
	await shot("r4-back", Vector3(25.6, 0.05, 40.0), Vector3(21.0, 3.0, 20.0)); await shot("r5-throat", Vector3(25.8, 0.05, 37.4), Vector3(21.7, 4.0, 45.0)); await shot("r6-down", Vector3(26.0, 0.05, 47.0), Vector3(29.0, -6.0, 60.0)); await shot("r7-fore", Vector3(25.4, 0.05, 30.0), Vector3(80.0, 30.0, 240.0)); await shot("r8-end", Vector3(24.4, 0.05, 51.0), Vector3(24.0, 1.6, 60.0))
	print("fps ", Performance.get_monitor(Performance.TIME_FPS)); quit()
