extends "res://tests/rescue_play.gd"
## Plays the rock side with real keys: each way out to it, digging, what is found there, and getting back.
## AAD_SANDBOX=1 PART=port|over|eat|jam|feed|lost godot --path game -s tests/rock_play.gd


## The way the crew went: power the port, walk out, find the sounder and the drill, and come home with ore.
func _port() -> void:
	give("burner", "Canister"); g.sim.lever("burner"); join("burner", "coolant"); join("coolant", "port"); await put(Vector3(12.0, 0.05, 23.6))
	check(await machine("port", Vector3(0.1, 1.2, 0.25), Vector3(0.1, 0, 1.6)), "its panel"); await tap(KEY_E); check(g.sim.on.port, "it is asked"); check(await until(func() -> bool: return g.sim.port >= 1.0, 16.0), "and rolls back"); _still("port")
	check(await walk([Vector3(15.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(23.6, 0, 20.0), Vector3(27.0, 0, 20.4)]), "through it on foot: " + where()); check(g.rock.outside(g.body.position) and g.sim.flags.has("rock"), "and outside"); _still("out")
	var y := g.body.position.y; await tap(KEY_SPACE); var top := y; var t := g.sim.time
	while g.sim.time - t < 1.2: top = maxf(top, g.body.position.y); await process_frame
	check(top - y > 1.1, "a hop goes high out here: %.2f" % (top - y))
	var s := near_item("PartSounder"); check(s >= 0, "something by the sled"); check(await steer(g.things[s].position, 1.3), "to it"); await face(g.things[s].position); check(g.look.get("item", -1) == s, "seen"); await tap(KEY_E); check(g.sim.wears("PartSounder"), "and worn"); await idle(0.3)
	await tap(KEY_R); await idle(1.0); check(g.rock._echo.visible and g.rock._echo.multimesh.instance_count > 100, "it hears what is inside: %d" % g.rock._echo.multimesh.instance_count); _still("listen")
	check(await walk([Vector3(34.0, 0, 29.6), MillGround.DRIFT[0], MillGround.DRIFT[1], MillGround.DRIFT[2]]), "down the drift: " + where()); _still("chamber")
	var d := near_item("PartDrill"); check(d >= 0, "the drill is there"); check(await steer(g.things[d].position, 1.3), "to it"); await face(g.things[d].position); await tap(KEY_E); check(g.sim.wears("PartDrill"), "and worn"); await idle(0.5)
	# Into the vein beside it.
	var had := g.things.size(); await _bore_for(4.0); check(g.sim.flags.has("ore") and g.things.size() > had, "ore comes out of the wall: %d lumps" % (g.things.size() - had)); _still("bored"); await idle(1.5)
	var ore := -1; for id: int in g.things: if g.sim.items[id].kind.begins_with("Ore") and (ore < 0 or g.things[id].position.distance_to(g.body.position) < g.things[ore].position.distance_to(g.body.position)): ore = id
	if ore < 0: return
	check(await take(ore), "a lump in the hands"); check(await walk([MillGround.DRIFT[2], MillGround.DRIFT[1], MillGround.DRIFT[0], Vector3(33.0, 0, 28.6), Vector3(27.0, 0, 20.4), Vector3(23.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(15.0, 0, 20.0)]), "and all the way home: " + where()); check(g.carrying == ore, "with it"); _still("home")


## Work the drill or the cutter into whatever is nearest that holds ore.
func _bore_for(seconds: float) -> void:
	var r := g.rock.body; var best := Vector3.INF; var from := g.camera.position
	for k in 400:
		var d := Vector3(cos(k * 2.399) * sqrt(1.0 - pow(k / 200.0 - 1.0, 2.0)), k / 200.0 - 1.0, sin(k * 2.399) * sqrt(1.0 - pow(k / 200.0 - 1.0, 2.0)))
		for s in 60:
			var p := from + d * s * 0.2; if r.depth_at(p - MillGround.MIDDLE) <= 0.0: continue
			if r.ore_at(p + d * 0.4 - MillGround.MIDDLE) in [1, 2] and p.y > 0.4 and p.y < 2.6 and (best == Vector3.INF or from.distance_to(p) < from.distance_to(best)): best = p
			break
	if best == Vector3.INF: print("  no ore in sight"); return
	await steer(best, 1.7); await face(best); key(KEY_Q, true); await idle(seconds); key(KEY_Q, false); await frames(4)


## The climber goes out by the ship's own throat, up a ring and along it, and up the hull.
func _over() -> void:
	await small(Vector3(13.2, 0.05, 44.0)); g.yaw = -PI / 2; g.pitch = 0.0; await idle(0.4); check(await ahead(func() -> bool: return g.body.position.y > 1.3, 6.0), "up the front of the ring: " + where()); _still("up")
	g.pitch = 0.0
	for p: Vector3 in [Vector3(16.2, 1.4, 44.0), Vector3(17.6, -0.6, 44.0), Vector3(19.2, 0.6, 44.0), Vector3(20.6, 3.4, 44.0)]: await ahead_to(p, func() -> bool: return g.body.position.x > p.x - 0.3, 6.0); print("   ", where())
	check(await ahead_to(Vector3(24.0, 1.2, 44.0), func() -> bool: return g.body.position.x > 21.95, 6.0), "through the mouth: " + where()); await idle(0.3); _still("gap")
	await put(Vector3(24.4, 0.3, 12.0)); await idle(1.0); g.yaw = PI / 2; check(await ahead(func() -> bool: return g.body.position.y > 6.0, 12.0), "up the outside of the ship: " + where()); check(g.climb.frame.y.x > 0.6, "standing out from it"); await idle(0.4); _still("hull")
	await small(Vector3(13.2, 0.05, 44.0)); g._be("walker"); g.yaw = -PI / 2; key(KEY_W, true); for k in 5: await idle(0.5); await tap(KEY_SPACE)
	key(KEY_W, false); check(g.body.position.x < 17.6, "a walker does not get up into it: " + where())


## A mill that turns, and nothing yet to put in it. H-4 is up, so that nothing else is wanted.
func _running() -> void:
	var s := g.sim; for f: String in ["balcony", "ground", "hall", "hauler"]: s.flags[f] = true
	give("burner", "Canister"); give("burner", "Canister"); s.lever("burner"); give("coolant", "Wheel"); give("drive", "PartRelay"); join("burner", "coolant"); join("burner", "drive"); s.valves = [4, 2, 0]; s.lever("coolant")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0); g.view.cut_away("car1", k)
	for k in 90: s.step(0.1)
	check(s.lever("drive") == "", "the mill: %s" % [s.faults()]); for k in 200: s.step(0.1)
	check(s.bus() and s.aim()[0] == "Let the ship eat", "it turns, and is hungry: " + s.aim()[0])


## Everything by hand: wire the lance and the intake to the bus, throw both, and see metal come of it. Then look through the lance.
func _eat() -> void:
	_running(); var s := g.sim
	for id: String in ["lance", "intake"]:
		var coil := s.add("CableCoil", Vector3(14.6, 0.3, 52.8)); g._embody(coil); await put(Vector3(15.0, 0.05, 54.1)); check(await take(coil), "a coil"); await face(MillMap.port("post5", s.free_port("post5")).origin); check(g.look.get("machine", "") == "post5", "the post: %s" % [g.look]); await tap(KEY_E)
		await steer(MillMap.place(id, Vector3(0.1, 0, 1.4)), 0.35); await face(MillMap.port(id, 0).origin); await tap(KEY_E); check(s.live(id), "%s has power" % id)
		check(await machine(id, Vector3(0.1, 1.2, 0.25), Vector3(0.1, 0, 1.5)), "its panel"); await tap(KEY_E); check(s.on[id], "%s is on" % id)
	_still("wired"); check(await until(func() -> bool: return not s.intake.hung.is_empty(), 6.0), "it cuts"); check(await until(func() -> bool: return s.intake.hopper[1] > 0.05, 12.0), "and ore comes in"); await put(Vector3(6.6, 0.05, 44.6)); await face(Vector3(15.0, 4.5, 44.0)); _still("eats")
	var had: int = s.store.metal; check(await until(func() -> bool: return s.store.metal > had, 25.0), "and is metal: %d" % s.store.metal); check(s.flags.has("fed") and s.aim()[0] != "Let the ship eat", "it has eaten")
	# Turn it on something else.
	await put(Vector3(13.4, 0.05, 50.6)); check(await machine("sight", Vector3(0, 1.33, 0.1), Vector3(0, 0, 1.0)), "the sight"); await tap(KEY_E); check(g.sighting and g.camera.position.x > 24.0, "looking through the lance"); await idle(0.4); check(g.hud.sight.has("far"), "it says what is there: %s" % g.hud.sight); _still("sight")
	var was := s.intake.laid; var stood := g.body.position; key(KEY_D, true); await idle(1.0); key(KEY_D, false); check(s.intake.laid.x > was.x + 0.1, "it turns right"); check(-g.camera.basis.z.z > 0.3, "and the eye with it"); key(KEY_W, true); await idle(1.0); key(KEY_W, false); check(s.intake.laid.y > was.y + 0.1, "and up"); await idle(1.0); check(g.body.position.distance_to(stood) < 0.05, "while the feet stay put")
	s.intake.turn(MillIntake.aim_of(MillGround.FROST) - s.intake.laid); await idle(2.4); check(await until(func() -> bool: return g.hud.sight.ore[3] > 0.2, 4.0), "ice up there: %s" % [g.hud.sight.ore]); _still("ice"); check(await until(func() -> bool: return s.intake.hopper[3] > 0.05, 14.0), "and it comes in too")
	await click(); check(not s.on.lance, "a click stops it"); await click(); check(s.on.lance, "and starts it"); await tap(KEY_E); check(not g.sighting and g.camera.position.distance_to(g.body.position) < 2.0 and g.arms.visible, "back in your own head")
	g.save(); var t := MillSim.new_game(); check(t.restore(JSON.parse_string(JSON.stringify(s.save()))) and t.intake.laid.is_equal_approx(s.intake.laid), "it is kept: %d kB of digging" % (t.rock.length() / 1024))


## Stone welded in the ship's throat, cleared by each body its own way; and what is let go of between the rings.
func _jam() -> void:
	_running(); var s := g.sim; join("post5", "lance"); join("post5", "intake"); s.lever("intake"); s.lever("lance"); await idle(1.5); s.intake.grit = MillIntake.GRIT * 0.99
	check(await until(func() -> bool: return s.intake.jams(s) == 1, 12.0), "one is caught"); await frames(5); var n := s.in_place("grate:0"); check(g.things.has(n) and g.things[n].position.distance_to(MillIntake.slot(0)) < 0.3 and g.things[n].freeze, "and lies there"); var slow := s.intake.pull(s); check(slow < 0.9, "it goes slower: %.2f" % slow); s.lever("lance"); await put(Vector3(13.2, 0.05, 44.2)); await face(g.things[n].position + Vector3(0, 0.12, 0)); _still("stuck")
	check(g.look.get("item", -1) == n, "within reach: %s" % [g.look]); await tap(KEY_E); check(g.carrying == n and s.intake.jams(s) == 0, "pulled out by hand"); check(s.intake.pull(s) > slow, "and it runs free"); g.yaw = 0.0; await idle(0.6); await click(); await idle(1.0); check(s.items[n].where == "world" and g.things[n].position.y < 1.0, "and thrown down"); g.things[n].position = Vector3(6.0, 0.6, 40.0)
	s.lever("lance"); await idle(1.5); s.intake.grit = MillIntake.GRIT * 0.99; check(await until(func() -> bool: return s.intake.jams(s) == 1, 12.0), "another"); n = s.in_place("grate:0"); await small(Vector3(13.2, 0.05, 44.0)); g.yaw = -PI / 2; await ahead(func() -> bool: return g.body.position.x > 14.35 and g.climb.frame.y.y > 0.7, 6.0); await idle(0.4); await aim_at(g.things[n].position + Vector3(0, 0.12, 0)); check(g.look.get("item", -1) == n, "the climber sees it too: %s from %s, eye %s, it is at %s" % [g.look, where(), g.camera.position, g.things[n].position]); _still("small"); key(KEY_Q, true)
	check(await until(func() -> bool: return s.items[n].where == "gone", 5.0), "and burns it up where it lies"); key(KEY_Q, false); check(s.intake.jams(s) == 0, "clear"); _still("clear")
	g._be("walker"); s.shape = "walker"; await put(Vector3(13.2, 0.05, 43.4)); var ore := s.add("OreCopper", Vector3(13.2, 0.6, 45.0)); g._embody(ore); await idle(0.6); var had := s.intake.hopper[2]; check(await take(ore), "copper in hand"); await face(Vector3(14.6, 3.6, 44.0)); await tap(KEY_SPACE); check(await until(func() -> bool: return s.items[ore].where == "gone", 6.0), "let go of between the rings, it is taken: %s" % [s.items[ore]]); check(s.intake.hopper[2] > had, "into the hopper")


## Ore in the grinder and ice in the burner: the reason to go.
func _feed() -> void:
	give("burner", "Canister"); g.sim.items[g.sim.fuel_in(0)].fuel = 0.1; g.sim.lever("burner"); join("burner", "grinder"); g.sim.lever("grinder"); var ice := g.sim.add("OreIce", Vector3(-3.4, 0.5, 20.6)); var ore := g.sim.add("OreIron", Vector3(-12.6, 0.6, 28.0)); g._embody(ice); g._embody(ore); await put(Vector3(-4.4, 0.05, 21.6)); await idle(0.8)
	check(await take(ice), "ice in hand"); check(await machine("burner", Vector3(-0.4, 0.9, 0.3), Vector3(-0.3, 0, 2.0)), "to the burner"); await tap(KEY_E); check(g.sim.items[ice].where == "gone" and g.sim.items[g.sim.fuel_in(0)].fuel > 0.5, "it melts into the canister: %.2f" % g.sim.items[g.sim.fuel_in(0)].fuel)
	var had: int = g.sim.store.metal; await put(Vector3(-10.8, 0.05, 28.0)); check(await take(ore), "ore in hand"); await steer(Vector3(-13.0, 0, 28.0), 0.5); await face(MillMap.place("grinder", Vector3(0, 1.4, 1.0))); await tap(KEY_SPACE); check(await until(func() -> bool: return g.sim.items[ore].where == "gone", 14.0), "the ship eats it"); check(g.sim.store.metal >= had + 4, "and is richer: %d" % g.sim.store.metal)


## Past where the ship can hear, you are back where you last stood. What is cut free falls.
func _lost() -> void:
	await put(Vector3(27.0, 0.3, 20.4)); await idle(1.0); var here := g.body.position; g.body.position = Vector3(30, -40, 20); await idle(0.4); check(g.body.position.distance_to(here) < 1.5, "back on firm ground: " + where()); check(g._shaping > 0.0, "after a blink"); await idle(2.5)
	g.sim.worn.assign(["PartDrill"]); g._dress(); var r := g.rock; var k := 0
	# Leave a lump in the air by cutting a shell round it.
	var middle := MillGround.MIDDLE; var spot := Vector3(41.5, 3.0, 22.0); check(r.body.depth_at(spot - middle) > 1.0, "solid there"); while k < 220: var d := Vector3(cos(k * 2.399) * sqrt(1.0 - pow(k / 110.0 - 1.0, 2.0)), k / 110.0 - 1.0, sin(k * 2.399) * sqrt(1.0 - pow(k / 110.0 - 1.0, 2.0))); r.body.carve(spot + d * 2.2 - middle, 0.7); k += 1
	r._again(); var g0 := r.body.loose_near(spot - middle, 4.5); check(g0.size() == 1, "a lump cut free: %d" % g0.size()); if g0.size() > 0: r._fall(g0[0])
	check(r._fell.size() == 1, "it falls as a thing"); if r._fell.is_empty(): return
	var b: RigidBody3D = r._fell[0][0]; var y := b.position.y; await idle(2.0); check(b.position.y < y - 0.4, "down: %.2f" % (y - b.position.y)); check(await until(func() -> bool: return r._fell.is_empty(), 9.0), "and crumbles"); check(r.body.loose_near(spot - middle, 4.5).is_empty(), "leaving nothing hanging")
