extends SceneTree
## The rocks the ship lies among: their shapes, what is in them, what digging does, and getting from one to the next.
## godot --headless --path game -s tests/rock.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	var t := Time.get_ticks_msec(); var r := MillGround.make(0); print("  made in %d ms, %d points" % [Time.get_ticks_msec() - t, r.count()]); ok(Time.get_ticks_msec() - t < 6000, "made while the game loads")
	_shapes(); _broken(); _faces(r); _dig(r); _hang(); _keeps(r); _belt(); _alone(); _lays(); _ways(); _belt_saves()
	print("ROCK %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## Each is a rock on its own, about the size it says, and of what it says.
func _shapes() -> void:
	for k in MillBelt.ROCKS.size():
		var about: Dictionary = MillBelt.ROCKS[k]; var t := Time.get_ticks_msec(); var r := MillGround.make(k, 2.0); var took := Time.get_ticks_msec() - t; var least := INF; var most := 0.0; ok(r.depth_at(Vector3.ZERO) > about.size * 0.3, "rock %d is solid in the middle" % k)
		for j in 200: var d := Vector3(cos(j * 2.4) * sqrt(1.0 - pow(j / 100.0 - 1.0, 2.0)), j / 100.0 - 1.0, sin(j * 2.4) * sqrt(1.0 - pow(j / 100.0 - 1.0, 2.0))); var far := r.raycast(d * 200.0, -d); if far > 0.0: least = minf(least, 200.0 - far); most = maxf(most, 200.0 - far)
		ok(most < about.size * 1.25 and most > about.size * 0.85 and least > about.size * 0.22 and least < about.size * 0.75, "and no ball: %.0f to %.0f" % [least, most]); ok(VoxelRock.loose(r.depth, r.wide).is_empty(), "all in one piece")
		var v := r.volumes(); var all := v[0] + v[1] + v[2] + v[3]; print("  rock %d in %d ms: iron %.1f%% copper %.1f%% ice %.1f%%" % [k, took, v[1] / all * 100, v[2] / all * 100, v[3] / all * 100])
		ok((v[2] > v[1]) == (about.copper > 0.5) or absf(about.copper - 0.5) < 0.06, "copper or iron, as it says"); ok(v[1] + v[2] + v[3] < all * 0.5 and v[1] + v[2] > all * 0.03, "most of it only rock"); ok((v[3] / all > 0.015) == (about.ice > 0.12), "ice where there should be")


## Broken stone and no cloud: boulders stand out of it, and stones lie on it that go when the ground does.
func _broken() -> void:
	var r := MillGround.make(1)
	var g := MillGround.new(MillBelt.ROCKS[1]); ok(g.boulders.size() > 40, "%d boulders" % g.boulders.size()); var proud := 0
	for b in g.boulders: proud += int(r.depth_at(b.at + b.at.normalized() * b.size * 0.35) > 0.0)
	ok(proud > g.boulders.size() * 0.7, "that stand out of it: %d" % proud)
	var t := Time.get_ticks_msec(); var s := g.stones(r); print("  %d stones in %d ms" % [s.size(), Time.get_ticks_msec() - t]); ok(s.size() > 1500, "and stones: %d" % s.size()); var off := 0; var big := 0
	for e: Transform3D in s: off += int(absf(r.depth_at(e.origin)) > 0.6); big += int(e.basis.get_scale().x > 0.4)
	ok(off < s.size() * 0.02, "all of them on it: %d are not" % off); ok(big > 20 and big < s.size() / 3, "more small than big: %d" % big)
	var at: Vector3 = s[0].origin; var near := s.filter(func(e: Transform3D) -> bool: return e.origin.distance_to(at) < 2.0).size(); r.carve(at, 3.0); ok(near > 0 and s.filter(func(e: Transform3D) -> bool: return e.origin.distance_to(at) < 2.0 and MillGround.rests(r, e)).is_empty(), "cut the ground from under %d, and they are gone" % near)


## What the lance can be laid on: iron where it was left, copper and ice for whoever turns it.
func _faces(r: VoxelRock) -> void:
	var it := MillIntake.new(); var from := MillIntake.SEAT - MillBelt.new().middle(0); var t := r.raycast(from, it.way(), 300.0); ok(t > 80.0 and t < 125.0, "it is laid on rock, %.0f m off" % t); var seen := {0: 0, 1: 0, 2: 0, 3: 0}; var best := Vector2.ZERO; var near := INF
	for y in 60:
		for x in 60:
			it.laid = Vector2(lerpf(-0.26, 0.26, x / 59.0), lerpf(-0.22, 0.24, y / 59.0)); var d := it.way(); var far := r.raycast(from, d, 300.0); if far < 0.0: continue
			var kind := r.ore_at(from + d * (far + 0.5)); seen[kind] += 1; if kind == 1 and it.laid.length() < near and [Vector2(0.008, 0), Vector2(-0.008, 0), Vector2(0, 0.008), Vector2(0, -0.008)].all(func(o: Vector2) -> bool: var e := it.way(o); var f := r.raycast(from, e, 300.0); return f > 0.0 and r.ore_at(from + e * (f + 0.5)) == 1): near = it.laid.length(); best = it.laid
	it.laid = best; print("  of what faces the ship: ", seen, "; iron nearest the middle at ", MillIntake.SEAT + it.way() * r.raycast(from, it.way(), 300.0))
	ok(seen[1] > 40 and seen[2] > 25 and seen[3] > 25 and seen[0] > 600, "iron, copper and ice all show"); var on := 0; it.laid = MillIntake.aim_of(MillIntake.MARK); for k in 12: var d := it.way(Vector2(sin(k * 2.4), cos(k * 1.7)) * 0.008); var far := r.raycast(from, d, 300.0); on += int(far > 0.0 and r.ore_at(from + d * (far + 0.5)) == 1)
	ok(on >= 7, "it was left on iron: %d of 12" % on)


func _dig(r: VoxelRock) -> void:
	var at := Vector3(0, 0, 0); r.dirty.clear(); var got := r.carve(at, MillIntake.WIDE); var all := got[0] + got[1] + got[2] + got[3]
	ok(absf(all - 4.0 / 3.0 * PI * pow(MillIntake.WIDE, 3.0)) < 3.0, "a bite takes what a bite should: %.1f" % all); ok(r.depth_at(at) < 0.0, "and is gone"); ok(r.dirty.size() >= 1 and r.dirty.size() <= 8, "few pieces to draw again: %d" % r.dirty.size())
	var t := Time.get_ticks_usec(); var tris := 0; for b: Vector3i in r.dirty: var a := r.mesh_block(b.x, b.y, b.z); if not a.is_empty(): tris += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	print("  %d pieces drawn in %.1f ms, %d triangles" % [r.dirty.size(), (Time.get_ticks_usec() - t) / 1000.0, tris]); ok(tris > 20, "with a hole in them")


## Rock cut all round comes loose.
func _hang() -> void:
	var r := VoxelRock.blank(Vector3i(33, 33, 49), 0.5); r.depth.resize(r.count()); r.ore.resize(r.count()); var i := 0
	for z in 49: for y in 33: for x in 33: r.depth[i] = maxf(4.0 - y * 0.5, 1.2 - (Vector3(x, y, z) * 0.5 - Vector3(8, 8, 12)).length()); i += 1
	var at := Vector3.ZERO; var g := r.loose_near(at, 5.0); ok(g.size() == 1, "one lump hangs by itself: %d" % g.size())
	if g.size() == 1: var fell := r.release(g[0]); ok(fell.got[0] > 4.0 and fell.got[0] < 9.0, "and comes away whole: %.1f" % fell.got[0]); ok((fell.at as Vector3).length() < 0.3, "from where it was"); ok(r.loose_near(at, 5.0).is_empty(), "leaving none")


func _keeps(r: VoxelRock) -> void:
	var text := r.cuts(); print("  one bite kept in %d letters" % text.length()); var again := MillGround.make(0); ok(again.depth_at(Vector3.ZERO) > 0.6, "the same rock every time"); ok(again.restore(text) and again.depth_at(Vector3.ZERO) < 0.0, "and the same hole in it")
	ok(not again.restore("nonsense"), "not cuts"); ok(not again.restore(Marshalls.raw_to_base64(PackedByteArray([1, 2, 3]).compress(FileAccess.COMPRESSION_ZSTD))), "nor cuts of some other rock")


func _belt() -> void:
	var b := MillBelt.new(); ok(not b.going() and b.here == 0, "it lies at the first")
	for k in MillBelt.SHOAL: b.ship = MillBelt.berth(k); var m := b.middle(k); ok(absf(m.x - float(MillBelt.ROCKS[k].size) - MillGround.HULL - MillBelt.GAP) < 0.01 and absf(m.z - MillGround.MOUTH) < 0.01, "rock %d stands off the throat" % k)
	b = MillBelt.new(); ok(b.go(0) != "" and b.go(-1) != "" and b.go(99) != "", "nowhere to go"); ok(b.go(1) == "" and b.going(), "off to another"); ok(b.go(2) != "", "one at a time"); var t := 0.0; var fast := 0.0; var was := b.ship; var came := 0
	while b.going() and t < 400.0: came += int(b.step(0.1)); fast = maxf(fast, was.distance_to(b.ship) / 0.1); was = b.ship; t += 0.1
	ok(b.here == 1 and came == 1 and t > 20.0 and t < 90.0, "there in %.0f s" % t); ok(fast <= MillBelt.PACE * 1.01, "gently: %.1f m a second" % fast); ok(b.ship == MillBelt.berth(1), "and lies still")
	var sees := b.along(MillIntake.SEAT, Vector3.RIGHT); ok(sees.get("rock", -1) == 1 and absf(sees.far - MillBelt.GAP) < 12.0, "straight out is the one it is at"); var next := b.along(MillIntake.SEAT, (b.middle(2) - MillIntake.SEAT).normalized()); ok(next.get("rock", -1) == 2 and next.far > 150.0, "and beyond it the next: %s" % next); ok(b.along(MillIntake.SEAT, Vector3.LEFT).is_empty(), "nothing the other way")


## What lies elsewhere lies by itself, clear of her and of whatever else is there, where the lance and a line both reach it.
func _alone() -> void:
	var b := MillBelt.new(); var seen := {}; ok(MillBelt.ROCKS.slice(0, MillBelt.SHOAL).all(func(o: Dictionary) -> bool: return not o.has("by")), "the first are the Shoal's")
	for k in range(MillBelt.SHOAL, MillBelt.ROCKS.size()):
		var by: String = MillBelt.ROCKS[k].by; var r: float = MillBelt.ROCKS[k].size * 1.25; ok(by in MillVoyage.PLACES and by != "shoal" and not seen.has(by), "%s has one" % by); seen[by] = true; b.aways = {by: Vector3.ZERO}; ok(b.settle(by) and b.here == k and not b.settle(by) and not b.going(), "she lies at it");
		b = MillBelt.new(); b.aways = {by: Vector3.ZERO}; b.off = MillBelt.FARTHEST; b.settle(by); var m := b.middle(k); ok(m.x - r - MillGround.HULL > 40.0, "clear of her: %.0f m" % (m.x - r - MillGround.HULL)); ok(MillReel.EYE.distance_to(m) - MillBelt.ROCKS[k].size * 0.8 < MillReel.LONG, "a line reaches: %.0f m" % (MillReel.EYE.distance_to(m) - MillBelt.ROCKS[k].size * 0.8))
		var w := MillIntake.aim_of(m); ok(absf(w.x) < MillIntake.SIDE and w.y > MillIntake.DOWN and w.y < MillIntake.UP and b.along(MillIntake.SEAT, (m - MillIntake.SEAT).normalized()).get("rock", -1) == k, "and the lance"); ok(b.go(k) != "", "it is the only one"); ok(MillBelt.sound(b.save()), "it can be kept"); var c := MillBelt.new(); c.restore(JSON.parse_string(JSON.stringify(b.save()))); ok(c.here == k and c.lay == 0 and c.ship == MillBelt.berth(0), "and is taken up"); ok(b.settle("shoal") and b.here == 0, "and the Shoal is as she left it")
	ok(not MillBelt.sound({"here": 0, "bound": MillBelt.SHOAL, "went": 0.0}) and not MillBelt.sound({"here": 0, "bound": 0, "went": 1.0, "lay": MillBelt.SHOAL}), "there is no sidling from one place to another"); ok((MillKettle.PLACE - MillBelt.FORE).length() > 100.0 and absf(MillBelt.FORE.z - MillTurn.PLACE.z) > 60.0, "and nothing else is in its way")


## The ship turns its lance on what it has come to.
func _lays() -> void:
	var s := MillSim.new_game(); s.belt.go(1); s.intake.laid = MillIntake.aim_of(s.belt.middle(1)); var k := 0; while s.belt.going() and k < 4000: s.step(0.1); k += 1
	ok(s.belt.here == 1 and s.flags.has("moved") and s.events.any(func(e: Dictionary) -> bool: return e.what == "berthed"), "it says it is there"); ok(s.intake.laid.is_equal_approx(MillIntake.aim_of(s.belt.middle(1))), "and the lance is laid on it: %s" % s.intake.laid)


## Wherever it goes from wherever it is, no rock comes near the ship; and from each some other can be pointed at.
func _ways() -> void:
	var near := INF; var reach := {}; var b := MillBelt.new()
	for a in MillBelt.SHOAL:
		b.ship = MillBelt.berth(a); reach[a] = []
		for k in MillBelt.SHOAL: var w := MillIntake.aim_of(b.middle(k)); if k != a and absf(w.x) < MillIntake.SIDE and w.y > MillIntake.DOWN and w.y < MillIntake.UP and b.along(MillIntake.SEAT, (b.middle(k) - MillIntake.SEAT).normalized()).rock == k: reach[a].append(k)
		for c in MillBelt.SHOAL:
			for s in 41: b.ship = MillBelt.berth(a).lerp(MillBelt.berth(c), s / 40.0); for k in MillBelt.SHOAL: near = minf(near, b.middle(k).x - float(MillBelt.ROCKS[k].size) * 1.25 - MillGround.HULL)
	ok(near > 20.0, "nothing passes nearer than %.0f m" % near); print("  to be pointed at from each: ", reach); var got := {0: true}; var todo: Array = [0]
	while not todo.is_empty(): for k: int in reach[todo.pop_back()]: if not got.has(k): got[k] = true; todo.append(k)
	ok(got.size() == MillBelt.SHOAL, "every rock can be come to: %d" % got.size()); ok(reach.values().all(func(l: Array) -> bool: return not l.is_empty()), "and left")


func _belt_saves() -> void:
	var b := MillBelt.new(); b.go(4); for k in 100: b.step(0.1)
	var d: Variant = JSON.parse_string(JSON.stringify(b.save())); var c := MillBelt.new(); ok(MillBelt.sound(d), "kept"); c.restore(d); ok(c.bound == 4 and c.here == 0 and c.ship.distance_to(b.ship) < 0.01, "half way there still")
	for bad: Array in [["here", -1], ["here", 99], ["bound", 1.5], ["bound", "x"], ["went", NAN], ["went", null]]: var e: Dictionary = (d as Dictionary).duplicate(); e[bad[0]] = bad[1]; ok(not MillBelt.sound(e), "refused: %s" % [bad])
	ok(not MillBelt.sound([]) and not MillBelt.sound(null), "nor what is no belt at all")
