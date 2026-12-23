extends SceneTree
## Pictures of the Works. AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/works_stills.gd
var g: WorksGame
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame
	var t := Time.get_ticks_msec(); g = (load("res://works/works.tscn") as PackedScene).instantiate() as WorksGame; root.add_child(g); print("load ms ", Time.get_ticks_msec() - t); g._resume(); var s: Variant = g.sim
	await shot("01-dock", 0, Vector3(-8.6, 0, 19.6), 2.2); await shot("02-lane-dark", 0, Vector3(-6.2, 0, 24), PI); await shot("03-street-dark", 0, Vector3(-3, 0, 57), PI * 0.93)
	# Taking things apart: [picture, wreck, where to stand from it, piece, fixing, how far through]
	for shot_of: Array in [["30-weld", 0, Vector3(0.75, 0, 1.0), 2, 3, 0.7], ["34-bolts", 6, Vector3(0.1, 0, 1.25), 1, 1, 0.6], ["35-rack", 7, Vector3(-1.2, 0, 0.7), 0, 0, 0.5], ["36-husk", 16, Vector3(-1.2, 0, 0.7), 0, 2, 0.4], ["37-ceiling", 43, Vector3(-2.6, 0, 0.2), 3, 1, 0.4], ["38-slab", 44, Vector3(-1.9, 0, 0.4), 2, 1, 0.5], ["39-grille", 42, Vector3(-0.95, 0, 0.1), 0, 1, 0.4]]:
		if not wanted(shot_of[0]): continue
		var k: int = shot_of[1]; var list := WorksPieces.of(s.scrap[k].model); await shot(shot_of[0], 0, s.scrap[k].at + shot_of[2], 0.0)
		for p: int in list[shot_of[3]].on: s.scrap[k].pieces[p] = false
		for h: int in shot_of[4]: s.scrap[k].holds[shot_of[3]][h] = 1.0
		for f in 50:
			var to: Vector3 = g.view.wrecks[k].where(shot_of[3], shot_of[4]) - g.camera.position; g.yaw = atan2(-to.x, -to.z); g.pitch = atan2(to.y, Vector2(to.x, to.z).length())
			if f == 20: var e := InputEventKey.new(); e.physical_keycode = KEY_E; e.pressed = true; Input.parse_input_event(e)
			if f > 20: s.scrap[k].holds[shot_of[3]][shot_of[4]] = minf(s.scrap[k].holds[shot_of[3]][shot_of[4]], shot_of[5])
			await process_frame
		await snap(shot_of[0], 1); var u := InputEventKey.new(); u.physical_keycode = KEY_E; u.pressed = false; Input.parse_input_event(u); await process_frame
	if wanted("31-cable"):
		await shot("31-cable", 0, Vector3(-10.6, 0, 22.2), PI / 2); g.plugged = "rtg"; g._trace = PackedVector3Array()
		for k in 40: g.body.position = Vector3(-10.6, 0, 22.2).lerp(Vector3(-8.2, 0, 21.0), k / 40.0); await process_frame
		g.yaw = 1.2; g.pitch = -0.45; await snap("31-cable", 20); g.plugged = ""
	if wanted("32-fit"):
		s.things.cart.fuel = 0.0; s.can = 20.0; await shot("32-fit", 0, Vector3(-2.75, 0, 65.4), 1.57); g.pitch = -0.3; await snap("32-fit", 25); s.can = 0.0
	if wanted("33-box"):
		s.parts["fuse"] = 2; await shot("33-box", 0, Vector3(-3.3, 0, 73), PI / 2); g.pitch = 0.0; await snap("33-box", 25)
	for id: String in s.things: s.things[id].fitted = true
	s.things.cart.fuel = 100.0; s.things.cart.on = true; s.things.plant.fuel = 100.0; s.things.plant.on = true
	for c: Array in [["rtg", "hatch"], ["cart", "street_box"], ["annex_door", "annex_box"], ["hall_door", "hall_box"], ["tram_pack", "street_box"]]: s.cables.append({"a": c[0], "b": c[1], "long": 1.0, "path": WorksMap.route(s.spec(c[0]).node, s.spec(c[1]).node, ["", "lane"], {"hatch": 1, "annex_door": 1, "hall_door": 1, "grille": 1})})
	for id: String in ["hatch", "annex_door", "hall_door"]: s.things[id].open = true
	for id: String in ["grille", "debris", "relay", "hall_relay"]: s.things[id].done = true
	s._dirty = true
	for d in s.droids: d.awake = true; d.order = "stay"
	for k in 90: g.view.follow(s, 0.1)
	await shot("04-street-lit", 0, Vector3(-2.6, 0, 52), PI * 0.98); await shot("05-street-high", 3, Vector3(-3, 4.5, 20), PI * 1.02); await shot("06-cart", 0, Vector3(-1.4, 0, 69.6), 0.75)
	s.droids[1].at = Vector3(12.0, 0, 86); s.droids[1].yaw = 2.6; s.droids[2].at = Vector3(14.4, 0, 86.6); s.droids[2].yaw = 3.4; s.droids[3].at = Vector3(13.2, 1.5, 85.6); s.droids[3].yaw = 3.0
	await shot("07-droids", 0, Vector3(13.2, 0, 83.2), PI); await shot("08-plant", 0, Vector3(13.5, 0, 75.6), 0.05); await shot("09-mess", 0, Vector3(21.6, 0, 83.2), -2.35); await shot("10-pumps", 0, Vector3(22.4, 0, 75.6), -0.85)
	await shot("11-hall", 0, Vector3(2.5, 0, 156.2), PI); await shot("12-hall-high", 3, Vector3(-20, 14, 160), PI * 1.16); s.spin = 1.0; s.lever = 5; s.flags["crushing"] = true; await shot("13-jaws", 0, Vector3(4.5, 0, 156.8), PI * 1.03); s.spin = 0.0; s.lever = 0; s.flags.erase("crushing")
	g.become(0)
	for page in 4: g.sim.droids[0].at = Vector3(0, 0, 155.5); g._place(); g.open_panel(page); await snap("2%d-panel" % page, 12)
	print("done"); quit()
func shot(name: String, who: int, at: Vector3, yaw: float) -> void:
	if not wanted(name): return
	if g.sim.player != who: g.sim.become(who)
	g.sim.droids[who].at = at; g.sim.droids[who].yaw = yaw; g._place(); g.body.position = at; g.pitch = -0.42 if name.contains("jaws") or name.contains("hall") else 0.0; g._seen = 0.94 if g.sim.lit(WorksMap.section_at(at)) else 0.0; g._glitch = 0.0; await snap(name, 40)
func wanted(name: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o))
func snap(name: String, frames: int) -> void:
	if not wanted(name): return
	for k in frames: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/w%s.png" % [OS.get_environment("SHOTS"), name])
