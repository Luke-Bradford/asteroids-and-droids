extends SceneTree
## The cold pot by the ship's mouth: what it takes, what it wants, and what it casts. No pictures.
## godot --headless --path game -s tests/heart.gd
const DT := 1.0 / 30.0
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_empty(); _weak(); _casts(); _eats(); _refuses(); _ours(); _saves()
	print("HEART %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func run(s: MillSim, seconds: float, till := Callable()) -> float:
	var t := 0.0
	while t < seconds and not (till.is_valid() and till.call()): s.step(DT); t += DT
	return t


func said(s: MillSim, what: String) -> bool: return s.events.any(func(e: Dictionary) -> bool: return e.what == what)


## The pot home, and the long fire on the bus.
func works() -> MillSim:
	var s := MillSim.new_game(); s.pot.where = MillPot.HOME; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fire.lit = true; for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	s.on.strike = true; s.store.metal = 40; s._solve(); s.step(DT); return s


func _empty() -> void:
	var s := works(); s.pot.where = MillPot.SEAT; ok(s.heart.cast(s, "beam").contains("nothing in it"), "an empty ring casts nothing"); ok(s.draws("heart") == 0.0, "and asks for nothing")


func _weak() -> void:
	var s := works(); ok(s.net_of("heart").supply >= MillFire.GIVES, "the fire feeds it by the ship's own bars: %.0f" % s.net_of("heart").supply); s.fire.lit = false; s._solve(); s.step(DT); ok(s.heart.cast(s, "beam") != "", "without the fire it refuses"); ok(s.store.metal == 40, "and takes nothing for it")


func _casts() -> void:
	for shape: String in MillHeart.CASTS:
		var s := works(); var had: int = s.store.metal; ok(s.heart.cast(s, shape) == "", "asked for a " + shape); ok(s.store.metal == had - MillHeart.costs(shape), "it is paid for"); ok(s.heart.cast(s, shape) != "", "one at a time")
		var kg := MillHeart.weighs(shape); var t := run(s, 400.0, func() -> bool: return s.heart.casting == ""); ok(absf(t - kg * MillHeart.SECONDS) < 1.0, "%.0f kg in %.0f s" % [kg, t]); ok(said(s, "poured"), "and says so")
		ok(kg * 1.4e6 / 0.4 / t < MillHeart.DRAWS * 1020.0, "which is no more heat than it was given"); var n := s.heart.in_bed(s); ok(n >= 0 and absf(s.weight(n) - kg) < 0.5, "it lies in the bed"); ok(s.heart.cast(s, shape).contains("in the bed"), "which has to be cleared first")
		s.items[n].at += Vector3(-3, 0, 0); ok(s.store.metal < MillHeart.costs(shape) or s.heart.cast(s, shape) == "", "and then there can be another")
		ok(MillHeart.costs(shape) >= s.gets(n).metal, "nothing is gained by melting it again")


func _eats() -> void:
	var s := works(); var n := s.add("JunkBeam", MillHeart.PLATE + Vector3(0, 0.3, 0)); var had: int = s.store.metal; var gets: Dictionary = s.gets(n); s.heart.hands = [n]; run(s, 1.0); ok(s.items[n].where == "world", "not out of anybody's hands"); s.heart.hands = []; run(s, 0.1); ok(s.items[n].where == MillHeart.ID and said(s, "lifts"), "off the plate it goes")
	run(s, MillHeart.LIFTS + 0.1); ok(s.items[n].where == "gone" and s.heart.melts > 0.0, "and in"); ok(s.store.metal == had, "it is not metal till it is melted"); run(s, 300.0, func() -> bool: return s.heart.melts <= 0.0); ok(s.store.metal == had + gets.metal, "and then it is")
	var big := s.add_steel(MillSteel.whole([MillSteel.part("girder", 6.0)]), MillHeart.PLATE + Vector3(0, 0.4, 0)); run(s, 5.0); ok(s.items[big].where == "gone", "six metres of girder, whole, which no grinder would take"); ok(absf(s.heart.melts - 276.0) < 3.0, "all of it: %.0f" % s.heart.melts)


func _refuses() -> void:
	var s := works(); var on := MillHeart.PLATE + Vector3(0, 0.3, 0)
	for kind: String in ["Canister", "CableCoil", "Gyre", "Board", "Ticker", "PartArm"]: var n := s.add(kind, on); run(s, 0.3); ok(s.items[n].where == "world", "not a " + kind); s.items[n].at.x -= 6.0
	var fast := s.add_steel(MillSteel.whole([MillSteel.part("beam", 2.0)], [], MillSteel.weld(Vector3.ZERO, Vector3.UP)), on); run(s, 0.3); ok(s.items[fast].where == "world", "nor what is welded down")
	var off := s.add("JunkBeam", on + Vector3(-3.5, 0, 0)); run(s, 0.3); ok(s.items[off].where == "world", "nor what only lies near")


## What it pours was never painted, and stays so cut, welded and saved.
func _ours() -> void:
	var s := works(); s.store.metal = 40; s.heart.cast(s, "beam"); run(s, 400.0); var n := s.heart.in_bed(s); ok(n >= 0 and s.items[n].steel.parts[0].get("ours", false), "it is marked as made here")
	var both := MillSteel.cut(s.items[n].steel, 0, 0.4); ok(both.size() == 2 and both.all(func(e: Dictionary) -> bool: return e.steel.parts[0].get("ours", false)), "both ends of it are")
	var old := MillSteel.whole([MillSteel.part("girder", 2.0)]); var one := MillSteel.together(both[0].steel, Transform3D.IDENTITY, old, Transform3D(Basis.IDENTITY, Vector3(0, 0.3, 0)), Vector3(0, 0.15, 0)).steel as Dictionary
	var back := MillSteel.unpacked(JSON.parse_string(JSON.stringify(MillSteel.packed(one)))); ok(back.parts[0].get("ours", false) and not back.parts[1].has("ours"), "welded to an old one, each keeps its own"); ok(not MillSteel.packed(old).parts[0].has("ours"), "and an old one says nothing of it")
	var bad: Dictionary = MillSteel.packed(one); bad.parts[0].ours = "yes"; ok(MillSteel.unpacked(bad).is_empty(), "nonsense is refused")
	s.items[n].at = MillHeart.BED + Vector3(-1.5, 0, 0); ok(s.heart.in_bed(s) < 0 and s.heart.wants(s) == "", "hauled out, the bed is free")


func _saves() -> void:
	var s := works(); var n := s.add("JunkBeam", MillHeart.PLATE + Vector3(0, 0.3, 0)); s.heart.cast(s, "tube"); run(s, 1.2); ok(s.items[n].where == MillHeart.ID, "half way in")
	var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var b := MillSim.new_game(); ok(b.restore(d), "is a sound save"); ok(b.heart.casting == "tube" and b.heart.lifts.size() == 3 and absf(b.heart.left - s.heart.left) < 0.01, "and goes on from there"); run(b, 5.0); ok(b.items[n].where == "gone", "to its end")
	var old: Dictionary = d.duplicate(true); old.erase("heart"); old.items.erase(str(n)); (old.on as Dictionary).erase("heart"); ok(MillSim.new_game().restore(old), "a save from before it is still good")
	for e: Array in [["strong", 1], ["casting", "sword"], ["left", "x"], ["owes", {"gold": 4}], ["lifts", [n, 0.5]], ["lifts", []], ["lifts", [99999, 0.1, [0, 0, 0]]]]:
		var bad: Dictionary = d.duplicate(true); bad.heart[e[0]] = e[1]; ok(not MillSim.new_game().restore(bad), "refused: %s %s" % e)
