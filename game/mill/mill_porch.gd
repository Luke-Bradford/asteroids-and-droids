class_name MillPorch
extends Node3D
## The crew's own lock as it is seen, heard and bumped into: the room, its two doors, every wheel, and what stands in the way of them.
## How far it is wound is MillLock's business.

## The room's floor, from the garden's wall to the hull, and the way through at either end of it.
const AT := Vector3(14.4, 0, 115.5)
const ROOM := AABB(Vector3(14.9, -0.5, 114.0), Vector3(5.9, 3.3, 3.0))
const DOORS: Array[float] = [21.10, 14.60]
const WIDE := 2.10
const TALL := 2.50
## How far a door goes along to be out of the way.
const SLIDES := 2.32
## Whole turns of a wheel from door to door, and for the great door from shut to open.
const TURNS := 6.0
const GREAT := 16.0
## Where the gear stands that draws the great door, how wide it is, how far each leaf goes, and where the back of the door is.
const DRIVEN := Vector3(5.6, 1.06, 97.60)
const PITCH := 0.26
const OPENS := 4.3
const BACK := 97.05
## The length of deck that is not there.
const GAP := AABB(Vector3(21.7, -8, 80.5), Vector3(12, 14, 8))
## Where the lock lets its air out, beside the way in.
const VENT := Vector3(22.75, 0.34, 113.75)

var game: MillGame
var _doors: Array[AnimatableBody3D] = []
var _wheels: Array[Node3D] = []
var _backs: Array[Node3D] = []
var _gears: Array[Node3D] = []
var _was := 0.0
var _was_open := 0.0
var _clicked: Array[int] = [0, 0]
var _breath: GPUParticles3D
var _hiss := 0.0


func setup(g: MillGame) -> void:
	game = g; _was = g.sim.lock.wound; _was_open = g.sim.open; var room := _put("LockRoom", AT, 0.0, false); MillSolid.like(room); MillSolid.box(self, Vector3(8.6, 0.6, 3.2), Vector3(18.4, -0.3, AT.z)); _light_up(room)
	for x in DOORS:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_mask = 0; b.collision_layer = 1; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.18, TALL + 0.16, WIDE + 0.24); c.shape = s; c.position.y = TALL * 0.5 + 0.06; b.add_child(c); b.position = Vector3(x, 0, AT.z); add_child(b); _put("LockDoor", Vector3.ZERO, 0.0, true).reparent(b, false); _doors.append(b)
	for k in MillLock.WHEELS.size():
		if k >= MillTender.WHEEL: continue
		var at: Vector3 = MillLock.WHEELS[k][0]; var yaw: float = MillLock.WHEELS[k][1]; MillSolid.like(_put("Windlass", at, yaw)); var hub := Node3D.new(); hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(k)).translated_local(Vector3(0, 0, -0.03)); add_child(hub); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(hub, false); _wheels.append(hub)
	for s: float in [1.0, -1.0]:
		var leaf := _put("LeafBack", Vector3(0, 0, BACK), 0.0, true); leaf.scale.x = s; _backs.append(leaf); MillSolid.like(_put("Winch", Vector3(s * DRIVEN.x, 0, MillLock.WHEELS[4][0].z))); _gears.append(_put("Pinion", DRIVEN * Vector3(s, 1, 1), 0.0, true))
	_breath = g.rock._dust.duplicate() as GPUParticles3D; var m := (_breath.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = Vector3.RIGHT; m.spread = 13.0; m.initial_velocity_min = 2.0; m.initial_velocity_max = 6.0; m.scale_min = 0.8; m.scale_max = 3.0; _breath.process_material = m; _breath.one_shot = false; _breath.position = VENT; add_child(_breath); _show()


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D:
	var m := game.view.hall.put(name, at, yaw, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(self, false); return m


## The strips down both sides of the room burn with the lamps of the garden it opens off.
func _light_up(room: MeshInstance3D) -> void:
	if not Commons.baked(): return
	var crew := game.view.crew
	for k in room.mesh.get_surface_count(): if room.mesh.surface_get_material(k).resource_name == "strip": crew._of("commons").lamps.append([room, k, "strip"]); room.set_surface_override_material(k, Hall.lamp("strip", crew._of("commons").on, Commons.WARM))
	for x: float in [2.0, 4.9]:
		var l := SpotLight3D.new(); l.position = AT + Vector3(x, 2.62, 0) - crew.position; l.rotation.x = -PI / 2; l.spot_angle = 72; l.spot_angle_attenuation = 0.6; l.shadow_blur = 2.0; l.spot_range = 5.0; l.light_color = Commons.WARM[0]; l.light_energy = 2.4; l.light_specular = 0.3; l.shadow_blur = Hall.SOFT; l.shadow_enabled = true; l.visible = crew._of("commons").on
		crew.group = "commons"; crew.hang(l); crew.group = ""


## How far round a wheel has been wound, in turns, the way it is wound to open its own door.
func round_of(k: int) -> float: var to: int = MillLock.WHEELS[k][2]; return game.sim.open * GREAT if to == 0 else game.sim.lock.wound * to * TURNS * 0.5
## The rim of a wheel, for whoever winds it: its middle, square on to them however far round it is.
func rim(k: int) -> Transform3D: return Transform3D(Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[k][1])), MillLock.grip(k))


## In the room between the doors.
static func within(p: Vector3) -> bool: return ROOM.has_point(p)
## Aboard, among what the crew kept for themselves, and not out along the hull beside it.
static func aboard(p: Vector3) -> bool: return p.x < MillRock.OUT_X
## How little air there is to hear by, 0 to 1, for an ear in the room.
func thin(p: Vector3) -> float: return 1.0 - game.sim.lock.air() if within(p) else 0.0


func step(_dt: float) -> void:
	var sim := game.sim
	for k in 2: sim.lock.blocked[k] = _in_the_way(DOORS[k])
	var p := game.body.position; if GAP.has_point(p) and not sim.flags.has("gap"): sim.flags.gap = true
	if within(p) and not sim.flags.has("crewlock"): sim.flags.crewlock = true
	for k in 2: _doors[k].position.z = AT.z - SLIDES * (sim.lock.outer() if k == 0 else sim.lock.inner())


func _in_the_way(x: float) -> bool:
	var here := func(p: Vector3, wide: float) -> bool: return absf(p.x - x) < 0.14 + wide and absf(p.z - AT.z) < WIDE * 0.5 + 0.1 and p.y > -0.5 and p.y < TALL
	if game.folk().any(func(f: Dictionary) -> bool: return here.call(f.at, 0.34)): return true
	return game.things.values().any(func(t: MillItem) -> bool: return game.sim.items[t.id].where == "world" and here.call(t.position, t.size * 0.4))


func _show() -> void:
	for k in _wheels.size(): _wheels[k].basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[k][1])) * Basis(Vector3.BACK, -round_of(k) * TAU)
	var gone := game.sim.open * OPENS; for k in 2: var s := 1.0 if k == 0 else -1.0; _backs[k].position.x = s * gone; _gears[k].rotation.y = -s * gone / PITCH


func show_as(dt: float) -> void:
	var now := game.sim.lock.wound; _breath.emitting = false; _hiss -= dt
	if now != _was:
		# A pawl drops with every sixth of a turn.
		_tick(0, floori(now * TURNS * 3.0), _nearest())
		if absf(now) < MillLock.SHUT: _breath.emitting = now < _was; if _hiss <= 0.0: _hiss = 0.4; game.air.at("steam", Vector3(17.8, 0.2, AT.z), 0.15 + 0.6 * game.sim.lock.air(), 0.7 if now < _was else 1.15, 10.0)
		for k in 2:
			var way := -1.0 if k == 0 else 1.0; var here := Vector3(DOORS[k], 1.2, AT.z)
			if (_was * way > MillLock.SHUT) != (now * way > MillLock.SHUT): game.air.at("thump", here, 0.7, 0.9 if now * way > MillLock.SHUT else 0.7, 14.0); game.air.tremor = maxf(game.air.tremor, 0.08)
			if now == way: game.air.at("clank2", here - Vector3(0, 0, 1.2), 0.6, 0.6, 12.0)
		# One wheel works both: it has the one door shut before it opens the other, and whoever winds it hears only a thump behind them.
		if _was > MillLock.SHUT and now <= MillLock.SHUT and game.winding >= 0 and not game.sim.flags.has("told_lock"): game.sim.flags.told_lock = true; game.hud.tell("The inner door is shut. Wind on, and the air goes, and then the outer one opens.")
		_was = now; _show()
	if game.sim.open != _was_open:
		if not game.sim.on.blast: _tick(1, floori(game.sim.open * GREAT * 6.0), MillLock.grip(4))
		_was_open = game.sim.open; _show()


func _tick(which: int, n: int, at: Vector3) -> void: if n != _clicked[which]: _clicked[which] = n; game.air.at("click", at, 0.35, 0.5, 6.0)


## The lock's wheel whoever is listening is nearest to.
func _nearest() -> Vector3:
	var ear := game.camera.position; var best := MillLock.grip(0)
	for k in 4: if MillLock.grip(k).distance_to(ear) < best.distance_to(ear): best = MillLock.grip(k)
	return best
