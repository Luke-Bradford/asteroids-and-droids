extends SceneTree
## Plays the mill hall with real key presses and clicks, through real walls and real weight.
## AAD_SANDBOX=1 PART=n godot --path game -s tests/mill_play.gd   for n = 1 to 5, side by side
## if wanted: each starts from about where the one before ends.

class ErrorCounter extends Logger:
	var count := 0
	func _log_error(_f: String, _file: String, _line: int, code: String, why: String, _n: bool, type: int, trace: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT or type == ERROR_TYPE_SHADER: count += 1; print("  error: ", code, " ", why, " ", trace[0].format() if trace.size() else "")
		else: print("  engine: ", code, " ", why, " ", trace[0].format() if trace.size() else "")

var g: MillGame
var _errors := ErrorCounter.new()
var _failed := 0

func check(ok: bool, what: String) -> bool:
	print("%s %s" % ["ok  " if ok else "FAIL", what])
	if not ok: _failed += 1; _still("fail%d" % _failed)
	return ok
func _still(name: String) -> void:
	if OS.has_environment("SHOTS"): root.get_texture().get_image().save_png("%s/play%s-%s.png" % [OS.get_environment("SHOTS"), OS.get_environment("PART"), name])

## Every key held, and since when. Another window opening takes the keyboard from this one, and the engine lets go of all that was held:
## what has been down for a while is pressed again, or whoever is walking would stop dead.
var _held := {}
func _press_again() -> void:
	await process_frame
	for code: Key in _held: if Time.get_ticks_msec() - int(_held[code]) > 250 and not Input.is_physical_key_pressed(code): _send(code, true)


func key(code: Key, down: bool) -> void:
	if not root.focus_exited.is_connected(_press_again): root.focus_exited.connect(_press_again)
	if down: _held[code] = Time.get_ticks_msec()
	else: _held.erase(code)
	_send(code, down)


func _send(code: Key, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = code; e.keycode = code; e.pressed = down; Input.parse_input_event(e)
func frames(n: int) -> void: for k in n: await process_frame
func tap(code: Key) -> void: key(code, true); await frames(3); key(code, false); await frames(3)
func button(down: bool) -> void: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; Input.parse_input_event(e)
## Down for one frame and no more: held for a quarter of a second it is no click, and three frames can take that long while other windows open.
func click() -> void: button(true); await frames(1); button(false); await frames(6)
func until(what: Callable, seconds: float) -> bool:
	var t := g.sim.time
	while g.sim.time - t < seconds:
		if what.call(): return true
		await process_frame
	return what.call()
func idle(seconds: float) -> void: await until(func() -> bool: return false, seconds)

func face(p: Vector3) -> void: var d := p - g.camera.position; g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4); await frames(5)
## Walk to a place; held up, sidestep as a person would.
func steer(p: Vector3, close := 0.5, seconds := 14.0) -> bool:
	var t := g.sim.time; var best := INF; var since := t; var side := KEY_A; key(KEY_W, true)
	while Vector2(g.body.position.x - p.x, g.body.position.z - p.z).length() > close:
		g.yaw = atan2(-(p.x - g.body.position.x), -(p.z - g.body.position.z)); await process_frame; var left := Vector2(g.body.position.x - p.x, g.body.position.z - p.z).length()
		if left < best - 0.05: best = left; since = g.sim.time
		elif g.sim.time - since > 0.7: key(side, true); await idle(0.5); key(side, false); side = KEY_D if side == KEY_A else KEY_A; since = g.sim.time; best = INF
		if g.sim.time - t > seconds: key(KEY_W, false); print("  stuck at ", g.body.position.snapped(Vector3.ONE * 0.01), " going to ", p); return false
	key(KEY_W, false); await frames(4); return true
func walk(points: Array) -> bool:
	for p: Vector3 in points: if not await steer(p, 0.45 if p == points.back() else 0.7): return false
	return true

## The words at the side for what is looked at, without those that are always there: the aim until it has been found, and a knock for whoever else is aboard.
func _words() -> Array: return g.hud.keys.filter(func(w: Array) -> bool: return w[1] not in ["Aim", "Knock"])

func near_item(kind: String) -> int:
	var best := -1
	for id: int in g.things: if g.sim.items[id].kind == kind and g.sim.items[id].where == "world" and absf(g.things[id].position.y - g.body.position.y) < 2.5 and (best < 0 or g.things[id].position.distance_to(g.body.position) < g.things[best].position.distance_to(g.body.position)): best = id
	return best
func take(id: int) -> bool:
	var t: MillItem = g.things[id]; var p := t.to_global(t.center_of_mass); if g.body.position.distance_to(p) > 1.9: await steer(p, 1.35)
	for k in 4:
		await face(t.to_global(t.center_of_mass)); if g.look.get("item", -1) == id: await click(); if g.carrying == id: return true
	print("  sees ", g.look, " not ", g.sim.items[id].kind, " at ", t.position); return false
func port(id: String, n: int, go := true) -> bool:
	var t := MillMap.port(id, n); var stand := t.origin + t.basis.z * 1.25; if go and Vector2(stand.x - g.body.position.x, stand.z - g.body.position.z).length() > 0.5: await steer(stand, 0.45)
	for k in 5: await face(t.origin + t.basis.z * 0.05); if g.look.get("what", "") == "port" and g.look.machine == id and g.look.port == n: return true
	print("  sees ", g.look, " from ", g.body.position, ", not ", id, " ", n); return false
func machine(id: String, spot: Vector3, stand: Vector3) -> bool:
	await steer(MillMap.place(id, stand), 0.4)
	for k in 5: await face(MillMap.place(id, spot)); if g.look.get("machine", "") == id: return true
	print("  sees ", g.look, " not ", id); return false

func put(at: Vector3) -> void: g.body.position = at; g._was_at = at; g.body.velocity = Vector3.ZERO; await frames(10)
func join(a: String, b: String) -> void: var c := g.sim.new_cable("power", 15.0); g.sim.plug(c, 0, a, g.sim.free_port(a)); g.sim.plug(c, 1, b, g.sim.free_port(b)); g._string(c)
func give(id: String, kind: String) -> void:
	# Fitted first: a thing made and thrown away in one frame upsets the engine.
	var n := g.sim.add(kind, Vector3.ZERO); g.sim.fit(id, n); g._embody(n)

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); var t := Time.get_ticks_msec()
	if part in ["", "1"]: await _one()
	if part in ["", "2"]: await _two(part != "")
	if part in ["", "5"]: await _five(part != "")
	if part in ["", "3"]: await _three(part != "")
	if part in ["", "4"]: await _four(part != "")
	check(_errors.count == 0, "no script or shader errors"); check(g.body.position.y > -0.5, "still in the world"); print("MILL PLAYED part %s, %d failed, in %d s" % [part, _failed, (Time.get_ticks_msec() - t) / 1000.0]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)

## Light, the stair, the pilot.
func _one() -> void:
	var r: MillRope = g.ropes[0]; await steer(r.plugs[1].position, 1.0); await face(r.plugs[1].position); check(g.look.get("what", "") == "plug", "the loose end is in view"); check(_words() == [["LMB", "Take"]], "one word and its key: %s" % [g.hud.keys]); _still("prompt"); await click(); check(g.holding == [0, 1], "and in hand")
	check(await port("balcony", 0), "the panel's socket is in view"); check(_words() == [["LMB", "Plug"], ["F", "Wind"]], "over the socket a click plugs it: %s" % [g.hud.keys]); await click(); check(g.holding.is_empty() and g.sim.working("balcony"), "light on the balcony"); await idle(0.5); check(r.strain() < 1.05, "the cable is not stretched: %.2f" % r.strain()); check(g.view.hall.groups.bank0.on, "lamps lit")
	# The rubbish in the stairhead has weight: shift it.
	for kind: String in ["JunkCase", "JunkPanel", "JunkBeam", "JunkRack", "JunkChair"]:
		var id := near_item(kind)
		if check(await take(id), "pick up the " + kind): await steer(Vector3(-9.5, 8, 3.6), 0.6, 8.0); await face(Vector3(-4.5, 9.6, 3.2)); await tap(KEY_SPACE); check(g.carrying < 0, "and throw it"); await idle(0.4)
	var c := near_item("Canister"); check(await take(c), "take the canister"); check(await walk([Vector3(-14, 8, 3.6), Vector3(-14, 8, 5.4), Vector3(-14, 0, 12.0), Vector3(-14, 0, 14.6)]), "down the stair with it"); check(g.body.position.y < 0.3 and g.carrying == c, "on the floor, still carrying: %.1f" % g.body.position.y)
	check(await walk([Vector3(-9.2, 0, 16.2)]), "across to the pilot"); check(await machine("pilot", Vector3(0.70, 1.15, -0.45), Vector3(0.7, 0, 1.0)), "the pilot"); await tap(KEY_E); check(g.sim.fuel_in(0) == c or g.sim.fuel_in(1) == c, "canister in its mouth"); g.settings.controls.bind("use", KEY_R); await frames(4); check(_words() == [["R", "On"]], "a changed key shows its new name: %s" % [g.hud.keys]); await tap(KEY_E); check(g.sim.gives("pilot") == 0.0, "the old key does nothing"); await tap(KEY_R); check(g.sim.gives("pilot") == 12.0, "the new one lights the pilot"); g.settings.controls.reset()
	# Walking: even down the stair, and even with something loose shoved along in front.
	await put(Vector3(-14.0, 8.05, 6.4)); g.yaw = PI; var slow := await _pace(1.6); check(slow[0] < 0.12 and slow[1] > 2.0, "the stair is an even walk: %.0f%% uneven at %.1f m/s" % [slow[0] * 100.0, slow[1]])
	await put(Vector3(-9.0, 0.05, 24.0)); var n := g.sim.add("JunkCase", Vector3(-9.0, 0.4, 25.6)); g._embody(n); await idle(0.8); g.yaw = PI; slow = await _pace(1.8); check(slow[2] < 4 and g.things[n].position.distance_to(Vector3(-9.0, 0, 25.6)) > 0.6, "a loose case is shoved along without stopping: %d ticks stood still, it went %.1f m" % [slow[2], g.things[n].position.distance_to(Vector3(-9.0, 0, 25.6))])

## Walk ahead: [how uneven, how fast, ticks stood still], once up to speed.
func _pace(seconds: float) -> Array:
	key(KEY_W, true); for k in 30: await physics_frame
	var was := g.body.position; var all: Array[float] = []; var stood := 0
	for k in int(seconds * 60.0): await physics_frame; var v := g.body.position.distance_to(was) * 60.0; was = g.body.position; all.append(v); stood += int(v < 0.4)
	key(KEY_W, false); var mean: float = all.reduce(func(a: float, b: float) -> float: return a + b) / all.size(); var dev := 0.0; for v in all: dev += (v - mean) ** 2
	await frames(6); return [sqrt(dev / all.size()) / mean, mean, stood]

## Cable, grinder, printer, fuse, hall lights.
func _two(fresh: bool) -> void:
	if fresh: g.sim.plug(0, 1, "balcony", 0); give("pilot", "Canister"); g.sim.lever("pilot"); await put(Vector3(-8.0, 0.05, 14.0))
	var coil := near_item("CableCoil"); check(await take(coil), "a coil of cable"); check(await port("pilot", 0), "the pilot's socket"); await tap(KEY_E); check(g.holding.size() == 2, "one end in, the other in hand"); await idle(0.6)
	check(await walk([Vector3(-10.4, 0, 21.0)]), "walk it over"); check(await port("grinder", 0), "the grinder's socket"); await tap(KEY_E); check(g.sim.live("grinder"), "the grinder has power"); await idle(1.0); var c: int = g.holding[0] if g.holding.size() else g.ropes.keys().back(); check((g.ropes[c] as MillRope).strain() < 1.08, "slack left in it")
	check(await machine("grinder", Vector3(2.94, 0.98, 2.9), Vector3(2.94, 0, 4.3)), "its switch"); await tap(KEY_E); check(g.sim.working("grinder"), "it turns"); check(absf(g.sim.flow[c]) > 5.9, "and the cable shows 6 kW")
	for kind: String in ["JunkCoil", "JunkMotor", "JunkCase"]:
		var id := near_item(kind); if g.things[id].position.y > 3.0: continue
		if not check(await take(id), "pick up " + kind): continue
		check(await walk([Vector3(-10.0, 0, 24.4), Vector3(-13.6, 0, 25.6)]), "to the side of the plates"); await face(Vector3(-13.8, 0.9, 28.0)); await idle(0.6); await tap(KEY_SPACE); check(await until(func() -> bool: return g.view.bays[0].waiting.has(id), 2.0), kind + " lies on the plates"); await walk([Vector3(-10.0, 0, 24.4)])
	check(await until(func() -> bool: return g.sim.store.copper >= 3 and g.sim.store.resin >= 2, 30.0), "they slide in and are taken apart: %s, left lying: %s" % [g.sim.store, g.view.bays[0].waiting.map(func(n: int) -> Array: return [g.sim.items[n].kind, g.view.bays[0]._along(g.things[n]).snappedf(0.01), g.things[n].linear_velocity.length(), g.sim.pace("grinder")])]); _still("lean")
	# Too heavy to lift: drag it on by one end, and it waits its turn behind what is there.
	var crate := -1
	for id: int in g.things: if g.sim.items[id].kind == "Crate" and g.things[id].position.distance_to(Vector3(-12.6, 0, 21.4)) < 1.5: crate = id
	check(crate >= 0, "a crate by the mouth"); await walk([Vector3(-10.6, 0, 22.4)]); await steer(g.things[crate].position, 1.35); await face(g.things[crate].to_global(g.things[crate].center_of_mass + Vector3(0, 0.2, 0))); await click(); check(g.carrying == crate and g._tow != null, "take hold of it"); var stood: Vector3 = g.things[crate].position; _still("tow")
	key(KEY_S, true); await idle(1.5); key(KEY_S, false); check(g.things[crate].position.distance_to(stood) > 0.5, "it comes along: %.2f m" % g.things[crate].position.distance_to(stood)); check(_lowest(g.things[crate]) < 0.12, "on the floor, not in the air: %.2f" % _lowest(g.things[crate]))
	await steer(Vector3(-8.4, 0, 28.0), 0.5, 20.0); await steer(Vector3(-12.5, 0, 28.0), 0.5, 20.0); check(await until(func() -> bool: return g.view.bays[0].waiting.has(crate), 1.0), "on to the plates: %s" % g.things[crate].position); if g.carrying >= 0: await click()
	var metal: int = g.sim.store.metal; await walk([Vector3(-9.5, 0, 28.0), Vector3(-11.9, 0, 24.4)]); check(await until(func() -> bool: return g.sim.items[crate].where == "gone", 25.0), "it goes in whole"); check(g.sim.store.metal == metal + 4, "for all its metal"); _still("crate")
	# The cutter: scrap comes apart where it lies, a shut bin breaks open, what works is left alone.
	var box := g.sim.add("JunkCase", g.body.position + Vector3(1.6, 0.5, -1.2)); g._embody(box); await idle(0.8); await steer(g.things[box].position, 1.6); await face(g.things[box].to_global(g.things[box].center_of_mass)); var resin: int = g.sim.store.resin; key(KEY_Q, true); check(await until(func() -> bool: return g.sim.items[box].where == "gone", 4.0), "Q cuts up a case"); key(KEY_Q, false); check(g.sim.store.resin == resin + 1, "for half of what is in it: %d" % (g.sim.store.resin - resin))
	var can := near_item("Canister"); await steer(g.things[can].position, 1.6); await face(g.things[can].to_global(g.things[can].center_of_mass)); key(KEY_Q, true); await idle(1.6); key(KEY_Q, false); check(g.sim.items[can].where == "world" and not g.hud.lines.is_empty(), "but not a full canister, and it says why"); await frames(4); check(_words() == [["LMB", "Take"]], "and only offers to take it: %s" % [g.hud.keys])
	check(g.sim.store.copper >= 2 and g.sim.store.resin >= 1, "enough for a fuse: " + str(g.sim.store)); await idle(1.0); _still("enough")

## Printer, fuse, hall lights.
func _five(fresh: bool) -> void:
	if fresh: g.sim.plug(0, 1, "balcony", 0); give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "grinder"); g.sim.flags.ground = true; g.sim.store.copper = 3; g.sim.store.resin = 3; await put(Vector3(-9.8, 0.05, 17.4))
	var second := -1
	for id: int in g.things: if g.sim.items[id].kind == "CableCoil" and g.things[id].position.distance_to(Vector3(-15.9, 0, 33.0)) < 1.5: second = id
	check(second >= 0, "a coil by the printer"); check(await walk([Vector3(-9.6, 0, 20.0), Vector3(-9.6, 0, 30.0), Vector3(-14.4, 0, 33.0)]), "past the mouth to the printer"); check(await take(second), "another coil"); check(await port("printer", 0), "the printer's socket"); await tap(KEY_E); check(await walk([Vector3(-14.4, 0, 33.0)]), "back to the mouth"); check(await port("grinder", 1), "the grinder's other socket"); await tap(KEY_E); check(g.sim.live("printer"), "the printer has power")
	check(await walk([Vector3(-10.4, 0, 30.0), Vector3(-13.4, 0, 34.0)]) and await machine("printer", Vector3(1.52, 1.0, 2.12), Vector3(1.0, 0, 3.4)), "at the printer"); await tap(KEY_E); check(not g.hud.list.is_empty() and g.hud.list[0].kind == "PartFuse", "it offers the fuse first"); await frames(6); _still("list"); await tap(KEY_1); check(g.sim.printing == "PartFuse", "and makes it"); check(await until(func() -> bool: return g.sim.in_place("tray_out") >= 0, 8.0), "done")
	await frames(4); var fuse := g.sim.in_place("tray_out"); check(await take(fuse), "take it out"); await tap(KEY_F); check(g.sim.items[fuse].where == "tray0", "on my back"); check(await walk([Vector3(-12.6, 0, 37.4), Vector3(-12.8, 0, 42.4)]), "to the hall lights"); check(await machine("hall", Vector3(-0.17, 1.0, 0.25), Vector3(0, 0, 1.5)), "their panel"); await tap(KEY_E); check(g.sim.lacks("hall") == "", "the fuse is in"); join("printer", "hall"); await idle(0.3); await tap(KEY_E); check(await until(func() -> bool: return g.view.hall.groups.bank11.on, 9.0), "the hall lights up to the far end"); _still("lit")

func _lit() -> void:
	g.sim.plug(0, 1, "balcony", 0); give("pilot", "Canister"); give("pilot", "Canister"); g.sim.lever("pilot"); give("hall", "PartFuse"); join("pilot", "printer"); join("printer", "hall"); g.sim.lever("hall"); join("pilot", "coolant"); join("hall", "post1"); join("post1", "drive")

## Take hold of a grip and walk it to where it should be, by the button or by a key. The body stays where it is, once it has come to rest from
## walking up: what `_drew` says is how far it has moved, and which of the three went wrong.
var _drew := ""
func _draw(k: int, to: float, by: Key) -> bool:
	await until(func() -> bool: return g.body.velocity.length() < 0.005, 2.0); var stood := g.body.position; var out := g.sim.valves[k] < to; var way := KEY_S if out else KEY_W
	if by == KEY_NONE: button(true)
	else: key(by, true)
	await frames(4); check(g.grasp == k, "in hand"); key(way, true); await until(func() -> bool: return g.sim.valves[k] >= to - 0.05 if out else g.sim.valves[k] <= to + 0.05, 6.0); key(way, false)
	if by == KEY_NONE: button(false)
	else: key(by, false)
	await until(func() -> bool: return g.grasp == -1, 1.0); var off := g.body.position.distance_to(stood); _drew = "grip at %.2f, %s, body moved %.3f" % [g.sim.valves[k], "let go" if g.grasp == -1 else "still held", off]
	return g.grasp == -1 and absf(g.sim.valves[k] - to) < 0.25 and off < 0.1

## The three faults and the mill.
func _three(fresh: bool) -> void:
	if fresh: _lit(); await put(Vector3(6.5, 0.05, 19.0))
	var w := g.sim.add("Grip", g.body.position + Vector3(1.0, 0.4, 0.6)); g._embody(w); check(await take(w), "the missing grip"); check(await machine("coolant", Vector3(-1.0, 0.95, 0.0), Vector3(-1.0, 0, 1.5)), "two empty holes"); await tap(KEY_E); check(g.sim.lacks("coolant") == "", "fits"); await face(MillMap.place("coolant", Vector3(-1.86, 0.78, 0.12))); await tap(KEY_E); check(g.sim.pumping(), "the pump runs"); await idle(1.0); check(g.view.spray.emitting, "the split line sprays"); _still("spray")
	for v: Array in [[2, 0.0], [1, 2.0], [0, 4.0]]:
		await steer(MillMap.place("coolant", Vector3(-1.0 + v[0], 0, 1.5)), 0.35); for k in 5: if g.look.get("valve", -1) != v[0]: await face(g.view.windows.bar_at(v[0]))
		check(g.look.get("valve", -1) == v[0], "grip %d" % v[0]); check(await _draw(v[0], v[1], KEY_E if v[0] == 1 else KEY_NONE), "slid to %.1f: %s" % [v[1], _drew])
	check(await until(func() -> bool: return g.sim.cool(), 6.0), "both frosts at their marks"); _still("frost")
	check(await walk([Vector3(0.0, 0, 21.4)]), "to the wreck")
	for k: int in [0, 1, 4, 2, 3]:
		await _cut_piece("car1", k)
	check(g.sim.clear("car1"), "the sled is in pieces"); await idle(0.5); var half := near_item("SledLeft"); check(await take(half), "drag half of it"); await steer(g.body.position + Vector3(0, 0, -3.0), 0.5, 6.0); check(g.things[half].position.z < 24.0, "off it comes"); if g.carrying >= 0: await click()
	check(g.carrying < 0, "and down")
	await put(MillMap.place("drive", Vector3(0.4, 0.05, 3.2))); var relay := g.sim.add("PartRelay", Vector3.ZERO); g._embody(relay); g.sim.stow(relay); g._stand(relay); check(await machine("drive", Vector3(0.3, 1.5, 0.35), Vector3(0.0, 0, 1.6)), "the drive"); await tap(KEY_E); check(g.sim.lacks("drive") == "", "relay fitted from my back")
	# Wrong way round first: that must teach, not punish.
	for p: Array in [[1, 1], [2, 0], [3, 2]]: await _lead(p[0], p[1])
	check(g.sim.phase() == -1, "leads crossed"); await machine("drive", Vector3(0.0, 1.3, 0.35), Vector3(0.0, 0, 1.6)); await tap(KEY_E); check(g.sim.on.drive, "it tries"); check(await until(func() -> bool: return not g.sim.on.drive, 9.0), "turns backward and stops itself")
	for p: Array in [[1, -1], [2, 1], [1, 0]]: await _lead(p[0], p[1])
	check(g.sim.phase() == 1, "leads right"); await machine("drive", Vector3(0.0, 1.3, 0.35), Vector3(0.0, 0, 1.6)); await tap(KEY_E); check(await until(func() -> bool: return g.sim.flags.has("mill"), 16.0), "the mill turns"); check(g.sim.live("post3"), "and feeds the bus"); _still("mill")

## Cut one piece away. What is already off may lie over it, so go round to the next side.
func _cut_piece(car: String, k: int) -> void:
	for side in 4:
		if g.view.cars[car][k] == null: return
		# Look straight at it. Off with whatever lies on it, or round to where it shows.
		if side > 0: var hid: Node3D = g.view.cars[car][k]; await face(hid.to_global((hid.get_child(0) as MeshInstance3D).mesh.get_aabb().get_center()))
		var over: int = g.look.get("item", -1)
		if side > 0 and over >= 0 and str(g.sim.items[over].kind).begins_with("Sled"):
			await click(); var back := g.body.position - (g.view.cars[car][k] as Node3D).global_position; back.y = 0.0; await steer(g.body.position + back.normalized() * 2.2, 0.4, 5.0)
			if g.carrying >= 0: await click()
			await steer((g.view.cars[car][k] as Node3D).global_position, 2.1, 5.0); await _cut_from_here(car, k)
		elif side > 0: var b: Node3D = g.view.cars[car][k]; var from := g.body.position - b.global_position; from.y = 0.0; await steer(b.global_position + from.normalized().rotated(Vector3.UP, PI / 2) * 2.1, 0.5, 4.0)
		await _cut_from_here(car, k)
func _cut_from_here(car: String, k: int) -> void:
	var b: StaticBody3D = g.view.cars[car][k]; if b == null: return
	var box := (b.get_child(0) as MeshInstance3D).mesh.get_aabb(); var middle := b.to_global(box.get_center()); var out := g.body.position - middle; out.y = 0.0; await steer(middle + out.normalized() * 1.9, 0.4, 5.0)
	for spot: Vector3 in [Vector3.ZERO, Vector3(0, 0, 0.45), Vector3(0, 0, -0.45), Vector3(0, 0.3, 0.7), Vector3(0, 0.3, -0.7), Vector3(0.4, 0, 0.3), Vector3(-0.4, 0, -0.3), Vector3(0.9, 0, 0.35), Vector3(-0.9, 0, -0.35)]:
		await face(b.to_global(box.get_center() + spot))
		if g.look.get("what", "") == "piece" and g.look.wreck == car: var n: int = g.look.piece; button(true); await until(func() -> bool: return not g.sim.attached(car, n), 2.4); button(false); await frames(4)
		if g.view.cars[car][k] == null: return

func _lead(cable: int, slot: int) -> void:
	var e: Dictionary = g.sim.cables[cable].ends[1]
	if e.machine == "ring":
		if e.port == slot: return
		await port("ring", e.port); await click()
	else: var p: Vector3 = (g.ropes[cable] as MillRope).plugs[1].position; await steer(p, 1.1); await face((g.ropes[cable] as MillRope).plugs[1].position); await click()
	# Something may have rolled in the way: anybody would step round it and try once more.
	if g.holding != [cable, 1] and e.machine != "ring": var p: Vector3 = (g.ropes[cable] as MillRope).plugs[1].position; await steer(p + Vector3(1.3, 0, 0.6), 0.4); await face((g.ropes[cable] as MillRope).plugs[1].position); await click()
	if g.holding != [cable, 1]: check(false, "lead %d in hand: at %s, sees %s, plug at %s" % [cable, g.body.position, g.look, (g.ropes[cable] as MillRope).plugs[1].position]); return
	if slot < 0: await steer(MillMap.RING_AT * Vector3(1, 0, 1) + Vector3(0.8, 0, 2.4), 0.4); await click(); return
	await port("ring", slot); await click(); check(g.sim.cables[cable].ends[1].machine == "ring" and g.sim.cables[cable].ends[1].port == slot, "lead %d in %d" % [cable, slot])

## The far door, the lock, the garden; H-4; saving.
func _four(fresh: bool) -> void:
	if fresh:
		_lit(); give("coolant", "Grip"); give("drive", "PartRelay"); g.sim.valves = [4.0, 2.0, 0.0]; g.sim.lever("coolant")
		for k in 5: g.sim.cuts.car1[k] = 9.0; g.view.cut_away("car1", k)
		for k in 3: g.sim.unplug(1 + k, 1)
		for k in 3: g.sim.plug(1 + k, 1, "ring", k)
		for k in 80: g.sim.step(0.1)
		check(g.sim.lever("drive") == "", "mill started"); for k in 160: g.sim.step(0.1)
		await put(Vector3(-9.6, 0.05, 84.0))
	check(await take(near_item("CableCoil")), "cable by the last post"); check(await port("post3", 0), "the post"); await tap(KEY_E); check(await walk([Vector3(-9.6, 0, 90.4)]) and await port("blast", 0), "the door's panel"); await tap(KEY_E); check(g.sim.live("blast"), "has power")
	check(await walk([Vector3(-3.0, 0, 91.0), Vector3(1.0, 0, 90.4)]), "to the sled on the run"); for k: int in [0, 1, 4, 2, 3]: await _cut_piece("car2", k)
	check(g.sim.clear("car2"), "cut away"); check(await walk([Vector3(-4.0, 0, 90.4), Vector3(-9.4, 0, 91.4)]) and await machine("blast", Vector3(0.1, 1.2, 0.25), Vector3(0, 0, 1.5)), "back to the panel"); await tap(KEY_E); check(await until(func() -> bool: return g.sim.flags.has("open"), 18.0), "the door opens"); _still("door")
	check(await walk([Vector3(-3.0, 0, 92.0), Vector3(-1.0, 0, 97.0), Vector3(1.4, 0, 102.6)]), "through it"); check(await take(near_item("CableCoil")), "cable in the lock"); check(await port("post4", 0), "post 4"); await tap(KEY_E); check(await walk([Vector3(0, 0, 104.6), Vector3(0, 0, 106.0)]), "to the crew's door"); await idle(1.2); check(await walk([Vector3(0, 0, 110.4)]), "it lets me in"); check(await port("commons", 0), "the commons panel"); await tap(KEY_E); check(g.sim.working("commons"), "light in the garden"); await idle(0.6); _still("garden")
	check(await walk([Vector3(-1.0, 0, 118.0), Vector3(-4.6, 0, 125.0), Vector3(-3.3, 0, 130.6)]), "to the tree"); await face(g.view.shoot.global_position + Vector3(0, 0.15, 0)); check(await until(func() -> bool: return g.sim.flags.has("shoot"), 3.0), "something is growing"); await idle(1.0); _still("shoot")
	g.save(); var text := JSON.stringify(g.sim.save()); var t := MillSim.new_game(); check(t.restore(JSON.parse_string(text)) and t.flags.has("shoot") and t.items.size() > 20, "the game saves and loads (%d KB)" % (text.length() / 1024))


## H-4 with nothing left on it, however that came about: it fills its bed, and tips it out before the mouth.
func _freed() -> void:
	await put(Vector3(-6.0, 0.05, 50.0)); check(g.look.get("machine", "") != "hauler" and not g.hauler.awake, "H-4 lies still")
	for t in g.yard.lengths(): g.sim.items[t.id].where = "gone"; g._forget(t.id)
	check(await until(func() -> bool: return g.hauler.awake, 13.0), "nothing on it, and it is up"); if not g.sim.live("grinder"): join("pilot", "grinder")
	if not g.sim.on.grinder: g.sim.lever("grinder")
	Engine.time_scale = 3.0; var most := [0]; var gone := g.sim.items.values().filter(func(i: Dictionary) -> bool: return i.where == "gone").size()
	check(await until(func() -> bool: return g.hauler.state == "load" and g.hauler._toss > 0.55, 60.0), "over its shoulder"); await _watch("toss", Vector3(-3.4, 2.0, -2.4)); await _watch("toss2", Vector3(3.0, 2.6, 1.8))
	check(await until(func() -> bool: most[0] = maxi(most[0], g.hauler.bed.size()); return g.hauler.state == "tip" and g.hauler._tilt > 0.6, 120.0), "a load on its bed, and up it goes: %d" % most[0]); check(most[0] >= 2, "more than one at a time"); await _watch("tip", Vector3(-2.8, 2.6, 1.6))
	# A piece is over the gate once it has slid its own length and a little, so a short one never slides far.
	var had := g.hauler.bed.size(); var last := g.hauler.bed[0].half * 2.0 as float if had > 0 else 0.0
	check(await until(func() -> bool: return g.hauler._slid > 0.12 or g.hauler.bed.size() < had, 30.0), "the load slides: the last piece is %.2f m long" % last); await _watch("slide", Vector3(-3.0, 2.2, 2.4))
	check(await until(func() -> bool: return g.sim.items.values().filter(func(i: Dictionary) -> bool: return i.where == "gone").size() > gone, 40.0), "the ship has some of it: %s at %s, tilt %.2f, slid %.2f, works %s, tripped %s, eats %d, tipped %s, on the plates %s" % [g.hauler.state, g.hauler.position, g.hauler._tilt, g.hauler._slid, [g.sim.on.grinder, g.sim.live("grinder"), g.sim.pace("grinder")], g.sim.tripped, g.view.bays[0].eating, g.view.bays[0].tipped, g.view.bays[0].waiting.map(func(n: int) -> Array: return [g.sim.items[n].kind, g.view.bays[0]._along(g.things[n]).snappedf(0.01), g.things[n].linear_velocity.length(), g.things[n].carried])]); Engine.time_scale = 1.0


## A picture of H-4 from a place beside it, with the clock stopped.
func _watch(name: String, from: Vector3) -> void:
	var c := Camera3D.new(); root.add_child(c); c.fov = 62; var was := Engine.time_scale; Engine.time_scale = 0.02; c.look_at_from_position(g.hauler.to_global(from), g.hauler.to_global(Vector3(0, 1.1, 0.2))); c.current = true; await frames(8); _still(name); g.camera.current = true; Engine.time_scale = was; c.queue_free(); await frames(2)


## How high the lowest corner of a thing is. A crate dragged by one end tips, so its middle says nothing.
func _lowest(it: MillItem) -> float:
	var box: AABB = it.model.mesh.get_aabb(); var low := INF
	for i in 8: low = minf(low, it.model.to_global(box.get_endpoint(i)).y)
	return low
