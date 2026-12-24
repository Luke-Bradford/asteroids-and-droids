class_name MillRock
extends Node3D
## The rock side: the ground the ship is clamped to, drawn and solid and dug, the hull seen from out there,
## the port, the jaws, and what hangs loose. What the rock is made of is MillGround's business.

## How hard the ship's decks pull beyond the hull, beside inside it.
const PULL := 0.42
## How far out the ship still hears its droids: past this one is lost and wakes where it last stood.
const HEARS := AABB(Vector3(-22, -16, -14), Vector3(110, 62, 102))
const SPAN := 8.0
const OUT_X := 21.7
## The jaws: how high and how far along.
const JAWS: Array[Vector3] = [Vector3(22.4, 9.2, 32.0), Vector3(22.4, 9.8, 60.0)]
const PORT_AT := Vector3(20.55, 1.62, MillGround.PORT)
const HEARD := 13.0
## What the sun never reaches, being in the ship's own shadow: it is told so, since a shadow this close to what casts it leaks.
const SHADE := 1 << 10

var game: MillGame
var body: VoxelRock
var ground := Node3D.new()
var skin := ShaderMaterial.new()
var leaf: MeshInstance3D
var _blocks: Dictionary[Vector3i, MeshInstance3D] = {}
var _solids: Dictionary[Vector3i, CollisionShape3D] = {}
var _solid := StaticBody3D.new()
var _hot := PackedVector4Array()
var _hot_next := 0
var _leaf_solid := AnimatableBody3D.new()
var _since := 0.0
## What came away whole and is still falling: [body, seconds left].
var _fell: Array[Array] = []
var _chips: GPUParticles3D
var _dust: GPUParticles3D
var _flicker: Array[SpotLight3D] = []
var _echo := MultiMeshInstance3D.new()
var _echo_skin := ShaderMaterial.new()
var _echo_age := 99.0
var _was_port := 0.0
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
	game = g; add_child(_outside); body = MillGround.make()
	if not body.restore(g.sim.rock): g.sim.rock = ""
	skin.shader = load("res://mill/ground.gdshader"); var dir := "res://assets/textures/%s/"
	for m: String in ["diff", "nor", "arm"]: skin.set_shader_parameter(m, load(dir % "dark_rock" + m + ".jpg")); skin.set_shader_parameter("low_" + m, load(dir % "rock_ground" + m + ".jpg"))
	skin.set_shader_parameter("cracks", load(dir % "rock_boulder_cracked" + "nor.jpg")); _hot.resize(12)
	ground.position = MillGround.MIDDLE; add_child(ground); _solid.collision_mask = 0; _solid.set_meta("rock", true); ground.add_child(_solid)
	var n := body.blocks(); var made: Array = []; made.resize(n.x * n.y * n.z)
	var task := WorkerThreadPool.add_group_task(func(k: int) -> void: made[k] = _work_out(Vector3i(k % n.x, k / n.x % n.y, k / (n.x * n.y))), made.size()); WorkerThreadPool.wait_for_group_task_completion(task)
	for k in made.size(): _show(Vector3i(k % n.x, k / n.x % n.y, k / (n.x * n.y)), made[k])
	body.dirty.clear(); g.sun.light_cull_mask &= ~SHADE; _far(); _hull(); _lights(); _bits(); _echoes(); _port_leaf()
	# Beyond the hull the pull is less, for everything.
	var a := Area3D.new(); var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(90, 90, 160); c.shape = b; a.add_child(c); a.position = Vector3(23.2 + 45.0, 0, 36); a.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; a.gravity = 9.8 * PULL; a.gravity_direction = Vector3.DOWN; a.collision_mask = 2 | 8; a.collision_layer = 0; add_child(a)


func _work_out(at: Vector3i) -> Array:
	var arrays := body.mesh_block(at.x, at.y, at.z); if arrays.is_empty(): return []
	return [arrays, _faces(arrays)]


static func _faces(arrays: Array) -> PackedVector3Array:
	var p: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]; var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]; var out := PackedVector3Array(); out.resize(ids.size())
	for k in ids.size(): out[k] = p[ids[k]]
	return out


func _show(at: Vector3i, made: Array) -> void:
	if made.is_empty():
		if _blocks.has(at): _blocks[at].queue_free(); _blocks.erase(at); _solids[at].queue_free(); _solids.erase(at)
		return
	if not _blocks.has(at):
		var m := MeshInstance3D.new(); m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; ground.add_child(m); _blocks[at] = m; var c := CollisionShape3D.new(); _solid.add_child(c); _solids[at] = c
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made[0]); _blocks[at].mesh = mesh
	var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(made[1]); _solids[at].shape = s


## The rest of the asteroid: the same shape, taken far more coarsely, and left out where the near rock is.
func _far() -> void:
	const EACH := 3.0
	var low := Vector3(22.0, -46.0, -54.0); var size := Vector3i(49, 41, 61); var r := VoxelRock.blank(size, EACH); var g := MillGround.new(); var slabs: Array = []; slabs.resize(size.z); var a := MillGround.LOW; var b := a + Vector3(MillGround.SIZE - Vector3i.ONE) * MillGround.CELL
	var slab := func(z: int) -> void:
		var d := PackedFloat32Array(); d.resize(size.x * size.y); var i := 0
		for y in size.y:
			for x in size.x:
				var p := low + Vector3(x, y, z) * EACH; var into := minf(b.x - p.x, minf(minf(p.y - a.y, b.y - p.y), minf(p.z - a.z, b.z - p.z))) - 1.0; d[i] = minf(g.depth(p), -into); i += 1
		slabs[z] = d
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(slab, size.z)); for s: PackedFloat32Array in slabs: r.depth.append_array(s)
	r.ore.resize(r.count()); var n := r.blocks(); var root := StaticBody3D.new(); root.collision_mask = 0; root.position = low + Vector3(size - Vector3i.ONE) * 0.5 * EACH; root.set_meta("bedrock", true); add_child(root)
	for z in n.z: for y in n.y: for x in n.x: _far_piece(root, r.mesh_block(x, y, z))


func _far_piece(root: StaticBody3D, arrays: Array) -> void:
	if arrays.is_empty(): return
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays); var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; root.add_child(m)
	var c := CollisionShape3D.new(); var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(_faces(arrays)); c.shape = s; root.add_child(c)


func _set_out(name: String, at: Vector3, yaw := 0.0, solid := false) -> MeshInstance3D:
	var m := game.view.hall.put(name, at, yaw); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = SHADE; m.reparent(_outside, false)
	if solid: var s := MillSolid.like(m); s.collision_layer = 1
	return m


## The ship from out here: a wall of armour with no top to it.
func _hull() -> void:
	for k in range(-4, 14):
		var z := (k + 0.5) * SPAN; var what := "HullOut%d" % posmod(k * 2 + k / 3, 3); if k == 2: what = "HullOutPort"
		elif k == 5: what = "HullOutMouth"
		var hall := game.view.hall; if k == 5: hall.group = "m_intake"; hall._of(hall.group).on = true
		_set_out(what, Vector3(OUT_X, 0, z), 90, k >= 0 and k < 9); hall.group = ""; _set_out("HullOut%d" % posmod(k + 1, 3), Vector3(OUT_X, 26, z), 90)
	# Solid behind the plates, but for the two ways through.
	for r: Array in [[-60.0, 18.4, -30.0, 60.0], [21.6, 40.6, -30.0, 60.0], [47.4, 140.0, -30.0, 60.0], [18.4, 21.6, 3.2, 60.0], [18.4, 21.6, -30.0, -0.05], [40.6, 47.4, 6.9, 60.0], [40.6, 47.4, -30.0, -0.05]]: _backing(Vector3(0.7, r[3] - r[2], r[1] - r[0]), Vector3(OUT_X + 0.1, (r[2] + r[3]) * 0.5, (r[0] + r[1]) * 0.5))
	for at in JAWS: _set_out("Jaw", at, 90, true)
	_set_out("Trolley", _on_ground(31.2, 27.0), 34, true)


## Solid, and dark: no sun comes between the plates.
func _backing(size: Vector3, at: Vector3) -> void:
	var b := MillSolid.box(_outside, size, at); var m := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = size; m.mesh = x; m.material_override = Hall.paint("iron", false, 0.6); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED; b.add_child(m)


## A place on the ground outside.
func _on_ground(x: float, z: float, from := 5.0) -> Vector3:
	var y := from
	while y > MillGround.LOW.y and body.depth_at(Vector3(x, y, z) - MillGround.MIDDLE) <= 0.0: y -= 0.05
	return Vector3(x, y, z)


## Lamps somebody left burning on cells of their own, each pointed at its work.
func _lights() -> void:
	for r: Array in [[Vector3(27.6, 0, 24.6), Vector3(36.0, 1.6, 30.0), 11.0, 46.0], [Vector3(30.6, 0, 50.0), Vector3(22.4, 6.0, 44.4), 9.0, 34.0], [Vector3(48.8, 0, 40.0), Vector3(53.5, 1.4, 37.4), 5.0, 52.0], [Vector3(33.6, 0, 40.0), Vector3(38.5, 5.0, 47.0), 7.0, 50.0]]:
		var at := _on_ground(r[0].x, r[0].z, 9.0 if r[0].z > 45.0 else 3.0); var to: Vector3 = r[1]; var yaw := rad_to_deg(atan2(to.x - at.x, to.z - at.z)); _set_out("Rig", at, yaw, true); var l := SpotLight3D.new(); l.light_color = Color(1.0, 0.86, 0.66); l.light_energy = r[2]; l.spot_range = 24.0; l.spot_angle = r[3]; l.spot_attenuation = 1.0; l.spot_angle_attenuation = 1.2; l.light_size = 0.1; l.shadow_enabled = true; l.light_volumetric_fog_energy = 0.8
		add_child(l); l.look_at_from_position(at + Vector3(0, 1.7, 0) + (to - at).normalized() * 0.5, to); _flicker.append(l)
	# One hung under the nearer jaw, turned on what the lance cuts: from the hall it is the light beyond the mouth.
	_wash(Vector3(31.0, 8.3, 35.6), Vector3(39.0, 6.0, 46.5), Color(0.86, 0.93, 1.0), 30.0, 34.0, 40.0, 0.8); _set_out("HighBay", Vector3(31.0, 8.5, 35.6))
	# Floods up the hull, those that still burn.
	_wash(Vector3(27.5, 1.0, 12.0), Vector3(22.5, 13.0, 19.0), Color(1.0, 0.80, 0.58), 16.0, 30.0, 48.0, 0.6); _wash(Vector3(28.5, 1.4, 55.0), Vector3(22.4, 15.0, 52.0), Color(0.72, 0.86, 1.0), 14.0, 34.0, 50.0, 0.6); _wash(Vector3(26.4, 17.0, 33.0), Vector3(23.6, 2.0, 30.0), Color(0.80, 0.90, 1.0), 16.0, 30.0, 44.0, 0.6)
	# What the hull itself still shows.
	for k in 5: var o := OmniLight3D.new(); o.light_color = Color(1.0, 0.30, 0.12) if k % 2 else Color(0.55, 0.80, 1.0); o.light_energy = 0.9; o.omni_range = 7.0; o.position = Vector3(23.6, 12.5 + k % 3 * 2.0, 6.0 + k * 14.0); _outside.add_child(o)


func _wash(at: Vector3, to: Vector3, col: Color, energy: float, reach: float, wide: float, fog: float) -> void:
	var l := SpotLight3D.new(); l.light_color = col; l.light_energy = energy; l.spot_range = reach; l.spot_angle = wide; l.spot_attenuation = 0.8; l.light_size = 0.15; l.shadow_enabled = true; l.light_volumetric_fog_energy = fog; _outside.add_child(l); l.look_at_from_position(at, to)


func _bits() -> void:
	_chips = MillView.burst(Color(0.30, 0.27, 0.24), 0.5, 60, 1.1, 3.4, 9.8 * PULL, 0.022); _chips.transform_align = GPUParticles3D.TRANSFORM_ALIGN_DISABLED; _chips.draw_pass_1 = _splinter(); add_child(_chips); (_chips.process_material as ParticleProcessMaterial).scale_min = 0.4; (_chips.process_material as ParticleProcessMaterial).scale_max = 1.6
	_dust = game.view.spray.duplicate() as GPUParticles3D; var m := (_dust.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = Vector3.UP; m.spread = 80.0; m.initial_velocity_min = 0.3; m.initial_velocity_max = 1.1; m.gravity = Vector3(0, -0.25, 0); m.color = Color(0.42, 0.37, 0.32, 0.8); _dust.process_material = m; _dust.amount = 40; _dust.amount_ratio = 1.0; _dust.lifetime = 2.2; _dust.emitting = false; add_child(_dust)


func _port_leaf() -> void:
	leaf = game.view.hall.put("PortLeaf", PORT_AT, -90, true); leaf.reparent(self, false); leaf.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.35, 3.2, 3.2); c.shape = s; _leaf_solid.add_child(c); _leaf_solid.sync_to_physics = false; _leaf_solid.collision_mask = 0; _leaf_solid.collision_layer = 1 | MillClimb.CLING; add_child(_leaf_solid); _was_port = game.sim.port; _roll()


func _roll() -> void:
	var by := smoothstep(0.0, 1.0, game.sim.port) * 3.35; leaf.position = PORT_AT + Vector3(0, 0, by); leaf.rotation = Vector3(0, -PI / 2, 0); leaf.rotate_x(by / 1.6); _leaf_solid.position = leaf.position


# --- being out there ------------------------------------------------------------------------------

func outside(p: Vector3) -> bool: return p.x > MillGround.HULL
## How hard things fall there, beside inside the ship.
func pull(p: Vector3) -> float: return lerpf(1.0, PULL, smoothstep(21.0, 24.5, p.x))
func lost(p: Vector3) -> bool: return p.y < -4.0 if p.x < 21.0 else not HEARS.has_point(p)


func step(dt: float) -> void:
	if _job >= 0 and WorkerThreadPool.is_group_task_completed(_job): _finish()
	_since += dt; if game.sim.port != _was_port: _was_port = game.sim.port; _roll()
	if outside(game.body.position) and not game.sim.flags.has("rock"): game.sim.flags.rock = true
	for k in range(_fell.size() - 1, -1, -1):
		var f := _fell[k]; f[1] -= dt; var r: RigidBody3D = f[0]; if f[1] > 0.0: continue
		_puff(r.position, 1.0); game.sim.dig(f[2], r.position + Vector3(0, 0.3, 0)); r.queue_free(); _fell.remove_at(k)


## The tool on the rock, at a place in the hall's space.
func bite(at: Vector3, normal: Vector3, dt: float) -> void:
	var tool := game.sim.bite(); if tool.is_empty(): return
	var here := at - MillGround.MIDDLE; _heat(here, dt)
	if _since < tool.every: return
	_finish(); _since = 0.0; var wide: float = tool.wide * randf_range(0.9, 1.1); var got := body.carve(here - normal * wide * 0.35, wide); _again()
	var bores: bool = tool == MillSim.BORE; _chips.position = at + normal * 0.1; (_chips.process_material as ParticleProcessMaterial).direction = normal; _chips.restart(); _chips.emitting = true; _chips.one_shot = true; _puff(at + normal * 0.2, 0.35 if not bores else 0.7)
	game.air.at("grit%d" % randi_range(1, 3), at, 0.6 if bores else 0.3, 0.7 if bores else 1.2, 9.0); if bores: game.air.tremor = maxf(game.air.tremor, 0.16)
	game.sim.dig(got, at + normal * 0.35); for g in body.loose_near(here, 4.5): _fall(g)


## The ship's own lance: one bite near where it is laid, of ore if there is any to be had, and the nearest first.
func lance() -> void:
	_finish(); var it := game.sim.intake; it.due = false; var from := MillIntake.SEAT - MillGround.MIDDLE; var best := -INF; var at := Vector3.ZERO; var along := Vector3.ZERO
	for k in 7:
		var d := it.way(Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * 0.05 if k else Vector2.ZERO); var t := body.raycast(from, d, 70.0); if t < 0.0: continue
		var q := from + d * t; if MillGround.JAWS.any(func(j: Vector3) -> bool: return j.distance_to(q + MillGround.MIDDLE) < 6.0): continue
		var worth := (1.0 if body.ore_at(q + d * 0.3) > 0 else 0.0) + randf() * 0.3 - t * 0.05; if worth > best: best = worth; at = q; along = d
	if best == -INF: return
	var got := body.carve(at + along * 0.12, MillIntake.WIDE * randf_range(0.9, 1.1)); struck = at + MillGround.MIDDLE; it.bit(got, struck); _hot_next = (_hot_next + 1) % _hot.size(); _hot[_hot_next] = Vector4(at.x + along.x * 0.4, at.y + along.y * 0.4, at.z + along.z * 0.4, 1.0); _puff(struck - along * 0.3, 0.5)
	_job_at = body.dirty.keys(); body.dirty.clear(); _job_made = []; _job_made.resize(_job_at.size()); _job_loose = []; _job = WorkerThreadPool.add_group_task(_redraw.bind(at), _job_at.size() + 1)


func _redraw(k: int, at: Vector3) -> void:
	if k < _job_at.size(): _job_made[k] = _work_out(_job_at[k])
	else: _job_loose = body.loose_near(at, 3.0)


## Wait for that, and show it. What the cut left hanging goes the way of the rest.
func _finish() -> void:
	if _job < 0: return
	WorkerThreadPool.wait_for_group_task_completion(_job); _job = -1; for k in _job_at.size(): _show(_job_at[k], _job_made[k])
	for g in _job_loose: var fell := body.release(g); if not fell.is_empty(): game.sim.intake.bit(fell.got, (fell.at as Vector3) + MillGround.MIDDLE)
	if not body.dirty.is_empty(): _again()


func _exit_tree() -> void: if _job >= 0: WorkerThreadPool.wait_for_group_task_completion(_job); _job = -1


## What there is where the lance looks: how far off, and how much of each kind is in a boulder's worth of it, 0 to 1.
func assay(way: Vector3) -> Dictionary:
	var from := MillIntake.SEAT - MillGround.MIDDLE; var t := body.raycast(from, way, 70.0); if t < 0.0: return {}
	var ore: Array[float] = [0.0, 0.0, 0.0, 0.0]; var all := 0; var at := from + way * (t + 0.8)
	for k in 90: var p := at + Vector3(sin(k * 2.4) * sqrt(1.0 - pow(k / 45.0 - 1.0, 2.0)), k / 45.0 - 1.0, cos(k * 2.4) * sqrt(1.0 - pow(k / 45.0 - 1.0, 2.0))) * (0.4 + 0.4 * (k % 4)); if body.depth_at(p) > 0.0: all += 1; ore[body.ore_at(p)] += 1.0
	for k in 4: ore[k] /= maxf(1.0, all)
	return {"far": t, "ore": ore, "at": from + way * t + MillGround.MIDDLE}


## One chip of stone: a lopsided splinter, no two sides alike.
static func _splinter() -> ArrayMesh:
	var p := [Vector3(0.016, 0.001, 0.002), Vector3(-0.013, 0.003, 0.004), Vector3(0.002, 0.010, -0.002), Vector3(-0.002, -0.007, 0.003), Vector3(0.004, 0.002, 0.011), Vector3(-0.003, -0.001, -0.009)]
	var t := SurfaceTool.new(); t.begin(Mesh.PRIMITIVE_TRIANGLES); t.set_smooth_group(-1)
	for f: Array in [[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]:
		for k in 3: t.add_vertex(p[f[2 - k]])
	t.generate_normals(); var m := StandardMaterial3D.new(); m.albedo_color = Color(0.13, 0.12, 0.11); m.roughness = 1.0; t.set_material(m); return t.commit()


func _again() -> void:
	for b: Vector3i in body.dirty.keys(): _show(b, _work_out(b))
	body.dirty.clear()


func _heat(at: Vector3, dt: float) -> void:
	if game.sim.bite() == MillSim.BORE: return
	for k in _hot.size(): if _hot[k].w > 0.0 and Vector3(_hot[k].x, _hot[k].y, _hot[k].z).distance_to(at) < 0.12: _hot[k].w = minf(1.0, _hot[k].w + dt * 4.0); return
	_hot_next = (_hot_next + 1) % _hot.size(); _hot[_hot_next] = Vector4(at.x, at.y, at.z, 0.2)


func _puff(at: Vector3, much: float) -> void:
	_dust.position = at; _dust.amount_ratio = clampf(much, 0.1, 1.0); _dust.one_shot = true; _dust.restart(); _dust.emitting = true


## Cut all round, it is only held by habit.
func _fall(group: PackedInt32Array) -> void:
	var lo := body.wide; var hi := Vector3i.ZERO; var w := body.wide; var keep := {}
	for i in group: var p := Vector3i(i % w.x, i / w.x % w.y, i / (w.x * w.y)); lo = lo.min(p); hi = hi.max(p); keep[p] = body.depth[i]
	var piece := VoxelRock.blank(hi - lo + Vector3i.ONE * 3, body.cell); piece.depth.resize(piece.count()); piece.depth.fill(-body.cell * 0.5); piece.ore.resize(piece.count())
	for p: Vector3i in keep: var q := p - lo + Vector3i.ONE; var j := q.x + piece.wide.x * (q.y + piece.wide.y * q.z); piece.depth[j] = keep[p]; piece.ore[j] = body.ore[p.x + w.x * (p.y + w.y * p.z)]
	var fell := body.release(group); _again(); if fell.is_empty(): return
	var at := MillGround.MIDDLE + (Vector3(lo - Vector3i.ONE) + piece._half - body._half) * body.cell; var points := PackedVector3Array(); var r := RigidBody3D.new(); var n := piece.blocks()
	for z in n.z: for y in n.y: for x in n.x: _part_of(r, piece.mesh_block(x, y, z), points)
	if points.size() < 12 or group.size() < 4: r.free(); _puff(at, 0.4); game.sim.dig(fell.got, at); return
	var c := CollisionShape3D.new(); var s := ConvexPolygonShape3D.new(); s.points = points; c.shape = s; r.add_child(c); r.mass = clampf(VoxelRock.tonnes(fell.got) * 300.0, 20.0, 900.0); r.collision_layer = 2; r.collision_mask = 1 | 2 | 4; r.position = at; add_child(r); r.set_meta("fell", true); r.angular_velocity = Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4)); _fell.append([r, 9.0, fell.got]); game.air.at("crack", at, 0.9, 0.7, 20.0)


func _part_of(r: RigidBody3D, arrays: Array, points: PackedVector3Array) -> void:
	if arrays.is_empty(): return
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays); var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = skin; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; r.add_child(m); points.append_array(arrays[Mesh.ARRAY_VERTEX])


# --- hearing through it ---------------------------------------------------------------------------

func _echoes() -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.16; m.mesh = q; _echo.multimesh = m; _echo_skin.shader = load("res://mill/echo.gdshader"); _echo.material_override = _echo_skin; _echo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _echo.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _echo.visible = false; ground.add_child(_echo)


## Knock, and listen: what is metal, what is ice and where it is hollow answers, the near before the far.
func listen(from: Vector3) -> int:
	var here := from - MillGround.MIDDLE; var spots := PackedVector3Array(); var cols := PackedColorArray(); var c := body.cell; var w := body.wide; var g := (here / c + body._half).round(); var far := int(HEARD / c); var lo := Vector3i(g - Vector3.ONE * far).clamp(Vector3i.ONE, w - Vector3i.ONE * 2); var hi := Vector3i(g + Vector3.ONE * far).clamp(Vector3i.ONE, w - Vector3i.ONE * 2); var row := w.x; var slab := w.x * w.y
	for z in range(lo.z, hi.z + 1, 2):
		for y in range(lo.y, hi.y + 1):
			for x in range(lo.x + (y + z / 2) % 2, hi.x + 1, 2):
				var i := x + row * y + slab * z; var d := body.depth[i]; var kind := body.ore[i]
				if d > 0.25 and kind > 0: cols.append([Color.BLACK, Color(1.0, 0.42, 0.20), Color(1.0, 0.75, 0.25), Color(0.45, 0.80, 1.0)][kind])
				elif d > 0.0 and d < 0.5 and (body.depth[i + 1] < 0.0 or body.depth[i - 1] < 0.0 or body.depth[i + row] < 0.0 or body.depth[i - row] < 0.0 or body.depth[i + slab] < 0.0 or body.depth[i - slab] < 0.0): cols.append(Color(0.10, 0.16, 0.17))
				else: continue
				spots.append((Vector3(x, y, z) - body._half) * c + Vector3(randf_range(-0.2, 0.2), randf_range(-0.2, 0.2), randf_range(-0.2, 0.2)))
	var m := _echo.multimesh; m.instance_count = 0; m.instance_count = spots.size()
	for k in spots.size(): m.set_instance_transform(k, Transform3D(Basis.IDENTITY, spots[k])); m.set_instance_color(k, cols[k])
	_echo_age = 0.0; _echo_skin.set_shader_parameter("from", from); _echo.visible = not spots.is_empty(); game.air.at("ping", from, 0.6, 0.55, 12.0); return spots.size()


func ready_to_listen() -> bool: return _echo_age > 3.0


# --- each frame -----------------------------------------------------------------------------------

func show_as(dt: float) -> void:
	_echo_age += dt; if _echo.visible: _echo_skin.set_shader_parameter("age", _echo_age); if _echo_age > 9.0: _echo.visible = false
	for k in _hot.size(): _hot[k].w = maxf(0.0, _hot[k].w - dt * 0.35)
	skin.set_shader_parameter("hot", _hot); var t := game._clock; var bad := 0.35 if sin(t * 1.3) + sin(t * 3.1) > 1.55 and sin(t * 47.0) > 0.0 else 1.0
	for k in _flicker.size(): if not _flicker[k].has_meta("full"): _flicker[k].set_meta("full", _flicker[k].light_energy)
	_flicker[0].light_energy = _flicker[0].get_meta("full") * bad
	# From most of the hall there is no seeing out.
	var eye := game.camera.position; _outside.visible = eye.z < 100.0


func keep() -> void: game.sim.rock = body.cuts()
