extends "res://tests/dray_play.gd"
## The line that is carried, by the keys: off the reel, out along the jib, across to the rock, made fast, and home by it. And missed.
## AAD_SANDBOX=1 PART=across|miss|small godot --path game -s tests/reel_play.gd

func how() -> String: var r := g.sim.reel; return "%s going %.1f, on %.1f of %.1f, reel by %d fast %s, near %s, sees %s" % [g.body.position.snapped(Vector3.ONE * 0.1), g.body.velocity.length(), g.floats.on, g.floats.rope.long, r.by, r.fast, g.floats.near, g.look.get("what", "nothing")]


## Off the reel, and out along the jib to its tip.
func _outward() -> void:
	await put(Vector3(25.3, 0.05, 68.0)); await idle(0.3); await face(MillReel.GRIP); check(g.look.get("what", "") == "reel", "the reel is in view: " + how()); check(g.hud.keys == [["LMB", "Take"]], "one word: %s" % [g.hud.keys]); _still("reel")
	await click(); check(g.floats.tied(), "its end is in hand"); check(g.sim.leaves() != "", "and the ship stays")
	await put(Vector3(25.6, 0.05, 67.2)); await face(MillReel.JIB.at(1.3)); check(g.look.get("what", "") == "line" and g.look.rope == MillReel.JIB, "the jib to hold: " + how()); await click(); check(g.floats.on >= 0.0 and g.floats.rope == MillReel.JIB, "held")
	key(KEY_SHIFT, true); check(await go(MillReel.EYE, KEY_W, func() -> bool: return g.floats.on >= MillReel.JIB.last() - 0.05, 8.0), "out to its tip: " + how()); key(KEY_SHIFT, false); await idle(0.4); check(g.floats.loose() and g.floats.on >= 0.0, "where nothing falls, and still held on: " + how()); _still("tip")


## Look at a place, whichever way up one is.
func aim(p: Vector3) -> void:
	for k in 12: var d := (g.climb.frame.inverse() if g.climbing() else Basis.IDENTITY) * (p - g.camera.position); g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4); await frames(3)


## The place on the rock that looks at the jib.
func skin(aside := Vector3.ZERO) -> Vector3: var o := g.rock.ground.position; var from := MillReel.EYE - o; var d := (aside - from).normalized(); return MillReel.EYE + d * g.rock.body.raycast(from, d, 200.0)


func _across() -> void:
	await _outward(); var to := skin(); await face(to); var t := g.sim.time; print("    to go: %.1f m" % MillReel.EYE.distance_to(to)); await tap(KEY_SPACE); await idle(0.4); check(g.floats.on < 0.0 and g.body.velocity.length() > 2.8, "pushed off: " + how())
	await idle(12.0); _still("half"); check(g.body.velocity.length() > 2.8, "nothing slows it: " + how()); check(await until(func() -> bool: return g.floats.near and g.body.velocity.length() < 0.5, 40.0), "caught at the rock: " + how()); print("    %.0f s across" % (g.sim.time - t))
	await face(skin()); key(KEY_W, true); await until(func() -> bool: return g.look.get("what", "") == "rock", 5.0); key(KEY_W, false); await idle(0.5); await face(g.look.get("where", skin())); check(g.look.get("what", "") == "rock", "the rock in front: " + how()); check(["E", "Fasten"] in g.hud.keys, "a word for it: %s" % [g.hud.keys]); _still("rock")
	await tap(KEY_E); check(g.sim.reel.fast and not g.floats.tied(), "made fast: " + how()); check(g.rock.touches(g.sim.reel.end), "to the rock itself"); await idle(1.0); _still("fast")
	# Over the rock by hand, and never off it.
	key(KEY_D, true); await idle(4.0); key(KEY_D, false); await idle(0.6); check(g.floats.near, "over the rock hand over hand, and not off it: " + how()); check(not g.rock.outside(Vector3.ZERO) and g.rock.body.depth_at(g.floats.middle() - g.rock.ground.position) < 0.3, "nor in it")
	check(g.rock.go(1) != "", "the ship will not leave"); check(g.sim.belt.here == g.sim.belt.bound, "and has not")
	# Home by it.
	var l := g.sim.reel.span(Vector3.ZERO); await on_span(l, l.last() - 3.0); key(KEY_SHIFT, true); check(await go(MillReel.EYE, KEY_W, func() -> bool: return g.floats.on >= 0.0 and g.floats.rope == MillReel.JIB, 40.0), "back along it to the jib, and on to that: " + how())
	check(await go(MillReel.AT + Vector3(-3, 1.2, 0), KEY_W, func() -> bool: return g.floats.on < 0.0, 12.0), "to the deck: " + how()); key(KEY_SHIFT, false); await idle(0.8); check(g.body.position.y > -0.2 and g.body.position.y < 0.5 and g.body.position.x < 27.6, "and standing on it: " + how())
	await put(Vector3(25.3, 0.05, 68.0)); await face(MillReel.GRIP); check(g.hud.keys == [["E", "Call in"]], "it can be called in: %s" % [g.hud.keys]); await tap(KEY_E); check(not g.sim.reel.fast, "it lets go"); check(await until(func() -> bool: return g.sim.reel.is_home(), 20.0), "and runs home"); check(g.sim.leaves() == "", "the ship may go"); await idle(0.5); _still("home")


func on_span(l: MillSpan, t: float) -> void: await put(l.at(t) + Vector3(0, -MillGame.EYE if not g.climbing() else 0.0, 0)); g.floats.take(t, l); await frames(20)


## Pushed off at nothing: the line stops it, and is the way back.
func _miss() -> void:
	await _outward(); await face(MillReel.EYE + Vector3(40, 50, 60)); await tap(KEY_SPACE); check(await until(func() -> bool: return g.floats.middle().distance_to(MillReel.EYE) > MillReel.LONG - 0.5, 60.0), "out to the end of it: " + how()); await idle(6.0)
	check(g.floats.tied() and g.floats.middle().distance_to(MillReel.EYE) < MillReel.LONG + 1.0, "held there: %.1f m, " % g.floats.middle().distance_to(MillReel.EYE) + how()); await idle(9.0); check(g.floats.tied(), "and not given up for lost: " + how())
	await face(MillReel.EYE); check(g.look.get("what", "") == "line", "its own line is there to hold: " + how()); _still("missed"); await click(); check(g.floats.on > 100.0, "held: " + how()); key(KEY_SHIFT, true); check(await go(MillReel.EYE, KEY_W, func() -> bool: return g.floats.rope == MillReel.JIB, 45.0), "home hand over hand: " + how()); key(KEY_SHIFT, false); check(g.floats.tied(), "with the end still in hand")
	await tap(KEY_F); check(not g.floats.tied() and g.sim.reel.by == -1, "untied"); check(await until(func() -> bool: return g.sim.reel.is_home(), 6.0), "it goes back")
	# In somebody's hand it is not taken indoors.
	await put(Vector3(25.3, 0.05, 68.0)); await face(MillReel.GRIP); await click(); check(g.floats.tied(), "taken again"); await put(Vector3(17.0, 0.05, 20.0)); await idle(0.3); check(not g.floats.tied(), "but not into the ship")


## The same for six feet.
func _small() -> void:
	await small(Vector3(25.3, 0.1, 68.0)); await idle(0.6); await face(MillReel.GRIP); print("    ", how()); await click(); check(g.floats.tied(), "a climber takes it: " + how()); await on_span(MillReel.JIB, MillReel.JIB.last() - 0.3); await idle(0.6); await aim(skin()); await tap(KEY_SPACE); await idle(0.5); check(g.floats.on < 0.0 and g.body.velocity.length() > 2.0, "off: " + how())
	check(await until(func() -> bool: return g.climb.grips, 60.0), "and has hold of the rock: " + how()); await idle(1.0); _still("small"); var p := g.body.position; key(KEY_W, true); await idle(2.0); key(KEY_W, false); check(g.body.position.distance_to(p) > 1.0 and g.climb.grips, "it walks about on it: " + how())
	await aim(g.body.position - g.climb.frame.y * 0.3 + g.climb.frame.z * -0.9); await idle(0.2); print("    ", how()); if g.look.get("what", "") == "rock": await tap(KEY_E); check(g.sim.reel.fast, "and makes it fast: " + how())
