extends SceneTree
## Plays the real game to a set of moments and saves a picture of each.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/stills.gd

var g: Main

## Stop at the first script error instead of photographing a broken game.
class Stopper extends Logger:
	func _log_error(_f: String, _file: String, _line: int, code: String, why: String, _n: bool, type: int, trace: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: print("STOPPED ", code, " ", why, "\n", trace[0].format() if trace.size() else ""); OS.crash.call_deferred("stopped")


func _initialize() -> void:
	OS.add_logger(Stopper.new())
	root.size = Vector2i(1600, 900)
	await process_frame
	var t := Time.get_ticks_msec()
	g = (load("res://main.tscn") as PackedScene).instantiate() as Main; root.add_child(g)
	print("load ms ", Time.get_ticks_msec() - t)
	await shot("00-menu", 20)
	g._resume()
	await walk("01-wake", Vector2(3.2, 20.2), PI * 0.15)
	await walk("02-spine-dark", Vector2(0, 21.6), 0.0)
	g.sim.restart_reactor(); g._power = 1.0; g._seen = g.sim.sight()
	await walk("03-reactor", Vector2(-1.6, 37.3), PI + 0.35)
	g.sim.condition["network"] = 70.0; g._seen = g.sim.sight()
	g.sim.wake(1); g.sim.wake(2)
	for k in 260: g.sim.step(0.05)
	await walk("04-spine", Vector2(0, 21.8), 0.0)
	await walk("05-forge", Vector2(-1.9, 18.6), 1.15)
	g.sim.hold["iron"] = 34.0; g.sim.hold["nickel"] = 14.0; g.sim.hold["crystal"] = 7.0
	await walk("06-hold", Vector2(0.3, 24.1), PI)
	await walk("07-core", Vector2(-1.7, 8.9), 1.1)
	await walk("08-quarters", Vector2(1.7, 9.2), -0.95)
	await walk("09-laser", Vector2(1.7, 12.4), -1.9)
	for id in Sim.SYSTEMS: g.sim.condition[id] = 100.0
	for id in Sim.POWERED: g.sim.power[id] = 2
	g._seen = g.sim.sight()
	var d := g.sim.droids[1]; d.job = {}; d.path = PackedVector2Array(); d.order = "hold"; d.at = Vector2(4.4, 19.0); d.facing = PI * 0.5
	var e := g.sim.droids[2]; e.job = {}; e.path = PackedVector2Array(); e.order = "hold"; e.at = Vector2(5.4, 20.0); e.facing = PI * 0.35
	await walk("10-droids", Vector2(2.6, 18.9), -PI * 0.55)
	g.sim.scan(); for k in 200: g.sim.step(0.05)
	g.sim.set_course(0); for k in 900: g.sim.step(0.05)
	g.sim.target = 0; g.sit()
	await shot("11-chair", 60)
	for k in 5: g.focus(k); await shot("%d-%s" % [12 + k, Main.STATION_NAMES[k].to_lower().replace(" ", "-")], 40)
	g.focus(2); await wait(5)
	var rock := g.sim.rocks[0]; var aim := Vector3(0, 0, -1)
	for s: Dictionary in rock.seams:
		var p: Vector3 = g.sim.rock_offset(rock) + g.sim.rock_basis(rock) * RockShape.variant(rock.shape).surface(s.dir) * rock.radius
		var h := g.sim.trace(Vector3(0, 0, -14), (p - Vector3(0, 0, -14)).normalized())
		if not h.is_empty() and g.sim.seam_at(rock, h.local) >= 0: aim = p - Vector3(0, 0, -14); break
	g.stations[2].set_script(g.stations[2].get_script())
	g.set_meta("aim", aim)
	for k in 90: g.sim.fire(aim, true); g.sim.step(0.05); g.sim.heat = 0.4; g.space.follow(g.sim, 0.05)
	g.station = -1; g.set_process(false)
	for k in 50:
		g.sim.fire(aim, true); g.sim.heat = 0.4; g.sim.step(0.03); g._show(0.03); await process_frame
	await snap("17-firing")
	g.set_process(true)
	g.sim.rocks[-1].known = 2; g.sim.pos = g.sim.rocks[-1].pos + Vector2(20, 118); g.sim.heading = 0.0; g.sim.fire(aim, false)
	await shot("18-other-ship", 60)
	g.stand(); g.me().at = Vector2(-2.6, 16.0); g.me().facing = 0.9; g._place_player(); g._seen = g.sim.sight(); g.open_link(); g.focus(0)
	await shot("19-link", 40)
	print("fps ", Performance.get_monitor(Performance.TIME_FPS), " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()


func wait(n: int) -> void:
	for k in n: await process_frame


func walk(name: String, at: Vector2, yaw: float) -> void:
	g.mode = Main.Mode.WALK; g.me().at = at; g.me().facing = yaw; g._place_player(); g.pitch = -0.05
	await shot(name, 45)


func shot(name: String, frames: int) -> void:
	var only := OS.get_environment("ONLY")
	if only != "" and not Array(only.split(",")).any(func(o: String) -> bool: return name.contains(o)): await wait(2); return
	await wait(frames); await snap(name)


func snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])
