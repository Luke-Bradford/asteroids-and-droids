class_name MillRope
extends Node3D
## One cable: a string of points that hang, drag, pile up and catch on things, drawn as a thin
## tube. An end is held at a place, or left to fall where it likes.

const THICK := 0.0125
const LINK := 0.32
const SIDES := 6
## A link stretched this many times its length comes free of what it is caught on.
const SLIP := 1.3
const HUES: Array[Color] = [Color(0.25, 0.85, 1.0), Color(1.0, 0.62, 0.12), Color(1.0, 0.16, 0.08)]

var length := 15.0
## Where each end is held, or null while it is loose. A Transform3D: the nose points to its -z.
var held: Array = [null, null]
var plugs: Array[Node3D] = []
var at := PackedVector3Array()
var was := PackedVector3Array()
## The colour of the leads that have one of their own.
var tint := Color(0, 0, 0)
var skin := ShaderMaterial.new()
var _mesh := ArrayMesh.new()
var _still := 0.0
var _run := 0.0
var _live := 0.0
var _amount := 0.0


func setup(long: float, a: Vector3, b: Vector3, colour := Color(0, 0, 0)) -> void:
	length = long; tint = colour; skin.shader = load("res://kit/cable.gdshader"); var n := maxi(4, int(long / LINK) + 1)
	var m := MeshInstance3D.new(); m.mesh = _mesh; m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.extra_cull_margin = 2.0; add_child(m)
	# Laid in slow bends, so the slack has somewhere to be.
	var way := b - a; var side := way.cross(Vector3.UP).normalized() if way.length() > 0.1 else Vector3.RIGHT; var spare := maxf(0.0, long - way.length())
	for k in n:
		var t := k / float(n - 1); var p := a.lerp(b, t) + side * sin(t * TAU * maxf(1.0, spare / 3.0)) * minf(spare * 0.16, 0.9) * sin(t * PI) + Vector3(0, 0.05 * sin(t * PI), 0)
		at.append(p); was.append(p)
	for e in 2:
		var p := Node3D.new(); add_child(p); plugs.append(p)


func wake() -> void: _still = 0.0
func asleep() -> bool: return _still > 0.8


## How far the cable is stretched past its length. Above 1 it is pulling back.
func strain() -> float:
	var sum := 0.0
	for k in at.size() - 1: sum += at[k].distance_to(at[k + 1])
	return sum / length


## The way an end is being pulled, from that end.
func pull(end: int) -> Vector3: return (at[3] - at[0]).normalized() if end == 0 else (at[at.size() - 4] - at[at.size() - 1]).normalized()


func hold(end: int, where: Variant) -> void:
	if where != null and held[end] != null and (where as Transform3D).origin.distance_squared_to((held[end] as Transform3D).origin) < 0.000004: held[end] = where; return
	if where == null and held[end] == null: return
	held[end] = where; wake()


func step(dt: float, space: PhysicsDirectSpaceState3D) -> void:
	if asleep(): return
	var n := at.size(); var rest := length / (n - 1); var fall := Vector3(0, -9.8 * dt * dt, 0); var from := at.duplicate(); var moved := 0.0
	for k in n:
		var v := (at[k] - was[k]) * 0.985; was[k] = at[k]; at[k] += v.limit_length(0.35) + fall
	for pass_no in 14:
		for e in 2:
			if held[e] != null: at[(n - 1) * e] = (held[e] as Transform3D).origin
		for j in n - 1:
			var k := j if pass_no % 2 == 0 else n - 2 - j; var d := at[k + 1] - at[k]; var far := d.length()
			if far < 0.0001: continue
			var fix := d * (0.5 * (far - rest) / far); at[k] += fix; at[k + 1] -= fix
		# A little stiffness: it will not fold flat on itself.
		if pass_no % 4 == 0:
			for k in range(1, n - 1): var mid := (at[k - 1] + at[k + 1]) * 0.5; at[k] = at[k].lerp(mid, 0.035)
	for e in 2:
		if held[e] != null: at[(n - 1) * e] = (held[e] as Transform3D).origin
	var ask := PhysicsRayQueryParameters3D.new(); ask.collision_mask = 1
	for k in n:
		if (k == 0 and held[0] != null) or (k == n - 1 and held[1] != null): continue
		var go := at[k] - from[k]
		if go.length_squared() > 0.0000001:
			ask.from = from[k]; ask.to = at[k] + go.normalized() * THICK * 1.5; var met := space.intersect_ray(ask)
			if not met.is_empty():
				# Caught on something and pulled hard: let it slip past, as a person would flick it free.
				var tight := _pulled(from, k - 1) or _pulled(from, k)
				if tight and met.normal.y < 0.7: continue
				var up: Vector3 = met.normal; var on: Vector3 = met.position + up * THICK * 1.6; var slide := at[k] - on; slide -= up * slide.dot(up)
				at[k] = on + slide * (0.9 if tight else 0.35); was[k] = at[k].lerp(from[k], 0.25)
		moved = maxf(moved, at[k].distance_squared_to(from[k]))
	_still = _still + dt if moved < 0.0000025 else 0.0
	_draw()


## Is the link after this point stretched far past its length?
func _pulled(line: PackedVector3Array, k: int) -> bool: return k >= 0 and k < line.size() - 1 and line[k].distance_to(line[k + 1]) > length / (at.size() - 1) * SLIP


func _draw() -> void:
	var n := at.size(); var line := PackedVector3Array()
	for k in n - 1:
		var a := at[maxi(k - 1, 0)]; var d := at[mini(k + 2, n - 1)]
		for t: float in [0.0, 0.33, 0.67]: line.append(at[k].cubic_interpolate(at[k + 1], a, d, t))
	line.append(at[n - 1])
	var v := PackedVector3Array(); var nm := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array(); var side := Vector3.ZERO; var far := 0.0; var m := line.size()
	for k in m:
		var way := (line[mini(k + 1, m - 1)] - line[maxi(k - 1, 0)]).normalized()
		if way.length_squared() < 0.5: way = Vector3.RIGHT
		if side == Vector3.ZERO: side = way.cross(Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT)
		side -= way * side.dot(way); side = side.normalized() if side.length_squared() > 0.0001 else way.cross(Vector3(0.3, 0.9, 0.2)).normalized(); var up := way.cross(side)
		if k > 0: far += line[k].distance_to(line[k - 1])
		for s in SIDES + 1:
			var a := s * TAU / SIDES; var out := side * cos(a) + up * sin(a); v.append(line[k] + out * THICK); nm.append(out); uv.append(Vector2(s / float(SIDES), far))
		if k > 0:
			for s in SIDES: var b := (k - 1) * (SIDES + 1) + s; var c := b + SIDES + 1; ix.append_array([b, c, b + 1, b + 1, c, c + 1])
	var made := []; made.resize(Mesh.ARRAY_MAX); made[Mesh.ARRAY_VERTEX] = v; made[Mesh.ARRAY_NORMAL] = nm; made[Mesh.ARRAY_TEX_UV] = uv; made[Mesh.ARRAY_INDEX] = ix
	_mesh.clear_surfaces(); _mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made)
	for e in 2:
		if held[e] != null: plugs[e].transform = Transform3D((held[e] as Transform3D).basis, (held[e] as Transform3D).origin); continue
		var tip := at[(n - 1) * e]; var way := (tip - at[1 if e == 0 else n - 2]).normalized()
		if way.length_squared() > 0.5: plugs[e].transform = Transform3D(Basis.looking_at(way, Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT), tip + Vector3(0, 0.02, 0))


## Show what it carries: kW from the first end to the second, and how hard the source works.
func show_flow(live: bool, kw: float, strain_on: float, dt: float) -> void:
	_live = move_toward(_live, 1.0 if live else 0.0, dt * 4.0); var much := clampf(absf(kw) / 12.0, 0.0, 1.0); _amount = lerpf(_amount, sqrt(much), minf(1.0, dt * 4.0)); _run += signf(kw) * (0.5 + 3.0 * much) * dt if absf(kw) > 0.01 else 0.0; _run = fposmod(_run, 0.55 * 64.0)
	var hue := HUES[0].lerp(HUES[1], smoothstep(0.72, 0.92, strain_on)).lerp(HUES[2], smoothstep(0.98, 1.05, strain_on)) if tint.a == 0.0 or tint == Color(0, 0, 0) else tint
	skin.set_shader_parameter("live", _live); skin.set_shader_parameter("amount", _amount); skin.set_shader_parameter("run", _run); skin.set_shader_parameter("hue", hue)
