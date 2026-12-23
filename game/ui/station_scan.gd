extends Station
## The field around the ship: sweep it, read the rocks, choose one.

const MAP := Rect2(24, 70, 570, 562)
var reach := 800.0
var hail: Callable


func _init() -> void: title = "SCANNER"


func paint() -> void:
	draw_rect(MAP, Color(0.01, 0.018, 0.018)); draw_rect(MAP, DIM, false, 2.0)
	var mid := MAP.get_center(); var scale := MAP.size.x * 0.48 / reach
	for k in range(1, 5): draw_arc(mid, MAP.size.x * 0.12 * k, 0, TAU, 64, Color(TEAL, 0.16), 1.5)
	for k in 12: draw_line(mid + Vector2.from_angle(k * TAU / 12) * 30, mid + Vector2.from_angle(k * TAU / 12) * MAP.size.x * 0.48, Color(TEAL, 0.07), 1.5)
	if sim.scanning > 0.0:
		var far := (Sim.DEEP_RANGE if sim.scan_deep else Sim.SCAN_RANGE) * sim.scanning * scale
		for k in 10: draw_arc(mid, maxf(1.0, minf(far - k * 3.0, MAP.size.x * 0.49)), 0, TAU, 72, Color(TEAL, 0.5 - k * 0.05), 3.0)
	for r in sim.rocks:
		if r.known == 0 and (sim.rock_range(r) > 420.0 or r.kind == "wreck"): continue
		var o := sim.rock_offset(r); var at := mid + Vector2(o.x, o.z) * scale
		if not MAP.grow(-6).has_point(at):
			if r.id != sim.target and r.kind != "wreck": continue
			at = mid + (at - mid).normalized() * MAP.size.x * 0.475
		var col: Color = BAD if r.kind == "wreck" else (Sim.ORE_COLOURS[r.kind] if r.known == 2 else DIM)
		var dot := maxf(5.0, r.radius * scale)
		if r.kind == "wreck": draw_rect(Rect2(at - Vector2(8, 8), Vector2(16, 16)), col if fmod(clock, 1.0) < 0.7 else FAINT, false, 3.0)
		elif r.known == 2: draw_circle(at, dot, Color(col, 0.55)); draw_arc(at, dot, 0, TAU, 20, col, 2.0)
		else: draw_arc(at, dot, 0, TAU, 14, col, 2.0)
		if r.id == sim.target: draw_rect(Rect2(at - Vector2.ONE * (dot + 7), Vector2.ONE * (dot + 7) * 2), AMBER, false, 2.0)
		if r.known == 2: text(at + Vector2(dot + 5, 5), r.name, 13, col)
		if r.known > 0: area(Rect2(at - Vector2(16, 16), Vector2(32, 32)), func() -> void: sim.target = r.id)
	draw_colored_polygon(PackedVector2Array([mid + Vector2(0, -12), mid + Vector2(8, 9), mid + Vector2(-8, 9)]), AMBER)
	draw_arc(mid, Sim.LASER_RANGE * scale, -PI / 2 - 0.9, -PI / 2 + 0.9, 24, Color(AMBER, 0.5), 2.0)
	for k in 3:
		var far: float = [450.0, 800.0, 2200.0][k]
		button(Rect2(MAP.position + Vector2(8 + k * 62, 8), Vector2(56, 28)), ["NEAR", "MID", "FAR"][k], func() -> void: reach = far, reach == far, true, 15)
	var x := 614.0
	var ready: Variant = sim.online("scanner") and sim.power["scanner"] > 0 and sim.scanning == 0.0
	button(Rect2(x, 70, 370, 50), "SWEEPING" if sim.scanning > 0.0 else "SWEEP", func() -> void: sim.scan(), sim.scanning > 0.0, ready, 26)
	button(Rect2(x, 128, 370, 40), "DEEP SWEEP" if sim.built.has("array") else "DEEP SWEEP: NEEDS ARRAY", func() -> void: sim.scan(true); reach = 2200.0, false, ready and sim.built.has("array"), 19)
	if not sim.online("scanner"): text(Vector2(x, 196), "Scanner offline. Droids can repair it.", 16, BAD)
	elif sim.power["scanner"] == 0: text(Vector2(x, 196), "No power to the scanner.", 16, BAD)
	if sim.target < 0: text(Vector2(x, 240), "Press a contact to read it.", 18, DIM); return
	var r := sim.rocks[sim.target]
	text(Vector2(x, 240), r.name, 28, AMBER, true)
	text(Vector2(x, 268), "%d m away" % maxf(0, sim.rock_range(r)) + ("" if r.kind == "wreck" else ", %d m across" % (r.radius * 2)), 18, DIM)
	if r.kind == "wreck":
		text(Vector2(x, 310), "Vessel. Fleet registry.", 20); text(Vector2(x, 338), "No reply to automatic call.", 20)
		button(Rect2(x, 370, 370, 60), "HAIL", func() -> void: hail.call(), false, sim.flags.has("wreck") and not sim.flags.has("ending"), 28)
		if not sim.flags.has("wreck"): text(Vector2(x, 460), "Too far for voice. Move closer.", 17, DIM)
	elif r.known == 2:
		text(Vector2(x, 306), "ORE VEINS", 17, DIM)
		for k in r.seams.size():
			var s: Dictionary = r.seams[k]; var y: Variant = 320.0 + k * 34.0; var col: Color = Sim.ORE_COLOURS[s.ore]
			text(Vector2(x, y + 20), Sim.ORE_NAMES[s.ore], 19, col if s.left > 0 else FAINT)
			bar(Rect2(x + 110, y + 5, 190, 18), s.left / 20.0, col)
			text_right(x + 370, y + 20, "%d t" % int(s.left) if s.left > 0 else "spent", 18, col if s.left > 0 else FAINT)
	button(Rect2(x, 578, 370, 54), "SET COURSE", func() -> void: sim.set_course(r.id), sim.course == r.id, r.known > 0 and sim.online("engines"), 24)
