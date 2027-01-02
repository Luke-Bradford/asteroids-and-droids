extends "res://tests/mill_play.gd"
## What two people who had never seen the game stumbled over in their first hour, played with real keys.
## AAD_SANDBOX=1 PART=plug|ledge|torch|pieces|boot|cabin|words|body|watch godot --path game -s tests/first_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART")
	if part in ["", "plug"]: await _plug()
	if part in ["", "ledge"]: await _ledge()
	if part in ["", "torch"]: await _torch()
	if part in ["", "pieces"]: await _pieces()
	if part in ["", "boot"]: await _boot()
	if part in ["", "cabin"]: await _cabin()
	if part in ["", "words"]: await _words_for_it()
	if part in ["", "body"]: await _body()
	if part in ["", "hangs"]: await _hangs()
	if part in ["", "shrug"]: await _shrug()
	if part in ["", "shelf"]: await _shelf()
	if part in ["", "answers"]: await _answers()
	if part in ["", "living"]: await _living()
	if part in ["", "outside"]: await _outside()
	if part in ["", "load"]: await _load()
	if part in ["", "lids"]: await _lids()
	if part in ["", "asks"]: await _asks()
	if part in ["", "leg"]: await _leg()
	if part in ["", "fits"]: await _fits()
	if part in ["", "brood"]: await _brood()
	if part in ["", "near"]: await _near()
	if part in ["", "room"]: await _room()
	if part in ["", "empty"]: await _empty()
	if part in ["", "lies"]: await _lies()
	if part in ["", "tips"]: await _tips()
	if part in ["", "breath"]: await _breath()
	if part in ["", "names"]: await _names()
	if part in ["", "told"]: await _told()
	if part in ["", "footing"]: await _footing()
	if part in ["", "trail"]: await _trail()
	if part in ["", "walls"]: await _walls()
	if part in ["", "bays"]: await _bays()
	if part in ["", "deeds"]: await _deeds()
	if part in ["", "means"]: await _means_it()
	if part in ["", "grips"]: await _grips()
	if part in ["", "lamp"]: await _lamp()
	if part in ["", "brush"]: await _brush()
	if part in ["", "watch"]: await _nine_days()
	check(_errors.count == 0, "no script or shader errors"); print("FIRST HOUR PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func said(what: String) -> bool: return g.hud.keys.any(func(q: Array) -> bool: return q[1] == what)


## A lead in the hand goes in wherever on the machine one looks, and never throws its switch.
func _plug() -> void:
	give("pilot", "Canister"); g.sim.lever("pilot"); g.sim.flags.balcony = true; join("pilot", "grinder"); g.sim.lever("grinder"); await idle(0.6); check(g.sim.on.grinder, "a mouth is on")
	var coil := near_item("CableCoil"); var hole := MillMap.port("grinder", 1); await put((hole.origin + hole.basis.z * 1.7) * Vector3(1, 0, 1) + Vector3(0, 0.05, 0)); await idle(0.3); g.things[coil].position = g.camera.position - g.camera.basis.z; g.grab(coil); g.latch(); await idle(0.3); check(g.carrying == coil, "a coil in hand")
	var free := range(MillMap.ports("grinder")).filter(func(k: int) -> bool: return g.sim.in_port("grinder", k).is_empty()); check(free.size() > 0, "there is a socket left")
	await face(MillMap.port("grinder", free[0]).origin + Vector3(0, 0.42, 0)); await idle(0.2); check(g.look.get("what", "") == "port" and g.look.port in free, "a hand's breadth over the socket is near enough: %s" % [g.look]); check(said("Plug"), "and it says so")
	await tap(KEY_E); await idle(0.5); check(g.sim.on.grinder, "the mouth has not been switched off"); check(not g.holding.is_empty(), "one end in, the other in the hand"); check(said("Plug") or said("Drop"), "and the words are for a lead: %s" % [_words()])
	hole = MillMap.port("printer", 0); await put((hole.origin + hole.basis.z * 2.1) * Vector3(1, 0, 1) + Vector3(0, 0.05, 0)); await idle(0.3); await face(MillMap.port("printer", 0).origin + Vector3(0, 0.35, 0)); await idle(0.3); check(g.look.get("what", "") == "port", "two steps off: %s" % [g.look]); await tap(KEY_E); await idle(0.6)
	check(g.holding.is_empty() and not g.sim.in_port("printer", 0).is_empty() or not g.sim.in_port("printer", 1).is_empty(), "and in it goes, with the same key")


## Up onto what is chest high; not over a rail.
func _ledge() -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(3, 1.25, 3); c.shape = s; b.add_child(c); g.add_child(b); b.position = Vector3(0, 0.625, 60.0); await put(Vector3(0, 0.05, 57.9)); g.yaw = PI; g.pitch = 0.0; await idle(0.4)
	await tap(KEY_SPACE); await idle(1.4); check(g.body.position.y > 1.2 and g.body.is_on_floor(), "up on a ledge of 1.25 m: %s" % g.body.position)
	s.size = Vector3(3, 1.7, 3); b.position.y = 0.85; await put(Vector3(0, 0.05, 57.9)); await idle(0.4); await tap(KEY_SPACE); await idle(1.2); check(g.body.position.y < 0.3, "not on one of 1.7 m: %s" % g.body.position)
	s.size = Vector3(3, 1.5, 0.06); b.position = Vector3(0, 0.75, 58.5); await put(Vector3(0, 0.05, 57.9)); await idle(0.4); await tap(KEY_SPACE); await idle(1.2); check(g.body.position.z < 58.5, "and a high rail stops whoever comes to it: %s" % g.body.position); b.free()
	await put(Vector3(3.0, 8.05, 5.3)); g.yaw = PI; await idle(0.3); key(KEY_W, true); await idle(0.8); key(KEY_W, false); check(g.body.position.y > 7.5, "the landing's own rail holds whoever only walks: %s" % g.body.position)
	# Down between the rings of the ship's mouth, whoever jumps at the nearer of them is over it.
	for side: Array in [[PI / 2, -1.0], [-PI / 2, 1.0]]:
		await put(Vector3(13.4, 0.05, 44.4)); g.yaw = side[0]; await idle(0.2); key(KEY_W, true); await idle(0.7); await tap(KEY_SPACE); await idle(1.0); key(KEY_W, false); check(g.body.position.y > 1.1 and (g.body.position.x - 13.4) * float(side[1]) > 0.6, "up out of the gap between two rings: %s" % g.body.position)
	await put(Vector3(3.0, 8.05, 5.3)); g.yaw = PI; await idle(0.3); key(KEY_W, true); await idle(0.8); key(KEY_W, false)
	await tap(KEY_SPACE); check(await until(func() -> bool: return g.body.position.y < 3.0, 4.0), "whoever means it goes over: %s" % g.body.position); await idle(0.6); check(g.body.is_on_floor(), "and stands below")


## It burns in the air too, and F does not empty the back for somebody who is a step too far off.
func _torch() -> void:
	await put(Vector3(0, 0.05, 61.5)); g.yaw = 0.0; g.pitch = 0.3; await idle(0.3); key(KEY_Q, true); await idle(0.8); check(g.arms.beam.visible and g.arms._idles, "the torch is lit with nothing in front of it"); check(g.arms.beam.global_basis.y.length() < 0.2, "a short flame"); key(KEY_Q, false); await idle(0.4); check(not g.arms.beam.visible, "and out")
	var coil := near_item("CableCoil"); g.things[coil].position = Vector3(0, 0.3, 57.0); g.things[coil].linear_velocity = Vector3.ZERO; var fuse := g.sim.add("PartFuse", Vector3(0, 1, 60)); g._embody(fuse); check(g.ask("stow", [fuse]) == "", "a fuse on the back"); await idle(0.8)
	await face(g.things[coil].to_global(g.things[coil].center_of_mass)); await idle(0.2); check(g.look.get("what", "") == "", "a coil out of reach: %s" % [g.look]); await tap(KEY_F); await idle(0.3); check(g.sim.tray() == [fuse] and g.carrying < 0, "F leaves the back as it is")


## Somebody's boot stands before the mouth. It can be picked up and fed to the ship, and the ship knows whose loss it was.
func _boot() -> void:
	await put(Vector3(-8.0, 0.05, 27.2)); var n := near_item(MillMap.BOOT); check(g.sim.items.values().filter(func(i: Dictionary) -> bool: return i.kind == MillMap.BOOT).size() == 1, "one boot, and no second"); var t: MillItem = g.things[n]; await idle(1.0)
	check(t.position.distance_to(Vector3(-11.0, 0.0, 27.2)) < 0.15 and t.global_basis.y.y > 0.95, "it stands where it was left: %s" % t.position); check(not g.view.bays.any(func(b: MillReclaim) -> bool: return b.holds(t.position)), "and not where the mouth would have it")
	give("pilot", "Canister"); g.sim.lever("pilot"); g.sim.flags.balcony = true; join("pilot", "grinder"); g.sim.lever("grinder"); await idle(4.0); check(g.sim.items[n].where != "gone" and not g.sim.flags.has("boot"), "an open mouth leaves it alone")
	await put(t.position * Vector3(1, 0, 1) + Vector3(1.3, 0.05, 0)); await face(t.to_global(t.center_of_mass)); await idle(0.2); check(said("Take"), "it can be taken: %s" % [_words()]); _still("boot"); await click(); await idle(0.4); check(g.carrying == n, "and is in the hand")
	await put(Vector3(-15.2, 0.3, 28.0)); await face(Vector3(-18.0, 0.9, 28.0)); await idle(0.4); await click(); check(await until(func() -> bool: return g.sim.items[n].where == "gone", 14.0), "the ship eats it"); await idle(0.5)
	check(g.sim.flags.get("boot", false), "and knows what it was"); check(await until(func() -> bool: return g.sim.flags.has("m_boot"), 4.0), "and says so")


## The walk on the right goes through the cabin: a door at either end, and what somebody left inside.
func _cabin() -> void:
	await put(Vector3(17.5, 8.05, 31.0)); g.yaw = PI; g.pitch = 0.0; await idle(0.3); key(KEY_W, true); await idle(1.6); key(KEY_W, false); await idle(0.3); _still("cabin-shut"); check(g.body.position.z < 34.8, "a shut door is a door: %s" % g.body.position)
	await put(Vector3(17.5, 8.05, 33.2)); await face(MillCabin.grip(0)); await idle(0.2); check(said("Open"), "it says so: %s" % [_words()]); await tap(KEY_E); await idle(1.6); check(g.sim.flags.has("cab_near"), "open"); _still("cabin-open")
	await put(Vector3(17.5, 8.05, 33.2)); g.yaw = PI; g.pitch = 0.0; key(KEY_W, true); check(await until(func() -> bool: return g.body.position.z > 39.9, 4.0), "one walks in: %s" % g.body.position); key(KEY_W, false); await idle(0.5); _still("cabin-in"); check(g.body.position.y > 8.1, "on its floor: %s" % g.body.position)
	check(await until(func() -> bool: return g.sim.flags.has("m_cab_in"), 3.0), "the ship knows who sat there"); g.yaw = PI * 0.25; await idle(0.2); _still("cabin-desk")
	await face(MillCabin.grip(1)); await idle(0.2); check(said("Open"), "the other door: %s" % [_words()]); await tap(KEY_E); await idle(1.6); await put(Vector3(17.5, 8.25, 39.6)); g.yaw = PI; g.pitch = 0.0; key(KEY_W, true); check(await until(func() -> bool: return g.body.position.z > 43.5, 4.0), "and out again: %s" % g.body.position); key(KEY_W, false)
	await put(Vector3(17.2, 8.25, 38.6)); var shoe := near_item(MillCabin.BOOT); var n := near_item(MillCabin.BREATHER); check(shoe >= 0 and n >= 0 and absf((g.things[n] as Node3D).position.y - 8.2) < 0.2 and absf((g.things[shoe] as Node3D).position.y - 8.2) < 0.1, "a set and a boot on the floor: %s %s" % [g.things[n].position, g.things[shoe].position])
	await face(g.things[n].to_global(g.things[n].center_of_mass)); await idle(0.3); _still("cabin-set"); check(said("Take"), "it can be taken: %s" % [_words()]); await click(); await idle(0.4); check(g.carrying == n, "the set is in the hand")
	await put(Vector3(-18.6, 8.05, 3.0)); g.things[n].global_position = MillCabin.HOOK + Vector3(0.7, 0.0, 0.1); await face(MillCabin.HOOK + Vector3(0, 0.2, 0)); await idle(1.2); check(g.carrying == n, "still in the hand: %s" % g.things[n].position); _still("cabin-hook"); await click(); check(await until(func() -> bool: return g.sim.flags.has("sets"), 2.0), "let go by its hook it hangs: %s" % g.things[n].position); await idle(0.4); _still("cabin-hung")
	await face(g.things[n].to_global(g.things[n].center_of_mass)); await idle(0.2); var w := str(_words()); await click(); await idle(0.4); check(g.carrying == n, "and it comes off again: %s, %s %s, in hand %d" % [w, g.things[n].position, g.camera.position, g.carrying])


func heard(what: String) -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return what in l.text)


## What it says is true, and it says it when it is so.
func _words_for_it() -> void:
	give("pilot", "Canister"); g.sim.lever("pilot"); g.sim.flags.balcony = true; g.sim.flags.ground = true; check("The ship can make" in g.sim.aim()[1], "no fuse yet: %s" % [g.sim.aim()]); var fuse := g.sim.add("PartFuse", Vector3(-12, 1, 42)); g._embody(fuse); check("You have what" in g.sim.aim()[1], "a fuse, and where it goes"); g.sim.stow(fuse); g.sim.fit("hall", fuse); check("No power" in g.sim.aim()[1], "a fuse in it, and no lead: %s" % [g.sim.aim()])
	# Both frosts right, and it is told.
	var grip := g.sim.add("Grip", Vector3(7, 1, 22)); g.sim.stow(grip); join("pilot", "coolant"); g.sim.fit("coolant", grip); g.sim.lever("coolant"); await idle(1.0); g.sim.valves = [4.0, 4.0, 2.0] as Array[float]; await idle(4.0); check(not heard("frosts hold"), "not yet right"); g.sim.valves = [4.0, 2.0, 0.0] as Array[float]; check(await until(func() -> bool: return heard("frosts hold"), 12.0), "right, and it says so"); check(g.view.windows._good >= 0.0, "and shows it")
	# A cutter in the hand has a word; once robbed, one is left alone for a good while.
	await put(Vector3(-2.0, 0.05, 46.0)); g.yaw = 0.0; g.sim.flags.hall = true; await idle(0.3); g.dread.steal(); check(await until(func() -> bool: return not g.sim.armed, 8.0), "robbed"); var from := g.dread.body.position; var level := true; var went := 0.0
	for k in 20:
		await idle(0.07);
		if g.dread.act == "gone": level = level and g.dread.legs.frame.y.y > 0.5; went = maxf(went, g.dread.body.position.distance_to(from))
	check(level and went > 5.0, "what has it is off along the floor with it, and does not climb its own catch: %.1f m" % went); await until(func() -> bool: return g.dread.act == "", 12.0); var arm := g.sim.add("PartArm", g.body.position + Vector3(0, 1.0, 1.0)); g._embody(arm); await idle(0.6); g.yaw = PI; await face(g.things[arm].to_global(g.things[arm].center_of_mass)); await idle(0.2); check(said("Fit"), "a word for it: %s" % [_words()]); await tap(KEY_E); await idle(0.4); check(g.sim.armed, "fitted")
	g.dread.wait = 10.0; g.dread.dark_for = 999.0; await idle(3.0); check(g.sim.armed and g.dread.act != "steal", "and it stays on")
	# Nothing there to be used is still something to be touched; a thing too far off says that it is.
	await put(Vector3(-9.0, 8.05, 2.2)); await face(Vector3(-9.0, 9.3, 0.9)); await idle(0.2); await tap(KEY_E); await frames(2); check(g.arms._act == "refuse", "a hand goes out to a door that is stuck")


## Given another body one is shown it, and is then in it. And what is live shows that it is.
func _body() -> void:
	check(root.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2 and root.fsr_sharpness >= 1.9, "nothing draws a line round every edge")
	# What is live shows that it is, until it is not.
	var shows := func() -> bool: return g.yard.lengths().any(func(t: MillLength) -> bool: return t.shows_live())
	check(not shows.call(), "a dead lead shows nothing"); _lit(); await idle(0.5); check(shows.call(), "with the lights on it shows what runs in it"); g.sim.on_bang(Vector3.ZERO); await idle(0.5); check(not shows.call(), "and not once they are out")
	_lit(); g.sim.flags.climber = true; await put(MillMap.place("printer", Vector3(0, 0.05, 3.0))); var eye := MillMap.place("printer", MillFirstSight.EYE)
	g.sim.shape = "climber"; g._become("climber"); await idle(1.6); check(g.first_sight.on() and g.camera.position.distance_to(eye) < 0.5, "seen as it is made"); check(g.climb.model.head.visible and not g.arms.visible, "all of it, and no hands in the way")
	check(await until(func() -> bool: return not g.first_sight.on(), 12.0), "and that ends by itself"); await idle(0.4); check(g.camera.position.distance_to(g.body.position) < 1.0 and not g.climb.model.head.visible and g.camera.fov == 72.0, "one is in it")
	g.sim.shape = "walker"; g._become("walker"); await idle(1.4); check(g.first_sight.on(), "and back"); key(KEY_W, true); await idle(0.5); key(KEY_W, false); check(not g.first_sight.on() and g.arms.visible and g.camera.position.distance_to(g.body.position) < 1.8, "whoever wants to be off is off")


## Who is robbed can go after it: wet prints from where it ran to where it keeps things, over the open floor, and dry again after a while.
func _trail() -> void:
	await until(func() -> bool: return g.footing.done, 30.0); g.sim.flags.hall = true; g.sim.flags.ground = true
	for from: Array in [["in the hall", Vector3(-4.0, 0.05, 36.0), 0.0], ["facing home", Vector3(-8.0, 0.05, 66.0), -PI / 2.0], ["up on the balcony", Vector3(-9.0, 8.05, 3.0), PI]]:
		g.sim.bodies[0].armed = true; await put(from[1]); g.yaw = from[2]; g.pitch = -0.15; if not g.lamp.visible: await tap(KEY_L)
		g.dread.wait = 9999.0; await idle(0.5); g.dread._on = 0; g.dread.steal(); check(await until(func() -> bool: return not g.sim.armed, 8.0), "%s: robbed" % from[0]); check(await until(func() -> bool: return not (g.sim.wet.rest as PackedVector3Array).is_empty(), 12.0), "it has gone to ground")
		g.yaw += PI; await idle(1.0); g.yaw += PI; await idle(0.6)
		var lie: Array = g.trail.lying().map(func(p: Dictionary) -> Vector3: return p.at); var at_last: Vector3 = lie[-1] if not lie.is_empty() else Vector3.INF; var by_way := g.trail.lying().duplicate(); by_way.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.along < b.along)
		var gap := 0.0; var into := 0; for k in by_way.size() - 1: gap = maxf(gap, (by_way[k].at as Vector3).distance_to(by_way[k + 1].at))
		var ball := SphereShape3D.new(); ball.radius = 0.12; var q := PhysicsShapeQueryParameters3D.new(); q.shape = ball; q.collision_mask = 1 | MillClimb.CLING; for p: Vector3 in lie: q.transform.origin = p + Vector3(0, 0.40, 0); into += int(not g.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty())
		print("   %d prints, %s to %s, widest gap %.1f" % [lie.size(), lie[0] if not lie.is_empty() else null, at_last, gap]); check(lie.size() > 8, "%s: prints on the floor" % from[0]); check(not by_way.is_empty() and (by_way[-1].at as Vector3).distance_to(MillDread.NEST) < 1.6, "as far as its den"); check(into == 0, "and through nothing: %d" % into)
		if from[1].y < 1.0: check(gap < 3.5 and (by_way[0].at as Vector3).distance_to(g.body.position) < 9.0, "with no gap to lose it in: %.1f, from %.1f m off" % [gap, (by_way[0].at as Vector3).distance_to(g.body.position)]); _still("trail")
	# Kept with the ship, and dry in the end: first where it began.
	var kept := MillSim.new(); check(kept.restore(JSON.parse_string(JSON.stringify(g.sim.save()))) and (kept.wet.rest as PackedVector3Array).size() == (g.sim.wet.rest as PackedVector3Array).size(), "a ship that is put by keeps it")
	var wet := func(first: bool) -> float: var all := g.trail.lying().duplicate(); all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.along < b.along); return ((all[0 if first else -1].seen as Decal).modulate.a) if not all.is_empty() else -1.0
	check(wet.call(true) > 0.95, "wet"); g.sim.wet.when -= MillTrail.LASTS * 0.7; g.trail._when = g.sim.wet.when; await idle(0.3); check(wet.call(true) < 0.05 and wet.call(false) > 0.95, "dry where it began, wet where it ends: %.2f %.2f" % [wet.call(true), wet.call(false)])
	g.sim.wet.when -= MillTrail.LASTS; g.trail._when = g.sim.wet.when; await idle(0.3); check(g.trail.lying().is_empty() and (g.sim.wet.rest as PackedVector3Array).is_empty(), "and then there is none")


## What can be climbed is made solid while nobody waits for it: nothing stops when the lights come on, nor when one first has six legs. And whoever is too
## early for that finds all of it there as well.
func _footing() -> void:
	var clings := func() -> int: return g.view.hall.find_children("*", "StaticBody3D", true, false).filter(func(b: StaticBody3D) -> bool: return b.collision_layer == MillClimb.CLING).size()
	var want := MillClimb.holds(g.view.hall).size(); var worst := 0; var since := Time.get_ticks_msec(); var was := since
	while not g.footing.done and Time.get_ticks_msec() - since < 60000: await process_frame; worst = maxi(worst, Time.get_ticks_msec() - was); was = Time.get_ticks_msec()
	print("  %d ms, the longest picture %d ms" % [Time.get_ticks_msec() - since, worst]); check(g.footing.done and clings.call() == want, "%d of %d are there by themselves" % [clings.call(), want])
	was = Time.get_ticks_msec(); _lit(); await frames(3); g._be("climber"); var took := Time.get_ticks_msec() - was; check(took < 400, "and nothing stops for them: %d ms" % took)
	var hit := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(10.0, 3.0, 60.0), Vector3(22.0, 3.0, 60.0), MillClimb.CLING)); check(hit.get("collider") is StaticBody3D, "a wall is there to be held to: %s" % hit.get("position"))
	# Once more from nothing, and somebody cannot wait: whatever the other thread is at just then, and if it all goes in the middle.
	for after in [1, 2, 3, 5, 12, 0]:
		for b: StaticBody3D in g.view.hall.find_children("*", "StaticBody3D", true, false): if b.collision_layer == MillClimb.CLING: b.free()
		for m in MillClimb.holds(g.view.hall): MillSolid._shapes.erase(MillSolid.felt(m))
		var f := MillFooting.new(); f.setup(g); g.add_child(f); await frames(after)
		if after == 2: f.free(); continue
		check(not f.done, "on its way"); f.now(); check(f.done and clings.call() == want, "%d of %d at once, after %d pictures" % [clings.call(), want, after]); await frames(3); f.free()
	var again := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(10.0, 3.0, 60.0), Vector3(22.0, 3.0, 60.0), MillClimb.CLING)); check(hit.size() > 0 and again.size() > 0 and (again.position as Vector3).distance_to(hit.position) < 0.001, "and the same wall")


## Empty hands are drawn in from whatever one stands close to: no finger is ever inside a wall or a machine. Where there is room they are held as ever.
func _walls() -> void:
	g.footing.now(); g.dread.wait = 9999.0; _lit(); g.arms._bored = 9999.0; await put(Vector3(0, 0.05, 66.0)); g.yaw = 0.0; g.pitch = 0.0; await idle(1.0); var free := _tips_in(); check(free[0] == 0, "in the open there is nothing in the way"); var rest: Vector3 = g.arms._arms[1].at; check(rest.z < -0.40, "and there they are held out: %s" % rest)
	for at: Array in [["the wall", Vector3(15.5, 0.05, 60.0), -PI / 2], ["the wall, aslant", Vector3(15.5, 0.05, 60.0), -PI / 2 + 0.7], ["a mouth", Vector3(-17.5, 0.05, 28.0), PI / 2], ["the printer", Vector3(-17.5, 0.05, 36.0), PI / 2], ["a mill", Vector3(0.5, 0.05, 54.0), -PI / 2], ["the generator", Vector3(-5.0, 0.05, 20.5), 0.0], ["the hoist's panel", Vector3(-9.4, 0.05, 48.4), -PI / 2], ["the fuse panel", Vector3(-13.4, 0.05, 42.4), PI / 2], ["H-4", Vector3(-8.6, 0.05, 54.0), PI / 2]]:
		for down: float in [0.0, -0.45]:
			await put(at[1]); g.yaw = at[2]; g.pitch = down; await idle(0.2); key(KEY_W, true); await idle(1.3); key(KEY_W, false); await idle(0.7); var t := _tips_in(); var ahead := g.camera.global_position - g.camera.global_basis.z * 0.62
			var q := PhysicsRayQueryParameters3D.create(g.camera.global_position, ahead, 1 | 2 | MillClimb.CLING, [g.body.get_rid()]); var near := not root.get_world_3d().direct_space_state.intersect_ray(q).is_empty(); check(t[0] == 0, "close to %s, looking %.2f down: %d of %d fingers in it%s, hand at %s, body at %s" % [at[0], -down, t[0], t[1], " (near)" if near else "", (g.arms._arms[1].at as Vector3).snapped(Vector3.ONE * 0.01), g.body.position.snapped(Vector3.ONE * 0.01)])
	await put(Vector3(0, 0.05, 66.0)); g.yaw = 0.0; g.pitch = 0.0; await idle(1.2); check((g.arms._arms[1].at as Vector3).distance_to(rest) < 0.03, "and out again where there is room")


## On six feet one goes up what one means to, and not whatever one came up to look at. And while the floor is a wall, something says which way is down.
func _means_it() -> void:
	_lit(); g.sim.shape = "climber"; g._be("climber"); g.dread.wait = 9999.0
	await put(Vector3(17.9, 0.05, 60.0)); g.yaw = -PI / 2.0; g.pitch = 0.0; await idle(0.5); check(g.hud.plumb == Vector3.ZERO, "level, and no mark")
	key(KEY_W, true); await until(func() -> bool: return g.climb._leant > 0.05, 3.0); key(KEY_W, false); await idle(0.4); check(g.climb.frame.y.y > 0.97, "come up to a wall, it stands before it: %.2f" % g.climb.frame.y.y)
	key(KEY_W, true); check(await until(func() -> bool: return g.climb.frame.y.y < 0.3, 4.0), "pressed on, it goes up"); key(KEY_W, false); await idle(0.3); check(g.hud.plumb.length() > 0.9, "and has a mark for down: %s" % g.hud.plumb)
	var n := g.sim.add("Canister", Vector3(-5.0, 0.9, 14.0)); g._embody(n); await put(Vector3(-5.0, 0.05, 17.0)); await idle(1.0); var t: MillItem = g.things[n]; check(t.mass < MillClimb.ROLLS, "a bottle is light: %.0f kg" % t.mass); await face(Vector3(t.position.x, 0.5, t.position.z)); var least := 1.0; var began := g.sim.time; key(KEY_W, true)
	while g.sim.time - began < 2.5: await frames(1); least = minf(least, g.climb.frame.y.y)
	key(KEY_W, false); check(least > 0.6, "a bottle in the way is not gone up: %.2f" % least)


## Whatever is carried is held by both its sides, whichever way up it was taken: a hand to each, and the arms never crossed. What one hand carries it
## shuts round. And a big thing that lies half beside the plates before the ship's mouth is taken as well.
func _grips() -> void:
	var clear := Vector3(-8.0, 0.05, 58.0)
	for kind: String in ["Husk", "JunkPanel", "JunkPipe", "JunkBeam", "JunkChair", "CableCoil", "SledLeft", "JunkBoot", "PartFuse"]:
		var id := g.sim.add(kind, Vector3(-8, 0.5, 64)); g._embody(id); var t: MillItem = g.things[id]
		for k in 3:
			g.yaw = PI; g.pitch = -0.1; await put(clear); t.stand(Transform3D(g.stance() * Basis(Vector3.UP, 0.9 * k) * Basis(Vector3.RIGHT, PI / 2 * k), g.camera.position - g.camera.basis.z * (0.9 + t.size * 0.5) - Vector3(0, 0.2, 0))); await frames(2); g.grab(id); await idle(1.0); var a := g.arms._arms; var what := "%s, way %d" % [kind, k]
			if not check(g.carrying == id, what + " is in hand"): continue
			if a[0].holds and a[1].holds: check(a[1].at.x - a[0].at.x > 0.12, "%s: a hand on each side: %.2f" % [what, a[1].at.x - a[0].at.x])
			else: check(a[1].holds and Array(a[1].wrap).any(func(w: float) -> bool: return w > 0.15) or a[1].holds and Array(a[1].close).all(func(c: float) -> bool: return c > 0.5), "%s: its fingers go round it: %s, %s" % [what, a[1].close, a[1].wrap])
			g.let_go(); await frames(3)
		t.position = Vector3(-8, 0.5, 66); await idle(0.2)
	give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "grinder"); g.sim.lever("grinder"); await idle(0.5); var bay: MillReclaim = g.view.bays[0]; var n := g.sim.add("SledLeft", bay.to_global(Vector3(-1.95, 0.25, 4.0))); g._embody(n); check(not bay.holds(bay.to_global(Vector3(-1.95, 0.25, 4.0))), "the middle of it lies beside the plates")
	check(await until(func() -> bool: return bay.eating == n or g.sim.items[n].where == "gone", 20.0), "half a sled is taken all the same: %s" % [bay.to_local(g.things[n].position) if g.things.has(n) else Vector3.ZERO])


## Whoever walks into a tall thing shoves it along, and does not have it over like a sheet of card. Whoever runs into it may.
func _brush() -> void:
	for kind: String in ["JunkRack", "JunkDrum", "JunkCase", "JunkMotor", "Canister"]:
		var n := g.sim.add(kind, Vector3(-9.0, 0.02, 50.0)); g._embody(n); var t: MillItem = g.things[n]
		for side in 2:
			t.transform = Transform3D(Basis(Vector3.UP, side * PI / 2), Vector3(-9.0, 0.02, 50.0)); t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO; t.reset_physics_interpolation(); await put(Vector3(-9.0, 0.05, 51.6)); g.yaw = 0.0; g.pitch = -0.3; await idle(0.8)
			var up := t.global_basis.y; var from := t.position; var least := 1.0; key(KEY_W, true); for k in 20: await idle(0.1); least = minf(least, t.global_basis.y.dot(up))
			key(KEY_W, false); for k in 15: await idle(0.1); least = minf(least, t.global_basis.y.dot(up))
			check(least > 0.93, "%s stays up when it is walked into: %.2f" % [kind, least]); check(t.position.distance_to(from) > 0.25, "and goes along: %.2f m" % t.position.distance_to(from))
		check(not t.axis_lock_angular_x, "and nobody has a hand on it then")
		# Run into, what is tall goes over.
		if kind == "JunkRack":
			t.transform = Transform3D(Basis(), Vector3(-9.0, 0.02, 50.0)); t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO; await put(Vector3(-9.0, 0.05, 54.0)); g.yaw = 0.0; await idle(0.3)
			key(KEY_SHIFT, true); key(KEY_W, true); await idle(1.4); key(KEY_W, false); key(KEY_SHIFT, false); await idle(1.0); check(t.global_basis.y.y < 0.8, "run into, it falls: %.2f" % t.global_basis.y.y)
		t.position = Vector3(-3.0, 0.5, 60.0)


## A lamp somebody made for themselves: it is on or off as they say, lights what is round it, and what lives aboard keeps out of that.
func _lamp() -> void:
	var s := g.sim; s.flags.hall = true; var n := s.add(MillLamps.KIND, Vector3(-9.0, 0.05, 46.0)); g._embody(n); var t: MillItem = g.things[n]; await put(Vector3(-9.0, 0.05, 47.6)); await idle(1.0); check(t.global_basis.y.y > 0.99 and absf(t.position.y) < 0.02, "it stands: %s" % t.position)
	var glass := func() -> Vector3: return t.to_global(MillLamps.GLASS)
	await face(glass.call()); await idle(0.2); check(said("Off") and said("Take") and said("Stow"), "what can be done with it: %s" % [_words()]); var l: OmniLight3D = g.lamps._lights[n]; check(l.is_visible_in_tree(), "it burns"); _still("lamp")
	await tap(KEY_E); await frames(3); check(not l.visible and said("On"), "off"); await tap(KEY_E); await frames(3); check(l.visible, "and on")
	await click(); await idle(0.4); check(g.carrying == n and l.is_visible_in_tree(), "it burns in the hand: %s" % [_words()]); g.pitch = -0.1; g.yaw = PI; await idle(0.4); _still("lamp-hand"); await tap(KEY_E); await frames(3); check(not l.visible, "and goes out there"); await tap(KEY_E); await frames(3); check(l.visible, "and on again"); g.let_go()
	# Set down hard, or knocked, it stands up again or lies there; either way it burns.
	t.position = Vector3(-9.0, 0.02, 46.0); t.quaternion = Quaternion(Vector3.RIGHT, 0.35); t.linear_velocity = Vector3.ZERO; t.angular_velocity = Vector3.ZERO; t.reset_physics_interpolation(); await idle(1.5); check(t.global_basis.y.y > 0.99, "leaned over by twenty degrees it rocks back: %.2f" % t.global_basis.y.y)
	# What lies beside it is left alone, and what lies in the dark is not.
	for k: int in g.things.keys(): if k != n and not (g.things[k] as MillItem).freeze: g.things[k].freeze = true
	var by := s.add("PartRelay", t.position + Vector3(3.0, 0.1, 0)); g._embody(by); await put(Vector3(-9.0, 0.05, 20.0)); g.yaw = 0.0; await idle(0.6); g.dread._sated = 9999.0
	check(g.lamps.reach(g.things[by].position + Vector3(0, 0.05, 0)) and not g.lamps.reach(t.position + Vector3(8.0, 0.5, 0)), "how far it reaches"); for k in 6: g.dread.begin("take")
	check(g.things[by].position.distance_to(t.position) < 4.0 and t.position.distance_to(MillDread.NEST) > 10.0, "neither is taken, nor the lamp"); s.light(n); await frames(2); check(g.dread.begin("take") and (g.things[by].position.distance_to(MillDread.NEST) < 4.0 or t.position.distance_to(MillDread.NEST) < 4.0), "once it is out, one is")
	# Nor is anybody robbed who stands by it.
	s.items[n].fuel = MillLamps.LIT; t.position = Vector3(-9.0, 0.02, 46.0); t.linear_velocity = Vector3.ZERO; await put(Vector3(-9.0, 0.05, 48.5)); g.yaw = 0.0; g.dread.act = ""; g.dread._sated = 0.0; g.dread.wait = 10.0; g.dread.dark_for = 999.0; await idle(3.0); check(s.armed and g.dread.act != "steal", "nobody is robbed beside it")
	s.light(n); g.dread.wait = 10.0; g.dread.dark_for = 999.0; check(await until(func() -> bool: return not s.armed, 8.0), "and without it they are")


## Whoever walks at the hall's sides is stopped by what they see there, and not by the air before it; nor do they walk into it. So with whoever climbs.
func _deeds() -> void:
	var said := func(words: String) -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return (l.text as String).contains(words))
	# Down off something high: it is heard, the knees give, and the first time there is a word for it. Off a step there is not.
	await put(Vector3(-5.0, 0.6, 13.0)); check(await until(func() -> bool: return g.body.is_on_floor(), 5.0) and g._jolt == 0.0, "a step down is nothing")
	await put(Vector3(-5.0, 9.0, 13.0)); check(await until(func() -> bool: return g._gives > 0.03, 6.0), "down from a height the knees give"); check(said.call("A long way down"), "and there is a word for it"); await idle(1.5); check(g._gives < 0.01, "and it stands up again")
	# A hand that closes on nothing says so.
	await put(Vector3(-9.0, 0.05, 12.0)); await face(Vector3(-9.0, 0.0, 10.6)); await tap(KEY_F); await frames(3); check(said.call("Nothing there to take") or said.call("Too far"), "what was missed is told: %s" % [g.look])
	# The ship's mouth is shut to whoever walks.
	await put(MillMap.place("grinder", Vector3(0, 0.3, 3.0))); await face(MillMap.place("grinder", Vector3(0, 1.4, -2.0))); key(KEY_W, true); check(await until(func() -> bool: return said.call("It takes what has stopped"), 4.0), "it does not eat who walks: %s" % g.body.position); key(KEY_W, false)
	# A bin taken hold of by the far side of its lid is drawn by the near one, and does not come over on top of whoever draws it.
	var b := g.sim.add("Bin", Vector3(-5.0, 0.0, 14.0)); g._embody(b); await put(Vector3(-5.0, 0.05, 15.3)); await idle(1.2); var bin: MillItem = g.things[b]; await face(bin.position + Vector3(0, 0.95, -0.25)); g.grab(b); check(g.carrying == b and g._tow != null, "the bin is drawn"); var tips := 1.0
	key(KEY_S, true); for k in 20: await idle(0.1); tips = minf(tips, bin.global_basis.y.y)
	key(KEY_S, false); var nearest: float = bin.to_global(g._tow).distance_to(g.camera.position); check(tips > 0.85, "upright all the way: %.2f" % tips); check(bin.position.distance_to(Vector3(-5.0, 0, 14.0)) > 0.8 and nearest > 0.6, "and comes along: %s, %.2f m from the eye" % [bin.position, nearest]); g.let_go()
	# What is short is named, and what it comes of.
	g.sim.store.resin = 0; g.sim.store.copper = 9; check(g.sim.make("PartFuse").contains("plastic"), "resin comes of plastic"); g.sim.store.resin = 9
	# What was cut up lies there while one is by.
	var n := g.sim.add("JunkCase", Vector3(-5.0, 0.6, 14.0)); g._embody(n); await put(Vector3(-5.0, 0.05, 17.0)); await face(Vector3(-5.0, 0.2, 14.0)); await idle(1.0); var t: MillItem = g.things[n]; g.shards.burst(t); g.sim.items[n].where = "gone"; g._forget(n); await idle(2.5)
	var lie := g.shards._lying; check(lie.size() > 3 and lie.all(func(l: Dictionary) -> bool: return l.left >= MillShards.LIES), "%d pieces lie there" % lie.size()); var had := {}; for l in lie: had[l.node] = l.left
	await put(Vector3(-5.0, 0.05, 60.0)); await face(Vector3(-5.0, 1.0, 90.0)); await idle(1.0); check(g.shards._lying.all(func(l: Dictionary) -> bool: return l.left < had[l.node]), "and are swept up once nobody is")


func _bays() -> void:
	g.footing.now(); g.dread.wait = 9999.0; _lit(); var space := root.get_world_3d().direct_space_state
	for s: float in [1.0, -1.0]:
		for k in MillHall.BAYS:
			if s < 0.0 and k in MillHall.WORKING: continue
			for along: float in [1.5, 5.9]:
				await put(Vector3(s * 17.0, 0.05, k * MillHall.BAY + along)); g.yaw = -s * PI / 2.0; g.pitch = 0.0; await idle(0.15); key(KEY_W, true); await idle(1.3); key(KEY_W, false); await idle(0.1); var p := g.body.position; var gap := 9.0
				for high: float in [0.25, 0.5, 0.8, 1.1, 1.4]:
					for off: float in [-0.2, -0.1, 0.0, 0.1, 0.2]: var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, high, off), p + Vector3(s * 6.0, high, off), 1 << 5)); gap = minf(gap, absf(hit.position.x - p.x) - 0.27) if not hit.is_empty() else gap
				check(gap < 0.72 and gap > -0.06, "bay %d on the %s, %.1f along: %.2f m short of it, at %s" % [k, "right" if s > 0.0 else "left", along, gap, p.snapped(Vector3.ONE * 0.01)])
	g.sim.shape = "climber"; g._be("climber")
	for at: Vector3 in [Vector3(17.0, 0.05, 70.6), Vector3(18.4, 0.05, 58.9), Vector3(-17.0, 0.05, 41.5)]:
		await put(at); g.yaw = -signf(at.x) * PI / 2.0; g.pitch = 0.0; await idle(0.5); key(KEY_W, true); await until(func() -> bool: return g.body.position.y > 2.0, 4.0); key(KEY_W, false); await idle(0.3); var p := g.body.position; var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + g.climb.frame.y * 0.1, p - g.climb.frame.y * 3.0, 1 << 5))
		check(p.y > 1.0 and not hit.is_empty() and p.distance_to(hit.position) < 0.66, "on six legs, up the wall itself: at %s, %.2f m off it" % [p.snapped(Vector3.ONE * 0.01), p.distance_to(hit.position) if not hit.is_empty() else 9.0])


## How many fingertips have something between them and the eye, and how many there are.
func _tips_in() -> Array[int]:
	var hid := 0; var all := 0
	for a: MillArms.Arm in g.arms._arms:
		for k in MillArms.FINGERS:
			var tip := (a.parts["tip%d" % k] as Node3D).global_transform * Vector3(0, 0, -0.045); all += 1
			if not root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(g.camera.global_position, tip, 1 | 2 | MillClimb.CLING, [g.body.get_rid()])).is_empty(): hid += 1
	return [hid, all]


## A shelf as high as a hand is stepped up on to. The world does not turn over on the way, and a wall is still a wall to climb.
func _shelf() -> void:
	_lit(); g.sim.shape = "climber"; g._be("climber"); g.dread.wait = 9999.0
	for where: Array in [["printer", Vector3(0.1, 0.05, 3.4)], ["printer", Vector3(0.9, 0.05, 3.2)], ["printer", Vector3(-0.8, 0.05, 3.4)]]:
		await put(MillMap.place(where[0], where[1])); g.yaw = MillMap.MACHINES[where[0]].yaw * PI / 180.0; g.pitch = -0.1; await idle(0.5); var least := 1.0; var began := g.sim.time; var up := 0.0; key(KEY_W, true)
		while g.sim.time - began < 2.4 and (up == 0.0 or g.sim.time - up < 0.25): await frames(1); up = g.sim.time if up == 0.0 and g.body.position.y > 0.9 else up; least = minf(least, g.climb._seen.y.y)
		key(KEY_W, false); await idle(0.4); check(g.body.position.y > 0.6 and g.climb.frame.y.y > 0.9, "on the shelf at %s" % g.body.position.snapped(Vector3.ONE * 0.01)); check(least > 0.6, "and the right way up all the way: %.2f" % least)
	await put(Vector3(16.6, 0.05, 60.0)); g.yaw = -PI / 2.0; g.pitch = 0.0; await idle(0.5); key(KEY_W, true); await idle(3.0); key(KEY_W, false); check(g.climb.frame.y.y < 0.3 and g.body.position.y > 1.0, "a wall is climbed: %s" % g.body.position.snapped(Vector3.ONE * 0.01))


## What holds H-4 down is what it could not lift. Scrap left lying on it is thrown off.
func _shrug() -> void:
	for t: MillItem in g.yard.lengths(): t.loose(); t.position = Vector3(-4.0, 0.6, 62.0 + t.id % 5)
	var at := g.hauler.position; var heavy := g.sim.add("JunkMotor", at + Vector3(0, 1.9, -0.6)); g._embody(heavy); var t: MillItem = g.things[heavy]; t.mass = 90.0; await idle(2.0)
	await idle(1.5); check(not g.sim.flags.has("hauler") and g.yard.weighs_on_hauler().size() == 1, "90 kg holds it")
	t.mass = 33.0; check(await until(func() -> bool: return g.sim.flags.has("hauler"), 13.0), "33 kg does not"); await idle(4.0); check(g.hauler.awake, "it is up"); var far := t.position.distance_to(at); check(t.position.y < 2.6 and t.position.y > -0.3 and far < 7.0, "and that fell off it: %.1f m, %s" % [far, t.position.snapped(Vector3.ONE * 0.1)])


## Nothing that is cut stays hanging in the air: not the pieces of a locker and what was in it, and not the last stub of a girder.
func _hangs() -> void:
	var s := g.sim; _lit(); await idle(0.5)
	for kind: String in ["Lockers", "JunkRack", "JunkCase"]:
		var n := s.add(kind, Vector3(6.5, 1.1, 66.0)); g._embody(n); await idle(1.0); var t: MillItem = g.things[n]; var had := g.things.size(); g.shards.burst(t); var tall := 0.0; for l: Dictionary in g.shards._lying: tall = maxf(tall, _top(l))
		s.take_apart(n) if s.has_method("take_apart") else null; (t as Node3D).position.x += 9.0; await idle(2.2); var up: Array = g.shards._lying.map(func(l: Dictionary) -> float: return _top(l)); var low: Array = g.shards._lying.map(func(l: Dictionary) -> float: return _low(l))
		print("   ", g.shards._lying.map(func(l: Dictionary) -> Array: return [snappedf(_low(l), 0.01), snappedf(_top(l), 0.01), (l.node as RigidBody3D).position.snapped(Vector3.ONE * 0.1)]))
		check(up.max() < maxf(tall * 0.75, 0.62), "%s comes down: %.2f m high, was %.2f" % [kind, up.max(), tall]); check(low.max() < 0.12 and low.min() > -0.10, "every piece lies on the deck, none over it or in it: %.2f to %.2f" % [low.min(), low.max()])
		for l: Dictionary in g.shards._lying: l.left = 0.1
		await _leaves(); await until(func() -> bool: return g.shards._lying.is_empty(), 3.0)
	# A girder let into the deck, cut low: what is left of it there is an end, and lies down.
	var b := s.add("Steel", Vector3(6.0, 1.6, 66.0)); s.items[b].turn = Quaternion(Vector3.BACK, 1.1); s.items[b].steel = MillSteel.whole([MillSteel.part("girder", 3.4)], [], MillSteel.weld(Vector3(-1.65, 0, 0), Vector3.RIGHT)); g._embody(b); await idle(0.5); check((g.things[b] as MillLength).pinned(), "it stands")
	var made: Array[int] = []; for k in 400: if made.is_empty(): made = s.saw(b, Vector3(-1.1, 0, 0), 0.1)
	check(made.size() == 2, "cut"); await idle(2.5)
	for i in made: if s.items[i].where == "world": check(not (g.things[i] as MillLength).pinned() and g.things[i].position.y < 0.7, "%.0f kg lies down: %s" % [g.things[i].mass, g.things[i].position.snapped(Vector3.ONE * 0.1)])


## Whatever one tries gives an answer.
func _answers() -> void:
	var s := g.sim; var told := func(w: String) -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return (l.text as String).contains(w))
	# A door nobody will open says so.
	for d: Array in [[Vector3(-9.0, 8.05, 2.3), Vector3(-9.0, 9.2, 0.9), "crew's side"], [Vector3(-1.0, 0.05, 2.2), Vector3(-1.0, 1.3, 0.5), "Bolted"], [Vector3(-17.6, 0.05, 44.0), Vector3(-19.5, 1.3, 44.0), "other side"]]:
		await put(d[0]); await face(d[1]); await idle(0.3); await tap(KEY_E); await idle(0.3); check(told.call(d[2]), "the door says it: %s" % [g.hud.lines])
	# The ladder under the landing is there, and a coil lies on the bench beside it, where a hand gets to it.
	await put(Vector3(7.38, 0.05, 2.4)); g.yaw = 0.0; await idle(0.2); key(KEY_W, true); await idle(1.5); key(KEY_W, false); check(g.body.position.z > 1.2, "nobody walks through the ladder: %s" % g.body.position)
	var coil := -1; for n: int in s.items: if s.items[n].kind == "CableCoil" and g.things.has(n) and g.things[n].position.distance_to(Vector3(8.75, 1.0, 1.28)) < 0.6: coil = n
	check(coil >= 0 and g.things[coil].position.y > 0.9, "a coil on the bench"); await put(Vector3(8.75, 0.05, 2.5)); await face(g.things[coil].to_global(g.things[coil].center_of_mass)); await idle(0.3); check(g.look.get("item", -1) == coil, "and in reach: %s" % [g.look]); await tap(KEY_F); await idle(0.5); check(coil in s.tray(), "it goes on the back")
	# No lead, no offer; one at the feet is as good as one on the back.
	s.items[coil].where = "gone"; g._forget(coil); var hole := MillMap.port("hall", 0); await put((hole.origin + hole.basis.z * 1.3) * Vector3(1, 0, 1) + Vector3(0, 0.05, 0)); await face(hole.origin); await idle(0.4)
	check(g.look.get("what", "") == "port" and not said("Plug"), "nothing to plug in with, and it does not say so: %s %s" % [g.look, g.hud.keys]); var by := s.add("CableCoil", g.body.position + hole.basis.x * 0.9 + Vector3(0, 0.3, 0)); g._embody(by); await idle(0.6); check(said("Plug"), "a coil at the feet will do")
	await tap(KEY_E); await idle(0.6); check(not g.holding.is_empty() and not s.in_port("hall", 0).is_empty(), "in it goes: %s" % [g.holding]); g.let_go()
	# A grip that is only tapped says that it wants holding.
	var bar := g.view.windows.bar_at(1); await put(Vector3(bar.x, 0.05, bar.z) + MillMap.basis_of("coolant").z * 1.2); await face(bar); await idle(0.4); check(g.look.get("what", "") == "valve", "at a grip: %s" % [g.look]); await tap(KEY_E); await idle(0.3); check(told.call("has to be held"), "a tap is told to hold: %s" % [g.hud.lines])
	# What is picked up says once what it is; scrap does not.
	g._known.clear(); g.hud.lines.clear(); var can := s.add("Canister", g.body.position + Vector3(0.0, 0.6, 1.0)); g._embody(can); g.grab(can); check(told.call("generator burns"), "a bottle in hand says what it is for: %s" % [g.hud.lines]); g.let_go(); g.hud.lines.clear(); g.grab(can); check(g.hud.lines.is_empty(), "and says it once"); g.let_go()
	# The printer lets on that there are other bodies to be had.
	g.hud.lister = "printer"; g._fill_list(); var last: Dictionary = g.hud.list.back(); check(last.has("only"), "the last row is another shape: %s" % last.name); g._make(g.hud.list.size() - 1); check(told.call("no other shape"), "and it has none yet"); s.flags.climber = true; g._fill_list(); check(not g.hud.list.any(func(e: Dictionary) -> bool: return e.has("only")), "once it has, that row is gone"); g._close_list()
	# Two cuts at the sled, and its frame: what was clamped comes with what clamped it.
	for k in [0, 1, 4]: s.cut("car1", k, 9.0); g._part("car1", k)
	await idle(0.5); check(s.clear("car1") and g.view.cars.car1.all(func(b: Variant) -> bool: return b == null), "three cuts clear the track"); check(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "SledCell" and i.where == "world").size() == 2, "and both its cells lie there")


func _top(l: Dictionary) -> float: var see: MeshInstance3D = l.see; return (see.global_transform * see.mesh.get_aabb()).end.y
func _low(l: Dictionary) -> float:
	var see: MeshInstance3D = l.see; var least := INF
	for k in see.mesh.get_surface_count(): for v: Vector3 in see.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]: least = minf(least, (see.global_transform * v).y)
	return least


## What is cut up falls into its own pieces, and none of it is lost on the way.
func _pieces() -> void:
	var at := 58.0
	for kind: String in ["Crate", "JunkCase", "JunkRack", "JunkMotor", "JunkBeam"]:
		at += 3.2; var n := g.sim.add(kind, Vector3(0, 1.0, at)); g._embody(n); await idle(0.9); var t: MillItem = g.things[n]; var was := 0.0
		was = _skin(t.model.mesh)
		await put(t.position * Vector3(1, 0, 1) + Vector3(0, 0.05, 1.7)); await face(t.to_global(t.center_of_mass)); var from := Time.get_ticks_usec(); g.shards.begin(t); var took := (Time.get_ticks_usec() - from) / 1000.0; key(KEY_Q, true); await idle(g.sim.takes(n) * 0.7); _still(kind + "-cut"); check(g.sim.items[n].where != "gone" and g.shards._jobs[n].get("seams") != null, "it is opening, and that can be seen"); check(await until(func() -> bool: return g.sim.items[n].where == "gone", 6.0), kind + " is cut up"); key(KEY_Q, false); await frames(3)
		var now := 0.0; var parts := g.shards._lying.size(); for l: Dictionary in g.shards._lying: now += _skin(l.see.mesh)
		check(parts >= 5, "%d pieces" % parts); check(absf(now / was - 1.0) < 0.01, "with all of its skin: %.3f of %.3f m2, %.1f ms to begin" % [now, was, took]); _still(kind); await idle(0.6); _still(kind + "-lies")
		check(g.shards._lying.all(func(l: Dictionary) -> bool: return (l.node as Node3D).position.y > -0.2), "and they lie on the deck"); var many := g.shards._lying.size(); for l: Dictionary in g.shards._lying: l.left = 0.1
		await idle(0.6); check(g.shards._lying.size() == many, "they stay for as long as somebody is by"); await _leaves()
		check(await until(func() -> bool: return g.shards._lying.is_empty(), 3.0) and g.shards._jobs.is_empty(), "and then they are gone")


## Go where what was cut is neither near nor in sight, for that is when it is swept up.
func _leaves() -> void: await put(Vector3(-9.0, 0.05, 30.0)); g.yaw = 0.0; g.pitch = 0.0; await frames(3)


## All that came with it from the workshop has its corners listed. The dark inside and the glowing edge have not.
func _skin(m: Mesh) -> float:
	var all := 0.0
	for k in m.get_surface_count(): all += _area(m.surface_get_arrays(k))
	return all
func _area(a: Array) -> float:
	if a[Mesh.ARRAY_INDEX] == null: return 0.0
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var i: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var all := 0.0
	for k in range(0, i.size(), 3): all += (v[i[k + 1]] - v[i[k]]).cross(v[i[k + 2]] - v[i[k]]).length() * 0.5
	return all


## With the works stopped there is no current, and the doors to the living side have still to let one in. Nor do they shut on what lies between them.
func _living() -> void:
	print("-- the doors to the living side"); var s := g.sim; s.open = 1.0; s.on.drive = false; s.flags.hall = true; s.armed = true; await idle(0.3); check(not s.bus() and not s.flags.has("crewlock"), "no current")
	await put(Vector3(0, 0.05, 103.5)); g.yaw = PI; g.pitch = 0.0; await idle(4.0); check(g.view._crew_open > 0.9, "they give to whoever stands at them: %.2f" % g.view._crew_open)
	key(KEY_W, true); await idle(1.6); key(KEY_W, false); check(g.body.position.z > 107.6, "and one walks in: %s" % g.body.position)
	var box := s.add("CableCoil", Vector3(0.1, 0.4, 107.4)); g._embody(box); await put(Vector3(0, 0.05, 114.0)); await idle(4.0); check(g.view._crew_open > 0.5, "with a coil between them they stay open: %.2f %s %s" % [g.view._crew_open, g.things[box].position, g.things[box].visible])
	s.items[box].where = "gone"; g._forget(box); await idle(4.0); check(g.view._crew_open == 0.0, "and shut once it is gone")
	var long := s.new_cable("power", 15.0); s.cables[long].ends[0].at = Vector3(0.2, 0.3, 105.0); s.cables[long].ends[1].at = Vector3(0.2, 0.3, 110.0); g._string(long); await put(Vector3(0, 0.05, 109.5)); await idle(4.0); await put(Vector3(0, 0.05, 116.0)); await idle(4.0); check(g.view._crew_open > 0.5, "nor on a cable that runs between them: %.2f" % g.view._crew_open)
	# What the crew left answers a hand, by either key, each thing for itself.
	for e: Array in [[Vector3(12.3, 0.05, 125.0), Vector3(13.5, 1.8, 125.0), "grown together"], [Vector3(12.3, 0.05, 139.1), Vector3(13.5, 1.7, 139.1), "in tune"], [Vector3(12.3, 0.05, 145.5), Vector3(13.5, 1.6, 145.5), "nobody's business"], [Vector3(0.3, 0.05, 156.2), Vector3(0.24, 0.05, 156.95), "to the brim"]]:
		for by: int in 2:
			await put(e[0]); await face(e[1]); await idle(0.3); g.hud.lines.clear()
			if by == 0: await tap(KEY_E)
			else: await click()
			await idle(0.2); check(heard(e[2]), "%s: %s %s" % [e[2], g.look, g.hud.lines.map(func(l: Dictionary) -> String: return l.text)])
	# A click over a socket puts in the end of a coil, as it does the end of a cable.
	var hole := MillMap.port("hall", 0); var coil := s.add("CableCoil", Vector3(0, 0, 0)); await put((hole.origin + hole.basis.z * 1.3) * Vector3(1, 0, 1) + Vector3(0, 0.05, 0)); s.items[coil].at = g.body.position + Vector3(0, 1, 0); g._embody(coil); await face(hole.origin); g._bring(coil); await idle(0.4)
	check(_words().has(["LMB", "Plug"]) and not said("Drop"), "with a coil in hand: %s" % [_words()]); await click(); await idle(0.3); check(not s.in_port("hall", 0).is_empty() and not g.holding.is_empty(), "one end is in, and the other in hand"); g.let_go()
	# Knock at the welded door as often as it asks for: it is from in there that something is heard, and not from the hall.
	await put(Vector3(0, 0.05, 156.4)); g.yaw = PI; g.pitch = 0.0; await idle(0.3); g.dread.dark_for = 60.0
	for k in 3: g._knock(); await idle(0.5)
	await idle(6.0); check(g.dread._back == 0 and g.dread._raps == 0, "nothing in the hall takes it up"); check(g.forty.heard == 1, "somebody in there has: %s" % [g.forty.heard])


## Out of its hearing the ship does not let go, and does not say that one could; and who drifts at its throat drifts in.
func _outside() -> void:
	print("-- outside"); var s := g.sim; await put(Vector3(27.0, 0.05, 46.0)); g.floats.stood = g.body.position; await idle(0.5); g.floats.jets.gas = 1.0
	g.body.position = Vector3(40.0, 6.0, 44.0); g._was_at = g.body.position; while not g.rock.lost(g.body.position): g.body.position.x += 2.0
	g.body.position.x += 2.0; await idle(0.3); check(g.floats.jets.brought != MillJets.NOT and heard("with no line"), "fetched, and it says why: %s" % [g.hud.lines]); check(not said("Let go"), "no letting go out here: %s" % [_words()])
	check(await until(func() -> bool: return said("Let go"), 20.0), "nearer in one may"); await tap(KEY_SPACE); await idle(0.2); check(g.floats.jets.brought == MillJets.NOT, "and then it does")
	g.body.position = Vector3(25.0, 4.2, MillGround.MOUTH); g.body.velocity = Vector3(-2.0, 0, 0); g._was_at = g.body.position; g.floats.footed = false; g.floats._off = 2.0; g.yaw = PI * 0.5; g.pitch = 0.0; await frames(3)
	await until(func() -> bool: return g.body.position.x < 20.5, 5.0); check(g.body.position.x < 20.6 and g.body.position.y > 1.0, "in at the throat, and not down at its foot: %s" % g.body.position)


## What lives aboard breathes. It robs nobody who stands on the hull, nor anybody the ship has carried off to somewhere else.
func _breath() -> void:
	print("-- where it does not go"); var s := g.sim; s.flags.hall = true; await idle(0.5); check(s.armed, "a cutter to lose")
	for at: Vector3 in [Vector3(22.6, 0.05, 44.2), Vector3(24.5, 0.05, 90.0), MillKettle.AT + Vector3(-9.0, 1.0, 0)]:
		await put(at); g.dread.act = ""; g.dread.wait = 10.0; g.dread.dark_for = 999.0; await idle(4.5); check(s.armed and g.dread.act != "steal", "not at %s" % at); s.bodies[s.acting].armed = true
	g.dread.dark_for = 0.0; await put(Vector3(-9.6, 0.05, 40.0)); g.dread._sated = 0.0; g.dread.wait = 10.0; g.dread.dark_for = 999.0; check(await until(func() -> bool: return not s.armed, 8.0), "but in the hall it does")
	# What it took is a part of somebody, and goes on calling for them from wherever it lies, until it is on again.
	await until(func() -> bool: return g.dread.act == "", 15.0)
	var from := await _calls_from(MillDread.EVERY * 2.2)
	check(from.size() >= 2 and from.all(func(p: Vector3) -> bool: return p.distance_to(MillDread.NEST) < 3.0), "it calls from where it lies: %s" % [from])
	s.bodies[s.acting].armed = true; from = await _calls_from(MillDread.EVERY * 1.5); check(from.is_empty(), "and is quiet once nobody is without")


func _calls_from(seconds: float) -> Array[Vector3]:
	var out: Array[Vector3] = []; var was := false; var t := 0.0
	while t < seconds:
		await physics_frame; t += 1.0 / 60.0; var on := g.air._pool.filter(func(p: AudioStreamPlayer3D) -> bool: return p.playing and p.stream.resource_path.ends_with(MillDread.CALLS + ".wav"))
		if not on.is_empty() and not was: out.append(on[0].position)
		was = not on.is_empty()
	return out


## Who goes after a stolen arm finds the thief at it.
func _brood() -> void:
	print("-- over its catch"); var s := g.sim; var d := g.dread; _lit(); s.flags.ground = true; s.flags.hall = true; await idle(0.5); await put(Vector3(6.0, 0.05, 44.0)); d.wait = 9999.0
	d._on = s.acting; d._with_it(); check(await until(func() -> bool: return d.act == "", 12.0), "it is off with the arm"); await idle(0.5); check("unmet" in s.save().flags, "a game saved now knows that it has not been found yet"); var arm: MillItem = g.things[near_item("PartArm")]; var at := arm.position; print("  the arm lies at ", at)
	check(d.act == "" and not d.model.visible, "nobody is near, and nothing is there"); await put(at + Vector3(-1.5, 0.05 - at.y, -17.0)); g.yaw = 0.0; await idle(1.0)
	check(d.act == "glimpse" and d.model.visible and d.body.position.distance_to(arm.position) < 1.6, "somebody comes, and it sits over it: %s, %.1f m from it" % [d.act, d.body.position.distance_to(arm.position)]); await idle(20.0); check(d.act == "glimpse", "and stays at it in the dark")
	var spot := d.body.position; var found := false
	for k in 16:
		var p := spot + Vector3(0, 0, 9.0).rotated(Vector3.UP, k * TAU / 16.0); p.y = 0.05
		if d._line(p + Vector3(0, 1.3, 0), spot + Vector3(0, 0.6, 0)).is_empty(): await put(p); found = true; break
	check(found, "there is a place to see it from"); g.lamp.visible = true; await face(spot + Vector3(0, 0.5, 0)); await idle(0.3); check(d.act in ["glimpse", "gone"] and d._seen > 0.0, "the lamp finds it, and it looks round: %.2f" % d._seen); _still("brood")
	check(await until(func() -> bool: return d.act == "gone", 3.0), "and it bolts"); check(await until(func() -> bool: return d.act == "", 9.0), "and is gone"); check(is_instance_valid(arm) and arm.position.distance_to(at) < 1.5, "without what it took")
	await put(at + Vector3(-1.5, 0.05 - at.y, -17.0)); g.yaw = 0.0; await idle(3.0); check(d.act == "", "and does not come back to it")


## What is missing goes in by letting go of it there, and a flame that falls short is told so.
func _fits() -> void:
	print("-- where it goes"); var s := g.sim; var word := func(what: String) -> bool: return g.hud.keys.any(func(q: Array) -> bool: return q[1] == what)
	await put(MillMap.place("hall", Vector3(0, 0.05, 1.5))); await idle(0.3); var n := s.add(s.lacks("hall"), g.camera.position - g.camera.basis.z * 0.7); g._embody(n); g.grab(n); await idle(0.3); g._latched = true; g.set_meta("had", true); await face(MillMap.place("hall", Vector3(0, 1.3, 0.2))); await idle(0.4)
	check(g.carrying == n and word.call("Fit") and not word.call("Drop"), "the fuse at its panel: %s, sees %s" % [g.hud.keys, g.look]); await click(); await idle(0.3); check(s.lacks("hall") == "" and g.carrying < 0, "a click puts it in")
	var far := s.add("Crate", Vector3(-3.0, 0.5, 62.0)); g._embody(far); await idle(0.8); var c: MillItem = g.things[far]; await put(Vector3(-3.0, 0.05, 66.3)); await face(c.to_global(c.center_of_mass)); await idle(0.3); key(KEY_Q, true); await idle(1.5); key(KEY_Q, false)
	check(g.hud.lines.any(func(l: Dictionary) -> bool: return "Too far" in l.text), "a flame that ends in the air says so")
	# A lead in the hand, and the loader in view: it has no socket, and that is all.
	var coil := near_item("CableCoil"); await put(g.hauler.position + Vector3(2.6, 0.05, 0.4)); g.things[coil].position = g.camera.position - g.camera.basis.z * 0.7; s.items[coil].where = "world"; g.grab(coil); g._latched = true; await face(g.hauler.position + Vector3(0, 0.9, 0)); await idle(0.5)
	check(g.carrying == coil and g.look.get("machine", "") == "hauler" and _errors.count == 0, "the loader is seen by whoever holds a cable: %s, %d errors" % [g.look, _errors.count])


## The climber's eye goes ahead of its feet, and never into what it walks up against.
func _leg() -> void:
	print("-- an eye against a leg"); _lit(); g.sim.shape = "climber"; g.sim.flags.climber = true; g._be("climber"); g.dread.wait = 9999.0; var foot := Vector3(-10.5, 0.03, 58.3); var top := Vector3(-11.0, 1.92, 57.4); var least := INF; var near := INF
	for k in 12:
		var way := Vector3.FORWARD.rotated(Vector3.UP, k * TAU / 12.0); var from := foot - way * 1.0; from.y = 0.05; await put(from); await face(foot + Vector3(0, 0.5, 0)); key(KEY_W, true)
		for n in 50: await process_frame; var eye := g.camera.global_position; var d := eye.distance_to(Geometry3D.get_closest_point_to_segment(eye, foot, top)); least = minf(least, d)
		key(KEY_W, false); near = minf(near, g.body.position.distance_to(foot))
	var thick: float = MillSteel.half({"p": "tube", "l": 1.0}).y; check(near < 0.6, "it comes right up to the leg: %.2f m" % near); check(least > thick + 0.03, "and its eye stays out of it: %.3f m from the middle, which is %.3f m thick" % [least, thick])


## Somebody under a wreck, asked, shows what lies on it. What a body cannot lift is not offered to it, and hands that come off a thing say so.
func _asks() -> void:
	print("-- what keeps it down"); var s := g.sim; _lit(); s.flags.ground = true; s.flags.hall = true; s.flags.climber = true; g.dread.wait = 9999.0
	var word := func(what: String) -> bool: return g.hud.keys.any(func(q: Array) -> bool: return q[1] == what)
	await put(g.hauler.position + Vector3(2.6, 0.05, 0.4)); await face(g.hauler.position + Vector3(0, 0.9, 0)); await idle(0.4); check(g.look.get("machine", "") == "hauler" and word.call("Ask"), "one can ask it: %s" % [g.hud.keys])
	await tap(KEY_E); var over := g.yard.weighs_on_hauler(); check(not over.is_empty() and g.yard.shed.size() == over.size(), "it heaves, and rust comes off what lies there: %d of %d" % [g.yard.shed.size(), over.size()])
	key(KEY_TAB, true); await frames(4); check(g.yard.lies_on() != "" and g.yard.lies_on() in g.hud.aim[1], "who looks at what is wanted is told too: " + g.hud.aim[1]); key(KEY_TAB, false)
	# What leans on its tail does not lie on it.
	for l: MillItem in g.yard.lengths(): l.loose(); l.position = Vector3(-4.0, 0.6, 62.0 + l.id % 5)
	s.flags.hauler = true; var by := s.add("Crate", Vector3(-3.0, 0.5, 66.0)); g._embody(by); var c: MillItem = g.things[by]; var half := c.model.mesh.get_aabb().size * 0.5; c.freeze = true; c.global_transform = g.hauler.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 0.5, 1.60 + half.z)); await idle(0.4); check(g.yard.weighs_on_hauler().is_empty(), "what leans on its tail does not hold it down: %s" % g.yard.lies_on())
	c.position = g.hauler.to_global(Vector3(0, 1.1 + half.y, 0.9)); await idle(0.4); check(g.yard.weighs_on_hauler().size() == 1, "on its bed it does"); g._forget(by); s.items.erase(by); s.flags.erase("hauler")
	var n := s.add("Crate", Vector3(-3.0, 0.5, 62.0)); g._embody(n); await idle(1.0); var t: MillItem = g.things[n]; await put(t.position + Vector3(0, 0.05 - t.position.y, 1.7)); await face(t.to_global(t.center_of_mass)); await idle(0.3)
	check(g.look.get("item", -1) == n and (word.call("Take") or word.call("Drag")), "two arms can have it: %s" % [g.hud.keys])
	await click(); await idle(0.3); check(g.carrying == n, "and do"); t.axis_lock_linear_x = true; t.axis_lock_linear_z = true; key(KEY_S, true); await until(func() -> bool: return g.carrying < 0, 4.0); key(KEY_S, false); check(g.carrying < 0, "until it is caught on something"); check(g.hud.lines.any(func(l: Dictionary) -> bool: return "came off it" in l.text), "which they say")
	s.shape = "climber"; g._be("climber"); await idle(0.5); await put(t.position + Vector3(0, 0.05 - t.position.y, 1.1)); await face(t.to_global(t.center_of_mass)); await idle(0.4)
	check(g.look.get("item", -1) == n and not word.call("Take") and not word.call("Drag"), "six feet are not told they can: sees %s, %s" % [g.look, g.hud.keys])


## A lid hooks over the keel by its two skirts. Whoever has cut it free can pull it off, and get at what is under it.
func _lids() -> void:
	print("-- the lids of the sled by the mill"); await put(Vector3(-0.8, 0.05, 23.2)); await idle(0.5)
	for k: int in [0, 1, 2, 3]: await _cut_piece("car1", k)
	check(g.view.cars.car1[4] != null, "the keel is whole"); await idle(1.5)
	for what: String in ["SledLeft", "SledRight"]:
		var id := near_item(what); var x: float = g.things[id].position.x + (-0.9 if what == "SledLeft" else 0.5)
		await put(Vector3(x, 0.05, 23.2)); await face(Vector3(x, 0.38, 24.7)); await idle(0.3); await click(); await idle(0.4); var was: Vector3 = g.things[id].position
		check(g.carrying == id, "the lid is in hand"); key(KEY_S, true); await idle(1.6); key(KEY_S, false); check(g.carrying == id and was.distance_to(g.things[id].position) > 1.0, "and comes off: %.2f m" % was.distance_to(g.things[id].position))
		if g.carrying >= 0: await click()
		await steer(g.body.position + Vector3(2.4 if what == "SledRight" else -2.4, 0, 0), 0.4, 3.0)
	await put(Vector3(-0.8, 0.05, 23.2)); await _cut_piece("car1", 4); check(g.sim.clear("car1"), "so the keel can be cut too"); await idle(1.0)
	check(not g.things.values().any(func(t: MillItem) -> bool: return not t._hooked.is_empty()), "what is let go of lies on the rest again")


## What lay on a lid that the torch burns through comes down, and does not hang asleep where the lid was.
func _load() -> void:
	print("-- what the sled carried"); var s := g.sim; await put(Vector3(-2.0, 0.05, 92.6)); await face(Vector3(-0.3, 0.36, 93.5)); await idle(0.8)
	var bars: int = s.items.keys().filter(func(n: int) -> bool: return s.items[n].kind == "Bars" and (s.items[n].at as Vector3).distance_to(Vector3(0, 0.44, 93.32)) < 0.3)[0]
	var on := func() -> bool: return s.items.values().any(func(i: Dictionary) -> bool: return i.kind == "SledLeft" and i.where == "world")
	_right(true); check(await until(on, 6.0), "the torch has the lid off"); _right(false); await idle(1.0)
	check(g.things[bars].position.y < 0.50, "cut free, the lid lies where it lay and does not jump up on the keel: its load is at %.2f" % g.things[bars].position.y); _right(true); check(await until(func() -> bool: return not on.call(), 8.0), "and then in pieces"); _right(false)
	check(g.things[bars].position.y > 0.40, "its load was still up there: %.2f" % g.things[bars].position.y); await idle(2.5); check(g.things[bars].position.y < 0.40, "and comes down: %.2f" % g.things[bars].position.y)


func _right(down: bool) -> void:
	var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_RIGHT; e.pressed = down; e.button_mask = MOUSE_BUTTON_MASK_RIGHT if down else 0; Input.parse_input_event(e)


## What is said to be in H-4's way is the very part that is, and not the heaviest one of all that hangs together; and it looks at that.
func _names() -> void:
	print("-- what is in its way"); var s := g.sim
	for t: MillItem in g.yard.lengths(): g._forget(t.id); s.items[t.id].where = "gone"
	var at := g.hauler.position; var ahead := -g.hauler.global_basis.z; var side := g.hauler.global_basis.x; var high := at + ahead * 2.2 + Vector3(0, 5.5, 0)
	var n: int = s.add_steel(MillSteel.whole([MillSteel.between("girder", high - side * 3.0, high + side * 3.0), MillSteel.between("tube", high, high - Vector3(0, 5.4, 0))], [[0, 1, high]], MillSteel.weld(high - side * 3.0, side) + MillSteel.weld(high + side * 3.0, side)), Vector3.ZERO); g._embody(n)
	check(await until(func() -> bool: return g.hauler.awake, 13.0), "it is up"); await put(at + side * 4.0 + Vector3(0, 0.05, 0)); await until(func() -> bool: return g.hauler.shut_by == n, 6.0)
	var said_: String = g.yard.across(); check("strut" in said_ and not "girder" in said_, "the strut is what stands in its way: %s" % said_)
	# It looks at that, but for a glance now and then at whoever is there.
	var looks := func() -> bool: var head := -g.hauler.model.head.global_basis.z; var to := g.hauler.shut_at - g.hauler.model.head.global_position; return Vector2(head.x, head.z).normalized().dot(Vector2(to.x, to.z).normalized()) > 0.97
	check(await until(looks, 4.0), "looking at it")
	var junk := s.add("JunkMotor", at + ahead * 6.0 + Vector3(0, 0.6, 0)); g._embody(junk); check(await until(func() -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return l.text == "H-4 cannot get by. A strut is fixed across its way."), 40.0), "and it says so")
	# There is work behind it as well, and it is not to stand there for good because of what is in front.
	var behind := s.add("JunkMotor", at - ahead * 7.0 + Vector3(0, 0.6, 0)); g._embody(behind); check(await until(func() -> bool: return g.hauler.load_id == behind or g.hauler.position.distance_to(at) > 2.0, 90.0), "and then turns to what it can get at: %s" % g.hauler.position); g.hauler.position = at; g.hauler.rotation.y = MillMap.H4_YAW
	# And so for what lies over it while it is down.
	s.flags.erase("hauler"); g.hauler.awake = false; var low := at + Vector3(0, 2.2, 0); s.items[n].where = "gone"; g._forget(n)
	n = s.add_steel(MillSteel.whole([MillSteel.between("girder", low + side * 3.0 + Vector3(0, 3, -4), low + side * 3.0 + Vector3(0, 3, 4)), MillSteel.between("beam", low - side * 2.0, low + side * 3.0 + Vector3(0, 3, 0))], [[0, 1, low + side * 3.0 + Vector3(0, 3, 0)]], MillSteel.weld(low + side * 3.0 + Vector3(0, 3, -4), side) + MillSteel.weld(low + side * 3.0 + Vector3(0, 3, 4), side)), Vector3.ZERO); g._embody(n); await idle(0.5)
	check("beam" in g.yard.keeps_down() and not "girder" in g.yard.keeps_down(), "the beam is what holds it down: %s" % g.yard.keeps_down())


## What is said tells where a thing is, or what to do about it.
func _told() -> void:
	print("-- what is said"); var s := g.sim; var has := func(part: String) -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return part in l.text)
	for w: String in MillMap.WRECKS:
		for k in MillMap.CAR.size(): s.cuts[w][k] = MillMap.CAR[k][2]
		s._say("clear", {"wreck": w}); await idle(0.3)
	check(has.call("under the mill") and has.call("doors"), "what is out of the way, and of what: %s" % [g.hud.lines.map(func(l: Dictionary) -> String: return l.text)])
	s.open = 1.0; s.lock.wound = 1.0; await put(Vector3(20.0, 0.05, MillPorch.AT.z + 0.2)); await face(MillLock.grip(1)); await idle(0.4); key(KEY_E, true); await until(func() -> bool: return s.lock.wound < 0.0, 12.0); key(KEY_E, false)
	check(s.lock.wound < 0.0 and has.call("inner door"), "the wheel that shuts one door before it opens the other says so: wound to %.2f" % s.lock.wound)
	s.flags.open = true; s.flags.commons = true; _lit(); await idle(0.4); join("pilot", "bearings"); await idle(0.6); await put(Vector3(8.4, 0.05, 110.9)); await face(MillMap.place("bearings", Vector3(0.18, 1.02, 0.25))); await idle(0.3); await tap(KEY_E); await idle(0.9)
	check(s.on.bearings and s.working("bearings") and not s.wheels.floats(s) and has.call("never stop"), "a feed that may stop, and why that will not do: %s" % [g.hud.lines.map(func(l: Dictionary) -> String: return l.text)])


## Where somebody sat in the cabin for nine days: the log, the lamp over it, the board, the screens and the doors all answer a hand.
func _nine_days() -> void:
	print("-- the watch"); var s := g.sim; var at := Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(18.4, 8.0, 38.0)); var words := func() -> Array: return g.hud.lines.map(func(l: Dictionary) -> String: return l.text)
	# A door is taken hold of wherever on it one looks, shut or standing open, from either side.
	for k in 2:
		for spot: Vector3 in [Vector3(0, 0.55, 0.35), Vector3(0, 1.60, 0.70), Vector3(0, 1.20, 1.10)]:
			for from: float in ([33.9, 36.0] if k == 0 else [42.1, 40.0]): await put(Vector3(17.4, 8.25, from)); await face(MillCabin.hinge(k) * spot); await idle(0.1); check(said("Open") and g.look.get("door", -1) == k, "door %d, at %s from %.1f: %s %s" % [k, spot, from, g.look, _words()])
		await put(Vector3(17.4, 8.25, 33.9 if k == 0 else 42.1)); await face(MillCabin.hinge(k) * Vector3(0, 1.60, 0.70)); await idle(0.1); await tap(KEY_E); await idle(1.5); check(s.flags.has(MillCabin.DOORS[k]), "door %d opens, looked at in its middle" % k)
		await put(Vector3(16.9, 8.05, 33.5 if k == 0 else 42.5)); await face((g.cabin._leaves[k] as Node3D).global_transform * Vector3(0, 1.3, 0.6)); await idle(0.2); check(said("Shut"), "and standing open it is held by any of it: %s" % [_words()])
	# The way through stays open, and the desk is there to be walked into.
	await put(Vector3(17.5, 8.25, 35.3)); g.yaw = PI; g.pitch = 0.0; key(KEY_W, true); check(await until(func() -> bool: return g.body.position.z > 41.0, 4.0), "nothing stands in the way from door to door: %s" % g.body.position); key(KEY_W, false)
	await put(Vector3(16.6, 8.2, 37.2)); g.yaw = PI / 2; await idle(0.2); key(KEY_W, true); await idle(1.0); key(KEY_W, false); check(g.body.position.x > 16.0 and g.body.position.x < 16.5, "one stands up against the desk: %s" % g.body.position)
	# The log turns its leaf, and turns it back.
	await put(Vector3(16.15, 8.2, 38.2)); await face(at * Vector3(0.24, 0.998, 2.742)); await idle(0.3); _still("watch-log"); check(g.look.get("what", "") == "log" and said("Turn"), "the log: %s %s" % [g.look, _words()])
	await tap(KEY_E); await idle(1.0); _still("watch-turned"); check(g.cabin.get("turned") == 1.0, "a leaf is turned: %s" % g.cabin.get("turned")); check(heard("Nine days, one hand"), "and something is said of it: %s" % [words.call()]); await tap(KEY_E); await idle(1.0); check(g.cabin.get("turned") == 0.0, "and turned back")
	# With no current the lamp over it and the screens are dead, and say so. With it they are not.
	await face(at * Vector3(0.24, 1.50, 3.0)); await idle(0.2); check(said("Light"), "the lamp: %s %s" % [g.look, _words()]); await tap(KEY_E); await idle(0.3); check(heard("No current"), "it says why not: %s" % [words.call()])
	await put(Vector3(16.3, 8.2, 36.8)); await face(at * Vector3(-1.56, 1.01, 3.06)); await idle(0.2); await tap(KEY_E); await idle(0.3); check(heard("Dark glass"), "the screens: %s" % [words.call()])
	_lit(); await idle(2.5); var see: Array = g.cabin.find_children("*", "Label3D", true, false).filter(func(l: Label3D) -> bool: return l.is_visible_in_tree()); check(see.size() == 2 and see.any(func(l: Label3D) -> bool: return "TURNS" in l.text) and see.any(func(l: Label3D) -> bool: return "MJ" in l.text), "both tell of the works: %s" % [see.map(func(l: Label3D) -> String: return l.text)]); await face(at * Vector3(-1.56, 1.01, 3.06)); await idle(0.3); _still("watch-screens")
	check(g.view.hall._of("cab_lamp").on, "the lamp burns, for it was switched on"); await until(func() -> bool: return g.hud.title == "", 8.0); await put(Vector3(16.15, 8.2, 38.2)); await idle(0.9); await face(at * Vector3(0.24, 1.50, 3.0)); await idle(0.3); check(said("Out"), "and can be put out: %s %s" % [g.look, _words()]); await tap(KEY_E); await idle(0.3); check(not g.view.hall._of("cab_lamp").on, "out")
	# What is on the board, and the rest.
	for e: Array in [[Vector3(16.9, 8.2, 36.4), Vector3(-1.535, 1.75, 0.1), "Forty-one names"], [Vector3(16.9, 8.2, 35.6), Vector3(-2.50, 1.87, 0.1), "nine times"], [Vector3(16.9, 8.2, 36.0), Vector3(-2.12, 1.56, 0.1), "underlined"], [Vector3(16.9, 8.2, 36.0), Vector3(-2.085, 1.95, 0.1), "nothing ever comes"], [Vector3(16.9, 8.2, 36.9), Vector3(-1.035, 1.89, 0.1), "waving"], [Vector3(16.9, 8.2, 36.9), Vector3(-1.06, 1.10, 0.33), "Nine tins"], [Vector3(16.3, 8.2, 39.9), Vector3(1.70, 1.02, 3.06), "only ever asked"], [Vector3(16.1, 8.2, 37.5), Vector3(-0.483, 1.98, 3.29), "held up to the glass"], [Vector3(17.6, 8.2, 39.3), Vector3(1.47, 1.0, 1.59), "slept"]]:
		await put(e[0]); await face(at * (e[1] as Vector3)); await idle(0.2); await tap(KEY_E); await idle(0.2); check(heard(e[2]), "%s: %s, looking at %s" % [e[2], words.call(), g.look])


## A loose end on the floor is taken by whoever aims about a hand's length beside it. And no lead goes in from where no hand could be.
func _near() -> void:
	print("-- a hand's length beside"); var s := g.sim; _lit(); g.dread.wait = 9999.0; var c: int = s.cables.keys().filter(func(n: int) -> bool: return s.cables[n].ends.any(func(e: Dictionary) -> bool: return e.machine == ""))[0]; var e: int = 0 if s.cables[c].ends[0].machine == "" else 1
	var plug: Node3D = (g.ropes[c] as MillRope).plugs[e]; var at := plug.position; var from := Vector3(0, 0, 1.3); for k in 8: var way := Vector3(0, 0, 1.3).rotated(Vector3.UP, k * TAU / 8.0); var q := PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.5, 0), at + way + Vector3(0, 0.5, 0), 1); if g.get_world_3d().direct_space_state.intersect_ray(q).is_empty(): from = way; break
	await put(Vector3(at.x, 0.05, at.z) + from); await idle(0.3); var side := from.normalized().cross(Vector3.UP); var got := {}
	for off: float in [0.0, 0.12, 0.24, 0.30, 0.55]: await face(plug.position + side * off); await frames(3); got[off] = g.look.get("what", "") == "plug" and g.look.cable == c
	check(got[0.0] and got[0.12] and got[0.24] and got[0.30], "seen from beside it: %s" % got); check(not got[0.55], "and not from anywhere")
	await face(plug.position + side * 0.27); await click(); await idle(0.3); check(g.holding == [c, e], "a click there takes it: %s" % [g.holding]); g.let_go(); await idle(0.4)
	var coil := near_item("CableCoil"); var hole := MillMap.port("hoist", 1); var lever := MillMap.place("hoist", Vector3(0.165, 1.02, 0.25)); var last := {}
	for far: float in [1.8, 2.4, 2.8, 3.1, 3.3]:
		await put((hole.origin + hole.basis.z * far) * Vector3(1, 0, 1) + Vector3(0, 0.05, 0)); g.things[coil].position = g.camera.position - g.camera.basis.z * 0.7; s.items[coil].where = "world"; g.grab(coil); g._latched = true; await face(lever); await idle(0.2); var plugs: bool = g.look.get("what", "") == "port"; g.let_go(); await idle(0.5); await face(lever); await idle(0.2); last[far] = [plugs, g.look.get("machine", "") == "hoist"]
	check(last.values().all(func(v: Array) -> bool: return v[0] == v[1]) and last[1.8][0], "a lead goes in from where its lever can be reached, and from no further: %s" % last)


## H-4 swings round with somebody standing beside it: it waits, or draws its arms in, and never puts them through anyone.
func _room() -> void:
	print("-- beside H-4"); _lit(); g.dread.wait = 9999.0; var h := g.hauler; var s := g.sim; for id: int in g.things.keys(): if g.things[id] is MillLength: s.saw(id, Vector3.ZERO, 99.0)
	await idle(0.5); h.awake = true; h._woke = MillHauler.WAKING
	for where: Vector3 in [Vector3(1.55, 0.05, -1.0), Vector3(-1.55, 0.05, -1.0), Vector3(0.9, 0.05, -2.5), Vector3(2.2, 0.05, 0.4)]:
		h.position = Vector3(-4.0, 0, 62.0); h.rotation.y = 0.0; h.bed.clear(); h.load_id = -1; h._swing = 0.0; h.state = "back"; h._wait = 99.0; await put(h.position + where); var least := INF; var into := INF; var start := h.rotation.y; await idle(1.0)
		h._path.assign([h.position + Vector3(0.5, 0, 9.0)]); h._bay = 0; h.state = "haul"
		for n in 150:
			await process_frame; if h.state != "haul": break
			var me := h.to_local(g.body.position); var gap := Vector2(maxf(absf(me.x) - 0.95, 0.0), maxf(absf(me.z - 0.1) - 1.5, 0.0)).length(); into = minf(into, gap)
			for k in 2: var hand: Vector3 = h._hands[k].at; least = minf(least, _flat(me, Vector3(hand.x * 1.1, 0, -0.9), hand))
		check(least > 0.40 and into > 0.10, "stood at %s: arms %.2f m from the middle of me, its flank %.2f m, and it turned %.2f" % [where, least, into, absf(wrapf(h.rotation.y - start, -PI, PI))])
	# Nobody near, and it turns.
	h.position = Vector3(-4.0, 0, 62.0); h.rotation.y = 0.0; await put(h.position + Vector3(6, 0.05, 0)); h._path.assign([h.position + Vector3(0.5, 0, 9.0)]); h.state = "haul"; await idle(5.0); check(h.position.z > 63.5, "and with room it goes: %s" % h.position)


func _flat(p: Vector3, a: Vector3, b: Vector3) -> float: var q := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), Vector2(a.x, a.z), Vector2(b.x, b.z)); return q.distance_to(Vector2(p.x, p.z))


## What the climber walks over does not throw its view about; a wall it walks up is still soon its floor.
func _tips() -> void:
	print("-- small things underfoot"); _lit(); g.sim.shape = "climber"; g.sim.flags.climber = true; g._be("climber"); g.dread.wait = 9999.0; var at := Vector3(0, 0, 62.0); var worst := {}
	for high: float in [0.05, 0.10, 0.16]:
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(1.6, high, 0.30); c.shape = s; b.add_child(c); g.add_child(b); b.position = at + Vector3(0, high * 0.5, 0); await put(at + Vector3(0, 0.05, 1.2)); g.yaw = 0.0; g.pitch = -0.2; await idle(0.5); key(KEY_W, true); var tip := 0.0; var fast := 0.0; var was := g._stance.y
		var from := g.sim.time
		while g.sim.time - from < 1.3: await process_frame; var now := g._stance.y; tip = maxf(tip, rad_to_deg(now.angle_to(Vector3.UP))); fast = maxf(fast, rad_to_deg(now.angle_to(was))); was = now
		key(KEY_W, false); worst[high] = [snappedf(tip, 0.1), snappedf(fast, 0.1), snappedf(g.body.position.z - at.z, 0.01)]; b.queue_free(); await frames(5)
	# On a lid that lies askew one stands crooked, and still looks out level.
	for lean: float in [12.0, 20.0]:
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(1.6, 0.10, 1.4); c.shape = s; b.add_child(c); g.add_child(b); b.transform = Transform3D(Basis(Vector3.BACK, deg_to_rad(lean)), at + Vector3(0, 0.30, 0)); await put(at + Vector3(0, 0.55, 0)); g.yaw = 0.0; g.pitch = 0.0; await idle(1.0)
		var feet := rad_to_deg(g.climb.frame.y.angle_to(Vector3.UP)); var eyes := rad_to_deg(g._stance.y.angle_to(Vector3.UP)); worst[lean] = [snappedf(eyes, 0.1), snappedf(feet, 0.1), -1.0]; check(feet > lean * 0.7, "it stands on the slope: %.0f" % feet); b.queue_free(); await frames(5)
	print("   ", worst); check(worst.values().all(func(v: Array) -> bool: return v[0] < 5.0 and v[2] < -0.4), "the view stays within 5 degrees of level, and it gets over")
	await put(Vector3(-18.0, 0.05, 50.0)); g.yaw = PI * 0.5; g.pitch = 0.0; await idle(0.4); key(KEY_W, true); var t := 0.0; var began := -1.0
	for n in 300:
		await process_frame; t += g.get_process_delta_time(); var on := rad_to_deg(g.climb.frame.y.angle_to(Vector3.UP)); if began < 0.0 and on > 60.0: began = t
		if began >= 0.0 and rad_to_deg(g._stance.y.angle_to(g.climb.frame.y)) < 15.0: break
	key(KEY_W, false); check(began >= 0.0 and t - began < 0.55, "up a wall, and the wall is its floor %.2f s later: %s" % [t - began, g.climb.frame.y])


## Whoever is made another way is made with empty hands: what lay in the old ones lies on the floor, and a small body has not got hold of what it could never lift.
func _empty() -> void:
	var s := g.sim; s.flags.climber = true; give("pilot", "Canister"); s.lever("pilot"); join("pilot", "printer"); var at := MillMap.place("printer", Vector3(1.2, 0.05, 3.4))
	await put(at); var n: int = s.add("JunkMotor", at + Vector3(0, 0.5, 1.2)); g._embody(n); await idle(1.0); await face((g.things[n] as MillItem).to_global((g.things[n] as MillItem).center_of_mass)); await idle(0.3); await click(); await idle(0.5); check(g.carrying == n, "in hand: %s" % g.things[n].position)
	check(g.ask("become", ["climber"]) == "", "another body"); check(await until(func() -> bool: return g.climbing() and g.shaping() <= 0.0, 8.0), "the small one"); await idle(0.5)
	check(s.beyond(n) != "", "which cannot lift it: %s" % s.beyond(n)); check(g.carrying < 0 and not (g.things[n] as MillItem).carried, "and has not got it in hand"); check(g.things[n].position.y < 0.6, "it lies on the floor: %s" % g.things[n].position)
	var c: int = g.ropes.keys().filter(func(k: int) -> bool: return s.cables[k].ends.all(func(e: Dictionary) -> bool: return e.machine not in ["pilot", "printer"]))[0]; s.unplug(c, 1); await idle(0.3); g.end_in_hand(c, 1); await idle(0.5); check(g.holding == [c, 1], "a cable's end in hand"); check(g.ask("become", ["walker"]) == "", "and back"); check(await until(func() -> bool: return not g.climbing() and g.shaping() <= 0.0, 8.0), "the tall one"); check(g.holding.is_empty(), "with no cable in hand")


## What has a loose wire on it lies on its iron, and not on the wire with a gap of air under it. Face down, a fan stands on its axle and leans.
func _lies() -> void:
	for kind: String in MillItem.LIMP:
		for side: Vector3 in [Vector3.RIGHT, Vector3.LEFT]:
			var n: int = g.sim.add(kind, Vector3(6.0, 0.45, 12.0)); g.sim.items[n].turn = Quaternion(side, PI / 2); g._embody(n); var t: MillItem = g.things[n]; await idle(5.0); var mesh: Mesh = t.model.mesh; var low := 9.0; var wire := 9.0
			for k in mesh.get_surface_count():
				for v: Vector3 in mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]:
					var y := (t.model.global_transform * v).y
					if mesh.surface_get_material(k).resource_name in MillItem.LIMP[kind]: wire = minf(wire, y)
					else: low = minf(low, y)
			check(low < 0.015 and low > -0.03 and (kind != "JunkFan" or side == Vector3.RIGHT or absf(t.basis.z.y) > 0.995), "%s, %s: lies %.3f m over the floor, its wire %.3f, up %s, asleep %s" % [kind, side, low, wire, t.basis.z, t.sleeping]); g.sim.items[n].where = "gone"; g._forget(n); await frames(5)
	# And the dark under everything that lies about is where it touches, however it leans: laid lower than that it is not seen, and the thing hangs in the air.
	var off := []
	for id: int in g.things:
		var t: MillItem = g.things[id]; if t.freeze or not t.visible or t._shade == null or not t._shade.visible or t.model.mesh == null: continue
		var low := 9999.0; for k in t.model.mesh.get_surface_count(): if t.model.mesh.surface_get_material(k) == null or t.model.mesh.surface_get_material(k).resource_name not in MillItem.LIMP.get(t.kind, []): for v: Vector3 in t.model.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]: low = minf(low, (t.model.global_transform * v).y)
		if absf(t._shade.global_position.y - low) > 0.02: off.append([t.kind, snappedf(low - t._shade.global_position.y, 0.001)])
	check(off.is_empty(), "%d things lie over their shade: %s" % [off.size(), off])
