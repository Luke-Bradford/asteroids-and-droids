class_name MillArms
extends Node3D
## M-1's own arms, seen from behind its eyes. Everything is on springs: hands lead, elbows trail,
## fingers open before they touch and close on what is really there. The forearm is a ram, so an
## arm that has to reach further runs out further. It all hangs from the camera, in its space.

## How much bigger than drawn. The bones below are as drawn; so are the pieces.
const SIZE := 1.3
const UPPER := 0.27
## From the elbow to the ball of the wrist with the ram run in, and how far the ram goes unstretched.
const FORE := 0.38
const STAGE := 0.27
## How much further than that the three stages run out, and not a hand's breadth more: steel does not stretch. An arm is at most so long from its
## shoulder to the ball of its wrist, as seen; what lies further off it does not touch.
const RUNS := 0.300 + 3.0 * STAGE + 0.062 - FORE
const BENT := 0.955
const LONGEST := (UPPER + FORE + RUNS) * BENT * SIZE
## As far as a hand goes out for a hold if there is one nearer.
const EASY := 1.25
const OWN := 1 << 9
## The place on the palm that rests on what is held.
const GRIP := Vector3(0.0, -0.031, -0.074)
const HOSE := 150
const FINGERS := 4
## Seconds each quick movement takes. While one runs it has the hands.
const ACTS := {"use": 0.62, "plug": 0.50, "fit": 0.46, "throw": 0.30, "drop": 0.20, "stow": 0.62, "bring": 0.10, "refuse": 0.75, "idle": 2.6, "dust": 1.9, "shake": 1.3}

class Arm:
	var side := 1.0
	var shoulder := Vector3.ZERO
	var parts := {}
	var hose: MultiMesh
	## The grip of the hand: where it is, how fast, which way it is turned.
	var at := Vector3.ZERO
	var speed := Vector3.ZERO
	var turn := Quaternion.IDENTITY
	var spin := Vector3.ZERO
	var elbow := Vector3.DOWN
	var curl := PackedFloat32Array([0.4, 0.4, 0.4, 0.4])
	var curling := PackedFloat32Array([0, 0, 0, 0])
	## 0 on the way to a thing, 1 when the hand is on it and moves only with it.
	var stuck := 0.0
	## Where on the held thing this hand goes: a spot and the way out of it, in the thing's own space.
	var holds := false
	var spot := Vector3.ZERO
	var out := Vector3.RIGHT
	## The way its fingers lie there, as the droid sees it.
	var way := Vector3.FORWARD
	var close := PackedFloat32Array([0.4, 0.4, 0.4, 0.4])
	## How much further the end of each finger goes once its root has met the thing, as an angle.
	var wrap := PackedFloat32Array([0, 0, 0, 0])
	## How far it is drawn in from what one stands close to, 0 to 1.
	var near := 0.0
	# What it wants this frame.
	var to := Vector3.ZERO
	var to_turn := Quaternion.IDENTITY
	var to_curl := PackedFloat32Array([0.4, 0.4, 0.4, 0.4])
	var quick := 15.0
	var loose := 0.62

## What is worn on the forearms: the drill on the left, the sounder on the right.
var _worn := {}
var _worn_at: Node3D
var _boring := false
var beam := MeshInstance3D.new()
var sparks := MillSparks.new()
## How far a heavy thing pulls the hands down just now, metres. The game may lower what is carried by it.
var sag := 0.0
var _all := Node3D.new()
## The wheel it is winding: the middle of its rim in the world, square on to whoever winds it, and how many turns it has been wound.
## `follow` is told of it afresh every frame.
var rim := Transform3D()
var turned := 0.0
var round := false
## Whose palm one's wrist is in: where that is, or INF.
var given := Vector3.INF
## The place on what it drags that it has hold of, in the thing's own space, or INF for what is carried.
var by := Vector3.INF
var _seeks := 0.0
var _arms: Array[Arm] = []
var _clock := 0.0
var _burns: Array[Decal] = []
var _burn: ImageTexture
var _last := 0
var _held: Variant = null
var _mass := 0.0
var _load := 0.0
var _sagging := 0.0
var _act := ""
var _since := 0.0
var _act_at := Vector3.INF
var _bored := 14.0
var _was := Transform3D.IDENTITY
var _going := Vector3.ZERO
var _sway := Vector3.ZERO
var _swaying := Vector3.ZERO
var _stride := 0.0
var _pace := 0.0
var _cutting := false
var _bite := Vector3.ZERO
var _out := 0.0
var _outing := 0.0
var _chance := RandomNumberGenerator.new()
static var _solid := {}


func setup() -> void:
	DroidModel.ready_pieces(); _chance.seed = 41; _all.scale = Vector3.ONE * SIZE; add_child(_all)
	for s: float in [-1.0, 1.0]:
		var a := Arm.new(); a.side = s; a.shoulder = Vector3(s * 0.30, -0.31, 0.02); _arms.append(a); var l := "" if s > 0 else "L"; var names := {"upper": "M1_Arm" + l, "cyl": "M1_Cyl", "rod": "M1_Rod", "fore": "M1_Fore" + l, "ram1": "M1_Ram1", "ram2": "M1_Ram2", "ram3": "M1_Ram3", "collar": "M1_Collar" + l, "wrist": "M1_Wrist", "palm": "M1_Palm" + l}
		for k in FINGERS: names["bone%d" % k] = DroidModel.bone(k, false, s > 0); names["tip%d" % k] = DroidModel.bone(k, true, s > 0)
		if s > 0: names["cutter"] = "M1_Cutter"
		else: _worn_at = _all
		for n: String in names: var m := DroidModel.piece(names[n], 0.25); m.layers = OWN; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.set_instance_shader_parameter("which", float(absi(hash(n)) % 89) + s); _all.add_child(m); a.parts[n] = m
		a.hose = MultiMesh.new(); a.hose.transform_format = MultiMesh.TRANSFORM_3D; a.hose.mesh = DroidModel._pieces["M1_Link"]; a.hose.instance_count = HOSE; a.hose.visible_instance_count = 0
		var h := MultiMeshInstance3D.new(); h.multimesh = a.hose; var rib := DroidModel.piece("M1_Link", 0.25); h.material_override = rib.get_surface_override_material(0); rib.free(); h.layers = OWN; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; h.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); _all.add_child(h)
		_rest(a, 0); a.at = a.to; a.turn = a.to_turn; a.elbow = _outward(a)
	_own.position = Vector3(0.0, 0.15, -0.1); _own.omni_range = 1.3; _own.light_energy = BY_THEM; _own.light_cull_mask = OWN; _own.light_specular = 0.25; add_child(_own)
	var c := CylinderMesh.new(); c.top_radius = 0.0022; c.bottom_radius = 0.0022; c.height = 1.0; c.radial_segments = 6; beam.mesh = c; var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = Color(1.0, 0.78, 0.55) * 3.2; beam.material_override = mat; beam.visible = false; beam.top_level = true; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam)
	add_child(sparks); sparks.setup()
	# What is written on them is theirs alone, to be told of the sun as they are.
	var alike := {}
	for m: MeshInstance3D in _all.find_children("*", "MeshInstance3D", true, false):
		var own: Array = m.get_meta("own", [])
		for k in own.size():
			var ink := own[k] as ShaderMaterial; if ink == null or ink.shader.resource_path != "res://kit/mark.gdshader": continue
			if not alike.has(ink): alike[ink] = ink.duplicate(); _inks.append(alike[ink])
			own[k] = alike[ink]; m.set_surface_override_material(k, alike[ink])
	_was = global_transform


## White, and a hand's breadth from the lens, they would burn out in open sunlight: an eye closes a little for what fills so much of it, and only they show
## that it has, for the rest is as it was. `much` is how much of the sun is on them, 0 to 1.
var stops := 0.68
var _stopped := 0.0
## The little light there always is on them, or in the dark they would not be seen at all. In the sun there is no need of it.
const BY_THEM := 0.6
var _own := OmniLight3D.new()
var _inks: Array[ShaderMaterial] = []
func sunned(much: float) -> void:
	var to := snappedf(much * stops, 0.02); if to == _stopped: return
	_stopped = to; _own.light_energy = BY_THEM * (1.0 - much); for m: GeometryInstance3D in _all.find_children("*", "GeometryInstance3D", true, false): m.set_instance_shader_parameter("stopped", to)
	for i in _inks: i.set_shader_parameter("stopped", to)


## `left` and `right` are where the hands should be in the camera's own space, or INF to rest.
## Given `held`, the thing itself (an item, or a cable's plug), the hands find their own holds on it.
func follow(left: Vector3, right: Vector3, pace: float, dt: float, held: Node3D = null) -> void:
	if dt <= 0.0: return
	_clock += dt; _since += dt; _pace = lerpf(_pace, pace, minf(1.0, dt * 6.0)); _feel(dt)
	if held != _held: _swap(held)
	_strain(dt); _wander(dt, left == Vector3.INF and right == Vector3.INF and held == null and maxf(_arms[0].near, _arms[1].near) < 0.1)
	if _act != "" and _since >= ACTS[_act]: _act = ""
	for k in 2:
		var a := _arms[k]; var want: Vector3 = [left, right][k]
		if held != null and a.holds: _hold(a, held, dt)
		elif held == null and round: _wind(a)
		elif held == null and k == 0 and given != Vector3.INF: _give(a)
		elif held == null and want != Vector3.INF and not _cutting: _touch(a, want)
		else: a.stuck = 0.0; a.near = move_toward(a.near, _nearness(a, held), dt * 7.0); _rest(a, k)
		if k == 1 and _cutting: _aim_cutter(a)
		if k == 0 and _boring: _aim_drill(a)
		if _act != "" and (held == null or _act == "bring"): _perform(a, k)
		_move(a, dt); _pose(a)
	_cutter(dt)


## A quick movement the game asks for: use, valve, plug, fit, throw, stow, bring, refuse. `where` is in the world.
func gesture(what: String, where := Vector3.INF) -> void:
	if not ACTS.has(what): return
	_act = what; _since = 0.0; _act_at = where; _bored = _chance.randf_range(16.0, 34.0)
	if what == "bring": var a := _arms[1]; a.at = Vector3(0.44, -0.04, 0.08); a.speed = Vector3(0, 0.2, -1.5); a.curl.fill(0.7)


# --- what the body feels --------------------------------------------------------------------------

## A turn of the head leaves the arms behind, a step jolts them, a drop lifts them.
func _feel(dt: float) -> void:
	var now := global_transform; var moved := now.origin - _was.origin; var turned := (_was.basis.inverse() * now.basis).orthonormalized().get_euler(); _was = now
	if moved.length() > 1.0: moved = Vector3.ZERO; turned = Vector3.ZERO
	_stride += Vector2(moved.x, moved.z).length(); _going = _going.lerp(moved / dt, minf(1.0, dt * 12.0)); var mine := now.basis.inverse() * _going
	var pull := Vector3(turned.y * 0.046 - mine.x * dt * 0.5, -turned.x * 0.038, 0.0) / dt + Vector3(0, clampf(-_going.y * 0.022, -0.07, 0.07), clampf(-mine.z * 0.006, -0.03, 0.03)); pull = pull.limit_length(0.19)
	for n in _parts_of(dt): var h := dt / _parts_of(dt); _swaying += ((pull - _sway) * 190.0 - _swaying * 12.5) * h; _sway += _swaying * h


## Something heavy: it drags at first, then is borne, and the arms shake with it.
func _strain(dt: float) -> void:
	_load = lerpf(_load, clampf((_mass - 9.0) / 45.0, 0.0, 1.0), minf(1.0, dt * 4.0)); var down := clampf((_mass - 4.0) / 60.0, 0.0, 1.0) * 0.075 + _load * _pace * absf(sin(_stride * 3.25)) * 0.03
	for n in _parts_of(dt): var h := dt / _parts_of(dt); _sagging += ((down - sag) * 70.0 - _sagging * 8.0) * h; sag += _sagging * h


## Left alone for long enough, it fidgets; not where it is to keep still.
var hushed := false
func _wander(dt: float, free: bool) -> void:
	if hushed or not free or _pace > 0.05 or _cutting:
		_bored = maxf(_bored, 6.0)
		if _act in ["idle", "dust", "shake"]: _act = ""
	else:
		_bored -= dt
		if _bored < 0.0 and _act == "": gesture(["idle", "dust", "shake"][_chance.randi_range(0, 2)])


## Something new in the hands, or nothing. What became of the old thing says how they let go.
func _swap(held: Node3D) -> void:
	if held == null:
		var how := "drop"
		if is_instance_valid(_held) and _held is RigidBody3D:
			var r: RigidBody3D = _held
			if r.freeze: how = "fit" if r.visible else "stow"; _act_at = r.global_position
			elif (r.linear_velocity - _going).dot(-global_basis.z) > 1.3: how = "throw"
		elif not is_instance_valid(_held): how = "fit"
		var asked := _act != "" and _since < 0.1
		if not asked: gesture(how, _act_at if how == "fit" and is_instance_valid(_held) else Vector3.INF)
		if how == "drop" and _mass > 20.0: _sagging -= 0.5
		_mass = 0.0
	else:
		_mass = held.mass if held is RigidBody3D else 1.0
		if _act != "bring": _act = ""
		_find_holds(held)
	for a in _arms:
		a.stuck = 0.0
		if held == null: a.holds = false
	_held = held


# --- finding a hold -------------------------------------------------------------------------------

static func _look(node: Node) -> MeshInstance3D:
	if node is MeshInstance3D: return node
	for n in node.find_children("*", "MeshInstance3D", true, false): return n
	return null


## Feel for the thing from each side and settle where a palm lies flat, then shut each finger until it meets something.
func _find_holds(held: Node3D) -> void:
	var m := _look(held)
	if m == null or m.mesh == null:
		for a in _arms: a.holds = false
		return
	var solid := solid_of(m.mesh); var box := m.mesh.get_aabb(); var middle := box.get_center(); var plug := not held is RigidBody3D; var tows := by != Vector3.INF and not plug; if tows: middle = m.global_transform.affine_inverse() * held.to_global(by)
	var level := Basis(Vector3.UP, global_basis.get_euler().y) if not plug else held.global_basis.orthonormalized(); var into := m.global_basis.orthonormalized().inverse() * level; var small := box.size.length() < 0.42 and _mass < 6.0
	var bail := held is MillItem and (held as MillItem).kind == MillLamps.KIND; if bail: middle = MillLamps.BAIL; small = true
	for a in _arms:
		a.holds = a.side > 0.0 or not (small or plug)
		if not a.holds: continue
		var side := into * Vector3(a.side, 0, 0); var up := into * Vector3.UP; var back := into * Vector3.BACK; var best := -9.0; a.spot = middle; a.out = side; var low := -clampf(_mass / 260.0, 0.0, 0.16)
		var half := box.size * 0.5; var wide := absf(side.x) * half.x + absf(side.y) * half.y + absf(side.z) * half.z; var thick := absf(back.x) * half.x + absf(back.y) * half.y + absf(back.z) * half.z; var near := clampf(thick * 0.45, 0.02, 0.26)
		# Where the shoulder will be from the thing's middle once it is carried, to see that the arm has a clear way in.
		var size := box.size.length() * 0.5; var shoulder := middle + into * (a.shoulder - Vector3(0, -0.10 - size * 0.12, -clampf(0.62 + size * 0.95, 0.75, 1.9))) if not tows else m.global_transform.affine_inverse() * (global_transform * a.shoulder)
		if bail: shoulder = box.get_center() + into * (a.shoulder - MillLamps.HELD)
		for high: float in ([0.0] if plug else [] if tows else [0.0, -0.05, 0.05, -0.11, 0.11, -0.18, -0.26]):
			for slice in (1 if plug else 17):
				var deep := 0.0 if plug else (slice - 8) / 8.2 * thick; var from := middle + side * 2.0 + up * high + back * deep if not plug else side * 2.0 + back * 0.012; var hit := solid.intersect_ray(from, -side)
				if hit.is_empty(): continue
				var n: Vector3 = hit.normal; n = n if n.dot(side) > 0.0 else -n; var score := n.dot(side) * 1.2 - absf(high - low) * 1.4 - absf(deep - near) * 0.6 - maxf(0.0, wide - (hit.position - middle).dot(side)) * 3.6 - maxf(0.0, APART - (hit.position - middle).dot(side)) * 4.0 * float(not small and not plug)
				if not plug and not solid.intersect_segment(shoulder, hit.position + n * 0.05).is_empty(): score -= 0.7
				if score > best: best = score; a.spot = hit.position; a.out = (n + side * 0.8).normalized()
		var way := _held_way(_mass <= 1.0)
		# A long thing is not taken by its two ends, nor one that is dragged by its middle: each hand goes to what is nearest to it.
		if tows or not plug and (small or a.spot.distance_to(shoulder) > EASY or (a.spot - middle).dot(side) < APART): var near_ := hold_near(solid, middle, into, shoulder, a.side, LONGEST, SIZE, small); if not near_.is_empty(): a.spot = near_[0]; a.out = near_[1]; way = near_[2]
		if bail: a.spot = MillLamps.BAIL; a.out = up; way = Vector3.FORWARD # From above, as anything is carried that has a bail.
		var shut := shut_on(solid, into * _palm_on(into.inverse() * a.out, way) * _mirror(a), a.spot, SIZE); a.close = shut.slice(0, FINGERS); a.wrap = shut.slice(FINGERS); a.way = _held_way(plug) if way == _held_way(_mass <= 1.0) else way
		# Kept in the thing's own space, not its picture's.
		var t := held.global_transform.affine_inverse() * m.global_transform; a.spot = t * a.spot; a.out = (t.basis * a.out).normalized()


## A mesh as rays find it, made once.
static func solid_of(mesh: Mesh) -> TriangleMesh:
	if not _solid.has(mesh): _solid[mesh] = mesh.generate_triangle_mesh()
	return _solid[mesh]


## The best hold for one hand on a thing, near one place on it: from the side, from under it or over the top of it, where its arm gets to. `into` turns
## what is as whoever holds it stands into the thing's own space, and all else is in that. What comes back is the spot, the way out of the thing
## there, and the way the fingers lie as the holder sees it. Nothing if no part of it is in reach. Two hands keep APART, each to its own side of
## that place; `alone`, a hand goes where it can shut round the thing: SPANS is as thick as that may be.
const APART := 0.09
const SPANS := 0.15
static func hold_near(solid: TriangleMesh, about: Vector3, into: Basis, shoulder: Vector3, side: float, reach: float, big: float, alone := false) -> Array:
	var best := -9.0; var found: Array = []; var back := into * Vector3.BACK; var up := into * Vector3.UP; var right := into * Vector3.RIGHT; var wide: float = absf((into.inverse() * (shoulder - about)).x)
	for from: Vector3 in [right * side, -up, up]:
		var flat := from == up or from == -up; var lie := Vector3(-side * 0.30, 0.0, -1) if flat else Vector3(0, 0.10, -1)
		for along: float in ([0.03, 0.10, 0.18, 0.28, 0.42] if flat else [0.0, -0.06, 0.06, -0.14, 0.14, -0.24, 0.24]):
			for deep: float in [0.0, 0.07, 0.15, 0.25, 0.38, -0.08, -0.18]:
				var at := about + back * deep + (right * side if flat else up) * along; var hit := solid.intersect_ray(at + from * 4.0, -from); if hit.is_empty(): continue
				var n: Vector3 = hit.normal; n = n if n.dot(from) > 0.0 else -n; if n.dot(from) < 0.5: continue
				var p: Vector3 = hit.position; var hand := into * _palm_on(into.inverse() * n, lie); var far := (p - hand * GRIP * big).distance_to(shoulder); if far > reach: continue
				var score := n.dot(from) * 0.8 + (1.0 if not flat else 0.55 if from == -up else 0.35) - absf(deep - 0.07) * 0.7 - (absf(along - wide) * 0.6 if flat else absf(along) * 0.8) - maxf(0.0, far - reach * 0.75) * 1.5 - maxf(0.0, reach * 0.35 - far) * 3.0
				if alone:
					var behind := solid.intersect_ray(at - from * 4.0, from); var thick: float = (p - behind.position).dot(from) if not behind.is_empty() else 9.0; score -= clampf((thick - SPANS) / SPANS, 0.0, 1.0) * 1.2 + p.distance_to(about) * 1.5
				else: score -= maxf(0.0, APART - (p - about).dot(right) * side) * 6.0
				if not solid.intersect_segment(shoulder, p + n * 0.06).is_empty(): score -= 0.7
				if score > best: best = score; found = [p, n, lie]
	return found


## How far each finger shuts before it meets the thing, for a hand turned so whose palm lies on `spot`; and then, for each, how much further its end
## goes before that meets it too.
static func shut_on(solid: TriangleMesh, turned_: Basis, spot: Vector3, big: float) -> PackedFloat32Array:
	var close := PackedFloat32Array([1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0]); var hand := Transform3D(turned_, Vector3.ZERO).scaled(Vector3.ONE * big); hand.origin = spot - hand.basis * GRIP
	for k in FINGERS:
		var c := -0.1
		while c < 1.0:
			if _ends_in(solid, hand, k, c, 0.0): close[k] = c - 0.03; break
			var one := hand * finger(k, c)[0]; var pad := Vector3(0, PAD, 0)
			if not solid.intersect_segment(one * (pad + Vector3(0, 0, -0.018)), one * (pad + Vector3(0, 0, -0.052))).is_empty():
				c -= 0.03; close[k] = c; var d := 0.0
				while d < CROOKS and not _ends_in(solid, hand, k, c, d + 0.08): d += 0.08
				close[FINGERS + k] = d; break
			c += 0.05
		if close[k] > 0.98: close[k] = 0.62 + 0.05 * k
	return close


## How deep the pad of a finger lies under its bones, and the most its end goes on by itself.
const PAD := -0.0125
const CROOKS := 1.25
## Is the end of a finger shut so far in what it holds?
static func _ends_in(solid: TriangleMesh, hand: Transform3D, k: int, c: float, more: float) -> bool:
	var two := hand * finger(k, c, more)[1]; var pad := Vector3(0, PAD, 0); return not solid.intersect_segment(two * pad, two * (pad * 0.9 + Vector3(0, 0, -0.050))).is_empty()


# --- where each hand wants to be ------------------------------------------------------------------

func _mirror(a: Arm) -> Basis: return Basis.from_scale(Vector3(a.side, 1, 1))
func _outward(a: Arm) -> Vector3: return Vector3(a.side * 0.72, -1.0, 0.15).normalized()
## The way the fingers point round a held thing: over the top of a plug, forward along anything else.
static func _held_way(plug: bool) -> Vector3: return Vector3(-0.30, 0.85, -0.55) if plug else Vector3(0, 0.10, -1)
## A hand with its palm against a face that looks `out`, and its fingers along `way`.
static func _palm_on(out: Vector3, way: Vector3) -> Basis:
	var y := out.normalized(); var z := -(way - y * way.dot(y))
	z = z.normalized() if z.length_squared() > 0.001 else y.cross(Vector3.RIGHT).normalized(); return Basis(y.cross(z), y, z)


func _set_curl(a: Arm, c: float, ripple := 0.0) -> void:
	for k in FINGERS: a.to_curl[k] = c + ripple * k


## What is solid to an empty hand, and whose own body is not.
const SOLID := 1 | 2 | MillClimb.CLING
var skip: Array[RID] = []
## From the eye, how far off the fingertips of a hand held out are, and how far one folded in over the belly.
const TIPS := 0.68
const FOLDED := 0.27
## How much of its room there is taken up by what stands before it, a wall or a machine.
func _nearness(a: Arm, held: Node3D) -> float:
	if not _all.visible: return 0.0
	var space := get_world_3d().direct_space_state; var but := skip.duplicate(); var room := TIPS; if held is CollisionObject3D: but.append((held as CollisionObject3D).get_rid())
	for to: Vector3 in [Vector3(a.side * 0.34, -0.37, -TIPS), Vector3(a.side * 0.20, -0.34, -TIPS), Vector3(a.side * 0.27, -0.45, -TIPS + 0.06)]:
		for from: Vector3 in [Vector3.ZERO, Vector3(to.x * 0.7, to.y, -0.04)]:
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(global_transform * from, global_transform * to, SOLID, but)); if not hit.is_empty(): room = minf(room, -(global_transform.affine_inverse() * (hit.position as Vector3)).z)
	return clampf((TIPS - room) / (TIPS - FOLDED), 0.0, 1.0)


func _rest(a: Arm, k: int) -> void:
	var step := sin(_stride * 3.25 + k * PI); var breath := sin(_clock * 1.1 + k * 1.9); var hurry := smoothstep(0.7, 1.0, _pace)
	a.to = Vector3(a.side * (0.30 - hurry * 0.03), -0.385 + breath * 0.004 + absf(step) * 0.016 * _pace - hurry * 0.02, -0.43 - step * 0.055 * _pace + hurry * 0.05) + _sway * Vector3(1.0, 1.0, 1.0)
	a.to_turn = _palm_on(Vector3(a.side * 0.80, 0.62, 0.05), Vector3(-a.side * (0.16 + _sway.x * 0.8 * a.side), 0.10 + _sway.y * 1.5 + breath * 0.02, -1)).get_rotation_quaternion(); _set_curl(a, 0.40 + breath * 0.03 + hurry * 0.35, 0.03); a.quick = 13.0; a.loose = 0.60
	if a.near <= 0.0: return
	# Close to a wall they come in, and lie across the belly when there is no room at all.
	a.to = a.to.lerp(Vector3(a.side * 0.25, -0.43, -0.13) + _sway * 0.3, a.near); a.to_turn = a.to_turn.slerp(_palm_on(Vector3(a.side * 0.25, 0.55, -0.8), Vector3(-a.side, 0.12, -0.12)).get_rotation_quaternion(), a.near); a.quick = lerpf(13.0, 20.0, a.near); a.loose = lerpf(0.60, 0.85, a.near)


## Straight to a place, for a thing we were told nothing about.
func _touch(a: Arm, want: Vector3) -> void:
	a.to = want; a.to_turn = _palm_on(Vector3(a.side, 0.15, 0.1), Vector3(-a.side * 0.1, 0.08, -1)).get_rotation_quaternion(); _set_curl(a, 0.32); a.quick = 20.0; a.loose = 0.75


## In somebody's hand, that counts what is in a wrist: one's own lies on their palm, turned up, across their fingers, and is left there. Out of
## reach, or looked away from, it is only held out that way. LIES: how far the middle of a wrist is over the middle of the hand it lies
## in; NARROW: how far behind the joint it is thinnest.
const LIES := 0.078
const NARROW := 0.045
const HANDS_OUT := 1.15
const ACROSS := Vector3(0.97, 0.0, -0.24)
func _give(a: Arm) -> void:
	var t := global_transform.affine_inverse(); var into := t * given; var up := (t.basis * Vector3.UP).normalized(); var way := (ACROSS - up * up.dot(ACROSS)).normalized(); var hand := _palm_on(-up, way)
	var at_ := into + up * LIES + way * NARROW + hand * _grip(a); var far := at_ - a.shoulder; var there := into.z < -0.12 and far.length() < HANDS_OUT; a.to = at_ if there else a.shoulder + far.limit_length(0.62)
	a.to_turn = hand.get_rotation_quaternion(); _set_curl(a, 0.40, 0.05); a.close.fill(0.55); a.quick = 9.0; a.loose = 0.85; a.stuck = minf(1.0, a.stuck + 0.05) if there and (a.stuck > 0.0 or a.at.distance_to(a.to) < 0.03) else 0.0
func _grip(a: Arm) -> Vector3: return Vector3(GRIP.x * a.side, GRIP.y, GRIP.z) * SIZE
## The thin of the left wrist, for whoever would hold it.
func wrist() -> Vector3: var a := _arms[0]; var hand := Basis(a.turn); return global_transform * (a.at - hand * _grip(a) + hand.z * NARROW)


## How far out from the middle of a wheel its rim is, and how thick that is.
const RIM := Vector2(0.235, 0.0175)
## Half of what one hand takes a wheel round before it lets go, and the part of each half turn it has hold for. The rest it spends
## reaching back, while the other hand holds.
const PULLS := deg_to_rad(54.0)
const HOLDS := 0.6
## Hand over hand. Where one hand is round a wheel that has been wound so many turns, as an angle from its right, and how far it has let
## go: 0 has hold, 1 is halfway back for more. Each keeps to its own side, so that they never meet.
static func over(turns: float, side: float) -> Vector2:
	var u := fposmod(turns * 2.0 + 0.05 + (0.0 if side > 0.0 else 0.5), 1.0); var from := PULLS if side > 0.0 else PI + PULLS
	if u < HOLDS: return Vector2(from - u / HOLDS * 2.0 * PULLS, 0.0)
	var v := (u - HOLDS) / (1.0 - HOLDS); return Vector2(from - 2.0 * PULLS * (1.0 - smoothstep(0.0, 1.0, v)), maxf(sin(v * PI), 0.0001))


## Round the rim, the heel of the hand over the front of it and fingers behind; or clear of it, open, on the way back for another pull. OVER: how far
## over the front. With none of the hand before the rim it looks to lie beside the wheel.
const OVER := 1.0
func _wind(a: Arm) -> void:
	var h := over(turned, a.side); var t := global_transform.affine_inverse() * rim; var out := t.basis * Vector3(cos(h.x), sin(h.x), 0.0); var front := t.basis.z; var off := smoothstep(0.0, 0.7, h.y); var to := (out + front * OVER).normalized()
	a.to = t.origin + out * (RIM.x + 0.055 * off) + to * RIM.y + front * 0.055 * off; a.to_turn = _palm_on(to, -front + out * 0.30 * off).get_rotation_quaternion(); _set_curl(a, lerpf(0.86, 0.12, off)); a.quick = 24.0; a.loose = 0.8
	# Hold is hold: once it is there it moves with the rim and with nothing else.
	a.stuck = 1.0 if off == 0.0 and (a.stuck > 0.0 or a.at.distance_to(a.to) < 0.06) else 0.0; a.close.fill(0.86)


func _hold(a: Arm, held: Node3D, dt: float) -> void:
	# What is dragged swings round. A hand that is drawn off it takes hold again where it can.
	_seeks -= dt; if by != Vector3.INF and _seeks < 0.0 and (global_transform.affine_inverse() * held.to_global(a.spot)).distance_to(a.shoulder) > LONGEST: _seeks = 0.5; _find_holds(held)
	var t := global_transform.affine_inverse() * held.global_transform; var out := (t.basis * a.out).normalized(); var spot := t * a.spot; var plug := not held is RigidBody3D
	a.to_turn = _palm_on(out, a.way).get_rotation_quaternion(); var near := smoothstep(0.16, 0.04, a.at.distance_to(spot + out * 0.02))
	# Wide open and a little outside it until it is there, then in and shut.
	a.to = spot + out * 0.045 * (1.0 - maxf(near, a.stuck)); a.quick = 17.0; a.loose = 0.72; var got := near > 0.55 or a.stuck > 0.0
	if got:
		# The weight comes on all at once and the elbows give.
		if a.stuck == 0.0: _swaying += Vector3(0, -0.35 - 0.5 * _load, 0.1)
		a.stuck = minf(1.0, a.stuck + dt * 7.0)
	for k in FINGERS: a.to_curl[k] = a.close[k] + 0.02 * _load if got else minf(-0.1, a.close[k] - 0.3)


func _aim_cutter(a: Arm) -> void:
	var to := (global_transform.affine_inverse() * _bite).normalized(); var shake := Vector3(sin(_clock * 71.0), sin(_clock * 57.0 + 1.0), sin(_clock * 63.0)) * 0.0016 * _out
	a.to = Vector3(0.25, -0.30, -0.60) + to * 0.03 + Vector3(to.x, to.y, 0) * 0.10 + shake; a.to_turn = _palm_on(Vector3(0.35, 1.0, -0.25), Vector3(-0.12, -0.45, -1)).get_rotation_quaternion(); _set_curl(a, 0.92); a.quick = 18.0; a.loose = 0.66


## The whole left arm behind the drill, elbow in, and all of it shaking.
func _aim_drill(a: Arm) -> void:
	var to := (global_transform.affine_inverse() * _bite).normalized(); var shake := Vector3(sin(_clock * 97.0), sin(_clock * 83.0 + 1.0), sin(_clock * 111.0)) * 0.005
	a.to = Vector3(-0.21, -0.33, -0.50) + to * 0.05 + Vector3(to.x, to.y, 0) * 0.12 + shake; a.to_turn = _palm_on(Vector3(-0.5, 0.85, 0.1), (to * 2.0 - a.to).normalized()).get_rotation_quaternion(); _set_curl(a, 0.95); a.quick = 19.0; a.loose = 0.62


## Put on, or take off, what the rules say is worn.
func wear(kinds: Array[String]) -> void:
	for kind: String in _worn.keys(): if kind not in kinds: (_worn[kind] as Node).queue_free(); _worn.erase(kind)
	var hall: MillHall = (get_parent().get_parent() as MillGame).view.hall
	DroidModel.coat(_all, MillMap.COAT in kinds)
	for kind in kinds:
		if _worn.has(kind) or kind == MillMap.COAT: continue
		var m := hall.put(kind, Vector3.ZERO, 0, true); m.reparent(_worn_at, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = OWN; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _worn[kind] = m


func boring() -> bool: return _boring
func bore(on: bool, where: Vector3) -> void:
	_boring = on
	if on: _bite = where


## The quick movements. Each writes over where the hand wants to be, for as long as it lasts.
func _perform(a: Arm, k: int) -> void:
	var t := _since; var right := k == 1; var where := global_transform.affine_inverse() * _act_at if _act_at != Vector3.INF else Vector3(0.05, -0.12, -0.75); where = where.limit_length(2.0); var way := (where - a.shoulder).normalized()
	match _act:
		"use":
			if not right: return
			var face := _palm_on(Vector3(0.55, 0.85, 0.1), way); a.quick = 21.0; a.loose = 0.68
			if t < 0.07: a.to = a.at + Vector3(0.01, -0.02, 0.05); _set_curl(a, 0.05); a.to_turn = face.get_rotation_quaternion()
			else:
				var pull := smoothstep(0.25, 0.36, t) - smoothstep(0.44, 0.50, t)
				if t < 0.48: a.to = where - way * (0.015 if t > 0.2 else 0.04) + Vector3(0, -0.085, 0.02) * pull; a.to_turn = (Basis(Vector3.RIGHT, -0.45 * pull) * face).get_rotation_quaternion(); _set_curl(a, 0.0 if t < 0.19 else 0.72)
				else: _set_curl(a, 0.05)
		"plug":
			if not right: return
			var push := smoothstep(0.05, 0.15, t); a.quick = 26.0; a.loose = 0.7
			if t < 0.34: a.to = where + (Vector3(0.036, 0.0, 0.11) if t < 0.05 else Vector3(0.036, 0.0, 0.11 - 0.05 * push)); a.to_turn = (Basis(Vector3.FORWARD, 0.35 * smoothstep(0.14, 0.22, t)) * _palm_on(Vector3.RIGHT, _held_way(true))).get_rotation_quaternion(); _set_curl(a, 0.55 if t < 0.24 else -0.1)
			else: _set_curl(a, 0.0)
		"fit":
			if not right and _act_at == Vector3.INF: return
			a.quick = 22.0; a.loose = 0.65
			if t < 0.26: a.to = where + Vector3(a.side * 0.12, 0.02, 0.10 - 0.08 * smoothstep(0.02, 0.14, t)); a.to_turn = _palm_on(Vector3(a.side * 0.7, 0.4, 0.6), Vector3(-a.side * 0.2, 0.25, -1)).get_rotation_quaternion(); _set_curl(a, 0.35 if t < 0.15 else -0.12)
			else: _set_curl(a, 0.0)
		"throw":
			a.quick = 25.0; a.loose = 0.55; a.to = Vector3(a.side * 0.22, -0.15, -1.02 if t < 0.17 else -0.70); a.to_turn = _palm_on(Vector3(a.side * 0.35, 0.95, 0.25), Vector3(-a.side * 0.05, 0.38, -1)).get_rotation_quaternion(); _set_curl(a, -0.22 if t < 0.2 else 0.1)
		"drop": a.to = a.at.lerp(a.to, 0.25) + Vector3(a.side * 0.09, 0.03, 0.02); a.quick = 16.0; _set_curl(a, -0.15)
		"stow":
			if not right: return
			a.quick = 17.0; a.loose = 0.7
			if t < 0.14: a.to = Vector3(0.36, -0.10, -0.42); _set_curl(a, 0.6)
			elif t < 0.40: a.to = Vector3(0.46, -0.02, 0.14); a.to_turn = _palm_on(Vector3(0.8, -0.2, -0.5), Vector3(-0.1, 0.8, 0.5)).get_rotation_quaternion(); _set_curl(a, 0.6 if t < 0.32 else -0.1)
		"refuse":
			# An open hand, palm out, waved from side to side: no.
			if not right: return
			a.to = Vector3(0.19, -0.255, -0.50); a.quick = 19.0; a.to_turn = (Basis(Vector3.UP, sin(t * 19.0) * 0.42 * smoothstep(0.75, 0.45, t)) * _palm_on(Vector3(0.15, 0.25, 1.0), Vector3(-0.1, 1.0, -0.25))).get_rotation_quaternion(); _set_curl(a, -0.05)
		"idle":
			# One hand comes up, runs its fingers through, and the wrist goes once right round.
			if not right: return
			var up := smoothstep(0.0, 0.4, t) * smoothstep(2.6, 2.1, t); a.to += Vector3(-0.055, 0.085, -0.03) * up; a.quick = 9.0; a.to_turn = Quaternion((a.to_turn * Vector3.FORWARD).normalized(), smoothstep(0.7, 1.5, t) * TAU) * a.to_turn if t > 0.7 and t < 1.5 else a.to_turn
			for f in FINGERS: a.to_curl[f] = lerpf(0.4, 0.45 + 0.5 * sin((t - 1.3) * 7.0 - f * 0.9), up) if t > 1.3 else lerpf(0.4, 0.05, up)
		"dust":
			# Both hands rubbed together and shaken out.
			var up := smoothstep(0.0, 0.35, t) * smoothstep(1.9, 1.5, t); var rub := sin(t * 17.0) * smoothstep(0.35, 0.5, t) * smoothstep(1.35, 1.2, t); a.quick = 14.0; a.to = a.to.lerp(Vector3(a.side * (0.036 + 0.05 * smoothstep(1.2, 1.35, t)), -0.285 + a.side * rub * 0.010, -0.44 + a.side * rub * 0.026), up)
			a.to_turn = a.to_turn.slerp(_palm_on(Vector3(a.side, 0.1, 0.05), Vector3(-a.side * 0.05, 0.35, -1)).get_rotation_quaternion(), up); _set_curl(a, lerpf(0.4, 0.02, up))
		"shake":
			if right: return
			var up := smoothstep(0.0, 0.25, t) * smoothstep(1.3, 1.0, t); a.to += Vector3(0.05, 0.08, -0.03) * up; a.to_turn = Quaternion(Vector3.FORWARD, sin(t * 30.0) * 0.5 * up * smoothstep(1.0, 0.6, t)) * a.to_turn; _set_curl(a, lerpf(0.4, 0.0, up)); a.quick = 12.0


# --- springs and bones ----------------------------------------------------------------------------

func _parts_of(dt: float) -> int: return maxi(1, ceili(dt / 0.009))


func _move(a: Arm, dt: float) -> void:
	var n := _parts_of(dt); var h := dt / n; var before := a.at
	for i in n:
		a.speed += ((a.to - a.at) * a.quick * a.quick - a.speed * 2.0 * a.loose * a.quick) * h; a.at += a.speed * h
		var off := a.to_turn * a.turn.inverse(); if off.w < 0.0: off = -off
		var far := off.get_angle(); var w := a.quick * 1.05; a.spin += ((off.get_axis() * far if far > 0.0005 else Vector3.ZERO) * w * w - a.spin * 1.5 * w) * h; var fast := a.spin.length()
		if fast > 0.0005: a.turn = (Quaternion(a.spin / fast, fast * h) * a.turn).normalized()
		for k in FINGERS:
			var f := 21.0 - k * 2.0; a.curling[k] += ((a.to_curl[k] - a.curl[k]) * f * f - a.curling[k] * 1.25 * f) * h; a.curl[k] = a.curl[k] + a.curling[k] * h
			if a.stuck > 0.5 and a.curl[k] > a.close[k] + 0.03: a.curl[k] = a.close[k] + 0.03; a.curling[k] = 0.0
	if a.stuck > 0.0: a.at = a.at.lerp(a.to, a.stuck); a.turn = a.turn.slerp(a.to_turn, a.stuck); a.speed = a.speed.lerp((a.at - before) / dt, a.stuck).limit_length(3.0)
	var pole := _outward(a) + Vector3(_sway.x * 2.2, _sway.y * 1.5, 0) + Vector3(sin(_clock * 43.0 + a.side), sin(_clock * 37.0), 0) * 0.022 * _load * float(a.stuck > 0.5) + Vector3(-a.side * 0.25 * _load, 0, 0); a.elbow = a.elbow.lerp(pole, 1.0 - exp(-dt * 9.0))


## A finger's two bones on a right palm. 0 is straight, 1 is shut, below 0 is spread back, and its end may be bent `more`. The last is the thumb.
static func finger(k: int, c: float, more := 0.0) -> Array[Transform3D]:
	var root: Transform3D; var bend := lerpf(0.06, 1.30, c)
	if k < 3: root = Transform3D(Basis(Vector3.UP, (1 - k) * 0.10 * (1.0 - clampf(c, 0.0, 1.0))) * Basis(Vector3.RIGHT, -lerpf(0.02, 1.22, c)), Vector3((k - 1) * 0.031, 0.0, -0.098))
	else:
		var open := Basis.looking_at(Vector3(-0.62, -0.18, -0.76), Vector3(-0.55, 0.75, 0.2)); var shut := Basis.looking_at(Vector3(0.40, -0.62, -0.68), Vector3(-0.55, -0.70, 0.30)); root = Transform3D(Basis(open.get_rotation_quaternion().slerp(shut.get_rotation_quaternion(), clampf(c, -0.2, 1.0))), Vector3(-0.043, -0.012, -0.040)); bend = lerpf(0.10, 0.85, c)
	return [root, root * Transform3D(Basis(Vector3.RIGHT, -bend - more), Vector3(0, 0, -0.052))]


func _pose(a: Arm) -> void:
	var hand := Basis(a.turn); var ball := a.at / SIZE - hand * Vector3(GRIP.x * a.side, GRIP.y, GRIP.z); var from := (a.shoulder + Vector3(_sway.x * 0.3, _sway.y * 0.3 - _load * 0.03, 0)) / SIZE; var way := ball - from; var far := clampf(way.length(), 0.16, LONGEST / SIZE); var n := way.normalized()
	# The ram runs out before the elbow is ever straight, so it can never lock or flip over.
	var more := clampf(far / BENT - UPPER - FORE, 0.0, RUNS); var u := UPPER; var f := FORE + more; var along := (u * u - f * f + far * far) / (2.0 * far); var off := sqrt(maxf(0.0, u * u - along * along)); var out := a.elbow - n * a.elbow.dot(n)
	out = out.normalized() if out.length_squared() > 0.0001 else Vector3.DOWN; var elbow := from + n * along + out * off; ball = from + n * far
	var hinge := n.cross(out).normalized() * -1.0; var flip := _mirror(a); var upper := _bone(from, elbow, hinge); var fore := _bone(elbow, ball, hinge); var p := a.parts
	# A wrist bends only so far.
	var bent := fore.basis.inverse() * hand; var q := bent.get_rotation_quaternion(); var twist := Quaternion(0, 0, q.z, q.w); twist = twist.normalized() if twist.length_squared() > 0.0001 else Quaternion.IDENTITY; var swing := q * twist.inverse(); if swing.w < 0.0: swing = -swing
	var much := swing.get_angle(); if much > 1.15: swing = Quaternion(swing.get_axis(), 1.15); hand = fore.basis * Basis(swing * twist)
	var uf := Transform3D(upper.basis * flip, upper.origin); var ff := Transform3D(fore.basis * flip, fore.origin); var hf := Transform3D(hand * flip, ball); var reach := f - 0.062; var flipped := Transform3D(flip, Vector3.ZERO)
	p.upper.transform = uf * flipped; p.fore.transform = ff * flipped; var a1 := uf * Vector3(0.066, 0.020, -0.080); var a2 := ff * Vector3(0.066, 0.020, -0.052); p.cyl.transform = _bone(a1, a2, hinge); p.rod.transform = _bone(a2, a1, hinge)
	# Three stages share what the ram has run out.
	var each := (reach - 0.300) / 3.0
	for k in 3: p["ram%d" % (k + 1)].transform = ff * Transform3D(Basis.IDENTITY, Vector3(0, 0, -each * (k + 1))) * flipped
	var collar := ff * Transform3D(Basis.IDENTITY, Vector3(0, 0, -reach)); p.collar.transform = collar * flipped; p.wrist.transform = Transform3D(fore.basis * Basis(twist), collar.origin - fore.basis.z * 0.010); p.palm.transform = hf * flipped
	for k in FINGERS: var b := finger(k, a.curl[k], a.wrap[k] * smoothstep(0.2, 1.0, a.stuck) if a.holds else 0.0); p["bone%d" % k].transform = hf * b[0] * flipped; p["tip%d" % k].transform = hf * b[1] * flipped
	_hang(a, ff, collar)
	if a.side > 0.0: _fold(p.cutter, collar)
	# Clamped over the end of the ram, clear of the wrist.
	if a.side < 0.0 and _worn.has("PartDrill"): (_worn.PartDrill as Node3D).transform = collar * Transform3D(Basis.from_scale(Vector3.ONE * 0.70), Vector3(0, 0.075, -0.06 + (sin(_clock * 88.0) * 0.006 if _boring else 0.0)))
	if a.side > 0.0 and _worn.has("PartSounder"): (_worn.PartSounder as Node3D).transform = collar * Transform3D(Basis.from_scale(Vector3.ONE * 0.45), Vector3(0.075, 0.02, 0.05))


## A limb from here to there, bending about `hinge`.
func _bone(from: Vector3, to: Vector3, hinge: Vector3) -> Transform3D:
	var z := (from - to).normalized(); var x := (hinge - z * hinge.dot(z)).normalized(); return Transform3D(Basis(x, z.cross(x), z), from)


## The hose from the forearm to the wrist: it bows out when the ram is in and draws straighter as it goes.
func _hang(a: Arm, fore: Transform3D, collar: Transform3D) -> void:
	var p0 := fore * Vector3(0.057, -0.041, -0.217); var p3 := collar * Vector3(0.049, -0.037, 0.038); var far := p0.distance_to(p3); var k := 0.055 + far * 0.30; var drop := Vector3(0, -0.02 - 0.05 * smoothstep(0.1, 0.5, far) * smoothstep(1.6, 0.5, far), 0) + Vector3(-_swaying.x, -_swaying.y, 0) * 0.015
	var p1 := p0 + fore.basis * Vector3(0.42, -0.31, -0.85) * k + drop; var p2 := p3 + collar.basis * Vector3(0.52, -0.42, 0.74) * k + drop; var was := p0; var ran := 0.0; var made := 0; var steps := 40
	var side := fore.basis.x
	for i in range(1, steps + 1):
		var t := i / float(steps); var s := 1.0 - t; var here := p0 * s * s * s + p1 * 3.0 * s * s * t + p2 * 3.0 * s * t * t + p3 * t * t * t; var d := here - was; var long := d.length()
		if long < 0.00001: continue
		var y := d / long; var x := (side - y * side.dot(y)).normalized(); side = x; var turn := Basis(x, y, x.cross(y))
		while made * 0.0112 <= ran + long and made < HOSE: a.hose.set_instance_transform(made, Transform3D(turn, was + y * (made * 0.0112 - ran))); made += 1
		ran += long; was = here
	a.hose.visible_instance_count = made


# --- the cutter -----------------------------------------------------------------------------------

## Folded it lies back along the forearm; out, it looks where it cuts.
func _fold(m: MeshInstance3D, collar: Transform3D) -> void:
	var hinge := collar * Vector3(0, 0.0635, 0.004); var flat := collar.basis.orthonormalized() * Basis(Vector3.RIGHT, PI * (1.0 - _out)); var aimed := flat
	if _out > 0.4 and _bite != Vector3.ZERO: var to := (_all.global_transform.affine_inverse() * _bite - hinge).normalized(); var want := Basis.looking_at(to, collar.basis.y); aimed = Basis(flat.get_rotation_quaternion().slerp(want.get_rotation_quaternion(), smoothstep(0.4, 0.95, _out)))
	m.transform = Transform3D(aimed, hinge)


var _torch: Node3D
var _off := Vector3.ZERO


## The arms put away, and the torch somewhere else: another body has its own.
func bare(away: bool, torch: Node3D) -> void: _all.visible = not away; _torch = torch; beam.scale = Vector3.ONE
## The cutter gone from the right wrist, or back.
func lose(gone: bool) -> void: (_arms[1].parts.cutter as Node3D).visible = not gone


func _cutter(dt: float) -> void:
	_cool(dt)
	for n in _parts_of(dt): var h := dt / _parts_of(dt); _outing += (((1.0 if _cutting else 0.0) - _out) * 480.0 - _outing * 27.0) * h; _out = clampf(_out + _outing * h, -0.04, 1.08)
	var on := _cutting and _out > 0.8; beam.visible = on
	if not on: sparks.stop(); return
	var from := _all.global_transform * ((_arms[1].parts.cutter as MeshInstance3D).transform * Vector3(0, -0.006, -0.130)) if _torch == null else _torch.global_transform * Vector3(0, -0.01, -0.08); var way := _bite - from
	if way.length() < 0.01: return
	if _idles: way = way.normalized() * FLAME
	beam.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, way.normalized())).scaled_local(Vector3(1, way.length(), 1)), from + way * 0.5)
	if _idles: sparks.stop(); return
	sparks.work(_bite, _off - way.normalized() * 0.7, dt)


## The cutter, from the right wrist to where it bites. It swings out first.
## `off` is the way the surface there faces.
func cut(on: bool, where: Vector3, off := Vector3.ZERO) -> void:
	_cutting = on; _off = off; _idles = false
	if on: _bite = where


## Lit, with nothing in front of it: a hand's breadth of flame, and no sparks.
const FLAME := 0.16
var _idles := false
func burn(where: Vector3) -> void: cut(true, where); _idles = true


## A burn left on something the cutter will not go through. The oldest is used again.
func scorch(where: Vector3, up: Vector3) -> void:
	if _burns.size() > 0 and _burns[_last].global_position.distance_to(where) < 0.03: _glow(_last); return
	if _burn == null:
		var i := Image.create(32, 32, false, Image.FORMAT_RGBA8)
		for y in 32: for x in 32: i.set_pixel(x, y, Color(0.01, 0.008, 0.006, smoothstep(1.0, 0.25, Vector2(x - 15.5, y - 15.5).length() / 15.5) * 0.85))
		_burn = ImageTexture.create_from_image(i)
		for y in 32: for x in 32: i.set_pixel(x, y, Color(1.0, 0.36, 0.09) * pow(maxf(0.0, 1.0 - Vector2(x - 15.5, y - 15.5).length() / 9.0), 1.5))
		_ember = ImageTexture.create_from_image(i)
	if _burns.size() < 90: var d := Decal.new(); d.texture_albedo = _burn; d.texture_emission = _ember; d.size = Vector3(0.09, 0.08, 0.09); d.top_level = true; add_child(d); _burns.append(d); _last = _burns.size() - 1
	else: _last = (_last + 1) % _burns.size()
	_burns[_last].global_transform = Transform3D(Basis(Quaternion(Vector3.UP, up)), where); _glow(_last)


## It glows where the flame has just been, and goes dark by itself.
const COOLS := 3.5
var _ember: ImageTexture
var _cooling := {}
func _glow(k: int) -> void: _cooling[k] = 1.0
func _cool(dt: float) -> void:
	for k: int in _cooling.keys():
		_cooling[k] -= dt / COOLS; _burns[k].emission_energy = 6.0 * pow(maxf(_cooling[k], 0.0), 2.0); if _cooling[k] <= 0.0: _cooling.erase(k)
