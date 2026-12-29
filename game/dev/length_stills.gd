extends SceneTree
## The whole main hall from the same twelve places with its lights off, half on and on, and what the view down its length costs to draw.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=off-a,on-] [COST=1] godot --disable-vsync -s dev/length_stills.gd      COST: no pictures, the card's time alone
const SPOTS := {
	"a-length": [Vector3(-9.0, 8, 4.4), Vector3(4, 5, 40)], "b-port-near": [Vector3(-8, 0, 10), Vector3(-20, 3.5, 9)], "c-star-near": [Vector3(10, 0, 9), Vector3(20, 3.5, 10)],
	"d-star-mid": [Vector3(12.5, 0, 60), Vector3(20, 4, 57)], "e-port-mid": [Vector3(-10, 0, 52), Vector3(-20, 4, 54)], "f-port-far": [Vector3(-10, 0, 86), Vector3(-20, 4, 88)],
	"g-star-far": [Vector3(10, 0, 84), Vector3(20, 4, 86)], "h-upper-port": [Vector3(-6, 11.4, 43.8), Vector3(-20, 13, 50)], "i-upper-star": [Vector3(6, 11.4, 43.8), Vector3(20, 13, 38)],
	"j-roof": [Vector3(-8.5, 0, 58), Vector3(-13, 26, 78)], "k-walk": [Vector3(-18.2, 8, 14), Vector3(-18.6, 9.4, 40)], "l-end": [Vector3(0, 0, 22), Vector3(-6, 9, 0.5)]}
var g: MillGame


func wait(n: int) -> void: for k in n: await process_frame
func run(seconds: float) -> void: for k in int(seconds * 10): g.sim.step(0.1)
func join(a: String, b: String) -> void: var c := g.sim.new_cable("power", 15.0); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)
func give(id: String, kind: String) -> void:
	var n := g.sim.add(kind, Vector3.ZERO); g._embody(n); g.sim.fit(id, n)
	if g.sim.items[n].where == "gone": g._forget(n)
	else: g._stand(n)


func round_of(lit: String) -> void:
	var only := OS.get_environment("ONLY"); var cost := OS.has_environment("COST")
	for spot: String in SPOTS:
		var name := lit + "-" + spot
		if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): continue
		if cost and spot != "a-length": continue
		var at: Vector3 = SPOTS[spot][0]; var d: Vector3 = SPOTS[spot][1] - at - Vector3(0, MillGame.EYE, 0)
		g.body.position = at; g.body.velocity = Vector3.ZERO; g._was_at = at; g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length())
		await wait(30); var ms: Array[float] = []
		for k in (240 if cost else 24): await process_frame; ms.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
		ms.sort(); print("%s: card %.2f ms, best tenth %.2f, %d thousand triangles, %d draws, %d MB of pictures" % [name, ms[ms.size() / 2], ms[ms.size() / 10], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20])
		if not cost: await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true); await wait(90); await round_of("off")
	g.sim.plug(0, 1, "balcony", 0); run(1)
	for n in 2: give("pilot", "Canister")
	g.sim.lever("pilot"); join("pilot", "grinder"); join("grinder", "printer"); join("printer", "hall"); join("pilot", "coolant"); g.sim.lever("grinder"); run(1); await wait(200); g.hud.title = ""; await round_of("half")
	give("hall", "PartFuse"); g.sim.lever("hall"); run(1); await wait(500); await round_of("on"); quit()
