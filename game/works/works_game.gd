class_name WorksGame
extends Node3D
## Plays the Works: puts the player in a droid, and joins the rules to sight and sound.

const SAVE := "user://works.json"
const HELP := "MOVING    W A S D    Shift hurry    Mouse look    Probe: Space up, Ctrl down\nWORKING   E use, undo, take, fit    Hold E and step back to tear a clip\n          R plug in or connect a cable    G unplug    F switch on or off\nSHIP      Tab the link    1-4 become another droid    B workbench\nNO MOUSE LOOK?   Hold the right button and drag, or use the arrow keys"
const ENDING := "THE WORKS IS AWAKE\nThis is as far as this build goes. The door marked HEAD is still sealed from this side."

var sim: WorksSim
var view := WorksView.new()
var air := WorksAir.new()
var arms := WorksArms.new()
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
var _trace := PackedVector3Array()
var _slack: MeshInstance3D
var _slack_wait := 0.0
var _last_look := Vector2.ZERO
var _fitting := ""
## The fixing being worked at: chosen when E goes down, kept until it gives or E comes up.
var _grip := {}
var _tug := 0.0
var _tug_at := {}
var _mark := MeshInstance3D.new()
var _dropped: Array[RigidBody3D] = []
var _fit_time := 0.0
var _shoved := 0.0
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
	add_child(view); view.build(); add_child(air); air.setup()
	_collider.shape = _shape; body.add_child(_collider); body.collision_mask = 1 | WorksView.LOOSE | WorksView.BODIES; add_child(body)
	camera.fov = 80; camera.near = 0.04; camera.far = 300; camera.rotation_order = EULER_ORDER_YXZ; camera.cull_mask = 0xFFFFF & ~2; add_child(camera); camera.make_current()
	lamp.light_color = Color(1, 0.9, 0.74); lamp.spot_range = 17; lamp.spot_angle = 38; lamp.spot_angle_attenuation = 0.8; lamp.light_energy = 5.0; lamp.position = Vector3(0.12, 0.1, 0); lamp.shadow_enabled = true; lamp.light_volumetric_fog_energy = 0.5; lamp.light_cull_mask = 0xFFFFF & ~WorksArms.OWN; camera.add_child(lamp); camera.add_child(arms); view.hand = func() -> Transform3D: return camera.global_transform
	var ring := TorusMesh.new(); ring.inner_radius = 0.036; ring.outer_radius = 0.043; ring.rings = 24; ring.ring_segments = 6; _mark.mesh = ring; _mark.material_override = Kit.glow(Color(1, 0.62, 0.2), 3.0); _mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _mark.visible = false; add_child(_mark)
	add_child(vision); vision.attach(camera); add_child(sounds); add_child(hud)
	_screen.size = Vector2i(1008, 656); _screen.disable_3d = true; _screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(_screen); panel.set_anchors_preset(Control.PRESET_FULL_RECT); _screen.add_child(panel); panel.become = become; panel.clicked = func() -> void: sounds.play("click", 0.6)
	menu.settings = settings; menu.controls = HELP; menu.subtitle = "The Works"; menu.other = {"label": "Go to the bridge: space and mining", "scene": "res://main.tscn"}; add_child(menu)
	if sandbox and OS.has_environment("AAD_BRIDGE"): get_tree().change_scene_to_file.call_deferred("res://main.tscn"); return
	menu.resumed.connect(_resume); menu.restarted.connect(func() -> void: _begin(WorksSim.new()); _started = false; save(); menu.open(false)); menu.changed.connect(_apply)
	var old: WorksSim = null
	if not sandbox and FileAccess.file_exists(SAVE): old = WorksSim.from_save(FileAccess.get_file_as_string(SAVE))
	_started = old != null; _begin(old if old != null else WorksSim.new()); _apply(); menu.open(false)
	if sandbox and OS.has_environment("AAD_STILL"): _still(OS.get_environment("AAD_STILL"))


func _begin(new_sim: WorksSim) -> void:
	sim = new_sim; hud.works = sim; panel.works = sim; hud.lines.clear(); hud.speech = ""; hud.card = ""; plugged = ""; linked = false
	for b in bodies: b.queue_free()
	bodies.clear()
	for d in sim.droids: var b := WorksDroid.new(); b.setup(d.kind); add_child(b); bodies.append(b); b.make_solid(sim.kind_of(d.id).radius)
	sim.said.connect(func(t: String, k: String) -> void: hud.tell(t, k); sounds.play({"good": "good", "warn": "warn", "alert": "ping"}.get(k, "click"), 0.4))
	sim.happened.connect(_on_event)
	_place()


func _on_event(what: String, at: Vector3) -> void:
	match what:
		"cut": air.at("clank%d" % randi_range(1, 3), at, 0.7, 1.2); air.at("crack", at, 0.5); air.tremor = 0.2
		"forced": air.at("crack", at, 1.0, 0.7, 16.0); air.at("clank1", at, 0.9, 0.6, 16.0); air.tremor = 0.6
		"plug": air.at("grab", at, 0.9); air.at("breaker", at, 0.35, 1.4)
		"fitted": air.at("grab", at, 1.0, 0.8); air.at("clank3", at, 0.35, 1.5); arms.busy = 0.0
		"made": air.at("clank2", at, 0.5, 1.4)
		"switch": air.at("breaker", at, 1.0, 1.0, 14.0); air.tremor = maxf(air.tremor, 0.12)
		"door": air.at("breaker", at, 1.0, 0.5, 30.0); air.tremor = 0.5
		"woke": air.at("servo", at, 1.0, 0.6); air.at("reactor", at, 0.4, 1.4)
		"trip": air.at("breaker", at, 1.0, 0.6, 60.0); air.at("reactor", at, 0.6, 0.5, 40.0); _glitch = 0.5; air.tremor = 0.8
		"crushing": air.at("reactor", at, 1.0, 1.0, 80.0); _glitch = 0.6; air.tremor = 1.4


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
	arms.setup(me().kind); var d := me(); var k := sim.kind_of(sim.player); yaw = d.yaw; pitch = 0.0; body.velocity = Vector3.ZERO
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


func _turn(by: Vector2) -> void: _tug += by.length(); by *= 0.35 if not _tug_at.is_empty() else 1.0; yaw = wrapf(yaw + by.x, -PI, PI); pitch = clampf(pitch + by.y, -1.4, 1.4)


# --- what is in reach ----------------------------------------------------------

## The thing the droid is looking at: {thing} or {scrap} or {note} or {jaws}.
func _in_view() -> Dictionary:
	var best := {}; var score := INF; var from: Vector3 = me().at; var ahead := Vector3(-sin(yaw), 0, -cos(yaw)); var found: Array = []
	for id: String in WorksMap.THINGS:
		var s := sim.spec(id)
		if s.has("at") and sim.near(sim.player, id) and s.kind != "force" and not (s.kind == "fix" and sim.things[id].done) and not (s.kind == "door" and sim.things[id].open and plugged == "" and not sim.cables.any(func(c: Dictionary) -> bool: return c.a == id or c.b == id) and id == "hatch"): found.append([s.at, {"thing": id}])
	# Taking things apart is aimed: at this bolt, that end of the weld.
	var piece := view.aim(sim, camera.position, -camera.basis.z) if me().kind != "canary" and _tug_at.is_empty() else _tug_at
	if not piece.is_empty(): return piece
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
		var piece: Dictionary = WorksPieces.of(sim.scrap[_look.scrap].model)[_look.piece]; var item: Dictionary = WorksPieces.ITEMS[piece.item]; hud.focus_name = WorksMap.THINGS.grille.name if sim.scrap[_look.scrap].get("thing", "") == "grille" else item.name; var left := sim.holding(_look.scrap, _look.piece)
		if item.has("as"): hud.focus_lines.append(["Still sound: use it as a %s" % (WorksSim.PARTS[item["as"]].name as String).to_lower() if WorksPieces.sound(_look.scrap, _look.piece, piece.item) else "Past use. Good for the bench", good if WorksPieces.sound(_look.scrap, _look.piece, piece.item) else amber])
		if not kind in ["repair", "hauler"]: hud.actions.append("Needs a repair unit or a hauler")
		elif left > 0:
			var fixing: Dictionary = WorksPieces.FIXINGS[piece.holds[_look.hold].kind]; hud.focus_lines.append([{"bolt": "%d bolts in it" % left, "weld": "Welded along one edge", "clip": "%d clips on it" % left, "crack": "Wedged. %d cracks to work" % left}[piece.holds[_look.hold].kind] if left > 1 or piece.holds[_look.hold].kind == "weld" else "One %s left" % fixing.name, amber]); hud.actions.append(fixing.act)
		else: var why := sim.stuck(sim.player, _look.scrap, _look.piece); hud.actions.append("E  lift it away" if why == "" else why)
	elif _look.has("note"): hud.focus_name = (WorksNotes.NOTES[_look.note].name as String).capitalize(); hud.actions.append("E  read")
	elif _look.has("jaws"): hud.focus_name = "The jaws"; hud.actions.append("E  look closer")
	elif _look.has("thing"):
		var id: String = _look.thing; var s := sim.spec(id); var t: Dictionary = sim.things[id]; hud.focus_name = s.name
		if not t.fitted:
			for p: String in s.parts: hud.focus_lines.append(["%s  %d of %d" % [WorksSim.PARTS[p].name, mini(sim.parts[p], s.parts[p]), s.parts[p]], good if sim.parts[p] >= s.parts[p] else bad])
			var who: String = s.get("who", "repair"); hud.actions.append("Needs a %s" % (WorksMap.KINDS[who].name as String).to_lower() if kind != who else ("E  seat the %s" % (WorksSim.PARTS[_next_part(id)].name as String).to_lower() if sim.missing(id).is_empty() else "Make the parts at a bench"))
		elif s.kind in ["source", "generator"]:
			hud.focus_lines.append(["Gives %d kW" % int(s.kw), amber]); hud.focus_lines.append(["Line carries %.0f of %.0f kW" % [sim.net_of(id).demand, sim.net_of(id).supply], amber])
			if s.kind == "generator": hud.focus_lines.append(["Fuel %d L" % int(t.fuel), good if t.fuel > 10 else bad]); if sim.can > 0.0 and t.fuel < WorksSim.TANK_SIZE - 1.0: hud.actions.append("Hold E  pour in fuel (%d L)" % int(sim.can))
			if id != "rtg": hud.actions.append("F  %s" % ("stop" if t.on else "start"))
		elif s.kind == "tank": hud.focus_lines.append(["%d L left" % int(t.fuel), amber]); hud.actions.append("Hold E  drain into your can (%d of %d L)" % [int(sim.can), int(WorksSim.CAN)])
		elif s.kind == "bench": hud.focus_lines.append(["Running" if sim.working(id) else "No power", good if sim.working(id) else bad]); hud.actions.append("E  work at it")
		elif s.kind == "crusher": hud.actions.append("E  take the controls")
		elif s.kind == "door":
			hud.focus_lines.append(["Open" if t.open else ("Has power" if sim.net_of(id).supply > 0.0 else "No power"), good if t.open or sim.net_of(id).supply > 0.0 else bad])
			if not t.open: hud.actions.append("E  open")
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
	if _look.has("scrap"):
		if _look.hold >= 0: _grip = _look.duplicate(); return
		var why := sim.stuck(sim.player, _look.scrap, _look.piece)
		if why != "": hud.tell(why + ".", "warn"); view.wrecks[_look.scrap].rattle(0.8); air.at("clank3", _look.where, 0.4, 0.7); return
		view.taker = _look.scrap; arms.busy = 0.6; var got := sim.lift(sim.player, _look.scrap, _look.piece)
		if WorksSim.PARTS.has(got) and WorksPieces.sound(_look.scrap, _look.piece, WorksPieces.of(sim.scrap[_look.scrap].model)[_look.piece].item): hud.tell("%s, still sound." % WorksSim.PARTS[got].name, "good")
		return
	if not _look.has("thing"): return
	var id: String = _look.thing; var s := sim.spec(id)
	if not sim.things[id].fitted:
		# Seating a part takes a moment, and is done with the hands.
		if sim.missing(id).is_empty() and kind == s.get("who", "repair") and _fitting == "": _fitting = id; _fit_time = 0.7; arms.busy = 0.75; air.at("servo", view.faces[id].origin, 0.6, 1.2)
	elif s.kind == "door": sim.open_door(sim.player, id)
	elif s.kind == "bench": open_panel(WorksPanel.MAKE)
	elif s.kind == "crusher": sim.flags["saw_crusher"] = true; open_panel(WorksPanel.CRUSHER)


func _climb(up: bool) -> void:
	sounds.play("door", 0.4, 1.5); me().at = WorksMap.NODES.leak if up else WorksMap.NODES.pumps_b; body.position = me().at; yaw = -PI / 2; pitch = 0.0


func _plug() -> void:
	if not _look.has("thing") or not sim.has_socket(_look.thing): return
	var id: String = _look.thing
	arms.busy = 0.5
	if plugged == "": plugged = id; _trace = PackedVector3Array(); air.at("grab", view.faces[id].origin, 0.8)
	elif plugged == id: plugged = ""
	else:
		view.keep_trace(plugged, id, _trace)
		if sim.connect_cable(sim.player, plugged, id): plugged = ""


func _part_list(id: String) -> Array[String]:
	var out: Array[String] = []
	for p: String in sim.spec(id).get("parts", {}): for n in int(sim.spec(id).parts[p]): out.append(p)
	return out


func _next_part(id: String) -> String: var list := _part_list(id); return list[mini(int(view.seated.get(id, 0)), list.size() - 1)]


## Work with the hands for as long as E is held. Nothing here fills a bar: each act is at one
## place on one thing, and is over when that place gives.
func _hold(dt: float) -> void:
	_pending = false; _tug_at = {}
	if not Input.is_physical_key_pressed(KEY_E): _grip = {}; _tug = 0.0; return
	if not _grip.is_empty(): _undo(dt); return
	if not _look.has("thing"): return
	var id: String = _look.thing; var s := sim.spec(id)
	if s.kind == "tank": sim.drain(sim.player, id, dt)
	elif s.kind == "generator" and sim.things[id].fitted: sim.refuel(sim.player, id, dt)


func _undo(dt: float) -> void:
	var k: int = _grip.scrap; var p: int = _grip.piece; var piece: Dictionary = WorksPieces.of(sim.scrap[k].model)[p]; var kind: String = piece.holds[_grip.hold].kind; var effort := dt
	match kind:
		"weld":
			# The torch goes where you look, and burns only what it is on.
			if not _look.has("scrap") or _look.hold < 0: return
			k = _look.scrap; p = _look.piece; piece = WorksPieces.of(sim.scrap[k].model)[p]
			if piece.holds[_look.hold].kind != "weld": return
			_pending = true
			if (-camera.basis.z).angle_to((_look.where as Vector3) - camera.position) > 0.09: return
			_grip = _look.duplicate()
		"clip":
			# Torn free by pulling: walk back, or haul with the mouse. Steady strain gets there too.
			_tug_at = _grip; var away := (camera.position - (_grip.where as Vector3)).normalized(); effort = dt * 0.10 + maxf(0.0, body.velocity.dot(away)) * dt * 1.3 + _tug * 1.6; _tug = 0.0; view.wrecks[k].rattle(minf(1.0, effort / maxf(dt, 0.001) * 0.5))
		"crack": air.tremor = maxf(air.tremor, 0.22); view.wrecks[k].rattle(0.5)
		"bolt": pass
	_pending = true; arms.busy = maxf(arms.busy, 0.12)
	if not sim.undo(sim.player, k, p, _grip.hold, effort): return
	if kind != "weld": _grip = {}; _tug_at = {}


## What gave way this frame: what it sounds like, and what falls.
func _gave(what: Array) -> void:
	var at: Vector3 = what[1]
	match what[0]:
		"bolt":
			air.at("clank%d" % randi_range(1, 3), at, 0.3, randf_range(2.0, 2.6), 7.0); var m := MeshInstance3D.new(); m.mesh = WorksWreck._fixing("bolt"); var shape := CylinderShape3D.new(); shape.radius = 0.024; shape.height = 0.09
			var b := view.loose(m, shape, at + (camera.position - at).normalized() * 0.08, 0.1, Vector3(randf(), randf(), randf()) * TAU); b.linear_velocity = (camera.position - at).normalized() * 0.8 + Vector3(randf_range(-0.4, 0.4), 0.6, randf_range(-0.4, 0.4)); b.angular_velocity = Vector3(randf_range(-20, 20), randf_range(-20, 20), 0); _dropped.append(b)
			if _dropped.size() > 50: _dropped.pop_front().queue_free()
		"clip": air.at("crack", at, 0.45, 1.7, 8.0); air.at("clank2", at, 0.25, 2.2, 7.0); air.tremor = maxf(air.tremor, 0.25)
		"crack": air.at("crack", at, 0.8, 0.6, 14.0); air.tremor = maxf(air.tremor, 0.45)
		"piece": air.at("clank%d" % randi_range(1, 3), at, 0.55, randf_range(0.8, 1.1), 12.0); air.at("grab", at, 0.6, 0.8)


# --- each frame --------------------------------------------------------------

func _process(delta: float) -> void:
	var dt := minf(delta, 0.1); _clock += dt
	if playing and hud.speech == "":
		if not linked: _move(dt)
		_look = _in_view() if not linked else {}
		if _fitting != "":
			_fit_time -= dt
			if _fit_time <= 0.0:
				# One part at a time; the lid closes on the last.
				view.seated[_fitting] = int(view.seated.get(_fitting, 0)) + 1; air.at("grab", view.faces[_fitting].origin, 0.9, 1.1)
				if int(view.seated[_fitting]) >= _part_list(_fitting).size(): sim.fit(sim.player, _fitting); view.seated.erase(_fitting)
				_fitting = ""
		_hold(dt); sim.recharge(sim.player, dt)
		var left := dt
		while left > 0.0: sim.step(minf(left, 0.034)); left -= 0.034
		_saved += dt
		if _saved > 20.0: _saved = 0.0; save()
		if not sandbox: _tune.watch(delta, get_viewport(), settings, func() -> void: _apply(); hud.tell("Graphics set to %s for this machine. Change it in the menu." % Settings.QUALITY[settings.quality].to_lower(), ""))
	_describe(); air.follow(sim, camera.position, dt); _hands(dt)
	for at in view.follow(sim, dt): air.at("strike", at, 0.8, randf_range(0.8, 1.1), 14.0)
	for what: Array in view.gave: _gave(what)
	_mark.visible = playing and not linked and _look.has("scrap") and hud.speech == ""
	if _mark.visible: var on: Vector3 = _look.where; _mark.transform = Transform3D(Basis(Quaternion(Vector3.UP, (camera.position - on).normalized())).scaled(Vector3.ONE * ((1.0 if _look.hold >= 0 else 2.4) + sin(_clock * 5.0) * 0.08)), on + (camera.position - on).normalized() * 0.03)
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
	sounds.level("hum", 0.0 if lit else 0.0); sounds.level("engine", 0.0); sounds.level("lase", 0.12 if _pending and me().kind != "hauler" else 0.0); sounds.level("static", 0.05 * (1.0 - _seen) + 0.2 * minf(_glitch, 1.0))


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
		body.move_and_slide(); _bump(dt)
		if d.kind != "canary": body.position.y = 0.0
		else: body.position = body.position.clamp(Vector3(-29, -34, 0.5), Vector3(35, 33, 264))
	_stride += body.velocity.length() * dt
	if _stride > {"repair": 0.7, "hauler": 2.0, "welder": 0.5, "canary": 9999.0}[d.kind]: _stride = 0.0; air.at("tread%d" % randi_range(1, 4), body.position, 0.5 if d.kind != "hauler" else 0.9, 1.2 if d.kind != "hauler" else 0.5, 7.0)
	d.at = body.position; d.yaw = yaw


## Knock loose things aside, and have another droid give way if leaned on.
func _bump(dt: float) -> void:
	var leaning := false
	for i in body.get_slide_collision_count():
		var hit := body.get_slide_collision(i); var what := hit.get_collider()
		if what is RigidBody3D:
			var r := what as RigidBody3D; var push := -hit.get_normal() * clampf(body.velocity.length(), 0.6, 4.0) * r.mass * 0.7; r.apply_impulse(push + Vector3(0, 0.12 * r.mass, 0), hit.get_position() - r.global_position)
			if r.get_meta("rung", -9.0) < _clock - 0.35: r.set_meta("rung", _clock); air.at("clank%d" % randi_range(1, 3), r.global_position, 0.22, randf_range(1.7, 2.4), 7.0)
		elif what is AnimatableBody3D: leaning = true
	_shoved = _shoved + dt if leaning else maxf(0.0, _shoved - dt)
	for b in bodies: b.give_way(_shoved > 0.45, body.position, sim.kind_of(sim.player).radius)


## Show the hands at work, and the cable running back to where it is plugged in.
func _hands(dt: float) -> void:
	var target := Vector3.INF; var cutting := false; var holding := ""; var both := false; var turn := Vector2(wrapf(yaw - _last_look.x, -PI, PI), pitch - _last_look.y); _last_look = Vector2(yaw, pitch)
	if playing and hud.speech == "":
		if _look.has("scrap"):
			var fixing: String = "" if _look.hold < 0 else WorksPieces.of(sim.scrap[_look.scrap].model)[_look.piece].holds[_look.hold].kind
			if _pending or _look.hold < 0: target = _look.where; cutting = fixing == "weld"; both = fixing in ["clip", "crack"] or _look.hold < 0
		elif _look.has("thing"):
			var id: String = _look.thing; var s := sim.spec(id); target = view.faces[id].origin
			# Standing round the back of it, work on the side that can be reached.
			if view.faces[id].basis.z.dot(camera.position - target) < 0.1:
				var ray := PhysicsRayQueryParameters3D.create(camera.position, camera.position - camera.basis.z * 2.5, 1); var met := get_world_3d().direct_space_state.intersect_ray(ray)
				target = met.position if met.has("position") else camera.position - camera.basis.z * 1.0
			if not sim.things[id].fitted and s.has("parts") and sim.missing(id).is_empty(): holding = _next_part(id); both = true
			elif s.kind == "tank" or (s.kind == "generator" and sim.can > 0.0): holding = "can"; both = true
	if plugged != "": holding = "plug"
	arms.hold(holding if arms.kind in ["repair", "welder"] else ("plug" if plugged != "" else "")); arms.follow(target, cutting, both, clampf(body.velocity.length() / 3.0, 0, 1) if not linked else 0.0, turn, dt); _drag_cable(dt)


func _drag_cable(dt: float) -> void:
	if plugged == "":
		if _slack != null: _slack.queue_free(); _slack = null
		return
	var at := body.position + Vector3(0, 0.03, 0) if me().kind != "canary" else body.position - Vector3(0, 0.25, 0)
	if _trace.is_empty() or _trace[_trace.size() - 1].distance_to(at) > 1.1: _trace.append(at + Basis(Vector3.UP, yaw) * Vector3(-0.25, 0, 0.35))
	_slack_wait -= dt
	if _slack_wait > 0.0: return
	_slack_wait = 0.05
	if _slack != null: _slack.queue_free()
	var end := arms.hand_at() if arms.kind != "canary" else body.position - Vector3(0, 0.2, 0); _slack = WorksView.laid(view.faces[plugged].origin, end, _trace); add_child(_slack)


func _see(dt: float) -> void:
	var d := me(); var k := sim.kind_of(sim.player); var sway := sin(_stride * 9.0) * 0.008 * minf(body.velocity.length(), 2.0) if d.kind != "canary" else sin(_clock * 2.0) * 0.04
	camera.position = body.position + Vector3(0, k.eye + sway, 0); var shake := air.tremor * air.tremor * 0.02 + (0.004 * sim.spin if d.at.z > 140 else 0.0)
	camera.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * shake; camera.rotation = Vector3(pitch + randf_range(-1, 1) * shake * 0.4, yaw, sin(_clock * 0.9) * 0.01 if d.kind == "canary" else sin(_stride * 4.5) * 0.004)
	var section := WorksMap.section_at(d.at); var want := (0.94 if sim.joined().has(section) else 0.72) if sim.lit(section) else 0.0
	_seen = move_toward(_seen, want, dt * 0.45); _glitch = maxf(0.0, _glitch - dt * 0.9)
	if randf() < dt * 0.1 * (1.0 - _seen): _glitch = maxf(_glitch, randf_range(0.1, 0.35))
	var harm := lerpf(0.35, 1.0, settings.damage); var poor: float = {"repair": 0.0, "hauler": 0.22, "welder": 0.1, "canary": 0.3}[d.kind]
	vision.glitch = minf(_glitch, 1.0) * harm; vision.lamp_reach = 9.0
	vision.set_state((lerpf(0.72, 0.14, _seen) + poor) * harm, lerpf(0.34, 0.03, _seen), (1.0 - smoothstep(0.0, 0.5, _seen)) * 0.9); lamp.light_energy = lerpf(5.0, 1.2, _seen)
