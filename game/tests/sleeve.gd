extends SceneTree
## A pair of hoops that belong together: where a thing comes out, when, how fast, and what it does to the balance.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)
func near(a: Vector3, b: Vector3) -> bool: return a.distance_to(b) < 0.001


func _init() -> void:
	var w := MillSleeve.new()
	# One against a wall looking down z, the other on the floor looking up.
	w.hoops[0] = Transform3D(Basis.IDENTITY, Vector3(0, 1, 0)); w.hoops[1] = Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(10, 0, 0)); ok(near(w.hoops[1].basis.z, Vector3.UP), "the second looks up")
	var into := w.through(0, Transform3D(Basis.IDENTITY, Vector3(0, 1, 0.5))); ok(near(into.origin, Vector3(10, -0.5, 0)), "half a metre before the one is half a metre behind the other: %s" % into.origin)
	ok(near(w.turned(0, Vector3(0, 0, -3)), Vector3(0, 3, 0)), "in at three metres a second, out at three, the way the other looks: %s" % w.turned(0, Vector3(0, 0, -3)))
	var back := w.through(1, w.through(0, Transform3D(Basis(Vector3.UP, 0.7), Vector3(0.2, 1.3, 0.4)))); ok(near(back.origin, Vector3(0.2, 1.3, 0.4)) and back.basis.is_equal_approx(Basis(Vector3.UP, 0.7)), "through and back is where one was")
	# What goes in: only from before it, only inside the rim, only when it gets there, and only going in.
	var on := Vector3(0, 0, -1); ok(w.takes(0, Vector3(0, 1, 0.2), 0.25, on), "straight in"); ok(not w.takes(0, Vector3(0, 1, 0.5), 0.25, on), "not until it touches"); ok(not w.takes(0, Vector3(0, 1, 0.2), 0.25, -on), "nor coming away"); ok(not w.takes(0, Vector3(0, 1, -0.1), 0.25, on), "its back is shut"); ok(not w.takes(0, Vector3(1.0, 1, 0.2), 0.25, on), "past the rim"); ok(w.takes(1, Vector3(10, 0.2, 0), 0.25, Vector3.DOWN), "and the other takes things too")
	# Late, and once.
	ok(w.send(0, 3, Transform3D(Basis.IDENTITY, Vector3(0.1, 1, 0)), Vector3(0, 0, -2), 40.0, 0.2) == "", "a stone goes in"); var out := w.step(MillSleeve.LATE - 0.1); ok(out.is_empty(), "and is not there yet"); out = w.step(0.2); ok(out.size() == 1 and out[0].what == 3 and near(out[0].speed, Vector3(0, 2, 0)), "and then it is: %s" % [out]); ok(out[0].at.origin.y > 0.05 and near(Vector3(out[0].at.origin.x, 0, out[0].at.origin.z), Vector3(9.9, 0, 0)), "before the hoop and as far to one side: %s" % out[0].at.origin); ok(w.step(9.0).is_empty(), "once")
	# What went in at one weighs on it from when it goes in. The other is as much lighter, from when it comes out there: that is late too.
	ok(w.bears[0] == 40.0 and w.bears[1] == -40.0, "one bears it and the other is lighter: %s" % [w.bears]); ok(w.weighs(0) == MillSleeve.KG + 40.0 and w.weighs(1) == MillSleeve.KG - 40.0, "so the other falls upward"); ok(w.wide(0) < 1.0 and w.wide(0) > 0.7, "and the way is narrower: %.2f" % w.wide(0))
	w.send(1, 5, w.hoops[1], Vector3(0, -1, 0), 40.0, 0.2); ok(w.bears[1] == 0.0 and w.wide(1) == 1.0 and w.bears[0] == 40.0, "as much back, and this end is wide at once"); w.step(MillSleeve.LATE + 0.1); ok(w.bears[0] == 0.0 and w.wide(0) == 1.0, "and that one when it comes")
	# One droid through, and it is just too narrow for the same one to walk back, but not for a small one, nor with something sent before it.
	ok(w.send(0, -1, w.hoops[0], on, 140.0, MillSleeve.WALKER) == "", "a droid goes in"); w.step(MillSleeve.LATE + 0.1); ok(w.send(1, -1, w.hoops[1], Vector3.DOWN, 140.0, MillSleeve.WALKER) == MillSleeve.NARROW, "and does not get back like that: %.2f" % w.rim(1)); ok(w.rim(1) > MillSleeve.CLIMBER, "a climber would"); w.send(1, 5, w.hoops[1], Vector3.DOWN, 60.0, 0.2); ok(w.send(1, -1, w.hoops[1], Vector3.DOWN, 140.0, MillSleeve.WALKER) == "", "nor is a stone sent first for nothing"); w.step(9.0)
	# Three stones at one end, and the other takes a droid up with it.
	w = MillSleeve.new(); for k in 6: ok(w.send(0, k, w.hoops[0], on, 30.0, 0.2) == "", "stone %d" % k)
	w.step(9.0); ok(w.weighs(1) + 140.0 < 0.0, "six stones lift a droid: %.0f" % w.weighs(1)); ok(w.send(1, -1, w.hoops[1], on, 140.0, MillSleeve.CLIMBER) == "", "a climber can always get back"); w.step(9.0)
	# Never quite shut, and what is on its way still comes.
	for k in 30: w.send(0, k, w.hoops[0], on, 40.0, 0.01)
	ok(w.wide(0) >= MillSleeve.LEAST and w.wide(0) < 0.1, "it does not close altogether: %.2f" % w.wide(0)); ok(w.step(MillSleeve.LATE + 1.0).size() == 30, "what is in comes out")
	# Slowly in is slowly out, but out.
	w = MillSleeve.new(); w.hoops[1] = Transform3D(Basis.IDENTITY, Vector3(5, 0, 0)); w.send(0, 1, w.hoops[0], Vector3(0, 0, -0.01), 1.0, 0.1); out = w.step(MillSleeve.LATE + 0.1); ok(out[0].speed.z >= MillSleeve.PUSH - 0.001, "nothing stops in the way: %s" % out[0].speed)
	# The far one was carried off meanwhile: things come out where it is, and not where it was.
	w.send(0, 2, w.hoops[0], Vector3(0, 0, -1), 1.0, 0.1); w.hoops[1] = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, 0, 50)); out = w.step(MillSleeve.LATE + 0.1); ok(out[0].at.origin.distance_to(Vector3(0, 0, 50)) < 0.6 and out[0].speed.x > 0.5, "out where it is now: %s" % [out[0]])
	# Come, with no room for it: it is kept until it has some.
	var full := MillSleeve.new(); full.send(0, 4, full.hoops[0], Vector3(0, 0, -1), 30.0, 0.1); full.step(9.0); var late := MillSleeve.new(); ok(MillSleeve.sound(full.save()), "it can be kept so"); late.restore(JSON.parse_string(JSON.stringify(full.save()))); var then := late.step(0.1); ok(then.size() == 1 and then[0].what == 4 and late.bears == full.bears, "it comes again, and weighs no more for it: %s" % [then]); late.placed(4); late.step(0.1); ok(late.save().coming.is_empty(), "and once only")
	# Kept.
	w.placed(2); w.placed(1); w.send(0, 7, w.hoops[0], Vector3(0, 0, -1), 30.0, 0.1); w.set_[1] = true; var d := w.save(); ok(MillSleeve.sound(d), "it can be kept"); var o := MillSleeve.new(); o.restore(JSON.parse_string(JSON.stringify(d))); o.hoops = w.hoops.duplicate(); ok(o.bears == w.bears and o.set_ == w.set_ and o.coming.size() == 1 and o.step(MillSleeve.LATE)[0].what == 7, "with what is on its way: %s" % [o.coming])
	var fine := {"ids": [-1, -1], "bears": [0, 0], "set": [false, true], "coming": []}; ok(MillSleeve.sound(fine), "an empty one is")
	for wrong: Array in [["bears", [INF, 0]], ["bears", [0]], ["bears", "x"], ["ids", [1]], ["ids", [2, 2]], ["ids", ["a", 1]], ["coming", [1]], ["coming", [[0, 7, 1.0, 1.0, [0, 0, 0], [0, 0, 0, 1], [0, 0, 9e9]]]], ["coming", [[2, 7, 1.0, 1.0, [0, 0, 0], [0, 0, 0, 1], [0, 0, 0]]]], ["coming", null], ["set", [1, 0]], ["set", []]]: var with := fine.duplicate(); with[wrong[0]] = wrong[1]; ok(not MillSleeve.sound(with), "nonsense is not believed: %s" % [wrong])
	for wrong: Variant in [null, {}, 3]: ok(not MillSleeve.sound(wrong), "nor nothing at all")
	print("SLEEVE %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
