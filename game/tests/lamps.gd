extends SceneTree
## The rules of the lamp one makes for oneself. docs/superpowers/specs/2027-01-01-the-lamp.md
## AAD_SANDBOX=1 godot --headless --path game -s tests/lamps.gd
var good := 0
var wrong := 0
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1; print("FAIL ", what)


func _initialize() -> void:
	var s := MillSim.new_game(); ok(s.knows(MillLamps.KIND), "the ship knows how from the start"); ok(MillLamps.KIND in s.wanted(), "and offers it")
	var n := s.add(MillLamps.KIND, Vector3(1, 0, 20)); ok(MillLamps.burns(s, n), "it comes out alight")
	ok(s.light(n) == "" and not MillLamps.burns(s, n), "off"); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "lit" and e.item == n), "and it is heard")
	var back := MillSim.new_game(); ok(back.restore(JSON.parse_string(JSON.stringify(s.save()))) and not MillLamps.burns(back, n), "off is kept with the game"); ok(s.light(n) == "" and MillLamps.burns(s, n), "on")
	ok(s.stow(n) == "" and not MillLamps.burns(s, n), "on the back it is dark"); ok(s.light(n) != "", "and cannot be turned there"); ok(s.take(n) == "" and MillLamps.burns(s, n), "off it again, it is as it was")
	var c := s.add("CableCoil", Vector3(1, 0, 20)); ok(s.light(c) != "", "nothing else is turned on like that"); ok(s.items[c].fuel == 1.0, "nor changed by it"); ok(not MillLamps.burns(s, c), "nor gives light")
	s.items[n].where = "gone"; ok(s.light(n) != "" and not MillLamps.burns(s, n), "nor is what has been ground up")
	ok(MillWire.may_ask("light", [n + 99], s) == false and MillWire.may_ask("light", [c], s), "a guest may ask it of what there is")
	# Between two ships: what runs down by itself may be told of later, and a switch may not, or whoever threw it sees it thrown back.
	var b := s.add(MillLamps.KIND, Vector3(2, 0, 20)); var can := s.add("Canister", Vector3(3, 0, 20)); var known := s.save().duplicate(true); s.items[can].fuel = 0.5; ok(MillWire.can_wait(MillWire.changes(s.save(), known), known), "a canister burns on untold"); s.light(b); ok(not MillWire.can_wait(MillWire.changes(s.save(), known), known), "a lamp put out is told of at once")
	print("LAMPS %d good, %d wrong" % [good, wrong]); quit(1 if wrong else 0)
