class_name MillSolid
extends RefCounted
## What can be walked on and bumped into. Big plain surfaces are boxes; anything with a shape
## worth climbing or catching a cable on uses its own mesh.

static var _shapes := {}


static func box(on: Node3D, size: Vector3, at: Vector3, turn := Vector3.ZERO) -> StaticBody3D:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; c.shape = s; b.add_child(c); b.position = at; b.rotation = turn; b.collision_mask = 0; on.add_child(b); return b


## Solid to its own mesh.
static func like(m: MeshInstance3D) -> StaticBody3D:
	if not _shapes.has(m.mesh): _shapes[m.mesh] = m.mesh.create_trimesh_shape(); (_shapes[m.mesh] as ConcavePolygonShape3D).backface_collision = true
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = _shapes[m.mesh]; b.add_child(c); b.collision_mask = 0; m.add_child(b); return b


static func build(on: Node3D, hall: MillHall, crew: Commons) -> void:
	# The hall: floor, walls, ends.
	box(on, Vector3(46, 1, 104), Vector3(0, -0.5, 46))
	for s: float in [-1.0, 1.0]:
		box(on, Vector3(3, 34, 100), Vector3(s * 19.95, 16, 48)); box(on, Vector3(12.4, 32, 0.6), Vector3(s * 14.2, 16, 95.7)); box(on, Vector3(1, 15, 14), Vector3(s * 8.95, 7.5, 103.4))
	box(on, Vector3(40, 34, 1), Vector3(0, 16, 0.05)); box(on, Vector3(18, 18, 0.6), Vector3(0, 23.9, 95.7)); box(on, Vector3(20, 1, 14), Vector3(0, -0.5, 104)); box(on, Vector3(18, 0.4, 14), Vector3(0, 15.0, 103))
	# Balcony, stair, walkways.
	box(on, Vector3(40, 0.3, 5.1), Vector3(0, 7.85, 3.35)); var slope := atan2(8.0, 8.0); var long := 8.0 * sqrt(2.0)
	box(on, Vector3(1.15, 0.2, long), Vector3(-14, 4.0 - 0.10, 9.95 - 0.05), Vector3(slope, 0, 0))
	for x: float in [-14.60, -13.40]: box(on, Vector3(0.06, 1.35, long), Vector3(x, 4.55, 10.0), Vector3(slope, 0, 0))
	box(on, Vector3(26.0, 1.15, 0.08), Vector3(1.0, 8.55, 5.84))
	for r: Array in [[-15.28, 1.4], [-12.72, 1.4], [-16.42, 0.86], [15.4, 2.9]]: box(on, Vector3(r[1], 1.15, 0.08), Vector3(r[0], 8.55, 5.84))
	for s: float in [-1.0, 1.0]:
		box(on, Vector3(1.75, 0.25, 90), Vector3(s * 17.65, 7.875, 50.8)); box(on, Vector3(0.08, 1.15, 88.2), Vector3(s * 16.86, 8.55, 49.9))
	for z: float in [43.0, 67.0]: box(on, Vector3(34, 0.2, 1.7), Vector3(0, 13.9, z + 0.8))
	box(on, Vector3(4.0, 6.2, 6.6), Vector3(16.75, 8.9, 38))
	# The mills, the grinder and its ramp.
	for z in MillHall.MILLS:
		var c := box(on, Vector3.ONE, Vector3(MillHall.MILL_X, 7.4, z), Vector3(0, 0, PI / 2)); var s := CylinderShape3D.new(); s.radius = 5.7; s.height = 11.4; (c.get_child(0) as CollisionShape3D).shape = s
	var g := MillHall.GRINDER; box(on, Vector3(3.3, 0.5, 1.6), g + Vector3(0, 1.62, 0)); box(on, Vector3(3.0, 0.3, 1.95), Vector3(-13.9, 1.25, 23.5)); var run := Vector2(4.1, 1.4)
	box(on, Vector3(3.0, 0.3, run.length() + 0.1), Vector3(-13.9, 0.7 - 0.14, 20.5 + 0.03), Vector3(-atan2(run.y, run.x), 0, 0))
	for x: float in [-15.46, -12.34]: box(on, Vector3(0.07, 1.1, 1.95), Vector3(x, 1.9, 23.5)); box(on, Vector3(0.07, 1.1, run.length()), Vector3(x, 1.15, 20.5), Vector3(-atan2(run.y, run.x), 0, 0))
	for m: MeshInstance3D in hall.find_children("*", "MeshInstance3D", false, false):
		for name: String in ["MillBase", "Stator", "Grinder", "Tray", "Bin", "Crate", "Lockers", "Heap0", "Heap1", "Spill", "Drift"]:
			if m.mesh == hall.pieces[name]: like(m)
	# The crew's side.
	var z := crew.position.z
	box(on, Vector3(30, 1, 52), Vector3(0, -0.5, z + 25)); box(on, Vector3(30, 16, 0.6), Vector3(0, 8, z + 49.8))
	for s: float in [-1.0, 1.0]: box(on, Vector3(1, 16, 52), Vector3(s * 13.9, 8, z + 25)); box(on, Vector3(12.7, 16, 0.9), Vector3(s * 7.75, 8, z - 0.35))
	box(on, Vector3(3.0, 12.6, 0.9), Vector3(0, 9.4, z - 0.35)); box(on, Vector3(3.6, 0.8, 50), Vector3(12.0, 4.8, z + 25))
	for m: MeshInstance3D in crew.find_children("*", "MeshInstance3D", false, false):
		for name: String in ["Garden", "Couch", "Table", "FallenPanel"]:
			if m.mesh == crew.pieces[name]: like(m)
