class_name MillClimb
extends Node3D
## S-6 as you are when you are it: six feet that hold to anything solid, whichever way up it is.
## `frame` turns the world so that its y stands off whatever the feet are on. The player's yaw and
## pitch are measured in that frame, and any turn about the upright is given back to the yaw, so on a
## level floor the frame is no turn at all.

## Solid only to what climbs: the hall's own shapes, pipes and ribs and all.
const CLING := 32
const HIGH := 0.23
const ROUND := 0.15
const EYE := Vector3(0, 0.50, -0.20)
const PACE := 2.7
const HURRY := 4.4
const STEP_AT := 0.24
const STEPS := 0.13
## How far it edges back from a drop beside it, for each metre along.
const KEEPS := 0.35
## From a floor it goes up what it is pressed against for so long, or at once if it looks up there; and never up what would only roll away under it.
const LEANS_ON := 0.35
const LOOKS_UP := 0.2
const ROLLS := 45.0
## The highest it steps up on to, and how near whatever is in the way below has to be.
const REACH := 1.05
const BLOCKED := 0.95

var body: CharacterBody3D
var ball := CollisionShape3D.new()
var frame := Basis.IDENTITY
var model := ClimberModel.new()
var _coated := false
## Whether its feet are on something.
var grips := false
var landed := 0.0
var _free := 0.0
var _way := Vector3.FORWARD
var _lost := 0.0
## How long it has got nowhere, and how long it goes on lifting itself over what is in the way.
var _stall := 0.0
var _lifts := 0.0
var _leant := 0.0
var _feet: Array[Dictionary] = []
var _seen := Basis.IDENTITY
var _was := Basis.IDENTITY
var _turn_next := 0
var _built := false
## Only the way of moving, with no body of S-6 to show for it.
var plain := false
## Steps up on to what is no higher than it can reach, in place of going round the edge of it.
var strides := false
## Where the top of that is, and how long it has been at it. Nothing while it is not.
var _top := Vector3.INF
var _striding := 0.0
## How hard things fall where it is, beside inside the ship.
var pull := 1.0
## Where whoever it is looks.
var aim := Vector3.FORWARD


func setup(b: CharacterBody3D) -> void:
	body = b; var s := SphereShape3D.new(); s.radius = ROUND; ball.shape = s; ball.disabled = true; body.add_child(ball); add_child(model); visible = false


## Be it, or stop. The feet start where they find themselves.
func be(on: bool) -> void:
	if on and not _built and not plain: _built = true; model.build(); model.own_view(true); model.wake(true); for k in ClimberModel.LEGS: _feet.append({"at": Vector3.ZERO, "up": Vector3.UP, "from": Vector3.ZERO, "from_up": Vector3.UP, "to": Vector3.ZERO, "to_up": Vector3.UP, "t": 1.0})
	visible = on and not plain; ball.set_deferred("disabled", not on); frame = Basis.IDENTITY; _seen = frame; _was = frame; grips = false; _lost = 9.0; _free = 0.0; _top = Vector3.INF; _striding = 0.0
	if _built: coat(_coated)
	if on: for k in _feet.size(): _plant(k, body.position + model.rest(k), Vector3.UP, true)


## Bright film over all of it, or none.
func coat(worn: bool) -> void:
	_coated = worn; if _built: DroidModel.coat(model, worn)


## The torch under its chin, or the place where it was.
func lit_torch(there: bool) -> void: if model.torch != null: model.torch.visible = there


## The hall's own pieces that feet can hold to (mill/mill_footing.gd makes them solid).
static func holds(hall: MillHall) -> Array[MeshInstance3D]:
	var names: Array[String] = ["Frame", "Belt", "BeltClamp", "BeltEnd", "RailHang", "RailSway", "RailPlank", "Crane", "Hook", "Runway", "Stator", "FlueDuct", "BridgeHanger", "Catwalk", "Railing", "RailingTorn", "RailingStub", "Platform", "Stairs", "Bridge", "BridgeEnd", "Cabin", "Door", "DoorThrough", "DoorStep", "EndWall", "LandingWall", "LandingPort", "LandingStar", "ShoulderSolid", "ShoulderCloth", "ShoulderBare", "ShoulderPatch", "ShoulderWindow", "ShoulderShut", "BridgeUnder", "WallDoor", "WallPort", "PortWall", "Mouth", "MouthWall", "RingHold", "RingBreak", "Trunk", "Feed", "LampArm"]
	for n: String in hall.pieces: if n.begins_with("WallLower") or n.begins_with("WallUpper"): names.append(n)
	var want := {}; for n in names: if hall.pieces.has(n): want[hall.pieces[n]] = true
	var out: Array[MeshInstance3D] = []; for m: MeshInstance3D in hall.find_children("*", "MeshInstance3D", false, false): if want.has(m.mesh): out.append(m)
	return out


static func turn_between(a: Vector3, b: Vector3) -> Basis:
	var x := a.cross(b); var s := x.length(); if s < 0.00001: return Basis.IDENTITY if a.dot(b) > 0.0 else Basis(Vector3.RIGHT if absf(a.x) < 0.9 else Vector3.BACK, PI)
	return Basis(x / s, atan2(s, a.dot(b)))


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, 1 | 2 | CLING); q.exclude = _skip; q.hit_from_inside = false; return body.get_world_3d().direct_space_state.intersect_ray(q)
var _skip: Array[RID] = []


## One step. `go` is across and along, as asked, 0 to 1. What the yaw has become.
func step(go: Vector2, hurry: bool, hop: bool, yaw: float, slow: float, dt: float, held: RID) -> float:
	_leant = maxf(0.0, _leant - dt * 3.0)
	_was = frame; _skip = [body.get_rid()]; if held.is_valid(): _skip.append(held)
	var up := frame.y; var look := frame * Basis(Vector3.UP, yaw); var want := (look * Vector3(go.x, 0, go.y)) * (HURRY if hurry else PACE) * slow; _free -= dt; landed = 0.0
	if want.length() > 0.05: _way = want.normalized()
	if not grips: return _fall(want, yaw, dt)
	if hop: _top = Vector3.INF; _striding = 0.0; grips = false; _free = 0.22 if pull > 0.05 else 0.6; _lost = 0.0; body.velocity = up * 3.4 + want * 0.9 if pull > 0.05 else (aim + up * maxf(0.0, 0.12 - aim.dot(up))).normalized() * MillFloat.PUSH + want * 0.5; return yaw
	if strides and not _top.is_finite() and up.y > 0.85 and want.length() > 0.05: _top = _shelf_ahead(up)
	if _top.is_finite(): return _stride(up, maxf(want.length(), PACE), yaw, dt)
	var c := body.position + up * HIGH; var aim := Vector3.ZERO; var gap := 0.0; var found := 0; var side := up.cross(_way).normalized()
	# What is underneath, felt in five places so that a rivet is not a hill. Air on one side only: keep to the other.
	var keep := 0.0
	for o: Vector3 in [Vector3.ZERO, _way * 0.15, -_way * 0.15, side * 0.13, -side * 0.13]:
		var h := _ray(c + o, c + o - up * (HIGH + 0.24)); if h.is_empty(): continue
		var w := 1.6 if o == Vector3.ZERO else 1.0; aim += (h.normal as Vector3) * w; gap += (c + o).distance_to(h.position) - HIGH; found += 1
		if absf(o.dot(side)) > 0.05: keep += signf(o.dot(side))
	if found > 0: gap /= found; aim = aim.normalized()
	else: aim = up
	if want.length() > 0.05:
		# Something ahead to go up, or nothing underneath and an edge to go over.
		var wall := _ray(c, c + _way * 0.40); var over: Dictionary = {}
		if _lifts > 0.0: pass
		elif not wall.is_empty() and (wall.normal as Vector3).dot(up) < 0.80 and _stands_off(wall, up, dt): found += 1
		elif not wall.is_empty() and (wall.normal as Vector3).dot(up) < 0.80: aim = aim.lerp(wall.normal, clampf(1.6 - c.distance_to(wall.position) / 0.25, 0.25, 0.92)).normalized(); found += 1
		elif found < 3:
			var out := c + _way * 0.16; var low := out - up * (HIGH + 0.13); over = _ray(low, low - _way * 0.50)
			if not over.is_empty(): aim = (aim * 0.35 + (over.normal as Vector3)).normalized(); found += 1
	if found == 0:
		_lost += dt; var near := _nearest(c)
		if not near.is_empty(): aim = near.normal; gap = c.distance_to(near.position) - HIGH
		elif _lost > 0.12: grips = false; body.velocity = want; return yaw
	else: _lost = 0.0
	var turning := up.angle_to(aim); var moved := want * dt * clampf(1.15 - turning * 0.9, 0.18, 1.0)
	var before := body.position; _lifts -= dt; if _lifts > 0.0: _shift(up * 0.9 * dt); gap = 0.0; aim = up
	_shift(moved); _shift(side * keep * KEEPS * moved.length()); _shift(-up * clampf(gap, -0.08, 0.12) * minf(1.0, dt * 14.0)); c = body.position + up * HIGH
	# A lip too small to go round is stepped over: up off the feet, and on.
	if moved.length() > 0.004 and (body.position - before).dot(_way) < moved.length() * 0.25 and turning < 0.3: _stall += dt
	else: _stall = maxf(0.0, _stall - dt * 2.0)
	if _stall > 0.16: _stall = 0.0; _lifts = 0.34
	yaw = _lean(aim, 1.0 - exp(-dt * 9.0), yaw); body.position = c - frame.y * HIGH; body.velocity = moved / dt; _set_ball(); return yaw


## Whether it stays on the floor before what it has come up against.
func _stands_off(wall: Dictionary, up: Vector3, dt: float) -> bool:
	if plain or pull < 0.05 or up.y < 0.85: return false
	var t := wall.collider as MillItem; if t != null and t.mass < ROLLS: return true
	if aim.dot(up) > LOOKS_UP or _leant >= LEANS_ON: return false
	_leant += dt * 4.0; _stall = 0.0; return true


## A flat top close ahead with room to stand on it, where there is no going on below it. INF if there is none.
func _shelf_ahead(up: Vector3) -> Vector3:
	var c := body.position + up * HIGH; var way := (_way - up * _way.dot(up)).normalized()
	if way.length_squared() < 0.5 or _ray(c, c + way * BLOCKED).is_empty(): return Vector3.INF
	for off: float in [0.28, 0.42]:
		var over := c + way * off + up * (REACH - HIGH + 0.3); var h := _ray(over, over - up * (REACH + 0.1)); if h.is_empty(): continue
		var high := ((h.position as Vector3) - body.position).dot(up)
		if high < 0.20 or high > REACH or (h.normal as Vector3).dot(up) < 0.85: continue
		# Straight up from here, across, and a little further on: all of it clear, and something there to stand on.
		var lift := c + up * (high + 0.10); var on := lift + way * (off + 0.22)
		if _ray(c, lift + up * ROUND).is_empty() and _ray(lift, on + way * ROUND).is_empty() and not _ray(on, on - up * (HIGH + 0.25)).is_empty(): return body.position + up * high + way * (off + 0.22)
	return Vector3.INF


## Up, and on to it, with the feet under it all the way.
func _stride(up: Vector3, pace: float, yaw: float, dt: float) -> float:
	var was := body.position; var to := _top - was; var high := to.dot(up); var along := to - up * high; _striding += dt; var by := Vector3.ZERO
	if high > -0.06: by = up * minf(pace * dt, high + 0.08)
	if high < 0.10: by += along.limit_length(pace * 0.8 * dt)
	_shift(by); body.velocity = (body.position - was) / dt; _set_ball(); _lost = 0.0; _stall = 0.0
	if (high < 0.10 and along.length() < 0.05) or _striding > 1.2: _top = Vector3.INF; _striding = 0.0
	return yaw


func _fall(want: Vector3, yaw: float, dt: float) -> float:
	var c := body.position + frame.y * HIGH; body.velocity += Vector3(want.x * dt * 1.5, -9.8 * dt, want.z * dt * 1.5) * pull; _set_ball(); var hit := body.move_and_collide(body.velocity * dt); c = body.position + frame.y * HIGH
	yaw = _lean(Vector3.UP if _free < -0.15 and pull > 0.05 else frame.y, 1.0 - exp(-dt * 4.0), yaw); body.position = c - frame.y * HIGH
	if hit != null and (_free <= 0.0 or hit.get_normal().dot(frame.y) < 0.5): landed = maxf(0.5, -body.velocity.dot(hit.get_normal())); grips = true; _lost = 0.0; yaw = _lean(hit.get_normal(), 0.5, yaw); body.position = c - frame.y * HIGH; body.velocity = Vector3.ZERO
	elif _free <= 0.0:
		var near := _nearest(c); if near.is_empty(): return yaw
		# Falling, it takes hold of what it is falling to, and not of a wall it only falls past.
		var to := (near.position as Vector3) - c; if to.length() < HIGH + 0.12 and (pull < 0.05 or to.normalized().dot(body.velocity.normalized()) > 0.35): grips = true; landed = 0.5; body.velocity = Vector3.ZERO
		# With nothing to pull it down, it draws itself in to whatever a foot can reach.
		elif pull < 0.05: body.velocity = body.velocity.lerp((near.position - c).normalized() * 1.4, 1.0 - exp(-dt * 6.0))
	return yaw


## The nearest thing to hold on to, whichever way it lies.
func _nearest(c: Vector3) -> Dictionary:
	var best := {}; var least := 0.62
	for x in 3: for y in 3: for z in 3:
		if x == 1 and y == 1 and z == 1: continue
		var h := _ray(c, c + Vector3(x - 1, y - 1, z - 1).normalized() * least); if not h.is_empty(): least = c.distance_to(h.position); best = h
	return best


func _shift(by: Vector3) -> void:
	for k in 3:
		if by.length_squared() < 0.0000001: return
		var h := body.move_and_collide(by); if h == null: return
		by = h.get_remainder().slide(h.get_normal())


## Turn the frame toward a new up. Whatever of that is a turn about the world's own upright belongs to the yaw.
func _lean(to: Vector3, part: float, yaw: float) -> float:
	var angle := frame.y.angle_to(to); if angle > 0.0001: var t := turn_between(frame.y, to); frame = (Basis(t.get_rotation_quaternion().slerp(Quaternion.IDENTITY, 1.0 - part)) * frame).orthonormalized()
	if frame.y.y < -0.96: return yaw
	var tilt := turn_between(Vector3.UP, frame.y); var own := tilt.inverse() * frame; var a := atan2(own.x.dot(Vector3.FORWARD), own.x.dot(Vector3.RIGHT)); frame = tilt; _was = tilt if angle < 0.0001 else _was; return wrapf(yaw + a, -PI, PI)


## The whole world about it told another way round, and it with that.
func turned(by: Basis) -> void: frame = by * frame; _seen = by * _seen; _way = by * _way; _set_ball()


func _set_ball() -> void: ball.position = frame.y * HIGH


# --- to be seen ------------------------------------------------------------------------------------------

## The eye goes ahead of the feet, but never into what they walk up against: seen from within, steel is not there at all.
const LENS := 0.07
var _lens := SphereShape3D.new()
## How much of its way forward it has: taken at once, given back gently.
var _room := 1.0
func clear_eye(smooth: Vector3, eye: Vector3, dt: float) -> Vector3:
	var from := smooth + _seen.y * HIGH; var q := PhysicsShapeQueryParameters3D.new(); _lens.radius = LENS; q.shape = _lens; q.transform = Transform3D(Basis.IDENTITY, from); q.motion = eye - from; q.collision_mask = 1 | 2 | CLING; q.exclude = _skip
	var free: float = body.get_world_3d().direct_space_state.cast_motion(q)[0]; _room = minf(free, move_toward(_room, free, dt * 3.0)); return from + (eye - from) * _room


## The frame between two steps, and eased: a corner is a lean, not a jerk.
func seen(dt: float) -> Basis:
	_seen = Basis(_seen.get_rotation_quaternion().slerp(frame.get_rotation_quaternion(), 1.0 - exp(-dt * 13.0))); return _seen


## Its head is carried level over whatever leans only a little: a lid lying askew is no reason to see the world askew. A wall is, and all of it; and where nothing falls there is no level.
const LEVEL := 16.0
const LEANS := 36.0
func levelled() -> Basis:
	var off := rad_to_deg(_seen.y.angle_to(Vector3.UP)); if off > LEANS or pull < 0.05: return _seen
	return Basis(Quaternion.IDENTITY.slerp(_seen.get_rotation_quaternion(), smoothstep(LEVEL, LEANS, off)))


## The body under the eye, and each foot on what it found. Tripods take turns.
func show_as(at: Vector3, stance: Basis, pace: float, dt: float) -> int:
	model.transform = Transform3D(stance, at); var steps := 0; var into := model.transform.affine_inverse(); var up := stance.y; var ahead := body.velocity * 0.09 if grips else Vector3.ZERO; var worst := -1; var far := STEP_AT * (1.0 if pace > 0.2 else 0.35); var busy := [false, false]
	for k in _feet.size(): if _feet[k].t < 1.0: busy[_gang(k)] = true
	for k in _feet.size():
		var f := _feet[k]; var home := model.transform * model.rest(k) + ahead
		if not grips: f.at = (f.at as Vector3).lerp(model.transform * (model.rest(k) * 0.8 - Vector3(0, 0.10, 0)), minf(1.0, dt * 10.0)); f.up = up; f.t = 1.0; f.to = f.at; continue
		if f.t < 1.0:
			f.t = minf(1.0, f.t + dt / STEPS * (1.0 + pace * 0.25)); var t := smoothstep(0.0, 1.0, f.t); f.at = (f.from as Vector3).lerp(f.to, t) + up * sin(t * PI) * 0.075; f.up = (f.from_up as Vector3).lerp(f.to_up, t).normalized() if (f.from_up as Vector3).dot(f.to_up) > -0.95 else f.to_up
			if f.t >= 1.0: steps += 1
			continue
		var off: float = (f.at as Vector3).distance_to(home); if off > far and not busy[1 - _gang(k)]: far = off; worst = k
	if worst >= 0:
		for k in _feet.size(): if _gang(k) == _gang(worst) and _feet[k].t >= 1.0 and (_feet[k].at as Vector3).distance_to(model.transform * model.rest(k) + ahead) > 0.07: _plant(k, model.transform * model.rest(k) + ahead, up)
	for k in _feet.size(): model.foot(k, into * (_feet[k].at as Vector3), into.basis * (_feet[k].up as Vector3))
	model.body.position.y = ClimberModel.HEIGHT + sin(Time.get_ticks_msec() * 0.0021) * 0.004; return steps


static func _gang(k: int) -> int: return (k >> 1) % 2 ^ (k % 2)


## Find a hold near a place: down on to it, in under it, or where it would be.
func _plant(k: int, at: Vector3, up: Vector3, now := false) -> void:
	var f := _feet[k]; var middle := body.position + up * HIGH; var h := _ray(at + up * 0.34, at - up * 0.36) if is_inside_tree() else {}
	if h.is_empty() and is_inside_tree(): h = _ray(at - up * 0.22, middle - up * (HIGH + 0.16))
	if not h.is_empty() and is_inside_tree(): var wall := _ray(middle, at + up * 0.12); if not wall.is_empty(): h = wall
	f.from = f.at; f.from_up = f.up; f.to = h.get("position", at); f.to_up = h.get("normal", up); f.t = 1.0 if now else 0.0
	if now: f.at = f.to; f.up = f.to_up
