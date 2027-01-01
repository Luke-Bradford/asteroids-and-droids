class_name MillGrasp
extends RefCounted
## How the other droid bears what it holds, as it is seen here. Whoever plays it holds a thing in front of an eye that hangs over the middle of a body whose head and
## arms are well before that, so what is right for them is, from here, in its head. Where the thing really is stays as it was told: only its picture is put
## where those arms would have it, clear of the hull, and each hand on a real place on it. Once let go of it is shown where it is again.

## What nothing held may go through, as it stands: the hull with the head on it, the front legs, and the face as far out as it comes when it looks down. For S-6, the hull and the jaws.
const HULL: Array[AABB] = [AABB(Vector3(-0.31, 0.57, -0.80), Vector3(0.62, 0.79, 1.46)), AABB(Vector3(-0.58, 0.0, -0.62), Vector3(1.16, 0.86, 0.40)), AABB(Vector3(-0.20, 1.04, -0.88), Vector3(0.40, 0.34, 0.30))]
const SMALL: Array[AABB] = [AABB(Vector3(-0.18, 0.16, -0.38), Vector3(0.36, 0.28, 0.70))]
## How near to that a thing is held, how much further off it may be left, and between what heights its middle is.
const GAP := 0.05
const SLACK := 0.16
const HIGH := Vector2(0.50, 0.96)
const LOW := Vector2(0.24, 0.34)
const FLOOR := 0.08
## Where something that fits in one hand goes, before its right shoulder.
const ONE := Vector3(0.17, 0.96, -1.00)
## How much of an arm's length there is between a shoulder and the ball of its wrist.
const ARM := (MillArms.UPPER + MillArms.FORE) * 0.86 * MillArms.SIZE * 0.975
const SIZE := MillArms.SIZE * 0.86
const QUICK := 12.0
## Further off than this it is not the same place at all.
const FAR := 3.0

var thing: MillItem
var small := false
## One hold for each arm that has one: the spot, the way out of the thing there, both in the space of its mesh; the way the fingers lie; how far each is shut.
var holds: Array = [[], []]
## Where it is shown, from where its bearer stands.
var _at := Vector3.ZERO
var _stale := 0.0
## What was let go of and is not yet shown where it is: thing -> how far off.
var _left := {}


## Is it held in one hand? As MillArms has it.
static func light(t: MillItem) -> bool: return t.model != null and t.model.mesh.get_aabb().size.length() < 0.42 and t.mass < 6.0


## How far a box has to be moved along `way` to pass through another: from where to where on it they are in each other. The second is less if they never are.
static func through(box: AABB, at: Transform3D, hull: AABB, way: Vector3) -> Vector2:
	var out := Vector2(-INF, INF); var half := box.size * 0.5; var apart := at * box.get_center() - hull.get_center(); var big := hull.size * 0.5; var axes: Array[Vector3] = [Vector3.RIGHT, Vector3.UP, Vector3.BACK, at.basis.x, at.basis.y, at.basis.z]
	for k in 3: for j in range(3, 6): axes.append(axes[k].cross(axes[j]))
	for n in axes:
		if n.length_squared() < 0.0001: continue
		var d := n.dot(apart); var r := absf(n.x) * big.x + absf(n.y) * big.y + absf(n.z) * big.z + absf(n.dot(at.basis.x)) * half.x + absf(n.dot(at.basis.y)) * half.y + absf(n.dot(at.basis.z)) * half.z; var v := n.dot(way)
		if absf(v) < 0.00001:
			if absf(d) >= r: return Vector2(1, -1)
			continue
		var a := (-r - d) / v; var b := (r - d) / v; out = Vector2(maxf(out.x, minf(a, b)), minf(out.y, maxf(a, b)))
	return out


## Along `way`, how far something has to go to be clear of all of it, or -INF if it is not in its way at all.
static func clear_of(box: AABB, at: Transform3D, hull: Array[AABB], way: Vector3) -> float:
	var far := -INF
	for h in hull: var i := through(box, at, h, way); if i.x < i.y: far = maxf(far, i.y)
	return far


## Where the thing should be shown, as a step from where it is said to be, for a droid that stands at `w` upright: before the hull and no lower than the floor.
## `said` is where it is for whoever bears it, `one` where anything small goes.
func _shown(t: MillItem, w: Transform3D, said: Vector3, hull: Array[AABB], high: Vector2, one: Vector3) -> Vector3:
	var box := t.model.mesh.get_aabb(); var into := Transform3D(w.basis.inverse() * t.global_basis, said) * t.model.transform; into.origin -= into.basis * t.model.basis.inverse() * (t.get_meta("moved", Vector3.ZERO) as Vector3); var c := into * box.get_center(); var b := into.basis
	if small: return one - c
	var half := (absf(b.x.y) * box.size.x + absf(b.y.y) * box.size.y + absf(b.z.y) * box.size.z) * 0.5; var least := half + FLOOR; var up := clampf(c.y, maxf(high.x, least), maxf(high.y, least)) - c.y
	into.origin.y += up; var need := clear_of(box, into, hull, Vector3.FORWARD)
	need = need + GAP if need != -INF else c.z - hull[0].position.z + GAP; return Vector3(0, up, -clampf(0.0, need, need + (SLACK if hull == HULL else 0.0))).limit_length(1.4)


## One more picture of it held. It goes with the droid, not with what was last told of it, or it would lag and shake in its hands; but not if it is in one's own
## hands as well (`shifts`), for then it is where it is.
func bear(t: MillItem, w: Transform3D, said: Vector3, hull: Array[AABB], high: Vector2, one: Vector3, shifts: bool, dt: float) -> void:
	var is_ := w.affine_inverse() * t.global_position
	if t != thing: drop(); thing = t; small = light(t); holds = [[], []]; _stale = 1.0; _at = is_; if _left.has(t): _at += w.basis.inverse() * (_left[t] as Vector3); _left.erase(t)
	if not shifts: _at = is_ + (_at - is_) * exp(-dt * QUICK); _put(t, w * _at - t.global_position); return
	if t.physics_interpolation_mode != Node.PHYSICS_INTERPOLATION_MODE_OFF: t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_at = _at.lerp(said + _shown(t, w, said, hull, high, one), 1.0 - exp(-dt * QUICK)); var by := w * _at - t.global_position; if by.length() > FAR: by = Vector3.ZERO; _at = is_
	_put(t, by)


## Nothing in its hands.
func drop() -> void:
	if thing != null and is_instance_valid(thing): _left[thing] = thing.get_meta("borne", Vector3.ZERO)
	thing = null; holds = [[], []]
func settle(dt: float) -> void:
	for t: Variant in _left.keys():
		if not is_instance_valid(t): _left.erase(t); continue
		var by: Vector3 = (_left[t] as Vector3) * exp(-dt * QUICK); if by.length() < 0.003: by = Vector3.ZERO; _left.erase(t)
		else: _left[t] = by
		_put(t, by); if by == Vector3.ZERO: _frees(t)
func forget() -> void:
	drop(); for t: Variant in _left: if is_instance_valid(t): _put(t, Vector3.ZERO); _frees(t)
	_left.clear()


static func _frees(t: MillItem) -> void: t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; t.reset_physics_interpolation()
## Its picture, and all that is fixed to that, so far from where it is.
static func _put(t: MillItem, by: Vector3) -> void:
	var own := t.global_basis.inverse() * by; var step := own - (t.get_meta("moved", Vector3.ZERO) as Vector3); t.set_meta("borne", by); if step.length_squared() < 1e-10: return
	t.set_meta("moved", own); for n in t.get_children(): if n is VisualInstance3D and not (n as Node3D).top_level: (n as Node3D).position += step


## The middle of a thing, or of a long one that place along the middle of it that is nearest to where hands would have it.
const LONG := 0.9
static func nearest(t: MillItem, to: Vector3) -> Vector3:
	var m := t.model.global_transform; var box := t.model.mesh.get_aabb(); var k := box.get_longest_axis_index(); var mid := m * box.get_center(); if box.size[k] < LONG: return mid
	var way := m.basis[k].normalized(); return mid + way * clampf((to - mid).dot(way), 0.16 - box.size[k] * 0.5, box.size[k] * 0.5 - 0.16)


## Where the two hands go on it: near `about`, a place in the world. Kept for as long as the arms get there.
func grip(shoulders: Array[Vector3], w: Transform3D, about: Vector3, dt: float) -> void:
	var m := thing.model.global_transform; var into := m.basis.orthonormalized().inverse() * w.basis; _stale += dt; var back := m.affine_inverse()
	var lost := [holds[0].is_empty() and not small, holds[1].is_empty()]; for k in 2: if not holds[k].is_empty() and (wrist(k)[0] as Vector3).distance_to(shoulders[k]) > ARM * 1.02: lost = [true, true]
	if not true in lost or _stale < 0.4: return
	_stale = 0.0; var solid := MillArms.solid_of(thing.model.mesh)
	for k in 2:
		var side := -1.0 if k == 0 else 1.0; if not lost[k]: continue
		if small and k == 0: holds[0] = []; continue
		var h := MillArms.hold_near(solid, back * about, into, back * shoulders[k], side, ARM, SIZE)
		# A long thing that slants away from it is out of this arm's reach there, and is taken where it is nearer.
		if h.is_empty(): h = MillArms.hold_near(solid, back * nearest(thing, shoulders[k] - w.basis.z * 0.3), into, back * shoulders[k], side, ARM, SIZE)
		if not h.is_empty(): h.append(MillArms.shut_on(solid, into * MillArms._palm_on(into.inverse() * (h[1] as Vector3), h[2]) * Basis.from_scale(Vector3(side, 1, 1)), h[0], SIZE)); h[2] = into * (h[2] as Vector3)
		holds[k] = h


## The ball of hand k's wrist and how the hand is turned, in the world, for the hold it has.
func wrist(k: int) -> Array: var h: Array = holds[k]; var m := thing.model.global_transform; var b := m.basis.orthonormalized(); return set_on(m * (h[0] as Vector3), b * (h[1] as Vector3), b * (h[2] as Vector3))
## The same for any place, given the way it faces and the way the fingers go.
static func set_on(at: Vector3, out: Vector3, way: Vector3) -> Array: var hand := MillArms._palm_on(out, way); return [at - hand * MillArms.GRIP * SIZE, hand]
