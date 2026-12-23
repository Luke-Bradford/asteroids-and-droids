extends SceneTree
## Bakes the halls' bounce light and keeps it, so the game need not at every start. Needs a
## window: run without --headless after any change to the halls or what stands in them.
func _initialize() -> void:
	await process_frame
	for f: String in ["mill_hall", "commons"]: DirAccess.remove_absolute("res://assets/models/%s/bounce.res" % f)
	var v := MillView.new(); root.add_child(v); v.build(); v.light_up()
	for h: Array in [[v.hall, "mill_hall"], [v.crew, "commons"]]:
		for g: VoxelGI in (h[0] as Node).find_children("*", "VoxelGI", true, false): print(h[1], " kept: ", ResourceSaver.save(g.data, "res://assets/models/%s/bounce.res" % h[1], ResourceSaver.FLAG_COMPRESS))
	quit()
