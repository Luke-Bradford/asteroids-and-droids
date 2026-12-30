extends SceneTree
## Pictures of the Forty by themselves, in a plain dark room: by one warm lamp as in theirs, by a droid's lamp, or in even light. One picture for each
## line of a list, so that one turn at the graphics card does for all: name who=0,1,2 do=stand:0.2 light=lamp|droid|day face=0 eye=x,y,z at=x,y,z fov=40
## AAD_SANDBOX=1 SHOTS=<folder> LIST=<file> godot -s dev/folk_stills.gd
const AS_IT_IS := {"who": "0,1,2,3,4", "do": "stand:0.1", "light": "lamp", "face": "0", "eye": "0,1.35,4.2", "at": "0,0.9,0", "fov": "40", "apart": "1.0", "lamp": "1.6,1.35,1.1", "w": "1600", "h": "900", "glass": "0", "lod": "1", "away": "0", "shade": "1", "bias": "0.02"}

func _initialize() -> void: _go.call_deferred()
func _three(s: String) -> Vector3: var a := s.split_floats(","); return Vector3(a[0], a[1], a[2])


func _go() -> void:
	root.positional_shadow_atlas_size = 8192; root.use_taa = true; root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; var world := Node3D.new(); root.add_child(world); var grey := StandardMaterial3D.new(); grey.albedo_color = Color(0.20, 0.19, 0.17); grey.roughness = 0.8
	for b: Array in [[Vector3(30, 0.2, 30), Vector3(0, -0.1, 0)], [Vector3(30, 6, 0.2), Vector3(0, 3, -3.4)]]: var m := MeshInstance3D.new(); var c := BoxMesh.new(); c.size = b[0]; m.mesh = c; m.position = b[1]; m.material_override = grey; world.add_child(m)
	var env := WorldEnvironment.new(); var e := Hall.environment(false); env.environment = e; e.volumetric_fog_enabled = false; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.75, 0.82, 1.0); e.tonemap_exposure = 1.15; world.add_child(env)
	var eye := Camera3D.new(); eye.near = 0.03; world.add_child(eye); eye.current = true; await process_frame; var glass := MillEye.new(); root.add_child(glass); glass.setup(env)
	for line: String in FileAccess.get_file_as_string(OS.get_environment("LIST")).split("\n", false):
		var s := AS_IT_IS.duplicate(); var words := line.strip_edges().split(" ", false); if words.is_empty(): continue
		for w: String in words.slice(1): s[w.get_slice("=", 0)] = w.get_slice("=", 1)
		root.size = Vector2i(int(s.w), int(s.h)); glass.tune(float(s.glass), 1); root.mesh_lod_threshold = float(s.lod); eye.fov = float(s.fov); eye.look_at_from_position(_three(s.eye), _three(s.at)); e.ambient_light_energy = {"day": 0.75, "lamp": 0.10, "droid": 0.05}[s.light]; var here := Node3D.new(); world.add_child(here)
		if s.light == "day": var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-48, 38, 0); sun.light_energy = 1.6; sun.shadow_enabled = s.shade == "1"; here.add_child(sun)
		elif s.light == "lamp": var o := OmniLight3D.new(); o.position = _three(s.lamp); o.light_color = Color(1.0, 0.72, 0.44); o.light_energy = 2.4; o.omni_range = 17.0; o.shadow_enabled = true; o.light_size = 0.12; o.light_specular = 0.3; here.add_child(o)
		else: var d := SpotLight3D.new(); here.add_child(d); d.look_at_from_position(eye.position + Vector3(0.12, -0.10, 0), _three(s.at)); d.light_energy = 9.0; d.spot_range = 20.0; d.spot_angle = 34.0; d.spot_angle_attenuation = 1.6; d.shadow_enabled = s.shade == "1"; d.shadow_normal_bias = float(s.bias) * 50.0; d.light_color = Color(1.0, 0.95, 0.86)
		var who := (s.who as String).split(","); var does := (s.do as String).split(","); var faces := (s.face as String).split_floats(",")
		for i in who.size():
			var a := does[i % does.size()].split(":"); var sat := a[0] in ["sit", "rise", "down"]; var x := (i - (who.size() - 1) * 0.5) * float(s.apart); var yaw := deg_to_rad(faces[i % faces.size()]); var p := MillPeople.new(int(who[i])); here.add_child(p); p.is_at(Vector3(x, 0, 0), yaw, sat); p._does = a[0]; p._u = float(a[1]); p._away = Vector2(0.4, 0.9) * float(s.away); p._shown()
			if sat: var q := MeshInstance3D.new(); var c := BoxMesh.new(); c.size = Vector3(0.36, 0.46, 0.36); q.mesh = c; q.material_override = grey; q.position = Vector3(x, 0.23, 0); q.rotation.y = yaw; here.add_child(q)
		for k in 14: await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("SHOTS"), words[0]]); print(words[0]); here.queue_free(); await process_frame
	quit()
