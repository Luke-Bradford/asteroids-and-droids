class_name TomCoat
extends Node3D
## Long Tom from outside: what lies over the bays one climbs about in, the furnace house, the old dock, the wings and the torn end. Told from the
## still point, so it hangs at nought. Made by tools/blender/tom.py. There is one for the ship to see and one for whoever is aboard, never both at once.

const PATH := "res://assets/models/tom/tom.glb"
const FROM := "res://assets/textures/harrow/"
## The one lamp left on it: where, and its colour. It has cells of its own, for the sun goes over them once in every turn.
const LAMP := Vector3(11.0, -138.4, 0.0)
const GLOW := Color(1.0, 0.42, 0.14)
## Where the planet's face is, as the ship has it (kit/harrow_near.gdshaderinc).
const FILL := Vector3(0.90, -0.30, 0.10)
## What throws a shadow on the rest of it, each a middle and half its size.
const BOXES: Array = [[Vector3(0, -57, 0), Vector3(4.3, 51, 4.3)], [Vector3(0, -118, 0), Vector3(20.5, 8.3, 14.5)], [Vector3(-6, -113, 29.0), Vector3(0.05, 11.6, 11.0)], [Vector3(-6, -119, -29.0), Vector3(0.05, 5.6, 11.0)], [Vector3(-6, -107, -24.0), Vector3(0.05, 5.6, 6.2)],
	[Vector3(14.6, -130.4, 0), Vector3(2.7, 2.7, 8.0)], [Vector3(-13.6, -130.6, 0), Vector3(5.0, 1.6, 8.6)], [Vector3(0, -106, 0), Vector3(4.4, 3.0, 4.4)], [Vector3(13.8, -107.6, -1.2), Vector3(2.5, 1.4, 2.5)], [Vector3(-4.35, 0, 0), Vector3(0.12, 6.0, 4.0)], [Vector3(4.35, 0, 0), Vector3(0.12, 6.0, 4.0)], [Vector3(0, -24, 0), Vector3(2.3, 2.3, 8.2)]]
## The same for the homes, that are too far off to be shaded by any of that: their rooms, the water over them, and their two keels.
const HOMES: Array = [[Vector3(-1.2, 229.7, 0), Vector3(16.6, 2.55, 7.95)], [Vector3(9.6, 225.45, -5.3), Vector3(4.6, 1.2, 1.15)], [Vector3(9.6, 225.45, 0), Vector3(4.6, 1.2, 1.15)], [Vector3(9.6, 225.45, 5.3), Vector3(4.6, 1.2, 1.15)], [Vector3(-11.0, 225.45, -5.3), Vector3(4.6, 1.2, 1.15)],
	[Vector3(-11.0, 225.45, 0), Vector3(4.6, 1.2, 1.15)], [Vector3(-11.0, 225.45, 5.3), Vector3(4.6, 1.2, 1.15)], [Vector3(-1.2, 232.95, 4.9), Vector3(16.0, 0.42, 0.18)], [Vector3(-1.2, 232.95, -4.9), Vector3(16.0, 0.42, 0.18)]]
## What lies on the outside is lit by what is outside. The lamps within throw no shadows, and would shine through the plate on to it.
const OUTSIDE := 1 << 14
## How far off what is thin, and what is small, is still drawn.
const FINE_SEEN := 620.0
const SMALL_SEEN := 1300.0
## Colour as light has it, gloss, metal, and what else its shader is told.
const PAINTS := {
	"works": [Color(0.300, 0.294, 0.270), 0.42, 0.0, {"pits": 0.5, "peels": 0.8, "dark": 0.62}],
	"crew": [Color(0.330, 0.320, 0.289), 0.40, 0.0, {"pits": 0.5, "peels": 0.7, "dark": 0.66, "plate": Vector2(6.0, 2.5), "cell": Vector2(0.75, 2.5)}],
	"shell": [Color(0.290, 0.283, 0.258), 0.40, 0.0, {"pits": 0.5, "peels": 0.35, "uneven": 0.22, "tilt": 0.012, "bow": 0.03, "dark": 0.62, "plate": Vector2(3.1, 2.5), "cell": Vector2(0.75, 2.5)}],
	"torn": [Color(0.128, 0.124, 0.114), 0.42, 0.3, {"plate": Vector2(1.9, 1.45), "seam": 0.035, "cell": Vector2(0.48, 1.45), "bow": 0.13, "frames": 0.5, "tilt": 0.10, "blotch": 0.28, "dark": 0.6}],
	"post": [Color(0.128, 0.128, 0.122), 0.46, 0.0, {"plate": Vector2(12.0, 60.0), "bow": 0.0, "frames": 0.0, "peels": 0.7}],
	"girder": [Color(0.112, 0.111, 0.104), 0.40, 0.0, {"plate": Vector2.ZERO, "peels": 0.6}],
	"frame": [Color(0.070, 0.071, 0.068), 0.42, 0.0, {"plate": Vector2.ZERO}],
	"lid": [Color(0.215, 0.212, 0.197), 0.40, 0.0, {"dark": 0.70, "plate": Vector2(6.0, 2.6), "cell": Vector2(0.75, 2.6), "peels": 0.6}],
	"door": [Color(0.120, 0.125, 0.115), 0.42, 0.0, {"plate": Vector2.ZERO}],
	"stores": [Color(0.175, 0.176, 0.165), 0.40, 0.0, {"plate": Vector2.ZERO, "peels": 0.5}],
	"scoured": [Color(0.262, 0.250, 0.234), 0.55, 0.65, {"plate": Vector2(2.6, 2.6), "cell": Vector2(1.3, 2.6), "scoured": 1.0, "tilt": 0.09, "seam": 0.07, "blotch": 0.18, "uneven": 1.0}],
	"worn": [Color(0.200, 0.195, 0.185), 0.52, 0.55, {"plate": Vector2.ZERO, "blotch": 0.2}],
	"old": [Color(0.105, 0.104, 0.102), 0.45, 0.4, {"plate": Vector2.ZERO, "blotch": 0.2}],
	"steel": [Color(0.340, 0.335, 0.325), 0.58, 0.8, {"plate": Vector2.ZERO, "blotch": 0.2}],
	"edge": [Color(0.300, 0.292, 0.278), 0.50, 0.7, {"plate": Vector2.ZERO, "blotch": 0.2}],
	"ingot": [Color(0.330, 0.328, 0.322), 0.55, 0.8, {"plate": Vector2.ZERO, "blotch": 0.22}],
	"bell": [Color(0.135, 0.120, 0.112), 0.55, 0.6, {"plate": Vector2.ZERO}],
	"pipe": [Color(0.230, 0.226, 0.210), 0.48, 0.1, {"plate": Vector2.ZERO}],
	"leaf": [Color(0.270, 0.264, 0.243), 0.34, 0.0, {"pits": 1.0, "uneven": 1.6, "dark": 0.75, "plate": Vector2(60.0, 60.0), "bow": 0.0, "frames": 0.0, "seam": 0.0, "ribs": 0.436, "mapped": 0.0, "tilt": 0.02, "peels": 0.30, "under": Color(0.24, 0.335, 0.325)}],
	"lagging": [Color(0.370, 0.326, 0.245), 0.12, 0.0, {"plate": Vector2(1.5, 3.4), "seam": 0.09, "bow": 0.10, "cell": Vector2(1.5, 1.2), "frames": 0.1}],
	"ochre": [Color(0.420, 0.250, 0.050), 0.40, 0.0, {"plate": Vector2.ZERO, "peels": 1.0}],
	"grate": [Color(0.085, 0.085, 0.080), 0.35, 0.3, {"plate": Vector2(1.0, 0.25), "seam": 0.05, "bow": 0.0, "frames": 0.0, "tilt": 0.02}],
	"guts": [Color(0.060, 0.058, 0.053), 0.3, 0.0, {"plate": Vector2.ZERO}],
	"inner": [Color(0.120, 0.115, 0.104), 0.3, 0.0, {"plate": Vector2.ZERO}],
	"deck": [Color(0.090, 0.092, 0.086), 0.35, 0.1, {"plate": Vector2.ZERO}],
	"rubber": [Color(0.026, 0.026, 0.026), 0.25, 0.0, {"plate": Vector2.ZERO}],
	"rope": [Color(0.200, 0.192, 0.175), 0.3, 0.2, {"plate": Vector2.ZERO}],
	"strand": [Color(0.360, 0.350, 0.325), 0.3, 0.3, {"plate": Vector2.ZERO}],
	"rail": [Color(0.330, 0.310, 0.260), 0.4, 0.0, {"plate": Vector2.ZERO}],
	"glass": [Color(0.012, 0.014, 0.015), 0.9, 0.0, {"plate": Vector2.ZERO}],
	"dead": [Color(0.100, 0.100, 0.095), 0.7, 0.0, {"plate": Vector2.ZERO}],
	"cells": [Color(0.014, 0.018, 0.036), 0.80, 0.2, {"plate": Vector2(0.44, 0.44), "seam": 0.02, "bow": 0.0, "frames": 0.0, "tilt": 0.03}],
	"paint": [Color(0.045, 0.047, 0.047), 0.35, 0.0, {"plate": Vector2.ZERO, "peels": 0.75, "under": Color(0.26, 0.255, 0.235)}],
}
static var _skins := {}
static var _pieces: Array = []
var _far: Array[MeshInstance3D] = []
var _ropes: MeshInstance3D
var _dark: MeshInstance3D


func _init() -> void:
	name = "TomCoat"
	if _pieces.is_empty():
		var from := (load(PATH) as PackedScene).instantiate()
		for n: MeshInstance3D in from.find_children("*", "MeshInstance3D", true, false): _pieces.append([String(n.name), n.mesh])
		from.free()
	for p: Array in _pieces:
		var m := MeshInstance3D.new(); m.name = p[0]; m.mesh = p[1]; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = OUTSIDE; var fine: bool = m.name.contains("Fine"); var small: bool = m.name.contains("Small"); var home: bool = m.name.contains("Home") or m.name.contains("Lived")
		for k in m.mesh.get_surface_count(): m.set_surface_override_material(k, _skin(m.mesh.surface_get_material(k).resource_name, fine, home))
		if fine or m.name.contains("Signs"): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if (fine or small) and not m.name.contains("Ropes"): m.visibility_range_end = FINE_SEEN if fine else SMALL_SEEN; m.visibility_range_end_margin = 20.0
		if m.name.contains("Ropes"): _ropes = m; m.visible = false
		if m.name.contains("Lived"): _dark = m
		if m.name.contains("Far"): _far.append(m); m.visible = false
		add_child(m)


static func _skin(what: String, fine: bool, home: bool) -> Material:
	var key := what + ("*" if fine else "") + ("^" if home else ""); if _skins.has(key): return _skins[key]
	if what == "lantern":
		var l := StandardMaterial3D.new(); l.albedo_color = Color(0.4, 0.2, 0.08); l.emission_enabled = true; l.emission = GLOW; l.emission_energy_multiplier = 7.0; _skins[key] = l; return l
	var m := ShaderMaterial.new(); m.shader = load("res://kit/tom%s.gdshader" % ("_fine" if fine else "")); var s: Array = PAINTS[what]; _skins[key] = m
	# The colours above are as light has them, not as a screen does.
	m.set_shader_parameter("paint", (s[0] as Color).linear_to_srgb()); m.set_shader_parameter("gloss", s[1]); m.set_shader_parameter("metal", s[2]); m.set_shader_parameter("lamp_at", LAMP)
	var boxes: Array = (HOMES if home else BOXES).duplicate(); while boxes.size() < BOXES.size(): boxes.append([Vector3.ZERO, Vector3.ZERO])
	m.set_shader_parameter("box_at", PackedVector3Array(boxes.map(func(b: Array) -> Vector3: return b[0]))); m.set_shader_parameter("box_half", PackedVector3Array(boxes.map(func(b: Array) -> Vector3: return b[1])))
	if not fine:
		m.set_shader_parameter("scan", load(FROM + "scan.jpg")); m.set_shader_parameter("nor", load("res://assets/textures/blue_metal_plate/nor.jpg")); m.set_shader_parameter("grime", Hall._dirt())
		for p: String in s[3]: m.set_shader_parameter(p, (s[3][p] as Color).linear_to_srgb() if s[3][p] is Color else s[3][p])
	return m


## The bays themselves are not drawn, so what is seen in at the windows is this one's own.
func alone(yes: bool) -> void: for m in _far: m.visible = yes
## Whoever is at the homes looks in at the rooms themselves.
func lived(yes: bool) -> void: _dark.visible = not yes
## No lamp hung under `from` reaches it, but for those in `but`, which hang outside.
static func shut_out(from: Node, but: Array) -> void: for l: Light3D in from.find_children("*", "Light3D", true, false): if l not in but: l.light_cull_mask &= ~OUTSIDE
## And its ropes, no thinner than can be drawn.
func strung(yes: bool) -> void: _ropes.visible = yes


## Each drawn frame: where the sun is and where the planet is, as told from the world this stands in.
func lit(sun: Vector3, planet: Vector3) -> void:
	var back := global_basis.orthonormalized().inverse(); var s := back * sun; var p := back * planet
	for m: Material in _skins.values(): if m is ShaderMaterial: m.set_shader_parameter("to_sun", s); m.set_shader_parameter("fill_from", p)
