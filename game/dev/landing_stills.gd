extends SceneTree
## Pictures of the landing at the head of the stair, near and far, dark and lit, and what it costs to draw.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot --disable-vsync -s dev/landing_stills.gd
var g: MillGame


func wait(n: int) -> void: for k in n: await process_frame
func shot(name: String, at: Vector3, to: Vector3) -> void:
	var only := OS.get_environment("ONLY")
	if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	g.body.position = at; g.body.velocity = Vector3.ZERO; g._was_at = at; var d := to - at - Vector3(0, MillGame.EYE, 0); g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length())
	await wait(30); var a := Time.get_ticks_usec(); await wait(40); var ms := (Time.get_ticks_usec() - a) / 40000.0
	print("%s: %.1f ms, card %.1f ms, %d thousand triangles, %d draws" % [name, ms, RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/land-%s.png" % [OS.get_environment("SHOTS"), name])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); await wait(90)
	# The first two of these, and the first with the lamp on, stand where dev/mill_stills.gd stands.
	await shot("a-wake", Vector3(-5.4, 8, 2.6), Vector3(-7.6, 8.4, 3.4)); await shot("b-dark", Vector3(-9.0, 8, 4.4), Vector3(4, 5, 40))
	g.sim.plug(0, 1, "balcony", 0); for k in 10: g.sim.step(0.1)
	await wait(90)
	await shot("d-balcony", Vector3(-7.6, 8, 4.6), Vector3(-13.4, 8.8, 1.4)); await shot("e-back", Vector3(-15.6, 8, 4.7), Vector3(-9.0, 9.0, 1.6)); await shot("f-below", Vector3(-9.0, 0, 13.6), Vector3(-13.4, 7.4, 4.0))
	await shot("g-rail", Vector3(-9.6, 8, 4.1), Vector3(-12.2, 8.5, 5.9)); await shot("h-door", Vector3(-8.4, 8, 3.7), Vector3(-9.05, 9.15, 0.9)); await shot("i-stair", Vector3(-13.3, 8, 4.3), Vector3(-14.2, 6.0, 9.0))
	await shot("j-lamp", Vector3(-11.9, 8, 4.7), Vector3(-14.2, 11.6, 1.6)); await shot("k-panel", Vector3(-11.0, 8, 2.5), Vector3(-11.8, 9.15, 0.7)); await shot("l-far", Vector3(9.4, 8, 4.3), Vector3(4.0, 8.9, 1.0)); quit()
