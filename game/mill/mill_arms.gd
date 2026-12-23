class_name MillArms
extends Node3D
## M-1's own arms, seen from behind its eyes: they reach for what is held, or fold away.

const UPPER := 0.27
const FORE := 0.40
const OWN := 1 << 9
const SCALE := 1.12
var beam := MeshInstance3D.new()
var flash := OmniLight3D.new()
var sparks: GPUParticles3D
var _arms: Array[Dictionary] = []
var _clock := 0.0
var _burns: Array[Decal] = []
var _burn: ImageTexture
var _last := 0


func setup() -> void:
	DroidModel.make("repair").free()
	for s: float in [-1.0, 1.0]:
		var parts: Array[MeshInstance3D] = []
		for name: String in ["M1_Arm", "M1_Fore"]:
			var m := MeshInstance3D.new(); m.mesh = DroidModel._pieces[name]; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = OWN | 1; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); parts.append(m)
			for k in m.mesh.get_surface_count(): var what := m.mesh.surface_get_material(k).resource_name; m.set_surface_override_material(k, Hall.lamp(what) if Hall.LAMPS.has(what) else Hall.paint(what, true, 0.25))
		_arms.append({"shoulder": Vector3(s * 0.30, -0.30, 0.02), "rest": Vector3(s * 0.25, -0.40, -0.40), "at": Vector3(s * 0.25, -0.5, -0.3), "side": s, "upper": parts[0], "fore": parts[1]})
	var own := OmniLight3D.new(); own.position = Vector3(0.0, 0.15, -0.1); own.omni_range = 1.3; own.light_energy = 0.35; own.light_cull_mask = OWN; own.light_specular = 0.2; add_child(own)
	var c := CylinderMesh.new(); c.top_radius = 0.004; c.bottom_radius = 0.004; c.height = 1.0; c.radial_segments = 6; beam.mesh = c; var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = Color(1.0, 0.75, 0.5) * 9.0; beam.material_override = mat; beam.visible = false; beam.top_level = true; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam)
	sparks = MillView.burst(Color(1.0, 0.6, 0.25), 7.0, 80, 0.6, 4.5, 9.0, 0.006); sparks.top_level = true; add_child(sparks); flash.light_color = Color(1.0, 0.7, 0.4); flash.omni_range = 5.0; flash.visible = false; flash.top_level = true; add_child(flash)


## `left` and `right` are where the hands should be in the camera's own space, or INF to rest.
func follow(left: Vector3, right: Vector3, pace: float, dt: float) -> void:
	_clock += dt * (1.0 + pace * 5.0)
	for k in 2:
		var a := _arms[k]; var want: Vector3 = [left, right][k]
		if want == Vector3.INF: want = a.rest + Vector3(0, sin(_clock * 1.6 + k * 1.3) * 0.006 * (1.0 + pace * 2.5), 0)
		a.at = (a.at as Vector3).lerp(want, 1.0 - exp(-dt * 13.0)); _pose(a)


func _pose(a: Dictionary) -> void:
	var from: Vector3 = a.shoulder; var to: Vector3 = a.at; var u := UPPER * SCALE; var f := FORE * SCALE; var way := to - from; var far := clampf(way.length(), 0.08, 1.6)
	# Telescoping: an arm that has to reach further simply runs out further.
	var grow := maxf(1.0, far / (u + f) * 1.02); u *= grow; f *= grow; var along := (u * u - f * f + far * far) / (2.0 * far); var off := sqrt(maxf(0.0, u * u - along * along)); var n := way.normalized(); var out := Vector3(a.side * 0.7, -1.0, 0.15); out = (out - n * out.dot(n)).normalized(); var elbow := from + n * along + out * off
	_aim(a.upper, from, elbow, u / UPPER); _aim(a.fore, elbow, from + n * far, f / FORE)


func _aim(m: MeshInstance3D, from: Vector3, to: Vector3, long: float) -> void:
	var way := to - from
	if way.length() < 0.01: return
	m.transform = Transform3D(Basis.looking_at(way.normalized(), Vector3.UP if absf(way.normalized().y) < 0.96 else Vector3.RIGHT) * Basis.from_scale(Vector3(SCALE, SCALE, long)), from)


## A burn left on something the cutter will not go through. The oldest is used again.
func scorch(where: Vector3, up: Vector3) -> void:
	if _burns.size() > 0 and _burns[_last].global_position.distance_to(where) < 0.03: return
	if _burn == null:
		var i := Image.create(32, 32, false, Image.FORMAT_RGBA8)
		for y in 32: for x in 32: i.set_pixel(x, y, Color(0.01, 0.008, 0.006, smoothstep(1.0, 0.25, Vector2(x - 15.5, y - 15.5).length() / 15.5) * 0.85))
		_burn = ImageTexture.create_from_image(i)
	if _burns.size() < 90: var d := Decal.new(); d.texture_albedo = _burn; d.size = Vector3(0.06, 0.08, 0.06); d.top_level = true; add_child(d); _burns.append(d); _last = _burns.size() - 1
	else: _last = (_last + 1) % _burns.size()
	_burns[_last].global_transform = Transform3D(Basis(Quaternion(Vector3.UP, up)), where)


## The cutter, from the right wrist to where it bites.
func cut(on: bool, where: Vector3) -> void:
	beam.visible = on; flash.visible = on; sparks.emitting = on
	if not on: return
	var from := to_global((_arms[1].at as Vector3)); var way := where - from; beam.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, way.normalized())).scaled_local(Vector3(1, way.length(), 1)), from + way * 0.5); sparks.global_position = where; flash.global_position = where - way.normalized() * 0.15; flash.light_energy = randf_range(1.5, 4.5)
