extends "res://tests/deep_play.gd"
## Pictures of the Kettle, inside and out, and of the bed in the garden that is what she is for, on the best graphics.
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> [ONLY=a,b] godot --path game -s dev/kettle_stills.gd
var _only: PackedStringArray = OS.get_environment("ONLY").split(",", false)

func at(x: float, y: float, z: float) -> Vector3: return MillKettle.AT + Vector3(x, y, z)
func bed(a: float, r: float, y := 0.05) -> Vector3: return MillGarden.MIDDLE + Vector3(cos(a) * r, y, sin(a) * r)
func shot(name: String, from: Vector3, to: Vector3, still := true) -> void:
	if not _only.is_empty() and not name.split("-")[0] in _only: return
	# On a slow machine a view from out in the open lasts so long that the ship comes to fetch whoever hangs there.
	g.floats.jets.brought = MillJets.NOT; g.floats.leave()
	await put(from); await face(to); g.hud.visible = false; for m: Node3D in g.arms.get_children(): m.visible = false
	for f in 50: await process_frame
	if still: await put(from)
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), name])


## A way into the ice, so many blocks deep and high, two across, but for those that are still to go.
func _cut(deep: int, high: int, but: Array[Vector3i] = []) -> void:
	for x in deep: for y in high: for z in [1, 2]: if not Vector3i(x, y, z) in but: g.sim.kettle.floe.full[MillFloe.number(Vector3i(x, y, z))] = 0
	g.sim.kettle.floe.turns += 1


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var s := g.sim; var k := s.kettle; await frames(20); g.dread.wait = 9999.0; for f: String in ["commons", "shoot", "row", "door", "ended", "sailed", "board", "cold", "kettle", "rock", "moved"]: s.flags[f] = true
	s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.belt.off = s.voyage.rocks(); await _late(); _plant(); _burning(); s.on.intake = true; s.on.commons = true; s.power.solve(s); s.worn.append(MillMap.COAT)
	await shot("ka-ship", Vector3(24.0, 0.05, 60.0), MillKettle.PLACE); await shot("kb-porch", at(1.0, 1.0, 7.0), at(0, 1.4, 0)); await shot("kc-side", at(20.0, 6.0, 26.0), at(50, 3, -10)); await shot("kr-home", at(3.5, 1.6, 4.0), MillKettle.inward(Vector3(10, 0, 70))); await shot("kd-back", at(80.0, 9.7, -16.0), at(125, 5, -16))
	k.leaf[0] = 0.0; k.leaf[1] = 1.0; await shot("ke-pass", at(0, 0.05, -1.8), at(0, 1.2, -12)); await shot("ke-back", at(0, 0.05, -10.6), at(0, 1.3, 0)); await shot("kf-mess", at(0.3, 0.05, -13.4), at(0.4, 1.2, -20)); await shot("kf-galley", at(2.5, 0.05, -18.3), at(-3.2, 1.25, -13.9)); await shot("kf-table", at(-0.9, 0.05, -17.6), at(0.9, 0.7, -15.7)); await shot("kf-back", at(-2.2, 0.05, -18.2), at(1.6, 1.3, -12.2)); await shot("kf-window", at(0.9, 0.05, -17.3), at(-0.2, 1.5, -19.4)); await shot("kf-way", at(-1.9, 0.05, MillLongWay.MID), at(12.0, 1.15, MillLongWay.MID)); await shot("kg-iced", at(9.4, 0.05, MillLongWay.MID), at(20, 1.0, MillLongWay.MID)); await shot("kh-lamp", at(12.4, 0.05, MillLongWay.MID + 0.5), at(16.6, 0.9, MillLongWay.MID))
	# The same as it is cut away: from the side of the hole, half way in, and with little left round whoever is in there.
	_cut(3, 3, [Vector3i(2, 0, 1), Vector3i(2, 0, 2), Vector3i(2, 2, 1)]); await shot("kh-half", at(12.6, 0.05, MillLongWay.MID + 0.4), at(16.6, 0.9, MillLongWay.MID)); await shot("kh-side", at(14.7, 0.05, MillLongWay.MID + 0.5), at(16.2, 1.1, MillLongWay.MID - 1.0))
	_cut(7, 3, [Vector3i(5, 0, 1), Vector3i(5, 0, 2), Vector3i(6, 0, 1), Vector3i(6, 0, 2), Vector3i(3, 2, 1), Vector3i(3, 0, 1), Vector3i(4, 0, 1)]); await shot("kh-last", at(14.9, 0.05, MillLongWay.MID + 0.4), at(17.6, 0.8, MillLongWay.MID))
	k.floe.full.fill(0); k.floe.turns += 1; await idle(3.0); await shot("ki-free", at(24.0, 0.05, MillLongWay.MID), at(40, 1.2, MillLongWay.MID)); await shot("kj-plant", at(49.4, 0.05, -17.2), at(47.0, 1.4, -13.0)); await shot("kj-bench", at(50.4, 0.05, -15.6), at(50.9, 1.15, -13.2)); await shot("kk-valves", at(50.4, 0.05, -16.4), at(51.9, 1.2, -19.6)); await shot("kl-slings", at(51.0, 0.05, -14.2), at(46.6, 1.6, -16.6))
	k.aft.gate = 1.0; await shot("km-seed", at(56.2, 0.05, -14.3), at(54.4, 1.4, -12.9))
	# The lamps come on one bay after another down the hold.
	if _only.is_empty() or "kn" in _only: await idle(4.5)
	await shot("kn-hold", at(55.6, 0.05, -16.5), at(110, 0.5, -16)); k.aft.leaves[0] = 1.0; k.aft.leaves[1] = 0.6; await shot("ko-leaf", at(59.8, 0.05, -23.2), at(66, 1.5, -25)); await shot("kp-floor", at(80.0, 0.05, -23.2), at(94, -2.0, -14))
	k.aft.leaves.fill(1.0); await shot("kq-leaves", at(90.0, 16.0, 24.0), at(80, 2, -16))
	k.fellow.free = true; k.fellow.home = true; k.fellow.x = 1.2; s.garden.sown = true; s.garden.wet = MillFloe.KG * 4.0; await shot("ga-wet", bed(-2.35, 5.4), bed(-2.35, 1.2, 0.6)); s.garden.wet = MillGarden.NEEDS; s.garden.plots.fill(0.3); await shot("gb-young", bed(-2.35, 5.4), bed(-2.35, 1.2, 0.6)); for n in MillGarden.PLOTS: s.garden.plots[n] = 1.0 - 0.1 * n
	await shot("gc-green", bed(-2.0, 7.4), bed(0, 0, 1.2)); s.garden.plots.fill(1.0); await shot("gd-ripe", bed(-2.0, 4.3), bed(-1.6, 1.4, 0.7)); k.fellow.x = 4.6; await idle(0.5); await shot("ge-mate", bed(k.fellow.x + 0.5, 6.4), bed(k.fellow.x, 4.0, 0.8)); await shot("gf-far", bed(2.2, 12.5), bed(0, 0, 1.6)); quit()
