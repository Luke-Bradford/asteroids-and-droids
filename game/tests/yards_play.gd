extends "res://tests/deep_play.gd"
## Long Tom, played for real: hold of the still point, down the shaft from landing to landing, and back up by the hoist's rope.
## AAD_SANDBOX=1 PART=down|look godot --path game -s tests/yards_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART")
	match part:
		"down": await _down()
		"look": await _look()
	check(_errors.count == 0, "no script or shader errors"); print("YARDS PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, y: float, z := 0.0) -> Vector3: return MillTurn.STILL + Vector3(x, y, z)


## What it looks like, a quarter of a turn apart.
func _look() -> void:
	await put(at(0, -1, 13.0)); await face(at(0, 0, 0)); await frames(30)
	for k in 4: g.sim.turn.angle = k * PI / 2; await frames(8); _still("ring%d" % k)
	await put(at(0, 0, 0)); await face(at(0.4, 60, 0.3)); await frames(10); _still("up"); await face(at(0.5, -60, 0.2)); await frames(10); _still("under")
	for k in 3: var y := -18.0 - 36.0 * k; await put(at(-1.5, y + 0.05, 2.0)); await face(at(2.5, y + 1.0, -2.0)); g.sim.turn.angle = 1.1 + k * 1.3; await idle(1.0); _still("landing%d" % k)
	await put(at(-0.2, -101.95, 1.8)); await face(at(2.7, -99.0, -2.7)); await idle(0.5); _still("hook"); await put(at(0.2, -1.0, 0.8)); await face(at(2.9, 4.6, -2.7)); await frames(10); _still("wheel")
	await put(at(-2.4, -65.95, 0)); await face(at(0, -64.0, 8.0))
	for k in 6: g.sim.turn.angle = k * TAU / 6.0; await frames(8); _still("sun%d" % k)


## Seven landings, stepped off one after another, and where each fall ends.
func _down() -> void:
	await put(at(2.4, 0.0)); await face(at(2.4, -60.0, 0.1)); key(KEY_W, true); var began := Time.get_ticks_msec(); await until(func() -> bool: return g.body.position.y < at(0, -40).y, 40.0); key(KEY_W, false); check(g.body.position.y < at(0, -39).y, "down by hand, where nothing weighs much: %s in %.0f s" % [g.body.position - MillTurn.STILL, (Time.get_ticks_msec() - began) / 1000.0])
	if g.body.position.y > at(0, -39).y: _touching()
	await put(at(-1.0, -41.95)); await idle(1.2); check(g.body.is_on_floor(), "feet on a landing: %s" % (g.body.position - MillTurn.STILL))
	for k in range(2, 7):
		var y := -18.0 - 12.0 * k; await face(at(20, y + 1.0)); key(KEY_W, true); await until(func() -> bool: return g.body.position.x > at(1.3, 0).x, 6.0); key(KEY_W, false); var t := Time.get_ticks_msec(); var most := 0.0
		while not (g.body.is_on_floor() and g.body.position.y < at(0, y - 8.0).y) and Time.get_ticks_msec() - t < 20000: await process_frame; most = maxf(most, g.body.velocity.length())
		if absf(g.body.position.y - at(0, y - 12.0).y) >= 0.3: _touching(); _still("stuck"); break
		print("  fell to %s in %.1f s, at most %.1f m/s" % [g.body.position - MillTurn.STILL, (Time.get_ticks_msec() - t) / 1000.0, most]); check(absf(g.body.position.y - at(0, y - 12.0).y) < 0.3, "on landing %d" % (k + 2)); await idle(0.4)
	_still("foot"); await put(at(2.2, -101.9, -2.2)); await face(at(2.7, -100.5, -2.7)); await idle(0.2); check(g.look.get("what", "") == "line", "the rope is seen: %s" % [g.look.get("what", "")]); await tap(KEY_E); await idle(0.5); check(g.floats.on >= 0.0, "and in the hands"); await face(at(2.7, -40.0, -2.6)); key(KEY_W, true); key(KEY_SHIFT, true)
	await until(func() -> bool: return g.body.position.y > at(0, -20).y, 40.0); key(KEY_W, false); key(KEY_SHIFT, false); check(g.body.position.y > at(0, -21).y, "up again hand over hand, at %s" % (g.body.position - MillTurn.STILL)); _still("top")


## What it is held up by, for whoever has to mend that.
func _touching() -> void:
	for k in g.body.get_slide_collision_count(): var c := g.body.get_slide_collision(k); print("  against %s at %s, facing %s" % [(c.get_collider() as Node).get_parent().name, c.get_position() - MillTurn.STILL, c.get_normal()])
	var hit := KinematicCollision3D.new(); if g.body.test_move(g.body.global_transform, Vector3(0, -0.3, 0), hit): print("  over %s at %s, facing %s" % [(hit.get_collider() as Node).get_parent().name, hit.get_position() - MillTurn.STILL, hit.get_normal()])
	print("  near %s, feet %s, off %.1f, going %s" % [g.floats.near, g.floats.footed, g.floats._off, g.body.velocity])
