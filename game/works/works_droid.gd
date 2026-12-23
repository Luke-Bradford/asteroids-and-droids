class_name WorksDroid
extends Node3D
## The four bodies, each the shape of its work. None of them was built to look like a person.

var kind := ""
var eyes: Array[MeshInstance3D] = []
var _legs: Array[Node3D] = []
var _head := Node3D.new()
var _spark := OmniLight3D.new()
var _lamp := SpotLight3D.new()
var _walk := 0.0
var _last := Vector3.INF
var _clock := randf() * 9.0


func setup(what: String) -> void:
	kind = what; var skin := Kit.skin(); var steel := Kit.joint(); var tyre := Kit.tyre(); var b := Batch.new()
	match kind:
		"repair":
			# Low, four limbs, a tool roll on its back, three lenses that never matched.
			b.box(skin, Kit.at(0, 0.52, 0.02), Vector3(0.44, 0.24, 0.62), Kit.PAINT_PALE * 0.9, 0.06); b.box(skin, Kit.at(0, 0.68, 0.12), Vector3(0.34, 0.12, 0.36), Kit.PAINT_WARN * 0.8, 0.03)
			for k in 5: b.cyl(steel, Kit.at(-0.13 + k * 0.065, 0.78, 0.12, 0, 90), 0.02, 0.3, Kit.STEEL, 8)
			for s: float in [-1, 1]:
				for f: float in [-1, 1]: _leg(Vector3(s * 0.24, 0.52, f * 0.24), Vector3(s * 0.2, 0.16, f * 0.12), Vector3(s * 0.26, -0.5, f * 0.2), 0.035, skin, steel)
			_head.position = Vector3(0, 0.76, -0.36); _face(skin, steel, [[0.0, 0.05, Color(1, 0.72, 0.35)], [-0.1, 0.03, Color(1, 0.5, 0.2)], [0.095, 0.022, Color(0.35, 0.8, 1)]], Vector3(0.32, 0.17, 0.2))
		"hauler":
			b.box(skin, Kit.at(0, 0.62, 0), Vector3(1.5, 0.22, 2.3), Kit.PAINT_WARN * 0.8, 0.05); b.box(steel, Kit.at(0, 0.75, 0.1), Vector3(1.36, 0.06, 2.0), Kit.STEEL * 0.6, 0.01)
			for s: float in [-1, 1]:
				b.extrude(tyre, Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3(s * 0.72 + 0.17, 0, 0)), PackedVector2Array([Vector2(-1.2, 0.3), Vector2(-0.95, 0), Vector2(0.95, 0), Vector2(1.2, 0.3), Vector2(1.0, 0.56), Vector2(-1.0, 0.56)]), 0, 0.34, Kit.BLACK * 1.5)
				for k in 5: b.cyl(steel, Kit.at(s * 0.9, 0.27, -0.8 + k * 0.4, 0, 0, 90), 0.17, 0.04, Kit.STEEL, 16)
				b.box(steel, Kit.at(s * 0.5, 0.45, -1.45), Vector3(0.16, 0.08, 0.9), Kit.STEEL, 0.02)
			# Behind the bed: power pack, cooling fins, cable drums and a frame to be lifted by.
			b.box(skin, Kit.at(0, 0.96, 0.92), Vector3(0.74, 0.42, 0.34), Hull.PRIMER * 1.1, 0.04)
			for k in 9: b.box(steel, Kit.at(-0.3 + k * 0.075, 0.98, 1.12), Vector3(0.018, 0.34, 0.12), Kit.STEEL * 0.7, 0.003)
			for s: float in [-1, 1]:
				b.lathe(steel, Kit.at(s * 0.4, 0.98, 0.95, 0, 0, 90), PackedVector2Array([Vector2(0.17, -0.02), Vector2(0.17, 0.0), Vector2(0.10, 0.01), Vector2(0.10, 0.19), Vector2(0.17, 0.2), Vector2(0.17, 0.22)]) if s < 0 else PackedVector2Array([Vector2(0.17, -0.22), Vector2(0.17, -0.2), Vector2(0.10, -0.19), Vector2(0.10, -0.01), Vector2(0.17, 0.0), Vector2(0.17, 0.02)]), Hull.SAFETY * 0.7, 20)
				b.pipe(steel, PackedVector3Array([Vector3(s * 0.68, 0.72, 1.06), Vector3(s * 0.68, 1.34, 1.06), Vector3(s * 0.68, 1.34, 0.5), Vector3(s * 0.68, 0.74, 0.1)]), 0.03, Hull.SAFETY, 10, 0.12)
				b.cyl(Kit.glow(Color(1, 0.12, 0.04), 2.5), Kit.at(s * 0.58, 0.64, 1.16, 0, 90), 0.04, 0.02, Color.WHITE, 12)
				b.pipe(tyre, PackedVector3Array([Vector3(s * 0.2, 0.8, 0.8), Vector3(s * 0.3, 0.86, 0.3), Vector3(s * 0.42, 0.78, -0.5)]), 0.022, Kit.BLACK, 8, 0.1)
				for k in 4: b.box(skin, Kit.at(s * (0.56 - k * 0.0), 0.79, -0.9 + k * 0.4), Vector3(0.1, 0.05, 0.12), Hull.FRAME, 0.01)
			b.pipe(steel, PackedVector3Array([Vector3(-0.68, 1.34, 1.06), Vector3(0.68, 1.34, 1.06)]), 0.03, Hull.SAFETY, 10); b.box(skin, Kit.at(0, 0.62, 1.17), Vector3(1.4, 0.16, 0.04), Kit.BLACK * 2, 0.01)
			for k in 7: b.box(skin, Kit.at(-0.6 + k * 0.2, 0.62, 1.195, 0, 0, 35), Vector3(0.05, 0.17, 0.006), Hull.SAFETY * 1.2, 0.0, 0.0)
			b.cyl(steel, Kit.at(0.55, 1.1, -0.95), 0.03, 0.7, Kit.STEEL, 8); _head.position = Vector3(0.55, 1.48, -0.95); _face(skin, steel, [[0.0, 0.045, Color(1, 0.6, 0.2)]], Vector3(0.18, 0.14, 0.16))
		"welder":
			b.cyl(skin, Kit.at(0, 0.5, 0), 0.26, 0.22, Kit.PAINT * 1.1, 20, 0.05); b.cyl(steel, Kit.at(0, 0.64, 0.05), 0.14, 0.12, Kit.COPPER, 16)
			for k in 6: var a := TAU * k / 6.0 + 0.52; _leg(Vector3(cos(a) * 0.24, 0.5, sin(a) * 0.24), Vector3(cos(a) * 0.34, 0.26, sin(a) * 0.34), Vector3(cos(a) * 0.62, -0.48, sin(a) * 0.62), 0.024, skin, steel)
			b.pipe(steel, PackedVector3Array([Vector3(0, 0.62, -0.1), Vector3(0, 0.95, -0.3), Vector3(0, 0.6, -0.62)]), 0.028, Kit.STEEL, 10); b.cyl(Kit.glow(Color(0.5, 0.85, 1), 3.0), Kit.at(0, 0.56, -0.64, 0, 40), 0.018, 0.06, Color.WHITE, 8); _head.position = Vector3(0, 0.52, -0.27); _face(skin, steel, [[-0.05, 0.026, Color(0.4, 0.9, 1)], [0.05, 0.026, Color(0.4, 0.9, 1)]], Vector3(0.18, 0.1, 0.08))
		"canary":
			var ball := SphereMesh.new(); ball.radius = 0.13; ball.height = 0.26; var m := MeshInstance3D.new(); m.mesh = ball; var paint := StandardMaterial3D.new(); paint.albedo_color = Color(0.36, 0.22, 0.035); paint.metallic = 0.3; paint.roughness = 0.5; m.material_override = paint; add_child(m)
			for k in 16: b.box(steel, Transform3D(Basis(Vector3.UP, k * TAU / 16), Vector3.ZERO) * Kit.at(0.22, 0, 0), Vector3(0.03, 0.05, 0.09), Kit.STEEL, 0.008)
			for k in 3: b.box(steel, Transform3D(Basis(Vector3.UP, k * TAU / 3 + 0.5), Vector3.ZERO) * Kit.at(0.17, 0, 0), Vector3(0.1, 0.015, 0.02), Kit.STEEL, 0.004)
			_head.position = Vector3(0, 0, -0.08); _face(skin, steel, [[0.0, 0.05, Color(1, 0.8, 0.4)]], Vector3(0.05, 0.05, 0.05))
	add_child(b.build("Body")); add_child(_head)
	_spark.light_color = Color(0.6, 0.85, 1); _spark.omni_range = 5; _spark.visible = false; _spark.position = Vector3(0, 0.6, -0.8); add_child(_spark)
	_lamp.light_color = Color(1, 0.88, 0.7); _lamp.light_energy = 3.0; _lamp.spot_range = 14; _lamp.spot_angle = 32; _lamp.position = _head.position + Vector3(0, 0, -0.2); _lamp.distance_fade_enabled = true; _lamp.distance_fade_begin = 40; add_child(_lamp)


## Neither exists on a probe, which nothing on the deck can bump into.
var _body: AnimatableBody3D
var _shape: CollisionShape3D
var _aside := 0.0


## Other droids are solid. One that is leaned on for a moment lets you by.
func make_solid(radius: float) -> void:
	if kind == "canary": return
	_body = AnimatableBody3D.new(); _shape = CollisionShape3D.new()
	var c := CylinderShape3D.new(); c.radius = radius; c.height = 0.9; _shape.shape = c; _shape.position.y = 0.5; _body.add_child(_shape); _body.collision_layer = WorksView.BODIES; _body.collision_mask = 0; _body.sync_to_physics = false; add_child(_body)


func give_way(pressed: bool, by: Vector3, radius: float) -> void:
	if _shape == null: return
	if pressed and by.distance_to(position) < 1.8: _aside = 1.6
	# One that has driven into you must never hold you there: it stays out of the way
	# until the two of you are clear of each other.
	if Vector2(by.x - position.x, by.z - position.z).length() < (_shape.shape as CylinderShape3D).radius + radius + 0.02 and absf(by.y - position.y) < 1.2 and (_aside > 0.0 or Vector2(by.x - position.x, by.z - position.z).length() < (_shape.shape as CylinderShape3D).radius + radius - 0.08): _aside = maxf(_aside, 0.25)


func _leg(hip: Vector3, knee: Vector3, foot: Vector3, r: float, skin: Material, steel: Material) -> void:
	var n := Node3D.new(); n.position = hip; var b := Batch.new(); b.pipe(skin, PackedVector3Array([Vector3.ZERO, knee]), r, Kit.PAINT, 8); b.pipe(steel, PackedVector3Array([knee, foot]), r * 0.75, Kit.STEEL, 8); b.cyl(steel, Kit.at(knee.x, knee.y, knee.z, 0, 0, 90), r * 1.5, r * 2.4, Kit.STEEL * 0.8, 10); b.cyl(steel, Kit.at(foot.x, foot.y, foot.z), r * 1.7, 0.03, Kit.BLACK * 2, 10); n.add_child(b.build("Leg")); add_child(n); _legs.append(n)


func _face(skin: Material, steel: Material, lenses: Array, size: Vector3) -> void:
	var b := Batch.new(); b.box(skin, Transform3D(), size, Kit.PAINT_PALE * 0.9, 0.03)
	for l: Array in lenses:
		b.cyl(steel, Kit.at(l[0], 0, -size.z / 2 - 0.01, 0, 90), l[1] * 1.35, 0.05, Kit.STEEL * 0.6, 16)
		var m := MeshInstance3D.new(); var ball := SphereMesh.new(); ball.radius = l[1]; ball.height = l[1] * 2; m.mesh = ball; m.position = Vector3(l[0], 0, -size.z / 2 - 0.03); m.scale.z = 0.5; var g := StandardMaterial3D.new(); g.albedo_color = Color(0.02, 0.02, 0.03); g.roughness = 0.08; g.emission_enabled = true; g.emission = l[2]; g.emission_energy_multiplier = 1.8; m.material_override = g; eyes.append(m); _head.add_child(m)
	_head.add_child(b.build("Face"))


func follow(d: Dictionary, working: bool, dt: float) -> void:
	_aside = maxf(0.0, _aside - dt); if _shape != null: _shape.disabled = _aside > 0.0 or get_meta("layer", 1) == 2
	_clock += dt; var at: Vector3 = d.at; var moved := 0.0 if _last == Vector3.INF else at.distance_to(_last); _last = at; _walk += minf(moved, 0.5) * (7.0 if kind != "hauler" else 0.0); var pace := clampf(moved / maxf(dt, 0.001), 0.0, 1.0)
	position = at; rotation = Vector3(0, d.yaw, 0)
	if kind == "welder" and at.y > 1.0: rotation = Vector3(0, -PI / 2, 0); rotate_object_local(Vector3.RIGHT, PI / 2.2)
	if kind == "canary": position.y += sin(_clock * 2.0) * 0.05
	for k in _legs.size(): var step := sin(_walk + (k % 2) * PI + k * 0.4) * pace; _legs[k].rotation = Vector3(step * 0.3, step * 0.16, 0) if d.awake else Vector3(0, 0, signf(_legs[k].position.x) * 0.4)
	if not d.awake: position.y -= 0.12 if kind != "canary" else 0.0
	_head.rotation = Vector3(-0.1, sin(_clock * 0.8) * 0.5 * (1.0 - pace), 0) if d.awake else Vector3(-0.6, 0.15, 0)
	for e in eyes: (e.material_override as StandardMaterial3D).emission_energy_multiplier = (1.8 if fmod(_clock, 4.7) > 0.12 else 0.2) if d.awake else 0.0
	_lamp.visible = d.awake; _spark.visible = working and randf() > 0.4; _spark.light_energy = randf_range(1, 5)
