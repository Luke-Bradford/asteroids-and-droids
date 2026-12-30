extends "res://tests/fire.gd"
## The ship goes somewhere: what keeps her, choosing a place, the plug, the days between, and what is there when she wakes. No pictures.
## godot --headless --path game -s tests/voyage.gd

func _initialize() -> void:
	_kept(); _choose(); _goes(); _sleeps_through(); _there(); _back(); _stays_put(); _keeps(); _hears(); _bright()
	print("VOYAGE %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## Everything done that hands can do, and the fire burning.
func lit() -> MillSim: var s := ready(); ok(s.lever("strike") == "", "it is lit"); run(s, 1.0); s.on.lance = false; s.intake.hung.clear(); s.events.clear(); return s
func pull(s: MillSim) -> String:
	for t in 200: var no := s.lock.turn(s, MillVoyage.WHEEL, 0.1); if no != "": return no
	return "never"
## Under way for the Yards.
func away() -> MillSim: var s := lit(); s.lever("strike"); pull(s); return s
func days(s: MillSim, n: float) -> void: for k in int(n * 144.0): s.step(600.0)


func _kept() -> void:
	var s := ready(); ok(s.voyage.holds(s) == "The fire is out.", "nothing goes without a fire: " + s.voyage.holds(s)); ok(s.course(1) != "", "nor is there anywhere to choose"); ok(pull(s) == "The fire is out.", "the plug says so too")
	s = lit(); ok(s.voyage.holds(s) == "She has nowhere to go.", "then a place is wanted"); ok(s.lever("strike") == "" and s.voyage.bound == "yards", "the desk that lit it is where it is chosen"); ok(s.voyage.holds(s) == "", "and nothing holds her: " + s.voyage.holds(s))
	s.on.lance = true; s.intake.fresh(); s.power.solve(s)
	if s.intake.cutting(s): ok(s.voyage.holds(s) == "The lance is cutting.", "a lance at work does: " + s.voyage.holds(s))
	s.on.lance = false; s.intake.bit([0.0, 1.0, 0.0, 0.0], Vector3(120, 5, 44)); ok(s.voyage.holds(s) == "Something is still on its way in.", "and what it has cut"); s.intake.hung.clear()
	s.me.at = Vector3(90, 5, 40); ok(s.voyage.holds(s) == s.leaves() and s.leaves() != "", "and whoever is out there"); s.me.at = MillTurn.STILL; ok(s.voyage.holds(s) != "", "however far"); s.me.at = Vector3(0, 8, 4)
	s.belt.go(1); ok(s.voyage.holds(s) == "She is on her way to a rock.", "one going at a time"); s.belt.bound = 0
	s.pot.where = MillPot.FLIES; ok(s.voyage.holds(s) == "The pot is still out there.", "nor is the pot left flying")


func _choose() -> void:
	var s := lit(); ok(s.voyage.here == "shoal" and s.voyage.bound == "shoal", "she lies at the Shoal"); ok(s.course(1) == "" and s.voyage.bound == "yards", "a place is chosen by its number"); ok(s.course(0) == "" and s.voyage.bound == "shoal", "and unchosen"); ok(s.course(9) != "" and s.course(-1) != "", "there are no others")
	s.lever("strike"); s.lever("strike"); ok(s.voyage.bound == "shoal", "the desk goes round them")


func _goes() -> void:
	var s := lit(); s.lever("strike"); var no := pull(s); ok(no == MillLock.DONE, "the plug opens by hand: " + no); ok(s.voyage.going() and said(s, "sails") and s.flags.has("sailed"), "and she goes"); ok(s.course(0) != "", "there is no changing her mind now")
	ok(s.voyage.off() < 1.0, "at first nobody would know: %.2f m" % s.voyage.off()); run(s, 60.0); var a := s.voyage.off(); ok(a > 1.2 and a < 2.4, "in a minute she has gone %.2f m" % a); run(s, 3540.0, 1.0); a = s.voyage.off(); ok(a > 5500.0 and a < 7200.0, "in an hour %.0f m" % a)
	ok(s.belt.middle(0).z > 5000.0, "and the rocks lie aft of her: %.0f" % s.belt.middle(0).z); s.on.lance = true; s.power.solve(s); ok(s.belt.along(MillIntake.SEAT, s.intake.way()).is_empty(), "none is before the lance"); ok(s.cast_off(1) != "", "and she sidles up to none"); ok(s.voyage.left() > 7.0 and s.voyage.left() < 7.6, "%.1f days to go" % s.voyage.left())


func _sleeps_through() -> void:
	var s := away(); ok(s.lie(0) == "", "it lies down"); ok(s.sleep.span == MillSleep.TILL and s.sleep.choices(s) > MillSleep.TILL, "and is offered to sleep until they are there"); ok(absf(s.sleep.lasts(s) - MillVoyage.DAYS) < 0.1, "which takes %.1f days" % s.sleep.lasts(s)); ok(s.doze() == "", "it sleeps")
	for k in 9000: if s.sleep.asleep: s.sleep.pass_by(s, 240.0)
	ok(not s.sleep.asleep and s.voyage.here == "yards" and not s.voyage.going(), "and wakes at the Yards"); ok(absf(s.sleep.gone - MillVoyage.DAYS) < 0.1, "after %.1f days" % s.sleep.gone); ok(s.sleep.why == MillVoyage.THERE, "and is told so: " + s.sleep.why); ok(s.sleep.says(s) != "", "the ship has something to say")


func _there() -> void:
	var s := away(); days(s, 8.0); ok(s.voyage.here == "yards" and s.voyage.bound == "yards", "she is there"); ok(s.voyage.plug == 0.0, "the plug has sprung shut"); ok(s.flags.has("yards") and said(s, "arrived"), "it is told of"); ok(s.fire.lit, "and the fire burns on")
	ok(s.belt.middle(0).length() > 20000.0, "no rock of the Shoal lies here"); ok(s.cast_off(1) != "" and s.cast_off(MillBelt.SHOAL) != "", "nor can she sidle to one"); s.on.lance = true; s.intake.fresh(); s.power.solve(s)
	var own := s.belt.at("yards"); ok(own >= MillBelt.SHOAL and s.belt.here == own and s.belt.lay == 0, "but the Yards have one of their own"); ok(s.belt.along(MillIntake.SEAT, s.intake.way()).get("rock", -1) == own, "and the lance is turned on it"); ok(MillBelt.berth(0) == s.belt.ship, "where she lay is remembered")
	ok(s.voyage.stands() == Vector3.ZERO, "Long Tom stands off her side"); ok(s.pot.sound(s.pot.save()), "and is as it was")


func _back() -> void:
	var s := away(); var n := s.add("Bars", MillTurn.STILL + Vector3(-4, -122, 0)); var lay: Vector3 = s.items[n].at; days(s, 8.0); s.lever("strike"); ok(s.voyage.bound == "shoal", "from there she can go home"); ok(pull(s) == MillLock.DONE and s.voyage.going(), "and goes"); run(s, 3600.0, 1.0)
	ok(s.voyage.stands().length() > 5000.0, "Long Tom falls behind"); days(s, 8.0); ok(s.voyage.here == "shoal" and s.belt.here == 0, "she is back"); ok(s.belt.middle(0).distance_to(-MillBelt.berth(0)) < 0.1, "the rock is where it was"); ok(s.items[n].where == "world" and s.items[n].at == lay, "and what lay at Long Tom lies there still")


## What was out on a rock stays by that rock.
func _stays_put() -> void:
	var s := lit(); var n := s.add("Bars", Vector3(100, 10, 44)); s.lever("strike"); pull(s); ok(s.items[n].where == "rock:0", "what is left out there stays by its rock: " + s.items[n].where); days(s, 8.0); s.lever("strike"); pull(s); days(s, 8.0); ok(s.items[n].where == "world" and s.items[n].at.distance_to(Vector3(100, 10, 44)) < 0.1, "and is there when she comes back")
	# What lies aboard another ship stays aboard her, wherever this one goes, and all of it can be kept.
	for there: Vector3 in [MillTurn.STILL + Vector3(-4, -122, 0), MillKettle.AT + Vector3(10, 0.3, -16), MillKettle.AT + Vector3(-110, 0.3, -16), MillParasol.AT + Vector3(30, 1, 3), MillGate.AT + Vector3(0, 0.3, 2)]:
		s = lit(); n = s.add("Bars", there); s.lever("strike"); pull(s); ok(s.voyage.going() and s.items[n].where == "world" and s.items[n].at == there, "what lies at %s stays there: %s at %s" % [there, s.items[n].where, s.items[n].at]); ok(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "and can be kept")
	# At the Bright there is no rock at all: what is out on the last of them stays out there, and what hangs by the ship can be kept.
	s = lit(); s.flags.m_green = true; s.picks.part(s); n = s.add("Bars", Vector3(100, 10, 44)); s.course(MillVoyage.PLACES.find(MillVoyage.INNER)); pull(s); s.voyage.gone = 0.9999999; run(s, 60.0); ok(s.voyage.here == MillVoyage.INNER, "she is at the Bright"); ok(s.items[n].where == "rock:0", "it is out there still: %s %s" % [s.items[n].where, s.items[n].at]); ok(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "and all can be kept")
	n = s.add("Bars", Vector3(100, 10, 44)); s.course(0); pull(s); ok(s.voyage.going() and s.items[n].at.length() < 200.0, "what is let go of there is not lost: %s" % s.items[n].at); ok(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "and can be kept")
	s = away(); run(s, 100.0); var went := s.voyage.gone; s.fire.cold[5] = 0.0; run(s, 1.0); ok(not s.fire.lit, "with a hoop warm the fire goes out"); went = s.voyage.gone; run(s, 1000.0, 1.0); ok(s.voyage.gone == went and s.voyage.going(), "and she is no nearer until it is lit")


func _keeps() -> void:
	var s := away(); days(s, 3.0); var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d), "half way there it is kept"); ok(u.voyage.going() and absf(u.voyage.gone - s.voyage.gone) < 0.0001 and u.voyage.bound == "yards", "and comes back"); ok(u.belt.middle(0).z > 10000.0, "with nothing beside her")
	days(u, 6.0); ok(u.voyage.here == "yards", "it gets there"); d.erase("voyage"); ok(MillSim.new().restore(d), "an older save, from before there was anywhere to go, is good")
	for bad: Variant in [null, {}, {"here": "home", "bound": "shoal", "gone": 0.0, "plug": 0.0}, {"here": "shoal", "bound": 3, "gone": 0.0, "plug": 0.0}, {"here": "shoal", "bound": "yards", "gone": NAN, "plug": 0.0}, {"here": "shoal", "bound": "yards", "gone": 0.0}]: ok(not MillVoyage.sound(bad), "not sound: %s" % [bad])
	var v := MillVoyage.new(); v.restore({"here": "shoal", "bound": "yards", "gone": 7.0, "plug": 9.0}); ok(v.gone <= 1.0 and v.plug <= 1.0, "nor further than there")


func _hears() -> void: ok(MillWire.NEWS.has("sails") and MillWire.NEWS.has("arrived") and MillWire.NEWS.has("course"), "a friend hears of it")


## The Bright: not known of until the bed at home is green, and then twenty months in from the Cold.
func _bright() -> void:
	var s := lit(); var k := MillVoyage.PLACES.find(MillVoyage.INNER); ok(k >= 0 and s.course(k) != "", "nobody knows of it yet"); s.flags[MillVoyage.KNOWN[MillVoyage.INNER]] = true; ok(s.course(k) == "" and s.voyage.bound == MillVoyage.INNER, "and then it can be chosen")
	ok(absf(MillVoyage.far("cold", "bright") / 7.03e11 - 1.0) < 0.01, "%.0f million km from the Cold" % (MillVoyage.far("cold", "bright") / 1.0e9)); var long := MillVoyage.days("cold", "bright"); ok(long > 600.0 and long < 660.0, "%.0f days" % long); ok(absf(MillVoyage.far("shoal", "cold") - MillVoyage.FAR_OUT) < 1.0e9 and MillVoyage.far("shoal", "yards") == MillVoyage.FAR, "the others are as far as they were")
	s.voyage.here = "cold"; ok(pull(s) == MillLock.DONE and s.voyage.going(), "she goes"); ok(s.lie(0) == "" and s.sleep.span == MillSleep.TILL and s.doze() == "", "and all of it can be slept through"); for n in 4000: if s.sleep.asleep: s.sleep.pass_by(s, 3600.0 * 24.0)
	ok(not s.sleep.asleep and s.voyage.here == "bright" and s.sleep.why == MillVoyage.THERE, "to wake there: %s, %.0f days" % [s.voyage.here, s.sleep.gone]); ok(s.voyage.parasol() == Vector3.ZERO and s.voyage.kettle().length() > 40000.0, "with the Parasol aft of her, and nothing else"); ok(s.aim()[0] != "", "and something to do: %s" % [s.aim()])
	var kept: Dictionary = JSON.parse_string(JSON.stringify(s.save())); ok(MillSim.new().restore(kept), "which is kept")
