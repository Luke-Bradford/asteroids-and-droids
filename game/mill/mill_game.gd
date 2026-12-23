class_name MillGame
extends Node3D
## The mill hall, played: M-1 walking, carrying, plugging, cutting and mending.

const SAVE := "user://mill.save"
const REACH := 2.7
const EYE := 1.34
const HELP := "Click carry    E use    F stow    Space throw or hop    L lamp    Esc menu"
const CONTROLS := "MOVE   W A S D    Shift hurry    Space hop\nHANDS  Click to pick up and put down, or hold to drag    Space throw    Wheel nearer or further\n       E use, fit or plug in    F stow on your back    1-4 take from your back    L lamp\nNO MOUSE LOOK?   Hold the right button and drag, or use the arrow keys"

var sim := MillSim.new()
var view := MillView.new()
var air := MillAir.new()
var arms := MillArms.new()
var hud := MillHud.new()
var menu := Menu.new()
var hauler := MillHauler.new()
var settings := Settings.load_or_new()
var sandbox := OS.has_environment("AAD_SANDBOX")
var body := CharacterBody3D.new()
var camera := Camera3D.new()
var lamp := SpotLight3D.new()
var world := WorldEnvironment.new()
var sun: DirectionalLight3D
var things := {}
var ropes := {}
var yaw := 0.0
var pitch := 0.0
var playing := false
var ready_to_play := false
## What is in the hands: an item's id, or a cable's [id, end].
var carrying := -1
var holding: Array = []
var look := {}
var _started := false
var _latched := false
var _pressed := -1.0
var _far := 0.0
var _grip := Basis.IDENTITY
var _strain := 0.0
var _eating := {}
var _billets: Array[Dictionary] = []
var _clock := 0.0
var _saved := 0.0
var _stride := 0.0
var _pad := 0.0
var _title_left := 0.0
var _jumps: Array[float] = []
var _drag_look := false
var _mouse := Vector2.ZERO
var _tune := AutoTune.new()
var _was_at := Vector3.ZERO
var _lit := 0.0
var _crew := 0.0
var _cutting := false
var _hopper := 0
var _tells := 0.0


func _ready() -> void:
	if sandbox and OS.has_environment("AAD_BRIDGE"): get_tree().change_scene_to_file.call_deferred("res://main.tscn"); return
	get_tree().auto_accept_quit = false; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; get_tree().physics_interpolation = true
	add_child(hud); hud.title = "HARROW\nWaking"; hud.quiet = false; await get_tree().process_frame; await get_tree().process_frame
	sim.start()
	if not sandbox: _load()
	add_child(view); view.build(); world.environment = Hall.environment(true); add_child(world); sun = Hall.starlight(); add_child(sun); _sky(); view.light_up()
	add_child(air); air.setup(); body.collision_layer = 4; body.collision_mask = 1 | 2; body.floor_max_angle = deg_to_rad(50); body.floor_snap_length = 0.3; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.27; s.height = 1.3; c.shape = s; c.position.y = 0.67; body.add_child(c); add_child(body)
	camera.fov = 72; camera.near = 0.03; camera.far = 500; add_child(camera); camera.make_current(); lamp.spot_angle = 34; lamp.spot_range = 24; lamp.spot_attenuation = 0.9; lamp.light_color = Color(0.92, 0.96, 1.0); lamp.light_energy = 5.0; lamp.shadow_enabled = true; lamp.position = Vector3(0.12, 0.10, 0.0); lamp.light_volumetric_fog_energy = 0.6; lamp.light_specular = 0.25; camera.add_child(lamp); camera.add_child(arms); arms.setup()
	hauler.setup(sim.hauler.at, sim.hauler.yaw); add_child(hauler); hauler.awake = sim.flags.has("hauler"); _people(); body.position = sim.me.at; _was_at = body.position; yaw = sim.me.yaw; pitch = sim.me.pitch
	menu.settings = settings; menu.controls = CONTROLS; menu.subtitle = "The mill hall"; menu.clear_sight = true; menu.other = {"label": "Visit the bridge (the earlier demo)", "scene": "res://main.tscn"}; add_child(menu); menu.resumed.connect(_resume); menu.changed.connect(_apply); menu.restarted.connect(_restart); _apply(); hud.title = ""; ready_to_play = true; _started = sim.time > 1.0
	if sandbox: menu.close(); _resume()
	else: open_menu()


func _exit_tree() -> void: get_tree().physics_interpolation = false; get_tree().auto_accept_quit = true


func _sky() -> void:
	var sky := Sky.new(); var m := ShaderMaterial.new(); m.shader = load("res://space/sky.gdshader"); m.set_shader_parameter("sun_dir", sun.basis.z); sky.sky_material = m; world.environment.background_mode = Environment.BG_SKY; world.environment.sky = sky; world.environment.volumetric_fog_sky_affect = 0.0


## Give everything in the rules a body.
func _people() -> void:
	for id: int in sim.items: _embody(id)
	for c: int in sim.cables: _string(c)


func _embody(id: int) -> void:
	var i: Dictionary = sim.items[id]
	if i.where == "gone" or things.has(id): return
	var t := MillItem.new(); t.setup(view.hall, id, i); t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; add_child(t); things[id] = t; t.knocked.connect(func(what: MillItem, speed: float) -> void: air.at("bump%d" % randi_range(1, 3), what.global_position, clampf(speed * 0.13, 0.05, 0.7), clampf(1.5 - what.mass * 0.014, 0.6, 1.5), 9.0)); _stand(id)


## Put a thing where the rules keep it, if that is not simply lying about.
func _stand(id: int) -> void:
	var where: String = sim.items[id].where; var t: MillItem = things[id]
	if where.begins_with("burner"): var k := int(where.right(1)); t.stand(Transform3D(MillMap.basis_of("burner"), MillMap.place("burner", MillMap.CRADLES[k])))
	elif where == "tray_out": var box := t.model.mesh.get_aabb(); t.stand(Transform3D(Basis.IDENTITY, MillMap.place("printer", Vector3(-0.3, 0.91 - box.position.y, 0))))
	elif where.begins_with("tray"): t.stand(Transform3D(Basis.IDENTITY, Vector3(0, -20, 0)), false)


func _string(c: int) -> void:
	var k: Dictionary = sim.cables[c]; var r := MillRope.new(); add_child(r); r.setup(k.length, k.ends[0].at, k.ends[1].at, MillMap.PHASE_COLOURS[k.phase] if k.phase >= 0 else Color(0, 0, 0)); ropes[c] = r
	for p in r.plugs:
		var m := view.hall.put("Plug", Vector3.ZERO, 0, true); m.reparent(p, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if k.phase >= 0:
			for s in m.mesh.get_surface_count():
				if m.mesh.surface_get_material(s).resource_name == "seam": m.set_surface_override_material(s, MillView._ring(MillMap.PHASE_COLOURS[k.phase], 3.0))
	_seat(c)


## Hold each plugged end in its socket.
func _seat(c: int) -> void:
	for e in 2:
		var end: Dictionary = sim.cables[c].ends[e]
		if holding == [c, e]: continue
		if end.machine == "": (ropes[c] as MillRope).hold(e, null)
		else: var t := MillMap.port(end.machine, end.port); (ropes[c] as MillRope).hold(e, Transform3D(t.basis, t.origin + t.basis.z * 0.085))


# --- starting, saving --------------------------------------------------------------------------

func _load() -> void:
	if not FileAccess.file_exists(SAVE): return
	var f := FileAccess.open(SAVE, FileAccess.READ); if f == null or f.get_length() > 4000000: return
	var d: Variant = JSON.parse_string(f.get_as_text()); f.close()
	if not sim.restore(d): DirAccess.copy_absolute(SAVE, SAVE + ".bad"); hud.tell("The saved game could not be read. A copy is kept beside it.", "warn")


func save() -> void:
	if not ready_to_play: return
	for id: int in things: var t: MillItem = things[id]; if sim.items[id].where == "world": sim.items[id].at = t.position; sim.items[id].turn = t.quaternion.normalized()
	for c: int in ropes:
		for e in 2: if sim.cables[c].ends[e].machine == "": sim.cables[c].ends[e].at = (ropes[c] as MillRope).at[0 if e == 0 else -1]
	sim.me = {"at": body.position, "yaw": yaw, "pitch": pitch}; sim.hauler = {"at": hauler.position, "yaw": hauler.rotation.y}
	if sandbox: return
	var f := FileAccess.open(SAVE + ".new", FileAccess.WRITE); if f == null: return
	f.store_string(JSON.stringify(sim.save())); f.close(); DirAccess.rename_absolute(SAVE + ".new", SAVE)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: save(); get_tree().quit()


func _restart() -> void: ready_to_play = false; DirAccess.remove_absolute(SAVE); get_tree().reload_current_scene()
func _resume() -> void: menu.close(); playing = true; _started = true; hud.quiet = false; _capture()
func open_menu() -> void: playing = false; hud.quiet = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; save(); menu.open(_started)
func _capture() -> void: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if _drag_look else Input.MOUSE_MODE_CAPTURED


func _apply() -> void:
	if sandbox: settings.fullscreen = false; settings.quality = int(OS.get_environment("AAD_QUALITY")) if OS.has_environment("AAD_QUALITY") else 2
	settings.apply(get_viewport(), world.environment, sun); world.environment.ssr_enabled = false; get_viewport().use_taa = settings.quality == 2; get_viewport().positional_shadow_atlas_size = [2048, 4096, 8192][settings.quality]
	RenderingServer.environment_set_volumetric_fog_volume_size([48, 96, 160][settings.quality], [48, 64, 128][settings.quality]); RenderingServer.voxel_gi_set_quality(RenderingServer.VOXEL_GI_QUALITY_HIGH if settings.quality == 2 else RenderingServer.VOXEL_GI_QUALITY_LOW); RenderingServer.gi_set_use_half_resolution(settings.quality < 2)


# --- input --------------------------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if event is InputEventMouse and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: _mouse = event.position


func _unhandled_input(event: InputEvent) -> void:
	if not ready_to_play: return
	if not playing:
		if event.is_action_pressed("ui_cancel") and _started: _resume()
		return
	if event is InputEventMouseMotion:
		if not hud.list.is_empty(): var n := hud.row_at(event.position); hud.picked = n if n >= 0 else hud.picked
		elif not _drag_look or (event.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0:
			if _drag_look or not _is_jump(event.relative): _turn(-event.relative * 0.0022 * settings.sensitivity * (1.8 if _drag_look else 1.0))
	elif event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT: (_press() if event.pressed else _release())
		elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: _far = clampf(_far + (0.12 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -0.12), -0.4, 0.8)
	elif event is InputEventKey and event.pressed and not event.echo: _key(event.physical_keycode)


func _is_jump(moved: Vector2) -> bool:
	var s := get_viewport().get_visible_rect().size
	if absf(moved.x) < maxf(150.0, s.x * 0.25) and absf(moved.y) < maxf(150.0, s.y * 0.25): return false
	_jumps.append(_clock); _jumps = _jumps.filter(func(t: float) -> bool: return _clock - t < 0.5)
	if _jumps.size() >= 3: _drag_look = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; hud.tell("Mouse capture is not working here. Hold the right button and drag to look.", "warn")
	return true


func _turn(by: Vector2) -> void: yaw = wrapf(yaw + by.x, -PI, PI); pitch = clampf(pitch + by.y, -1.45, 1.45)


func _key(code: Key) -> void:
	if not hud.list.is_empty():
		match code:
			KEY_ESCAPE, KEY_TAB: _close_list()
			KEY_W, KEY_UP: hud.picked = posmod(hud.picked - 1, hud.list.size())
			KEY_S, KEY_DOWN: hud.picked = posmod(hud.picked + 1, hud.list.size())
			KEY_E, KEY_ENTER: _make(hud.picked)
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6: _make(code - KEY_1)
		return
	match code:
		KEY_ESCAPE: open_menu()
		KEY_E: use()
		KEY_F: _stow()
		KEY_L: lamp.visible = not lamp.visible; air.at("click", camera.position, 0.4)
		KEY_SPACE: _throw_or_hop()
		KEY_1, KEY_2, KEY_3, KEY_4: _take(code - KEY_1)


func _press() -> void:
	if not hud.list.is_empty():
		var n := hud.row_at(_mouse)
		if n >= 0: _make(n)
		return
	_pressed = _clock
	if carrying >= 0 or not holding.is_empty(): _latched = false; return
	match look.get("what", ""):
		"port": if not look.plug.is_empty(): _hold_cable(look.plug[0], look.plug[1])
		"plug": _hold_cable(look.cable, look.end)
		"item": grab(look.item)


## A quick click takes hold and keeps hold; click again to let go. Or hold the button and drag.
func _release() -> void:
	if _pressed < 0.0: return
	var quick := _clock - _pressed < 0.25; var took := _latched == false and (carrying >= 0 or not holding.is_empty()); _pressed = -1.0
	if not took: return
	if quick and not has_meta("had"): _latched = true; set_meta("had", true); return
	if not holding.is_empty() and look.get("what", "") == "port" and look.plug.is_empty(): _plug_in(); return
	let_go()


func grab(id: int) -> void:
	var t: MillItem = things[id]; var why := sim.take(id)
	if why != "": hud.tell(why, "warn"); return
	remove_meta("had"); carrying = id; _latched = false; _far = 0.0; _strain = 0.0; t.loose(); t.carried = true; t.gravity_scale = 0.0; t.add_collision_exception_with(body); _grip = Basis(Vector3.UP, yaw).inverse() * t.basis; air.at("grab", t.global_position, 0.5, 1.1)


## What was just let go of may be touched again once it is clear of the droid. It may also have
## gone into the grinder by then.
func _part_from(id: int) -> void:
	var t: MillItem = things.get(id); if t != null and not t.carried: t.remove_collision_exception_with(body)


func let_go() -> void:
	remove_meta("had"); _latched = false
	if carrying >= 0:
		var t: MillItem = things[carrying]; t.carried = false; t.gravity_scale = 1.0; t.linear_velocity = t.linear_velocity.limit_length(6.0); carrying = -1
		get_tree().create_timer(0.6).timeout.connect(_part_from.bind(t.id))
	if not holding.is_empty(): var c: int = holding[0]; holding = []; _seat(c)


func _hold_cable(c: int, e: int) -> void: remove_meta("had"); sim.unplug(c, e); holding = [c, e]; _latched = false; (ropes[c] as MillRope).wake()


func _plug_in() -> void:
	var c: int = holding[0]; var e: int = holding[1]; var why := sim.plug(c, e, look.machine, look.port)
	if why != "": hud.tell(why, "warn"); air.at("click", camera.position, 0.5, 0.6); return
	holding = []; remove_meta("had"); _latched = false; _seat(c)


func _throw_or_hop() -> void:
	if carrying >= 0: var t: MillItem = things[carrying]; let_go(); t.linear_velocity = -camera.basis.z * clampf(110.0 / (t.mass + 8.0), 1.6, 7.0) + body.velocity * 0.6; air.at("motion", camera.position, 0.3, 1.8)
	elif body.is_on_floor(): body.velocity.y = 3.6


func _stow() -> void:
	if not holding.is_empty():
		var c: int = holding[0]; var e: int = holding[1]; var n := sim.coil(c)
		if n < 0: hud.tell("Free the other end first." if sim.cables[c].kind == "power" else "That lead belongs to the drive.", "warn"); return
		holding = []; (ropes[c] as Node).queue_free(); ropes.erase(c); sim.items[n].at = camera.position - camera.basis.z * 0.8; _embody(n)
		if sim.stow(n) == "": _stand(n); hud.tell("Cable wound up and on your back.")
		else: grab(n)
		return
	var id: int = carrying if carrying >= 0 else (look.item if look.get("what", "") == "item" else -1)
	if id < 0:
		var t := sim.tray(); if not t.is_empty(): _bring(t.back())
		return
	if sim.items[id].where not in ["world", "tray_out"]: return
	var why := sim.stow(id)
	if why != "": hud.tell(why, "warn"); return
	if carrying == id: let_go()
	_stand(id); air.at("grab", camera.position, 0.5, 0.8)


func _take(k: int) -> void: var n := sim.in_place("tray%d" % k); if n >= 0 and carrying < 0 and holding.is_empty(): _bring(n)
func _bring(n: int) -> void: var t: MillItem = things[n]; t.stand(Transform3D(Basis(Vector3.UP, yaw), camera.position - camera.basis.z * 0.7)); grab(n); _latched = true; set_meta("had", true)


# --- what is under the eye --------------------------------------------------------------------

func _see_what() -> Dictionary:
	var p := camera.position; var d := -camera.basis.z; var ask := PhysicsRayQueryParameters3D.create(p, p + d * 3.4, 3); var skip: Array[RID] = [body.get_rid()]
	if carrying >= 0: skip.append((things[carrying] as MillItem).get_rid())
	ask.exclude = skip; var hit := get_world_3d().direct_space_state.intersect_ray(ask); var wall: float = p.distance_to(hit.position) if not hit.is_empty() else 3.4; var best := {}; var score := 1.0
	var off := func(q: Vector3, wide: float) -> float: var t := (q - p).dot(d); return INF if t < 0.15 or t > REACH or t > wall + 0.22 else (p + d * t).distance_to(q) / wide
	var hands := carrying < 0 and holding.is_empty()
	if hands or not holding.is_empty() or sim.items[carrying].kind == "CableCoil":
		for id: String in MillMap.MACHINES.keys() + ["ring", "phases"]:
			var at: Vector3 = MillMap.RING_AT if id == "ring" else MillMap.MACHINES["drive" if id == "phases" else id].at
			if at.distance_squared_to(p) > 40.0: continue
			for k in MillMap.ports(id):
				var t := MillMap.port(id, k); var s: float = off.call(t.origin + t.basis.z * 0.05, 0.14)
				if s < score and t.basis.z.dot(p - t.origin) > 0.0: score = s; best = {"what": "port", "machine": id, "port": k, "plug": sim.in_port(id, k), "where": t.origin}
	if not holding.is_empty(): return best
	if hands:
		for c: int in ropes:
			for e in 2:
				if sim.cables[c].ends[e].machine != "": continue
				var s: float = off.call((ropes[c] as MillRope).plugs[e].position, 0.2)
				if s < score: score = s; best = {"what": "plug", "cable": c, "end": e, "where": (ropes[c] as MillRope).plugs[e].position}
		for id: int in things:
			var t: MillItem = things[id]
			if t.position.distance_squared_to(p) > 12.0 or not t.visible or _eating.has(id) or hauler.load_id == id: continue
			var s: float = 0.45 if hit.get("collider") == t and wall < REACH else off.call(t.position, minf(t.size, 0.3) * 0.7 + 0.06) + 0.1
			if s < score: score = s; best = {"what": "item", "item": id, "where": t.position}
		for k in 3:
			var s: float = off.call(MillMap.place("coolant", Vector3(-1.0 + k, 1.0, 0.4)), 0.21)
			if s < score: score = s; best = {"what": "valve", "valve": k, "machine": "coolant", "where": MillMap.place("coolant", Vector3(-1.0 + k, 1.0, 0.4))}
	if best.is_empty() and not hit.is_empty() and wall < REACH + 0.2:
		var on: Node = hit.collider
		if on.has_meta("wreck"): return {"what": "piece", "wreck": on.get_meta("wreck"), "piece": on.get_meta("piece"), "where": hit.position}
		if on.has_meta("machine"): return {"what": "machine", "machine": on.get_meta("machine"), "where": hit.position}
	return best


## A part in the hand or on the back that the thing being looked at will take.
func _spare(id: String) -> int:
	var wants := "Canister" if id == "burner" else sim.lacks(id)
	if carrying >= 0: return carrying if wants != "" and sim.items[carrying].kind == wants else -1
	for n in sim.tray(): if sim.items[n].kind == wants: return n
	return -1


func use() -> void:
	if look.get("what", "") == "port":
		if not holding.is_empty(): _plug_in(); return
		if carrying >= 0 and sim.items[carrying].kind == "CableCoil" and (look.plug as Array).is_empty(): _uncoil(); return
		if carrying < 0 and look.plug.is_empty():
			for n in sim.tray(): if sim.items[n].kind == "CableCoil": _bring(n); _uncoil(); return
			hud.tell("You have no cable. Coils are lying about, and the printer makes more."); return
	if look.get("what", "") == "item" and carrying < 0: grab(look.item); _latched = true; set_meta("had", true); return
	var id: String = look.get("machine", "")
	if id in ["", "ring", "phases"]: return
	var part := _spare(id)
	if part >= 0:
		var why := sim.fit(id, part)
		if why == "":
			if carrying == part: let_go()
			if sim.items[part].where == "gone": _forget(part)
			else: _stand(part)
			if id == "hauler": hauler.awake = true; hud.tell("H-4 wakes. It will clear the hall by itself.", "good"); air.at("servo", hauler.position, 0.9, 0.6)
			return
		hud.tell(why, "warn"); return
	if look.what == "valve":
		var no := sim.turn(look.valve)
		if no != "": hud.tell(no, "warn")
	elif id == "hauler":
		if hauler.awake: hauler.resting = not hauler.resting; hud.tell("H-4 stands down." if hauler.resting else "H-4 goes back to work."); air.at("servo", hauler.position, 0.7, 0.7)
		else: hud.tell("H-4 sleeps. It needs a droid cell.", "warn")
	elif id == "printer": _open_list()
	elif MillMap.MACHINES[id].has("draws") or id == "burner":
		var no := sim.lever(id)
		if no != "": hud.tell(no, "warn"); air.at("click", look.where, 0.6, 0.6)


## A coil brought to a socket: one end goes in, the other is in your hand.
func _uncoil() -> void:
	var id := carrying; var where := look; let_go(); var c := sim.uncoil(id)
	if c < 0: return
	_forget(id); var why := sim.plug(c, 0, where.machine, where.port); var a: Vector3 = where.where
	if why != "": hud.tell(why, "warn"); return
	sim.cables[c].ends[1].at = camera.position - camera.basis.z * 0.6; _string(c); holding = [c, 1]; _latched = true; set_meta("had", true); _seat(c); air.at("plugin", a, 0.7)


func _forget(id: int) -> void: if things.has(id): (things[id] as Node).queue_free(); things.erase(id)


func _open_list() -> void:
	if not sim.live("printer"): hud.tell("The printer has no power.", "warn"); return
	if sim.printing != "" or sim.in_place("tray_out") >= 0: hud.tell("It is busy." if sim.printing != "" else "Take what it made first."); return
	_fill_list(); hud.picked = 0; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; air.at("click", camera.position, 0.5)


func _fill_list() -> void:
	hud.list = []
	for r in sim.wanted():
		var cost: Array = []; for m: String in MillMap.RECIPES[r][0]: cost.append([m, MillMap.RECIPES[r][0][m], sim.store[m]])
		var by := sim.needed(r); hud.list.append({"kind": r, "name": MillMap.ITEMS[r][0], "why": ("Wanted by " + ("H-4, asleep down the hall" if by == "hauler" else (MillMap.MACHINES[by].name as String).to_lower())) if by != "" else MillMap.ITEMS[r][4], "wanted": by != "", "cost": cost, "can": sim.affords(r)})


func _make(n: int) -> void:
	if n >= hud.list.size(): return
	var why := sim.make(hud.list[n].kind); if why != "": hud.tell(why, "warn"); air.at("click", camera.position, 0.5, 0.6); return
	_close_list()


func _close_list() -> void: hud.list = []; _capture()


# --- each frame --------------------------------------------------------------------------------

func _physics_process(dt: float) -> void:
	if not ready_to_play: return
	_was_at = body.position
	if playing: sim.step(dt); _walk(dt); _carry(dt); _cut(dt)
	var space := get_world_3d().direct_space_state
	if not holding.is_empty(): var hand := camera.global_transform * Transform3D(Basis.IDENTITY, Vector3(0.20, -0.17, -0.52)); (ropes[holding[0]] as MillRope).hold(holding[1], hand)
	for c: int in ropes: (ropes[c] as MillRope).step(dt, space)
	if not playing: return
	_hop_in(dt); _bits(dt); var tipped := hauler.follow(things, _hopper >= 3, carrying, body.position, dt)
	if tipped >= 0: var t: MillItem = things[tipped]; t.stand(Transform3D(t.basis, Vector3(-13.8, 3.3, 25.9))); t.loose(); t.linear_velocity = Vector3(0, -0.5, 0.3)
	for id: int in things:
		var t: MillItem = things[id]
		if t.position.y < -3.0 and sim.items[id].where == "world": t.position = Vector3(-8.6, 1.5, 16.0); t.linear_velocity = Vector3.ZERO


func _walk(dt: float) -> void:
	var keys := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up")) if hud.list.is_empty() else Vector2.ZERO
	if keys != Vector2.ZERO: _turn(Vector2(-keys.x, keys.y) * 1.8 * dt)
	var down := func(code: Key) -> float: return float(Input.is_physical_key_pressed(code) and hud.list.is_empty())
	var go := Vector2(down.call(KEY_D) - down.call(KEY_A), down.call(KEY_S) - down.call(KEY_W)).limit_length(1.0); var fast := 5.6 if Input.is_physical_key_pressed(KEY_SHIFT) else 3.3
	if carrying >= 0: fast *= clampf(1.15 - (things[carrying] as MillItem).mass / 90.0, 0.45, 1.0)
	var want := Basis(Vector3.UP, yaw) * Vector3(go.x, 0, go.y) * fast; var flat := Vector3(body.velocity.x, 0, body.velocity.z).lerp(want, minf(1.0, dt * (10.0 if body.is_on_floor() else 2.5)))
	# A cable run out to its end holds you back.
	if not holding.is_empty():
		var r: MillRope = ropes[holding[0]]; var over := r.strain() - 1.03
		if over > 0.0:
			var back := r.pull(holding[1]); back.y = 0.0; back = back.normalized(); var out := -flat.dot(back)
			if out > 0.0: flat += back * out
			flat += back * minf(over * 14.0, 2.5)
			if over > 0.0 and _tells <= 0.0: _tells = 6.0; hud.tell("That is all the cable there is. Join another through a post or a machine.")
	_tells -= dt; body.velocity = Vector3(flat.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else maxf(body.velocity.y, 0.0), flat.z); var before := body.position; body.move_and_slide()
	# Over a kerb or a cable tray.
	if body.is_on_wall() and want.length() > 0.5 and body.velocity.y <= 0.1:
		var up := body.global_transform.translated(Vector3(0, 0.3, 0))
		if not body.test_move(body.global_transform, Vector3(0, 0.3, 0)) and not body.test_move(up, want.normalized() * 0.16): body.position += Vector3(0, 0.07, 0) + want.normalized() * 0.015
	for i in body.get_slide_collision_count():
		var h := body.get_slide_collision(i); var r := h.get_collider() as RigidBody3D
		if r != null and not r.freeze: r.apply_impulse(-h.get_normal() * minf(r.mass, 20.0) * 0.12 * clampf(want.length(), 0.0, 4.0), h.get_position() - r.global_position)
	if body.position.y < -4.0: body.position = Vector3(-5.4, 8.1, 2.4); body.velocity = Vector3.ZERO
	var moved := Vector2(body.position.x - before.x, body.position.z - before.z).length(); _stride += moved; _pad += moved
	if _pad > 0.62: _pad = 0.0; if body.is_on_floor(): air.at("pad%d" % randi_range(1, 3), body.position, 0.16 if fast < 4.0 else 0.24, 1.15, 4.0)
	air.own("motion", clampf(moved / dt / 5.6, 0.0, 1.0) * 0.16 + (0.05 if carrying >= 0 else 0.0), 0.75 + moved / dt * 0.09 - (0.12 if carrying >= 0 else 0.0), dt)


func _carry(dt: float) -> void:
	if carrying < 0: return
	var t: MillItem = things[carrying]; var far := clampf(0.62 + t.size * 0.95, 0.75, 1.9) + _far; var to := body.position + Vector3(0, EYE, 0) + camera.basis * Vector3(0, -0.10 - t.size * 0.12, -far); var middle := t.to_global(t.center_of_mass); var gap := to - middle; var quick := clampf(26.0 / (t.mass + 6.0), 0.5, 1.6)
	t.linear_velocity = (gap * 11.0 * quick).limit_length(9.0 * quick) + body.velocity * 0.6; var turn := (Basis(Vector3.UP, yaw) * _grip * t.basis.inverse()).orthonormalized().get_rotation_quaternion(); var a := turn.get_angle(); a = a - TAU if a > PI else a
	t.angular_velocity = turn.get_axis() * clampf(a * 7.0, -5.0, 5.0) if absf(a) > 0.01 else Vector3.ZERO; _strain = _strain + dt if gap.length() > 1.5 else 0.0
	if _strain > 0.45: let_go()


func _cut(dt: float) -> void:
	_cutting = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and _pressed >= 0.0 and carrying < 0 and holding.is_empty() and look.get("what", "") == "piece" and hud.list.is_empty(); arms.cut(_cutting, look.where if _cutting else Vector3.ZERO)
	if not _cutting: return
	var w: String = look.wreck; var k: int = look.piece
	if sim.cut(w, k, dt): _part(w, k)


func _part(w: String, k: int) -> void:
	var at := view.cut_away(w, k); var id := sim.add(MillMap.CAR[k][0], at.origin); sim.items[id].turn = at.basis.get_rotation_quaternion(); _embody(id); var t: MillItem = things[id]; t.linear_velocity = Vector3(randf_range(-0.6, 0.6), 0.6, randf_range(-0.6, 0.6)); air.at("strike", at.origin, 0.9, 0.8, 16.0); air.at("clank%d" % randi_range(1, 3), at.origin, 0.6, 0.7, 20.0); air.tremor = maxf(air.tremor, 0.2)


## What lies in the hopper goes down between the rollers, one thing at a time.
func _hop_in(dt: float) -> void:
	_hopper = 0; var next := -1
	for id: int in things:
		if _eating.has(id): continue
		var t: MillItem = things[id]; var p := t.to_global(t.center_of_mass) - MillHall.GRINDER
		if t.carried or t.freeze or absf(p.x) > 1.95 or p.z < -1.35 or p.z > 1.5 or p.y < 1.5 or p.y > 3.3: continue
		_hopper += 1; if next < 0 and p.y < 2.75 and t.linear_velocity.length() < 3.0: next = id
	if next >= 0 and _eating.is_empty() and sim.working("grinder"): var t: MillItem = things[next]; t.stand(t.transform); _eating[next] = 0.0; air.at("clank%d" % randi_range(1, 3), t.position, 0.6, 0.6, 18.0)
	for id: int in _eating.keys():
		if not sim.working("grinder"): continue
		var t: MillItem = things[id]; var takes := 1.1 + t.mass / 22.0; _eating[id] += dt; view.chewing = 0.25; t.position.y -= (t.size * 1.7 + 0.3) / takes * dt; t.position.z = lerpf(t.position.z, MillHall.GRINDER.z, dt); t.rotation += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * dt * 1.6; t.model.position = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.008; air.tremor = maxf(air.tremor, 0.10)
		if _eating[id] >= takes: _eating.erase(id); sim.grind(id); _forget(id)


## The material that comes down the chute, to be seen before it is counted away.
func _bits(dt: float) -> void:
	for b in _billets:
		b.wait -= dt
		if b.node == null and b.wait <= 0.0:
			var r := RigidBody3D.new(); var m := view.hall.put({"metal": "Billet", "copper": "BilletCopper", "chips": "BilletChip", "resin": "BilletResin"}[b.what], Vector3.ZERO, 0, true); m.reparent(r, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = m.mesh.get_aabb().size; c.shape = s; r.add_child(c); r.collision_layer = 8; r.collision_mask = 1 | 8; r.mass = 1.5; add_child(r); r.position = MillHall.GRINDER + Vector3(randf_range(-0.3, 0.3), 1.02, 0.9); r.rotation = Vector3(randf(), randf(), randf()) * TAU; r.linear_velocity = Vector3(0, -0.3, 1.3); b.node = r; b.left = 9.0; air.at("bump%d" % randi_range(1, 3), r.position, 0.4, 1.6, 9.0)
		elif b.node != null:
			b.left -= dt; if b.left < 0.6: for m in (b.node as Node).get_children(): if m is MeshInstance3D: m.scale = Vector3.ONE * maxf(0.02, b.left / 0.6)
			if b.left <= 0.0: (b.node as Node).queue_free(); b.done = true
	_billets = _billets.filter(func(b: Dictionary) -> bool: return not b.has("done"))


func _process(dt: float) -> void:
	if not ready_to_play: return
	dt = minf(dt, 0.1); _clock += dt; _see(dt); _news()
	view.follow(sim, camera.position, dt)
	for h: Array in view.heard: air.at(h[0], h[1], h[2], h[3], h[4])
	view.heard.clear(); air.follow(sim, camera.position, view.chewing > 0.0, hauler.position, hauler.moves, dt); air.own("cutting", 0.35 if _cutting else 0.0, 1.0, dt)
	for c: int in ropes:
		var k: Dictionary = sim.cables[c]; var r: MillRope = ropes[c]
		if k.kind == "phase": var on: Variant = sim.on.drive and sim.live("drive") and k.ends[1].machine != ""; r.show_flow(sim.live("drive"), 5.0 if on else 0.0, 0.0, dt)
		else: var id: String = k.ends[0].machine if k.ends[0].machine != "" else k.ends[1].machine; r.show_flow(id != "" and sim.live(id), sim.flow.get(c, 0.0), sim.load_of(id) if id != "" else 0.0, dt)
	if playing: look = _see_what() if hud.list.is_empty() else {}
	_reach(dt); _write(dt)
	if playing:
		_saved += dt
		if _saved > 20.0: _saved = 0.0; save()
		if not sandbox: _tune.watch(dt, get_viewport(), settings, func() -> void: _apply(); hud.tell("Graphics set to %s for this machine. Change it in the menu." % Settings.QUALITY[settings.quality].to_lower()))


func _see(dt: float) -> void:
	var smooth := _was_at.lerp(body.position, Engine.get_physics_interpolation_fraction()); var pace := Vector2(body.velocity.x, body.velocity.z).length(); var shake := air.tremor * air.tremor * 0.03 + absf(sim.spin) * 0.0006 * float(body.position.z < 60.0)
	camera.position = smooth + Vector3(0, EYE + sin(_stride * 6.5) * 0.007 * minf(pace, 3.0), 0) + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * shake; camera.rotation = Vector3(pitch, yaw, sin(_stride * 3.25) * 0.0025 * minf(pace, 3.0))
	# Eyes open to the dark, and close again when the lamps come up.
	var e := world.environment; _lit = move_toward(_lit, 1.0 if sim.working("hall") else 0.0, dt * 0.25); _crew = move_toward(_crew, 1.0 if camera.position.z > 104.0 else 0.0, dt * 0.7); e.ambient_light_energy = lerpf(lerpf(0.10, 0.16, _lit), 0.06, _crew); e.tonemap_exposure = lerpf(lerpf(1.45, 1.15, _lit), 0.98, _crew); e.volumetric_fog_density = lerpf(0.0045, 0.0032, _crew); lamp.light_energy = lerpf(5.0, 2.2, maxf(_lit, _crew * float(sim.working("commons"))))
	if sim.flags.has("commons") and not sim.flags.has("shoot") and camera.position.distance_to(view.shoot.global_position) < 4.5 and (view.shoot.global_position - camera.position).normalized().dot(-camera.basis.z) > 0.9: sim.flags.shoot = true; _title("Somebody has been watering it.", 6.0); air.at("ping", view.shoot.global_position, 0.5, 0.6)


func _title(text: String, seconds: float) -> void: hud.title = text; _title_left = seconds


func _reach(dt: float) -> void:
	var left := Vector3.INF; var right := Vector3.INF; var into := camera.global_transform.affine_inverse()
	if carrying >= 0: var t: MillItem = things[carrying]; var at := into * t.global_transform.origin; var w := clampf(t.size * 0.62, 0.05, 0.42); left = at + Vector3(-w, -0.02, w * 0.4 + 0.05); right = at + Vector3(w, -0.02, w * 0.4 + 0.05)
	elif not holding.is_empty(): right = Vector3(0.20, -0.19, -0.42)
	elif _cutting: right = Vector3(0.24, -0.24, -0.55)
	elif look.get("what", "") in ["valve", "port"] and Input.is_physical_key_pressed(KEY_E): right = into * (look.where as Vector3)
	arms.follow(left, right, clampf(Vector2(body.velocity.x, body.velocity.z).length() / 5.0, 0, 1), dt)


# --- telling ----------------------------------------------------------------------------------

func _news() -> void:
	for e in sim.events:
		var at := camera.position; var m: String = e.get("machine", ""); if MillMap.MACHINES.has(m): at = MillMap.MACHINES[m].at + Vector3(0, 1, 0)
		match e.what:
			"plug": air.at("plugin", at, 0.8); _seat(e.cable)
			"unplug": air.at("click", at, 0.8, 0.6); _seat(e.cable)
			"fit": air.at("grab", at, 0.8, 0.7)
			"lever": air.at("breaker", at, 0.6, 1.1)
			"valve": air.at("valve", at, 0.7)
			"print": air.at("servo", at, 0.6, 0.8)
			"printed": _embody(e.item); hud.tell("%s ready in the printer." % MillMap.ITEMS[sim.items[e.item].kind][0], "good"); air.at("good", at, 0.5)
			"ground":
				hud.store_shown = 9.0; var said: Array[String] = []
				for x: String in e.got:
					said.append("%d %s" % [e.got[x], x]); for k in int(e.got[x]): _billets.append({"what": x, "wait": 0.5 + _billets.size() * 0.28, "node": null})
				hud.tell("Ground down: " + ", ".join(said) + ".")
			"trip": hud.tell("The cell cannot carry that. It asks for %.0f kW and there are 2." % e.asked if e.has("cell") else "Breaker open. %.0f kW asked, %.0f kW given. Turn something off or add a canister, then reset the burner." % [e.asked, e.had], "warn"); air.at("breaker", at, 1.0, 0.7, 40.0)
			"spent": hud.tell("A canister is spent. It still gives half.", "warn")
			"clear": hud.tell("That is out of the way.", "good")
			"backwards": hud.tell("The mill turned the wrong way and shut itself off. Swap any two of the phase leads.", "warn"); air.at("breaker", Vector3(8, 1, 43), 1.0, 0.6, 40.0); air.tremor = 0.6
			"stopped": hud.tell("Mill 1 has stopped. " + e.why, "warn")
			"mill": _title("MILL 1 IS TURNING\nIt feeds the hall now, and presses its own fuel.", 6.0); air.at("bank", Vector3(3, 6, 30), 1.0, 0.7, 60.0)
			"bottle": _embody(e.item)
			"cabin": hud.tell("The light in the control cabin has gone out.")
			"first": if m == "hall": _title("MILL HALL 4", 5.5)
			"opened": air.at("thump", Vector3(0, 4, 96), 1.0, 0.6, 60.0); air.tremor = 0.8
	sim.events.clear()


func _write(dt: float) -> void:
	hud.aim = sim.aim(); hud.store = sim.store; hud.foot = HELP if sim.time < 240.0 else ""; hud.tray = []
	for k in MillSim.TRAY: var n := sim.in_place("tray%d" % k); hud.tray.append(MillMap.ITEMS[sim.items[n].kind][0] if n >= 0 else "")
	if hud.tray.all(func(t: String) -> bool: return t == ""): hud.tray = []
	if _title_left > 0.0: _title_left -= dt; if _title_left <= 0.0: hud.title = ""
	if not hud.list.is_empty(): _fill_list()
	hud.hot = not look.is_empty(); hud.progress = -1.0; hud.keys = []; hud.card = {}
	if not playing or not hud.list.is_empty() or hud.title != "": return
	if body.position.distance_to(MillHall.GRINDER) < 6.0 or body.position.distance_to(MillMap.MACHINES.printer.at) < 5.0: hud.store_shown = maxf(hud.store_shown, 1.0)
	_offer()


## What can be done from here, and what this is.
func _offer() -> void:
	var keys: Array = []; var what: String = look.get("what", ""); var id: String = look.get("machine", "")
	if not holding.is_empty():
		if what == "port": keys.append(["Click", "plug in" if look.plug.is_empty() else "taken"])
		else: keys.append(["Click", "drop it"])
		if sim.cables[holding[0]].kind == "power" and sim.cables[holding[0]].ends[1 - holding[1]].machine == "": keys.append(["F", "wind it up"])
	elif carrying >= 0:
		var i: Dictionary = sim.items[carrying]; var spare := _spare(id) if id not in ["", "ring", "phases"] else -1
		if spare >= 0: keys.append(["E", "fit the " + (MillMap.ITEMS[i.kind][0] as String).to_lower()])
		elif what == "port" and look.plug.is_empty(): keys.append(["E", "plug one end in"])
		if MillMap.ITEMS[i.kind][2]: keys.append(["F", "stow"])
		keys.append(["Click", "let go"]); keys.append(["Space", "throw"])
	else:
		match what:
			"plug": keys.append(["Click", "take the cable"])
			"item": keys.append(["Click", "carry"]); if MillMap.ITEMS[sim.items[look.item].kind][2]: keys.append(["F", "stow"])
			"piece": keys.append(["Hold click", "cut it free"]); hud.progress = sim.cuts[look.wreck][look.piece] / MillMap.CAR[look.piece][2] if _cutting else -1.0
			"valve": keys.append(["E", "turn" if sim.lacks("coolant") == "" or look.valve > 0 else "needs a wheel"])
			"port": keys.append(["Click", "pull the plug"] if not look.plug.is_empty() else (["E", "plug a cable in"] if sim.tray().any(func(n: int) -> bool: return sim.items[n].kind == "CableCoil") else ["", "empty socket"]))
			"machine":
				if _spare(id) >= 0: keys.append(["E", "fit the " + (MillMap.ITEMS[sim.items[_spare(id)].kind][0] as String).to_lower()])
				elif id == "hauler": keys.append(["E", ("send to work" if hauler.resting else "stand down") if hauler.awake else "asleep"])
				elif id == "printer": keys.append(["E", "make something"])
				elif id == "burner" and sim.tripped: keys.append(["E", "reset"])
				elif MillMap.MACHINES[id].has("draws") or id == "burner": keys.append(["E", "switch off" if sim.on[id] else ("open the door" if id == "blast" else "switch on")])
	hud.keys = keys; var card := {}
	if what == "item" or carrying >= 0:
		var kind: String = sim.items[carrying if carrying >= 0 else look.item].kind; var i: Array = MillMap.ITEMS[kind]; var gives: Array[String] = []; for m: String in i[3]: gives.append("%d %s" % [i[3][m], m])
		if carrying < 0: card = {"title": i[0], "about": i[4] + ". Grinds down to " + ", ".join(gives) + "."}; if kind == "Canister": card.rows = [["%.0f%% full" % (sim.items[look.item].fuel * 100.0), sim.items[look.item].fuel > 0.0]]
	elif what == "piece": card = {"title": "Wrecked ore car", "about": "Too heavy to shift whole. Cut it where the pieces meet and drag them off."}
	elif id == "hauler": card = {"title": "H-4, hauler", "about": "Clears scrap into the grinder by itself.", "rows": [["Has a cell", true] if hauler.awake else ["Needs a droid cell", false]]}
	elif id == "ring" or id == "phases": card = {"title": "Mill 1 ring", "about": "Three phase leads, drive to ring. Their order sets which way it turns.", "rows": [["All three in" if sim.phase() != 0 else "A lead is loose", sim.phase() != 0]]}
	elif id != "": card = _about(id)
	hud.card = card


func _about(id: String) -> Dictionary:
	var m: Dictionary = MillMap.MACHINES[id]; var rows: Array = []; var live := sim.live(id); var needs := sim.lacks(id)
	if needs != "": rows.append(["Needs a %s (%s)" % [(MillMap.ITEMS[needs][0] as String).to_lower(), "you have one" if sim.owned(needs) > 0 else "the printer can make one"], false])
	if id == "burner":
		var n := int(sim.fuel_in(0) >= 0) + int(sim.fuel_in(1) >= 0); rows.append(["%d of 2 canisters" % n, n > 0]); rows.append(["Breaker open: reset it", false] if sim.tripped else ["Burning" if sim.on.burner else "Switched off", sim.on.burner])
	elif id == "cell": rows.append(["2 kW, always", true])
	else: rows.append(["Has power" if live else "No power", live])
	if id == "coolant" and live:
		rows.append(["Pump running" if sim.on.coolant else "Pump off", sim.on.coolant])
		if sim.leaking() > 0.0: rows.append(["Third branch is broken and spraying", false])
		rows.append(["Both bearings cool" if sim.cool() else "Needles belong in the green", sim.cool()])
	if id == "drive": for f in sim.faults(): if not f.begins_with("The drive has lost") and not f.begins_with("No power"): rows.append([f, false])
	if id == "blast" and not sim.clear("car2"): rows.append(["An ore car lies across the track", false])
	var out := {"title": m.name, "about": m.about + (" Draws %.0f kW." % m.draws if m.has("draws") else ""), "rows": rows}; var net := sim.net_of(id); if net.supply > 0.0: out.load = [net.demand, net.supply]
	return out
