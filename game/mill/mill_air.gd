class_name MillAir
extends Node3D
## Sound that comes from places, how the hall answers it, and dust in the light.

var tremor := 0.0
## While this is set, what sounds here is kept to be told to somebody listening on another machine.
var passing := false
var passed: Array = []
var _pool: Array[AudioStreamPlayer3D] = []
var _loops := {}
var _own := {}
var _reverb := AudioEffectReverb.new()
## Out where there is no air, only what comes up through the feet is heard.
var _thin := AudioEffectLowPassFilter.new()
var _out := 0.0
var _motes := GPUParticles3D.new()
var _groan := 9.0
## loop: sound, place, loudness, how far it carries
var _places := {
	"cell": ["buzz", MillMap.MACHINES.cell.at + Vector3(0, 0.7, 0), 0.10, 3.0], "pilot": ["hum", MillMap.place("pilot", MillPilot.SLIT), 0.55, 9.0], "grinder": ["grind", MillMap.place("grinder", Vector3(0, 2.4, 0)), 0.8, 13.0], "chew": ["chew", MillMap.place("grinder", Vector3(0, 2.4, 0.5)), 1.0, 16.0],
	"grinder2": ["grind", MillMap.place("grinder2", Vector3(0, 2.4, 0)), 0.8, 13.0], "chew2": ["chew", MillMap.place("grinder2", Vector3(0, 2.4, 0.5)), 1.0, 16.0],
	"printer": ["print", MillMap.place("printer", Vector3(0, 1.4, 1.6)), 0.45, 6.0], "coolant": ["pump", MillMap.place("coolant", Vector3(-0.5, 1.0, 0)), 0.45, 8.0], "leak": ["steam", MillMap.place("coolant", MillWindows.SPLIT), 0.7, 8.0], "mill": ["mill", Vector3(3, 6, 30), 1.0, 46.0], "ring": ["reactor", Vector3(3, 6, 30), 0.0, 20.0], "blast": ["crush", Vector3(0, 5, 96), 0.9, 40.0],
	"hauler": ["motor", Vector3.ZERO, 0.35, 6.0], "lance": ["lase", MillIntake.SEAT, 0.55, 26.0], "intake": ["crush", Vector3(18.4, 1.6, MillGround.MOUTH), 0.45, 13.0], "feeder": ["motor", Vector3(14.6, 5.2, 35.4), 0.22, 9.0],
}


func setup() -> void:
	if AudioServer.get_bus_index("Hall") < 0: AudioServer.add_bus(); var i := AudioServer.bus_count - 1; AudioServer.set_bus_name(i, "Hall"); AudioServer.set_bus_send(i, "Master"); AudioServer.add_bus_effect(i, _reverb); AudioServer.add_bus_effect(i, _thin)
	else: _reverb = AudioServer.get_bus_effect(AudioServer.get_bus_index("Hall"), 0); _thin = AudioServer.get_bus_effect(AudioServer.get_bus_index("Hall"), 1)
	_reverb.room_size = 0.96; _reverb.damping = 0.35; _reverb.wet = 0.30; _reverb.dry = 0.9; _reverb.predelay_msec = 60.0
	for k in 16: var p := AudioStreamPlayer3D.new(); p.bus = "Hall"; p.attenuation_filter_cutoff_hz = 6000; add_child(p); _pool.append(p)
	for id: String in _places: var s: Array = _places[id]; var p := AudioStreamPlayer3D.new(); p.bus = "Hall"; p.stream = _loop(s[0]); p.position = s[1]; p.unit_size = s[3] * 0.45; p.max_distance = s[3] * 6.0; p.volume_db = -80; add_child(p); p.play(randf()); _loops[id] = p
	for name: String in ["void", "hum", "motion", "cutting", "scrape", "grind", "note", "note2"]: var p := AudioStreamPlayer.new(); p.stream = _loop(name.trim_suffix("2")); p.volume_db = -80; add_child(p); p.play(); _own[name] = p
	_dust()


func _loop(name: String) -> AudioStreamWAV: var s := (load("res://assets/sounds/%s.wav" % name) as AudioStreamWAV).duplicate() as AudioStreamWAV; s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); return s


func at(name: String, where: Vector3, volume := 1.0, pitch := 1.0, far := 10.0) -> void:
	if passing and passed.size() < 60: passed.append([name, where, volume, pitch, far])
	for p in _pool:
		if p.playing: continue
		p.stream = load("res://assets/sounds/%s.wav" % name); p.position = where; p.volume_db = linear_to_db(maxf(volume, 0.0001)); p.pitch_scale = pitch * randf_range(0.95, 1.05); p.unit_size = far * 0.45; p.max_distance = far * 8.0; p.play(); return


func own(name: String, amount: float, pitch: float, dt: float) -> void:
	var p: AudioStreamPlayer = _own[name]; p.volume_db = linear_to_db(maxf(0.0001, lerpf(db_to_linear(p.volume_db), amount, minf(1.0, dt * 9.0)))); p.pitch_scale = lerpf(p.pitch_scale, pitch, minf(1.0, dt * 7.0))


## The ring's note, through the walk and the wires and what stands on them. While one length of the twelve does not carry there are two of them, not quite
## in tune, and they beat; that slows as it cools, and with the strap off there is one.
func _ring(sim: MillSim, ear: Vector3, dt: float) -> void:
	var r := sim.gate.ring; var loud := 0.0 if not MillGate.within(ear) else 0.16 if MillGate.at_ring(ear) else 0.05; var off := 0.0 if not r.strap else 0.006 if r.cold() else 0.022
	own("note", loud * (1.0 + sim.forty.wide), 1.0 + 0.12 * sim.forty.wide, dt); own("note2", loud * 0.9 * float(r.strap), 1.0 + off, dt)


func outside(how: float, dt: float) -> void: _out = move_toward(_out, how, dt * 1.6); _thin.cutoff_hz = lerpf(18000.0, 420.0, sqrt(_out)); _reverb.wet = minf(_reverb.wet, lerpf(0.30, 0.02, _out)); _motes.emitting = _out < 0.5


func _dust() -> void:
	var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(8, 3.5, 8); m.gravity = Vector3(0, -0.012, 0); m.initial_velocity_max = 0.05; m.spread = 180
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.3, 1]); var tex := GradientTexture1D.new(); tex.gradient = fade; m.color_ramp = tex
	_motes.process_material = m; _motes.amount = 700; _motes.lifetime = 9.0; _motes.preprocess = 6.0; _motes.visibility_aabb = AABB(Vector3.ONE * -12, Vector3.ONE * 24)
	var q := QuadMesh.new(); q.size = Vector2(0.009, 0.009); var mat := StandardMaterial3D.new(); mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.vertex_color_use_as_albedo = true; mat.albedo_color = Color(0.9, 0.86, 0.78, 0.7)
	# Round and soft, and gone before it is close enough to see that it is flat.
	var soft := Gradient.new(); soft.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)]); var spot := GradientTexture2D.new(); spot.gradient = soft; spot.width = 32; spot.height = 32; spot.fill = GradientTexture2D.FILL_RADIAL; spot.fill_from = Vector2(0.5, 0.5); spot.fill_to = Vector2(0.5, 0.0); mat.albedo_texture = spot
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; mat.distance_fade_min_distance = 0.5; mat.distance_fade_max_distance = 1.4; q.material = mat; _motes.draw_pass_1 = q; _motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_motes)


func follow(sim: MillSim, ear: Vector3, bays: Array[MillReclaim], hauler: Vector3, hauler_moves: float, dt: float) -> void:
	_motes.position = ear; tremor = maxf(0.0, tremor - dt * 0.4); (_loops.hauler as Node3D).position = hauler
	var want := {"cell": 1.0, "pilot": 0.0, "grinder": sim.pace("grinder"), "grinder2": sim.pace("grinder2"), "chew": sim.pace("grinder") if bays[0].eating >= 0 else 0.0, "chew2": sim.pace("grinder2") if bays[1].eating >= 0 else 0.0, "printer": 1.0 if sim.working("printer") else 0.0, "coolant": 1.0 if sim.pumping() else 0.0, "leak": sim.leaking(), "mill": clampf(absf(sim.spin) * 1.6, 0.0, 1.0), "ring": 0.0, "blast": 1.0 if sim.on.blast and sim.open < 1.0 else 0.0, "hauler": hauler_moves, "lance": 1.0 if sim.intake.cutting(sim) else 0.0, "intake": sim.intake.pull(sim), "feeder": sim.intake.pull(sim)}
	if sim.gives("pilot") > 0.0: want.pilot = 0.35 + 0.65 * clampf(sim.net_of("pilot").demand / 14.0, 0.0, 1.0)
	for id: String in _loops:
		var p: AudioStreamPlayer3D = _loops[id]; var loud: float = want[id] * _places[id][2]; p.volume_db = linear_to_db(maxf(0.0001, lerpf(db_to_linear(p.volume_db), loud, minf(1.0, dt * 2.2)))); var pitch := 1.0 if want[id] > 0.0 else 0.5
		if id == "mill": pitch = 0.45 + 0.6 * absf(sim.spin)
		elif id == "pilot": pitch = 0.62 + 0.22 * want.pilot
		elif id in MillMap.BAYS: pitch = (0.82 if bays[MillMap.BAYS.find(id)].eating >= 0 else 1.0) * (0.55 + 0.45 * sim.pace(id)) if want[id] > 0.0 else 0.4
		elif id == "printer" and want[id] > 0.0: pitch = 0.6 + 0.4 * sim.pace(id)
		elif id == "coolant" and want[id] > 0.0: pitch = 0.34 + 0.16 * sim.pace(id)
		p.pitch_scale = maxf(0.05, lerpf(p.pitch_scale, pitch, minf(1.0, dt * 2.5)))
	var small := ear.z > 98.0 and MillPorch.aboard(ear); _reverb.room_size = lerpf(_reverb.room_size, 0.72 if small else 0.96, dt); _reverb.wet = lerpf(_reverb.wet, 0.2 if small else 0.30, dt)
	own("void", 0.34 if not small else 0.16, 1.0, dt); own("hum", (0.12 if sim.working("hall") and not small else (0.06 if sim.working("commons") and small else 0.0)) + 0.34 * sim.forty.wide, 1.0 + 0.45 * sim.forty.wide, dt); _ring(sim, ear, dt); _groan -= dt
	if _groan <= 0.0: _groan = randf_range(24, 60); at("groan%d" % randi_range(1, 4), ear + Vector3(randf_range(-1, 1), randf_range(0.2, 0.9), randf_range(-1, 1)).normalized() * randf_range(18, 40), 0.6, randf_range(0.7, 1.0), 30.0); tremor = maxf(tremor, 0.12)
