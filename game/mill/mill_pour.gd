class_name MillPour
extends Node3D
## The furnace hall at Long Tom as it is seen, heard and bumped into: the pot and its jaws, the hook and its rope, the letting door and what
## they aimed by. A part of MillYards, drawn round the still point. What is so of the pot is MillPot's business.

const PATH := "res://assets/models/pour/pour.glb"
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
const CHALK: Array = [["HARROW", Vector3(-8.2, 0.98, 9.05)], ["PLAIN JANE", Vector3(-8.2, 0.58, 9.05)], ["HARROW", Vector3(-11.6, 0.79, 9.05)], ["ODD FELLOW", Vector3(-11.6, 0.38, 9.05)]]
const LAMPS: Array = [[-9.0, -6.0], [-9.0, 6.0], [8.6, -6.0], [8.6, 6.0], [2.35, -7.4], [2.35, 7.4]]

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
var _slap: Array[OmniLight3D] = []


func setup(g: MillGame) -> void:
	game = g; var hall := g.view.hall; if not hall.pieces.has("TomPour"): hall._load(PATH)
	var was := hall.filth; hall.filth = 0.55; var had := hall.group; hall.group = MillYards.LAMPS
	MillSolid.like(_put("TomPour", Vector3(0, FLOOR, 0))); MillSolid.like(_put("TomNeck", Vector3(MillPot.OUT, FOOT, 0))); MillSolid.like(_put("TomSight", Vector3(13.2, FLOOR, 0))); MillSolid.like(_put("TomStand", Vector3(LEVER.x, FLOOR, LEVER.z)))
	for x: float in [-8.2, -11.6]: MillSolid.like(_put("TomBars", Vector3(x, FLOOR, 9.6)))
	_pot = AnimatableBody3D.new(); _pot.sync_to_physics = false; _pot.collision_mask = 0; _pot.set_meta("pot", true); add_child(_pot); for part: String in ["TomPot", "TomArch"]: _put(part, Vector3.ZERO, 0.0, true).reparent(_pot, false)
	for e: Array in [[1.24, 1.92, -0.06], [0.14, 0.7, 1.35]]: var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = e[0]; s.height = e[1]; c.shape = s; c.position.y = e[2]; _pot.add_child(c)
	for k in MillPot.JAWS:
		var turn := Node3D.new(); turn.position = _jaw_at(k); turn.rotation.y = TAU * k / 3.0; add_child(turn); var j := Node3D.new(); turn.add_child(j); var m := _put("TomJaw", Vector3.ZERO, 0.0, true); m.reparent(j, false); var b := MillSolid.like(m); b.set_meta("jaw", k); _jaws.append(j)
	for k in MillPot.BENT.size():
		var y: float = MillPot.BENT[k] + DIPS; _put("TomStub", Vector3(4.0, y, 0)); var m := _put("TomBent", Vector3(4.0, y, 0)); var b := MillSolid.like(m); b.set_meta("bent", k); _bent.append(b)
	_hook = _put("TomHook", Vector3(MillPot.OUT, 0, 0), 0.0, true); for k in ceili((TOP_Y - FLOOR) / LENGTH) + 3: _ropes.append(_put("TomRope", Vector3(MillPot.OUT, 0, 0), 0.0, true))
	# The wheel at the top is drawn with the bay it hangs in (tools/blender/shaft.py).
	# The other fall of it: from the winch's last wheel up the shaft to the far side of the one at the top.
	var way := OVER_WHEEL - UP_FROM; var turned := Basis(Quaternion(Vector3.UP, way.normalized())); var many := ceili(way.length() / LENGTH)
	for k in many: _put("TomRope", Vector3.ZERO).transform = Transform3D(turned * Basis.from_scale(Vector3(1, way.length() / (many * LENGTH), 1)), UP_FROM + way * (float(k) / many))
	for s: float in [1.0, -1.0]:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_mask = 0; b.position = LEAF; b.rotation.y = 0.0 if s > 0.0 else PI; add_child(b); _put("TomDoor", Vector3.ZERO, 0.0, true).reparent(b, false); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(2.65, 0.30, 5.2); c.shape = x; c.position = Vector3(1.32, -0.14, 0); b.add_child(c); _leaves.append(b)
	var stand: Vector3 = MillLock.WHEELS[WHEEL][0]; var yaw: float = MillLock.WHEELS[WHEEL][1]; MillSolid.like(_put("Windlass", stand - MillTurn.STILL, yaw)); _hub = Node3D.new(); _hub.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), MillLock.grip(WHEEL) - MillTurn.STILL).translated_local(Vector3(0, 0, -0.03)); add_child(_hub); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(_hub, false)
	_lever = _put("TomLever", LEVER, 0.0, true); hall.filth = was; hall.group = had
	for e: Array in CHALK: var l := hall._painted(e[0], (e[1] as Vector3) + Vector3(0, FLOOR, 0), 180.0, 0.10); l.modulate = Color(0.86, 0.86, 0.82, 0.55); l.reparent(self, false)
	for e: Array in LAMPS: _light(Vector3(e[0], FLOOR + 10.6, e[1]), Color(0.93, 0.96, 1.0), 9.0, 16.0, true)
	# What the sun throws about once it is in at the long window.
	for x: float in [11.0, 2.0]: _slap.append(_light(Vector3(x, FLOOR + 3.2, 0), Color(0.86, 0.90, 1.0), 0.0, 13.0, false))
	_hum = AudioStreamPlayer3D.new(); _hum.bus = "Hall"; _hum.stream = g.air._loop("engine"); _hum.unit_size = 5.0; _hum.max_distance = 60.0; _hum.volume_db = -80.0; _hum.position = Vector3(1.2, FLOOR + 1.2, -9.9); add_child(_hum); _hum.play(); show_as(0.0)


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


func _light(at: Vector3, col: Color, energy: float, reach: float, lamp: bool) -> OmniLight3D:
	var l := OmniLight3D.new(); l.position = at; l.light_color = col; l.light_energy = energy; l.omni_range = reach; l.omni_attenuation = 1.2; l.light_specular = 0.2
	if lamp: game.view.hall.hang(l); l.reparent(self, false)
	else: add_child(l)
	return l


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
	for k in _bent.size(): var on := p.bent[k] < 1.0; (_bent[k].get_parent() as Node3D).visible = on; _bent[k].collision_layer = 1 if on else 0
	if p.hook != _was_hook or _swings > 0.001: _string(p)
	if p.door != _was_door:
		_was_door = p.door; for k in 2: _leaves[k].position = LEAF + Vector3((1.0 if k == 0 else -1.0) * LEAF_GOES * smoothstep(0.0, 1.0, p.door), 0, 0)
		_hub.basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[WHEEL][1])) * Basis(Vector3.BACK, -round_of() * TAU); var n := floori(round_of() * 6.0); if n != _clicked: _clicked = n; game.air.at("click", MillLock.grip(WHEEL), 0.35, 0.5, 6.0)
	_threw = move_toward(_threw, 0.0, dt * 0.8); _lever.rotation.z = -1.1 * smoothstep(0.0, 0.7, _threw)
	var level := smoothstep(0.35, 1.0, maxf(0.0, game.sun.basis.z.x)); for k in 2: _slap[k].light_energy = level * (5.0 if k == 0 else 2.4)
	var goes := p.run < 0 or (p.run > 0 and s.pace("winch") > 0.0); _hum.volume_db = lerpf(_hum.volume_db, linear_to_db(0.55 if goes else 0.0001), minf(1.0, dt * 4.0)); _hum.pitch_scale = 0.55 if p.run > 0 else 0.42


## Lay the rope from the hook up to its wheel: whole lengths, and at the top what is left of one.
func _string(p: MillPot) -> void:
	var foot := hook_at(p) - MillTurn.STILL; if game.floats.on >= 0.0 and MillTurn.within(game.body.position) and is_finite(_was_hook): game.floats.on -= p.hook - _was_hook
	_was_hook = p.hook; var lean := Vector3(_swings if p.hooked else 0.0, 0, 0); _hook.position = foot + lean; var from := foot + Vector3(0, 0.70, 0) + lean; var to := Vector3(MillPot.OUT, TOP_Y, 0); var long := from.distance_to(to); var up := (to - from).normalized(); var turn := Basis(Quaternion(Vector3.UP, up))
	for k in _ropes.size():
		var left := long - k * LENGTH; _ropes[k].visible = left > 0.02
		if left > 0.02: _ropes[k].transform = Transform3D(turn * Basis.from_scale(Vector3(1, minf(1.0, left / LENGTH), 1)), from + up * (k * LENGTH))
	MillYards.HOIST.a = line(p).a; MillYards.HOIST.b = line(p).b; MillYards.HOIST.long = MillYards.HOIST.a.distance_to(MillYards.HOIST.b)
