class_name Fitted
extends RefCounted
## A place whose every piece has a skin of its own: the models, the pages tools/blender/bake.py wrote for them, and its lamps. It hands out
## pieces ready to stand, and burns or puts out all the light in the place at once, what comes straight from the lamps and what comes off
## the walls. What a thing is made of is in skins.json, which the baker reads too, so that the light it follows round is this room's.

const PAINTS := "res://halls/skins.json"
## The baker counts light in watts and the game in what looks right. This is how much of the one makes the other, and how it is split
## between the lamps themselves and the light off the walls: measured on a white card on the floor of both.
const EXPOSED := 9.0
const FROM_LAMP := 0.55
const STAIR := 0.55
## The page whose light stands for the whole room's.
const BROAD := "walls"

static var _paints := {}
var pieces := {}
var lit: Array = []
var lane := Vector2(0, 100)
var _on := {}
var _from := ""
var _made := {}
var _strips: Array = []
var _lights: Array[Light3D] = []
var _probe: ReflectionProbe
var _lamps := -1.0
var _air: Array[Color] = []
var _stair := -1.0


## `name`: a folder in assets/models with <name>.glb, <name>.json and the pages in it.
func _init(name: String) -> void:
	_from = "res://assets/models/%s/" % name
	if _paints.is_empty(): _paints = JSON.parse_string(FileAccess.get_file_as_string(PAINTS))
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_from + name + ".json")); _on = told.pieces; lit = told.lit; lane = Vector2(told.lane[0], told.lane[1])
	var root := (load(_from + name + ".glb") as PackedScene).instantiate()
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false): pieces[String(m.name)] = m.mesh
	root.free()


func put(piece: String, at := Vector3.ZERO, yaw := 0.0) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.name = piece; m.mesh = pieces[piece]; m.position = at; m.rotation_degrees.y = yaw; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for k in m.mesh.get_surface_count():
		var what := m.mesh.surface_get_material(k).resource_name; m.set_surface_override_material(k, of(what, _on[piece][0], _on[piece][1]))
	return m


func of(what: String, page: String, across: float) -> Material:
	var key := what + "/" + page
	if _made.has(key): return _made[key]
	var p: Dictionary = _paints[what]; var m: Material
	if what == "glass": m = Hall.glass()
	elif what == "mark": m = _shader("res://kit/mark.gdshader", page); m.set_shader_parameter("sheet", load("res://assets/marks/marks.png"))
	elif p.has("lamp"):
		m = _shining(p)
		if p.lamp == "strip": _strips.append(m)
	else:
		m = _shader("res://kit/skin.gdshader", page); var dir := "res://assets/textures/%s/" % p.scan
		for part: String in ["diff", "nor", "arm"]: m.set_shader_parameter(part, load(dir + part + ".jpg"))
		m.set_shader_parameter("age", load("res://assets/marks/age.png")); m.set_shader_parameter("marks", load(_from + page + "_marks.png")); m.set_shader_parameter("across", across); m.set_shader_parameter("lane", lane); m.set_shader_parameter("under_metal", 0.0 if p.has("under") and not p.has("metal") else 1.0)
		for part: String in ["colour", "under"]: if p.has(part): m.set_shader_parameter(part, Vector3(p[part][0], p[part][1], p[part][2]))
		for part: String in ["metres", "rough", "metal", "bump", "grain", "wear", "chips", "dirt", "walked"]: if p.has(part): m.set_shader_parameter(part, p[part])
	_made[key] = m; return m


func _shader(path: String, page: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(path)
	for part: String in ["lamps", "stair"]: m.set_shader_parameter(part, load(_from + page + "_" + part + ".exr"))
	return m


static func _colour(p: Dictionary) -> Color: return Color(p.colour[0], p.colour[1], p.colour[2]).linear_to_srgb()


static func _shining(p: Dictionary) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); var c := _colour(p); m.roughness = 0.25; m.albedo_color = c if p.lamp == "dead" else Color(0.5, 0.5, 0.48)
	if p.lamp != "dead": m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = {"strip": 16.0, "screen": 2.0, "lamp": 5.0, "small": 6.0}[p.lamp]
	return m


## Hang the lamps that burn, and one mirror for the whole place, under `into`, whose nought is the pieces' own.
func light_up(into: Node3D, room: AABB) -> void:
	for l: Array in lit:
		var a := AreaLight3D.new(); a.position = Vector3(l[0], l[1], l[2]); a.basis = Basis.looking_at(Vector3.DOWN, Vector3(l[3], l[4], l[5])); a.set("area_size", Vector2(0.07, l[6])); a.set("area_range", 16.0); a.set("area_attenuation", 1.0); a.set("area_normalize_energy", true)
		a.light_color = _colour(_paints.strip); a.shadow_enabled = true; a.shadow_bias = 0.03; a.light_volumetric_fog_energy = 0.3; into.add_child(a); _lights.append(a)
	_probe = ReflectionProbe.new(); _probe.position = room.get_center(); _probe.size = room.size; _probe.box_projection = true; _probe.interior = true; _probe.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; _probe.update_mode = ReflectionProbe.UPDATE_ONCE; _probe.max_distance = 60.0; into.add_child(_probe)


## What light there is in the middle of the room off its walls, for whatever moves about in it and has no page: its colour, as bright as it is.
func about() -> Color:
	if _air.is_empty():
		for what: String in ["lamps", "stair"]:
			var img := (load(_from + BROAD + "_" + what + ".exr") as Texture2D).get_image(); if img.is_compressed(): img.decompress()
			img.resize(64, 64, Image.INTERPOLATE_BILINEAR); var sum := Color(0, 0, 0); var n := 0
			for y in 64:
				for x in 64:
					var c := img.get_pixel(x, y); if c.r > 0.0001: sum += c; n += 1
			_air.append(sum / maxf(n, 1))
	return _air[0] * maxf(_lamps, 0.0) * EXPOSED + _air[1] * maxf(_stair, 0.0) * STAIR


## How brightly the lamps burn and how much of the garden's light gets down the stair, each 0 to 1.
func shine(lamps: float, stair: float) -> void:
	if is_equal_approx(lamps, _lamps) and is_equal_approx(stair, _stair): return
	_lamps = lamps; _stair = stair
	for m: Material in _made.values(): if m is ShaderMaterial: m.set_shader_parameter("lamps_on", lamps * EXPOSED); m.set_shader_parameter("stair_on", stair * STAIR)
	for m: StandardMaterial3D in _strips: m.emission_enabled = lamps > 0.0; m.emission_energy_multiplier = 16.0 * lamps
	for l in _lights: l.visible = lamps > 0.0; l.light_energy = lamps * EXPOSED * FROM_LAMP
	if _probe: _probe.update_mode = ReflectionProbe.UPDATE_ALWAYS; _probe.update_mode = ReflectionProbe.UPDATE_ONCE
