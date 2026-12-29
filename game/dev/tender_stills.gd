extends "res://dev/mill_stills.gd"
## Pictures of the tender from fixed places, to lay two builds of her side by side. Places are her own: x out from the ship, y up, z to her nose.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a,b] [EYE=1, with the droid's eye] godot -s dev/tender_stills.gd
const VIEWS := {  # eye, looks at, hatch, and what lights her: her own lamps, or a droid's
	"out20": [Vector3(-19.0, 5.0, 15.0), Vector3(0, 0.9, -0.6), 0.0, "own"],
	"tail20": [Vector3(-15.0, 6.5, -23.0), Vector3(0, 1.0, -1.5), 0.0, "own"],
	"far20": [Vector3(20.0, 5.5, 13.0), Vector3(0, 1.0, -1.0), 0.0, "own"],
	"out3": [Vector3(-6.2, 1.9, 4.9), Vector3(-3.1, 1.25, 1.6), 0.0, "own"],
	"hatch": [Vector3(-5.6, 1.6, 2.5), Vector3(-1.0, 1.1, 0.4), 1.0, "own"],
	"aft": [Vector3(-0.5, 1.5, 3.3), Vector3(0.2, 1.2, -6.0), 1.0, "own"],
	"fore": [Vector3(0.7, 1.5, -3.0), Vector3(-0.4, 1.25, 6.0), 1.0, "own"],
	"drive": [Vector3(0.1, 1.5, 4.9), Vector3(-0.35, 1.05, 8.2), 1.0, "own"],
	"window": [Vector3(1.5, 1.45, 5.0), Vector3(-3.0, 1.2, 6.6), 1.0, "own"],
	"cargo": [Vector3(-1.7, 1.6, -1.6), Vector3(0.5, 0.5, -5.6), 1.0, "own"],
	"plant": [Vector3(0.0, 1.5, -6.3), Vector3(0.1, 0.7, -8.5), 1.0, "own"],
	"plant-up": [Vector3(1.15, 1.35, -6.5), Vector3(-0.25, 1.75, -8.9), 1.0, "own"],
	"lamp-hold": [Vector3(-0.5, 1.5, 3.3), Vector3(0.2, 1.2, -6.0), 1.0, "droid"],
	"lamp-cabin": [Vector3(0.1, 1.5, 4.9), Vector3(-0.35, 1.05, 8.2), 1.0, "droid"],
}


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.dread.wait = 9999.0; for f: String in ["gap", "crewlock", "dray"]: g.sim.flags[f] = true
	var only := OS.get_environment("ONLY").split(",", false); var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye); g.hud.visible = false
	for m: Node3D in g.arms.get_children(): m.visible = false
	if OS.get_environment("EYE") != "1": g.eye.tune(0.0, 0)
	# Whoever looks stands out of the way in her, and what he sees by goes with the eye.
	g.body.position = MillTender.AT + Vector3(2.0, 0.05, -2.0); g._was_at = g.body.position
	for how: String in ["own", "droid"]:
		if how == "droid": g.sim.haul(g.sim.in_place(MillTender.seat("dray")))
		for id: int in g.things: if MillTender.aboard((g.things[id] as MillItem).position): (g.things[id] as MillItem).freeze = true
		await wait(60)
		for name: String in VIEWS:
			var v: Array = VIEWS[name]; if v[3] != how or (not only.is_empty() and name not in only): continue
			g.sim.tender.hatch = v[2]; eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = g.camera.fov; eye.make_current(); eye.global_position = MillTender.AT + (v[0] as Vector3); eye.look_at(MillTender.AT + (v[1] as Vector3))
			for f in 40: await process_frame; g.lamp.global_transform = eye.global_transform.translated_local(Vector3(0.1, -0.08, 0))
			await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name]); print(name, " lamp ", g.lamp.visible, " ", g.lamp.light_energy)
	quit()
