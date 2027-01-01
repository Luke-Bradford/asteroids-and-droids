class_name MillSolid
extends RefCounted
## What can be walked on and bumped into. Big plain surfaces are boxes; anything with a shape
## worth climbing or catching a cable on uses its own mesh.

## What nobody can bump into and a lamp still falls on: somebody who is only seen. A lamp asks for this, and turns itself down for them.
const SEEN := 1 << 15
## And one that stops nothing but a body on two legs: the hand's room behind a rail, where it could get in and never out. Six legs go there as they like.
const LEGS := 1 << 6

static var _shapes := {}


static func seen(on: Node3D, wide: float, high: float) -> AnimatableBody3D:
	var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_layer = SEEN; b.collision_mask = 0; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = wide; s.height = high; c.shape = s; c.position = Vector3(0, high * 0.5, 0); b.add_child(c); on.add_child(b); return b


static func box(on: Node3D, size: Vector3, at: Vector3, turn := Vector3.ZERO) -> StaticBody3D:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; c.shape = s; b.add_child(c); b.position = at; b.rotation = turn; b.collision_mask = 0; on.add_child(b); return b


## On a thing with a simpler one to be felt by than to be seen by: that mesh.
const PLAIN := "plain"


## The mesh that something is felt by, whether there is a solid of that already, and one that was made elsewhere.
static func felt(m: MeshInstance3D) -> Mesh: return m.get_meta(PLAIN, m.mesh)
static func knows(m: MeshInstance3D) -> bool: return _shapes.has(felt(m))
static func learn(by: Mesh, made: ConcavePolygonShape3D) -> void: if not _shapes.has(by): _shapes[by] = made


## Solid to its own mesh, or to the plain one that was kept for it.
static func like(m: MeshInstance3D) -> StaticBody3D:
	var by := felt(m); if not _shapes.has(by): _shapes[by] = by.create_trimesh_shape(); (_shapes[by] as ConcavePolygonShape3D).backface_collision = true
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = _shapes[by]; b.add_child(c); b.collision_mask = 0; m.add_child(b); return b


## The same, but for a great piece that is built ahead of time (mill/mill_ahead.gd): the engine takes half a second over a room's shell in one, so it is
## given it by handfuls.
const HANDFUL := 2500 ## faces
static func slowly(m: MeshInstance3D, ahead: MillAhead) -> StaticBody3D:
	var by := felt(m); if _shapes.has(by) or _faces(by) <= HANDFUL * 4: return like(m)
	var b := StaticBody3D.new(); b.collision_mask = 0; m.add_child(b)
	if _handfuls.has(by):
		for s: Shape3D in _handfuls[by]: await ahead.breath(); _hangs(b, s)
		return b
	# Kept for the next only once it is whole: the ship may be left in the middle of this.
	var all: Array[Shape3D] = []
	for k in by.get_surface_count():
		await ahead.breath(); var part := by.surface_get_arrays(k); var at: PackedVector3Array = part[Mesh.ARRAY_VERTEX]; var ids: PackedInt32Array = part[Mesh.ARRAY_INDEX]
		for from in range(0, ids.size(), HANDFUL * 3):
			await ahead.breath(); var tris := PackedVector3Array(); for i in ids.slice(from, from + HANDFUL * 3): tris.append(at[i])
			var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(tris); all.append(s); _hangs(b, s)
	_handfuls[by] = all; return b


static var _handfuls := {}
static func _hangs(b: StaticBody3D, s: Shape3D) -> void: var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
static func _faces(m: ArrayMesh) -> int:
	var n := 0; for k in m.get_surface_count(): n += m.surface_get_array_index_len(k) / 3
	return n


## Solid to only so much of its mesh as is made of `what`: a wall's cupboards and stairs, and not every weld behind them.
static func some(m: MeshInstance3D, what: Array[String]) -> StaticBody3D:
	var tris := PackedVector3Array()
	for k in m.mesh.get_surface_count():
		if m.mesh.surface_get_material(k).resource_name not in what: continue
		var part := m.mesh.surface_get_arrays(k); var at: PackedVector3Array = part[Mesh.ARRAY_VERTEX]; for i: int in part[Mesh.ARRAY_INDEX]: tris.append(at[i])
	var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(tris); var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = s; b.add_child(c); b.collision_mask = 0; m.add_child(b); return b


## How far from the middle of the hall its sides are, up to where the walkway hangs: at the ribs, and between them by what the wall of that bay is
## (MillHall.LOWER), or the way out in it.
const RIBS := 18.45
const DEEP := {0: 17.58, 3: 17.58, 1: 18.70, 4: 18.70, 2: 18.40, 5: 18.40, 6: 19.88, 7: 18.45, 8: 18.62}
const DOOR_DEEP := 19.50
const WAYS_DEEP := {2: 19.50, 5: 19.40}
const HIGH := 7.6
## Half as wide as a rib, and the holes in the right wall: from, to, and how high.
const RIB := 0.5
const HOLES := {2: Vector3(18.45, 21.55, 3.2), 5: Vector3(40.6, 47.4, HIGH)}
static func _wall(on: Node3D, s: float, front: float, from: float, to: float, low: float, top: float) -> void:
	if to - from > 0.01 and top - low > 0.01: box(on, Vector3(21.45 - front, top - low, to - from), Vector3(s * (21.45 + front) * 0.5, (low + top) * 0.5, (from + to) * 0.5))


static func _sides(on: Node3D) -> void:
	var bay := MillHall.BAY
	for s: float in [-1.0, 1.0]:
		for k in MillHall.BAYS + 1:
			# The left wall stands open where the ship's own works are; those are solid to their own shape.
			var works := func(n: int) -> bool: return s < 0.0 and n in MillHall.WORKING
			if not (works.call(k) and works.call(k - 1)): _wall(on, s, RIBS, -2.0 if k == 0 else k * bay - (0.6 if works.call(k) else RIB), 98.0 if k == MillHall.BAYS else k * bay + (0.6 if works.call(k) or works.call(k - 1) else RIB), 0.0, HIGH)
			if k == MillHall.BAYS or works.call(k): continue
			var from := k * bay + RIB; var to := (k + 1) * bay - RIB; var ways: bool = s > 0.0 and WAYS_DEEP.has(k); var front: float = WAYS_DEEP[k] if ways else DOOR_DEEP if k in MillHall.DOORS[s] else DEEP[MillHall.LOWER[s][k]]
			if not ways: _wall(on, s, front, from, to, 0.0, HIGH); continue
			var hole: Vector3 = HOLES[k]; _wall(on, s, front, from, hole.x, 0.0, HIGH); _wall(on, s, front, hole.y, to, 0.0, HIGH); _wall(on, s, front, hole.x, hole.y, hole.z, HIGH)
	# In the bay that was cleared: the plates that lean there, and the three feet of what stood in it.
	box(on, Vector3(0.6, 3.6, 1.65), Vector3(19.68, 1.8, 57.28)); for z: float in [57.55, 60.0, 62.45]: box(on, Vector3(0.34, 0.5, 0.34), Vector3(18.94, 0.25, z))


static func build(on: Node3D, hall: MillHall, crew: Commons) -> void:
	# The hall: floor, walls, ends.
	box(on, Vector3(46, 1, 104), Vector3(0, -0.5, 46))
	for s: float in [-1.0, 1.0]:
		box(on, Vector3(12.4, 32, 0.6), Vector3(s * 14.2, 16, 95.7)); box(on, Vector3(1, 15, 14), Vector3(s * 8.95, 7.5, 103.4))
	# The right wall has two ways through it: the port, and the mouth. Each is solid to its own shape round the hole.
	for r: Array in [[-2.0, 18.45, HIGH, 33.0], [21.55, 40.6, HIGH, 33.0], [47.4, 98.0, HIGH, 33.0], [18.45, 21.55, HIGH, 33.0], [40.6, 47.4, 7.9, 33.0]]: _wall(on, 1.0, RIBS, r[0], r[1], r[2], r[3])
	_sides(on)
	# Where the breathing sets hang the wall is as deep as it looks, for hands: a body still stops at its pipes.
	for r: Array in [[-2.0, 1.5, 7.5, 33.5], [4.3, 98.0, 7.5, 33.5], [1.5, 4.3, 7.5, 8.6], [1.5, 4.3, 10.5, 33.5]]: _wall(on, -1.0, RIBS, r[0], r[1], r[2], r[3])
	box(on, Vector3(1.3, 1.9, 2.8), Vector3(-20.8, 9.55, 2.9)); box(on, Vector3(0.2, 1.9, 2.8), Vector3(-18.55, 9.55, 2.9)).collision_layer = MillReclaim.KEEP_OUT
	box(on, Vector3(40, 34, 1), Vector3(0, 16, 0.05)); box(on, Vector3(18, 18, 0.6), Vector3(0, 23.9, 95.7)); box(on, Vector3(20, 1, 14), Vector3(0, -0.5, 104)); box(on, Vector3(18, 0.4, 14), Vector3(0, 15.0, 103))
	# Under the landing: three racks, the spare length of ring, a bench one can lay things on, lockers, and the ladder to the hoist.
	box(on, Vector3(0.50, 7.0, 0.46), Vector3(7.38, 3.5, 0.78))
	for r: Array in [[-10.75, -1.85, 1.9], [0.35, 5.15, 1.5], [7.9, 11.3, 0.945], [11.3, 12.85, 1.9]]: box(on, Vector3(r[1] - r[0], r[2], 1.25), Vector3((r[0] + r[1]) * 0.5, r[2] * 0.5, 1.17))
	# Balcony, stair, walkways.
	box(on, Vector3(40, 0.3, 5.1), Vector3(0, 7.85, 3.35)); var slope := atan2(8.0, 8.0); var long := 8.0 * sqrt(2.0)
	box(on, Vector3(2.20, 0.2, long), Vector3(-14, 4.0 - 0.10, 9.95 - 0.05), Vector3(slope, 0, 0))
	for x: float in [-15.12, -12.88]: box(on, Vector3(0.06, 1.35, long), Vector3(x, 4.55, 10.0), Vector3(slope, 0, 0))
	# The rail, with a gap where it is torn: -11.25 to -8.70.
	box(on, Vector3(0.75, 1.15, 0.08), Vector3(-11.625, 8.55, 5.84)); box(on, Vector3(22.70, 1.15, 0.08), Vector3(2.65, 8.55, 5.84))
	for r: Array in [[-15.60, 0.86], [-12.42, 0.86], [-16.42, 0.86], [15.4, 2.9]]: box(on, Vector3(r[1], 1.15, 0.08), Vector3(r[0], 8.55, 5.84))
	for s: float in [-1.0, 1.0]:
		box(on, Vector3(1.75, 0.25, 90), Vector3(s * 17.65, 7.875, 50.8))
		# Its rail stops at the cabin and goes on behind it.
		for r: Array in ([[5.8, 94.0]] if s < 0.0 else [[5.8, 34.75], [41.25, 94.0]]): box(on, Vector3(0.08, 1.15, r[1] - r[0]), Vector3(s * 16.86, 8.55, (r[0] + r[1]) * 0.5))
	for z: float in [43.0, 67.0]: box(on, Vector3(34, 0.2, 1.7), Vector3(0, MillHall.LEVEL + 3.3, z + 0.8))
	# The cabin: a floor a step up, with a slope to either door, and under it the beams it hangs on. Its walls are solid to their own shape.
	box(on, Vector3(3.5, 0.17, 6.4), Vector3(16.7, 8.085, 38)); box(on, Vector3(3.0, 1.9, 6.0), Vector3(15.9, 6.95, 38)); for s: float in [-1.0, 1.0]: box(on, Vector3(1.6, 0.06, 0.62), Vector3(17.43, 8.055, 38 + s * 3.42), Vector3(s * 0.28, 0, 0))
	# In it the desk, flat and then up to the glass; the lockers; and the chair, turned half away, with its back let down.
	for e: Array in MillCabin.STANDS: var t: Transform3D = MillCabin.room() * (e[1] as Transform3D); box(on, e[0], t.origin, t.basis.get_euler())
	# The mills.
	for z in MillHall.MILLS:
		# The drum, and the rim of its cold end. Solid right through, for things are swung against them.
		for r: Array in [[0.0, 5.7, 11.4], [-5.65, 6.04, 2.0]]: var c := box(on, Vector3.ONE, Vector3(MillHall.MILL_X + r[0], MillHall.DRUM_UP, z), Vector3(0, 0, PI / 2)); var s := CylinderShape3D.new(); s.radius = r[1]; s.height = r[2]; (c.get_child(0) as CollisionShape3D).shape = s
	for m: MeshInstance3D in hall.find_children("*", "MeshInstance3D", false, false):
		for name: String in ["MillBase", "Stator", "WallPort", "PortWall", "Mouth", "MouthWall", "RingHold", "RingBreak", "Trunk", "Cabin", "WatchPanes"]:
			if m.mesh == hall.pieces[name]: like(m)
	# The crew's side.
	var z := crew.position.z
	# Its floor, round the way down.
	var hole := Rect2(MillDeep.WAY.x - MillDeep.WIDE * 0.5, MillDeep.WAY.z - MillDeep.LONG * 0.5, MillDeep.WIDE, MillDeep.LONG)
	for r: Array in [[-15.0, 15.0, z - 1.0, hole.position.y], [-15.0, 15.0, hole.end.y, z + 51.0], [-15.0, hole.position.x, hole.position.y, hole.end.y], [hole.end.x, 15.0, hole.position.y, hole.end.y]]: box(on, Vector3(r[1] - r[0], 1, r[3] - r[2]), Vector3((r[0] + r[1]) * 0.5, -0.5, (r[2] + r[3]) * 0.5))
	# The far end, round the last door: its leaves are solid by themselves (MillFortyRoom).
	var gap := MillFortyRoom.DOOR; for s: float in [-1.0, 1.0]: box(on, Vector3(15.0 - gap.x, 16, 0.6), Vector3(s * (15.0 + gap.x) * 0.5, 8, z + 49.8))
	box(on, Vector3(gap.x * 2.0, 16.0 - gap.y, 0.6), Vector3(0, (16.0 + gap.y) * 0.5, z + 49.8))
	# The right wall has the way to the crew's lock through it.
	box(on, Vector3(1, 16, 52), Vector3(-13.9, 8, z + 25)); var way := MillPorch.AT.z; var half := MillPorch.WIDE * 0.5
	for r: Array in [[z - 1.0, way - half, 0.0], [way + half, z + 51.0, 0.0], [way - half, way + half, MillPorch.TALL]]: box(on, Vector3(1, 16.0 - r[2], r[1] - r[0]), Vector3(13.9, (16.0 + r[2]) * 0.5, (r[0] + r[1]) * 0.5))
	for s: float in [-1.0, 1.0]: box(on, Vector3(12.7, 16, 0.9), Vector3(s * 7.75, 8, z - 0.35))
	box(on, Vector3(3.0, 12.6, 0.9), Vector3(0, 9.4, z - 0.35)); box(on, Vector3(3.6, 0.8, 50), Vector3(12.0, 4.8, z + 25))
	for m: MeshInstance3D in crew.find_children("*", "MeshInstance3D", false, false):
		for name: String in ["Garden", "FallenPanel"]:
			if m.mesh == crew.pieces[name]: like(m)
