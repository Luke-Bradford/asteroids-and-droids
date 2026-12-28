extends "res://tests/deep_play.gd"
## Pictures of the *Harrow* from outside, all taken from places told in her own space (metres, bow at -z, deck side +x), so that two
## builds of her can be laid side by side. AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=home,close] [DRIFT=24, to take that many of each while drifting in slowly, and see what shimmers: tools/shimmer.py] godot --path game -s dev/harrow_stills.gd
const HOME := "home"
const YARDS := "yards"
const KETTLE := "kettle"
const VIEWS := {  # eye, looks at, upright field of view; and which of her it is: the one beside the rocks, with her own deck, or as another place sees her
	"home": [Vector3(250, 23.6, -76.5), Vector3(34, 10, -30), 72.0, KETTLE],
	"yards": [Vector3(440, 50, -56), Vector3(24, 6, -20), 72.0, YARDS],
	"glass": [Vector3(440, 50, -56), Vector3(24, 6, 60), 30.0, YARDS],
	"tender": [Vector3(124, 148, 65), Vector3(34, 14, -20), 72.0, KETTLE],
	"close": [Vector3(67, 20, -27), Vector3(45, 17, -50), 72.0, HOME],
	"garden": [Vector3(76, 16, 60), Vector3(44, 20, 25), 72.0, HOME],
	"sunny": [Vector3(-150, 95, -120), Vector3(24, 10, 30), 60.0, KETTLE],
	"bow": [Vector3(170, 60, -560), Vector3(20, 5, -360), 60.0, KETTLE],
	"stern": [Vector3(190, 30, 470), Vector3(24, -10, 270), 62.0, KETTLE],
	"poster": [Vector3(330, 80, -470), Vector3(24, -10, -60), 50.0, KETTLE],
}

var taken := ""


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; await frames(20); g.dread.wait = 9999.0; for f: String in ["commons", "shoot", "row", "door", "ended", "sailed", "board", "cold", "kettle", "rock", "moved"]: s.flags[f] = true
	s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.on.commons = OS.get_environment("DARK") == ""; s.power.solve(s); s.worn.append(MillMap.COAT)
	var only := OS.get_environment("ONLY").split(",", false); var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye)
	RenderingServer.frame_pre_draw.connect(func() -> void: if eye.current and taken == HOME: g.rock._show_ship(eye.global_position))
	for from: String in [KETTLE, YARDS, HOME]:
		var names := VIEWS.keys().filter(func(n: String) -> bool: return VIEWS[n][3] == from and (only.is_empty() or n in only)); if names.is_empty(): continue
		taken = from; g.camera.make_current(); s.flags.dray = true; s.flags.crewlock = true
		await put({YARDS: MillTurn.STILL + Vector3(0, -1.0, 0), KETTLE: MillKettle.AT + Vector3(0, 0.05, -4.0), HOME: MillTender.line(30.0)}[from]); await idle(1.5); g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
		for n: String in names:
			var v: Array = VIEWS[n]; var ship: Node3D = {YARDS: g.yards._ship, KETTLE: g.hull._ship, HOME: g.rock.ship}[from]; eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = v[2]; eye.make_current()
			# Long Tom is stopped where TURN says (in radians), or two pictures of the same place are never of the same thing.
			for f in 40:
				if from == YARDS and OS.get_environment("TURN") != "": s.turn.angle = float(OS.get_environment("TURN")); s.turn.fast = 0.0
				eye.global_position = ship.global_transform * (v[0] as Vector3); eye.look_at(ship.global_transform * (v[1] as Vector3), ship.global_basis.y); await process_frame
			await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), n])
			# Told from the ship each time, for the Yards turn and take the eye round with them.
			for k in int(OS.get_environment("DRIFT")):
				var step := ((v[1] as Vector3) - (v[0] as Vector3)).normalized() * 0.12 * (k + 1) + Vector3(0, 0, 0.02 * (k + 1)); eye.global_position = ship.global_transform * ((v[0] as Vector3) + step); eye.look_at(ship.global_transform * ((v[1] as Vector3) + step), ship.global_basis.y)
				await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-%02d.png" % [OS.get_environment("SHOTS"), n, k])
	quit()
