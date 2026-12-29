extends SceneTree
## The weigh house at the Turnstile: what falls there, what lies in it, the bolt, and whether what there is is enough to get up with.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func _init() -> void:
	var s := MillSim.new_game(); var at := MillGate.AT; var w := MillGate.WAKES
	ok(MillGate.within(w) and not MillGate.within(Vector3.ZERO) and MillTurn.somewhere(w, 1000.0), "a place"); ok(s.tender.pull(s, w, 1.0) == 1.0, "things fall in the house"); ok(s.tender.pull(s, at + Vector3(0, 3, 20), 1.0) == 0.0 and s.tender.adrift(s, at + Vector3(0, 3, 20)), "and not outside it")
	ok(not s.sleeve.there(), "no hoops at home"); s.about.assign([w]); s.step(0.1); ok(s.sleeve.there() and s.sleeve.ids.all(func(n: int) -> bool: return s.items[n].kind == MillSleeve.KIND), "two of them here"); var many := s.items.size(); s.step(0.1); ok(s.items.size() == many, "and not two more"); ok(s.sleeve.set_[0] and s.sleeve.set_[1], "set on their feet")
	# One hoop on either side of the bars, and stones on both.
	var here := func(n: int) -> bool: return s.items[n].at.z - at.z < MillGate.BARS
	ok(here.call(s.sleeve.ids[0]) and not here.call(s.sleeve.ids[1]), "with the bars between"); var out := 0.0; var in_ := 0.0
	for n: int in s.items: if MillGate.STONES.has(s.items[n].kind): if here.call(n): out += s.weight(n)
	for n: int in s.items: if MillGate.STONES.has(s.items[n].kind) and not here.call(n): in_ += s.weight(n)
	# A walker through, and stones after it: enough to lift one, with something over.
	var walker: float = MillMap.SHAPES.walker.weighs; var climber: float = MillMap.SHAPES.climber.weighs; ok(out + walker > walker + MillSleeve.KG + 20.0, "enough to go up with once one has been through: %.0f" % out); ok(out >= walker + MillSleeve.KG + 10.0, "and enough if one has not"); ok(climber < out, "or as a climber")
	# No way into the pen that has no way out of it: what lies in there opens the hoop far enough again.
	s.sleeve.bears[1] = -walker; ok(s.sleeve.rim(1) < MillSleeve.WALKER, "too narrow to walk back: %.2f" % s.sleeve.rim(1)); s.sleeve.bears[1] += in_; ok(s.sleeve.rim(1) >= MillSleeve.WALKER, "but not with the stones in there sent first: %.2f" % s.sleeve.rim(1))
	# The bolt.
	ok(s.gate.open == 0.0, "the gate is shut"); s.about.assign([w]); ok(s.bolt() != "", "nobody reaches it from here"); s.about.assign([at + MillGate.BOLT + Vector3(0, -1.0, -0.8)]); ok(s.bolt() == "" and s.gate.drawn, "from in there one does"); for k in 80: s.step(0.1)
	ok(s.gate.open == 1.0, "and it runs open"); ok(s.bolt() == "" and not s.gate.drawn, "and may be shut again")
	# Going through, as the rules have it.
	s.about.assign([w]); for k in 2: s.sleeve.hoops[k] = Transform3D(Basis(s.items[s.sleeve.ids[k]].turn as Quaternion), s.items[s.sleeve.ids[k]].at); s.sleeve.bears[k] = 0.0
	ok(s.enter(0, Transform3D(Basis.IDENTITY, s.sleeve.hoops[0].origin), Vector3(0, 0, -2)) == "" and s.sleeve.bears[0] == walker, "one weighs what one's shape weighs: %s" % [s.sleeve.bears]); ok(s.enter(0, Transform3D(Basis.IDENTITY, s.sleeve.hoops[0].origin), Vector3(0, 0, -2)) != "", "and is not two")
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and u.sleeve.coming.size() == 1 and u.sleeve.ids == s.sleeve.ids and u.gate.open == s.gate.open, "kept"); ok(u.weight(u.sleeve.ids[0]) == MillSleeve.KG + walker, "with its weight on it")
	for wrong: Variant in [null, 3, {"drawn": 1, "open": 0.0}, {"drawn": true, "open": 7.0}, {"drawn": true}]: var v := d.duplicate(true); v.gate = wrong; ok(not MillSim.new().restore(v), "junk is refused: %s" % [wrong])
	d.sleeve.ids = [1, 99999]; ok(not MillSim.new().restore(d), "and hoops that are not there"); d.erase("gate"); d.erase("sleeve"); ok(MillSim.new().restore(d), "an older ship knows of none of it")
	print("GATE %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
