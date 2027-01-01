class_name MillDread
extends Node3D
## Something else is aboard. It keeps away from light and from noise, and comes back. It is after parts,
## not after you, and it never does two things at once. How long it has been dark, how long since the last
## time and how alone you are decide what it does next; none of that is ever shown.

const NEST := Vector3(14.7, 0.0, 69.6)
## Seconds between one act and the next, at the least and the most.
const REST := Vector2(260, 560)
## It breathes, so it only ever comes for those who are in the works: not out on the hull, and not where else the ship has gone.
const GOES := AABB(Vector3(-22, -3, -6), Vector3(43, 30, 104))
## What it took was part of a droid, and that calls for its body from wherever it lies: by what sound, and how often in seconds. Who has lost it can go by ear.
const CALLS := "ping"
const EVERY := 5.0
## How long the hall must have been dark before it dares.
const DARES := 80.0
const FLEES := 1.7
## Once it has a cutter it has what it came for, and somebody who has made another is to have the use of that: seconds before it thinks of one again.
const SATED := 1500.0
var _sated := -1.0
## How far off it lets itself be seen.
const NEAR := Vector2(10, 24)

var game: MillGame
var sim: MillSim
var model := StalkerModel.new()
var body := CharacterBody3D.new()
var legs := MillClimb.new()
var act := ""
var wait := 150.0
## Banks of lamps put out for a while: number to seconds left.
var dark_for := 0.0
var _since := 0.0
var _seen := 0.0
var _yaw := 0.0
var _runs := false
var _steps: Array = []
var _held: MillItem
var _done := {}
var _pads := 0.0
var _still_at := Transform3D.IDENTITY
## Whom it is after just now: which of the bodies aboard.
var _on := 0
## Standing over somebody asleep. It does not go until their eyes shut, or they get up.
var over := false


func setup(g: MillGame) -> void:
	game = g; sim = g.sim; body.collision_layer = 0; body.collision_mask = 1 | MillClimb.CLING; add_child(body); legs.plain = true; legs.setup(body); add_child(legs); add_child(model); model.build(); model.low = true; model.visible = false


## Somebody has knocked on the ship. In the dark, once in a while, something gives it back: as many as there were, from somewhere else.
const GIVES_BACK := 240.0
## Who knocks this near the welded door is not heard by what lives in the hall.
const AT_DOOR := 4.0
const GAP := 0.42
var _raps := 0
var _rapped := 0.0
var _back := 0
var _quiet := 0.0
var _where := Vector3.ZERO
func knocked(at: Vector3) -> void:
	if at.distance_to(MillForty.DOOR) < AT_DOOR: game.forty.rapped(); return
	if _back == 0: _raps = mini(_raps + 1, 9); _rapped = 0.0; _where = at


func _gives_back(dt: float) -> void:
	_quiet = maxf(0.0, _quiet - dt); if _raps == 0 and _back == 0: return
	_rapped += dt
	if _back > 0:
		if _rapped < GAP: return
		_rapped = 0.0; _back -= 1; game.air.at("knock", _where, 0.75, 0.46, 40.0); return
	if _rapped < 2.6: return
	var many := _raps; _raps = 0; if dark_for < 20.0 or _quiet > 0.0 or act != "" or _done.has("back") and randf() < 0.5: return
	var side := -signf(_where.x) if absf(_where.x) > 1.0 else 1.0; _where = Vector3(side * 15.0, 13.0, clampf(_where.z + (22.0 if _where.z < 50.0 else -22.0), 6.0, 92.0)); _back = many; _rapped = 0.0; _quiet = GIVES_BACK; _done.back = true; wait = minf(wait, 45.0)


func step(dt: float) -> void:
	# Nothing at all until the hall has once been lit: first the ship is empty, and only then is it not.
	if not sim.flags.has("hall"): return
	# Nor until there is something to go along (mill/mill_footing.gd).
	if not game.footing.done: return
	dark_for = 0.0 if sim.working("hall") else dark_for + dt; _gives_back(dt); _calls(dt)
	var near := game.folk().filter(func(f: Dictionary) -> bool: return GOES.has_point(f.at)); if act == "" and (near.is_empty() or sim.sleep.asleep): return
	if act == "": _brood()
	if act == "": _on = near[0].k if near.size() < 2 or fmod(wait, 40.0) < 20.0 else near[1].k; _choose(dt); return
	_since += dt; if over: model.look_at_point(_prey().eye.origin); model.still(true); model.move(_still_at, dt, _ground); return
	match act:
		"steps": _overhead()
		"glimpse":
			if _catch != null: _over_catch(dt)
			else: _watch(dt)
		"gone": _flee(dt)


var _silent := 0.0
func _calls(dt: float) -> void:
	if game.folk().all(func(f: Dictionary) -> bool: return sim.bodies[f.k].armed): _silent = 0.0; return
	_silent += dt; if _silent < EVERY: return
	_silent = 0.0
	for id: int in game.things: if sim.items[id].kind == "PartArm" and sim.items[id].where == "world": game.air.at(CALLS, (game.things[id] as Node3D).position, 0.5, 1.5, 18.0); return


## Whoever comes for what it took finds it at it: down by the thing, with its back to everything, until there is a light on it. Once for each theft.
const BROODS := Vector2(13, 30)
const WORRIES := 3.4
const BOLTS := 4.6
## Set by a theft, and kept with the game, until it has been found there.
const UNMET := "unmet"
var _catch: MillItem
var _worried := 0.0
func _brood() -> void:
	if not sim.flags.has(UNMET): return
	for f in game.folk():
		if sim.bodies[f.k].armed: continue
		for id: int in game.things:
			var t: MillItem = game.things[id]; if t.kind != "PartArm" or sim.items[id].where != "world" or t.carried or not GOES.has_point(t.position): continue
			var far := t.position.distance_to(f.at); if far < BROODS.x or far > BROODS.y or sees(t.position + Vector3(0, 0.5, 0)) or game.nearest(t.position).distance_to(t.position) < BROODS.x: continue
			_on = f.k
			for k in 8:
				var beside := t.position + Vector3(0, 1.0, 0) + Vector3(0.75, 0, 0).rotated(Vector3.UP, k * TAU / 8.0); var h := _line(beside, beside - Vector3(0, 2.0, 0))
				if h.is_empty() or (h.normal as Vector3).y < 0.9 or absf((h.position as Vector3).y - t.position.y) > 0.5 or not _line(t.position + Vector3(0, 0.5, 0), (h.position as Vector3) + Vector3(0, 0.5, 0)).is_empty(): continue
				if not appear(h.position, h.normal): continue
				sim.flags.erase(UNMET); _catch = t; act = "glimpse"; _since = 0.0; _seen = 0.0; _runs = false; _worried = 0.0; return
func _over_catch(dt: float) -> void:
	var eye: Transform3D = _prey().eye; var gone := not is_instance_valid(_catch) or _catch.carried; var to := model.global_position - eye.origin; var far := to.length(); var lit: bool = _prey().lamp and to.normalized().dot(-eye.basis.z) > 0.93 and far < 14.0 and sees(model.global_position)
	if lit: _seen += dt
	# It hears whoever is near, and looks round before it goes.
	model.look_at_point(eye.origin if _seen > 0.25 or far < 8.0 else _catch.position if not gone else eye.origin); model.still(_seen > 0.0); model.move(_still_at, dt, _ground); _worried -= dt
	if _worried <= 0.0 and _seen == 0.0: _worried = WORRIES * randf_range(0.6, 1.3); game.air.at("grit%d" % randi_range(1, 3), body.position, 0.5, 0.7, 16.0)
	if gone or _seen > 1.1 or far < BOLTS or far > BROODS.y * 1.6 or sim.bodies[_on].armed: _catch = null; _go(_seen > 0.0 or far < BOLTS)


## Whoever it is after: where they are and what they see. Whoever plays here, if the other has gone.
func _prey() -> Dictionary:
	var all := game.folk(); for f in all: if f.k == _on: return f
	return all[0]
## Is there nothing in their hands, and nothing they are choosing?
func _idle() -> bool:
	if _on == sim.acting: return game.carrying < 0 and game.holding.is_empty() and game.hud.list.is_empty()
	return game.net != null and game.net.hands.item < 0 and (game.net.hands.end as Array).is_empty()


func tell() -> Dictionary: return {"act": act if act in ["glimpse", "gone"] and model.visible else "", "at": _still_at if act == "glimpse" else _front(), "look": model._look if model._look != null else Vector3.INF}


## Show it where it is said to be.
func shadow(d: Variant) -> void:
	if not d is Dictionary or not d.get("act") in ["", "glimpse", "gone"] or not d.get("look") is Vector3 or not MillWire.stands(d.get("at")): return
	if not game.footing.done: return
	if act in ["glimpse", "gone"] and d.act == "" or model.visible and d.act == "": model.visible = false
	elif d.act != "" and not model.visible: _still_at = d.at; model.visible = true; model.move(_still_at, 0.016, _ground)
	act = d.act; _shown = d.at; model.still(act == "glimpse"); model.look_at_point(d.look)


var _shown := Transform3D.IDENTITY


func _choose(dt: float) -> void:
	# Its patience runs out sooner in the dark.
	if _sated < 0.0: _sated = SATED * 0.4 if sim.flags.has("robbed") else 0.0
	wait -= dt * (1.0 if dark_for == 0.0 else 2.5); _sated = maxf(0.0, _sated - dt)
	if _sated == 0.0 and dark_for > DARES and sim.bodies[_on].armed and wait < REST.y * 0.6 and _idle() and not game.lamps.reach(_prey().eye.origin): steal(); return
	if wait > 0.0: return
	var can: Array[String] = ["steps", "steps", "glimpse", "take", "lamp"]
	if not _done.has("steps"): can = ["steps"]
	elif not _done.has("lamp") and not sim.flags.has("hauler") and sim.working("hall"): can = ["lamp"]
	begin(can.pick_random())


## Do one thing. True if it could.
func begin(what: String) -> bool:
	var ok := false
	match what:
		"steps": ok = _plan_steps()
		"glimpse": ok = _show_itself()
		"take": ok = _take_something()
		"lamp": ok = _put_out_lamp()
	wait = randf_range(REST.x, REST.y) if ok else 20.0
	if ok: _done[what] = true
	return ok


## Come to look at somebody who sleeps, and be found at it. True if it could.
func watch_over(at: Vector3) -> bool:
	_on = sim.acting; var h := _line(at + Vector3(0, 1.0, 0), at - Vector3(0, 0.5, 0)); if act != "" or h.is_empty() or not appear(h.position, h.normal): return false
	act = "glimpse"; _since = 0.0; _seen = 0.0; _runs = false; over = true; return true


func _rest() -> void: act = ""; _catch = null; _since = 0.0; model.visible = false; model.hold(null); _held = null


# --- heard -------------------------------------------------------------------------------------------------

## Feet that are not yours, along the walkway over your head, going the other way.
func _plan_steps() -> bool:
	var me: Vector3 = _prey().at; if me.y > 5.0: return false
	_steps.clear(); var side := -1.0 if me.x < 0.0 else 1.0; var z := me.z - 9.0; var t := 0.0
	for k in 11: _steps.append([t, Vector3(side * 17.6, 8.0, z + k * 1.6), 0.10 + 0.012 * k]); t += randf_range(0.16, 0.24) if k != 6 else 1.7
	act = "steps"; _since = 0.0; return true


func _overhead() -> void:
	while not _steps.is_empty() and _steps[0][0] <= _since: var s: Array = _steps.pop_front(); game.air.at("tread%d" % randi_range(1, 4), s[1], s[2] * 2.0, 1.55, 10.0)
	if _steps.is_empty(): _rest()


## A bank of lamps at the far end goes out, and a while later comes back by itself.
func _put_out_lamp() -> bool:
	if not sim.working("hall"): return false
	var far := 11 if _prey().at.z < 52.0 else 0; game.view.out[far] = 48.0; game.view.out[absi(far - 1)] = 47.0; game.air.at("breaker", Vector3(9, 20, (far + 0.5) * 8.0), 0.8, 0.8, 40.0); return true


## Something you left lying is not where you left it.
func _take_something() -> bool:
	var best := -1; var score := 0.0
	for id: int in game.things:
		var t: MillItem = game.things[id]; if t.freeze or t.carried or t is MillLength or t.mass > 30.0 or sim.items[id].where != "world" or game.hauler.has(id) or t.position.z > 94.0: continue
		var d := t.position.distance_to(game.nearest(t.position)); if d < 16.0 or t.position.distance_to(NEST) < 6.0 or sees(t.position) or game.lamps.reach(t.to_global(t.center_of_mass)): continue
		var s := randf() + (2.0 if sim.items[id].kind in ["Canister", "CableCoil", "PartFuse", "PartRelay"] else 0.0); if s > score: score = s; best = id
	if best < 0 or sees(NEST) or game.nearest(NEST).distance_to(NEST) < 14.0: return false
	leave_at_nest(game.things[best]); return true


func leave_at_nest(t: MillItem) -> void: t.loose(); t.position = NEST + Vector3(randf_range(-0.8, 0.8), 0.5 + randf() * 0.4, randf_range(-0.8, 0.8)); t.linear_velocity = Vector3.ZERO; t.reset_physics_interpolation()


# --- seen ---------------------------------------------------------------------------------------------------

func _line(from: Vector3, to: Vector3) -> Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1 | MillClimb.CLING))
## Can anybody see that place? Whoever plays elsewhere is taken to see as widely as this window does, and a little more.
func sees(p: Vector3) -> bool:
	for f in game.folk():
		var eye: Transform3D = f.eye; if not (game.camera.is_position_in_frustum(p) if f.k == sim.acting else (p - eye.origin).normalized().dot(-eye.basis.z) > 0.55): continue
		var h := _line(eye.origin, p); if h.is_empty() or (h.position as Vector3).distance_to(p) < 0.7: return true
	return false


## It is on something, a good way off, at the edge of what you are looking at, and it is looking at you.
func _show_itself() -> bool:
	var from: Transform3D = _prey().eye; var eye := from.origin; var best := {}; var most := 0.0
	for go in 90:
		var way := (from.basis * Basis(Vector3.UP, randf_range(0.25, 0.62) * [-1.0, 1.0].pick_random()) * Basis(Vector3.RIGHT, randf_range(-0.08, 0.42))) * Vector3.FORWARD; var h := _line(eye, eye + way * NEAR.y)
		if h.is_empty() or eye.distance_to(h.position) < NEAR.x or (h.position as Vector3).z > 94.0 or not open_to_view(h.position, h.normal) or game.lamps.reach(h.position + h.normal * 0.3): continue
		# Near rather than far, and off the floor rather than on it.
		var worth := 1.0 / eye.distance_to(h.position) * (1.6 if (h.normal as Vector3).y < 0.5 else 1.0); if worth > most: most = worth; best = h
	if best.is_empty() or not appear(best.position, best.normal): return false
	act = "glimpse"; _since = 0.0; _seen = 0.0; _runs = false; return true


## Room for the whole length of it on a surface, and nothing between it and the eye.
func open_to_view(at: Vector3, up: Vector3) -> bool:
	var eye: Vector3 = _prey().eye.origin; var middle := at + up * StalkerModel.RIDE; var along := up.cross(eye - middle).normalized()
	for s: float in [-0.8, 0.0, 0.8]:
		var p := middle + along * s; if not _line(eye, p).is_empty() or _line(p, p - up * 0.75).is_empty(): return false
	return true


## Put it on a surface, side on to whoever is looking.
func appear(at: Vector3, up: Vector3) -> bool:
	if up.y < -0.98: return false
	var eye: Vector3 = _prey().eye.origin
	body.position = at; legs.be(true); legs.frame = MillClimb.turn_between(Vector3.UP, up); legs.grips = true; var to := legs.frame.inverse() * (eye - at); _yaw = atan2(-to.x, -to.z) + PI * 0.45 * [-1.0, 1.0].pick_random(); model.visible = true; _still_at = _front(); model.still(false); model.move(_still_at, 0.016, _ground); model.look_at_point(eye); return true


func _front() -> Transform3D: var f := legs.frame * Basis(Vector3.UP, _yaw); return Transform3D(f, body.position + f.y * StalkerModel.RIDE)
func _ground(from: Vector3, way: Vector3) -> Variant: var h := _line(from, from + way); return h.get("position")


func _watch(dt: float) -> void:
	var eye: Transform3D = _prey().eye; model.look_at_point(eye.origin); model.still(true); model.move(_still_at, dt, _ground); var to := model.global_position - eye.origin; var looked := to.normalized().dot(-eye.basis.z) > 0.965 and sees(model.global_position)
	if looked: _seen += dt
	# Looked at, come near to or simply bored, it goes.
	if _seen > 0.9 or to.length() < 9.0 or _since > 16.0: _go(_seen > 0.0)


func _go(noisy: bool) -> void:
	act = "gone"; _since = 0.0; model.still(false); _runs = true; _asks = 0.0; _out = Vector3.ZERO
	if legs.frame.y.y > 0.8: _out = _way_out(); var local := legs.frame.inverse() * _out; var want := atan2(-local.x, -local.z); _yaw += clampf(wrapf(want - _yaw, -PI, PI), -1.2, 1.2)
	if noisy: game.air.at("tread%d" % randi_range(1, 4), body.position, 0.7, 1.4, 20.0); sim.flags.glimpsed = true


## It knows the ship better than anybody: along the floor by the way that is clear furthest, away from you if it can and out of your sight soonest.
const LOOKS_AHEAD := 11.0
const BROAD := 0.45
var _out := Vector3.ZERO
var _asks := 0.0
func _way_out() -> Vector3:
	var at := body.position; var eye: Vector3 = (_prey().eye as Transform3D).origin; var off := ((at - eye) * Vector3(1, 0, 1)).normalized(); var best := off; var most := -INF
	for k in 24:
		var d := Vector3.FORWARD.rotated(Vector3.UP, k * TAU / 24.0); var side := d.cross(Vector3.UP) * BROAD; var far := LOOKS_AHEAD
		for s: float in [-1.0, 0.0, 1.0]:
			for high: float in [0.30, 0.75]: var p := at + side * s + Vector3(0, high, 0); var h := _line(p, p + d * far); if not h.is_empty(): far = p.distance_to(h.position)
		var end := at + d * maxf(0.0, far - 0.8) + Vector3(0, 0.4, 0); var good := minf(far, 9.0) + d.dot(off) * 3.0 + (d.dot(_out) * 2.5 if _out != Vector3.ZERO else 0.0) + (0.0 if _line(eye, end).is_empty() else 4.0)
		if good > most: most = good; best = d
	return best


## Once out of sight it is not there. On a wall it goes on as it went.
func _flee(dt: float) -> void:
	var was := body.position
	if legs.frame.y.y > 0.8:
		_asks -= dt; if _asks <= 0.0 or _out == Vector3.ZERO: _asks = 0.15; _out = _way_out()
		var local := legs.frame.inverse() * _out; var want := atan2(-local.x, -local.z); _yaw += clampf(wrapf(want - _yaw, -PI, PI), -dt * 4.0, dt * 4.0)
	_yaw = legs.step(Vector2(0, -1), true, false, _yaw, FLEES, dt, _held.get_rid() if _held != null and is_instance_valid(_held) else RID()); model.look_at_point(null); _pads += body.position.distance_to(was)
	if _held != null and legs.frame.y.y > 0.8: game.trail.runs(body.position)
	if _pads > 0.9: _pads = 0.0; game.air.at("tread%d" % randi_range(1, 4), body.position, 0.35, 1.6, 12.0)
	if (_since > 1.2 and not sees(body.position + legs.frame.y * 0.3)) or _since > 7.0 or body.position.y < -2.0: _gone_to_ground()


func _gone_to_ground() -> void:
	if _held != null and is_instance_valid(_held): model.hold(null); leave_at_nest(_held); game.trail.home(body.position, NEST)
	_rest()


## Drawn between the steps of the physics.
func show_as(dt: float) -> void:
	if game.follows():
		if model.visible: _still_at = _still_at.interpolate_with(_shown, 1.0 - exp(-dt * 12.0)) if _still_at.origin.distance_to(_shown.origin) < 2.0 else _shown; model.move(_still_at, dt, _ground)
	elif act == "gone": model.move(_front(), dt, _ground)


# --- felt ----------------------------------------------------------------------------------------------------

## In the dark, after long enough: your lamp fails, something has hold of you, and your cutter is gone with it.
func steal() -> void:
	wait = randf_range(REST.x, REST.y); _sated = SATED; act = "steal"
	# Whoever plays elsewhere feels it there, and it is only taken from them here.
	if _on != sim.acting: game.net.link.send({"k": "grab"}); create_tween().tween_callback(_with_it).set_delay(3.2)
	else: _felt(true)


## Told that it is these hands it has come for.
func grabbed() -> void: if sim.armed: _felt(false)


func _felt(takes: bool) -> void:
	var lamp := game.lamp.visible; var air := game.air; var t := create_tween()
	air.at("grit%d" % randi_range(1, 3), game.camera.position + game.camera.basis.z * 2.2, 0.5, 0.8, 8.0); t.tween_interval(1.5)
	for k in 5: t.tween_callback(func() -> void: game.lamp.visible = lamp and k % 2 == 1); t.tween_interval(0.07 + 0.05 * k)
	t.tween_callback(func() -> void: game.lamp.visible = false; game.hud.dark = 1.0; game.shut_eyes(0.5); air.at("strike", game.camera.position, 1.0, 0.7, 10.0); air.at("clank1", game.camera.position, 0.9, 1.3, 10.0); air.tremor = 1.0)
	t.tween_interval(0.5); if takes: t.tween_callback(_with_it)
	t.tween_interval(0.9); t.tween_callback(func() -> void: game.lamp.visible = lamp; game.hud.tell("Your cutter is gone. The ship could make you another.", "warn"))


func _with_it() -> void:
	if not sim.bodies[_on].armed: _rest(); return
	var me := sim.acting; sim.acting = _on; var n := sim.disarm(NEST + Vector3(0, 0.4, 0)); sim.acting = me; sim.flags.robbed = true; sim.flags[UNMET] = true; game._embody(n); _held = game.things[n]
	# It is still near, and going, if you are quick with your lamp.
	var prey := _prey(); var ahead: Vector3 = -(prey.eye as Transform3D).basis.z; ahead.y = 0.0; var spot: Vector3 = prey.at + ahead.normalized() * 4.5 + Vector3(0, 1.5, 0); var h := _line(spot, spot - Vector3(0, 6, 0))
	game.trail.begins()
	if h.is_empty() or not appear(h.position, h.normal): _rest(); leave_at_nest(game.things[n]); game.trail.home(prey.at, NEST); return
	_held.stand(model.global_transform); model.hold(_held); _go(true)
