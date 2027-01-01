extends "res://tests/reel_play.gd"
## Outside, by the keys, where nothing falls: feet that hold, a jump that goes on going, gas to steer with, and the ship coming for you.
## AAD_SANDBOX=1 PART=deck|gas|line|beam|six godot --path game -s tests/out_play.gd

func is_so() -> String: return "%s, gas %.1f, brought %d, feet %s" % [how(), g.floats.jets.gas, g.floats.jets.brought, g.floats.footed]
func walks() -> bool: return g.floats.footed and g.body.is_on_floor()
func leap(at: Vector3) -> void: await face(at); await tap(KEY_SPACE); await idle(0.3)


## On the deck feet hold. Off it, nothing brings you down.
func _deck() -> void:
	g.sim.port = 1.0; await put(Vector3(24.0, 0.05, 40.0)); await idle(0.6); check(walks(), "feet hold to the deck: " + is_so()); check(await walk([Vector3(24.0, 0, 50.0)]), "and it can be walked: " + is_so()); check(walks(), "still on it")
	check(g.rock.pull(g.body.position) == 0.0, "though nothing falls"); await leap(Vector3(25.5, 9.0, 60.0)); check(not g.floats.footed and g.body.velocity.length() > 2.8, "a jump lets go: " + is_so()); var v := g.body.velocity; await idle(3.0); check(g.body.velocity.distance_to(v) < 0.2 and g.body.position.y > 4.0, "and goes on going: " + is_so()); _still("off")
	# A low one comes down again to feet that take hold.
	await put(Vector3(24.0, 0.05, 40.0)); await idle(0.5); await leap(Vector3(24.0, 1.5, 60.0)); check(await until(walks, 6.0), "a low one lands: " + is_so())
	# In by the port the floor pulls again.
	await put(Vector3(24.0, 0.05, 20.0)); await idle(0.4); check(await walk([Vector3(17.0, 0, 20.0)]), "in at the port: " + is_so()); check(not g.floats.footed and g.body.is_on_floor(), "where things fall")
	# What is let go of out here stays where it is let go of.
	await put(Vector3(24.6, 0.05, 44.0)); var n := g.sim.add("OreIron", Vector3(24.6, 1.4, 45.4)); g._embody(n); var t: MillItem = g.things[n]; await idle(0.2); t.linear_velocity = Vector3.ZERO; await idle(2.0); check(t.position.y > 1.2, "nor does a lump: %s" % t.position)


## Thrown as hard as one can, out where nothing stops it, at the ship and at every place she goes to: it may be lost, but never the ship with it.
func _thrown() -> void:
	for at: Vector3 in [Vector3(24.6, 3.0, 44.0), MillTurn.STILL + Vector3(-5.0, 0, 0), MillKettle.AT + Vector3(-9.0, 1.0, 0), MillParasol.AT + MillParasol.PORCH, MillGate.AT + Vector3(0, 6.0, -12.0)]:
		await put(at); var n := g.sim.add("OreIron", at + Vector3(0, 1.5, 0)); g._embody(n); var t: MillItem = g.things[n]; await idle(0.2); t.linear_velocity = Vector3(1, 2, -1).normalized() * 9.0
		var c := g.sim.add("PartFuse", at + Vector3(0.5, 1.5, 0)); g._embody(c); (g.things[c] as MillItem).position = at + Vector3(1500, 0, 0)
		await idle(15.0); print("  after 15 s: %.1f m off, going %.1f m/s" % [(g.things[n] as Node3D).position.distance_to(at), (g.things[n] as RigidBody3D).linear_velocity.length()] if g.things.has(n) else "  gone"); g.keep(); check(MillSim.new().restore(JSON.parse_string(JSON.stringify(g.sim.save()))), "thrown from %s it is at %s, and the ship can be put away" % [at, (g.things[n] as Node3D).position.round() if g.things.has(n) else "no place"])
		check(MillTurn.somewhere(g.sim.items[n].at, MillWire.FAR) and MillTurn.somewhere(g.sim.items[c].at, MillWire.FAR), "both are somewhere: %s, %s" % [g.sim.items[n].at, g.sim.items[c].at])
	await _flung()


## However fast, and from whatever cause, nobody is ever told of or put away at no place: the other droid would take the ship's word for nonsense, and go home.
func _flung() -> void:
	for fast: Vector3 in [Vector3(90000, -160000, -20000), Vector3(0, 900, 0)]:
		await put(Vector3(58.0, 20.0, 60.0)); g.body.velocity = fast; var nowhere := 0
		for k in 90: await physics_frame; nowhere += int(not MillTurn.somewhere(g.sim.me.at, MillWire.FAR)); g.keep(); nowhere += int(not MillTurn.somewhere(g.sim.me.at, MillWire.FAR))
		check(nowhere == 0, "flung at %d m/s it is always somewhere (%d times not)" % [fast.length(), nowhere]); check(await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT and not g.rock.lost(g.body.position), 60.0), "and is had back: %s" % is_so())
	# And should the ship be asked in the one moment when somebody or something is nowhere, she tells of the last place she knew.
	await put(Vector3(24.6, 0.05, 44.0)); var n := g.sim.add("OreIron", Vector3(24.6, 1.4, 45.4)); g._embody(n); await idle(0.5); g.keep(); var was: Vector3 = g.sim.items[n].at; var stood: Vector3 = g.sim.me.at
	(g.things[n] as MillItem).position = Vector3(-866, 39, 1588); g.body.position = Vector3(-31, 3.5, 1208); g.hauler.position = Vector3(0, -4000, 0); g.keep()
	check(g.sim.items[n].at == was and (g.sim.me.at as Vector3).distance_to(stood) < 0.1, "it is kept where it was, and so is one's body: %s, %s" % [g.sim.items[n].at, g.sim.me.at])
	check(MillSim.new().restore(JSON.parse_string(JSON.stringify(g.sim.save()))), "and the ship can be put away"); g.body.position = Vector3(-31, 3.5, 1208); g._physics_process(1.0 / 60.0); check(MillTurn.somewhere(g.sim.me.at, MillWire.FAR), "nor is the other told of it"); g.hauler.position = MillMap.H4_AT; await put(Vector3(24.6, 0.05, 44.0))
	# Put somewhere else in the middle of being brought over, and out of it by a hop at that moment: it leaves as fast as the way goes, and no faster.
	await put(MillTurn.STILL + Vector3(-5.0, 0, 0)); g.floats.fetched(); await idle(4.0); check(g.floats.over.on == MillOver.HOME, "on its way home"); var fastest := 0.0
	g.body.position = Vector3(-300, 200, 900); for k in 20: await physics_frame; fastest = maxf(fastest, g.body.velocity.length())
	check(fastest < 200.0, "%.0f m/s at most" % fastest)


## Adrift with gas.
func _gas() -> void:
	await put(Vector3(48.0, 14.0, 60.0)); await idle(0.4); check(g.floats.loose() and not g.floats.near, "adrift: " + is_so()); check(["W", "Gas 100%"] in g.hud.keys, "said in one word: %s" % [g.hud.keys]); await face(Vector3(80, 14, 60)); key(KEY_W, true); await idle(0.6); _still("puff"); await idle(1.6); key(KEY_W, false)
	check(g.body.velocity.x > 2.2, "it moves: " + is_so()); var had := g.floats.jets.gas; check(had < 6.0 and had > 3.0, "and is used up by it"); await idle(1.0); check(g.floats.jets.gas == had and g.body.velocity.x > 2.2, "coasting costs nothing"); key(KEY_S, true); await until(func() -> bool: return g.body.velocity.x < 0.1, 4.0); key(KEY_S, false); check(g.body.velocity.length() < 0.6, "and stops: " + is_so())
	await put(Vector3(19.0, 0.05, 20.0)); check(await until(func() -> bool: return g.floats.jets.gas == MillJets.FULL, 12.0), "filled again at the port: " + is_so())


## Too far, with no power to the beam.
func _line() -> void:
	g.sim.port = 1.0; await put(Vector3(24.4, 0.05, 60.0)); await idle(0.5); var from := g.body.position; check(g.sim.intake.pull(g.sim) == 0.0, "the beam is dead"); await put(Vector3(58.0, 20.0, 60.0)); g.body.velocity = Vector3(3.0, 2.0, 1.0); check(await until(func() -> bool: return g.floats.jets.brought == MillJets.LINE, 30.0), "the ship sends a line: " + is_so());
	await idle(1.0); await face(MillReel.EYE); await idle(0.4); _still("line"); await _fetched(from, 60.0)


## Hand over hand along the boat's cable: hands are on its skin and not in it, one each side, and at its end the eye stays out of the boat.
func _grip() -> void:
	g.sim.port = 1.0; var l := MillTender.ROPE
	for way: float in [1.0, -1.0]:
		await put(l.at(20.0) + l.side(20.0) * MillFloat.OFF - Vector3(0, MillGame.EYE, 0)); g.floats.take(20.0, l); await face(l.at(20.0 + 6.0 * way)); await idle(0.6); key(KEY_W, true); await idle(1.0); key(KEY_W, false); await idle(0.3)
		var on := g.floats.hands(); var eye := g.camera.global_transform.affine_inverse(); var deep: Array = on.map(func(p: Vector3) -> float: return p.distance_to(l.at(l.nearest(p))))
		check(deep.all(func(d: float) -> bool: return absf(d - MillDray.SKIN) < 0.01), "going %+d hands are on its skin: %s" % [way, deep]); check((eye * on[0]).x < (eye * on[1]).x - 0.05, "left of right: %.2f, %.2f" % [(eye * on[0]).x, (eye * on[1]).x])
	await put(l.at(l.last() - 4.0) + l.side(l.last()) * MillFloat.OFF - Vector3(0, MillGame.EYE, 0)); g.floats.take(l.last() - 4.0, l); await face(l.at(l.long)); var least := INF; key(KEY_W, true)
	for k in 480:
		await physics_frame; var ask := PhysicsShapeQueryParameters3D.new(); var ball := SphereShape3D.new(); ball.radius = 0.06; ask.shape = ball; ask.transform.origin = g.camera.position; ask.collision_mask = 1
		if not g.camera.get_world_3d().direct_space_state.intersect_shape(ask, 1).is_empty(): least = minf(least, k)
	key(KEY_W, false); check(least == INF, "the eye keeps out of the boat (in it from step %s): %s" % [least, is_so()])


## The same with the beam.
func _beam() -> void:
	g.sim.port = 1.0; _running(); join("post5", "intake"); g.sim.lever("intake"); await idle(0.5); check(g.sim.intake.pull(g.sim) > 0.0, "the beam draws"); await put(Vector3(24.4, 0.05, 60.0)); await idle(0.5); var from := g.body.position; await put(Vector3(60.0, 30.0, 90.0)); g.body.velocity = Vector3(3.0, 2.0, 1.0); check(await until(func() -> bool: return g.floats.jets.brought == MillJets.BEAM, 40.0), "the ship has you: " + is_so()); await idle(2.4); await face(Vector3(24.4, 2.0, 60.0)); await idle(0.4); _still("beam"); await _fetched(from, 40.0)
	# Out of gas, and going nowhere.
	await put(Vector3(40.0, 14.0, 60.0)); g.body.velocity = Vector3.ZERO; g.floats.jets.gas = 0.0; check(await until(func() -> bool: return g.floats.jets.brought != MillJets.NOT, 6.0), "or with no gas left: " + is_so()); await _fetched(from, 40.0)
	# From behind the rock, round it.
	var o := g.rock.ground.position; await put(o + Vector3(g.rock.body.radius * 1.6, 5, 0)); await until(func() -> bool: return g.floats.jets.brought != MillJets.NOT, 6.0); await _fetched(from, 70.0)


func _fetched(to: Vector3, seconds: float) -> void:
	var t := g.sim.time; check(await until(func() -> bool: return g.floats.jets.brought == MillJets.NOT, seconds), "all the way: " + is_so()); await idle(0.8); check(g.body.position.distance_to(to) < 1.6, "to where it last stood: %s, %s" % [to, is_so()]); check(walks() or (g.climbing() and g.climb.grips), "on its feet"); print("    %.0f s home" % (g.sim.time - t))


func _six() -> void:
	await small(Vector3(24.4, 0.3, 60.0)); await idle(0.6); check(g.climb.grips, "six feet hold: " + is_so()); var from := g.body.position; await aim(Vector3(40, 30, 70)); await tap(KEY_SPACE); await idle(0.8); check(not g.climb.grips and g.body.velocity.length() > 2.5, "off, the way it looks: " + is_so()); await idle(2.0); await aim(Vector3(60, 40, 40)); var had := g.floats.jets.gas; key(KEY_W, true); await idle(1.0); key(KEY_W, false); check(g.floats.jets.gas < had, "it has gas too: " + is_so())
	g.floats.jets.gas = 0.0; g.body.velocity = Vector3.ZERO; check(await until(func() -> bool: return g.floats.jets.brought != MillJets.NOT, 6.0), "and is fetched: " + is_so()); await _fetched(from, 60.0)
