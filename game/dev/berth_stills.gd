extends "res://tests/forty_play.gd"
## Pictures of the going: the boat's cloth passage, the strips, her line drawn in, and the seat for a hoop by the last coil.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [LAMP=0] [TIMES=1] godot -s dev/berth_stills.gd
## name: where one stands, what one looks at, how far she has come in, how far her cloth is out, for how long they have been going through, and the phase.
const Z := MillPorch.AT.z
const VIEWS := {
	"cloth": [Vector3(25.6, 0.05, 105.0), Vector3(25.0, 1.4, 116.0), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"berth": [Vector3(23.4, 0.05, 90.5), Vector3(31.0, 1.5, 114.0), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"near": [Vector3(26.0, 0.05, 111.6), Vector3(27.2, 1.25, Z - 1.2), 1.0, 1.0, 30.0, MillForty.BOARDS],
	"mended": [Vector3(24.7, 0.05, 112.6), Vector3(24.35, 1.15, Z - 1.2), 1.0, 1.0, 30.0, MillForty.BOARDS],
	"claws": [Vector3(23.4, 0.05, 112.5), Vector3(21.9, 1.35, Z - 1.3), 1.0, 1.0, 30.0, MillForty.BOARDS],
	"back": [Vector3(25.2, 0.05, 124.0), Vector3(26.4, 1.3, Z + 1.0), 1.0, 1.0, 40.0, MillForty.BOARDS],
	"above": [Vector3(29.0, 6.4, 106.5), Vector3(26.0, 1.0, Z), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"half": [Vector3(25.6, 0.05, 107.0), Vector3(27.0, 1.3, Z), 1.0, 0.30, 0.0, MillForty.BOARDS],
	"limp": [Vector3(25.6, 0.05, 108.0), Vector3(26.0, 1.3, Z), 1.0, 0.72, 0.0, MillForty.BOARDS],
	"folded": [Vector3(26.2, 0.05, 109.5), Vector3(30.4, 1.3, Z), 1.0, 0.0, 0.0, MillForty.BOARDS],
	"strips": [Vector3(17.6, 0.05, Z), Vector3(21.4, 1.35, Z), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"strip": [Vector3(20.0, 0.05, Z + 0.5), Vector3(21.4, 1.2, Z - 0.1), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"lock": [Vector3(10.9, 0.05, 118.6), Vector3(19.5, 1.2, Z), 1.0, 1.0, 26.0, MillForty.BOARDS],
	"line": [Vector3(24.6, 0.05, 116.4), Vector3(30.0, 1.4, 118.6), 0.97, 0.0, 0.0, MillForty.BOARDS],
	"off": [Vector3(24.6, 0.05, 98.0), Vector3(42.0, 0.6, 115.0), 0.93, 0.0, 72.0, MillForty.WAITS],
	"rail": [Vector3(25.4, 0.05, 111.4), Vector3(27.4, 0.5, 115.0), 1.0, 0.0, 0.0, MillForty.BOARDS],
	"glow": [Vector3(26.0, 0.05, 110.6), Vector3(26.0, 1.3, Z), 1.0, 1.0, 40.0, MillForty.BOARDS],
	"haul": [Vector3(26.6, 0.05, 118.0), Vector3(30.1, -0.4, 115.5), 1.0, 0.0, 0.0, MillForty.BOARDS],
	"ring": [Vector3(28.5, -1.7, 113.7), Vector3(30.1, -0.75, 115.5), 1.0, 0.0, 0.0, MillForty.BOARDS],
	"passes": [Vector3(26.6, 0.05, 116.6), Vector3(27.4, 0.6, 118.1), 1.0, 0.0, 0.0, MillForty.BOARDS],
	"tail": [Vector3(36.0, 6.0, 96.0), Vector3(58.0, -4.0, 118.0), 0.93, 0.0, 72.0, MillForty.WAITS],
	"seat": [Vector3(0.4, -0.95, 2.6), Vector3(0, -0.1, 0), 0.0, 0.0, 0.0, MillForty.HERE],
	"seat2": [Vector3(-1.2, -0.95, 0.9), Vector3(0, 0.0, -0.3), 0.0, 0.0, 0.0, MillForty.HERE],
	"seat3": [Vector3(1.4, -0.95, 1.2), Vector3(0, 0.1, -0.3), 0.0, 0.0, 0.0, MillForty.HERE],
}


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; await _late(); _plant(); _burning(); _there(); _knocks(); await _away(); g.hud.visible = false; var only := OS.get_environment("ONLY").split(",", false); var to := OS.get_environment("SHOTS")
	for name: String in VIEWS:
		if only and name not in only: continue
		var v: Array = VIEWS[name]; var here: Vector3 = v[0]; var there: Vector3 = v[1]; if name.begins_with("seat"): here = MillRing.post(0) * here; there = MillRing.post(0) * there
		if v[2] > 0.0: g.sim.lock.wound = 1.0
		_so(v); await frames(3); await put(here); await face(there); var t := 0.0
		if OS.get_environment("LAMP") == "0" or name in ["strips", "lock", "glow"]: g.lamp.visible = false
		while t < 1.6: t += root.get_process_delta_time(); _so(v, t); g.body.velocity = Vector3.ZERO; await process_frame
		if OS.get_environment("TIMES") == "1": await _times(name, v)
		else: root.get_texture().get_image().save_png("%s/%s.png" % [to, name]); print("shot ", name)
	print("BERTH STILLS, %d errors" % _errors.count); quit()


## So it is, and stays so but for whoever is on the way through.
func _so(v: Array, on := 0.0) -> void: var f := g.sim.forty; f.berth = v[2]; f.cloth = v[3]; f.crossed = v[4] + (on if v[4] > 0.0 and v[5] == MillForty.BOARDS else 0.0); f.phase = v[5]; f.since = 80.0


## What a picture costs the card, with what goes out from her and without, and how much of it her skins take up. The two take turns, twelve short
## lots of each, and the quick frames count: whatever else is at work on the card slows some of them and hastens none.
func _times(name: String, v: Array) -> void:
	var it := root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(it, true); var d := g.dray; var card: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array()]; var cpu: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array()]
	for lot in 24:
		for k in 16:
			_so(v, 1.6); await process_frame; for n: Node3D in [d._cloth, d._cloth._strips, d._taut]: if lot % 2: n.visible = false
			await RenderingServer.frame_post_draw; if k > 5: card[lot % 2].append(RenderingServer.viewport_get_measured_render_time_gpu(it)); cpu[lot % 2].append(RenderingServer.viewport_get_measured_render_time_cpu(it))
	var out: Array[String] = []; for k in 2: card[k].sort(); cpu[k].sort(); out.append("%s %.2f ms, cpu %.2f" % [["with", "without"][k], card[k][card[k].size() / 5], cpu[k][cpu[k].size() / 5]])
	print("TIMES ", name, ": ", "; ".join(out), "; pictures in memory %d MB" % int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0))
