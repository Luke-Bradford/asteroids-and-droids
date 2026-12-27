extends "res://tests/deep_play.gd"
## The case by the Kettle's hold and the bed it is for, played for real. AAD_SANDBOX=1 PART=found|bed|green|haul godot --path game -s tests/garden_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART"); if part != "found": await _late(); _plant(); _burning(); _there()
	match part:
		"found": await _found()
		"bed": await _bed()
		"green": await _green()
		"haul": await _haul()
	check(_errors.count == 0, "no script or shader errors"); print("GARDEN PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## The ship lies beside the Kettle, and the garden is lit.
func _there() -> void:
	var s := g.sim; for f: String in ["commons", "shoot", "row", "door", "ended", "lit", "sailed", "board", "cold", "kettle", "rock", "moved", "under", "gallery"]: s.flags[f] = true
	s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.belt.off = s.voyage.rocks(); s.on.commons = true; s.on.intake = true; s.power.solve(s)
func out(a: float, r: float, y := 0.05) -> Vector3: return MillGarden.MIDDLE + Vector3(cos(a) * r, y, sin(a) * r)
func seeds() -> int:
	for n: int in g.sim.items: if g.sim.items[n].kind == MillGarden.SEED: return n
	return -1
func real(is_so: Callable, secs: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < secs * 1000.0:
		if is_so.call(): return true
		await process_frame
	return is_so.call()


func _found() -> void:
	var at := MillKettle.AT; g.sim.worn.append(MillMap.COAT); g.sim.kettle.aft.gate = 1.0; await put(at + Vector3(55.3, 0.05, -16.5)); await face(at + MillGarden.LEFT); await idle(1.5); _still("wall"); await put(at + MillGarden.LEFT + Vector3(1.35, -1.11, 0.1)); await face(at + MillGarden.LEFT + Vector3(0, 0.45, 0)); await idle(0.4); _still("says"); _wall(at + MillGarden.LEFT); await face(at + MillGarden.LEFT); await idle(0.4); _still("case"); var n := seeds()
	check(g.look.get("item", -1) == n, "it is seen: %s" % [g.look]); g._press(); await idle(0.8); check(g.carrying == n and g.sim.items[n].where == "world", "and taken"); await face(at + MillGarden.LEFT); _still("taken"); await idle(1.0); check(g.sim.flags.has("m_seed"), "and the ship says something"); await face(at + Vector3(70, 1, -16)); await idle(0.4); _still("held")


func _bed() -> void:
	var s := g.sim; var n := seeds(); s.items[n].where = "world"; s.items[n].at = out(0.6, 5.2, 0.3); g.things[n].loose(); (g.things[n] as MillItem).position = out(0.6, 5.2, 0.3); await put(out(0.6, 6.4)); await face((g.things[n] as MillItem).position); await idle(0.8); g._press(); await idle(0.6); check(g.carrying == n, "the case is in hand")
	await put(out(0.6, 4.35)); await face(out(0.6, 1.5, 0.5)); await idle(0.6); _still("offers"); check(g.hud.keys.any(func(q: Array) -> bool: return q[1] == "Sow"), "it can be sown: %s" % [g.hud.keys]); await tap(KEY_E); await idle(0.5); check(s.garden.sown, "and is"); _still("sown"); g._release(); await idle(0.5)
	# Ice, drawn over the floor to the foot of it.
	var b := s.add(MillFloe.BLOCK, out(-2.6, 7.6, 0.4)); g._embody(b); await idle(1.0); await put(out(-2.6, 8.8)); await face((g.things[b] as MillItem).position); await idle(0.5); _still("ice"); g._press(); await idle(0.4); check(g.carrying == b, "hold of the ice"); await walk([out(-2.35, 8.0), out(-2.2, 6.0), out(-2.0, 4.7)]); g.let_go(); print("  ice at %.1f from the middle" % ((g.things[b] as MillItem).position - MillGarden.MIDDLE).length())
	check(await real(func() -> bool: return s.garden.wet > 40.0, 15.0), "it melts there: %.0f" % s.garden.wet); await put(out(-2.35, 6.8)); await face((g.things[b] as MillItem).position); await idle(0.4); _still("melts"); check(await real(func() -> bool: return s.items[b].where == "gone", 60.0), "all of it"); await idle(0.5); check(not g.things.has(b), "and is no longer there"); await put(out(-2.35, 4.6)); await face(out(-2.35, 2.0, 0.4)); await idle(0.5); _still("wet")


func _green() -> void:
	var s := g.sim; var d := s.garden; d.sown = true; d.wet = MillFloe.KG * 2.0; s.kettle.fellow.free = true; s.kettle.fellow.home = true; s.kettle.fellow.x = 4.4; s.kettle.floe.full.fill(0); s.kettle.floe.turns += 1; await put(out(-2.35, 5.6)); await face(out(-2.35, 1.5, 0.6)); await idle(1.0); _still("two_wet")
	for e: Array in [["sprouts", 0.06], ["young", 0.25], ["half", 0.55], ["ripe", 1.0]]: d.wet = MillGarden.NEEDS; for k in MillGarden.PLOTS: d.plots[k] = clampf(float(e[1]) * (1.0 - 0.06 * k), 0.0, 1.0)
	d.plots.fill(0.06); await idle(1.5); _still("sprouts"); d.plots.fill(0.25); await idle(0.4); _still("young"); d.plots.fill(0.6); await idle(0.4); _still("half"); d.plots.fill(1.0); await idle(0.4); _still("ripe"); await put(out(-2.35, 4.25)); await face(out(-2.2, 2.0, 0.6)); await idle(0.4); _still("wheat"); await put(out(-0.95, 4.25)); await face(out(-0.95, 2.0, 0.6)); await idle(0.4); _still("near2"); await put(out(0.4, 4.25)); await face(out(0.4, 2.0, 0.6)); await idle(0.4); _still("near3")
	for k in MillGarden.PLOTS: d.plots[k] = 1.0 - 0.11 * k
	await put(out(PI * 0.75, 9.5)); await face(out(0, 0, 1.6)); await idle(0.6); _still("whole"); var f := s.kettle.fellow; await put(out(f.x + 0.55, 6.6)); await face(MillGarden.MIDDLE + Vector3(cos(f.x), 0.2, sin(f.x)) * MillFellow.ROUND); await idle(0.6); _still("mate"); check(g.plot.fellow.lamp().distance_to(f.stands(s)) < 2.0, "K-2 is seen where it is: %s" % g.plot.fellow.lamp()); check(g.plot.fellow.to_global(g.plot.fellow.lamp()).distance_to(f.stands(s)) < 2.0, "in the ship"); var was := f.x; await idle(14.0); check(absf(f.x - was) > 0.05, "it goes round: %.2f to %.2f, at %d" % [was, f.x, f.at]); await face(MillGarden.MIDDLE + Vector3(cos(f.x), 0.2, sin(f.x)) * MillFellow.ROUND); _still("mate2")
	s.on.commons = false; s.power.solve(s); await put(out(PI * 0.75, 7.5)); await face(out(0, 0, 1.0)); await idle(1.5); _still("dark"); print("  drawn: %d plants" % g.plot._sorts.values().reduce(func(a: int, m: MultiMeshInstance3D) -> int: return a + m.multimesh.visible_instance_count, 0))
func _wall(c: Vector3) -> void:
	for m: MeshInstance3D in g.kettle.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not (m.global_transform * m.get_aabb()).grow(0.1).has_point(c + Vector3(-0.12, 0.5, 0)): continue
		var tm := m.mesh.generate_triangle_mesh(); var i := m.global_transform.affine_inverse(); for o: float in [-0.35, 0.0, 0.35]: var hit := tm.intersect_segment(i * (c + Vector3(0.6, 0.5, o)), i * (c + Vector3(-0.9, 0.5, o))); if hit: print("  wall %s %.2f at %.3f" % [m.name, o, (m.global_transform * hit.position).x - c.x])


## A block left on the deck by the crew's door, brought in to the bed by one droid with its own hands.
func _haul() -> void:
	var s := g.sim; s.garden.sown = true; s.flags.crewlock = true; s.lock.wound = -1.0; s.port = 1.0; var t := Time.get_ticks_msec(); var b := s.add(MillFloe.BLOCK, Vector3(24.2, 0.4, 114.2)); g._embody(b); await idle(1.0); var i := g.things[b] as MillItem; await put(Vector3(24.6, 0.05, 112.2)); await _grips(b); _still("deck"); await walk([Vector3(23.6, 0, 113.8), Vector3(21.4, 0, 115.4), Vector3(18.6, 0, 115.4), Vector3(16.6, 0, 115.3)]); g.let_go(); await idle(0.6); print("  in the lock: ice %s, droid %s" % [i.position, g.body.position]); _still("lock"); check(i.position.x < 20.0, "it comes over the sill")
	await put(Vector3(15.9, 0.05, 115.9)); await face(MillLock.grip(2)); await idle(0.3); key(KEY_E, true); check(await real(func() -> bool: return s.lock.inner() >= 1.0, 30.0), "the lock turns with it in: %.2f, %s" % [s.lock.wound, s.lock.blocked]); key(KEY_E, false); await idle(0.4)
	await put(Vector3(i.position.x + 1.3, 0.05, 115.2) if i.position.x < 17.5 else Vector3(i.position.x - 1.3, 0.05, 115.2)); await _grips(b); await walk([Vector3(14.6, 0, 115.4), Vector3(10.6, 0, 115.6), Vector3(7.0, 0, 122.0), Vector3(3.6, 0, 129.4)]); g.let_go(); await idle(0.6); var off := Vector2(i.position.x - MillGarden.MIDDLE.x, i.position.z - MillGarden.MIDDLE.z).length(); print("  by the bed: %.1f, after %d s" % [off, (Time.get_ticks_msec() - t) / 1000.0]); _still("there"); check(off < MillGarden.DRINKS + 1.5, "and to the bed")
	if off > MillGarden.DRINKS: await _grips(b); await walk([MillGarden.MIDDLE + Vector3(1.7, 0, -4.4)]); g.let_go()
	check(await real(func() -> bool: return s.garden.wet > 1.0, 12.0), "where it melts: %.1f" % s.garden.wet)
func _grips(b: int) -> void: await face((g.things[b] as MillItem).position); await idle(0.5); g._press(); await idle(0.4); check(g.carrying == b, "hold of it at %s" % (g.things[b] as MillItem).position)
