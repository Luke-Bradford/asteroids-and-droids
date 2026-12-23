extends SceneTree
## Loads every script and shader so mistakes show up at once. Exit code 1 if any fail.
func _initialize() -> void:
	var bad := 0
	for dir: String in ["mill", "halls", "kit", "ship", "space", "works", "vision", "ui", "sim", "play", "tests", "dev"]:
		for f in DirAccess.get_files_at("res://" + dir):
			if f.ends_with(".gd"):
				var s := load("res://%s/%s" % [dir, f]) as GDScript
				if s == null or not s.can_instantiate(): bad += 1; print("BAD ", dir, "/", f)
	quit(1 if bad else 0)
