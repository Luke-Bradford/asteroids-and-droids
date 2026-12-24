extends SceneTree
## The rock the ship is clamped to: its shape, what is in it, and what digging does.
## godot --headless --path game -s tests/rock.gd
var _bad := 0
var _good := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)


func _initialize() -> void:
	var t := Time.get_ticks_msec(); var r := MillGround.make(); print("  made in %d ms, %d points" % [Time.get_ticks_msec() - t, r.count()]); ok(Time.get_ticks_msec() - t < 6000, "made while the game loads")
	_lie(r); _shut(r); _inside(r); _ore(r); _dig(r); _hang(); _keeps(r)
	print("ROCK %d checks, %d failed" % [_good + _bad, _bad]); quit(1 if _bad else 0)


## Rock that ran past the hall's edge of the grid would have no face there, and be seen into like a shell.
func _shut(r: VoxelRock) -> void:
	var bare := 0
	for z in r.wide.z: for y in range(ceili(-MillGround.LOW.y / r.cell), r.wide.y): if r.depth[r.wide.x * (y + r.wide.y * z)] > 0.0: bare += 1
	ok(bare == 0, "the rock in the hall is closed on every side: %d open points" % bare)
	ok(not solid(r, Vector3(9.0, 0.3, 44.0)) and solid(r, Vector3(13.6, 0.1, 44.0)), "its rubble reaches into the hall, but not across the aisle")


func solid(r: VoxelRock, p: Vector3) -> bool: return r.depth_at(p - MillGround.MIDDLE) > 0.0
## The height of the ground under a place.
func ground(r: VoxelRock, x: float, z: float, from := 2.6) -> float:
	var y := from
	while y > MillGround.LOW.y and not solid(r, Vector3(x, y, z)): y -= 0.1
	return y


## Room for a droid standing: as high and as wide as its body.
func room(r: VoxelRock, p: Vector3, wide := 0.3, high := 1.4) -> bool:
	for o: Vector3 in [Vector3.ZERO, Vector3(wide, 0, 0), Vector3(-wide, 0, 0), Vector3(0, 0, wide), Vector3(0, 0, -wide)]:
		for k in 5: if solid(r, p + o + Vector3(0, high * (k + 0.5) / 5.0, 0)): return false
	return true


func _lie(r: VoxelRock) -> void:
	# Nothing of it is in the hall but the tongue, and low rubble round that.
	var stray := 0
	for z in range(1, 72): for y in range(0, 16): for x: float in [16.0, 18.0, 20.0, 21.5]: if absf(z - MillGround.TONGUE) > (6.2 if y < 1 and x < 19.0 else 3.6) and solid(r, Vector3(x, y + 0.3, z)): stray += 1
	ok(stray == 0, "none of it is in the hall but the tongue: %d" % stray)
	var out := ground(r, 25.0, MillGround.PORT); ok(out > -0.9 and out < 0.1, "a step down from the port: %.1f" % out)
	var worst := 0.0; for k in 20: var x := 25.0 + k * 0.5; var z := lerpf(MillGround.PORT, MillGround.DRIFT[0].z, smoothstep(26.0, 35.0, x)); var on := lerpf(MillGround.PORT, MillGround.DRIFT[0].z, smoothstep(26.0, 35.0, x + 0.5)); worst = maxf(worst, absf(ground(r, x, z) - ground(r, x + 0.5, on))); ok(worst < 0.55, "and a way that can be walked from there to the drift: %.2f" % worst)
	ok(solid(r, Vector3(20.0, 1.0, MillGround.TONGUE)), "the tongue fills the breach"); ok(ground(r, 20.0, MillGround.TONGUE, 9.0) < 5.4, "and leaves a gap over it: %.1f" % ground(r, 20.0, MillGround.TONGUE, 9.0)); ok(ground(r, 20.0, MillGround.TONGUE, 9.0) > 2.4, "too high to step on to")
	ok(solid(r, Vector3(46, 6, 20)), "a wall beyond"); ok(ground(r, 29.0, 3.0, 25.0) > 6.0 and ground(r, 29.0, 71.0, 25.0) > 6.0, "shut at both ends: %.1f %.1f" % [ground(r, 29.0, 3.0, 25.0), ground(r, 29.0, 71.0, 25.0)])


func _inside(r: VoxelRock) -> void:
	# The drift the crew cut can be walked, end to end.
	var way: Array = MillGround.DRIFT; var worst := 0
	for k in way.size() - 1:
		for s in 12: var p: Vector3 = (way[k] as Vector3).lerp(way[k + 1], s / 12.0); p.y = ground(r, p.x, p.z, p.y) + 0.15; if not room(r, p): worst += 1; print("    shut at ", p)
	ok(worst == 0, "the drift is open: %d shut" % worst); ok(room(r, MillGround.CHAMBER + Vector3(0, -1.0, 0), 1.2, 2.0), "and comes to a chamber")
	var narrow := 0; var open := 0; way = MillGround.BURROW
	for k in way.size() - 1:
		for s in 10:
			var p: Vector3 = (way[k] as Vector3).lerp(way[k + 1], (s + 0.5) / 10.0)
			if solid(r, p): narrow += 1
			elif not room(r, p - Vector3(0, 0.67, 0)): open += 1
	ok(narrow == 0, "something's burrow runs on from there: %d shut" % narrow); ok(open >= 10, "and a walker does not fit it: %d" % open)
	ok(not solid(r, MillGround.GEODE), "there is a hollow nobody has opened"); var shut := true
	for k in 200: var d := Vector3(cos(k * 2.4) * sqrt(1.0 - pow(k / 100.0 - 1.0, 2.0)), k / 100.0 - 1.0, sin(k * 2.4) * sqrt(1.0 - pow(k / 100.0 - 1.0, 2.0))); shut = shut and range(14).any(func(s: int) -> bool: return solid(r, MillGround.GEODE + d * s * 0.4))
	ok(shut, "shut all round")


func _ore(r: VoxelRock) -> void:
	var v := r.volumes(); print("  m3: ", v); for k in range(1, 4): ok(v[k] > 200.0, "enough %s: %.0f" % [MillGround.ORES[k], v[k]])
	ok(v[1] + v[2] + v[3] < v[0] * 0.25, "most of it is only rock")
	# Some of it shows where anyone would walk.
	var seen := {}
	for z in range(14, 60):
		for k in range(1, 9):
			var y := k * 0.4; var x := 24.0
			while x < 50.0 and not solid(r, Vector3(x, y, z)): x += 0.25
			if x < 50.0: seen[r.ore_at(Vector3(x + 0.3, y, z) - MillGround.MIDDLE)] = true
	ok(seen.has(1) and seen.has(2), "iron and copper show in the face: %s" % seen)
	var ice := 0; for k in 60: var d := Vector3(sin(k * 1.7), cos(k * 2.3), sin(k * 0.9 + 1.0)).normalized(); ice += _lined(r, d)
	ok(ice > 40, "the hollow is lined with ice: %d of 60" % ice)


func _lined(r: VoxelRock, d: Vector3) -> int:
	for s in 14: if solid(r, MillGround.GEODE + d * s * 0.4): return int(r.ore_at(MillGround.GEODE + d * (s * 0.4 + 0.2) - MillGround.MIDDLE) == 3)
	return 0


func _dig(r: VoxelRock) -> void:
	var at := Vector3(44.0, 1.0, 20.0) - MillGround.MIDDLE; ok(r.depth_at(at) > 0.6, "inside the wall"); r.dirty.clear(); var got := r.carve(at, 0.6); var all := got[0] + got[1] + got[2] + got[3]
	ok(absf(all - 4.0 / 3.0 * PI * 0.216) < 0.25, "a bite takes what a bite should: %.2f" % all); ok(r.depth_at(at) < 0.0, "and is gone"); ok(r.dirty.size() >= 1 and r.dirty.size() <= 8, "few pieces to draw again: %d" % r.dirty.size())
	var t := Time.get_ticks_usec(); var tris := 0; for b: Vector3i in r.dirty: var a := r.mesh_block(b.x, b.y, b.z); if not a.is_empty(): tris += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	print("  %d pieces drawn in %.1f ms, %d triangles" % [r.dirty.size(), (Time.get_ticks_usec() - t) / 1000.0, tris]); ok(tris > 20, "with a hole in them")


## Rock cut all round falls.
func _hang() -> void:
	var r := VoxelRock.blank(Vector3i(33, 33, 49), 0.5); r.depth.resize(r.count()); r.ore.resize(r.count()); var i := 0
	for z in 49: for y in 33: for x in 33: r.depth[i] = maxf(4.0 - y * 0.5, 1.2 - (Vector3(x, y, z) * 0.5 - Vector3(8, 8, 12)).length()); i += 1
	var at := (Vector3(8, 8, 12) - Vector3(8, 8, 12)); var t := Time.get_ticks_usec(); var g := r.loose_near(at, 5.0); print("  looked for loose rock in %.1f ms" % ((Time.get_ticks_usec() - t) / 1000.0)); ok(g.size() == 1, "one lump hangs in the air: %d" % g.size())
	if g.size() == 1: var fell := r.release(g[0]); ok(fell.got[0] > 4.0 and fell.got[0] < 9.0, "and falls whole: %.1f" % fell.got[0]); ok((fell.at as Vector3).length() < 0.3, "from where it was"); ok(r.loose_near(at, 5.0).is_empty(), "leaving none")
	ok(r.blocks() == Vector3i(2, 2, 3), "in pieces to suit: %s" % r.blocks())


func _keeps(r: VoxelRock) -> void:
	var text := r.cuts(); print("  one bite kept in %d letters" % text.length()); var again := MillGround.make(); var at := Vector3(44.0, 1.0, 20.0) - MillGround.MIDDLE; ok(again.depth_at(at) > 0.6, "the same rock every time"); ok(again.restore(text) and again.depth_at(at) < 0.0, "and the same hole in it")
	ok(not again.restore("nonsense"), "not cuts"); ok(not again.restore(Marshalls.raw_to_base64(PackedByteArray([1, 2, 3]).compress(FileAccess.COMPRESSION_ZSTD))), "nor cuts of some other rock")
