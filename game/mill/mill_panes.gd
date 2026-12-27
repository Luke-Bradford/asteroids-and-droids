class_name MillPanes
extends Node3D
## The dead glass over the watch's shelf. With the desk alive one pane of it shows what another droid sees, and Use goes on to the next. It is
## all this ship's own drawing: nobody else aboard is told, and nothing of it is drawn unless somebody stands and looks.

## The pane to the left of the desk, from the middle of the gallery's floor, and how big it is.
const PANE := Vector3(8.550, 1.66, -1.42)
const SIZE := Vector2(1.14, 0.74)
const DOTS := Vector2i(400, 260)
## From how near it is worth drawing, and how much of that way the lines come whole. Beyond FAR none do.
const NEAR := 9.0
const CLEAN := 25.0
const FAR := 320.0
## What each sort of droid sees by: how wide, how many pictures a second, how grey, what white comes out as, its bulge, its noise, its gain.
const EYES := {
	"hauler": {"wide": 74.0, "rate": 6.0, "grey": 1.0, "balance": Color(0.86, 1.0, 0.90), "bulge": 0.34, "noise": 0.13, "gain": 1.5},
	"tending": {"wide": 46.0, "rate": 10.0, "grey": 0.45, "balance": Color(1.16, 0.96, 0.74), "bulge": 0.06, "noise": 0.08, "gain": 0.6},
	"mate": {"wide": 60.0, "rate": 14.0, "grey": 0.15, "balance": Color(0.88, 0.98, 1.10), "bulge": 0.12, "noise": 0.06, "gain": 1.2},
}
## In front of the head it is in, so that it does not look at the inside of that.
const BEFORE := {"hauler": Vector3(0, 0.22, -0.52), "tending": Vector3(0, 0.10, -0.30), "mate": Vector3(0, 0, -0.35)}

var game: MillGame
## How many pictures have been taken. It stands still while nobody looks.
var taken := 0
var _picture := SubViewport.new()
var _camera := Camera3D.new()
var _glass := MeshInstance3D.new()
var _skin := ShaderMaterial.new()
var _name := Label3D.new()
var _shown := ""
var _wait := 0.0


func setup(g: MillGame) -> void:
	game = g; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_picture.size = DOTS; _picture.render_target_update_mode = SubViewport.UPDATE_DISABLED; _picture.positional_shadow_atlas_size = 0; _picture.mesh_lod_threshold = 6.0; _picture.gui_disable_input = true; add_child(_picture)
	_camera.near = 0.12; _camera.far = 90.0; _camera.attributes = CameraAttributesPractical.new(); _picture.add_child(_camera)
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.002, 0.003, 0.004); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.55, 0.68, 0.80); e.ambient_light_energy = 0.22; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.4; _camera.environment = e
	var q := QuadMesh.new(); q.size = SIZE; _skin.shader = preload("res://mill/pane.gdshader"); _skin.set_shader_parameter("view", _picture.get_texture()); _skin.set_shader_parameter("dots", Vector2(DOTS)); q.material = _skin; _glass.mesh = q; _glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glass.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _glass.visible = false
	add_child(_glass); _glass.transform = Transform3D(Basis(Vector3.UP, -PI / 2), at())
	_name.font = MillHud.BOLD; _name.font_size = 48; _name.pixel_size = 0.040 / 48.0; _name.outline_size = 14; _name.outline_modulate = Color(0.01, 0.015, 0.02); _name.shaded = false; _name.modulate = Color(0.75, 0.95, 1.0) * 1.3; _name.double_sided = false; _name.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; _name.position = Vector3(-SIZE.x * 0.5 + 0.055, -SIZE.y * 0.5 + 0.055, 0.004); _glass.add_child(_name)


static func at() -> Vector3: return MillFire.AT + PANE


## Every other droid there is anything to be seen by, as [name, what sort of eye, where that is].
func others() -> Array:
	var out: Array = []; if game.hauler.awake: out.append(["H-4", "hauler", game.hauler.model.head.global_transform.orthonormalized()])
	if game.sim.kettle.fellow.free and game.sim.kettle.fellow.home: out.append([MillFellowBody.NAME, "tending", game.plot.fellow.eye()])
	if game.net != null and not game.net.alone(): out.append(["M-%d" % (game.net.mate.who + 1), "mate", game.net.mate.eye()])
	return out


func lit() -> bool: return game.sim.live("strike") and not others().is_empty()
## Is there another to go on to?
func more() -> bool: return lit() and others().size() > 1


func next() -> void:
	var all := others(); if all.is_empty(): return
	_shown = all[(_on(all) + 1) % all.size()][0]; _wait = 0.0; game.air.at("click", at(), 0.5, 0.8)


func _on(all: Array) -> int:
	for k in all.size(): if all[k][0] == _shown: return k
	return 0


## Is anybody before it, looking its way?
func seen() -> bool:
	var to := at() - game.camera.global_position; return to.x > 0.0 and to.length() < NEAR and to.normalized().dot(-game.camera.global_basis.z) > 0.35 and not game.sighting


func show_as(dt: float) -> void:
	_glass.visible = lit() and MillFire.ROOM.has_point(game.camera.global_position); var looked := _glass.visible and seen(); game.view.watched = looked
	if not looked: return
	_wait -= dt; if _wait > 0.0: return
	var all := others(); var it: Array = all[_on(all)]; _shown = it[0]; var e: Dictionary = EYES[it[1]]; var eye: Transform3D = it[2]; eye.origin += eye.basis * (BEFORE[it[1]] as Vector3); var far := eye.origin.distance_to(at())
	_wait = 1.0 / float(e.rate); taken += 1; _name.text = "%s   %d m" % [_shown, roundi(far)]; _camera.fov = e.wide; _camera.global_transform = eye
	for what: String in ["grey", "bulge", "noise", "gain"]: _skin.set_shader_parameter(what, e[what])
	var b: Color = e.balance; _skin.set_shader_parameter("balance", Vector3(b.r, b.g, b.b)); _skin.set_shader_parameter("lost", clampf((far - CLEAN) / (FAR - CLEAN), 0.0, 1.0)); _skin.set_shader_parameter("beat", taken); _picture.render_target_update_mode = SubViewport.UPDATE_ONCE
