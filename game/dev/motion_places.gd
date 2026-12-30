extends "res://tests/deep_play.gd"
## Places seen while something moves: walking the common room, the sun going round the homes, Long Tom turning, the pot, a droid along the ice.
## Six frames a strip, each the middle of the screen at its full size, so that what crawls, swims or jumps shows from one to the next.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=commons,homes,tom,pour,ice,house,forty,ring] godot --path game -s dev/motion_places.gd
const FRAMES := 6
const CROP := Vector2i(960, 540)

func _wanted(what: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or what in only.split(",")
func _set_at(from: Vector3, to: Vector3) -> void: g.body.position = from; g.body.velocity = Vector3.ZERO; g._was_at = from; var d := to - from - Vector3(0, MillGame.EYE, 0); g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4)


## From one place to another over so many frames, looking from one point to another, with a picture every so often.
func _strip(name: String, a: Vector3, b: Vector3, look_a: Vector3, look_b: Vector3, gap := 4, each := Callable()) -> void:
	_set_at(a, look_a); await frames(90); var sheet := Image.create(CROP.x * 2, CROP.y * 3, false, Image.FORMAT_RGB8); var all := FRAMES * gap; var n := 0
	for k in FRAMES:
		for j in gap:
			n += 1; var t := n / float(all); _set_at(a.lerp(b, t), look_a.lerp(look_b, t)); if each.is_valid(): each.call()
			await process_frame
		await RenderingServer.frame_post_draw; var i := root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); sheet.blit_rect(i, Rect2i((i.get_size() - CROP) / 2, CROP), Vector2i(k % 2 * CROP.x, k / 2 * CROP.y))
	sheet.save_png("%s/motion-%s.png" % [OS.get_environment("SHOTS"), name]); print(name)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; await frames(20); g.dread.wait = 9999.0; g.eye.tune(0.0, 0); g.hud.quiet = true; g.hud.visible = false
	for f: String in ["hall", "commons", "shoot", "row", "door", "under", "gallery", "balcony", "ground", "ended", "lit", "sailed", "board", "cold", "kettle", "rock", "moved", "gap", "crewlock", "home", "homes", "yards"]: s.flags[f] = true
	var hide := func() -> void: for m: Node3D in g.arms.get_children(): m.visible = false
	var z := MillView.CREW
	if _wanted("commons"):
		s.plug(0, 1, "balcony", 0); s.open = 1.0; s.on.commons = true; _burning(); s.power.solve(s); await frames(60); hide.call()
		await _strip("commons-floor", Vector3(-3.0, 0.05, z + 14.0), Vector3(-3.0, 0.05, z + 15.4), Vector3(-2.0, 0, z + 19.0), Vector3(-2.0, 0, z + 20.4)); await _strip("commons-turn", Vector3(-4.6, 0.05, z + 3.2), Vector3(-4.6, 0.05, z + 3.2), Vector3(-1.0, 3.0, z + 27), Vector3(2.0, 3.0, z + 26))
	if _wanted("homes"):
		await put(MillHome.at(2.9, -3.6, 0.1)); await frames(60); hide.call(); s.turn.angle = TAU * 0.08; var on := func() -> void: s.turn.angle += TAU / 240.0
		s.turn.fast = 0.0; await _strip("homes-sun", MillHome.at(4.9, 4.2), MillHome.at(4.9, 4.2), MillHome.at(9.4, -3.4, 0.6), MillHome.at(9.4, -3.4, 0.6), 2, on); await _strip("homes-walk", MillHome.at(-4.4, 0.4), MillHome.at(-5.8, 0.4), MillHome.at(-15.0, 0.0, 1.2), MillHome.at(-16.4, 0.0, 1.2))
	if _wanted("tom") or _wanted("pour"):
		s.voyage.here = "yards"; s.voyage.bound = "yards"; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.power.solve(s); s.turn.fast = 0.0; await idle(0.5)
		if _wanted("tom"):
			await put(Vector3(24.4, 0.05, 40.0)); hide.call(); var turns := func() -> void: s.turn.angle += TAU / 1440.0
			await _strip("tom-mouth", Vector3(24.4, 0.05, 40.0), Vector3(24.4, 0.05, 40.0), MillTurn.PLACE, MillTurn.PLACE, 6, turns); var way := (Vector3(24.4, 1.5, 40.0) - MillTurn.PLACE).normalized(); var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye)
			eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = 72.0; eye.position = MillTurn.PLACE + way * 110.0; eye.look_at(MillTurn.PLACE); eye.make_current()
			await _strip("tom-line", Vector3(24.4, 0.05, 40.0), Vector3(24.4, 0.05, 40.0), MillTurn.PLACE, MillTurn.PLACE, 6, turns); g.camera.make_current(); eye.queue_free()
		if _wanted("pour"):
			var p := MillTurn.STILL; await put(p + Vector3(5.6, -121.95, 3.6)); hide.call(); s.turn.angle = 2.6; var turns := func() -> void: s.turn.angle += TAU / 720.0
			await _strip("pour-pot", p + Vector3(5.6, -121.95, 3.6), p + Vector3(5.6, -121.95, 3.6), p + Vector3(2.35, -121.0, 0), p + Vector3(2.35, -121.0, 0), 4, turns); await _strip("pour-walk", p + Vector3(-12.5, -121.95, 8.5), p + Vector3(-11.3, -121.95, 8.0), p + Vector3(6, -120.4, -4), p + Vector3(7, -120.4, -4))
	if _wanted("ice"):
		s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.belt.off = s.voyage.rocks(); await _late(); _plant(); _burning(); s.on.intake = true; s.power.solve(s); s.worn.append(MillMap.COAT); s.kettle.leaf[0] = 0.0; s.kettle.leaf[1] = 1.0; g.hud.visible = false; var m := MillLongWay.MID; var k := MillKettle.AT
		await put(k + Vector3(12.0, 0.05, m + 0.5)); await idle(1.0); hide.call()
		await _strip("ice-near", k + Vector3(12.0, 0.05, m + 0.5), k + Vector3(13.0, 0.05, m + 0.3), k + Vector3(16.6, 0.9, m), k + Vector3(16.6, 0.9, m)); await _strip("ice-turn", k + Vector3(13.0, 0.05, m + 0.4), k + Vector3(13.0, 0.05, m + 0.4), k + Vector3(16.6, 0.9, m - 0.9), k + Vector3(16.6, 0.9, m + 0.9))
	if _wanted("house"):
		var h := MillGate.AT; await put(MillGate.WAKES); await frames(90); hide.call()
		await _strip("house-bars", h + Vector3(0.6, 0.05, -3.0), h + Vector3(2.0, 0.05, -3.0), h + Vector3(-1.2, 2.0, 3.0), h + Vector3(0.2, 2.0, 3.0)); await _strip("house-reed", h + Vector3(-2.2, 0.05, -4.6), h + Vector3(-2.2, 0.05, -3.4), h + Vector3(-1.3, 3.4, 2.0), h + Vector3(-1.3, 3.4, 2.0))
		await _strip("house-hoop", h + Vector3(-1.4, 0.05, -3.2), h + Vector3(-3.0, 0.05, -3.2), h + Vector3(-2.2, 0.7, -1.6), h + Vector3(-2.2, 0.7, -1.6)); await _strip("house-roof", h + Vector3(-4.0, 0.05, -5.4), h + Vector3(-4.0, 0.05, -5.4), h + Vector3(1.0, 9.5, 2.0), h + Vector3(3.0, 9.5, 1.0)); await _strip("house-gallery", h + Vector3(-3.0, 5.05, 4.0), h + Vector3(-1.8, 5.05, 4.0), h + Vector3(1.0, 6.0, 8.0), h + Vector3(2.0, 6.0, 8.0))
	if _wanted("forty"):
		var f := s.forty; f.trust = MillForty.OPENS; f.weld = 1.0; f.open = 1.0; f.up = 1; s.flags.forty = true; var r := MillFortyRoom.AT; await put(r + Vector3(-0.5, 0.05, 1.4)); await frames(120); hide.call(); g.lamp.visible = false
		await _strip("forty-walk", r + Vector3(-0.3, 0.05, 1.2), r + Vector3(-0.3, 0.05, 2.6), r + Vector3(0.1, 1.1, 9.0), r + Vector3(0.1, 1.1, 10.4)); await _strip("forty-beds", r + Vector3(0.3, 0.05, 6.2), r + Vector3(0.3, 0.05, 7.4), r + Vector3(-3.2, 1.05, 8.6), r + Vector3(-3.2, 1.05, 9.8))
		await _strip("forty-table", r + Vector3(0.35, 0.05, 1.9), r + Vector3(0.6, 0.05, 1.7), r + Vector3(1.5, 0.8, 3.1), r + Vector3(1.5, 0.8, 3.1)); await _strip("forty-lines", r + Vector3(0.7, 0.05, 5.3), r + Vector3(0.7, 0.05, 6.5), r + Vector3(-3.5, 2.75, 7.0), r + Vector3(-3.5, 2.75, 8.2))
	if _wanted("ring"):
		s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; s.belt.off = s.voyage.rocks(); s.flags.gate = true; var a := MillGate.AT; await put(a + Vector3(-33, -56.95, 86.2)); await frames(120); hide.call(); g.lamp.visible = false
		await _strip("ring-walk", a + Vector3(-33.0, -57.0, 86.2), a + Vector3(-31.4, -57.0, 86.2), a + Vector3(8, -55.0, 90.5), a + Vector3(9.6, -55.0, 90.5)); await _strip("ring-yard", a + Vector3(-20, -21.6, 28), a + Vector3(-20, -23.0, 30), a + Vector3(10, -36, 70), a + Vector3(10, -36, 70)); await _strip("ring-window", a + Vector3(0.6, 5.0, 7.0), a + Vector3(1.6, 5.0, 7.0), a + Vector3(-40, -10, 150), a + Vector3(-40, -10, 150))
		s.gate.ring.along = 30.0; s.gate.ring.kelvin = 120.0; await frames(60); await _strip("ring-push", a + Vector3(-7.0, -57.0, 86.2), a + Vector3(-6.0, -57.0, 86.2), a + Vector3(6, -56, 90), a + Vector3(7, -56, 90), 4, func() -> void: s.gate.ring.along += 1.0 / 24.0); await _strip("ring-far", a + Vector3(-70, 10, 20), a + Vector3(-70, 10, 22), a + Vector3(0, 20, 170), a + Vector3(0, 20, 170))
	quit()
