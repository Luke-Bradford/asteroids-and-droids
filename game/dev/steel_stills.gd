extends SceneTree
## Pictures of steel by itself, whole and cut. SHOTS=<folder> godot -s dev/steel_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; var w := Node3D.new(); root.add_child(w); var e := WorldEnvironment.new(); e.environment = Hall.environment(true); e.environment.ambient_light_energy = 0.5; w.add_child(e); var cam := Camera3D.new(); cam.fov = 50; w.add_child(cam); cam.make_current()
	for l: Array in [[Vector3(2, 3, 3), Color(1, 0.9, 0.75), 9.0], [Vector3(-3, 2, 1), Color(0.6, 0.8, 1), 4.0]]: var o := OmniLight3D.new(); o.position = l[0]; o.light_color = l[1]; o.light_energy = l[2]; o.omni_range = 9; o.shadow_enabled = true; w.add_child(o)
	var floor_ := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(12, 0.1, 8); floor_.mesh = b; floor_.position.y = -0.05; floor_.material_override = Hall.paint("deck"); w.add_child(floor_)
	var y := 0.24; var z := 0.0; var made: Array[MillLength] = []
	for name: String in MillSteel.SHAPES:
		var s := MillSteel.whole([MillSteel.part(name, 3.0)]); var two := MillSteel.cut(s, 0, 0.55); z -= 0.55
		for t in two: var m := MillLength.new(); w.add_child(m); m.setup(null, 1, {"kind": "Steel", "steel": t.steel, "at": Vector3(t.shift.x + (0.18 if t.shift.x > 0 else -0.1), y, z + 1.5), "turn": Quaternion(Vector3.RIGHT, 0.3) if name == "pipe" else Quaternion.IDENTITY}); m.freeze = true; made.append(m); if name in ["girder", "pipe"]: m.glow(m.to_global(Vector3((-0.5 if t.shift.x > 0 else 0.5) * (t.steel.parts[0].l as float), 0, 0)))
	for v: Array in [["a", Vector3(1.6, 1.5, 3.2), Vector3(0, 0.1, 0.2)], ["b", Vector3(0.9, 0.65, 1.9), Vector3(0.55, 0.2, 0.6)]]:
		cam.look_at_from_position(v[1], v[2])
		for k in 30:
			for m in made: m.show_as(Vector3.ZERO, 0.02)
			await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/steel-%s.png" % [OS.get_environment("SHOTS"), v[0]])
	for m in made: m.steel.parts[0].cold = 0.8
	for k in 10:
		for m in made: m.show_as(Vector3.ZERO, 0.02)
		await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/steel-c.png" % OS.get_environment("SHOTS")); quit()
