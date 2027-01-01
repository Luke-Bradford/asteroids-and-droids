extends "res://tests/mill_play.gd"
## The game played by somebody who is told nothing. It stands still until told which keys to hold and for how long, and answers with what can be seen and heard:
##   AAD_SANDBOX=1 AT=<folder> godot --path game -s dev/by_eye.gd          and then, for each go,   bash tools/by_eye.sh <folder> "hold w 2; turn -40; click"
## A go is any of these, one after another with ; between:
##   hold <keys> <seconds>     keys joined by +, as w+shift or e or lmb       press <key>        down <key>   up <key>   click   wait <seconds>
##   turn <degrees>  to the right, less than nothing to the left              tilt <degrees>  up             point <x> <y>   a click at a place in the picture
## For each: <n>.png as it stands at the end, <n>-way.png what was seen on the way there, <n>.txt what was heard. <folder>/log.txt is for whoever set it going, not for the player.
const SMALL := Vector2i(640, 360)
const MOST := 9
const QUIET := 0.02
var _at := ""
var _n := 0
var _said := ""
var _way: Array[Image] = []
var _next := 0.0
var _each := 1.0
var _clock := 0.0
var _heard := {}
var _was := {}


func _initialize() -> void:
	_at = OS.get_environment("AT"); OS.add_logger(_errors); root.size = Vector2i(1280, 720); root.title = "CURRENT GAME, played by eye"; root.unfocusable = true; root.mouse_passthrough = true
	await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); _answer(); var last := Time.get_ticks_msec()
	while Time.get_ticks_msec() - last < 1800000:  # nobody has said anything for half an hour: gone
		await process_frame; var ask := _at.path_join("ask.txt"); if not FileAccess.file_exists(ask): continue
		var said := FileAccess.get_file_as_string(ask).strip_edges(); DirAccess.remove_absolute(ask); if said == "stop": break
		_n += 1; _said = said; paused = false; Engine.max_fps = 0; await _go(said); _answer(); last = Time.get_ticks_msec()
	print("PLAYED BY EYE, %d goes, %d errors" % [_n, _errors.count]); quit()


func _answer() -> void:
	paused = true; Engine.max_fps = 8; root.get_texture().get_image().save_png(_at.path_join("%03d.png" % _n))
	if _way.size() > 1:
		var wide := 3; var sheet := Image.create_empty(SMALL.x * wide, SMALL.y * ceili(_way.size() / float(wide)), false, Image.FORMAT_RGB8)
		for k in _way.size(): sheet.blit_rect(_way[k], Rect2i(Vector2i.ZERO, SMALL), Vector2i(k % wide * SMALL.x, k / wide * SMALL.y))
		sheet.save_png(_at.path_join("%03d-way.png" % _n))
	var f := FileAccess.open(_at.path_join("log.txt"), FileAccess.READ_WRITE if _n > 0 else FileAccess.WRITE); f.seek_end()
	f.store_line(JSON.stringify({"n": _n, "said": _said, "t": snappedf(g.sim.time, 0.1), "at": str(g.body.position.snapped(Vector3.ONE * 0.1)), "looks": str(Vector2(rad_to_deg(g.yaw), rad_to_deg(g.pitch)).round()), "aim": g.sim.aim(), "flags": g.sim.flags.keys(), "on": g.sim.on.keys().filter(func(id: String) -> bool: return g.sim.on[id])})); f.close()
	var heard := FileAccess.open(_at.path_join("%03d.new" % _n), FileAccess.WRITE); heard.store_string("\n".join(_heard.keys()) if not _heard.is_empty() else "nothing new"); heard.close()
	DirAccess.rename_absolute(_at.path_join("%03d.new" % _n), _at.path_join("%03d.txt" % _n)); _way.clear(); _heard.clear()


func _go(said: String) -> void:
	var all: Array[PackedStringArray] = []; var long := 0.0
	for one in said.split(";", false): var w := one.strip_edges().to_lower().split(" ", false); if not w.is_empty(): all.append(w); long += float(w[-1]) if w[0] in ["hold", "wait"] else 0.5
	_each = maxf(0.8, long / (MOST - 1)); _clock = 0.0; _next = 0.0
	for w in all:
		match w[0]:
			"hold": await _hold(w[1], clampf(float(w[2]) if w.size() > 2 else 0.5, 0.05, 30.0))
			"wait": await _pass(clampf(float(w[1]), 0.05, 60.0))
			"press": await _hold(w[1], 0.12)
			"click": await _hold("lmb", 0.1)
			"down": _put(w[1], true); await _pass(0.1)
			"up": _put(w[1], false); await _pass(0.1)
			"turn": await _turn(Vector2(float(w[1]), 0.0))
			"tilt": await _turn(Vector2(0.0, -float(w[1])))
			"point": await _point(Vector2(float(w[1]), float(w[2])))
			_: _heard["(no such thing to do: %s)" % " ".join(w)] = true
	await _pass(0.35)


func _hold(keys: String, seconds: float) -> void:
	for k in keys.split("+"): _put(k, true)
	await _pass(seconds)
	for k in keys.split("+"): _put(k, false)
	await _pass(0.1)


func _put(k: String, down: bool) -> void:
	if k in ["lmb", "rmb"]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT if k == "lmb" else MOUSE_BUTTON_RIGHT; e.pressed = down; e.position = root.get_visible_rect().size / 2.0; e.global_position = e.position; Input.parse_input_event(e); return
	var code := OS.find_keycode_from_string({"esc": "Escape", "ctrl": "Ctrl"}.get(k, k)); if code == KEY_NONE: _heard["(no such key: %s)" % k] = true; return
	key(code, down)


## As a hand moves a mouse: so much a picture, and no jump.
func _turn(by: Vector2) -> void:
	var left := by / rad_to_deg(0.0022 * g.settings.sensitivity)
	while left.length() > 0.5: var bit := left.limit_length(60.0); left -= bit; var e := InputEventMouseMotion.new(); e.relative = bit; e.position = root.get_visible_rect().size / 2.0; e.global_position = e.position; Input.parse_input_event(e); await _frame()
	await _pass(0.1)


func _point(p: Vector2) -> void:
	var m := InputEventMouseMotion.new(); m.position = p; m.global_position = p; Input.parse_input_event(m); await _pass(0.1)
	for down in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = p; e.global_position = p; Input.parse_input_event(e); await _pass(0.1)


func _pass(seconds: float) -> void: var till := _clock + seconds; while _clock < till: await _frame()
func _frame() -> void:
	await process_frame; _clock += root.get_process_delta_time(); _listen()
	if _clock < _next or _way.size() >= MOST: return
	_next = _clock + _each; var i := root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); i.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR); _way.append(i)


## What begins to sound, which side of the head it is on, and how far off.
func _listen() -> void:
	for p: AudioStreamPlayer3D in g.air._pool:
		var now := p.playing and p.get_playback_position() >= 0.0; var new: bool = now and (not _was.get(p, false) or p.stream != _was.get([p], null)); _was[p] = now; _was[[p]] = p.stream
		if not new or p.stream == null or db_to_linear(p.volume_db) < QUIET: continue
		var to := g.camera.to_local(p.global_position); var far := to.length(); if far > p.max_distance: continue
		var side := "close by" if far < 1.0 else ("ahead" if absf(to.x) < -to.z * 0.6 else "behind" if absf(to.x) < to.z * 0.6 else "to the right" if to.x > 0.0 else "to the left"); var how := "" if far < 1.0 else ", near" if far < 5.0 else ", some way off" if far < 20.0 else ", far off"
		_heard["%s: %s%s" % [p.stream.resource_path.get_file().get_basename().rstrip("0123456789"), side, how]] = true
