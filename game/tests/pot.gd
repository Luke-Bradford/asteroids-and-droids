extends SceneTree
## The furnace's heart at Long Tom: cut loose, hung, wound up or thrown, and brought home. No pictures.
## godot --headless --path game -s tests/pot.gd
const DT := 1.0 / 30.0
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_held(); _hung(); _wound(); _sun(); _sums(); _thrown(); _dropped(); _let_go(); _home(); _saves()
	print("POT %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func run(s: MillSim, seconds: float, till := Callable()) -> float:
	var t := 0.0
	while t < seconds and not (till.is_valid() and till.call()): s.step(DT); t += DT
	return t


func said(s: MillSim, what: String) -> bool: return s.events.any(func(e: Dictionary) -> bool: return e.what == what)
func freed(s: MillSim) -> void: for k in MillPot.JAWS: while s.pot.jaws[k] < 1.0: s.pot.saw(s, k, 0.1)
func join(s: MillSim, a: String, b: String) -> void:
	var c := s.new_cable("power", 9.0); ok(s.plug(c, 0, a, 0) == "" and s.plug(c, 1, b, 0) == "", "%s to %s" % [a, b])
## The sun's cells on the winch.
func fed(s: MillSim) -> void: join(s, "suns", "winch"); s._solve()
## The tender's plant, which gives five kilowatts and never stops, on the winch or on the ship's beam.
func plant(s: MillSim, on: String) -> void:
	var n := -1; for id: int in s.items: if s.items[id].kind == MillTender.PLANT: n = id
	s.items[n].where = MillTender.seat("cradle"); join(s, "cradle", on); if on == "intake": ok(s.lever(on) == "", "the beam is on")
	s._solve()


## More is asked than there is: the winch is let go of like anything else, but it has no switch, so what stops is the hook, and it can be sent up again.
func _let_go() -> void:
	var still := MillSim.new_game(); for id: String in MillMap.UNSWITCHED: still.lever(id); ok(still.on[id], "there is no switch on the %s to put it off with" % id)
	var s := MillSim.new_game(); var p := s.pot; p.hang(s); freed(s); plant(s, "grinder"); ok(s.lever("grinder") == "", "a grinder on five kilowatts")
	var c := s.new_cable("power", 9.0); s.plug(c, 0, "grinder", s.free_port("grinder")); ok(s.plug(c, 1, "winch", s.free_port("winch")) == "", "and the winch after it"); run(s, 1.0); p.wind(s, 1)
	run(s, 30.0, func() -> bool: return said(s, "shed")); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "shed" and e.machine == "winch"), "too much is asked, and the winch goes: %s" % [s.events.filter(func(e: Dictionary) -> bool: return e.what == "shed")]); ok(p.run == 0, "the hook stops")
	s.lever("grinder"); var was := p.hook; ok(p.wind(s, 1) == "", "and goes up when it is told to"); run(s, 5.0); ok(p.hook > was + 0.2, "by %.2f m" % (p.hook - was))


func _held() -> void:
	var s := MillSim.new_game(); var p := s.pot; ok(p.where == MillPot.SEAT and p.high == 0.0 and not p.hooked, "it is where it froze"); ok(p.hang(s) == "", "a hook can be put on it as it is"); ok(p.hooked, "and holds"); plant(s, "winch"); p.wind(s, 1); run(s, 20.0); ok(p.high < 0.01, "but the jaws have it"); ok(p.stuck != "", "and it says so: " + p.stuck)
	ok(not p.saw(s, 0, 0.5), "a jaw is not cut in half a second"); ok(p.jaws[0] > 0.0 and p.held(0), "though it is begun"); var t := 0.5; while p.held(0): p.saw(s, 0, 0.1); t += 0.1
	ok(t > 3.0 and t < 12.0, "it takes a while: %.1f s" % t); ok(said(s, "jaw"), "and is told of"); ok(not p.saw(s, 0, 1.0) and not p.saw(s, 9, 1.0) and not p.saw(s, -1, 1.0), "once only, and only what is there")


func _hung() -> void:
	var s := MillSim.new_game(); var p := s.pot; p.wind(s, -1); run(s, 1.0); ok(p.hook < MillPot.HANGS and p.hook >= MillPot.RESTS, "the bare hook goes down by its own weight, as far as there is room"); p.hook = 20.0; ok(p.hang(s) != "" and not p.hooked, "it cannot be put on from twenty metres over it"); p.hook = 0.2; ok(p.hang(s) == "" and p.hook == p.high, "close by it can"); ok(p.unhook(s) == "" and not p.hooked, "and off again, while the jaws hold")
	p.hang(s); freed(s); ok(p.where == MillPot.ROPE, "cut loose on the hook, it hangs"); ok(p.unhook(s) != "" and p.hooked, "a hook with four tonnes on it does not open"); run(s, 3.0); ok(absf(p.high) < 0.01, "and it stays where it is until it is wound")


func _wound() -> void:
	var s := MillSim.new_game(); var p := s.pot; p.hang(s); freed(s); p.wind(s, 1); run(s, 5.0); ok(p.high < 0.01, "nothing goes up without power")
	# By a plant that never stops, all the way, with the bent bars cut away.
	s = MillSim.new_game(); p = s.pot; p.hang(s); freed(s); plant(s, "winch"); p.wind(s, 1); var t := run(s, 900.0, func() -> bool: return p.stuck != ""); ok(p.stuck != "" and p.run == 0, "it catches on something and the winch lets be, after %.0f s" % t); ok(absf(MillPot.rim(p.high) - MillPot.BENT[0]) < 0.3, "under the lower of the two bars, at %.1f" % MillPot.rim(p.high))
	p.wind(s, 1); run(s, 2.0); ok(absf(MillPot.rim(p.high) - MillPot.BENT[0]) < 0.3, "trying again does no good"); while p.bent[0] < 1.0: p.shear(s, 0, 0.1)
	ok(said(s, "bar"), "the bar is cut away"); p.wind(s, 1); run(s, 900.0, func() -> bool: return p.stuck != ""); ok(absf(MillPot.rim(p.high) - MillPot.BENT[1]) < 0.3, "it goes on to the next"); while p.bent[1] < 1.0: p.shear(s, 1, 0.1)
	p.wind(s, 1); t = run(s, 900.0, func() -> bool: return p.high >= MillPot.TOP); ok(p.high >= MillPot.TOP and p.run == 0, "and up to where nothing weighs anything"); ok(s.turn.pull(p.at()) < 0.01, "nothing: %.4f" % s.turn.pull(p.at())); ok(p.unhook(s) == "" and p.where == MillPot.LOOSE, "there the hook comes off")
	# Down again needs nobody's power.
	s = MillSim.new_game(); p = s.pot; p.hang(s); freed(s); p.high = 60.0; p.hook = 60.0; p.wind(s, -1); t = run(s, 200.0, func() -> bool: return p.high <= 0.0); ok(t < 120.0, "down on the brake in %.0f s" % t); run(s, 5.0); ok(p.high >= MillPot.RESTS - 0.01, "it stops on the door while that is shut")


## What the sun leaves is enough, if there is time.
func _sun() -> void:
	var s := MillSim.new_game(); var most := 0.0; var none := 0.0
	for k in 200: s.turn.angle = TAU * k / 200.0; var kw := s.gives("suns"); most = maxf(most, kw); none += 1.0 if kw <= 0.0 else 0.0
	ok(most > 3.33 and most < 5.0, "in full sun %.1f kW: the winch stretches to it" % most); ok(none > 50 and none < 130, "and %d%% of the time nothing" % (none / 2.0)); 
	s = MillSim.new_game(); var p := s.pot; p.hang(s); freed(s); fed(s); p.bent = [1.0, 1.0]; p.wind(s, 1); var t := run(s, 1500.0, func() -> bool: return p.high >= MillPot.TOP); ok(p.high >= MillPot.TOP, "the sun alone brings it up"); ok(t > 180.0 and t < 720.0, "in %.0f s, going and stopping" % t)


## It cannot be lifted with less than it weighs.
func _sums() -> void:
	var s := MillSim.new_game(); var p := s.pot; p.hang(s); freed(s); plant(s, "winch"); p.bent = [1.0, 1.0]; p.wind(s, 1); var kj := 0.0; var t := 0.0
	while p.high < MillPot.TOP and t < 900.0: var had := p.high; s.step(DT); t += DT; kj += MillPot.WEIGHS * s.turn.pull(p.at()) * MillTurn.FALLS * (p.high - had) / 1000.0
	ok(kj > 380.0 and kj < 480.0, "%.0f kJ of lifting" % kj); ok(kj / t < MillPot.DRAWS, "at %.1f kW, and the winch draws %.0f" % [kj / t, MillPot.DRAWS]); ok(t < 240.0, "in %.0f s" % t)


func _thrown() -> void:
	var s := MillSim.new_game(); var p := s.pot; p.hang(s); freed(s); ok(p.let_go(s) != "", "not from inside"); p.wind(s, -1); run(s, 60.0, func() -> bool: return p.stuck != ""); ok(p.high > -5.0, "the door is shut under it"); for k in 100: p.open(s, 0.2)
	ok(p.door == 1.0 and said(s, "letting"), "it is wound open"); p.wind(s, -1); run(s, 60.0, func() -> bool: return p.high <= MillPot.LOW); ok(p.high <= MillPot.LOW, "and out it goes, under the house"); ok(p.at().y < MillTurn.STILL.y - 126.0, "clear of it")
	# Let go when the ship stands level with it, and a little early, and a little late.
	var best := s.turn.due(MillPot.MOUTH, p.down()); ok(best >= 0.0, "there is a moment for it in every turn")
	for e: Array in [[0.0, true], [0.45, true], [-0.45, true], [1.6, false], [-1.6, false], [20.0, false]]:
		var u := MillSim.new_game(); var q := u.pot; q.hooked = true; q.jaws = [1.0, 1.0, 1.0]; q.where = MillPot.ROPE; q.door = 1.0; q.high = MillPot.LOW; q.hook = q.high; plant(u, "intake"); u.turn.angle = fposmod(u.turn.fast * (u.turn.due(MillPot.MOUTH, q.down()) + e[0]), TAU)
		ok(q.let_go(u) == "" and q.where == MillPot.FLIES, "it is let go of"); run(u, 90.0, func() -> bool: return q.where != MillPot.FLIES); ok((q.where == MillPot.HOME) == e[1], "%.2f s off the mark it is %s, %.0f m out" % [e[0], q.where, q.miss])
	# As it is seen from inside, the ship is straight out along the sight at that moment.
	s.turn.angle = 0.0; var when := s.turn.due(MillPot.MOUTH, p.down()); s.turn.angle = fposmod(s.turn.fast * when, TAU); var seen := (Basis(Vector3.BACK, -s.turn.angle) * MillPot.MOUTH + Vector3(0, p.down(), 0)).normalized(); ok(seen.dot(Vector3.RIGHT) > 0.999, "the mouth is then level with what hangs, on the side it goes to: %s" % seen)


## Cut loose with nothing holding it.
func _dropped() -> void:
	var s := MillSim.new_game(); var p := s.pot; freed(s); ok(p.where == MillPot.FALLS, "it goes"); run(s, 8.0); ok(p.where == MillPot.ROPE or p.where == MillPot.SEAT or p.where == MillPot.LIES, "it came down on the door"); ok(p.high <= MillPot.RESTS + 0.01, "and lies there"); p.wind(s, -1); run(s, 12.0); ok(p.hang(s) == "", "where the hook can still reach it"); ok(p.where == MillPot.ROPE, "and it is had after all")
	s = MillSim.new_game(); p = s.pot; p.door = 1.0; freed(s); run(s, 10.0, func() -> bool: return p.where == MillPot.FLIES); ok(p.where == MillPot.FLIES, "with the door open there is nothing to stop it")


## The beam catches what comes near, if it has power. What goes by is a day away.
func _home() -> void:
	var s := MillSim.new_game(); var p := s.pot; p.where = MillPot.AWAY; p.left = MillPot.DAY; p.step(s, 3600.0); ok(p.where == MillPot.AWAY, "an hour is not enough"); p.step(s, MillPot.DAY); ok(p.where == MillPot.HOME and s.flags.has("pot"), "she has been after it"); ok(said(s, "pot_home"), "and says so")
	s = MillSim.new_game(); p = s.pot; p.where = MillPot.LOOSE; p.left = MillPot.FETCHES; p.high = MillPot.TOP; p.step(s, 100.0); ok(p.where == MillPot.LOOSE, "with no beam it hangs there and waits"); plant(s, "intake"); for k in 200: p.step(s, 1.0)
	ok(p.where == MillPot.HOME, "with one it is fetched"); ok(p.hang(s) != "" and p.let_go(s) != "" and p.unhook(s) != "", "and that is that")


func _saves() -> void:
	var s := MillSim.new_game(); s.pot.hang(s); s.pot.saw(s, 1, 2.0); s.pot.shear(s, 0, 1.0); s.pot.open(s, 1.0); s.turn.step(9.0); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); ok(d.has("pot") and d.has("turn"), "both are kept"); var u := MillSim.new_game(); ok(u.restore(d), "taken back"); ok(JSON.stringify(JSON.parse_string(JSON.stringify(u.pot.save()))) == JSON.stringify(d.pot), "as it was"); ok(absf(u.turn.angle - s.turn.angle) < 0.001, "and as far round")
	var good := MillPot.new().save(); ok(MillPot.sound(JSON.parse_string(JSON.stringify(good))), "sound as made")
	for e: Array in [["where", "moon"], ["where", 3], ["high", "x"], ["high", NAN], ["jaws", [1.0]], ["jaws", ["a", 0, 0]], ["bent", null], ["hooked", 1], ["run", 0.5], ["fly", [1, 2]]]: var bad := good.duplicate(true); bad[e[0]] = e[1]; ok(not MillPot.sound(bad), "not sound: %s" % [e])
	var wild := good.duplicate(true); wild.high = 1e9; wild.hook = -1e9; wild.door = 7.0; wild.left = 1e12; var w := MillPot.new(); w.restore(wild); ok(w.high <= MillPot.TOP and w.hook >= MillPot.LOW and w.door <= 1.0 and w.left <= MillPot.DAY, "nor out of its bounds")
	var old := d.duplicate(true); old.erase("pot"); old.erase("turn"); for id: String in ["winch", "suns"]: (old.on as Dictionary).erase(id)
	u = MillSim.new_game(); ok(u.restore(old), "a game from before it is taken too"); ok(u.pot.where == MillPot.SEAT, "with it still to be had")
