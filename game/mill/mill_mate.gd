class_name MillMate
extends Node3D
## The other droid aboard, as it is met here: where it has got to, what it holds and what its torch is on. It is moved by whoever
## plays it on another machine; here it is only followed, and drawn between one word of it and the next.

const CHASE := 14.0
## How long nothing may be heard of it before it is taken to have let go of whatever it was at.
const LATE := 0.6
const TORCH := 0.7

var game: MillGame
## Which of the two bodies in the rules is its own.
var who := 1
var here := false
var at := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var up := Quaternion.IDENTITY
var lit := false
var pace := Vector3.ZERO
## What it says it is at, in the last word heard: see MillWire.is_pose.
var said := {}
var _age := 9.0
var body := CharacterBody3D.new()
var legs := MillClimb.new()
var walker: DroidModel
var lamp := SpotLight3D.new()
const LAMP := 4.0
## How much of it the sun leaves to be seen, and how long until that is asked again.
var _left_of_it := 1.0
var _would_leave := 1.0
var _asks := 0.0
var _capsule := CollisionShape3D.new()
var _shape := ""
var _coated := false
var _yaw := 0.0
var _pitch := 0.0
var _up := Quaternion.IDENTITY
var _stride := 0.0
var _pads := 0.0
var _was := Vector3.ZERO
var _effort := 0.0
var _bears := 0.0
## Where what it holds is, and how far to either side of that its hands go.
var _hold := Vector3.ZERO
var _wide := 0.15
var _given := 0.0
## How far before its middle a walker has a hand that it gives: its shoulders are well before the eye it is steered by, and so it is seen to
## stand so much further back.
const GIVES := 1.08
var _beam := MeshInstance3D.new()
var _sparks := MillSparks.new()
var _spits := 0.0


func setup(g: MillGame, which: int) -> void:
	game = g; who = which; add_child(body); body.collision_layer = 0; body.collision_mask = 0; var s := CapsuleShape3D.new(); s.radius = 0.27; s.height = 1.3; _capsule.shape = s; _capsule.position.y = 0.67; _capsule.disabled = true; body.add_child(_capsule)
	walker = DroidModel.make("repair"); walker.name = "Walker"; walker.scale = Vector3.ONE * MillArms.SIZE; add_child(walker); walker.wake(true); for l: Label3D in walker.find_children("*", "Label3D", true, false): l.text = "M-%d" % (which + 1)
	legs.setup(body); add_child(legs)
	lamp.spot_angle = 34; lamp.spot_range = 24; lamp.spot_attenuation = 0.9; lamp.light_color = Color(0.92, 0.96, 1.0); lamp.light_energy = LAMP; lamp.shadow_enabled = true; lamp.light_volumetric_fog_energy = 0.6; lamp.light_specular = 0.25; add_child(lamp)
	var c := CylinderMesh.new(); c.top_radius = 0.0022; c.bottom_radius = 0.0022; c.height = 1.0; c.radial_segments = 6; var hot := StandardMaterial3D.new(); hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hot.albedo_color = Color(1.0, 0.78, 0.55) * 3.2; c.material = hot; _beam.mesh = c; _beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _beam.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_beam)
	add_child(_sparks); _sparks.setup(); leave()


func arrive(where: Vector3) -> void: here = true; at = where; body.position = where; _was = where; visible = true; said = {}; _age = 0.0; _shape = ""
func leave() -> void: here = false; visible = false; said = {}; lit = false; body.collision_layer = 0; _capsule.set_deferred("disabled", true); legs.ball.set_deferred("disabled", true)


## A word of it, already looked over.
func hear(m: Dictionary) -> void:
	var step := maxf(_age, 0.02); pace = pace.lerp(((m.at as Vector3) - at) / step if (m.at as Vector3).distance_to(at) < 3.0 else Vector3.ZERO, 0.6); at = m.at; yaw = m.yaw; pitch = clampf(m.pitch, -1.5, 1.5); up = (m.up as Quaternion).normalized(); lit = m.lamp; said = m; _age = 0.0


func climbs() -> bool: return _shape == "climber"
func fresh() -> bool: return here and _age < LATE
func is_at(what: String) -> Variant: return said.get(what) if fresh() else null
## Where it looks from and which way, as last heard.
func eye() -> Transform3D: var b := Basis(up) * Basis(Vector3.UP, yaw); return Transform3D(b * Basis(Vector3.RIGHT, pitch), at + (b * MillClimb.EYE if climbs() else Vector3(0, MillGame.EYE, 0)))
## Where a line it carries is tied.
func waist() -> Vector3: return at + (Basis(up).y * MillClimb.HIGH if climbs() else Vector3(0, 0.75, 0))
func reaches(p: Vector3, far: float) -> bool: return here and p.distance_to(eye().origin) < far


## The steel it stands on, if it does.
func stands_on() -> MillLength:
	if not here: return null
	var y := Basis(up).y; var q := PhysicsRayQueryParameters3D.create(at + y * 0.15, at - y * 0.25, 1 | 2); q.exclude = [body.get_rid()]; return get_world_3d().direct_space_state.intersect_ray(q).get("collider") as MillLength


## On the clock of the physics: solid to loose things, wherever it is.
func step(dt: float) -> void:
	_age += dt; if not here: return
	var want: String = game.sim.bodies[who].shape; if want != _shape: _be(want)
	if _age > LATE: pace = Vector3.ZERO
	var to := at + pace * minf(_age, 0.15); body.position = to if body.position.distance_to(to) > 3.0 else body.position.lerp(to, 1.0 - exp(-dt * CHASE)); body.velocity = pace


func _be(what: String) -> void:
	_shape = what; var small := what == "climber"; walker.visible = not small; if small: MillClimb.make_solid(game.view.hall)
	legs.be(small); if small: legs.model.own_view(false); legs._skip = [body.get_rid()]
	legs.grips = true; _capsule.set_deferred("disabled", small); body.collision_layer = 4


func show_as(dt: float) -> void:
	if not here: return
	var k := 1.0 - exp(-dt * CHASE); _yaw = lerp_angle(_yaw, yaw, k); _pitch = lerpf(_pitch, pitch, k); _up = _up.slerp(up, k); var p := body.position; var turn := Basis.IDENTITY; if MillTurn.within(p) and game.yards.here() and MillTurn.top(p) != MillTurn.top(game.body.position): p = MillTurn.other(p); turn = MillTurn.OVER  # on the other side of the still point, and so head down
	var went := p.distance_to(_was); _was = p; var stance := turn * Basis(_up) * Basis(Vector3.UP, _yaw)
	var hangs := game.floats.at_loose(p + Vector3(0, 0.7, 0)) and (climbs() or not game.floats.steel_under(p, MillFloat.STANDS)); if went < 1.0 and not hangs: _stride += went; _pads += went
	_effort = lerpf(_effort, clampf(went / dt / 4.0, 0.0, 1.0) * float(not hangs), minf(1.0, dt * 8.0)); var holds: Variant = is_at("hold"); _bears = move_toward(_bears, 1.0 if holds != null or is_at("end") != null or is_at("wheel") != null else 0.0, dt * 4.0)
	var coat: bool = MillMap.COAT in game.sim.bodies[who].worn; if coat != _coated: _coated = coat; DroidModel.coat(walker, coat); legs.coat(coat)
	if climbs(): legs.frame = turn * Basis(_up); body.velocity = pace; legs.show_as(p, stance, pace.length(), dt); legs.lit_torch(game.sim.bodies[who].armed)
	else:
		var palm := game.nurse.palm() if game.sim.parasol.nurse.has(who) else Vector3.INF; var ahead := (palm - p).dot(-stance.z) if palm != Vector3.INF else 0.0; _given = move_toward(_given, 1.0 if ahead > 0.2 and ahead < 1.6 and _bears == 0.0 else 0.0, dt * 3.0)
		walker.transform = Transform3D((turn * Basis(Vector3.UP, _yaw)).scaled_local(Vector3.ONE * MillArms.SIZE), p + stance.z * maxf(0.0, GIVES - ahead) * _given if palm != Vector3.INF else p); walker.pose(_stride / 1.5, _effort); walker.head.rotation = Vector3(clampf(_pitch, -0.7, 0.7), 0, 0)
		if holds != null: _hold = holds[1].origin; _wide = clampf((game.things[holds[0]] as MillItem).size * 0.4, 0.08, 0.26) if game.things.has(holds[0]) else 0.15
		elif is_at("end") != null: _hold = is_at("end")[2].origin; _wide = 0.05
		elif hangs: _on_line(p, dt)
		if is_at("wheel") != null: _winds(is_at("wheel"))
		elif _bears > 0.0: for a in walker.arms: _reach(a, _hold + stance * Vector3(_wide * signf((a.upper as Node3D).position.x), 0, 0.05))
		if _given > 0.0 and palm != Vector3.INF: put_hand(_left(), palm + Vector3(0, MillArms.LIES, 0), _given)
	if _pads > (0.35 if climbs() else 0.8): _pads = 0.0; game.air.at("pad%d" % randi_range(1, 3), p, 0.10 if climbs() else 0.35, 1.7 if climbs() else 1.0, 7.0)
	var look := stance * Basis(Vector3.RIGHT, _pitch); lamp.visible = lit; lamp.transform = Transform3D(look, p + (stance * Vector3(0, 0.36, -0.34) if climbs() else Vector3(0, 1.12, 0) + stance * Vector3(0, 0, -0.78))); _torch(dt, lamp.position + look * Vector3(0.10, -0.08, -0.05))
	_asks -= dt; if _asks <= 0.0: _asks = 0.2; _would_leave = game.left_of(lamp)
	_left_of_it = move_toward(_left_of_it, _would_leave, dt * 1.5); lamp.light_energy = LAMP * _left_of_it


func _left() -> Dictionary: return walker.arms[0] if (walker.arms[0].upper as Node3D).position.x < 0.0 else walker.arms[1]
## Where the wrist of its left arm is: the one it gives to be counted.
func wrist() -> Vector3: return (_left().fore as Node3D).to_global(Vector3(0, 0, -MillArms.FORE))


## Its hands on a wheel, one over the other as anybody's go.
func _winds(k: int) -> void:
	var on := game.wheel(k); var rim: Transform3D = on[0]; _hold = rim.origin; _wide = MillArms.RIM.x
	for a in walker.arms: var h := MillArms.over(on[1], signf((a.upper as Node3D).position.x)); _reach(a, rim * Vector3(cos(h.x) * (MillArms.RIM.x + 0.05 * h.y), sin(h.x) * (MillArms.RIM.x + 0.05 * h.y), 0.04 + 0.05 * h.y))


## With empty hands beside a line, it has hold of it.
func _on_line(p: Vector3, dt: float) -> void:
	var eye_ := p + Vector3(0, MillGame.EYE, 0); var near := game.floats.by_line(eye_); if near[2] > 0.8: return
	_bears = move_toward(_bears, 1.0, dt * 8.0); _hold = (near[0] as MillSpan).at(snappedf(near[1] + 0.2, MillFloat.GRIPS * 0.5)); _wide = 0.10


## Put a hand to a place, as far as the arm goes: the elbow out and down.
func _reach(a: Dictionary, to: Vector3) -> void: put_hand(a, to, _bears)
static func put_hand(a: Dictionary, to: Vector3, much: float) -> void:
	var upper: Node3D = a.upper; var fore: Node3D = a.fore; var size := upper.scale.x; var long := fore.position.length() * size; var last := MillArms.FORE * size; var line := (upper.get_parent() as Node3D).to_local(to) - upper.position; var far := clampf(line.length(), 0.12, (long + last) * 0.98); var way := line.normalized(); var out := way.cross(Vector3.UP).normalized(); if out.length() < 0.5: return
	var bend := acos(clampf((long * long + far * far - last * last) / (2.0 * long * far), -1.0, 1.0)); var first := way.rotated(out, -bend); var second := (way * far - first * long).normalized(); if absf(first.dot(out.cross(way))) > 0.999 or absf(second.y) > 0.999 or absf(first.y) > 0.999: return
	var hangs := Basis.looking_at(first, Vector3.UP); var on := hangs.inverse() * Basis.looking_at(second, Vector3.UP); upper.quaternion = upper.quaternion.slerp(hangs.get_rotation_quaternion(), much); fore.quaternion = fore.quaternion.slerp(on.get_rotation_quaternion(), much)


func _torch(dt: float, from: Vector3) -> void:
	var cut: Variant = is_at("cut"); var on := cut != null; _beam.visible = on; if not on: _sparks.stop(); return
	var to: Vector3 = cut[2]; var way := to - from; if way.length() < 0.02: return
	_beam.transform = Transform3D(Basis(Quaternion(Vector3.UP, way.normalized())).scaled_local(Vector3(1, way.length(), 1)), from + way * 0.5); _sparks.work(to, Vector3.UP * 0.4 - way.normalized(), dt); _spits -= dt
	if _spits <= 0.0: _spits = randf_range(0.10, 0.22); game.air.at("spark", to, 0.22, randf_range(1.2, 1.7), 9.0)
