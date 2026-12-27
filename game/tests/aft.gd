extends SceneTree
## The after half of the Kettle, with no pictures: the taps, the gate and the leaves, and where forty tonnes of ice go while droids sleep.
## godot --headless --path game -s tests/aft.gd

var good := 0
var bad := 0
const DAY := 86400.0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func _init() -> void:
	_found(); _hands(); _fellow(); _nights(); print("AFT %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


func ship(ways: Array[bool], leaves: int, gate := 1.0) -> MillSim:
	var s := MillSim.new(); s.start(); s.about = [MillKettle.AT + Vector3(50, 0, -16)]; var a := s.kettle.aft; a.ways = ways; a.gate = gate; for k in leaves: a.leaves[k] = 1.0
	return s


func kg(s: MillSim, k: int) -> float: return s.kettle.ice.faces[k].ice


func tells(s: MillSim, days: float, name: String) -> void:
	var k := s.kettle; print("  %-22s %5.0f days: blocks %6.0f steel %5.0f pads %4.0f deck %4.0f mess %5.0f window %5.0f beds %5.0f hold %5.0f plates %6.0f hatch %.2f door %.2f lost %.0f | %s" % [name, days, k.floe.weighs(), kg(s, MillKettle.STEEL), kg(s, 0), kg(s, 1), kg(s, MillKettle.WALLS), kg(s, MillKettle.WINDOW), kg(s, MillKettle.BEDS), kg(s, MillKettle.HOLD), kg(s, MillKettle.PLATES), k.over(2), k.over(3), k.ice.lost, k.ice.faces.map(func(f: MillIce.Face) -> int: return int(f.warm))])


## So many days with nobody up. When her ways were dry, or -1.
func nights(s: MillSim, most: float, name: String) -> float:
	s.sleep.asleep = true; var t := 0.0; var from := Time.get_ticks_msec(); var had := s.kettle.ice.total(); var eta := s.kettle.eta() / DAY; var when := -1.0
	while t < most * DAY:
		s.kettle.step(s, 7200.0); t += 7200.0;
		if when < 0.0 and s.kettle.dry(): when = t / DAY; break
	s.sleep.asleep = false; tells(s, t / DAY, name); print("  %s: dry at %.0f days, thought %.0f, in %d ms" % [name, when, eta, Time.get_ticks_msec() - from]); ok(absf(s.kettle.ice.total() - had) < 0.5, "%s: none made or lost: %.2f of %.2f" % [name, s.kettle.ice.total(), had]); return when


func _found() -> void:
	var s := ship([false, false], 0, 0.0); var was := s.kettle.save(); for k in 2400: s.kettle.step(s, 0.25)
	ok(s.kettle.save() == was, "as she was left, nothing changes")


func _nights() -> void:
	var s := ship([true, true], 8); var think := s.kettle.eta() / DAY; var t := nights(s, 160, "all to the ways")
	ok(t > 50.0 and t < think * 0.85, "with all the heat in her ways they are dry in %.0f days, and it was thought %.0f: somebody helped" % [t, think]); ok(s.kettle.fellow.free and s.kettle.fellow.does(s) == MillFellow.DONE, "who is done, and waits"); ok(kg(s, MillKettle.PLATES) + kg(s, MillKettle.HOLD) > 28000.0, "and most of it is where it belongs: %.0f kg" % (kg(s, MillKettle.PLATES) + kg(s, MillKettle.HOLD))); ok(kg(s, MillKettle.BEDS) > 1000.0, "but the beds are cased in it: %.0f" % kg(s, MillKettle.BEDS))
	ok(not s.kettle.shut(MillKettle.HATCH) and not s.kettle.shut(MillKettle.DOOR), "neither of her doors is frozen in"); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "dry"), "and it is told"); ok(s.kettle.eta() == INF, "there is no more to wait for"); s.kettle.aft.ways[0] = false; ok(s.kettle.eta() == INF, "whatever is set")
	s = ship([true, false], 8); think = s.kettle.eta() / DAY; t = nights(s, 200, "one each"); ok(t > 65.0 and t < think * 0.85, "one tap each takes longer: %.0f days, %.0f thought" % [t, think]); ok(kg(s, MillKettle.BEDS) < 5.0, "and the beds are bare: %.1f" % kg(s, MillKettle.BEDS))
	s = ship([true, true], 0); ok(s.kettle.eta() == INF, "with the leaves folded nobody can say how long"); nights(s, 60, "leaves folded"); ok(kg(s, MillKettle.BEDS) + kg(s, MillKettle.WALLS) + kg(s, MillKettle.HOLD) > kg(s, MillKettle.PLATES) * 5.0, "it goes everywhere but where it should"); ok(s.kettle.ice.faces.all(func(f: MillIce.Face) -> bool: return f.wet < 1.0), "and none of it melts"); ok(s.kettle.shut(MillKettle.HATCH), "the way out has grown shut: %.2f" % s.kettle.over(MillKettle.HATCH))
	s = ship([true, true], 2); s.events.clear(); nights(s, 60, "two leaves"); ok(s.kettle.full() and s.events.any(func(e: Dictionary) -> bool: return e.what == "full"), "two leaves' plates fill, and it is told: %.0f" % kg(s, MillKettle.PLATES))
	s = ship([false, false], 8); var was := s.kettle.floe.weighs(); nights(s, 30, "to the rooms"); ok(s.kettle.floe.weighs() == was, "with the heat in the rooms nothing goes, leaves or no leaves")
	s = ship([true, true], 8, 0.0); nights(s, 30, "gate shut"); ok(kg(s, MillKettle.PLATES) < kg(s, MillKettle.BEDS), "and behind a shut gate the plates get little: %.0f, the beds %.0f" % [kg(s, MillKettle.PLATES), kg(s, MillKettle.BEDS)])


## The one in the ice: let out by hand, and what it does then.
func _fellow() -> void:
	var s := ship([false, false], 0, 0.0); var k := s.kettle; var f := k.fellow; ok(f.does(s) == MillFellow.HELD and f.stands(s).x == MillFellow.CAUGHT, "it stands in the ice"); var all := MillFellow.round_it(k.floe); ok(all == 18, "with so many blocks round it: %d" % all)
	for i in [5, 6]: for j in 3: for l in [1, 2]: k.floe.full[MillFloe.number(Vector3i(i, j, l))] = 0
	s.events.clear(); k.step(s, 0.1); ok(f.free and s.events.any(func(e: Dictionary) -> bool: return e.what == "thaws"), "most of it cut away, it is free, and it is told once"); s.events.clear(); k.step(s, 0.1); ok(s.events.is_empty(), "and only once")
	var had := k.ice.total(); k.ice.faces[MillKettle.BLOCKS].ice = k.floe.weighs(); had = k.ice.total(); for n in 6000: k.step(s, 0.1)
	ok(f.at >= 0 and f.does(s) == MillFellow.SCRAPES, "it goes back to scraping: block %d, at %.1f" % [f.at, f.x]); ok(MillFloe.cell(f.at).x == 4 and absf(f.x - MillFloe.middle(f.at).x - MillFellow.NEAR) < 0.35, "at what stands before it, towards the mess: %s" % MillFloe.cell(f.at)); ok(k.floe.done(f.at).x > 0.1, "and gets somewhere, slowly: %.2f" % k.floe.done(f.at).x)
	for n in 40: k.step(s, 200.0)
	k.ice.faces[MillKettle.BLOCKS].ice = k.floe.weighs(); ok(absf(k.ice.total() - had) < 0.5, "what it takes off is still aboard: %.1f of %.1f" % [k.ice.total(), had])
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and u.kettle.fellow.free and absf(u.kettle.fellow.x - f.x) < 0.02, "it is kept"); for junk: Variant in [null, 1, {}, {"free": 1, "x": 0, "way": 1, "at": 0}, {"free": true, "x": "a", "way": 1, "at": 0}]: var b := d.duplicate(true); b.kettle.fellow = junk; ok(not MillSim.new().restore(b), "refused: %s" % str(junk))
	k.floe.full.fill(0); ok(f.does(s) == MillFellow.DONE and f.stands(s) == MillFellow.WAITS, "with nothing left it comes and waits")


## Hands on it, and what is kept.
func _hands() -> void:
	var s := ship([false, false], 0, 0.0); var a := s.kettle.aft; var t := 0.0
	while a.why(MillAft.WINDS_GATE) == "" and t < 60.0: a.wind(MillAft.WINDS_GATE, 0.1); t += 0.1
	ok(a.gate == 1.0 and absf(t - MillAft.HEAVES) < 0.3, "the gate is wound aside: %.1f s" % t); a.wind(MillAft.WINDS_LEAF + 3, 4.5); ok(absf(a.open() - 0.5) < 0.01, "half a leaf is half a leaf"); a.wind(MillAft.WINDS_LEAF + 3, 9.0); ok(a.why(MillAft.WINDS_LEAF + 3) == MillLock.DONE, "and then it is out")
	# Black, and flat to the sun, one would take in five times what it sheds. Open, each stands edge on to it.
	for k in MillAft.LEAVES:
		var n := MillAftRoom.hinge(k); var near := Node3D.new(); var far := Node3D.new(); MillAftRoom.unfold(k, near, far, 1.0); var sun := MillKettle.LIES.inverse() * -Hall.SUN
		for m: Basis in [n.basis * near.basis, n.basis * near.basis * far.basis]: ok(absf(m.y.dot(sun)) < 0.001, "leaf %d stands edge on to the sun: %.3f" % [k, m.y.dot(sun)])
		n.free(); near.free(); far.free()
	ok(s.tap(0) == "" and a.ways[0] and not a.ways[1] and a.rooms_kept(), "one tap to the ways"); ok(s.tap(1) == "" and not a.rooms_kept(), "both"); ok(s.tap(0) == "" and not a.ways[0], "and back"); ok(s.tap(2) != "" and s.tap(-1) != "", "there are two")
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and u.kettle.aft.ways == a.ways and u.kettle.aft.gate == 1.0 and u.kettle.aft.leaves == a.leaves, "all of it kept")
	for junk: Variant in [null, 3, {}, {"ways": [1, 0], "gate": 0, "leaves": a.leaves}, {"ways": [true], "gate": 0, "leaves": a.leaves}, {"ways": [true, true], "gate": "x", "leaves": a.leaves}, {"ways": [true, true], "gate": 0, "leaves": [1]}]: var b := d.duplicate(true); b.kettle.aft = junk; ok(not MillSim.new().restore(b), "this is refused: %s" % str(junk).left(50))
	for at: Array in [[Vector3(20, 1, -16), 2], [Vector3(40, 1, -16), 3], [Vector3(50, 1, -16), 4], [Vector3(80, 1, -16), 5], [Vector3(0, 1, -16), 1], [Vector3(0, 1, -5), 0]]: ok(MillKettle.room_of(MillKettle.AT + at[0]) == at[1] and MillKettle.within(MillKettle.AT + at[0]), "room %d" % at[1])
