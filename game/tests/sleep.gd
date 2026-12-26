extends SceneTree
## A droid lies down and days go by: who may, how long, what goes on meanwhile, and what the ship wakes it for. No pictures.
## godot --headless --path game -s tests/sleep.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_lies(); _two(); _passes(); _cans(); _clears(); _walks(); _grows(); _saves()
	print("SLEEP %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func join(s: MillSim, a: String, b: String) -> void: var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b))
func run(s: MillSim, seconds: float) -> void: for k in int(seconds * 10.0): s.step(0.1)


## A hall at work: the mill turns, and these are on besides.
func works(on: Array = []) -> MillSim:
	var s := MillSim.new_game(); s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); join(s, "pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); join(s, "pilot", "drive"); for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 6.0); s.on.drive = true; s.spin = 1.0; run(s, 1.0); join(s, "post2", "hall"); join(s, "post4", "commons"); join(s, "post1", "grinder")
	for id: String in on: ok(s.lever(id) == "", "%s comes on" % id)
	run(s, 1.0); s.events.clear(); return s


## Sleep it out. Days gone by.
func sleep(s: MillSim, k := 0) -> float:
	ok(s.lie(0) == "" and s.span_to(k) == "" and s.doze() == "" and s.sleep.asleep, "it goes to sleep"); var from := s.time; var turns := 0
	while s.sleep.asleep and turns < 200000: s.sleep.pass_by(s, 3600.0); turns += 1
	return (s.time - from) / MillSleep.DAY


func _lies() -> void:
	var s := MillSim.new_game(); ok(s.doze() != "", "not on its feet"); ok(s.lie(5) != "" and s.lie(-1) != "", "nor in a stall that is not there"); ok(s.lie(0) == "" and s.sleep.lies[0] == 0, "into the stall")
	ok(s.span_to(99) == "" and s.sleep.span == MillSleep.SPANS.size() - 1, "so long and no longer"); ok(s.span_to(0) == "" and not s.sleep.asleep, "and it does not nod off by itself"); ok(s.rise() == "" and s.sleep.lies[0] < 0, "out again"); ok(s.rise() != "", "once")
	s.belt.go(1); ok(s.lie(0) == "" and s.doze() != "", "not while the ship is under way")


## With two aboard both must lie down, and either may get up.
func _two() -> void:
	var s := works(); s.sleep.company = 2; ok(s.lie(0) == "", "one"); s.acting = 1; ok(s.lie(0) != "", "not in the same one"); s.acting = 0; ok(s.doze() == "" and not s.sleep.asleep, "one waits for the other"); s.acting = 1; ok(s.lie(1) == "" and not s.sleep.asleep, "lying is not sleeping"); ok(s.doze() == "" and s.sleep.asleep, "both would, and it begins")
	s.sleep.pass_by(s, 3600.0); ok(s.rise() == "" and not s.sleep.asleep, "one gets up and both are awake"); ok(s.sleep.lies[0] == 0 and s.sleep.gone > 0.0 and s.sleep.gone < 0.1, "with what has gone by gone by")
	s.acting = 1; s.lie(1); s.doze(); s.acting = 0; s.doze(); ok(s.sleep.asleep, "again"); s.sleep.company = 1; s.sleep.pass_by(s, 60.0); ok(s.sleep.asleep, "one who has gone is not waited for")


func _passes() -> void:
	var s := works(["hall"]); var t := Time.get_ticks_msec(); var days := sleep(s, 1); var took := Time.get_ticks_msec() - t; ok(absf(days - 3.0) < 0.02, "three days: %.2f" % days); ok(took < 4000, "in %d ms" % took); ok(s.bus() and s.working("hall") and s.sleep.why == "", "and all is as it was: " + s.sleep.why); ok(s.sleep.days > 2.9, "the ship keeps count")
	ok(s.events.all(func(e: Dictionary) -> bool: return e.what != "shed"), "nothing let go"); ok(s.sleep.lies[0] == 0, "it wakes where it lay")


## A canister does not last a night. What goes out wakes you.
func _cans() -> void:
	var s := MillSim.new_game(); s.fitted.hall = true; s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); join(s, "pilot", "hall"); s.lever("hall"); join(s, "pilot", "grinder"); s.lever("grinder"); run(s, 1.0); var n := s.net_of("pilot"); print("  pilot %.1f of %.1f" % [n.demand, n.supply]); s.events.clear()
	var days := sleep(s, 0); print("  woken after %.3f days: %s" % [days, s.sleep.why])
	ok(n.demand <= n.supply and n.demand > n.supply * 0.5 * MillPower.STRETCH, "enough for now"); ok(days < 0.2 and s.sleep.why != "", "woken when the lights go: %.3f" % days)
	ok(not s.sleep.asleep, "awake")


## H-4 goes on with its work if there is a mouth that will take it.
func _clears() -> void:
	var s := works(["hall", "grinder"]); var junk := func() -> int: return s.items.values().filter(func(i: Dictionary) -> bool: return i.where == "world" and MillHauler.wants(i.kind, i.at)).size()
	var was: int = junk.call(); ok(was > 4, "there is rubbish about: %d" % was); sleep(s, 0); ok(junk.call() == was, "it lies there while H-4 does"); s.rise(); s.flags.hauler = true; var metal: int = s.store.metal; sleep(s, 0); ok(junk.call() < was and s.sleep.cleared == was - int(junk.call()), "with it up there is less: %d" % junk.call()); ok(s.store.metal > metal, "and the ship has it")
	s.rise(); s.sleep.rests = true; was = junk.call(); s.add("JunkFan", Vector3(-9.8, 0.3, 40.0)); sleep(s, 0); ok(junk.call() == was + 1, "told to rest it rests")


## In the dark something walks about, and what it takes is all in one place.
func _walks() -> void:
	var nest := func(s: MillSim) -> int: return s.items.values().filter(func(i: Dictionary) -> bool: return i.where == "world" and (i.at as Vector3).distance_to(MillDread.NEST) < 2.5).size()
	var s := works(["hall"]); s.flags.hall = true; var had: int = nest.call(s); sleep(s, 1); ok(nest.call(s) == had, "not where it is lit"); s.rise(); s.lever("hall"); var kinds := s.items.size(); sleep(s, 1); var took: int = nest.call(s) - had
	ok(took >= 2 and took <= 6 and took == s.sleep.moved, "in the dark, %d things" % took); ok(s.items.size() == kinds, "nothing is lost"); ok(s.items.values().all(func(i: Dictionary) -> bool: return i.where != "world" or (i.at as Vector3).is_finite()), "and all of it somewhere")
	var t := works(); t.flags.erase("hall"); had = nest.call(t); sleep(t, 1); ok(nest.call(t) == had, "nor before the hall was ever lit")


func _grows() -> void:
	var s := works(); s.lever("commons"); s.sleep.grown = 0.0; sleep(s, 0); ok(s.sleep.grown == 0.0, "nothing grows in the dark"); s.rise(); ok(s.lever("commons") == "", "the garden is lit"); sleep(s, 1); ok(absf(s.sleep.grown - 3.0) < 0.05, "three days of growing: %.2f" % s.sleep.grown); ok(s.sleep.leaf() > 0.2 and s.sleep.leaf() < 1.0, "and more to come"); s.rise(); sleep(s, 2)
	ok(s.sleep.leaf() == 1.0, "until it is grown")


func _saves() -> void:
	var s := works(["commons"]); sleep(s, 1); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new(); ok(t.restore(d), "it is saved"); ok(absf(t.sleep.grown - s.sleep.grown) < 0.001 and absf(t.sleep.days - s.sleep.days) < 0.001, "with the garden and the count"); ok(t.sleep.lies[0] < 0 and not t.sleep.asleep, "and wakes on its feet")
	var live := MillSleep.new(); live.restore(d.sleep, true); ok(live.lies[0] == 0, "but a mate is told who lies where"); var old := d.duplicate(true); old.erase("sleep"); ok(MillSim.new().restore(old), "an older game has none")
	for bad: Variant in [3, {}, {"grown": "x"}, {"grown": 1.0, "days": INF, "lies": [0, 1], "willing": [true, false], "span": 0, "asleep": false, "left": 0.0, "gone": 0.0}, {"grown": 1.0, "days": 1.0, "lies": [0, 9], "willing": [true, false], "span": 0, "asleep": false, "left": 0.0, "gone": 0.0}]: var b := d.duplicate(true); b.sleep = bad; ok(not MillSim.new().restore(b), "nonsense is refused: %s" % str(bad).left(40))
