extends "res://tests/deep_play.gd"
## The Kettle, played for real: in by the hatch, a hot slug against the inner door, and what the hatch has done meanwhile.
## AAD_SANDBOX=1 PART=look|door|chip|cold|coat|long|hew|aft|leaves|night|mate|side|round godot --path game -s tests/kettle_play.gd

func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; g.sim.armed = true; var part := OS.get_environment("PART")
	match part:
		"look": await _look()
		"door": await _door()
		"chip": await _chip()
		"cold": await _cold()
		"coat": await _coat()
		"long": await _long()
		"hew": await _hew()
		"aft": await _aft()
		"leaves": await _leaves()
		"night": await _night()
		"mate": await _mate()
		"gate": await _gate()
		"side": await _side()
		"round": await _round()
	check(_errors.count == 0, "no script or shader errors"); print("KETTLE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, y: float, z: float) -> Vector3: return MillKettle.AT + Vector3(x, y, z)
func ice(k: int) -> MillIce.Face: return g.sim.kettle.ice.faces[k]
## A slug, as it comes from the mould.
func slug(p: Vector3, hot := MillSteel.POURED) -> int:
	var one := MillSteel.part("slug", 0.42); one.ours = true; one.hot = hot; var n := g.sim.add_steel(MillSteel.whole([one]), p); g._embody(n); return n


## Each state of it, laid down by hand: what it is like to come on.
func _look() -> void:
	# News from there may come while nobody has been, and nothing of it stands yet.
	check(g.kettle.long_way == null, "nothing of her stands yet"); g.sim._say("thaws"); g.sim._say("hewn", {"at": at(0, 1, -30)}); g.sim._say("lastlock", {"cut": false}); g.sim._say("thrown"); await idle(0.4); check(_errors.count == 0, "and news of her harms nothing")
	await put(at(0, 0.05, 1.7)); await face(at(0, 1.2, 0)); await idle(1.0); _still("well"); g.sim.kettle.leaf[0] = 1.0; await idle(0.4); _still("hatch_open")
	await put(at(0.1, 0.05, -1.0)); await face(at(0, 1.2, -12)); await idle(0.6); _still("passage"); await put(at(0.2, 0.05, -9.4)); await face(at(0, 1.1, -12)); await idle(0.6); _still("door_found"); await put(at(0.35, 0.05, -10.9)); await face(at(-0.2, 1.3, -12)); await idle(0.4); _still("door_near")
	g.sim.kettle.leaf[0] = 0.0; var n := slug(at(0, 0.75, -11.55)); await put(at(0.7, 0.05, -9.6)); await face(at(-0.1, 1.0, -12)); await idle(0.8); _still("slug_set"); await idle(14.0); _still("slug_works"); await put(at(0.3, 0.05, -5.2)); await face(at(0, 1.1, -12)); await idle(0.3); _still("grains"); await idle(12.0)
	await put(at(0.7, 0.05, -9.6)); await face(at(-0.1, 1.0, -12)); await idle(0.4); _still("slug_later"); print("  door %.2f hatch %.2f steel %.0f K" % [g.sim.kettle.over(MillKettle.DOOR), g.sim.kettle.over(MillKettle.HATCH), MillSteel.hottest(g.sim.items[n].steel)])
	ice(MillKettle.HATCH).ice = 9.6; ice(MillKettle.HATCH).white = 1.0; await put(at(-0.1, 0.05, -5.0)); await face(at(0, 1.2, 0)); await idle(0.5); _still("behind"); await put(at(0.2, 0.05, -2.0)); await face(at(0, 1.2, 0)); await idle(0.4); _still("behind_near"); await put(at(0.35, 0.05, -1.0)); await face(at(-0.4, 1.4, 0)); await idle(0.4); _still("feathers")
	g.sim.kettle.leaf[1] = 1.0; await put(at(0, 0.05, -11.2)); await face(at(0.2, 1.2, -19)); await idle(0.6); _still("mess_door"); await put(at(1.6, 0.05, -13.4)); await face(at(-0.6, 1.2, -19)); await idle(0.4); _still("mess"); await put(at(0.6, 0.05, -17.9)); await face(at(-0.3, 1.5, -19.2)); await idle(0.4); _still("window"); await put(at(-1.0, 0.05, -17.6)); await face(at(0.5, 1.2, -12)); await idle(0.4); _still("mess_back")


## All of it by hand, from the well.
func _door() -> void:
	var k := g.sim.kettle; var n := slug(at(0.55, 0.6, 1.3)); await put(at(0.35, 0.05, 1.5)); await idle(1.0); print("  stands %s, feet %s" % [g.body.position - MillKettle.AT, g.floats.footed]); await _winds(14, func() -> bool: return k.leaf[0] >= 1.0, "the hatch goes aside")
	await _takes(n); await walk([at(0, 0.05, 0.6), at(0, 0.05, -3.0), at(0, 0.05, -10.4)]); await face(at(0, 0.8, -11.9)); await idle(2.0); key(KEY_W, true); var near := await _real(func() -> bool: return (g.things[n] as MillItem).position.z < at(0, 0, -11.55).z, 8.0); key(KEY_W, false); check(near and g.carrying == n, "the slug is brought up to the door: %d at %s, from %s" % [g.carrying, (g.things[n] as MillItem).position - MillKettle.AT, g.body.position - MillKettle.AT]); await idle(1.5); _still("held"); g._release(); await idle(0.3); print("  it lies %s" % ((g.things[n] as MillItem).position - MillKettle.AT))
	check(k.leaf[0] <= 0.0 or k.idle[0] > 0.0, "nobody holds the hatch"); await put(at(-0.75, 0.05, -10.4)); await face(MillLock.grip(16)); await idle(0.4); await tap(KEY_E); await idle(0.3); check(k.leaf[1] == 0.0, "frozen in, it does not turn: %s" % [g.hud.lines.map(func(l: Dictionary) -> String: return l.text)])
	var t := Time.get_ticks_msec(); var free := await _real(func() -> bool: return not k.shut(MillKettle.DOOR), 90.0); check(free, "the door is free in %.0f s: %.2f, hatch %.2f" % [(Time.get_ticks_msec() - t) / 1000.0, k.over(MillKettle.DOOR), k.over(MillKettle.HATCH)]); _still("free"); await _winds(16, func() -> bool: return k.leaf[1] >= 1.0, "and goes aside"); _still("aside")
	await walk([at(0, 0.05, -11.0), at(0, 0.05, -13.2)]); check(MillKettle.room_of(g.body.position) == 1, "through, into the mess: %s" % (g.body.position - MillKettle.AT)); await face(at(0.2, 1.3, -19)); await idle(0.4); _still("in_mess")
	# It does not close on what floats in it, and does as soon as that is gone.
	var s: MillItem = g.things[n]; var lies := func(to: Vector3) -> void: s.position = to; s.linear_velocity = Vector3.ZERO; s.angular_velocity = Vector3.ZERO
	var t2 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t2 < 14000: lies.call(at(0.1, 1.0, -11.9)); await physics_frame
	check(k.leaf[1] >= 1.0, "it does not close on the slug in it: %.2f" % k.leaf[1]); lies.call(at(0.3, 0.8, -8.5)); check(await _real(func() -> bool: return k.leaf[1] <= 0.0, 30.0), "and it comes to behind")
	await put(at(-0.35, 0.05, -13.4)); await _winds(17, func() -> bool: return k.leaf[1] >= 1.0, "it opens from here as well"); print("  hatch over %.2f, door over %.2f" % [k.over(MillKettle.HATCH), k.over(MillKettle.DOOR)])


## Shut in, and out again.
func _chip() -> void:
	var k := g.sim.kettle; ice(MillKettle.HATCH).ice = 9.6; await put(at(0.1, 0.05, -1.5)); await face(MillLock.grip(15)); await idle(0.5); await tap(KEY_E); await idle(0.3); check(k.leaf[0] == 0.0, "it will not turn"); await face(at(0.1, 1.2, 0)); await idle(0.3); _still("shut_in"); key(KEY_Q, true); var t := Time.get_ticks_msec(); await idle(6.0); _still("chips"); check(await _real(func() -> bool: return not k.shut(MillKettle.HATCH), 60.0), "chipped free by hand in %.0f s" % ((Time.get_ticks_msec() - t) / 1000.0)); key(KEY_Q, false); await idle(0.4); _still("chipped")
	await put(at(-0.35, 0.05, -1.2)); await _winds(15, func() -> bool: return k.leaf[0] >= 1.0, "and it opens"); await walk([at(0, 0.05, -0.9), at(0, 0.05, 1.4)]); check(g.body.position.z > at(0, 0, 0.5).z, "out: %s" % (g.body.position - MillKettle.AT)); _still("out")


## Cold, and what is worn against it.
func _cold() -> void:
	var c := g.sim.chill; g.sim.kettle.leaf[0] = 1.0; g.sim.kettle.idle[0] = -9999.0; await put(at(0.1, 0.05, -2.5)); await face(at(0, 1.2, -12)); await idle(2.0); check(c.warm < MillChill.FULL, "it cools from the first: %.1f" % c.warm)
	for warm: float in [283.0, 272.0, 255.0, 236.0]: c.warm = warm; await idle(3.0); _still("cold%d" % int(warm))
	var goes := func(warm: float) -> float: await put(at(0, 0.05, -2.5)); await face(at(0, 1.2, -12)); c.warm = warm; key(KEY_W, true); await idle(1.0); var was := g.body.position; await idle(1.0); key(KEY_W, false); await idle(0.5); return was.distance_to(g.body.position)
	var quick: float = await goes.call(289.0); var slow: float = await goes.call(232.0); check(slow < quick * 0.62 and slow > quick * 0.25, "cold, it drags: %.2f m and %.2f m" % [quick, slow]); check(g.hud.lines.any(func(l: Dictionary) -> bool: return "stiff" in l.text), "and it is told so")
	c.warm = MillChill.SEIZES + 0.05; check(await _real(func() -> bool: return g.body.position.distance_to(MillKettleRoom.WAKES) < 0.4, 20.0), "it stops, and comes to on the sill: %s" % (g.body.position - MillKettle.AT)); await idle(3.0); _still("woke"); check(await _real(func() -> bool: return c.warm == MillChill.FULL, 60.0), "and there it comes round")
	check(await _real(func() -> bool: return g.hud.frost < 0.01, 10.0), "with its eyes clear"); var n := g.sim.add(MillMap.COAT, at(0.1, 0.4, 0.55)); g._embody(n); await put(at(0.1, 0.05, 1.7)); await face((g.things[n] as MillItem).global_position); await idle(0.6); _still("coat"); check(g.look.get("item", -1) == n, "the coat is seen: %s" % [g.look.get("what", "")])
	await tap(KEY_E); await idle(0.4); _still("coat_on"); await idle(1.2); _still("coat_on2"); check(g.sim.wears(MillMap.COAT), "and put on"); var d := DroidModel.make("repair"); d.scale = Vector3.ONE * MillArms.SIZE; d.position = at(0, 0, -4.4); g.add_child(d); d.wake(true); DroidModel.coat(d, true); await put(at(0.2, 0.05, -2.2)); await face(at(0, 0.9, -4.4)); await idle(0.8); _still("coated")
	DroidModel.coat(d, false); await idle(0.3); _still("uncoated"); d.queue_free(); await put(at(0, 0.05, -6)); await idle(5.0); check(c.warm == MillChill.FULL, "in it, one does not cool: %.1f" % c.warm)


## Pictures only: ice on the eye, and what a coat is like from outside and from in it.
func _coat() -> void:
	var c := g.sim.chill; g.sim.kettle.leaf[0] = 1.0; g.sim.kettle.idle[0] = -9999.0; await put(at(0.1, 0.05, -2.5)); await face(at(0, 1.2, -12))
	for warm: float in [283.0, 262.0, 236.0]: c.warm = warm; await idle(3.0); _still("eye%d" % int(warm))
	g.sim.worn.append(MillMap.COAT); c.warm = MillChill.FULL; g._dress(); var d := DroidModel.make("repair"); d.scale = Vector3.ONE * MillArms.SIZE; d.position = at(0, 0, -4.4); g.add_child(d); d.wake(true); DroidModel.coat(d, true); await idle(3.0); await face(at(0, 0.9, -4.4)); await idle(0.6); _still("other")
	await put(at(0.35, 0.05, -3.2)); await face(at(-0.1, 0.75, -4.4)); await idle(0.6); _still("near"); d.queue_free(); await put(at(-0.75, 0.05, -10.4)); await face(MillLock.grip(16)); await idle(0.4); ice(MillKettle.DOOR).ice = 0.0; key(KEY_E, true); await idle(0.9); _still("winds"); key(KEY_E, false)
	var n := g.sim.add(MillMap.COAT, at(0.1, 0.4, -9.2)); g._embody(n); await put(at(0.1, 0.05, -8.1)); await face((g.things[n] as MillItem).global_position); await idle(0.6); _still("folded")
	# And off again where one is dressed: back aboard, by the list.
	give("pilot", "Canister"); g.sim.lever("pilot"); join("pilot", "printer"); await put(MillMap.place("printer", Vector3(0.0, 0.05, 3.3))); g._open_list(); await frames(3)
	var off: Array = range(g.hud.list.size()).filter(func(k: int) -> bool: return g.hud.list[k].get("off", "") == MillMap.COAT); check(off.size() == 1, "it can be asked for: %s" % [g.hud.list.map(func(l: Dictionary) -> String: return l.name)]); if off.is_empty(): return
	g.hud.picked = off[0]; await tap(KEY_ENTER); check(not g.sim.wears(MillMap.COAT) and g.hud.list.is_empty(), "off it comes"); var lies := g.sim.items.keys().filter(func(k: int) -> bool: return g.sim.items[k].kind == MillMap.COAT and g.things.has(k) and (g.things[k] as Node3D).global_position.distance_to(g.body.position) < 3.0); check(not lies.is_empty(), "and lies by the printer")


const MID := MillLongWay.MID
## Pictures of the long way: as it is found, near, with a way cut into it, and from the far end.
func _long() -> void:
	var f := g.sim.kettle.floe; g.sim.worn.append(MillMap.COAT); await put(at(1.8, 0.05, -14.2)); await face(at(3.6, 1.1, MID)); await idle(1.0); _still("mouth"); await put(at(3.2, 0.05, MID)); await face(at(14, 1.1, MID)); await idle(0.8); _still("found"); await put(at(9.5, 0.05, MID + 0.3)); await face(at(17, 1.0, MID)); await idle(0.6); _still("nearer"); await put(at(12.6, 0.05, MID + 0.2)); await face(at(17.6, 0.95, MID)); await idle(0.6); _still("near")
	await put(at(12.4, 0.05, MID + 0.5)); await face(at(14.1, 0.7, MID - 0.7)); await idle(0.4); _still("face"); f.worked = {MillFloe.number(Vector3i(0, 1, 1)): Vector2(0.35, 0), MillFloe.number(Vector3i(0, 1, 2)): Vector2(0.85, 0)}; await idle(0.3); _still("worked"); f.worked = {}
	for x in 4: for y in 3: f.full[MillFloe.number(Vector3i(x, y, 1))] = 0
	f.turns += 1; for k in 3: var n := g.sim.add(MillFloe.BLOCK, at(12.9 - k * 0.9, 0.7 + 0.3 * k, MID + 0.6 - 0.7 * (k % 2))); g._embody(n)
	await idle(0.5); await put(at(10.4, 0.05, MID + 0.1)); await face(at(15, 1.0, MID - 0.3)); await idle(0.6); _still("cut"); await put(at(15.6, 0.05, MID - 0.3)); await face(at(17.8, 1.1, MID)); await idle(0.6); _still("inside"); await put(at(29, 0.05, MID)); await face(at(21, 1.1, MID)); await idle(0.6); _still("behind"); g.lamp.visible = false; await idle(0.4); _still("behind_dark"); await face(at(33.9, 1.1, MID)); g.lamp.visible = true; await idle(0.4); _still("end")


## A block out, and out of the way, with the hands.
func _hew() -> void:
	var f := g.sim.kettle.floe; g.sim.worn.append(MillMap.COAT); await put(at(12.6, 0.05, MID - 0.3)); await face(at(14.0, 0.9, MID - 0.3)); await idle(0.5); var had := f.left(); var t := Time.get_ticks_msec(); key(KEY_Q, true); await idle(2.5); _still("works"); check(await _real(func() -> bool: return f.left() < had, 20.0), "a block comes away in %.1f s" % ((Time.get_ticks_msec() - t) / 1000.0)); key(KEY_Q, false); await idle(0.25); _still("away")
	var n: int = g.sim.items.keys().max(); check(g.sim.items[n].kind == MillFloe.BLOCK, "and is a thing"); await idle(1.2); check((g.things[n] as MillItem).position.distance_to(at(14.4, 0.9, MID - 0.3)) > 0.15, "on its way: %s" % ((g.things[n] as MillItem).position - MillKettle.AT)); await face((g.things[n] as MillItem).global_position); await idle(0.3); _still("block"); check(g.look.get("item", -1) == n, "seen: %s" % [g.look]); g._press(); await idle(0.8); check(g.carrying == n, "taken"); await face(at(3.0, 1.0, MID)); await idle(1.5); _still("carried")
	await walk([at(9.0, 0.05, MID), at(5.0, 0.05, MID), at(2.6, 0.05, MID)]); check(g.carrying == n and MillKettle.room_of(g.body.position) == 1, "back to the mess with it: %s" % (g.body.position - MillKettle.AT)); g._release(); await idle(0.5); _still("left")
	# The way a climber takes, laid down by hand but for the last of it.
	for x in 12: f.full[MillFloe.number(Vector3i(x, 1, 0))] = 0; f.full[MillFloe.number(Vector3i(x, 0, 0))] = 0
	f.turns += 1; await idle(0.3); check(f.through(1) and not f.through(3), "a way for a small one"); var z := MID - 0.90; await put(at(13.2, 0.05, z)); await walk([at(13.9, 0.05, z), at(16.0, 0.05, z)]); check(g.body.position.x < at(16.5, 0, 0).x, "a walker is stopped at the last of it"); print("  walker got to %s" % (g.body.position - MillKettle.AT))
	g.sim.flags.climber = true; g.sim.shape = "climber"; await put(at(13.0, 0.05, z)); g._be("climber"); await frames(20); await face(at(20, 0.3, z)); await idle(0.4); _still("small"); await walk([at(15.0, 0.05, z), at(18.0, 0.05, z), at(23.4, 0.05, z)]); check(g.body.position.x > at(22.0, 0, 0).x, "and a climber is through: %s" % (g.body.position - MillKettle.AT)); _still("through")


## Pictures of the after half as it is found.
func _aft() -> void:
	g.sim.worn.append(MillMap.COAT); await put(at(32.4, 0.05, MID)); await face(at(40, 1.3, MID)); await idle(1.5); _still("beds_door"); await put(at(35.2, 0.05, MID)); await face(at(46, 1.2, MID)); await idle(0.6); _still("beds"); await put(at(37.0, 0.05, MID + 0.7)); await face(at(39.6, 1.2, MID - 2.8)); await idle(0.4); _still("slings"); await put(at(40.4, 0.05, MID)); await face(at(39.6, 1.3, MID + 3.0)); await idle(0.4); _still("sling_near")
	await put(at(45.9, 0.05, MID)); await face(at(52, 1.2, MID)); await idle(0.5); _still("plant_door"); await put(at(51.4, 0.05, MID + 1.2)); await face(at(49.0, 1.1, -19.6)); await idle(0.4); _still("plant"); await put(at(52.0, 0.05, -18.1)); await face(at(51.9, 1.3, -19.6)); await idle(0.4); _still("taps"); await put(at(50.0, 0.05, MID)); await face(at(46.9, 1.1, MID - 1.7)); await idle(0.4); _still("small_slings"); await face(at(46.9, 1.1, MID + 1.6)); await idle(0.4); _still("berths"); await put(at(50.6, 0.05, MID)); await face(at(54, 1.6, MID)); await idle(0.4); _still("gate")
	g.sim.kettle.aft.gate = 1.0; await put(at(53.4, 0.05, MID)); await face(at(70, 1.0, MID)); await idle(0.6); _still("hold_door"); await put(at(55.3, 0.05, MID + 3)); await face(at(90, 0.0, MID - 3)); await idle(0.6); _still("hold"); await put(at(59.0, 0.05, -23.6)); await face(at(62.5, 1.4, -24.6)); await idle(0.4); _still("port"); await put(at(56.6, 0.05, -23.6)); await face(at(90, 2.4, -23.0)); await idle(0.4); _still("walk"); await put(at(72.0, 0.05, -9.6)); await face(at(75.5, 3.6, -24.6)); await idle(0.4); _still("banks")


## The leaves wound out, and what is seen of it.
func _leaves() -> void:
	var a := g.sim.kettle.aft; g.sim.worn.append(MillMap.COAT); await put(at(51.9, 0.05, -18.3)); await face(MillAftRoom.grip(0)); await idle(1.0); check(g.look.get("what", "") == "tap" and g.look.get("tap", -1) == 0, "the tap is seen: %s" % [g.look]); await tap(KEY_E); await idle(0.9); check(a.ways[0] and not a.ways[1], "and turned"); _still("tap_turned"); await tap(KEY_E); await idle(0.4); check(not a.ways[0], "and back"); await tap(KEY_E); await idle(0.4)
	await put(at(52.6, 0.05, -17.62)); await _winds(18, func() -> bool: return a.gate >= 1.0, "the gate is wound aside"); await walk([at(52.4, 0.05, MID), at(55.3, 0.05, MID)]); check(MillKettle.room_of(g.body.position) == 5, "and through it: %s" % (g.body.position - MillKettle.AT)); await walk([at(55.3, 0.05, -23.4), at(61.8, 0.05, -23.4)]); check(g.body.position.x > at(61.0, 0, 0).x, "along the walk: %s" % (g.body.position - MillKettle.AT))
	await face(at(61.5, 1.62, -24.6)); await idle(0.5); _still("port_shut"); await put(at(63.0, 0.05, -23.3)); await face(MillLock.grip(19)); await idle(0.4); check(g.look.get("wheel", -1) == 19, "its wheel is seen: %s" % [g.look]); key(KEY_E, true); await _real(func() -> bool: return a.leaves[0] > 0.45, 15.0); await face(at(61.6, 1.62, -24.6)); _still("half"); key(KEY_E, false); await put(at(63.0, 0.05, -23.3)); await _winds(19, func() -> bool: return a.leaves[0] >= 1.0, "a leaf is out")
	await put(at(61.2, 0.05, -23.2)); await face(at(61.5, 1.5, -24.6)); await idle(0.6); _still("port_open"); await put(at(60.7, 0.05, -23.9)); await face(at(64.0, 0.2, -36.0)); await idle(0.4); _still("leaf"); a.leaves.fill(1.0); await idle(0.4); _still("leaves"); await put(at(70.0, 0.05, -9.6)); await face(at(80, 1.0, -24.6)); await idle(0.4); _still("hold_open")
	for kg: float in [900.0, 9000.0, 30000.0]: ice(MillKettle.PLATES).ice = kg; await idle(0.3); _still("ice%d" % int(kg))
	await put(at(57.4, 0.05, -23.0)); await face(at(61.5, 4.0, -24.0)); await idle(0.4); _still("slabs"); ice(MillKettle.BEDS).ice = 3000.0; await put(at(36.2, 0.05, MID)); await face(at(42, 1.2, MID - 2)); await idle(0.4); _still("beds_cased")


## Asleep in a sling, with everything set as it should be.
func _night() -> void:
	var k := g.sim.kettle; k.aft.ways = [true, false]; k.aft.gate = 1.0; k.aft.leaves.fill(1.0); await put(at(48.6, 0.05, -15.42)); await face(MillSleep.stall(2) * MillDream.EYE); await idle(1.0); check(g.look.get("what", "") == "stall" and g.look.get("stall", -1) == 2, "the sling is seen: %s" % [g.look]); await tap(KEY_E); await idle(0.8); check(g.dream.lying() and g.sim.sleep.lies[0] == 2, "and lain down in"); _still("lies"); print("  %s" % [g.dream.aim()])
	for n in 6: if g.sim.sleep.span < MillSleep.TILL: await tap(KEY_W); await idle(0.15)
	check(g.sim.sleep.span == MillSleep.TILL, "until her ways are dry: %s" % [g.dream.aim()]); _still("until"); await tap(KEY_E); await idle(0.2); check(g.sim.sleep.asleep, "and asleep"); var t := Time.get_ticks_msec(); var seen := 0; var up := false
	while g.sim.sleep.asleep and Time.get_ticks_msec() - t < 200000:
		await process_frame
		if g.dream.shut < 0.05 and g.dream._phase == "opens" and not up: up = true; seen += 1; await idle(0.8); _still("opens%d" % seen); print("  day %d after %.0f s: blocks %d, plates %.0f" % [g.sim.sleep.gone, (Time.get_ticks_msec() - t) / 1000.0, k.floe.left(), ice(MillKettle.PLATES).ice])
		if g.dream._phase != "opens": up = false
	check(k.fellow.does(g.sim) == MillFellow.DONE, "and somebody is waiting"); check(k.dry(), "her ways are dry after %.0f days, in %.0f s: %s" % [g.sim.sleep.gone, (Time.get_ticks_msec() - t) / 1000.0, g.sim.sleep.why]); await idle(1.5); _still("woken"); g.yaw = g.dream.faces() - 0.0; await idle(1.0); await tap(KEY_SPACE); await idle(0.8); check(not g.dream.lying() and g.body.position.distance_to(at(48.6, 0, -15.42)) < 0.5, "up again: %s" % (g.body.position - MillKettle.AT)); await put(at(33.2, 0.05, MID)); await face(at(4, 1.1, MID)); await idle(0.6); _still("dry_way")


## The one in the ice, let out by hand.
func _mate() -> void:
	var k := g.sim.kettle; var f := k.fellow; g.sim.worn.append(MillMap.COAT)
	for x in 5: for y in 3: for z in [1, 2]: k.floe.full[MillFloe.number(Vector3i(x, y, z))] = 0
	k.floe.full[MillFloe.number(Vector3i(5, 1, 1))] = 0; k.floe.full[MillFloe.number(Vector3i(5, 1, 2))] = 0; k.floe.full[MillFloe.number(Vector3i(5, 0, 1))] = 0; k.floe.full[MillFloe.number(Vector3i(5, 0, 2))] = 0; k.floe.turns += 1; await put(at(15.4, 0.05, MID)); await face(at(18, 0.9, MID)); await idle(1.0); _still("held"); check(not f.free, "still held")
	for x in [5, 6]: for y in 3: for z in [1, 2]: k.floe.full[MillFloe.number(Vector3i(x, y, z))] = 0
	k.floe.turns += 1; await idle(0.6); check(f.free, "free"); _still("free"); await idle(1.4); _still("looks"); await put(at(13.0, 0.05, MID + 0.5)); await face(at(16, 0.9, MID)); await idle(3.0); _still("walks"); print("  at %.1f, way %.0f, block %d" % [f.x, f.way, f.at]); check(await _real(func() -> bool: return f.at >= 0, 40.0), "and finds something to scrape: block %d" % f.at)
	await put(at(f.x + f.way * -2.2, 0.05, MID + 0.4)); await face(at(f.x, 0.8, MID)); await idle(0.7); _still("scrapes"); await idle(0.9); _still("scrapes2")


## The ship lies beside her, with everything she needs to put somebody across.
func _beside() -> void:
	var s := g.sim; s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.flags.cold = true; s.flags.board = true; s.flags.sailed = true; s.belt.off = s.voyage.rocks()
	await _late(); _plant(); _burning(); s.on.intake = true; s.power.solve(s); await idle(0.8); check(s.intake.pull(s) > 0.3, "the throat pulls: %.2f" % s.intake.pull(s))


## Over to her with something heavy, and home again.
func _side() -> void:
	var s := g.sim; await _beside(); await put(Vector3(24.4, 0.05, 44.0)); await face(MillKettle.PLACE + Vector3(0, 0, 40)); await idle(1.2); _still("seen"); await face(MillKettle.PLACE); await idle(0.5); _still("hatch"); g.camera.fov = 22.0; await frames(3); _still("glass"); g.camera.fov = 75.0; check("Cross" in key_look(), "she offers to take one over: %s" % [key_look()])
	g.sim.worn.append(MillMap.COAT); g._dress(); var n := s.add(MillFloe.BLOCK, Vector3(25.4, 1.0, 44.0)); g._embody(n); await idle(0.5); await _takes(n); await face(MillKettle.PLACE); await idle(0.4); await tap(KEY_E); check(g.floats.over.on == MillOver.OUT, "off it goes, with 200 kg: %s" % [key_look()]); var t := Time.get_ticks_msec(); var next := 0
	while g.floats.over.on != MillOver.NOT and Time.get_ticks_msec() - t < 90000:
		await process_frame; var o := g.floats.over; if o.on == MillOver.NOT: break
		if o.age > 4.0 + next * 5.0: await face(MillKettle.PLACE + Vector3(0, 1.0, 0)); _still("over%d" % next); next += 1
	await frames(3); _still("there"); print("  took %.0f s, at %s" % [(Time.get_ticks_msec() - t) / 1000.0, g.body.position - MillKettle.AT]); check(g.body.position.distance_to(MillKettle.AT + MillKettle.PORCH) < 1.0, "put down before the hatch"); check(s.flags.has("kettle"), "and is told of"); check(g.carrying == n and (g.things[n] as MillItem).position.distance_to(g.body.position) < 3.0, "with what it carried")
	await idle(1.2); check(g.body.position.distance_to(MillKettle.AT + MillKettle.PORCH) < 1.5 and g.body.velocity.length() < 0.5, "and stays there: %s, %s" % [g.body.position - MillKettle.AT, g.body.velocity]); await face(at(0, 1.3, 0)); await idle(0.6); _still("porch"); await face(at(3.2, 1.3, 1.0)); await idle(1.2); check(g._on_sun == 1.0 and g.lamp.light_energy < MillGame.LAMP * 0.2, "with the sun on what it looks at, its lamp is turned down: %.2f, %.2f" % [g._on_sun, g.lamp.light_energy]); g._release(); await idle(0.4); await face(MillKettle.inward(Vector3(-24, -10, 100))); await idle(0.6); _still("ship")
	check("Cross" in key_look(), "and may go home: %s" % [key_look()]); await tap(KEY_E); await frames(2); check(g.floats.over.on == MillOver.HOME, "it does"); check(g.body.position.distance_to(MillKettle.outward(MillKettle.AT + MillKettle.PORCH)) < 4.0, "and is where the ship sees it"); _still("leaves"); t = Time.get_ticks_msec(); await idle(12.0); _still("back"); check(await _real(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 75.0), "home in %.0f s" % ((Time.get_ticks_msec() - t) / 1000.0)); await idle(1.5); check(g._on_sun == 0.0, "and indoors it is up again"); await idle(1.0); check(g.body.position.distance_to(g.floats.stood) < 3.0, "on the ship again: %s" % g.body.position)


## Over to the Turnstile from the ship, which lies beside it, and home.
func _gate() -> void:
	var s := g.sim; await _beside(); s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; s.flags.gate = true; await put(Vector3(24.4, 0.05, 24.0)); await face(MillGate.PLACE + MillGate.LIE * MillRing.MIDDLE); await idle(1.5); _still("gate_seen"); await face(MillGate.PLACE); await idle(0.5); _still("gate_house"); check("Cross" in key_look(), "she offers to take one over: %s" % [key_look()]); await tap(KEY_E); check(g.floats.over.on == MillOver.OUT, "off it goes"); await idle(25.0); await face(MillGate.PLACE + MillGate.LIE * Vector3(0, 30, 120)); _still("gate_way")
	check(await _real(func() -> bool: return g.floats.over.on == MillOver.NOT, 90.0), "there"); await idle(1.5); print("  at ", g.body.position - MillGate.AT); check(MillGate.within(g.body.position) and g.body.position.distance_to(MillGate.AT + MillGate.PORCH) < 2.0, "before its door"); await face(MillGate.AT + Vector3(0, 1.2, 0)); await idle(0.6); _still("gate_porch"); await face(MillGate.AT + MillGate.LIE.inverse() * (Vector3(0, 0, 100) - MillGate.PLACE)); await idle(0.6); _still("gate_ship")
	check("Cross" in key_look(), "and may go home: %s" % [key_look()]); await tap(KEY_E); await frames(2); check(g.floats.over.on == MillOver.HOME, "it does"); check(await _real(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 75.0), "home"); await idle(1.0); check(g.body.position.distance_to(g.floats.stood) < 3.0, "on the ship again: %s" % g.body.position)


## All round the outside of her.
func _round() -> void:
	var s := g.sim; await _beside(); g.sim.worn.append(MillMap.COAT); s.flags.kettle = true
	for e: Array in [["front", Vector3(3, 2, 15), Vector3(0, 1.3, 0)], ["long", Vector3(-8, 9, 12), Vector3(60, 0, -12)], ["trunk", Vector3(20, 6, -8), Vector3(34, 1, -16)], ["tanks", Vector3(4, -9, 0), Vector3(20, -4, -16)], ["waist", Vector3(40, 9, -8), Vector3(52, 5, -17)], ["side", Vector3(70, 6, 14), Vector3(84, 0, -8)], ["neck", Vector3(104, 9, 8), Vector3(124, 1, -16)], ["tent", Vector3(150, 16, 14), Vector3(134, 2, -16)], ["stern", Vector3(-30, 9, 12), Vector3(-38, 1, -10)], ["whole", Vector3(20, 20, 49), Vector3(50, 0, -16)], ["seam", Vector3(4.6, 2.2, 3.2), Vector3(2.2, 2.8, 1.2)]]:
		var b := g.body; var c: Vector3 = MillKettle.AT + e[1]; g.floats.jets.gas = MillJets.FULL; b.position = c - Vector3(0, MillGame.EYE, 0); b.velocity = Vector3.ZERO; g._was_at = b.position; await frames(4); await face(MillKettle.AT + e[2]); await idle(0.35); b.position = c - Vector3(0, MillGame.EYE, 0); b.velocity = Vector3.ZERO; await frames(3); _still(e[0])
	s.kettle.aft.leaves.fill(1.0); await idle(0.3); var p := at(70, 14, 16); g.body.position = p; g.body.velocity = Vector3.ZERO; await face(at(82, 0, -8)); await idle(0.2); _still("leaves_out")
	await put(at(80, 9.7, -16)); await idle(1.0); check(g.floats.footed, "feet hold to her back: %s" % (g.body.position - MillKettle.AT)); await face(at(125, 4, -16)); await idle(0.4); _still("back_of"); await walk([at(86, 9.7, -16)]); check(g.body.position.distance_to(at(86, 9.65, -16)) < 0.6, "and one can walk there: %s" % (g.body.position - MillKettle.AT))


func _real(is_so: Callable, secs: float) -> bool:
	# As many seconds of the game as of the clock: a slow machine winds no wheel faster.
	var t := Time.get_ticks_msec(); var hers := g.sim.time; var gone := 0.0
	while gone < secs or (g.sim.time - hers < secs and gone < secs * 10.0):
		if is_so.call(): return true
		await process_frame; gone = (Time.get_ticks_msec() - t) / 1000.0
	return is_so.call()


## Hands on a wheel until it is done.
func _winds(k: int, done: Callable, what: String) -> void:
	await face(MillLock.grip(k)); await idle(0.4); check(g.look.get("what", "") == "wheel" and g.look.get("wheel", -1) == k, "wheel %d is seen: %s" % [k, g.look.get("what", "")]); key(KEY_E, true); var so := await _real(done, 15.0); _still("wheel%d" % k); key(KEY_E, false); check(so, what); await idle(0.2)


func _takes(n: int) -> void:
	await face((g.things[n] as MillItem).global_position); await idle(0.4); check(g.look.get("item", -1) == n, "the slug is seen: %s" % [g.look.get("what", "")]); g._press(); await idle(0.6); check(g.carrying == n, "and taken")
