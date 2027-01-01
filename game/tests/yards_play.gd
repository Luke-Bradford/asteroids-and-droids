extends "res://tests/deep_play.gd"
## Long Tom, played for real: hold of the still point, down the shaft from landing to landing, and back up by the hoist's rope.
## AAD_SANDBOX=1 PART=down|look|hall|heart|up|homes|over|tuck|given|board godot --path game -s tests/yards_play.gd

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
		"homes": await _homes()
		"over": await _over()
		"tuck": await _tuck()
		"given": await _given()
		"board": await _board()
		"cast": await _cast()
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


# --- the homes ---------------------------------------------------------------------------------------

## A place in them, from the middle of their deck.
func up_at(x: float, z: float, y := 0.05) -> Vector3: return MillTurn.HEAD + Vector3(x, MillHome.DECK + y, z)


## Every room as it is found, and again as it is left.
func _homes() -> void:
	var views: Array = [["roof", 3.3, 1.4, 4.05, -2.4, -1.0, 4.4], ["stair", -2.9, 0.0, 4.05, 3.0, 0, 1.0], ["bunks", -2.6, 0.5, 0.05, -14, 0, 1.0], ["bed", -5.6, 0.9, 0.05, -7.2, 3.2, 0.7], ["names", -6.9, -1.6, 0.05, -7.0, -3.2, 1.2], ["tuck", -5.9, -0.9, 0.05, -3.6, 1.4, 0.9], ["table", 3.9, 5.6, 0.05, 9.4, -2.0, 0.6], ["lamp", 11.4, -3.2, 0.05, 6.2, 0.4, 0.7], ["pane", 6.2, 2.6, 0.05, 8.6, 0, -0.4], ["leaf", 9.6, -0.6, 0.05, 12.4, 0.5, 1.1], ["plant", 2.4, 2.6, 0.05, 1.3, 5.6, 0.5], ["line", -1.6, 3.4, 0.05, 3.2, 0.9, 0.1]]
	for k in views.size(): var v: Array = views[k]; g.sim.turn.angle = 0.6 + k * 0.05; await put(up_at(v[1], v[2], v[3])); await face(up_at(v[4], v[5], v[6])); await idle(0.7); await frames(6); _still("homes_%s" % v[0]); print("  %s: at %s, on the floor %s" % [v[0], g.body.position - up_at(0, 0, 0.0), g.body.is_on_floor()])
	g.sim.home.lock = 1.0; await put(up_at(13.2, 0.0)); await face(up_at(17.2, 0.0, 1.5)); await idle(0.7); _still("homes_hooks"); await put(up_at(15.6, 0.0)); await face(up_at(17.24, 0.0, 1.62)); await idle(0.5); _still("homes_board"); await put(up_at(13.3, -3.6)); await face(up_at(15.0, 1.9, 0.0)); await idle(0.5); _still("homes_wells")
	# With the sun under the floor, and with the lamp out.
	await put(up_at(4.6, 3.4)); await face(up_at(8.8, -0.6, 0.2)); for k in 4: g.sim.turn.angle = k * PI / 2; await frames(10); _still("homes_sun%d" % k)


## From the works to the homes by the rope, hand over hand, with the world changing over in the middle of it.
func _over() -> void:
	await put(at(2.4, -3.0, 2.0)); await face(at(2.7, 30.0, 2.7)); await idle(0.4); _still("over_below"); var rope: MillSpan = null
	for l in g.floats.lines(): rope = l; print("  a rope from %s to %s" % [l.a - MillTurn.STILL, l.b - MillTurn.STILL])
	for l in MillYards.UP: print("  above, from %s to %s" % [l.a - MillTurn.HEAD, l.b - MillTurn.HEAD])
	key(KEY_W, true); var last := g.body.position; var jump := INF; var t := Time.get_ticks_msec(); var gone := 0.0; var took := 0.0
	while not MillTurn.top(g.body.position) and Time.get_ticks_msec() - t < 40000:
		last = g.camera.global_position; var way := -g.camera.global_basis.z; var since := g.sim.time; await process_frame
		if not MillTurn.top(g.body.position): gone += last.distance_to(g.camera.global_position); took += g.sim.time - since; continue
		# The eye follows a frame behind the body. What it would have gone in that time anyway is no jump, and on a slow machine that is a good deal.
		await process_frame; var usual := gone / maxf(took, 0.01) * (g.sim.time - since); jump = absf(MillTurn.other(last).distance_to(g.camera.global_position) - usual)
		print("  over: eye moved %.2f m more or less than the usual %.2f, look turned %.1f degrees, roll %.2f" % [jump, usual, rad_to_deg((MillTurn.OVER * way).angle_to(-g.camera.global_basis.z)), g.loll])
	key(KEY_W, false); check(MillTurn.top(g.body.position), "over the middle: %s" % (g.body.position - MillTurn.STILL)); check(jump < 0.4, "and nothing jumped"); _still("over_just"); await idle(3.0); check(absf(g.loll) < 0.1, "the head comes round: %.2f" % g.loll); _still("over_after")
	# On down the ropes of that side, to the roof, and in by the stair.
	var l: MillSpan = MillYards.UP[0]
	for m in MillYards.UP: if m.at(m.nearest(g.body.position)).distance_to(g.body.position) < l.at(l.nearest(g.body.position)).distance_to(g.body.position): l = m
	await put(l.at(12.0) + Vector3(0.75, -0.6, 0)); await face(l.at(12.0)); await idle(0.3); check(g.look.get("what", "") == "line", "the rope down is seen: %s" % [g.look.get("what", "")]); await tap(KEY_E); await idle(0.4); check(g.floats.on >= 0.0, "and in the hands"); var high := g.body.position.y; await face(l.at(60.0)); key(KEY_W, true); await idle(3.0); key(KEY_W, false); check(high - g.body.position.y > 4.0, "down it, %.1f m in three seconds" % (high - g.body.position.y)); _still("over_rope"); await tap(KEY_SPACE); g.floats.leave()
	# Back up to where that rope begins: one stops there, or steps off, and is not somewhere else all at once.
	g.floats.take(l.first() + 3.0, l); await idle(0.8); await face(l.at(0.0)); key(KEY_W, true); var most := 0.0; var from := g.eye_at(); var since_ := g.sim.time
	# With the gas behind one, four seconds are enough to reach the middle, where the world changes over as it did on the way here: the body turns round its eye.
	while g.sim.time - since_ < 4.0: await physics_frame; var now := g.eye_at(); most = maxf(most, from.distance_to(now) if MillTurn.top(from) == MillTurn.top(now) else MillTurn.other(from).distance_to(now)); from = now
	key(KEY_W, false); check(most < 0.6, "no leap at its end: %.1f m, %s" % [most, g.floats.rope == MillReel.JIB])
	await put(up_at(-2.6, 1.8, 6.0)); await idle(2.5); check(g.body.is_on_floor() and absf(g.body.position.y - up_at(0, 0, 4.0).y) < 0.2, "on the roof: %s" % (g.body.position - up_at(0, 0, 0))); await put(up_at(-3.0, 0.0, 4.2)); await idle(0.4); await walk([up_at(2.7, 0.0)]); await idle(0.5); check(absf(g.body.position.y - up_at(0, 0, 0).y) < 0.2, "down the stair: %s" % (g.body.position - up_at(0, 0, 0))); await walk([up_at(-3.0, 0.0)]); await idle(0.5); check(absf(g.body.position.y - up_at(0, 0, 4.0).y) < 0.3, "and up it: %s" % (g.body.position - up_at(0, 0, 0)))


## Where one stands before a socket, and what is in the way of seeing it.
func _before(id: String) -> String:
	var o := MillMap.port(id, 0); var p := g.camera.position; var q := PhysicsRayQueryParameters3D.create(p, p + (o.origin - p) * 1.2, 3); q.exclude = [g.body.get_rid()]; var hit := g.get_world_3d().direct_space_state.intersect_ray(q)
	return "%.2f m before its face, %s in the line of sight %.2f m short of it, turned %.3f off it" % [o.basis.z.dot(p - o.origin), hit.get("collider"), o.origin.distance_to(p) - p.distance_to(hit.get("position", o.origin)), (-g.camera.basis.z).angle_to(o.origin - p)]


## What the house droid does when somebody comes at last: its line is the lamp's.
## The plant's side of the stair: round the other side its line is out to the last centimetre.
func _tuck() -> void:
	var s := g.sim; var h := s.home; await put(up_at(4.55, 0.95)); var e: Array = s.in_port("lamp", 0); await face((g.ropes[e[0]] as MillRope).plugs[e[1]].position); await idle(0.6); check(s.working("lamp") and not h.awake, "the lamp is lit and it is asleep"); check(g.hud.keys.any(func(k: Array) -> bool: return k[1] == "Unplug"), "it can be unplugged: %s" % [g.hud.keys])
	await click(); await idle(0.4); check(not g.holding.is_empty() and not s.working("lamp"), "out it goes"); _still("tuck_dark"); await walk([up_at(3.9, 0.5), up_at(2.8, 0.3), up_at(2.6, 1.6), up_at(-2.6, 1.6), up_at(-3.4, 0.0), up_at(-4.9, 0.55)]); await idle(0.8); await face(MillMap.port("stall", 0).origin); await idle(0.4); check(g.look.get("what", "") == "port", "a socket on its stall: %s, %.2f m from it, %s" % [g.look.get("what", ""), g.body.position.distance_to(MillMap.port("stall", 0).origin), _before("stall") if not g.holding.is_empty() else "NOTHING in hand"]); await click(); await idle(0.4); check(s.working("stall"), "it is fed")
	await put(up_at(-6.6, -0.9)); await face(up_at(-5.2, 1.7, 0.9)); h.charge = 0.92; await until(func() -> bool: return h.awake, 10.0); check(h.awake, "awake"); await idle(0.6); _still("tuck_wakes"); await until(func() -> bool: return h.bed > 0.45, 20.0); await face(up_at(-6.98, 2.8, 0.6)); _still("tuck_lays"); await until(func() -> bool: return h.bed >= 1.0, 10.0); check(h.bed >= 1.0, "the bed is made"); await idle(1.2); _still("tuck_made")
	await put(up_at(9.6, -2.9)); await until(func() -> bool: return h.there(MillHome.PALM), 45.0); await face(up_at(12.0, 1.2, 1.0)); await idle(0.9); _still("tuck_palm"); await until(func() -> bool: return h.lock >= 1.0, 8.0); check(h.lock >= 1.0, "the last door is open"); _still("tuck_open")


## And then it thinks of the lamp.
func _given() -> void:
	var s := g.sim; var h := s.home; await put(up_at(-6.6, -0.6)); await idle(0.5); h.awake = true; h.charge = 1.0; h.bed = 1.0; h.knows = MillHome.KNOWS; h.lock = 1.0; h.along = h.metre(4); var e: Array = s.in_port("lamp", 0); s.unplug(e[0], e[1]); s.plug(e[0], e[1], "stall", 0); s._solve(); check(s.working("stall") and not s.working("lamp"), "its line is in and the lamp is out")
	await until(func() -> bool: return not h.carries.is_empty(), 12.0); check(not h.carries.is_empty(), "it takes its own line out"); await face(h.stands() + Vector3(0, 0.8, 0)); await idle(0.5); _still("given_takes"); await put(up_at(7.2, 3.2)); await until(func() -> bool: return h.along > h.metre(8), 30.0); await face(h.stands() + Vector3(0, 0.8, 0)); _still("given_brings")
	await until(func() -> bool: return s.working("lamp"), 15.0); check(s.working("lamp") and s.flags.has("given"), "and the lamp is lit"); await idle(0.5); _still("given_lit"); h.charge = 0.05; await until(func() -> bool: return not h.awake, 45.0); check(not h.awake and h.there(MillHome.REST), "and it goes back and sleeps")


## The other way through that door, and what hangs behind it, brought home.
func _board() -> void:
	var s := g.sim; await put(up_at(11.5, 0.0)); await face(up_at(12.4, 0.0, 1.2)); await idle(0.4); key(KEY_Q, true); await idle(1.5); _still("board_cut"); await until(func() -> bool: return s.home.cut >= 1.0, 25.0); key(KEY_Q, false); check(s.home.cut >= 1.0, "cut, %.2f" % s.home.cut); await until(func() -> bool: return s.home.lock >= 1.0, 6.0)
	await walk([up_at(12.4, 0.0), up_at(15.6, 0.0)]); check(g.body.position.x > up_at(15, 0).x, "through it"); await face(up_at(17.24, 0.0, 1.62)); await idle(0.4); g._press(); g._release(); await idle(0.8); check(g.carrying >= 0 and s.items[g.carrying].kind == MillHome.BOARD, "the board is in the hands"); await face(up_at(13.0, 0.0, 1.2)); await idle(0.4); _still("board_held")
	var n := g.carrying; g.let_go(); await put(Vector3(4.4, 0.05, 150.5)); g.things[n].position = Vector3(4.4, 1.0, 149.0); await idle(0.8); check(s.flags.has("board"), "and it is home")


# --- what it was for ---------------------------------------------------------------------------------

## Home, set in its ring, and put to work: a girder thrown in, a beam poured, and the beam taken away.
func _cast() -> void:
	var s := g.sim; var h := s.heart; s.flags.gap = true; await put(Vector3(23.7, 0.05, 58.4)); await face(MillMap.place("heart", Vector3(0, 1.42, 0.2))); await idle(0.5); check(g.look.get("machine", "") == "heart" and _words().is_empty(), "an empty ring offers nothing: %s" % [g.hud.keys]); _still("cast_empty")
	s.pot.where = MillPot.HOME; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fire.lit = true; for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	s.on.strike = true; s.store.metal = 30; s._solve(); await idle(0.6); check(h.strong, "the fire is behind it"); await put(Vector3(23.6, 0.05, 53.0)); await face(Vector3(26.9, 1.2, 57.6)); await idle(0.4); _still("cast_stands")
	var n := s.add_steel(MillSteel.whole([MillSteel.part("girder", 2.4)]), MillHeart.PLATE + Vector3(0, 0.5, 0)); g._embody(n); await until(func() -> bool: return h.lifts.size() == 3 and h.lifts[1] > 0.45, 6.0); check(s.items[n].where == MillHeart.ID, "it takes a girder off the plate"); _still("cast_lifts"); await until(func() -> bool: return h.melts > 0.0, 5.0); await idle(0.1); check(not g.things.has(n), "and it is gone into it"); await idle(4.0); _still("cast_melts")
	h.melts = 1.0; var had: int = s.store.metal; await until(func() -> bool: return h.melts <= 0.0, 4.0); check(s.store.metal > had, "metal: %d and then %d" % [had, s.store.metal])
	await put(Vector3(23.7, 0.05, 58.4)); await face(MillMap.place("heart", Vector3(0, 1.42, 0.2))); await idle(0.4); check(g.hud.keys.any(func(k: Array) -> bool: return k[1] == "Cast"), "it can be asked: %s" % [g.hud.keys]); await tap(KEY_E); await idle(0.4); check(g.hud.list.size() == MillHeart.CASTS.size(), "what for: %d things" % g.hud.list.size()); _still("cast_list"); g._make(0); check(h.casting == "beam" and g.hud.list.is_empty(), "a beam")
	h.left = 6.0; await until(func() -> bool: return h.casting == "", 12.0); await idle(0.1); n = h.in_bed(s); check(n >= 0 and g.things.has(n), "it lies in the bed"); await put(Vector3(24.6, 0.05, 63.2)); await face(MillHeart.BED); await idle(0.3); _still("cast_poured"); await idle(1.5); check(g.things[n].position.distance_to(MillHeart.BED) < 0.2 and absf(g.things[n].global_basis.x.y) < 0.03, "and lies level in it: %s, %.2f" % [g.things[n].position - MillHeart.BED, g.things[n].global_basis.x.y])
	await put(Vector3(25.3, 0.05, 61.0)); await face(MillHeart.BED - Vector3(0, 0.08, 0)); await idle(0.4); check(g.look.get("item", -1) == n, "it is seen: %s" % [g.look.get("what", "")]); g._press(); await idle(0.4); key(KEY_S, true); await idle(3.0); key(KEY_S, false); g._release(); check(g.things[n].position.distance_to(MillHeart.BED) > 0.6, "and can be hauled out: %.1f m" % g.things[n].position.distance_to(MillHeart.BED)); _still("cast_hauled"); check(h.in_bed(s) < 0 and h.wants(s) == "", "the bed is free: %s" % h.wants(s)); await idle(4.0); _still("cast_cools"); await idle(7.0); _still("cast_dulls"); await idle(12.0); _still("cast_cold")
