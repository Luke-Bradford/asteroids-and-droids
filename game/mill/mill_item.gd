class_name MillItem
extends RigidBody3D
## One thing that can be picked up. It has weight, knocks against what it hits, and can be
## stood somewhere by the rules (a cradle, the tray, the printer) instead of lying about.

signal knocked(item: MillItem, speed: float)

## Things with holes one can see and reach through: solid only where their bars are, [middle, size].
const OPEN := {"SledKeel": [
	[Vector3(0, 0.262, 0.52), Vector3(2.40, 0.085, 0.12)], [Vector3(0, 0.262, -0.52), Vector3(2.40, 0.085, 0.12)],
	[Vector3(1.19, 0.265, 0), Vector3(0.10, 0.26, 1.22)], [Vector3(-1.19, 0.265, 0), Vector3(0.10, 0.26, 1.22)],
	[Vector3(-0.58, 0.255, 0), Vector3(0.12, 0.06, 1.02)], [Vector3(0, 0.255, 0), Vector3(0.12, 0.06, 1.02)], [Vector3(0.58, 0.255, 0), Vector3(0.12, 0.06, 1.02)]],
	# A lid is a plate with a skirt down each side, and the keel stands in the hollow under it.
	"SledLeft": [
	[Vector3(-0.57, 0.368, 0), Vector3(1.10, 0.110, 1.24)], [Vector3(-0.52, 0.20, 0.632), Vector3(0.66, 0.23, 0.07)], [Vector3(-0.52, 0.20, -0.632), Vector3(0.66, 0.23, 0.07)],
	[Vector3(-1.02, 0.47, 0.575), Vector3(0.12, 0.09, 0.05)], [Vector3(-1.02, 0.47, -0.575), Vector3(0.12, 0.09, 0.05)]], "SledRight": [
	[Vector3(0.57, 0.368, 0), Vector3(1.10, 0.110, 1.24)], [Vector3(0.52, 0.20, 0.632), Vector3(0.66, 0.23, 0.07)], [Vector3(0.52, 0.20, -0.632), Vector3(0.66, 0.23, 0.07)],
	[Vector3(1.02, 0.47, 0.575), Vector3(0.12, 0.09, 0.05)], [Vector3(1.02, 0.47, -0.575), Vector3(0.12, 0.09, 0.05)]]}

## Paints that are loose wire on a thing: it does not come to rest on those.
const LIMP := {"JunkFan": ["hand_lead"], "JunkMotor": ["hand_lead"]}

## From this number on, `which` in kit/skin.gdshaderinc says that it is one of many alike: some are cleaner, some are worn further.
const COPIES := 100.0

static var _hulls := {}
var id := 0
var kind := ""
## No two couches of the commons that stand together are alike, nor two tables: by what is left of its number after five.
const OTHERS := {"Couch": {0: "CouchB", 2: "CouchC"}, "Table": {3: "TableB"}}
var model: MeshInstance3D
var _look := ""
var size := 0.3
var carried := false
var wheel: MeshInstance3D
var _speed := 0.0
var _rang := 0.0
## How the hall's air and floor slow it.
var _damps := Vector2(0.15, 0.6)


func setup(hall: MillHall, n: int, what: Dictionary) -> void:
	id = n; kind = what.kind; var other: String = OTHERS.get(kind, {}).get(n % 5, ""); var look := other if hall.pieces.has(other) else kind if kind != "Rubble" or n % 3 == 0 else "Rubble%d" % (n % 3); model = hall.put(look, Vector3.ZERO, 0, true) if kind != MillSleeve.KIND and not MillGate.STONES.has(kind) else _plain(); _look = look; if model.get_parent() != self: model.reparent(self, false)
	model.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if hall.fitted.has(look) or hall.dressed.has(look): model.set_instance_shader_parameter("which", COPIES + n % 997)
	if kind == CaseNames.KIND: CaseNames.give(model, n)
	if kind in MillGarden.SORTS: for k in model.mesh.get_surface_count(): model.set_surface_override_material(k, MillPlot._leaf(kind, model.mesh.surface_get_material(k)))
	if kind == MillSleeve.KIND: MillSleeves.solid(self)
	elif OPEN.has(look):
		for bar: Array in OPEN[look]: var s := BoxShape3D.new(); s.size = bar[1]; var part := CollisionShape3D.new(); part.shape = s; part.position = bar[0]; add_child(part)
	else:
		# A cut stone is a box: there is nothing about it to make simpler, and trying takes four pictures' time.
		if not _hulls.has(look): _hulls[look] = MillGate.cut(kind).create_convex_shape(true, false) if MillGate.STONES.has(kind) else _hulled(_stiff(model.mesh, LIMP.get(look, [])))
		var c := CollisionShape3D.new(); c.shape = _hulls[look]; add_child(c)
	var room := MillSleeves.ROOM if kind == MillSleeve.KIND else MillGate.cut(kind).get_aabb() if MillGate.STONES.has(kind) else model.mesh.get_aabb(); size = room.size.length() * 0.5
	mass = MillMap.ITEMS[kind][1]; collision_layer = 2; collision_mask = 1 | 2 | 4; contact_monitor = true; max_contacts_reported = 2; continuous_cd = size < 0.25; linear_damp = 0.15; angular_damp = 0.6
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; center_of_mass = room.get_center(); var p := PhysicsMaterial.new(); p.friction = 0.75; p.bounce = 0.06; physics_material_override = p
	if kind == "Gyre": wheel = hall.put("GyreWheel", Vector3.ZERO, 0, true); wheel.reparent(model, false); wheel.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if kind == MillHome.BOARD: MillHomes.written(self)
	transform = Transform3D(Basis(what.turn as Quaternion), what.at); can_sleep = true; body_entered.connect(_touched); if MillPick.out(position): _lit(); afloat()


## The shape a thing knocks against and stands on: of all the corners there are to what is drawn, those which are furthest any way one can look. The engine's own
## simpler shapes have 32 points that are near them: racks sank six centimetres into the deck on those, and couches stood two over it.
const MOST := 160
static var _ways := PackedVector3Array()
static func _hulled(mesh: Mesh) -> ConvexPolygonShape3D:
	if _ways.is_empty():
		for axis in 3: for s: float in [-1.0, 1.0]: for a in 8: # Almost straight at each side: the corners it can lie on.
			var v := Vector3.ZERO; v[axis] = s; v[(axis + 1) % 3] = 0.04 * cos(a * TAU / 8 + 0.3); v[(axis + 2) % 3] = 0.04 * sin(a * TAU / 8 + 0.3); _ways.append(v)
		for x in range(-1, 2): for y in range(-1, 2): for z in range(-1, 2): if Vector3(x, y, z) != Vector3.ZERO: _ways.append(Vector3(x, y, z).normalized())
		for k in 90: var h := 1.0 - (k + 0.5) / 45.0; var flat := sqrt(1.0 - h * h); _ways.append(Vector3(cos(k * 2.399963) * flat, h, sin(k * 2.399963) * flat))
	var all := mesh.create_convex_shape(true, false).points; var some := {}; var long := mesh.get_aabb().size.max(Vector3.ONE * 0.002) # A pipe is looked at as if it were as wide as it is long.
	for way in _ways:
		var best := -INF; var who := 0; way /= long
		for k in all.size(): var d := way.dot(all[k]); if d > best: best = d; who = k
		some[all[who]] = true
	# And any that none of those is near: the tip of a chair's toe, which sticks out between two ways of looking.
	var near := maxf(0.02, long.length() * 0.03); near *= near
	for p in all: if some.size() < MOST and not some.keys().any(func(q: Vector3) -> bool: return q.distance_squared_to(p) < near): some[p] = true
	var out := ConvexPolygonShape3D.new(); out.points = PackedVector3Array(some.keys()); return out


## A shape without those of its paints.
static func _stiff(mesh: Mesh, limp: Array) -> Mesh:
	if limp.is_empty(): return mesh
	var out := ArrayMesh.new()
	for k in mesh.get_surface_count(): if mesh.surface_get_material(k).resource_name not in limp: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mesh.surface_get_arrays(k))
	return out


## A hoop or a cut stone, out of what tools/blender/weigh_house.py draws. Which of a pair a hoop is goes by its number: they are made one after the other.
func _plain() -> MeshInstance3D:
	var set_ := MillSleeves.fitted(); if kind != MillSleeve.KIND: var stone := set_.put(kind); add_child(stone); return stone
	var m := set_.put("Sleeve%d" % (1 + id % 2)); add_child(m)
	for s: float in [-1.0, 1.0]: var foot := set_.put("SleeveFoot", Vector3(s, 1, 1) * MillSleeves.FOOT); m.add_child(foot)
	return m


## Somebody walks into it. They lean on it as one does who wants it along and not over: never with more than gets it going, and with a hand on top, so that what
## stands goes upright until it has come to rest. Over an edge, or at a run (`hard`), nobody steadies it.
const GETS := 60.0
const STEADIED := 1.5
var _led := 0.0
static func shove(r: RigidBody3D, way: Vector3, pace: float, dt: float, hard := false) -> void:
	var short := pace - r.linear_velocity.dot(way); var t := r as MillItem
	if t != null: t._lead(0.0 if hard else STEADIED)
	if short > 0.0: r.apply_central_impulse(way * (short if hard else minf(short, GETS * dt)) * r.mass)
func _lead(seconds: float) -> void:
	var on := seconds > 0.0 and (_led > 0.0 or global_basis.y.y > 0.98); _led = seconds if on else 0.0
	if on != axis_lock_angular_x: axis_lock_angular_x = on; axis_lock_angular_z = on
func _led_on(dt: float) -> void:
	_led -= dt; if _led <= 0.0 or carried or freeze or linear_velocity.y < -1.0 or (_led < STEADIED - 0.2 and linear_velocity.length() < 0.1): _lead(0.0)


## Stand it somewhere, still, or let it go.
func stand(at: Transform3D, seen := true) -> void: freeze = true; transform = at; visible = seen; collision_layer = 2 if seen else 0; linear_velocity = Vector3.ZERO
func loose() -> void: freeze = false; visible = true; collision_layer = 2; sleeping = false


## The parts of a sled hook over one another: a lid hangs over the keel by its skirts, and a tray stands between its bars. Whoever pulls
## at one prises it off, so while it is in hand it takes no notice of the others.
const HOOKS := "Sled"
var _hooked: Array[PhysicsBody3D] = []
func prise(game: MillGame) -> void:
	if not kind.begins_with(HOOKS): return
	settle()
	for w: String in game.view.cars: for b: StaticBody3D in game.view.cars[w]: if b != null and b.global_position.distance_to(global_position) < size * 2.0: _hooked.append(b)
	for t: MillItem in game.things.values(): if t != self and t.kind.begins_with(HOOKS) and t.global_position.distance_to(global_position) < size * 2.0: _hooked.append(t)
	for b in _hooked: add_collision_exception_with(b)
func settle() -> void:
	# What it came off may have been cut away or ground up meanwhile.
	for b: Variant in _hooked: if is_instance_valid(b): remove_collision_exception_with(b)
	_hooked.clear()


## What is new knows of no space it is in for a tick or two, and would be pulled down by the whole world's weight. Out there that is a push.
var _new := 0
func afloat() -> void: _new = 3; gravity_scale = 0.0


## What is out among the rocks is lit as they are, and nothing slows it.
var _out := false
func _lit() -> void:
	_out = MillPick.out(position) and not MillTurn.within(position); var aboard := MillKettle.within(position) or MillParasol.within(position) or MillGate.within(position); linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE if _out else RigidBody3D.DAMP_MODE_COMBINE; angular_damp_mode = linear_damp_mode as int as RigidBody3D.DampMode; linear_damp = 0.0 if _out else _damps.x; angular_damp = 0.02 if _out else _damps.y
	for m: Node in find_children("*", "GeometryInstance3D", true, false): (m as GeometryInstance3D).layers = MillRock.ADRIFT if _out and not aboard else 1


func _physics_process(dt: float) -> void:
	if _new > 0:
		_new -= 1; if _new == 0 and not carried: gravity_scale = 1.0
	if MillPick.out(position) != _out: _lit()
	if _led > 0.0: _led_on(dt)
	_speed = maxf(linear_velocity.length(), _speed * 0.8); _rang -= dt
	if _shade == null or global_transform != _shaded or _shade.visible == carried: _rests()


## The dark under what lies on something. No lamp here is near enough to draw it, and without it a box looks as if it hung a finger off the floor.
## It is thrown a hand's breadth down from the lowest corner, so whatever is held up higher than that has none.
const UNDER := 0.09
## What is wider lies on its corners with room under it: the shade of a fallen crane was a black field of eight metres by sixteen.
const WIDEST := 14.0
static var _dim: Texture2D
## What stands on feet is dark under those, and hardly at all between them: where each stands, how long and wide it is; how far the thing over them reaches, and
## how much shade that gives by itself. As tools/blender/commons_deck.py draws them: SHOES, and a table's four arms.
const FEET := {
	"Couch": [[Vector2(0.30, -1.528), Vector2(0.30, 0), Vector2(0.30, 1.528), Vector2(-0.30, -1.528), Vector2(-0.30, 0), Vector2(-0.30, 1.528)], Vector2(0.40, 1.50), 0.34],
	"Table": [[Vector2(0.212, 0.212), Vector2(-0.212, 0.212), Vector2(0.212, -0.212), Vector2(-0.212, -0.212)], Vector2(0.10, 0.10), 0.30]}
static var _trodden := {}
var _shade: Decal
var _shaded := Transform3D()
func _rests() -> void:
	if _shade == null:
		if _dim == null: _dim = _soft()
		_shade = Decal.new(); _shade.top_level = true; _shade.texture_albedo = _dim; _shade.normal_fade = 0.7; _shade.upper_fade = 0.02; _shade.lower_fade = 0.6; _shade.cull_mask = 1 | Hall.UNDERFOOT; _shade.distance_fade_enabled = true; _shade.distance_fade_begin = 16.0; _shade.distance_fade_length = 5.0; add_child(_shade)
	_shaded = global_transform; _shade.visible = not carried
	if _about != null: _about.visible = not carried
	if carried or model == null: return
	var box := model.mesh.get_aabb(); var at := global_transform * model.transform; var long := at.basis * Vector3(box.size.x, 0, 0); var turn := atan2(-long.z, long.x) if Vector2(long.x, long.z).length() > 0.05 else 0.0
	var flat := Basis(Vector3.UP, turn); var seen := _spans(Transform3D(flat, Vector3.ZERO).affine_inverse() * at, box); var middle := seen.get_center()
	if FEET.has(kind): _shade.texture_albedo = _under_feet(box)
	_shade.size = Vector3(seen.size.x * 1.3 + 0.06, UNDER * 2.0, seen.size.z * 1.3 + 0.06); _shade.albedo_mix = 1.0 if seen.size.x * seen.size.z < WIDEST else 0.0; _shade.global_transform = Transform3D(flat, flat * Vector3(middle.x, seen.position.y, middle.z))
	_dims(seen, flat)


## And what stands in a hall lit from all over its roof keeps some of that roof from the floor round it: half of it right beside it, a seventh as far off as
## it is high. Without that a crate under forty lamps looked laid over the picture.
const LOWEST := 0.14
const ROUND := 1.25
const KEPT := 0.52
static var _rounds := {}
var _about: Decal
func _dims(seen: AABB, flat: Basis) -> void:
	var high := minf(seen.size.y, 1.6); var counts := high > LOWEST and seen.size.x * seen.size.z < WIDEST
	if _about == null:
		if not counts: return
		_about = Decal.new(); _about.top_level = true; _about.normal_fade = 0.7; _about.upper_fade = 0.02; _about.lower_fade = 0.6; _about.cull_mask = 1 | Hall.UNDERFOOT; _about.distance_fade_enabled = true; _about.distance_fade_begin = 22.0; _about.distance_fade_length = 8.0; add_child(_about)
	_about.visible = counts and not carried; if not counts: return
	var steps := Vector3i((Vector3(seen.size.x, high, seen.size.z) * 8.0).round()).max(Vector3i.ONE); var off := high * ROUND
	if not _rounds.has(steps): _rounds[steps] = _around(Vector3(steps) / 8.0)
	_about.texture_albedo = _rounds[steps]; _about.size = Vector3(seen.size.x + off * 2.0, UNDER * 2.0, seen.size.z + off * 2.0); var middle := seen.get_center(); _about.global_transform = Transform3D(flat, flat * Vector3(middle.x, seen.position.y, middle.z))


static func _around(box: Vector3) -> Texture2D:
	const DOTS := 40
	var i := Image.create(DOTS, DOTS, false, Image.FORMAT_RGBA8); var half := Vector2(box.x, box.z) * 0.5; var all := half + Vector2.ONE * box.y * ROUND
	for y in DOTS: for x in DOTS:
		var p := (Vector2(x + 0.5, y + 0.5) / DOTS * 2.0 - Vector2.ONE) * all; var far := (p.abs() - half).max(Vector2.ZERO).length() / box.y
		i.set_pixel(x, y, Color(0.004, 0.004, 0.005, KEPT * (1.0 - far / sqrt(far * far + 1.0)) * smoothstep(ROUND, ROUND * 0.55, far)))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)


## How far it reaches, turned like that. Out of its solid shape: a box round it, leaning, has corners far under the floor, where its shade would not be seen.
func _spans(turned: Transform3D, box: AABB) -> AABB:
	if not _hulls.has(_look): return turned * box
	var points: PackedVector3Array = (_hulls[_look] as ConvexPolygonShape3D).points; var out := AABB(turned * points[0], Vector3.ZERO)
	for p in points: out = out.expand(turned * p)
	return out


func _under_feet(box: AABB) -> Texture2D:
	var name_ := model.mesh.resource_name + kind
	if _trodden.has(name_): return _trodden[name_]
	var over := Vector2(box.size.x, box.size.z) * 1.3 + Vector2(0.06, 0.06); var mid := Vector2(box.get_center().x, box.get_center().z); var dots := Vector2i((over / over[over.max_axis_index()] * 256.0).ceil()); var i := Image.create(dots.x, dots.y, false, Image.FORMAT_RGBA8); var feet: Array = FEET[kind][0]; var reach: Vector2 = FEET[kind][1]
	for y in dots.y: for x in dots.x:
		var p := (Vector2(x + 0.5, y + 0.5) / Vector2(dots) - Vector2(0.5, 0.5)) * over + mid; var off := (p.abs() - reach).max(Vector2.ZERO).length(); var light := 1.0 - float(FEET[kind][2]) * smoothstep(0.26, 0.0, off)
		for f: Vector2 in feet: var d := ((p - f).abs() - Vector2(0.040, 0.028)).max(Vector2.ZERO).length(); light *= 1.0 - 0.88 * exp(-pow(d / 0.040, 1.6)) - 0.11 * exp(-pow(d / 0.130, 2.0))
		var rim := minf(minf(x + 0.5, dots.x - x - 0.5), minf(y + 0.5, dots.y - y - 0.5)); i.set_pixel(x, y, Color(0.004, 0.004, 0.005, (1.0 - light) * smoothstep(0.0, 6.0, rim)))
	i.generate_mipmaps(); _trodden[name_] = ImageTexture.create_from_image(i); return _trodden[name_]


static func _soft() -> Texture2D:
	var i := Image.create(64, 64, true, Image.FORMAT_RGBA8)
	for y in 64: for x in 64: var u := absf(x - 31.5) / 31.5; var v := absf(y - 31.5) / 31.5; i.set_pixel(x, y, Color(0.004, 0.004, 0.005, 0.86 * smoothstep(1.0, 0.60, pow(pow(u, 3.5) + pow(v, 3.5), 1.0 / 3.5))))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)


func _touched(_other: Node) -> void:
	if _rang > 0.0 or _speed < 0.7 or freeze: return
	_rang = 0.14; knocked.emit(self, _speed)
