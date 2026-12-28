extends SceneTree
## Where every plate, deck length and machine along the *Harrow*'s deck stands, for tools/blender/harrow.py to build her far side from the
## same pieces: run it again whenever one of them moves, and then build her again.
## AAD_SANDBOX=1 godot --headless --path game -s dev/harrow_near.gd
const TO := "res://tools/blender/harrow_near.json"
## Whose pieces: the wall and its deck, and what is bolted to it. What lies loose there is nobody's to draw from afar.
const WALL: Array[String] = ["rock_side_HullOut", "rock_side_Apron", "crew_lock_HullOut", "crew_lock_Apron", "intake_HullOut"]
const KIT: Array[String] = ["intake_Lance", "reel_", "heart_", "tender_Bollard", "rock_side_Rig", "crew_lock_Windlass", "crew_lock_Wheel"]


func _initialize() -> void:
	var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); g.body.position = Vector3(25, 0.1, 60); for k in 60: await process_frame
	var said := {"wall": [], "kit": []}; var to_her := Transform3D(Basis.IDENTITY, -MillYards.SHIP)
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree() or g.rock.ship.is_ancestor_of(m): continue
		var b := m.global_transform * m.get_aabb(); if b.end.x < MillRock.OUT_X or b.position.x > 60.0: continue
		var what := m.mesh.resource_name
		for list: Array in [["wall", WALL], ["kit", KIT]]:
			if not (list[1] as Array).any(func(p: String) -> bool: return what.begins_with(p)): continue
			var t := to_her * m.global_transform; var row: Array = [what]; for v: Vector3 in [t.basis.x, t.basis.y, t.basis.z, t.origin]: row.append([snappedf(v.x, 0.0001), snappedf(v.y, 0.0001), snappedf(v.z, 0.0001)])
			(said[list[0]] as Array).append(row)
	var f := FileAccess.open(TO, FileAccess.WRITE); f.store_string("{\n" + ",\n".join(said.keys().map(func(k: String) -> String: return "\"%s\": [\n%s\n]" % [k, ",\n".join((said[k] as Array).map(func(r: Array) -> String: return JSON.stringify(r)))])) + "\n}\n"); f.close()
	print("harrow_near: ", said.wall.size(), " of wall and deck, ", said.kit.size(), " bolted to it"); quit()
