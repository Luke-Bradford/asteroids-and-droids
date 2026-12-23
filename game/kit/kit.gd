class_name Kit
extends RefCounted
## Materials, model props and the repeated pieces every room is made from.

const PAINT := Color(0.36, 0.39, 0.38)
const PAINT_DARK := Color(0.17, 0.185, 0.19)
const PAINT_PALE := Color(0.55, 0.56, 0.53)
const PAINT_WARN := Color(0.75, 0.42, 0.07)
const STEEL := Color(0.4, 0.4, 0.41)
const BLACK := Color(0.045, 0.048, 0.052)
const COPPER := Color(0.55, 0.3, 0.17)
const RED := Color(0.5, 0.07, 0.05)

static var _mats: Dictionary[String, Material] = {}
static var _scenes: Dictionary[String, PackedScene] = {}
static var _middles: Dictionary[String, Vector3] = {}


## A real scanned surface, wrapped by position so parts of any size share it.
static func surface(texture: String, metres := 1.2, metallic := 0.6, rough := 1.0, bump := 1.0, world := true) -> StandardMaterial3D:
	var key := "%s|%s|%s|%s|%s|%s" % [texture, metres, metallic, rough, bump, world]
	if _mats.has(key):
		return _mats[key]
	var dir := "res://assets/textures/%s/" % texture
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = load(dir + "diff.jpg")
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = false
	mat.albedo_color = Color(1.9, 1.9, 1.9)
	mat.normal_enabled = true
	mat.normal_texture = load(dir + "nor.jpg")
	mat.normal_scale = bump
	var arm: Texture2D = load(dir + "arm.jpg")
	mat.ao_enabled = true; mat.ao_texture = arm; mat.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	mat.roughness = rough; mat.roughness_texture = arm; mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	mat.metallic = metallic
	mat.uv1_triplanar = true
	mat.uv1_world_triplanar = world
	mat.uv1_scale = Vector3.ONE / metres
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mats[key] = mat
	return mat


static var _grime: NoiseTexture2D


## A surface with wear and dirt built up on it. `world` false for anything that moves.
static func worn_surface(texture: String, metres: float, metallic: float, rough := 1.0, bump := 0.9, dirt := 1.0, flatten := 0.55, world := true) -> ShaderMaterial:
	var key := "worn|%s|%s|%s|%s|%s|%s|%s|%s" % [texture, metres, metallic, rough, bump, dirt, flatten, world]
	if _mats.has(key): return _mats[key]
	if _grime == null:
		var n := FastNoiseLite.new(); n.seed = 12; n.frequency = 0.011; n.fractal_octaves = 5; n.fractal_gain = 0.55
		_grime = NoiseTexture2D.new(); _grime.width = 512; _grime.height = 512; _grime.seamless = true; _grime.generate_mipmaps = true; _grime.noise = n
	var dir := "res://assets/textures/%s/" % texture; var mat := ShaderMaterial.new(); mat.shader = load("res://kit/worn.gdshader")
	for part: Array in [["diff", "diff.jpg"], ["nor", "nor.jpg"], ["arm", "arm.jpg"]]: mat.set_shader_parameter(part[0], load(dir + part[1]))
	mat.set_shader_parameter("grime", _grime); mat.set_shader_parameter("metres", metres); mat.set_shader_parameter("metal", metallic); mat.set_shader_parameter("rough", rough); mat.set_shader_parameter("bump", bump); mat.set_shader_parameter("dirt", dirt); mat.set_shader_parameter("flatten", flatten); mat.set_shader_parameter("in_world", world)
	_mats[key] = mat
	return mat


static func painted() -> Material: return worn_surface("metal_plate_02", 1.6, 0.3, 0.95, 0.6)
static func worn() -> Material: return worn_surface("green_metal_rust", 1.7, 0.3, 0.95, 0.8, 1.0, 0.7)
static func bare() -> Material: return worn_surface("rusty_metal_02", 1.1, 0.85, 0.75, 0.6)
static func tread() -> Material: return worn_surface("metal_plate", 0.9, 0.7, 0.85, 1.1)
static func rubber() -> Material: return worn_surface("rubber_tiles", 0.8, 0.0, 1.0, 0.9, 0.7)
static func leather() -> Material: return worn_surface("fabric_leather_02", 0.5, 0.0, 0.9, 0.9, 0.8, 0.3)
## The same for bodies and anything else that moves.
static func skin() -> Material: return worn_surface("green_metal_rust", 0.9, 0.35, 0.95, 0.8, 1.0, 0.6, false)
static func joint() -> Material: return worn_surface("rusty_metal_02", 0.6, 0.85, 0.7, 0.6, 0.7, 0.4, false)
static func tyre() -> Material: return worn_surface("rubber_tiles", 0.4, 0.0, 1.0, 0.9, 0.8, 0.5, false)
## Crumpled foil quilting, the inside of most real spacecraft.
static func foil() -> Material: return worn_surface("fabric_leather_02", 0.8, 0.85, 0.42, 2.0, 0.9, 1.0)


## Something that shines by itself.
static func glow(col: Color, energy := 2.0) -> StandardMaterial3D:
	energy = snappedf(energy, 1.0)
	var key := "glow|%s|%s" % [col.to_html(), energy]
	if not _mats.has(key):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color.BLACK
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = energy
		_mats[key] = mat
	return _mats[key]


static func glass() -> StandardMaterial3D:
	if not _mats.has("glass"):
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = Color(0.4, 0.55, 0.55, 0.05)
		mat.roughness = 0.04
		mat.metallic_specular = 0.7
		_mats["glass"] = mat
	return _mats["glass"]


## One of the downloaded models, or a single named part of one.
static func model(id: String, xf: Transform3D, part := "") -> Node3D:
	if not _scenes.has(id):
		_scenes[id] = load("res://assets/models/%s/%s.gltf" % [id, id])
	var scene := _scenes[id].instantiate() as Node3D
	var out := scene
	if part == "":
		# Some models sit well away from their own origin. Stand every one on its middle.
		if not _middles.has(id):
			var box := AABB(); var first := true
			for m: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
				var turn := Transform3D.IDENTITY; var node: Node = m
				while node is Node3D and node != scene: turn = (node as Node3D).transform * turn; node = node.get_parent()
				var b := turn * m.get_aabb()
				box = b if first else box.merge(b); first = false
			_middles[id] = Vector3(box.get_center().x, box.position.y, box.get_center().z)
		out = Node3D.new(); out.add_child(scene); scene.position = -_middles[id]
	else:
		var found := scene.find_child(part, true, false) as Node3D
		if found == null:
			push_error("no part %s in %s" % [part, id])
			scene.free()
			return Node3D.new()
		out = Node3D.new()
		found.get_parent().remove_child(found)
		found.owner = null
		for child in found.find_children("*", "", true, false): child.owner = null
		found.transform = Transform3D(found.basis, Vector3.ZERO)
		out.add_child(found)
		scene.free()
	out.transform = xf
	return out


static func at(x: float, y: float, z: float, yaw := 0.0, pitch := 0.0, roll := 0.0) -> Transform3D:
	return Transform3D(Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw), deg_to_rad(roll))), Vector3(x, y, z))


## A transform at a point whose Y axis runs along a direction.
static func aim_y(point: Vector3, along: Vector3) -> Transform3D:
	var y := along.normalized()
	var helper := Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.UP
	var x := helper.cross(y).normalized()
	return Transform3D(Basis(x, y, x.cross(y)), point)


## Cover a rectangle of wall with plates, vents, boxes and bolts. The transform's origin is
## the lower left corner, X runs along the wall, Y up it, and Z points into the room.
static func panels(batch: Batch, xf: Transform3D, w: float, h: float, rng: RandomNumberGenerator, base := PAINT, density := 1.0) -> void:
	batch.box(painted(), xf * at(w / 2, h / 2, -0.05), Vector3(w, h, 0.06), PAINT_DARK * 0.6, 0.002, 0.0)
	_split(batch, xf, Rect2(0, 0, w, h), rng, base, density, 0)


static func _split(batch: Batch, xf: Transform3D, r: Rect2, rng: RandomNumberGenerator, base: Color, density: float, depth: int) -> void:
	var longest := maxf(r.size.x, r.size.y)
	var limit := rng.randf_range(0.45, 1.25) / density
	if longest > limit and depth < 6:
		var t := rng.randf_range(0.32, 0.68)
		if r.size.x > r.size.y * 0.9:
			_split(batch, xf, Rect2(r.position, Vector2(r.size.x * t, r.size.y)), rng, base, density, depth + 1)
			_split(batch, xf, Rect2(r.position + Vector2(r.size.x * t, 0), Vector2(r.size.x * (1 - t), r.size.y)), rng, base, density, depth + 1)
		else:
			_split(batch, xf, Rect2(r.position, Vector2(r.size.x, r.size.y * t)), rng, base, density, depth + 1)
			_split(batch, xf, Rect2(r.position + Vector2(0, r.size.y * t), Vector2(r.size.x, r.size.y * (1 - t))), rng, base, density, depth + 1)
		return
	var gap := 0.014
	var size := r.size - Vector2(gap, gap)
	if size.x < 0.04 or size.y < 0.04: return
	var mid := r.get_center()
	var roll := rng.randf()
	var tint := base * rng.randf_range(0.82, 1.12)
	if roll < 0.06: tint = PAINT_PALE * rng.randf_range(0.8, 1.0)
	elif roll < 0.09: tint = PAINT_WARN * 0.8
	var thick := rng.randf_range(0.025, 0.06)
	var kind := rng.randf()
	if kind < 0.13 and size.x > 0.2 and size.y > 0.16:
		_vent(batch, xf, mid, size, tint)
		return
	batch.box(worn() if rng.randf() < 0.3 else painted(), xf * at(mid.x, mid.y, thick / 2 - 0.02), Vector3(size.x, size.y, thick), tint, 0.009)
	var front := thick - 0.02
	if size.x > 0.18 and size.y > 0.18:
		var inset := 0.03
		for sx: float in [-1, 1]:
			for sy: float in [-1, 1]:
				batch.cyl(bare(), xf * at(mid.x + sx * (size.x / 2 - inset), mid.y + sy * (size.y / 2 - inset), front, 0, 90), 0.008, 0.008, STEEL * 0.8, 6, 0.002)
	if kind > 0.62 and size.x > 0.25 and size.y > 0.25:
		var inner := Vector2(size.x * rng.randf_range(0.3, 0.7), size.y * rng.randf_range(0.3, 0.7))
		batch.box(painted(), xf * at(mid.x, mid.y, front + 0.012), Vector3(inner.x, inner.y, 0.03), tint * 0.85, 0.006)
		if kind > 0.86:
			batch.box(glow([Color(1, 0.55, 0.15), Color(0.3, 0.9, 0.7), Color(1, 0.2, 0.1)][rng.randi() % 3], 3.0), xf * at(mid.x - inner.x * 0.3, mid.y + inner.y * 0.3, front + 0.03), Vector3(0.03, 0.012, 0.006), Color.WHITE, 0.001)
	elif kind > 0.5 and size.y > 0.3:
		batch.box(bare(), xf * at(mid.x + size.x * 0.3, mid.y, front + 0.035), Vector3(0.02, minf(0.18, size.y * 0.5), 0.02), STEEL, 0.005)
		for sy: float in [-1, 1]:
			batch.box(bare(), xf * at(mid.x + size.x * 0.3, mid.y + sy * minf(0.08, size.y * 0.22), front + 0.015), Vector3(0.02, 0.02, 0.035), STEEL, 0.004)


static func _vent(batch: Batch, xf: Transform3D, mid: Vector2, size: Vector2, tint: Color) -> void:
	batch.box(painted(), xf * at(mid.x, mid.y, -0.015), Vector3(size.x, size.y, 0.01), BLACK, 0.002, 0.0)
	for side: float in [-1, 1]:
		batch.box(painted(), xf * at(mid.x + side * (size.x / 2 - 0.015), mid.y, 0.005), Vector3(0.03, size.y, 0.04), tint, 0.006)
		batch.box(painted(), xf * at(mid.x, mid.y + side * (size.y / 2 - 0.015), 0.005), Vector3(size.x - 0.06, 0.03, 0.04), tint, 0.006)
	var count := maxi(2, int((size.y - 0.06) / 0.035))
	for k in count:
		var y := mid.y - size.y / 2 + 0.03 + (k + 0.5) * (size.y - 0.06) / count
		batch.box(painted(), xf * at(mid.x, y, 0.004, 0, 35), Vector3(size.x - 0.06, 0.004, 0.03), tint * 0.9, 0.001)


## A block of buttons, switches and knobs lying on a surface. Z points up out of it.
static func controls(batch: Batch, xf: Transform3D, w: float, h: float, rng: RandomNumberGenerator) -> void:
	batch.box(painted(), xf * at(0, 0, 0.004), Vector3(w, h, 0.012), PAINT_DARK * 0.8, 0.004)
	var lights: Array[Color] = [Color(1, 0.5, 0.1), Color(1, 0.8, 0.4), Color(0.25, 1, 0.6), Color(1, 0.12, 0.06), Color(0.3, 0.7, 1)]
	var style := rng.randi() % 4
	var step := 0.034 if style < 2 else 0.052
	var nx := maxi(1, int((w - 0.02) / step)); var ny := maxi(1, int((h - 0.02) / step))
	for ix in nx:
		for iy in ny:
			if rng.randf() < 0.12: continue
			var x := (ix - (nx - 1) / 2.0) * step; var y := (iy - (ny - 1) / 2.0) * step
			match style:
				0, 1:
					var lit := rng.randf() < 0.3
					var mat: Material = glow(lights[rng.randi() % lights.size()], rng.randf_range(0.8, 2.6)) if lit else painted()
					batch.box(mat, xf * at(x, y, 0.014), Vector3(0.022, 0.02, 0.012), PAINT_PALE * rng.randf_range(0.5, 1.0), 0.003)
				2:
					batch.cyl(bare(), xf * at(x, y, 0.012, 0, 90), 0.01, 0.008, STEEL, 8, 0.002)
					batch.cyl(bare(), xf * at(x, y + 0.006 * (1 if rng.randf() < 0.5 else -1), 0.026, 0, 90 + (22 if rng.randf() < 0.5 else -22)), 0.0035, 0.03, STEEL * 1.4, 6, 0.001)
				3:
					batch.cyl(painted(), xf * at(x, y, 0.02, 0, 90), 0.016, 0.022, BLACK * 1.5, 14, 0.003, 0.0135)
					batch.box(painted(), xf * at(x, y, 0.032, 0, 0, rng.randf_range(-120, 120)) * at(0, 0.008, 0), Vector3(0.003, 0.014, 0.002), Color.WHITE, 0.0005)


## A run of parallel pipes along a wall or ceiling, with flanges and brackets.
static func pipe_run(batch: Batch, from: Vector3, to: Vector3, across: Vector3, radii: Array[float], colours: Array[Color]) -> void:
	var offset := 0.0
	var along := (to - from).normalized()
	var length := from.distance_to(to)
	for k in radii.size():
		var r := radii[k]
		offset += r
		var a := from + across * offset; var b := to + across * offset
		batch.pipe(bare() if k % 2 == 0 else painted(), PackedVector3Array([a, b]), r, colours[k % colours.size()], 12)
		var joints := maxi(1, int(length / 1.7))
		for j in joints:
			batch.flange(bare(), a.lerp(b, (j + 0.35 + 0.1 * k) / joints), along, r, colours[k % colours.size()] * 0.8)
		offset += r + 0.02
	var normal := across.cross(along).normalized()
	for j in maxi(1, int(length / 1.4)):
		var p := from + along * ((j + 0.5) * 1.4) + across * (offset / 2)
		if p.distance_to(from) > length: break
		var basis := Basis(across, normal, along)
		batch.box(bare(), Transform3D(basis, p + normal * 0.002), Vector3(offset + 0.05, 0.012, 0.05), STEEL * 0.6, 0.004)


## A drooping bundle of cables between two points.
static func cables(batch: Batch, from: Vector3, to: Vector3, count: int, sag: float, rng: RandomNumberGenerator) -> void:
	for k in count:
		var jitter := Vector3(rng.randf_range(-0.03, 0.03), rng.randf_range(-0.02, 0.02), rng.randf_range(-0.03, 0.03))
		var points := PackedVector3Array()
		var drop := sag * rng.randf_range(0.6, 1.3)
		for s in 9:
			var t := s / 8.0
			points.append(from.lerp(to, t) + jitter - Vector3(0, drop * 4.0 * t * (1.0 - t), 0))
		batch.pipe(rubber(), points, rng.randf_range(0.006, 0.014), [BLACK, BLACK, Color(0.3, 0.06, 0.04), Color(0.25, 0.2, 0.05)][rng.randi() % 4], 6, 0.03)
