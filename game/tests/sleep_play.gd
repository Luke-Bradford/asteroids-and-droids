extends "res://tests/story_play.gd"
## Lying down, played for real: into the stall, how long, and what the hall is like when the eyes come open.
## AAD_SANDBOX=1 PART=lit|dark|woken|chair godot --path game -s tests/sleep_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART")
	match part:
		"lit": await _lit()
		"dark": await _dark_one()
		"woken": await _woken()
		"chair": await _chairs()
	check(_errors.count == 0, "no script or shader errors"); print("SLEEP PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


## The ship's clock runs away with whoever sleeps, so these seconds are real ones; and on a machine too slow to keep up with it, as many of hers.
func until(what: Callable, seconds: float) -> bool:
	var t := Time.get_ticks_msec(); var hers := g.sim.time; var real := 0.0
	while real < seconds or (g.sim.time - hers < seconds and real < seconds * 10.0):
		if what.call(): return true
		await process_frame; real = (Time.get_ticks_msec() - t) / 1000.0
	return what.call()


## Up to the stall and into it, as anyone would.
func _in(k := 0) -> void:
	await put(MillSleep.STALLS[k] + Vector3(0.3, 0.05, 2.3)); await face(MillSleep.STALLS[k] + Vector3(0, 1.05, 0.2)); check(g.look.get("what", "") == "stall", "the stall is seen: %s" % g.look.get("what", "")); check(g.hud.keys.any(func(h: Array) -> bool: return h[1] == "Rest"), "and can be rested in"); _still("stall"); await tap(KEY_E); await idle(0.4); check(g.dream.lying(), "into it"); check(g.camera.position.distance_to(MillSleep.STALLS[k]) < 1.8, "eyes in the stall"); _still("lying")


## In each of the watch's chairs, by the plant they minded, with the garden growing overhead.
func _chairs() -> void:
	await _late(); var s := g.sim; s.fire.door = 1.0; for k in MillFire.HOOPS: s.fire.out[k] = false; s.fire.cold[k] = 1.0
	s.fire.vent = 1.0; s.fire.air = 0.0; s.fire.cover = 1.0; s.fire.lit = true; s.on.commons = true; s.garden.sown = true; s.garden.wet = MillGarden.NEEDS; join("post4", "commons")
	# What keeps it burning for a season: the cold goes round every hoop.
	s.fitted.lead = true; s.fitted.coldline = true; join("post6", "chill"); s.on.chill = true; await idle(1.0); check(s.working("chill") and s.fire.lit, "the plant burns, and is kept cold")
	for k in range(MillSleep.CHAIRS, MillSleep.STALLS.size()):
		var from := MillSleep.stall(k); await put(from * Vector3(0.1, 0.05, -1.25)); await face(from * Vector3(0, 0.46, 0)); await idle(0.3); check(g.look.get("what", "") == "stall" and g.look.get("stall", -1) == k, "chair %d is seen: %s" % [k, g.look]); _still("chair%d" % k)
		await tap(KEY_E); await idle(0.6); check(g.dream.lying(), "and sat in"); _still("sat%d" % k); if k < MillSleep.STALLS.size() - 1: await tap(KEY_SPACE); await idle(0.5); check(not g.dream.lying() and g.body.is_on_floor(), "and up again"); check(await walk([from * Vector3(0.0, 0.05, -2.0)]), "and away")
	for n in 5: if s.sleep.span != MillSleep.GREEN: await tap(KEY_W)
	check(g.hud.aim[0] == "Until it is green", g.hud.aim[0]); await tap(KEY_E); check(s.sleep.asleep, "asleep"); var t := Time.get_ticks_msec(); while s.sleep.asleep and Time.get_ticks_msec() - t < 90000: await process_frame
	print("  %.0f days in %.1f s: %s" % [s.sleep.gone, (Time.get_ticks_msec() - t) / 1000.0, s.sleep.why]); check(s.garden.ripe() > 0, "it is green"); await idle(1.0); _still("green")


## Three days with the lamps and the lance on.
func _lit() -> void:
	await _late(); var s := g.sim; g.hauler.awake = true; join("post2", "hall"); s.lever("hall"); join("post1", "grinder"); s.lever("grinder"); join("post4", "commons"); if not s.on.commons: s.lever("commons")
	await idle(1.0); check(s.working("hall") and s.working("commons") and s.bus(), "a hall at work"); await _in(); check(s.flags.has("lain"), "it is remembered"); print("  ", g.hud.aim)
	await tap(KEY_W); check(s.sleep.span == 1 and g.hud.aim[0] == "Three days", g.hud.aim[0]); await tap(KEY_W); await tap(KEY_W); check(s.sleep.span == 2, "ten at the most"); await tap(KEY_S); var yaw := g.yaw; key(KEY_D, true); await idle(0.5); key(KEY_D, false); check(g.yaw == yaw and g.dream.lying(), "feet do nothing here")
	var had: Dictionary = s.store.duplicate(); var from := s.time; var was := s.items.values().filter(func(i: Dictionary) -> bool: return i.where == "world" and MillHauler.wants(i.kind, i.at)).size(); await tap(KEY_E); check(s.sleep.asleep, "asleep"); var opened := 0; var shut := false; var worst := 0; var t := Time.get_ticks_msec(); var began := t
	while s.sleep.asleep and Time.get_ticks_msec() - began < 60000:
		await process_frame; var now := Time.get_ticks_msec(); worst = maxi(worst, now - t); t = now
		if g.dream.shut == 1.0: shut = true
		elif g.dream.shut == 0.0 and shut: shut = false; opened += 1; _still("day%d" % opened)
	print("  slept in %.1f s, worst frame %d ms, opened %d times, %s" % [(Time.get_ticks_msec() - began) / 1000.0, worst, opened, s.sleep.why]); check(not s.sleep.asleep and s.sleep.why == "", "it wakes by itself: " + s.sleep.why); check(absf((s.time - from) / 86400.0 - 3.0) < 0.05, "%.2f days" % ((s.time - from) / 86400.0)); check(opened >= 2, "with the hall seen in between"); await idle(1.2); _still("woken"); check(g.hud.title == "THREE DAYS", g.hud.title)
	check(s.sleep.cleared > 0, "H-4 cleared %d of %d" % [s.sleep.cleared, was]); check(s.store.metal > had.metal, "metal %d to %d" % [had.metal, s.store.metal]); print("  throat %d stones, hopper %s, %s" % [s.intake.jams(s), s.intake.hopper, s.store]); _same()
	await idle(3.0); await tap(KEY_SPACE); await idle(0.4); check(not g.dream.lying() and g.body.is_on_floor(), "up again, at %s" % g.body.position); check(await walk([Vector3(-5.0, 8, 4.4)]), "and walking"); await put(Vector3(-0.4, 0.05, 130.4)); await face(g.view.shoot.global_position + Vector3(0, 0.2, 0)); _still("garden")
	s.sleep.grown = 12.0; await idle(0.3); _still("garden-late")


## Every thing has one body, where the rules have it.
func _same() -> void:
	var s := g.sim; check(s.items.keys().all(func(n: int) -> bool: return (s.items[n].where == "gone" or MillPick.rock_of(s.items[n].where) >= 0) != g.things.has(n)), "bodies for all there is, and no more")


## Up yet? And save as the night goes by: the ship does every twenty seconds, and it once put all that had been carried off back again.
var _saved := 0
func _awake() -> bool:
	if g.dream.passing(): g.save(); _saved += 1
	return not g.sim.sleep.asleep


## A night in the dark, after the end of the demo: who comes.
func _dark_one() -> void:
	await _late(); var s := g.sim; s.flags.ended = true; await idle(0.5); check(not s.working("hall"), "dark"); if g.lamp.visible: await tap(KEY_L)
	await _in(1); await tap(KEY_SPACE); await idle(0.3); check(not g.dream.lying(), "up without sleeping"); await _in(0); await tap(KEY_W); await tap(KEY_E); check(await until(func() -> bool: return g.dread.over, 30.0), "somebody stands there"); check(await until(func() -> bool: return g.dream.shut == 0.0, 5.0), "and is seen"); await idle(0.5); _still("watched")
	check(await until(func() -> bool: return not g.dread.over, 8.0), "eyes shut"); check(not g.dread.model.visible, "and it is not there"); check(await until(_awake, 30.0), "awake"); check(_saved > 0, "saved in the middle of it, as the ship does on her own"); check(s.sleep.moved > 0, "%d things moved" % s.sleep.moved); check(g.things.values().filter(func(t: MillItem) -> bool: return t.position.distance_to(MillDread.NEST) < 3.0).size() >= s.sleep.moved, "to where it keeps them"); _same()
	await idle(4.0); await tap(KEY_SPACE); await idle(0.4); await face(g.dream._cup.position); check(g.dream._cup.visible, "a cup at its feet"); _still("cup")
	# And if one gets up while it is there, it runs.
	s.flags.erase("watched"); await _in(0); await tap(KEY_E); check(await until(func() -> bool: return g.dread.over and g.dream.shut == 0.0, 30.0), "there again"); await tap(KEY_SPACE); check(not s.sleep.asleep and not g.dread.over, "up"); await idle(0.7); _still("runs"); check(await until(func() -> bool: return g.dread.act == "", 12.0), "gone")


## On canisters alone the lamps do not last the night.
func _woken() -> void:
	var s := g.sim; s.fitted.hall = true; for f: String in ["balcony", "ground", "hall"]: s.flags[f] = true
	give("pilot", "Canister"); s.lever("pilot"); join("pilot", "hall"); s.lever("hall"); join("pilot", "grinder"); s.lever("grinder"); await idle(1.0); await _in(); await tap(KEY_E); check(await until(func() -> bool: return not s.sleep.asleep, 30.0), "woken"); check(s.sleep.gone < 0.2 and s.sleep.why != "", "early: %.3f, %s" % [s.sleep.gone, s.sleep.why]); check(await until(func() -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return l.text.contains("I woke you")), 6.0), "and told why"); _still("early")
	await idle(3.0); await tap(KEY_E); await idle(1.0); check(s.sleep.asleep, "it can go on sleeping"); await tap(KEY_E); check(not s.sleep.asleep and not g.dream.lying(), "or be got up at once")
