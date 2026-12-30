extends SceneTree
## The blanket round S-1 when it stands: with every way its right arm is turned, how it lies is made of the shapes it was laid in, all in all once,
## and nothing jumps on the way from one to the next. godot --headless -s tests/ward_blanket.gd
var good := 0
var bad := 0


func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: bad += 1; print("  FAILED: ", what)


func _init() -> void:
	var s := SitterModel.new("stand_wrapped"); var count := s.cape.get_blend_shape_count(); var names: Array[String] = []
	for k in count: names.append(String((s.cape.mesh as ArrayMesh).get_blend_shape_name(k)))
	ok(count >= 5 and names.any(func(n: String) -> bool: return n.begins_with("bent")), "it has all its shapes: %s" % [names])
	ok(_lies(s).all(func(w: float) -> bool: return w < 0.001), "with the arm hanging it lies as it was drawn")
	s.pose("holds"); ok(_most(s) == _nearest(names, s), "holding, it lies as it was laid for that")
	for how: String in ["stand_wrapped", "holds", "palm"]:
		var was: Array[float] = []
		for turn in range(-25, 26):
			s.pose(how); var arm: Node3D = s.joints.UpperArm; arm.basis = Basis.from_euler(arm.basis.get_euler() + Vector3(deg_to_rad(turn), 0, 0)); var on := _lies(s)
			var all := 0.0; var step := 0.0
			for k in count: all += on[k]; step = maxf(step, absf(on[k] - was[k]) if was else 0.0)
			ok(all < 1.001 and on.min() >= 0.0, "%s %d: never more than one of it: %.2f" % [how, turn, all]); ok(step < 0.35, "%s %d: it does not jump: %.2f" % [how, turn, step]); was = on
	s.free(); print("WARD BLANKET %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)


func _lies(s: SitterModel) -> Array[float]:
	s._lay(); var on: Array[float] = []
	for k in s.cape.get_blend_shape_count(): on.append(s.cape.get_blend_shape_value(k))
	return on


func _most(s: SitterModel) -> int: var on := _lies(s); return on.find(on.max())


## The shape that was laid with the arm as far forward as it is now.
func _nearest(names: Array[String], s: SitterModel) -> int:
	var off: Array = names.map(func(n: String) -> float: return absf(n.trim_prefix("arm").trim_prefix("bent").to_float() / 10.0 - s._forward())); return off.find(off.min())
