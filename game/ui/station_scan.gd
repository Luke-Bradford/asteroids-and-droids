extends Station
## What the ship can tell of the dark round it. Three instruments, each knowing one thing.

const MAP := Rect2(24, 70, 570, 562)
const PAGES: Array[String] = ["RADAR", "LIDAR"]
var page := 0
var reach := 900.0
var hail: Callable
## How the picture is turned: tipped so that height can be seen, and dragged by hand.
var turn := Vector2(0.0, 0.95)
var _from := Vector2(-1, -1)


func _init() -> void: title = "SCANNER"


func _process(delta: float) -> void:
	super(delta)
	if held and _from.x >= 0.0 and MAP.has_point(pointer): turn += (pointer - _from) * 0.008; turn.y = clampf(turn.y, 0.05, 1.5)
	_from = pointer if held and MAP.has_point(pointer) else Vector2(-1, -1)


## From the ship's space, or a rock's as she sees it, to the glass.
func _lay(p: Vector3) -> Vector2:
	var q := Basis(Vector3.RIGHT, turn.y) * (Basis(Vector3.UP, turn.x) * p); return Vector2(q.x, -q.y)


func paint() -> void:
	var f := sim.field
	draw_rect(MAP, Color(0.006, 0.012, 0.012)); draw_rect(MAP, DIM, false, 2.0)
	if page == 0: _radar(f)
	else: _lidar(f)
	for k in PAGES.size(): button(Rect2(MAP.position + Vector2(8 + k * 96, 8), Vector2(90, 32)), PAGES[k], func() -> void: page = k; turn = Vector2(0.0, 0.95) if k == 0 else Vector2.ZERO, page == k, true, 17)
	text(MAP.position + Vector2(10, MAP.size.y - 12), "Drag to turn the picture", 13, DIM)
	_reading(f)


func _radar(f: Field) -> void:
	var mid := MAP.get_center() + Vector2(0, 20); var scale := MAP.size.x * 0.46 / reach
	for k in range(1, 5):
		var ring := PackedVector2Array()
		for n in 49: ring.append(mid + _lay(Vector3(cos(n * TAU / 48), 0, sin(n * TAU / 48)) * reach * k / 4.0) * scale)
		draw_polyline(ring, Color(TEAL, 0.17), 1.5)
	for k in 12: draw_line(mid, mid + _lay(Vector3(cos(k * TAU / 12), 0, sin(k * TAU / 12)) * reach) * scale, Color(TEAL, 0.06), 1.5)
	if f.sweeping > 0.0:
		var far := minf((Field.DEEP_RANGE if f.sweep_deep else Field.SWEEP_RANGE) * f.sweeping, reach)
		for k in 6:
			var ring := PackedVector2Array()
			for n in 49: ring.append(mid + _lay(Vector3(cos(n * TAU / 48), 0, sin(n * TAU / 48)) * maxf(1.0, far - k * reach * 0.012)) * scale)
			draw_polyline(ring, Color(TEAL, 0.55 - k * 0.09), 2.5)
	var labels: Array[Vector2] = []
	for r in f.rocks:
		if not r.known: continue
		var o := f.to_ship(f.seen_at(r)); var out := o.length() > reach
		if out:
			if r.id != f.target and r.kind != "wreck": continue
			o = o.normalized() * reach
		var at := mid + _lay(o) * scale; var foot := mid + _lay(Vector3(o.x, 0, o.z)) * scale; var near := f.closing(r)
		var col: Color = BAD if r.kind == "wreck" else (AMBER if r.id == f.target else TEAL)
		draw_line(foot, at, Color(col, 0.35), 1.5); draw_line(foot - Vector2(5, 0), foot + Vector2(5, 0), Color(col, 0.35), 1.5)
		# A contact is a smudge the size of its doubt, as bright as its echo is loud.
		var doubt := maxf(3.0, 60.0 * (1.0 - r.fix) * scale); draw_circle(at, doubt + 3.0, Color(col, 0.10 + 0.12 * r.fix)); draw_circle(at, 2.5 + 4.0 * f.echo(r), Color(col, 0.45 + 0.5 * f.echo(r)))
		if r.id == f.target: draw_rect(Rect2(at - Vector2(13, 13), Vector2(26, 26)), AMBER, false, 2.0)
		# Names that would land on another are moved down until they can be read.
		var by := at
		for n in 6:
			if labels.any(func(l: Vector2) -> bool: return absf(l.x - by.x) < 62.0 and absf(l.y - by.y) < 26.0): by.y += 13.0
		labels.append(by)
		if r.fix > 0.5 or r.id == f.target or r.kind == "wreck": text(by + Vector2(12, 5), r.name, 13, col); text(by + Vector2(12, 19), "%+d" % int(o.y) + ("" if absf(near) < 0.5 else (" in" if near > 0 else " out")), 11, Color(col, 0.7))
		area(Rect2(at - Vector2(16, 16), Vector2(32, 32)), func() -> void: f.target = r.id)
	draw_colored_polygon(PackedVector2Array([mid + _lay(Vector3(0, 0, -1)) * 14, mid + _lay(Vector3(0.6, 0, 0.8)) * 11, mid + _lay(Vector3(-0.6, 0, 0.8)) * 11]), AMBER)
	for k in 3:
		var far: float = [450.0, 900.0, 2800.0][k]
		button(Rect2(MAP.end.x - 196 + k * 62, MAP.position.y + 8, 56, 32), ["NEAR", "MID", "FAR"][k], func() -> void: reach = far, reach == far, true, 15)


func _lidar(f: Field) -> void:
	var mid := MAP.get_center() + Vector2(0, 14)
	if f.target < 0: text(mid - Vector2(150, 0), "Choose a contact on the radar.", 18, DIM); return
	var r := f.rocks[f.target]; var cloud: PackedVector3Array = r.cloud
	if cloud.is_empty(): text(mid - Vector2(170, 0), "Nothing measured yet." if f.can_range() else "Out of range. Lidar reaches %d m." % int(Field.LIDAR_RANGE), 18, DIM); return
	var scale: float = MAP.size.x * 0.40 / (r.radius * 1.15); var see := Basis(Vector3.RIGHT, turn.y) * Basis(Vector3.UP, turn.x) * f.pose(r).basis; var shine: PackedFloat32Array = r.shine; var skip := maxi(1, cloud.size() / 3500)
	var lines: Array[PackedVector2Array] = [PackedVector2Array(), PackedVector2Array(), PackedVector2Array(), PackedVector2Array()]
	for k in range(0, cloud.size(), skip):
		var p := see * cloud[k]; var at := mid + Vector2(p.x, -p.y) * scale; var which := (2 if shine[k] > 0.5 else 0) + (1 if p.z > 0.0 else 0); lines[which].append(at); lines[which].append(at + Vector2(2.2, 0))
	for k: int in [0, 2, 1, 3]:
		if not lines[k].is_empty(): draw_multiline(lines[k], [Color(TEAL, 0.16), Color(TEAL, 0.62), Color(AMBER, 0.25), AMBER][k], 2.2)
	text(MAP.position + Vector2(10, MAP.size.y - 32), "Gold answers like metal. %d points" % cloud.size(), 13, DIM)


func _reading(f: Field) -> void:
	var x := 614.0; var ready: Variant = sim.online("scanner") and sim.power["scanner"] > 0
	button(Rect2(x, 70, 370, 46), "SWEEPING" if f.sweeping > 0.0 else "SWEEP", func() -> void: sim.scan(), f.sweeping > 0.0, ready and f.sweeping == 0.0, 24)
	button(Rect2(x, 124, 370, 36), "DEEP SWEEP" if sim.built.has("array") else "DEEP SWEEP: NEEDS ARRAY", func() -> void: sim.scan(true); reach = 2800.0; page = 0, false, ready and f.sweeping == 0.0 and sim.built.has("array"), 18)
	if not sim.online("scanner"): text(Vector2(x, 186), "Scanner offline. Droids can repair it.", 16, BAD)
	elif sim.power["scanner"] == 0: text(Vector2(x, 186), "No power to the scanner.", 16, BAD)
	if f.target < 0: text(Vector2(x, 226), "Press a contact to read it.", 18, DIM); return
	var r := f.rocks[f.target]; var wreck: bool = r.kind == "wreck"
	text(Vector2(x, 218), r.name, 28, AMBER, true)
	var rows: Array[Array] = [["RANGE", "%d m" % maxf(0, f.distance(r)) + ("" if r.fix > 0.95 else "  give or take %d" % int(60.0 * (1.0 - r.fix)))], ["CLOSING", "steady" if absf(f.closing(r)) < 0.1 else "%+.1f m/s" % f.closing(r)], ["HEIGHT", "%+d m" % int(f.to_ship(f.place(r)).y)]]
	if not wreck:
		rows.append(["ECHO", ["faint", "middling", "loud", "very loud"][mini(3, int(f.echo(r) * 4.0))]])
		rows.append(["SHAPE", "unknown" if r.shape < 0.05 else ("%d m across, %d%% mapped" % [int(r.radius * 2), int(r.shape * 100)] if r.shape > 0.35 else "%d%% mapped" % int(r.shape * 100))])
		rows.append(["WEIGHT", Field.mass_text(r.tonnes) if r.weighed >= 1.0 else ("weighing, %d%%" % int(r.weighed * 100) if r.weighed > 0.0 else "unknown")])
		rows.append(["BURNS AS", ", ".join(r.tasted.keys()) if not r.tasted.is_empty() else "not cut yet"])
	for k in rows.size(): text(Vector2(x, 252 + k * 28), rows[k][0], 15, DIM); text(Vector2(x + 100, 252 + k * 28), rows[k][1], 17, AMBER)
	var y := 262.0 + rows.size() * 28
	if wreck:
		text(Vector2(x, y + 14), "Vessel. Fleet registry.", 19); text(Vector2(x, y + 40), "No reply to automatic call.", 19)
		button(Rect2(x, y + 60, 370, 56), "HAIL", func() -> void: hail.call(), false, f.flags.has("wreck") and not sim.flags.has("ending"), 28)
		if not f.flags.has("wreck"): text(Vector2(x, y + 140), "Too far for voice. Move closer.", 16, DIM)
	else:
		text(Vector2(x, y + 8), f.verdict(r), 14, TEAL if r.weighed >= 1.0 and r.shape >= 0.35 else DIM)
		button(Rect2(x, 520, 370, 46), "LIDAR ON" if f.lidar else "LIDAR", func() -> void: f.lidar = not f.lidar; page = 1; turn = Vector2.ZERO, f.lidar, ready and (f.can_range() or f.lidar), 22)
		if not f.can_range() and not f.lidar: text(Vector2(x, 510), "Lidar needs to be within %d m." % int(Field.LIDAR_RANGE), 14, DIM)
	button(Rect2(x, 578, 370, 54), "SET COURSE", func() -> void: sim.set_course(r.id), f.course == r.id, r.known and sim.online("engines"), 24)
