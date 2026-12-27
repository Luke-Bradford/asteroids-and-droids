extends SceneTree
## Waking the one at the last bed: what works, what does not, and that nothing is lost by getting it wrong.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## So much light on each part of it, watts to a square metre, until it wakes or cracks or so many seconds are gone.
func shine(w: MillSitter, on: Array, most := 900.0) -> float:
	var t := 0.0; var light: Array[float] = []; light.assign(on)
	while t < most and not w.awake and not w.cracked(): w.step(light, 0.1); t += 0.1
	return t


func _init() -> void:
	var w := MillSitter.new(); ok(w.warm.all(func(k: float) -> bool: return k == MillSitter.FOUND) and not w.awake, "it is found as cold as what is round it")
	var t := shine(w, [2500, 0, 0, 0]); ok(w.awake and not w.cracked(), "a little, on its chest, wakes it: %.0f s, %s" % [t, w.warm]); print("  it takes %.0f s" % t); ok(t > 150.0 and t < 420.0, "in some minutes")
	# What a new sheet sends from close by, or full sun.
	for much: float in [7000.0, 15000.0]: w = MillSitter.new(); t = shine(w, [much, 0, 0, 0]); ok(w.cracked() and not w.awake and t < 20.0, "%.0f W cracks it, soon: %.0f s" % [much, t])
	for on: Array in [[0, 0, 2500, 0], [0, 0, 0, 2500], [0, 2500, 0, 0], [2500, 2500, 2500, 2500]]: w = MillSitter.new(); t = shine(w, on); ok(w.cracked() and not w.awake, "limbs before the middle: %s" % [on])
	# Once it is warm through, more does no harm.
	w = MillSitter.new(); while w.warm[0] < MillSitter.GIVES + 1.0: w.step([2500.0, 0.0, 0.0, 0.0], 0.1)
	for n in 100: w.step([7000.0, 0.0, 0.0, 0.0], 0.1)
	ok(not w.cracked(), "past the brittle part it can be hurried")
	# Cracked, it has to settle, and then it can be begun again, from further on than the first time.
	w = MillSitter.new(); shine(w, [2500, 0, 0, 0], 40.0); var had := w.warm[0]; shine(w, [15000, 0, 0, 0]); ok(w.cracked(), "a careless moment"); var was := w.warm[0]; w.step([2500.0, 0.0, 0.0, 0.0], 0.1); ok(w.warm[0] <= was, "takes no more until it has settled"); t = 0.0
	while w.cracked() and t < 300.0: w.step([0.0, 0.0, 0.0, 0.0], 0.1); t += 0.1
	ok(t > 10.0 and t < 90.0, "which takes a while: %.0f s" % t); ok(w.warm[0] > MillSitter.FOUND + 5.0 and w.warm[0] < had + 40.0, "and it keeps some of what it was given: %.0f K" % w.warm[0]); t = shine(w, [2500, 0, 0, 0]); ok(w.awake, "begun again, it wakes")
	# Left alone half way it cools, and slowly.
	w = MillSitter.new(); shine(w, [2500, 0, 0, 0], 100.0); had = w.warm[0]; for n in 600: w.step([0.0, 0.0, 0.0, 0.0], 0.1)
	ok(w.warm[0] < had and w.warm[0] > had * 0.75, "a minute in the dark costs it something: %.0f to %.0f K" % [had, w.warm[0]]); for n in 36000: w.step([0.0, 0.0, 0.0, 0.0], 0.1)
	ok(w.warm[0] >= MillSitter.FOUND, "but never more than all of it")
	# Signs of it, in order.
	w = MillSitter.new(); var seen: Array[int] = []; while not w.awake: w.step([2500.0, 0.0, 0.0, 0.0], 0.1); if seen.is_empty() or seen[-1] != w.stirs(): seen.append(w.stirs())
	ok(seen == [0, 1, 2, 3, 4], "a tick, then its head, its hand, and all of it: %s" % [seen]); for n in 3000: w.step([0.0, 0.0, 0.0, 0.0], 0.1)
	ok(w.awake and w.stirs() == 4, "awake it keeps itself warm")
	# Kept.
	w = MillSitter.new(); shine(w, [2500, 0, 0, 0], 90.0); var d: Dictionary = JSON.parse_string(JSON.stringify(w.save())); var u := MillSitter.new(); ok(MillSitter.sound(d), "it can be kept"); u.restore(d); ok(range(MillSitter.PARTS).all(func(k: int) -> bool: return absf(u.warm[k] - w.warm[k]) < 0.001) and u.awake == w.awake and absf(u.sore - w.sore) < 0.001, "as it was")
	for junk: Variant in [null, {}, {"warm": [1, 2], "awake": false, "sore": 0}, d.merged({"warm": [90, 90, 90, "x"]}, true), d.merged({"warm": [90, 90, 90, 9999]}, true), d.merged({"awake": 1}, true), d.merged({"sore": -5}, true)]: ok(not MillSitter.sound(junk), "junk is not: %s" % [junk])
	print("SITTER %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))
