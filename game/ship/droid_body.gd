class_name DroidBody
extends Node3D
## A droid as others see it: tracked base, working arms, and three mismatched lenses.

var eyes: Array[StandardMaterial3D] = []
var _head := Node3D.new()
var _torso := Node3D.new()
var _arms: Array[Node3D] = []
var _spark := OmniLight3D.new()
var _load := MeshInstance3D.new()
var _lamp := SpotLight3D.new()
var _clock := randf() * 10.0
var _last := Vector2.ZERO
var _pace := 0.0


func setup(kind: String, number: int) -> void:
	var loader := kind == "loader"
	var paint := Kit.PAINT_WARN * 0.9 if loader else Kit.PAINT_PALE * 0.9
	var wide := 0.36 if loader else 0.27
	var skin := Kit.surface("green_metal_rust", 0.9, 0.35, 0.95, 0.9, false); var steel := Kit.surface("rusty_metal_02", 0.6, 0.85, 0.75, 0.7, false); var tyre := Kit.surface("rubber_tiles", 0.4, 0.0, 1.0, 1.0, false)
	var base := Batch.new()
	for side: float in [-1, 1]:
		base.extrude(tyre, Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3(side * wide + 0.07, 0, 0)), PackedVector2Array([Vector2(-0.3, 0.1), Vector2(-0.2, 0.0), Vector2(0.2, 0.0), Vector2(0.3, 0.1), Vector2(0.22, 0.24), Vector2(-0.22, 0.24)]), 0.0, 0.14, Kit.BLACK * 1.5)
		for z: float in [-0.18, 0, 0.18]: base.cyl(steel, Kit.at(side * (wide + 0.08) - 0.0, 0.1, z, 0, 0, 90), 0.07, 0.03, Kit.STEEL, 14)
	base.box(skin, Kit.at(0, 0.2, 0), Vector3(wide * 1.7, 0.16, 0.44), paint * 0.6, 0.03)
	base.cyl(steel, Kit.at(0, 0.36, 0.02), 0.085, 0.24, Kit.STEEL, 14)
	add_child(base.build("Base"))
	add_child(_torso); _torso.position.y = 0.46
	var t := Batch.new()
	t.box(skin, Kit.at(0, 0.24, 0.02), Vector3(wide * 1.5, 0.46, 0.34), paint, 0.05)
	t.box(skin, Kit.at(0, 0.27, -0.165), Vector3(wide * 1.05, 0.28, 0.04), Kit.PAINT_DARK, 0.012)
	for k in 3: t.box(Kit.glow([Color(0.3, 1, 0.6), Color(1, 0.6, 0.2), Color(1, 0.15, 0.08)][k], 2.0), Kit.at(-0.07 + k * 0.05, 0.36, -0.188), Vector3(0.022, 0.012, 0.004), Color.WHITE, 0.001)
	t.box(skin, Kit.at(0, 0.26, 0.24), Vector3(wide * 1.1, 0.34, 0.12), Kit.PAINT_DARK * 1.3, 0.03)
	for side: float in [-1, 1]: t.pipe(tyre, PackedVector3Array([Vector3(side * 0.1, 0.4, 0.2), Vector3(side * 0.16, 0.56, 0.16), Vector3(side * 0.05, 0.6, 0.02)]), 0.014, Kit.BLACK, 8, 0.05)
	t.cyl(steel, Kit.at(0, 0.52, 0), 0.05, 0.12, Kit.STEEL, 12)
	_torso.add_child(t.build("Torso"))
	var tag := Label3D.new(); tag.font = FillerScreen.FONT; tag.font_size = 48; tag.pixel_size = 0.0016; tag.text = "%02d" % number; tag.modulate = Color(0.08, 0.08, 0.08); tag.outline_size = 0; tag.position = Vector3(0, 0.27, 0.305); tag.shaded = true; _torso.add_child(tag)
	_head.position = Vector3(0, 0.66, -0.02); _torso.add_child(_head)
	var h := Batch.new()
	h.box(skin, Kit.at(0, 0, 0), Vector3(0.3, 0.17, 0.24), paint, 0.035)
	h.box(skin, Kit.at(0, 0, -0.115), Vector3(0.26, 0.13, 0.04), Kit.BLACK * 1.5, 0.015)
	h.cyl(steel, Kit.at(0.1, 0.16, 0.06), 0.006, 0.18, Kit.STEEL, 6)
	_head.add_child(h.build("Head"))
	# One good lens, one soft, one poor: the same three that make up its sight.
	for spec: Array in [[0.0, 0.043, Color(1.0, 0.72, 0.35)], [-0.09, 0.026, Color(1.0, 0.5, 0.2)], [0.088, 0.02, Color(0.35, 0.8, 1.0)]]:
		var b := Batch.new()
		b.cyl(steel, Kit.at(spec[0], 0.005, -0.15, 0, 90), spec[1] * 1.35, 0.05, Kit.STEEL * 0.7, 16)
		_head.add_child(b.build("Ring"))
		var lens := MeshInstance3D.new(); var ball := SphereMesh.new(); ball.radius = spec[1]; ball.height = spec[1] * 2.0; lens.mesh = ball; lens.position = Vector3(spec[0], 0.005, -0.165); lens.scale.z = 0.5
		var m := StandardMaterial3D.new(); m.albedo_color = Color(0.02, 0.02, 0.03); m.roughness = 0.08; m.emission_enabled = true; m.emission = spec[2]; m.emission_energy_multiplier = 1.6
		lens.material_override = m; eyes.append(m); _head.add_child(lens)
	for side: float in [-1, 1]:
		var arm := Node3D.new(); arm.position = Vector3(side * (wide * 0.75 + 0.06), 0.38, 0); _torso.add_child(arm); _arms.append(arm)
		var a := Batch.new()
		a.cyl(steel, Kit.at(0, 0, 0, 0, 0, 90), 0.06, 0.1, Kit.STEEL, 14)
		a.box(skin, Kit.at(0, -0.12, 0), Vector3(0.07, 0.26, 0.08), paint * 0.8, 0.018)
		a.cyl(steel, Kit.at(0, -0.26, 0, 0, 0, 90), 0.045, 0.09, Kit.STEEL, 12)
		a.box(skin, Kit.at(0, -0.27, -0.14), Vector3(0.06, 0.06, 0.26), Kit.PAINT_DARK * 1.4, 0.014)
		for f: float in [-1, 1]: a.box(steel, Kit.at(f * (0.05 if loader else 0.025), -0.27, -0.33), Vector3(0.016, 0.04 if not loader else 0.016, 0.14 if not loader else 0.3), Kit.STEEL, 0.004)
		arm.add_child(a.build("Arm"))
	_spark.light_color = Color(0.6, 0.85, 1.0); _spark.omni_range = 3.0; _spark.position = Vector3(0, 0.45, -0.55); _spark.visible = false; add_child(_spark)
	_load.position = Vector3(0, 0.62, -0.38); _load.scale = Vector3.ONE * 0.34; _load.visible = false; add_child(_load)
	_lamp.position = Vector3(0, 1.12, -0.2); _lamp.light_color = Color(1, 0.88, 0.7); _lamp.light_energy = 1.6; _lamp.spot_range = 7.0; _lamp.spot_angle = 34.0; _lamp.distance_fade_enabled = true; _lamp.distance_fade_begin = 18.0; add_child(_lamp)


func follow(d: Dictionary, dt: float) -> void:
	_clock += dt
	var moved: float = (d.at - _last).length() / maxf(dt, 0.001); _last = d.at
	_pace = lerpf(_pace, clampf(moved, 0.0, 2.0), minf(1.0, dt * 6.0))
	position = Vector3(d.at.x, 0, d.at.y); rotation.y = d.facing
	var awake: bool = d.awake
	var working: bool = awake and d.path.is_empty() and d.job.get("do", "") == "repair"
	_torso.rotation.x = lerp_angle(_torso.rotation.x, 0.0 if awake else -0.42, minf(1.0, dt * 1.5))
	_torso.position.y = 0.46 + sin(_clock * 11.0) * 0.004 * _pace
	_head.rotation = Vector3(-0.1 if working else 0.0, sin(_clock * 0.7) * 0.5 * (1.0 - minf(_pace, 1.0)), 0) if awake else Vector3(-0.5, 0.2, 0.12)
	for k in 2:
		var reach := -0.7 + sin(_clock * (7.0 + k)) * 0.16 if working else (-0.45 if not d.load.is_empty() else -0.12 + sin(_clock * 5.0 + k * PI) * 0.06 * _pace)
		_arms[k].rotation.x = lerpf(_arms[k].rotation.x, -reach if awake else 0.1, minf(1.0, dt * 5.0))
	for m in eyes: m.emission_energy_multiplier = lerpf(m.emission_energy_multiplier, (1.6 if fmod(_clock, 4.3) > 0.12 else 0.2) if awake else 0.0, minf(1.0, dt * 12.0))
	_lamp.visible = awake
	_spark.visible = working and fmod(_clock * 9.0 + sin(_clock * 31.0), 2.0) > 1.0
	_spark.light_energy = randf_range(0.6, 3.0)
	_load.visible = not d.load.is_empty()
	if _load.visible: _load.mesh = RockView.chunk_mesh(d.id % 4); _load.material_override = RockView.chunk_material(d.load.ore)
