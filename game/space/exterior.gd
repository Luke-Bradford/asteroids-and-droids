class_name Exterior
extends RefCounted
## The outside of the ship ahead of the bridge: the working foredeck and its mining lasers.

const TURRETS: Array[Vector3] = [Vector3(-4.2, -0.5, -13.0), Vector3(4.2, -0.5, -13.0)]


static func build(parent: Node3D) -> Array[Node3D]:
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	var b := Batch.new()
	var deck := Transform3D(Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP), Vector3(-6, -1.6, -4))
	Kit.panels(b, deck, 12, 19, rng, Kit.PAINT * 0.9, 0.42)
	b.extrude(Kit.painted(), Transform3D.IDENTITY, PackedVector2Array([Vector2(-6.4, -1.7), Vector2(-5, -5), Vector2(5, -5), Vector2(6.4, -1.7)]), -23, 4, Kit.PAINT_DARK)
	b.box(Kit.worn(), Kit.at(0, -1.9, -23.2), Vector3(12.8, 1.2, 0.8), Kit.PAINT_WARN * 0.8, 0.12)
	for k in 26:
		var size := Vector3(rng.randf_range(0.4, 2.0), rng.randf_range(0.2, 0.9), rng.randf_range(0.5, 2.6))
		b.box(Kit.painted() if k % 3 else Kit.worn(), Kit.at(rng.randf_range(-5.2, 5.2), -1.55 + size.y / 2, rng.randf_range(-22, -6)), size, Kit.PAINT * rng.randf_range(0.5, 1.2), 0.04)
	for x: float in [-1.4, -1.1, 1.2]:
		b.pipe(Kit.bare(), PackedVector3Array([Vector3(x, -1.35, -5), Vector3(x, -1.35, -11), Vector3(x * 1.8, -1.35, -13), Vector3(x * 1.8, -1.35, -22)]), 0.11, Kit.STEEL, 12)
	b.pipe(Kit.bare(), PackedVector3Array([Vector3(-5.6, -1.6, -20), Vector3(-5.6, 1.4, -20)]), 0.05, Kit.STEEL, 8)
	b.box(Kit.glow(Color(1, 0.15, 0.08), 6.0), Kit.at(-5.6, 1.45, -20), Vector3(0.12, 0.12, 0.12), Color.WHITE, 0.02)
	parent.add_child(b.build("Foredeck"))
	var out: Array[Node3D] = []
	for at in TURRETS:
		var base := Batch.new()
		base.cyl(Kit.worn(), Kit.at(at.x, -1.2, at.z), 0.85, 0.8, Kit.PAINT, 24, 0.05)
		base.cyl(Kit.bare(), Kit.at(at.x, -0.75, at.z), 0.62, 0.2, Kit.STEEL, 24, 0.03)
		parent.add_child(base.build("TurretBase"))
		var head := Node3D.new(); head.position = at; head.name = "Turret"
		var h := Batch.new()
		h.box(Kit.worn(), Kit.at(0, 0, 0.1), Vector3(0.9, 0.62, 1.1), Kit.PAINT_WARN * 0.85, 0.09)
		h.cyl(Kit.bare(), Kit.at(0, 0.04, -1.3, 0, 90), 0.15, 1.9, Kit.STEEL, 16, 0.02)
		h.cyl(Kit.painted(), Kit.at(0, 0.04, -1.0, 0, 90), 0.21, 0.5, Kit.PAINT_DARK, 16, 0.03)
		h.cyl(Kit.painted(), Kit.at(0, 0.04, -2.2, 0, 90), 0.2, 0.22, Kit.BLACK, 16, 0.03)
		h.cyl(Kit.glow(Color(0.35, 0.9, 1.0), 2.5), Kit.at(0, 0.04, -2.32, 0, 90), 0.11, 0.03, Color.WHITE, 16)
		for sx: float in [-1, 1]: h.pipe(Kit.rubber(), PackedVector3Array([Vector3(sx * 0.3, -0.2, 0.6), Vector3(sx * 0.55, -0.1, 0.2), Vector3(sx * 0.3, 0.1, -0.6), Vector3(sx * 0.15, 0.1, -1.2)]), 0.045, Kit.BLACK, 8, 0.2)
		head.add_child(h.build("TurretHead"))
		parent.add_child(head)
		out.append(head)
	return out
