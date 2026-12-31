extends SceneTree
## Hunts for surfaces that share a place. Every surface is painted one flat colour that is its number, and each view is taken three
## times from places half a millimetre apart: where a patch changes colour, two surfaces are fighting for it, and it would flicker.
## AAD_SANDBOX=1 OUT=<folder> [ONLY=deep|fire|tom|front|homes|kettle|garden|commons|tender|ship|parasol|ward|house|forty|ring|over|berth|reel|tank|foot|sold|waiting, the last four with AAD_DEALS] godot --disable-vsync -s dev/flicker.gd ; python tools/flicker.py <folder>
const SIZE := Vector2i(960, 540)
const LEVELS := 24
const NUDGE: Array[Vector3] = [Vector3.ZERO, Vector3(0.0005, 0.0004, 0.0003), Vector3(-0.0004, 0.0006, -0.0005)]
var numbers: Array = []
var skins := {}
var places: Array[Vector3] = []


func _initialize() -> void:
	await process_frame; var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	for k in 60: await process_frame
	var end := OS.get_environment("ONLY") if OS.get_environment("ONLY") in MillPick.ENDS else ""
	if end != "":
		var which := g.sim.picks.which(); var k: int = which.find_key(end); g.body.position = Vector3(24.4, 0.05, 24.0); g._was_at = g.body.position; print("goes ", g.rock.go(k)); g.sim.belt.went = 0.9999
		for f in 120: await process_frame
		var at := g.rock.lies(k) * MillPick.spot(k, g.sim.picks.deals) * (MillPick.leaning() if end == "foot" else Transform3D.IDENTITY)
		for q: Vector3 in [Vector3(-0.35, 0.62, 0.0), Vector3(-0.7, 0.45, -0.35), Vector3(0.1, 0.72, 0.45), Vector3(0, 0.2, 2.2), Vector3(2.2, 0.3, 0), Vector3(-2.2, 0.3, 0.4), Vector3(0.4, 0.2, -2.2), Vector3(0, 2.0, 0.6), Vector3(0.5, -1.7, 0.8), Vector3(3.2, 1.2, 1.0), Vector3(-3.2, 1.2, -1.0), Vector3(-3.2, -1.2, 1.2)]: places.append(at * (Vector3(0, MillPick.HIGH, 0) + q))
	if OS.get_environment("ONLY") == "deep": g.sim.wheels.hatch = 1.0; g.body.position = MillWheels.AT + Vector3(3, 0.1, 0); g._was_at = g.body.position; for f in 20: await process_frame
	# Long Tom: stood in it long enough for it to be built round whoever looks.
	var tom: Array[Vector3] = []
	if OS.get_environment("ONLY") == "tom":
		g.body.position = MillTurn.STILL + Vector3(0, MillPour.FLOOR + 0.1, 0.6); g._was_at = g.body.position; for f in 60: await process_frame
		for q: Vector3 in [Vector3(-1.6, 1.4, 3.2), Vector3(3.8, 1.4, 0.85), Vector3(12.4, 1.4, 0), Vector3(6.2, 1.4, 2.9), Vector3(-2.2, 1.4, -7.2), Vector3(5.0, 1.4, -4.0), Vector3(-5.0, 1.4, 4.5), Vector3(0, 5.0, 3.0), Vector3(9.0, 1.4, -2.5)]: tom.append(MillTurn.STILL + Vector3(q.x, MillPour.FLOOR + q.y, q.z))
		for q: Vector3 in [Vector3(0, 0, 0), Vector3(0.2, -1.0, 0.8), Vector3(-1.5, -16.5, 2.0), Vector3(1.0, -40.5, -1.5), Vector3(-1.0, -64.5, 0), Vector3(0.2, -76.5, 0.6), Vector3(-0.2, -100.5, 1.8), Vector3(0.8, -112.0, 0.8), Vector3(0, -1.0, 13.0)]: tom.append(MillTurn.STILL + q)
	# And from outside it, all round.
	if OS.get_environment("ONLY") == "front":
		g.body.position = MillTurn.STILL + Vector3(-1.5, -17.95, 2.0); g._was_at = g.body.position; for f in 60: await process_frame
		for q: Vector3 in [Vector3(-30, 251, 28), Vector3(24, 211, 27), Vector3(-13, 238, 21), Vector3(20, 244, -16), Vector3(-20, 222, -14), Vector3(10, 219, 8), Vector3(-6, 239, -3), Vector3(16, 4, 8), Vector3(-14, 12, -10), Vector3(20, -20, 18), Vector3(-18, -28, -20), Vector3(15, -60, 22), Vector3(-16, -70, -14), Vector3(34, -96, 34), Vector3(-36, -98, 30), Vector3(38, -120, -30), Vector3(-40, -122, -28), Vector3(6, -150, 26), Vector3(-10, -148, -24), Vector3(0, -104, 30), Vector3(-12, -112, 48), Vector3(60, -60, 0)]: tom.append(MillTurn.STILL + q)
	if OS.get_environment("ONLY") == "homes":
		g.body.position = MillHome.at(2.9, -3.6, 0.1); g._was_at = g.body.position; for f in 60: await process_frame
		for q: Vector2 in [Vector2(2.9, -3.6), Vector2(4.6, 3.4), Vector2(8.8, -0.6), Vector2(11.4, 0.0), Vector2(13.2, 0.0), Vector2(13.3, -3.6), Vector2(15.6, 0.0), Vector2(15.0, 1.9), Vector2(-3.4, 0.0), Vector2(-6.6, -0.9), Vector2(-2.6, -1.6), Vector2(2.6, 1.6), Vector2(-9.0, -5.1), Vector2(-9.0, 5.1), Vector2(-13.4, 0.0), Vector2(9.0, 5.9)]: tom.append(MillHome.at(q.x, q.y, 1.35))
		for h: float in [4.0, 12.0, 30.0]: tom.append(MillHome.at(0.6, 0.4, h))
	# The Kettle: her hatch, the mess, the long way with its ice cut out, the hold with a leaf out and a leaf home, and along her outside.
	if OS.get_environment("ONLY") == "kettle":
		g.sim.voyage.here = MillVoyage.OUTER; g.sim.voyage.bound = MillVoyage.OUTER; g.sim.kettle.floe.full.fill(0); g.sim.kettle.floe.turns += 1; g.sim.kettle.leaf[1] = 1.0; g.sim.kettle.aft.gate = 1.0; g.sim.kettle.aft.leaves[0] = 1.0; g.sim.kettle.aft.leaves[5] = 0.5; g.body.position = MillKettle.AT + Vector3(0, 0.1, -3.0); g._was_at = g.body.position; for f in 90: await process_frame
		for q: Vector3 in [Vector3(0.1, 1.4, -4.0), Vector3(0, 1.4, -8.0), Vector3(0, 1.4, -14.5), Vector3(0.6, 1.5, -18.0), Vector3(-1.8, 1.4, -17.0), Vector3(7.0, 1.4, -16.0), Vector3(16.0, 1.4, -16.0), Vector3(29.4, 1.5, -15.9), Vector3(43.0, 1.4, -15.8), Vector3(49.6, 1.4, -16.0), Vector3(51.0, 1.4, -18.0), Vector3(52.4, 1.4, -14.0), Vector3(55.3, 1.4, -16.0), Vector3(55.6, 1.4, -12.6), Vector3(60.0, 1.4, -23.3), Vector3(76.0, 1.4, -23.3), Vector3(98.0, 1.4, -23.3), Vector3(70.0, 1.4, -9.6), Vector3(104.0, 1.4, -9.6), Vector3(88.0, 4.0, -16.0), Vector3(60.0, 5.0, -16.0), Vector3(0, 1.4, 3.0), Vector3(4.0, 2.0, 5.0), Vector3(30.0, 2.0, -6.0), Vector3(63.0, 3.0, -2.0), Vector3(63.0, 2.0, -31.0), Vector3(90.0, 11.5, -16.0), Vector3(125.0, 5.0, -14.0), Vector3(90.0, -4.0, -16.0)]: tom.append(MillKettle.AT + q)
	# The Parasol: her deck from the lock to the ward's door, the linen room, and up at the shade.
	if OS.get_environment("ONLY") == "parasol":
		g.body.position = MillParasolRoom.WAKES; g._was_at = g.body.position; for f in 90: await process_frame
		for q: Vector3 in [Vector3(6.4, 1.32, -14.6), Vector3(8.0, 1.2, -18.0), Vector3(2.6, 1.32, -4.6), Vector3(1.6, 1.32, 2.2), Vector3(-2.4, 1.32, 0.4), Vector3(-6.0, 1.32, 8.0), Vector3(12.0, 1.32, 2.0), Vector3(20.0, 1.32, -6.0), Vector3(24.4, 1.32, -8.0), Vector3(28.6, 1.32, -7.0), Vector3(33.4, 1.32, -11.5), Vector3(35.2, 1.32, -11.5), Vector3(33.4, 1.32, -4.0), Vector3(35.2, 1.32, 3.5), Vector3(33.6, 1.32, 9.0), Vector3(34.4, 1.32, 14.6), Vector3(34.6, 1.32, 16.8), Vector3(26.0, 1.32, 16.0), Vector3(24.4, 1.32, -20.0), Vector3(16.2, 1.32, -13.0), Vector3(16.2, 1.32, -17.0), Vector3(20.5, 1.32, -20.0), Vector3(16.2, 1.32, -23.4), Vector3(13.9, 1.32, -23.6), Vector3(18.6, 1.32, -23.6), Vector3(2.4, 9.0, 1.0), Vector3(3.0, 57.0, 1.6), Vector3(24.0, 58.4, 1.0)]: tom.append(MillParasol.AT + q)
	# The ward at her side: the lobby, down the aisle and between the beds, both faces of the door, and what is behind the plate that is up.
	if OS.get_environment("ONLY") == "ward":
		g.sim.parasol.door = 1.0; g.body.position = MillParasol.AT + Vector3(39.7, 0.05, 8.0); g._was_at = g.body.position; for f in 90: await process_frame
		if g.parasol.find_children("RoofLight*", "MeshInstance3D", true, false).is_empty(): load("res://dev/ward_aboard.gd").lined(g.parasol)
		for q: Vector3 in [Vector3(37.4, 1.32, 14.6), Vector3(39.7, 1.32, 14.2), Vector3(42.2, 1.32, 13.6), Vector3(41.0, 1.32, 16.8), Vector3(37.4, 1.32, 17.0), Vector3(39.7, 1.32, 11.4), Vector3(37.4, 1.32, 11.6), Vector3(42.2, 1.32, 11.6), Vector3(39.7, 1.32, 6.0), Vector3(37.4, 1.32, 0.6), Vector3(41.9, 1.32, -1.9), Vector3(37.4, 1.32, -6.9), Vector3(39.4, 1.32, -9.6), Vector3(41.9, 1.32, -11.9), Vector3(39.7, 1.32, -15.4), Vector3(39.2, 1.32, -18.4), Vector3(41.6, 1.32, -18.6), Vector3(37.6, 0.7, -5.6)]: tom.append(MillParasol.AT + q)
	# The weigh house: its floor, the pen, the gallery, the porch, close to each hoop and to the stones, and off down the wire.
	if OS.get_environment("ONLY") == "house":
		g.body.position = MillGate.WAKES; g._was_at = g.body.position; for f in 90: await process_frame
		for q: Vector3 in [Vector3(0.3, 1.32, -7.2), Vector3(-4.6, 1.32, -5.4), Vector3(4.4, 1.32, -4.6), Vector3(2.6, 1.32, 0.6), Vector3(-2.4, 1.1, -2.9), Vector3(-1.4, 1.1, 0.8), Vector3(-5.6, 1.32, 3.2), Vector3(4.6, 1.32, 6.0), Vector3(-0.4, 1.1, 3.6), Vector3(-4.6, 1.32, 6.8), Vector3(-2.6, 6.3, 3.4), Vector3(1.6, 6.3, 5.6), Vector3(5.4, 6.3, 7.2), Vector3(0.0, 9.0, -3.0), Vector3(-2.6, 1.32, -10.6), Vector3(0.6, 1.32, -9.8), Vector3(-8.4, 1.32, -1.0), Vector3(-14.0, 3.0, -14.0), Vector3(6.0, 6.0, -20.0), Vector3(-26.0, 14.0, 30.0)]: tom.append(MillGate.AT + q)
	# The forty's room with its door open: down the middle, between the berths, the table, both ends, and close to what is written.
	if OS.get_environment("ONLY") == "forty":
		var f := g.sim.forty; f.trust = MillForty.OPENS; f.weld = 1.0; f.open = 1.0; f.up = 1; g.sim.flags.forty = true; g.body.position = MillFortyRoom.AT + Vector3(-0.5, 0.05, 1.4); g._was_at = g.body.position; for n in 90: await process_frame
		for p in g.forty.folk: p.queue_free()  # they move, and flat paint knows nothing of where to
		g.forty.folk.clear(); g.forty.set_process(false); g.forty.set_physics_process(false)
		for q: Vector3 in [Vector3(-0.35, 1.32, 1.2), Vector3(0.35, 1.32, 1.9), Vector3(0.75, 1.1, 2.9), Vector3(0.75, 1.32, 4.4), Vector3(-1.3, 1.1, 3.7), Vector3(-2.4, 2.4, 1.4), Vector3(1.6, 2.3, 1.6), Vector3(0.0, 1.32, 6.2), Vector3(0.7, 2.4, 7.0), Vector3(-0.7, 2.4, 11.0), Vector3(0.0, 1.32, 12.5), Vector3(0.9, 0.5, 9.0), Vector3(-0.9, 0.5, 14.0), Vector3(0.0, 1.32, 17.6), Vector3(-0.9, 1.2, 19.2), Vector3(1.2, 1.5, 19.2)]: tom.append(MillFortyRoom.AT + q)
	# The Gate's ring: the porch, all round the house, the walk with its blind half out, the wrists, the yard.
	if OS.get_environment("ONLY") == "ring":
		g.sim.voyage.here = MillVoyage.LAST; g.sim.voyage.bound = MillVoyage.LAST; g.sim.gate.ring.along = 41.0; g.body.position = MillGate.AT + Vector3(-20, -56.9, 86.2); g._was_at = g.body.position; for f in 120: await process_frame
		for q: Vector3 in [Vector3(-4.5, 1.5, -10.6), Vector3(0.4, 1.5, -10.8), Vector3(-8.6, 1.5, -4.0), Vector3(-16, 7, -20), Vector3(16, 9, -18), Vector3(-18, 5, 16), Vector3(14, -6, 20), Vector3(0, 24, 10), Vector3(0, 6.6, 7.4), Vector3(-40.6, -55.4, 86.2), Vector3(-37, -55.4, 86.2), Vector3(-28, -55.4, 86.2), Vector3(-12, -55.4, 86.2), Vector3(4, -55.4, 86.2), Vector3(7.5, -55.4, 86.2), Vector3(24, -55.4, 86.2), Vector3(40.6, -55.4, 86.2), Vector3(-41, -50, 90), Vector3(41, -52, 88), Vector3(-10, -66, 80), Vector3(12, -62, 102), Vector3(-26, -33, 57), Vector3(0, -30, 60), Vector3(-60, -50, 80), Vector3(60, -40, 80)]: tom.append(MillGate.AT + q)
	# The bed in the garden, grown.
	if OS.get_environment("ONLY") == "garden":
		g.sim.garden.sown = true; g.sim.garden.wet = MillGarden.NEEDS; for k in MillGarden.PLOTS: g.sim.garden.plots[k] = 1.0 - 0.1 * k
		g.sim.kettle.fellow.free = true; g.sim.kettle.fellow.home = true; for f in 60: await process_frame
		for a in 6: for r: float in [4.4, 6.5]: tom.append(MillGarden.MIDDLE + Vector3(cos(a * TAU / 6.0 + 0.3) * r, 1.6, sin(a * TAU / 6.0 + 0.3) * r))
	# The commons: along the wall under the gallery, close to it and from the walk, down the middle, along the windows and at both ends; the crew's lock; and the white bay.
	if OS.get_environment("ONLY") == "commons":
		g.body.position = Vector3(6.0, 0.05, 130.0); g._was_at = g.body.position; for f in 60: await process_frame
		for z in range(111, 157, 5): tom.append_array([Vector3(11.3, 1.4, z), Vector3(8.4, 1.4, minf(z + 2.0, 156.6)), Vector3(-1.5 if absf(z - 134.0) > 6.0 else 6.5, 1.4, z), Vector3(-10.4, 1.4, z)])
		for x: float in [-9.0, -3.0, 0.4, 3.0, 9.0]: tom.append(Vector3(x, 1.4, 155.4))
		for q: Vector3 in [Vector3(14.2, 1.4, 115.4), Vector3(17.0, 1.4, 115.0), Vector3(20.6, 1.4, 115.6), Vector3(-3.0, 1.4, 88.0), Vector3(3.0, 1.4, 88.0), Vector3(0.0, 1.4, 99.0), Vector3(-2.4, 1.4, 102.0), Vector3(2.4, 1.4, 105.0), Vector3(0.0, 1.4, 109.4)]: tom.append(q)
	# The ship herself: from her deck, from the line, and right round her.
	if OS.get_environment("ONLY") == "ship":
		g.body.position = Vector3(25.0, 0.1, 60); g._was_at = g.body.position; for f in 60: await process_frame
		print("she is out: ", g.rock.ship.visible)
		for z in range(12, 124, 16): tom.append(Vector3(25.0, 1.4, z))
		for q: Vector3 in [Vector3(80, 30, -330), Vector3(70, 40, -200), Vector3(75, 10, -60), Vector3(75, 45, 60), Vector3(70, -10, 120), Vector3(80, 60, 230), Vector3(80, 20, 400), Vector3(-60, 40, -300), Vector3(-60, 20, -100), Vector3(-60, 50, 40), Vector3(-60, 10, 200), Vector3(-50, 60, 400), Vector3(20, -60, 0), Vector3(20, 90, -40), Vector3(20, 20, -500), Vector3(20, 15, 500)]: tom.append(MillYards.SHIP + q)
	# The Parasol from outside: the way over, her door, the wards from below and between, the boats' arm, the plant and the stem.
	if OS.get_environment("ONLY") == "over":
		g.sim.voyage.here = MillVoyage.INNER; g.sim.voyage.bound = MillVoyage.INNER; g.sim.belt.off = g.sim.voyage.rocks(); g.body.position = Vector3(24.4, 0.05, 40.0); g._was_at = g.body.position; for f in 60: await process_frame
		for q: Vector3 in [Vector3(48, -110, -38), Vector3(30, -54, -38), Vector3(20, -20, -38), Vector3(6, -5.5, -34), Vector3(13.5, -4.0, -30.5), Vector3(9, -4.5, -28.0), Vector3(-2, -9.5, -20), Vector3(9, 3, -30), Vector3(-14, -6, -26), Vector3(-26, -10, -26), Vector3(-34, -9, -17), Vector3(-44, -3, -10), Vector3(-34, 4, -8), Vector3(20, -9, -12), Vector3(21, -4, -4), Vector3(33, -14, -22), Vector3(33, -13, 2), Vector3(46, -5, -6), Vector3(12, -14, -9), Vector3(-4, -16, -8), Vector3(14, -24, 9), Vector3(5, -36, 12), Vector3(-3, -12, 10), Vector3(4, -11, 22), Vector3(-4, -15, 33), Vector3(9, -9, 32), Vector3(-10, -6, 30), Vector3(0, -2, 48), Vector3(0, 1, 38), Vector3(-24, -10, 24), Vector3(24, -9, 38), Vector3(-34, -34, 52), Vector3(10, 30, -20), Vector3(40, 50, 30)]: tom.append(Transform3D(MillParasol.LIE, MillParasol.PLACE) * q)
	# Round the crew's lock with the boat at it: along her cloth, both ends of it, in under the strips, and the rollers her line goes through. And the seat for a hoop.
	if OS.get_environment("ONLY") == "berth":
		g.body.position = Vector3(25.0, 0.05, 100.0); g._was_at = g.body.position; g.sim.lock.wound = 1.0
		for f in 90: var b := g.sim.forty; b.phase = MillForty.BOARDS; b.berth = 1.0; b.cloth = 1.0; b.crossed = 26.0; await process_frame
		for q: Vector3 in [Vector3(25.6, 1.4, 105.0), Vector3(26.0, 1.4, 112.2), Vector3(23.2, 1.4, 112.6), Vector3(25.2, 1.4, 119.4), Vector3(22.9, 1.8, 118.0), Vector3(29.4, 2.2, 112.8), Vector3(29.4, 1.2, 118.4), Vector3(27.0, 4.6, 114.0), Vector3(26.0, -1.4, 115.5), Vector3(19.6, 1.4, 115.5), Vector3(24.0, 1.3, 115.5), Vector3(28.6, 1.3, 115.3), Vector3(29.6, -1.6, 114.6), Vector3(28.6, -2.4, 116.6)]: tom.append(q)
		for q: Vector3 in [Vector3(0.4, 0.3, 1.6), Vector3(-1.1, 0.2, 0.7), Vector3(1.1, 0.1, 0.6), Vector3(0.9, 0.6, -0.4)]: tom.append(MillRing.post(0) * q)
	if OS.get_environment("ONLY") in ["tom", "front", "homes"]: print("in it: ", g.yards.here(), " built ", g.yards._built, " the homes' side ", g.yards._tops)
	if OS.get_environment("ONLY") in ["fire", ""]: for m in g.gallery._parts + g.deep._parts: m.visible = true
	g.process_mode = Node.PROCESS_MODE_DISABLED; g.view.crew.visible = true; g.hud.visible = false; g.eye.tune(0.0, 0); _paint(root)
	for l in root.find_children("*", "Light3D", true, false): (l as Light3D).visible = false
	for l in root.find_children("*", "VoxelGI", true, false): (l as Node3D).visible = false
	for l in root.find_children("*", "ReflectionProbe", true, false) + root.find_children("*", "FogVolume", true, false) + root.find_children("*", "Decal", true, false): (l as Node3D).visible = false
	root.size = SIZE; root.msaa_3d = Viewport.MSAA_DISABLED; root.use_taa = false; root.use_debanding = false; root.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED; root.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; root.scaling_3d_scale = 1.0
	var plain := Environment.new(); plain.background_mode = Environment.BG_COLOR; plain.background_color = Color.BLACK; plain.tonemap_mode = Environment.TONE_MAPPER_LINEAR; var c := Camera3D.new(); c.environment = plain; c.near = g.camera.near; c.far = g.camera.far; c.fov = g.camera.fov; physics_interpolation = false; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; root.add_child(c); c.make_current()
	var boat := places.duplicate()
	for z in range(6, 98, 8):
		for x: float in [-15.0, -8.0, 0.6, 8.0, 15.0]: places.append(Vector3(-4.9 if x == 0.6 and float(z) in MillHall.MILLS else x if z != 46 or x < 10.0 else 10.0, 1.0, z))  # nobody gets in under a drum: one looks at its foot from the aisle
	for x: float in [-15.0, -6.0, 4.0, 14.0]: places.append(Vector3(x, 9.0, 3.4))
	for z in range(10, 96, 14): places.append(Vector3(-17.6, 9.0, z)); places.append(Vector3(17.6, 9.0, z))
	for z in range(101, 156, 6): places.append(Vector3(-4.0, 1.0, z if z != 107 else 106.0)); if z > 112: places.append(Vector3(6.0, 1.0, minf(z + 3, 157.0)))  # not in the walls at 107 and 158
	for z in range(12, 80, 8): places.append(Vector3(25.0, 1.0, z))
	for z in range(90, 120, 8): places.append(Vector3(25.0, 1.0, z))
	places.append(Vector3(17.8, 1.2, 115.4))
	# The wheel room: down the stair, round the pits, at the switch and the stops, and under the crane.
	var deep: Array[Vector3] = [Vector3(7.7, 1.4, 146.6), Vector3(7.7, -2.0, 149.4), Vector3(7.7, -6.0, 144.0)]
	for z: float in [135.0, 138.0, 141.0, 144.0, 147.0, 150.0, 152.6]: deep.append(Vector3(3.6, -7.6, z + 0.6)); deep.append(Vector3(-4.3, -7.6, z))
	for z: float in [134.4, 140.2, 146.4, 152.4]: deep.append(Vector3(-1.1, -7.2, z)); deep.append(Vector3(1.8, -4.0, z))
	if OS.get_environment("ONLY") == "deep": places = deep
	# The gallery: both walks, under the bottle, the ends, the watch and the way in.
	var fire: Array[Vector3] = [Vector3(4.1, -7.6, 151.0), Vector3(4.1, -7.6, 155.3)]; for q: Vector3 in [Vector3(7.0, 1.5, 0.0), Vector3(7.8, 1.3, 1.4), Vector3(0, 1.0, 0.0), Vector3(3.4, 1.2, 26.4), Vector3(-3.4, 1.2, -29.0), Vector3(0, 1.0, -32.0), Vector3(3.6, 3.2, -3.4), Vector3(2.6, 1.9, 31.4)]: fire.append(MillFire.AT + q)
	for z in range(-31, 32, 6): fire.append(MillFire.AT + Vector3(3.7, 1.4, z)); fire.append(MillFire.AT + Vector3(-3.6, 1.4, z + 1.5))
	if OS.get_environment("ONLY") == "": places.append_array(fire)
	if OS.get_environment("ONLY") == "fire": places = fire
	if OS.get_environment("ONLY") == "tender": places.clear()
	# The reel, its jib, and the far end of that.
	var reel: Array[Vector3] = [MillReel.AT + Vector3(-1.3, 1.5, 0), MillReel.AT + Vector3(-0.6, 1.4, 1.2), MillReel.AT + Vector3(-0.4, 1.3, -1.3), MillReel.AT + Vector3(0.5, 2.2, 0.8), MillReel.JIB.at(4.0) + Vector3(0, 0.9, 0.5), MillReel.EYE + Vector3(-0.8, 0.7, 0.6), MillReel.EYE + Vector3(0.7, -0.5, -0.5)]
	if OS.get_environment("ONLY") == "reel": places = reel
	# The tender: her hold, the plant's room, the cabin, and along her outside.
	elif OS.get_environment("ONLY") not in ["deep", "fire"]: places.append_array(reel)
	if OS.get_environment("ONLY") not in ["reel", "deep", "fire"]: for q: Vector3 in [Vector3(0, 1.4, 1.0), Vector3(0.3, 1.4, -3.4), Vector3(-1.8, 1.4, -1.6), Vector3(1.6, 1.4, 3.0), Vector3(0, 1.3, -6.6), Vector3(0, 1.4, 5.6), Vector3(1.4, 1.4, 6.4), Vector3(-5.4, 1.4, 1.3), Vector3(-6.0, 0.4, -5.0), Vector3(-6.0, 1.4, 7.0), Vector3(6.0, 1.4, 1.0), Vector3(6.0, 1.4, -8.0), Vector3(0, 6.4, 0), Vector3(0, -4.2, 0)]: places.append(MillTender.AT + q)
	if end != "": places = boat
	if not tom.is_empty(): places = tom
	var out := FileAccess.open(OS.get_environment("OUT") + "/views.bin", FileAccess.WRITE); var seen: Array = []
	for p in places:
		for look in 9:
			var turn := Basis.from_euler(Vector3(-0.42 if look < 6 else 0.35, look * TAU / 6.0 if look < 6 else look * TAU / 3.0 + 0.5, 0))
			for k in 3:
				c.global_transform = Transform3D(turn, p + NUDGE[k])
				for f in 2: await process_frame
				await RenderingServer.frame_post_draw; var i := root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); var b := i.get_data().compress(FileAccess.COMPRESSION_DEFLATE); seen.append([b.size(), p.x, p.y, p.z, look]); out.store_buffer(b)
	out.close(); var f := FileAccess.open(OS.get_environment("OUT") + "/views.json", FileAccess.WRITE); f.store_string(JSON.stringify({"size": [SIZE.x, SIZE.y], "levels": LEVELS, "numbers": numbers, "views": seen})); f.close(); print("surfaces ", numbers.size(), " views ", seen.size()); quit()


func _skin(name: String, paint: String, was: Material = null) -> Material:
	numbers.append([name, paint]); var n := numbers.size(); var m := ShaderMaterial.new(); m.shader = _flat(was != null)
	m.set_shader_parameter("tint", Vector3(n % LEVELS, (n / LEVELS) % LEVELS, n / LEVELS / LEVELS) / float(LEVELS - 1))
	if was != null: for p: String in ROOM: m.set_shader_parameter(p, was.get_shader_parameter(p) if was is ShaderMaterial else null)
	return m


## What the ship from outside was told of the room she makes at her deck for what is finer: read off her own skins, so it is what the game does.
const ROOM: Array[String] = ["room_x", "room_z", "room_y", "room_top", "room_much"]
var _shader := {}
func _flat(hers: bool) -> Shader:
	if not _shader.has(hers):
		var room := "if (room_x > 0.0 && spot.x > room_x - 0.5 && spot.z > room_z.x && spot.z < room_z.y && spot.y > room_y.x && spot.y < (spot.x > room_x + 0.12 ? room_top : room_y.y) && by_points(FRAGCOORD.xy) < room_much) discard; "
		var told := "#include \"res://kit/harrow_near.gdshaderinc\"\nuniform float room_x = 0.0; uniform vec2 room_z; uniform vec2 room_y; uniform float room_top = 0.0; uniform float room_much = 0.0; "
		var s := Shader.new(); s.code = "shader_type spatial; render_mode unshaded, fog_disabled, shadows_disabled;\n" + (told if hers else "") + "uniform vec3 tint; varying vec3 spot; void vertex() { spot = VERTEX; } void fragment() { " + (room if hers else "") + "ALBEDO = mix(tint / 12.92, pow((tint + 0.055) / 1.055, vec3(2.4)), step(0.04045, tint)); }"; _shader[hers] = s
	return _shader[hers]


## What a surface's stuff was called before it was given a number.
var _calls := {}
func _called(mesh: Mesh, k: int) -> String: return _calls.get([mesh, k], "?")


func _paint(n: Node, hers := false) -> void:
	hers = hers or n is Harrow
	if n is GeometryInstance3D:
		var g := n as GeometryInstance3D; var mesh: Mesh = n.mesh if n is MeshInstance3D else (n.multimesh.mesh if n is MultiMeshInstance3D and n.multimesh != null else null)
		if mesh == null: g.visible = false
		else:
			var was: Material = g.material_override if g.material_override != null else (g.get_active_material(0) if n is MeshInstance3D and mesh.get_surface_count() > 0 else null)
			if g.material_override != null and not (was is ShaderMaterial and (was as ShaderMaterial).shader.resource_path.contains("surface")) and g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF: g.visible = false
			g.material_override = null
			if not skins.has(mesh):
				skins[mesh] = true
				for k in mesh.get_surface_count():
					var m := mesh.surface_get_material(k); _calls[[mesh, k]] = m.resource_name if m != null else "?"; mesh.surface_set_material(k, _skin("%s (%s)" % [mesh.resource_name, n.name], m.resource_name if m != null else "?")) if not mesh is PrimitiveMesh else (mesh as PrimitiveMesh).set_material(_skin("%s" % n.name, "?"))
			# Each ship from outside keeps numbers of her own: the same meshes make room beside one rock and none in the yards.
			if n is MeshInstance3D: for k in mesh.get_surface_count(): var skin := (n as MeshInstance3D).get_surface_override_material(k); (n as MeshInstance3D).set_surface_override_material(k, _skin("%s (%s)" % [mesh.resource_name, n.name], _called(mesh, k), skin) if hers and skin != null else null)
	for c in n.get_children(): _paint(c, hers)
