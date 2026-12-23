extends Station
## Where the ship is going, in all three directions.

func _init() -> void: title = "HELM"


func paint() -> void:
	var f := sim.field; var mid := Vector2(216, 218); var r := 128.0; var ok := sim.strength("engines") > 0.0
	draw_arc(mid, r, 0, TAU, 72, DIM, 2.0)
	for k in 36:
		var a := k * TAU / 36 - f.heading - PI / 2
		draw_line(mid + Vector2.from_angle(a) * r, mid + Vector2.from_angle(a) * (r - (16 if k % 3 == 0 else 8)), DIM, 2.0)
		if k % 9 == 0: draw_string(BOLD, mid + Vector2.from_angle(a) * (r - 32) + Vector2(-7, 8), ["0", "90", "180", "270"][k / 9], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, AMBER)
	# Her own level: a line for the plane of the belt, tipping and sliding as she does.
	var tilt := Vector2.from_angle(f.roll); var level := mid + Vector2(-tilt.y, tilt.x) * clampf(f.pitch * 90.0, -80, 80)
	draw_line(level - tilt * 70, level - tilt * 26, TEAL, 2.0); draw_line(level + tilt * 26, level + tilt * 70, TEAL, 2.0)
	draw_line(mid - Vector2(22, 0), mid - Vector2(8, 0), AMBER, 3.0); draw_line(mid + Vector2(8, 0), mid + Vector2(22, 0), AMBER, 3.0); draw_circle(mid, 3, AMBER)
	if f.target >= 0:
		var o := f.to_ship(f.place(f.rocks[f.target])); var a := atan2(o.x, -o.z) - PI / 2; var tip := mid + Vector2.from_angle(a) * (r + 18)
		draw_circle(tip, 8, TEAL); draw_line(mid + Vector2.from_angle(a) * (r - 18), tip, TEAL, 3.0)
		var up := asin(clampf(o.normalized().y, -1, 1)); text(tip + Vector2(-14, -14 if tip.y < mid.y else 28), "%+d" % int(rad_to_deg(up)), 15, TEAL)
	text(Vector2(40, 384), "HEADING %03d   NOSE %+d   %4.1f m/s" % [int(fposmod(rad_to_deg(f.heading), 360.0)), int(rad_to_deg(f.pitch)), f.speed()], 18)
	if not ok: text(Vector2(40, 80), "Engines offline or without power.", 17, BAD)
	var free := f.course < 0 and f.holding < 0
	for row: Array in [[398, [["PORT", "wheel", -1.0], ["AHEAD", "", 0.0], ["STARBD", "wheel", 1.0]]], [450, [["NOSE UP", "nose", 1.0], ["LEVEL", "", 0.0], ["NOSE DN", "nose", -1.0]]], [502, [["RISE", "lift", 1.0], ["", "", 0.0], ["SINK", "lift", -1.0]]]]:
		for k in 3:
			var b: Array = row[1][k]
			if b[0] == "": continue
			var on: bool = free and b[1] != "" and is_equal_approx(f.get(b[1]), b[2])
			button(Rect2(40 + k * 124, row[0], 116, 44), b[0], func() -> void:
				var want := {"wheel": f.wheel, "nose": f.nose, "lift": f.lift}
				if b[1] == "": want = {"wheel": 0.0, "nose": 0.0, "lift": 0.0}
				else: want[b[1]] = 0.0 if on else b[2]
				f.steer(f.throttle, want.wheel, want.nose, want.lift), on, ok, 18)
	text(Vector2(40, 572), "THROTTLE", 15, DIM)
	for k in 5:
		var v: float = [-0.3, 0.0, 0.35, 0.7, 1.0][k]
		button(Rect2(40 + k * 74, 582, 68, 44), ["BACK", "STOP", "1/3", "2/3", "FULL"][k], func() -> void:
			if v == 0.0: f.all_stop()
			else: f.steer(v, f.wheel, f.nose, f.lift), is_equal_approx(f.throttle, v) and free, ok, 17)
	var x := 452.0
	text(Vector2(x, 88), "CONTACTS, NEAREST FIRST", 17, DIM); text_right(984, 88, "HEIGHT   RANGE", 15, DIM)
	var near := f.rocks.filter(func(o: Dictionary) -> bool: return o.known)
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.kind == "wreck" or (b.kind != "wreck" and f.distance(a) < f.distance(b)))
	if near.is_empty(): text(Vector2(x, 130), "None. Run a sweep at the scanner.", 19, AMBER)
	for k in mini(near.size(), 9):
		var o: Dictionary = near[k]; var row := Rect2(x, 100 + k * 46, 532, 40); var wreck: bool = o.kind == "wreck"
		if o.id == f.target: draw_rect(row, FAINT)
		elif row.has_point(pointer): draw_rect(row, Color(FAINT, 0.5))
		draw_rect(row, DIM if o.id == f.target else FAINT, false, 2.0)
		area(row, func() -> void: f.target = o.id)
		var what: String = "vessel" if wreck else (", ".join(o.tasted.keys()) if not o.tasted.is_empty() else ["faint echo", "echo", "loud echo", "very loud echo"][mini(3, int(f.echo(o) * 4.0))])
		text(row.position + Vector2(12, 27), o.name, 20, BAD if wreck else AMBER); text(row.position + Vector2(150, 27), what, 17, DIM)
		text(row.position + Vector2(352, 27), "%+d" % int(f.to_ship(f.place(o)).y), 17, TEAL); text_right(row.end.x - 12, row.position.y + 27, "%d m" % maxf(0, f.distance(o)), 19)
	var going := f.course >= 0
	button(Rect2(x, 574, 330, 48), "UNDER WAY TO %s" % f.rocks[f.course].name if going else "SET COURSE", func() -> void: sim.set_course(f.target), going, f.target >= 0 and ok, 21)
	button(Rect2(x + 340, 574, 192, 48), "ALL STOP", f.all_stop, false, true, 21)
	text(Vector2(x, 548), "Holding off %s." % f.rocks[f.holding].name if f.holding >= 0 else "The autopilot parks within laser range, bow on.", 16, DIM)
