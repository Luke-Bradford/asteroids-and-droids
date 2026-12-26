extends "res://dev/mill_stills.gd"
## Pictures of the wheel room under the garden, dark and at work.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/deep_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; s.plug(0, 1, "balcony", 0); s.flags.under = true; s.flags.hall = true; s.flags.commons = true; await wait(60); g.hud.title = ""; g.hud.quiet = true
	await shot("wa-shut", Vector3(3.4, 0, 147.2), Vector3(7.6, 0.2, 151.0)); s.wheels.hatch = 0.5; await wait(4); await shot("wb-half", Vector3(4.2, 0, 148.0), Vector3(7.6, -0.6, 151.0)); s.wheels.hatch = 1.0; await wait(4); await shot("wc-open", Vector3(7.7, 0, 154.6), Vector3(7.7, -4.0, 148.0))
	await shot("wd-dark", Vector3(5.2, -9, 146.0), Vector3(-1.1, -8.0, 139.0))
	# The tender's plant in the garden, everything drawn, and the mill's bus alive.
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "cradle", 0); s.plug(c, 1, "bearings", 0); s.on.bearings = true; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; await wait(30)
	await shot("we-stair", Vector3(7.7, -3.4, 149.4), Vector3(-0.5, -8.6, 139.5)); await shot("wf-aisle", Vector3(4.6, -9, 151.8), Vector3(0.0, -7.6, 137.0)); await shot("wg-lid", Vector3(2.9, -9, 145.0), Vector3(-1.1, -8.6, 143.3)); await shot("wh-switch", Vector3(4.4, -9, 137.0), Vector3(4.4, -7.4, 134.2)); await shot("wi-third", Vector3(4.0, -9, 146.6), Vector3(-1.2, -7.4, 149.8)); await shot("wj-back", Vector3(-4.6, -9, 135.0), Vector3(0.6, -7.0, 150.0))
	for k in 3: s.wheels.loose[k] = 1.0; s.wheels.held[k] = 0.4
	s.on.wheels = true; await wait(20); await shot("wk-turn", Vector3(3.6, -9, 146.4), Vector3(-1.4, -7.6, 138.6)); await shot("wl-over", Vector3(1.0, -8.4, 143.3), Vector3(-1.3, -9.0, 143.3)); await shot("wm-in", Vector3(5.6, -9, 136.6), Vector3(4.2, -7.5, 134.2)); await shot("wn-up", Vector3(2.8, -9, 140.0), Vector3(-1.6, -2.0, 141.0)); await shot("wp-stop", Vector3(3.9, -9, 144.9), Vector3(1.9, -8.2, 143.3)); await shot("wq-seat", Vector3(5.4, -9, 137.2), Vector3(6.6, -7.8, 133.9)); await shot("wo-panel", Vector3(8.6, 0, 109.6), Vector3(8.4, 1.1, 112.4)); quit()
