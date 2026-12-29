extends "res://tests/garden_play.gd"
## The last door, those behind it, and how they go, played for real. AAD_SANDBOX=1 PART=door|sits|table godot --path game -s tests/forty_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART"); await _late(); _plant(); _burning(); _there(); _knocks()
	match part:
		"door": await _door()
		"sits": await _sits()
		"table": await _table()
	check(_errors.count == 0, "no script or shader errors"); print("FORTY PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## The Sitter is at the door, and has been answered once.
func _knocks() -> void:
	var s := g.sim; s.flags[MillParasol.SEEN] = true; s.flags.nurse = true; s.voyage.here = MillVoyage.INNER; s.voyage.bound = MillVoyage.INNER; s.belt.off = s.voyage.rocks(); s.on.intake = false; s.on.lance = false; s.power.solve(s); s.parasol.sitter.awake = true
	var n := s.parasol.nurse; n.home = true; n.gone = MillNurse.long(); n.at = MillNurse.WAY[-1]; n.what = MillNurse.STAYS; n.since = 0.0
func _opened(up: int) -> void: var f := g.sim.forty; f.trust = MillForty.OPENS; f.weld = 1.0; f.open = 1.0; f.up = up; g.sim.flags.forty = true; var n := g.sim.parasol.nurse; n.gone = 99.0; n.at = MillNurse.IN[-1]; n.what = MillNurse.TENDS


func _door() -> void:
	var s := g.sim; var f := s.forty; var door := MillFortyRoom.AT; await put(door + Vector3(-1.9, 0.05, -4.2)); await face(door + Vector3(0, 1.4, 0)); await idle(1.0); _still("shut"); var shut := g.body.position
	# It cannot be walked through, or cut.
	await steer(door + Vector3(-0.5, 0, 1.0), 0.4, 4.0); check(g.body.position.z < door.z - 0.4, "it is shut: %.2f" % g.body.position.z); g.sim.bodies[0].armed = true; await face(door + Vector3(-0.1, 1.3, -0.25)); await idle(0.4); var knocks := g.forty._hard; key(KEY_Q, true); await idle(1.2); key(KEY_Q, false); check(knocks == 0.0 and g.forty._hard > 0.0 and f.weld == 0.0, "cut at, it answers with one hard knock"); await put(shut); await face(door + Vector3(0, 1.4, 0))
	f.trust = MillForty.LOWER; f.stood = MillForty.STANDS; s.parasol.nurse.since = MillNurse.REST; check(await until(func() -> bool: return f.trust == MillForty.SLIP, 40.0), "it has stood there for a day: %d" % f.trust); await idle(0.5); await put(door + Vector3(-1.1, 0.05, -1.75)); await face(door + Vector3(-0.34, 0.0, -0.78)); await idle(0.6); _still("slip"); await put(shut); await face(door + Vector3(0, 1.4, 0))
	s.garden.plots[0] = 1.0; await until(func() -> bool: return s.parasol.nurse.what == MillNurse.STAYS, 30.0); s.parasol.nurse.since = MillNurse.REST; check(await until(func() -> bool: return f.trust == MillForty.OPENS, 40.0), "and it is green"); await until(func() -> bool: return f.weld > 0.12, 12.0); _still("weld1"); await until(func() -> bool: return f.weld > 0.55, 30.0); _still("weld2"); await until(func() -> bool: return f.weld >= 1.0 and f.open > 0.3, 40.0); _still("stuck"); await until(f.opened, 12.0); await idle(0.6); _still("open")
	check(await until(func() -> bool: return s.parasol.nurse.what == MillNurse.TENDS, 40.0), "the Sitter has gone in: %d" % s.parasol.nurse.what); check(await walk([door + Vector3(0, 0, -2.2), door + Vector3(0, 0, 0.4), door + Vector3(-0.2, 0, 1.6)]), "and so can anybody: %s" % g.body.position); await face(door + Vector3(-0.5, 1.2, 9.0)); await idle(0.8); _still("room"); await face(door + MillFortyRoom.TABLE + Vector3(-0.4, 0.9, 0)); await idle(0.8); _still("day"); check(await walk([door + Vector3(-0.4, 0, 12.0)]), "down to the end of it"); await face(door + Vector3(0, 1.3, 0)); await idle(0.6); _still("back"); await face(door + Vector3(-3.4, 2.4, 13.2)); await idle(0.4); _still("strokes")


func _sits() -> void:
	var s := g.sim; var f := s.forty; _opened(1); await idle(0.6); await put(MillFortyRoom.AT + Vector3(-0.6, 0.05, 3.6)); await face(MillSleep.STALLS[MillSleep.SITS] + Vector3(0, 0.46, 0)); await idle(0.6); _still("stools"); check(g.look.get("stall", -1) == MillSleep.SITS, "a stool to sit on: %s" % [g.look]); await tap(KEY_E); await idle(1.2); check(g.dream.lying() and s.sleep.sitting(), "and sits"); _still("sits")
	await tap(KEY_E); check(await real(func() -> bool: return f.up == 2 and not s.sleep.asleep, 90.0), "time goes by until they wake: %d, %.0f" % [f.up, f.sat]); await idle(1.5); _still("woken"); await tap(KEY_SPACE); await idle(1.0); check(not g.dream.lying() and g.body.position.x > MillSleep.STALLS[4].x + 0.5, "up again: %s" % g.body.position); await face(MillFortyRoom.AT + Vector3(-2.6, 1.0, 3.8)); await idle(0.6); _still("up"); await idle(1.0); check(g.look.get("stall", -1) < MillSleep.SITS, "nobody else has to be sat with: %s" % [g.look])


func _table() -> void:
	var s := g.sim; _opened(40); await idle(0.6); check(g.forty.folk.size() == 40, "forty of them: %d" % g.forty.folk.size()); var c := Vector3(0, 0, MillView.CREW)
	for v: Array in [["hall", c + Vector3(-6.5, 0.05, 4.0), Vector3(3.0, 1.2, 135)], ["garden", c + Vector3(6.0, 0.05, 17.0), Vector3(0, 1.0, 136)], ["counter", c + Vector3(7.6, 0.05, 25.5), Vector3(12.4, 1.1, 130.0)], ["bench", c + Vector3(8.4, 0.05, 15.0), Vector3(12.4, 0.9, 125.5)], ["window", c + Vector3(-7.4, 0.05, 20.0), Vector3(-12.6, 1.1, 126.0)], ["left", c + Vector3(-8.0, 0.05, 38.6), Vector3(-12.4, 0.9, 150.6)], ["door", c + Vector3(0.6, 0.05, 40.0), MillFortyRoom.AT + Vector3(0, 1.3, 0)], ["empty", MillFortyRoom.AT + Vector3(0, 0.05, 1.4), MillFortyRoom.AT + Vector3(0, 1.1, 9.0)]]: await put(v[1]); await face(v[2]); await idle(1.4); _still("folk_" + v[0])
	# Another day, and everybody is somewhere else, by their own feet or while nobody looks.
	await put(c + Vector3(-6.5, 0.05, 4.0)); await face(Vector3(3.0, 1.2, 135)); var was := g.forty.folk.map(func(p: MillPeople) -> Vector3: return p.position); s.sleep.days += 1.0; await idle(6.0); _still("folk_walks"); check(g.forty.folk.filter(func(p: MillPeople) -> bool: return p.going()).size() > 25, "they get up and go"); check(await until(func() -> bool: return not g.forty.folk.any(func(p: MillPeople) -> bool: return p.going()), 120.0), "and get there: %s" % [g.forty.folk.filter(func(p: MillPeople) -> bool: return p.going()).map(func(p: MillPeople) -> Vector3: return p.position)]); var moved := range(40).filter(func(k: int) -> bool: return was[k].distance_to(g.forty.folk[k].position) > 0.5).size(); check(moved > 30, "somewhere else: %d" % moved); _still("folk_after")
