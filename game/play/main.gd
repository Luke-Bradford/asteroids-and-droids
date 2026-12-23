class_name Main
extends Node3D
## Ties the rules to what is seen and heard, and the player to a droid.

enum Mode { MENU, WALK, SEAT }

const SAVE := "user://game.json"
const EYE_HEIGHT := 1.42
const WALK := 2.3
const NONE := -1
const STATION_NAMES: Array[String] = ["Droids", "Scanner", "Mining", "Helm", "Ship systems"]

var sim: Sim
var ship := Ship.new()
var space := SpaceView.new()
var vision := Vision.new()
var hud := Hud.new()
var menu := Menu.new()
var sounds := Sounds.new()
var settings := Settings.load_or_new()
var camera := Camera3D.new()
var body := CharacterBody3D.new()
var stations: Array[Station] = []
var droids: Array[DroidBody] = []
var mode := Mode.MENU
var before_menu := Mode.WALK
var station := NONE
## 0 sitting back with the windows in view, 1 leaning in to read the screen.
var lean := 1.0
## True while a droid on foot is using the ship over the wireless link.
var linked := false
var _swing := 0.0
var _near := 0.0
var yaw := PI
var pitch := 0.0
var seat_look := Vector2.ZERO
var _started := false
var _hold := 0.0
var _hold_what := ""
var _power := 0.0
var _seen := 0.0
var _glitch := 0.0
var _clock := 0.0
var _step := 0.0
var _saved := 0.0
var _mouse := Vector2.ZERO
var _last_station := 0
var _drag_look := false
var _jumps: Array[float] = []
var _sight_view := SubViewport.new()
var _sight_cam := Camera3D.new()
var _eye_view := SubViewport.new()
var _eye_cam := Camera3D.new()
var _panes: Array[ShaderMaterial] = []
var _tune := AutoTune.new()
var _shake := 0.0
var _tick := 0.0
var _card_time := 0.0
## Set by tests and the still-picture tool, so nothing touches the real save or window.
var sandbox := OS.has_environment("AAD_SANDBOX")


func _ready() -> void:
	get_tree().auto_accept_quit = false
	for path: String in ["droids", "scan", "mining", "helm", "ship"]:
		stations.append((load("res://ui/station_%s.gd" % path) as GDScript).new() as Station)
	var contents: Array[Control] = []; contents.assign(stations)
	add_child(ship); ship.build(contents)
	for p in ship.find_children("Pane*", "MeshInstance3D", true, false): _panes.append((p as MeshInstance3D).material_override as ShaderMaterial)
	_load_or_new()
	add_child(space); space.setup(sim.field, ship.turrets)
	for v: Array in [[_sight_view, _sight_cam, Vector2i(960, 470)], [_eye_view, _eye_cam, Vector2i(380, 238)]]:
		var view: SubViewport = v[0]; var cam: Camera3D = v[1]
		view.size = v[2]; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; view.world_3d = get_viewport().world_3d; view.own_world_3d = false
		add_child(view); view.add_child(cam)
		var e := space.env.duplicate() as Environment
		e.ssao_enabled = false; e.ssil_enabled = false; e.ssr_enabled = false; e.volumetric_fog_enabled = false; e.tonemap_exposure = 1.1
		cam.environment = e; cam.far = 4000.0; cam.near = 0.05; cam.current = true; cam.cull_mask = 0xFFFFF & ~SpaceView.HEAT_LAYER
	_sight_cam.position = Vector3(0, 0.9, -13.4); _eye_cam.fov = 88.0
	(stations[2] as Object).set("camera", _sight_cam); (stations[2] as Object).set("sight", _sight_view.get_texture())
	(stations[0] as Object).set("feed", _eye_view.get_texture()); (stations[0] as Object).set("take_over", take_over); (stations[1] as Object).set("hail", hail)
	for s in stations: s.clicked = func() -> void: sounds.play("click", 0.6)
	var shape := CollisionShape3D.new(); var capsule := CapsuleShape3D.new(); capsule.radius = 0.27; capsule.height = 1.5; shape.shape = capsule; shape.position.y = 0.77
	body.add_child(shape); body.floor_snap_length = 0.2; add_child(body)
	camera.fov = 78.0; camera.near = 0.04; camera.far = 4000.0; camera.rotation_order = EULER_ORDER_YXZ; camera.cull_mask = 0xFFFFF & ~2 & ~SpaceView.HEAT_LAYER; add_child(camera); camera.make_current()
	add_child(vision); vision.attach(camera)
	add_child(sounds); add_child(hud); menu.settings = settings; menu.subtitle = "The bridge, and the dark outside"; menu.other = {"label": "Go to the Works: repair and salvage", "scene": "res://works/works.tscn"}; add_child(menu)
	menu.resumed.connect(_resume); menu.restarted.connect(_restart); menu.changed.connect(_apply)
	_bind(); _apply(); _place_player()
	menu.open(false)
	if sandbox and OS.has_environment("AAD_STILL"): _still(OS.get_environment("AAD_STILL"))


## For checking a finished build: start, restart the reactor, save one picture, and close.
func _still(path: String) -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_resume(); sim.restart_reactor(); me().at = Vector2(0, 21.6); me().facing = 0.0; _place_player()
	var f := sim.field; var r := f.rocks[0]; f.pos = f.place(r) + Vector3(0, 0, r.radius + 75.0); r.known = true; f.lamps = true; sit()
	await get_tree().create_timer(6.0).timeout
	await RenderingServer.frame_post_draw
	var saved := get_viewport().get_texture().get_image().save_png(path)
	print("STILL ", error_string(saved), " | ", RenderingServer.get_video_adapter_name(), " | fps ", Engine.get_frames_per_second(), " | frame ms ", snappedf(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), 0.1))
	get_tree().quit()


# --- starting, saving --------------------------------------------------------

func _load_or_new() -> void:
	sim = null
	if not sandbox and FileAccess.file_exists(SAVE): sim = Sim.from_save(FileAccess.get_file_as_string(SAVE))
	_started = sim != null
	if sim == null: sim = Sim.new()


func _bind() -> void:
	for s in stations: s.sim = sim
	sim.said.connect(func(t: String, k: String) -> void:
		hud.tell(t, k)
		if k == "good": sounds.play("good", 0.5)
		elif k == "warn": sounds.play("warn", 0.4))
	sim.happened.connect(_on_event)
	for d in droids: d.queue_free()
	droids.clear()
	_power = 1.0 if sim.online("reactor") else 0.0; _seen = sim.sight()


func _on_event(what: String, _where: Vector3) -> void:
	match what:
		"reactor": sounds.play("reactor", 1.0); _glitch = 0.9
		"ping": sounds.play("ping", 0.6)
		"charge": sounds.play("charge", 0.7)
		"fire": sounds.play("thump", 0.9); _shake = 0.5
		"chunk": sounds.play("crack", 0.35, 0.8)
		"freed": sounds.play("groan2", 0.8, 0.8); _shake = 1.0
		"taste": sounds.play("good", 0.4, 1.3)
		"contact": sounds.play("ping", 0.2, 1.6)
		"overheat": sounds.play("steam", 0.7)
		"collected": sounds.play("collect", 0.35)
		"built": sounds.play("good", 0.7, 0.8)
		"ending": hud.speak(Story.HAIL); sounds.play("static", 0.8); _glitch = 1.0


func save() -> void:
	if sandbox: return
	var f := FileAccess.open(SAVE + ".new", FileAccess.WRITE)
	if f == null: hud.tell("Could not save the game.", "warn"); return
	f.store_string(sim.to_save()); f.close()
	# Swap in only once written, so a crash mid-save cannot lose the old one.
	if DirAccess.rename_absolute(SAVE + ".new", SAVE) != OK: hud.tell("Could not save the game.", "warn")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: save(); get_tree().quit()
	elif what == NOTIFICATION_EXIT_TREE: space.close(); sim.field.close()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == Mode.WALK and not sandbox: open_menu()


func _restart() -> void:
	sim.field.close(); sim = Sim.new(); _started = false; station = NONE; hud.lines.clear(); hud.speech = ""; hud.card = ""
	space.fill(sim.field)
	_bind(); _place_player(); before_menu = Mode.WALK; save(); menu.open(false)


func _apply() -> void:
	if sandbox: settings.fullscreen = false; settings.quality = int(OS.get_environment("AAD_QUALITY")) if OS.has_environment("AAD_QUALITY") else 2
	settings.apply(get_viewport(), space.env, space.sun)


func open_menu() -> void:
	if mode == Mode.MENU: return
	before_menu = mode; mode = Mode.MENU; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for s in stations: s.leave()
	save(); menu.open(true)


func _resume() -> void:
	menu.close(); _started = true; mode = before_menu
	if mode == Mode.WALK: _capture()


func _capture() -> void:
	if not _drag_look: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# --- being a droid -----------------------------------------------------------

func me() -> Dictionary: return sim.droids[sim.player]


func _place_player() -> void:
	var d := me()
	body.position = Vector3(d.at.x, 0.02, d.at.y); yaw = d.facing; pitch = 0.0; body.velocity = Vector3.ZERO
	if mode != Mode.MENU: mode = Mode.WALK


func take_over(id: int) -> void:
	if mode == Mode.SEAT: me().at = Layout.NODES["chair"]
	linked = false
	if not sim.take_over(id): return
	_glitch = 1.2; sounds.play("static", 0.5); station = NONE
	for s in stations: s.leave()
	mode = Mode.WALK; _place_player(); _capture()
	hud.tell("You are %s." % me().name, "")


func sit() -> void:
	if not sim.flags.has("seated"): hud.tell("Wireless link paired. Press Tab anywhere aboard to use the ship from where you stand.", "alert")
	mode = Mode.SEAT; station = NONE; lean = 1.0; _near = 0.0; _swing = 0.0; seat_look = Vector2.ZERO; sim.flags["seated"] = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; sounds.play("collect", 0.3); _glitch = 0.3
	me().at = Layout.NODES["chair"]; _mouse = get_viewport().get_visible_rect().size / 2


func stand() -> void:
	for s in stations: s.leave()
	station = NONE; linked = false; mode = Mode.WALK; me().at = Layout.NODES["chair"]; me().facing = PI; _place_player(); _capture()


func focus(k: int) -> void:
	if station >= 0: stations[station].leave()
	station = k; _last_station = k; lean = 1.0; seat_look = Vector2.ZERO
	if k == 2: stations[2].call("point_at_target")
	sounds.play("click", 0.5, 0.8)


func hail() -> void: sim.hail()


## Reach the ship's systems from anywhere aboard. Needs the pairing made at the bridge,
## and the network that carries it.
func open_link() -> void:
	if not sim.flags.has("seated"): hud.tell("No link. Pair with the ship at the command chair first.", "warn"); return
	if not sim.online("network"): hud.tell("No link. The camera network that carries it is offline.", "warn"); return
	linked = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; _mouse = get_viewport().get_visible_rect().size / 2
	body.velocity = Vector3.ZERO; focus(maxi(_last_station, 0))


func close_link() -> void:
	if station >= 0: stations[station].leave()
	station = NONE; linked = false; _capture()


## At a station, whether from the chair or over the link.
func plugged() -> bool: return station >= 0 and (mode == Mode.SEAT or linked)


# --- input -------------------------------------------------------------------

## Where the mouse is comes from its own events, so a click always lands where it was made.
func _input(event: InputEvent) -> void:
	if event is InputEventMouse and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: _mouse = event.position


func _unhandled_input(event: InputEvent) -> void:
	if mode == Mode.MENU:
		if event.is_action_pressed("ui_cancel") and _started: _resume()
		return
	if hud.speech != "":
		if (event is InputEventKey and event.pressed and event.physical_keycode in [KEY_E, KEY_ESCAPE, KEY_SPACE, KEY_ENTER]) or (event is InputEventMouseButton and event.pressed):
			if not hud.spoken(): hud._shown = 99999.0
			else:
				if hud.speech == Story.HAIL: hud.card = "END OF DEMO\nThe belt is still there. Keep mining, or start again."; _card_time = 9.0
				hud.speech = ""
		return
	if event is InputEventMouseMotion: _mouse_moved(event)
	elif event is InputEventMouseButton: _mouse_pressed(event)
	elif event is InputEventKey and event.pressed and not event.echo: _key(event.physical_keycode)


func _key(code: Key) -> void:
	if code == KEY_ESCAPE:
		if linked: close_link()
		elif mode == Mode.SEAT and station >= 0: stations[station].leave(); station = NONE
		else: open_menu()
	elif linked:
		if code >= KEY_1 and code <= KEY_5: focus(code - KEY_1)
		elif code == KEY_TAB or code == KEY_F: close_link()
		elif code == KEY_Q or code == KEY_E: focus(posmod(station + (1 if code == KEY_E else -1), 5))
	elif mode == Mode.SEAT:
		if code >= KEY_1 and code <= KEY_5: focus(code - KEY_1)
		elif code == KEY_F or code == KEY_E and station < 0: stand()
		elif code == KEY_SPACE: lean = 0.0 if lean > 0.5 else 1.0
		elif code == KEY_A or code == KEY_LEFT: focus(maxi(0, station - 1) if station >= 0 else 1)
		elif code == KEY_D or code == KEY_RIGHT: focus(mini(4, station + 1) if station >= 0 else 3)
		elif code == KEY_W or code == KEY_UP: focus(2 if station < 0 else station)
		elif code == KEY_S or code == KEY_DOWN: lean = 0.0
	elif code == KEY_TAB: open_link()
	elif code == KEY_E or code == KEY_F: _use(code == KEY_F)


func _mouse_moved(e: InputEventMouseMotion) -> void:
	if linked: stations[station].pointer = _pointer_on(station)
	elif mode == Mode.WALK:
		var dragging := (e.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0
		if _drag_look and not dragging: return
		if not _drag_look and _is_jump(e.relative): return
		_turn(-e.relative * 0.0022 * settings.sensitivity * (1.8 if _drag_look else 1.0))
	elif (e.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0: seat_look -= e.relative * 0.003
	elif station >= 0: stations[station].pointer = _pointer_on(station)


## Over Remote Desktop a captured mouse reports huge false movements. Ignore them, and
## after several switch to dragging with the right button held.
func _is_jump(moved: Vector2) -> bool:
	var s := get_viewport().get_visible_rect().size
	if absf(moved.x) < maxf(150.0, s.x * 0.25) and absf(moved.y) < maxf(150.0, s.y * 0.25): return false
	_jumps.append(_clock); _jumps = _jumps.filter(func(t: float) -> bool: return _clock - t < 0.5)
	if _jumps.size() >= 3:
		_drag_look = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		hud.tell("Mouse capture is not working here. Hold the right button and drag to look.", "warn")
	return true


func _turn(by: Vector2) -> void:
	yaw = wrapf(yaw + by.x, -PI, PI); pitch = clampf(pitch + by.y, -1.4, 1.4)


func _mouse_pressed(e: InputEventMouseButton) -> void:
	if mode != Mode.SEAT and not linked: return
	if e.button_index == MOUSE_BUTTON_LEFT and e.pressed and hud.tab_at(e.position) >= 0: focus(hud.tab_at(e.position)); return
	if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: lean = minf(1.0, lean + 0.2)
	elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: lean = maxf(0.0, lean - 0.2)
	elif e.button_index == MOUSE_BUTTON_LEFT:
		if not e.pressed:
			if station >= 0: stations[station].release()
			return
		for k in stations.size():
			if linked and k != station: continue
			var at := _pointer_on(k)
			if at.x < 0.0: continue
			if k == station: stations[k].press(at)
			else: focus(k)
			return


## Where the mouse is on one of the screens, allowing for the bend of the droid's lens.
func _pointer_on(k: int) -> Vector2:
	if linked:
		var r := hud.panel()
		return (_mouse - r.position) / r.size * Vector2(ship.screens[k].viewport.size) if r.has_point(_mouse) else Vector2(-1, -1)
	var s := get_viewport().get_visible_rect().size
	var c := _mouse / s - Vector2(0.5, 0.5)
	var p := (Vector2(0.5, 0.5) + c * (1.0 + c.length_squared() * 0.07 * (0.5 + vision.wear))) * s
	return ship.screens[k].pixel_at(camera.project_ray_origin(p), camera.project_ray_normal(p))


## What E would do here: {text, hold (seconds, 0 for a tap), act}.
func _offer() -> Dictionary:
	var at := Vector2(body.position.x, body.position.z)
	if at.distance_to(Vector2(0, 0.9)) < 1.35: return {"text": "E  Take the command chair", "hold": 0.0, "act": sit}
	if not sim.online("reactor") and at.distance_to(Vector2(0, 38.2)) < 1.4:
		return {"text": "Hold E  Restart the reactor", "hold": 2.5, "id": "reactor", "act": func() -> void: sim.restart_reactor(); save()}
	for d in sim.droids:
		if d.id == sim.player or (d.at as Vector2).distance_to(at) > 1.3: continue
		if not d.awake: return {"text": "E  Wake %s" % d.name, "hold": 0.0, "act": func() -> void: sim.wake(d.id)} if sim.online("reactor") else {"text": "%s: dormant. No power to wake it" % d.name, "hold": -1.0}
	var log := Story.near(at)
	if log >= 0: return {"text": "E  Read the %s" % Story.LOGS[log].name, "hold": 0.0, "act": func() -> void: hud.speak(Story.LOGS[log].text); sounds.play("static", 0.25)}
	for id: String in Layout.SYSTEM_NODES:
		if (Layout.NODES[Layout.SYSTEM_NODES[id]] as Vector2).distance_to(at) > 1.2 or sim.condition[id] >= 100.0: continue
		if id == "reactor" and not sim.online("reactor"): continue
		return {"text": "Hold E  Repair %s  %d%%" % [Sim.SYSTEM_NAMES[id].to_lower(), int(sim.condition[id])], "hold": 9999.0, "id": id, "tick": func(dt: float) -> void: sim.mend(id, dt)}
	for d in sim.droids:
		if d.id != sim.player and d.awake and (d.at as Vector2).distance_to(at) < 1.3: return {"text": "E  Become %s" % d.name, "hold": 0.0, "act": func() -> void: take_over(d.id)}
	return {}


func _use(chair_only: bool) -> void:
	var o := _offer()
	if o.is_empty() or o.hold != 0.0 or (chair_only and o.act != sit): return
	(o.act as Callable).call()


# --- each frame --------------------------------------------------------------

func _process(delta: float) -> void:
	var dt := minf(delta, 0.1); _clock += dt
	if mode != Mode.MENU and hud.speech == "":
		if linked: _sit(dt)
		elif mode == Mode.WALK: _walk(dt)
		else: _sit(dt)
		var left := dt
		while left > 0.0: sim.step(minf(left, 0.034)); left -= 0.034
		_saved += dt
		if _saved > 20.0: _saved = 0.0; save()
		if not sandbox: _tune.watch(delta, get_viewport(), settings, func() -> void: _apply(); hud.tell("Graphics set to %s for this machine. Change it in the menu." % Settings.QUALITY[settings.quality].to_lower(), ""))
	_show(dt)


## Nothing outside can be heard. What the lasers do comes up through the frame: a deep
## note while they burn, the coolant pumps working harder as they heat, and the patter of
## grit on the plating.
func _hull(dt: float) -> void:
	var f := sim.field; var awake := mode != Mode.MENU; var burning: bool = f.beam.on and awake
	sounds.level("lase", (0.55 if f.beam.rock >= 0 else 0.32) if burning else 0.0); sounds.level("pumps", clampf(f.heat * 1.1 - 0.05, 0.0, 0.7) if awake else 0.0); sounds.pitch("pumps", 0.75 + f.heat * 0.7)
	_shake = maxf(0.0, _shake - dt * 1.6); _tick -= dt
	if awake and f.grit > 0.15 and f.beam.rock >= 0 and _tick <= 0.0: _tick = randf_range(0.04, 0.5) / f.grit; sounds.play("grit%d" % randi_range(1, 3), randf_range(0.06, 0.22) * f.grit, randf_range(0.8, 1.4))


func _walk(dt: float) -> void:
	var keys := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up"))
	if keys != Vector2.ZERO: _turn(Vector2(-keys.x, keys.y) * 1.8 * dt)
	var go := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))).limit_length(1.0)
	var pace := WALK * (1.7 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0)
	var want := Basis(Vector3.UP, yaw) * Vector3(go.x, 0, go.y) * pace
	body.velocity = body.velocity.lerp(want, minf(1.0, dt * 9.0)); body.velocity.y = 0.0
	body.move_and_slide(); body.position.y = 0.02
	var d := me(); d.at = Vector2(body.position.x, body.position.z); d.facing = yaw
	_step += Vector2(body.velocity.x, body.velocity.z).length() * dt
	if _step > 0.95: _step = 0.0; sounds.play("step", 0.35)
	var o := _offer(); hud.prompt = o.get("text", ""); hud.progress = -1.0
	var id: String = o.get("id", "")
	if o.get("hold", 0.0) > 0.0 and Input.is_physical_key_pressed(KEY_E):
		if _hold_what != id: _hold_what = id; _hold = 0.0
		_hold += dt
		if o.has("tick"): (o.tick as Callable).call(dt); hud.progress = sim.condition[id] / 100.0
		else:
			hud.progress = _hold / o.hold
			if _hold >= o.hold: _hold = 0.0; _hold_what = ""; (o.act as Callable).call()
	else: _hold = 0.0; _hold_what = ""


func _sit(dt: float) -> void:
	hud.prompt = ""; hud.progress = -1.0
	seat_look = Vector2(clampf(seat_look.x, -2.2, 2.2), clampf(seat_look.y, -0.8, 0.9))
	if station == 2: stations[2].pointer = _pointer_on(2); stations[2].call("drive", dt)
	else: sim.field.fire(sim.field.aim, false)


func _show(dt: float) -> void:
	while droids.size() < sim.droids.size():
		var made := DroidBody.new(); made.setup(sim.droids[droids.size()].kind, droids.size() + 1); add_child(made); droids.append(made); made._last = sim.droids[droids.size() - 1].at
	for k in droids.size():
		droids[k].follow(sim.droids[k], dt)
		var hidden := 2 if k == sim.player else 1
		if droids[k].get_meta("layer", 0) != hidden:
			droids[k].set_meta("layer", hidden)
			for v: Node in droids[k].find_children("*", "VisualInstance3D", true, false):
				if not v is Light3D: (v as VisualInstance3D).layers = hidden
	space.follow(sim.field, _power, dt)
	_camera(dt)
	var walkers: Array[Dictionary] = []
	for d in sim.droids:
		if d.awake: walkers.append(d)
	for pane in _panes:
		pane.set_shader_parameter("health", clampf(sim.condition["network"] / 100.0, 0.15, 0.9)); pane.set_shader_parameter("live", _power)
	for at in ship.run_doors(walkers, dt):
		if at.distance_to(camera.position) < 9.0: sounds.play("door", 0.5 * clampf(2.0 / at.distance_to(camera.position), 0.1, 1.0))
	_power = move_toward(_power, 1.0 if sim.online("reactor") else 0.0, dt * 0.35)
	var flicker := 1.0 if _power > 0.95 or _power < 0.05 or randf() > 0.25 else 0.3
	ship.set_power_level(_power * flicker, _clock); ship.show_ore(sim.hold)
	ship.forge_light.light_energy = 2.2 * _power * (1.0 + 0.3 * sin(_clock * 7.0)) * (1.0 if sim.strength("forge") > 0 else 0.25)
	_see(dt)
	_sight_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if plugged() and station == 2 else SubViewport.UPDATE_DISABLED
	var watching := plugged() and station == 0 and sim.online("reactor")
	_eye_view.render_target_update_mode = SubViewport.UPDATE_ONCE if watching and Engine.get_frames_drawn() % 3 == 0 else SubViewport.UPDATE_DISABLED
	if watching:
		var d := sim.droids[int(stations[0].get("chosen"))]
		_eye_cam.position = Vector3(d.at.x, 1.15, d.at.y) - Vector3(sin(d.facing), 0, cos(d.facing)) * 0.3; _eye_cam.rotation = Vector3(-0.12, d.facing, 0)
	for k in stations.size(): stations[k].watched = plugged() and k == station
	sounds.level("hum", 0.16 + 0.24 * _power); sounds.level("engine", 0.35 * clampf(sim.field.speed() / 30.0, 0.0, 1.0)); _hull(dt); sounds.level("static", 0.05 * (1.0 - _seen) + 0.2 * minf(_glitch, 1.0))
	hud.quiet = mode == Mode.MENU; hud.reticle = mode == Mode.WALK; hud.aside = plugged() and lean > 0.5; hud.tabs.assign(STATION_NAMES if mode == Mode.SEAT or linked else []); hud.tab = station; hud.link = ship.screens[station].viewport.get_texture() if linked else null; hud.directive = sim.directive()
	hud.unit = me().name + ("" if mode != Mode.SEAT else "  at the chair" if station < 0 else "  " + STATION_NAMES[station].to_lower())
	hud.help = "Tab or Esc: close the link   Q E or 1-5: change station" if linked else ("WASD move   E use%s   Esc menu" % ("   Tab link" if sim.flags.has("seated") else "")) if mode == Mode.WALK else ("A D, 1-5 or click: choose a station   F stand   Esc menu" if station < 0 else "A D or 1-5: next station   Wheel or Space: lean back   Esc sit back   F stand")
	if hud.card != "":
		_card_time -= dt
		if _card_time <= 0.0: hud.card = ""


func _camera(dt: float) -> void:
	var to: Transform3D; var fov := 78.0
	if mode == Mode.SEAT or (mode == Mode.MENU and before_menu == Mode.SEAT):
		# The chair swivels and the droid leans, as two separate easy movements. Changing
		# station while leaning in draws the head back a little, turns, and leans in again.
		var mouse := _mouse / get_viewport().get_visible_rect().size - Vector2(0.5, 0.5)
		var aim := deg_to_rad(-Bridge.STATION_ANGLES[station]) if station >= 0 else 0.0
		var ease := minf(1.0, dt * 9.0) if not sandbox else 1.0
		_swing = lerp_angle(_swing, aim, ease)
		var facing := clampf(1.0 - absf(angle_difference(_swing, aim)) * 2.2, 0.0, 1.0)
		_near = lerpf(_near, lean * facing if station >= 0 else 0.0, ease)
		var glance := Vector2(-mouse.x * 0.30, -mouse.y * 0.14) if station < 0 and not sandbox else Vector2.ZERO
		var turned := Basis.from_euler(Vector3(-0.17 + glance.y + seat_look.y, _swing + glance.x + seat_look.x, 0))
		to = Transform3D(turned, Bridge.EYE)
		# The nearest screen's own axis is where a lean goes, so the path is always straight in.
		var reach := Kit.at(Bridge.SEAT.x, 0.0, Bridge.SEAT.z) * Transform3D(Basis(Vector3.UP, _swing), Vector3.ZERO)
		var face := reach.affine_inverse() * Transform3D.IDENTITY
		if station >= 0: face = Transform3D(Basis(Vector3.UP, _swing - aim), Vector3.ZERO) * (Kit.at(Bridge.SEAT.x, 0.0, Bridge.SEAT.z, rad_to_deg(aim)).affine_inverse() * ship.screens[station].global_transform)
		if station >= 0:
			var s := Transform3D(Basis(Vector3.UP, aim), Bridge.SEAT * Vector3(1, 0, 1)) * face
			to = to.interpolate_with(Transform3D(s.basis, s.origin + s.basis.z * 0.47), smoothstep(0.0, 1.0, _near))
		fov = lerpf(78.0, 55.0, _near)
		to.origin += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * (_shake * _shake * 0.012 + (0.0006 if sim.field.beam.on else 0.0)); camera.transform = to; camera.fov = fov
	else:
		var sway := sin(_step * TAU / 0.95) * 0.006 * clampf(body.velocity.length(), 0.0, 2.0)
		camera.position = body.position + Vector3(0, EYE_HEIGHT + sway, 0); camera.rotation = Vector3(pitch, yaw, 0); camera.fov = 78.0


## Set the droid's eyes from the state of the ship's camera network.
func _see(dt: float) -> void:
	_seen = move_toward(_seen, sim.sight(), dt * 0.25)
	_glitch = maxf(0.0, _glitch - dt * 0.9)
	if randf() < dt * 0.12 * (1.0 - _seen): _glitch = maxf(_glitch, randf_range(0.15, 0.4))
	var plugged := 1.0 if mode == Mode.SEAT and station >= 0 else 0.0
	var harm := lerpf(0.35, 1.0, settings.damage)
	var wear := lerpf(0.95, 0.12, _seen) * harm * lerpf(1.0, 0.55, plugged * lean)
	vision.glitch = minf(_glitch, 1.0) * harm; vision.calm = move_toward(vision.calm, plugged, dt * 2.0)
	var blind := 1.0 - smoothstep(0.0, 0.3, _seen)
	vision.set_state(wear, lerpf(0.42, 0.03, _seen) * lerpf(1.0, 0.25, plugged), blind * 0.88)
