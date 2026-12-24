class_name MillDread
extends Node3D
## Something else is aboard. It keeps away from light and from noise, and comes back. It is after parts,
## not after you, and it never does two things at once. How long it has been dark, how long since the last
## time and how alone you are decide what it does next; none of that is ever shown.

const NEST := Vector3(14.7, 0.0, 69.6)
## Seconds between one act and the next, at the least and the most.
const REST := Vector2(260, 560)
## How long the hall must have been dark before it dares.
const DARES := 80.0
const FLEES := 1.7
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
var _solid := false
var _still_at := Transform3D.IDENTITY


func setup(g: MillGame) -> void:
	game = g; sim = g.sim; body.collision_layer = 0; body.collision_mask = 1 | MillClimb.CLING; add_child(body); legs.plain = true; legs.setup(body); add_child(legs); add_child(model); model.build(); model.visible = false


func step(dt: float) -> void:
	# Nothing at all until the hall has once been lit: first the ship is empty, and only then is it not.
	if not sim.flags.has("hall"): return
	if not _solid: _solid = true; MillClimb.make_solid(game.view.hall); return
	dark_for = 0.0 if sim.working("hall") else dark_for + dt
	if game.body.position.z > 98.0: return
	if act == "": _choose(dt); return
	_since += dt
	match act:
		"steps": _overhead()
		"glimpse": _watch(dt)
		"gone": _flee(dt)


func _choose(dt: float) -> void:
	# Its patience runs out sooner in the dark.
	wait -= dt * (1.0 if dark_for == 0.0 else 2.5)
	if dark_for > DARES and sim.armed and wait < REST.y * 0.6 and game.carrying < 0 and game.holding.is_empty() and game.hud.list.is_empty(): steal(); return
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


func _rest() -> void: act = ""; _since = 0.0; model.visible = false; model.hold(null); _held = null


# --- heard -------------------------------------------------------------------------------------------------

## Feet that are not yours, along the walkway over your head, going the other way.
func _plan_steps() -> bool:
	var me := game.body.position; if me.y > 5.0: return false
	_steps.clear(); var side := -1.0 if me.x < 0.0 else 1.0; var z := me.z - 9.0; var t := 0.0
	for k in 11: _steps.append([t, Vector3(side * 17.6, 8.0, z + k * 1.6), 0.10 + 0.012 * k]); t += randf_range(0.16, 0.24) if k != 6 else 1.7
	act = "steps"; _since = 0.0; return true


func _overhead() -> void:
	while not _steps.is_empty() and _steps[0][0] <= _since: var s: Array = _steps.pop_front(); game.air.at("tread%d" % randi_range(1, 4), s[1], s[2] * 2.0, 1.55, 10.0)
	if _steps.is_empty(): _rest()


## A bank of lamps at the far end goes out, and a while later comes back by itself.
func _put_out_lamp() -> bool:
	if not sim.working("hall"): return false
	var far := 11 if game.body.position.z < 52.0 else 0; game.view.out[far] = 48.0; game.view.out[absi(far - 1)] = 47.0; game.air.at("breaker", Vector3(9, 20, (far + 0.5) * 8.0), 0.8, 0.8, 40.0); return true


## Something you left lying is not where you left it.
func _take_something() -> bool:
	var best := -1; var score := 0.0
	for id: int in game.things:
		var t: MillItem = game.things[id]; if t.freeze or t.carried or t is MillLength or t.mass > 30.0 or sim.items[id].where != "world" or game.hauler.load_id == id or t.position.z > 94.0: continue
		var d := t.position.distance_to(game.body.position); if d < 16.0 or t.position.distance_to(NEST) < 6.0 or sees(t.position): continue
		var s := randf() + (2.0 if sim.items[id].kind in ["Canister", "CableCoil", "PartFuse", "PartRelay"] else 0.0); if s > score: score = s; best = id
	if best < 0 or sees(NEST) or game.body.position.distance_to(NEST) < 14.0: return false
	leave_at_nest(game.things[best]); return true


func leave_at_nest(t: MillItem) -> void: t.loose(); t.position = NEST + Vector3(randf_range(-0.8, 0.8), 0.5 + randf() * 0.4, randf_range(-0.8, 0.8)); t.linear_velocity = Vector3.ZERO; t.reset_physics_interpolation()


# --- seen ---------------------------------------------------------------------------------------------------

func _line(from: Vector3, to: Vector3) -> Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1 | MillClimb.CLING))
func sees(p: Vector3) -> bool: return game.camera.is_position_in_frustum(p) and (func() -> bool: var h := _line(game.camera.position, p); return h.is_empty() or (h.position as Vector3).distance_to(p) < 0.7).call()


## It is on something, a good way off, at the edge of what you are looking at, and it is looking at you.
func _show_itself() -> bool:
	var eye := game.camera.position; var best := {}; var most := 0.0
	for go in 90:
		var way := (game.camera.basis * Basis(Vector3.UP, randf_range(0.25, 0.62) * [-1.0, 1.0].pick_random()) * Basis(Vector3.RIGHT, randf_range(-0.08, 0.42))) * Vector3.FORWARD; var h := _line(eye, eye + way * NEAR.y)
		if h.is_empty() or eye.distance_to(h.position) < NEAR.x or (h.position as Vector3).z > 94.0 or not open_to_view(h.position, h.normal): continue
		# Near rather than far, and off the floor rather than on it.
		var worth := 1.0 / eye.distance_to(h.position) * (1.6 if (h.normal as Vector3).y < 0.5 else 1.0); if worth > most: most = worth; best = h
	if best.is_empty() or not appear(best.position, best.normal): return false
	act = "glimpse"; _since = 0.0; _seen = 0.0; _runs = false; return true


## Room for the whole length of it on a surface, and nothing between it and the eye.
func open_to_view(at: Vector3, up: Vector3) -> bool:
	var eye := game.camera.position; var middle := at + up * StalkerModel.RIDE; var along := up.cross(eye - middle).normalized()
	for s: float in [-0.8, 0.0, 0.8]:
		var p := middle + along * s; if not _line(eye, p).is_empty() or _line(p, p - up * 0.75).is_empty(): return false
	return true


## Put it on a surface, side on to whoever is looking.
func appear(at: Vector3, up: Vector3) -> bool:
	if up.y < -0.98: return false
	body.position = at; legs.be(true); legs.frame = MillClimb.turn_between(Vector3.UP, up); legs.grips = true; var to := legs.frame.inverse() * (game.camera.position - at); _yaw = atan2(-to.x, -to.z) + PI * 0.45 * [-1.0, 1.0].pick_random(); model.visible = true; _still_at = _front(); model.still(false); model.move(_still_at, 0.016, _ground); model.look_at_point(game.camera.position); return true


func _front() -> Transform3D: var f := legs.frame * Basis(Vector3.UP, _yaw); return Transform3D(f, body.position + f.y * StalkerModel.RIDE)
func _ground(from: Vector3, way: Vector3) -> Variant: var h := _line(from, from + way); return h.get("position")


func _watch(dt: float) -> void:
	model.look_at_point(game.camera.position); model.still(true); model.move(_still_at, dt, _ground); var to := model.global_position - game.camera.position; var looked := to.normalized().dot(-game.camera.basis.z) > 0.965 and sees(model.global_position)
	if looked: _seen += dt
	# Looked at, come near to or simply bored, it goes.
	if _seen > 0.9 or to.length() < 9.0 or _since > 16.0: _go(_seen > 0.0)


func _go(noisy: bool) -> void:
	act = "gone"; _since = 0.0; model.still(false); _runs = true
	if noisy: game.air.at("tread%d" % randi_range(1, 4), body.position, 0.7, 1.4, 20.0); sim.flags.glimpsed = true


## Away from you over whatever there is, and once out of sight it is not there.
func _flee(dt: float) -> void:
	var off := body.position - game.camera.position; var local := legs.frame.inverse() * off; var want := atan2(-local.x, -local.z) + sin(_since * 1.7) * 0.5; _yaw += clampf(wrapf(want - _yaw, -PI, PI), -dt * 6.0, dt * 6.0); var was := body.position
	_yaw = legs.step(Vector2(0, -1), true, false, _yaw, FLEES, dt, RID()); model.look_at_point(null); _pads += body.position.distance_to(was)
	if _pads > 0.9: _pads = 0.0; game.air.at("tread%d" % randi_range(1, 4), body.position, 0.35, 1.6, 12.0)
	if (_since > 1.2 and not sees(body.position + legs.frame.y * 0.3)) or _since > 7.0 or body.position.y < -2.0: _gone_to_ground()


func _gone_to_ground() -> void:
	if _held != null and is_instance_valid(_held): model.hold(null); leave_at_nest(_held)
	_rest()


## Drawn between the steps of the physics.
func show_as(dt: float) -> void: if act == "gone": model.move(_front(), dt, _ground)


# --- felt ----------------------------------------------------------------------------------------------------

## In the dark, after long enough: your lamp fails, something has hold of you, and your cutter is gone with it.
func steal() -> void:
	wait = randf_range(REST.x, REST.y); act = "steal"; var lamp := game.lamp.visible; var air := game.air; var t := create_tween()
	air.at("grit%d" % randi_range(1, 3), game.camera.position + game.camera.basis.z * 2.2, 0.5, 0.8, 8.0); t.tween_interval(1.5)
	for k in 5: t.tween_callback(func() -> void: game.lamp.visible = lamp and k % 2 == 1); t.tween_interval(0.07 + 0.05 * k)
	t.tween_callback(func() -> void: game.lamp.visible = false; game.hud.dark = 1.0; game.shut_eyes(1.5); air.at("strike", game.camera.position, 1.0, 0.7, 10.0); air.at("clank1", game.camera.position, 0.9, 1.3, 10.0); air.tremor = 1.0)
	t.tween_interval(0.5); t.tween_callback(_with_it); t.tween_interval(0.9); t.tween_callback(func() -> void: game.lamp.visible = lamp; game.hud.tell("Your cutter is gone.", "warn"))


func _with_it() -> void:
	var n := sim.disarm(NEST + Vector3(0, 0.4, 0)); sim.flags.robbed = true; game._embody(n); _held = game.things[n]
	# It is still near, and going, if you are quick with your lamp.
	var ahead := -game.camera.basis.z; ahead.y = 0.0; var spot := game.body.position + ahead.normalized() * 4.5 + Vector3(0, 1.5, 0); var h := _line(spot, spot - Vector3(0, 6, 0))
	if h.is_empty() or not appear(h.position, h.normal): _rest(); leave_at_nest(game.things[n]); return
	_held.stand(model.global_transform); model.hold(_held); _go(true)
