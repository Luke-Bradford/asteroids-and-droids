class_name Props
extends RefCounted
## The things aboard, all made by and for the same ship: worn machines, dead droids, and the
## spare parts that a gripper picks up, carries and seats.

## One piece of a wreck, centred, filling `size`.
static func piece(b: Batch, look: String, size: Vector3, rng: RandomNumberGenerator) -> void:
	var long := size.max_axis_index(); var turn: Transform3D = [Kit.at(0, 0, 0, 90), Kit.at(0, 0, 0, 0, 90), Transform3D()][long]; var length := size[long]; var thick := minf(size[(long + 1) % 3], size[(long + 2) % 3]) / 2.0
	match look:
		"panel": # a ribbed plate, one skin gone back to primer
			b.box(Kit.worn(), Transform3D(), Vector3(size.x, size.y * 0.5, size.z), Hull.PRIMER * rng.randf_range(0.8, 1.25), 0.008)
			for x: float in [-0.30, 0.0, 0.30]: b.box(Kit.worn(), Kit.at(x * size.x, 0, 0), Vector3(0.04, size.y * 0.98, size.z * 0.92), Hull.FRAME * 1.2, 0.005)
			for z: float in [-0.47, 0.47]: b.box(Kit.bare(), Kit.at(0, 0, z * size.z), Vector3(size.x * 0.98, size.y * 0.9, 0.025), Kit.STEEL * 0.7, 0.004)
		"grating":
			for k in 11: b.box(Kit.bare(), Kit.at(0, 0, (-0.45 + k * 0.09) * size.z, 0, 24), Vector3(size.x * 0.94, 0.012, 0.055), Kit.STEEL, 0.003)
			for z: float in [-0.48, 0.48]: b.box(Kit.worn(), Kit.at(0, 0, z * size.z), Vector3(size.x, size.y, 0.05), Hull.PRIMER, 0.008)
			for x: float in [-0.48, 0.48]: b.box(Kit.worn(), Kit.at(x * size.x, 0, 0), Vector3(0.05, size.y, size.z), Hull.PRIMER, 0.008)
		"beam": # a fallen rib, webbed and flanged
			for y: float in [-0.46, 0.46]: b.box(Kit.worn(), Kit.at(0, y * size.y, 0), Vector3(size.x, size.y * 0.1, size.z), Hull.FRAME * 1.3, 0.01)
			b.box(Kit.worn(), Transform3D(), Vector3(size.x, size.y * 0.9, 0.03), Hull.FRAME, 0.006)
			for k in 6: b.box(Kit.worn(), Kit.at((-0.42 + k * 0.168) * size.x, 0, 0), Vector3(0.025, size.y * 0.86, size.z * 0.8), Hull.FRAME * 1.2, 0.004)
			b.box(Kit.painted(), Kit.at(size.x * 0.3, 0, 0.018), Vector3(0.36, size.y * 0.5, 0.004), Hull.SAFETY * 0.8, 0.0)
		"cage": # an open rack: posts, rails and a torn back
			for x: float in [-0.47, 0.47]:
				for z: float in [-0.46, 0.46]: b.box(Kit.bare(), Kit.at(x * size.x, 0, z * size.z), Vector3(0.035, size.y, 0.035), Kit.STEEL * 0.8, 0.005)
				for k in 4: b.box(Kit.bare(), Kit.at(x * size.x, (-0.36 + k * 0.215) * size.y, 0), Vector3(0.03, 0.02, size.z * 0.9), Kit.STEEL * 0.7, 0.003)
			for y: float in [-0.49, 0.49]: b.box(Kit.worn(), Kit.at(0, y * size.y, 0), Vector3(size.x, 0.025, size.z), Hull.FRAME * 1.2, 0.006)
			b.box(Kit.worn(), Kit.at(0, 0, -0.48 * size.z), Vector3(size.x * 0.94, size.y * 0.95, 0.012), Hull.PRIMER * 0.8, 0.003)
		"casing": # a housing with its insides showing
			b.box(Kit.worn(), Kit.at(0, -size.y * 0.04, 0), Vector3(size.x, size.y * 0.92, size.z), Hull.FRAME * rng.randf_range(1.0, 1.5), 0.035); b.box(Kit.rubber(), Kit.at(0, size.y * 0.42, 0), Vector3(size.x * 0.7, 0.02, size.z * 0.7), Color(0.005, 0.005, 0.005), 0.0, 0.0)
			for x: float in [-0.44, 0.44]:
				for z: float in [-0.43, 0.43]: b.box(Kit.bare(), Kit.at(x * size.x, 0, z * size.z), Vector3(0.05, size.y, 0.05), Kit.STEEL * 0.7, 0.012)
			b.box(Kit.painted(), Kit.at(0, size.y * 0.1, size.z * 0.502), Vector3(size.x * 0.55, size.y * 0.12, 0.006), Hull.SAFETY * 0.9, 0.001); b.box(Kit.bare(), Kit.at(0, -size.y * 0.42, 0), Vector3(size.x * 1.02, 0.03, size.z * 1.03), Kit.STEEL * 0.6, 0.006)
		"pipe":
			b.lathe(Kit.painted(), turn * Kit.at(0, 0, 0, 0, 90), PackedVector2Array([Vector2(thick * 0.5, -0.5 * length), Vector2(thick, -0.5 * length), Vector2(thick, -0.5 * length + 0.03), Vector2(thick * 0.66, -0.5 * length + 0.035), Vector2(thick * 0.66, 0.5 * length - 0.035), Vector2(thick, 0.5 * length - 0.03), Vector2(thick, 0.5 * length), Vector2(thick * 0.5, 0.5 * length)]), Hull.COOLANT * 1.3, 18)
			b.cyl(Kit.bare(), turn * Kit.at(0, 0, length * 0.12, 0, 90), thick * 0.76, 0.06, Kit.STEEL, 18, 0.008)
		"loom":
			var wide := size[3 - long - size.min_axis_index()] if long != size.min_axis_index() else thick * 2.0
			for k in 9:
				var at := func(t: float, loose: float) -> Vector3: return turn * Vector3(rng.randf_range(-0.42, 0.42) * wide * loose, rng.randf_range(-0.8, 0.8) * thick, (t - 0.5) * length)
				b.pipe(Kit.rubber(), PackedVector3Array([at.call(0.0, 1.0), at.call(0.2, 0.5), at.call(0.5, 1.0), at.call(0.8, 0.5), at.call(1.0, 1.0)]), rng.randf_range(0.009, 0.02), [Kit.BLACK, Kit.BLACK * 2.2, Hull.FUEL * 0.7, Kit.COPPER][k % 4], 7, 0.08)
			for t: float in [-0.3, 0.3]: b.box(Kit.bare(), turn * Kit.at(0, 0, t * length), Vector3(wide * 0.62, thick * 1.7, 0.02), Kit.STEEL * 0.8, 0.004)
		"unit": # a pull-out circuit unit, its boards on show
			b.box(Kit.worn(), Kit.at(0, 0, -size.z * 0.03), Vector3(size.x, size.y * 0.94, size.z * 0.92), Color(0.26, 0.26, 0.24) * rng.randf_range(0.7, 1.2), 0.012)
			for k in 7: b.box(Kit.painted(), Kit.at(size.x * (-0.36 + k * 0.075), 0, size.z * 0.44), Vector3(0.016, size.y * 0.6, 0.02), Kit.BLACK * 1.6, 0.002)
			b.box(Kit.painted(), Kit.at(size.x * 0.27, size.y * 0.12, size.z * 0.435), Vector3(size.x * 0.24, size.y * 0.34, 0.012), Color(0.03, 0.10, 0.06), 0.002)
			for k in 4: b.box(Kit.bare(), Kit.at(size.x * (0.19 + k * 0.05), size.y * 0.12, size.z * 0.445), Vector3(0.012, size.y * 0.2, 0.01), Kit.COPPER, 0.001)
			b.pipe(Kit.bare(), PackedVector3Array([Vector3(size.x * 0.17, -size.y * 0.28, size.z * 0.42), Vector3(size.x * 0.17, -size.y * 0.28, size.z * 0.5), Vector3(size.x * 0.37, -size.y * 0.28, size.z * 0.5), Vector3(size.x * 0.37, -size.y * 0.28, size.z * 0.42)]), 0.008, Hull.SAFETY, 7, 0.015)
		"motor":
			b.lathe(Kit.worn(), turn * Kit.at(0, 0, 0, 0, 90), PackedVector2Array([Vector2(0.0, -0.46 * length), Vector2(thick * 0.8, -0.46 * length), Vector2(thick, -0.42 * length), Vector2(thick, 0.12 * length), Vector2(thick * 0.62, 0.17 * length), Vector2(thick * 0.62, 0.24 * length), Vector2(0.0, 0.24 * length)]), Hull.FUEL * rng.randf_range(0.7, 1.1), 20)
			for k in 5: b.cyl(Kit.bare(), turn * Kit.at(0, 0, length * (-0.34 + k * 0.085), 0, 90), thick * 1.05, 0.014, Kit.STEEL * 0.7, 20, 0.003)
			b.cyl(Kit.bare(), turn * Kit.at(0, 0, length * 0.36, 0, 90), thick * 0.32, length * 0.26, Kit.STEEL * 1.4, 14)
			for z: float in [-0.43, 0.43]: b.box(Kit.bare(), turn * Kit.at(0, thick * 0.55, z * length), Vector3(thick * 1.1, thick * 0.9, 0.06), Kit.STEEL * 0.8, 0.008)
		"sensor":
			b.box(Kit.worn(), Kit.at(0, -size.y * 0.1, 0), Vector3(size.x, size.y * 0.75, size.z) * 0.94, Color(0.40, 0.38, 0.32), 0.03); var lens := minf(size.x, size.z) * 0.2
			for k in 3: var x := (k - 1) * size.x * 0.28; b.cyl(Kit.bare(), Kit.at(x, size.y * 0.32, 0), lens, size.y * 0.3, Kit.STEEL, 18, 0.006); b.cyl(Kit.rubber(), Kit.at(x, size.y * 0.475, 0), lens * 0.8, 0.006, Color(0.008, 0.01, 0.02), 18, 0.0)
		"stack":
			b.cyl(Kit.worn(), Transform3D(), size.x * 0.48, size.y, Color(0.24, 0.25, 0.24), 6, 0.03)
			for k in 7: b.cyl(Kit.painted(), Kit.at(0, (-0.38 + k * 0.125) * size.y, 0), size.x * 0.52, 0.03, Kit.BLACK * 1.8, 6, 0.006)
		"fins":
			for k in int(size.x / 0.05): b.box(Kit.bare(), Kit.at((k + 0.5) * 0.05 - size.x / 2, 0, 0, rng.randf_range(-4, 4)), Vector3(0.009, size.y, size.z), Kit.COPPER * 0.8, 0.002)
			for y: float in [-0.3, 0.3]: b.cyl(Kit.bare(), Kit.at(0, y * size.y, 0, 0, 0, 90), 0.02, size.x * 1.02, Kit.STEEL, 10)
		"valve":
			b.lathe(Kit.bare(), Kit.at(0, -size.y * 0.2, 0, 0, 0, 90), PackedVector2Array([Vector2(0.12, -0.17), Vector2(0.12, -0.13), Vector2(0.07, -0.11), Vector2(0.12, -0.04), Vector2(0.12, 0.04), Vector2(0.07, 0.11), Vector2(0.12, 0.13), Vector2(0.12, 0.17)]), Hull.COOLANT, 18); b.cyl(Kit.bare(), Kit.at(0, size.y * 0.15, 0), 0.02, size.y * 0.5, Kit.STEEL, 10)
			for k in 12: b.box(Kit.painted(), Transform3D(Basis(Vector3.UP, k * TAU / 12), Vector3(0, size.y * 0.42, 0)) * Kit.at(0.13, 0, 0), Vector3(0.025, 0.025, 0.07), Hull.FUEL, 0.008)
			b.box(Kit.painted(), Kit.at(0, size.y * 0.42, 0, 30), Vector3(0.26, 0.018, 0.025), Hull.FUEL, 0.005)


## A spare part, small enough for a gripper. Centred, with +Z the face that seats last.
static func part(b: Batch, what: String) -> void:
	match what:
		"fuse": b.cyl(Kit.joint(), Kit.at(0, 0, 0, 0, 90), 0.026, 0.13, Color(0.7, 0.62, 0.45), 14); for z: float in [-0.055, 0.055]: b.cyl(Kit.joint(), Kit.at(0, 0, z, 0, 90), 0.033, 0.03, Kit.STEEL * 1.4, 14)
		"coil": b.cyl(Kit.joint(), Kit.at(0, 0, 0, 0, 90), 0.03, 0.17, Kit.STEEL, 12); for k in 9: b.cyl(Kit.joint(), Kit.at(0, 0, -0.056 + k * 0.014, 0, 90), 0.066, 0.011, Kit.COPPER * 1.3, 18, 0.004)
		"cell": b.box(Kit.skin(), Transform3D(), Vector3(0.12, 0.17, 0.16), Color(0.22, 0.23, 0.24), 0.02); b.box(Kit.glow(Color(0.35, 1.0, 0.6), 3.0), Kit.at(0, 0.03, 0.081), Vector3(0.07, 0.02, 0.006), Color.WHITE, 0.002); b.pipe(Kit.joint(), PackedVector3Array([Vector3(-0.04, 0.085, 0), Vector3(-0.04, 0.12, 0), Vector3(0.04, 0.12, 0), Vector3(0.04, 0.085, 0)]), 0.008, Hull.SAFETY, 7, 0.02)
		"plate": b.box(Kit.skin(), Transform3D(), Vector3(0.34, 0.24, 0.02), Hull.PRIMER * 1.2, 0.006)
		"board":
			b.box(Kit.skin(), Transform3D(), Vector3(0.18, 0.13, 0.008), Color(0.05, 0.14, 0.09), 0.002)
			for k in 9: b.box(Kit.tyre(), Kit.at(-0.06 + (k % 3) * 0.055, -0.035 + int(k / 3.0) * 0.036, 0.009), Vector3(0.03, 0.02, 0.012), Kit.BLACK * 1.4, 0.002)
		"pipe": b.lathe(Kit.skin(), Kit.at(0, 0, 0, 0, 90), PackedVector2Array([Vector2(0.03, -0.11), Vector2(0.05, -0.11), Vector2(0.05, -0.09), Vector2(0.034, -0.085), Vector2(0.034, 0.085), Vector2(0.05, 0.09), Vector2(0.05, 0.11), Vector2(0.03, 0.11)]), Hull.COOLANT * 1.4, 16)
		"sensor": b.box(Kit.skin(), Transform3D(), Vector3(0.14, 0.14, 0.08), Color(0.4, 0.38, 0.32), 0.02); b.cyl(Kit.joint(), Kit.at(0, 0, 0.05, 0, 90), 0.045, 0.04, Kit.STEEL, 16); b.cyl(Kit.glow(Color(0.4, 0.8, 1), 0.6), Kit.at(0, 0, 0.071, 0, 90), 0.032, 0.004, Color.WHITE, 16)
		"plug": b.cyl(Kit.joint(), Kit.at(0, 0, 0.02, 0, 90), 0.045, 0.11, Hull.SAFETY, 12); b.cyl(Kit.joint(), Kit.at(0, 0, 0.09, 0, 90), 0.032, 0.04, Kit.STEEL * 1.2, 12); b.cyl(Kit.tyre(), Kit.at(0, 0, -0.06, 0, 90), 0.03, 0.07, Kit.BLACK * 1.5, 10)
		"can": b.box(Kit.skin(), Transform3D(), Vector3(0.24, 0.3, 0.13), Hull.FUEL, 0.03); b.cyl(Kit.joint(), Kit.at(0.07, 0.17, 0), 0.03, 0.06, Kit.STEEL, 12); b.pipe(Kit.joint(), PackedVector3Array([Vector3(-0.09, 0.15, 0), Vector3(-0.09, 0.2, 0), Vector3(0.02, 0.2, 0), Vector3(0.02, 0.15, 0)]), 0.011, Kit.STEEL, 7, 0.02)


## Things that belong aboard and are in one piece: stowage, bottles, drums and tools, all
## made to be carried, clamped down and opened by droids.
static func fitting(b: Batch, what: String) -> void:
	match what:
		"case": # a clamped tool case
			b.box(Kit.worn(), Kit.at(0, 0.11, 0), Vector3(0.44, 0.2, 0.24), Hull.PRIMER * 1.1, 0.03); b.box(Kit.bare(), Kit.at(0, 0.215, 0), Vector3(0.46, 0.02, 0.26), Kit.STEEL * 0.8, 0.008)
			for x: float in [-0.15, 0.15]: b.box(Kit.bare(), Kit.at(x, 0.17, 0.125), Vector3(0.05, 0.09, 0.02), Hull.SAFETY, 0.006)
			b.pipe(Kit.bare(), PackedVector3Array([Vector3(-0.1, 0.22, 0), Vector3(-0.1, 0.3, 0), Vector3(0.1, 0.3, 0), Vector3(0.1, 0.22, 0)]), 0.012, Kit.STEEL, 8, 0.03)
		"chest": # deep drawers under a rail
			b.box(Kit.worn(), Kit.at(0, 0.34, 0), Vector3(0.72, 0.62, 0.42), Hull.FRAME * 1.3, 0.03)
			for k in 3: b.box(Kit.painted(), Kit.at(0, 0.15 + k * 0.19, 0.215), Vector3(0.64, 0.16, 0.02), Hull.PRIMER, 0.008); b.box(Kit.bare(), Kit.at(0, 0.2 + k * 0.19, 0.235), Vector3(0.3, 0.015, 0.03), Kit.STEEL, 0.004)
			for x: float in [-0.38, 0.38]: b.pipe(Kit.bare(), PackedVector3Array([Vector3(x, 0, -0.18), Vector3(x, 0.74, -0.18), Vector3(x, 0.74, 0.18), Vector3(x, 0, 0.18)]), 0.018, Hull.SAFETY, 8, 0.05)
		"bottle": # a gas bottle in its cage, connector up
			b.lathe(Kit.worn(), Transform3D(), PackedVector2Array([Vector2(0.0, 0.05), Vector2(0.13, 0.06), Vector2(0.16, 0.12), Vector2(0.16, 0.62), Vector2(0.1, 0.72), Vector2(0.04, 0.76), Vector2(0.04, 0.84), Vector2(0.0, 0.84)]), Hull.COOLANT * 1.3, 20)
			for y: float in [0.03, 0.3, 0.6]: b.cyl(Kit.bare(), Kit.at(0, y, 0), 0.175, 0.03, Kit.STEEL * 0.8, 20, 0.006)
			for k in 4: b.box(Kit.bare(), Transform3D(Basis(Vector3.UP, k * TAU / 4), Vector3.ZERO) * Kit.at(0.18, 0.32, 0), Vector3(0.02, 0.64, 0.035), Kit.STEEL * 0.8, 0.005)
		"drum": # a cable drum on its side frame
			b.lathe(Kit.worn(), Kit.at(0, 0.36, 0, 0, 0, 90), PackedVector2Array([Vector2(0.0, -0.24), Vector2(0.34, -0.24), Vector2(0.34, -0.2), Vector2(0.15, -0.19), Vector2(0.15, 0.19), Vector2(0.34, 0.2), Vector2(0.34, 0.24), Vector2(0.0, 0.24)]), Hull.SAFETY * 0.8, 26)
			for k in 7: b.lathe(Kit.rubber(), Kit.at(-0.165 + k * 0.055, 0.36, 0, 0, 0, 90), PackedVector2Array([Vector2(0.15, -0.026), Vector2(0.255, -0.02), Vector2(0.265, 0), Vector2(0.255, 0.02), Vector2(0.15, 0.026)]), Kit.BLACK * 1.4, 26)
		"converter": # a power converter, finned, bolted to its own skid
			b.box(Kit.worn(), Kit.at(0, 0.06, 0), Vector3(0.8, 0.12, 1.5), Hull.FRAME, 0.03); b.box(Kit.worn(), Kit.at(0, 0.5, 0.12), Vector3(0.6, 0.76, 1.0), Hull.PRIMER * 1.1, 0.05)
			for k in 11: b.box(Kit.bare(), Kit.at(0.0, 0.56, -0.32 + k * 0.088), Vector3(0.68, 0.52, 0.02), Kit.STEEL * 0.7, 0.004)
			b.cyl(Kit.bare(), Kit.at(0, 0.5, -0.58, 0, 90), 0.2, 0.26, Kit.COPPER, 20, 0.02); Kit.controls(b, Kit.at(0.305, 0.5, 0.42, 90), 0.3, 0.3, RandomNumberGenerator.new())
		"clamp": # a droid's detachable tool head
			b.cyl(Kit.bare(), Kit.at(0, 0.06, 0, 0, 90), 0.05, 0.2, Kit.STEEL, 14); b.box(Kit.worn(), Kit.at(0, 0.06, -0.13), Vector3(0.12, 0.09, 0.08), Hull.SAFETY, 0.015)
			for x: float in [-1, 1]: b.pipe(Kit.bare(), PackedVector3Array([Vector3(x * 0.04, 0.06, -0.16), Vector3(x * 0.09, 0.06, -0.24), Vector3(x * 0.03, 0.06, -0.33)]), 0.014, Kit.STEEL, 8, 0.02)
		"sled": sled(b)
		_: part(b, what)


static func part_node(what: String) -> Node3D: var b := Batch.new(); part(b, what); return b.build(what, false)


## The generator cart: two fuel spheres and a cell stack on a droid-drawn sled.
static func sled(b: Batch) -> void:
	for x: float in [-0.42, 0.42]: b.box(Kit.worn(), Kit.at(x, 0.1, 0), Vector3(0.1, 0.14, 1.9), Hull.FRAME, 0.03); b.box(Kit.worn(), Kit.at(x, 0.17, -0.98, 0, 40), Vector3(0.1, 0.07, 0.3), Hull.FRAME, 0.02)
	for z: float in [-0.7, 0.0, 0.7]: b.box(Kit.worn(), Kit.at(0, 0.2, z), Vector3(0.94, 0.07, 0.1), Hull.FRAME, 0.015)
	for z: float in [-0.58, 0.06]:
		var pts := PackedVector2Array()
		for k in 11: var a := -PI / 2 + PI * k / 10; pts.append(Vector2(maxf(0.0, cos(a) * 0.29), sin(a) * 0.29))
		b.lathe(Kit.painted(), Kit.at(0, 0.56, z), pts, Hull.FUEL, 24); b.cyl(Kit.bare(), Kit.at(0, 0.56, z), 0.305, 0.05, Kit.STEEL * 0.8, 24, 0.008)
		for x: float in [-0.34, 0.34]: b.box(Kit.bare(), Kit.at(x, 0.42, z), Vector3(0.04, 0.42, 0.06), Kit.STEEL * 0.7, 0.008)
	b.box(Kit.worn(), Kit.at(0, 0.62, 0.68), Vector3(0.78, 0.8, 0.5), Color(0.28, 0.27, 0.23), 0.05)
	for k in 9: b.box(Kit.bare(), Kit.at(-0.32 + k * 0.08, 1.06, 0.68), Vector3(0.012, 0.12, 0.44), Kit.COPPER * 0.8, 0.002)
	b.pipe(Kit.bare(), PackedVector3Array([Vector3(0, 0.86, -0.58), Vector3(0, 0.98, -0.58), Vector3(0, 0.98, 0.3), Vector3(0, 0.8, 0.42)]), 0.026, Kit.STEEL, 10, 0.08); b.pipe(Kit.bare(), PackedVector3Array([Vector3(-0.42, 0.2, 0.95), Vector3(-0.42, 1.0, 1.12), Vector3(0.42, 1.0, 1.12), Vector3(0.42, 0.2, 0.95)]), 0.02, Hull.SAFETY, 9, 0.1)
