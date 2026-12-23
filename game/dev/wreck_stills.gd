extends "res://dev/mill_stills.gd"
## Pictures of what lies on H-4, and of it coming down. SHOTS=<folder> [ONLY=..] godot -s dev/wreck_stills.gd

func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(60); g.sim.plug(0, 1, "balcony", 0); await shot("w0-dark", Vector3(-8.6, 0, 46.4), Vector3(-12.6, 2.0, 54.0))
	for n in 2: give("burner", "Canister")
	g.sim.lever("burner"); join("burner", "hall"); give("hall", "PartFuse"); g.sim.lever("hall"); run(1); await wait(400); g.hud.title = ""
	for t in g.yard.lengths(): print(t.id, " kg ", roundi(t.mass), " held ", t.held, " worst ", snappedf(t.worst, 0.01), " parts ", t.steel.parts.size())
	print("on H-4: ", g.yard.weighs_on_hauler().size())
	await shot("w1-front", Vector3(-8.6, 0, 46.4), Vector3(-12.6, 2.4, 54.0)); await shot("w2-side", Vector3(-6.9, 0.6, 53.4), Vector3(-13.6, 2.4, 54.4)); await shot("w3-back", Vector3(-9.6, 0, 61.4), Vector3(-13.0, 2.4, 54.0)); await shot("w4-above", Vector3(-17.4, 8, 50.4), Vector3(-11.8, 1.2, 55.0)); await shot("w5-husk", Vector3(-12.2, 0, 49.4), Vector3(-14.2, 0.3, 52.0)); await shot("w6-hoist", Vector3(-10.4, 0, 47.0), Vector3(-7.6, 3.4, 49.6)); quit()
