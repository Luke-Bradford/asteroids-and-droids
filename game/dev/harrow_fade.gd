extends "res://dev/mill_stills.gd"
## The wall by the *Harrow*'s deck as it changes from the near plates to the ship as she is from afar. Two things to look at: one place, with the
## one, half of each, and the other (still-*.png), and a slow drift out along the tender's line through the whole of the change (fade-*.png), which
## tools/shimmer.py reads. How bright her wall is at every step is printed: it may not jump.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [STEPS=48] godot --path game -s dev/harrow_fade.gd
const WATCH := Vector3(20, 6, 85)
## What of the picture is wall, whichever way it is looked at: these places on it, in the hall's space.
const ON_WALL: Array[Vector3] = [Vector3(22, 4, 104), Vector3(22, 12, 96), Vector3(22, 4, 88), Vector3(22, 14, 76), Vector3(22, 6, 66), Vector3(22, 14, 56), Vector3(25, 0.2, 100), Vector3(25, 0.2, 80)]
var eye := Camera3D.new()
var held := -1.0


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); for f: String in ["gap", "crewlock", "dray"]: g.sim.flags[f] = true
	await wait(60); g.hud.visible = false; g.body.position = MillTender.line(30.0); await wait(40); for m: Node3D in g.arms.get_children(): m.visible = false
	eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(eye); eye.environment = g.camera.environment; eye.attributes = g.camera.attributes; eye.near = 0.03; eye.far = g.camera.far; eye.fov = 72.0; eye.make_current()
	RenderingServer.frame_pre_draw.connect(_as_seen)
	var off := func(t: float) -> float: var p := MillTender.line(t); return p.distance_to(p.clamp(MillRock.SIDE.position, MillRock.SIDE.end))
	var from := 0.0; while off.call(from) < MillRock.CLOSE - 12.0 and from < 150.0: from += 0.1
	var till := from; while off.call(till) < MillRock.CLOSE + 2.0 and till < 150.0: till += 0.1
	# One place, and the three ways it may be drawn.
	for v: Array in [["a", 1.0], ["b", 0.5], ["c", 0.0]]: held = v[1]; await _at((from + till) * 0.5, 30); _save("still-" + v[0]); print("still ", v[1], " wall ", _bright())
	held = -1.0; var steps := maxi(2, int(OS.get_environment("STEPS")) if OS.get_environment("STEPS") != "" else 48); await _at(from, 30)
	for k in steps: await _at(lerpf(from, till, k / float(steps - 1)), 1); _save("fade-%02d" % k); print("step %02d  %.1f m  near %.2f  wall %s" % [k, off.call(lerpf(from, till, k / float(steps - 1))), g.rock._here, _bright()])
	quit()


## Side to side a little too, for nobody hangs quite still.
func _at(t: float, frames: int) -> void:
	for k in frames: eye.look_at_from_position(MillTender.line(t) + Vector3(0.6, 1.4, 0.0), WATCH); await process_frame
	await RenderingServer.frame_post_draw


func _as_seen() -> void:
	g.rock._show_ship(eye.global_position); if held < 0.0: return
	g.rock._near.visible = held > 0.0; for s: ShaderMaterial in g.rock._own.values(): s.set_shader_parameter("here", held)
	g.rock.ship.make_room(held); g.rock._here = -1.0


func _save(n: String) -> void: root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), n])


func _bright() -> Array:
	var pic := root.get_texture().get_image(); var said: Array = []
	for p in ON_WALL:
		if eye.is_position_behind(p): said.append(-1); continue
		var c := Vector2i(eye.unproject_position(p)); var sum := 0.0; var n := 0
		for x in range(-14, 15, 2): for y in range(-14, 15, 2): var q := c + Vector2i(x, y); if Rect2i(Vector2i.ZERO, pic.get_size()).has_point(q): sum += pic.get_pixelv(q).get_luminance(); n += 1
		said.append(roundi(255.0 * sum / n) if n > 0 else -1)
	return said
