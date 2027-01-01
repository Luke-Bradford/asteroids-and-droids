extends SceneTree
## A game under test never touches what the player has: not their save, not their settings, whatever is pressed in it.
## It writes a save and settings to try this on, so it only runs with a user folder made for the purpose:
## APPDATA=<a folder of its own> AAD_APART=1 AAD_SANDBOX=1 godot --headless --path game -s tests/keeps.gd

var _bad := 0
func ok(good: bool, what: String) -> void: print("ok   " if good else "FAIL ", what); _bad += int(not good)
func put(path: String) -> void: var f := FileAccess.open(path, FileAccess.WRITE); f.store_string("the player's own"); f.close()
func whole(path: String) -> bool: return FileAccess.get_file_as_string(path) == "the player's own"


func _initialize() -> void:
	if not OS.has_environment("AAD_APART"): print("FAIL it needs a user folder of its own"); quit(1); return
	put(MillGame.SAVE); put(Settings.PATH); var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.save(); ok(whole(MillGame.SAVE), "saving leaves the save alone")
	g.settings.store(); ok(whole(Settings.PATH), "a choice in the menu leaves the settings alone")
	g._restart(); for k in 5: await process_frame
	ok(whole(MillGame.SAVE), "and so does starting again from the beginning")
	while not (current_scene is MillGame and (current_scene as MillGame).ready_to_play): await process_frame
	DirAccess.remove_absolute(MillGame.SAVE); DirAccess.remove_absolute(Settings.PATH); print("KEEPS %d failed" % _bad); quit(1 if _bad else 0)
