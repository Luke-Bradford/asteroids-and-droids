class_name MillPlot
extends Node3D
## The bed in the garden as it is seen: how dark the soil is where it is wet, what has come up in it, its lamps, the blocks of ice laid at its
## foot, and K-2 going round it once it lives here. What grows and why is MillGarden's business. Stands in the middle of the bed.

const PATH := "res://assets/models/garden/garden.glb"
## What is sown in each piece, and where the first of them lies: by the shoot. Pieces stand a little apart.
const SORTS: Array[String] = ["Wheat", "Beans", "Greens", "Wheat", "Wheat", "Beans", "Greens", "Wheat", "Greens"]
const SHOOT := Vector2(-1.5, -1.7)
const APART := 0.10
## How far apart each sort stands, between which rings, clear of the roots, and how near the shoot anything is put.
const STANDS := {"Wheat": 0.135, "Beans": 0.27, "Greens": 0.235}
const RINGS := Vector2(1.42, 2.60)
const CLEAR := 0.42
## Eaten, or gold when it is ripe: what the leaf of each turns by.
const TURNS := {"Wheat": 1.0, "Beans": 0.12, "Greens": 0.0}
## Plants are drawn on a layer of their own, or the wet in the soil would be painted over them too.
const LAYER := 1 << 9
const DOTS := 192
## How brightly each of its lamps burns.
const BURNS := 15.0

var game: MillGame
var fellow := MillFellowBody.new()
var _sorts := {}
## For each sort, every plant there is: [which piece, where, how it is turned, how big, how it differs].
var _all := {}
var _seen: Array[float] = []
var _damp := Decal.new()
var _dark: Image
var _was := -1.0
var _sun: Array[SpotLight3D] = []


func setup(g: MillGame) -> void:
	game = g; position = MillGarden.MIDDLE; _seen.resize(MillGarden.PLOTS); _seen.fill(-1.0); _lay()
	for kind: String in STANDS:
		var mesh: Mesh = (g.view.hall.pieces[kind] as Mesh).duplicate(); var m := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true
		for k in mesh.get_surface_count(): mesh.surface_set_material(k, _leaf(kind, mesh.surface_get_material(k)))
		mm.mesh = mesh; mm.instance_count = (_all[kind] as Array).size(); mm.visible_instance_count = 0; m.multimesh = mm; m.layers = LAYER; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.visible = false; add_child(m); _sorts[kind] = m
	_dark = Image.create(DOTS, DOTS, false, Image.FORMAT_RGBA8); _dark.fill(Color(0.03, 0.022, 0.015, 0.0)); _damp.size = Vector3(5.6, 0.7, 5.6); _damp.position.y = 0.45; _damp.cull_mask = 1; _damp.visible = false; _damp.upper_fade = 0.02; _damp.lower_fade = 0.02; add_child(_damp)
	for k in 3:
		var a := k * TAU / 3.0 + 0.5; var l := SpotLight3D.new(); l.position = Vector3(cos(a) * 4.2, 9.7, sin(a) * 4.2); l.basis = Basis.looking_at(Vector3(0, 0.5, 0) - l.position); l.spot_angle = 19.0; l.spot_range = 13.0; l.spot_attenuation = 0.5; l.light_color = Color(1.0, 0.90, 0.80); l.light_energy = 0.0; l.shadow_enabled = k == 0 and g.settings.quality > 0; l.visible = false; l.set_meta("throws", ["bed", BURNS]); add_child(l); _sun.append(l)
	add_child(fellow); fellow.setup(g, Vector3.ZERO, true); fellow.top_level = true; fellow.global_transform = Transform3D.IDENTITY


static func _leaf(kind: String, was: Material) -> ShaderMaterial:
	var name := was.resource_name if was != null else ""; var m := ShaderMaterial.new(); m.shader = load("res://mill/leaf.gdshader")
	if name == "bark": m.set_shader_parameter("young", Color(0.30, 0.24, 0.17)); m.set_shader_parameter("grown", Color(0.30, 0.24, 0.17)); m.set_shader_parameter("shines", 0.1); return m
	m.set_shader_parameter("turns", 1.0 if name == "straw" and kind == "Wheat" else TURNS[kind])
	if kind == "Greens": m.set_shader_parameter("young", Color(0.42, 0.52, 0.27)); m.set_shader_parameter("grown", Color(0.29, 0.39, 0.20)); m.set_shader_parameter("shines", 0.50)  # a leaf sends back half as much red as green, and a third as much blue
	elif name == "straw": m.set_shader_parameter("grown", Color(0.22, 0.38, 0.10))
	return m


## How high the soil stands, so far out: as the bed is modelled.
static func soil(r: float) -> float: return lerpf(0.58, 0.47, (r - 0.7) / 1.1) if r < 1.8 else lerpf(0.47, 0.40, (r - 1.8) / 0.96)
static func middle(k: int) -> float: return SHOOT.angle() + TAU / MillGarden.PLOTS * k
## Which piece lies that way from the middle.
static func piece(a: float) -> int: return posmod(roundi((a - SHOOT.angle()) / (TAU / MillGarden.PLOTS)), MillGarden.PLOTS)


## Where everything will stand. It is the same bed each time.
func _lay() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 40; for kind: String in STANDS: _all[kind] = []
	for k in MillGarden.PLOTS:
		var kind := SORTS[k]; var step: float = STANDS[kind]; var r := RINGS.x
		while r <= RINGS.y:
			var half := PI / MillGarden.PLOTS - APART * 0.5 / r; var many := maxi(1, floori(half * 2.0 * r / step))
			for j in many:
				var a := middle(k) - half + (j + 0.5) * half * 2.0 / many; var p := Vector2.from_angle(a) * r + Vector2(rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * step * 0.13; var big := rng.randf_range(0.82, 1.12); var turn := rng.randf() * TAU; var own := Vector3(rng.randf(), rng.randf(), rng.randf())
				if p.distance_to(SHOOT) > CLEAR: _all[kind].append([k, Vector3(p.x, soil(p.length()) - 0.005, p.y), turn, big, own])
			r += step * 0.95


func step() -> void:
	if game.follows(): return
	for id: int in game.things: if game.sim.items[id].kind == MillFloe.BLOCK and game.sim.items[id].where == "world": var t: MillItem = game.things[id]; if MillGarden.by_it(t.position, MillGarden.DRINKS + 1.0): game.sim.items[id].at = t.position


func show_as(dt: float) -> void:
	var s := game.sim; var g := s.garden; fellow.show_as(dt)
	for id: int in game.things.keys(): if s.items[id].kind == MillFloe.BLOCK and s.items[id].where == "gone": game.lost(id); game._forget(id)
	for id: int in game.things: if s.items[id].kind == MillFloe.BLOCK: var t: MillItem = game.things[id]; var u := pow(maxf(0.02, s.items[id].fuel), 1.0 / 3.0); if absf(t.model.scale.x - u) > 0.004: t.model.scale = Vector3.ONE * u; t.model.position = Vector3(0, -0.28 * (1.0 - u), 0)
	var on := g.lamps() > 0.0 and s.working("commons"); for l in _sun: l.visible = on or l.light_energy > 0.02; l.light_energy = move_toward(l.light_energy, BURNS * s.pace("commons") if on else 0.0, dt * 9.0 if dt > 0.0 else 99.0)
	game.view.crew.also.bed = Color.WHITE * (_sun[0].light_energy / BURNS)
	if absf(g.wet - _was) > MillFloe.KG * 0.04 or (g.wet != _was and g.wet in [0.0, MillGarden.NEEDS]): _was = g.wet; _wets()
	var changed := false; for k in MillGarden.PLOTS: if absf(g.plots[k] - _seen[k]) > 0.004 or (g.plots[k] != _seen[k] and g.plots[k] == 1.0): _seen[k] = g.plots[k]; changed = true
	if changed: _comes_up()


## The wet goes out from the rim of each piece, and has no straight edge.
func _wets() -> void:
	var g := game.sim.garden; _damp.visible = g.wet > 0.0; if not _damp.visible: return
	var lumps := FastNoiseLite.new(); lumps.frequency = 0.035; lumps.seed = 7
	for y in DOTS: for x in DOTS:
		var p := (Vector2(x + 0.5, y + 0.5) / DOTS - Vector2(0.5, 0.5)) * 5.6; var r := p.length(); if r > 2.76: continue
		var n := lumps.get_noise_2d(x, y); var a := p.angle() + n * 0.35; var at := (a - SHOOT.angle()) / (TAU / MillGarden.PLOTS); var k := roundi(at); var off := at - k; var here := g.damp(posmod(k, MillGarden.PLOTS)); var next := g.damp(posmod(k + (1 if off > 0.0 else -1), MillGarden.PLOTS)); var much := lerpf(here, next, smoothstep(0.30, 0.70, absf(off)))
		var u := smoothstep(0.0, 0.35, much * 1.5 - (2.72 - r) / 2.72 * 0.75 + n * 0.25) * float(much > 0.0); _dark.set_pixel(x, y, Color(0.03, 0.022, 0.015, 0.88 * u))
	# A decal keeps its own copy of the picture it was given, so it has to be given another.
	_damp.texture_albedo = ImageTexture.create_from_image(_dark)


func _comes_up() -> void:
	var g := game.sim.garden
	for kind: String in _sorts:
		var m: MultiMeshInstance3D = _sorts[kind]; var n := 0
		for e: Array in _all[kind]:
			var v := clampf(g.plots[e[0]] * 1.12 - 0.12 * (e[4] as Vector3).x, 0.0, 1.0); if v < 0.015: continue
			var u := lerpf(0.10, 1.0, 1.0 - pow(1.0 - minf(1.0, v / 0.85), 1.6)) * float(e[3]); m.multimesh.set_instance_transform(n, Transform3D(Basis(Vector3.UP, e[2]).scaled(Vector3(lerpf(0.6, 1.0, v), 1.0, lerpf(0.6, 1.0, v)) * u), e[1])); m.multimesh.set_instance_custom_data(n, Color(v, (e[4] as Vector3).y, (e[4] as Vector3).z, 1.0)); n += 1
		m.multimesh.visible_instance_count = n; m.visible = n > 0
