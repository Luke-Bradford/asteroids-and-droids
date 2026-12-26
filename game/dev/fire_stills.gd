extends "res://dev/mill_stills.gd"
## Pictures of the gallery of the long fire: dark, with the great switch closed, cold, and lit.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] godot -s dev/fire_stills.gd
func at(x: float, y: float, z: float) -> Vector3: return MillFire.AT + Vector3(x, y, z)


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; s.plug(0, 1, "balcony", 0); for f: String in ["hall", "commons", "under", "gallery", "balcony", "ground"]: s.flags[f] = true
	s.wheels.hatch = 1.0; await wait(30); g.hud.title = ""; g.hud.quiet = true; await shot("xa-shut", Vector3(3.8, -9, 147.6), Vector3(3.6, -7.6, 153.0))
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	var c := s.new_cable("power", MillMap.CABLE); s.plug(c, 0, "cradle", 0); s.plug(c, 1, "bearings", 0); s.on.bearings = true; s.flags.mill = true; s.on.drive = true; s.spin = 1.0; s.wheels.loose = [1.0, 1.0, 1.0]; s.wheels.held = [0.8, 0.8, 0.8]
	s.fire.door = 1.0; await wait(6); g.lamp.visible = true; await shot("xb-dark", at(3.7, 0, -30.0), at(1.6, 2.2, -14.0)); g.lamp.visible = false
	await wait(30); s.on.wheels = true; await wait(30); await shot("xc-door", Vector3(3.8, -9, 147.6), Vector3(3.9, -7.6, 153.0)); await shot("xd-fore", at(3.8, 0, -31.0), at(1.2, 2.4, -12.0)); await shot("xe-burnt", at(4.3, 0, -12.6), at(2.2, 1.4, -9.7)); await shot("xf-open", at(4.3, 0, -1.7), at(1.0, 2.5, -4.0)); await shot("xg-watch", at(3.4, 0, -1.7), at(8.0, 1.3, 0.8)); await shot("xh-desk", at(6.6, 0, 0.6), at(8.4, 1.4, 0.0)); await shot("xi-cut", at(-3.6, 0, 7.6), at(-3.7, 1.6, 10.0)); await shot("xj-far", at(-3.7, 0, 6.0), at(-2.4, 2.2, 22.0)); await shot("xk-pump", at(-2.6, 0, -26.8), at(-4.8, 1.0, -30.0)); await shot("xl-aft", at(3.4, 0, 22.0), at(0.6, 2.6, 31.0)); await shot("xm-tanks", at(3.0, 0, 28.6), at(4.8, 1.3, 26.2)); await shot("xn-under", at(0, 0, -2.5), at(0, 2.6, 12)); await shot("xo-link", at(4.0, 0, -13.8), at(2.7, 2.0, -15.0)); await shot("xp-drawing", at(7.3, 0, 0.9), at(7.3, 1.55, 2.27))
	s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0; s.fitted.lead = true; s.fitted.coldline = true; s.fire.out[2] = true; for k in MillFire.HOOPS: s.fire.cold[k] = 1.0 if k != 5 else 0.5
	await wait(40); await shot("xq-cold", at(3.9, 0, -6.6), at(1.4, 2.4, 6.0)); await shot("xr-mended", at(4.3, 0, -12.6), at(2.2, 1.4, -9.7)); await shot("xs-back", at(3.6, 0, -24.0), Vector3(4.0, -7.8, 157.0)); s.fire.cold[5] = 1.0; await shot("xt-ready", at(6.9, 0, 0.5), at(8.4, 1.5, 0.0))
	s.fire.lit = true; s.flags.lit = true; g.gallery._caught = 9.0; await wait(40); await shot("xu-lit", at(3.9, 0, -24.0), at(1.0, 2.6, -6.0)); await shot("xv-slit", at(3.5, 0, 3.6), at(0.8, 2.9, 1.3)); await shot("xw-watch", at(4.0, 0, -7.5), at(2.8, 1.9, 6.0))
	await shot("xx-guns", at(4.0, 0, -21.0), at(1.4, 4.3, -27.2)); await shot("xy-throat", at(3.2, 0, 27.6), at(1.4, 3.6, 32.4)); await shot("xz-seen", at(6.2, 0, 1.9), at(8.4, 1.5, -0.6)); quit()
