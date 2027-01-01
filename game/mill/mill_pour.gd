class_name MillPour
extends Node3D
## The furnace hall at Long Tom as it is seen, heard and bumped into: the pot and its jaws, the hook and its rope, the letting door and what
## they aimed by. A part of MillYards, drawn round the still point. What is so of the pot is MillPot's business.

const PATH := "res://assets/models/pour/pour.glb"
## What is felt of it is tools/blender/pour.py's, and what is seen lies over that, with skins of its own (tools/blender/melt.py, which also says where each
## piece stands): the light in its air is worked out as the shaft's is.
const SEEN := "melt"
const STANDS := "res://assets/models/melt/stands.json"
const SKINS := "res://assets/models/melt_skins/"
## Its walls and what is hung on them, its floor, the walk along one side and the flue over the pot: tools/blender/casting.py.
const ROOM := "casting"
const ROOM_STANDS := "res://assets/models/casting/stands.json"
## What is hung or let in round the edge of it, and throws no shadow anyone would miss: the sun is kept out by what lies outside, but for the wall with the window.
const FLAT: Array[String] = ["PourRoof", "PourRound", "PourNeck", "PourBeam", "PourBanks", "PourPipes", "PourLamp", "PourOdds", "CastPort", "CastStar", "CastBack", "CastDeck", "CastTray"]
const FLOOR := -122.0
const FOOT := -102.4
## Of MillLock.WHEELS: the one that opens the letting door, and how many turns that takes.
const WHEEL := 12
const TURNS := 7.0
## The jaws stand round the pot on this ring, a third of a turn apart, and lie back so far once they are cut.
const RING := 1.62
const JAW_Y := 0.08
const LAID := 68.0
## From the middle of the pot to the eye it hangs by. The hook's own middle is what goes in there.
const EYE := 1.70
## The wheel at the top that the rope runs over, and how long a piece of rope is.
const TOP_Y := 5.0
const LENGTH := 6.0
## Where the winch's own end of the rope leaves the last of its wheels under the roof, and where it comes to the one at the top.
const UP_FROM := Vector3(2.75, FLOOR + 11.66, -1.40)
const OVER_WHEEL := Vector3(3.19, TOP_Y, 0)
## Where the lever is that opens the hook, and the second switch of the winch, up at the still point.
const LEVER := Vector3(12.6, FLOOR + 1.02, 1.15)
const CALL := Vector3(3.78, 2.2, 1.9)
## How far the torn end of a bent bar hangs below where the bar leaves the wall.
const DIPS := 0.62
const LEAF := Vector3(MillPot.OUT, FLOOR - 4.45, 0)
const LEAF_GOES := 2.62
const CHALK: Array = [["HARROW", Vector3(-8.31, 0.912, 9.106), 0.104, 1.1, 0.58], ["PLAIN JANE", Vector3(-8.16, 0.498, 9.106), 0.094, -0.7, 0.50], ["HARROW", Vector3(-11.42, 0.694, 9.106), 0.088, -1.6, 0.46], ["ODD FELLOW", Vector3(-11.68, 0.292, 9.106), 0.101, 0.5, 0.60]]
## Under the roof beams, where tools/blender/melt.py hangs what they burn in, and how high the glass of that is. How brightly each still burns, and
## whether its shadows are worth drawing. One went out before the crew did.
const LAMPS: Array = [[-8.267, -6.0, 0.62, false], [-8.267, 6.0, 1.0, true], [8.333, -6.0, 0.80, true], [8.333, 6.0, 0.0, false], [2.8, -7.4, 1.0, true], [2.8, 7.4, 0.72, true]]
const LAMP := Color(1.0, 0.93, 0.80)
## What keeps the sun out round the window: the wall there is drawn from within only, and light that slants in under the sill lay along its frames. As far out as the hull lets them be: a shadow begins a hand behind what throws it. Middle and size.
const BLINDS: Array = [[Vector3(19.88, 0.36, 0), Vector3(0.18, 0.86, 9.0)], [Vector3(19.88, 3.95, 0), Vector3(0.18, 3.1, 9.0)], [Vector3(19.88, 1.54, -4.03), Vector3(0.18, 1.7, 0.86)], [Vector3(19.88, 1.54, 4.03), Vector3(0.18, 1.7, 0.86)]]
## The big one on the walk's rail, that was turned on the pot (FLOOD in tools/blender/casting.py), and the flat ones under the walk that still burn.
const FLOOD: Array = [Vector3(5.2, 6.42, 9.62), Vector3(2.65, 0.4, -0.4)]
const FLOOD_TONE := Color(1.0, 0.82, 0.58)
const UNDER: Array = [Vector3(4.2, 4.88, 9.95), Vector3(6.9, 4.88, 9.95)]
const GLASS := 10.80
## How bright that glass is itself, and what draws it. Seen from under it at ten metres it is a good deal brighter than its shade and not a hole in the picture:
## what burns in it is spread over the whole of a dish, and there is a wire guard before it to be seen.
const GLOWS := 3.2
const TUBE := preload("res://kit/tube.gdshader")
## What is left with every lamp out: what comes off the planet's rings by the window and the shaft, and a droid's eye opening to it.
const REST := 0.18
## What stands there of the room's own that a droid has to go round: its middle and its size. The rank of troughs, the slips that lean, the walk, the rails where bars cooled, the slip that was being beaten.
const STOOD: Array = [[Vector3(5.95, 1.5, 10.42), Vector3(3.2, 3.0, 0.62)], [Vector3(9.83, 1.4, -10.50), Vector3(1.1, 2.8, 0.50)], [Vector3(8.5, 4.95, 10.13), Vector3(21.6, 0.10, 1.20)], [Vector3(-9.1, 0.14, 3.75), Vector3(3.2, 0.28, 2.0)], [Vector3(12.3, 0.08, -7.05), Vector3(2.8, 0.16, 1.3)]]
## The drum of the winch as tools/blender/melt.py draws it: the middle of its first groove, from one to the next, how far out the rope lies in them, how
## many times round is still on it, and how far round from the front the clamps hold its end.
const DRUM := Vector3(0.13, 1.16, -9.90)
const GROOVE := 0.1127
const ROUND := 0.66
const WRAPS := 13
const CLAMP := 245.0
## The works' rope from its drum to the first wheel under the roof, and on to the second, whose far side is UP_FROM.
const FALLS: Array = [[Vector3(1.6, 1.16, -9.24), Vector3(1.6, 11.6, -9.215)], [Vector3(1.6496, 11.94, -8.8786), Vector3(2.7004, 11.94, -1.7364)]]

var game: MillGame
var _pot: AnimatableBody3D
var _jaws: Array[Node3D] = []
var _bent: Array[StaticBody3D] = []
var _hook: MeshInstance3D
var _ropes: Array[MeshInstance3D] = []
var _leaves: Array[AnimatableBody3D] = []
var _hub: Node3D
var _lever: MeshInstance3D
var _threw := 0.0
var _was_hook := INF
var _was_door := -1.0
var _clicked := 0
var _hum: AudioStreamPlayer3D
var _swings := 0.0
## The bars that bent into the shaft, as they are seen.
var _torn: Array[MeshInstance3D] = []
var _air: Air
var _panes: Array[ShaderMaterial] = []


func setup(g: MillGame) -> void:
	game = g; var hall := g.view.hall; if not hall.pieces.has("TomPour"): hall._load(PATH)
	var was := hall.filth; hall.filth = 0.55; var had := hall.group; hall.group = MillYards.LAMPS; worn(hall); await game.ahead.breath()
	for e: Array in [["TomPour", Vector3(0, FLOOR, 0)], ["TomNeck", Vector3(MillPot.OUT, FOOT, 0)], ["TomSight", Vector3(13.2, FLOOR, 0)], ["TomStand", Vector3(LEVER.x, FLOOR, LEVER.z)], ["TomBars", Vector3(-8.2, FLOOR, 9.6)], ["TomBars", Vector3(-11.6, FLOOR, 9.6)]]: var m := _put(e[0], e[1]); m.visible = false; await MillSolid.slowly(m, game.ahead)
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STANDS)); if not hall.pieces.has("CastDeck"): hall.dress(Fitted.new(ROOM, ROOM)); await game.ahead.breath()
	all.merge(JSON.parse_string(FileAccess.get_file_as_string(ROOM_STANDS))); for n: String in all: for p: Array in all[n]:
		await game.ahead.breath(); var m := _put(n, Vector3(p[0], FLOOR + p[1], p[2]), p[3]); if FLAT.any(func(f: String) -> bool: return n.begins_with(f)): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false): if m.mesh in [hall.pieces.PourLamp, hall.pieces.CastWalk, hall.pieces.CastFlood]: for k in m.mesh.get_surface_count():
		var bulb := m.get_active_material(k) as StandardMaterial3D; if bulb == null or not bulb.emission_enabled: continue
		var glass := ShaderMaterial.new(); glass.shader = TUBE; glass.set_shader_parameter("glow", 0.0); m.set_surface_override_material(k, glass)
		if not LAMPS.any(func(e: Array) -> bool: return e[2] == 0.0 and Vector2(e[0], e[1]).distance_to(Vector2(m.position.x, m.position.z)) < 0.1): _panes.append(glass)
	_pot = AnimatableBody3D.new(); _pot.sync_to_physics = false; _pot.collision_mask = 0; _pot.set_meta("pot", true); add_child(_pot); for part: String in ["PourPot", "PourArch"]: _put(part, Vector3.ZERO, 0.0, true).reparent(_pot, false)
	for e: Array in [[1.24, 1.92, -0.06], [0.14, 0.7, 1.35]]: var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = e[0]; s.height = e[1]; c.shape = s; c.position.y = e[2]; _pot.add_child(c)
	for k in MillPot.JAWS:
		await game.ahead.breath(); var turn := Node3D.new(); turn.position = _jaw_at(k); turn.rotation.y = TAU * k / 3.0; add_child(turn); var j := Node3D.new(); turn.add_child(j); var m := _put("TomJaw", Vector3.ZERO, 0.0, true); m.reparent(j, false); var b := _felt(m); b.set_meta("jaw", k); _put("PourJaw", Vector3.ZERO, 0.0, true).reparent(j, false); _jaws.append(j)
	for k in MillPot.BENT.size():
		var at := Vector3(4.0, MillPot.BENT[k] + DIPS, 0); var b := _felt(_put("TomBent", at)); b.set_meta("bent", k); _bent.append(b); _torn.append(_put("PourBent", at))
	_hook = _put("PourHook", Vector3(MillPot.OUT, 0, 0), 0.0, true); for k in ceili((TOP_Y - FLOOR) / LENGTH) + 3: _ropes.append(_put("TomRope", Vector3(MillPot.OUT, 0, 0), 0.0, true)); MillYards.laid(_ropes[k], true)
	# The wheel at the top is drawn with the bay it hangs in (tools/blender/shaft.py).
	# The other fall of it: from the winch's last wheel up the shaft to the far side of the one at the top.
	_taut(UP_FROM, OVER_WHEEL); for e: Array in FALLS: _taut(e[0] + Vector3(0, FLOOR, 0), e[1] + Vector3(0, FLOOR, 0))
	await game.ahead.breath(); _wound(); await game.ahead.breath()
	for s: float in [1.0, -1.0]:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_mask = 0; b.position = LEAF; b.rotation.y = 0.0 if s > 0.0 else PI; add_child(b); _put("PourDoor", Vector3.ZERO, 0.0, true).reparent(b, false); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(2.65, 0.30, 5.2); c.shape = x; c.position = Vector3(1.32, -0.14, 0); b.add_child(c); _leaves.append(b)
	var stand: Vector3 = MillLock.WHEELS[WHEEL][0]; var yaw: float = MillLock.WHEELS[WHEEL][1]; MillSolid.like(_put("Windlass", stand - MillTurn.STILL, yaw)); _hub = Node3D.new(); _hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(WHEEL) - MillTurn.STILL).translated_local(Vector3(0, 0, -0.03)); add_child(_hub); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(_hub, false)
	for e: Array in LAMPS: if e[2] > 0.0: _light(Vector3(e[0], FLOOR + GLASS, e[1]), Vector3.DOWN, LAMP, 21.0 * e[2], 19.0, 76.0, e[3])
	var up := Vector3(0, FLOOR, 0); _light(up + FLOOD[0], (FLOOD[1] - FLOOD[0]).normalized(), FLOOD_TONE, 30.0, 24.0, 27.0, true); for q: Vector3 in UNDER: _light(up + q, Vector3(0, -1, 0.12).normalized(), LAMP, 4.5, 6.5, 66.0, false)
	for e: Array in STOOD: MillSolid.box(self, e[1], up + e[0])
	for e: Array in BLINDS: var m := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = e[1]; m.mesh = x; m.position = up + e[0]; m.layers = _ropes[0].layers; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; add_child(m)
	_lever = _put("PourLever", LEVER, 0.0, true); hall.filth = was; hall.group = had
	for e: Array in CHALK: var l := hall._painted(e[0], (e[1] as Vector3) + Vector3(0, FLOOR, 0), 180.0, e[2]); l.modulate = Color(0.86, 0.86, 0.82, e[4]); l.reparent(self, false); l.rotation_degrees.z = e[3]
	if Air.kept(SKINS): _air = Air.new(SKINS, MillTurn.STILL + Vector3(0, FLOOR, 0)); _air.rest = MillYards.RINGS * REST
	_hum = AudioStreamPlayer3D.new(); _hum.bus = "Hall"; _hum.stream = g.air._loop("engine"); _hum.unit_size = 5.0; _hum.max_distance = 60.0; _hum.volume_db = -80.0; _hum.position = Vector3(1.2, FLOOR + 1.2, -9.9); add_child(_hum); _hum.play(); show_as(0.0)


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


## What is seen of it is not what is felt of it, and the pot is seen aboard the ship as well.
static func worn(hall: Hall) -> void: if not hall.pieces.has("PourPot"): hall.dress(Fitted.new(SEEN, SEEN))
func _felt(m: MeshInstance3D) -> StaticBody3D: m.visible = false; return MillSolid.like(m)


## The rope, drawn tight from one point to another.
func _taut(a: Vector3, b: Vector3) -> void:
	var way := b - a; var turned := Basis(Quaternion(Vector3.UP, way.normalized())); var many := ceili(way.length() / LENGTH); var cut := way.length() / (many * LENGTH)
	for k in many: var r := _put("TomRope", Vector3.ZERO); MillYards.laid(r, true); r.transform = Transform3D(turned * Basis.from_scale(Vector3(1, cut, 1)), a + way * (float(k) / many)); r.set_instance_shader_parameter("cut", cut)


## What is left of the rope on its drum: from where the fall leaves it at the front, down, under and round, one groove at a time and over to the next
## behind, to the clamps.
func _wound() -> void:
	const STEP := 7.0; const SIDES := 10; var many := int(((WRAPS - 1) * 360.0 + CLAMP) / STEP); var path: Array[Vector3] = []
	for k in many + 1:
		var a := k * STEP; var on := WRAPS - floorf(a / 360.0) - smoothstep(100.0, 150.0, fmod(a, 360.0)); path.append(DRUM + Vector3(on * GROOVE, FLOOR - ROUND * sin(deg_to_rad(a)), ROUND * cos(deg_to_rad(a))))
	var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedFloat32Array(); var uv := PackedVector2Array(); var turns := PackedInt32Array(); var far := 0.0
	for k in path.size():
		if k > 0: far += path[k].distance_to(path[k - 1])
		var way := (path[mini(k + 1, many)] - path[maxi(k - 1, 0)]).normalized(); var side := (Vector3.RIGHT - way * way.x).normalized(); var fore := side.cross(way)
		for j in SIDES + 1:
			var a := TAU * j / SIDES; var out := side * cos(a) + fore * sin(a); v.append(path[k] + out * MillYards.THIN); n.append(out); t.append_array([way.x, way.y, way.z, 1.0]); uv.append(Vector2(a, far))
			if k > 0 and j > 0: var e := k * (SIDES + 1) + j; var d := e - SIDES - 1; turns.append_array([d - 1, d, e, d - 1, e, e - 1])
	var all := []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = v; all[Mesh.ARRAY_NORMAL] = n; all[Mesh.ARRAY_TANGENT] = t; all[Mesh.ARRAY_TEX_UV] = uv; all[Mesh.ARRAY_INDEX] = turns
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)
	var m := MeshInstance3D.new(); m.mesh = mesh; m.layers = _ropes[0].layers; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m); MillYards.laid(m, true, true)


## Each is a dish: what it throws falls where it is turned, and the roof has only what comes back up.
func _light(at: Vector3, way: Vector3, col: Color, energy: float, reach: float, wide: float, shades: bool) -> void:
	var l := SpotLight3D.new(); l.transform = Transform3D(Basis.looking_at(way, Vector3.RIGHT), at); l.light_color = col; l.light_energy = energy; l.spot_range = reach; l.spot_attenuation = 1.0; l.spot_angle = wide; l.spot_angle_attenuation = 0.5; l.light_specular = 0.28
	l.shadow_enabled = shades; l.shadow_bias = 0.05; l.shadow_normal_bias = 2.5; l.shadow_blur = 1.6; game.view.hall.hang(l); l.reparent(self, false)


## How far each thing that lights it is on (MillYards._burning), or that it cannot be seen from there.
func lit(on: Dictionary) -> void:
	var c: Color = on[MillYards.LAMPS]; for m in _panes: m.set_shader_parameter("colour", Vector3(c.r, c.g, c.b)); m.set_shader_parameter("glow", GLOWS)
	if _air != null: _air.throw(on)
func unlit() -> void: if _air != null: _air.leave()


static func _jaw_at(k: int) -> Vector3: var a := TAU * k / 3.0; return Vector3(MillPot.OUT, FLOOR + JAW_Y, 0) + Vector3(sin(a), 0, cos(a)) * RING


# --- what hands can do ------------------------------------------------------------------------------

## Where the middle of the hook is, and its rope for whoever would climb that.
static func hook_at(p: MillPot) -> Vector3: return MillTurn.STILL + Vector3(MillPot.OUT, MillPot.MIDDLE + p.hook + EYE, 0)
static func line(p: MillPot) -> MillSpan: return MillSpan.new(MillTurn.STILL + Vector3(MillPot.OUT, TOP_Y - 0.6, 0), hook_at(p) + Vector3(0, 0.8, 0))
static func lever_at() -> Vector3: return MillTurn.STILL + LEVER + Vector3(0, 0.55, 0)
static func call_at() -> Vector3: return MillTurn.STILL + CALL
func round_of() -> float: return game.sim.pot.door * TURNS


## What of all this is looked at: [what, where, how wide], for the game to choose from.
func offers() -> Array:
	var p := game.sim.pot; var out: Array = [["throw", lever_at(), 0.24], ["winding", call_at(), 0.26]]; if p.where not in [MillPot.FLIES, MillPot.AWAY, MillPot.HOME] or not p.hooked: out.append(["hook", hook_at(p), 0.40])
	return out


# --- as it goes -------------------------------------------------------------------------------------

func threw() -> void: _threw = 1.0


func show_as(dt: float) -> void:
	var s := game.sim; var p := s.pot; var here := p.where
	_pot.visible = here not in [MillPot.AWAY, MillPot.HOME]; _pot.process_mode = Node.PROCESS_MODE_INHERIT if _pot.visible else Node.PROCESS_MODE_DISABLED
	if here == MillPot.FLIES: _pot.position = s.turn.inside(p.fly[0] + p.fly[1] * p.flown, p.fly[1])[0] - MillTurn.STILL; _pot.rotate(Vector3(0.3, 0.2, 0.93).normalized(), dt * 0.25)
	else:
		# It leans the way it is carried as it goes up, and comes back when it stops.
		var lean := 0.42 if p.run > 0 and here == MillPot.ROPE and p.high > 8.0 and s.pace("winch") > 0.0 else 0.0; _swings = lerpf(_swings, lean, 1.0 - exp(-dt * 0.8)); _pot.transform = Transform3D(Basis(Vector3.BACK, _swings * 0.12), p.at() - MillTurn.STILL + Vector3(_swings, 0, 0))
	for k in _jaws.size(): _jaws[k].rotation.x = move_toward(_jaws[k].rotation.x, 0.0 if p.held(k) else deg_to_rad(LAID), dt * 2.6)
	for k in _bent.size(): var on := p.bent[k] < 1.0; _torn[k].visible = on; _bent[k].collision_layer = 1 if on else 0
	if p.hook != _was_hook or _swings > 0.001: _string(p)
	if p.door != _was_door:
		_was_door = p.door; for k in 2: _leaves[k].position = LEAF + Vector3((1.0 if k == 0 else -1.0) * LEAF_GOES * smoothstep(0.0, 1.0, p.door), 0, 0)
		_hub.basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[WHEEL][1])) * Basis(Vector3.BACK, -round_of() * TAU); var n := floori(round_of() * 6.0); if n != _clicked: _clicked = n; game.air.at("click", MillLock.grip(WHEEL), 0.35, 0.5, 6.0)
	_threw = move_toward(_threw, 0.0, dt * 0.8); _lever.rotation.z = -1.1 * smoothstep(0.0, 0.7, _threw)
	var goes := p.run < 0 or (p.run > 0 and s.pace("winch") > 0.0); _hum.volume_db = lerpf(_hum.volume_db, linear_to_db(0.55 if goes else 0.0001), minf(1.0, dt * 4.0)); _hum.pitch_scale = 0.55 if p.run > 0 else 0.42


## Lay the rope from the hook up to its wheel: whole lengths, and at the top what is left of one.
func _string(p: MillPot) -> void:
	var foot := hook_at(p) - MillTurn.STILL; if game.floats.on >= 0.0 and MillTurn.within(game.body.position) and is_finite(_was_hook): game.floats.on -= p.hook - _was_hook
	_was_hook = p.hook; var lean := Vector3(_swings if p.hooked else 0.0, 0, 0); _hook.position = foot + lean; var from := foot + Vector3(0, 0.70, 0) + lean; var to := Vector3(MillPot.OUT, TOP_Y, 0); var long := from.distance_to(to); var up := (to - from).normalized(); var turn := Basis(Quaternion(Vector3.UP, up))
	for k in _ropes.size():
		var left := long - k * LENGTH; _ropes[k].visible = left > 0.02
		if left > 0.02: _ropes[k].transform = Transform3D(turn * Basis.from_scale(Vector3(1, minf(1.0, left / LENGTH), 1)), from + up * (k * LENGTH)); _ropes[k].set_instance_shader_parameter("cut", minf(1.0, left / LENGTH))
	MillYards.HOIST.a = line(p).a; MillYards.HOIST.b = line(p).b; MillYards.HOIST.long = MillYards.HOIST.a.distance_to(MillYards.HOIST.b)
