class_name MillLongWay
extends Node3D
## The Kettle's long way as it is seen: thirty metres of steel, the clear ice that fills a part of it, and a lamp burning in there. Which blocks
## are left is MillFloe's business. This is a child of MillKettleRoom, and everything in it is measured from the sill of her hatch.

## The middle of it, along z, and how far in the lamp is.
const MID := -16.575
const LAMP := Vector3(17.62, 1.02, MID - 0.02)
const LAMP_HUE := Color(1.0, 0.56, 0.24)
const SPILLS := 0.9
## Where across a side of a block its corners are drawn: close together near its edges, where it goes round.
const ACROSS: Array[float] = [0.0, 0.028, 0.060, 0.10, 0.30, 0.50, 0.70, 0.90, 0.940, 0.972, 1.0]
## How far from square the corners between blocks lie, and how far the ends bulge.
const OFF := 0.040
const BULGE := 0.22
## How wide an edge that was cut has run round, in metres.
const ROUND := 0.055
## How hard a block starts on its way when it comes free, metres a second.
const STARTS := 0.22
## Where the ice has parted inside and not let go, out of the way between the mouth and who is in there: the middle of each break, from her sill, and how big; and which way it lies.
const BREAKS: Array[Vector4] = [Vector4(14.95, 0.75, MID - 0.80, 0.95), Vector4(15.35, 1.55, MID + 0.75, 0.85), Vector4(19.6, 1.55, MID - 0.55, 0.9), Vector4(16.6, 1.75, MID - 0.75, 0.8), Vector4(16.9, 0.35, MID + 0.75, 0.8), Vector4(14.5, 1.60, MID - 0.95, 0.6), Vector4(18.9, 0.45, MID - 0.5, 0.9), Vector4(14.5, 0.30, MID + 0.60, 0.8)]
const LIES: Array[Vector3] = [Vector3(0.90, -0.30, -0.42), Vector3(0.74, 0.50, 0.50), Vector3(0.94, 0.25, 0.20), Vector3(0.55, 0.40, -0.70), Vector3(0.60, -0.70, 0.30), Vector3(0.30, 0.85, 0.40), Vector3(0.80, 0.55, 0.10), Vector3(0.62, 0.62, -0.45)]
## Air that was in the water: small bubbles, no two alike, in drifts where the cold caught them, near the steel and along the middle of the roof. How
## many drifts, how many in each, and how far they stay from who is in there.
const DRIFTS := 150
const EACH := 26
const CLEAR := 0.60

var room: MillKettleRoom
var _ice: ShaderMaterial
var _mesh := MeshInstance3D.new()
var _body := StaticBody3D.new()
var _turns := -1
## Every side of it that shows, as it was last made.
var _sides := {}
var _glow := OmniLight3D.new()
## What of it gets out of the ice and along to the mess, near nothing, but there is no other light in there.
var _spill := SpotLight3D.new()
var _chips := GPUParticles3D.new()
var _lumps := FastNoiseLite.new()
## Blocks on their way out of the hole they were in, and where that is: till then they do not knock on its sides.
var _leaving := {}
## Which blocks are left, for the shader; and the bubbles, with where each lies when there is ice round it.
var _left := ImageTexture3D.new()
var _bubbles := MultiMeshInstance3D.new()
var _lie: Array[Transform3D] = []
## Which of them are in each block, and whether that is there for as much as they know.
var _in := {}
var _had := PackedByteArray()
var _told := false
var fellow: MillFellowBody
## What ran out of the split pipe and froze: on the pipe, and on the block under it, that it goes with.
const RAN_ON := Vector3i(0, 2, 1)
var _ran := MeshInstance3D.new()
var _spilt := ShaderMaterial.new()
## What runs along her and through the ice, as the ice's own shader has it: up, across from the middle, and how far its rime stands out of it up and across.
const THROUGH: Array[Vector4] = [Vector4(2.19, -0.30, 0.150, 0.150), Vector4(2.24, 0.00, 0.062, 0.062), Vector4(2.25, 0.13, 0.054, 0.054), Vector4(2.27, 0.45, 0.080, 0.175), Vector4(1.06, -1.03, 0.050, 0.050), Vector4(1.06, 1.03, 0.050, 0.050)]
var _cuffs := MultiMeshInstance3D.new()


func setup(r: MillKettleRoom) -> void:
	room = r; var hall := r.game.view.hall; var was := hall.filth; hall.filth = 0.45; hall.aired = false; var l := MillKettle.LONG_WAY
	r._put("KettleLong", Vector3(l.position.x, 0, MID), -90.0).reparent(self, false); MillSolid.like(r._put("KettleMouth", Vector3(l.end.x, 0, MID), -90.0)); hall.filth = was; hall.aired = true
	var solid := func(from: Vector3, to: Vector3) -> void: MillSolid.box(self, (to - from).abs(), (from + to) * 0.5)
	solid.call(Vector3(l.position.x - 0.6, -0.3, l.position.z - 0.3), Vector3(l.end.x + 2.0, 0, l.end.z + 0.3)); solid.call(Vector3(l.position.x, l.end.y - 0.08, l.position.z - 0.3), Vector3(l.end.x, l.end.y + 0.3, l.end.z + 0.3))
	for s: float in [-1.0, 1.0]: solid.call(Vector3(l.position.x, 0, MID + s * 1.17), Vector3(l.end.x, 2.6, MID + s * 1.6))
	_ice = ShaderMaterial.new(); _ice.shader = load("res://mill/block_ice.gdshader"); _ice.set_shader_parameter("lumps", Hall.ice().get_shader_parameter("lumps")); _lumps.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; _lumps.frequency = 0.55; _lumps.seed = 5
	_mesh.material_override = _ice; _mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _mesh.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_mesh); _body.collision_mask = 0; _body.collision_layer = 1 | MillClimb.CLING; _body.set_meta("floe", true); add_child(_body)
	_ice.set_shader_parameter("sill", MillKettle.AT); _ice.set_shader_parameter("breaks", BREAKS); _ice.set_shader_parameter("lies", LIES.map(func(v: Vector3) -> Vector3: return v.normalized())); _left.create(Image.FORMAT_R8, MillFloe.MANY.x, MillFloe.MANY.y, MillFloe.MANY.z, false, _dots()); _ice.set_shader_parameter("left", _left); _bubbled()
	await room.game.ahead.breath(); _burst(); await room.game.ahead.breath(); var ball := SphereMesh.new(); ball.radius = 1.0; ball.height = 2.0; ball.radial_segments = 28; ball.rings = 14; var rime := ShaderMaterial.new(); rime.shader = load("res://mill/cuff.gdshader"); rime.set_shader_parameter("lumps", Hall.ice().get_shader_parameter("lumps")); ball.material = rime
	_cuffs.multimesh = MultiMesh.new(); _cuffs.multimesh.transform_format = MultiMesh.TRANSFORM_3D; _cuffs.multimesh.mesh = ball; _cuffs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _cuffs.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_cuffs)
	# Whoever it is stands as they were when it met behind them, scraping, with their lamp lit.
	await room.game.ahead.breath(); fellow = MillFellowBody.new(); add_child(fellow); fellow.setup(room.game, MillKettle.AT)
	_glow.light_color = LAMP_HUE; _glow.light_energy = 0.9; _glow.omni_range = 4.5; _glow.omni_attenuation = 1.4; _glow.position = LAMP; _glow.light_specular = 0.0; add_child(_glow)
	_spill.light_color = LAMP_HUE; _spill.light_energy = SPILLS; _spill.spot_range = LAMP.x - 3.95; _spill.spot_angle = 17.0; _spill.spot_attenuation = 0.35; _spill.spot_angle_attenuation = 0.5; _spill.light_specular = 0.2; _spill.position = LAMP; _spill.rotation_degrees.y = 90.0; add_child(_spill)
	var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3.ONE * MillFloe.SIZE * 0.5; m.direction = Vector3.LEFT; m.spread = 70.0; m.initial_velocity_min = 0.1; m.initial_velocity_max = 0.9; m.gravity = Vector3.ZERO; m.scale_min = 0.3; m.scale_max = 1.6; m.angular_velocity_min = -90; m.angular_velocity_max = 90
	var q := PrismMesh.new(); q.size = Vector3(0.012, 0.020, 0.004); var s := StandardMaterial3D.new(); s.albedo_color = Color(0.86, 0.93, 0.98); s.roughness = 0.25; q.material = s
	_chips.process_material = m; _chips.draw_pass_1 = q; _chips.amount = 90; _chips.lifetime = 5.0; _chips.explosiveness = 0.96; _chips.one_shot = true; _chips.emitting = false; _chips.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); add_child(_chips)
	# Its sides are what takes long: one at a time, and what is in store when it is put together is not made again.
	var f := room.game.sim.kettle.floe
	for n in f.full.size(): if f.full[n] == 1 and f.bare(n): for k in MillFloe.SIDES.size(): if f._open(MillFloe.cell(n) + MillFloe.SIDES[k]): _have(n, k); await room.game.ahead.breath()
	show_as(0.0)


## The great pipe overhead still had water in it, and there was air and some warmth here, when it split. So that ran before it froze, and as nothing
## weighs anything here it clung and crept.
func _burst() -> void:
	_spilt.shader = load("res://mill/spilt_ice.gdshader"); _spilt.set_shader_parameter("lumps", Hall.ice().get_shader_parameter("lumps")); var all := (load("res://assets/models/aft/burst.glb") as PackedScene).instantiate()
	for one: Array in [[MeshInstance3D.new(), "BurstPipe"], [_ran, "BurstRun"]]: var m: MeshInstance3D = one[0]; m.mesh = (all.find_child(one[1]) as MeshInstance3D).mesh; m.position.z = MID; m.material_override = _spilt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m)
	all.free()


## Where a point of the ice would be if it had never been square: the corners all a little out, and the ends grown forward in the middle.
func _warp(p: Vector3) -> Vector3:
	var q := (p - MillFloe.FROM) / MillFloe.SIZE; var c := q.floor(); var f := q - c; var off := Vector3.ZERO
	for k in 8:
		var o := Vector3(k & 1, k >> 1 & 1, k >> 2 & 1); var w := (f.x if o.x > 0.0 else 1.0 - f.x) * (f.y if o.y > 0.0 else 1.0 - f.y) * (f.z if o.z > 0.0 else 1.0 - f.z)
		var h := hash(Vector3i(c + o)); off += w * Vector3((h & 255) / 127.5 - 1.0, (h >> 8 & 255) / 127.5 - 1.0, (h >> 16 & 255) / 127.5 - 1.0)
	off *= OFF; off += Vector3(_lumps.get_noise_3dv(p * 3.0), _lumps.get_noise_3dv(p * 3.0 + Vector3(9, 0, 0)), _lumps.get_noise_3dv(p * 3.0 + Vector3(0, 9, 0))) * 0.035
	var far := MillFloe.FROM.x + MillFloe.MANY.x * MillFloe.SIZE; var mid := 1.0 - Vector2((p.y - 1.0) / 1.3, (p.z - MID) / 1.25).length_squared()
	off.x += BULGE * (mid - 0.35) * (exp(-pow((far - p.x) / 0.35, 2.0)) - exp(-pow((p.x - MillFloe.FROM.x) / 0.35, 2.0)))
	# Two of the seams between blocks lie along something that hangs from the crown: a side cut there keeps clear of it, so that nothing is ever half in the ice.
	for seam: Vector2 in [Vector2(0.0, 0.074), Vector2(0.6, 0.075)]: off.z = lerpf(off.z, seam.y, smoothstep(1.95, 2.10, p.y) * exp(-pow((p.z - MID - seam.x) / 0.12, 2.0)))
	# Where it meets the steel it goes on into it.
	if p.y < 0.01: off.y = -0.05
	if p.y > 2.39: off.y = 0.16
	if absf(p.z - MID) > 1.19: off.z = signf(p.z - MID) * 0.16
	return p + off


## A hot edge cut it square and left every corner of it a little melted. Which way is out of the ice at a place on its face, and as long as that is
## sure: had from how much of a small cube round the place is full. The steel goes on as whatever is beside it.
func _outward(p: Vector3) -> Vector4:
	var f := room.game.sim.kettle.floe; var q := (p - MillFloe.FROM) / MillFloe.SIZE; var c := q.round(); var by_ := ((q - c) * MillFloe.SIZE / ROUND).clamp(-Vector3.ONE, Vector3.ONE); var r := by_ * 0.5 + Vector3.ONE * 0.5; var much := 0.0; var way := Vector3.ZERO
	for k in 8:
		var o := Vector3i(k & 1, k >> 1 & 1, k >> 2 & 1); var by := Vector3i(c) - Vector3i.ONE + o; by.y = clampi(by.y, 0, MillFloe.MANY.y - 1); by.z = clampi(by.z, 0, MillFloe.MANY.z - 1); if not f.has(by): continue
		var w := Vector3(r.x if o.x else 1.0 - r.x, r.y if o.y else 1.0 - r.y, r.z if o.z else 1.0 - r.z); much += w.x * w.y * w.z; way -= Vector3((1.0 if o.x else -1.0) * w.y * w.z, (1.0 if o.y else -1.0) * w.x * w.z, (1.0 if o.z else -1.0) * w.x * w.y)
	way = (way * (Vector3.ONE - by_.abs())).normalized(); return Vector4(way.x, way.y, way.z, much)


## One dot to a block: is it there?
func _dots() -> Array[Image]:
	var out: Array[Image] = []; var f := room.game.sim.kettle.floe; var m := MillFloe.MANY
	for z in m.z:
		var i := Image.create_empty(m.x, m.y, false, Image.FORMAT_R8)
		for x in m.x: for y in m.y: i.set_pixel(x, y, Color.WHITE if f.has(Vector3i(x, y, z)) else Color.BLACK)
		out.append(i)
	return out


## The bubbles are things of their own, behind the face of the ice, so they are bent by it and pass before each other as real ones do.
func _bubbled() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 4; var ends := MillFloe.FROM.x + MillFloe.MANY.x * MillFloe.SIZE
	for k in DRIFTS:
		var turn := rng.randf_range(-0.6, PI + 0.6); var x := rng.randf_range(MillFloe.FROM.x + 0.1, ends - 0.1); var out := Vector3(0, sin(turn), cos(turn)); var side := minf(1.20 / maxf(0.01, absf(out.z)), (1.25 if out.y > 0.0 else 1.12) / maxf(0.01, absf(out.y))); var core := rng.randf() < 0.3
		var mid := Vector3(x, 1.74, MID + 0.12) if core else Vector3(x, 1.15, MID) + out * side * rng.randf_range(0.72, 0.94); var wide := Vector3(rng.randf_range(0.05, 0.22), 0.09, 0.09) if core else Vector3.ONE * rng.randf_range(0.03, 0.10); var big := rng.randf_range(0.0007, 0.0017)
		for j in EACH:
			var p := mid + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * wide; var r := big * exp(rng.randfn(0.0, 0.5)); if Vector2(p.x - LAMP.x, p.z - MID).length() < CLEAR and p.y < 1.5: continue
			var n := MillFloe.at(p); if n < 0: continue
			_in.get_or_add(n, []).append(_lie.size()); _lie.append(Transform3D(Basis(Quaternion(Vector3.UP, (-out + Vector3(0.2, 0, 0)).normalized())) * Basis.from_scale(Vector3(r, r * rng.randf_range(0.8, 2.2), r)), p))
	var ball := SphereMesh.new(); ball.radius = 1.0; ball.height = 2.0; ball.radial_segments = 8; ball.rings = 4; var s := StandardMaterial3D.new(); s.albedo_color = Color(0.68, 0.73, 0.76); s.roughness = 0.35; s.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP; s.backlight_enabled = true; s.backlight = Color(0.30, 0.33, 0.35); ball.material = s
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = ball; m.instance_count = _lie.size(); _bubbles.multimesh = m; _bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _bubbles.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_bubbles)


## All of it that can be seen, and what is bumped into, one box to a block. A side is made once, and again only when something beside it has gone.
func _made() -> void:
	var f := room.game.sim.kettle.floe; _turns = f.turns; var at := PackedVector3Array(); var nors := PackedVector3Array(); var cols := PackedColorArray(); var uvs := PackedVector2Array(); var ids := PackedInt32Array(); var kept := {}
	for c in _body.get_children(): c.queue_free()
	for n in f.full.size():
		if f.full[n] == 0 or not f.bare(n): continue
		var c := MillFloe.cell(n); var x := BoxShape3D.new(); x.size = Vector3.ONE * MillFloe.SIZE; var one := CollisionShape3D.new(); one.shape = x; one.position = MillFloe.middle(n); _body.add_child(one)
		for k in MillFloe.SIDES.size():
			if not f._open(c + MillFloe.SIDES[k]): continue
			var key := _have(n, k)
			var side: Array = _sides[key]; kept[key] = side; var from := at.size(); at.append_array(side[0]); nors.append_array(side[1]); uvs.append_array(side[2]); var col := PackedColorArray(); col.resize(side[0].size()); col.fill(Color8(c.x, c.y, c.z)); cols.append_array(col)
			const ROW := 11
			for j in ROW - 1: for i in ROW - 1: var a := from + j * ROW + i; ids.append_array([a, a + ROW, a + 1, a + 1, a + ROW, a + ROW + 1])
	_ran.visible = f.has(RAN_ON); _sides = kept; _left.update(_dots()); _mesh.mesh = null
	if not at.is_empty():
		var all := []; all.resize(Mesh.ARRAY_MAX); all[Mesh.ARRAY_VERTEX] = at; all[Mesh.ARRAY_NORMAL] = nors; all[Mesh.ARRAY_COLOR] = cols; all[Mesh.ARRAY_TEX_UV] = uvs; all[Mesh.ARRAY_INDEX] = ids; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); _mesh.mesh = m
	for n: int in _in:
		if _told and f.full[n] == _had[n]: continue
		for k: int in _in[n]: _bubbles.multimesh.set_instance_transform(k, _lie[k] if f.full[n] == 1 else Transform3D(Basis.from_scale(Vector3.ZERO), _lie[k].origin))
	_had = f.full.duplicate(); _told = true; _rimed()


## Side k of block n is in store, by what stands round it.
func _have(n: int, k: int) -> Vector3i:
	var f := room.game.sim.kettle.floe; var c := MillFloe.cell(n); var d := MillFloe.SIDES[k]; var round_ := 0; for j in 27: var o := Vector3i(j % 3 - 1, j / 3 % 3 - 1, j / 9 - 1); if o.x * d.x + o.y * d.y + o.z * d.z >= 0 and f.has(c + o): round_ |= 1 << j
	var key := Vector3i(n, k, round_); if not _sides.has(key): _sides[key] = _side(c, d)
	return key


## A pipe never ends at a face of the ice: it goes in through a cuff of rime, wherever that face is by now.
func _rimed() -> void:
	var f := room.game.sim.kettle.floe; var all: Array[Transform3D] = []
	for t in THROUGH:
		for i in MillFloe.MANY.x + 1:
			var p := Vector3(MillFloe.FROM.x + i * MillFloe.SIZE, t.x, MID + t.y); var c := Vector3i(((p - Vector3(0, 0, 0.02) - MillFloe.FROM) / MillFloe.SIZE).floor()); c.x = i
			var q := p; for k in 4: var w := _warp(q); q.y += p.y - w.y; q.z += p.z - w.z
			if f.has(c) != f.has(c - Vector3i(1, 0, 0)): all.append(Transform3D(Basis.from_scale(Vector3(0.040, t.z, t.w)), Vector3(_warp(q).x, p.y, p.z)))
	_cuffs.multimesh.instance_count = all.size(); for k in all.size(): _cuffs.multimesh.set_instance_transform(k, all[k])


## One side of a block: where its corners are, how each lies, and how far each is from the nearest edge either way across it that was cut.
func _side(c: Vector3i, d: Vector3i) -> Array:
	var f := room.game.sim.kettle.floe; var out := Vector3(d); var u := out.cross(Vector3.UP if d.y == 0 else Vector3.RIGHT); var v := out.cross(u); var mid := MillFloe.FROM + (Vector3(c) + Vector3.ONE * 0.5 + out * 0.5) * MillFloe.SIZE; var at := PackedVector3Array(); var nors := PackedVector3Array(); var uvs := PackedVector2Array()
	var cut: Array[bool] = []; for w: Vector3 in [-u, u, -v, v]: cut.append(f._open(c + Vector3i(w.round())))
	for j in ACROSS.size(): for i in ACROSS.size():
		var p := mid + (u * (ACROSS[i] - 0.5) + v * (ACROSS[j] - 0.5)) * MillFloe.SIZE; var o := _outward(p); var n := Vector3(o.x, o.y, o.z); at.append(_warp(p) + n * (o.w - 0.5) * ROUND * 1.66); nors.append(n)
		uvs.append(Vector2(minf(ACROSS[i] if cut[0] else 9.0, 1.0 - ACROSS[i] if cut[1] else 9.0), minf(ACROSS[j] if cut[2] else 9.0, 1.0 - ACROSS[j] if cut[3] else 9.0)) * MillFloe.SIZE)
	return [at, nors, uvs]


## A cutter at one. What comes away is a thing like any other, and has been given a start by the crack.
func hew(n: int, way: Vector3, dt: float) -> void:
	var g := room.game; var id := g.sim.kettle.hew(g.sim, n, dt); if id < 0: return
	g.sim.items[id].turn = Quaternion(Basis(Vector3.RIGHT, (n % 4) * PI * 0.5) * Basis(Vector3.UP, (n / 4 % 4) * PI * 0.5)); g._embody(id); var t: MillItem = g.things[id]; t.add_collision_exception_with(_body); _leaving[t] = [t.position, way * STARTS]; t.angular_velocity = Vector3(randfn(0, 0.05), randfn(0, 0.05), randfn(0, 0.05))


func hears(at: Vector3) -> void:
	room.game.air.at("crack", at, 0.9, 0.75, 26.0); room.game.air.at("strike", at, 0.35, 0.6, 14.0); room.game.air.tremor = maxf(room.game.air.tremor, 0.12); _chips.position = at - MillKettle.AT; _chips.restart(); _chips.emitting = true


func show_as(dt: float) -> void:
	fellow.show_as(dt); _glow.visible = fellow.visible; _glow.position = fellow.lamp(); _glow.light_energy = 0.9 if not room.game.sim.kettle.fellow.free else 0.45; _spill.visible = fellow.visible and not room.game.sim.kettle.fellow.free
	var f := room.game.sim.kettle.floe; if f.turns != _turns: _made()
	for t: MillItem in _leaving.keys():
		if not is_instance_valid(t): _leaving.erase(t)
		elif _leaving[t][1] != Vector3.ZERO:
			if not t.freeze: t.linear_velocity = _leaving[t][1]; _leaving[t][1] = Vector3.ZERO
		elif t.position.distance_to(_leaving[t][0]) > MillFloe.SIZE * 1.1: t.remove_collision_exception_with(_body); _leaving.erase(t)
	var eye := room.game.camera.global_position; var torch := Vector4(eye.x, eye.y, eye.z, 1.0 if room.game.lamp.visible else 0.0); var lamp := MillKettle.AT + _glow.position
	for m: ShaderMaterial in [_ice, _spilt, Hall.ice()]: m.set_shader_parameter("torch", torch); m.set_shader_parameter("lamp", Vector4(lamp.x, lamp.y, lamp.z, 0.0 if not fellow.visible else 1.7 if not room.game.sim.kettle.fellow.free else 0.6)); m.set_shader_parameter("lamp_hue", LAMP_HUE)
	var some: Array = f.worked.keys(); some.sort_custom(func(a: int, b: int) -> bool: return f.worked[a].length() > f.worked[b].length()); var told: Array[Vector4] = []
	for k in 4: var w := Vector4.ZERO; if k < some.size(): var p := MillKettle.AT + MillFloe.middle(some[k]); w = Vector4(p.x, p.y, p.z, clampf(maxf(f.worked[some[k]].x, f.worked[some[k]].y), 0.0, 1.0)); told.append(w)
	_ice.set_shader_parameter("worked", told)
