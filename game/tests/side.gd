extends SceneTree
## The outside of the Kettle: the same place told from the ship's side and from hers, what is in her and what is not, where it is warm, and
## the ride over and back. No pictures.
## godot --headless --path game -s tests/side.gd

var _good := 0
var _bad := 0


func ok(so: bool, what: String) -> void:
	if so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func at(x: float, y: float, z: float) -> Vector3: return MillKettle.AT + Vector3(x, y, z)


func _initialize() -> void:
	_told(); _in_and_out(); _warm(); _over(); _home(); _known()
	print("SIDE %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func _told() -> void:
	var p := at(12, 3, 4); ok(MillKettle.inward(MillKettle.outward(p)).distance_to(p) < 0.001, "there and back it is the same place"); ok(MillKettle.outward(MillKettle.AT) == MillKettle.PLACE, "her sill is where she lies")
	var front := MillKettle.LIES * Vector3.BACK; ok(front.dot(Vector3.LEFT) > 0.999, "her hatch looks at the ship"); ok((MillKettle.LIES * Vector3.UP).is_equal_approx(Vector3.UP) and MillKettle.LIES.is_conformal() and absf(MillKettle.LIES.determinant() - 1.0) < 0.001, "and she is the right way up")
	for x in [-60.0, 0.0, 60.0, 150.0]: ok(MillKettle.outward(at(x, 0, -16)).x > 150.0, "no part of her is near the ship")
	ok(not MillTurn.within(at(150, 0, 40)) and not MillTurn.within(at(-60, 0, 40)), "nor is any of it Long Tom's")


func _in_and_out() -> void:
	for e: Array in [[Vector3(0, 1, -6), 0], [Vector3(0, 1, -0.2), 0], [Vector3(0, 1, -16), 1], [Vector3(20, 1, -16.5), 2], [Vector3(40, 1, -16.5), 3], [Vector3(50, 1, -16.5), 4], [Vector3(80, -5, -16.5), 5]]: ok(MillKettle.room_of(MillKettle.AT + e[0]) == e[1], "room %d" % e[1]); ok(MillKettle.inside(MillKettle.AT + e[0]), "and that is inside")
	for p: Vector3 in [Vector3(0, 1, 2), Vector3(20, 5, -16.5), Vector3(20, -5, -12), Vector3(0, 6, -8), Vector3(80, 11, -16), Vector3(80, 1, -5), Vector3(-9, 1, -10), Vector3(130, 1, -16)]: ok(MillKettle.within(MillKettle.AT + p) and not MillKettle.inside(MillKettle.AT + p) and MillKettle.room_of(MillKettle.AT + p) == MillKettle.OUT, "%s is out of her" % p)
	ok(not MillKettle.within(at(0, 0, 200)), "and that is too far")
	var k := MillKettle.new(); var out := k.shares(at(20, 6, -16)); var sum := 0.0
	for v in out: sum += v
	ok(sum == 0.0, "what is hot out there warms nothing of hers"); sum = 0.0
	for v in k.shares(at(0, 1, -6)): sum += v
	ok(absf(sum - 1.0) < 0.01, "and in there all of it goes somewhere: %.3f" % sum)


## In the ship's light on the porch one is warm. Elsewhere out there it is as cold as in her.
func _warm() -> void:
	var s := MillSim.new(); s.start(); var c: MillChill = s.bodies[0].chill; c.warm = 250.0; s.about.assign([at(0, 0, 3)])
	for n in 200: s.kettle.step(s, 0.1)
	ok(c.warm > 270.0, "in the light it warms: %.0f" % c.warm); s.about.assign([at(80, 10, -16)]); c.warm = MillChill.FULL
	for n in 600: s.kettle.step(s, 0.1)
	ok(c.warm < 285.0, "out on her back it cools: %.0f" % c.warm); var bare := c.warm; c.warm = MillChill.FULL; s.bodies[0].worn.append(MillMap.COAT)
	for n in 600: s.kettle.step(s, 0.1)
	ok(c.warm > bare + 3.0, "but not in a coat: %.0f" % c.warm)


func _over() -> void:
	var t := MillTurn.new(); var o := MillOver.new(); var from := Vector3(26, 1, 44); o.out(t, from, Vector3(0.5, 0, 0), MillBerth.of("cold")); ok(o.at(t).distance_to(from) < 0.01, "it sets out from where one is"); var was := from; var most := 0.0
	while not o.done(): var p := o.step(t, 0.05); most = maxf(most, p.distance_to(was) / 0.05); was = p; ok(o.roll(t) == 0.0, "nothing turns") if o.age < 0.06 else null
	ok(was.distance_to(MillKettle.outward(MillKettle.PORCH + MillKettle.AT)) < 0.05, "and comes to her porch"); ok(most < 25.0, "at no more than %.0f m a second" % most); ok(o.age < 45.0, "in %.0f s" % o.age)


func _home() -> void:
	var t := MillTurn.new(); var o := MillOver.new(); var p := at(3, 2, 4); o.home(t, p, Vector3(0, 0, 1), MillBerth.of("cold")); ok(o.at(t).distance_to(MillKettle.outward(p)) < 0.01, "home, from where one is as the ship sees it"); var a := o.at(t); var b := o.step(t, 0.05); ok((b - a).x < 0.0, "going on as one went: %s" % (b - a))
	while not o.done(): b = o.step(t, 0.05)
	ok(b.distance_to(MillOver.GATE) < 0.05, "to where the beam has one as it has anybody")


func _known() -> void:
	var s := MillSim.new(); s.start(); s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.flags.cold = true; ok(s.voyage.kettle() == Vector3.ZERO, "she lies there")
	s.me.at = at(0, 1, -5); ok(s.leaves() != "", "the ship does not leave anybody aboard her")
