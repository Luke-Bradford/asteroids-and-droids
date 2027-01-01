class_name MillLamps
extends Node3D
## The lamps somebody has made and stood somewhere. Each burns until it is turned off, and what lives aboard does not come where one burns.
## docs/superpowers/specs/2027-01-01-the-lamp.md

const KIND := "Lamp"
## What `fuel` says of one: it has enough for longer than anybody plays, so all there is to keep is whether it is on.
const LIT := 1.0
const OUT := 0.0
## How far its light keeps things off.
const KEEPS := 7.0
## Where the glass is, over the foot it stands on.
const GLASS := Vector3(0, 0.395, 0)
const GLASS_COAT := "lamp_tube"
const COLOUR := Color(1.0, 0.82, 0.62)
const GIVES := 2.8
const GLOW := 1.5
const FAR := 12.0
## So many of them throw shadows, the nearest first: each of those draws all that stands round it six times over.
const SHADOWS := [1, 2, 3]

var game: MillGame
var _lights := {}


static func burns(s: MillSim, n: int) -> bool: return s.items.has(n) and s.items[n].kind == KIND and s.items[n].where in ["world", "tray_out"] and s.items[n].fuel > 0.5


func setup(g: MillGame) -> void: game = g


## Is that place in the light of one? Not through a wall.
func reach(p: Vector3) -> bool:
	for id: int in game.things:
		if not burns(game.sim, id): continue
		var from := (game.things[id] as MillItem).to_global(GLASS); if from.distance_to(p) > KEEPS: continue
		if get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, p, 1)).is_empty(): return true
	return false


func step() -> void:
	for id: int in _lights.keys(): if not game.things.has(id) or not is_instance_valid(_lights[id]): _lights.erase(id)
	var all: Array[OmniLight3D] = []
	for id: int in game.things:
		if game.sim.items[id].kind != KIND: continue
		if not _lights.has(id): _lights[id] = _make(game.things[id])
		var l: OmniLight3D = _lights[id]; var on := burns(game.sim, id)
		if l.visible != on: l.visible = on; _glass(game.things[id], on)
		if on: all.append(l)
	if all.is_empty(): return
	var eye := game.camera.global_position; all.sort_custom(func(a: OmniLight3D, b: OmniLight3D) -> bool: return a.global_position.distance_squared_to(eye) < b.global_position.distance_squared_to(eye))
	for k in all.size(): all[k].shadow_enabled = k < SHADOWS[clampi(game.settings.quality, 0, 2)]


## A lamp drawn as it is would stand in its own shade. And it burns all over a tube a hand's breadth wide and two high, where the engine has it burn at one
## point: a thin blade edge on to such a tube throws no shadow one could find, and the foot throws one without any edge. So the blades throw none, what
## little there is under the foot is drawn as it would be, and the floor's own light comes back up on to the foot and on to whatever is by it.
func _make(t: MillItem) -> OmniLight3D:
	var l := OmniLight3D.new(); l.position = GLASS; l.light_color = COLOUR; l.light_energy = GIVES; l.omni_range = FAR; l.omni_attenuation = 1.3; l.light_specular = 0.04; l.shadow_blur = Hall.SOFT; l.shadow_bias = 0.03; l.shadow_normal_bias = 0.8
	l.distance_fade_enabled = true; l.distance_fade_begin = 55.0; l.distance_fade_length = 15.0; l.distance_fade_shadow = 24.0; l.visible = false; t.add_child(l)
	var casts := MeshInstance3D.new(); casts.mesh = _casts(); casts.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; casts.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; t.model.add_child(casts); t.model.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var dark := Decal.new(); dark.texture_albedo = _pooled(); dark.size = Vector3(WIDE, 0.16, WIDE); dark.upper_fade = 0.02; dark.lower_fade = 0.4; dark.normal_fade = 0.7; dark.cull_mask = 1 | Hall.UNDERFOOT; dark.distance_fade_enabled = true; dark.distance_fade_begin = 24.0; dark.distance_fade_length = 6.0; l.add_child(dark); dark.position = -GLASS
	var back := OmniLight3D.new(); back.light_color = COLOUR; back.light_energy = BACK; back.omni_range = 1.9; back.light_specular = 0.0; back.light_volumetric_fog_energy = 0.0; back.distance_fade_enabled = true; back.distance_fade_begin = 20.0; back.distance_fade_length = 6.0; l.add_child(back); back.position = Vector3(0, -0.28, 0) - GLASS
	return l


## Where a hand goes that carries it.
const BAIL := Vector3(0, 0.655, 0)
## Carried by its bail, low and to the right, so that it lights the way and not the eyes.
const HELD := Vector3(0.34, -0.62, -0.78)
func held(t: MillItem) -> Variant:
	if t.kind != KIND: return null
	return Transform3D(game.stance(), game.eye_at() + game.stance() * (HELD - Vector3(0, game.arms.sag, 0)))


static var _rest: ArrayMesh
static func _casts() -> Mesh:
	if _rest != null: return _rest
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c: Array in [[0.070, 0.20, Vector3(0, 0.126, 0)], [0.052, 0.045, Vector3(0, 0.525, 0)]]: var m := CylinderMesh.new(); m.top_radius = c[0]; m.bottom_radius = c[0]; m.height = c[1]; m.radial_segments = 20; m.rings = 0; s.append_from(m, 0, Transform3D(Basis(), c[2]))
	_rest = s.commit(); return _rest


## The shade under the foot: dark as far as no part of the tube is seen past it, and nothing at all from where all of it is.
const WIDE := 1.0
const FULL := 0.17
const NONE := 0.46
const BACK := 0.5
static var _pool: Texture2D
static func _pooled() -> Texture2D:
	if _pool != null: return _pool
	var i := Image.create(128, 128, false, Image.FORMAT_RGBA8)
	for y in 128: for x in 128: i.set_pixel(x, y, Color(0.004, 0.004, 0.005, 0.86 * smoothstep(NONE, FULL, Vector2(x - 63.5, y - 63.5).length() / 128.0 * WIDE)))
	i.generate_mipmaps(); _pool = ImageTexture.create_from_image(i); return _pool


static var _bright: ShaderMaterial
var _dull := {}
func _glass(t: MillItem, on: bool) -> void:
	if _bright == null: _bright = ShaderMaterial.new(); _bright.shader = load("res://kit/tube.gdshader"); _bright.set_shader_parameter("colour", Vector3(COLOUR.r, COLOUR.g, COLOUR.b)); _bright.set_shader_parameter("glow", GLOW)
	for k in t.model.mesh.get_surface_count():
		if t.model.mesh.surface_get_material(k).resource_name != GLASS_COAT: continue
		if not _dull.has(t.id): _dull[t.id] = t.model.get_surface_override_material(k)
		t.model.set_surface_override_material(k, _bright if on else _dull[t.id])
