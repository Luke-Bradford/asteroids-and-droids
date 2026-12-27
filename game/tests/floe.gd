extends SceneTree
## The ice in the Kettle's long way: which blocks can be got at, how long each takes, what is a way through, and how little heat does.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## Seconds of cutting till one is out, or -1.
func takes(f: MillFloe, c: Vector3i) -> float:
	var t := 0.0
	while t < 30.0: t += 0.05; if f.work(MillFloe.number(c), 0.05): return t
	return -1.0


func _init() -> void:
	var f := MillFloe.new(); var tonnes := f.left() * MillFloe.KG / 1000.0; ok(MillFloe.KG > 190.0 and MillFloe.KG < 205.0, "a block is some 200 kg: %.0f" % MillFloe.KG); ok(tonnes > 36.0 and tonnes < 42.0, "and all of it forty tonnes: %.1f" % tonnes)
	for n in f.full.size(): if MillFloe.number(MillFloe.cell(n)) != n or MillFloe.at(MillFloe.middle(n)) != n: ok(false, "each has one number"); break
	ok(MillFloe.at(Vector3.ZERO) == -1, "none at the hatch"); ok(MillFloe.at(MillFloe.FROM + Vector3(-0.1, 0.3, 0.3)) == -1, "nor just before the first")
	var deep := MillFloe.number(Vector3i(6, 1, 1)); ok(not f.bare(deep) and f.held(deep) == 6 and not f.work(deep, 100.0) and f.full[deep] == 1, "one in the middle of it cannot be got at")
	var t := takes(f, Vector3i(0, 1, 1)); ok(absf(t - 5 * MillFloe.CLEFT) < 0.11, "one in a flat face is held by five sides: %.2f s" % t); t = takes(f, Vector3i(0, 1, 2)); ok(absf(t - 4 * MillFloe.CLEFT) < 0.11, "the next to it by four: %.2f s" % t)
	ok(f.held(MillFloe.number(Vector3i(0, 0, 1))) == 4, "steel holds like ice, and where one is gone nothing does: %d" % f.held(MillFloe.number(Vector3i(0, 0, 1)))); ok(not f.work(MillFloe.number(Vector3i(0, 1, 1)), 1.0) and not f.work(-1, 1.0) and not f.work(9999, 1.0), "what is gone, or never was, is not cut")
	# A way through, on the side where nobody is.
	f = MillFloe.new(); ok(not f.through(1), "no way through as it is found"); t = 0.0; for x in MillFloe.MANY.x: t += maxf(0.0, takes(f, Vector3i(x, 1, 0)))
	ok(f.through(1) and not f.through(3), "one block at a time makes a way for a climber, and not for a walker"); ok(t > 60.0 and t < 100.0, "in about a minute and a half of cutting: %.0f s" % t); ok(f.full[deep] == 1 and f.bare(deep), "past whoever is in the middle, who can now be got at")
	for y: int in [0, 2]: for x in MillFloe.MANY.x: t += maxf(0.0, takes(f, Vector3i(x, y, 0)))
	ok(f.through(3) and not f.through(4), "three high lets a walker by"); ok(t > 150.0 and t < 260.0, "in some four: %.0f s" % t)
	# One that wanders.
	f = MillFloe.new(); for x in 7: takes(f, Vector3i(x, 1, 0))
	takes(f, Vector3i(6, 2, 0)); for x in range(6, 13): takes(f, Vector3i(x, 3, 0))
	ok(f.through(1), "it need not be straight")
	# Heat. A slug from the mould holds some 290 MJ, and that is a hundred kilograms.
	f = MillFloe.new(); var before := f.left(); var near := MillFloe.FROM + Vector3(-0.5, 0.9, 0.9); ok(f.melt(100.0, near) == 0 and f.left() == before, "a hundred kilograms driven off is half a block"); ok(absf(f.weighs() - (before * MillFloe.KG - 100.0)) < 0.001, "and is not there any more"); ok(f.melt(105.0, near) == 1 and f.left() == before - 1, "twice that is one")
	var n := MillFloe.at(MillFloe.FROM + Vector3(0.3, 0.9, 0.9)); ok(f.full[n] == 0, "the nearest"); ok(f.melt(1.0e9, near) > 100 and f.left() == 0 and f.through(4), "with heat enough all of it goes"); ok(f.nearest(near) == -1, "and then there is no nearest"); ok(f.melt(5.0, near) == 0, "nor anything to melt")
	_kept(); print("FLOE %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


func _kept() -> void:
	var f := MillFloe.new(); takes(f, Vector3i(0, 1, 1)); takes(f, Vector3i(12, 1, 2)); f.work(MillFloe.number(Vector3i(0, 0, 0)), 1.0); var d: Dictionary = JSON.parse_string(JSON.stringify(f.save())); var g := MillFloe.new(); var was := g.turns; ok(MillFloe.sound(d), "what it writes makes sense"); g.restore(d)
	ok(g.full == f.full and g.worked.size() == 1 and g.done(MillFloe.number(Vector3i(0, 0, 0))).distance_to(f.done(MillFloe.number(Vector3i(0, 0, 0)))) < 0.002, "all of it is kept"); ok(g.turns > was, "and whoever draws it is told"); was = g.turns; g.restore(d); ok(g.turns == was, "but not when nothing is new")
	for junk: Variant in [null, 7, {}, {"full": "ff", "worked": {}}, {"full": d.full}, {"full": "z" + (d.full as String).substr(1), "worked": {}}, {"full": d.full, "worked": {"x": [1, 0]}}, {"full": d.full, "worked": {"900": [0.5, 0]}}, {"full": d.full, "worked": {"3": ["much", 0]}}, {"full": d.full, "worked": {"3": 0.5}}, {"full": 5, "worked": {}}]: ok(not MillFloe.sound(junk), "this is not one: %s" % str(junk).left(50))
