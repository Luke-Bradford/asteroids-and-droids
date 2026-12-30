class_name MillDray
extends Node3D
## The tender on her line as she is seen, heard and bumped into. What is so of her is MillTender's business.

## Where her hatch stands when it is shut, from the middle of her hold's floor, how far it goes along, and how many turns of the wheel that is.
const HATCH := Vector3(-2.75, 0, 1.30)
const SLIDES := 1.84
const TURNS := 4.5
## Seconds from tick to tick, and how far off that is heard through whatever one has hold of.
const TICKS := 1.7
const FELT := 26.0
## The window, and from how far off it is only a light.
const PANE := Vector3(-3.0, 1.62, 6.2)
const GLINT := 56.0
## How thick the line is, with its skin and without.
const SKIN := 0.105
const CORE := 0.078
## What is seen of her has skins of its own: tools/blender/dray.py. What it is felt as is in tender.glb.
const ROOM := "dray"
const WITHIN: Array[String] = ["DrayFit", "DrayCabin", "DrayPlant"]
## From how far off her lamps and her air are worth having.
const SEEN := 60.0
## What her window alone lets in of the sun, beside what the open hatch does.
const BY_PANE := 0.2
## Every so many metres a band of glass beads is worked into the line, that throws what light there is back at whoever looks.
const BEADS := 7.0

var game: MillGame
var _door := AnimatableBody3D.new()
var _wheel: Node3D
var _was := 0.0
var _held := true
var _tick := 0.0
var _clicked := 0
var _glint := MeshInstance3D.new()
var _lay := ShaderMaterial.new()
var _aboard_pull: Area3D
var _room: Fitted
var _lit := Node3D.new()
## All of her that goes when she does; her line as it lies slack, and as it is drawn in; and what is run out to the lock.
var _her := Node3D.new()
var _slack := Node3D.new()
var _taut := MeshInstance3D.new()
var _cloth := MeshInstance3D.new()
var _curtain := Node3D.new()
var _bars: StaticBody3D
var _off := false
var _near := false
## The sill her cloth is made fast to, how far it goes, and where what hangs over the lock's door hangs.
const SILL := -3.0
const REACHES := 9.0
const HANGS := 21.42


static func fitted() -> Fitted: return Fitted.new(ROOM)


func setup(g: MillGame) -> void:
	game = g; add_child(_her); add_child(_slack); _was = g.sim.tender.hatch; _held = g.sim.tender.holds(g.sim); var at := MillTender.AT; var hall := g.view.hall
	_room = hall.fitted.DrayInside; for n: String in ["DrayHull", "DrayInside"]: MillSolid.like(_on_her(_put(n, at)))
	for n in WITHIN + ["DrayEnds"] as Array[String]: _on_her(_put(n, at))
	_lit.position = at; _her.add_child(_lit); _room.light_up(_lit, MillTender.INSIDE, at, 6.0)
	_door.sync_to_physics = false; _door.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.18, 2.48, 1.92); c.shape = s; c.position.y = 1.15; _door.add_child(c); _her.add_child(_door); for n: String in ["DrayHatch", "DrayLeaf"]: _put(n, Vector3.ZERO).reparent(_door, false)
	var stand: Vector3 = MillLock.WHEELS[MillTender.WHEEL][0]; var yaw: float = MillLock.WHEELS[MillTender.WHEEL][1]; MillSolid.like(_on_her(_put("HatchBoss", stand, yaw)))
	_wheel = Node3D.new(); _wheel.position = MillLock.grip(MillTender.WHEEL); _her.add_child(_wheel); var rim := MillRock.dress(_put("Wheel", Vector3.ZERO, 0.0, true)); rim.reparent(_wheel, false); rim.position.z = -0.03
	MillSolid.like(MillRock.dress(_put("Bollard", Vector3(MillTender.FROM.x, 0, MillTender.FROM.z)))); _line(); _glow(); _weights(); _show(); _run_out()


func _on_her(m: MeshInstance3D) -> MeshInstance3D: m.reparent(_her, false); return m
func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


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
	var i := MultiMeshInstance3D.new(); i.multimesh = many; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.name = "Beads"; _slack.add_child(i)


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
	var m := MeshInstance3D.new(); m.mesh = s.commit(); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _slack.add_child(m)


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
	_glint.mesh = q; _glint.position = MillTender.AT + PANE; _glint.rotation.y = -PI / 2; _glint.visibility_range_begin = GLINT; _glint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glint.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _her.add_child(_glint)


# --- hauled in to the lock ---------------------------------------------------------------------------

## Pleated cloth on hoops from her sill to the lock, one metre of it here and drawn out as it goes; and strips of the same over the lock's door.
func _run_out() -> void:
	var c := CylinderMesh.new(); c.top_radius = SKIN; c.bottom_radius = SKIN; c.height = 1.0; c.radial_segments = 14; c.rings = 1; _taut.mesh = c; _taut.material_override = Hall.paint("cable", false, 0.5); _taut.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _taut.visible = false; add_child(_taut)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); const RINGS := 73; const ROUND := 40
	for i in RINGS: for k in ROUND + 1:
		var a := TAU * k / ROUND; var fold := 0.075 * (0.5 - 0.5 * cos(i * PI * 0.5)); var x := cos(a); var y := sin(a); var square := pow(pow(absf(x), 4.0) + pow(absf(y), 4.0), -0.25); st.set_uv(Vector2(float(k) / ROUND * 8.0, i * 0.125)); st.add_vertex(Vector3(float(i) / (RINGS - 1), 1.24 + y * square * (1.33 - fold), x * square * (1.16 - fold)))
	for i in RINGS - 1: for k in ROUND: var p := i * (ROUND + 1) + k; for v: int in [p, p + 1, p + ROUND + 1, p + 1, p + ROUND + 2, p + ROUND + 1]: st.add_index(v)
	st.generate_normals(); st.generate_tangents(); var m := StandardMaterial3D.new(); m.albedo_color = Color(0.40, 0.36, 0.28); m.roughness = 0.95; m.metallic_specular = 0.2; m.cull_mode = BaseMaterial3D.CULL_DISABLED; _cloth.mesh = st.commit(); _cloth.material_override = m; _cloth.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _cloth.visible = false; add_child(_cloth)
	for k in 6: var s := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.012, 2.42, 0.40); s.mesh = b; s.position = Vector3(HANGS + 0.016 * (k % 2), 1.24, MillPorch.AT.z - 0.90 + 0.36 * k); s.material_override = m; s.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _curtain.add_child(s)
	_curtain.visible = false; add_child(_curtain); _bars = MillSolid.box(self, Vector3(0.10, 2.5, 2.3), Vector3(HANGS, 1.25, MillPorch.AT.z)); _bars.collision_layer = 0


## Where she is as far as anybody sees, and everything that goes with that.
func _lies() -> void:
	var f := game.sim.forty; var off := not f.moored(); var gone := f.phase >= MillForty.GOES; if not off and not _off: return
	if off and not _off and not game.follows(): _put_ashore()
	_off = off; _her.position = MillTender.lies(f.berth) - MillTender.AT; _her.visible = not gone; _slack.visible = not off; _aboard_pull.monitoring = not off
	_her.process_mode = Node.PROCESS_MODE_DISABLED if gone else Node.PROCESS_MODE_INHERIT; var seat: StaticBody3D = game.view.bodies.dray; (seat.get_parent() as Node3D).visible = not off; seat.collision_layer = 0 if off else 1; (game.view.levers.dray as Node3D).visible = not off
	var plant := game.sim.in_place(MillTender.seat("dray")); if game.things.has(plant): (game.things[plant] as Node3D).visible = not off
	# Her line comes in through the ring under her hatch, and is never slack again.
	var end := MillTender.lies(f.berth) + MillTender.CLEAT; var d := end - MillTender.FROM; _taut.visible = off and not gone; _taut.transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())).scaled_local(Vector3(1, d.length(), 1)), (end + MillTender.FROM) * 0.5)
	_cloth.visible = f.cloth > 0.0; if f.cloth > 0.0: var far := REACHES * lerpf(0.08, 1.0, f.cloth); _cloth.transform = Transform3D(Basis.from_scale(Vector3(far, 1, 1)), Vector3(MillTender.SIDE.x + SILL - far, 0, MillPorch.AT.z))
	_curtain.visible = f.cloth > 0.6; _bars.collision_layer = 1 if f.cloth > 0.3 else 0
	var near := f.berth >= 1.0; if near != _near: _near = near; game.air.at("thump", MillPorch.AT + Vector3(6.0, 1.2, 0), 1.1, 0.42, 60.0); game.air.tremor = maxf(game.air.tremor, 0.22)


## Another like her, to be seen from far off: her middle where that is put.
func like_her() -> Node3D:
	var out := Node3D.new(); for n: String in ["DrayHull", "DrayEnds", "DrayHatch"]: var m := _put(n, HATCH if n == "DrayHatch" else Vector3.ZERO); m.reparent(out, false)
	var lamp := _glint.duplicate() as MeshInstance3D; lamp.position = PANE; lamp.visible = true; lamp.visibility_range_begin = 0.0; out.add_child(lamp); return out


## Somebody has cleared her out: what was loose in her stands by the lock, and so does whatever a droid left there.
func _put_ashore() -> void:
	var k := 0
	for i in _loose_in_her(): i.stand(Transform3D(Basis(Vector3.UP, k * 0.7), Vector3(9.4 - 1.15 * (k % 7), 0.55, 111.6 - 1.2 * (k / 7)))); i.loose(); i.reset_physics_interpolation(); k += 1


## How far her hatch stands open to the eye: shut while she is under way, and open where there is cloth to go through.
func _open() -> float: var f := game.sim.forty; return game.sim.tender.hatch if f.moored() else maxf(game.sim.tender.hatch * (1.0 - smoothstep(0.0, 0.12, f.berth)), smoothstep(0.1, 0.5, f.cloth))


# --- what falls, and how hard ----------------------------------------------------------------------------

func _weights() -> void:
	_field(AABB(Vector3(23.2, -120, -200), Vector3(240, 440, 620)), 0.0, 1); _aboard_pull = _field(AABB(MillTender.AT + MillTender.INSIDE.position, MillTender.INSIDE.size), 0.0, 2); _pulls()


func _field(box: AABB, much: float, over: int) -> Area3D:
	var a := Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = box.size; c.shape = x; a.add_child(c); a.position = box.get_center(); a.priority = over; a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = much; a.gravity_direction = Vector3.DOWN; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a); return a


func _pulls() -> void: _aboard_pull.gravity = 9.8 * MillTender.PULL if game.sim.tender.holds(game.sim) else 0.0


## Everything loose in her, whoever's.
func _loose_in_her() -> Array[MillItem]:
	var out: Array[MillItem] = []; for id: int in game.things: var t: MillItem = game.things[id]; if game.sim.items[id].where == "world" and MillTender.aboard(t.position): out.append(t)
	return out


func step(_dt: float) -> void:
	var s := game.sim; var t := s.tender; if not s.flags.has("dray") and MillTender.aboard(game.floats.middle()): s.flags.dray = true
	_lies(); _door.position = MillTender.AT + HATCH - Vector3(0, 0, SLIDES * _open()); var now := t.holds(s); if now == _held: return
	_held = now; _pulls(); if game.follows(): return
	# What it lets go of comes up off the floor, each its own way. What it takes hold of again comes down.
	for i in _loose_in_her():
		i.sleeping = false; if now or i.id == game.carrying: continue
		var r := func(much: float) -> float: return randf_range(-much, much)
		i.linear_velocity += Vector3(r.call(0.07), randf_range(0.10, 0.26), 0.05 + r.call(0.09)); i.angular_velocity += Vector3(r.call(0.16), r.call(0.22), r.call(0.16))


func _show() -> void: _wheel.basis = Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[MillTender.WHEEL][1])) * Basis(Vector3.BACK, -game.sim.tender.hatch * TURNS * TAU)
func turns() -> float: return game.sim.tender.hatch * TURNS


func show_as(dt: float) -> void:
	var s := game.sim; var now := s.tender.hatch; var ear := game.camera.position; var alive := s.tender.alive(s); _glint.visible = alive; _lit.visible = ear.distance_to(MillTender.AT + _her.position) < SEEN and _her.visible
	if _lit.visible: _room.shine(float(alive), lerpf(BY_PANE, 1.0, _open()))
	else: _room.leave()
	if now != _was: var n := floori(now * TURNS * 6.0); if n != _clicked: _clicked = n; game.air.at("click", _wheel.position, 0.35, 0.5, 6.0)
	if now != _was: _was = now; _show()
	# The plant ticks wherever it is, and through anything that touches it.
	_tick -= dt; if _tick > 0.0: return
	_tick = TICKS; var at := _plant(); var held := game.floats.on if game.floats.rope == MillTender.ROPE else -1.0; if held >= 0.0 and alive: at = ear + MillTender.along(held) * 1.5
	if at.distance_to(ear) < FELT: game.air.at("knock", at, 0.16 + (0.22 * held / MillTender.LONG if held >= 0.0 and alive else 0.0), 0.55, 9.0)


func _plant() -> Vector3:
	for id: int in game.things: if game.sim.items[id].kind == MillTender.PLANT: return (game.things[id] as MillItem).position
	return MillMap.MACHINES.dray.at + _her.position
