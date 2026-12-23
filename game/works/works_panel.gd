class_name WorksPanel
extends Station
## The wireless link, the workbench and the crusher's lever, drawn on one screen.

enum { POWER, DROIDS, MAKE, CRUSHER }
const PAGES: Array[String] = ["Power", "Droids", "Make", "Crusher"]
var works: WorksSim
var page := POWER
var become: Callable


func _draw() -> void:
	_hot.clear(); draw_rect(Rect2(Vector2.ZERO, size), BACK)
	if works == null: return
	text(Vector2(24, 40), ["THE LINK: POWER", "THE LINK: DROIDS", "WORKBENCH", "PRIMARY CRUSHER"][page], 30, AMBER, true); draw_line(Vector2(24, 54), Vector2(size.x - 24, 54), DIM, 2.0)
	match page:
		POWER: _power()
		DROIDS: _droids()
		MAKE: _make()
		CRUSHER: _crusher()


func _state(id: String) -> Array:
	var t: Dictionary = works.things[id]; var s := works.spec(id)
	if not t.fitted: return ["needs " + ", ".join((s.parts as Dictionary).keys().map(func(p: String) -> String: return "%d %s" % [s.parts[p], (WorksSim.PARTS[p].name as String).to_lower()])), BAD]
	if s.kind == "generator": return ["%d L%s" % [int(t.fuel), "" if t.on else ", stopped"], GOOD if works.output(id) > 0.0 else (BAD if t.fuel <= 0.0 else AMBER)]
	if s.kind in ["source", "junction"]: return ["ok" if works.net_of(id).supply > 0.0 else "no power", GOOD if works.net_of(id).supply > 0.0 else DIM]
	if s.kind == "door": return ["open" if t.open else "shut", GOOD if t.open else AMBER]
	if t.done: return ["done", GOOD]
	if not t.on: return ["off", DIM]
	return ["running", GOOD] if works.working(id) else ["no power", BAD]


func _power() -> void:
	var joined := works.joined(); var y := 78.0; var x := 24.0
	for section: String in WorksMap.SECTIONS:
		var here := joined.has(section); text(Vector2(x, y + 14), (WorksMap.SECTIONS[section] as String).to_upper(), 19, AMBER if here else FAINT, true)
		if here: text_right(x + 470, y + 14, "lit" if works.lit(section) else "dark", 16, GOOD if works.lit(section) else DIM)
		else: text_right(x + 470, y + 14, "not joined", 16, FAINT)
		y += 24.0
		if not here: y += 14.0; continue
		for id: String in WorksMap.THINGS:
			var s := works.spec(id)
			if s.kind in ["tank", "force", "crusher"]: continue
			var at: String = s.get("section", WorksMap.section_at(s.at) if s.has("at") else "")
			if at != section or (s.kind == "fix" and works.things[id].done): continue
			var state := _state(id); text(Vector2(x + 8, y + 15), s.name, 16, AMBER); text(Vector2(x + 214, y + 15), state[0], 14, state[1])
			if s.has("kw"): text_right(x + 402, y + 15, "%s%d" % ["+" if s.kind in ["source", "generator"] else "", int(s.kw)], 15, TEAL if s.kind in ["source", "generator"] else DIM)
			var can: bool = works.things[id].fitted and not s.kind in ["door", "junction", "fix", "relay"] and id != "rtg" and not (s.kind == "cradle" and works.things[id].done)
			if can: button(Rect2(x + 412, y, 58, 20), "ON" if works.things[id].on else "OFF", func() -> void: works.toggle(id), works.things[id].on, true, 14)
			y += 23.0
			if y > 520.0 and x < 100.0: x = 514.0; y = 78.0
		y += 12.0
		if y > 470.0 and x < 100.0: x = 514.0; y = 78.0
	var bx := 24.0; text(Vector2(24, 588), "LINES", 17, DIM)
	for n in works._nets:
		if n.supply <= 0.0 or bx > 800.0: continue
		var over: bool = n.demand > n.supply; text(Vector2(bx + 66, 588), "%.0f of %.0f kW%s" % [n.demand, n.supply, "  OVERLOAD" if over else ""], 16, BAD if over else AMBER); bar(Rect2(bx + 66, 598, 220, 18), n.demand / n.supply, BAD if over else AMBER)
		text(Vector2(bx + 66, 638), works.spec((n.members as Array).filter(func(i: String) -> bool: return works.output(i) > 0.0)[0]).name, 13, DIM); bx += 250.0


func _droids() -> void:
	for k in works.droids.size():
		var d := works.droids[k]; var y := 76.0 + k * 140.0; var kind: Dictionary = WorksMap.KINDS[d.kind]; draw_rect(Rect2(24, y, 960, 128), DIM if d.awake else FAINT, false, 2.0)
		text(Vector2(42, y + 36), d.name, 30, AMBER if d.awake else DIM, true); text(Vector2(140, y + 36), kind.name, 22, AMBER if d.awake else DIM); text(Vector2(42, y + 66), kind.about, 17, DIM)
		if not d.awake: text(Vector2(42, y + 102), "Dormant. Its cradle needs power and a cell or coil." if k > 0 else "", 17, BAD); continue
		text(Vector2(42, y + 102), "You" if k == works.player else "In the " + (WorksMap.ROOMS.get(WorksMap.room_at(d.at), ["passage"])[0] as String).to_lower().trim_prefix("the "), 17, TEAL)
		if kind.carry > 0.0: text(Vector2(300, y + 102), "Charge", 15, DIM); bar(Rect2(366, y + 88, 160, 17), d.charge / 100.0, BAD if d.charge < 15 else AMBER)
		if k == works.player: continue
		button(Rect2(804, y + 14, 162, 44), "BECOME", func() -> void: become.call(k), false, true, 21)
		for n in WorksSim.ORDERS.size():
			var o := WorksSim.ORDERS[n]
			if o == "gather" and kind.carry <= 0.0: continue
			button(Rect2(548 + n * 142, y + 76, 134, 36), WorksSim.ORDER_NAMES[o], func() -> void: works.give_order(k, o), d.order == o, true, 14)


func _make() -> void:
	var bench := works.bench_for(works.player); var y := 78.0
	text(Vector2(24, y + 16), ("At the " + works.spec(bench).name.to_lower() if bench != "" and works.near(works.player, bench) else ("Workshop fabricator, over the link" if bench != "" else "No bench in reach, or it has no power")), 18, TEAL if bench != "" else BAD)
	for k in 3:
		var r := WorksSim.RAW[k]; text(Vector2(500 + k * 164, y + 16), "%s %d" % [WorksSim.RAW_NAMES[r], works.bag[r]], 20, AMBER)
	var held: Array[String] = []; var count := 0
	for i: String in works.items:
		if works.items[i] > 0: count += works.items[i]; held.append("%d x %s" % [works.items[i], (WorksPieces.ITEMS[i].name as String).to_lower()])
	text(Vector2(24, y + 50), ("Brought in: " + ", ".join(held)).left(84) if count > 0 else "Nothing to grind up. Pieces off wreckage go in here.", 15, AMBER if count > 0 else DIM)
	button(Rect2(824, y + 26, 150, 36), "FEED IN %d" % count if count > 0 else "FEED IN", func() -> void: works.feed(works.player), false, bench != "" and count > 0, 17)
	y += 68.0
	for id: String in WorksSim.PARTS:
		var p: Dictionary = WorksSim.PARTS[id]; draw_rect(Rect2(24, y, 960, 58), FAINT, false, 2.0)
		text(Vector2(40, y + 25), p.name, 21, AMBER, true); text(Vector2(40, y + 47), p.about, 15, DIM); var cx := 404.0
		for r: String in p.cost: text(Vector2(cx, y + 36), "%s %d" % [WorksSim.RAW_NAMES[r], p.cost[r]], 17, AMBER if works.bag[r] >= p.cost[r] else BAD); cx += 92.0
		text_right(752, y + 36, "%d m" % int(works.cable) if id == "cable" else "have %d" % works.parts[id], 18, TEAL)
		button(Rect2(768, y + 8, 98, 42), "MAKE", func() -> void: works.make(works.player, id), false, bench != "" and works.can_make(id), 20)
		button(Rect2(876, y + 8, 98, 42), "BREAK", func() -> void: works.unmake(works.player, id), false, bench != "" and (works.cable >= 20.0 if id == "cable" else works.parts[id] > 0), 17); y += 63.0


func _crusher() -> void:
	var faults := works.crusher_faults(); var n := works.net_of("crusher")
	text(Vector2(40, 100), "JAW SPEED", 18, DIM); draw_rect(Rect2(40, 112, 640, 60), FAINT, false, 2.0)
	draw_rect(Rect2(40 + 640 * 0.52, 114, 640 * 0.16, 56), Color(BAD, 0.28)); text(Vector2(40 + 640 * 0.525, 194), "shakes here", 14, BAD)
	draw_rect(Rect2(44, 118, 632 * works.spin, 48), GOOD if works.spin > 0.95 else AMBER)
	for k in 6: draw_line(Vector2(40 + 128 * k, 172), Vector2(40 + 128 * k, 182), DIM, 2.0)
	text(Vector2(40, 236), "SHAKE", 18, DIM); bar(Rect2(40, 246, 640, 34), works.shake, BAD if works.shake > 0.5 else AMBER)
	text(Vector2(40, 322), "LINE LOAD  %.0f of %.0f kW" % [n.demand, n.supply], 18, BAD if n.demand > n.supply * 0.92 else DIM); bar(Rect2(40, 332, 640, 34), n.demand / maxf(n.supply, 1.0), BAD if n.demand > n.supply * 0.92 else AMBER)
	text(Vector2(740, 100), "LEVER", 18, DIM)
	for k in 6:
		var level := 5 - k; var on: bool = works.lever == level; draw_rect(Rect2(740, 112 + k * 44, 120, 38), AMBER if on else FAINT, on, -1.0 if on else 2.0); text(Vector2(790, 139 + k * 44), str(level), 24, BACK if on else DIM, true)
	button(Rect2(874, 112, 110, 126), "UP", func() -> void: works.pull(1), false, faults.is_empty() and works.lever < 5, 28); button(Rect2(874, 250, 110, 126), "DOWN", func() -> void: works.pull(-1), false, faults.is_empty() and works.lever > 0, 28)
	if faults.is_empty():
		text(Vector2(40, 424), "At speed. Nothing wrong." if works.flags.has("crushing") else "READY. Bring the lever up.", 26, GOOD, true)
		text(Vector2(40, 458), "It wants 36 kW flat out. Anything drawing on the same line counts against it.", 18, DIM); text(Vector2(40, 484), "Three-fifths speed shakes the jaws loose. Go through it.", 18, DIM)
		var x := 40.0; text(Vector2(40, 526), "SHED LOAD", 17, DIM)
		for id: String in n.members:
			var s := works.spec(id)
			if s.kind in ["load", "bench"] and id != "pump" and works.ready(id) and x < 900.0: button(Rect2(x, 538, 178, 54), "%s %d" % [(s.name as String).replace(" lighting", " lights").replace("Workshop f", "F"), int(s.kw)], func() -> void: works.toggle(id), works.things[id].on, true, 14); x += 188.0
	else:
		text(Vector2(40, 424), "WILL NOT START", 26, BAD, true)
		for k in faults.size(): text(Vector2(40, 460 + k * 32), faults[k], 20, AMBER)
