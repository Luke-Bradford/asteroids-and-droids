extends "res://dev/mill_stills.gd"
## Pictures of an asteroid by itself, from the ship's side to an arm's length off. The droid stays on deck; an eye of its own goes out.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [ROCK=n] godot -s dev/ground_stills.gd
var eye := Camera3D.new()


func look(name: String, at: Vector3, to: Vector3) -> void:
	var only := OS.get_environment("ONLY"); if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	eye.look_at_from_position(at, to, Vector3.UP if absf((to - at).normalized().y) < 0.98 else Vector3.RIGHT); await wait(24); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.hud.title = ""; g.hud.quiet = true; g.body.position = Vector3(24.4, 0.05, 24.0); g._was_at = g.body.position; await wait(90)
	g.add_child(eye); eye.fov = g.camera.fov; eye.far = g.camera.far; eye.near = 0.05; eye.current = true; var lamp := SpotLight3D.new(); lamp.spot_range = 24.0; lamp.spot_angle = 32.0; lamp.light_energy = 3.0; lamp.light_color = g.lamp.light_color; lamp.shadow_enabled = true; eye.add_child(lamp)
	var o := g.rock.ground.position; var e := MillReel.EYE; var d := (o - e).normalized(); var p := e + d * g.rock.body.raycast(e - o, d, 200.0); var out := g.rock.out_of(p); var side := out.cross(Vector3.UP).normalized()
	await look("ga-deck", Vector3(24.0, 1.6, 40.0), o); await look("gb-half", e + d * 45.0, o); await look("gc-near", p + (out - d).normalized() * 20.0 + side * 6.0, p); await look("gd-lit", o + Vector3(-34, 26, 62), o); await look("ge-over", p + out * 6.0 + side * 4.0, p); await look("gf-low", p + out * 1.8 + side * 3.5, p - side * 6.0 + out * 0.8); await look("gg-hand", p + out * 1.1 + side * 0.4, p); await look("gh-dark", o + Vector3(-50, -10, -60), o)
	# The haze thins as the droid goes out, and here it has stayed on deck: so the game stands still, with none.
	g.process_mode = Node.PROCESS_MODE_DISABLED; g.world.environment.volumetric_fog_density = 0.0
	# The ship herself, from out there: how a droid adrift sees her, close along her side, and from as far as a line reaches.
	await look("gi-side", Vector3(44.0, 9.0, 34.0), Vector3(21.7, 5.0, 46.0)); await look("gj-along", Vector3(24.6, 15.0, 70.0), Vector3(22.4, 13.0, 90.0)); await look("gk-off", Vector3(120.0, 40.0, -60.0), Vector3(21.7, 0.0, 60.0)); await look("gm-lit", o + Vector3(-34, 26, 62), o); await look("gl-under", Vector3(38.0, -14.0, 100.0), Vector3(21.7, -8.0, 80.0))
	quit()
