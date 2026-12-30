extends SceneTree
## What tools/blender/folk_pack.py wrote, turned into what the game loads: shapes, and the pages that move them.
## FOLK_WORK=<folder> godot --headless --path . -s tools/folk_make.gd [-- a b ..]
const OUT := "res://assets/models/folk/"
const WEAVES := 8
const LATER := 1.6


func _initialize() -> void:
	var from := OS.get_environment("FOLK_WORK"); var letters := OS.get_cmdline_user_args(); if letters.is_empty(): letters = "a b c d e f g h i j".split(" "); _shared(from)
	for k: String in letters: if FileAccess.file_exists("%s/%s.folk" % [from, k]): _one("%s/%s.folk" % [from, k], k)
	if FileAccess.file_exists(from + "/covers.folk"): _covers(from + "/covers.folk")
	quit()


## Those in bed: each a blanket, and a head and a hand if there is anybody in it.
func _covers(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.READ); var long := f.get_32(); var d: Dictionary = JSON.parse_string(f.get_buffer(long).get_string_from_utf8()); var from := f.get_position()
	var row := func(n: String) -> PackedByteArray: var r: Array = d.rows[n]; f.seek(from + int(r[0])); return f.get_buffer(int(r[1]))
	for n: String in d.names:
		var m := ArrayMesh.new()
		for part: String in ["wool", "solid", "hair"]: if d.has(n + "_" + part): _surface(m, n + "_" + part, d, row)
		ResourceSaver.save(m, OUT + n + ".res", ResourceSaver.FLAG_COMPRESS); print(n, ": ", m.get_aabb())


func _shared(from: String) -> void:
	var all := Image.load_from_file(OUT + "weaves.png"); var w := all.get_width(); var each: Array[Image] = []
	for k in WEAVES: var i := all.get_region(Rect2i(0, k * w, w, w)); i.convert(Image.FORMAT_RGBA8); i.generate_mipmaps(); i.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC); each.append(i)
	var t := Resource.new(); t.set_meta("each", each); ResourceSaver.save(t, OUT + "weaves.res", ResourceSaver.FLAG_COMPRESS)
	var m := Image.load_from_file(OUT + "mends.png"); m.generate_mipmaps(); ResourceSaver.save(ImageTexture.create_from_image(m), OUT + "mends.res", ResourceSaver.FLAG_COMPRESS)
	# Hair that is made smaller must not get thinner: each smaller picture is let hide as much as the first.
	var s := Image.load_from_file(OUT + "strands.png"); var full := _hides(s, 1.0); var data := s.get_data(); var small := s
	while small.get_width() > 1 or small.get_height() > 1:
		small = small.duplicate(); small.resize(maxi(1, small.get_width() / 2), maxi(1, small.get_height() / 2), Image.INTERPOLATE_BILINEAR); var a := 0.5; var b := 6.0
		for q in 14:
			var c := (a + b) * 0.5
			if _hides(small, c) < full: a = c
			else: b = c
		var out: Image = small.duplicate(); for y in out.get_height(): for x in out.get_width(): var c := out.get_pixel(x, y); c.a = minf(1.0, c.a * a); out.set_pixel(x, y, c)
		data.append_array(out.get_data())
	ResourceSaver.save(ImageTexture.create_from_image(Image.create_from_data(s.get_width(), s.get_height(), true, Image.FORMAT_RGBA8, data)), OUT + "strands.res", ResourceSaver.FLAG_COMPRESS)


static func _hides(i: Image, much: float) -> float:
	var n := 0; var step := maxi(1, i.get_width() / 128); var all := 0
	for y in range(0, i.get_height(), step): for x in range(0, i.get_width(), step): all += 1; n += int(i.get_pixel(x, y).a * much > 0.42)
	return float(n) / all


func _one(path: String, k: String) -> void:
	var f := FileAccess.open(path, FileAccess.READ); var long := f.get_32(); var d: Dictionary = JSON.parse_string(f.get_buffer(long).get_string_from_utf8()); var from := f.get_position()
	var row := func(n: String) -> PackedByteArray: var r: Array = d.rows[n]; f.seek(from + int(r[0])); return f.get_buffer(int(r[1]))
	var tall := int(d.pictures) * int(d.lines); var page := Image.create_from_data(4096, tall, false, Image.FORMAT_RGBA16, row.call("page")); ResourceSaver.save(ImageTexture.create_from_image(page), OUT + k + "_page.res", ResourceSaver.FLAG_COMPRESS)
	var held := Image.create_from_data(int(d.bones) * 3, int(d.pictures), false, Image.FORMAT_RGBAF, row.call("bones")); ResourceSaver.save(ImageTexture.create_from_image(held), OUT + k + "_bones.res", ResourceSaver.FLAG_COMPRESS)
	var box := AABB(Vector3(d.low[0], 0, d.low[2]), Vector3.ZERO).expand(Vector3(d.high[0], d.tall * 1.03, d.high[2])).grow(0.12); var cloth := ArrayMesh.new(); _surface(cloth, "cloth", d, row); cloth.custom_aabb = box
	for n: String in ["tall", "ahead", "stride", "keys", "lines", "pictures", "low", "high", "kind", "wool", "soles"]: cloth.set_meta(n, d[n])
	ResourceSaver.save(cloth, OUT + k + "_cloth.res", ResourceSaver.FLAG_COMPRESS)
	for i in 2: var m := ArrayMesh.new(); _surface(m, "solid%d" % i, d, row); _surface(m, "hair%d" % i, d, row); m.custom_aabb = box; ResourceSaver.save(m, OUT + "%s_who%d.res" % [k, i], ResourceSaver.FLAG_COMPRESS)
	print(k, ": ", tall, " lines, ", box)


func _surface(m: ArrayMesh, n: String, d: Dictionary, row: Callable) -> void:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = _three(row.call(n + "_co")); a[Mesh.ARRAY_NORMAL] = _three(row.call(n + "_n")); a[Mesh.ARRAY_TEX_UV] = _two(row.call(n + "_uv")); if d.rows.has(n + "_uv2"): a[Mesh.ARRAY_TEX_UV2] = _two(row.call(n + "_uv2"))
	var c: PackedByteArray = row.call(n + "_colour"); var colours := PackedColorArray(); colours.resize(c.size() / 4); for i in colours.size(): colours[i] = Color8(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], c[i * 4 + 3])
	a[Mesh.ARRAY_COLOR] = colours; a[Mesh.ARRAY_CUSTOM0] = (row.call(n + "_own") as PackedByteArray).to_float32_array(); a[Mesh.ARRAY_INDEX] = (row.call(n + "_i0") as PackedByteArray).to_int32_array(); var less := {}
	if n.begins_with("hair") or n.ends_with("hair"): for i in range(1, (d[n] as Array).size()): less[float(d[n][i])] = (row.call("%s_i%d" % [n, i]) as PackedByteArray).to_int32_array()
	else:
		# What is seen from further off, with fewer faces: worked out for how they stand, and so called for a little later than it says.
		var all := ImporterMesh.new(); all.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); all.generate_lods(25.0, 60.0, [])
		for i in all.get_surface_lod_count(0): var off := all.get_surface_lod_size(0, i); if off < 0.09: less[off * (LATER if n == "cloth" else 1.2)] = all.get_surface_lod_indices(0, i)
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], less, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)


static func _three(b: PackedByteArray) -> PackedVector3Array: return b.to_vector3_array()
static func _two(b: PackedByteArray) -> PackedVector2Array: return b.to_vector2_array()
