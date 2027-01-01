extends "res://tests/mill_play.gd"
## Two hoops and some stones in the mill hall, played for real.
## AAD_SANDBOX=1 PART=stone|walk|lift|fall|handed|house|ring godot --path game -s tests/sleeve_play.gd

const A := Vector3(3.6, 0.72, 121.0)
const B := Vector3(-3.6, 0.72, 127.0)


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; var part := OS.get_environment("PART"); if part != "house": await _set_up()
	match part:
		"stone": await _stone()
		"walk": await _walk()
		"lift": await _lift()
		"fall": await _fall()
		"handed": await _handed()
		"house": await _house()
		"ring": await _ring()
	check(_errors.count == 0, "no script or shader errors"); print("SLEEVE PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func put(p: Vector3) -> void: g.body.position = p; g._was_at = p; g.body.velocity = Vector3.ZERO; g._eye = INF; await frames(6)
func s() -> MillSleeve: return g.sim.sleeve
func hoop(k: int) -> MillItem: return g.things[s().ids[k]]
## One facing down the hall and the other across it, both on their feet.
func _set_up() -> void:
	preload("res://dev/crew_stills.gd").power(g); g.sim.open = 1.0; await put(Vector3(0, 0.05, 121)); await idle(3.0)
	for k in 2: s().ids[k] = g.sim.add(MillSleeve.KIND, [A, B][k], [180.0, 90.0][k]); g._embody(s().ids[k]); s().set_[k] = true; hoop(k).position.y = 0.67
	await idle(1.0)
func stone(p: Vector3, what := "Rubble") -> int: var n := g.sim.add(what, p); g._embody(n); return n


func _stone() -> void:
	print("  the hoops stand at ", hoop(0).position, " and ", hoop(1).position); check(hoop(0).basis.y.y > 0.98, "they stand by themselves"); await put(A + Vector3(0.9, -0.6, -2.4)); await face(A); await idle(4.0); _still("in")
	var n := stone(A + Vector3(0.2, 0, -1.6)); await idle(0.4); await face(g.things[n].position); await idle(0.3); await click(); await idle(0.5); check(g.carrying == n, "a stone in hand"); await put(A + Vector3(0, -0.6, -2.6)); await face(A); await idle(0.5); _still("held")
	key(KEY_W, true); var ok := await until(func() -> bool: return g.sim.items[n].where == MillSleeve.IN, 3.0); key(KEY_W, false); check(ok, "pushed in"); check(g.carrying < 0 and s().bears[0] == 30.0, "out of the hands, and on the hoop: %s" % [s().bears]); _still("gone"); await put(A + Vector3(-1.6, -0.6, -1.6)); await face(B)
	check(await until(func() -> bool: return g.sim.items[n].where == "world", 4.0), "and out"); await idle(0.1); _still("out"); await idle(1.0); var t: MillItem = g.things[n]; check(t.position.distance_to(B) < 4.0, "by the other: %s" % t.position); check(s().bears[0] == 30.0 and s().bears[1] == -30.0, "in balance they are not: %s" % [s().bears]); await face(t.position); await idle(0.4); _still("lies"); print("  hoops at ", hoop(0).position, hoop(1).position)
	# Back again by itself, thrown.
	t.stand(Transform3D(Basis.IDENTITY, B + hoop(1).basis.z * 1.2)); t.loose(); t.linear_velocity = -hoop(1).basis.z * 4.0 + Vector3(0, 1.0, 0); ok = await until(func() -> bool: return g.sim.items[n].where == MillSleeve.IN, 2.0); check(ok, "thrown in at that one: %s" % t.position); await idle(3.6); check(s().bears[0] == 0.0 and s().bears[1] == 0.0 and t.position.distance_to(A) < 5.0, "and all is even: %s" % t.position)
	# From behind it is shut.
	t.stand(Transform3D(Basis.IDENTITY, A - hoop(0).basis.z * 1.2)); t.loose(); t.linear_velocity = hoop(0).basis.z * 2.0; await idle(1.0); check(g.sim.items[n].where == "world", "its back is shut")


func _walk() -> void:
	await put(A + Vector3(0, -0.6, -3.0)); await face(A); await idle(4.0); _still("self"); key(KEY_W, true); var ok := await until(func() -> bool: return g.sleeves.inside(), 3.0); key(KEY_W, false); check(ok, "in: %s" % g.body.position); await idle(1.0); _still("way1"); await idle(1.3); _still("way2"); check(await until(func() -> bool: return not g.sleeves.inside(), 3.0), "out"); await idle(0.4); _still("there"); check(g.body.position.distance_to(B) < 3.0, "at the other: %s" % g.body.position)
	await idle(1.0); await face(B); _still("back"); key(KEY_W, true); await idle(1.5); key(KEY_W, false); check(not g.sleeves.inside(), "it is too narrow to go back"); await put(Vector3(B.x, 0.05, B.z) + hoop(1).basis.z * 1.2 + Vector3(0, 0, 2.0)); var n := stone(B + hoop(1).basis.z * 0.9, "Stone60"); g.things[n].linear_velocity = -hoop(1).basis.z * 3.0; await idle(0.6); check(g.sim.items[n].where == MillSleeve.IN, "a stone first"); await put(Vector3(B.x, 0.05, B.z) + hoop(1).basis.z * 2.4); await face(B); key(KEY_W, true); ok = await until(func() -> bool: return g.sleeves.inside(), 3.0); key(KEY_W, false); check(ok, "and then oneself"); await until(func() -> bool: return not g.sleeves.inside() and g.body.position.distance_to(A) < 3.5, 12.0); check(g.body.position.distance_to(A) < 3.5, "home: %s" % g.body.position)


func _lift() -> void:
	for k in 4: var n := stone(A + hoop(0).basis.z * 0.9 + Vector3(0, 0.1, 0), "Stone60"); g.things[n].linear_velocity = -hoop(0).basis.z * 4.0; await idle(0.6); check(g.sim.items[n].where == MillSleeve.IN, "stone %d is in" % k)
	await put(B + Vector3(3.0, -0.6, 2.0)); await face(B); await idle(1.0); _still("before"); await idle(4.0); print("  weighs ", s().weighs(1), " ", s().bears, " ", s().coming, " at ", hoop(1).position); for id: int in g.things: if g.sim.items[id].where == MillSleeve.IN or g.things[id].position.distance_to(hoop(1).position) < 4.0: print("   ", g.sim.items[id].kind, " ", g.sim.items[id].where, " ", g.things[id].position, " ", g.sim.weight(id))
	_still("rises"); check(s().weighs(1) < -200.0, "lighter than nothing"); check(hoop(1).position.y < 0.7, "but it was set down, and holds: %s" % hoop(1).position)
	# Taken hold of, it takes one with it.
	await put(Vector3(B.x, 0.05, B.z) - hoop(1).basis.z * 1.5); await face(hoop(1).position); await idle(0.3); await click(); await idle(0.1); check(g.carrying == s().ids[1], "in hand: %s" % [g.look]); var was := g.body.position.y; await idle(2.0); print("  ", was, " to ", g.body.position.y); _still("up"); print("  hoop ", hoop(1).position); check(g.body.position.y > was + 1.5, "and up one goes: %.1f" % g.body.position.y)
	# Let go of up there it is gone to the roof, and one comes down.
	await click(); await idle(3.0); print("  the hoop is at ", hoop(1).position, " one is at ", g.body.position); _still("roof"); check(hoop(1).position.y > 5.0 and g.body.position.y < 0.3, "it went up and one came down")


## Somebody stands close before the hoop a stone comes out of. It falls at their feet, and does not go straight back in off their shins.
func _handed() -> void:
	for d: float in [0.7, 0.85, 1.0, 1.2]:
		for v: float in [2.0, 3.0, 4.0]:
			await put(Vector3(A.x, 0.05, A.z) + hoop(0).basis.z * d); await face(A); s().bears.fill(0.0); var n := stone(B + hoop(1).basis.z * 0.9, "Stone40"); g.things[n].linear_velocity = -hoop(1).basis.z * v + Vector3(0, 0.8, 0)
			check(await until(func() -> bool: return g.sim.items[n].where == MillSleeve.IN, 3.0), "in, at %.1f" % v); await idle(8.0); check(g.sim.items[n].where == "world" and g.things[n].position.distance_to(A) < 3.0 and s().bears[1] == 40.0, "handed to one %.2f m off, at %.1f: %s %s %s" % [d, v, g.sim.items[n].where, g.things[n].position, s().bears]); g.sim.items[n].where = "gone"; g.things[n].queue_free(); g.things.erase(n); g.sim.items.erase(n)


## Flat on the floor, and on a wall: out of the one at the speed one fell into the other.
func _fall() -> void:
	hoop(0).stand(Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(A.x, 0.142, A.z))); await idle(0.3); await put(A + Vector3(0, 5.0, 0)); g.pitch = -1.2; var ok := await until(func() -> bool: return g.sleeves.inside(), 3.0); check(ok, "fallen in"); await until(func() -> bool: return not g.sleeves.inside(), 5.0); var out := Vector2(g.body.velocity.x, g.body.velocity.z).length(); await idle(0.1); _still("shot"); print("  out at ", out); check(out > 5.0, "as fast as one went in"); await idle(1.0); print("  lands ", g.body.position)
	# Taken up and let go of, with nothing owed: it drops, and holds where it lands.
	s().bears.fill(0.0)
	await put(Vector3(B.x, 0.05, B.z) - hoop(1).basis.z * 1.5); await face(hoop(1).position); await idle(0.3); await click(); await idle(0.4); check(g.carrying == s().ids[1] and not s().set_[1], "off its feet: %s" % [g.look]); _still("carried"); await click(); await idle(2.5); check(s().set_[1], "and where it lands it holds: %s" % hoop(1).position); _still("landed")
	# Face to face, with oneself between: in the one ahead is seen one's own back, as it was.
	hoop(0).stand(Transform3D(Basis(Vector3.UP, PI), Vector3(0.6, 0.67, 124.0))); hoop(1).stand(Transform3D(Basis.IDENTITY, Vector3(0.6, 0.67, 118.4))); s().set_ = [true, true]; await put(Vector3(0.6, 0.05, 121.2)); await face(hoop(0).position); await idle(4.0); _still("me"); key(KEY_D, true); await idle(0.4); key(KEY_D, false); await idle(1.5); _still("behind")


## The weigh house, from its lock to the window: through the bars by a hoop, the bolt, and up to the gallery on the other hoop.
func _house() -> void:
	var at := MillGate.AT; await put(MillGate.WAKES); await idle(2.0); check(s().there(), "two hoops"); await face(at + Vector3(0, 2.5, 2)); await idle(3.5); _still("arrives"); await put(at + Vector3(-2.2, 0.05, -4.2)); await face(hoop(0).position); await idle(3.6); _still("hoop"); await face(at + Vector3(6, 0.8, -4)); await idle(0.4); _still("stones")
	await face(hoop(0).position); key(KEY_W, true); var ok := await until(func() -> bool: return g.sleeves.inside(), 3.0); key(KEY_W, false); check(ok, "in at the near one"); await until(func() -> bool: return not g.sleeves.inside(), 5.0); await idle(0.5); check(g.body.position.z - at.z > MillGate.BARS, "behind the bars: %s" % (g.body.position - at)); _still("pen")
	await face(at + MillGate.BOLT); check(await steer(at + Vector3(-5.2, 0, 6.6), 0.35), "to the bolt"); await face(at + MillGate.BOLT); await idle(0.3); _still("bolt"); check(g.look.get("what", "") == "bolt", "the bolt: %s" % [g.look]); await tap(KEY_E); check(await until(func() -> bool: return g.sim.gate.open >= 1.0, 6.0), "the gate runs aside")
	# The far hoop is lighter by the one who came through it. It is taken out by the gate, and there is little enough falling on the way.
	await put(hoop(1).position - Vector3(0, 0.62, 0) + hoop(1).basis.z * 1.5); await face(hoop(1).position); await idle(0.3); await click(); await idle(0.3); check(g.carrying == s().ids[1], "the far hoop: %s" % [g.look]); print("  together ", MillMap.SHAPES.walker.weighs + s().weighs(1), " kg, ", g.sleeves.bears_up())
	await steer(at + Vector3(4.0, 0, 4.4), 0.4); check(await steer(at + Vector3(4.0, 0, 0.0), 0.4), "out with it by the gate: %s" % (g.body.position - at)); _still("gate"); check(await steer(at + Vector3(2.0, 0, -0.6), 0.4), "to below the gallery's edge"); g.yaw = PI; g.pitch = -0.55; await idle(0.8); print("  held ", hoop(1).position - at, hoop(1).basis.y); await click(); await idle(0.6); print("  hoop ", hoop(1).position - at, " set ", s().set_[1]); check(s().set_[1], "held to the floor it stays down"); _still("set")
	# On this side, stones into the near one: it takes little more, for whoever came through weighs on it already.
	var own := hoop(1); await put(at + Vector3(-2.2, 0.05, -4.4)); var into := 0
	for id: int in g.sim.items.keys():
		if g.sim.items[id].kind != "Stone40" or g.things[id].position.z - at.z > 0.0 or into >= 2: continue
		await put(at + Vector3(4.6, 0.05, g.things[id].position.z - at.z)); await face(g.things[id].position); await idle(0.3); await click(); await idle(0.4); if not check(g.carrying == id, "a stone in hand: %s" % [g.look]): continue
		await steer(at + Vector3(0.5, 0, -5.4), 0.6); await steer(at + Vector3(-2.2, 0, -4.4), 0.3); await face(hoop(0).position); await idle(0.4); key(KEY_W, true); ok = await until(func() -> bool: return g.sim.items[id].where == MillSleeve.IN, 4.0); key(KEY_W, false); check(ok, "and in"); into += 1
	await idle(3.6); check(s().weighs(1) < -190.0, "two stones lighter: %s" % s().weighs(1)); print("  at ", own.position - at); _still("light")
	# Up.
	await steer(at + Vector3(2.0, 0, -3.4), 0.4); await steer(hoop(1).position + Vector3(0, 0, -1.5), 0.3); await face(hoop(1).position); await idle(0.4); await click(); await idle(0.2); check(g.carrying == s().ids[1], "hold of it: %s" % [g.look]); await face(at + Vector3(2.0, 6.0, 6.0)); check(await until(func() -> bool: return g.body.position.y - at.y > MillGate.GALLERY + 1.2, 12.0), "and up: %.1f" % (g.body.position.y - at.y)); _still("up"); key(KEY_W, true); ok = await until(func() -> bool: return g.body.position.z - at.z > MillGate.BARS + 1.0, 6.0); key(KEY_W, false); check(ok, "over the rail: %s" % (g.body.position - at)); await click(); await idle(1.5); check(absf(g.body.position.y - at.y - MillGate.GALLERY) < 0.2, "and down on the gallery: %s" % (g.body.position - at)); await face(at + Vector3(0, 7, 12)); await idle(0.4); _still("window")


# --- the ring ---------------------------------------------------------------------------------------

func _at(p: Vector3) -> Vector3: return MillGate.AT + p
## Out by the door, down the wire to the walk, and what there is to see there. The bar is leaned on.
func _ring() -> void:
	var r := g.sim.gate.ring; await put(MillGate.WAKES); await idle(2.0); await face(_at(Vector3(0, 1.2, -12))); _still("door"); await put(_at(Vector3(-3.0, 0.05, -9.8))); await idle(1.0); check(g.floats.footed, "boots hold on the sill"); await face(_at(MillGate.WIRE[1])); await idle(0.6); _still("yard")
	await put(_at(MillGate.WIRE[1] + Vector3(-0.6, -1.6, 0.4))); await idle(1.5); check(g.floats.footed, "and on the walk: %s" % (g.body.position - MillGate.AT)); await face(_at(MillRing.MIDDLE)); await idle(0.4); _still("up"); await face(_at(r.plate())); await idle(0.4); _still("plate"); await face(_at(Vector3(20, MillRing.WALK_Y + 4, 95))); await idle(0.4); _still("along"); await put(_at(Vector3(10, MillRing.WALK_Y + 0.05, 86.3))); await face(_at(Vector3(-38, MillRing.WALK_Y + 4, 91))); await idle(0.5); _still("back")
	await put(_at(r.plate() + Vector3(-1.2, -0.85, 0))); await face(_at(r.plate())); await idle(0.5); var was := r.along; key(KEY_W, true); await idle(6.0); key(KEY_W, false); print("  walked it %.1f m in 6 s, %.2f m/s" % [r.along - was, r.fast]); check(r.along - was > 2.0, "leaned on, it goes: %.1f" % (r.along - was)); await idle(0.5); _still("moved"); await idle(22.0); check(r.fast == 0.0, "and stops: %.2f" % r.fast)
	# A hoop on it, its mouth looking back, and oneself let fall into the other.
	await put(_at(r.plate() + Vector3(-1.7, -0.85, 0))); hoop(1).stand(Transform3D(Basis(Vector3.UP, -PI * 0.5), g.body.position + Vector3(-0.2, 0.67, 0.9))); s().set_[1] = false; await face(hoop(1).position); await idle(0.5); await click(); await idle(0.6); check(g.carrying == s().ids[1], "a hoop in hand: %s" % [g.look]); await face(_at(r.plate())); await idle(1.2); _still("holds"); await click(); await idle(0.5); check(r.rider == 1 and r.looks < 0.0, "it sits on the plate: %d %.0f" % [r.rider, r.looks]); await put(_at(r.plate() + Vector3(-4.0, -0.85, 0))); await face(_at(r.plate())); await idle(0.5); _still("rider")
	hoop(0).stand(Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), _at(Vector3(-2.2, 0.142, 0.6)))); s().set_[0] = true; await put(_at(Vector3(-2.2, MillGate.GALLERY + 1.6, 0.6))); g.pitch = -1.2; was = r.along; var ok := await until(func() -> bool: return g.sleeves.inside(), 4.0); check(ok, "off the gallery and in"); await until(func() -> bool: return not g.sleeves.inside(), 6.0); await idle(0.2); _still("shot"); print("  the bar goes %.2f m/s" % r.fast); check(r.fast > 1.0, "one flies out and the bar flies the other way: %.2f" % r.fast); await idle(8.0); check(r.along > was + 8.0, "so far: %.1f" % (r.along - was)); check(MillGate.within(g.body.position), "and one is not lost: %s" % (g.body.position - MillGate.AT)); _still("after")
	r.along = MillRing.LONG; g.sim.gate.ring.step(40.0 * 3600.0); check(r.cold(), "a night and a half"); await put(_at(MillRing.CLAMP + Vector3(1.2, -1.1, 1.2))); await idle(12.0); await face(_at(Vector3(0, MillRing.WALK_Y + 1.0, 86))); await idle(0.5); _still("cold"); await face(_at(MillRing.HANDLE)); await idle(0.4); check(g.look.get("what", "") == "unstrap", "its clamp: %s" % [g.look]); await tap(KEY_E); await idle(0.5); check(not r.strap, "and it is off")
