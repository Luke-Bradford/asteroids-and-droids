extends "res://tests/forty_play.gd"
## Pictures of the Forty where they live, for judging: no words, and no droid's eye over it unless EYE=1. One for each line of a list, so that one turn at
## the graphics card does for all: name, where the feet are, what is looked at, and maybe fov=60 many=8 every=0.25 (one after another) lamp=0 day=1
## AAD_SANDBOX=1 AAD_QUALITY=2 SHOTS=<folder> LIST=<file> [UP=40] [EYE=1] [BALLS=1] [STIRS=1] godot -s dev/folk_rooms.gd

func _place_of(s: String) -> Vector3: var a := s.split_floats(","); return Vector3(a[0], a[1], a[2])


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.dread.wait = 9999.0; await _late(); _plant(); _burning(); _there(); _knocks(); _opened(int(OS.get_environment("UP")) if OS.has_environment("UP") else 40); g.hud.quiet = true; g.hud.visible = false; await idle(1.0)
	if OS.get_environment("EYE") != "1": g.eye.tune(0.0, 0)
	# She who is about to wake, in her bed again.
	if OS.has_environment("STIRS"): var k := MillFortyRoom.SECOND; MillPeople.lies(g.forty._covers[k], true, k, signf(g.forty.bed(k).x), true)
	# Plain balls of a known grey beside them, to tell what is their light from what is their colour.
	if OS.has_environment("BALLS"): for p in g.forty.folk: _ball(p.position + p.global_basis.x * 0.55 + Vector3(0, 1.1, 0))
	for line: String in FileAccess.get_file_as_string(OS.get_environment("LIST")).split("\n", false):
		var w := line.strip_edges().split(" ", false); if w.size() < 3: continue
		var s := {"many": "1", "every": "0.25", "lamp": "1", "day": "0", "fov": "0"}; for q in w.slice(3): s[q.get_slice("=", 0)] = q.get_slice("=", 1)
		g.sim.sleep.days += float(s.day); await put(_place_of(w[1]) + Vector3(0, 0.05, 0)); g.lamp.visible = s.lamp == "1"; await face(_place_of(w[2])); await idle(1.6)
		for k in int(s.many):
			if k > 0: await idle(float(s.every))
			await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s%s.png" % [OS.get_environment("SHOTS"), w[0], "" if s.many == "1" else "-%02d" % k])
		print(w[0])
	quit()


func _ball(at: Vector3) -> void:
	var m := MeshInstance3D.new(); var b := SphereMesh.new(); b.radius = 0.12; b.height = 0.24; m.mesh = b; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; var s := Shader.new(); s.code = "shader_type spatial;\n#include \"res://kit/air.gdshaderinc\"\nvoid fragment() { ALBEDO = vec3(0.25); ROUGHNESS = 0.95; IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz)); }"
	var q := ShaderMaterial.new(); q.shader = s; m.material_override = q; root.add_child(m); m.position = at
