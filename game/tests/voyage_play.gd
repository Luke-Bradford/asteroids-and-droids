extends "res://tests/fire_play.gd"
## The first journey, played for real: the desk, the plug, a week in a stall; then over to Long Tom by the beam, and home again.
## AAD_SANDBOX=1 PART=sail|cross|fall|bright|lone|long godot --path game -s tests/voyage_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); _plant(); _burning()
	match part:
		"sail": await _sail()
		"cross": await _cross()
		"fall": await _fall()
		"bright": await _bright()
		"lone": await _lone()
		"long": await _long()
	check(_errors.count == 0, "no script or shader errors"); print("VOYAGE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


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


## The longest way there is, slept through from one end to the other: twenty months, and not so long for whoever lies there.
func _long() -> void:
	var s := g.sim; s.on.lance = false; s.intake.hung.clear(); s.flags.m_green = true; s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.flags.cold = true; await idle(0.4); check(s.course(MillVoyage.PLACES.find(MillVoyage.INNER)) == "", "a course for the Bright")
	for k in 200: if not s.voyage.going(): s.lock.turn(s, MillVoyage.WHEEL, 0.1)
	check(s.voyage.going(), "she is under way: " + s.voyage.holds(s)); g.ask("lie", [0]); g.ask("doze", []); await idle(0.3); check(s.sleep.asleep, "asleep"); var t := Time.get_ticks_msec(); while s.sleep.asleep and Time.get_ticks_msec() - t < 200000: await process_frame
	var took := (Time.get_ticks_msec() - t) / 1000.0; print("  slept %.0f days in %.1f s, woken for: %s" % [s.sleep.gone, took, s.sleep.why]); check(s.voyage.here == MillVoyage.INNER, "she is at the Bright"); check(took < 60.0, "in less than a minute"); g.ask("rise", []); await idle(2.0); _still("woke")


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


## In the lee of the Parasol: the deck in the dark but for once in five minutes, and over to her and home again.
func _bright() -> void:
	var s := g.sim; s.voyage.here = "bright"; s.voyage.bound = "bright"; for f: String in ["commons", "shoot", "row", "door", "ended", "lit", "board", "cold", "kettle", "bright", "sailed", "hauler", "rock", "moved"]: s.flags[f] = true
	s.belt.off = s.voyage.rocks(); s.on.intake = true; s.power.solve(s); var gl := s.parasol.glare; gl.turn = PI; await put(Vector3(24.4, 0.05, 40.0)); await face(Vector3(30, 2, 20)); await idle(1.0); _still("dark"); await face(Vector3(27, 1, 300)); await idle(0.4); _still("aft"); var least := g.sun.light_energy
	var most := 0.0; var best := 0.0
	for k in 72: var a := k * TAU / 72.0; gl.turn = a; if g.lee._falls(Vector3.ZERO) > most: most = g.lee._falls(Vector3.ZERO); best = a
	gl.turn = best; await idle(0.4); _still("aft_lit"); await face(Vector3(30, 2, 20)); await idle(0.4); _still("deck"); check(g.sun.light_energy > least * 20.0 and least < 0.1, "the tear goes over her deck: %.2f, and %.2f between" % [g.sun.light_energy, least])
	await face(MillParasol.PLACE); await idle(0.4); var small := g.sim.add("PartFuse", g.body.position + Vector3(0, 1, 0)); g._embody(small); g.grab(small); await idle(0.3); check(g.carrying == small, "a fuse in the hand")
	check("Cross" in key_look(), "she offers to take one over: %s" % [key_look()]); await tap(KEY_E); check(g.floats.over.on == MillOver.OUT, "off it goes"); var n := 0; var asked := 0.0; var lost: Array = []
	while g.floats.over.on != MillOver.NOT:
		if g.sim.time - asked > 1.0: asked = g.sim.time; g.keep(); if not MillSim.new().restore(JSON.parse_string(JSON.stringify(g.sim.save()))): lost.append(g.body.position.round())
		await process_frame; var o := g.floats.over; if o.on == MillOver.NOT: break
		if o.age < o.takes - MillOver.TURNS: var d := MillParasol.PLACE - g.camera.position; g.pitch = lerp_angle(g.pitch, atan2(d.y, Vector2(d.x, d.z).length()), 0.05); g.yaw = lerp_angle(g.yaw, atan2(-d.x, -d.z), 0.05)
		if o.age > n * 10.0 + 2.0: _still("over%d" % n); n += 1
		if o.takes - o.age < 0.08: _still("before")
	check(lost.is_empty(), "the ship can be put away and taken up at any moment of it, but for: %s" % [lost]); check(g.carrying == small, "and it is still in the hand"); g.let_go()
	await frames(2); _still("after"); check(g.body.position.distance_to(MillParasol.AT + MillParasol.PORCH) < 0.8, "it is let go of outside the lock: %s" % (g.body.position - MillParasol.AT)); await idle(1.5); check(g.floats.footed, "on its feet"); print("  aim ", s.aim()); check(s.aim()[0] == "Get in at the ward", "with something to do")
	await face(MillParasol.AT + Vector3(0, 30, 0)); await idle(0.5); _still("mast"); await put(MillParasol.AT + Vector3(-9.6, -0.4, -10)); await face(MillParasol.AT + Vector3(-40, -260, -10)); await idle(0.5); _still("home")
	await put(MillParasol.AT + MillParasol.PORCH); await face(MillParasol.AT + Vector3(9.2, 1, -40)); await idle(0.6); check("Cross" in key_look(), "and may go home: %s" % [key_look()]); await tap(KEY_E); await idle(6.0); _still("leaves"); await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 120.0); await idle(2.0); check(g.body.position.distance_to(g.floats.stood) < 3.0, "and is home: %s" % g.body.position); _still("back")


## The one rock at the Yards, and the one at the Cold: seen from the deck, looked at through the lance, and cut. What is cut stays cut.
func _lone() -> void:
	var s := g.sim; join("post5", "lance"); join("post5", "intake"); var bit := Vector3.ZERO
	for place: String in ["yards", MillVoyage.OUTER, "yards"]:
		s.on.lance = false; s.on.intake = true; g.rock.keep(); s.voyage.bound = place; s.voyage.plug = 1.0; s._say("sails"); await idle(2.0); s.voyage.gone = 0.99999999; check(await until(func() -> bool: return s.voyage.here == place and not s.voyage.going(), 20.0), "she is at %s" % place); await idle(0.5)
		var k := s.belt.here; check(k == s.belt.at(place) and k >= MillBelt.SHOAL and g.rock.body.radius == MillBelt.ROCKS[k].size, "with a rock of its own"); check(g.rock.ground.visible and g.rock.ground.position.distance_to(MillBelt.FORE) < 0.1, "drawn where it is: %s" % g.rock.ground.position)
		if bit != Vector3.ZERO and place == "yards": check(g.rock.body.depth_at(bit) < 0.0, "with the hole still in it"); break
		await put(Vector3(24.4, 0.05, 40.0)); await face(MillBelt.FORE); await idle(1.0); _still("%s-deck" % place); await face(MillTurn.PLACE if place == "yards" else MillKettle.PLACE); await idle(0.6); _still("%s-out" % place)
		await put(Vector3(13.4, 0.05, 50.6)); check(await machine("sight", Vector3(0, 1.33, 0.1), Vector3(0, 0, 1.0)), "the sight"); await tap(KEY_E); await idle(1.0); check(g.hud.sight.has("ore"), "the lance is on it: %s" % [g.hud.sight]); _still("%s-sight" % place); if place == "yards": bit = g.hud.sight.get("at", Vector3.ZERO) - g.rock.ground.position
		s.on.lance = true; s.power.solve(s); check(await until(func() -> bool: return not s.intake.hung.is_empty(), 8.0), "it cuts"); check(await until(func() -> bool: return s.intake.hopper.any(func(n: float) -> bool: return n > 0.05), 25.0), "and it comes in: %s" % [s.intake.hopper]); _still("%s-cut" % place); if place == "yards": bit -= (MillIntake.SEAT - g.rock.ground.position - bit).normalized() * 0.7
		s.on.lance = false; s.power.solve(s); await tap(KEY_E); check(await until(func() -> bool: return s.intake.hung.is_empty(), 20.0), "and is all in")
