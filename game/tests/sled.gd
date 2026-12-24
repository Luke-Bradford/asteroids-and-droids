extends SceneTree
## The sleds: chilled where they stand, hung over the rail, shoved, and cold no more. No pictures.
## godot --headless --path game -s tests/sled.gd
var _bad := 0
var _good := 0
const OFF := "car1"
const ON := "car2"


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_line(); _flask(); _chill(); _off_the_rail(); _shoved(); _stops(); _warms(); _cut_up(); _door(); _saves()
	print("SLED %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func run(s: MillSim, secs: float) -> void: for k in int(secs * 20.0): s.step(0.05)
func said(s: MillSim, what: String) -> int: return s.events.filter(func(e: Dictionary) -> bool: return e.what == what).size()


## A flask with this much in it, in somebody's hand.
func flask(s: MillSim, full := 1.0) -> int: var n := s.add("Flask", Vector3.ZERO); s.items[n].fuel = full; return n


## The coolant plant running.
func cold(s: MillSim) -> void:
	for k in 2: s.fit("burner", s.add("Canister", Vector3.ZERO))
	s.lever("burner"); var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "burner", s.free_port("burner")); s.plug(c, 1, "coolant", s.free_port("coolant")); s.fitted.coolant = true; s.lever("coolant"); s.step(0.05)


func _line() -> void:
	var was := MillSleds.on_run(0.0); ok(was.origin.is_equal_approx(Vector3(MillSleds.LANE, 0, MillSleds.FROM)), "it starts in the aisle"); var worst := 0.0; var bend := 0.0
	for k in range(1, int(MillSleds.LENGTH * 4.0)):
		var t := MillSleds.on_run(k * 0.25); worst = maxf(worst, absf(t.origin.distance_to(was.origin) - 0.25)); bend = maxf(bend, t.basis.x.angle_to(was.basis.x)); ok((t.origin - was.origin).normalized().dot(t.basis.x) > 0.999, "it points along the rail at %.2f" % (k * 0.25)); was = t
	ok(worst < 0.002, "no jumps in it: %.4f" % worst); ok(bend < 0.04, "nor kinks: %.3f" % bend); var end := MillSleds.on_run(MillSleds.LENGTH); ok(end.origin.distance_to(Vector3(0, 0, MillSleds.TO)) < 0.01, "it ends in the middle of the door: %s" % end.origin); ok(end.basis.x.is_equal_approx(Vector3(0, 0, 1)), "square to it")
	ok(MillSleds.on_run(0.0).basis.z.is_equal_approx(Vector3(-1, 0, 0)), "filled from the aisle side")


func _flask() -> void:
	var s := MillSim.new_game(); var there := s.in_place("rack"); ok(there >= 0 and s.items[there].kind == "Flask" and s.items[there].fuel == 0.0, "one stands empty at the rack"); run(s, 5); ok(s.items[there].fuel == 0.0, "no pump, no cold")
	cold(s); run(s, 5); ok(s.items[there].fuel > 0.3 and s.items[there].fuel < 0.8, "it fills: %.2f" % s.items[there].fuel); run(s, 10); ok(s.items[there].fuel == 1.0 and said(s, "filled") == 1, "to the top, and says so once")
	ok(s.fit("coolant", flask(s)) != "", "one at a time"); ok(s.take(there) == "" and s.items[there].where == "world", "it comes away"); run(s, 30); ok(s.items[there].fuel < 1.0 and s.items[there].fuel > 0.9, "and boils off slowly: %.2f" % s.items[there].fuel); ok(s.fit("coolant", there) == "" and s.items[there].where == "rack", "and goes back"); ok(s.fit("coolant", s.add("Canister", Vector3.ZERO)) != "", "nothing else does")


func _chill() -> void:
	var s := MillSim.new_game(); ok(not s.sleds.rides(s, ON), "warm, it stands"); ok(s.pour(ON, flask(s, 0.0)) != "", "nothing in the flask"); ok(s.pour(ON, s.add("Canister", Vector3.ZERO)) != "", "not that"); var f := flask(s)
	ok(s.pour(ON, f) == "" and s.items[f].fuel == 0.0 and s.items[f].where == "world", "poured in"); ok(s.sleds.rides(s, ON), "and it hangs"); ok(said(s, "chilled") == 1, "and is heard"); ok(s.pour(ON, flask(s)) != "", "it can only hold so much")


func _off_the_rail() -> void:
	var s := MillSim.new_game(); ok(s.pour(OFF, flask(s)) == "" and s.sleds.cold[OFF] == 1.0, "the other takes cold too"); ok(not s.sleds.rides(s, OFF), "but there is no rail under it"); s.sleds.shove(s, OFF, 500.0, 300.0, 1.0); run(s, 1); ok(not s.clear(OFF), "so it stays, and is in the way")


func _shoved() -> void:
	var s := MillSim.new_game(); var at: float = s.sleds.along; s.sleds.shove(s, ON, -500.0, 700.0, 1.0); run(s, 1); ok(s.sleds.along == at, "warm, it does not budge"); s.pour(ON, flask(s))
	for k in 20: s.sleds.shove(s, ON, -500.0, 700.0, 0.05); s.step(0.05)
	var v: float = s.sleds.speed; ok(v < -0.6 and v > -0.8, "a loaded one is slow to start: %.2f" % v); run(s, 10); ok(absf(s.sleds.speed - v) < 0.05, "and does not slow down by itself: %.2f" % s.sleds.speed); ok(at - s.sleds.along > 6.0, "and is well on its way")


func _stops() -> void:
	var s := MillSim.new_game(); s.pour(ON, flask(s)); s.sleds.speed = -3.0; run(s, 40); ok(s.sleds.along >= MillSleds.HALF and s.sleds.along < 30.0, "the far stop turns it round: %.1f" % s.sleds.along); ok(said(s, "stopped") == 1 and s.sleds.speed >= 0.0 and s.sleds.speed < 1.0, "with most of the go out of it"); s.sleds.shove(s, ON, 1e9, 1.0, 1.0); s.step(0.05); ok(absf(s.sleds.speed) <= MillSleds.FASTEST, "never quicker than it can stop"); run(s, 60); ok(s.sleds.along <= MillSleds.LENGTH - MillSleds.HALF, "nor through the door")


func _warms() -> void:
	var s := MillSim.new_game(); s.pour(ON, flask(s)); s.sleds.speed = -0.2; run(s, MillSleds.KEEPS - 5.0); ok(s.sleds.rides(s, ON), "it keeps its cold a good while"); run(s, 10); ok(not s.sleds.rides(s, ON) and s.sleds.speed == 0.0 and said(s, "settled") == 1, "then stands on its feet again"); ok(s.pour(ON, flask(s)) == "" and s.sleds.rides(s, ON), "and can be filled again, wherever it stopped")
	s = MillSim.new_game(); s.pour(ON, flask(s, 0.5)); run(s, MillSleds.KEEPS * 0.5 + 2.0); ok(not s.sleds.rides(s, ON), "half a flask, half as long")


func _cut_up() -> void:
	var s := MillSim.new_game(); s.pour(ON, flask(s)); s.sleds.speed = -1.0; s.cut(ON, 0, 9.0); run(s, 1); ok(not s.sleds.rides(s, ON) and s.sleds.speed == 0.0, "cut into, it will not hang"); ok(s.pour(ON, flask(s)) != "", "nor take cold"); for k in MillMap.CAR.size(): s.cut(ON, k, 9.0)
	ok(s.clear(ON), "in pieces it is out of the way")


func _door() -> void:
	var slow := MillSim.new_game(); slow.pour(ON, flask(slow)); slow.sleds.speed = 0.04; run(slow, 1); ok(slow.sleds.speed == 0.0, "laid against the stop it stays there: %.4f" % slow.sleds.speed)
	var s := MillSim.new_game(); ok(not s.clear(ON), "it stands at the door"); s.pour(ON, flask(s)); s.sleds.along -= MillSleds.ROOM + 0.1; ok(s.clear(ON), "moved back, it does not"); s.sleds.along = MillSleds.LENGTH - MillSleds.HALF; ok(not s.clear(ON), "and brought back, it does")
	ok(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "Bars").size() == 2, "two bundles of its last load are on it"); ok(MillMap.ITEMS.Bars[3].metal == 12, "a metal to a bar")


func _saves() -> void:
	var s := MillSim.new_game(); s.pour(ON, flask(s)); s.sleds.speed = -1.0; run(s, 5); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new_game(); ok(t.restore(d), "it saves"); ok(absf(t.sleds.along - s.sleds.along) < 0.01 and absf(t.sleds.cold[ON] - s.sleds.cold[ON]) < 0.01 and t.sleds.rides(t, ON), "where it was and how cold"); ok(t.sleds.speed == 0.0, "standing still"); ok(t.in_place("rack") >= 0, "the flask in its place")
	for bad: Variant in [null, 3, [], {}, {"along": "x", "cold": {OFF: 0, ON: 0}}, {"along": 1.0, "cold": {OFF: 0}}, {"along": NAN, "cold": {OFF: 0, ON: 0}}, {"along": 1.0, "cold": [0, 0]}]: var e := d.duplicate(true); e.sleds = bad; ok(not MillSim.new_game().restore(e), "a sled like that is refused: %s" % [bad])
	var far := d.duplicate(true); far.sleds = {"along": 9999.0, "cold": {OFF: -4.0, ON: 77.0}}; ok(t.restore(far) and t.sleds.along == MillSleds.LENGTH - MillSleds.HALF and t.sleds.cold[ON] == 1.0 and t.sleds.cold[OFF] == 0.0, "one off the end is put back on"); var two := d.duplicate(true); for k: String in two.items: if two.items[k].kind == "Canister": two.items[k].where = "rack"
	ok(not t.restore(two), "only a flask stands at the rack")
