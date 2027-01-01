class_name Hall
extends Node3D
## What every hall is made with: paint, lamps, pieces from Blender, bounce light and air.

## Layers of a deck that has mirrors of its own (MillHall.probes), instead of the first: whatever falls on a floor, a shade or a stain, falls on these too.
const UNDERFOOT := 0b11110

const PAINTS := {
	# colour, metres of scan, gloss, metal, bump, chips, worn, dirt, scan
	"liner": [Color(0.43, 0.43, 0.4), 3.6, 0.42, 0.0, 0.5, 0.02, 0.0, 0.42, "blue_metal_plate"],
	"liner_dark": [Color(0.32, 0.345, 0.345), 3.6, 0.40, 0.0, 0.5, 0.05, 0.0, 0.8, "blue_metal_plate"],
	"frame": [Color(0.17, 0.205, 0.23), 1.8, 0.45, 0.0, 0.5, 0.12, 0.0, 0.7, "green_metal_rust"],
	"accent": [Color(0.36, 0.175, 0.062), 1.6, 0.45, 0.0, 0.5, 0.2, 0.0, 0.7, "green_metal_rust"],
	"drum": [Color(0.335, 0.15, 0.058), 3.0, 0.40, 0.0, 0.7, 0.25, 0.0, 0.8, "green_metal_rust"],
	"drum_dark": [Color(0.2, 0.095, 0.045), 2.0, 0.40, 0.0, 0.6, 0.25, 0.0, 0.7, "green_metal_rust"],
	"grinder": [Color(0.5, 0.375, 0.105), 1.6, 0.42, 0.0, 0.6, 0.4, 0.0, 0.8, "green_metal_rust"],
	"motor": [Color(0.08, 0.118, 0.118), 1.4, 0.5, 0.0, 0.5, 0.1, 0.0, 0.7, "green_metal_rust"],
	"pipe": [Color(0.38, 0.395, 0.39), 1.4, 0.5, 0.0, 0.4, 0.35, 0.0, 0.8, "green_metal_rust"],
	"steel": [Color(0.42, 0.42, 0.42), 1.1, 0.55, 0.85, 0.5, 0.2, 0.0, 0.6, "rusty_metal_02"],
	"edge": [Color(0.45, 0.45, 0.44), 1.1, 0.5, 0.3, 0.3, 0.6, 0.85, 0.5, "rusty_metal_02"],
	"deck": [Color(0.25, 0.26, 0.265), 1.4, 0.50, 0.55, 1.0, -0.6, 0.0, 0.4, "metal_plate"],
	"plinth": [Color(0.46, 0.45, 0.42), 2.4, 0.2, 0.0, 0.8, 0.0, 0.0, 0.9, "concrete_floor_painted"],
	"line": [Color(0.43, 0.32, 0.105), 1.4, 0.3, 0.0, 0.6, 0.3, 0.0, 0.8, "green_metal_rust"],
	"rubber": [Color(0.045, 0.045, 0.048), 0.8, 0.2, 0.0, 0.35, -1.0, 0.0, 0.7, "rubber_tiles"],
	# A floor nobody drove on: painted, and worn dull down the middle by boots. And black fibre wound in resin, that has never met the air.
	"sole": [Color(0.155, 0.165, 0.172), 3.4, 0.34, 0.0, 0.5, -1.0, 0.0, 0.3, "concrete_floor_painted"],
	"fibre": [Color(0.012, 0.013, 0.015), 0.6, 0.86, 0.0, 0.05, -1.0, 0.0, 0.0, "rubber_tiles"],
	# The great magnets' own case, wound and baked black. What a fire did to a thing. And a child's paper and wax.
	"coil": [Color(0.048, 0.051, 0.056), 1.5, 0.50, 0.0, 0.35, -1.0, 0.0, 0.45, "blue_metal_plate"],
	"burnt": [Color(0.011, 0.010, 0.009), 0.4, 0.04, 0.0, 1.4, -1.0, 0.0, 0.0, "rock_boulder_cracked"],
	"paper": [Color(0.66, 0.64, 0.57), 0.5, 0.03, 0.0, 0.25, -1.0, 0.0, 0.5, "fabric_leather_02"],
	"crayon": [Color(0.035, 0.05, 0.16), 0.2, 0.35, 0.0, 0.8, -1.0, 0.0, 0.0, "fabric_leather_02"],
	"rubble": [Color(0.17, 0.155, 0.14), 0.8, 0.10, 0.0, 1.4, -1.0, 0.0, 0.1, "rock_boulder_cracked"],
	"ore": [Color(0.150, 0.142, 0.135), 0.9, 0.12, 0.25, 1.4, -1.0, 0.0, 0.2, "rock_boulder_cracked"],
	"dust": [Color(0.205, 0.190, 0.175), 1.2, 0.02, 0.0, 1.6, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"red": [Color(0.255, 0.032, 0.024), 0.5, 0.6, 0.0, 0.2, 0.0, 0.0, 0.3, "green_metal_rust"],
	"ceramic": [Color(0.5, 0.485, 0.445), 2.6, 0.66, 0.0, 0.12, -0.05, 0.0, 0.62, "green_metal_rust"],
	"tan": [Color(0.235, 0.212, 0.172), 2.6, 0.70, 0.0, 0.12, -0.05, 0.0, 0.62, "green_metal_rust"],
	"tan_pale": [Color(0.285, 0.262, 0.215), 2.6, 0.70, 0.0, 0.12, -0.05, 0.0, 0.62, "green_metal_rust"],
	"bronze": [Color(0.20, 0.17, 0.14), 1.2, 0.65, 0.8, 0.2, -0.2, 0.0, 0.5, "green_metal_rust"],
	"stone": [Color(0.44, 0.43, 0.41), 3.0, 0.80, 0.0, 0.10, -1.0, 0.0, 0.5, "concrete_floor_painted"],
	"pad": [Color(0.50, 0.485, 0.45), 1.1, 0.55, 0.0, 0.22, -1.0, 0.0, 0.35, "fabric_leather_02"],
	"cloth": [Color(0.30, 0.36, 0.38), 0.6, 0.05, 0.0, 0.8, -1.0, 0.0, 0.9, "fabric_leather_02"],
	"soil": [Color(0.09, 0.065, 0.045), 0.8, 0.05, 0.0, 1.5, -1.0, 0.0, 0.9, "rock_boulder_cracked"],
	"leaf": [Color(0.27, 0.25, 0.10), 0.3, 0.15, 0.0, 0.6, -1.0, 0.0, 0.3, "fabric_leather_02"],
	"straw": [Color(0.55, 0.40, 0.13), 0.3, 0.2, 0.0, 0.1, -1.0, 0.0, 0.0, "fabric_leather_02"],
	"bark": [Color(0.30, 0.25, 0.20), 0.6, 0.05, 0.0, 1.5, -1.0, 0.0, 0.8, "rock_boulder_cracked"],
	"shell": [Color(0.47, 0.45, 0.395), 0.7, 0.55, 0.0, 0.25, 0.1, 0.0, 0.6, "green_metal_rust"],
	"shell_dark": [Color(0.10, 0.11, 0.12), 0.7, 0.6, 0.0, 0.25, 0.1, 0.0, 0.5, "green_metal_rust"],
	# What was melted and froze as it lay.
	"skull": [Color(0.37, 0.35, 0.33), 0.55, 0.60, 0.88, 0.7, -1.0, 0.0, 0.25, "moon_meteor_01"],
	"copper": [Color(0.5, 0.245, 0.135), 0.5, 0.62, 0.9, 0.2, -0.2, 0.0, 0.5, "green_metal_rust"],
	"green": [Color(0.035, 0.17, 0.10), 0.4, 0.5, 0.0, 0.1, -1.0, 0.0, 0.4, "green_metal_rust"],
	"cable": [Color(0.035, 0.037, 0.042), 0.3, 0.42, 0.0, 0.2, -1.0, 0.0, 0.5, "rubber_tiles"],
	"rope": [Color(0.150, 0.134, 0.108), 0.22, 0.04, 0.0, 1.8, -1.0, 0.0, 0.6, "fabric_leather_02"],
	"sprout": [Color(0.16, 0.42, 0.07), 0.3, 0.45, 0.0, 0.1, -1.0, 0.0, 0.0, "fabric_leather_02"],
	"wet": [Color(0.03, 0.024, 0.018), 0.4, 0.95, 0.0, 0.05, -1.0, 0.0, 0.0, "rock_boulder_cracked"],
	# Fine plate, for what is seen close. The scan repeats every 0.2 m, so a wrap of one plate does not show.
	"slat": [Color(0.16, 0.162, 0.165), 0.2, 0.52, 0.75, 0.7, -1.0, 0.0, 0.0, "metal_plate_02"],
	# Where the ship eats and gives: the hull's own dark plate, older iron behind it, the pale stuff its magnets are cast in, and what the slots hold.
	"hull": [Color(0.215, 0.222, 0.226), 2.6, 0.44, 0.35, 0.8, 0.10, 0.0, 0.8, "blue_metal_plate"],
	"iron": [Color(0.075, 0.077, 0.080), 1.8, 0.46, 0.55, 0.9, 0.04, 0.0, 0.6, "metal_plate_02"],
	"oxide": [Color(0.15, 0.055, 0.035), 1.6, 0.38, 0.1, 0.8, 0.22, 0.0, 0.9, "green_metal_rust"],
	# Water that came off as vapour and settled where it was cold; and thin bright cloth, gone dull with a hundred years of sun.
	"rime": [Color(0.72, 0.77, 0.82), 0.7, 0.30, 0.0, 0.7, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"silver": [Color(0.42, 0.42, 0.41), 1.6, 0.55, 0.55, 0.8, -1.0, 0.0, 0.35, "fabric_leather_02"],
	"bone": [Color(0.42, 0.41, 0.375), 1.4, 0.42, 0.0, 0.6, 0.02, 0.0, 0.9, "blue_metal_plate"],
	"fill_metal": [Color(0.46, 0.49, 0.53), 0.3, 0.45, 0.7, 1.6, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"fill_copper": [Color(0.42, 0.20, 0.10), 0.3, 0.50, 0.7, 1.6, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"fill_chips": [Color(0.09, 0.27, 0.20), 0.3, 0.55, 0.1, 1.6, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"fill_resin": [Color(0.52, 0.32, 0.10), 0.3, 0.60, 0.0, 1.6, -1.0, 0.0, 0.0, "moon_meteor_01"],
	"shadow": [Color(0.05, 0.055, 0.06), 2.0, 0.2, 0.0, 0.3, 0.0, 0.0, 0.5, "metal_plate_02"],
}
const LAMPS := {"screen": [Color(0.3, 0.8, 1.0), 2.0], "window": [Color(1.0, 0.76, 0.48), 2.6], "lamp": [Color(1.0, 0.70, 0.42), 5.0], "bulb": [Color(1.0, 0.93, 0.82), 9.0], "beam": [Color(1.0, 0.94, 0.84), 8.0], "strip": [Color(0.93, 0.96, 1.0), 2.8], "seam": [Color(0.42, 0.80, 1.0), 2.5], "lens": [Color(0.25, 0.75, 1.0), 0.22], "ember": [Color(1.0, 0.50, 0.20), 2.0], "heart": [Color(1.0, 0.46, 0.17), 5.0], "plasma": [Color(0.92, 0.70, 1.0), 9.0], "haze": [Color(0.50, 0.24, 0.95), 0.75]}

## Whether the hall has power. Without it only the sun and a few cells burn.
var powered := true
var pieces := {}
static var _grime: NoiseTexture2D
static var _dim: ImageTexture
static var _made := {}
## Lights and lit surfaces by the switch they hang on. Whatever is put down while `group` is
## set belongs to it; with no group it is always lit.
var groups := {}
var group := ""
## How thick the ore dust lies, 0 to 1. The crew kept it out of their own rooms.
var filth := 0.0
## Has what is put in stood in air? See paint.
var aired := true
var _burning: Array[Material] = []


static func _dirt() -> NoiseTexture2D:
	if _grime == null:
		var n := FastNoiseLite.new(); n.seed = 12; n.frequency = 0.011; n.fractal_octaves = 6; n.fractal_gain = 0.58
		_grime = NoiseTexture2D.new(); _grime.width = 1024; _grime.height = 1024; _grime.seamless = true; _grime.generate_mipmaps = true; _grime.noise = n
	return _grime


## The same dirt lying thin on glass that has light behind it: it dims, it does not hide.
static func _film() -> ImageTexture:
	if _dim == null:
		var n := FastNoiseLite.new(); n.seed = 12; n.frequency = 0.02; n.fractal_octaves = 5; n.fractal_gain = 0.55
		var img := n.get_seamless_image(256, 256); img.convert(Image.FORMAT_L8); var d := img.get_data()
		for k in d.size(): d[k] = 170 + d[k] / 4
		var out := Image.create_from_data(256, 256, false, Image.FORMAT_L8, d); out.generate_mipmaps(); _dim = ImageTexture.create_from_image(out)
	return _dim


## `aired`: has it stood in air? Where there was none nothing rusts, and where the paint has gone there is primer.
static func paint(name: String, moves := false, filth := 0.0, aired := true) -> ShaderMaterial:
	if name == "foil": return foil()
	if name == "ice": return ice()
	var key := name + ("*" if moves else "") + str(filth) + ("" if aired else "-")
	if _made.has(key): return _made[key]
	var s: Array = PAINTS[name]; var m := ShaderMaterial.new(); m.shader = load("res://kit/plate.gdshader"); var dir := "res://assets/textures/%s/" % s[8]
	for part: String in ["diff", "nor", "arm"]: m.set_shader_parameter(part, Pages.read(dir + part + ".jpg"))
	m.set_shader_parameter("grime", _dirt()); m.set_shader_parameter("rusted", Pages.read("res://assets/textures/rusty_metal_02/diff.jpg")); m.set_shader_parameter("paint", s[0]); m.set_shader_parameter("in_world", not moves); m.set_shader_parameter("filth", filth); m.set_shader_parameter("aired", 1.0 if aired else 0.0)
	for k in 7: m.set_shader_parameter(["metres", "gloss", "metal", "bump", "chips", "worn", "dirt"][k], s[k + 1])
	_made[key] = m; return m


## Bright film with creases in it, the same wherever it is.
## New foil, that light comes straight off. Whoever holds it up in the dark sees nothing in it.
static func mirror() -> StandardMaterial3D:
	if not _made.has("mirror"): var m := StandardMaterial3D.new(); m.albedo_color = Color(0.93, 0.93, 0.94); m.metallic = 1.0; m.roughness = 0.11; m.cull_mode = BaseMaterial3D.CULL_DISABLED; _made.mirror = m
	return _made.mirror
static func foil() -> ShaderMaterial:
	if not _made.has("foil"): var m := ShaderMaterial.new(); m.shader = load("res://mill/foil.gdshader"); _made.foil = m
	return _made.foil


## Clear ice, broken: all there is of it that has no colour or thickness of its own to be told apart by.
static func ice() -> ShaderMaterial:
	if not _made.has("ice"):
		var fn := FastNoiseLite.new(); fn.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; fn.frequency = 0.05; fn.fractal_octaves = 3; var nt := NoiseTexture3D.new(); nt.width = 64; nt.height = 64; nt.depth = 64; nt.seamless = true; nt.normalize = true; nt.noise = fn
		var m := ShaderMaterial.new(); m.shader = load("res://mill/ice.gdshader"); m.set_shader_parameter("lumps", nt); m.set_shader_parameter("stands", 0.0); m.set_shader_parameter("white", 0.03); m.set_shader_parameter("throws", 0.13); _made.ice = m
	return _made.ice


## Lamps that burn otherwise here than elsewhere: name -> [colour, how brightly], as in LAMPS.
## Or in one piece of it only: "piece:name".
var tones := {}
func _tone(piece: String, what: String) -> Array: return tones.get(piece + ":" + what, tones.get(what, []))
static func lamp(name: String, on := true, tone: Array = []) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = Color(0.5, 0.5, 0.48) if name not in ["window", "seam", "ember", "heart", "plasma", "haze"] else Color(0.03, 0.035, 0.04); m.roughness = 0.12 if name != "screen" else 0.55; m.metallic_specular = 0.5 if name != "screen" else 0.12
	if on:
		m.emission_enabled = true; var t: Array = tone if tone else LAMPS[name]; m.emission = t[0]; m.emission_energy_multiplier = t[1]
		# A century of dirt on the glass: no lamp here is one flat brightness from edge to edge.
		if name not in ["screen", "lens"]: m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY; m.emission_texture = _film(); m.uv1_triplanar = true; m.uv1_world_triplanar = true; m.uv1_scale = Vector3.ONE * 0.45
	return m


static func glass() -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0.06, 0.075, 0.08, 0.06); m.roughness = 0.08; m.metallic_specular = 0.9; return m


func _load(path: String) -> void:
	var from := (load(path) as PackedScene).instantiate()
	for n in from.find_children("*", "MeshInstance3D", true, false): pieces[String(n.name)] = (n as MeshInstance3D).mesh
	from.free()


## Places people went through in clean clothes, in a hall that is not clean: how much of its dirt got there.
const LIVED := {"LockRoom": 0.2, "LockDoor": 0.35, "PlantSeat": 0.08, "SeatSwitch": 0.08, "Ticker": 0.05}


## Pieces that have a skin of their own, and whose they are. Their light is that place's business and no switch's here.
var fitted := {}
## What of those is bumped into as something simpler than it looks: name -> mesh.
var plain := {}


## `felt`: what each was before is kept, plain as it is, for hands and feet to find, under its own name or the one given here.
func wear(place: Fitted, felt := {}, keeps := false) -> void:
	for n: String in place.pieces:
		var was: String = felt.get(n, n)
		if keeps and pieces.has(was) and not fitted.has(was): plain[n] = pieces[was]
		pieces[n] = place.pieces[n]; fitted[n] = place


## Pieces of this hall's own that have been given skins (tools/blender/dress.py), and whose. Their lamps and glass are as they were.
var dressed := {}


## `keeps`: hands and feet go on finding what each was before, plain as it was.
func dress(place: Fitted, keeps := false) -> void:
	for n: String in place.pieces:
		if keeps and pieces.has(n): plain[n] = pieces[n]
		pieces[n] = place.pieces[n]; dressed[n] = place


func put(name: String, at: Vector3, yaw := 0.0, moves := false, alight := true) -> MeshInstance3D:
	if fitted.has(name):
		var own := (fitted[name] as Fitted).put(name, at, yaw); add_child(own)
		if plain.has(name): own.set_meta(MillSolid.PLAIN, plain[name])
		return own
	var m := MeshInstance3D.new(); m.mesh = pieces[name]; m.position = at; m.rotation_degrees.y = yaw
	if plain.has(name): m.set_meta(MillSolid.PLAIN, plain[name])
	for k in m.mesh.get_surface_count():
		var what := m.mesh.surface_get_material(k).resource_name
		var clad: Material = (dressed[name] as Fitted).clad(name, what) if dressed.has(name) else null
		if clad: m.set_surface_override_material(k, clad); continue
		m.set_surface_override_material(k, glass() if what == "glass" else mirror() if what == "mirror" else (lamp(what, alight and (powered or what == "lamp"), _tone(name, what)) if LAMPS.has(what) else paint(what, moves, LIVED.get(name, filth), aired)))
		if what == "glass": m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if group != "" and alight and LAMPS.has(what) and what != "lamp": _of(group).lamps.append([m, k, what, _tone(name, what)])
	# What moves carries its paint with it, so it is told once where on the scan it was cut from: two doors do not rust alike.
	# What is told so must not be the last to hold a lamp's skin: the engine lets go of the skin first when the piece is freed, and then asks after it.
	if moves: for k in m.mesh.get_surface_count(): if LAMPS.has(m.mesh.surface_get_material(k).resource_name): _burning.append(m.get_surface_override_material(k))
	if moves: m.set_instance_shader_parameter("which", fposmod(at.dot(Vector3(0.1299, 0.7823, 0.3772)) * 7.3, 1.0))
	# The backs nobody sees are gone from it, and light that comes from behind must be stopped by what is left.
	if dressed.has(name): m.set_instance_shader_parameter("which", float(absi(hash(at)) % 97)); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(m); return m


func _painted(text: String, at: Vector3, yaw: float, high: float) -> Label3D:
	var l := Label3D.new(); l.text = text; l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 160; l.pixel_size = high / 160.0; l.shaded = true; l.outline_size = 0; l.modulate = Color(0.78, 0.77, 0.70, 0.85); l.double_sided = false; l.position = at; l.rotation_degrees.y = yaw; add_child(l); return l


func _small(at: Vector3, col: Color, energy: float, reach: float) -> void:
	if energy <= 0.0: return
	var l := OmniLight3D.new(); l.position = at; l.light_color = col; l.light_energy = energy; l.omni_range = reach; l.omni_attenuation = 1.3; l.light_size = 0.12; l.light_specular = 0.15; l.shadow_enabled = false; hang(l)


func _of(name: String) -> Dictionary:
	if not groups.has(name): groups[name] = {"lamps": [], "lights": [], "on": true}
	return groups[name]


## How soft the edge of a lamp's shadow is. Never by light_size: with that the engine draws what stands close before a wall with teeth like a saw.
const SOFT := 2.0
func hang(l: Light3D) -> void:
	add_child(l)
	if group != "": _of(group).lights.append(l)


## Throw one switch. True if anything changed.
func light(name: String, on: bool) -> bool:
	var g := _of(name)
	if g.on == on: return false
	g.on = on
	for l: Light3D in g.lights: l.visible = on
	for e: Array in g.lamps: (e[0] as MeshInstance3D).set_surface_override_material(e[1], lamp(e[2], on, e[3] if e.size() > 3 else tones.get(e[2], [])))
	return true


## How brightly one switch's lamps burn, 0 to 1. Short of power they dim and go orange.
func dim(name: String, to: float) -> void:
	var g := _of(name)
	if is_equal_approx(g.get("bright", 1.0), to): return
	g.bright = to
	for l: Light3D in g.lights:
		if not l.has_meta("full"): l.set_meta("full", [l.light_energy, l.light_color])
		var full: Array = l.get_meta("full"); l.light_energy = full[0] * to * to; l.light_color = (full[1] as Color).lerp(Color(1.0, 0.45, 0.16), (1.0 - to) * 0.9)


## What the light of a lamp turned down to `to` is multiplied by.
static func dimmed(to: float) -> Color: return Color.WHITE.lerp(Color(1.0, 0.45, 0.16), (1.0 - to) * 0.9) * to * to


## How far each switch is on, for the light its lamps throw about: what `dim` does to a lamp is done to that too.
func burning() -> Dictionary:
	var on := {"": Color.WHITE, "sun": Color.WHITE}
	for name: String in groups:
		var g: Dictionary = groups[name]; var bright: float = g.get("bright", 1.0)
		if g.on: on[name] = dimmed(bright)
	return on


func all_dark() -> void: for name: String in groups: light(name, false)


## Bounce light kept from an earlier bake if there is one, or baked now.
func bounce(kept: String, middle: Vector3, size: Vector3) -> VoxelGI:
	if ResourceLoader.exists(kept): var v := VoxelGI.new(); v.size = size; v.position = middle; v.subdiv = VoxelGI.SUBDIV_256; v.data = load(kept); add_child(v); return v
	return bake(middle, size)


## Bounce light. The baker cannot read our own shaders, so for the moment of baking every
## surface wears a plain colour that matches it.
func bake(middle: Vector3, size: Vector3) -> VoxelGI:
	var v := VoxelGI.new(); v.size = size; v.position = middle; v.subdiv = VoxelGI.SUBDIV_256; add_child(v)
	var kept: Array = []
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count():
			var what := m.mesh.surface_get_material(k).resource_name; kept.append([m, k, m.get_surface_override_material(k)])
			if PAINTS.has(what): var s := StandardMaterial3D.new(); s.albedo_color = PAINTS[what][0]; m.set_surface_override_material(k, s)
	v.bake(self); v.data.energy = 2.6; v.data.normal_bias = 1.2; v.data.bias = 1.2; v.data.interior = true; v.data.use_two_bounces = true; v.data.propagation = 0.75
	for e: Array in kept: (e[0] as MeshInstance3D).set_surface_override_material(e[1], e[2])
	return v


## The cold glow that stands for light nobody has worked out.
const AIR := Color(0.55, 0.68, 0.80)
static func environment(with_power: bool) -> Environment:
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.004, 0.005, 0.008)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = AIR; e.ambient_light_energy = 0.24 if with_power else 0.11
	e.reflected_light_source = Environment.REFLECTION_SOURCE_BG
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.0; e.tonemap_white = 10.0
	e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.4; e.ssil_enabled = true; e.ssil_radius = 5.0; e.ssil_intensity = 0.8
	e.ssr_enabled = true; e.ssr_max_steps = 64
	e.glow_enabled = true; e.glow_intensity = 0.38; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.4
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.0045; e.volumetric_fog_length = 110.0; e.volumetric_fog_detail_spread = 1.6; e.volumetric_fog_anisotropy = 0.55; e.volumetric_fog_albedo = Color(0.86, 0.88, 0.90); e.volumetric_fog_ambient_inject = 0.0; e.volumetric_fog_gi_inject = 0.18
	e.adjustment_enabled = true; e.adjustment_contrast = 1.02; e.adjustment_saturation = 0.90
	return e


## Which way the light of the sun goes.
const SUN := Vector3(0.74, -0.60, 0.22)
const SUNLIGHT := 4.4
## How much of it dust takes up: how plain its beams are.
const SUN_IN_DUST := 1.7
## How far off its shadows are worked out, and how finely at each remove. In a hall what matters is the patch by the window thirty metres off, and
## its edge must be clean; out of doors, one's own feet and the ship.
static func reach(l: DirectionalLight3D, indoors: bool) -> void:
	l.directional_shadow_max_distance = 100.0 if indoors else 130.0; l.shadow_blur = 2.5 if indoors else 1.5
	l.directional_shadow_split_1 = 0.14 if indoors else 0.07; l.directional_shadow_split_2 = 0.32 if indoors else 0.18; l.directional_shadow_split_3 = 0.58 if indoors else 0.45


## A hard sun: far off, with no air to soften it. Given a wide disc and a heavy blur, its
## shadow leaks, and daylight comes up speckled through solid hull.
static func starlight() -> DirectionalLight3D:
	var l := DirectionalLight3D.new(); l.basis = Basis.looking_at(SUN.normalized()); l.light_color = Color(0.90, 0.95, 1.0); l.light_energy = SUNLIGHT; l.light_angular_distance = 0.0
	l.shadow_enabled = true; reach(l, false); l.shadow_bias = 0.04; l.shadow_normal_bias = 1.2; l.light_volumetric_fog_energy = SUN_IN_DUST; return l
