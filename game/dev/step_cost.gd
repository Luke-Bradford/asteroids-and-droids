extends "res://tests/fire.gd"
## What one long stride of the rules costs, part by part, while the ship sleeps under way. godot --headless --path game -s dev/step_cost.gd
func _initialize() -> void:
	var s := ready(); s.lever("strike"); run(s, 1.0); s.on.lance = false; s.intake.hung.clear(); const N := 300
	var t := Time.get_ticks_usec(); for k in N: s.step(3600.0)
	print("COST whole step %.3f ms" % ((Time.get_ticks_usec() - t) / 1000.0 / N)); var dt := 3600.0
	var parts := {"_solve": func() -> void: s._solve(), "power": func() -> void: s.power.step(s, dt), "wheels": func() -> void: s.wheels.step(s, dt), "fire": func() -> void: s.fire.step(s, dt), "turn": func() -> void: s.turn.step(dt), "voyage": func() -> void: s.voyage.step(s, dt),
		"home": func() -> void: s.home.step(s, dt), "heart": func() -> void: s.heart.step(s, dt), "kettle": func() -> void: s.kettle.step(s, dt), "parasol": func() -> void: s.parasol.step(s, dt), "gate": func() -> void: s.gate.step(s, dt), "garden": func() -> void: s.garden.step(s, dt), "forty": func() -> void: s.forty.step(s, dt),
		"intake": func() -> void: s.intake.step(s, dt), "picks": func() -> void: s.picks.step(s), "story": func() -> void: s.story.step(s), "mill": func() -> void: s._turn_mill(dt)}
	for id: String in parts:
		t = Time.get_ticks_usec(); for k in N: parts[id].call()
		print("COST %-8s %.3f ms" % [id, (Time.get_ticks_usec() - t) / 1000.0 / N])
	quit()
