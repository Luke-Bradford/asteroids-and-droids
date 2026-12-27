extends SceneTree
## The homes at Long Tom: a lamp and a droid that want the same kilowatt, a bed to be made, a door, and a board. No pictures.
## godot --headless --path game -s tests/home.gd
const DT := 1.0 / 30.0
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_place(); _found(); _wakes(); _gives_back(); _both(); _cut(); _waits(); _saves()
	print("HOME %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func run(s: MillSim, seconds: float, till := Callable()) -> float:
	var t := 0.0
	while t < seconds and not (till.is_valid() and till.call()): s.step(DT); t += DT
	return t


func said(s: MillSim, what: String) -> bool: return s.events.any(func(e: Dictionary) -> bool: return e.what == what)
## The line that was left between the plant and the lamp: [cable, the end that is in the lamp].
func line(s: MillSim) -> Array: return s.in_port("lamp", 0) if not s.in_port("lamp", 0).is_empty() else s.in_port("lamp", 1)
## As a player does it: out of the lamp, into the stall.
func moved(s: MillSim) -> void: var e := line(s); s.unplug(e[0], e[1]); ok(s.plug(e[0], e[1], "stall", 0) == "", "it goes in the stall")


func _place() -> void:
	for id: String in ["keep", "lamp", "stall"]: var p: Vector3 = MillMap.MACHINES[id].at; ok(MillTurn.within(p) and MillTurn.top(p) and absf(p.y - MillTurn.HEAD.y - MillHome.DECK) < 0.01, id + " stands on the deck")
	for k in MillHome.WAY.size(): var q := MillHome.spot(MillHome.metre(k))[0]; ok(q.distance_to(MillHome.WAY[k]) < 0.001, "%d is where it is: %s" % [k, q])
	ok(MillHome.metre(MillHome.PALM) > 20.0 and MillHome.metre(MillHome.PALM) / MillHome.PACE * 3.0 < MillHome.LASTS, "it can go there and back on what it holds: %.0f m" % MillHome.metre(MillHome.PALM))
	ok(MillHome.LAMP < MillHome.GIVES and MillHome.STALL <= MillHome.GIVES and MillHome.LAMP + MillHome.STALL > MillHome.GIVES * MillPower.STRETCH, "enough for either and not for both")
	for port in 2: ok(MillMap.port("keep", port).origin.distance_to(MillMap.port("stall", port).origin) < MillMap.CABLE * 0.8, "and the line reaches")


func _found() -> void:
	var s := MillSim.new_game(); run(s, 2.0); ok(s.working("lamp") and not s.live("stall"), "the lamp is on, as it was left"); ok(not s.home.awake and s.home.there(MillHome.REST), "the droid stands in its stall"); ok(s.power.ailing(s).is_empty(), "and nothing is wrong with any of it")
	ok(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == MillHome.BOARD).size() == 1, "one board"); ok(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "CableCoil" and MillTurn.within(i.at)).size() == 1, "and one coil by the winch, down in the works")
	run(s, 600.0); ok(s.working("lamp") and not s.home.awake and s.home.lock == 0.0, "left alone, it stays so")


func _wakes() -> void:
	var s := MillSim.new_game(); run(s, 0.5); moved(s); s.step(DT); ok(not s.working("lamp"), "the window goes dark"); var t := run(s, 60.0, func() -> bool: return s.home.awake); ok(absf(t - MillHome.WAKES) < 1.0 and said(s, "tuck"), "it wakes in %.0f s" % t)
	t = run(s, 60.0, func() -> bool: return s.home.bed >= 1.0); ok(t < 20.0 and said(s, "made") and s.home.there(MillHome.BED), "first the bed, %.0f s" % t); ok(s.home.lock == 0.0, "the door is still shut")
	t = run(s, 90.0, func() -> bool: return s.home.lock >= 1.0); ok(t < 45.0 and said(s, "lastlock"), "then the door, %.0f s" % t); ok(s.home.charge > 0.2, "with something left: %.2f" % s.home.charge)


func _gives_back() -> void:
	var s := MillSim.new_game(); run(s, 0.5); moved(s); run(s, 120.0, func() -> bool: return s.home.lock >= 1.0); var t := run(s, 90.0, func() -> bool: return not s.home.carries.is_empty()); ok(t < 50.0 and not s.live("stall"), "it takes its own line out, after %.0f s" % t)
	var c: int = s.home.carries[0]; var e: int = s.home.carries[1]; run(s, 3.0); ok(s.cables[c].ends[e].at.distance_to(s.home.hand()) < 0.1 and s.cables[c].ends[e].machine == "", "and has the end of it in its hand"); t = run(s, 60.0, func() -> bool: return s.working("lamp")); ok(t < 25.0 and said(s, "given") and s.home.carries.is_empty(), "and the lamp burns again, after %.0f s" % t)
	t = run(s, 400.0, func() -> bool: return not s.home.awake); ok(s.home.there(MillHome.REST) and said(s, "sinks"), "then it goes and stands, until there is nothing left, %.0f s" % t); ok(s.working("lamp"), "and the lamp is on")
	# Woken again, there is only that left to do.
	moved(s); run(s, 40.0, func() -> bool: return s.home.awake); t = run(s, 90.0, func() -> bool: return s.working("lamp")); ok(t < 40.0, "every time: %.0f s" % t)
	# On one line through the lamp to the stall there is no line to move: it turns itself off.
	s = MillSim.new_game(); run(s, 0.5); s.home.bed = 1.0; s.home.lock = 1.0; s.home.charge = 1.0; s.home.awake = true; var d := s.new_cable("power", 15.0); s.plug(d, 0, "keep", 1); s.plug(d, 1, "stall", 0); s.on.lamp = false; run(s, 5.0); ok(not s.on.stall and s.working("lamp"), "with a line each it turns itself off instead")


## Bring it more, and nobody has to choose.
func _both() -> void:
	var s := MillSim.new_game(); run(s, 0.5); var g := s.add("Gyre", MillHome.at(0, 0)); s.items[g].fuel = 1.0; var d := s.new_cable("power", 15.0); s.plug(d, 0, "keep", 1); s.plug(d, 1, "stall", 0); ok(s.dock(g, "stall", 1) == "", "a flywheel in the stall"); s.step(DT)
	ok(s.working("lamp") and s.working("stall"), "both are fed"); run(s, 200.0, func() -> bool: return s.home.lock >= 1.0); ok(s.home.lock >= 1.0 and s.working("lamp"), "it does what it has to by lamplight"); var far := 0.0; var near := INF
	for k in 90: run(s, 1.0); far = maxf(far, s.home.along); near = minf(near, s.home.along); s.items[g].fuel = 1.0
	ok(s.home.awake and near < 0.5 and far > MillHome.metre(MillHome.SHINES) - 0.5, "and then goes up and down past the beds: %.1f to %.1f m" % [near, far]); ok(not said(s, "given"), "with nothing to give up")


func _cut() -> void:
	var s := MillSim.new_game(); run(s, 0.5); var n := 0; while not s.home.saw(s, DT) and n < 9000: n += 1
	ok(absf(n * DT - MillHome.SAWS) < 0.1, "the door can be cut: %.1f s" % (n * DT)); run(s, 4.0); ok(s.home.lock >= 1.0 and s.working("lamp") and not s.home.awake, "and nobody was woken for it"); ok(not s.home.saw(s, 1.0), "once")
	moved(s); run(s, 60.0, func() -> bool: return s.home.bed >= 1.0); var t := run(s, 60.0, func() -> bool: return s.working("lamp")); ok(t < 40.0, "woken after that, it makes the bed and sees to the lamp")


func _waits() -> void:
	var s := MillSim.new_game(); s.home.bed = 1.0; s.home.awake = true; s.home.charge = 1.0; run(s, 2.0); var here := s.home.stands(); var d := MillHome.spot(s.home.along)[1]; s.about = [here + Vector3(d.x, 0, d.y) * 0.7]; var was := s.home.along; run(s, 3.0); ok(absf(s.home.along - was) < 0.01 and not s.home.moves, "it waits for whoever is in the way"); s.about = []; run(s, 2.0); ok(s.home.along > was + 1.0, "and goes on when they are not")


func _saves() -> void:
	var s := MillSim.new_game(); run(s, 0.5); moved(s); run(s, 200.0, func() -> bool: return not s.home.carries.is_empty()); run(s, 1.0); var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); ok(b.restore(d), "a save with the line in its hand"); ok(b.home.carries == s.home.carries and b.home.awake and absf(b.home.along - s.home.along) < 0.001, "is taken up as it was")
	run(b, 60.0, func() -> bool: return b.working("lamp")); ok(b.working("lamp"), "and it goes on with it")
	for bad: Array in [["goes", 4.0], ["along", NAN], ["awake", 1], ["carries", [99, 0]], ["carries", [0, 7]], ["carries", "x"], ["carries", [1, 0]]]: var e: Dictionary = d.duplicate(true); e.home[bad[0]] = bad[1]; ok(not MillSim.new_game().restore(e), "not taken: %s" % [bad])
	# One from before there was anything up there.
	var old: Dictionary = JSON.parse_string(JSON.stringify(MillSim.new_game().save())); old.erase("home"); for id: String in ["keep", "lamp", "stall"]: old.on.erase(id)
	for k: String in old.items.keys(): if old.items[k].kind == MillHome.BOARD: old.items.erase(k)
	for k: String in old.cables.keys(): for e: Array in old.cables[k].ends: if e[0] == "keep": old.cables.erase(k); break
	var o := MillSim.new_game(); ok(o.restore(old), "an older save is taken"); run(o, 1.0); ok(o.working("lamp") and o.items.values().any(func(i: Dictionary) -> bool: return i.kind == MillHome.BOARD), "and finds the homes as they were left")
