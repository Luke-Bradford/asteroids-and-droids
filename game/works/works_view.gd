class_name WorksView
extends Node3D
## Builds the Works at true scale and keeps it matching the rules: what is lit, open,
## running, cabled, cut up or gone. Everything here that looks solid is solid.

const LOOSE := 2      # physics layer for things that can be knocked about
const BODIES := 4     # and for the other droids

var lights := {"veins": [], "street": [], "annex": [], "crusher": []}
## How many parts have been put in place on each thing still being mended.
var seated := {}
## Where a hand goes to work on each thing, as a transform whose Z faces the worker.
var faces: Dictionary[String, Transform3D] = {}
var sources: Array[Dictionary] = []
var _level := {"veins": 0.0, "street": 0.0, "annex": 0.0, "crusher": 0.0}
var _solid := StaticBody3D.new()
var _rng := RandomNumberGenerator.new()
var _doors: Dictionary[String, Node3D] = {}
var wrecks: Array[WorksWreck] = []
## What gave way since the last frame, each [kind of fixing or "piece", where].
var gave: Array = []
## Where the player holds things, as a transform; set by the game.
var hand := func() -> Transform3D: return Transform3D()
var taker := -1
var _lamps: Dictionary[String, MeshInstance3D] = {}
var _cables: Dictionary[String, MeshInstance3D] = {}
var _slots: Dictionary[String, Array] = {}
var _lids: Dictionary[String, Node3D] = {}
var _levers: Dictionary[String, Node3D] = {}
var _turning: Array[Array] = []
var _traces := {}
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
	var heaps := WorksSim.new().scrap
	for k in heaps.size(): wrecks.append(_wreckage(k, heaps[k]))
	_litter()


func _block(at: Vector3, size: Vector3, into: Node = null, yaw := 0.0) -> CollisionShape3D:
	var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = size; c.shape = b; c.position = at; c.rotation.y = yaw
	(into if into != null else _solid).add_child(c); return c


func _node(name: String) -> Node3D: var n := Node3D.new(); n.name = name; add_child(n); return n


## A light fitting. `mood` 1 is sound; lower and it stutters; 0 and it is dead.
func _lamp(section: String, node: Node3D, at: Vector3, long: Vector3, colour: Color, energy: float, reach: float, shadow := false, delay := 0.0, mood := 1.0) -> void:
	var body := Batch.new(); body.box(Kit.worn(), Transform3D(Basis(), at), long + Vector3(0.12, 0.08, 0.12), Hull.FRAME, 0.02); body.box(Kit.painted(), Transform3D(Basis(), at - Vector3(0, 0.03, 0)), long + Vector3(0.02, 0.03, 0.02), Color(0.30, 0.28, 0.24), 0.008); node.add_child(body.build("Lamp", false))
	if mood <= 0.0: return
	var g := Batch.new(); g.box(Kit.glow(colour, 4.0), Transform3D(Basis(), at - Vector3(0, 0.05, 0)), long, Color.WHITE, 0.01); var tube := g.build("Tube", false); node.add_child(tube)
	# A pool of light on the floor under each fitting, and the dark between them kept.
	var spot := SpotLight3D.new(); spot.position = at - Vector3(0, 0.08, 0); spot.rotation.x = -PI / 2; spot.light_color = colour; spot.light_energy = energy * 2.6; spot.spot_range = reach * 1.25; spot.spot_angle = 58; spot.spot_angle_attenuation = 1.3; spot.shadow_enabled = shadow; spot.light_volumetric_fog_energy = 1.7
	var fill := OmniLight3D.new(); fill.position = at - Vector3(0, 0.5, 0); fill.light_color = colour; fill.light_energy = energy * 0.20; fill.omni_range = reach
	for l: Light3D in [spot, fill]: l.distance_fade_enabled = true; l.distance_fade_begin = 60.0; l.distance_fade_length = 15.0; l.distance_fade_shadow = 28.0; node.add_child(l)
	lights[section].append({"lights": [spot, fill], "tube": tube, "full": [spot.light_energy, fill.light_energy], "delay": delay, "mood": mood, "at": at, "struck": false})


## A wall between two points on the floor, facing left of the way it runs, with gaps.
func _wall(n: Node3D, b: Batch, from: Vector3, to: Vector3, high: float, style: String, gaps: Array = [], number := -1, s := 1.0) -> void:
	var x := (to - from).normalized(); var long := from.distance_to(to); var xf := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), from); var start := 0.0
	var solid := func(a: float, e: float, y0: float, y1: float) -> void: _block(xf * Vector3((a + e) / 2, (y0 + y1) / 2, -0.06), Vector3(absf(x.x) * (e - a) + absf(x.z) * 0.36, y1 - y0, absf(x.z) * (e - a) + absf(x.x) * 0.36))
	for g: Array in gaps + [[long + 1.0, 0.0, 0.0]]:
		var end := minf(g[0] - g[1] / 2, long)
		if end - start > 0.05: _face(n, b, xf * Kit.at(start, 0, 0), end - start, high, style, number, s); solid.call(start, end, 0.0, high)
		if g[0] < long:
			if high - g[2] > 0.1: _face(n, b, xf * Kit.at(g[0] - g[1] / 2, g[2], 0), g[1], high - g[2], "plain", -1, s); solid.call(g[0] - g[1] / 2, g[0] + g[1] / 2, g[2], high)
			start = g[0] + g[1] / 2
			# The coaming round an opening: a doubled frame, chafed by everything that has gone through.
			for e: float in [-1, 1]: b.box(Kit.worn(), xf * Kit.at(g[0] + e * (g[1] / 2 + 0.05), g[2] / 2, 0.05), Vector3(0.10, g[2], 0.26), Hull.FRAME * 1.1, 0.025)
			b.box(Kit.worn(), xf * Kit.at(g[0], g[2] + 0.05, 0.05), Vector3(g[1] + 0.2, 0.10, 0.26), Hull.FRAME * 1.1, 0.025)


func _face(n: Node3D, b: Batch, xf: Transform3D, w: float, h: float, style: String, number: int, s: float) -> void:
	match style:
		"lined": Hull.lined(b, xf, w, h, _rng)
		"mixed": # lined to a person's reach, structure above
			Hull.lined(b, xf, w, 2.6, _rng); Hull.machine(b, xf * Kit.at(0, 2.6, 0), w, h - 2.6, _rng, 1.7, false, -1, null, 0.6)
		"plain": Hull.machine(b, xf, w, h, _rng, s, false, -1, null, 0.35)
		"bare": Hull.machine(b, xf, w, h, _rng, s, false, number, n, 0.5)
		_: Hull.machine(b, xf, w, h, _rng, s, true, number, n)


func _floor(b: Batch, r: Rect2, style := "deck", y := 0.0) -> void:
	_block(Vector3(r.get_center().x, y - 0.15, r.get_center().y), Vector3(r.size.x, 0.3, r.size.y))
	if style == "grid": Hull.grid(b, r, y); return
	b.box(Kit.painted(), Kit.at(r.get_center().x, y - 0.16, r.get_center().y), Vector3(r.size.x, 0.1, r.size.y), Kit.BLACK, 0.0, 0.0)
	var tile := 1.25; var nx := maxi(1, roundi(r.size.x / tile)); var nz := maxi(1, roundi(r.size.y / (tile * 2))); var sx := r.size.x / nx; var sz := r.size.y / nz
	for ix in nx:
		for iz in nz:
			var up := _rng.randf_range(-0.006, 0.004); var at := Kit.at(r.position.x + (ix + 0.5) * sx, y - 0.05 + up, r.position.y + (iz + 0.5) * sz)
			b.box(Kit.rubber() if style == "soft" else Kit.tread(), at, Vector3(sx - 0.012, 0.1, sz - 0.012), (Color(0.17, 0.155, 0.14) if style == "soft" else Color(0.21, 0.21, 0.19)) * _rng.randf_range(0.85, 1.15), 0.008)


func _roof(b: Batch, r: Rect2, high: float, s := 1.0) -> void:
	Hull.overhead(b, Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(r.position.x, high, r.position.y)), r.size.x, r.size.y, _rng, s)


func _sign(node: Node3D, text: String, xf: Transform3D, high: float, col := Color(0.9, 0.86, 0.76), shaded := true) -> void:
	var l := Label3D.new(); l.text = text; l.font = Hud.BOLD; l.font_size = 96; l.pixel_size = high / 96.0; l.modulate = col; l.outline_size = 0; l.shaded = shaded; l.transform = xf; l.double_sided = false; node.add_child(l)


# --- the veins ---------------------------------------------------------------

func _dock() -> void:
	var n := _node("Dock"); var b := Batch.new(); var r := Rect2(-12, 18, 4.9, 6)
	_floor(b, r, "grid"); _roof(b, r, 2.3, 0.8)
	_wall(n, b, Vector3(-12, 0, 24), Vector3(-12, 0, 18), 2.35, "machine", [], 188, 0.8); _wall(n, b, Vector3(-12, 0, 18), Vector3(-7.1, 0, 18), 2.35, "bare", [], -1, 0.8)
	_wall(n, b, Vector3(-7.1, 0, 18), Vector3(-7.1, 0, 24), 2.35, "bare", [[3.0, 1.2, 1.25]], -1, 0.8); _wall(n, b, Vector3(-7.1, 0, 24), Vector3(-12, 0, 24), 2.35, "bare", [], -1, 0.8)
	# Four cradles for bodies like yours. Three hang empty, their clamps sprung open.
	for k in 4:
		var x := -11.0 + k * 1.0
		b.box(Kit.worn(), Kit.at(x, 0.82, 23.72), Vector3(0.16, 1.5, 0.16), Hull.FRAME * 1.2, 0.02); b.box(Kit.painted(), Kit.at(x, 0.62, 23.6), Vector3(0.34, 0.5, 0.12), Color(0.24, 0.23, 0.2), 0.03)
		for e: float in [-1, 1]:
			var open := 34.0 if k != 1 else 8.0; b.box(Kit.bare(), Kit.at(x + e * 0.26, 0.72, 23.42, e * -open), Vector3(0.035, 0.09, 0.42), Kit.STEEL, 0.01); b.box(Kit.rubber(), Kit.at(x + e * 0.28, 0.72, 23.24, e * -open), Vector3(0.05, 0.12, 0.1), Kit.BLACK * 1.3, 0.02)
		b.pipe(Kit.rubber(), PackedVector3Array([Vector3(x, 1.5, 23.7), Vector3(x + 0.1, 1.25, 23.45), Vector3(x + 0.06, 0.9 - 0.3 * float(k != 1), 23.4)]), 0.018, Kit.BLACK, 8, 0.1); b.box(Kit.glow(Color(0.35, 1, 0.6) if k == 1 else Color(0.5, 0.05, 0.02), 2.0), Kit.at(x, 1.44, 23.62), Vector3(0.1, 0.02, 0.02), Color.WHITE, 0.003)
	_block(Vector3(-9.5, 0.8, 23.65), Vector3(4.6, 1.6, 0.5)); n.add_child(b.build("DockMesh"))
	_lamp("veins", n, Vector3(-9.5, 2.02, 21), Vector3(0.05, 0.02, 0.6), Color(1, 0.72, 0.42), 0.9, 5.0, true, 0.0, 0.8)
	var l := OmniLight3D.new(); l.position = Vector3(-11.1, 0.75, 22.5); l.light_color = Color(0.4, 0.95, 0.65); l.light_energy = 0.55; l.omni_range = 3.2; l.shadow_enabled = true; n.add_child(l)
	n.add_child(Look.air(Vector3(-9.5, 1.1, 21), Vector3(4.9, 2.3, 6), 0.05))


func _lane() -> void:
	# A crawlway between the hulls: a rail in the floor, frames you duck, nothing for people.
	var n := _node("Lane"); var b := Batch.new(); var x := -6.2
	_floor(b, Rect2(-6.95, 10, 1.5, 54), "grid"); b.box(Kit.bare(), Kit.at(x, 0.03, 37), Vector3(0.09, 0.07, 54), Kit.STEEL * 1.2, 0.012)
	_wall(n, b, Vector3(-6.95, 0, 64), Vector3(-6.95, 0, 10), 1.55, "machine", [[43.0, 1.2, 1.25]], 170, 0.55); _wall(n, b, Vector3(-5.45, 0, 10), Vector3(-5.45, 0, 64), 1.55, "bare", [[46.0, 1.1, 1.1]], -1, 0.55)
	_wall(n, b, Vector3(-6.95, 0, 10), Vector3(-5.45, 0, 10), 1.55, "plain", [], -1, 0.5); _wall(n, b, Vector3(-5.45, 0, 64), Vector3(-6.95, 0, 64), 1.55, "plain", [], -1, 0.5)
	_roof(b, Rect2(-6.95, 10, 1.5, 54), 1.6, 0.5); _block(Vector3(x, 1.75, 37), Vector3(1.6, 0.2, 54)); n.add_child(b.build("LaneMesh"))
	for k in 6: _lamp("veins", n, Vector3(x, 1.40, 14 + k * 10), Vector3(0.03, 0.02, 0.2), Color(1, 0.5, 0.2), 0.45, 4.0, false, absf(k * 10 - 7) * 0.04, [1.0, 0.7, 0.0, 1.0, 0.5, 1.0][k])
	n.add_child(Look.air(Vector3(x, 0.75, 37), Vector3(1.5, 1.5, 54), 0.07))


# --- Main Street -------------------------------------------------------------

func _street() -> void:
	for k in 14:
		var n := _node("Street%d" % k); var b := Batch.new(); var z := k * 10.0
		_floor(b, Rect2(-4.5, z, 4.75, 10), "soft"); _floor(b, Rect2(0.25, z, 4.25, 10), "grid")
		_wall(n, b, Vector3(-4.5, 0, z + 10), Vector3(-4.5, 0, z), 7.0, "mixed", [[4.0, 1.1, 1.1]] if k == 5 else []); _wall(n, b, Vector3(4.5, 0, z), Vector3(4.5, 0, z + 10), 7.0, "machine", [[9.27, 1.5, 2.75]] if k == 7 else ([] if k != 8 else [[0.73, 1.5, 2.75]]), 170 + k * 4, 1.5)
		_roof(b, Rect2(-4.5, z, 9, 10), 7.0, 1.7)
		# The ship's own ring frames, every ten metres, deep enough to stand inside.
		for s: float in [-1, 1]:
			var over := k == 8 and s > 0; var foot := 3.0 if over else 0.0
			Hull.frame(b, Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT) if s > 0 else Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), Vector3(s * 4.5, foot, z + 0.4)), 5.4 - foot, 0.52, 0.09, Hull.FRAME * 1.15)
			b.box(Kit.worn(), Kit.at(s * 3.62, 5.95, z + 0.4, 0, 0, s * 45), Vector3(0.42, 2.1, 0.12), Hull.FRAME * 1.15, 0.02); b.box(Kit.worn(), Kit.at(s * 3.44, 5.78, z + 0.4, 0, 0, s * 45), Vector3(0.05, 2.2, 0.32), Hull.FRAME * 1.25, 0.01)
			if not over: _block(Vector3(s * 4.22, 3.0, z + 0.4), Vector3(0.58, 6, 0.36))
			b.box(Kit.bare(), Kit.at(2.0 + s * 0.8, 0.04, z + 5), Vector3(0.09, 0.14, 10), Kit.STEEL * 1.1, 0.02)
		Hull.frame(b, Transform3D(Basis(Vector3.BACK, Vector3.RIGHT, Vector3.DOWN) , Vector3(-4.0, 6.95, z + 0.4)), 8.0, 0.5, 0.09, Hull.FRAME * 1.15)
		b.box(Kit.painted(), Kit.at(0.16, 0.006, z + 5), Vector3(0.12, 0.012, 9.9), Hull.SAFETY, 0.002)
		if k in [1, 3, 9, 12]:
			# Seats that fold from the wall, and a trough where something used to grow.
			b.box(Kit.leather(), Kit.at(-4.12, 0.46, z + 3.6), Vector3(0.5, 0.08, 2.2), Hull.LINER_LOW * 1.2, 0.03, 0.1); for e: float in [-0.9, 0.9]: b.box(Kit.worn(), Kit.at(-4.2, 0.24, z + 3.6 + e, 0, 0, -24), Vector3(0.05, 0.5, 0.05), Kit.STEEL * 0.7, 0.01)
			_block(Vector3(-4.12, 0.25, z + 3.6), Vector3(0.55, 0.5, 2.2)); b.box(Kit.painted(), Kit.at(-4.1, 0.3, z + 6.6), Vector3(0.6, 0.6, 1.8), Hull.LINER * 0.75, 0.05); b.box(Kit.rubber(), Kit.at(-4.1, 0.58, z + 6.6), Vector3(0.46, 0.05, 1.64), Color(0.035, 0.024, 0.015), 0.0, 0.0); _block(Vector3(-4.1, 0.35, z + 6.6), Vector3(0.62, 0.7, 1.82))
			for t in 22: var px := -4.1 + _rng.randf_range(-0.18, 0.18); var pz := z + 6.6 + _rng.randf_range(-0.75, 0.75); b.pipe(Kit.rubber(), PackedVector3Array([Vector3(px, 0.58, pz), Vector3(px + _rng.randf_range(-0.1, 0.1), _rng.randf_range(0.75, 1.05), pz + _rng.randf_range(-0.1, 0.1)), Vector3(px + _rng.randf_range(-0.25, 0.25), _rng.randf_range(0.6, 0.9), pz + _rng.randf_range(-0.25, 0.25))]), 0.006, Color(0.11, 0.075, 0.035), 5, 0.05)
		n.add_child(b.build("StreetMesh"))
		_lamp("street", n, Vector3(-1.4, 6.35, z + 5.4), Vector3(0.22, 0.05, 2.0), Color(1.0, 0.80, 0.56), 5.2, 9.5, true, absf(z - 73) * 0.035 + 0.2, [1.0, 0.0, 1.0, 0.55, 1.0, 1.0, 0.75, 1.0, 1.0, 0.0, 0.6, 1.0, 0.8, 1.0][k])
		if k % 3 == 0: _lamp("street", n, Vector3(3.7, 4.6, z + 6.0), Vector3(0.1, 0.05, 0.7), Color(0.75, 0.88, 1.0), 2.2, 6.0, false, absf(z - 73) * 0.035 + 0.5, 0.7)
		n.add_child(Look.air(Vector3(0, 3.5, z + 5), Vector3(9, 7, 10), 0.013))
	var n := _node("StreetEnds"); var b := Batch.new()
	# Forward: the way to where the people lived. Shut, and not by accident.
	_wall(n, b, Vector3(-4.5, 0, 0), Vector3(4.5, 0, 0), 7.0, "bare", [], -1, 1.4)
	b.box(Kit.worn(), Kit.at(0, 2.6, 0.3), Vector3(5.6, 5.0, 0.3), Hull.FRAME * 1.2, 0.12); _block(Vector3(0, 2.5, 0.3), Vector3(5.8, 5, 0.8))
	for k in 5: b.box(Kit.worn(), Kit.at(-2.2 + k * 1.1, 2.6, 0.5), Vector3(0.16, 4.7, 0.16), Hull.FRAME * 1.3, 0.03)
	b.cyl(Kit.bare(), Kit.at(0, 2.6, 0.62, 0, 90), 0.9, 0.2, Kit.STEEL * 0.8, 32, 0.04); for k in 6: b.box(Kit.painted(), Transform3D(Basis(Vector3.BACK, k * PI / 3), Vector3(0, 2.6, 0.78)) * Kit.at(0.36, 0, 0), Vector3(0.72, 0.1, 0.08), Hull.FUEL, 0.03)
	# Somebody welded bars across it from this side.
	for y: float in [1.3, 3.9]: b.box(Kit.bare(), Kit.at(0.1, y, 0.72, 0, 0, _rng.randf_range(-6, 6)), Vector3(5.9, 0.22, 0.1), Kit.STEEL * 0.8, 0.01)
	_wall(n, b, Vector3(4.5, 0, 140), Vector3(-4.5, 0, 140), 7.0, "bare", [[4.5, 5.0, 4.2]], -1, 1.4); n.add_child(b.build("Ends"))
	_sign(n, "HEAD", Kit.at(0, 5.6, 0.2), 0.7, Color(0.62, 0.56, 0.45)); _sign(n, "LEAVE IT SHUT", Kit.at(-0.3, 1.86, 0.63, 0, 0, 3), 0.34, Color(0.72, 0.66, 0.55))
	_sign(n, "THROAT", Kit.at(0, 5.5, 139.78, 180), 0.7, Color(0.62, 0.56, 0.45)); _sign(n, "WORKS 4", Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(4.0, 3.4, 80)), 0.42, Color(0.62, 0.56, 0.45)); _tram(n)


## The tram: an open car on the rail, stopped between platforms.
func _tram(n: Node3D) -> void:
	var b := Batch.new(); var c := Vector3(2.0, 0, 62); var long := 10.0
	b.box(Kit.worn(), Kit.at(c.x, 0.40, c.z), Vector3(2.2, 0.34, long), Hull.FRAME, 0.08)
	for z: float in [-3.6, 3.6]: b.box(Kit.worn(), Kit.at(c.x, 0.2, c.z + z), Vector3(1.8, 0.3, 1.5), Hull.FRAME * 0.7, 0.05)
	b.extrude(Kit.painted(), Transform3D(Basis(), Vector3(c.x, 0, c.z)), PackedVector2Array([Vector2(1.0, 0.57), Vector2(1.14, 0.75), Vector2(1.14, 1.35), Vector2(1.06, 1.35), Vector2(1.06, 0.8), Vector2(0.95, 0.65)]), -long / 2, long / 2, Hull.LINER * 0.62)
	for z: float in [-3.4, 3.4]: b.extrude(Kit.painted(), Transform3D(Basis(), Vector3(c.x, 0, c.z + z)), PackedVector2Array([Vector2(-1.0, 0.57), Vector2(-0.95, 0.65), Vector2(-1.06, 0.8), Vector2(-1.06, 1.35), Vector2(-1.14, 1.35), Vector2(-1.14, 0.75)]), -1.5, 1.5, Hull.LINER * 0.62)
	for k in 6:
		var z := c.z - 4.75 + k * 1.9
		for s: float in [-1, 1]: b.pipe(Kit.bare(), PackedVector3Array([Vector3(c.x + s * 1.08, 1.3, z), Vector3(c.x + s * 1.08, 2.25, z), Vector3(c.x + s * 0.7, 2.52, z), Vector3(c.x, 2.56, z)]), 0.026, Kit.STEEL * 0.8, 10, 0.2)
	b.box(Kit.painted(), Kit.at(c.x, 2.6, c.z), Vector3(1.5, 0.06, long), Hull.LINER * 0.6, 0.02)
	for k in 4: var z := c.z - 3.9 + k * 2.5; b.box(Kit.leather(), Kit.at(c.x + 0.72, 0.98, z), Vector3(0.5, 0.12, 1.9), Hull.LINER_LOW * 1.2, 0.04, 0.1); b.box(Kit.leather(), Kit.at(c.x + 0.98, 1.3, z, 0, 0, -8), Vector3(0.09, 0.5, 1.9), Hull.LINER_LOW * 1.2, 0.035, 0.1); b.box(Kit.worn(), Kit.at(c.x + 0.72, 0.75, z), Vector3(0.36, 0.36, 1.6), Hull.FRAME, 0.02)
	for e: float in [-1, 1]: b.box(Kit.worn(), Kit.at(c.x, 0.95, c.z + e * 4.95, 0, e * -14), Vector3(2.2, 0.8, 0.09), Hull.LINER * 0.55, 0.04)
	n.add_child(b.build("Tram")); _block(Vector3(c.x, 1.3, c.z), Vector3(2.4, 2.6, long + 0.2))


# --- Annex 4 -----------------------------------------------------------------

func _room(n: Node3D, id: String, gaps: Dictionary, style := "machine", floor_style := "deck", number := -1) -> Batch:
	var r: Array = WorksMap.ROOMS[id]; var b := Batch.new(); var high: float = r[5]; var a := Vector3(r[1], 0, r[2]); var c := Vector3(r[3], 0, r[4]); var s := 1.25 if high > 3.5 else 1.0
	_floor(b, Rect2(a.x, a.z, c.x - a.x, c.z - a.z), floor_style); _roof(b, Rect2(a.x, a.z, c.x - a.x, c.z - a.z), high, s)
	_wall(n, b, a, Vector3(c.x, 0, a.z), high, style, gaps.get("n", []), number, s); _wall(n, b, Vector3(c.x, 0, a.z), c, high, style, gaps.get("e", []), -1, s); _wall(n, b, c, Vector3(a.x, 0, c.z), high, style, gaps.get("s", []), -1, s); _wall(n, b, Vector3(a.x, 0, c.z), a, high, style, gaps.get("w", []), -1, s)
	n.add_child(Look.air((a + c) / 2 + Vector3(0, high / 2, 0), Vector3(c.x - a.x, high, c.z - a.z), 0.020)); return b


func _annex() -> void:
	var n := _node("Spur"); var b := _room(n, "spur", {"n": [[8.2, 2.4, 2.4], [19.2, 2.4, 2.4]], "s": [[6.0, 1.6, 2.2], [17.0, 2.4, 2.4]], "w": [[1.5, 2.9, 2.75]], "e": [[1.5, 2.9, 2.85]]}, "lined", "soft")
	n.add_child(b.build("SpurMesh"))
	for k in 5: _lamp("annex", n, Vector3(7.5 + k * 5, 2.55, 80), Vector3(0.7, 0.02, 0.06), Color(0.86, 0.94, 1.0), 1.3, 4.6, k % 2 == 0, k * 0.35, [1.0, 0.45, 1.0, 0.0, 0.8][k])
	_shop(); _plant(); _mess(); _pumps()
	n = _node("Nest"); b = _room(n, "nest", {"w": [[3.0, 2.9, 2.75]]}, "bare", "grid"); n.add_child(b.build("NestMesh")); _lamp("annex", n, Vector3(33, 2.45, 80), Vector3(0.06, 0.02, 0.8), Color(0.82, 0.93, 1.0), 1.2, 5.0, true, 2.0, 0.6)


func _shop() -> void:
	var n := _node("Shop"); var b := _room(n, "shop", {"n": [[5.0, 2.4, 2.4]]}, "machine", "deck", 210)
	# Benches down one side, every tool shadowed on the board behind it, most of them gone.
	for k in 3:
		var z := 84.4 + k * 1.75; b.box(Kit.bare(), Kit.at(17.3, 0.86, z), Vector3(0.95, 0.05, 1.68), Kit.STEEL * 0.7, 0.012); for e: float in [-0.7, 0.7]: b.box(Kit.worn(), Kit.at(17.3, 0.42, z + e), Vector3(0.8, 0.84, 0.06), Hull.FRAME, 0.015)
		b.box(Kit.worn(), Kit.at(17.3, 0.5, z), Vector3(0.7, 0.5, 1.1), Color(0.25, 0.24, 0.21), 0.03); _block(Vector3(17.35, 0.5, z), Vector3(1.0, 1.0, 1.75)); b.box(Kit.painted(), Kit.at(17.68, 1.7, z), Vector3(0.03, 1.1, 1.5), Color(0.33, 0.31, 0.26), 0.01)
		for t in 8:
			var ty := 1.36 + (t % 2) * 0.55; var tz := z - 0.58 + int(t / 2.0) * 0.38; b.box(Kit.rubber(), Kit.at(17.66, ty, tz), Vector3(0.006, 0.36, 0.09), Kit.BLACK, 0.0, 0.0)
			if _rng.randf() < 0.35: b.cyl(Kit.bare(), Kit.at(17.62, ty, tz), 0.018, 0.34, Kit.STEEL * 1.2, 8); b.box(Kit.bare(), Kit.at(17.61, ty + 0.15, tz), Vector3(0.04, 0.06, 0.09), Kit.STEEL, 0.01)
	Hull.frame(b, Transform3D(Basis(Vector3.BACK, Vector3.RIGHT, Vector3.DOWN), Vector3(8.2, 3.4, 86.8)), 9.4, 0.24, 0.05, Hull.SAFETY * 0.8); b.box(Kit.worn(), Kit.at(11.4, 3.0, 86.8), Vector3(0.5, 0.36, 0.4), Hull.FRAME, 0.04); b.cyl(Kit.bare(), Kit.at(11.4, 2.45, 86.8), 0.012, 0.8, Kit.STEEL, 6)
	for e: float in [-1, 1]: b.pipe(Kit.bare(), PackedVector3Array([Vector3(11.4, 2.05, 86.8), Vector3(11.4 + e * 0.14, 1.95, 86.8), Vector3(11.4 + e * 0.05, 1.8, 86.8)]), 0.016, Kit.STEEL, 8, 0.04)
	n.add_child(b.build("ShopMesh")); _sign(n, "WORKSHOP", Kit.at(12.8, 2.58, 81.2, 180), 0.18, Color(0.55, 0.5, 0.42))
	_lamp("annex", n, Vector3(13, 3.45, 84.6), Vector3(1.2, 0.03, 0.1), Color(1.0, 0.92, 0.8), 2.6, 6.5, true, 1.0); _lamp("annex", n, Vector3(13, 3.45, 89.4), Vector3(1.2, 0.03, 0.1), Color(1.0, 0.92, 0.8), 2.2, 6.5, true, 1.2, 0.6); _lamp("annex", n, Vector3(17.2, 2.4, 86.2), Vector3(0.05, 0.02, 1.4), Color(1.0, 0.8, 0.55), 0.9, 3.0, false, 1.4)


func _plant() -> void:
	var n := _node("Plant"); var b := _room(n, "plant", {"s": [[5.0, 2.4, 2.4]]}, "machine", "grid", 200)
	for s: float in [-1, 1]: b.pipe(Kit.painted(), PackedVector3Array([Vector3(13 + s * 1.1, 1.3, 69), Vector3(13 + s * 2.4, 1.3, 69), Vector3(13 + s * 2.4, 3.1, 69), Vector3(13 + s * 2.4, 3.1, 67.2)]), 0.17, Hull.COOLANT if s < 0 else Hull.FUEL, 16, 0.35)
	n.add_child(b.build("PlantMesh")); _sign(n, "PLANT", Kit.at(13, 2.58, 78.8), 0.18, Color(0.55, 0.5, 0.42))
	_lamp("annex", n, Vector3(10.6, 3.45, 73), Vector3(0.1, 0.03, 1.2), Color(1.0, 0.72, 0.45), 2.4, 6.0, true, 1.2, 0.7); _lamp("annex", n, Vector3(15.6, 3.45, 73), Vector3(0.1, 0.03, 1.2), Color(1.0, 0.72, 0.45), 2.4, 6.0, false, 1.5)


func _mess() -> void:
	# Warm, worn, and made for people. Everything is a little too high for you.
	var n := _node("Mess"); var b := _room(n, "mess", {"n": [[4.0, 1.6, 2.2]]}, "lined", "soft"); var wood := Color(0.30, 0.165, 0.085)
	for t in 2:
		var x := 22.3 + t * 3.4; b.box(Kit.leather(), Kit.at(x, 0.76, 86.6), Vector3(1.05, 0.06, 2.8), wood, 0.025, 0.2); for e: float in [-0.9, 0.9]: b.lathe(Kit.worn(), Kit.at(x, 0, 86.6 + e), PackedVector2Array([Vector2(0.24, 0), Vector2(0.22, 0.03), Vector2(0.06, 0.08), Vector2(0.05, 0.68), Vector2(0.16, 0.73)]), Kit.STEEL * 0.6, 14)
		_block(Vector3(x, 0.4, 86.6), Vector3(1.05, 0.8, 2.8))
		for s: float in [-1, 1]: b.box(Kit.leather(), Kit.at(x + s * 0.92, 0.46, 86.6), Vector3(0.42, 0.09, 2.6), Hull.LINER_LOW * 1.3, 0.035, 0.1); for e: float in [-0.9, 0.9]: b.box(Kit.worn(), Kit.at(x + s * 0.92, 0.21, 86.6 + e), Vector3(0.08, 0.42, 0.3), Hull.FRAME, 0.015)
		for s: float in [-1, 1]: _block(Vector3(x + s * 0.92, 0.25, 86.6), Vector3(0.42, 0.5, 2.6))
	b.box(Kit.painted(), Kit.at(24.5, 0.5, 89.6), Vector3(6.4, 1.0, 0.65), Hull.LINER * 0.8, 0.03); b.box(Kit.leather(), Kit.at(24.5, 1.02, 89.57), Vector3(6.5, 0.05, 0.72), wood, 0.02, 0.2); _block(Vector3(24.5, 0.5, 89.6), Vector3(6.5, 1.0, 0.75))
	for k in 5: b.box(Kit.painted(), Kit.at(22 + k * 1.25, 1.95, 89.74), Vector3(1.2, 0.62, 0.36), Hull.LINER * _rng.randf_range(0.8, 0.95), 0.025); b.box(Kit.bare(), Kit.at(22.4 + k * 1.25, 1.72, 89.54), Vector3(0.2, 0.02, 0.03), Kit.STEEL, 0.005)
	for k in 15: b.box(Kit.painted(), Kit.at(28.84, 1.6 + _rng.randf_range(-0.28, 0.35), 82.9 + k * 0.3, 0, 0, _rng.randf_range(-7, 7)), Vector3(0.006, _rng.randf_range(0.14, 0.3), _rng.randf_range(0.12, 0.24)), Color(0.72, 0.68, 0.56) * _rng.randf_range(0.7, 1.0), 0.0, 0.0)
	n.add_child(b.build("MessMesh")); _sign(n, "MESS", Kit.at(24.0, 2.38, 81.2, 180), 0.16, Color(0.55, 0.5, 0.42))
	for x: float in [22.3, 25.7]: _lamp("annex", n, Vector3(x, 1.95, 86.6), Vector3(0.16, 0.03, 0.5), Color(1.0, 0.66, 0.36), 2.8, 5.5, true, 1.6, 1.0 if x < 24 else 0.7)


func _pumps() -> void:
	var n := _node("Pumps"); var b := _room(n, "pumps", {"s": [[6.0, 2.4, 2.4]]}, "machine", "grid", 206)
	b.pipe(Kit.painted(), PackedVector3Array([Vector3(29.4, 0.3, 77.6), Vector3(29.4, 4.4, 77.0), Vector3(29.4, 4.4, 66), Vector3(25.5, 4.4, 65.7), Vector3(25.5, 1.4, 65.9)]), 0.34, Hull.COOLANT * 1.3, 20)
	for z in range(67, 78, 2): b.flange(Kit.bare(), Vector3(29.4, 4.4, z), Vector3.BACK, 0.34, Kit.STEEL)
	b.box(Kit.rubber(), Kit.at(29.05, 4.4, 70, 0, 0, 0), Vector3(0.03, 0.12, 0.7), Color(0.004, 0.004, 0.004), 0.01, 0.0); b.box(Kit.bare(), Kit.at(29.03, 4.5, 70, 0, 0, 30), Vector3(0.02, 0.12, 0.74), Hull.COOLANT, 0.004); b.box(Kit.bare(), Kit.at(29.03, 4.3, 70, 0, 0, -30), Vector3(0.02, 0.12, 0.74), Hull.COOLANT, 0.004)
	for k in 9: b.box(Kit.bare(), Kit.at(29.72, 0.4 + k * 0.48, 71.0), Vector3(0.12, 0.05, 0.36), Kit.STEEL, 0.01)
	n.add_child(b.build("PumpMesh")); _sign(n, "PUMPS", Kit.at(24.0, 2.58, 78.8), 0.18, Color(0.55, 0.5, 0.42))
	_lamp("annex", n, Vector3(25, 5.9, 69.0), Vector3(1.2, 0.04, 0.12), Color(0.72, 0.9, 1.0), 3.6, 8.5, true, 1.8); _lamp("annex", n, Vector3(24, 5.9, 74.5), Vector3(1.2, 0.04, 0.12), Color(0.72, 0.9, 1.0), 3.0, 8.5, false, 2.2, 0.55)
	_spray = _particles(Color(0.75, 0.88, 0.95), 0.016, 900, 1.2, 2.0, 5.5, 13.0, -6.0); _spray.position = Vector3(29.0, 4.4, 70); _spray.rotation.y = PI / 2; n.add_child(_spray)


func _particles(col: Color, size: float, amount: int, life: float, slow: float, fast: float, spread: float, gravity := -3.0) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3(0, 0, -1); m.spread = spread; m.initial_velocity_min = slow; m.initial_velocity_max = fast; m.gravity = Vector3(0, gravity, 0); m.scale_min = 0.4; m.scale_max = 1.5
	p.process_material = m; p.amount = amount; p.lifetime = life; p.visibility_aabb = AABB(Vector3.ONE * -30, Vector3.ONE * 60)
	var bit := BoxMesh.new(); bit.size = Vector3.ONE * size; var bm := StandardMaterial3D.new(); bm.albedo_color = col; bm.roughness = 0.5; bit.material = bm; p.draw_pass_1 = bit; p.emitting = false; return p


# --- the crusher hall --------------------------------------------------------

func _hall() -> void:
	var n := _node("Hall"); var b := Batch.new(); var c := Vector3(0, -25, 192)
	for s: float in [-1, 1]:
		var x := Vector3(0, 0, s); var xf := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), Vector3(s * 30, -38, 146 if s > 0 else 266)); Hull.machine(b, xf, 120, 74, _rng, 5.4, false, -1, null, 0.30)
	Hull.machine(b, Transform3D(Basis(Vector3.LEFT, Vector3.UP, Vector3.FORWARD), Vector3(30, -38, 266)), 60, 74, _rng, 5.4, false, -1, null, 0.3); Hull.machine(b, Transform3D(Basis(), Vector3(-30, -38, 158)), 60, 37.6, _rng, 5.0, false, -1, null, 0.1)
	for part: Array in [[-30.0, 27.5], [2.5, 27.5]]: Hull.machine(b, Transform3D(Basis(), Vector3(part[0], 0, 146)), part[1], 36, _rng, 2.6, false, -1, null, 0.4); _block(Vector3(part[0] + part[1] / 2, 4, 145.8), Vector3(part[1], 8, 0.8))
	Hull.machine(b, Transform3D(Basis(), Vector3(-2.5, 4.2, 146)), 5, 31.8, _rng, 2.6, false, -1, null, 0.2)
	Hull.overhead(b, Transform3D(Basis(Vector3.RIGHT, Vector3.BACK, Vector3.DOWN), Vector3(-30, 36, 146)), 60, 120, _rng, 5.4); b.box(Kit.painted(), Kit.at(0, -38.2, 206), Vector3(60, 0.4, 120), Hull.SKIN * 0.6, 0.0, 0.0)
	for k in 9:
		var z := 152.0 + k * 13.5
		for s: float in [-1, 1]: Hull.frame(b, Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT) if s > 0 else Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), Vector3(s * 30, -38, z)), 74, 2.6, 0.5, Hull.FRAME * 1.1)
	for s: float in [-1, 1]:
		for k in 3: b.pipe(Kit.painted(), PackedVector3Array([Vector3(s * 26.3, 16 + k * 2.4, 147), Vector3(s * 26.3, 16 + k * 2.4, 265)]), 0.7 - k * 0.15, [Hull.COOLANT, Hull.FUEL, Kit.STEEL][k], 18)
	n.add_child(b.build("Shell")); b = Batch.new()
	_floor(b, Rect2(-14, 146, 28, 12), "deck"); _floor(b, Rect2(-29, 148, 15, 4), "grid"); _floor(b, Rect2(-29, 152, 4, 52), "grid"); _floor(b, Rect2(-29, 216, 19, 16), "grid"); _floor(b, Rect2(-2.6, 140, 5.2, 6.2), "deck")
	for s: float in [-1, 1]: _wall(n, b, Vector3(s * 2.6, 0, 140 if s > 0 else 146), Vector3(s * 2.6, 0, 146 if s > 0 else 140), 4.3, "machine", [], -1, 1.2)
	_roof(b, Rect2(-2.6, 140, 5.2, 6), 4.3, 1.0)
	for rail: Array in [[Vector3(-14, 0, 157.9), Vector3(14, 0, 157.9)], [Vector3(14, 0, 157.9), Vector3(14, 0, 146.2)], [Vector3(-14, 0, 152.1), Vector3(-14, 0, 157.9)], [Vector3(-14, 0, 152.1), Vector3(-25, 0, 152.1)], [Vector3(-25, 0, 152.1), Vector3(-25, 0, 187)], [Vector3(-25, 0, 193), Vector3(-25, 0, 203.6)], [Vector3(-10, 0, 216), Vector3(-10, 0, 232)], [Vector3(-29, 0, 148.1), Vector3(-14, 0, 148.1)]]: _rail(b, rail[0], rail[1])
	_block(Vector3(-27, 0.6, 204.1), Vector3(4, 1.2, 0.2)); _block(Vector3(-24.95, 0.6, 190), Vector3(0.15, 1.2, 6.2)); _block(Vector3(-29.1, 1, 176), Vector3(0.2, 2, 56))
	b.box(Kit.bare(), Kit.at(-27, -1.3, 206, 0, 38), Vector3(3.8, 0.12, 4), Kit.STEEL * 0.6, 0.03); b.box(Kit.bare(), Kit.at(-26.4, -4.8, 214, 14, -52), Vector3(3.6, 0.12, 5), Kit.STEEL * 0.6, 0.03)
	for k in 14: b.box(Kit.worn(), Kit.at(-27 + _rng.randf_range(-2, 2), -37.2, 207 + _rng.randf_range(-4, 6), _rng.randf() * 360, _rng.randf_range(-25, 25)), Vector3(_rng.randf_range(0.6, 3), 0.15, _rng.randf_range(0.6, 3)), Hull.FRAME, 0.03)
	for z in range(152, 232, 8): b.box(Kit.worn(), Kit.at(-27, -19.2, z), Vector3(0.6, 37.6, 0.6), Hull.FRAME, 0.06)
	for x: float in [-12, -4, 4, 12]: b.box(Kit.worn(), Kit.at(x, -19.2, 156), Vector3(0.8, 37.6, 0.8), Hull.FRAME, 0.08)
	n.add_child(b.build("Gallery")); _crusher(n, c); _sign(n, "1", Transform3D(Basis(Vector3.UP, PI), Vector3(0, 20, 263)), 16.0, Color(0.45, 0.22, 0.06))
	for k in 5:
		for s: float in [-1, 1]:
			var l := SpotLight3D.new(); l.position = Vector3(s * 15, 33, 160 + k * 21); l.rotation = Vector3(-PI / 2 + 0.15, 0, 0); l.spot_angle = 34; l.spot_range = 95; l.spot_angle_attenuation = 0.7; l.light_color = Color(1.0, 0.84, 0.62); l.light_energy = 60; l.shadow_enabled = k == 1; l.light_volumetric_fog_energy = 2.4; n.add_child(l); var g := Batch.new(); g.box(Kit.glow(Color(1, 0.86, 0.66), 6.0), Transform3D(Basis(), l.position), Vector3(1.6, 0.1, 1.6), Color.WHITE, 0.03); var tube := g.build("Flood", false); n.add_child(tube)
			if k != 3 or s > 0: lights.crusher.append({"lights": [l], "tube": tube, "full": [60.0], "delay": 0.6 + k * 0.8 + s * 0.1, "mood": [1.0, 1.0, 0.6, 1.0, 1.0][k], "at": l.position, "struck": false})
			else: l.visible = false; tube.visible = false
	_lamp("crusher", n, Vector3(0, 4.0, 143), Vector3(1.0, 0.03, 0.1), Color(0.9, 0.95, 1), 1.8, 5.5, false, 0.1); _lamp("crusher", n, Vector3(6, 6.5, 148.2), Vector3(2, 0.05, 0.14), Color(1, 0.9, 0.75), 4.0, 9.0, true, 0.3); _lamp("crusher", n, Vector3(-9, 6.5, 148.2), Vector3(2, 0.05, 0.14), Color(1, 0.9, 0.75), 3.4, 9.0, false, 0.4, 0.7)
	n.add_child(Look.air(Vector3(0, -1, 206), Vector3(60, 74, 120), 0.0026))
	for s: float in [-1, 1]: var l := OmniLight3D.new(); l.position = c + Vector3(s * 17, 10, -12); l.light_color = Color(1, 0.45, 0.08); l.omni_range = 40; l.light_energy = 0.0; n.add_child(l); _strobe.append(l)


## Dark asteroid stone, a good deal darker than the moon rock it was scanned from.
static func stone(metres: float) -> Material:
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
		b.box(Kit.worn(), Kit.at(s * 15.5, c.y + 2, c.z), Vector3(3, 28, 15), Hull.SAFETY * 0.55, 0.3)
		for k in 4: b.box(Kit.worn(), Kit.at(s * 17.3, c.y - 8 + k * 6.5, c.z), Vector3(1.2, 1.4, 16), Hull.FRAME, 0.15)
	b.box(Kit.worn(), Kit.at(0, c.y - 11.4, c.z), Vector3(34, 1.6, 20), Hull.FRAME, 0.2); b.box(Kit.worn(), Kit.at(0, c.y + 17.2, c.z - 9), Vector3(34, 2.4, 2), Hull.SAFETY * 0.5, 0.2)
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
		for k in 5: j.box(Kit.worn(), Kit.at(-11 + k * 5.5, -12, side * 1.6), Vector3(0.9, 24, 1.4), Hull.SAFETY * 0.55, 0.15)
		jaw.add_child(j.build("Jaw")); jaw.rotation.x = side * 0.17; n.add_child(jaw); _jaws.append(jaw)
		var wheel := Node3D.new(); wheel.position = Vector3(side * 19.6, c.y + 7, c.z); var w := Batch.new()
		w.cyl(Kit.worn(), Kit.at(0, 0, 0, 0, 0, 90), 1.3, 2.4, Hull.FRAME, 24, 0.1)
		for k in 8: w.box(Kit.worn(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 8), Vector3.ZERO) * Kit.at(0, 3.4, 0), Vector3(0.8, 5.4, 0.9), Hull.SAFETY * 0.6, 0.1)
		for k in 32: w.box(Kit.bare(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 32), Vector3.ZERO) * Kit.at(0, 6.3, 0), Vector3(1.6, 0.9, 1.32), Kit.STEEL * 0.8, 0.06)
		wheel.add_child(w.build("Flywheel")); n.add_child(wheel); _wheels.append(wheel)
	_slab = Node3D.new(); _slab.position = Vector3(0, c.y + 14, c.z); var rock := MeshInstance3D.new(); rock.mesh = RockView.mesh_of(2); rock.material_override = stone(0.12); rock.scale = Vector3(11.5, 7.5, 6.0); _slab.add_child(rock)
	# Something in the slab that is not rock.
	var h := Batch.new(); h.box(Kit.worn(), Kit.at(1.6, 2.4, -5.2, 8, 22, -9), Vector3(7.4, 3.0, 0.4), Kit.PAINT, 0.05); h.box(Kit.worn(), Kit.at(-3.4, 0.9, -5.3, -12, 8, 21), Vector3(3.4, 2.0, 0.3), Kit.PAINT * 0.8, 0.05)
	for k in 5: h.pipe(Kit.bare(), PackedVector3Array([Vector3(4.6 + k * 0.3, 1.6, -5.2), Vector3(6 + k * 0.4, 0.4 - k * 0.2, -5.9), Vector3(6.5 + k * 0.3, -1.2, -5.4)]), 0.09, Kit.COPPER, 8)
	_secret = Node3D.new(); _slab.add_child(_secret); _secret.rotation.x = 0.95; _secret.position = Vector3(0, 1.6, 0.6); _secret.add_child(h.build("HullPiece")); _sign(_secret, "HARROW", Kit.at(1.5, 2.55, -5.46, 188, -22, 9), 1.5, Color(0.82, 0.78, 0.68)); n.add_child(_slab)
	_dust = _particles(Color(0.45, 0.4, 0.34), 0.35, 260, 2.6, 1.0, 9.0, 70.0, -7.0); _dust.position = Vector3(0, c.y + 3, c.z); n.add_child(_dust)


# --- things that can be worked on ----------------------------------------------

func _thing(id: String) -> void:
	var s: Dictionary = WorksMap.THINGS[id]; var at: Vector3 = s.at; var n := _node("T_" + id); n.position = at; var b := Batch.new(); var lamp := Vector3(0, 1.3, 0); var face := Kit.at(0, 0.8, 0.3); var yaw := _wall_yaw(at)
	match s.kind:
		"source", "generator":
			if id == "rtg":
				b.lathe(Kit.painted(), Transform3D(), PackedVector2Array([Vector2(0.34, 0), Vector2(0.34, 0.08), Vector2(0.24, 0.12), Vector2(0.24, 0.82), Vector2(0.18, 0.9), Vector2(0.1, 0.92)]), Color(0.32, 0.31, 0.28), 24)
				for k in 12: b.box(Kit.bare(), Transform3D(Basis(Vector3.UP, k * TAU / 12), Vector3(0, 0.47, 0)) * Kit.at(0.32, 0, 0), Vector3(0.17, 0.64, 0.012), Kit.STEEL * 0.9, 0.003)
				b.cyl(Kit.glow(Color(0.35, 1, 0.6), 3.0), Kit.at(0, 0.93, 0), 0.08, 0.03, Color.WHITE, 16); lamp = Vector3(0.16, 0.95, 0); _solidify(n, Vector3(0.8, 0.95, 0.8)); face = Kit.at(0.36, 0.5, -0.1, 90)
			elif id == "tram_pack": b.box(Kit.worn(), Kit.at(0, 0.62, 0), Vector3(0.44, 1.0, 1.1), Hull.FRAME * 1.2, 0.05); b.cyl(Kit.glow(Color(0.35, 0.8, 1), 2.0), Kit.at(-0.23, 0.92, 0.32, 0, 0, 90), 0.06, 0.02, Color.WHITE, 16); lamp = Vector3(-0.1, 1.16, 0); _solidify(n, Vector3(0.6, 1.1, 1.1)); face = Kit.at(-0.225, 0.66, -0.12, -90)
			elif id == "cart": Props.sled(b); _solidify(n, Vector3(1.0, 1.15, 2.2)); lamp = Vector3(0, 1.08, 0.95); face = Kit.at(0.39, 0.66, 0.68, 90)
			else:
				b.box(Kit.worn(), Kit.at(0, 0.12, 0), Vector3(3.4, 0.24, 1.9), Hull.FRAME, 0.05); b.lathe(Kit.painted(), Kit.at(0, 1.15, 0, 0, 0, 90), PackedVector2Array([Vector2(0.3, -1.5), Vector2(0.62, -1.4), Vector2(0.72, -1.15), Vector2(0.72, 0.5), Vector2(0.5, 0.75), Vector2(0.5, 1.3), Vector2(0.24, 1.5)]), Color(0.27, 0.28, 0.24), 32)
				for k in 11: b.cyl(Kit.bare(), Kit.at(0.95 - k * 0.15, 1.15, 0, 0, 0, 90), 0.79, 0.035, Kit.STEEL * 0.7, 32, 0.01)
				for k in 5: b.cyl(Kit.bare(), Kit.at(-0.75 - k * 0.11, 1.15, 0, 0, 0, 90), 0.54, 0.06, Kit.COPPER, 28, 0.015)
				for x: float in [-1.0, 0.9]: b.box(Kit.worn(), Kit.at(x, 0.45, 0), Vector3(0.18, 0.7, 1.4), Hull.FRAME * 1.2, 0.04)
				_solidify(n, Vector3(3.4, 2.0, 1.9)); lamp = Vector3(-1.4, 1.75, 0.5); face = Kit.at(0.35, 0.72, 0.96); b.box(Kit.worn(), Kit.at(0.35, 0.72, 0.82), Vector3(0.9, 0.7, 0.24), Hull.FRAME * 1.3, 0.03)
				var fan := Node3D.new(); fan.position = Vector3(1.52, 1.15, 0); var f := Batch.new();
				for k in 9: f.box(Kit.bare(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 9), Vector3.ZERO) * Kit.at(0, 0.3, 0, 32), Vector3(0.02, 0.5, 0.14), Kit.STEEL, 0.004)
				fan.add_child(f.build("Fan")); n.add_child(fan); _turning.append([fan, Vector3.RIGHT, 22.0, "plant"])
		"junction", "relay":
			var xf := Kit.at(0, 0.92, 0, yaw); b.box(Kit.worn(), xf, Vector3(0.78, 1.15, 0.24), Hull.FRAME * 1.25, 0.03); face = xf * Kit.at(0, 0.1, 0.125); lamp = xf * Vector3(0.26, 0.6, 0.06)
			for x: float in [-0.26, 0.0, 0.26]: b.pipe(Kit.bare(), PackedVector3Array([xf * Vector3(x, -0.55, 0.0), xf * Vector3(x, -0.92, 0.0)]), 0.045, Kit.STEEL * 0.8, 10)
			for x: float in [-0.2, 0.0, 0.2]: b.cyl(Kit.bare(), xf * Kit.at(x, -0.42, 0.13, 0, 90), 0.06, 0.05, Hull.SAFETY if s.kind == "junction" else Kit.STEEL, 6, 0.008); b.cyl(Kit.rubber(), xf * Kit.at(x, -0.42, 0.158, 0, 90), 0.036, 0.006, Color(0.004, 0.004, 0.004), 14, 0.0)
			if s.kind == "relay": b.pipe(Kit.bare(), PackedVector3Array([Vector3(0, 1.45, 0), Vector3(0, 2.1, 0)]), 0.016, Kit.STEEL, 8); b.lathe(Kit.painted(), Kit.at(0, 1.98, 0) * Kit.at(0, 0, 0, yaw, 90), PackedVector2Array([Vector2(0.02, 0), Vector2(0.14, 0.04), Vector2(0.21, 0.11), Vector2(0.2, 0.115), Vector2(0.02, 0.02)]), Hull.LINER, 22)
			_solidify(n, Vector3(0.7, 1.5, 0.7))
		"tank":
			var body := Kit.at(0, 0.75, 0) if id == "main_tank" else Kit.at(0, 0.62, 0.2, 90, 0, 90); var pts := PackedVector2Array([Vector2(0.02, -0.72), Vector2(0.24, -0.68), Vector2(0.38, -0.5), Vector2(0.38, 0.5), Vector2(0.24, 0.68), Vector2(0.02, 0.72)])
			b.lathe(Kit.painted(), body, pts, Hull.FUEL * 1.1, 26); for y: float in [-0.4, 0.0, 0.4]: b.cyl(Kit.bare(), body * Kit.at(0, y, 0), 0.392, 0.04, Kit.STEEL * 0.8, 26, 0.008)
			b.pipe(Kit.rubber(), PackedVector3Array([Vector3(-0.36, 0.85, 0.1), Vector3(-0.56, 0.7, 0.15), Vector3(-0.55, 0.2, 0.2), Vector3(-0.42, 0.42, 0.42)]), 0.028, Kit.BLACK * 1.3, 9, 0.12); lamp = Vector3(-0.12, 1.5, 0) if id == "main_tank" else Vector3(-0.2, 1.04, 0.2); _solidify(n, Vector3(0.85, 1.4, 0.85) if id == "main_tank" else Vector3(0.85, 1.1, 1.5)); face = Kit.at(-0.44, 0.55, 0.3, -90)
		"bench":
			var small := id == "bench"; var w := 1.6 if small else 2.6; var top := 0.72 if small else 0.9; face = Kit.at(0.2 if small else 0.4, top + 0.2, 0.1)
			b.box(Kit.bare(), Kit.at(0, top, 0), Vector3(w, 0.05, 0.84), Kit.STEEL * 0.8, 0.012); for x: float in [-w / 2 + 0.05, w / 2 - 0.05]: b.box(Kit.worn(), Kit.at(x, top / 2, 0), Vector3(0.08, top, 0.74), Hull.FRAME, 0.02)
			b.box(Kit.worn(), Kit.at(-w * 0.22, top * 0.5, -0.05), Vector3(w * 0.45, top * 0.75, 0.6), Color(0.27, 0.26, 0.22), 0.03)
			for x: float in [-w * 0.42, w * 0.42]: b.box(Kit.bare(), Kit.at(x, top + 0.36, -0.28), Vector3(0.045, 0.7, 0.045), Kit.STEEL, 0.008)
			b.box(Kit.bare(), Kit.at(0, top + 0.7, -0.28), Vector3(w * 0.88, 0.06, 0.07), Kit.STEEL, 0.01); b.box(Kit.rubber(), Kit.at(w * 0.14, top + 0.03, 0.05), Vector3(w * 0.4, 0.012, 0.5), Kit.BLACK * 1.2, 0.004)
			var head := Node3D.new(); head.position = Vector3(0, top + 0.68, -0.18); var h := Batch.new(); h.box(Kit.worn(), Transform3D(), Vector3(0.16, 0.2, 0.18), Hull.SAFETY, 0.02); h.cyl(Kit.bare(), Kit.at(0, -0.2, 0.05), 0.02, 0.24, Kit.STEEL, 10, 0.003, 0.008); h.cyl(Kit.glow(Color(0.5, 0.85, 1), 3.0), Kit.at(0, -0.33, 0.05), 0.007, 0.03, Color.WHITE, 8); head.add_child(h.build("Head")); n.add_child(head); _levers["head_" + id] = head
			lamp = Vector3(w * 0.42, top + 0.76, -0.28); _solidify(n, Vector3(w, 1.2, 0.84))
		"cradle":
			var tall := 1.9 if id != "canary_dock" else 1.1; var back := Vector3(-0.9, 0, 0) if id == "hauler_dock" else (Vector3(0.75, 0, 0) if id == "welder_dock" else Vector3(0, 0, 0)); yaw = 90.0 if id == "hauler_dock" else (-90.0 if id == "welder_dock" else yaw); var xf := Transform3D(Basis(), back) * Kit.at(0, 0, 0, yaw)
			b.box(Kit.worn(), xf * Kit.at(0, tall / 2, 0), Vector3(0.34, tall, 0.26), Hull.FRAME * 1.2, 0.04); face = xf * Kit.at(0, tall * 0.5, 0.135); lamp = xf * Vector3(0, tall + 0.04, 0)
			for e: float in [-1, 1]: b.pipe(Kit.bare(), PackedVector3Array([xf * Vector3(e * 0.16, tall * 0.8, 0), xf * Vector3(e * 0.62, tall * 0.8, 0.05), xf * Vector3(e * 0.7, tall * 0.45, 0.38)]), 0.04, Hull.SAFETY, 10, 0.16); Kit.cables(b, xf * Vector3(e * 0.1, tall * 0.95, 0.12), xf * Vector3(e * 0.55, tall * 0.5, 0.3), 4, 0.2, _rng)
			_solidify(n, Vector3(0.7, 1.4, 0.7), back)
		"load":
			b.box(Kit.worn(), Kit.at(0, 0.12, 0), Vector3(3.4, 0.24, 1.4), Hull.FRAME, 0.05); face = Kit.at(0, 0.72, 0.74); b.box(Kit.worn(), Kit.at(0, 0.7, 0.55), Vector3(0.8, 0.8, 0.36), Hull.FRAME * 1.3, 0.03)
			for x: float in [-0.95, 0.95]: b.lathe(Kit.painted(), Kit.at(x, 0.85, 0, 0, 0, 90), PackedVector2Array([Vector2(0.2, -0.55), Vector2(0.3, -0.5), Vector2(0.58, -0.3), Vector2(0.62, 0.0), Vector2(0.58, 0.3), Vector2(0.3, 0.5), Vector2(0.2, 0.55)]), Hull.COOLANT * 1.3, 28); for k in 10: b.cyl(Kit.bare(), Transform3D(Basis(), Vector3(x, 0.85, 0)) * Transform3D(Basis(Vector3.RIGHT, k * TAU / 10), Vector3.ZERO) * Kit.at(0, 0.56, 0), 0.03, 0.16, Kit.STEEL, 6)
			_solidify(n, Vector3(3.4, 1.5, 1.4)); lamp = Vector3(0, 1.14, 0.55)
			var shaft := Node3D.new(); shaft.position = Vector3(0, 0.95, -0.1); var f := Batch.new(); f.cyl(Kit.bare(), Kit.at(0, 0, 0, 0, 0, 90), 0.09, 0.9, Kit.STEEL * 1.2, 16);
			for k in 4: f.box(Kit.bare(), Transform3D(Basis(Vector3.RIGHT, k * TAU / 4), Vector3.ZERO) * Kit.at(0, 0.11, 0), Vector3(0.3, 0.06, 0.05), Hull.SAFETY, 0.01)
			shaft.add_child(f.build("Shaft")); n.add_child(shaft); _turning.append([shaft, Vector3.RIGHT, 18.0, "pump"])
		"crusher":
			b.box(Kit.worn(), Kit.at(0, 0.45, 0), Vector3(1.8, 0.9, 0.6), Hull.FRAME * 1.2, 0.05); b.box(Kit.worn(), Kit.at(0, 0.98, -0.05, 180, -30), Vector3(1.9, 0.6, 0.08), Color(0.27, 0.26, 0.22), 0.025); for x: float in [-0.62, 0.62]: Kit.controls(b, Kit.at(x, 1.01, -0.09, 180, -30) * Kit.at(0, 0, 0.045), 0.5, 0.42, _rng)
			_solidify(n, Vector3(1.9, 1.1, 0.7)); lamp = Vector3(0, 1.26, 0.12); face = Kit.at(0, 1.05, -0.2, 180)
			var lever := Node3D.new(); lever.position = Vector3(0, 0.98, -0.1); var l := Batch.new(); l.cyl(Kit.bare(), Kit.at(0, 0.2, 0), 0.02, 0.42, Kit.STEEL * 1.2, 10); l.cyl(Kit.rubber(), Kit.at(0, 0.44, 0, 0, 0, 90), 0.035, 0.22, Hull.FUEL, 12, 0.01); lever.add_child(l.build("Lever")); n.add_child(lever); _levers["crusher"] = lever
		"door":
			_build_door(id, n)
			var box: Transform3D = {"hatch": Kit.at(-0.22, 0.75, -0.86, -90), "annex_door": Kit.at(-0.28, 1.0, -2.0, -90), "hall_door": Kit.at(3.1, 1.0, -1.72, 180)}[id]
			b.box(Kit.worn(), box, Vector3(0.44, 0.6, 0.18), Hull.FRAME * 1.3, 0.03); b.pipe(Kit.bare(), PackedVector3Array([box * Vector3(0, 0.3, 0), box * Vector3(0, 0.6, 0)]), 0.03, Kit.STEEL, 8); face = box * Kit.at(0, 0, 0.095); lamp = box * Vector3(0.1, 0.34, 0.04); b.cyl(Kit.bare(), box * Kit.at(0, -0.2, 0.1, 0, 90), 0.05, 0.04, Hull.SAFETY, 6, 0.008)
		"force": lamp = Vector3.INF; face = Kit.at(0, 0.6, 0)
		"fix": lamp = Vector3.INF; face = Kit.at(-0.8, 0.0, 0, -90)
	if not b._buffers.is_empty(): n.add_child(b.build("Body"))
	faces[id] = n.transform * face
	if s.has("parts") and s.kind != "fix": _slot(id, n, face)
	if s.kind in ["generator", "load"] or id == "tram_pack": _switch(id, n, face * Kit.at(0.32 if id != "cart" else 0.18, 0.0, 0.0))
	if lamp != Vector3.INF: var l := Batch.new(); l.cyl(Kit.glow(Color(1, 0.12, 0.05), 5.0), Transform3D(), 0.028, 0.05, Color.WHITE, 12, 0.01); var m := l.build("Lamp", false); m.position = lamp; n.add_child(m); _lamps[id] = m


## The bay a part seats in: a dark recess, the part itself once fitted, and a cover that
## hangs open until it is.
func _slot(id: String, n: Node3D, face: Transform3D) -> void:
	var list: Array[String] = []
	for p: String in WorksMap.THINGS[id].parts: for k in int(WorksMap.THINGS[id].parts[p]): list.append(p)
	var wide := 0.17 * list.size() + 0.05; var b := Batch.new(); b.box(Kit.rubber(), face * Kit.at(0, 0, 0.004), Vector3(wide, 0.22, 0.012), Color(0.006, 0.006, 0.006), 0.0, 0.0); for y: float in [-0.115, 0.115]: b.box(Kit.bare(), face * Kit.at(0, y, 0.012), Vector3(wide + 0.03, 0.02, 0.03), Kit.STEEL, 0.004)
	for x: float in [-1, 1]: b.box(Kit.bare(), face * Kit.at(x * wide / 2, 0, 0.012), Vector3(0.02, 0.24, 0.03), Kit.STEEL, 0.004)
	n.add_child(b.build("Bay", false)); var fitted: Array[Node3D] = []
	for k in list.size(): var p := Props.part_node(list[k]); p.transform = face * Kit.at((k - (list.size() - 1) / 2.0) * 0.17, 0, 0.03, 0, 0, 0) * (Transform3D(Basis.from_scale(Vector3(0.8, 0.8, 0.5)), Vector3.ZERO)); n.add_child(p); fitted.append(p)
	_slots[id] = fitted; var lid := Node3D.new(); lid.transform = face * Kit.at(0, 0.13, 0.02); var c := Batch.new(); c.box(Kit.worn(), Kit.at(0, -0.125, 0.045), Vector3(wide + 0.05, 0.25, 0.016), Hull.PRIMER * 1.1, 0.006); c.box(Kit.bare(), Kit.at(0, -0.21, 0.06), Vector3(0.08, 0.02, 0.025), Kit.STEEL, 0.005); lid.add_child(c.build("Lid")); n.add_child(lid); _lids[id] = lid


func _switch(id: String, n: Node3D, at: Transform3D) -> void:
	var b := Batch.new(); b.box(Kit.worn(), at * Kit.at(0, 0, 0.01), Vector3(0.1, 0.24, 0.03), Kit.BLACK * 2, 0.008); n.add_child(b.build("SwitchPlate", false)); var turn := Node3D.new(); turn.transform = at * Kit.at(0, 0, 0.03); var l := Batch.new(); l.box(Kit.bare(), Kit.at(0, 0.0, 0.05), Vector3(0.02, 0.02, 0.1), Kit.STEEL * 1.2, 0.004); l.box(Kit.painted(), Kit.at(0, 0.0, 0.11), Vector3(0.07, 0.03, 0.03), Hull.FUEL * 1.4, 0.01); var pivot := Node3D.new(); pivot.add_child(l.build("Handle", false)); turn.add_child(pivot); n.add_child(turn); _levers[id] = pivot


func _solidify(n: Node3D, size: Vector3, off := Vector3.ZERO) -> void: _block(n.position + off + Vector3(0, size.y / 2, 0), size)


## Turn a wall box to face out of whichever wall it is nearest.
func _wall_yaw(at: Vector3) -> float:
	var r: Array = WorksMap.ROOMS.get(WorksMap.room_at(at), ["", at.x - 9, at.z - 9, at.x + 9, at.z, 0, ""]); var gaps := [at.z - r[2], r[4] - at.z, at.x - r[1], r[3] - at.x]
	return [0.0, 180.0, 90.0, -90.0][gaps.find(gaps.min())]


func _build_door(id: String, n: Node3D) -> void:
	var spec: Array = {"hatch": [Vector3(0.10, 1.2, 1.2), Vector3(0, 0, 1.15)], "annex_door": [Vector3(0.20, 2.75, 2.9), Vector3(0, 2.6, 0)], "hall_door": [Vector3(5.0, 4.2, 0.5), Vector3(0, 4.05, 0)]}[id]
	var size: Vector3 = spec[0]; var leaf := Node3D.new(); leaf.name = "Leaf"; var b := Batch.new(); var turned := size.z > size.x; var w := maxf(size.x, size.z); var deep := minf(size.x, size.z); var xf := Kit.at(0, 0, 0, 90) if turned else Transform3D()
	b.box(Kit.worn(), xf * Kit.at(0, size.y / 2, 0), Vector3(w, size.y, deep), Hull.FRAME * 1.4, 0.04)
	for f: float in [-1, 1]:
		var on := xf * (Kit.at(0, 0, f * deep / 2) if f > 0 else Kit.at(0, 0, f * deep / 2, 180))
		for k in 4: b.box(Kit.worn(), on * Kit.at(-w * 0.375 + k * w * 0.25, size.y / 2, 0.02), Vector3(w * 0.035, size.y * 0.94, 0.06), Hull.FRAME * 1.2, 0.01)
		for y: float in [0.12, 0.88]: b.box(Kit.worn(), on * Kit.at(0, size.y * y, 0.02), Vector3(w * 0.96, size.y * 0.05, 0.07), Hull.FRAME * 1.2, 0.01)
		b.box(Kit.painted(), on * Kit.at(0, size.y * 0.5, 0.012), Vector3(w * 0.94, size.y * 0.08, 0.02), Hull.SAFETY, 0.004)
	leaf.add_child(b.build("LeafMesh")); n.add_child(leaf); leaf.set_meta("slide", spec[1]); _doors[id] = leaf; var body := StaticBody3D.new(); body.name = "Stop"; n.add_child(body); _block(Vector3(0, size.y / 2, 0), size + Vector3(0.05, 0, 0.05), body)


## Heaps to strip, and the things in the way, which are heaps with a purpose.
func _wreckage(k: int, s: Dictionary) -> WorksWreck:
	# In a narrow way it has been shoved along the wall, never left across it.
	var room := WorksMap.room_at(s.at); var turn := 0.0 if s.has("thing") else ((PI / 2 if room == "lane" else 0.0) + _rng.randf_range(-0.04, 0.04) if room in ["lane", "spur"] else _rng.randi_range(0, 3) * PI / 2 + _rng.randf_range(-0.2, 0.2))
	var w := WorksWreck.new(); w.setup(k, s, turn); add_child(w); return w


## The fixing or freed piece nearest the middle of view and within reach, or {}: scrap,
## piece, hold (-1 when the piece is free), and where.
func aim(sim: WorksSim, eye: Vector3, ahead: Vector3) -> Dictionary:
	var best := {}; var least := 0.42; var reach := 3.2 if sim.droids[sim.player].kind == "hauler" else 2.5
	for k in wrecks.size():
		if not sim.scrap[k].left or (sim.scrap[k].at as Vector3).distance_to(eye) > 4.0: continue
		for p in wrecks[k].bodies.size():
			if not sim.scrap[k].pieces[p] or sim.covered(k, p): continue
			var free := sim.holding(k, p) == 0
			for h: int in ([-1] if free else range(sim.scrap[k].holds[p].size())):
				if h >= 0 and sim.scrap[k].holds[p][h] >= 1.0: continue
				var at := wrecks[k].where(p, h); var to := at - eye
				if to.length() > reach: continue
				var off := ahead.angle_to(to) * (0.75 if free else 1.0) + to.length() * 0.02
				if off < least: least = off; best = {"scrap": k, "piece": p, "hold": h, "where": at}
	return best


## Small loose things that roll and ring when something walks into them.
func _litter() -> void:
	var spots: Array[Array] = []
	for k in 34: spots.append([["bolt", "clip", "tile", "canister"][k % 4], Vector3(_rng.randf_range(-3.6, 0.0), 0.3, _rng.randf_range(4, 136))])
	for t in 2:
		for s: float in [-1, 1]:
			for k in 4: var x := 22.3 + t * 3.4; spots.append(["bowl", Vector3(x + s * 0.32, 0.84, 85.6 + k * 0.68)]); spots.append(["cup", Vector3(x + s * 0.12, 0.88, 85.75 + k * 0.68)])
	for k in 12: spots.append([["bolt", "clip", "tile"][k % 3], Vector3(_rng.randf_range(9, 16.4), 0.3, _rng.randf_range(83.4, 87.5))])
	for k in 10: spots.append([["bolt", "clip"][k % 2], Vector3(_rng.randf_range(-12, 10), 0.3, _rng.randf_range(148.5, 154))])
	for k in 8: spots.append([["clip", "tile"][k % 2], Vector3(_rng.randf_range(6, 28), 0.3, _rng.randf_range(79, 81))])
	for s: Array in spots:
		var m := Batch.new(); var shape: Shape3D; var weight := 0.4
		match s[0]:
			"bolt": m.cyl(Kit.joint(), Transform3D(), 0.018, 0.09, Kit.STEEL, 8); m.cyl(Kit.joint(), Kit.at(0, 0.045, 0), 0.034, 0.025, Kit.STEEL, 6); shape = CylinderShape3D.new(); shape.radius = 0.034; shape.height = 0.1
			"clip": m.box(Kit.joint(), Transform3D(), Vector3(0.12, 0.03, 0.05), Hull.SAFETY, 0.006); m.box(Kit.joint(), Kit.at(0.04, 0.03, 0), Vector3(0.03, 0.05, 0.05), Kit.STEEL, 0.005); shape = BoxShape3D.new(); shape.size = Vector3(0.12, 0.05, 0.05)
			"tile": m.box(Kit.skin(), Transform3D(), Vector3(0.3, 0.02, 0.24), Hull.LINER * 0.8, 0.005); shape = BoxShape3D.new(); shape.size = Vector3(0.3, 0.03, 0.24); weight = 0.8
			"canister": m.lathe(Kit.skin(), Transform3D(), PackedVector2Array([Vector2(0.05, -0.12), Vector2(0.07, -0.1), Vector2(0.07, 0.09), Vector2(0.03, 0.12), Vector2(0.03, 0.15), Vector2(0.0, 0.15)]), Hull.COOLANT * 1.4, 14); shape = CylinderShape3D.new(); shape.radius = 0.07; shape.height = 0.25; weight = 1.2
			"bowl": m.lathe(Kit.joint(), Transform3D(), PackedVector2Array([Vector2(0.03, -0.025), Vector2(0.05, -0.025), Vector2(0.095, 0.025), Vector2(0.09, 0.026), Vector2(0.045, -0.015), Vector2(0.0, -0.015)]), Color(0.5, 0.48, 0.42), 18); shape = CylinderShape3D.new(); shape.radius = 0.09; shape.height = 0.05; weight = 0.3
			"cup": m.lathe(Kit.skin(), Transform3D(), PackedVector2Array([Vector2(0.03, -0.045), Vector2(0.036, 0.045), Vector2(0.031, 0.045), Vector2(0.026, -0.036), Vector2(0.0, -0.036)]), [Hull.FUEL, Hull.COOLANT, Hull.LINER][_rng.randi() % 3], 14); shape = CylinderShape3D.new(); shape.radius = 0.036; shape.height = 0.09; weight = 0.2
		loose(m.build("Loose", false), shape, s[1], weight, Vector3(0, _rng.randf() * TAU, 0 if s[0] in ["bowl", "cup"] else 1.4))


func loose(mesh: Node3D, shape: Shape3D, at: Vector3, weight: float, turn := Vector3.ZERO) -> RigidBody3D:
	var r := RigidBody3D.new(); var c := CollisionShape3D.new(); c.shape = shape; r.add_child(c); r.add_child(mesh); r.position = at; r.rotation = turn; r.mass = weight; r.collision_layer = LOOSE; r.collision_mask = 1 | LOOSE; r.linear_damp = 0.4; r.angular_damp = 0.8; r.continuous_cd = true; add_child(r); return r


# --- keeping up with the rules -------------------------------------------------

func follow(sim: WorksSim, dt: float) -> Array[Vector3]:
	_clock += dt; var struck: Array[Vector3] = []
	for section: String in lights:
		var want := 1.0 if sim.lit(section) else 0.0; _level[section] = 0.0 if want == 0.0 else _level[section] + dt
		for l: Dictionary in lights[section]:
			var age: float = _level[section] - l.delay; var on := 0.0 if want == 0.0 or age < 0.0 else (1.0 if age > 0.8 or sin(age * 60.0 + l.delay * 9.0) > 0.2 else 0.15)
			# Tired fittings keep stuttering long after they have struck.
			if on > 0.5 and l.mood < 1.0: var n := sin(_clock * 1.3 + l.delay * 31.0) + sin(_clock * 0.37 + l.delay * 7.0); if n > 1.0 + l.mood * 0.9: on = 0.12 if sin(_clock * 47.0 + l.delay) > -0.3 else 0.8
			if on > 0.0 and not l.struck: l.struck = true; struck.append(l.at)
			if want == 0.0: l.struck = false
			for k in (l.lights as Array).size(): (l.lights[k] as Light3D).light_energy = l.full[k] * on; (l.lights[k] as Light3D).visible = on > 0.0
			(l.tube as MeshInstance3D).visible = on > 0.1
	for id: String in _doors:
		var leaf := _doors[id]; var t: Dictionary = sim.things[id]; var open := 1.0 if t.open else (smoothstep(0.0, 1.0, t.work) if t.on and t.fitted and sim.live(id) else 0.0)
		leaf.position = leaf.position.move_toward((leaf.get_meta("slide") as Vector3) * open, dt * 2.5); (leaf.get_parent().get_node("Stop").get_child(0) as CollisionShape3D).disabled = t.open
	gave.clear()
	for k in wrecks.size():
		if not sim.scrap[k].left and wrecks[k].has_meta("over"): continue
		# A piece goes with whoever took it: the player's hands, or the droid working there.
		var to := hand
		if taker != k:
			for d in sim.droids:
				if d.id != sim.player and d.awake and (d.at as Vector3).distance_to(sim.scrap[k].at) < 2.6: var who := d; to = func() -> Transform3D: return Transform3D(Basis(Vector3.UP, who.yaw), who.at + Vector3(0, 0.9, 0))
		gave.append_array(wrecks[k].keep(sim.scrap[k], to, dt))
		if not sim.scrap[k].left: wrecks[k].set_meta("over", true)
	for id: String in _slots:
		var fitted: bool = sim.things[id].fitted
		for n in _slots[id].size(): (_slots[id][n] as Node3D).visible = fitted or n < int(seated.get(id, 0))
		_lids[id].rotation.x = lerp_angle(_lids[id].rotation.x, 0.0 if fitted else -2.1, minf(1.0, dt * 6.0)); _lids[id].get_child(0).visible = true
	for id: String in _levers:
		if id == "crusher": _levers[id].rotation.x = lerpf(_levers[id].rotation.x, 0.7 - sim.lever * 0.28, minf(1, dt * 8)); continue
		if id.begins_with("head_"): var bench := id.trim_prefix("head_"); _levers[id].position.x = sin(_clock * 2.2) * 0.4 * float(sim.flags.has("making")) if sim.working(bench) else _levers[id].position.x; continue
		_levers[id].rotation.x = lerpf(_levers[id].rotation.x, -0.75 if sim.things[id].on else 0.75, minf(1, dt * 12))
	for t in _turning:
		var speed: float = t[0].get_meta("speed", 0.0); var going: bool = sim.output(t[3]) > 0.0 if sim.spec(t[3]).kind == "generator" else sim.working(t[3]); speed = move_toward(speed, t[2] if going else 0.0, dt * 5.0); t[0].set_meta("speed", speed); (t[0] as Node3D).rotate_object_local(t[1], speed * dt)
	for id: String in _lamps:
		var col := Color(1, 0.12, 0.05)
		if sim.things[id].fitted: col = Color(1, 0.6, 0.15)
		if sim.live(id) and sim.things[id].fitted and (sim.things[id].on or sim.spec(id).kind == "junction"): col = Color(0.35, 1, 0.55)
		_lamps[id].mesh.surface_set_material(0, Kit.glow(col, 5.0)); _lamps[id].visible = col.g > 0.3 or fmod(_clock, 1.4) < 0.9
	_spray.emitting = not sim.things.leak.done; _show_cables(sim)
	for k in 2:
		_wheels[k].rotation.x += sim.spin * dt * 3.2; var bite := sin(_wheels[0].rotation.x * 1.5) * 0.07 * minf(1.0, sim.spin * 1.6); _jaws[k].rotation.x = (-1.0 if k == 0 else 1.0) * (0.17 + bite)
	if sim.spin > 0.3: _slab.position.y = maxf(-13.5, _slab.position.y - dt * 0.05 * sim.spin); _slab.position.x = sin(_clock * 23.0) * 0.05 * sim.spin
	_secret.visible = sim.flags.has("crushing"); _dust.emitting = sim.spin > 0.35
	for k in 2: _strobe[k].light_energy = 9.0 * maxf(0.0, sin(_clock * 4.0 + k * PI)) if sim.lever > 0 or sim.spin > 0.05 else 0.0
	return struck


## Remember the way a cable was actually carried, so it lies where it was dragged.
func keep_trace(a: String, b: String, points: PackedVector3Array) -> void: _traces["%s>%s" % [a, b]] = points


func _show_cables(sim: WorksSim) -> void:
	var seen := {}
	for c in sim.cables:
		var key := "%s>%s" % [c.a, c.b]; seen[key] = true
		if not _cables.has(key): _cables[key] = laid(faces[c.a].origin, faces[c.b].origin, _traces[key]) if _traces.has(key) else cable_mesh(faces[c.a].origin, faces[c.b].origin, c.path, hash(key)); add_child(_cables[key])
	for key: String in _cables.keys():
		if not seen.has(key): _cables[key].queue_free(); _cables.erase(key); _traces.erase(key)


## A cable from a socket, along where it was dropped, up to where it ends.
static func laid(a: Vector3, b: Vector3, trace: PackedVector3Array) -> MeshInstance3D:
	var pts := PackedVector3Array([a, a.lerp(trace[0] if trace.size() > 0 else b, 0.25) + Vector3(0, -a.y * 0.6, 0)]); pts.append_array(trace)
	var last := trace[trace.size() - 1] if trace.size() > 0 else a; var drop := minf(0.5, last.distance_to(b) * 0.2)
	pts.append(last.lerp(b, 0.55) - Vector3(0, drop, 0)); pts.append(b); var batch := Batch.new(); batch.pipe(Kit.tyre(), pts, 0.022, Color(0.40, 0.14, 0.03), 8, 0.2); return batch.build("Cable")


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
