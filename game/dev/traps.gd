extends "res://tests/mill_play.gd"
## Where can a droid get to that it cannot get out of again? Every spot in BOX it can reach from FROM is walked and jumped out of in eight directions by the game's own walking code.
## AAD_SANDBOX=1 FROM=10,0.05,44 BOX=8,-1,36,24,12,52 GRID=0.35 godot --headless -s dev/traps.gd
const DT := 1.0 / 60.0
var grid := 0.35; var box_ := AABB(); var at_ := {}; var from_ := {}; var ways := {}


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g; await frames(20)
	grid = float(OS.get_environment("GRID")) if OS.has_environment("GRID") else 0.35
	var b := OS.get_environment("BOX").split_floats(","); box_ = AABB(Vector3(b[0], b[1], b[2]), Vector3(b[3] - b[0], b[4] - b[1], b[5] - b[2])); var f := OS.get_environment("FROM").split_floats(",")
	g.sim.flags.ground = true; g.dread.wait = 9999.0; await put(Vector3(f[0], f[1], f[2])); await idle(0.5); g.set_physics_process(false); g.set_process(false)
	var first := _key(g.body.position); at_[first] = g.body.position; from_[first] = {}; var line: Array = [first]; var t := Time.get_ticks_msec(); key(KEY_W, true); await physics_frame; await physics_frame
	while not line.is_empty():
		var n: Vector3i = line.pop_front()
		for k in 16:
			var p := _goes(at_[n], k * PI / 4.0, k >= 8); if p.distance_to(at_[n]) > 0.9: ways[n] = int(ways.get(n, 0)) + 1
			if not box_.has_point(p): continue
			var m := _key(p); if not at_.has(m): at_[m] = p; from_[m] = {}; line.append(m)
			from_[m][n] = true
		if Time.get_ticks_msec() - t > 8000: t = Time.get_ticks_msec(); print("  %d spots, %d to go" % [at_.size(), line.size()]); await physics_frame
		elif at_.size() % 8 == 0: await physics_frame
	var out := {first: true}; line = [first]
	while not line.is_empty():
		for m: Vector3i in from_[line.pop_back()]: if not out.has(m): out[m] = true; line.append(m)
	# What looks like a trap on the grid is tried for real: two hundred steps and jumps at random, from where it stands.
	var bad: Array[Vector3] = []
	for m: Vector3i in at_:
		if out.has(m): continue
		var p: Vector3 = at_[m]; var free := false
		for k in 200: p = _goes(p, randf() * TAU, randf() < 0.5); if not box_.has_point(p) or out.has(_key(p)): free = true; break
		await physics_frame; if not free: bad.append(at_[m])
	key(KEY_W, false); print("TRAPS %d of %d spots" % [bad.size(), at_.size()]); for p in bad: print("  trap ", p.snapped(Vector3.ONE * 0.01))
	# And where one is not shut in, but may well think so: few of the sixteen ways lead anywhere.
	for m: Vector3i in at_: if int(ways.get(m, 0)) <= 3: print("  tight, %d ways: %s" % [int(ways.get(m, 0)), (at_[m] as Vector3).snapped(Vector3.ONE * 0.01)])
	quit()


func _key(p: Vector3) -> Vector3i: return Vector3i((p / Vector3(grid, 0.3, grid)).round())
## One go: ahead for a bit, or a jump and ahead, and then until it stands. Where that is.
func _goes(p: Vector3, way: float, hops: bool) -> Vector3:
	g.moved_to(p, Basis.IDENTITY); g.yaw = way; g._clambers = 0.0; g.body.velocity = Vector3.ZERO; g.body.move_and_slide()
	if hops: g.body.velocity.y = g._push_off()
	var k := 0
	while k < 240:
		k += 1; if k > (18 if not hops else 42) and g.body.is_on_floor(): break
		g._walk(DT)
	return g.body.position
