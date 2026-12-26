extends SceneTree
## The line a droid takes with it: off the reel, across, made fast, and home again. No pictures.
## godot --headless --path game -s tests/reel.gd
const DT := 0.05
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_span(); _out(); _taut(); _minded(); _fast(); _home(); _saves()
	print("REEL %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## A line between two places is a line, whichever it is.
func _span() -> void:
	var a := Vector3(27, 1, 68); var b := Vector3(110, 14, 50); var s := MillSpan.new(a, b, Vector3(0, -2, 0)); var long := 0.0
	ok(s.at(0.0) == a and s.at(s.long).distance_to(b) < 0.001, "from one to the other"); for k in 200: long += s.at(s.long * k / 200.0).distance_to(s.at(s.long * (k + 1) / 200.0))
	ok(absf(long - s.long) < 0.6, "a metre along it is a metre: %.2f of %.2f" % [long, s.long])
	var worst := 0.0; for k in 41: var t := s.long * k / 40.0; worst = maxf(worst, absf(s.nearest(s.at(t) + Vector3(0.1, 0.2, 0.0)) - t))
	ok(worst < 0.3, "the nearest place on it is found: %.2f" % worst); ok(absf(s.side(10.0).dot(s.along(10.0))) < 0.001 and s.side(10.0).y > 0.0, "up from it is off it")
	var none := MillSpan.new(a, a); ok(none.at(0.0).is_finite() and none.along(0.0).is_finite() and none.side(0.0).is_finite() and none.nearest(b) == 0.0, "one of no length does no harm")
	var plumb := MillSpan.new(a, a + Vector3(0, 9, 0)); ok(plumb.side(4.0).is_finite() and plumb.side(4.0).length() > 0.9, "nor one that goes straight up")


func _out() -> void:
	var r := MillReel.new(); ok(r.is_home() and r.span(Vector3.ZERO) == null, "it starts on the reel"); ok(r.take(0) == "" and r.by == 0 and not r.is_home(), "and can be taken")
	ok(r.take(1) != "", "by one at a time"); ok(r.span(Vector3(60, 5, 60)).at(0.0) == MillReel.EYE, "it runs from the reel"); r.let_go(MillReel.EYE + Vector3(45, 0, 0)); ok(not r.is_home() and r.take(1) != "", "let go of, it is nobody's, and out")
	var t := 0.0; while t < 60.0 and not r.is_home(): r.step(DT); t += DT
	ok(absf(t - 45.0 / MillReel.RUNS) < 0.3, "it runs home by itself in %.1f s" % t); ok(r.take(1) == "", "and can be taken again")


## It pays out as far as it goes, and then it holds.
func _taut() -> void:
	var r := MillReel.new(); r.take(0); var way := Vector3(1, 0.1, -0.2).normalized(); var near := MillReel.EYE + way * 40.0; var v := way * 3.0 + Vector3(0, 0.4, 0)
	ok(r.held(near, v, DT) == v, "slack, it does nothing"); var far := MillReel.EYE + way * (MillReel.LONG + 0.2); var got := r.held(far, v, DT)
	ok(got.dot(way) <= 0.001, "at its end nobody goes further: %.2f" % got.dot(way)); ok(got.length() > 0.05, "though it can still swing"); ok(r.held(far, way * -2.0, DT).dot(way) <= -2.0, "nor does it stop anybody coming back")
	var p := MillReel.EYE + way * 100.0; v = way * 3.2; for k in 800: v = r.held(p, v, DT); p += v * DT
	ok(p.distance_to(MillReel.EYE) < MillReel.LONG + 0.4, "pushed off hard, held at %.1f" % p.distance_to(MillReel.EYE)); r.let_go(far); ok(r.held(far, v, DT) == v, "one that is not held holds nobody")


## Somebody at the reel can hold it, and wind home whoever is on the end.
func _minded() -> void:
	var s := MillSim.new_game(); var r := s.reel; s.acting = 1; ok(s.reel_mind(MillReel.HOLDS) != "", "there is nobody to hold"); s.acting = 0; s.reel_take(); ok(s.reel_mind(MillReel.HOLDS) != "", "nobody minds it for themselves")
	var way := Vector3(1, 0, 0); var p := MillReel.EYE + way * 40.0; r.hand = p; s.acting = 1; ok(s.reel_mind(9) != "" and s.reel_mind(-1) != "", "there are three things to do"); ok(s.reel_mind(MillReel.HOLDS) == "" and r.minds == MillReel.HOLDS, "held")
	var v := way * 3.2; for k in 200: v = r.held(p, v, DT); p += v * DT; r.hand = p; r.step(DT)
	ok(absf(p.x - MillReel.EYE.x - 40.0) < 0.6 and v.length() < 0.1, "they are brought up short: %.1f" % (p.x - MillReel.EYE.x))
	ok(s.reel_mind(MillReel.HAULS) == "", "wound in"); var t := 0.0; while t < 60.0 and p.distance_to(MillReel.EYE) > 4.0: v = r.held(p, v, DT); p += v * DT; r.hand = p; r.step(DT); t += DT
	ok(t > 10.0 and t < 30.0, "home in %.1f s" % t); for k in 100: v = r.held(p, v, DT); p += v * DT; r.hand = p; r.step(DT)
	ok(p.distance_to(MillReel.EYE) > 1.0 and v.length() < 0.3, "and set down gently: %.2f m off, at %.2f" % [p.distance_to(MillReel.EYE), v.length()]); ok(s.reel_mind(MillReel.RUNS_OUT) == "" and r.held(MillReel.EYE + way * 20.0, way * 3.0, DT) == way * 3.0, "let run, it holds nobody")
	# Whoever minds it hears of them late: the line is stopped shorter than they are, and must not send them sailing home.
	p = MillReel.EYE + way * 30.0; r.hand = MillReel.EYE + way * 28.5; v = way * 3.2; s.reel_mind(MillReel.HOLDS); for k in 200: v = r.held(p, v, DT); p += v * DT
	ok(v.length() < 0.1 and absf(p.x - MillReel.EYE.x - 28.5) < 0.6, "stopped late, they stay stopped: %.1f m at %.2f" % [p.x - MillReel.EYE.x, v.length()]); s.reel_mind(MillReel.RUNS_OUT)
	# A line that is wound in makes a small drift aside into a great one. Not here.
	p = MillReel.EYE + way * 14.0; v = Vector3(0, 0.4, 0); r.hand = p; s.reel_mind(MillReel.HOLDS); s.reel_mind(MillReel.HAULS); var worst := 0.0; for k in 700: v = r.held(p, v, DT); p += v * DT; r.hand = p; r.step(DT); worst = maxf(worst, v.length())
	ok(worst < 3.2 and v.length() < 0.15 and p.distance_to(MillReel.EYE) > 1.0, "nor are they swung round the jib: %.2f at the worst, %.2f in the end" % [worst, v.length()]); s.reel_mind(MillReel.RUNS_OUT)
	s.reel_mind(MillReel.HOLDS); s.acting = 0; var q := MillReel.new(); var d: Dictionary = JSON.parse_string(JSON.stringify(r.save())); ok(MillReel.sound(d), "sound"); q.restore(d, true); ok(q.minds == MillReel.HOLDS and absf(q.stop - r.stop) < 0.06, "both know of it"); d.minds = 7; ok(not MillReel.sound(d), "and of nothing else"); s.reel_free(); ok(r.minds == MillReel.RUNS_OUT, "it is over when they let go")


func _fast() -> void:
	var r := MillReel.new(); var there := MillReel.EYE + Vector3(80, 10, -20); ok(r.make_fast(there, 0) != "", "nothing to make fast while it is on the reel"); r.take(0)
	ok(r.make_fast(MillReel.EYE + Vector3(MillReel.LONG + 5.0, 0, 0), 0) != "", "nor further than it goes"); ok(r.make_fast(there, 0) == "" and r.fast and r.by < 0, "made fast")
	var s := r.span(Vector3.ZERO); ok(s != null and s.at(s.long).distance_to(there) < 0.001, "it runs there now, whoever asks"); ok(r.take(1) == "" and not r.fast and r.by == 1, "the end can be taken off again")
	r.make_fast(there, 0); ok(r.heard(there) and r.heard(s.at(40.0)) and not r.heard(there + Vector3(60, 0, 0)), "the ship hears along it")


## The ship stays while it is out, and it winds in from the deck.
func _home() -> void:
	var s := MillSim.new_game(); ok(s.leaves() == "", "nothing keeps the ship"); s.reel.take(0); ok(s.leaves() != "", "but a line that is out does"); s.reel.make_fast(MillReel.EYE + Vector3(80, 10, -20), 0); ok(s.leaves() != "", "and one made fast")
	ok(s.reel.call_in() == "" and s.leaves() != "", "called in, it is still out"); var t := 0.0; while t < 120.0 and not s.reel.is_home(): s.reel.step(DT); t += DT
	ok(t > 4.0 and t < 25.0 and s.leaves() == "", "home in %.1f s" % t); s.reel.step(DT); ok(s.reel.is_home() and s.reel.call_in() != "", "and no further"); s.reel.take(0); ok(s.reel.call_in() != "", "nobody has it pulled out of their hand")
	s.reel.hand = MillReel.EYE + Vector3(9, 0, 0); s.acting = 1; ok(s.reel_free() != "" and s.reel_fast(MillReel.EYE + Vector3(80, 0, 0)) != "", "nobody else unties it, or makes it fast"); s.acting = 0; ok(s.reel_free() == "" and s.reel.end == s.reel.hand, "whoever has it does")


func _saves() -> void:
	var r := MillReel.new(); r.take(0); var there := MillReel.EYE + Vector3(80, 10, -20); r.make_fast(there, 0); var d: Variant = JSON.parse_string(JSON.stringify(r.save())); ok(MillReel.sound(d), "what it saves is sound"); var q := MillReel.new(); q.restore(d)
	ok(q.fast and q.rock == 0 and q.end.distance_to(there) < 0.01, "and comes back fast"); r = MillReel.new(); r.take(0); d = r.save(); q.restore(d); ok(q.is_home(), "one in somebody's hand comes back on the reel"); q.restore(d, true); ok(q.by == 0, "but not when the ship is telling it"); r.let_go(there); q.restore(r.save(), true); ok(q.end.distance_to(there) < 0.01 and not q.is_home(), "nor when it is running in")
	var s := MillSim.new_game(); s.reel.take(0); s.reel.make_fast(there, 0); var u := MillSim.new_game(); ok(u.restore(JSON.parse_string(JSON.stringify(s.save()))) and u.reel.fast, "a whole game brings it back"); var old := s.save(); old.erase("reel"); ok(u.restore(JSON.parse_string(JSON.stringify(old))) and u.reel.is_home(), "a game from before there was one still opens"); old.reel = {"fast": 3}; ok(not u.restore(old), "one with nonsense in it does not")
	var good: Dictionary = JSON.parse_string(JSON.stringify({"by": -1, "minds": 0, "stop": 0.0, "fast": true, "rock": 0, "end": [there.x, there.y, there.z]})); ok(MillReel.sound(good), "a good one")
	for bad: Variant in [null, 3, [], {}, {"by": 2, "fast": false, "rock": 0, "end": [1, 2, 3]}, {"by": 0, "fast": true, "rock": 0, "end": [there.x, there.y, there.z]}, {"by": "a", "fast": true, "rock": 0, "end": [there.x, there.y, there.z]}, {"fast": 1, "rock": 0, "end": [1, 2, 3]}, {"fast": true, "rock": 99, "end": [there.x, there.y, there.z]}, {"fast": true, "rock": 0.5, "end": [there.x, there.y, there.z]}, {"fast": true, "rock": 0, "end": [1e9, 0, 0]}, {"fast": true, "rock": 0, "end": ["a", 0, 0]}, {"fast": true, "rock": 0, "end": [1, 2]}, {"fast": true, "rock": 0, "end": null}]: ok(not MillReel.sound(bad), "not sound: %s" % [bad])
