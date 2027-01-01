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
## Her lamps hang low over bare steel: how much of each is seen in it again. Any more and there is a white hole in the floor by whoever stands there.
const SHINES := 0.18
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
var _taut: MillWarp
var _cloth: MillSock
var _rail: MillWayRail
var _bars: StaticBody3D
var _across: StaticBody3D
var _off := false
var _teeth := 0
var _full := false
var _near := false
## The sill her cloth is made fast to, how far it goes, and where what hangs over the lock's door hangs.
const SILL := -3.0
const REACHES := 8.24
const HANGS := 21.42
## The rails along her sides: which side, and from where to where. tools/blender/dray.py draws them.
const RAILS: Array[Vector3] = [Vector3(1, -5.6, 3.9), Vector3(-1, -5.6, -1.75)]


static func fitted() -> Fitted: return Fitted.new(ROOM)


func setup(g: MillGame) -> void:
	game = g; add_child(_her); add_child(_slack); _was = g.sim.tender.hatch; _held = g.sim.tender.holds(g.sim); var at := MillTender.AT; var hall := g.view.hall
	_room = hall.fitted.DrayInside; for n: String in ["DrayHull", "DrayInside"]: MillSolid.like(_on_her(_put(n, at)))
	for n in WITHIN + ["DrayEnds"] as Array[String]: _on_her(_put(n, at))
	for r: Vector3 in RAILS: MillSolid.box(_her, Vector3(0.75, 2.2, r.z - r.y + 0.1), at + Vector3(r.x * 2.91, 1.1, (r.y + r.z) / 2)).collision_layer = MillSolid.LEGS
	_lit.position = at; _her.add_child(_lit); _room.light_up(_lit, MillTender.INSIDE, at, 6.0)
	for l: Node in _lit.get_children(): if l is AreaLight3D: (l as Light3D).light_specular = SHINES
	_door.sync_to_physics = false; _door.collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.18, 2.48, 1.92); c.shape = s; c.position.y = 1.15; _door.add_child(c); _her.add_child(_door); for n: String in ["DrayHatch", "DrayLeaf"]: _put(n, Vector3.ZERO).reparent(_door, false)
	var stand: Vector3 = MillLock.WHEELS[MillTender.WHEEL][0]; var yaw: float = MillLock.WHEELS[MillTender.WHEEL][1]; MillSolid.like(_on_her(_put("HatchBoss", stand, yaw)))
	_wheel = Node3D.new(); _wheel.position = MillLock.grip(MillTender.WHEEL); _her.add_child(_wheel); var rim := MillRock.dress(_put("Wheel", Vector3.ZERO, 0.0, true)); rim.reparent(_wheel, false); rim.position.z = -0.03
	MillSolid.like(MillRock.dress(_put("Bollard", Vector3(MillTender.FROM.x, 0, MillTender.FROM.z)))); _line(); _glow(); _weights(); _show(); _run_out()


func _on_her(m: MeshInstance3D) -> MeshInstance3D: m.reparent(_her, false); return m
func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw, moves); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


# --- the line ---------------------------------------------------------------------------------------

func _line() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 61; _lay.shader = preload("res://mill/rope.gdshader"); _round(_along(0.0, MillTender.LONG, 0.10), func(a: float, t: float, _k: int) -> float: return CORE + _bulge(a, t), _flat, _lay, 0.0)
	# What is left of its skin, in torn lengths, with the bare lay of it between: least toward the middle, where it has worked the most.
	_beads(); _eye(r)
	for s in MillWarp.skins(): _torn(s.x, s.y)


static func _flat(_a: float, _k: int) -> float: return 0.0


static func bead() -> CylinderMesh:
	var skin := StandardMaterial3D.new(); skin.albedo_color = Color(0.30, 0.295, 0.27); skin.roughness = 0.9; skin.emission_enabled = true; skin.emission = Color(0.80, 0.86, 0.90); skin.emission_energy_multiplier = 0.022
	var c := CylinderMesh.new(); c.top_radius = SKIN + 0.012; c.bottom_radius = SKIN + 0.012; c.height = 0.15; c.radial_segments = 28; c.rings = 0; c.material = skin; return c


func _beads() -> void:
	var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = bead(); many.instance_count = int(MillTender.LONG / BEADS)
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
func _round(path: Array[Vector3], thick: Callable, shift: Callable, skin: Material, from: float) -> void: _slack.add_child(round_(path, thick, shift, skin, from))


static func round_(path: Array[Vector3], thick: Callable, shift: Callable, skin: Material, from: float) -> MeshInstance3D:
	var round_ := 24; var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(0); var gone := from; var x := Vector3.ZERO
	for k in path.size():
		var d := (path[mini(k + 1, path.size() - 1)] - path[maxi(k - 1, 0)]).normalized(); x = (d.cross(Vector3.UP if absf(d.y) < 0.99 else Vector3.RIGHT) if k == 0 else x - d * x.dot(d)).normalized(); var y := x.cross(d); if k > 0: gone += path[k].distance_to(path[k - 1])
		for j in round_ + 1:
			var a := TAU * j / round_; var out := x * cos(a) + y * sin(a); s.set_uv(Vector2(float(j) / round_, gone)); s.set_normal(out); s.set_tangent(Plane(y * cos(a) - x * sin(a), -1.0)); s.add_vertex(path[k] + d * (shift.call(a, k) as float) + out * (thick.call(a, gone, k) as float))
	for k in path.size() - 1: for j in round_: var a := k * (round_ + 1) + j; var b := a + 1; var up := round_ + 1; for n: int in [a, b, a + up, b, b + up, a + up]: s.add_index(n)
	var m := MeshInstance3D.new(); m.mesh = s.commit(); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; return m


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

## What goes out from her sill to the lock, and what hangs over the lock's door: MillSock. Nobody goes through either but people. And her line, drawn in.
func _run_out() -> void:
	_taut = MillWarp.new(); _taut.visible = false; add_child(_taut); _cloth = MillSock.new(Vector3(MillTender.SIDE.x + SILL, 0, MillPorch.AT.z), Vector3(HANGS, 0, MillPorch.AT.z)); add_child(_cloth); _rail = MillWayRail.new(game.rock.by_the_lock())
	_her.add_child(_cloth.look.put("Haul", MillTender.AT + MillTender.CLEAT)); _bars = MillSolid.box(self, Vector3(0.10, 2.5, 2.3), Vector3(HANGS, 1.25, MillPorch.AT.z)); _across = MillSolid.box(self, Vector3(REACHES - 0.4, 2.8, 2.5), Vector3(MillTender.SIDE.x + SILL - REACHES * 0.5, 1.25, MillPorch.AT.z)); for b: StaticBody3D in [_bars, _across]: b.collision_layer = 0


## Where she is as far as anybody sees, and everything that goes with that.
func _lies(dt: float) -> void:
	var f := game.sim.forty; var off := not f.moored(); var gone := f.phase >= MillForty.GOES; if not off and not _off: return
	if off and not _off and not game.follows(): _put_ashore()
	if _rail.lies(MillWayRail.how_far(f.berth)): game.air.at("click", MillPorch.AT + Vector3(13.0, 0.3, -0.5), 0.6, 0.35, 20.0)
	_off = off; _her.position = MillTender.lies(f.berth) - MillTender.AT; _her.visible = not gone; _slack.visible = not off; _aboard_pull.monitoring = not off
	_her.process_mode = Node.PROCESS_MODE_DISABLED if gone else Node.PROCESS_MODE_INHERIT; var seat: StaticBody3D = game.view.bodies.dray; (seat.get_parent() as Node3D).visible = not off; seat.collision_layer = 0 if off else 1; (game.view.levers.dray as Node3D).visible = not off
	var plant := game.sim.in_place(MillTender.seat("dray")); if game.things.has(plant): (game.things[plant] as Node3D).visible = not off
	# Her line comes in through the ring under her hatch, and goes out behind her. Once she has gone it lies where she let go of it.
	_taut.visible = off; _taut.lies(MillTender.lies(MillForty.OFF if gone else f.berth) + MillTender.CLEAT, smoothstep(0.0, 25.0, f.since) if gone else 0.0, dt); _rail.crossed(_taut.through(_rail.out()) if off else Vector3.INF)
	_cloth.position.x = MillTender.lies(f.berth).x + SILL; _cloth.position.y = MillTender.lies(f.berth).y; _cloth.visible = off and not gone; _cloth.hang(f.cloth > 0.6); _cloth.lies(f.cloth); _cloth.show_as(f, game.forty.folk.filter(func(p: MillPeople) -> bool: return p.visible).map(func(p: MillPeople) -> Vector3: return p.position), dt)
	_bars.collision_layer = 1 if f.cloth > 0.3 else 0; _across.collision_layer = 1 if f.cloth >= 1.0 else 0; _sounds(f)
	var near := f.berth >= 1.0; if near != _near: _near = near; game.air.at("thump", MillPorch.AT + Vector3(6.0, 1.2, 0), 1.1, 0.42, 60.0); game.air.tremor = maxf(game.air.tremor, 0.22)


## Another like her, to be seen from far off: her middle where that is put.
func like_her() -> Node3D:
	var out := Node3D.new(); for n: String in ["DrayHull", "DrayEnds", "DrayHatch"]: var m := _put(n, HATCH if n == "DrayHatch" else Vector3.ZERO); m.reparent(out, false)
	var lamp := _glint.duplicate() as MeshInstance3D; lamp.position = PANE; lamp.visible = true; lamp.visibility_range_begin = 0.0; out.add_child(lamp); MillSock.folded(out, Vector3(SILL, 0, HATCH.z)); return out


## Her lattice, tooth by tooth, all the way out or in; and the cloth, when there is air in it.
func _sounds(f: MillForty) -> void:
	var at := MillPorch.AT + Vector3(11.0, 1.3, 0); var n := int(f.cloth / MillSock.OUT_BY * 26.0) if f.cloth < MillSock.OUT_BY else 26
	if n != _teeth: _teeth = n; game.air.at("click", at, 0.7, 0.42, 26.0)
	var full := f.cloth > (MillSock.AIR.x + MillSock.AIR.y) * 0.5; if full != _full: _full = full; game.air.at("thump" if full else "breath", at, 0.9, 1.5 if full else 0.7, 40.0)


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


func step(dt: float) -> void:
	var s := game.sim; var t := s.tender; if not s.flags.has("dray") and MillTender.aboard(game.floats.middle()): s.flags.dray = true
	_lies(dt); _door.position = MillTender.AT + HATCH - Vector3(0, 0, SLIDES * _open()); var now := t.holds(s); if now == _held: return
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
