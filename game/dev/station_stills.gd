extends "res://dev/drum_stills.gd"
## Pictures of the cold windows and the pilot, asleep and at work. AAD_SANDBOX=1 SHOTS=<folder> [ONLY=..] godot -s dev/station_stills.gd

func _at(id: String, eye: Vector3, to: Vector3, name: String, settle := 30) -> void:
	var a := MillMap.place(id, eye); a.y = 0.0; await shot(name, a, MillMap.place(id, to), settle)


func _initialize() -> void:
	await wake(); var s := g.sim; s.events.clear()
	for n: int in s.items.keys():
		if s.items[n].where.begins_with("pilot"): g._embody(n); g._stand(n)
	s.frost = s.aims(); s.dish = 1.7; s.step(0.1); await wait(300)
	await _at("coolant", Vector3(-1.2, 0, 3.6), Vector3(-0.5, 1.45, 0), "wa1-front"); await _at("coolant", Vector3(-0.8, 0, 1.25), Vector3(-0.6, 1.55, 0), "wa2-near"); await _at("coolant", Vector3(1.9, 0, 2.0), Vector3(0.6, 1.5, 0), "wa3-split")
	await _at("coolant", Vector3(-5.5, 0, 12.0), Vector3(-0.5, 2.2, 0), "wa4-far")
	g.view.windows._hand = 1.0; await _at("coolant", Vector3(-1.0, 0, 1.15), Vector3(-1.0, 1.75, 0), "wa5-hand", 6); g.view.windows._hand = 0.0
	await _at("pilot", Vector3(0.2, 0, 2.6), Vector3(0.7, 1.65, -0.45), "pa1-front"); await _at("pilot", Vector3(0.5, 0, 1.0), Vector3(0.55, 0.75, -0.45), "pa2-near"); await _at("pilot", Vector3(3.6, 0, 6.5), Vector3(0.7, 3.2, -0.45), "pa3-far")
	g.view.pilot._wet = 1.0; await _at("pilot", Vector3(-0.6, 0, 1.3), Vector3(1.4, 0.0, 6.0), "pa4-marks")
	s.lever("pilot"); s.on.hall = false; s.on.coolant = false; s.frost = [0.0, 0.0]; g.view.pilot._warm = 0.0; await wait(90)
	await _at("coolant", Vector3(-1.2, 0, 3.6), Vector3(-0.5, 1.45, 0), "wb1-off"); await _at("pilot", Vector3(0.2, 0, 2.6), Vector3(0.7, 1.65, -0.45), "pb1-off"); quit()
