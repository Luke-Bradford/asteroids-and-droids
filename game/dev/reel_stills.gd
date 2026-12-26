extends "res://dev/motion_stills.gd"
## Pictures of the line that is carried: its reel and jib, and the line out, fast, and in somebody's hand.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/reel_stills.gd
func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.sim.plug(0, 1, "balcony", 0); for f: String in ["gap", "crewlock", "dray"]: g.sim.flags[f] = true
	await wait(60); g.hud.title = ""; g.hud.quiet = true; var a := MillReel.AT; var e := MillReel.EYE; var down := Vector3(0, MillGame.EYE, 0)
	await shot("ra-along", Vector3(24.4, 0, 61.0), a + Vector3(0, 1.2, 0)); await shot("rb-front", a + Vector3(-1.5, 0, 0), a + Vector3(0, 0.9, 0)); await shot("rc-side", a + Vector3(-1.0, 0, 1.5), a + Vector3(0.1, 0.9, 0)); await shot("rd-crank", a + Vector3(-0.9, 0, -1.6), a + Vector3(0.1, 0.8, 0)); await shot("re-jib", a + Vector3(-1.9, 0, 2.6), MillReel.JIB.at(6.0)); await shot("rf-tip", MillReel.JIB.at(9.0) + Vector3(0, 0.6, 0) - down, e)
	var o := g.rock.ground.position; var d := (o - e).normalized(); var p := e + d * g.rock.body.raycast(e - o, d, 200.0); var out := g.rock.out_of(p); var side := out.cross(Vector3.UP).normalized()
	g.sim.reel_take(); g.sim.reel.hand = p; print("fast: ", g.sim.reel_fast(p)); await wait(60); await shot("rg-foot", p + out * 1.1 + side * 0.9 - down, p + out * 0.1); await shot("rh-foot-back", p + out * 1.6 - side * 1.3 - down, e); await shot("ri-out", a + Vector3(-1.7, 0, 1.2), p); await shot("rj-tip-out", MillReel.JIB.at(8.0) + Vector3(0, 0.7, 0.7) - down, p); await shot("rk-half", e + (p - e) * 0.5 + Vector3(0, 0.8, 1.6) - down, e); await shot("rl-half-on", e + (p - e) * 0.5 + Vector3(0, 0.8, 1.6) - down, p)
	await shot("rm-foot-near", p + out * 0.7 + side * 0.5 - down, p); await shot("rn-skin", p + out * 2.2 + side * 3.0 - down, p + side * 3.4)
	# In the hand, over the deck, and out there.
	g.playing = true
	if _wanted("walk"): g.sim.reel_in(); g.sim.reel.step(60.0); _look_from(a + Vector3(-1.6, 0.05, 0.6), a + Vector3(0, 1.4, -0.4)); await wait(20); print("take: ", g.sim.reel_take()); await _strip("reel-walk", 8, func() -> void: _look_from(g.body.position + Vector3(0, 0, 0.03), a + Vector3(1.5, 1.8, 0)))
	if _wanted("jump"):
		if not g.floats.tied(): g.sim.reel_in(); g.sim.reel.step(60.0); g.sim.reel_take()
		_look_from(e + Vector3(1.6, -0.6, 0) - down * 0.0, p); g.body.velocity = d * 3.2; await _strip("reel-jump", 14, func() -> void: var t := e + Vector3(0, 0.3, 0) - g.camera.position; g.yaw = atan2(-t.x, -t.z); g.pitch = atan2(t.y, Vector2(t.x, t.z).length()))
	quit()
