extends SceneTree
## How the ship feeds itself, piece by piece: the mouth from both sides, the sorter, the lance, the belt, the sight, rubble.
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
	root.size = Vector2i(1280, 720); root.use_taa = true; root.positional_shadow_atlas_size = 8192; await process_frame
	root.add_child(h); h._load("res://assets/models/intake/intake.glb")
	for n: String in h.pieces:
		for k in (h.pieces[n] as Mesh).get_surface_count(): var q: String = (h.pieces[n] as Mesh).surface_get_material(k).resource_name; if not Hall.PAINTS.has(q) and not Hall.LAMPS.has(q): print("NO SUCH PAINT ", n, " ", q)
	h._load("res://assets/models/mill_hall/mill_hall.glb"); h._load("res://assets/models/rock_side/rock_side.glb"); h.filth = 0.8
	var w := WorldEnvironment.new(); w.environment = Hall.environment(true); w.environment.volumetric_fog_enabled = false; w.environment.ambient_light_energy = 0.55; w.environment.background_color = Color(0.03, 0.033, 0.04); root.add_child(w)
	root.add_child(cam); root.add_child(fill); fill.shadow_enabled = false; cam.far = 400; cam.make_current()
	for k in 3: h.put(["WallLower0", "Mouth", "WallLower1"][k], Vector3(k * 8 - 8, 0, 0)); h.put("WallUpper%d" % k, Vector3(k * 8 - 8, 0, 0))
	h.put("Sorter", Vector3.ZERO); h.put("SorterDrum", Vector3(0, 1.5, 1.98)); h.put("Feeder", Vector3(-3.9, 0, 1.6), 0); h.put("Sight", Vector3(5.2, 0, 4.2), 0)
	for k in 5: h.put(["Rubble", "Rubble1", "Rubble2"][k % 3], Vector3(-1.6 + k * 0.8, 1.75, 1.15), k * 70)
	var deck := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(40, 0.1, 30); deck.mesh = b; deck.position = Vector3(0, -0.055, 10); deck.material_override = Hall.paint("deck", false, 0.6); root.add_child(deck)
	_lamp(Vector3(-5, 9, 11), Vector3(0, 3, 0), Color(1, 0.90, 0.76), 26.0); _lamp(Vector3(8, 4, 9), Vector3(0, 3, 0), Color(0.75, 0.86, 1.0), 9.0); _lamp(Vector3(0, 4, -9), Vector3(0, 3, 0), Color(0.80, 0.9, 1.0), 14.0)
	await _shot("a-mouth", Vector3(5.5, 2.6, 10.5), Vector3(0, 3.0, 0), 60); await _shot("a-sorter", Vector3(2.6, 2.7, 5.4), Vector3(-0.5, 1.2, 1.2), 60); await _shot("a-in", Vector3(-1.4, 4.6, 3.6), Vector3(0.6, 3.0, -1.4), 70)
	await _shot("a-belt", Vector3(6.0, 5.0, 14.0), Vector3(-3.9, 4.8, 7.0), 60); await _shot("a-sight", Vector3(6.2, 1.55, 5.6), Vector3(5.2, 0.95, 4.2), 46)
	h.filth = 0.2
	for k in 4: h.put(["HullOut0", "HullOutMouth", "HullOut1", "HullOut2"][k], Vector3(FAR + k * 8 - 8, 0, 0))
	h.put("Mouth", Vector3(FAR, 0, -1.70), 180); var seat := Vector3(FAR, 10.4, 3.2); h.put("LanceFork", seat, 160); var l := h.put("Lance", seat, 160); l.rotate_object_local(Vector3.RIGHT, deg_to_rad(-14))
	_lamp(Vector3(FAR - 20, 26, 26), Vector3(FAR, 5, 0), Color(1.0, 0.95, 0.88), 60.0, 70.0, 50); _lamp(Vector3(FAR + 24, 2, 16), Vector3(FAR + 2, 6, 0), Color(0.62, 0.76, 1.0), 16.0, 50.0, 50)
	await _shot("c-hull", Vector3(FAR + 9, 5, 19), Vector3(FAR, 6.5, 0), 62, 1.0); await _shot("c-near", Vector3(FAR - 5.0, 1.8, 9.0), Vector3(FAR, 4.4, 0), 62, 1.5); await _shot("c-lance", Vector3(FAR - 5.5, 9.4, 9.5), Vector3(FAR + 0.6, 10.0, 3.4), 50, 2.0)
	quit()
