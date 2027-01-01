extends "res://tests/mill_play.gd"
## Plays the rescue of H-4 with real keys, more than one way.
## AAD_SANDBOX=1 PART=climb|cut|hoist|cold|fix|dread|shape|haul|sled godot --path game -s tests/rescue_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); var t := Time.get_ticks_msec(); g.sim.plug(0, 1, "balcony", 0)
	if has_method("_" + part): await call("_" + part)
	else: check(false, "no such part: " + part)
	check(_errors.count == 0, "no script or shader errors"); check(g.body.position.y > -0.5, "still in the world"); print("RESCUE PLAYED %s, %d failed, in %d s" % [part, _failed, (Time.get_ticks_msec() - t) / 1000.0]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left behind"); OS.remove_logger(_errors); quit(_failed)


func small(at: Vector3) -> void: g.sim.flags.climber = true; g.sim.shape = "climber"; await put(at); g._be("climber"); await frames(20)
func where() -> String: return "at %s up %s" % [g.body.position.snapped(Vector3.ONE * 0.1), g.climb.frame.y.snapped(Vector3.ONE * 0.1)]


## Hold forward until something is so.
func ahead(what: Callable, seconds: float) -> bool:
	key(KEY_W, true); var t := g.sim.time; var said := t; var ok := false
	while g.sim.time - t < seconds:
		if what.call(): ok = true; break
		if g.sim.time - said > 1.0: said = g.sim.time; print("    ", where(), " grips ", g.climb.grips)
		await process_frame
	key(KEY_W, false); await frames(4); return ok


## The same, looking where it is going, as anybody would on something narrow.
func ahead_to(at: Vector3, what: Callable, seconds: float) -> bool:
	key(KEY_W, true); var t := g.sim.time; var ok := false
	while g.sim.time - t < seconds:
		if what.call(): ok = true; break
		var d := g.climb.frame.inverse() * (at - g.body.position); if Vector2(d.x, d.z).length() > 0.3: g.yaw = lerp_angle(g.yaw, atan2(-d.x, -d.z), 0.15)
		await process_frame
	key(KEY_W, false); await frames(4); return ok


## Six feet: up a wall, along under the walkway, over an edge, and off again.
func _climb() -> void:
	await small(Vector3(-13.6, 0.05, 45.0)); await idle(0.6); check(g.climb.grips and g.climb.frame.y.y > 0.95, "on the floor: " + where()); check(g.camera.position.y < 0.8, "low down: %.2f" % g.camera.position.y); _still("floor")
	g.yaw = PI / 2; g.pitch = 0.0; check(await ahead(func() -> bool: return g.body.position.y > 3.5, 9.0), "up the wall: " + where()); check(g.climb.frame.y.x > 0.6, "standing out from it: " + where()); await idle(0.4); _still("wall")
	var here := g.body.position; await idle(1.5); check(g.body.position.distance_to(here) < 0.08, "and it stays put: %.2f" % g.body.position.distance_to(here))
	check(await ahead(func() -> bool: return g.body.position.y > 7.0, 6.0), "to the walkway: " + where()); check(await ahead(func() -> bool: return g.climb.frame.y.y < -0.6 or g.body.position.y > 8.4, 6.0), "out along its underside, or up past it: " + where()); _still("under")
	await tap(KEY_SPACE); check(await until(func() -> bool: return g.climb.grips and g.body.position.y < 2.5, 5.0) , "let go, and land: " + where()); await idle(0.7); check(g.climb.grips and g.body.position.y < 2.5, "and holds what it landed on: " + where())
	# Let go of close beside a wall: what one only falls past is not caught hold of.
	g.climb.frame = Basis.IDENTITY; g.climb.grips = false; g.climb._free = 0.0; g.body.velocity = Vector3.ZERO; g.body.position = Vector3(-18.2, 6.0, 47.1)
	check(await until(func() -> bool: return g.climb.grips, 5.0) and g.body.position.y < 2.5, "falls past the wall, down to the floor: " + where())
	# Up the fallen girder, and round it.
	await put(Vector3(-9.0, 0.05, 54.5)); await idle(0.5); var wreck: MillLength = g.things[g.sim.wreck()]; g.yaw = PI / 2; check(await ahead(func() -> bool: return g.stands_on() == wreck, 4.0), "on to the girder: " + where()); check(await ahead_to(Vector3(-14.5, 6.0, 54.5), func() -> bool: return g.body.position.y > 4.0, 6.0), "and up it: " + where()); _still("girder"); check(wreck.worst > 0.0, "it feels the weight: %.2f" % wreck.worst)


## Burn through whatever steel is at a place. True if something came apart.
func burn(at: Vector3, stand: Vector3) -> bool:
	if stand != Vector3.INF: await put(stand)
	await face(at); var p := g.camera.position; var q := PhysicsRayQueryParameters3D.create(p, at + (at - p) * 0.2, 2); q.exclude = [g.body.get_rid()]; var h := root.get_world_3d().direct_space_state.intersect_ray(q); var on: MillLength = h.get("collider") as MillLength
	if on == null: print("  no steel at ", at, " from ", p, ": ", h.get("collider")); return false
	var id := on.id; key(KEY_Q, true); var ok := await until(func() -> bool: return g.sim.items[id].where == "gone", 4.0); key(KEY_Q, false); await frames(3); return ok


func tally(when: String) -> void:
	print("  ", when, ":"); for t in g.yard.lengths(): if t.pinned() or t.global_position.distance_to(MillMap.H4_AT) < 4.0: print("    %d %s %.0f kg, %d pins, %s, worst %.2f, at %s" % [t.id, g.sim.called(t.id), t.mass, t.steel.pins.size(), "held" if t.held else "loose", t.worst, t.global_position.snapped(Vector3.ONE * 0.1)])
	print("    on H-4: ", g.yard.weighs_on_hauler().map(func(t: MillItem) -> String: return "%d" % t.id))


## Where on the girder it is at some x, on its near face.
func on_girder(x: float) -> Vector3: var a := Vector3(-17.0, 7.1, 55.4); var b := Vector3(-10.05, 0.32, 54.5); return a.lerp(b, (x - a.x) / (b.x - a.x))


## With the torch alone, on two feet: cut it down and drag it clear.
func _cut() -> void:
	check(g.yard.weighs_on_hauler().size() == 1 and not g.sim.flags.has("hauler"), "H-4 is under it"); tally("whole")
	check(await burn(on_girder(-10.25), Vector3(-9.0, 0.05, 53.4)), "through the girder's foot"); await idle(2.5); tally("foot cut"); _still("foot")
	check(await burn(on_girder(-13.1), Vector3(-13.4, 0.05, 53.0)), "and above H-4"); await idle(3.0); tally("top cut"); _still("top"); g._be("walker")
	# Now whatever lies on it goes, a piece at a time: cut what is too much, drag what is not.
	for go in 14:
		if g.sim.flags.has("hauler"): break
		var over := g.yard.weighs_on_hauler(); if over.is_empty(): await idle(1.2); continue
		var t: MillLength = over[0]; var best := Vector3.INF; var from := Vector3.INF
		if not t.pinned() and t.mass < 260.0:
			var grip := t.global_position; var least := INF
			for p: Dictionary in t.steel.parts: for e in 5: var q: Vector3 = t.to_global(p.at + p.turn * Vector3(p.l * (e * 0.24 - 0.48), 0, 0)); var d := absf(q.y - 1.1) + absf(q.x + 9.6) * 0.5; if d < least: least = d; grip = q
			var side := -1.0 if grip.x < -11.4 else 1.0; await put(Vector3(-11.4 + side * 2.1, 0.05, clampf(grip.z, 52.0, 56.6))); await face(grip); await frames(4)
			if g.look.get("item", -1) == t.id: await click(); key(KEY_S, true); await idle(3.0); key(KEY_S, false); if g.carrying >= 0: await click()
			await idle(0.6); tally("dragged %d" % t.id); continue
		for p: Dictionary in t.steel.parts:
			if p.p == "chain": continue
			# Through the middle, as anybody would: halves can be dragged, and slices off the end take all day.
			for e in 7:
				var q: Vector3 = t.to_global(p.at + p.turn * Vector3(p.l * (e * 0.15 - 0.45), 0, 0)); if q.y > 3.4 or q.y < 0.3 or Vector2(q.x + 11.4, q.z - 54.0).length() > 2.6: continue
				if best == Vector3.INF or q.distance_to(t.global_position) < best.distance_to(t.global_position): best = q
		if best == Vector3.INF: break
		var way := Vector3(best.x + 11.4, 0, best.z - 54.0).normalized(); from = best + (way if way.length() > 0.5 else Vector3.RIGHT) * 1.3; from.y = 0.05; await burn(best, from); await idle(1.6); tally("cut again")
	check(await until(func() -> bool: return g.sim.flags.has("hauler"), 13.0), "H-4 is free"); check(g.hauler.awake, "and up"); await idle(4.0); _still("free")


## Go somewhere with what you are holding; left to itself it would be dropped on the way.
func _bring(at: Vector3) -> void:
	var t: MillItem = g.things[g.carrying]; t.position += at - g.body.position; t.linear_velocity = Vector3.ZERO; await put(at)


## A sled chilled from the flask, drawn off the door, shoved, ridden into, and one that has no rail under it.
func _sled() -> void:
	_power(); give("coolant", "Grip"); join("pilot", "coolant"); g.sim.lever("coolant"); g.sim.on.printer = false; var f := g.sim.in_place("rack"); await put(MillMap.place("coolant", MillMap.FLASK_AT + Vector3(0.1, 0.05, 1.3))); check(await until(func() -> bool: return g.sim.items[f].fuel == 1.0, 14.0), "the flask fills at the rack"); await face(g.things[f].to_global(g.things[f].center_of_mass)); _still("rack")
	check(await take(f), "and comes away in the hand"); var at := func(w: String, p: Vector3) -> Vector3: return (g.view.sleds[w] as Node3D).to_global(p)
	# The one under the drum has nothing to hang from.
	await _bring(at.call("car1", Vector3(0, 0, 1.7)) + Vector3(0, 0.05, 0)); check(g.carrying == f, "flask still in hand"); await face(at.call("car1", Vector3(0, 0.27, 0.6))); check(g.look.get("what", "") == "piece" and [g.settings.controls.named("use"), "Fill"] in g.hud.keys, "a word for it: %s" % [g.hud.keys]); await tap(KEY_E); check(g.sim.sleds.cold.car1 > 0.9 and not g.sim.clear("car1"), "cold, and still in the way"); await idle(0.6); _still("off")
	# The one at the door has.
	g.sim.items[f].fuel = 1.0; var run := g.sim.sleds; await _bring(at.call("car2", Vector3(0, 0, 1.7)) + Vector3(0, 0.05, 0)); await face(at.call("car2", Vector3(0, 0.27, 0.6))); await tap(KEY_E); check(g.run.rides(), "filled, it hangs"); await click(); await idle(1.4); check(g.carrying < 0, "flask down"); _still("hangs")
	var load := func() -> int: return g.things.values().filter(func(t: MillItem) -> bool: return t.kind == "Bars" and MillRun._aboard(g.run.root.global_transform.affine_inverse() * t.global_position)).size()
	check(load.call() == 2, "with its load on"); var was := run.along; await put(at.call("car2", Vector3(-2.1, 0, 0)) + Vector3(0, 0.05, 0)); await face(at.call("car2", Vector3(-1.2, 0.3, 0.1))); check([g.settings.controls.named("hands"), "Drag"] in g.hud.keys, "it can be drawn: %s" % [g.hud.keys])
	button(true); await frames(4); check(g.run.held, "in hand"); key(KEY_S, true); await idle(2.6); key(KEY_S, false); button(false); await frames(3); print("  drawn %.2f m, going %.2f m/s" % [was - run.along, run.speed]); check(was - run.along > 0.6 and run.speed < -0.2, "and it comes"); check(not g.run.held, "let go")
	var v := run.speed; await put(at.call("car2", Vector3(0, 0, 2.6)) + Vector3(0, 0.05, 0)); await idle(2.0); check(absf(run.speed - v) < 0.02, "it does not slow down"); check(await until(func() -> bool: return g.sim.clear("car2"), 30.0), "and is out of the door's way"); check(load.call() == 2, "its load still on"); _still("goes")
	# From behind, with all your weight.
	v = run.speed; await put(at.call("car2", Vector3(1.8, 0, 0)) + Vector3(0, 0.05, 0)); await face(at.call("car2", Vector3(-4.0, 0.9, 0))); key(KEY_W, true); await idle(3.0); key(KEY_W, false); print("  shoved to %.2f m/s" % run.speed); check(run.speed < v - 0.5, "shoved, it goes quicker"); check(g.body.position.y < 0.2, "and is not climbed: %.2f" % g.body.position.y)
	# In front of it.
	run.speed = -3.0; run.along = maxf(run.along, 40.0); await put(MillSleds.on_run(run.along - 4.5).origin + Vector3(0, 0.05, 0)); var stood := g.body.position; await idle(1.8); check(g.body.position.distance_to(stood) > 0.8, "it does not stop for you: %.1f m" % g.body.position.distance_to(stood)); check(run.speed > -3.0 and run.speed < -1.0, "and is a little slower for it: %.2f" % run.speed); check(g.body.position.y > -0.2 and g.body.position.y < 1.0, "no harm done")
	print("  %.0f m to the far stop" % run.along); check(await until(func() -> bool: return run.speed > -0.9, 10.0 + run.along / 0.9), "the far stop turns it: %.1f m, %.2f m/s" % [run.along, run.speed]); await idle(0.5); print("  load left: ", load.call()); _still("stop"); var free: float = g.things.values().reduce(func(m: float, t: MillItem) -> float: return maxf(m, t.linear_velocity.length()) if t.kind == "Bars" else m, 0.0); check(free < 5.0, "nothing flung: %.1f" % free)


func _power() -> void: give("pilot", "Canister"); give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "hoist"); join("pilot", "printer")


## With the hoist: free one end, and let the ship lift the rest.
func _hoist() -> void:
	_power(); await put(MillMap.place("hoist", Vector3(0.1, 0.05, 1.5))); await face(MillMap.place("hoist", Vector3(0.1, 1.2, 0.25))); check(g.look.get("machine", "") == "hoist", "the hoist's panel"); await tap(KEY_E); check(g.sim.on.hoist, "it pulls"); _still("panel"); await idle(1.5); var feet := g.yard.chained(); print("  fast at ", feet); check(feet.size() >= 5 and feet.all(func(f: Vector3) -> bool: return g.yard.shed.any(func(r: Vector3) -> bool: return r.distance_to(f) < 0.1)), "rust falls from each of the %d places that hold" % feet.size()); _still("strains"); check(await until(func() -> bool: return not g.sim.on.hoist, 7.0), "and slips, for the other end is held"); await frames(3); check(g.yard.slipped().contains(MillYard.MANY[feet.size()] + " places"), "and it is said how many: " + g.yard.slipped()); check(g.yard._sifting.size() == feet.size(), "and rust sifts on from each of them")
	check(await burn(on_girder(-10.25), Vector3(-9.0, 0.05, 53.4)), "through the foot"); check(await burn(on_girder(-13.1), Vector3(-13.4, 0.05, 53.0)), "and the high side"); await idle(0.5); tally("before")
	var on: MillLength = null; var fast := [0.0]; var watch := func() -> void: for t in g.yard.lengths(): fast[0] = maxf(fast[0], t.linear_velocity.length())
	physics_frame.connect(watch)
	for t in g.yard.lengths(): if t.on_winch(): on = t
	# What still pins the beam: its stay, and the prop if it kept it.
	for go in 5:
		for t in g.yard.lengths(): if t.on_winch(): on = t
		if not on.held or not (on.steel.pins as Array).any(func(p: Dictionary) -> bool: return p.to == "hull"): break
		var at := Vector3.INF
		for p: Dictionary in on.steel.pins: if p.to == "hull" and on.to_global(p.at).y < 1.0: at = on.to_global(p.at)
		if at == Vector3.INF: break
		var foot := MillSteel.nearest(on.steel, on.to_local(at)); var part: Dictionary = on.steel.parts[foot[0]]; var spot: Vector3 = on.to_global(part.at + part.turn * Vector3(foot[1] - signf(foot[1]) * 0.45, 0, 0)); await burn(spot, Vector3(spot.x + 1.1, 0.05, spot.z + 0.9)); await idle(0.6)
		for t in g.yard.lengths(): if t.on_winch(): on = t
	tally("legs gone"); check(g.yard.chained().size() < feet.size(), "fewer places hold: %s" % g.yard.slipped()); check(g.yard._sifting.size() <= g.yard.chained().size(), "and from none that is cut"); await put(MillMap.place("hoist", Vector3(0.1, 0.05, 1.5))); await face(MillMap.place("hoist", Vector3(0.1, 1.2, 0.25))); await tap(KEY_E); check(g.sim.on.hoist, "the hoist again"); await idle(6.0); _still("up"); await until(func() -> bool: return not g.sim.on.hoist, 20.0); await idle(1.0)
	for t in g.yard.lengths(): if t.on_winch(): on = t
	check(on != null and on not in g.yard.weighs_on_hauler() and on.on_winch() and not on.steel.pins.any(func(p: Dictionary) -> bool: return p.to == "hull"), "it hangs from the chain alone, off H-4: %s" % on.global_position); physics_frame.disconnect(watch); check(fast[0] < 15.0, "and nothing was flung: %.1f m/s at the most" % fast[0]); tally("raised"); print("  raised ", g.sim.raised, " flags ", g.sim.flags.keys())


## Two at it, as two would go about it: one cuts a leg, the other pulls. One leg is not enough, and is told so. With both gone the hoist tears the rest out.
func _tear() -> void:
	_power(); var pull := func() -> void: await put(MillMap.place("hoist", Vector3(0.1, 0.05, 1.5))); await face(MillMap.place("hoist", Vector3(0.1, 1.2, 0.25))); await tap(KEY_E)
	var fast := [0.0]; var watch := func() -> void: for t in g.yard.lengths(): fast[0] = maxf(fast[0], t.linear_velocity.length())
	physics_frame.connect(watch); var feet := g.yard.chained().size()
	check(await burn(Vector3(-10.63, 0.5, 58.08), Vector3(-9.2, 0.05, 59.2)), "the near leg"); await pull.call(); check(await until(func() -> bool: return not g.sim.on.hoist, 9.0) and g.yard.chained().size() == feet - 1, "one leg gone, and the rest holds: " + g.yard.slipped())
	check(await burn(Vector3(-14.9, 0.55, 56.27), Vector3(-14.2, 0.05, 57.8)), "the far leg"); await pull.call(); await idle(3.0); _still("tears"); check(await until(func() -> bool: return g.yard.chained().is_empty(), 20.0), "both gone, and it tears: %s" % g.yard.slipped()); await until(func() -> bool: return not g.sim.on.hoist, 25.0); await idle(1.0); _still("torn"); tally("torn")
	check(fast[0] < 15.0, "nothing was flung: %.1f m/s" % fast[0]); physics_frame.disconnect(watch); print("  raised %.1f, says: %s" % [g.sim.raised, g.yard.keeps_down()]); check(await until(func() -> bool: return g.sim.flags.has("hauler"), 14.0), "and H-4 can get up")


## With the ship's own cold: burst the pipe on the wreck and what it blows on goes brittle.
func _cold() -> void:
	_power(); give("hall", "PartFuse"); join("printer", "hall"); g.sim.lever("hall"); await idle(0.5); var w: MillLength = g.things[g.sim.wreck()]; var was := w.worst
	await small(Vector3(-13.6, 0.05, 50.0)); await put(on_girder(-15.0) + Vector3(0, 0.35, 0)); await until(func() -> bool: return g.climb.grips, 2.0); await idle(0.5); print("  ", where())
	var tore := on_girder(-15.7) + Vector3(0.1, 0.1, -0.2); await aim_at(tore + Vector3(0, 0, -0.55)); _still("pipe"); var id := g.sim.wreck(); key(KEY_Q, true); var ok := await until(func() -> bool: return g.sim.items[id].where == "gone", 5.0); key(KEY_Q, false); check(ok, "through the pipe from up on the girder"); await frames(8); _still("burst"); check(not g.yard._jets.is_empty(), "it blows"); await idle(2.0); var cold := 0.0; var worst := 0.0
	for t in g.yard.lengths(): worst = maxf(worst, t.worst); for p: Dictionary in t.steel.parts: if p.p == "girder": cold = maxf(cold, p.cold)
	check(cold > 0.9, "the girder is white with it: %.2f" % cold); print("  worst was %.2f, is %.2f" % [was, worst]); _still("frost"); await idle(6.0); check(g.yard._jets.is_empty() or g.yard._jets[0].left < 0.0, "and runs dry")


## Look at a place from whichever way up.
func aim_at(p: Vector3) -> void:
	for k in 3: var d := g.climb.frame.inverse() * (p - g.camera.position); g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4); await frames(8)


## Building: a loose length fixed to the deck, another to it, and what it bears.
func _fix() -> void:
	await put(Vector3(-9.0, 0.05, 47.0)); var id := -1
	for t in g.yard.lengths(): if not t.pinned() and t.mass < 30.0 and (id < 0 or t.mass > g.things[id].mass): id = t.id
	var t: MillLength = g.things[id]; await put(t.global_position + Vector3(1.4, 0.05 - t.global_position.y, 0.4)); await face(t.global_position); await click(); check(g.carrying == id, "a strut in hand: %.0f kg" % t.mass); g.pitch = -0.75; await idle(1.2); check(not g.yard.touching.is_empty(), "it is up against the deck"); print("  keys ", g.hud.keys); check(["E", "Fix"] in g.hud.keys, "one word for it"); await tap(KEY_E); await idle(0.4)
	check(g.carrying < 0 and g.things[id].held and g.things[id].pinned(), "fixed: %d pins" % g.things[id].steel.pins.size()); _still("fixed"); check(g.sim.take(id) in ["It is fixed.", "It is still held, at one end."], "and not to be picked up")
	var two := g.sim.add_steel(MillSteel.whole([MillSteel.part("beam", 1.6)]), g.body.position + Vector3(0, 0.4, 1.2)); g._embody(two); await idle(0.5); await face(g.things[two].global_position); await click(); check(g.carrying == two, "a second one"); await put(Vector3(g.things[id].global_position.x + 0.9, 0.05, g.things[id].global_position.z + 0.5)); await face(g.things[id].global_position); await idle(1.4); var on: Variant = g.yard.touching.any(func(f: Array) -> bool: return f[2] == id); print("  touching ", g.yard.touching); if not on: key(KEY_W, true); await idle(0.8); key(KEY_W, false); await idle(0.4)
	await tap(KEY_E); await idle(0.4); check(g.sim.items[two].where == "gone" or g.things[two].pinned(), "it holds to something"); tally("built"); _still("built")
	# And a load put on a thin arm of it tells.
	var arm := MillSteel.between("tube", Vector3(0, 1.0, 0), Vector3(3.2, 1.0, 0)); var s := MillSteel.whole([arm], [], MillSteel.weld(Vector3(0, 1.0, 0), Vector3.RIGHT)); var three := g.sim.add_steel(s, Vector3(-9.6, 0, 46.0)); g._embody(three); var t3: MillLength = g.things[three]; check(t3.held, "an arm stands out"); await put(Vector3(-7.6, 1.2, 46.0)); check(await until(func() -> bool: return not g.things[three].held, 6.0), "until somebody stands on the end of it"); await idle(1.0); _still("gave")


## Something else aboard: heard, lamps out, seen, things moved, and a cutter gone and got back.
func _dread() -> void:
	for k in 600: g.dread.step(0.5)
	check(g.dread.act == "" and g.dread.wait == 150.0, "nothing at all before the hall is lit"); _power(); give("hall", "PartFuse"); join("printer", "hall"); g.sim.lever("hall"); g.sim.flags.ground = true; await put(Vector3(-9.6, 0.05, 40.0)); await idle(6.0); check(g.sim.flags.has("hall"), "lit")
	check(g.dread.begin("steps") and g.dread.act == "steps", "steps overhead"); check(await until(func() -> bool: return g.dread.act == "", 7.0), "and gone")
	var last := MillHall.BAYS - 1; check(g.dread.begin("lamp"), "lamps go out down the hall"); await idle(0.5); check(not g.view.hall.groups["bank%d" % last].on and g.view.hall.groups.bank4.on, "only those"); g.view.out[last] = 0.1; g.view.out[last - 1] = 0.1; await idle(0.5); check(g.view.hall.groups["bank%d" % last].on, "and come back")
	g.yaw = PI; g.pitch = 0.1; await frames(4); check(g.dread.begin("glimpse"), "something on the wall"); print("  at ", g.dread.body.position.snapped(Vector3.ONE * 0.1), " up ", g.dread.legs.frame.y.snapped(Vector3.ONE * 0.1), " ", snappedf(g.dread.body.position.distance_to(g.body.position), 0.1), " m off"); await idle(0.5); check(g.dread.act == "glimpse", "still"); var spot: Vector3 = g.dread.model.global_position
	await face(spot); check(g.dread.open_to_view(g.dread.body.position, g.dread.legs.frame.y), "in plain view"); g.camera.fov = 22; await frames(6); _still("seen"); g.camera.fov = 72; await frames(2); _still("seen-wide"); check(await until(func() -> bool: return g.dread.act == "gone", 4.0), "looked at, it goes"); await idle(0.35); _still("going"); await idle(0.15); _still("goes"); check(g.dread.body.position.distance_to(spot) > 0.8, "quickly: %.1f m" % g.dread.body.position.distance_to(spot)); check(await until(func() -> bool: return g.dread.act == "" and not g.dread.model.visible, 9.0), "and is not there")
	await put(Vector3(-13.0, 0.05, 14.0)); g.yaw = 0.0; await frames(4); check(g.dread.begin("take"), "something is taken from where it lay"); await idle(1.0); check(g.things.values().any(func(t: MillItem) -> bool: return t.position.distance_to(MillDread.NEST) < 2.5), "to where it keeps things")
	# Dark for long enough, it comes for the cutter.
	await put(Vector3(-9.6, 0.05, 40.0)); g.sim.lever("hall"); g.yaw = PI; await idle(1.0); g.dread.wait = 10.0; g.dread.dark_for = 999.0; check(await until(func() -> bool: return not g.sim.armed, 6.0), "in the dark, it has your cutter"); await idle(1.0); _still("robbed"); check(await until(func() -> bool: return g.dread.act == "", 10.0), "and is off with it"); await idle(1.0)
	key(KEY_Q, true); await idle(0.4); key(KEY_Q, false); check(not g._cutting, "no cutter, no cut"); check(g.sim.aim()[0] == "Find your cutter", "it is wanted back"); var arm := near_item("PartArm"); check(arm >= 0 and g.things[arm].position.distance_to(MillDread.NEST) < 3.0, "it lies with the other things: %s" % [g.things[arm].position if arm >= 0 else Vector3.INF])
	await put(MillDread.NEST + Vector3(-1.8, 0.05, 1.4)); check(await take(arm), "there it is"); await tap(KEY_E); await idle(0.4); check(g.sim.armed and g.carrying < 0, "and on again"); _still("nest")


## Another body takes as long as it takes to be made and shown.
func _changed() -> void: await idle(2.5); await until(func() -> bool: return not g.first_sight.on() and g.camera.position.distance_to(g.eye_at()) < 0.2, 12.0); await idle(0.4)


## Learn a shape from the dead, and be made again in it.
func _shape() -> void:
	_power(); join("printer", "grinder"); g.sim.lever("grinder"); await idle(0.4); await put(MillMap.HUSK_AT + Vector3(1.7, 0.05, -0.4)); var husk := near_item("Husk"); check(await take(husk), "a dead climber, light enough"); _still("husk"); g.things[husk].position = Vector3(-13.7, 1.2, 26.6); await put(Vector3(-13.6, 0.05, 25.6)); await face(Vector3(-13.8, 0.9, 28.0)); await idle(0.8); check(g.carrying == husk, "still in hand"); await tap(KEY_SPACE)
	check(await until(func() -> bool: return g.sim.flags.has("climber"), 25.0), "the ship learns it"); await idle(6.5); await put(Vector3(-13.0, 0.05, 40.0))
	check(await machine("printer", Vector3(1.52, 1.0, 2.12), Vector3(1.0, 0, 3.4)), "at the printer"); await tap(KEY_E); check(not g.hud.list.is_empty() and g.hud.list[0].get("shape", "") == "climber", "it offers the shape: %s" % [g.hud.list[0].name if g.hud.list.size() else "nothing"]); await frames(6); _still("offer"); await tap(KEY_1); check(g.sim.shape == "climber", "asked for"); await _changed(); check(g.climbing() and g.climb.grips, "six feet"); _still("shape")
	g.save(); var t := MillSim.new_game(); check(t.restore(JSON.parse_string(JSON.stringify(g.sim.save()))) and t.shape == "climber", "saved so")
	var heavy := near_item("JunkMotor"); if heavy >= 0: g.grab(heavy); check(g.carrying < 0, "a motor is too much for it"); await aim_at(MillMap.place("printer", Vector3(1.52, 1.0, 2.12))); await tap(KEY_E); check(not g.hud.list.is_empty() and g.hud.list[0].get("shape", "") == "walker", "and back again"); await tap(KEY_1); await _changed(); check(not g.climbing() and g.body.is_on_floor(), "on two feet")


## H-4 at work, watched from beside the plates.
func _haul() -> void:
	give("pilot", "Canister"); give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "grinder"); join("grinder", "hall"); give("hall", "PartFuse"); g.sim.lever("hall"); g.sim.flags.ground = true; await _freed(); Engine.time_scale = 1.0


## A mill that turns, and nothing yet to put in it. H-4 is up, so that nothing else is wanted.
func _running() -> void:
	var s := g.sim; for f: String in ["balcony", "ground", "hall", "hauler"]: s.flags[f] = true
	give("pilot", "Canister"); give("pilot", "Canister"); s.lever("pilot"); give("coolant", "Grip"); give("drive", "PartRelay"); join("pilot", "coolant"); join("pilot", "drive"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0); g.view.cut_away("car1", k)
	for k in 90: s.step(0.1)
	check(s.lever("drive") == "", "the mill: %s" % [s.faults()]); for k in 200: s.step(0.1)
	check(s.bus() and s.aim()[0] == "Let the ship eat", "it turns, and is hungry: " + s.aim()[0])
