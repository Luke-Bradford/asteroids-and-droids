extends "res://tests/deep_play.gd"
## Pictures of the *Parasol* from outside, as she is seen on the way over from the ship. AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=far,door]
## [LAMP=0, one's own lamp out] [DRIFT=12, so many of each while drifting in slowly: tools/shimmer.py] [TIMES=1, what a picture costs]
## godot --path game -s dev/parasol_stills.gd
## Eye and what it looks at in her own metres; upright field of view; and which way the tear points (degrees from her +x).
const VIEWS := {
	"sun": [Vector3(66, -760, -20), Vector3(0, 0, 0), 72.0, 200.0],
	"far": [Vector3(104, -651, -23), Vector3(0, 20, 0), 30.0, 95.0],
	"mid": [Vector3(122, -420, -30), Vector3(0, 20, 0), 40.0, 40.0],
	"under": [Vector3(78, -208, -35), Vector3(0, 10, 0), 62.0, 118.0],
	"belly": [Vector3(58, -143, -37), Vector3(0, -6, 4), 60.0, 84.0],
	"dark": [Vector3(48, -110, -38), Vector3(4, -8, 0), 72.0, 235.0],
	"side": [Vector3(30, -54, -38), Vector3(2, -8, -10), 72.0, 100.0],
	"door": [Vector3(20, -20, -38), Vector3(5, -5, -25), 72.0, 150.0],
	"name": [Vector3(6, -5.5, -37), Vector3(2.5, -4, -25.6), 60.0, 250.0],
	"board": [Vector3(12.4, -3.7, -31.5), Vector3(9.5, -4.6, -25.6), 72.0, 20.0],
	"over": [Vector3(9, 15, -38), Vector3(12, 0, -10), 72.0, 20.0],
	# Her deck, on either side of where what is there gives way to what stands for it: the two have to look the same.
	"deck": [Vector3(16, 42, -240), Vector3(14, 0, -2), 13.5, 0.0],
	"copy": [Vector3(16, 47, -272), Vector3(14, 0, -2), 11.9, 0.0],
	"porch": [Vector3(7, 10, -24), Vector3(9.2, 0, -21), 72.0, 30.0],
	"hand": [Vector3(-34, -34, 52), Vector3(-4, -6, 24), 62.0, 106.0],
	"shut": [Vector3(-4, -15, 33), Vector3(-7, -8, 27), 70.0, 84.0],
	"arm": [Vector3(-24, -20, -44), Vector3(-34, -5, -17), 62.0, 205.0],
	"edge": [Vector3(20, 20, 84), Vector3(-26, 60, 48), 62.0, 118.0],
}


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; await frames(20); g.dread.wait = 9999.0; for f: String in ["commons", "shoot", "row", "door", "ended", "lit", "board", "cold", "kettle", "bright", "sailed", "hauler", "rock", "moved"]: s.flags[f] = true
	s.voyage.here = MillVoyage.INNER; s.voyage.bound = MillVoyage.INNER; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.power.solve(s); s.worn.append(MillMap.COAT)
	await put(Vector3(24.4, 0.05, 40.0)); await idle(1.5); g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
	var only := OS.get_environment("ONLY").split(",", false); var at := Transform3D(MillParasol.LIE, MillParasol.PLACE); var gl := s.parasol.glare
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(_cam); var air := g.world.environment.duplicate() as Environment; air.fog_enabled = false; air.volumetric_fog_enabled = false; _cam.environment = air; _cam.attributes = g.camera.attributes; _cam.near = 0.03; _cam.far = g.camera.far; _cam.make_current()
	g.lamp.reparent(_cam, false); g.lamp.visible = OS.get_environment("LAMP") != "0"; g.lamp.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for n: String in VIEWS:
		if not only.is_empty() and n not in only: continue
		var v: Array = VIEWS[n]; var a: Vector3 = v[0]; var way: Vector3 = (v[1] as Vector3) - a; _cam.fov = v[2]
		for k in 90: gl.turn = deg_to_rad(v[3]); _look(at, a, way); await process_frame
		await _take(n)
		for k in int(OS.get_environment("DRIFT")): gl.turn = deg_to_rad(v[3]); _look(at, a + way.normalized() * 0.10 * (k + 1) + Vector3(0.02, 0, 0) * (k + 1), way); await process_frame; await _take("%s-%02d" % [n, k])
		if OS.get_environment("TIMES") != "": await _times(n)
	quit()


var _cam := Camera3D.new()
func _look(at: Transform3D, eye: Vector3, way: Vector3) -> void: _cam.global_position = at * eye; _cam.look_at(at * (eye + way), Vector3.UP if absf((at.basis * way).normalized().y) < 0.95 else Vector3.BACK)
func _take(n: String) -> void: await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), n])
func _times(n: String) -> void:
	var id := root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(id, true); var all: Array[float] = []; for k in 60: await process_frame; if k > 9: all.append(RenderingServer.viewport_get_measured_render_time_gpu(id))
	all.sort(); print("%s: %.2f ms on the card, %d things drawn, %.1fk triangles, %.0f MB of pictures" % [n, all[all.size() / 2], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0])
