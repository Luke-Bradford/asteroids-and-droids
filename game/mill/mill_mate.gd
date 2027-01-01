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
## How it bears what it holds, and how far from a new hold each hand still is.
var grasp := MillGrasp.new()
var _drift: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
## Where the line is that it hangs by, and how far to either side of that its hands go.
var _hold := Vector3.ZERO
var _wide := 0.15
## Where its body is shown, upright: it may stand off from where its eye is, or turned away from where that looks, for the sake of what it is at.
var _stands := Transform3D.IDENTITY
var _steps := Vector3.ZERO
var _turns := 0.0
## How it stands to a wheel, how far it gives way to what it drags, and how far it leans after that.
const TO_WHEEL := 0.98
const YIELDS := 1.0
const LEANS := 0.35
## Where a thing is best taken hold of, from between its shoulders.
const REACHES := Vector3(0, 0.05, -0.42)
## Where the end of a cable is in its right hand, before its chest and turned so that the cable goes past it.
const END := Vector3(0.24, 0.90, -1.06)
## What is small goes in the little one's jaws.
const JAWS := Vector3(0, -0.036, -0.40)
## Is a thing in one's own hands as well? Then it is not to be shown anywhere but where it is.
func _ours(t: MillItem) -> bool: return game.carrying == t.id and not apart
## What it was until now, how long ago that ended and where that stood; and how long the new one has been standing up, if it has begun.
var _old := ""
var _since := 0.0
var _stood := Transform3D.IDENTITY
var _risen := 9.0
var _fold := MillFold.new()
## Its own hull, for what one carries oneself: a case is not to be walked through somebody.
const SOLID := 1 << 20
var _hull := AnimatableBody3D.new()
## Set where somebody plays both, as tests do: what it holds is then shown as if nobody here had hold of it too.
var apart := false
var _bulk := CollisionShape3D.new()
var _mine: MillItem
## The cutter on its right wrist, and how far that is swung out.
var _cutter: MeshInstance3D
var _outs := 0.0
const CUTTER := Vector3(0, 0.0635, -0.314)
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
	for a in walker.arms: a.rest = (a.palm as Node3D).quaternion; a.shut = PackedFloat32Array(); a.fingers = (a.palm as Node3D).get_children().slice(1)
	_cutter = DroidModel.piece("M1_Cutter"); _cutter.position = CUTTER; (walker.arms[1].fore as Node3D).add_child(_cutter)
	_hull.sync_to_physics = false; _hull.collision_layer = 0; _hull.collision_mask = 0; _bulk.shape = BoxShape3D.new(); _hull.add_child(_bulk); add_child(_hull)
	legs.setup(body); add_child(legs)
	lamp.spot_angle = 34; lamp.spot_range = 24; lamp.spot_attenuation = 0.9; lamp.light_color = Color(0.92, 0.96, 1.0); lamp.light_energy = LAMP; lamp.shadow_enabled = true; lamp.light_volumetric_fog_energy = 0.6; lamp.light_specular = 0.25; add_child(lamp)
	var c := CylinderMesh.new(); c.top_radius = 0.0022; c.bottom_radius = 0.0022; c.height = 1.0; c.radial_segments = 6; var hot := StandardMaterial3D.new(); hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hot.albedo_color = Color(1.0, 0.78, 0.55) * 3.2; c.material = hot; _beam.mesh = c; _beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _beam.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_beam)
	add_child(_sparks); _sparks.setup(); leave()


func arrive(where: Vector3) -> void: here = true; at = where; body.position = where; _was = where; visible = true; said = {}; _age = 0.0; _shape = ""
func leave() -> void: here = false; visible = false; said = {}; lit = false; _done(); _risen = 9.0; grasp.forget(); _minds(null); _hull.collision_layer = 0; body.collision_layer = 0; _capsule.set_deferred("disabled", true); legs.ball.set_deferred("disabled", true)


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
	var want: String = game.sim.bodies[who].shape; if want != _shape: _changes(want)
	if _age > LATE: pace = Vector3.ZERO
	var to := at + pace * minf(_age, 0.15); body.position = to if body.position.distance_to(to) > 3.0 else body.position.lerp(to, 1.0 - exp(-dt * CHASE)); body.velocity = pace
	var box: AABB = (MillGrasp.SMALL if climbs() else MillGrasp.HULL)[0]; (_bulk.shape as BoxShape3D).size = box.size; _hull.global_transform = _stands * Transform3D(Basis.IDENTITY, box.get_center()); _hull.collision_layer = SOLID if visible and body.collision_layer != 0 else 0
	_minds(game.things.get(game.carrying) if game.carrying >= 0 and game._tow == null and is_at("hold") == null else null)


## The one thing that this hull is in the way of: what the player here carries.
func _minds(t: MillItem) -> void:
	if t == _mine: return
	if is_instance_valid(_mine): _mine.collision_mask &= ~SOLID
	_mine = t; if t != null: t.collision_mask |= SOLID


## It is to have another body. What it does and whom it stops is the new one's from now on; what is seen is the old one folding, and then the new.
func _changes(want: String) -> void:
	_done(); if _shape == "" or not visible: _be(want); return
	_old = _shape; _since = 0.0; _risen = -1.0; _be(want); var was: Node3D = legs if _old == "climber" else walker; was.visible = true; _stood = walker.transform; _fold.strip(was, _old, body.position.y)
	game.air.at("servo", body.position + Vector3(0, 0.5, 0), 0.7, 0.62, 12.0); var by := game.view.head.global_position; game.air.at("servo", by, 0.9, 0.5, 14.0); game.air.at("print", by, 0.8, 0.7, 10.0)
## Nothing of the old one is left.
func _done() -> void:
	if _old == "": return
	_fold.put_back(); var small := _old == "climber"; if small: legs.visible = climbs()
	else: walker.visible = not climbs(); walker.head.position.y = MillFold.HEAD
	if not small: walker.wake(true)
	_old = ""
## The old one goes, as the new one comes. However long a picture takes to draw, none of it is missed.
func _turns_into(dt: float) -> void:
	dt = minf(dt, 0.05)
	if _old == "" and _risen > MillFold.RISES: return
	var before := _since; _since += dt
	if _risen >= 0.0: _risen += dt
	elif _since >= MillFold.FOLDS and (at.distance_to(MillMap.place("printer", MillFirstSight.STANDS)) < 0.5 or _since >= MillFold.FOLDS + MillFold.WAITS):
		_risen = 0.0; body.position = at; _was = at; pace = Vector3.ZERO; body.velocity = pace; _steps = Vector3.ZERO; _turns = 0.0; _yaw = yaw; _up = up
		if climbs(): for k in legs._feet.size(): legs._plant(k, at + Basis(up) * Basis(Vector3.UP, yaw) * legs.model.rest(k), Basis(up).y, true)
	if _old == "": return
	var much := MillFold.down(_since)
	if _old == "climber": MillFold.climber(legs.model, much, _soles())
	else:
		walker.transform = _stood; walker.pose(_stride / 1.5, 0.0); MillFold.walker(walker, much); if before < 0.30 and _since >= 0.30: walker.wake(false)
	if _risen >= 0.0 and _fold.take(_risen) >= 1.0: _done()
## Where its six feet are, as its model has them.
func _soles() -> Array: var into := legs.model.transform.affine_inverse(); return legs._feet.map(func(f: Dictionary) -> Vector3: return into * (f.at as Vector3))
## How much of the new one is still folded, and whether it is to be seen at all.
func rising() -> float: return 1.0 if _risen < 0.0 else MillFold.rise(_risen)


## The hall is not made solid for its feet on its account, as it is for one's own: that stops everything for a second and more, and here they are only drawn.
func _be(what: String) -> void:
	_shape = what; var small := what == "climber"; walker.visible = not small
	legs.be(small); if small: legs.model.own_view(false); legs._skip = [body.get_rid()]
	legs.grips = true; _capsule.set_deferred("disabled", small); body.collision_layer = 4


func show_as(dt: float) -> void:
	if not here: return
	_turns_into(dt); var k := 1.0 - exp(-dt * CHASE); _yaw = lerp_angle(_yaw, yaw, k); _pitch = lerpf(_pitch, pitch, k); _up = _up.slerp(up, k); var p := body.position; var turn := Basis.IDENTITY; if MillTurn.within(p) and game.yards.here() and MillTurn.top(p) != MillTurn.top(game.body.position): p = MillTurn.other(p); turn = MillTurn.OVER  # on the other side of the still point, and so head down
	var went := p.distance_to(_was); _was = p; var stance := turn * Basis(_up) * Basis(Vector3.UP, _yaw)
	var hangs := game.floats.at_loose(p + Vector3(0, 0.7, 0)) and (climbs() or not game.floats.steel_under(p, MillFloat.STANDS)); if went < 1.0 and not hangs: _stride += went; _pads += went
	_effort = lerpf(_effort, clampf(went / dt / 4.0, 0.0, 1.0) * float(not hangs), minf(1.0, dt * 8.0)); var holds: Variant = is_at("hold"); _bears = move_toward(_bears, 1.0 if holds != null or is_at("end") != null or is_at("wheel") != null else 0.0, dt * 4.0)
	var coat: bool = MillMap.COAT in game.sim.bodies[who].worn; if coat != _coated: _coated = coat; DroidModel.coat(walker, coat); legs.coat(coat)
	var t: MillItem = game.things.get(holds[0]) if holds != null else null; if t != null and (t.model == null or not t.visible): t = null
	grasp.settle(dt); if t == null: grasp.drop()
	_outs = move_toward(_outs, 1.0 if is_at("cut") != null and not climbs() else 0.0, dt * 5.0)
	if climbs(): _crawls(p, turn, stance, t, dt)
	else: _walks(p, turn, stance, t, hangs, dt)
	if _pads > (0.35 if climbs() else 0.8): _pads = 0.0; game.air.at("pad%d" % randi_range(1, 3), p, 0.10 if climbs() else 0.35, 1.7 if climbs() else 1.0, 7.0)
	var look := stance * Basis(Vector3.RIGHT, _pitch); lamp.visible = lit and rising() <= 0.0; lamp.transform = Transform3D(look, p + stance * Vector3(0, 0.36, -0.34) if climbs() else _stands * Vector3(0, 1.12, 0) + stance * Vector3(0, 0, -0.78)); _torch(dt, legs.model.torch.global_transform * Vector3(0, -0.01, -0.08) if climbs() else _cutter.global_transform * Vector3(0, -0.006, -0.130))
	_asks -= dt; if _asks <= 0.0: _asks = 0.2; _would_leave = game.left_of(lamp)
	_left_of_it = move_toward(_left_of_it, _would_leave, dt * 1.5); lamp.light_energy = LAMP * _left_of_it


## On six feet. What it holds is between its jaws, and its front feet are on that if it is wide.
func _crawls(p: Vector3, turn: Basis, stance: Basis, t: MillItem, dt: float) -> void:
	_stands = Transform3D(stance, p); legs.frame = turn * Basis(_up); body.velocity = pace; legs.show_as(p, stance, pace.length(), dt); var folded := rising(); legs.visible = folded < 1.0; MillFold.climber(legs.model, folded, _soles()); legs.lit_torch(game.sim.bodies[who].armed); legs.model.jaws(lerpf(0.25, 0.10 if t == null or grasp.small else 0.85, _bears)); if t == null: return
	grasp.bear(t, _stands, _told(t), MillGrasp.SMALL, MillGrasp.LOW, _stands.affine_inverse() * (legs.model.body.global_transform * JAWS), not _ours(t), dt); if grasp.small: return
	var m := t.model.global_transform; var back := m.affine_inverse(); var about := back * (m * t.model.mesh.get_aabb().get_center()); var solid := MillArms.solid_of(t.model.mesh); var into := legs.model.global_transform.affine_inverse() * m
	for k in 2:
		var side := back.basis * (stance.x * (1.0 if k == 0 else -1.0)); var hit := solid.intersect_ray(about + side * 3.0, -side); if hit.is_empty(): continue
		var foot := legs.model.global_transform.affine_inverse() * (legs._feet[k].at as Vector3); legs.model.foot(k, foot.lerp(into * (hit.position as Vector3), _bears), Vector3.UP.slerp((into.basis * side).normalized(), _bears))


func _walks(p: Vector3, turn: Basis, stance: Basis, t: MillItem, hangs: bool, dt: float) -> void:
	var upright := Transform3D(turn * Basis(Vector3.UP, _yaw), p); var palm := game.nurse.palm() if game.sim.parasol.nurse.has(who) else Vector3.INF; var ahead := (palm - p).dot(-stance.z) if palm != Vector3.INF else 0.0; _given = move_toward(_given, 1.0 if ahead > 0.2 and ahead < 1.6 and _bears == 0.0 else 0.0, dt * 3.0)
	# Where it stands for what it is at.
	var tow: Variant = is_at("tow") if t != null else null; var steps := Vector3.ZERO; var turns := 0.0; var about := t.to_global(tow[0]) if tow != null else Vector3.INF
	if is_at("wheel") != null: var rim: Transform3D = game.wheel(is_at("wheel"))[0]; var off := rim.basis.z.slide(upright.basis.y).normalized(); steps = (rim.origin + off * TO_WHEEL - p).slide(upright.basis.y).limit_length(1.3); turns = clampf((-upright.basis.z).signed_angle_to(-off, upright.basis.y), -1.2, 1.2)
	elif t != null and (tow != null or _ours(t)): steps = upright.basis * _yields(t, upright, upright.affine_inverse() * about if tow != null else Vector3.INF)
	var was := _steps; _steps = _steps.lerp(steps, 1.0 - exp(-dt * 7.0)); _turns = lerp_angle(_turns, turns, 1.0 - exp(-dt * 7.0)); _stride += minf(_steps.distance_to(was), 0.1); _stands = Transform3D(upright.basis * Basis(Vector3.UP, _turns), p + _steps)
	walker.transform = _stands.scaled_local(Vector3.ONE * MillArms.SIZE); if palm != Vector3.INF: walker.position += stance.z * maxf(0.0, GIVES - ahead) * _given
	walker.pose(_stride / 1.5, maxf(_effort, clampf(_steps.distance_to(steps) * 2.0, 0.0, 0.6))); var folded := rising(); walker.visible = folded < 1.0; walker.head.position.y = MillFold.HEAD; walker.head.rotation = Vector3(clampf(_pitch, -0.7 + 0.35 * _bears * float(t != null), 0.7), -_turns, 0); _cutter.visible = game.sim.bodies[who].armed; MillFold.walker(walker, folded)
	for a in walker.arms: (a.palm as Node3D).quaternion = a.rest; _shuts(a, [LOOSE, LOOSE, LOOSE, LOOSE], 0.0)
	for k in 2: _drift[k] *= exp(-dt * 12.0)
	# And where its hands go.
	if is_at("wheel") != null: _winds(is_at("wheel"))
	elif t != null: _bears_it(t, about, dt)
	elif is_at("end") != null: _has_end(is_at("end"))
	elif hangs and _line(p, dt): for a in walker.arms: put_hand(a, _hold + stance * Vector3(_wide * signf((a.upper as Node3D).position.x), 0, 0.05), _bears)
	elif _outs > 0.0 and is_at("cut") != null: _burns(is_at("cut")[2])
	if _given > 0.0 and palm != Vector3.INF: put_hand(_left(), palm + Vector3(0, MillArms.LIES, 0), _given)
	# A hand that lets go comes back from where it was.
	if is_at("cut") == null: _cutter.quaternion = Quaternion(Vector3.RIGHT, PI * (1.0 - _outs))
	var left := maxf(_bears, _outs); var busy := t != null or is_at("end") != null or is_at("wheel") != null or is_at("cut") != null or hangs
	for a in walker.arms:
		for n: String in ["upper", "fore", "palm"]:
			var j: Node3D = a[n]
			if not busy and left > 0.0 and a.has("was_" + n): j.quaternion = j.quaternion.slerp(a["was_" + n], left)
			elif busy: a["was_" + n] = j.quaternion


## What is dragged lies where it lies: it gives way to that, back or to the side, whichever is less, and where there is nothing to give way to it leans after
## the place it has hold of.
func _yields(t: MillItem, upright: Transform3D, held: Vector3) -> Vector3:
	var box := t.model.mesh.get_aabb(); var into := upright.affine_inverse() * t.model.global_transform; var best := Vector3.ZERO; var least := INF
	for way: Vector3 in [Vector3.FORWARD, Vector3.LEFT, Vector3.RIGHT]:
		var hit := false; var need := 0.0
		for h in MillGrasp.HULL: var i := MillGrasp.through(box, into, h, way); if i.x < 0.0 and i.y > 0.0: hit = true; need = maxf(need, i.y + MillGrasp.GAP)
		if not hit: least = 0.0; break
		var cost := need * (1.0 if way == Vector3.FORWARD else 1.15) - (0.15 if _steps.length() > 0.05 and (upright.basis * -way).dot(_steps.normalized()) > 0.7 else 0.0); if cost < least: least = cost; best = -way * minf(need, YIELDS)
	if least == 0.0 and held != Vector3.INF: var far := Vector2(held.x, held.z + 0.68).length() - MillGrasp.ARM * 0.62; var lean := Vector3(held.x, 0, held.z + 0.68).normalized() * clampf(far, 0.0, LEANS); best = lean if clear(box, into, lean) else Vector3.ZERO
	return best
static func clear(box: AABB, into: Transform3D, step: Vector3) -> bool:
	return MillGrasp.HULL.all(func(h: AABB) -> bool: var i := MillGrasp.through(box, Transform3D(into.basis, into.origin - step), h, Vector3.FORWARD); return not (i.x < 0.0 and i.y > 0.0))


## Where a thing it holds is, from where it stands, both as last told.
func _told(t: MillItem) -> Vector3: var h: Variant = is_at("hold"); return Transform3D(Basis(up) * Basis(Vector3.UP, yaw), at).affine_inverse() * (h[1].origin if h != null and h[0] == t.id else t.global_position)
func _bears_it(t: MillItem, about: Vector3, dt: float) -> void:
	grasp.bear(t, _stands, _told(t), MillGrasp.HULL, MillGrasp.HIGH, MillGrasp.ONE, about == Vector3.INF and not _ours(t), dt); if about == Vector3.INF: about = MillGrasp.nearest(t, (walker.arms[0].upper as Node3D).global_position.lerp((walker.arms[1].upper as Node3D).global_position, 0.5) + _stands.basis * REACHES)
	var at_: Array[Vector3] = []; for a in walker.arms: at_.append((a.upper as Node3D).global_position)
	var was: Array = [null, null]; for k in 2: if not grasp.holds[k].is_empty(): was[k] = grasp.wrist(k)[0]
	var had := grasp.holds.duplicate(); grasp.grip(at_, _stands, about, dt)
	for k in 2:
		if grasp.holds[k].is_empty(): continue
		var h := grasp.wrist(k); if was[k] != null and had[k] != grasp.holds[k]: _drift[k] += (was[k] as Vector3) - (h[0] as Vector3)
		lay_hand(walker.arms[k], (h[0] as Vector3) + _drift[k], h[1], grasp.holds[k][3], _bears)


## The end of a cable, as it is to be seen in its hand: before it, where whoever stands there can see what it has.
func end_at(said_: Transform3D) -> Transform3D:
	if not visible or _shape == "": return said_
	if climbs(): return legs.model.body.global_transform.orthonormalized() * Transform3D(Basis.IDENTITY, Vector3(0, -0.030, -0.45))
	return _stands * Transform3D(Basis.from_euler(Vector3(0.45 + _pitch * 0.3, 0.55, 0)), END + Vector3(0, 0.22 * sin(_pitch), 0))
func _has_end(e: Array) -> void:
	if not game.ropes.has(e[0]): return
	var plug := MillArms._look((game.ropes[e[0]] as MillRope).plugs[e[1]]); if plug == null: return
	var m := plug.global_transform; var b := m.basis.orthonormalized(); var box := plug.mesh.get_aabb(); var hand := MillGrasp.set_on(m * (box.get_center() + Vector3(box.size.x * 0.42, 0, 0.012)), b.x, b * MillArms._held_way(true)); lay_hand(walker.arms[1], hand[0], hand[1], [0.62, 0.62, 0.66, 0.60], _bears)


## The right arm held out to what it cuts, and the cutter on the end of it looking there.
func _burns(at_: Vector3) -> void:
	var a: Dictionary = walker.arms[1]; var from := (a.upper as Node3D).global_position; var way := (at_ - from).normalized(); var up := _stands.basis.y; var hand := MillArms._palm_on((up + _stands.basis.x * 0.35).slide(way), way)
	lay_hand(a, from + way * MillGrasp.ARM * 0.72 - up * 0.05, hand, [0.9, 0.9, 0.9, 0.8], _outs)
	var hinge := (a.fore as Node3D).global_transform; var to := hinge.affine_inverse() * at_ - CUTTER; var aims := Basis.looking_at(to.normalized(), Vector3.UP).get_rotation_quaternion(); _cutter.quaternion = Quaternion(Vector3.RIGHT, PI * (1.0 - _outs)).slerp(aims, smoothstep(0.4, 0.95, _outs))


func _left() -> Dictionary: return walker.arms[0] if (walker.arms[0].upper as Node3D).position.x < 0.0 else walker.arms[1]
## Where the wrist of its left arm is: the one it gives to be counted.
func wrist() -> Vector3: return (_left().fore as Node3D).to_global(Vector3(0, 0, -MillArms.FORE))


## Its hands on a wheel, one over the other as anybody's go, and as MillArms._wind has them.
func _winds(k: int) -> void:
	var on := game.wheel(k); var rim: Transform3D = on[0]; var front := rim.basis.z
	for a in walker.arms:
		var h := MillArms.over(on[1], signf((a.upper as Node3D).position.x)); var out := rim.basis * Vector3(cos(h.x), sin(h.x), 0.0); var off := smoothstep(0.0, 0.7, h.y); var to := (out + front * MillArms.OVER).normalized(); var c := lerpf(0.86, 0.12, off)
		var hand := MillGrasp.set_on(rim.origin + out * (MillArms.RIM.x + 0.055 * off) + to * MillArms.RIM.y + front * 0.055 * off, to, -front + out * 0.30 * off); lay_hand(a, hand[0], hand[1], [c, c, c, c], _bears)


## With empty hands beside a line, it has hold of it.
func _line(p: Vector3, dt: float) -> bool:
	var eye_ := p + Vector3(0, MillGame.EYE, 0); var near := game.floats.by_line(eye_); if near[2] > 0.8: return false
	_bears = move_toward(_bears, 1.0, dt * 8.0); _hold = (near[0] as MillSpan).at(snappedf(near[1] + 0.2, MillFloat.GRIPS * 0.5)); _wide = 0.10; return true


## The ball of the wrist to a place, the hand turned as it should be there as far as a wrist bends, and each finger shut so far.
const WRIST := 1.6
static func lay_hand(a: Dictionary, to: Vector3, hand: Basis, shut: Variant, much: float) -> void:
	put_hand(a, to, much); var bent := ((a.fore as Node3D).global_basis.orthonormalized().inverse() * hand).get_rotation_quaternion(); var twist := Quaternion(0, 0, bent.z, bent.w); twist = twist.normalized() if twist.length_squared() > 0.0001 else Quaternion.IDENTITY; var swing := bent * twist.inverse(); if swing.w < 0.0: swing = -swing
	if swing.get_angle() > WRIST: swing = Quaternion(swing.get_axis(), WRIST)
	(a.palm as Node3D).quaternion = (a.rest as Quaternion).slerp(swing * twist, much); _shuts(a, shut, much)
## Its fingers, where they were drawn or shut on something.
const LOOSE := 0.45
static func _shuts(a: Dictionary, shut: Variant, much: float) -> void:
	var now := PackedFloat32Array(); for k in MillArms.FINGERS: now.append(snappedf(lerpf(LOOSE, shut[k], much), 0.01))
	for k in MillArms.FINGERS: now.append(snappedf(float(shut[MillArms.FINGERS + k]) * much, 0.02) if shut.size() > MillArms.FINGERS else 0.0)
	if now == a.shut: return
	a.shut = now; var flip := Basis.from_scale(Vector3(signf((a.upper as Node3D).position.x), 1, 1))
	for k in MillArms.FINGERS: var bones := MillArms.finger(k, now[k], now[MillArms.FINGERS + k]); for b in 2: (a.fingers[k * 2 + b] as Node3D).transform = Transform3D(flip * bones[b].basis * flip, flip * bones[b].origin)


## Put a hand to a place, as far as the arm goes: the elbow out and down.
static func put_hand(a: Dictionary, to: Vector3, much: float) -> void:
	var upper: Node3D = a.upper; var fore: Node3D = a.fore; var size := upper.scale.x; var long := fore.position.length() * size; var last := MillArms.FORE * size; var line := (upper.get_parent() as Node3D).to_local(to) - upper.position; var far := clampf(line.length(), last - long + 0.02, (long + last) * 0.98); var way := line.normalized(); var out := way.cross(Vector3.UP).normalized(); if out.length() < 0.5: return
	var bend := acos(clampf((long * long + far * far - last * last) / (2.0 * long * far), -1.0, 1.0)); var first := way.rotated(out, -bend); var second := (way * far - first * long).normalized()
	# Both bones turn about the one hinge, so that neither rolls over when it points straight down.
	var hangs := Basis(out, out.cross(first), -first); var on := hangs.inverse() * Basis(out, out.cross(second), -second); upper.quaternion = upper.quaternion.slerp(hangs.get_rotation_quaternion(), much); fore.quaternion = fore.quaternion.slerp(on.get_rotation_quaternion(), much)


func _torch(dt: float, from: Vector3) -> void:
	var cut: Variant = is_at("cut"); var on := cut != null and (climbs() or _outs > 0.7); _beam.visible = on; if not on: _sparks.stop(); return
	var to: Vector3 = cut[2]; var way := to - from; if way.length() < 0.02: return
	_beam.transform = Transform3D(Basis(Quaternion(Vector3.UP, way.normalized())).scaled_local(Vector3(1, way.length(), 1)), from + way * 0.5); _sparks.work(to, Vector3.UP * 0.4 - way.normalized(), dt); _spits -= dt
	if _spits <= 0.0: _spits = randf_range(0.10, 0.22); game.air.at("spark", to, 0.22, randf_range(1.2, 1.7), 9.0)
