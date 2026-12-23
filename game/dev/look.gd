extends SceneTree
## The look test: one bridge, space outside, a laser cutting a rock, seen three ways.
## SHOTS=<folder> writes the stills there.

const SUN := Vector3(0.62, 0.3, -0.35)

func _initialize() -> void:
	await process_frame
	var out := OS.get_environment("SHOTS")
	root.size = Vector2i(1600, 900)
	var world := Node3D.new(); root.add_child(world)
	var env := WorldEnvironment.new(); env.environment = Look.environment(SUN); world.add_child(env)
	world.add_child(Look.sun(SUN))
	var t0 := Time.get_ticks_msec()
	var contents: Array[Control] = []
	for k in 5:
		var f := FillerScreen.new(); f.kind = k; f.seed_value = k * 3; contents.append(f)
	Bridge.build(world, contents)
	print("bridge ms ", Time.get_ticks_msec() - t0)
	var turrets := Exterior.build(world)
	t0 = Time.get_ticks_msec()
	for spec: Array in [[3, Vector3(9, 5, -95), 26.0], [8, Vector3(-70, -14, -190), 34.0], [12, Vector3(95, 26, -260), 40.0], [3, Vector3(-150, 40, -420), 60.0], [8, Vector3(40, -30, -330), 26.0]]:
		var m := MeshInstance3D.new(); m.mesh = Rock.shape(spec[0]); m.material_override = Rock.material()
		m.position = spec[1]; m.scale = Vector3.ONE * spec[2]; m.rotation = Vector3(spec[0], spec[0] * 2, 1); world.add_child(m)
	print("rocks ms ", Time.get_ticks_msec() - t0)
	var hit := Vector3(3, 0, -74)
	for tur in turrets:
		tur.look_at(hit)
		world.add_child(Look.beam(tur.global_transform * Vector3(0, 0.04, -2.3), hit))
	var spark := OmniLight3D.new(); spark.position = hit + Vector3(0, 0, 2); spark.light_color = Color(1, 0.6, 0.3); spark.light_energy = 60; spark.omni_range = 40; world.add_child(spark)
	var cam := Camera3D.new(); cam.position = Bridge.EYE; cam.fov = 78; cam.near = 0.04; cam.far = 4000; world.add_child(cam); cam.make_current()
	var vision := Vision.new(); world.add_child(vision); vision.attach(cam)
	var views := {
		"1-seat-good": [Bridge.EYE, Vector3(-9, 0, 0), 0.12, 0.04, 0.0],
		"2-standing-worn": [Vector3(-1.9, 1.55, 2.6), Vector3(-10, -30, 0), 0.6, 0.12, 0.0],
		"3-scan": [Vector3(-1.9, 1.55, 2.6), Vector3(-10, -30, 0), 0.7, 0.5, 1.0],
		"4-starboard": [Vector3(0.3, 1.5, 0.6), Vector3(-12, -95, 0), 0.3, 0.1, 0.0],
		"5-window": [Vector3(0.0, 1.62, -1.9), Vector3(-4, 0, 0), 0.2, 0.05, 0.0],
	}
	for name: String in views:
		var v: Array = views[name]
		cam.position = v[0]; cam.rotation_degrees = v[1]
		vision.set_state(v[2], v[3], v[4])
		for f in 45: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s.png" % [out, name])
	print("fps ", Performance.get_monitor(Performance.TIME_FPS), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	quit()
