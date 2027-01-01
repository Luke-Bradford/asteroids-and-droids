class_name MillLength
extends MillItem
## Steel as a thing in the hall: as long as it is, held where it is pinned, and coming down when it is not.

## Seconds a pin is asked for more than it has before it lets go: time to hear it, and to step back.
const NOTICE := 1.3
const HOT := 7.0

var steel: Dictionary
## How hard things fall where it is, beside in the hall.
var falls := 1.0
## Whether its pins hold it dead still, and how near the hardest worked one is to its limit.
var held := false
var worst := 0.0
var _hardest := -1
var _over := 0.0
var _creak := 0.0
var _joints: Array[Node] = []
var _anchor: AnimatableBody3D
var _anchored := 0.0
var _hot: Array = []
var _chains: Array = []
var _skins: Array[ShaderMaterial] = []
var _shines: ShaderMaterial
var _throws: OmniLight3D


func setup(_hall: MillHall, n: int, what: Dictionary) -> void:
	id = n; kind = what.kind; steel = what.steel; model = MeshInstance3D.new(); model.mesh = SteelMesh.build(steel); model.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(model)
	var aired: bool = not MillPick.out(what.at) and not steel.parts.any(func(p: Dictionary) -> bool: return p.p in MillPick.HERS)
	for k in model.mesh.get_surface_count(): model.set_surface_override_material(k, SteelMesh.skin(model.mesh.surface_get_material(k).resource_name, 0.55 if aired else 0.25, aired))
	for p: Dictionary in steel.parts:
		var c := CollisionShape3D.new(); var h := MillSteel.half(p) * 2.0; c.transform = Transform3D(Basis(p.turn as Quaternion), p.at)
		if p.p in ["girder", "beam", "stave", "plank", "gore"]: var b := BoxShape3D.new(); b.size = h; c.shape = b
		else: var r := CylinderShape3D.new(); r.radius = h.y * 0.5; r.height = p.l; c.shape = r; c.transform.basis *= Basis(Vector3.BACK, PI / 2)
		add_child(c)
		if p.p == "lead" and p.full: _runs(p)
		if p.p == "chain": var m := MultiMeshInstance3D.new(); m.multimesh = SteelMesh.chain(p); m.material_override = Hall.paint("iron", true, 0.4); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m); _chains.append([m, p])
	size = 0.0
	for p: Dictionary in steel.parts: size = maxf(size, (p.at as Vector3).length() + p.l * 0.5)
	mass = maxf(0.5, MillSteel.weigh(steel)); collision_layer = 2; collision_mask = 1 | 2 | 4; contact_monitor = true; max_contacts_reported = 4; continuous_cd = size < 0.25; _damps = Vector2(0.12, 0.7); linear_damp = _damps.x; angular_damp = _damps.y
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; center_of_mass = Vector3.ZERO; var g := PhysicsMaterial.new(); g.friction = 0.8; g.bounce = 0.04; physics_material_override = g
	MillBoats.lamps(self, steel); freeze_mode = RigidBody3D.FREEZE_MODE_STATIC; transform = Transform3D(Basis(what.turn as Quaternion), what.at); can_sleep = true; body_entered.connect(_touched); if MillPick.out(position): _lit(); afloat()


## What runs through a lead shows on it, as on any cable, for as long as what it feeds is on.
const TURNS := 2.2
var _live: Array = []
func _runs(p: Dictionary) -> void:
	var m := MeshInstance3D.new(); var at := PackedVector3Array(); var uv := PackedVector2Array(); var many := maxi(2, ceili(p.l / 0.05)); var r: float = MillSteel.half(p).y + 0.0015; var of := Transform3D(Basis(p.turn as Quaternion), p.at)
	# Three of them, so that one is to be seen from wherever one stands.
	for strand in 3:
		for k in many:
			for q: Array in [[0, -1.0], [0, 1.0], [1, -1.0], [1, -1.0], [0, 1.0], [1, 1.0]]:
				var x: float = p.l * (float(k + int(q[0])) / many - 0.5); var a: float = (p.run + x) * TURNS + float(q[1]) * 0.22 + strand * TAU / 3.0
				at.append(of * (SteelMesh._bend("lead", p.run + x) + Vector3(x, 0, 0) + Vector3(0, cos(a), sin(a)) * r)); uv.append(Vector2(q[1], p.run + x))
	var all: Array = []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = at; all[Mesh.ARRAY_TEX_UV] = uv; var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); m.mesh = mesh
	var skin := ShaderMaterial.new(); skin.shader = load("res://kit/live_line.gdshader"); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; add_child(m); _live.append([m, p])
func carries(on: bool) -> void: for l: Array in _live: (l[0] as MeshInstance3D).visible = on and l[1].full
func shows_live() -> bool: return _live.any(func(l: Array) -> bool: return (l[0] as MeshInstance3D).visible)


func _exit_tree() -> void: _unpin()
## Of part `k`, the place nearest to `p`. Its shapes are its parts, in the same order.
func nearest(k: int, p: Vector3) -> Vector3: var q: Dictionary = steel.parts[k]; var along := Basis(q.turn as Quaternion).x * (q.l as float) * 0.5; return to_global(Geometry3D.get_closest_point_to_segment(to_local(p), (q.at as Vector3) - along, (q.at as Vector3) + along))
func pinned() -> bool: return not (steel.pins as Array).is_empty()


## Hang it as its pins say: dead still if they hold it every way, swinging if they do not, loose if there are none.
func hang(raised: float) -> void:
	_unpin(); held = is_held(); freeze = held
	# What is fast to a rock can be held to, and stood on, as the ship can.
	collision_layer = 2 | 1 if held and _out else 2
	if held: linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO; _judge([]); return
	sleeping = false; _judge([])
	for p: Dictionary in steel.pins:
		# Put in where it belongs, never moved there: to the physics a thing set down at the hall's end and moved has flown the distance in a tick.
		var j := PinJoint3D.new(); j.position = (get_parent() as Node3D).to_local(to_global(p.at)); get_parent().add_child(j)
		if p.to == "winch":
			_anchor = AnimatableBody3D.new(); _anchor.sync_to_physics = false; _anchor.collision_layer = 0; _anchor.collision_mask = 0; _anchor.position = (get_parent() as Node3D).to_local(j.global_position); get_parent().add_child(_anchor); _anchored = raised; _joints.append(_anchor); j.node_a = j.get_path_to(_anchor); j.node_b = j.get_path_to(self)
		else: j.node_a = j.get_path_to(self)
		_joints.append(j)


## Only what is fixed to the ship. A chain that hangs from the hoist holds nothing still.
func _fixed() -> Dictionary: return MillSteel.whole(steel.parts, steel.joins, (steel.pins as Array).filter(func(p: Dictionary) -> bool: return p.to == "hull"))
## Every place where it is fast to the ship. Three pins side by side are one foot.
const FOOT := 0.4
func feet() -> Array[Vector3]:
	var out: Array[Vector3] = []
	for p: Dictionary in _fixed().pins: var at: Vector3 = p.at; if not out.any(func(q: Vector3) -> bool: return q.distance_to(at) < FOOT): out.append(at)
	for k in out.size(): out[k] = to_global(out[k])
	return out
func on_winch() -> bool: return (steel.pins as Array).any(func(p: Dictionary) -> bool: return p.to == "winch")


func _unpin() -> void:
	for j in _joints: if is_instance_valid(j): j.queue_free()
	_joints.clear(); _anchor = null


## Which length each pin is in, as long as there are as many of both.
var _in := PackedInt32Array()
var _in_of := Vector2i(-1, -1)
## What each pin bears now.
func _strong() -> Array[float]:
	var pins: Array = steel.pins; var many := Vector2i(pins.size(), (steel.parts as Array).size()); var out: Array[float] = []
	if many != _in_of: _in_of = many; _in.clear(); for p: Dictionary in pins: _in.append(MillSteel.nearest(steel, p.at)[0])
	for k in pins.size(): out.append(MillSteel.bears_in(steel, pins[k], _in[k]))
	return out


## Asked of every steel at every tick, and the answer is the last one unless something has moved, warmed or been set down.
var _asked: Array = []
func _judge(extra: Array) -> void:
	var strong := _strong(); var ask := [global_basis, falls, extra.duplicate(true), strong, hauled]
	if ask == _asked: return
	_asked = ask; worst = 0.0; _hardest = -1
	if hauled > 0.0: _judge_hauled(extra, strong); return
	var l := MillSteel.loads(steel, global_basis, extra, MillSteel.G * falls, strong)
	for k: int in strong.size(): var f: float = l.each[k] / strong[k]; if f > worst: worst = f; _hardest = k


## With the hoist pulling at its chain, in kilograms, what holds it to the ship has that to bear as well, and the chain holds nothing.
var hauled := 0.0
func _judge_hauled(extra: Array, strong: Array[float]) -> void:
	var of := PackedInt32Array(); var some: Array[float] = []; var pins: Array = []; var all := extra.duplicate()
	for k: int in strong.size():
		if steel.pins[k].to == "winch": all.append([steel.pins[k].at, -hauled])
		else: of.append(k); some.append(strong[k]); pins.append(steel.pins[k])
	var l := MillSteel.loads(MillSteel.whole(steel.parts, steel.joins, pins), global_basis, all, MillSteel.G * falls, some)
	for k in of.size(): var f: float = l.each[k] / some[k]; if f > worst: worst = f; _hardest = of[k]


## What stands on it is [place in its own space, kilograms]. A pin that has had more than it can bear for
## long enough is told: its number, or -1. `heard` gets the sounds of it on the way there.
func bear(extra: Array, raised: float, dt: float, heard: Array) -> int:
	if _anchor != null: _anchor.position.y += raised - _anchored; if raised != _anchored: sleeping = false
	_anchored = raised
	if not pinned() or falls <= 0.0: worst = 0.0; _asked = []; _over = 0.0; return -1
	if held: _judge(extra)
	else:
		# Swinging, a hard stop pulls more than hanging does.
		var hangs := mass * MillSteel.G; for e: Array in extra: hangs += e[1] * MillSteel.G
		hangs *= falls
		var per := hangs * (1.0 + linear_velocity.length() * 0.5) / (steel.pins as Array).size(); worst = 0.0; _asked = []; var strong := _strong()
		for k: int in strong.size(): var f := per / strong[k]; if f > worst: worst = f; _hardest = k
		# Wound in against something that will not follow, whatever holds it down is what gives.
		if _anchor != null:
			for k: int in (steel.pins as Array).size():
				if steel.pins[k].to != "winch": continue
				var pulled := to_global(steel.pins[k].at).distance_to(_anchor.global_position); if pulled < 0.12: continue
				for j: int in (steel.pins as Array).size(): if steel.pins[j].to == "hull": worst = maxf(worst, 1.0 + pulled * 4.0); _hardest = j
	_creak -= dt
	if worst > 0.72 and _creak <= 0.0: _creak = randf_range(0.5, 1.1) if worst > 1.0 else randf_range(2.5, 6.0); heard.append(["groan%d" % randi_range(1, 4), to_global(steel.pins[_hardest].at), clampf(worst * 0.55, 0.3, 1.0), randf_range(1.1, 1.5), 16.0])
	_over = _over + dt if worst > 1.0 else 0.0
	if _over < NOTICE / clampf(worst, 1.0, 4.0): return -1
	_over = 0.0; return _hardest


## The ends nearest a cut glow for a while.
func glow(at: Vector3) -> void:
	var near := to_local(at)
	for p: Dictionary in steel.parts:
		if p.p == "chain": continue
		for e in 2:
			var end: Vector3 = p.at + p.turn * Vector3(p.l * (e - 0.5), 0, 0); if end.distance_to(near) > 0.12: continue
			var m := MeshInstance3D.new(); m.mesh = SteelMesh.face(p, e == 1); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var heat := heat_skin(); m.material_override = heat; add_child(m); _hot.append([m, heat, HOT])


static func heat_skin() -> StandardMaterial3D:
	var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.albedo_color = Color(0, 0, 0); return s
static func heat_colour(t: float) -> Color: return Color(4.4 * pow(t, 2.6), 1.6 * pow(t, 4.0), 0.5 * pow(t, 6.0))


## Each drawn frame: hot ends cool, cold steel is white with frost, and a chain wound in is no longer there.
func show_as(winch: Vector3, dt: float) -> void:
	for h: Array in _hot: h[2] -= dt; (h[1] as StandardMaterial3D).albedo_color = heat_colour(clampf(h[2] / HOT, 0.0, 1.0)); if h[2] <= 0.0: (h[0] as Node).queue_free()
	_hot = _hot.filter(func(h: Array) -> bool: return h[2] > 0.0)
	for c: Array in _chains:
		var m: MultiMesh = (c[0] as MultiMeshInstance3D).multimesh; var p: Dictionary = c[1]
		if not on_winch() or held: continue
		var top := to_global(p.at + p.turn * Vector3(p.l * 0.5, 0, 0)); m.visible_instance_count = clampi(m.instance_count - int(maxf(0.0, top.y - winch.y) / (SteelMesh.LINK - 0.002)), 1, m.instance_count)
	var cold := 0.0; for p: Dictionary in steel.parts: cold = maxf(cold, p.cold)
	_frost(cold); _burns(MillSteel.hottest(steel))


## Steel shines from about 800 K up, and lights what is round it well before it stops.
const SHINES := 780.0
func _burns(hot: float) -> void:
	var warm := clampf(inverse_lerp(SHINES, MillSteel.POURED, hot), 0.0, 1.0)
	if warm <= 0.0:
		if _shines != null: model.material_overlay = null; _shines = null; _throws.queue_free(); _throws = null
		return
	if _shines == null:
		_shines = ShaderMaterial.new(); _shines.shader = preload("res://mill/hot.gdshader"); _shines.set_shader_parameter("grime", Hall._dirt()); _shines.set_shader_parameter("half_long", model.mesh.get_aabb().get_longest_axis_size() * 0.5); model.material_overlay = _shines
		_throws = OmniLight3D.new(); _throws.omni_range = 9.0; _throws.light_specular = 0.2; add_child(_throws)
	_shines.set_shader_parameter("warm", warm); _throws.light_energy = 3.5 * pow(warm, 1.6); _throws.light_color = Color(1.0, 0.30, 0.08).lerp(MillCaster.HOT, smoothstep(0.2, 0.8, warm)); _throws.position = global_basis.inverse() * Vector3(0, 0.7, 0)


var _frosted := 0.0
func _frost(cold: float) -> void:
	if absf(cold - _frosted) < 0.02 and not (cold == 0.0 and _frosted > 0.0): return
	_frosted = cold
	for k in model.mesh.get_surface_count():
		if cold == 0.0: model.set_surface_override_material(k, SteelMesh.skin(model.mesh.surface_get_material(k).resource_name, 0.55)); continue
		var m := model.get_surface_override_material(k) as ShaderMaterial; if m == SteelMesh.skin(model.mesh.surface_get_material(k).resource_name, 0.55): m = m.duplicate(); model.set_surface_override_material(k, m)
		m.set_shader_parameter("frost", cold)


## Do its pins to the ship bear it, wherever its weight pulls?
func is_held() -> bool: return MillSteel.loads(_fixed(), global_basis).held
