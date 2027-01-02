extends "res://tests/mill_play.gd"
## The end of the demo, played for real: what is found in the garden, the works stopped by hand, and who comes.
## AAD_SANDBOX=1 PART=found|vigil|shy godot --path game -s tests/story_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late()
	if part in ["", "found"]: await _found()
	if part in ["", "vigil"]: await _vigil()
	if part == "shy": await _shy()
	check(_errors.count == 0, "no script or shader errors"); print("STORY PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## Everything done but the garden.
func _late() -> void:
	var s := g.sim; for id: String in ["hall", "coolant", "drive"]: s.fitted[id] = true
	for f: String in ["balcony", "ground", "hall", "hauler", "mill", "fed", "open", "cabin", "hand"]: s.flags[f] = true
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): s.cut(w, k, 9.0); g.view.cut_away(w, k)
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	give("pilot", "Canister"); give("pilot", "Canister"); s.lever("pilot"); join("pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); s.on.drive = true; s.spin = 1.0; s.open = 1.0; s.frost = s.aims(); join("post5", "lance"); join("post5", "intake"); s.lever("lance"); s.lever("intake")
	await idle(1.0); g.hud.memories.clear(); s.events.clear(); await put(Vector3(0.0, 0.05, 104.0))


func _found() -> void:
	join("post4", "commons"); await idle(1.5); check(g.sim.working("commons"), "the garden is lit"); check(await walk([Vector3(0, 0, 110.0), Vector3(-1.8, 0, 121.0), Vector3(-1.6, 0, 130.6)]), "in to the garden"); await face(g.view.shoot.global_position); check(await until(func() -> bool: return g.sim.flags.has("shoot"), 2.0), "somebody waters it"); await idle(6.5); check(g.sim.aim()[0] == "See how they lived", g.sim.aim()[0])
	check(await walk([Vector3(4.6, 0, 130.0), Vector3(11.0, 0, 130.6)]), "over to the counter"); await face(Vector3(12.9, 0.95, 130.5)); check(await until(func() -> bool: return g.sim.flags.has("row"), 2.0), "what is on the counter is noticed"); _still("row"); await idle(1.0); _still("memory"); check(not g.hud.memories.is_empty() or g.hud._said > 0.0, "and something comes back")
	var lie: Array = MillMap.KEPT.map(func(k: Array) -> bool: return g.things.values().any(func(t: MillItem) -> bool: return t.kind == k[0] and t.position.distance_to(Vector3(12.95, 0.95, 130.5)) < 0.6)); check(lie == [true, true, true], "fuse, relay and grip lie there still: %s" % [lie])
	var fuse := near_item("PartFuse"); check(await take(fuse), "and can be picked up"); await click()
	check(await walk([Vector3(6.4, 0, 137.0), Vector3(1.4, 0, 146.0), Vector3(0.5, 0, 154.6)]), "on to the last door"); await face(Vector3(0.2, 1.4, 157.7)); check(await until(func() -> bool: return g.sim.flags.has("door"), 2.0), "the last door"); _still("door"); check(g.sim.aim()[0] == "Stop the works", g.sim.aim()[0]); await idle(1.0)


## The works off, the lamps off, and then wait.
func _dark() -> void:
	for f: String in ["commons", "shoot", "row", "door"]: g.sim.flags[f] = true
	for id: String in ["lance", "intake"]: if g.sim.on[id]: g.sim.lever(id)
	if g.sim.on.commons: g.sim.lever("commons")
	await put(Vector3(-0.4, 0.05, 124.6)); if not g.lamp.visible: await tap(KEY_L)
	await idle(0.2); check(g.sim.aim()[1].contains("carry"), "one's own lamp is a light too: %s" % g.sim.aim()[1]); await tap(KEY_L)
	check(not g.lamp.visible, "lamp out"); await face(Vector3(0.8, 1.6, 150.0)); g.hud.memories.clear()


func _vigil() -> void:
	await _dark(); var v := g.vigil; check(g.sim.aim()[0] == "Keep still", g.sim.aim()[0]); check(await until(func() -> bool: return v.act == "comes", 14.0), "somebody comes"); g.arms._bored = 0.0; g.arms._act = ""; await idle(0.6); check(g.arms._act == "", "and one's own hands keep still: %s" % g.arms._act); await idle(3.4); _still("comes")
	for a: Array in [["waters", 30.0], ["looks", 16.0], ["round", 7.0], ["fills", 34.0], ["knocks", 8.0], ["waits", 5.0], ["hears", 9.0]]:
		var ok: bool = await until(func() -> bool: return v.act == a[0], a[1]); if a[0] == "looks": check(v.model.global_position.distance_to(g.body.position) < 3.6, "it comes over, to %.1f m" % v.model.global_position.distance_to(g.body.position))
		check(ok, "it %s, at %s" % [a[0], v.model.position.snapped(Vector3.ONE * 0.1)]); if not ok: return
		if a[0] == "round": check(g.sim.aim()[0] == "See where it goes", g.sim.aim()[0]); await _follow(v)
		await face(v.model.global_position + Vector3(0, 0.3, 0)); await idle(1.0 if a[0] == "fills" else 1.4); _still(a[0])
	check(await until(func() -> bool: return g.sim.flags.has("ended"), 8.0), "the door answers"); check(await until(func() -> bool: return g.hud.title.begins_with("HARROW"), 4.0), "and that is the end"); await idle(1.0); _still("end"); check(await until(func() -> bool: return g.hud.title == "" and g.hud.dark == 0.0, 12.0), "and then it is yours again"); check(v.act == "" and not v.model.visible, "it has gone"); check(v.cup.visible and v.cup.position == MillVigil.CUP, "and the cup is where it was"); await face(v.cup.global_position); _still("cup"); await idle(2.0); check(v.act == "", "and does not come twice")


## After it, at a distance, as anyone would.
func _follow(v: MillVigil) -> void: check(await walk([Vector3(-7.6, 0, 126.0), Vector3(-8.4, 0, 136.0), Vector3(-5.0, 0, 145.0), Vector3(-3.4, 0, 151.6)]), "it can be followed"); check(v.act in ["round", "fills"], "and does not mind: %s, %s" % [v.act, v.why])


## It is sent straight across every bench and table on that floor, and must go round.
func _past() -> void:
	var v := g.vigil; var was := v._at; var ball := SphereShape3D.new(); ball.radius = 0.28; var ask := PhysicsShapeQueryParameters3D.new(); ask.shape = ball; ask.collision_mask = 3; var met := 0; var through: Array = []
	for b in g.get_children().filter(func(n: Node) -> bool: return n is RigidBody3D and n.mass > 50.0):
		var mid := v.to_local(b.global_position); mid.y = MillVigil.R; if not MillVigil.FLOOR.grow(-3.0).has_point(Vector2(mid.x, mid.z)): continue
		var from := mid - Vector3(0, 0, 3.0); var to := mid + Vector3(0, 0, 3.0); met += 1; v._at = Transform3D(Basis.looking_at(to - from, Vector3.UP), from); v._go([from, to]); var d := 0.0
		while d < v._path.get_baked_length():
			ask.transform = Transform3D(Basis.IDENTITY, v.to_global(v._path.sample_baked(d))); d += 0.1
			if g.get_world_3d().direct_space_state.intersect_shape(ask, 32).any(func(h: Dictionary) -> bool: return h.collider == b): through.append(b.name); break
	v._at = was; check(met > 1 and through.is_empty(), "it goes round the benches and tables, and not through them: %d of %d gone through" % [through.size(), met])


func _shy() -> void:
	await _dark(); _past(); var v := g.vigil; key(KEY_A, true); await idle(2.0); key(KEY_A, false); check(v.act == "" and v._still < 2.5, "it does not come while somebody moves"); check(await until(func() -> bool: return v.act == "waters", 50.0), "it comes when nobody does"); await idle(1.0); await tap(KEY_L); await idle(0.3); check(v.act == "leaves", "a lamp, and it is off"); await face(v.model.global_position); _still("off")
	# Out over the lip of the garden and across the floor on its feet: it does not fly, nor is it ever facing another way from one moment to the next.
	# Looked at a tick at a time: where the machine has other work, one frame holds many, and a step or a turn is missed or counted twice.
	var ticks := Engine.max_physics_steps_per_frame; Engine.max_physics_steps_per_frame = 1
	var high := 0.0; var flips := 0.0; var faced := v.model.global_basis; var then := g.sim.time; var up := 0.0; var longest := 0.0; var clock := g.sim.time
	while v.act == "leaves" and g.sim.time - then < 20.0:
		await process_frame; var p := v.model.position; var b := v.model.global_basis
		if p.z < MillVigil.WALL - 2.0: high = maxf(high, p.y - MillVigil.high_at(p) - StalkerModel.RIDE); if g.sim.time > clock: flips = maxf(flips, b.z.angle_to(faced.z) / (g.sim.time - clock))
		if g.sim.time > clock: faced = b; clock = g.sim.time
		up = up + root.get_process_delta_time() if p.z < MillVigil.WALL - 2.0 and v.model._limbs.all(func(l: Dictionary) -> bool: return l.t < 1.0) else 0.0; longest = maxf(longest, up)
	Engine.max_physics_steps_per_frame = ticks
	check(high < 0.60, "it goes over the floor, and not through the air: %.2f m above it" % high); check(flips < 9.0, "and turns to go: %.1f radians a second" % flips); check(longest < 0.25, "with a foot under it: never more than %.2f s with none" % longest)
	check(await until(func() -> bool: return v.act == "", 14.0), "and gone"); check(not g.sim.flags.has("ended"), "that was not the end")
	await tap(KEY_L); v.wait = 0.0; check(await until(func() -> bool: return v.act == "comes", 14.0), "it comes again"); await idle(3.0); g.sim.lever("lance"); await idle(0.3); check(v.act == "leaves", "and is off again when the ship begins to eat: %s" % v.act)
