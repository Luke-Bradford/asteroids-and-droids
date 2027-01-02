class_name MillNet
extends Node
## Two droids on one ship. One machine runs the ship, and what it says is so. The other follows the same rules a step ahead: whoever
## plays there does a thing and sees it done at once, the ship is told of it, and what the ship makes of it comes back and is taken
## up. Only what the ship makes new, or takes apart, has to be waited for. Whatever is asked for is asked again here: that it is
## there, that it is that droid's to use, and that it is in reach.

## Seconds between one word and the next: of the rules, of where things are, of what turns and moves, and of what may wait.
const TELLS := 0.12
const MOVES := 0.05
const PULSE := 0.1
const WAITS := 1.0
## Things to a message, so that it goes in one piece, and how many more times a thing that has come to rest is told of.
const ROOM := 36
const AGAIN := 3
## How long to wait to be answered before taking the ship at its word all the same.
const PATIENCE := 1.2
## How near a droid's eyes must be to a thing it lifts, a socket, a machine as big as these are.
const ARM := 5.0
const SOCKET := 5.5
const MACHINE := 10.0
const THROWS := 9.0

var game: MillGame
var sim: MillSim
var link: MillLink
var mate := MillMate.new()
## Does this machine run the ship?
var host := true
var _inbox: Array[Dictionary] = []
var _tell := 0.0
var _move := 0.0
var _beat := 0.0
## Where each thing was kept when it was last looked at, and how many pins held each length.
var _where := {}
var _pins := {}
var _bound := 0

# The ship's side.
## What the mate has in its hands: a thing's number, a cable's [id, end].
var hands := {"item": -1, "end": []}
var _known := {}
var _seen := 0
var _told := {}
var _events: Array = []
var _moved := {}
var _still := {}
var _turn := 0
var _waited := 0.0

# The other side.
var _asked := 0
var _kept := {}
## Words of the ship not taken up yet, and for how long.
var _due: Array[Dictionary] = []
var _late := 0.0
## Where things are to go, by code. What is in these hands, or was until the ship has heard otherwise, goes its own way: by code, the
## number of the word that let go of it.
var _to := {}
var _mine := {}
var _noticed := {}
var _armed := true
var _dressed: Array[String] = []
## What is told with the next pose: a shove at a loose thing, or at the sled.
var push: Array = []
var sled: Array = []
var theirs := {}


func setup(g: MillGame, l: MillLink) -> void:
	game = g; sim = g.sim; link = l; host = l.host; g.add_child(mate); mate.setup(g, 1 if host else 0); link.said.connect(func(m: Dictionary) -> void: _inbox.append(m)); link.lost.connect(_lost); _bound = sim.belt.bound; _look()
	if host:
		link.joined.connect(_let_in); if link.up: _let_in()
	else:
		_kept = link.whole.save; link.whole = {}; mate.arrive(sim.bodies[0].me.at); _armed = sim.armed; _dressed = sim.worn.duplicate(); link.send({"k": "here"}); link.settled()


## What there is to do, and what has come upon the other one besides, as long as it matters.
func aim(own: Array[String]) -> Array[String]:
	if alone() or not mate.here or not sim.armed or sim.bodies[mate.who].armed or sim.flags.has("commons"): return own
	return [own[0], own[1] + " And something has the other one's cutter, over on the dark side."]


## Nobody else is aboard.
func alone() -> bool: return not mate.here
## Is this in the other droid's hands?
func taken(id: int) -> bool: return mate.here and (hands.item == id if host else (mate.said.has("hold") and mate.said.hold[0] == id))
## Have both droids hold of it, one at each end?
func both(id: int) -> bool: return id >= 0 and game.carrying == id and taken(id)
func taken_end(c: int, e: int) -> bool:
	if not mate.here: return false
	if host: return hands.end == [c, e]
	return mate.said.has("end") and mate.said.end[0] == c and mate.said.end[1] == e


func _lost(why: String) -> void:
	if host:
		if mate.here: _put_all_down(); mate.leave(); game.hud.tell("The other droid has gone.", "warn")
		_known = {}; _inbox.clear(); game.menu.refresh()
	else: game.go_home(why)


# --- each step, each frame ---------------------------------------------------------------------------------------

## On the clock of the physics, before anything else moves.
func step(dt: float) -> void:
	mate.step(dt); if not mate.here: return
	if host: _hands_of_mate(dt)
	else: _follow(dt)


## What has been heard, before the news is read out.
func listen(dt: float) -> void:
	for m in _inbox: _hear(m)
	_inbox.clear(); if host or _due.is_empty(): return
	_late += dt; if int(_due.back().seen) >= _asked or _late > PATIENCE: _take_up()


## Once the news has been read out, see that what is shown is what is so; then tell the other machine.
func settle(dt: float) -> void:
	if mate.here or not host: _match()
	mate.show_as(dt); if not link.up and host: return
	_move += dt; _beat += dt; _tell += dt
	if _move >= MOVES: _move = 0.0; link.send(_pose(), false); if host and mate.here: _tell_moves()
	if not host: _look_out(); return
	if not mate.here: return
	if _beat >= PULSE: _beat = 0.0; link.send(_pulse(), false)
	_tell_rules(dt)


func _hear(m: Dictionary) -> void:
	match m.k:
		"pose": if mate.here and MillWire.is_pose(m, sim): mate.hear(m)
		"here": if host and not mate.here and not _known.is_empty(): link.settled(); mate.arrive(sim.bodies[1].me.at); game.hud.tell("Another droid is awake.", "good"); game.menu.refresh()
		"ask": if host and mate.here and m.get("n") is int: _seen = maxi(_seen, m.n); if MillWire.may_ask(m.get("verb"), m.get("args"), sim): _do(m.verb, m.args)
		"state": if not host and m.get("seen") is int and m.get("d") is Dictionary and m.get("hands") is Dictionary: _due.append(m); if not MillWire.merge(_kept, m.d): game.go_home("What the ship says makes no sense.")
		"moves": if not host: _heard_moves(MillWire.moves_in(m.get("f")))
		"pulse": if not host: _take_pulse(m)
		"grab": if not host: game.dread.grabbed()


# --- the ship's side ---------------------------------------------------------------------------------------------

## Somebody has given the word: the ship as it is, all of it.
func _let_in() -> void:
	hands = {"item": -1, "end": []}; _seen = 0; _told = {}; _events = []; _moved = {}; _still = {}; mate.leave(); game.keep(); var apart := sim.first_night() and game.body.position.y > MillSim.UP_THERE; sim.bodies[1].me = {"at": MillSim.WAKES_BELOW if apart else game.beside(), "yaw": -PI * 0.5 if apart else game.yaw, "pitch": 0.0}; _known = sim.save().duplicate(true); link.send({"k": "whole", "save": _known, "time": sim.time})


## The rules have told of something. What that droid did itself it has seen already.
func heard(e: Dictionary) -> void:
	if not host or _known.is_empty() or e.has("foreseen") or not MillWire.NEWS.has(e.what) or not (mate.here or e.what == "bite"): return
	var said := {"what": e.what, "by": e.get("by", 0)}; for part: String in MillWire.NEWS[e.what]: if e.has(part): said[part] = e[part]
	_events.append(said)


func _tell_rules(dt: float) -> void:
	_waited += dt; var answers: bool = _told.get("seen", -1) != _seen or _told.get("hands") != hands; if not answers and _tell < TELLS: return
	_tell = 0.0; var now := sim.save(); var d := MillWire.changes(now, _known); var sounds := game.air.passed; game.air.passed = []
	if MillWire.can_wait(d, _known) and _waited < WAITS: d = {}
	else: _waited = 0.0
	if d.is_empty() and _events.is_empty() and sounds.is_empty() and not answers: return
	d = d.duplicate(true); MillWire.merge(_known, d.duplicate(true)); link.send({"k": "state", "seen": _seen, "hands": hands, "time": sim.time, "d": d, "events": _events, "sounds": sounds}); _events = []; _told = {"seen": _seen, "hands": hands.duplicate(true)}


## Everything that has moved since it was last told of, a few times over once it lies still, and always a few of the rest: any one
## word of this may be lost.
func _tell_moves() -> void:
	var list := {}; for id: int in game.things: var t: MillItem = game.things[id]; if t.visible: list[id] = t.transform
	for c: int in game.ropes: for e in 2: if sim.cables.has(c) and sim.cables[c].ends[e].machine == "": list[MillWire.end_code(c, e)] = (game.ropes[c] as MillRope).plugs[e].transform
	var f := PackedFloat32Array(); var codes := list.keys(); if codes.is_empty(): return
	for n in 2: _turn = (_turn + 1) % codes.size(); MillWire.add_move(f, codes[_turn], list[codes[_turn]])
	for code: int in codes:
		var now: Transform3D = list[code]; var was: Variant = _moved.get(code); var same: bool = was != null and now.origin.distance_squared_to(was.origin) < 0.000004 and absf(now.basis.x.dot(was.basis.x)) > 0.99998 and absf(now.basis.y.dot(was.basis.y)) > 0.99998
		_still[code] = _still.get(code, AGAIN) + 1 if same else 0; if same and _still[code] > AGAIN: continue
		_moved[code] = now; MillWire.add_move(f, code, now); if f.size() >= ROOM * 8: link.send({"k": "moves", "f": f}, false); f = PackedFloat32Array()
	if not f.is_empty(): link.send({"k": "moves", "f": f}, false)


func _pulse() -> Dictionary:
	var i := sim.intake; var bays: Array = []; for b in game.view.bays: bays.append(b.tell())
	return {"k": "pulse", "f": PackedFloat32Array([sim.spin, sim.open, sim.port, sim.raised, sim.sleds.along, sim.sleds.speed, sim.frost[0], sim.frost[1], i.laid.x, i.laid.y, sim.lock.wound, sim.tender.hatch]), "is": [i.resting, i._missed, sim.jammed, game.sighting, sim.story.seen], "bays": bays, "hauler": game.hauler.tell(), "vigil": game.vigil.tell(), "dread": game.dread.tell(), "out": game.view.out.duplicate(), "shut": game.dream.shut}


## A thing the other droid has asked to have done.
func _do(verb: String, args: Array) -> void:
	sim.acting = 1; var from := sim.events.size(); _perform(verb, args)
	if verb in MillWire.FORESEEN: for k in range(from, sim.events.size()): sim.events[k].foreseen = true
	sim.acting = 0


func _has(id: int) -> bool: return hands.item == id or id in sim.tray()
func _near(id: String, far := MACHINE) -> bool:
	var at: Vector3 = game.hauler.position if id == "hauler" else (MillMap.RING_AT if id == "ring" else MillMap.MACHINES["drive" if id == "phases" else id].at); return mate.reaches(at, far)


## Is this lying where that droid can get at it, and in nobody else's hands or on their back?
func _free(id: int) -> bool:
	if not game.things.has(id) or (game.carrying == id and not sim.heavy(id)): return false
	var where: String = sim.items[id].where; if where.begins_with("tray") and where != "tray_out": return id in sim.tray()
	var t: MillItem = game.things[id]; return mate.reaches(t.to_global(t.center_of_mass), ARM + t.size)


func _perform(verb: String, args: Array) -> void:
	match verb:
		"lever": if _near(args[0]) or args[0] == "lance" and _near("sight"): sim.lever(args[0])
		"plug": if hands.end == [args[0], args[1]] and args[3] < MillMap.ports(args[2]) and mate.reaches(MillMap.port(args[2], args[3]).origin, SOCKET) and sim.plug(args[0], args[1], args[2], args[3]) == "": hands.end = []
		"unplug":
			var c: int = args[0]; var e: int = args[1]; if hands.item >= 0 or not hands.end.is_empty() or game.holding == [c, e] or not game.ropes.has(c) or not mate.reaches((game.ropes[c] as MillRope).plugs[e].global_position, ARM + 2.0): return
			sim.unplug(c, e); hands.end = [c, e]; (game.ropes[c] as MillRope).wake()
		"free": hands.end = []
		"cab": if args[0] < MillCabin.HELD.size() and mate.reaches(MillCabin.grip(args[0]) if args[0] < 2 else MillCabin.room() * MillCabin.LAMP_AT, ARM + MillCabin.WIDE): sim.cab(args[0])
		"fit": if _has(args[1]) and _near(args[0]) and sim.fit(args[0], args[1]) == "": _gives(args[1])
		"stow": if (_has(args[0]) or _free(args[0])) and sim.items[args[0]].where in ["world", "tray_out"] and sim.stow(args[0]) == "": _gives(args[0])
		"take", "haul":
			if game.things.has(args[0]) and sim.items[args[0]].where == "world": sim.items[args[0]].at = (game.things[args[0]] as MillItem).position
			if hands.item < 0 and hands.end.is_empty() and _free(args[0]) and (sim.take(args[0]) if verb == "take" else sim.haul(args[0])) == "": _takes(args[0])
		"dock": if hands.item == args[0] and args[2] < MillMap.ports(args[1]) and mate.reaches(MillMap.port(args[1], args[2]).origin, SOCKET) and sim.dock(args[0], args[1], args[2]) == "": _gives(args[0])
		"pour": if hands.item == args[1] and mate.reaches((game.view.sleds[args[0]] as Node3D).position, ARM + 1.0): sim.pour(args[0], args[1])
		"wear": if (_has(args[0]) or _free(args[0])) and sim.wear(args[0]) == "": _gives(args[0])
		"light": if _has(args[0]) or _free(args[0]): sim.light(args[0])
		"rearm": if (_has(args[0]) or _free(args[0])) and sim.rearm(args[0]): _gives(args[0])
		"become": if _near("printer"): sim.become(args[0])
		"make": if _near("printer"): sim.make(args[0])
		"cast": if _near(MillHeart.ID): sim.cast(args[0])
		"shed": if _near("printer"): var n := sim.shed(args[0], MillMap.place("printer", Vector3(0.9, 1.2, 2.9))); if n >= 0: game._embody(n)
		"uncoil":
			if not _has(args[0]) or args[2] >= MillMap.ports(args[1]) or not sim.in_port(args[1], args[2]).is_empty() or not mate.reaches(MillMap.port(args[1], args[2]).origin, SOCKET): return
			var c := sim.uncoil(args[0]); if c < 0: return
			_gives(args[0]); sim.plug(c, 0, args[1], args[2]); sim.cables[c].ends[1].at = _before(); hands.end = [c, 1]; game._string(c)
		"wind":
			if hands.end.is_empty(): return
			var n := sim.coil(hands.end[0]); if n < 0: return
			hands.end = []; sim.items[n].at = _before(); game._embody(n); if sim.stow(n) == "": game._stand(n)
			else: _takes(n)
		"drop": if hands.item == args[0]: _put_down(args[1] if mate.reaches(args[1].origin, ARM + (game.things[args[0]] as MillItem).size) else (game.things[args[0]] as MillItem).transform, args[2])
		"fix":
			if not sim.armed or not sim.items[args[0]].has("steel") or not _free(args[0]) or not mate.reaches(args[1].origin, ARM + (game.things[args[0]] as MillItem).size) or game.yard.fixed(args[0]): return
			if hands.item == args[0]: _put_down(args[1], Vector3.ZERO)
			(game.things[args[0]] as MillItem).transform = Transform3D(Basis(args[1].basis.get_rotation_quaternion()), args[1].origin); game.yard.weld(args[0], args[1], args[2])
		"rest": if _near("hauler", ARM + 1.0) and game.hauler.awake: game.hauler.resting = not game.hauler.resting
		"go": if _near("sight", ARM): game.set_out(args[0])
		"notice": sim.flags[args[0]] = true
		"reel_take": if mate.reaches(sim.reel.end if sim.reel.fast else MillReel.GRIP, ARM): sim.reel_take()
		"reel_fast": if mate.reaches(args[0], ARM) and game.rock.touches(args[0]): sim.reel_fast(args[0])
		"lie": if hands.item < 0 and hands.end.is_empty() and args[0] < MillSleep.STALLS.size() and mate.reaches(MillDream.sees(args[0]), ARM): sim.lie(args[0])
		"link": if hands.item < 0 and hands.end.is_empty() and args[0] < MillFire.HOOPS and mate.reaches(MillFire.grip(args[0]), ARM): sim.link(args[0])
		"sow": if hands.item == args[0]: sim.items[args[0]].at = mate.at + Vector3(0, 1, 0); sim.sow(args[0])
		"pick": if hands.item < 0 and hands.end.is_empty(): sim.pick()
		"tap": if hands.item < 0 and hands.end.is_empty() and args[0] < 2 and mate.reaches(MillAftRoom.grip(args[0]), ARM): sim.tap(args[0])
		"mast": if hands.item < 0 and hands.end.is_empty() and mate.reaches(MillParasol.AT + MillParasol.LEVER, ARM): sim.mast()
		"knock": if mate.reaches(args[0], ARM + 0.6): sim.knock(args[0])
		"wrist": sim.wrist()
		"lean": sim.lean()
		"unstrap": if hands.item < 0 and hands.end.is_empty() and mate.reaches(MillGate.AT + MillRing.HANDLE, ARM): sim.unstrap()
		"hook": if hands.item < 0 and hands.end.is_empty() and mate.reaches(MillGate.AT + MillGate.HOOK, ARM): sim.hook()
		"bolt": if hands.item < 0 and hands.end.is_empty() and mate.reaches(MillGate.AT + MillGate.BOLT, ARM): sim.bolt()
		"enter":
			var hoop: MillItem = game.things.get(sim.sleeve.ids[args[0]]) if args[0] < 2 and sim.sleeve.there() else null
			if hoop != null and hands.item != hoop.id and args[1].origin.distance_to(hoop.position) < 1.8 and mate.reaches(hoop.position, ARM + 1.0) and sim.enter(args[0], args[1], args[2]) == "": hands.end = []; if hands.item >= 0: _put_down((game.things[hands.item] as MillItem).transform, Vector3.ZERO)
		"lace": if hands.item < 0 and hands.end.is_empty(): sim.lace()
		"hook_on": if mate.reaches(MillPour.hook_at(sim.pot), ARM + 0.5): sim.hook_on()
		"hook_off": if mate.reaches(MillPour.hook_at(sim.pot), ARM + 0.5): sim.hook_off()
		"let_go_pot": if mate.reaches(MillPour.lever_at(), ARM): sim.let_go_pot()
		"winch": if args[0] <= 2 and (_near("winch") or mate.reaches(MillPour.call_at(), ARM)): sim.winch(args[0])
		"rise": sim.rise()
		"span_to": sim.span_to(args[0])
		"doze": sim.doze()
		"reel_free": sim.reel_free()
		"reel_in": if mate.reaches(MillReel.GRIP, ARM): sim.reel_in()
		"reel_mind": if mate.reaches(MillReel.GRIP, ARM): sim.reel_mind(args[0])


## A step before its eyes.
func _before() -> Vector3: var e := mate.eye(); return e.origin - e.basis.z * 0.7


func _takes(id: int) -> void:
	var t: MillItem = game.things[id]; hands.item = id; t.add_collision_exception_with(mate.body); t.prise(game)
	if game.carrying == id: return
	t.loose(); t.carried = true; t.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; t.freeze = true
func _gives(id: int) -> void:
	if hands.item == id: hands.item = -1; game.get_tree().create_timer(0.6).timeout.connect(_part_from.bind(id))
	if game.things.has(id) and game.carrying != id: var t: MillItem = game.things[id]; t.carried = false; t.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC


func _part_from(id: int) -> void:
	if hands.item == id or not game.things.has(id): return
	var t: MillItem = game.things[id]; t.remove_collision_exception_with(mate.body); if not t.carried: t.settle()


func _put_down(at: Transform3D, going: Vector3) -> void:
	var id: int = hands.item; hands.item = -1; if not game.things.has(id): return
	var t: MillItem = game.things[id]; _gives(id); if sim.items[id].where != "world" or game.carrying == id: return
	t.transform = Transform3D(Basis(at.basis.get_rotation_quaternion()), at.origin); t.loose(); t.linear_velocity = going.limit_length(THROWS); game.sleeves.set_down(t)


## It is gone: what it held lies where it stood, and so does what was on its back.
func _put_all_down() -> void:
	if sim.reel.by == 1: sim.reel.let_go(sim.reel.hand)
	sim.sleep.rise(1)
	hands.end = []; if hands.item >= 0: _put_down((game.things[hands.item] as MillItem).transform, Vector3.ZERO)
	sim.acting = 1; for n in sim.tray(): sim.items[n].where = "world"; var t: MillItem = game.things[n]; t.position = mate.at + Vector3(randf_range(-0.4, 0.4), 0.6, randf_range(-0.4, 0.4)); t.loose()
	sim.rest_saw(); sim.acting = 0; for c: int in game.ropes: game._seat(c)


## What it is at, a step of it: what it bears goes where it says, and its torch, its shoulder and its hands do what they do.
func _hands_of_mate(dt: float) -> void:
	sim.bodies[1].me = {"at": mate.at, "yaw": mate.yaw, "pitch": mate.pitch}
	if sim.reel.by == 1: sim.reel.hand = mate.waist()
	if hands.item >= 0:
		if not game.things.has(hands.item) or sim.items[hands.item].where != "world": _gives(hands.item)
		elif both(hands.item):
			var t: MillItem = game.things[hands.item]; var tow: Variant = mate.is_at("tow"); if t.freeze: t.loose(); t.carried = true
			if tow != null and mate.reaches(tow[1], ARM): MillGame.tow(t, (tow[0] as Vector3).limit_length(t.size + 1.0), tow[1])
		else:
			var t: MillItem = game.things[hands.item]; if not t.freeze: _takes(hands.item)
			var hold: Variant = mate.said.get("hold"); if hold != null and hold[0] == hands.item and mate.reaches(hold[1].origin, ARM + t.size): t.transform = Transform3D(Basis(t.quaternion.normalized().slerp(hold[1].basis.get_rotation_quaternion(), 0.5)), t.position.lerp(hold[1].origin, 0.5))
	if not hands.end.is_empty() and game.ropes.has(hands.end[0]): var end: Variant = mate.said.get("end"); if end != null and end[0] == hands.end[0] and end[1] == hands.end[1] and mate.reaches(end[2].origin, ARM): (game.ropes[end[0]] as MillRope).hold(end[1], mate.end_at(end[2]))
	sim.acting = 1; var cut: Variant = mate.is_at("cut"); if cut != null and sim.armed and hands.item < 0 and hands.end.is_empty() and mate.reaches(cut[2], ARM): _cut(cut, dt)
	else: sim.rest_saw()
	var shape := sim.shape; sim.acting = 0
	var shove: Variant = mate.is_at("push"); if shove != null: _shove(shove, dt)
	var grip: Variant = mate.is_at("grip"); if grip != null and mate.reaches(game.view.windows.bar_at(grip[0]), ARM) and game.grasp != grip[0]:
		var from := sim.events.size(); sim.slide(grip[0], grip[1] - sim.valves[grip[0]]); for k in range(from, sim.events.size()): sim.events[k].foreseen = true
	var wheel: Variant = mate.is_at("wheel"); if wheel != null and mate.reaches(MillLock.grip(wheel), ARM): sim.acting = 1; sim.lock.turn(sim, wheel, dt); sim.acting = 0
	var lay: Variant = mate.is_at("lay"); if lay != null and not game.sighting and _near("sight", ARM) and sim.live("lance") and not sim.belt.going(): sim.intake.turn(lay - sim.intake.laid)
	var on: Variant = mate.is_at("sled"); if on != null and mate.reaches(game.run.root.position, MillRun.HOLDS + 1.5): var much: float = MillRun.PUSHES[shape]; sim.sleds.shove(sim, MillSleds.RUNS, clampf(on[1], -much, much), game.run.weighs(), dt)


func _cut(cut: Array, dt: float) -> void:
	match cut[0]:
		"steel": if game.things.get(cut[1]) is MillLength: game.yard.cut(game.things[cut[1]], cut[2], dt)
		"thing":
			if not game.things.has(cut[1]) or sim.uncuttable(cut[1]) != "" or not _free(cut[1]): return
			var t: MillItem = game.things[cut[1]]; if t.freeze and not t.carried and sim.items[cut[1]].where == "world" and not game.hauler.has(cut[1]): t.loose()
			sim.apart(cut[1], dt)
		"piece":
			var w: Array = MillMap.WRECKS.keys(); if cut[1] < 0 or cut[1] >= w.size() or cut[3] >= MillMap.CAR.size(): return
			if sim.cut(w[cut[1]], cut[3], dt): game._part(w[cut[1]], cut[3])
		"jaw": if cut[1] >= 0 and cut[1] < MillPot.JAWS and mate.reaches(MillTurn.STILL + MillPour._jaw_at(cut[1]), ARM + 1.5): sim.pot.saw(sim, cut[1], dt)
		"hoar": if cut[1] in MillKettle.WAYS and mate.reaches(MillKettle.AT + (MillKettle.FACES[cut[1]][1] as Vector3), ARM + 1.5): sim.kettle.chip(cut[1], dt)
		"floe": if cut[1] >= 0 and cut[1] < sim.kettle.floe.full.size() and mate.reaches(MillKettle.AT + MillFloe.middle(cut[1]), ARM + 1.0): game.kettle.long_way.hew(cut[1], (mate.at - MillKettle.AT - MillFloe.middle(cut[1])).normalized(), dt)
		"skin": sim.parasol.slit(sim, cut[2], dt)
		"leaf": if mate.reaches(game.yards.homes.door_at(), ARM + 1.5): sim.home.saw(sim, dt)
		"bent": if cut[1] >= 0 and cut[1] < MillPot.BENT.size() and mate.reaches(MillTurn.STILL + Vector3(3.0, MillPot.BENT[cut[1]], 0), ARM + 2.0): sim.pot.shear(sim, cut[1], dt)


func _shove(shove: Array, dt: float) -> void:
	var r: MillItem = game.things.get(shove[0]); if r == null or r.freeze or r.carried or not mate.reaches(r.position, ARM + r.size): return
	var way: Vector3 = shove[1]; way.y = 0.0; way = way.normalized(); var want := clampf(shove[2], 0.0, 5.6)
	MillItem.shove(r, way, want * clampf(1.0 - r.mass / 90.0, 0.0, 0.85), dt, want > MillGame.HURRIES or game.floats.at_loose(r.position))


# --- the other side ----------------------------------------------------------------------------------------------

func ask(verb: String, args: Array) -> void: _asked += 1; link.send({"k": "ask", "n": _asked, "verb": verb, "args": args})
## Taken into these hands, or let go of again: from then on its way is the ship's to say, once the ship has heard.
func took(code: int) -> void: _mine[code] = -1
func let(code: int) -> void: _mine[code] = _asked
func _is_mine(code: int) -> bool: return _mine.has(code)


func _heard_moves(m: Dictionary) -> void: for code: int in m: _to[code] = m[code]


## The ship has answered: take up what it says as a whole, and hear what happened.
func _take_up() -> void:
	var last: Dictionary = _due.back(); var all: Array = []; for m in _due: all.append_array(MillWire.sounds_in(m.get("sounds")))
	var kept := {"frost": sim.frost.duplicate(), "hung": sim.intake.hung, "saw": sim._saw, "valve": sim.valves[game.grasp] if game.grasp >= 0 else 0.0, "laid": sim.intake.laid, "is": [sim.intake.resting, sim.intake._missed], "along": sim.sleds.along, "speed": sim.sleds.speed, "spin": sim.spin, "open": sim.open, "port": sim.port, "raised": sim.raised, "wound": sim.lock.wound, "hatch": sim.tender.hatch}
	_kept.rocks = sim._cut_rocks(); _kept.time = last.time if MillWire.num(last.get("time")) else sim.time; if not sim.restore(_kept): game.go_home("What the ship says makes no sense."); return
	if _kept.has("reel"): sim.reel.restore(_kept.reel, true)
	if _kept.has("sleep"): sim.sleep.restore(_kept.sleep, true)
	sim.frost = kept.frost; sim.intake.hung = kept.hung; sim._saw = kept.saw if sim.items.has(kept.saw[0]) else [-1, 0, 0.0, 0.0]; sim.intake.laid = kept.laid; sim.intake.resting = kept.is[0]; sim.intake._missed = kept.is[1]; sim.sleds.along = kept.along; sim.sleds.speed = kept.speed; sim.spin = kept.spin; sim.open = maxf(sim.open, kept.open); sim.port = maxf(sim.port, kept.port); sim.raised = kept.raised; sim.lock.wound = kept.wound; sim.tender.hatch = maxf(sim.tender.hatch, kept.hatch)
	if game.grasp >= 0: sim.valves[game.grasp] = kept.valve
	for f: String in _noticed.keys():
		if sim.flags.has(f): _noticed.erase(f)
		else: sim.flags[f] = true
	for m in _due: sim.events.append_array(MillWire.news(m.get("events"), sim))
	for s: Array in all: game.air.at(s[0], s[1], s[2], s[3], s[4])
	theirs = last.hands; _due.clear(); _late = 0.0
	for code: int in _mine.keys(): if _mine[code] >= 0 and _mine[code] <= int(last.seen): _mine.erase(code)


## What only somebody's own eyes can tell: the ship is told of it.
func _look_out() -> void:
	for f in MillWire.NOTICED: if sim.flags.has(f) and not _noticed.has(f) and not f in _kept.get("flags", []): _noticed[f] = true; ask("notice", [f])


func _follow(dt: float) -> void:
	var k := 1.0 - exp(-dt * 16.0)
	for code: int in _to:
		if _is_mine(code) and not both(code): continue
		var to: Transform3D = _to[code]
		if code < 0: var c := (-1 - code) / 2; var e := (-1 - code) % 2; if game.ropes.has(c) and sim.cables[c].ends[e].machine == "" and not taken_end(c, e): (game.ropes[c] as MillRope).hold(e, to); continue
		var t: MillItem = game.things.get(code); if t == null or not t.visible or not (t.position != to.origin or not t.basis.is_equal_approx(to.basis)): continue
		var far := t.position.distance_to(to.origin); t.transform = to if far > 3.0 or far < 0.001 else Transform3D(Basis(t.quaternion.normalized().slerp(to.basis.get_rotation_quaternion(), k)), t.position.lerp(to.origin, k)); if far > 3.0: t.reset_physics_interpolation()
	var end: Variant = mate.said.get("end"); if end != null and game.ropes.has(end[0]) and game.holding != [end[0], end[1]]: (game.ropes[end[0]] as MillRope).hold(end[1], mate.end_at(end[2]))
	game.hauler.shade(game.things, mate.at if mate.at.distance_to(game.hauler.position) < game.body.position.distance_to(game.hauler.position) else game.body.position, dt); game.run.root.transform = MillSleds.on_run(sim.sleds.along)


func _take_pulse(m: Dictionary) -> void:
	var f: Variant = m.get("f"); if not f is PackedFloat32Array or f.size() != 12 or not Array(f).all(func(v: float) -> bool: return is_finite(v)): return
	sim.spin = clampf(f[0], -1.0, 1.0); sim.open = clampf(f[1], 0.0, 1.0); sim.port = clampf(f[2], 0.0, 1.0); sim.raised = clampf(f[3], 0.0, MillSim.WINDS); sim.lock.wound = clampf(f[10], -1.0, 1.0); sim.tender.hatch = clampf(f[11], 0.0, 1.0); sim.sleds.along = clampf(f[4], MillSleds.HALF, MillSleds.LENGTH - MillSleds.HALF); sim.sleds.speed = clampf(f[5], -MillSleds.FASTEST, MillSleds.FASTEST); for k in 2: sim.frost[k] = clampf(f[6 + k], 0.0, 10.0)
	var s: Variant = m.get("is"); if s is Array and s.size() == 5 and s.all(func(v: Variant) -> bool: return v is bool): sim.intake.resting = s[0]; sim.intake._missed = s[1]; sim.jammed = s[2]; theirs_sight = s[3]; sim.story.seen = s[4]
	if not game.sighting: sim.intake.laid = Vector2(clampf(f[8], -MillIntake.SIDE, MillIntake.SIDE), clampf(f[9], MillIntake.DOWN, MillIntake.UP))
	var bays: Variant = m.get("bays"); if bays is Array and bays.size() == game.view.bays.size(): for k: int in bays.size(): game.view.bays[k].shadow(bays[k], game.things)
	game.hauler.shadow(m.get("hauler")); game.vigil.shadow(m.get("vigil")); game.dread.shadow(m.get("dread"))
	if MillWire.num(m.get("shut")): game.dream.shut = clampf(m.shut, 0.0, 1.0)
	if m.get("out") is Dictionary: game.view.out.clear(); for k: Variant in m.out: if MillWire.whole(k, 0, MillHall.BAYS - 1) and MillWire.num(m.out[k]): game.view.out[k] = clampf(m.out[k], 0.0, 60.0)


## Is the other one looking through the lance?
var theirs_sight := false
func sight_taken() -> bool: return mate.here and (mate.said.has("lay") if host else theirs_sight)


# --- both --------------------------------------------------------------------------------------------------------

func _pose() -> Dictionary:
	var m := MillWire.pose_of(game.body.position, game.yaw, game.pitch, game.climb.frame if game.climbing() else Basis.IDENTITY, game.lamp.visible)
	if game.carrying >= 0 and game.things.has(game.carrying): m.hold = [game.carrying, (game.things[game.carrying] as MillItem).transform.orthonormalized()]
	if game._tow != null: m.tow = [game._tow, game.tows_to()]
	if not game.holding.is_empty(): m.end = [game.holding[0], game.holding[1], game.hand()]
	if not game.cuts.is_empty(): m.cut = game.cuts
	if host: return m
	if not push.is_empty(): m.push = push; push = []
	if game.grasp >= 0: m.grip = [game.grasp, sim.valves[game.grasp]]
	if game.winding >= 0: m.wheel = game.winding
	if game.sighting: m.lay = sim.intake.laid
	if not sled.is_empty(): m.sled = sled
	return m


func _look() -> void:
	for id: int in sim.items: if sim.items[id].where != "gone": _where[id] = sim.items[id].where; if sim.items[id].has("steel"): _pins[id] = (sim.items[id].steel.pins as Array).size()


## Is it anywhere that it needs a body?
func _there(id: int) -> bool: return sim.items[id].where != "gone" and MillPick.rock_of(sim.items[id].where) < 0


## See that everything there is has a body and stands where the rules keep it, whoever put it there.
func _match() -> void:
	for id: int in game.things.keys(): if not sim.items.has(id) or not _there(id): game.lost(id); game._forget(id); _where.erase(id); _pins.erase(id); _to.erase(id); _mine.erase(id)
	for id: int in sim.items:
		var i: Dictionary = sim.items[id]; if not _there(id): continue
		if not game.things.has(id): game._embody(id); _where[id] = i.where; if i.has("steel"): _pins[id] = (i.steel.pins as Array).size()
		var t: MillItem = game.things[id]
		if t is MillLength and not host: t.steel = i.steel; if _pins.get(id, 0) != (i.steel.pins as Array).size(): _pins[id] = (i.steel.pins as Array).size(); game._forget(id); game._embody(id); t = game.things[id]
		if _where.get(id, "") != i.where:
			_where[id] = i.where; if i.where != "world": game._stand(id)
			elif t.freeze and not t.carried: t.loose()
		if not host and i.where == "world" and not t.freeze and not _is_mine(id): t.freeze = true
	for c: int in game.ropes.keys(): if not sim.cables.has(c): (game.ropes[c] as Node).queue_free(); game.ropes.erase(c); for e in 2: _to.erase(MillWire.end_code(c, e)); _mine.erase(MillWire.end_code(c, e))
	for c: int in sim.cables:
		if not game.ropes.has(c): game._string(c)
		else: game._seat(c)
	if not host: _match_own()


func _match_own() -> void:
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): if not sim.attached(w, k) and game.view.cars[w][k] != null: var at := game.view.cut_away(w, k); game.air.at("strike", at.origin, 0.9, 0.8, 16.0); game.air.at("clank%d" % randi_range(1, 3), at.origin, 0.6, 0.7, 20.0)
	if sim.belt.bound != _bound: _bound = sim.belt.bound; if sim.belt.going(): game.rock.follow_to(_bound)
	if game.shaping() <= 0.0 and game.climbing() != (sim.shape == "climber"): game._be(sim.shape)
	if sim.armed != _armed or sim.worn != _dressed: _armed = sim.armed; _dressed = sim.worn.duplicate(); game.arms.lose(not sim.armed); game._dress()
	# Whose hands hold what is the ship's to say too, once it has heard all that was asked.
	if theirs.is_empty(): return
	var item: Variant = theirs.get("item"); var end: Variant = theirs.get("end"); theirs = {}; if not item is int or not end is Array: return
	# And what is taken out of them so is no longer this one's to place, or it would lie elsewhere here than there for good.
	if game.carrying >= 0 and game.carrying != item: _mine.erase(game.carrying); game.open_hand()
	if not game.holding.is_empty() and game.holding != end: _mine.erase(MillWire.end_code(game.holding[0], game.holding[1])); game.open_hand()
	if item >= 0 and game.carrying < 0 and game.things.has(item): game.in_hand(item); game.latch()
	if end.size() == 2 and game.holding.is_empty() and end[0] is int and game.ropes.has(end[0]) and MillWire.whole(end[1], 0, 1): game.end_in_hand(end[0], end[1]); game.latch()
