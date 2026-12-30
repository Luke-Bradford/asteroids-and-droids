extends "res://tests/forty_play.gd"
## Pictures from anywhere: AAD_SANDBOX=1 SHOTS=<folder> LOOK="name:x,y,z:x,y,z;..." [STATE=late|gate|forty] godot --path game -s dev/look.gd      From where, and at what.

func _initialize() -> void:
	root.size = Vector2i(1280, 720); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; await _late(); _plant(); _burning(); _there(); _knocks(); var state := OS.get_environment("STATE"); if state in ["forty", "gate"]: _opened(40)
	if state == "gate": var v := g.sim.voyage; v.here = MillVoyage.LAST; v.bound = MillVoyage.LAST
	var eye := Camera3D.new(); eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye); g.hud.visible = false
	for one: String in OS.get_environment("LOOK").split(";", false):
		var p := one.split(":"); var at := _v3(p[1]); await put(at - Vector3(0, 1.4, 0)); await face(_v3(p[2])); await idle(1.2); for m: Node3D in g.arms.get_children(): m.visible = false
		eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.05; eye.far = g.camera.far; eye.fov = g.camera.fov; eye.position = at; eye.look_at(_v3(p[2])); eye.make_current(); await frames(12); _still(p[0]); g.camera.make_current()
	quit()
func _v3(t: String) -> Vector3: var n := t.split_floats(","); return Vector3(n[0], n[1], n[2])
