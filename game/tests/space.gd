extends SceneTree
## The matter asteroids are made of, and the rules of the field round the ship.
## Run: godot --headless --path game -s tests/space.gd   Add PART=1, 2 or 3 for one third of it.

var _done := 0
var _failed := 0


func check(ok: bool, what: String) -> bool:
	_done += 1
	if not ok: _failed += 1; print("FAIL ", what)
	return ok


func rock(build := "solid", s := 5, radius := 40.0) -> VoxelRock: return VoxelRock.generate({"seed": s, "radius": radius, "kind": "iron", "build": build, "rich": 0.5})


func _initialize() -> void:
	var part := OS.get_environment("PART")
	if part in ["", "1"]: matter(); shapes(); cutting(); freeing(); keeping()
	if part in ["", "2"]: flying(); sensing()
	if part in ["", "3"]: mining(); slicing(); saving()
	print("SPACE %d checks, %d failed" % [_done, _failed]); quit(1 if _failed else 0)


func matter() -> void:
	var a: Variant = rock(); var b: Variant = rock()
	check(a.depth == b.depth and a.ore == b.ore, "the same seed makes the same rock"); check(a.depth != rock("solid", 6).depth, "another seed makes another")
	for build: String in ["solid", "rubble", "hollow"]:
		for s in 4:
			var r: Variant = rock(build, s); var v: Variant = r.volumes(); var ball := 4.0 / 3.0 * PI * pow(r.radius, 3)
			check(VoxelRock.loose(r.depth).is_empty(), "%s %d is one body" % [build, s]); check(v[0] + v[1] + v[2] + v[3] > ball * 0.12, "%s %d has bulk: %d%%" % [build, s, (v[0] + v[1] + v[2] + v[3]) * 100 / ball]); check(v[1] > 200.0, "%s %d holds iron" % [build, s])
	var h: Variant = rock("hollow"); check(h.volumes()[3] > 50.0, "a hollow rock is lined with crystal")


func shapes() -> void:
	var r: Variant = rock(); var hits := 0
	for k in 200:
		var dir := Vector3(sin(k * 2.4) * cos(k * 0.7), sin(k * 0.7), cos(k * 2.4) * cos(k * 0.7)).normalized(); var from := dir * 150.0; var t: Variant = r.raycast(from, -dir)
		if t < 0.0: continue
		hits += 1
		if absf(r.depth_at(from - dir * t)) > r.cell * 0.5: check(false, "ray %d stops at the surface, not %.2f m into it" % [k, r.depth_at(from - dir * t)])
	check(hits > 190, "rays at the middle hit: %d" % hits); check(r.raycast(Vector3(0, 0, 200), Vector3(0, 0, 1)) < 0.0, "a ray going away misses"); check(r.raycast(Vector3(0, 0, 200), Vector3(0, 0, -1), 20.0) < 0.0, "and so does one too short")
	# Every edge of the surface must be shared by exactly two triangles, across blocks too.
	var edges := {}; var tris := 0; var wrong := 0
	for k in 125:
		var m: Variant = r.mesh_block(k % 5, k / 5 % 5, k / 25)
		if m.is_empty(): continue
		var p: PackedVector3Array = m[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = m[Mesh.ARRAY_NORMAL]; var ids: PackedInt32Array = m[Mesh.ARRAY_INDEX]; tris += ids.size() / 3
		for t in range(0, ids.size(), 3):
			var face := (p[ids[t + 2]] - p[ids[t]]).cross(p[ids[t + 1]] - p[ids[t]])
			if face.length() > 0.01 and face.dot(n[ids[t]] + n[ids[t + 1]] + n[ids[t + 2]]) < 0.0: wrong += 1
			for e in 3:
				var u := Vector3i((p[ids[t + e]] * 500.0).round()); var v := Vector3i((p[ids[t + (e + 1) % 3]] * 500.0).round())
				if u == v: continue
				var key := [u, v] if u < v else [v, u]; edges[key] = edges.get(key, 0) + 1
	var torn := edges.values().filter(func(c: int) -> bool: return c % 2 == 1).size()
	check(tris > 8000, "the surface has %d triangles" % tris); check(torn == 0, "and no holes: %d torn edges" % torn); check(wrong < tris * 0.01, "facing outward: %d wrong" % wrong)


func cutting() -> void:
	var r: Variant = rock(); var before: Variant = r.volumes(); var t: Variant = r.raycast(Vector3(0, 0, 150), Vector3(0, 0, -1)); var at := Vector3(0, 0, 150 - t); r.dirty.clear()
	var got: Variant = r.carve(at, 4.0); var after: Variant = r.volumes(); var gone := 0.0; var counted := 0.0
	for k in 4: gone += before[k] - after[k]; counted += got[k]
	check(gone > 60.0 and absf(gone - counted) < gone * 0.35, "a cut takes out about what it says: %.0f and %.0f" % [gone, counted]); check(r.raycast(Vector3(0, 0, 150), Vector3(0, 0, -1)) > t + 2.5, "and leaves a hole there")
	check(not r.dirty.is_empty() and r.dirty.size() <= 8, "only %d blocks need drawing again" % r.dirty.size()); check(r.carve(Vector3(500, 0, 0), 4.0) == PackedFloat32Array([0, 0, 0, 0]), "cutting empty space takes nothing")


func freeing() -> void:
	var r: Variant = rock(); var best := Vector3.ZERO; var far := 0.0
	for i in r.depth.size():
		if r.depth[i] <= 0.0: continue
		var p: Variant = (Vector3(i % r.N, i / r.N % r.N, i / (r.N * r.N)) - Vector3.ONE * 40.0) * r.cell
		if p.length() > far: far = p.length(); best = p
	# Saw off the end that sticks out furthest.
	var dir := best.normalized(); var side := dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized(); var up := dir.cross(side); var total: Variant = r.volumes()
	for a in range(-24, 25):
		for b in range(-24, 25): r.carve(best - dir * 11.0 + side * a * 1.6 + up * b * 1.6, 2.2)
	var groups: Variant = VoxelRock.loose(r.depth); check(groups.size() >= 1, "sawing the end off sets it loose")
	if groups.is_empty(): return
	var big: Variant = groups[0]
	for g in groups: big = g if g.size() > big.size() else big
	var piece: Variant = r.release(big); var kept: Variant = r.volumes(); check(piece.size > 3.0 and (piece.at as Vector3).distance_to(best) < 16.0, "the piece is where it was cut: %.0f m across" % piece.size)
	check(total[0] + total[1] > kept[0] + kept[1], "and the rock is lighter for it"); check(r.release(big).is_empty(), "it cannot be freed twice")


func keeping() -> void:
	var r: Variant = rock(); check(r.cuts() == "", "an untouched rock saves as nothing"); r.carve(Vector3(0, 0, 150 - r.raycast(Vector3(0, 0, 150), Vector3(0, 0, -1))), 5.0); var text: Variant = r.cuts(); var s: Variant = rock(); check(s.restore(text), "cuts restore")
	var off := 0
	for i in r.depth.size():
		if (r.depth[i] > 0.0) != (s.depth[i] > 0.0): off += 1
	check(off < 6, "to the same shape: %d points differ" % off); check(text.length() < 40000, "in %d letters" % text.length())
	for bad: String in ["zzzz", "AAAA", "!!", text.substr(0, 40)]: check(not rock().restore(bad), "damaged cuts are refused: " + bad.substr(0, 8))


# --- the field ---------------------------------------------------------------

const GEAR := {"drive": 1.0, "radar": 1.0, "laser": 1.0, "tractor": 1.0, "coils": false, "room": 120.0}


func field() -> Field: var f := Field.new(); f.wait = true; return f


func run(f: Field, seconds: float, until := Callable(), gear := GEAR) -> bool:
	var t := 0.0
	while t < seconds:
		f.step(1.0 / 30.0, gear); t += 1.0 / 30.0
		if until.is_valid() and until.call(): return true
	return not until.is_valid()


## A direction from the ship at which the beam would meet this ore, or zero.
func find_ore(f: Field, ore: String) -> Vector3:
	var o := f.to_ship(f.place(f.rocks[f.target])); var r: float = f.rocks[f.target].radius
	for k in 900:
		var dir := (o + Vector3(sin(k * 2.4), cos(k * 2.4), 0) * r * sqrt(k / 900.0) - Field.MUZZLE).normalized(); var hit := f.trace(Field.MUZZLE, dir)
		if hit.get("ore", "") == ore and hit.rock == f.target: return dir
	return Vector3.ZERO


func flying() -> void:
	var f := field(); check(f.rocks.size() == Field.COUNT + 1, "the field is full"); var tall := 0
	for r in f.rocks:
		if absf((r.home as Vector3).y) > 100.0: tall += 1
	check(tall > 8, "and has height: %d rocks well above or below" % tall)
	for v: Vector3 in [Vector3(3, 4, 5), Vector3(-90, 12, 7)]: f.pos = Vector3(5, 6, 7); f._lie(1.1, -0.4, 0.3); check(f.to_ship(f.to_world(v)).distance_to(v) < 0.001, "ship and world space agree")
	f = field(); f.steer(1.0, 0.0); run(f, 6); check(f.pos.z < -60.0 and absf(f.pos.x) < 1.0, "ahead is ahead"); f.steer(0.0, 1.0); run(f, 3); check(f.heading > 0.5, "starboard turns to starboard"); f.steer(1.0, 0.0, 1.0); run(f, 4); check(f.pitch > 0.4 and f.vel.y > 5.0, "nose up climbs")
	f = field(); f.steer(0.0, 0.0, 0.0, -1.0); run(f, 5); check(f.pos.y < -20.0 and f.pitch == 0.0, "sinking keeps her level"); f.all_stop(); run(f, 6); check(f.speed() < 0.1, "all stop stops her")
	f.steer(1.0, 0.0); run(f, 5); var v := f.vel; f.all_stop(); run(f, 5, Callable(), GEAR.merged({"drive": 0.0}, true)); check(f.vel.is_equal_approx(v), "with no drive she coasts")
	f = field(); check(not f.set_course(0), "no course to something never heard"); f.sweep(); run(f, 12); check(f.rocks[1].known and f.set_course(1), "a sweep finds it")
	check(run(f, 120, func() -> bool: return f.holding == 1), "the autopilot gets there, and up to it"); check(absf(f.pos.y - f.place(f.rocks[1]).y) < 110.0 and absf(f.pos.distance_to(f.place(f.rocks[1])) - f.standoff(f.rocks[1])) < 6.0, "and parks at the right distance")
	run(f, 20); check(f.ahead().dot((f.place(f.rocks[1]) - f.pos).normalized()) > 0.99, "bow on to it"); var arm := f.pos - f.place(f.rocks[1]); f.keep_face = false; f.circle(Vector2i(0, 1)); run(f, 6); var up := f.pos - f.place(f.rocks[1]); check(up.normalized().y > arm.normalized().y + 0.2, "it can be gone over"); run(f, 60); check(f.ahead().dot((f.place(f.rocks[1]) - f.pos).normalized()) > 0.99 and up.angle_to(f.pos - f.place(f.rocks[1])) > 1.0, "and on past the top, bow still on it")
	f.circle(Vector2i(1, 0)); arm = f.pos - f.place(f.rocks[1]); run(f, 6); check(arm.angle_to(f.pos - f.place(f.rocks[1])) > 0.15, "and round")
	f.circle(Vector2i.ZERO); run(f, 2); f.keep_face = true; var spot := f.pose(f.rocks[1]); run(f, 40); var now := f.pose(f.rocks[1]); check(spot.origin.distance_to(now.origin) < 0.5 and (spot.basis.x - now.basis.x).length() < 0.02 and (spot.basis.y - now.basis.y).length() < 0.02, "keeping face, the rock stands still before her")
	f.steer(1.0, 0.0); run(f, 40); check(absf(f.roll) < 0.01 and absf(f.pitch) <= Field.STEEP + 0.01, "under way she rights herself"); check(f.pos.distance_to(f.place(f.rocks[1])) >= (f.rocks[1].radius as float) * 1.3 + 31.0, "she cannot be driven into it")


func sensing() -> void:
	var f := field(); check(not f.rocks.any(func(r: Dictionary) -> bool: return r.known), "nothing is known at first"); f.sweep(); run(f, 12); var known := f.rocks.filter(func(r: Dictionary) -> bool: return r.known); check(known.size() >= 4 and known.size() < Field.COUNT, "a sweep hears some of it: %d" % known.size()); check(not f.rocks[-1].known, "but not the other ship")
	f.sweep(true); run(f, 12); check(f.flags.has("signal") and f.rocks[-1].known, "a deep sweep does"); var r := f.rocks[0]; var off := f.seen_at(r).distance_to(f.place(r)); run(f, 40); check(f.seen_at(r).distance_to(f.place(r)) < maxf(0.5, off), "a contact firms up as it is listened to")
	f.pos = Vector3.ZERO; var hid := f.rocks[1]; hid.drift = Vector3.ZERO; r.drift = Vector3.ZERO; hid.home = Vector3(0, 0, -700); r.home = Vector3(0, 0, -300); check(f.shadowed(hid) and not f.shadowed(r), "a rock hides what is behind it from radar")
	f = field(); f.sweep(); run(f, 10); f.target = 0; f.lidar = true; f.pos = f.place(f.rocks[0]) + Vector3(0, 0, 800); run(f, 2); check(f.rocks[0].cloud.is_empty(), "lidar cannot reach far"); f.set_course(0); run(f, 120, func() -> bool: return f.holding == 0); f.keep_face = false; run(f, 4); r = f.rocks[0]; var m := f.matter[0]; var worst := 0.0; var front := 0
	for p: Vector3 in r.cloud: worst = maxf(worst, absf(m.depth_at(p)))
	check(r.cloud.size() > 1500 and worst < m.cell, "near by it measures the true surface: %d points, worst %.2f m out" % [r.cloud.size(), worst]); var part: float = r.shape; check(part < 0.8, "but only the side in view: %d%%" % (part * 100)); f.circle(Vector2i(1, 0)); run(f, 60); check(r.shape > part + 0.15 and r.cloud.size() <= Field.CLOUD, "going round shows more: %d%%" % (r.shape * 100))
	check(r.weighed >= 1.0 and absf(r.tonnes - VoxelRock.tonnes(m.volumes())) < 1.0, "holding by it weighs it: %s" % Field.mass_text(r.tonnes)); check(f.verdict(r).contains("solid"), "a solid rock reads as solid"); r.build = "hollow"; check(f.verdict(r).contains("hollow"), "a hollow one as light")


func mining() -> void:
	var f := field(); var got := {}; f.landed.connect(func(o: String, n: float) -> void: got[o] = got.get(o, 0.0) + n); f.sweep(); run(f, 10); f.set_course(0); run(f, 120, func() -> bool: return f.holding == 0); run(f, 5)
	var dir := find_ore(f, "iron"); check(dir != Vector3.ZERO, "iron can be reached from where the ship parks"); f.fire(dir, true); run(f, 0.3); check(not f.beam.on and f.charge > 0.2, "the capacitors wind up first"); run(f, 1.0); check(f.beam.on and f.beam.rock == 0, "then it fires")
	run(f, 1.5); check(f.rocks[0].tasted.has("iron"), "the glow says what it is"); check(run(f, 30, func() -> bool: return f.overheated), "it overheats if it is never rested"); check(not f.beam.on or f.overheated, "and stops"); check(run(f, 20, func() -> bool: return not f.overheated), "then cools"); f.fire(dir, false)
	var burnt: float = got.get("iron", 0.0) + f.chunks.size(); var before := VoxelRock.tonnes(f.matter[0].volumes()); check(before < VoxelRock.tonnes(VoxelRock.generate({"seed": f.rocks[0].seed, "radius": f.rocks[0].radius, "kind": "iron", "build": "solid", "rich": f.rocks[0].rich}).volumes()), "matter is gone from the rock")
	# Cut a lump free by hand and let the tractor have it.
	var m := f.matter[0]; var best := Vector3.ZERO; var away := (f.turn_of(f.rocks[0]).transposed() * (f.pos - f.place(f.rocks[0]))).normalized()
	for i in m.depth.size():
		var p := (Vector3(i % 81, i / 81 % 81, i / 6561) - Vector3.ONE * 40.0) * m.cell
		if m.depth[i] > 0.0 and p.dot(away) > best.dot(away): best = p
	var side := away.cross(Vector3.UP).normalized(); var up := away.cross(side)
	for a in range(-24, 25):
		for b in range(-24, 25): m.carve(best - away * 9.0 + side * a * 1.5 + up * b * 1.5, 2.0)
	f._cut_since_sift[0] = true; run(f, 1); check(f.flags.has("freed") and f.chunks.size() > 0, "a piece cut through comes loose as %d lumps" % f.chunks.size()); var loads := 0.0
	for c in f.chunks: loads += c.amount
	check(run(f, 90, func() -> bool: return f.chunks.is_empty()), "the tractor brings it all in"); var total := 0.0
	for o: String in got: total += got[o]
	check(total >= loads and loads > burnt * 2.0, "for far more than burning gave: %d loads against %d" % [loads, burnt])
	f.chunks.append({"id": 1, "ore": "iron", "amount": 5.0, "size": 2.0, "at": f.to_world(Vector3(0, 0, -40)), "drift": Vector3.ZERO}); run(f, 10, Callable(), GEAR.merged({"room": 3.0}, true)); check(f.chunks.size() == 1, "a full hold takes no more"); check(f.trace(Field.MUZZLE, Vector3(0, 0, 1)).is_empty(), "nothing behind to hit")



## With nothing but the beam, from where the ship parks: cut across the top edge of a rock.
func slicing() -> void:
	var f := field(); var iron := [0.0]; f.landed.connect(func(o: String, n: float) -> void: iron[0] += n if o != "gravel" else 0.0); f.sweep(); run(f, 10); f.set_course(0); run(f, 120, func() -> bool: return f.holding == 0); run(f, 5)
	var o := f.to_ship(f.place(f.rocks[0])); var top := -99.0; var at := 0.0
	for x in range(-40, 41, 2):
		for y in range(0, 60):
			if y > top and not f.trace(Field.MUZZLE, (o + Vector3(x, y, 0) - Field.MUZZLE).normalized()).is_empty(): top = y; at = x
	var began := f.time; var x := at - 26.0
	while x < at + 26.0 and not f.flags.has("freed") and f.time - began < 600.0:
		var dir := (o + Vector3(x, top - 7.0, 0) - Field.MUZZLE).normalized()
		if f.trace(Field.MUZZLE, dir).is_empty(): x += 1.0; continue
		f.fire(dir, not f.overheated); run(f, 0.2)
	f.fire(f.aim, false); run(f, 3); check(f.flags.has("freed"), "the beam alone can slice a piece off"); var took := f.time - began; run(f, 90); check(took < 300.0, "in %.0f seconds, for %d loads of ore" % [took, iron[0]]); print("     slicing took %.0f s for %d loads of ore" % [took, iron[0]])


func saving() -> void:
	var f := field(); f.sweep(); run(f, 10); f.set_course(0); run(f, 120, func() -> bool: return f.holding == 0); var dir := find_ore(f, "iron"); f.fire(dir, true); run(f, 5); f.fire(dir, false); run(f, 1); var text := JSON.stringify(f.to_save()); var raw: Variant = JSON.parse_string(text); check(Field.fits(raw), "a save is accepted"); var g := field(); g.restore(raw)
	check(g.pos.distance_to(f.pos) < 0.01 and g.rocks[0].known and g.holding == 0 and g.rocks[0].tasted.has("iron"), "and comes back"); var a := f.stuff(0).volumes(); var b := g.stuff(0).volumes(); check(absf(a[1] - b[1]) < 40.0, "with what was cut still gone"); check(text.length() < 60000, "in %d letters" % text.length())
	for spoil: Callable in [func(d: Dictionary) -> void: d.erase("pos"), func(d: Dictionary) -> void: d.pos = [1, "a", 2], func(d: Dictionary) -> void: d.target = 900.0, func(d: Dictionary) -> void: d.rocks.pop_back(), func(d: Dictionary) -> void: d.rocks[2].cuts = 4.0, func(d: Dictionary) -> void: d.rocks[1].tasted = ["gold"], func(d: Dictionary) -> void: d.lamps = "yes", func(d: Dictionary) -> void: d.heat = "hot"]:
		var d: Dictionary = JSON.parse_string(text); spoil.call(d); check(not Field.fits(d), "a spoiled save is refused")
	check(not Field.fits(null) and not Field.fits([]), "and so is nonsense")
	# The same field, with its threads.
	var h := Field.new(); h.pos = h.place(h.rocks[0]) + Vector3(0, 0, 150); var t := Time.get_ticks_msec()
	while h.stuff(0) == null and Time.get_ticks_msec() - t < 8000: OS.delay_msec(10)
	check(h.matter.has(0) and h.matter[0].depth == field().stuff(0).depth, "a thread makes the same rock"); h.step(0.03, GEAR); h.close(); check(h._making.is_empty() and h._sifting.is_empty(), "threads are waited for")
