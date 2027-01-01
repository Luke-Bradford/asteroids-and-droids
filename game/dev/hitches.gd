extends "res://tests/mill_play.gd"
## Where the first hours of the game stand still: the longest pictures of each thing that is done or come to for the first time, in milliseconds.
## It has to have a window, or what the card does is not in it; with anything else on the card at the time it tells of that instead.
## AAD_SANDBOX=1 AAD_QUALITY=0|1|2 godot --path game -s dev/hitches.gd

var _worst: Array = []


## Do this, and time every picture for so many seconds from then on.
func moment(called: String, what: Callable, seconds := 4.0) -> void:
	var all: Array[float] = []; var from := Time.get_ticks_usec(); var was := from; what.call()
	while Time.get_ticks_usec() - from < seconds * 1.0e6: await process_frame; all.append((Time.get_ticks_usec() - was) / 1000.0); was = Time.get_ticks_usec()
	var usual := all.duplicate(); usual.sort(); var top: Array[int] = []; for k in mini(4, usual.size()): top.append(int(usual[-1 - k]))
	print("HITCH %-28s longest %s ms, the usual %d" % [called, top, usual[usual.size() / 2]]); _worst.append([top[0], called])


## Stood somewhere new, looking at something.
func at(p: Vector3, to: Vector3) -> void:
	g.floats.stood = p; g.body.position = p; g._was_at = p; g.body.velocity = Vector3.ZERO; var d := to - p - Vector3(0, 1.34, 0); g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4)


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(1280, 720); root.title = "CURRENT GAME, being timed"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; g.dread.wait = 9999.0
	await moment("just in", func() -> void: pass, 3.0); await moment("looking round", func() -> void: at(Vector3(-9, 8.05, 4.4), Vector3(4, 5, 40)), 8.0)
	await moment("the pilot and the balcony", func() -> void: s.plug(0, 1, "balcony", 0); give("pilot", "Canister"); give("pilot", "Canister"); s.lever("pilot"))
	await moment("down in the dark", func() -> void: at(Vector3(-9, 0.05, 14), Vector3(-4, 2, 40)))
	await moment("the lights come on", func() -> void: join("pilot", "printer"); join("printer", "hall"); join("pilot", "grinder"); give("hall", "PartFuse"); s.lever("hall"), 6.0)
	var bar := g.yard.lengths().filter(func(t: MillLength) -> bool: return t.position.y < 2.0 and t.position.z < 60.0)[0] as MillLength
	await moment("before some steel", func() -> void: at(bar.position * Vector3(1, 0, 1) + Vector3(0, 0.05, 1.1), bar.position)); await moment("the cutter in it", func() -> void: key(KEY_Q, true)); await moment("and out", func() -> void: key(KEY_Q, false), 2.0)
	await moment("before the grinder", func() -> void: at(Vector3(-14.6, 0.05, 28.0), Vector3(-19, 1.2, 28.0))); await moment("it opens", func() -> void: s.lever("grinder")); await moment("it eats", func() -> void: var n := s.add("JunkCase", Vector3(-18.6, 0.8, 28.0)); g._embody(n), 9.0)
	for m: String in s.store: s.store[m] = 20
	await moment("before the printer", func() -> void: at(Vector3(-15.6, 0.05, 36.4), Vector3(-19, 1.3, 36)))
	await moment("it makes a grip", func() -> void: print("   ", s.make("Grip")), 9.0)
	await moment("into six legs", func() -> void: s.flags.climber = true; s.shape = "climber"; g._become("climber"), 6.0); await moment("up a wall", func() -> void: key(KEY_W, true), 3.0); key(KEY_W, false); await moment("and back on two", func() -> void: s.shape = "walker"; g._become("walker"), 6.0)
	await moment("the thief", func() -> void: at(Vector3(-4, 0.05, 50), Vector3(0, 1, 70)); g.dread.dark_for = 99.0; g.dread.wait = 0.0, 12.0); g.dread.wait = 9999.0
	await moment("H-4", func() -> void: at(Vector3(-8.5, 0.05, 50.5), Vector3(-11.4, 0.6, 54)); s.flags.hauler = true; g.hauler.awake = true, 6.0)
	for f: String in ["ground", "hall", "hauler"]: s.flags[f] = true
	give("coolant", "Grip"); give("drive", "PartRelay"); join("pilot", "coolant"); join("pilot", "drive"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): s.cut(w, k, 9.0); g.view.cut_away(w, k)
	for k in 90: s.step(0.1)
	await moment("before the mill", func() -> void: at(Vector3(-7, 0.05, 46), Vector3(3, 4, 54))); await moment("it turns", func() -> void: s.fitted.drive = true; s.on.drive = true, 12.0); s.spin = 1.0; s.open = 1.0
	await moment("the port opens", func() -> void: at(Vector3(13.5, 0.05, 23.6), Vector3(20, 2, 23.6)); join("post5", "port"); print("   ", s.lever("port")), 8.0); s.port = 1.0
	await moment("out on the deck", func() -> void: at(Vector3(27, 0.05, 46), Vector3(60, 10, 60)), 6.0); await moment("looking back at her", func() -> void: at(Vector3(33, 1.2, 60), Vector3(0, 8, 90)), 6.0)
	await moment("the beam cuts", func() -> void: at(Vector3(14.5, 0.05, 50.5), Vector3(20, 1.6, 50.5)); join("post5", "lance"); join("post5", "intake"); s.lever("intake"); print("   ", s.lever("lance")), 8.0)
	s.flags.commons = true; s.lock.wound = 1.0
	await moment("the crew's hall", func() -> void: at(Vector3(0, 0.05, 112), Vector3(0, 1.6, 135)), 6.0); await moment("lit", func() -> void: join("post4", "commons"); print("   ", s.lever("commons")), 6.0); await moment("the garden", func() -> void: at(Vector3(5, 0.05, 130), Vector3(0, 2, 135)), 5.0); await moment("the far end", func() -> void: at(Vector3(0, 0.05, 150), Vector3(0, 1.6, 158)), 5.0)
	await moment("the great plant", func() -> void: at(Vector3(2, -8.95, 178), Vector3(0, -6, 192)), 6.0)
	_worst.sort(); _worst.reverse(); print("HITCH worst of all: ", _worst.slice(0, 8)); quit()
