extends SceneTree
## Across to the still point of Long Tom and back again: where one is, how one lies, and that nothing jumps when what turned stands still.
## godot --headless --path game -s tests/over.gd
var _bad := 0
var _good := 0
const DT := 1.0 / 60.0
const LIP := Vector3(24.4, 0.05, 40.0)

func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)
func _initialize() -> void:
	_out(); _home(); _flung(); print("OVER %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func _out() -> void:
	for start: float in [0.0, 1.0, 2.2, 3.3, 4.4, 6.0]:
		var t := MillTurn.new(); t.angle = start; var o := MillOver.new(); o.out(t, LIP, Vector3.ZERO); var p := LIP; var fast := 0.0; var jerk := 0.0; var was := Vector3.ZERO; var roll := 0.0; var spins := 0.0; var s := 0.0
		while not o.done() and s < 200.0:
			t.step(DT); var q := o.step(t, DT); var v := (q - p) / DT; fast = maxf(fast, v.length()); jerk = maxf(jerk, (v - was).length() / DT); was = v; p = q; spins = maxf(spins, absf(o.roll(t) - roll) / DT); roll = o.roll(t); s += DT
		ok(s >= MillOver.TAKES - 0.1 and s < MillOver.TAKES + MillOver.MORE + 0.1, "from %.1f it takes %.0f s" % [start, s]); ok(fast < 19.0, "at most %.1f m/s" % fast); ok(jerk < 3.0, "nor any harder pushed than %.1f m/s each second" % jerk); ok(spins < 0.40, "and turned no faster than %.2f" % spins)
		var there := t.inside(p - MillTurn.PLACE, was); ok(there[0].distance_to(MillTurn.STILL + MillOver.HOLD) < 0.05, "it is where hands take hold: %s" % (there[0] - MillTurn.STILL)); ok(there[1].length() < 0.2, "and still beside it: %.2f m/s" % there[1].length())
		ok(absf(angle_difference(o.roll(t), t.angle)) < 0.01, "and turned as that is: %.2f and %.2f" % [o.roll(t), t.angle])


func _home() -> void:
	var t := MillTurn.new(); t.angle = 2.5; var from := MillTurn.STILL + Vector3(-3, 2, 1); var o := MillOver.new(); o.home(t, from, Vector3.ZERO); ok(absf(angle_difference(o.roll(t), t.angle)) < 0.01, "it begins turned as Long Tom is"); var p := o.at(t); ok(p.distance_to(MillTurn.PLACE + t.outside(from, Vector3.ZERO)[0]) < 0.01, "and where it is seen to be"); var s := 0.0
	while not o.done() and s < 200.0: t.step(DT); p = o.step(t, DT); s += DT
	ok(p.distance_to(MillOver.GATE) < 0.1, "it ends off the ship's side"); ok(absf(o.roll(t)) < 0.01, "the right way up"); ok(s < 60.0, "in %.0f s" % s)


## Whoever fell off it is going fast, and is gathered in.
func _flung() -> void:
	var t := MillTurn.new(); t.angle = 1.0; var o := MillOver.new(); var from := MillTurn.STILL + Vector3(0, -262, 0); o.home(t, from, Vector3.ZERO); var p := o.at(t); var first := o.step(t, DT); var v := (first - p) / DT; ok(absf(v.length() - 262 * MillTurn.FAST) < 1.0, "it goes on as it was going: %.1f m/s" % v.length()); var most := 0.0; var s := 0.0
	while not o.done() and s < 200.0: var q := o.step(t, DT); most = maxf(most, q.distance_to(MillTurn.PLACE)); p = q; s += DT
	ok(p.distance_to(MillOver.GATE) < 0.1 and s < 100.0, "and comes home in %.0f s" % s); ok(most < 900.0, "never farther than %.0f m" % most)
