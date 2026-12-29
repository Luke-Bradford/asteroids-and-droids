class_name MillLongWay
extends Node3D
## The Kettle's long way as it is seen: thirty metres of steel, the clear ice that fills a part of it, and a lamp burning in there. Which blocks
## are left is MillFloe's business. This is a child of MillKettleRoom, and everything in it is measured from the sill of her hatch.

## The middle of it, along z, and how far in the lamp is.
const MID := -16.575
const LAMP := Vector3(17.62, 1.02, MID - 0.02)
const LAMP_HUE := Color(1.0, 0.56, 0.24)
const SPILLS := 0.9
## Each side of a block is drawn as so many squares by so many.
const FINE := 5
## How far from square the corners between blocks lie, and how far the ends bulge.
const OFF := 0.075
const BULGE := 0.30
## How far an edge of it is rounded off, in metres to each half of a block that is not there.
const ROUND := 0.85
## How hard a block starts on its way when it comes free, metres a second.
const STARTS := 0.22
## Where the ice has parted inside and not let go, out of the way between the mouth and who is in there: the middle of each break, from her sill, and how big; and which way it lies.
const BREAKS: Array[Vector4] = [Vector4(15.35, 0.85, MID - 0.78, 0.62), Vector4(15.3, 1.80, MID + 0.82, 0.48), Vector4(19.4, 1.55, MID - 0.55, 0.62)]
const LIES: Array[Vector3] = [Vector3(0.90, -0.10, -0.42), Vector3(0.84, 0.20, 0.50), Vector3(0.94, 0.25, 0.20)]
## Air that was in the water, in strings that point the way it froze, from the steel in: round, drawn out, or flat ones one above the other. How many of those, and how far they stay from who is in there.
const STRINGS := 170
const CLEAR := 0.55

var room: MillKettleRoom
var _ice: ShaderMaterial
var _mesh := MeshInstance3D.new()
var _body := StaticBody3D.new()
var _turns := -1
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
var fellow: MillFellowBody


func setup(r: MillKettleRoom) -> void:
	room = r; var hall := r.game.view.hall; var was := hall.filth; hall.filth = 0.45; hall.aired = false; var l := MillKettle.LONG_WAY
	r._put("KettleLong", Vector3(l.position.x, 0, MID), -90.0).reparent(self, false); MillSolid.like(r._put("KettleMouth", Vector3(l.end.x, 0, MID), -90.0)); hall.filth = was; hall.aired = true
	var solid := func(from: Vector3, to: Vector3) -> void: MillSolid.box(self, (to - from).abs(), (from + to) * 0.5)
	solid.call(Vector3(l.position.x - 0.6, -0.3, l.position.z - 0.3), Vector3(l.end.x + 2.0, 0, l.end.z + 0.3)); solid.call(Vector3(l.position.x, l.end.y - 0.08, l.position.z - 0.3), Vector3(l.end.x, l.end.y + 0.3, l.end.z + 0.3))
	for s: float in [-1.0, 1.0]: solid.call(Vector3(l.position.x, 0, MID + s * 1.17), Vector3(l.end.x, 2.6, MID + s * 1.6))
	_ice = Hall.ice().duplicate(); _ice.set_shader_parameter("bends", 0.045); _ice.set_shader_parameter("fogs", 0.05); _ice.set_shader_parameter("throws", 0.13); _ice.set_shader_parameter("drinks", Vector3(0.26, 0.14, 0.11)); _ice.set_shader_parameter("cracks", 1.0); _lumps.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; _lumps.frequency = 0.55; _lumps.seed = 5
	_mesh.material_override = _ice; _mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _mesh.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_mesh); _body.collision_mask = 0; _body.collision_layer = 1 | MillClimb.CLING; _body.set_meta("floe", true); add_child(_body)
	_ice.set_shader_parameter("sill", MillKettle.AT); _ice.set_shader_parameter("breaks", BREAKS); _ice.set_shader_parameter("lies", LIES.map(func(v: Vector3) -> Vector3: return v.normalized())); _left.create(Image.FORMAT_R8, MillFloe.MANY.x, MillFloe.MANY.y, MillFloe.MANY.z, false, _dots()); _ice.set_shader_parameter("left", _left); _bubbled()
	# Whoever it is stands as they were when it met behind them, scraping, with their lamp lit.
	fellow = MillFellowBody.new(); add_child(fellow); fellow.setup(room.game, MillKettle.AT)
	_glow.light_color = LAMP_HUE; _glow.light_energy = 0.9; _glow.omni_range = 4.5; _glow.omni_attenuation = 1.4; _glow.position = LAMP; _glow.light_specular = 0.0; add_child(_glow)
	_spill.light_color = LAMP_HUE; _spill.light_energy = SPILLS; _spill.spot_range = LAMP.x - 3.95; _spill.spot_angle = 17.0; _spill.spot_attenuation = 0.35; _spill.spot_angle_attenuation = 0.5; _spill.light_specular = 0.2; _spill.position = LAMP; _spill.rotation_degrees.y = 90.0; add_child(_spill)
	var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3.ONE * MillFloe.SIZE * 0.5; m.direction = Vector3.LEFT; m.spread = 70.0; m.initial_velocity_min = 0.1; m.initial_velocity_max = 0.9; m.gravity = Vector3.ZERO; m.scale_min = 0.3; m.scale_max = 1.6; m.angular_velocity_min = -90; m.angular_velocity_max = 90
	var q := PrismMesh.new(); q.size = Vector3(0.012, 0.020, 0.004); var s := StandardMaterial3D.new(); s.albedo_color = Color(0.86, 0.93, 0.98); s.roughness = 0.25; q.material = s
	_chips.process_material = m; _chips.draw_pass_1 = q; _chips.amount = 90; _chips.lifetime = 5.0; _chips.explosiveness = 0.96; _chips.one_shot = true; _chips.emitting = false; _chips.visibility_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); add_child(_chips)
	show_as(0.0)


## Where a point of the ice would be if it had never been square: the corners all a little out, and the ends grown forward in the middle.
func _warp(p: Vector3) -> Vector3:
	var q := (p - MillFloe.FROM) / MillFloe.SIZE; var c := q.floor(); var f := q - c; var off := Vector3.ZERO
	for k in 8:
		var o := Vector3(k & 1, k >> 1 & 1, k >> 2 & 1); var w := (f.x if o.x > 0.0 else 1.0 - f.x) * (f.y if o.y > 0.0 else 1.0 - f.y) * (f.z if o.z > 0.0 else 1.0 - f.z)
		var h := hash(Vector3i(c + o)); off += w * Vector3((h & 255) / 127.5 - 1.0, (h >> 8 & 255) / 127.5 - 1.0, (h >> 16 & 255) / 127.5 - 1.0)
	off *= OFF; off += Vector3(_lumps.get_noise_3dv(p * 3.0), _lumps.get_noise_3dv(p * 3.0 + Vector3(9, 0, 0)), _lumps.get_noise_3dv(p * 3.0 + Vector3(0, 9, 0))) * 0.035
	var far := MillFloe.FROM.x + MillFloe.MANY.x * MillFloe.SIZE; var mid := 1.0 - Vector2((p.y - 1.0) / 1.3, (p.z - MID) / 1.25).length_squared()
	off.x += BULGE * (mid - 0.35) * (exp(-pow((far - p.x) / 0.35, 2.0)) - exp(-pow((p.x - MillFloe.FROM.x) / 0.35, 2.0)))
	# Where it meets the steel it goes on into it.
	if p.y < 0.01: off.y = -0.05
	if p.y > 2.39: off.y = 0.16
	if absf(p.z - MID) > 1.19: off.z = signf(p.z - MID) * 0.16
	return p + off + _worn(p)


## Ice that was let grow has no corners. How far a place on its face lies back from where a square one would have it: nothing on the flat, most at
## an edge, and the other way in a nook. Had from how much of what is round there is full. The steel goes on as whatever is beside it.
func _worn(p: Vector3) -> Vector3:
	var f := room.game.sim.kettle.floe; var q := (p - MillFloe.FROM) / MillFloe.SIZE - Vector3.ONE * 0.5; var c := q.floor(); var r := q - c; var much := 0.0; var way := Vector3.ZERO
	for k in 8:
		var o := Vector3i(k & 1, k >> 1 & 1, k >> 2 & 1); var by := Vector3i(c) + o; by.y = clampi(by.y, 0, MillFloe.MANY.y - 1); by.z = clampi(by.z, 0, MillFloe.MANY.z - 1); if not f.has(by): continue
		var w := Vector3(r.x if o.x else 1.0 - r.x, r.y if o.y else 1.0 - r.y, r.z if o.z else 1.0 - r.z); much += w.x * w.y * w.z; way += Vector3((1.0 if o.x else -1.0) * w.y * w.z, (1.0 if o.y else -1.0) * w.x * w.z, (1.0 if o.z else -1.0) * w.x * w.y)
	return way.normalized() * (0.5 - much) * ROUND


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
	for k in STRINGS:
		var turn := rng.randf_range(-0.6, PI + 0.6); var x := rng.randf_range(MillFloe.FROM.x + 0.2, ends - 0.2); var mid := Vector3(x, 1.15, MID); var out := Vector3(rng.randfn(0.0, 0.16), sin(turn), cos(turn)).normalized(); var side := minf(1.12 / maxf(0.01, absf(out.z)), (1.12 if out.y > 0.0 else 1.05) / maxf(0.01, absf(out.y)))
		var off := side * rng.randf_range(0.80, 0.95); var stop := side * rng.randf_range(0.15, 0.55); var sort := rng.randf(); var big := rng.randf_range(0.0016, 0.0032) if sort < 0.3 else rng.randf_range(0.0025, 0.0060) if sort < 0.75 else rng.randf_range(0.007, 0.014); var bow := Vector3(rng.randfn(0, 0.05), rng.randfn(0, 0.05), rng.randfn(0, 0.05))
		while off > stop:
			var t := (side - off) / side; var p := mid + out * off + bow * t * t * 4.0 + Vector3(rng.randfn(0, 0.004), rng.randfn(0, 0.004), rng.randfn(0, 0.004)); var r := big * rng.randf_range(0.5, 1.25); var pull := rng.randf_range(2.5, 6.0) if sort < 0.3 else 1.0 if sort < 0.75 else 0.22
			off -= r * pull * 2.0 + rng.randf_range(0.008, 0.045)
			if Vector2(p.x - LAMP.x, p.z - MID).length() < CLEAR and p.y < 1.5: continue
			_lie.append(Transform3D(Basis(Quaternion(Vector3.UP, out)) * Basis.from_scale(Vector3(r, r * pull, r)), p))
	var ball := SphereMesh.new(); ball.radius = 1.0; ball.height = 2.0; ball.radial_segments = 8; ball.rings = 4; var s := StandardMaterial3D.new(); s.albedo_color = Color(0.68, 0.73, 0.76); s.roughness = 0.35; s.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP; s.backlight_enabled = true; s.backlight = Color(0.30, 0.33, 0.35); ball.material = s
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = ball; m.instance_count = _lie.size(); _bubbles.multimesh = m; _bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _bubbles.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_bubbles)


## All of it that can be seen, and what is bumped into, one box to a block.
func _made() -> void:
	var f := room.game.sim.kettle.floe; _turns = f.turns; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var count := 0
	for c in _body.get_children(): c.queue_free()
	for n in f.full.size():
		if f.full[n] == 0 or not f.bare(n): continue
		var c := MillFloe.cell(n); var x := BoxShape3D.new(); x.size = Vector3.ONE * MillFloe.SIZE; var one := CollisionShape3D.new(); one.shape = x; one.position = MillFloe.middle(n); _body.add_child(one)
		for d in MillFloe.SIDES:
			if not f._open(c + d): continue
			var out := Vector3(d); var u := out.cross(Vector3.UP if d.y == 0 else Vector3.RIGHT); var v := out.cross(u); var mid := MillFloe.middle(n) + out * MillFloe.SIZE * 0.5
			# Where the face goes on into the next block nothing changes. At any other edge the bend dies away, or what is behind is seen torn there.
			var ends: Array[Vector3] = []; for w: Vector3 in [u, -u, v, -v]: var by := c + Vector3i(w.round()); if not (f.has(by) and f._open(by + d)): ends.append(w)
			# One more all round than are drawn, to have from its neighbours how each of them lies.
			var lies: Array[Vector3] = []; const ROW := FINE + 3
			for j in ROW: for i in ROW: lies.append(_warp(mid + (u * (float(i - 1) / FINE - 0.5) + v * (float(j - 1) / FINE - 0.5)) * MillFloe.SIZE))
			for j in FINE + 1: for i in FINE + 1:
				var p := mid + (u * (float(i) / FINE - 0.5) + v * (float(j) / FINE - 0.5)) * MillFloe.SIZE; var n_ := (j + 1) * ROW + i + 1; var a := lies[n_]; var nor := (lies[n_ + 1] - lies[n_ - 1]).cross(lies[n_ + ROW] - lies[n_ - ROW]).normalized(); if nor.dot(out) < 0.0: nor = -nor
				st.set_normal(nor); var still := 1.0; for w in ends: still = minf(still, smoothstep(0.0, 0.42, 0.5 - (p - mid).dot(w) / MillFloe.SIZE))
				st.set_color(Color(1, 0, 0, still)); st.add_vertex(a)
			for j in FINE: for i in FINE:
				var a := count + j * (FINE + 1) + i; for k: int in [a, a + FINE + 1, a + 1, a + 1, a + FINE + 1, a + FINE + 2]: st.add_index(k)
			count += (FINE + 1) * (FINE + 1)
	_mesh.mesh = st.commit() if count > 0 else null; _left.update(_dots())
	for k in _lie.size(): var n := MillFloe.at(_lie[k].origin); _bubbles.multimesh.set_instance_transform(k, _lie[k] if n >= 0 and f.full[n] == 1 else Transform3D(Basis.from_scale(Vector3.ZERO), _lie[k].origin))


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
	for m: ShaderMaterial in [_ice, Hall.ice()]: m.set_shader_parameter("torch", torch); m.set_shader_parameter("lamp", Vector4(lamp.x, lamp.y, lamp.z, 0.0 if not fellow.visible else 1.7 if not room.game.sim.kettle.fellow.free else 0.6)); m.set_shader_parameter("lamp_hue", LAMP_HUE)
	var some: Array = f.worked.keys(); some.sort_custom(func(a: int, b: int) -> bool: return f.worked[a].length() > f.worked[b].length()); var told: Array[Vector4] = []
	for k in 4: var w := Vector4.ZERO; if k < some.size(): var p := MillKettle.AT + MillFloe.middle(some[k]); w = Vector4(p.x, p.y, p.z, clampf(maxf(f.worked[some[k]].x, f.worked[some[k]].y), 0.0, 1.0)); told.append(w)
	_ice.set_shader_parameter("worked", told)
