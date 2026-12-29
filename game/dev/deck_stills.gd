extends "res://tests/deep_play.gd"
## Pictures of the Parasol's deck from a droid's eye, with the shaft on what is looked at and off it, and of the shade from below and from hands' reach.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a,b] [PLAIN=1] godot --path game -s dev/deck_stills.gd      PLAIN: without the droid's eye, to measure

## Name, how far round the shaft lies in degrees, where the feet are (or the eye, when nothing is under it), and what is looked at.
const VIEWS := [
	["a-arrives", 0.0, Vector3(6.9, 0.05, -15.5), Vector3(0.6, 3.0, 0)], ["b-stem", 0.0, Vector3(3.0, 0.05, -4.6), Vector3(0.1, 2.75, 0)], ["c-lever", 0.0, Vector3(2.6, 0.05, -3.7), Vector3(1.55, 1.0, -1.7)], ["d-mast", 0.0, Vector3(4.4, 0.05, -5.6), Vector3(0, 8.0, 0)],
	["e-rail", -12.0, Vector3(18.4, 0.05, -8.0), Vector3(27.0, 0.8, 1.0)], ["f-side-lit", 0.0, Vector3(24.0, 0.05, -14.0), Vector3(33.0, 0.6, 4.0)], ["g-side-dark", 180.0, Vector3(24.0, 0.05, -14.0), Vector3(33.0, 0.6, 4.0)],
	["h-alcove", -14.0, Vector3(31.2, 0.05, -8.4), Vector3(35.4, 1.1, -11.6)], ["i-door-lit", 24.0, Vector3(31.4, 0.05, 11.9), Vector3(36.0, 1.35, 15.2)], ["j-door", 180.0, Vector3(33.3, 0.05, 14.2), Vector3(36.0, 1.45, 15.0)], ["k-trolley", -14.0, Vector3(29.3, 0.05, -5.6), Vector3(26.9, 0.7, -8.2)],
	["l-linen-blade", -44.29, Vector3(15.6, 0.05, -16.2), Vector3(20.6, 0.75, -21.5)], ["m-racks", -44.29, Vector3(17.1, 0.05, -22.6), Vector3(14.6, 1.35, -25.4)], ["n-racks-dark", 180.0, Vector3(16.2, 0.05, -22.9), Vector3(18.0, 1.3, -25.4)], ["o-linen-out", 0.0, Vector3(10.2, 0.05, -9.0), Vector3(17.0, 1.4, -15.0)],
	["p-lock", 0.0, Vector3(4.9, 0.05, -13.6), Vector3(8.0, 1.1, -18.0)], ["q-shade", 0.0, Vector3(24.0, 0.05, -4.0), Vector3(27.0, 60.0, 4.0)], ["r-shade-wide", 30.0, Vector3(17.0, 0.05, 8.0), Vector3(0.0, 44.0, 0.0)],
	["s-tear", 0.0, Vector3(20.6, 57.9, -1.9), Vector3(22.6, 60.0, 0.3)], ["t-tear-along", 0.0, Vector3(27.0, 58.3, -3.4), Vector3(33.0, 60.3, -6.3)], ["u-head", 0.0, Vector3(3.6, 56.2, 2.6), Vector3(0, 58.6, 0)], ["v-back", 0.0, Vector3(-13.0, 57.8, 6.0), Vector3(-24.0, 60.0, 2.0)],
]


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	await frames(20); g.dread.wait = 9999.0; await _late(); if OS.has_environment("PLAIN"): g.eye.tune(0.0, 2)
	var only := OS.get_environment("ONLY").split(",", false); var glare := g.sim.parasol.glare; g.sim.worn.append(MillMap.COAT); var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye)
	await put(MillParasolRoom.WAKES); await idle(1.0)
	for v: Array in VIEWS:
		if not only.is_empty() and not (v[0] as String).get_slice("-", 0) in only: continue
		glare.turn = fposmod(deg_to_rad(v[1]), TAU); glare.rate = 0.0; glare.brake = 1.0; g.sim.parasol.held = true; var at: Vector3 = MillParasol.AT + v[2]; var to: Vector3 = MillParasol.AT + v[3]
		g.camera.make_current()
		if (v[2] as Vector3).y < 1.0: await put(at); await face(to); await face(to); await idle(0.6)
		else: # Nothing holds one up there but hands: the eye is set by itself, and the droid's own lamp with it.
			await put(at - Vector3(0, 0.6, 0)); await face(to); await frames(10); eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = g.camera.fov; eye.position = at; eye.look_at(to); eye.make_current()
		g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
		await _taken(v[0])
	quit()


func _taken(name: String) -> void:
	await frames(30); var rid := root.get_viewport_rid(); var took: Array[float] = []
	for k in 12: await process_frame; took.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
	took.sort(); var see := func(what: RenderingServer.ViewportRenderInfo) -> int: return RenderingServer.viewport_get_render_info(rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what) + RenderingServer.viewport_get_render_info(rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, what)
	print("%s: card %.2f ms, %d thousand triangles, %d draws, eye %s" % [name, took[took.size() / 2], see.call(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000, see.call(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), (g.camera.position - MillParasol.AT).snapped(Vector3.ONE * 0.01)])
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])
