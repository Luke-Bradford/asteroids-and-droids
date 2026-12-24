extends "res://dev/mill_stills.gd"
## Pictures of the ship feeding itself, as it is played. SHOTS=<folder> [ONLY=..] godot -s dev/feed_stills.gd

func _wire(a: String, b: String) -> void: var c := g.sim.new_cable("power", MillMap.CABLE); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(20); g.hud.title = ""; await shot("f0-still", Vector3(9.0, 0, 48.5), Vector3(19.5, 3.0, 43.6)); var s := g.sim
	for f: String in ["balcony", "ground", "hauler", "hall", "mill"]: s.flags[f] = true
	s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("burner", s.add("Canister", Vector3.ZERO))
	s.lever("burner"); _wire("burner", "coolant"); s.valves = [4, 2, 0]; s.lever("coolant"); _wire("post1", "hall"); _wire("post5", "lance"); _wire("post5", "intake")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	s.on.drive = true; s.spin = 1.0; s.needles = s.aims(); s.on.hall = true; await wait(20); s.on.drive = true; s.spin = 1.0; await wait(4); print(s.lever("lance"), s.lever("intake")); s.intake.grit = MillIntake.GRIT * 0.9; await wait(900)
	print("hung %d, hopper %s, jams %d, metal %d, belt %d" % [s.intake.hung.size(), s.intake.hopper, s.intake.jams(s), s.store.metal, g.feed._belt.size()])
	await shot("f1-mouth", Vector3(9.0, 0, 48.5), Vector3(19.5, 3.0, 43.6)); await shot("f2-teeth", Vector3(14.6, 0, 44.6), Vector3(19.4, 1.7, 44.0)); await shot("f3-through", Vector3(15.2, 0.5, 43.0), Vector3(30.0, 5.4, 45.4)); await shot("f4-belt", Vector3(7.0, 0, 43.4), Vector3(15.4, 4.6, 35.4)); await shot("f5-panels", Vector3(12.4, 0, 49.6), Vector3(17.0, 1.1, 49.4))
	await shot("f6-out", Vector3(27.0, -0.3, 55.0), Vector3(31.0, 6.5, 44.0)); await shot("f7-lance", Vector3(33.0, 0.0, 36.0), Vector3(24.0, 8.0, 45.0)); await shot("f8-chaff", Vector3(31.0, -0.2, 41.0), Vector3(23.6, 5.0, 49.0)); await shot("f9-mill", Vector3(12.4, 8.1, 43.8), Vector3(12.0, 8.0, 31.0))
	await shot("w1-across", Vector3(-15.0, 0, 40.0), Vector3(18.0, 5.0, 46.0))
	g._sight(true); await wait(60); await shot("fa-sight", Vector3.INF, Vector3.INF); g._sight(false); print("fps ", Performance.get_monitor(Performance.TIME_FPS)); quit()
