class_name Harrow
extends Node3D
## The ship herself from outside, 900 m of her, as she is seen from anywhere she takes you: one of her for each place that can see her.
## Her own space is the model's: bow at -z, the deck at +x. Made by tools/blender/harrow.py, painted by tools/harrow_skin.py.

const PATH := "res://assets/models/harrow/harrow.glb"
const SKIN := "res://assets/textures/harrow/"
## What the small pieces and the thin ones are called after, and how far off they are still drawn.
const SMALL := "Small"
const FINE := "Fine"
const SMALL_SEEN := 900.0
const FINE_SEEN := 650.0
## Bolts, dogs, grips and rails that hands go to: from further off than this they are less than a dot.
const REACH := "Reach"
const REACH_SEEN := 110.0
## The red lamps: on for a breath, out for three.
const SLOW := 4.2
## Paint, and what is under it: colour, how it shines, how much of it is metal, and what else is told to its shader.
const PAINTS := {
	"hull": [Color(0.150, 0.150, 0.143), 0.42, 0.0, {"under": Color(0.115, 0.048, 0.036)}],
	"works": [Color(0.245, 0.243, 0.225), 0.50, 0.0, {"under": Color(0.125, 0.057, 0.042), "aged": 1.0, "crumple": 2.0, "tilt": 0.075}],
	"crew": [Color(0.300, 0.289, 0.258), 0.40, 0.0, {"under": Color(0.15, 0.072, 0.052), "uneven": 0.9, "crumple": 1.4, "aged": 0.7, "tilt": 0.075, "rubs": 0.0}],
	# Plate that is drawn plate by plate and dished as it is (below() in tools/blender/harrow.py): no seams of the shader's own, only the frames behind it.
	"crewplate": [Color(0.290, 0.279, 0.248), 0.44, 0.0, {"under": Color(0.15, 0.072, 0.052), "plate": Vector2(300.0, 300.0), "seam": 0.002, "bow": 0.02, "cell": Vector2(2.5833, 2.8), "uneven": 1.1, "crumple": 3.0, "aged": 0.7, "tilt": 0.03, "rubs": 0.0, "metres": 2.6, "blotch": 0.10, "close": 1.0, "frames": 0.09}],
	"newplate": [Color(0.205, 0.206, 0.192), 0.46, 0.0, {"under": Color(0.125, 0.057, 0.042), "plate": Vector2(300.0, 300.0), "seam": 0.002, "bow": 0.02, "cell": Vector2(2.5833, 2.8), "uneven": 0.6, "crumple": 3.0, "tilt": 0.03, "rubs": 0.0, "metres": 2.6, "blotch": 0.10, "close": 1.0, "frames": 0.09}],
	# The welds between them, painted over with the rest, and cloth that has had hot pipes behind it since it was tied on.
	"bead": [Color(0.262, 0.250, 0.220), 0.50, 0.0, {"plate": Vector2(300.0, 300.0), "bow": 0.0, "ribs": 0.011}],
	"baked": [Color(0.400, 0.318, 0.190), 0.1, 0.0, {"plate": Vector2(1.6, 90.0), "seam": 0.10, "bow": 0.10, "cell": Vector2(1.6, 1.2)}],
	"post": [Color(0.300, 0.289, 0.258), 0.56, 0.0, {"under": Color(0.20, 0.115, 0.085), "plate": Vector2(60.0, 60.0), "bow": 0.0}],
	"lid": [Color(0.200, 0.198, 0.182), 0.36, 0.0, {"plate": Vector2(8.0, 2.6)}],
	"door": [Color(0.120, 0.125, 0.115), 0.4, 0.0, {"plate": Vector2(5.0, 2.0)}],
	"stores": [Color(0.235, 0.232, 0.215), 0.4, 0.0, {"plate": Vector2(5.4, 2.7)}],
	"guts": [Color(0.075, 0.072, 0.066), 0.3, 0.0, {"blotch": 0.2}],
	"inner": [Color(0.128, 0.122, 0.110), 0.3, 0.0, {"blotch": 0.2}],
	"bones": [Color(0.190, 0.115, 0.092), 0.3, 0.0, {"blotch": 0.2}],
	"edge": [Color(0.22, 0.20, 0.18), 0.4, 0.5, {"blotch": 0.2}],
	"steel": [Color(0.340, 0.335, 0.325), 0.58, 0.8, {"blotch": 0.2, "bow": 0.0}],
	"copper": [Color(0.360, 0.180, 0.100), 0.55, 0.8, {"blotch": 0.2, "bow": 0.0}],
	"signal": [Color(0.250, 0.055, 0.030), 0.42, 0.0, {}],
	"girder": [Color(0.185, 0.182, 0.170), 0.38, 0.0, {"plate": Vector2(9.0, 60.0), "bow": 0.0}],
	"frame": [Color(0.125, 0.126, 0.120), 0.4, 0.0, {}],
	"ochre": [Color(0.46, 0.27, 0.045), 0.42, 0.0, {"plate": Vector2(7.0, 3.0), "bow": 0.02}],
	"worn": [Color(0.200, 0.195, 0.185), 0.52, 0.55, {"blotch": 0.2, "peels": 0.0, "bow": 0.0}],
	"scoured": [Color(0.300, 0.290, 0.275), 0.55, 0.7, {"blotch": 0.2, "bow": 0.02}],
	"old": [Color(0.105, 0.108, 0.112), 0.5, 0.4, {"blotch": 0.2, "bow": 0.0}],
	"blank": [Color(0.180, 0.172, 0.160), 0.4, 0.1, {"plate": Vector2(3.0, 5.0)}],
	"coil": [Color(0.095, 0.084, 0.072), 0.5, 0.2, {"ribs": 0.42}],
	"bell": [Color(0.135, 0.120, 0.112), 0.55, 0.6, {"blotch": 0.2, "plate": Vector2(9.0, 80.0), "bow": 0.0, "ribs": 0.55}],
	"dark": [Color(0.012, 0.012, 0.012), 0.2, 0.0, {"bow": 0.0}],
	"glass": [Color(0.012, 0.014, 0.015), 0.9, 0.0, {"bow": 0.0, "seam": 0.0}],
	"dead": [Color(0.10, 0.10, 0.095), 0.7, 0.0, {}],
	"rubber": [Color(0.026, 0.026, 0.026), 0.2, 0.0, {"bow": 0.0, "seam": 0.0}],
	"rope": [Color(0.11, 0.10, 0.085), 0.2, 0.0, {"ribs": 0.12}],
	"pipe": [Color(0.230, 0.226, 0.210), 0.48, 0.1, {"plate": Vector2(11.0, 90.0), "bow": 0.0}],
	"lagging": [Color(0.420, 0.375, 0.290), 0.1, 0.0, {"plate": Vector2(1.6, 90.0), "seam": 0.10, "bow": 0.10, "cell": Vector2(1.6, 1.2)}],
	"ingot": [Color(0.33, 0.33, 0.33), 0.55, 0.8, {"plate": Vector2(4.4, 1.1), "seam": 0.10, "bow": 0.0}],
	"deck": [Color(0.080, 0.090, 0.082), 0.35, 0.1, {"plate": Vector2(6.0, 2.0)}],
	"grate": [Color(0.105, 0.105, 0.100), 0.4, 0.4, {}],
	"tread": [Color(0.040, 0.0385, 0.035), 0.42, 0.0, {}],
	"tread_dark": [Color(0.040, 0.0385, 0.035), 0.42, 0.0, {}],
	# From where she is seen whole her deck is one dark thing: worn plate, and open bars with the dark under them, come to the same.
	"tread@Deck": [Color(0.021, 0.020, 0.018), 0.3, 0.0, {"dusty": 0.12}],
	"tread_dark@Deck": [Color(0.021, 0.020, 0.018), 0.3, 0.0, {"dusty": 0.12}],
	"grate@Deck": [Color(0.034, 0.033, 0.030), 0.2, 0.0, {"dusty": 0.12}],
	"rail": [Color(0.33, 0.31, 0.26), 0.4, 0.0, {}],
	"blanket": [Color(0.560, 0.495, 0.375), 0.12, 0.0, {"plate": Vector2(2.6, 3.45), "seam": 0.12, "cell": Vector2(2.6, 3.45), "bow": 0.26, "torn": 1.0, "crumple": 6.0, "uneven": 0.7}],
	"cloth": [Color(0.480, 0.430, 0.330), 0.1, 0.0, {"peels": 0.0, "rubs": 0.0, "plate": Vector2(17.5, 3.1), "seam": 0.09, "cell": Vector2(3.0, 3.1), "bow": 0.12, "crumple": 6.0, "through": Color(0.055, 0.042, 0.026)}],
	"leaf": [Color(0.020, 0.020, 0.021), 0.28, 0.0, {"peels": 0.0, "rubs": 0.0, "ribs": 0.36, "plate": Vector2(30.0, 40.0), "bow": 0.05, "cell": Vector2(4.0, 4.0)}],
	"leaf_dead": [Color(0.115, 0.108, 0.098), 0.1, 0.0, {"peels": 0.0, "rubs": 0.0, "ribs": 0.36, "plate": Vector2(30.0, 40.0), "bow": 0.05, "cell": Vector2(4.0, 4.0)}],
	"leaf_other": [Color(0.040, 0.040, 0.037), 0.3, 0.0, {"peels": 0.0, "rubs": 0.0, "ribs": 0.8, "plate": Vector2(30.0, 40.0), "bow": 0.05}],
}
const GLINTS := {"glint": [Color(1.0, 0.80, 0.56), 1.5], "glint_window": [Color(1.0, 0.7, 0.4), 1.0], "glint_red": [Color(1.0, 0.07, 0.025), 2.4]}
const TELLS: Array[String] = ["power", "home", "red"]

static var _pieces: Array[Mesh] = []
static var _names: Array[String] = []

## One of each skin, told again to every surface that has it.
var _skins := {}
## What makes no room for finer things: her lamps over the deck, that whoever stands there sees too. What makes room as high as it goes: the
## wall there, made of the same pieces as the finer one. And the machines on the deck, that are taken off where the true ones stand.
const STAYS := "Stay"
const WALL := "Deck"
const KIT := "Kit"
var _lit := true
var _powered := true
var _room := -1.0
var _age := 0.0


func _init(lit := true, powered := true) -> void:
	_lit = lit; _powered = powered; name = "FarShip"
	if _pieces.is_empty():
		var from := (load(PATH) as PackedScene).instantiate()
		for n in from.find_children("*", "MeshInstance3D", true, false): _pieces.append((n as MeshInstance3D).mesh); _names.append(String(n.name))
		from.free()
	for k in _pieces.size(): _piece(_names[k], _pieces[k])
	_tell("home", 1.0 if lit else 0.0); _tell("power", 1.0 if powered else 0.0)


func _piece(what: String, mesh: Mesh) -> void:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.name = what; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var kind := SMALL if what.ends_with(SMALL) else FINE if what.ends_with(FINE) else ""
	var where := STAYS if what.begins_with(STAYS) else WALL if what.begins_with(WALL) or what.begins_with(KIT) else ""
	for k in mesh.get_surface_count(): m.set_surface_override_material(k, _skin(mesh.surface_get_material(k).resource_name, kind, where))
	if kind != "": m.visibility_range_end = SMALL_SEEN if kind == SMALL else FINE_SEEN; m.visibility_range_end_margin = 20.0
	if what.begins_with(REACH): m.visibility_range_end = REACH_SEEN; m.visibility_range_end_margin = 8.0
	if what.begins_with("Glint"): m.extra_cull_margin = 40.0
	add_child(m)


func _skin(what: String, kind: String, where := "") -> Material:
	var key := "%s%s@%s" % [what, kind, where]; if _skins.has(key): return _skins[key]
	var m := ShaderMaterial.new(); _skins[key] = m
	if GLINTS.has(what): m.shader = load("res://kit/harrow_glint.gdshader"); m.set_shader_parameter("colour", GLINTS[what][0]); m.set_shader_parameter("strong", GLINTS[what][1]); m.set_meta("strong", GLINTS[what][1]); return m
	if what == "window": m.shader = load("res://kit/harrow_window.gdshader"); m.set_shader_parameter("grime", Hall._dirt()); return m
	if what in ["lamp", "red"]:
		var l := StandardMaterial3D.new(); l.albedo_color = Color(0.3, 0.3, 0.28); l.emission_enabled = true; l.emission = GLINTS.glint_red[0] if what == "red" else GLINTS.glint[0]; l.emission_energy_multiplier = 9.0; _skins[key] = l; return l
	var set := func(p: String, v: Variant) -> void: m.set_shader_parameter(p, v)
	if what == "marks": m.shader = load("res://kit/harrow_marks.gdshader"); set.call("marks", load(SKIN + "marks.png")); set.call("paint", Color(0.72, 0.685, 0.60)); return m
	var s: Array = PAINTS.get(what + "@" + where, PAINTS[what]); m.shader = load("res://kit/harrow%s.gdshader" % ({"": "", SMALL: "_small", FINE: "_fine"}[kind]))
	# The colours above are as light has them, not as a screen does.
	set.call("paint", (s[0] as Color).linear_to_srgb()); set.call("gloss", s[1]); set.call("metal", s[2])
	if kind != FINE:
		set.call("scan", load(SKIN + "scan.jpg")); set.call("nor", load("res://assets/textures/blue_metal_plate/nor.jpg")); set.call("grime", Hall._dirt())
		if kind == "": set.call("page", Pages.read(SKIN + "page.webp")); set.call("lamplight", Pages.read(SKIN + "light.webp"))
		for p: String in s[3]: set.call(p, (s[3][p] as Color).linear_to_srgb() if s[3][p] is Color else s[3][p])
	return m


func _tell(what: String, much: Variant, where := "*") -> void: for k: String in _skins: if _skins[k] is ShaderMaterial and not k.begins_with("glint") and (where == "*" or k.ends_with("@" + where)): (_skins[k] as ShaderMaterial).set_shader_parameter(what, much)


## Where the deck is, and the wall behind it: what stands there is made finer, by others, for whoever is close enough to touch it.
const DECK := {"room_x": 45.7, "room_z": Vector2(-92, 20), "room_y": Vector2(4, 30), "room_top": 25.0}
func make_room(much: float) -> void:
	if is_equal_approx(much, _room): return
	if _room < 0.0:
		for p: String in DECK: _tell(p, DECK[p], ""); _tell(p, DECK[p], WALL)
		_tell("room_y", Vector2(0, 31), WALL); _tell("room_top", 31.0, WALL)
	_room = much; _tell("room_much", much)


## Where the machines on her deck stand themselves.
func bare_deck() -> void: for m in get_children(): if String(m.name).begins_with(KIT): (m as Node3D).visible = false


## Somebody is at home behind her windows, or nobody is.
func lit(on: bool) -> void: if on != _lit: _lit = on; _tell("home", 1.0 if on else 0.0)


func _process(dt: float) -> void:
	_age = fmod(_age + dt, SLOW); var u := _age / SLOW; var red := smoothstep(0.0, 0.08, u) * smoothstep(0.42, 0.14, u); _tell("red", red); (_skins["glint_red@"] as ShaderMaterial).set_shader_parameter("strong", GLINTS.glint_red[1] * maxf(red, 0.02))
	for k: String in ["red@", "red" + SMALL + "@"]: if _skins.has(k): (_skins[k] as StandardMaterial3D).emission_energy_multiplier = 9.0 * maxf(red, 0.01)
