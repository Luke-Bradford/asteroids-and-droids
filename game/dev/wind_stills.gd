extends "res://dev/mill_stills.gd"
## The arms at a wheel, picture after picture, so that the going round can be looked at.
## AAD_SANDBOX=1 SHOTS=<folder> godot -s dev/wind_stills.gd

func _key(on: bool) -> void: var e := InputEventKey.new(); e.keycode = KEY_E; e.physical_keycode = KEY_E; e.pressed = on; Input.parse_input_event(e)

func _initialize() -> void:
	root.size = Vector2i(1200, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.sim.flags.gap = true; g.sim.flags.crewlock = true; await wait(50); g.hud.title = ""; g.hud.quiet = true
	for row: Array in [["in", 1, Vector3(0.05, 0, 0.95)], ["side", 3, Vector3(-0.45, 0, 0.80)]]:
		var k: int = row[1]; var turn := Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[k][1])); var at := (MillLock.WHEELS[k][0] as Vector3) + turn * (row[2] as Vector3)
		await shot("w-" + row[0], at, MillLock.grip(k), 40); _key(true); await wait(20); print("winding ", g.winding); var from := g.sim.time
		for n in 12:
			while g.sim.time < from + n * 0.17: await process_frame
			await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/wind-%s-%02d.png" % [OS.get_environment("SHOTS"), row[0], n])
		_key(false); await wait(10)
	quit()
