extends "res://tests/sleeve_play.gd"
## Pictures of the weigh house of the Turnstile and of its two hoops, on the best graphics, with the droid's own eye off (EYED=1: on).
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a,b] godot --path game -s dev/house_stills.gd
var _only: PackedStringArray = OS.get_environment("ONLY").split(",", false)

func at(x: float, y: float, z: float) -> Vector3: return MillGate.AT + Vector3(x, y, z)
func wants(name: String) -> bool: return _only.is_empty() or _only.has(name.split("-")[0])
func keep(name: String) -> void: await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name]); print(name)
func shot(name: String, from: Vector3, to: Vector3) -> void:
	if not wants(name): return
	await put(from); await face(to); g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
	for f in 40: await process_frame
	await put(from); for f in 6: await process_frame
	await keep(name)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; g.eye.tune(1.0 if OS.has_environment("EYED") else 0.0, 0); g.hud.visible = false; await put(MillGate.WAKES); await idle(4.0); g.hud.visible = false
	await shot("a-door", at(0.3, 0.05, -7.3), at(-0.4, 2.6, 3.0)); await shot("b-porch", at(-2.6, 0.05, -10.6), at(1.2, 1.5, -7.6)); await shot("b-hook", at(-0.3, 0.05, -10.4), at(1.2, 0.9, -10.9)); await shot("c-pen", at(4.6, 0.05, 6.9), at(-3.0, 1.1, 4.6)); await shot("c-penback", at(-5.6, 0.05, 3.2), at(3.0, 1.0, 7.4)); await shot("d-bolt", at(-4.4, 0.05, 6.6), at(-5.3, 1.2, 7.8))
	await shot("e-window", at(-2.6, 5.05, 3.4), at(1.0, 6.3, 8.0)); await shot("e-chair", at(1.3, 5.05, 4.9), at(0.3, 5.6, 7.0)); await shot("e-slate", at(1.2, 5.05, 6.2), at(1.9, 5.9, 7.8)); await shot("e-down", at(-2.0, 5.05, 2.9), at(1.0, 1.0, -7.0)); await shot("f-stones", at(4.5, 0.05, -5.0), at(6.0, 0.7, -3.4)); await shot("f-rack", at(2.2, 0.05, -5.6), at(6.6, 1.2, -3.2)); await shot("g-roof", at(-4.6, 0.05, -5.4), at(2.0, 10.5, 3.0)); await shot("g-left", at(2.6, 0.05, -1.2), at(-6.6, 1.8, -3.4)); await shot("g-back", at(1.6, 0.05, 0.6), at(-0.6, 1.9, -8.0))
	await shot("h-set", at(-2.6, 0.05, -4.0), at(-2.15, 0.62, -1.6)); await shot("h-behind", at(-1.6, 0.05, -0.1), at(-2.2, 0.6, -1.6)); await shot("h-near", at(-2.05, 0.05, -2.75), at(-2.3, 0.75, -1.6))
	if wants("i-held"):
		await put(at(-2.2, 0.05, -3.2)); await face(hoop(0).position); await idle(0.4); await click(); await idle(0.8); print("in hand ", g.carrying == s().ids[0]); for m: Node3D in g.arms.get_children(): m.visible = true
		await put(at(1.0, 0.05, -4.4)); await face(at(3.4, 0.4, -4.6)); await idle(1.2); g.hud.visible = false; await keep("i-held"); await face(at(1.2, 0.0, -3.6)); g.pitch = -1.3; await idle(1.2); await keep("i-flat"); await click(); await idle(1.5); s().bears.assign([-140.0, 140.0]); await put(at(1.0, 0.05, -5.0)); await face(hoop(0).position); await idle(1.0); for m: Node3D in g.arms.get_children(): m.visible = false
		await keep("i-floor")
	quit()
