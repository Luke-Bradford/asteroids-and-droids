extends SceneTree
## Loads every script and shader so mistakes show up at once. Exit code 1 if any fail.
func _initialize() -> void:
	var bad := 0
	for dir: String in ["mill", "halls", "kit", "space", "sim", "play", "tests", "dev"]:
		for f in DirAccess.get_files_at("res://" + dir):
			if f.ends_with(".gd"):
				var s := load("res://%s/%s" % [dir, f]) as GDScript
				if s == null or not s.can_instantiate(): bad += 1; print("BAD ", dir, "/", f)
				bad += _stolen(dir + "/" + f, FileAccess.get_file_as_string("res://%s/%s" % [dir, f]))
			elif f.ends_with(".gdshader"):
				# One that does not compile is loaded all the same, and only has nothing in it that could be set.
				var s := load("res://%s/%s" % [dir, f]) as Shader
				if s == null or s.get_shader_uniform_list().is_empty() and s.code.contains("uniform"): bad += 1; print("BAD ", dir, "/", f)
	quit(1 if bad else 0)


## `if a: x; if b: y` on one line takes the `else` or `elif` on the next line for its inner `if`. It compiles
## and does the wrong thing, so it is refused here.
func _stolen(file: String, text: String) -> int:
	var inner := RegEx.create_from_string("^(if|elif|for|while)\\b.*?:\\s+(.*;\\s*)?if\\b.*:"); var bad := 0; var before := ""; var n := 0
	for line in text.split("\n"):
		n += 1; var bare := line.strip_edges()
		if bare == "" or bare.begins_with("#"): continue
		if (bare.begins_with("else:") or bare.begins_with("elif ")) and _deep(line) == _deep(before) and inner.search(before.strip_edges()) != null: bad += 1; print("BAD %s:%d the branch belongs to the inner if above it" % [file, n])
		before = line
	return bad


func _deep(line: String) -> int: return line.length() - line.lstrip("\t").length()
