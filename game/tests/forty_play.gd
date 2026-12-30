extends "res://tests/garden_play.gd"
## The last door, those behind it, and how they go, played for real. AAD_SANDBOX=1 PART=door|sits|table|feeds|boards|goes godot --path game -s tests/forty_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART"); await _late(); _plant(); _burning(); _there(); _knocks()
	match part:
		"door": await _door()
		"sits": await _sits()
		"table": await _table()
		"feeds": await _feeds()
		"boards": await _boards()
		"goes": await _goes()
	check(_errors.count == 0, "no script or shader errors"); print("FORTY PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); Node.print_orphan_nodes(); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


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
	s.garden.plots.fill(1.0); s.garden.sown = true; s.garden.wet = MillGarden.NEEDS; check(g.sim.story._left(s)[0] == "Answer them", "they are to be answered"); var by := MillGarden.MIDDLE + (MillGarden.handful(2) - MillGarden.MIDDLE) * Vector3(1.62, 0, 1.62); await put(by + Vector3(0, 0.05, 0)); await face(MillGarden.handful(2)); await idle(0.8); _still("bed")
	check(g.look.get("what", "") == "bed" and "Pick" in g.hud.keys.map(func(k: Array) -> String: return k[1]), "the bed is to hand: %s" % [g.look]); await tap(KEY_E); await idle(0.8); check(g.carrying >= 0 and s.items[g.carrying].kind == "Greens", "something green in hand"); _still("leaf")
	await steer(door + Vector3(-0.9, 0, -4.0), 0.5, 20.0); await steer(door + Vector3(-0.3, 0, -1.6), 0.3); await face(door + MillForty.EYE); await idle(0.6); _still("shows"); check(await until(func() -> bool: return f.trust == MillForty.OPENS, 8.0), "and they see it"); g._release(); await put(shut); await face(door + Vector3(0, 1.4, 0)); await until(func() -> bool: return f.weld > 0.12, 12.0); _still("weld1"); await until(func() -> bool: return f.weld > 0.55, 30.0); _still("weld2"); await until(func() -> bool: return f.weld >= 1.0 and f.open > 0.3, 40.0); _still("stuck"); await until(f.opened, 12.0); await idle(0.6); _still("open")
	check(await until(func() -> bool: return s.parasol.nurse.what == MillNurse.TENDS, 40.0), "the Sitter has gone in: %d" % s.parasol.nurse.what); check(await walk([door + Vector3(0, 0, -2.2), door + Vector3(0, 0, 0.4), door + Vector3(-0.2, 0, 1.6)]), "and so can anybody: %s" % g.body.position); await face(door + Vector3(-0.5, 1.2, 9.0)); await idle(0.8); _still("room"); await face(door + MillFortyRoom.TABLE + Vector3(-0.4, 0.9, 0)); await idle(0.8); _still("day"); check(await walk([door + Vector3(-0.4, 0, 12.0)]), "down to the end of it"); await face(door + Vector3(0, 1.3, 0)); await idle(0.6); _still("back"); await face(door + Vector3(-3.4, 2.4, 13.2)); await idle(0.4); _still("strokes")


func _sits() -> void:
	var s := g.sim; var f := s.forty; _opened(1); await idle(0.6); await put(MillFortyRoom.AT + Vector3(-0.6, 0.05, 3.6)); await face(MillSleep.STALLS[MillSleep.SITS] + Vector3(0, 0.46, 0)); await idle(0.6); _still("stools"); check(g.look.get("stall", -1) == MillSleep.SITS, "a stool to sit on: %s" % [g.look]); await tap(KEY_E); await idle(1.2); check(g.dream.lying() and s.sleep.sitting(), "and sits"); _still("sits")
	await tap(KEY_E); check(await real(func() -> bool: return f.up == 2 and not s.sleep.asleep, 90.0), "time goes by until they wake: %d, %.0f" % [f.up, f.sat]); await idle(1.5); _still("woken"); await tap(KEY_SPACE); await idle(1.0); check(not g.dream.lying() and g.body.position.x > MillSleep.STALLS[4].x + 0.5, "up again: %s" % g.body.position); await face(MillFortyRoom.AT + Vector3(-2.6, 1.0, 3.8)); await idle(0.6); _still("up"); await idle(1.0); check(g.look.get("stall", -1) < MillSleep.SITS, "nobody else has to be sat with: %s" % [g.look])


func _table() -> void:
	var s := g.sim; _opened(40); await idle(0.6); check(g.forty.folk.size() == 40, "forty of them: %d" % g.forty.folk.size()); var c := Vector3(0, 0, MillView.CREW)
	for v: Array in [["hall", c + Vector3(-6.5, 0.05, 4.0), Vector3(3.0, 1.2, 135)], ["garden", c + Vector3(6.0, 0.05, 17.0), Vector3(0, 1.0, 136)], ["counter", c + Vector3(7.6, 0.05, 25.5), Vector3(12.4, 1.1, 130.0)], ["bench", c + Vector3(8.4, 0.05, 15.0), Vector3(12.4, 0.9, 125.5)], ["window", c + Vector3(-7.4, 0.05, 20.0), Vector3(-12.6, 1.1, 126.0)], ["left", c + Vector3(-8.0, 0.05, 38.6), Vector3(-12.4, 0.9, 150.6)], ["door", c + Vector3(0.6, 0.05, 40.0), MillFortyRoom.AT + Vector3(0, 1.3, 0)], ["empty", MillFortyRoom.AT + Vector3(0, 0.05, 1.4), MillFortyRoom.AT + Vector3(0, 1.1, 9.0)]]: await put(v[1]); await face(v[2]); await idle(1.4); _still("folk_" + v[0])
	# Another day, and everybody is somewhere else, by their own feet or while nobody looks.
	await put(c + Vector3(-6.5, 0.05, 4.0)); await face(Vector3(3.0, 1.2, 135)); var was := g.forty.folk.map(func(p: MillPeople) -> Vector3: return p.position); s.sleep.days += 1.0; await idle(6.0); _still("folk_walks"); check(g.forty.folk.filter(func(p: MillPeople) -> bool: return p.going()).size() > 25, "they get up and go"); check(await until(func() -> bool: return not g.forty.folk.any(func(p: MillPeople) -> bool: return p.going()), 120.0), "and get there: %s" % [g.forty.folk.filter(func(p: MillPeople) -> bool: return p.going()).map(func(p: MillPeople) -> Vector3: return p.position)]); var moved := range(40).filter(func(k: int) -> bool: return was[k].distance_to(g.forty.folk[k].position) > 0.5).size(); check(moved > 30, "somewhere else: %d" % moved); _still("folk_after")


## All of it so but for the hoops: she lies at the Gate, they are up, the ring is whole and there is something in the boat to burn.
func _away() -> void:
	_opened(40); var s := g.sim; s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; s.belt.off = s.voyage.rocks(); s.flags.gate = true; s.gate.ring.strap = false; s.gate.ring.along = MillRing.LONG; s.gate.ring.kelvin = 80.0; var plant := -1
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: plant = n
	check(plant >= 0, "what she was built round"); if s.items[plant].where != MillTender.seat("dray"): s.items[plant].where = MillTender.seat("dray"); g._stand(plant)
	s.power.solve(s); await idle(0.3)
func _pair() -> void:
	var s := g.sim; s.flags[MillGate.SEEN] = true
	for k in 2: s.sleeve.ids[k] = s.add(MillSleeve.KIND, [MillRing.post(0).origin + Vector3(1.2, -0.3, -2.4), MillRing.post(1).origin + Vector3(2.4, -0.1, 0.9)][k], [90.0, -90.0][k]); g._embody(s.sleeve.ids[k]); s.sleeve.set_[k] = true
	await idle(0.6)
func _hoop(k: int) -> MillItem: return g.things[g.sim.sleeve.ids[k]]


## Each hoop to its place by hand.
func _feeds() -> void:
	var s := g.sim; await _away(); s.gate.ring.strap = true; await _pair()
	for k in 2:
		var to := MillRing.post(k); var foot := to.origin.y - (1.15 if k == 0 else 0.95); await put(to.origin + to.basis.z * 2.6 + to.basis.x * 0.4 - Vector3(0, to.origin.y - foot - 0.05, 0)); await face(to.origin); await idle(0.8); _still("seat%d" % k)
		_hoop(k).stand(Transform3D(Basis(Vector3.UP, g.yaw), g.body.position + Basis(Vector3.UP, g.yaw) * Vector3(0.9, 0.67, -1.2))); s.sleeve.set_[k] = false; await face(_hoop(k).position); await idle(0.4); await click(); await idle(0.5); check(g.carrying == s.sleeve.ids[k], "hoop %d in hand: %s" % [k, g.look]); await steer(to.origin + to.basis.z * 1.7 - Vector3(0, to.origin.y - g.body.position.y, 0), 0.3, 5.0); await face(to.origin); await idle(0.9); _still("held%d" % k)
		if k == 1: await click(); await idle(0.6); check(s.gate.ring.posts[1] < 0, "not with the strap on: %s" % [s.gate.ring.posts]); s.gate.ring.strap = false; await face(_hoop(1).position); await idle(0.3); await click(); await idle(0.4); await face(to.origin); await idle(0.8)
		await click(); await idle(0.6); check(s.gate.ring.posts[k] == k, "on its place: %s, %s from %s" % [s.gate.ring.posts, _hoop(k).position, to.origin]); _still("set%d" % k)
	check(s.gate.ring.fed(), "and the ring is fed")


## They get up, wait two by two and go through; and if it is no use, come back.
func _boards() -> void:
	var s := g.sim; var f := s.forty; await _away(); var c := Vector3(0, 0, MillView.CREW); await put(c + Vector3(6.4, 0.05, 1.8)); await face(Vector3(13.8, 1.2, 115.5)); check(await until(func() -> bool: return f.phase == MillForty.BOARDS, 5.0), "they get up"); await idle(18.0); _still("queue1"); check(await until(func() -> bool: return f.berth >= 1.0, 60.0), "she comes in"); await idle(2.0); check(await until(func() -> bool: return f.cloth >= 1.0 and f.crossed > 0.0, 40.0), "her cloth is out: %.2f %.2f" % [f.cloth, s.lock.wound]); await idle(9.0); _still("queue2"); await put(Vector3(10.9, 0.05, 118.6)); await face(Vector3(19.5, 1.2, 115.5)); await idle(5.0); _still("lock")
	await put(Vector3(23.4, 0.05, 90.5)); await face(Vector3(31.0, 1.5, 114.0)); await idle(1.0); _still("berth"); await put(Vector3(25.6, 0.05, 105.0)); await face(Vector3(25.0, 1.4, 116.0)); await idle(1.0); _still("cloth"); await steer(Vector3(25.6, 0.05, 119.0), 0.4, 2.5); check(g.body.position.z < MillPorch.AT.z - 1.0, "her cloth lies across the walk: %.1f" % g.body.position.z)
	check(f.crossed > 15.0 and f.crossed < 60.0, "part of them through: %.0f" % f.crossed); await put(c + Vector3(6.4, 0.05, 1.8)); await face(Vector3(13.8, 1.2, 115.5)); await idle(1.0); var gone := g.forty.folk.filter(func(p: MillPeople) -> bool: return not p.visible).size(); check(gone > 3 and gone < 40, "so many are out of sight: %d" % gone)
	s.gate.ring.strap = true; await idle(8.0); _still("back"); check(await until(func() -> bool: return f.crossed <= 0.0, 90.0), "all back"); check(await until(func() -> bool: return g.forty.folk.all(func(p: MillPeople) -> bool: return p.visible and not p.going()), 120.0), "and where they were"); check(await until(f.moored, 80.0), "and she lies where she lay"); await idle(0.5)


## The way opens, and she goes through it. Seen from the deck, and from the weigh house.
func _goes() -> void:
	var s := g.sim; var f := s.forty; await _away(); f.phase = MillForty.BOARDS; f.since = 80.0; f.berth = 1.0; f.cloth = 1.0; f.crossed = MillForty.CROSSES - 3.0; s.lock.wound = 1.0; await _pair(); await put(Vector3(24.6, 0.05, 92.0)); await idle(1.0); check(await until(func() -> bool: return f.phase == MillForty.WAITS and f.berth <= MillForty.OFF, 30.0), "off the lock again"); var ring: Vector3 = MillGate.LIE * MillRing.MIDDLE + MillGate.PLACE; await face(Vector3(40, 2.0, 114)); await idle(0.6); _still("stands_off"); await face(ring); await idle(0.5); _still("fist")
	for k in 2: _hoop(k).stand(MillRing.post(k)); s.sleeve.set_[k] = true
	check(await until(func() -> bool: return f.wide > 0.6, 60.0), "fed, it opens: %s" % [s.gate.ring.posts]); _still("opens"); check(await until(func() -> bool: return f.phase == MillForty.GOES, 60.0), "and they cast off"); check(s.in_place(MillTender.seat("dray")) < 0, "with what is hers")
	for u: float in [0.12, 0.35, 0.6, 0.85, 0.97]: await until(func() -> bool: return f.sails() >= u, 30.0); var it := MillGate.LIE * MillGateHull.goes(u).origin + MillGate.PLACE; await face(it); await idle(0.2); _still("goes%d" % int(u * 100))
	await until(f.across, 20.0); await idle(1.5); await face(ring); await idle(0.2); _still("across"); await idle(8.0); _still("across2"); await put(MillGate.WAKES + Vector3(0, 0, -3.0)); await idle(0.6); await face(MillGate.AT + MillRing.MIDDLE); await idle(0.6); _still("from_house"); check(await until(func() -> bool: return f.phase == MillForty.GONE, 120.0), "it draws in"); f.since = MillForty.FIRST + MillForty.EVERY * 9.0; await idle(0.5); f.stones = 10; await put(MillGate.AT + Vector3(30.0, MillRing.WALK_Y + 0.05, MillRing.WALK_Z + 0.3)); await face(MillGate.AT + Vector3(28.0, MillRing.WALK_Y + 0.2, MillRing.WALK_Z - 0.7)); await idle(1.0); _still("stones")
	await put(Vector3(6.4, 0.05, 112)); await face(Vector3(0, 1.0, 135)); await idle(0.8); check(g.forty.folk.is_empty(), "nobody"); _still("empty_hall")
