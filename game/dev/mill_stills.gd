extends SceneTree
## Pictures of the mill hall as it is played, at chosen moments.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/mill_stills.gd
var g: MillGame
const SETTLES := 2000 ## ms the droid's eye takes to open or close on a new view. Counted in frames, a quick machine took its pictures half way, a third brighter than a busy one.

func wait(n: int) -> void: for k in n: await process_frame
func shot(name: String, at: Vector3, to: Vector3, settle := 30) -> void:
	var only := OS.get_environment("ONLY")
	if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): return
	if at != Vector3.INF: g.body.position = at; g.body.velocity = Vector3.ZERO; g._was_at = at; var d := to - at - Vector3(0, MillGame.EYE, 0); g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length());
	var was := Time.get_ticks_msec(); await wait(settle)
	while settle >= 30 and Time.get_ticks_msec() < was + SETTLES: await process_frame
	var a := Time.get_ticks_usec(); await wait(20); print(name, " fps ", snappedf(20e6 / (Time.get_ticks_usec() - a), 0.1)); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/mill-%s.png" % [OS.get_environment("SHOTS"), name])

func run(seconds: float) -> void: for k in int(seconds * 10): g.sim.step(0.1)
func join(a: String, b: String) -> void: var c := g.sim.new_cable("power", 15.0); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)
func give(id: String, kind: String) -> void:
	var n := g.sim.add(kind, Vector3.ZERO); g._embody(n); g.sim.fit(id, n)
	if g.sim.items[n].where == "gone": g._forget(n)
	else: g._stand(n)

func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; var t := Time.get_ticks_msec(); g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	print("ready in ms ", Time.get_ticks_msec() - t); await wait(90)
	await shot("a-wake", Vector3(-5.4, 8, 2.6), Vector3(-7.6, 8.4, 3.4)); await shot("b-dark", Vector3(-9.0, 8, 4.4), Vector3(4, 5, 40)); await shot("c-stair", Vector3(-11.6, 8, 2.6), Vector3(-14.0, 8.4, 5.6))
	g.sim.plug(0, 1, "balcony", 0); run(1); await wait(60); await shot("d-balcony", Vector3(-7.6, 8, 4.6), Vector3(-13.4, 8.8, 1.4))
	for n in 2: give("pilot", "Canister")
	g.sim.lever("pilot"); join("pilot", "grinder"); join("grinder", "printer"); join("printer", "hall"); join("pilot", "coolant"); g.sim.lever("grinder"); run(1); await wait(150)
	await shot("e-pilot", Vector3(-9.4, 0, 16.2), Vector3(-5.0, 0.8, 18.0)); await shot("f-ramp", Vector3(-8.6, 0, 30.4), Vector3(-18.0, 2.9, 28.0)); await shot("f2-bays", Vector3(-6.4, 0, 26.0), Vector3(-19.0, 3.2, 32.2))
	for j: Array in [["JunkMotor", Vector3(-17.2, 0.7, 28.1)], ["JunkRack", Vector3(-15.4, 1.0, 27.8)], ["JunkDrum", Vector3(-13.6, 0.8, 28.2)]]: var n := g.sim.add(j[0], j[1]); g._embody(n)
	g.sim.make("PartFuse"); g.sim.store = {"metal": 14, "copper": 9, "chips": 5, "resin": 18}; g.sim.make("Gyre"); g.body.position = Vector3(-13.6, 0, 30.4); await wait(60); while g.view.bays[0]._gone() < 0.30: await wait(1)
	await shot("g-hopper", Vector3(-14.2, 0, 29.9), Vector3(-20.6, 2.3, 27.9), 4); while g.view.bays[0].eating < 0 or g.view.bays[0]._gone() < 0.05: await wait(1)
	await shot("g2-throat", Vector3(-17.2, 0.4, 28.6), Vector3(-22.6, 2.4, 28.0), 8); await shot("g3-desk", Vector3(-15.1, 0, 25.0), Vector3(-16.4, 1.3, 25.1)); await shot("h-printer", Vector3(-13.6, 0, 37.2), Vector3(-18.6, 2.2, 35.9)); await shot("h2-altar", Vector3(-15.9, 0, 36.2), Vector3(-18.3, 1.2, 36.0))
	give("hall", "PartFuse"); g.sim.lever("hall"); run(1); await wait(500); await shot("i-hall", Vector3(-9.0, 8, 4.4), Vector3(4, 5, 40)); await shot("j-coolant", Vector3(6.0, 0, 21.4), Vector3(7.1, 1.0, 25.0)); await shot("k-drive", Vector3(2.2, 0, 40.2), Vector3(4.0, 1.1, 37.6)); await shot("l-ring", Vector3(8.0, 0, 41.4), Vector3(6.0, 1.2, 38.2)); await shot("m-car", Vector3(-3.6, 0, 21.6), Vector3(-1.0, 0.9, 25)); await shot("n-door", Vector3(-6.0, 0, 86.6), Vector3(0.5, 3.6, 96)); await shot("o-hauler", Vector3(-12.4, 0, 48.4), Vector3(-9.6, 0.9, 52))
	give("coolant", "Grip"); give("drive", "PartRelay"); g.sim.valves = [4.0, 2.0, 0.0]; g.sim.lever("coolant"); join("hall", "post1"); join("post1", "drive")
	g.sim.lever("grinder")
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): g.sim.cuts[w][k] = 9.0; g.view.cut_away(w, k)
	for k in 3: g.sim.unplug(1 + k, 1)
	for k in 3: g.sim.plug(1 + k, 1, "ring", k)
	run(8); print("faults ", g.sim.faults(), " ", g.sim.lever("drive")); run(16); g.sim.events.clear(); join("post3", "blast"); run(1); print("blast ", g.sim.lever("blast")); run(16); join("post4", "commons"); run(1); await wait(150)
	g.hud.title = ""; await shot("p-running", Vector3(9.4, 0, 40.4), Vector3(3.0, 6.4, 31)); await shot("q-open", Vector3(-3.0, 0, 86.0), Vector3(0.0, 4.4, 100)); await shot("r-lock", Vector3(0.8, 0, 100.5), Vector3(0.0, 2.4, 108)); await shot("s-commons", Vector3(-1.0, 0, 109.8), Vector3(0.6, 4.0, 135)); await shot("t-shoot", Vector3(-3.6, 0, 131.2), Vector3(-1.5, 0.6, 133.3)); quit()
