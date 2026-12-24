extends "res://dev/mill_stills.gd"
## Pictures of the drums, asleep and at work. AAD_SANDBOX=1 SHOTS=<folder> [ONLY=..] godot -s dev/drum_stills.gd

func _wire(a: String, b: String) -> void: var c := g.sim.new_cable("power", MillMap.CABLE); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)


## The same places each time, so that asleep and at work can be laid side by side.
func round_it(tag: String) -> void:
	await shot(tag + "1-aisle", Vector3(-14.0, 0, 34.0), Vector3(-3.0, 6.6, 30.2)); await shot(tag + "2-near", Vector3(-7.0, 0, 28.4), Vector3(-3.2, 4.4, 31.0)); await shot(tag + "3-far", Vector3(14.6, 0, 25.4), Vector3(9.5, 4.6, 31.0)); await shot(tag + "5-eye", Vector3(-14.0, 8, 27.0), Vector3(-3.2, 7.3, 30.0)); await shot(tag + "6-warm", Vector3(-10.0, 0, 52.0), Vector3(-3.2, 5.6, 54.0)); await shot(tag + "4-two", Vector3(-6.0, 0, 45.0), Vector3(1.0, 6.0, 51.0))


## The hall with everything ready to go, and nothing going but its lights and its cold.
func wake() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(20); g.hud.title = ""; var s := g.sim
	for f: String in ["balcony", "ground", "hauler", "hall", "mill"]: s.flags[f] = true
	s.fitted.drive = true; s.fitted.coolant = true; s.fitted.hall = true
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); _wire("pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); _wire("post1", "hall"); _wire("post5", "lance"); _wire("post5", "intake")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	s.on.hall = true; s.on.drive = false; s.spin = 0.0; await wait(60)


func _initialize() -> void:
	await wake(); var s := g.sim; await round_it("da")
	s.on.drive = true; s.spin = 1.0; s.frost = s.aims(); await wait(4); s.lever("lance"); s.lever("intake"); for k in [1, 2]: s.intake.hopper[k] = 2.0
	await wait(500); await round_it("db"); quit()
