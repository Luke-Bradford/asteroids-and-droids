extends SceneTree
## The tender on her line: getting there, getting in, and what her plant is good for. No pictures.
## godot --headless --path game -s tests/tender.gd
const DT := 0.05
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_line(); _pull(); _hatch(); _plant(); _guided(); _weights(); _home(); _saves(); _tells()
	print("TENDER %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func ticker(s: MillSim) -> int: return s.in_place(MillTender.seat("dray"))


func _line() -> void:
	var long := 0.0; for k in 324: long += MillTender.line(k * 0.5).distance_to(MillTender.line(k * 0.5 + 0.5))
	ok(absf(long - MillTender.LONG) < 1.5, "a metre along the line is a metre: %.1f" % long)
	ok(MillTender.line(0.0) == MillTender.FROM and MillTender.line(MillTender.LONG).distance_to(MillTender.AT + MillTender.CLEAT) < 0.001, "from the ship to her")
	var worst := 0.0; for k in 81: worst = maxf(worst, absf(MillTender.nearest(MillTender.line(k * 2.0) + Vector3(0.2, 0.0, -0.2)) - k * 2.0))
	ok(worst < 0.4, "the nearest place on it is found: %.2f" % worst)
	ok(range(80).all(func(k: int) -> bool: return MillTender.heard(MillTender.line(k * 2.0))) and MillTender.heard(MillTender.AT), "heard all the way"); ok(not MillTender.heard(MillTender.line(80.0) + Vector3(30, 0, 0)), "but not far off it")


func _pull() -> void:
	var s := MillSim.new_game(); var t := s.tender; var hold := MillTender.AT + Vector3(0, 1, 0)
	ok(t.pull(s, Vector3(20, 0, 40), 1.0) == 1.0, "things fall in the ship"); ok(t.pull(s, Vector3(25, 0, 40), 1.0) == 0.0 and t.pull(s, Vector3(40, 20, 120), 1.0) == 0.0, "and nowhere out of her")
	ok(t.pull(s, hold, 0.42) == MillTender.PULL, "her own floor pulls a little"); ok(not t.adrift(s, hold) and t.adrift(s, MillTender.line(80.0)) and not t.adrift(s, Vector3(0, 0, 40)), "adrift is only outside")
	ok(s.lever("dray") == "" and t.pull(s, hold, 0.42) == 0.0 and t.adrift(s, hold), "until it is switched off"); ok(t.alive(s), "which leaves her lights on"); ok(s.lever("dray") == "" and not t.adrift(s, hold), "and on again")


func _hatch() -> void:
	var s := MillSim.new_game(); ok(s.tender.hatch == 0.0, "left shut"); var k := MillTender.WHEEL; ok(MillLock.WHEELS[k][2] == 2, "her wheel is the last"); ok(MillTender.HULL.grow(0.5).has_point(MillLock.grip(k) - MillTender.AT), "and is on her")
	var t := 0.0; while t < 60.0 and s.lock.turn(s, k, DT) == "": t += DT
	ok(absf(t - MillTender.OPENS) < 0.2 and s.tender.hatch == 1.0, "wound open in %.1f s" % t); ok(s.lock.turn(s, k, DT) == MillLock.DONE, "and no further"); ok(s.lock.wound == MillLock.SHUT, "the ship's own lock never moved")


func _plant() -> void:
	var s := MillSim.new_game(); var n := ticker(s); ok(n >= 0 and s.items[n].kind == "Ticker", "it is in its seat"); ok(s.weight(n) > MillMap.LIFTS, "too heavy to lift"); ok(s.gives("cradle") == 0.0, "and nothing at home yet")
	ok(s.take(n) != "", "nobody lifts it"); ok(s.haul(n) == "" and s.items[n].where == "world", "a walker draws it"); ok(not s.tender.alive(s) and s.tender.pull(s, MillTender.AT, 0.42) == 0.0, "and she dies"); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "drawn"), "and it is told")
	ok(s.lever("dray") != "" or not s.tender.holds(s), "her switch does nothing then")
	ok(s.fit("dray", n) == "" and s.tender.alive(s), "it can be put back"); s.haul(n); ok(s.fit("cradle", n) == "" and s.gives("cradle") == MillTender.GIVES, "or taken home"); ok(s.live("cradle"), "where there is power at once")
	ok(s.fit("cradle", s.add("Canister", Vector3.ZERO)) != "", "nothing else goes there"); var two := s.add("Ticker", Vector3.ZERO); ok(s.fit("cradle", two) != "", "nor a second"); ok(s.items[two].where == "world", "which stays in the hand")
	ok(not s.grind(two), "a still grinder leaves it"); s.on.grinder = true; ok(s.uncuttable(two) != "", "no torch near it")


## Hands on the rim of a way through draw a floating body to the middle of it.
func _guided() -> void:
	for w: Array in MillTender.WAYS:
		var way: Vector3 = w[1]; var mid: Vector3 = MillTender.AT + w[0]; var side := way.cross(Vector3.UP).normalized()
		for q: Vector3 in [side * 0.5, -side * 0.5, Vector3.UP * 0.4]:
			var to := MillTender.guided(mid - way * 0.8 + q, way); ok(to.dot(q) < 0.0 and absf(to.dot(way)) < 0.001, "drawn in from %s" % q); ok(MillTender.guided(mid + way * 0.8 + q, -way).dot(q) < 0.0, "and coming back")
		ok(MillTender.guided(mid, way).length() < 0.001, "not in the middle"); ok(MillTender.guided(mid + side * 0.5, side) == Vector3.ZERO, "nor going by"); ok(MillTender.guided(mid + side * 0.5, way * 0.05) == Vector3.ZERO, "nor at rest"); ok(MillTender.guided(mid - way * 3.0 + side * 0.5, way) == Vector3.ZERO, "nor from far off")


func _weights() -> void:
	var s := MillSim.new_game(); var n := ticker(s); s.shape = "climber"; ok(s.haul(n) != "", "too much for a climber while her floor pulls"); s.lever("dray"); ok(s.haul(n) == "", "but not once it does not")
	s = MillSim.new_game(); s.shape = "climber"; var box := s.add("JunkRack", MillTender.AT + Vector3(0, 1, 0)); ok(s.take(box) != "", "nor a rack"); s.lever("dray"); ok(s.take(box) == "", "until it floats"); var home := s.add("JunkRack", Vector3(0, 0, 40)); ok(s.take(home) != "", "at home it is as heavy as ever")
	var load_ := s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "Pallet"); ok(load_.size() == 3 and load_.all(func(i: Dictionary) -> bool: return MillTender.aboard(i.at)), "her load is aboard")


## It lights the garden with nothing else running, through one cable.
func _home() -> void:
	var s := MillSim.new_game(); var n := ticker(s); s.haul(n); s.fit("cradle", n); ok(not s.working("commons"), "dark till it is joined"); var c := s.new_cable("power", MillMap.CABLE)
	ok(s.plug(c, 0, "cradle", 0) == "" and s.plug(c, 1, "commons", 0) == "", "one cable"); s.step(DT); ok(s.working("commons") and s.sag("commons") == 0.0, "lights the whole garden"); ok(MillMap.port("cradle", 0).origin.distance_to(MillMap.port("commons", 0).origin) < MillMap.CABLE - 1.0, "and reaches")
	for k in 4000: s.step(1.0)
	ok(s.working("commons") and s.gives("cradle") == MillTender.GIVES, "an hour on it burns nothing")


func _saves() -> void:
	var s := MillSim.new_game(); s.tender.hatch = 0.6; var n := ticker(s); s.haul(n); s.fit("cradle", n); var d: Dictionary = str_to_var(var_to_str(s.save())); var b := MillSim.new(); ok(b.restore(d), "it is taken up again"); ok(b.tender.hatch == 0.6 and b.gives("cradle") == MillTender.GIVES, "as it was")
	for bad: Array in [["tender", "x"], ["tender", NAN], ["tender", null]]: var e := d.duplicate(true); e[bad[0]] = bad[1]; ok(not MillSim.new().restore(e), "a hatch that is %s is refused" % [bad[1]])
	var f := d.duplicate(true); f.tender = 9.0; var g := MillSim.new(); ok(g.restore(f) and g.tender.hatch == 1.0, "one wider than wide is only open")
	for id: String in d.items: if d.items[id].kind == "Ticker":
		var e := d.duplicate(true); e.items[id].where = "seat:bridge"; ok(not MillSim.new().restore(e), "no such seat"); e.items[id].where = "seat:cradle"; e.items[id].kind = "JunkFan"; ok(not MillSim.new().restore(e), "nor a fan in it")


func _tells() -> void:
	var s := MillSim.new_game(); var n := ticker(s); ok(MillWire.may_ask("fit", ["cradle", n], s) and MillWire.may_ask("haul", [n], s) and MillWire.may_ask("lever", ["dray"], s), "a mate may ask for all of it")
	s.events.clear(); s.haul(n); s.fit("cradle", n); s.tender.hatch = 0.999; s.tender.wind(s, DT); var heard := MillWire.news(s.events, s).map(func(e: Dictionary) -> String: return e.what); ok(heard == ["drawn", "fit", "hatch"], "and hears of it: %s" % [heard])
