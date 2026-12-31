extends SceneTree
## Whoever drifts over to a rock must not be held up while it is made solid under them. There are thousands of loose stones on it and only four shapes
## of them, and the engine takes about 0.1 s to work out one: once for each shape, and never while somebody is on the way.
## AAD_SANDBOX=1 godot --headless --path game -s tests/stones.gd
var good := 0
var wrong := 0
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1
	print("ok   " if yes else "FAIL ", what)


func _initialize() -> void:
	await process_frame; var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var r := g.rock; var from := Time.get_ticks_msec(); r._stone[0].create_convex_shape(true, true); var one := maxi(1, Time.get_ticks_msec() - from)
	var blocks: Dictionary = r.ground.get_meta("blocks"); var bodies: Array[StaticBody3D] = []; from = Time.get_ticks_msec()
	for at: Vector3i in blocks: var b := StaticBody3D.new(); r._stones_in(b, (blocks[at] as MeshInstance3D).mesh.get_aabb()); bodies.append(b)
	var all := Time.get_ticks_msec() - from; var many := 0; for b in bodies: many += b.get_child_count()
	ok(many > 100, "it has big stones on it: %d" % many); ok(all < one * 8, "all of them are made solid in %d ms, and one shape takes %d" % [all, one])
	# Each is where it is seen, and as big.
	var off := 0.0; var checked := 0
	for b in bodies:
		var c: CollisionShape3D = b.get_child(0) if b.get_child_count() > 0 else null; if c == null: continue
		var box := AABB((c.shape as ConvexPolygonShape3D).points[0], Vector3.ZERO); for p in (c.shape as ConvexPolygonShape3D).points: box = box.expand(p)
		var near := INF; for e: Array in r.ground.get_meta("lying"): var seen: AABB = e[2] * r._stone[e[3]].get_aabb(); near = minf(near, seen.get_center().distance_to(box.get_center()))
		off = maxf(off, near); checked += 1
	ok(checked > 5 and off < 0.35, "and lie where they are seen: %d looked at, %.2f m off at most" % [checked, off])
	for b in bodies: b.free()
	print("%d good, %d wrong" % [good, wrong]); quit(1 if wrong else 0)
