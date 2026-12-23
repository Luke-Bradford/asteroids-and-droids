class_name WorksView
extends Node3D
## Builds the Works at true scale and keeps it matching the rules: what is lit, open,
## running, cabled, cut up or gone.

var lights := {"veins": [], "street": [], "annex": [], "crusher": []}
var glows := {"veins": [], "street": [], "annex": [], "crusher": []}
var _level := {"veins": 0.0, "street": 0.0, "annex": 0.0, "crusher": 0.0}
var _solid := StaticBody3D.new()
var _rng := RandomNumberGenerator.new()
var _doors: Dictionary[String, Node3D] = {}
var _gone: Dictionary[String, Node3D] = {}
var _scrap: Array[Node3D] = []
var _lamps: Dictionary[String, MeshInstance3D] = {}
var _cables: Dictionary[String, MeshInstance3D] = {}
var _jaws: Array[Node3D] = []
var _wheels: Array[Node3D] = []
var _slab: Node3D
## What the slab hides until a face of it has been sheared away.
var _secret: Node3D
var _spray: GPUParticles3D
var _dust: GPUParticles3D
var _strobe: Array[OmniLight3D] = []
var _clock := 0.0


func build() -> void:
	_rng.seed = 41; add_child(_solid)
	_dock(); _lane(); _street(); _annex(); _hall()
	for id: String in WorksMap.THINGS:
		if WorksMap.THINGS[id].has("at"): _thing(id)
	for s in WorksMap.scrap(): _scrap.append(_wreckage(s))


func _block(at: Vector3, size: Vector3, into: Node = null) -> CollisionShape3D:
	var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = size; c.shape = b; c.position = at
	(into if into != null else _solid).add_child(c); return c


func _node(name: String) -> Node3D: var n := Node3D.new(); n.name = name; add_child(n); return n


func _lamp(section: String, node: Node3D, at: Vector3, long: Vector3, colour: Color, energy: float, reach: float, shadow := false, delay := 0.0) -> void:
	var body := Batch.new(); body.box(Kit.painted(), Transform3D(Basis(), at), long + Vector3(0.1, 0.06, 0.1), Kit.PAINT_PALE, 0.015); node.add_child(body.build("Lamp", false))
	var g := Batch.new(); g.box(Kit.glow(colour, 4.0), Transform3D(Basis(), at - Vector3(0, 0.045, 0)), long, Color.WHITE, 0.01); var tube := g.build("Tube", false); node.add_child(tube)
	var l := OmniLight3D.new(); l.position = at - Vector3(0, 0.35, 0); l.light_color = colour; l.omni_range = reach; l.light_size = 0.2; l.shadow_enabled = shadow
	l.distance_fade_enabled = true; l.distance_fade_begin = 55.0; l.distance_fade_length = 15.0; l.distance_fade_shadow = 26.0
	node.add_child(l); lights[section].append({"light": l, "tube": tube, "full": energy, "delay": delay})


## A wall between two points on the floor, facing left of the way it runs, with gaps.
func _wall(b: Batch, from: Vector3, to: Vector3, high: float, density: float, base := Kit.PAINT, gaps: Array = []) -> void:
	var x := (to - from).normalized(); var long := from.distance_to(to)
	var xf := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), from); var start := 0.0
	for g: Array in gaps + [[long + 1.0, 0.0, 0.0]]:
		var end := minf(g[0] - g[1] / 2, long)
		if end - start > 0.05:
			Kit.panels(b, xf * Kit.at(start, 0, 0), end - start, high, _rng, base, density)
			_block(xf * Vector3((start + end) / 2, high / 2, -0.12), Vector3(absf(x.x) * (end - start) + absf(x.z) * 0.24, high, absf(x.z) * (end - start) + absf(x.x) * 0.24))
		if g[0] < long:
			if high - g[2] > 0.1: Kit.panels(b, xf * Kit.at(g[0] - g[1] / 2, g[2], 0), g[1], high - g[2], _rng, base, density); _block(xf * Vector3(g[0], (high + g[2]) / 2, -0.12), Vector3(absf(x.x) * g[1] + absf(x.z) * 0.24, high - g[2], absf(x.z) * g[1] + absf(x.x) * 0.24))
			start = g[0] + g[1] / 2


func _floor(b: Batch, r: Rect2, tile: float, y := 0.0, mat: Material = null, col := Kit.PAINT_DARK) -> void:
	b.box(Kit.painted(), Kit.at(r.get_center().x, y - 0.16, r.get_center().y), Vector3(r.size.x, 0.1, r.size.y), Kit.BLACK, 0.0, 0.0)
	_block(Vector3(r.get_center().x, y - 0.15, r.get_center().y), Vector3(r.size.x, 0.3, r.size.y))
	var nx := maxi(1, roundi(r.size.x / tile)); var nz := maxi(1, roundi(r.size.y / tile)); var sx := r.size.x / nx; var sz := r.size.y / nz
	for ix in nx:
		for iz in nz: b.box(mat if mat != null else Kit.tread(), Kit.at(r.position.x + (ix + 0.5) * sx, y - 0.05, r.position.y + (iz + 0.5) * sz), Vector3(sx - 0.015, 0.1, sz - 0.015), col * _rng.randf_range(0.95, 1.35), 0.008)


func _roof(b: Batch, r: Rect2, high: float, density := 0.5) -> void:
	Kit.panels(b, Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(r.position.x, high, r.position.y)), r.size.x, r.size.y, _rng, Kit.PAINT_DARK * 1.2, density)


func _sign(node: Node3D, text: String, xf: Transform3D, high: float, col := Color(0.9, 0.86, 0.76), shaded := true) -> void:
	var l := Label3D.new(); l.text = text; l.font = Hud.BOLD; l.font_size = 96; l.pixel_size = high / 96.0; l.modulate = col; l.outline_size = 0; l.shaded = shaded; l.transform = xf; l.double_sided = false; node.add_child(l)


# --- the veins ---------------------------------------------------------------

func _dock() -> void:
	var n := _node("Dock"); var b := Batch.new(); var r := Rect2(-12, 18, 4.9, 6)
	_floor(b, r, 0.8); _roof(b, r, 2.3, 1.1)
	_wall(b, Vector3(-12, 0, 24), Vector3(-12, 0, 18), 2.35, 1.1, Kit.PAINT_DARK * 1.6)
	_wall(b, Vector3(-12, 0, 18), Vector3(-7.1, 0, 18), 2.35, 1.1, Kit.PAINT_DARK * 1.6)
	_wall(b, Vector3(-7.1, 0, 18), Vector3(-7.1, 0, 24), 2.35, 1.1, Kit.PAINT_DARK * 1.6, [[3.0, 1.2, 1.25]])
	_wall(b, Vector3(-7.1, 0, 24), Vector3(-12, 0, 24), 2.35, 1.1, Kit.PAINT_DARK * 1.6)
	# Four cradles for bodies like yours. Yours is the only one that was not stripped.
	for k in 4:
		var x := -11.2 + k * 1.05
		b.box(Kit.worn(), Kit.at(x, 0.7, 23.82), Vector3(0.86, 1.4, 0.2), Kit.PAINT_DARK * 1.4, 0.03)
		for sx: float in [-0.4, 0.4]: b.box(Kit.bare(), Kit.at(x + sx, 0.75, 23.55), Vector3(0.07, 1.3, 0.4), Kit.STEEL * 0.8, 0.015)
		b.box(Kit.glow(Color(0.35, 1, 0.6) if k == 1 else Color(0.5, 0.06, 0.03), 2.0), Kit.at(x, 1.32, 23.7), Vector3(0.4, 0.025, 0.03), Color.WHITE, 0.004)
		Kit.cables(b, Vector3(x - 0.3, 2.2, 23.7), Vector3(x + 0.2, 0.9, 23.75), 3, 0.2, _rng)
	for k in 5: Kit.cables(b, Vector3(-11.8 + k * 0.9, 2.25, 18.3), Vector3(-11.5 + k * 0.9, 2.2, 23.5), 5, _rng.randf_range(0.05, 0.3), _rng)
	Kit.pipe_run(b, Vector3(-11.93, 1.5, 18.1), Vector3(-11.93, 1.5, 23.9), Vector3.UP, [0.05, 0.03, 0.06], [Kit.COPPER, Kit.STEEL, Kit.RED])
	n.add_child(b.build("DockMesh"))
	_sign(n, "DOCK 7   REPAIR UNITS", Kit.at(-9.5, 1.95, 18.05), 0.16)
	_lamp("veins", n, Vector3(-9.5, 2.2, 21), Vector3(0.05, 0.03, 0.9), Color(1, 0.8, 0.55), 1.2, 6.0, true)
	# The isotope cell's own glow is the one light that never went out.
	var l := OmniLight3D.new(); l.position = Vector3(-11.2, 0.7, 22.8); l.light_color = Color(0.4, 0.95, 0.65); l.light_energy = 0.7; l.omni_range = 3.4; n.add_child(l)
	n.add_child(Look.air(Vector3(-9.5, 1.1, 21), Vector3(4.9, 2.3, 6), 0.03))


func _lane() -> void:
	# A crawlway between the hulls: a rail in the floor, ribs you duck, and nothing for people.
	var n := _node("Lane"); var b := Batch.new(); var x := -6.2
	_floor(b, Rect2(-6.95, 10, 1.5, 54), 0.75, 0.0, Kit.bare(), Kit.STEEL * 0.5)
	b.box(Kit.bare(), Kit.at(x, 0.02, 37), Vector3(0.12, 0.05, 54), Kit.STEEL, 0.01)
	for z in range(0, 54):
		if z % 2 == 0: b.box(Kit.worn(), Kit.at(x, 1.5, 10.5 + z), Vector3(1.5, 0.12, 0.12), Kit.PAINT_DARK * 1.4, 0.02)
		for s: float in [-1, 1]:
			if z % 2 == 0: b.box(Kit.worn(), Kit.at(x + s * 0.71, 0.75, 10.5 + z), Vector3(0.09, 1.5, 0.12), Kit.PAINT_DARK * 1.4, 0.02)
	_wall(b, Vector3(-6.95, 0, 64), Vector3(-6.95, 0, 10), 1.55, 1.4, Kit.PAINT_DARK * 1.5, [[43.0, 1.2, 1.25]])
	_wall(b, Vector3(-5.45, 0, 10), Vector3(-5.45, 0, 64), 1.55, 1.4, Kit.PAINT_DARK * 1.5, [[46.0, 1.1, 1.1]])
	_wall(b, Vector3(-6.95, 0, 10), Vector3(-5.45, 0, 10), 1.55, 1.4, Kit.PAINT_DARK); _wall(b, Vector3(-5.45, 0, 64), Vector3(-6.95, 0, 64), 1.55, 1.4, Kit.PAINT_DARK)
	b.box(Kit.painted(), Kit.at(x, 1.66, 37), Vector3(1.6, 0.05, 54), Kit.BLACK, 0.0, 0.0); _block(Vector3(x, 1.75, 37), Vector3(1.6, 0.2, 54))
	Kit.pipe_run(b, Vector3(-6.9, 1.12, 10.2), Vector3(-6.9, 1.12, 63.8), Vector3.UP, [0.035, 0.05, 0.03], [Kit.COPPER, Kit.PAINT_PALE, Kit.RED])
	for k in 27: Kit.cables(b, Vector3(x + _rng.randf_range(-0.4, 0.4), 1.48, 10.4 + k * 2), Vector3(x + _rng.randf_range(-0.4, 0.4), 1.48, 12.4 + k * 2), 3, _rng.randf_range(0.04, 0.2), _rng)
	n.add_child(b.build("LaneMesh"))
	for z in range(14, 64, 10): _lamp("veins", n, Vector3(x, 1.44, z), Vector3(0.03, 0.02, 0.3), Color(1, 0.55, 0.25), 0.5, 4.5, false, absf(z - 21) * 0.04)
	n.add_child(Look.air(Vector3(x, 0.75, 37), Vector3(1.5, 1.5, 54), 0.04))


# --- Main Street -------------------------------------------------------------

func _street() -> void:
	for k in 14:
		var n := _node("Street%d" % k); var b := Batch.new(); var z := k * 10.0
		_floor(b, Rect2(-4.5, z, 4.5, 10), 1.5); _floor(b, Rect2(0, z, 4.5, 10), 1.5, 0.0, Kit.painted(), Kit.PAINT_DARK * 0.8)
		_wall(b, Vector3(-4.5, 0, z + 10), Vector3(-4.5, 0, z), 7.0, 0.36, Kit.PAINT, [[4.0, 1.1, 1.1]] if k == 5 else [])
		_wall(b, Vector3(4.5, 0, z), Vector3(4.5, 0, z + 10), 7.0, 0.36, Kit.PAINT, [[9.27, 1.5, 2.75]] if k == 7 else ([] if k != 8 else [[0.73, 1.5, 2.75]]))
		_roof(b, Rect2(-4.5, z, 9, 10), 7.0, 0.34)
		# Ribs as thick as a person, every ten metres, and rails for the tram.
		b.box(Kit.worn(), Kit.at(0, 6.7, z + 0.4), Vector3(9, 0.7, 0.6), Kit.PAINT * 0.85, 0.06)
		for s: float in [-1, 1]:
			# The annex doorway stands where a rib would; carry it over on a lintel.
			var over := k == 8 and s > 0
			b.box(Kit.worn(), Kit.at(s * 4.25, 3.5 if not over else 5.0, z + 0.4), Vector3(0.55, 7 if not over else 4, 0.6), Kit.PAINT * 0.85, 0.06)
			b.box(Kit.worn(), Kit.at(s * 3.5, 6.05, z + 0.4, 0, 0, s * 45), Vector3(0.5, 2.0, 0.55), Kit.PAINT * 0.8, 0.06)
			b.box(Kit.bare(), Kit.at(2.0 + s * 0.8, 0.05, z + 5), Vector3(0.1, 0.1, 10), Kit.STEEL, 0.02)
			if not over: _block(Vector3(s * 4.25, 3.5, z + 0.4), Vector3(0.55, 7, 0.6))
		b.box(Kit.painted(), Kit.at(-0.2, 0.012, z + 5), Vector3(0.14, 0.012, 9.6), Kit.PAINT_WARN, 0.002)
		Kit.pipe_run(b, Vector3(-4.35, 4.6, z + 0.7), Vector3(-4.35, 4.6, z + 10), Vector3.UP, [0.16, 0.09, 0.22, 0.06], [Kit.PAINT_PALE, Kit.COPPER, Kit.STEEL, Kit.RED])
		Kit.pipe_run(b, Vector3(4.35, 5.0, z + 0.7), Vector3(4.35, 5.0, z + 10), Vector3.UP, [0.3, 0.1], [Kit.STEEL, Kit.PAINT_WARN * 0.8])
		for c in 5: Kit.cables(b, Vector3(_rng.randf_range(-3, 3), 6.8, z + 0.6), Vector3(_rng.randf_range(-3, 3), 6.8, z + 10), 4, _rng.randf_range(0.1, 0.7), _rng)
		# Benches, bins and planters that nobody has watered.
		if k in [1, 3, 9, 12]:
			b.box(Kit.worn(), Kit.at(-3.95, 0.45, z + 4), Vector3(0.6, 0.08, 2.4), Color(0.3, 0.17, 0.09), 0.02); b.box(Kit.bare(), Kit.at(-3.95, 0.2, z + 4), Vector3(0.4, 0.4, 1.6), Kit.STEEL * 0.6, 0.02)
			b.box(Kit.painted(), Kit.at(-3.9, 0.35, z + 6.6), Vector3(0.8, 0.7, 1.4), Kit.PAINT_PALE, 0.04); b.box(Kit.surface("moon_01") if false else Kit.leather(), Kit.at(-3.9, 0.68, z + 6.6), Vector3(0.66, 0.06, 1.26), Color(0.09, 0.06, 0.04), 0.02)
			for t in 14: b.pipe(Kit.rubber(), PackedVector3Array([Vector3(-3.9 + _rng.randf_range(-0.25, 0.25), 0.7, z + 6.1 + _rng.randf()), Vector3(-3.9 + _rng.randf_range(-0.35, 0.35), _rng.randf_range(0.85, 1.25), z + 6.0 + _rng.randf_range(0, 1.2))]), 0.008, Color(0.2, 0.14, 0.06), 5)
		n.add_child(b.build("StreetMesh"))
		_sign(n, "%d" % (k + 1), Transform3D(Basis(Vector3.UP, PI / 2), Vector3(-3.94, 2.6, z + 0.4)), 0.5, Color(0.85, 0.5, 0.12))
		for s: float in [-1.7, 1.7]: _lamp("street", n, Vector3(s, 6.6, z + 5.4), Vector3(0.16, 0.05, 3.4), Color(1.0, 0.9, 0.74), 3.0, 11.5, s < 0 and k % 2 == 0, absf(z - 73) * 0.03 + 0.2)
		n.add_child(Look.air(Vector3(0, 3.5, z + 5), Vector3(9, 7, 10), 0.012))
	var n := _node("StreetEnds"); var b := Batch.new()
	# Forward: the way to where the people lived. Shut, and not by accident.
	_wall(b, Vector3(-4.5, 0, 0), Vector3(4.5, 0, 0), 7.0, 0.5, Kit.PAINT_WARN * 0.6)
	for y: float in [1.2, 3.4, 5.6]: b.box(Kit.worn(), Kit.at(0, y, 0.12), Vector3(8.6, 0.4, 0.3), Kit.PAINT_DARK * 1.4, 0.05)
	b.cyl(Kit.bare(), Kit.at(0, 3.4, 0.3, 0, 90), 1.3, 0.25, Kit.STEEL, 32, 0.04); b.cyl(Kit.worn(), Kit.at(0, 3.4, 0.45, 0, 90), 0.5, 0.2, Kit.RED, 24, 0.03)
	_wall(b, Vector3(4.5, 0, 140), Vector3(-4.5, 0, 140), 7.0, 0.5, Kit.PAINT_WARN * 0.5, [[4.5, 5.0, 4.2]])
	n.add_child(b.build("Ends"))
	_sign(n, "HEAD\nCREW ONLY", Kit.at(0, 5.0, 0.32), 0.5); _sign(n, "SEALED FROM THIS SIDE", Kit.at(0, 1.85, 0.3), 0.26, Color(0.8, 0.14, 0.08))
	_sign(n, "CRUSHER HALL", Kit.at(0, 5.1, 139.9, 180), 0.55); _sign(n, "WORKS ANNEX 4", Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(4.42, 3.2, 80)), 0.34)
	_tram(n)


## The tram, stopped between platforms with its doors open.
func _tram(n: Node3D) -> void:
	var b := Batch.new(); var c := Vector3(2.0, 0, 62)
	b.box(Kit.worn(), Kit.at(c.x, 0.45, c.z), Vector3(2.3, 0.5, 10), Kit.PAINT_DARK * 1.3, 0.08)
	for s: float in [-1, 1]:
		for k in 5:
			if s < 0 and k == 2: continue
			b.box(Kit.painted(), Kit.at(c.x + s * 1.12, 1.15, c.z - 4 + k * 2), Vector3(0.08, 0.9, 1.9), Color(0.5, 0.33, 0.12), 0.03); b.box(Kit.worn(), Kit.at(c.x + s * 1.12, 2.0, c.z - 4.95 + k * 2), Vector3(0.1, 0.9, 0.14), Kit.PAINT_DARK * 1.5, 0.02)
			b.box(Kit.leather(), Kit.at(c.x + s * 0.75, 0.98, c.z - 4 + k * 2), Vector3(0.5, 0.12, 1.5), Color(0.24, 0.12, 0.07), 0.04, 0.1); b.box(Kit.leather(), Kit.at(c.x + s * 1.0, 1.3, c.z - 4 + k * 2), Vector3(0.1, 0.5, 1.5), Color(0.24, 0.12, 0.07), 0.04, 0.1)
	b.box(Kit.painted(), Kit.at(c.x, 2.55, c.z), Vector3(2.4, 0.16, 10.1), Kit.PAINT_PALE * 0.9, 0.06)
	for e: float in [-1, 1]: b.box(Kit.painted(), Kit.at(c.x, 1.0, c.z + e * 4.98), Vector3(2.3, 1.1, 0.1), Color(0.5, 0.33, 0.12), 0.04)
	for k in 6: b.cyl(Kit.bare(), Kit.at(c.x, 2.3, c.z - 4 + k * 1.6, 90), 0.012, 0.5, Kit.STEEL, 6)
	n.add_child(b.build("Tram")); _block(Vector3(c.x, 1.3, c.z), Vector3(2.5, 2.6, 10.2))


# --- Annex 4 -----------------------------------------------------------------

func _room(n: Node3D, id: String, gaps: Dictionary, density := 0.7, floor_mat: Material = null) -> Batch:
	var r: Array = WorksMap.ROOMS[id]; var b := Batch.new(); var high: float = r[5]; var a := Vector3(r[1], 0, r[2]); var c := Vector3(r[3], 0, r[4])
	_floor(b, Rect2(a.x, a.z, c.x - a.x, c.z - a.z), 1.2, 0.0, floor_mat); _roof(b, Rect2(a.x, a.z, c.x - a.x, c.z - a.z), high, density)
	_wall(b, a, Vector3(c.x, 0, a.z), high, density, Kit.PAINT, gaps.get("n", [])); _wall(b, Vector3(c.x, 0, a.z), c, high, density, Kit.PAINT, gaps.get("e", []))
	_wall(b, c, Vector3(a.x, 0, c.z), high, density, Kit.PAINT, gaps.get("s", [])); _wall(b, Vector3(a.x, 0, c.z), a, high, density, Kit.PAINT, gaps.get("w", []))
	n.add_child(Look.air((a + c) / 2 + Vector3(0, high / 2, 0), Vector3(c.x - a.x, high, c.z - a.z), 0.02))
	return b


func _annex() -> void:
	var n := _node("Spur")
	# Openings off the passage: plant and pumps to one side, workshop and mess to the other.
	var b := _room(n, "spur", {"n": [[8.2, 2.4, 2.4], [19.2, 2.4, 2.4]], "s": [[6.0, 1.6, 2.2], [17.0, 2.4, 2.4]], "w": [[1.5, 2.9, 2.75]], "e": [[1.5, 2.9, 2.85]]}, 0.9)
	for x in range(6, 30, 3): b.box(Kit.worn(), Kit.at(x, 2.8, 80), Vector3(0.2, 0.2, 3), Kit.PAINT * 0.8, 0.03)
	Kit.pipe_run(b, Vector3(5, 2.45, 78.62), Vector3(29.8, 2.45, 78.62), Vector3.UP, [0.05, 0.08, 0.04], [Kit.COPPER, Kit.PAINT_PALE, Kit.RED])
	n.add_child(b.build("SpurMesh"))
	for k in 5: _lamp("annex", n, Vector3(7.5 + k * 5, 2.75, 80), Vector3(1.2, 0.03, 0.08), Color(0.82, 0.93, 1.0), 1.1, 6.0, k % 2 == 0, k * 0.35)
	_shop(); _plant(); _mess(); _pumps()
	n = _node("Nest"); b = _room(n, "nest", {"w": [[3.0, 2.9, 2.75]]}, 1.0)
	for k in 9: Kit.cables(b, Vector3(31 + k * 0.5, 2.75, 77.3), Vector3(31.4 + k * 0.4, 2.7, 82.7), 4, _rng.randf_range(0.1, 0.6), _rng)
	n.add_child(b.build("NestMesh")); _lamp("annex", n, Vector3(33, 2.65, 80), Vector3(0.08, 0.03, 1.2), Color(0.82, 0.93, 1.0), 1.0, 6.0, true, 2.0)


func _shop() -> void:
	var n := _node("Shop"); var b := _room(n, "shop", {"n": [[5.0, 2.4, 2.4]]}, 0.75)
	# Openings face the passage at x 11.6 to 14. Keep the benches along the far walls.
	for k in 3:
		var x := 9.6 + k * 0.0; var z := 84.4 + k * 1.75
		b.box(Kit.worn(), Kit.at(17.45, 0.86, z), Vector3(0.95, 0.07, 1.6), Kit.PAINT, 0.02); b.box(Kit.bare(), Kit.at(17.6, 0.42, z), Vector3(0.6, 0.84, 1.4), Kit.PAINT_DARK * 1.3, 0.03); _block(Vector3(17.5, 0.5, z), Vector3(1.0, 1.0, 1.7))
		b.box(Kit.worn(), Kit.at(17.92, 1.75, z), Vector3(0.1, 1.2, 1.5), Kit.PAINT_DARK * 1.4, 0.02)
		for t in 7: b.box(Kit.bare(), Kit.at(17.84, 1.4 + _rng.randf() * 0.7, z - 0.6 + t * 0.2, 0, 0, _rng.randf_range(-20, 20)), Vector3(0.03, _rng.randf_range(0.15, 0.4), 0.04), Kit.STEEL, 0.006)
	for p: Array in [["Drill_01", 17.4, 84.2, 70], ["crowbar_01", 17.3, 86.0, 20], ["retro_multimeter", 17.5, 87.7, 200], ["metal_toolbox", 17.45, 85.7, 250]]: n.add_child(Kit.model(p[0], Kit.at(p[1], 0.9, p[2], p[3])))
	b.box(Kit.bare(), Kit.at(13, 3.6, 86.8), Vector3(9.6, 0.26, 0.2), Kit.PAINT_WARN * 0.8, 0.03); b.box(Kit.worn(), Kit.at(11.4, 3.3, 86.8), Vector3(0.6, 0.4, 0.5), Kit.PAINT_DARK * 1.6, 0.04); b.cyl(Kit.bare(), Kit.at(11.4, 2.5, 86.8), 0.015, 1.3, Kit.STEEL, 6); b.box(Kit.bare(), Kit.at(11.4, 1.8, 86.8), Vector3(0.18, 0.24, 0.1), Kit.STEEL, 0.03)
	n.add_child(b.build("ShopMesh")); _sign(n, "WORKSHOP", Kit.at(12.8, 2.62, 81.44, 180), 0.2)
	for z: float in [84.5, 89.0]: _lamp("annex", n, Vector3(13, 3.85, z), Vector3(1.6, 0.04, 0.12), Color(0.9, 0.95, 1.0), 1.9, 8.0, true, 1.0)


func _plant() -> void:
	var n := _node("Plant"); var b := _room(n, "plant", {"s": [[5.0, 2.4, 2.4]]}, 0.7)
	for s: float in [-1, 1]: Kit.pipe_run(b, Vector3(13 + s * 4.8, 1.4, 67.3), Vector3(13 + s * 4.8, 1.4, 78), Vector3.UP, [0.14, 0.09, 0.2], [Kit.PAINT_PALE, Kit.RED, Kit.STEEL])
	b.pipe(Kit.bare(), PackedVector3Array([Vector3(13, 2.0, 69), Vector3(13, 3.6, 69), Vector3(13, 3.6, 67.3)]), 0.24, Kit.PAINT_PALE, 14)
	n.add_child(b.build("PlantMesh")); _sign(n, "PLANT", Kit.at(13, 2.62, 78.56), 0.2)
	for x: float in [10.5, 15.5]: _lamp("annex", n, Vector3(x, 3.85, 73), Vector3(0.12, 0.04, 1.6), Color(1.0, 0.85, 0.66), 1.7, 8.0, x < 13, 1.2)


func _mess() -> void:
	# Warm, worn, and made for people. Everything is a little too high for you.
	var n := _node("Mess"); var b := _room(n, "mess", {"n": [[4.0, 1.6, 2.2]]}, 0.6, Kit.surface("concrete_floor_painted", 1.6, 0.0))
	var wood := Color(0.33, 0.19, 0.1)
	for t in 2:
		var x := 23.4 + t * 3.4; b.box(Kit.leather(), Kit.at(x, 0.76, 86.6), Vector3(1.1, 0.07, 2.8), wood, 0.025, 0.2); b.box(Kit.bare(), Kit.at(x, 0.38, 86.6), Vector3(0.2, 0.72, 0.6), Kit.STEEL * 0.7, 0.03); _block(Vector3(x, 0.4, 86.6), Vector3(1.1, 0.8, 2.8))
		for s: float in [-1, 1]:
			b.box(Kit.leather(), Kit.at(x + s * 0.95, 0.46, 86.6), Vector3(0.45, 0.08, 2.6), Color(0.28, 0.1, 0.06), 0.03, 0.1); b.box(Kit.bare(), Kit.at(x + s * 0.95, 0.22, 86.6), Vector3(0.12, 0.42, 2.0), Kit.STEEL * 0.7, 0.02)
			for k in 4: # fourteen places laid, then one more
				b.cyl(Kit.painted(), Kit.at(x + s * 0.34, 0.805, 85.6 + k * 0.68), 0.11, 0.015, Color(0.7, 0.68, 0.62), 18, 0.004); b.cyl(Kit.painted(), Kit.at(x + s * 0.16, 0.84, 85.75 + k * 0.68), 0.035, 0.09, [Color(0.5, 0.12, 0.08), Color(0.15, 0.25, 0.3), Color(0.6, 0.55, 0.4)][_rng.randi() % 3], 12, 0.004)
	b.box(Kit.painted(), Kit.at(24.5, 0.5, 89.65), Vector3(6.4, 1.0, 0.65), Kit.PAINT_PALE, 0.03); b.box(Kit.leather(), Kit.at(24.5, 1.02, 89.62), Vector3(6.5, 0.05, 0.72), wood, 0.02, 0.2); _block(Vector3(24.5, 0.5, 89.65), Vector3(6.5, 1.0, 0.7))
	b.box(Kit.painted(), Kit.at(24.5, 2.0, 89.78), Vector3(6.4, 0.7, 0.4), Kit.PAINT_PALE * 0.9, 0.03)
	for k in 13: b.box(Kit.painted(), Kit.at(28.93, 1.5 + _rng.randf_range(-0.3, 0.35), 83.2 + k * 0.33, 0, 0, _rng.randf_range(-7, 7)), Vector3(0.012, _rng.randf_range(0.14, 0.3), _rng.randf_range(0.12, 0.24)), Color(0.75, 0.72, 0.62) * _rng.randf_range(0.7, 1.0), 0.001, 0.0)
	n.add_child(b.build("MessMesh")); _sign(n, "MESS   DECK CREW 14", Kit.at(24.0, 2.42, 81.44, 180), 0.16)
	for x: float in [23.4, 26.8]: _lamp("annex", n, Vector3(x, 2.35, 86.6), Vector3(0.3, 0.05, 0.3), Color(1.0, 0.66, 0.34), 1.5, 5.5, true, 1.6)


func _pumps() -> void:
	var n := _node("Pumps"); var b := _room(n, "pumps", {"s": [[6.0, 2.4, 2.4]]}, 0.55)
	# The coolant main runs high on the far wall. It has split where only a climber can go.
	b.pipe(Kit.worn(), PackedVector3Array([Vector3(29.5, 0.6, 77.8), Vector3(29.5, 4.4, 77.0), Vector3(29.5, 4.4, 66), Vector3(25.5, 4.4, 65.6), Vector3(25.5, 1.4, 65.8)]), 0.34, Kit.PAINT_PALE, 18)
	for z in range(67, 78, 2): b.flange(Kit.bare(), Vector3(29.5, 4.4, z), Vector3.BACK, 0.34, Kit.STEEL)
	b.box(Kit.painted(), Kit.at(29.2, 4.4, 70), Vector3(0.08, 0.3, 0.9), Color(0.02, 0.02, 0.02), 0.02, 0.0)
	for k in 8: b.box(Kit.bare(), Kit.at(29.86, 0.5 + k * 0.5, 70.9), Vector3(0.1, 0.05, 0.4), Kit.STEEL, 0.01)
	Kit.pipe_run(b, Vector3(20.15, 2, 65.3), Vector3(20.15, 2, 78), Vector3.UP, [0.2, 0.28, 0.12], [Kit.STEEL, Kit.PAINT, Kit.RED])
	n.add_child(b.build("PumpMesh")); _sign(n, "PUMPS", Kit.at(24.0, 2.62, 78.56), 0.2)
	for z: float in [69.0, 74.5]: _lamp("annex", n, Vector3(25, 6.3, z), Vector3(1.6, 0.05, 0.14), Color(0.8, 0.94, 1.0), 2.4, 10.0, z < 70, 1.8)
	_spray = _particles(Color(0.75, 0.88, 0.95), 0.022, 700, 1.1, 2.0, 6.5, 16.0, -6.0); _spray.position = Vector3(29.1, 4.4, 70); _spray.rotation.y = PI / 2; n.add_child(_spray)


func _particles(col: Color, size: float, amount: int, life: float, slow: float, fast: float, spread: float, gravity := -3.0) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3(0, 0, -1); m.spread = spread; m.initial_velocity_min = slow; m.initial_velocity_max = fast; m.gravity = Vector3(0, gravity, 0); m.scale_min = 0.4; m.scale_max = 1.5
	p.process_material = m; p.amount = amount; p.lifetime = life; p.visibility_aabb = AABB(Vector3.ONE * -30, Vector3.ONE * 60)
	var bit := BoxMesh.new(); bit.size = Vector3.ONE * size; var bm := StandardMaterial3D.new(); bm.albedo_color = col; bm.roughness = 0.5; bit.material = bm; p.draw_pass_1 = bit; p.emitting = false; return p


# --- the crusher hall --------------------------------------------------------

func _hall() -> void:
	var n := _node("Hall"); var b := Batch.new(); var c := Vector3(0, -25, 192)
	# The shell: walls thirty metres off, ribbed like the inside of an animal.
	for s: float in [-1, 1]:
		var x := Vector3(0, 0, s); var xf := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), Vector3(s * 30, -38, 146 if s > 0 else 266)); Kit.panels(b, xf, 120, 74, _rng, Kit.PAINT * 0.8, 0.13)
	Kit.panels(b, Transform3D(Basis(Vector3.LEFT, Vector3.UP, Vector3.FORWARD), Vector3(30, -38, 266)), 60, 74, _rng, Kit.PAINT * 0.7, 0.13)
	for part: Array in [[-30.0, 27.5], [2.5, 27.5]]: Kit.panels(b, Transform3D(Basis(), Vector3(part[0], 0, 146)), part[1], 36, _rng, Kit.PAINT * 0.8, 0.16); _block(Vector3(part[0] + part[1] / 2, 4, 145.8), Vector3(part[1], 8, 0.4))
	Kit.panels(b, Transform3D(Basis(), Vector3(-2.5, 4.2, 146)), 5, 31.8, _rng, Kit.PAINT * 0.8, 0.16); Kit.panels(b, Transform3D(Basis(), Vector3(-30, -38, 158)), 60, 37.6, _rng, Kit.PAINT_DARK * 1.4, 0.2)
	Kit.panels(b, Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(-30, 36, 146)), 60, 120, _rng, Kit.PAINT_DARK, 0.11); Kit.panels(b, Transform3D(Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP), Vector3(-30, -38, 266)), 60, 120, _rng, Kit.PAINT_DARK, 0.13)
	for k in 9:
		var z := 152.0 + k * 13.5
		for s: float in [-1, 1]: b.box(Kit.worn(), Kit.at(s * 29.2, -1, z), Vector3(1.6, 74, 1.8), Kit.PAINT * 0.75, 0.2); b.box(Kit.worn(), Kit.at(s * 24, 32.4, z, 0, 0, s * 45), Vector3(1.4, 14, 1.6), Kit.PAINT * 0.75, 0.18)
		b.box(Kit.worn(), Kit.at(0, 34.8, z), Vector3(60, 1.8, 1.8), Kit.PAINT * 0.75, 0.2)
	for s: float in [-1, 1]:
		for k in 3: b.pipe(Kit.bare(), PackedVector3Array([Vector3(s * (26.5 - k * 0.0), 16 + k * 2.4, 148), Vector3(s * 26.5, 16 + k * 2.4, 264)]), 0.7 - k * 0.15, [Kit.PAINT_PALE, Kit.COPPER, Kit.STEEL][k], 18)
	n.add_child(b.build("Shell")); b = Batch.new()
	# The gallery, and the catwalk that no longer goes all the way.
	_floor(b, Rect2(-14, 146, 28, 12), 1.5); _floor(b, Rect2(-29, 148, 15, 4), 1.3, 0.0, Kit.bare(), Kit.STEEL * 0.6); _floor(b, Rect2(-29, 152, 4, 52), 1.3, 0.0, Kit.bare(), Kit.STEEL * 0.6); _floor(b, Rect2(-29, 216, 19, 16), 1.5, 0.0, Kit.bare(), Kit.STEEL * 0.6)
	_floor(b, Rect2(-2.6, 140, 5.2, 6.2), 1.3); for s: float in [-1, 1]: _wall(b, Vector3(s * 2.6, 0, 140 if s > 0 else 146), Vector3(s * 2.6, 0, 146 if s > 0 else 140), 4.3, 0.6)
	_roof(b, Rect2(-2.6, 140, 5.2, 6), 4.3, 0.6)
	for rail: Array in [[Vector3(-14, 0, 157.9), Vector3(14, 0, 157.9)], [Vector3(14, 0, 157.9), Vector3(14, 0, 146.2)], [Vector3(-14, 0, 152.1), Vector3(-14, 0, 157.9)], [Vector3(-14, 0, 152.1), Vector3(-25, 0, 152.1)], [Vector3(-25, 0, 152.1), Vector3(-25, 0, 187)], [Vector3(-25, 0, 193), Vector3(-25, 0, 203.6)], [Vector3(-10, 0, 216), Vector3(-10, 0, 232)], [Vector3(-29, 0, 148.1), Vector3(-14, 0, 148.1)]]: _rail(b, rail[0], rail[1])
	_block(Vector3(-27, 0.6, 204.1), Vector3(4, 1.2, 0.2)); _block(Vector3(-24.95, 0.6, 190), Vector3(0.15, 1.2, 6.2)); _block(Vector3(-29.1, 1, 176), Vector3(0.2, 2, 56))
	# Its torn end hangs toward the pit.
	b.box(Kit.bare(), Kit.at(-27, -1.3, 206, 0, 38), Vector3(3.8, 0.12, 4), Kit.STEEL * 0.6, 0.03); b.box(Kit.bare(), Kit.at(-26.4, -4.8, 214, 14, -52), Vector3(3.6, 0.12, 5), Kit.STEEL * 0.6, 0.03)
	for k in 14: b.box(Kit.worn(), Kit.at(-27 + _rng.randf_range(-2, 2), -37.2, 207 + _rng.randf_range(-4, 6), _rng.randf() * 360, _rng.randf_range(-25, 25)), Vector3(_rng.randf_range(0.6, 3), 0.15, _rng.randf_range(0.6, 3)), Kit.PAINT, 0.03)
	for z in range(152, 232, 8): b.box(Kit.worn(), Kit.at(-27, -19.2, z), Vector3(0.6, 37.6, 0.6), Kit.PAINT * 0.7, 0.06)
	for x: float in [-12, -4, 4, 12]: b.box(Kit.worn(), Kit.at(x, -19.2, 156), Vector3(0.8, 37.6, 0.8), Kit.PAINT * 0.7, 0.08)
	n.add_child(b.build("Gallery")); _crusher(n, c)
	_sign(n, "PRIMARY CRUSHER\n400 T / HOUR", Transform3D(Basis(Vector3.UP, PI), Vector3(0, 27, 264.5)), 3.4, Color(0.75, 0.42, 0.1)); _sign(n, "THROAT", Transform3D(Basis(Vector3.UP, PI / 2), Vector3(-29.0, 12, 192)), 4.5, Color(0.75, 0.42, 0.1))
	for k in 5:
		for s: float in [-1, 1]:
			_lamp("crusher", n, Vector3(s * 14, 33.4, 158 + k * 22), Vector3(1.0, 0.3, 4.5), Color(1.0, 0.88, 0.7), 22.0, 74.0, k == 1, 0.6 + k * 0.7)
	_lamp("crusher", n, Vector3(0, 4.1, 143), Vector3(1.6, 0.04, 0.12), Color(0.9, 0.95, 1), 1.4, 7.0, false, 0.1); _lamp("crusher", n, Vector3(6, 6.5, 147.2), Vector3(3, 0.06, 0.16), Color(0.9, 0.95, 1), 2.2, 12.0, true, 0.3); _lamp("crusher", n, Vector3(-9, 6.5, 147.2), Vector3(3, 0.06, 0.16), Color(0.9, 0.95, 1), 2.2, 12.0, false, 0.4)
	n.add_child(Look.air(Vector3(0, -1, 206), Vector3(60, 74, 120), 0.005))
	for s: float in [-1, 1]:
		var l := OmniLight3D.new(); l.position = c + Vector3(s * 17, 10, -12); l.light_color = Color(1, 0.45, 0.08); l.omni_range = 40; l.light_energy = 0.0; n.add_child(l); _strobe.append(l)


## Dark asteroid stone, a good deal darker than the moon rock it was scanned from.
func _stone(metres: float) -> Material:
	var m := Kit.surface("moon_meteor_01", metres, 0.0, 1.0, 1.6, false).duplicate() as StandardMaterial3D; m.albedo_color = Color(0.62, 0.55, 0.48); return m


func _rail(b: Batch, from: Vector3, to: Vector3) -> void:
	var along := (to - from).normalized(); var long := from.distance_to(to)
	for y: float in [0.55, 1.1]: b.pipe(Kit.bare(), PackedVector3Array([from + Vector3(0, y, 0), to + Vector3(0, y, 0)]), 0.028, Kit.PAINT_WARN * 0.8, 8)
	for k in int(long / 1.6) + 1: b.box(Kit.worn(), Transform3D(Basis(), from + along * minf(k * 1.6, long) + Vector3(0, 0.55, 0)), Vector3(0.05, 1.1, 0.05), Kit.PAINT_WARN * 0.7, 0.01)
	_block((from + to) / 2 + Vector3(0, 0.6, 0), Vector3(absf(along.x) * long + 0.1, 1.2, absf(along.z) * long + 0.1))


## Two plates the height of a building, closing on whatever is brought to them.
func _crusher(n: Node3D, c: Vector3) -> void:
	var b := Batch.new()
	for s: float in [-1, 1]:
		b.box(Kit.worn(), Kit.at(s * 15.5, c.y + 2, c.z), Vector3(3, 28, 15), Kit.PAINT_WARN * 0.5, 0.3)
		for k in 4: b.box(Kit.worn(), Kit.at(s * 17.3, c.y - 8 + k * 6.5, c.z), Vector3(1.2, 1.4, 16), Kit.PAINT_DARK * 1.5, 0.15)
	b.box(Kit.worn(), Kit.at(0, c.y - 11.4, c.z), Vector3(34, 1.6, 20), Kit.PAINT_DARK * 1.4, 0.2); b.box(Kit.worn(), Kit.at(0, c.y + 17.2, c.z - 9), Vector3(34, 2.4, 2), Kit.PAINT_WARN * 0.45, 0.2)
	b.extrude(Kit.bare(), Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3(14, 0, c.z)), PackedVector2Array([Vector2(26, 0), Vector2(8, -13), Vector2(8, -14.4), Vector2(26, -1.6)]), 0, 28, Kit.STEEL * 0.6)
	# The chute the wedged slab has jammed, from the catwalk down to the jaws.
	b.extrude(Kit.bare(), Transform3D(Basis(), Vector3(0, 0, 192)), PackedVector2Array([Vector2(-24, -0.4), Vector2(-14, -11.6), Vector2(-14, -12.6), Vector2(-24, -1.4)]), -6, 6, Kit.STEEL * 0.6)
	b.box(Kit.rubber(), Kit.at(0, -36.6, 176), Vector3(9, 0.4, 32), Kit.BLACK * 1.4, 0.05)
	for k in 9: b.cyl(Kit.bare(), Kit.at(0, -36.9, 161.5 + k * 3.7, 0, 0, 90), 0.4, 9.6, Kit.STEEL * 0.7, 14)
	n.add_child(b.build("CrusherFrame"))
	for side: float in [-1, 1]:
		var jaw := Node3D.new(); jaw.position = Vector3(0, c.y + 14, c.z + side * 5.2); var j := Batch.new()
		j.box(Kit.bare(), Kit.at(0, -12, 0), Vector3(27.6, 25, 2.2), Kit.STEEL * 0.55, 0.25)
		for k in 14: j.extrude(Kit.bare(), Transform3D(Basis(Vector3.RIGHT, Vector3.BACK * -side, Vector3.UP * side), Vector3(-13 + k * 2, -12, 0)), PackedVector2Array([Vector2(-0.95, 1.0), Vector2(0, 1.9), Vector2(0.95, 1.0)]), -12, 12, Kit.STEEL * 0.8)
		for k in 5: j.box(Kit.worn(), Kit.at(-11 + k * 5.5, -12, side * 1.6), Vector3(0.9, 24, 1.4), Kit.PAINT_WARN * 0.5, 0.15)
		jaw.add_child(j.build("Jaw")); jaw.rotation.x = side * 0.17; n.add_child(jaw); _jaws.append(jaw)
		var wheel := Node3D.new(); wheel.position = Vector3(side * 19.6, c.y + 7, c.z); var w := Batch.new()
		w.cyl(Kit.worn(), Kit.at(0, 0, 0, 0, 0, 90), 1.3, 2.4, Kit.PAINT_DARK * 1.5, 24, 0.1)
		for k in 8: w.box(Kit.worn(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 8), Vector3.ZERO) * Kit.at(0, 3.4, 0), Vector3(0.8, 5.4, 0.9), Kit.PAINT_WARN * 0.6, 0.1)
		for k in 32: w.box(Kit.bare(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 32), Vector3.ZERO) * Kit.at(0, 6.3, 0), Vector3(1.6, 0.9, 1.32), Kit.STEEL * 0.8, 0.06)
		wheel.add_child(w.build("Flywheel")); n.add_child(wheel); _wheels.append(wheel)
	_slab = Node3D.new(); _slab.position = Vector3(0, c.y + 14, c.z); var rock := MeshInstance3D.new(); rock.mesh = RockView.mesh_of(2); rock.material_override = _stone(0.12); rock.scale = Vector3(11.5, 7.5, 6.0); _slab.add_child(rock)
	# Something in the slab that is not rock.
	var h := Batch.new(); h.box(Kit.worn(), Kit.at(1.6, 2.4, -5.2, 8, 22, -9), Vector3(7.4, 3.0, 0.4), Kit.PAINT, 0.05); h.box(Kit.worn(), Kit.at(-3.4, 0.9, -5.3, -12, 8, 21), Vector3(3.4, 2.0, 0.3), Kit.PAINT * 0.8, 0.05)
	for k in 5: h.pipe(Kit.bare(), PackedVector3Array([Vector3(4.6 + k * 0.3, 1.6, -5.2), Vector3(6 + k * 0.4, 0.4 - k * 0.2, -5.9), Vector3(6.5 + k * 0.3, -1.2, -5.4)]), 0.09, Kit.COPPER, 8)
	_secret = Node3D.new(); _slab.add_child(_secret); _secret.rotation.x = 0.95; _secret.position = Vector3(0, 1.6, 0.6); _secret.add_child(h.build("HullPiece")); _sign(_secret, "HARROW", Kit.at(1.5, 2.55, -5.46, 188, -22, 9), 1.5, Color(0.82, 0.78, 0.68)); n.add_child(_slab)
	_dust = _particles(Color(0.45, 0.4, 0.34), 0.35, 260, 2.6, 1.0, 9.0, 70.0, -7.0); _dust.position = Vector3(0, c.y + 3, c.z); n.add_child(_dust)


# --- things that can be worked on ----------------------------------------------

func _thing(id: String) -> void:
	var s: Dictionary = WorksMap.THINGS[id]; var at: Vector3 = s.at; var n := _node("T_" + id); n.position = at; var b := Batch.new(); var lamp := Vector3(0, 1.3, 0)
	match s.kind:
		"source", "generator":
			if id == "rtg":
				b.cyl(Kit.worn(), Kit.at(0, 0.45, 0), 0.26, 0.9, Kit.PAINT_WARN * 0.7, 20, 0.02)
				for k in 10: b.box(Kit.bare(), Transform3D(Basis(Vector3.UP, k * TAU / 10), Vector3(0, 0.45, 0)) * Kit.at(0.32, 0, 0), Vector3(0.14, 0.76, 0.02), Kit.STEEL, 0.004)
				b.cyl(Kit.glow(Color(0.35, 1, 0.6), 3.0), Kit.at(0, 0.93, 0), 0.12, 0.05, Color.WHITE, 16); lamp = Vector3(0, 1.0, 0); _solidify(n, Vector3(0.7, 0.95, 0.7))
			elif id == "tram_pack": b.box(Kit.worn(), Kit.at(0, 0.6, 0), Vector3(0.5, 1.0, 0.9), Kit.PAINT_DARK * 1.5, 0.05); b.cyl(Kit.glow(Color(0.35, 0.8, 1), 2.0), Kit.at(-0.26, 0.75, 0, 0, 0, 90), 0.09, 0.03, Color.WHITE, 16); lamp = Vector3(-0.1, 1.15, 0); _solidify(n, Vector3(0.6, 1.1, 1.0))
			elif id == "cart":
				b.box(Kit.worn(), Kit.at(0, 0.35, 0), Vector3(1.0, 0.12, 1.7), Kit.PAINT_WARN * 0.8, 0.03)
				for x: float in [-0.45, 0.45]:
					for z: float in [-0.6, 0.6]: b.cyl(Kit.rubber(), Kit.at(x, 0.2, z, 0, 0, 90), 0.2, 0.12, Kit.BLACK, 18, 0.02)
				var xf := Kit.at(0, 0.41, 0, 90); xf.basis = xf.basis.scaled(Vector3.ONE * 1.5); n.add_child(Kit.model("portable_generator", xf)); _solidify(n, Vector3(1.1, 1.3, 1.8)); lamp = Vector3(0, 1.4, 0.7)
			else:
				b.box(Kit.worn(), Kit.at(0, 0.2, 0), Vector3(3.4, 0.4, 2.0), Kit.PAINT_DARK * 1.4, 0.06); b.cyl(Kit.worn(), Kit.at(0.4, 1.15, 0, 0, 0, 90), 0.72, 2.2, Kit.PAINT * 0.9, 28, 0.05); b.cyl(Kit.bare(), Kit.at(-1.1, 1.1, 0, 0, 0, 90), 0.5, 0.9, Kit.COPPER, 24, 0.03)
				for k in 8: b.box(Kit.bare(), Kit.at(-0.5 + k * 0.26, 1.15, 0), Vector3(0.06, 1.62, 1.62), Kit.PAINT_DARK * 1.4, 0.02)
				_solidify(n, Vector3(3.4, 2.0, 2.0)); lamp = Vector3(-1.5, 1.9, 0.6)
		"junction", "relay":
			var yaw := _wall_yaw(at); b.box(Kit.worn(), Kit.at(0, 0.95, 0, yaw), Vector3(0.8, 1.2, 0.3), Kit.PAINT_WARN * 0.6 if s.kind == "junction" else Kit.PAINT * 0.9, 0.03); b.box(Kit.painted(), Kit.at(0, 0.95, 0, yaw) * Kit.at(0, 0, 0.16), Vector3(0.6, 0.9, 0.03), Kit.BLACK * 1.5, 0.01)
			Kit.controls(b, Kit.at(0, 0.8, 0, yaw) * Kit.at(0, 0, 0.18), 0.5, 0.4, _rng); lamp = Kit.at(0, 1.36, 0, yaw) * Vector3(0, 0, 0.17)
			if s.kind == "relay": b.pipe(Kit.bare(), PackedVector3Array([Vector3(0, 1.5, 0), Vector3(0, 2.5, 0)]), 0.02, Kit.STEEL, 8); b.cyl(Kit.painted(), Kit.at(0, 2.4, 0), 0.16, 0.03, Kit.PAINT_PALE, 18)
			else:
				for x: float in [-0.2, 0.0, 0.2]: b.cyl(Kit.bare(), Kit.at(0, 0.42, 0, yaw) * Kit.at(x, 0, 0.16, 0, 90), 0.06, 0.08, Kit.STEEL, 14, 0.01)
			_solidify(n, Vector3(0.7, 1.5, 0.7))
		"tank":
			var body := Kit.at(0, 0.7, 0) if id == "main_tank" else Kit.at(0, 0.62, 0, 0, 90)
			b.cyl(Kit.worn(), body, 0.42 if id == "main_tank" else 0.34, 1.4, Kit.RED * 1.1, 22, 0.05); b.pipe(Kit.rubber(), PackedVector3Array([Vector3(-0.3, 0.9, 0.2), Vector3(-0.6, 0.5, 0.3), Vector3(-0.55, 0.1, 0.5)]), 0.03, Kit.BLACK, 8, 0.1); lamp = Vector3(-0.2, 1.5, 0) if id == "main_tank" else Vector3(-0.2, 1.05, 0); _solidify(n, Vector3(0.9, 1.4, 0.9))
		"bench":
			b.box(Kit.worn(), Kit.at(0, 0.36 if id == "bench" else 0.45, 0), Vector3(1.6 if id == "bench" else 2.6, 0.72 if id == "bench" else 0.9, 0.8), Kit.PAINT_DARK * 1.4, 0.03); var top := 0.75 if id == "bench" else 0.93
			b.box(Kit.bare(), Kit.at(0, top, 0), Vector3(1.7 if id == "bench" else 2.7, 0.05, 0.9), Kit.STEEL, 0.01)
			for x: float in [-0.7, 0.7]: b.box(Kit.bare(), Kit.at(x, top + 0.45, -0.3), Vector3(0.07, 0.9, 0.07), Kit.STEEL, 0.01)
			b.box(Kit.worn(), Kit.at(0, top + 0.85, -0.25), Vector3(1.5, 0.12, 0.16), Kit.PAINT_WARN * 0.7, 0.02); b.box(Kit.painted(), Kit.at(0.2, top + 0.65, -0.2), Vector3(0.18, 0.34, 0.2), Kit.PAINT, 0.02); b.cyl(Kit.glow(Color(0.5, 0.85, 1), 3.0), Kit.at(0.2, top + 0.44, -0.2), 0.02, 0.08, Color.WHITE, 8)
			Kit.controls(b, Kit.at(-0.45, top + 0.05, 0.25, 0, -90), 0.5, 0.25, _rng); lamp = Vector3(0.6, top + 1.0, -0.25); _solidify(n, Vector3(1.7 if id == "bench" else 2.7, 1.4, 0.9))
		"cradle":
			var size := Vector3(1.8, 2.0, 0.3) if id != "canary_dock" else Vector3(0.6, 1.2, 0.3); var back := -0.9 if id == "hauler_dock" else 0.0
			b.box(Kit.worn(), Kit.at(back, size.y / 2, 0, _wall_yaw(at)), size, Kit.PAINT_DARK * 1.4, 0.05); lamp = Vector3(back, size.y + 0.1, 0)
			for x: float in [-0.45, 0.45]: b.box(Kit.bare(), Kit.at(back, size.y * 0.5, 0, _wall_yaw(at)) * Kit.at(x * size.x, 0, 0.4), Vector3(0.1, size.y * 0.9, 0.7), Kit.STEEL * 0.8, 0.02)
			_solidify(n, Vector3(0.5, 1.4, 0.5), Vector3(back, 0, 0))
		"load":
			for x: float in [-0.9, 0.9]: b.cyl(Kit.worn(), Kit.at(x, 0.95, 0, 0, 0, 90), 0.7, 0.9, Kit.PAINT * 0.9, 26, 0.05); b.cyl(Kit.bare(), Kit.at(x * 1.6, 0.95, 0, 0, 0, 90), 0.36, 0.5, Kit.COPPER, 20, 0.03)
			b.box(Kit.worn(), Kit.at(0, 0.15, 0), Vector3(3.6, 0.3, 1.6), Kit.PAINT_DARK * 1.4, 0.05); _solidify(n, Vector3(3.6, 1.7, 1.6)); lamp = Vector3(0, 1.75, 0.3)
		"crusher":
			b.box(Kit.worn(), Kit.at(0, 0.5, 0), Vector3(2.4, 1.0, 0.7), Kit.PAINT_WARN * 0.6, 0.05); b.box(Kit.worn(), Kit.at(0, 1.06, -0.05, 180, -30), Vector3(2.4, 0.7, 0.1), Kit.PAINT_DARK * 1.4, 0.03); Kit.controls(b, Kit.at(-0.6, 1.1, -0.1, 180, -30) * Kit.at(0, 0, 0.055), 0.9, 0.5, _rng); Kit.controls(b, Kit.at(0.6, 1.1, -0.1, 180, -30) * Kit.at(0, 0, 0.055), 0.9, 0.5, _rng); _solidify(n, Vector3(2.4, 1.2, 0.7)); lamp = Vector3(0, 1.4, 0.1)
		"door": _build_door(id, n, at); lamp = Vector3(-0.72 if id == "hatch" else (-0.35 if id == "annex_door" else 0.0), 1.35 if id == "hatch" else (3.0 if id == "annex_door" else 4.4), 0.0 if id != "hall_door" else -1.7)
		"force": _build_force(id, n); lamp = Vector3.INF
		"fix": lamp = Vector3.INF
	if not b._buffers.is_empty(): n.add_child(b.build("Body"))
	if lamp != Vector3.INF:
		var l := Batch.new(); l.box(Kit.glow(Color(1, 0.12, 0.05), 5.0), Transform3D(), Vector3(0.1, 0.05, 0.1), Color.WHITE, 0.01); var m := l.build("Lamp", false); m.position = lamp; n.add_child(m); _lamps[id] = m


func _solidify(n: Node3D, size: Vector3, off := Vector3.ZERO) -> void: _block(n.position + off + Vector3(0, size.y / 2, 0), size)


## Turn a wall box to face out of whichever wall it is nearest.
func _wall_yaw(at: Vector3) -> float:
	var r: Array = WorksMap.ROOMS.get(WorksMap.room_at(at), ["", at.x - 9, at.z - 9, at.x + 9, at.z, 0, ""]); var gaps := [at.z - r[2], r[4] - at.z, at.x - r[1], r[3] - at.x]
	return [0.0, 180.0, 90.0, -90.0][gaps.find(gaps.min())]


func _build_door(id: String, n: Node3D, at: Vector3) -> void:
	var spec: Array = {"hatch": [Vector3(0.12, 1.2, 1.2), Vector3(0, 0, 1.15)], "annex_door": [Vector3(0.22, 2.75, 2.9), Vector3(0, 2.6, 0)], "hall_door": [Vector3(5.0, 4.2, 0.5), Vector3(0, 4.05, 0)]}[id]
	var size: Vector3 = spec[0]; var leaf := Node3D.new(); leaf.name = "Leaf"; var b := Batch.new()
	b.box(Kit.worn(), Kit.at(0, size.y / 2, 0), size, Kit.PAINT_WARN * 0.65, 0.05)
	var wide := maxf(size.x, size.z)
	for k in 3:
		var bar := Vector3(size.x + 0.1, 0.18 * size.y / 2.5, size.z * 0.94) if size.z > size.x else Vector3(size.x * 0.94, 0.3, size.z + 0.12); b.box(Kit.worn(), Kit.at(0, size.y * (0.2 + 0.3 * k), 0), bar, Kit.PAINT_DARK * 1.4, 0.03)
	leaf.add_child(b.build("LeafMesh")); n.add_child(leaf); leaf.set_meta("slide", spec[1]); _doors[id] = leaf
	var body := StaticBody3D.new(); body.name = "Stop"; n.add_child(body); _block(Vector3(0, size.y / 2, 0), size + Vector3(0.05, 0, 0.05), body)


func _build_force(id: String, n: Node3D) -> void:
	var b := Batch.new(); var body := StaticBody3D.new(); body.name = "Stop"; n.add_child(body); var hold := Node3D.new(); hold.name = "Gone"; n.add_child(hold)
	match id:
		"grille":
			for k in 9: b.box(Kit.bare(), Kit.at(0.45, 0.12 + k * 0.115, 0, 0, 0, 30), Vector3(0.08, 0.02, 1.02), Kit.STEEL, 0.004)
			for z: float in [-0.52, 0.52]: b.box(Kit.worn(), Kit.at(0.45, 0.55, z), Vector3(0.07, 1.1, 0.06), Kit.PAINT, 0.01)
			_block(Vector3(0.4, 0.55, 0), Vector3(0.12, 1.1, 1.1), body)
		"debris":
			for k in 26: b.box(Kit.worn() if k % 3 else Kit.bare(), Kit.at(_rng.randf_range(-0.9, 0.9), _rng.randf_range(0.1, 2.3), _rng.randf_range(-1.3, 1.3), _rng.randf() * 180, _rng.randf_range(-50, 50), _rng.randf_range(-50, 50)), Vector3(_rng.randf_range(0.3, 1.8), _rng.randf_range(0.06, 0.3), _rng.randf_range(0.3, 1.4)), Kit.PAINT * _rng.randf_range(0.5, 1.1), 0.03)
			_block(Vector3(0, 1.3, 0), Vector3(1.6, 2.6, 2.9), body)
		"jam":
			var m := MeshInstance3D.new(); m.mesh = RockView.mesh_of(4); m.material_override = _stone(0.5); m.scale = Vector3(2.6, 1.5, 2.2); m.position = Vector3(0.9, 0.9, 0); hold.add_child(m); _block(Vector3(0.9, 0.9, 0), Vector3(3.4, 1.8, 3), body)
	if not b._buffers.is_empty(): hold.add_child(b.build("Pieces"))
	_gone[id] = n


func _wreckage(s: Dictionary) -> Node3D:
	var n := Node3D.new(); n.position = s.at; n.rotation.y = _rng.randf() * TAU; add_child(n); var b := Batch.new()
	match s.model:
		"plating":
			for k in 5: b.box(Kit.worn(), Kit.at(_rng.randf_range(-0.2, 0.2), 0.05 + k * 0.05, _rng.randf_range(-0.2, 0.2), _rng.randf_range(-30, 30), _rng.randf_range(-6, 6)), Vector3(0.8, 0.04, 0.6), Kit.PAINT * _rng.randf_range(0.6, 1.1), 0.01)
		"loom":
			for k in 9: b.pipe(Kit.rubber(), PackedVector3Array([Vector3(-0.4, 0.05, _rng.randf_range(-0.2, 0.2)), Vector3(-0.1, _rng.randf_range(0.1, 0.4), _rng.randf_range(-0.3, 0.3)), Vector3(0.2, _rng.randf_range(0.05, 0.3), _rng.randf_range(-0.3, 0.3)), Vector3(0.45, 0.04, _rng.randf_range(-0.3, 0.3))]), 0.02, [Kit.BLACK, Kit.RED, Kit.COPPER][k % 3], 7, 0.1)
		"console":
			b.box(Kit.worn(), Kit.at(0, 0.4, 0, 0, 0, 6), Vector3(0.7, 0.8, 0.5), Kit.PAINT_DARK * 1.5, 0.03); b.box(Kit.painted(), Kit.at(0, 0.85, 0.05, 0, -30, 6), Vector3(0.66, 0.4, 0.08), Kit.BLACK * 1.4, 0.02); Kit.controls(b, Kit.at(0, 0.87, 0.1, 0, -30, 6), 0.5, 0.26, _rng)
		_: n.add_child(Kit.model(s.model, Transform3D()))
	if not b._buffers.is_empty(): n.add_child(b.build("Wreck"))
	return n


# --- keeping up with the rules -------------------------------------------------

func follow(sim: WorksSim, dt: float) -> void:
	_clock += dt
	for section: String in lights:
		var want := 1.0 if sim.lit(section) else 0.0
		_level[section] = want if want == 0.0 else _level[section] + dt
		for l: Dictionary in lights[section]:
			# Each fitting strikes in turn, stuttering, so light runs away down the ship.
			var age: float = _level[section] - l.delay
			var on := 0.0 if want == 0.0 or age < 0.0 else (1.0 if age > 0.8 or sin(age * 60.0 + l.delay * 9.0) > 0.2 else 0.15)
			(l.light as OmniLight3D).light_energy = l.full * on; (l.light as OmniLight3D).visible = on > 0.0; (l.tube as MeshInstance3D).visible = on > 0.5
	for id: String in _doors:
		var leaf := _doors[id]; var t: Dictionary = sim.things[id]; var open := 1.0 if t.open else (smoothstep(0.0, 1.0, t.work) if t.on and t.fitted and sim.live(id) else 0.0)
		leaf.position = leaf.position.move_toward((leaf.get_meta("slide") as Vector3) * open, dt * 2.5); (leaf.get_parent().get_node("Stop").get_child(0) as CollisionShape3D).disabled = t.open
	for id: String in _gone:
		var done: bool = sim.things[id].done; (_gone[id].get_node("Gone") as Node3D).visible = not done; (_gone[id].get_node("Stop").get_child(0) as CollisionShape3D).disabled = done
	for k in _scrap.size(): _scrap[k].visible = sim.scrap[k].left
	for id: String in _lamps:
		var col := Color(1, 0.12, 0.05)
		if sim.things[id].fitted: col = Color(1, 0.6, 0.15)
		if sim.live(id) and sim.things[id].fitted and (sim.things[id].on or sim.spec(id).kind == "junction"): col = Color(0.35, 1, 0.55)
		_lamps[id].mesh.surface_set_material(0, Kit.glow(col, 5.0)); _lamps[id].visible = col.g > 0.3 or fmod(_clock, 1.4) < 0.9
	_spray.emitting = not sim.things.leak.done; _show_cables(sim)
	# The crusher.
	for k in 2:
		_wheels[k].rotation.x += sim.spin * dt * 3.2; var bite := sin(_wheels[0].rotation.x * 1.5) * 0.07 * minf(1.0, sim.spin * 1.6)
		_jaws[k].rotation.x = (-1.0 if k == 0 else 1.0) * (0.17 + bite)
	if sim.spin > 0.3: _slab.position.y = maxf(-13.5, _slab.position.y - dt * 0.05 * sim.spin); _slab.position.x = sin(_clock * 23.0) * 0.05 * sim.spin
	_secret.visible = sim.flags.has("crushing"); _dust.emitting = sim.spin > 0.35
	for k in 2: _strobe[k].light_energy = 9.0 * maxf(0.0, sin(_clock * 4.0 + k * PI)) if sim.lever > 0 or sim.spin > 0.05 else 0.0


func _show_cables(sim: WorksSim) -> void:
	var seen := {}
	for c in sim.cables:
		var key := "%s>%s" % [c.a, c.b]; seen[key] = true
		if not _cables.has(key): _cables[key] = cable_mesh(sim.spec(c.a).at, sim.spec(c.b).at, c.path, hash(key)); add_child(_cables[key])
	for key: String in _cables.keys():
		if not seen.has(key): _cables[key].queue_free(); _cables.erase(key)


## A cable lying along the way it was dragged, with a little slack in it.
static func cable_mesh(a: Vector3, b: Vector3, path: Array, wobble: int) -> MeshInstance3D:
	var rng := RandomNumberGenerator.new(); rng.seed = wobble; var points := PackedVector3Array([a + Vector3(0, 0.5, 0), a + Vector3(0, 0.04, 0)]); var stops: Array[Vector3] = [a]
	for n: String in path: stops.append(WorksMap.NODES[n])
	stops.append(b)
	for k in stops.size() - 1:
		var from := stops[k]; var to := stops[k + 1]; var long := from.distance_to(to); var side := (to - from).normalized().cross(Vector3.UP); var air := long > 60.0
		for s in range(1, maxi(2, int(long / 1.5))):
			var t := s / float(maxi(2, int(long / 1.5))); var p := from.lerp(to, t) + side * sin(t * long * 0.7 + wobble) * 0.16
			points.append(p + Vector3(0, 0.03 if not air else -sin(t * PI) * 7.0, 0))
	points.append(b + Vector3(0, 0.04, 0)); points.append(b + Vector3(0, 0.5, 0))
	var batch := Batch.new(); batch.pipe(Kit.rubber(), points, 0.028, Color(0.32, 0.12, 0.03), 7, 0.1); return batch.build("Cable")
