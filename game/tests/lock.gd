extends SceneTree
## The crew's lock and the wheel on their side of the great door. No pictures.
## godot --headless --path game -s tests/lock.gd
const DT := 0.05
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_wheels(); _hands(); _through(); _never_both(); _stops_anywhere(); _blocked(); _great_door(); _saves(); _tells()
	print("LOCK %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## Wind until it says no, or for so long. Seconds it took.
func wind(s: MillSim, k: int, most := 60.0) -> float:
	var t := 0.0
	while t < most and s.lock.turn(s, k, DT) == "": t += DT
	return t


func _wheels() -> void:
	ok(MillLock.WHEELS.size() == 27, "five wheels, the tender's, four for the wheels under the garden, two for the fire, one at Long Tom, one on the aft plug and thirteen aboard the Kettle"); var outer := MillLock.WHEELS.filter(func(w: Array) -> bool: return w[2] == -1); var inner := MillLock.WHEELS.filter(func(w: Array) -> bool: return w[2] == 1)
	ok(outer.size() == 2 and inner.size() == 2, "one each side of each door")
	for k in 5: ok(MillLock.grip(k).y > 0.9 and MillLock.grip(k).y < 1.3, "wheel %d is at a hand's height" % k)


## Hand over hand: neither ever comes across the other, and the wheel is never left with no hand on it.
func _hands() -> void:
	var held := 0; var least := INF; var slip := 0.0; var jump := 0.0; var bare := 0; var n := 2400; var step := 6.0 / n
	for way: float in [1.0, -1.0]:
		var was: Array[Vector2] = [MillArms.over(0.0, -1.0), MillArms.over(0.0, 1.0)]
		for k in range(1, n):
			var on := 0
			for j in 2:
				var side := j * 2.0 - 1.0; var h := MillArms.over(way * k * step, side); least = minf(least, cos(h.x) * side); var went := wrapf(h.x - was[j].x, -PI, PI); jump = maxf(jump, absf(went)); on += int(h.y == 0.0)
				if h.y == 0.0 and was[j].y == 0.0: slip = maxf(slip, absf(went + way * step * TAU)); held += 1
				was[j] = h
			bare += int(on == 0)
	ok(least > 0.4, "each hand keeps to its own side: %.2f" % least); ok(bare == 0, "one of them always has hold"); ok(slip < 0.0001 and held > n, "and goes round with the rim: %.5f" % slip); ok(jump < 0.06, "neither jumps: %.3f" % jump)


func _through() -> void:
	var s := MillSim.new_game(); var l := s.lock; ok(l.outer() == 0.0 and l.inner() == 0.0 and l.air() == 1.0, "left shut, with the air in")
	ok(s.gives("pilot") == 0.0, "with no power in the ship"); var t := wind(s, 0); ok(l.outer() == 1.0 and l.inner() == 0.0 and l.air() == 0.0, "from outside it opens: %.1f s" % t); ok(t > 5.0 and t < 12.0, "slowly, by hand: %.1f" % t)
	ok(l.turn(s, 0, DT) != "", "and goes no further"); t = wind(s, 2); ok(l.inner() == 1.0 and l.outer() == 0.0 and l.air() == 1.0, "and through to the garden"); ok(absf(t - MillLock.TAKES) < 0.2, "in %.1f s" % t); s.flags.rock = true; l.wound = -1.0; t = wind(s, 2); ok(absf(t - MillLock.TAKES / MillLock.EASED) < 0.2, "and the grease once worked through, in %.1f s" % t); s.flags.erase("rock")
	wind(s, 1); ok(l.outer() == 1.0, "back out by the other wheel"); wind(s, 3); ok(l.inner() == 1.0, "and somebody in the garden can bring it in")


func _never_both() -> void:
	var l := MillLock.new(); var worst := 0.0; var leaks := 0
	for k in 401: l.wound = -1.0 + k / 200.0; worst = maxf(worst, minf(l.outer(), l.inner())); leaks += int(l.outer() > 0.0 and l.air() > 0.0) + int(l.inner() > 0.0 and l.air() < 1.0)
	ok(worst == 0.0, "never both open"); ok(leaks == 0, "no door moves against the air")


func _stops_anywhere() -> void:
	var s := MillSim.new_game(); wind(s, 0, 7.0); var was := s.lock.wound; ok(s.lock.outer() > 0.0 and s.lock.outer() < 1.0, "half open"); for k in 100: s.step(0.1)
	ok(s.lock.wound == was, "let go, it stays where it was left")


func _blocked() -> void:
	var s := MillSim.new_game(); wind(s, 0); s.lock.blocked[0] = true; ok(s.lock.turn(s, 2, DT) != "" and s.lock.outer() == 1.0, "it does not shut on anybody"); s.lock.blocked[0] = false; ok(s.lock.turn(s, 2, DT) == "", "once they are clear, it does")
	wind(s, 2); s.lock.blocked[1] = true; ok(s.lock.turn(s, 0, DT) != "", "nor does the other"); s.lock.blocked = [true, false]; ok(s.lock.turn(s, 0, DT) == "", "but only its own doorway counts")


func _great_door() -> void:
	var s := MillSim.new_game(); ok(s.lock.turn(s, 4, DT) != "" and s.open == 0.0, "the sled holds it"); for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	s.events.clear(); var t := wind(s, 4); ok(s.open == 1.0 and s.flags.has("open"), "clear, it winds open with no power"); ok(t > 25.0, "it is a great deal of winding: %.0f s" % t); ok(s.events.filter(func(e: Dictionary) -> bool: return e.what == "opened").size() == 1, "told once")
	ok(s.lock.turn(s, 4, DT) != "", "and is left alone"); ok(s.lock.wound == MillLock.SHUT, "the lock is not on that shaft")


func _saves() -> void:
	var s := MillSim.new_game(); wind(s, 0, 6.0); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new(); ok(b.restore(d), "saved and taken up"); ok(absf(b.lock.wound - s.lock.wound) < 0.001, "as it was left")
	for bad: Variant in ["open", null, [], NAN, INF]: var c := d.duplicate(true); c.lock = bad; ok(not MillSim.new().restore(c), "refused: %s" % [bad])
	var far := d.duplicate(true); far.lock = 40.0; var f := MillSim.new(); ok(f.restore(far) and f.lock.wound == 1.0, "too far is as far as it goes"); far.erase("lock"); ok(not MillSim.new().restore(far), "and it has to be there")


func _tells() -> void:
	var s := MillSim.new_game(); s.flags.gap = true; s.flags.crewlock = true; s.step(0.1); var said := s.events.filter(func(e: Dictionary) -> bool: return e.what == "remember").map(func(e: Dictionary) -> String: return e.text)
	ok(said == [MillStory.LINES.gap, MillStory.LINES.crewlock], "the ship has a word for both: %s" % [said])
	s = MillSim.new_game(); for f: String in ["balcony", "ground", "hall", "hauler", "mill", "fed"]: s.flags[f] = true
	s.fit("pilot", s.add("Canister", Vector3.ZERO)); s.lever("pilot"); ok(s.aim()[0] == "Open the far door", "what is wanted"); var before := s.aim()[1]; s.flags.crewlock = true; ok(s.aim()[1] != before, "and from their side, another word for it")
