extends "res://tests/deep_play.gd"
## What the player sees by, looked at as pictures: the lens and the sensor over the world and under every word, the iris, how much of it was
## asked for, and another droid's eye on the watch's glass.
## AAD_SANDBOX=1 PART=lens|iris|pane godot --path game -s tests/eye_play.gd

const FULL := 1.0


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART")
	match part:
		"lens": await _lens()
		"iris": await _iris()
		"pane": await _pane()
		_: check(false, "PART is one of lens, iris and pane")
	check(_errors.count == 0, "no script or shader errors"); print("EYE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func picture() -> Image: await frames(3); await RenderingServer.frame_post_draw; return root.get_texture().get_image()
## How far apart two pictures are on average, in steps of 255, and how bright one is.
func apart(a: Image, b: Image) -> float:
	var x := a.get_data(); var y := b.get_data(); var sum := 0; var n := 0
	for k in range(0, x.size(), 7): sum += absi(x[k] - y[k]); n += 1
	return float(sum) / n
func bright(a: Image) -> float:
	var sum := 0.0; var n := 0
	for y in range(0, a.get_height(), 5): for x in range(0, a.get_width(), 5): sum += a.get_pixel(x, y).get_luminance(); n += 1
	return sum / n
## Where the one colour the words are written in is, whole.
func written(a: Image) -> Dictionary:
	var at := {}; var is_ := MillHud.PALE.to_rgba32() | 255
	for y in a.get_height(): for x in a.get_width(): if a.get_pixel(x, y).to_rgba32() | 255 == is_: at[Vector2i(x, y)] = true
	return at


func _lens() -> void:
	check(Settings.first(RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU) == 0 and Settings.first(RenderingDevice.DEVICE_TYPE_CPU) == 0 and Settings.first(RenderingDevice.DEVICE_TYPE_DISCRETE_GPU) == 2 and Settings.first(RenderingDevice.DEVICE_TYPE_OTHER) == 2, "a machine with no graphics card of its own begins on Low")
	var f := ConfigFile.new(); var s := Settings.new(); s.controls.store(f); f.set_value("video", "eye", 7.0); s.read(f); check(s.eye == 1.0, "too much is all there is"); f.set_value("video", "eye", -3); s.read(f); check(s.eye == 0.0, "and too little none"); f.set_value("video", "eye", 0.25); s.read(f); check(s.eye == 0.25, "what lies between is kept")
	await put(Vector3(-5.4, 8.05, 2.6)); await face(Vector3(-7.6, 8.4, 3.4)); g.hud.title = "THE WORDS\nare not what it sees"; g._title_left = 999.0; await idle(1.0)
	check(g.eye.visible and g.eye.much == FULL, "it is there from the start"); check(g.eye.layer < g.hud.layer and (g.hud._ice.get_parent() as CanvasLayer).layer < g.eye.layer, "over the ice on the glass and under the words")
	# Everything stands still, so that nothing but the eye makes the difference.
	g.process_mode = Node.PROCESS_MODE_DISABLED; var on := await picture(); _still("on"); g.eye.tune(0.0, 0); await frames(4); var off := await picture(); _still("off"); g.remove_child(g.eye); await frames(4); var none := await picture()
	check(apart(off, none) < 0.35, "at nothing it is as if it were not there: %.2f" % apart(off, none)); check(apart(on, off) > 1.5, "at full it is seen: %.2f" % apart(on, off)); g.add_child(g.eye)
	var a := written(on); var b := written(off); check(a.size() > 800 and a.keys().all(func(p: Vector2i) -> bool: return b.has(p)) and a.size() == b.size(), "every dot of the words is where it was, and as bright: %d and %d" % [a.size(), b.size()])
	var e := g.world.environment; var plain := Hall.environment(true); check(g.world.camera_attributes == null and e.glow_map == null, "nor is the iris there, nor the dust"); check(is_equal_approx(e.glow_intensity, plain.glow_intensity) and is_equal_approx(e.glow_hdr_threshold, plain.glow_hdr_threshold) and range(7).all(func(k: int) -> bool: return is_equal_approx(e.get_glow_level(k), plain.get_glow_level(k))), "and lamps glow as they did"); check(g.eye.gives(1.0, 1.0) == 1.0, "and no light is given back that was not taken")
	g.eye.tune(0.5, 0); await frames(4); var half := await picture(); check(apart(half, off) < apart(on, off) and apart(half, off) > 0.5, "half is less: %.2f" % apart(half, off))
	# The ice lies on the same glass: it is seen through the lens.
	g.eye.tune(FULL, 0); g.hud._ice.visible = true; (g.hud._ice.material as ShaderMaterial).set_shader_parameter("cold", 0.8); await frames(4); var iced := await picture(); _still("iced"); check(apart(iced, on) > 2.0, "the ice is still there: %.2f" % apart(iced, on)); var c := written(iced); var kept := a.keys().filter(func(p: Vector2i) -> bool: return c.has(p)).size(); check(kept > a.size() * 0.99, "and leaves the words alone: %d of %d" % [kept, a.size()]); g.process_mode = Node.PROCESS_MODE_INHERIT


## The iris on and off over the same thing, in light and not in picture, is how far it has closed.
func _iris() -> void:
	root.use_hdr_2d = true; g.hud.visible = false; g.eye._glass.visible = false; var e := g.world.environment; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.glow_enabled = false; e.adjustment_enabled = false; RenderingServer.frame_pre_draw.connect(func() -> void: e.tonemap_exposure = 0.05)  # so that nothing in it is too bright to be told
	g.lamp.visible = false; await put(Vector3(5.2, -8.95, 146.0)); await face(Vector3(-1.1, -8.0, 139.0)); await idle(3.0); var iris := g.world.camera_attributes
	g.world.camera_attributes = null; await idle(0.2); var dark := bright(await picture()); g.world.camera_attributes = iris; await idle(3.0); var open := bright(await picture()) / dark; check(absf(open - 1.0) < 0.06, "the dark is left as dark as it is: %.2f" % open)
	# A card that shines by itself and lights nothing else: what a lamp throws about a room takes its own time to settle.
	var card := MeshInstance3D.new(); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.disable_fog = true; m.albedo_color = Color(0.5, 0.5, 0.5); card.mesh = QuadMesh.new(); card.mesh.size = Vector2(6, 6); card.material_override = m; g.camera.add_child(card); card.position.z = -0.6
	g.world.camera_attributes = null; await idle(0.3); var lit := bright(await picture()); check(lit > dark * 4.0, "a light is held up to it: %.4f, from %.4f" % [lit / 0.05, dark / 0.05])
	g.world.camera_attributes = iris; var first := 0.0
	for k in 3: card.visible = false; await idle(3.0); card.visible = true; await process_frame; await RenderingServer.frame_post_draw; first = maxf(first, bright(root.get_texture().get_image()) / lit)  # one long frame is all it takes to miss it
	await idle(3.0); var last := bright(await picture()) / lit; var least := MillEye.OPEN / MillEye.SHUT
	check(first > last + 0.05, "at first there is too much of it: %.2f, and then %.2f" % [first, last]); check(absf(last - least) < 0.05, "and it closes as far as it may, %.2f" % least)
	m.albedo_color = Color(0.95, 0.95, 0.95); g.world.camera_attributes = null; await idle(0.3); lit = bright(await picture()); g.world.camera_attributes = iris; await idle(3.0); last = bright(await picture()) / lit; check(absf(last - least) < 0.05, "however bright it is: %.2f" % last)
	card.free(); await idle(4.0); last = bright(await picture()) / dark; check(absf(last - 1.0) < 0.06, "and opens again: %.2f" % last)


func _pane() -> void:
	var s := g.sim; await _late(); _plant(); for f: String in ["under", "gallery"]: s.flags[f] = true
	s.wheels.hatch = 1.0; s.fire.door = 1.0; s.on.bearings = true; s.wheels.loose = [1.0, 1.0, 1.0]; s.wheels.held = [0.8, 0.8, 0.8]; s.on.wheels = true; g.hauler.awake = false; var before := MillFire.AT + Vector3(6.9, 0.05, -1.42)
	await put(before); await face(MillPanes.at()); await idle(0.6); check(s.live("strike"), "the desk is alive"); check(not g.panes._glass.visible and g.panes.taken == 0, "with nobody else awake the glass is dead")
	g.hauler.awake = true; await idle(1.5); check(g.panes._glass.visible and g.panes._shown == "H-4", "H-4 is on it: %s" % g.panes._shown); check(not key_look().has("Next"), "and there is no other to go on to")
	var seen := g.panes._picture.get_texture().get_image(); var least := 9.0; var most := 0.0; for y in range(0, seen.get_height(), 7): for x in range(0, seen.get_width(), 7): var v := seen.get_pixel(x, y).get_luminance(); least = minf(least, v); most = maxf(most, v)
	check(most > least + 0.08, "and it sees something: %.2f to %.2f" % [least, most]); _still("h4"); var n := g.panes.taken; await idle(2.0); var rate := (g.panes.taken - n) / 2.0; check(rate > 1.0 and rate < 7.0, "a few pictures a second: %.1f" % rate)
	# Turned away, nothing of it is drawn, whatever H-4 does.
	await face(before + Vector3(-4, 1.3, 0)); await idle(0.4); n = g.panes.taken; var was := g.panes._picture.get_texture().get_image().get_data(); await idle(1.5); check(g.panes.taken == n and g.panes._picture.get_texture().get_image().get_data() == was, "with one's back to it nothing is drawn"); check(not g.view.watched, "nor kept ready")
	s.kettle.fellow.free = true; s.kettle.fellow.home = true; s.kettle.fellow.x = 0.0; s.kettle.fellow.at = -1; await face(MillPanes.at()); await idle(0.4); check(g.look.get("what", "") == "pane" and key_look() == ["Next"], "now there are two: %s" % [key_look()]); await tap(KEY_E); await idle(0.8); check(g.panes._shown == MillFellowBody.NAME, "K-2 is next"); check(g.view.crew.visible, "and has a garden to look at"); _still("k2"); await tap(KEY_E); await idle(0.4); check(g.panes._shown == "H-4", "and round again")
	s.on.wheels = false; await idle(0.6); check(not s.live("strike") and not g.panes._glass.visible, "without power it is dead glass")
