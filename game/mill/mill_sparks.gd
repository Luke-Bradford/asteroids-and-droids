class_name MillSparks
extends Node3D
## What flies when something hot bites into metal: a shower that comes in gusts, falls and skips over the floor, the spot itself too
## bright to look at, its light on everything round it, and a thread of smoke. One of these goes with each tool that cuts.

const LIGHT := Color(1.0, 0.66, 0.36)
## How far down it looks for a floor for the sparks to land on, and how often.
const DEEP := 14.0
const LOOKS := 0.15

var on := false
## How hard it is throwing just now, 0 to 1.
var gust := 0.0
var shower: GPUParticles3D
var fume: GPUParticles3D
var spot: MeshInstance3D
var lamp := OmniLight3D.new()
var _strong := 1.0
var _clock := 0.0
var _look := 0.0
var _ground := -1000.0


## `air`: whether there is any, for smoke to hang in.
func setup(strong := 1.0, air := true) -> void:
	_strong = strong; top_level = true; shower = throw(int(620 * strong), 1.5, 7.0, 64.0, 0.0026); add_child(shower)
	if air: fume = smoke(18, 1.7); add_child(fume)
	spot = glint(Color(1.0, 0.72, 0.42) * 4.0); add_child(spot)
	lamp.light_color = LIGHT; lamp.omni_range = 7.0; lamp.omni_attenuation = 1.3; lamp.visible = false; add_child(lamp); _emit(false)


func _emit(go: bool) -> void: shower.emitting = go; if fume != null: fume.emitting = go


func stop() -> void:
	if on: on = false; _emit(false); spot.visible = false; lamp.visible = false


## It bites at `at`, and what comes off goes `away`, more or less.
func work(at: Vector3, away: Vector3, dt: float) -> void:
	if not on: on = true; _look = 0.0; spot.visible = true; lamp.visible = true; global_position = at; _emit(true)
	_clock += dt; _look -= dt; global_position = at; away = away.normalized() if away.length_squared() > 0.0001 else Vector3.UP
	if _look <= 0.0: _look = LOOKS; var q := PhysicsRayQueryParameters3D.create(at + away * 0.05, at + away * 0.05 + Vector3.DOWN * DEEP, 1); var met := get_world_3d().direct_space_state.intersect_ray(q); _ground = met.position.y if not met.is_empty() else -1000.0
	# It spits: quiet for a moment, then a gush, and never twice the same way.
	gust = clampf(0.5 + 0.34 * sin(_clock * 7.3 + 1.7 * sin(_clock * 2.9)) + 0.34 * sin(_clock * 17.9 + 2.0 * sin(_clock * 5.3)), 0.12, 1.0); var sway := Vector3(sin(_clock * 3.1), 0.35 + 0.5 * sin(_clock * 4.7), cos(_clock * 2.6)) * 0.55
	var m := shower.process_material as ShaderMaterial; m.set_shader_parameter("aim", away + sway); m.set_shader_parameter("ground", _ground); shower.amount_ratio = lerpf(0.25, 1.0, gust)
	spot.scale = Vector3.ONE * (0.026 + 0.030 * gust) * sqrt(_strong) * randf_range(0.9, 1.1); spot.position = away * 0.035; lamp.position = away * 0.16; lamp.light_energy = (0.35 + 0.95 * gust) * _strong * randf_range(0.92, 1.08)


# --- the makings, for whatever else throws sparks ------------------------------------------------------

## A stream of sparks: how many at once, how long they last, how fast they go, how wide the cone (degrees), and how thick one is (metres).
static func throw(amount: int, life: float, speed: float, spread: float, size: float, tint := Color.WHITE, cools := true) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ShaderMaterial.new(); m.shader = preload("res://kit/sparks.gdshader"); m.set_shader_parameter("speed", speed); m.set_shader_parameter("spread", deg_to_rad(spread)); p.process_material = m
	p.amount = amount; p.lifetime = life; p.fixed_fps = 60; p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; p.local_coords = false; p.emitting = false; p.visibility_aabb = AABB(Vector3.ONE * -9, Vector3.ONE * 18); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var q := QuadMesh.new(); q.size = Vector2.ONE; var d := ShaderMaterial.new(); d.shader = preload("res://kit/streak.gdshader"); d.set_shader_parameter("size", size); d.set_shader_parameter("tint", tint); d.set_shader_parameter("cools", 1.0 if cools else 0.0); q.material = d; p.draw_pass_1 = q; return p


## A thread of smoke going up.
static func smoke(amount: int, life: float) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3.UP; m.spread = 16.0; m.initial_velocity_min = 0.25; m.initial_velocity_max = 0.7; m.gravity = Vector3(0, 0.35, 0); m.damping_min = 0.2; m.damping_max = 0.5; m.turbulence_enabled = true; m.turbulence_noise_strength = 0.5; m.turbulence_noise_scale = 1.6; m.turbulence_influence_min = 0.03; m.turbulence_influence_max = 0.10; m.angle_max = 360.0
	var grow := Curve.new(); grow.add_point(Vector2(0, 0.16)); grow.add_point(Vector2(1, 1)); var c := CurveTexture.new(); c.curve = grow; m.scale_curve = c; var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.20), Color(1, 1, 1, 0.09), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.12, 0.5, 1]); var t := GradientTexture1D.new(); t.gradient = fade; m.color_ramp = t; m.color = Color(0.42, 0.41, 0.40)
	p.process_material = m; p.amount = amount; p.lifetime = life; p.local_coords = false; p.emitting = false; p.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var q := QuadMesh.new(); q.size = Vector2.ONE * 0.42; var s := StandardMaterial3D.new(); s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.vertex_color_use_as_albedo = true; s.albedo_texture = MillView._puff(); s.roughness = 1.0; s.proximity_fade_enabled = true; s.proximity_fade_distance = 0.25; s.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; s.distance_fade_min_distance = 0.3; s.distance_fade_max_distance = 1.2; q.material = s; p.draw_pass_1 = q; return p


## A point too bright to look at.
static func glint(col: Color) -> MeshInstance3D:
	var g := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.albedo_texture = MillView._puff(); m.albedo_color = col; q.material = m
	g.mesh = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.visible = false; return g


## One bang of them, over at once.
static func pop(on_what: Node3D, at: Vector3, tint: Color) -> void:
	var p := throw(190, 1.6, 8.0, 110.0, 0.0045, tint); p.one_shot = true; p.explosiveness = 0.96; on_what.add_child(p); p.position = at; var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.05, at + Vector3.DOWN * DEEP, 1); var met := on_what.get_world_3d().direct_space_state.intersect_ray(q)
	if not met.is_empty(): (p.process_material as ShaderMaterial).set_shader_parameter("ground", met.position.y)
	p.emitting = true; p.finished.connect(p.queue_free)
