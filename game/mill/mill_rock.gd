class_name MillRock
extends Node3D
## Outside: the rock the ship is cutting, the others adrift beyond it, the hull as it looks from out there, the deck that runs
## along it and the port that leads to it. What a rock is made of is MillGround's business, and where each lies is MillBelt's.

## How far out the ship still hears its droids: past this one is lost and wakes where it last stood.
const HEARS := AABB(Vector3(-22, -13, -14), Vector3(84, 62, 146))
const SPAN := 8.0
const OUT_X := 21.7
## The bays of hull that have the deck along them, and which of its lengths each is. Out of one, most has been cut away.
const DECK := {1: "Apron0", 2: "Apron1", 3: "Apron0", 4: "Apron2", 5: "Apron1", 6: "Apron0", 7: "Apron2", 8: "Apron0", 9: "Apron1", 10: "ApronCut", 11: "Apron1", 12: "Apron0", 13: "Apron2", 14: "ApronDoor"}
## The bay the crew's lock comes out of, and the last that is more than a picture.
const LOCK := 14
const NEAR := 16
const PORT_AT := Vector3(20.55, 1.62, MillGround.PORT)
const HEARD := 26.0
## How far the lance reaches.
const REACHES := 320.0
## What the sun never reaches, being in the ship's own shadow: it is told so, since a shadow this close to what casts it leaks.
const SHADE := 1 << 10
## The rocks have a sun of their own, on this layer: the same one, but from a little further along the ship, so that they show a
## dark side. The ship stands between the sun and whoever looks, so the two are never seen together.
const ADRIFT := 1 << 11
const SIDELONG := Vector3(0.22, -0.50, -0.84)
## How coarsely a rock is worked out that is only to be looked at.
const COARSE := 2.0
const SMALL := 340
## Which of her paints each stuff of the plates by the deck has, as tools/blender/hullnear.py has it too, and where along her the lamps over
## them burn.
const PAINTED := {"hull": "works", "liner_dark": "door", "frame": "frame", "iron": "guts", "pipe": "pipe", "line": "ochre", "oxide": "girder", "deck": "tread_dark", "steel": "steel", "edge": "steel", "motor": "door", "rubber": "rubber", "shadow": "dark"}
const BURNS := 74.0
## Which of the bays of her side stands where, from the forward end: 3 and 4 are the plain ones. The port, the throat and the lock have their own.
const BAYS: Array[int] = [0, 2, 0, 1, 3, 0, 2, 4, 0, 3, 1, 4, 2, 3, 0, 1]
## Where in each kind of bay there is a batten with a plate for the number of its frame, and how high and how far out that is (JOINTS, TAG and
## TAG_OUT in tools/blender/rock_side.py).
const TAGS := {"HullOut0": [2.2, 4.0], "HullOut1": [4.0], "HullOut2": [-1.9, 4.0], "HullOut3": [-0.4, 1.9, 4.0], "HullOut4": [-2.0, 0.1, 4.0], "HullOutPort": [4.0]}
const TAG := Vector2(1.72, 0.4645)
## Her frames are counted from the bow, one to every two and a half metres.
const FRAME := 2.5
const BOW := -331.5
## Forward of the works she is only as high as the sides of her holds, and open over them: from here on, and that high. Each hold is so long.
const WORKS := -4.0
const GUNWALE := 3.45
const BOWS := -352.0
const PITCH := 40.94
const LIDDED: Array[int] = [0, 1, 3, 5, 6, 7]
const BROW: Array[float] = [-97.0, -85.0, -62.0, -49.0, -38.0, -15.0, -4.0, 7.0, 17.0]
const UNDER: Array[float] = [-74.0, -62.0, -38.0, -26.0, 6.5]
## Where the crew left a light burning on the first rock, as seen from the lance, off the middle of it.
const CLAIM := Vector2(0.05, 0.24)

var game: MillGame
## The one it is at, whole: `ground` holds what is drawn of it.
var body: VoxelRock
var ground: Node3D
var skin := ShaderMaterial.new()
var leaf: MeshInstance3D
## Every rock as it is seen from afar, and the fine ones: {node, body, blocks}, by number.
var _far: Array[MeshInstance3D] = []
var _fine := {}
## The next one, being worked out on another thread: which, the task, and what it has made so far.
var _next := -1
var _next_task := -1
var _next_body: VoxelRock
var _next_made: Array = []
var _next_lying: Array[Transform3D] = []
var _job_from := Vector3.ZERO
var _next_shown := 0
## One small stone, five metres to its middle, for whatever there is a lot of.
var pebble: ArrayMesh
var _adrift := Node3D.new()
var _hot := PackedVector4Array()
var _hot_next := 0
var _leaf_solid := AnimatableBody3D.new()
var _dust: GPUParticles3D
var _flicker: Array[SpotLight3D] = []
var _echo := MultiMeshInstance3D.new()
var _echo_skin := ShaderMaterial.new()
var _echo_age := 99.0
var _was_port := 0.0
## The held air at the port and in the throat: where, and how wide; and what last went through each.
const HELD: Array[Vector4] = [Vector4(21.0, 1.62, MillGround.PORT, 1.62), Vector4(21.5, 4.5, MillGround.MOUTH, 3.05)]
var _skins: Array[MeshInstance3D] = []
var _air: Array[ShaderMaterial] = []
var _stirred: Array[Vector3] = []
var _claim: Node3D
## Where the ship's lance last bit, in the hall's space.
var struck := MillIntake.MARK
## Rock the lance has cut being drawn again on other threads, so that no frame waits for it: the task, which blocks, what came of
## them, and what was left hanging.
var _job := -1
var _job_at: Array = []
var _job_made: Array = []
var _job_loose: Array[PackedInt32Array] = []
## Everything that need not be drawn from deep in the hall.
var _outside := Node3D.new()


# --- making it ------------------------------------------------------------------------------------

## Work it all out. Takes about a second, on as many threads as there are.
func setup(g: MillGame) -> void:
	game = g; add_child(_outside); skin.shader = load("res://mill/ground.gdshader"); var dir := "res://assets/textures/%s/"
	for m: String in ["diff", "nor", "arm"]: skin.set_shader_parameter(m, Pages.read(dir % "dark_rock" + m + ".jpg")); skin.set_shader_parameter("low_" + m, Pages.read(dir % "rock_ground" + m + ".jpg"))
	skin.set_shader_parameter("cracks", load(dir % "rock_boulder_cracked" + "nor.jpg")); _hot.resize(12)
	for s in 4: _stone.append(_whole(MillGround.stone(s + 3))); _felt.append((_stone[s].create_convex_shape(true, true) as ConvexPolygonShape3D).points)
	_loose = skin.duplicate(); _loose.set_shader_parameter("loose", true)
	var b := g.sim.belt; body = MillGround.make(b.here); var lie_ := MillGround.new(MillBelt.ROCKS[b.here]).stones(body); if not body.restore(g.sim.rocks.get(b.here, "")): g.sim.rocks.erase(b.here)
	var made := _all_of(body, false); ground = _hold(b.here, body); for k in made.size(): _show(ground, _spot(body, k), made[k])
	_strew(ground, b.here, body, lie_); body.dirty.clear(); g.sun.light_cull_mask &= ~(SHADE | ADRIFT); _sidelight(); _others(); _hull(); _lights(); _bits(); _echoes(); _port_leaf(); _held_air(); _claimed(); if b.going(): _ready_next(b.bound)
	elif g.sim.voyage.going(): _ready_next(b.at(g.sim.voyage.bound))
	_drift(0.0)


static func _spot(r: VoxelRock, k: int) -> Vector3i: var n := r.blocks(); return Vector3i(k % n.x, k / n.x % n.y, k / (n.x * n.y))


## The loose stones on a rock: four shapes of them, each as many times over as it is wanted. The bigger ones are solid.
var _stone: Array[ArrayMesh] = []
## What each is to the touch. The engine takes a tenth of a second over one, so it is worked out here and never on the way to a rock.
var _felt: Array[PackedVector3Array] = []
var _loose: ShaderMaterial
const SOLID := 0.34
func _strew(on: Node3D, k_: int, r: VoxelRock, every: Array[Transform3D]) -> void:
	var lying: Array = []; var all := MillPick.cleared(every, k_, game.sim.picks.deals)
	for s in _stone.size():
		var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = _stone[s]; var these: Array[Transform3D] = []; for k in range(s, all.size(), _stone.size()): if MillGround.rests(r, all[k]): these.append(all[k])
		many.instance_count = these.size(); for k in these.size(): many.set_instance_transform(k, these[k]); lying.append([many, k, these[k], s])
		var i := MultiMeshInstance3D.new(); i.multimesh = many; i.material_override = _loose; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.layers = ADRIFT; on.add_child(i)
	on.set_meta("lying", lying)


## Whatever lay where there is no ground any more goes with it.
func _sweep(at: Vector3, far: float) -> void:
	var lying: Array = ground.get_meta("lying")
	for k in range(lying.size() - 1, -1, -1):
		var e: Transform3D = lying[k][2]; if e.origin.distance_to(at) > far or MillGround.rests(body, e): continue
		(lying[k][0] as MultiMesh).set_instance_transform(lying[k][1], Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), e.origin)); lying.remove_at(k)


## Every block of a rock, as a mesh is made from.
static func _all_of(r: VoxelRock, quietly: bool) -> Array:
	var n := r.blocks(); var made: Array = []; made.resize(n.x * n.y * n.z); var each := func(k: int) -> void: var at := _spot(r, k); made[k] = r.mesh_block(at.x, at.y, at.z)
	if quietly: for k in made.size(): each.call(k)
	else: WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(each, made.size()))
	return made


## A node for a fine rock to be drawn under.
func _hold(k: int, r: VoxelRock) -> Node3D: var n := Node3D.new(); add_child(n); n.set_meta("blocks", {}); _fine[k] = {"node": n, "body": r}; return n


func _show(on: Node3D, at: Vector3i, arrays: Array) -> void:
	var blocks: Dictionary = on.get_meta("blocks")
	if arrays.is_empty(): if blocks.has(at): (blocks[at] as Node).queue_free(); blocks.erase(at)
	if arrays.is_empty(): return
	if not blocks.has(at): var m := MeshInstance3D.new(); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = ADRIFT; on.add_child(m); blocks[at] = m
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays); (blocks[at] as MeshInstance3D).mesh = mesh; _soften(blocks[at])


## How near a droid has to be for a part of the rock to be made solid, and how far off it is known to be out of reach of all of it.
const TOUCH := 9.0
const CLEAR := 60.0
## The part of the rock drawn by this has changed, or is new: it is not solid until somebody is near it.
static func _soften(m: MeshInstance3D) -> void: if m.has_meta("solid"): (m.get_meta("solid") as Node).queue_free(); m.remove_meta("solid")


## Make what somebody is about to touch solid, a part of it at a time.
func _harden() -> void:
	var who: Array[Vector3] = [game.body.position]; if game.net != null and game.net.mate.here: who.append(game.net.mate.at)
	if who.all(func(p: Vector3) -> bool: return p.x < CLEAR) or game.sim.belt.going(): return
	var blocks: Dictionary = ground.get_meta("blocks")
	for at: Vector3i in blocks:
		var m: MeshInstance3D = blocks[at]; if m.has_meta("solid"): continue
		var box := m.mesh.get_aabb().grow(TOUCH); if not who.any(func(p: Vector3) -> bool: return box.has_point(p - ground.position)): continue
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = m.mesh.create_trimesh_shape(); (c.shape as ConcavePolygonShape3D).backface_collision = true; b.add_child(c); b.collision_mask = 0; b.set_meta("rock", true); _stones_in(b, m.mesh.get_aabb()); m.add_child(b); m.set_meta("solid", b); return


## The bigger stones that lie in this part of the rock, solid with it.
func _stones_in(b: StaticBody3D, box: AABB) -> void:
	for e: Array in ground.get_meta("lying"):
		var t: Transform3D = e[2]; if t.basis.x.length() < SOLID or not box.has_point(t.origin): continue
		var c := CollisionShape3D.new(); var s := ConvexPolygonShape3D.new(); s.points = t * _felt[e[3]]; c.shape = s; b.add_child(c)


## Which way is out of the rock at a place on it.
func out_of(p: Vector3) -> Vector3:
	var q := p - ground.position; var d := func(v: Vector3) -> float: return body.depth_at(q - v) - body.depth_at(q + v)
	var n := Vector3(d.call(Vector3.RIGHT * 0.6), d.call(Vector3.UP * 0.6), d.call(Vector3.BACK * 0.6)); return n.normalized() if n.length_squared() > 1e-6 else Vector3.UP


## Has the rock been made solid here?
func solid_at(p: Vector3) -> bool: var blocks: Dictionary = ground.get_meta("blocks"); return blocks.values().any(func(m: MeshInstance3D) -> bool: return m.has_meta("solid") and m.mesh.get_aabb().grow(0.05).has_point(p - ground.position))


## How a small thing so many metres across lies at a place on the rock: where it touches, and which way is up from there.
func lie(p: Vector3, wide: float) -> Array[Vector3]:
	var out := out_of(p); var x := out.cross(Vector3.RIGHT if absf(out.x) < 0.7 else Vector3.UP).normalized(); var y := out.cross(x); var on: Array[Vector3] = []
	for t: Vector3 in [x, -x, y, -y]:
		# As it is drawn, where it is solid; as it is known to be, where nobody has come near it yet.
		var from := p + out * 0.8 + t * wide * 0.5; var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from - out * 1.8, 1)); if hit: on.append(hit.position); continue
		var far := body.raycast(from - ground.position, -out, 1.8); if far < 0.0 or far >= 1.8: return [p, out]
		on.append(from - out * far)
	var up := (on[0] - on[1]).cross(on[2] - on[3]).normalized(); if up.dot(out) < 0.0: up = -up
	return [(on[0] + on[1] + on[2] + on[3]) * 0.25, up]


## Is there rock at this place, within a hand's breadth or so?
func touches(p: Vector3) -> bool: return absf(body.depth_at(p - ground.position)) < 1.2


static func _whole(r: VoxelRock) -> ArrayMesh:
	var mesh := ArrayMesh.new(); for a: Array in _all_of(r, false): if not a.is_empty(): mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return mesh


## The rest of the belt: those it can go to, the many it cannot, and the small stuff between.
func _others() -> void:
	add_child(_adrift); var few: Array[ArrayMesh] = []
	for k in MillBelt.ROCKS.size():
		var m := _adrift_one(_whole(MillGround.make(k, COARSE))); _far.append(m)
		if k < MillBelt.SHOAL: few.append(m.mesh)
		else: m.reparent(self, false)
	var rng := RandomNumberGenerator.new(); rng.seed = 77
	# Too far to come any nearer for all that the ship can do.
	for k in 26:
		var far := 420.0 + 2400.0 * pow(rng.randf(), 1.4); var m := _adrift_one(few[k % few.size()]); var at := Vector3(far * rng.randf_range(0.55, 1.0), rng.randfn(0.02, 0.20) * far, far * rng.randf_range(-1.25, 1.25))
		m.transform = Transform3D(Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU).scaled(Vector3.ONE * (0.15 + 1.5 * pow(rng.randf(), 3.5)) * (1.0 + far / 1100.0)), at); m.set_meta("at", at); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var stone := MillGround.new({"seed": 31, "size": 5.0, "copper": 0.0, "rich": 0.0, "ice": 0.0}); var small := VoxelRock.blank(Vector3i(15, 15, 15), 1.0); for z in 15: for y in 15: for x in 15: small.depth.append(stone.depth(Vector3(x - 7, y - 7, z - 7)))
	small.ore.resize(small.count()); small.lone(); var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; pebble = _whole(small); pebble.surface_set_material(0, skin); many.mesh = pebble; many.instance_count = SMALL; var n := 0
	while n < SMALL:
		var at := Vector3(rng.randf_range(-60, 260), rng.randfn(0.0, 42.0), rng.randf_range(-1100, 1100)); if MillBelt.ROCKS.any(func(o: Dictionary) -> bool: return at.distance_to(o.at) < o.size * 1.2): continue
		many.set_instance_transform(n, Transform3D(Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU).scaled(Vector3.ONE * (0.02 + 0.30 * pow(rng.randf(), 5.0))), at)); n += 1
	var i := MultiMeshInstance3D.new(); i.multimesh = many; i.material_override = skin; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.layers = ADRIFT; i.name = "Small"; _adrift.add_child(i)


## How closely the sun's shadows are drawn out there: in four steps from the eye outward, or, where the machine is slow, in two.
var _side: DirectionalLight3D
func shade_finely(yes: bool) -> void:
	if _side == null: return
	_side.shadow_blur = 1.9 if yes else 0.7


## In the lee of something the sun comes another way, and little of it: how much, against what there is of it anywhere else, and which way it goes.
var _side_full := 0.0
func in_lee(much: float, down: Vector3) -> void: _side.light_energy = _side_full * much; _side.basis = Basis.looking_at(down, Vector3.RIGHT)
func in_the_open() -> void: _side.light_energy = _side_full; _side.basis = Basis.looking_at(SIDELONG.normalized())


## Its shadows are drawn with one edge everywhere: given a width, as the real sun has, Godot frays every shadow this near into teeth.
func _sidelight() -> void:
	var l := DirectionalLight3D.new(); l.basis = Basis.looking_at(SIDELONG.normalized()); l.light_color = game.sun.light_color; _side_full = game.sun.light_energy * 2.1; l.light_energy = _side_full; l.light_cull_mask = ADRIFT; l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; l.light_volumetric_fog_energy = 0.0
	l.shadow_enabled = true; l.shadow_caster_mask = ADRIFT; _side = l; shade_finely(true); l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; l.directional_shadow_split_1 = 0.012; l.directional_shadow_split_2 = 0.05; l.directional_shadow_split_3 = 0.2; l.directional_shadow_max_distance = 420.0; l.directional_shadow_fade_start = 0.9; l.shadow_bias = 0.03; l.shadow_normal_bias = 2.0; add_child(l)


func _adrift_one(mesh: ArrayMesh) -> MeshInstance3D: var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = ADRIFT; _adrift.add_child(m); return m


## Work out the next rock while the ship is on its way. Seen from so far off nobody can tell when the fine one takes over.
func _ready_next(k: int) -> void:
	_drop_next(); _next = k; _next_shown = 0; _next_made = []; var kept: String = game.sim.rocks.get(k, "")
	_next_task = WorkerThreadPool.add_task(func() -> void: var r := MillGround.make(k, MillGround.CELL, true); _next_lying = MillGround.new(MillBelt.ROCKS[k]).stones(r); r.restore(kept); r.dirty.clear(); _next_made = _all_of(r, true); _next_body = r)


func _drop_next() -> void:
	if _next_task >= 0: WorkerThreadPool.wait_for_task_completion(_next_task); _next_task = -1
	_next = -1


## A few blocks of it a frame, once it is worked out.
func _bring_next(all := false) -> void:
	if _next < 0: return
	if _next_task >= 0:
		if not all and not WorkerThreadPool.is_task_completed(_next_task): return
		WorkerThreadPool.wait_for_task_completion(_next_task); _next_task = -1
		# Not the one that is still drawn as hers: on a guest's machine, word of where she lies can come before she is put there.
		for k: int in _fine.keys(): if k != game.sim.belt.here and _fine[k].node != ground: (_fine[k].node as Node).queue_free(); _fine.erase(k)
		_hold(_next, _next_body).visible = false; _strew(_fine[_next].node, _next, _next_body, _next_lying); _drift(0.0)
	var on: Node3D = _fine[_next].node; var till := _next_made.size() if all else mini(_next_shown + 12, _next_made.size())
	for k in range(_next_shown, till): _show(on, _spot(_next_body, k), _next_made[k])
	_next_shown = till; if till == _next_made.size(): on.visible = true; _next_made = []; _next = -1


## Let go of this rock and make for another. Why not, or nothing.
func go(k: int) -> String:
	game.keep(); var no := game.sim.cast_off(k)
	if no != "": return no
	_finish(); _ready_next(k); game.leave_behind(); return ""


## The ship is on its way there, by somebody else's word.
func follow_to(k: int) -> void: _finish(); _ready_next(k)
## She makes for another place, and whatever lies there.
func sails() -> void: keep(); var k := game.sim.belt.at(game.sim.voyage.bound); if not _fine.has(k): follow_to(k)


## It has come to rest by a rock.
func arrived() -> void:
	# Over a bad line, word of coming can overtake word of having set out.
	if _next != game.sim.belt.here and not _fine.has(game.sim.belt.here): _finish(); _ready_next(game.sim.belt.here)
	_bring_next(true); body = _fine[game.sim.belt.here].body; ground = _fine[game.sim.belt.here].node; _hot.fill(Vector4.ZERO); _echo.reparent(ground, false); struck = MillIntake.SEAT + game.sim.intake.way() * MillBelt.GAP


## Where a rock is just now, and how it lies.
func lies(k: int) -> Transform3D: return _far[k].transform


## Everything adrift where it is now. A rock the ship is beside lies still; the others turn a little, the farther the more.
func _drift(clock: float) -> void:
	var b := game.sim.belt
	for k in _far.size():
		var at := b.middle(k); var off := b.away(k).length() if k >= MillBelt.SHOAL else b.ship.distance_to(MillBelt.berth(k)); var turn := Basis(Vector3(sin(k * 2.1), cos(k * 1.3), sin(k * 0.7)).normalized(), (off * 0.0035 + sin(clock * 0.011 + k) * 0.6 * smoothstep(20.0, 160.0, off))); _far[k].transform = Transform3D(turn, at); var fine: Node3D = _fine[k].node if _fine.has(k) else null
		if fine != null: fine.transform = _far[k].transform
		_far[k].visible = (fine == null or not fine.visible) and b.away(k).length() < MillVoyage.SEEN
	if _claim != null: _claim.transform = _far[0].transform * Transform3D(Basis.IDENTITY, _claim.get_meta("at")); (_claim.get_node("Bulb") as Node3D).visible = fmod(clock, 2.6) < 0.35
	_adrift.visible = b.off.length() < 6000.0; (_adrift.get_node("Small") as Node3D).position = b.off - b.ship
	for m in _adrift.get_children(): if m.has_meta("at"): (m as Node3D).position = (m.get_meta("at") as Vector3) - b.ship * 0.9 + b.off


func _set_out(name: String, at: Vector3, yaw := 0.0, solid := false) -> MeshInstance3D:
	var m := game.view.hall.put(name, at, yaw); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = SHADE; m.reparent(_outside, false)
	if solid: var s := MillSolid.like(m); s.collision_layer = 1
	return m


## The ship from out here. Close to, her side behind the deck is made of finer plate than the rest of her; from further off she is all one.
const CLOSE := 55.0
const SIDE := AABB(Vector3(OUT_X - 1.0, -6, SPAN), Vector3(6, 26, 14 * SPAN))
var ship: Harrow
var _near := Node3D.new()
var _by_lock: MeshInstance3D
## What the near plates are painted with, theirs alone, and the lamps over them.
var _own := {}
var _brow: Array[SpotLight3D] = []
var _here := 1.0


func _hull() -> void:
	ship = Harrow.new(game.sim.on.commons); ship.position = MillYards.SHIP; ship.visible = false; add_child(ship); ship.bare_deck(); _outside.add_child(_near)
	for k in NEAR:
		var z := (k + 0.5) * SPAN; var what := "HullOut%d" % BAYS[k]; if k == 2: what = "HullOutPort"
		elif k == 5: what = "HullOutMouth"
		elif k == LOCK: what = "HullOutLock"
		var hall := game.view.hall; if k == 5: hall.group = "m_intake"; hall._of(hall.group).on = true
		var m := _set_out(what, Vector3(OUT_X, 0, z), 90, true); hall.group = ""; m.reparent(_near, false)
		# Past both ends of the deck she is as she is from far off, but as solid as she was.
		if k == 0 or k == NEAR - 1: m.visible = false
		else: for x: float in TAGS.get(what, []): _numbered(z - x)
	# Solid behind the plates, but for the three ways through. The crew's is cut wider than the way itself: its edge ends behind the ring round it.
	var way := MillPorch.AT.z; var clear := 0.08; var half := MillPorch.WIDE * 0.5 + clear; var top := MillPorch.TALL + clear
	for r: Array in [[-420.0, WORKS, -60.0, GUNWALE], [WORKS, 18.4, -60.0, 78.0], [21.6, 40.6, -60.0, 78.0], [47.4, way - half, -60.0, 78.0], [way + half, 500.0, -60.0, 78.0], [way - half, way + half, top, 78.0], [way - half, way + half, -60.0, -0.05], [18.4, 21.6, 3.2, 78.0], [18.4, 21.6, -60.0, -0.05], [40.6, 47.4, 7.8, 78.0], [40.6, 47.4, -60.0, 1.2]]: _backing(AABB(Vector3(OUT_X - 0.25, r[2], r[0]), Vector3(0.7, r[3] - r[2], r[1] - r[0])))
	_holds()
	# The deck the crew worked from, out along her side.
	for k: int in DECK: for part: String in (["ApronCutA", "ApronCutB"] if DECK[k] == "ApronCut" else [DECK[k]]): _by_lock = _set_out(part, Vector3(OUT_X, 0, (k + 0.5) * SPAN), 90, true); _by_lock.reparent(_near, false)
	_grates()
	for k: int in [DECK.keys().min(), DECK.keys().max() + 1]: _set_out("ApronEnd", Vector3(OUT_X, 0, k * SPAN), 90, true).reparent(_near, false)
	_like_her()
	# The lamps under her brow that still burn. On herself they are painted; these are for the near plates, and for what is bolted to the deck.
	for z: float in BROW: _brow.append(_burns(Vector3(47.8, 27.0, z), Vector3(43.5, 9.0, z + 1.5), BURNS, 26.0, 56.0, 1.5, _outside))
	# And those under the deck, on what hangs below it.
	for z: float in UNDER: _burns(Vector3(50.6, 7.6, z), Vector3(44.2, -4.0, z), 127.0, 14.0, 60.0, 2.0, _near)


## The length of deck that has the crew's lock behind it.
func by_the_lock() -> MeshInstance3D: return _by_lock


## The number of the frame behind a batten, on its plate. It is read from the deck and nowhere else.
func _numbered(z: float) -> void:
	var l := game.view.hall._painted("FR %d" % roundi((z - BOW) / FRAME), Vector3(OUT_X + TAG.y, TAG.x, z), 90.0, 0.15); l.modulate = Color(0.035, 0.034, 0.032, 0.86); l.layers = SHADE; l.visibility_range_end = 45.0; l.reparent(_near, false)


## The gratings in the deck. Over those by one's feet there are bars to look down between; from further off a bar is thinner than a point of the
## screen, and all of them together are one sheet that a shader draws them on. They lie in the middle row, between
## the plates (tools/blender/rock_side.py). Of what the torch left only one is whole.
const PANEL := SPAN / 4.0
const BARS_SEEN := 3.2
func _grates() -> void:
	var sheet := ShaderMaterial.new(); sheet.shader = load("res://kit/grating.gdshader"); sheet.set_shader_parameter("steel", (Harrow.PAINTS.steel[0] as Color).linear_to_srgb()); sheet.set_shader_parameter("dark", Color(0.024, 0.0235, 0.022).linear_to_srgb()); sheet.set_shader_parameter("grime", Hall._dirt())
	for bay: int in DECK:
		var mid := (bay + 0.5) * SPAN; var cut: bool = DECK[bay] == "ApronCut"
		for k: int in ([3] if cut else range(4)):
			var x := (k + 0.5) * PANEL - SPAN * 0.5
			var bars := _set_out("GrateBars0", Vector3(OUT_X, 0, mid - x), 90); bars.visibility_range_end = BARS_SEEN; bars.visibility_range_end_margin = 0.2; bars.reparent(_near, false)
			var one := _set_out("GrateSheet0", Vector3(OUT_X, 0, mid - x), 90); one.visibility_range_begin = BARS_SEEN; one.visibility_range_begin_margin = 0.2; one.reparent(_near, false); one.set_surface_override_material(0, sheet)
		# What feet and dropped things rest on is the tops of the bars, whichever of the two is drawn.
		var long := PANEL if cut else SPAN; var b := MillSolid.box(_near, Vector3(GRATED.y - GRATED.x, 0.03, long), Vector3(OUT_X + (GRATED.x + GRATED.y) * 0.5, -0.0276, mid - (SPAN * 0.5 - long * 0.5))); b.collision_layer = 1
const GRATED := Vector2(2.61, 5.63)


## One of her own lamps, for what stands in her shade: from here to there, in her space.
func _burns(at: Vector3, to: Vector3, strong: float, reach: float, wide: float, thins: float, on: Node3D) -> SpotLight3D:
	var l := SpotLight3D.new(); l.light_color = Color(1.0, 0.80, 0.56).linear_to_srgb(); l.light_energy = strong; l.spot_range = reach; l.spot_angle = wide; l.spot_attenuation = thins; l.light_cull_mask = SHADE; l.light_volumetric_fog_energy = 0.0
	on.add_child(l); l.look_at_from_position(MillYards.SHIP + at, MillYards.SHIP + to); return l


## The plates by the deck wear her own paint, and no rust: nothing out here has ever stood in air.
func _like_her() -> void: for m: MeshInstance3D in _near.find_children("*", "MeshInstance3D", true, false): dress(m, _own)


## So does whatever is bolted to the deck, but that is there however far off one is. `worn`: the skins made so far.
static var _bolted := {}
static func dress(m: MeshInstance3D, worn := _bolted) -> MeshInstance3D:
	for k in m.mesh.get_surface_count():
		var was := m.get_active_material(k) as ShaderMaterial; var from := m.mesh.surface_get_material(k); var stuff := from.resource_name if from else ""; var what := "%s/%d" % [stuff, was.get_instance_id() if was else 0]
		if was == null or was.shader.resource_path != "res://kit/plate.gdshader": continue
		if not worn.has(what):
			var s: ShaderMaterial = was.duplicate(); s.shader = load("res://kit/plate_outside.gdshader"); s.set_shader_parameter("aired", 0.0); s.set_shader_parameter("filth", 0.0); worn[what] = s
			if PAINTED.has(stuff):
				var hers: Array = Harrow.PAINTS[PAINTED[stuff]]; s.set_shader_parameter("paint", (hers[0] as Color).linear_to_srgb()); s.set_shader_parameter("gloss", hers[1])
				if stuff != "iron": s.set_shader_parameter("metal", hers[2])
				if stuff == "shadow": s.set_shader_parameter("chips", -1.0); s.set_shader_parameter("dirt", 0.0)  # nothing shows through what is only dark
		m.set_surface_override_material(k, worn[what])
	return m


## The top of her forward of the works: her holds with the lids that are on them, and the slope that goes up from there.
func _holds() -> void:
	var from := BOWS + 20.5; var mid := -1.0; MillSolid.box(_outside, Vector3(44.0, 1.0, WORKS - BOWS), Vector3(mid, GUNWALE - 0.5, (WORKS + BOWS) * 0.5))
	for k in LIDDED: MillSolid.box(_outside, Vector3(42.0, 2.6, PITCH - 2.0), Vector3(mid, GUNWALE + 1.0, from + (k + 0.5) * PITCH))
	var c := ConvexPolygonShape3D.new(); var at := PackedVector3Array(); for x: float in [mid - 15.0, mid + 15.0]: for q: Vector2 in [Vector2(3, WORKS), Vector2(28, WORKS), Vector2(7.5, WORKS - 21.0), Vector2(3, WORKS - 24.0)]: at.append(Vector3(x, q.x, q.y))
	c.points = at; var b := StaticBody3D.new(); var s := CollisionShape3D.new(); s.shape = c; b.add_child(s); b.collision_mask = 0; _outside.add_child(b)
	MillSolid.box(_outside, Vector3(42.0, 30.0, 0.6), Vector3(mid, 18.0, WORKS + 0.3))


## Solid out to the face of the plates, and dark behind them, where no sun comes between. What is seen of it ends short of the hull line:
## the plates begin there.
## They go far up past her gunwale, where nothing is to be seen: nobody gets over her, but the sun does.
var unseen: Array[RID] = []
func _backing(box: AABB) -> void:
	unseen.append(MillSolid.box(_outside, box.size, box.get_center()).get_rid()); var seen := box.intersection(SIDE); if not seen.has_volume(): return
	var m := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = Vector3(0.24, seen.size.y, seen.size.z); m.mesh = x; m.position = Vector3(OUT_X - 0.13, seen.get_center().y, seen.get_center().z); m.material_override = Hall.paint("iron", false, 0.6); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED; _near.add_child(m)


func _show_ship(eye: Vector3) -> void:
	ship.visible = eye.x > OUT_X - 1.7 or eye.y > 40.0 or over_holds(eye)
	var close := smoothstep(CLOSE, CLOSE - 10.0, eye.distance_to(eye.clamp(SIDE.position, SIDE.end))) if ship.visible else 1.0
	if close != _here:
		_here = close; _near.visible = close > 0.0
		for s: ShaderMaterial in _own.values(): s.set_shader_parameter("here", close)
	if ship.visible: ship.make_room(close); ship.lit(game.sim.on.commons)


## Lamps somebody left burning along the deck on cells of their own, and the floods up the hull, those that still burn.
func _lights() -> void:
	for r: Array in [[Vector3(26.4, 0, 15.6), Vector3(23.0, 0.6, 20.6), 10.0, 46.0], [Vector3(26.6, 0, 37.4), Vector3(22.2, 4.6, 44.0), 12.0, 40.0], [Vector3(26.2, 0, 53.4), Vector3(22.4, 1.6, 48.4), 7.0, 46.0]]:
		var at: Vector3 = r[0]; var to: Vector3 = r[1]; var yaw := rad_to_deg(atan2(to.x - at.x, to.z - at.z)); _set_out("Rig", at, yaw, true); var l := SpotLight3D.new(); l.light_color = Color(1.0, 0.86, 0.66); l.light_energy = r[2]; l.spot_range = 22.0; l.spot_angle = r[3]; l.spot_attenuation = 1.0; l.spot_angle_attenuation = 1.2; l.shadow_blur = Hall.SOFT; l.shadow_enabled = true; l.shadow_normal_bias = 3.0; l.light_volumetric_fog_energy = 0.8
		add_child(l); l.look_at_from_position(at + Vector3(0, 1.7, 0) + (to - at).normalized() * 0.5, to); _flicker.append(l)
	_wash(Vector3(26.6, 0.4, 11.0), Vector3(22.5, 13.0, 19.0), Color(1.0, 0.80, 0.58), 16.0, 34.0, 50.0, 0.6); _wash(Vector3(26.8, 0.4, 55.0), Vector3(22.4, 15.0, 50.0), Color(0.72, 0.86, 1.0), 14.0, 38.0, 50.0, 0.6); _wash(Vector3(27.4, 17.0, 33.0), Vector3(23.6, 2.0, 30.0), Color(0.80, 0.90, 1.0), 16.0, 30.0, 50.0, 0.6)
	# Over the crew's lock two burn yet, on a cell of their own: from the port they are one speck, a long way along.
	for s: float in [-1.0, 1.0]: var l := SpotLight3D.new(); l.light_color = Color(1.0, 0.70, 0.38); l.light_energy = 4.0; l.spot_range = 13.0; l.spot_angle = 58.0; l.spot_attenuation = 1.1; l.shadow_enabled = s > 0.0; l.light_volumetric_fog_energy = 0.4; _outside.add_child(l); l.look_at_from_position(Vector3(OUT_X + 0.72, 3.12, MillPorch.AT.z + s * 0.86), Vector3(OUT_X + 2.6, 0.0, MillPorch.AT.z + s * 1.6))
	_wash(Vector3(27.0, 0.4, 91.5), Vector3(22.4, 1.0, 84.0), Color(0.78, 0.88, 1.0), 9.0, 30.0, 52.0, 0.4)


func _wash(at: Vector3, to: Vector3, col: Color, energy: float, reach: float, wide: float, fog: float) -> void:
	var l := SpotLight3D.new(); l.light_color = col; l.light_energy = energy; l.spot_range = reach; l.spot_angle = wide; l.spot_attenuation = 0.8; l.shadow_blur = Hall.SOFT; l.shadow_enabled = true; l.light_volumetric_fog_energy = fog; _outside.add_child(l)
	# In the shadow of a cold lamp only the warm ones are left, and it would look like a brown stain.
	# But so thin a shadow lets light through her side as well: it may fall on nothing but what is out of doors.
	if col.b > col.r: l.shadow_opacity = 0.45; l.light_cull_mask = SHADE
	l.look_at_from_position(at, to)


## The hall's air stops at both ways out, and nothing is there to be seen stopping it but its rim.
func _held_air() -> void:
	for k in 2:
		var d := QuadMesh.new(); d.size = Vector2.ONE * 2.0 * HELD[k].w; var m := ShaderMaterial.new(); m.shader = load("res://kit/held.gdshader"); m.set_shader_parameter("radius", HELD[k].w); d.material = m; _air.append(m); _stirred.append(Vector3.ZERO)
		var i := MeshInstance3D.new(); i.mesh = d; i.position = Vector3(HELD[k].x, HELD[k].y, HELD[k].z); i.rotation.y = PI / 2; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(i); _skins.append(i)


## Something has come through the throat's.
var _hits := PackedVector4Array([Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO])
var _hit := 0
func stir(at: Vector2) -> void: _hits[_hit] = Vector4(at.x, at.y, 0.0, randf_range(0.5, 1.0)); _hit = (_hit + 1) % _hits.size()


func _breathe(dt: float) -> void:
	_skins[0].visible = game.sim.port > 0.05
	var p := _skins[0].to_local(game.body.position + Vector3(0, 0.8, 0)); var near := clampf(1.0 - absf(p.z) / 0.9, 0.0, 1.0) if Vector2(p.x, p.y).length() < HELD[0].w else 0.0; if near > _stirred[0].z: _stirred[0] = Vector3(p.x, p.y, near)
	for k in _hits.size(): _hits[k].z += dt
	_air[1].set_shader_parameter("hits", _hits)
	for k in 2: _air[k].set_shader_parameter("through", _stirred[k]); _stirred[k].z = move_toward(_stirred[k].z, 0.0, dt * 0.8)


## Whoever claimed the rock left a light on it, that has blinked ever since. It is the one thing out there of a size anybody knows.
func _claimed() -> void:
	var from := (MillBelt.berth(0) - (MillBelt.ROCKS[0].at as Vector3)) + MillIntake.SEAT; var way := (-from).normalized(); var side := way.cross(Vector3.UP).normalized()
	# As near the top edge of it, as the ship sees it, as there is rock to stand on.
	var whole := MillGround.make(0) if game.sim.belt.here != 0 else body; var t := -1.0; var aim := way
	for k in 12: aim = (way + (side * CLAIM.x + side.cross(way) * CLAIM.y) * (1.0 - k / 12.0)).normalized(); t = whole.raycast(from, aim, REACHES); if t >= 0.0: break
	_claim = Node3D.new(); _claim.position = from + aim * t; add_child(_claim); _claim.set_meta("at", _claim.position); var post := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.05; c.bottom_radius = 0.07; c.height = 2.4; post.mesh = c; post.layers = ADRIFT; post.material_override = Hall.paint("line", false, 0.4); _claim.add_child(post)
	var bulb := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.26; s.height = 0.52; bulb.mesh = s; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(6.0, 0.9, 0.35); bulb.material_override = m; bulb.position.y = 1.3; bulb.name = "Bulb"; _claim.add_child(bulb)
	var l := OmniLight3D.new(); l.light_color = Color(1.0, 0.28, 0.12); l.omni_range = 9.0; l.light_energy = 6.0; l.position.y = 1.4; bulb.add_child(l)


func _bits() -> void:
	_dust = game.view.spray.duplicate() as GPUParticles3D; var m := (_dust.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = Vector3.UP; m.spread = 80.0; m.initial_velocity_min = 0.6; m.initial_velocity_max = 3.4; m.damping_min = 0.0; m.damping_max = 0.2; m.gravity = Vector3.ZERO; m.scale_min = 2.0; m.scale_max = 7.0; m.color = Color(0.42, 0.37, 0.32, 0.7); _dust.process_material = m; _dust.amount = 40; _dust.amount_ratio = 1.0; _dust.lifetime = 3.6; _dust.visibility_aabb = AABB(Vector3.ONE * -20, Vector3.ONE * 40); _dust.emitting = false; add_child(_dust)


func _port_leaf() -> void:
	leaf = game.view.hall.put("PortLeaf", PORT_AT, -90, true); leaf.reparent(self, false); leaf.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.35, 3.2, 3.2); c.shape = s; _leaf_solid.add_child(c); _leaf_solid.sync_to_physics = false; _leaf_solid.collision_mask = 0; _leaf_solid.collision_layer = 1 | MillClimb.CLING; add_child(_leaf_solid); _was_port = game.sim.port; _roll()


func _roll() -> void:
	var by := smoothstep(0.0, 1.0, game.sim.port) * 3.35; leaf.position = PORT_AT + Vector3(0, 0, by); leaf.rotation = Vector3(0, -PI / 2, 0); leaf.rotate_x(by / 1.6); _leaf_solid.position = leaf.position


# --- being out there ------------------------------------------------------------------------------

func outside(p: Vector3) -> bool: return p.x > MillGround.HULL or over_holds(p)
## Over what is open of her, forward: nobody hears a droid there, and it is fetched back.
static func over_holds(p: Vector3) -> bool: return p.z < WORKS and p.y > GUNWALE and p.x < MillGround.HULL and p.x > -MillGround.HULL - 4.0 and p.z > BOWS
## How hard things fall there, beside inside the ship.
func pull(p: Vector3) -> float: return 0.0 if over_holds(p) else game.sim.tender.pull(game.sim, p, 1.0)
## Is this part of what is solid out there rock, and not steel?
func is_stone(c: Object) -> bool: return c is Node and ground != null and ground.is_ancestor_of(c)
## Near enough to the rock that what drifts there is left to drift, and that a droid is heard all over it while a line is fast to it.
const STRAYS := 45.0
func keeps(p: Vector3) -> bool: return p.x > MillReel.OVER and not game.sim.belt.going() and p.distance_to(ground.position) < body.radius + STRAYS
func lost(p: Vector3) -> bool:
	if MillTurn.within(p) or MillKettle.within(p) or MillParasol.within(p) or MillGate.within(p): return false
	if over_holds(p) and p.x < 21.0: return true
	return (p.y < -4.0 and not MillWheels.within(p) and not MillFire.within(p)) or p.y > 40.0 if p.x < 21.0 else not (HEARS.has_point(p) or MillTender.heard(p) or game.sim.reel.heard(p) or game.sim.reel.fast and keeps(p))


func step(dt: float) -> void:
	_read_cores(dt)
	if _job >= 0 and WorkerThreadPool.is_group_task_completed(_job): _finish()
	_harden(); var line := game.sim.reel
	# What it was fast to has been cut away.
	if line.fast and not game.follows() and body.depth_at(line.end - ground.position) < -1.2: line.let_go(line.end)
	if ground != _fine.get(game.sim.belt.here, {}).get("node") and not game.sim.belt.going(): arrived()
	_bring_next(); if game.sim.port != _was_port: _was_port = game.sim.port; _roll()
	if outside(game.body.position) and not game.sim.flags.has("rock"): game.sim.flags.rock = true


## Cores bored out of this very rock have been brought aboard: the lance knows where in it to look, and tries this many places for each bite.
const KNOWN := 30
var cored := false
var _cores_wait := 0.0
func _read_cores(dt: float) -> void:
	_cores_wait -= dt; if _cores_wait > 0.0: return
	_cores_wait = 1.0; var was := cored; cored = not game.sim.belt.going() and game.things.values().any(func(t: MillItem) -> bool: return t.kind == "Cores" and t.position.x < 21.0 and game.sim.items[t.id].get("of", -1) == game.sim.belt.here)
	if cored and not was: game.hud.tell("The ship has read the cores. The lance knows where to look in this rock now.", "good"); game.air.at("good", game.camera.position, 0.4)


## The ship's own lance: one bite near where it is laid, of ore if there is any to be had.
func lance() -> void:
	_finish(); var it := game.sim.intake; it.due = false; var from := MillIntake.SEAT - ground.position; var best := -INF; var at := Vector3.ZERO; var along := Vector3.ZERO
	for k in (KNOWN if cored else 7):
		var d := it.way(Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * (0.045 if cored else 0.026) if k else Vector2.ZERO); var t := body.raycast(from, d, REACHES); if t < 0.0: continue
		var q := from + d * t; var worth := (1.0 if body.ore_at(q + d * 0.5) > 0 else 0.0) + randf() * 0.3 - t * 0.02; if worth > best: best = worth; at = q; along = d
	if best == -INF: it.wide(); return
	var wide := MillIntake.WIDE * randf_range(0.8, 1.15); if game.net != null: game.net.heard({"what": "bite", "at": at, "along": along, "wide": wide})
	bite(at, along, wide)


## One bite out of it, at a place in the rock's own space. The same bite out of the same rock leaves the same behind, on any machine.
func bite(at: Vector3, along: Vector3, wide: float) -> void:
	_finish(); var it := game.sim.intake; var got := body.carve(at + along * 0.3, wide); struck = at + ground.position; it.bit(_worth(got), struck); _job_from = at; if game.sim.sleep.asleep: _unseen = true; return
	_hot_next = (_hot_next + 1) % _hot.size(); _hot[_hot_next] = Vector4(at.x + along.x * 1.1, at.y + along.y * 1.1, at.z + along.z * 1.1, 1.0); _puff(struck - along * 0.8, 0.7)
	_redo(at)


var _unseen := false
## Draw what was cut while nobody looked.
func mend() -> void: if _unseen: _unseen = false; _finish(); _redo(_job_from)


func _redo(at: Vector3) -> void:
	_job_at = body.dirty.keys(); body.dirty.clear(); _job_made = []; _job_made.resize(_job_at.size()); _job_loose = []; _job = WorkerThreadPool.add_group_task(_redraw.bind(at), _job_at.size() + 1)


static func _worth(got: PackedFloat32Array) -> Array: return Array(got).map(func(v: float) -> float: return v * MillIntake.KEEPS)


func _redraw(k: int, at: Vector3) -> void:
	if k < _job_at.size(): var b: Vector3i = _job_at[k]; _job_made[k] = body.mesh_block(b.x, b.y, b.z)
	else: _job_loose = body.loose_near(at, 7.0)


## Wait for that, and show it. What the cut left hanging goes the way of the rest.
func _finish() -> void:
	if _job < 0: return
	WorkerThreadPool.wait_for_group_task_completion(_job); _job = -1; for k in _job_at.size(): _show(ground, _job_at[k], _job_made[k])
	for g in _job_loose: var fell := body.release(g); if not fell.is_empty(): game.sim.intake.bit(_worth(fell.got), (fell.at as Vector3) + ground.position)
	for b: Vector3i in body.dirty.keys(): _show(ground, b, body.mesh_block(b.x, b.y, b.z))
	body.dirty.clear(); _sweep(_job_from, 16.0)


func _exit_tree() -> void:
	if _job >= 0: WorkerThreadPool.wait_for_group_task_completion(_job); _job = -1
	_drop_next()


## What there is where the lance looks: how far off, and how much of each kind is in a boulder's worth of it, 0 to 1. If it is
## some other rock, which.
func assay(way: Vector3) -> Dictionary:
	var b := game.sim.belt; if b.going(): return {}
	var from := MillIntake.SEAT - ground.position; var t := body.raycast(from, way, REACHES)
	if t < 0.0: var other := b.along(MillIntake.SEAT, way); return other if other.get("rock", b.here) != b.here else {}
	var ore: Array[float] = [0.0, 0.0, 0.0, 0.0]; var all := 0; var at := from + way * (t + 1.6)
	for k in 90: var p := at + Vector3(sin(k * 2.4) * sqrt(1.0 - pow(k / 45.0 - 1.0, 2.0)), k / 45.0 - 1.0, cos(k * 2.4) * sqrt(1.0 - pow(k / 45.0 - 1.0, 2.0))) * (0.8 + 0.8 * (k % 4)); if body.depth_at(p) > 0.0: all += 1; ore[body.ore_at(p)] += 1.0
	for k in 4: ore[k] /= maxf(1.0, all)
	return {"far": t, "ore": ore, "at": from + way * t + ground.position}


func _puff(at: Vector3, much: float) -> void:
	_dust.position = at; _dust.amount_ratio = clampf(much, 0.1, 1.0); _dust.one_shot = true; _dust.restart(); _dust.emitting = true


# --- hearing through it ---------------------------------------------------------------------------

func _echoes() -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.7; m.mesh = q; _echo.multimesh = m; _echo_skin.shader = load("res://mill/echo.gdshader"); _echo.material_override = _echo_skin; _echo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _echo.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _echo.visible = false; ground.add_child(_echo)


## Knock, and listen: what is metal, what is ice and where it is hollow answers, the near before the far.
func listen(from: Vector3) -> int:
	if game.sim.belt.going(): return 0
	var here := from - ground.position; var spots := PackedVector3Array(); var cols := PackedColorArray(); var c := body.cell; var w := body.wide; var g := (here / c + body._half).round(); var far := int(HEARD / c); var lo := Vector3i(g - Vector3.ONE * far).clamp(Vector3i.ONE, w - Vector3i.ONE * 2); var hi := Vector3i(g + Vector3.ONE * far).clamp(Vector3i.ONE, w - Vector3i.ONE * 2); var row := w.x; var slab := w.x * w.y
	for z in range(lo.z, hi.z + 1, 2):
		for y in range(lo.y, hi.y + 1):
			for x in range(lo.x + (y + z / 2) % 2, hi.x + 1, 2):
				var i := x + row * y + slab * z; var d := body.depth[i]; var kind := body.ore[i]
				if d > 0.25 and kind > 0: cols.append([Color.BLACK, Color(1.0, 0.42, 0.20), Color(1.0, 0.75, 0.25), Color(0.45, 0.80, 1.0)][kind])
				elif d > 0.0 and d < 0.5 and (body.depth[i + 1] < 0.0 or body.depth[i - 1] < 0.0 or body.depth[i + row] < 0.0 or body.depth[i - row] < 0.0 or body.depth[i + slab] < 0.0 or body.depth[i - slab] < 0.0): cols.append(Color(0.10, 0.16, 0.17))
				else: continue
				spots.append((Vector3(x, y, z) - body._half) * c + Vector3(randf_range(-0.4, 0.4), randf_range(-0.4, 0.4), randf_range(-0.4, 0.4)))
	var m := _echo.multimesh; m.instance_count = 0; m.instance_count = spots.size()
	for k in spots.size(): m.set_instance_transform(k, Transform3D(Basis.IDENTITY, spots[k])); m.set_instance_color(k, cols[k])
	_echo_age = 0.0; _echo_skin.set_shader_parameter("from", from); _echo.visible = not spots.is_empty(); game.air.at("ping", from, 0.6, 0.55, 12.0); return spots.size()


func ready_to_listen() -> bool: return _echo_age > 3.0


# --- each frame -----------------------------------------------------------------------------------

func show_as(dt: float) -> void:
	_drift(game._clock); _breathe(dt); _echo_age += dt; if _echo.visible: _echo_skin.set_shader_parameter("age", _echo_age); if _echo_age > 9.0: _echo.visible = false
	for k in _hot.size(): _hot[k].w = maxf(0.0, _hot[k].w - dt * 0.12)
	skin.set_shader_parameter("hot", _hot); var t := game._clock; var bad := 0.35 if sin(t * 1.3) + sin(t * 3.1) > 1.55 and sin(t * 47.0) > 0.0 else 1.0
	for k in _flicker.size(): if not _flicker[k].has_meta("full"): _flicker[k].set_meta("full", _flicker[k].light_energy)
	_flicker[0].light_energy = _flicker[0].get_meta("full") * bad
	# From most of the hall there is no seeing out.
	var eye := game.camera.position; _outside.visible = eye.z < 100.0 or eye.x > 8.0; _show_ship(eye)


## What has been cut out of it, for when it is come back to.
func keep() -> void: var cuts := body.cuts(); if cuts != "": game.sim.rocks[game.sim.belt.here] = cuts
