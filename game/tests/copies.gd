extends SceneTree
## No two things of one kind wear alike, and each stays as it was: which copy it is goes by its number, that a save keeps.
## godot --headless --path game -s tests/copies.gd
var good := 0
var wrong := 0
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1; print("FAIL ", what)


func _which(hall: MillHall, n: int, kind: String) -> float:
	var t := MillItem.new(); root.add_child(t); t.setup(hall, n, {"kind": kind, "at": Vector3(0, 1, 0), "turn": Quaternion.IDENTITY})
	var got: Variant = t.model.get_instance_shader_parameter("which"); t.queue_free(); return float(got) if got != null else 0.0


func _initialize() -> void:
	var hall := MillHall.new(); root.add_child(hall); hall.build(false)
	for kind: String in ["Canister", "CableCoil", "Crate"]:
		ok(hall.dressed.has(kind), "%s has skins of its own" % kind); if not hall.dressed.has(kind): continue
		var seen := {}
		for n in 24: seen[_which(hall, n, kind)] = true
		ok(seen.size() == 24, "%s: %d looks for 24 of them" % [kind, seen.size()]); ok(seen.keys().all(func(w: float) -> bool: return w >= MillItem.COPIES), "%s: told that it is one of many" % kind)
		ok(_which(hall, 7, kind) == _which(hall, 7, kind), "%s: the same one looks the same" % kind)
	ok(_which(hall, 3, "JunkBeam") == _which(hall, 3, "JunkBeam"), "what has no skins of its own is left as it is")
	var says := FileAccess.get_file_as_string("res://kit/skin.gdshaderinc"); ok(says.contains("const float COPIES = %.1f;" % MillItem.COPIES), "the paint knows the same number")
	print("%d good, %d wrong" % [good, wrong]); quit(1 if wrong else 0)
