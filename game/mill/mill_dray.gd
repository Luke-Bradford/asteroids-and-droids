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
	var r := RandomNumberGenerator.new(); r.seed = 61; _tube(0.0, MillTender.LONG, CORE, "rope", true); var t := 0.0
	# What is left of its skin, in torn lengths, with the bare lay of it between: least toward the middle, where it has worked the most.
	while t < MillTender.LONG: var to := minf(MillTender.LONG, t + r.randf_range(0.9, 3.8)); _tube(t, to, SKIN, "cable", false); t = to + r.randf_range(0.5, 2.0 + 6.0 * sin(PI * minf(1.0, t / MillTender.LONG)))


func _tube(from: float, to: float, wide: float, what: String, laid: bool) -> void:
	var round_ := 24; var step := 0.09 if laid else 0.12; var many := maxi(3, int((to - from) / step)); var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(0)
	for k in many + 1:
		var u := float(k) / many; var t := lerpf(from, to, u); var p := MillTender.line(t); var d := MillTender.along(t); var x := d.cross(Vector3.UP).normalized(); var y := x.cross(d); var fat := wide
		if not laid: fat = wide + 0.007 * sin(t * 2.7) + 0.005 * sin(t * 7.3) - (0.028 if k in [0, many] else 0.0)
		for j in round_:
			var a := TAU * j / round_; var here := fat; var on := p
			# Three strands laid together. Skin tears unevenly, round and along.
			if laid: here += 0.026 * sqrt(absf(cos(1.5 * (a - t * 7.0)))) - 0.018
			else: on += d * ((1.0 - u) - u) * absf(sin(a * 1.5 + from * 3.1) + 0.6 * sin(a * 4.0 + from)) * 0.16 * minf(1.0, (to - from) * 0.5)
			s.add_vertex(on + (x * cos(a) + y * sin(a)) * here)
	for k in many: for j in round_: var a := k * round_ + j; var b := k * round_ + (j + 1) % round_; for n: int in [a, a + round_, b, b, a + round_, b + round_]: s.add_index(n)
	s.generate_normals(); var m := MeshInstance3D.new(); m.mesh = s.commit(); m.material_override = Hall.paint(what, false, 0.5); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m)


## From the ship her window is one speck of warm light, and that has to be seen a long way.
func _glow() -> void:
	var q := QuadMesh.new(); q.size = Vector2(1.3, 0.56); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.72, 0.42) * 2.6; q.material = m
	_glint.mesh = q; _glint.position = MillTender.AT + PANE; _glint.rotation.y = -PI / 2; _glint.visibility_range_begin = GLINT; _glint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glint.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_glint)


# --- the ship, from there ------------------------------------------------------------------------------

func _ship() -> void:
	add_child(_far); var plates: Array = []; var n := roundi((ENDS.y - ENDS.x) / 32.0); var each := (ENDS.y - ENDS.x) / n; var lean := Vector3(1, 1, 0).normalized(); var ahead := Vector3(0, 0, -1)
	for k in n:
		var z := ENDS.x + (k + 0.5) * each; plates.append(Transform3D(Basis(ahead, lean.cross(ahead), lean), Vector3((MillRock.OUT_X + BACK.x) * 0.5, (SIDE_TOP + BACK.y) * 0.5, z) - lean * 0.5))
		for j in WIDE: plates.append(Transform3D(Basis(ahead, Vector3.UP.cross(ahead), Vector3.UP), Vector3(BACK.x - 26.0 * (j + 0.5), BACK.y - 0.5, z)))
	var roof := game.rock._plates("RoofFar", plates); roof.layers = 1; roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; roof.reparent(_far, false); var middle := (MillRock.OUT_X + BACK.x - 26.0 * WIDE) * 0.5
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
