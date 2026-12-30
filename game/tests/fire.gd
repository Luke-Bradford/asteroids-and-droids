extends SceneTree
## The long fire under the crew's quarters: the way in, what ails it, the cold, the empty vessel, and lighting it. No pictures.
## godot --headless --path game -s tests/fire.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_place(); _door(); _vessel(); _cold(); _mends(); _links(); _strike(); _power(); _out(); _sleeps(); _green(); _saves(); _wire()
	print("FIRE %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func join(s: MillSim, a: String, b: String) -> int: var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b)); return c
func run(s: MillSim, seconds: float, dt := 0.1) -> void: for k in int(seconds / dt): s.step(dt)
func said(s: MillSim, what: String) -> bool: return s.events.any(func(e: Dictionary) -> bool: return e.what == what)


## A hall at work, the wheels afloat and on the bus, and so power below.
func works() -> MillSim:
	var s := MillSim.new_game(); s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); join(s, "pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); join(s, "pilot", "drive"); for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 6.0); s.on.drive = true; s.spin = 1.0; run(s, 1.0); join(s, "post2", "hall")
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle")
	join(s, "cradle", "bearings"); run(s, 0.2); s.lever("bearings"); s.wheels.loose = [1.0, 1.0, 1.0]; run(s, 0.2); ok(s.lever("wheels") == "", "the great switch closes"); run(s, 0.5); s.events.clear(); return s


func chilled(s: MillSim) -> void: join(s, "post6", "chill"); s.lever("chill"); run(s, 0.2)
func mend(s: MillSim) -> void: s.fit("lead", s.add("PartLead", Vector3.ZERO)); s.fit("coldline", s.add("PartPipe", Vector3.ZERO))
func wind(s: MillSim, what: int) -> String:
	for t in 200: var no := s.fire.wind(s, what, 0.1); if no != "": return no
	return "never"
## Everything done that hands can do, and the days gone by.
func ready() -> MillSim:
	var s := works(); chilled(s); mend(s); wind(s, MillFire.COVER); wind(s, MillFire.VENT); run(s, 50.0); for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	for k in 3: s.wheels.held[k] = 0.9
	run(s, 0.2); return s


func _place() -> void:
	for k in MillFire.HOOPS: ok(MillFire.within(MillFire.hoop(k) + Vector3(3.6, 1, 0)), "each hoop is in the gallery")
	for id: String in ["post6", "chill", "lead", "coldline", "strike", "tanks"]: ok(MillFire.within(MillMap.MACHINES[id].at + Vector3.UP), id + " is in it")
	var gap := false; for k in 200: var on := Vector3(MillGallery.WAY.x, -8.0, 150.0 + k * 0.05); gap = gap or not (MillWheels.within(on) or MillFire.within(on))
	ok(not gap, "no step of the way through is counted as outside the ship")
	ok(not MillFire.within(MillWheels.PITS[2] + Vector3.UP), "the wheels are not"); var mine := MillGallery.WHEELS.map(func(k: int) -> Array: return MillLock.WHEELS[k]); ok(mine.size() == 3 and mine[0][2] == MillFire.COVER and mine[1][2] == MillFire.VENT and mine[2][2] == MillVoyage.PLUG, "three hand wheels"); for w: Array in mine: ok(MillFire.within(w[0] + Vector3.UP), "and all are in it")


## It rolls back by itself once there is power below, and stays so.
func _door() -> void:
	var s := MillSim.new_game(); run(s, 2.0); ok(s.fire.door == 0.0 and not s.live("post6"), "shut and dark"); s = works(); ok(s.live("post6"), "the great switch puts power below"); run(s, MillFire.ROLLS); ok(s.fire.door == 1.0, "and it rolls back"); s.on.wheels = false; run(s, 1.0); ok(not s.live("post6") and s.fire.door == 1.0, "and is not shut on anybody")


## Closed first, then open to the dark. The other way about would cost the garden its air.
func _vessel() -> void:
	var s := works(); ok(s.fire.wind(s, MillFire.VENT, 1.0) != "" and s.fire.vent == 0.0, "nobody opens it with the vessel open"); ok(wind(s, MillFire.COVER) != "" and s.fire.cover == 1.0 and said(s, "covered"), "the cover is wound shut"); run(s, 60.0); ok(s.fire.air == 1.0, "air does not go of itself")
	ok(s.lock.turn(s, MillFire.FIRST + 1, 0.5) == "" and s.fire.vent > 0.0, "the way out is wound by the lock's own rules"); wind(s, MillFire.VENT); ok(s.fire.vent == 1.0 and said(s, "vented"), "open to the dark"); run(s, MillFire.EMPTIES * 0.5); ok(absf(s.fire.air - 0.5) < 0.02, "it goes out slowly: %.2f" % s.fire.air); run(s, 30.0); ok(s.fire.empty() and said(s, "empty"), "and is gone")


func _cold() -> void:
	var s := works(); mend(s); ok(s.lever("chill") != "", "no cable, no cold"); chilled(s); ok(s.working("chill"), "a cable and it runs"); for k in 2000: s.fire.step(s, 600.0)
	ok(absf(s.fire.cold[0] - MillFire.AIRED) < 0.001, "with air in there it stops a third of the way: %.2f" % s.fire.cold[0]); ok(s.fire.eta(s) == INF, "and would never get there"); s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0
	var days := s.fire.eta(s) / MillSleep.DAY; ok(days > 1.0 and days < 1.6, "a day and a bit: %.2f" % days); s.events.clear(); for k in 300: s.fire.step(s, 600.0)
	ok(s.fire.ready_hoops() and s.fire.cold.all(func(c: float) -> bool: return c == 1.0), "all of them"); ok(s.events.filter(func(e: Dictionary) -> bool: return e.what == "cold").size() == 1, "said once"); s.on.chill = false; s.step(0.1); for k in 144: s.fire.step(s, 600.0)
	ok(s.fire.cold[0] > 0.8 and s.fire.cold[0] < 0.95, "a day without loses a little: %.2f" % s.fire.cold[0])


func _mends() -> void:
	var s := works(); chilled(s); s.fire.air = 0.0; s.fire.cover = 1.0; for k in 400: s.fire.step(s, 600.0)
	ok(s.fire.cold[MillFire.SPLIT] == 0.0 and s.fire.cold[MillFire.BURNT] == 1.0, "one line is cut, and that hoop is warm"); ok(s.fire.faults(s).size() >= 2 and s.fire.eta(s) == INF, "%s" % [s.fire.faults(s)])
	ok(s.lacks("lead") == "PartLead" and s.lacks("coldline") == "PartPipe", "each wants its own part"); mend(s); ok(s.lacks("lead") == "" and s.fire.fed(s, MillFire.SPLIT), "mended"); for id: String in ["PartLead", "PartPipe"]: ok(MillMap.RECIPES.has(id), "the ship can make a " + id)


## A hoop that does not hold can be passed by. It costs more to light, and two is all it will stand.
func _links() -> void:
	var s := ready(); s.fitted.erase("lead"); s.fitted.erase("coldline"); s.fire.cold[MillFire.SPLIT] = 0.0; ok(s.fire.strike(s) != "" and not s.fire.lit, "not as it is"); ok(s.link(MillFire.BURNT) == "" and s.link(MillFire.SPLIT) == "" and said(s, "link"), "both passed by"); ok(s.link(0) != "" and not s.fire.out[0], "and no third")
	ok(s.fire.shove() == 10000.0, "it takes all there is"); ok(s.fire.faults(s).size() == 1, "%s" % [s.fire.faults(s)]); for k in 3: s.wheels.held[k] = 1.0
	ok(s.fire.strike(s) == "" and s.fire.lit, "and it can be lit with no part at all"); ok(s.link(0) != "", "not while it burns"); ok(s.link(99) != "" and s.link(-1) != "", "nor what is not there")
	s = ready(); s.link(0); ok(s.link(0) == "" and not s.fire.out[0], "put back")


func _strike() -> void:
	var s := ready(); ok(s.fire.faults(s).is_empty(), "nothing stands in its way: %s" % [s.fire.faults(s)]); var had := s.wheels.kilojoules(); ok(s.lever("strike") == "" and s.fire.lit and s.flags.has("lit") and said(s, "struck"), "lit"); ok(absf(had - s.wheels.kilojoules() - 7.0e6) < 1.0, "for seven thousand megajoules"); had = s.wheels.kilojoules(); ok(s.lever("strike") == "" and s.fire.lit and s.wheels.kilojoules() == had, "once is enough: after that it sets the course"); ok(not s.on.strike, "it is a blow and not a switch")
	# Each thing that is wanting stops it by itself, and nothing is spent.
	for wrong: String in ["cover", "air", "warm", "wheels", "low", "dark"]:
		s = ready()
		match wrong:
			"cover": s.fire.cover = 0.5
			"air": s.fire.air = 0.2
			"warm": s.fire.cold[6] = 0.7
			"wheels": s.lever("wheels"); run(s, 0.2)
			"low": s.wheels.held = [0.2, 0.2, 0.2]
			"dark": s.lever("bearings"); run(s, 0.2)
		had = s.wheels.kilojoules(); ok(s.lever("strike") != "" and not s.fire.lit and s.wheels.kilojoules() == had, "not with this wrong: " + wrong)


## Four thousand kilowatts, on the same bus, with or without a mill.
func _power() -> void:
	var s := ready(); s.lever("strike"); run(s, 0.3); ok(s.net_of("post1").supply >= MillFire.GIVES, "it is on the bus"); s.on.drive = false; s.spin = 0.0; s.lever("pilot"); s.on.wheels = false; run(s, 1.0); ok(s.live("post1") and s.live("post6") and s.working("chill"), "and needs neither the mill nor the wheels")
	s.lever("hall"); for id: String in ["grinder", "grinder2"]: join(s, "post1" if id == "grinder" else "post3", id); ok(s.lever(id) == "", id)
	run(s, 2.0); ok(s.sag("grinder") < 0.01 and s.working("hall"), "everything at once"); s.lever("wheels"); run(s, 1.0); ok(absf(s.wheels.taking(s) - MillWheels.TAKES) < 1.0, "and the wheels fill as fast as they can: %.0f" % s.wheels.taking(s)); ok(s.wheels.eta(s) < 8.0 * 3600.0, "in hours, not days")


## A fire like this only ever goes out.
func _out() -> void:
	var s := ready(); s.lever("strike"); run(s, 0.3); s.events.clear(); s.lever("chill"); s.step(0.1); var hours := 0.0; while s.fire.lit and hours < 100.0: s.fire.step(s, 600.0); hours += 1.0 / 6.0
	ok(not s.fire.lit and said(s, "died"), "warm hoops let it go"); ok(hours > 6.0 and hours < 40.0, "after most of a day: %.1f h" % hours); s.step(0.1); ok(s.net_of("post1").supply < 1000.0, "and its power goes with it"); ok(s.flags.has("lit"), "it was lit, all the same")


func _sleeps() -> void:
	var s := ready(); for k in MillFire.HOOPS: s.fire.cold[k] = 0.0
	s.lever("strike"); ok("hoop" in s.sleep.says(s), "it is told of: " + s.sleep.says(s)); s.lie(0); s.span_to(1); s.doze(); var t := Time.get_ticks_msec(); while s.sleep.asleep: s.sleep.pass_by(s, 3600.0)
	ok(s.fire.ready_hoops(), "cold by the third day"); ok(Time.get_ticks_msec() - t < 9000, "in %d ms" % (Time.get_ticks_msec() - t))


## The watch's chairs are as good as a stall, and what is sown can be slept for.
func _green() -> void:
	var s := ready(); s.lever("strike"); join(s, "post4", "commons"); s.on.commons = true; run(s, 1.0); ok(s.fire.lit and s.working("commons"), "the garden lit off the long fire")
	ok(MillSleep.GREEN not in s.sleep.may(s), "nothing is sown"); s.garden.sown = true; s.garden.wet = MillGarden.NEEDS; run(s, 0.5); ok(MillSleep.GREEN in s.sleep.may(s), "now there is a season to wait for: %s" % [s.sleep.may(s)])
	ok(s.lie(MillSleep.CHAIRS) == "" and s.flags.has("lain"), "in a chair of the watch's"); ok(not s.sleep.sitting() and not s.sleep.hers(), "which is not by anybody's bed"); for k in 9: s.span_to(s.sleep.other(s, 1))
	ok(s.sleep.span == MillSleep.GREEN and s.sleep.named(s) == "Until it is green", s.sleep.named(s)); ok(absf(s.sleep.lasts(s) - MillGarden.SEASON) < 15.0, "%.0f days" % s.sleep.lasts(s)); ok(s.sleep.other(s, -1) == s.sleep.may(s)[-2], "and back one")
	ok(s.doze() == "", "asleep"); var t := Time.get_ticks_msec(); var turns := 0; while s.sleep.asleep and turns < 9000: s.sleep.pass_by(s, 3600.0); turns += 1
	ok(s.sleep.why == MillSleep.GREENS and s.garden.ripe() > 0, "woken for it: %s, after %.0f days" % [s.sleep.why, s.sleep.gone]); ok(turns < 3200, "in strides: %d, %d ms" % [turns, Time.get_ticks_msec() - t]); s.rise()
	s.on.commons = false; run(s, 0.2); ok(MillSleep.GREEN not in s.sleep.may(s), "not in the dark"); s.on.commons = true; run(s, 0.2); s.voyage.bound = "yards"; s.voyage.here = "shoal"; ok(not s.voyage.going() or MillSleep.GREEN not in s.sleep.may(s), "nor under way")
	ok(s.lie(MillSleep.SITS) != "", "and a stool is still for sitting with somebody")


func _saves() -> void:
	var s := ready(); s.link(2); s.fire.cold[1] = 0.4; s.lever("strike"); var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); ok(b.restore(d), "it is taken up"); ok(b.fire.save().hash() == s.fire.save().hash() or b.fire.save() == s.fire.save(), "as it was left"); b.step(0.1); ok(not said(b, "cold"), "and nothing is said over again")
	for bad: Variant in [null, 3, {}, {"door": 1}]: var e: Dictionary = d.duplicate(true); e.fire = bad; ok(not MillSim.new_game().restore(e), "not this: %s" % [bad])
	for part: String in ["door", "cover", "vent", "air", "lit", "cold", "out"]: for v: Variant in ["a", null, [], NAN]: var e: Dictionary = d.duplicate(true); e.fire[part] = v; ok(not MillSim.new_game().restore(e), "nor %s as %s" % [part, v])
	var three: Dictionary = d.duplicate(true); for k in 3: three.fire.out[k] = true
	ok(not MillSim.new_game().restore(three), "nor three hoops out"); var wild: Dictionary = d.duplicate(true); wild.fire.door = 9; wild.fire.air = -3; wild.fire.cold[0] = 50; var w := MillSim.new_game(); ok(w.restore(wild) and w.fire.door == 1.0 and w.fire.air == 0.0 and w.fire.cold[0] == 1.0, "nor more than there can be")
	var old: Dictionary = d.duplicate(true); old.erase("fire"); for id: String in ["post6", "chill", "lead", "coldline", "strike", "tanks"]: (old.on as Dictionary).erase(id)
	for c: String in (old.cables as Dictionary).keys(): if old.cables[c].ends.any(func(x: Array) -> bool: return x[0] in ["post6", "chill"]): old.cables.erase(c)
	var o := MillSim.new_game(); ok(o.restore(old) and o.fire.door == 0.0 and o.fire.air == 1.0 and not o.fire.lit, "an older game is still good")


func _wire() -> void:
	var s := ready(); ok(MillWire.may_ask("link", [3], s) and not MillWire.may_ask("link", ["a"], s) and not MillWire.may_ask("link", [], s), "a guest may ask for a link"); s.events.clear(); s.link(3); s.link(3); s.lever("strike"); var heard := MillWire.news(s.events, s); ok(["link", "struck"].all(func(w: String) -> bool: return heard.any(func(e: Dictionary) -> bool: return e.what == w)), "and hear what came of it"); ok(heard.size() == s.events.size(), "all of it")
	for f: String in ["gallery", "fuel"]: ok(f in MillWire.NOTICED, "and tell what it has seen: " + f)
