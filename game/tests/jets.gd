extends SceneTree
## Getting about outside, where nothing falls: gas to push with, and the way home. No pictures.
## godot --headless --path game -s tests/jets.gd
const DT := 1.0 / 60.0
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	_gas(); _load(); _filled(); _home(); _round(); _falls()
	print("JETS %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


func _gas() -> void:
	var j := MillJets.new(); var v := Vector3.ZERO; ok(j.gas == MillJets.FULL, "full to begin with")
	for k in 180: v = j.burn(v, Vector3.RIGHT, 1.0, DT)
	ok(absf(v.x - MillJets.PACE) < 0.01 and v.length() < MillJets.PACE + 0.01, "it goes the way asked: %s" % v); ok(absf(MillJets.FULL - j.gas - MillJets.PACE) < 0.05, "and that is what it costs: %.2f" % (MillJets.FULL - j.gas))
	var had := j.gas; v = j.burn(v, Vector3.RIGHT, 1.0, DT); ok(absf(j.gas - had) < 0.001 and j.hiss == 0.0, "going so already costs nothing"); v = j.burn(v, Vector3.ZERO, 1.0, DT); ok(j.gas == had and v.x > 2.5, "nor does asking for nothing, and nothing slows it")
	ok(j.burn(Vector3(5, 0, 0), Vector3.RIGHT, 1.0, DT).x >= 5.0, "it never holds back who goes faster"); var b := j.burn(v, Vector3.LEFT, 1.0, DT); ok(b.x < v.x and j.hiss > 0.0, "the other way, it brakes")
	for k in 4000: v = j.burn(v, Vector3.UP if k % 200 < 100 else Vector3.DOWN, 1.0, DT)
	ok(j.gas == 0.0, "and then there is none"); var was := v; v = j.burn(v, Vector3.LEFT, 1.0, DT); ok(v == was, "and it does nothing")


func _load() -> void:
	var a := MillJets.new(); var b := MillJets.new(); var va := Vector3.ZERO; var vb := Vector3.ZERO; for k in 30: va = a.burn(va, Vector3.UP, 1.0, DT); vb = b.burn(vb, Vector3.UP, 0.5, DT)
	ok(vb.y < va.y * 0.6 and vb.y > 0.0, "slower with a load: %.2f %.2f" % [va.y, vb.y]); ok(absf((MillJets.FULL - a.gas) - (MillJets.FULL - b.gas)) < 0.01, "for as much gas")


func _filled() -> void:
	var j := MillJets.new(); j.gas = 0.0; ok(MillJets.fills_at(Vector3(18.8, 0.8, MillGround.PORT)) and MillJets.fills_at(MillPorch.AT + Vector3(3, 0, 0)), "at either way out"); ok(not MillJets.fills_at(Vector3(0, 0, 60)) and not MillJets.fills_at(Vector3(60, 10, 60)), "and nowhere else")
	var t := 0.0; while j.gas < MillJets.FULL and t < 60.0: j.fill(DT); t += DT
	ok(t > 1.5 and t < 4.0, "in seconds: %.1f" % t)


## Brought home from anywhere, whatever is in the way.
func _home() -> void:
	var to := Vector3(25.0, 0.1, 40.0); var rock := Vector3(147, 12, 44); var wide := 40.0
	for from: Vector3 in [Vector3(210, 12, 44), Vector3(200, 60, 40), Vector3(120, 70, 130), Vector3(45, 48, -14), Vector3(27, 5, 125), Vector3(33, -12, 60), Vector3(10, 45, 60), Vector3(150, -45, 30), Vector3(60, 10, 40)]:
		for beam: bool in [true, false]:
			var j := MillJets.new(); j.bring(beam); var p := from; var v := Vector3(3, 1, 0); var t := 0.0; var near := INF; var deep := INF
			while j.brought != MillJets.NOT and t < 120.0: v = j.drawn(p, v, to, [Vector4(rock.x, rock.y, rock.z, wide)] as Array[Vector4], DT); p += v * DT; t += DT; near = minf(near, p.distance_to(rock)); if p.y > 6.0 or p.y < -1.0: deep = minf(deep, p.x)
			ok(j.brought == MillJets.NOT and p.distance_to(to) < 1.0, "home from %s: %s in %.0f s" % [from, p, t]); ok(near > wide or from.distance_to(rock) <= wide, "and not through the rock: %.1f from %s" % [near, from]); ok(deep > 20.0 or from.x < 22.0, "nor the ship: %.1f from %s" % [deep, from]); ok(v.length() < 3.0, "set down softly: %.1f" % v.length()); ok(t < (45.0 if beam else 90.0), "in good time: %.0f s" % t)


## The start of it is a pull and not a blow.
func _round() -> void:
	var j := MillJets.new(); j.bring(true); var v := Vector3(5, 0, 0); var u := j.drawn(Vector3(180, 10, 90), v, Vector3(25, 0, 40), [Vector4(147, 12, 44, 40.0)] as Array[Vector4], DT); ok(u.distance_to(v) < MillJets.GAINS * DT + 0.001, "eased, not snatched"); j.leave(); ok(j.brought == MillJets.NOT, "let go of")


## Where things fall and where they do not.
func _falls() -> void:
	var s := MillSim.new(); var t := s.tender; ok(t.pull(s, Vector3(20, 0, 40), 1.0) == 1.0, "aboard it does"); ok(t.pull(s, Vector3(25, 0, 40), 1.0) == 0.0 and t.adrift(s, Vector3(25, 0, 40)), "on the deck nothing falls"); ok(not t.adrift(s, Vector3(21, 0, MillGround.PORT)), "nor lets go in the doorway")
