class_name MillCabin
extends Node3D
## The mill operator's cabin hangs across the starboard walk. It has a door at either end, on hinges, so the walk goes through it. Somebody sat
## in there for nine days: one boot and a breathing set are what is left of that. The set belongs on the third hook of the landing's board.

## The flags that say a door is open, and where its hinge is, in the cabin's own space. It swings out, over the walk, against the ship's side.
const DOORS: Array[String] = ["cab_near", "cab_far"]
const BREATHER := "Breather"
const BOOT := "JunkBootRight"
## The hook nobody had hung anything on, and how near to it is near enough.
const HOOK := Vector3(-19.98, 9.18, 2.8)
const HANGS := 1.7
const WIDE := 1.39
const TALL := 2.39
const OPENS := 1.72
const SWINGS := 1.1
const SEAL := 0.022

var game: MillGame
var _leaves: Array[Node3D] = []
var _solid: Array[CollisionShape3D] = []
var _open := [0.0, 0.0]


static func hinge(k: int) -> Transform3D:
	var s := -1.0 if k == 0 else 1.0; return Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(18.4, MillHall.LEVEL, 38)) * Transform3D(Basis.IDENTITY, Vector3(s * 3.0, MillHall.CAB_LOW, MillHall.CAB_FROM))
## Where one takes hold of it: the side away from the hinge, on both faces.
static func grip(k: int, turned := 0.0) -> Vector3: return hinge(k) * (Basis(Vector3.UP, (1.0 if k == 1 else -1.0) * turned * OPENS) * Vector3(0, 0.92, WIDE - 0.10))


func setup(g: MillGame) -> void:
	game = g
	for k in 2:
		var h := AnimatableBody3D.new(); h.sync_to_physics = false; h.collision_mask = 0; add_child(h); h.transform = hinge(k); _leaves.append(h)
		var m := game.view.hall.put(MillHall.CAB_DOORS[k], Vector3.ZERO, 0, true); m.reparent(h, false); m.transform = Transform3D.IDENTITY
		var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.14, TALL, WIDE); c.shape = b; c.position = Vector3(0, TALL * 0.5, WIDE * 0.5); h.add_child(c); _solid.append(c)
		_edge(h, 0.10, SEAL, true); var round_ := Node3D.new(); add_child(round_); round_.transform = hinge(k); _edge(round_, 0.16, SEAL, false)
		for face: float in [-1.0, 1.0]: _handle(h, face)
		_open[k] = 1.0 if game.sim.flags.has(DOORS[k]) else 0.0; _stands(k)


## Rubber round the leaf, and round the hole it shuts.
func _edge(on: Node3D, deep: float, thick: float, leaf: bool) -> void:
	var out := -thick if leaf else thick; var rubber := StandardMaterial3D.new(); rubber.albedo_color = Color(0.030, 0.030, 0.032); rubber.roughness = 0.82
	for e: Array in [[Vector3(0, TALL * 0.5, -out * 0.5), Vector3(deep, TALL + absf(out), thick)], [Vector3(0, TALL * 0.5, WIDE + out * 0.5), Vector3(deep, TALL + absf(out), thick)], [Vector3(0, -out * 0.5, WIDE * 0.5), Vector3(deep, thick, WIDE)], [Vector3(0, TALL + out * 0.5, WIDE * 0.5), Vector3(deep, thick, WIDE)]]:
		var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = e[1]; b.material = rubber; m.mesh = b; m.position = e[0]; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


## A bar on two feet, upright, painted red once: hands have had most of it off in the middle.
func _handle(on: Node3D, face: float) -> void:
	var red := StandardMaterial3D.new(); red.albedo_color = Color(0.30, 0.050, 0.035); red.roughness = 0.55; var bare := StandardMaterial3D.new(); bare.albedo_color = Color(0.36, 0.35, 0.34); bare.metallic = 0.9; bare.roughness = 0.38
	for p: Array in [[Vector3(0.085, 0.92, WIDE - 0.10), 0.34, 0.011, red, false], [Vector3(0.085, 0.92, WIDE - 0.10), 0.13, 0.0116, bare, false], [Vector3(0.045, 0.76, WIDE - 0.10), 0.085, 0.010, red, true], [Vector3(0.045, 1.08, WIDE - 0.10), 0.085, 0.010, red, true]]:
		var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.height = p[1]; c.top_radius = p[2]; c.bottom_radius = p[2]; c.radial_segments = 14; c.rings = 1; c.material = p[3]; m.mesh = c; m.position = (p[0] as Vector3) * Vector3(face, 1, 1); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if p[4]: m.rotation.z = PI / 2
		on.add_child(m)


func _stands(k: int) -> void: _leaves[k].transform = hinge(k) * Transform3D(Basis(Vector3.UP, (1.0 if k == 1 else -1.0) * smoothstep(0.0, 1.0, _open[k]) * OPENS), Vector3.ZERO)


## Each door, by what it does, where one takes hold of it and how wide of that one may look.
func offers() -> Array: return [0, 1].map(func(k: int) -> Array: return ["cab", grip(k, _open[k]), 0.42, k])


func show_as(dt: float) -> void:
	for k in 2:
		var to := 1.0 if game.sim.flags.has(DOORS[k]) else 0.0; if _open[k] == to: continue
		if _open[k] in [0.0, 1.0]: game.air.at("clank2", grip(k, _open[k]), 0.5, 1.25, 14.0); game.air.at("groan2", hinge(k).origin, 0.12, 2.4, 12.0)
		_open[k] = move_toward(_open[k], to, dt / SWINGS); _stands(k); _solid[k].disabled = _open[k] not in [0.0, 1.0]
		if _open[k] == 0.0: game.air.at("clank1", grip(k), 0.6, 0.9, 18.0)
	if game.follows(): return
	if Rect2(15.1, 34.9, 3.2, 6.2).has_point(Vector2(game.body.position.x, game.body.position.z)) and game.body.position.y > 7.5 and game.body.position.y < 10.5: game.sim.flags.cab_in = true
	_hang()


## Let go of before the hook it came from, by somebody who looks at that hook, it hangs there again.
func _hang() -> void:
	var to := HOOK + Vector3(0, 0.3, 0) - game.camera.position; var looks := to.length() < 2.6 and to.normalized().dot(-game.camera.global_basis.z) > 0.9
	for id: int in game.things:
		var t: MillItem = game.things[id]; if t.kind != BREATHER or t.carried or t.freeze or not t.visible or game.sim.items[id].where != "world": continue
		if (t.position - HOOK).length() < (HANGS if looks and t.linear_velocity.length() < 2.0 else 0.4): t.stand(Transform3D(Basis(Vector3.UP, PI / 2), HOOK)); game.sim.flags.sets = true; game.air.at("clank3", HOOK, 0.4, 1.5, 10.0)
