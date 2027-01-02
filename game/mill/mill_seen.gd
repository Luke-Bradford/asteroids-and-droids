class_name MillSeen
extends CanvasLayer
## What the other one sees. Two droids on one line: when something comes upon the one, its eye lets go of a single picture, and the other gets it a row at a
## time in the corner of its own, as such things were always sent. It is drawn here, where the same ship stands, from where the other one's eye is.

const DOTS := Vector2i(640, 360)
## How long a picture takes to come in, stays, and goes, in seconds; and the least there is between two, unless it is a theft.
const COMES := 1.6
const STAYS := 6.5
const GOES := 0.8
const REST := 45.0
## Whoever stands this near, metres, can look for themselves.
const TOGETHER := 14.0
## What is worth it, and how long it has to be so before the picture is taken: after a theft, at most, for the thief is soon in sight.
const AFTER := {"robbed": 2.0, "glimpse": 0.5, "climbs": 1.2, "garden": 2.5, "visited": 1.0}
## How often each may come: what is new only once.
const MANY := {"robbed": 9, "glimpse": 3, "climbs": 1, "garden": 1, "visited": 2}
## How far before its neck a droid's face is, metres.
const OUT := 0.85
## The hall and the crew's side are drawn whoever is in them. What lies deeper is only there for who is.
const DRAWN := AABB(Vector3(-22, -0.6, -3), Vector3(44, 24, 161))

var game: MillGame
## What the last one was of, how many there were of each, and how old it is.
var why := ""
var had := {}
var age := 1.0e6
var _for := {}
var _armed := true
var _picture: SubViewport
var _camera := Camera3D.new()
var _frame := Control.new()
var _shown := TextureRect.new()
var _skin := ShaderMaterial.new()
var _word := Label.new()


func setup(g: MillGame) -> void:
	game = g; layer = 2; visible = false; _skin.shader = preload("res://mill/seen.gdshader"); _shown.material = _skin; _shown.set_anchors_preset(Control.PRESET_FULL_RECT); _shown.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; _shown.stretch_mode = TextureRect.STRETCH_SCALE
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE; _shown.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(_frame); _frame.add_child(_shown)
	_word.text = "THE OTHER ONE'S EYE"; _word.add_theme_font_override("font", MillHud.FONT); _word.add_theme_color_override("font_color", Color(MillHud.PALE, 0.55)); _frame.add_child(_word)


## What is going on round the other one that this one cannot see. The first of them counts.
func _now() -> String:
	var mate := game.net.mate; var there := game.sim.bodies[mate.who]; var was := _armed; _armed = there.armed
	if was and not there.armed: return "robbed"
	if not DRAWN.has_point(mate.at) or mate.at.distance_to(game.body.position) < TOGETHER: return ""
	var d := game.dread; if d.act == "glimpse" and _thief() and not game.camera.is_position_in_frustum(d.model.global_position): return "glimpse"
	var v := game.vigil; if v.act in ["nears", "looks"] and v.model.visible and mate.at.distance_to(v.model.global_position) < 7.0 and game.body.position.z < MillView.CREW: return "visited"
	if mate.climbs() and Basis(mate.up).y.y < 0.5: return "climbs"
	return "garden" if mate.at.z > MillView.CREW + 10.0 and game.body.position.z < MillView.CREW else ""
func _thief() -> bool: var m := game.dread.model; var eye := game.net.mate.eye(); var to := m.global_position - eye.origin; return m.visible and to.length() < 30.0 and to.normalized().dot(-eye.basis.z) > 0.7
## Just before its face, or as near to that as what it stands against lets one be.
func _before() -> Transform3D:
	var eye := game.net.mate.eye(); var way := -eye.basis.z; var q := PhysicsRayQueryParameters3D.create(eye.origin, eye.origin + way * (OUT + 0.15), 1); var h := game.get_world_3d().direct_space_state.intersect_ray(q)
	eye.origin += way * (OUT if h.is_empty() else maxf(0.0, eye.origin.distance_to(h.position) - 0.15)); return eye


func show_as(dt: float) -> void:
	age += dt; if visible: _draw_in()
	if game.net == null or game.net.alone() or not game.net.mate.fresh(): _for.clear(); _armed = true; return
	if _picture == null: _ready_eye()
	var what := _now()
	if what == "robbed": _for = {"robbed": 0.0}
	elif _for.has("robbed"): _for.robbed += 9.0 if _thief() else dt
	else: _for = {what: float(_for.get(what, 0.0)) + dt} if what != "" else {}
	for w: String in _for:
		if _for[w] < AFTER[w] or had.get(w, 0) >= MANY[w] or (age < REST and w != "robbed"): continue
		_take(w); _for.clear(); return


## The first picture of all costs a tenth of a second, so one that nobody sees is taken as soon as there is another one.
func _ready_eye() -> void:
	_picture = SubViewport.new(); _picture.size = DOTS; _picture.positional_shadow_atlas_size = 0; _picture.mesh_lod_threshold = 3.0; _picture.gui_disable_input = true; _picture.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(_picture)
	_camera.fov = 72.0; _camera.near = 0.08; _camera.far = 400.0; _camera.environment = game.world.environment; _camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; _picture.add_child(_camera); _shown.texture = _picture.get_texture(); _snap()
func _snap() -> void: _camera.global_transform = _before(); _picture.render_target_update_mode = SubViewport.UPDATE_ONCE


func _take(what: String) -> void:
	why = what; had[what] = had.get(what, 0) + 1; age = 0.0; visible = true; _snap(); _draw_in()
	game.air.at("charge", game.camera.position, 0.14, 2.6)


func _draw_in() -> void:
	if age > STAYS + GOES: visible = false; return
	var s := _frame.get_viewport_rect().size; var u := clampf(s.y / 900.0, 0.75, 2.2); var wide := minf(s.x * 0.26, 460.0 * u)
	_frame.size = Vector2(wide, wide * DOTS.y / DOTS.x); _frame.position = Vector2(30 * u, s.y * 0.5 - _frame.size.y * 0.5); _word.add_theme_font_size_override("font_size", int(11 * u)); _word.position = Vector2(0, _frame.size.y + 4 * u)
	_skin.set_shader_parameter("come", clampf(age / COMES, 0.0, 1.0)); _skin.set_shader_parameter("there", 1.0 - smoothstep(STAYS, STAYS + GOES, age)); _skin.set_shader_parameter("lot", float(had.get(why, 0)) * 3.7 + why.length()); _word.modulate.a = 1.0 - smoothstep(STAYS, STAYS + GOES, age)


## The eye is only hung up with the first picture.
func _exit_tree() -> void: if _camera.get_parent() == null: _camera.queue_free()
