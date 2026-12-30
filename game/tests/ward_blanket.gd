extends SceneTree
## The blanket round S-1 when it stands: with every way its right arm is turned, how it lies is made of the shapes it was laid in, all in all once,
## and nothing jumps on the way from one to the next; the same of its steps, and of the fingers of both hands. godot --headless -s tests/ward_blanket.gd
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
	# As it walks its right arm swings, straight: nothing lifts the blanket then, and it is laid in none of the ways it has for an arm held out.
	s.pose("stand_wrapped"); var hangs: Basis = s.joints.UpperArm.basis
	for turn in range(-int(MillNurseBody.ARMS), int(MillNurseBody.ARMS) + 1):
		s.joints.UpperArm.basis = Basis(Vector3.RIGHT, deg_to_rad(turn)) * hangs; var on := _lies(s)
		ok(range(count).all(func(k: int) -> bool: return on[k] < 0.01 or names[k].begins_with("loose") or names[k].begins_with("arm-")), "an arm that swings %d degrees lifts nothing: %s" % [turn, on])
	s.pose("stand_wrapped"); var steps := names.filter(func(n: String) -> bool: return n.begins_with("step")); ok(steps.size() == 2, "and one for a step with either leg")
	for n: String in steps:
		var a := deg_to_rad(n.trim_prefix("step").to_float() / 10.0); (s.joints.Thigh as Node3D).basis = Basis(Vector3.RIGHT, a); (s.joints.ThighL as Node3D).basis = Basis(Vector3.RIGHT, -a); ok(absf(_lies(s)[names.find(n)] - 1.0) < 0.001, "%s is for that leg in front" % n)
	for left in 2:
		var hand := s._hands[left]; var kinds := hand.get_blend_shape_count(); ok(kinds >= 4, "fingers close in steps: %d" % kinds)
		for k in kinds:
			var much := String((hand.mesh as ArrayMesh).get_blend_shape_name(k)).trim_prefix("curl").to_float(); (s.joints["FingersL" if left else "Fingers"] as Node3D).basis = Basis(Vector3.BACK, deg_to_rad(much if left else -much)); s._close(hand, s._turned(left == 1)); ok(absf(hand.get_blend_shape_value(k) - 1.0) < 0.001, "turned %.0f degrees they are closed so far" % much)
	s.free(); print("WARD BLANKET %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)


func _lies(s: SitterModel) -> Array[float]:
	s._lay(); var on: Array[float] = []
	for k in s.cape.get_blend_shape_count(): on.append(s.cape.get_blend_shape_value(k))
	return on


func _most(s: SitterModel) -> int: var on := _lies(s); return on.find(on.max())


## The shape that was laid with the arm as far forward as it is now.
func _nearest(names: Array[String], s: SitterModel) -> int:
	var off: Array = names.map(func(n: String) -> float: return 999.0 if n.begins_with("step") else absf(n.trim_prefix("arm").trim_prefix("bent").trim_prefix("loose").to_float() / 10.0 - s._forward())); return off.find(off.min())
