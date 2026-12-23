extends Station
## The laser gunsight. The beams go where the pointer is; hold the button to cut.

const VIEW := Rect2(24, 66, 960, 470)
var sight: Texture2D
var camera: Camera3D
var look := Vector2.ZERO
var zoom := 34.0


func _init() -> void: title = "MINING LASERS"


## Called each frame while the player is at this screen.
func drive(dt: float) -> void:
	var inside := VIEW.has_point(pointer)
	if inside:
		var p := (pointer - VIEW.get_center()) / (VIEW.size / 2)
		# The sight drifts when the pointer nears its edge, so one hand does everything.
		var push := Vector2(signf(p.x) * maxf(absf(p.x) - 0.62, 0.0), signf(p.y) * maxf(absf(p.y) - 0.62, 0.0))
		look -= push * dt * zoom * 0.045
	look = Vector2(clampf(look.x, -1.0, 1.0), clampf(look.y, -0.5, 0.6))
	camera.rotation = Vector3(look.y, look.x, 0); camera.fov = lerpf(camera.fov, zoom, minf(1.0, dt * 8.0))
	if inside: sim.fire(direction(pointer), held)
	else: sim.fire(sim.aim, false)


func direction(at: Vector2) -> Vector3:
	var p := (at - VIEW.get_center()) / (VIEW.size / 2)
	var tall := tan(deg_to_rad(camera.fov) / 2)
	return camera.global_basis * Vector3(p.x * tall * VIEW.size.x / VIEW.size.y, -p.y * tall, -1.0).normalized()


func point_at_target() -> void:
	if sim.target < 0: return
	var o := sim.rock_offset(sim.rocks[sim.target]) - camera.position
	look = Vector2(atan2(-o.x, -o.z), atan2(o.y, Vector2(o.x, o.z).length()))
	zoom = clampf(rad_to_deg(atan(sim.rocks[sim.target].radius * 1.5 / o.length())) * 2.0, 12.0, 50.0)


func leave() -> void: super(); sim.fire(sim.aim, false)


func paint() -> void:
	if sight != null: draw_texture_rect(sight, VIEW, false)
	for y in range(int(VIEW.position.y), int(VIEW.end.y), 4): draw_line(Vector2(VIEW.position.x, y), Vector2(VIEW.end.x, y), Color(0, 0, 0, 0.16), 1.0)
	draw_rect(VIEW, DIM, false, 2.0)
	var mid := VIEW.get_center()
	for k: float in [-1, 1]:
		draw_line(mid + Vector2(k * 40, 0), mid + Vector2(k * 90, 0), Color(AMBER, 0.5), 2.0); draw_line(mid + Vector2(0, k * 30), mid + Vector2(0, k * 60), Color(AMBER, 0.5), 2.0)
	if sim.target >= 0 and camera != null: _marks(sim.rocks[sim.target])
	var over := VIEW.has_point(pointer)
	if over:
		var hit := sim.trace(Vector3(0, 0, -14), direction(pointer)); var ore := ""
		if not hit.is_empty():
			var k := sim.seam_at(sim.rocks[hit.rock], hit.local)
			ore = sim.rocks[hit.rock].seams[k].ore if k >= 0 else "gravel"
		var col: Color = Sim.ORE_COLOURS[ore] if ore != "" else DIM
		draw_arc(pointer, 17, 0, TAU, 24, col, 3.0); draw_circle(pointer, 2.5, col)
		var note: Variant = "nothing in range" if ore == "" else ("bare rock" if ore == "gravel" else Sim.ORE_NAMES[ore].to_lower())
		if ore != "": note += "  %d m" % int(hit.distance)
		text(pointer + Vector2(26, 6), note, 17, col)
	if not sim.online("lasers"): _notice("LASERS OFFLINE", "Droids can repair them.")
	elif sim.power["lasers"] == 0: _notice("NO POWER TO LASERS", "Give them some at the ship systems station.")
	elif sim.overheated: _notice("OVERHEATED", "Cooling")
	text(Vector2(24, 568), "HEAT", 18, DIM)
	bar(Rect2(92, 552, 300, 20), sim.heat, BAD if sim.heat > 0.75 or sim.overheated else AMBER)
	text(Vector2(24, 604), "HOLD", 18, DIM)
	bar(Rect2(92, 588, 300, 20), sim.hold_total() / Sim.HOLD_LIMIT, TEAL)
	text(Vector2(400, 604), "%d / %d t" % [int(sim.hold_total()), int(Sim.HOLD_LIMIT)], 17, DIM)
	var adrift := sim.chunks.size()
	text(Vector2(24, 638), "Tractor bringing in %d" % adrift if adrift > 0 and sim.strength("tractor") > 0 else ("%d adrift. Tractor has no power or is offline" % adrift if adrift > 0 else "Tractor idle"), 16, DIM if sim.strength("tractor") > 0 or adrift == 0 else BAD)
	button(Rect2(520, 550, 150, 40), "FIND ROCK", point_at_target, false, sim.target >= 0, 18)
	button(Rect2(520, 598, 70, 40), "+", func() -> void: zoom = maxf(10.0, zoom - 8.0), false, true, 26)
	button(Rect2(600, 598, 70, 40), "-", func() -> void: zoom = minf(60.0, zoom + 8.0), false, true, 26)
	var near := sim.target >= 0 and sim.rock_range(sim.rocks[sim.target]) < 160.0 and sim.strength("engines") > 0
	text(Vector2(690, 570), "CIRCLE THE ROCK", 17, DIM)
	button(Rect2(690, 584, 92, 54), "LEFT", func() -> void: sim.circle(0 if sim.circling == 1 else 1), sim.circling == 1, near, 20)
	button(Rect2(790, 584, 92, 54), "STOP", func() -> void: sim.circle(0), false, sim.circling != 0, 20)
	button(Rect2(890, 584, 94, 54), "RIGHT", func() -> void: sim.circle(0 if sim.circling == -1 else -1), sim.circling == -1, near, 20)


func _marks(r: Dictionary) -> void:
	if r.known < 2 or r.kind == "wreck" or sim.rock_range(r) > 600.0: return
	var turn := sim.rock_basis(r); var centre := sim.rock_offset(r); var shape := RockShape.variant(r.shape)
	for s: Dictionary in r.seams:
		if s.left <= 0.0: continue
		var p: Vector3 = centre + turn * shape.surface(s.dir) * r.radius
		if (turn * (s.dir as Vector3)).dot((camera.global_position - p).normalized()) < 0.12: continue
		var v := camera.global_transform.affine_inverse() * p
		if v.z > -1.0: continue
		var tall := tan(deg_to_rad(camera.fov) / 2)
		var at := VIEW.get_center() + Vector2(v.x / -v.z / (tall * VIEW.size.x / VIEW.size.y), v.y / v.z / tall) * VIEW.size / 2
		if not VIEW.grow(-20).has_point(at): continue
		var col: Color = Sim.ORE_COLOURS[s.ore]
		for k in 4: draw_arc(at, 24, k * PI / 2 + 0.3, k * PI / 2 + 1.2, 8, Color(col, 0.8), 2.0)
		draw_rect(Rect2(at + Vector2(-32, -46), Vector2(84, 21)), Color(0, 0, 0, 0.7))
		text(at + Vector2(-26, -30), "%s %d" % [Sim.ORE_NAMES[s.ore], int(s.left)], 14, col)


func _notice(head: String, body: String) -> void:
	var r := Rect2(VIEW.get_center() - Vector2(250, 44), Vector2(500, 88))
	draw_rect(r, Color(0, 0, 0, 0.75)); draw_rect(r, BAD, false, 2.0)
	text(r.position + Vector2(20, 40), head, 28, BAD, true); text(r.position + Vector2(20, 70), body, 18, AMBER)
