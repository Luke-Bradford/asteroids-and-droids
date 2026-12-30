class_name SitterModel
extends Node3D
## The Sitter's body, from tools/blender/sitter.py: S-1, that sat beside people while they woke. Every part is a node of its own under the one it
## hangs on, turned about its own joint, so whoever brings it to life only has to turn `joints`. It stands on nought and faces -z.

const TOLD := "res://halls/sitter.json"

static var _told := {}
static var _skin: Fitted
## Each moving part by its name in sitter.json: Hips, Torso, Neck, Head, and UpperArm, Forearm, Hand, Fingers, Thumb, Thigh, Shin, Foot, those of
## its left with an L after them.
var joints := {}
## Round its shoulders as somebody put it there. It hangs as it hung on S-1 sitting down, so it is taken off before S-1 stands up.
var blanket: MeshInstance3D
## The same blanket when S-1 is on its feet and cold: round both shoulders and shut in its left fist, on the joint of its torso. Pose it from
## "stand_wrapped", in which that fist is where the blanket is held; "holds" and "palm" keep it there. The right arm is free, and the blanket goes
## with it by itself, however it is turned. Out of sight until whoever brings S-1 to life changes the one for the other.
var cape: MeshInstance3D
## How far forward the right upper arm is, in degrees, in each of the ways the blanket was laid, from the least; and which shape that is, -1 the first.
## Two such rows: with the elbow as in "stand_wrapped", and with it bent as in "holds"; and how far bent it is in those two.
var _ways: Array[Array] = [[], []]
var _bends := Vector2.ZERO


func _init(how := "sit", wrapped := true) -> void:
	if _told.is_empty(): _told = JSON.parse_string(FileAccess.get_file_as_string(TOLD)); _skin = Fitted.new("sitter")
	for n: String in _told.joints:
		var on: Array = _told.joints[n]; var j := Node3D.new(); j.name = n; j.position = Vector3(on[1], on[2], on[3]); (self if on[0] == "" else joints[on[0]] as Node3D).add_child(j); joints[n] = j
		var m := _skin.put("S1_" + n.trim_suffix("L")); j.add_child(m)
		if n.ends_with("L"): m.scale.x = -1.0; m.set_instance_shader_parameter("which", 41.0) # its left is its right in a glass, but was not knocked in the same places
	blanket = _skin.put("S1_Blanket"); blanket.visible = wrapped; add_child(blanket)
	cape = _skin.put("S1_BlanketStanding"); cape.visible = false; joints.Torso.add_child(cape)
	pose("holds"); _bends.y = _bend(); var up := _forward(); pose("stand_wrapped"); _bends.x = _bend(); _ways[0].append(Vector2(_forward(), -1)); pose(how)
	for k in cape.get_blend_shape_count(): # called for the arm and tenths of a degree, "arm132", or "bent-98" if it is only for a bent one
		var called: String = (cape.mesh as ArrayMesh).get_blend_shape_name(k); var on := Vector2(called.substr(4 if called.begins_with("bent") else 3).to_float() / 10.0, k)
		if not called.begins_with("bent"): _ways[0].append(on)
		if called.begins_with("bent") or on.x > up - 1.0: _ways[1].append(on)
	for row in _ways: row.sort()


func _process(_dt: float) -> void: if cape.visible: _lay()


## The blanket as it lies with the right arm where it is now.
func _lay() -> void:
	var on := PackedFloat32Array(); on.resize(cape.get_blend_shape_count()); var bent := clampf(inverse_lerp(_bends.x, _bends.y, _bend()), 0.0, 1.0)
	for r in 2:
		var row := _ways[r]; var share := bent if r else 1.0 - bent
		if row.size() < 2: continue
		var a := clampf(_forward(), row[0].x, row[-1].x); var k := 0
		while k < row.size() - 2 and a > row[k + 1].x: k += 1
		var t := inverse_lerp(row[k].x, row[k + 1].x, a)
		if row[k].y >= 0.0: on[int(row[k].y)] += (1.0 - t) * share
		if row[k + 1].y >= 0.0: on[int(row[k + 1].y)] += t * share
	for k in on.size(): cape.set_blend_shape_value(k, on[k])


func _forward() -> float: var d := (joints.UpperArm as Node3D).basis * Vector3.DOWN; return rad_to_deg(atan2(-d.z, -d.y))
func _bend() -> float: return rad_to_deg(((joints.Forearm as Node3D).basis * Vector3.DOWN).angle_to(Vector3.DOWN))


## Turn every joint at once, `share` of the way from one pose to another.
func pose(to: String, from := "", share := 1.0) -> void:
	for n: String in joints: var j: Node3D = joints[n]; j.basis = Basis(_turn(from if from else to, n).slerp(_turn(to, n), share))
	var hips: Array = _told.joints.Hips; var a := _down(from if from else to).lerp(_down(to), share); joints.Hips.position = Vector3(hips[1], hips[2], hips[3]) + a


static func _turn(how: String, joint: String) -> Quaternion: var t: Array = _told.poses[how].get(joint, [0, 0, 0]); return Quaternion.from_euler(Vector3(t[0], t[1], t[2]) * PI / 180.0)
static func _down(how: String) -> Vector3: var a: Array = _told.poses[how].get("at", [0, 0, 0]); return Vector3(a[0], a[1], a[2])
