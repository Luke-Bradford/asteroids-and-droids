extends SceneTree
## What the first arrival at each place out there costs: the longest single picture, in milliseconds, and how many files were read for it, by
## name with LIST=1. It needs no window, though the card's own share does not show without one.
## Places that are built ahead (mill/mill_ahead.gd) are given the time for it, and the longest pictures of that are told too; SOON=1: no time at all.
## AAD_SANDBOX=1 AAD_QUALITY=0|1|2 [LIST=1] [SOON=1] godot --headless --path game -s dev/first_sight.gd
const AT := {"yards": Vector3(-5, 0, 0), "cold": Vector3(-9, 1, 0), "bright": MillParasol.PORCH, "gate": MillGate.PORCH}
const BY := {"yards": MillTurn.STILL, "cold": MillKettle.AT, "bright": MillParasol.AT, "gate": MillGate.AT}
var g: MillGame
var files: Array[String] = []


func _find(at: String) -> void:
	for f in ResourceLoader.list_directory(at):
		if f.ends_with("/"): _find(at + f)
		elif f.get_extension() in ["glb", "png", "exr", "webp", "tres", "res", "gdshader"]: files.append(at + f)


func _initialize() -> void:
	await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	for k in 60: await process_frame
	_find("res://assets/"); _find("res://kit/"); _find("res://mill/"); print("quality %d" % g.settings.quality)
	for place: String in AT:
		var before := files.filter(func(f: String) -> bool: return not ResourceLoader.has_cached(f))
		g.sim.voyage.here = place; g.sim.voyage.bound = place; var slow: Array[float] = []; var began := Time.get_ticks_msec(); var pictures := 0; var ago := Time.get_ticks_usec()
		while not OS.has_environment("SOON") and Time.get_ticks_msec() - began < 40000 and (pictures < 3 or not g.ahead.idle()): await process_frame; pictures += 1; var now := Time.get_ticks_usec(); slow.append((now - ago) / 1000.0); ago = now
		slow.sort(); slow.reverse(); if not slow.is_empty(): print("%-7s ahead of time: %d pictures, %.1f s, the longest %s" % [place, pictures, (Time.get_ticks_msec() - began) / 1000.0, slow.slice(0, 8).map(func(f: float) -> String: return "%.0f" % f)])
		g.body.position = BY[place] + AT[place]; g._was_at = g.body.position; g.body.velocity = Vector3.ZERO
		var worst: Array[float] = []; var t := Time.get_ticks_usec()
		for k in 40: await process_frame; var n := Time.get_ticks_usec(); worst.append((n - t) / 1000.0); t = n
		worst.sort(); worst.reverse(); var read := before.filter(func(f: String) -> bool: return ResourceLoader.has_cached(f)); print("%-7s longest %5.0f ms, then %4.0f %4.0f; %d files read and kept" % [place, worst[0], worst[1], worst[2], read.size()])
		if OS.has_environment("LIST"): for f: String in read: print("    ", f)
	quit()
