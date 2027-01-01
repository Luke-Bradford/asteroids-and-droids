class_name Fitted
extends RefCounted
## A place whose every piece has a skin of its own: the models, the pages tools/blender/bake.py wrote for them, and its lamps. It hands out
## pieces ready to stand, and burns or puts out all the light in the place at once, what comes straight from the lamps and what comes off
## the walls. What a thing is made of is in skins.json, which the baker reads too, so that the light it follows round is this room's.

const PAINTS := "res://halls/skins.json"
const GLOW := 16.0 ## of a lamp's own glass
## How much of a metal what lies under a paint is, where its skin does not say. All of one, and in a dim hall every chip is a black hole.
const CHIPPED := 0.4
## What the old paints of the halls made before there were skins are made of now. See Hall.dress.
const DRESS := "res://halls/dress.json"
## The baker counts light in watts and the game in what looks right. This is how much of the one makes the other, and how it is split
## between the lamps themselves and the light off the walls: measured on a white card on the floor of both.
const EXPOSED := 9.0
const FROM_LAMP := 0.55
const STAIR := 0.55
const FLAME := 2.0 ## of a fire worked out in the same watts as the lamps

static var _paints := {}
static var _dress := {}
## old paint -> skin, for the pieces of this set.
var _as := {}
var pieces := {}
var lit: Array = []
var lane := Vector2(0, 100)
## Where people went on the landing and the walks, door to stair and along: each from one place to another in the hall, (x, z, x, z).
const WAYS: Array[Vector4] = [Vector4(-9.0, 0.9, -12.2, 3.1), Vector4(-12.2, 3.1, -14.0, 5.9), Vector4(-14.0, 5.9, -14.0, 14.2), Vector4(-17.7, 3.1, 17.7, 3.1), Vector4(9.0, 0.9, 9.8, 3.1), Vector4(-17.7, 3.1, -17.7, 97.0), Vector4(17.7, 3.1, 17.7, 97.0)]
## How far a lamp throws, and past what distance one is not worth its shadow.
var reach := 16.0
var _on := {}
var _from := ""
var _made := {}
var _strips: Array = []
var _flames: Array = []
var _small: Array = []
var _lights: Array[Light3D] = []
var _probes: Array[ReflectionProbe] = []
var _stale := false
var _lamps := -1.0
var _air: Air
var _stair := -1.0
## Too big a place for light on pages: it is lit by the light in its air, and hangs its own lamps.
var _airy := false
## And of those, one whose air is its own and not the hall's it stands in.
var _alone := false
## The page of whatever of it stands in the room next door, and is lit from there.
var _lent := ""
## Nothing has burned in it for a hundred years and it is worked out for no lamp: all the light there is comes in with somebody.
var _dark := false
## The pages of whatever of it is outside, where no lamp and no air is: the sun lights it, and the planet.
var _out: Array = []
## All of it is out under the Parasol's shade, where the sun comes round: see kit/shaft.gdshaderinc.
var _shaft := false
## Or out at the Gate's ring, where the sun is all the light there is, and what the sun lies on: see kit/ring.gdshaderinc.
var _ring := false
var _second := STAIR
var _exposed := EXPOSED
## The sheet its paint and labels are cut from: its own, if tools/marks.py drew it one.
var _sheet := "res://assets/marks/marks.png"


## `name`: a folder in assets/models with <name>.glb, <name>.json and the pages in it. `folder`: if that is called something else.
func _init(name: String, folder := "") -> void:
	_from = "res://assets/models/%s/" % (folder if folder else name); _airy = folder != ""
	if ResourceLoader.exists("res://assets/marks/%s.png" % name): _sheet = "res://assets/marks/%s.png" % name
	if _dress.is_empty(): _dress = JSON.parse_string(FileAccess.get_file_as_string(DRESS))
	_as = table(name)
	if _paints.is_empty(): _paints = JSON.parse_string(FileAccess.get_file_as_string(PAINTS))
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_from + name + ".json")); _on = told.pieces; lit = told.lit; lane = Vector2(told.lane[0], told.lane[1]); reach = told.get("reach", reach); _exposed = EXPOSED * float(told.get("bright", 1.0)); _airy = _airy or told.has("airy"); _alone = told.has("airy"); _dark = told.has("dark"); _lent = told.get("lent", ""); _out = told.get("outside", []); _shaft = told.has("shaft"); _ring = told.has("ring"); if _alone: _second = FLAME
	var root := (load(_from + name + ".glb") as PackedScene).instantiate()
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false): pieces[String(m.name)] = m.mesh
	root.free()


## Has it been dressed yet? What has not wears its old paint.
static func made(name: String) -> bool: return ResourceLoader.exists("res://assets/models/%s_skins/%s.glb" % [name, name])


## What the old paints of one set of pieces are made of: the table everybody shares, then what its hall says, then what it says itself.
## Nothing at all for a paint is so too: it keeps it.
static func table(name: String) -> Dictionary:
	var all: Dictionary = (_dress["as"] as Dictionary).duplicate()
	for h: Dictionary in _dress.halls.values(): if name in h.sets: all.merge(h.get("as", {}), true)
	all.merge(_dress.places.get(name, {}).get("as", {}), true); return all


func put(piece: String, at := Vector3.ZERO, yaw := 0.0) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.name = piece; m.mesh = pieces[piece]; m.position = at; m.rotation_degrees.y = yaw; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for k in m.mesh.get_surface_count():
		var what := m.mesh.surface_get_material(k).resource_name; m.set_surface_override_material(k, of(what, _on[piece][0], _on[piece][1]))
	m.set_instance_shader_parameter("which", float(absi(hash(at)) % 97))
	return m


## What a surface of a piece that has been dressed is made of now, or null if that is still the hall's own business: lamps, and glass. What was
## modelled for these skins names them itself.
func clad(piece: String, what: String) -> Material:
	var now: String = what if what == "mark" or (_paints.has(what) and not _as.has(what) and not Hall.LAMPS.has(what)) else str(_as[what]) if _as.get(what) != null else ""
	return of(now, _on[piece][0], _on[piece][1]) if now != "" else null


## Is there such a skin?
func knows(what: String) -> bool: return _paints.has(what)


## One of its pieces, by another name as well.
func also(name: String, piece: String) -> void: pieces[name] = pieces[piece]; _on[name] = _on[piece]


func of(what: String, page: String, across: float) -> Material:
	var key := what + "/" + page
	if _made.has(key): return _made[key]
	var p: Dictionary = _paints[what]; var m: Material
	if what.ends_with("glass"):
		m = _shader("res://kit/%s.gdshader" % p.get("pane", "pane"), page); m.set_shader_parameter("age", Pages.read("res://assets/marks/age.png")); m.set_shader_parameter("marks", Pages.read(_from + page + "_marks.png")); m.set_shader_parameter("across", across); m.set_shader_parameter("dusty", p.get("dusty", 1.0))
		for part: String in p.get("with", {}): m.set_shader_parameter(part, Pages.read("res://assets/" + p.with[part]) if p.with[part] is String else p.with[part])
	elif what == "mark": m = _shader("res://kit/mark.gdshader", page); m.set_shader_parameter("sheet", Pages.read(_sheet))
	elif p.has("round"):
		m = ShaderMaterial.new(); m.shader = load("res://kit/porthole.gdshader"); m.set_shader_parameter("smoked", float(p.get("smoked", false))); m.set_meta("bright", 1.0 / GLOW); _flames.append(m)
	elif p.has("lamp"):
		if p.lamp in ["strip", "fire"]:
			m = ShaderMaterial.new(); m.shader = load("res://kit/tube.gdshader"); m.set_shader_parameter("colour", Vector3(p.colour[0], p.colour[1], p.colour[2])); m.set_shader_parameter("glow", 0.0); m.set_meta("bright", p.get("bright", 1.0)); (_strips if p.lamp == "strip" else _flames).append(m)
			if p.lamp == "fire": m.set_shader_parameter("glass", Vector3.ONE * 0.012)
		else:
			m = _shining(p)
			if p.lamp != "dead" and _alone: m.emission_enabled = false; _small.append(m)
	else:
		# Cloth has every crease of it on a page, where there is one.
		var creased: bool = p.has("cloth") and ResourceLoader.exists(_from + page + "_folds.png")
		m = _shader("res://kit/skin_%s.gdshader" % p.sewn if p.has("sewn") else "res://kit/skin_folds.gdshader" if creased else "res://kit/skin_curls.gdshader" if p.has("curls") else "res://kit/skin.gdshader", page); var dir := "res://assets/textures/%s/" % p.scan
		if creased: m.set_shader_parameter("folds", Pages.read(_from + page + "_folds.png")); m.set_shader_parameter("moves", int(p.cloth) == 2)
		for part: String in ["diff", "nor", "arm"]: m.set_shader_parameter(part, Pages.read(dir + part + ".jpg"))
		m.set_shader_parameter("age", Pages.read("res://assets/marks/age.png")); m.set_shader_parameter("marks", Pages.read(_from + page + "_marks.png")); m.set_shader_parameter("across", across); m.set_shader_parameter("lane", lane); m.set_shader_parameter("under_metal", 1.0 if p.has("metal") else 0.0 if p.has("under") else CHIPPED); m.set_shader_parameter("leathery", float(p.scan == "Plastic018B" and not creased))
		for part: String in ["colour", "under"]: if p.has(part): m.set_shader_parameter(part, Vector3(p[part][0], p[part][1], p[part][2]))
		for part: String in ["metres", "rough", "metal", "sheen", "bump", "grain", "wear", "chips", "dirt", "walked"] + (["bleaches"] if _shaft else []): if p.has(part): m.set_shader_parameter(part, p[part])
		if p.has("walked") and _from.ends_with("/landing/"): m.set_shader_parameter("footways", PackedVector4Array(WAYS)); m.set_shader_parameter("footways_many", WAYS.size())
		# And in the Pour, how much iron has settled on it.
		if p.get("sewn", "") == "cast" and ResourceLoader.exists(_from + page + "_bloom.png"): m.set_shader_parameter("bloom", Pages.read(_from + page + "_bloom.png")); m.set_shader_parameter("told", true)
		# What a skin with a shader of its own asks for besides: numbers, and pictures by where they are in assets.
		for part: String in p.get("with", {}): m.set_shader_parameter(part, Pages.read("res://assets/" + p.with[part]) if p.with[part] is String else p.with[part])
	_made[key] = m; return m


func _shader(path: String, page: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(path.replace(".gdshader", "_shaft.gdshader") if _shaft else path.replace(".gdshader", "_ring.gdshader") if _ring else path.replace(".gdshader", "_outside.gdshader") if page in _out else path)
	if _airy: m.set_shader_parameter("by_air", true); return m
	if _dark: return m
	for part: String in ["lamps", "stair"]: m.set_shader_parameter(part, Pages.read(_from + page + "_" + part + ".exr"))
	return m


static func _colour(p: Dictionary) -> Color: return Color(p.colour[0], p.colour[1], p.colour[2]).linear_to_srgb()


static func _shining(p: Dictionary) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); var c := _colour(p); m.roughness = 0.25; m.albedo_color = c if p.lamp == "dead" else Color(0.5, 0.5, 0.48)
	if p.lamp != "dead": m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = {"screen": 2.0, "lamp": 5.0, "small": 6.0}[p.lamp]
	return m


## Give a piece paint of its own, for what is to happen to it and to no other made like it.
func own(m: MeshInstance3D, what: Array[String]) -> Array[ShaderMaterial]:
	var all: Array[ShaderMaterial] = []
	for k in m.mesh.get_surface_count():
		if m.mesh.surface_get_material(k).resource_name not in what: continue
		var one: ShaderMaterial = m.get_surface_override_material(k).duplicate(); m.set_surface_override_material(k, one); _made["%s %d" % [m.get_instance_id(), k]] = one; all.append(one)
	return all


## Everything of it that is made here takes this: where light lies just now, for one.
func tell(what: String, value: Variant) -> void: for m: Material in _made.values(): if m is ShaderMaterial: m.set_shader_parameter(what, value)


## Hang the lamps that burn, and a mirror for every `each` metres of the place, under `into`, whose nought is the pieces' own and stands at `at` in the world.
## `eye`: how far to the side of the middle, up and along each mirror looks from. A mirror taken from inside a machine shows the machine's own skin to all the room.
func light_up(into: Node3D, room: AABB, at := Vector3.ZERO, each := 1000.0, eye := Vector3.ZERO) -> void:
	_air = Air.new(_from, at)
	if _alone: for key: String in _made: if _made[key] is ShaderMaterial and not _elsewhere(key.get_slice("/", 1)): _air.give(_made[key])
	for l: Array in lit:
		var a := AreaLight3D.new(); a.position = Vector3(l[0], l[1], l[2]); a.basis = Basis.looking_at(Vector3.DOWN, Vector3(l[3], l[4], l[5])); a.set("area_size", Vector2(0.07, l[6])); a.set("area_range", reach); a.set("area_attenuation", 1.0); a.set("area_normalize_energy", true)
		# Many small lamps: those far off are dropped, for each costs half a millisecond, and past a dozen or so their shadows push one another out and are drawn anew each frame.
		if reach < 16.0: a.distance_fade_enabled = true; a.distance_fade_begin = 24.0; a.distance_fade_length = 8.0; a.distance_fade_shadow = 12.0
		a.light_color = _colour(_paints[l[7] if l.size() > 7 else "strip"]); a.set_meta("gives", float(_paints[l[7] if l.size() > 7 else "strip"].get("gives", 1.0))); a.shadow_enabled = true; a.shadow_bias = 0.03; a.light_volumetric_fog_energy = 0.3; into.add_child(a); _lights.append(a)
	var many := maxi(1, roundi(room.size.z / each))
	for k in many:
		var p := ReflectionProbe.new(); p.size = Vector3(room.size.x, room.size.y, room.size.z / many); p.position = Vector3(room.get_center().x, room.get_center().y, room.position.z + p.size.z * (k + 0.5)); p.origin_offset = eye; p.box_projection = true; p.interior = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.update_mode = ReflectionProbe.UPDATE_ONCE; p.max_distance = 60.0; into.add_child(p); _probes.append(p)


func _elsewhere(page: String) -> bool: return page in _out or (page == _lent and _lent != "")


## Light it by the grid and not by its pages, to see how much is lost.
func by_air(yes: bool) -> void:
	for m: Material in _made.values(): if m is ShaderMaterial: m.set_shader_parameter("by_air", yes)


## Nobody is in it.
func leave() -> void: _air.leave()


## How brightly the lamps burn and how much of the garden's light gets down the stair, or of its own fire out of the windows, each 0 to 1.
func shine(lamps: float, stair: float) -> void:
	_air.shine(lamps * _exposed, stair * _second)
	if is_equal_approx(lamps, _lamps) and is_equal_approx(stair, _stair):
		if _stale: _stale = false; for p in _probes: p.update_mode = ReflectionProbe.UPDATE_ALWAYS; p.update_mode = ReflectionProbe.UPDATE_ONCE
		return
	_lamps = lamps; _stair = stair
	for m: Material in _made.values(): if m is ShaderMaterial: m.set_shader_parameter("lamps_on", lamps * _exposed); m.set_shader_parameter("stair_on", stair * _second)
	for m: ShaderMaterial in _strips: m.set_shader_parameter("glow", GLOW * lamps * float(m.get_meta("bright")))
	for m: ShaderMaterial in _flames: m.set_shader_parameter("glow", GLOW * stair * float(m.get_meta("bright")))
	for l in _lights: l.visible = lamps > 0.0; l.light_energy = lamps * _exposed * FROM_LAMP * float(l.get_meta("gives", 1.0))
	for m: StandardMaterial3D in _small: m.emission_enabled = lamps > 0.0
	_stale = true # a mirror is taken again when what it shows has stopped changing
