class_name MillHauler
extends Node3D
## H-4. Pinned until nothing lies on it. Then it clears the hall by itself: finds scrap and throws it over its
## shoulder on to its bed, and with a load on backs up to the nearest mouth that is awake and tips it on to the plates before it.
## What is too big for the bed it carries there in its arms. It keeps to the aisles and waits for anyone standing in them.

## Steel fixed across its way.
signal barred

const NODES: Array[Vector3] = [Vector3(-9.6, 0, 13.6), Vector3(-9.6, 0, 21.0), Vector3(-10.4, 0, 28.0), Vector3(-10.4, 0, 76.0), Vector3(-9.6, 0, 30.0), Vector3(-10.4, 0, 38.0), Vector3(-10.2, 0, 50.0), Vector3(-9.8, 0, 60.0), Vector3(-9.8, 0, 72.0), Vector3(-9.6, 0, 84.0), Vector3(-3.0, 0, 90.6), Vector3(7.0, 0, 90.6), Vector3(0.0, 0, 14.6), Vector3(8.0, 0, 15.0), Vector3(14.0, 0, 20.0), Vector3(14.6, 0, 29.0), Vector3(13.8, 0, 39.0), Vector3(-1.0, 0, 41.6)]
const LINKS: Array = [[0, 1], [4, 2], [3, 8], [3, 9], [1, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 9], [9, 10], [10, 11], [0, 12], [12, 13], [13, 14], [14, 15], [15, 16], [5, 17], [1, 2]]
const SPEED := 2.0
## Where it stands to lay a thing before each mouth.
const DOCKS: Array[int] = [2, 3]

var model: DroidModel
var solid := AnimatableBody3D.new()
## Given a cell it wakes. Set before its first step, it was awake already.
var awake := false:
	set(on):
		if on and not awake and _lived: _woke = 0.0
		elif on: _woke = WAKING
		awake = on; _lamps_are = -1
var resting := false
var load_id := -1
var _bay := 0
var moves := 0.0
var state := "idle"
var _goal := -1
var _path: Array[Vector3] = []
var _wait := 0.0
var _lift := 0.0
var _speed := 0.0
var _away := 0.0
# How it carries itself. None of this decides what it does, only how that looks.
const WAKING := 4.4
const PICKING := 2.2
var _lived := false
var _woke := WAKING
var _lamps_are := -1
var _clock := 0.0
var _was := Vector3.ZERO
var _turned := 0.0
var _turning := 0.0
var _ran := 0.0
## Heave, pitch and lean of the body on its springs, and how fast each is moving.
var _sits := Vector3.ZERO
var _sinking := Vector3.ZERO
var _head := Vector2.ZERO
var _heading := Vector2.ZERO
var _glance := 5.0
var _blink := 3.0
var _ear := [0.0, 0.0]
var _hands: Array[Dictionary] = []
## Since it took hold of something: 0 as it begins to reach, 1 with it borne.
var _pick := 1.0
var _squaring := 0.0
var _from := Transform3D.IDENTITY
var _holds: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _deep := 0.0
var _middle := Vector3.ZERO
var _weight := 0.0
var _beam := SpotLight3D.new()
# The bed, in the body's own space: where its floor is, how far it goes from the bedroll to the gate, and how wide it is.
const FLOOR := 0.965
const BED := Vector2(-0.10, 1.44)
const WIDE := 1.16
const LOAD := 4
const TIPS := 0.74
const TOSS := 1.5
## What lies on it, rearmost first: {id, at (a place in the body's space, bed down), half (of its length)}.
var bed: Array[Dictionary] = []
var _slot := {}
var _toss := 0.0
var _tilt := 0.0
var _slid := 0.0
var _fast := 0.0
var _look := 0.0
var _shut := false
## The steel across its way, or -1, which part of it that is, and where; and the last it has spoken of: it says so once.
var shut_by := -1
var shut_part := -1
var shut_at := Vector3.ZERO
var _spoke := Vector2i(-1, -1)
var _shut_for := 0.0
var _leave := {}
## It is another machine that says what it does, and where it is to be next.
var _told := false
var _to := Transform3D.IDENTITY
const STATES: Array[String] = ["idle", "fetch", "load", "haul", "tip", "bring", "back", "leave"]


## Where its six wheels bear on the floor, how much of each, and how far it reaches over them.
const BEARS: Array[Vector2] = [Vector2(-0.80, -0.72), Vector2(0.80, -0.72), Vector2(-0.80, 0.37), Vector2(0.80, 0.37), Vector2(-0.80, 1.18), Vector2(0.80, 1.18)]
const TYRE := Vector2(0.15, 0.14)
const OVER := Rect2(-0.95, -1.35, 1.90, 2.95)
func setup(at: Vector3, yaw: float) -> void:
	model = DroidModel.make("hauler"); add_child(model); position = at; rotation.y = yaw; for b: Array in [[Vector3(1.8, 1.3, 1.0), Vector3(0, 0.85, -0.85)], [Vector3(1.8, 0.75, 1.95), Vector3(0, 0.575, 0.62)]]: var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = b[0]; c.shape = s; c.position = b[1]; solid.add_child(c)
	add_child(MillBears.under(BEARS, TYRE, OVER, 0.68))
	solid.sync_to_physics = false; solid.collision_layer = 1; solid.collision_mask = 0; solid.set_meta("machine", "hauler"); add_child(solid); model.wake(false)
	_beam.position = Vector3(0, 0.30, -0.36); _beam.spot_range = 9.0; _beam.spot_angle = 38.0; _beam.light_color = Color(1.0, 0.93, 0.80); _beam.light_energy = 0.0; _beam.light_volumetric_fog_energy = 0.4; model.head.add_child(_beam); _was = at; _turned = yaw
	for s_: float in [-1.0, 1.0]: _hands.append({"at": Vector3(s_ * 0.74, 0.20, -1.62), "speed": Vector3.ZERO, "way": Vector3(0, -1, -0.35), "shut": 0.35})
	_sits = Vector3(-0.055, -0.035, 0.0); _head = Vector2(0.18, -0.42)
	# It is moved on the physics clock, so let the picture run smooth between.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON


static func nearest(p: Vector3) -> int:
	var best := 0
	for k in NODES.size():
		if NODES[k].distance_squared_to(p) < NODES[best].distance_squared_to(p): best = k
	return best


## What stops it, once for every part that does.
func _says() -> void:
	if not _shut or _spoke == Vector2i(shut_by, shut_part): return
	_spoke = Vector2i(shut_by, shut_part); barred.emit()


## Where it sets out from: the nearest place, unless it is stopped and that is the other side of what stops it.
func _starts() -> int:
	var best := nearest(position)
	if not _shut: return best
	var least := INF
	for k in NODES.size(): var d := NODES[k] - position; d.y = 0.0; if d.normalized().dot(-global_basis.z) < 0.3 and d.length() < least: least = d.length(); best = k
	return best


static func route(a: int, b: int) -> Array[Vector3]:
	var from := {b: -1}; var line: Array[int] = [b]; var k := 0
	while k < line.size() and not from.has(a):
		for l: Array in LINKS:
			if line[k] in l: var o: int = l[1] if l[0] == line[k] else l[0]; if not from.has(o): from[o] = line[k]; line.append(o)
		k += 1
	var out: Array[Vector3] = []; var n := a
	while n >= 0: out.append(NODES[n]); n = from.get(n, -1)
	return out


## Is that rubbish, and where it goes? It keeps to its aisles and reaches a little way out of them.
static func wants(kind: String, at: Vector3) -> bool:
	if not (kind.begins_with("Junk") or kind.begins_with("Sled") or kind in ["OreIron", "OreCopper", "Rubble"]) or at.y > 1.6 or at.x > 18.0 or at.z > 95.0: return false
	var n := NODES[nearest(at)]; return Vector2(n.x - at.x, n.z - at.z).length() <= 5.5


func _look_for(things: Dictionary, bays: Array[MillReclaim], busy: int) -> int:
	var best := -1; var score := 60.0
	for id: int in things:
		var i: MillItem = things[id]
		if i.freeze or i.carried or id == busy or _leave.get(id, 0.0) > _clock or not wants(i.kind, i.position) or bays.any(func(b: MillReclaim) -> bool: return b.holds(i.position)): continue
		var far := i.position.distance_to(position); if far < score: score = far; best = id
	return best


## The bay to take things to: the nearest that runs, or else the nearest.
func _choose(bays: Array[MillReclaim], sim: MillSim) -> int:
	var best := 0; var score := INF
	for k in bays.size(): var far := position.distance_to(bays[k].position) + (0.0 if sim.working(bays[k].id) else 1000.0); if far < score: score = far; best = k
	return best


## One step of its day.
func follow(things: Dictionary, bays: Array[MillReclaim], sim: MillSim, carrying: int, player: Vector3, dt: float) -> void:
	if not _lived: _find_load(things)
	_keep_load(things); moves = lerpf(moves, maxf(absf(_speed) / SPEED, 0.5 if state == "tip" else 0.0), minf(1.0, dt * 5.0)); _bear(things, player, dt); _speed = 0.0; _feel_ahead(dt)
	if state != "tip": _tilt = move_toward(_tilt, 0.0, dt * 0.5)
	if load_id >= 0 and not things.has(load_id): load_id = -1; state = "idle"
	if not awake or _woke < WAKING or (resting and load_id < 0) or (load_id >= 0 and _pick < 1.0 and not _square_up(things[load_id], player, dt)): return
	if load_id >= 0 and _pick < 1.0: return
	match state:
		"idle":
			_lift = move_toward(_lift, 0.0, dt); _wait -= dt
			if _wait <= 0.0:
				_wait = 2.0; _goal = _look_for(things, bays, carrying); if _goal >= 0: _says()
				# With something on its bed it takes more only if there is room and it is not far.
				if not bed.is_empty() and (_goal < 0 or bed.size() >= LOAD or position.distance_to((things[_goal] as Node3D).position) > 16.0 or _room_for(things[_goal]).is_empty()): _goal = -1; _bay = _choose(bays, sim); _path = route(_starts(), DOCKS[_bay]); state = "haul"
				elif _goal >= 0: var to: Vector3 = (things[_goal] as Node3D).position; _path = route(_starts(), nearest(to)); to.y = 0.0; _path.append(to); _shut_for = 0.0; state = "fetch"
		"fetch":
			var i: MillItem = things.get(_goal)
			if i == null or i.freeze or i.carried: state = "idle"; return
			if _shut_for > 6.0: _leave[_goal] = _clock + 60.0; state = "idle"; _says()
			if _shut_for > 6.0: return
			if _path.size() == 1: _path[0] = Vector3(i.position.x, 0, i.position.z)
			if _drive(player, dt, 1.9 if _path.size() == 1 else 0.6): load_id = _goal; i.stand(i.transform); _grasp(i); _slot = _room_for(i); _toss = 0.0; state = "load"
		"load":
			if _slot.is_empty(): state = "bring"; _bay = _choose(bays, sim); _path = route(_starts(), DOCKS[_bay]); return
			if _tilt > 0.0: return
			_toss += dt / TOSS
			if _toss >= 1.0: var i: MillItem = things[load_id]; load_id = -1; bed.append(_slot); _sinking.x -= 0.14 + i.mass * 0.004; i.knocked.emit(i, 1.4 + i.mass * 0.05); state = "idle"; _wait = 0.4
		"haul":
			if _drive(player, dt, 0.10) and _face(Vector3(20, 0, position.z), dt, player): state = "tip"; _slid = 0.0; _fast = 0.0
		"tip": _tip_out(things, bays[_bay], dt)
		"bring":
			_lift = move_toward(_lift, 0.45, dt * 0.5)
			if _drive(player, dt, 0.25):
				# It waits for room on the far plate, then sets the thing down and lets go.
				if not _face(Vector3(-20, 0, position.z), dt, player) or _lift < 0.45 or not bays[_bay].room(things): return
				var t: MillItem = things[load_id]; load_id = -1; t.loose(); t.linear_velocity = Vector3.ZERO; state = "back"; _wait = 1.0
		"back":
			_wait -= dt; if _wait <= 0.0: state = "leave"
		"leave":
			_lift = move_toward(_lift, 0.0, dt); var way := global_basis.z; _speed = -SPEED * 0.5; _away += SPEED * 0.5 * dt
			if _blocked(player, way): _speed = 0.0; _away -= SPEED * 0.5 * dt
			else: position += way * SPEED * 0.5 * dt
			if _away > 1.0: _away = 0.0; state = "idle"; _wait = 0.0


# --- told of, and shown elsewhere ---------------------------------------------------------------------------------

func tell() -> Dictionary: return {"at": position, "yaw": rotation.y, "is": [awake, resting], "state": state, "f": PackedFloat32Array([load_id, _goal, _pick, _squaring, _toss, _tilt, _slid, _lift, _speed, _path.size(), moves]), "bed": bed.map(func(b: Dictionary) -> int: return b.id)}


## Take up what it is said to be doing. Only how it looks comes of this.
func shadow(d: Variant) -> void:
	if not d is Dictionary or not MillWire.place(d.get("at")) or not MillWire.num(d.get("yaw")) or not d.get("state") is String or not d.state in STATES or not d.get("f") is PackedFloat32Array or d.f.size() != 11 or not Array(d.f).all(func(v: float) -> bool: return is_finite(v)) or not d.get("bed") is Array or d.bed.size() > 16: return
	var s: Variant = d.get("is"); if not s is Array or s.size() != 2 or not s.all(func(v: Variant) -> bool: return v is bool): return
	if not _told: position = d.at; rotation.y = d.yaw; reset_physics_interpolation()
	_told = true; _to = Transform3D(Basis(Vector3.UP, d.yaw), d.at); if s[0] != awake: awake = s[0]
	resting = s[1]; state = d.state; var f: PackedFloat32Array = d.f; var had := load_id; load_id = int(f[0]); _goal = int(f[1]); _squaring = clampf(f[3], 0.0, 3.0); _toss = clampf(f[4], 0.0, 1.0); _tilt = clampf(f[5], 0.0, 1.0); _slid = f[6]; _lift = f[7]; _speed = clampf(f[8], -4.0, 4.0); _path.resize(clampi(int(f[9]), 0, 30)); moves = clampf(f[10], 0.0, 1.0)
	_pick = clampf(f[2], 0.0, 1.0); if load_id != had: _felt = false
	bed.assign(d.bed.filter(func(n: Variant) -> bool: return n is int).map(func(n: int) -> Dictionary: return {"id": n}))


var _felt := false
## A step of that: on to where it was last said to be.
func shade(things: Dictionary, player: Vector3, dt: float) -> void:
	if not _told: return
	var k := 1.0 - exp(-dt * 10.0); position = position.lerp(_to.origin, k) if position.distance_to(_to.origin) < 3.0 else _to.origin; rotation.y = lerp_angle(rotation.y, _to.basis.get_euler().y, k)
	if load_id >= 0 and not _felt and things.has(load_id): _felt = true; _feel_sides(things[load_id])
	model.tip(_tilt); _bear(things, player, dt)


# --- its bed ------------------------------------------------------------------------------------------------

func has(id: int) -> bool: return id == load_id or bed.any(func(b: Dictionary) -> bool: return b.id == id)


## Where on the bed a thing would lie, or nothing. Rearmost first, the way that takes least of its length.
func _room_for(i: MillItem) -> Dictionary:
	if i is MillLength: return {}
	var box := i.model.mesh.get_aabb(); var end := BED.y; var best := {}
	for b in bed: end = minf(end, b.at.z - b.half)
	for turn: float in [0.0, PI / 2]:
		var wide := box.size.x if turn == 0.0 else box.size.z; var long := box.size.z if turn == 0.0 else box.size.x
		if wide > WIDE or end - long < BED.x or box.size.y > 1.0 or (not best.is_empty() and best.half * 2.0 < long): continue
		best = {"id": i.id, "at": Vector3(0, FLOOR + box.size.y * 0.5, end - long * 0.5 - 0.01), "half": long * 0.5, "turn": Basis(Vector3.UP, turn), "middle": box.get_center()}
	return best


## Where that is in the hall, slid so far toward the gate.
func _lies(b: Dictionary, slid := 0.0) -> Transform3D:
	var t := Transform3D(b.turn as Basis, (b.at as Vector3) + Vector3(0, 0, slid)); return global_transform * model.rig.transform * DroidModel.tipped(_tilt) * t.translated_local(-(b.middle as Vector3))


## What is on the bed goes where the bed goes, until somebody takes it off.
func _keep_load(things: Dictionary) -> void:
	bed = bed.filter(func(b: Dictionary) -> bool: return things.has(b.id) and (things[b.id] as MillItem).freeze and not things[b.id].carried)
	model.tip(_tilt)
	for b in bed: (things[b.id] as MillItem).stand(_lies(b, _slid if state == "tip" else 0.0))


## Coming back to a saved game: what lies on it was its load.
func _find_load(things: Dictionary) -> void:
	for id: int in things:
		var i: MillItem = things[id]; var p := to_local(i.to_global(i.center_of_mass)); if i.freeze or i.carried or not awake or absf(p.x) > 0.7 or p.y < 0.9 or p.y > 2.0 or p.z < BED.x or p.z > BED.y: continue
		var b := _room_for(i); if not b.is_empty(): i.stand(i.transform); bed.append(b)


## Up over its shoulder and let go: where the load is at some part of that, in the body's own space.
func _thrown(from: Transform3D) -> Transform3D:
	var high := Transform3D(Basis(), Vector3(0, 2.42, -0.62) - _middle); var to := Transform3D(_slot.turn as Basis, _slot.at).translated_local(-(_slot.middle as Vector3))
	if _toss < LETS_GO: var u := smoothstep(0.0, 1.0, _toss / LETS_GO); var over := Vector3(0, 2.55, -2.05) - _middle; return Transform3D(Basis(), from.origin.lerp(over, u).lerp(over.lerp(high.origin, u), u))
	var v := (_toss - LETS_GO) / (1.0 - LETS_GO); var out := high.interpolate_with(to, v); out.origin.y = lerpf(high.origin.y, to.origin.y, v * v) + 0.35 * v * (1.0 - v); return out
const LETS_GO := 0.64


## The bed goes up and the load slides out over the gate, one at a time, as there is room for it.
func _tip_out(things: Dictionary, bay: MillReclaim, dt: float) -> void:
	if bed.is_empty():
		_wait -= dt
		if _wait <= 0.0: state = "idle"; _wait = 1.0
		return
	_wait = 0.8; var clear := bay.room(things); _tilt = move_toward(_tilt, TIPS if clear or _slid > 0.0 else 0.34, dt * 0.34)
	if _tilt < TIPS * 0.9 or (_slid == 0.0 and not clear): return
	_fast = minf(1.7, _fast + dt * 2.2); _slid += _fast * dt; var b := bed[0]
	if (b.at as Vector3).z + _slid < 1.52 + b.half: return
	var i: MillItem = things[b.id]; var down := (global_basis * Basis(Vector3.RIGHT, _tilt)).z; bed.pop_front(); i.loose(); i.linear_velocity = down * _fast; i.angular_velocity = global_basis.x * 0.6
	# The rest have come down after it, and wait.
	for r in bed: r.at.z += _slid
	_slid = 0.0; _fast = 0.0; var over := 0.0
	for r in bed: over = maxf(over, r.at.z + r.half - BED.y)
	for r in bed: r.at.z -= over


## Steel that somebody or the wreck has left fixed across its way stops it. What is loose it shoves.
func _feel_ahead(dt: float) -> void:
	_look -= dt; _shut_for = _shut_for + dt if _shut else 0.0
	if _look > 0.0 or not awake: return
	_look = 0.3; var q := PhysicsShapeQueryParameters3D.new(); var b := BoxShape3D.new(); b.size = Vector3(1.7, 0.95, 1.1); q.shape = b; q.transform = global_transform * Transform3D(Basis(), Vector3(0, 1.1, -2.1)); q.collision_mask = 2
	var found := get_world_3d().direct_space_state.intersect_shape(q, 12).filter(func(h: Dictionary) -> bool: return h.collider is MillLength and h.collider.held)
	_shut = not found.is_empty(); shut_by = -1; shut_part = -1; var least := INF; var eye := q.transform.origin
	for h: Dictionary in found:
		var l: MillLength = h.collider; var at := l.nearest(h.shape, eye); if at.distance_to(eye) < least: least = at.distance_to(eye); shut_by = l.id; shut_part = h.shape; shut_at = at


## All the floor it covers, arms and all, in its own space: how far anyone is from that, with it turned by so much. Far over its head is far enough.
const COVERS := Rect2(-1.0, -2.2, 2.0, 3.8)
const ELBOW_ROOM := 0.60
## This near it, it draws its arms in.
const MINDS := 1.1
func _gap(p: Vector3, by := 0.0) -> float:
	var d := (Basis(Vector3.UP, rotation.y + by).inverse() * (p - position)); if absf(d.y) > 1.8: return INF
	var q := Vector2(d.x, d.z); return q.distance_to(q.clamp(COVERS.position, COVERS.end))
## Would it swing into somebody, that way round? It may always swing away from them.
func _sweeps(p: Vector3, way: float) -> bool:
	var now := _gap(p)
	for k in 4: var then := _gap(p, way * 0.09 * (k + 1)); if then < ELBOW_ROOM and then < now - 0.005: return true
	return now <= 0.0


func _blocked(player: Vector3, way: Vector3) -> bool: var d := player - position; return absf(d.y) < 1.8 and d.length() < 3.2 and Vector2(d.x, d.z).normalized().dot(Vector2(way.x, way.z)) > 0.45
## Two tons of it: a turn gathers, and slows again in time to end where it should. Radians a second, and a second each second.
const SWINGS := 0.85
const GATHERS := 1.7
var _swing := 0.0
var _swung := -1.0
func _face(p: Vector3, dt: float, mind := Vector3.INF) -> bool:
	var want := atan2(-(p.x - position.x), -(p.z - position.z)); var off := wrapf(want - rotation.y, -PI, PI); if _clock - _swung > dt * 2.5: _swing = 0.0
	if mind.is_finite() and absf(off) > 0.02 and _sweeps(mind, signf(off)): _swung = _clock; _swing = 0.0; return absf(off) < 0.12
	_swung = _clock; _swing = move_toward(_swing, signf(off) * minf(SWINGS, sqrt(2.0 * GATHERS * absf(off))), GATHERS * 1.5 * dt); rotation.y += clampf(_swing * dt, -absf(off), absf(off)); return absf(off) < 0.12


func _drive(player: Vector3, dt: float, close: float) -> bool:
	if _path.is_empty(): return true
	var to := _path[0] - position; to.y = 0.0
	if to.length() < close:
		if _path.size() == 1: return true
		_path.pop_front(); return false
	var facing := _face(_path[0], dt, player); var way := -global_basis.z
	if _blocked(player, way) or _shut: return false
	var off := absf(wrapf(atan2(-to.x, -to.z) - rotation.y, -PI, PI))
	if facing or off < 0.7: _speed = SPEED * (1.0 - off); position += way * _speed * dt
	return false


func _spring(at: float, speed: float, to: float, quick: float, loose: float, dt: float) -> Vector2:
	speed += ((to - at) * quick * quick - speed * 2.0 * loose * quick) * dt; return Vector2(at + speed * dt, speed)


func _bear(things: Dictionary, player: Vector3, dt: float) -> void:
	_lived = true; _clock += dt; var up := awake and _woke >= WAKING; var here := position; var gone := here - _was; var ahead := -global_basis.z; var ran := gone.dot(ahead) / dt; _was = here
	var turn := wrapf(rotation.y - _turned, -PI, PI) / dt; _turned = rotation.y; _turning = lerpf(_turning, turn, minf(1.0, dt * 6.0)); var push := clampf((ran - _ran) / dt, -9.0, 9.0); _ran = lerpf(_ran, ran, minf(1.0, dt * 9.0))
	if gone.length() > 2.0: _ran = 0.0; push = 0.0; _turning = 0.0
	# Wheels: each runs as fast as the ground under it, and the ends steer against each other.
	for k in model.wheels.size():
		var hub := model.steers[k]; model.wheels[k].rotation.x -= (_ran + _turning * hub.position.x) * dt / DroidModel.HUB; var steer := 0.0 if hub.position.z > 0.0 and hub.position.z < 1.0 else clampf(_turning * (0.42 if _ran >= -0.05 else -0.42), -0.5, 0.5) * (1.0 if hub.position.z < 0.0 else -0.7); hub.rotation.y = lerpf(hub.rotation.y, steer, minf(1.0, dt * 7.0))
	_wake_up(dt); _stoop(things, push, up, dt); _look_at(things, player, up, dt); _handle(things, player, up, dt); model.settle()


## Asleep there is one faint light, breathing. Given a cell the rest come up in turn.
func _wake_up(dt: float) -> void:
	if awake and _woke < WAKING: _woke += dt
	var step := 0
	if awake: step = 6 if _woke >= WAKING else int(_woke > 0.7) + int(_woke > 1.05) + int(_woke > 1.35 and not (_woke > 1.42 and _woke < 1.50)) + int(_woke > 1.6) + int(_woke > 2.0)
	if awake and resting and load_id < 0 and step == 6: step = 2
	if step != _lamps_are:
		_lamps_are = step; model.tail_lamps(step >= 1); model.body_lamps(step >= 2 and not (resting and step == 2)); model.light(step >= 3, model.ears[1], "beam"); model.light(step >= 4, model.ears[0], "beam"); model.light(step >= 5 or (resting and awake), model.eye, "window")
	var glow := 0.25 + 0.75 * pow(maxf(0.0, sin(_clock * 0.95)), 3.0) if not awake else (2.0 if _woke > 0.7 else 2.2 * float(fmod(_woke, 0.23) < 0.12)); model.light(true, model.pulse, "lamp"); (model.pulse.get_surface_override_material(model.pulse.mesh.get_surface_count() - 1) as StandardMaterial3D).emission_energy_multiplier = glow
	_beam.light_energy = move_toward(_beam.light_energy, 2.4 if step >= 4 else 0.0, dt * 6.0)


## The body on its springs: it squats to a stop, leans out of a turn, sinks under a load, slumps asleep.
func _stoop(things: Dictionary, push: float, up: bool, dt: float) -> void:
	var i: MillItem = things.get(load_id); _weight = lerpf(_weight, clampf((i.mass if i != null else 0.0) / 60.0 * smoothstep(0.42, 0.6, _pick) + bed.size() * 0.2, 0.0, 1.0), minf(1.0, dt * 9.0)); var asleep := not awake or _woke < 2.1; var low := asleep or (resting and load_id < 0)
	var want := Vector3(-0.055 if asleep else (-0.035 if low else 0.012), -0.035 if asleep else 0.0, 0.0); var bow := smoothstep(0.0, 0.25, _pick) * smoothstep(0.75, 0.5, _pick) if load_id >= 0 else 0.0
	want += Vector3(-0.030 * _weight - 0.030 * bow, -0.030 * _weight - 0.045 * bow + clampf(push * 0.010, -0.05, 0.05), clampf(_turning * maxf(0.25, absf(_ran)) * 0.045, -0.06, 0.06))
	if up: want += Vector3(sin(_clock * 1.3) * 0.004, 0, sin(_clock * 5.1) * 0.006 * absf(_ran)) + Vector3(sin(_clock * 23.0), sin(_clock * 19.0), 0) * 0.0012
	for axis in 3: var r: Variant = _spring(_sits[axis], _sinking[axis], want[axis], 7.5, 0.30 if up else 0.42, dt); _sits[axis] = clampf(r.x, -0.09, 0.09); _sinking[axis] = r.y
	model.rig.position.y = _sits.x; model.rig.rotation = Vector3(_sits.y, 0, _sits.z)


## The head goes to what matters: its work, whoever is near, or the way ahead. The eye gets there first.
func _look_at(things: Dictionary, player: Vector3, up: bool, dt: float) -> void:
	var want := Vector2(sin(_clock * 0.5) * 0.35, -0.10 + sin(_clock * 0.33) * 0.05); var perk := 0.10; var near := player.distance_to(position) < 6.0; var seen := false
	if not up:
		want = Vector2(0.18, -0.42); perk = -0.75
		if awake:
			perk = -0.75 if _woke < 1.4 else 0.25
			if _woke > 3.5: want = _toward(player + Vector3(0, 1.1, 0)); seen = true
			elif _woke > 2.9: want = Vector2(-0.75, 0.05)
			elif _woke > 2.3: want = Vector2(0.75, 0.08)
			elif _woke > 1.9: want = Vector2(0.0, 0.12)
	elif resting and load_id < 0: want = Vector2(0.10, -0.30); perk = -0.35
	else:
		_glance -= dt
		if _glance < 0.0: _glance = randf_range(5.0, 10.0)
		var i: MillItem = things.get(load_id if load_id >= 0 else _goal)
		if i != null and (load_id >= 0 and _pick < 1.0 or state == "fetch" and _path.size() <= 1): want = _toward(i.global_position); perk = 0.0
		elif i != null and load_id >= 0: want = _toward(i.global_position) * Vector2(1, 0.4) + Vector2(sin(_clock * 0.8) * 0.4, 0)
		# What it cannot get by it looks at, and now and then at whoever might do something about it.
		if _shut: want = _toward(shut_at); perk = 0.0
		if near and (_blocked(player, ahead_of()) or (_glance < 1.7 and _pick >= 1.0)): want = _toward(player + Vector3(0, 1.1, 0)); seen = true; perk = 0.35
	want = Vector2(clampf(want.x, -1.15, 1.15), clampf(want.y, -0.55, 0.45))
	for axis in 2: var r: Variant = _spring(_head[axis], _heading[axis], want[axis], 5.5 if up or _woke > 1.8 else 3.0, 0.62, dt); _head[axis] = r.x; _heading[axis] = r.y
	# A tilt of the head for company.
	var tilt := 0.13 * float(seen) * signf(want.x + 0.01); model.head.rotation = Vector3(_head.y - _sits.y * 0.8, _head.x, lerpf(model.head.rotation.z, tilt - _sits.z * 0.8, minf(1.0, dt * 4.0)))
	var lead := clampf((want.x - _head.x) * 0.16 + want.x * 0.03, -0.085, 0.085); model.eye.position.x = lerpf(model.eye.position.x, -lead, minf(1.0, dt * 14.0)); _blink -= dt
	if _blink < -0.13: _blink = randf_range(2.5, 6.5) if randf() > 0.25 else 0.12
	var open := 0.12 if _blink < 0.0 and up else 1.0; if awake and not up: open = smoothstep(2.0, 2.5, _woke) * (0.1 if _woke > 2.7 and _woke < 2.8 else 1.0)
	model.eye.scale.y = lerpf(model.eye.scale.y, clampf(open if not (resting and up and load_id < 0) else 0.35, 0.1, 1.0), minf(1.0, dt * 30.0))
	for k in 2: _ear[k] = lerpf(_ear[k], perk + (0.10 * sin(_clock * 2.1 + k * 2.0) if up else 0.0), minf(1.0, dt * (7.0 if k == 0 else 5.0))); model.ears[k].rotation.z = _ear[k] * (-1.0 if k == 0 else 1.0)


## Be found somewhere on its rounds, by somebody who has not been looking.
func turn_up() -> void:
	if not awake or resting or load_id >= 0 or not bed.is_empty(): return
	position = NODES[randi_range(0, 11)]; rotation.y = randf() * TAU; state = "idle"; _wait = 0.5; _path.clear(); reset_physics_interpolation()


func ahead_of() -> Vector3: return -global_basis.z
## Yaw and pitch of the head to face a place in the hall.
func _toward(p: Vector3) -> Vector2:
	var d := (global_transform * model.rig.transform).affine_inverse() * p - model.head.position - Vector3(0, 0.3, 0); return Vector2(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))


func _grasp(i: MillItem) -> void: _pick = 0.0; _squaring = 2.5; _from = i.global_transform; _feel_sides(i)


## Where each hand will go, found by feeling in from the sides.
func _feel_sides(i: MillItem) -> void:
	var mesh := i.model.mesh
	if not MillArms._solid.has(mesh): MillArms._solid[mesh] = mesh.generate_triangle_mesh()
	var solid_: TriangleMesh = MillArms._solid[mesh]; var box := mesh.get_aabb(); _middle = box.get_center(); var into := (global_basis.inverse() * i.global_basis).orthonormalized().inverse(); _deep = 0.0
	for c in 8: _deep = maxf(_deep, (into.inverse() * (box.get_endpoint(c) - _middle)).z)
	for k in 2:
		var side := into * Vector3(-1.0 if k == 0 else 1.0, 0, 0); _holds[k] = _middle + side * minf(0.3, box.size.length() * 0.3)
		for high: float in [0.0, 0.06, -0.06, 0.14, -0.14]:
			var hit := solid_.intersect_ray(_middle + side * 3.0 + into * Vector3(0, high, 0.02), -side)
			if not hit.is_empty(): _holds[k] = hit.position; break


## Before it reaches it stands off: the thing has to lie before it, within the arms' reach and not under its wheels.
func _square_up(i: MillItem, player: Vector3, dt: float) -> bool:
	if _squaring <= 0.0: return true
	_squaring -= dt; var middle := i.global_transform * _middle; var to := middle - position; to.y = 0.0; var ahead := ahead_of()
	if to.length() > 0.5 and to.dot(ahead) > 0.0: _face(middle, dt, player)
	var near := 1.55 + _deep * 0.6 - to.dot(ahead)
	if near > 0.05 and not _blocked(player, -ahead): _speed = -minf(1.0, near * 2.5 + 0.2); position += ahead * _speed * dt
	elif absf(to.normalized().dot(global_basis.x)) < 0.14 or near > 0.05: _squaring = 0.0
	if _squaring <= 0.0: _feel_sides(i)
	return false


## Where a load is borne: against its chest, or up over the lip of the grinder.
func _bears() -> Transform3D: return model.rig.transform * Transform3D(Basis.IDENTITY, Vector3(0, lerpf(0.75, 2.2, _lift), -maxf(1.75, 1.50 + _deep)) - _middle * Vector3(1, 0, 1))


func _handle(things: Dictionary, player: Vector3, up: bool, dt: float) -> void:
	var i: MillItem = things.get(load_id)
	if i != null:
		# Down to it, close, and only then up: the thing itself never moves until it is held.
		if _squaring <= 0.0: _pick = minf(1.0, _pick + dt / PICKING)
		var t := smoothstep(0.50, 1.0, _pick); var to := global_transform * _bears()
		if t < 1.0: to = _from.interpolate_with(to, t); to.origin.y += sin(t * PI) * 0.08
		if state == "load" and _pick >= 1.0 and not _told and not _slot.is_empty(): to = global_transform * model.rig.transform * _thrown(model.rig.transform.affine_inverse() * _bears())
		if not _told: i.stand(to)
	if state == "load" and _toss > LETS_GO: i = null
	var into := (global_transform * model.rig.transform).affine_inverse()
	for k in 2:
		var s := -1.0 if k == 0 else 1.0; var h := _hands[k]; var want := Vector3(s * 0.72, 0.46 + sin(_clock * 1.2 + k) * 0.012, -1.78); var way := Vector3(-s * 0.15, -0.85, -0.5); var shut := 0.55; var quick := 6.0; var loose := 0.62
		if not up and (not awake or _woke < 2.2): want = Vector3(s * 0.74, 0.20, -1.62); way = Vector3(0, -1, -0.35); shut = 0.35
		elif not up and _woke > 2.2 and _woke < 3.0: want = Vector3(s * 0.95, 0.75, -1.85); way = Vector3(-s * 0.1, -0.1, -1); shut = 0.0
		elif resting and load_id < 0: want = Vector3(s * 0.72, 0.30, -1.66); way = Vector3(0, -1, -0.25)
		elif i != null:
			var spot := into * i.global_transform * _holds[k]; way = Vector3(-s * 0.75, -0.25 if _pick > 0.6 else -0.6, -0.55).normalized(); var clear := 0.30 * smoothstep(0.32, 0.18, _pick); want = spot - way * (clear - 0.02); shut = 0.0 if _pick < 0.34 else 0.62; quick = 7.5; loose = 0.8
			if _pick == 0.0: want = Vector3(s * 0.85, 0.75, -1.80); way = Vector3(-s * 0.1, -0.45, -0.9)
			if _pick > 0.42: h.at = (h.at as Vector3).lerp(want, minf(1.0, smoothstep(0.42, 0.5, _pick) * dt * 60.0)); h.speed = Vector3.ZERO
		elif state == "load": want = Vector3(s * 0.62, 1.95, -0.95); way = Vector3(-s * 0.2, 0.75, 0.6); shut = 0.0; quick = 9.0
		elif up and state != "back" and _gap(player) < MINDS and to_local(player).z < -0.4: want = Vector3(s * 0.66, 1.30, -1.22); way = Vector3(-s * 0.1, -0.55, -0.8); quick = 7.0; loose = 0.9  # drawn in, for whoever stands there
		elif state == "back": want = Vector3(s * 1.05, 1.75, -1.75); way = Vector3(-s * 0.3, -0.2, -1); shut = -0.1
		elif _speed != 0.0 and state != "tip": want += Vector3(0, 0.02 * sin(_clock * 6.0 + k * PI), -0.03 * _ran * 0.5)
		for n in 2: h.speed += ((want - h.at) * quick * quick - h.speed * 2.0 * loose * quick) * dt * 0.5; h.at += h.speed * dt * 0.5
		h.way = (h.way as Vector3).lerp(way, minf(1.0, dt * 7.0)).normalized(); h.shut = lerpf(h.shut, shut, minf(1.0, dt * 9.0)); model.reach(k, h.at, h.way, h.shut)
