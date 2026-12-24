extends "res://dev/mill_stills.gd"
## Pictures of the plates before the ship's mouth, still and at work. SHOTS=<folder> [ONLY=..] godot -s dev/lean_stills.gd

func lay(kind: String, at: Vector3) -> int: var n := g.sim.add(kind, at); g._embody(n); return n


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await wait(20); g.hud.title = ""; await shot("l0-still", Vector3(-8.6, 0, 31.6), Vector3(-18.6, 1.7, 27.6))
	for k in 2: give("burner", "Canister")
	g.sim.plug(0, 1, "balcony", 0); g.sim.lever("burner"); join("burner", "grinder"); g.sim.lever("grinder"); print("works: ", g.sim.working("grinder")); await wait(90)
	await shot("l1-awake", Vector3(-7.6, 0, 28.6), Vector3(-19.0, 1.9, 27.8)); await shot("l2-sill", Vector3(-15.0, 0, 30.6), Vector3(-17.4, 0.0, 27.6)); await shot("l3-down", Vector3(-10.2, 0, 26.0), Vector3(-13.6, 0.0, 28.2)); await shot("l6-boot", Vector3(-16.0, 0, 28.3), Vector3(-17.3, 0.15, 27.4))
	var ids := [lay("Lockers", Vector3(-15.4, 0.1, 28.2)), lay("JunkMotor", Vector3(-13.6, 0.5, 27.6)), lay("Crate", Vector3(-12.2, 0.1, 28.2))]
	for k in 9:
		await wait(24); print(k, " ", ids.map(func(n: int) -> String: return "%s %s" % [g.things[n].position.snappedf(0.01), g.things[n].linear_velocity.length()] if g.things.has(n) else "gone"), " eats ", g.view.bays[0].eating, " tipped ", g.view.bays[0].tipped)
		if k == 1: await shot("l4-slides", Vector3(-9.4, 0, 31.6), Vector3(-16.4, 1.2, 27.4), 1)
		if k == 6: await shot("l5-lifted", Vector3(-10.6, 0, 30.8), Vector3(-18.2, 1.8, 27.6), 1)
	await shot("l6-on-it", Vector3(-13.4, 0.05, 28.8), Vector3(-20.0, 2.0, 27.6), 40); print("tip ", g._tip, " at ", g.body.position); quit()
