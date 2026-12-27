extends SceneTree
## The refinery that turns end over end: what things weigh in it, how they fall, and where they go when they are let go of. No pictures.
## godot --headless --path game -s tests/turn.gd
const DT := 1.0 / 60.0
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_weight(); _straight(); _falls(); _aims(); _slows(); _saves(); _far_away(); _heads()
	print("TURN %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func rel(x: float, y: float, z := 0.0) -> Vector3: return MillTurn.STILL + Vector3(x, y, z)


func _weight() -> void:
	var t := MillTurn.new(); ok(t.pull(MillTurn.STILL) == 0.0, "nothing weighs anything at the still point"); ok(absf(t.pull(rel(0, -MillTurn.LOW)) - 0.18) < 0.01, "a fifth of its weight in the furnace house: %.3f" % t.pull(rel(0, -MillTurn.LOW))); ok(absf(t.pull(rel(0, MillTurn.HIGH)) - 0.37) < 0.01, "and twice that in the homes")
	var last := -1.0; for k in 24: var now := t.pull(rel(0, -k * 5.0)); ok(now > last, "more the further down"); last = now
	ok(t.weight(rel(0, -100)).y < 0.0 and t.weight(rel(0, 100)).y > 0.0, "away from the middle, both ways"); ok(t.weight(rel(0, 0, 30)).length() < 0.0001, "along the line it turns about there is none"); ok(MillTurn.within(rel(0, -MillTurn.LOW)) and not MillTurn.within(Vector3(100, 138, 165)) and not MillTurn.within(Vector3.ZERO), "it is somewhere else than the ship")


## Seen from outside, whatever nobody holds goes straight on at one pace.
func _straight() -> void:
	for from: Vector3 in [rel(2, -90, 1), rel(-3, 40, 0), rel(1, -117, 4)]:
		var t := MillTurn.new(); var p := from; var v := Vector3(0.7, 1.9, -0.3); var a := t.outside(p, v)
		for k in 600: v = t.fall(v, p, DT); p += v * DT; t.step(DT)
		var b := t.outside(p, v); var want: Vector3 = a[0] + a[1] * 10.0; ok(b[0].distance_to(want) < 0.4, "straight on: %.2f m out after ten seconds" % b[0].distance_to(want)); ok(b[1].distance_to(a[1]) < 0.06, "and as fast: %.3f" % b[1].distance_to(a[1])); var back := t.inside(b[0], b[1]); ok(back[0].distance_to(p) < 0.01 and back[1].distance_to(v) < 0.01, "there and back again")


## From one landing to the next it is carried to the side, and always to the same one.
func _falls() -> void:
	for y: float in [-40.0, -80.0, -105.0]:
		var t := MillTurn.new(); var p := rel(0, y); var v := Vector3.ZERO; var s := 0.0
		while p.y > rel(0, y - 12.0).y and s < 30.0: v = t.fall(v, p, DT); p += v * DT; s += DT
		ok(p.x < MillTurn.STILL.x - 1.0, "from %d m it lands %.1f m to one side, in %.1f s at %.1f m/s" % [y, MillTurn.STILL.x - p.x, s, v.length()]); ok(v.length() < 6.5, "and no harder than can be stood")


## Let go at the right moment, what hung under the furnace house comes by the ship.
func _aims() -> void:
	var t := MillTurn.new(); var ship := Vector3(300, 0, 0); var best := t.due(ship, MillTurn.LOW); ok(best >= 0.0 and best < t.round_in(), "once in each turn: in %.1f s" % best); ok(t.misses(ship, MillTurn.LOW, best) < 0.5, "and then it hits: %.2f m" % t.misses(ship, MillTurn.LOW, best))
	var wide := 0.0; while t.misses(ship, MillTurn.LOW, best + wide) < 15.0: wide += 0.01
	ok(wide > 0.25 and wide < 0.60, "for so long either way it is good enough for the beam: %.2f s" % wide); ok(t.misses(ship, MillTurn.LOW, best + t.round_in() * 0.5) > 200.0, "half a turn late it goes the other way")


## The homes are the other way out, where up is down. One goes there as the same place told the other way round, so that feet are always low.
func _heads() -> void:
	var t := MillTurn.new(); t.step(7.0); var top := MillTurn.HEAD
	ok(MillTurn.top(top) and MillTurn.top(top - Vector3(0, 230, 0)) and not MillTurn.top(MillTurn.STILL) and not MillTurn.top(rel(3, -120, 9)) and not MillTurn.top(Vector3(24, 0, 40)), "which way round a place is told"); ok(MillTurn.middle(rel(1, -50)) == MillTurn.STILL and MillTurn.middle(top - Vector3(4, 90, 0)) == top, "and from which middle")
	ok(MillTurn.within(top - Vector3(8, 231, 5)) and not MillTurn.within(top - Vector3(0, 300, 0)) and MillTurn.somewhere(top - Vector3(8, 231, 5), MillWire.FAR), "all of it is part of the place")
	for p: Vector3 in [rel(2, 40, 1), rel(-3, 0.5, -4), top + Vector3(3, 12, 2)]:
		var q := MillTurn.other(p); ok(MillTurn.top(q) != MillTurn.top(p), "told the other way"); ok(MillTurn.other(q).distance_to(p) < 0.001, "and back"); ok(absf((q - MillTurn.middle(q)).y + (p - MillTurn.middle(p)).y) < 0.001, "what was over the middle is under it")
		var v := Vector3(0.4, 1.2, -0.7); var a := t.outside(p, v); var b := t.outside(q, MillTurn.OVER * v); ok(a[0].distance_to(b[0]) < 0.001 and a[1].distance_to(b[1]) < 0.001, "the same place to the ship, %s and %s" % [a[0], b[0]])
	var deck := top - Vector3(0, 231, 0); ok(absf(t.pull(deck) - 0.36) < 0.01, "a third of its weight and a bit: %.3f" % t.pull(deck)); ok(t.weight(deck).y < 0.0, "downwards"); ok(t.sideways(Vector3(0, -1, 0)).x < 0.0, "and what falls goes to the same side")
	var s := MillSim.new(); ok(absf(s.tender.pull(s, deck, 1.0) - t.pull(deck)) < 0.001 and s.tender.adrift(s, top - Vector3(0, 3, 0)) and s.tender.adrift(s, top + Vector3(0, 3, 0)), "and the ship's own reckoning has it so")


func _slows() -> void:
	var t := MillTurn.new(); var had := t.pull(rel(0, -100)); for k in 86400 / 60: t.brake(MillTurn.BEAM, 60.0)
	ok(t.fast < 0.0001, "the ship's beam stops it in a day: %.4f" % t.fast); ok(t.pull(rel(0, -100)) < had * 0.001 and t.round_in() == INF, "and nothing weighs anything"); t.brake(MillTurn.BEAM, 60.0); ok(t.fast == 0.0, "it is never sent the other way"); ok(t.due(Vector3(300, 0, 0), 117.0) < 0.0, "nor does anything fly off it")


func _saves() -> void:
	var t := MillTurn.new(); t.step(20.0); t.brake(4000.0, 3600.0); var d: Variant = JSON.parse_string(JSON.stringify(t.save())); ok(MillTurn.sound(d), "what it saves is sound"); var u := MillTurn.new(); u.restore(d); ok(absf(u.fast - t.fast) < 0.00001 and absf(u.angle - t.angle) < 0.0001, "and comes back")
	for bad: Variant in [null, {}, {"fast": "x", "angle": 0.0}, {"fast": NAN, "angle": 0.0}, []]: ok(not MillTurn.sound(bad), "not sound: %s" % [bad])
	u.restore({"fast": 90.0, "angle": 1e9}); ok(u.fast <= MillTurn.FAST and u.angle < TAU, "nor faster than it was found")


## What lies at Long Tom, and who stands there, is as good in a saved game and over the wire as what lies aboard. What lies nowhere is not.
func _far_away() -> void:
	var s := MillSim.new_game(); var n := s.add("CableCoil", rel(-4, -122)); s.me = {"at": rel(1, -122), "yaw": 0.5, "pitch": 0.1}; var u := MillSim.new(); ok(u.restore(JSON.parse_string(JSON.stringify(s.save()))), "a game saved at Long Tom comes back")
	ok(u.items.has(n) and u.items[n].at.distance_to(s.items[n].at) < 0.01, "with what lay there"); ok(MillWire.place(rel(-4, -122)) and MillWire.stands(Transform3D(Basis.IDENTITY, rel(0, 117))), "it can be told of over the wire")
	s.items[n].at = MillTurn.PLACE + Vector3(0, -233, 0); ok(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "and so does one saved with something on its way over")
	for p: Vector3 in [Vector3(1500, 0, 0), Vector3(-3000, 0, 0), Vector3(3000, 0, 3000), Vector3(9000, 0, 0)]:
		s.items[n].at = p; ok(not MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "but nothing lies at %s" % p); ok(not MillWire.place(p), "nor is it told of")
