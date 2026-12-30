extends "res://tests/deep_play.gd"
## The Sitter as it moves, eight frames to a strip: waking on its stool, getting up off it, walking, taking a wrist, one knock at the welded door; and what it
## costs the graphics card to have it in view. With others at the same card, go by the quickest.
## AAD_SANDBOX=1 AAD_QUALITY=1 SHOTS=<folder> [ONLY=sits,rises,front,side,back,takes,knocks,near,cost] [EYE=0] godot --disable-vsync -s dev/nurse_strip.gd
const AT := MillParasol.AT
const FRAMES := 8
const CROP := Vector2i(480, 540)
## Where it walks for a picture: up the aisle of the ward, past the light.
const AISLE := Vector3(39.7, 0, -9.0)
const DOOR := Vector3(0.74, 0, 157.32)

func _wanted(what: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or what in only.split(",")
func _eye(from: Vector3, to: Vector3) -> void: g.body.position = from - Vector3(0, MillGame.EYE, 0); g.body.velocity = Vector3.ZERO; g._was_at = g.body.position; var d := to - from; g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4)


## So many frames of it, `every` seconds apart. `each` is told how many seconds in it is, before every picture drawn.
func _strip(name: String, every: float, each: Callable) -> void:
	each.call(0.0); g.nurse._stride = 0.0
	var sheet := Image.create(CROP.x * 4, CROP.y * 2, false, Image.FORMAT_RGB8); var t := 0.0; var n := 0
	while n < FRAMES:
		await process_frame; t += root.get_process_delta_time(); each.call(t)
		if t < every * (n + 1): continue
		await RenderingServer.frame_post_draw; var i := root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); sheet.blit_rect(i, Rect2i((i.get_size() - CROP) / 2, CROP), Vector2i(n % 4 * CROP.x, n / 4 * CROP.y)); n += 1
	sheet.save_png("%s/strip-%s.png" % [OS.get_environment("SHOTS"), name]); print(name)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; var n := s.parasol.nurse; await _late(); g.dread.wait = 9999.0; g.hud.title = ""; g.hud.quiet = true; g.hud.visible = false
	if OS.get_environment("EYE") == "0": g.eye.tune(0.0, 0)
	s.parasol.door = 1.0; s.parasol.held = true; s.parasol.glare.turn = fposmod(atan2(-6.0, 41.0), TAU); s.parasol.glare.rate = 0.0; s.parasol.glare.brake = 1.0; s.parasol.sitter.awake = true
	_eye(AT + Vector3(39.9, 1.5, -16.0), AT + MillNurse.STANDS + Vector3(0, 0.9, 0)); await idle(1.5); for m: Node3D in g.arms.get_children(): m.visible = false
	n.took = true
	if _wanted("sits"): # as it is found, and as it comes back: its head, and then its hands
		var w := s.parasol.sitter; w.awake = false; n.what = MillNurse.COLD; g.nurse._up = 0.0
		var wakes := func(t: float) -> void:
			n.what = MillNurse.COLD; w.awake = false
			for k in MillSitter.PARTS: w.warm[k] = lerpf(MillSitter.GIVES, MillSitter.LIMBS, clampf(t / 2.4, 0.0, 1.0))
			_eye(AT + Vector3(40.0, 1.35, -17.6), AT + Vector3(41.35, 0.72, -19.3))
		await _strip("sits", 0.35, wakes)
		w.awake = true
	n.what = MillNurse.WAITS
	if _wanted("rises"):
		g.nurse._up = 0.0; var up := func(t: float) -> void: _eye(AT + Vector3(40.0, 1.35, -17.2), AT + Vector3(41.2, 0.85, -19.3)); n.since = 0.0; if t == 0.0: g.nurse._up = 0.0
		await _strip("rises", 0.42, up)
	g.nurse._up = 1.0
	# It walks towards -z at the pace it keeps when it is led.
	for v: Array in [["front", Vector3(0.35, 1.25, -2.3)], ["side", Vector3(-2.2, 1.25, -0.1)], ["back", Vector3(0.9, 1.45, 1.9)]]:
		if _wanted(v[0]): await _strip(v[0], MillNurseBody.STRIDE / MillNurse.PACE / FRAMES, func(t: float) -> void: n.what = MillNurse.WAITS; n.at = AT + AISLE + Vector3(0, 0, -t * MillNurse.PACE); n.yaw = 0.0; _eye(n.at + v[1], n.at + Vector3(0, 0.95, 0)))
	n.at = AT + AISLE; n.yaw = 0.0
	if _wanted("takes"): await _strip("takes", 0.16, func(t: float) -> void: n.what = MillNurse.HOLDS if t > 0.1 else MillNurse.WAITS; n.who = 0; n.counts = 0.0; n.at = AT + AISLE; n.yaw = 0.0; n._trail.clear(); _eye(n.at + Vector3(0.35, 1.5, -1.75), n.at + Vector3(0.05, 1.0, 0)))
	n.who = -1
	n.what = MillNurse.WAITS
	if _wanted("cost"): await _cost(n)
	if _wanted("knocks") or _wanted("near"):
		s.voyage.here = MillVoyage.INNER; s.voyage.bound = MillVoyage.INNER; for f: String in ["commons", "shoot", "ended", "lit", "board", "cold", "kettle", "bright", "sailed", "row", "door", "hauler", "rock", "moved"]: s.flags[f] = true
		s.on.commons = true; s.power.solve(s); n.home = true; n.gone = MillNurse.long(); n.at = DOOR; n.yaw = PI; n.what = MillNurse.KNOCKS; n.since = 0.0; _eye(Vector3(-1.2, 1.55, 154.6), DOOR + Vector3(0, 1.1, 0)); await idle(2.0)
		if _wanted("knocks"): # one knock, from beside it and along the door: drawn back, and landed
			var knocks := func(t: float) -> void:
				_eye(DOOR + Vector3(-1.15, 1.45, 0.02), DOOR + Vector3(-0.10, 1.25, 0.30)); n.what = MillNurse.KNOCKS; n.since = 0.1; n._beat = 0
				if t == 0.0: g.nurse._fist = 1.0; g.nurse._next = 0.44
			await _strip("knocks", 0.065, knocks)
		if _wanted("near"): n.what = MillNurse.STAYS; n.since = 0.0; await idle(2.0); await _strip("near", 0.1, func(_t: float) -> void: _eye(DOOR + Vector3(-0.75, 1.55, -0.45), DOOR + Vector3(0.1, 1.25, 0.3)))
	quit()


## Walking, so that its blanket is laid afresh every frame, filling most of the picture; and the same without it.
func _cost(n: MillNurse) -> void:
	root.size = Vector2i(1920, 1080); RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); var got := [[], []]; var cpu := [[], []]; var t := 0.0
	for k in 24:
		g.nurse.model.visible = k % 2 == 0
		for f in 50:
			await process_frame; t += 1.0 / 60.0; n.at = AT + AISLE + Vector3(0, 0, sin(t * 2.0) * 0.5); n.yaw = 0.0; _eye(AT + AISLE + Vector3(0.3, 1.2, -1.9), AT + AISLE + Vector3(0, 0.95, 0))
			if f >= 10: got[k % 2].append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())); cpu[k % 2].append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu())
	for l: Array in got + cpu: l.sort()
	for k in 2: print("quality %d, %s it: middle %.2f ms, a tenth of them under %.2f ms; processor %.2f ms" % [g.settings.quality, ["with", "without"][k], got[k][got[k].size() / 2], got[k][got[k].size() / 10], cpu[k][cpu[k].size() / 2]])
	g.nurse.model.visible = true; root.size = Vector2i(1600, 900)
