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
	# What goes in: only from before it, only inside the rim.
	ok(w.met(Vector3(0, 1, 0.2), Vector3(0, 1, -0.1)) == 0, "straight in"); ok(w.met(Vector3(0, 1, -0.2), Vector3(0, 1, 0.1)) == -1, "its back is shut"); ok(w.met(Vector3(1.0, 1, 0.2), Vector3(1.0, 1, -0.1)) == -1, "past the rim"); ok(w.met(Vector3(10, 0.1, 0), Vector3(10, -0.1, 0)) == 1, "and the other takes things too")
	# Late, and once.
	ok(w.send(0, "stone", Transform3D(Basis.IDENTITY, Vector3(0.1, 1, 0)), Vector3(0, 0, -2), 40.0, 0.2) == "", "a stone goes in"); var out := w.step(MillSleeve.LATE - 0.1); ok(out.is_empty(), "and is not there yet"); out = w.step(0.2); ok(out.size() == 1 and out[0].what == "stone" and near(out[0].speed, Vector3(0, 2, 0)), "and then it is: %s" % [out]); ok(out[0].at.origin.y > 0.05 and near(Vector3(out[0].at.origin.x, 0, out[0].at.origin.z), Vector3(9.9, 0, 0)), "before the hoop and as far to one side: %s" % out[0].at.origin); ok(w.step(9.0).is_empty(), "once")
	# What went in at one weighs on it, from when it goes in. The other is as much lighter.
	ok(w.bears(0) == 40.0 and w.bears(1) == -40.0, "one bears it and the other is lighter"); ok(w.wide() < 1.0 and w.wide() > 0.6, "and the way is narrower: %.2f" % w.wide()); w.send(1, "stone", w.hoops[1], Vector3(0, -1, 0), 40.0, 0.2); ok(w.wide() == 1.0 and w.bears(0) == 0.0, "as much back, and it is wide")
	# Too much, and it will not take it.
	for k in 3: w.send(0, k, w.hoops[0], Vector3(0, 0, -1), 40.0, 0.2)
	ok(w.wide() < 0.35, "three stones: %.2f" % w.wide()); ok(w.send(0, "me", w.hoops[0], Vector3(0, 0, -1), 75.0, 0.42) == MillSleeve.NARROW, "a droid does not go through that"); ok(w.met(Vector3(0.4, 1, 0.2), Vector3(0.4, 1, -0.1)) == -1, "nor anything off its middle"); ok(w.send(1, "me", w.hoops[1], Vector3(0, -1, 0), 75.0, 0.42) == MillSleeve.NARROW, "from either side"); ok(w.send(1, 9, w.hoops[1], Vector3(0, -1, 0), 40.0, 0.12) == "", "a stone goes back")
	# Never quite shut, and what is on its way still comes.
	for k in 30: w.send(0, k, w.hoops[0], Vector3(0, 0, -1), 40.0, 0.01)
	ok(w.wide() >= MillSleeve.LEAST and w.wide() < 0.1, "it does not close altogether: %.2f" % w.wide()); ok(w.step(MillSleeve.LATE + 1.0).size() >= 30, "what is in comes out")
	# Slowly in is slowly out, but out.
	w = MillSleeve.new(); w.hoops[1] = Transform3D(Basis.IDENTITY, Vector3(5, 0, 0)); w.send(0, "slow", w.hoops[0], Vector3(0, 0, -0.01), 1.0, 0.1); out = w.step(MillSleeve.LATE + 0.1); ok(out[0].speed.z >= MillSleeve.PUSH - 0.001, "nothing stops in the way: %s" % out[0].speed)
	# The far one was carried off meanwhile: things come out where it is, and not where it was.
	w.send(0, "late", w.hoops[0], Vector3(0, 0, -1), 1.0, 0.1); w.hoops[1] = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, 0, 50)); out = w.step(MillSleeve.LATE + 0.1); ok(out[0].at.origin.distance_to(Vector3(0, 0, 50)) < 0.6 and out[0].speed.x > 0.5, "out where it is now: %s" % [out[0]])
	# Kept.
	w.send(0, 7, w.hoops[0], Vector3(0, 0, -1), 30.0, 0.1); var d := w.save(); ok(MillSleeve.sound(d), "it can be kept"); var o := MillSleeve.new(); o.restore(JSON.parse_string(JSON.stringify(d))); o.hoops = w.hoops.duplicate(); ok(o.owes == w.owes and o.coming.size() == 1 and o.step(MillSleeve.LATE)[0].what == 7, "with what is on its way: %s" % [o.coming])
	for wrong: Variant in [null, {}, {"owes": INF, "coming": []}, {"owes": 0, "coming": [1]}, {"owes": 0, "coming": [[0, 7, 1.0, [0, 0, 0], [0, 0, 0, 1], [0, 0, 9e9]]]}, {"owes": 0, "coming": [[2, 7, 1.0, [0, 0, 0], [0, 0, 0, 1], [0, 0, 0]]]}, {"owes": "x", "coming": []}]: ok(not MillSleeve.sound(wrong), "nonsense is not believed: %s" % [wrong])
	print("SLEEVE %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
