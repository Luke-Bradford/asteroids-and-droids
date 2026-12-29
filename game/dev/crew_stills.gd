extends "res://dev/mill_stills.gd"
## Pictures of the side of the ship where people lived, from the same spots every time: the commons, the bed, the way in, the crew's lock, the
## long fire, and the homes at Long Tom. DARK=1: with nothing lit but the sun and one's own lamp.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [DARK=1] [EYE=0] godot -s dev/crew_stills.gd
const Z := MillView.CREW


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var dark := OS.get_environment("DARK") != ""; var s := g.sim; g.dread.wait = 9999.0
	for f: String in ["hall", "commons", "shoot", "row", "door", "under", "gallery", "balcony", "ground", "ended", "lit", "sailed", "board", "cold", "kettle", "rock", "moved", "gap", "crewlock", "home", "homes"]: s.flags[f] = true
	s.plug(0, 1, "balcony", 0); s.open = 1.0
	if dark: s.on.commons = false; s.power.solve(s)
	else: power(g)
	await wait(60); print("commons ", s.pace("commons"), ", the long fire ", s.live("post6"), ", the bus ", s.bus()); g.lamp.visible = dark; g.hud.title = ""; g.hud.quiet = true; g.hud.visible = false
	if OS.get_environment("EYE") == "0": g.eye.tune(0.0, 0)
	# SPOTS="x,y,z,x,y,z;.." : only these, from where the feet are to what is looked at, for a close look at one thing.
	for k in OS.get_environment("SPOTS").split(";", false).size():
		var v := Array(OS.get_environment("SPOTS").split(";", false)[k].split(",")).map(func(s: String) -> float: return s.to_float()); await shot("z%d" % k, Vector3(v[0], v[1], v[2]), Vector3(v[3], v[4], v[5]))
	if OS.get_environment("SPOTS") != "": quit(); return
	await shot("ka-in", Vector3(-3.0, 0, 86.0), Vector3(0.0, 4.4, 100)); await shot("kb-lock", Vector3(0.8, 0, 100.5), Vector3(0.0, 2.4, 108))
	await shot("ca-entrance", Vector3(-4.6, 0, Z + 3.2), Vector3(1.0, 4.2, Z + 27)); await shot("cb-garden", Vector3(6.8, 0, Z + 22.5), Vector3(-5, 3.4, Z + 29.5)); await shot("cc-window", Vector3(-3.0, 0, Z + 33), Vector3(-13, 3.6, Z + 24)); await shot("cd-galley", Vector3(9.4, 0, Z + 20.6), Vector3(13.0, 1.2, Z + 23.0)); await shot("ce-door", Vector3(1.6, 0, Z + 43.5), Vector3(0, 1.4, Z + 49.7)); await shot("cf-back", Vector3(3.0, 0, Z + 44.0), Vector3(-2.0, 5.0, Z + 14.0)); await shot("cg-bench", Vector3(9.4, 0, Z + 15.0), Vector3(12.6, 0.7, Z + 17.6)); await shot("ch-fallen", Vector3(1.0, 0, Z + 8.0), Vector3(3.6, 1.2, Z + 11.4))
	await shot("ga-shoot", Vector3(-3.6, 0, Z + 23.2), Vector3(-1.5, 0.6, Z + 25.3)); s.garden.sown = true; s.garden.wet = MillGarden.NEEDS; s.garden.plots.fill(1.0); s.power.solve(s); await wait(60); await shot("gb-ripe", Vector3(3.2, 0, Z + 23.6), Vector3(-0.4, 0.8, Z + 27.4))
	s.lock.wound = 1.0; await wait(20); await shot("la-way", Vector3(9.0, 0, 113.6), Vector3(14.2, 1.5, 115.8)); await shot("lb-room", Vector3(15.6, 0, 115.2), Vector3(21.4, 1.2, 115.5)); s.lock.wound = -1.0; await wait(20); await shot("lc-pegs", Vector3(19.4, 0, 114.9), Vector3(14.6, 1.0, 115.9))
	# The long fire under it all, with its lamps on: the bottle, the watch's room, the far end.
	s.wheels.hatch = 1.0; s.fire.door = 1.0
	await wait(40); await shot("fa-fore", fire(3.8, 0, -31.0), fire(1.2, 2.4, -12.0)); await shot("fb-watch", fire(3.4, 0, -1.7), fire(8.0, 1.3, 0.8)); await shot("fc-desk", fire(6.6, 0, 0.6), fire(8.4, 1.4, 0.0)); await shot("fd-aft", fire(3.4, 0, 22.0), fire(0.6, 2.6, 31.0)); await shot("fe-side", fire(-3.7, 0, 6.0), fire(-2.4, 2.2, 22.0)); await shot("ff-way", Vector3(3.8, -9, 147.6), Vector3(3.9, -7.6, 153.0))
	# The homes: the bunks, the table and the window, the way to the last lock, and the stair down.
	g.body.position = MillHome.at(2.9, -3.6, 0.1); g._was_at = g.body.position; await wait(90)
	s.on.lamp = not dark; await wait(30)
	await shot("ha-bunks", MillHome.at(-1.6, 0.9), MillHome.at(-9.0, -0.6, 1.1)); await shot("hb-table", MillHome.at(4.9, 4.2), MillHome.at(9.4, -3.4, 0.6)); await shot("hc-stair", MillHome.at(4.4, 0.0), MillHome.at(-2.0, 0.0, 2.6)); await shot("hd-lock", MillHome.at(13.0, 0.8), MillHome.at(17.2, -1.4, 1.3)); await shot("he-far", MillHome.at(-13.8, 0.4), MillHome.at(-2.0, 0.0, 1.6))
	quit()


## The mill would run down between one picture and the next, and take the lamps in the passage with it.
func shot(name: String, at: Vector3, to: Vector3, settle := 30) -> void:
	if OS.get_environment("DARK") == "": g.sim.flags.mill = true; g.sim.on.drive = true; g.sim.spin = 1.0; g.sim.wheels.held = [0.8, 0.8, 0.8]
	await super(name, at, to, settle)


func fire(x: float, y: float, z: float) -> Vector3: return MillFire.AT + Vector3(x, y, z)


## The tender's plant in its cradle and the mill's bus alive, which is what the lamps down there hang on.
static func power(g: MillGame) -> void:
	var s := g.sim
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "cradle", 0); s.plug(c, 1, "bearings", 0); c = s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "post4", 0); s.plug(c, 1, "commons", 0); s.on.commons = true; s.on.bearings = true; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.wheels.loose = [1.0, 1.0, 1.0]; s.wheels.held = [0.8, 0.8, 0.8]; s.on.wheels = true; s.power.solve(s)
