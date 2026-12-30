extends "res://tests/forty_play.gd"
## What the Forty cost: the same view with them and without, turn about, at 1080p, and how much memory they came with.
## AAD_SANDBOX=1 AAD_QUALITY=0|1|2 [SHOTS=<folder>] godot --disable-vsync --path game -s dev/folk_speed.gd

func _initialize() -> void:
	root.size = Vector2i(1920, 1080); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; await _late(); _plant(); _burning(); _there(); _knocks(); RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); var c := Vector3(0, 0, MillView.CREW); await put(c + Vector3(-6.5, 0.05, 4.0)); await frames(60)
	var before := _memory(); for k in MillPeople.BODIES: MillPeople._load(k)
	MillPeople._stills(); for k in 40: MillPeople.cover(true, k); MillPeople.cover(false, k)
	await frames(4); var own := _memory(); print("Their own: %.0f MB of pictures and %.0f MB of shapes" % [own.x - before.x, own.y - before.y]); _opened(40); await frames(60); var after := _memory(); print("quality %d. With them come %.0f MB of pictures and %.0f MB of shapes" % [g.settings.quality, after.x - before.x, after.y - before.y])
	for v: Array in [["way in", c + Vector3(-6.5, 0.05, 4.0), Vector3(3.0, 1.2, 135)], ["garden", c + Vector3(6.0, 0.05, 17.0), Vector3(0, 1.0, 136)], ["counter", c + Vector3(7.6, 0.05, 25.5), Vector3(12.4, 1.1, 130.0)], ["far end", c + Vector3(0.0, 0.05, 41.0), Vector3(0, 1.2, 125)], ["their room", MillFortyRoom.AT + Vector3(0, 0.05, 1.4), MillFortyRoom.AT + Vector3(0, 1.1, 9.0)]]:
		await put(v[1]); await face(v[2]); await frames(40); var with: Array[float] = []; var without: Array[float] = []; var told: Array[float] = []; var alone: Array[float] = []; var tris := Vector2.ZERO
		for turn in 6: for on: bool in [true, false]:
			for p in g.forty.folk: p.visible = on
			for lie: MeshInstance3D in g.forty._covers: lie.visible = on
			await frames(8)
			for k in 24: await process_frame; (with if on else without).append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())); (told if on else alone).append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu())
			var n := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1.0e6; if on: tris.x = n
			else: tris.y = n
		for a: Array[float] in [with, without, told, alone]: a.sort()
		var q := with.size() / 4; print("%-12s %5.2f ms with, %5.2f without: %5.2f; processor %5.2f; %.2f M triangles more" % [v[0], with[q], without[q], with[q] - without[q], told[q] - alone[q], tris.x - tris.y]); for p in g.forty.folk: p.visible = true
	print(MillPeople._made.keys()); quit()


func _memory() -> Vector2: return Vector2(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)) / 1048576.0
