extends "res://dev/mill_stills.gd"
## Pictures of the tender, her line, and the ship from out there.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/dray_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); for f: String in ["gap", "crewlock", "dray"]: g.sim.flags[f] = true
	await wait(60); g.hud.title = ""; g.hud.quiet = true; for id: int in g.things: if MillTender.aboard((g.things[id] as MillItem).position): (g.things[id] as MillItem).sleeping = true
	var at := MillTender.AT; var down := Vector3(0, MillGame.EYE, 0); var l := func(t: float) -> Vector3: return MillTender.line(t) + MillFloat.side(t) * MillFloat.OFF - down
	await shot("ta-foot", Vector3(24.6, 0, 116.4), Vector3(26.6, 1.6, 119.6)); await shot("tb-up", Vector3(25.2, 0, 117.6), MillTender.line(60.0)); await shot("tc-half", l.call(70.0), at + Vector3(0, 0, 0)); await shot("td-back", l.call(80.0), Vector3(10, 60, 60)); await shot("te-ship", l.call(150.0), Vector3(-20, 60, 120)); await shot("tf-bow", l.call(150.0), Vector3(-10, 70, 330))
	# Her side from her own deck, both ways, close and at the distance where the near plates come and go.
	for v: Array in [["ua-fore", Vector3(25.0, 0, 100), Vector3(24, 6, 20)], ["ub-aft", Vector3(25.0, 0, 30), Vector3(24, 6, 120)], ["uc-line-52", l.call(52.0), Vector3(20, 8, 90)], ["ud-line-62", l.call(62.0), Vector3(20, 8, 90)], ["ue-line-30", l.call(30.0), Vector3(20, 10, 60)]]: await shot(v[0], v[1], v[2])
	# Where the near plates give way to the ship as she is from afar: the last picture before it and the first after.
	var there := 0.0; while l.call(there).distance_to((l.call(there) as Vector3).clamp(MillRock.SIDE.position, MillRock.SIDE.end)) < MillRock.CLOSE - 1.8 and there < 150.0: there += 0.25
	await shot("uf-before", l.call(there - 9.0), Vector3(20, 8, 90)); await shot("ug-after", l.call(there + 1.5), Vector3(20, 8, 90))
	await shot("tg-near", l.call(140.0), at + Vector3(-3, 1, 1)); await shot("tg2-rope", l.call(120.0), MillTender.line(121.6)); g.sim.tender.hatch = 1.0; await shot("th-hatch", at + Vector3(-6.2, -0.4, 3.4), at + Vector3(-3, 1.2, 1.2)); await shot("ti-in", at + Vector3(-1.6, 0, 1.3), at + Vector3(0.2, 1.0, -6.0)); await shot("tj-cabin", at + Vector3(0.0, 0, 3.4), at + Vector3(-0.6, 1.1, 8.0)); await shot("tk-window", at + Vector3(0.8, 0, 5.2), at + Vector3(-3.0, 1.4, 6.3))
	await shot("tl-load", at + Vector3(-1.4, 0, -2.6), at + Vector3(0.4, 0.8, -5.6)); await shot("tm-plant", at + Vector3(0.0, 0, -6.4), at + Vector3(0.1, 0.8, -8.1)); await shot("tn-out", at + Vector3(-1.6, 0, 1.3), Vector3(0, 20, 100)); await shot("to-side", at + Vector3(-13, 3, 14), at + Vector3(0, 1.4, 0))
	var n := g.sim.in_place(MillTender.seat("dray")); g.sim.haul(n); await wait(150); await shot("tp-dark", at + Vector3(-1.4, 0.3, -1.6), at + Vector3(0.4, 1.0, -5.6)); g.sim.fit("cradle", n); g._stand(n); g.sim.lock.wound = 1.0; await shot("tq-cradle", Vector3(9.6, 0, 113.8), Vector3(12.4, 0.7, 112.4)); quit()
