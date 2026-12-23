class_name MillReclaim
extends Node3D
## A reclaim bay: a belt at floor level, a shredder it runs into, and a line to the silos.
## Whatever lies on the belt waits its turn there, so the belt is the queue.
## Items travel towards +z. The aisle is on the +x side.

signal bitten(item: MillItem)
signal eaten(id: int)

const TOP := 0.35
const START := -8.4
const CURTAIN := -2.25
const SLAT := 0.2
const PACE := 0.7
## The curtain keeps droids out. Nothing else is on this layer.
const KEEP_OUT := 16

var id := ""
## What it has hold of, or -1, and what is on the belt behind that.
var eating := -1
var waiting: Array[int] = []
var moving := false
var _done := 0.0
var _belt: StaticBody3D
var _lip: StaticBody3D
var _slats: Node3D
var _flaps: Array[Node3D] = []
var _rotors: Array[Node3D] = []
var _run := 0.0


func build(hall: MillHall, name_: String) -> MeshInstance3D:
	id = name_; position = MillMap.MACHINES[id].at; var shell := hall.put("Shredder", position); hall.put("ReclaimBelt", position); _slats = hall.put("BeltTop", position, 0, true)
	for k in 6: var f := hall.put("Flap", position + Vector3((k - 2.5) * 0.48, 2.45, CURTAIN), 0, true); _flaps.append(f)
	for k in 2: _rotors.append(hall.put("Rotor", position + Vector3(0, 1.05, 0.05 + k * 0.95), 0, true)); _rotors[-1].rotation.x = k * 0.5
	if id == "grinder": hall.put("Silos", MillMap.SILOS); hall.put("FeedPipe", position)
	else: hall.put("WallPipe", position)
	_solid(); return shell


func _solid() -> void:
	_belt = MillSolid.box(self, Vector3(2.62, 0.3, 7.6), Vector3(0, TOP - 0.15, -3.6)); var grip := PhysicsMaterial.new(); grip.friction = 0.9; _belt.physics_material_override = grip
	var run := Vector2(1.0, TOP); _lip = MillSolid.box(self, Vector3(2.62, 0.2, run.length() + 0.04), Vector3(0, TOP * 0.5 - 0.1, START + 0.5), Vector3(-atan2(run.y, run.x), 0, 0))
	MillSolid.box(self, Vector3(0.14, 0.9, 5.3), Vector3(-1.38, 0.4, -4.8)); MillSolid.box(self, Vector3(0.14, TOP + 0.12, 5.3), Vector3(1.38, (TOP + 0.12) * 0.5, -4.8))
	var keep := MillSolid.box(self, Vector3(3.0, 2.2, 0.2), Vector3(0, TOP + 1.1, CURTAIN + 0.1)); keep.collision_layer = KEEP_OUT


## Where on it something is: across, up, along.
func _along(t: MillItem) -> Vector3: return t.to_global(t.center_of_mass) - position
func holds(p: Vector3) -> bool: var q := p - position; return absf(q.x) < 1.5 and q.z > START - 0.2 and q.z < 2.0 and q.y > 0.0 and q.y < 3.0
## Room to put something down on the near end.
func room(things: Dictionary) -> bool: return waiting.all(func(n: int) -> bool: return not things.has(n) or _along(things[n]).z > -4.4)


func step(things: Dictionary, sim: MillSim, dt: float) -> void:
	waiting.clear(); var first := INF; var next := -1
	for n: int in things:
		var t: MillItem = things[n]; if n == eating or t.freeze or not holds(t.to_global(t.center_of_mass)): continue
		var p := _along(t); if p.y < TOP or p.z < START + 0.3: continue
		waiting.append(n)
		if not t.carried and CURTAIN - p.z < first: first = CURTAIN - p.z; next = n
	waiting.sort_custom(func(a: int, b: int) -> bool: return _along(things[a]).z > _along(things[b]).z)
	# Something is in its teeth: the belt brings up the next as far as the curtain, and waits.
	var on := sim.working(id); moving = on and next >= 0 and (eating < 0 or first > (things[next] as MillItem).size + 0.25); var pace := PACE * (sim.pace(id) if on else 0.0)
	# The lip has driven rollers in it, or a heavy thing would hang half on.
	_belt.constant_linear_velocity = Vector3(0, 0, pace) if moving else Vector3.ZERO; _lip.constant_linear_velocity = Vector3(0, TOP, 1.0) * pace if moving else Vector3.ZERO
	if moving:
		_run = fposmod(_run + pace * dt, SLAT)
		for n in waiting: (things[n] as MillItem).sleeping = false
	if on and eating < 0 and next >= 0 and first < 0.15: eating = next; _done = 0.0; var t: MillItem = things[next]; t.stand(t.transform); bitten.emit(t)
	if eating >= 0 and not things.has(eating): eating = -1
	if on and eating >= 0:
		var t: MillItem = things[eating]; var takes := 1.4 + t.mass / 22.0; _done += dt * sim.pace(id); var p := _along(t)
		t.position += Vector3(-p.x * 0.6, (0.95 - p.y) * 0.8, (0.45 - p.z) / maxf(0.3, takes - _done)) * dt; t.rotation += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * dt * 1.8
		t.model.position = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.012; t.model.scale = Vector3.ONE * clampf((takes - _done) / takes * 1.8, 0.05, 1.0)
		if _done >= takes: var gone := eating; eating = -1; eaten.emit(gone)


## What moves on it, each drawn frame.
func show_as(sim: MillSim, things: Dictionary, dt: float) -> void:
	_slats.position.z = position.z + _run
	if sim.working(id): for k in 2: _rotors[k].rotation.x += dt * (1.7 if k == 0 else -1.7) * sim.pace(id) * (0.55 if eating >= 0 else 1.0)
	for k in _flaps.size():
		var push := 0.0; var x := (k - 2.5) * 0.48
		for n: int in waiting + ([eating] if eating >= 0 else []):
			if not things.has(n): continue
			var t: MillItem = things[n]; var p := _along(t); if absf(p.x - x) < t.size * 0.75 + 0.2: push = maxf(push, clampf(1.0 - absf(p.z - CURTAIN - 0.35) / (t.size + 0.35), 0.0, 1.0) * minf(1.0, t.size * 1.6))
		_flaps[k].rotation.x = lerpf(_flaps[k].rotation.x, -push * 1.05, minf(1.0, dt * (9.0 if push > 0.0 else 3.5)))
