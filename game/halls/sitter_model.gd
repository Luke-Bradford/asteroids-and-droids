class_name SitterModel
extends Node3D
## The Sitter's body, from tools/blender/sitter.py: S-1, that sat beside people while they woke. Every part is a node of its own under the one it
## hangs on, turned about its own joint, so whoever brings it to life only has to turn `joints`. It stands on nought and faces -z.

const TOLD := "res://halls/sitter.json"
const SHOULDERS: Array[String] = ["UpperArm", "UpperArmL"]
## How far the first joints of a hand are turned as its fingers were drawn: CLOSES in tools/blender/sitter.py.
const FLAT := -7.0

static var _told := {}
static var _skin: Fitted
## Each moving part by its name in sitter.json: Hips, Torso, Neck, Head, and UpperArm, Forearm, Hand, Fingers, Thumb, Thigh, Shin, Foot, those of
## its left with an L after them.
var joints := {}
## Round its shoulders as somebody put it there. It hangs as it hung on S-1 sitting down, so it is taken off before S-1 stands up.
var blanket: MeshInstance3D
## The same blanket when S-1 is on its feet and cold: round both shoulders and shut in its left fist, on the joint of its torso. Pose it from
## "stand_wrapped", in which that fist is where the blanket is held; "holds" and "palm" keep it there. The right arm is free, and the blanket goes
## with it by itself, however it is turned. Out of sight until whoever brings S-1 to life changes the one for the other; see `sits`.
var cape: MeshInstance3D
## How far forward the right upper arm is, in degrees, in each of the ways the blanket was laid, from the least; and which shape that is, -1 the first.
## Two such rows: with the elbow as in "stand_wrapped", and with it bent as in "holds"; and how far bent it is in those two.
var _ways: Array[Array] = [[], []]
var _bends := Vector2.ZERO
## And for how far the legs are apart, the right one before the left, in degrees: laid over whatever the arm makes of it.
var _steps: Array[Vector2] = [Vector2(0, -1)]
## How much of it, 1 to 0, lies as `blanket` does while S-1 sits, whatever its arms and legs do: at 1 the one can be changed for the other and nobody
## sees it. And which shapes there are for that, and for how it lies on the way, by how much of it.
var sits := 0.0
var _sats: Array[Vector2] = [Vector2(0, -1)]
## The fingers of either hand close joint by joint as "Fingers" is turned, for they are shapes too: how many degrees, and which shape.
var _curls: Array[Vector2] = [Vector2(FLAT, -1)]
## The fingers of its right hand are bent so many degrees more, past their first joints, than those are.
var hooks := 0.0
var _hands: Array[MeshInstance3D] = []
var _was := {}


func _init(how := "sit", wrapped := true) -> void:
	if _told.is_empty(): _told = JSON.parse_string(FileAccess.get_file_as_string(TOLD)); _skin = Fitted.new("sitter")
	for n: String in _told.joints:
		var on: Array = _told.joints[n]; var j := Node3D.new(); j.name = n; j.position = Vector3(on[1], on[2], on[3]); (self if on[0] == "" else joints[on[0]] as Node3D).add_child(j); joints[n] = j
		var m := _skin.put("S1_" + n.trim_suffix("L")); j.add_child(m)
		if n.ends_with("L"): m.scale.x = -1.0; m.set_instance_shader_parameter("which", 41.0) # its left is its right in a glass, but was not knocked in the same places
	blanket = _skin.put("S1_Blanket"); blanket.visible = wrapped; add_child(blanket)
	cape = _skin.put("S1_BlanketStanding"); cape.visible = false; joints.Torso.add_child(cape)
	_hands = [joints.Fingers.get_child(0), joints.FingersL.get_child(0)]; for k in _hands[0].get_blend_shape_count(): _curls.append(Vector2(_named(_hands[0], k).trim_prefix("curl").to_float(), k))
	pose("holds"); _bends.y = _bend(); var up := _forward(); pose("stand_wrapped"); _bends.x = _bend(); _ways[0].append(Vector2(_forward(), -1)); pose(how)
	for k in cape.get_blend_shape_count(): # called for the arm and tenths of a degree, "arm132", or "bent-98" if it is only for a bent one and "loose152" if it is only for a straight one
		var called := _named(cape, k); if called.begins_with("sits"): _sats.append(Vector2(called.trim_prefix("sits").to_float() / 100.0 if called != "sits" else 1.0, k)); continue
		var on := Vector2(called.lstrip("abcdefghijklmnopqrstuvwxyz").to_float() / 10.0, k)
		if called.begins_with("step"): _steps.append(on); continue
		if called.begins_with("loose"): _ways[0].append(on); continue
		if not called.begins_with("bent") and absf(on.x - up) > 1.0: _ways[0].append(on) # an arm that swings as it walks is not one held out
		if called.begins_with("bent") or on.x > up - 1.0: _ways[1].append(on)
	for row: Array in [_ways[0], _ways[1], _steps, _sats, _curls]: row.sort()


static func _named(m: MeshInstance3D, k: int) -> String: return (m.mesh as ArrayMesh).get_blend_shape_name(k)


func _process(_dt: float) -> void:
	for k in 2: _close(_hands[k], _turned(k == 1) + (hooks if k == 0 else 0.0))
	if cape.visible: _lay()


## The blanket as it lies with the right arm where it is now.
func _lay() -> void:
	var on := PackedFloat32Array(); on.resize(cape.get_blend_shape_count()); var bent := clampf(inverse_lerp(_bends.x, _bends.y, _bend()), 0.0, 1.0)
	_mix(on, _ways[0], _forward(), 1.0 - bent); _mix(on, _ways[1], _forward(), bent); _mix(on, _steps, _apart(), 1.0)
	if sits > 0.0 and _sats.size() > 1:
		var worn := 1.0 - clampf(sits / _sats[1].x, 0.0, 1.0); for k in on.size(): on[k] *= worn
		_mix(on, _sats, sits, 1.0)
	_shape(cape, on)


func _close(hand: MeshInstance3D, much: float) -> void: var on := PackedFloat32Array(); on.resize(hand.get_blend_shape_count()); _mix(on, _curls, much, 1.0); _shape(hand, on)


## Between which two shapes of `row` it is, and how much of either.
static func _mix(on: PackedFloat32Array, row: Array, at: float, share: float) -> void:
	if row.size() < 2: return
	var a := clampf(at, row[0].x, row[-1].x); var k := 0
	while k < row.size() - 2 and a > row[k + 1].x: k += 1
	var t := inverse_lerp(row[k].x, row[k + 1].x, a)
	if row[k].y >= 0.0: on[int(row[k].y)] += (1.0 - t) * share
	if row[k + 1].y >= 0.0: on[int(row[k + 1].y)] += t * share


## Only what is not so already: the card works a shape out anew for every one that is told it.
func _shape(m: MeshInstance3D, on: PackedFloat32Array) -> void:
	if _was.get(m) == on: return
	_was[m] = on; for k in on.size(): m.set_blend_shape_value(k, on[k])


func _forward() -> float: var d := (joints.UpperArm as Node3D).basis * Vector3.DOWN; return rad_to_deg(atan2(-d.z, -d.y))
func _bend() -> float: return rad_to_deg(((joints.Forearm as Node3D).basis * Vector3.DOWN).angle_to(Vector3.DOWN))


func _apart() -> float: var a := (joints.Thigh as Node3D).basis * Vector3.DOWN; var b := (joints.ThighL as Node3D).basis * Vector3.DOWN; return rad_to_deg(atan2(-a.z, -a.y) - atan2(-b.z, -b.y)) * 0.5
func _turned(left: bool) -> float: var x := (joints["FingersL" if left else "Fingers"] as Node3D).basis.x; return rad_to_deg(atan2(x.y, x.x)) * (1.0 if left else -1.0)


## Turn every joint at once, `share` of the way from one pose to another; or only these.
func pose(to: String, from := "", share := 1.0, only: Array = joints.keys()) -> void:
	for n: String in only: var j: Node3D = joints[n]; j.basis = Basis(_turn(from if from else to, n).slerp(_turn(to, n), share))
	if only.has("Hips"): _sets_down(to, from, share)
	for n in SHOULDERS: if only.has(n): var on: Array = _told.joints[n]; (joints[n] as Node3D).position = Vector3(on[1], on[2], on[3]) + _off(from if from else to, n).lerp(_off(to, n), share)


func _sets_down(to: String, from: String, share: float) -> void:
	var hips: Array = _told.joints.Hips; var a := _down(from if from else to).lerp(_down(to), share); joints.Hips.position = Vector3(hips[1], hips[2], hips[3]) + a


static func _turn(how: String, joint: String) -> Quaternion: var t: Array = _told.poses[how].get(joint, [0, 0, 0]); return Quaternion.from_euler(Vector3(t[0], t[1], t[2]) * PI / 180.0)
static func _down(how: String) -> Vector3: var a: Array = _told.poses[how].get("at", [0, 0, 0]); return Vector3(a[0], a[1], a[2])
## How far a joint is off its place in this pose.
static func _off(how: String, joint: String) -> Vector3: var a: Array = _told.poses[how].get("moves", {}).get(joint, [0, 0, 0]); return Vector3(a[0], a[1], a[2])
