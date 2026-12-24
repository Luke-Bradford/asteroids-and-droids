class_name WorksAir
extends Node3D
## The air of the place: sound that comes from somewhere, rooms that echo by their size,
## and the small things that go on in the dark whether or not anyone is there.

const SPARKS: Array[Vector3] = [Vector3(3.9, 3.9, 33), Vector3(-3.9, 5.2, 92), Vector3(-5.6, 1.35, 41), Vector3(9.0, 3.1, 84), Vector3(27, 2.6, 80)]
const STEAM: Array[Array] = [[Vector3(4.1, 5.1, 18), Vector3(-1, -0.3, 0)], [Vector3(4.1, 5.0, 98), Vector3(-1, -0.5, 0.3)], [Vector3(-6.8, 1.0, 27), Vector3(1, 0.2, 0)], [Vector3(9.0, 3.0, 71), Vector3(1, -0.2, 0)], [Vector3(-24, 3, 170), Vector3(0.6, 1, 0)]]
const DRIPS: Array[Vector3] = [Vector3(-2.2, 6.8, 29), Vector3(1.2, 6.8, 76), Vector3(-3.0, 6.8, 118), Vector3(-6.0, 1.5, 47), Vector3(15.5, 3.8, 75), Vector3(26.8, 4.2, 71.5), Vector3(-9.8, 2.2, 20.2)]
const LOOPS := {"rtg": ["buzz", 0.10, 3.0], "cart": ["motor", 0.75, 9.0], "plant": ["motor", 1.0, 14.0], "tram_pack": ["buzz", 0.35, 5.0], "pump": ["pump", 1.0, 13.0], "bench": ["buzz", 0.12, 3.0], "fab": ["buzz", 0.3, 5.0], "crusher": ["crush", 1.0, 90.0], "leak": ["steam", 0.8, 9.0]}

var _loops: Dictionary[String, AudioStreamPlayer3D] = {}
var _pool: Array[AudioStreamPlayer3D] = []
var _bed: Array[AudioStreamPlayer] = []
var _sparks: Array[GPUParticles3D] = []
var _flash: Array[OmniLight3D] = []
var _drops: Array[MeshInstance3D] = []
var _motes := GPUParticles3D.new()
var _reverb := AudioEffectReverb.new()
var _low := AudioEffectLowPassFilter.new()
var _next_groan := 4.0
var _spark_wait: Array[float] = []
var _drip_at: Array[float] = []
var _clock := 0.0
## Rises when the hull moves, for the camera to feel.
var tremor := 0.0


func setup() -> void:
	if AudioServer.get_bus_index("Ship") < 0:
		AudioServer.add_bus(); var i := AudioServer.bus_count - 1; AudioServer.set_bus_name(i, "Ship"); AudioServer.set_bus_send(i, "Master"); AudioServer.add_bus_effect(i, _reverb); AudioServer.add_bus_effect(i, _low)
	else: var i := AudioServer.get_bus_index("Ship"); _reverb = AudioServer.get_bus_effect(i, 0); _low = AudioServer.get_bus_effect(i, 1)
	_low.cutoff_hz = 9000.0
	for k in 14: var p := AudioStreamPlayer3D.new(); p.bus = "Ship"; p.attenuation_filter_cutoff_hz = 4500; add_child(p); _pool.append(p)
	for name: String in ["void", "hum"]: var p := AudioStreamPlayer.new(); p.stream = _loop(name); p.volume_db = -80; add_child(p); p.play(); _bed.append(p)
	for id: String in LOOPS: var p := AudioStreamPlayer3D.new(); p.bus = "Ship"; p.stream = _loop(LOOPS[id][0]); p.unit_size = LOOPS[id][2] * 0.4; p.max_distance = LOOPS[id][2] * 5.0; p.volume_db = -80; p.position = WorksMap.THINGS[id].at + Vector3(0, 0.8, 0) if id != "crusher" else Vector3(0, -14, 192); add_child(p); p.play(randf()); _loops[id] = p
	_dust(); for s in SPARKS: _spark(s)
	for s in STEAM: _steam(s[0], s[1])
	for d in DRIPS: var m := MeshInstance3D.new(); var b := SphereMesh.new(); b.radius = 0.012; b.height = 0.04; b.radial_segments = 6; b.rings = 4; m.mesh = b; var mat := StandardMaterial3D.new(); mat.albedo_color = Color(0.5, 0.6, 0.62); mat.roughness = 0.05; mat.metallic_specular = 1.0; m.material_override = mat; m.position = d; m.visible = false; add_child(m); _drops.append(m); _drip_at.append(randf() * 4.0)


func _loop(name: String) -> AudioStreamWAV: var s := (load("res://assets/sounds/%s.wav" % name) as AudioStreamWAV).duplicate() as AudioStreamWAV; s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); return s


## Play something from a place. `far` is roughly how many metres it carries.
func at(name: String, where: Vector3, volume := 1.0, pitch := 1.0, far := 10.0) -> void:
	for p in _pool:
		if p.playing: continue
		p.stream = load("res://assets/sounds/%s.wav" % name); p.position = where; p.volume_db = linear_to_db(maxf(volume, 0.0001)); p.pitch_scale = pitch * randf_range(0.93, 1.07); p.unit_size = far * 0.45; p.max_distance = far * 8.0; p.play(); return


## Dust hanging in the air round the droid, seen where light falls through it.
func _dust() -> void:
	var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(7, 3.0, 7); m.gravity = Vector3(0, -0.015, 0); m.initial_velocity_min = 0.0; m.initial_velocity_max = 0.05; m.spread = 180; m.turbulence_enabled = true; m.turbulence_noise_strength = 0.12; m.turbulence_noise_scale = 3.0; m.scale_min = 0.4; m.scale_max = 1.6
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.3, 1]); var tex := GradientTexture1D.new(); tex.gradient = fade; m.color_ramp = tex
	_motes.process_material = m; _motes.amount = 1100; _motes.lifetime = 9.0; _motes.preprocess = 6.0; _motes.local_coords = false; _motes.visibility_aabb = AABB(Vector3.ONE * -12, Vector3.ONE * 24)
	var q := QuadMesh.new(); q.size = Vector2(0.011, 0.011); var mat := StandardMaterial3D.new(); mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.vertex_color_use_as_albedo = true; mat.albedo_color = Color(0.85, 0.8, 0.7, 0.55); mat.roughness = 1.0; mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX; q.material = mat; _motes.draw_pass_1 = q; _motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_motes)


func _steam(where: Vector3, dir: Vector3) -> void:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = dir; m.spread = 9; m.initial_velocity_min = 1.0; m.initial_velocity_max = 2.2; m.gravity = Vector3(0, 0.5, 0); m.damping_min = 0.8; m.damping_max = 1.6; m.scale_min = 0.5; m.scale_max = 1.2; m.angle_min = 0; m.angle_max = 360
	var grow := Curve.new(); grow.add_point(Vector2(0, 0.12)); grow.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = grow; m.scale_curve = ct; var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0.35), Color(1, 1, 1, 0.13), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.4, 1]); var tex := GradientTexture1D.new(); tex.gradient = fade; m.color_ramp = tex
	p.process_material = m; p.amount = 44; p.lifetime = 2.2; p.position = where; p.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var q := QuadMesh.new(); q.size = Vector2(0.9, 0.9); var mat := StandardMaterial3D.new(); mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.vertex_color_use_as_albedo = true; mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX; mat.albedo_color = Color(0.8, 0.82, 0.85); var soft := GradientTexture2D.new(); soft.fill = GradientTexture2D.FILL_RADIAL; soft.fill_from = Vector2(0.5, 0.5); soft.fill_to = Vector2(1.0, 0.5); var sg := Gradient.new(); sg.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); soft.gradient = sg; mat.albedo_texture = soft; mat.proximity_fade_enabled = true; mat.proximity_fade_distance = 0.4; q.material = mat; p.draw_pass_1 = q; add_child(p)
	var a := AudioStreamPlayer3D.new(); a.bus = "Ship"; a.stream = _loop("steam"); a.unit_size = 1.2; a.max_distance = 16; a.volume_db = -9; a.position = where; add_child(a); a.play(randf())


func _spark(where: Vector3) -> void:
	var b := Batch.new(); for k in 5: b.pipe(Kit.rubber(), PackedVector3Array([where + Vector3(randf_range(-0.1, 0.1), 0.5, randf_range(-0.1, 0.1)), where + Vector3(randf_range(-0.12, 0.12), 0.1, randf_range(-0.12, 0.12)), where + Vector3(randf_range(-0.16, 0.16), randf_range(-0.12, 0.05), randf_range(-0.16, 0.16))]), 0.012, [Kit.BLACK, Hull.FUEL][k % 2], 6, 0.06)
	add_child(b.build("Torn", false)); var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3(0, -0.3, 0); m.spread = 80; m.initial_velocity_min = 1; m.initial_velocity_max = 4; m.gravity = Vector3(0, -8, 0); m.scale_min = 0.5; m.scale_max = 1.5; p.process_material = m; p.amount = 40; p.lifetime = 1.0; p.one_shot = true; p.explosiveness = 0.9; p.emitting = false; p.position = where; var bit := BoxMesh.new(); bit.size = Vector3(0.008, 0.008, 0.03); var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.albedo_color = Color(7, 5, 2.4); bit.material = bm; p.draw_pass_1 = bit; add_child(p); _sparks.append(p); _spark_wait.append(randf_range(1, 7))
	var l := OmniLight3D.new(); l.position = where; l.light_color = Color(0.7, 0.86, 1); l.omni_range = 9; l.visible = false; l.shadow_enabled = true; add_child(l); _flash.append(l)


func follow(sim: WorksSim, ear: Vector3, dt: float) -> void:
	_clock += dt; _motes.position = ear; tremor = maxf(0.0, tremor - dt * 0.35)
	for id: String in _loops:
		var on := 0.0
		match id:
			"leak": on = 0.0 if sim.things.leak.done else 1.0
			"crusher": on = clampf(sim.spin * 1.2, 0, 1)
			"rtg": on = 1.0
			_: on = 1.0 if (sim.output(id) > 0.0 and sim.net_of(id).demand > 0.0) or (not sim.spec(id).kind in ["source", "generator"] and sim.working(id)) else 0.0
		var p := _loops[id]; p.volume_db = linear_to_db(maxf(0.0001, lerpf(db_to_linear(p.volume_db), on * LOOPS[id][1], minf(1, dt * 1.8)))); p.pitch_scale = (0.45 + 0.75 * sim.spin) if id == "crusher" else lerpf(p.pitch_scale, 1.0 if on > 0.0 else 0.4, minf(1, dt * 1.2))
	var room := WorksMap.room_at(ear); var section := WorksMap.section_at(ear); var lit := sim.lit(section)
	# How the place answers back: tight in the lane, long and dark in the hall.
	var size: Array = {"lane": [0.12, 0.3, 0.12], "dock": [0.25, 0.4, 0.16], "street": [0.72, 0.35, 0.34], "hall": [0.98, 0.18, 0.52], "mess": [0.3, 0.8, 0.12], "spur": [0.45, 0.5, 0.22]}.get(room, [0.5, 0.4, 0.26])
	_reverb.room_size = lerpf(_reverb.room_size, size[0], dt * 2); _reverb.damping = lerpf(_reverb.damping, size[1], dt * 2); _reverb.wet = lerpf(_reverb.wet, size[2], dt * 2)
	for k in 2: _bed[k].volume_db = linear_to_db(maxf(0.0001, lerpf(db_to_linear(_bed[k].volume_db), [0.55 if room in ["street", "hall"] else 0.32, 0.20 if lit else 0.0][k], minf(1, dt))))
	_next_groan -= dt
	if _next_groan <= 0.0:
		_next_groan = randf_range(9, 26); var away := ear + Vector3(randf_range(-1, 1), randf_range(0, 0.6), randf_range(-1, 1)).normalized() * randf_range(14, 38)
		if randf() < 0.62: at("groan%d" % randi_range(1, 4), away, 0.9, randf_range(0.75, 1.05), 30.0); tremor = maxf(tremor, 0.25)
		else: at("clank%d" % randi_range(1, 3), away, 0.55, randf_range(0.6, 0.9), 26.0)
	for k in SPARKS.size():
		_spark_wait[k] -= dt; _flash[k].visible = _spark_wait[k] > 100.0
		if _spark_wait[k] > 100.0:
			_flash[k].light_energy = randf_range(0.5, 7.0)
			if _spark_wait[k] < 100.05: _spark_wait[k] = randf_range(2.5, 11.0)
		elif _spark_wait[k] <= 0.0: _spark_wait[k] = 100.0 + randf_range(0.15, 0.4); _sparks[k].restart(); at("spark", SPARKS[k], 0.8, 1.0, 9.0)
	for k in DRIPS.size():
		_drip_at[k] += dt; var fall := DRIPS[k].y - 4.9 * _drip_at[k] * _drip_at[k]; _drops[k].visible = _drip_at[k] > 0.0 and fall > 0.02; _drops[k].position.y = maxf(fall, 0.02)
		if fall <= 0.02 and _drip_at[k] > 0.0: at("drip", Vector3(DRIPS[k].x, 0.1, DRIPS[k].z), 0.5, 1.0, 5.0); _drip_at[k] = -randf_range(0.8, 5.0)
