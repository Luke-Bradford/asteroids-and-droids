extends Station
## Power to each system, what the forge makes, and what is in the hold.

const ABOUT := {"engines": "speed and turning", "scanner": "sweep speed", "lasers": "cuts faster, hotter", "tractor": "pull on loose ore", "forge": "build speed"}

func _init() -> void: title = "SHIP SYSTEMS"


func paint() -> void:
	var spare := sim.supply() - sim.demand()
	text(Vector2(24, 86), "POWER", 18, DIM); text_right(476, 86, "%d of %d in use" % [sim.demand(), sim.supply()], 18, AMBER if spare > 0 else BAD)
	for k in sim.supply(): draw_rect(Rect2(24 + k * 34, 96, 28, 14), AMBER if k < sim.demand() else FAINT, k < sim.demand(), -1.0 if k < sim.demand() else 2.0)
	for k in Sim.POWERED.size():
		var id := Sim.POWERED[k]; var y := 124.0 + k * 62.0; var up := sim.online(id)
		text(Vector2(24, y + 24), Sim.SYSTEM_NAMES[id], 21, AMBER if up else BAD)
		text(Vector2(24, y + 44), ABOUT[id] if up else "offline: needs repair", 14, DIM if up else BAD)
		button(Rect2(236, y + 4, 40, 42), "-", func() -> void: sim.set_power(id, sim.power[id] - 1), false, sim.power[id] > 0, 26)
		for p in Sim.MAX_PIPS:
			var r := Rect2(284 + p * 37, y + 8, 31, 34); var on: bool = p < sim.power[id]
			draw_rect(r, (AMBER if up else BAD) if on else FAINT, on, -1.0 if on else 2.0)
			area(r, func() -> void: sim.set_power(id, p + 1))
		button(Rect2(436, y + 4, 40, 42), "+", func() -> void: sim.set_power(id, sim.power[id] + 1), false, spare > 0 and sim.power[id] < Sim.MAX_PIPS, 26)
	text(Vector2(24, 462), "ORE         HOLD   AT FORGE", 17, DIM)
	for k in Sim.ORES.size():
		var ore := Sim.ORES[k]; var y := 470.0 + k * 40.0; var col: Color = Sim.ORE_COLOURS[ore]
		text(Vector2(24, y + 25), Sim.ORE_NAMES[ore], 20, col); text_right(212, y + 25, "%d" % int(sim.hold[ore]), 20); text_right(310, y + 25, "%d" % int(sim.feed[ore]), 20, DIM)
		button(Rect2(356, y + 2, 120, 32), "DUMP", func() -> void: sim.dump(ore), false, sim.hold[ore] >= 1.0, 16)
	var x := 510.0
	text(Vector2(x, 86), "FORGE", 18, DIM)
	if sim.queue.is_empty(): text(Vector2(x + 90, 86), "idle", 18, DIM)
	else:
		var job := sim.queue[0]
		text(Vector2(x + 90, 86), "%s%s" % [Sim.RECIPES[job.id].name, "" if job.paid else ": waiting for ore"], 18, TEAL)
		bar(Rect2(x, 94, 474, 16), job.done / Sim.RECIPES[job.id].seconds, TEAL)
	var n := 0
	for id: String in Sim.RECIPES:
		var spec: Dictionary = Sim.RECIPES[id]; var y := 122.0 + n * 100.0; n += 1
		var r := Rect2(x, y, 474, 92); draw_rect(r, FAINT, false, 2.0)
		var queued := sim.queue.any(func(j: Dictionary) -> bool: return j.id == id)
		var done: bool = sim.built.has(id) and id != "droid"
		text(Vector2(x + 12, y + 27), spec.name, 21, GOOD if done else AMBER, true)
		text(Vector2(x + 12, y + 50), spec.about, 14, DIM)
		var cx := x + 12
		for ore: String in spec.cost:
			var have := sim.stock(ore) - sim.spoken_for(ore)
			var note := "%s %d/%d" % [Sim.ORE_NAMES[ore], mini(int(maxf(have, 0)), spec.cost[ore]), spec.cost[ore]]
			text(Vector2(cx, y + 78), note, 16, Sim.ORE_COLOURS[ore] if have >= spec.cost[ore] or done or queued else BAD); cx += 116
		button(Rect2(x + 368, y + 54, 98, 32), "FITTED" if done else ("QUEUED" if queued else "MAKE"), func() -> void: sim.order(id), done, sim.can_order(id), 18)
