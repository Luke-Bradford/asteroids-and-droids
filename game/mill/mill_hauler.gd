class_name MillHauler
extends Node3D
## H-4. Asleep until it is given a cell. Then it clears the hall by itself: finds scrap, carries it
## to the nearest bay that is running and sets it down on the belt. It keeps to the aisles and waits for anyone standing in them.

const NODES: Array[Vector3] = [Vector3(-9.6, 0, 13.6), Vector3(-9.6, 0, 21.0), Vector3(-10.5, 0, 18.8), Vector3(-10.5, 0, 71.8), Vector3(-9.6, 0, 30.0), Vector3(-10.4, 0, 38.0), Vector3(-10.2, 0, 50.0), Vector3(-9.8, 0, 60.0), Vector3(-9.8, 0, 72.0), Vector3(-9.6, 0, 84.0), Vector3(-3.0, 0, 90.6), Vector3(7.0, 0, 90.6), Vector3(0.0, 0, 14.6), Vector3(8.0, 0, 15.0), Vector3(14.0, 0, 20.0), Vector3(14.6, 0, 29.0), Vector3(13.8, 0, 39.0), Vector3(-1.0, 0, 41.6)]
const LINKS: Array = [[0, 1], [0, 2], [3, 8], [1, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 9], [9, 10], [10, 11], [0, 12], [12, 13], [13, 14], [14, 15], [15, 16], [5, 17], [1, 2]]
const SPEED := 2.0
## Where it stands to load each bay's belt.
const DOCKS: Array[int] = [2, 3]

var model: DroidModel
var solid := AnimatableBody3D.new()
var awake := false:
	set(on): awake = on; if model != null: model.wake(on)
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


func setup(at: Vector3, yaw: float) -> void:
	model = DroidModel.make("hauler"); add_child(model); position = at; rotation.y = yaw; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(1.8, 1.3, 2.7); c.shape = s; c.position = Vector3(0, 0.85, 0.1); solid.add_child(c); solid.sync_to_physics = false; solid.collision_layer = 1; solid.collision_mask = 0; solid.set_meta("machine", "hauler"); add_child(solid); model.wake(false)


static func nearest(p: Vector3) -> int:
	var best := 0
	for k in NODES.size():
		if NODES[k].distance_squared_to(p) < NODES[best].distance_squared_to(p): best = k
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


func _look_for(things: Dictionary, bays: Array[MillReclaim], busy: int) -> int:
	var best := -1; var score := 60.0
	for id: int in things:
		var i: MillItem = things[id]
		if i.freeze or i.carried or id == busy or not (i.kind.begins_with("Junk") or i.kind.begins_with("Skip")) or i.position.y > 1.6 or i.position.z > 95.0 or bays.any(func(b: MillReclaim) -> bool: return b.holds(i.position)): continue
		var n := NODES[nearest(i.position)]; if Vector2(n.x - i.position.x, n.z - i.position.z).length() > 5.5: continue
		var far := i.position.distance_to(position); if far < score: score = far; best = id
	return best


## The bay to take things to: the nearest that runs, or else the nearest.
func _choose(bays: Array[MillReclaim], sim: MillSim) -> int:
	var best := 0; var score := INF
	for k in bays.size(): var far := position.distance_to(bays[k].position) + (0.0 if sim.working(bays[k].id) else 1000.0); if far < score: score = far; best = k
	return best


## One step of its day.
func follow(things: Dictionary, bays: Array[MillReclaim], sim: MillSim, carrying: int, player: Vector3, dt: float) -> void:
	moves = lerpf(moves, _speed / SPEED, minf(1.0, dt * 5.0))
	for w in model.wheels: w.rotation.x -= _speed * dt / 0.42
	model.head.rotation.y = lerpf(model.head.rotation.y, sin(Time.get_ticks_msec() * 0.0007) * 0.6 if awake else 0.0, dt * 2.0); model.head.rotation.x = lerpf(model.head.rotation.x, 0.0 if awake else -0.5, dt * 2.0)
	for k in model.arms.size(): var a := model.arms[k]; (a.upper as Node3D).rotation.x = lerpf(-0.35, 0.55, _lift); (a.fore as Node3D).rotation.x = lerpf(-0.7, 0.1, _lift)
	_speed = 0.0
	if load_id >= 0:
		if not things.has(load_id): load_id = -1; state = "idle"
		else: (things[load_id] as MillItem).stand(global_transform * Transform3D(Basis.IDENTITY, Vector3(0, lerpf(0.75, 2.2, _lift), -1.75)))
	if not awake or (resting and load_id < 0): return
	match state:
		"idle":
			_lift = move_toward(_lift, 0.0, dt); _wait -= dt
			if _wait <= 0.0:
				_wait = 2.0; _goal = _look_for(things, bays, carrying)
				if _goal >= 0: var to: Vector3 = (things[_goal] as Node3D).position; _path = route(nearest(position), nearest(to)); to.y = 0.0; _path.append(to); state = "fetch"
		"fetch":
			var i: MillItem = things.get(_goal)
			if i == null or i.freeze or i.carried: state = "idle"; return
			if _path.size() == 1: _path[0] = Vector3(i.position.x, 0, i.position.z)
			if _drive(player, dt, 1.9 if _path.size() == 1 else 0.6): load_id = _goal; i.stand(i.transform); state = "bring"; _bay = _choose(bays, sim); _path = route(nearest(position), DOCKS[_bay])
		"bring":
			_lift = move_toward(_lift, 0.45, dt * 0.5)
			if _drive(player, dt, 0.25):
				# It waits for a clear end of belt, then sets the thing down and lets go.
				if not _face(Vector3(-20, 0, position.z), dt) or _lift < 0.45 or not bays[_bay].room(things): return
				var t: MillItem = things[load_id]; load_id = -1; t.loose(); t.linear_velocity = Vector3.ZERO; state = "back"; _wait = 1.0
		"back":
			_wait -= dt; if _wait <= 0.0: state = "leave"
		"leave":
			_lift = move_toward(_lift, 0.0, dt); var way := global_basis.z; _speed = -SPEED * 0.5; _away += SPEED * 0.5 * dt
			if _blocked(player, way): _speed = 0.0; _away -= SPEED * 0.5 * dt
			else: position += way * SPEED * 0.5 * dt
			if _away > 1.0: _away = 0.0; state = "idle"; _wait = 0.0


func _blocked(player: Vector3, way: Vector3) -> bool: var d := player - position; return absf(d.y) < 1.8 and d.length() < 3.2 and Vector2(d.x, d.z).normalized().dot(Vector2(way.x, way.z)) > 0.45
func _face(p: Vector3, dt: float) -> bool: var want := atan2(-(p.x - position.x), -(p.z - position.z)); var off := wrapf(want - rotation.y, -PI, PI); rotation.y += clampf(off, -dt * 1.3, dt * 1.3); return absf(off) < 0.12


func _drive(player: Vector3, dt: float, close: float) -> bool:
	if _path.is_empty(): return true
	var to := _path[0] - position; to.y = 0.0
	if to.length() < close:
		if _path.size() == 1: return true
		_path.pop_front(); return false
	var facing := _face(_path[0], dt); var way := -global_basis.z
	if _blocked(player, way): return false
	var off := absf(wrapf(atan2(-to.x, -to.z) - rotation.y, -PI, PI))
	if facing or off < 0.7: _speed = SPEED * (1.0 - off); position += way * _speed * dt
	return false
