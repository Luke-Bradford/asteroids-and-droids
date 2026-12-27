extends SceneTree
## The Kettle's hatch, her passage and the mess, with no pictures: what frees the door, what the hatch behind does meanwhile, and that nobody
## is ever shut in for good.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## A game with somebody stood in the passage.
func ship() -> MillSim: var s := MillSim.new(); s.start(); s.about = [MillKettle.AT + Vector3(0, 0, -6)]; return s
func slug(s: MillSim, at: Vector3, hot := MillSteel.POURED) -> int:
	var one := MillSteel.whole([MillSteel.part("slug", 0.42)]); if hot > 0.0: one.parts[0].hot = hot
	return s.add_steel(one, MillKettle.AT + at)
## How long until something is so, in the ship's seconds; or -1.
func until(s: MillSim, is_so: Callable, most: float) -> float:
	var t := 0.0
	while t < most:
		s.kettle.step(s, 0.25); t += 0.25
		if is_so.call(): return t
	return -1.0


func _init() -> void:
	found(); swings(); leaned(); propped(); short_of(); shut_in(); on_the_floor(); kept(); in_the_ship(); somewhere()
	_long_way()
	print("KETTLE %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


func found() -> void:
	var s := ship(); var k := s.kettle; ok(k.shut(MillKettle.DOOR), "the door is frozen in"); ok(not k.shut(MillKettle.HATCH), "the hatch is not")
	ok(k.why(MillKettle.DOOR) != "", "so its wheel will not turn"); ok(k.why(MillKettle.HATCH) == "", "and the hatch's does")
	var was := k.save(); until(s, func() -> bool: return false, 600.0); ok(k.save() == was, "what nobody warms does not change")


func swings() -> void:
	var s := ship(); var k := s.kettle; var t := 0.0
	while k.leaf[0] < 1.0 and t < 60.0: k.wind(MillKettle.HATCH, 0.1); t += 0.1
	ok(t > 2.0 and t < 8.0, "a few turns open it: %.1f s" % t); ok(k.why(MillKettle.HATCH) == MillLock.DONE, "and then it is open")
	var shuts := until(s, func() -> bool: return k.leaf[0] <= 0.0, 60.0); ok(shuts > 5.0 and shuts < 20.0, "let go of, it shuts itself: %.1f s" % shuts)
	k.leaf[0] = 1.0; s.about = [MillKettle.AT + Vector3(0.1, 0, 0.1)]; ok(until(s, func() -> bool: return k.leaf[0] < 1.0, 40.0) < 0.0, "but not on anybody")


## Set against the door: it is free before the hatch behind has shut, and the hatch does shut.
func leaned() -> void:
	var s := ship(); var k := s.kettle; var had := k.ice.total(); slug(s, Vector3(0, 0.9, -11.65))
	var free := until(s, func() -> bool: return not k.shut(MillKettle.DOOR), 300.0); ok(free > 8.0 and free < 40.0, "a slug leaned on the door frees it: %.0f s" % free); ok(not k.shut(MillKettle.HATCH), "the way back is still open then: %.2f" % k.over(MillKettle.HATCH))
	var then := until(s, func() -> bool: return k.shut(MillKettle.HATCH), 300.0); ok(then > 5.0 and then < 60.0, "and closes a little after: %.0f s" % then)
	ok(absf(k.ice.total() - had) < 0.01, "there is as much ice as there was: %.3f of %.3f" % [k.ice.total(), had]); ok(k.ice.lost < had * 0.05, "and hardly any of it got out: %.2f" % k.ice.lost)


## The same, with something left in the hatchway.
func propped() -> void:
	var s := ship(); var k := s.kettle; k.leaf[0] = 1.0; slug(s, Vector3(0.1, 0.4, 0.0), 0.0); slug(s, Vector3(0, 0.9, -11.65)); var had := k.ice.total()
	ok(until(s, func() -> bool: return k.leaf[0] < 1.0 or k.shut(MillKettle.HATCH), 300.0) < 0.0, "propped, it neither shuts nor freezes: %.2f" % k.over(MillKettle.HATCH)); ok(not k.shut(MillKettle.DOOR), "the door is free all the same"); ok(k.ice.lost > 3.0, "and the water is gone into the dark: %.1f kg" % k.ice.lost); ok(absf(k.ice.total() - had) < 0.01, "all of it told")


## Too far off to do it. What it did is still done when the next one comes.
func short_of() -> void:
	var s := ship(); var k := s.kettle; var n := slug(s, Vector3(0, 0.3, -7.0)); ok(until(s, func() -> bool: return not k.shut(MillKettle.DOOR), 400.0) < 0.0, "from five metres off it does not free it"); var left := k.over(MillKettle.DOOR); ok(left < 0.9, "but it did something: %.2f" % left)
	s.items[n].where = "gone"; until(s, func() -> bool: return false, 600.0); ok(k.over(MillKettle.DOOR) < left + 0.05, "that stays done: %.2f" % k.over(MillKettle.DOOR))


func shut_in() -> void:
	var s := ship(); var k := s.kettle; k.ice.faces[MillKettle.HATCH].ice = MillKettle.SKIN * 1.7 * MillIce.DENSE; var had := k.ice.total(); ok(k.why(MillKettle.HATCH) != "", "frozen in, the wheel is stuck"); var t := 0.0
	while k.shut(MillKettle.HATCH) and t < 200.0: k.chip(MillKettle.HATCH, 0.1); t += 0.1
	ok(t > 8.0 and t < 40.0, "it can be chipped free by hand, slowly: %.0f s" % t); ok(absf(k.ice.total() - had) < 0.001, "and the chips are still aboard")
	while t < 400.0: k.chip(MillKettle.HATCH, 0.1); t += 0.1
	ok(k.over(MillKettle.HATCH) > 0.1, "but it is never made clean that way")
	var d := ship().kettle; t = 0.0
	while d.shut(MillKettle.DOOR) and t < 600.0: d.chip(MillKettle.DOOR, 0.1); t += 0.1
	ok(t > 70.0 and t < 180.0, "old ice is hard, but the door gives to patience as well: %.0f s" % t); ok(not d.shut(MillKettle.HATCH), "and that way nothing closes behind")
	d.wind(MillKettle.DOOR, MillKettle.OPENS); ok(d.over(MillKettle.DOOR) < 0.01, "what was left on it is scraped off as it goes aside")
	var h := ship(); h.kettle.ice.faces[MillKettle.HATCH].ice = MillKettle.SKIN * 1.7 * MillIce.DENSE; slug(h, Vector3(0, 0.9, -0.4), 1000.0); ok(until(h, func() -> bool: return not h.kettle.shut(MillKettle.HATCH), 200.0) < 0.0, "what is left in the slug does not do it: the whole hull is behind that hatch")


func on_the_floor() -> void:
	var s := ship(); var k := s.kettle; slug(s, Vector3(0, 0.3, -6)); until(s, func() -> bool: return false, 300.0); ok(k.shut(MillKettle.DOOR), "in the middle of the passage it is wasted: %.2f" % k.over(MillKettle.DOOR)); ok(k.over(MillKettle.HATCH) > 0.3, "and what it does drive off goes to the hatch: %.2f" % k.over(MillKettle.HATCH))


func kept() -> void:
	var s := ship(); slug(s, Vector3(0, 0.9, -11.65)); until(s, func() -> bool: return false, 40.0); s.kettle.leaf[1] = 0.4
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new(); ok(t.restore(d), "a save with her in it is taken up")
	for f in MillKettle.FACES.size(): ok(absf(t.kettle.ice.faces[f].ice - s.kettle.ice.faces[f].ice) < 0.002 and absf(t.kettle.ice.faces[f].warm - s.kettle.ice.faces[f].warm) < 0.1, "what is on face %d" % f)
	ok(absf(t.kettle.leaf[1] - 0.4) < 0.002, "and the door"); var old := d.duplicate(true); old.erase("kettle"); ok(MillSim.new().restore(old), "one from before there was a Kettle too")
	for junk: Variant in [7, {}, {"leaf": [0, 0]}, {"leaf": ["a", 0], "ice": d.kettle.ice, "lost": 0}, {"leaf": [0, 0], "ice": [[1, 2]], "lost": 0}, {"leaf": [0, 0], "ice": d.kettle.ice, "lost": "x"}, {"leaf": [0, 0], "ice": d.kettle.ice.map(func(_a: Variant) -> Array: return [INF, 0, 0, 0]), "lost": 0}]:
		var b := d.duplicate(true); b.kettle = junk; ok(not MillSim.new().restore(b), "this is not one: %s" % [str(junk).left(60)])
	var wild := d.duplicate(true); wild.kettle.ice[0] = [-5.0, -9.0, 1.0e30, 9.0]; var w := MillSim.new(); ok(w.restore(wild), "taken up"); var f: MillIce.Face = w.kettle.ice.faces[0]; ok(f.ice >= 0.0 and f.warm > 0.0 and f.white <= 1.0 and f.ice < 1.0e6 and f.wet < 1.0e6, "what is out of all reason is brought within it")


## By the ship's own step, and by the wheels as anybody turns them.
func in_the_ship() -> void:
	var s := ship(); var n := slug(s, Vector3(0, 0.9, -11.65)); var far := slug(s, Vector3(0, 1, 60) - MillKettle.AT)
	var wheels: Array[int] = []; for k in MillLock.WHEELS.size(): if MillLock.WHEELS[k][2] in [MillKettle.WINDS_HATCH, MillKettle.WINDS_DOOR]: wheels.append(k)
	ok(wheels.size() == 4, "a wheel on either side of each: %s" % [wheels]); var door := wheels.filter(func(k: int) -> bool: return MillLock.WHEELS[k][2] == MillKettle.WINDS_DOOR); ok(s.lock.turn(s, door[0], 0.1) != "", "frozen, it does not turn")
	for t in 600: s.step(0.1)
	ok(not s.kettle.shut(MillKettle.DOOR), "in a minute it is free: %.2f" % s.kettle.over(MillKettle.DOOR)); ok(MillSteel.hottest(s.items[n].steel) < MillSteel.hottest(s.items[far].steel) - 100.0, "time goes faster there: %.0f K, and %.0f at home" % [MillSteel.hottest(s.items[n].steel), MillSteel.hottest(s.items[far].steel)])
	ok(s.lock.turn(s, door[0], 0.1) == "", "and it turns")
	for t in 80: s.lock.turn(s, door[0], 0.1)
	ok(s.kettle.leaf[1] >= 1.0, "until the door is aside")


func somewhere() -> void:
	var p := MillKettle.AT + Vector3(0, 1, -6); ok(MillTurn.somewhere(p, MillWire.FAR), "it is a place"); ok(not MillTurn.within(p), "and not Long Tom"); ok(not MillTurn.somewhere(p + Vector3(0, 3000, 0), MillWire.FAR), "but nowhere is not"); var s := MillSim.new(); ok(s.tender.adrift(s, p), "nothing falls there")


## The passage full of ice: cut a block, and what a slug does there and where that goes.
func _long_way() -> void:
	var s := ship(); var k := s.kettle; var n := MillFloe.number(Vector3i(0, 1, 1)); var t := 0.0; var id := -1
	while id < 0 and t < 20.0: id = k.hew(s, n, 0.1); t += 0.1
	ok(id >= 0 and s.items[id].kind == MillFloe.BLOCK and s.items[id].at.distance_to(MillKettle.AT + MillFloe.middle(n)) < 0.01, "a block comes away where it was, in %.1f s" % t); ok(MillMap.ITEMS[MillFloe.BLOCK][1] == roundf(MillFloe.KG), "and weighs what it should")
	ok(MillKettle.within(s.items[id].at) and MillKettle.room_of(s.items[id].at) == 2 and MillKettle.room_of(MillKettle.AT + Vector3(0, 1, -16)) == 1, "which room is which")
	for c: Vector3i in [Vector3i(1, 1, 1), Vector3i(2, 1, 1), Vector3i(3, 1, 1), Vector3i(4, 1, 1)]: for j in 400: if k.hew(s, MillFloe.number(c), 0.1) >= 0: break
	var were := s.items.size(); var held := MillFloe.number(Vector3i(5, 1, 1)); for j in 400: k.hew(s, held, 0.1)
	ok(k.floe.full[held] == 0 and s.items.size() == were, "where somebody is, it comes away in bits")
	# A slug against it, with the window at the end of the mess looking at the dark.
	s = ship(); k = s.kettle; slug(s, Vector3(MillFloe.FROM.x - 0.35, 0.9, -16.6)); var had := k.ice.total(); var window := k.ice.faces[MillKettle.WINDOW].ice; var before := k.floe.weighs(); until(s, func() -> bool: return false, 120.0); var gone := before - k.floe.weighs(); var took := k.ice.faces[MillKettle.WINDOW].ice - window
	ok(gone > 6.0 and gone < 60.0, "a slug drives off a few kilograms of forty tonnes, for all its heat: %.0f" % gone); ok(absf(k.ice.total() - had) < 0.05, "which are still aboard: %.2f of %.2f" % [k.ice.total(), had]); ok(k.ice.faces[MillKettle.STEEL].ice > 5.0 + gone * 0.6 and took < 2.0, "driven off in a hurry it goes no further than the cold steel round it: %.1f kg, and %.1f on the window" % [k.ice.faces[MillKettle.STEEL].ice, took])
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and u.kettle.floe.full == k.floe.full and absf(u.kettle.floe.weighs() - k.floe.weighs()) < 0.1, "kept, what is left of it"); d.kettle.floe = {"full": "00"}; ok(not MillSim.new().restore(d), "and half a passage is refused")
