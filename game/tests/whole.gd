extends "res://tests/voyage.gd"
## One game from the first waking to the last goodbye, by nothing but what the ship says it wants: whatever it asks for next is done, by the
## same verbs hands use, and it is saved and taken up again in between. It fails where the ship goes on asking for what has been done.
## godot --headless --path game -s tests/whole.gd   SAY=1 prints each thing it asks for
## WANDER=n plays it as somebody does who minds what they are told only now and then: off to anywhere they know of in between, another way for each n.
##
## Where somebody has to stand, look or fly is the plays' business. What only that sets is set here by `been`, and nothing else is.

const HOME := Vector3(0, 8, 4)
const DONE_WITH := "The garden wants water"
const TURNS := 160
## How often it may ask for one thing in one way before that is a dead end.
const PATIENCE := 4
var s: MillSim
var stands := HOME
var asked := {}
var order: Array[String] = []
var _t0 := 0


func _initialize() -> void:
	s = MillSim.new_game(); _t0 = Time.get_ticks_msec(); var on := true; var turn := 0
	var luck := RandomNumberGenerator.new(); var wander := OS.get_environment("WANDER"); luck.seed = int(wander)
	while on and turn < TURNS:
		turn += 1; if wander != "" and s.flags.has("lit") and luck.randf() < 0.3: _wanders(luck)
		on = _next()
	ok(s.aim()[0] == DONE_WITH, "it is played through: after %d turns it still wants %s" % [turn, s.aim()])
	ok(s.flags.has("gone") and s.forty.phase == MillForty.GONE, "and they are away")
	for place: String in MillVoyage.PLACES: ok(place == "shoal" or s.flags.has(place), "by way of " + place)
	print("WHOLE %d things asked for, %.0f days aboard, %.1f s" % [order.size(), s.sleep.days, (Time.get_ticks_msec() - _t0) / 1000.0])
	print("WHOLE %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## Do the next thing. No more to do, or no way on, and it is over.
func _next() -> bool:
	var a := s.aim(); if a[0] == DONE_WITH: return false
	var key := "%s / %s" % [a[0], a[1]]; asked[key] = asked.get(key, 0) + 1
	if order.is_empty() or order[-1] != a[0]: order.append(a[0])
	if OS.get_environment("SAY") != "": print("%5.0f d %5.1f s  %s" % [s.sleep.days, (Time.get_ticks_msec() - _t0) / 1000.0, key])
	if asked[key] > PATIENCE: ok(false, "no way on from: %s  (%s)" % [key, _how()]); return false
	var does := "_" + a[0].to_lower().replace(" ", "_").replace("'", "").replace("-", "_")
	if not has_method(does): ok(false, "nobody knows how to: %s" % key); return false
	call(does); go(1.0); _keeps_it(); return true


## Off somewhere for no reason, if anything lets her go.
func _wanders(luck: RandomNumberGenerator) -> void:
	var could := MillVoyage.PLACES.filter(func(place: String) -> bool: return place != s.voyage.here and s.voyage.knows(s, place)); if could.is_empty() or s.forty.phase in [MillForty.BOARDS, MillForty.WAITS, MillForty.GOES] or not s.fire.lit: return
	var place: String = could[luck.randi() % could.size()]; if OS.get_environment("SAY") != "": print("%5.0f d          off to %s, for no reason" % [s.sleep.days, place])
	sails(place); go(1.0); order.append("wandering to " + place); _keeps_it(); asked.clear()


func _how() -> String: return "fire %s, faults %s, holds '%s', at %s, wheels %s" % [s.fire.lit, s.fire.faults(s), s.voyage.holds(s), s.voyage.here, s.wheels.held]


## Put away and taken up again: what it wants is the same.
func _keeps_it() -> void:
	var was := s.aim(); var u := MillSim.new(); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save()))
	var good := u.restore(d); ok(good, "it can be kept after: %s, but for %s" % [order[-1], "" if good else _spoils(d)]); if not good: return
	if OS.has_environment("KEEP"): var f := FileAccess.open("%s/%02d.save" % [OS.get_environment("KEEP"), order.size()], FileAccess.WRITE); f.store_string(JSON.stringify(d)); f.close()
	s = u; s.about.assign([stands]); s.me.at = HOME; go(0.2); ok(s.aim()[0] == was[0], "the same after a rest: %s, and then %s" % [was, s.aim()])


## What of all that was put away is not believed: each part of it, and each thing, is tried in a game that is otherwise new.
func _spoils(d: Dictionary) -> String:
	var new: Dictionary = JSON.parse_string(JSON.stringify(MillSim.new_game().save())); var out := ""
	for part: String in d:
		if part == "items": continue
		var one := new.duplicate(); one[part] = d[part]; one.cables = d.cables; if not MillSim.new().restore(one): out += "%s %s  " % [part, JSON.stringify(d[part]).left(300)]
	for n: String in d.items: var one := new.duplicate(); one.items = {n: d.items[n]}; if not MillSim.new().restore(one): out += "%s: %s  " % [n, JSON.stringify(d.items[n]).left(300)]
	return out


# --- hands ------------------------------------------------------------------------------------------

## So long gone by, awake, or until it is so.
func go(seconds: float, till := Callable(), dt := 0.1) -> bool:
	var t := 0.0
	while t < seconds:
		if till.is_valid() and till.call(): return true
		s.about.assign([stands]); s.step(dt); t += dt
	return till.is_valid() and till.call()
func stand(p: Vector3) -> void: stands = p; s.about.assign([p])
## What only somebody being somewhere tells the ship.
func been(what: String) -> void: s.flags[what] = true
func so(no: String, what: String) -> void: if no != "": ok(false, "%s: %s" % [what, no])
func turn_on(id: String) -> void: if not s.on[id]: so(s.lever(id), "the lever of " + id); go(0.3)
func turn_off(id: String) -> void: if s.on[id]: s.lever(id); go(0.3)
func cable(a: String, b: String) -> void: join(s, a, b); go(0.3)
func lying(kind: String) -> int:
	for n: int in s.items: if s.items[n].kind == kind and s.items[n].where == "world": return n
	return -1
## Out of whatever holds it, and into the hand.
func loose(n: int) -> int:
	if s.items[n].where != "world": so(s.haul(n) if s.heavy(n) and not s.adrift(n) else s.take(n), "take " + s.called(n))
	return n
## One of these: from the floor, or made by the ship, out of what is lying about.
func have(kind: String) -> int:
	var n := lying(kind); if n >= 0: return n
	while not s.affords(kind) and _grinds(): pass
	so(s.make(kind), "make a " + kind); go(60.0, func() -> bool: return s.in_place("tray_out") >= 0); n = s.in_place("tray_out"); if n < 0: ok(false, "the ship made no " + kind); return s.add(kind, Vector3.ZERO)
	return loose(n)
func _grinds() -> bool:
	var was: bool = s.on.grinder; turn_on("grinder"); var done := false
	for n: int in s.items: if s.items[n].where == "world" and (s.items[n].kind as String).begins_with("Junk") and s.grind(n): done = true; break
	if not was: turn_off("grinder")
	return done
func fits(id: String, kind: String) -> void: so(s.fit(id, have(kind)), "%s to %s" % [kind, id])
func winds(k: int) -> void:
	var no := ""; var t := 0.0
	while no == "" and t < 60.0: no = s.lock.turn(s, k, 0.1); t += 0.1; go(0.1)
	if no not in [MillLock.DONE, MillWheels.DRAWN, "It is shut.", "It is open to the dark."]: ok(false, "wheel %d: %s" % [k, no])
## The wheel that winds this.
func winds_it(what: int) -> void: winds(range(MillLock.WHEELS.size()).filter(func(k: int) -> bool: return MillLock.WHEELS[k][2] == what)[0])
func hush() -> void: for id in MillStory.LOUD: turn_off(id)
## Lie down there, and sleep it out.
func sleeps(stall := 0, span := -1) -> void:
	so(s.lie(stall), "lie down"); if span >= 0: s.span_to(span)
	so(s.doze(), "sleep")
	for k in 20000: if s.sleep.asleep: s.about.assign([stands]); s.sleep.pass_by(s, s.sleep.bit(s))
	if s.sleep.asleep: ok(false, "it never woke")
	s.rise()
func sails(place: String) -> void:
	stand(HOME); hush(); go(120.0, func() -> bool: return s.intake.hung.is_empty()); so(s.course(MillVoyage.PLACES.find(place)), "a course for " + place); winds_it(MillVoyage.PLUG)
	for k in 8: if s.voyage.going() and s.fire.lit: sleeps()
	if s.voyage.here != place: ok(false, "she never came to %s: %s" % [place, _how()])


# --- the works --------------------------------------------------------------------------------------

func _get_some_light() -> void: so(s.plug(0, 1, "balcony", 0), "the loose plug")
func _light_the_balcony() -> void: _get_some_light()
func _start_the_generator() -> void:
	for k in 2: if s.fuel_in(k) < 0 and lying("Canister") >= 0: so(s.fit("pilot", lying("Canister")), "a canister")
	turn_on("pilot")
func _feed_the_ship() -> void: cable("pilot", "grinder"); turn_on("grinder"); ok(_grinds(), "something goes in")
func _light_the_hall() -> void: cable("grinder", "printer"); fits("hall", "PartFuse"); cable("printer", "hall"); turn_on("hall")
func _find_your_cutter() -> void: ok(s.rearm(have("PartArm")), "it goes back on")
func _something_is_alive_under_the_wreck() -> void: been("hauler")
func _start_mill_1() -> void:
	fits("drive", "PartRelay"); fits("coolant", "Grip"); turn_off("grinder"); turn_off("hall"); cable("pilot", "coolant"); cable("coolant", "drive"); turn_on("coolant"); s.valves.assign([4.0, 2.0, 0.0])
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: so(s.plug(1 + k, 1, "ring", k), "a lead")
	go(12.0); turn_on("drive"); go(120.0, func() -> bool: return s.flags.has("mill"))
func _let_the_ship_eat() -> void:
	cable("post5", "lance"); cable("post5", "intake"); turn_on("lance"); turn_on("intake"); s.intake.bit([0.0, 1.0, 0.0, 0.0], Vector3(120, 5, 44)); go(240.0, func() -> bool: return s.flags.has("fed"))
func _open_the_far_door() -> void:
	for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	cable("post3", "blast"); turn_on("blast"); go(60.0, func() -> bool: return s.flags.has("open"))
func _see_who_lived_here() -> void: cable("post4", "commons")


# --- the garden, and out ---------------------------------------------------------------------------

func _look_around() -> void: been("shoot")
func _see_how_they_lived() -> void: been("row")
func _see_what_is_past_the_garden() -> void: been("door")
func _stop_the_works() -> void: hush()
func _put_out_the_lights() -> void: turn_off("commons")
func _keep_still() -> void: ok(s.story.may_come(s), "it may come"); s.story.end(s)
func _go_outside() -> void: been("rock")
func _see_how_far_they_got() -> void: s.flags.gap = true
func _find_a_better_rock() -> void: so(s.cast_off(1), "another rock"); go(900.0, func() -> bool: return s.flags.has("moved"), 0.5)
func _something_out_there_still_runs() -> void: been("dray")
## With her floor off, nothing in her weighs anything.
func _bring_it_home() -> void: turn_off("dray"); var n := loose(s.in_place(MillTender.seat("dray"))); so(s.fit("cradle", n), "her plant to the cradle")
func _put_something_by() -> void: winds_it(MillWheels.HATCH); been("under")
func _wake_the_wheels() -> void:
	if not s.working("bearings"): cable("cradle", "bearings"); turn_on("bearings")
	go(120.0, func() -> bool: return s.wheels.up)
	for k in 3:
		var n := s.wheels.load_on(s, k)
		while n >= 0: s.items[n].at = Vector3(6.5, -8.5, 137.0); n = s.wheels.load_on(s, k)
		winds_it(MillWheels.STOP + k)
	turn_on("wheels")
func _see_what_they_were_for() -> void: been("gallery")
func _light_the_long_fire() -> void:
	if not s.working("chill"): cable("post6", "chill"); turn_on("chill")
	if s.lacks("lead") != "": fits("lead", "PartLead")
	if s.lacks("coldline") != "": fits("coldline", "PartPipe")
	if s.fire.cover < 1.0: winds_it(MillFire.COVER)
	if s.fire.vent < 1.0: winds_it(MillFire.VENT)
	go(240.0, s.fire.empty); if not s.fire.faults(s).is_empty(): _fill_the_wheels()
	if s.fire.faults(s).is_empty(): turn_on_fire()
func turn_on_fire() -> void: so(s.lever("strike"), "strike it"); go(2.0)
func _fill_the_wheels() -> void: hush(); sleeps(0, 1)
func _light_the_long_fire_again() -> void: _light_the_long_fire()
func _sleep() -> void: sleeps()


# --- the Yards -------------------------------------------------------------------------------------

func _find_who_is_left() -> void: sails("yards")
func _get_aboard_long_tom() -> void: been("aboard")
func _bring_its_heart_home() -> void:
	turn_on("intake"); var p := s.pot
	if p.where == MillPot.SEAT:
		so(s.hook_on(), "the hook"); for k in MillPot.JAWS: while p.held(k): p.saw(s, k, 0.1)
		cable("suns", "winch")
	while p.where == MillPot.ROPE and p.high < MillPot.TOP and s.time < 1.0e12:
		if not go(3600.0, func() -> bool: return s.live("winch")): break # the cells look away from the sun for a while of each turn
		so(s.winch(2), "wind it up"); var was := p.high; go(1800.0, func() -> bool: return p.stuck != "" or p.high >= MillPot.TOP)
		for k in MillPot.BENT.size(): if p.stuck != "" and absf(MillPot.rim(p.high) - MillPot.BENT[k]) < 0.5: while p.bent[k] < 1.0: p.shear(s, k, 0.1)
		if p.high <= was and p.stuck == "": break
	so(s.hook_off(), "let it go"); go(600.0, func() -> bool: return p.where == MillPot.HOME)
func _go_back_to_long_tom() -> void: sails("yards")
func _ask_after_them() -> void: sails("yards")
func _cast_something() -> void: so(s.cast("beam"), "cast a beam"); go(1200.0, func() -> bool: return s.flags.has("cast"))
func _see_who_lived_there() -> void: been("board")


# --- the Cold --------------------------------------------------------------------------------------

func _follow_the_boats() -> void: sails("cold")
func aboard(at: Vector3) -> void: stand(MillKettle.AT + at); go(1.0)
func _get_aboard_the_kettle() -> void:
	if not s.wears(MillMap.COAT): so(s.wear(have("PartCoat")), "a coat")
	aboard(MillKettle.PORCH)
func _get_in() -> void: aboard(Vector3(0, 0, -15))
func _see_whose_lamp_that_is() -> void:
	var f := s.kettle.floe; var at := MillFloe.middle(MillFloe.number(MillFloe.HOLDS[0]))
	for k in 20000:
		if not range(f.full.size()).any(func(n: int) -> bool: return f.full[n] == 1 and MillFloe.holds(n)): break
		s.kettle.hew(s, f.nearest(at), 0.5)
	go(30.0, func() -> bool: return s.kettle.fellow.free)
func _clear_her_ways() -> void:
	aboard(Vector3(40, 0, -16)); aboard(Vector3(50, 0, -16)); for k in 2: if not s.kettle.aft.ways[k]: s.tap(k)
	winds_it(MillAft.WINDS_GATE); for k in MillAft.LEAVES: winds_it(MillAft.WINDS_LEAF + k)
	sleeps(MillSleep.HERS, MillSleep.TILL)
func _take_home_what_was_left() -> void:
	stand(HOME); var n := loose(s.in_place(MillGarden.KEPT)); s.items[n].at = MillGarden.MIDDLE + Vector3(3, 1, 0); so(s.sow(n), "sow it")
func _go_back_to_the_kettle() -> void: sails("cold")
func _sow_what_they_left() -> void: _take_home_what_was_left()
func _water_the_bed() -> void:
	var n := lying(MillFloe.BLOCK); if n < 0: ok(false, "there is no ice to be had"); return
	s.items[n].at = MillGarden.MIDDLE + Vector3(3, 0.5, 0); go(MillGarden.MELTS + 5.0)
func _let_it_grow() -> void: turn_on("commons"); sleeps(MillSleep.CHAIRS, MillSleep.GREEN)


# --- the Bright ------------------------------------------------------------------------------------

func _look_into_that_light() -> void: sails("bright")
func _get_aboard_the_parasol() -> void: stand(MillParasol.AT + MillParasol.PORCH); go(1.0)
## How light is sent there is the business of tests/glare.gd and tests/sitter.gd, and of a play.
func _get_in_at_the_ward() -> void: s.parasol.door = 1.0
func _see_to_whoever_is_at_the_last_bed() -> void: var light: Array[float] = [2500.0, 0.0, 0.0, 0.0]; for k in 40000: if not s.parasol.sitter.awake: s.parasol.sitter.step(light, 0.1)
func _take_it_home() -> void:
	var n := s.parasol.nurse; stand(n.at + Vector3(-0.6, 0, 1.0)); go(60.0, func() -> bool: return n.what == MillNurse.HOLDS)
	stand(HOME); go(MillNurse.OVER + 5.0, func() -> bool: return n.home)
func _let_it_knock() -> void: hush(); turn_on("commons"); go(400.0, func() -> bool: return s.flags.has("nurse")); _they_look()
func _go_back_to_the_parasol() -> void: sails("bright")


# --- the door --------------------------------------------------------------------------------------

## One look a knock: the lamp, the quiet, a day and a night.
func _they_look() -> void:
	for k in 6:
		if s.forty.trust >= MillForty.SLIP: return
		if s.forty.trust == MillForty.LOWER: sleeps(0, 0)
		go(400.0, func() -> bool: return s.forty.trust >= MillForty.LOWER and s.parasol.nurse.what == MillNurse.STAYS and s.forty.stood < 86400.0 or s.forty.trust >= MillForty.SLIP, 0.25)
func _answer_them() -> void:
	stand(MillGarden.MIDDLE + Vector3(MillGarden.SHOOT.x, 0, MillGarden.SHOOT.y) * 1.8); s.events.clear(); so(s.pick(), "a leaf"); if s.events.is_empty(): return
	var leaf: int = s.events.back().item; stand(MillForty.DOOR + Vector3(1.5, 0, -2.5)); s.items[leaf].at = MillForty.DOOR + Vector3(0.2, 1.3, -0.9); go(120.0, s.forty.opened)
func _sit_with_them() -> void: sleeps(MillSleep.SITS)
func _give_them_time() -> void: stand(HOME); sleeps(0, 1)


# --- the Gate --------------------------------------------------------------------------------------

func _answer_the_call() -> void: sails("gate")
func _go_back_to_the_turnstile() -> void: sails("gate")
func _go_back_to_the_gate() -> void: sails("gate")
func _get_over_to_the_turnstile() -> void: stand(MillGate.AT + Vector3(0, 0, 2)); go(1.0)
func _see_what_ails_the_ring() -> void:
	var r := s.gate.ring; for k in 6000: if not r.out(): stand(MillGate.AT + r.plate() + Vector3(-0.7, -0.7, 0)); s.lean(); s.step(0.1)
func _let_it_go_cold() -> void: stand(HOME); sleeps(0, 1)
func _see_to_the_strap() -> void: stand(MillGate.AT + MillRing.CLAMP + Vector3(0, -0.4, 1.0)); so(s.unstrap(), "the strap")
func _the_ring_is_whole() -> void:
	stand(HOME); hush(); turn_on("commons")
	if s.forty.trust < MillForty.SLIP: _they_look()
	else: _answer_them()
func _put_back_what_was_hers() -> void: stand(HOME); var n := loose(s.in_place(MillTender.seat("cradle"))); so(s.fit("dray", n), "her plant to its seat")
func _let_them_go() -> void: stand(HOME); go(600.0, func() -> bool: return s.forty.phase in [MillForty.WAITS, MillForty.GOES])
func _give_the_ring_what_she_has() -> void:
	for k in 2: s.sleeve.hoops[k] = MillRing.post(k); s.sleeve.set_[k] = true
	go(MillForty.WIDENS + 30.0, func() -> bool: return s.forty.phase == MillForty.GOES)
func _watch() -> void: go(600.0, func() -> bool: return s.forty.phase == MillForty.GONE)
