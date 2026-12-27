extends "res://tests/deep_play.gd"
## Light carried by hand, at the Parasol, played for real.
## AAD_SANDBOX=1 PART=look|door|shade godot --path game -s tests/parasol_play.gd

const AT := MillParasol.AT


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); g.dread.wait = 9999.0
	match part:
		"look": await _look()
		"door": await _door()
		"shade": await _shade()
	check(_errors.count == 0, "no script or shader errors"); print("PARASOL PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, y: float, z: float) -> Vector3: return AT + Vector3(x, y, z)
func glare() -> MillGlare: return g.sim.parasol.glare
## The shaft lies so far round, and stays there.
func lay(round_: float) -> void: glare().turn = fposmod(round_, TAU); glare().rate = 0.0; glare().brake = 1.0
func foil(p: Vector3, fuel := 1.0) -> int: var n := g.sim.add(MillParasol.FOIL, p); g.sim.items[n].fuel = fuel; g._embody(n); return n


func _look() -> void:
	lay(0.0); await put(at(31, 0.05, -14)); await idle(1.5); await face(at(38, 0.6, 2)); await idle(0.6); _still("shaft")
	lay(0.35); await face(at(44, 1.4, 9)); await idle(0.6); _still("edge"); lay(PI); await idle(0.6); _still("dark"); lay(0.12); var n := foil(at(31.5, 1.2, -12.0)); await idle(0.5); await face(g.things[n].position); await idle(0.3); _still("sheet")


## A door that runs off the sun, under an eave where the sun never is.
func _door() -> void:
	lay(0.18); var n := foil(at(33.0, 1.2, 3.2)); await put(at(33.0, 0.05, 5.0)); await idle(1.0); check(g.floats.footed, "feet hold"); await face(g.things[n].position); await idle(0.3); await click(); await idle(0.3); check(g.carrying == n, "taken up: %s" % [g.look])
	check(await walk([at(36.5, 0, 7.6)]), "into the light: %s" % (g.body.position - AT)); await face(at(43.9, 1.45, 10.2)); await idle(1.0); _still("aim"); var s := g.sim.parasol; print("  plate gets %.0f W, falls %.2f, beams %d" % [s.gets[0], glare().falls((g.things[n] as MillItem).position - AT, glare().sheets[0]), glare().beams().size()])
	check(await until(func() -> bool: return s.door > 0.3, 8.0), "the door runs while there is light on its plate: %.2f" % s.door); _still("runs"); await face(at(40, 1.4, -4)); await idle(0.5); var was := s.door; await idle(1.0); check(s.door == was, "and stops when there is not: %.2f" % s.door)
	await face(at(43.9, 1.45, 10.2)); await idle(0.6); await click(); await idle(1.5); check(g.carrying < 0 and s.gets[0] > 900.0, "let go of, it stays as it was held, and goes on: %.0f W" % s.gets[0]); _still("left"); check(await until(func() -> bool: return s.door >= 1.0, 12.0), "until the way is open")
	check(await walk([at(41.0, 0, 6.0), at(43.0, 0, 8.0), at(46.5, 0, 8.0)]), "and in: %s" % (g.body.position - AT)); await face(at(38, 1.2, 8)); await idle(0.5); _still("inside")


func _shade() -> void:
	lay(0.0); var c := g.sim.chill; g.sim.worn.erase(MillMap.COAT); await put(at(35, 0.05, 0)); await idle(6.0); var bare := c.heat(); check(bare > 0.1, "it gets hot in the light: %.2f" % bare); _still("hot")
	var n := foil(at(35, 1.2, -1.2)); await face(g.things[n].position); await idle(0.2); await click(); await idle(0.3); await tap(KEY_E); await idle(1.0); check(g.parasol.shades, "it is held overhead"); _still("overhead"); var was := c.heat(); await idle(4.0); check(c.heat() < was, "and under it one cools: %.2f to %.2f" % [was, c.heat()])
	check(await walk([at(35, 0, 6.0)]), "walking with it"); check(glare().falls(g.body.position - AT + Vector3(0, 1.3, 0)) < 0.05, "still in its shadow"); await tap(KEY_E); await idle(0.5); check(not g.parasol.shades, "and lowered again")
	await click(); await put(at(35, 0.05, 0)); check(await until(func() -> bool: return g.body.position.distance_to(MillParasolRoom.WAKES) < 2.0, 60.0), "stay in it and one is wound back: %.2f" % c.heat())
