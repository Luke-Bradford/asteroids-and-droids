extends SceneTree
## The rules of the mill hall, without any pictures. godot --headless -s tests/mill.gd
var _bad := 0
var _good := 0

func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)

func run(s: MillSim, seconds: float) -> void:
	for k in int(seconds * 10.0): s.step(0.1)

func item(s: MillSim, kind: String) -> int:
	for i: int in s.items:
		if s.items[i].kind == kind and s.items[i].where == "world": return i
	return s.add(kind, Vector3.ZERO)

func join(s: MillSim, a: String, b: String) -> int:
	var c := s.new_cable("power", MillMap.CABLE); ok(s.plug(c, 0, a, s.free_port(a)) == "", "plug into " + a); ok(s.plug(c, 1, b, s.free_port(b)) == "", "plug into " + b); return c

func _initialize() -> void:
	_first_light(); _burner(); _trips(); _flow(); _ports(); _grind_and_print(); _coolant(); _phases(); _mill(); _way_out(); _tray(); _saves(); _aims(); _apart(); _enough()
	print("MILL RULES %d good, %d wrong" % [_good, _bad]); quit(1 if _bad else 0)

func _first_light() -> void:
	var s := MillSim.new(); s.start(); run(s, 1)
	ok(not s.live("balcony"), "dark to begin with"); ok(s.cables.size() == 4, "one loose cable and three phase leads")
	ok(s.cables[0].ends[0].machine == "cell" and s.cables[0].ends[1].machine == "", "one end already in the cell")
	ok(s.plug(0, 1, "balcony", 0) == "", "the other goes in the panel"); run(s, 1); ok(s.live("balcony") and s.working("balcony"), "and there is light")
	ok(s.aim()[0] != MillSim.new_game().aim()[0], "and a new aim"); s.unplug(0, 1); run(s, 1); ok(not s.live("balcony"), "pull it and it is dark")

func _burner() -> void:
	var s := MillSim.new_game(); ok(s.lever("burner") != "", "will not light without fuel"); var c := item(s, "Canister"); ok(s.fit("burner", c) == "", "canister fits"); ok(s.items[c].where == "burner0", "and stands in the cradle")
	ok(s.lever("burner") == "", "lights"); ok(is_equal_approx(s.gives("burner"), 12.0), "12 kW"); ok(s.fit("burner", item(s, "Canister")) == "", "a second"); ok(is_equal_approx(s.gives("burner"), 24.0), "24 kW"); ok(s.fit("burner", item(s, "Canister")) != "", "no room for a third")
	run(s, 60); ok(s.items[c].fuel == 1.0, "nothing burns with nothing asking")
	join(s, "burner", "grinder"); s.lever("grinder"); run(s, 60); ok(s.items[c].fuel < 1.0 and s.items[c].fuel > 0.98, "burns by the load"); s.items[c].fuel = 0.0; ok(is_equal_approx(s.gives("burner"), 18.0), "a spent one still gives 6")
	ok(s.take(c) == "", "take it out"); ok(is_equal_approx(s.gives("burner"), 12.0), "back to one")

func _trips() -> void:
	var s := MillSim.new_game(); s.fit("burner", item(s, "Canister")); s.lever("burner"); s.fit("drive", item(s, "PartRelay")); join(s, "burner", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); s.fit("hall", item(s, "PartFuse")); s.lever("hall"); s.lever("grinder"); run(s, 3)
	ok(s.working("grinder") and s.working("hall"), "10 of 12 kW holds"); for m in MillMap.MATERIALS: s.store[m] = 20
	ok(s.make("PartFuse") == "", "printer starts"); run(s, 3); ok(s.tripped and not s.live("grinder"), "13 of 12 opens the breaker"); ok(s.lever("burner") == "" and not s.tripped, "reset it"); s.lever("grinder"); run(s, 8); ok(not s.tripped, "with the grinder off it holds"); ok(s.printing == "", "and the print finishes")

func _flow() -> void:
	var s := MillSim.new_game(); s.fit("burner", item(s, "Canister")); s.lever("burner"); var a := join(s, "burner", "grinder"); var b := join(s, "printer", "grinder"); s.lever("grinder"); run(s, 1)
	ok(is_equal_approx(s.flow[a], 6.0), "6 kW runs from the first end to the second"); ok(absf(s.flow.get(b, 0.0)) < 0.01, "nothing past the grinder")
	for m in MillMap.MATERIALS: s.store[m] = 20
	s.make("Wheel"); run(s, 0.5); ok(is_equal_approx(s.flow[a], 9.0) and is_equal_approx(s.flow[b], -3.0), "printing draws 3 back along the second")
	var c := join(s, "burner", "printer"); run(s, 0.5); ok(absf(s.flow[a]) + absf(s.flow[c]) > 8.9, "a ring of cable still adds up"); ok(s.load_of("burner") > 0.7, "load is known")

func _ports() -> void:
	var s := MillSim.new_game(); var c := s.new_cable("power", 15.0); ok(s.plug(c, 0, "ring", 0) != "", "a power cable does not fit the ring"); ok(s.plug(1, 1, "grinder", 0) != "", "nor a phase lead the grinder")
	ok(s.plug(c, 0, "cell", 0) != "", "one plug to a port"); ok(s.plug(c, 0, "grinder", 0) == "", "fits"); ok(s.plug(c, 1, "grinder", 1) != "", "not both ends in one machine"); ok(s.plug(c, 1, "burner", 99) != "", "no such port"); ok(s.plug(c, 1, "nowhere", 0) != "", "no such machine")

func _grind_and_print() -> void:
	var s := MillSim.new_game(); var j := item(s, "JunkCoil"); ok(not s.grind(j), "a still grinder eats nothing"); s.fit("burner", item(s, "Canister")); s.lever("burner"); join(s, "burner", "grinder"); s.lever("grinder"); run(s, 1)
	ok(s.grind(j) and s.items[j].where == "gone" and s.store.copper == 3, "a winding is three copper"); ok(not s.grind(j), "only once"); ok(s.make("PartFuse") != "", "no resin, no fuse"); ok(s.store.copper == 3, "and nothing taken")
	s.grind(item(s, "JunkCase")); ok(s.make("PartFuse") != "", "the printer needs power"); join(s, "grinder", "printer"); run(s, 0.2); ok(s.make("PartFuse") == "", "now it prints"); ok(s.store.copper == 1 and s.store.resin == 2, "paid for"); ok(s.make("PartFuse") != "", "one at a time"); run(s, 6)
	ok(s.items.values().any(func(i: Dictionary) -> bool: return i.kind == "PartFuse" and i.where == "tray_out"), "a fuse in the chamber"); ok(s.wanted()[0] == "PartFuse", "what is wanted comes first")
	ok(s.fit("grinder", j) != "", "scrap is not a part"); var f := item(s, "PartRelay"); ok(s.fit("hall", f) != "", "the wrong part is refused")

func _coolant() -> void:
	var s := MillSim.new_game(); ok(s.turn(0) != "", "no wheel on the first valve"); ok(s.fit("coolant", item(s, "Wheel")) == "", "fit one"); ok(not s.cool(), "no flow without power"); s.fit("burner", item(s, "Canister")); s.lever("burner"); join(s, "burner", "coolant"); s.lever("coolant"); run(s, 6)
	ok(not s.cool() and s.leaking() > 0.0, "one branch is spraying"); while s.valves[2] != 0: s.turn(2)
	ok(s.leaking() == 0.0, "closed"); var good := 0
	for a in 5:
		for b in 5: s.valves[0] = a; s.valves[1] = b; good += int(s.settled())
	ok(good >= 1 and good <= 3, "few settings are right: %d" % good); s.valves[0] = 4; s.valves[1] = 2; run(s, 8); ok(s.cool(), "both needles in the green")

func _phases() -> void:
	var s := MillSim.new_game(); ok(s.phase() == 0, "leads hanging"); var way := {}
	for p: Array in [[0, 1, 2], [1, 2, 0], [2, 0, 1], [1, 0, 2], [0, 2, 1], [2, 1, 0]]:
		for k in 3: s.unplug(1 + k, 1)
		for k in 3: s.plug(1 + k, 1, "ring", p[k])
		way[str(p)] = s.phase()
	ok(way.values() == [1, 1, 1, -1, -1, -1], "three orders run it forward and three back")

func _ready_mill(s: MillSim) -> void:
	for k in 2: s.fit("burner", s.add("Canister", Vector3.ZERO))
	s.lever("burner"); join(s, "burner", "coolant"); s.fit("coolant", s.add("Wheel", Vector3.ZERO)); s.lever("coolant"); s.valves = [4, 2, 0]; s.fit("drive", s.add("PartRelay", Vector3.ZERO)); join(s, "burner", "post1"); join(s, "post1", "drive")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 10)

func _mill() -> void:
	var s := MillSim.new_game(); ok(s.lever("drive") != "", "says what is wrong"); ok(s.faults().size() == 5, "five things wrong"); _ready_mill(s); ok(s.faults().is_empty(), "all put right: " + str(s.faults()))
	s.unplug(1, 1); s.unplug(2, 1); s.plug(1, 1, "ring", 1); s.plug(2, 1, "ring", 0); ok(s.lever("drive") == "", "starts"); run(s, 2); ok(s.spin < 0.0, "backwards"); run(s, 5); ok(not s.on.drive and not s.flags.has("mill"), "and stops itself")
	s.unplug(1, 1); s.unplug(2, 1); s.plug(1, 1, "ring", 0); s.plug(2, 1, "ring", 1); run(s, 5); ok(s.lever("drive") == "", "again"); while not s.flags.has("mill") and s.time < 9999.0: s.step(0.05)
	ok(s.live("post3"), "the bus is live on the very step the mill comes up"); run(s, 20); ok(s.spin > 0.99 and s.flags.has("mill"), "turning"); ok(s.live("post3") and s.live("post4"), "the bus is live the length of the hall")
	var m: int = s.store.metal; run(s, 60); ok(s.store.metal > m, "and it gives metal"); s.lever("burner"); run(s, 5); ok(s.spin > 0.99, "it feeds itself now"); run(s, 900); ok(s.store.metal <= MillSim.PILE, "to a limit")

func _way_out() -> void:
	var s := MillSim.new_game(); _ready_mill(s); s.lever("drive"); run(s, 20); ok(s.lever("blast") != "", "no power at the door"); join(s, "post3", "blast"); run(s, 1); ok(s.lever("blast") != "", "a wreck on the track"); for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	ok(s.lever("blast") == "", "opens"); run(s, 30); ok(s.open >= 1.0, "all the way"); join(s, "post4", "commons"); run(s, 1); ok(s.working("commons") and s.flags.has("commons"), "the garden is lit")

func _tray() -> void:
	var s := MillSim.new_game(); ok(s.stow(item(s, "JunkMotor")) != "", "a motor does not fit the tray"); for k in MillSim.TRAY: ok(s.stow(s.add("PartFuse", Vector3.ZERO)) == "", "stow")
	ok(s.stow(s.add("PartFuse", Vector3.ZERO)) != "", "full"); ok(s.tray().size() == MillSim.TRAY, "four on the back"); ok(s.fit("hall", s.tray()[0]) == "", "fit straight from the tray"); ok(s.tray().size() == MillSim.TRAY - 1, "one fewer")
	var c := item(s, "CableCoil"); var n := s.uncoil(c); ok(n >= 0 and s.items[c].where == "gone" and is_equal_approx(s.cables[n].length, 15.0), "a coil becomes a cable"); var back := s.coil(n); ok(back >= 0 and s.items[back].kind == "CableCoil" and not s.cables.has(n), "and back"); ok(s.coil(0) < 0, "not while it is plugged in"); ok(s.coil(1) < 0, "nor a phase lead")

## Anything that is not working gear can be cut up where it lies, for half of what the grinder gives.
func _apart() -> void:
	var s := MillSim.new_game()
	for kind: String in MillMap.ITEMS:
		var n := s.add(kind, Vector3(1, 0, 1)); var had := s.store.duplicate(); var count := s.items.size(); var why := s.uncuttable(n); var works := not (kind.begins_with("Junk") or kind.begins_with("Skip") or MillMap.INTO.has(kind))
		ok((why != "") == works, "%s: %s" % [kind, why]); var secs := 0.0
		while secs < 12.0 and not s.apart(n, 0.1): secs += 0.1
		if works: ok(s.items[n].where == "world" and s.store == had, kind + " is left whole"); continue
		ok(secs >= 0.5 and secs <= 5.0 and s.items[n].where == "gone", "%s comes apart in %.1f s" % [kind, secs])
		if MillMap.INTO.has(kind): ok(s.items.size() >= count + 1 and s.store == had, kind + " breaks into things"); continue
		var got := 0; var whole := 0
		for m: String in s.store: got += s.store[m] - had[m]; whole += MillMap.ITEMS[kind][3].get(m, 0); ok(s.store[m] - had[m] <= MillMap.ITEMS[kind][3].get(m, 0), "never more than is in it")
		ok(got >= 1 and got <= ceili(whole * 0.5), "%s: %d of %d" % [kind, got, whole])
	ok(not s.flags.has("ground"), "which is not the same as the grinder"); ok(s.take(s.add("Crate", Vector3.ZERO)) != "", "a crate is too heavy to lift")

## There is always something to aim at, whatever has been done and in whatever order.
func _aims() -> void:
	var s := MillSim.new_game(); var last := ""; var changed := 0
	for f: String in ["balcony", "ground", "hall", "mill", "open", "commons", "shoot", "hauler"]:
		s.flags[f] = true; var a: Array[String] = s.aim(); ok(a.size() == 2 and a[0] != "" and a[1] != "", "an aim after " + f); changed += int(str(a) != last); last = str(a)
	ok(changed == 8, "a new one each time: %d" % changed)
	s = MillSim.new_game(); s.flags.balcony = true; s.flags.ground = true; s.store.copper = 2; s.store.resin = 1; ok(s.aim()[0] == "Power the printer", "the printer wants power before it is any use")

func _saves() -> void:
	var s := MillSim.new_game(); _ready_mill(s); s.lever("drive"); run(s, 20); s.items[5].at = Vector3(1, 2, 3); s.me.at = Vector3(4, 0, 50); var text := JSON.stringify(s.save()); var t := MillSim.new_game(); ok(t.restore(JSON.parse_string(text)), "loads"); ok(JSON.stringify(t.save(), "", true) == JSON.stringify(s.save(), "", true), "saving again gives the same file"); run(t, 1)
	ok(t.flags.has("mill") and t.spin > 0.9 and t.items[5].at.is_equal_approx(Vector3(1, 2, 3)) and t.me.at.is_equal_approx(Vector3(4, 0, 50)), "as it was"); ok(t.cables.size() == s.cables.size() and t.live("post3"), "cables too")
	var had := t.items.keys(); var n := t.add("Wheel", Vector3.ZERO); ok(n not in had, "new things get new numbers")
	for broken: Variant in [null, 4, [], {}, {"v": 6}, {"v": 6, "items": 3, "cables": "x"}, {"v": 6, "items": {"a": {"kind": "Bomb"}}, "cables": {}, "store": {"metal": "lots"}}, {"v": 6, "items": {"1": {"kind": "JunkFan", "where": "world", "at": [NAN, 0, 0]}}, "cables": {}}]:
		var u := MillSim.new_game(); var was := u.items.size(); ok(not u.restore(broken) and u.items.size() == was, "a broken save changes nothing: " + str(broken).left(40))

## Whatever is ground up first, there is enough lying about to finish.
func _enough() -> void:
	var s := MillSim.new_game(); var have := {"metal": 0, "copper": 0, "chips": 0, "resin": 0}; var need := have.duplicate()
	for i: Dictionary in s.items.values():
		if (i.kind as String).begins_with("Junk") and i.at.z < 60.0:
			for m: String in MillMap.ITEMS[i.kind][3]: have[m] += MillMap.ITEMS[i.kind][3][m]
	for r: String in ["PartFuse", "Wheel", "PartRelay", "PartCell", "CableCoil", "CableCoil", "Canister"]:
		for m: String in MillMap.RECIPES[r][0]: need[m] += MillMap.RECIPES[r][0][m]
	for m: String in need: ok(have[m] >= need[m] * 1.5, "%s: %d lying about, %d needed" % [m, have[m], need[m]])
	for r: String in MillMap.RECIPES:
		var back: Dictionary = MillMap.ITEMS[r][3]; for m: String in back: ok(back[m] <= MillMap.RECIPES[r][0].get(m, 0), "no free %s from grinding a %s" % [m, r])
