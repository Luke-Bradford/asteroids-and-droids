extends SceneTree
## Plays the demo through real key presses and mouse clicks in a real window.
## Run: AAD_SANDBOX=1 PART=n godot --path game -s tests/play.gd   for n = 1 to 4. The four
## parts do not depend on each other and can run side by side; without PART all are played.

class ErrorCounter extends Logger:
	var count := 0
	func _log_error(_f: String, _file: String, _line: int, code: String, why: String, _n: bool, type: int, trace: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT or type == ERROR_TYPE_SHADER: count += 1; print("  error: ", code, " ", why, " ", trace[0].format() if trace.size() else "")

var g: Main
var _errors := ErrorCounter.new()
var _failed := 0

func check(ok: bool, what: String) -> bool:
	print("%s %s" % ["ok  " if ok else "FAIL", what])
	if not ok: _failed += 1
	return ok


func key(code: Key, down: bool) -> void:
	var e := InputEventKey.new(); e.physical_keycode = code; e.keycode = code; e.pressed = down; Input.parse_input_event(e)


func tap(code: Key) -> void: key(code, true); await frames(2); key(code, false); await frames(2)
func frames(n: int) -> void: for k in n: await process_frame


func mouse(at: Vector2) -> void:
	var e := InputEventMouseMotion.new(); e.position = at; e.global_position = at; Input.parse_input_event(e)


func button(at: Vector2, down: bool) -> void:
	var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; Input.parse_input_event(e)


func click(at: Vector2) -> void: mouse(at); await frames(2); button(at, true); await frames(2); button(at, false); await frames(3)


## Where in the window a point on a station's screen appears, through the droid's lens.
func on_glass(k: int, pixel: Vector2) -> Vector2:
	if g.linked: return g.hud.panel().position + pixel / Vector2(g.ship.screens[k].viewport.size) * g.hud.panel().size
	var s := g.ship.screens[k]; var uv := pixel / Vector2(s.viewport.size)
	var seen := g.camera.unproject_position(s.global_transform * Vector3((uv.x - 0.5) * s.size.x, (0.5 - uv.y) * s.size.y, 0))
	var size := Vector2(root.size); var want := seen / size - Vector2(0.5, 0.5); var c := want
	for n in 12: c = want / (1.0 + c.length_squared() * 0.07 * (0.5 + g.vision.wear))
	return (c + Vector2(0.5, 0.5)) * size


func press(label: String, nth := 0) -> bool:
	await frames(3)
	var hits := g.stations[g.station]._hot.filter(func(h: Dictionary) -> bool: return h.label == label)
	if hits.size() <= nth: return check(false, "found no working button %s at %s" % [label, Main.STATION_NAMES[g.station]])
	await click(on_glass(g.station, (hits[nth].rect as Rect2).get_center())); return true


func until(what: Callable, seconds: float) -> bool:
	var t := g.sim.time
	while g.sim.time - t < seconds:
		if what.call(): return true
		await process_frame
	return what.call()


## Walk to a place on the ship by holding W and turning toward each corner of the route.
func walk(node: String) -> bool:
	for p in Layout.route(Layout.nearest(g.me().at), node):
		var t := g.sim.time
		key(KEY_W, true)
		while (g.me().at as Vector2).distance_to(p) > 0.25:
			var to: Vector2 = p - g.me().at; g.yaw = atan2(-to.x, -to.y); await process_frame
			if g.sim.time - t > 14.0: key(KEY_W, false); print("  stuck at ", g.me().at, " heading for ", p); return false
		key(KEY_W, false)
	return true


func _initialize() -> void:
	OS.add_logger(_errors); root.title = "OLD DEMO (the bridge), being tested"; await process_frame
	g = (load("res://main.tscn") as PackedScene).instantiate() as Main; root.add_child(g); await frames(8)
	var wake := g.menu.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.text == "Wake up")[0] as Button
	await click(wake.get_global_rect().get_center())
	check(g.mode == Main.Mode.WALK, "the menu starts the game")
	var part := OS.get_environment("PART")
	if part in ["", "1"]: await wake_the_ship()
	else: mended()
	if part == "4": g.sim.built["array"] = 1
	if part in ["", "2"]: await cut_a_vein()
	if part in ["", "3"]: await find_the_other_ship()
	if part in ["", "4"]: await to_the_end()
	# A node left out of the tree is only a leak here, but corrupts memory as the released build closes.
	var stray := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT); check(stray == 0.0, "no node is left out of the tree"); if stray > 0.0: Node.print_orphan_nodes()
	check(_errors.count == 0, "no script or shader errors"); print("PLAYED %s %d failed" % [part, _failed]); quit(1 if _failed else 0)


## Where the first part leaves things, for the parts that start later.
func mended() -> void:
	for id: String in g.sim.condition: g.sim.condition[id] = 90.0
	for id: String in Sim.POWERED: g.sim.power[id] = 1 if id in ["engines", "tractor"] else 2
	for d in g.sim.droids: d.awake = true
	g.sit()


func wake_the_ship() -> void:
	Engine.time_scale = 3.0
	check(await walk("reactor"), "walks from the bay, through four doors, to the reactor")
	check((g.hud.prompt as String).contains("Restart"), "is offered the restart"); key(KEY_E, true)
	check(await until(func() -> bool: return g.sim.online("reactor"), 8), "holding E starts it"); key(KEY_E, false)
	for place: String in ["forge", "core", "quarters", "laser"]: check(await walk(place), "can walk into the %s" % Layout.room_name(place).to_lower())
	check(await walk("bridge"), "and forward to the bridge"); await walk("chair"); key(KEY_W, true); g.yaw = 0.0; await until(func() -> bool: return (g.hud.prompt as String).contains("chair"), 3); key(KEY_W, false)
	await tap(KEY_E); check(g.mode == Main.Mode.SEAT, "sits in the command chair")
	Engine.time_scale = 1.0; await frames(40)
	await click(on_glass(1, Vector2(500, 330))); check(g.station == 1, "clicking a screen chooses it")
	await tap(KEY_1); await frames(60); check(g.station == 0, "number keys choose stations")
	await press("WAKE"); await press("WAKE"); check(g.sim.droids[1].awake and g.sim.droids[2].awake, "WAKE wakes both droids")
	Engine.time_scale = 12.0
	check(await until(func() -> bool: return g.sim.online("scanner") and g.sim.online("lasers") and g.sim.online("tractor"), 200), "the droids mend the ship by themselves")


func cut_a_vein() -> void:
	var f := g.sim.field
	Engine.time_scale = 1.0; await tap(KEY_2); await frames(60)
	await press("SWEEP"); Engine.time_scale = 6.0; check(await until(func() -> bool: return f.flags.has("scanned"), 20), "SWEEP finds what is out there")
	Engine.time_scale = 1.0; await tap(KEY_5); await frames(60); var was: int = g.sim.power["engines"]; await press("+", 0); check(g.sim.power["engines"] == was + 1, "power can be turned up")
	await tap(KEY_4); await frames(60); var row := g.stations[3]._hot.filter(func(h: Dictionary) -> bool: return h.label == "" and h.rect.position.x > 440)[0] as Dictionary
	await click(on_glass(3, (row.rect as Rect2).get_center())); await press("SET COURSE"); check(f.course >= 0, "SET COURSE sets one")
	Engine.time_scale = 12.0; check(await until(func() -> bool: return f.flags.has("arrived"), 200), "and the ship gets there")
	Engine.time_scale = 1.0; await tap(KEY_2); await frames(60); await press("LIDAR", 1); check(f.lidar, "LIDAR starts measuring the rock")
	Engine.time_scale = 6.0; check(await until(func() -> bool: return f.flags.has("ranged"), 60), "and maps the side she can see")
	Engine.time_scale = 1.0; var view: Vector2 = g.stations[1].get("turn"); mouse(on_glass(1, Vector2(250, 350))); await frames(3); button(on_glass(1, Vector2(250, 350)), true); await frames(3); mouse(on_glass(1, Vector2(420, 380))); await frames(3); button(on_glass(1, Vector2(420, 380)), false); await frames(3)
	check(absf((g.stations[1].get("turn") as Vector2).x - view.x) > 0.5, "the measured shape can be turned by dragging it"); await press("LIDAR ON"); check(not f.lidar, "and the lidar turned off")
	await tap(KEY_3); await frames(60); await press("LAMPS"); check(f.lamps, "LAMPS lights the rock")
	await press("HEAT"); await frames(20); check(g._sight_cam.cull_mask & SpaceView.HEAT_LAYER != 0, "HEAT shows how warm it is"); await press("HEAT"); await press("FIND"); await frames(40)
	var around: Vector3 = f.pos - f.place(f.rocks[f.target]); await press("OVER"); check(f.circling == Vector2i(0, 1), "OVER takes her over the top"); Engine.time_scale = 5.0; await until(func() -> bool: return false, 6.0); Engine.time_scale = 1.0; await press("OVER")
	check(f.circling == Vector2i.ZERO and rad_to_deg((f.pos - f.place(f.rocks[f.target])).angle_to(around)) > 3.0, "and stops where it is told"); await press("FIND"); await frames(40)
	# Look for metal the way a player would: by eye, trying places on the lit face.
	var cut := false
	for turn in 8:
		for k in 60:
			var at := Vector2(504, 290) + Vector2.from_angle(k * 2.4) * Vector2(290, 150) * sqrt(k / 60.0); var hit := f.trace(Field.MUZZLE, g.stations[2].call("direction", at))
			if hit.is_empty() or hit.ore == "gravel" or hit.rock != f.target: continue
			var ore: String = hit.ore; var had := g.sim.hold_total(); var where := on_glass(2, at); mouse(where); await frames(3); button(where, true); await frames(10)
			check(not f.beam.on and f.charge > 0.0, "holding the button charges the lasers first"); check(await until(func() -> bool: return f.beam.on and f.beam.rock == f.target, 4), "then they fire"); await until(func() -> bool: return f.rocks[f.target].tasted.has(ore), 6)
			check(f.rocks[f.target].tasted.has(ore), "and the colour of the glow tells what is burning (%s)" % ore)
			Engine.time_scale = 3.0; check(await until(func() -> bool: return f.chunks.size() > 0 or f.overheated, 30) and f.chunks.size() > 0, "cutting knocks lumps loose"); button(where, false); await frames(3); check(not f.beam.on, "letting go stops the beam")
			Engine.time_scale = 6.0; cut = check(await until(func() -> bool: return g.sim.hold_total() > had, 90), "and the tractor brings them aboard"); break
		if cut: break
		await press("LEFT"); Engine.time_scale = 5.0; await until(func() -> bool: return false, 6.0); Engine.time_scale = 1.0; await press("LEFT"); await press("FIND"); await frames(40)
	Engine.time_scale = 1.0; check(cut, "found metal to cut")


## Everything after the first ore: building, the other ship, and the wireless link.
func find_the_other_ship() -> void:
	# The rule tests mine every ore for real; here it is given, to keep this short.
	g.sim.hold.merge({"iron": 30.0, "nickel": 12.0, "crystal": 10.0}, true)
	await tap(KEY_5); await frames(60); await press("MAKE", g.stations[4]._hot.filter(func(h: Dictionary) -> bool: return h.label == "MAKE").size() - 1); check(g.sim.queue.size() == 1 and g.sim.queue[0].id == "array", "MAKE orders the deep-range array")
	Engine.time_scale = 14.0; check(await until(func() -> bool: return g.sim.built.has("array"), 400), "droids haul the ore and it is built")


func to_the_end() -> void:
	Engine.time_scale = 1.0; await tap(KEY_2); await frames(60); await press("DEEP SWEEP"); Engine.time_scale = 6.0; check(await until(func() -> bool: return g.sim.field.flags.has("signal"), 20), "DEEP SWEEP finds the transponder")
	var f := g.sim.field; var w: Dictionary = f.rocks[-1]; f.pos = f.place(w) + Vector3(0, 40, 260); f.vel = Vector3.ZERO; f.target = w.id; Engine.time_scale = 1.0; await frames(5)
	await press("SET COURSE"); Engine.time_scale = 10.0; check(await until(func() -> bool: return g.sim.field.flags.has("wreck"), 90), "reaches the other ship")
	Engine.time_scale = 1.0; await press("HAIL"); check(g.hud.speech == Story.HAIL, "HAIL is answered")
	await tap(KEY_E); await tap(KEY_E); check(g.hud.speech == "" and g.hud.card.begins_with("END OF DEMO"), "and the demo ends")
	await tap(KEY_1); await frames(40); check(g.camera.global_position.distance_to(g.ship.screens[0].global_position) < 0.6, "the chair turns to a far station within a moment")
	await tap(KEY_F); await tap(KEY_TAB); await frames(10); check(g.linked and g.mode == Main.Mode.WALK, "Tab opens the wireless link away from the chair")
	await click(g.hud.tab_rect(4).get_center()); check(g.station == 4, "its tabs can be clicked")
	var before: int = g.sim.power["scanner"]; await press("-", 1); check(g.sim.power["scanner"] == before - 1, "and the ship can be worked through it")
	await tap(KEY_1); await frames(10); await press("BECOME"); check(g.sim.player != 0 and g.mode == Main.Mode.WALK, "BECOME moves the player into another droid")
	await tap(KEY_ESCAPE); check(g.mode == Main.Mode.MENU, "Escape opens the menu"); var back := Sim.from_save(g.sim.to_save()); check(back != null and back.player == g.sim.player, "the finished game can be saved and loaded")
