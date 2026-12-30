extends SceneTree
## The switch of the ring: its bar, its shade, how it cools, and its strap.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func _walked(r: MillRing, by: int) -> float:
	var t := 0.0
	while not r.out() and t < 1000.0:
		for k in by: r.lean(k)
		r.step(0.1); t += 0.1
	return t


func _init() -> void:
	var r := MillRing.new(); for k in 100: r.step(3600.0)
	ok(r.along == 0.0 and absf(r.kelvin - MillRing.SUNNY) < 0.5 and not r.cold(), "left alone it stays warm: %.1f" % r.kelvin); ok(r.undo() != "" and r.strap, "and its strap does not stir")
	# Leaned on.
	var one := _walked(r, 1); ok(one > 90.0 and one < 130.0, "one walks it out in about two minutes: %.0f s" % one); r = MillRing.new(); var two := _walked(r, 2); ok(two > 45.0 and two < one * 0.6, "and two in half that: %.0f s" % two)
	r = MillRing.new(); for k in 20: r.lean(0); r.step(0.1)
	var at := r.along; for k in 600: r.step(0.1)
	ok(r.fast == 0.0 and r.along > at and r.along < at + 8.0, "let go of, it runs on a little and stops: %.1f and %.1f" % [at, r.along]); at = r.along; r.kick(-900.0); r.step(1.0); ok(r.along == at and r.fast == 0.0, "it never goes back")
	# Kicked by stones that have fallen the height of the house: three good ones and it is there, but not with one.
	var kick := 60.0 * sqrt(2.0 * 9.8 * 13.0); r = MillRing.new(); r.kick(kick); for k in 900: r.step(0.1)
	ok(r.along > 10.0 and r.along < 30.0, "one stone: %.1f m" % r.along); for n in 2: r.kick(kick); for k in 900: r.step(0.1)
	ok(r.along > MillRing.LONG * 0.6, "three, one after another: %.1f m" % r.along); r = MillRing.new(); for n in 3: r.kick(kick); r.step(4.0)
	for k in 900: r.step(0.1)
	ok(r.out(), "three quickly, and it is out"); r = MillRing.new(); r.kick(INF); r.kick(NAN); r.step(0.1); ok(r.fast == 0.0, "nonsense does not move it")
	# In shade it is cold after a night or two, and not before; half covered it never is.
	r = MillRing.new(); r.along = MillRing.LONG; r.step(6.0 * 3600.0); ok(not r.cold(), "not in six hours: %.0f K" % r.kelvin); var t := 6.0; while not r.cold() and t < 400.0: r.step(3600.0); t += 1.0
	ok(t > 20.0 and t < 40.0, "but in a day and a half: %.0f h" % t); var fine := MillRing.new(); fine.along = MillRing.LONG; for k in int(t * 360.0): fine.step(10.0)
	ok(absf(fine.kelvin - r.kelvin) < 1.0, "however time is cut up: %.1f and %.1f" % [fine.kelvin, r.kelvin]); var half := MillRing.new(); half.along = MillRing.LONG * 0.5; for k in 1000: half.step(3600.0)
	ok(not half.cold() and half.kelvin < 150.0, "half covered it stays at %.0f K" % half.kelvin); var most := MillRing.new(); most.along = MillRing.LONG * 0.95; for k in 1000: most.step(3600.0)
	ok(most.cold(), "a gap at the end does no harm: %.0f K" % most.kelvin)
	ok(r.undo() == "" and not r.strap, "cold, its strap comes off"); ok(r.undo() != "", "once")
	# Kept.
	var d: Dictionary = JSON.parse_string(JSON.stringify(r.save())); ok(MillRing.sound(d), "it can be kept"); var o := MillRing.new(); o.restore(d); ok(is_equal_approx(o.kelvin, r.kelvin) and o.along == r.along and o.strap == r.strap, "and is the same")
	for q: Array in [["along", -1.0], ["along", 1e9], ["along", "x"], ["fast", INF], ["kelvin", 0.0], ["kelvin", NAN], ["strap", 1], ["strap", null], ["rider", 2], ["rider", "x"], ["looks", 0.5]]: var w := d.duplicate(); w[q[0]] = q[1]; ok(not MillRing.sound(w), "nonsense is not believed: %s" % [q])
	print("RING %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
