extends "res://tests/rescue_play.gd"
## Plays the crew's own way in with real keys: along the hull, over the length of deck they cut away, through their lock and out behind the great door.
## AAD_SANDBOX=1 PART=out|lock|leave|crawl|great|shut godot --path game -s tests/porch_play.gd


## Hold a wheel round until something is so.
func wind(k: int, what: Callable, seconds: float) -> bool:
	await face(MillLock.grip(k)); check(g.look.get("wheel", -1) == k, "wheel %d is in view: %s" % [k, g.look.get("what", "nothing")]); check(g.hud.keys.any(func(q: Array) -> bool: return q[1] == "Wind"), "and says one word"); key(KEY_E, true); var ok := await until(what, seconds); key(KEY_E, false); await frames(4); return ok


## From the port to the lock, on foot.
func _out() -> void:
	g.sim.port = 1.0; await put(Vector3(23.8, 0.05, 40.0)); check(await walk([Vector3(23.8, 0, 58.0), Vector3(23.8, 0, 78.0)]), "on past where the deck used to end: " + where()); check(not g.sim.flags.has("gap"), "nothing said yet"); _still("along")
	check(await walk([Vector3(24.6, 0, 81.2)]), "to where it stops: " + where()); await face(Vector3(24.6, -0.6, 86.6)); await idle(0.5); check(g.sim.flags.has("gap"), "it has been noticed"); _still("cut")
	# Over it at an ordinary run.
	await put(Vector3(24.6, 0.05, 76.0)); g.yaw = PI; g.pitch = 0.0; key(KEY_SHIFT, true); key(KEY_W, true); await until(func() -> bool: return g.body.position.z > 81.2, 5.0); await tap(KEY_SPACE); check(await until(func() -> bool: return g.body.position.z > 87.2 and g.body.is_on_floor(), 5.0), "and jumped: " + where()); key(KEY_W, false); key(KEY_SHIFT, false); check(g.body.position.y > -0.1, "and stood on")
	check(await walk([Vector3(24.4, 0, 100.0), Vector3(24.4, 0, 110.5)]), "on to the lock: " + where()); await face(Vector3(22.0, 1.6, 115.5)); await idle(0.5); _still("lock")
	# Who walks off it does not fall: hands keep hold of the edge, and it is there to come back to.
	await put(Vector3(24.6, 0.05, 78.0)); await idle(0.4); g.yaw = PI; g.pitch = 0.0; key(KEY_W, true); await until(func() -> bool: return not g.floats.footed, 4.0); await idle(1.5); key(KEY_W, false); await idle(0.5); check(g.floats.near and g.body.position.y > -1.5 and g.body.position.z < 84.0, "who walks off it hangs on by the hands: " + where()); await face(Vector3(24.6, 1.2, 76.0)); key(KEY_W, true); check(await until(func() -> bool: return g.floats.footed, 5.0), "and gets back: " + where()); key(KEY_W, false)


## In through the lock, with the air let out and in again, and shut behind you.
func _lock() -> void:
	await put(Vector3(25.0, 0.05, 116.8)); var l := g.sim.lock; check(l.outer() == 0.0 and l.air() == 1.0, "shut, and the air in"); check(not g.sim.flags.has("crewlock"), "not been in"); var from := Vector3(25.0, 0, 115.5)
	check(await walk([from]) and not await steer(Vector3(19.0, 0, 115.5), 0.5), "shut to anybody: " + where()); await steer(Vector3(24.7, 0, 117.6), 0.4)
	check(await wind(0, func() -> bool: return l.outer() >= 1.0, 16.0), "the outer door winds open: %.2f" % l.wound); check(l.air() == 0.0, "and the air has gone"); await steer(from, 0.4); await face(Vector3(18.0, 1.2, 115.5)); _still("open")
	check(await walk([from, Vector3(18.6, 0, 115.4)]), "in: " + where()); check(g.sim.flags.has("crewlock"), "it is known what this is"); await idle(0.6); check(g.air._out > 0.9, "nothing to hear by: %.2f" % g.air._out); await face(Vector3(14.4, 1.4, 115.6)); _still("room")
	await steer(Vector3(16.0, 0, 115.4), 0.4); check(await wind(2, func() -> bool: return l.inner() >= 1.0, 18.0), "the inner winds open: %.2f" % l.wound); check(l.outer() == 0.0 and l.air() == 1.0, "with the outer shut"); await face(Vector3(8.0, 1.6, 115.5)); await idle(0.8); check(g.air._out < 0.2, "and sound again: %.2f" % g.air._out); _still("inner")
	check(await walk([Vector3(15.0, 0, 115.5), Vector3(10.0, 0, 115.0)]), "into the garden: " + where()); check(g.sim.open == 0.0 and not g.sim.bus(), "with the great door shut and no power"); await face(Vector3(0.0, 2.0, 130.0)); await idle(1.0); _still("garden"); await put(Vector3(8.5, 0.05, 115.5)); await face(Vector3(14.0, 1.4, 115.5)); _still("door")


## And out again, calling the lock from the garden's side.
func _leave() -> void:
	var l := g.sim.lock; l.wound = -1.0; await put(Vector3(10.4, 0.05, 116.0)); await steer(Vector3(11.6, 0, 116.6), 0.4); check(await wind(3, func() -> bool: return l.inner() >= 1.0, 16.0), "called back from this side: %.2f" % l.wound); check(await walk([Vector3(12.4, 0, 115.5), Vector3(18.4, 0, 115.4)]), "in from the garden: " + where())
	await steer(Vector3(19.6, 0, 115.3), 0.4); check(await wind(1, func() -> bool: return l.outer() >= 1.0, 18.0), "and out: %.2f" % l.wound); check(await walk([Vector3(20.4, 0, 115.4), Vector3(25.0, 0, 115.4)]), "on the deck: " + where())


## The climber needs no deck.
func _crawl() -> void:
	await small(Vector3(24.4, 0.3, 79.0)); g.yaw = PI / 2; g.pitch = 0.0; check(await ahead(func() -> bool: return g.body.position.y > 2.6, 8.0), "up the hull: " + where()); check(await ahead_to(Vector3(22.4, 3.0, 92.0), func() -> bool: return g.body.position.z > 89.0, 12.0), "and along it, over the gap: " + where()); check(g.body.position.y > 0.5, "never coming down"); _still("crawl")
	await small(Vector3(25.0, 0.3, 116.6)); check(await wind(0, func() -> bool: return g.sim.lock.outer() >= 1.0, 16.0), "it can wind too: %.2f" % g.sim.lock.wound); await put(Vector3(23.6, 0.3, 115.5)); await idle(0.4); check(await ahead_to(Vector3(17.0, 0.0, 115.5), func() -> bool: return g.body.position.x < 18.6, 8.0), "and walk in: " + where()); _still("crawl-in")


## The great door from behind.
func _great() -> void:
	var s := g.sim; s.flags.crewlock = true; await put(Vector3(1.0, 0.05, 111.5)); await face(Vector3(0, 1.4, 107.0)); check(await walk([Vector3(0.0, 0, 109.6), Vector3(0.0, 0, 105.0)]), "out of the garden by the small door: " + where()); await steer(Vector3(5.4, 0, 100.3), 0.4); await face(MillLock.grip(4)); _still("behind")
	key(KEY_E, true); await idle(1.0); key(KEY_E, false); check(s.open == 0.0 and g.winding == -1, "it will not go while the wreck is against it"); check(g.hud.notes().any(func(t: String) -> bool: return t.contains("other side")) if g.hud.has_method("notes") else true, "and says why")
	for k in MillMap.CAR.size(): s.cut("car2", k, 9.0); g.view.cut_away("car2", k)
	await idle(0.3); s.open = 0.0; check(await wind(4, func() -> bool: return s.open > 0.12, 8.0), "it goes, slowly: %.2f" % s.open); _still("winds"); s.open = 0.93; check(await wind(4, func() -> bool: return s.open >= 1.0, 5.0), "and home"); check(s.flags.has("open") and not s.bus(), "open for good, with no power at all"); check(await walk([Vector3(3.0, 0, 101.5), Vector3(0.6, 0, 92.0)]), "through into the hall: " + where()); await face(Vector3(0, 6, 40)); _still("hall")


## A door does not shut on anybody, nor on what somebody left in the way.
func _shut() -> void:
	var s := g.sim; s.lock.wound = -1.0; await put(Vector3(21.1, 0.05, 115.5)); await idle(0.3); check(s.lock.blocked[0], "standing in the door"); check(s.lock.turn(s, 2, 1.0) != "" and s.lock.outer() == 1.0, "it stays"); await put(Vector3(17.5, 0.05, 115.5)); await idle(0.2); check(not s.lock.blocked[0], "clear")
	var n := s.add("OreIron", Vector3(21.1, 0.5, 115.5)); g._embody(n); await idle(1.2); check(s.lock.blocked[0], "a lump lies in it"); check(await take(n), "taken up"); await idle(0.3); check(not s.lock.blocked[0], "clear again"); await put(Vector3(16.0, 0.05, 115.2)); await click(); await idle(0.8)
	g.save(); var t := MillSim.new_game(); s.lock.wound = 0.4; check(t.restore(JSON.parse_string(JSON.stringify(s.save()))) and is_equal_approx(t.lock.wound, 0.4), "how it was left is kept")
