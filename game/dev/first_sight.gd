extends SceneTree
## What the first arrival at each place out there costs: the longest single picture, in milliseconds, and how many files were read for it, by
## name with LIST=1. It needs no window, though the card's own share does not show without one.
## Places that are built ahead (mill/mill_ahead.gd) are given the time for it, and the longest pictures of that are told too; SOON=1: no time at all.
## FLY=1 goes over as anybody does, with the place before one all the way, and tells the longest pictures of that: with a window it is the truest.
## AAD_SANDBOX=1 AAD_QUALITY=0|1|2 [LIST=1] [SOON=1] [FLY=1] godot --headless --path game -s dev/first_sight.gd
const AT := {"yards": Vector3(-5, 0, 0), "cold": Vector3(-9, 1, 0), "bright": MillParasol.PORCH, "gate": MillGate.PORCH}
## Where one sets off from, out on the deck.
const DECK := Vector3(33.0, 1.2, 60.0)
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
		g.sim.voyage.bound = place; g.rock.sails(); var slow: Array[float] = []; var began := Time.get_ticks_msec(); var pictures := 0; var ago := Time.get_ticks_usec()
		while not OS.has_environment("SOON") and Time.get_ticks_msec() - began < 40000 and (pictures < 3 or not g.ahead.idle()): await process_frame; pictures += 1; var now := Time.get_ticks_usec(); slow.append((now - ago) / 1000.0); ago = now
		# She comes there, as at the end of a voyage: the rock that lies there has been worked out on the way.
		if not OS.has_environment("SOON"): while g.rock._next >= 0: await process_frame
		g.sim.voyage.here = place; g.sim.voyage.tells(g.sim.belt); ago = Time.get_ticks_usec(); for k in 5: await process_frame; var now := Time.get_ticks_usec(); slow.append((now - ago) / 1000.0); ago = now
		print("%-7s she arrives: %s" % [place, slow.slice(-5).map(func(f: float) -> String: return "%.0f" % f)])
		slow.sort(); slow.reverse(); if not slow.is_empty(): print("%-7s ahead of time: %d pictures, %.1f s, the longest %s" % [place, pictures, (Time.get_ticks_msec() - began) / 1000.0, slow.slice(0, 8).map(func(f: float) -> String: return "%.0f" % f)])
		if OS.has_environment("FLY"): await _fly(place); continue
		g.body.position = BY[place] + AT[place]; g._was_at = g.body.position; g.body.velocity = Vector3.ZERO
		var worst: Array[float] = []; var t := Time.get_ticks_usec()
		for k in 40: await process_frame; var n := Time.get_ticks_usec(); worst.append((n - t) / 1000.0); t = n
		worst.sort(); worst.reverse(); var read := before.filter(func(f: String) -> bool: return ResourceLoader.has_cached(f)); print("%-7s longest %5.0f ms, then %4.0f %4.0f; %d files read and kept" % [place, worst[0], worst[1], worst[2], read.size()])
		if OS.has_environment("LIST"): for f: String in read: print("    ", f)
	quit()


## Over from the deck, looking there: how long the longest pictures were, and how far on the way.
func _fly(place: String) -> void:
	var f := g.floats; var to: Vector3 = f.FAR_SIDE[place]; g.moved_to(DECK, Basis.IDENTITY); var d := to - DECK; g.yaw = atan2(-d.x, -d.z); g.pitch = atan2(d.y, Vector2(d.x, d.z).length())
	for k in 60: await process_frame
	f.over.out(g.sim.turn, DECK, Vector3.ZERO, MillBerth.of(place)); f.jets.brought = MillJets.OVER; f.footed = false; var all: Array = []; var began := Time.get_ticks_msec(); var ago := Time.get_ticks_usec(); var there := 0
	while there < 120 and Time.get_ticks_msec() - began < 90000:
		await process_frame; var now := Time.get_ticks_usec(); all.append([(now - ago) / 1000.0, (Time.get_ticks_msec() - began) / 1000.0]); ago = now; there += int(f.over.on == MillOver.NOT)
	var mean: float = all.reduce(func(sum: float, a: Array) -> float: return sum + a[0], 0.0) / all.size(); all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	print("%-7s flown to in %.0f s, %.1f ms a picture, the longest %s, at %s" % [place, (Time.get_ticks_msec() - began) / 1000.0, mean, all.slice(0, 6).map(func(a: Array) -> String: return "%.0f ms after %.1f s" % a), g.body.position.snapped(Vector3.ONE)])
