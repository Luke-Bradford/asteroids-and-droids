extends Station
## Where the ship is going.

func _init() -> void: title = "HELM"


func paint() -> void:
	var mid := Vector2(216, 262); var r := 150.0
	draw_arc(mid, r, 0, TAU, 72, DIM, 2.0)
	for k in 36:
		var a := k * TAU / 36 - sim.heading - PI / 2
		draw_line(mid + Vector2.from_angle(a) * r, mid + Vector2.from_angle(a) * (r - (18 if k % 3 == 0 else 9)), DIM, 2.0)
		if k % 9 == 0: draw_string(BOLD, mid + Vector2.from_angle(a) * (r - 36) + Vector2(-7, 8), ["0", "90", "180", "270"][k / 9], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, AMBER)
	draw_colored_polygon(PackedVector2Array([mid + Vector2(0, -44), mid + Vector2(20, 32), mid + Vector2(0, 20), mid + Vector2(-20, 32)]), AMBER)
	if sim.target >= 0:
		var o := sim.rock_offset(sim.rocks[sim.target]); var a := atan2(o.x, -o.z) - PI / 2
		var tip := mid + Vector2.from_angle(a) * (r + 20)
		draw_circle(tip, 8, TEAL); draw_line(mid + Vector2.from_angle(a) * (r - 20), tip, TEAL, 3.0)
	text(Vector2(40, 446), "HEADING %03d" % int(fposmod(rad_to_deg(sim.heading), 360.0)), 20)
	text(Vector2(214, 446), "SPEED %4.1f m/s" % sim.speed, 20)
	var ok := sim.strength("engines") > 0.0
	if not ok: text(Vector2(40, 86), "Engines offline or without power.", 17, BAD)
	button(Rect2(40, 466, 116, 60), "PORT", func() -> void: sim.steer(sim.throttle, 0.0 if sim.wheel < 0 else -1.0), sim.wheel < 0 and sim.course < 0, ok, 22)
	button(Rect2(164, 466, 116, 60), "AHEAD", func() -> void: sim.steer(0.0, 0.0), sim.wheel == 0.0 and sim.course < 0 and sim.circling == 0, ok, 22)
	button(Rect2(288, 466, 116, 60), "STARBD", func() -> void: sim.steer(sim.throttle, 0.0 if sim.wheel > 0 else 1.0), sim.wheel > 0 and sim.course < 0, ok, 20)
	text(Vector2(40, 562), "THROTTLE", 17, DIM)
	for k in 5:
		var v: float = [-0.3, 0.0, 0.35, 0.7, 1.0][k]
		button(Rect2(40 + k * 74, 574, 68, 48), ["BACK", "STOP", "1/3", "2/3", "FULL"][k], func() -> void:
			if v == 0.0: sim.all_stop()
			else: sim.steer(v, sim.wheel), is_equal_approx(sim.throttle, v) and sim.course < 0 and sim.circling == 0, ok, 17)
	var x := 452.0
	text(Vector2(x, 88), "CONTACTS, NEAREST FIRST", 17, DIM)
	var near := sim.rocks.filter(func(o: Dictionary) -> bool: return o.known > 0)
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return sim.rock_range(a) < sim.rock_range(b))
	var wreck := near.filter(func(o: Dictionary) -> bool: return o.kind == "wreck")
	near = wreck + near.filter(func(o: Dictionary) -> bool: return o.kind != "wreck")
	if near.is_empty(): text(Vector2(x, 130), "None. Run a sweep at the scanner.", 19, AMBER)
	for k in mini(near.size(), 9):
		var o: Dictionary = near[k]; var row := Rect2(x, 100 + k * 46, 532, 40)
		var col: Color = BAD if o.kind == "wreck" else Sim.ORE_COLOURS[o.kind]
		if o.id == sim.target: draw_rect(row, FAINT)
		elif row.has_point(pointer): draw_rect(row, Color(FAINT, 0.5))
		draw_rect(row, DIM if o.id == sim.target else FAINT, false, 2.0)
		area(row, func() -> void: sim.target = o.id)
		text(row.position + Vector2(12, 27), o.name, 20); text(row.position + Vector2(190, 27), "VESSEL" if o.kind == "wreck" else "mostly " + Sim.ORE_NAMES[o.kind].to_lower(), 18, col)
		text_right(row.end.x - 12, row.position.y + 27, "%d m" % maxf(0, sim.rock_range(o)), 19)
	var going := sim.course >= 0
	button(Rect2(x, 574, 330, 48), "UNDER WAY TO %s" % sim.rocks[sim.course].name if going else "SET COURSE", func() -> void: sim.set_course(sim.target), going, sim.target >= 0 and ok, 21)
	button(Rect2(x + 340, 574, 192, 48), "ALL STOP", sim.all_stop, false, true, 21)
	text(Vector2(x, 548), "The autopilot parks within laser range, bow on.", 16, DIM)
