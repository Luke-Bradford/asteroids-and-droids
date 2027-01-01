extends "res://tests/mill_play.gd"
## What two people who had never seen the game stumbled over in their first hour, played with real keys.
## AAD_SANDBOX=1 PART=plug|ledge|torch|pieces godot --path game -s tests/first_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART")
	if part in ["", "plug"]: await _plug()
	if part in ["", "ledge"]: await _ledge()
	if part in ["", "torch"]: await _torch()
	if part in ["", "pieces"]: await _pieces()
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
	s.size = Vector3(3, 1.1, 0.06); b.position = Vector3(0, 0.55, 58.5); await put(Vector3(0, 0.05, 57.9)); await idle(0.4); await tap(KEY_SPACE); await idle(1.2); check(g.body.position.z < 58.5, "and a rail stops whoever comes to it: %s" % g.body.position); b.free()


## It burns in the air too, and F does not empty the back for somebody who is a step too far off.
func _torch() -> void:
	await put(Vector3(0, 0.05, 60.0)); g.yaw = 0.0; g.pitch = 0.3; await idle(0.3); key(KEY_Q, true); await idle(0.8); check(g.arms.beam.visible and g.arms._idles, "the torch is lit with nothing in front of it"); check(g.arms.beam.global_basis.y.length() < 0.2, "a short flame"); key(KEY_Q, false); await idle(0.4); check(not g.arms.beam.visible, "and out")
	var coil := near_item("CableCoil"); g.things[coil].position = Vector3(0, 0.3, 56.0); g.things[coil].linear_velocity = Vector3.ZERO; var fuse := g.sim.add("PartFuse", Vector3(0, 1, 60)); g._embody(fuse); check(g.ask("stow", [fuse]) == "", "a fuse on the back"); await idle(0.8)
	await face(g.things[coil].to_global(g.things[coil].center_of_mass)); await idle(0.2); check(g.look.get("what", "") == "", "a coil out of reach: %s" % [g.look]); await tap(KEY_F); await idle(0.3); check(g.sim.tray() == [fuse] and g.carrying < 0, "F leaves the back as it is")


## What is cut up falls into its own pieces, and none of it is lost on the way.
func _pieces() -> void:
	for kind: String in ["Crate", "JunkCase", "JunkRack", "JunkMotor", "JunkBeam"]:
		var n := g.sim.add(kind, Vector3(0, 1.0, 64.0)); g._embody(n); await idle(0.9); var t: MillItem = g.things[n]; var was := 0.0
		was = _skin(t.model.mesh)
		await put(t.position * Vector3(1, 0, 1) + Vector3(0, 0.05, 1.7)); await face(t.to_global(t.center_of_mass)); var from := Time.get_ticks_usec(); g.shards.begin(t); var took := (Time.get_ticks_usec() - from) / 1000.0; key(KEY_Q, true); check(await until(func() -> bool: return g.sim.items[n].where == "gone", 6.0), kind + " is cut up"); key(KEY_Q, false); await frames(3)
		var now := 0.0; var parts := g.shards._lying.size(); for l: Dictionary in g.shards._lying: now += _skin(l.see.mesh)
		check(parts >= 5, "%d pieces" % parts); check(absf(now / was - 1.0) < 0.01, "with all of its skin: %.3f of %.3f m2, %.1f ms to begin" % [now, was, took]); _still(kind); await idle(0.6); _still(kind + "-lies")
		check(g.shards._lying.all(func(l: Dictionary) -> bool: return (l.node as Node3D).position.y > -0.2), "and they lie on the deck"); for l: Dictionary in g.shards._lying: l.left = 0.1
		check(await until(func() -> bool: return g.shards._lying.is_empty(), 3.0) and g.shards._jobs.is_empty(), "and then they are gone")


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
