class_name SteelMesh
extends RefCounted
## Steel to look at, made to whatever length is left of it. Ribs, collars and dents belong to a
## place along the length as it was first made, so they stay where they were when it is cut.
## Vertex colours say what the paint needs to know: red how open, green how much of an edge, blue which part.

const PAINT := {"girder": "accent", "beam": "motor", "tube": "steel", "pipe": "pipe", "chain": "iron", "lead": "cable", "stave": "liner", "plank": "accent", "gore": "accent", "shoe": "steel", "slug": "steel", "mast": "line", "flask": "line", "chuck": "motor", "bit": "iron", "pivot": "steel", "rail": "steel"}
## What was poured aboard: bare, and too new to have rusted.
const OURS := "ours"
## Metres between one ring of points and the next: enough for a bend to show.
const STEP := 0.22
const LINK := 0.082

static var _link: ArrayMesh
static var _round := {}


class Faces:
	var at := PackedVector3Array()
	var out := PackedVector3Array()
	var says := PackedColorArray()

	func corner(p: Vector3, n: Vector3, open: float, rim: float, own: float) -> void: at.append(p); out.append(n); says.append(Color(open, rim, own))

	## Every triangle turned to face the way its normals point, ready to be a surface.
	func arrays() -> Array:
		for k in range(0, at.size(), 3):
			if (at[k + 2] - at[k]).cross(at[k + 1] - at[k]).dot(out[k] + out[k + 1] + out[k + 2]) < 0.0: var p := at[k]; at[k] = at[k + 1]; at[k + 1] = p; var n := out[k]; out[k] = out[k + 1]; out[k + 1] = n; var c := says[k]; says[k] = says[k + 1]; says[k + 1] = c
		var a: Array = []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = at; a[Mesh.ARRAY_NORMAL] = out; a[Mesh.ARRAY_COLOR] = says; return a


## All of a steel but its chains, which are links. One surface for each paint.
static func build(s: Dictionary) -> ArrayMesh:
	var skins := {}
	for k: int in (s.parts as Array).size():
		var p: Dictionary = s.parts[k]
		if p.p == "chain": continue
		var name: String = OURS if p.get("ours", false) else PAINT[p.p]; if not skins.has(name): skins[name] = Faces.new()
		if not skins.has("steel"): skins.steel = Faces.new()
		if not skins.has("cloth"): skins.cloth = Faces.new()
		_length(p, skins[name], skins.steel, skins.cloth)
	var mesh := ArrayMesh.new()
	for name: String in skins:
		var skin: Faces = skins[name]; if skin.at.is_empty(): continue
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin.arrays())
		var m := StandardMaterial3D.new(); m.resource_name = name; mesh.surface_set_material(mesh.get_surface_count() - 1, m)
	return mesh


## Its paint, hardly chipped: rust gets in at the edges and the cut ends, and does not break out in the middle of a face.
const CHIPPED := -0.3
static var _skins := {}
static func skin(name: String, filth: float, aired := true) -> ShaderMaterial:
	if name == OURS: return Hall.paint("steel", true, 0.08, false)
	var key := [name, filth, aired]
	if not _skins.has(key): var m := Hall.paint(name, true, filth, aired).duplicate() as ShaderMaterial; m.set_shader_parameter("chips", CHIPPED); _skins[key] = m
	return _skins[key]


# --- outlines ------------------------------------------------------------------------------------------

## An outline is [place, normal, how open, how much of an edge] in pairs, a pair for each side of it, going round.
static func _outline(points: PackedVector2Array, soft := 0.031) -> Array:
	var n := points.size(); var ways: Array[Vector2] = []; var flat: Array[bool] = []; var out: Array = []
	for k in n: var d := points[(k + 1) % n] - points[k]; ways.append(Vector2(d.y, -d.x).normalized()); flat.append(d.length() > soft)
	for k in n:
		var a := ways[k]; var b := ways[k]; var before := ways[posmod(k - 1, n)]; var after := ways[(k + 1) % n]
		# A short side is a rounding between its neighbours, and takes its normals from them.
		if not flat[k]: a = before if flat[posmod(k - 1, n)] else (before + a).normalized(); b = after if flat[(k + 1) % n] else (after + b).normalized()
		var bulge := before.angle_to(after); var rim := 0.0 if flat[k] else clampf(bulge, 0.0, 1.0); var open := 1.0 if bulge > -0.1 else 0.35
		for e in 2:
			var near: int = posmod(k - 1, n) if e == 0 else (k + 1) % n; var inner := ways[posmod(near - 1, n)].angle_to(ways[(near + 1) % n]) < -0.1 and not flat[near]
			out.append([points[(k + e) % n], a if e == 0 else b, 0.45 if flat[k] and inner else open, rim])
	return out


## The outline of an I, `h` and `w` its half height and half width.
static func _eye(h: float, w: float) -> Array:
	if not _round.has("eye"):
		var q := PackedVector2Array(); var b := 0.011; var f := 0.036; var web := 0.014; var r := 0.022
		var quarter: Array[Vector2] = [Vector2(web, h - f - r), Vector2(web + r, h - f), Vector2(w - b, h - f), Vector2(w, h - f + b), Vector2(w, h - b), Vector2(w - b, h)]
		for p in quarter: q.append(p)
		quarter.reverse()
		for p in quarter: q.append(Vector2(-p.x, p.y))
		quarter.reverse()
		for p in quarter: q.append(-p)
		quarter.reverse()
		for p in quarter: q.append(Vector2(p.x, -p.y))
		if _area(q) < 0.0: q.reverse()
		_round.eye = [_outline(q, 0.033), q]
	return _round.eye


## A box with its corners off, and a shallow channel down two of its sides.
static func _channel(h: float, w: float, deep: float, name: String) -> Array:
	if not _round.has(name):
		var q := PackedVector2Array(); var b := 0.016; var half := h * 0.52
		var side: Array[Vector2] = [Vector2(w - b, -h), Vector2(w, -h + b)]
		if deep > 0.0: side.append_array([Vector2(w, -half), Vector2(w - deep, -half + deep), Vector2(w - deep, half - deep), Vector2(w, half)])
		side.append_array([Vector2(w, h - b), Vector2(w - b, h)])
		for p in side: q.append(p)
		for p in side: q.append(-p)
		if _area(q) < 0.0: q.reverse()
		_round[name] = [_outline(q, 0.026), q]
	return _round[name]


static func _circle(r: float, sides: int) -> Array:
	var name := "%.4f/%d" % [r, sides]
	if not _round.has(name):
		var q := PackedVector2Array(); var line: Array = []
		for k in sides: q.append(Vector2.from_angle(TAU * k / sides) * r)
		for k in sides: for e in 2: var v := Vector2.from_angle(TAU * (k + e) / sides); line.append([v * r, v, 1.0, 0.0])
		_round[name] = [line, q]
	return _round[name]


## A stave of a boat's round side: a slice of the shell, its outside turned to +y, with a lip along each edge where it is sealed to the next.
static func _arc(thick: float) -> Array:
	if not _round.has("arc"):
		var out := MillPick.ROUND + thick * 0.5; var into := out - 0.075; var wide := deg_to_rad(22.6); var lip := deg_to_rad(1.9); var n := 10; var q := PackedVector2Array(); var line: Array = []; var ways: Array[Vector2] = []
		var ring := func(r: float, from: float, to: float, side: float) -> void: for k in n + 1: var v := Vector2.from_angle(PI / 2 - lerpf(from, to, float(k) / n)); q.append(v * r - Vector2(0, MillPick.ROUND)); ways.append(v * side)
		ring.call(out, -wide + lip, wide - lip, 1.0)
		for a: float in [wide - lip * 0.6, wide]: var v := Vector2.from_angle(PI / 2 - a); q.append(v * (out + 0.016) - Vector2(0, MillPick.ROUND)); ways.append((v + Vector2(v.y, -v.x) * (1.0 if a == wide else -0.6)).normalized())
		ring.call(into, wide, -wide, -1.0)
		for a: float in [-wide, -wide + lip * 0.6]: var v := Vector2.from_angle(PI / 2 - a); q.append(v * (out + 0.016) - Vector2(0, MillPick.ROUND)); ways.append((v + Vector2(-v.y, v.x) * (1.0 if a == -wide else -0.6)).normalized())
		for k in q.size():
			var e := (k + 1) % q.size(); var d := (q[e] - q[k]).normalized(); var face := Vector2(d.y, -d.x); if face.dot(ways[k] + ways[e]) < 0.0: face = -face
			var edge := q[k].distance_to(q[e]) < 0.05
			for j: int in [k, e]: line.append([q[j], face if absf(face.dot(ways[j])) < 0.93 else ways[j], 0.9 if edge or ways[j].y > 0.0 else 0.5, 0.7 if edge else 0.0])
		_round.arc = [line, q]
	return _round.arc


## The outline a shape is drawn from, h and w its half height and half width.
static func _around(shape: String, h: float, w: float) -> Array:
	match shape:
		"girder": return _eye(h, w)
		"beam": return _channel(h, w, 0.022, "beam")
		"plank", "gore": return _channel(h, w, 0.0, "plank")
		"shoe", "flask", "chuck", "slug": return _circle(h, 32)
		"bit", "pivot": return _circle(h, 18)
		"stave": return _arc(h * 2.0)
		"tube": return _circle(h, 14)
		"pipe": return _circle(h, 20)
	return _circle(h, 9)


static func _area(q: PackedVector2Array) -> float:
	var a := 0.0
	for k in q.size(): a += q[k].cross(q[(k + 1) % q.size()])
	return a


# --- lengths --------------------------------------------------------------------------------------------

## How far out of true it is at a place along its first length. It came down, and it shows.
static func _bend(shape: String, run: float) -> Vector3:
	match shape:
		"girder": return Vector3(0, sin(run * 0.71 + 0.4) * 0.030 + sin(run * 2.3) * 0.006, sin(run * 0.93 + 1.7) * 0.022)
		"beam": return Vector3(0, sin(run * 1.1 + 2.0) * 0.016, sin(run * 0.8) * 0.018)
		"tube": return Vector3(0, sin(run * 1.7) * 0.010, sin(run * 1.2 + 1.0) * 0.012)
		"pipe": return Vector3(0, sin(run * 0.6 + 1.0) * 0.024, sin(run * 0.9) * 0.018)
		"lead": return Vector3(0, sin(run * 2.2) * 0.012, sin(run * 1.6 + 0.8) * 0.014)
	return Vector3.ZERO


## Where the edge of a flange has been knocked in.
static func _dent(shape: String, run: float, v: Vector2, w: float) -> Vector2:
	if shape != "girder" or absf(v.x) < w * 0.6: return v
	var hit := maxf(0.0, sin(run * 1.9 + signf(v.y) * 2.1 + signf(v.x)) - 0.72) * 3.0; return v + Vector2(-signf(v.x) * 0.010, -signf(v.y) * 0.030) * hit * (absf(v.x) / w)


static func _length(p: Dictionary, skin: Faces, bare: Faces, soft: Faces) -> void:
	var shape: String = p.p; var h: float = MillSteel.SHAPES[shape][1] * 0.5; var w: float = MillSteel.SHAPES[shape][2] * 0.5; var from: float = p.run - p.l * 0.5; var to: float = p.run + p.l * 0.5; var own := fposmod(p.run * 0.37 + p.l, 1.0) * 0.9
	var put := func(run: float, v: Vector2) -> Vector3:
		# The outer planks of a boat's ends are cut to the round of it.
		if shape == "gore": var far := sqrt(maxf(0.01, 1.065 - pow(MillPick.GORE + v.x, 2.0))); run = clampf(run, -far, far)
		return p.at + p.turn * (Vector3(run - p.run, v.y, v.x) + _bend(shape, run))
	var along: PackedFloat32Array = [from]; var next := ceilf(from / STEP + 0.02) * STEP
	while next < to - 0.02: along.append(next); next += STEP
	along.append(to); var made := _around(shape, h, w)
	var line: Array = made[0]
	for k in along.size() - 1:
		for j in range(0, line.size(), 2):
			var a: Array = line[j]; var b: Array = line[j + 1]; var x0 := along[k]; var x1 := along[k + 1]
			var na: Vector3 = p.turn * Vector3(0, a[1].y, a[1].x); var nb: Vector3 = p.turn * Vector3(0, b[1].y, b[1].x)
			var q: Array[Vector3] = [put.call(x0, _dent(shape, x0, a[0], w)), put.call(x1, _dent(shape, x1, a[0], w)), put.call(x1, _dent(shape, x1, b[0], w)), put.call(x0, _dent(shape, x0, b[0], w))]
			for c: int in [0, 1, 2, 0, 2, 3]: var e: Array = a if c < 2 else b; skin.corner(q[c], na if c < 2 else nb, e[2], e[3], own)
	# The ends are bare: the cut face, or a pipe's bore.
	for e in 2:
		var x: float = [from, to][e]; var way: Vector3 = p.turn * Vector3([-1.0, 1.0][e], 0, 0)
		if shape in ["pipe", "tube", "flask"]: _bore(put, x, [1.0, -1.0][e], h, h * {"pipe": 0.80, "tube": 0.70, "flask": 0.94}[shape], way, bare, own)
		else:
			var tris := Geometry2D.triangulate_polygon(made[1])
			for t in tris: var v := _dent(shape, x, made[1][t], w); (bare if shape != "lead" else skin).corner(put.call(x, v), way, 1.0, 0.75, own)
	_fittings(p, from, to, put, skin, bare, soft, own)


static func _bore(put: Callable, x: float, inward: float, r: float, hole: float, way: Vector3, bare: Faces, own: float) -> void:
	var sides := 16
	for k in sides:
		var a := Vector2.from_angle(TAU * k / sides); var b := Vector2.from_angle(TAU * (k + 1) / sides)
		var ring: Array[Vector3] = [put.call(x, a * r), put.call(x, a * hole), put.call(x, b * hole), put.call(x, b * r)]
		for c: int in [0, 1, 2, 0, 2, 3]: bare.corner(ring[c], way, 1.0, 0.9, own)
		var far := x + inward * minf(0.30, r * 2.4); var tube: Array[Vector3] = [put.call(x, a * hole), put.call(far, a * hole), put.call(far, b * hole), put.call(x, b * hole)]; var middle: Vector3 = put.call(x, Vector2.ZERO)
		for c: int in [0, 1, 2, 0, 2, 3]: var n: Vector3 = (middle - tube[0 if c < 2 else 3]).normalized(); bare.corner(tube[c], n, 0.5 if c in [0, 3] else 0.0, 0.0, own)
		for c: int in [0, 1, 2]: bare.corner([put.call(far, Vector2.ZERO), tube[1], tube[2]][c], way, 0.0, 0.0, own)


## A turned ring round a length: places along it and how far out, joined up.
static func _turned(put: Callable, x: float, rings: Array, sides: int, skin: Faces, own: float) -> void:
	for j in rings.size() - 1:
		var a: Array = rings[j]; var b: Array = rings[j + 1]; var d := Vector2(b[0] - a[0], b[1] - a[1]); var lean := Vector2(-d.y, d.x).normalized(); var rim := 1.0 if d.length() < 0.012 else 0.15
		for k in sides:
			var u := Vector2.from_angle(TAU * k / sides); var v := Vector2.from_angle(TAU * (k + 1) / sides); var o: Vector3 = put.call(x, Vector2.ZERO); var ax: Vector3 = (put.call(x + 0.01, Vector2.ZERO) - o).normalized()
			var q: Array[Vector3] = [put.call(x + a[0], u * a[1]), put.call(x + b[0], u * b[1]), put.call(x + b[0], v * b[1]), put.call(x + a[0], v * a[1])]
			for c: int in [0, 1, 2, 0, 2, 3]: var round: Vector3 = (put.call(x, u if c < 2 else v) - o).normalized(); skin.corner(q[c], (ax * lean.x + round * lean.y).normalized(), 0.9, rim, own)


static func _collar(put: Callable, x: float, r: float, out: float, half: float, sides: int, skin: Faces, own: float) -> void:
	var b := 0.006; _turned(put, x, [[-half, r - 0.004], [-half, r + out - b], [-half + b, r + out], [half - b, r + out], [half, r + out - b], [half, r - 0.004]], sides, skin, own)


## A slab standing on a face: `x` along, `v` its middle across, `u` and `n` which way it lies and which way is out.
static func _slab(put: Callable, x: float, v: Vector2, n: Vector2, half: Vector3, turn: Quaternion, skin: Faces, own: float) -> void:
	var u := Vector2(-n.y, n.x); var b := minf(0.007, half.y * 0.6); var rows: Array = [[0.0, 0.0, 0.5], [half.y * 2.0 - b, 0.0, 1.0], [half.y * 2.0, b, 1.0]]
	var spot := func(sx: float, su: float, row: Array) -> Vector3: return put.call(x + sx * (half.x - row[1]), v + u * su * (half.z - row[1]) + n * row[0])
	var ring: Array[Vector2] = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]; var top: Vector3 = turn * Vector3(0, n.y, n.x); var across: Vector3 = turn * Vector3(0, u.y, u.x); var ax: Vector3 = turn * Vector3.RIGHT
	for k in 4:
		var a := ring[k]; var c := ring[(k + 1) % 4]; var side := (a + c) * 0.5; var face := ax * side.x + across * side.y
		for r in 2:
			var q: Array[Vector3] = [spot.call(a.x, a.y, rows[r]), spot.call(c.x, c.y, rows[r]), spot.call(c.x, c.y, rows[r + 1]), spot.call(a.x, a.y, rows[r + 1])]
			for i: int in [0, 1, 2, 0, 2, 3]: skin.corner(q[i], face if r == 0 else (face + top).normalized(), rows[r if i < 2 else r + 1][2], float(r), own)
	for i: int in [0, 1, 2, 0, 2, 3]: skin.corner(spot.call(ring[i].x, ring[i].y, rows[2]), top, 1.0, 0.1, own)


static func _bolt(put: Callable, x: float, v: Vector2, n: Vector2, r: float, turn: Quaternion, skin: Faces, own: float) -> void:
	var u := Vector2(-n.y, n.x); var top: Vector3 = turn * Vector3(0, n.y, n.x)
	for k in 6:
		var a := Vector2.from_angle(TAU * k / 6) * r; var b := Vector2.from_angle(TAU * (k + 1) / 6) * r; var high := n * r * 0.8
		var q: Array[Vector3] = [put.call(x + a.x, v + u * a.y), put.call(x + b.x, v + u * b.y), put.call(x + b.x, v + u * b.y + high), put.call(x + a.x, v + u * a.y + high)]; var face: Vector3 = (q[0] + q[1] - 2.0 * (put.call(x, v) as Vector3)).normalized()
		for c: int in [0, 1, 2, 0, 2, 3]: skin.corner(q[c], face, 0.7, 0.4, own)
		for c in 3: skin.corner([put.call(x, v + high), q[3], q[2]][c], top, 1.0, 0.7, own)


## What is bolted, clamped and welded along it, at the same places however it is cut.
static func _fittings(p: Dictionary, from: float, to: float, put: Callable, skin: Faces, bare: Faces, soft: Faces, own: float) -> void:
	var h: float = MillSteel.SHAPES[p.p][1] * 0.5; var w: float = MillSteel.SHAPES[p.p][2] * 0.5; var turn: Quaternion = p.turn
	var every := func(gap: float, start: float, clear: float) -> Array[float]:
		var out: Array[float] = []; var x := ceilf((from + clear - start) / gap) * gap + start
		while x < to - clear: out.append(x); x += gap
		return out
	match p.p:
		"girder":
			for x: float in every.call(0.74, 0.0, 0.02):
				for s: float in [-1.0, 1.0]: _slab(put, x, Vector2(s * 0.012, 0), Vector2(s, 0), Vector3(0.008, (w - 0.030) * 0.5, h - 0.040), turn, skin, own)
			for x: float in every.call(2.22, 0.37, 0.26):
				for s: float in [-1.0, 1.0]:
					_slab(put, x, Vector2(0, s * (h - 0.001)), Vector2(0, s), Vector3(0.24, 0.007, w - 0.016), turn, skin, own + 0.05)
					for k in 4: for z: float in [-1.0, 1.0]: _bolt(put, x + (k - 1.5) * 0.115, Vector2(z * (w - 0.055), s * (h + 0.012)), Vector2(0, s), 0.015, turn, bare, own)
		"beam":
			for x: float in every.call(1.3, 0.4, 0.09):
				for s: float in [-1.0, 1.0]:
					_slab(put, x, Vector2(s * (w - 0.024), 0), Vector2(s, 0), Vector3(0.075, 0.017, h - 0.022), turn, skin, own + 0.05)
					for z: float in [-1.0, 1.0]: _bolt(put, x, Vector2(s * (w + 0.009), z * 0.07), Vector2(s, 0), 0.014, turn, bare, own)
		"tube": for x: float in every.call(1.1, 0.2, 0.05): _collar(put, x, h, 0.012, 0.034, 14, skin, own + 0.05)
		"pipe":
			for x: float in every.call(1.9, 0.5, 0.07):
				for s: float in [-0.017, 0.017]: _collar(put, x + s, h, 0.044, 0.014, 20, skin, own + 0.05)
				for k in 8: var v := Vector2.from_angle(TAU * (k + 0.5) / 8) * (h + 0.026); _bolt(put, x + 0.031, v, v.normalized(), 0.012, turn, bare, own)
		"stave":
			# Blankets over the shell, laced down; bolts where it is sealed to the hoops; and on the way in, a rail to hold.
			for x: float in [-0.52, 0.52]:
				var a := maxf(from + 0.05, x - 0.43); var b := minf(to - 0.05, x + 0.43)
				if b - a > 0.12: for z: float in [-1.0, 1.0]: _slab(put, (a + b) * 0.5, Vector2(z * 0.20, h - 0.030), Vector2(z * 0.19, 1.0).normalized(), Vector3((b - a) * 0.5, 0.017, 0.155), turn, soft, own + 0.13 * z + 0.2)
			for x: float in every.call(0.17, 0.0, 0.05):
				for z: float in [-1.0, 1.0]: var v := Vector2.from_angle(PI / 2 - deg_to_rad(19.0) * z); _bolt(put, x, v * (MillPick.ROUND + h) - Vector2(0, MillPick.ROUND + 0.002), v, 0.011, turn, bare, own)
			for x: float in [-0.475, 0.475]:
				var a := maxf(from + 0.09, x - 0.36); var b := minf(to - 0.09, x + 0.36)
				if b - a > 0.12: for z: float in [-1.0, 1.0]: _slab(put, (a + b) * 0.5, Vector2(z * 0.18, -0.050), Vector2(-z * 0.17, -1.0).normalized(), Vector3((b - a) * 0.5, 0.012, 0.13), turn, soft, own + 0.4)
		"plank":
			for x: float in every.call(0.52, 0.0, 0.16): for s: float in [-1.0, 1.0]: _slab(put, x, Vector2(0, s * (h - 0.001)), Vector2(0, s), Vector3(0.21, 0.007, w - 0.075), turn, skin, own + 0.05)
			# Straps that seal it to the ones above and below.
			for x: float in every.call(0.46, 0.0, 0.18): for s: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: _slab(put, x, Vector2(z * w, s * (h - 0.002)), Vector2(0, s), Vector3(0.2285, 0.0055, 0.026), turn, skin, own + 0.3)
			for x: float in every.call(0.26, 0.13, 0.04): for z: float in [-1.0, 1.0]: _bolt(put, x, Vector2(z * (w - 0.050), h), Vector2(0, 1), 0.011, turn, bare, own)
		"gore":
			for s: float in [-1.0, 1.0]: _slab(put, 0.0, Vector2(-0.02, s * (h - 0.001)), Vector2(0, s), Vector3(0.52, 0.007, w - 0.075), turn, skin, own + 0.05)
			for x: float in every.call(0.26, 0.13, 0.14): _bolt(put, x, Vector2(0.050 - w, h), Vector2(0, 1), 0.011, turn, bare, own)
		"shoe":
			# A ball in a cup, and round the rim the hooks that find a ledge, each on its own spring.
			_collar(put, from + 0.05, h - 0.03, 0.045, 0.026, 24, skin, own); _turned(put, to, [[-0.004, h * 0.9], [0.035, h * 0.52], [0.075, h * 0.40], [0.105, h * 0.22]], 18, skin, own + 0.2)
			for k in 48: var v := Vector2.from_angle(TAU * k / 48) * (h - 0.004 * (k % 2)); _slab(put, from + 0.012 + 0.006 * (k % 3), v, v.normalized(), Vector3(0.052, 0.006, 0.0045), turn, skin, own + 0.1 * (k % 3))
		"flask":
			# Round ends, but where it has been cut or torn; and the straps it hangs by.
			for x: float in every.call(0.45, -0.45, 0.04): _collar(put, x, h, 0.010, 0.032, 24, bare, own)
			var end := MillPick.FLASK * 0.5; var dome := [[-0.004, h], [0.055, h * 0.94], [0.105, h * 0.76], [0.140, h * 0.48], [0.152, h * 0.20], [0.215, h * 0.18], [0.220, 0.0]]
			if to > end - 0.02: _turned(put, to, dome, 24, skin, own)
			if from < 0.02 - end: var back := dome.map(func(r: Array) -> Array: return [-r[0], r[1]]); back.reverse(); _turned(put, from, back, 24, skin, own)
		"chuck":
			# What turns the drill, clamped round it in three jaws.
			_collar(put, from + 0.03, h, 0.030, 0.026, 24, bare, own); _collar(put, to - 0.03, h, 0.030, 0.026, 24, bare, own)
			for k in 3: var v := Vector2.from_angle(TAU * k / 3 + 0.5) * (h - 0.002); _slab(put, (from + to) * 0.5, v, v.normalized(), Vector3((to - from) * 0.5 - 0.075, 0.030, 0.062), turn, skin, own + 0.1); for z: float in [-0.07, 0.07]: _bolt(put, (from + to) * 0.5 + z, v + v.normalized() * 0.058, v.normalized(), 0.017, turn, bare, own)
			for k in 12: var v := Vector2.from_angle(TAU * k / 12) * h; if k % 4 != 1: _slab(put, (from + to) * 0.5, v, v.normalized(), Vector3((to - from) * 0.5 - 0.09, 0.013, 0.007), turn, skin, own)
		"bit":
			# A hollow crown, set with hard studs: it goes in round the core and leaves it standing.
			_collar(put, from + 0.02, h * 0.92, 0.02, 0.022, 18, bare, own)
			for r in 3: for k in 11: var v := Vector2.from_angle(TAU * (k + r * 0.33) / 11) * h; _slab(put, to - 0.022 - r * 0.036, v, v.normalized(), Vector3(0.010, 0.008, 0.012), turn, bare, own + 0.3)
		"pivot":
			for s: float in [from + 0.035, to - 0.035]: _collar(put, s, h, 0.022, 0.022, 18, skin, own + 0.05)
			for k in 8: var v := Vector2.from_angle(TAU * k / 8) * (h + 0.020); _bolt(put, (from + to) * 0.5, v - v.normalized() * 0.022, v.normalized(), 0.012, turn, bare, own)
		"mast":
			# The cell that has fed it all this while, finned to lose what it does not use, and a lead up the post.
			var foot := -MillPick.MAST * 0.5; if from < foot + 0.05 and to > foot + 0.4:
				for k in 4: var v := Vector2.from_angle(TAU * k / 4) * (h - 0.004); _slab(put, foot + 0.20, v, v.normalized(), Vector3(0.125, 0.026, 0.046), turn, bare, own + 0.2)
				for x in 7: _collar(put, foot + 0.10 + x * 0.034, h, 0.062, 0.005, 12, bare, own)
			_slab(put, (from + to) * 0.5, Vector2(0.0, h - 0.002), Vector2(0, 1), Vector3((to - from) * 0.5 - 0.004, 0.005, 0.006), turn, soft, own)
			# Bands on it at a hand's width, to be seen by; and at its head the cage the lamp sits in.
			for x: float in every.call(0.30, 0.0, 0.03): _collar(put, x, h, 0.004, 0.05, 12, bare, own)
			var head := MillPick.MAST * 0.5; if to > head - 0.05 and to < head + 0.01:
				_collar(put, head - 0.02, h, 0.055, 0.018, 12, skin, own); _collar(put, head + 0.155, 0.0, 0.085, 0.008, 12, skin, own)
				for k in 4: var v := Vector2.from_angle(TAU * k / 4 + 0.4) * 0.078; _slab(put, head + 0.07, v, v.normalized(), Vector3(0.082, 0.004, 0.006), turn, skin, own)
		"lead": for x: float in every.call(0.42, 0.0, 0.03): _collar(put, x, h, 0.006, 0.016, 9, skin, own + 0.05)


# --- chain ----------------------------------------------------------------------------------------------

static func link() -> ArrayMesh:
	if _link != null: return _link
	var skin := Faces.new(); var way: Array[Vector2] = []; var r := 0.0105; var wide := 0.021; var long := LINK * 0.5 + r - wide
	for k in 7: way.append(Vector2(long, 0) + Vector2.from_angle(-PI / 2 + PI * k / 6) * wide)
	for k in 7: way.append(Vector2(-long, 0) + Vector2.from_angle(PI / 2 + PI * k / 6) * wide)
	for k in way.size():
		var a := way[k]; var b := way[(k + 1) % way.size()]; var na := (way[(k + 1) % way.size()] - way[posmod(k - 1, way.size())]).normalized(); var nb := (way[(k + 2) % way.size()] - a).normalized()
		for j in 6:
			var u := Vector2.from_angle(TAU * j / 6); var v := Vector2.from_angle(TAU * (j + 1) / 6)
			var out := func(n: Vector2, c: Vector2) -> Vector3: return Vector3(n.y * c.x, -n.x * c.x, c.y)
			var n: Array[Vector3] = [out.call(na, u), out.call(nb, u), out.call(nb, v), out.call(na, v)]
			for c: int in [0, 1, 2, 0, 2, 3]: var o := a if c in [0, 3] else b; skin.corner(Vector3(o.x, o.y, 0) + n[c] * r, n[c], 0.75, 0.5, 0.3)
	_link = ArrayMesh.new(); _link.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin.arrays()); return _link


## Links along a part, from its first end to its last.
static func chain(p: Dictionary) -> MultiMesh:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = link(); var gap := LINK - 0.002; var first := ceili((p.run - p.l * 0.5) / gap); var last := floori((p.run + p.l * 0.5) / gap); m.instance_count = maxi(1, last - first)
	for k in m.instance_count: m.set_instance_transform(k, Transform3D(Basis(p.turn as Quaternion) * Basis(Vector3.RIGHT, PI / 2 * posmod(first + k, 2) + 0.2 * sin(k * 1.7)), p.at + p.turn * Vector3((first + k + 0.5) * gap - p.run, 0, 0)))
	return m


## A band just outside a length at one place, for where it is hot. `x` is along the part.
static func band(p: Dictionary, x: float, half: float, proud := 0.004) -> ArrayMesh:
	var skin := Faces.new(); var h: float = MillSteel.SHAPES[p.p][1] * 0.5; var w: float = MillSteel.SHAPES[p.p][2] * 0.5; var made := _around(p.p, h, w); var run: float = p.run + x
	for side in [[-half, half]]:
		for j in range(0, (made[0] as Array).size(), 2):
			var a: Array = made[0][j]; var b: Array = made[0][j + 1]; var q: Array[Vector3] = []
			for e: Array in [[side[0], a], [side[1], a], [side[1], b], [side[0], b]]: var r: float = run + e[0]; var v := _dent(p.p, r, e[1][0], w) + (e[1][1] as Vector2) * proud; q.append(p.at + p.turn * (Vector3(x + e[0], v.y, v.x) + _bend(p.p, r)))
			for c: int in [0, 1, 2, 0, 2, 3]: skin.corner(q[c], Vector3.UP, 1, 0, 0)
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin.arrays()); return mesh


## The face of an end, for while it is still hot.
static func face(p: Dictionary, last: bool) -> ArrayMesh:
	var h: float = MillSteel.SHAPES[p.p][1] * 0.5; var w: float = MillSteel.SHAPES[p.p][2] * 0.5; var made := _around(p.p, h, w); var skin := Faces.new(); var x: float = p.l * (0.5 if last else -0.5); var run: float = p.run + x; var out := 0.003 if last else -0.003
	for t in Geometry2D.triangulate_polygon(made[1]): var v := _dent(p.p, run, made[1][t], w); skin.corner(p.at + p.turn * (Vector3(x + out, v.y, v.x) + _bend(p.p, run)), Vector3.UP, 1, 0, 0)
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin.arrays()); return mesh
