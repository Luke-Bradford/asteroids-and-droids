extends "res://dev/mill_stills.gd"
## Pictures of the way round the outside and the crew's lock.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/porch_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.sim.flags.gap = true; g.sim.flags.crewlock = true; g.sim.port = 1.0; await wait(60); g.hud.title = ""; g.hud.quiet = true; var l := g.sim.lock
	await shot("pa-port", Vector3(24.2, 0, 21.0), Vector3(24.0, 1.4, 115)); await shot("pb-gap", Vector3(25.4, 0, 79.6), Vector3(24.2, -0.6, 87)); await shot("pc-edge", Vector3(24.0, 0, 81.0), Vector3(24.8, -0.5, 82.6)); await shot("pd-far", Vector3(24.6, 0, 88.4), Vector3(23.8, 0.0, 84.0))
	await shot("pe-lock", Vector3(26.4, 0, 110.6), Vector3(22.2, 1.5, 115.4)); await shot("pf-front", Vector3(26.0, 0, 115.0), Vector3(22.0, 1.4, 115.8)); l.wound = -1.0; await shot("pg-open", Vector3(24.6, 0, 115.3), Vector3(16.0, 1.2, 115.6)); await shot("ph-room", Vector3(19.4, 0, 114.9), Vector3(14.6, 1.0, 115.9)); await shot("pi-back", Vector3(15.6, 0, 115.2), Vector3(21.4, 1.2, 115.5))
	await shot("pj-wheel", Vector3(19.7, 0, 115.4), Vector3(20.05, 0.9, 116.7)); await shot("pk-pegs", Vector3(18.2, 0, 116.2), Vector3(17.6, 1.2, 114.0)); l.wound = 1.0; await shot("pl-garden", Vector3(9.0, 0, 113.6), Vector3(14.2, 1.5, 115.8)); l.wound = 0.4; await shot("pm-shut", Vector3(11.2, 0, 115.0), Vector3(14.2, 1.4, 115.6)); await shot("pn-great", Vector3(3.6, 0, 102.4), Vector3(4.6, 1.8, 97.4)); await shot("po-back", Vector3(-1.0, 0, 106.2), Vector3(0.6, 5.2, 97.0)); g.sim.open = 0.35; await shot("pq-ajar", Vector3(6.8, 0, 99.6), Vector3(4.6, 0.9, 97.4)); quit()
