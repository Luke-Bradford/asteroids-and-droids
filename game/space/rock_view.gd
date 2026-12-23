class_name RockView
extends Node3D
## Draws one asteroid from its rules data, and keeps it up to date.

static var _meshes: Dictionary[int, ArrayMesh] = {}
static var _chunks: Array[Mesh] = []
static var _chunk_mats: Dictionary[String, Material] = {}
static var _veins: NoiseTexture2D

var rock: Dictionary
var mat := ShaderMaterial.new()
var _body := MeshInstance3D.new()
var _glow := 0.0
var _shown_left := -1.0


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
	if not _chunk_mats.has(ore):
		var m := Kit.surface("moon_meteor_01", 0.6, 0.35 if ore != "gravel" else 0.0, 0.8, 1.4, false).duplicate() as StandardMaterial3D
		m.vertex_color_use_as_albedo = false
		var col: Color = Sim.ORE_COLOURS[ore]
		m.albedo_color = col.lerp(Color(0.8, 0.78, 0.75), 0.45) * (0.9 if ore == "gravel" else 1.3)
		if ore != "gravel": m.emission_enabled = true; m.emission = col; m.emission_energy_multiplier = 0.12
		_chunk_mats[ore] = m
	return _chunk_mats[ore]


func setup(data: Dictionary) -> void:
	rock = data
	if _veins == null:
		_veins = NoiseTexture2D.new(); _veins.seamless = true; _veins.width = 512; _veins.height = 512
		var n := FastNoiseLite.new(); n.frequency = 0.012; n.fractal_octaves = 4; _veins.noise = n; _veins.generate_mipmaps = true
	_body.mesh = mesh_of(rock.shape)
	mat.shader = load("res://space/rock.gdshader")
	var dir := "res://assets/textures/%s/" % ("moon_meteor_01" if int(rock.id) % 3 else "rock_boulder_cracked")
	mat.set_shader_parameter("diff", load(dir + "diff.jpg")); mat.set_shader_parameter("nor", load(dir + "nor.jpg")); mat.set_shader_parameter("arm", load(dir + "arm.jpg"))
	mat.set_shader_parameter("veins", _veins); mat.set_shader_parameter("stretch", RockShape.variant(rock.shape).stretch)
	mat.set_shader_parameter("scale", 2.0 + rock.radius * 0.055)
	_body.material_override = mat; _body.scale = Vector3.ONE * rock.radius
	add_child(_body)
	refresh()


func refresh() -> void:
	var left := 0.0
	for s: Dictionary in rock.seams: left += s.left
	if left == _shown_left: return
	_shown_left = left
	var dirs := PackedVector4Array(); var cols := PackedVector3Array()
	for k in 6:
		if k < rock.seams.size():
			var s: Dictionary = rock.seams[k]; var c: Color = Sim.ORE_COLOURS[s.ore]
			dirs.append(Vector4(s.dir.x, s.dir.y, s.dir.z, s.size if s.left > 0.0 else 0.0)); cols.append(Vector3(c.r, c.g, c.b))
		else: dirs.append(Vector4.ZERO); cols.append(Vector3.ZERO)
	mat.set_shader_parameter("seams", dirs); mat.set_shader_parameter("seam_cols", cols)


## Place the rock as the ship sees it, and show the scan and the laser's mark on it.
func follow(sim: Sim, dt: float) -> void:
	transform = Transform3D(sim.rock_basis(rock), sim.rock_offset(rock))
	refresh()
	_glow = move_toward(_glow, 1.0 if rock.known == 2 else 0.0, dt * 0.7)
	mat.set_shader_parameter("lit", _glow)
	var on: bool = sim.beam_hit.on and sim.beam_hit.rock == rock.id
	var mark: Vector4 = mat.get_shader_parameter("cut") if mat.get_shader_parameter("cut") != null else Vector4.ZERO
	if on:
		var p: Vector3 = transform.affine_inverse() * (sim.beam_hit.point as Vector3) / rock.radius
		mark = Vector4(p.x, p.y, p.z, minf(1.0, mark.w + dt * 3.0))
	else: mark.w = maxf(0.0, mark.w - dt * 0.4)
	mat.set_shader_parameter("cut", mark)
