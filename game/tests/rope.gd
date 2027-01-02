extends SceneTree
## A cable dragged about among solid things. godot --headless --path game -s tests/rope.gd
var good := 0
var wrong := 0
var place := Node3D.new()
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1; print("FAIL ", what)

func _solid(size: Vector3, at: Vector3) -> void:
	MillSolid.box(place, size, at)

## Drag the far end along a path at a walk. Returns the worst it was stretched.
func _drag(r: MillRope, path: Array[Vector3], pace := 3.3) -> float:
	var worst := 0.0; var space := root.world_3d.direct_space_state; var here := (r.held[1] as Transform3D).origin
	for p in path:
		while here.distance_to(p) > 0.01:
			here = here.move_toward(p, pace / 60.0); r.hold(1, Transform3D(Basis.IDENTITY, here)); r.step(1.0 / 60.0, space); worst = maxf(worst, r.strain())
			for q in r.at: if q.y < -0.05: ok(false, "through the floor at %s" % q); return 9.0
	return worst

func _rope(long: float, a: Vector3, b: Vector3) -> MillRope:
	var r := MillRope.new(); root.add_child(r); r.setup(long, a, b); r.hold(0, Transform3D(Basis.IDENTITY, a)); r.hold(1, Transform3D(Basis.IDENTITY, b))
	for k in 90: r.step(1.0 / 60.0, root.world_3d.direct_space_state)
	return r

## Loose things it lies among: it goes round one, and shoves it if there is none of it to spare.
func _among() -> void:
	var space := root.world_3d.direct_space_state; var r := _rope(7.0, Vector3(0, 0.3, 0), Vector3(5, 0.3, 0)); var mid := r.at[r.at.size() / 2]; var post := [7, Vector3(mid.x, 0.3, mid.z + 0.02), 0.14, 0.0, 0.6]
	r.among = [post]; ok(r.pierced(post), "it stands on the cable"); r.wake(); for k in 420: r.step(1.0 / 60.0, space)
	ok(not r.pierced(post), "and the cable has gone round it"); ok(r.shoves.is_empty(), "with cable to spare it shoves nothing"); ok(r.asleep(), "and lies still there"); r.free()
	r = _rope(5.0, Vector3(0, 0.3, 20), Vector3(5.3, 0.3, 20)); mid = r.at[r.at.size() / 2]; post[1] = Vector3(mid.x, 0.3, mid.z + 0.05); r.among = [post]; r.wake(); var shoved := Vector3.ZERO; for k in 30: r.step(1.0 / 60.0, space); shoved = r.shoves.get(7, shoved)
	ok(shoved.z > 0.9, "drawn too tight for that it shoves it out of the way: %s" % shoved); r.free()

## Lay one between two sockets, leave it, and see that it comes to rest and keeps still.
func _rest(what: String, a: Vector3, b: Vector3) -> void:
	var r := MillRope.new(); root.add_child(r); r.setup(15.0, a, b); r.hold(0, Transform3D(Basis.IDENTITY, a)); r.hold(1, Transform3D(Basis.IDENTITY, b)); var space := root.world_3d.direct_space_state; var slept := -1.0; var quick := 0.0; var creep := PackedVector3Array()
	for k in 480:
		var last := r.at.duplicate(); r.step(1.0 / 60.0, space)
		if k == 180: creep = r.at.duplicate()
		if k > 180: for j in last.size(): quick = maxf(quick, last[j].distance_to(r.at[j]) * 60.0)
		if slept < 0.0 and r.asleep(): slept = k / 60.0
	var far := 0.0; var low := 0; for j in creep.size(): far = maxf(far, creep[j].distance_to(r.at[j])); low += int(r.at[j].y < 0.06)
	ok(slept > 0.0 and slept < 5.0, "%s: at rest after %.1f s" % [what, slept]); ok(quick < 0.12, "%s: still quick after 3 s, %.3f m/s" % [what, quick]); ok(far < 0.03, "%s: crept %.3f m after 3 s" % [what, far]); ok(r.strain() < 1.02, "%s: stretched to %.3f lying there" % [what, r.strain()])
	# It is dark along its foot wherever it lies, and nowhere else.
	var dark := r.under(r.at); var bare := 0; var hung := 0; for j in dark.size(): bare += int(r.at[j].y < MillRope.THICK * 1.3 and r._rise[j].y > 0.9 and dark[j].w < 0.9); hung += int(r.at[j].y > 0.25 and dark[j].w > 0.0 and (r.at[j] - r._floor[j]).length() > MillRope.NEAR)
	ok((bare < 3 or not what in ["open floor", "short run, much slack"]) and hung == 0, "%s: %d points lie with no dark under them, %d hang with some" % [what, bare, hung])
	if what in ["open floor", "short run, much slack"]: ok(low > r.at.size() * 0.7, "%s: only %d of %d points on the floor" % [what, low, r.at.size()])
	var tight := 9.0; for j in range(1, r.at.size() - 1): tight = minf(tight, r.at[j - 1].distance_to(r.at[j + 1]))
	ok(tight > MillRope.LINK * 1.1, "%s: folded sharp, %.2f" % [what, tight]); r.free()

func _inside(r: MillRope, what: Array[AABB]) -> int:
	var n := 0
	for j in range(3, r.at.size() - 3):
		if what.any(func(b: AABB) -> bool: return b.has_point(r.at[j])): n += 1
	return n

func _initialize() -> void:
	root.add_child(place); await process_frame
	_solid(Vector3(60, 1, 60), Vector3(0, -0.5, 0))
	# A bin with thin sides, right where the cable must be pulled across.
	for s: float in [-1.0, 1.0]: _solid(Vector3(1.6, 1.0, 0.05), Vector3(0, 0.5, 2.4 + s * 0.6)); _solid(Vector3(0.05, 1.0, 1.25), Vector3(s * 0.8, 0.5, 2.4))
	_solid(Vector3(1.8, 0.05, 0.08), Vector3(0, 0.98, 1.76))
	await physics_frame; await physics_frame
	var r := _rope(15.0, Vector3(0, 0.55, 0), Vector3(0.6, 1.1, 0.6)); var bad := _drag(r, [Vector3(0.1, 1.15, 3.6), Vector3(0.1, 1.15, 9.0)] as Array[Vector3]); ok(bad < MillRope.TAUT, "slack comes over a bin: stretched to %.3f" % bad); r.free()
	r = _rope(15.0, Vector3(6, 0.55, 0), Vector3(6.6, 1.1, 0.6)); bad = _drag(r, [Vector3(6, 1.15, 12.0)] as Array[Vector3]); ok(bad < MillRope.TAUT, "and across open floor: %.3f" % bad); bad = _drag(r, [Vector3(6, 1.15, 16.5)] as Array[Vector3]); ok(bad > MillRope.TAUT, "but it does end: %.3f" % bad); r.free()
	# Drawn tight and plugged in, it gives a little and lies down. In a hand again it is as long as it was.
	for to: Vector3 in [Vector3(6, 1.15, 14.9), Vector3(13.2, 1.15, 12.8), Vector3(6, 1.15, 15.6)]:
		r = _rope(15.0, Vector3(6, 0.55, 0), Vector3(6.6, 1.1, 0.6)); _drag(r, [to] as Array[Vector3]); var up := func() -> int: return Array(r.at).filter(func(q: Vector3) -> bool: return q.y > 0.10).size()
		for k in 60: r.step(1.0 / 60.0, root.world_3d.direct_space_state)
		var stood: int = up.call(); r.eases = true; r.wake(); var slept := -1.0
		for k in 360: r.step(1.0 / 60.0, root.world_3d.direct_space_state); if slept < 0.0 and r.asleep(): slept = k / 60.0
		ok(stood > r.at.size() * 0.6, "drawn tight it stands off the floor: %d of %d" % [stood, r.at.size()]); ok(up.call() < r.at.size() * 0.55, "plugged in it lies down: %d of %d still up" % [up.call(), r.at.size()]); ok(slept > 0.0 and slept < 6.0, "and is still after %.1f s" % slept)
		r.eases = false; r.wake(); for k in 120: r.step(1.0 / 60.0, root.world_3d.direct_space_state)
		print("  up ", stood, " then ", up.call()); ok(r.long() < 15.02, "taken up again it is its own length: %.2f" % r.long()); r.free()
	_among()
	# Left alone it drops, lies flat and stays there: on open floor, over a step, and among rocks.
	for x: float in [-4.0, -4.6]: _solid(Vector3(0.5, 0.3, 0.6), Vector3(x, 0.15, 6.0 + x))
	for k in 24: MillSolid.box(place, Vector3(0.35, 0.2, 0.3), Vector3(-12.0 + (k % 6) * 0.5, 0.04 + 0.03 * (k % 4), 2.0 + (k / 6) * 0.7), Vector3(k * 0.4, k, k * 0.7))
	await physics_frame; await physics_frame
	for w: Array in [["open floor", Vector3(16, 0.6, 0), Vector3(20, 0.6, 7)], ["short run, much slack", Vector3(16, 0.6, 12), Vector3(17.5, 0.6, 12)], ["over a step", Vector3(-4.2, 0.7, -2), Vector3(-4.2, 0.7, 6)], ["among rocks", Vector3(-10.8, 0.7, 0), Vector3(-10.8, 0.7, 7)], ["high to low", Vector3(24, 3.0, 0), Vector3(27, 0.5, 6)]]:
		_rest(w[0], w[1], w[2])
	# Laid new from the front of a machine, whichever way it goes from there, none of its spare lies in the machine, nor in the kerb before it.
	var wall := AABB(Vector3(-26, 0, -2.0), Vector3(4, 2.4, 2.0)); var kerb := AABB(Vector3(-24.6, 0, 0), Vector3(1.2, 0.2, 0.25))
	for b: AABB in [wall, kerb]: _solid(b.size, b.get_center())
	await physics_frame; await physics_frame
	for to: Array in [["along the wall", Vector3(-17, 0.6, 0), Vector3.BACK], ["the other way along", Vector3(-31, 0.6, 0), Vector3.BACK], ["straight out", Vector3(-24, 0.6, 9), Vector3.FORWARD], ["past its corner", Vector3(-10, 0.6, -3), Vector3.RIGHT], ["next door", Vector3(-23.7, 0.6, 0), Vector3.BACK]]:
		for long: float in [9.0, 15.0, 24.0]:
			var one := Vector3(-24, 0.6, 0)
			if long < one.distance_to(to[1]): continue
			r = MillRope.new(); root.add_child(r); r.setup(long, one, to[1], Color(0, 0, 0), Vector3.BACK, to[2]); r.hold(0, Transform3D(Basis.IDENTITY, one)); r.hold(1, Transform3D(Basis.looking_at(-(to[2] as Vector3)), to[1]))
			ok(_inside(r, [wall, kerb]) == 0, "%s, %d m: %d points laid inside" % [to[0], long, _inside(r, [wall, kerb])])
			for k in 240: r.step(1.0 / 60.0, root.world_3d.direct_space_state)
			ok(_inside(r, [wall, kerb]) == 0, "%s, %d m: %d points come to rest inside" % [to[0], long, _inside(r, [wall, kerb])]); r.free()
	print("ROPE %d good, %d wrong" % [good, wrong]); quit(1 if wrong else 0)
