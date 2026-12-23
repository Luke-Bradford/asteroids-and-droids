extends Station
## Orders for the droids, and what each of them can see.

var chosen := 1
var feed: Texture2D
var take_over: Callable


func _init() -> void: title = "DROIDS"


func paint() -> void:
	chosen = clampi(chosen, 0, sim.droids.size() - 1)
	for k in sim.droids.size():
		var d := sim.droids[k]; var y := 70.0 + k * 52.0
		var row := Rect2(24, y, 560, 46)
		if k == chosen: draw_rect(row, FAINT)
		draw_rect(row, DIM if k == chosen else FAINT, false, 2.0)
		area(row, func() -> void: chosen = k)
		text(Vector2(36, y + 30), d.name, 24, AMBER if d.awake else DIM, true)
		text(Vector2(118, y + 21), "You" if k == sim.player else d.doing, 17, TEAL if k == sim.player else (AMBER if d.awake else DIM))
		text(Vector2(118, y + 40), "%s, %s" % [d.kind, Layout.room_name(Layout.room_at(d.at)).to_lower()], 14, DIM)
		if not d.awake: button(Rect2(462, y + 6, 114, 34), "WAKE", func() -> void: sim.wake(k), false, true, 20)
		elif k != sim.player: button(Rect2(462, y + 6, 114, 34), "BECOME", func() -> void: take_over.call(k), false, true, 18)
	var d := sim.droids[chosen]
	var view := Rect2(604, 70, 380, 238)
	draw_rect(view, Color.BLACK)
	if d.awake and feed != null and chosen != sim.player: draw_texture_rect(feed, view, false)
	else: text(view.position + Vector2(70, 126), "THIS UNIT IS YOU" if chosen == sim.player else "NO SIGNAL", 24, DIM)
	draw_rect(view, DIM, false, 2.0)
	text(view.position + Vector2(10, 228), "%s EYE" % d.name, 16, AMBER)
	text(Vector2(604, 336), "STANDING ORDER", 17, DIM)
	for k in Sim.ORDERS.size():
		var id := Sim.ORDERS[k]
		button(Rect2(604 + (k % 2) * 192, 346 + (k / 2) * 42, 186, 36), Sim.ORDER_NAMES[id], func() -> void: sim.set_order(chosen, id), d.order == id, d.awake and chosen != sim.player, 17)
	text(Vector2(24, 460), "SHIP CONDITION     press to send %s there now" % d.name, 17, DIM)
	for k in Sim.SYSTEMS.size():
		var id := Sim.SYSTEMS[k]; var x := 24.0 + (k % 4) * 242.0; var y := 474.0 + (k / 4) * 84.0
		var r := Rect2(x, y, 234, 74); var level: float = sim.condition[id]
		var can: bool = d.awake and chosen != sim.player and level < 100.0
		if can and r.has_point(pointer): draw_rect(r, FAINT)
		draw_rect(r, DIM if can else FAINT, false, 2.0)
		if can: area(r, func() -> void: sim.send(chosen, id))
		text(Vector2(x + 10, y + 26), Sim.SYSTEM_NAMES[id], 19)
		text_right(x + 224, y + 26, "%d%%" % int(level), 19, BAD if level < Sim.OFFLINE_BELOW else AMBER)
		bar(Rect2(x + 10, y + 36, 214, 14), level / 100.0, BAD if level < Sim.OFFLINE_BELOW else (GOOD if level >= 100.0 else AMBER), Sim.OFFLINE_BELOW / 100.0)
		var who: Array[String] = []
		for o in sim.droids:
			if o.job.get("system", "") == id: who.append(o.name)
		text(Vector2(x + 10, y + 67), ", ".join(who) if not who.is_empty() else ("OFFLINE" if level < Sim.OFFLINE_BELOW else ""), 14, TEAL if not who.is_empty() else BAD)
