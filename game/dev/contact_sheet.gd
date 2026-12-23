extends SceneTree
## Renders every downloaded model on a grid with its name and size, for choosing parts.
const DIR := "res://assets/models/"
const COLS := 9
func _initialize() -> void:
	await process_frame
	root.size = Vector2i(1800, 1100)
	var world := Node3D.new(); root.add_child(world)
	var env := WorldEnvironment.new(); env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(0.25, 0.27, 0.3)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color.WHITE; env.environment.ambient_light_energy = 0.6
	world.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 35, 0); sun.light_energy = 1.6; world.add_child(sun)
	var names := DirAccess.get_directories_at(DIR)
	var rows := ceili(names.size() / float(COLS))
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = rows * 1.3
	cam.position = Vector3((COLS - 1) * 0.65, -(rows - 1) * 0.65, 20); world.add_child(cam); cam.make_current()
	var i := 0
	for n in names:
		var holder := Node3D.new(); holder.position = Vector3((i % COLS) * 1.3, -(i / COLS) * 1.3, 0); world.add_child(holder)
		var scene: PackedScene = load(DIR + n + "/" + n + ".gltf")
		var inst := scene.instantiate() as Node3D; holder.add_child(inst)
		var box := AABB(); var first := true
		var meshes := 0
		for m: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
			var b := inst.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
			box = b if first else box.merge(b); first = false; meshes += 1
		print("%s size=%.2f,%.2f,%.2f parts=%d" % [n, box.size.x, box.size.y, box.size.z, meshes])
		var s := 0.95 / maxf(box.size.x, maxf(box.size.y, box.size.z))
		inst.scale = Vector3.ONE * s; inst.position = -box.get_center() * s
		holder.rotation_degrees = Vector3(18, 30, 0)
		var l := Label3D.new(); l.text = n.left(26); l.font_size = 22; l.pixel_size = 0.004; l.position = holder.position + Vector3(0, -0.6, 3); world.add_child(l)
		i += 1
	for f in 20: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_environment("SHOT"))
	quit()
