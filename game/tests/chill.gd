extends SceneTree
## How warm a droid is, by itself: how long it lasts in the dark, what a coat does, and what a hot thing beside it does.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## Seconds till it seizes with so much round it, or till `most`.
func lasts(round_: float, hot: Array, coat: bool, most := 1.0e6) -> float:
	var c := MillChill.new(); var t := 0.0
	while t < most and not c.seized(): c.out(10.0, round_, hot, coat); t += 10.0
	return t


func _init() -> void:
	ok(absf(MillChill.gains(290.0, 125.0, [], false) + 497.0) < 25.0, "bare, it gives off some 700 W and makes 200: %.0f" % MillChill.gains(290.0, 125.0, [], false))
	var slow := MillChill.new(); var t := 0.0
	while slow.pace() == 1.0: slow.out(10.0, 125.0, [], false); t += 10.0
	t /= MillKettle.HASTE; ok(t > 240.0 and t < 540.0, "without a coat it begins to drag in some minutes aboard the Kettle: %.0f s" % t)
	var bare := lasts(125.0, [], false) / MillKettle.HASTE; ok(bare > 900.0 and bare < 1800.0, "and stops in twenty or so, for the colder it is the less it gives off: %.0f s" % bare)
	ok(lasts(125.0, [], true, 4.0e5) >= 4.0e5, "and in one as long as one likes"); var c := MillChill.new(); c.out(1.0e5, 125.0, [], true); ok(c.warm == MillChill.FULL, "for it is never cold at all: %.0f" % c.warm)
	ok(MillChill.gains(280.0, 125.0, [[1.5, 230000.0]], false) > 2000.0, "beside a slug from the mould a bare droid warms"); c = MillChill.new(); c.warm = 240.0; c.out(60.0, 125.0, [[1.5, 60000.0]], false); ok(c.warm > 240.0, "and by one that has gone red: %.1f" % c.warm)
	ok(c.pace() < 1.0 and c.pace() > MillChill.SLOWEST, "cold, it drags: %.2f" % c.pace()); c.warm = 270.0; ok(c.pace() == 1.0, "but not from the first"); c.warm = MillChill.SEIZES; ok(c.seized() and absf(c.pace() - MillChill.SLOWEST) < 0.001 and c.cold() == 1.0, "and then it stops")
	c.in_air(MillChill.MENDS); ok(c.warm == MillChill.FULL, "in air it is soon itself again"); c.out(1.0e6, 125.0, [], false); ok(c.warm >= 125.0, "nothing is colder than what is round it: %.0f" % c.warm)
	_aboard(); _coated(); _kept()
	print("CHILL %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


const DT := 0.1
## A ship with somebody standing at each of these places.
func _ship(places: Array[Vector3]) -> MillSim:
	var s := MillSim.new(); s.start(); s.about.assign(places.map(func(p: Vector3) -> Vector3: return MillKettle.AT + p)); return s
## So many seconds aboard, and what was said meanwhile.
func _wait(s: MillSim, seconds: float) -> Array[Dictionary]:
	s.events.clear(); var t := 0.0
	while t < seconds: s.kettle.step(s, DT); t += DT
	return s.events.duplicate()


func _aboard() -> void:
	var s := _ship([Vector3(0, 0, -6), Vector3(0, 0, 1.2)]); _wait(s, 120.0); var a: MillChill = s.bodies[0].chill; var b: MillChill = s.bodies[1].chill
	ok(a.warm < MillChill.FULL - 5.0, "in the passage one cools: %.1f" % a.warm); ok(b.warm == MillChill.FULL, "beside the boat, outside the hatch, one does not: %.1f" % b.warm)
	var went := _wait(s, 1800.0).filter(func(e: Dictionary) -> bool: return e.what == "seized"); ok(went.size() >= 1 and went[0].by == 0, "in the end it stops, and it is said whose joints they are"); ok(not a.seized(), "and it is not left so")
	a.warm = 240.0; s.about[0] = MillKettle.AT + Vector3(0, 0, 1.2); _wait(s, MillChill.MENDS); ok(a.warm == MillChill.FULL, "back at the hatch it comes round")
	a.warm = 240.0; s.about[0] = Vector3(0, 0, 20); _wait(s, MillChill.MENDS); ok(a.warm == MillChill.FULL, "and at home")
	# One of them away: the other goes on.
	s.about.resize(1); s.about[0] = MillKettle.AT + Vector3(0, 0, -6); _wait(s, 5.0); ok(a.warm < MillChill.FULL, "alone aboard, one cools as well")


## With a hot length beside it, and with a coat.
func _coated() -> void:
	var bare := _ship([Vector3(0, 0, -6)]); _wait(bare, 240.0)
	var hot := _ship([Vector3(0, 0, -6)]); var one := MillSteel.whole([MillSteel.part("slug", 0.42)]); one.parts[0].hot = MillSteel.POURED; hot.add_steel(one, MillKettle.AT + Vector3(0, 0.3, -7.4))
	_wait(hot, 240.0); ok(hot.bodies[0].chill.warm > bare.bodies[0].chill.warm + 1.0, "a hot length keeps one warm: %.1f and %.1f" % [hot.bodies[0].chill.warm, bare.bodies[0].chill.warm])
	var s := _ship([Vector3(0, 0, -6)]); var c := s.add("PartCoat", Vector3.ZERO); ok(s.wear(c) == "", "a coat goes on"); _wait(s, 1200.0); ok(s.bodies[0].chill.warm == MillChill.FULL, "and with it on one does not cool at all: %.1f" % s.bodies[0].chill.warm)
	ok(s.wear(s.add("PartDrill", Vector3.ZERO)) == "" and s.wear(s.add("PartSounder", Vector3.ZERO)) == "", "it takes up no arm"); var kept: Variant = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new(); t.start(); ok(t.restore(kept) and t.wears("PartCoat") and t.worn.size() == 3, "all three are kept")
	ok(not s.knows("PartCoat"), "nobody prints one before there is a use for it"); s.flags.cold = true; ok(s.knows("PartCoat"), "and then anybody can")


func _kept() -> void:
	var s := _ship([Vector3(0, 0, -6)]); s.bodies[0].chill.warm = 251.5; s.bodies[1].chill.warm = 244.0; var kept: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new(); t.start()
	ok(t.restore(kept) and t.bodies[0].chill.warm == 251.5 and t.bodies[1].chill.warm == 244.0, "how cold each is, is kept")
	for bad: Variant in ["cold", null, [], NAN]: var d := kept.duplicate(true); d.warm = bad; ok(not MillSim.new().restore(d), "%s is no warmth" % str(bad))
	for wild: Array in [[-1.0e9, MillChill.SEIZES], [1.0e9, MillChill.FULL]]: var d := kept.duplicate(true); d.mate.warm = wild[0]; t = MillSim.new(); t.start(); ok(t.restore(d) and t.bodies[1].chill.warm == wild[1], "%.0f is brought in to what can be" % wild[0])
	var old := kept.duplicate(true); old.erase("warm"); old.mate.erase("warm"); t = MillSim.new(); t.start(); ok(t.restore(old) and t.bodies[0].chill.warm == MillChill.FULL, "a game from before there was any cold still loads")
