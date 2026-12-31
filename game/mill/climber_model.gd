class_name ClimberModel
extends Node3D
## S-6's body from tools/blender/climb.py (and climber.py, what was before it), with its joints. Say where each foot stands and its leg finds the way.

const PATH := "res://assets/models/climber/climber.glb"
## Drawn again with skins of its own, tools/blender/climb.py: what is in there takes the place of the older piece of its name.
const SET := "climb"
const LEGS := 6
const HEIGHT := 0.30
## Bones, as tools/blender/climber.py draws them: swing to thigh, thigh to knee, knee to ankle, ankle to deck.
const HIP := 0.075
const THIGH := 0.30
const SHIN := 0.36
const SOLE := 0.064
## The right-hand hips on the hull, front to back, and where their feet stand at rest.
const HIPS: Array[Vector3] = [Vector3(0.125, -0.036, -0.185), Vector3(0.145, -0.025, 0.0), Vector3(0.125, -0.025, 0.185)]
const STAND: Array[Vector3] = [Vector3(0.35, 0, -0.58), Vector3(0.50, 0, -0.02), Vector3(0.36, 0, 0.47)]
## How far a hip swings either way, and how nearly straight a leg may go.
const SWING := 1.25
## How far each pair's knees stand out to the side of the straight line to the foot. The front pair's are wide, so that S-6 sees past them.
const SPLAY: Array[float] = [0.62, 0.0, 0.18]
const REACH := 0.985
const JAW := Vector3(0.036, -0.036, -0.268)
## Where the knee's ram is pinned, on the thigh and on the shin.
const RAM_TOP := Vector3(0, -0.044, -0.100)
const RAM_FOOT := Vector3(0, -0.040, -0.050)

static var _pieces := {}
static var _worn := {}
var head: Node3D
var torch: Node3D
var body: Node3D
var _legs: Array[Dictionary] = []
var _jaws: Array[Node3D] = []
var _lit: Array[Array] = []
## A foot is the same all round but for what is bolted to it, and nobody put two back the same way.
const TURNED: Array[float] = [0.0, TAU / 3.0, -TAU / 6.0, TAU / 2.0, TAU / 6.0, -TAU / 3.0]
## How many of each piece it has already: every one after the first is worn in other places.
var _alike := {}


static func _ready_pieces() -> void:
	if not _pieces.is_empty(): return
	var from := (load(PATH) as PackedScene).instantiate()
	for n in from.find_children("*", "MeshInstance3D", true, false): _pieces[String(n.name)] = (n as MeshInstance3D).mesh
	from.free(); var skins := skinned()
	if skins: DroidModel.dress(skins, _pieces, _worn)


## Its new drawing, or null while there is none.
static func skinned() -> Fitted: return Fitted.new(SET, SET) if ResourceLoader.exists("res://assets/models/%s/%s.glb" % [SET, SET]) else null


## One painted piece, not yet put anywhere. The dead one's lamps are out and it lies under its dust.
static func piece(name: String, filth := 0.45) -> MeshInstance3D: _ready_pieces(); return DroidModel.painted(_pieces[name], name, filth if name != "Husk" else maxf(filth, 0.9), [], _worn.get(name), [], name != "Husk")


func _part(name: String, on: Node3D) -> MeshInstance3D:
	_ready_pieces(); var m := DroidModel.painted(_pieces[name], name, 0.45, _lit, _worn.get(name)); on.add_child(m); _alike[name] = _alike.get(name, -1) + 1
	if _worn.has(name) and _alike[name] > 0: m.set_instance_shader_parameter("which", float((absi(hash(name)) + _alike[name] * 37) % 97))
	return m


## What only leg k has on it: its number, a patch, tape, its own scratches.
func _own(k: int) -> void:
	for on: Array in [["S6_Upper%d" % k, _legs[k].thigh], ["S6_Lower%d" % k, _legs[k].shin]]: if _pieces.has(on[0]): _part(on[0], on[1])


## Join everything and stand it at rest.
func build() -> void:
	body = Node3D.new(); body.name = "Body"; body.position.y = HEIGHT; add_child(body); _part("S6_Body", body)
	head = Node3D.new(); head.name = "Head"; head.position = Vector3(0, 0.060, -0.158); body.add_child(head); _part("S6_Head", head)
	torch = Node3D.new(); torch.name = "Torch"; torch.position = Vector3(0, -0.070, -0.225); body.add_child(torch); _part("S6_Torch", torch)
	for s: float in [1.0, -1.0]:
		var j := Node3D.new(); body.add_child(j); _part("S6_Jaw", j); _jaws.append(j)
		if _worn.has("S6_Body"): continue  # its name is painted on
		var l := Label3D.new(); l.text = "S-6"; l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 96; l.pixel_size = 0.030 / 96.0; l.shaded = true; l.outline_size = 0; l.modulate = Color(0.06, 0.06, 0.065, 0.9); l.double_sided = false; l.position = Vector3(s * 0.1500, 0.052, 0.056); l.rotation_degrees = Vector3(-17, s * 90, 0); body.add_child(l)
	for k in LEGS: _legs.append({"hip": _part("S6_Hip", body), "thigh": _part("S6_Thigh", body), "shin": _part("S6_Shin", body), "foot": _part("S6_Foot", body), "cyl": _part("S6_Cyl", body), "rod": _part("S6_Rod", body)}); _own(k)
	jaws(0.25)
	for k in LEGS: foot(k, rest(k))


## Right legs are even, left ones odd; pairs run front to back.
static func _side(k: int) -> Vector3: return Vector3(1.0 if k % 2 == 0 else -1.0, 1, 1)


## Where foot k stands when nothing is asked of it, in the model's own space.
func rest(k: int) -> Vector3: return STAND[k >> 1] * _side(k)


## Put sole k at `to`, flat on a surface facing `up`, both in the model's own space. A foot asked too far goes as far as its leg does.
func foot(k: int, to: Vector3, up := Vector3.UP) -> void:
	if not to.is_finite(): to = rest(k)
	up = up.normalized() if up.is_finite() and up.length_squared() > 0.0001 else Vector3.UP
	var side := _side(k); var flip := Basis.from_scale(side); var into := body.transform.affine_inverse(); var ankle := into * (to + up * SOLE); var face := (into.basis * up).normalized()
	# The hip swings toward the foot, no further than its lugs let it, and as wide of it as the leg still reaches from.
	var from := HIPS[k >> 1] * side; var plain := rest(k) - from; plain.y = 0.0; plain = plain.normalized(); var flat := ankle - from; flat.y = 0.0
	var turn := clampf(plain.signed_angle_to(flat.normalized(), Vector3.UP), -SWING, SWING) if flat.length() > 0.02 else 0.0; var wide := SPLAY[k >> 1] * side.x * (1.0 if k < 2 else -1.0)
	# Further off, the knee comes in line, gently, before the leg runs out.
	wide *= 1.0 - smoothstep(0.42, 0.60, ankle.distance_to(from + plain.rotated(Vector3.UP, turn) * HIP))
	var part := 1.0; var bent := _bend(from, plain.rotated(Vector3.UP, clampf(turn - wide, -SWING, SWING)), ankle)
	if not bent.reaches and wide != 0.0:
		part = 0.0; var step := 0.5; bent = _bend(from, plain.rotated(Vector3.UP, turn), ankle)
		while step > 0.0005:
			var other := _bend(from, plain.rotated(Vector3.UP, clampf(turn - wide * (part + step), -SWING, SWING)), ankle)
			if other.reaches: part += step; bent = other
			step *= 0.5
	var out: Vector3 = bent.out; var root: Vector3 = bent.root; var knee: Vector3 = bent.knee; ankle = bent.ankle
	var hinge := (ankle - knee).cross(knee - root); hinge = hinge.normalized() if hinge.length_squared() > 0.000001 else Vector3.UP.cross(-out)
	var upper := _bone(root, knee, hinge); var lower := _bone(knee, ankle, hinge); var l := _legs[k]; var own := Transform3D(flip, Vector3.ZERO)
	(l.hip as Node3D).transform = Transform3D(Basis(Vector3.UP.cross(-out), Vector3.UP, -out), from) * own; (l.thigh as Node3D).transform = upper * own; (l.shin as Node3D).transform = lower * own
	var a := upper * RAM_TOP; var b := lower * RAM_FOOT; (l.cyl as Node3D).transform = _bone(a, b, hinge); (l.rod as Node3D).transform = _bone(b, a, hinge)
	# The toes point away from the hull, as far as the surface allows.
	var ahead := out - face * out.dot(face)
	if ahead.length_squared() < 0.01: ahead = Vector3.UP - face * face.y
	ahead = ahead.normalized(); (l.foot as Node3D).transform = Transform3D(Basis(face.cross(-ahead), face, -ahead), ankle) * own * Transform3D(Basis(Vector3.UP, TURNED[k]), Vector3.ZERO)


## A leg whose hip faces `out`: the thigh pitches in the plane the hip faces, and the knee is where a shin's length from the ankle cuts
## that plane, the upper of two. An ankle too far to one side for that has no such knee: then the thigh leans over to it.
static func _bend(from: Vector3, out: Vector3, ankle: Vector3) -> Dictionary:
	var root := from + out * HIP; var line := ankle - root; var far := clampf(line.length(), 0.17, (THIGH + SHIN) * REACH); var n := line.normalized() if line.length() > 0.001 else (out + Vector3.DOWN).normalized(); line = n * far
	var a := line.dot(out); var b := line.y; var flatly := THIGH * sqrt(a * a + b * b); var need := (THIGH * THIGH + far * far - SHIN * SHIN) * 0.5
	if flatly > 0.001 and absf(need) <= flatly: var pitch := atan2(b, a) + acos(need / flatly); return {"reaches": true, "out": out, "root": root, "knee": root + (out * cos(pitch) + Vector3.UP * sin(pitch)) * THIGH, "ankle": root + line}
	var pole := out * a + Vector3.UP * b; pole -= n * pole.dot(n)
	if pole.length_squared() < 0.0000001: pole = Vector3.UP - n * n.y
	var along := need / far; return {"reaches": false, "out": out, "root": root, "knee": root + n * along + pole.normalized() * sqrt(maxf(0.0, THIGH * THIGH - along * along)), "ankle": root + line}


static func _bone(from: Vector3, to: Vector3, hinge: Vector3) -> Transform3D:
	var z := (from - to).normalized(); var x := (hinge - z * hinge.dot(z)).normalized(); return Transform3D(Basis(x, z.cross(x), z), from)


## The pincers under the chin: 0 shut, 1 wide.
func jaws(open: float) -> void:
	for k in 2: _jaws[k].transform = Transform3D(Basis.from_scale(_side(k)) * Basis(Vector3.UP, lerpf(0.10, -0.75, clampf(open, 0.0, 1.0))), JAW * _side(k))


## Eyes and lamps open, or shut.
func wake(on: bool) -> void:
	for e in _lit: (e[0] as MeshInstance3D).set_surface_override_material(e[1], DroidModel.lamp(e[2], on))


## Seen from its own eyes: no head in the way, and on the layer the player's own lamp does not burn out.
func own_view(on: bool) -> void:
	head.visible = not on
	for n: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false): n.layers = MillArms.OWN if on else 1; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if on else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
