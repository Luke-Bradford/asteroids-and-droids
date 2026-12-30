class_name MillPeople
extends Node3D
## The Forty: ten bodies, and what they lay down in. tools/blender/folk_*.py made them and worked out how their clothes hang while they stand, walk, sit
## down and get up; kit/folk*.gdshader shows it. Here is who has on what, and what each is doing. Nobody's face is shown: they turn from a droid's lamp.
## Somebody is told where to be and how, and goes there by themselves.

const FROM := "res://assets/models/folk/"
const PACE := 0.75
const TURNS := 1.9
## How near a droid may come before they look away from its lamp; how far the shoulders go, and the head.
const MINDS := 10.0
const SHOULDERS := 0.42
const HEAD := 0.95
## How much further their heads go down for a lamp they cannot turn from; and how far they lift them, now and then, when there is none.
const BOWS := 0.42
const LIFTS := 0.30
## Of so many who sit, one has nodded off.
const DOZES := 6
## Seconds: standing comes round, sitting comes round, getting up, sitting down, and from one thing into the next.
const STANDS := 8.0
const SAT := 8.0
const UP := 3.0
const DOWN := 2.9
const INTO := 0.5
## Past this from the eye, metres, they are only looked at every third time.
const FAR := 13.0
## The order they come in: whoever has the day is the first, with a cup. The girl is there once.
const BODIES := "cbfahegdi"
## After the first so many there is no more of the last of those: a man with his arms folded is known again.
const TWICE := 18
const LATER := "cbfahegd"
const GIRL := 9
const KNIT := 0.0
const CABLE := 2.0
const WAFFLE := 3.0
const DRILL := 4.0
const BLANKET := 5.0
## Whose head it is in each of the beds folk_beds.py made up.
const ROW := 10                                # beds in one, and all of them
const MOST_BEDS := 40
const WOKEN := 1                              # the bed, and who gets up out of it, and she is a "b"
const LIES := ["c", "b", "g", "f", "e", "h"]
## Out of how many it is dealt: more of those whose head is seen from the foot of the bed as well.
const LYING := [0, 0, 2, 2, 3, 3, 1, 4, 5]
const WAKES := "lies6"
const JOHNS := "bd"
## What is done once and does not come round.
const ONCE := ["rise", "offers"]
const HOLDS_OUT := 2.2
## Coming to lean on something, and off it again; and who can: their hands were worked out for a counter as high as it is.
const SETTLES := 1.1
const LEANERS: Array[int] = [8, 2]
const TOPS: Array[Color] = [Color(0.503, 0.399, 0.257, CABLE), Color(0.257, 0.275, 0.174, KNIT), Color(0.160, 0.200, 0.235, KNIT), Color(0.302, 0.329, 0.337, KNIT), Color(0.311, 0.110, 0.079, KNIT), Color(0.554, 0.468, 0.320, CABLE), Color(0.225, 0.162, 0.118, KNIT), Color(0.155, 0.192, 0.155, CABLE), Color(0.364, 0.248, 0.097, KNIT), Color(0.211, 0.229, 0.248, CABLE), Color(0.250, 0.125, 0.148, KNIT)]
const LEGS: Array[Color] = [Color(0.173, 0.189, 0.211, DRILL), Color(0.342, 0.298, 0.222, DRILL), Color(0.238, 0.250, 0.198, DRILL), Color(0.134, 0.144, 0.164, DRILL), Color(0.382, 0.355, 0.304, DRILL)]
const UNDER: Array[Color] = [Color(0.464, 0.424, 0.344, WAFFLE), Color(0.287, 0.295, 0.295, WAFFLE), Color(0.352, 0.295, 0.229, WAFFLE)]
const WOOLS: Array[Color] = [Color(0.520, 0.440, 0.310, BLANKET), Color(0.330, 0.360, 0.370, BLANKET), Color(0.275, 0.295, 0.200, BLANKET), Color(0.185, 0.225, 0.265, BLANKET), Color(0.380, 0.230, 0.150, BLANKET), Color(0.420, 0.400, 0.360, BLANKET), Color(0.225, 0.190, 0.160, BLANKET), Color(0.260, 0.165, 0.170, BLANKET)]
const CAPS: Array[Color] = [Color(0.155, 0.174, 0.126), Color(0.293, 0.110, 0.079), Color(0.107, 0.130, 0.155), Color(0.416, 0.346, 0.238), Color(0.116, 0.097, 0.087)]
## Skin, and how red it goes; hair, and how much of it is grey.
const SKIN := {"a": Color(0.150, 0.078, 0.044, 0.12), "b": Color(0.50, 0.335, 0.265, 0.55), "c": Color(0.27, 0.150, 0.092, 0.30), "d": Color(0.41, 0.265, 0.180, 0.30), "e": Color(0.36, 0.222, 0.150, 0.40), "f": Color(0.185, 0.098, 0.056, 0.12), "g": Color(0.46, 0.30, 0.235, 0.55), "h": Color(0.45, 0.30, 0.215, 0.30), "i": Color(0.52, 0.345, 0.275, 0.70), "j": Color(0.35, 0.215, 0.145, 0.35)}
const HAIR := {"a": Color(0.012, 0.010, 0.009, 0.30), "b": Color(0.13, 0.11, 0.09, 0.80), "c": Color(0.011, 0.009, 0.008, 0.04), "d": Color(0.013, 0.010, 0.009, 0.08), "e": Color(0.045, 0.036, 0.028, 0.75), "f": Color(0.010, 0.009, 0.008, 0.22), "g": Color(0.060, 0.036, 0.020, 0.28), "h": Color(0.011, 0.009, 0.008, 0.0), "i": Color(0.115, 0.042, 0.017, 0.0), "j": Color(0.050, 0.028, 0.015, 0.0)}

static var _made := {}
static var _beds: Array[Vector2i] = []
static var _weaves: Texture2DArray
static var _covers := {}
static var _dark: ArrayMesh
static var _still: Array[ShaderMaterial] = []
static var _everybody: Array[MillPeople] = []

var n := 0
var sits := false
var _to: Array[Vector3] = []
var _yaw := 0.0
## Nobody stands quite as they were told to.
var _askew := 0.0
var _then := false
var _cloth := MeshInstance3D.new()
var _body := MeshInstance3D.new()
var _solid: StaticBody3D
## Their blanket is on their bed.
var _without := false
var _keys := {}
var _first := {}
var _ahead := 0.4
var _stride := 0.94
## What they are doing, how far through it, what they did before that and how much of it is left.
var _does := "stand"
var _u := 0.0
var _was := Vector3.ZERO
var _left := 0.0
var _speed := 0.0
var _held := 0.0
var _off := 0.0
var _away := Vector2.ZERO
var _nod := 0.0
var _under := MeshInstance3D.new()
var _age := 0.0
var _tick := 0
## They stand where there is something to lean on, and so to the hand's breadth.
var _leaning := false


## Which body, which of its two heads, and whether turned left to right.
static func who(k: int) -> Array:
	if k == GIRL: return ["j", 0, false, 1.0]
	var m := k if k < GIRL else k - 1; var turn := m / BODIES.length(); var b := BODIES[m % BODIES.length()]
	if m >= TWICE: turn = 2 + (m - TWICE) / LATER.length(); b = LATER[(m - TWICE) % LATER.length()]
	return [b, turn % 2, turn in [1, 2], [1.0, 0.985, 1.015, 0.965, 1.03][turn % 5]]


## One body as it is loaded: its shapes, and what they are shown with.
static func _load(k: String) -> Dictionary:
	if _made.has(k): return _made[k]
	var cloth: ArrayMesh = load(FROM + k + "_cloth.res"); var d := {cloth = cloth, who = [load(FROM + k + "_who0.res"), load(FROM + k + "_who1.res")]}; var bones: Texture2D = load(FROM + k + "_bones.res"); if _weaves == null: _weaves = Texture2DArray.new(); _weaves.create_from_images(load(FROM + "weaves.res").get_meta("each"))
	var m := ShaderMaterial.new(); m.shader = preload("res://kit/folk_cloth.gdshader"); m.set_shader_parameter("page", load(FROM + k + "_page.res")); m.set_shader_parameter("lines", int(cloth.get_meta("lines"))); m.set_shader_parameter("low", _three(cloth.get_meta("low"))); m.set_shader_parameter("high", _three(cloth.get_meta("high")))
	m.set_shader_parameter("mends", load(FROM + "mends.res")); m.set_shader_parameter("johns", k in JOHNS); var s := ShaderMaterial.new(); s.shader = preload("res://kit/folk_solid.gdshader"); var h := ShaderMaterial.new(); h.shader = preload("res://kit/folk_hair.gdshader"); h.set_shader_parameter("strands", load(FROM + "strands.res"))
	for q: ShaderMaterial in [m, s, h]: q.set_shader_parameter("bones", bones); q.set_shader_parameter("weaves", _weaves)
	var u := ShaderMaterial.new(); u.shader = preload("res://kit/folk_under.gdshader"); u.set_shader_parameter("bones", bones); var soles: Array = cloth.get_meta("soles"); u.set_shader_parameter("left", _four(soles[0])); u.set_shader_parameter("right", _four(soles[1])); d.under = u
	d.wear = m; d.solid = s; d.hair = h; _made[k] = d; return d
static func _three(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
static func _four(a: Array) -> Vector4: return Vector4(a[0], a[1], a[2], a[3])


## Three flat squares: one under each foot, and one under all of them.
static func _flat() -> ArrayMesh:
	if _dark != null: return _dark
	var t := SurfaceTool.new(); t.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 3: for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: t.set_uv(c); t.set_uv2(Vector2(k, 0)); t.add_vertex(Vector3(c.x * 2.0 - 1.0, 0, c.y * 2.0 - 1.0))
	_dark = t.commit(); _dark.custom_aabb = AABB(Vector3(-0.8, -0.05, -0.8), Vector3(1.6, 0.1, 1.6)); return _dark


## A bed, from the foot at nought to the head at +z, the wall at +x: a cover over whoever lies there, or as they left it. `side`: -1 with the wall at -x.
## `wakes`: there is a hand on the edge of the bed.
static func lies(c: MeshInstance3D, there: bool, k: int, side := 1.0, wakes := false) -> void:
	c.mesh = cover(there, k, wakes); c.scale.x = side; c.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; if _still.is_empty(): _stills()
	for i in c.mesh.get_surface_count(): c.set_surface_override_material(i, _still[i])
	var b := BODIES[(k * 5 + 2) % BODIES.length()]; var cap := CAPS[k % CAPS.size()]; c.set_instance_shader_parameter("turned", Vector4(0, 0, k + 50.0, 0)); c.set_instance_shader_parameter("on_back", WOOLS[_dealt(k).y]); c.set_instance_shader_parameter("on_top", TOPS[(k * 7 + 3) % TOPS.size()])
	c.set_instance_shader_parameter("of_skin", SKIN[LIES[_dealt(k).x]])
	# She who is seen to wake gets up in what she lay in, and with her own blanket round her.
	if k == WOKEN and there: c.set_instance_shader_parameter("on_top", _lot(TOPS, WOKEN, 0)); c.set_instance_shader_parameter("on_back", _lot(WOOLS, WOKEN, 2))
	c.set_instance_shader_parameter("of_hair", HAIR[LIES[_dealt(k).x]]); c.set_instance_shader_parameter("of_cap", Color(cap.r, cap.g, cap.b, 0.5))
## Which sleeper is in a bed, and which wool is over them: in no order, and never the same in two beds that are seen together.
static func _dealt(k: int) -> Vector2i:
	if _beds.is_empty():
		var dice := RandomNumberGenerator.new(); dice.seed = 23
		for n in MOST_BEDS:
			var near: Array = [1, 2, ROW - 1, ROW, ROW + 1, ROW * 2].filter(func(d: int) -> bool: return d <= n).map(func(d: int) -> Vector2i: return _beds[n - d]); var got := Vector2i.ZERO
			for turn in 40:
				got = Vector2i(1 if n == WOKEN else LYING[dice.randi() % LYING.size()], dice.randi() % WOOLS.size()); if not near.any(func(o: Vector2i) -> bool: return o.y == got.y) and not [1, ROW].any(func(d: int) -> bool: return d <= n and _beds[n - d].x == got.x): break
			_beds.append(got)
	return _beds[k % MOST_BEDS]
static func cover(there: bool, k: int, wakes := false) -> ArrayMesh:
	var n := WAKES if there and wakes else "lies%d" % _dealt(k).x if there else "empty%d" % (k % 3); if not _covers.has(n): _covers[n] = load(FROM + n + ".res")
	return _covers[n]
static func _stills() -> void:
	_load("c"); for n: String in ["cloth", "solid", "hair"]: var m := ShaderMaterial.new(); m.shader = load("res://kit/folk_%s_still.gdshader" % n); m.set_shader_parameter("weaves", _weaves); m.set_shader_parameter("mends", load(FROM + "mends.res")); m.set_shader_parameter("strands", load(FROM + "strands.res")); _still.append(m)


## What somebody has on, out of all there is.
static func _lot(all: Array[Color], k: int, off: int) -> Color: return all[(k * 7 + k / all.size() + off) % all.size()]


func _init(k: int) -> void:
	n = k; add_child(_cloth); add_child(_body); add_child(_under); _under.mesh = _flat(); _under.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var me := who(k); var b: String = me[0]; var d := _load(b); var s: float = me[3]; var side := -1.0 if me[2] else 1.0
	_cloth.mesh = d.cloth; _cloth.material_override = d.wear; _under.material_override = d.under; _body.mesh = d.who[me[1]]; _body.set_surface_override_material(0, d.solid); _body.set_surface_override_material(1, d.hair)
	var from := 0; for c: String in ["stand", "walk", "sit", "rise", "offers", "leans"]: if d.cloth.get_meta("keys").has(c): _keys[c] = int(d.cloth.get_meta("keys")[c]); _first[c] = from; from += _keys[c]
	_ahead = float(d.cloth.get_meta("ahead")) * s; _stride = float(d.cloth.get_meta("stride")) * s; var dice := RandomNumberGenerator.new(); dice.seed = 71 + k * 13; _u = dice.randf(); _age = dice.randf() * 60.0; _without = k > 2 and not (b in "fhij") and dice.randf() < 0.14; _askew = 0.0 if k < 3 else dice.randf_range(-0.30, 0.30)
	var lots := func(all: Array[Color], off: int) -> Color: return _lot(all, k, off)
	var skin: Color = SKIN[b]; var tan := dice.randf_range(0.90, 1.10); var hair: Color = HAIR[b]
	for m: MeshInstance3D in [_cloth, _body]:
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.scale = Vector3(side * s, s, s); m.set_instance_shader_parameter("on_top", lots.call(TOPS, 0)); m.set_instance_shader_parameter("on_legs", lots.call(UNDER if b in JOHNS else LEGS, 1)); m.set_instance_shader_parameter("on_back", lots.call(WOOLS, 2))
		m.set_instance_shader_parameter("of_skin", Color(skin.r * tan, skin.g * tan, skin.b * tan, skin.a)); m.set_instance_shader_parameter("of_hair", hair); var c: Color = lots.call(CAPS, 1); m.set_instance_shader_parameter("of_cap", Color(c.r, c.g, c.b, dice.randf()))
	_under.scale = Vector3(side * s, s, s); _under.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


func _enter_tree() -> void: _everybody.append(self)
func _exit_tree() -> void: _everybody.erase(self)
func _ready() -> void: _solid = MillSolid.box(self, Vector3(0.42, 1.5, 0.42), Vector3(0, 0.75, 0)); _shown()


func _ahead_of(yaw: float) -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))


## There already, without having been seen to go.
func is_at(at: Vector3, yaw: float, seated: bool) -> void:
	position = at; _yaw = yaw; rotation.y = yaw + (0.0 if seated else _askew); _off = 0.0; _to.clear(); _then = false; sits = seated; _speed = 0.0; _left = 0.0; _u = fposmod(_u + 0.37, 1.0); _does = "sit" if seated else "stand"; if is_inside_tree(): _shown()
## Get up and go, by these places, and there face so.
func goes(way: Array[Vector3], yaw: float, seated := false) -> void:
	if seated and _does == "sit" and not way.is_empty() and way[-1].distance_to(position) < 0.1 and absf(angle_difference(yaw, rotation.y)) < 0.1: return # They are.
	_to = way.duplicate(); _yaw = yaw; _then = seated; if _does == "sit": _into("rise", 0.0)
	if seated and not _to.is_empty():
		# To the front of the seat, and round it if it is in the way.
		var seat: Vector3 = _to[-1]; var on := _ahead_of(yaw); var by := (_to[-2] if _to.size() > 1 else position) - seat; var side := Vector3(-on.z, 0, on.x); side *= 1.0 if by.dot(side) >= 0.0 else -1.0
		if by.dot(on) < _ahead + 0.1 and by.distance_to(on * _ahead) > 0.1: _to.insert(_to.size() - 1, seat + side * 0.62 + on * (_ahead - 0.05))
		_to[-1] = seat + on * _ahead
## The first of them can hold out a wrist, to whoever may want to feel for what beats in it.
func offers(on: bool) -> void:
	if on and _does == "stand" and _to.is_empty() and _keys.has("offers"): _into("offers", 0.0)
	elif not on and _does == "offers": _into("stand", 0.0, 1.2)
## A hand flat on the counter before them, for as long as they stand there.
func leans(on: bool) -> void:
	if on and _does == "stand" and _to.is_empty() and not _then and _keys.has("leans") and absf(angle_difference(rotation.y, _yaw)) < 0.03: _into("leans", 0.0, SETTLES)
	_leaning = on and _keys.has("leans")
	if not on and _does == "leans": _into("stand", 0.0, SETTLES)
func going() -> bool: return _then or not _to.is_empty() or _does in ["rise", "down"]


func _into(what: String, u: float, over := INTO) -> void: _was = _pictures(); _left = over; _does = what; _u = u; sits = what in ["sit", "down"]


## The two pictures that what they are doing lies between, and how far.
func _pictures() -> Vector3:
	var c := "rise" if _does == "down" else _does; var many: int = _keys[c]; var first: int = _first[c]; var u := 1.0 - _u if _does == "down" else _u
	if c in ONCE: var x := clampf(u, 0.0, 1.0) * (many - 1); var i := mini(int(x), many - 2); return Vector3(first + i, first + i + 1, x - i)
	var y := fposmod(u, 1.0) * many; var j := int(y) % many; return Vector3(first + j, first + (j + 1) % many, y - floorf(y))


## `lamps` are where droids stand, whose light they turn from.
func step(dt: float, lamps: Array) -> void:
	_age += dt; _left = maxf(0.0, _left - dt); var turns := 0.0
	match _does:
		"rise":
			_u += dt / UP
			if _u >= 1.0: position += _ahead_of(rotation.y) * _ahead; _does = "stand"; _u = 0.0; _left = 0.0; sits = false
		"down":
			_u += dt / DOWN
			if _u >= 1.0: _into("sit", 0.0, 0.3); if not _to.is_empty(): goes(_to, _yaw, _then)
		"offers": _u = minf(1.0, _u + dt / HOLDS_OUT); if not _to.is_empty(): _into("stand", 0.0)
		"leans": _u = fposmod(_u + dt / STANDS, 1.0); if not _to.is_empty(): _into("stand", 0.0)
		"sit": _u = fposmod(_u + dt / SAT, 1.0)
		_: turns = _on_foot(dt, lamps)
	_looks(dt, lamps, turns); _tick += 1; var eye := get_viewport().get_camera_3d() if is_inside_tree() else null
	if eye == null or _tick % 3 == n % 3 or eye.global_position.distance_to(global_position) < FAR: _shown()


## Standing, walking, and turning on the spot, which is done by stepping round. Gives back how fast they turn.
func _on_foot(dt: float, lamps: Array) -> float:
	var want := _yaw + _off + (0.0 if _then or sits or _leaning else _askew); var fast := 0.0
	if not _to.is_empty():
		var by := (_to[0] - position) * Vector3(1, 0, 1); var last := _to.size() == 1; var d := by.length()
		if d < (0.05 if last else 0.30): position = _to[0] if last else position; _to.pop_front(); return 0.0
		want = atan2(-by.x, -by.z); var off := absf(angle_difference(rotation.y, want)); fast = PACE * clampf(1.25 - off * 1.1, 0.0, 1.0) * (clampf(d / 0.45, 0.35, 1.0) if last else 1.0)
		if _met(by / maxf(d, 0.001), lamps, dt): fast = 0.0
	elif _then and absf(angle_difference(rotation.y, _yaw)) < 0.02: _then = false; position -= _ahead_of(rotation.y) * _ahead; _into("down", 0.0, 0.25); _speed = 0.0; return 0.0
	_speed = move_toward(_speed, fast, dt * 1.3); var was := rotation.y; rotation.y = rotate_toward(rotation.y, want, dt * TURNS * (0.55 if fast <= 0.0 else 1.0)); var turned := absf(angle_difference(was, rotation.y)) / maxf(dt, 0.0001)
	if _speed > 0.0:
		var on := _ahead_of(rotation.y); if not _to.is_empty() and _to.size() == 1: on = on.lerp(((_to[0] - position) * Vector3(1, 0, 1)).normalized(), 0.7)
		var goes_ := on * _speed * dt; position += goes_ if _to.is_empty() or goes_.length() < (_to[0] - position).length() else (_to[0] - position); if not _to.is_empty(): position.y = move_toward(position.y, _to[0].y, dt)
	var steps := _speed > 0.04 or turned > 0.25
	if steps and _does == "stand": _into("walk", 0.0)
	elif not steps and _does == "walk": _into("stand", 0.0)
	_u = fposmod(_u + (maxf(_speed / _stride, turned * 0.42) if _does == "walk" else 1.0 / STANDS) * dt, 1.0); return turned


## Is a droid, or somebody else, where they want to go? Of two people the one who came later waits, and not for ever.
func _met(on: Vector3, lamps: Array, dt: float) -> bool:
	for p: Vector3 in lamps: var by := (p - position) * Vector3(1, 0, 1); if by.length() < 0.9 and by.dot(on) > 0.0: return true
	if _held < 2.5: for o in _everybody: if o.n < n and o != self and o.visible and absf(o.position.x - position.x) < 0.8: var by := (o.position - position) * Vector3(1, 0, 1); if by.length() < 0.75 and by.dot(on) > 0.35 * by.length(): _held += dt; return true
	_held = maxf(0.0, _held - dt * 0.25) if _held < 2.5 else 0.0 if _held > 6.0 else _held + dt; return false


## Never toward a lamp. Whoever has their back to it already leaves it at that; whoever faces it turns their head from it, then their shoulders, and last their feet.
func _looks(dt: float, lamps: Array, turning: float) -> void:
	var far := 0.0; var near := 0.0; var left := PI
	for p: Vector3 in lamps:
		var by := (p - position) * Vector3(1, 0, 1); var d := by.length(); if d > MINDS or d < 0.05: continue
		var f := angle_difference(atan2(-by.x, -by.z), _yaw); var much := clampf(PI * 0.66 - absf(f), 0.0, SHOULDERS + HEAD + 0.5) * smoothstep(MINDS, MINDS - 2.5, d); if much > absf(far): far = much * (1.0 if f >= 0.0 else -1.0); near = smoothstep(MINDS, MINDS - 2.5, d); left = absf(f)
	# And when nobody shines at them they look about a little, each when they feel like it.
	var idle := (sin(_age * 0.31 + n) * 0.5 + sin(_age * 0.127 + n * 2.3) * 0.5); idle = signf(idle) * smoothstep(0.35, 0.75, absf(idle)) * 0.42 if turning < 0.2 and _does != "walk" else 0.0
	var head := clampf(far, -HEAD, HEAD) if far != 0.0 else idle; var body := clampf(far - head, -SHOULDERS, SHOULDERS) + head * 0.12; _off = (clampf(far - head - body, -0.5, 0.5) if _to.is_empty() and not sits and not _leaning else 0.0)
	if _does == "leans": body = 0.0
	# What they cannot turn from they look down from. With no lamp there, somebody now and then looks up, at nothing.
	var nod := BOWS * near * smoothstep(1.75, 0.7, left + absf(head) + absf(body)) if far != 0.0 else BOWS * 0.7 if _does == "sit" and n % DOZES == 2 else -LIFTS * smoothstep(0.62, 0.92, sin(_age * 0.19 + n * 1.9)) if _does in ["sit", "stand"] else 0.0; if _does == "walk": nod = maxf(nod, BOWS * (0.35 + 0.85 * near))
	_nod = lerpf(_nod, nod, 1.0 - exp(-dt * 1.5))
	_away.x = lerpf(_away.x, body, 1.0 - exp(-dt * 1.7)); _away.y = lerpf(_away.y, head, 1.0 - exp(-dt * 2.6))


func _shown() -> void:
	var p := _pictures(); var left := smoothstep(0.0, 1.0, _left / INTO) if _left > 0.0 else 0.0; var low := 1.0 if _does == "sit" else 1.0 - smoothstep(0.25, 0.85, _u) if _does == "rise" else smoothstep(0.15, 0.75, _u) if _does == "down" else 0.0; var side := signf(_body.scale.x)
	var now := Vector4(p.x, p.y, p.z, left); var then := Vector4(_was.x, _was.y, _was.z, low); var paces := Vector4(global_position.x, global_position.z, _keys.walk / _stride if _does == "walk" and _speed > 0.04 else 0.0, _nod); var turned := Vector4(_away.x * side, _away.y * side, n + 1.0, 1.0 if _without else 0.0)
	for m: MeshInstance3D in [_cloth, _body, _under]: m.set_instance_shader_parameter("now", now); m.set_instance_shader_parameter("then", then); m.set_instance_shader_parameter("turned", turned); m.set_instance_shader_parameter("paces", paces)
	# A shadow is only drawn again when what throws it is seen to have moved.
	if _does in ["rise", "down"] or _left > 0.0: _body.position.y = 0.0001 * (_tick % 2); _cloth.position.y = _body.position.y
