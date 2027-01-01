class_name MillView
extends Node3D
## The mill hall as the rules say it is: what stands in it, what is lit, what turns.

const LOCK := 97.4
## How much of their light the lamps lose while all she has goes to the ring.
const LEANS := 0.62
const CREW := 108.0
## Which way a screen that lies back faces.
const LEAN := Vector3(0, 0.469, 0.883)
const SCREENS := {"balcony": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "hall": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "blast": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "port": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "lance": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "intake": [Vector3(0, 1.42, 0.224), 0.0, 0.030], "hoist": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "commons": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "bearings": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "wheels": [Vector3(0, 2.40, 0.334), 0.0, 0.062], "strike": [Vector3(0, 1.72, 0.318), 0.0, 0.046], "tanks": [Vector3(0, 1.30, 0.578), 0.0, 0.052], "pilot": [Vector3(1.18, 1.52, -0.443), 0.0, 0.024], "drive": [Vector3(-0.41, 1.62, 0.373), 0.0, 0.036], "heart": [Vector3(0, 1.42, 0.224), 0.0, 0.034], "printer": [Vector3(1.52, 1.47, 2.075) + LEAN * 0.004, -28.0, 0.037], "cell": [Vector3(0.10, 0.44, 0.4405), 0.0, 0.020], "grinder": [Vector3(2.94, 1.60, 2.70) + LEAN * 0.004, -28.0, 0.056], "grinder2": [Vector3(2.94, 1.60, 2.70) + LEAN * 0.004, -28.0, 0.056]}
## Where a panel's name is painted: on the white over its hood. Nine of them stand about, and from outside they are all one.
const SAYS := Vector3(0, 1.625, 0.1965)
const PANELS: Array[String] = ["balcony", "hall", "blast", "hoist", "commons", "port", "lance", "intake", "bearings"]

var hall := MillHall.new()
var crew := Commons.new()
var bodies := {}
var rings := {}
var screens := {}
var levers := {}
var windows := MillWindows.new()
var pilot := MillPilot.new()
var parts := {}
## wreck name -> its pieces, each a StaticBody3D or null once cut.
## The sleds, whole, and the pieces of each.
var sleds := {}
var cars := {}
## Sounds asked for by what moved: [name, place, volume, pitch, reach].
var heard: Array[Array] = []
var bays: Array[MillReclaim] = []
## What the panel by the cold pot has on it.
var heart_says := Callable()
var fills: Array[Node3D] = []
var spray := GPUParticles3D.new()
var head: Node3D
## What carries the ring: it goes up and down with it and never turns.
var carriage: Node3D
var printed_ghost: MeshInstance3D
var shoot: Node3D
var slots := {}
var _seam := ShaderMaterial.new()
## The cold ends of the three drums. Only the first is ever at work.
var cold_ends: Array[MillCold] = []
var _ragged := 0.0
var _seam_turn := 0.0
var _bank := 0.0
var _leaf_solids: Array[AnimatableBody3D] = []
var _crew_doors: Array[Node3D] = []
var _crew_solid: StaticBody3D
var _crew_open := 0.0
## Is something lying in the way of those doors? They do not shut on it.
var propped := false
## How fast they part, and how fast with nothing but hands and a spring to do it.
const PARTS := 1.1
const PUSHED := 0.35
var _probes: Array = []
var _relight := -1.0
var _probe := 0
var _slow := 0.0
## Banks of lamps that something has put out: number to seconds left.
var out := {}
## Is somebody looking about the ship through another droid?
var watched := false
## The sets of pieces of the side people lived on that have skins of their own, beside the commons itself: tools/build_dressed.sh.
const LIVED: Array[String] = ["crew_lock", "garden", "fire"]
var _clock := 0.0
## How high over its dish the printer's ring goes while it makes somebody, or less than nothing: mill/mill_first_sight.gd.
var draws := -1.0
var _turned: Array[float] = [0.0, 0.0, 0.0]


## The glow of the panel on the landing, out over whoever reads it. Not all round: under it is a grating, and it would light the beams beneath from nowhere.
func _screen_light(at: Vector3) -> void:
	var l := SpotLight3D.new(); l.position = at; l.basis = Basis.looking_at(Vector3(0, 0.45, 1)); l.spot_angle = 55; l.spot_range = 3.0; l.light_color = Color(0.3, 0.85, 1.0); l.light_energy = 1.6; l.light_specular = 0.0; hall.hang(l)


func build() -> void:
	add_child(hall); hall.build(true); crew.position.z = CREW; add_child(crew); crew.build(true); hall.pieces.merge(crew.pieces); hall._load(ClimberModel.PATH); hall._load(MillDeep.PATH); hall.wear(MillDeep.fitted()); hall._load(MillGallery.PATH); hall.wear(MillGallery.fitted(), MillGallery.FELT, true); hall.wear(MillDray.fitted(), {}, true); hall._load(MillHomes.PATH); hall._load(MillPlot.PATH); hall._load("res://assets/models/coat/coat.glb"); if Commons.baked(): for n in LIVED: if Fitted.made(n): hall.dress(Fitted.new(n, n + "_skins"))
	hall.dress(Fitted.new(MillHomes.SEEN, MillHomes.SEEN), true)
	# The bay behind the great doors, and the crew's lock: tools/blender/airlock.py draws these over again.
	if Commons.baked() and ResourceLoader.exists("res://assets/models/airlock/airlock.glb"): hall.dress(Fitted.new("airlock", "airlock"))
	hall.hand_over()
	for n: String in crew.dressed: if hall.pieces.get(n) == crew.pieces[n]: hall.dressed[n] = crew.dressed[n]
	DroidModel.lend(hall, "M1_Cutter", "PartArm"); var climbs := ClimberModel.skinned()
	if climbs: hall.dress(climbs)
	hall.group = "lock"; hall.filth = 0.22; hall.put("Lock", Vector3(0, 0, LOCK)); hall.put("LockEnd", Vector3(0, 0, LOCK + 10.0))
	for s: float in [-1.0, 1.0]:
		var d := hall.put("CrewDoor", Vector3(0, 0, LOCK + 10.05), 0, true); d.scale.x = s; _crew_doors.append(d)
		var again := Commons.baked() and ResourceLoader.exists("res://assets/models/airlock/airlock.glb")  # then its lamps are lamps, and what is hung here only helps them
		hall._small(Vector3(s * 6.0, 5.0, LOCK + 4.0), Color(0.90, 0.95, 1.0), 2.6 if again else 4.0, 12.0); (hall.get_child(-1) as Light3D).light_specular = 0.0 if again else 0.15
		hall._small(Vector3(s * 3.0, 3.4, LOCK + 8.4), Color(0.95, 0.97, 1.0), 2.2 if again else 3.0, 8.0); (hall.get_child(-1) as Light3D).light_specular = 0.0 if again else 0.15
	hall.group = ""; hall.filth = 1.0
	for id: String in MillMap.MACHINES: _machine(id)
	for at: Vector3 in MillSleep.STALLS.slice(0, MillSleep.HERS): hall.put("Cradle", at); MillSolid.like(hall.get_child(-1))
	hall._small(Vector3(-5.4, 9.5, 2.0), Color(0.85, 0.93, 1.0), 1.6, 4.0); _screen_light(Vector3(-6.9, 8.7, 2.1))
	hall.put("RingPort", MillMap.RING_AT); for k in 3: _port("ring", k)
	for k in 3: _port("phases", k)
	add_child(windows); windows.build(hall); add_child(pilot); pilot.build(); _wrecks(); _crew_side(); MillSolid.build(self, hall, crew)
	for s: float in [-1.0, 1.0]:
		var b := AnimatableBody3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(8, 15, 0.86); c.shape = x; b.add_child(c); b.sync_to_physics = false; b.collision_mask = 0; b.position = Vector3(-s * 4.0, 7.5, 96.93); add_child(b); _leaf_solids.append(b)
	_crew_solid = MillSolid.box(self, Vector3(3.0, 3.2, 0.2), Vector3(0, 1.6, LOCK + 10.05))
	for k in MillHall.MILLS.size(): cold_ends.append(MillCold.of(hall, k))
	cold_ends[1].leave_warm(); cold_ends[0].fell.connect(func(at: Vector3, metal: int) -> void: _sound("clank%d" % randi_range(1, 3), at, 0.16, 1.9 if metal == 1 else 1.5, 18.0))
	_seam.shader = load("res://kit/seam.gdshader"); var ring := hall.stators[0]
	for k in ring.mesh.get_surface_count():
		if ring.mesh.surface_get_material(k).resource_name == "seam": ring.set_surface_override_material(k, _seam)
	hall.groups.mill0.lamps = (hall.groups.mill0.lamps as Array).filter(func(e: Array) -> bool: return e[0] != ring)
	for p: Array in MillMap.PLATES: hall.put(p[0], MillMap.place(p[1], p[2]), MillMap.MACHINES[p[1]].yaw).rotate_object_local(Vector3.RIGHT, deg_to_rad(p[3]))
	hall.group = "m_printer"; head = hall.put("GiveRing", MillMap.place("printer", MillMap.DISH + Vector3(0, 1.1, 0)), 0, true); carriage = hall.put("GiveCarriage", head.position, MillMap.MACHINES.printer.yaw, true); hall.group = ""; _emitters()
	hall.all_dark(); crew.all_dark()


func light_up() -> void:
	if OS.has_environment("OLD"): hall.bounce("res://assets/models/mill_hall/bounce.res", Vector3(0, 16.2, 53), Vector3(42, 35, 112))
	if crew.air == null: var v := crew.bounce("res://assets/models/commons/bounce.res", Vector3(0, 7, 25), Vector3(32, 19, 54)); v.data.energy = 1.3
	hall.probes(); crew.probes(); _probes = hall.find_children("*", "ReflectionProbe", false, false) + crew.find_children("*", "ReflectionProbe", false, false)


func _machine(id: String) -> void:
	var m: Dictionary = MillMap.MACHINES[id]; hall.group = "m_" + id; var body: MeshInstance3D
	if id in MillMap.BAYS: var bay := MillReclaim.new(); add_child(bay); body = bay.build(hall, id); bays.append(bay)
	else: body = hall.put(m.piece, m.at, m.yaw)
	if m.has("stand"): MillSolid.like(hall.put("Stand", m.at, m.yaw)); hall._small(MillMap.place(id, Vector3(0, 1.8, 0.7)), Color(0.8, 0.92, 1.0), 1.2, 3.0); (hall.get_child(-1) as Light3D).light_specular = 0.0 # or it stands in the screen as a white blot
	hall.group = ""
	bodies[id] = MillSolid.like(body); bodies[id].set_meta("machine", id)
	if id in PANELS and not m.has("part"): hall.put("PanelLid", m.at, m.yaw)
	if m.piece == "Panel": hall._painted((m.name as String).to_upper(), MillMap.place(id, SAYS), m.yaw, 0.040).modulate = Color(0.035, 0.036, 0.04)
	if id in PANELS: var l := hall.put("Lever", MillMap.place(id, Vector3(0.18, 1.02, 0.25)), m.yaw, true); levers[id] = l
	if id == "drive": _bar = _loosen(body, "tag_red", BAR)
	if id == "dray": levers[id] = hall.put("SeatSwitch", MillMap.place(id, Vector3(0.72, 0.99, 0.165)), m.yaw, true)
	for k in MillMap.ports(id): _port(id, k)
	if SCREENS.has(id):
		var s: Array = SCREENS[id]; var l := Label3D.new(); l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 64; l.pixel_size = s[2] / 64.0; l.outline_size = 0; l.shaded = false; l.modulate = Color(0.75, 0.95, 1.0) * 1.6; l.double_sided = false; l.line_spacing = 6; hall.add_child(l)
		if id == "strike": l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; l.offset.x = l.font.get_string_size("WANTS   10000 MJ", HORIZONTAL_ALIGNMENT_LEFT, -1, l.font_size).x * -0.5  # so that it stands in columns
		l.transform = Transform3D(MillMap.basis_of(id) * Basis(Vector3.UP, deg_to_rad(s[3] if s.size() > 3 else 0.0)) * Basis(Vector3.RIGHT, deg_to_rad(s[1])), MillMap.place(id, s[0])); screens[id] = l
	# Screens are dark glass with writing on them, not lamps.
	for k in body.mesh.get_surface_count():
		if body.mesh.surface_get_material(k).resource_name == "screen":
			var glass := StandardMaterial3D.new(); glass.albedo_color = Color(0.008, 0.02, 0.026); glass.roughness = 0.12; glass.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; body.set_surface_override_material(k, glass); (hall._of("m_" + id).lamps as Array).assign((hall._of("m_" + id).lamps as Array).filter(func(e: Array) -> bool: return e[2] != "screen"))
	if m.has("part"):
		var p := hall.put(m.part, MillMap.place(id, m.slot), m.yaw, true); p.visible = false; parts[id] = p; var ring := hall.put(m.get("lamp", "SlotRing"), MillMap.place(id, m.slot), m.yaw, true); ring.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; ring.set_surface_override_material(0, _ring(Color(1.0, 0.55, 0.08), 3.0 if m.has("lamp") else 5.0)); slots[id] = ring


## The bar Mill 1 is switched by, across its plate when it is off: where it turns about, as in tools/blender/boards.py.
const BAR := Vector3(-0.545, 1.165, 0.0)
var _bar: MeshInstance3D
## One paint of a piece taken off it, as a thing that turns about a place of its own.
func _loosen(from: MeshInstance3D, paint: String, about: Vector3) -> MeshInstance3D:
	for k in from.mesh.get_surface_count():
		if from.mesh.surface_get_material(k).resource_name != paint: continue
		var a := from.mesh.surface_get_arrays(k); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; for n in v.size(): v[n] -= about
		a[Mesh.ARRAY_VERTEX] = v; var all := ArrayMesh.new(); all.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var m := MeshInstance3D.new(); m.mesh = all; m.position = about; m.layers = from.layers
		m.set_surface_override_material(0, from.get_surface_override_material(k)); m.set_instance_shader_parameter("which", from.get_instance_shader_parameter("which")); from.add_child(m)
		var gone := StandardMaterial3D.new(); gone.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; gone.alpha_scissor_threshold = 1.0; gone.albedo_color = Color(0, 0, 0, 0); from.set_surface_override_material(k, gone); return m
	return null


func _port(id: String, k: int) -> void:
	var t := MillMap.port(id, k); var s := hall.put("Socket", t.origin, 0); s.basis = t.basis; s.set_instance_shader_parameter("which", MillItem.COPIES + absi(hash([id, k])) % 997); var r := hall.put("SocketRing", t.origin, 0, true); r.basis = t.basis; r.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; rings["%s:%d" % [id, k]] = r
	if [id, k] in MillMap.CAPPED and hall.pieces.has("SocketCap"): hall.put("SocketCap", t.origin, 0, true).basis = t.basis
	r.set_surface_override_material(0, _ring(Color(0.25, 0.85, 1.0), 0.0))


static var _ring_made := {}
static func _ring(col: Color, bright: float) -> StandardMaterial3D:
	var key := "%s%.1f" % [col.to_html(), bright]
	if not _ring_made.has(key): var m := StandardMaterial3D.new(); m.albedo_color = Color(0.03, 0.035, 0.04); m.emission_enabled = true; m.emission = col; m.emission_energy_multiplier = bright; _ring_made[key] = m
	return _ring_made[key]


func _wrecks() -> void:
	for w: String in MillMap.WRECKS:
		var s: Dictionary = MillMap.WRECKS[w]; var root := Node3D.new(); root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; sleds[w] = root; root.position = s.at; root.rotation_degrees = Vector3(0, s.yaw, s.roll); add_child(root); cars[w] = []
		for k in MillMap.CAR.size():
			var c: Array = MillMap.CAR[k]; var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.position = c[1]; b.collision_mask = 0; b.set_meta("wreck", w); b.set_meta("piece", k); root.add_child(b); var m := hall.put(c[0], Vector3.ZERO, 0, true); m.reparent(b, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			var shape := CollisionShape3D.new(); shape.shape = m.mesh.create_trimesh_shape(); (shape.shape as ConcavePolygonShape3D).backface_collision = true; b.add_child(shape); cars[w].append(b)


## Take one piece off a wreck. Where it was.
func cut_away(w: String, k: int) -> Transform3D:
	var b: StaticBody3D = cars[w][k]; if b == null: return Transform3D.IDENTITY
	var t := b.global_transform; b.queue_free(); cars[w][k] = null; return t


func _crew_side() -> void:
	shoot = Node3D.new(); crew.add_child(shoot); shoot.position = Vector3(-1.5, 0.44, 25.3); var m := hall.put("Shoot", Vector3.ZERO, 0, true); m.reparent(shoot, false); m.scale = Vector3.ONE * 1.25
	var l := OmniLight3D.new(); l.position = Vector3(0, 0.7, 0.1); l.light_color = Color(1.0, 0.95, 0.8); l.light_energy = 0.5; l.omni_range = 1.6; shoot.add_child(l)


static func burst(col: Color, energy: float, amount: int, life: float, speed: float, fall: float, size: float) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3(0, 1, 0); m.spread = 70; m.initial_velocity_min = speed * 0.4; m.initial_velocity_max = speed; m.gravity = Vector3(0, -fall, 0); m.collision_mode = ParticleProcessMaterial.COLLISION_DISABLED
	p.process_material = m; p.amount = amount; p.lifetime = life; p.emitting = false; p.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var q := BoxMesh.new(); q.size = Vector3(size, size * 7.0, size); var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = col * energy
	# One right in front of the eye would be a glowing stick, so they fade out before they get there.
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; mat.distance_fade_min_distance = 0.35; mat.distance_fade_max_distance = 1.3; q.material = mat; p.draw_pass_1 = q; return p


func _emitters() -> void:
	for k in 4: fills.append(hall.put("Fill%d" % k, MillMap.place("printer", MillMap.GLASSES[k]), 0, true))
	var m := ParticleProcessMaterial.new(); m.direction = MillMap.basis_of("coolant") * MillWindows.JET; m.spread = 11; m.initial_velocity_min = 2.0; m.initial_velocity_max = 3.6; m.gravity = Vector3(0, -1.2, 0); m.damping_min = 0.8; m.damping_max = 1.6; m.scale_min = 0.5; m.scale_max = 1.2; var grow := Curve.new(); grow.add_point(Vector2(0, 0.10)); grow.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = grow; m.scale_curve = ct
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0.42), Color(1, 1, 1, 0.14), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.4, 1]); var ft := GradientTexture1D.new(); ft.gradient = fade; m.color_ramp = ft
	spray.process_material = m; spray.amount = 70; spray.lifetime = 1.6; spray.emitting = false; spray.position = MillMap.place("coolant", MillWindows.SPLIT); spray.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); spray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var q := QuadMesh.new(); q.size = Vector2(0.8, 0.8); var mat := StandardMaterial3D.new(); mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.vertex_color_use_as_albedo = true; mat.albedo_texture = _puff(); mat.roughness = 1.0; mat.proximity_fade_enabled = true; mat.proximity_fade_distance = 0.4; q.material = mat; spray.draw_pass_1 = q; add_child(spray)


## A thread of smoke where a cable has run too hot.
func smoulder(at: Vector3) -> void:
	var p := MillSparks.smoke(16, 2.4); p.one_shot = true; p.explosiveness = 0.2; p.position = at; add_child(p); p.emitting = true; p.finished.connect(p.queue_free)


static func _puff() -> Texture2D:
	var g := Gradient.new(); g.colors = PackedColorArray([Color(1, 1, 1, 0.8), Color(1, 1, 1, 0.25), Color(1, 1, 1, 0)]); g.offsets = PackedFloat32Array([0, 0.45, 1]); var t := GradientTexture2D.new(); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1, 0.5); t.width = 64; t.height = 64; return t


func _sound(name: String, at: Vector3, volume := 1.0, pitch := 1.0, reach := 10.0) -> void: heard.append([name, at, volume, pitch, reach])


func _switch(h: Hall, name: String, on: bool) -> bool:
	if not h.light(name, on): return false
	_relight = 0.7; return true


## Bring everything to where the rules have it. `ear` is where the player is.
## Is a thing this big, standing here, where the doors to the living side would shut?
static func between(p: Vector3, wide: float) -> bool: return absf(p.z - LOCK - 10.05) < 0.12 + wide and absf(p.x) < 1.4 and p.y > -0.5 and p.y < 3.0
func follow(sim: MillSim, ear: Vector3, dt: float, others: Array = []) -> void:
	_clock += dt; _slow -= dt
	for id: String in MillMap.MACHINES: _switch(hall, "m_" + id, sim.live("lance" if id == "sight" else id) or id == "cell")
	# The balcony comes on at once. The hall comes on a bank at a time, walking away from you.
	_switch(hall, "balcony", sim.working("balcony")); var lit := sim.working("hall"); _bank = minf(_bank + dt / 0.42, 13.0) if lit else 0.0
	for k: int in out.keys(): out[k] -= dt; if out[k] <= 0.0: out.erase(k)
	for k in MillHall.BAYS:
		if _switch(hall, "bank%d" % k, (lit and _bank > k + 1.0 and not out.has(k)) or (k == 0 and sim.working("balcony"))) and lit: _sound("bank", Vector3(9.0 if k % 2 else -9.0, 24.0, (k + 0.5) * 8.0), 1.0, 1.0 - k * 0.012, 30.0)
	_switch(hall, "walks", sim.live("hall"))
	_switch(hall, "mill0", sim.live("drive") and sim.lacks("drive") == "")
	for k: int in [1, 2]: _switch(hall, "mill%d" % k, sim.bus())
	if _switch(hall, "lock", sim.bus()) and sim.bus() and sim.open > 0.0: _sound("bank", Vector3(0, 8, LOCK + 5), 0.8, 1.2, 20.0)
	if _switch(crew, "commons", sim.working("commons")) and sim.working("commons"): _sound("bank", Vector3(0, 9, CREW + 14), 1.0, 1.3, 30.0)
	if ear.y > 6.0 and ear.x > 8.0 and ear.z > 12.0 and lit and not sim.flags.has("cabin"): sim.flags.cabin = true; sim.events.append({"what": "cabin"}); _sound("click", Vector3(16.6, 10, 38), 1.0, 0.8, 24.0)
	_switch(hall, "cabin", _bank >= 13.0 and not sim.flags.has("cabin"))
	# Short of power they burn low, and a supply near its limit makes them flutter.
	for id: String in ["balcony", "hall", "commons"]:
		var full := (1.0 - LEANS * smoothstep(0.0, 1.0, sim.forty.wide)) * (1.0 - sim.sag(id)) * (1.0 - sim.strain(id) * (0.05 + 0.10 * absf(sin(_clock * 17.0) * sin(_clock * 6.3)))); var to := snappedf(clampf(full, 0.25, 1.0), 0.02)
		if id == "hall":
			hall.dim("walks", to)
			for k in MillHall.BAYS: hall.dim("bank%d" % k, to)
		else: (hall if id == "balcony" else crew).dim(id, to)
	for id: String in levers: (levers[id] as Node3D).rotation.x = lerpf((levers[id] as Node3D).rotation.x, -0.75 if sim.on[id] else 0.75, minf(1.0, dt * 14.0))
	if _bar: _bar.rotation.z = lerpf(_bar.rotation.z, 0.0 if sim.on.drive else -PI * 0.5, minf(1.0, dt * 12.0))
	for id: String in parts: (parts[id] as Node3D).visible = sim.lacks(id) == "" and id != "coolant"
	windows.follow(sim, ear, _clock, dt); pilot.follow(sim, ear, dt); heard.append_array(pilot.heard); pilot.heard.clear()
	spray.emitting = sim.leaking() > 0.0; spray.amount_ratio = maxf(0.05, sim.leaking())
	# The store is a place: each slot shows how full it is.
	for k in fills.size(): var full := 1.0 - exp(-float(sim.store[MillMap.MATERIALS[k]]) / 14.0); fills[k].scale.y = lerpf(fills[k].scale.y, maxf(0.03, full * 3.15), minf(1.0, dt * 1.5))
	var eats := sim.intake; cold_ends[0].show_as([eats.milled[1] / MillIntake.WORTH, eats.milled[2] / MillIntake.WORTH], [eats.making(sim, 1), eats.making(sim, 2)], 1.0 if sim.cool() and sim.live("coolant") else 0.0, dt)
	hall.drums[0].rotation.x += sim.spin * dt * 0.85; var trying: Variant = sim.on.drive and sim.live("drive"); var way := sim.phase()
	_ragged = move_toward(_ragged, 1.0 if trying and way < 0 else 0.0, dt * 2.0); _seam_turn += dt * (sim.spin * 1.6 + (0.25 if trying and way > 0 else 0.0) - (0.8 if trying and way < 0 else 0.0))
	_seam.set_shader_parameter("glow", (1.0 if trying else (0.12 if sim.live("drive") else 0.0)) * 3.0); _seam.set_shader_parameter("turn", _seam_turn); _seam.set_shader_parameter("ragged", _ragged)
	for k in 2: hall.leaves[k].position.x = (-1.0 if k == 1 else 1.0) * sim.open * MillPorch.OPENS; hall.names[k].position.x = (1.0 if k == 0 else -1.0) * (4.1 + sim.open * MillPorch.OPENS); _leaf_solids[k].position.x = (4.0 + sim.open * MillPorch.OPENS) * (1.0 if k == 0 else -1.0)
	crew.visible = watched or sim.open > 0.0 or (ear.z > 98.0 and (MillPorch.aboard(ear) or ear.distance_to(MillPorch.AT) < 14.0))
	var near := ([ear] + others).any(func(p: Vector3) -> bool: return Vector2(p.x, p.z - LOCK - 10.0).length() < 4.0) and (sim.open >= 1.0 or sim.flags.has("crewlock")) or propped and _crew_open > 0.0
	# With no current they still give to whoever leans on them: a door between people and their beds was never let lock itself.
	var fed := sim.bus()
	if near and _crew_open == 0.0: _sound("door" if fed else "groan2", Vector3(0, 1.5, LOCK + 10), 0.8 if fed else 0.35, 1.2 if fed else 1.9, 12.0)
	_crew_open = move_toward(_crew_open, 1.0 if near else 0.0, dt * (PARTS if fed else PUSHED)); for k in 2: _crew_doors[k].position.x = (-1.0 if k == 0 else 1.0) * smoothstep(0.0, 1.0, _crew_open) * 1.36
	(_crew_solid.get_child(0) as CollisionShape3D).disabled = _crew_open > 0.55
	var busy := sim.printing != "" and sim.live("printer"); var t := _clock * 2.6 * maxf(0.25, sim.pace("printer")) if busy else 0.0; head.rotation.y = t * 0.6 if draws < 0.0 else _clock * 1.9; var tall := printed_ghost.mesh.get_aabb().size.y * printed_ghost.scale.y if busy and printed_ghost != null else 1.1; head.position = head.position.lerp(MillMap.place("printer", MillMap.DISH + Vector3(0, (tall if draws < 0.0 else draws) + 0.02, 0)), minf(1.0, dt * (4.0 if draws < 0.0 else 14.0))); carriage.position = head.position
	_print_ghost(sim)
	if _slow <= 0.0: _slow = 0.2; _write(sim)
	if MillHall.INSIDE.has_point(ear): hall.air.rest = Hall.AIR * (MillHall.REST if sim.working("hall") else MillHall.REST_DARK); hall.air.throw(hall.burning().merged({"sun": Color.WHITE * (MillHall.SUN_BOUNCE if sim.working("hall") else MillHall.SUN_BOUNCE_DARK)}, true))
	else: hall.air.leave()
	if crew.air == null: return
	if crew.visible: crew.air.throw(hall.burning().merged(crew.burning(), true).merged(crew.also, true).merged({"sun": Color.WHITE * Commons.SUN_BOUNCE}, true))
	else: crew.air.leave()
	# Mirrors are taken again once the lights have settled, one a frame.
	if _relight > 0.0: _relight -= dt; if _relight <= 0.0: _probe = _probes.size()
	if _probe > 0 and not _probes.is_empty(): _probe -= 1; (_probes[_probe] as ReflectionProbe).position.y += 0.001 if fmod(_clock, 0.02) < 0.01 else -0.001


## The part taking shape under the printer's head.
func _print_ghost(sim: MillSim) -> void:
	if sim.printing == "":
		if printed_ghost != null: printed_ghost.queue_free(); printed_ghost = null
		return
	if printed_ghost == null: printed_ghost = hall.put(sim.printing, Vector3.ZERO, 0, true); printed_ghost.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var done := clampf(1.0 - sim.print_left / float(MillMap.RECIPES[sim.printing][1]), 0.03, 1.0); var box := printed_ghost.mesh.get_aabb(); printed_ghost.scale = Vector3(1, done, 1); printed_ghost.position = MillMap.place("printer", MillMap.DISH - Vector3(0, box.position.y * done, 0))


## How much is in the wheels, of ten thousand, and how it goes.
func _store(sim: MillSim) -> String:
	var w := sim.wheels; var kw := w.taking(sim) - float(sim.net_of("wheels").get("deep", 0.0)); var text := "%5.0f / 10000 MJ\n" % (w.kilojoules() / 1000.0)
	if not sim.on.wheels: return text + "OUT"
	if w.full(): return text + "FULL"
	return text + ("%+.0f kW" % kw if absf(kw) >= 0.5 else "NOTHING SPARE") + ("  " + MillSleep.days_of(w.eta(sim) / MillSleep.DAY).to_upper() if w.eta(sim) < INF else "")


## What the watch's desk says stands between here and a fire, a line to each thing.
func _desk(sim: MillSim) -> String:
	var f := sim.fire; var v := sim.voyage
	if f.lit:
		if v.going(): return "UNDER WAY\n%s\n\n%.1f DAYS\n%d KM" % [MillVoyage.NAMES[v.bound].to_upper(), v.left(), roundi(v.off() / 1000.0)]
		if v.bound != v.here: return "BOUND FOR\n%s\n%.1f DAYS\n\n%s" % [MillVoyage.NAMES[v.bound].to_upper(), v.takes(), "PLUG SHUT" if v.holds(sim) == "" else "SHE IS HELD"]
		return "BURNING\n%4.0f kW\nHELD BY %d\n\nLYING AT\n%s" % [MillFire.GIVES, MillFire.HOOPS - f.short(), MillVoyage.NAMES[v.here].to_upper()]
	var least := 1.0; var broken := false
	for k in MillFire.HOOPS:
		if f.out[k]: continue
		least = minf(least, f.cold[k]); broken = broken or (k == MillFire.BURNT and not f.whole(sim, k))
	return "VESSEL  %s\nHOOPS   %s\nCOLD    %3.0f%%\nFUEL    FULL\nWHEELS  %d\nWANTS   %d MJ" % ["OPEN" if f.cover < 1.0 else ("EMPTY" if f.empty() else "AIR %3.0f%%" % (f.air * 100.0)), "BROKEN" if broken else "%d OF %d" % [MillFire.HOOPS - f.short(), MillFire.HOOPS], floorf(least * 100.0), floori(sim.wheels.kilojoules() / 1000.0), roundi(f.shove())]


func _write(sim: MillSim) -> void:
	# A slot with nothing in it blinks amber, power or no power: each has a little cell of its own.
	for id: String in slots: (slots[id] as MeshInstance3D).visible = sim.lacks(id) != "" and fmod(_clock, 1.4) < 0.8
	for id: String in screens:
		var l: Label3D = screens[id]; var text := ""; var bad := false
		if sim.live(id):
			match id:
				"cell": text = "2 kW"
				"pilot":
					var kw := sim.gives("pilot"); text = "OUT %2.0f / %2.0f kW\n" % [minf(sim.net_of("pilot").demand, 99), kw]
					for k in 2: var c := sim.fuel_in(k); text += "%s  %s\n" % ["AB"[k], "--" if c < 0 else ("%3.0f%%" % (sim.items[c].fuel * 100.0))]
				"heart": text = heart_says.call() if heart_says.is_valid() else ""
				"drive":
					var row := func(name: String, good: bool) -> String: return "%-8s%s\n" % [name, "ok" if good else "FAULT"]
					bad = not sim.faults().is_empty(); text = "MILL 1\n" + row.call("DRUM", sim.clear("car1")) + row.call("RELAY", sim.lacks("drive") == "") + row.call("PHASES", sim.phase() != 0) + row.call("COOLANT", sim.cool())
					if sim.on.drive: text = "MILL 1\n\n%3.0f%%\n%s" % [absf(sim.spin) * 100.0, "REVERSED" if sim.phase() < 0 else "RUNNING"]; bad = sim.phase() < 0
				"printer": text = "MAKING\n%s\n%2.0f s" % [(MillMap.ITEMS[sim.printing][0] as String).to_upper(), ceilf(sim.print_left)] if sim.printing != "" else ("TAKE IT" if sim.in_place("tray_out") >= 0 else "READY") + "\n\nMETAL  %3d\nCOPPER %3d\nCHIPS  %3d\nRESIN  %3d" % [sim.store.metal, sim.store.copper, sim.store.chips, sim.store.resin]
				"lance": text = "LANCE\n\n" + ("OFF" if not sim.on.lance else ("ALL FULL" if sim.intake.resting else ("WAITING" if sim.intake.hung.size() >= MillIntake.HANGS else "CUTTING")))
				"intake":
					var stuck := sim.intake.jams(sim); bad = stuck > 0; text = "INTAKE %s\n" % ("OFF" if not sim.on.intake else "%3.0f%%" % (sim.intake.pull(sim) * 100.0))
					for k in range(1, 4): text += "%-6s %3.0f%%\n" % [["", "IRON", "COPPER", "ICE"][k], sim.intake.hopper[k] / MillIntake.HOLDS * 100.0]
					if stuck > 0: text += "CAUGHT %d" % stuck
				"bearings": bad = sim.on.bearings and not sim.wheels.up; text = "WHEEL\nBEARINGS\n" + ("OFF" if not sim.on.bearings else ("AFLOAT" if sim.wheels.up else "NOT LIFTED\nMILL CAN STOP"))
				"wheels": text = _store(sim)
				"strike": text = _desk(sim); bad = not sim.fire.lit and not sim.fire.faults(sim).is_empty()
				"tanks": text = "FULL\nD 100%\nHE-3 99.6%  T 0.4%"
				"port": text = "PORT\n\n" + ("OPEN" if sim.port >= 1.0 else ("OPENING" if sim.on.port else "SHUT"))
				"grinder", "grinder2": var bay := bays[MillMap.BAYS.find(id)]; text = "%s\n\nWAITING %2d" % [("UNMAKING" if bay.eating >= 0 else "READY") if sim.on[id] else "OFF", bay.waiting.size()]
				_:
					text = (MillMap.MACHINES[id].name as String).to_upper() + "\n"; bad = sim.lacks(id) != "" or (id == "blast" and not sim.clear("car2"))
					text += "NO FUSE" if sim.lacks(id) != "" else ("TRACK BLOCKED" if bad else (("OPEN" if sim.open >= 1.0 else ("OPENING" if sim.on.blast else "SHUT")) if id == "blast" else (("HOLDS" if sim.jammed else "WINDING") if id == "hoist" and sim.on[id] else ("HOME" if id == "hoist" and sim.raised >= MillSim.WINDS else ("ON" if sim.on[id] else "OFF")))))
		elif id == "pilot" and sim.tripped: text = "BREAKER OPEN\nRESET"; bad = true
		elif id == "pilot" and not sim.on.pilot: text = "OFF" if sim.fuel_in(0) >= 0 or sim.fuel_in(1) >= 0 else "NO FUEL"
		l.text = text; l.modulate = (Color(1.0, 0.62, 0.2) if bad else Color(0.6, 0.92, 1.0)) * 1.5
	for key: String in rings:
		var id := key.get_slice(":", 0); var k := int(key.get_slice(":", 1)); var col := Color(0.25, 0.85, 1.0); var bright := 0.0
		if id == "phases": col = MillMap.PHASE_COLOURS[k]; bright = 3.0 if sim.live("drive") else 0.7
		elif id == "ring": col = Color(0.8, 0.85, 0.9); bright = 0.6 if sim.live("drive") else 0.15
		elif sim.live(id): bright = 3.5; col = MillRope.HUES[0] if sim.load_of(id) < 0.75 else MillRope.HUES[1]
		(rings[key] as MeshInstance3D).set_surface_override_material(0, _ring(col, bright))
