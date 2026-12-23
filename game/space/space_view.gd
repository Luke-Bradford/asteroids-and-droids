class_name SpaceView
extends Node3D
## Everything outside the hull: rocks, loose ore, laser beams and sparks, the other ship.

const SUN := Vector3(0.62, 0.3, -0.35)

## Heat, from the cold of the dark side to a fresh cut.
const HEAT: Array[Color] = [Color(0.004, 0.006, 0.03), Color(0.05, 0.10, 0.40), Color(0.42, 0.10, 0.50), Color(0.86, 0.30, 0.14), Color(1.0, 0.76, 0.22), Color(1, 1, 0.96)]

## What each ore looks like as it boils away: metals burn in their own colours.
const GLOW := {"gravel": Color(1.0, 0.42, 0.2), "iron": Color(1.0, 0.72, 0.28), "nickel": Color(0.42, 1.0, 0.48), "crystal": Color(0.5, 0.55, 1.0)}
const HEAT_LAYER := 1 << 11

var rocks: Array[RockView] = []
var sun: DirectionalLight3D
var env: Environment
var wreck: Node3D
var _chunks: Dictionary[int, MeshInstance3D] = {}
var _beams: Array[MeshInstance3D] = []
var _spark := GPUParticles3D.new()
var _plume := GPUParticles3D.new()
var _grit := GPUParticles3D.new()
var _plume_mat := ParticleProcessMaterial.new()
var _glare := OmniLight3D.new()
var _lamps: Array[SpotLight3D] = []
var _dust_mat := ShaderMaterial.new()
var _turrets: Array[Node3D] = []
var _clock := 0.0
var _colour := Color.WHITE


func setup(field: Field, turrets: Array[Node3D]) -> void:
	_turrets = turrets
	var we := WorldEnvironment.new(); env = Look.environment(SUN); we.environment = env; add_child(we)
	sun = Look.sun(SUN); sun.light_energy = 0.9; add_child(sun)
	fill(field)
	wreck = _build_wreck(); add_child(wreck)
	for k in 2:
		var b := Look.beam(Vector3.ZERO, Vector3(0, 0, -10)); b.visible = false; add_child(b); _beams.append(b)
	for x: float in [-3.4, 3.4]:
		var l := SpotLight3D.new(); l.position = Vector3(x, 0.6, -18.0); l.spot_range = Field.LAMP_RANGE; l.spot_angle = 17.0; l.spot_angle_attenuation = 2.6; l.spot_attenuation = 0.35; l.light_energy = 9.0; l.light_color = Color(1.0, 0.95, 0.86); l.shadow_enabled = x > 0.0; l.shadow_bias = 0.2; l.visible = false; add_child(l); _lamps.append(l)
	_particles(); add_child(_spark); add_child(_plume); add_child(_grit)
	_glare.omni_range = 70.0; _glare.visible = false; add_child(_glare)
	var field_of := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D
	var speck := BoxMesh.new(); mm.mesh = speck; mm.instance_count = 700
	var rng := RandomNumberGenerator.new(); rng.seed = 9
	for k in 700: mm.set_instance_transform(k, Transform3D(Basis.IDENTITY, Vector3(rng.randf_range(-80, 80), rng.randf_range(-80, 80), rng.randf_range(-80, 80))))
	field_of.multimesh = mm; _dust_mat.shader = load("res://space/dust.gdshader"); field_of.material_override = _dust_mat; field_of.extra_cull_margin = 500.0
	field_of.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(field_of)


## The same outside as a heat camera has it: how warm a thing is, in false colour.
static func heat_environment(from: Environment) -> Environment:
	var e := from.duplicate() as Environment; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.tonemap_exposure = 1.0; e.glow_enabled = false
	var g := Gradient.new(); g.colors = PackedColorArray(HEAT); g.offsets = PackedFloat32Array([0.0, 0.22, 0.42, 0.62, 0.82, 1.0]); var t := GradientTexture1D.new(); t.gradient = g
	e.adjustment_enabled = true; e.adjustment_saturation = 0.0; e.adjustment_color_correction = t; return e


## Make a view of every rock in a field, in place of any there before.
func fill(field: Field) -> void:
	for v in rocks: v.close(); v.queue_free()
	rocks.clear()
	for r in field.rocks:
		if r.kind == "wreck": continue
		var v := RockView.new(); v.setup(r); add_child(v); rocks.append(v)


func close() -> void:
	for v in rocks: v.close()


func _particles() -> void:
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, 0.8), Color(1, 1, 1, 0.25), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0.0, 0.06, 0.4, 1.0]); var tex := GradientTexture1D.new(); tex.gradient = fade
	var soft := GradientTexture2D.new(); var g := Gradient.new(); g.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.16), Color(1, 1, 1, 0)]); g.offsets = PackedFloat32Array([0.0, 0.45, 1.0]); soft.gradient = g; soft.fill = GradientTexture2D.FILL_RADIAL; soft.fill_from = Vector2(0.5, 0.5); soft.fill_to = Vector2(1.0, 0.5)
	# Vapour: with no air to hold it, it fans out from the cut in straight lines and is gone.
	var m := _plume_mat; m.direction = Vector3(0, 0, -1); m.spread = 24.0; m.initial_velocity_min = 14.0; m.initial_velocity_max = 40.0; m.gravity = Vector3.ZERO; m.scale_min = 0.8; m.scale_max = 1.8; m.color_ramp = tex
	var grow := Curve.new(); grow.max_value = 5.0; grow.add_point(Vector2(0, 0.25)); grow.add_point(Vector2(1, 4.5)); var grown := CurveTexture.new(); grown.curve = grow; m.scale_curve = grown
	_plume.process_material = m; _plume.amount = 260; _plume.lifetime = 1.0; _plume.draw_pass_1 = _card(soft, BaseMaterial3D.BLEND_MODE_ADD); _set_up(_plume)
	# Grit: cold, slow, and it stays about, which is what makes the beam show.
	var d := ParticleProcessMaterial.new(); d.direction = Vector3(0, 0, -1); d.spread = 70.0; d.initial_velocity_min = 1.0; d.initial_velocity_max = 9.0; d.gravity = Vector3.ZERO; d.scale_min = 2.0; d.scale_max = 6.0; d.color_ramp = tex; d.color = Color(0.5, 0.45, 0.4, 0.16); d.scale_curve = grown
	_grit.process_material = d; _grit.amount = 150; _grit.lifetime = 9.0; var card := _card(soft, BaseMaterial3D.BLEND_MODE_MIX); (card.material as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX; _grit.draw_pass_1 = card; _set_up(_grit)
	# Spall: red-hot chips on dead straight paths, cooling as they go.
	var c := ParticleProcessMaterial.new(); c.direction = Vector3(0, 0, -1); c.spread = 62.0; c.initial_velocity_min = 5.0; c.initial_velocity_max = 38.0; c.gravity = Vector3.ZERO; c.scale_min = 0.4; c.scale_max = 1.7
	var ramp := Gradient.new(); ramp.colors = PackedColorArray([Color(1, 0.95, 0.8), Color(1, 0.5, 0.14), Color(0.5, 0.08, 0.01), Color(0.05, 0.02, 0.01)]); ramp.offsets = PackedFloat32Array([0.0, 0.2, 0.6, 1.0]); var hot := GradientTexture1D.new(); hot.gradient = ramp; c.color_ramp = hot
	var bit := SphereMesh.new(); bit.radius = 0.10; bit.height = 0.2; bit.radial_segments = 6; bit.rings = 3; var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_OBJECT_DITHER; bm.distance_fade_min_distance = 14.0; bm.distance_fade_max_distance = 24.0; bm.vertex_color_use_as_albedo = true; bm.albedo_color = Color(3.5, 3.5, 3.5); bit.material = bm
	_spark.process_material = c; _spark.amount = 420; _spark.lifetime = 3.2; _spark.draw_pass_1 = bit; _set_up(_spark)


func _set_up(p: GPUParticles3D) -> void: p.local_coords = false; p.emitting = false; p.visibility_aabb = AABB(Vector3.ONE * -160, Vector3.ONE * 320); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _card(tex: Texture2D, blend: BaseMaterial3D.BlendMode) -> QuadMesh:
	var q := QuadMesh.new(); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.blend_mode = blend; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true; m.vertex_color_use_as_albedo = true; m.albedo_texture = tex; m.proximity_fade_enabled = true; m.proximity_fade_distance = 2.0; m.disable_fog = true; q.material = m; return q


func follow(field: Field, power: float, dt: float) -> void:
	_clock += dt; var inverse := field.facing().transposed(); var to_sun := inverse * SUN.normalized()
	for v in rocks: v.follow(field, SUN.normalized(), dt)
	env.sky_rotation = inverse.get_euler(); sun.basis = Basis.looking_at(-to_sun)
	_dust_mat.set_shader_parameter("ship", field.pos); _dust_mat.set_shader_parameter("turn", inverse); _dust_mat.set_shader_parameter("light", 1.0 if field.lamps and power > 0.0 else 0.3)
	var w := field.rocks[-1]; wreck.transform = field.pose(w); wreck.visible = field.distance(w) < 1800.0
	for k in 2:
		_lamps[k].visible = field.lamps and power > 0.0
		if _lamps[k].visible: _lamps[k].basis = _lamps[k].basis.slerp(Basis.looking_at(field.aim), minf(1.0, dt * 3.0)).orthonormalized()
	_show_beams(field)
	_show_chunks(field, dt)


func _show_beams(field: Field) -> void:
	var beam := field.beam; var on: bool = beam.on; var at: Vector3 = beam.point if on else field.aim * 200.0; var surge := 0.82 + 0.18 * sin(_clock * 47.0) * sin(_clock * 13.0)
	for k in 2:
		var t := _turrets[k]; var to := at - t.position
		if to.length() > 1.0: t.basis = t.basis.orthonormalized().slerp(Basis.looking_at(to.normalized()), 0.35)
		_beams[k].visible = on
		if not on: continue
		var from := t.position + t.basis * Vector3(0, 0.04, -2.35); Look.place_beam(_beams[k], from, at, 0.16); var m := _beams[k].material_override as ShaderMaterial; m.set_shader_parameter("grit", field.grit); m.set_shader_parameter("reach", from.distance_to(at)); m.set_shader_parameter("power", surge)
	var cutting: bool = on and beam.rock >= 0
	_spark.emitting = cutting; _plume.emitting = cutting; _grit.emitting = cutting; _glare.visible = cutting
	if not cutting: return
	var out: Vector3 = beam.normal; var glow: Color = GLOW.get(beam.ore, GLOW.gravel); _colour = _colour.lerp(glow, 0.2); _plume_mat.color = Color(_colour * 1.0, 1.0)
	var lie := Basis.looking_at(out, Vector3.UP if absf(out.y) < 0.95 else Vector3.RIGHT)
	for p: GPUParticles3D in [_spark, _plume, _grit]: p.position = at + out * 0.5; p.basis = lie
	_glare.position = at + out * 4.5; _glare.light_color = _colour.lerp(Color.WHITE, 0.25); _glare.light_energy = randf_range(7.0, 11.0) * surge


func _show_chunks(field: Field, dt: float) -> void:
	var seen: Dictionary[int, bool] = {}
	for c in field.chunks:
		seen[c.id] = true
		if not _chunks.has(c.id):
			var m := MeshInstance3D.new(); m.mesh = RockView.chunk_mesh(int(c.id) % 4); m.material_override = RockView.chunk_material(c.ore); m.scale = Vector3.ONE * c.size
			add_child(m); _chunks[c.id] = m
		_chunks[c.id].position = field.to_ship(c.at)
		_chunks[c.id].rotate(Vector3(sin(c.id), cos(c.id * 2.0), 0.4).normalized(), dt * 1.2 / maxf(1.0, c.size * 0.5))
	for id: int in _chunks.keys():
		if not seen.has(id): _chunks[id].queue_free(); _chunks.erase(id)


## A ship of the same line as ours, broken-backed and dark but for one lamp.
func _build_wreck() -> Node3D:
	var node := Node3D.new(); var b := Batch.new(); var rng := RandomNumberGenerator.new(); rng.seed = 77
	var paint := Kit.surface("green_metal_rust", 6.0, 0.35, 0.95, 1.0, false); var steel := Kit.surface("rusty_metal_02", 5.0, 0.8, 0.8, 0.8, false)
	for half: Array in [[Kit.at(0, 0, -17, 0, 3), 26.0], [Kit.at(3.5, -1.5, 18, 14, -7, 9), 24.0]]:
		var xf: Transform3D = half[0]; var long: float = half[1]
		b.extrude(paint, xf, PackedVector2Array([Vector2(-6, 0), Vector2(-5, 4.5), Vector2(5, 4.5), Vector2(6, 0), Vector2(4.5, -4), Vector2(-4.5, -4)]), -long / 2, long / 2, Kit.PAINT * 0.55)
		for k in 70:
			var size := Vector3(rng.randf_range(0.6, 4), rng.randf_range(0.3, 1.8), rng.randf_range(0.8, 5))
			var side := rng.randi() % 3
			var at := Vector3(rng.randf_range(-4.5, 4.5), 4.5, 0) if side == 0 else Vector3((-1 if side == 1 else 1) * 5.5, rng.randf_range(-1, 3), 0)
			at.z = rng.randf_range(-long / 2, long / 2)
			b.box(paint if k % 3 else steel, xf * Kit.at(at.x, at.y, at.z), size, Kit.PAINT * rng.randf_range(0.35, 0.9), 0.08)
	b.box(paint, Kit.at(0, 6.2, -20), Vector3(8, 3.6, 7), Kit.PAINT * 0.7, 0.4)
	b.box(Kit.painted(), Kit.at(0, 6.7, -23.6), Vector3(6.4, 1.1, 0.2), Kit.BLACK, 0.05)
	for k in 16: b.pipe(steel, PackedVector3Array([Vector3(rng.randf_range(-4, 4), rng.randf_range(-3, 3), -4), Vector3(rng.randf_range(-6, 6), rng.randf_range(-5, 5), rng.randf_range(-1, 3)), Vector3(rng.randf_range(-3, 7), rng.randf_range(-5, 3), 7)]), rng.randf_range(0.1, 0.35), Kit.STEEL * 0.7, 8, 1.0)
	node.add_child(b.build("WreckHull"))
	var lamp := OmniLight3D.new(); lamp.light_color = Color(1, 0.2, 0.1); lamp.light_energy = 14.0; lamp.omni_range = 22.0; lamp.position = Vector3(0, 9.5, -20); node.add_child(lamp)
	for k in 26:
		var piece := Batch.new(); piece.box(paint, Transform3D.IDENTITY, Vector3(rng.randf_range(0.5, 3), rng.randf_range(0.1, 0.5), rng.randf_range(0.5, 3)), Kit.PAINT * 0.6, 0.05)
		var m := piece.build("Scrap"); m.position = Vector3(rng.randf_range(-24, 24), rng.randf_range(-16, 16), rng.randf_range(-22, 26)); m.rotation = Vector3(rng.randf() * 6, rng.randf() * 6, 0); node.add_child(m)
	return node
