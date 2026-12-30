extends SceneTree
## The boats that sit on asteroids: which there are, how each ended, what holds them, and what stays behind when the ship goes. No pictures.
## godot --headless --path game -s tests/pick.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_dealt(); _sits(); _built(); _ends(); _legs(); _laid(); _goes(); _stays(); _cut(); _told(); _saves()
	print("PICK %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## A few, on rocks of their own, no two ended alike, and not the same in every game.
func _dealt() -> void:
	var rocks := {}; var ends := {}; var ways := {}
	for by in 200:
		var d := MillPick.dealt(by)
		var seen: Array = d.values(); if seen.size() != 3 or seen[0] == seen[1] or seen[1] == seen[2] or seen[0] == seen[2] or d.has(0): ok(false, "game %d: %s" % [by, d])
		if MillPick.DRILLER not in seen: ok(false, "game %d has no drill" % by)
		for k: int in d: rocks[k] = true; ends[d[k]] = true
		ways[str(d)] = true
	ok(rocks.size() == MillBelt.ROCKS.size() - 1, "any rock but the first may have one"); ok(ends.size() == MillPick.ENDS.size(), "and any end may be met"); ok(ways.size() > 100, "%d different games in 200" % ways.size()); ok(str(MillPick.dealt(7)) == str(MillPick.dealt(7)), "one game is always the same one")


## On the side that is seen, where the line reaches, out of the way of the beam, with stone under it.
func _sits() -> void:
	for k in range(1, MillBelt.ROCKS.size()):
		for by in 6:
			var t := MillPick.spot(k, by); var g := MillGround.new(MillBelt.ROCKS[k]); var size: float = MillBelt.ROCKS[k].size; var eye := MillReel.EYE - Vector3(MillGround.HULL + MillBelt.GAP + size, MillBelt.HIGH, MillGround.MOUTH); var name := "rock %d game %d" % [k, by]
			ok(eye.distance_to(t.origin) < MillReel.LONG - 5.0, "%s: the line reaches: %.0f" % [name, eye.distance_to(t.origin)]); ok(t.basis.y.dot((eye - t.origin).normalized()) > 0.4, "%s: it is on the near side" % name)
			ok(Vector2(t.origin.y, t.origin.z).length() > 8.0, "%s: aside of where the ship cuts" % name); ok(absf(t.basis.determinant() - 1.0) < 0.001, "%s: the right way round" % name)
			var under := g.shown(t * Vector3(0, -1.6, 0)); ok(under > 0.0, "%s: stone under it: %.2f" % [name, under])


## Whatever its end, it is sound steel, small enough to send, and the cab is clear of the ground.
func _built() -> void:
	for d in range(100, 108): for k: int in MillPick.dealt(d): ok(MillPick.spot(k, d).origin.length() > 10.0, "a place for one on rock %d in game %d" % [k, d])
	for end in MillPick.ENDS:
		for k: int in [1, 4, 6]:
			var made := MillPick.drawn(k, 3, end); var s: Dictionary = made.steel; var t := MillPick.spot(k, 3); var g := MillGround.new(MillBelt.ROCKS[k]); var name := "%s on %d" % [end, k]
			ok(s.parts.size() <= 70 and s.joins.size() <= 120, "%s: %d parts, %d joins" % [name, s.parts.size(), s.joins.size()])
			var back := MillSteel.unpacked(JSON.parse_string(JSON.stringify(MillSteel.packed(s)))); ok(not back.is_empty() and back.parts.size() == s.parts.size(), "%s: it keeps" % name)
			var twin := s.duplicate(true); var whole := MillSteel._apart(twin.parts, twin.joins, []); ok(whole.size() == 1, "%s: it is one thing, in %d" % [name, whole.size()])
			ok(MillSteel.loads(s, Basis.IDENTITY, [], 0.0).held, "%s: it is held" % name); ok(MillSteel.weigh(s) > 500.0 and MillSteel.weigh(s) < 1300.0, "%s: %.0f kg" % [name, MillSteel.weigh(s)])
			for p: Dictionary in s.parts:
				# Only what stands on the stone or was driven into it may be in it.
				if p.p not in ["shoe", "tube", "pipe"]:
					for e: float in [-0.5, 0.0, 0.5]: var deep := g.shown(t * (p.at + p.turn * Vector3(p.l * e, 0, 0))); ok(deep < 0.05, "%s: its %s is clear of the rock: %.2f" % [name, p.p, deep])
			for p: Dictionary in s.pins: var d := g.shown(t * p.at); ok(d > -0.35, "%s: a foot is on stone: %.2f" % [name, d])
			var worst := -9.0; for p: Dictionary in s.parts: if p.p in ["stave", "plank"]: worst = maxf(worst, g.shown(t * p.at))
			ok(worst < 0.1, "%s: the cab is out of the stone: %.2f" % [name, worst])
			for i: Array in made.things: ok(MillMap.ITEMS.has(i[0]) and g.shown(t * i[1]) < 0.0, "%s: %s lies clear" % [name, i[0]])


## Each tells how it went.
func _ends() -> void:
	var of := {}; for end in MillPick.ENDS: of[end] = MillPick.drawn(1, 3, end)
	var has := func(end: String, kind: String) -> int: return of[end].things.filter(func(i: Array) -> bool: return i[0] == kind).size()
	ok(has.call("waiting", "Canister") == 2 and has.call("waiting", "Cores") == 1, "switched off by hand, all of it is there"); ok(of.waiting.steel.parts.any(func(p: Dictionary) -> bool: return p.p == "pipe" and p.l > 2.4), "its drill is still in the hole")
	ok(has.call("sold", "Cores") == 0 and has.call("sold", "Canister") == 0 and has.call("sold", "PartDrill") == 0, "sold, there is nothing of use in it"); ok(not of.sold.steel.parts.any(func(p: Dictionary) -> bool: return p.p == "pipe"), "nor its drill")
	for end in MillPick.ENDS: ok(of[end].steel.parts.any(func(p: Dictionary) -> bool: return p.p == "mast" and p.full), "%s: its light still blinks" % end)
	ok(has.call("tank", "Canister") == 0 and of.tank.things.size() >= 5, "its tank burst, and it is all over the place")
	# What flew out went one way.
	var far: Array[Vector3] = []; for i: Array in of.tank.things: if (i[1] as Vector3).distance_to(Vector3(0, MillPick.HIGH, 0)) > 4.0: far.append(((i[1] as Vector3) - Vector3(0, MillPick.HIGH, 0)).normalized())
	ok(far.size() >= 4 and far.all(func(v: Vector3) -> bool: return v.dot(far[0]) > 0.95), "in a line from it: %d" % far.size())
	ok(of.foot.steel.pins.size() == 6 and of.waiting.steel.pins.size() >= 12, "a foot let go, it hangs by two")


## No leg stands through a boulder, nothing aboard one is pressed into anything, whatever the game dealt.
func _legs() -> void:
	for by in 9:
		var of := MillPick.dealt(by)
		for k: int in of:
			var g := MillGround.new(MillBelt.ROCKS[k]); var t := MillPick.spot(k, by); var made := MillPick.drawn(k, by, of[k]); var worst := -9.0
			for p: Dictionary in made.steel.parts:
				if p.p != "tube" or p.l < 1.2: continue
				for j in range(1, 9): var way: Vector3 = p.turn * Vector3.RIGHT; var up := way if way.y > 0.0 else -way; worst = maxf(worst, g.shown(t * (p.at + up * p.l * (j / 8.0 - 0.5))))
			ok(worst < 0.03, "game %d rock %d %s: a leg is %.2f m into stone" % [by, k, of[k], worst])
	# Nor through one of the stones that lie about.
	var by := 3; for k: int in MillPick.dealt(by):
		var g := MillGround.new(MillBelt.ROCKS[k]); var all := g.stones(MillGround.make(k)); var left := MillPick.cleared(all, k, by); ok(left.size() < all.size() and left.size() > all.size() - 60, "rock %d: %d stones of %d were in the way" % [k, all.size() - left.size(), all.size()])
		var t := MillPick.spot(k, by); var near := 0
		for p: Dictionary in MillPick.drawn(k, by, MillPick.dealt(by)[k]).steel.parts:
			if p.p == "shoe": for e in left: near += int(e.origin.distance_to(t * p.at) < e.basis.x.length() * 0.6 + 0.15)
		ok(near == 0, "rock %d: no foot stands in one: %d" % [k, near])


## They are there from the first, each on its rock, and the hall's own wreck is still the hall's.
func _laid() -> void:
	var s := MillSim.new_game(true, 5); var of := s.picks.which(); ok(of.size() == MillPick.FEW, "a new game has them")
	for k: int in of: ok(s.items.values().any(func(i: Dictionary) -> bool: return i.where == MillPick.ON + str(k) and i.has("steel")), "one on rock %d" % k)
	ok(s.items.values().all(func(i: Dictionary) -> bool: return i.where != "rock:0"), "none by the ship"); var w := s.wreck(); ok(w >= 0 and s.items[w].at.x < 20.0, "what lies on H-4 is still what lies on H-4")


func _berth(s: MillSim, k: int) -> void:
	var no := s.cast_off(k); ok(no == "", "the ship goes to %d: %s" % [k, no]); var t := 0.0
	while s.belt.going() and t < 900.0: s.step(0.5); t += 0.5
	ok(s.belt.here == k, "and comes to it")


## Come to its rock, it is by the ship, where it sits. Leave, and it stays there, as it was left.
func _goes() -> void:
	var s := MillSim.new_game(true, 5); var k: int = s.picks.which().keys()[0]; _berth(s, k); var here: Array = s.items.keys().filter(func(n: int) -> bool: return s.items[n].where == "world" and s.items[n].at.x > 60.0 and s.items[n].at.y < 90.0)
	ok(here.size() >= 1, "it is out there"); var boat: int = here.filter(func(n: int) -> bool: return s.items[n].has("steel"))[0]; var at: Vector3 = s.items[boat].at - s.belt.middle(k)
	ok(at.distance_to(MillPick.spot(k, 5).origin) < 5.0, "on its place: %.1f" % at.distance_to(MillPick.spot(k, 5).origin)); ok(s.items[boat].at.distance_to(MillReel.EYE) < MillReel.LONG, "within the line"); var w := s.wreck(); ok(s.items[w].at.x < 20.0, "and H-4's wreck is still H-4's")
	var turn: Quaternion = s.items[boat].turn; _berth(s, 0); ok(s.items[boat].where == MillPick.ON + str(k), "the ship gone, it is on its rock"); ok(s.items[boat].at.distance_to(at) < 0.01 and s.items[boat].turn.is_equal_approx(turn), "where it was")
	_berth(s, k); ok(s.items[boat].where == "world" and (s.items[boat].at as Vector3).distance_to(at + s.belt.middle(k)) < 0.01, "and there again")


## What was left lying on any rock is on it still, and what is aboard comes along.
func _stays() -> void:
	var s := MillSim.new_game(true, 5); var out := s.add("OreIron", s.belt.middle(0) + Vector3(-31, 3, 2)); var loose := s.add("JunkFan", Vector3(48, 6, 60)); var deck := s.add("JunkFan", Vector3(26, 0.3, 40)); var tray := s.add("PartFuse", Vector3.ZERO); s.stow(tray); var ticker := s.items.keys().filter(func(n: int) -> bool: return s.items[n].at.y > 90.0 and s.items[n].where == "world")
	_berth(s, 1); ok(s.items[out].where == "rock:0" and s.items[loose].where == "rock:0", "what drifts out there is left behind"); ok(s.items[deck].where == "world" and s.items[deck].at.x == 26.0, "what is on deck is not"); ok(s.items[tray].where.begins_with("tray"), "nor what is carried"); ok(ticker.all(func(n: int) -> bool: return s.items[n].where == "world"), "nor what is aboard the tender")
	_berth(s, 0); ok(s.items[out].where == "world" and s.items[loose].where == "world", "it is found again")
	# Nobody is left either.
	s.bodies[0].me.at = s.belt.middle(0) + Vector3(-34, 0, 0); ok(s.cast_off(2) != "", "the ship waits for whoever is out there"); s.bodies[0].me.at = Vector3(0, 0, 40); s.bodies[1].me.at = Vector3(70, 3, 50); ok(s.cast_off(2) != "", "whichever of the two it is"); s.bodies[1].me.at = MillTender.AT + Vector3(0, 1, 0); ok(s.cast_off(2) == "", "the tender goes where the ship goes")


## It holds until the last thing that holds it is cut, and then it goes.
func _cut() -> void:
	var s := MillSim.new_game(true, 5); var made := MillPick.drawn(1, 3, "foot"); var n := s.add_steel(made.steel, Vector3(100, 10, 40)); s.events.clear(); var cuts := 0
	while cuts < 8:
		var k := -1; var steel: Dictionary = s.items[n].steel
		for p: Dictionary in steel.pins: k = MillSteel.nearest(steel, p.at)[0]; break
		if k < 0: break
		var on: Dictionary = steel.parts[k]; var at: Vector3 = on.at; var got: Array[int] = []; for j in 400: got = s.saw(n, at, 0.05); if not got.is_empty(): break
		cuts += 1; var boat := -1; for g in got: if boat < 0 or s.weight(g) > s.weight(boat): boat = g
		n = boat; if cuts == 1: ok(MillSteel.loads(s.items[n].steel, Basis.IDENTITY, [], 0.0).held, "one foot of two still holds it")
	ok(cuts == 2 and s.items[n].steel.pins.is_empty(), "two cuts and it is loose: %d" % cuts); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "sprung" and e.item == n and absf(e.way.length() - 1.0) < 0.01), "and it is pushed off")
	# Where nothing falls, nothing is pulled down.
	var girder := MillSteel.whole([MillSteel.part("girder", 8.0)], [], MillSteel.weld(Vector3(-4, 0, 0), Vector3.LEFT, 40.0)); ok(MillSteel.loads(girder).worst > 1.0 and MillSteel.loads(girder, Basis.IDENTITY, [], 0.0).worst < 0.001, "a weak weld is enough where nothing weighs anything")


## Near enough to see how it ended, the ship says what it knows; and cores say what is in the rock they came from.
func _told() -> void:
	var s := MillSim.new_game(true, 5); var of := s.picks.which(); var k: int = of.keys()[0]; _berth(s, k); s.step(0.1); ok(not s.flags.has("m_pick_" + of[k]), "from the ship nothing is known"); s.events.clear()
	s.bodies[0].me.at = s.belt.middle(k) + MillPick.spot(k, 5) * Vector3(0, 2, 4); s.step(0.1); ok(s.flags.has("m_pick_" + of[k]) and s.events.any(func(e: Dictionary) -> bool: return e.what == "remember" and e.text == MillStory.LINES["pick_" + of[k]]), "beside it, it is")
	for end in MillPick.ENDS: ok(MillStory.LINES.has("pick_" + end) and ("m_pick_" + end).length() < 24, "a line for %s" % end)
	for r in MillBelt.ROCKS.size(): var says := MillPick.reads(r); ok(says != "" and says.length() < 90, "rock %d: %s" % [r, says])
	ok(MillPick.reads(3).contains("opper") and not MillPick.reads(1).contains("ice"), "and it is true")
	var got := {}
	for by in 9: for r: int in MillPick.dealt(by): var sim := MillSim.new_game(true, by); for n: int in sim.items: if sim.items[n].kind == "Cores": got[n] = sim.items[n].get("of", -1) == int((sim.items[n].where as String).get_slice(":", 1))
	ok(not got.is_empty() and got.values().all(func(b: bool) -> bool: return b), "cores know their rock")


## A game kept and taken up again has the same ones, and one that makes no sense is refused.
func _saves() -> void:
	var s := MillSim.new_game(true, 5); var k: int = s.picks.which().keys()[1]; _berth(s, k); var text := JSON.stringify(s.save()); ok(text.length() < 120000, "%d letters" % text.length()); var t := MillSim.new(); ok(t.restore(JSON.parse_string(text)), "it is taken up"); ok(str(t.picks.which()) == str(s.picks.which()) and t.items.size() == s.items.values().filter(func(i: Dictionary) -> bool: return i.where != "gone").size(), "the same ones")
	ok(t.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "Cores").all(func(i: Dictionary) -> bool: return i.has("of")), "cores still know their rock")
	var old: Dictionary = JSON.parse_string(text); old.erase("picks"); for n: String in old.items.keys(): if (old.items[n].where as String).begins_with("rock:"): old.items.erase(n)
	t = MillSim.new(); ok(t.restore(old), "one from before there were any is taken up too"); ok(t.picks.which().size() == MillPick.FEW and t.items.values().any(func(i: Dictionary) -> bool: return (i.where as String).begins_with("rock:")), "and gets them")
	for bad: Array in [["where", "rock:9"], ["where", "rock:-1"], ["where", "rock:x"], ["where", "rock:"], ["where", "rock:1:2"], ["of", 99], ["of", "a"]]:
		var d: Dictionary = JSON.parse_string(text); for n: String in d.items: if d.items[n].kind == ("Cores" if bad[0] == "of" else "Steel"): d.items[n][bad[0]] = bad[1]; break
		ok(d.items.values().any(func(i: Dictionary) -> bool: return i.get(bad[0]) == bad[1]) and not MillSim.new().restore(d) or not d.items.values().any(func(i: Dictionary) -> bool: return i.kind == "Cores") and bad[0] == "of", "refused: %s" % [bad])
	for bad: Variant in ["a", -1, 1.5, INF, null, []]: var d: Dictionary = JSON.parse_string(text); d.picks = bad; ok(not MillSim.new().restore(d), "refused: %s" % [bad])
