extends "res://dev/mill_stills.gd"
## Pictures of the boats left on the asteroids, one of each end they came to: across the gap, near, inside, and from the ship.
## AAD_SANDBOX=1 AAD_DEALS=<game> END=tank|foot|sold|waiting SHOTS=<folder> [ONLY=a,b] godot -s dev/pick_stills.gd
var eye := Camera3D.new()


func look(name: String, at: Vector3, to: Vector3, up := Vector3.UP) -> void:
	var only := OS.get_environment("ONLY"); if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	eye.look_at_from_position(at, to, up); await wait(24); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-%s.png" % [OS.get_environment("SHOTS"), OS.get_environment("END"), name])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.hud.title = ""; g.hud.quiet = true; g.body.position = Vector3(24.4, 0.05, 24.0); g._was_at = g.body.position; await wait(30)
	var which := g.sim.picks.which(); var k := -1; for r: int in which: if which[r] == OS.get_environment("END"): k = r
	if k < 0: print("NO SUCH END in this game: ", which); quit(); return
	print("rock ", k, " ", which); var t0 := Time.get_ticks_msec(); print("goes: '", g.rock.go(k), "' in ", Time.get_ticks_msec() - t0, " ms"); g.sim.belt.went = 0.9999; await wait(60); print("here ", g.sim.belt.here)
	var lying: Array = g.things.values().filter(func(t: MillItem) -> bool: return MillPick.out(t.position)); print(lying.size(), " things out there"); await wait(120)
	for t: MillItem in lying: print("  ", t.kind, " held" if t is MillLength and t.held else "", " %.2f m/s" % t.linear_velocity.length(), " ", (t.position - (g.sim.belt.middle(k) + MillPick.spot(k, g.sim.picks.deals).origin)).length())
	g.add_child(eye); eye.fov = g.camera.fov; eye.far = g.camera.far; eye.near = 0.05; eye.current = true; var lamp := SpotLight3D.new(); lamp.spot_range = 24.0; lamp.spot_angle = 34.0; lamp.light_energy = 3.0; lamp.light_color = g.lamp.light_color; lamp.shadow_enabled = true; eye.add_child(lamp)
	var at := g.rock.lies(k) * MillPick.spot(k, g.sim.picks.deals); var up := at.basis.y; var heel := MillPick.leaning() if OS.get_environment("END") == "foot" else Transform3D.IDENTITY; var mid := at * Vector3(0, MillPick.HIGH, 0); for b in get_nodes_in_group("boat_lamps"): (b as Node3D).visible = true
	g.process_mode = Node.PROCESS_MODE_DISABLED; g.world.environment.volumetric_fog_density = 0.0
	await look("a-ship", MillReel.EYE, mid); await look("b-come", mid + (MillReel.EYE - mid).normalized() * 22.0, mid, up); await look("c-near", at * Vector3(4.6, 3.6, 6.4), mid, up); await look("d-side", at * Vector3(-7.0, 2.2, 2.0), mid, up); await look("e-door", at * Vector3(0.5, 2.9, 3.2), at * Vector3(-0.2, 2.2, 0.0), up); await look("f-in", at * Vector3(0.75, 2.6, 0.6), at * Vector3(-0.7, 1.9, -0.5), up); await look("g-wall", at * (heel * Vector3(0.25, MillPick.HIGH + 0.15, 0.55)), at * (heel * Vector3(0.05, MillPick.HIGH - 0.05, -0.9)), up); await look("h-under", at * Vector3(-3.2, 1.2, -4.2), at * Vector3(0, 1.7, 0), up)
	quit()
