class_name MillNurseBody
extends Node3D
## The Sitter as it is seen: cold at the last bed, waking by degrees, getting up, holding somebody's wrist, walking after them, and at the
## welded door. What it does is MillSitter's and MillNurse's business. There is one of it, wherever it is.

## How it goes from one way of holding itself to another, and how long it takes to get up off the stool.
const EASES := 2.6
const RISES := 3.2
## Metres to a whole stride, how far legs and arms swing in it, in degrees, and how far a knee bends as it comes through.
const STRIDE := 1.15
const SWINGS := 21.0
const BENDS := 38.0
const ARMS := 9.0
## What a hand that knocks has more than one that lies on a door: it is shut, and so far back that its knuckles are at the door and not in it.
const FIST := {"Fingers": [0, 0, -86], "Thumb": [-17.8, 46.7, 28.3], "UpperArm": [-10, 0, 0], "Forearm": [0, 0, 6]}
## What it does when there is a wrist in its hand: that turns in under the arm that lies there, across it, about the middle of its own palm, which stays
## where it was; and its fingers and its thumb close round until they are on it. HOOKS: how many degrees more their own joints bend than the first of them.
const ROUND := {"UpperArm": [2.0, -0.8, 1.5], "Forearm": [1.6, 2.2, 0.3], "Hand": [-20.6, -16.3, 19.9], "Fingers": [-26.0, -20.4, 7.9], "Thumb": [53.6, 32.1, -60.5]}
const HOOKS := 74.0
## Before it gets up it takes the blanket together in its left hand, and its right comes in under it: how much of RISES that is, and when it is shut.
const TAKES := 0.24
const SHUT := 0.14
## From then on it draws the wool in, out of how it lay on it as it sat, for so much of RISES.
const DRAWS := 0.27
const CLUTCH := ["UpperArm", "Forearm", "Hand", "Fingers", "Thumb", "UpperArmL", "ForearmL", "HandL", "FingersL", "ThumbL"]
## How far its fist is drawn back for a knock, more from the wrist than from the elbow, which is in the blanket; and how many seconds before it lands that begins, is done, and turns into the blow.
const RAPS := {"Forearm": [0, 0, 8], "Hand": [0, 0, 32]}
const DRAWN := Vector3(0.45, 0.16, 0.08)
## How far its head turns to either side and up or down, in radians, and how fast it follows.
const NECK := Vector2(1.15, 0.7)
const LOOKS := 2.2
## The bed it sat at, from its foot of the mast: where the pillow is, and where a wrist would lie.
const PILLOW := Vector3(42.9, 0.7, -18.2)
## Something goes about in the pipes over the commons, until it hears that knock.
const PIPES := Vector3(6.0, 7.6, 139.0)

var game: MillGame
var model: SitterModel
var _seat := Transform3D.IDENTITY
## 0 sitting to 1 standing.
var _up := 0.0
var _at := Vector3.ZERO
var _yaw := 0.0
var _stride := 0.0
var _walks := 0.0
var _how := ""
var _share := 0.0
var _fist := 0.0
var _head := Vector2.ZERO
## How long until it knocks again.
var _next := 0.0
var _jerk := 0.0
var _grips := 0.0
var _built := false
var _tick := 0.0
var _pads := 0.0
var _foot := 0


func setup(g: MillGame) -> void: game = g; visible = false


func _build() -> void:
	model = SitterModel.new("sit"); add_child(model); MillSolid.seen(model, 0.26, 1.6); _seat = WardSet.beside(WardSet.BEDS, WardSet.SITS).translated(MillParasol.AT)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var n := game.sim.parasol.nurse; _up = 1.0 if n.what >= MillNurse.WAITS else 0.0; _at = n.at; _yaw = n.yaw; _built = true


## Where its hand is that holds, and where it looks from.
func hand() -> Vector3: return (model.joints.Hand as Node3D).global_position if model != null else Vector3.ZERO


## The middle of that hand's palm.
func palm() -> Vector3: return (hand() + (model.joints.Fingers as Node3D).global_position) * 0.5 if model != null else Vector3.INF
func cracks() -> void: _jerk = 1.0
func raps() -> void: _next = MillNurse.KNOCK


func show_as(dt: float) -> void:
	var s := game.sim; var n := s.parasol.nurse; visible = n.home or n.what != MillNurse.CROSSES and game.parasol.visible; if not visible: return
	if not _built: game.ahead.now(self)
	_above(n, dt)
	_jerk = move_toward(_jerk, 0.0, dt * 3.0)
	if n.what >= MillNurse.WAITS: _up = move_toward(_up, 1.0, dt / RISES)
	elif n.what < MillNurse.WAITS: _up = 0.0
	wears(_up)
	if _up <= 0.0: _sits(s, dt); return
	# From the stool to where it stands, and then wherever it goes.
	var far := _at.distance_to(n.at); if far > 4.0: _at = n.at; _yaw = n.yaw
	var was := _at; _at = _at.lerp(n.at, 1.0 - exp(-dt * 10.0)); _yaw = lerp_angle(_yaw, n.yaw, 1.0 - exp(-dt * 6.0)); var went := Vector2(_at.x - was.x, _at.z - was.z).length(); var pace := went / maxf(dt, 0.001)
	_walks = lerpf(_walks, clampf(pace / 0.7, 0.0, 1.0), 1.0 - exp(-dt * 7.0)); _stride = fposmod(_stride + went / STRIDE, 1.0)
	var u := gets_up(_up); model.global_transform = Transform3D(_seat.basis.orthonormalized().slerp(Basis(Vector3.UP, _yaw), u), _seat.origin.lerp(_at, u) if not n.home else _at)
	_holds(n, dt); _legs(n); _look(s, n, dt)


## Which of its blankets it has on, so far up, and how much of that lies as it did on the stool.
func wears(up: float) -> void:
	model.blanket.visible = up < SHUT; model.cape.visible = not model.blanket.visible; model.sits = 1.0 - smoothstep(SHUT, SHUT + DRAWS, up)


## So far up off the stool, 0 to 1: how it holds itself, and what of the way to where it stands is behind it.
func gets_up(up: float) -> float:
	var u := smoothstep(TAKES * 0.6, 1.0, up); model.pose("stand_wrapped", "sit", u); if u < 1.0: model.pose("stand_wrapped", "sit", smoothstep(0.0, TAKES, up), CLUTCH)
	return u


## Still cold, or not yet up: what stirs in it, in the order in which it comes back.
func _sits(s: MillSim, dt: float) -> void:
	model.global_transform = _seat; model.pose("sit"); var w := s.parasol.sitter; var n := s.parasol.nurse; var stirs := w.stirs(); _tick -= dt
	if stirs > 0 and _tick <= 0.0 and n.what == MillNurse.COLD: _tick = [9.0, 6.0, 3.2, 1.6, 1.0][stirs] * randf_range(0.8, 1.2); game.air.at("click", _seat.origin + Vector3(0, 0.8, 0), 0.30 + 0.08 * stirs, randf_range(0.8, 1.0), 9.0)
	# Its head comes up as it warms through, and then its hand comes open, and there was nothing in it.
	var up := smoothstep(MillSitter.GIVES, MillSitter.LIMBS, w.warm[MillSitter.HEAD]); var opens := smoothstep(MillSitter.GIVES, MillSitter.LIMBS, w.warm[MillSitter.ARMS])
	if w.awake: up = 1.0; opens = 1.0
	_more({"Neck": [14.0 * up, 0, 0], "Head": [10.0 * up, 0, 0], "Fingers": [0, 0, 24.0 * opens], "FingersL": [0, 0, -30.0 * opens]}, 1.0)
	if _jerk > 0.0: var k := _jerk * _jerk; _more({"Torso": [3.0 * k, 0, 0], "Head": [-5.0 * k, 4.0 * k, 0]}, 1.0)
	if n.what == MillNurse.BED: _face(MillParasol.AT + PILLOW, dt)
	elif n.what == MillNurse.BLANKET: _face(model.to_global(Vector3(-0.18, 0.62, -0.30)), dt)
	else: _head = _head.lerp(Vector2.ZERO, minf(1.0, dt * 2.0)); _set_head()


## Degrees more at some joints, on top of how it holds itself.
func _more(turns: Dictionary, share: float) -> void:
	for j: String in turns: var t: Array = turns[j]; var on: Node3D = model.joints[j]; on.basis = on.basis * Basis.from_euler(Vector3(t[0], t[1], t[2]) * PI / 180.0 * share)


## With somebody's wrist in its hand, or that hand on a door, or shut to knock on it: from standing up straight into the one, and back before the other.
func _holds(n: MillNurse, dt: float) -> void:
	var to := "holds" if n.what in [MillNurse.HOLDS, MillNurse.CROSSES] else "palm" if n.what in [MillNurse.KNOCKS, MillNurse.LISTENS, MillNurse.STAYS] else ""
	if _how != to and _share <= 0.0: _how = to
	_share = move_toward(_share, 1.0 if _how == to and to != "" else 0.0, dt * EASES * 0.5); _fist = move_toward(_fist, 1.0 if n.what == MillNurse.KNOCKS else 0.0, dt * 3.0)
	if _how != "" and _up >= 1.0: model.pose(_how, "stand_wrapped", smoothstep(0.0, 1.0, _share))
	if _fist > 0.0: _more(FIST, _fist)
	_grips = move_toward(_grips, 1.0 if n.what == MillNurse.HOLDS and _share >= 1.0 else 0.0, dt * 1.6); var shut := smoothstep(0.0, 1.0, _grips); model.hooks = HOOKS * shut; if _grips > 0.0: _more(ROUND, shut)
	# Back, and it lands when it is heard.
	_next = maxf(0.0, _next - dt) if n.what == MillNurse.KNOCKS else MillNurse.KNOCK
	if n.what == MillNurse.KNOCKS: _more(RAPS, (1.0 - smoothstep(DRAWN.y, DRAWN.x, _next)) * smoothstep(0.0, DRAWN.z, _next))


## A leg goes forward with its knee bent and comes back straight, and the whole of it sinks a little between.
func _legs(n: MillNurse) -> void:
	if _walks < 0.01: return
	var low := 0.0
	for k in 2:
		var l := "" if k == 0 else "L"; var p := fposmod(_stride + 0.5 * k, 1.0) * TAU; var swing := sin(p) * SWINGS * _walks; var knee := maxf(0.0, cos(p)) * BENDS * _walks + 4.0 * _walks
		_more({"Thigh" + l: [swing + knee * 0.35, 0, 0], "Shin" + l: [-knee, 0, 0], "Foot" + l: [knee * 0.65 - swing, 0, 0]}, 1.0); low = maxf(low, absf(sin(p)))
		# Its left hand has the blanket shut, and stays where it is.
		if k == 0 and _share < 0.1: _more({"UpperArm" + l: [-swing * ARMS / SWINGS, 0, 0], "Forearm" + l: [8.0 * _walks, 0, 0]}, 1.0)
	(model.joints.Hips as Node3D).position.y -= 0.77 * (1.0 - cos(deg_to_rad(SWINGS * low * _walks)))
	var foot := int(_stride * 2.0); if foot != _foot: _foot = foot; game.air.at("tread%d" % randi_range(1, 4), _at, 0.32, 1.25 if n.home else 1.0, 12.0)


func _look(s: MillSim, n: MillNurse, dt: float) -> void:
	match n.what:
		MillNurse.HOLDS, MillNurse.WAITS:
			var k := n.who if n.what == MillNurse.HOLDS else n._nearest(s)
			# At the wrist, while it counts; else at whoever's it is.
			if k >= 0 and k < s.about.size(): _face(hand() if n.counts > 1.5 else s.about[k] + Vector3(0, 1.2, 0), dt); return
		MillNurse.KNOCKS, MillNurse.LISTENS, MillNurse.STAYS: _head = _head.lerp(Vector2(0.0, 0.0 if n.what != MillNurse.LISTENS else 0.25), minf(1.0, dt * 1.5)); _set_head(); return
	_head = _head.lerp(Vector2.ZERO, minf(1.0, dt * 2.0)); _set_head()


## Turn its head towards something, no further than it goes.
func _face(p: Vector3, dt: float) -> void:
	var neck: Node3D = model.joints.Neck; var d := neck.global_basis.orthonormalized().inverse() * (p - neck.global_position); var to := Vector2(clampf(atan2(-d.x, -d.z), -NECK.x, NECK.x), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -NECK.y, NECK.y))
	_head = _head.lerp(to, 1.0 - exp(-dt * LOOKS)); _set_head()
func _set_head() -> void:
	for j: String in ["Neck", "Head"]: var on: Node3D = model.joints[j]; on.basis = on.basis * Basis(Vector3.UP, _head.x * 0.5) * Basis(Vector3.RIGHT, _head.y * 0.5)


## What goes about in the pipes, on the rounds it was taught, until it hears somebody else knock.
func _above(n: MillNurse, dt: float) -> void:
	if n.what != MillNurse.WALKS or n.gone < 12.0 or game.sim.flags.has("nurse"): return
	_pads -= dt; if _pads <= 0.0: _pads = randf_range(0.28, 0.5) if randf() < 0.8 else 2.2; game.air.at("tread%d" % randi_range(1, 4), PIPES + Vector3(randf_range(-1, 1), 0, n.gone * 0.35), 0.35, 1.8, 26.0)
