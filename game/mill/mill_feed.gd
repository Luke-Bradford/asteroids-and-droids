class_name MillFeed
extends Node3D
## The ship feeding itself, as it is seen and heard: the lance and its beam, what hangs in the pull and flies in by the
## mouth, the teeth, the belt up to the mill, and the waste going out along the hull. What is so is MillIntake's business.

## Where the waste leaves the hull, and which way.
const SPOUT := Vector3(22.94, 3.98, MillGround.MOUTH + 3.52)
const OUT := Vector3(0.86, 0.40, 0.44)
## The belt, in the feeder's own space: its length, how steep, how fast, and how far apart its slats are.
const LONG := 14.65
const SLOPE := 0.657
const PACE := 1.15
const SLATS := 0.62
## Where the front of the sorter is, over which the pull reaches a little way into the hall.
const LIP := 17.4
const MUZZLE := 3.6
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
var _drum: MeshInstance3D
var _turned := 0.0
var _slats := MultiMeshInstance3D.new()
var _ran := 0.0
var _flying: Array[MultiMesh] = []
## Past the mouth: {kind, size, t} on the bars, and {kind, size, s, x} on the belt.
var _down: Array[Dictionary] = []
var _belt: Array[Dictionary] = []
var _spits := 0.0
var _clock := 0.0
## The lance lights its own work, and the spout its own mess. What the pull itself looks like: dust, drawn into lines.
var _lamp := SpotLight3D.new()
var _by_spout := OmniLight3D.new()
var _draws: GPUParticles3D


func setup(g: MillGame) -> void:
	game = g; laid = g.sim.intake.laid; _fork = _hang("LanceFork"); _head = _hang("Lance")
	for b: Array in [[_beam, 0.028, Color(1.0, 0.93, 0.80), 1.0], [_halo, 0.11, Color(1.0, 0.55, 0.22), 0.16]]:
		var c := CylinderMesh.new(); c.top_radius = b[1]; c.bottom_radius = b[1]; c.height = 1.0; c.radial_segments = 12; c.rings = 0; c.cap_top = false; c.cap_bottom = false; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.albedo_color = Color(b[2], b[3]); m.emission_enabled = true; m.emission = b[2]; m.emission_energy_multiplier = 3.0 * b[3]; m.disable_receive_shadows = true; c.material = m
		(b[0] as MeshInstance3D).mesh = c; (b[0] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (b[0] as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED; (b[0] as MeshInstance3D).visible = false; add_child(b[0])
	_glare.light_color = Color(1.0, 0.62, 0.32); _glare.omni_range = 13.0; _glare.omni_attenuation = 1.2; _glare.light_size = 0.2; _glare.visible = false; add_child(_glare)
	_sparks = MillView.burst(Color(1.0, 0.62, 0.26), 6.0, 70, 0.9, 7.0, 3.0, 0.014); _sparks.visibility_aabb = AABB(Vector3.ONE * -8, Vector3.ONE * 16); add_child(_sparks); _waste()
	_lamp.light_color = Color(0.90, 0.95, 1.0); _lamp.light_energy = 38.0; _lamp.spot_range = 44.0; _lamp.spot_angle = 31.0; _lamp.spot_attenuation = 0.75; _lamp.spot_angle_attenuation = 0.8; _lamp.light_size = 0.12; _lamp.shadow_enabled = true; _lamp.light_volumetric_fog_energy = 0.4; _lamp.visible = false; add_child(_lamp)
	_by_spout.light_color = Color(1.0, 0.74, 0.46); _by_spout.light_energy = 3.0; _by_spout.omni_range = 10.0; _by_spout.position = SPOUT + Vector3(1.4, 1.6, -0.6); _by_spout.visible = false; add_child(_by_spout); _drawn()
	var hall := g.view.hall; _drum = hall.put("SorterDrum", Vector3(17.92, 1.5, MillGround.MOUTH), -90, true); _drum.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _slatted(hall)
	for k in LUMPS.size(): _flying.append(_many(hall, LUMPS[k]))


func _hang(what: String) -> MeshInstance3D: var m := game.view.hall.put(what, MillIntake.SEAT, 0, true); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = MillRock.SHADE; m.reparent(game.rock._outside, false); return m


## Any number of one lump, drawn at once.
func _many(hall: Hall, what: String) -> MultiMesh:
	var mesh := (hall.pieces[what] as ArrayMesh).duplicate() as ArrayMesh; 
	for k in mesh.get_surface_count(): var name := (hall.pieces[what] as Mesh).surface_get_material(k).resource_name; mesh.surface_set_material(k, Hall.lamp(name) if Hall.LAMPS.has(name) else Hall.paint(name, true, 0.0))
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = mesh; m.instance_count = ROOM; m.visible_instance_count = 0; m.custom_aabb = AABB(Vector3(8, -4, 24), Vector3(45, 26, 40)); var i := MultiMeshInstance3D.new(); i.multimesh = m; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(i); return m


func _slatted(hall: Hall) -> void:
	var b := BoxMesh.new(); b.size = Vector3(0.94, 0.045, 0.05); b.material = Hall.paint("iron", true, 0.0); var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = b; m.instance_count = int(LONG / SLATS); _slats.multimesh = m; _slats.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _slats.transform = MillHall.FEEDER; hall.add_child(_slats); _run_belt(0.0)


## Up the belt so many metres, in the feeder's own space.
static func _up(s: float, side := 0.0, over := 0.0) -> Transform3D: var b := Basis(Vector3.RIGHT, -SLOPE); return Transform3D(b, Vector3(0, 0.62, 0) + b * Vector3(side, 0.20 + over, s))


func _run_belt(by: float) -> void:
	_ran = fmod(_ran + by, SLATS); for k in _slats.multimesh.instance_count: _slats.multimesh.set_instance_transform(k, _up(_ran + k * SLATS))


func _waste() -> void:
	_chaff = MillView.burst(Color.WHITE, 1.0, 110, 4.5, 15.0, 0.5, 0.02); _chaff.transform_align = GPUParticles3D.TRANSFORM_ALIGN_DISABLED; _chaff.draw_pass_1 = MillRock._splinter(); _chaff.position = SPOUT; _chaff.visibility_aabb = AABB(Vector3.ONE * -60, Vector3.ONE * 120); var p := _chaff.process_material as ParticleProcessMaterial; p.direction = OUT; p.spread = 5.5; p.initial_velocity_min = 9.0; p.scale_min = 3.0; p.scale_max = 13.0; p.angle_max = 360.0; add_child(_chaff)
	_smoke = game.view.spray.duplicate() as GPUParticles3D; var m := (_smoke.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.direction = OUT; m.spread = 7.0; m.initial_velocity_min = 6.0; m.initial_velocity_max = 10.0; m.damping_min = 0.0; m.damping_max = 0.4; m.gravity = Vector3.ZERO; m.color = Color(0.40, 0.36, 0.32, 0.5); m.scale_min = 0.7; m.scale_max = 2.6; _smoke.process_material = m; _smoke.amount = 46; _smoke.amount_ratio = 1.0; _smoke.lifetime = 1.8; _smoke.position = SPOUT; _smoke.emitting = false; _smoke.visibility_aabb = AABB(Vector3.ONE * -24, Vector3.ONE * 48); add_child(_smoke)


func _drawn() -> void:
	_draws = MillView.burst(Color(0.35, 0.68, 1.0), 0.9, 90, 1.5, 9.0, 0.0, 0.007); _draws.visibility_aabb = AABB(Vector3.ONE * -24, Vector3.ONE * 48); var m := _draws.process_material as ParticleProcessMaterial; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 1.5; m.spread = 3.0; m.initial_velocity_min = 7.0; m.scale_min = 0.6; m.scale_max = 1.8
	var fade := Gradient.new(); fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)]); fade.offsets = PackedFloat32Array([0, 0.25, 0.8, 1]); var t := GradientTexture1D.new(); t.gradient = fade; m.color_ramp = t; ((_draws.draw_pass_1 as BoxMesh).material as StandardMaterial3D).vertex_color_use_as_albedo = true; add_child(_draws)


# --- what comes -----------------------------------------------------------------------------------

## Something has come in by the mouth.
func came(kind: int, much: float) -> void:
	var size := clampf(pow(much, 1.0 / 3.0) * 2.0, 0.4, 1.4); if _down.size() < 30: _down.append({"kind": kind, "size": size, "t": 0.0, "z": randf_range(-1.7, 1.7)})
	game.air.at("grit%d" % randi_range(1, 3), Vector3(19.0, 2.0, MillGround.MOUTH), 0.35, 0.6, 14.0)
	if kind == 0: _spits = minf(_spits + 1.3, 2.5)


func jammed(id: int) -> void:
	game._embody(id); var at: Vector3 = game.sim.items[id].at; game.air.at("clank%d" % randi_range(1, 3), at, 1.0, 0.55, 26.0); game.air.at("groan%d" % randi_range(1, 4), at, 0.7, 1.1, 20.0)
	if not game.sim.flags.has("told_jam"): game.sim.flags.told_jam = true; game.hud.tell("Something is caught in the ship's teeth.", "warn")


## Ore lying near the pull comes with it, and what lands on the grate is swallowed.
func step(_dt: float) -> void:
	var sim := game.sim; if sim.intake.due: game.rock.lance()
	if sim.intake.pull(sim) <= 0.0: return
	for id: int in game.things.keys():
		var t: MillItem = game.things[id]; if t.kind not in MillGround.ORES or t.carried or t.freeze or t.position.x < LIP - 0.9 or sim.items[id].where != "world": continue
		if absf(t.position.z - MillGround.MOUTH) < 2.7 and t.position.x < 22.2 and t.position.y > 1.0 and t.position.y < 6.5:
			# Held up to the lip, it is drawn over it; past the lip it is gone.
			if t.position.x < LIP: t.sleeping = false; t.linear_velocity = t.linear_velocity.lerp((Vector3(18.4, 2.6, t.position.z) - t.position).normalized() * 3.5, 0.2)
			elif sim.intake.feed(sim, id): game._forget(id)
		elif t.position.x > MillGround.HULL - 0.6 and t.position.distance_to(Geometry3D.get_closest_point_to_segment(t.position, MillIntake.GAPE, _spot)) < 2.8: t.sleeping = false; t.linear_velocity = t.linear_velocity.lerp((MillIntake.GAPE - t.position).normalized() * 5.0, 0.06)


# --- each frame -----------------------------------------------------------------------------------

func show_as(dt: float) -> void:
	_clock += dt; var sim := game.sim; var it := sim.intake; var cuts := it.cutting(sim); var pull := it.pull(sim); var gap := it.laid - laid
	laid += gap.limit_length(dt * 0.55) if gap.length() > 0.001 else gap
	_spot = _spot.lerp(game.rock.struck, 1.0 - exp(-dt * 7.0)) if cuts else _spot; cuts = cuts and gap.length() < 0.08
	var way := (_spot - MillIntake.SEAT).normalized() if cuts else Vector3(cos(laid.x) * cos(laid.y), sin(laid.y), sin(laid.x) * cos(laid.y)); if game.sighting: way = Vector3(cos(laid.x) * cos(laid.y), sin(laid.y), sin(laid.x) * cos(laid.y))
	_head.basis = Basis.looking_at(way); _fork.basis = Basis.looking_at(Vector3(way.x, 0, way.z).normalized()); _shine(cuts, way); var on := sim.live("lance"); _lamp.visible = on; if on: _lamp.look_at_from_position(MillIntake.SEAT + way * 0.4 + Vector3(0, 1.0, 0), MillIntake.SEAT + way * 24.0)
	_by_spout.visible = sim.live("intake"); _draws.emitting = pull > 0.0 and not sim.intake.hung.is_empty(); if _draws.emitting: _draws.position = _spot.lerp(MillIntake.GAPE, 0.06); (_draws.process_material as ParticleProcessMaterial).direction = (MillIntake.GAPE - _spot).normalized()
	_turned += dt * 2.6 * pull; _drum.basis = Basis(Vector3.UP, -PI / 2) * Basis(Vector3.RIGHT, _turned); if pull > 0.0: _run_belt(dt * PACE * pull)
	_spits = maxf(0.0, _spits - dt); _chaff.emitting = _spits > 0.0; _smoke.emitting = _spits > 0.0; _lay_out(dt, pull)


func _shine(cuts: bool, way: Vector3) -> void:
	_beam.visible = cuts; _halo.visible = cuts; _glare.visible = cuts; _sparks.emitting = cuts; if not cuts: return
	var a := MillIntake.SEAT + way * MUZZLE; var d := _spot - a; var long := d.length(); var flick := 0.8 + 0.2 * sin(_clock * 61.0) * sin(_clock * 23.0); var y := d / long; var x := y.cross(Vector3.UP).normalized()
	for b: MeshInstance3D in [_beam, _halo]: b.transform = Transform3D(Basis(x * flick, y * long, x.cross(y) * flick), (a + _spot) * 0.5)
	_glare.position = _spot - y * 0.5; _glare.light_energy = 9.0 * flick; _sparks.position = _spot - y * 0.15; (_sparks.process_material as ParticleProcessMaterial).direction = -y


## Every lump there is to see just now, by kind.
func _lay_out(dt: float, pull: float) -> void:
	var n: Array[int] = [0, 0, 0, 0]; var sim := game.sim; var i := 0
	for h in sim.intake.hung:
		# It comes slowly at first and then faster, turning about the line of the pull, its crumbs behind it.
		var done := 1.0 - float(h.left) / float(h.whole); var size := clampf(pow(h.much, 1.0 / 3.0), 0.12, 0.75); i += 1; var line: Vector3 = MillIntake.GAPE - h.from; var side := line.normalized().cross(Vector3.UP).normalized(); var up := side.cross(line.normalized()); var odd := hash(h.from) % 628 * 0.01
		for k in EACH:
			var s := clampf(done - k * 0.035, 0.0, 1.0); s = lerpf(s * s, s, 0.45); var a := odd + k * 1.9 + s * 3.0 + _clock * 0.15; var wide := (0.25 + 0.30 * k) * (1.0 - s * 0.55) * smoothstep(0.0, 0.12, s + 0.04); var spin := Basis(Vector3(sin(odd), cos(odd), 0.4).normalized(), _clock * (0.7 + 0.3 * k) + odd)
			_put(h.kind, n, Transform3D(spin.scaled(Vector3.ONE * size * 3.0 * (1.0 if k == 0 else 0.42 - k * 0.07)), (h.from as Vector3) + line * s + (side * cos(a) + up * sin(a)) * wide))
	for e in _down:
		e.t += dt * 1.5 * maxf(pull, 0.3); var t: float = e.t; var at := MillIntake.GAPE.lerp(Vector3(19.3, 2.35, MillGround.MOUTH + e.z), minf(t, 1.0)) - Vector3(0, sin(minf(t, 1.0) * PI) * -0.25, 0); if t > 1.0: at = Vector3(19.3, 2.2, MillGround.MOUTH + e.z).lerp(Vector3(18.2, 1.35, MillGround.MOUTH + e.z), t - 1.0)
		_put(e.kind, n, Transform3D(Basis(Vector3(0.3, 0.2, 1.0).normalized(), t * 4.0).scaled(Vector3.ONE * e.size * (1.0 - 0.6 * maxf(0.0, t - 1.0))), at)); if t >= 2.0 and e.kind > 0 and _belt.size() < 60: for k in 3: _belt.append({"kind": e.kind, "size": randf_range(0.55, 0.95), "s": 0.1 - k * 0.45 - randf() * 0.2, "x": randf_range(-0.26, 0.26), "a": randf() * TAU})
	_down = _down.filter(func(e: Dictionary) -> bool: return e.t < 2.0)
	for e in _belt: e.s += dt * PACE * pull; if e.s > 0.0: _put(e.kind, n, MillHall.FEEDER * _up(e.s, e.x, 0.12) * Transform3D(Basis(Vector3.UP, e.a).scaled(Vector3.ONE * e.size), Vector3.ZERO))
	_belt = _belt.filter(func(e: Dictionary) -> bool: return e.s < LONG - 0.35)
	for k in 4: _flying[k].visible_instance_count = n[k]


func _put(kind: int, n: Array[int], at: Transform3D) -> void:
	if n[kind] >= ROOM: return
	_flying[kind].set_instance_transform(n[kind], at); n[kind] += 1


## What the lance itself sees by: over the barrel, looking where it looks.
func sees() -> Transform3D: var b := _head.basis; return Transform3D(b, MillIntake.SEAT + b * Vector3(0, 1.02, -1.45))
