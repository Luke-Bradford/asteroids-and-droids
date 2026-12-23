class_name WorksWreck
extends Node3D
## One heap of wreckage, or one thing in the way, as separate solid pieces. Bolts wind out
## and drop, welds glow and part, clips tear, cracks open; a freed piece goes with the hand.

const SEEN := 60.0      # beyond this, pieces are not drawn
const NEAR := 11.0      # and beyond this, nor are their fixings

var index := -1
var model := ""
var bodies: Array[StaticBody3D] = []
var fixings: Array[Array] = []
var _rng := RandomNumberGenerator.new()
var _shake := 0.0
var _hot: Array[Array] = []
var _clock := 0.0
static var _meshes := {}


func setup(k: int, data: Dictionary, turn: float) -> void:
	index = k; model = data.model; position = data.at; rotation.y = turn; _rng.seed = k * 131 + 7; name = "Wreck%d" % k
	for p: Dictionary in WorksPieces.of(model):
		var body := StaticBody3D.new(); body.transform = p.at; var c := CollisionShape3D.new(); var shape := BoxShape3D.new(); shape.size = (p.size as Vector3).max(Vector3.ONE * 0.05); c.shape = shape; body.add_child(c)
		if p.look == "rock":
			var m := MeshInstance3D.new(); m.mesh = RockView.mesh_of(k + bodies.size()); m.material_override = WorksView.stone(0.5); m.scale = p.size * 0.56; body.add_child(m)
		else: var b := Batch.new(); Props.piece(b, p.look, p.size, _rng); body.add_child(b.build("Mesh"))
		for m: GeometryInstance3D in body.find_children("*", "GeometryInstance3D", true, false): m.visibility_range_end = SEEN
		add_child(body); bodies.append(body); var row: Array[MeshInstance3D] = []
		for h: Dictionary in p.holds:
			var f := MeshInstance3D.new(); f.mesh = _fixing(h.kind); f.visibility_range_end = NEAR; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var up: Vector3 = h.out; var along: Vector3 = (p.at as Transform3D).basis[(p.size as Vector3).max_axis_index()]; along = (along - up * along.dot(up)).normalized() if absf(along.dot(up)) < 0.95 else up.cross(Vector3(0.3, 0.8, 0.5)).normalized()
			f.transform = Transform3D(Basis(along, up, along.cross(up)), h.at); f.set_meta("rest", f.transform); add_child(f); row.append(f)
		fixings.append(row)


static func _fixing(kind: String) -> Mesh:
	if _meshes.has(kind): return _meshes[kind]
	var b := Batch.new()
	match kind:
		"bolt": b.cyl(Kit.joint(), Kit.at(0, 0.004, 0), 0.034, 0.008, Kit.STEEL * 0.8, 16, 0.002); b.cyl(Kit.joint(), Kit.at(0, 0.02, 0), 0.022, 0.026, Kit.STEEL * 1.5, 6, 0.004); b.cyl(Kit.joint(), Kit.at(0, -0.03, 0), 0.010, 0.07, Kit.STEEL, 8)
		"weld": b.cyl(Kit.joint(), Kit.at(0, 0.0, 0, 0, 0, 90), 0.015, 0.082, Kit.STEEL * 1.25, 8, 0.005); b.cyl(Kit.joint(), Kit.at(0.02, 0.004, 0, 0, 0, 90), 0.017, 0.02, Kit.STEEL * 1.4, 8, 0.004)
		"clip": b.box(Kit.joint(), Kit.at(0, 0.012, 0), Vector3(0.045, 0.03, 0.17), Hull.SAFETY, 0.008); b.cyl(Kit.joint(), Kit.at(0, 0.03, 0.055), 0.014, 0.018, Kit.STEEL * 1.4, 6)
		"crack": b.box(Kit.rubber(), Kit.at(0, 0.03, 0, 0, 0, 14), Vector3(0.2, 0.03, 0.022), Color(0.004, 0.004, 0.004), 0.0, 0.0); b.box(Kit.rubber(), Kit.at(0.11, 0.03, 0.03, 40, 0, 0), Vector3(0.1, 0.03, 0.014), Color(0.004, 0.004, 0.004), 0.0, 0.0)
	var made := b.build(kind, false); _meshes[kind] = made.mesh; made.free(); return _meshes[kind]


func where(p: int, h: int) -> Vector3: return fixings[p][h].global_position if h >= 0 else bodies[p].global_position
func rattle(much: float) -> void: _shake = maxf(_shake, much)


## Show how things stand. `to` says where whoever took a piece has it. Returns what gave way
## since last time, each [kind of fixing or "piece", where].
func keep(s: Dictionary, to: Callable, dt: float) -> Array:
	_clock += dt; var gave: Array = []; var list := WorksPieces.of(model); _shake = maxf(0.0, _shake - dt * 3.0)
	for p in bodies.size():
		var body := bodies[p]
		if body.process_mode == Node.PROCESS_MODE_DISABLED: continue
		for h in fixings[p].size():
			var f: MeshInstance3D = fixings[p][h]; var done: float = s.holds[p][h] if s.pieces[p] else 1.0
			if f.has_meta("done") or done == 0.0: continue
			var kind: String = list[p].holds[h].kind; var rest: Transform3D = f.get_meta("rest")
			match kind:
				"bolt": f.transform = rest * Transform3D(Basis(Vector3.UP, -done * 14.0), Vector3(0, done * 0.05, 0))
				"weld": _glow(f, done * 7.0)
				"clip": f.transform = rest * Transform3D(Basis(Vector3.RIGHT, done * 0.5), Vector3(0, done * 0.05, 0))
				"crack": f.transform = rest * Transform3D(Basis.from_scale(Vector3(1.0 + done * 0.4, 1.0, 1.0 + done * 2.0)), Vector3.ZERO)
			if done < 1.0: continue
			f.set_meta("done", true); gave.append([kind, f.global_position])
			if kind == "weld": _hot.append([f, 7.0]); f.transform = rest * Transform3D(Basis.from_scale(Vector3(1, 0.5, 0.7)), Vector3(0, -0.006, 0))
			elif kind != "crack": f.visible = false
		if not s.pieces[p]:
			gave.append(["piece", body.global_position]); body.process_mode = Node.PROCESS_MODE_DISABLED; (body.get_child(0) as CollisionShape3D).disabled = true; _shake = 0.5
			for f: MeshInstance3D in fixings[p]: f.visible = false
			_take(body, to)
		else: body.position = (list[p].at as Transform3D).origin + Vector3(_rng.randf_range(-1, 1), _rng.randf_range(-0.3, 1), _rng.randf_range(-1, 1)) * 0.005 * _shake
	for k in range(_hot.size() - 1, -1, -1):
		_hot[k][1] = float(_hot[k][1]) - dt * (0.6 + float(_hot[k][1]) * 0.9); _glow(_hot[k][0], maxf(0.0, _hot[k][1]))
		if _hot[k][1] <= 0.0: _hot.remove_at(k)
	return gave


## White, then orange, then a dull red that takes its time to go.
func _glow(f: MeshInstance3D, heat: float) -> void:
	var m := f.material_override as StandardMaterial3D
	if m == null: m = StandardMaterial3D.new(); m.albedo_color = Color(0.03, 0.025, 0.022); m.roughness = 0.6; m.metallic = 0.6; m.emission_enabled = true; f.material_override = m
	m.emission = Color(1, 0.12, 0.02).lerp(Color(1, 0.75, 0.45), clampf(heat / 6.0, 0, 1)); m.emission_energy_multiplier = heat


## Out of the heap, held up to look at, then stowed.
func _take(body: StaticBody3D, to: Callable) -> void:
	var from := body.global_transform; var t := create_tween()
	t.tween_method(func(x: float) -> void:
		var hand: Transform3D = to.call(); var show := hand.translated_local(Vector3(0, -0.12, -0.85)); var stow := hand.translated_local(Vector3(0.1, -0.9, 0.25))
		var a := smoothstep(0.0, 0.45, x); var z := smoothstep(0.62, 1.0, x); var at := from.origin.lerp(show.origin, a).lerp(stow.origin, z)
		body.global_transform = Transform3D(from.basis.orthonormalized().slerp((hand.basis * Basis(Vector3.UP, 0.5)).orthonormalized(), a * 0.6).scaled(Vector3.ONE * lerpf(1.0, 0.45, maxf(a * 0.5, z))), at), 0.0, 1.0, 1.0)
	t.tween_callback(func() -> void: body.visible = false)
