extends SceneTree
## A droid drawn again has skins of its own, and everything that is done to droids is done to those too. A set that is there already stands in for
## one: here an old piece is given the shape and the skins of a maker's plate off the mills. godot --headless --path game -s tests/droid_skins.gd
var good := 0
var wrong := 0
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1; print("FAIL ", what)


func _paints(m: MeshInstance3D) -> Array: return range(m.mesh.get_surface_count()).map(func(k: int) -> Material: return m.get_surface_override_material(k))


func _initialize() -> void:
	const FROM := "MakerPilot"
	DroidModel.ready_pieces(); ok(DroidModel._pieces.has("M1_Body") and DroidModel._pieces.has("H4_Body"), "both droids are there")
	var plates := Fitted.new("mills", "mills"); for n: String in ["M1_Body", "M1_Cutter", "M1_Shin_House"]: plates.also(n, FROM)
	var old := DroidModel.piece("M1_Hip"); ok(old.get_surface_override_material(0) != null, "an old piece has its old paint")
	for n: String in ["M1_Body", "M1_Cutter", "M1_Shin_House"]: DroidModel._pieces[n] = plates.pieces[n]; DroidModel._worn[n] = plates

	var d := DroidModel.make("repair", [DroidModel.HOUSE]); root.add_child(d); var plain := DroidModel.make("repair"); root.add_child(plain)
	var body: MeshInstance3D; var extra := 0; var before := {}
	for m: MeshInstance3D in d.find_children("*", "MeshInstance3D", true, false):
		if m.get_meta("piece") == "M1_Body": body = m
		if m.get_meta("piece") == "M1_Shin_House": extra += 1; ok(m.get_parent().get_meta("piece") == "M1_Shin", "what it is put on over is under it")
		before[m] = _paints(m); ok(not (before[m] as Array).has(null), "no bare surface on %s" % m.get_meta("piece"))
	ok(extra == 4, "the droid of a house has something on each leg, %d" % extra)
	ok(plain.find_children("*", "MeshInstance3D", true, false).all(func(m: MeshInstance3D) -> bool: return m.get_meta("piece") != "M1_Shin_House"), "and no other has")
	ok(body.mesh == plates.pieces[FROM], "the new drawing took the place of the old"); ok(before[body] == _paints(body) and (before[body] as Array).any(func(m: Material) -> bool: return m is ShaderMaterial and (m as ShaderMaterial).shader.resource_path.contains("skin")), "in skins of its own")

	DroidModel.coat(d, true); ok(_paints(body).has(Hall.foil()), "a coat goes over them")
	DroidModel.coat(d, false); for m: MeshInstance3D in before: ok(_paints(m).hash() == (before[m] as Array).hash(), "and off again as it was: %s" % m.get_meta("piece"))

	var hall := Hall.new(); DroidModel.lend(hall, "M1_Cutter", "PartArm"); var part := hall.put("PartArm", Vector3.ZERO); ok(part.mesh == plates.pieces[FROM] and not _paints(part).has(null), "the hall can lay one out under another name")
	DroidModel.lend(hall, "M1_Hip", "OldPart"); ok(hall.dressed.has("OldPart") == DroidModel._worn.has("M1_Hip") and not _paints(hall.put("OldPart", Vector3.ZERO)).has(null), "and one as it comes, drawn again or not")

	var six := DroidModel.make("hauler"); root.add_child(six); var stands := {}; var knocked := {}
	for w in six.wheels: stands[snappedf(fposmod(w.rotation.x, TAU), 0.01)] = true; knocked[(w as MeshInstance3D).get_instance_shader_parameter("which")] = true
	ok(stands.size() == six.wheels.size(), "no two wheels stand at the same angle"); ok(knocked.size() == six.wheels.size() or not DroidModel._worn.has("H4_Tyre"), "nor were they knocked in the same places")
	ok(not DroidModel._worn.has("H4_Arm") or (six.arms[0].upper as MeshInstance3D).get_instance_shader_parameter("which") != (six.arms[1].upper as MeshInstance3D).get_instance_shader_parameter("which"), "nor its two arms")

	var h := DroidModel.make("hauler"); root.add_child(h); var ram: MeshInstance3D = h.arms[0].cyl; ok(is_equal_approx(ram.transform.basis.x.length(), DroidModel.BORROWED) == not DroidModel._pieces.has("H4_Cyl"), "a borrowed ram is made bigger")
	DroidModel._pieces.H4_Cyl = DroidModel._pieces.M1_Cyl; DroidModel._pieces.H4_Rod = DroidModel._pieces.M1_Rod; for n: String in ["Cyl", "Rod"]: if DroidModel._worn.has("M1_" + n): (DroidModel._worn["M1_" + n] as Fitted).also("H4_" + n, "M1_" + n); DroidModel._worn["H4_" + n] = DroidModel._worn["M1_" + n]
	var own := DroidModel.make("hauler"); root.add_child(own); ok(is_equal_approx((own.arms[0].cyl as Node3D).transform.basis.x.length(), 1.0), "its own is as big as it was drawn")
	ok((own.arms[0].cyl as Node3D).transform.origin.is_equal_approx(ram.transform.origin), "and stands where the other did")

	var c := ClimberModel.new(); root.add_child(c); c.build(); var whole := c.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return not (String(m.get_meta("piece")).begins_with("S6_Upper") or String(m.get_meta("piece")).begins_with("S6_Lower")))
	ok(whole.size() == 41, "the climber is whole, %d" % whole.size()); var shins := {}; var over := {}
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
		if m.get_meta("piece") == "S6_Shin": shins[m.get_instance_shader_parameter("which")] = true
		if m not in whole: over[m.get_meta("piece")] = true
	if ClimberModel._worn.has("S6_Shin"): ok(shins.size() == 6, "no two of its legs carry the same scratches"); ok(over.size() == 12, "and each has things of its own on it, %d" % over.size())
	hall.free(); print("%d good, %d wrong" % [good, wrong]); quit(wrong)
