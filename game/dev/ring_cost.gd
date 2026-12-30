extends "res://dev/speed.gd"
## What each part of the Gate costs the graphics card: one thing after another is put away, and the time is taken again.

func _initialize() -> void:
	root.size = Vector2i(1920, 1080); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; g.dread.wait = 9999.0; s.on.commons = true; for f: String in ["commons", "board", "cold", "kettle", "ground"]: s.flags[f] = true
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; for b in s.bodies: b.worn.append(MillMap.COAT)
	var at := MillGate.AT + Vector3(0, -56.95, 86.2); await _at("as it is", at); var ring := g.gate.ring
	ring._star.visible = false; await _at("no star", at); ring._star.visible = true
	g.sun.shadow_enabled = false; await _at("no shadows", at)
	g.arch.visible = false; await _at("nor ship", at)
	g.gate.visible = false; await _at("nor house and ring", at); g.gate.visible = true
	var flat := StandardMaterial3D.new(); for m: GeometryInstance3D in ring.find_children("*", "GeometryInstance3D", true, false): if m != ring._star: m.material_override = flat
	await _at("ring of one paint", at); ring.visible = false; await _at("house alone", at); quit()
