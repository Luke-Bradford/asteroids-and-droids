extends "res://tests/porch_play.gd"
## Plays the way over to the tender and back with real keys, on two legs and on six.
## AAD_SANDBOX=1 PART=over|load|home|six|switch|lost|rail|end godot --path game -s tests/dray_play.gd


func put(p: Vector3) -> void: g.floats.leave(); await super.put(p)
func at(p: Vector3) -> Vector3: return MillTender.AT + p
func rel() -> String: return "%s, line %.1f, going %.1f" % [(g.body.position - MillTender.AT).snapped(Vector3.ONE * 0.1), g.floats.on, g.body.velocity.length()]
func word(what: String) -> bool: return g.hud.keys.any(func(q: Array) -> bool: return q[1] == what)
func plant() -> int: return g.sim.items.keys().filter(func(id: int) -> bool: return g.sim.items[id].kind == MillTender.PLANT)[0]


## Look one way and hold a key until something is so.
func go(p: Vector3, code: Key, what: Callable, seconds: float) -> bool:
	key(code, true); var t := g.sim.time; var ok := false
	while g.sim.time - t < seconds:
		if what.call(): ok = true; break
		var d := (g.climb.frame.inverse() if g.climbing() else Basis.IDENTITY) * (p - g.camera.position); if d.length() > 0.4: g.yaw = lerp_angle(g.yaw, atan2(-d.x, -d.z), 0.25); g.pitch = lerpf(g.pitch, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4), 0.25)
		await process_frame
	key(code, false); await frames(3); return ok


func on_line(t: float) -> void:
	await put(MillTender.line(t) + Vector3(0, -MillGame.EYE if not g.climbing() else 0.0, 0)); g.floats.take(t); await frames(20)


## From the deck to the hatch, and in.
func _over() -> void:
	await put(Vector3(25.7, 0.05, 117.9)); await idle(0.3); check(g.floats.footed, "feet hold to the deck: " + where()); await face(MillTender.line(1.6)); check(g.look.get("what", "") == "line", "the line is in view: %s" % [g.look]); check(word("Hold"), "in a word: %s" % [g.hud.keys]); _still("foot"); await click(); check(g.floats.on >= 0.0, "and in hand"); await idle(0.5); check(word("Let go"), "and how to let go: %s" % [g.hud.keys])
	key(KEY_SHIFT, true); check(await go(at(Vector3.ZERO), KEY_W, func() -> bool: return g.floats.on > 30.0, 12.0), "up it, hand over hand: " + rel()); check(g.floats.loose(), "with nothing falling any more"); _still("up"); var was := g.floats.on; await idle(1.0); check(absf(g.floats.on - was) < 1.6, "it stops when you do: %.1f" % (g.floats.on - was)); await face(Vector3(0, 60, 120)); await idle(0.6); _still("back")
	check(await go(Vector3(26, 1, 119), KEY_W, func() -> bool: return g.floats.on < was - 2.0, 4.0), "looking back, it goes back: " + rel()); await on_line(140.0); check(await go(at(Vector3(-3.4, 0.6, 1.3)), KEY_W, func() -> bool: return g.floats.on < 0.0, 12.0), "to the end of it, and off: " + rel()); key(KEY_SHIFT, false)
	check(await go(at(Vector3(-4.6, 0.8, 1.9)), KEY_W, func() -> bool: return g.camera.position.distance_to(MillLock.grip(5)) < 1.8, 6.0), "up her side by hand: " + rel()); await idle(0.6); check(g.body.velocity.length() < 0.15, "and it holds there: %.2f" % g.body.velocity.length()); _still("side")
	check(await wind(5, func() -> bool: return g.sim.tender.hatch >= 1.0, 14.0), "the hatch winds open: %.2f" % g.sim.tender.hatch); check(not g.sim.flags.has("dray"), "not been in"); check(await go(at(Vector3(-4.3, 1.5, 1.3)), KEY_W, func() -> bool: return absf(g.body.position.z - MillTender.AT.z - 1.3) < 0.3, 5.0), "before it: " + rel()); _still("open")
	await go(at(Vector3(-20, 1.5, 1.3)), KEY_W, func() -> bool: return false, 2.5); check(g.floats.near and g.body.velocity.length() < 0.6, "hands do not carry it out of reach: " + rel())
	check(await go(at(Vector3(0.6, 1.3, 1.3)), KEY_W, func() -> bool: return g.body.position.x > MillTender.AT.x - 1.4, 6.0), "in: " + rel()); await idle(1.2); check(g.body.is_on_floor() and not g.floats.loose(), "and there is a floor: " + rel()); check(g.sim.flags.has("dray"), "she is known"); await face(at(Vector3(0.1, 1.0, -6.0))); _still("in")
	var t := g.sim.time; await tap(KEY_SPACE); await until(func() -> bool: return not g.body.is_on_floor(), 1.0); await until(func() -> bool: return g.body.is_on_floor(), 6.0); check(g.sim.time - t > 1.6, "a small pull: %.1f s off the floor" % (g.sim.time - t)); await face(at(Vector3(-0.3, 1.3, 8.0))); await idle(0.4); _still("fore")


## The load is in the way of the plant. Draw it clear, then the plant out of its seat.
func _load() -> void:
	g.sim.tender.hatch = 1.0; g.sim.flags.dray = true; await put(at(Vector3(0.0, 0.05, -2.6))); await idle(0.5); var n := plant(); check(not await steer(at(Vector3(0, 0, -7.0)), 0.5, 3.0), "no way through on foot: " + rel())
	for k in 6:
		var best := -1; for id: int in g.things: if g.sim.items[id].kind == "Pallet": var p: Vector3 = g.things[id].position - MillTender.AT; if absf(p.x) < 1.15 and p.z < -4.2 and (best < 0 or p.y > g.things[best].position.y - MillTender.AT.y): best = id
		if best < 0: break
		var t: MillItem = g.things[best]; await steer(at(Vector3(clampf(t.position.x - MillTender.AT.x, -0.6, 0.6), 0, -3.4)), 0.4, 5.0); await face(t.to_global(t.center_of_mass)); if k == 0: check(word("Drag"), "in a word: %s" % [g.hud.keys]); _still("load")
		await click(); if not check(g.carrying == best and g._tow != null, "hold of a pallet"): break
		await steer(at(Vector3(1.7 if k % 2 else -1.7, 0, -1.2)), 0.4, 9.0); print("    moved to ", t.position - MillTender.AT); if g.carrying == best: await click(); await idle(0.4)
		# Round what was just put down, not through it.
		await steer(at(Vector3(signf(g.body.position.x - MillTender.AT.x) * 1.9, 0, 0.9)), 0.4, 3.0); await steer(at(Vector3(0.0, 0, 0.9)), 0.4, 3.0); await steer(at(Vector3(0.0, 0, -1.8)), 0.6, 5.0)
	_still("clear"); check(await walk([at(Vector3(0.0, 0, -4.4)), at(Vector3(0.0, 0, -6.5))]), "through to the plant: " + rel()); await face(g.things[n].to_global(Vector3(0, 0.5, 0))); check(g.look.get("item", -1) == n, "the plant is in view: %s" % [g.look]); await idle(0.3); _still("plant")
	await click(); await idle(0.4); check(g.carrying == n, "drawn from its seat"); check(not g.sim.tender.alive(g.sim) and g.floats.loose(), "the dark, and no floor"); check(g._tow == null, "held, not dragged"); await idle(3.0); var up := 0; for i in g.dray._loose_in_her(): if i.id != n and i.linear_velocity.length() > 0.02: up += 1
	check(up >= 4, "what was loose has come up: %d" % up); _still("dark"); check(await go(at(Vector3(0.0, 1.2, -2.0)), KEY_W, func() -> bool: return g.body.position.z > MillTender.AT.z - 4.6, 14.0), "back out through the door with it: " + rel()); check(g.carrying == n, "still in hand"); await face(at(Vector3(0, 1.2, -6))); _still("adrift")


## Home with it: along the line, down into weight, through the lock and into its cradle.
func _home() -> void:
	var s := g.sim; s.tender.hatch = 1.0; s.flags.dray = true; s.flags.crewlock = true; var n := plant(); await put(at(Vector3(-1.4, 0.4, 1.3))); s.haul(n); var t: MillItem = g.things[n]; t.stand(Transform3D(Basis.IDENTITY, at(Vector3(-0.4, 0.9, 1.3)))); t.loose(); await idle(0.4); g.grab(n); g.latch(); check(g.carrying == n and g._tow == null, "in hand"); await idle(0.6)
	check(await go(at(Vector3(-5.0, 0.9, 1.3)), KEY_W, func() -> bool: return g.body.position.x < MillTender.AT.x - 4.2, 12.0), "out by the hatch: " + rel()); check(await go(MillTender.line(159.6), KEY_W, func() -> bool: return g.look.get("what", "") == "line", 8.0), "down to the line: " + rel()); await idle(0.5); await face(MillTender.line(159.6)); check(g.look.get("what", "") == "line" and word("Hold"), "the line can be had with full hands: %s, %s" % [g.look.get("what", ""), rel()]); _still("line")
	await tap(KEY_E); check(g.floats.on > 150.0 and g.carrying == n, "had: " + rel()); key(KEY_SHIFT, true); var a := g.floats.on; var s0 := s.time; check(await go(Vector3(26, 1, 119), KEY_W, func() -> bool: return g.floats.on < a - 12.0, 14.0), "it goes, slowly at first: %.1f s for 12 m" % (s.time - s0)); check(g.carrying == n and t.position.distance_to(MillTender.line(g.floats.on)) < 2.2, "with it slung under: %.1f" % t.position.distance_to(MillTender.line(g.floats.on))); _still("slung")
	g.floats.on = 24.0; await idle(0.1); t.position = MillTender.line(24.0) - Vector3(0, 1.2, 0); g.latch(); check(await go(Vector3(26, 1, 119), KEY_W, func() -> bool: return g.floats.on < 0.0, 16.0), "down to the deck: " + rel()); key(KEY_SHIFT, false); s.lock.wound = -1.0; check(await go(Vector3(24.6, 0.2, 116.6), KEY_W, func() -> bool: return g.floats.footed and g.body.is_on_floor(), 8.0), "to its feet on the deck: " + where()); check(g.carrying == n and g._tow == null, "with it still afloat before you: %s, held %s" % [t.position.snapped(Vector3.ONE * 0.1), g.carrying == n]); _still("deck")
	# In at the lock it gets its weight back, and has to be dragged.
	check(await walk([Vector3(24.6, 0, 115.5), Vector3(17.0, 0, 115.5)]), "in through the lock with it: " + where()); await idle(0.6); check(g.carrying == n and g._tow != null, "where it is heavy again: %s, held %s" % [t.position.snapped(Vector3.ONE * 0.1), g.carrying == n]); _still("heavy")
	if g.carrying == n: await click()
	s.lock.wound = 1.0; await idle(0.2); t.position = Vector3(10.4, 0.05, 113.4); t.linear_velocity = Vector3.ZERO; await put(Vector3(9.0, 0.05, 112.4)); await idle(0.4); await face(t.to_global(t.center_of_mass)); await click(); check(g.carrying == n and g._tow != null, "hold of it in the garden"); await face(MillMap.place("cradle", Vector3(0.72, 0.9, 0.1))); await steer(Vector3(10.5, 0, 112.0), 0.3, 6.0); await face(MillMap.place("cradle", Vector3(0.0, 0.1, 0.2))); check(word("Fit"), "the cradle takes it: %s %s" % [g.look, g.hud.keys]); await tap(KEY_E); check(s.in_place(MillTender.seat("cradle")) == n, "fitted"); check(is_equal_approx(s.gives("cradle"), MillTender.GIVES), "and it gives"); await idle(0.6); await put(Vector3(9.2, 0.05, 113.4)); await face(MillMap.place("cradle", Vector3(0.1, 0.7, 0))); _still("cradle")
	join("cradle", "commons"); await idle(1.0); check(s.working("commons"), "the garden is lit with the mills dead")


## On six feet: along the line, on to her, and over the top of the load.
func _six() -> void:
	await small(Vector3(26.7, 0.1, 117.9)); await idle(0.5); await face(MillTender.line(1.2)); _still("low"); print("    eye ", g.camera.position, " ", where()); check(g.look.get("what", "") == "line", "the line, from low down: %s" % [g.look]); await click(); check(g.floats.on >= 0.0, "on it"); key(KEY_SHIFT, true); check(await go(at(Vector3.ZERO), KEY_W, func() -> bool: return g.floats.on > 20.0, 10.0), "up: " + rel()); check(g.climb.frame.y.angle_to(MillFloat.side(g.floats.on)) < 0.2, "standing on it"); _still("walks"); await on_line(150.0)
	check(await go(at(Vector3(-3.4, 0.6, 1.3)), KEY_W, func() -> bool: return g.climb.grips and g.floats.on < 0.0, 14.0), "to her side, and on to it: " + rel() + where()); key(KEY_SHIFT, false); await idle(0.4); check(g.climb.grips, "it holds: " + where()); _still("hull")
	g.sim.tender.hatch = 1.0; await put(at(Vector3(0.0, 0.1, -2.6))); await idle(0.6); check(g.climb.grips and g.climb.frame.y.y > 0.9, "on her floor: " + where()); check(await go(at(Vector3(0.0, 2.0, -5.2)), KEY_W, func() -> bool: return g.body.position.y > MillTender.AT.y + 1.3, 9.0), "up the load: " + rel());
	# Right up on to it, over its top to the back edge, down that to the sill of the doorway, and then in. Walked at straight through the load, it gets there by luck.
	for leg: Array in [[Vector3(0.05, 2.6, -4.9), func() -> bool: return g.climb.frame.y.y > 0.8 and g.body.position.y > MillTender.AT.y + 1.35], [Vector3(0.0, 1.55, -6.6), func() -> bool: return g.climb.frame.y.z < -0.6 or g.body.position.z < MillTender.AT.z - 5.75], [Vector3(0.0, 0.05, -6.15), func() -> bool: return g.body.position.y < MillTender.AT.y + 0.35]]: await go(at(leg[0]), KEY_W, leg[1], 6.0)
	check(await go(at(Vector3(0.0, 0.3, -7.5)), KEY_W, func() -> bool: return g.body.position.z < MillTender.AT.z - 6.5, 16.0), "over the load to the plant: " + rel()); _still("over")


## Its switch lets a small body do what it could not.
func _switch() -> void:
	var n := plant(); g.sim.flags.dray = true; await small(at(Vector3(0.45, 0.1, -6.9))); await face(g.things[n].to_global(Vector3(0, 0.45, 0.2))); check(g.look.get("item", -1) == n, "the plant: %s" % [g.look]); await click(); check(g.carrying < 0 and g.sim.tender.alive(g.sim), "too heavy for six legs"); await face(MillMap.place("dray", Vector3(0.72, 0.95, 0.12))); check(g.look.get("machine", "") == "dray" and word("Off"), "its switch: %s %s" % [g.look, g.hud.keys]); _still("switch")
	await tap(KEY_E); await idle(0.4); check(not g.sim.on.dray and g.floats.loose(), "off, and nothing falls"); check(g.sim.tender.alive(g.sim), "but the lamps burn"); await face(g.things[n].to_global(Vector3(0, 0.45, 0.2))); check(word("Take"), "and now: %s" % [g.hud.keys]); await click(); await idle(0.3); check(g.carrying == n and not g.sim.tender.alive(g.sim), "out it comes"); _still("out")
	await click(); await put(at(Vector3(0.2, 0.9, 1.0))); await idle(MillFloat.STRANDED + 1.0); check(MillTender.aboard(g.body.position), "nobody is lost in the middle of her: " + rel()); check(await go(at(Vector3(0.2, 1.6, 6.0)), KEY_W, func() -> bool: return g.body.position.z > MillTender.AT.z + 2.5, 5.0), "nor stuck there: " + rel())


## Between her rails and her side there is a hand's room and no more: nobody on two legs gets in behind them, and one who was left there gets out.
func _rail() -> void:
	g.sim.flags.dray = true; g.sim.tender.hatch = 1.0
	for p: Vector3 in [Vector3(-2.68, 0.05, -2.5), Vector3(-2.68, 0.05, -5.0), Vector3(2.68, 0.05, -2.5), Vector3(2.68, 0.05, 1.0), Vector3(2.68, 0.05, 3.3)]:
		var in_ := Vector3(-signf(p.x) * 1.2, 0, 0); await put(at(p)); await idle(0.5); check(await go(at(p + in_ + Vector3(0, MillGame.EYE, 0)), KEY_W, func() -> bool: return absf(g.body.position.x - MillTender.AT.x) < 2.3, 4.0), "out from behind the rail at %s: %s" % [p, rel()])
	for p: Vector3 in [Vector3(-2.0, 0.05, -5.0), Vector3(2.0, 0.05, -2.5), Vector3(2.0, 0.05, 3.3)]:
		await put(at(p)); await idle(0.3); g.yaw = -PI / 2 * signf(p.x); g.pitch = 0.0; key(KEY_W, true); var far := 0.0
		for n in 4: await tap(KEY_SPACE); await idle(0.9); g.yaw += [0.5, -1.0, 0.5, 0.0][n]; far = maxf(far, absf(g.body.position.x - MillTender.AT.x))
		key(KEY_W, false); check(far < 2.5, "and not in behind it from %s: %.2f" % [p, far])


## Whoever holds on going past the line's end comes up against her side, and the eye keeps off it whichever way she curves.
func _end() -> void:
	for hurry: bool in [false, true]:
		await on_line(156.0); key(KEY_SHIFT, hurry); await face(MillTender.line(161.9)); key(KEY_W, true); var least := 9.0; var t := 0.0
		while t < 6.0:
			await idle(0.1); t += 0.1
			for k in 24: var way := Vector3(cos(k * 2.4), 0, sin(k * 2.4)) * sqrt(1.0 - pow(1.0 - (k + 0.5) / 12.0, 2.0)) + Vector3.UP * (1.0 - (k + 0.5) / 12.0); var q := PhysicsRayQueryParameters3D.create(g.camera.position, g.camera.position + way * 0.5, 1); var h := g.get_world_3d().direct_space_state.intersect_ray(q); if not h.is_empty(): least = minf(least, g.camera.position.distance_to(h.position))
		key(KEY_W, false); key(KEY_SHIFT, false); check(least > 0.15, "the eye keeps off her side: never nearer than %.2f m, %s" % [least, rel()])


## Letting go, pushing off, throwing, and being lost.
func _lost() -> void:
	await on_line(60.0); await face(MillTender.line(60.0) + Vector3(-30, 40, 0)); await idle(0.4); await tap(KEY_SPACE); await idle(0.6); check(g.floats.on < 0.0 and g.body.velocity.length() > 2.0, "pushed off: " + rel()); g.floats.jets.gas = 0.0; var v := g.body.velocity; key(KEY_S, true); await idle(1.0); key(KEY_S, false); check(g.body.velocity.distance_to(v) < 0.05, "and with no gas nothing changes it: %.2f" % g.body.velocity.distance_to(v)); _still("off")
	check(await until(func() -> bool: return g.floats.jets.brought != MillJets.NOT, 20.0), "the ship comes for it: " + rel()); check(await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 90.0), "all the way: " + rel()); await idle(1.0); check(g.floats.footed, "to its feet on the deck: " + rel()); g.floats.jets.gas = MillJets.FULL
	# A thing thrown sends you the other way.
	var i := g.sim.add("OreIron", at(Vector3(-9, 2, 1))); g._embody(i); await put(at(Vector3(-9.0, 0.6, 2.0))); g.grab(i); g.latch(); await face(at(Vector3(-30, 2, 2))); await idle(0.4); check(not g.floats.near, "out of reach of anything"); g.body.velocity = Vector3.ZERO; await tap(KEY_SPACE); check(g.carrying < 0 and g.body.velocity.x > 0.3, "thrown one way, gone the other: %.2f" % g.body.velocity.x); check(await until(func() -> bool: return g.floats.near and g.body.velocity.length() < 0.2, 14.0), "until there is something to hold: " + rel())
	# The plant let go of out there is not lost for good.
	var n := plant(); g.sim.haul(n); var t: MillItem = g.things[n]; t.stand(Transform3D(Basis.IDENTITY, at(Vector3(0, 40, 0)))); t.loose(); await idle(0.4); check(t.position.distance_to(MillTender.line(MillTender.nearest(t.position))) < 3.0, "the plant fetches up on the line: %.1f" % t.position.distance_to(MillTender.line(MillTender.nearest(t.position))))
	await put(at(Vector3(-1.4, 0.4, 1.3))); g.save(); var o := MillSim.new_game(); g.keep(); check(o.restore(JSON.parse_string(JSON.stringify(g.sim.save()))) and (o.items[n].at as Vector3).distance_to(t.position) < 0.1, "and all of it is kept")
