class_name MillShards
extends Node3D
## What is left of a thing when the cutter is through with it: its own pieces. Its mesh is parted along a few slanting planes, every edge has the
## sheet's thickness and glows for a while, and behind each skin there is its inside, which nobody painted. They lie about for as long as anybody is
## by to see them: swept up later, when one is somewhere else.
## Parting takes a fifth of a second, so it is done aside, from the first touch of the cutter on.

const PARTS := 7
const LIES := 45.0
const MOST := 84
## Nearer than this nothing goes, looked at or not.
const BY := 14.0
const LOST := 300.0
const THICK := 0.007
const GLOWS := 3.2
const HOT := 7.0
## How fast the top of each goes outward, so that none is left standing on its edge.
const TOPPLES := 1.6

var _jobs := {}
var _lying: Array[Dictionary] = []


## The cutter is on it.
func begin(t: MillItem) -> void:
	if _jobs.has(t.id) or t.model == null or t.model.mesh == null or not t.model.mesh is ArrayMesh: return
	var job := {"from": [], "paints": [], "parts": [], "chance": hash([t.id, t.kind])}
	for k in t.model.mesh.get_surface_count(): job.from.append(t.model.mesh.surface_get_arrays(k)); job.paints.append(t.model.get_active_material(k))
	job.task = WorkerThreadPool.add_task(_part.bind(job)); _jobs[t.id] = job


## The cutter goes on through it: the lines it will part along open from where it bites, and glow. Left alone they go cold, and stay.
## `takes` is how many seconds of it there are. Each player counts for themselves: it is only for the eye.
func heat(t: MillItem, where: Vector3, dt: float, takes: float) -> void:
	begin(t); if not _jobs.has(t.id): return
	var job: Dictionary = _jobs[t.id]; job.held = job.get("held", 0.0) + dt; job.hot = 1.0
	if not job.has("seams"):
		if not WorkerThreadPool.is_task_completed(job.task): return
		job.seams = null; if (job.seam[0] as PackedVector3Array).is_empty(): return
		var all := []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = job.seam[0]; all[Mesh.ARRAY_NORMAL] = job.seam[1]; all[Mesh.ARRAY_TEX_UV] = job.seam[2]
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); var see := MeshInstance3D.new(); see.mesh = m; see.layers = t.model.layers; see.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; see.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var paint := ShaderMaterial.new(); paint.shader = load("res://kit/seam.gdshader"); m.surface_set_material(0, paint); t.model.add_child(see); job.seams = paint; job.far = m.get_aabb().size.length(); job.bite = see.to_local(where)
	if job.seams == null: return
	job.bite = (job.bite as Vector3).lerp(t.model.to_local(where), 1.0 - exp(-dt * 3.0)); (job.seams as ShaderMaterial).set_shader_parameter("bite", job.bite); (job.seams as ShaderMaterial).set_shader_parameter("reach", job.far * minf(job.held / takes, 1.0))


## It gives way. What it was is still there, for the last time.
func burst(t: MillItem) -> void:
	begin(t); if not _jobs.has(t.id): return
	var job: Dictionary = _jobs[t.id]; WorkerThreadPool.wait_for_task_completion(job.task); _jobs.erase(t.id)
	var hot := StandardMaterial3D.new(); hot.albedo_color = Color(0.46, 0.44, 0.42); hot.roughness = 0.5; hot.metallic = 0.5; hot.cull_mode = BaseMaterial3D.CULL_DISABLED; hot.emission_enabled = true; hot.emission = Color(1.0, 0.34, 0.08); hot.emission_energy_multiplier = HOT
	var heart := t.to_global(t.center_of_mass); var which: Variant = t.model.get_instance_shader_parameter("which")
	for p: Dictionary in job.parts:
		var m := ArrayMesh.new()
		for s: Array in p.skins: m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s[1]); m.surface_set_material(m.get_surface_count() - 1, _outer(job.paints[s[0]]) if s[0] >= 0 else hot if s[0] == -2 else _inside())
		var r := RigidBody3D.new(); var see := MeshInstance3D.new(); see.mesh = m; see.position = -p.middle; see.layers = t.model.layers; see.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; r.add_child(see)
		if which != null: see.set_instance_shader_parameter("which", which)
		var c := CollisionShape3D.new(); var hull := ConvexPolygonShape3D.new(); hull.points = p.hull; c.shape = hull; r.add_child(c)
		# Each falls for itself. Pieces that could lean on one another stood as they were cut, like a house of cards, with what had been inside
		# hanging among them.
		r.collision_layer = 0; r.collision_mask = 1; r.mass = clampf(t.mass / PARTS, 0.5, 12.0); r.gravity_scale = t.gravity_scale; r.linear_damp = 0.2; r.angular_damp = 0.8; r.continuous_cd = true; add_child(r)
		r.global_transform = t.model.global_transform.orthonormalized() * Transform3D(Basis.IDENTITY, p.middle); if t.gravity_scale > 0.0: r.global_position.y += 0.04
		var out := (r.global_position - heart).normalized(); if t.gravity_scale > 0.0: out.y = maxf(out.y, 0.0)  # not down, into what it stood on
		r.linear_velocity = t.linear_velocity + out * randf_range(0.5, 1.1) + Vector3(0, 0.5, 0) * t.gravity_scale; r.angular_velocity = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 2.2 + Vector3.UP.cross(out) * TOPPLES
		_lying.append({"node": r, "left": LIES + randf() * 4.0, "see": see})
	create_tween().tween_property(hot, "emission_energy_multiplier", 0.0, GLOWS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	while _lying.size() > MOST: (_lying.pop_front().node as Node).queue_free()


func _process(dt: float) -> void:
	for id: int in _jobs:
		var job: Dictionary = _jobs[id]; if job.get("hot", 0.0) <= 0.0 or job.get("seams") == null: continue
		(job.seams as ShaderMaterial).set_shader_parameter("heat", HOT * 0.4 * pow(job.hot, 2.0)); job.hot = maxf(0.0, job.hot - dt / GLOWS)
	if _lying.is_empty(): return
	var eye := get_viewport().get_camera_3d(); if eye == null: return
	for l in _lying:
		var at: Vector3 = (l.node as Node3D).global_position
		var far := at.distance_to(eye.global_position)
		if far > LOST or (far > BY and not eye.is_position_in_frustum(at)): l.left -= dt
		if l.left <= 0.0: (l.node as Node).queue_free()
	_lying = _lying.filter(func(l: Dictionary) -> bool: return l.left > 0.0)


## It went another way: it was fed whole, or the game is over.
func forget(id: int) -> void: if _jobs.has(id): WorkerThreadPool.wait_for_task_completion(_jobs[id].task); _jobs.erase(id)
func _exit_tree() -> void: for id: int in _jobs.keys(): forget(id)


## What is painted black in the model stands for where nobody could see in. Now they can.
static func _outer(m: Material) -> Material:
	if m is ShaderMaterial and (m as ShaderMaterial).get_shader_parameter("colour") is Vector3 and ((m as ShaderMaterial).get_shader_parameter("colour") as Vector3).length() < 0.04: return _inside()
	return m


## The back of a sheet: wash primer, as it left the mill, and a hundred years of damp.
const BACK := "res://assets/textures/Paint004/%s.jpg"
static var _dark: StandardMaterial3D
static func _inside() -> StandardMaterial3D:
	if _dark == null:
		_dark = StandardMaterial3D.new(); _dark.albedo_color = Color(0.55, 0.44, 0.40); _dark.roughness = 0.9; _dark.metallic = 0.25; _dark.uv1_triplanar = true; _dark.uv1_scale = Vector3.ONE * 1.6
		_dark.albedo_texture = Pages.read(BACK % "diff"); _dark.normal_enabled = true; _dark.normal_texture = Pages.read(BACK % "nor"); _dark.normal_scale = 0.5
	return _dark


# --- aside -------------------------------------------------------------------------------------------

const KEPT: Array[int] = [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]

static func _part(job: Dictionary) -> void:
	var chance := RandomNumberGenerator.new(); chance.seed = job.chance; var first := {"at": [], "cuts": PackedVector3Array()}
	for a: Array in job.from: first.at.append(a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range((a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())))
	var parts: Array[Dictionary] = [first]; _measure(job.from, first)
	while parts.size() < PARTS:
		parts.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return (a.room as AABB).size.length() > (b.room as AABB).size.length())
		var big: Dictionary = parts.pop_front(); var room: AABB = big.room; var along := Vector3.ZERO; along[room.size.max_axis_index()] = 1.0
		var n := (along + Vector3(chance.randf_range(-1, 1), chance.randf_range(-1, 1), chance.randf_range(-1, 1)) * 0.34).normalized()
		var two := _split(job.from, big, Plane(n, n.dot(room.get_center() + along * room.size[room.size.max_axis_index()] * chance.randf_range(-0.14, 0.14))))
		if two.size() == 2: parts.append_array(two); continue
		big.room = AABB(room.position, room.size * 0.01); parts.append(big)
		if parts.all(func(p: Dictionary) -> bool: return (p.room as AABB).size.length() < 0.02): break
	for p in parts: _measure(job.from, p); job.parts.append(_made(job.from, p))
	job.seam = _seams(parts)


## A ribbon along every cut, lying on the skin. Two parts share a cut: it is drawn once.
const WIDE := 0.0035
static func _seams(parts: Array[Dictionary]) -> Array:
	var at := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var had := {}
	for p in parts:
		var c: PackedVector3Array = p.cuts
		for i in range(0, c.size(), 3):
			var a := c[i]; var b := c[i + 1]; var out := c[i + 2]; var key := [Vector3i(((a + b) * 2000.0).round()), Vector3i((out * 8.0).round())]; if had.has(key): continue
			had[key] = true; var side := (b - a).cross(out).normalized() * WIDE; if side == Vector3.ZERO: continue
			var up := out * 0.0012
			for q: Array in [[a, -1], [b, -1], [b, 1], [a, -1], [b, 1], [a, 1]]: at.append((q[0] as Vector3) + side * q[1] + up); n.append(out); uv.append(Vector2(0, 0.5 + 0.5 * q[1]))
	return [at, n, uv]


static func _measure(from: Array, p: Dictionary) -> void:
	var least := Vector3.INF; var most := -Vector3.INF
	for k in from.size(): var v: PackedVector3Array = from[k][Mesh.ARRAY_VERTEX]; for i: int in p.at[k]: least = least.min(v[i]); most = most.max(v[i])
	p.room = AABB(least, most - least) if least < Vector3.INF else AABB()


## Everything of a part on one side of a plane, and everything on the other. What crosses it is cut in two, and the cut is remembered.
static func _split(from: Array, p: Dictionary, by: Plane) -> Array[Dictionary]:
	var over := {"at": [], "cuts": PackedVector3Array()}; var under := {"at": [], "cuts": PackedVector3Array()}; var some := [0, 0]
	# An edge left by an earlier cut is parted by this one too, or a strip of it stands out of the piece that kept it.
	var edges: PackedVector3Array = p.cuts
	for i in range(0, edges.size(), 3):
		var here := by.distance_to(edges[i]); var there := by.distance_to(edges[i + 1]); var near := over if here >= 0.0 else under
		if (here >= 0.0) == (there >= 0.0): near.cuts.append_array([edges[i], edges[i + 1], edges[i + 2]]); continue
		var on := edges[i].lerp(edges[i + 1], here / (here - there)); near.cuts.append_array([edges[i], on, edges[i + 2]]); (under if here >= 0.0 else over).cuts.append_array([on, edges[i + 1], edges[i + 2]])
	for k in from.size():
		var a: Array = from[k]; var at: PackedInt32Array = p.at[k]; var up := PackedInt32Array(); var down := PackedInt32Array()
		for i in range(0, at.size(), 3):
			var t := [at[i], at[i + 1], at[i + 2]]; var d: Array[float] = []; for q: int in t: d.append(by.distance_to(a[Mesh.ARRAY_VERTEX][q]))
			if d[0] >= 0.0 and d[1] >= 0.0 and d[2] >= 0.0: up.append_array(t); continue
			if d[0] < 0.0 and d[1] < 0.0 and d[2] < 0.0: down.append_array(t); continue
			var one := 0 if (d[1] >= 0.0) == (d[2] >= 0.0) else 1 if (d[0] >= 0.0) == (d[2] >= 0.0) else 2; var b := (one + 1) % 3; var c := (one + 2) % 3
			var e := _between(a, t[one], t[b], d[one] / (d[one] - d[b])); var f := _between(a, t[one], t[c], d[one] / (d[one] - d[c]))
			var lone := up if d[one] >= 0.0 else down; var pair := down if d[one] >= 0.0 else up
			lone.append_array([t[one], e, f]); pair.append_array([e, t[b], t[c], e, t[c], f])
			var line: Array[Vector3] = [a[Mesh.ARRAY_VERTEX][e], a[Mesh.ARRAY_VERTEX][f], a[Mesh.ARRAY_NORMAL][e]]; over.cuts.append_array(line); under.cuts.append_array(line)
		over.at.append(up); under.at.append(down); some[0] += up.size(); some[1] += down.size()
	if some[0] == 0 or some[1] == 0: return []
	_measure(from, over); _measure(from, under); return [over, under]


static func _between(a: Array, i: int, j: int, f: float) -> int:
	for k in KEPT: if a[k] != null: a[k].append(a[k][i].lerp(a[k][j], f))
	if a[Mesh.ARRAY_TANGENT] != null: for q in 4: a[Mesh.ARRAY_TANGENT].append(a[Mesh.ARRAY_TANGENT][i * 4 + q])
	return (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() - 1


static func _made(from: Array, p: Dictionary) -> Dictionary:
	var skins := []; var back := PackedVector3Array(); var back_n := PackedVector3Array()
	for k in from.size():
		var at: PackedInt32Array = p.at[k]; if at.is_empty(): continue
		var a: Array = from[k]; var out := []; out.resize(Mesh.ARRAY_MAX); var new := {}; var index := PackedInt32Array(); var olds := PackedInt32Array()
		for i in at:
			if not new.has(i): new[i] = olds.size(); olds.append(i)
			index.append(new[i])
		for q in KEPT:
			if a[q] == null: continue
			var all: Variant = a[q].slice(0, olds.size())
			for i in olds.size(): all[i] = a[q][olds[i]]
			out[q] = all
		if a[Mesh.ARRAY_TANGENT] != null:
			var t := PackedFloat32Array()
			for i in olds: t.append_array((a[Mesh.ARRAY_TANGENT] as PackedFloat32Array).slice(i * 4, i * 4 + 4))
			out[Mesh.ARRAY_TANGENT] = t
		out[Mesh.ARRAY_INDEX] = index; skins.append([k, out])
		for i in range(0, at.size(), 3): for j: int in [at[i], at[i + 2], at[i + 1]]: var n: Vector3 = a[Mesh.ARRAY_NORMAL][j]; back.append(a[Mesh.ARRAY_VERTEX][j] - n * 0.0015); back_n.append(-n)
	if not back.is_empty(): var dark := []; dark.resize(Mesh.ARRAY_MAX); dark[Mesh.ARRAY_VERTEX] = back; dark[Mesh.ARRAY_NORMAL] = back_n; skins.append([-1, dark])
	var c: PackedVector3Array = p.cuts; var rim := PackedVector3Array(); var rim_n := PackedVector3Array()
	for i in range(0, c.size(), 3):
		var a := c[i]; var b := c[i + 1]; var inward := -c[i + 2] * THICK; var n := (b - a).cross(inward).normalized(); if n == Vector3.ZERO: continue
		for v: Vector3 in [a, b, b + inward, a, b + inward, a + inward]: rim.append(v); rim_n.append(n)
	if not rim.is_empty(): var hot := []; hot.resize(Mesh.ARRAY_MAX); hot[Mesh.ARRAY_VERTEX] = rim; hot[Mesh.ARRAY_NORMAL] = rim_n; skins.append([-2, hot])
	return {"skins": skins, "middle": (p.room as AABB).get_center(), "size": (p.room as AABB).size, "hull": _hull(from, p)}


## The outermost of its corners each way, about its middle: its solid, as near as it need be.
static func _hull(from: Array, p: Dictionary) -> PackedVector3Array:
	var ways: Array[Vector3] = []
	for x in range(-2, 3): for y in range(-2, 3): for z in range(-2, 3): if maxi(maxi(absi(x), absi(y)), absi(z)) == 2: ways.append(Vector3(x, y, z).normalized())
	var far: Array[float] = []; far.resize(ways.size()); far.fill(-INF); var out := PackedVector3Array(); out.resize(ways.size()); var middle := (p.room as AABB).get_center()
	for k in from.size():
		var v: PackedVector3Array = from[k][Mesh.ARRAY_VERTEX]; var seen := {}
		for i: int in p.at[k]:
			if seen.has(i): continue
			seen[i] = true; var q := v[i] - middle
			for w in ways.size(): var d := q.dot(ways[w]); if d > far[w]: far[w] = d; out[w] = q
	return out
