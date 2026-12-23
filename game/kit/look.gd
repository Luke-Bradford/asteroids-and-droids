class_name Look
extends RefCounted
## Lighting and air shared by the whole ship.

static func environment(sun_dir: Vector3) -> Environment:
	var e := Environment.new()
	var sky := Sky.new(); var mat := ShaderMaterial.new(); mat.shader = load("res://space/sky.gdshader")
	mat.set_shader_parameter("sun_dir", sun_dir.normalized())
	sky.sky_material = mat; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	e.background_mode = Environment.BG_SKY; e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.42, 0.5, 0.58); e.ambient_light_energy = 0.10
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.35; e.tonemap_white = 8.0
	e.ssao_enabled = true; e.ssao_radius = 0.7; e.ssao_intensity = 2.6; e.ssao_power = 1.6
	e.ssil_enabled = true; e.ssil_radius = 2.5; e.ssil_intensity = 1.1
	e.ssr_enabled = true; e.ssr_max_steps = 48
	e.glow_enabled = true; e.glow_intensity = 0.7; e.glow_bloom = 0.04; e.glow_hdr_threshold = 1.1
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.0; e.volumetric_fog_length = 14.0
	e.volumetric_fog_albedo = Color(0.8, 0.85, 0.9); e.volumetric_fog_sky_affect = 0.0
	return e


## A little dust in the air of one room. Space outside stays perfectly clear.
static func air(centre: Vector3, size: Vector3, density := 0.02) -> FogVolume:
	var v := FogVolume.new(); v.size = size; v.position = centre
	var m := FogMaterial.new(); m.density = density; m.albedo = Color(0.8, 0.85, 0.9); m.edge_fade = 0.05
	v.material = m
	return v


static func sun(dir: Vector3) -> DirectionalLight3D:
	var l := DirectionalLight3D.new()
	l.basis = Basis.looking_at(-dir.normalized())
	l.light_color = Color(1.0, 0.94, 0.85); l.light_energy = 1.7
	l.light_angular_distance = 0.3
	l.shadow_enabled = true; l.directional_shadow_max_distance = 220.0
	l.directional_shadow_split_1 = 0.05; l.shadow_bias = 0.03; l.shadow_normal_bias = 1.0
	l.light_volumetric_fog_energy = 1.6
	return l


static func beam(from: Vector3, to: Vector3) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var c := CylinderMesh.new()
	c.top_radius = 1.0; c.bottom_radius = 1.0; c.height = 1.0; c.radial_segments = 12; c.cap_top = false; c.cap_bottom = false
	m.mesh = c; var mat := ShaderMaterial.new(); mat.shader = load("res://space/beam.gdshader"); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	place_beam(m, from, to)
	return m


static func place_beam(m: MeshInstance3D, from: Vector3, to: Vector3, width := 0.16) -> void:
	var xf := Kit.aim_y((from + to) / 2, to - from)
	m.transform = Transform3D(xf.basis * Basis.from_scale(Vector3(width, from.distance_to(to), width)), xf.origin)
