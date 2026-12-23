class_name MillReclaim
extends Node3D
## Where the ship eats: a mouth in the hull with its tongue out along the deck. Whatever lies on the tongue
## waits its turn there, so the tongue is the queue. Past the skin of held air a thing is lifted, and light
## takes it apart. Nothing touches it. The node stands as the wall does, z out into the hall; "along" is how
## far in a thing has come, so it is minus z.

signal bitten(item: MillItem)
signal eaten(id: int)

const TOP := 0.35
const START := -8.4
const LIPS := -0.95
const PLATE := 0.4
const PACE := 0.7
## Where a thing is held while it is taken apart.
const HELD := Vector3(0, 2.45, 1.75)
const RINGS: Array[float] = [-1.05, -2.15, -3.25]
## Where each material goes on into the ship: metal, copper, chips, resin.
const VEINS: Array[Vector3] = [Vector3(1.0, 3.55, -5.0), Vector3(-1.0, 3.55, -5.0), Vector3(-1.0, 1.55, -5.0), Vector3(1.0, 1.55, -5.0)]
const GLOWS: Array[Color] = [Color(0.70, 0.82, 1.0), Color(1.0, 0.45, 0.16), Color(0.25, 1.0, 0.60), Color(1.0, 0.72, 0.18)]
## The skin of air keeps droids out. Nothing else is on this layer.
const KEEP_OUT := 16

var id := ""
## What it has hold of, or -1, and what is on the tongue behind that.
var eating := -1
var waiting: Array[int] = []
var moving := false
var _done := 0.0
var _takes := 1.0
var _belt: StaticBody3D
var _lip: StaticBody3D
var _plates: Node3D
var _plates_at := Vector3.ZERO
var _rings: Array[Node3D] = []
var _veil := ShaderMaterial.new()
var _pushed := Vector3.ZERO
var _beams: Array[MeshInstance3D] = []
var _light := OmniLight3D.new()
var _heart := OmniLight3D.new()
## The furnace seen from the hall: light thrown out through the turning rings, and their shadows with it.
var _glare := SpotLight3D.new()
var _streams: Array[GPUParticles3D] = []
var _skins: Array[ShaderMaterial] = []
var _bare: Array = []
var _run := 0.0
var _clock := 0.0


func build(hall: MillHall, name_: String) -> MeshInstance3D:
	id = name_; var m: Dictionary = MillMap.MACHINES[id]; position = m.at; rotation_degrees.y = m.yaw; var shell := hall.put("Maw", position, m.yaw); hall.put("Tongue", position, m.yaw); _plates = hall.put("TongueTop", position, m.yaw, true); _plates_at = position
	for k in 3: _rings.append(hall.put("MawRing", MillMap.place(id, Vector3(0, 2.55, RINGS[k])), m.yaw, true)); (_rings[-1] as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var veil := MeshInstance3D.new(); veil.mesh = hall.pieces.Veil; _veil.shader = load("res://kit/veil.gdshader"); veil.material_override = _veil; veil.position = Vector3(0, 0, 0.92); veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; veil.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(veil)
	_glow(); _solid(); return shell


func _glow() -> void:
	for l: Array in [[_light, Vector3(0, 2.6, -1.6), Color(0.55, 0.85, 1.0), 6.5], [_heart, Vector3(0, 2.55, -4.1), Color(1.0, 0.40, 0.12), 9.0]]:
		var o: OmniLight3D = l[0]; o.position = l[1]; o.light_color = l[2]; o.omni_range = l[3]; o.omni_attenuation = 1.1; o.light_energy = 0.0; o.light_size = 0.2; o.light_specular = 0.4; add_child(o)
	_glare.position = Vector3(0, 2.55, -4.7); _glare.rotation.y = PI; _glare.light_color = Color(1.0, 0.56, 0.27); _glare.spot_range = 15.0; _glare.spot_angle = 34.0; _glare.spot_attenuation = 0.7; _glare.light_size = 0.25; _glare.light_energy = 0.0; _glare.shadow_enabled = true; _glare.light_volumetric_fog_energy = 2.4; add_child(_glare)
	var thin := CylinderMesh.new(); thin.top_radius = 0.006; thin.bottom_radius = 0.012; thin.height = 1.0; thin.radial_segments = 6; thin.rings = 1; thin.cap_top = false; thin.cap_bottom = false
	var hot := StandardMaterial3D.new(); hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hot.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; hot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; hot.albedo_color = Color(0.9, 1.5, 1.9); hot.cull_mode = BaseMaterial3D.CULL_DISABLED; thin.material = hot
	for k in 8: var b := MeshInstance3D.new(); b.mesh = thin; b.visible = false; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(b); _beams.append(b)
	# What comes off goes on into the ship, each kind to its own mouth.
	for k in 4:
		var p := MillView.burst(GLOWS[k], 3.2, 60, 0.95, 1.0, 0.0, 0.009); var m := p.process_material as ParticleProcessMaterial; var way := VEINS[k] - Vector3(HELD.x, HELD.y, -HELD.z)
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 0.28; m.direction = way.normalized(); m.spread = 5.0; m.initial_velocity_min = way.length() / 0.95 * 0.8; m.initial_velocity_max = way.length() / 0.95 * 1.05; p.position = Vector3(HELD.x, HELD.y, -HELD.z); add_child(p); _streams.append(p)


func _solid() -> void:
	_belt = MillSolid.box(self, Vector3(2.62, 0.3, 7.6), Vector3(0, TOP - 0.15, 3.6)); var grip := PhysicsMaterial.new(); grip.friction = 0.9; _belt.physics_material_override = grip
	var run := Vector2(1.0, TOP); _lip = MillSolid.box(self, Vector3(2.62, 0.2, run.length() + 0.04), Vector3(0, TOP * 0.5 - 0.1, -START - 0.5), Vector3(atan2(run.y, run.x), 0, 0))
	for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(0.34, TOP + 0.11, 5.3), Vector3(s * 1.47, (TOP + 0.11) * 0.5, 4.7))
	var keep := MillSolid.box(self, Vector3(3.7, 4.6, 0.2), Vector3(0, 2.3, 0.98)); keep.collision_layer = KEEP_OUT


## Where on it something is: across, up, along.
func _along(t: MillItem) -> Vector3: var p := to_local(t.to_global(t.center_of_mass)); return Vector3(p.x, p.y, -p.z)
func holds(at: Vector3) -> bool: var p := to_local(at); return absf(p.x) < 1.6 and -p.z > START - 0.2 and -p.z < 5.0 and p.y > 0.0 and p.y < 5.0
## Room to put something down on the near end.
func room(things: Dictionary) -> bool: return waiting.all(func(n: int) -> bool: return not things.has(n) or _along(things[n]).z > -4.4)


func step(things: Dictionary, sim: MillSim, dt: float) -> void:
	waiting.clear(); var first := INF; var next := -1
	for n: int in things:
		var t: MillItem = things[n]; if n == eating or t.freeze or not holds(t.to_global(t.center_of_mass)): continue
		var p := _along(t); if p.y < TOP or p.z < START + 0.3: continue
		waiting.append(n)
		if not t.carried and LIPS - p.z < first: first = LIPS - p.z; next = n
	waiting.sort_custom(func(a: int, b: int) -> bool: return _along(things[a]).z > _along(things[b]).z)
	# While it has hold of something the tongue brings up the next as far as the lips, and waits.
	var on := sim.working(id); moving = on and next >= 0 and (eating < 0 or first > (things[next] as MillItem).size + 0.25); var pace := PACE * (sim.pace(id) if on else 0.0)
	# The slope is driven too, or a heavy thing would hang half on.
	_belt.constant_linear_velocity = basis * Vector3(0, 0, -pace) if moving else Vector3.ZERO; _lip.constant_linear_velocity = basis * Vector3(0, TOP, -1.0) * pace if moving else Vector3.ZERO
	if moving:
		_run = fposmod(_run + pace * dt, PLATE)
		for n in waiting: (things[n] as MillItem).sleeping = false
	if on and eating < 0 and next >= 0 and first < 0.15: eating = next; _done = 0.0; var t: MillItem = things[next]; _takes = 2.4 + t.mass / 22.0; t.stand(t.transform); _dress(t); bitten.emit(t)
	if eating >= 0 and not things.has(eating): eating = -1
	if eating < 0: return
	# Held in the middle of the rings and turned over slowly. With no power it sinks, whole or not, until there is some.
	var t: MillItem = things[eating]; var p := _along(t); var to := HELD if on else Vector3(HELD.x, 0.8, HELD.z); var by := (to - p) * minf(1.0, dt * (2.6 if on else 0.8)); t.global_position += basis * Vector3(by.x, by.y, -by.z)
	if not on: return
	_done += dt * sim.pace(id); var middle := t.to_global(t.center_of_mass); var turned := Basis(basis * Vector3(0.35, 1.0, 0.2).normalized(), dt * 0.9); t.global_transform = Transform3D(turned * t.global_basis, middle + turned * (t.global_position - middle))
	if _done >= _takes: var gone := eating; eating = -1; _skins.clear(); _bare.clear(); eaten.emit(gone)


## How much of what it holds has been taken, 0 to 1. The first part of the time goes on lifting it.
func _gone() -> float: return clampf((_done / _takes - 0.22) / 0.74, 0.0, 1.0) if eating >= 0 else 0.0


## Dress a thing in a skin that can come away.
func _dress(t: MillItem) -> void:
	_skins.clear(); _bare.clear()
	for m: MeshInstance3D in [t.model] + t.model.find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count():
			var was := m.get_surface_override_material(k) as ShaderMaterial
			if was == null: _bare.append([m, k]); continue
			var skin := was.duplicate() as ShaderMaterial; skin.shader = load("res://kit/strip.gdshader"); m.set_surface_override_material(k, skin); _skins.append(skin)


## What moves on it, each drawn frame.
func show_as(sim: MillSim, things: Dictionary, dt: float) -> void:
	var on := sim.working(id); var live := sim.live(id); var pace := sim.pace(id) if on else 0.0; var gone := _gone(); var busy := eating >= 0 and things.has(eating) and on; _clock += dt
	_plates.position = _plates_at - basis.z * _run
	for k in 3: _rings[k].rotate_object_local(Vector3.BACK, dt * pace * [0.35, -0.55, 0.8][k] * (2.4 if busy else 1.0))
	var flick := 0.82 + 0.18 * sin(_clock * 31.0) * sin(_clock * 13.7) if gone > 0.0 else 1.0
	_light.light_energy = lerpf(_light.light_energy, (1.5 if busy else (0.5 if on else (0.15 if live else 0.0))) * flick, minf(1.0, dt * 6.0)); _heart.light_energy = lerpf(_heart.light_energy, (3.0 if busy else (1.6 if on else (0.4 if live else 0.0))) * (0.94 + 0.06 * sin(_clock * 2.3)), minf(1.0, dt * 2.5)); _glare.light_energy = _heart.light_energy * 4.0; _glare.visible = _glare.light_energy > 0.05
	var push := 0.0; var where := _pushed
	for n: int in waiting + ([eating] if eating >= 0 else []):
		if not things.has(n): continue
		var p := _along(things[n]); var near := 1.0 - absf(p.z + 0.92) / ((things[n] as MillItem).size + 0.4)
		if near > push: push = near; where = Vector3(p.x, p.y, 0)
	_pushed = Vector3(where.x, where.y, lerpf(_pushed.z, push, minf(1.0, dt * (9.0 if push > _pushed.z else 2.5)))); _veil.set_shader_parameter("through", _pushed); _veil.set_shader_parameter("power", lerpf(float(_veil.get_shader_parameter("power")) if _veil.get_shader_parameter("power") != null else 0.0, 1.0 if on else (0.3 if live else 0.0), minf(1.0, dt * 3.0)))
	for s in _skins: s.set_shader_parameter("gone", gone)
	for e: Array in _bare: if is_instance_valid(e[0]) and gone > 0.3: (e[0] as MeshInstance3D).set_surface_override_material(e[1], _nothing())
	var got: Dictionary = MillMap.ITEMS[(things[eating] as MillItem).kind][3] if busy else {}
	for k in 4: _streams[k].emitting = gone > 0.02 and gone < 0.97 and got.has(MillMap.MATERIALS[k])
	_aim(things, busy and gone > 0.0 and gone < 0.98)


## The light that does the work, from the shoes of the near ring and the far one, never still.
func _aim(things: Dictionary, lit: bool) -> void:
	for k in _beams.size():
		var b := _beams[k]; b.visible = lit and fmod(_clock * 9.0 + k * 0.37, 1.0) < 0.8
		if not b.visible: continue
		var t: MillItem = things[eating]; var ring := _rings[0 if k < 4 else 1]; var turn := k * PI / 2.0 + (PI / 4.0 if k >= 4 else 0.0); var from := to_local(ring.to_global(Vector3(cos(turn), sin(turn), 0) * 1.35)); var wander := Vector3(sin(_clock * 5.1 + k * 2.0), sin(_clock * 6.7 + k * 1.3), sin(_clock * 4.3 + k)) * t.size * 0.42; var to := to_local(t.to_global(t.center_of_mass)) + wander
		var way := to - from; var up := way.normalized(); var side := up.cross(Vector3.BACK).normalized(); b.transform = Transform3D(Basis(side, up * way.length(), side.cross(up)), (from + to) * 0.5)


static var _none: StandardMaterial3D
static func _nothing() -> StandardMaterial3D:
	if _none == null: _none = StandardMaterial3D.new(); _none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _none.albedo_color = Color(0, 0, 0, 0); _none.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _none
