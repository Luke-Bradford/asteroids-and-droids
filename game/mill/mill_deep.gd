class_name MillDeep
extends Node3D
## The wheel room under the garden as it is seen, heard and bumped into: the length of floor that runs back, the stair, the wheels in
## their pits and the great switch. What is so of them is MillWheels' business.

const PATH := "res://assets/models/wheels/wheels.glb"
## The room itself and the machines in it have skins of their own: tools/blender/wheel_room.py. What there is only the wheel and the hatch of stays above.
const ROOM := "wheel_room"
## What of the room's walls is worth bumping into; behind it there is plain hull.
const HARD: Array[String] = ["frame", "skin_pale", "skin_white", "cast", "alu", "steel", "tag_yellow", "pipe", "lagging", "shadow"]
## Where the stair comes up into the garden, and how wide and how long the hole is.
const WAY := Vector3(7.7, 0, 150.5)
const WIDE := 2.2
const LONG := 5.0
## The floor drops this far first, in this part of the winding, and then runs back under the rest.
const DROPS := 0.27
const FIRST := 0.12
const TURNS: Array[float] = [7.0, 4.0, 4.0, 4.0]
## How fast the wheels go when they are full, radians a second, and how fast they are shown going. Past that an eye only sees them go.
const FASTEST := 275.0
const SHOWN := 13.0
## How the great switch's arm lies when it is out: over towards whoever threw it.
const OUT := 1.15
const PIVOT := Vector3(0, 1.00, 0.66)
const GROUP := "wheels"
## From how far off any of it is worth drawing.
const SEEN := 30.0
## The line a stop is drawn up, from its foot where it goes into the lid, and how far. As in wheels.py.
const SEAT := Vector3(0, 0.34, -0.97)
const STEEP := 63.0
const DRAWN := 0.44

var game: MillGame
var _leaf := AnimatableBody3D.new()
var _hubs: Array[Node3D] = []
var _wheels: Array[MeshInstance3D] = []
var _glows: Array[SpotLight3D] = []
var _songs: Array[AudioStreamPlayer3D] = []
var _arm: MeshInstance3D
var _went: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _clicked: Array[int] = [0, 0, 0, 0]
var _parts: Array[Node3D] = []
var _room: Fitted
var _lit := Node3D.new()
var _bars: Array[MeshInstance3D] = []


static func fitted() -> Fitted: return Fitted.new(ROOM)


func setup(g: MillGame) -> void:
	game = g; var hall := g.view.hall; var was := hall.filth; hall.filth = 0.45; hall.group = GROUP
	_room = hall.fitted.WheelWalls; MillSolid.some(_put("WheelWalls", MillWheels.AT), HARD); MillSolid.some(_put("WheelFloor", MillWheels.AT), HARD); _put("WheelOver", MillWheels.AT); _put("WheelFit", MillWheels.AT).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; _put("WheelStair", MillWheels.AT)
	_lit.position = MillWheels.AT; add_child(_lit); _room.light_up(_lit, AABB(Vector3(-7.4, -0.8, -10.1), Vector3(14.8, 9.7, 20.2))); _lights()
	for k in 3:
		var at := MillWheels.PITS[k]; hall.group = GROUP; var lid := _put("PitLid", at); _pane(lid); MillSolid.like(lid); hall.group = ""; hall.filth = 0.0; _wheels.append(_put("GreatWheel", at, 0.0, true)); hall.filth = 0.45
		var l := SpotLight3D.new(); l.position = at + Vector3(0, -1.35, 0); l.rotation_degrees.x = 90; l.spot_angle = 68; l.spot_range = 10.0; l.spot_attenuation = 0.8; l.light_color = Color(0.72, 0.88, 1.0); l.light_energy = 0.0; l.shadow_enabled = true; l.shadow_bias = 0.03; l.light_size = 0.02; l.shadow_blur = 2.5; l.visible = false; add_child(l); _glows.append(l)
		# And one over it, under the lid, by which it is seen to turn.
		var o := OmniLight3D.new(); o.position = Vector3(0, 0, -1.5); o.light_color = l.light_color; o.omni_range = 3.2; o.light_specular = 0.6; o.light_energy = 2.2; l.add_child(o)
		var p := AudioStreamPlayer3D.new(); p.bus = "Hall"; p.stream = g.air._loop("wheel"); p.position = at + Vector3(0, 0.8, 0); p.unit_size = 5.0; p.max_distance = 60.0; p.volume_db = -80; add_child(p); p.play(k * 1.7); _songs.append(p)
	hall.filth = was; var sw: Dictionary = MillMap.MACHINES.wheels; _arm = _put("SwitchArm", MillMap.place("wheels", PIVOT), sw.yaw, true)
	for k in 4:
		var i := MillWheels.FIRST + k; var stand: Vector3 = MillLock.WHEELS[i][0]; var yaw: float = MillLock.WHEELS[i][1]; MillSolid.like(_put("Windlass" if k == 0 else "LidStop", stand, yaw, false, k > 0)); var hub := Node3D.new(); hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(i)).translated_local(Vector3(0, 0, -0.03)); add_child(hub); _put("Wheel", Vector3.ZERO, 0.0, true, k > 0).reparent(hub, false); _hubs.append(hub)
		if k > 0: _bars.append(_put("StopBar", stand, yaw, true))
	_leaf.sync_to_physics = false; _leaf.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(WIDE - 0.02, 0.2, LONG - 0.02); c.shape = s; c.position.y = -0.1; _leaf.add_child(c); add_child(_leaf); _put("HatchLeaf", Vector3.ZERO, 0.0, true, false).reparent(_leaf, false)
	_solid(); for k in 4: _went[k] = _wound(k)
	_show()


func _put(name: String, at: Vector3, yaw := 0.0, moves := false, deep := true) -> MeshInstance3D:
	var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false)
	if deep: _parts.append(m)
	return m


## Nobody has wiped them: a lamp held over a pane shows as a haze and not as a lamp.
func _pane(lid: MeshInstance3D) -> void:
	var m := Hall.glass(); m.roughness = 0.42; m.metallic_specular = 0.35; m.albedo_color = Color(0.10, 0.11, 0.11, 0.10)
	for k in lid.mesh.get_surface_count(): if lid.mesh.surface_get_material(k).resource_name == "glass": lid.set_surface_override_material(k, m)


## What a droid walks on down there. The stair is a slope to its feet, as every stair aboard is.
func _solid() -> void:
	var at := MillWheels.AT; MillSolid.box(self, Vector3(15.4, 1, 20.8), at - Vector3(0, 0.5, 0)); for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(0.8, 9.0, 21), at + Vector3(s * 7.72, 4.5, 0)); MillSolid.box(self, Vector3(15, 9.0 if s < 0.0 else 9.0 - MillGallery.TALL, 0.8), at + Vector3(0, 4.5 if s < 0.0 else 4.5 + MillGallery.TALL * 0.5, s * 10.42))
	# Either side of the way through to the long fire.
	var way := MillGallery.WAY.x - at.x; for r: Array in [[-7.5, way - MillGallery.HALF], [way + MillGallery.HALF, 7.5]]: MillSolid.box(self, Vector3(r[1] - r[0], MillGallery.TALL, 0.8), at + Vector3((r[0] + r[1]) * 0.5, MillGallery.TALL * 0.5, 10.42))
	var fall := MillWheels.AT.y; var slope := -PI / 4; var long := -fall * sqrt(2.0); var mid := Vector3(WAY.x, fall * 0.5, WAY.z + LONG * 0.5 + fall * 0.5)
	MillSolid.box(self, Vector3(WIDE - 0.1, 0.2, long), mid - Vector3(0, 0.14, 0), Vector3(slope, 0, 0))
	for x: float in [-1.02, 0.84]: MillSolid.box(self, Vector3(0.08, 1.2, long - 4.2), mid + Vector3(x, -1.0, -1.5), Vector3(slope, 0, 0))


func _lights() -> void:
	var hall := game.view.hall
	hall._small(MillMap.place("wheels", Vector3(0, 2.75, 1.0)), Color(1.0, 0.72, 0.42), 1.2, 4.0); (hall._of(GROUP).lights.back() as Light3D).light_specular = 0.0


# --- as it goes ------------------------------------------------------------------------------------

## How far each of the four has been wound, 0 to 1.
func _wound(k: int) -> float: return game.sim.wheels.hatch if k == 0 else game.sim.wheels.loose[k - 1]
func round_of(wheel: int) -> float: var k := wheel - MillWheels.FIRST; return _wound(k) * TURNS[k]


func step(_dt: float) -> void:
	if MillWheels.within(game.body.position) and not game.sim.flags.has("under"): game.sim.flags.under = true
	# Whether a lid is clear is asked of the rules, so while anybody is down here they are told where things have got to.
	if game.follows() or not game.folk().any(func(f: Dictionary) -> bool: return MillWheels.within(f.at)): return
	for id: int in game.things: var t: MillItem = game.things[id]; if MillWheels.within(t.position) and game.sim.items[id].where == "world": game.sim.items[id].at = t.position


func _show() -> void:
	for k in 4: _hubs[k].basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[MillWheels.FIRST + k][1])) * Basis(Vector3.BACK, -_wound(k) * TURNS[k] * TAU)
	for k in 3: _bars[k].transform = Transform3D(Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[MillWheels.FIRST + 1 + k][1])), MillLock.WHEELS[MillWheels.FIRST + 1 + k][0]) * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(90.0 - STEEP)), SEAT).translated_local(Vector3(0, DRAWN * _wound(k + 1), 0))
	var h := game.sim.wheels.hatch; _leaf.position = WAY - Vector3(smoothstep(FIRST, 1.0, h) * WIDE, minf(1.0, h / FIRST) * DROPS, 0)


## The light off the walls down there, as it is now.
func glow() -> Color: return _room.about()


func show_as(dt: float) -> void:
	var w := game.sim.wheels; var ear := game.camera.position; var near := MillWheels.ROOM.grow(1.0).has_point(ear) or (game.sim.fire.door > 0.0 and MillFire.within(ear)) or (w.hatch > 0.0 and ear.distance_to(WAY) < SEEN and MillPorch.aboard(ear)); var moved := false
	for m in _parts: m.visible = near
	for k in 4:
		var now := _wound(k); if now == _went[k]: continue
		var at := MillLock.grip(MillWheels.FIRST + k); var n := floori(now * TURNS[k] * 6.0); if n != _clicked[k]: _clicked[k] = n; game.air.at("click", at, 0.35, 0.5, 6.0)
		if k == 0 and _went[0] < FIRST and now >= FIRST: game.air.at("thump", WAY, 0.9, 0.6, 24.0); game.air.tremor = maxf(game.air.tremor, 0.12)
		_went[k] = now; moved = true
	if moved: _show()
	game.view.hall.light(GROUP, w.up); _lit.visible = near; if near: _room.shine(float(w.up), w.hatch * float(game.sim.working("commons")))
	var tilt := 0.0 if game.sim.on.wheels else OUT; _arm.basis = Basis(Vector3.UP, deg_to_rad(MillMap.MACHINES.wheels.yaw)) * Basis(Vector3.RIGHT, move_toward(_arm.get_meta("tilt", tilt), tilt, dt * 5.0)); _arm.set_meta("tilt", move_toward(_arm.get_meta("tilt", tilt), tilt, dt * 5.0))
	for k in 3:
		var fast := sqrt(w.held[k]); if near: _wheels[k].rotate_y(minf(fast * FASTEST, SHOWN) * dt * (-1.0 if k == 1 else 1.0))
		_glows[k].visible = near and w.up and w.turns(k); _glows[k].light_energy = 22.0 + 26.0 * fast
		# It is heard through the floor above long before anybody has seen it: a note that climbs for days.
		var p := _songs[k]; p.volume_db = lerpf(p.volume_db, linear_to_db(maxf(0.0001, (0.10 + 0.55 * fast) * float(fast > 0.0) * (1.0 if MillWheels.within(ear) else 0.35))), minf(1.0, dt * 2.0)); p.pitch_scale = 0.32 + 1.05 * fast + k * 0.004
