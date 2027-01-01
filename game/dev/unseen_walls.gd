extends SceneTree
## Where somebody who walks is stopped by nothing they can see, and where they can stand inside something they do see. It goes everywhere that can be
## walked to from a place, and at every half metre feels round about for what is solid and for what is drawn, and tells where the two do not agree.
## AAD_SANDBOX=1 [PLACE=hall|landing|lock|commons|plant|wheel] godot --headless --path game -s dev/unseen_walls.gd

const DRAWN := 1 << 20
const STEP := 0.5
## Nearer than this to what is drawn is near enough; and as far into it as this is not seen.
const SHORT := 0.75
const INTO := 0.14
## Where one starts from, and the box it keeps to.
const PLACES := {
	"hall": [Vector3(0, 0.1, 66), AABB(Vector3(-21, -0.6, 0), Vector3(42, 3, 97))],
	"landing": [Vector3(3, 8.1, 3), AABB(Vector3(-21, 7.5, 0), Vector3(42, 3, 96))],
	"lock": [Vector3(14.4, 0.1, 117), AABB(Vector3(8, -0.6, 97), Vector3(26, 3, 22))],
	"commons": [Vector3(0, 0.1, 112), AABB(Vector3(-20, -0.6, 97), Vector3(40, 3, 62))],
	"wheel": [Vector3(1.8, -8.9, 143.5), AABB(Vector3(-24, -9.6, 100), Vector3(48, 3.4, 60))],
	"plant": [Vector3(0.2, -8.9, 185), AABB(Vector3(-30, -9.6, 158), Vector3(60, 3.4, 70))],
}
var g: MillGame
var space: PhysicsDirectSpaceState3D
var _skip: Array[RID] = []


func _initialize() -> void:
	root.size = Vector2i(640, 360); g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	for f: String in ["hall", "ground", "balcony", "commons"]: g.sim.flags[f] = true
	for k in 30: await physics_frame
	space = root.get_world_3d().direct_space_state; _skip = [g.body.get_rid()]; g.body.collision_layer = 0; var only := OS.get_environment("PLACE")
	for name: String in PLACES:
		if only != "" and only != name: continue
		# A room is only drawn for whoever is in it.
		var place: Array = PLACES[name]; g.body.position = place[0]; g.body.velocity = Vector3.ZERO; for k in 40: await physics_frame
		var drawn := _draw(place[1]); await physics_frame; await physics_frame; _walk(name, place[0], place[1]); drawn.free()
	quit()


## Everything that is drawn there, made solid on a layer of its own.
func _draw(box: AABB) -> Node3D:
	var all := Node3D.new(); root.add_child(all); var made := {}
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree() or m.layers & ((1 << 9) | 1) == 1 << 9 or g.arms.is_ancestor_of(m): continue
		if not (m.global_transform * m.get_aabb()).intersects(box.grow(2.5)): continue
		if not made.has(m.mesh):
			var s := ConcavePolygonShape3D.new(); s.backface_collision = true; var faces := m.mesh.get_faces(); if _flat(faces): continue
			s.set_faces(faces); made[m.mesh] = s
		var b := StaticBody3D.new(); b.collision_layer = DRAWN; b.collision_mask = 0; b.set_meta("of", _called(m)); var c := CollisionShape3D.new(); c.shape = made[m.mesh]; b.add_child(c); all.add_child(b); b.global_transform = m.global_transform
	print("%d drawn things" % all.get_child_count()); return all


## Nothing that could be made solid: the unmade quads of a cable, all in one point.
static func _flat(faces: PackedVector3Array) -> bool:
	for k in range(0, faces.size() - 2, 3): if (faces[k + 1] - faces[k]).cross(faces[k + 2] - faces[k]).length_squared() > 1.0e-9: return false
	return true


func _called(m: MeshInstance3D) -> String:
	var n: Variant = g.view.hall.pieces.find_key(m.mesh)
	if n != null: return n
	return m.get_path().get_concatenated_names().replace("Mill/", "").right(60) if m.mesh.resource_name == "" else m.mesh.resource_name


func _ray(from: Vector3, to: Vector3, mask: int) -> Dictionary: var q := PhysicsRayQueryParameters3D.create(from, to, mask, _skip); return space.intersect_ray(q)


func _walk(name: String, from: Vector3, box: AABB) -> void:
	var body := CapsuleShape3D.new(); body.radius = 0.25; body.height = 0.95; var q := PhysicsShapeQueryParameters3D.new(); q.shape = body; q.collision_mask = 1 | MillSolid.LEGS | MillReclaim.KEEP_OUT; q.exclude = _skip
	var seen := {}; var todo: Array[Vector3] = [from]; seen[Vector2i.ZERO] = true; var short := {}; var inside := {}; var stood := 0
	while not todo.is_empty():
		var p: Vector3 = todo.pop_back(); stood += 1
		for k in 16:
			var way := Vector3(sin(k * TAU / 16.0), 0, cos(k * TAU / 16.0)); var stop := 9.0
			q.transform.origin = p + Vector3(0, 0.88, 0); q.motion = way * 1.0; var free := space.cast_motion(q)[0]
			if k % 4 == 0:
				var key := Vector2i(roundi((p.x - from.x + way.x * STEP) / STEP), roundi((p.z - from.z + way.z * STEP) / STEP))
				if not seen.has(key) and free >= STEP:
					var at := p + way * STEP; var floor_ := _ray(at + Vector3(0, 0.45, 0), at - Vector3(0, 0.45, 0), 1)
					if not floor_.is_empty() and box.has_point(floor_.position): seen[key] = true; todo.append(floor_.position)
			if free >= 1.0: continue
			stop = free + 0.25; var at_ := p + way * free; var near := 9.0; var who := ""
			# What is drawn there, before the chest and the knees and a little to either side.
			for high: float in [0.45, 0.6, 0.8, 1.0, 1.2, 1.35]:
				for off: float in [-0.2, 0.0, 0.2]:
					var o := at_ + Vector3(0, high, 0) + way.cross(Vector3.UP) * off; var hit := _ray(o, o + way * 4.0, DRAWN)
					if not hit.is_empty() and o.distance_to(hit.position) < near: near = o.distance_to(hit.position); who = (hit.collider as Node).get_meta("of")
			var gap := near - 0.25; var where := Vector3i((at_ + way * 0.25).round())
			if gap > SHORT:
				var by := _solid(q, p + way * (free + 0.04)); if by != "": _note(short, where, gap, way, "%s; %s" % [who, by])
			elif gap < -INTO: _note(inside, where, -gap, way, who)
	for d: Dictionary in [short, inside]:
		for k: Vector3i in d.keys(): if d[k][3] < 4: d.erase(k)
	print("== %s: stood in %d places" % [name, stood])
	for what: Array in [["stopped by nothing", short], ["inside what is drawn", inside]]:
		var all: Array = (what[1] as Dictionary).values(); all.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1]); print("  %s: %d" % [what[0], all.size()])
		var told := {}
		for e: Array in all:
			var by: String = (e[4] as String).get_slice("; ", 1) if "; " in e[4] else e[4]; told[by] = told.get(by, 0) + 1
			if told[by] == 1: print("    %s %.2f m, going %s, %d times, %s" % [e[0], e[1], (e[2] as Vector3).snapped(Vector3.ONE * 0.1), e[3], e[4]])


## What it is that stops one there, if it is a plain box. What is solid by its own mesh is as it is drawn.
func _solid(q: PhysicsShapeQueryParameters3D, at: Vector3) -> String:
	q.transform.origin = at + Vector3(0, 0.88, 0)
	for h in space.intersect_shape(q, 4):
		var b: Node3D = h.collider; var s: Shape3D = (b.find_children("*", "CollisionShape3D", false, false)[0] as CollisionShape3D).shape if not b.find_children("*", "CollisionShape3D", false, false).is_empty() else null
		if s is BoxShape3D: return "box %s at %s on %d" % [(s as BoxShape3D).size.snapped(Vector3.ONE * 0.01), b.global_position.snapped(Vector3.ONE * 0.01), b.collision_layer]
	return ""


func _note(into: Dictionary, where: Vector3i, much: float, way: Vector3, who: String) -> void:
	if not into.has(where): into[where] = [where, much, way, 0, who]
	var e: Array = into[where]; e[3] += 1
	if much > e[1]: e[1] = much; e[2] = way; e[4] = who
