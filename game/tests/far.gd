extends "res://tests/voyage.gd"
## The way to the Cold: who knows of it, how far it is, and a year of days slept through in long strides. No pictures.
## godot --headless --path game -s tests/far.gd

func _initialize() -> void:
	_far_out(); _a_year(); _strides(); _leaves_the_planet()
	print("FAR %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## The third place is a good deal farther, and nobody knows of it until they have read where the boats went.
func _far_out() -> void:
	var s := lit(); ok(s.course(2) != "" and s.voyage.bound == "shoal", "nobody has heard of the Cold"); ok(not s.knows(MillMap.COAT), "nor wants a coat"); s.flags.board = true; ok(s.knows(MillMap.COAT), "the board aboard, a coat can be made")
	s.lever("strike"); s.lever("strike"); ok(s.voyage.bound == "cold", "and the desk knows the way"); s.lever("strike"); ok(s.voyage.bound == "shoal", "and goes round to here again"); ok(s.course(2) == "", "it is chosen")
	var there := s.voyage.takes(); ok(there > 340.0 and there < 370.0, "it is %.0f days" % there); ok(absf(MillVoyage.days("shoal", "yards") - MillVoyage.DAYS) < 0.001, "and the Yards are where they were"); ok(MillVoyage.days("yards", "cold") == there and MillVoyage.days("cold", "yards") == there, "as far from either, and back")
	ok(pull(s) == MillLock.DONE, "she goes"); run(s, 60.0); ok(s.voyage.off() > 1.2 and s.voyage.off() < 2.4, "no harder than before: %.2f m" % s.voyage.off()); ok(s.voyage.kettle().length() > 10000.0 and s.voyage.stands().length() > 10000.0, "and neither place is near")


## There and back, asleep.
func _a_year() -> void:
	var s := lit(); s.flags.board = true; s.course(2); pull(s); ok(s.lie(0) == "" and s.sleep.span == MillSleep.TILL and s.sleep.choices(s) > MillSleep.TILL, "a year may be slept through"); s.sleep.company = 1; ok(s.doze() == "" and s.sleep.asleep, "and is"); var t := Time.get_ticks_msec(); var n := 0
	while s.sleep.asleep and n < 200000: s.sleep.pass_by(s, 3600.0); n += 1
	var took := (Time.get_ticks_msec() - t) / 1000.0; ok(s.voyage.here == "cold" and s.sleep.why == MillVoyage.THERE, "she wakes them there: %s, %s" % [s.voyage.here, s.sleep.why]); ok(absf(s.sleep.gone - MillVoyage.days("shoal", "cold")) < 0.5, "after %.0f days" % s.sleep.gone); ok(took < 25.0, "in %.1f s" % took)
	ok(s.fire.lit, "the fire has burnt all the way"); ok(s.sleep.moved <= MillSleep.MOST, "not everything aboard has been carried off: %d" % s.sleep.moved); ok(s.voyage.kettle() == Vector3.ZERO and s.voyage.stands().length() > 10000.0, "the Kettle stands off her side"); ok(s.flags.has("cold"), "it is told of")
	var ice := s.kettle.ice.total(); ok(absf(ice - MillKettle.new().ice.total()) < ice * 0.001, "and she is as she was: %.0f kg" % ice)
	var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and u.voyage.here == "cold", "kept"); ok(u.course(1) == "" and u.voyage.bound == "yards", "from there she can go to either")


## Long strides and short ones come to the same.
func _strides() -> void:
	var a := lit(); var b := lit(); for s: MillSim in [a, b]: s.flags.board = true; s.course(2); pull(s)
	for k in 10 * 720: a.step(120.0)
	for k in int(10.0 * MillSleep.DAY / MillSleep.YEARS): b.step(MillSleep.YEARS)
	ok(absf(a.voyage.gone - b.voyage.gone) < 1e-6, "as far on"); ok(absf(a.wheels.kilojoules() - b.wheels.kilojoules()) < maxf(1.0, a.wheels.kilojoules() * 0.02), "the wheels hold as much: %.0f and %.0f MJ" % [a.wheels.kilojoules() / 1000.0, b.wheels.kilojoules() / 1000.0]); ok(a.fire.lit and b.fire.lit, "both burn")
	for k in MillFire.HOOPS: if absf(a.fire.cold[k] - b.fire.cold[k]) > 0.01: ok(false, "hoop %d differs" % k)
	ok(a.tripped == b.tripped, "and nothing has tripped in one only")


## The ringed planet is by the Shoal and the Yards. It is small from the Gate, and from the Cold and the Bright there is nothing of it to see.
func _leaves_the_planet() -> void:
	var v := MillVoyage.new(); var near := v.planet(); ok(near > 0.4, "it fills a good part of the sky at home: %.2f" % near)
	var at := func(from: String, to: String, gone: float) -> float: v.here = from; v.bound = to; v.plug = 1.0; v.gone = gone; return v.planet()
	ok(at.call("shoal", "yards", 0.5) == near, "and all the way to the Yards"); ok(at.call("shoal", "cold", 0.0001) > near * 0.95, "an hour out for the Cold it is as it was"); ok(at.call("shoal", "cold", 0.5) < 0.01, "half way it is gone: %.4f" % v.planet()); ok(at.call("cold", "shoal", 0.9999) > near * 0.95, "and it is there again when she comes home")
	var last := 1.0; for k in 50: var now: float = at.call("shoal", "cold", k / 50.0); if now > last: ok(false, "it grows as she leaves it"); last = now
	v = MillVoyage.new(); v.here = "cold"; v.bound = "cold"; ok(v.planet() == 0.0, "none of it at the Cold"); v.here = "bright"; v.bound = "bright"; ok(v.planet() == 0.0, "nor at the Bright"); v.here = "gate"; v.bound = "gate"; ok(v.planet() > 0.01 and v.planet() < 0.1, "a small thing from the Gate: %.3f" % v.planet())
