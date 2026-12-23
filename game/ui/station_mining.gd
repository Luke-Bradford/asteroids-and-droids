extends Station
## The laser gunsight. The beams go where the pointer is; hold the button to cut.

const VIEW := Rect2(24, 66, 960, 470)
var sight: Texture2D
var camera: Camera3D
var look := Vector2.ZERO
var zoom := 34.0
var heat_view := false
var _plain: Environment
var _hot_env: Environment


func _init() -> void: title = "MINING LASERS"


## Called each frame while the player is at this screen.
func drive(dt: float) -> void:
	var inside := VIEW.has_point(pointer)
	if inside:
		var p := (pointer - VIEW.get_center()) / (VIEW.size / 2)
		# The sight drifts when the pointer nears its edge, so one hand does everything.
		var push := Vector2(signf(p.x) * maxf(absf(p.x) - 0.62, 0.0), signf(p.y) * maxf(absf(p.y) - 0.62, 0.0))
		look -= push * dt * zoom * 0.045
	look = Vector2(clampf(look.x, -1.0, 1.0), clampf(look.y, -0.7, 0.7))
	camera.rotation = Vector3(look.y, look.x, 0); camera.fov = lerpf(camera.fov, zoom, minf(1.0, dt * 8.0))
	camera.cull_mask = 0xFFFFF if heat_view else 0xFFFFF & ~SpaceView.HEAT_LAYER
	if _plain == null: _plain = camera.environment; _hot_env = SpaceView.heat_environment(_plain)
	camera.environment = _hot_env if heat_view else _plain
	if inside: sim.field.fire(direction(pointer), held)
	else: sim.field.fire(sim.field.aim, false)


func direction(at: Vector2) -> Vector3:
	var p := (at - VIEW.get_center()) / (VIEW.size / 2)
	var tall := tan(deg_to_rad(camera.fov) / 2)
	return camera.global_basis * Vector3(p.x * tall * VIEW.size.x / VIEW.size.y, -p.y * tall, -1.0).normalized()


func point_at_target() -> void:
	var f := sim.field
	if f.target < 0: return
	var o := f.to_ship(f.place(f.rocks[f.target])) - camera.position
	look = Vector2(atan2(-o.x, -o.z), atan2(o.y, Vector2(o.x, o.z).length()))
	zoom = clampf(rad_to_deg(atan(f.rocks[f.target].radius * 1.5 / o.length())) * 2.0, 12.0, 50.0)


func leave() -> void: super(); sim.field.fire(sim.field.aim, false)


func paint() -> void:
	var f := sim.field
	if sight != null: draw_texture_rect(sight, VIEW, false)
	for y in range(int(VIEW.position.y), int(VIEW.end.y), 4): draw_line(Vector2(VIEW.position.x, y), Vector2(VIEW.end.x, y), Color(0, 0, 0, 0.16), 1.0)
	draw_rect(VIEW, DIM, false, 2.0)
	var mid := VIEW.get_center()
	for k: float in [-1, 1]:
		draw_line(mid + Vector2(k * 40, 0), mid + Vector2(k * 90, 0), Color(AMBER, 0.5), 2.0); draw_line(mid + Vector2(0, k * 30), mid + Vector2(0, k * 60), Color(AMBER, 0.5), 2.0)
	if VIEW.has_point(pointer):
		# A rangefinder is all the sight has. What a rock is made of shows only as it burns.
		var burning: bool = f.beam.on and f.beam.rock >= 0; var hit := f.trace(Field.MUZZLE, direction(pointer)); var col: Color = SpaceView.GLOW[f.beam.ore] if burning else (AMBER if not hit.is_empty() else DIM)
		draw_arc(pointer, 17, 0, TAU, 24, Color(col, 0.35), 3.0)
		if f.charge > 0.0: draw_arc(pointer, 17, -PI / 2, -PI / 2 + TAU * f.charge, 24, col, 3.0)
		draw_circle(pointer, 2.0, col)
		var note := "out of range" if hit.is_empty() else "%d m" % int(hit.distance)
		if burning: note = "%s  %d m" % ["stone" if f.beam.ore == "gravel" else f.beam.ore, int(hit.get("distance", 0.0))]
		draw_rect(Rect2(pointer + Vector2(22, -11), Vector2(12 + note.length() * 10.2, 24)), Color(0, 0, 0, 0.6)); text(pointer + Vector2(28, 6), note, 17, col)
	if not sim.online("lasers"): _notice("LASERS OFFLINE", "Droids can repair them.")
	elif sim.power["lasers"] == 0: _notice("NO POWER TO LASERS", "Give them some at the ship systems station.")
	elif f.overheated: _notice("OVERHEATED", "Cooling")
	text(Vector2(24, 566), "HEAT", 17, DIM); bar(Rect2(82, 551, 250, 19), f.heat, BAD if f.heat > 0.75 or f.overheated else AMBER)
	text(Vector2(24, 598), "HOLD", 17, DIM); bar(Rect2(82, 583, 250, 19), sim.hold_total() / Sim.HOLD_LIMIT, TEAL); text(Vector2(340, 599), "%d / %d" % [int(sim.hold_total()), int(Sim.HOLD_LIMIT)], 16, DIM)
	var adrift := f.chunks.size(); var pull := sim.strength("tractor") > 0
	text(Vector2(24, 634), ("Tractor bringing in %d" % adrift if pull else "%d adrift. Tractor has no power or is offline" % adrift) if adrift > 0 else "Tractor idle", 15, DIM if pull or adrift == 0 else BAD)
	button(Rect2(446, 548, 88, 42), "LAMPS", func() -> void: f.lamps = not f.lamps, f.lamps, true, 18)
	button(Rect2(540, 548, 88, 42), "HEAT", func() -> void: heat_view = not heat_view, heat_view, true, 18)
	button(Rect2(446, 596, 88, 42), "FIND", point_at_target, false, f.target >= 0, 18)
	button(Rect2(540, 596, 41, 42), "+", func() -> void: zoom = maxf(6.0, zoom * 0.75), false, true, 24)
	button(Rect2(587, 596, 41, 42), "-", func() -> void: zoom = minf(60.0, zoom / 0.75), false, true, 24)
	var near := f.holding >= 0 and sim.strength("engines") > 0
	text(Vector2(652, 562), "GO ROUND IT" if near else "Hold station off a rock to go round it", 15, DIM)
	for b: Array in [["LEFT", Vector2i(1, 0), Rect2(652, 596, 78, 42)], ["OVER", Vector2i(0, 1), Rect2(736, 572, 78, 32)], ["UNDER", Vector2i(0, -1), Rect2(736, 608, 78, 32)], ["RIGHT", Vector2i(-1, 0), Rect2(820, 596, 78, 42)]]:
		button(b[2], b[0], func() -> void: f.circle(Vector2i.ZERO if f.circling == b[1] else b[1]), f.circling == b[1], near, 17)
	button(Rect2(904, 572, 80, 66), "LOCK", func() -> void: f.keep_face = not f.keep_face, f.keep_face, near, 18)


func _notice(head: String, body: String) -> void:
	var r := Rect2(VIEW.get_center() - Vector2(250, 44), Vector2(500, 88))
	draw_rect(r, Color(0, 0, 0, 0.75)); draw_rect(r, BAD, false, 2.0)
	text(r.position + Vector2(20, 40), head, 28, BAD, true); text(r.position + Vector2(20, 70), body, 18, AMBER)
