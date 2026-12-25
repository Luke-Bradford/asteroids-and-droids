## Pictures of the menu. AAD_SANDBOX=1 SHOTS=<folder> godot --path game -s dev/menu_stills.gd
extends SceneTree
func _initialize() -> void:
	root.size = Vector2i(1280, 720); root.title = "CURRENT GAME, menu pictures"; await process_frame; MillLink.answers_on = "127.0.0.1"; MillLink.answers_at = 25999; var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.open_menu(); for k in 20: await process_frame
	var shot := func(n: String) -> void: root.get_texture().get_image().save_png(OS.get_environment("SHOTS") + "/menu-%s.png" % n)
	shot.call("1"); g.menu._company = true; g.menu._fill(); for k in 6: await process_frame
	shot.call("2"); g.menu.opened.emit(); for k in 6: await process_frame
	shot.call("3"); g.menu.shut.emit(); g.menu.boarded.emit("", "abc"); for k in 6: await process_frame
	shot.call("4"); MillLink.shut(); quit()
