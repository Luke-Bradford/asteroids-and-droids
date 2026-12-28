extends "res://tests/deep_play.gd"
## The long fire, played for real: past the wheels, what ails it mended by hand or gone round, the cold, and the blow that lights it.
## AAD_SANDBOX=1 PART=mend|round godot --path game -s tests/fire_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); _plant(); await _afloat()
	match part:
		"mend": await _mend()
		"round": await _round()
	check(_errors.count == 0, "no script or shader errors"); print("FIRE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, z: float) -> Vector3: return MillFire.AT + Vector3(x, 0.05, z)


## The wheels are drawn and floated, and the switch is thrown by hand.
func _afloat() -> void:
	var s := g.sim; s.wheels.hatch = 1.0; s.flags.under = true; for n: int in s.items: if s.items[n].where == "world" and MillWheels.within(s.items[n].at): s.items[n].at.x = 5.6; g.things[n].position = Vector3(5.6, -8.4, 146.0 + (n % 4)); g.things[n].reset_physics_interpolation()
	s.lever("bearings"); await idle(0.3); s.wheels.loose = [1.0, 1.0, 1.0]; await put(Vector3(4.4, -8.95, 136.6)); check(g.gallery._leaf.position.x == MillGallery.WAY.x and s.fire.door == 0.0, "the way on is shut"); await face(MillMap.place("wheels", Vector3(0, 1.5, 0.5))); await tap(KEY_E); await idle(0.5); check(s.on.wheels, "the switch is thrown")
	await put(Vector3(4.1, -8.95, 149.6)); await face(Vector3(4.1, -7.6, 153.0)); _still("rolls"); check(await until(func() -> bool: return s.fire.door >= 1.0, 12.0), "and it rolls back"); print("  aim ", s.aim())
	check(await walk([Vector3(4.1, -9, 155.4), at(3.9, -30.0)]), "through, at %s" % g.body.position); check(s.flags.has("gallery") and absf(g.body.position.y + 9.0) < 0.1, "on its floor, and the ship knows"); await idle(0.8); _still("gallery"); print("  aim ", s.aim())


## The cold pumps, from the post by the door, with a cable off the droid's own back.
func _chill() -> void:
	var s := g.sim; var n := s.add("CableCoil", g.body.position); g._embody(n); s.stow(n); g._stand(n); await put(at(3.6, -28.8)); await face(MillMap.port("post6", 0).origin); check(g.look.get("machine", "") == "post6" and g.look.get("what", "") == "port", "the post is seen: %s" % [g.look]); await tap(KEY_E); await idle(0.3); check(not g.holding.is_empty(), "an end in the hand")
	check(await walk([at(3.6, -32.0 + 0.45), at(-3.0, -32.0 + 0.45), at(-3.2, -29.6)]), "round behind the plug, at %s" % g.body.position); await face(MillMap.port("chill", 0).origin); check(g.look.get("machine", "") == "chill", "the pumps are seen: %s" % [g.look.get("machine", g.look.get("what", ""))]); await tap(KEY_E); await idle(0.4); check(s.live("chill"), "joined"); _still("pump")
	await face(MillMap.place("chill", Vector3(0.6, 1.0, 0.3))); await tap(KEY_E); await idle(0.5); check(s.working("chill"), "and running")


func _vessel() -> void:
	var s := g.sim; await put(at(3.3, -3.68)); await face(MillLock.grip(11)); check(await wind(10, func() -> bool: return s.fire.cover >= 1.0, 10.0), "the cover is wound shut"); await idle(0.3); check(absf(g.gallery._lid.rotation.y) < 0.01, "it lies in the hole"); _still("shut"); await put(at(4.0, 30.1)); check(await wind(11, func() -> bool: return s.fire.vent >= 1.0, 8.0), "the way out is opened"); _still("vent")


func fit(id: String, kind: String, from: Vector3, eye: Vector3) -> void:
	var s := g.sim; var n := s.add(kind, from); g._embody(n); s.stow(n); g._stand(n); await put(from); await face(MillMap.place(id, eye)); check(g.look.get("machine", "") == id, "%s is seen: %s" % [id, g.look.get("machine", g.look.get("what", ""))]); _still("before-" + id); await tap(KEY_E); await idle(0.8); check(s.lacks(id) == "" and (g.view.parts[id] as Node3D).visible, id + " is whole"); _still(id)


func _mend() -> void:
	var s := g.sim; await _chill(); await _vessel(); await fit("lead", "PartLead", at(4.1, -9.0), Vector3(2.3, 1.45, 0.1)); await fit("coldline", "PartPipe", at(-3.6, 8.2), Vector3(-3.4, 1.62, -0.16))
	await put(at(3.4, 26.4)); await face(MillMap.place("tanks", MillGallery.READS)); await idle(0.4); check(s.flags.has("fuel"), "the glass on the tanks is read"); _still("tanks"); await until(func() -> bool: return s.fire.empty(), 60.0); check(s.fire.empty() and s.fire.eta(s) < 2.0 * MillSleep.DAY, "empty, and the cold is on its way: %.1f days" % (s.fire.eta(s) / MillSleep.DAY))
	await idle(1.0); print("  says ", s.sleep.says(s)); print("  aim ", s.aim()); for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	for k in 3: s.wheels.held[k] = 0.8
	await _blow()


## With no part at all: two hoops passed by, and everything the wheels hold.
func _round() -> void:
	var s := g.sim; await _chill(); s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0
	for k: int in [MillFire.BURNT, MillFire.SPLIT]: await put(MillFire.hoop(k) + Vector3(4.0, 0.05, 0.5)); await face(g.gallery.grip(k)); check(g.look.get("link", -1) == k, "the link on hoop %d is seen: %s" % [k, g.look.get("what", "")]); await tap(KEY_E); await idle(0.9); check(s.fire.out[k], "and thrown"); _still("link%d" % k)
	await put(MillFire.hoop(0) + Vector3(4.0, 0.05, 0.5)); await face(g.gallery.grip(0)); await tap(KEY_E); await idle(0.3); check(not s.fire.out[0], "a third is refused"); for k in MillFire.HOOPS: s.fire.cold[k] = 1.0 if k != MillFire.SPLIT else 0.0
	for k in 3: s.wheels.held[k] = 0.8
	await put(at(7.2, 0.7)); await face(MillMap.place("strike", MillGallery.HANGS)); await tap(KEY_E); await idle(0.4); check(not s.fire.lit, "eight thousand is not ten"); for k in 3: s.wheels.held[k] = 1.0
	await _blow()


func _blow() -> void:
	var s := g.sim; await put(at(7.2, 0.7)); await face(MillMap.place("strike", MillGallery.HANGS)); check(g.look.get("machine", "") == "strike", "the desk is seen: %s" % [g.look]); await idle(0.3); print("  ", (g.view.screens.strike as Label3D).text.replace("\n", " | ")); _still("desk"); check(s.fire.faults(s).is_empty(), "nothing stands in its way: %s" % [s.fire.faults(s)]); await tap(KEY_E); await idle(0.3); check(s.fire.lit, "struck")
	await put(at(3.9, -2.4)); await face(at(1.0, -12.0) + Vector3(0, 2.6, 0)); for k in 4: await idle(0.9); _still("catch%d" % k)
	await idle(5.0); _still("lit"); check(s.net_of("post1").supply > 3999.0, "the bus has %d kW" % s.net_of("post1").supply); check(s.fire.lit and g.gallery._glows[4].light_energy > MillGallery.GLOWS * 0.5 and g.gallery._room._stair > 0.5, "and it burns"); s.on.drive = false; s.spin = 0.0; await idle(1.0); check(s.live("post1") and s.live("post6"), "without the mill")
	var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); check(b.restore(d) and b.fire.lit, "a saved game has it burning"); print("  aim ", s.aim())
