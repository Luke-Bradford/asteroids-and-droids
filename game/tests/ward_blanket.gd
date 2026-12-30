extends SceneTree
## The blanket round S-1 when it stands: with every way its right arm is turned, how it lies is made of the shapes it was laid in, all in all once,
## and nothing jumps on the way from one to the next; with that arm lifted nobody sees it through a hole in the blanket; the same of its steps, and of the fingers of both hands. And the blanket it
## sat in is changed for this one without anybody seeing it. godot --headless -s tests/ward_blanket.gd
## Triangles for all of it.
const MOST := 85000

var good := 0
var bad := 0
var _cloth := PackedVector3Array()


func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: bad += 1; print("  FAILED: ", what)


func _init() -> void:
	var s := SitterModel.new("stand_wrapped"); var count := s.cape.get_blend_shape_count(); var names: Array[String] = []
	for k in count: names.append(String((s.cape.mesh as ArrayMesh).get_blend_shape_name(k)))
	ok(count >= 5 and names.any(func(n: String) -> bool: return n.begins_with("bent")), "it has all its shapes: %s" % [names])
	ok(_lies(s).all(func(w: float) -> bool: return w < 0.001), "with the arm hanging it lies as it was drawn")
	s.pose("holds"); ok(_most(s) == _nearest(names, s), "holding, it lies as it was laid for that")
	for how: String in ["stand_wrapped", "holds", "palm"]:
		var was: Array[float] = []
		for turn in range(-25, 26):
			s.pose(how); var arm: Node3D = s.joints.UpperArm; arm.basis = Basis.from_euler(arm.basis.get_euler() + Vector3(deg_to_rad(turn), 0, 0)); var on := _lies(s)
			var all := 0.0; var step := 0.0
			for k in count: all += on[k]; step = maxf(step, absf(on[k] - was[k]) if was else 0.0)
			ok(all < 1.001 and on.min() >= 0.0, "%s %d: never more than one of it: %.2f" % [how, turn, all]); ok(step < 0.35, "%s %d: it does not jump: %.2f" % [how, turn, step]); was = on
	# As it walks its right arm swings, straight: nothing lifts the blanket then, and it is laid in none of the ways it has for an arm held out.
	s.pose("stand_wrapped"); var hangs: Basis = s.joints.UpperArm.basis
	for turn in range(-int(MillNurseBody.ARMS), int(MillNurseBody.ARMS) + 1):
		s.joints.UpperArm.basis = Basis(Vector3.RIGHT, deg_to_rad(turn)) * hangs; var on := _lies(s)
		ok(range(count).all(func(k: int) -> bool: return on[k] < 0.01 or names[k].begins_with("loose") or names[k].begins_with("arm-")), "an arm that swings %d degrees lifts nothing: %s" % [turn, on])
	s.pose("stand_wrapped"); var steps := names.filter(func(n: String) -> bool: return n.begins_with("step")); ok(steps.size() == 2, "and one for a step with either leg")
	for n: String in steps:
		var a := deg_to_rad(n.trim_prefix("step").to_float() / 10.0); (s.joints.Thigh as Node3D).basis = Basis(Vector3.RIGHT, a); (s.joints.ThighL as Node3D).basis = Basis(Vector3.RIGHT, -a); ok(absf(_lies(s)[names.find(n)] - 1.0) < 0.001, "%s is for that leg in front" % n)
	for left in 2:
		var hand := s._hands[left]; var kinds := hand.get_blend_shape_count(); ok(kinds >= 4, "fingers close in steps: %d" % kinds)
		for k in kinds:
			var much := String((hand.mesh as ArrayMesh).get_blend_shape_name(k)).trim_prefix("curl").to_float(); (s.joints["FingersL" if left else "Fingers"] as Node3D).basis = Basis(Vector3.BACK, deg_to_rad(much if left else -much)); s._close(hand, s._turned(left == 1)); ok(absf(hand.get_blend_shape_value(k) - 1.0) < 0.001, "turned %.0f degrees they are closed so far" % much)
	var many := 0; for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): many += m.mesh.get_faces().size() / 3 if not String(m.get_parent().name).ends_with("L") else 0
	ok(many <= MOST, "it is no more than %d triangles, its left and right counted once: %d" % [MOST, many]); _covers(s)
	_knocks(s); _gets_up()
	s.free(); print("WARD BLANKET %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)


## Its right arm lifted, as the game lifts it: into which pose, how much of the way, how far its hand is shut, how far on a knock is; and how far it is round a wrist.
const LIFTED: Array[Array] = [["holds", 0.25, 0, 0], ["holds", 0.5, 0, 0], ["holds", 0.75, 0, 0], ["holds", 1.0, 0, 0], ["holds", 1.0, 0, 0, 0.5], ["holds", 1.0, 0, 0, 1.0], ["palm", 0.25, 0, 0], ["palm", 0.5, 0, 0],
	["palm", 0.75, 0, 0], ["palm", 1.0, 0, 0], ["palm", 1.0, 0.5, 0], ["palm", 1.0, 1.0, 0], ["palm", 1.0, 1.0, 0.5], ["palm", 1.0, 1.0, 1.0]]
## From where it is looked at then: degrees round it from its right side on to behind it, and how high. And how far off: beside it, or a step away.
const ROUND: Array[int] = [0, 25, 50, 75, 90, 110, 135]
const HIGH: Array[float] = [0.9, 1.3, 1.7]
const OFF: Array[float] = [0.9, 1.5]
## How much of its arm down to the middle of the forearm may show there, in square centimetres: a thread's breadth along an edge, and no hole.
const SHOWS := 4.0
## How many looks to a side it is looked over with, two centimetres apart.
const LOOKS := 40
const DEEP := 0.05
## How far down the forearm the blanket covers it from there, of its length: the rest comes out in front.
const COVERED := 0.40


## Nobody sees its arm through the blanket, from behind or from the side, at any time while it is up.
func _covers(s: SitterModel) -> void:
	for l: Array in LIFTED:
		s.pose(l[0], "stand_wrapped", smoothstep(0.0, 1.0, l[1]))
		for j: String in MillNurseBody.FIST: _turned(s, j, MillNurseBody.FIST[j], l[2])
		for j: String in MillNurseBody.RAPS: _turned(s, j, MillNurseBody.RAPS[j], l[3])
		if l.size() > 4:
			var was := _palm(s); for j: String in MillNurseBody.ROUND: _turned(s, j, MillNurseBody.ROUND[j], l[4])
			ok(_palm(s).distance_to(was) < 0.005, "closing round a wrist, %.1f of the way, its palm stays under it: %.1f mm" % [l[4], _palm(s).distance_to(was) * 1000.0])
		s._lay()
		var cloth := TriangleMesh.new(); _cloth = _faces(s); cloth.create_from_faces(_cloth); var worst := 0.0; var from := ""; var gone := 0; var through := ""
		for turn in ROUND:
			for high in HIGH: for off in OFF:
				var a := deg_to_rad(turn); var eye := Vector3(cos(a) * off, high, sin(a) * off); var told := "%d degrees round, %.2f m up, %.1f m off" % [turn, high, off]
				var shows := _shows(s, cloth, eye); if shows > worst: worst = shows; from = told
				var wrong := _wrong(cloth, eye); if wrong > gone: gone = wrong; through = told
		ok(worst <= SHOWS, "%s: its arm is under the blanket and not seen through it: %.1f cm2 from %s" % [l, worst, from])
		ok(gone == 0, "%s: nobody looks at wool from the side it was not drawn on, and through it: %d of the %d looks from %s" % [l, gone, LOOKS * LOOKS, through])


## Its palm lies on the door; its fist lands there too, neither short of it nor in it, and is drawn back before that so far that it is seen.
func _knocks(s: SitterModel) -> void:
	s.pose("palm"); s._lay(); var door := _reach(s); var far: Array[float] = []
	for drawn: float in [0.0, 1.0]:
		s.pose("palm"); for j: String in MillNurseBody.FIST: _turned(s, j, MillNurseBody.FIST[j], 1.0)
		for j: String in MillNurseBody.RAPS: _turned(s, j, MillNurseBody.RAPS[j], drawn)
		s._lay(); far.append((_reach(s) - door) * 100.0)
	ok(absf(far[0]) < 0.8, "its fist lands on the door: %.1f cm short of it" % far[0]); ok(far[1] > 5.0, "and is drawn back first: %.1f cm" % far[1])


## The middle of its right palm, as MillNurseBody.palm() has it.
func _palm(s: SitterModel) -> Vector3: return (_place(s, s.joints.Hand).origin + _place(s, s.joints.Fingers).origin) * 0.5


## How far in front of it its right hand reaches, with its fingers as they are.
func _reach(s: SitterModel) -> float:
	var hand := s._hands[0]; var at := _place(s, hand); var far := INF
	for p: Vector3 in hand.bake_mesh_from_current_blend_shape_mix().get_faces(): far = minf(far, (at * p).z)
	return far


## Pictures a second; how far, in metres, any of the blanket goes between two of them; and how far off what it was there may be, where one
## blanket is changed for the other. One corner in so many is followed.
const RATE := 60.0
const GOES := 0.06
const CHANGES := 0.02
const FEW := 5


## All the way up off its stool nothing of the blanket jumps: not where the loose one is changed for the one it wears, nor in its stripes, its binding and what is sewn on it.
func _gets_up() -> void:
	var body := MillNurseBody.new(); body.model = SitterModel.new("sit"); body.add_child(body.model); var seat := WardSet.beside(WardSet.BEDS, WardSet.SITS); var stands := Transform3D(Basis(Vector3.UP, MillNurse.new().yaw), MillNurse.STANDS)
	var was: Array[PackedVector3Array] = []; var worn := false; var most := 0.0; var when := 0.0; var up := 0.0; var changed := 0; var few: Array = []
	while up < 1.0:
		up = minf(1.0, up + 1.0 / RATE / MillNurseBody.RISES); body.wears(up); var u := body.gets_up(up); var s := body.model; if s.cape.visible: s._lay()
		if few.is_empty() or s.cape.visible != worn: few = _few(s.cape if s.cape.visible else s.blanket)
		var at := Transform3D(seat.basis.orthonormalized().slerp(stands.basis, u), seat.origin.lerp(stands.origin, u))
		if was.is_empty() or s.cape.visible == worn:
			var now := _followed(s, at, few)
			if was: for k in now.size(): for i in now[k].size(): var far := was[k][i].distance_to(now[k][i]); if far > most: most = far; when = up
			was = now
		else:
			# Nothing says which corner of the one is which of the other: so whatever is of one stuff has that stuff near it in the other.
			changed += 1; var before := _spread(s, at, s.blanket); var after := _spread(s, at, s.cape)
			for kind: String in before:
				var off := _off(before[kind], after[kind]); if kind != "mark": off = maxf(off, _off(after[kind], before[kind])) # the worn one has more sewn on it
				ok(off <= CHANGES, "where the one blanket is changed for the other, what is %s of it stays: %.1f cm off" % [kind, off * 100.0])
			was = _followed(s, at, few)
		worn = s.cape.visible
	ok(changed == 1, "it is changed once"); ok(most <= GOES, "getting up, no part of the blanket goes more than %.1f cm from one picture to the next: %.1f cm, %.2f of the way up" % [GOES * 100.0, most * 100.0, when]); body.free()


## One corner in FEW of every surface of a blanket, and of its shapes.
func _few(m: MeshInstance3D) -> Array:
	var mesh := m.mesh as ArrayMesh; var some := func(p: PackedVector3Array) -> PackedVector3Array: return PackedVector3Array(range(0, p.size(), FEW).map(func(i: int) -> Vector3: return p[i]))
	return range(mesh.get_surface_count()).map(func(k: int) -> Array: return [some.call(mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]), mesh.surface_get_blend_shape_arrays(k).map(func(a: Array) -> PackedVector3Array: return some.call(a[Mesh.ARRAY_VERTEX]))])


## Where those are of the one it has on now.
func _followed(s: SitterModel, at: Transform3D, few: Array) -> Array[PackedVector3Array]:
	var m := s.cape if s.cape.visible else s.blanket; var to := at * _place(s, m); var out: Array[PackedVector3Array] = []
	for l: Array in few: out.append(to * _mixed(m, l[0], l[1]))
	return out


## Places all over it, FINE apart or less, by what it is of there: "oat", "dark", or "mark".
const FINE := 0.015
func _spread(s: SitterModel, at: Transform3D, m: MeshInstance3D) -> Dictionary:
	var out := {}; var to := at * _place(s, m); var mesh := m.mesh as ArrayMesh
	for k in mesh.get_surface_count():
		var kind := mesh.surface_get_name(k).trim_prefix("wool_").get_slice("_", 0); var p := _now(m, k); var of: PackedInt32Array = mesh.surface_get_arrays(k)[Mesh.ARRAY_INDEX]; var some: PackedVector3Array = out.get(kind, PackedVector3Array())
		for i in range(0, of.size(), 3):
			var a := to * p[of[i]]; var b := to * p[of[i + 1]]; var c := to * p[of[i + 2]]; var n := ceili(maxf(a.distance_to(b), maxf(b.distance_to(c), c.distance_to(a))) / FINE); n = maxi(n, 1)
			for x in n + 1: for y in n + 1 - x: some.append(a + (b - a) * x / n + (c - a) * y / n)
		out[kind] = some
	return out


## How far the one of these places is that lies furthest from any of those; no more than three times FINE is told apart.
func _off(these: PackedVector3Array, those: PackedVector3Array) -> float:
	var near := {}; var most := 0.0
	for p in those: near.get_or_add(Vector3i((p / FINE).floor()), []).append(p)
	for p in these:
		var c := Vector3i((p / FINE).floor()); var best := FINE * 3.0
		for reach in range(0, 4):
			if best <= FINE * (reach - 1): break
			for x in range(-reach, reach + 1): for y in range(-reach, reach + 1): for z in range(-reach, reach + 1):
				if maxi(absi(x), maxi(absi(y), absi(z))) == reach: for q: Vector3 in near.get(c + Vector3i(x, y, z), []): best = minf(best, p.distance_to(q))
		most = maxf(most, best)
	return most


## Where its corners are, with its shapes as they are.
func _now(m: MeshInstance3D, k: int) -> PackedVector3Array:
	var mesh := m.mesh as ArrayMesh; return _mixed(m, mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX], mesh.surface_get_blend_shape_arrays(k).map(func(a: Array) -> PackedVector3Array: return a[Mesh.ARRAY_VERTEX]))
func _mixed(m: MeshInstance3D, p: PackedVector3Array, ways: Array) -> PackedVector3Array:
	var now := p.duplicate(); var whole := (m.mesh as ArrayMesh).blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED
	for w in ways.size():
		var much := m.get_blend_shape_value(w); if much < 0.0001: continue
		var q: PackedVector3Array = ways[w]; for i in p.size(): now[i] += (q[i] - p[i] if whole else q[i]) * much
	return now


func _turned(s: SitterModel, j: String, by: Array, share: float) -> void: var on: Node3D = s.joints[j]; on.basis = on.basis * Basis.from_euler(Vector3(by[0], by[1], by[2]) * PI / 180.0 * share)


## Where a joint is, from the feet of it. It is in no tree here.
func _place(s: SitterModel, n: Node) -> Transform3D:
	var at := Transform3D.IDENTITY
	while n != s: at = (n as Node3D).transform * at; n = n.get_parent()
	return at


## Every three corners of the blanket as it lies now, without what is only painted on it.
func _faces(s: SitterModel) -> PackedVector3Array:
	var out := PackedVector3Array(); var m := s.cape.mesh as ArrayMesh; var at := _place(s, s.cape)
	for k in m.get_surface_count():
		if m.surface_get_name(k) == "mark": continue # paint covers nothing
		var now := _now(s.cape, k); var of: PackedInt32Array = m.surface_get_arrays(k)[Mesh.ARRAY_INDEX]; for i in of: out.append(at * now[i])
	return out


## How much of the arm is seen from `eye` with nothing of the blanket before it, in square centimetres as it is on the arm.
func _shows(s: SitterModel, cloth: TriangleMesh, eye: Vector3) -> float:
	var all := 0.0
	for j: String in ["UpperArm", "Forearm"]:
		var it: MeshInstance3D = s.joints[j].get_child(0); var at := _place(s, it); var f := it.mesh.get_faces(); var long: float = it.get_aabb().position.y
		for i in range(0, f.size(), 3):
			var c := (f[i] + f[i + 1] + f[i + 2]) / 3.0; if j == "Forearm" and c.y < long * COVERED: continue
			var n := (f[i + 1] - f[i]).cross(f[i + 2] - f[i]); var p := at * c; if (at.basis * n).normalized().dot((eye - p).normalized()) > -0.2: continue # it faces the other way
			if _before(cloth, eye, p).x < 0.5: all += n.length() * 0.5 * 10000.0
	return all


## What of the blanket is between two places: x is 1 if it is drawn, and y is 1 if before that comes wool seen from behind, which the game leaves
## out, and none that is drawn within DEEP of it, as there is where one fold dips into the next.
func _before(cloth: TriangleMesh, eye: Vector3, to: Vector3) -> Vector2:
	var way := (to - eye).normalized(); var at := eye; var behind := INF
	for k in 12:
		var hit := cloth.intersect_segment(at, to); if hit.is_empty(): break
		var far := eye.distance_to(hit.position); var i: int = hit.face_index * 3
		if (_cloth[i + 1] - _cloth[i]).cross(_cloth[i + 2] - _cloth[i]).dot(way) > 0.0: return Vector2(1, float(far - behind > DEEP))
		behind = minf(behind, far); at = (hit.position as Vector3) + way * 0.0005
	return Vector2(0, float(behind < INF))


## How many looks, spread over the arm and what hangs from it, meet the back of a face of the blanket first: from the knot in its
## fist to past its elbow, not the whole of it. Only those that have another such beside
## them: one by itself has slipped in along an edge, and a hole is wider than that.
func _wrong(cloth: TriangleMesh, eye: Vector3) -> int:
	var to := Vector3(0.20, 1.10, -0.10); var way := (to - eye).normalized(); var side := way.cross(Vector3.UP).normalized(); var up := side.cross(way); var through := {}
	for j in LOOKS: for k in LOOKS:
		var spot := to + side * ((j + 0.5) / LOOKS - 0.5) * 0.64 + up * ((k + 0.5) / LOOKS - 0.5) * 0.9
		if _before(cloth, eye, eye + (spot - eye) * 2.0).y > 0.0: through[Vector2i(j, k)] = true
	return through.keys().filter(func(at: Vector2i) -> bool: return through.has(at + Vector2i.RIGHT) or through.has(at + Vector2i.LEFT) or through.has(at + Vector2i.UP) or through.has(at + Vector2i.DOWN)).size()


func _lies(s: SitterModel) -> Array[float]:
	s._lay(); var on: Array[float] = []
	for k in s.cape.get_blend_shape_count(): on.append(s.cape.get_blend_shape_value(k))
	return on


func _most(s: SitterModel) -> int: var on := _lies(s); return on.find(on.max())


## The shape that was laid with the arm as far forward as it is now.
func _nearest(names: Array[String], s: SitterModel) -> int:
	var off: Array = names.map(func(n: String) -> float: return 999.0 if n.begins_with("step") or n.begins_with("sits") else absf(n.trim_prefix("arm").trim_prefix("bent").trim_prefix("loose").to_float() / 10.0 - s._forward())); return off.find(off.min())
