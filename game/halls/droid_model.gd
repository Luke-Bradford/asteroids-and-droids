class_name DroidModel
extends Node3D
## A droid's body from tools/blender/droids.py, with its joints. Pose it, or let it walk.

const PATH := "res://assets/models/droids/droids.glb"
static var _pieces := {}
var kind := "repair"
var head: Node3D
var legs: Array[Dictionary] = []
var arms: Array[Dictionary] = []
var wheels: Array[Node3D] = []
var _lit: Array[Array] = []


static func make(what: String) -> DroidModel:
	var d := DroidModel.new(); d.kind = what; ready_pieces()
	if what == "repair": d._repair()
	else: d._hauler()
	return d


static func ready_pieces() -> void:
	if not _pieces.is_empty(): return
	var from := (load(PATH) as PackedScene).instantiate()
	for n in from.find_children("*", "MeshInstance3D", true, false): _pieces[String(n.name)] = (n as MeshInstance3D).mesh
	from.free()


## One painted piece, not yet put anywhere. Lit surfaces are noted in `lit` as [piece, surface, lamp].
static func piece(name: String, filth := 0.45, lit: Array[Array] = []) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = _pieces[name]; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for k in m.mesh.get_surface_count():
		var what := m.mesh.surface_get_material(k).resource_name; m.set_surface_override_material(k, Hall.lamp(what) if Hall.LAMPS.has(what) else Hall.paint(what, true, filth))
		if Hall.LAMPS.has(what): lit.append([m, k, what])
	return m


func _part(name: String, on: Node3D, at := Vector3.ZERO, flip := false) -> MeshInstance3D:
	var m := piece(name, 0.45, _lit); m.position = at
	if flip: m.scale.x = -1.0
	on.add_child(m); return m


func _repair() -> void:
	var body := Node3D.new(); body.name = "Body"; body.position.y = 0.615; add_child(body); _part("M1_Body", body); head = _part("M1_Head", body, Vector3(0.0, 0.18, -0.42))
	for z: float in [-0.40, 0.40]:
		for s: float in [-1.0, 1.0]:
			var hip := Node3D.new(); hip.position = Vector3(s * 0.17, -0.03, z); body.add_child(hip); _part("M1_Hip", hip, Vector3(s * 0.05, 0, 0), s < 0)
			var thigh := Node3D.new(); thigh.position = Vector3(s * 0.20, 0, 0); hip.add_child(thigh); _part("M1_Thigh", thigh, Vector3.ZERO, s < 0)
			var shin := Node3D.new(); shin.position = Vector3(0, -0.30, 0); thigh.add_child(shin); _part("M1_Shin", shin)
			legs.append({"hip": hip, "thigh": thigh, "shin": shin, "front": z < 0})
	for s: float in [-1.0, 1.0]:
		var upper := Node3D.new(); upper.position = Vector3(s * 0.15, 0.03, -0.52); body.add_child(upper); _part("M1_Arm", upper, Vector3.ZERO, s < 0); var fore := Node3D.new(); fore.position = Vector3(0, 0, -0.27); upper.add_child(fore); _part("M1_Fore", fore); arms.append({"upper": upper, "fore": fore})
	pose(0.0, 0.0)


func _hauler() -> void:
	_part("H4_Body", self); head = _part("H4_Head", self, Vector3(-0.28, 1.27, -0.98))
	for z: float in [-0.72, 0.36, 1.18]:
		for s: float in [-1.0, 1.0]: wheels.append(_part("H4_Tyre", self, Vector3(s * 0.80, 0.42, z), s < 0))
	for s: float in [-1.0, 1.0]:
		var upper := Node3D.new(); upper.position = Vector3(s * 0.98, 1.08, -1.04); add_child(upper); _part("H4_Arm", upper, Vector3.ZERO, s < 0); var fore := Node3D.new(); fore.position = Vector3(0, 0, -0.72); upper.add_child(fore); _part("H4_Fore", fore); arms.append({"upper": upper, "fore": fore})
		upper.rotation = Vector3(-0.35, 0, 0); fore.rotation = Vector3(-0.55 - s * 0.15, 0, 0)


## Eyes and lamps open, or shut.
func wake(on: bool) -> void:
	for e in _lit: (e[0] as MeshInstance3D).set_surface_override_material(e[1], Hall.lamp(e[2], on))


## Where it is in its stride, 0 to 1, and how hard it is walking.
func pose(stride: float, effort: float) -> void:
	for k in legs.size():
		var l := legs[k]; var t := fposmod(stride + (0.0 if k in [0, 3] else 0.5), 1.0) * TAU; var swing := sin(t) * 0.38 * effort; var lift := maxf(0.0, cos(t)) * 0.5 * effort; var fold: float = 1.0
		(l.hip as Node3D).rotation.z = 0.05 * (1 if k % 2 else -1); (l.thigh as Node3D).rotation.x = -0.62 * fold + swing - lift * 0.5; (l.shin as Node3D).rotation.x = 1.16 * fold + lift
	for k in arms.size(): (arms[k].upper as Node3D).rotation = Vector3(-0.75, 0, 0); (arms[k].fore as Node3D).rotation = Vector3(0.95 + 0.25 * k, 0, 0)
