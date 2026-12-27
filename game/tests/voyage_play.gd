extends "res://tests/fire_play.gd"
## The first journey, played for real: the desk, the plug, a week in a stall; then over to Long Tom by the beam, and home again.
## AAD_SANDBOX=1 PART=sail|cross|fall godot --path game -s tests/voyage_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); _plant(); _burning()
	match part:
		"sail": await _sail()
		"cross": await _cross()
		"fall": await _fall()
	check(_errors.count == 0, "no script or shader errors"); print("VOYAGE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## All that has to be so for the fire to burn, without the hour it takes to do.
func _burning() -> void:
	var s := g.sim; s.wheels.hatch = 1.0; s.flags.under = true; s.flags.gallery = true; s.on.bearings = true; s.wheels.loose = [1.0, 1.0, 1.0]; s.on.wheels = true; s.fire.door = 1.0; s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0; s.fit("lead", s.add("PartLead", Vector3.ZERO)); s.fit("coldline", s.add("PartPipe", Vector3.ZERO)); for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	join("post6", "chill"); s.on.chill = true; s.fire.lit = true; s.flags.lit = true; s.on.lance = false; s.intake.hung.clear(); s.power.solve(s)


func key_look() -> Array: return g.hud.keys.map(func(q: Array) -> String: return q[1])


func _sail() -> void:
	var s := g.sim; await idle(0.6); check(s.fire.lit and s.working("chill"), "it burns, and is kept cold"); print("  aim ", s.aim()); await put(at(-3.0, 28.4)); await face(MillLock.grip(MillVoyage.WHEEL)); check(g.look.get("wheel", -1) == MillVoyage.WHEEL, "a wheel by the aft plug: %s" % [g.look]); _still("plug"); await tap(KEY_E); await idle(0.4); check(s.voyage.plug == 0.0, "it will not turn for nothing")
	await put(at(7.2, 0.7)); await face(MillMap.place("strike", MillGallery.HANGS)); await idle(0.3); print("  ", (g.view.screens.strike as Label3D).text.replace("\n", " | "), "  ", key_look()); await tap(KEY_E); await idle(0.4); check(s.voyage.bound == "yards", "a course is laid"); print("  ", (g.view.screens.strike as Label3D).text.replace("\n", " | ")); _still("desk"); check(s.voyage.holds(s) == "", "nothing holds her: " + s.voyage.holds(s))
	await put(at(-3.0, 28.4)); check(await wind(MillVoyage.WHEEL, func() -> bool: return s.voyage.going(), 14.0), "the plug is wound out"); await idle(0.6); _still("sails"); print("  aim ", s.aim())
	await put(MillSleep.STALLS[0] + Vector3(0, 0.05, 1.9)); await face(MillSleep.STALLS[0] + Vector3(0, 1.3, 0)); await tap(KEY_E); await idle(0.6); check(g.dream.lying(), "in a stall"); print("  ", g.hud.aim); _still("stall"); await tap(KEY_E); var t := Time.get_ticks_msec(); var n := 0
	while not s.sleep.asleep and Time.get_ticks_msec() - t < 3000: await process_frame
	while s.sleep.asleep and Time.get_ticks_msec() - t < 100000:
		await process_frame
		if g.dream._phase == "opens" and g.dream.shut < 0.05 and n < 4 and int(g.dream._age * 10) == 12: _still("open%d" % n); n += 1; await idle(0.3)
	print("  slept %.1f days in %.1f s, woken for: %s" % [s.sleep.gone, (Time.get_ticks_msec() - t) / 1000.0, s.sleep.why]); check(s.voyage.here == "yards", "she is at the Yards"); check(s.fire.lit, "with the fire burning"); await tap(KEY_SPACE); await idle(5.5); _still("title"); print("  aim ", s.aim())
	await put(Vector3(24.4, 0.05, 40.0)); await face(MillTurn.PLACE); await idle(1.0); _still("there"); check(g.tom.visible, "and Long Tom is out there")


func _arrive() -> void:
	var s := g.sim; s.voyage.here = "yards"; s.voyage.bound = "yards"; s.flags.yards = true; s.flags.sailed = true; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.power.solve(s); await idle(0.5)


func _cross() -> void:
	var s := g.sim; await _arrive(); await put(Vector3(24.4, 0.05, 40.0)); await face(MillTurn.PLACE)
	for k in 4: s.turn.angle = k * PI / 4; await frames(6); _still("seen%d" % k)
	await idle(0.4); check("Cross" in key_look(), "she offers to take one over: %s" % [key_look()]); s.on.intake = false; s.power.solve(s); await idle(0.2); await tap(KEY_E); check(g.floats.over.on == MillOver.NOT, "not without the throat"); s.on.intake = true; s.power.solve(s); await idle(0.3); s.turn.angle = 1.0; await tap(KEY_E); check(g.floats.over.on == MillOver.OUT, "off it goes"); var t := Time.get_ticks_msec(); var next := 0; var was := Basis.IDENTITY; var turns := 0.0; var before := Image.new(); var prior := 0
	while g.floats.over.on != MillOver.NOT and Time.get_ticks_msec() - t < 90000:
		await process_frame; var o := g.floats.over
		if o.on == MillOver.NOT: break
		if o.age < o.takes - MillOver.TURNS: g.pitch = lerp_angle(g.pitch, 0.0, 0.02); g.yaw = lerp_angle(g.yaw, -PI / 2, 0.02)
		if o.age > next * 8.0: _still("over%d" % next); next += 1
		if o.takes - o.age < 0.10 and prior == 0: prior = 1; _still("before")
	await frames(2); _still("after"); print("  took %.0f s, at %s" % [(Time.get_ticks_msec() - t) / 1000.0, g.body.position - MillTurn.STILL]); check(g.body.position.distance_to(MillTurn.STILL + MillOver.HOLD) < 0.5, "it is let go of at the still point"); await idle(1.0); check((g.floats.footed or g.floats.near or g.body.is_on_floor()) and g.body.velocity.length() < 0.2, "and is at rest on it: feet %s, hands %s, floor %s, %s" % [g.floats.footed, g.floats.near, g.body.is_on_floor(), g.body.velocity]); print("  aim ", g.hud.aim, " ", key_look()); check(s.flags.has("aboard"), "and is aboard")
	await face(MillTurn.STILL); await idle(0.6); _still("inside"); print("  keys ", key_look()); key(KEY_W, true); await idle(3.0); key(KEY_W, false); print("  at ", g.body.position - MillTurn.STILL); _still("held")
	await put(MillTurn.STILL + Vector3(-5.0, 0, 0)); await face(MillTurn.STILL + Vector3(-60, 0, 0)); await idle(0.4); check("Cross" in key_look(), "and may go home: %s" % [key_look()]); await tap(KEY_E); await frames(2); _still("leaves"); check(g.floats.over.on == MillOver.HOME, "it does"); t = Time.get_ticks_msec(); await idle(14.0); _still("back"); await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 75.0); await idle(1.5); print("  home in %.0f s, at %s" % [(Time.get_ticks_msec() - t) / 1000.0, g.body.position]); check(g.body.position.distance_to(g.floats.stood) < 3.0, "on the ship again"); _still("home")


## Off the bottom of it, going as fast as that goes round.
func _fall() -> void:
	await _arrive(); await put(MillTurn.STILL + Vector3(6.0, -135.0, 30.0)); var t := Time.get_ticks_msec(); await until(func() -> bool: return g.floats.over.on == MillOver.HOME, 30.0); check(g.floats.over.on == MillOver.HOME, "the ship has it after %.0f s" % ((Time.get_ticks_msec() - t) / 1000.0)); _still("flung"); await idle(8.0); _still("gathered"); await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 80.0); await idle(1.0); check(g.body.position.distance_to(g.floats.stood) < 3.0, "home, at %s after %.0f s" % [g.body.position, (Time.get_ticks_msec() - t) / 1000.0])
