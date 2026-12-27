extends "res://tests/sleep_play.gd"
## The wheels under the garden, played for real: the way down, what lies on the last of them, the great switch, and days of filling.
## AAD_SANDBOX=1 PART=down|fill godot --path game -s tests/deep_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); _plant()
	match part:
		"down": await _down()
		"fill": await _fill()
	check(_errors.count == 0, "no script or shader errors"); print("DEEP PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## The tender's plant is home, and joined to the garden and to what floats the wheels.
func _plant() -> void:
	var s := g.sim; for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	s.flags.ticker = true; join("cradle", "bearings"); join("post4", "commons"); join("commons", "cradle")


func wind(k: int, what: Callable, seconds: float) -> bool:
	await face(MillLock.grip(k)); check(g.look.get("wheel", -1) == k, "wheel %d is in view: %s" % [k, g.look.get("what", "nothing")]); key(KEY_E, true); var ok := await until(what, seconds); key(KEY_E, false); await frames(3); return ok


func _down() -> void:
	var s := g.sim; await put(Vector3(4.4, 0.05, 150.5)); await idle(0.5); print("  aim ", s.aim())
	check(await wind(6, func() -> bool: return s.wheels.hatch >= 1.0, 14.0), "the floor runs back"); _still("hatch"); check(absf(g.deep._leaf.position.x - (MillDeep.WAY.x - MillDeep.WIDE)) < 0.02, "right under")
	check(await walk([Vector3(5.0, 0, 154.6), Vector3(7.7, 0, 154.6), Vector3(7.7, 0, 153.2), Vector3(7.7, -4.4, 148.6)]), "on to the stair, at %s" % g.body.position); _still("stair"); check(await walk([Vector3(7.7, -9, 143.2), Vector3(5.0, -9, 142.6)]), "and down it, at %s" % g.body.position); check(absf(g.body.position.y + 9.0) < 0.15 and g.body.is_on_floor(), "on the floor of it"); check(s.flags.has("under"), "the ship knows"); await idle(1.0); _still("under"); print("  aim ", s.aim())
	# Nothing floats them yet.
	await put(Vector3(3.3, -8.95, 137.2)); await face(MillLock.grip(7)); await tap(KEY_E); await idle(0.3); check(s.wheels.loose[0] == 0.0, "a stop is not drawn from under a wheel that stands on it"); check(s.lever("bearings") == "", "its bearings are woken, up in the garden"); await idle(0.6); check(s.wheels.up and g.view.hall._of("wheels").on, "and there is light"); _still("lit")
	check(await wind(7, func() -> bool: return s.wheels.loose[0] >= 1.0, 9.0), "the first is let go"); check(await walk([Vector3(3.6, -9, 143.3)]), "along"); check(await wind(8, func() -> bool: return s.wheels.loose[1] >= 1.0, 9.0), "and the second")
	check(await walk([Vector3(3.6, -9, 149.4)]), "to the last"); await face(MillLock.grip(9)); await tap(KEY_E); await idle(0.3); check(s.wheels.loose[2] == 0.0, "which has a load on it"); _still("load"); await _clear()
	await put(Vector3(3.3, -8.95, 149.4)); check(await wind(9, func() -> bool: return s.wheels.loose[2] >= 1.0, 9.0), "drawn, once that is off")
	check(await walk([Vector3(3.9, -9, 143.3), Vector3(4.4, -9, 136.6)]), "to the switch"); await face(MillMap.place("wheels", Vector3(0, 1.5, 0.5))); check(g.look.get("machine", "") == "wheels", "the switch is seen: %s" % [g.look]); _still("switch"); await tap(KEY_E); await idle(1.5); check(s.on.wheels, "thrown"); check(s.wheels.taking(s) > 5.0, "%.1f kW going in" % s.wheels.taking(s)); print("  ", (g.view.screens.wheels as Label3D).text.replace("\n", " | ")); _still("thrown")
	var turned := g.deep._wheels[0].rotation.y; await idle(1.0); check(g.deep._wheels[0].rotation.y != turned, "and they turn"); await idle(6.0); await put(Vector3(3.4, -8.95, 141.0)); await face(Vector3(-2.6, -7.4, 138.0)); _still("turning")
	# A thing dropped here stays here, and a droid can get out again.
	var n := near_item("CableCoil"); check(g.things.values().all(func(t: MillItem) -> bool: return s.items[t.id].where != "world" or t.position.y > -9.6 or MillTurn.within(t.position)), "nothing falls through")
	check(await walk([Vector3(7.7, -9, 142.6), Vector3(7.7, -4.5, 148.5), Vector3(7.7, 0, 153.6), Vector3(7.7, 0, 155.0)]), "up and out, at %s" % g.body.position); await idle(0.5); check(n >= -1 and g.body.position.y > -0.1, "in the garden")
	var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); check(b.restore(d) and b.on.wheels and b.wheels.held[0] > 0.0, "a saved game has them turning")


## Off with what is on it: one is dragged by hand, and the rest is as good as.
func _clear() -> void:
	var s := g.sim; var on: Array = []; for n: int in g.things: if s.wheels.load_on(s, 2) >= 0 and s.items[n].where == "world" and Vector2(g.things[n].position.x - MillWheels.PITS[2].x, g.things[n].position.z - MillWheels.PITS[2].z).length() < MillWheels.LID and g.things[n].position.y < -5.0: on.append(n)
	print("  on it: ", on.map(func(n: int) -> String: return "%s %s" % [s.items[n].kind, g.things[n].position])); check(on.size() >= 2, "several things")
	var crates := on.filter(func(n: int) -> bool: return s.items[n].kind == "Crate"); if not crates.is_empty():
		var n: int = crates[0]; var from: Vector3 = g.things[n].position; await put(Vector3(from.x + 1.9, -8.95, 151.6) if from.x > 0.0 else Vector3(3.2, -8.95, 151.2)); await face(g.things[n].position); print("  sees ", g.look.get("what", ""), " ", g.look.get("item", -1) == n); await click(); key(KEY_S, true); await idle(2.5); key(KEY_S, false); await click(); print("  dragged %.2f m" % from.distance_to(g.things[n].position))
	for n: int in on: if g.things.has(n): var t: MillItem = g.things[n]; t.loose(); t.position = Vector3(5.4, -8.2, 146.0 + 0.9 * on.find(n)); t.linear_velocity = Vector3.ZERO; t.reset_physics_interpolation()
	await idle(1.5); var left := s.wheels.load_on(s, 2); check(left < 0, "clear"); if left >= 0: print("  still ", s.items[left].kind, s.items[left].at, g.things[left].position)


## Until they are full, with the hall lit and then without.
func _fill() -> void:
	var s := g.sim; s.wheels.hatch = 1.0; s.flags.under = true; for n: int in s.items: if s.items[n].where == "world" and MillWheels.within(s.items[n].at): s.items[n].at.x = 5.0; g.things[n].position.x = 5.0
	s.lever("bearings"); await idle(0.3); s.wheels.loose = [1.0, 1.0, 1.0]; check(s.lever("wheels") == "", "the switch goes in"); join("pilot", "post1"); await idle(0.2); s.on.pilot = false; await idle(0.5); await _in(); for k in 3: await tap(KEY_W)
	check(s.sleep.span == MillSleep.TILL, "a fourth length"); print("  ", g.hud.aim); _still("till"); await tap(KEY_E); check(s.sleep.asleep, "asleep"); var t := Time.get_ticks_msec(); var opened := 0; var shut := false
	while s.sleep.asleep and Time.get_ticks_msec() - t < 90000:
		await process_frame
		if g.dream.shut == 1.0: shut = true
		elif g.dream.shut == 0.0 and shut: shut = false; opened += 1; _still("fill%d" % opened); print("  day %.1f: %.0f MJ" % [s.sleep.gone, s.wheels.kilojoules() / 1000.0])
	print("  faults ", s.faults(), " coolant ", s.on.coolant, s.live("coolant"), " pumping ", s.pumping()); print("  %.2f days in %.1f s: %s" % [s.sleep.gone, (Time.get_ticks_msec() - t) / 1000.0, s.sleep.why]); check(s.wheels.full() and s.sleep.why == MillSleep.BRIM, "full, and woken for it"); check(opened >= 2, "with a look at the hall in between"); await idle(1.5); _still("brim"); await idle(2.0); await tap(KEY_SPACE); await idle(0.3)
	await put(Vector3(3.4, -8.95, 146.4)); await face(Vector3(-1.4, -7.6, 138.6)); await idle(0.5); _still("full"); for id: String in ["hall", "commons"]: if not s.on[id]: s.lever(id)
	await idle(1.0); check(s.sag("hall") == 0.0, "and it is there to be used")


## All that has to be so for the fire to burn, without the hour it takes to do.
func _burning() -> void:
	var s := g.sim; s.wheels.hatch = 1.0; s.flags.under = true; s.flags.gallery = true; s.on.bearings = true; s.wheels.loose = [1.0, 1.0, 1.0]; s.on.wheels = true; s.fire.door = 1.0; s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0; s.fit("lead", s.add("PartLead", Vector3.ZERO)); s.fit("coldline", s.add("PartPipe", Vector3.ZERO)); for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	join("post6", "chill"); s.on.chill = true; s.fire.lit = true; s.flags.lit = true; s.on.lance = false; s.intake.hung.clear(); s.power.solve(s)


func key_look() -> Array: return g.hud.keys.map(func(q: Array) -> String: return q[1])
