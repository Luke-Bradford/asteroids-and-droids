extends "res://dev/mill_stills.gd"
## Pictures of the ship feeding itself, as it is played. SHOTS=<folder> [ONLY=..] godot -s dev/feed_stills.gd

func _wire(a: String, b: String) -> void: var c := g.sim.new_cable("power", MillMap.CABLE); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(20); g.hud.title = ""; await shot("f0-still", Vector3(9.0, 0, 48.5), Vector3(19.5, 3.0, 43.6)); var s := g.sim
	for f: String in ["balcony", "ground", "hauler", "hall", "mill"]: s.flags[f] = true
	s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); _wire("pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); _wire("post1", "hall"); _wire("post5", "lance"); _wire("post5", "intake")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	s.on.drive = true; s.spin = 1.0; s.frost = s.aims(); s.on.hall = true; await wait(20); s.on.drive = true; s.spin = 1.0; await wait(4); print(s.lever("lance"), s.lever("intake")); s.intake.grit = MillIntake.GRIT * 0.9; await wait(900)
	print("hung %d, hopper %s, jams %d, metal %d, held %d" % [s.intake.hung.size(), s.intake.hopper, s.intake.jams(s), s.store.metal, g.feed._held.size()])
	await shot("w1-across", Vector3(-15.0, 0, 41.0), Vector3(18.0, 5.0, 44.5)); await shot("f1-throat", Vector3(1.5, 0, 43.0), Vector3(16.0, 4.3, 44.2)); await shot("f2-near", Vector3(8.2, 0, 42.0), Vector3(15.0, 4.6, 44.4)); await shot("f3-between", Vector3(13.35, 0, 40.4), Vector3(14.6, 3.4, 44.4))
	await shot("f4-duct", Vector3(6.4, 0, 44.6), Vector3(11.6, 8.0, 36.0)); await shot("f5-panels", Vector3(12.4, 0, 53.6), Vector3(17.0, 1.1, 51.4)); await shot("f9-walk", Vector3(17.6, 8.05, 49.0), Vector3(14.0, 4.6, 43.0))
	await shot("f6-out", Vector3(24.6, 0.05, 53.0), Vector3(40.0, 5.5, 40.0)); await shot("f7-lance", Vector3(25.6, 0.05, 36.0), Vector3(24.0, 5.0, 44.5)); await shot("f8-beam", Vector3(24.4, 0.05, 41.5), Vector3(117.0, 12.0, 44.0)); await shot("fb-stream", Vector3(25.4, 0.05, 28.6), Vector3(48.0, 6.5, 44.0))
	g._sight(true); await wait(60); await shot("fa-sight", Vector3.INF, Vector3.INF); g._sight(false); print("fps ", Performance.get_monitor(Performance.TIME_FPS)); quit()
