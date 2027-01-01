class_name MillFold
extends RefCounted
## One body given up for another, as anybody standing by sees it: the old one folds down where it stood and the ship takes it back, and the new one stands up
## where it was set down. Whoever it is sees the dark and hears the same servos and the same printer.

## How long the old one takes to fold, how long the new one to stand up, and how long the old one waits, folded, for word that the other stands where the
## printer sets it down.
const FOLDS := 0.5
const RISES := 0.5
const WAITS := 1.8
## How long the ship then takes to have it back: from the top down, as the printer makes one from the bottom up.
const GOES := 0.45
## How hot the line is where it goes, of what the reclaim makes of it, and how high a body stands that is folded. What is over that goes first.
const HEAT := 0.25
const HIGH := {"walker": 0.80, "climber": 0.42}
## How far a walker's hull comes down, as it is drawn, and how low a climber's is then.
const DOWN := 0.34
const LOW := 0.135
## Its leg, hip to knee to slipper, and where that stands.
const THIGH := 0.30
const SHIN := 0.398
const HIP := 0.585
const FOOT := 0.030

var _bare: Array[Array] = []
var _others: Array[Array] = []
var _skins: Array[ShaderMaterial] = []
var _signs: Array[Node] = []


## How much of the way down it is, `since` it began: it starts and ends heavily.
static func down(since: float) -> float: return smoothstep(0.0, 1.0, clampf(since / FOLDS, 0.0, 1.0))
static func rise(since: float) -> float: return 1.0 - smoothstep(0.0, 1.0, clampf(since / RISES, 0.0, 1.0))


## A walker so far folded, after it was posed: its slippers stay where they are and its belly goes to the deck.
static func walker(m: DroidModel, much: float) -> void:
	if much <= 0.0: return
	var by := DOWN * much; m.position -= m.basis.y * by; var tall := HIP - by; var far := Vector2(tall, FOOT).length(); var lies := atan2(FOOT, tall)
	var at_hip := acos(clampf((THIGH * THIGH + far * far - SHIN * SHIN) / (2.0 * THIGH * far), -1.0, 1.0)); var at_knee := PI - acos(clampf((THIGH * THIGH + SHIN * SHIN - far * far) / (2.0 * THIGH * SHIN), -1.0, 1.0))
	for l: Dictionary in m.legs: var k := minf(1.0, much * 3.0); (l.thigh as Node3D).rotation.x = lerp_angle((l.thigh as Node3D).rotation.x, lies - at_hip, k); (l.shin as Node3D).rotation.x = lerp_angle((l.shin as Node3D).rotation.x, at_knee, k)
	for a: Dictionary in m.arms: (a.upper as Node3D).quaternion = (a.upper as Node3D).quaternion.slerp(Quaternion(Vector3.RIGHT, -0.62), much); (a.fore as Node3D).quaternion = (a.fore as Node3D).quaternion.slerp(Quaternion(Vector3.RIGHT, 2.35), much)
	m.head.position.y = lerpf(HEAD, HEAD - 0.085, much); m.head.rotation = m.head.rotation.lerp(Vector3.ZERO, much)
const HEAD := 0.18


## A climber: its feet drawn in under it and its hull down between its knees.
static func climber(m: ClimberModel, much: float, feet: Array) -> void:
	if much <= 0.0: return
	m.body.position.y = lerpf(m.body.position.y, LOW, much); m.jaws(lerpf(0.25, 0.0, much))
	for k in ClimberModel.LEGS: m.foot(k, (feet[k] as Vector3).lerp(m.rest(k) * 0.62, much))


## Dress it in skins that can come away. It is a `shape`, and stands at a height of `foot`.
func strip(m: Node3D, shape: String, foot: float, high := 0.0) -> void:
	put_back(); var had := {}
	for n: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		for k in n.mesh.get_surface_count():
			var was := n.get_surface_override_material(k); _bare.append([n, k, was]); var to := _strips(was); if to == "": _others.append(_bare.back()); continue
			if not had.has(was): var skin := (was as ShaderMaterial).duplicate() as ShaderMaterial; skin.shader = load(to); skin.set_shader_parameter("heat", HEAT); skin.set_shader_parameter("layers", Vector2(foot, high if high > 0.0 else HIGH[shape])); had[was] = skin; _skins.append(skin)
			n.set_surface_override_material(k, had[was])
	_signs = m.find_children("*", "Label3D", true, false).filter(func(l: Label3D) -> bool: return l.visible)


## The skin that comes away in place of one, if there is one: glass and lamps have none, and go at once.
static func _strips(m: Material) -> String:
	if not m is ShaderMaterial: return ""
	var from: Shader = m.shader; return "res://kit/skin_strip.gdshader" if from.resource_path == "res://kit/skin.gdshader" else "res://kit/strip.gdshader" if "plate.gdshaderinc" in from.code else ""


## So long since that began, this much of it has gone.
func take(since: float) -> float:
	var gone := clampf(since / GOES, 0.0, 1.0); for s in _skins: s.set_shader_parameter("gone", gone)
	if gone > 0.12:
		for b in _others: if is_instance_valid(b[0]): (b[0] as MeshInstance3D).set_surface_override_material(b[1], MillReclaim._nothing())
		for l in _signs: if is_instance_valid(l): (l as Node3D).visible = false
	return gone


## The other way: so much of it has been made, from its feet up. Its glass and its lamps go in last.
func make(much: float) -> void:
	for s in _skins: s.set_shader_parameter("gone", 1.0 - much)
	for b in _others: if is_instance_valid(b[0]): (b[0] as MeshInstance3D).set_surface_override_material(b[1], b[2] if much >= 1.0 else MillReclaim._nothing())
	for l in _signs: if is_instance_valid(l): (l as Node3D).visible = much >= 1.0


## As it was before, for the next time.
func put_back() -> void:
	for b in _bare: if is_instance_valid(b[0]): (b[0] as MeshInstance3D).set_surface_override_material(b[1], b[2])
	for l in _signs: if is_instance_valid(l): (l as Node3D).visible = true
	_bare.clear(); _others.clear(); _skins.clear(); _signs.clear()
