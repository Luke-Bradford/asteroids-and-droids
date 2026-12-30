extends SceneTree
## Do their feet slide? Each of the ten is sent straight over a floor as the game sends them, and it is told how far a sole that is down moves in one step:
## in the middle of the way, and while setting off and stopping; and how deep it goes into the floor. godot --headless -s dev/folk_feet.gd
const DT := 1.0 / 60.0
const FAR := 6.0
## Higher than this off the floor, metres, a sole is still coming down or already going up: it bears nobody.
const DOWN := 0.002
const BALLS := {"l": 9, "r": 10}

var _pages := {}


func _bone(k: String, j: int, picture: int) -> Transform3D:
	var i: Image = _pages[k]; var a := i.get_pixel(j * 3, picture); var b := i.get_pixel(j * 3 + 1, picture); var c := i.get_pixel(j * 3 + 2, picture)
	return Transform3D(Basis(Vector3(a.r, b.r, c.r), Vector3(a.g, b.g, c.g), Vector3(a.b, b.b, c.b)), Vector3(a.a, b.a, c.a))


## Where the ball of a foot is in the room, as the shader has it: between two pictures, and between what they do and what they did.
func _sole(p: MillPeople, k: String, side: String, rest: Vector3) -> Vector3:
	var at := func(v: Vector3) -> Vector3: return (_bone(k, BALLS[side], int(v.x)) * rest).lerp(_bone(k, BALLS[side], int(v.y)) * rest, v.z)
	var q: Vector3 = at.call(p._pictures()); if p._left > 0.0: q = q.lerp(at.call(p._was), smoothstep(0.0, 1.0, p._left / MillPeople.INTO))
	return p.global_transform * (q * p._body.scale)


func _initialize() -> void:
	await process_frame; var worst := 0.0; var deepest := 0.0; var all: Array[float] = []
	for n in 10:
		var p := MillPeople.new(n); root.add_child(p); p._askew = 0.0; var k: String = MillPeople.who(n)[0]
		if not _pages.has(k): _pages[k] = (load(MillPeople.FROM + k + "_bones.res") as Texture2D).get_image()
		var soles: Array = MillPeople._load(k).cloth.get_meta("soles"); p.is_at(Vector3.ZERO, 0.0, false); p.goes([Vector3(0, 0, -FAR)] as Array[Vector3], 0.0); var was := {"l": null, "r": null}; var steady: Array[float] = []; var ends: Array[float] = []
		for t in int(20.0 / DT):
			p.step(DT, [])
			for side: String in BALLS:
				var r: Array = soles[0 if side == "l" else 1]; var q := _sole(p, k, side, Vector3(r[0], 0.0, r[2])); var before: Variant = was[side]
				deepest = minf(deepest, q.y)
				if q.y < DOWN and p._does == "walk":
					if before == null: was[side] = [q, 0.0, p._left > 0.0 or p._speed < MillPeople.PACE * 0.98]
					else: before[1] = maxf(before[1], Vector2(q.x - before[0].x, q.z - before[0].z).length()); before[2] = before[2] or p._left > 0.0 or p._speed < MillPeople.PACE * 0.98
				elif before != null: (ends if before[2] else steady).append(before[1]); was[side] = null
			if not p.going() and p._does == "stand" and t > 60: break
		steady.sort(); ends.sort(); all.append_array(steady); worst = maxf(worst, steady[-1] if steady else 0.0)
		print("%s: %d steps, a planted foot moves %.1f mm (middle one), %.1f at most; setting off and stopping %.1f at most; a step is %.0f mm" % [k, steady.size(), 1000 * steady[steady.size() / 2] if steady else -1.0, 1000 * steady[-1] if steady else -1.0, 1000 * ends[-1] if ends else -1.0, 500 * p._stride]); p.queue_free()
	all.sort(); print("FEET all: %.1f mm the middle one of %d, %.1f mm the worst; %.1f mm into the floor at the deepest" % [1000 * all[all.size() / 2] if all else -1.0, all.size(), 1000 * worst, -1000 * deepest]); quit()
