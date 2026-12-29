extends "res://tests/deep_play.gd"
## Pictures of Long Tom, from wherever somebody can really be: the ship's mouth, the line across, the still point, the shaft and the Pour.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a-,b] [COST=1] godot --disable-vsync -s dev/tom_stills.gd      COST: no pictures, the card's time alone

## As told from the ship, how far out from the still point toward her mouth, how far to its side, and how it is turned: 0 is upright.
const OUT := [["a-mouth", INF, 0.6, 72.0], ["b-mouth-level", INF, 1.75, 72.0], ["c-glass", INF, 0.6, 24.0], ["d-glass-back", INF, 3.9, 24.0], ["e-line-240", 240.0, 0.9, 72.0], ["f-line-110", 110.0, 0.35, 72.0], ["g-line-40", 40.0, 0.2, 72.0]]
## From the still point: where the feet are, what is looked at, how it is turned.
const IN := [["h-ring", Vector3(0, -1, 13.0), Vector3.ZERO, 0.8], ["i-thrown", Vector3(30, -146, 44), Vector3(0, -112, 0), 2.6], ["j-beside", Vector3(-46, -84, 30), Vector3(0, -112, 0), 0.6], ["k-under", Vector3.ZERO, Vector3(0.5, -60, 0.2), 2.4], ["l-up", Vector3.ZERO, Vector3(0.4, 60, 0.3), 2.4],
	["m-landing-1", Vector3(-1.5, -17.95, 2.0), Vector3(2.5, -17.0, -2.0), 1.1], ["n-landing-4", Vector3(-1.5, -53.95, 2.0), Vector3(2.5, -53.0, -2.0), 2.4], ["o-sun", Vector3(-2.4, -65.95, 0), Vector3(0, -64.0, 8.0), 1.05], ["p-foot", Vector3(-0.2, -101.95, 1.8), Vector3(2.35, -103.0, 0), 2.4], ["q-wheel", Vector3(0.2, -1.0, 0.8), Vector3(2.9, 4.6, 0.1), 2.4],
	["r-wide", Vector3(-12.5, -121.95, 8.5), Vector3(6, -120.4, -4), 2.6], ["s-back", Vector3(17.5, -121.95, -9.0), Vector3(-6, -120.2, 3), 2.6], ["t-pot", Vector3(5.6, -121.95, 3.6), Vector3(2.35, -121.4, 0), 2.6], ["u-winch", Vector3(0.4, -121.95, -5.2), Vector3(0.4, -120.8, -11), 2.6], ["v-sight", Vector3(10.6, -121.95, 0.15), Vector3(19, -120.5, 0), 2.9],
	["w-skimmer", Vector3(-6.4, -121.95, 4.0), Vector3(-3, -120.4, 8), 2.6], ["x-bars", Vector3(-9.9, -121.95, 6.3), Vector3(-10, -121.1, 10), 2.6], ["y-roof", Vector3(-3.0, -121.95, -3.0), Vector3(2.35, -111, 0), 2.6],
	["z-homes-under", Vector3(-30, 251, 28), Vector3(-1, 230, 0), 0.6], ["z2-homes-over", Vector3(24, 211, 27), Vector3(0, 228, 0), 2.6], ["z3-homes-near", Vector3(-13, 238, 21), Vector3(-6, 231, 4), 0.6], ["5-from-over", Vector3(1.6, 5.0, 1.6), Vector3(0.0, -24.0, 0.0), 2.4], ["z4-homes-lamp", Vector3(-0.2, 224.4, 3.6), Vector3(-1.5, 226.0, 1.1), 2.6]]
var cost := OS.get_environment("COST") != ""


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var s := g.sim; await frames(20); g.dread.wait = 9999.0; for f: String in ["commons", "shoot", "row", "door", "ended", "sailed", "yards", "moved", "gap"]: s.flags[f] = true
	s.voyage.here = "yards"; s.voyage.bound = "yards"; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.power.solve(s); s.turn.fast = 0.0; await idle(0.5)
	var only := OS.get_environment("ONLY").split(",", false); var wanted := func(n: String) -> bool: return only.is_empty() or Array(only).any(func(o: String) -> bool: return n.begins_with(o))
	var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye)
	for v: Array in OUT:
		if not wanted.call(v[0]): continue
		s.turn.angle = v[2]; await put(Vector3(24.4, 0.05, 40.0)); g.hud.visible = false; var mouth := Vector3(24.4, 1.5, 40.0); var way := (mouth - MillTurn.PLACE).normalized()
		var at := mouth if v[1] == INF else MillTurn.PLACE + way * (v[1] as float); await face(MillTurn.PLACE)
		if v[1] == INF and v[3] == 72.0: await _taken(v[0]); continue
		eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = v[3]; eye.position = at; eye.look_at(MillTurn.PLACE); eye.make_current(); await _taken(v[0]); g.camera.make_current()
	for v: Array in IN:
		if not wanted.call(v[0]): continue
		s.turn.angle = v[3]; var at: Vector3 = MillTurn.STILL + v[1]; await put(at); await face(MillTurn.STILL + (v[2] as Vector3)); g.hud.visible = false
		# Out in the open nothing holds one up: the eye is set there by itself.
		if v[0].left(1) in ["h", "i", "j", "z"]: eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = g.camera.fov; eye.position = at; eye.look_at(MillTurn.STILL + (v[2] as Vector3)); eye.make_current(); await put(MillTurn.STILL + Vector3(-1.5, -17.95, 2.0)); await _taken(v[0]); g.camera.make_current(); continue
		await idle(0.8); s.turn.angle = v[3]; await _taken(v[0])
	quit()


func _taken(name: String) -> void:
	await frames(30); var rid := root.get_viewport_rid(); var took: Array[float] = []
	for k in (60 if cost else 12): await process_frame; took.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
	took.sort(); var see := func(what: RenderingServer.ViewportRenderInfo) -> int: return RenderingServer.viewport_get_render_info(rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what) + RenderingServer.viewport_get_render_info(rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, what)
	print("%s: card %.2f ms, best tenth %.2f, %d thousand triangles, %d draws" % [name, took[took.size() / 2], took[took.size() / 10], see.call(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000, see.call(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	if not cost: await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/tom-%s.png" % [OS.get_environment("SHOTS"), name])
