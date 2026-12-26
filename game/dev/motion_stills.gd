extends "res://dev/mill_stills.gd"
## What moves, frame after frame, so that it can be judged as it moves and not from one lucky picture: the cutter in steel, the
## ship eating a motor, a lead dropped and dragged, the great wheels turning, and the long fire catching. AAD_SANDBOX=1 SHOTS=<folder> [ONLY=cut,eat,lead,wheels,fire] godot -s dev/motion_stills.gd
const FRAMES := 6

func _wanted(what: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or what in only.split(",")
func _look_from(at: Vector3, to: Vector3) -> void: g.body.position = at; g.body.velocity = Vector3.ZERO; g._was_at = at; var d := to - at - Vector3(0, MillGame.EYE, 0); g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length())
func _key(code: Key, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = code; e.keycode = code; e.pressed = down; Input.parse_input_event(e)


## Six frames, `gap` apart, laid out two by three.
func _strip(name: String, gap: int, each := Callable()) -> void:
	var sheet := Image.create(1920, 1620, false, Image.FORMAT_RGB8)
	for k in FRAMES:
		for n in gap:
			if each.is_valid(): each.call()
			await process_frame
		await RenderingServer.frame_post_draw; var i := root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); i.resize(960, 540, Image.INTERPOLATE_LANCZOS); sheet.blit_rect(i, Rect2i(0, 0, 960, 540), Vector2i(k % 2 * 960, k / 2 * 540))
	sheet.save_png("%s/motion-%s.png" % [OS.get_environment("SHOTS"), name]); print(name)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(40); g.sim.plug(0, 1, "balcony", 0); for n in 2: give("pilot", "Canister")
	g.sim.lever("pilot"); join("pilot", "grinder"); join("grinder", "printer"); g.sim.lever("grinder"); g.sim.armed = true; join("printer", "hall"); give("hall", "PartFuse"); g.sim.lever("hall"); run(1); g.sim.events.clear(); await wait(420); g.hud.title = ""; g.playing = true
	if _wanted("lead"):
		_look_from(Vector3(-10.6, 0.05, 12.6), Vector3(-8.2, 0.3, 15.4)); var c := g.sim.new_cable("power", 15.0); g.sim.plug(c, 0, "pilot", g.sim.free_port("pilot")); g.sim.cables[c].ends[1].at = Vector3(-8.7, 1.5, 14.7); g._string(c); await _strip("lead-falls", 7)
		await wait(200); await _strip("lead-lies", 6); var r: MillRope = g.ropes[c]; var s := {"at": r.at[-1] + Vector3(0, 0.9, 0)}; await _strip("lead-dragged", 8, func() -> void: s.at += Vector3(0.05, 0, -0.012); r.hold(1, Transform3D(Basis(Vector3.UP, PI * 0.5), s.at)))
		r.hold(1, null)
	if _wanted("cut"):
		_look_from(Vector3(-1.9, 0.05, 20.3), Vector3(-5.2, 0.9, 17.4)); await wait(30); _key(KEY_Q, true); await wait(70); await _strip("cut", 5); await wait(10); print("cut held: ", g._cutting); _key(KEY_Q, false)
	if _wanted("eat"):
		var n := g.sim.add("JunkMotor", Vector3(-17.2, 0.7, 28.1)); g._embody(n); _look_from(Vector3(-15.4, 0.05, 28.6), Vector3(-20.6, 2.3, 27.9)); var t := 0
		while g.view.bays[0]._gone() < 0.12 and t < 2400: await wait(1); t += 1
		await _strip("eat", 9)
	if _wanted("wheels") or _wanted("fire"):
		var s := g.sim; s.wheels.hatch = 1.0; for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
		join("cradle", "bearings"); s.on.bearings = true; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.wheels.loose = [1.0, 1.0, 1.0]; s.wheels.held = [0.9, 0.9, 0.9]; await wait(20); s.on.wheels = true; _look_from(Vector3(3.6, -8.95, 146.4), Vector3(-1.4, -7.6, 138.6)); await wait(40)
		if _wanted("wheels"): await _strip("wheels", 4)
		_look_from(Vector3(4.1, -8.95, 149.4), Vector3(4.1, -7.7, 153.0)); await _strip("door", 60)
		s.fire.cover = 1.0; s.fire.air = 0.0; s.fire.cold.fill(1.0); s.fitted.lead = true; s.fitted.coldline = true; _look_from(MillFire.AT + Vector3(3.9, 0.05, -2.4), MillFire.AT + Vector3(1.0, 2.6, -12.0)); await wait(60); print("struck ", s.lever("strike")); await wait(60); await _strip("catches", 9); await _strip("stands", 70)
	quit()
