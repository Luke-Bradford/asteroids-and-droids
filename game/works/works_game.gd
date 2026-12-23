class_name WorksGame
extends Node3D
## Plays the Works: puts the player in a droid, and joins the rules to sight and sound.

const SAVE := "user://works.json"
const HELP := "MOVING    W A S D    Shift hurry    Mouse look    Probe: Space up, Ctrl down\nWORKING   E use, cut, fit (hold)    R plug in or connect a cable    G unplug    F switch on or off\nSHIP      Tab the link    1-4 become another droid    B workbench\nNO MOUSE LOOK?   Hold the right button and drag, or use the arrow keys"
const ENDING := "THE WORKS IS AWAKE\nThis is as far as this build goes. The door marked HEAD is still sealed from this side."

var sim: WorksSim
var view := WorksView.new()
var vision := Vision.new()
var hud := WorksHud.new()
var menu := Menu.new()
var sounds := Sounds.new()
var settings := Settings.load_or_new()
var camera := Camera3D.new()
var lamp := SpotLight3D.new()
var body := CharacterBody3D.new()
var panel := WorksPanel.new()
var bodies: Array[WorksDroid] = []
var env: Environment
var playing := false
var linked := false
var yaw := 0.0
var pitch := 0.0
## The socket a cable has been plugged into, waiting for its other end.
var plugged := ""
var sandbox := OS.has_environment("AAD_SANDBOX")
var _screen := SubViewport.new()
var _shape := CapsuleShape3D.new()
var _collider := CollisionShape3D.new()
var _started := false
var _seen := 0.0
var _glitch := 0.0
var _clock := 0.0
var _stride := 0.0
var _saved := 0.0
var _card_time := 0.0
var _mouse := Vector2.ZERO
var _drag_look := false
var _jumps: Array[float] = []
var _look := {}
var _pending := false
var _tune := AutoTune.new()


func _ready() -> void:
	get_tree().auto_accept_quit = false
	var we := WorldEnvironment.new(); env = Look.environment(Vector3(0.3, 1, 0.2)); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_energy = 0.05; env.volumetric_fog_length = 60.0; env.tonemap_exposure = 1.45; we.environment = env; add_child(we)
	add_child(view); view.build()
	_collider.shape = _shape; body.add_child(_collider); add_child(body)
	camera.fov = 80; camera.near = 0.04; camera.far = 300; camera.rotation_order = EULER_ORDER_YXZ; camera.cull_mask = 0xFFFFF & ~2; add_child(camera); camera.make_current()
	lamp.light_color = Color(1, 0.9, 0.74); lamp.spot_range = 17; lamp.spot_angle = 38; lamp.spot_angle_attenuation = 0.8; lamp.light_energy = 5.0; lamp.position = Vector3(0.12, 0.1, 0); lamp.shadow_enabled = true; camera.add_child(lamp)
	add_child(vision); vision.attach(camera); add_child(sounds); add_child(hud)
	_screen.size = Vector2i(1008, 656); _screen.disable_3d = true; _screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(_screen); panel.set_anchors_preset(Control.PRESET_FULL_RECT); _screen.add_child(panel); panel.become = become; panel.clicked = func() -> void: sounds.play("click", 0.6)
	menu.settings = settings; menu.controls = HELP; menu.subtitle = "The Works"; menu.other = {"label": "Play the earlier bridge demo", "scene": "res://main.tscn"}; add_child(menu)
	menu.resumed.connect(_resume); menu.restarted.connect(func() -> void: _begin(WorksSim.new()); _started = false; save(); menu.open(false)); menu.changed.connect(_apply)
	var old: WorksSim = null
	if not sandbox and FileAccess.file_exists(SAVE): old = WorksSim.from_save(FileAccess.get_file_as_string(SAVE))
	_started = old != null; _begin(old if old != null else WorksSim.new()); _apply(); menu.open(false)
	if sandbox and OS.has_environment("AAD_STILL"): _still(OS.get_environment("AAD_STILL"))


func _begin(new_sim: WorksSim) -> void:
	sim = new_sim; hud.works = sim; panel.works = sim; hud.lines.clear(); hud.speech = ""; hud.card = ""; plugged = ""; linked = false
	for b in bodies: b.queue_free()
	bodies.clear()
	for d in sim.droids: var b := WorksDroid.new(); b.setup(d.kind); add_child(b); bodies.append(b)
	sim.said.connect(func(t: String, k: String) -> void: hud.tell(t, k); sounds.play({"good": "good", "warn": "warn", "alert": "ping"}.get(k, "click"), 0.4))
	sim.happened.connect(_on_event)
	_place()


func _on_event(what: String, at: Vector3) -> void:
	var near := clampf(6.0 / maxf(at.distance_to(camera.position), 1.0), 0.0, 1.0)
	match what:
		"cut", "forced": sounds.play("crack", 0.5 * near)
		"plug", "fitted", "made": sounds.play("collect", 0.5 * near)
		"switch": sounds.play("click", 0.7, 0.7)
		"door", "woke": sounds.play("door", 0.9 * near, 0.6)
		"trip": sounds.play("reactor", 0.7, 0.5); _glitch = 0.5
		"crushing": sounds.play("reactor", 1.0); _glitch = 0.6


func _still(path: String) -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); _resume(); sim.droids[0].at = Vector3(-2, 0, 40); sim.droids[0].yaw = PI; sim.things.street_box.fitted = true; sim.things.cart.fuel = 90.0; sim.things.cart.on = true; sim.cables.append({"a": "cart", "b": "street_box", "long": 3.0, "path": [] as Array[String]}); sim._dirty = true; _place()
	await get_tree().create_timer(9.0).timeout
	await RenderingServer.frame_post_draw
	print("STILL ", error_string(get_viewport().get_texture().get_image().save_png(path)), " | ", RenderingServer.get_video_adapter_name(), " | frame ms ", snappedf(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), 0.1)); get_tree().quit()


func _apply() -> void:
	if sandbox: settings.fullscreen = false; settings.quality = int(OS.get_environment("AAD_QUALITY")) if OS.has_environment("AAD_QUALITY") else 2
	settings.apply(get_viewport(), env, lamp)


func save() -> void:
	if sandbox: return
	var f := FileAccess.open(SAVE + ".new", FileAccess.WRITE)
	if f != null: f.store_string(sim.to_save()); f.close()
	if f == null or DirAccess.rename_absolute(SAVE + ".new", SAVE) != OK: hud.tell("Could not save the game.", "warn")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: save(); get_tree().quit()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT and playing and not linked and not sandbox: open_menu()


func open_menu() -> void: playing = false; linked = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; save(); menu.open(true)
func _resume() -> void: menu.close(); playing = true; _started = true; _capture()
func _capture() -> void: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if _drag_look else Input.MOUSE_MODE_CAPTURED


# --- bodies ------------------------------------------------------------------

func me() -> Dictionary: return sim.droids[sim.player]


func _place() -> void:
	var d := me(); var k := sim.kind_of(sim.player); yaw = d.yaw; pitch = 0.0; body.velocity = Vector3.ZERO
	_shape.radius = k.radius; _shape.height = maxf(k.radius * 2.0, {"repair": 1.0, "hauler": 1.7, "welder": 0.9, "canary": 0.4}[d.kind]); _collider.position.y = _shape.height / 2 + 0.04 if d.kind != "canary" else 0.0
	body.position = d.at + (Vector3(0, 1.3, 0) if d.kind == "canary" and d.at.y < 0.5 else Vector3.ZERO)


func become(id: int) -> void:
	if not sim.become(id): return
	_glitch = 1.1; sounds.play("static", 0.5); close_panel(); _place(); hud.tell("You are %s, the %s." % [me().name, (sim.kind_of(id).name as String).to_lower()], "")


func open_panel(page: int) -> void:
	linked = true; panel.page = page; panel.watched = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; body.velocity = Vector3.ZERO; _mouse = get_viewport().get_visible_rect().size / 2; sounds.play("click", 0.5, 0.8)


func close_panel() -> void:
	if linked: linked = false; panel.watched = false; panel.leave(); _capture()


func _tabs() -> Array[String]: return WorksPanel.PAGES.slice(0, 4 if sim.near(sim.player, "crusher") else 3)


# --- input -------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if event is InputEventMouse and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: _mouse = event.position


func _unhandled_input(event: InputEvent) -> void:
	if not playing:
		if event.is_action_pressed("ui_cancel") and _started: _resume()
		return
	var pressed: bool = (event is InputEventKey or event is InputEventMouseButton) and event.is_pressed() and not event.is_echo()
	if hud.speech != "":
		if pressed: _close_speech()
		return
	if event is InputEventMouseMotion:
		if linked: panel.pointer = _on_panel()
		elif not _drag_look or (event.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0:
			if _drag_look or not _is_jump(event.relative): _turn(-event.relative * 0.0022 * settings.sensitivity * (1.8 if _drag_look else 1.0))
	elif event is InputEventMouseButton and linked and event.button_index == MOUSE_BUTTON_LEFT:
		if not event.pressed: panel.release()
		elif hud.tab_at(event.position) >= 0: open_panel(hud.tab_at(event.position))
		elif hud.panel().has_point(event.position): panel.press(_on_panel())
	elif event is InputEventKey and pressed: _key(event.physical_keycode)


func _key(code: Key) -> void:
	if linked:
		if code in [KEY_ESCAPE, KEY_TAB, KEY_B]: close_panel()
		elif panel.page == WorksPanel.CRUSHER and code in [KEY_W, KEY_UP]: sim.pull(1)
		elif panel.page == WorksPanel.CRUSHER and code in [KEY_S, KEY_DOWN]: sim.pull(-1)
		elif code in [KEY_Q, KEY_E]: open_panel(posmod(panel.page + (1 if code == KEY_E else -1), _tabs().size()))
		return
	match code:
		KEY_ESCAPE:
			if plugged != "": plugged = ""
			else: open_menu()
		KEY_TAB: open_panel(WorksPanel.POWER)
		KEY_B: open_panel(WorksPanel.MAKE)
		KEY_1, KEY_2, KEY_3, KEY_4:
			var id := code - KEY_1
			if id != sim.player and not sim.droids[id].awake: hud.tell("%s is dormant." % sim.droids[id].name, "warn")
			else: become(id)
		KEY_E: _tap()
		KEY_R: _plug()
		KEY_G:
			if _look.has("thing") and sim.unplug(sim.player, _look.thing): hud.tell("Unplugged. The cable is yours again.", "")
		KEY_F:
			if _look.has("thing"): sim.toggle(_look.thing)


func _close_speech() -> void:
	if not hud.spoken(): hud._shown = 99999.0; return
	if hud.speech == WorksNotes.JAWS: sim.flags["ending"] = true; hud.card = ENDING; _card_time = 11.0; save()
	hud.speech = ""


func _on_panel() -> Vector2: var r := hud.panel(); return (_mouse - r.position) / r.size * Vector2(1008, 656)


func _is_jump(moved: Vector2) -> bool:
	var s := get_viewport().get_visible_rect().size
	if absf(moved.x) < maxf(150.0, s.x * 0.25) and absf(moved.y) < maxf(150.0, s.y * 0.25): return false
	_jumps.append(_clock); _jumps = _jumps.filter(func(t: float) -> bool: return _clock - t < 0.5)
	if _jumps.size() >= 3: _drag_look = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; hud.tell("Mouse capture is not working here. Hold the right button and drag to look.", "warn")
	return true


func _turn(by: Vector2) -> void: yaw = wrapf(yaw + by.x, -PI, PI); pitch = clampf(pitch + by.y, -1.4, 1.4)


# --- what is in reach ----------------------------------------------------------

## The thing the droid is looking at: {thing} or {scrap} or {note} or {jaws}.
func _in_view() -> Dictionary:
	var best := {}; var score := INF; var from: Vector3 = me().at; var ahead := Vector3(-sin(yaw), 0, -cos(yaw)); var found: Array = []
	for id: String in WorksMap.THINGS:
		var s := sim.spec(id)
		if s.has("at") and sim.near(sim.player, id) and not ((s.kind in ["force", "fix"]) and sim.things[id].done) and not (s.kind == "door" and sim.things[id].open and plugged == "" and not sim.cables.any(func(c: Dictionary) -> bool: return c.a == id or c.b == id) and id == "hatch"): found.append([s.at, {"thing": id}])
	var k := sim.scrap_near(sim.player)
	if k >= 0: found.append([sim.scrap[k].at, {"scrap": k}])
	var n := WorksNotes.near(from)
	if n >= 0: found.append([WorksNotes.NOTES[n].at, {"note": n}])
	if sim.flags.has("crushing") and not sim.flags.has("ending") and from.z > 154 and from.z < 159 and absf(from.x) < 13 and absf(from.x) > 2.4: found.append([from + Vector3(0, 0, 1), {"jaws": true}])
	for f: Array in found:
		var to: Vector3 = f[0] - from; to.y = 0.0
		var off := 0.0 if to.length() < 0.5 else ahead.angle_to(to.normalized())
		if off > 1.25: continue
		var value := off * 1.6 + to.length() * 0.4
		if value < score: score = value; best = f[1]
	return best


func _describe() -> void:
	hud.focus_name = ""; hud.focus_lines = []; hud.actions = [] as Array[String]; var amber := Color(0.95, 0.66, 0.32); var bad := Color(1, 0.36, 0.2); var good := Color(0.55, 0.95, 0.55); var kind: String = me().kind
	if _look.has("scrap"):
		var s := sim.scrap[_look.scrap]; hud.focus_name = "Wreckage"; hud.focus_lines = [[", ".join((s.gives as Dictionary).keys().map(func(r: String) -> String: return "%d %s" % [s.gives[r], (WorksSim.RAW_NAMES[r] as String).to_lower()])), amber]]
		hud.actions.append("Hold E  cut it up" if kind in ["repair", "hauler"] else "Needs a repair unit or a hauler")
	elif _look.has("note"): hud.focus_name = (WorksNotes.NOTES[_look.note].name as String).capitalize(); hud.actions.append("E  read")
	elif _look.has("jaws"): hud.focus_name = "The jaws"; hud.actions.append("E  look closer")
	elif _look.has("thing"):
		var id: String = _look.thing; var s := sim.spec(id); var t: Dictionary = sim.things[id]; hud.focus_name = s.name
		if not t.fitted:
			for p: String in s.parts: hud.focus_lines.append(["%s  %d of %d" % [WorksSim.PARTS[p].name, mini(sim.parts[p], s.parts[p]), s.parts[p]], good if sim.parts[p] >= s.parts[p] else bad])
			var who: String = s.get("who", "repair"); hud.actions.append("Needs a %s" % (WorksMap.KINDS[who].name as String).to_lower() if kind != who else ("E  fit the parts" if sim.missing(id).is_empty() else "Make the parts at a bench"))
		elif s.kind in ["source", "generator"]:
			hud.focus_lines.append(["Gives %d kW" % int(s.kw), amber]); hud.focus_lines.append(["Line carries %.0f of %.0f kW" % [sim.net_of(id).demand, sim.net_of(id).supply], amber])
			if s.kind == "generator": hud.focus_lines.append(["Fuel %d L" % int(t.fuel), good if t.fuel > 10 else bad]); if sim.can > 0.0 and t.fuel < WorksSim.TANK_SIZE - 1.0: hud.actions.append("Hold E  pour in fuel (%d L)" % int(sim.can))
			if id != "rtg": hud.actions.append("F  %s" % ("stop" if t.on else "start"))
		elif s.kind == "tank": hud.focus_lines.append(["%d L left" % int(t.fuel), amber]); hud.actions.append("Hold E  drain into your can (%d of %d L)" % [int(sim.can), int(WorksSim.CAN)])
		elif s.kind == "force":
			var who: String = s.get("who", "repair"); hud.actions.append("Hold E  %s" % {"grille": "kick it out", "debris": "push through", "jam": "cut it free"}[id] if kind == who else "Needs a %s" % (WorksMap.KINDS[who].name as String).to_lower())
		elif s.kind == "bench": hud.focus_lines.append(["Running" if sim.working(id) else "No power", good if sim.working(id) else bad]); hud.actions.append("E  work at it")
		elif s.kind == "crusher": hud.actions.append("E  take the controls")
		elif s.kind == "door": hud.focus_lines.append(["Open" if t.open else ("Has power" if sim.net_of(id).supply > 0.0 else "No power"), good if t.open or sim.net_of(id).supply > 0.0 else bad]); if not t.open: hud.actions.append("E  open")
		else:
			hud.focus_lines.append(["Has power" if sim.net_of(id).supply > 0.0 and sim.live(id) else ("Line overloaded" if sim.net_of(id).supply > 0.0 else "No power"), good if sim.live(id) else bad]); if s.has("kw"): hud.focus_lines.append(["Draws %d kW" % int(s.kw), amber])
			if id == "pump" and not sim.things.leak.done: hud.focus_lines.append(["The coolant main is split, high on the far wall", bad])
			if s.kind == "load": hud.actions.append("F  switch %s" % ("off" if t.on else "on"))
		if sim.has_socket(id):
			hud.actions.append("R  plug in a cable" if plugged == "" else ("R  connect here (%d m)" % ceili(sim.plug_length(plugged, id, sim.player)) if plugged != id and sim.plug_length(plugged, id, sim.player) < INF else "R  let go"))
			if sim.cables.any(func(c: Dictionary) -> bool: return c.a == id or c.b == id): hud.actions.append("G  unplug")
	if kind == "welder" and (me().at as Vector3).distance_to(WorksMap.NODES.pumps_b) < 3.8: hud.focus_name = "Coolant main"; hud.focus_lines = [["Split, 4 metres up", bad]] if not sim.things.leak.done else []; hud.actions = ["E  climb"] as Array[String]
	elif kind == "welder" and me().at.y > 2.0: hud.actions.append("F  climb down")
	hud.held_line = "" if plugged == "" else "Cable from %s   %d m in hand   Esc drops it" % [(sim.spec(plugged).name as String).to_lower(), int(sim.cable)]


func _tap() -> void:
	var kind: String = me().kind
	if kind == "welder" and (me().at as Vector3).distance_to(WorksMap.NODES.pumps_b) < 3.8: _climb(true); return
	if _look.has("note"): hud.speak(WorksNotes.NOTES[_look.note].text); sounds.play("static", 0.2); return
	if _look.has("jaws"): hud.speak(WorksNotes.JAWS); sounds.play("static", 0.5); _glitch = 0.8; return
	if not _look.has("thing"): return
	var id: String = _look.thing; var s := sim.spec(id)
	if not sim.things[id].fitted: sim.fit(sim.player, id)
	elif s.kind == "door": sim.open_door(sim.player, id)
	elif s.kind == "bench": open_panel(WorksPanel.MAKE)
	elif s.kind == "crusher": sim.flags["saw_crusher"] = true; open_panel(WorksPanel.CRUSHER)


func _climb(up: bool) -> void:
	sounds.play("door", 0.4, 1.5); me().at = WorksMap.NODES.leak if up else WorksMap.NODES.pumps_b; body.position = me().at; yaw = -PI / 2; pitch = 0.0


func _plug() -> void:
	if not _look.has("thing") or not sim.has_socket(_look.thing): return
	var id: String = _look.thing
	if plugged == "": plugged = id; sounds.play("collect", 0.4)
	elif plugged == id or sim.connect_cable(sim.player, plugged, id): plugged = ""


func _hold(dt: float) -> void:
	hud.progress = -1.0
	if not Input.is_physical_key_pressed(KEY_E): _pending = false; return
	if _look.has("scrap"): sim.cut(sim.player, _look.scrap, dt); hud.progress = me().work; _pending = true
	elif _look.has("thing"):
		var id: String = _look.thing; var s := sim.spec(id); _pending = false
		match s.kind:
			"tank": if sim.drain(sim.player, id, dt): hud.progress = sim.can / WorksSim.CAN
			"generator": if sim.things[id].fitted and sim.refuel(sim.player, id, dt): hud.progress = sim.things[id].fuel / WorksSim.TANK_SIZE
			"force": if me().kind == s.get("who", "repair"): sim.force(sim.player, id, dt); hud.progress = sim.things[id].work; _pending = not sim.things[id].done


# --- each frame --------------------------------------------------------------

func _process(delta: float) -> void:
	var dt := minf(delta, 0.1); _clock += dt
	if playing and hud.speech == "":
		if not linked: _move(dt)
		_look = _in_view() if not linked else {}
		_hold(dt); sim.recharge(sim.player, dt)
		var left := dt
		while left > 0.0: sim.step(minf(left, 0.034)); left -= 0.034
		_saved += dt
		if _saved > 20.0: _saved = 0.0; save()
		if not sandbox: _tune.watch(delta, get_viewport(), settings, func() -> void: _apply(); hud.tell("Graphics set to %s for this machine. Change it in the menu." % Settings.QUALITY[settings.quality].to_lower(), ""))
	_describe(); view.follow(sim, dt)
	for k in bodies.size():
		var d := sim.droids[k]; bodies[k].follow(d, (d.work > 0.0 and d.goal >= 0) or (k == sim.player and _pending), dt); var layer := 2 if k == sim.player else 1
		if bodies[k].get_meta("layer", 0) != layer:
			bodies[k].set_meta("layer", layer)
			for v: Node in bodies[k].find_children("*", "VisualInstance3D", true, false):
				if not v is Light3D: (v as VisualInstance3D).layers = layer
			bodies[k]._lamp.light_cull_mask = 0xFFFFF if layer == 1 else 0
	_see(dt)
	hud.quiet = not playing; hud.reticle = not linked; hud.aside = linked; hud.directive = sim.directive(); hud.unit = "%s  %s" % [me().name, (sim.kind_of(sim.player).name as String).to_lower()]
	hud.link = _screen.get_texture() if linked else null; hud.tabs = _tabs() if linked else ([] as Array[String]); hud.tab = panel.page
	hud.help = "Tab, B or Esc: close   Q E: next page" if linked else "Tab the link   B bench   1-4 bodies   Esc menu"
	if linked and panel.page == WorksPanel.CRUSHER: hud.help = "W S: lever   Esc: step back"
	if hud.card != "":
		_card_time -= dt
		if _card_time <= 0.0: hud.card = ""
	var lit := sim.lit(WorksMap.section_at(me().at))
	sounds.level("hum", 0.34 if lit else 0.1); sounds.level("engine", 0.7 * sim.spin); sounds.level("laser", 0.25 if _pending else 0.0); sounds.level("static", 0.05 * (1.0 - _seen) + 0.2 * minf(_glitch, 1.0))


func _move(dt: float) -> void:
	var d := me(); var k := sim.kind_of(sim.player); var keys := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up"))
	if keys != Vector2.ZERO: _turn(Vector2(-keys.x, keys.y) * 1.8 * dt)
	var down := func(code: Key) -> float: return float(Input.is_physical_key_pressed(code))
	var go := Vector2(down.call(KEY_D) - down.call(KEY_A), down.call(KEY_S) - down.call(KEY_W)).limit_length(1.0)
	if d.kind == "welder" and d.at.y > 2.0:
		body.velocity = Vector3.ZERO
		if Input.is_physical_key_pressed(KEY_F) or go.y > 0.5: _climb(false)
	else:
		# On the lane's rail a small body fairly flies along.
		var rail := 2.3 if WorksMap.room_at(d.at) == "lane" and go != Vector2.ZERO else 1.0
		var want: Vector3 = Basis(Vector3.UP, yaw) * Vector3(go.x, 0, go.y) * k.speed * rail * (1.65 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0)
		if d.kind == "canary": want = Basis.from_euler(Vector3(pitch, yaw, 0)) * Vector3(go.x, 0, go.y) * k.speed * (1.8 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0) + Vector3(0, down.call(KEY_SPACE) - down.call(KEY_CTRL), 0) * 3.5
		body.velocity = body.velocity.lerp(want, minf(1.0, dt * (9.0 if d.kind != "canary" else 3.0)))
		if d.kind != "canary": body.velocity.y = 0.0
		body.move_and_slide()
		if d.kind != "canary": body.position.y = 0.0
		else: body.position = body.position.clamp(Vector3(-29, -34, 0.5), Vector3(35, 33, 264))
	_stride += body.velocity.length() * dt
	if _stride > {"repair": 0.7, "hauler": 2.0, "welder": 0.5, "canary": 9999.0}[d.kind]: _stride = 0.0; sounds.play("step", 0.22, 1.4 if d.kind != "hauler" else 0.6)
	d.at = body.position; d.yaw = yaw


func _see(dt: float) -> void:
	var d := me(); var k := sim.kind_of(sim.player); var sway := sin(_stride * 9.0) * 0.008 * minf(body.velocity.length(), 2.0) if d.kind != "canary" else sin(_clock * 2.0) * 0.04
	camera.position = body.position + Vector3(0, k.eye + sway, 0); camera.rotation = Vector3(pitch, yaw, sin(_clock * 0.9) * 0.01 if d.kind == "canary" else 0.0)
	var section := WorksMap.section_at(d.at); var want := (0.94 if sim.joined().has(section) else 0.72) if sim.lit(section) else 0.0
	_seen = move_toward(_seen, want, dt * 0.45); _glitch = maxf(0.0, _glitch - dt * 0.9)
	if randf() < dt * 0.1 * (1.0 - _seen): _glitch = maxf(_glitch, randf_range(0.1, 0.35))
	var harm := lerpf(0.35, 1.0, settings.damage); var poor: float = {"repair": 0.0, "hauler": 0.22, "welder": 0.1, "canary": 0.3}[d.kind]
	vision.glitch = minf(_glitch, 1.0) * harm; vision.lamp_reach = 9.0
	vision.set_state((lerpf(0.72, 0.14, _seen) + poor) * harm, lerpf(0.34, 0.03, _seen), (1.0 - smoothstep(0.0, 0.5, _seen)) * 0.9); lamp.light_energy = lerpf(5.0, 1.2, _seen)
