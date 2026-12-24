class_name MillPilot
extends Node3D
## The pilot at work: a canister drawn in and turned, the plates that glow, the water they make and what drinks it.
## tools/blender/stations.py has the same numbers. Places are on the machine: x along its front, y up, z out of it.

const FRONT := -0.45
const SLIT := Vector3(0.70, 2.16, FRONT - 0.19)
const DISH := Vector3(0.27, 0.215, -0.40)
const SPOUT := 0.405
## Seconds to draw a canister in, and to turn it.
const DRAWS := 0.45
const TURNS := 0.40
## Over so many kilowatts the water comes off as a thread, and not in drops.
const THREAD := 3.0
## How long you must be gone, and how far, before something drinks. Seconds, metres.
const AWAY := 40.0
const FAR := 18.0
const DRIES := 150.0

var plates := ShaderMaterial.new()
var pool := ShaderMaterial.new()
var light := OmniLight3D.new()
var water := MeshInstance3D.new()
var thread := MeshInstance3D.new()
var drop := MeshInstance3D.new()
var marks := MultiMeshInstance3D.new()
## Sounds asked for: [name, place, volume, pitch, reach].
var heard: Array[Array] = []
var _in := {}
var _begun := false
var _warm := 0.0
var _clock := 0.0
var _fell := 0.0
var _rang := -9.0
var _gone := 0.0
var _wet := 0.0


## Where a canister lies in a mouth: `far` in, from 0 at the lip to 1 home, and `turned` from 0 to 1.
static func seat(k: int, far := 1.0, turned := 1.0) -> Transform3D:
	var b := MillMap.basis_of("pilot"); return Transform3D(b * Basis(Vector3.BACK, turned * PI / 2.0) * Basis(Vector3.RIGHT, PI / 2.0), MillMap.place("pilot", MillMap.MOUTHS[k] + Vector3(0, 0, (1.0 - far) * 0.42)))


func build() -> void:
	var q := QuadMesh.new(); q.size = Vector2(0.25, 1.67); plates.shader = load("res://mill/plates.gdshader"); var pane := MeshInstance3D.new(); pane.mesh = q; pane.material_override = plates; pane.transform = Transform3D(MillMap.basis_of("pilot"), MillMap.place("pilot", SLIT)); pane.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(pane)
	var g := QuadMesh.new(); g.size = Vector2(0.22, 1.64); var soot := StandardMaterial3D.new(); soot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; soot.albedo_color = Color(0.015, 0.012, 0.010, 0.30); soot.roughness = 0.34; soot.metallic_specular = 0.22; var glass := MeshInstance3D.new(); glass.mesh = g; glass.material_override = soot; glass.transform = Transform3D(MillMap.basis_of("pilot"), MillMap.place("pilot", Vector3(SLIT.x, SLIT.y, FRONT - 0.018))); glass.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(glass)
	light.light_color = Color(1.0, 0.50, 0.22); light.omni_range = 3.4; light.light_energy = 0.0; light.light_specular = 0.3; light.position = MillMap.place("pilot", Vector3(SLIT.x, 1.9, FRONT + 0.30)); add_child(light)
	var wet := StandardMaterial3D.new(); wet.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; wet.albedo_color = Color(0.03, 0.045, 0.05, 0.42); wet.roughness = 0.03; wet.metallic_specular = 0.7
	var disc := CylinderMesh.new(); disc.top_radius = 1.0; disc.bottom_radius = 1.0; disc.height = 0.0008; disc.radial_segments = 40; disc.rings = 0; water.mesh = disc; pool.shader = load("res://mill/pool.gdshader"); water.material_override = pool
	var line := CylinderMesh.new(); line.top_radius = 0.0022; line.bottom_radius = 0.0013; line.height = 1.0; line.radial_segments = 8; line.rings = 0; thread.mesh = line; var clear := wet.duplicate() as StandardMaterial3D; clear.albedo_color = Color(0.55, 0.62, 0.66, 0.5); thread.material_override = clear
	var ball := SphereMesh.new(); ball.radius = 0.0032; ball.height = 0.0085; ball.radial_segments = 8; ball.rings = 4; drop.mesh = ball; drop.material_override = clear
	for m: MeshInstance3D in [water, thread, drop]: m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; add_child(m)
	_prints()


## Wet marks from the dish, over the deck to the wall. They dry from the dish outward.
func _prints() -> void:
	var from := MillMap.place("pilot", Vector3(DISH.x, 0.0, 0.25)); var to := Vector3(-17.2, 0.0, 12.6); var many := int(from.distance_to(to) / 0.42); var r := RandomNumberGenerator.new(); r.seed = 4
	var q := QuadMesh.new(); q.size = Vector2(0.11, 0.17); q.orientation = PlaneMesh.FACE_Y; var s := StandardMaterial3D.new(); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.vertex_color_use_as_albedo = true; s.albedo_color = Color(0.012, 0.014, 0.016); s.albedo_texture = MillView._puff(); s.roughness = 0.06; s.metallic_specular = 0.6; q.material = s
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; mm.instance_count = many; var way := (to - from).normalized(); var across := way.cross(Vector3.UP); var turn := Basis.looking_at(way)
	for k in many: mm.set_instance_transform(k, Transform3D(turn * Basis(Vector3.UP, r.randf_range(-0.3, 0.3)) * Basis.from_scale(Vector3.ONE * r.randf_range(0.8, 1.15)), from + way * (k * 0.42) + across * ((0.10 if k % 2 else -0.10) + sin(k * 0.35) * 0.25) + Vector3(0, 0.016, 0)))
	marks.multimesh = mm; marks.visible = false; marks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(marks)


## How high so many litres stand in the dish over its bottom, and how wide.
static func stands(litres: float) -> Vector2:
	var low := clampf(litres / 0.42, 0.0, 1.0); var rest := clampf((litres - 0.42) / 1.98, 0.0, 1.0)
	return Vector2(lerpf(0.004, 0.014, low) + rest * 0.021, lerpf(0.080, 0.150, low) + rest * 0.034)


## Canisters go in by themselves once the lip has them.
func draw(things: Dictionary, sim: MillSim, dt: float) -> void:
	for k in 2:
		var n := sim.fuel_in(k)
		if n < 0 or not things.has(n): _in.erase(k); continue
		if not _in.has(k): _in[k] = 0.0 if _begun else DRAWS + TURNS
		var was: float = _in[k]; if was >= DRAWS + TURNS: continue
		if was == 0.0: heard.append(["scrape", MillMap.place("pilot", MillMap.MOUTHS[k]), 0.5, 0.8, 8.0])
		_in[k] = minf(DRAWS + TURNS, was + dt); if was < DRAWS and _in[k] >= DRAWS: heard.append(["clank2", MillMap.place("pilot", MillMap.MOUTHS[k]), 0.6, 0.7, 14.0])
		(things[n] as Node3D).transform = seat(k, smoothstep(0.0, DRAWS, _in[k]), smoothstep(DRAWS, DRAWS + TURNS, _in[k]))
	_begun = true


func follow(sim: MillSim, ear: Vector3, dt: float) -> void:
	_clock += dt; var kw := sim.gives("pilot"); var net := sim.net_of("pilot"); var out: float = net.out * kw / net.own if kw > 0.0 else 0.0
	_warm = move_toward(_warm, 0.16 + 0.84 * clampf(out / kw, 0.0, 1.0) if kw > 0.0 else 0.0, dt * (0.16 if kw > 0.0 else 0.07))
	plates.set_shader_parameter("load", _warm); plates.set_shader_parameter("clock", _clock); light.light_energy = _warm * 0.55; light.visible = _warm > 0.01
	_dish(sim, out, dt); _drinks(sim, ear, dt)


func _dish(sim: MillSim, out: float, dt: float) -> void:
	var top := stands(sim.dish); water.visible = sim.dish > 0.004; water.position = MillMap.place("pilot", DISH + Vector3(0, top.x, 0)); water.scale = Vector3(top.y, 1.0, top.y); pool.set_shader_parameter("since", 0.0 if out >= THREAD else _clock - _rang); pool.set_shader_parameter("clock", _clock); pool.set_shader_parameter("steady", out >= THREAD)
	var high := DISH.y + (top.x if sim.dish > 0.004 else 0.003); thread.visible = out >= THREAD
	if thread.visible: thread.scale = Vector3(1.0 + sin(_clock * 9.0) * 0.08, SPOUT - high, 1.0); thread.position = MillMap.place("pilot", Vector3(DISH.x, (SPOUT + high) / 2.0, DISH.z))
	drop.visible = false
	if out <= 0.0: _fell = 0.0; return
	_fell += dt; var falls := sqrt((SPOUT - high) * 2.0 / 9.8)
	if not thread.visible and _fell < falls: drop.visible = true; drop.position = MillMap.place("pilot", Vector3(DISH.x, SPOUT - 4.9 * _fell * _fell, DISH.z))
	if _fell >= maxf(0.45, 1.6 - out * 0.12): _fell = 0.0; _rang = _clock; heard.append(["drip", MillMap.place("pilot", DISH), 0.16, 1.0 + sim.dish * 0.12, 5.0])


## The dish is never full when you come back.
func _drinks(sim: MillSim, ear: Vector3, dt: float) -> void:
	var off := ear.distance_to(MillMap.MACHINES.pilot.at); _gone = _gone + dt if off > FAR else 0.0
	if _gone > AWAY and sim.dish > 0.12 and sim.flags.has("hall"): sim.dish = 0.0; _wet = 1.0; _gone = 0.0
	marks.visible = _wet > 0.0; if _wet <= 0.0: return
	if off < 14.0: _wet = maxf(0.0, _wet - dt / DRIES)
	var many := marks.multimesh.instance_count; for k in many: marks.multimesh.set_instance_color(k, Color(1, 1, 1, clampf(_wet * 2.4 - 1.4 * (1.0 - float(k) / many), 0.0, 1.0) * 0.8 * lerpf(1.0, 0.45, float(k) / many)))
