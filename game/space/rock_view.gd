class_name RockView
extends Node3D
## Draws one asteroid from its rules data, and keeps it up to date.

static var _meshes: Dictionary[int, ArrayMesh] = {}
static var _chunks: Array[Mesh] = []
static var _chunk_mats: Dictionary[String, Material] = {}
const FAR := 2200.0

var rock: Dictionary
var mat := ShaderMaterial.new()
var _far := MeshInstance3D.new()
var _blocks: Dictionary[Vector3i, MeshInstance3D] = {}
var _todo: Array[Vector3i] = []
var _tasks: Array[Array] = []
var _made := false
var _points := MeshInstance3D.new()
var _points_mat := ShaderMaterial.new()
var _shown := 0
var _wait := 0.0
var _hot := PackedVector4Array()


static func mesh_of(index: int) -> ArrayMesh:
	if _meshes.has(index): return _meshes[index]
	var shape := RockShape.variant(index)
	var wide := RockShape.COLUMNS + 1
	var points := PackedVector3Array(); var colours := PackedColorArray(); var ids := PackedInt32Array()
	for r in RockShape.RINGS + 1:
		for c in wide:
			var k := r * RockShape.COLUMNS + c % RockShape.COLUMNS
			points.append(RockShape.direction(r, c % RockShape.COLUMNS) * shape.heights[k] * shape.stretch)
			var s := shape.shades[k]; colours.append(Color(s, s * 0.96, s * 0.9))
	var normals := PackedVector3Array(); normals.resize(points.size())
	for r in RockShape.RINGS:
		for c in RockShape.COLUMNS:
			var a := r * wide + c; var b := a + wide
			for t: PackedInt32Array in [PackedInt32Array([a, b, a + 1]), PackedInt32Array([a + 1, b, b + 1])]:
				ids.append_array(t)
				var n := (points[t[2]] - points[t[0]]).cross(points[t[1]] - points[t[0]])
				for k in t: normals[k] += n
	for r in RockShape.RINGS + 1:
		var a := r * wide; var n := normals[a] + normals[a + wide - 1]
		normals[a] = n; normals[a + wide - 1] = n
	for k in normals.size(): normals[k] = normals[k].normalized() if normals[k].length_squared() > 0.0 else points[k].normalized()
	var arrays := []; arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points; arrays[Mesh.ARRAY_NORMAL] = normals; arrays[Mesh.ARRAY_COLOR] = colours; arrays[Mesh.ARRAY_INDEX] = ids
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	_meshes[index] = mesh
	return mesh


static func chunk_mesh(index: int) -> Mesh:
	if _chunks.is_empty():
		for id: String in ["moon_rock_02", "moon_rock_03", "moon_rock_05", "moon_rock_07"]:
			var node := Kit.model(id, Transform3D.IDENTITY)
			var found := node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
			var from := found.mesh; var box := from.get_aabb(); var size := maxf(box.size.x, maxf(box.size.y, box.size.z))
			var tool := SurfaceTool.new()
			tool.append_from(from, 0, Transform3D(Basis.from_scale(Vector3.ONE / size), -box.get_center() / size))
			_chunks.append(tool.commit()); node.free()
	return _chunks[index]


static func chunk_material(ore: String) -> Material:
	if _chunk_mats.has(ore): return _chunk_mats[ore]
	var m := ShaderMaterial.new(); m.shader = load("res://space/rock.gdshader"); var dir := "res://assets/textures/moon_meteor_01/"
	for map: String in ["diff", "nor", "arm"]: m.set_shader_parameter(map, load(dir + map + ".jpg"))
	# Broken out of a vein, so mostly metal with stone still on it. Uncut lumps look the same at any size.
	m.set_shader_parameter("metres", 0.7); m.set_shader_parameter("whole", {"iron": Vector4(0.62, 0, 0, 1), "nickel": Vector4(0, 0.62, 0, 1), "crystal": Vector4(0, 0, 0.64, 1)}.get(ore, Vector4(-1, -1, -1, 1)))
	_chunk_mats[ore] = m; return m


func setup(data: Dictionary) -> void:
	rock = data; _hot.resize(12)
	mat.shader = load("res://space/rock.gdshader"); var dir := "res://assets/textures/%s/" % ("moon_meteor_01" if int(rock.id) % 3 else "rock_boulder_cracked")
	mat.set_shader_parameter("diff", load(dir + "diff.jpg")); mat.set_shader_parameter("nor", load(dir + "nor.jpg")); mat.set_shader_parameter("arm", load(dir + "arm.jpg"))
	# Until its real surface has been worked out, and from a long way off, a plain lump stands in.
	var far := mat.duplicate() as ShaderMaterial; far.set_shader_parameter("size", rock.radius * 0.86); far.set_shader_parameter("whole", Vector4(-1, -1, -1, 1)); _far.mesh = mesh_of(rock.shape_id); _far.material_override = far; _far.scale = Vector3.ONE * rock.radius * 0.86; add_child(_far)
	_points_mat.shader = load("res://space/lidar.gdshader"); _points.material_override = _points_mat; _points.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_points)


static func _build(m: VoxelRock, at: Vector3i, box: Array) -> void: box.append(m.mesh_block(at.x, at.y, at.z))


func _show_block(at: Vector3i, arrays: Array) -> void:
	if arrays.is_empty():
		if _blocks.has(at): _blocks[at].queue_free(); _blocks.erase(at)
		return
	if not _blocks.has(at): var made := MeshInstance3D.new(); made.material_override = mat; made.visible = _made; add_child(made); _blocks[at] = made
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays); _blocks[at].mesh = mesh


## Threads must be done with before the game closes.
func close() -> void:
	for t in _tasks: WorkerThreadPool.wait_for_task_completion(t[0])
	_tasks.clear()


## Draw what has been worked out, and what has been cut since.
func _keep_up(m: VoxelRock) -> void:
	if not _made and _todo.is_empty() and _tasks.is_empty():
		for k in VoxelRock.BLOCKS ** 3: _todo.append(Vector3i(k % VoxelRock.BLOCKS, k / VoxelRock.BLOCKS % VoxelRock.BLOCKS, k / VoxelRock.BLOCKS ** 2))
		m.dirty.clear()
	for k in range(_tasks.size() - 1, -1, -1):
		if not WorkerThreadPool.is_task_completed(_tasks[k][0]): continue
		WorkerThreadPool.wait_for_task_completion(_tasks[k][0]); _show_block(_tasks[k][1], _tasks[k][2][0]); _tasks.remove_at(k)
	while not _todo.is_empty() and _tasks.size() < 6: var at: Vector3i = _todo.pop_back(); var box := []; _tasks.append([WorkerThreadPool.add_task(RockView._build.bind(m, at, box)), at, box])
	if not _made:
		if not _todo.is_empty() or not _tasks.is_empty(): return
		_made = true; _far.visible = false
		for b: Vector3i in _blocks: _blocks[b].visible = true
	# A cut touches a few blocks at a time, each about a millisecond's work.
	var n := 0
	for at: Vector3i in m.dirty.keys():
		_show_block(at, m.mesh_block(at.x, at.y, at.z)); m.dirty.erase(at); n += 1
		if n >= 4: break


func follow(field: Field, sun: Vector3, dt: float) -> void:
	var far := field.distance(rock); visible = far < FAR
	if not visible: return
	transform = field.pose(rock); var inside := field.turn_of(rock).transposed(); var warm := Basis(rock.axis, -0.5 * signf(rock.rate))
	for m: ShaderMaterial in ([mat] if _made else [mat, _far.material_override as ShaderMaterial]): m.set_shader_parameter("sun", inside * sun); m.set_shader_parameter("noon", inside * (warm * sun))
	if field.matter.has(rock.id): _keep_up(field.matter[rock.id])
	for k in _hot.size(): _hot[k].w = maxf(0.0, _hot[k].w - dt * (0.10 + _hot[k].w * 0.16))
	if field.beam.on and field.beam.rock == rock.id:
		var p: Vector3 = field.beam.local; var spot := 0
		for k in _hot.size():
			if _hot[k].w > 0.0 and Vector3(_hot[k].x, _hot[k].y, _hot[k].z).distance_to(p) < 1.6: spot = k; break
			if _hot[k].w < _hot[spot].w: spot = k
		_hot[spot] = Vector4(p.x, p.y, p.z, 1.0)
	mat.set_shader_parameter("hot", _hot); _points.visible = field.lidar and field.target == rock.id
	_wait -= dt; var cloud: PackedVector3Array = rock.cloud
	if _wait > 0.0 or cloud.is_empty() or (cloud.size() == _shown and not (field.lidar and field.target == rock.id)): return
	_wait = 0.15; _shown = cloud.size(); var cols := PackedColorArray(); cols.resize(_shown); var shine: PackedFloat32Array = rock.shine
	for k in _shown: cols[k] = Color(shine[k], 0, 0)
	var arrays := []; arrays.resize(Mesh.ARRAY_MAX); arrays[Mesh.ARRAY_VERTEX] = cloud; arrays[Mesh.ARRAY_COLOR] = cols; var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, arrays); _points.mesh = mesh
