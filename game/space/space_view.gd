class_name SpaceView
extends Node3D
## Everything outside the hull: rocks, loose ore, laser beams and sparks, the other ship.

const SUN := Vector3(0.62, 0.3, -0.35)

var rocks: Array[RockView] = []
var sun: DirectionalLight3D
var env: Environment
var wreck: Node3D
var _chunks: Dictionary[int, MeshInstance3D] = {}
var _beams: Array[MeshInstance3D] = []
var _spark := GPUParticles3D.new()
var _glare := OmniLight3D.new()
var _dust_mat := ShaderMaterial.new()
var _turrets: Array[Node3D] = []
var _clock := 0.0


func setup(sim: Sim, turrets: Array[Node3D]) -> void:
	_turrets = turrets
	var we := WorldEnvironment.new(); env = Look.environment(SUN); we.environment = env; add_child(we)
	sun = Look.sun(SUN); add_child(sun)
	for r in sim.rocks:
		if r.kind == "wreck": continue
		var v := RockView.new(); v.setup(r); add_child(v); rocks.append(v)
	wreck = _build_wreck(); add_child(wreck)
	for k in 2:
		var b := Look.beam(Vector3.ZERO, Vector3(0, 0, -10)); b.visible = false; add_child(b); _beams.append(b)
	var m := ParticleProcessMaterial.new()
	m.direction = Vector3(0, 0.3, 1); m.spread = 70.0; m.initial_velocity_min = 6.0; m.initial_velocity_max = 30.0; m.gravity = Vector3.ZERO; m.damping_min = 2.0; m.damping_max = 6.0; m.scale_min = 0.3; m.scale_max = 1.6
	var ramp := Gradient.new(); ramp.colors = PackedColorArray([Color(1, 0.9, 0.7), Color(1, 0.45, 0.12), Color(0.3, 0.04, 0.0)]); ramp.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	var tex := GradientTexture1D.new(); tex.gradient = ramp; m.color_ramp = tex
	_spark.process_material = m; _spark.amount = 260; _spark.lifetime = 1.3; _spark.local_coords = false; _spark.emitting = false; _spark.visibility_aabb = AABB(Vector3.ONE * -60, Vector3.ONE * 120)
	var bit := SphereMesh.new(); bit.radius = 0.13; bit.height = 0.26; bit.radial_segments = 6; bit.rings = 3
	var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.vertex_color_use_as_albedo = true; bm.albedo_color = Color(5, 5, 5); bit.material = bm; _spark.draw_pass_1 = bit
	add_child(_spark)
	_glare.light_color = Color(1, 0.62, 0.3); _glare.omni_range = 60.0; _glare.visible = false; add_child(_glare)
	var field := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D
	var speck := BoxMesh.new(); mm.mesh = speck; mm.instance_count = 420
	var rng := RandomNumberGenerator.new(); rng.seed = 9
	for k in 420: mm.set_instance_transform(k, Transform3D(Basis.IDENTITY, Vector3(rng.randf_range(-80, 80), rng.randf_range(-24, 28), rng.randf_range(-80, 80))))
	field.multimesh = mm; _dust_mat.shader = load("res://space/dust.gdshader"); field.material_override = _dust_mat; field.extra_cull_margin = 500.0
	field.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(field)


func follow(sim: Sim, dt: float) -> void:
	_clock += dt
	for v in rocks: v.follow(sim, dt)
	env.sky_rotation = Vector3(0, sim.heading, 0)
	sun.basis = Basis.looking_at(-(Basis(Vector3.UP, sim.heading) * SUN).normalized())
	_dust_mat.set_shader_parameter("ship", sim.pos); _dust_mat.set_shader_parameter("heading", sim.heading)
	var w := sim.rocks[-1]
	wreck.transform = Transform3D(Basis(Vector3.UP, sim.heading) * Basis.from_euler(Vector3(0.12, 0.7 + _clock * 0.004, 0.2)), sim.rock_offset(w))
	wreck.visible = sim.rock_range(w) < 1500.0
	_show_beams(sim)
	_show_chunks(sim, dt)


func _show_beams(sim: Sim) -> void:
	var on: bool = sim.beam_hit.on
	var at: Vector3 = sim.beam_hit.point if on else sim.aim * 200.0
	for k in 2:
		var t := _turrets[k]; var to := at - t.position
		if to.length() > 1.0: t.basis = t.basis.orthonormalized().slerp(Basis.looking_at(to.normalized()), 0.35)
		_beams[k].visible = on
		if on: Look.place_beam(_beams[k], t.position + t.basis * Vector3(0, 0.04, -2.35), at, 0.09 + 0.01 * sin(_clock * 50.0 + k))
	var cutting: bool = on and sim.beam_hit.rock >= 0
	_spark.emitting = cutting; _glare.visible = cutting
	if cutting:
		var out := -at.normalized()
		_spark.position = at + out * 0.6; _spark.basis = Basis.looking_at(-out)
		_glare.position = at + out * 5.0; _glare.light_energy = randf_range(14.0, 24.0)


func _show_chunks(sim: Sim, dt: float) -> void:
	var seen: Dictionary[int, bool] = {}
	for c in sim.chunks:
		seen[c.id] = true
		if not _chunks.has(c.id):
			var m := MeshInstance3D.new(); m.mesh = RockView.chunk_mesh(int(c.id) % 4); m.material_override = RockView.chunk_material(c.ore); m.scale = Vector3.ONE * (1.3 + (int(c.id) * 7 % 10) * 0.1)
			add_child(m); _chunks[c.id] = m
		_chunks[c.id].position = sim.to_ship(c.at)
		_chunks[c.id].rotate(Vector3(sin(c.id), cos(c.id * 2.0), 0.4).normalized(), dt * 1.2)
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
		var m := MeshInstance3D.new(); var piece := Batch.new(); piece.box(paint, Transform3D.IDENTITY, Vector3(rng.randf_range(0.5, 3), rng.randf_range(0.1, 0.5), rng.randf_range(0.5, 3)), Kit.PAINT * 0.6, 0.05)
		m = piece.build("Scrap"); m.position = Vector3(rng.randf_range(-24, 24), rng.randf_range(-16, 16), rng.randf_range(-22, 26)); m.rotation = Vector3(rng.randf() * 6, rng.randf() * 6, 0); node.add_child(m)
	return node
