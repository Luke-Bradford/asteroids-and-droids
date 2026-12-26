extends SceneTree
## The three wheels under the garden: the way down to them, what holds them up, what they take and what they give back, and sleeping
## until they are full. No pictures.
## godot --headless --path game -s tests/wheels.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_place(); _way(); _stops(); _switch(); _fills(); _burns(); _gives(); _drops(); _sleeps(); _never(); _saves()
	print("WHEELS %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func join(s: MillSim, a: String, b: String) -> int: var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b)); return c
func run(s: MillSim, seconds: float, dt := 0.1) -> void: for k in int(seconds / dt): s.step(dt)


## A hall at work, the tender's plant in the garden, and the wheels' bearings on it unless told otherwise.
func works(ticker := true, on: Array = []) -> MillSim:
	var s := MillSim.new_game(); s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); join(s, "pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); join(s, "pilot", "drive"); for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 6.0); s.on.drive = true; s.spin = 1.0; run(s, 1.0); join(s, "post2", "hall"); join(s, "post4", "commons"); s.on.commons = false
	if ticker:
		for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle")
		join(s, "cradle", "bearings"); join(s, "cradle", "commons"); run(s, 0.2); ok(s.lever("bearings") == "", "the bearings come on")
	for id: String in on: ok(s.lever(id) == "", "%s comes on" % id)
	run(s, 1.0); s.events.clear(); return s


func bare(s: MillSim) -> void: for n: int in s.items: if MillWheels.within(s.items[n].at): s.items[n].where = "gone"
func loosen(s: MillSim, k: int) -> void: for t in 200: if s.wheels.wind(s, k, 0.1) != "": return
func ready(on: Array = [], ticker := true) -> MillSim:
	var s := works(ticker, on); bare(s); for k in 3: loosen(s, k)
	return s
func said(s: MillSim, what: String) -> bool: return s.events.any(func(e: Dictionary) -> bool: return e.what == what)


func _place() -> void:
	for at in MillWheels.PITS: ok(MillWheels.within(at + Vector3(0, 1, 0)), "each wheel is in the room")
	ok(not MillWheels.within(Vector3(0, 1, 143)), "the garden is not"); ok(MillWheels.within(MillMap.MACHINES.wheels.at + Vector3.UP), "the great switch is"); ok(not MillWheels.within(MillMap.MACHINES.bearings.at), "what floats them is up in the garden")
	var turns := MillLock.WHEELS.filter(func(w: Array) -> bool: return w[2] >= MillWheels.HATCH and w[2] < MillFire.COVER); ok(turns.size() == 4, "a hand wheel for the hatch and one for each")


func _way() -> void:
	var s := MillSim.new_game(); var k := MillWheels.FIRST; ok(s.wheels.hatch == 0.0, "left shut"); ok(s.lock.turn(s, k, MillWheels.HEAVES * 0.5) == "" and absf(s.wheels.hatch - 0.5) < 0.01, "it is wound"); ok(s.lock.turn(s, k, 60.0) == "" and s.wheels.hatch == 1.0, "open"); ok(said(s, "down"), "and says so"); ok(s.lock.turn(s, k, 1.0) == MillLock.DONE, "and no further")


## A stop is not drawn from under a wheel that would fall, nor from one with a load on it.
func _stops() -> void:
	var s := works(false); ok(s.wheels.wind(s, 0, 1.0) != "" and s.wheels.loose[0] == 0.0, "nothing holds it up yet")
	s = works(); ok(s.wheels.floats(s), "a plant that never stops will do"); ok(s.wheels.wind(s, 0, 0.5) == "" and s.wheels.loose[0] > 0.0, "the first may be let go"); loosen(s, 0); ok(s.wheels.loose[0] == 1.0, "and is")
	var laid := range(3).filter(func(k: int) -> bool: return s.wheels.load_on(s, k) >= 0); ok(laid == [2], "the last has something lying on it: %s" % [laid]); ok(s.wheels.wind(s, 2, 0.5) != "", "and is held till that is off")
	for n: int in s.items: if MillWheels.within(s.items[n].at): s.items[n].at.x = 5.0
	ok(s.wheels.wind(s, 2, 0.5) == "", "dragged clear, it goes")
	# The mill may stop. What floats them must not hang on it.
	s = works(false); join(s, "commons", "bearings"); run(s, 0.2); ok(s.lever("bearings") == "" and s.working("bearings") and not s.wheels.floats(s), "the mill's own power is not trusted with it")


func _switch() -> void:
	var s := works(); ok(s.lever("wheels") != "" and not s.on.wheels, "with every stop in there is nothing to turn"); bare(s); loosen(s, 1); ok(s.lever("wheels") == "" and s.on.wheels, "one will do"); run(s, 1.0); ok(s.wheels.held[1] > 0.0 and s.wheels.held[0] == 0.0, "and only that one turns")
	s = works(false); bare(s); ok(s.lever("wheels") != "", "nor with nothing to float them")


## What is spare goes in, no more and no less, and it takes days.
func _fills() -> void:
	var s := ready(); s.lever("wheels"); s.step(0.1); var kw := s.wheels.taking(s); ok(absf(kw - (40.0 + 5.0 - 12.0 - 3.0 - 1.0)) < 0.6, "all that nothing else asks for: %.1f kW" % kw)
	var days := s.wheels.eta(s) / MillSleep.DAY; ok(days > 3.6 and days < 4.4, "four days of it: %.2f" % days); var was := s.wheels.kilojoules(); run(s, 100.0); ok(absf(s.wheels.kilojoules() - was - kw * 100.0) < kw * 2.0, "and what goes in is what was spare")
	ok(s.lever("hall") == "", "light the hall"); s.step(0.1); ok(absf(s.wheels.taking(s) - (kw - 4.0)) < 0.6, "and the wheels get that much less"); ok(s.net_of("wheels").asked < 40.0, "nobody is asked to go without for them")
	for j in 3: s.wheels.held[j] = 0.99999
	s.events.clear(); run(s, 20.0); ok(s.wheels.full() and s.wheels.taking(s) == 0.0, "full is full"); ok(s.events.filter(func(e: Dictionary) -> bool: return e.what == "brim").size() == 1, "said once")


## The pilot burns what cannot be got again. The wheels never ask it for any.
func _burns() -> void:
	var a := ready(); var b := ready(); b.lever("wheels"); a.step(0.1); b.step(0.1); var fa: float = a.items[a.fuel_in(0)].fuel; var fb: float = b.items[b.fuel_in(0)].fuel; run(a, 60.0); run(b, 60.0)
	var ua: float = fa - a.items[a.fuel_in(0)].fuel; var ub: float = fb - b.items[b.fuel_in(0)].fuel; ok(ub <= ua * 1.02 + 1.0e-6, "no canister pays for the wheels: %.5f, %.5f" % [ua, ub])


## A ship that asks for more than it makes has the wheels behind it, for as long as they turn.
func _gives() -> void:
	var s := ready(["hall", "commons"]); s.lever("wheels"); s.lever("pilot"); for k in 3: s.wheels.held[k] = 0.5
	join(s, "post1", "grinder"); join(s, "post3", "grinder2"); join(s, "post5", "lance"); join(s, "lance", "intake"); for id: String in ["grinder", "grinder2", "lance", "intake"]: ok(s.lever(id) == "", id)
	var was := s.wheels.kilojoules(); run(s, 20.0); ok(["hall", "commons", "grinder", "grinder2", "lance", "intake"].all(s.working), "everything at once"); ok(s.sag("hall") < 0.01, "and nothing dims"); ok(s.wheels.kilojoules() < was, "out of the wheels"); ok(not said(s, "shed"), "nothing is let go")
	# The mill stops. The bus does not.
	s.on.drive = false; s.spin = 0.0; run(s, 5.0); ok(s.working("hall") and not s.bus() and s.live("post3"), "the wheels carry the bus without the mill"); for k in 3: s.wheels.held[k] = 0.0000001
	run(s, 30.0); ok(not s.live("post3"), "till they stand still")


## Bearings that lose their feed let the wheels down on to their stops. It takes an hour to matter, and it is said at once.
func _drops() -> void:
	var s := ready(); s.lever("wheels"); for k in 3: s.wheels.held[k] = 0.5
	run(s, 1.0); s.events.clear(); s.lever("bearings"); run(s, 2.0); ok(said(s, "sank") and not s.on.wheels, "it says so, and lets go the switch"); ok(s.wheels.held[0] > 0.499, "nothing is lost in a moment"); for k in 60: s.step(60.0)
	ok(absf(s.wheels.held[0] - 0.25) < 0.02, "half in an hour: %.3f" % s.wheels.held[0]); ok(s.events.filter(func(e: Dictionary) -> bool: return e.what == "sank").size() == 1, "said once"); s.lever("bearings"); run(s, 1.0); var now := s.wheels.held[0]; run(s, 60.0); ok(s.wheels.held[0] == now and s.lever("wheels") == "", "up again, and no more is lost")


func _sleeps() -> void:
	var s := ready(["hall"]); ok(s.sleep.choices(s) == 3, "three lengths of sleep while they stand"); s.lie(0); s.span_to(9); ok(s.sleep.span == 2, "and no fourth"); s.lever("wheels"); s.step(0.1); ok(s.sleep.choices(s) == 4, "a fourth once they fill")
	ok(s.span_to(3) == "" and s.doze() == "" and s.sleep.asleep, "until they are full"); var t := Time.get_ticks_msec(); var turns := 0; while s.sleep.asleep and turns < 9000: s.sleep.pass_by(s, 3600.0); turns += 1
	ok(s.wheels.full() and s.sleep.gone > 4.0 and s.sleep.gone < 5.5, "%.1f days with the hall lit" % s.sleep.gone); ok(s.sleep.why == MillSleep.BRIM, "woken for that: " + s.sleep.why); ok(Time.get_ticks_msec() - t < 9000, "in %d ms" % (Time.get_ticks_msec() - t)); ok(s.sleep.lies[0] == 0 and s.sleep.choices(s) == 3 and s.sleep.span < 3, "and there is no filling them further")
	# One who only wanted a night is not kept, or woken for it.
	s = ready(); s.lever("wheels"); for k in 3: s.wheels.held[k] = 0.95
	s.step(0.1); s.lie(0); s.span_to(0); s.doze(); while s.sleep.asleep: s.sleep.pass_by(s, 3600.0)
	ok(s.wheels.full() and s.sleep.gone > 0.99, "a night is a night"); ok("full" in s.sleep.says(s), "and it is told of: " + s.sleep.says(s))


## With everything on there is nothing over, and nobody is put to sleep for ever.
func _never() -> void:
	var s := ready(["hall", "commons"]); join(s, "post1", "grinder"); join(s, "post3", "grinder2"); join(s, "post5", "lance"); for id: String in ["grinder", "grinder2", "lance"]: s.lever(id)
	s.lever("wheels"); run(s, 1.0); ok(s.wheels.taking(s) < 0.01 and s.wheels.eta(s) == INF, "nothing is spare"); ok(s.sleep.choices(s) == 3, "so there is no sleeping till they are full"); s.lie(0); s.sleep.span = 3; ok(s.doze() != "" and not s.sleep.asleep, "even for one who had chosen it")


func _saves() -> void:
	var s := ready(); s.lever("wheels"); s.wheels.hatch = 1.0; s.wheels.held = [0.4, 0.2, 0.0]; s.wheels.loose = [1.0, 1.0, 0.3]; var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); ok(b.restore(d), "it is taken up"); ok(b.wheels.held == [0.4, 0.2, 0.0] and b.wheels.loose == [1.0, 1.0, 0.3] and b.wheels.hatch == 1.0 and b.on.wheels, "as it was left"); b.step(0.1); ok(b.live("wheels") and b.wheels.taking(b) > 1.0, "and goes on")
	for bad: Variant in [null, 3, {}, {"hatch": 1, "loose": [1, 1], "held": [0, 0, 0]}, {"hatch": 1, "loose": [1, 1, "a"], "held": [0, 0, 0]}, {"hatch": INF, "loose": [1, 1, 1], "held": [0, 0, 0]}]: var e: Dictionary = d.duplicate(true); e.wheels = bad; ok(not MillSim.new_game().restore(e), "not this: %s" % [bad])
	var wild: Dictionary = d.duplicate(true); wild.wheels = {"hatch": 9.0, "loose": [5, -1, 0], "held": [7, -3, 0.5]}; var w := MillSim.new_game(); ok(w.restore(wild) and w.wheels.held == [1.0, 0.0, 0.5] and w.wheels.loose == [1.0, 0.0, 0.0], "nor more than there can be")
	# A game from before there were any.
	var old: Dictionary = d.duplicate(true); old.erase("wheels"); (old.on as Dictionary).erase("wheels"); (old.on as Dictionary).erase("bearings"); var o := MillSim.new_game(); old.cables = (old.cables as Dictionary); for c: String in old.cables.keys(): if old.cables[c].ends.any(func(x: Array) -> bool: return x[0] == "bearings"): old.cables.erase(c)
	ok(o.restore(old) and o.wheels.hatch == 0.0 and not o.on.wheels, "an older game is still good")
