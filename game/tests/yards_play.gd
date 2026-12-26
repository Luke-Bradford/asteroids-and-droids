extends "res://tests/deep_play.gd"
## Long Tom, played for real: hold of the still point, down the shaft from landing to landing, and back up by the hoist's rope.
## AAD_SANDBOX=1 PART=down|look|hall|heart|up godot --path game -s tests/yards_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART")
	match part:
		"down": await _down()
		"look": await _look()
		"hall": await _hall()
		"heart": await _heart()
		"up": await _up()
	check(_errors.count == 0, "no script or shader errors"); print("YARDS PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, y: float, z := 0.0) -> Vector3: return MillTurn.STILL + Vector3(x, y, z)


## What it looks like, a quarter of a turn apart.
func _look() -> void:
	await put(at(0, -1, 13.0)); await face(at(0, 0, 0)); await frames(30)
	for k in 4: g.sim.turn.angle = k * PI / 2; await frames(8); _still("ring%d" % k)
	await put(at(0, 0, 0)); await face(at(0.4, 60, 0.3)); await frames(10); _still("up"); await face(at(0.5, -60, 0.2)); await frames(10); _still("under")
	for k in 3: var y := -18.0 - 36.0 * k; await put(at(-1.5, y + 0.05, 2.0)); await face(at(2.5, y + 1.0, -2.0)); g.sim.turn.angle = 1.1 + k * 1.3; await idle(1.0); _still("landing%d" % k)
	await put(at(-0.2, -101.95, 1.8)); await face(at(2.35, -103.0)); await idle(0.5); _still("foot"); await put(at(0.2, -1.0, 0.8)); await face(at(2.9, 4.6, 0.1)); await frames(10); _still("wheel")
	await put(at(-2.4, -65.95, 0)); await face(at(0, -64.0, 8.0))
	for k in 6: g.sim.turn.angle = k * TAU / 6.0; await frames(8); _still("sun%d" % k)


## Seven landings, stepped off one after another, and where each fall ends.
func _down() -> void:
	await put(at(2.4, 0.0)); await face(at(2.4, -60.0, 0.1)); key(KEY_W, true); var began := Time.get_ticks_msec(); await until(func() -> bool: return g.body.position.y < at(0, -40).y, 40.0); key(KEY_W, false); check(g.body.position.y < at(0, -39).y, "down by hand, where nothing weighs much: %s in %.0f s" % [g.body.position - MillTurn.STILL, (Time.get_ticks_msec() - began) / 1000.0])
	if g.body.position.y > at(0, -39).y: _touching()
	await put(at(-1.0, -41.95)); await idle(1.2); check(g.body.is_on_floor(), "feet on a landing: %s" % (g.body.position - MillTurn.STILL))
	for k in range(2, 6):
		var y := -18.0 - 12.0 * k; await face(at(20, y + 1.0)); key(KEY_W, true); await until(func() -> bool: return g.body.position.x > at(1.3, 0).x, 6.0); key(KEY_W, false); var t := Time.get_ticks_msec(); var most := 0.0
		while not (g.body.is_on_floor() and g.body.position.y < at(0, y - 8.0).y) and Time.get_ticks_msec() - t < 20000: await process_frame; most = maxf(most, g.body.velocity.length())
		if absf(g.body.position.y - at(0, y - 12.0).y) >= 0.3: _touching(); _still("stuck"); break
		print("  fell to %s in %.1f s, at most %.1f m/s" % [g.body.position - MillTurn.STILL, (Time.get_ticks_msec() - t) / 1000.0, most]); check(absf(g.body.position.y - at(0, y - 12.0).y) < 0.3, "on landing %d" % (k + 2)); await idle(0.4)
	_still("foot"); await put(at(0.55, -101.95)); await face(at(2.35, -100.4)); await idle(0.2); check(g.look.get("what", "") == "line", "the rope is seen: %s" % [g.look.get("what", "")]); await tap(KEY_E); await idle(0.5); check(g.floats.on >= 0.0, "and in the hands"); await face(at(2.35, -40.0, 0.1)); key(KEY_W, true); key(KEY_SHIFT, true)
	await until(func() -> bool: return g.body.position.y > at(0, -20).y, 40.0); key(KEY_W, false); key(KEY_SHIFT, false); check(g.body.position.y > at(0, -21).y, "up again hand over hand, at %s" % (g.body.position - MillTurn.STILL)); _still("top")


## What it is held up by, for whoever has to mend that.
func _touching() -> void:
	for k in g.body.get_slide_collision_count(): var c := g.body.get_slide_collision(k); print("  against %s at %s, facing %s" % [(c.get_collider() as Node).get_parent().name, c.get_position() - MillTurn.STILL, c.get_normal()])
	var hit := KinematicCollision3D.new(); if g.body.test_move(g.body.global_transform, Vector3(0, -0.3, 0), hit): print("  over %s at %s, facing %s" % [(hit.get_collider() as Node).get_parent().name, hit.get_position() - MillTurn.STILL, hit.get_normal()])
	print("  near %s, feet %s, off %.1f, going %s" % [g.floats.near, g.floats.footed, g.floats._off, g.body.velocity])


# --- the furnace ------------------------------------------------------------------------------------

func floor_at(x: float, z: float) -> Vector3: return at(x, MillPour.FLOOR + 0.05, z)


## The hall from its corners, and everything in it that hands go to.
func _hall() -> void:
	var views: Array = [["wide", -12.5, 8.5, 6, 1.6, -4], ["back", 17.5, -9.0, -6, 1.8, 3], ["pot", 5.6, 3.6, 2.35, 0.6, 0], ["skull", 2.35, -3.4, 2.35, 0.3, 0], ["winch", 0.4, -5.2, 0.4, 1.2, -11], ["sight", 10.6, 0.15, 19, 1.5, 0], ["skimmer", -6.4, 4.0, -3, 1.6, 8], ["bars", -9.9, 6.3, -10, 0.9, 10], ["roof", -3.0, -3.0, 2.35, 11, 0]]
	for k in views.size(): var v: Array = views[k]; g.sim.turn.angle = 2.6 + k * 0.05; await put(floor_at(v[1], v[2])); await face(at(v[3], MillPour.FLOOR + v[4], v[5])); await idle(0.6); g.sim.turn.angle = 2.6 + k * 0.05; await frames(6); _still("hall_%s" % v[0])
	var due := g.sim.turn.due(MillPot.MOUTH, 134.9); g.sim.turn.angle += g.sim.turn.fast * (due - 1.2); await put(floor_at(12.4, 0.0)); await face(at(19.1, MillPour.FLOOR + 1.36, 0)); for k in 3: _still("aim%d" % k); await idle(0.6)
	await put(at(0.0, -77.95, 0.6)); await face(at(3.0, -74.0, 0.0)); await idle(0.5); _still("bent")


## All of it by hand: jaws, hook, winch, bars, and the ship has it.
func _heart() -> void:
	var s := g.sim; var p := s.pot; await put(floor_at(-1.6, 3.2)); await idle(0.6); check(g.body.is_on_floor(), "feet on the floor of it")
	for k in MillPot.JAWS:
		var j := MillPour._jaw_at(k); var out := Vector3(j.x - MillPot.OUT, 0, j.z).normalized(); await put(floor_at(j.x + out.x * 1.75, j.z + out.z * 1.75)); await face(MillTurn.STILL + j + Vector3(0, 0.75, 0)); await idle(0.3)
		if k == 0: await put(floor_at(3.8, 0.85)); await face(MillPour.hook_at(p)); await idle(0.3); check(g.look.get("what", "") == "hook", "the hook is seen: %s" % [g.look.get("what", "")]); await tap(KEY_E); check(p.hooked, "and is on"); await put(floor_at(j.x + out.x * 1.75, j.z + out.z * 1.75)); await face(MillTurn.STILL + j + Vector3(0, 0.75, 0)); await idle(0.3)
		key(KEY_Q, true); await until(func() -> bool: return not p.held(k), 12.0); key(KEY_Q, false); check(not p.held(k), "jaw %d is cut, %.2f" % [k, p.jaws[k]])
	check(p.where == MillPot.ROPE, "it hangs"); _still("hangs")
	# Out by the door, on the brake, and let go of when the ship stands level with it.
	await put(at(7.2 - 1.0, MillPour.FLOOR + 0.05, 2.9)); await face(MillLock.grip(MillPour.WHEEL)); await idle(0.3); check(g.look.get("what", "") == "wheel", "the wheel of the door: %s" % [g.look.get("what", "")]); key(KEY_E, true); await until(func() -> bool: return p.door >= 1.0, 25.0); key(KEY_E, false); check(p.door >= 1.0, "is wound open")
	await put(at(-2.2, MillPour.FLOOR + 0.05, -7.2)); await face(MillMap.place("winch", Vector3(0, 1.1, 0.25))); await idle(0.3); var hands: Array = g.hud.keys.map(func(k: Array) -> String: return k[1]); check("Down" in hands, "the winch says what it can do: %s" % [hands]); g._press(); g._release(); check(p.run < 0, "down it goes")
	await until(func() -> bool: return p.high <= MillPot.LOW, 25.0); check(p.high <= MillPot.LOW, "and hangs under the house"); await put(floor_at(4.6, 2.2)); await face(at(2.35, -134.0)); await idle(0.3); _still("under")
	var n := -1; for id: int in s.items: if s.items[id].kind == MillTender.PLANT: n = id
	s.items[n].where = MillTender.seat("cradle"); var c := s.new_cable("power", 9.0); s.plug(c, 0, "cradle", 0); s.plug(c, 1, "intake", 0); s._solve(); check(s.lever("intake") == "", "the ship's beam is on")
	await put(floor_at(12.0, 0.75)); await face(MillPour.lever_at()); await idle(0.3); check(g.look.get("what", "") == "throw", "the lever is to hand: %s" % [g.look.get("what", "")]); s.turn.angle += s.turn.fast * (s.turn.due(MillPot.MOUTH, p.down()) - 2.0); await until(func() -> bool: var d := s.turn.due(MillPot.MOUTH, p.down()); return d < 0.12 or d > 40.0, 6.0); await tap(KEY_E); check(p.where == MillPot.FLIES, "let go of"); await put(floor_at(4.6, 2.2)); await face(at(2.35, -140.0)); await idle(0.8); _still("goes")
	await until(func() -> bool: return p.where != MillPot.FLIES, 60.0); check(p.where == MillPot.HOME, "and the ship has it: %s, %.0f m off" % [p.where, p.miss])


## The other way: up by its own rope, with the sun's cells, and whoever rides cuts what is in the way.
func _up() -> void:
	var s := g.sim; var p := s.pot; p.hooked = true; p.hook = 0.0; p.jaws = [1.0, 1.0, 1.0]; p.where = MillPot.ROPE; var n := s.add("CableCoil", floor_at(-4.0, -6.0)); g._embody(n); s.stow(n); g._stand(n)
	await put(at(-6.0, MillPour.FLOOR + 0.05, -7.4)); await face(MillMap.port("suns", 0).origin); await idle(0.3); check(g.look.get("what", "") == "port", "a socket on the cells: %s" % [g.look.get("what", "")]); await tap(KEY_E); await idle(0.4); check(not g.holding.is_empty(), "one end is in"); await walk([at(-3.6, MillPour.FLOOR, -6.8), at(-2.2, MillPour.FLOOR, -7.4)]); await idle(0.5); await face(MillMap.port("winch", 0).origin); await idle(0.3); await tap(KEY_E); await idle(0.4); check(s.net_of("winch").members.has("suns"), "and the other")
	s.turn.angle = 0.0; await face(MillMap.place("winch", Vector3(0, 1.1, 0.25))); await idle(0.3); await tap(KEY_E); check(p.run > 0, "up"); await put(floor_at(2.35, 3.4)); await face(at(2.35, -119.0)); await until(func() -> bool: return p.high > 3.0, 40.0); check(p.high > 3.0, "it rises on what the sun gives: %.1f m" % p.high); _still("rises")
	p.high = 43.0; p.hook = p.high; await until(func() -> bool: return p.stuck != "", 60.0); check(p.stuck != "", "it catches: " + p.stuck); await put(at(0.4, -77.95, 0.6)); await face(at(2.5, -76.2, -0.6)); await idle(0.4); _still("caught"); await put(at(0.62, -77.95, -0.3)); await idle(0.4); await face(at(1.9, -76.1, -0.86)); key(KEY_Q, true); await until(func() -> bool: return p.bent[0] >= 1.0, 9.0); key(KEY_Q, false); check(p.bent[0] >= 1.0, "the bar is cut: %.2f" % p.bent[0])
