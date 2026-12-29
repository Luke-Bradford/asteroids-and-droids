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
## The same blanket when S-1 is on its feet: folded over and laid round its shoulders, open in front, on the joint of its torso. Both arms can reach
## forward from under it and it can walk in it. Out of sight until whoever brings S-1 to life changes the one for the other.
var cape: MeshInstance3D


func _init(how := "sit", wrapped := true) -> void:
	if _told.is_empty(): _told = JSON.parse_string(FileAccess.get_file_as_string(TOLD)); _skin = Fitted.new("sitter")
	for n: String in _told.joints:
		var on: Array = _told.joints[n]; var j := Node3D.new(); j.name = n; j.position = Vector3(on[1], on[2], on[3]); (self if on[0] == "" else joints[on[0]] as Node3D).add_child(j); joints[n] = j
		var m := _skin.put("S1_" + n.trim_suffix("L")); j.add_child(m)
		if n.ends_with("L"): m.scale.x = -1.0 # its left is its right in a glass
	blanket = _skin.put("S1_Blanket"); blanket.visible = wrapped; add_child(blanket)
	cape = _skin.put("S1_BlanketStanding"); cape.visible = false; joints.Torso.add_child(cape); pose(how)


## Turn every joint at once, `share` of the way from one pose to another.
func pose(to: String, from := "", share := 1.0) -> void:
	for n: String in joints: var j: Node3D = joints[n]; j.basis = Basis(_turn(from if from else to, n).slerp(_turn(to, n), share))
	var hips: Array = _told.joints.Hips; var a := _down(from if from else to).lerp(_down(to), share); joints.Hips.position = Vector3(hips[1], hips[2], hips[3]) + a


static func _turn(how: String, joint: String) -> Quaternion: var t: Array = _told.poses[how].get(joint, [0, 0, 0]); return Quaternion.from_euler(Vector3(t[0], t[1], t[2]) * PI / 180.0)
static func _down(how: String) -> Vector3: var a: Array = _told.poses[how].get("at", [0, 0, 0]); return Vector3(a[0], a[1], a[2])
