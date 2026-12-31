class_name MillKettleRoom
extends Node3D
## The Kettle as one is aboard her: a passage, the mess at the end of it, and the ice on them. How the ice moves is MillKettle's business.
## Built the first time anybody comes near. Nothing falls here, and there is no light but what is brought.

const PATH := "res://assets/models/kettle/kettle.glb"
## The passage and the mess as they are seen, with skins of their own (tools/blender/mess.py).
const MESS := "mess"
## And what is behind them: the long way, the sleeping places, the plant's room and the hold (tools/blender/aft.py).
const AFT := "aft"
## What of her takes hoar: bare metal, and the leaves. Cloth does not.
const TAKES: Array[String] = ["kettle_bare", "kettle_leaf"]
## The first of her wheels in MillLock.WHEELS: the hatch from outside, from inside, and the inner door from the passage and from the mess.
const FIRST := 14
const TURNS := 2.0
## Where one comes to who has stopped for cold: on the sill, outside.
const WAKES := MillKettle.AT + Vector3(0, 0.05, 1.2)
## How far a leaf goes aside, and how far off its middle plane the clear ice on the inner door begins.
const ASIDE := 1.14
const GLAZE := 0.10
## How tall feathers are when a skin is whole. Hoar is nine parts nothing.
const TALL := 0.062
## Feathers on each thing that has them, at the best graphics.
const MANY := {"hatch": 4800, "hoops": 4400, "door": 3400, "window": 1100, "rims": 900}
## How much of a skin there always is where the passage meets the dark: round the frames of its two doors, and on what is led along its crown.
const OLD := 0.55
## Where the window's seal lets damp by: along and up from the middle of the pane, and how far round it is felt, in metres.
const LEAKS: Array[Vector3] = [Vector3(-1.10, -0.50, 0.40), Vector3(1.22, -0.12, 0.24), Vector3(0.30, -0.56, 0.30), Vector3(0.86, 0.56, 0.26), Vector3(-1.21, 0.34, 0.16)]
## The window's pane, in metres; and how much of the wall round it the crust on its frame is laid over: along, out of the wall, and up.
const PANE := Vector2(2.40, 1.10)
const CRUST := Vector3(3.10, 0.34, 1.80)
## How many shapes of tuft there are, and how many of each hundred are of each.
const SHAPES: Array[int] = [46, 36, 18]
## Kilograms a second going over that fill the passage with as many bright grains as it ever has.
const BUSY := 0.20

var game: MillGame
var _built := false
var fitted: Fitted
## Made with the rest of her, when somebody first comes near.
var long_way: MillLongWay
var aft: MillAftRoom
var _leaves: Array[AnimatableBody3D] = []
var _hubs: Array[Node3D] = []
var _was := [-1.0, -1.0]
var _clicked := [0, 0]
## What the feathers on each thing are drawn with, the bare metal that whitens under them, and the clear ice on the inner door.
var _hoar := {}
var _skins := {}
var _glaze: MeshInstance3D
var _ice: ShaderMaterial
var _dust: GPUParticles3D
var _rime: ShaderMaterial
## The frost on the frame of the window, laid on it like paint: thick at the seal and thinning outward. It has no edges of its own to flicker.
var _crust: Decal
## How much ice there was on the inner door a while ago, and how fast it has been going since.
var _had := 0.0
var _goes := 0.0
var _seen := {}


func setup(g: MillGame) -> void: game = g; position = MillKettle.AT


func here() -> bool: return MillKettle.within(game.body.position)
## Somebody is, whichever of the two.
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillKettle.within(game.net.mate.at)
## How far round a wheel has been wound.
func round_of(k: int) -> float: return (aft.round_of(k) if _built else 0.0) if k >= MillAftRoom.FIRST else game.sim.kettle.leaf[(k - FIRST) / 2] * TURNS


# --- as it is built ---------------------------------------------------------------------------------

func _build() -> void:
	var hall := game.view.hall; fitted = Fitted.new(MESS); await game.ahead.breath()
	if not hall.pieces.has("KettlePass"): hall._load(PATH)
	if not hall.pieces.has("AftBeds"): hall._load(MillAftRoom.PATH); MillKettleHull.worn(hall)
	hall.wear(fitted, {}, true); hall.wear(Fitted.new(AFT), {}, true); await game.ahead.breath()
	var was := hall.filth; hall.filth = 0.25; hall.aired = false
	var passage := _put("KettlePass", Vector3.ZERO); var mess := _put("KettleMess", Vector3.ZERO); for more: String in ["KettlePorch", "KettleWare"]: await game.ahead.breath(); _put(more, Vector3.ZERO)
	MillSolid.like(_put("KettleTable", Vector3(0.6, 0, -15.9)))
	await game.ahead.breath(); _shell(); await game.ahead.breath(); var door: float = MillKettle.FACES[MillKettle.DOOR][1].z
	for w in 2:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_mask = 0; b.position.z = 0.0 if w == 0 else door; add_child(b); var m := _put("KettleLeaf", Vector3.ZERO, 0.0, true); m.reparent(b, false); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(1.10, 2.1, 0.09); c.shape = x; c.position.y = 1.06; b.add_child(c); b.set_meta("hoar", MillKettle.WAYS[w]); _leaves.append(b)
	for k in 4:
		var at := MillLock.grip(FIRST + k) - MillKettle.AT; var h := Node3D.new(); h.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[FIRST + k][1])), at); add_child(h); _put("KettleHub", Vector3.ZERO).reparent(h, false); var rim := Node3D.new(); h.add_child(rim); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(rim, false); _hubs.append(rim)
	hall.filth = was; hall.aired = true
	# Toward the passage is -z from the hatch and +z from the inner door. It grows out into the room, and leans to where it comes from.
	await _feathers("hatch", _leaves[0].get_child(0), _leaves[0], TAKES, func(p: Vector3, n: Vector3) -> float: return (0.35 + 0.65 * _rimmed(p)) if n.z < -0.4 else 0.0, Vector3.FORWARD)
	await _feathers("door", _leaves[1].get_child(0), _leaves[1], TAKES, func(p: Vector3, n: Vector3) -> float: return (0.35 + 0.65 * _rimmed(p)) if n.z > 0.4 else 0.0, Vector3.BACK)
	await _feathers("hoops", passage, self, TAKES, func(p: Vector3, n: Vector3) -> float: return 0.0 if p.z > -0.05 or p.z < door + 0.3 or absf(p.x) > 1.21 or n.dot(Vector3(-p.x, 1.1 - p.y, 0)) < -0.2 else (1.0 if p.z > -0.45 else 0.55), Vector3.FORWARD)
	await _feathers("window", mess, self, TAKES, func(p: Vector3, n: Vector3) -> float: return _leaks(p) * smoothstep(0.045, 0.0, maxf(absf(p.x) - PANE.x * 0.5, absf(p.y - 1.5) - PANE.y * 0.5)) if p.z < -19.0 and absf(p.x) < 1.6 and n.z > -0.2 else 0.0, Vector3.BACK, 0.42)
	var patchy := FastNoiseLite.new(); patchy.seed = 12; patchy.frequency = 1.1
	await _feathers("rims", passage, self, ["kettle_bare", "copper", "alu", "lagging"] as Array[String], func(p: Vector3, _n: Vector3) -> float: var in_ := smoothstep(0.75, 0.10, -p.z) + 0.45 * smoothstep(0.50, 0.12, p.z - door); return in_ * smoothstep(0.02, 0.34, patchy.get_noise_3dv(p * 2.0)) * (1.0 if absf(p.x) < 0.72 or p.y > 2.4 else 0.0), Vector3.FORWARD)
	await game.ahead.breath(); _whitens("hatch", _leaves[0].get_child(0)); _whitens("door", _leaves[1].get_child(0)); _whitens("hoops", passage)
	_glazed(door); _grains(door); _ferns(); _crusted(); _weightless(); long_way = MillLongWay.new(); aft = MillAftRoom.new(); add_child(long_way); add_child(aft); await game.ahead.breath(); await long_way.setup(self); await game.ahead.breath(); await aft.setup(self); _built = true; show_as(0.0)


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


## What is walked on and bumped into, all of it plain; and her hull, which is only there to keep the sun out.
func _shell() -> void:
	var p := MillKettle.PASSAGE; var m := MillKettle.MESS; var solid := func(from: Vector3, to: Vector3) -> void: MillSolid.box(self, (to - from).abs(), (from + to) * 0.5)
	solid.call(Vector3(-1.6, -0.3, 2.1), Vector3(1.6, 0, 0)); solid.call(Vector3(-1.4, -0.3, 0), Vector3(1.4, 0, p.position.z)); solid.call(Vector3(-1.4, 2.42, 0.1), Vector3(1.4, 2.8, p.position.z)); solid.call(Vector3(-3.7, -0.3, p.position.z), Vector3(3.7, 0, m.position.z)); solid.call(Vector3(-3.7, 2.75, -12), Vector3(3.7, 3.1, m.position.z))
	for s: float in [-1.0, 1.0]:
		solid.call(Vector3(s * 1.10, 0, 0.1), Vector3(s * 1.5, 2.8, p.position.z))
		if s < 0.0: solid.call(Vector3(-3.40, 0, -12.0), Vector3(-3.8, 3.0, m.position.z - 0.3))
		else: for side: Array in [[-12.0, MillLongWay.MID + 0.60], [MillLongWay.MID - 0.60, m.position.z - 0.3]]: solid.call(Vector3(3.40, 0, side[0]), Vector3(3.9, 3.0, side[1]))
		if s > 0.0: solid.call(Vector3(3.40, 2.0, MillLongWay.MID + 0.7), Vector3(3.9, 3.0, MillLongWay.MID - 0.7))
		solid.call(Vector3(s * 1.6, 0, 2.1), Vector3(s * 1.95, 2.8, 0.1)); MillSolid.box(self, Vector3(0.10, 0.66, 12.0), Vector3(s * 0.82, 2.36, -6.0), Vector3(0, 0, s * deg_to_rad(50)))
		# The walls across, beside each way through and over it.
		for z: float in [0.0, p.position.z]: solid.call(Vector3(s * 0.50, 0, z + 0.17), Vector3(s * 1.5, 2.8, z - 0.17))
		solid.call(Vector3(s * 0.70, 0, -12.0), Vector3(s * 3.6, 3.0, -12.32))
	for z: float in [0.0, p.position.z]: solid.call(Vector3(-0.7, 2.06, z + 0.17), Vector3(0.7, 2.8, z - 0.17))
	solid.call(Vector3(-3.6, 0, m.position.z + 0.06), Vector3(3.6, 3.0, m.position.z - 0.3)); solid.call(Vector3(-3.6, 0, -13.1), Vector3(-2.75, 1.08, -15.5)); solid.call(Vector3(-3.6, 1.78, -13.1), Vector3(-2.80, 2.4, -15.5))
	for e: Array in [[Vector3(0, -0.6, -9.35), Vector3(9, 0.1, 20.3)], [Vector3(0, 3.4, -9.35), Vector3(9, 0.1, 20.3)], [Vector3(-4.4, 1.4, -9.35), Vector3(0.1, 4, 20.3)], [Vector3(4.4, 1.4, -6.85), Vector3(0.1, 4, 15.3)], [Vector3(19.2, -0.6, -16.6), Vector3(30, 0.1, 3)], [Vector3(19.2, 3.4, -16.6), Vector3(30, 0.1, 3)], [Vector3(19.2, 1.4, -14.5), Vector3(30, 2.2, 0.1)], [Vector3(19.2, 1.4, -18.7), Vector3(30, 2.2, 0.1)], [Vector3(44.0, -0.6, -16.6), Vector3(21, 0.1, 7)], [Vector3(44.0, 3.6, -16.6), Vector3(21, 0.1, 7)], [Vector3(44.0, 1.4, -13.1), Vector3(21, 4.3, 0.1)], [Vector3(44.0, 1.4, -20.1), Vector3(21, 4.3, 0.1)], [Vector3(3.0, 1.4, 0.75), Vector3(3, 4, 0.1)], [Vector3(-3.0, 1.4, 0.75), Vector3(3, 4, 0.1)]]:
		var b := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = e[1]; b.mesh = x; b.position = e[0]; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(b)


## Nothing in her falls.
func _weightless() -> void:
	var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = MillKettle.SPACE.size; c.shape = x; a.add_child(c); a.position = MillKettle.SPACE.get_center(); a.priority = 3; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 0.0; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a)


## How near the rim of a leaf, 0 in the middle and 1 at the edge.
static func _rimmed(p: Vector3) -> float: return smoothstep(0.30, 0.04, minf(0.52 - absf(p.x), minf(p.y - 0.06, 2.08 - p.y)))


## How much damp there is by the window at a place on its frame, 0 to 1.
static func _leaks(p: Vector3) -> float:
	var much := 0.0
	for l in LEAKS: much = maxf(much, exp(-(Vector2(p.x - l.x, p.y - 1.5 - l.y) / l.z).length_squared() * 1.4))
	return much if much > 0.06 else 0.0


## Feathers strewn over the metal of a mesh: `likes` says how readily they take hold at a place that faces so, 0 to 1. They hang on `on`, and lean `to`.
func _feathers(name: String, m: MeshInstance3D, on: Node3D, metals: Array, likes: Callable, to: Vector3, high := 1.0) -> void:
	var tris := PackedVector3Array()
	for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name in metals: var a := m.mesh.surface_get_arrays(k); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; for i: int in a[Mesh.ARRAY_INDEX]: tris.append(v[i])
	var sums := PackedFloat32Array(); var sum := 0.0; var from := PackedInt32Array()
	for t in range(0, tris.size(), 3):
		var n := (tris[t + 2] - tris[t]).cross(tris[t + 1] - tris[t]); var area := n.length() * 0.5; if area < 1.0e-7: continue
		var like: float = likes.call((tris[t] + tris[t + 1] + tris[t + 2]) / 3.0, n.normalized()); for c in 3: like = maxf(like, likes.call(tris[t + c], n.normalized()))
		if t % 1536 == 0: await game.ahead.breath()
		if like <= 0.0: continue
		sum += area * like; sums.append(sum); from.append(t)
	if sums.is_empty(): return
	await game.ahead.breath()
	var rng := RandomNumberGenerator.new(); rng.seed = 9 + name.length(); var stand: Array[Array] = [[], [], []]
	for k in MANY[name] if game.settings.quality > 0 else MANY[name] / 2:
		if k % 64 == 0: await game.ahead.breath()
		var at := Vector3.ZERO; var n := Vector3.ZERO; var like := 0.0
		for tried in 6:  # a face may be long, and damp at one end of it only
			var t := from[mini(sums.bsearch(rng.randf() * sum), from.size() - 1)]; var u := rng.randf(); var v := rng.randf(); if u + v > 1.0: u = 1.0 - u; v = 1.0 - v
			at = tris[t] + (tris[t + 1] - tris[t]) * u + (tris[t + 2] - tris[t]) * v; n = (tris[t + 2] - tris[t]).cross(tris[t + 1] - tris[t]).normalized(); like = likes.call(at, n); if rng.randf() < like: break
			like = 0.0
		if like <= 0.0: continue
		var grow := (n * rng.randf_range(0.6, 1.0) + to * 0.45 + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * 0.24).normalized(); var x := grow.cross(Vector3(rng.randfn(), rng.randfn(), rng.randfn())).normalized()
		var of := rng.randi() % 100; stand[0 if of < SHAPES[0] else 1 if of < SHAPES[0] + SHAPES[1] else 2].append(Transform3D(Basis(x, grow, x.cross(grow)).scaled(Vector3.ONE * TALL * high * (0.5 + 0.7 * like) * clampf(exp(rng.randfn() * 0.42), 0.4, 2.2)), at))
	var s := ShaderMaterial.new(); s.shader = preload("res://mill/hoar.gdshader"); s.set_shader_parameter("tall", 0.0); var all := Node3D.new(); all.visible = false; on.add_child(all); _hoar[name] = all; all.set_meta("ice", s)
	for shape in SHAPES.size():
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _feather(shape); mm.instance_count = stand[shape].size(); for k in stand[shape].size(): mm.set_instance_transform(k, stand[shape][k])
		var i := MultiMeshInstance3D.new(); i.multimesh = mm; i.material_override = s; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; all.add_child(i)


## A tuft of it, up +y and a metre tall: thin bent blades from one root; or a low burr of many; or one plume with barbs down both its sides.
static var _shapes := {}
static func _feather(shape: int) -> ArrayMesh:
	if _shapes.has(shape): return _shapes[shape]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rng := RandomNumberGenerator.new(); rng.seed = 4 + shape
	for k in ([11, 15, 13] as Array[int])[shape]:
		var a := rng.randf() * TAU; var out := sqrt(rng.randf()) * (0.85 if shape == 0 else 2.4); var long := rng.randf_range(0.45, 1.0) * (1.0 - out * 0.35) if shape == 0 else rng.randf_range(0.22, 0.55); var along := Vector3(cos(a) * out, 1.0, sin(a) * out).normalized() * long
		var side := along.cross(Vector3(rng.randfn(), rng.randfn(), rng.randfn())).normalized() * long * rng.randf_range(0.036, 0.080); var foot := Vector3(cos(a), 0, sin(a)) * (0.10 if shape == 0 else 0.30) * rng.randf()
		if shape == 2:  # the stem first, and then its barbs by twos, shorter toward the tip, all in one plane
			var up_ := (k + 1) / 2 / 7.0; var s := 1.0 if k % 2 else -1.0; along = Vector3(0.10, 1.35, 0.0) if k == 0 else Vector3(s * 0.62, 0.52, 0.10 * s) * (1.15 - up_) * 0.62; foot = Vector3.ZERO if k == 0 else Vector3(0.10, 1.35, 0.0) * up_ * 0.86; side = Vector3(0.035, 0, 0) if k == 0 else Vector3(-along.y, along.x, 0).normalized() * 0.036
		var bent := foot + along * 0.45 + along.cross(side).normalized() * side.length() * 0.25; var tip := foot + along
		for t: Array in [[foot, bent + side, bent - side], [bent - side, bent + side, tip]]:
			var n := ((t[1] - t[0]) as Vector3).cross(t[2] - t[0]).normalized(); for v: Vector3 in t: st.set_normal(-n); st.set_color(Color(v.y, 0, 0)); st.add_vertex(v)
	_shapes[shape] = st.commit(); return _shapes[shape]


## Metal of its own for what whitens.
func _whitens(name: String, m: MeshInstance3D) -> void: _skins[name] = fitted.own(m, TAKES)


## The clear ice that has the inner door: it fills the way up to its lip and laps out over that.
func _glazed(z: float) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); const W := 48; const H := 82; var size := Vector2(1.42, 2.42)
	for j in H + 1: for i in W + 1:
		var p := Vector2(float(i) / W - 0.5, float(j) / H - 0.5) * size; var q := p.abs() - (size * 0.5 - Vector2(0.34, 0.34)); var off := 0.34 - Vector2(maxf(q.x, 0), maxf(q.y, 0)).length() - minf(maxf(q.x, q.y), 0.0)
		st.set_normal(Vector3.BACK); st.set_uv(p); st.set_color(Color(smoothstep(0.0, 0.26, off - 0.03 - 0.03 * sin(p.angle() * 7.0 + 1.0) - 0.02 * sin(p.angle() * 17.0)), 0, 0)); st.add_vertex(Vector3(p.x, p.y, 0))
	for j in H: for i in W: var a := j * (W + 1) + i; for k: int in [a, a + W + 1, a + 1, a + 1, a + W + 1, a + W + 2]: st.add_index(k)
	_ice = Hall.ice().duplicate()
	_glaze = MeshInstance3D.new(); _glaze.mesh = st.commit(); _glaze.material_override = _ice; _glaze.position = Vector3(0, 1.10, z + GLAZE); _glaze.extra_cull_margin = 0.3; _glaze.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glaze.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_glaze)


## Frost on the glass of the mess, in from its rim.
func _ferns() -> void:
	_rime = ShaderMaterial.new(); _rime.shader = preload("res://mill/rime.gdshader"); _rime.set_shader_parameter("feathers", load("res://mill/frost.png")); _rime.set_shader_parameter("grain", Hall._dirt()); _rime.set_shader_parameter("leaks", LEAKS); var q := QuadMesh.new(); q.size = PANE; q.material = _rime
	var i := MeshInstance3D.new(); i.mesh = q; i.position = (MillKettle.FACES[MillKettle.WINDOW][1] as Vector3) + Vector3(0, 0, 0.012); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(i)


## And on its frame, from the same leaks (tools/crust.py).
func _crusted() -> void:
	_crust = Decal.new(); _crust.texture_albedo = load("res://mill/crust.png"); _crust.texture_normal = load("res://mill/crust_n.png"); _crust.texture_orm = load("res://mill/crust_orm.png"); _crust.size = CRUST; _crust.rotation_degrees.x = 90.0; _crust.position = (MillKettle.FACES[MillKettle.WINDOW][1] as Vector3) + Vector3(0, 0, 0.10); _crust.normal_fade = 0.25; _crust.upper_fade = 0.01; _crust.lower_fade = 0.01; add_child(_crust)


## Bright grains that go with the vapour, from the door that gives it to the hatch that takes it: the one thing that tells where it is going.
func _grains(z: float) -> void:
	_dust = GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(0.6, 1.0, 0.05); m.direction = Vector3.BACK; m.spread = 14.0; m.initial_velocity_min = 0.7; m.initial_velocity_max = 1.9; m.gravity = Vector3.ZERO; m.scale_min = 0.4; m.scale_max = 1.3
	var q := SphereMesh.new(); q.radius = 0.0028; q.height = 0.0056; q.radial_segments = 5; q.rings = 2; var s := StandardMaterial3D.new(); s.albedo_color = Color(0.9, 0.95, 1.0); s.roughness = 0.4; s.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED; q.material = s
	_dust.process_material = m; _dust.draw_pass_1 = q; _dust.amount = 420; _dust.lifetime = 9.0; _dust.position = Vector3(0, 1.1, z + 0.25); _dust.visibility_aabb = AABB(Vector3(-1.4, -1.4, -0.5), Vector3(2.8, 2.8, 13)); _dust.amount_ratio = 0.0; _dust.emitting = false; add_child(_dust)


# --- as it goes -------------------------------------------------------------------------------------

## Until there is a floor there, what lies there is held; and where a hot thing has drifted to is told to whoever does the sums.
func step(_dt: float) -> void:
	var near := anybody(); if near and not _built: game.ahead.now(self)
	if game.follows(): return
	for id: int in game.things:
		var i: Dictionary = game.sim.items[id]; if i.where != "world": continue
		var t: MillItem = game.things[id]; if not MillKettle.within(t.position): continue
		i.at = t.position; i.turn = t.quaternion.normalized(); if not t.carried and t.freeze == near: t.freeze = not near


func show_as(dt: float) -> void:
	visible = _built and game.camera.global_position.distance_to(position) < 400.0; if not visible: return
	var k := game.sim.kettle; var grown := {"rims": OLD, "hatch": k.over(MillKettle.HATCH), "hoops": k.over(MillKettle.HATCH) * 0.85, "door": k.over(MillKettle.DOOR) * k.ice.faces[MillKettle.DOOR].white, "window": clampf(k.ice.faces[MillKettle.WINDOW].thick() / MillKettle.SKIN, 0.0, 1.0)}
	for name: String in _hoar:
		if absf(grown[name] - _seen.get(name, -1.0)) < 0.004: continue
		_seen[name] = grown[name]; var i: Node3D = _hoar[name]; i.visible = grown[name] > 0.01; (i.get_meta("ice") as ShaderMaterial).set_shader_parameter("tall", grown[name])
		for s: ShaderMaterial in _skins.get(name, []): s.set_shader_parameter("frost", float(grown[name]) * 1.22)
	_rime.set_shader_parameter("grown", grown.window); _crust.visible = grown.window > 0.01; _crust.modulate.a = smoothstep(0.0, 0.9, grown.window)
	var glass := k.over(MillKettle.DOOR) * (1.0 - k.ice.faces[MillKettle.DOOR].white) if k.leaf[1] <= 0.0 else 0.0; _glaze.visible = glass > 0.01; _ice.set_shader_parameter("stands", 0.20 * glass); _ice.set_shader_parameter("white", clampf(_goes / BUSY, 0.0, 1.0) * 0.30)
	var eye := game.camera.global_position; _ice.set_shader_parameter("torch", Vector4(eye.x, eye.y, eye.z, 1.0 if game.lamp.visible else 0.0))
	long_way.show_as(dt); aft.show_as(dt)
	for w in 2:
		if k.leaf[w] == _was[w]: continue
		_was[w] = k.leaf[w]; _leaves[w].position.x = ASIDE * smoothstep(0.0, 1.0, k.leaf[w]); var far := k.leaf[w] * TURNS
		for h in 2: _hubs[w * 2 + h].rotation.z = -far * TAU
		var n := floori(far * 6.0); if n != _clicked[w]: _clicked[w] = n; game.air.at("click", _leaves[w].global_position + Vector3(0, 1.1, 0), 0.35, 0.6, 6.0)
	if dt > 0.0: var has := k.ice.faces[MillKettle.DOOR].ice; _goes = lerpf(_goes, maxf(0.0, (_had - has) / dt), minf(1.0, dt * 1.2)); _had = has
	var busy := clampf(_goes / BUSY * 4.0, 0.0, 1.0); _dust.emitting = busy > 0.04; _dust.amount_ratio = maxf(0.05, busy)


## What is heard of it, through the feet: hoar taking hold, letting go, and a leaf coming home.
func hears(what: String, w: int) -> void:
	var at := MillKettle.AT + Vector3(0, 1.0, MillKettle.FACES[MillKettle.WAYS[w]][1].z)
	match what:
		"latched": game.air.at("door", at, 0.7, 0.8, 20.0); game.air.at("clank2", at, 0.4, 0.8, 16.0)
		"froze": game.air.at("crack", at, 0.5, 0.6, 20.0)
		"freed": game.air.at("crack", at, 0.9, 0.9, 24.0); game.air.at("groan3", at, 0.4, 1.4, 20.0)
