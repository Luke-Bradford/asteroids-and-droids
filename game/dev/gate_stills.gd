extends "res://dev/mill_stills.gd"
## The Gate's ring, its yard and its weigh house from outside, always from the same places, so that two builds of them can be laid side by side.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [EYE=1 with the droid's eye on] [ONLY=ship,walk_in] godot -s dev/gate_stills.gd
const IN := "in"      # as it is found
const HALF := "half"  # the blind half way
const OUT := "out"    # the blind out, the length cold, the strap slack
## Where the eyes are and what they look at, told from the weigh house's floor; "deck" is told from the ship.
const VIEWS := [
	["walk_in", IN, Vector3(-33.2, -55.4, 86.2), Vector3(8, -55.0, 90.5)], ["walk_wire", IN, Vector3(-38.6, -55.3, 86.4), Vector3(-30, -56.2, 87.2)], ["bar", IN, Vector3(-36.9, -55.45, 85.8), Vector3(-34.9, -56.35, 86.7)], ["chalk", IN, Vector3(-37.3, -55.5, 86.1), Vector3(-37.7, -55.6, 90.0)], ["leaves", IN, Vector3(12.0, -54.8, 87.0), Vector3(24.0, -55.5, 93.5)], ["up", IN, Vector3(-37.4, -55.4, 86.1), Vector3(0, 40, 187)],
	["joint", IN, Vector3(33.0, -55.4, 86.2), Vector3(42.5, -56.6, 94.0)], ["under", IN, Vector3(-30.0, -72.0, 78.0), Vector3(12, -58, 94)], ["window", IN, Vector3(0.6, 6.5, 7.4), Vector3(0, 6, 120)], ["foot", IN, Vector3(3.4, 6.5, 7.5), Vector3(0, -58, 92)], ["porch", IN, Vector3(-4.5, 1.5, -10.6), Vector3(1.4, 1.5, -8.6)], ["porch_far", IN, Vector3(-16, 7, -27), Vector3(-1, 5, -2)], ["house_back", IN, Vector3(-20, -8, 36), Vector3(-1, 5, 4)],
	["yard", IN, Vector3(-20.0, -20.0, 28.0), Vector3(10, -36, 70)], ["stones", IN, Vector3(-26.5, -33.0, 57.0), Vector3(-34.0, -35.0, 60.0)], ["net", IN, Vector3(-40.4, -55.4, 86.2), Vector3(-90, -54, 84)], ["star", IN, Vector3(0, 12, 60), Vector3(0, 55, 187)], ["whole", IN, Vector3(-120, 60, -50), Vector3(0, 40, 150)], ["open_window", IN, Vector3(-2.0, 6.5, 7.4), Vector3(0, 55, 187)], ["boat_walk", IN, Vector3(4.0, -55.4, 85.6), Vector3(0, 55, 187)], ["boat_window", IN, Vector3(-2.0, 6.5, 7.4), Vector3(0, 55, 187)], ["open_star", IN, Vector3(0, 40, 130), Vector3(0, 55, 187)], ["pair", IN, Vector3(-36.6, -55.5, 86.6), Vector3(-39.6, -56.2, 85.2)], ["tally", IN, Vector3(-40.2, -55.6, 86.0), Vector3(-40.25, -56.5, 87.3)], ["wrist", IN, Vector3(40.6, -55.3, 86.0), Vector3(39.4, -58.0, 95.0)], ["blind", IN, Vector3(66, -36, 74), Vector3(112, 10, 142)],
	["walk_half", HALF, Vector3(-6.0, -55.4, 86.2), Vector3(24, -56.2, 90.0)],
	["walk_out", OUT, Vector3(-38.2, -55.4, 86.2), Vector3(0, -55.5, 89.0)], ["walk_back", OUT, Vector3(30.0, -55.4, 86.2), Vector3(-20, -56.0, 89.5)], ["strap", OUT, Vector3(-30.0, -55.6, 86.0), Vector3(-10, -56.0, 84.4)], ["strap_out", OUT, Vector3(-14.0, -55.0, 81.0), Vector3(4, -56.0, 85.0)], ["window_out", OUT, Vector3(0.6, 6.5, 7.4), Vector3(0, 6, 120)],
]
var state := ""


func _wanted(name: String) -> bool: var only := OS.get_environment("ONLY"); return only == "" or name in only.split(",")


## The body is held where it is told, or it drifts off while the eye settles.
func _hold(at: Vector3, to: Vector3, n: int) -> void: for k in n: _stand(at, to); await process_frame
func _stand(at: Vector3, to: Vector3) -> void: g.body.position = at - Vector3(0, MillGame.EYE, 0); g.body.velocity = Vector3.ZERO; g._was_at = g.body.position; var d := to - at; g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length())


## The way open, or shut; and with the boat seen in it, some seconds after she has gone through.
func _opens(name: String) -> void:
	var f := g.sim.forty; f.phase = MillForty.GOES if name.begins_with("boat_") else MillForty.HERE; f.since = MillForty.SAILS + MillSleeve.LATE + 2.0 if name.begins_with("boat_") else 0.0; f.wide = 1.0 if f.phase == MillForty.GOES or name.begins_with("open_") else 0.0


func _take(name: String, at: Vector3, to: Vector3) -> void:
	await _hold(at, to, 30); var was := Time.get_ticks_msec()
	while Time.get_ticks_msec() < was + SETTLES: await _hold(at, to, 1)
	# In the very frame that is kept as well: let go of for one, it falls a hand's width, and where a rail stood before temporal smoothing leaves a row of grey blocks.
	_stand(at, to); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name]); var told := [name]; for kind: Viewport.RenderInfoType in [Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_TYPE_SHADOW]: told.append_array([root.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000, root.get_render_info(kind, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	print("%s: %d k triangles in %d draws, and %d k in %d for shadows" % told)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; await wait(20); g.dread.wait = 9999.0; for f: String in ["hall", "commons", "shoot", "row", "door", "ended", "sailed", "board", "cold", "kettle", "rock", "moved", "gate", "nurse"]: s.flags[f] = true
	s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; s.belt.off = s.voyage.rocks(); s.on.intake = true; s.on.commons = true; s.power.solve(s); s.worn.append(MillMap.COAT)
	g.hud.quiet = true; g.hud.visible = false; if OS.get_environment("EYE") != "1": g.eye.tune(0.0, 0)
	if _wanted("ship"): await _take("ship", Vector3(24.4, 1.6, 24.0), MillGate.PLACE + MillGate.LIE * Vector3(0, 40, 150))
	if _wanted("ship_near"): await _take("ship_near", MillGate.PLACE + MillGate.LIE * Vector3(-40, 20, -120), MillGate.PLACE + MillGate.LIE * Vector3(0, 40, 150))
	for name: String in ["open_ship", "boat_ship"]:
		if _wanted(name): _opens(name); await _take(name, Vector3(24.4, 1.6, 24.0), MillGate.PLACE + MillGate.LIE * MillRing.MIDDLE)
	for v: Array in VIEWS:
		if not _wanted(v[0]): continue
		if state != v[1]:
			if state == "": await _hold(MillGate.AT + Vector3(-3, 1.6, -9.8), MillGate.AT + Vector3(0, 1.2, 0), 90); g.lamp.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
			state = v[1]; var r := s.gate.ring; r.along = {IN: 0.0, HALF: 41.0, OUT: MillRing.LONG}[state]; r.kelvin = 84.0 if state == OUT else 124.0 if state == HALF else MillRing.SUNNY; await _hold(MillGate.AT + v[2], MillGate.AT + v[3], 700 if state == OUT else 60)
		_opens(v[0]); await _take(v[0], MillGate.AT + v[2], MillGate.AT + v[3])
	quit()
