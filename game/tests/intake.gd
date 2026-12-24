extends SceneTree
## How the ship feeds itself: the lance, the pull, the grate, the hopper and what the mill makes of it. No pictures.
## godot --headless --path game -s tests/intake.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_power(); _cuts(); _pull(); _grate(); _full(); _mills(); _ice(); _aims(); _thrown(); _what_next(); _saves()
	print("INTAKE %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## A game with the mill turning and the intake wired to its bus. `on` is what is switched on.
func fed(on: Array = ["lance", "intake"]) -> MillSim:
	var s := MillSim.new_game(); s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.fitted.drive = true; s.fitted.coolant = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); join(s, "pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); join(s, "pilot", "drive"); for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 6.0); s.on.drive = true; s.spin = 1.0; run(s, 1.0); join(s, "post5", "lance"); join(s, "post5", "intake"); for id: String in on: ok(s.lever(id) == "", "%s comes on" % id)
	return s


func join(s: MillSim, a: String, b: String) -> void: var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b))


## Time goes by, with rock like this under the lance whenever it bites. How many bites.
func run(s: MillSim, seconds: float, rock: Array = []) -> int:
	var bites := 0
	for k in int(seconds * 10.0):
		s.step(0.1)
		if s.intake.due: bites += 1; s.intake.due = false; if not rock.is_empty(): s.intake.bit(rock, Vector3(39, 6.6, 47.6))
	return bites


func _power() -> void:
	var s := MillSim.new_game(); ok(s.lever("lance") != "", "nothing without power"); ok(run(s, 5.0) == 0, "and nothing cut"); s = fed([]); ok(s.live("lance") and s.live("intake"), "the bus reaches both"); ok(s.net_of("drive").demand <= MillMap.BUS_GIVES, "with room to spare")
	ok(run(s, 5.0) == 0, "still nothing until asked"); ok(MillMap.port("post5", 0).origin.distance_to(MillMap.port("lance", 0).origin) < MillMap.CABLE - 2.0, "a cable reaches from the post")


func _cuts() -> void:
	var s := fed(); var n := run(s, 11.0, [0.1, 0.05, 0.0, 0.0]); ok(n >= 8 and n <= 11, "a bite about every second: %d" % n); ok(s.intake.hopper[1] > 0.0, "ore comes aboard: %.2f" % s.intake.hopper[1]); s.lever("lance"); ok(run(s, 5.0) == 0, "off is off")


func _pull() -> void:
	var s := fed(["lance"]); run(s, 60.0, [0.1, 0.05, 0.0, 0.0]); ok(s.intake.hopper[1] == 0.0, "with nothing to pull it in, it hangs out there"); ok(s.intake.hung.size() <= MillIntake.HANGS + 4, "and the lance waits: %d hang" % s.intake.hung.size()); var was: float = s.intake.hung[0].left
	ok(s.intake.hung.all(func(h: Dictionary) -> bool: return h.left == h.whole) and was > 0.5, "none of it nearer"); s.lever("intake"); run(s, 8.0, [0.1, 0.05, 0.0, 0.0]); ok(s.intake.hopper[1] > 0.3, "then in it comes: %.2f" % s.intake.hopper[1])


## Now and then a piece is too hot to let go, and welds itself to the ring. Each one slows it, and enough of them stop it.
func _grate() -> void:
	var s := fed(); var t := 0.0; while s.intake.jams(s) == 0 and t < 600.0: run(s, 1.0, [0.2, 0.001, 0.0, 0.0]); s.intake.hopper[1] = 0.0; t += 1.0
	ok(t > 40.0 and t < 240.0, "one sticks after %d s" % t); var n := s.in_place("grate:0"); ok(n >= 0 and s.items[n].kind == "Rubble", "a real lump, on the grate"); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "jam" and e.item == n), "and it is told")
	ok(s.intake.pull(s) < 1.0 and s.intake.pull(s) > 0.7, "it goes slower: %.2f" % s.intake.pull(s)); while s.intake.jams(s) < MillIntake.SLOTS and t < 9000.0: run(s, 5.0, [0.2, 0.001, 0.0, 0.0]); s.intake.hopper[1] = 0.0; t += 5.0
	ok(s.intake.jams(s) == MillIntake.SLOTS, "left alone it fills"); ok(s.intake.pull(s) == 0.0, "and stops"); var had := s.items.size(); run(s, 120.0, [0.2, 0.001, 0.0, 0.0]); ok(s.items.size() == had, "but it gets no worse"); ok(s.on.lance and not s.tripped, "and breaks nothing")
	ok(s.take(n) == "" and s.items[n].where == "world" and s.intake.pull(s) > 0.0, "one pulled out, and it goes again"); var m := s.in_place("grate:1"); s.shape = "climber"; ok(s.take(m) != "", "too heavy for the climber"); var secs := 0.0
	while not s.apart(m, 0.1) and secs < 9.0: secs += 0.1
	ok(secs < 4.0 and s.items[m].where == "gone", "which cuts it up where it lies: %.1f s" % secs)


## It does not eat the asteroid for nothing.
func _full() -> void:
	var s := fed(); s.on.drive = true; s.store.metal = 999; run(s, 400.0, [0.02, 0.2, 0.0, 0.0]); ok(s.intake.hopper[1] <= MillIntake.HOLDS + 0.001, "the hopper has a brim: %.2f" % s.intake.hopper[1]); ok(s.intake.resting and run(s, 30.0, [0.02, 0.2, 0.0, 0.0]) == 0, "and the lance rests at it"); ok(s.on.lance, "without being switched off")
	s.intake.turn(Vector2(-0.4, 0.0)); ok(run(s, 6.0, [0.02, 0.0, 0.2, 0.0]) > 3 and s.intake.hopper[2] > 0.0, "turned on something else it goes on"); s = fed(); s.store.metal = 999; run(s, 400.0, [0.02, 0.2, 0.0, 0.0]); s.store.metal = 0; run(s, 200.0, [0.02, 0.2, 0.0, 0.0]); ok(not s.intake.resting or s.intake.hopper[1] > MillIntake.HOLDS * 0.5, "and wakes when there is room"); ok(s.store.metal > 10, "metal from it all the while: %d" % s.store.metal)


## The mill gives what it is fed, and nothing else.
func _mills() -> void:
	var s := fed([]); s.store.metal = 5; run(s, 200.0); ok(s.store.metal == 5 and s.store.copper == 0, "no metal out of nothing"); ok(not s.flags.has("fed"), "not fed yet"); ok(not s.intake.making(s, 1), "and makes none"); s.intake.hopper = [0.0, 1.0, 1.0, 0.0] as Array[float]; ok(s.intake.making(s, 1) and s.intake.making(s, 2), "fed, it makes both"); run(s, 200.0); ok(s.store.metal >= 16 and s.store.metal <= 18, "iron becomes metal: %d" % s.store.metal); ok(s.store.copper >= 11 and s.store.copper <= 13, "copper becomes copper: %d" % s.store.copper); ok(s.flags.has("fed"), "fed")
	ok(s.intake.hopper[1] == 0.0, "and is gone"); s.store.metal = MillSim.PILE; s.intake.hopper[1] = 1.0; run(s, 60.0); ok(s.store.metal == MillSim.PILE and s.intake.hopper[1] == 1.0, "it keeps what the store cannot hold"); ok(not s.intake.making(s, 1), "and makes no more"); s.store.metal = 0; s.on.drive = false; s.spin = 0.0; s.flags.erase("mill"); run(s, 60.0); ok(s.store.metal == 0, "a still mill grinds nothing")


func _ice() -> void:
	var s := fed([]); for n: int in s.items: if s.items[n].kind == "Canister" and s.items[n].where == "world": s.items[n].where = "gone"
	s.events.clear(); s.intake.hopper[3] = 1.4; run(s, 200.0); var made := s.events.filter(func(e: Dictionary) -> bool: return e.what == "bottle"); ok(made.size() == 2, "ice is pressed into canisters: %d" % made.size()); ok(s.items[made[0].item].kind == "Canister" and s.items[made[0].item].at.distance_to(MillSim.MILL_OUT) < 0.1, "where the mill gives them")


func _aims() -> void:
	var i := MillIntake.new(); ok(i.way().distance_to((MillIntake.MARK - MillIntake.SEAT).normalized()) < 0.001, "it starts laid on the iron"); i.turn(Vector2(9.0, 9.0)); ok(i.laid.is_equal_approx(Vector2(MillIntake.SIDE, MillIntake.UP)), "it turns so far"); i.turn(Vector2(-99.0, -99.0)); ok(i.laid.is_equal_approx(Vector2(-MillIntake.SIDE, MillIntake.DOWN)), "and no further")
	i.laid = Vector2.ZERO; ok(i.way().distance_to(Vector3.RIGHT) < 0.001, "straight out from the ship"); i.laid = Vector2(0.3, 0.2); ok(i.way().z > 0.2 and i.way().y > 0.1 and i.way().x > 0.8, "left and up are what they say")


## What is thrown on the grate goes the same way as what flies in.
func _thrown() -> void:
	var s := fed(["intake"]); var n := s.add("OreCopper", Vector3(18, 2, 44)); ok(s.intake.feed(s, n) and s.items[n].where == "gone" and absf(s.intake.hopper[2] - MillSim.LUMP) < 0.001, "a lump of ore goes in the hopper"); n = s.add("Rubble", Vector3(18, 2, 44)); ok(not s.intake.feed(s, n), "rubble only sticks again"); n = s.add("JunkFan", Vector3(18, 2, 44)); ok(not s.intake.feed(s, n) and s.items[n].where == "world", "scrap is not ore")
	s.lever("intake"); n = s.add("OreIron", Vector3(18, 2, 44)); ok(not s.intake.feed(s, n), "nor anything while it is still")


func _what_next() -> void:
	var s := MillSim.new_game(); for f: String in ["balcony", "ground", "hall", "hauler", "mill"]: s.flags[f] = true
	ok(s.aim()[0] == "Let the ship eat", "after the mill: " + s.aim()[0]); s.flags.fed = true; ok(s.aim()[0] == "Open the far door", "then the door: " + s.aim()[0]); ok(MillMap.MACHINES.has("sight") and MillMap.ports("sight") == 0, "the sight is there, and wants no cable")


func _saves() -> void:
	var s := fed(); while s.intake.jams(s) < 2: run(s, 5.0, [0.2, 0.05, 0.0, 0.01])
	s.intake.turn(Vector2(-0.2, 0.1)); var d: Variant = JSON.parse_string(JSON.stringify(s.save())); var t := MillSim.new_game(); ok(t.restore(d), "it is kept"); ok(t.intake.laid.is_equal_approx(s.intake.laid) and absf(t.intake.hopper[1] - s.intake.hopper[1]) < 0.001 and t.intake.jams(t) == 2, "where it was laid, what it holds, what is stuck"); ok(JSON.stringify(t.save(), "", true) == JSON.stringify(s.save(), "", true), "and the same again")
	for bad: Array in [["laid", [0.1]], ["laid", ["x", 0]], ["laid", 3], ["hopper", [0, 1]], ["hopper", [0, 1, 2, NAN]], ["milled", "lots"], ["grit", "x"]]:
		var e: Dictionary = (d as Dictionary).duplicate(true); e.intake[bad[0]] = bad[1]; ok(not MillSim.new_game().restore(e), "refused: %s" % [bad])
	var wild: Dictionary = (d as Dictionary).duplicate(true); wild.intake.laid = [99, -99]; wild.intake.hopper = [1e9, 1e9, -5, 1e9]; wild.intake.grit = 1e12; t = MillSim.new_game(); ok(t.restore(wild) and is_equal_approx(t.intake.laid.x, MillIntake.SIDE) and t.intake.hopper[1] == MillIntake.HOLDS and t.intake.hopper[2] == 0.0 and t.intake.grit <= MillIntake.GRIT, "wild numbers are brought to heel")
	for where: String in ["grate:6", "grate:-1", "grate:x", "grate:", "grate:00"]:
		wild = (d as Dictionary).duplicate(true); for k: String in wild.items: if (wild.items[k].where as String).begins_with("grate:0"): wild.items[k].where = where
		ok(not MillSim.new_game().restore(wild), "no such place: " + where)
	wild = (d as Dictionary).duplicate(true); for k: String in wild.items: if (wild.items[k].where as String).begins_with("grate:0"): wild.items[k].kind = "JunkFan"
	ok(not MillSim.new_game().restore(wild), "nothing but rubble sticks"); (d as Dictionary).erase("intake"); ok(not MillSim.new_game().restore(d), "nor a save without it")
