extends SceneTree
## Rules of what holds what. Run: godot --headless --path game -s tests/steel.gd

class ErrorCounter extends Logger:
	var count := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, type: int, _trace: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING: count += 1

var _good := 0
var _bad := 0
var _errors := ErrorCounter.new()

func check(ok: bool, what: String) -> void:
	if ok: _good += 1
	else: _bad += 1; print("FAIL ", what)
func near(a: float, b: float, by := 0.01) -> bool: return absf(a - b) <= by


func _initialize() -> void:
	OS.add_logger(_errors)
	for m in get_method_list():
		if (m.name as String).begins_with("test_"): var was := _errors.count; var had := _good + _bad; call(m.name); check(_errors.count == was, "%s ran clean" % m.name); check(_good + _bad > had + 1, "%s checked something" % m.name)
	print("STEEL %d good, %d wrong" % [_good, _bad]); quit(1 if _bad else 0)


static func beam(l := 4.0, shape := "beam", at := Vector3.ZERO) -> Dictionary: return MillSteel.whole([MillSteel.part(shape, l, at)])
static func pin(at: Vector3, holds := 9000.0) -> Dictionary: return {"at": at, "holds": holds, "to": "hull"}


## Whoever builds on and on is told when it is enough, and what they built is there when they come back.
func test_all_that_can_be_built_can_be_kept() -> void:
	var s := MillSim.new_game(true, 1); var one := s.add_steel(beam(2.0), Vector3(0, 2, 20)); var turned_away := 0
	for k in 260:
		var n := s.add_steel(beam(2.0), Vector3(0, 2, 20)); var t := Transform3D(Basis(), Vector3(fmod(k, 7.0), 2, 20)); s.fix(n, t, t.origin, Vector3.UP)
		var made := s.fix(n, t, t.origin, Vector3.UP, one) if s.takes_weld(n, [[t.origin, Vector3.UP, one]]) else -1
		if made < 0: turned_away += 1; one = n
		else: one = made
	check(turned_away > 0, "there is an end to it"); check(turned_away < 4, "and it is a long way off: turned away %d times" % turned_away)
	check(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "all of it can be kept")
	var far := s.add_steel(beam(2.0), Vector3(0, 2, 20)); var end := s.add_steel(beam(2.0), Vector3(300, 2, 20))
	check(s.fix(far, Transform3D(Basis(), Vector3(0, 2, 20)), Vector3(0, 2, 20), Vector3.UP, end) < 0 and s.items[far].where == "world" and s.items[end].where == "world", "nothing is made too long to be kept, and nothing is lost by trying")


func test_weight_goes_by_length() -> void:
	check(near(MillSteel.weigh(beam(4.0)), 4.0 * MillSteel.weigh(beam(1.0))), "four metres weigh four times one")
	check(MillSteel.weigh(beam(2.0, "girder")) > MillSteel.weigh(beam(2.0, "beam")), "a girder is heavier than a beam")
	var s := MillSteel.whole([MillSteel.part("beam", 2.0, Vector3(5, 1, 0)), MillSteel.part("beam", 2.0, Vector3(9, 1, 0))])
	check(MillSteel.middle(s).is_equal_approx(Vector3(7, 1, 0)), "its middle is where it would balance")


func test_cut_anywhere() -> void:
	for x: float in [-1.6, -0.7, 0.0, 0.33, 1.5]:
		var made := MillSteel.cut(beam(4.0), 0, x)
		check(made.size() == 2, "two pieces from a cut at %.2f" % x)
		var long: float = made[0].steel.parts[0].l + made[1].steel.parts[0].l; check(near(long, 4.0 - MillSteel.KERF), "nothing lost but the width of the cut")
		var want := minf(2.0 + x, 2.0 - x) - MillSteel.KERF * 0.5; check(near(minf(made[0].steel.parts[0].l, made[1].steel.parts[0].l), want), "cut where the torch was, not somewhere else")
		for m: Dictionary in made: check(MillSteel.middle(m.steel).length() < 0.001, "each piece balances about its own middle")


func test_pieces_stay_where_they_were() -> void:
	var turned := Quaternion(Vector3(0.3, 1, 0.2).normalized(), 0.9); var s := MillSteel.whole([MillSteel.part("girder", 6.0, Vector3(1, 2, 3), turned)]); var end := Vector3(1, 2, 3) + turned * Vector3(3, 0, 0); var found := false
	for m: Dictionary in MillSteel.cut(s, 0, 1.0):
		var p: Dictionary = m.steel.parts[0]
		for side: float in [-0.5, 0.5]: if (m.shift + p.at + p.turn * Vector3(p.l * side, 0, 0)).distance_to(end) < 0.001: found = true
	check(found, "the far end has not moved")
	check(MillSteel.cut(s, 0, 2.97).size() == 1, "a sliver off the end is only sparks")


func test_joined_pieces_come_away_together() -> void:
	# A post standing on each end of a beam, and one in the middle.
	var s := MillSteel.whole([MillSteel.part("beam", 4.0), MillSteel.part("tube", 1.0, Vector3(-1.8, 0.5, 0), Quaternion(Vector3.BACK, PI / 2)), MillSteel.part("tube", 1.0, Vector3(1.8, 0.5, 0), Quaternion(Vector3.BACK, PI / 2))], [[0, 1, Vector3(-1.8, 0, 0)], [0, 2, Vector3(1.8, 0, 0)]])
	var made := MillSteel.cut(s, 0, 0.5); check(made.size() == 2, "one cut, two bodies"); check(made.all(func(m: Dictionary) -> bool: return m.steel.parts.size() == 2 and m.steel.joins.size() == 1), "each keeps its own post")
	made = MillSteel.cut(s, 1, 0.0); check(made.size() == 2, "cut the post and only its top comes off"); var sizes: Array = made.map(func(m: Dictionary) -> int: return m.steel.parts.size()); sizes.sort(); check(sizes == [1, 3], "the rest stays in one: %s" % [sizes])


func test_pins_go_with_their_end() -> void:
	var s := beam(4.0); s.pins = [pin(Vector3(-2, 0, 0)), pin(Vector3(2, 0, 0))]; var made := MillSteel.cut(s, 0, 0.4)
	check(made.all(func(m: Dictionary) -> bool: return m.steel.pins.size() == 1), "one pin each")
	s = beam(4.0); s.pins = [pin(Vector3(0.02, 0, 0)), pin(Vector3(2, 0, 0))]; made = MillSteel.cut(s, 0, 0.0); var left := 0
	for m: Dictionary in made: left += m.steel.pins.size()
	check(left == 1, "cut through a pin and it is gone")


func test_what_holds() -> void:
	var s := beam(4.0); check(not MillSteel.loads(s).held, "nothing holds it")
	s.pins = [pin(Vector3(-2, 0, 0))]; check(not MillSteel.loads(s).held, "one pin is a hinge")
	s.pins = [pin(Vector3(-2, 0, 0)), pin(Vector3(2, 0, 0))]; check(not MillSteel.loads(s).held, "two pins let it roll")
	s.pins = [pin(Vector3(-2, 0, 0)), pin(Vector3(0, 0, 0)), pin(Vector3(2, 0, 0))]; check(not MillSteel.loads(s).held, "three in a line still let it roll")
	s.pins = [pin(Vector3(-2, 0, 0.1)), pin(Vector3(-2, 0, -0.1)), pin(Vector3(2, 0, 0))]; var l := MillSteel.loads(s); check(l.held, "three that are not in a line hold it fast"); check(l.worst < 1.0, "and bear it easily: %.2f" % l.worst)


func test_reach_costs_strength() -> void:
	# Welded by one end, the farther it sticks out the harder it pulls.
	var worst: Array[float] = []
	for l: float in [1.0, 2.0, 4.0, 8.0]: var s := beam(l); s.pins = MillSteel.weld(Vector3(-l * 0.5, 0, 0), Vector3.RIGHT); worst.append(MillSteel.loads(s).worst)
	check(worst[0] < worst[1] and worst[1] < worst[2] and worst[2] < worst[3], "longer is harder: %s" % [worst]); check(worst[1] < 1.0, "two metres hold themselves up"); check(worst[3] > 1.0, "eight do not")
	var s := beam(2.0); s.pins = MillSteel.weld(Vector3(-1, 0, 0), Vector3.RIGHT); var empty: float = MillSteel.loads(s).worst; var stood: float = MillSteel.loads(s, Basis.IDENTITY, [[Vector3(1, 0, 0), 140.0]]).worst; check(stood > empty * 2.0, "a droid on the end of it is felt"); s.pins.append_array(MillSteel.weld(Vector3(1, 0, 0), Vector3.UP)); check(MillSteel.loads(s, Basis.IDENTITY, [[Vector3(1, 0, 0), 140.0]]).worst < stood * 0.6, "a prop under it helps")


func test_cold_is_brittle() -> void:
	var s := beam(3.0); s.pins = MillSteel.weld(Vector3(-1.5, 0, 0), Vector3.RIGHT); var was: float = MillSteel.loads(s).worst; var takes := MillSteel.takes(s, 0)
	MillSteel.chill(s, Vector3(-1.5, 0, 0), 1.0); check(MillSteel.takes(s, 0) < takes * 0.5, "it cuts quickly"); check(MillSteel.loads(s).worst > was * 2.0, "and holds less")
	MillSteel.thaw(s, 1000.0); check(near(MillSteel.takes(s, 0), takes) and near(MillSteel.loads(s).worst, was), "until it warms again")


func test_join_two() -> void:
	var a := beam(2.0); var b := beam(2.0); b.pins = [pin(Vector3(1, 0, 0))]
	var one := MillSteel.together(a, Transform3D(Basis.IDENTITY, Vector3.ZERO), b, Transform3D(Basis(Vector3.UP, PI / 2), Vector3(1, 0, 1)), Vector3(1, 0, 0))
	check(one.steel.parts.size() == 2 and one.steel.joins.size() == 1 and one.steel.pins.size() == 1, "one thing now"); check(near(MillSteel.weigh(one.steel), MillSteel.weigh(a) * 2.0), "weighing both"); check(MillSteel.middle(one.steel).length() < 0.001, "balanced about its middle"); check((one.shift as Vector3).distance_to(Vector3(0.5, 0, 0.5)) < 0.01, "which is between them: %s" % one.shift)
	check(MillSteel.cut(one.steel, 0, 0.0).size() == 2, "and it can be cut again")


func test_a_point_finds_its_part() -> void:
	var s := MillSteel.whole([MillSteel.part("girder", 6.0), MillSteel.part("tube", 2.0, Vector3(1, 1.2, 0), Quaternion(Vector3.BACK, PI / 2))]); var on := MillSteel.nearest(s, Vector3(1.05, 1.7, 0)); check(on[0] == 1 and near(on[1], 0.5), "on the post: %s" % [on]); on = MillSteel.nearest(s, Vector3(-2.5, 0.23, 0.1)); check(on[0] == 0 and near(on[1], -2.5), "on the girder: %s" % [on])


# --- in the game's own rules ---------------------------------------------------------------------

func test_steel_in_the_hall() -> void:
	var g := MillSim.new_game(); var n := g.add_steel(beam(3.0), Vector3(0, 1, 0)); check(near(g.weight(n), MillSteel.weigh(beam(3.0))), "the hall knows its weight"); check(g.gets(n).metal >= 1, "and what the ship would have from it"); check(g.heavy(n) == (g.weight(n) > MillMap.LIFTS), "and whether it can be lifted")
	var took := 0; var made: Array = []
	while made.is_empty() and took < 400: took += 1; made = g.saw(n, Vector3(0.5, 0, 0), 0.05)
	check(made.size() == 2 and g.items[n].where == "gone", "sawn through in %.1f s" % (took * 0.05)); var worth := 0
	for m: int in made: worth += g.gets(m).metal
	check(absi(worth - 3 * 22 / 12) <= 2, "the pieces are worth what the whole was: %d" % worth)
	n = g.add_steel(beam(3.0), Vector3(0, 1, 0)); var all := 0
	for k in 60: all += g.saw(n, Vector3(-1.2 + k * 0.04, 0, 0), 0.05).size()
	check(all == 0, "a torch waved about cuts nothing")


func test_steel_is_saved() -> void:
	var g := MillSim.new_game(); var s := beam(3.0); s.pins = MillSteel.weld(Vector3(-1.5, 0, 0), Vector3.RIGHT); var n := g.add_steel(s, Vector3(1, 2, 3)); var d: Variant = JSON.parse_string(JSON.stringify(g.save())); var h := MillSim.new_game()
	check(h.restore(d), "it loads"); check(h.items.has(n) and near(h.weight(n), g.weight(n), 0.1) and h.items[n].steel.pins.size() == 3, "with its weight and its pins")
	for spoil: Callable in [func(i: Dictionary) -> void: i.steel.parts[0].l = -4.0, func(i: Dictionary) -> void: i.steel.parts[0].p = "cheese", func(i: Dictionary) -> void: i.steel.parts = [], func(i: Dictionary) -> void: i.steel.joins = [[0, 9, [0, 0, 0]]], func(i: Dictionary) -> void: i.steel.pins[0].at = "here", func(i: Dictionary) -> void: i.steel = 4, func(i: Dictionary) -> void: i.steel.parts[0].turn = [0, 0, 0, 0], func(i: Dictionary) -> void: i.erase("steel"), func(i: Dictionary) -> void: i.steel.pins[0].holds = INF]:
		var bad: Variant = JSON.parse_string(JSON.stringify(g.save())); spoil.call(bad.items[str(n)]); check(not MillSim.new_game().restore(bad), "a spoilt one is refused")


func test_the_wreck_over_h4() -> void:
	var g := MillSim.new_game(); var n := g.wreck(); check(n >= 0, "it is there"); if n < 0: return
	var s: Dictionary = g.items[n].steel; var l := MillSteel.loads(s, Basis(g.items[n].turn as Quaternion)); check(l.held and l.worst < 0.8, "and has stood for a hundred years: %.2f" % l.worst); check(MillSteel.weigh(s) > 500.0, "far too much to drag"); check(not g.flags.has("hauler"), "H-4 is under it")
	check(s.parts.any(func(p: Dictionary) -> bool: return p.p == "lead" and p.full) and s.parts.any(func(p: Dictionary) -> bool: return p.p == "pipe" and p.full), "a live lead and a full pipe are caught in it")


func test_live_and_full() -> void:
	var g := MillSim.new_game(); g.plug(0, 1, "balcony", 0); var n := g.add_steel(MillSteel.whole([MillSteel.part("lead", 3.0, Vector3.ZERO, Quaternion.IDENTITY, true)]), Vector3(0, 1, 0)); g.events.clear()
	while g.items[n].where != "gone": g.saw(n, Vector3.ZERO, 0.05)
	check(not g.events.any(func(e: Dictionary) -> bool: return e.what == "bang"), "a dead lead just parts")
	g.flags.hall = true; g.fitted.hall = true; for k in 2: var c := g.add("Canister", Vector3.ZERO); g.fit("pilot", c)
	g.lever("pilot"); var line := g.new_cable("power", 15.0); g.plug(line, 0, "pilot", 0); g.plug(line, 1, "hall", 0); check(g.lever("hall") == "" and g.working("hall"), "the hall is lit")
	n = g.add_steel(MillSteel.whole([MillSteel.part("lead", 3.0, Vector3.ZERO, Quaternion.IDENTITY, true)]), Vector3(0, 1, 0)); g.events.clear(); while g.items[n].where != "gone": g.saw(n, Vector3.ZERO, 0.05)
	check(g.events.any(func(e: Dictionary) -> bool: return e.what == "bang"), "a live one goes off"); check(not g.working("hall"), "and takes the lights with it"); check(g.lever("hall") == "" and g.working("hall"), "which come back at the switch")
	n = g.add_steel(MillSteel.whole([MillSteel.part("pipe", 3.0, Vector3.ZERO, Quaternion.IDENTITY, true)]), Vector3(0, 1, 0)); g.events.clear(); var made: Array = []; while made.is_empty(): made = g.saw(n, Vector3.ZERO, 0.05)
	check(g.events.any(func(e: Dictionary) -> bool: return e.what == "burst"), "a full pipe bursts"); check(made.all(func(m: int) -> bool: return not g.items[m].steel.parts[0].full), "once")


func test_shapes() -> void:
	var g := MillSim.new_game(); check(g.shape == "walker" and g.shapes() == ["walker"], "one body to begin with"); check(g.become("climber") != "", "and no other until it is learned")
	var h := g.add("Husk", Vector3.ZERO); g.on.grinder = true; var c := g.add("Canister", Vector3.ZERO); g.fit("pilot", c); g.lever("pilot"); var line := g.new_cable("power", 15.0); g.plug(line, 0, "pilot", 0); g.plug(line, 1, "grinder", 0); g.step(0.1); check(g.grind(h), "the dead one goes into the ship"); check("climber" in g.shapes(), "which knows its shape now")
	var on := g.new_cable("power", 15.0); g.plug(on, 0, "grinder", 1); g.plug(on, 1, "printer", 0); check(g.become("climber") == "" and g.shape == "climber", "and gives it to you"); check(g.lifts() < MillMap.LIFTS, "it lifts less"); check(g.become("walker") == "" and g.lifts() == MillMap.LIFTS, "and back again")
	g.become("climber"); var b := MillSim.new_game(); check(b.restore(JSON.parse_string(JSON.stringify(g.save()))) and b.shape == "climber" and "climber" in b.shapes(), "remembered")


func test_a_lead_tears() -> void:
	# A lead laid along a girder does not hold it up: it tears.
	var g := MillSteel.whole([MillSteel.part("girder", 4.0), MillSteel.part("lead", 4.0, Vector3(0, 0.3, 0), Quaternion.IDENTITY, true)], [[0, 1, Vector3(-1.5, 0.25, 0)], [0, 1, Vector3(1.5, 0.25, 0)]])
	var halves := MillSteel.cut(g, 0, 0.0); check(halves.size() == 2, "a lead across a cut does not hold the halves together: %d" % halves.size()); check(halves.any(func(h: Dictionary) -> bool: return h.get("tore", false)), "it tears, and says so")
	check(halves.map(func(h: Dictionary) -> int: return h.steel.parts.size()).reduce(func(a: int, b: int) -> int: return a + b) == 3, "and goes with one of them")
	var kept := MillSteel.cut(MillSteel.whole([MillSteel.part("girder", 4.0), MillSteel.part("lead", 4.0, Vector3(0, 0.3, 0))], [[0, 1, Vector3(-1.5, 0.25, 0)]]), 0, 0.0); check(not kept.any(func(h: Dictionary) -> bool: return h.get("tore", false)), "one that crosses nothing is left alone")
