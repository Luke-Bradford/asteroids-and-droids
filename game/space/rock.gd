class_name Rock
extends RefCounted
## Makes asteroid shapes: a lumpy body, broken faces, and craters.

static func shape(seed_value: int, rings := 72) -> ArrayMesh:
	var rng := RandomNumberGenerator.new(); rng.seed = seed_value
	var broad := FastNoiseLite.new(); broad.seed = seed_value; broad.frequency = 0.75; broad.fractal_octaves = 3
	var fine := FastNoiseLite.new(); fine.seed = seed_value + 7; fine.frequency = 2.6; fine.fractal_octaves = 5
	fine.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	var craters: Array[Vector4] = []
	for k in 26:
		var dir := Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized()
		craters.append(Vector4(dir.x, dir.y, dir.z, 0.07 + 0.3 * pow(rng.randf(), 2.5)))
	var cuts: Array[Plane] = []
	for k in 7:
		cuts.append(Plane(Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized(), rng.randf_range(0.72, 0.95)))
	var stretch := Vector3(rng.randf_range(0.8, 1.35), rng.randf_range(0.65, 0.95), rng.randf_range(0.8, 1.2))
	var columns := rings * 2
	var points := PackedVector3Array(); var colours := PackedColorArray()
	for r in rings + 1:
		for c in columns + 1:
			var theta := PI * r / rings; var phi := TAU * (c % columns) / columns
			var d := Vector3(sin(theta) * cos(phi), cos(theta), sin(theta) * sin(phi))
			var h := 1.0 + broad.get_noise_3dv(d) * 0.55
			for cut in cuts:
				var facing := d.dot(cut.normal)
				if facing > 0.0: h = minf(h, lerpf(h, cut.d / facing, 0.85))
			h += fine.get_noise_3dv(d) * 0.055
			var dark := 0.0
			for k in craters:
				var gap := acos(clampf(d.dot(Vector3(k.x, k.y, k.z)), -1, 1)) / k.w
				if gap < 1.5:
					h += k.w * (0.34 * (minf(gap * gap, 1.0) - 1.0) + 0.1 * exp(-pow((gap - 1.05) * 6.0, 2.0)))
					if gap < 1.0: dark = maxf(dark, 1.0 - gap)
			points.append(d * h * stretch)
			colours.append(Color.from_hsv(0.07, 0.1, 0.62 - dark * 0.18 + fine.get_noise_3dv(d * 1.7) * 0.12))
	var normals := PackedVector3Array(); normals.resize(points.size())
	var ids := PackedInt32Array()
	for r in rings:
		for c in columns:
			var a := r * (columns + 1) + c
			var b := a + columns + 1
			for t: Array in [[a, a + 1, b], [a + 1, b + 1, b]]:
				ids.append_array([t[0], t[1], t[2]])
				var n: Vector3 = (points[t[2]] - points[t[0]]).cross(points[t[1]] - points[t[0]])
				for k: int in t: normals[k] += n
	for r in rings + 1:
		var a := r * (columns + 1)
		var n := normals[a] + normals[a + columns]
		normals[a] = n; normals[a + columns] = n
	for k in normals.size(): normals[k] = normals[k].normalized()
	var arrays := []; arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points; arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colours; arrays[Mesh.ARRAY_INDEX] = ids
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func material(texture := "moon_meteor_01") -> StandardMaterial3D:
	var mat := Kit.surface(texture, 0.55, 0.0, 1.0, 1.6, false)
	return mat
