extends "res://dev/mill_stills.gd"
## Pictures of the rock side as it is played. SHOTS=<folder> [ONLY=..] godot -s dev/rock_stills.gd

func key(code: Key, down: bool) -> void: var e := InputEventKey.new(); e.keycode = code; e.physical_keycode = code; e.pressed = down; Input.parse_input_event(e)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; var t := Time.get_ticks_msec(); g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	print("ready in %d ms" % (Time.get_ticks_msec() - t)); await wait(40); g.hud.title = ""
	await shot("r0-first", Vector3(-9.8, 8, 4.0), Vector3(12.0, 5.0, 44.0)); await shot("r1-breach", Vector3(9.5, 0, 48.0), Vector3(19.0, 3.4, 44.0)); await shot("r1b-foot", Vector3(10.6, 0, 44.6), Vector3(15.0, 0.6, 43.8)); await shot("r2-port", Vector3(11.0, 0, 25.5), Vector3(19.0, 2.0, 20.5))
	g.sim.port = 1.0; await shot("r3-through", Vector3(16.5, 0, 20.0), Vector3(30.0, 1.4, 21.0)); await shot("r4-out", Vector3(24.6, -0.2, 20.4), Vector3(37.0, 3.4, 32.0)); await shot("r5-jaw", Vector3(30.5, -0.2, 22.0), Vector3(27.0, 9.0, 36.0)); await shot("r6-hull", Vector3(34.0, 0.4, 30.0), Vector3(22.0, 6.0, 20.0))
	await shot("r7-drift", Vector3(37.5, 0.0, 30.6), Vector3(50.0, 1.4, 37.0)); await shot("r8-chamber", Vector3(48.4, 0.0, 37.0), Vector3(54.0, 1.4, 39.6)); await shot("r9-long", Vector3(29.0, 1.2, 56.0), Vector3(30.0, 5.0, 20.0))
	g.sim.worn.assign(["PartDrill", "PartSounder"]); g._dress(); await shot("ra-worn", Vector3(33.0, 0.0, 24.0), Vector3(38.0, 1.6, 24.0))
	key(KEY_Q, true); await wait(150); await shot("rb-dig", Vector3.INF, Vector3.INF); key(KEY_Q, false); g.rock.listen(g.camera.position); await wait(110); await shot("rc-listen", Vector3.INF, Vector3.INF)
	print("fps ", Performance.get_monitor(Performance.TIME_FPS)); quit()
