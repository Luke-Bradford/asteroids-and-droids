class_name MillReclaim
extends Node3D
## Where the ship eats: a mouth in the hull, and before it four plates let into the deck. The ship's decks are what give
## things their weight, and these can tip which way is down: what lies on them slides to the sill by itself, over a floor that
## stays level, and waits its turn there. Then it is lifted past the skin of held air, and light takes it apart. Nothing
## touches it. The node stands as the wall does, z out into the hall; "along" is how far in a thing has come, so it is minus z.

signal bitten(item: MillItem)
signal eaten(id: int)

const TOP := 0.018
## The plates: where they start, and where they stop at the sill.
const START := -8.4
const SILL := -2.12
const PLATES := 4
const EACH := (SILL - START) / PLATES
## How far down turns, how fast a thing is let slide, and how well the plates hold what lies on them.
## What is only half on them still comes, off the rougher deck: the more a thing weighs sideways, the less it weighs on the floor.
const TURNS := deg_to_rad(52.0)
const PACE := 0.7
const GRIP := 0.5
## Room left between one thing and the next.
const GAP := 0.2
## How far to the side of the middle a thing may lie and still be taken, and a big one further: some of it is on the plates.
const WIDE := 1.6
const CRUMBS := 90
## Where a thing is held while it is taken apart.
const HELD := Vector3(0, 2.45, 1.75)
const RINGS: Array[float] = [-1.05, -2.15, -3.25]
## Where each material goes on into the ship: metal, copper, chips, resin.
const VEINS: Array[Vector3] = [Vector3(1.0, 3.55, -5.0), Vector3(-1.0, 3.55, -5.0), Vector3(-1.0, 1.55, -5.0), Vector3(1.0, 1.55, -5.0)]
const GLOWS: Array[Color] = [Color(0.70, 0.82, 1.0), Color(1.0, 0.45, 0.16), Color(0.25, 1.0, 0.60), Color(1.0, 0.72, 0.18)]
## The skin of air keeps droids out. Nothing else is on this layer.
const KEEP_OUT := 16

var id := ""
## What it has hold of, or -1, and what is on the plates behind that, the nearest first.
var eating := -1
var waiting: Array[int] = []
## How far each plate has tipped, 0 to 1, from the far one to the one at the sill.
var tipped: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _asked: Array[float] = [0.0, 0.0, 0.0, 0.0]
## How long the first in line has lain against the sill without getting any nearer.
var _stuck := 0.0
var _crumbs := MultiMesh.new()
var _creep: Array[Vector3] = []
var _done := 0.0
var _takes := 1.0
var _rings: Array[Node3D] = []
var _veil := ShaderMaterial.new()
var _pushed := Vector3.ZERO
var _beams: Array[MeshInstance3D] = []
var _light := OmniLight3D.new()
var _heart := OmniLight3D.new()
## The furnace seen from the hall: light thrown out through the turning rings, and their shadows with it.
var _glare := SpotLight3D.new()
var _streams: Array[GPUParticles3D] = []
var _spray: GPUParticles3D
var _glints: Array[MeshInstance3D] = []
var _skins: Array[ShaderMaterial] = []
var _bare: Array = []
var _clock := 0.0


func build(hall: MillHall, name_: String) -> MeshInstance3D:
	id = name_; var m: Dictionary = MillMap.MACHINES[id]; position = m.at; rotation_degrees.y = m.yaw; var shell := hall.put("Maw", position, m.yaw); hall.put("Lean", position, m.yaw)
	for k in 3: _rings.append(hall.put("MawRing", MillMap.place(id, Vector3(0, 2.55, RINGS[k])), m.yaw, true)); (_rings[-1] as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var veil := MeshInstance3D.new(); veil.mesh = hall.pieces.Veil; _veil.shader = load("res://kit/veil.gdshader"); veil.material_override = _veil; veil.position = Vector3(0, 0, 0.92); veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; veil.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(veil)
	_glow(); _solid(); _grit(hall); return shell


func _glow() -> void:
	for l: Array in [[_light, Vector3(0, 2.6, -1.6), Color(0.55, 0.85, 1.0), 6.5], [_heart, Vector3(0, 2.55, -4.1), Color(1.0, 0.40, 0.12), 9.0]]:
		var o: OmniLight3D = l[0]; o.position = l[1]; o.light_color = l[2]; o.omni_range = l[3]; o.omni_attenuation = 1.1; o.light_energy = 0.0; o.light_size = 0.2; o.light_specular = 0.4 if o == _light else 0.0; add_child(o)
	_glare.position = Vector3(0, 2.55, -4.7); _glare.rotation.y = PI; _glare.light_color = Color(1.0, 0.56, 0.27); _glare.spot_range = 15.0; _glare.spot_angle = 34.0; _glare.spot_attenuation = 0.7; _glare.shadow_blur = Hall.SOFT; _glare.light_energy = 0.0; _glare.shadow_enabled = true; _glare.light_volumetric_fog_energy = 1.2; add_child(_glare)
	var thin := CylinderMesh.new(); thin.top_radius = 0.010; thin.bottom_radius = 0.016; thin.height = 1.0; thin.radial_segments = 6; thin.rings = 1; thin.cap_top = false; thin.cap_bottom = false
	var hot := StandardMaterial3D.new(); hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hot.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; hot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; hot.albedo_color = Color(0.5, 0.82, 1.05); hot.cull_mode = BaseMaterial3D.CULL_DISABLED; thin.material = hot
	for k in 8: var b := MeshInstance3D.new(); b.mesh = thin; b.visible = false; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(b); _beams.append(b)
	# What comes off goes on into the ship, each kind to its own mouth.
	for k in 4:
		var way := VEINS[k] - Vector3(HELD.x, HELD.y, -HELD.z); var p := MillSparks.throw(200, 0.95, way.length() / 0.95, 7.0, 0.013, GLOWS[k], false); var m := p.process_material as ShaderMaterial
		m.set_shader_parameter("aim", basis * way); m.set_shader_parameter("pull", Vector3.ZERO); m.set_shader_parameter("drag", 0.0); m.set_shader_parameter("even", 1.0); m.set_shader_parameter("heavy", 0.0); m.set_shader_parameter("wide", 0.28); p.position = Vector3(HELD.x, HELD.y, -HELD.z); add_child(p); _streams.append(p)
	# And where the light bites, hot metal flies off every way, and is drawn in after the rest: nothing falls in there.
	_spray = MillSparks.throw(1100, 1.3, 9.5, 180.0, 0.0125); _spray.position = Vector3(HELD.x, HELD.y, -HELD.z); var into := _spray.process_material as ShaderMaterial; into.set_shader_parameter("pull", basis * Vector3(0, 0, -4.0)); into.set_shader_parameter("drag", 0.9); into.set_shader_parameter("heavy", 0.08); add_child(_spray); ((_spray.draw_pass_1 as QuadMesh).material as ShaderMaterial).set_shader_parameter("bright", 1.3)
	for b in _beams: var g := MillSparks.glint(Color(0.75, 0.92, 1.0) * 2.6); add_child(g); _glints.append(g)


func _solid() -> void:
	var slick := PhysicsMaterial.new(); slick.friction = GRIP; MillSolid.box(self, Vector3(2.66, 0.3, SILL - START), Vector3(0, TOP - 0.15, -(SILL + START) * 0.5)).physics_material_override = slick
	var keep := MillSolid.box(self, Vector3(3.7, 4.6, 0.2), Vector3(0, 2.3, 0.98)); keep.collision_layer = KEEP_OUT


## Crumbs that creep over the plates when they tip, so that it can be seen which way is down there.
func _grit(hall: MillHall) -> void:
	_crumbs.transform_format = MultiMesh.TRANSFORM_3D; _crumbs.mesh = (hall.pieces.Crumb as Mesh).duplicate(); (_crumbs.mesh as ArrayMesh).surface_set_material(0, Hall.paint("rubble", true, 0.0)); _crumbs.instance_count = CRUMBS
	var i := MultiMeshInstance3D.new(); i.multimesh = _crumbs; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i)
	var rng := RandomNumberGenerator.new(); rng.seed = hash(id)
	for k in CRUMBS: _creep.append(Vector3(clampf(rng.randfn(0.0, 0.6), -1.25, 1.25), 0.004 + 0.012 * pow(rng.randf(), 3.0), rng.randf_range(START, SILL)))
	_scatter()


func _scatter() -> void:
	for k in CRUMBS: var c := _creep[k]; _crumbs.set_instance_transform(k, Transform3D(Basis(Vector3.UP, k * 2.4 + c.z * 3.0).scaled(Vector3.ONE * c.y * smoothstep(START, START + 0.4, c.z)), Vector3(c.x, TOP, -c.z)))


## Where on it something is: across, up, along.
func _along(t: MillItem) -> Vector3: var p := to_local(t.to_global(t.center_of_mass)); return Vector3(p.x, p.y, -p.z)
func holds(at: Vector3, size := 0.0) -> bool: var p := to_local(at); return absf(p.x) < WIDE + minf(size * 0.35, 0.6) and -p.z > START - 0.2 and -p.z < 5.0 and p.y > 0.0 and p.y < 5.0
## Room to put something down on the far end.
func room(things: Dictionary) -> bool: return waiting.all(func(n: int) -> bool: return not things.has(n) or _along(things[n]).z > -4.4)
static func _plate(z: float) -> int: return clampi(int((z - START) / EACH), 0, PLATES - 1)
## How far down has tipped for somebody standing there, 0 to 1, and which way that is.
func tips(at: Vector3) -> float: var p := to_local(at); return tipped[_plate(-p.z)] if absf(p.x) < 1.35 and -p.z > START and -p.z < SILL and p.y < 1.6 and p.y > -0.2 else 0.0
func inward() -> Vector3: return -basis.z


func step(things: Dictionary, sim: MillSim, dt: float) -> void:
	waiting.clear()
	for n: int in things:
		var t: MillItem = things[n]; if n == eating or t.freeze or t.kind in MillMap.WHOLE or not holds(t.to_global(t.center_of_mass), t.size): continue
		var p := _along(t); if p.y - t.size > TOP + 0.4 or p.z < START + 0.1: continue
		waiting.append(n)
	waiting.sort_custom(func(a: int, b: int) -> bool: return _along(things[a]).z > _along(things[b]).z)
	# Each goes on as long as the one before it does, or there is room behind that; the first goes up to the sill, where it waits for
	# the light to be done. What leans on another so goes along with it, and does not pin it to the floor.
	var on := sim.working(id); var pace := sim.pace(id) if on else 0.0; var ahead := INF; var goes := false; _asked.fill(0.0); var next := -1
	for n in waiting:
		var t: MillItem = things[n]; var p := _along(t); var half := t.size * 0.5; var to_sill := SILL - half - p.z; var way := to_sill if ahead == INF else ahead - half - GAP - p.z
		if t.carried: ahead = p.z - half; goes = false; continue
		if ahead == INF: next = n; _stuck = _stuck + dt if on and eating < 0 and to_sill < 1.3 and t.linear_velocity.length() < 0.08 else 0.0; if _stuck > 0.6: way = 0.0
		ahead = p.z - half
		goes = on and ((way > 0.0 and (eating < 0 or way > 0.3)) if n == next else (goes or way > 0.0))
		if goes: _draw_in(t, p, pace)
		if n == next and on and eating < 0 and way < 0.12: eating = n; _done = 0.0; _stuck = 0.0; _takes = 2.4 + t.mass / 22.0; t.stand(t.transform); _dress(t); bitten.emit(t)
	for k in PLATES: tipped[k] = move_toward(tipped[k], _asked[k] * pace, dt * 1.6)
	if eating >= 0 and not things.has(eating): eating = -1
	if eating < 0: return
	# Up over the sill first, and then in, to be held in the middle of the rings and turned over slowly. With no power it sinks, whole
	# or not, until there is some.
	var t: MillItem = things[eating]; var p := _along(t); var to := HELD if on else Vector3(HELD.x, 0.8, HELD.z); var by := (to - p) * minf(1.0, dt * (2.6 if on else 0.8)); by.y = minf(absf(by.y) * 2.2, absf(to.y - p.y)) * signf(by.y); by.z *= smoothstep(0.1, 1.2, p.y - t.size * 0.3) if p.z < -1.0 and on else 1.0; t.global_position += basis * Vector3(by.x, by.y, -by.z)
	if not on: return
	_done += dt * sim.pace(id); var middle := t.to_global(t.center_of_mass); var turned := Basis(basis * Vector3(0.35, 1.0, 0.2).normalized(), dt * 0.9); t.global_transform = Transform3D(turned * t.global_basis, middle + turned * (t.global_position - middle))
	if _done >= _takes: var gone := eating; eating = -1; _skins.clear(); _bare.clear(); eaten.emit(gone)


## What it is about, for another machine to show: what it holds, how long for and of how much, how far each plate has tipped, and what waits.
func tell() -> PackedFloat32Array: var f := PackedFloat32Array([eating, _done, _takes]); f.append_array(tipped); f.append_array(waiting.slice(0, 24)); return f


## Show what it is about elsewhere.
func shadow(f: Variant, things: Dictionary) -> void:
	if not f is PackedFloat32Array or f.size() < 7 or f.size() > 40 or not Array(f).all(func(v: float) -> bool: return is_finite(v) and absf(v) < 1.0e6): return
	var now := int(f[0]) if things.has(int(f[0])) else -1; _done = maxf(f[1], 0.0); _takes = maxf(f[2], 0.1); waiting.clear()
	if now != eating:
		eating = now; _skins.clear(); _bare.clear()
		if now >= 0: _dress(things[now])
	for k in PLATES: tipped[k] = clampf(f[3 + k], 0.0, 1.0)
	for k in range(7, f.size()): if things.has(int(f[k])): waiting.append(int(f[k]))


## A thing weighs mostly sideways, and a little to the middle, where it is steadied. It is let slide no faster than so.
func _draw_in(t: MillItem, p: Vector3, pace: float) -> void:
	var way := (basis * Vector3(-clampf(p.x, -1.0, 1.0) * 0.4, 0, -1)).normalized(); _asked[_plate(p.z)] = 1.0; t.sleeping = false; t.apply_central_force(t.mass * 9.8 * (way * sin(TURNS) * clampf((PACE * pace - t.linear_velocity.dot(way)) * 6.0, 0.0, 1.0) + Vector3.UP * (1.0 - cos(TURNS))) - basis.x * t.linear_velocity.dot(basis.x) * t.mass * 3.0)


## How much of what it holds has been taken, 0 to 1. The first part of the time goes on lifting it.
func _gone() -> float: return clampf((_done / _takes - 0.22) / 0.74, 0.0, 1.0) if eating >= 0 else 0.0


## Dress a thing in a skin that can come away.
func _dress(t: MillItem) -> void:
	_skins.clear(); _bare.clear()
	for m: MeshInstance3D in [t.model] + t.model.find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count():
			var was := m.get_surface_override_material(k) as ShaderMaterial
			if was == null: _bare.append([m, k]); continue
			var skin := was.duplicate() as ShaderMaterial; skin.shader = load("res://kit/skin_strip.gdshader" if was.shader.resource_path == "res://kit/skin.gdshader" else "res://kit/strip.gdshader"); m.set_surface_override_material(k, skin); _skins.append(skin)


## What moves on it, each drawn frame.
func show_as(sim: MillSim, things: Dictionary, dt: float) -> void:
	var on := sim.working(id); var live := sim.live(id); var pace := sim.pace(id) if on else 0.0; var gone := _gone(); var busy := eating >= 0 and things.has(eating) and on; _clock += dt
	if tipped.max() > 0.01:
		for k in CRUMBS: var c := _creep[k]; c.z += dt * tipped[_plate(c.z)] * PACE * (0.35 + 0.5 * fmod(k * 0.618, 1.0)); _creep[k] = c if c.z < SILL else Vector3(c.x, c.y, START)
		_scatter()
	for k in 3: _rings[k].rotate_object_local(Vector3.BACK, dt * pace * [0.35, -0.55, 0.8][k] * (2.4 if busy else 1.0))
	var flick := 0.82 + 0.18 * sin(_clock * 31.0) * sin(_clock * 13.7) if gone > 0.0 else 1.0
	_light.light_energy = lerpf(_light.light_energy, (0.9 if busy else (0.5 if on else (0.15 if live else 0.0))) * flick, minf(1.0, dt * 6.0)); _heart.light_energy = lerpf(_heart.light_energy, (3.0 if busy else (1.6 if on else (0.4 if live else 0.0))) * (0.94 + 0.06 * sin(_clock * 2.3)), minf(1.0, dt * 2.5)); _glare.light_energy = _heart.light_energy * 2.2; _glare.visible = _glare.light_energy > 0.05
	var push := 0.0; var where := _pushed
	for n: int in waiting + ([eating] if eating >= 0 else []):
		if not things.has(n): continue
		var p := _along(things[n]); var near := 1.0 - absf(p.z + 0.92) / ((things[n] as MillItem).size + 0.4)
		if near > push: push = near; where = Vector3(p.x, p.y, 0)
	_pushed = Vector3(where.x, where.y, lerpf(_pushed.z, push, minf(1.0, dt * (9.0 if push > _pushed.z else 2.5)))); _veil.set_shader_parameter("through", _pushed); _veil.set_shader_parameter("power", lerpf(float(_veil.get_shader_parameter("power")) if _veil.get_shader_parameter("power") != null else 0.0, 1.0 if on else (0.3 if live else 0.0), minf(1.0, dt * 3.0)))
	for s in _skins: s.set_shader_parameter("gone", gone)
	for e: Array in _bare: if is_instance_valid(e[0]) and gone > 0.3: (e[0] as MeshInstance3D).set_surface_override_material(e[1], _nothing())
	var got: Dictionary = sim.gets(eating) if busy else {}
	for k in 4: _streams[k].emitting = gone > 0.02 and gone < 0.97 and got.has(MillMap.MATERIALS[k])
	_aim(things, busy and gone > 0.0 and gone < 0.98)


## The light that does the work, from the shoes of the near ring and the far one, never still.
func _aim(things: Dictionary, lit: bool) -> void:
	_spray.emitting = lit; if lit: _spray.position = to_local((things[eating] as MillItem).to_global((things[eating] as MillItem).center_of_mass)); _spray.amount_ratio = clampf(0.55 + 0.45 * sin(_clock * 8.3 + 2.0 * sin(_clock * 3.1)), 0.15, 1.0); (_spray.process_material as ShaderMaterial).set_shader_parameter("wide", (things[eating] as MillItem).size * 0.42)
	for k in _beams.size():
		var b := _beams[k]; b.visible = lit and fmod(_clock * 9.0 + k * 0.37, 1.0) < 0.8; _glints[k].visible = b.visible
		if not b.visible: continue
		var t: MillItem = things[eating]; var ring := _rings[0 if k < 4 else 1]; var turn := k * PI / 2.0 + (PI / 4.0 if k >= 4 else 0.0); var from := to_local(ring.to_global(Vector3(cos(turn), sin(turn), 0) * 1.35)); var wander := Vector3(sin(_clock * 5.1 + k * 2.0), sin(_clock * 6.7 + k * 1.3), sin(_clock * 4.3 + k)) * t.size * 0.42; var to := to_local(t.to_global(t.center_of_mass)) + wander
		var way := to - from; var up := way.normalized(); var side := up.cross(Vector3.BACK).normalized(); b.transform = Transform3D(Basis(side, up * way.length(), side.cross(up)), (from + to) * 0.5); _glints[k].position = to; _glints[k].scale = Vector3.ONE * randf_range(0.09, 0.20)


static var _none: StandardMaterial3D
static func _nothing() -> StandardMaterial3D:
	if _none == null: _none = StandardMaterial3D.new(); _none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _none.albedo_color = Color(0, 0, 0, 0); _none.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _none
