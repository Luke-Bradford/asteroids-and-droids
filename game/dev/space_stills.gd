extends SceneTree
## Pictures of the dark outside, to judge the look by.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=dark,lamps] godot -s dev/space_stills.gd

var g: Main


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame
	g = (load("res://main.tscn") as PackedScene).instantiate() as Main; root.add_child(g); await process_frame
	g._resume(); var s := g.sim; s.restart_reactor(); s.flags["seated"] = true
	for id: String in s.condition: s.condition[id] = 100.0
	for id: String in Sim.POWERED: s.power[id] = 2
	g._power = 1.0; g._seen = 1.0; g.sit(); s.built["array"] = 1; var f := s.field; f.wait = true; s.scan()
	for k in 260: f.step(0.05, s.gear())
	f.set_course(0)
	for k in 2400:
		f.step(0.05, s.gear())
		if f.holding == 0: break
	for k in 200: f.step(0.05, s.gear())
	f.wait = false; g.focus(2); var from := f.to_ship(f.place(f.rocks[0])); var r: float = f.rocks[0].radius
	await shot("dark", 60, func() -> void: pass)
	await shot("lamps", 40, func() -> void: f.lamps = true; f.aim = from.normalized())
	await shot("lidar", 120, func() -> void: f.lamps = false; f.target = 0; f.lidar = true)
	await shot("heat", 20, func() -> void: g.stations[2].set("heat_view", true))
	g.stations[2].set("heat_view", false)
	f.lidar = false; f.lamps = true; var hit := {}; var spot := Vector3.ZERO
	for k in 900:
		var to := (from + Vector3(sin(k * 2.4), cos(k * 2.4), 0) * r * 0.75 * sqrt(k / 900.0) - Field.MUZZLE).normalized(); hit = f.trace(Field.MUZZLE, to)
		if hit.get("ore", "") == "iron": spot = to; break
	await shot("firing", 170, func() -> void: _fire = spot; _spot = hit.point - g._sight_cam.position)
	g._sight_cam.position += Vector3(17, 7, 4)
	await shot("side", 50, func() -> void: pass)
	g._sight_cam.position -= Vector3(17, 7, 4)
	await shot("after", 60, func() -> void: _fire = Vector3.ZERO)
	s.power["tractor"] = 0
	for k in 7: f._throw(f.to_world(hit.point + Vector3(k * 7 - 21, 4 + k % 3 * 5, 8)), Vector3.ZERO, ["iron", "nickel", "crystal", "gravel"][k % 4], 1.0, [1.6, 3.0, 5.0, 7.0][k % 4])
	await shot("loose", 20, func() -> void: pass)
	s.power["tractor"] = 2
	await shot("radar", 40, func() -> void: g.focus(1))
	await shot("cloud", 200, func() -> void: g.stations[1].set("page", 1); f.lidar = true)
	await shot("helm", 40, func() -> void: g.focus(3))
	await shot("windows", 60, func() -> void: g.station = -1; f.lamps = true; f.lidar = false)
	quit()


var _fire := Vector3.ZERO
var _spot := Vector3.FORWARD


## Outside shots are seen from the bow, through the droid's eyes; the rest from the chair.
func shot(name: String, frames: int, make: Callable) -> void:
	make.call(); var only := OS.get_environment("ONLY"); var want := only == "" or name in only.split(",")
	if not want and name not in ["firing", "lidar"]: return
	var mine: Station = g.stations[2]
	var close := name in ["firing", "after"]
	for k in frames:
		g.sim.field.heat = 0.4 if _fire != Vector3.ZERO else 0.0
		if g.station == 2:
			var cam: Camera3D = g._sight_cam; mine.set("zoom", 16.0 if close else 34.0)
			var line: Vector3 = (_spot + Vector3(-17, -7, -4)) * 0.6 if name == "side" else _spot if close else g.sim.field.to_ship(g.sim.field.place(g.sim.field.rocks[0])) - cam.position
			mine.set("look", Vector2(atan2(-line.x, -line.z), atan2(line.y, Vector2(line.x, line.z).length())))
			if name != "side": _mouse(_glass((mine.get("VIEW") as Rect2).get_center()), _fire != Vector3.ZERO)
		await process_frame
	if not want: return
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/s-%s.png" % [OS.get_environment("SHOTS"), name]); print("shot ", name, " beam ", g.sim.field.beam.on, " ", g.sim.field.beam.ore)
	if g.station == 2: g._sight_view.get_texture().get_image().save_png("%s/v-%s.png" % [OS.get_environment("SHOTS"), name])


func _mouse(at: Vector2, down: bool) -> void:
	var m := InputEventMouseMotion.new(); m.position = at; m.global_position = at; Input.parse_input_event(m)
	if down == _down: return
	_down = down; var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at; Input.parse_input_event(e)


var _down := false


func _glass(pixel: Vector2) -> Vector2:
	var s := g.ship.screens[2]; var uv := pixel / Vector2(s.viewport.size); var size := Vector2(root.size)
	var want := g.camera.unproject_position(s.global_transform * Vector3((uv.x - 0.5) * s.size.x, (0.5 - uv.y) * s.size.y, 0)) / size - Vector2(0.5, 0.5); var c := want
	for n in 12: c = want / (1.0 + c.length_squared() * 0.07 * (0.5 + g.vision.wear))
	return (c + Vector2(0.5, 0.5)) * size
