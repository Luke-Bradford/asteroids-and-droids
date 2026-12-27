extends SceneTree
## How ice looks, by itself in a bare passage: SHOTS=folder godot --path game -s dev/ice_look.gd

const W := 2.4
const H := 2.5
var cam := Camera3D.new()
var torch := SpotLight3D.new()
var ice: ShaderMaterial
var world := Node3D.new()

func mat(c: Color, rough := 0.6, metal := 0.0) -> StandardMaterial3D: var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = rough; m.metallic = metal; return m
func box(at: Vector3, size: Vector3, m: Material) -> void: var b := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = size; b.mesh = x; b.material_override = m; b.position = at; world.add_child(b)

## A passage's lining: its section goes round, inwards is out of the wall.
func tube(from: float, to: float, plug := false) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ring: Array = []; var r := 0.35; var hw := W / 2; var hh := H / 2
	for corner in 4:
		var c := [Vector2(hw - r, hh - r), Vector2(-hw + r, hh - r), Vector2(-hw + r, -hh + r), Vector2(hw - r, -hh + r)][corner] as Vector2
		for k in 7: var a := PI / 2 * (corner + k / 6.0); ring.append([c + Vector2(cos(a), sin(a)) * r, Vector2(cos(a), sin(a))])
	var fine: Array = []
	for k in ring.size():
		var a: Array = ring[k]; var b: Array = ring[(k + 1) % ring.size()]; var n := maxi(1, roundi((a[0] as Vector2).distance_to(b[0]) / 0.10))
		for j in n: fine.append([(a[0] as Vector2).lerp(b[0], j / float(n)), ((a[1] as Vector2).lerp(b[1], j / float(n))).normalized()])
	var rows := roundi((to - from) / 0.10); var n := fine.size()
	for z in rows + 1: for k in n: st.set_normal(-Vector3(fine[k][1].x, fine[k][1].y, 0)); st.add_vertex(Vector3(fine[k][0].x, fine[k][0].y, from + (to - from) * z / rows))
	for z in rows: for k in n:
		var a := z * n + k; var b := z * n + (k + 1) % n; for i: int in [a, b, a + n, b, b + n, a + n]: st.add_index(i)
	return st.commit()

func slab(size: Vector2) -> PlaneMesh: var p := PlaneMesh.new(); p.size = size; p.orientation = PlaneMesh.FACE_Z; p.subdivide_width = 40; p.subdivide_depth = 40; return p

## One feather of frost: a rib with leaves either side, each a thin bent blade. It grows along +y.
func feather() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rng := RandomNumberGenerator.new(); rng.seed = 4
	var blade := func(a: Vector3, along: Vector3, side: Vector3, wide: float) -> void:
		var n := along.cross(side).normalized(); var m := a + along * 0.45 + n * wide * 0.25; var b := a + along
		for t: Array in [[a, m + side * wide, m], [m, m + side * wide, b], [a, m, m - side * wide], [m, b, m - side * wide]]: var f := ((t[1] - t[0]) as Vector3).cross(t[2] - t[0]).normalized(); for v: Vector3 in t: st.set_normal(-f); st.set_color(Color(v.y, 0, 0)); st.add_vertex(v)
	for k in 16:
		var a := rng.randf() * TAU; var out := sqrt(rng.randf()) * 0.75; var long := rng.randf_range(0.45, 1.0) * (1.0 - out * 0.35); var along := Vector3(cos(a) * out, 1.0, sin(a) * out).normalized() * long
		var side := along.cross(Vector3(rng.randfn(), rng.randfn(), rng.randfn())).normalized(); blade.call(Vector3(cos(a), 0, sin(a)) * 0.10 * rng.randf(), along, side, long * rng.randf_range(0.035, 0.085))
	return st.commit()

func frost(count: int, size: float) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = feather(); mm.instance_count = count; var rng := RandomNumberGenerator.new(); rng.seed = 9; var from := Vector3(0, 0, -9)
	for k in count:
		var side := rng.randi_range(0, 3); var z := rng.randf_range(-7.5, -1.2); var u := rng.randf_range(-1.15, 1.15); var n := [Vector3.LEFT, Vector3.RIGHT, Vector3.UP, Vector3.DOWN][side] as Vector3; var at: Vector3 = [Vector3(W / 2, u, z), Vector3(-W / 2, u, z), Vector3(u, -H / 2, z), Vector3(u, H / 2, z)][side]
		if rng.randf() < 0.62: var s := signf(u); u = s * (1.18 - 0.14 * rng.randf() * rng.randf()); at = [Vector3(W / 2, u, z), Vector3(-W / 2, u, z), Vector3(u, -H / 2, z), Vector3(u, H / 2, z)][side]
		var grow := (n * rng.randf_range(0.5, 1.0) + (from - at).normalized() * 0.55 + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * 0.22).normalized(); var x := grow.cross(Vector3(rng.randfn(), rng.randfn(), rng.randfn())).normalized(); var s := size * exp(rng.randfn() * 0.45)
		mm.set_instance_transform(k, Transform3D(Basis(x, grow, x.cross(grow)).scaled(Vector3.ONE * s), at))
	var i := MultiMeshInstance3D.new(); i.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://mill/frost.gdshader"); i.material_override = m; return i

func _init() -> void:
	root.size = Vector2i(1280, 720); root.add_child(world); var e := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.5, 0.6, 0.7); env.ambient_light_energy = 0.03; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.glow_enabled = true; env.glow_intensity = 0.35; e.environment = env; world.add_child(e)
	var pale := mat(Color(0.5, 0.5, 0.47)); var dark := mat(Color(0.10, 0.11, 0.12)); var orange := mat(Color(0.45, 0.17, 0.05)); var steel := mat(Color(0.5, 0.5, 0.5), 0.35, 0.9)
	box(Vector3(0, -H / 2 - 0.05, -6), Vector3(W, 0.1, 14), dark); box(Vector3(0, H / 2 + 0.05, -6), Vector3(W, 0.1, 14), pale)
	for s: float in [-1, 1]:
		for k in 9: box(Vector3(s * (W / 2 + 0.05), 0.3, 0.2 - k * 1.5), Vector3(0.1, 1.7, 1.42), pale); box(Vector3(s * (W / 2 + 0.05), -0.9, 0.2 - k * 1.5), Vector3(0.1, 0.6, 1.42), pale)
		box(Vector3(s * (W / 2 + 0.12), 0, -6), Vector3(0.1, H, 14), dark); box(Vector3(s * (W / 2 - 0.10), -0.25, -6), Vector3(0.045, 0.045, 13), steel)
	box(Vector3(-0.85, -0.75, -5.2), Vector3(0.5, 1.0, 0.8), orange); box(Vector3(0, 0, -12.9), Vector3(W, H, 0.1), pale); box(Vector3(0.65, -0.2, -8.6), Vector3(0.9, 2.0, 0.08), orange); box(Vector3(0.1, -1.1, -4.2), Vector3(0.35, 0.18, 0.22), steel)
	var bulb := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.06; sp.height = 0.12; bulb.mesh = sp; var bm := mat(Color.WHITE); bm.emission_enabled = true; bm.emission = Color(1.0, 0.7, 0.4); bm.emission_energy_multiplier = 12.0; bulb.material_override = bm; bulb.position = Vector3(-0.3, 0.1, -9.0); world.add_child(bulb); var ol := OmniLight3D.new(); ol.position = bulb.position; ol.light_color = Color(1.0, 0.72, 0.42); ol.light_energy = 2.2; ol.omni_range = 6.0; world.add_child(ol)
	cam.fov = 72; world.add_child(cam); torch.spot_range = 22; torch.spot_angle = 34; torch.light_energy = 9; torch.light_color = Color(0.93, 0.96, 1.0); torch.shadow_enabled = true; cam.add_child(torch); torch.position = Vector3(0.15, 0.12, 0)
	ice = ShaderMaterial.new(); ice.shader = load("res://mill/ice.gdshader"); var nt := NoiseTexture3D.new(); nt.width = 64; nt.height = 64; nt.depth = 64; nt.seamless = true; nt.normalize = true; var fn := FastNoiseLite.new(); fn.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; fn.frequency = 0.05; fn.fractal_octaves = 3; nt.noise = fn; ice.set_shader_parameter("lumps", nt); await nt.changed
	var shots := [["film", 0.05, 0.0, "tube"], ["thick", 0.45, 0.0, "tube"], ["milk", 0.12, 0.8, "tube"], ["half", 0.4, 0.35, "tube"], ["wall", 0.1, 0.0, "slab"], ["frost", 0.03, 0.55, "tube"], ["frost_near", 0.03, 0.55, "tube"]]
	for s: Array in shots:
		var m := MeshInstance3D.new(); m.material_override = ice; m.mesh = tube(-12.5, -1.5) if s[3] == "tube" else slab(Vector2(W, H)); m.position = Vector3.ZERO if s[3] == "tube" else Vector3(0, 0, -2.6); m.extra_cull_margin = 2.0; world.add_child(m)
		ice.set_shader_parameter("stands", s[1]); ice.set_shader_parameter("white", s[2]); ice.set_shader_parameter("lamp", Vector4(-0.3, 0.1, -9.0, 1.0))
		cam.position = Vector3(0.35, 0.15, 0.6); cam.rotation = Vector3(-0.06, 0.05, 0); ice.set_shader_parameter("torch", Vector4(cam.position.x, cam.position.y, cam.position.z, 1.0))
		var fr: Node3D = null
		if (s[0] as String).begins_with("frost"): fr = frost(9000, 0.075); world.add_child(fr)
		if s[0] == "frost_near": cam.position = Vector3(0.5, 0.1, -2.2); cam.rotation = Vector3(-0.1, -0.75, 0); ice.set_shader_parameter("torch", Vector4(cam.position.x, cam.position.y, cam.position.z, 1.0))
		for k in 12: await process_frame
		root.get_texture().get_image().save_png(OS.get_environment("SHOTS") + "/%s.png" % s[0]); m.queue_free(); if fr != null: fr.queue_free()
		await process_frame
	quit()
