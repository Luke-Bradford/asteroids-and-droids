extends "res://tests/reel_play.gd"
## A boat on a far rock, by the keys: over to it with the line, in at its door, its cores home, and its last feet cut.
## AAD_SANDBOX=1 AAD_DEALS=3 PART=visit|wedge|loose|bore|stay godot --path game -s tests/pick_play.gd

var boat: Transform3D
func which(end: String) -> int: var of := g.sim.picks.which(); return of.keys()[of.values().find(end)]
func on_boat(p: Vector3) -> Vector3: return boat * p
func steel() -> MillLength: var all := g.things.values().filter(func(t: MillItem) -> bool: return t is MillLength and MillPick.out(t.position) and t.mass > 300.0); return all[0] if all else null


## The ship goes to the rock where one ended so.
func _to(end: String) -> void:
	var k := which(end); var far := g.boats._on.size(); check(far == 3 and g.boats._on.has(k), "seen from here, three of them: %d" % far); check(g.rock.go(k) == "", "the ship goes there"); await frames(4); check(steel() == null, "nothing to touch on the way"); g.sim.belt.went = 0.9999
	check(await until(func() -> bool: return not g.sim.belt.going(), 4.0), "and is there"); await frames(6); boat = g.rock.lies(k) * MillPick.spot(k, g.sim.picks.deals); check(steel() != null and steel().held, "the boat is there to be had"); check(not g.boats._on.has(k) and g.boats._on.size() == 2, "and not twice")


func _visit() -> void:
	await _to("waiting"); await _outward(); var door := on_boat(Vector3(0, MillPick.HIGH, 1.7)); var t := g.sim.time; print("    to go: %.1f m" % MillReel.EYE.distance_to(door)); await aim(on_boat(Vector3(0, MillPick.HIGH, 0.0))); _still("seen"); await tap(KEY_SPACE); await idle(14.0); _still("half")
	check(await until(func() -> bool: return g.floats.near and g.body.velocity.length() < 0.5, 40.0), "caught at it: " + how()); print("    %.0f s across, %.1f m from the door" % [g.sim.time - t, g.floats.middle().distance_to(door)]); _still("there"); check(g.sim.flags.has("pick_waiting"), "what became of it is known")
	var n: int = g.things.values().filter(func(i: MillItem) -> bool: return i.kind == "Cores" and MillPick.out(i.position))[0].id; await go(door, KEY_W, func() -> bool: return g.floats.middle().distance_to(door) < 0.7, 9.0); var under := on_boat(Vector3(-0.35, MillPick.HIGH - 0.25, 1.75)); var round := on_boat(Vector3(-0.35, MillPick.HIGH - 0.5, 3.0)); await go(round, KEY_W, func() -> bool: return g.floats.middle().distance_to(round) < 0.5, 9.0); print("    round the leaf, %.2f m off, %s from the door" % [g.floats.middle().distance_to(round), (boat.affine_inverse() * g.floats.middle()).snapped(Vector3.ONE * 0.1)]); await go(under, KEY_W, func() -> bool: return g.floats.middle().distance_to(under) < 0.25, 6.0); print("    under its edge, %.2f m off, %s from the door" % [g.floats.middle().distance_to(under), (boat.affine_inverse() * g.floats.middle()).snapped(Vector3.ONE * 0.1)]); await go(g.things[n].position, KEY_W, func() -> bool: return g.look.get("item", -1) == n, 6.0); await idle(0.4); await aim(g.things[n].position); await frames(3)
	# With the edge of the door in the way, whoever it is draws back and tries from beside it.
	for x: float in [-0.9, 0.2, -0.5, 0.6]:
		if g.look.get("item", -1) == n: break
		# Come up behind the cab, there is no going through it: away from it, over the top, and down before the door.
		if (boat.affine_inverse() * g.floats.middle()).z < 0.0:
			for by: Vector3 in [Vector3(-0.6, MillPick.HIGH - 0.6, -3.4), Vector3(-0.6, MillPick.HIGH + 3.0, -2.4), Vector3(-0.6, MillPick.HIGH + 3.0, 3.4)]: var over := on_boat(by); await go(over, KEY_W, func() -> bool: return g.floats.middle().distance_to(over) < 0.6, 7.0)
			print("    over it from behind, to ", (boat.affine_inverse() * g.floats.middle()).snapped(Vector3.ONE * 0.1))
		var beside := on_boat(Vector3(x, MillPick.HIGH - 0.5, 2.5)); await go(beside, KEY_W, func() -> bool: return g.floats.middle().distance_to(beside) < 0.4, 5.0); await go(g.things[n].position, KEY_W, func() -> bool: return g.look.get("item", -1) == n, 5.0); await idle(0.4); await aim(g.things[n].position); await frames(3); print("    from beside, %.1f: %s from the door" % [x, (boat.affine_inverse() * g.floats.middle()).snapped(Vector3.ONE * 0.01)])
	_still("inside")
	check(g.look.get("item", -1) == n, "the cores in view, %.1f m off: %s" % [g.floats.middle().distance_to(g.things[n].position), how()]); await tap(KEY_E); check(g.carrying == n, "in hand"); check(g.floats.tied(), "with the line still tied")
	# Straight out; or, with the leaf of the door in the way, over it. Hands go no further from a hull than they reach: from there one pushes off.
	var clear := func() -> bool: return g.floats.middle().distance_to(on_boat(Vector3(0, MillPick.HIGH, 0))) > 1.9 and not g.floats.near
	for by: Vector3 in [Vector3(0, MillPick.HIGH, 4.0), Vector3(-1.4, MillPick.HIGH + 3.6, 1.6), Vector3(0, MillPick.HIGH + 3.6, 4.5)]:
		if await go(on_boat(by), KEY_W, clear, 6.0): break
		await aim(on_boat(by)); await tap(KEY_SPACE); print("    pushed off, %s from the door" % (boat.affine_inverse() * g.floats.middle()).snapped(Vector3.ONE * 0.1)); check(g.carrying == n, "and not without them"); if await until(clear, 2.0): break
	check(clear.call(), "out at the door, and clear of it, with them: " + how()); await _snagged(n, "adrift"); var mine := g.sim.reel.span(g.floats.middle()); await idle(0.8); mine = g.sim.reel.span(g.floats.middle()); await aim(mine.at(mine.last() - 1.3)); await idle(0.3); check(g.look.get("what", "") == "line", "its own line, back to the ship: " + how()); _still("back"); await tap(KEY_E); check(g.floats.on > 60.0 and g.carrying == n, "in hand, and the cores too: " + how())
	# Caught for a moment on the wreck's edge, as they may well be, they come after: nobody would let go of what they came for.
	await _snagged(n, "on the line")
	key(KEY_SHIFT, true); await go(MillReel.EYE, KEY_W, func() -> bool: return false, 5.0); check(g.carrying == n, "going home with them: " + how()); _still("home")
	check(await go(MillReel.EYE, KEY_W, func() -> bool: return g.floats.on >= 0.0 and g.floats.rope == MillReel.JIB, 50.0), "to the jib: " + how()); key(KEY_SHIFT, false); check(g.carrying == n, "with them still")
	check(not g.rock.cored, "the ship knows nothing yet")
	await click(); await put(Vector3(23.4, 0.05, 40.0)); (g.things[n] as MillItem).position = Vector3(12.0, 0.5, 40.0); await idle(2.4); check(g.rock.cored, "aboard, they are read")
	g.save(); g.keep(); var kept := MillSim.new(); check(kept.restore(JSON.parse_string(JSON.stringify(g.sim.save()))), "it is kept"); check(kept.items[n].of == g.sim.belt.here, "and whose cores they are")


## Behind the cab, between a gas bottle and the wall it is strapped to: there has to be a way out of there, by walking away from it.
func _wedge() -> void:
	await _to("waiting"); var from := Vector3(-0.42, 1.36, -1.02); var low := on_boat(from) - Vector3(0, 0.75, 0); g.sim.reel.by = 0; g.sim.reel.hand = on_boat(Vector3.ZERO); g.sim.reel_fast(on_boat(Vector3(0, 0.1, 1.0))); var ways := 0
	for way: Vector3 in [Vector3(0, 0, -1), Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, -1), Vector3(0, 0, 1)]:
		await put(low); g.body.velocity = Vector3.ZERO; await idle(0.5); var out := on_boat(from + way.normalized() * 6.0); var was := g.floats.middle()
		await go(out, KEY_W, func() -> bool: return g.floats.middle().distance_to(was) > 1.0, 4.0); var went := g.floats.middle().distance_to(was); ways += int(went > 1.0); print("    that way, ", way, ": %.2f m" % went)
	check(ways >= 3, "ways out from behind the cab: %d" % ways)


## The middle of the leg on one side of those that still hold, or nowhere.
func leg(side: float) -> Vector3:
	var b := steel(); if b == null: return Vector3.INF
	for p: Dictionary in b.steel.parts: if p.p == "tube" and p.l > 1.2 and (b.to_global(p.at) - on_boat(Vector3(MillPick.STANCE, 1.0, MillPick.STANCE * side))).length() < 1.4: return b.to_global(p.at)
	return Vector3.INF
## Before it, looking at it, on the side away from the cab.
func by_leg(at_: Vector3) -> void: var out := (at_ - on_boat(Vector3(0, 1.2, 0))).normalized(); await put(at_ + out * 1.1 - Vector3(0, 0.75, 0)); g.body.velocity = Vector3.ZERO; await idle(0.3); await aim(at_); await idle(0.2)


## She hangs by two feet. Cut both, and she goes.
func _loose() -> void:
	await _to("foot"); var b := steel(); var was := b.position; var cuts := 0; g.sim.reel.by = 0; g.sim.reel.hand = on_boat(Vector3.ZERO); g.sim.reel_fast(on_boat(Vector3(0, 0.1, 1.0))); check(g.sim.reel.fast, "a line to go by")
	for side: float in [1.0, -1.0]:
		b = steel(); var at := leg(side); if not check(at != Vector3.INF, "a leg that holds"): return
		await by_leg(at); if side > 0.0: _still("leg")
		key(KEY_Q, true); check(await until(func() -> bool: return not is_instance_valid(b) or b.is_queued_for_deletion(), 14.0), "cut through: " + how()); key(KEY_Q, false); cuts += 1; await frames(6); if side > 0.0: check(steel() != null and steel().held, "she holds by the last one")
	b = steel(); check(b != null and not b.freeze, "and now by none"); await idle(3.0); var pace := b.linear_velocity.length(); check(pace > 0.1 and pace < 0.4, "she goes, slowly: %.2f m/s" % pace); await idle(8.0); check(b.position.distance_to(was) > 1.2, "and is on her way: %.1f m" % b.position.distance_to(was)); await aim(b.position); _still("gone")


## With cores aboard the lance gets more out of a rock.
func _bore() -> void:
	await _to("waiting"); var got: Array[float] = []
	for known: bool in [false, true]:
		g.rock.cored = known; g.rock._cores_wait = 99.0; seed(7); var much := 0.0; var it := g.sim.intake; it.hung.clear()
		for k in 24:
			g.rock.lance(); g.rock._finish(); for h: Dictionary in it.hung: if h.kind > 0: much += h.much
			it.hung.clear()
		got.append(much); print("    ore in 24 bites, %s: %.2f" % ["with cores" if known else "without", much])
	check(got[1] > got[0] * 1.15, "more with them: %.2f to %.2f" % [got[1], got[0]])


## Whatever is done to one is still so when the ship comes back.
func _stay() -> void:
	await _to("tank"); var k := g.sim.belt.here; var b := steel(); var parts := (b.steel.parts as Array).size(); var mast: Dictionary = b.steel.parts.filter(func(p: Dictionary) -> bool: return p.p == "mast")[0]; g.yard.cut(b, b.to_global(mast.at), 99.0); await frames(6); check(steel() != b and steel() != null, "its light cut off"); var lamps := get_nodes_in_group("boat_lamps").size(); check(lamps == 2, "and out: what fed it was in the cab: %d" % lamps)
	var ids := g.sim.items.keys().filter(func(n: int) -> bool: return g.sim.items[n].where == "world" and MillPick.out(g.things[n].position) and not MillTurn.within(g.things[n].position)); check(g.rock.go(0) == "", "the ship goes"); await frames(4); check(ids.all(func(n: int) -> bool: return g.sim.items[n].where == MillPick.ON + str(k) and not g.things.has(n)), "all of it stays there"); check(g.boats._on.has(k), "to be looked at"); g.sim.belt.went = 0.9999; await until(func() -> bool: return not g.sim.belt.going(), 4.0); await idle(1.0)
	check(g.rock.go(k) == "", "and back"); await frames(4); g.sim.belt.went = 0.9999; await until(func() -> bool: return not g.sim.belt.going(), 4.0); await idle(1.0); check(ids.all(func(n: int) -> bool: return g.things.has(n)), "all of it there again"); check(steel().steel.parts.size() == parts, "as it was left: %d parts, %d" % [steel().steel.parts.size(), parts])


## Hold a thing where it is, as an edge it has caught on would.
func _pinned(t: MillItem, on: bool) -> void: t.axis_lock_linear_x = on; t.axis_lock_linear_y = on; t.axis_lock_linear_z = on


## What is in hand catches on something for a moment, comes free, and is had again.
func _snagged(n: int, where: String) -> void:
	var held: MillItem = g.things[n]; if g.carrying != n: check(false, "nothing in hand to be caught, " + where); return
	held.position += Vector3(0, 0, 2.4); _pinned(held, true); await idle(1.2); check(g.floats.lags.length() > 1.5, "caught, %s, %.2f m behind" % [where, g.floats.lags.length()]); check(g.carrying == n, "and not let go of, " + where)
	_pinned(held, false); await idle(1.5); check(g.carrying == n and g.floats.lags.length() < 0.6, "and there again, %s: %.2f m" % [where, g.floats.lags.length()])
