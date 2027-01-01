extends SceneTree
## The rules of the mill hall, without any pictures. godot --headless -s tests/mill.gd   PART=1, 2 or 3 for one third of it.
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
	var part := OS.get_environment("PART")
	if part in ["", "1"]: _all_but_the_long()
	if part in ["", "2"]: _troubles()
	if part in ["", "3"]: _idle()
	print("MILL RULES %d good, %d wrong" % [_good, _bad]); quit(1 if _bad else 0)

func _all_but_the_long() -> void:
	_first_light(); _eases(); _pilot(); _trips(); _flow(); _ports(); _grind_and_print(); _reclaim(); _keys(); _coolant(); _water(); _phases(); _mill(); _way_out(); _tray(); _saves(); _aims(); _apart(); _enough()
	_opening(); _sags(); _sheds(); _wheel(); _hot_lines(); _sticks(); _power_saves(); _port(); _digs(); _wears(); _ice(); _rock_saves()

func _first_light() -> void:
	var s := MillSim.new(); s.start(); run(s, 1)
	ok(not s.live("balcony"), "dark to begin with"); ok(s.cables.size() == 5, "one loose cable, three phase leads and the line to a lamp a long way off")
	ok(s.cables[0].ends[0].machine == "cell" and s.cables[0].ends[1].machine == "", "one end already in the cell")
	ok(s.plug(0, 1, "balcony", 0) == "", "the other goes in the panel"); run(s, 1); ok(s.live("balcony") and s.working("balcony"), "and there is light")
	ok(s.aim()[0] != MillSim.new_game().aim()[0], "and a new aim"); s.unplug(0, 1); run(s, 1); ok(not s.live("balcony"), "pull it and it is dark")

## The droid's lamp turns itself down for what is close, by all it sees.
func _eases() -> void:
	var far := MillGame.LAMP_NEAR; var open: Array[float] = [far, far, far, far, far]; var nose: Array[float] = [0.3, 0.3, 0.3, 0.3, 0.3]; var edge: Array[float] = [far, 0.3, far, far, far]; var in_it: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
	ok(MillGame.eased(open) == 1.0, "with nothing close the lamp is at full")
	ok(MillGame.eased(nose) < 0.2, "with its nose on the wall it is well down: %.2f" % MillGame.eased(nose))
	ok(MillGame.eased(edge) > MillGame.eased(nose) * 2.0 and MillGame.eased(edge) < 1.0, "one thing at the side takes less off it: %.2f" % MillGame.eased(edge))
	ok(MillGame.eased(in_it) == MillGame.LAMP_LEAST, "and it never goes out")
	ok(MillGame.eased(open, 0.35) < 0.35, "a rail before its nose, that every look goes past, takes it down as well: %.2f" % MillGame.eased(open, 0.35)); ok(MillGame.eased(open, 1.6) > 0.6, "but one a step off hardly: %.2f" % MillGame.eased(open, 1.6)); ok(MillGame.eased(nose, 0.35) <= MillGame.eased(nose), "and never up")


func _pilot() -> void:
	var s := MillSim.new_game(); ok(s.lever("pilot") != "", "will not light without fuel"); var c := item(s, "Canister"); ok(s.fit("pilot", c) == "", "canister fits"); ok(s.items[c].where == "pilot0", "and stands in the cradle")
	ok(s.lever("pilot") == "", "lights"); ok(is_equal_approx(s.gives("pilot"), 12.0), "12 kW"); ok(s.fit("pilot", item(s, "Canister")) == "", "a second"); ok(is_equal_approx(s.gives("pilot"), 24.0), "24 kW"); ok(s.fit("pilot", item(s, "Canister")) != "", "no room for a third")
	run(s, 60); ok(s.items[c].fuel == 1.0, "nothing burns with nothing asking")
	join(s, "pilot", "grinder"); s.lever("grinder"); run(s, 60); ok(s.items[c].fuel < 1.0 and s.items[c].fuel > 0.98, "burns by the load"); s.items[c].fuel = 0.0; ok(is_equal_approx(s.gives("pilot"), 18.0), "a spent one still gives 6")
	ok(s.take(c) == "", "take it out"); ok(is_equal_approx(s.gives("pilot"), 12.0), "back to one")

func _trips() -> void:
	var s := MillSim.new_game(); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); s.fit("drive", item(s, "PartRelay")); join(s, "pilot", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); s.fit("hall", item(s, "PartFuse")); s.lever("hall"); s.lever("grinder"); run(s, 3)
	ok(s.working("grinder") and s.working("hall"), "10 of 12 kW holds"); for m in MillMap.MATERIALS: s.store[m] = 20
	ok(s.make("PartFuse") == "", "printer starts"); run(s, 9); ok(not s.tripped and s.working("grinder") and s.working("hall"), "13 of 12 only sags"); ok(s.printing == "", "and the print finishes")
	# Nothing left to let go of: the breaker is the last thing there is.
	s = MillSim.new_game(); s.fit("pilot", item(s, "Canister")); s.items[s.fuel_in(0)].fuel = 0.0; s.lever("pilot"); join(s, "pilot", "printer"); s.unplug(0, 0); s.plug(0, 1, "balcony", 0); var c := s.new_cable("power", 15.0); s.plug(c, 0, "cell", 0); s.plug(c, 1, "printer", 1); run(s, 2)
	ok(s.live("printer") and not s.tripped, "cell and pilot together"); s._trip(s.net_of("pilot")); ok(s.tripped and s.gives("pilot") == 0.0, "the breaker opens"); ok(s.lever("pilot") == "" and not s.tripped and s.gives("pilot") == 6.0, "and is put back with its own switch")
	# A thing with its switch on and no power says what it would have lived on.
	s = MillSim.new_game(); ok("plugged" in s.dark("lance"), "nothing plugged in: " + s.dark("lance")); join(s, "lance", "post2"); ok("Mill 1" in s.dark("lance"), "what lives off the mill says so: " + s.dark("lance")); ok(s.lever("lance") == s.dark("lance"), "at its switch as well")
	join(s, "pilot", "hall"); ok("generator" in s.dark("hall"), "and what lives off the generator: " + s.dark("hall")); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); ok(s.dark("hall") == "", "with power there is nothing to say")

func _flow() -> void:
	var s := MillSim.new_game(); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); var a := join(s, "pilot", "grinder"); var b := join(s, "printer", "grinder"); s.lever("grinder"); run(s, 1)
	ok(is_equal_approx(s.flow[a], 6.0), "6 kW runs from the first end to the second"); ok(absf(s.flow.get(b, 0.0)) < 0.01, "nothing past the grinder")
	for m in MillMap.MATERIALS: s.store[m] = 20
	s.make("Grip"); run(s, 0.5); ok(is_equal_approx(s.flow[a], 9.0) and is_equal_approx(s.flow[b], -3.0), "printing draws 3 back along the second")
	var c := join(s, "pilot", "printer"); run(s, 0.5); ok(absf(s.flow[a]) + absf(s.flow[c]) > 8.9, "a ring of cable still adds up"); ok(s.load_of("pilot") > 0.7, "load is known")

func _ports() -> void:
	var s := MillSim.new_game(); var c := s.new_cable("power", 15.0); ok(s.plug(c, 0, "ring", 0) != "", "a power cable does not fit the ring"); ok(s.plug(1, 1, "grinder", 0) != "", "nor a phase lead the grinder")
	ok(s.plug(c, 0, "cell", 0) != "", "one plug to a port"); ok(s.plug(c, 0, "grinder", 0) == "", "fits"); ok(s.plug(c, 1, "grinder", 1) != "", "not both ends in one machine"); ok(s.plug(c, 1, "pilot", 99) != "", "no such port"); ok(s.plug(c, 1, "nowhere", 0) != "", "no such machine")

func _grind_and_print() -> void:
	var s := MillSim.new_game(); var j := item(s, "JunkCoil"); ok(not s.grind(j), "a still grinder eats nothing"); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); join(s, "pilot", "grinder"); s.lever("grinder"); run(s, 1)
	ok(s.grind(j) and s.items[j].where == "gone" and s.store.copper == 3, "a winding is three copper"); ok(not s.grind(j), "only once"); ok(s.make("PartFuse") != "", "no resin, no fuse"); ok(s.store.copper == 3, "and nothing taken")
	s.grind(item(s, "JunkCase")); ok(s.make("PartFuse") != "", "the printer needs power"); join(s, "grinder", "printer"); run(s, 0.2); ok(s.make("PartFuse") == "", "now it prints"); ok(s.store.copper == 1 and s.store.resin == 2, "paid for"); ok(s.make("PartFuse") != "", "one at a time"); run(s, 6)
	ok(s.items.values().any(func(i: Dictionary) -> bool: return i.kind == "PartFuse" and i.where == "tray_out"), "a fuse in the chamber"); ok(s.wanted()[0] == "PartFuse", "what is wanted comes first")
	for kind: String in MillMap.LEARNS: # what it is fed whole, it can make another of
		ok(not s.knows(kind) and s.make(kind) != "" and "learn" in s.uncuttable(s.add(kind, Vector3.ZERO)), "no pattern for a %s yet" % kind); ok(s.grind(s.add(kind, Vector3.ZERO)) and s.knows(kind) and s.events.back().what == "ground" and s.events.any(func(e: Dictionary) -> bool: return e.what == "learned" and e.kind == kind), "and then there is"); ok(s.uncuttable(s.add(kind, Vector3.ZERO)) == "That still works.", "which it says no more about")
	for m: String in s.store: s.store[m] = 9
	s.items[s.in_place("tray_out")].where = "world"; ok(s.make("PartDrill") == "", "another drill"); run(s, 15.0); ok(s.items[s.in_place("tray_out")].kind == "PartDrill", "in the chamber")
	ok(s.fit("grinder", j) != "", "scrap is not a part"); var f := item(s, "PartRelay"); ok(s.fit("hall", f) != "", "the wrong part is refused")

## Two bays, one store. What is too heavy to lift can be dragged, and only that.
func _reclaim() -> void:
	var s := MillSim.new_game(); s.fit("pilot", item(s, "Canister")); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); join(s, "pilot", "grinder2"); var crate := item(s, "Crate"); var pipe := item(s, "JunkPipe")
	ok(s.lever("grinder2") == "" and s.working("grinder2") and not s.working("grinder"), "the far bay runs by itself"); ok(not s.grind(pipe), "the near one is still"); ok(s.grind(pipe, "grinder2") and s.store.metal == 2, "the far one feeds the same store")
	ok(s.take(crate) != "" and s.haul(crate) == "", "a crate is dragged, not lifted"); ok(s.haul(item(s, "JunkMotor")) != "", "a motor is lifted, not dragged"); ok(s.grind(crate, "grinder2") and s.store.metal == 6, "and goes in whole"); ok(s.haul(crate) != "", "once gone it is gone")
	ok(not s.grind(item(s, "JunkFan"), "printer") and not s.grind(item(s, "JunkFan"), "nowhere"), "only a grinder grinds")

func _coolant() -> void:
	var s := MillSim.new_game(); ok(s.slide(0, 1.0) != "" and s.valves[0] == 1.0, "no grip on the first line"); ok(s.fit("coolant", item(s, "Grip")) == "", "fit one"); ok(not s.cool(), "no flow without power"); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); join(s, "pilot", "coolant"); s.lever("coolant"); run(s, 6)
	ok(not s.cool() and s.leaking() > 0.0, "one line is spraying"); for k in 90: s.slide(2, -0.05)
	ok(s.valves[2] == 0.0 and s.leaking() == 0.0, "pushed home, it is shut, and goes no further"); for k in 90: s.slide(2, 0.05)
	ok(s.valves[2] == 4.0, "and it comes out only so far"); s.valves[2] = 0.0; s.events.clear(); s.slide(2, -0.1); ok(s.events.is_empty(), "nothing is heard of a grip that does not move")
	s.slide(2, 0.1); ok(s.events.is_empty(), "nor of one on its way"); s.slide(2, -0.2); ok(s.events.size() == 1 and s.events[0].what == "valve", "it knocks when it comes home")
	var good := 0
	for a in 41:
		for b in 41: s.valves[0] = a / 10.0; s.valves[1] = b / 10.0; good += int(s.settled())
	ok(good > 20 and good < 200, "few places are right, but there is room for a hand: %d of 1681" % good); s.valves = [4.0, 2.0, 0.0]; run(s, 12); ok(s.cool(), "both frosts at their marks")
	s.lever("coolant"); run(s, 2); ok(s.frost[0] > 0.1 and not s.cool(), "frost takes a while to go"); run(s, 20); ok(s.frost[0] < 0.1, "and goes")

## What the pilot makes besides power: water, as much of it as the gas it used.
func _water() -> void:
	var s := _fed(2, ["hall"]); join(s, "pilot", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); s.lever("grinder"); s.lever("hall"); run(s, 60); var per: float = s.dish / (s.net_of("pilot").demand * 60.0) * 18000.0
	ok(absf(per - MillSim.WATERS) < 0.1, "%.2f litres to a canister" % per); s.dish = MillSim.DISH - 0.0001; run(s, 30); ok(s.dish == MillSim.DISH, "the rest runs over")
	var t := MillSim.new_game(); ok(t.restore(JSON.parse_string(JSON.stringify(s.save()))) and absf(t.dish - s.dish) < 0.001, "it is still there after a rest"); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); d.dish = "full"; ok(not t.restore(d), "a dish of nonsense is refused")
	s.lever("pilot"); s.dish = 1.0; run(s, 30); ok(s.dish == 1.0, "no power, no water")

func _phases() -> void:
	var s := MillSim.new_game(); ok(s.phase() == 0, "leads hanging"); var way := {}
	for p: Array in [[0, 1, 2], [1, 2, 0], [2, 0, 1], [1, 0, 2], [0, 2, 1], [2, 1, 0]]:
		for k in 3: s.unplug(1 + k, 1)
		for k in 3: s.plug(1 + k, 1, "ring", p[k])
		way[str(p)] = s.phase()
	ok(way.values() == [1, 1, 1, -1, -1, -1], "three orders run it forward and three back")

func _ready_mill(s: MillSim, fuel := true) -> void:
	if fuel: for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	if fuel: s.lever("pilot")
	join(s, "pilot", "coolant"); s.fit("coolant", s.add("Grip", Vector3.ZERO)); s.lever("coolant"); s.valves = [4.0, 2.0, 0.0]; s.fit("drive", s.add("PartRelay", Vector3.ZERO)); join(s, "pilot", "post1"); join(s, "post1", "drive")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 10)

func _mill() -> void:
	var s := MillSim.new_game(); ok(s.lever("drive") != "", "says what is wrong"); ok(s.faults().size() == 5, "five things wrong"); _ready_mill(s); ok(s.faults().is_empty(), "all put right: " + str(s.faults()))
	s.unplug(1, 1); s.unplug(2, 1); s.plug(1, 1, "ring", 1); s.plug(2, 1, "ring", 0); ok(s.lever("drive") == "", "starts"); run(s, 2); ok(s.spin < 0.0, "backwards"); run(s, 5); ok(not s.on.drive and not s.flags.has("mill"), "and stops itself")
	s.unplug(1, 1); s.unplug(2, 1); s.plug(1, 1, "ring", 0); s.plug(2, 1, "ring", 1); run(s, 5); ok(s.lever("drive") == "", "again"); while not s.flags.has("mill") and s.time < 9999.0: s.step(0.05)
	ok(s.live("post3"), "the bus is live on the very step the mill comes up"); run(s, 20); ok(s.spin > 0.99 and s.flags.has("mill"), "turning"); ok(s.live("post3") and s.live("post4"), "the bus is live the length of the hall")
	var m: int = s.store.metal; run(s, 60); ok(s.store.metal == m, "it gives nothing for nothing"); s.intake.hopper[1] = 2.0; run(s, 60); ok(s.store.metal > m, "and metal once it is fed"); s.lever("pilot"); run(s, 5); ok(s.spin > 0.99, "it feeds itself now"); for k in 30: s.intake.hopper[1] = 2.0; run(s, 30)
	ok(s.store.metal == MillSim.PILE, "to a limit: %d" % s.store.metal)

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
		if kind == "Steel": continue
		var n := s.add(kind, Vector3(1, 0, 1)); var had := s.store.duplicate(); var count := s.items.size(); var why := s.uncuttable(n); var works := not (kind.begins_with("Junk") or kind.begins_with("Ore") or kind.begins_with("Sled") or kind == "Rubble" or MillMap.INTO.has(kind))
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
	for f: String in ["balcony", "ground", "hall", "mill", "fed", "open", "commons", "shoot", "row", "door", "ended", "hauler"]:
		s.flags[f] = true; var a: Array[String] = s.aim(); ok(a.size() == 2 and a[0] != "" and a[1] != "", "an aim after " + f); changed += int(str(a) != last); last = str(a)
	ok(changed == 12, "a new one each time: %d" % changed)
	s = MillSim.new_game(); s.flags.balcony = true; s.flags.ground = true; s.store.copper = 2; s.store.resin = 1; ok(s.aim()[0] == "Light the hall", "what is wanted, not the steps to it")
	for f: String in ["balcony", "ground", "hall", "climber", "hauler", "mill", "fed", "open", "commons"]:
		s.flags[f] = true; ok(s.aim().all(func(t: String) -> bool: return not ["cut the", "cable it", "plug", "throw the switch", "coil"].any(func(w: String) -> bool: return w in t.to_lower())), "it does not say how: %s" % [s.aim()])

func _saves() -> void:
	var s := MillSim.new_game(); _ready_mill(s); s.lever("drive"); run(s, 20); s.items[5].at = Vector3(1, 2, 3); s.me.at = Vector3(4, 0, 50); var text := JSON.stringify(s.save()); var t := MillSim.new_game(); ok(t.restore(JSON.parse_string(text)), "loads"); ok(JSON.stringify(t.save(), "", true) == JSON.stringify(s.save(), "", true), "saving again gives the same file"); run(t, 1)
	ok(t.flags.has("mill") and t.spin > 0.9 and t.items[5].at.is_equal_approx(Vector3(1, 2, 3)) and t.me.at.is_equal_approx(Vector3(4, 0, 50)), "as it was"); ok(t.cables.size() == s.cables.size() and t.live("post3"), "cables too")
	var had := t.items.keys(); var n := t.add("Grip", Vector3.ZERO); ok(n not in had, "new things get new numbers")
	for broken: Variant in [null, 4, [], {}, {"v": 7}, {"v": 9}, {"v": 10}, {"v": 11}, {"v": 9, "items": 3, "cables": "x"}, {"v": 9, "items": {"a": {"kind": "Bomb"}}, "cables": {}, "store": {"metal": "lots"}}, {"v": 9, "items": {"1": {"kind": "JunkFan", "where": "world", "at": [NAN, 0, 0]}}, "cables": {}}]:
		var u := MillSim.new_game(); var was := u.items.size(); ok(not u.restore(broken) and u.items.size() == was, "a broken save changes nothing: " + str(broken).left(40))

## Whatever is ground up first, there is enough lying about to finish.
func _enough() -> void:
	var s := MillSim.new_game(); var have := {"metal": 0, "copper": 0, "chips": 0, "resin": 0}; var need := have.duplicate()
	for i: Dictionary in s.items.values():
		if (i.kind as String).begins_with("Junk") and i.at.z < 60.0:
			for m: String in MillMap.ITEMS[i.kind][3]: have[m] += MillMap.ITEMS[i.kind][3][m]
	for r: String in ["PartFuse", "Grip", "PartRelay", "PartArm", "CableCoil", "CableCoil", "Canister"]:
		for m: String in MillMap.RECIPES[r][0]: need[m] += MillMap.RECIPES[r][0][m]
	for m: String in need: ok(have[m] >= need[m] * 1.5, "%s: %d lying about, %d needed" % [m, have[m], need[m]])
	for r: String in MillMap.RECIPES:
		var back: Dictionary = MillMap.ITEMS[r][3]; for m: String in back: ok(back[m] <= MillMap.RECIPES[r][0].get(m, 0), "no free %s from grinding a %s" % [m, r])

# --- the power economy --------------------------------------------------------------------------

## A pilot with this many full canisters, lit, and a machine or more hung on it.
func _fed(cans: int, on_it: Array) -> MillSim:
	var s := MillSim.new_game(true); s.power.luck.seed = 7
	for k in cans: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot")
	for id: String in on_it:
		if s.lacks(id) != "": s.fit(id, s.add(s.lacks(id), Vector3.ZERO))
	return s

func said(s: MillSim, what: String) -> int: return s.events.filter(func(e: Dictionary) -> bool: return e.what == what).size()

## Up to the moment the hall is lit, nothing is different from before: no sag, no trouble, no wheel.
func _opening() -> void:
	var s := MillSim.new_game(); ok(s.wanted().size() == MillMap.RECIPES.size() - 3 - MillMap.LEARNS.size() and MillMap.RECIPES.has("Gyre"), "the printer offers all it can make"); var aims: Array[String] = [s.aim()[0]]; var see := func() -> void: run(s, 30); if s.aim()[0] != aims.back(): aims.append(s.aim()[0])
	s.plug(0, 1, "balcony", 0); see.call(); s.fit("pilot", item(s, "Canister")); see.call(); s.lever("pilot"); see.call(); join(s, "pilot", "grinder"); see.call(); s.lever("grinder"); run(s, 1); for kind: String in ["JunkCoil", "JunkCase"]: s.grind(item(s, kind))
	see.call(); join(s, "grinder", "printer"); see.call(); ok(s.make("PartFuse") == "", "a fuse"); run(s, 5.1); var f := s.in_place("tray_out"); ok(f >= 0, "in five seconds, as ever"); s.take(f); see.call(); s.fit("hall", f); see.call(); join(s, "printer", "hall")
	# However long it is left like this, the ship leaves a newcomer alone.
	for k in 2400: s.step(1.0)
	ok(aims == (["Get some light", "Start the generator", "Feed the ship", "Light the hall"] as Array[String]), "the same aims in the same order: %s" % [aims])
	var odd := s.events.filter(func(e: Dictionary) -> bool: return e.what not in ["plug", "fit", "lever", "ground", "print", "printed", "first", "spent", "remember"]); ok(odd.is_empty(), "and nothing new has happened: %s" % [odd]); ok(s.power.ailing(s).is_empty() and s.sag("grinder") == 0.0, "nothing ails")
	ok(s.lever("hall") == "", "the switch"); run(s, 1); ok(s.flags.has("hall") and s.working("hall") and s.sag("hall") == 0.0, "and the hall is lit, at full brightness")

func _sags() -> void:
	var s := _fed(1, ["hall"]); var c := join(s, "pilot", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); s.lever("grinder"); s.lever("hall"); run(s, 1)
	ok(s.sag("hall") == 0.0 and s.pace("grinder") == 1.0, "10 of 12 is full brightness"); for m in MillMap.MATERIALS: s.store[m] = 20
	s.make("PartRelay"); run(s, 1); ok(absf(s.sag("hall") - 1.0 / 13.0) < 0.001, "13 of 12 dims by a thirteenth: %.3f" % s.sag("hall")); ok(is_equal_approx(s.sag("hall"), s.sag("grinder")), "everything on it alike"); ok(is_equal_approx(s.flow[c], 12.0), "the cable carries what there is")
	run(s, 6.2); ok(s.printing != "", "a print takes longer"); run(s, 0.6); ok(s.printing == "", "but not much"); run(s, 0.2); ok(s.sag("hall") == 0.0, "and the lamps come back up"); ok(said(s, "shed") == 0 and not s.tripped, "nothing was lost by it")
	ok(s.sag("blast") == 0.0 and s.pace("blast") == 0.0, "a dead machine does not sag, it stands")
	# One canister starts the mill, if the hall goes dark for it.
	s = _fed(1, ["hall"]); for f: String in ["balcony", "ground", "hall"]: s.flags[f] = true
	_ready_mill(s, false); s.flags.hauler = true; join(s, "drive", "hall"); s.lever("hall"); run(s, 1); ok("less" in s.aim()[1] or "off" in s.aim()[1], "it says there is not enough: " + s.aim()[1]); s.lever("drive"); run(s, 6); ok(not s.on.drive and s.on.hall, "19 of 12: it lets go of the drive")
	s.lever("hall"); ok(s.aim()[1].begins_with("Nothing ails it"), "with the lamps off it will do"); s.lever("drive"); run(s, 13); ok(not s.flags.has("mill") and s.spin > 0.7, "slower than it was"); run(s, 4); ok(s.flags.has("mill"), "but it turns")

## Too much by half, and the ship lets go of the last thing that came on. Never the lot.
func _sheds() -> void:
	var s := _fed(1, ["hall", "coolant"]); join(s, "pilot", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); join(s, "pilot", "coolant"); s.lever("coolant"); s.lever("hall"); s.lever("grinder"); run(s, 10); ok(s.on.grinder and s.on.hall, "13 holds")
	s.lever("hall"); s.lever("hall"); for m in MillMap.MATERIALS: s.store[m] = 20
	join(s, "pilot", "commons"); s.make("PartArm"); run(s, 2); ok(s.strain("hall") > 0.3 and s.on.commons and s.sag("hall") > 0.33, "21 of 12: it groans first"); run(s, 3); ok(not s.on.commons and s.on.hall and s.on.grinder and s.on.coolant, "then lets go of what was plugged in last"); ok(said(s, "shed") == 1 and not s.tripped, "one thing, once"); run(s, 60); ok(said(s, "shed") == 1 and s.strain("hall") == 0.0, "and no more")
	ok(s.lever("commons") == "", "it can be put back"); s.lever("grinder"); run(s, 30); ok(s.on.commons and s.on.hall, "once something else is off")
	# The cell cannot run a grinder, and does not go dark for trying.
	s = MillSim.new_game(); s.plug(0, 1, "balcony", 0); join(s, "balcony", "grinder"); s.lever("grinder"); run(s, 6); ok(s.working("balcony") and not s.on.grinder, "the balcony stays lit")
	# A mill that feeds the bus is what everything hangs on, so it is never the thing let go.
	s = MillSim.new_game(); _ready_mill(s); s.lever("drive"); run(s, 20); ok(s.power._last_on(s, s.net_of("drive")) == "coolant", "not the running mill")

func _wheel() -> void:
	ok(not MillSim.new_game(false).items.values().any(func(i: Dictionary) -> bool: return i.kind == "Gyre"), "no wheel without its model"); var s := MillSim.new_game(true); var w := -1
	for n: int in s.items: if s.items[n].kind == "Gyre": w = n
	ok(w >= 0 and s.items[w].fuel > 0.2 and s.items[w].at.z > 45.0, "one lies down the hall, still turning after a century"); var had: float = s.items[w].fuel; run(s, 600); ok(s.items[w].fuel == had, "and it never runs down by itself"); ok(s.stow(w) != "" and s.uncuttable(w) != "", "not for the tray, nor the torch")
	ok(s.dock(w, "ring", 0) != "" and s.dock(w, "grinder", 9) != "" and s.dock(w, "nowhere", 0) != "" and s.dock(item(s, "JunkFan"), "grinder", 0) != "", "only a wheel, only in a socket"); ok(s.dock(w, "cell", 0) != "", "not one that is taken")
	# Power where no cable reaches: the far door, before any mill has turned.
	for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	for f: String in ["balcony", "ground", "hall"]: s.flags[f] = true
	s.items[w].fuel = 1.0; ok(not s.live("blast") and s.dock(w, "blast", 0) == "", "it docks at the door"); ok(s.live("blast") and s.docked("blast", 0) == w and s.free_port("blast") == 1, "and the panel wakes"); run(s, 60); ok(s.items[w].fuel == 1.0, "nothing asked, nothing spent"); var c := s.new_cable("power", 15.0); ok(s.plug(c, 0, "blast", 0) != "", "its socket is taken")
	ok(s.lever("blast") == "", "throw it"); run(s, 15); ok(s.open >= 1.0 and s.flags.has("open"), "the door opens"); ok(s.items[w].fuel > 0.3 and s.items[w].fuel < 0.45, "for about two thirds of a wheel: %.2f" % s.items[w].fuel); ok(not s.flags.has("mill") and s.aim()[0] != "See who lived here", "and what was skipped is still wanted: " + s.aim()[0]); ok(s.take(w) == "" and not s.live("blast") and s.docked("blast", 0) < 0, "take it away and the panel is dark")
	# Not enough in it: the door stops where it is, and goes on from there.
	s = MillSim.new_game(true); w = s.add("Gyre", Vector3.ZERO); s.items[w].fuel = 0.3; for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	s.dock(w, "blast", 0); s.lever("blast"); run(s, 60); ok(s.open > 0.3 and s.open < 0.7 and s.items[w].fuel == 0.0 and not s.live("blast"), "half open: %.2f" % s.open); ok(said(s, "still") == 1, "the wheel stands"); s.take(w); s.items[w].fuel = 1.0; s.dock(w, "blast", 1); run(s, 20); ok(s.open >= 1.0, "and on from there")
	# Filled only from what is spare, fast at the pilot and slowly at the cell.
	s = MillSim.new_game(true); w = s.add("Gyre", Vector3.ZERO); s.items[w].fuel = 0.0; s.plug(0, 1, "balcony", 0); s.dock(w, "balcony", 1); run(s, 90); ok(absf(s.items[w].fuel - 0.5) < 0.02, "1 kW to spare at the cell: %.2f" % s.items[w].fuel); ok(s.sag("balcony") == 0.0 and is_equal_approx(s.flow[0], 2.0), "and no dimmer for it"); run(s, 100); ok(s.items[w].fuel == 1.0 and said(s, "full") == 1 and is_equal_approx(s.flow[0], 1.0), "full, and it stops asking")
	s = _fed(1, []); w = s.add("Gyre", Vector3.ZERO); s.items[w].fuel = 0.0; s.dock(w, "pilot", 2); run(s, 46); ok(s.items[w].fuel == 1.0, "45 seconds at the pilot"); ok(s.items[s.fuel_in(0)].fuel < 1.0, "paid for in fuel")
	# Docked where it is short, it carries the peaks.
	join(s, "pilot", "grinder"); join(s, "grinder", "printer"); join(s, "printer", "hall"); s.fit("hall", s.add("PartFuse", Vector3.ZERO)); s.lever("grinder"); s.lever("hall"); for m in MillMap.MATERIALS: s.store[m] = 20
	s.make("PartRelay"); run(s, 1); ok(s.sag("hall") < 0.01 and s.items[w].fuel < 1.0, "13 of 12 with a wheel on it: no sag"); run(s, 30); ok(s.items[w].fuel == 1.0, "and it fills again after")
	# Ground down by mistake, another can be made. It comes out still.
	var n := s.add("Gyre", Vector3.ZERO); ok(s.grind(n), "the grinder is not particular"); s.take(s.in_place("tray_out")); ok(s.make("Gyre") == "", "but there is a pattern for it"); run(s, 20); ok(s.items[s.in_place("tray_out")].kind == "Gyre" and s.items[s.in_place("tray_out")].fuel == 0.0, "a new one, standing still")

func _hot_lines() -> void:
	# Too much down one line: what is beyond it goes dim. A second beside it is the cure.
	var s := _fed(2, ["hall"]); var a := join(s, "pilot", "post1"); join(s, "post1", "hall"); join(s, "post1", "grinder"); join(s, "grinder", "commons"); s.lever("hall"); s.lever("grinder"); s.power.calm = 9999.0
	run(s, 60); ok(s.heat(a) > 0.2 and s.heat(a) < 0.3, "15 kW warms a sound cable: %.2f" % s.heat(a)); ok(s.sag("hall") > 0.05 and s.sag("pilot") == 0.0, "it is dim beyond, not before"); var b := -1
	s = _fed(2, ["hall", "coolant"]); a = join(s, "pilot", "post1"); join(s, "post1", "hall"); join(s, "post1", "grinder"); join(s, "grinder", "coolant"); join(s, "hall", "commons"); s.lever("hall"); s.lever("grinder"); s.lever("coolant"); s.power.calm = 9999.0; run(s, 60); ok(s.heat(a) > 0.4, "18 kW: hotter, %.2f" % s.heat(a)); ok(said(s, "hot") == 1, "said once")
	s = _fed(2, ["hall"]); a = join(s, "pilot", "grinder"); s.lever("grinder"); s.power.tired[a] = true; s.power.calm = 9999.0; run(s, 90); ok(s.heat(a) == 1.0 and absf(s.pace("grinder") - (1.0 - MillPower.DROP)) < 0.001, "a tired line starves what is beyond it"); ok(s.working("grinder"), "but never cuts it off"); b = join(s, "grinder", "pilot"); run(s, 1); ok(is_equal_approx(s.flow[a], 3.0) and is_equal_approx(s.flow[b], -3.0), "two side by side share it"); run(s, 60); ok(s.heat(a) == 0.0 and s.pace("grinder") == 1.0, "and it runs cool")
	# Wound up and laid again it is no better; ground up it is copper.
	s.unplug(a, 0); s.unplug(a, 1); var coil := s.coil(a); ok(coil >= 0 and s.power.tired.is_empty(), "wound up"); var again := s.uncoil(coil); ok(s.power.tired.has(again), "still tired"); s.plug(again, 0, "grinder", s.free_port("grinder")); s.unplug(again, 0); ok(s.grind(s.coil(again)) and s.store.copper == 2, "good copper, though")

## A machine that sticks asks for more, and dims all that shares with it. Off and on again frees it.
func _sticks() -> void:
	var s := _fed(1, ["hall", "coolant"]); join(s, "pilot", "grinder"); join(s, "pilot", "coolant"); join(s, "grinder", "hall"); s.lever("grinder"); s.lever("hall"); run(s, 1); s.power.stuck.grinder = 0.0; s.power.calm = 9999.0; run(s, 60)
	ok(s.stuck("grinder") == 1.0 and s.net_of("grinder").demand > 12.5, "it labours"); ok(s.sag("hall") > 0.0 and s.on.hall, "and the lamps show it"); s.lever("grinder"); run(s, 0.2); ok(s.stuck("grinder") == 0.0 and said(s, "eased") == 1, "off"); s.lever("grinder"); run(s, 60); ok(s.stuck("grinder") == 0.0 and s.sag("hall") == 0.0, "and on again")
	# What the ship does to itself never makes it let go of anything.
	s = _fed(1, ["hall", "coolant"]); join(s, "pilot", "grinder"); join(s, "pilot", "coolant"); join(s, "grinder", "hall"); join(s, "hall", "commons"); s.lever("grinder"); s.lever("hall"); s.lever("coolant"); s.power.stuck.grinder = 1.0; s.power.calm = 99999.0; run(s, 120); ok(s.on.commons and s.on.hall and s.on.coolant and s.on.grinder and said(s, "shed") == 0, "18 and a sticking grinder on 12: slow, but all of it on")

## The trouble comes late, one at a time, tells of itself first, goes elsewhere once mended, and stays away a good while.
func _troubles() -> void:
	var s := _fed(2, ["hall", "coolant"]); join(s, "pilot", "grinder"); join(s, "grinder", "hall"); join(s, "pilot", "coolant"); s.lever("grinder"); s.lever("hall"); s.lever("coolant"); run(s, 1); var lit := s.time; var seen: Array[String] = []; var most := 0; var gaps: Array[float] = []; var clear := lit; var soft := true
	while seen.size() < 8 and s.time < 40000.0:
		for k in 2: s.items[s.fuel_in(k)].fuel = 1.0
		s.step(1.0); var bad := s.power.ailing(s); most = maxi(most, bad.size())
		if bad.is_empty(): continue
		gaps.append(s.time - clear); soft = soft and s.sag("hall") < 0.03 and s.sag("grinder") < 0.03
		for k in 120: s.step(1.0)
		bad = s.power.ailing(s); most = maxi(most, bad.size()); if bad.is_empty(): continue
		var t: Dictionary = bad[0]
		if t.has("machine"): seen.append(t.machine); s.lever(t.machine); s.lever(t.machine)
		else:
			seen.append("line"); var ends: Array = s.cables[t.cable].ends.duplicate(true); for e in 2: s.unplug(t.cable, e)
			ok(s.grind(s.coil(t.cable)) or not s.working("grinder"), "the old line is scrap"); var fresh := s.new_cable("power", 15.0); for e in 2: s.plug(fresh, e, ends[e].machine, ends[e].port)
		run(s, 60); ok(s.power.ailing(s).is_empty(), "mended: " + seen.back()); clear = s.time
	ok(seen.size() == 8 and most == 1, "eight in a row, never two at once: %s" % [seen]); ok("line" in seen and seen.any(func(x: String) -> bool: return x != "line"), "not always the same"); ok(gaps[0] >= 200.0 and gaps.slice(1).all(func(g: float) -> bool: return g >= 500.0), "with long quiet between: %s" % [gaps]); ok(soft, "and each begins too gently to matter")
	# Left alone it stays one trouble, for ever.
	s = _fed(2, ["hall"]); join(s, "pilot", "grinder"); join(s, "grinder", "hall"); s.lever("grinder"); s.lever("hall")
	for k in 4000: s.step(5.0); most = maxi(most, s.power.ailing(s).size())
	ok(most == 1 and s.power.tired.size() <= MillPower.TIRED_MOST and s.working("hall") and s.working("grinder"), "five hours untended: one trouble, everything still on")

func _power_saves() -> void:
	var s := _fed(1, ["hall", "coolant"]); var a := join(s, "pilot", "grinder"); join(s, "pilot", "coolant"); join(s, "grinder", "hall"); s.lever("grinder"); s.lever("hall"); s.lever("coolant"); var w := s.add("Gyre", Vector3.ZERO); s.items[w].fuel = 0.4; s.dock(w, "coolant", 1); s.power.tired[a] = true; s.power.stuck.coolant = 0.2; s.power.calm = 321.0; run(s, 20)
	var old := s.new_cable("power", 15.0); s.power.tired[old] = true; var coil := s.coil(old); var text := JSON.stringify(s.save()); var t := MillSim.new_game(); ok(t.restore(JSON.parse_string(text)), "loads"); ok(JSON.stringify(t.save(), "", true) == JSON.stringify(s.save(), "", true), "the same file again")
	ok(t.power.tired.has(a) and t.heat(a) > 0.1 and absf(t.heat(a) - s.heat(a)) < 0.001 and t.stuck("coolant") > 0.2 and t.power.order == s.power.order and is_equal_approx(t.power.calm, s.power.calm), "heat, tiredness, what sticks and what came on when"); ok(t.docked("coolant", 1) == w and absf(t.items[w].fuel - s.items[w].fuel) < 0.001 and is_equal_approx(t.sag("hall"), s.sag("hall")) or absf(t.sag("hall") - s.sag("hall")) < 0.01, "the wheel in its socket"); ok(t.power.tired.has(t.uncoil(coil)), "and the old coil is still old")
	# A save is a file anyone can edit.
	var bad := {
		"no power": func(d: Dictionary) -> void: d.erase("power"), "power is a list": func(d: Dictionary) -> void: d.power = [],
		"heat on no cable": func(d: Dictionary) -> void: d.power.heat["999"] = 0.5, "heat on a lead": func(d: Dictionary) -> void: d.power.heat["1"] = 0.5, "heat in words": func(d: Dictionary) -> void: d.power.heat[str(a)] = "hot", "heat without end": func(d: Dictionary) -> void: d.power.heat[str(a)] = INF, "heat under a name": func(d: Dictionary) -> void: d.power.heat["x"] = 0.5,
		"tired what": func(d: Dictionary) -> void: d.power.tired = ["all"], "tired nothing": func(d: Dictionary) -> void: d.power.tired = [999], "tired a bit": func(d: Dictionary) -> void: d.power.tired = [a + 0.5], "stuck cell": func(d: Dictionary) -> void: d.power.stuck["cell"] = 1.0, "stuck list": func(d: Dictionary) -> void: d.power.stuck["grinder"] = [],
		"order of strangers": func(d: Dictionary) -> void: d.power.order = ["bomb"], "order twice": func(d: Dictionary) -> void: d.power.order = ["hall", "hall"], "order of numbers": func(d: Dictionary) -> void: d.power.order = [4], "calm words": func(d: Dictionary) -> void: d.power.calm = "very", "calm forever": func(d: Dictionary) -> void: d.power.calm = NAN,
		"docked nowhere": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:moon:0", "docked in the ring": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:ring:0", "docked too far along": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:coolant:7", "docked oddly": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:coolant:01", "docked badly": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:", "docked over a plug": func(d: Dictionary) -> void: d.items[str(w)].where = "dock:coolant:0", "docked chair": func(d: Dictionary) -> void: d.items["2"].where = "dock:post4:0",
		"two docked as one": func(d: Dictionary) -> void: d.items["2"] = d.items[str(w)].duplicate(),
	}
	for what: String in bad: var d: Dictionary = JSON.parse_string(text); (bad[what] as Callable).call(d); var u := MillSim.new_game(); var was := JSON.stringify(u.save()); ok(not u.restore(d) and JSON.stringify(u.save()) == was, "refused, and nothing changed: " + what)
	var wild: Dictionary = JSON.parse_string(text); wild.power.heat[str(a)] = 50.0; wild.power.stuck["coolant"] = -3.0; wild.power.calm = 1e30; ok(t.restore(wild) and t.heat(a) <= 1.0 and t.stuck("coolant") >= 0.0 and t.power.calm <= MillPower.CALM * 2.0, "numbers out of range are brought into it")

# --- left alone ---------------------------------------------------------------------------------

## A thing of this kind that is really there to be had: lying about this side of the far door, or
## printed from rubbish. Nothing is conjured up.
func _find(s: MillSim, kind: String) -> int:
	for n: int in s.items:
		if s.items[n].kind == kind and s.items[n].where == "world" and (s.items[n].at.z < 96.0 or s.open >= 1.0): return n
	if not s.affords(kind): _put(s, "grinder", true)
	for n: int in s.items.keys():
		if s.affords(kind): break
		if (s.items[n].kind as String).begins_with("Junk") and s.items[n].where == "world" and s.items[n].at.z < 96.0: s.grind(n)
	if s.in_place("tray_out") >= 0: s.take(s.in_place("tray_out"))
	var why := s.make(kind); if why != "": ok(false, "no %s to be had: %s" % [kind, why]); return -1
	for k in 1200:
		s.step(0.1); if s.printing == "": break
	var made := s.in_place("tray_out"); s.take(made); return made

func _wire(s: MillSim, a: String, b: String) -> void: var c := s.uncoil(_find(s, "CableCoil")); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b))
func _put(s: MillSim, id: String, want: bool) -> void: if s.on[id] != want: s.lever(id)

## Finish the hall from however it was left, with nothing but what a player could do and find.
func _finish(s: MillSim) -> bool:
	if not s.bus():
		for c: int in s.cables.keys():
			if s.cables[c].kind == "power" and s.cables[c].length >= 15.0: for e in 2: s.unplug(c, e)
			s.coil(c)
		for n: int in s.items: if (s.items[n].where as String).begins_with("dock"): s.take(n)
		for id: String in ["hall", "grinder", "coolant", "drive"]: _put(s, id, false)
		s.plug(0, 1, "balcony", s.free_port("balcony"))
		for k in 2: if s.fuel_in(k) < 0: s.fit("pilot", _find(s, "Canister"))
		if s.gives("pilot") <= 0.0: s.lever("pilot")
		_wire(s, "pilot", "grinder"); _put(s, "grinder", true); _wire(s, "grinder", "printer"); s.step(0.1); s.grind(item(s, "JunkPanel")); if s.lacks("hall") != "": s.fit("hall", _find(s, "PartFuse"))
		_wire(s, "printer", "hall"); _put(s, "hall", true); run(s, 2)
		for k: String in ["coolant", "drive"]: if s.lacks(k) != "": s.fit(k, _find(s, "Grip" if k == "coolant" else "PartRelay"))
		_wire(s, "pilot", "coolant"); _wire(s, "pilot", "post1"); _wire(s, "post1", "drive"); _put(s, "coolant", true); for k in 3: s.slide(k, [4.0, 2.0, 0.0][k] - s.valves[k])
		for k in 3: s.unplug(1 + k, 1); s.unplug(1 + k, 0)
		for k in 3: s.plug(1 + k, 0, "phases", k); s.plug(1 + k, 1, "ring", k)
		for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
		_put(s, "grinder", false); _put(s, "hall", false); run(s, 10); s.lever("drive"); run(s, 60)
	for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
	if not s.live("blast"): _wire(s, "post3", "blast")
	if s.open < 1.0: _put(s, "blast", true)
	run(s, 60); if not s.live("commons"): _wire(s, "post4", "commons")
	_put(s, "commons", true); run(s, 2); return s.flags.has("hall") and s.flags.has("mill") and s.flags.has("open") and s.flags.has("commons") and s.working("commons")

## Left alone for half a day from all sorts of places, everything can still be won.
func _idle() -> void:
	var from := {
		"just woken": func(_s: MillSim) -> void: pass,
		"one canister, everything on": func(s: MillSim) -> void: s.fit("pilot", _find(s, "Canister")); s.lever("pilot"); _wire(s, "pilot", "grinder"); s.lever("grinder"); _wire(s, "grinder", "printer"); s.fit("hall", _find(s, "PartFuse")); _wire(s, "printer", "hall"); s.lever("hall"); _wire(s, "pilot", "coolant"); s.fit("coolant", _find(s, "Grip")); s.lever("coolant"),
		"all the good cable tired": func(s: MillSim) -> void:
			for k in 2: s.fit("pilot", _find(s, "Canister"))
			s.lever("pilot"); _wire(s, "pilot", "grinder"); _wire(s, "grinder", "hall"); s.lever("grinder"); s.grind(item(s, "JunkCoil")); for c: int in s.cables: if s.cables[c].kind == "power": s.power.tired[c] = true
			for n: int in s.items: if s.items[n].kind == "CableCoil": s.items[n].fuel = 0.0
			s.flags.hall = true,
		"a wheel left in the door": func(s: MillSim) -> void:
			for k in MillMap.CAR.size(): s.cut("car2", k, 9.0)
			s.dock(_find(s, "Gyre"), "blast", 0); s.lever("blast"),
		"ten minutes after the mill": func(s: MillSim) -> void: _ready_mill(s); s.lever("drive"); run(s, 30); s.fit("hall", _find(s, "PartFuse") if s.live("printer") else s.add("PartFuse", Vector3.ZERO)); join(s, "post2", "hall"); s.lever("hall"),
	}
	for what: String in from:
		var s := MillSim.new_game(true); s.power.luck.seed = 3; (from[what] as Callable).call(s); var lamps: Dictionary = s.on.duplicate(); var most := 0
		for k in 7200: s.step(6.0); if k % 10 == 0: most = maxi(most, s.power.ailing(s).size())
		ok(most <= 1, "%s: never more than one trouble" % what); ok(not s.tripped and s.items.size() < 400, "%s: quiet" % what); if what != "a wheel left in the door": ok(s.on == lamps or what == "one canister, everything on", "%s: nothing went off by itself" % what)
		ok(_finish(s), "%s, left for twelve hours, and still won: %s %s" % [what, s.aim(), s.faults()])


## Any key can be changed; what is shown on screen follows; a spoilt settings file does no harm.
func _keys() -> void:
	var c := Controls.new(); ok(c.named("use") == "E" and c.named("hands") == "LMB", "keys as they start"); ok(c.bind("use", KEY_R) and c.named("use") == "R", "a new key, and its new name")
	ok(c.bind("stow", KEY_R) and c.binds.stow == [KEY_R] and c.binds.use == [KEY_F], "a key in use is swapped, so nothing is left without one"); ok(not c.bind("use", KEY_ESCAPE) and not c.bind("use", 0) and not c.bind("fly", KEY_G), "some keys are not for changing")
	var f := ConfigFile.new(); c.store(f); var d := Controls.new(); d.restore(f); ok(d.binds == c.binds, "kept in the settings")
	for junk: Variant in ["R", [], [0], [KEY_ESCAPE], ["R"], [KEY_A, KEY_B, KEY_C], [-99], {"a": 1}, 7.5, [1.5]]: var g := ConfigFile.new(); g.set_value("keys", "use", junk); var e := Controls.new(); e.restore(g); ok(e.binds.use == [KEY_E], "junk is passed over: %s" % [junk])
	var twice := ConfigFile.new(); twice.set_value("keys", "use", [KEY_W]); var h := Controls.new(); h.restore(twice); var all: Array = []; for id: String in h.binds: all.append_array(h.binds[id])
	var once := {}; for k: int in all: once[k] = true
	ok(once.size() == all.size(), "no key does two things, even if the file says so")


# --- the rock ----------------------------------------------------------------------------------

func _port() -> void:
	var s := MillSim.new_game(); ok(s.lever("port") != "", "no power, no port"); ok(s.port == 0.0, "shut"); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); join(s, "pilot", "port"); ok(s.lever("port") == "", "powered, it opens"); run(s, 3); ok(s.port > 0.1 and s.port < 1.0, "slowly: %.2f" % s.port); run(s, 12)
	ok(s.port == 1.0 and not s.on.port and s.flags.has("port"), "and stays open, asking for nothing"); ok(said(s, "port") == 1, "said once"); ok(s.lever("port") != "", "and is left alone")
	s = MillSim.new_game(); s.fit("pilot", item(s, "Canister")); s.lever("pilot"); var c := join(s, "pilot", "port"); s.lever("port"); run(s, 3); s.unplug(c, 0); var half := s.port; run(s, 5); ok(s.port == half, "half open without power it stops there")


func _digs() -> void:
	var s := MillSim.new_game(); s.events.clear(); ok(s.dig([1.0, 0.1, 0.0, 0.0], Vector3(30, 1, 20)).is_empty(), "a little ore is dust"); var made := s.dig([1.0, 0.25, 0.0, 0.0], Vector3(30, 1, 20)); ok(made.size() == 1 and s.items[made[0]].kind == "OreIron", "enough makes a lump"); ok(s.flags.has("ore"), "and the ship's people would have been pleased")
	ok(s.dig([9.0, 0.0, 0.0, 0.0], Vector3.ZERO).is_empty(), "plain rock is worth nothing"); ok(s.dig([0.0, 0.0, 0.7, 0.35], Vector3.ZERO).size() == 3, "each kind counts for itself")
	for k in 60: s.dig([0.0, MillSim.LUMP, 0.0, 0.0], Vector3(30, 1, 20))
	var lying := s.items.values().filter(func(i: Dictionary) -> bool: return (i.kind as String).begins_with("Ore") and i.where == "world").size(); ok(lying <= MillSim.LUMPS, "no more lie about than the floor will bear: %d" % lying); var owed: float = s.dug[1]; ok(owed > 1.0, "the rest is not lost: %.1f" % owed)
	for i: int in s.items: if (s.items[i].kind as String).begins_with("Ore"): s.items[i].where = "gone"
	ok(s.dig([0.0, 0.01, 0.0, 0.0], Vector3.ZERO).size() >= 1, "it comes with the next bite"); ok(s.gets(s.add("OreCopper", Vector3.ZERO)).copper >= 3, "copper ore is mostly copper")
	ok(s.dig([NAN, INF, -4.0, 0.0], Vector3.ZERO).is_empty() and is_finite(s.dug[1]), "nonsense is not ore")


func _wears() -> void:
	var s := MillSim.new_game(); var d := s.add("PartDrill", Vector3.ZERO); var e := s.add("PartSounder", Vector3.ZERO); ok(s.bite() == MillSim.CHIP, "a cutter only chips at rock"); ok(s.wear(d) == "", "the drill goes on"); ok(s.items[d].where == "gone" and s.wears("PartDrill"), "and is worn"); ok(s.bite() == MillSim.BORE, "and bores")
	ok(s.wear(s.add("PartDrill", Vector3.ZERO)) != "", "one is enough"); ok(s.wear(e) == "", "a second thing"); ok(s.worn.size() == MillSim.WEARS, "that is all there is room for"); ok(s.wear(s.add("JunkFan", Vector3.ZERO)) != "", "a fan is no part of a droid")
	var off := s.shed("PartDrill", Vector3(1, 2, 3)); ok(off >= 0 and s.items[off].kind == "PartDrill" and s.items[off].at == Vector3(1, 2, 3) and not s.wears("PartDrill"), "it comes off again"); ok(s.shed("PartDrill", Vector3.ZERO) == -1, "once"); ok(s.wear(off) == "", "and back on")
	s.shape = "climber"; ok(s.bite() == MillSim.CHIP, "the climber has not the weight to drive it"); ok(s.wears("PartSounder"), "but hears as well"); s.armed = false; ok(s.bite() == {}, "no cutter, no drill: nothing to dig with"); s.shape = "walker"; ok(s.bite() == MillSim.BORE, "the drill has its own arm")
	ok(s.uncuttable(d) != "" and s.uncuttable(s.add("OreIron", Vector3.ZERO)) == "", "parts are not for cutting, ore may be")


func _ice() -> void:
	var s := MillSim.new_game(); var i := s.add("OreIce", Vector3.ZERO); ok(s.fit("pilot", i) != "", "ice alone does not burn"); var c := item(s, "Canister"); s.fit("pilot", c); ok(s.fit("pilot", i) != "", "nor go into a full one"); s.items[c].fuel = 0.2
	ok(s.fit("pilot", i) == "" and s.items[i].where == "gone", "a tired canister takes it"); ok(absf(s.items[c].fuel - 0.7) < 0.001, "and is half filled: %.2f" % s.items[c].fuel); ok(s.fit("pilot", s.add("OreIce", Vector3.ZERO)) == "" and s.items[c].fuel == 1.0, "and never more than full")


func _rock_saves() -> void:
	var s := MillSim.new_game(); s.wear(s.add("PartDrill", Vector3.ZERO)); s.dig([0.0, 0.2, 0.0, 0.0], Vector3.ZERO); s.port = 0.4; s.rocks = {2: "abc"}; s.belt.go(1); s.belt.step(5.0); var kept: Variant = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new_game()
	ok(t.restore(kept) and t.wears("PartDrill") and absf(t.dug[1] - 0.2) < 0.001 and absf(t.port - 0.4) < 0.001 and t.rocks == {2: "abc"} and t.belt.bound == 1 and t.belt.ship.is_equal_approx(s.belt.ship), "all of it is kept")
	for bad: Array in [["worn", ["PartDrill", "PartDrill"]], ["worn", ["JunkFan"]], ["worn", 4], ["worn", ["PartDrill", "PartSounder", "PartDrill"]], ["dug", [0, 1]], ["dug", [0, "x", 0, 0]], ["port", "open"], ["rocks", 7], ["rocks", {"x": ""}], ["rocks", {"99": ""}], ["rocks", {"0": 3}], ["belt", {}], ["belt", {"here": 0, "bound": 99, "went": 0.5}], ["belt", {"here": 0.5, "bound": 1, "went": 0.5}], ["belt", {"here": 0, "bound": 1, "went": "x"}]]:
		var b: Dictionary = (kept as Dictionary).duplicate(true); b[bad[0]] = bad[1]; ok(not MillSim.new_game().restore(b), "not taken: %s" % [bad])
