extends "res://tests/forty_play.gd"
## Pictures of the forty's room behind the welded door, on the best graphics, with the droid's own eye off (EYED=1: on). UP=<n>: how many are up.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a,b] godot --path game -s dev/forty_stills.gd
var _only: PackedStringArray = OS.get_environment("ONLY").split(",", false)

func at(x: float, y: float, z: float) -> Vector3: return MillFortyRoom.AT + Vector3(x, y, z)
func wants(name: String) -> bool: return _only.is_empty() or _only.has(name.split("-")[0])
func shot(name: String, from: Vector3, to: Vector3) -> void:
	if not wants(name): return
	await put(from); await face(to); g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
	for f in 40: await process_frame
	await put(from); for f in 6: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name]); print(name)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; await _late(); _plant(); _burning(); _there(); _knocks(); _opened(maxi(1, int(OS.get_environment("UP"))))
	g.eye.tune(1.0 if OS.has_environment("EYED") else 0.0, 0); g.hud.visible = false; await put(at(-0.5, 0.05, 1.4)); await idle(4.0); g.hud.visible = false
	await shot("a-door", at(-0.35, 0.05, 0.3), at(0.1, 1.15, 9.0)); await shot("a-in", at(-0.9, 0.05, 1.7), at(1.3, 0.95, 5.0))
	await shot("b-stool", at(-1.35, 0.05, 3.7), at(-3.3, 0.75, 3.9)); await shot("b-beds", at(0.3, 0.05, 6.2), at(-3.2, 1.05, 8.6)); await shot("b-under", at(1.0, 0.05, 6.6), at(2.9, 0.35, 8.0))
	await shot("c-wall", at(1.2, 0.05, 18.4), at(1.7, 2.2, 20.6)); await shot("c-long", at(0.7, 0.05, 5.3), at(-3.5, 2.75, 7.0)); await shot("c-pen", at(1.2, 0.05, 2.3), at(2.3, 2.35, 0.75))
	await shot("d-table", at(0.35, 0.05, 1.9), at(1.5, 0.8, 3.1)); await shot("d-lamp", at(0.75, 0.05, 4.4), at(1.6, 0.85, 3.4)); await shot("d-near", at(0.75, 0.05, 2.5), at(1.5, 0.72, 2.6))
	await shot("e-back", at(-0.6, 0.05, 18.2), at(0.2, 1.2, 0.0)); await shot("e-frame", at(0.5, 0.05, 3.9), at(-0.5, 1.5, 0.4)); await shot("f-end", at(-0.5, 0.05, 15.4), at(0.2, 1.2, 20.6)); await shot("f-water", at(-0.6, 0.05, 18.9), at(-1.4, 1.1, 20.5))
	quit()
