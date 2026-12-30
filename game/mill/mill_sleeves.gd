class_name MillSleeves
extends Node3D
## The pair of hoops as they are met: what goes in at one and comes out of the other, what each weighs, what is seen in them, and being on the
## way through oneself. The rules are MillSleeve's.

## How far the middle of a droid is over its feet, and how far it reaches from there, along the floor and up.
const MIDDLE := 0.67
const ROUND := 0.27
const TALL := 0.40
## No faster than this does one that falls upward take somebody with it.
const LIFTS := 1.7
## How far off steel its feet or its back still find it.
const FINDS := 0.22
## And it takes hold of what it has come to rest against, going no faster than this.
const SLOW := 0.8
## Unless that is steeper than this (the upright part of what stands off it): there it slides, up or down.
const LEVEL := 0.985
const STEEP := 0.3
## With one in hand: from how far off steel is found for it, from what look downward on it lies flat, and how far from the feet it is kept.
const POINTS := 2.7
const FLAT := -1.05
const CLEARS := 0.85
const SLIDES := 0.05
## Within this of either of them its pictures are taken, and one can see into the other from no farther.
const NEAR := 22.0
## What only a hoop sees: oneself.
const SELF := 1 << 13

var game: MillGame
var late: Array[MillLate] = []
var _faces: Array[MeshInstance3D] = []
var _paint: Array[ShaderMaterial] = []
var _slips: Array[Dictionary] = []
var _out: Array[Dictionary] = []
var _me: MillMate
var _over := CanvasLayer.new()
var _hole := ColorRect.new()
var _told := 0.0
## How much room one takes, feet and all; and where a foot turns, on the right of it.
const ROOM := AABB(Vector3(-0.67, -0.67, -0.37), Vector3(1.34, 1.34, 0.62))
const FOOT := Vector3(0.34, -0.645, -0.06)
## Whether each lies on its back, and how far its feet have been turned in under it for that.
var _lies: Array[bool] = [false, false]
var _folds := PackedFloat32Array([0.0, 0.0])
## Seconds since one came out oneself. What another machine still says of being on the way is old news for so long.
var _since := 9.0
const OLD := 1.0
## How fast each thing near a hoop went a tick ago, and oneself (-1): by the time one looks, what struck it has been stopped by it.
var _went := {}
## What has just come out, and of which hoop. It may bounce off whoever stands there, or be shut in between: that hoop does not take it back for
## so many seconds, nor before it has once been so far from it, or in a hand.
const STAYS := 1.0
const OFF := 0.25
var _fresh := {}
## Where what the other droid holds was: it is moved, and has no speed of its own.
var _held := Vector3.INF


func setup(g: MillGame) -> void:
	game = g; var m := ShaderMaterial.new(); m.shader = load("res://mill/tunnel.gdshader"); _hole.material = m; _hole.set_anchors_preset(Control.PRESET_FULL_RECT); _hole.mouse_filter = Control.MOUSE_FILTER_IGNORE; _over.layer = 2; _over.visible = false; _over.add_child(_hole); add_child(_over)


func rules() -> MillSleeve: return game.sim.sleeve
func ends() -> Array: return rules().ids.map(func(n: int) -> MillItem: return game.things.get(n))
func here() -> bool: return rules().there() and game.things.has(rules().ids[0]) and game.things.has(rules().ids[1])
func _own() -> int: return -1 - game.sim.acting
## Is one between the two just now?
func inside() -> bool: return _since > OLD and rules().left(_own()) >= 0.0 or _out.any(func(o: Dictionary) -> bool: return o.what == _own())


## The house's own skins over again, for what is carried out of it: that takes its light from wherever it is.
static var _fit: Fitted
static func fitted() -> Fitted:
	if _fit == null: _fit = Fitted.new(MillGateRoom.ROOM)
	return _fit


## Solid as a drum, and behind its front only: its feet are no more to walk into than they are to see.
static func solid(on: Node3D) -> void:
	var drum := CylinderShape3D.new(); drum.radius = 0.655; drum.height = 0.14; var c := CollisionShape3D.new(); c.shape = drum; c.transform = Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, -0.07)); on.add_child(c)
	for x: float in [-0.34, 0.34]: var b := BoxShape3D.new(); b.size = Vector3(0.09, 0.05, 0.37); var f := CollisionShape3D.new(); f.shape = b; f.position = Vector3(x, -0.645, -0.185); on.add_child(f)


# --- on the clock of the physics --------------------------------------------------------------------

func step(dt: float) -> void:
	_told -= dt; _since += dt; if not here(): return
	var s := rules(); var e := ends(); for k in 2: s.hoops[k] = (e[k] as MillItem).transform.orthonormalized(); _weigh(k, e[k]); _lies[k] = _lying(e[k])
	if not game.follows(): for k in 2: _things(k, e[k], dt)
	for o in s.step(dt): comes(o)
	for o in _out.duplicate(): if _comes(o): _out.erase(o); rules().placed(o.what)
	if inside(): game.body.position = s.hoops[_bound()].origin; game.body.velocity = Vector3.ZERO; game._was_at = game.body.position; return
	for k in 2: _goes(k, e[k], dt)
	_remember(e)


func _bound() -> int:
	for c in rules().coming: if c.what == _own(): return c.to
	for o in _out: if o.what == _own(): return o.to
	return 0


## What is on it pulls it down, and what came out of it lets it up.
func _weigh(k: int, t: MillItem) -> void:
	var now := rules().weighs(k); t.mass = MillSleeve.KG + absf(rules().bears[k]); t.linear_damp = 1.6 if now < 0.0 else 0.15
	var ring := game.sim.gate.ring
	if rules().set_[k]:
		if t.carried or _theirs(t.id):
			rules().set_[k] = false
			if ring.rider == k: ring.rider = MillRing.NOBODY
		elif ring.rider == k and not game.follows():
			var on := ring.seat(); on.origin += MillGate.AT
			if t.freeze: t.transform = on
			else: t.stand(on)
		elif not t.freeze and not game.follows(): t.stand(t.transform)
		return
	if t._new > 0 or t.freeze: return
	if not t.carried: t.physics_material_override.friction = SLIDES
	if not t.carried and t.linear_velocity.length() < SLOW and t.get_contact_count() > 0: set_down(t, true); if rules().set_[k]: return
	if not t.carried: t.gravity_scale = now / t.mass; if absf(t.gravity_scale - 1.0) > 0.01: t.sleeping = false


func _theirs(id: int) -> bool: return game.net != null and game.net.taken(id)


## What of the whole world's weight one feels, with a hoop in hand.
func bears_up() -> float:
	if not here() or game.carrying < 0: return 1.0
	var k := rules().which(game.carrying); if k < 0 or game._tow != null: return 1.0
	var own: float = MillMap.SHAPES[game.sim.shape].weighs; return (own + rules().weighs(k)) / (own + MillSleeve.KG + absf(rules().bears[k]))


## The faster toward this hoop of how it goes now and how it went a tick ago.
func _pace(id: int, now: Vector3, hoop: MillItem) -> Vector3: var was: Vector3 = _went.get(id, now); return was if was.dot(hoop.basis.z) < now.dot(hoop.basis.z) and (was - now).length() > 0.5 else now
func _remember(e: Array) -> void:
	_went.clear(); _went[-1] = game.body.velocity; for id: int in game.things: var t: MillItem = game.things[id]; if not t.freeze and e.any(func(h: MillItem) -> bool: return h.position.distance_squared_to(t.position) < 36.0): _went[id] = t.linear_velocity
	if game.net != null and game.net.host and game.net.hands.item >= 0 and game.things.has(game.net.hands.item): var held: MillItem = game.things[game.net.hands.item]; _went[held.id] = ((held.position - _held) / get_physics_process_delta_time()).limit_length(4.0) if held.position.distance_to(_held) < 0.5 else Vector3.ZERO; _held = held.position


## How far a thing reaches from its middle, toward a hoop and across it.
static func reaches(t: MillItem, hoop: Basis) -> Vector2:
	var half := t.model.mesh.get_aabb().size * 0.5; var b := hoop.inverse() * t.basis; var far := Vector3.ZERO; for a in 3: far += (b[a] as Vector3).abs() * half[a]
	return Vector2(far.z, maxf(far.x, far.y) * 0.86)


func _things(k: int, hoop: MillItem, dt: float) -> void:
	var s := rules(); for id: int in game.things.keys():
		var t: MillItem = game.things[id]; if s.which(id) >= 0 or not t.visible or (t.freeze and not t.carried and not _theirs(id)) or t.position.distance_squared_to(hoop.position) > 25.0 or game.sim.items[id].where != "world" or (t is MillLength and (t as MillLength).is_held()): continue
		var far := reaches(t, hoop.basis.orthonormalized()); var middle := t.to_global(t.center_of_mass); if _is_fresh(id, k, t, middle, far, dt): continue
		var full := _pace(id, t.linear_velocity, hoop); var goes := full - hoop.linear_velocity; if not s.takes(k, middle, far.x + goes.length() * dt * 1.5, goes + Vector3.DOWN * 0.1): continue
		var no := s.send(k, id, Transform3D(t.basis.orthonormalized(), middle), full, game.sim.weight(id), far.y); if no != "": _refuses(k, no); continue
		_slip(t, hoop, goes); if game.carrying == id: game.let_go()
		game.sim.items[id].where = MillSleeve.IN; t.stand(t.transform, false); game.air.at("motion", hoop.position, 0.8, 0.55, 18.0); hoop.apply_central_impulse(goes.limit_length(6.0) * t.mass * 0.25)


func _is_fresh(id: int, k: int, t: MillItem, middle: Vector3, far: Vector2, dt: float) -> bool:
	if not _fresh.has(id) or _fresh[id][0] != k: return false
	var f: Array = _fresh[id]; f[1] -= dt; var p := rules().hoops[k].affine_inverse() * middle; var off := p.z > far.x + MillSleeve.NIGH + OFF or Vector2(p.x, p.y).length() > MillSleeve.RIM + far.y
	if t.carried or _theirs(id) or off and f[1] <= 0.0: _fresh.erase(id); return false
	return true


## Oneself, walked or fallen into one.
func _goes(k: int, hoop: MillItem, dt: float) -> void:
	if game.carrying == hoop.id or game.dream.lying() or game.sighting: return
	var s := rules(); var small := game.climbing(); var up := game.stance().y; var at := game.body.position + up * (MillClimb.HIGH if small else MIDDLE); var n := hoop.basis.z.normalized(); var far := MillSleeve.CLIMBER if small else ROUND + TALL * absf(n.y); var full := _pace(-1, game.body.velocity, hoop); var goes := full - hoop.linear_velocity
	if not s.takes(k, at, far + goes.length() * dt * 1.5, goes + Vector3.DOWN * 0.1): return
	var no := game.ask("enter", [k, Transform3D(Basis(Vector3.UP, game.yaw), at), full.limit_length(11.9)]); if no != "": _refuses(k, no); return
	if game.carrying >= 0 or not game.holding.is_empty(): game.let_go()
	game.air.at("motion", hoop.position, 1.0, 0.4, 18.0)


func _refuses(_k: int, why: String) -> void: if _told <= 0.0: _told = 3.0; game.hud.tell(why, "warn")


## A thing goes on into the hoop it went into, for as long as it can be seen to. From behind there is the back of the hoop before it.
func _slip(t: MillItem, hoop: MillItem, goes: Vector3) -> void:
	var m := t.model.duplicate(0) as MeshInstance3D; m.top_level = true; add_child(m); m.global_transform = t.global_transform * t.model.transform; _slips.append({"it": m, "goes": goes if goes.length() > 0.5 else -hoop.basis.z.normalized() * 0.5, "left": clampf(t.size * 2.0 / maxf(goes.length(), 0.5), 0.05, 0.8)})


## What the rules say has come: put before the hoop it came to, if there is room. If there is none it shoves the hoop away, and waits.
func comes(o: Dictionary) -> void: _out.append(o.merged({"waits": 0.0}))
func _comes(o: Dictionary) -> bool:
	var hoop: MillItem = ends()[o.to]; var n := hoop.basis.z.normalized(); var mine: bool = o.what == _own(); var t: MillItem = game.things.get(o.what); if mine and _since < OLD or not mine and (t == null or game.follows()): return true
	var far := (MillSleeve.CLIMBER if game.climbing() else ROUND + TALL * absf(n.y)) if mine else reaches(t, hoop.basis.orthonormalized()).x; var from := hoop.position + n * 0.03; var ask := PhysicsRayQueryParameters3D.create(from, from + n * (far * 2.0 + 0.05), 1); ask.exclude = [hoop.get_rid(), game.body.get_rid()]
	var local := (rules().hoops[o.to] as Transform3D).affine_inverse() * (o.at as Transform3D); if not get_world_3d().direct_space_state.intersect_ray(ask).is_empty() and o.waits < 4.0:
		o.waits += get_physics_process_delta_time(); if not hoop.freeze: hoop.sleeping = false; hoop.apply_central_impulse(-n * hoop.mass * 0.35)
		return false
	var at := (rules().hoops[o.to] as Transform3D) * Vector3(local.origin.x, local.origin.y, far + MillSleeve.CLEAR); game.air.at("motion", hoop.position, 0.8, 0.8, 18.0)
	if mine: _kicks(o.to, o.speed, MillMap.SHAPES[game.sim.shape].weighs); _since = 0.0; _arrive(at, o.speed, o.at.basis); return true
	_fresh[o.what] = [o.to, STAYS]; _kicks(o.to, o.speed, game.sim.weight(o.what)); game.sim.items[o.what].where = "world"; t.stand(Transform3D((o.at as Transform3D).basis, at) * Transform3D(Basis.IDENTITY, -t.center_of_mass)); t.loose(); t.gravity_scale = 1.0; t.linear_velocity = o.speed; t.reset_physics_interpolation(); _new_out(t, -n * (far * 2.0 + MillSleeve.CLEAR), (o.speed as Vector3).length()); return true


## What is thrown out of a hoop on the bar throws the bar the other way.
func _kicks(k: int, speed: Vector3, kg: float) -> void:
	var ring := game.sim.gate.ring; if ring.rider != k or game.follows(): return
	ring.kick(-speed.x * kg); game.air.at("clank2", MillGate.AT + ring.plate(), clampf(absf(speed.x) * kg / 900.0, 0.1, 1.0), 0.45, 60.0)


## It is seen to come out of the hoop, though it is already before it.
func _new_out(t: MillItem, by: Vector3, pace: float) -> void: _slips.append({"thing": t, "by": by, "pace": maxf(pace, 1.5) * 0.5 + 1.0})


func _arrive(at: Vector3, speed: Vector3, turn: Basis) -> void:
	var way := -turn.z; var small := game.climbing(); game.yaw = atan2(-way.x, -way.z) if Vector2(way.x, way.z).length() > 0.2 else game.yaw
	game.body.position = at - Vector3(0, MillClimb.HIGH if small else MIDDLE, 0); game._was_at = game.body.position; game.body.velocity = speed; game._eye = INF; game.body.reset_physics_interpolation(); game.air.at("grab", at, 0.4, 0.6)


## How one is held, with its mouth to whoever holds it: up on its feet over the floor that is looked at, its back to the wall or the roof that is
## looked at, and flat over the floor for one who looks straight down. So it is seen where it will hold before it is let go of.
func held(t: MillItem, to: Vector3) -> Variant:
	if rules().which(t.id) < 0 or game.climbing() or game.floats.on >= 0.0 or game.rock.pull(game.body.position) < 0.5 and not game.floats.footed: return null
	var c := game.camera; var level := Basis(Vector3.UP, game.yaw); var ask := PhysicsRayQueryParameters3D.create(c.position, c.position - c.basis.z * POINTS, 1); ask.exclude = [game.body.get_rid(), t.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
	if hit.is_empty(): return Transform3D(level, to)
	var n: Vector3 = hit.normal; var at: Vector3 = hit.position; var stands := n.y > 0.75 and game.pitch > FLAT; if stands or n.y > 0.75: var off := at - c.position; off.y = 0.0; at += off.normalized() * maxf(0.0, CLEARS - off.length()) if off.length() > 0.01 else -level.z * CLEARS
	var turn := Basis(Quaternion(Vector3.UP, n)) * level if stands else _back_to(n, level); return Transform3D(turn, at + n * ((0.67 if stands else 0.142) + 0.05)) * Transform3D(Basis.IDENTITY, t.center_of_mass)


static func _back_to(n: Vector3, level: Basis) -> Basis: var y := (Vector3.UP if absf(n.y) < 0.75 else -level.z).slide(n).normalized(); return Basis(y.cross(n), y, n)


## Put down against steel it holds there, square to it: on its feet, or flat on its back. That goes for a wall and a roof as well.
## `itself`: nobody put it there, and it does not hold to a slope.
func set_down(t: MillItem, itself := false) -> void:
	var k := rules().which(t.id); if k < 0: return
	var b := t.basis.orthonormalized(); var best := {}; var how := -1; var near := 9.0
	for j in 2:
		var way: Vector3 = -b.y if j == 0 else -b.z; var deep: float = 0.67 if j == 0 else 0.14; var ask := PhysicsRayQueryParameters3D.create(t.position, t.position + way * (deep + FINDS), 1); var hit := get_world_3d().direct_space_state.intersect_ray(ask)
		if hit.is_empty() or (hit.normal as Vector3).dot(-way) < 0.75 or itself and absf(hit.normal.y) > STEEP and absf(hit.normal.y) < LEVEL: continue
		var off := t.position.distance_to(hit.position) - deep; if off < near: near = off; best = hit; how = j
	if how < 0: return
	# On the plate of the ring's bar it goes along with that, square in the middle of it.
	var ring := game.sim.gate.ring; if (best.collider as Node).has_meta(MillRingRoom.PLATE) and ring.rider == MillRing.NOBODY and absf(best.normal.x) > 0.9:
		ring.rider = k; ring.looks = signf(best.normal.x); rules().set_[k] = true; var on := ring.seat(); t.stand(Transform3D(on.basis, MillGate.AT + on.origin)); game.air.at("clank2", t.position, 0.8, 0.7, 24.0); return
	# On either of the places made for one it goes square, too.
	if (best.collider as Node).has_meta(MillLead.POST):
		var j: int = best.collider.get_meta(MillLead.POST); var to := MillRing.post(j)
		if (j == 0 or not ring.strap) and (best.normal as Vector3).dot(to.basis.z) > 0.8 and rules().stands_at(to.origin) in [-1, k]: rules().set_[k] = true; t.stand(to); rules().hoops[k] = to; game.air.at("clank2", t.position, 0.9, 0.55, 24.0); return
	var n: Vector3 = best.normal; var turn := Basis(Quaternion(b.y if how == 0 else b.z, n)) * b; rules().set_[k] = true; t.stand(Transform3D(turn.orthonormalized(), (best.position as Vector3) + n * (0.67 if how == 0 else 0.142))); game.air.at("clank2", t.position, 0.6, 0.8, 16.0)


# --- as it is seen ----------------------------------------------------------------------------------

## With steel close behind it, its feet are in the way. That goes by where it is and not by who put it there, so that both droids see the same.
func _lying(t: MillItem) -> bool: var b := t.basis.orthonormalized(); var ask := PhysicsRayQueryParameters3D.create(t.position, t.position - b.z * 0.24, 1); ask.exclude = [t.get_rid()]; return not get_world_3d().direct_space_state.intersect_ray(ask).is_empty()
func _foot(k: int, t: MillItem, dt: float) -> void:
	_folds[k] = move_toward(_folds[k], float(_lies[k]), dt * 4.0); var turn := smoothstep(0.0, 1.0, _folds[k]) * PI * 0.5; for f: Node in t.model.get_children(): if f is MeshInstance3D: (f as MeshInstance3D).rotation.y = turn



## Where one looks from on the way: out of the hoop one is bound for.
func eye() -> Transform3D: var h: Transform3D = rules().hoops[_bound()]; return Transform3D(h.basis * Basis(Vector3.UP, PI) * Basis.from_euler(Vector3(game.pitch * 0.3, 0, 0)), h.origin + h.basis.z * 0.05)


func _make() -> void:
	var e := game.world.environment.duplicate() as Environment; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.tonemap_exposure = 1.0 / MillLate.HOLDS; e.tonemap_white = 1.0; e.glow_enabled = false; e.ssao_enabled = false; e.ssil_enabled = false; e.ssr_enabled = false; e.sdfgi_enabled = false; e.volumetric_fog_enabled = false; e.adjustment_enabled = false
	for k in 2: var l := MillLate.new(); add_child(l); l.setup(e, k * 0.5 / MillLate.RATE); l.camera.cull_mask = ~MillArms.OWN; late.append(l)
	for k in 2:
		var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * MillSleeve.RIM * 2.02; m.mesh = q; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; var p := ShaderMaterial.new(); p.shader = load("res://mill/late.gdshader"); m.material_override = p
		p.set_shader_parameter("kept", late[1 - k].kept); p.set_shader_parameter("slope", tan(deg_to_rad(MillLate.WIDE * 0.5))); p.set_shader_parameter("gain", MillLate.HOLDS); _paint.append(p); _faces.append(m); (ends()[k] as MillItem).add_child(m)
	_me = MillMate.new(); add_child(_me); _me.setup(game, game.sim.acting); game.camera.cull_mask &= ~SELF


func show_as(dt: float) -> void:
	for s in _slips.duplicate():
		if s.has("it"): s.left -= dt; (s.it as Node3D).global_position += s.goes * dt; if s.left <= 0.0: (s.it as Node).queue_free(); _slips.erase(s)
		if s.has("thing"):
			var t: MillItem = s.thing if is_instance_valid(s.thing) else null; if t == null: _slips.erase(s); continue
			s.by = (s.by as Vector3).move_toward(Vector3.ZERO, s.pace * dt); t.model.position = t.global_basis.inverse() * (s.by as Vector3); if s.by == Vector3.ZERO: _slips.erase(s)
	var on := inside(); _over.visible = on
	if on: var left := maxf(rules().left(_own()), 0.0) / MillSleeve.LATE; var m := _hole.material as ShaderMaterial; m.set_shader_parameter("open", pow(1.0 - left, 2.2)); m.set_shader_parameter("ratio", _hole.size.x / maxf(_hole.size.y, 1.0))
	if game.net != null and game.net.mate.here: game.net.mate.visible = rules().left(-1 - game.net.mate.who) < 0.0
	if not here(): return
	if late.is_empty(): _make()
	var eye_ := game.camera.global_position; var e := ends(); var near := e.any(func(t: MillItem) -> bool: return t.visible and t.global_position.distance_to(eye_) < NEAR); _see_self(near and not on, dt)
	for k in 2:
		_foot(k, e[k], dt); late[k].step(dt, (e[k] as MillItem).get_global_transform_interpolated(), near); var o := late[1 - k].of(MillSleeve.LATE); _faces[k].visible = near; _paint[k].set_shader_parameter("there", 0.0 if o.is_empty() else 1.0); _paint[k].set_shader_parameter("wide", rules().wide(k))
		if not o.is_empty(): _paint[k].set_shader_parameter("first", o[0]); _paint[k].set_shader_parameter("second", o[1]); _paint[k].set_shader_parameter("between", o[2])


## Oneself, as only a hoop sees one.
func _see_self(now: bool, dt: float) -> void:
	if not now:
		if _me.here: _me.leave()
		return
	if not _me.here: _me.arrive(game.body.position)
	var m := MillWire.pose_of(game.body.position, game.yaw, game.pitch, game.climb.frame if game.climbing() else Basis.IDENTITY, false); if game.carrying >= 0 and game.things.has(game.carrying): m.hold = [game.carrying, (game.things[game.carrying] as MillItem).transform.orthonormalized()]
	_me._pads = 0.0; _me.hear(m); _me.body.position = game.body.position; if _me._shape != game.sim.shape: _me._be(game.sim.shape); _own_layer()
	_me.body.collision_layer = 0; _me._capsule.disabled = true; _me.show_as(dt)
func _own_layer() -> void: for g: Node in _me.find_children("*", "GeometryInstance3D", true, false): (g as GeometryInstance3D).layers = SELF; (g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
