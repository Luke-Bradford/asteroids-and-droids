class_name StalkerModel
extends Node3D
## The thing in the dark: its body from tools/blender/stalker.py, and how it carries itself. Tell
## it where its front is, every frame, and the rest of it follows. It has no mind and no solidity.
## Everything is worked out in the world's own space, then handed to the bones.

const PATH := "res://assets/models/stalker/stalker.glb"
## How far its front rides above what it walks on: give `move` a place this far off the surface.
const RIDE := 0.36
## Moved further than this in one frame it has not walked there: it starts afresh.
const JUMP := 3.0
## It has two ways of carrying itself. On level ground and in no hurry it stands up on its limbs, as a bear does, its head low
## in front of its shoulders. On a wall, in flight, or when it hides (`low`), it lies close and spreads them.
## Where each limb likes to stand, from its own shoulder: out to the side, and ahead. Front pair, back pair.
const STAND: Array[Vector2] = [Vector2(0.06, 0.09), Vector2(0.08, 0.075)]
const STAND_LOW: Array[Vector2] = [Vector2(0.33, 0.28), Vector2(0.33, 0.14)]
## How far the back rises above its front or hangs below that, at each bone of it: highest over the shoulders.
const CARRY: Array[float] = [0.0, 0.055, 0.13, 0.155, 0.14, 0.105, 0.03, -0.06, -0.155]
const CARRY_LOW: Array[float] = [0.0, 0.035, 0.05, 0.005, -0.02, -0.03, -0.095, -0.185, -0.26]
## Faster than this it begins to flatten, and at this it is flat: metres a second.
const FLAT_OUT := Vector2(2.4, 3.8)
const TRAIL_STEP := 0.04
const TRAIL_MOST := 110

## Keep down and spread out, whatever it stands on: it hides, or is afraid.
var low := false
var skeleton: Skeleton3D
var skin: MeshInstance3D
## Where each bone's root lies when nothing is bent, by name; everything it measures comes from here.
var _rest := {}
var _bones := {}
var _turn := Basis.IDENTITY
var _gap := 0.2
var _spine: Array[Transform3D] = []
var _nodes := PackedVector3Array()
var _trail := PackedVector3Array()
var _ups := PackedVector3Array()
## Which way is off the surface, at each bone of the back.
var _over: Array[Vector3] = []
## How far it stands up, all of it, and at each bone of the back: 0 flat, 1 upright.
var _up := 0.0
var _rise := PackedFloat32Array()
## How much lower than its front would have it the ground is under its shoulders, and under its hips.
var _drop := Vector2.ZERO
var _limbs: Array[Dictionary] = []
var _hands: Array[Dictionary] = []
var _feelers: Array[Dictionary] = []
var _front := Transform3D.IDENTITY
var _placed := false
var _still := false
var _pace := Vector3.ZERO
## How fast it is turning about what it stands on, radians a second, to the left.
var _spin := 0.0
var _gone := 0.0
var _clock := 0.0
var _taste := 0.0
var _held: Node3D
var _held_size := Vector3.ZERO
var _grip := 0.0
var _look: Variant = null
var _facing := Vector3.ZERO
var _keen := 0.0
var _to_bones := Transform3D.IDENTITY


func build() -> void:
	if skeleton: return
	var from := (load(PATH) as PackedScene).instantiate(); skeleton = from.find_children("*", "Skeleton3D", true, false)[0]; skeleton.get_parent().remove_child(skeleton); skeleton.owner = null; skeleton.transform = Transform3D.IDENTITY; add_child(skeleton); from.free()
	skin = skeleton.find_children("*", "MeshInstance3D", true, false)[0]; skin.owner = null; skin.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; skin.lod_bias = 128.0
	var m := ShaderMaterial.new(); m.shader = load("res://kit/hide.gdshader"); skin.material_override = m
	for i in skeleton.get_bone_count():
		var at := skeleton.get_bone_global_rest(i); _rest[skeleton.get_bone_name(i)] = at.origin; _bones[skeleton.get_bone_name(i)] = i
		if skeleton.get_bone_name(i) == "S0": _turn = at.basis.orthonormalized()
	while _rest.has("S%d" % _spine.size()): _spine.append(Transform3D.IDENTITY); _nodes.append(Vector3.ZERO); _rise.append(0.0)
	_gap = (_rest.S1 as Vector3).distance_to(_rest.S0)
	for k in 4:
		var l := _chain("L%d_" % k); l.side = signf((l.root as Vector3).x); l.rear = k / 2; l.reach.append((_rest["L%d_2" % k] as Vector3).distance_to(_rest["L%d_d0" % k]))
		l.fingers = [_bones["L%d_d0" % k], _bones["L%d_d1" % k], _bones["L%d_d2" % k]]; l.merge({"tip": Vector3.ZERO, "from": Vector3.ZERO, "goal": Vector3.ZERO, "up": Vector3.UP, "goal_up": Vector3.UP, "t": 1.0, "time": 0.5, "lift": 0.1, "high": 0.0}); _limbs.append(l)
	for k in 2: var h := _chain("A%d_" % k); h.side = signf((h.root as Vector3).x); h.reach.append(0.15); h.at = Vector3.ZERO; _hands.append(h)
	while _rest.has("F%d_0" % _feelers.size()): var f := _chain("F%d_" % _feelers.size()); f.reach.append(f.reach[1]); f.turn = atan2((f.root as Vector3).y, (f.root as Vector3).x); f.out = Vector2((f.root as Vector3).x, (f.root as Vector3).y).length() / 0.036; _feelers.append(f)


## A row of three bones: which they are, where the first is rooted, and the first two lengths.
func _chain(name: String) -> Dictionary:
	var a: Vector3 = _rest[name + "0"]; var b: Vector3 = _rest[name + "1"]; var c: Vector3 = _rest[name + "2"]; var reach: Array[float] = [a.distance_to(b), b.distance_to(c)]
	return {"bones": [_bones[name + "0"], _bones[name + "1"], _bones[name + "2"]], "root": a, "reach": reach}


## Dead still, but for the feelers.
func still(on: bool) -> void: _still = on


## Its two short limbs take hold of a thing, which then goes where its front goes. Null lets go. A loose body must be frozen by whoever gives it.
func hold(what: Node3D) -> void:
	_held = what; _held_size = Vector3.ZERO
	if not what: return
	var box := AABB(); var first := true
	for v in [what] + what.find_children("*", "VisualInstance3D", true, false):
		if not v is VisualInstance3D or v is Light3D: continue
		var b := (what.global_transform.affine_inverse() * (v as VisualInstance3D).global_transform) * (v as VisualInstance3D).get_aabb(); box = b if first else box.merge(b); first = false
	_held_size = (box.size * what.global_transform.basis.get_scale()).clampf(0.0, 0.6)


## The sheaf of feelers turns to a point in the world and closes on it. Null: nothing in particular.
func look_at_point(p: Variant) -> void: _look = p if p is Vector3 and (p as Vector3).is_finite() else null


## Its front goes to `to`: -z ahead, y away from the surface, RIDE above it. `ground` is func(from: Vector3, way: Vector3) -> Variant,
## a line as long as `way`, giving the place it strikes or null.
func move(to: Transform3D, dt: float, ground: Callable) -> void:
	if not skeleton or not to.is_finite() or absf(to.basis.determinant()) < 1e-6 or not is_finite(dt): return
	to = to.orthonormalized(); dt = clampf(dt, 0.0, 0.1); _taste += dt * (0.55 if _still else 1.0); _to_bones = skeleton.global_transform.affine_inverse()
	var went := to.origin - _front.origin; var afresh := not _placed or went.length() > JUMP
	if _still and not afresh: _feel(dt); return
	_clock += dt; global_transform = to; _to_bones = skeleton.global_transform.affine_inverse()
	if afresh: _pace = Vector3.ZERO; _spin = 0.0; _start(to)
	elif dt > 0.0: var ahead := -_front.basis.z; ahead = _unit(ahead - to.basis.y * ahead.dot(to.basis.y), -to.basis.z); _spin = lerpf(_spin, clampf(ahead.signed_angle_to(-to.basis.z, to.basis.y) / dt, -7.0, 7.0), 1.0 - exp(-dt * 14.0)); _pace = _pace.lerp((went / dt).limit_length(9.0), 1.0 - exp(-dt * 9.0)); _gone += went.length()
	_front = to; _placed = true; if afresh: _drop = Vector2.ZERO
	_follow(to, dt, went, afresh); _settle(dt, ground)
	if afresh: for l in _limbs: _plant(l, ground)
	else: _walk(dt, ground)
	_set_back()
	for l in _limbs: _draw_limb(l, INF if afresh else dt * (2.2 + _pace.length() * 3.5))
	_handle(dt); _feel(dt)


# --- the back ----------------------------------------------------------------------------------

func _start(to: Transform3D) -> void:
	_trail.clear(); _ups.clear()
	for k in range(50, -1, -1): _trail.append(to.origin + to.basis.z * k * TRAIL_STEP); _ups.append(to.basis.y)


## The back lies along the way the front has come. Backing up, it is pushed back down that same way.
func _follow(to: Transform3D, dt: float, went: Vector3, afresh: bool) -> void:
	if went.dot(to.basis.z) > 0.0 and not afresh: while _trail.size() > 3 and (to.origin - _trail[-1]).dot(_trail[-2] - _trail[-1]) > 0.0: _trail.remove_at(_trail.size() - 1); _ups.remove_at(_ups.size() - 1)
	if to.origin.distance_to(_trail[-1]) > TRAIL_STEP: _trail.append(to.origin); _ups.append(to.basis.y)
	while _trail.size() > TRAIL_MOST: _trail.remove_at(0); _ups.remove_at(0)
	var stands := 0.0 if low else 1.0 - smoothstep(FLAT_OUT.x, FLAT_OUT.y, _pace.length()); _up = stands if afresh else move_toward(_up, stands, dt * 1.1); _rise[0] = _upright(to.basis.y)
	var n := _nodes.size(); var i := _trail.size() - 1; var a := to.origin; var ua := to.basis.y; var walked := 0.0; var last := to.basis.z; var ups: Array[Vector3] = [to.basis.y]; _nodes[0] = to.origin; var fast := clampf(_pace.length() / 3.0, 0.0, 1.0)
	for k in range(1, n):
		var s := k * _gap
		while i > 0 and walked + a.distance_to(_trail[i]) < s: walked += a.distance_to(_trail[i]); a = _trail[i]; ua = _ups[i]; i -= 1
		var way := _trail[i] - a; var far := way.length(); var over := s - walked; var p: Vector3
		if far < 0.001: p = a + last * over
		elif i == 0 and over > far: p = a + way / far * over
		else: p = a + way * (over / far)
		var up := _unit(ua.lerp(_ups[i], clampf(over / maxf(far, 0.001), 0.0, 1.0)), to.basis.y)
		# Just behind the front it lies straight back from the way the front is facing, whatever way it came.
		p = p.lerp(to.origin + to.basis.z * s, pow(maxf(0.0, 1.0 - s / 0.75), 1.5)); var side := up.cross(last); var weight := s / (n * _gap)
		_rise[k] = _upright(up); p += up * (_carry(k) - _sunk(s) * _rise[k]) + side * sin(_gone * 3.1 - s * 3.4 + 0.6 * sin(_clock * 0.37)) * weight * lerpf(0.055, 0.12, fast) * (1.0 - 0.6 * _rise[k])
		if not afresh: p = _nodes[k].lerp(p, 1.0 - exp(-dt * lerpf(38.0, 11.0, weight)))
		# No link of it stretches, and none bends further than a spine would.
		var d := _unit(p - _nodes[k - 1], last); var most := 0.62 if k > 1 else 0.45; var bend := last.angle_to(d)
		if bend > most:
			# Turning right round on the spot it curls sideways along the surface, not up over its own back.
			var cross := last.cross(d); var straight := last.rotated(_unit(cross, up), most); var flat := last.rotated(up, most if cross.dot(up) >= 0.0 else -most); flat += up * (clampf(d.dot(up), -0.35, 0.35) - flat.dot(up)); d = _unit(straight.lerp(flat, smoothstep(1.0, 1.7, bend)), last)
		_nodes[k] = _nodes[k - 1] + d * _gap; last = d; ups.append(up)
	_over = ups
	for k in n:
		var z := _unit(_nodes[mini(k + 1, n - 1)] - _nodes[maxi(k - 1, 0)], to.basis.z)
		if k == 0: z = _unit(z + to.basis.z, z)
		_spine[k] = Transform3D(_basis(z, ups[k].cross(z)), _nodes[k])


## How far it stands up where the surface faces this way: not at all on a wall.
func _upright(up: Vector3) -> float: return smoothstep(0.0, 1.0, _up) * smoothstep(0.80, 0.97, up.y)
func _carry(k: int) -> float: k = mini(k, CARRY.size() - 1); return lerpf(CARRY_LOW[k], CARRY[k], _rise[k])
## Its front may be led up over a step before its feet are on it: the back goes by the ground beneath, and only the head by the front.
func _sunk(s: float) -> float:
	var a: float = (_limbs[0].root as Vector3).z; var b: float = (_limbs[2].root as Vector3).z; return _drop.x * smoothstep(0.0, a, s) if s < a else lerpf(_drop.x, _drop.y, smoothstep(a, b, s))
func _settle(dt: float, ground: Callable) -> void:
	if not ground.is_valid(): return
	for pair in 2:
		var l := _limbs[pair * 2]; var k := _bone_of(l); if _rise[k] < 0.05: _drop[pair] = move_toward(_drop[pair], 0.0, dt); continue
		var mid := _on_back(Vector3(0, 0, (l.root as Vector3).z)); var hit: Variant = ground.call(mid, -_over[k] * 1.3)
		if hit is Vector3 and (hit as Vector3).is_finite(): _drop[pair] = lerpf(_drop[pair], clampf(_drop[pair] + (mid - (hit as Vector3)).dot(_over[k]) - RIDE - _carry(k), -0.10, 0.42), 1.0 - exp(-dt * 10.0))


## The bone of the back a limb hangs from.
func _bone_of(l: Dictionary) -> int: return clampi(roundi((l.root as Vector3).z / _gap), 0, _spine.size() - 1)


## Its weight goes over on to the limb that stands, off whichever is in the air; and it breathes; then the bones.
func _set_back() -> void:
	var n := _spine.size()
	for k in n:
		var lean := 0.0
		for l in _limbs: lean += l.side * l.high * exp(-pow((k * _gap - (l.root as Vector3).z) / 0.28, 2.0))
		_spine[k].origin -= (_spine[k].basis.x * lean * 0.42 + _over[k] * absf(lean) * 0.10) * _rise[k]
		var full := 1.0 + 0.022 * sin(_clock * 1.25 - k * 0.8); var b := _spine[k].basis.rotated(_spine[k].basis.z, -lean * lerpf(0.9, 0.45, _rise[k])); _spine[k].basis = b
		_lay(_bones["S%d" % k], Transform3D(b.scaled_local(Vector3(full, full, 1.0)), _spine[k].origin))


## Where a place on the resting body has got to, bent just as the skin round it is.
func _on_back(rest: Vector3) -> Vector3:
	var f := clampf(rest.z / _gap, 0.0, _spine.size() - 1.001); var k := int(f); var t := smoothstep(0.0, 1.0, f - k)
	return (_spine[k] * (rest - Vector3(0, 0, k * _gap))).lerp(_spine[k + 1] * (rest - Vector3(0, 0, (k + 1) * _gap)), t)


func _frame(s: float) -> Basis: return _spine[clampi(roundi(s / _gap), 0, _spine.size() - 1)].basis


# --- limbs -------------------------------------------------------------------------------------

## Where a limb should be standing: beside and ahead of its shoulder, on the surface as far as anyone knows.
func _home(l: Dictionary) -> Vector3:
	var root: Vector3 = l.root; var b := _stance(l); var at := _on_back(root); var k := _bone_of(l); var likes := STAND_LOW[l.rear].lerp(STAND[l.rear], _rise[k]); var drop := RIDE + _carry(k) + root.y
	return at + b.x * l.side * likes.x - b.z * likes.y - b.y * drop


## Which way is ahead and up for a limb. The front pair go by the front: it turns a corner before its shoulders do, and they reach where it is looking.
## Upright on the surface, however its back is leaning.
func _stance(l: Dictionary) -> Basis:
	if l.rear == 0: return _front.basis
	var k := clampi(roundi((l.root as Vector3).z / _gap), 0, _spine.size() - 1); var up := _over[k]; var z := _spine[k].basis.z; z = _unit(z - up * z.dot(up), _front.basis.z); return Basis(up.cross(z), up, z).orthonormalized()


## A place no further off than the limb can reach, drawn in along the ground.
func _within(l: Dictionary, spot: Vector3) -> Vector3:
	var from := _on_back(l.root); var up := _stance(l).y; var way := spot - from; var down := up * way.dot(up); var most := _long(l) * 0.86
	return from + down + (way - down).limit_length(sqrt(maxf(most * most - down.length_squared(), 0.01)))


## Look for something to stand on at `spot`: along the way there first, for a wall; then down; then nearer in; then back
## round the lip of an edge; then all about, for whatever is nearest; and if there is nothing, where the surface ought to be.
func _seek(l: Dictionary, spot: Vector3, ground: Callable) -> void:
	var root: Vector3 = l.root; var up := _stance(l).y; var also := _over[clampi(roundi(root.z / _gap), 0, _over.size() - 1)]; var from := _on_back(root); l.goal = spot; l.goal_up = up
	if not ground.is_valid(): return
	var over := spot + up * 0.16; var hit: Variant = ground.call(from, over - from)
	if hit is Vector3 and (hit as Vector3).is_finite() and from.distance_to(hit) < from.distance_to(over): l.goal = hit; l.goal_up = _faces(from, hit, up, ground); return
	for near: float in [1.0, 0.72, 0.45]:
		for down: Vector3 in [up, also]:
			var at := from.lerp(spot, near); at += down * (down.dot(from - at) + 0.12); hit = ground.call(at, -down * 1.3)
			if hit is Vector3 and (hit as Vector3).is_finite() and from.distance_to(hit) < _long(l) * 0.95: l.goal = hit; l.goal_up = down; return
			if up.dot(also) > 0.97: break
	var below := spot - up * 0.22; var in_way := from - below; in_way -= up * up.dot(in_way); hit = ground.call(below, in_way * 1.2)
	if hit is Vector3 and (hit as Vector3).is_finite() and from.distance_to(hit) < _long(l) * 0.95: l.goal = hit; l.goal_up = _unit(-in_way, up); return
	var b := _stance(l); var best := INF; var most := _long(l) * 0.93; var side: Vector3 = b.x * l.side
	for way: Vector3 in [-up, -also, -up - also, -up - b.z, -up + b.z, -also - b.z, -also + b.z, -up + side, -also + side, -up - side * 0.6, -also - side * 0.6, -up * 0.5 + b.z, -up * 0.5 - b.z]:
		hit = ground.call(from, way.normalized() * most) if way.length() > 0.1 else null
		if not hit is Vector3 or not (hit as Vector3).is_finite(): continue
		var off := (hit as Vector3).distance_to(spot); if off < best: best = off; l.goal = hit
	if best < INF: l.goal_up = _faces(from, l.goal, up, ground)


## Which way a surface struck from `from` faces, felt out by two more lines beside the first.
func _faces(from: Vector3, hit: Vector3, up: Vector3, ground: Callable) -> Vector3:
	var way := hit - from; var across := _unit(way.cross(up), _front.basis.x) * 0.05; var a: Variant = ground.call(from, (way + across) * 1.3); var b: Variant = ground.call(from, (way + across.cross(_unit(way, up))) * 1.3)
	if not (a is Vector3 and b is Vector3) or not (a as Vector3).is_finite() or not (b as Vector3).is_finite(): return up
	var n := _unit((a as Vector3 - hit).cross(b as Vector3 - hit).normalized(), up); return n if n.dot(way) < 0.0 else -n


func _long(l: Dictionary) -> float: return l.reach[0] + l.reach[1] + l.reach[2]


func _plant(l: Dictionary, ground: Callable) -> void: _seek(l, _home(l), ground); l.tip = l.goal; l.up = l.goal_up; l.t = 1.0; l.high = 0.0


## A tip stays where it stands until it is too far from home; then, if neither neighbour is in the air, it lifts and reaches.
## One that can reach no further lifts whatever the others do.
func _walk(dt: float, ground: Callable) -> void:
	# Turning on the spot its feet have as far to go as if it walked.
	var speed := maxf(_pace.length(), absf(_spin) * 0.42); var fast := clampf(speed / 4.0, 0.0, 1.0); var slack := lerpf(0.15, 0.32, sqrt(fast)); var worst := -1; var most := 1.0
	for k in _limbs.size():
		var l := _limbs[k]
		if l.t < 1.0:
			l.t = minf(1.0, l.t + dt / l.time); var t: float = l.t; var slow := 1.0 - fast; var up: Vector3 = l.goal_up
			# Up, across, and a wait above the spot before it is touched: all the care is in the last part.
			var across := smoothstep(0.06, lerpf(0.95, 0.74, slow), t); var high: float = l.lift * smoothstep(0.0, 0.30, t) * (1.0 - smoothstep(lerpf(0.5, 0.70, slow), 1.0, t)); var feel := smoothstep(0.55, 0.75, t) * (1.0 - smoothstep(0.85, 1.0, t)) * slow * 0.022
			l.tip = (l.from as Vector3).lerp(l.goal, across) + (l.up as Vector3).lerp(up, across) * high + _front.basis.x * sin(t * 26.0 + k) * feel + _front.basis.z * cos(t * 21.0 + k) * feel; l.high = high
			# In the air it goes with the body, and looks again if the body has turned away from where it was to come down.
			var from := _on_back(l.root); l.tip = from + (l.tip as Vector3 - from).limit_length(_long(l) * 0.95)
			if t < 0.75 and from.distance_to(l.goal) > _long(l) * 0.95: _seek(l, _within(l, _home(l)), ground)
			if t >= 1.0: l.tip = l.goal; l.up = up; l.high = 0.0
			continue
		var off := (l.tip as Vector3).distance_to(_home(l)) / slack; var pull := (l.tip as Vector3).distance_to(_on_back(l.root)) / (_long(l) * 0.96)
		if pull > 1.0: off = maxf(off, 3.0 * pull)
		if off > most and (pull > 1.0 or _limbs[k ^ 1].t >= 1.0 and _limbs[k ^ 2].t >= 1.0): worst = k; most = off
	if worst < 0: return
	var l := _limbs[worst]; var ahead := _pace.limit_length(4.5); l.time = clampf(1.05 * slack / maxf(speed, 0.05), 0.11, 0.85 if absf(_spin) < 0.3 else 0.30); l.t = 0.0; l.from = l.tip
	var lead: Vector3 = ahead * l.time + _unit(_pace, Vector3.ZERO) * slack * 0.62 * smoothstep(0.02, 0.4, speed); lead -= _front.basis.y * lead.dot(_front.basis.y) * 0.5
	var home := _home(l); if l.rear == 0: home = _front.origin + (home - _front.origin).rotated(_front.basis.y, clampf(_spin * l.time * 1.2, -0.9, 0.9))
	_seek(l, _within(l, home + lead), ground); l.lift = clampf(0.07 + 0.16 * (l.from as Vector3).distance_to(l.goal), 0.08, 0.26)


## Three bones to a tip. Standing, the elbow points back and the knee ahead, under the back and close to the flank; lying low, both go out to the side.
func _draw_limb(l: Dictionary, most: float) -> void:
	var root: Vector3 = l.root; var b := _frame(root.z); var from := _on_back(root); var stand: Vector3 = l.tip; var up := _unit((l.up as Vector3).lerp(l.goal_up, l.t), b.y); var wrist := stand + up * 0.040
	var k := _bone_of(l); var rise := _rise[k]; var over := _over[k]; var back := _unit(b.z - over * b.z.dot(over), b.z); var out: Vector3 = _unit(over.cross(back), b.x) * l.side
	# Straight back, or ahead: were there anything of down in it, it would lie along the limb itself, and the elbow would swing over.
	var first := _unit((back if l.rear == 0 else -back) + out * lerpf(0.55, 0.22 if l.rear == 0 else 0.36, rise), out)
	var open := 1.0 if l.t >= 1.0 else maxf(0.45, maxf(1.0 - smoothstep(0.0, 0.22, l.t), smoothstep(0.62, 0.96, l.t)))
	var along := _toes(l, up, rise, most); var p := _stand_on(from, wrist, l.reach, first, along, up, lerpf(lerpf(0.95, 1.07, rise) if l.rear == 0 else 0.90, 0.62, pow(sin(PI * minf(l.t, 1.0)), 2.0)), l, most)
	# All three turn about the hinge of the elbow, as they were drawn: so the hide round a joint bends and is never wrung.
	# A limb nearly straight has no hinge to go by: then it is what it would be if it stood.
	var turn := (p[0] - p[1]).normalized().cross((p[1] - p[2]).normalized()); var hinge := _unit(turn + b.x * (1.0 if l.rear == 0 else -1.0) * 0.30 * (1.0 - smoothstep(0.0, 0.40, turn.length())), b.x)
	for j in 3: _lay(l.bones[j], Transform3D(_basis(p[j] - p[j + 1], hinge), p[j]))
	# Toes: spread flat and bowed where it stands, half drawn together while it is in the air.
	var last := _unit(p[3] - p[2], -b.z)
	for j in 3:
		var flat: Vector3 = along.rotated(up, [-0.15, 0.75, -0.95][j] * l.side) - up * [0.19, 0.24, 0.28][j]; var shut: Vector3 = last + b.x * [0.0, 0.09, -0.09][j]; var way := _unit(shut.lerp(flat, open), last); _lay(l.fingers[j], Transform3D(_basis(-way, along.cross(up)), p[3]))


## Which way its toes point: ahead of the body and a little out, more so when it lies low. A foot that stands keeps the way it
## came down, and turns on the spot only when the body has gone a long way round over it.
func _toes(l: Dictionary, up: Vector3, rise: float, most: float) -> Vector3:
	var b := _stance(l); var want: Vector3 = b.x * l.side * lerpf(0.50, 0.16, rise) - b.z; want -= up * want.dot(up)
	# Over an edge ahead may be straight into what it stands on: then they go on the way the limb came.
	if want.length() < 0.35: want = l.tip - _on_back(l.root); want -= up * want.dot(up)
	want = _unit(want, b.x); var is_at := _unit((l.get("toes", want) as Vector3) - up * (l.get("toes", want) as Vector3).dot(up), want)
	var off := is_at.signed_angle_to(want, up); var turn := absf(off) if l.t < 1.0 else maxf(0.0, absf(off) - 0.60)
	if is_finite(most): turn = minf(turn, most * 3.0)
	l.toes = is_at.rotated(up, signf(off) * turn); return l.toes


## Joints for a limb that stands, from the foot up. The heel is behind the toes and above them, leaning back `lean` from upright if
## it may; as the limb trails it tips up over them, no further than it must for the other two bones to reach. Then the elbow, on
## the side `first` points to. Where the joints were is kept in `kept`, and they go no further than `most` from there.
func _stand_on(from: Vector3, to: Vector3, reach: Array[float], first: Vector3, along: Vector3, up: Vector3, lean: float, kept: Dictionary, most: float) -> Array[Vector3]:
	var a := reach[0]; var b := reach[1]; var c := reach[2]; to = from + (to - from).limit_length((a + b + c) * 0.985); var two := to; var best := INF
	var tilt := lean; var step := 0.0
	for k in 17:
		step = (0.12 * ((k + 1) / 2)) * (-1.0 if k % 2 == 1 else 1.0); if lean + step > 1.40: continue
		var short := _short(from, to, reach, along, up, lean + step); if short < best: best = short; tilt = lean + step
		if short <= 0.0: break
	# Only just as far as it must, or it would go by jerks.
	if best <= 0.0 and tilt != lean:
		var bad := tilt - signf(step) * 0.12
		for k in 4:
			var mid := (tilt + bad) * 0.5
			if _short(from, to, reach, along, up, mid) <= 0.0: tilt = mid
			else: bad = mid
	two = to + (up * cos(tilt) - along * sin(tilt)) * c
	# Nothing will do: straight at the shoulder with it.
	if best > 0.02: two = to + _unit(from - to, up) * c
	var way := two - from; var n := _unit(way, -up); var e := clampf(way.length(), 0.05, (a + b) * 0.999); var side := _unit(first - n * first.dot(n), _unit(along - n * along.dot(n), up)); var s := clampf((a * a - b * b + e * e) / (2.0 * e), -a, a); var one := from + n * s + side * sqrt(maxf(0.0, a * a - s * s))
	if kept.has("one") and is_finite(most):
		var went := from - (kept.hung as Vector3); one = (kept.one as Vector3 + went).move_toward(one, most); two = (kept.two as Vector3 + went).move_toward(two, most)
	kept.one = one; kept.two = two; kept.hung = from
	return [from, one, two, to]


## How far the first two bones are from fitting between the shoulder and a heel that leans so far back; nothing or less if they fit.
static func _short(from: Vector3, to: Vector3, reach: Array[float], along: Vector3, up: Vector3, tilt: float) -> float:
	var d := from.distance_to(to + (up * cos(tilt) - along * sin(tilt)) * reach[2]); return maxf(d - (reach[0] + reach[1]) * 0.985, (reach[0] + reach[1]) * 0.42 - d)


## Joints for three bones between two places. `first` is the way the first bone would like to go; it gives way as far as the reach
## demands and no further. The second joint hangs down and toward `lie`, but not into the floor at `floor_at`. Where the joints were is
## kept in `kept`, and they go no further than `most` from there: a limb that must change its mind swings over, it does not jump.
func _bend(from: Vector3, to: Vector3, reach: Array[float], first: Vector3, out: Vector3, lie: Vector3, up: Vector3, floor_at: Vector3, kept: Dictionary, most: float) -> Array[Vector3]:
	var a := reach[0]; var b := reach[1]; var c := reach[2]; var n := _unit(to - from, out); var d := clampf(from.distance_to(to), 0.06, (a + b + c) * 0.985); to = from + n * d; first = _unit(first, up); var side := _unit(first - n * first.dot(n), _unit(up - n * up.dot(n), n.cross(out)))
	# Far enough round that the last two bones can reach, and not so near that they must double up.
	var far := (b + c) * 0.985; var near := (b + c) * 0.58; var low := clampf((d * d + a * a - far * far) / (2.0 * d * a), -1.0, 1.0); var high := clampf((d * d + a * a - near * near) / (2.0 * d * a), -1.0, 1.0); var turn := clampf(first.dot(n), low, high)
	var one := from + (n * turn + side * sqrt(maxf(0.0, 1.0 - turn * turn))) * a
	var m := _unit(to - one, n); var e := clampf(one.distance_to(to), 0.01, (b + c) * 0.999); var along := clampf((b * b - c * c + e * e) / (2.0 * e), -b, b); var off := sqrt(b * b - along * along); var mid := one + m * along; var two := mid
	for lift: float in [-0.65, -0.2, 0.25, 0.8, 2.0, 6.0]:
		var hang := lie + up * lift; two = mid + _unit(hang - m * hang.dot(m), side) * off
		if (two - floor_at).dot(up) > 0.08: break
	two += (up + out * 0.7) * maxf(0.0, 0.05 - (two - floor_at).dot(up))
	if kept.has("one") and is_finite(most):
		var went := from - (kept.hung as Vector3); one = (kept.one as Vector3 + went).move_toward(one, most); two = (kept.two as Vector3 + went).move_toward(two, most)
	# True the lengths up again from both ends, with the second joint kept clear of the floor.
	for k in 8: two = to + _unit(two - to, up) * c; two += (up + out * 0.7) * maxf(0.0, 0.05 - (two - floor_at).dot(up)); one = two + _unit(one - two, up) * b; one = from + _unit(one - from, up) * a; two = one + _unit(two - one, up) * b
	kept.hung = from; kept.one = one; kept.two = two; return [from, one, two, to]


# --- hands and feelers -------------------------------------------------------------------------

func _handle(dt: float) -> void:
	if not is_instance_valid(_held): _held = null
	_grip = move_toward(_grip, 1.0 if _held else 0.0, dt * 2.5); var b := _spine[0].basis; var half := _held_size * 0.5; var place := Vector3(0, -0.10 - half.y, -0.03 - half.z * 0.5)
	if _held: _held.global_transform = Transform3D(_front.basis * Basis(Vector3.UP, 0.05 * sin(_clock * 0.7)).scaled(_held.global_transform.basis.get_scale()), _spine[0].origin + b * (place + Vector3(0, 0.006 * sin(_clock * 0.9), 0)))
	for h in _hands:
		# With nothing to hold they are folded under it, and slowly turn over one another.
		var s: float = h.side; var idle := Vector3(s * (0.030 + 0.016 * sin(_clock * 0.8 + s)), -0.135 + 0.020 * sin(_clock * 0.63 + s * 1.7), 0.02 + 0.030 * sin(_clock * 0.71 + s * 1.2)); var grip := place + Vector3(s * (half.x + 0.004), 0.01 * s, 0.01)
		var from := _on_back(h.root); var want := idle.lerp(grip, smoothstep(0.0, 1.0, _grip)); h.at = want if h.at == Vector3.ZERO else (h.at as Vector3).lerp(want, 1.0 - exp(-dt * 8.0)); var tip: Vector3 = _spine[0] * (h.at as Vector3)
		var first := -b.y * 0.7 + b.x * s * 0.75 + b.z * 0.55; var p := _bend(from, tip, h.reach, first, b.x * s, b.x * s * 0.75 + _unit(first - b.y * first.dot(b.y), b.x * s) * 0.45, b.y, tip - b.y, h, dt * 1.5)
		for k in 3: _lay(h.bones[k], Transform3D(_basis(p[k] - p[k + 1], b.x), p[k]))


## The feelers never stop. They spread and wander with nothing to attend to, close on what it looks at, and trail when it runs.
func _feel(dt: float) -> void:
	var base := _spine[0]; var b := base.basis; var ahead := -b.z; var want := ahead
	if _look is Vector3:
		want = _unit((_look as Vector3) - base.origin, ahead); var most := 1.15; var bend := ahead.angle_to(want)
		if bend > most: want = ahead.rotated(_unit(ahead.cross(want), b.y), most)
	_keen = move_toward(_keen, 1.0 if _look is Vector3 else 0.0, dt * 1.6); _facing = _unit(_facing.lerp(want, 1.0 - exp(-dt * 5.0)), want); var fast := clampf(_pace.length() / 3.0, 0.0, 1.0) * (0.0 if _still else 1.0)
	var open := lerpf(1.0, 0.36, maxf(_keen * 0.9, fast)); var stir := lerpf(1.0, 0.45, _keen)
	for k in _feelers.size():
		var f := _feelers[k]; var at := base * (f.root as Vector3); var a: float = f.turn; var t := _taste * (0.9 + 0.13 * (k % 5)) + k * 1.9
		for j in 3:
			var lean: float = f.out * (0.46 - 0.10 * j) * open; var x := cos(a) * lean + (0.10 + 0.13 * j) * stir * sin(t - j * 0.9); var y := sin(a) * lean + (0.08 + 0.12 * j) * stir * sin(t * 0.83 + 2.0 - j * 0.8) - 0.10 * j * (1.0 - _keen)
			# The root of the sheaf still points where the body does; the turn comes on along its length.
			var way := _unit(ahead.lerp(_facing, [0.45, 0.85, 1.0][j]) + b.x * x + b.y * y, ahead); _lay(f.bones[j], Transform3D(_basis(-way, b.x), at)); at += way * f.reach[j]


# --- sums --------------------------------------------------------------------------------------

## One bone, given in the world with -z along it.
func _lay(bone: int, at: Transform3D) -> void:
	var here := _to_bones * at; skeleton.set_bone_pose(bone, Transform3D(here.basis * _turn, here.origin))


static func _unit(v: Vector3, or_else: Vector3) -> Vector3: var n := v.length(); return v / n if n > 0.0001 else or_else


## Axes with z along `back` and x as near `right` as that allows.
static func _basis(back: Vector3, right: Vector3) -> Basis:
	var z := _unit(back, Vector3.BACK); var x := right - z * right.dot(z)
	if x.length_squared() < 0.0004: x = z.cross(Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT)
	x = x.normalized(); return Basis(x, z.cross(x), z)
