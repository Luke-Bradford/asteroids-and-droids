extends SceneTree
## The bed in the garden: seed, ice from the Kettle, light, and the one who carries for it. godot --headless -s tests/garden.gd
var _bad := 0
var _good := 0

func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)
func run(s: MillSim, seconds: float, dt := 0.1) -> void: for k in int(seconds / dt): s.step(dt)
func join(s: MillSim, a: String, b: String) -> void: var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b))
func said(s: MillSim, what: String) -> int: return s.events.filter(func(e: Dictionary) -> bool: return e.what == what).size()


## A hall at work and the garden lit, with the ship lying beside the Kettle.
func works() -> MillSim:
	var s := MillSim.new_game(); s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for id in MillFire.HOOPS: s.fire.cold[id] = 1.0
	s.fire.lit = true; s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.flags.cold = true; s.flags.kettle = true; join(s, "post5", "intake"); join(s, "post4", "commons"); s.on.commons = true; s.on.intake = true; s.on.lance = false; s.power.solve(s); return s
func lit(s: MillSim) -> void: s.fire.lit = true; s.spin = 1.0; for id in MillFire.HOOPS: s.fire.cold[id] = 1.0
func block(s: MillSim, at: Vector3) -> int: return s.add(MillFloe.BLOCK, at)
func seeds(s: MillSim) -> int:
	for n: int in s.items: if s.items[n].kind == MillGarden.SEED: return n
	return -1


func _initialize() -> void:
	_case(); _bed(); _melts(); _grows(); _comes(); _kept(); print("GARDEN %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## What was left by the hold.
func _case() -> void:
	var s := works(); var n := seeds(s); ok(n >= 0 and s.items[n].where == MillGarden.KEPT and MillKettle.room_of(s.items[n].at) == 5, "a case is strapped up in her hold: %s" % [s.items[n] if n >= 0 else {}]); if n < 0: return
	ok(s.weight(n) < MillMap.LIFTS and s.take(n) == "" and s.items[n].where == "world", "and can be taken"); run(s, 0.2); ok(s.flags.has("m_seed"), "which the ship has something to say about"); s.on.grinder = true; ok(not s.grind(n) and s.uncuttable(n) != "", "nobody grinds it")


## Sowing: only at the bed, only with the case, and once.
func _bed() -> void:
	var s := works(); var n := seeds(s); s.take(n); s.items[n].at = Vector3(24, 0, 40); ok(s.sow(n) != "" and not s.garden.sown, "not from out on the deck"); s.items[n].at = MillGarden.MIDDLE + Vector3(4.2, 1.0, 0); ok(s.sow(block(s, s.items[n].at)) != "", "nor ice")
	ok(s.sow(n) == "" and s.garden.sown and said(s, "sown") == 1, "at the bed it is sown"); ok(s.items[n].where == "world", "and there is some left in the case"); ok(s.sow(n) != "", "once is enough")
	ok(s.garden.lamps() == 0.0 and s.draws("commons") == MillMap.MACHINES.commons.draws, "dry seed asks for nothing"); s.garden.wet = MillFloe.KG; ok(s.draws("commons") == MillMap.MACHINES.commons.draws + MillGarden.LAMPS, "wet, it wants its lamps")


## A block by the foot of the bed runs away into the drain there, and none of it is lost.
func _melts() -> void:
	var s := works(); var n := block(s, MillGarden.MIDDLE + Vector3(4.4, 0.3, 0)); var far := block(s, MillGarden.MIDDLE + Vector3(9.0, 0.3, 0)); run(s, 5.0); ok(s.items[n].fuel < 1.0 and s.items[far].fuel == 1.0, "it melts there and not across the room: %.2f" % s.items[n].fuel)
	ok(absf(s.garden.wet + s.items[n].fuel * MillFloe.KG - MillFloe.KG) < 0.01, "what has gone from it is in the bed: %.1f" % s.garden.wet); run(s, MillGarden.MELTS); ok(s.items[n].where == "gone" and said(s, "soaked") == 1 and absf(s.garden.wet - MillFloe.KG) < 0.01, "until all of it is")
	for k in MillGarden.PLOTS + 1: block(s, MillGarden.MIDDLE + Vector3(0, 0.3, 4.4))
	run(s, MillGarden.MELTS + 5.0); ok(absf(s.garden.wet - MillGarden.NEEDS) < 0.01, "and it takes no more than it can hold: %.0f" % s.garden.wet); ok(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == MillFloe.BLOCK and i.where == "world").size() >= 2, "the rest is left lying")


## It grows where it is sown and wet, by light, over a season; and what is watered later is behind.
func _grows() -> void:
	var s := works(); var g := s.garden; g.wet = MillFloe.KG * 1.5; run(s, 3600.0 * 24, 600.0); ok(g.plots.max() == 0.0, "nothing comes of water alone"); g.sown = true; lit(s)
	for k in 24 * 10: lit(s); s.step(3600.0)
	ok(g.plots[0] > 0.08 and g.plots[1] < g.plots[0] * 0.6 and g.plots[2] == 0.0, "ten days, where it is wet: %s" % [g.plots]); var was := g.plots[0]; s.on.commons = false; for k in 24: lit(s); s.step(3600.0)
	ok(g.plots[0] == was, "not in the dark"); s.on.commons = true; g.wet = MillGarden.NEEDS
	for k in 24 * 95: lit(s); s.step(3600.0)
	ok(g.plots[0] == 1.0 and g.plots[8] > 0.8 and g.plots[8] < 1.0, "a season: %s" % [g.plots]); ok(s.flags.has("m_green"), "and something is said of it")


## K-2 comes after whoever let it out, once there is nothing left to scrape, and brings what it has seen brought.
func _comes() -> void:
	var s := works(); var f := s.kettle.fellow; run(s, 0.2); ok(not f.home, "not while it is in the ice"); f.free = true; s.about = [Vector3(0, 0, 130)] as Array[Vector3]; run(s, 0.2); ok(not f.home, "nor with work to do"); s.kettle.floe.full.fill(0); s.kettle.ice.faces[MillKettle.STEEL].ice = 0.0
	s.about = [MillKettle.AT + Vector3(0, 0, -15)] as Array[Vector3]; run(s, 0.2); ok(not f.home and f.does(s) == MillFellow.DONE, "it waits with you"); s.about = [Vector3(0, 0, 130)] as Array[Vector3]; s.on.intake = false; run(s, 0.2); ok(not f.home, "it cannot come over without the beam"); s.on.intake = true; run(s, 0.2); ok(f.home and said(s, "follows") == 1 and f.does(s) == MillFellow.HOME, "and then it does")
	var hold := s.kettle.ice.faces[MillKettle.PLATES]; hold.ice = 30000.0; s.sleep.asleep = true; for k in 24: lit(s); s.step(3600.0)
	ok(s.garden.wet == 0.0, "nobody has shown it where"); s.garden.wet = 1.0; var had := hold.ice + s.kettle.ice.faces[MillKettle.HOLD].ice + s.garden.wet
	for k in 24: lit(s); s.step(3600.0)
	ok(s.garden.wet >= MillFloe.KG * 3.0 and s.sleep.carried in [3, 4], "shown, it brings one every six hours: %.0f, %d" % [s.garden.wet, s.sleep.carried]); ok(absf(hold.ice + s.kettle.ice.faces[MillKettle.HOLD].ice + s.garden.wet - had) < 60.0, "out of her hold: %.0f and %.0f" % [had, hold.ice + s.kettle.ice.faces[MillKettle.HOLD].ice + s.garden.wet])
	for k in 24 * 5: lit(s); s.step(3600.0)
	ok(s.garden.wet == MillGarden.NEEDS, "until the bed is full: %.0f" % s.garden.wet); s.sleep.asleep = false; s.garden.wet = 1.0; run(s, 60.0, 1.0); ok(s.garden.wet == 1.0, "it does not while you are about"); s.sleep.asleep = true; s.voyage.here = "yards"; s.voyage.bound = "yards"
	for k in 48: lit(s); s.step(3600.0)
	ok(s.garden.wet == 1.0, "nor from anywhere else")


func _kept() -> void:
	var s := works(); s.garden.sown = true; s.garden.wet = 700.0; s.garden.plots[2] = 0.4; s.kettle.fellow.free = true; s.kettle.fellow.home = true; var n := seeds(s); var t := MillSim.new(); ok(t.restore(JSON.parse_string(JSON.stringify(s.save()))), "it is kept"); ok(t.garden.sown and t.garden.wet == 700.0 and absf(t.garden.plots[2] - 0.4) < 0.001 and t.kettle.fellow.home and t.items[n].where == MillGarden.KEPT, "all of it")
	for bad: Variant in [7, {}, {"sown": 1, "wet": 0, "plots": []}, {"sown": true, "wet": INF, "plots": []}, {"sown": true, "wet": 0.0, "plots": [1]}, {"sown": true, "wet": 0.0, "plots": ["a", 0, 0, 0, 0, 0, 0, 0, 0]}]: var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); d.garden = bad; ok(not MillSim.new().restore(d), "not %s" % [bad])
	var wide: Dictionary = JSON.parse_string(JSON.stringify(s.save())); wide.garden.wet = 9.0e9; wide.garden.plots[0] = 55.0; var w := MillSim.new(); ok(w.restore(wide) and w.garden.wet == MillGarden.NEEDS and w.garden.plots[0] == 1.0, "nor more than there is room for"); var old: Dictionary = JSON.parse_string(JSON.stringify(s.save())); old.erase("garden"); old.items.erase(str(n)); var o := MillSim.new(); ok(o.restore(old) and not o.garden.sown and seeds(o) >= 0, "a game from before has its case too")
