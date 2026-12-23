extends SceneTree
## S-6 under a couple of lamps: standing, its front legs as the player sees them, on a wall, and dead.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/climber_stills.gd
var cam := Camera3D.new()
var fill := OmniLight3D.new()


func _shot(name: String, at: Vector3, to: Vector3, fov := 40.0) -> void:
	var only := OS.get_environment("ONLY")
	if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	cam.fov = fov; cam.look_at_from_position(at, to); fill.position = at + Vector3(0, 0.25, 0)
	for f in 24: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/climber-%s.png" % [OS.get_environment("SHOTS"), name])


func _slab(size: Vector3, at: Vector3) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = size; m.mesh = b; m.position = at; m.material_override = Hall.paint("deck", false, 0.5); root.add_child(m)


func _lamp(at: Vector3, to: Vector3, col: Color, energy: float) -> void:
	var l := SpotLight3D.new(); l.light_color = col; l.light_energy = energy; l.spot_range = 9.0; l.spot_angle = 38; l.light_size = 0.12; l.shadow_enabled = true; root.add_child(l); l.look_at_from_position(at, to)


## Every joint of every leg against the next, for a spread of places a foot might be asked to go. Prints the widest gap, metres.
func _check(c: ClimberModel) -> void:
	var worst := 0.0; var miss := 0.0; var low := INF; var high := 0.0; var chance := RandomNumberGenerator.new(); chance.seed = 6; var was := c.body.transform
	for n in 6000:
		var k := n % 6; var near := n < 3000; var spread := 0.11 if near else 1.2
		c.body.transform = was * Transform3D(Basis.from_euler(Vector3(chance.randf_range(-0.12, 0.12), chance.randf_range(-0.12, 0.12), chance.randf_range(-0.12, 0.12))), Vector3(chance.randf_range(-0.03, 0.03), chance.randf_range(-0.03, 0.03), chance.randf_range(-0.03, 0.03)))
		var to := c.rest(k) + Vector3(chance.randf_range(-1, 1), chance.randf_range(-0.2, 1) if near else chance.randf_range(-1, 1), chance.randf_range(-1, 1)) * spread; var up := (Vector3.UP + Vector3(chance.randf_range(-1, 1), 0, chance.randf_range(-1, 1)) * (0.4 if near else 9.0)).normalized()
		if n == 5999: to = c.body.transform * ClimberModel.HIPS[2]
		c.foot(k, to, up); var l: Dictionary = c._legs[k]; var hip: Transform3D = l.hip.transform; var thigh: Transform3D = l.thigh.transform; var shin: Transform3D = l.shin.transform; var foot: Transform3D = l.foot.transform
		for t: Transform3D in [hip, thigh, shin, foot, l.cyl.transform, l.rod.transform]:
			if not t.is_finite() or absf(absf(t.basis.determinant()) - 1.0) > 0.01: print("BAD ", k, " ", to, " ", up, " ", t)
		worst = maxf(worst, maxf((hip * Vector3(0, 0, -ClimberModel.HIP)).distance_to(thigh.origin), maxf((thigh * Vector3(0, 0, -ClimberModel.THIGH)).distance_to(shin.origin), (shin * Vector3(0, 0, -ClimberModel.SHIN)).distance_to(foot.origin)))); var ram: float = (l.cyl.transform as Transform3D).origin.distance_to((l.rod.transform as Transform3D).origin); low = minf(low, ram); high = maxf(high, ram)
		if near: miss = maxf(miss, (c.body.transform * foot * Vector3(0, -ClimberModel.SOLE, 0)).distance_to(to))
	print("widest gap %.5f, furthest a near foot missed %.5f, ram %.3f to %.3f" % [worst, miss, low, high]); c.body.transform = was
	# And no knee may jump while its foot slides along: a step is 2 mm of foot.
	var jump := 0.0; var where := ""
	for n in 240:
		var k := n % 6; var a := c.rest(k) + Vector3(chance.randf_range(-0.2, 0.2), chance.randf_range(-0.05, 0.25), chance.randf_range(-0.2, 0.2)); var b := c.rest(k) + Vector3(chance.randf_range(-0.2, 0.2), chance.randf_range(-0.05, 0.25), chance.randf_range(-0.2, 0.2)); var steps := int(a.distance_to(b) / 0.002) + 1; var last := Vector3.INF
		for t in steps + 1:
			c.foot(k, a.lerp(b, t / float(steps))); var knee: Vector3 = (c._legs[k].shin as Node3D).position
			if last.is_finite() and knee.distance_to(last) > jump: jump = knee.distance_to(last); where = "%d %s" % [k, a.lerp(b, t / float(steps))]
			last = knee
	print("furthest a knee moved in one step %.4f, foot %s" % [jump, where])
	for k in 6: c.foot(k, c.rest(k))


func _initialize() -> void:
	create_timer(70.0).timeout.connect(func() -> void: print("too slow, giving up"); quit(1))
	root.size = Vector2i(1600, 900); root.use_taa = true; await process_frame
	var w := WorldEnvironment.new(); w.environment = Hall.environment(true); w.environment.volumetric_fog_enabled = false; w.environment.ambient_light_energy = 0.35; w.environment.background_color = Color(0.02, 0.022, 0.026); root.add_child(w); root.add_child(cam); cam.near = 0.02; cam.make_current()
	fill.light_energy = 0.25; fill.omni_range = 4.0; fill.light_color = Color(0.92, 0.96, 1.0); root.add_child(fill)
	_slab(Vector3(8, 0.2, 8), Vector3(0, -0.1, 0)); _slab(Vector3(3, 3, 0.2), Vector3(3.0, 1.5, -1.1)); _lamp(Vector3(-1.3, 2.1, -1.5), Vector3.ZERO, Color(1, 0.90, 0.76), 9.0); _lamp(Vector3(1.8, 1.5, 1.7), Vector3(0, 0.2, 0), Color(0.62, 0.80, 1), 5.0); _lamp(Vector3(1.9, 2.8, 1.2), Vector3(3.0, 1.3, -1), Color(1, 0.90, 0.76), 9.0); _lamp(Vector3(-2.2, 1.9, 1.4), Vector3(-2.8, 0, 0), Color(1, 0.90, 0.76), 9.0)
	var c := ClimberModel.new(); root.add_child(c); c.build(); _check(c); var tris := 0
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count(): tris += int(m.mesh.surface_get_array_index_len(k) / 3.0)
	print("standing: ", tris, " triangles, ", c.find_children("*", "MeshInstance3D", true, false).size(), " pieces")
	await _shot("standing", Vector3(-0.95, 0.62, -1.15), Vector3(0, 0.20, 0)); await _shot("side", Vector3(1.55, 0.42, -0.1), Vector3(0, 0.20, 0)); await _shot("behind", Vector3(0.75, 0.80, 1.0), Vector3(0, 0.22, 0)); await _shot("face", Vector3(-0.12, 0.34, -0.85), Vector3(0, 0.31, -0.2), 36); await _shot("top", Vector3(0.0, 1.5, 0.35), Vector3(0, 0.2, 0), 44)
	await _shot("foot", Vector3(0.12, 0.30, -0.86), Vector3(0.34, 0.10, -0.52), 40)
	# Legs asked for awkward things: folded tight, stretched past their reach, on a slope, on a wall beside it.
	c.foot(0, Vector3(0.26, 0.20, -0.42)); c.foot(1, Vector3(-0.75, 0.30, -0.95), Vector3(0.3, 1, 0.4)); c.foot(3, Vector3(-0.62, 0.22, -0.05), Vector3(1, 0.3, 0)); c.foot(2, Vector3(0.40, 0.05, -0.05), Vector3(-0.5, 1, 0)); c.foot(4, Vector3(0.30, 0.0, 0.75)); await _shot("awkward", Vector3(-0.35, 0.85, -1.35), Vector3(0, 0.22, -0.1), 46)
	for k in 6: c.foot(k, c.rest(k))
	c.own_view(true); var eye := Vector3(0, 0.46, -0.05); await _shot("own", eye, eye + Vector3(0, -sin(deg_to_rad(20)), -cos(deg_to_rad(20))), 72); await _shot("own-foot", eye, Vector3(0.33, 0.16, -0.52), 38)
	c.foot(0, Vector3(0.24, 0.16, -0.60), Vector3(0, 0.4, 1)); c.jaws(1.0); await _shot("own-reach", eye, eye + Vector3(0, -sin(deg_to_rad(20)), -cos(deg_to_rad(20))), 72); c.own_view(false)
	# On the wall: the hull's belly to it, head up, one foot off and one up on a ledge that is not there.
	c.jaws(0.4); c.transform = Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(3.0, 1.3, -1.0)); c.foot(0, Vector3(0.30, 0.0, -0.60)); c.foot(3, Vector3(-0.52, 0.10, -0.10), Vector3(-0.3, 1, 0)); c.foot(5, Vector3(-0.30, 0, 0.55)); c.body.position.z = -0.03; c.body.rotation.y = 0.12
	for k in 6: if k not in [0, 3, 5]: c.foot(k, c.rest(k))
	c.foot(0, Vector3(0.30, 0.0, -0.60)); c.foot(3, Vector3(-0.52, 0.10, -0.10), Vector3(-0.3, 1, 0)); c.foot(5, Vector3(-0.30, 0, 0.55)); await _shot("wall", Vector3(1.9, 1.35, 0.45), Vector3(3.0, 1.25, -0.95), 42)
	var dead := ClimberModel.piece("Husk"); dead.position = Vector3(-2.8, 0, 0); root.add_child(dead); print("husk ", dead.get_aabb()); await _shot("husk", Vector3(-2.1, 0.72, 0.95), Vector3(-2.8, 0.20, 0), 40); await _shot("husk-back", Vector3(-3.5, 0.60, -0.85), Vector3(-2.8, 0.20, 0), 40)
	quit()
