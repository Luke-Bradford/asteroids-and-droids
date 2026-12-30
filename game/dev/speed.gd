extends SceneTree
## How long the graphics card, and the processor that tells it what to draw, take over one picture, at set places looked at six ways round: the old rooms beside the new, so that a slow one
## shows. With others at the same card, go by the quickest, and take more (FRAMES=150). AAD_SANDBOX=1 AAD_QUALITY=0|1|2 [ONLY=deep|crew|tender|kettle] godot --disable-vsync --path game -s dev/speed.gd
static var FRAMES := maxi(int(OS.get_environment("FRAMES")), 24)

var g: MillGame


func _initialize() -> void:
	root.size = Vector2i(1920, 1080); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; g.dread.wait = 9999.0; s.on.commons = true; for f: String in ["commons", "board", "cold", "kettle", "ground"]: s.flags[f] = true
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); print("quality %d, %s" % [g.settings.quality, RenderingServer.get_video_adapter_name()])
	if OS.get_environment("ONLY") == "crew":
		preload("res://dev/crew_stills.gd").power(g); s.fire.door = 1.0; s.open = 1.0
		await _at("commons, way in", Vector3(-4.6, 0.05, 111.2)); await _at("commons, garden", Vector3(4, 0.05, 128)); await _at("crew's lock", Vector3(17.6, 0.05, 115.4)); await _at("long fire", MillFire.AT + Vector3(3.8, 0.05, -20)); await _at("the watch", MillFire.AT + Vector3(6.6, 0.05, 0.6)); await _at("homes", MillHome.at(3.0, 1.2, 0.1)); quit(); return
	if OS.get_environment("ONLY") == "kettle": await _kettle(); quit(); return
	if OS.get_environment("ONLY") == "ring":
		s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; for b in s.bodies: b.worn.append(MillMap.COAT)
		await _at("deck, by the Gate", Vector3(24.4, 0.05, 24)); var r := s.gate.ring
		for k in 2:
			if k == 1: r.along = MillRing.LONG; r.kelvin = 84.0
			for q: Array in [["porch", Vector3(-4.5, 0.05, -10.4)], ["window", Vector3(0.6, 5.05, 7.0)], ["yard", Vector3(-20, -20, 28)], ["walk, by the bar", Vector3(-37, -56.95, 86.2)], ["walk, middle", Vector3(0, -56.95, 86.2)], ["walk, far end", Vector3(38, -56.95, 86.2)]]: await _at(q[0] + (", blind out" if k else ""), MillGate.AT + q[1])
		quit(); return
	s.wheels.hatch = 1.0; s.wheels.up = true; await _at("wheel room", MillWheels.AT + Vector3(3.2, 0.05, -6.0)); await _at("wheel room, aft", MillWheels.AT + Vector3(3.6, 0.05, 7.0))
	if OS.get_environment("ONLY") == "tender":  # her own lamps burning, and one place beside her from which nearly nothing but her is seen
		s.flags.dray = true; s.tender.hatch = 1.0; var t := MillTender.AT; for f in 60: await process_frame
		print("she is ", "lit" if s.tender.alive(s) else "dark"); for q: Array in [["tender, hold", Vector3(0.6, 0.05, 1.5)], ["tender, hold aft", Vector3(-1.2, 0.05, -2.6)], ["tender, cabin", Vector3(0.0, 0.05, 5.4)], ["tender, plant", Vector3(0.6, 0.05, -6.8)], ["tender, at her hatch", Vector3(-4.6, 0.05, 1.3)]]: await _at(q[0], t + q[1])
		quit(); return
	if OS.get_environment("ONLY") in ["deep", "fire"]:
		s.fire.door = 1.0; s.on.bearings = true; s.on.wheels = true; s.flags.gallery = true; s.wheels.loose = [1.0, 1.0, 1.0]; s.wheels.held = [0.8, 0.8, 0.8]; s.plug(0, 1, "balcony", 0)
		for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
		var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "cradle", 0); s.plug(c, 1, "bearings", 0); s.power.solve(s); for f in 60: await process_frame
		print("the gallery's lamps are ", "on" if s.live("post6") else "off"); for q: Array in [["wheel room, working", Vector3(3.2, 0.05, -6.0) + MillWheels.AT - MillFire.AT], ["the same, aft", Vector3(3.6, 0.05, 7.0) + MillWheels.AT - MillFire.AT], ["gallery, fore", Vector3(3.7, 0.05, -29.0)], ["gallery, middle", Vector3(3.7, 0.05, -6.6)], ["gallery, shaded side", Vector3(-3.7, 0.05, 6.0)], ["the watch", Vector3(6.6, 0.05, 0.6)]]: await _at(q[0], MillFire.AT + q[1])
		quit(); return
	await _at("hall", Vector3(0, 0.05, 40)); await _at("hall, far end", Vector3(8, 0.05, 90)); await _at("deck", Vector3(24, 0.05, 60)); await _at("garden, bare", Vector3(4, 0.05, 128))
	s.garden.sown = true; s.garden.wet = MillGarden.NEEDS; s.garden.plots.fill(1.0); s.plug(0, 1, "balcony", 0); s.power.solve(s); await _at("garden, ripe", Vector3(4, 0.05, 128)); await _at("by the bed", Vector3(3.2, 0.05, 131.6))
	await _kettle(); quit()


func _kettle() -> void:
	var s := g.sim; s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; for b in s.bodies: b.worn.append(MillMap.COAT)
	await _at("deck, by the Kettle", Vector3(24, 0.05, 60)); var k := MillKettle.AT; await _at("her passage", k + Vector3(0, 0.05, -5)); await _at("her mess", k + Vector3(0, 0.05, -17)); await _at("her long way, iced", k + Vector3(10.6, 0.05, -15.4)); await _at("close to the ice", k + Vector3(13.2, 0.05, -16.6))
	s.kettle.floe.full.fill(0); s.kettle.floe.turns += 1; await _at("her long way, clear", k + Vector3(10.6, 0.05, -16.5)); await _at("her cells", k + Vector3(40, 0.05, -16.5)); await _at("her plant", k + Vector3(52.4, 0.05, -16)); await _at("her hold", k + Vector3(56, 0.05, -16.5)); await _at("over her back", k + Vector3(80, 14, -16))


func _at(name: String, at: Vector3) -> void:
	g.body.position = at; g._was_at = at; g.body.velocity = Vector3.ZERO; for f in 40: await process_frame
	var most := 0.0; var all := 0.0; var cpu := 0.0; var best := 0.0; var draws := 0; var tris := 0
	for look in 6:
		g.yaw = look * TAU / 6.0; g.pitch = -0.1; for f in 8: await process_frame
		var gpu: Array[float] = []; var told: Array[float] = []
		for f in FRAMES: await process_frame; gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())); told.append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu())
		told.sort(); cpu = maxf(cpu, told[FRAMES / 2]); gpu.sort(); var mid := gpu[FRAMES / 2]; most = maxf(most, mid); all += mid / 6.0; best += gpu[1] / 6.0; draws = maxi(draws, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); tris = maxi(tris, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	var mb := 1.0 / 1048576.0; print("%-22s %5.1f ms, quickest %5.1f ms, worst way %5.1f ms, processor %5.1f ms, %5d draws, %.1f M triangles, %d MB of pictures, %d MB of shapes" % [name, all, best, most, cpu, draws, tris / 1.0e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) * mb, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) * mb])
