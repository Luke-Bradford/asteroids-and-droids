extends "res://tests/rescue_play.gd"
## Plays the rock side with real keys: each way out of the ship, what lies there, and the ship feeding itself from the rocks.
## AAD_SANDBOX=1 PART=port|over|eat|away|jam|feed|lean|lost godot --path game -s tests/rock_play.gd


## The way the crew went: power the port, walk out along the hull, find the sounder, and come home with ore.
func _port() -> void:
	give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "coolant"); join("coolant", "port"); await put(Vector3(12.0, 0.05, 23.6))
	check(await machine("port", Vector3(0.1, 1.2, 0.25), Vector3(0.1, 0, 1.6)), "its panel"); await tap(KEY_E); check(g.sim.on.port, "it is asked"); check(await until(func() -> bool: return g.sim.port >= 1.0, 16.0), "and rolls back"); _still("port")
	check(await walk([Vector3(15.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(23.6, 0, 20.0)]), "through it on foot: " + where()); check(g.rock.outside(g.body.position) and g.sim.flags.has("rock"), "and outside"); check(g.rock._claim != null, "with somebody's light on the rock"); _still("out")
	await idle(0.3); check(g.body.is_on_floor(), "on its feet: " + where())
	var s := near_item("PartSounder"); check(s >= 0, "something further along"); check(await steer(g.things[s].position, 1.3), "to it: " + where()); await face(g.things[s].position); check(g.look.get("item", -1) == s, "seen"); await tap(KEY_E); check(g.sim.wears("PartSounder"), "and worn"); await idle(0.3)
	check(await walk([Vector3(23.4, 0, 36.0), Vector3(23.4, 0, 41.0)]), "past the hatch and on, to the throat: " + where()); _still("throat")
	var ore := near_item("OreIron"); check(ore >= 0 and await steer(g.things[ore].position, 1.3), "a lump somebody dropped"); check(await take(ore), "in the hands")
	check(await walk([Vector3(23.4, 0, 36.0), Vector3(23.4, 0, 28.0), Vector3(23.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(15.0, 0, 20.0)]), "and all the way home: " + where()); check(g.carrying == ore, "with it"); _still("home")


## The climber goes out by the ship's own throat, up a ring and along it, and up the hull.
func _over() -> void:
	await small(Vector3(13.2, 0.05, 44.0)); g.yaw = -PI / 2; g.pitch = 0.0; await idle(0.4); check(await ahead(func() -> bool: return g.body.position.y > 1.3, 6.0), "up the front of the ring: " + where()); _still("up")
	g.pitch = 0.0
	for p: Vector3 in [Vector3(16.2, 1.4, 44.0), Vector3(17.6, -0.6, 44.0), Vector3(19.2, 0.6, 44.0), Vector3(20.6, 3.4, 44.0)]: await ahead_to(p, func() -> bool: return g.body.position.x > p.x - 0.3, 6.0); print("   ", where())
	check(await ahead_to(Vector3(24.0, 1.2, 44.0), func() -> bool: return g.body.position.x > 21.95, 6.0), "through the mouth: " + where()); await idle(0.3); _still("gap")
	await put(Vector3(24.4, 0.3, 12.0)); await idle(1.0); g.yaw = PI / 2; check(await ahead(func() -> bool: return g.body.position.y > 6.0, 12.0), "up the outside of the ship: " + where()); check(g.climb.frame.y.x > 0.6, "standing out from it"); await idle(0.4); _still("hull")
	# A walker may hop over the ring that stands in the hall, and then it is at the foot of the one in the wall: there is no way out by there but for what climbs.
	for z: float in [43.0, 44.0, 45.0]:
		await small(Vector3(13.2, 0.05, z)); g._be("walker"); g.yaw = -PI / 2; key(KEY_W, true); var far := 0.0
		for k in 9: await idle(0.5); await tap(KEY_SPACE); far = maxf(far, g.body.position.x)
		key(KEY_W, false); check(far < 20.0, "a walker does not get out by it: %.1f, %s" % [far, where()])


## Everything by hand: wire the lance and the intake to the bus, throw both, and see metal come of it. Then look through the lance.
func _eat() -> void:
	_running(); var s := g.sim
	for id: String in ["lance", "intake"]:
		var coil := s.add("CableCoil", Vector3(14.6, 0.3, 52.8)); g._embody(coil); await put(Vector3(15.0, 0.05, 54.1)); check(await take(coil), "a coil"); await face(MillMap.port("post5", s.free_port("post5")).origin); check(g.look.get("machine", "") == "post5", "the post: %s" % [g.look]); await tap(KEY_E)
		await steer(MillMap.place(id, Vector3(0.1, 0, 1.4)), 0.35); await face(MillMap.port(id, 0).origin); await tap(KEY_E); check(s.live(id), "%s has power" % id)
		check(await machine(id, Vector3(0.1, 1.2, 0.25), Vector3(0.1, 0, 1.5)), "its panel"); await tap(KEY_E); check(s.on[id], "%s is on" % id)
	_still("wired"); check(await until(func() -> bool: return not s.intake.hung.is_empty(), 6.0), "it cuts"); check(await until(func() -> bool: return s.intake.hopper[1] > 0.05, 12.0), "and ore comes in"); await put(Vector3(6.6, 0.05, 44.6)); await face(Vector3(15.0, 4.5, 44.0)); _still("eats")
	var had: int = s.store.metal; var ends := g.view.cold_ends; var fell: int = ends[0].dropped[0]; check(await until(func() -> bool: return s.store.metal > had, 25.0), "and is metal: %d" % s.store.metal); await frames(2); check(ends[0].dropped[0] - fell == s.store.metal - had, "a bar for each: %d" % (ends[0].dropped[0] - fell)); check(ends[1].dropped == [0, 0] and ends[2].dropped == [0, 0], "and none from the others"); check(s.flags.has("fed") and s.aim()[0] != "Let the ship eat", "it has eaten")
	# Turn it on something else.
	await put(Vector3(13.4, 0.05, 50.6)); check(await machine("sight", Vector3(0, 1.33, 0.1), Vector3(0, 0, 1.0)), "the sight"); await tap(KEY_E); check(g.sighting and g.camera.position.x > 24.0, "looking through the lance"); await idle(0.4); check(g.hud.sight.has("far"), "it says what is there: %s" % g.hud.sight); _still("sight")
	var was := s.intake.laid; var stood := g.body.position; var eye := -g.camera.basis.z; key(KEY_D, true); await idle(1.0); key(KEY_D, false); check(s.intake.laid.x > was.x + 0.1, "it turns right"); check(-g.camera.basis.z.z > eye.z + 0.08, "and the eye with it: %.2f, was %.2f" % [-g.camera.basis.z.z, eye.z]); key(KEY_W, true); await idle(1.0); key(KEY_W, false); check(s.intake.laid.y > was.y + 0.1, "and up"); await idle(1.0); check(g.body.position.distance_to(stood) < 0.05, "while the feet stay put")
	await _lay_on(3); check(await until(func() -> bool: return g.hud.sight.get("ore", [0, 0, 0, 0])[3] > 0.2, 4.0), "ice up there: %s" % g.hud.sight); _still("ice"); check(await until(func() -> bool: return s.intake.hopper[3] > 0.02, 24.0), "and it comes in too")
	await click(); check(not s.on.lance, "a click stops it"); await click(); check(s.on.lance, "and starts it"); await tap(KEY_E); check(not g.sighting and g.camera.position.distance_to(g.body.position) < 2.0 and g.arms.visible, "back in your own head")
	g.save(); var t := MillSim.new_game(); check(t.restore(JSON.parse_string(JSON.stringify(s.save()))) and t.intake.laid.is_equal_approx(s.intake.laid), "it is kept: %d kB of digging" % ((t.rocks[0] as String).length() / 1024))


## Sweep the rock from the sight, as anybody would, for the thickest of one kind, and leave the lance on that.
func _lay_on(kind: int) -> void:
	var it := g.sim.intake; var middle := MillIntake.aim_of(g.sim.belt.middle(g.sim.belt.here)); var best := 0.0; var at := middle
	for k in 400: var a := middle + Vector2(cos(k * 2.399), sin(k * 2.399)) * sqrt(k / 400.0) * 0.26; var d := g.rock.assay(it.way(a - it.laid)); if d.has("ore") and d.ore[kind] > best: best = d.ore[kind]; at = a
	it.turn(at - it.laid); await idle(2.6)


## Leave one rock for another: point the sight at it, say so, ride there, and cut that.
func _away() -> void:
	_running(); var s := g.sim; join("post5", "lance"); join("post5", "intake"); s.lever("intake"); s.lever("lance"); check(await until(func() -> bool: return not s.intake.hung.is_empty(), 6.0), "it cuts"); await idle(3.0)
	await put(Vector3(13.4, 0.05, 50.6)); check(await machine("sight", Vector3(0, 1.33, 0.1), Vector3(0, 0, 1.0)), "the sight"); await tap(KEY_E); s.intake.turn(MillIntake.aim_of(s.belt.middle(1)) - s.intake.laid); await idle(3.2); check(g.hud.sight.get("rock", -1) == 1, "another rock, a long way off: %s" % g.hud.sight); _still("other")
	await tap(KEY_SPACE); check(s.belt.going() and s.belt.bound == 1, "the ship sets out"); check(not s.intake.cutting(s), "and does not cut on the way"); await idle(8.0); _still("under-way"); await tap(KEY_E); var stood := g.body.position; check(not g.sighting, "nobody has to watch")
	g.sim.port = 1.0; await put(Vector3(24.2, 0.05, 26.0)); g.yaw = -PI / 2 - 0.9; g.pitch = 0.1; await idle(1.0); _still("from-deck"); check(await until(func() -> bool: return not s.belt.going(), s.belt.long() + 6.0), "and comes to rest by it"); await frames(5); check(s.flags.has("moved") and s.belt.here == 1 and g.rock.body.radius == MillBelt.ROCKS[1].size, "the ship knows which it is at: %d, %.1f across" % [s.belt.here, g.rock.body.radius])
	check(s.rocks.has(0) and not s.rocks[0].is_empty(), "what was cut from the first is remembered"); await put(stood); check(await until(func() -> bool: return s.intake.cutting(s) and not s.intake.hung.is_empty(), 12.0), "and it cuts here, unasked: %s" % [s.intake.laid]); await until(func() -> bool: return s.intake.hopper[1] + s.intake.hopper[2] > 0.2, 12.0); await put(Vector3(24.4, 0.05, 41.5)); await face(Vector3(80.0, 9.0, 44.0)); await idle(1.0); _still("there")


## Stone welded in the ship's throat, cleared by each body its own way; and what is let go of between the rings.
func _jam() -> void:
	_running(); var s := g.sim; join("post5", "lance"); join("post5", "intake"); s.lever("intake"); s.lever("lance"); await idle(1.5); s.intake.grit = MillIntake.GRIT * 0.99
	check(await until(func() -> bool: return s.intake.jams(s) == 1, 12.0), "one is caught"); await frames(5); var n := s.in_place("grate:0"); check(g.things.has(n) and g.things[n].position.distance_to(MillIntake.slot(0)) < 0.3 and g.things[n].freeze, "and lies there"); var slow := s.intake.pull(s); check(slow < 0.9, "it goes slower: %.2f" % slow); s.lever("lance"); await put(Vector3(13.2, 0.05, 44.2)); await face(g.things[n].position + Vector3(0, 0.12, 0)); _still("stuck")
	check(g.look.get("item", -1) == n, "within reach: %s" % [g.look]); await tap(KEY_E); check(g.carrying == n and s.intake.jams(s) == 0, "pulled out by hand"); check(s.intake.pull(s) > slow, "and it runs free"); g.yaw = 0.0; await idle(0.6); await click(); await idle(1.0); check(s.items[n].where == "world" and g.things[n].position.y < 1.0, "and thrown down"); g.things[n].position = Vector3(6.0, 0.6, 40.0)
	s.lever("lance"); await idle(1.5); s.intake.grit = MillIntake.GRIT * 0.99; check(await until(func() -> bool: return s.intake.jams(s) == 1, 12.0), "another"); n = s.in_place("grate:0"); await small(Vector3(13.2, 0.05, 44.0)); g.yaw = -PI / 2; await ahead(func() -> bool: return g.body.position.x > 14.35 and g.climb.frame.y.y > 0.7, 6.0); await idle(0.4); await aim_at(g.things[n].position + Vector3(0, 0.12, 0)); check(g.look.get("item", -1) == n, "the climber sees it too: %s from %s, eye %s, it is at %s" % [g.look, where(), g.camera.position, g.things[n].position]); _still("small"); key(KEY_Q, true)
	check(await until(func() -> bool: return s.items[n].where == "gone", 5.0), "and burns it up where it lies"); key(KEY_Q, false); check(s.intake.jams(s) == 0, "clear"); _still("clear")
	g._be("walker"); s.shape = "walker"; await put(Vector3(13.2, 0.05, 43.4)); var ore := s.add("OreCopper", Vector3(13.2, 0.6, 45.0)); g._embody(ore); await idle(0.6); var had := s.intake.hopper[2]; check(await take(ore), "copper in hand"); await face(Vector3(14.6, 3.6, 44.0)); await tap(KEY_SPACE); check(await until(func() -> bool: return s.items[ore].where == "gone", 6.0), "let go of between the rings, it is taken: %s" % [s.items[ore]]); check(s.intake.hopper[2] > had, "into the hopper")


## Ore in the grinder and ice in the pilot: the reason to go.
# The ore lies clear of the plates: on them, the ship has it before a slow machine gets there.
func _feed() -> void:
	give("pilot", "Canister"); g.sim.items[g.sim.fuel_in(0)].fuel = 0.1; g.sim.lever("pilot"); join("pilot", "grinder"); g.sim.lever("grinder"); var ice := g.sim.add("OreIce", Vector3(-3.4, 0.5, 20.6)); var ore := g.sim.add("OreIron", Vector3(-10.9, 0.6, 29.3)); g._embody(ice); g._embody(ore); await put(Vector3(-4.4, 0.05, 21.6)); await idle(0.8)
	check(await take(ice), "ice in hand"); check(await machine("pilot", Vector3(0.70, 1.15, -0.45), Vector3(0.7, 0, 1.0)), "to the pilot"); await tap(KEY_E); check(g.sim.items[ice].where == "gone" and g.sim.items[g.sim.fuel_in(0)].fuel > 0.5, "it melts into the canister: %.2f" % g.sim.items[g.sim.fuel_in(0)].fuel)
	var had: int = g.sim.store.metal; await put(Vector3(-10.8, 0.05, 28.0)); check(await take(ore), "ore in hand"); await steer(Vector3(-13.0, 0, 28.0), 0.5); await face(MillMap.place("grinder", Vector3(0, 1.4, 1.0))); await tap(KEY_SPACE); check(await until(func() -> bool: return g.sim.items[ore].where == "gone", 14.0), "the ship eats it"); check(g.sim.store.metal >= had + 4, "and is richer: %d" % g.sim.store.metal)


## Whatever lands on the plates before the mouth slides in: thrown hard, or lying half off them. Without power it stays where it is.
func _lean() -> void:
	give("pilot", "Canister"); give("pilot", "Canister"); g.sim.lever("pilot"); var ids: Array[int] = []; var b := g.view.bays[0]
	for r: Array in [["JunkCoil", 27.2, 3.0], ["JunkMotor", 26.7, 3.0], ["JunkCase", 26.75, 0.0], ["JunkCase", 29.3, 0.0], ["JunkFan", 28.0, -2.0], ["JunkDrum", 28.1, 0.0]]: var n := g.sim.add(r[0], Vector3([-15.6, -14.9, -14.2, -13.5, -13.0, -12.4][ids.size()], 0.9, r[1])); g._embody(n); g.things[n].linear_velocity = Vector3(0, 0.5, r[2]); ids.append(n); await idle(0.4)
	await idle(1.5); var lay := ids.map(func(n: int) -> Vector3: return g.things[n].position); await idle(1.0); check(b.waiting.size() == 6, "all six lie there: %d" % b.waiting.size()); check(range(6).all(func(k: int) -> bool: return g.things[ids[k]].position.distance_to(lay[k]) < 0.05), "and stay where they are"); check(b.tipped.max() == 0.0, "the plates are level")
	join("pilot", "grinder"); g.sim.lever("grinder"); check(g.sim.working("grinder"), "with power"); await put(Vector3(-12.4, 0.05, 27.2)); g.yaw = PI / 2; var at := g.body.position; var felt := 0.0; for k in 14: await idle(0.1); felt = maxf(felt, g._tip.length())
	check(b.tipped.max() > 0.9, "down tips"); check(felt > 0.3 and g.body.position.x < at.x - 0.05, "and is felt underfoot: %.2f, drifted %.2f" % [felt, at.x - g.body.position.x]); _still("tips"); await put(Vector3(-9.0, 0.05, 31.0)); await face(Vector3(-16.0, 1.0, 27.6))
	check(await until(func() -> bool: return ids.all(func(n: int) -> bool: return g.sim.items[n].where == "gone"), 45.0), "and every one goes in: %s left" % [b.waiting]); await idle(1.0); check(b.tipped.max() == 0.0, "then they are level again")


## Past where the ship can hear, you are back where you last stood; and what goes over the edge is found by the port.
func _lost() -> void:
	await put(Vector3(24.2, 0.3, 28.4)); await idle(1.0); var here := g.body.position; g.body.position = Vector3(40, -30, 20); await idle(0.4); check(g.floats.jets.brought == MillJets.LINE, "the ship comes for it"); check(await until(func() -> bool: return g.body.position.distance_to(here) < 1.5, 30.0), "and brings it back: " + where()); await idle(1.0)
	key(KEY_D, true); await idle(3.0); key(KEY_D, false); await idle(4.0); check(g.body.position.y > -1.0 and g.body.position.x < 29.0, "walked off the edge or stopped by it, still here: " + where())
	var c := near_item("Canister"); g.things[c].position = Vector3(34.0, -20.0, 30.0); check(await until(func() -> bool: return g.things[c].position.distance_to(Vector3(24.4, 0.5, MillGround.PORT)) < 2.0, 6.0), "a thing gone over the side turns up by the port: %s" % g.things[c].position)


## Aboard somebody else's ship, word that she lies by the next rock can come before she has been put there: the old one is still drawn, and heard off.
func _early() -> void:
	# A lamp whose shadow lets light through would shine through her side: on what is indoors none of them may fall.
	for l: Light3D in g.rock.find_children("*", "Light3D", true, false): if l.shadow_enabled and l.shadow_opacity < 0.9: check(l.light_cull_mask & 1 == 0, "a thin shadow stays out of doors: %s" % l.position)
	var b := g.sim.belt; var was := b.here; var next := (was + 1) % MillBelt.ROCKS.size(); g.rock.follow_to(next); b.bound = next; b.here = next; b.lay = next
	check(await until(func() -> bool: return g.rock._next < 0, 30.0), "the next is worked out"); await frames(3); check(is_instance_valid(g.rock.ground) and is_instance_valid(g.rock._echo), "what she lay by is still there")
	if is_instance_valid(g.rock.ground): g.rock.arrived(); await frames(3); check(is_instance_valid(g.rock._echo) and g.rock.ground == g.rock._fine[next].node, "and now she lies by the next: %d, not %d, of %s; going %s, next %d" % [next, b.here, g.rock._fine.keys(), b.going(), g.rock._next])
