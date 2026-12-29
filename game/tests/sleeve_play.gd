extends "res://tests/mill_play.gd"
## Two hoops and some stones in the mill hall, played for real.
## AAD_SANDBOX=1 PART=stone|walk|lift godot --path game -s tests/sleeve_play.gd

const A := Vector3(3.6, 0.72, 121.0)
const B := Vector3(-3.6, 0.72, 127.0)


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART"); await _set_up()
	match part:
		"stone": await _stone()
		"walk": await _walk()
		"lift": await _lift()
		"fall": await _fall()
	check(_errors.count == 0, "no script or shader errors"); print("SLEEVE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func put(p: Vector3) -> void: g.body.position = p; g._was_at = p; g.body.velocity = Vector3.ZERO; g._eye = INF; await frames(6)
func s() -> MillSleeve: return g.sim.sleeve
func hoop(k: int) -> MillItem: return g.things[s().ids[k]]
## One facing down the hall and the other across it, both on their feet.
func _set_up() -> void:
	preload("res://dev/crew_stills.gd").power(g); g.sim.open = 1.0; await put(Vector3(0, 0.05, 121)); await idle(3.0)
	for k in 2: s().ids[k] = g.sim.add(MillSleeve.KIND, [A, B][k], [180.0, 90.0][k]); g._embody(s().ids[k]); s().set_[k] = true; hoop(k).position.y = 0.67
	await idle(1.0)
func stone(p: Vector3, what := "Rubble") -> int: var n := g.sim.add(what, p); g._embody(n); return n


func _stone() -> void:
	print("  the hoops stand at ", hoop(0).position, " and ", hoop(1).position); check(hoop(0).basis.y.y > 0.98, "they stand by themselves"); await put(A + Vector3(0.9, -0.6, -2.4)); await face(A); await idle(4.0); _still("in")
	var n := stone(A + Vector3(0.2, 0, -1.6)); await idle(0.4); await face(g.things[n].position); await idle(0.3); await click(); await idle(0.5); check(g.carrying == n, "a stone in hand"); await put(A + Vector3(0, -0.6, -2.6)); await face(A); await idle(0.5); _still("held")
	key(KEY_W, true); var ok := await until(func() -> bool: return g.sim.items[n].where == MillSleeve.IN, 3.0); key(KEY_W, false); check(ok, "pushed in"); check(g.carrying < 0 and s().bears[0] == 30.0, "out of the hands, and on the hoop: %s" % [s().bears]); _still("gone"); await put(A + Vector3(-1.6, -0.6, -1.6)); await face(B)
	check(await until(func() -> bool: return g.sim.items[n].where == "world", 4.0), "and out"); await idle(0.1); _still("out"); await idle(1.0); var t: MillItem = g.things[n]; check(t.position.distance_to(B) < 4.0, "by the other: %s" % t.position); check(s().bears[0] == 30.0 and s().bears[1] == -30.0, "in balance they are not: %s" % [s().bears]); await face(t.position); await idle(0.4); _still("lies"); print("  hoops at ", hoop(0).position, hoop(1).position)
	# Back again by itself, thrown.
	t.stand(Transform3D(Basis.IDENTITY, B + hoop(1).basis.z * 1.2)); t.loose(); t.linear_velocity = -hoop(1).basis.z * 4.0 + Vector3(0, 1.0, 0); ok = await until(func() -> bool: return g.sim.items[n].where == MillSleeve.IN, 2.0); check(ok, "thrown in at that one: %s" % t.position); await idle(3.6); check(s().bears[0] == 0.0 and s().bears[1] == 0.0 and t.position.distance_to(A) < 5.0, "and all is even: %s" % t.position)
	# From behind it is shut.
	t.stand(Transform3D(Basis.IDENTITY, A - hoop(0).basis.z * 1.2)); t.loose(); t.linear_velocity = hoop(0).basis.z * 2.0; await idle(1.0); check(g.sim.items[n].where == "world", "its back is shut")


func _walk() -> void:
	await put(A + Vector3(0, -0.6, -3.0)); await face(A); await idle(4.0); _still("self"); key(KEY_W, true); var ok := await until(func() -> bool: return g.sleeves.inside(), 3.0); key(KEY_W, false); check(ok, "in: %s" % g.body.position); await idle(1.0); _still("way1"); await idle(1.3); _still("way2"); check(await until(func() -> bool: return not g.sleeves.inside(), 3.0), "out"); await idle(0.4); _still("there"); check(g.body.position.distance_to(B) < 3.0, "at the other: %s" % g.body.position)
	await idle(1.0); await face(B); _still("back"); key(KEY_W, true); await idle(1.5); key(KEY_W, false); check(not g.sleeves.inside(), "it is too narrow to go back"); await put(Vector3(B.x, 0.05, B.z) + hoop(1).basis.z * 1.2 + Vector3(0, 0, 2.0)); var n := stone(B + hoop(1).basis.z * 0.9); g.things[n].linear_velocity = -hoop(1).basis.z * 3.0; await idle(0.6); check(g.sim.items[n].where == MillSleeve.IN, "a stone first"); await put(Vector3(B.x, 0.05, B.z) + hoop(1).basis.z * 2.4); await face(B); key(KEY_W, true); ok = await until(func() -> bool: return g.sleeves.inside(), 3.0); key(KEY_W, false); check(ok, "and then oneself"); await idle(4.0); check(g.body.position.distance_to(A) < 3.5, "home: %s" % g.body.position)


func _lift() -> void:
	for k in 4: var n := stone(A + hoop(0).basis.z * 0.9 + Vector3(0, 0.1, 0), "Rubble" if k < 3 else "JunkMotor"); g.things[n].linear_velocity = -hoop(0).basis.z * 4.0; await idle(0.6); check(g.sim.items[n].where == MillSleeve.IN, "stone %d is in" % k)
	await put(B + Vector3(3.0, -0.6, 2.0)); await face(B); await idle(1.0); _still("before"); await idle(4.0); print("  weighs ", s().weighs(1), " at ", hoop(1).position); _still("rises"); check(s().weighs(1) < -90.0, "lighter than nothing"); check(hoop(1).position.y < 0.7, "but it was set down, and holds: %s" % hoop(1).position)
	# Taken hold of, it takes one with it.
	await put(Vector3(B.x, 0.05, B.z) - hoop(1).basis.z * 1.5); await face(hoop(1).position); await idle(0.3); await click(); await idle(0.1); check(g.carrying == s().ids[1], "in hand: %s" % [g.look]); var was := g.body.position.y; await idle(2.0); print("  ", was, " to ", g.body.position.y); _still("up"); print("  hoop ", hoop(1).position); check(g.body.position.y > was + 1.5, "and up one goes: %.1f" % g.body.position.y)
	# Let go of up there it is gone to the roof, and one comes down.
	await click(); await idle(3.0); print("  the hoop is at ", hoop(1).position, " one is at ", g.body.position); _still("roof"); check(hoop(1).position.y > 5.0 and g.body.position.y < 0.3, "it went up and one came down")


## Flat on the floor, and on a wall: out of the one at the speed one fell into the other.
func _fall() -> void:
	hoop(0).stand(Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(A.x, 0.142, A.z))); await idle(0.3); await put(A + Vector3(0, 5.0, 0)); g.pitch = -1.2; var ok := await until(func() -> bool: return g.sleeves.inside(), 3.0); check(ok, "fallen in"); await until(func() -> bool: return not g.sleeves.inside(), 5.0); var out := Vector2(g.body.velocity.x, g.body.velocity.z).length(); await idle(0.1); _still("shot"); print("  out at ", out); check(out > 5.0, "as fast as one went in"); await idle(1.0); print("  lands ", g.body.position)
	# Taken up and let go of, with nothing owed: it drops, and holds where it lands.
	s().bears.fill(0.0)
	await put(Vector3(B.x, 0.05, B.z) - hoop(1).basis.z * 1.5); await face(hoop(1).position); await idle(0.3); await click(); await idle(0.4); check(g.carrying == s().ids[1] and not s().set_[1], "off its feet: %s" % [g.look]); _still("carried"); await click(); await idle(2.5); check(s().set_[1], "and where it lands it holds: %s" % hoop(1).position); _still("landed")
	# Face to face, with oneself between: in the one ahead is seen one's own back, as it was.
	hoop(0).stand(Transform3D(Basis(Vector3.UP, PI), Vector3(0.6, 0.67, 124.0))); hoop(1).stand(Transform3D(Basis.IDENTITY, Vector3(0.6, 0.67, 118.4))); s().set_ = [true, true]; await put(Vector3(0.6, 0.05, 121.2)); await face(hoop(0).position); await idle(4.0); _still("me"); key(KEY_D, true); await idle(0.4); key(KEY_D, false); await idle(1.5); _still("behind")
