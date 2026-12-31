extends SceneTree
## Every triangle of what stands on the deck of the Parasol, where it stands there: three corners of three floats each, metres from the foot of her
## stem. tools/parasol_feet.py makes of that how much less of the shade's light the ground under and beside it gets.
## AAD_SANDBOX=1 OUT=<file> godot --headless --path game -s dev/parasol_feet.gd

## Nothing over this is near enough to the ground to be told there, and what is a house keeps its light off by other means (kit/shaft.gdshaderinc).
const HIGH := 2.6
const NOT: Array[String] = ["House", "Ward", "Alcove", "Door", "Linen", "DeckRim", "Stem", "Head", "Mast", "Cord", "Standoff", "Chalk"]


func _initialize() -> void:
	var room := Node3D.new(); root.add_child(room); var hub := Node3D.new(); room.add_child(hub); var other := Node3D.new(); room.add_child(other); var lever := Node3D.new(); lever.position = MillParasol.LEVER - Vector3(0, 0.34, 0); room.add_child(lever)
	var deck := MillParasolDeck.new(room, hub); deck._stem(lever); deck._side(other); deck._put("Rails", Vector3.ZERO); deck.left.build()
	for n: String in ["Vents", "Grabs"]: room.add_child(deck.ground.put(n))
	await process_frame; var called := {}; for set_: Fitted in [deck.skins, deck.ground, deck.left.skins]: for n: String in set_.pieces: called[set_.pieces[n]] = n
	var out := FileAccess.open(OS.get_environment("OUT"), FileAccess.WRITE); var many := 0
	for m: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
		var n: String = called[m.mesh]; if NOT.any(func(w: String) -> bool: return n.begins_with(w)): continue
		var all := m.mesh.get_faces(); var at := m.global_transform; var put := PackedVector3Array()
		for k in range(0, all.size(), 3):
			var a := at * all[k]; if a.y > HIGH: continue
			put.append_array([a, at * all[k + 1], at * all[k + 2]])
		many += put.size() / 3; print(n, " ", put.size() / 3); if put.size(): out.store_buffer(put.to_byte_array())
	out.close(); print("triangles ", many); quit()
