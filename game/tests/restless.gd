extends "res://tests/voyage.gd"
## Somebody who tries everything on everything, in no order and for no reason. Whatever they do, the game can be put away and taken up again,
## there is something to aim at, nothing is a number that is none, and nothing has gone where nobody could find it.
## godot --headless --path game -s tests/restless.gd   SEED=n one game, else a dozen of them; SAY=1 prints what was done before a fault

## A hand let go of, which is nothing to the rules; and a word that means another thing to every object there is.
const NOT_OURS := "free"
const SPELLS := 40
const DEEDS := 30
var s: MillSim
var luck := RandomNumberGenerator.new()
var did: Array[String] = []
var tried := {}
## Where one may be found, and things with one.
var places: Array[Vector3] = [Vector3(0, 8, 4), Vector3(-8, 0, 18), Vector3(-17, 0, 36), Vector3(6, 0, 38), Vector3(3, 0, 135), Vector3(0, 0, 157), Vector3(3, -9, 143), Vector3(7, -9, 190), Vector3(24, 0, 44), Vector3(26.6, 0.3, 54.9), Vector3(60, 5, 44), Vector3(120, 5, 44),
	MillTender.AT + Vector3(0, 1, 0), MillTurn.STILL + Vector3(-4, -122, 0), MillTurn.HEAD + Vector3(0, -231, 0), MillKettle.AT + Vector3(0, 0.1, 2.75), MillKettle.AT + Vector3(0, 0, -6), MillKettle.AT + Vector3(0, 0, -15), MillKettle.AT + Vector3(50, 0, -16), MillKettle.AT + Vector3(-60, 0, 0),
	MillParasol.AT + MillParasol.PORCH, MillParasol.AT + Vector3(39.7, 0, -16), MillParasol.AT + Vector3(0, 90, 60), MillGate.AT + Vector3(0, 0.3, 2), MillGate.AT + MillRing.CLAMP + Vector3(0, -0.4, 1), MillGate.AT + Vector3(0, 60, 180)]


func _initialize() -> void:
	var one := OS.get_environment("SEED"); var games: Array = [int(one)] if one != "" else range(1, 13)
	for n: int in games: _play(n)
	var never := MillWire.VERBS.keys().filter(func(v: String) -> bool: return v != NOT_OURS and s.has_method(v) and not tried.has(v)); ok(never.is_empty() or one != "", "never tried: %s" % [never])
	print("RESTLESS %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func _play(n: int) -> void:
	luck.seed = n; did.clear()
	match n % 3:
		0: s = MillSim.new_game(true, n)
		1: s = works()
		2: s = lit(); for f: String in ["board", "m_green", "nurse", "hauler", "fed", "open", "commons", "shoot", "row", "door"]: s.flags[f] = true
	for k in SPELLS:
		for j in DEEDS: _does_something()
		var dt: float = [0.1, 0.5, 5.0, 120.0, 3600.0][luck.randi() % 5]; for j in 12: s.step(dt)
		if not _whole(n, k): return
		if s.items.size() > 420: return


func _any(a: Array) -> Variant: return a[luck.randi() % a.size()] if not a.is_empty() else null
func _spot() -> Vector3: return (_any(places) as Vector3) + Vector3(luck.randf_range(-1, 1), luck.randf_range(0, 1), luck.randf_range(-1, 1))
## Something to hand to a verb that wants one of these.
func _arg(kind: String) -> Variant:
	match kind:
		"m": return _any(MillMap.MACHINES.keys() + ["ring", "phases"])
		"c": return _any(s.cables.keys())
		"e": return luck.randi() % 2
		"p": return luck.randi() % 12
		"i": return _any(s.items.keys().filter(func(n: int) -> bool: return s.items[n].where != "gone"))
		"k": return _any(MillMap.RECIPES.keys() + Array(MillMap.WORN))
		"q": return _any(MillHeart.CASTS.keys())
		"s": return _any(MillMap.SHAPES.keys())
		"w": return _any(MillMap.WRECKS.keys())
		"r": return luck.randi() % MillBelt.ROCKS.size()
		"f": return _any(MillWire.NOTICED as Array)
		"v": return Vector3(luck.randf_range(-6, 6), luck.randf_range(-6, 6), luck.randf_range(-6, 6))
		"a": return _spot()
		"t": return Transform3D(Basis(Vector3.UP, luck.randf() * TAU), _spot())
	return null


func _does_something() -> void:
	s.about.assign([_spot()]); s.me.at = s.about[0]
	match luck.randi() % 15:
		0, 1, 2, 3, 4: _verb()
		5: var w := luck.randi() % MillLock.WHEELS.size(); _did("wheel %d" % w); for k in 40: s.lock.turn(s, w, 0.5)
		6: var n: int = _arg("i"); if s.items[n].where == "world": s.items[n].at = _spot(); _did("carry %d to %s" % [n, s.items[n].at])
		7:
			var n: int = _arg("i"); var by: String = _any(["grind", "apart", "saw"]); _did("%s %d" % [by, n])
			for k in 1 if by == "grind" else 30:
				if not s.items.has(n) or s.items[n].where != "world": break
				match by:
					"grind": s.grind(n)
					"apart": s.apart(n, 0.2)
					"saw": if s.items[n].has("steel"): s.saw(n, s.items[n].at, 0.2)
		8: s.cut(_arg("w"), luck.randi() % MillMap.CAR.size(), 9.0); _did("cut at a wreck")
		9:
			var k := luck.randi() % MillPot.JAWS; _did("jaw %d" % k); for j in 60: s.pot.saw(s, k, 0.1)
			k = luck.randi() % MillPot.BENT.size(); for j in 50: s.pot.shear(s, k, 0.1)
		10: _did("hew"); for k in 30: var n := s.kettle.floe.nearest(MillFloe.middle(0)); if n >= 0: s.kettle.hew(s, n, 0.5)
		11: s.intake.bit([luck.randf(), luck.randf(), luck.randf(), luck.randf()], Vector3(120, 5, 44)); s.dig([0.3, 0.3, 0.3, 0.1], _spot()); _did("dig")
		12: _did("cast off, %s" % s.cast_off(luck.randi() % MillBelt.ROCKS.size()))
		14: _weld()
		13: _did("sail to %d" % (luck.randi() % 5)); s.course(luck.randi() % 5); s.on.lance = false; s.me.at = Vector3(0, 8, 4); for k in 120: s.lock.turn(s, MillVoyage.WHEEL, 0.1)


func _verb() -> void:
	var v: String = _any(MillWire.VERBS.keys().filter(func(x: String) -> bool: return x != NOT_OURS and s.has_method(x) and not "l" in MillWire.VERBS[x])); var args: Array = []
	for kind in MillWire.VERBS[v] as String: args.append(_arg(kind))
	if null in args or not MillWire.may_ask(v, args, s): return
	# A pair of ports that one can see is one that is there.
	if v in ["plug", "uncoil", "dock"]: args[-1] = int(args[-1]) % maxi(1, MillMap.ports(args[-2]))
	# What the ship does with these takes less than what a hand says, or more.
	if v == "uncoil": args = [args[0]]
	if v == "shed": args.append(_spot())
	tried[v] = true; _did("%s%s" % [v, args]); s.callv(v, args)
	if v == "doze" and s.sleep.asleep: for k in 60: if s.sleep.asleep: s.sleep.pass_by(s, s.sleep.bit(s))
	if v == "lie" and luck.randf() < 0.6: s.rise()


## One cut plate to another, or to what it stands on. A hand says this in a list, so it is not among the verbs above.
func _weld() -> void:
	var plates := s.items.keys().filter(func(n: int) -> bool: return s.items[n].where == "world" and s.items[n].has("steel")); if plates.is_empty(): return
	var n: int = _any(plates); var other: int = _any(plates) if luck.randf() < 0.6 else -1; var at := _spot(); if other >= 0: at = (s.items[other].at as Vector3) + Vector3(luck.randf_range(-1, 1), luck.randf_range(-1, 1), luck.randf_range(-1, 1))
	tried["fix"] = true; _did("weld %d to %d" % [n, other]); s.fix(n, Transform3D(Basis(Vector3.UP, luck.randf() * TAU), at), at, Vector3.UP, other)
	if luck.randf() < 0.3 and s.items.has(n) and s.items[n].where == "world" and not s.items[n].steel.pins.is_empty(): s.give(n, 0)


func _did(what: String) -> void: did.append(what)


## Put away and taken up; and is all of it somewhere?
func _whole(n: int, k: int) -> bool:
	var fine := true; var text := JSON.stringify(s.save()); var d: Dictionary = JSON.parse_string(text); var u := MillSim.new()
	if not u.restore(d): fine = false; ok(false, "game %d, spell %d: it cannot be taken up again, for %s" % [n, k, _spoils(d)])
	elif JSON.stringify(u.save()).length() < 100: fine = false
	if fine and (s.aim().size() != 2 or u.aim()[0] != s.aim()[0]): fine = false; ok(false, "game %d, spell %d: it wants %s, and then %s" % [n, k, s.aim(), u.aim()])
	for i: int in s.items: if not (s.items[i].at as Vector3).is_finite(): fine = false; ok(false, "game %d: thing %d is nowhere" % [n, i])
	if fine:
		ok(true, ""); did.clear(); if k % 7 == 6: s = u
	elif OS.get_environment("SAY") != "": print("  did: ", " | ".join(did))
	s.events.clear(); return fine


## What of all that was put away is not believed: each part of it, and each thing, is tried in a game that is otherwise new.
static func _spoils(d: Dictionary) -> String:
	var new: Dictionary = JSON.parse_string(JSON.stringify(MillSim.new_game().save())); var out := ""
	# The rest leans on the cables: if it is one of them there is no more to be learned.
	var taken := {}
	for c: String in d.cables:
		var one := new.duplicate(); one.cables = new.cables.duplicate(); if not one.cables.has(c): one.cables = {"1": one.cables["1"], "2": one.cables["2"], "3": one.cables["3"]}
		one.cables[c] = d.cables[c]; if not MillSim.new().restore(one): out += "cable %s %s  " % [c, JSON.stringify(d.cables[c])]
		for e: Array in d.cables[c].ends:
			var at := "%s %d" % [e[0], int(e[1])]
			if e[0] != "" and taken.has(at): out += "cables %s and %s are both in %s  " % [taken[at], c, at]
			taken[at] = c
	if out != "": return out
	for part: String in d:
		if part == "items": continue
		var one := new.duplicate(); one[part] = d[part]; one.cables = d.cables; if not MillSim.new().restore(one): out += "%s %s  " % [part, JSON.stringify(d[part]).left(300)]
	for n: String in d.items: var one := new.duplicate(); one.items = {n: d.items[n]}; if not MillSim.new().restore(one): out += "%s: %s  " % [n, JSON.stringify(d.items[n]).left(300)]
	return out
