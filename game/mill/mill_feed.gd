class_name MillFeed
extends Node3D
## The ship feeding itself, as it is seen and heard: the lance and its beam, what comes home down it, and the throat, where
## it stops, hangs, is read, and is thrown back out or shaken to sand. What is so is MillIntake's business.

## Where the waste goes out, and which way: by the way it came in.
const SPOUT := Vector3(22.8, 4.5, MillGround.MOUTH)
const OUT := Vector3(0.97, 0.05, 0.22)
## What a piece does and when, in seconds of the ring's full grip: stopped, read, let go of, over between the horns, shaken, gone.
const STOPS := 2.4
const READ := 4.2
const LEAVES := 5.4
const THERE := 7.2
const SHAKES := 7.8
const GONE := 10.4
## How far from the line through the rings the ship's grip can be felt, and how far into the hall.
const WIDE := 3.7
const LIP := 8.8
const MUZZLE := 0.2
const LUMPS: Array[String] = ["Rubble1", "OreIron", "OreCopper", "OreIce"]
const EACH := 4
const ROOM := 120

var game: MillGame
## Which way the head has got round to, on its way to where it is told.
var laid := Vector2.ZERO
var _fork: MeshInstance3D
var _head: MeshInstance3D
var _beam := MeshInstance3D.new()
var _halo := MeshInstance3D.new()
var _spot := MillIntake.MARK
var _glare := OmniLight3D.new()
var _sparks: GPUParticles3D
var _chaff: GPUParticles3D
var _smoke: GPUParticles3D
var _flying: Array[MultiMesh] = []
## Past the way in: {kind, size, t, off, odd, was}, off being how far from the line it hangs.
var _held: Array[Dictionary] = []
## How many of the next to arrive were put in by hand, and so are there already.
var _by_hand := 0
## The light that reads what hangs there, as a sheet and as a glow; and the horns at work: a glow, sparks, and sand.
var _sheet := MeshInstance3D.new()
var _reads := OmniLight3D.new()
var _furnace := OmniLight3D.new()
var _sand: GPUParticles3D
var _motes: GPUParticles3D
var _shook := false
var _spits := 0.0
var _clock := 0.0
## The lance lights its own work, and the spout its own mess. What the pull itself looks like: dust, drawn into lines.
var _lamp := SpotLight3D.new()
var _by_spout := OmniLight3D.new()
var _draws: GPUParticles3D
## Everything too small to follow, coming home along the beam in one long stream: how thick it is just now, and how far it has run.
const GRAINS := 8000
var _stream := ShaderMaterial.new()
var _haze := MeshInstance3D.new()
var _thick := 0.0
var _run := 0.0


func setup(g: MillGame) -> void:
	game = g; laid = g.sim.intake.laid; _fork = _hang("LanceFork"); _head = _hang("Lance")
	for b: Array in [[_beam, 0.045, Color(1.0, 0.90, 0.74), 7.0, 0.8], [_halo, 0.34, Color(1.0, 0.46, 0.15), 0.55, 3.0]]:
		var c := CylinderMesh.new(); c.top_radius = b[1]; c.bottom_radius = b[1]; c.height = 1.0; c.radial_segments = 20; c.rings = 0; c.cap_top = false; c.cap_bottom = false; var m := ShaderMaterial.new(); m.shader = preload("res://mill/beam.gdshader"); m.set_shader_parameter("tint", b[2]); m.set_shader_parameter("strong", b[3]); m.set_shader_parameter("soft", b[4]); c.material = m
		(b[0] as MeshInstance3D).mesh = c; (b[0] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (b[0] as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED; (b[0] as MeshInstance3D).visible = false; add_child(b[0])
	_glare.light_color = Color(1.0, 0.62, 0.32); _glare.omni_range = 34.0; _glare.omni_attenuation = 1.2; _glare.light_size = 0.2; _glare.visible = false; add_child(_glare)
	_sparks = MillSparks.throw(260, 2.2, 9.0, 76.0, 0.045); _sparks.visibility_aabb = AABB(Vector3.ONE * -24, Vector3.ONE * 48); var m0 := _sparks.process_material as ShaderMaterial; m0.set_shader_parameter("pull", Vector3.ZERO); m0.set_shader_parameter("drag", 0.0); m0.set_shader_parameter("heavy", 0.25); m0.set_shader_parameter("wide", 0.12); add_child(_sparks); _waste()
	_lamp.light_color = Color(0.90, 0.95, 1.0); _lamp.light_energy = 38.0; _lamp.spot_range = 170.0; _lamp.spot_angle = 11.0; _lamp.spot_attenuation = 0.75; _lamp.spot_angle_attenuation = 0.8; _lamp.shadow_blur = Hall.SOFT; _lamp.shadow_enabled = true; _lamp.light_volumetric_fog_energy = 0.4; _lamp.visible = false; add_child(_lamp)
	_by_spout.light_color = Color(1.0, 0.74, 0.46); _by_spout.light_energy = 3.0; _by_spout.omni_range = 10.0; _by_spout.position = SPOUT + Vector3(1.4, 1.6, -0.6); _by_spout.visible = false; add_child(_by_spout); _drawn(); _grains()
	var hall := g.view.hall; _throat()
	for k in LUMPS.size(): _flying.append(_many(hall, LUMPS[k]))


func _hang(what: String) -> MeshInstance3D: var m := game.view.hall.put(what, MillIntake.SEAT, 0, true); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(game.rock._outside, false); return MillRock.dress(m)


## Any number of one lump, drawn at once.
func _many(hall: Hall, what: String) -> MultiMesh:
	var mesh := (hall.pieces[what] as ArrayMesh).duplicate() as ArrayMesh
	for k in mesh.get_surface_count(): var name := (hall.pieces[what] as Mesh).surface_get_material(k).resource_name; mesh.surface_set_material(k, Hall.lamp(name) if Hall.LAMPS.has(name) else Hall.paint(name, true, 0.0))
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = mesh; m.instance_count = ROOM; m.visible_instance_count = 0; m.custom_aabb = AABB(Vector3(8, -60, -30), Vector3(150, 130, 150)); var i := MultiMeshInstance3D.new(); i.multimesh = m; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(i); return m


## What works in the throat that no model shows.
func _throat() -> void:
	var c := CylinderMesh.new(); c.top_radius = 3.25; c.bottom_radius = 3.25; c.height = 0.002; c.radial_segments = 48; c.rings = 0; var m := ShaderMaterial.new(); m.shader = preload("res://mill/scan.gdshader"); c.material = m
	_sheet.mesh = c; _sheet.rotation.z = PI / 2; _sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _sheet.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _sheet.visible = false; add_child(_sheet)
	_reads.light_color = Color(0.35, 0.72, 1.0); _reads.light_energy = 5.0; _reads.omni_range = 4.6; _reads.visible = false; add_child(_reads)
	_furnace.light_color = Color(1.0, 0.50, 0.18); _furnace.omni_range = 9.0; _furnace.omni_attenuation = 1.1; _furnace.position = MillHall.BREAK; _furnace.visible = false; add_child(_furnace)
	_sand = MillView.burst(Color(1.0, 0.50, 0.16), 3.2, 420, 1.1, 3.4, 0.0, 0.008); _sand.position = MillHall.BREAK; var p := _sand.process_material as ParticleProcessMaterial; p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; p.emission_sphere_radius = 0.8; p.spread = 180.0; p.flatness = 0.0; p.radial_accel_min = 1.0; p.radial_accel_max = 3.0; add_child(_sand)
	# Grit that never settles: nothing weighs anything in there.
	_motes = MillView.burst(Color(0.62, 0.55, 0.47), 0.55, 260, 9.0, 0.35, 0.0, 0.016); _motes.position = Vector3(15.6, 4.5, MillGround.MOUTH); var q := _motes.process_material as ParticleProcessMaterial; q.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; q.emission_box_extents = Vector3(5.6, 2.1, 2.1); q.spread = 180.0; q.scale_min = 0.4; q.scale_max = 1.5; q.angle_max = 360.0; _motes.transform_align = GPUParticles3D.TRANSFORM_ALIGN_DISABLED; var box := _motes.draw_pass_1 as BoxMesh; var crumb := _crumb(0.009); crumb.surface_set_material(0, box.material); _motes.draw_pass_1 = crumb; add_child(_motes)


func _waste() -> void:
	_chaff = MillView.burst(Color.WHITE, 1.0, 110, 4.5, 15.0, 0.5, 0.02); _chaff.transform_align = GPUParticles3D.TRANSFORM_ALIGN_DISABLED; _chaff.draw_pass_1 = game.rock.pebble; _chaff.position = SPOUT; (_chaff.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; (_chaff.process_material as ParticleProcessMaterial).emission_sphere_radius = 1.6; _chaff.visibility_aabb = AABB(Vector3.ONE * -60, Vector3.ONE * 120); var p := _chaff.process_material as ParticleProcessMaterial; p.direction = OUT; p.spread = 9.0; p.initial_velocity_min = 9.0; p.scale_min = 0.004; p.scale_max = 0.034; p.angle_max = 360.0; _chaff.layers = MillRock.ADRIFT; add_child(_chaff)
	_smoke = game.view.spray.duplicate() as GPUParticles3D; var m := (_smoke.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = OUT; m.spread = 12.0; m.initial_velocity_min = 6.0; m.initial_velocity_max = 10.0; m.damping_min = 0.0; m.damping_max = 0.4; m.gravity = Vector3.ZERO; m.color = Color(0.15, 0.135, 0.12, 0.22); m.scale_min = 0.9; m.scale_max = 3.4; _smoke.process_material = m; _smoke.amount = 46; _smoke.amount_ratio = 1.0; _smoke.lifetime = 1.8; _smoke.position = SPOUT; _smoke.emitting = false; _smoke.visibility_aabb = AABB(Vector3.ONE * -24, Vector3.ONE * 48); add_child(_smoke)


func _drawn() -> void:
	_draws = MillView.burst(Color(0.35, 0.68, 1.0), 0.9, 90, 1.5, 9.0, 0.0, 0.007); _draws.visibility_aabb = AABB(Vector3.ONE * -24, Vector3.ONE * 48); var m := _draws.process_material as ParticleProcessMaterial; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 1.5; m.spread = 3.0; m.initial_velocity_min = 7.0; m.scale_min = 0.6; m.scale_max = 1.8
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.25, 0.8, 1]); var t := GradientTexture1D.new(); t.gradient = fade; m.color_ramp = t; ((_draws.draw_pass_1 as BoxMesh).material as StandardMaterial3D).vertex_color_use_as_albedo = true; add_child(_draws)


## One broken grain, so big from its middle.
static func _crumb(big: float) -> ArrayMesh:
	var t := SurfaceTool.new(); t.begin(Mesh.PRIMITIVE_TRIANGLES); t.set_smooth_group(-1); var ball := SphereMesh.new(); ball.radial_segments = 6; ball.rings = 2; ball.radius = 1.0; ball.height = 1.8; var a := ball.get_mesh_arrays(); var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for k: int in a[Mesh.ARRAY_INDEX]: var v := p[k]; t.add_vertex(v * big * (1.0 + 0.34 * sin(v.x * 5.1 + v.z * 3.7 + v.y * 2.3 + 1.0)))
	t.generate_normals(); return t.commit()


func _grains() -> void:
	var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.mesh = _crumb(1.0); many.instance_count = GRAINS; many.custom_aabb = AABB(Vector3(8, -60, -90), Vector3(170, 140, 260)); for k in GRAINS: many.set_instance_transform(k, Transform3D.IDENTITY)
	_stream.shader = preload("res://mill/stream.gdshader"); var i := MultiMeshInstance3D.new(); i.multimesh = many; i.material_override = _stream; i.layers = MillRock.ADRIFT; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.name = "Stream"; add_child(i)
	var c := CylinderMesh.new(); c.top_radius = 1.5; c.bottom_radius = 0.9; c.height = 1.0; c.radial_segments = 32; c.rings = 0; c.cap_top = false; c.cap_bottom = false; var m := ShaderMaterial.new(); m.shader = preload("res://mill/haze.gdshader"); c.material = m; _haze.mesh = c; _haze.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _haze.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_haze)


# --- what comes -----------------------------------------------------------------------------------

## Something has come in.
func came(kind: int, much: float) -> void:
	var here := _by_hand > 0; if here: _by_hand -= 1
	if _held.size() < 16: var a := randf() * TAU; var wide := sqrt(randf()) * 1.45; _held.append({"kind": kind, "size": clampf(pow(much, 1.0 / 3.0) * 3.0, 0.7, 2.5), "t": STOPS if here else 0.0, "off": Vector3(randf_range(-0.8, 0.8), sin(a) * wide, cos(a) * wide), "odd": randf() * TAU, "was": false})
	if not here: game.rock.stir(Vector2(randf_range(-1.2, 1.2), randf_range(-1.2, 1.2))); game.air.at("thump", Vector3(18.0, 4.0, MillGround.MOUTH), 0.30, randf_range(0.55, 0.8), 30.0)


func jammed(id: int) -> void:
	game._embody(id); var at: Vector3 = game.sim.items[id].at; game.air.at("clank%d" % randi_range(1, 3), at, 1.0, 0.55, 26.0); game.air.at("groan%d" % randi_range(1, 4), at, 0.7, 1.1, 20.0)
	if not game.sim.flags.has("told_jam"): game.sim.flags.told_jam = true; game.hud.tell("Something has welded itself to the ship's throat. The rings by the intake pull less for it.", "warn")


## Ore let go of near the rings is drawn in between them, and once there it is the ship's. Out there it comes along with the rest.
func step(_dt: float) -> void:
	var sim := game.sim; if sim.intake.due: game.rock.lance()
	if sim.intake.pull(sim) <= 0.0: return
	for id: int in game.things.keys():
		var t: MillItem = game.things[id]; if t.kind not in MillGround.ORES or t.carried or t.freeze or t.position.x < LIP or sim.items[id].where != "world": continue
		if t.position.x < 22.2 and t.position.y > 0.9 and Vector2(t.position.y - MillHall.HOLD.y, t.position.z - MillHall.HOLD.z).length() < WIDE:
			var to := Vector3(clampf(t.position.x, MillHall.BREAK.x + 1.9, MillHall.HOLD.x), MillHall.HOLD.y, MillHall.HOLD.z) - t.position
			if to.length() > 1.5: t.sleeping = false; t.linear_velocity = t.linear_velocity.lerp(to.normalized() * 3.5, 0.2)
			elif sim.intake.feed(sim, id): _by_hand += 1; game._forget(id)
		elif t.position.x > MillGround.HULL - 0.6 and t.position.distance_to(Geometry3D.get_closest_point_to_segment(t.position, MillIntake.GAPE, _spot)) < 2.8: t.sleeping = false; t.linear_velocity = t.linear_velocity.lerp((MillIntake.GAPE - t.position).normalized() * 5.0, 0.06)


# --- each frame -----------------------------------------------------------------------------------

func show_as(dt: float) -> void:
	_clock += dt; var sim := game.sim; var it := sim.intake; var cuts := it.cutting(sim); var pull := it.pull(sim); var gap := it.laid - laid
	laid += gap.limit_length(dt * 0.55) if gap.length() > 0.001 else gap
	_spot = _spot.lerp(game.rock.struck, 1.0 - exp(-dt * 7.0)) if cuts else _spot; cuts = cuts and gap.length() < 0.08
	var way := (_spot - MillIntake.SEAT).normalized() if cuts else Vector3(cos(laid.x) * cos(laid.y), sin(laid.y), sin(laid.x) * cos(laid.y)); if game.sighting: way = Vector3(cos(laid.x) * cos(laid.y), sin(laid.y), sin(laid.x) * cos(laid.y))
	_head.basis = Basis.looking_at(way); _fork.basis = Basis.looking_at(Vector3(way.x, 0, way.z).normalized()); _shine(cuts, way); var on := sim.live("lance"); _lamp.visible = on; if on: _lamp.look_at_from_position(MillIntake.SEAT + way * 0.4 + Vector3(0, 1.0, 0), MillIntake.SEAT + way * 24.0)
	_thick = move_toward(_thick, pull if not it.hung.is_empty() else 0.0, dt * 0.25); _run += dt * 0.085 * pull; _stream.set_shader_parameter("thick", _thick); _stream.set_shader_parameter("run", _run); _stream.set_shader_parameter("from", _spot); _stream.set_shader_parameter("to", MillIntake.GAPE); (get_node("Stream") as Node3D).visible = _thick > 0.0; _haze.visible = _thick > 0.0
	if _haze.visible: var line := MillIntake.GAPE - _spot; var y := line.normalized(); var x := y.cross(Vector3.UP).normalized(); _haze.transform = Transform3D(Basis(x, line, x.cross(y)), (MillIntake.GAPE + _spot) * 0.5); var m := (_haze.mesh as CylinderMesh).material as ShaderMaterial; m.set_shader_parameter("strong", 0.13 * _thick); m.set_shader_parameter("run", _run); m.set_shader_parameter("metres", line.length())
	_by_spout.visible = sim.live("intake"); _draws.emitting = pull > 0.0 and not sim.intake.hung.is_empty(); if _draws.emitting: _draws.position = _spot.lerp(MillIntake.GAPE, 0.06); (_draws.process_material as ParticleProcessMaterial).direction = (MillIntake.GAPE - _spot).normalized()
	_spits = maxf(0.0, _spits - dt); _chaff.emitting = _spits > 0.0; _smoke.emitting = _spits > 0.0; _lay_out(dt, pull)


func _shine(cuts: bool, way: Vector3) -> void:
	_beam.visible = cuts; _halo.visible = cuts; _glare.visible = cuts; _sparks.emitting = cuts; if not cuts: return
	var a := MillIntake.SEAT + way * MUZZLE; var end := _spot + way * 1.1; var d := end - a; var long := d.length(); var flick := 0.8 + 0.2 * sin(_clock * 61.0) * sin(_clock * 23.0); var y := d / long; var x := y.cross(Vector3.UP).normalized()
	for b: MeshInstance3D in [_beam, _halo]: b.transform = Transform3D(Basis(x * flick, y * long, x.cross(y) * flick), (a + end) * 0.5)
	_glare.position = _spot - y * 0.5; _glare.light_energy = 9.0 * flick; _sparks.position = _spot - y * 0.15; (_sparks.process_material as ShaderMaterial).set_shader_parameter("aim", -y)


## Every lump there is to see just now, by kind.
func _lay_out(dt: float, pull: float) -> void:
	var n: Array[int] = [0, 0, 0, 0]; var sim := game.sim; var i := 0
	for h in sim.intake.hung:
		# It comes slowly at first and then faster, turning about the line of the pull, its crumbs behind it.
		var done := 1.0 - float(h.left) / float(h.whole); var size := clampf(pow(h.much, 1.0 / 3.0), 0.12, 0.75); i += 1; var line: Vector3 = MillIntake.GAPE - h.from; var side := line.normalized().cross(Vector3.UP).normalized(); var up := side.cross(line.normalized()); var odd := hash(h.from) % 628 * 0.01
		for k in EACH:
			var s := clampf(done - k * 0.035, 0.0, 1.0); s = lerpf(s * s, s, 0.45); var a := odd + k * 1.9 + s * 3.0 + _clock * 0.15; var wide := (0.25 + 0.30 * k) * (1.0 - s * 0.55) * smoothstep(0.0, 0.12, s + 0.04); var spin := Basis(Vector3(sin(odd), cos(odd), 0.4).normalized(), _clock * (0.7 + 0.3 * k) + odd)
			_put(h.kind, n, Transform3D(spin.scaled(Vector3.ONE * size * 1.3 * (1.0 if k == 0 else 0.55 - k * 0.09)), (h.from as Vector3) + line * s + (side * cos(a) + up * sin(a)) * wide))
	_hang_there(dt, pull, n)
	for k in 4: _flying[k].visible_instance_count = n[k]


## What is in the throat: where each piece has got to, the light going over it, and the horns.
func _hang_there(dt: float, pull: float, n: Array[int]) -> void:
	var shaking := false; var reading := false
	for e in _held:
		e.t += dt * pull; var t: float = e.t; var off: Vector3 = e.off; var at := MillHall.HOLD + off; var size: float = e.size; at += Vector3(sin(_clock * 0.5 + e.odd), cos(_clock * 0.41 + e.odd), sin(_clock * 0.37 + e.odd * 2.0)) * 0.07
		if t < STOPS: var s := 1.0 - t / STOPS; at = at.lerp(MillIntake.GAPE + Vector3(1.0, 0, 0) + off * 1.1, s * s)
		elif t < LEAVES: reading = true
		elif e.kind == 0:
			at.x += pow(t - LEAVES, 2.0) * 6.0; if not e.was: e.was = true; _spits = minf(_spits + 1.6, 3.0); game.air.at("motion", Vector3(17.0, 4.0, MillGround.MOUTH), 0.5, 0.45, 26.0)
			if at.x > 70.0: e.t = GONE
		else:
			var s := smoothstep(LEAVES, THERE, t); at = at.lerp(MillHall.BREAK + Vector3(0, off.y, off.z) * 0.35, s)
			if t > SHAKES: var u := (t - SHAKES) / (GONE - SHAKES); shaking = true; at += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.035; size *= 1.0 - u * u
		_put(e.kind, n, Transform3D(Basis(Vector3(sin(e.odd), cos(e.odd), 0.4).normalized(), _clock * 0.35 + e.odd).scaled(Vector3.ONE * size), at))
	_held = _held.filter(func(e: Dictionary) -> bool: return e.t < GONE)
	_sheet.visible = reading and pull > 0.0; _reads.visible = _sheet.visible; if reading: _sheet.position = MillHall.HOLD + Vector3(sin(_clock * 1.3) * 1.5, 0, 0); _reads.position = _sheet.position
	if shaking and not _shook: game.air.at("groan%d" % randi_range(1, 4), MillHall.BREAK, 0.8, 0.6, 40.0)
	_shook = shaking; _furnace.visible = shaking; _sand.emitting = shaking; _motes.emitting = pull > 0.0; if shaking: _furnace.light_energy = 14.0 * (0.8 + 0.2 * sin(_clock * 47.0) * sin(_clock * 19.0))


func _put(kind: int, n: Array[int], at: Transform3D) -> void:
	if n[kind] >= ROOM: return
	_flying[kind].set_instance_transform(n[kind], at); n[kind] += 1


## What the lance itself sees by: over the barrel, looking where it looks.
func sees() -> Transform3D: var b := _head.basis; return Transform3D(b, MillIntake.SEAT + b * Vector3(0, 1.02, -1.45))
