extends SceneTree
## How the ship feeds itself, piece by piece: the throat, the lance, the sight, rubble.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/intake_stills.gd
const FAR := 200.0
var h := Hall.new()
var cam := Camera3D.new()
var fill := OmniLight3D.new()


func _shot(name: String, at: Vector3, to: Vector3, fov := 55.0, near_light := 0.6) -> void:
	var only := OS.get_environment("ONLY"); if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	cam.fov = fov; cam.look_at_from_position(at, to); fill.position = at + Vector3(0, 0.4, 0); fill.light_energy = near_light; fill.omni_range = maxf(4.0, at.distance_to(to) * 2.0)
	for f in 24: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])


func _lamp(at: Vector3, to: Vector3, col: Color, energy: float, reach := 24.0, wide := 42.0) -> void:
	var l := SpotLight3D.new(); l.light_color = col; l.light_energy = energy; l.spot_range = reach; l.spot_angle = wide; l.light_size = 0.15; l.shadow_enabled = true; root.add_child(l); l.look_at_from_position(at, to)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); root.use_taa = true; root.positional_shadow_atlas_size = 8192; await process_frame
	root.add_child(h); h._load("res://assets/models/throat/throat.glb"); h._load("res://assets/models/intake/intake.glb")
	for n: String in h.pieces:
		for k in (h.pieces[n] as Mesh).get_surface_count(): var q: String = (h.pieces[n] as Mesh).surface_get_material(k).resource_name; if not Hall.PAINTS.has(q) and not Hall.LAMPS.has(q): print("NO SUCH PAINT ", n, " ", q)
	h._load("res://assets/models/mill_hall/mill_hall.glb"); h._load("res://assets/models/rock_side/rock_side.glb"); h.filth = 1.0
	var w := WorldEnvironment.new(); w.environment = Hall.environment(true); w.environment.volumetric_fog_enabled = false; w.environment.ambient_light_energy = 0.40; w.environment.background_color = Color(0.01, 0.012, 0.016); root.add_child(w)
	root.add_child(cam); root.add_child(fill); fill.shadow_enabled = false; cam.far = 400; cam.make_current()
	h.put("Mouth", Vector3.ZERO); h.put("RingHold", Vector3(0, 0, 4.5)); h.put("RingBreak", Vector3(0, 0, 8.5)); h.put("Trunk", Vector3.ZERO)
	for k in 3: if k != 1: h.put(["WallLower0", "", "WallLower1"][k], Vector3(k * 8 - 8, 0, 0))
	for k in 3: h.put("WallUpper%d" % k, Vector3(k * 8 - 8, 0, 0))
	for k in 5: h.put(["Rubble", "Rubble1", "Rubble2"][k % 3], Vector3(-1.6 + k * 0.9, 3.6 + k % 3 * 0.9, 2.2 + k * 1.4), k * 70).scale = Vector3.ONE * (1.6 + k % 3)
	var deck := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(60, 0.1, 40); deck.mesh = b; deck.position = Vector3(0, -0.055, 16); deck.material_override = Hall.paint("deck", false, 0.6); root.add_child(deck)
	_lamp(Vector3(-9, 14, 20), Vector3(0, 4, 6), Color(1, 0.88, 0.72), 40.0, 40.0); _lamp(Vector3(12, 7, 13), Vector3(0, 4, 6), Color(0.75, 0.86, 1.0), 14.0, 30.0); _lamp(Vector3(0, 5, -12), Vector3(0, 4.5, 4), Color(0.80, 0.9, 1.0), 30.0, 40.0)
	await _shot("a-front", Vector3(-3.0, 1.6, 24.0), Vector3(0, 4.4, 0), 55); await _shot("a-side", Vector3(13.5, 3.0, 15.0), Vector3(0, 4.2, 5.0), 60); await _shot("a-near", Vector3(1.5, 1.4, 15.5), Vector3(-0.4, 4.6, 6.0), 72)
	await _shot("a-between", Vector3(5.6, 1.4, 6.6), Vector3(-1.0, 3.6, 6.2), 75); await _shot("a-over", Vector3(6.0, 9.6, 2.4), Vector3(0, 3.6, 5.6), 70); await _shot("a-duct", Vector3(-6.0, 1.6, 19.0), Vector3(-8.0, 6.5, 9.0), 70)
	quit()
