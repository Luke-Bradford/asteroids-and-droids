class_name MillPeople
extends Node3D
## People, wrapped in what they slept under. Nobody's face is ever shown: a hood, and the dark in it, turned away from a droid's lamp.
## Somebody is told where to be and how, and goes there by themselves.

const TALL := 1.66
const PACE := 0.75
const TURNS := 2.2
## How near a droid may come before they look away from its lamp, and how far they turn.
const MINDS := 3.2
const AWAY := 0.85
const WOOLS: Array[Color] = [Color(0.44, 0.41, 0.35), Color(0.30, 0.36, 0.41), Color(0.35, 0.37, 0.27), Color(0.52, 0.46, 0.36), Color(0.44, 0.30, 0.23)]
## Under it they have on what they went to sleep in, and thick socks.
const WEARS: Array[Color] = [Color(0.20, 0.21, 0.23), Color(0.30, 0.27, 0.23), Color(0.17, 0.20, 0.25)]
const SOCKS := Color(0.46, 0.43, 0.37)

static var _shapes := {}
static var _cloths: Array[ShaderMaterial] = []
static var _dark: StandardMaterial3D
static var _plains := {}

var n := 0
var sits := false
var _to: Array[Vector3] = []
var _yaw := 0.0
var _body := MeshInstance3D.new()
var _low := 0.0
var _steps := 0.0
var _age := 0.0
var _solid: StaticBody3D


## Rings one above another, joined: each is its middle, how wide and how deep it is, and how far its folds go in and out.
static func _loft(st: SurfaceTool, rings: Array, folds: int, seed: float) -> void:
	const ROUND := 28
	for r: Array in rings:
		for k in ROUND + 1:
			var a := TAU * k / ROUND; var deep: float = r[3] * (sin(a * folds + seed) * 0.6 + sin(a * (folds * 2 - 3) + seed * 2.3) * 0.4); var wide: float = r[1] + deep; var thick: float = r[2] + deep
			st.set_uv(Vector2(float(k) / ROUND, (r[0] as Vector3).y)); st.add_vertex((r[0] as Vector3) + Vector3(sin(a) * wide, 0, -cos(a) * thick))
	for i in rings.size() - 1: for k in ROUND:
		var p := i * (ROUND + 1) + k; var q := p + ROUND + 1
		for v: int in [p, q, p + 1, p + 1, q, q + 1]: st.add_index(v)


## The cloth of somebody standing or sitting, whose front is -z, and the dark inside the hood.
static func shape(seated: bool, kind: int) -> ArrayMesh:
	var key := [seated, kind]; if _shapes.has(key): return _shapes[key]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var s := kind * 1.7
	if seated:
		# Over the knees and down, and then all that is above the lap.
		_loft(st, [[Vector3(0, 0.27, -0.46), 0.26, 0.13, 0.024], [Vector3(0, 0.36, -0.455), 0.25, 0.14, 0.016], [Vector3(0, 0.47, -0.43), 0.24, 0.15, 0.008], [Vector3(0, 0.57, -0.36), 0.22, 0.16, 0.003], [Vector3(0, 0.60, -0.28), 0.10, 0.08, 0.0]], 7, s); var m := ArrayMesh.new()
		st.generate_normals(); st.commit(m); var up := SurfaceTool.new(); up.begin(Mesh.PRIMITIVE_TRIANGLES); up.set_smooth_group(0)
		_loft(up, [[Vector3(0, 0.36, -0.12), 0.27, 0.34, 0.012], [Vector3(0, 0.52, -0.10), 0.27, 0.34, 0.012], [Vector3(0, 0.66, -0.02), 0.25, 0.22, 0.012], [Vector3(0, 0.88, 0.00), 0.23, 0.17, 0.010], [Vector3(0, 1.04, -0.02), 0.24, 0.15, 0.007], [Vector3(0, 1.13, -0.05), 0.18, 0.13, 0.004], [Vector3(0, 1.19, -0.08), 0.115, 0.125, 0.003], [Vector3(0, 1.29, -0.12), 0.118, 0.142, 0.003], [Vector3(0, 1.38, -0.11), 0.095, 0.118, 0.002], [Vector3(0, 1.43, -0.09), 0.045, 0.055, 0.0], [Vector3(0, 1.44, -0.09), 0.002, 0.002, 0.0]], 6, s)
		up.generate_normals(); up.commit(m); _hood(m, Vector3(0, 1.275, -0.175)); _legs(m, -0.44, 0.40); _shapes[key] = m; return m
	_loft(st, [[Vector3(0, 0.44, 0), 0.285, 0.235, 0.040], [Vector3(0, 0.52, 0), 0.268, 0.215, 0.032], [Vector3(0, 0.70, 0), 0.25, 0.195, 0.020], [Vector3(0, 1.00, 0.0), 0.245, 0.175, 0.014], [Vector3(0, 1.24, 0.01), 0.25, 0.155, 0.009], [Vector3(0, 1.36, 0.0), 0.20, 0.135, 0.005], [Vector3(0, 1.42, -0.02), 0.122, 0.128, 0.003], [Vector3(0, 1.52, -0.05), 0.120, 0.145, 0.003], [Vector3(0, 1.61, -0.04), 0.097, 0.120, 0.002], [Vector3(0, TALL, -0.02), 0.046, 0.056, 0.0], [Vector3(0, TALL + 0.008, -0.02), 0.002, 0.002, 0.0]], 6, s)
	st.generate_normals(); var out := st.commit(); _hood(out, Vector3(0, 1.505, -0.105)); _legs(out, 0.0, 0.62); _shapes[key] = out; return out


static func _hood(m: ArrayMesh, at: Vector3) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); _loft(st, [[at + Vector3(0, -0.085, 0.01), 0.002, 0.002, 0.0], [at + Vector3(0, -0.07, 0), 0.050, 0.088, 0.0], [at, 0.072, 0.100, 0.0], [at + Vector3(0, 0.065, 0.004), 0.055, 0.088, 0.0], [at + Vector3(0, 0.085, 0.02), 0.002, 0.002, 0.0]], 1, 0.0); st.generate_normals(); st.commit(m)


## Two legs and two feet, from the floor up into the blanket.
static func _legs(m: ArrayMesh, z: float, up: float) -> void:
	for what in 2:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var from := 0
		for s: float in [-0.095, 0.095]:
			var one := SurfaceTool.new(); one.begin(Mesh.PRIMITIVE_TRIANGLES); one.set_smooth_group(0)
			if what == 0: _loft(one, [[Vector3(s, 0.085, z + 0.02), 0.062, 0.066, 0.004], [Vector3(s, 0.20, z + 0.02), 0.064, 0.070, 0.004], [Vector3(s, up * 0.7, z + 0.01), 0.072, 0.080, 0.003], [Vector3(s, up, z), 0.082, 0.090, 0.0]], 5, s * 20.0)
			else: _loft(one, [[Vector3(s * 1.1, 0.002, z - 0.05), 0.030, 0.090, 0.0], [Vector3(s * 1.1, 0.012, z - 0.05), 0.050, 0.128, 0.0], [Vector3(s * 1.08, 0.045, z - 0.045), 0.050, 0.120, 0.0], [Vector3(s * 1.03, 0.085, z - 0.005), 0.044, 0.070, 0.0], [Vector3(s, 0.13, z + 0.02), 0.048, 0.052, 0.0]], 1, 0.0)
			one.generate_normals(); st.append_from(one.commit(), 0, Transform3D.IDENTITY)
		st.commit(m)


## Somebody asleep, from the foot at nought to the head at +z: what a cover shows of them. `there`: is there anybody under it?
static func cover(there: bool, kind: int) -> ArrayMesh:
	var key := ["cover", there, kind]; if _shapes.has(key): return _shapes[key]
	const LONG := 1.86
	const WIDE := 0.80
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var nx := 25; var nz := 60
	for i in nz: for j in nx:
		var u := float(i) / (nz - 1); var v := float(j) / (nx - 1) * 2.0 - 1.0; var y := 0.0
		if there:
			# Feet, shins, knees, hips, chest and shoulders; and the pillow's end left to the dark.
			var h := 0.17 * exp(-pow((u - 0.05) / 0.045, 2.0)) + 0.11 * smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.92, 1.0, u)) + 0.045 * exp(-pow((u - 0.30 - 0.02 * (kind % 3)) / 0.06, 2.0)) + 0.055 * exp(-pow((u - 0.52) / 0.09, 2.0)) + 0.075 * exp(-pow((u - 0.74) / 0.11, 2.0)); var w := 0.36 + 0.12 * smoothstep(0.35, 0.72, u); y = h * exp(-pow(absf(v + 0.10 * sin(u * 5.0 + kind)) / w, 2.6))
			y += 0.006 * sin(v * 17.0 + u * 9.0 + kind) * (1.0 - absf(v)) * smoothstep(0.0, 0.05, y)
		var drop := smoothstep(0.86, 1.0, absf(v)) * 0.10
		st.set_uv(Vector2(v, u)); st.add_vertex(Vector3(v * WIDE * 0.5, y + 0.02 - drop, u * LONG))
	for i in nz - 1: for j in nx - 1:
		var p := i * nx + j; for v: int in [p, p + 1, p + nx, p + 1, p + nx + 1, p + nx]: st.add_index(v)
	st.generate_normals(); var out := st.commit(); _shapes[key] = out; return out


static func cloth(k: int) -> ShaderMaterial:
	if _cloths.is_empty(): for c in WOOLS: var m: ShaderMaterial = Hall.paint("cloth", true).duplicate(); m.set_shader_parameter("paint", c); m.set_shader_parameter("filth", 0.0); _cloths.append(m)
	return _cloths[k % _cloths.size()]
static func plain(c: Color) -> ShaderMaterial:
	if not _plains.has(c): var m: ShaderMaterial = Hall.paint("cloth", true).duplicate(); m.set_shader_parameter("paint", c); m.set_shader_parameter("filth", 0.0); _plains[c] = m
	return _plains[c]
static func dark() -> StandardMaterial3D:
	if _dark == null: _dark = StandardMaterial3D.new(); _dark.albedo_color = Color(0.006, 0.005, 0.005); _dark.roughness = 1.0; _dark.metallic_specular = 0.0
	return _dark


func _init(k: int) -> void: n = k; add_child(_body); _body.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _age = k * 1.37


func _ready() -> void: _solid = MillSolid.box(self, Vector3(0.42, 1.5, 0.42), Vector3(0, 0.75, 0)); _wear()


func _wear() -> void:
	_body.mesh = shape(sits, n % 4); var last := _body.mesh.get_surface_count() - 1; for k in last + 1: _body.set_surface_override_material(k, plain(SOCKS) if k == last else plain(WEARS[n % WEARS.size()]) if k == last - 1 else dark() if k == last - 2 else cloth(n * 3 + n / 5))


## There already, without having been seen to go.
func is_at(at: Vector3, yaw: float, seated: bool) -> void:
	position = at; _yaw = yaw; rotation.y = yaw; _to.clear(); if sits != seated or _body.mesh == null: sits = seated; _wear()
## Get up and go, by these places, and there face so.
func goes(way: Array[Vector3], yaw: float, seated := false) -> void: _to = way.duplicate(); _yaw = yaw; set_meta("then", seated); if sits: sits = false; _low = 0.32; _wear()
func going() -> bool: return not _to.is_empty()


## `lamps` are where droids stand, whose light they turn from.
func step(dt: float, lamps: Array) -> void:
	_age += dt; _low = move_toward(_low, 0.0, dt * 0.4); var want := _yaw; var goes := 0.0
	if not _to.is_empty():
		var by := (_to[0] - position) * Vector3(1, 0, 1); if by.length() < 0.08: position = _to.pop_front()
		if _to.is_empty() and get_meta("then", false): sits = true; _wear()
		if by.length() >= 0.08:
			want = atan2(-by.x, -by.z); var near: bool = lamps.any(func(p: Vector3) -> bool: return ((p - position) * Vector3(1, 0, 1)).length() < 0.9 and ((p - position) * Vector3(1, 0, 1)).dot(by) > 0.0)
			if not near and absf(angle_difference(rotation.y, want)) < 0.9: goes = PACE; position += by.normalized() * minf(by.length(), PACE * dt); position.y = move_toward(position.y, _to[0].y, dt)
	else:
		for p: Vector3 in lamps:
			var by := (p - position) * Vector3(1, 0, 1); var d := by.length(); if d > MINDS or d < 0.05: continue
			# Never toward it. Whoever has their back to it already leaves it at that.
			var from := angle_difference(atan2(-by.x, -by.z), _yaw); want = _yaw + clampf(PI * 0.62 - absf(from), 0.0, AWAY) * (1.0 if from >= 0.0 else -1.0)
	rotation.y = rotate_toward(rotation.y, want, dt * TURNS * (0.45 if _to.is_empty() else 1.0)); _steps += goes * dt / 0.62 * PI
	# They walk as people do who have lain for a hundred years; and they breathe.
	_body.position.y = -_low * float(not sits) + absf(sin(_steps)) * 0.018 * float(goes > 0.0); _body.rotation.z = sin(_steps) * 0.030 * float(goes > 0.0); _body.rotation.x = (-0.04 if goes > 0.0 else 0.0) + sin(_age * 0.9) * 0.006; _body.scale.y = 1.0 + sin(_age * 1.3) * 0.003
