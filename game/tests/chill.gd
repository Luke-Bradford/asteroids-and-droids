extends SceneTree
## How warm a droid is, by itself: how long it lasts in the dark, what a coat does, and what a hot thing beside it does.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## Seconds till it seizes with so much round it, or till `most`.
func lasts(round_: float, hot: Array, coat: bool, most := 1.0e6) -> float:
	var c := MillChill.new(); var t := 0.0
	while t < most and not c.seized(): c.out(10.0, round_, hot, coat); t += 10.0
	return t


func _init() -> void:
	ok(absf(MillChill.gains(290.0, 125.0, [], false) + 497.0) < 25.0, "bare, it gives off some 700 W and makes 200: %.0f" % MillChill.gains(290.0, 125.0, [], false))
	var slow := MillChill.new(); var t := 0.0
	while slow.pace() == 1.0: slow.out(10.0, 125.0, [], false); t += 10.0
	t /= MillKettle.HASTE; ok(t > 240.0 and t < 540.0, "without a coat it begins to drag in some minutes aboard the Kettle: %.0f s" % t)
	var bare := lasts(125.0, [], false) / MillKettle.HASTE; ok(bare > 900.0 and bare < 1800.0, "and stops in twenty or so, for the colder it is the less it gives off: %.0f s" % bare)
	ok(lasts(125.0, [], true, 4.0e5) >= 4.0e5, "and in one as long as one likes"); var c := MillChill.new(); c.out(1.0e5, 125.0, [], true); ok(c.warm == MillChill.FULL, "for it is never cold at all: %.0f" % c.warm)
	ok(MillChill.gains(280.0, 125.0, [[1.5, 230000.0]], false) > 2000.0, "beside a slug from the mould a bare droid warms"); c = MillChill.new(); c.warm = 240.0; c.out(60.0, 125.0, [[1.5, 60000.0]], false); ok(c.warm > 240.0, "and by one that has gone red: %.1f" % c.warm)
	ok(c.pace() < 1.0 and c.pace() > MillChill.SLOWEST, "cold, it drags: %.2f" % c.pace()); c.warm = 270.0; ok(c.pace() == 1.0, "but not from the first"); c.warm = MillChill.SEIZES; ok(c.seized() and absf(c.pace() - MillChill.SLOWEST) < 0.001 and c.cold() == 1.0, "and then it stops")
	c.in_air(MillChill.MENDS); ok(c.warm == MillChill.FULL, "in air it is soon itself again"); c.out(1.0e6, 125.0, [], false); ok(c.warm >= 125.0, "nothing is colder than what is round it: %.0f" % c.warm)
	print("CHILL %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))
