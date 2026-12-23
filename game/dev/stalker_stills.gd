extends SceneTree
## Pictures of the thing in the dark: its shape in plain light, its walk, under a slab, over an edge, and as a player would see it.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=side,walk] godot -s dev/stalker_stills.gd
const STEP := 1.0 / 60.0
const LIMIT := 80.0
var beast: StalkerModel
var camera := Camera3D.new()
var torch := SpotLight3D.new()
var world := WorldEnvironment.new()
var plain: Array[Light3D] = []
var spent := 0


func _initialize() -> void:
	create_timer(LIMIT).timeout.connect(func() -> void: print("ran out of time"); quit(1))
	root.size = Vector2i(1600, 900); root.msaa_3d = Viewport.MSAA_4X; await process_frame
	world.environment = Hall.environment(false); world.environment.volumetric_fog_enabled = false; world.environment.background_mode = Environment.BG_COLOR; world.environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; root.add_child(world); root.add_child(camera); camera.make_current(); camera.fov = 72
	for turn: Array in [[Vector3(-48, 40, 0), 2.6, Color(1, 0.95, 0.88)], [Vector3(-14, 205, 0), 2.2, Color(0.72, 0.85, 1)], [Vector3(35, -30, 0), 0.7, Color(0.9, 0.9, 1)]]: var d := DirectionalLight3D.new(); d.rotation_degrees = turn[0]; d.light_energy = turn[1]; d.light_color = turn[2]; d.shadow_enabled = plain.is_empty(); root.add_child(d); plain.append(d)
	# The player's own lamp, just as mill_game.gd hangs it.
	torch.spot_angle = 34; torch.spot_range = 24; torch.spot_attenuation = 0.9; torch.light_color = Color(0.92, 0.96, 1.0); torch.light_energy = 5.0; torch.shadow_enabled = true; torch.position = Vector3(0.12, 0.10, 0.0); torch.light_specular = 0.25; camera.add_child(torch)
	_block(Vector3(0, -0.1, 0), Vector3(60, 0.2, 60)); beast = StalkerModel.new(); root.add_child(beast); beast.build(); print("points of skin drawn as triangles: ", _triangles())
	await _side(); await _walk(); await _under(); await _edge(); await _seen(); await _holding(); quit()


func _wanted(name: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or name in only.split(",")
func _block(at: Vector3, size: Vector3) -> MeshInstance3D: var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = size; m.mesh = b; m.position = at; var s := StandardMaterial3D.new(); s.albedo_color = Color(0.30, 0.31, 0.32); s.roughness = 0.8; m.material_override = s; root.add_child(m); return m
func _triangles() -> int:
	var n := 0
	for k in beast.skin.mesh.get_surface_count(): n += (beast.skin.mesh.surface_get_arrays(k)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return n
func _light(bright: bool) -> void: for d in plain: d.visible = bright; world.environment.ambient_light_energy = 0.55 if bright else 0.04; world.environment.background_color = Color(0.42, 0.44, 0.46) if bright else Color(0.004, 0.004, 0.005); torch.visible = not bright
func _flat(high: float, at: Vector3, to: Vector3) -> void: camera.projection = Camera3D.PROJECTION_ORTHOGONAL; camera.size = high; camera.look_at_from_position(at, to)
func _eye(at: Vector3, to: Vector3) -> void: camera.projection = Camera3D.PROJECTION_PERSPECTIVE; camera.look_at_from_position(at, to)
func _picture() -> Image:
	for k in 4: await process_frame
	await RenderingServer.frame_post_draw; return root.get_texture().get_image()
func _keep(name: String) -> void: (await _picture()).save_png("%s/stalker-%s.png" % [OS.get_environment("SHOTS"), name])


## A floor at y = 0, as the game's own ray would find it.
func _deck(from: Vector3, way: Vector3) -> Variant:
	if way.y >= -0.001 or from.y < 0.0 or from.y + way.y > 0.0: return null
	return from + way * (from.y / -way.y)


## Walk it from one place to another along a gentle curve. Times what each step costs.
func _go(from: Vector3, to: Vector3, speed: float, sway := 0.25, ground := _deck, up := Vector3.UP) -> void:
	var long := from.distance_to(to); var ahead := (to - from).normalized(); var side := ahead.cross(up); var n := int(long / speed / STEP); var was := from; var t := Time.get_ticks_usec()
	for k in n: var d := long * (k + 1) / n; var at := from + ahead * d + side * sin(d * 1.3) * sway; var way := (at - was).normalized() if at.distance_to(was) > 0.0001 else ahead; was = at; beast.move(Transform3D(Basis.looking_at(way, up), at), STEP, ground)
	spent = (Time.get_ticks_usec() - t) / maxi(n, 1)


func _side() -> void:
	if not _wanted("side"): return
	_light(true); beast.move(Transform3D(Basis.IDENTITY, Vector3(20, 0.36, 20)), STEP, _deck); _go(Vector3(0, 0.36, 3), Vector3(0, 0.36, -0.4), 0.45); print("cost of one move, microseconds: ", spent)
	_flat(1.9, Vector3(-6, 0.75, 0.1), Vector3(0, 0.62, 0.1)); await _keep("1-side"); _eye(Vector3(-1.5, 1.25, -1.9), Vector3(0, 0.28, 0.1)); await _keep("1-quarter"); _flat(2.4, Vector3(0, 6, 0.1), Vector3(0, 0, 0.0999)); await _keep("1-above"); _eye(Vector3(0.35, 0.42, -1.75), Vector3(0, 0.34, 0)); camera.fov = 45; await _keep("1-front"); _eye(Vector3(-0.75, 0.75, 0.35), Vector3(0, 0.36, 0.55)); await _keep("1-hide"); camera.fov = 72


func _walk() -> void:
	if not _wanted("walk"): return
	_light(true); var all := Image.create(1600, 5 * 400, false, Image.FORMAT_RGB8); _go(Vector3(0, 0.36, 5.0), Vector3(0, 0.36, 1.6), 0.8, 0.0)
	for k in 5: _go(Vector3(0, 0.36, 1.6 - k * 0.36), Vector3(0, 0.36, 1.6 - (k + 1) * 0.36), 0.8, 0.0); _flat(2.25, Vector3(-6, 0.95, 0.75), Vector3(0, 0.6, 0.75)); var i: Image = await _picture(); i.convert(Image.FORMAT_RGB8); all.blit_rect(i, Rect2i(0, 330, 1600, 400), Vector2i(0, k * 400))
	all.save_png("%s/stalker-2-walk.png" % OS.get_environment("SHOTS")); _go(Vector3(0, 0.36, 9.0), Vector3(0, 0.36, -0.4), 4.0); _eye(Vector3(-2.3, 0.9, -1.1), Vector3(0, 0.3, 0.2)); await _keep("2-running")


func _under() -> void:
	if not _wanted("under"): return
	_light(false); var slab := _block(Vector3(0, 3.1, 0), Vector3(5, 0.2, 7)); var above := func(from: Vector3, way: Vector3) -> Variant: return from + way * ((3.0 - from.y) / way.y) if way.y > 0.001 and from.y < 3.0 and from.y + way.y > 3.0 else null
	beast.move(Transform3D(Basis.IDENTITY, Vector3(20, 0.36, 20)), STEP, _deck); _go(Vector3(0, 2.64, 2.4), Vector3(0, 2.64, -0.4), 0.5, 0.25, above, Vector3.DOWN); _eye(Vector3(-1.7, 1.5, -1.9), Vector3(0, 2.6, 0.1)); await _keep("3-under"); slab.free()


## Up over the lip of a walkway: from its wall on to its top. The surface turns a corner and so must the back.
func _edge() -> void:
	if not _wanted("edge"): return
	_light(false); var slab := _block(Vector3(0, 1.0, 2.0), Vector3(6, 2.0, 4.0)); var solid := func(from: Vector3, way: Vector3) -> Variant: var hit: Variant = AABB(Vector3(-3, 0, 0), Vector3(6, 2, 4)).intersects_segment(from, from + way); return hit if hit is Vector3 else _deck(from, way)
	beast.move(Transform3D(Basis.IDENTITY, Vector3(20, 0.36, 20)), STEP, _deck); var line := Curve3D.new(); line.add_point(Vector3(0, 0.1, -0.36)); line.add_point(Vector3(0, 1.95, -0.36), Vector3.ZERO, Vector3(0, 0.30, 0)); line.add_point(Vector3(0, 2.36, 0.1), Vector3(0, 0, -0.30), Vector3.ZERO); line.add_point(Vector3(0, 2.36, 3))
	for k in 220: var d := 1.0 + k * 0.0078; var a := line.sample_baked(d, true); var b := line.sample_baked(d + 0.05, true); var way := (b - a).normalized(); beast.move(Transform3D(Basis.looking_at(way, Vector3.RIGHT.cross(way) * -1.0), a), STEP, solid)
	_eye(Vector3(-2.4, 2.1, -2.0), Vector3(0, 1.85, 0.1)); camera.fov = 50; await _keep("4-edge"); camera.fov = 72; slab.free()


func _seen() -> void:
	if not _wanted("seen"): return
	# The end of an aisle: something to either side, and a wall behind for a shape to show against.
	for at: Vector3 in [Vector3(-3.4, 1.2, 5), Vector3(3.6, 1.2, 4), Vector3(0, 2.5, -3.2)]: _block(at, Vector3(2.4, 2.4, 6) if at.z > 0 else Vector3(16, 5, 0.3))
	_light(false); beast.move(Transform3D(Basis.IDENTITY, Vector3(20, 0.36, 20)), STEP, _deck); _go(Vector3(-3.4, 0.36, 0.0), Vector3(0.6, 0.36, 0.5), 0.7); var eye := Vector3(0.4, 1.62, 12.5); _look_round(eye); _eye(eye, Vector3(0, 0.9, 0)); var i: Image = await _picture(); i.save_png("%s/stalker-5-seen.png" % OS.get_environment("SHOTS")); _close(i, "5-seen-close")
	_eye(Vector3(1.5, 1.1, 2.3), Vector3(0.40, 0.30, 0.5)); camera.fov = 40; await _keep("5-near"); camera.fov = 72; _eye(eye, Vector3(0, 0.9, 0))
	torch.position = Vector3(0.12, 4.0, 0.0); torch.rotation.x = -0.30; i = await _picture(); _close(i, "5-seen-lamp-elsewhere"); torch.position = Vector3(0.12, 0.10, 0.0); torch.rotation.x = 0.0


## It stops and turns its front to whoever is there.
func _look_round(eye: Vector3) -> void:
	var at := beast.global_transform; beast.look_at_point(eye)
	for k in 90: beast.move(Transform3D(Basis(Vector3.UP, -1.15 * minf(k / 80.0, 1.0)) * at.basis, at.origin), STEP, _deck)
	beast.still(true); for k in 30: beast.move(beast.global_transform, STEP, _deck)
	beast.still(false); beast.look_at_point(null)


func _close(i: Image, name: String) -> void: var c := i.get_region(Rect2i(500, 330, 600, 340)); c.resize(1800, 1020, Image.INTERPOLATE_LANCZOS); c.save_png("%s/stalker-%s.png" % [OS.get_environment("SHOTS"), name])


func _holding() -> void:
	if not _wanted("hold"): return
	_light(true); var thing := _block(Vector3.ZERO, Vector3(0.12, 0.09, 0.16)); beast.move(Transform3D(Basis.IDENTITY, Vector3(20, 0.36, 20)), STEP, _deck); beast.hold(thing); beast.look_at_point(Vector3(-0.4, 0.05, -1.1)); _go(Vector3(0, 0.36, 2), Vector3(0, 0.36, -0.4), 0.5, 0.1); _eye(Vector3(-0.75, 0.42, -0.95), Vector3(0, 0.27, -0.3)); camera.fov = 50; await _keep("6-hold"); beast.hold(null)
