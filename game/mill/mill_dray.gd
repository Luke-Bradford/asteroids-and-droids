class_name MillDray
extends Node3D
## The tender on her line as she is seen, heard and bumped into, and the ship as it looks from out there. What is so of her is
## MillTender's business.

## Where her hatch stands when it is shut, from the middle of her hold's floor, how far it goes along, and how many turns of the wheel that is.
const HATCH := Vector3(-2.75, 0, 1.30)
const SLIDES := 1.84
const TURNS := 6.0
## Seconds from tick to tick, and how far off that is heard through whatever one has hold of.
const TICKS := 1.7
const FELT := 26.0
## The window, and from how far off it is only a light.
const PANE := Vector3(-3.0, 1.62, 6.2)
const GLINT := 26.0
## How thick the line is, with its skin and without.
const SKIN := 0.105
const CORE := 0.078
const GROUP := "dray"
## Every so many metres a band of glass beads is worked into the line, that throws what light there is back at whoever looks.
const BEADS := 7.0
## The rest of the ship: where her side stops, where her back is flat, how wide it is, and her two ends.
const SIDE_TOP := 78.0
const BACK := Vector2(3.3, 96.4)
const WIDE := 4
const ENDS := Vector2(-416, 500)

var game: MillGame
var _door := AnimatableBody3D.new()
var _wheel: Node3D
var _was := 0.0
var _held := true
var _tick := 0.0
var _clicked := 0
var _glint := MeshInstance3D.new()
var _far := Node3D.new()
var _lay := ShaderMaterial.new()
var _aboard_pull: Area3D


func setup(g: MillGame) -> void:
	game = g; _was = g.sim.tender.hatch; _held = g.sim.tender.holds(g.sim); var at := MillTender.AT; var hall := g.view.hall
	var hull := _put("DrayHull", at); hull.layers = 1; MillSolid.like(hull); hall.group = GROUP; hall.light(GROUP, true); var inside := _put("DrayInside", at); MillSolid.like(inside); _lights(at); hall.group = ""
	_door.sync_to_physics = false; _door.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.18, 2.48, 1.92); c.shape = s; c.position.y = 1.15; _door.add_child(c); add_child(_door); _put("DrayHatch", Vector3.ZERO, 0.0, true).reparent(_door, false)
	var stand: Vector3 = MillLock.WHEELS[MillTender.WHEEL][0]; var yaw: float = MillLock.WHEELS[MillTender.WHEEL][1]; var boss := _put("HatchBoss", stand, yaw); boss.layers = 1; MillSolid.like(boss)
	_wheel = Node3D.new(); _wheel.position = MillLock.grip(MillTender.WHEEL); add_child(_wheel); var rim := _put("Wheel", Vector3.ZERO, 0.0, true); rim.layers = 1; rim.reparent(_wheel, false); rim.position.z = -0.03
	MillSolid.like(_put("Bollard", Vector3(MillTender.FROM.x, 0, MillTender.FROM.z))); _line(); _glow(); _ship(); _weights(); _show()


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(self, false); return m


## Two lamps along the hold, one where the crew sat, one over the plant.
func _lights(at: Vector3) -> void:
	var hall := game.view.hall
	for z: float in [-4.2, -1.0, 2.4]: hall._small(at + Vector3(0, 3.0, z), Color(0.82, 0.92, 1.0), 1.7, 6.5)
	hall._small(at + Vector3(0, 2.1, 6.0), Color(1.0, 0.80, 0.55), 2.4, 5.0); (hall._of(GROUP).lights.back() as Light3D).light_specular = 0.0; hall._small(at + Vector3(0, 2.1, -7.4), Color(1.0, 0.72, 0.46), 1.4, 4.0)


# --- the line ---------------------------------------------------------------------------------------

func _line() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 61; _lay.shader = preload("res://mill/rope.gdshader"); _round(_along(0.0, MillTender.LONG, 0.10), func(a: float, t: float, _k: int) -> float: return CORE + _bulge(a, t), _flat, _lay, 0.0); var t := 0.0
	# What is left of its skin, in torn lengths, with the bare lay of it between: least toward the middle, where it has worked the most.
	_beads(); _eye(r)
	while t < MillTender.LONG - 1.6: var to := minf(MillTender.LONG - 1.4, t + r.randf_range(0.9, 3.8)); _torn(t, to); t = to + r.randf_range(0.5, 2.0 + 6.0 * sin(PI * minf(1.0, t / MillTender.LONG)))


static func _flat(_a: float, _k: int) -> float: return 0.0


func _beads() -> void:
	var skin := StandardMaterial3D.new(); skin.albedo_color = Color(0.5, 0.5, 0.46); skin.roughness = 0.9; skin.emission_enabled = true; skin.emission = Color(0.80, 0.86, 0.90); skin.emission_energy_multiplier = 0.06
	var c := CylinderMesh.new(); c.top_radius = SKIN + 0.012; c.bottom_radius = SKIN + 0.012; c.height = 0.15; c.radial_segments = 28; c.rings = 0; c.material = skin; var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = c; many.instance_count = int(MillTender.LONG / BEADS)
	for k in many.instance_count: var t := (k + 0.6) * BEADS; many.set_instance_transform(k, Transform3D(Basis(Quaternion(Vector3.UP, MillTender.along(t))), MillTender.line(t)))
	var i := MultiMeshInstance3D.new(); i.multimesh = many; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.name = "Beads"; add_child(i)


## Its end: taken through the ring under her hatch, turned back on itself, and bound.
func _eye(r: RandomNumberGenerator) -> void:
	var end := MillTender.line(MillTender.LONG); var d := MillTender.along(MillTender.LONG); var wide := d.cross(Vector3.RIGHT).normalized(); var path: Array[Vector3] = []
	for k in 41: var a := TAU * k / 40.0; path.append(end + d * (0.10 - 0.52 * (0.5 - 0.5 * cos(a - PI))) + wide * 0.17 * sin(a - PI) * (0.55 + 0.45 * cos(a - PI)))
	_round(path, func(a: float, t: float, _k: int) -> float: return CORE * 0.86 + _bulge(a, t), _flat, _lay, 0.0)
	for k in 3: var bound := SKIN + 0.018 + r.randf() * 0.006; _round(_along(MillTender.LONG - 1.28 + k * 0.27, MillTender.LONG - 1.06 + k * 0.27, 0.03), func(_a: float, t: float, n: int) -> float: return bound + 0.004 * sin(t * 160.0) - (0.03 if n in [0, 7] else 0.0), _flat, Hall.paint("cable", false, 0.5), 0.0)


## The line's own lay is in its skin's shader: this is only how far it bulges.
static func _bulge(a: float, t: float) -> float: return 0.004 * sin(8.0 * (a - t * TAU * 9.0 / 8.0)) + 0.004 * sin(t * 5.1)


## A round thing through places: how thick it is so far round and so far along, and what it is made of.
func _round(path: Array[Vector3], thick: Callable, shift: Callable, skin: Material, from: float) -> void:
	var round_ := 24; var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(0); var gone := from; var x := Vector3.ZERO
	for k in path.size():
		var d := (path[mini(k + 1, path.size() - 1)] - path[maxi(k - 1, 0)]).normalized(); x = (d.cross(Vector3.UP) if k == 0 else x - d * x.dot(d)).normalized(); var y := x.cross(d); if k > 0: gone += path[k].distance_to(path[k - 1])
		for j in round_ + 1:
			var a := TAU * j / round_; var out := x * cos(a) + y * sin(a); s.set_uv(Vector2(float(j) / round_, gone)); s.set_normal(out); s.set_tangent(Plane(y * cos(a) - x * sin(a), -1.0)); s.add_vertex(path[k] + d * (shift.call(a, k) as float) + out * (thick.call(a, gone, k) as float))
	for k in path.size() - 1: for j in round_: var a := k * (round_ + 1) + j; var b := a + 1; var up := round_ + 1; for n: int in [a, b, a + up, b, b + up, a + up]: s.add_index(n)
	var m := MeshInstance3D.new(); m.mesh = s.commit(); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m)


func _along(from: float, to: float, step: float) -> Array[Vector3]:
	var out: Array[Vector3] = []; var many := maxi(3, int((to - from) / step)); for k in many + 1: out.append(MillTender.line(lerpf(from, to, float(k) / many)))
	return out


## A torn length of its old skin: uneven, thin at the ends, and ragged round them.
func _torn(from: float, to: float) -> void:
	var path := _along(from, to, 0.12); var last := path.size() - 1; var rag := minf(1.0, (to - from) * 0.5)
	_round(path, func(_a: float, t: float, k: int) -> float: return SKIN + 0.007 * sin(t * 2.7) + 0.005 * sin(t * 7.3) - (0.024 if k in [0, last] else 0.0),
		func(a: float, k: int) -> float: return (1.0 - 2.0 * k / last) * absf(sin(a * 2.0 + from * 3.1) + 0.6 * sin(a * 5.0 + from)) * 0.16 * rag, Hall.paint("cable", false, 0.5), from)


## From the ship her window is one speck of warm light, and that has to be seen a long way.
func _glow() -> void:
	var q := QuadMesh.new(); q.size = Vector2(1.3, 0.56); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.70, 0.38) * 7.0; q.material = m
	_glint.mesh = q; _glint.position = MillTender.AT + PANE; _glint.rotation.y = -PI / 2; _glint.visibility_range_begin = GLINT; _glint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glint.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_glint)


# --- the ship, from there ------------------------------------------------------------------------------

## What stands on her back: piece, across, along, yaw. None is at an even distance from the next.
const GEAR: Array = [["RoofTrunk", -16.0, 40.0, 0.0], ["RoofTrunk", -16.0, 158.0, 0.0], ["RoofWell", -52.0, 92.0, 0.0], ["RoofTanks", -40.0, 236.0, 90.0], ["RoofTanks", -66.0, -30.0, 0.0], ["RoofWell", -34.0, -96.0, 180.0], ["RoofTrunk", -74.0, -190.0, 0.0], ["RoofTanks", -30.0, -262.0, 0.0], ["RoofTrunk", -22.0, 296.0, 180.0]]


## The same plate one way up or the other.
static func _either(r: RandomNumberGenerator, ahead: Vector3, up: Vector3) -> Basis: var a := ahead * (1.0 if r.randf() < 0.5 else -1.0); return Basis(a, up.cross(a), up)


func _ship() -> void:
	add_child(_far); var runs: Array = [[], [], []]; var r := RandomNumberGenerator.new(); r.seed = 19; var n := roundi((ENDS.y - ENDS.x) / 32.0); var each := (ENDS.y - ENDS.x) / n; var lean := Vector3(1, 1, 0).normalized(); var ahead := Vector3(0, 0, -1)
	for k in n:
		var z := ENDS.x + (k + 0.5) * each; runs[r.randi() % 3].append(Transform3D(_either(r, ahead, lean), Vector3((MillRock.OUT_X + BACK.x) * 0.5, (SIDE_TOP + BACK.y) * 0.5, z) - lean * 0.5))
		for j in WIDE: runs[(k + j * 2 + r.randi() % 2) % 3].append(Transform3D(_either(r, ahead, Vector3.UP), Vector3(BACK.x - 26.0 * (j + 0.5), BACK.y - 0.5, z)))
	for j in 3: var roof := game.rock._plates("RoofFar%d" % j, runs[j]); roof.layers = 1; roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; roof.reparent(_far, false)
	for e: Array in GEAR: var g := _put(e[0], Vector3(e[1], BACK.y - 0.3, e[2]), e[3]); g.layers = 1; g.reparent(_far, false)
	var middle := (MillRock.OUT_X + BACK.x - 26.0 * WIDE) * 0.5
	for e: Array in [["BowFar", Vector3(middle, BACK.y - 75.0, ENDS.y - 0.5), 0.0], ["BowFar", Vector3(middle, BACK.y - 75.0, ENDS.x + 0.5), 180.0], ["HouseFar", Vector3(-34, BACK.y - 0.4, 352), 0.0]]: var m := _put(e[0], e[1], e[2]); m.layers = 1; m.reparent(_far, false)


# --- what falls, and how hard ----------------------------------------------------------------------------

func _weights() -> void:
	var by := MillTender.FADES; var edge := (by.x + by.y) * 0.5
	_field(AABB(Vector3(23.2, -80, -120), Vector3(edge - 23.2, 400, 460)), 9.8 * MillRock.PULL, 0); _field(AABB(Vector3(edge, -120, -200), Vector3(200, 440, 620)), 0.0, 1); _aboard_pull = _field(AABB(MillTender.AT + MillTender.INSIDE.position, MillTender.INSIDE.size), 0.0, 2); _pulls()


func _field(box: AABB, much: float, over: int) -> Area3D:
	var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = box.size; c.shape = x; a.add_child(c); a.position = box.get_center(); a.priority = over; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = much; a.gravity_direction = Vector3.DOWN; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a); return a


func _pulls() -> void: _aboard_pull.gravity = 9.8 * MillTender.PULL if game.sim.tender.holds(game.sim) else 0.0


## Everything loose in her, whoever's.
func _loose_in_her() -> Array[MillItem]:
	var out: Array[MillItem] = []; for id: int in game.things: var t: MillItem = game.things[id]; if game.sim.items[id].where == "world" and MillTender.aboard(t.position): out.append(t)
	return out


func step(_dt: float) -> void:
	var s := game.sim; var t := s.tender; if not s.flags.has("dray") and MillTender.aboard(game.floats.middle()): s.flags.dray = true
	_door.position = MillTender.AT + HATCH - Vector3(0, 0, SLIDES * t.hatch); var now := t.holds(s); if now == _held: return
	_held = now; _pulls(); if game.follows(): return
	# What it lets go of comes up off the floor, each its own way. What it takes hold of again comes down.
	for i in _loose_in_her():
		i.sleeping = false; if now or i.id == game.carrying: continue
		var r := func(much: float) -> float: return randf_range(-much, much)
		i.linear_velocity += Vector3(r.call(0.07), randf_range(0.10, 0.26), 0.05 + r.call(0.09)); i.angular_velocity += Vector3(r.call(0.16), r.call(0.22), r.call(0.16))


func _show() -> void: _wheel.basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[MillTender.WHEEL][1])) * Basis(Vector3.BACK, -game.sim.tender.hatch * TURNS * TAU)
func hands() -> Array[Vector3]: return [_wheel.global_position - _wheel.global_basis.x.normalized() * 0.235 + _wheel.global_basis.z * 0.03, _wheel.to_global(Vector3(0.235, 0, 0.12))]


func show_as(dt: float) -> void:
	var s := game.sim; var now := s.tender.hatch; var ear := game.camera.position; var alive := s.tender.alive(s); game.view.hall.light(GROUP, alive); _glint.visible = alive; _far.visible = ear.x > MillRock.OUT_X + 3.0 or ear.y > 40.0
	if now != _was: var n := floori(now * TURNS * 6.0); if n != _clicked: _clicked = n; game.air.at("click", _wheel.position, 0.35, 0.5, 6.0)
	if now != _was: _was = now; _show()
	# The plant ticks wherever it is, and through anything that touches it.
	_tick -= dt; if _tick > 0.0: return
	_tick = TICKS; var at := _plant(); var held := game.floats.on; if held >= 0.0 and alive: at = ear + MillTender.along(held) * 1.5
	if at.distance_to(ear) < FELT: game.air.at("knock", at, 0.16 + (0.22 * held / MillTender.LONG if held >= 0.0 and alive else 0.0), 0.55, 9.0)


func _plant() -> Vector3:
	for id: int in game.things: if game.sim.items[id].kind == MillTender.PLANT: return (game.things[id] as MillItem).position
	return MillMap.MACHINES.dray.at
