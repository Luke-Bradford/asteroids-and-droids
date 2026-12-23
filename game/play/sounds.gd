class_name Sounds
extends Node
## Plays the ship's sounds. Loops fade toward the level they are given.

var _loops: Dictionary[String, AudioStreamPlayer] = {}
var _want: Dictionary[String, float] = {}
var _pool: Array[AudioStreamPlayer] = []


func _ready() -> void:
	for name: String in ["hum", "engine", "lase", "pumps", "static"]:
		var s := (load("res://assets/sounds/%s.wav" % name) as AudioStreamWAV).duplicate() as AudioStreamWAV
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate)
		var p := AudioStreamPlayer.new(); p.stream = s; p.volume_db = -80.0; add_child(p); p.play(); _loops[name] = p; _want[name] = 0.0
	for k in 10:
		var p := AudioStreamPlayer.new(); add_child(p); _pool.append(p)


func level(name: String, amount: float) -> void: _want[name] = amount


func pitch(name: String, amount: float) -> void: _loops[name].pitch_scale = amount


func play(name: String, volume := 1.0, pitch := 1.0) -> void:
	for p in _pool:
		if p.playing: continue
		p.stream = load("res://assets/sounds/%s.wav" % name); p.volume_db = linear_to_db(volume); p.pitch_scale = pitch * randf_range(0.96, 1.04); p.play()
		return


func _process(dt: float) -> void:
	for name in _loops:
		var p := _loops[name]
		p.volume_db = linear_to_db(maxf(0.0001, lerpf(db_to_linear(p.volume_db), _want[name], minf(1.0, dt * 5.0))))
