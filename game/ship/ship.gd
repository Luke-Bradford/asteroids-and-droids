class_name Ship
extends Node3D
## Builds the whole ship from Layout: rooms, the spine corridor, doors, lights, and
## something solid to walk on and bump into.

const WALL := 0.15
var screens: Array[ShipScreen] = []
var doors: Dictionary[String, Node3D] = {}
var turrets: Array[Node3D] = []
var reactor_glow: Array[Light3D] = []
var main_lights: Array[Light3D] = []
var red_lights: Array[Light3D] = []
var tubes: Array[MeshInstance3D] = []
var labels: Dictionary[String, Label3D] = {}
var ore_heap: Node3D
var forge_light: OmniLight3D
var _solid := StaticBody3D.new()
var _rng := RandomNumberGenerator.new()


func build(contents: Array[Control]) -> void:
	_rng.seed = 20
	add_child(_solid)
	var bridge := Node3D.new(); bridge.name = "Bridge"; add_child(bridge)
	screens = Bridge.build(bridge, contents)
	turrets = Exterior.build(self)
	for id: String in Layout.ROOMS:
		if id != "bridge": _room(id)
	for k in Layout.SPINE.size(): _corridor(Layout.SPINE[k], k)
	for id: String in Layout.DOORS: _door(id)
	_bridge_solids()
	_block(Vector3(0, -0.1, 20), Vector3(24, 0.2, 60))
	_shade()


## The outer hull aft of the bridge, never seen but keeping the sun out of the decks.
func _shade() -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(20, 9, 43); m.mesh = b
	m.position = Vector3(0, 2.2, 25.1); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var mat := StandardMaterial3D.new(); mat.cull_mode = BaseMaterial3D.CULL_DISABLED; m.material_override = mat
	add_child(m)


func _block(at: Vector3, size: Vector3, yaw := 0.0) -> void:
	var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = size
	c.shape = b; c.position = at; c.rotation.y = yaw
	_solid.add_child(c)


func _bridge_solids() -> void:
	for k in 6:
		var p := Bridge.PLAN[k]; var q := Bridge.PLAN[(k + 1) % 6]
		var mid := (p + q) / 2; var yaw := -atan2(q.y - p.y, q.x - p.x)
		if k == 4:
			for sx: float in [-1, 1]: _block(Vector3(sx * 2.15, 1.4, 3.4), Vector3(3.1, 2.8, 0.3))
			continue
		var thick := 1.3 if k < 3 else 1.0
		var inward := -Vector2(mid.x, mid.y).normalized() * (0.3 if k < 3 else 0.0)
		_block(Vector3(mid.x + inward.x, 1.4, mid.y + inward.y), Vector3(p.distance_to(q), 2.8, thick), yaw)
	for a in Bridge.STATION_ANGLES:
		var at := Kit.at(Bridge.SEAT.x, 0.6, Bridge.SEAT.z, -a) * Vector3(0, 0, -1.1)
		_block(at, Vector3(0.7, 1.2, 0.4), deg_to_rad(-a))
	_block(Vector3(0, 0.5, 0.7), Vector3(0.6, 1.0, 0.6))


## One side of a rectangle of walls, broken by any door in it.
func _wall(b: Batch, from: Vector2, to: Vector2, high: float, base: Color, density: float) -> void:
	var dir := (to - from).normalized(); var length := from.distance_to(to)
	var x := Vector3(dir.x, 0, dir.y)
	var xf := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), Vector3(from.x, 0, from.y))
	var gaps: Array[float] = []
	for id: String in Layout.DOORS:
		var d := Vector2(Layout.DOORS[id][0], Layout.DOORS[id][1]) - from
		if absf(d.dot(dir.orthogonal())) < 0.4 and d.dot(dir) > 0.3 and d.dot(dir) < length - 0.3: gaps.append(d.dot(dir))
	gaps.sort()
	var start := 0.0
	for g: float in gaps + [length + 0.55]:
		var end := minf(g - 0.55, length)
		if end - start > 0.05:
			Kit.panels(b, xf * Kit.at(start, 0, 0), end - start, high + 0.16, _rng, base, density)
			_block(xf * Vector3((start + end) / 2, high / 2, -WALL / 2), Vector3(end - start, high, WALL), -atan2(dir.y, dir.x))
		if g < length:
			Kit.panels(b, xf * Kit.at(g - 0.55, 2.1, 0), 1.1, high - 1.94, _rng, base, density)
		start = g + 0.55


func _floor(b: Batch, r: Rect2, tile: float, grate := false) -> void:
	var nx := maxi(1, roundi(r.size.x / tile)); var nz := maxi(1, roundi(r.size.y / tile))
	var sx := r.size.x / nx; var sz := r.size.y / nz
	b.box(Kit.painted(), Kit.at(r.get_center().x, -0.13, r.get_center().y), Vector3(r.size.x, 0.1, r.size.y), Kit.BLACK, 0.0, 0.0)
	for ix in nx:
		for iz in nz:
			var at := Vector3(r.position.x + (ix + 0.5) * sx, -0.035, r.position.y + (iz + 0.5) * sz)
			if grate:
				for k in 9: b.box(Kit.bare(), Transform3D(Basis(), at + Vector3((k - 4) * sx / 9.0, 0.02, 0)), Vector3(0.012, 0.03, sz - 0.02), Kit.STEEL * 0.8, 0.002)
				for side: float in [-1, 0, 1]: b.box(Kit.bare(), Transform3D(Basis(), at + Vector3(0, 0.015, side * (sz / 2 - 0.02))), Vector3(sx, 0.036, 0.02), Kit.STEEL * 0.7, 0.003)
			else:
				b.box(Kit.tread(), Transform3D(Basis(), at), Vector3(sx - 0.012, 0.07, sz - 0.012), Kit.PAINT_DARK * _rng.randf_range(1.0, 1.35), 0.006)


func _ceiling(b: Batch, r: Rect2, high: float, beams: float) -> void:
	var xf := Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(r.position.x, high + 0.1, r.position.y))
	Kit.panels(b, xf, r.size.x, r.size.y, _rng, Kit.PAINT_DARK * 1.2, 0.7)
	var z := r.position.y + beams / 2
	while z < r.end.y:
		b.box(Kit.worn(), Kit.at(r.get_center().x, high, z), Vector3(r.size.x, 0.2, 0.16), Kit.PAINT * 0.8, 0.025)
		for side: float in [-1, 1]:
			b.box(Kit.worn(), Kit.at(r.get_center().x + side * (r.size.x / 2 - 0.05), high / 2, z), Vector3(0.12, high, 0.16), Kit.PAINT * 0.75, 0.025)
		z += beams


func _lamp(parent: Node3D, at: Vector3, along_z: bool, colour: Color, energy: float, reach: float, shadow := false) -> void:
	var b := Batch.new()
	var turn := Kit.at(at.x, at.y, at.z, 0.0 if along_z else 90.0)
	b.box(Kit.painted(), turn, Vector3(0.12, 0.05, 1.1), Kit.PAINT_PALE, 0.01)
	parent.add_child(b.build("LampBody", false))
	var g := Batch.new()
	g.cyl(Kit.glow(colour, 3.0), turn * Kit.at(0, -0.035, 0, 0, 90), 0.015, 1.0, Color.WHITE, 8)
	var tube := g.build("Tube", false); parent.add_child(tube); tubes.append(tube)
	var l := OmniLight3D.new(); l.position = at + Vector3(0, -0.2, 0); l.light_color = colour; l.light_energy = energy; l.omni_range = reach; l.light_size = 0.12
	l.shadow_enabled = shadow; l.distance_fade_enabled = true; l.distance_fade_begin = 22.0; l.distance_fade_length = 6.0; l.distance_fade_shadow = 14.0
	l.set_meta("full", energy)
	parent.add_child(l); main_lights.append(l)


func _red(parent: Node3D, at: Vector3, energy := 0.7, reach := 5.0) -> void:
	var b := Batch.new()
	b.box(Kit.painted(), Kit.at(at.x, at.y, at.z), Vector3(0.18, 0.06, 0.1), Kit.PAINT_DARK, 0.01)
	b.box(Kit.glow(Color(1, 0.1, 0.04), 4.0), Kit.at(at.x, at.y - 0.035, at.z), Vector3(0.13, 0.03, 0.06), Color.WHITE, 0.008)
	parent.add_child(b.build("RedLamp", false))
	var l := OmniLight3D.new(); l.position = at + Vector3(0, -0.15, 0); l.light_color = Color(1, 0.16, 0.07); l.light_energy = energy; l.omni_range = reach
	l.distance_fade_enabled = true; l.distance_fade_begin = 22.0; l.distance_fade_length = 6.0
	l.set_meta("full", energy); parent.add_child(l); red_lights.append(l)


## A narrow ribbed passage: pipes and cable trays crowd in from both sides.
func _corridor(r: Rect2, index: int) -> void:
	var node := Node3D.new(); node.name = "Spine%d" % index; add_child(node)
	var b := Batch.new(); var high := 2.45
	_floor(b, r, 0.9, true)
	_wall(b, Vector2(r.position.x, r.end.y), r.position, high, Kit.PAINT, 1.0)
	_wall(b, Vector2(r.end.x, r.position.y), r.end, high, Kit.PAINT, 1.0)
	var top := Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(r.position.x, high, r.position.y))
	Kit.panels(b, top, r.size.x, r.size.y, _rng, Kit.PAINT_DARK)
	var z := r.position.y + 0.5
	while z < r.end.y - 0.3:
		var blocked := false
		for id: String in Layout.DOORS:
			if absf(Layout.DOORS[id][1] - z) < 0.8 and not Layout.DOORS[id][2]: blocked = true
		if not blocked:
			for side: float in [-1, 1]:
				b.box(Kit.worn(), Kit.at(side * 0.84, 1.0, z), Vector3(0.12, 2.0, 0.14), Kit.PAINT * 0.8, 0.02)
				b.box(Kit.worn(), Kit.at(side * 0.7, 2.16, z, 0, 0, side * 45), Vector3(0.1, 0.55, 0.14), Kit.PAINT * 0.8, 0.02)
			b.box(Kit.worn(), Kit.at(0, 2.36, z), Vector3(1.3, 0.12, 0.14), Kit.PAINT * 0.8, 0.02)
		z += 1.2
	var a := r.position.y + 0.1; var e := r.end.y - 0.1
	Kit.pipe_run(b, Vector3(-0.86, 2.02, a), Vector3(-0.86, 2.02, e), Vector3(0.7, 0.7, 0).normalized(), [0.045, 0.03, 0.04], [Kit.PAINT_PALE, Kit.COPPER, Kit.RED])
	Kit.pipe_run(b, Vector3(0.86, 2.0, a), Vector3(0.86, 2.0, e), Vector3(-0.7, 0.7, 0).normalized(), [0.06, 0.03], [Kit.STEEL, Kit.PAINT])
	for k in int(r.size.y / 1.8):
		var from := Vector3(_rng.randf_range(-0.4, 0.4), 2.38, a + k * 1.8)
		Kit.cables(b, from, from + Vector3(_rng.randf_range(-0.3, 0.3), 0, 1.9), 3, _rng.randf_range(0.03, 0.14), _rng)
	for side: float in [-1, 1]:
		b.box(Kit.glow(Color(1.0, 0.55, 0.2), 1.0), Kit.at(side * 0.875, 0.06, r.get_center().y), Vector3(0.012, 0.02, r.size.y - 0.3), Color.WHITE, 0.002)
	node.add_child(b.build("Walls"))
	z = r.position.y + 1.4
	var n := 0
	while z < r.end.y:
		_lamp(node, Vector3(0.28 if n % 2 else -0.28, 2.3, z), true, Color(0.78, 0.9, 1.0), 0.8, 3.8, n % 2 == 0)
		if n % 2 == 0: _red(node, Vector3(0, 2.34, z + 1.4), 0.55, 4.0)
		z += 2.7; n += 1
	node.add_child(Look.air(Vector3(0, 1.2, r.get_center().y), Vector3(1.9, 2.6, r.size.y), 0.03))
	if index == 0:
		node.add_child(Kit.model("korean_fire_extinguisher_01", Kit.at(-0.72, 0, 10.9, 90)))
		node.add_child(Kit.model("security_camera_01", Kit.at(0.62, 2.1, 3.9, 180)))


func _room(id: String) -> void:
	var spec: Array = Layout.ROOMS[id]
	var r := Rect2(spec[1], spec[2], spec[3] - spec[1], spec[4] - spec[2]); var high: float = spec[5]
	var node := Node3D.new(); node.name = id.to_pascal_case(); add_child(node)
	var b := Batch.new()
	_floor(b, r, 1.0)
	var dense := 0.62 if high > 4.0 else 0.85
	_wall(b, r.position, Vector2(r.end.x, r.position.y), high, Kit.PAINT, dense)
	_wall(b, Vector2(r.end.x, r.position.y), r.end, high, Kit.PAINT, dense)
	_wall(b, r.end, Vector2(r.position.x, r.end.y), high, Kit.PAINT, dense)
	_wall(b, Vector2(r.position.x, r.end.y), r.position, high, Kit.PAINT, dense)
	_ceiling(b, r, high, 2.0)
	node.add_child(Look.air(Vector3(r.get_center().x, high / 2, r.get_center().y), Vector3(r.size.x, high, r.size.y), 0.022))
	for k in 5:
		var from := Vector3(_rng.randf_range(r.position.x + 0.4, r.end.x - 0.4), high - 0.1, _rng.randf_range(r.position.y + 0.3, r.end.y - 2.2))
		Kit.cables(b, from, from + Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(1, 2)), 4, _rng.randf_range(0.08, 0.3), _rng)
	call("_dress_" + id, node, b, r, high)
	node.add_child(b.build("Walls"))


## A free-standing rack of equipment, facing +Z of its transform.
func _rack(node: Node3D, b: Batch, xf: Transform3D, width: float, tall: float) -> void:
	b.box(Kit.painted(), xf * Kit.at(0, tall / 2, 0), Vector3(width, tall, 0.5), Kit.BLACK * 1.4, 0.012)
	for sx: float in [-1, 1]: b.box(Kit.worn(), xf * Kit.at(sx * width / 2, tall / 2, 0.02), Vector3(0.045, tall + 0.04, 0.56), Kit.PAINT_DARK * 1.4, 0.01)
	var y := 0.1
	while y < tall - 0.1:
		var tray := minf(_rng.randf_range(0.14, 0.4), tall - y - 0.02)
		var face := xf * Kit.at(0, y + tray / 2, 0.255)
		b.box(Kit.painted(), face, Vector3(width - 0.06, tray - 0.012, 0.03), Kit.PAINT_DARK * _rng.randf_range(0.8, 1.7), 0.006)
		if tray > 0.27 and _rng.randf() < 0.5: _dial(node, b, face * Kit.at(0, 0, 0.016), Vector2(minf(width - 0.2, 0.5), tray * 0.75))
		elif tray > 0.12: Kit.controls(b, face * Kit.at(0, 0, 0.012), width - 0.18, tray - 0.05, _rng)
		y += tray


func _dial(node: Node3D, b: Batch, xf: Transform3D, size: Vector2, kind := -1, tint := FillerScreen.AMBER) -> void:
	b.box(Kit.painted(), xf, Vector3(size.x + 0.04, size.y + 0.04, 0.025), Kit.BLACK, 0.006)
	var f := FillerScreen.new(); f.kind = kind if kind >= 0 else _rng.randi() % 5; f.seed_value = _rng.randi() % 90
	f.tint = FillerScreen.TEAL if _rng.randf() < 0.3 else tint
	var s := ShipScreen.make(size, Vector2i(340, int(340 * size.y / size.x)), f, 2)
	s.transform = xf * Kit.at(0, 0, 0.0145)
	node.add_child(s)


func _prop(node: Node3D, model: String, x: float, z: float, yaw := 0.0, y := 0.0, solid := Vector3.ZERO, scale := 1.0) -> void:
	var xf := Kit.at(x, y, z, yaw)
	xf.basis = xf.basis.scaled(Vector3.ONE * scale)
	node.add_child(Kit.model(model, xf))
	if solid != Vector3.ZERO: _block(Vector3(x, y + solid.y / 2, z), solid, deg_to_rad(yaw))


func _dress_core(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# The scanner's processing stacks, in rows, with the core column between them.
	for k in 4:
		_rack(node, b, Kit.at(r.position.x + 0.9 + k * 0.78, 0, r.end.y - 0.35, 180), 0.72, 2.2)
	_block(Vector3(r.position.x + 2.1, 1.1, r.end.y - 0.3), Vector3(3.3, 2.2, 0.7))
	for k in 3: _rack(node, b, Kit.at(r.position.x + 0.33, 0, r.position.y + 1.0 + k * 0.8, 90), 0.74, 2.0)
	_block(Vector3(r.position.x + 0.3, 1.0, r.position.y + 1.8), Vector3(0.7, 2.0, 2.5))
	b.cyl(Kit.bare(), Kit.at(-4.0, 1.35, 7.7), 0.42, 2.7, Kit.STEEL * 0.8, 20, 0.02)
	for k in 6: b.cyl(Kit.worn(), Kit.at(-4.0, 0.3 + k * 0.42, 7.7), 0.52, 0.12, Kit.PAINT, 20, 0.02)
	for k in 5: b.cyl(Kit.glow(Color(0.3, 0.85, 0.9), 2.0), Kit.at(-4.0, 0.51 + k * 0.42, 7.7), 0.435, 0.03, Color.WHITE, 24)
	_block(Vector3(-4.0, 1.3, 7.7), Vector3(0.9, 2.6, 0.9))
	var l := OmniLight3D.new(); l.position = Vector3(-3.2, 1.3, 7.7); l.light_color = Color(0.3, 0.8, 0.95); l.light_energy = 0.7; l.omni_range = 4.0; node.add_child(l)
	_lamp(node, Vector3(-2.6, high - 0.15, 8.8), true, Color(0.75, 0.9, 1.0), 0.9, 5.0, true)
	_red(node, Vector3(-3.4, high - 0.12, 6.0))
	_prop(node, "metal_toolbox", -1.7, 9.9, 200)
	_prop(node, "retro_multimeter", -2.1, 9.8, 30)


func _dress_quarters(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# Bunks, still made. Nobody has been here for a while.
	for k in 2:
		var x := 5.55; var z := 5.95 + k * 2.6
		for level in 2:
			var y := 0.5 + level * 1.0
			b.box(Kit.worn(), Kit.at(x, y, z), Vector3(0.95, 0.06, 2.0), Kit.PAINT, 0.015)
			b.box(Kit.leather(), Kit.at(x, y + 0.1, z), Vector3(0.86, 0.15, 1.9), Color(0.16, 0.18, 0.2) * _rng.randf_range(0.8, 1.2), 0.05, 0.1)
			b.box(Kit.leather(), Kit.at(x + 0.05, y + 0.22, z - 0.72, 6), Vector3(0.6, 0.12, 0.36), Color(0.42, 0.4, 0.36), 0.05, 0.1)
			b.box(Kit.leather(), Kit.at(x - 0.02, y + 0.2, z + 0.35, 2), Vector3(0.9, 0.06, 1.1), Color(0.24, 0.14, 0.09), 0.03, 0.1)
			b.box(Kit.glow(Color(1, 0.75, 0.45), 2.0), Kit.at(6.1, y + 0.55, z - 0.6), Vector3(0.03, 0.05, 0.3), Color.WHITE, 0.01)
		for dz: float in [-1, 1]:
			for dx: float in [-0.44, 0.44]: b.box(Kit.bare(), Kit.at(x + dx, 1.1, z + dz), Vector3(0.05, 2.2, 0.05), Kit.STEEL, 0.01)
		_block(Vector3(x, 1.1, z), Vector3(1.0, 2.2, 2.1))
	for k in 4:
		b.box(Kit.worn(), Kit.at(1.75 + k * 0.52, 1.0, r.position.y + 0.25), Vector3(0.5, 2.0, 0.46), Kit.PAINT * _rng.randf_range(0.7, 1.1), 0.015)
		b.box(Kit.painted(), Kit.at(1.75 + k * 0.52, 1.0, r.position.y + 0.485), Vector3(0.44, 1.9, 0.02), Kit.PAINT * 0.9, 0.01)
		b.box(Kit.bare(), Kit.at(1.92 + k * 0.52, 1.05, r.position.y + 0.51), Vector3(0.02, 0.16, 0.03), Kit.STEEL, 0.005)
	_block(Vector3(2.5, 1.0, r.position.y + 0.25), Vector3(2.1, 2.0, 0.5))
	b.box(Kit.worn(), Kit.at(2.4, 0.74, 9.55), Vector3(1.5, 0.05, 0.7), Kit.PAINT, 0.015)
	b.box(Kit.bare(), Kit.at(2.4, 0.36, 9.7), Vector3(0.1, 0.72, 0.1), Kit.STEEL, 0.01)
	_block(Vector3(2.4, 0.4, 9.55), Vector3(1.5, 0.8, 0.7))
	_prop(node, "vintage_radio_transceiver", 2.75, 9.6, 180, 0.77)
	_prop(node, "old_gas_mask", 1.9, 9.5, 40, 0.77)
	_prop(node, "metal_toolbox", 4.1, 9.7, 180)
	_lamp(node, Vector3(3.2, high - 0.12, 7.4), true, Color(1.0, 0.8, 0.55), 0.7, 5.0, true)
	_red(node, Vector3(3.2, high - 0.1, 9.0), 0.5)


func _dress_laser(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# Capacitor columns feeding the lasers on the foredeck.
	for k in 3:
		var at := Vector3(5.0, 0, 11.8 + k * 1.35)
		b.cyl(Kit.worn(), Kit.at(at.x, 0.2, at.z), 0.48, 0.4, Kit.PAINT_DARK, 18, 0.03)
		b.cyl(Kit.bare(), Kit.at(at.x, 1.35, at.z), 0.33, 2.0, Kit.COPPER, 18, 0.02)
		for j in 9: b.cyl(Kit.painted(), Kit.at(at.x, 0.5 + j * 0.21, at.z), 0.39, 0.05, Kit.BLACK * 2.0, 20, 0.012)
		b.cyl(Kit.glow(Color(0.35, 0.9, 1.0), 2.0), Kit.at(at.x, 2.4, at.z), 0.2, 0.05, Color.WHITE, 18)
		b.pipe(Kit.rubber(), PackedVector3Array([at + Vector3(0, 2.4, 0), at + Vector3(0, 2.85, 0), at + Vector3(-1.4, 2.85, 0), at + Vector3(-1.4, 2.85, -1.0)]), 0.06, Kit.BLACK, 10)
		_block(at + Vector3(0, 1.2, 0), Vector3(0.95, 2.4, 0.95))
	_rack(node, b, Kit.at(2.2, 0, r.position.y + 0.32), 0.9, 2.0); _block(Vector3(2.2, 1, r.position.y + 0.3), Vector3(0.95, 2, 0.6))
	_prop(node, "utility_box_02", 2.4, r.end.y - 0.3, 180, 0, Vector3(0.9, 1.1, 0.45))
	_prop(node, "power_box_01", 3.9, r.end.y - 0.12, 180, 1.1)
	_lamp(node, Vector3(3.0, high - 0.15, 13.2), true, Color(0.75, 0.9, 1.0), 0.9, 5.0, true)
	_red(node, Vector3(3.0, high - 0.1, 11.8))


func _dress_forge(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# The furnace fills the outer wall; the fabricator bed is in front of it.
	b.box(Kit.worn(), Kit.at(-7.6, 1.3, 15.4), Vector3(1.5, 2.6, 3.4), Kit.PAINT_WARN * 0.55, 0.06)
	b.box(Kit.bare(), Kit.at(-6.84, 1.25, 15.4), Vector3(0.12, 1.3, 1.7), Kit.BLACK * 2.0, 0.03)
	b.box(Kit.glow(Color(1.0, 0.36, 0.07), 5.0), Kit.at(-6.78, 1.25, 15.4), Vector3(0.03, 0.8, 1.2), Color.WHITE, 0.01)
	for k in 7: b.box(Kit.bare(), Kit.at(-6.75, 0.9 + k * 0.12, 15.4), Vector3(0.04, 0.03, 1.3), Kit.BLACK, 0.006)
	b.cyl(Kit.bare(), Kit.at(-7.7, 3.1, 14.6), 0.32, 1.2, Kit.STEEL * 0.7, 18)
	b.cyl(Kit.bare(), Kit.at(-7.7, 3.1, 16.2), 0.24, 1.2, Kit.COPPER, 18)
	_block(Vector3(-7.6, 1.3, 15.4), Vector3(1.7, 2.6, 3.6))
	forge_light = OmniLight3D.new(); forge_light.position = Vector3(-6.2, 1.3, 15.4); forge_light.light_color = Color(1, 0.42, 0.12); forge_light.light_energy = 2.2; forge_light.omni_range = 6.5; forge_light.shadow_enabled = true; node.add_child(forge_light)
	# The ore feed: a hopper beside the door side, where droids tip their loads.
	b.box(Kit.worn(), Kit.at(-4.0, 0.55, 12.5), Vector3(1.6, 1.1, 1.1), Kit.PAINT_WARN * 0.7, 0.05)
	b.box(Kit.painted(), Kit.at(-4.0, 1.06, 12.5), Vector3(1.35, 0.1, 0.85), Kit.BLACK, 0.02)
	b.pipe(Kit.worn(), PackedVector3Array([Vector3(-4.9, 0.5, 12.4), Vector3(-6.6, 0.5, 12.4), Vector3(-7.6, 0.8, 13.6)]), 0.22, Kit.PAINT, 14)
	_block(Vector3(-4.0, 0.55, 12.4), Vector3(1.7, 1.1, 1.3))
	# The fabricator: a bed under a moving gantry arm.
	b.box(Kit.worn(), Kit.at(-5.6, 0.42, 18.5), Vector3(2.4, 0.84, 1.5), Kit.PAINT_DARK * 1.4, 0.05)
	b.box(Kit.bare(), Kit.at(-5.6, 0.86, 18.5), Vector3(2.2, 0.05, 1.3), Kit.STEEL, 0.01)
	for x: float in [-6.7, -4.5]: b.box(Kit.bare(), Kit.at(x, 1.5, 18.5), Vector3(0.12, 1.4, 0.12), Kit.STEEL, 0.015)
	b.box(Kit.worn(), Kit.at(-5.6, 2.2, 18.5), Vector3(2.5, 0.16, 0.2), Kit.PAINT_WARN * 0.8, 0.02)
	b.box(Kit.painted(), Kit.at(-5.2, 1.85, 18.5), Vector3(0.3, 0.6, 0.3), Kit.PAINT, 0.03)
	b.cyl(Kit.bare(), Kit.at(-5.2, 1.4, 18.5), 0.05, 0.4, Kit.STEEL, 10, 0.004, 0.02)
	_block(Vector3(-5.6, 0.6, 18.5), Vector3(2.5, 1.2, 1.6))
	_prop(node, "tool_cart", -2.2, 19.2, 90, 0, Vector3(1.3, 0.95, 0.75))
	_prop(node, "metal_tool_chest", -2.2, 19.2, 90, 0.88)
	_prop(node, "old_military_compressor", -1.9, 12.4, 0, 0, Vector3(0.7, 1.1, 1.6))
	_prop(node, "propane_tank", -7.9, 19.3, 0, 0, Vector3(0.4, 0.6, 0.4)); _prop(node, "propane_tank", -7.4, 19.5, 70)
	_rack(node, b, Kit.at(-3.2, 0, 19.72, 180), 0.8, 1.9); _block(Vector3(-3.2, 1, 19.7), Vector3(0.85, 1.9, 0.6))
	_lamp(node, Vector3(-3.6, high - 0.15, 15.0), true, Color(0.8, 0.9, 1.0), 1.0, 6.0, true)
	_red(node, Vector3(-3.0, high - 0.1, 17.6), 0.8, 6.0)


func _dress_bay(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# Three charging cradles along the aft wall, cables hanging off each.
	for k in 3:
		var x := 3.2 + k * 1.4
		b.box(Kit.worn(), Kit.at(x, 1.15, r.end.y - 0.14), Vector3(1.1, 2.3, 0.24), Kit.PAINT_DARK * 1.3, 0.03)
		b.box(Kit.tread(), Kit.at(x, 0.05, r.end.y - 0.75), Vector3(1.1, 0.1, 1.1), Kit.PAINT_WARN * 0.6, 0.02)
		for sx: float in [-1, 1]: b.box(Kit.bare(), Kit.at(x + sx * 0.5, 1.2, r.end.y - 0.45), Vector3(0.08, 2.2, 0.5), Kit.STEEL * 0.8, 0.015)
		b.box(Kit.glow(Color(1.0, 0.6, 0.2) if k else Color(0.3, 0.95, 0.6), 2.0), Kit.at(x, 2.15, r.end.y - 0.3), Vector3(0.6, 0.03, 0.03), Color.WHITE, 0.005)
		Kit.cables(b, Vector3(x - 0.3, 2.3, r.end.y - 0.2), Vector3(x + 0.3, 1.2, r.end.y - 0.3), 4, 0.25, _rng)
	_dial(node, b, Kit.at(6.97, 1.5, 19.2, -90), Vector2(0.7, 0.5), 3)
	_prop(node, "industrial_storage_cart", 6.1, 17.1, 90, 0, Vector3(1.6, 1.3, 1.1))
	_prop(node, "metal_tool_chest", 2.0, 16.75, 0, 0, Vector3(0.7, 0.65, 0.45))
	_prop(node, "Drill_01", 2.0, 16.7, 40, 0.66); _prop(node, "crowbar_01", 2.8, 16.55, 0, 0)
	_prop(node, "plastic_crate_03", 3.6, 16.75, 12); _prop(node, "plastic_crate_03", 3.62, 16.77, -8, 0.27)
	_lamp(node, Vector3(4.2, high - 0.15, 18.4), false, Color(0.78, 0.9, 1.0), 1.0, 5.5, true)
	_red(node, Vector3(4.6, high - 0.1, 20.9), 1.0, 5.0)


func _dress_hold(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# Two open ore bins either side of a walkway, under a travelling crane.
	for side: float in [-1, 1]:
		var x := side * 4.5
		for k in 3: b.box(Kit.worn(), Kit.at(x - side * 1.7, 0.65, 26.0 + k * 2.6), Vector3(0.12, 1.3, 2.5), Kit.PAINT_WARN * (0.7 if k % 2 else 0.5), 0.03)
		for z: float in [24.75, 32.45]: b.box(Kit.worn(), Kit.at(x, 0.65, z), Vector3(3.5, 1.3, 0.12), Kit.PAINT * 0.8, 0.03)
		_block(Vector3(x, 1.0, 28.6), Vector3(3.6, 2.0, 7.8))
		b.pipe(Kit.worn(), PackedVector3Array([Vector3(x, high, 26.5), Vector3(x, 3.6, 26.5)]), 0.42, Kit.PAINT, 18)
		b.cyl(Kit.worn(), Kit.at(x, 3.45, 26.5), 0.44, 0.5, Kit.PAINT_WARN * 0.7, 18, 0.03, 0.62)
		b.box(Kit.bare(), Kit.at(side * 2.6, high - 0.55, 28.2), Vector3(0.18, 0.24, 10), Kit.STEEL * 0.7, 0.02)
		_dial(node, b, Kit.at(side * 2.72, 1.6, 23.28), Vector2(0.6, 0.42), 1)
	b.box(Kit.worn(), Kit.at(0, high - 0.8, 29.5), Vector3(5.5, 0.35, 0.4), Kit.PAINT_WARN * 0.9, 0.04)
	b.box(Kit.worn(), Kit.at(0.9, high - 1.15, 29.5), Vector3(0.7, 0.4, 0.6), Kit.PAINT_DARK * 1.5, 0.04)
	b.cyl(Kit.bare(), Kit.at(0.9, high - 1.8, 29.5), 0.018, 0.9, Kit.STEEL, 6)
	b.box(Kit.bare(), Kit.at(0.9, high - 2.3, 29.5), Vector3(0.2, 0.22, 0.12), Kit.STEEL, 0.03)
	ore_heap = Node3D.new(); node.add_child(ore_heap)
	_prop(node, "barrel_03", -1.9, 32.6, 20, 0, Vector3(0.6, 0.9, 0.6)); _prop(node, "barrel_03", -2.5, 32.7, 80, 0, Vector3(0.6, 0.9, 0.6))
	_prop(node, "portable_generator", 2.1, 32.5, 15, 0, Vector3(0.8, 0.6, 0.6))
	for z: float in [25.6, 30.4]:
		for x: float in [-3.4, 3.4]: _lamp(node, Vector3(x, high - 0.2, z), true, Color(0.85, 0.92, 1.0), 1.5, 7.5, x < 0)
	_red(node, Vector3(0, high - 0.2, 26.5), 1.4, 8.0); _red(node, Vector3(0, high - 0.2, 31.5), 1.4, 8.0)


func _dress_reactor(node: Node3D, b: Batch, r: Rect2, high: float) -> void:
	# The reactor column, floor to ceiling, ringed by coolant lines and a rail.
	var c := Vector3(0, 0, 41.4)
	b.cyl(Kit.worn(), Kit.at(c.x, 0.35, c.z), 1.9, 0.7, Kit.PAINT_DARK * 1.3, 32, 0.05)
	b.cyl(Kit.worn(), Kit.at(c.x, high - 0.4, c.z), 1.9, 0.8, Kit.PAINT_DARK * 1.3, 32, 0.05)
	b.cyl(Kit.bare(), Kit.at(c.x, high / 2, c.z), 0.85, high, Kit.STEEL * 0.5, 28)
	for k in 8:
		var a := TAU * k / 8.0; var out := Vector3(cos(a), 0, sin(a))
		b.box(Kit.worn(), Transform3D(Basis(Vector3.UP, -a), c + out * 1.32 + Vector3(0, high / 2, 0)), Vector3(0.36, high - 1.4, 0.3), Kit.PAINT, 0.04)
		b.pipe(Kit.bare(), PackedVector3Array([c + out.rotated(Vector3.UP, 0.39) * 1.25 + Vector3(0, 0.6, 0), c + out.rotated(Vector3.UP, 0.39) * 1.25 + Vector3(0, high - 0.7, 0)]), 0.07, Kit.COPPER, 10)
	for k in 5:
		b.cyl(Kit.bare(), Kit.at(c.x, 1.05 + k * 0.7, c.z), 1.55, 0.1, Kit.STEEL * 0.8, 32, 0.02)
	var heart := Batch.new()
	heart.cyl(Kit.glow(Color(0.35, 0.85, 1.0), 4.0), Kit.at(c.x, high / 2, c.z), 0.95, high - 1.5, Color.WHITE, 32)
	var glow := heart.build("ReactorHeart", false); node.add_child(glow); tubes.append(glow)
	for y: float in [1.4, 3.2]:
		for a: float in [0.6, 2.7, 4.7]:
			var l := OmniLight3D.new(); l.position = c + Vector3(cos(a) * 2.2, y, sin(a) * 2.2); l.light_color = Color(0.35, 0.8, 1.0); l.light_energy = 1.3; l.omni_range = 5.5
			l.set_meta("full", 1.3); node.add_child(l); reactor_glow.append(l)
	_block(c + Vector3(0, 2, 0), Vector3(3.0, 4, 3.0)); _block(c + Vector3(0, 2, 0), Vector3(3.0, 4, 3.0), PI / 4)
	# The control column, where the reactor is started by hand.
	b.box(Kit.worn(), Kit.at(0, 0.55, 38.6), Vector3(0.5, 1.1, 0.34), Kit.PAINT_WARN * 0.7, 0.04)
	b.box(Kit.worn(), Kit.at(0, 1.16, 38.55, 180, -35), Vector3(0.7, 0.42, 0.08), Kit.PAINT_DARK * 1.3, 0.02)
	Kit.controls(b, Kit.at(0.16, 1.185, 38.515, 180, -35), 0.26, 0.3, _rng)
	_dial(node, b, Kit.at(-0.16, 1.185, 38.515, 180, -35), Vector2(0.24, 0.24), 4)
	_block(Vector3(0, 0.7, 38.6), Vector3(0.7, 1.4, 0.5))
	for side: float in [-1, 1]:
		b.pipe(Kit.bare(), PackedVector3Array([Vector3(side * 4.4, 0.6, 37.2), Vector3(side * 4.4, 0.6, 43.5), Vector3(side * 2.2, 0.6, 44.4), Vector3(0, 0.6, 44.4)]), 0.24, Kit.PAINT_PALE, 16)
		b.pipe(Kit.bare(), PackedVector3Array([Vector3(side * 4.4, 1.25, 37.0), Vector3(side * 4.4, 1.25, 43.8), Vector3(side * 4.4, high, 43.8)]), 0.16, Kit.RED, 14)
		for z: float in [38.6, 40.8, 42.8]: b.flange(Kit.bare(), Vector3(side * 4.4, 0.6, z), Vector3.BACK, 0.24, Kit.STEEL)
		_block(Vector3(side * 4.4, 0.8, 40.7), Vector3(0.7, 1.6, 7.4))
		_rack(node, b, Kit.at(side * 3.2, 0, 36.75), 0.9, 2.1); _block(Vector3(side * 3.2, 1, 36.7), Vector3(0.95, 2.1, 0.6))
		_lamp(node, Vector3(side * 2.9, high - 0.2, 39.0), true, Color(0.85, 0.92, 1.0), 1.1, 6.5, side < 0)
	_red(node, Vector3(0, high - 0.9, 38.4), 1.5, 7.0); _red(node, Vector3(3.4, 2.6, 44.5), 1.0, 5.0)


func _door(id: String) -> void:
	var spec: Array = Layout.DOORS[id]
	var node := Node3D.new(); node.name = "Door_" + id
	node.position = Vector3(spec[0], 0, spec[1]); node.rotation.y = 0.0 if spec[2] else PI / 2
	add_child(node)
	var frame := Batch.new()
	for side: float in [-1, 1]: frame.box(Kit.worn(), Kit.at(side * 0.56, 1.05, 0), Vector3(0.14, 2.1, 0.42), Kit.PAINT_WARN * 0.6, 0.025)
	frame.box(Kit.worn(), Kit.at(0, 2.13, 0), Vector3(1.26, 0.14, 0.42), Kit.PAINT_WARN * 0.6, 0.025)
	frame.box(Kit.bare(), Kit.at(0, -0.01, 0), Vector3(1.1, 0.05, 0.42), Kit.STEEL, 0.01)
	node.add_child(frame.build("Frame"))
	for side: float in [-1, 1]:
		var leaf := Batch.new()
		leaf.box(Kit.painted(), Kit.at(side * 0.245, 1.03, 0), Vector3(0.49, 2.05, 0.09), Kit.PAINT * 0.9, 0.015)
		leaf.box(Kit.worn(), Kit.at(side * 0.245, 1.5, 0), Vector3(0.36, 0.5, 0.12), Kit.PAINT_DARK * 1.4, 0.02)
		leaf.box(Kit.worn(), Kit.at(side * 0.245, 0.6, 0), Vector3(0.36, 0.7, 0.12), Kit.PAINT_DARK * 1.4, 0.02)
		for k in 4: leaf.box(Kit.painted(), Kit.at(side * 0.04, 0.3 + k * 0.5, 0, 0, 0, 45), Vector3(0.05, 0.16, 0.1), Kit.PAINT_WARN, 0.004)
		var m := leaf.build("Leaf%d" % (0 if side < 0 else 1)); node.add_child(m)
	var body := StaticBody3D.new(); body.name = "Block"; var c := CollisionShape3D.new(); var shape := BoxShape3D.new(); shape.size = Vector3(1.0, 2.1, 0.12); c.shape = shape; c.position.y = 1.05; body.add_child(c); node.add_child(body)
	for face: float in [-1, 1]:
		var l := Label3D.new(); l.font = FillerScreen.FONT; l.font_size = 40; l.pixel_size = 0.0014; l.modulate = Color(1, 0.75, 0.4); l.outline_size = 0
		l.position = Vector3(0, 2.13, face * 0.216); l.rotation.y = 0.0 if face > 0 else PI
		var beyond := Vector2(spec[0], spec[1]) + (Vector2(0, -face) if spec[2] else Vector2(-face, 0)) * 0.9
		l.text = Layout.room_name(Layout.room_at(beyond)).to_upper(); l.shaded = false
		node.add_child(l)
	doors[id] = node
	node.set_meta("open", 0.0)


## Whether someone here, facing this way, means to go through a door rather than past it.
static func wants_door(id: String, at: Vector2, facing: float) -> bool:
	var spec: Array = Layout.DOORS[id]; var to := Vector2(spec[0], spec[1]) - at
	if to.length() < 0.7: return true
	if to.length() > 1.7: return false
	var through := Vector2(0, 1) if spec[2] else Vector2(1, 0)
	var ahead := Vector2(-sin(facing), -cos(facing))
	return absf(ahead.dot(through)) > 0.7 and ahead.dot(to.normalized()) > 0.6


## Open doors for anyone going through them, close the rest. Walkers are {at, facing}.
## Returns doors that began to move.
func run_doors(walkers: Array[Dictionary], dt: float) -> Array[Vector3]:
	var moved: Array[Vector3] = []
	for id: String in doors:
		var node := doors[id]
		var want := 1.0 if walkers.any(func(w: Dictionary) -> bool: return wants_door(id, w.at, w.facing)) else 0.0
		var open: float = node.get_meta("open")
		if open == want: continue
		if open == 0.0 or open == 1.0: moved.append(node.global_position + Vector3(0, 1, 0))
		open = move_toward(open, want, dt * 2.4); node.set_meta("open", open)
		var slide := smoothstep(0.0, 1.0, open) * 0.47
		(node.get_node("Leaf0") as Node3D).position.x = -slide
		(node.get_node("Leaf1") as Node3D).position.x = slide
		((node.get_node("Block") as StaticBody3D).get_child(0) as CollisionShape3D).set_deferred("disabled", open > 0.5)
	return moved


## Main power on or off: white light against red.
func set_power_level(level: float, clock: float) -> void:
	for l in main_lights: l.light_energy = l.get_meta("full") * level; l.visible = level > 0.02
	for t in tubes: t.visible = level > 0.3
	for l in reactor_glow: l.light_energy = l.get_meta("full") * level * (1.0 + 0.12 * sin(clock * 5.0)); l.visible = level > 0.02
	for l in red_lights: l.light_energy = l.get_meta("full") * lerpf(1.0 + 0.35 * sin(clock * 2.6), 0.16, level)


## Pile the hold's bins to match what is in them.
func show_ore(amounts: Dictionary) -> void:
	var total := 0
	for ore: String in amounts: total += int(amounts[ore])
	if ore_heap.get_child_count() == mini(total, 120): return
	for child in ore_heap.get_children(): child.queue_free(); ore_heap.remove_child(child)
	var rng := RandomNumberGenerator.new(); rng.seed = 3; var n := 0
	for ore: String in amounts:
		for k in int(amounts[ore]):
			if n >= 120: return
			var side := -1.0 if ore == "iron" or ore == "gravel" else 1.0
			var ring := sqrt(rng.randf()); var a := rng.randf() * TAU
			var m := MeshInstance3D.new(); m.mesh = RockView.chunk_mesh(n % 4); m.material_override = RockView.chunk_material(ore)
			m.position = Vector3(side * 4.55 + cos(a) * ring * 1.35, 0.15 + (1.0 - ring) * minf(1.3, total * 0.02) + rng.randf() * 0.1, 27.4 + sin(a) * ring * 2.6)
			m.rotation = Vector3(rng.randf() * TAU, rng.randf() * TAU, 0); m.scale = Vector3.ONE * rng.randf_range(0.22, 0.42)
			ore_heap.add_child(m); n += 1
