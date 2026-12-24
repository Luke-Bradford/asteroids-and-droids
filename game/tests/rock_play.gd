extends "res://tests/rescue_play.gd"
## Plays the rock side with real keys: each way out to it, digging, what is found there, and getting back.
## AAD_SANDBOX=1 PART=port|over|through|feed|lost godot --path game -s tests/rock_play.gd


## The way the crew went: power the port, walk out, find the sounder and the drill, and come home with ore.
func _port() -> void:
	give("burner", "Canister"); g.sim.lever("burner"); join("burner", "coolant"); join("coolant", "port"); await put(Vector3(12.0, 0.05, 23.6))
	check(await machine("port", Vector3(0.1, 1.2, 0.25), Vector3(0.1, 0, 1.6)), "its panel"); await tap(KEY_E); check(g.sim.on.port, "it is asked"); check(await until(func() -> bool: return g.sim.port >= 1.0, 16.0), "and rolls back"); _still("port")
	check(await walk([Vector3(15.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(23.6, 0, 20.0), Vector3(27.0, 0, 20.4)]), "through it on foot: " + where()); check(g.rock.outside(g.body.position) and g.sim.flags.has("rock"), "and outside"); _still("out")
	var y := g.body.position.y; await tap(KEY_SPACE); var top := y; var t := g.sim.time
	while g.sim.time - t < 1.2: top = maxf(top, g.body.position.y); await process_frame
	check(top - y > 1.1, "a hop goes high out here: %.2f" % (top - y))
	var s := near_item("PartSounder"); check(s >= 0, "something by the sled"); check(await steer(g.things[s].position, 1.3), "to it"); await face(g.things[s].position); check(g.look.get("item", -1) == s, "seen"); await tap(KEY_E); check(g.sim.wears("PartSounder"), "and worn"); await idle(0.3)
	await tap(KEY_R); await idle(1.0); check(g.rock._echo.visible and g.rock._echo.multimesh.instance_count > 100, "it hears what is inside: %d" % g.rock._echo.multimesh.instance_count); _still("listen")
	check(await walk([Vector3(34.0, 0, 29.6), MillGround.DRIFT[0], MillGround.DRIFT[1], MillGround.DRIFT[2]]), "down the drift: " + where()); _still("chamber")
	var d := near_item("PartDrill"); check(d >= 0, "the drill is there"); check(await steer(g.things[d].position, 1.3), "to it"); await face(g.things[d].position); await tap(KEY_E); check(g.sim.wears("PartDrill"), "and worn"); await idle(0.5)
	# Into the vein beside it.
	var had := g.things.size(); await _bore_for(4.0); check(g.sim.flags.has("ore") and g.things.size() > had, "ore comes out of the wall: %d lumps" % (g.things.size() - had)); _still("bored"); await idle(1.5)
	var ore := -1; for id: int in g.things: if g.sim.items[id].kind.begins_with("Ore") and (ore < 0 or g.things[id].position.distance_to(g.body.position) < g.things[ore].position.distance_to(g.body.position)): ore = id
	if ore < 0: return
	check(await take(ore), "a lump in the hands"); check(await walk([MillGround.DRIFT[2], MillGround.DRIFT[1], MillGround.DRIFT[0], Vector3(33.0, 0, 28.6), Vector3(27.0, 0, 20.4), Vector3(23.6, 0, 20.0), Vector3(19.0, 0, 20.0), Vector3(15.0, 0, 20.0)]), "and all the way home: " + where()); check(g.carrying == ore, "with it"); _still("home")


## Work the drill or the cutter into whatever is nearest that holds ore.
func _bore_for(seconds: float) -> void:
	var r := g.rock.body; var best := Vector3.INF; var from := g.camera.position
	for k in 400:
		var d := Vector3(cos(k * 2.399) * sqrt(1.0 - pow(k / 200.0 - 1.0, 2.0)), k / 200.0 - 1.0, sin(k * 2.399) * sqrt(1.0 - pow(k / 200.0 - 1.0, 2.0)))
		for s in 60:
			var p := from + d * s * 0.2; if r.depth_at(p - MillGround.MIDDLE) <= 0.0: continue
			if r.ore_at(p + d * 0.4 - MillGround.MIDDLE) in [1, 2] and p.y > 0.4 and p.y < 2.6 and (best == Vector3.INF or from.distance_to(p) < from.distance_to(best)): best = p
			break
	if best == Vector3.INF: print("  no ore in sight"); return
	await steer(best, 1.7); await face(best); key(KEY_Q, true); await idle(seconds); key(KEY_Q, false); await frames(4)


## The climber goes over the top of it, where there is a gap, and out on to the hull.
func _over() -> void:
	await small(Vector3(13.4, 0.05, 44.0)); g.yaw = -PI / 2; g.pitch = 0.0; await idle(0.4); check(await ahead(func() -> bool: return g.body.position.y > 2.0, 9.0), "up the rock: " + where()); _still("up")
	check(await ahead(func() -> bool: return g.body.position.x > 24.0, 14.0), "through the gap: " + where()); check(g.sim.flags.has("rock"), "and outside"); _still("gap")
	await put(Vector3(24.4, 0.3, 12.0)); await idle(1.0); g.yaw = PI / 2; check(await ahead(func() -> bool: return g.body.position.y > 6.0, 12.0), "up the outside of the ship: " + where()); check(g.climb.frame.y.x > 0.6, "standing out from it"); await idle(0.4); _still("hull")


## The walker goes through it, slowly, with nothing but the cutter.
func _through() -> void:
	await put(Vector3(13.0, 0.05, 44.0)); var began := g.sim.time; var out := false; var way := PackedVector3Array(); key(KEY_Q, true); key(KEY_W, true)
	while g.sim.time - began < 85.0:
		_aim_at_what_blocks(); await process_frame; way.append(g.body.position + Vector3(0, 0.9, 0))
		if g.body.position.x > 23.2: out = true; break
	key(KEY_Q, false); key(KEY_W, false); check(out, "dug through in %.0f s: %s" % [g.sim.time - began, where()]); _still("through"); g.yaw = PI / 2; g.pitch = 0.0; await idle(0.5); _still("back")
	# And the hole is kept.
	g.save(); var kept := g.sim.save(); var t := MillSim.new_game(); check(t.restore(JSON.parse_string(JSON.stringify(kept))), "the save is sound: %d kB of digging" % (t.rock.length() / 1024)); var r := MillGround.make(); check(r.restore(t.rock) and way.size() > 100 and Array(way).all(func(p: Vector3) -> bool: return r.depth_at(p - MillGround.MIDDLE) < 0.0), "with the way it walked still open, all of it")


## Look at the nearest rock standing where the body wants to go, or straight on if there is none.
func _aim_at_what_blocks() -> void:
	var p := g.body.position; var eye := g.camera.position
	for s in 14:
		for up: float in [1.0, 1.6, 0.5, 0.2, 1.9]:
			for side: float in [0.0, 0.35, -0.35]:
				var at := Vector3(p.x + 0.3 + s * 0.15, p.y + up, 44.0 + side)
				if g.rock.body.depth_at(at - MillGround.MIDDLE) <= 0.0: continue
				var d := at - eye; g.yaw = atan2(-d.x, -d.z); g.pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.3, 1.3); return
	g.yaw = atan2(-(p.x + 2.0 - eye.x), -(44.0 - eye.z)); g.pitch = -0.1


## Ore in the grinder and ice in the burner: the reason to go.
func _feed() -> void:
	give("burner", "Canister"); g.sim.items[g.sim.fuel_in(0)].fuel = 0.1; g.sim.lever("burner"); join("burner", "grinder"); g.sim.lever("grinder"); var ice := g.sim.add("OreIce", Vector3(-3.4, 0.5, 20.6)); var ore := g.sim.add("OreIron", Vector3(-12.6, 0.6, 28.0)); g._embody(ice); g._embody(ore); await put(Vector3(-4.4, 0.05, 21.6)); await idle(0.8)
	check(await take(ice), "ice in hand"); check(await machine("burner", Vector3(-0.4, 0.9, 0.3), Vector3(-0.3, 0, 2.0)), "to the burner"); await tap(KEY_E); check(g.sim.items[ice].where == "gone" and g.sim.items[g.sim.fuel_in(0)].fuel > 0.5, "it melts into the canister: %.2f" % g.sim.items[g.sim.fuel_in(0)].fuel)
	var had: int = g.sim.store.metal; await put(Vector3(-10.8, 0.05, 28.0)); check(await take(ore), "ore in hand"); await steer(Vector3(-13.0, 0, 28.0), 0.5); await face(MillMap.place("grinder", Vector3(0, 1.4, 1.0))); await tap(KEY_SPACE); check(await until(func() -> bool: return g.sim.items[ore].where == "gone", 14.0), "the ship eats it"); check(g.sim.store.metal >= had + 4, "and is richer: %d" % g.sim.store.metal)


## Past where the ship can hear, you are back where you last stood. What is cut free falls.
func _lost() -> void:
	await put(Vector3(27.0, 0.3, 20.4)); await idle(1.0); var here := g.body.position; g.body.position = Vector3(30, -40, 20); await idle(0.4); check(g.body.position.distance_to(here) < 1.5, "back on firm ground: " + where()); check(g._shaping > 0.0, "after a blink"); await idle(2.5)
	g.sim.worn.assign(["PartDrill"]); g._dress(); var r := g.rock; var k := 0
	# Leave a lump in the air by cutting a shell round it.
	var middle := MillGround.MIDDLE; var spot := Vector3(41.5, 3.0, 22.0); check(r.body.depth_at(spot - middle) > 1.0, "solid there"); while k < 220: var d := Vector3(cos(k * 2.399) * sqrt(1.0 - pow(k / 110.0 - 1.0, 2.0)), k / 110.0 - 1.0, sin(k * 2.399) * sqrt(1.0 - pow(k / 110.0 - 1.0, 2.0))); r.body.carve(spot + d * 2.2 - middle, 0.7); k += 1
	r._again(); var g0 := r.body.loose_near(spot - middle, 4.5); check(g0.size() == 1, "a lump cut free: %d" % g0.size()); if g0.size() > 0: r._fall(g0[0])
	check(r._fell.size() == 1, "it falls as a thing"); if r._fell.is_empty(): return
	var b: RigidBody3D = r._fell[0][0]; var y := b.position.y; await idle(2.0); check(b.position.y < y - 0.4, "down: %.2f" % (y - b.position.y)); check(await until(func() -> bool: return r._fell.is_empty(), 9.0), "and crumbles"); check(r.body.loose_near(spot - middle, 4.5).is_empty(), "leaving nothing hanging")
