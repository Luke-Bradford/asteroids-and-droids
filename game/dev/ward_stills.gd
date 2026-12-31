extends SceneTree
## Pictures of the ward's furniture and the Sitter, in a plain grey room as big as the ward, from the same spots every time. Its one light is the long
## slot in its roof: a hard blade of sun out of it, or with DARK=1 nothing but the droid's own lamp where one stands.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [DARK=1] [EYE=0] [STOOD=1] [SPOTS="x,y,z,x,y,z[,fov];.."] godot -s dev/ward_stills.gd
const ROOM := AABB(Vector3(36.0, 0.0, -20.2), Vector3(7.4, 3.1, 32.8))
const SLOT := AABB(Vector3(39.2, 3.1, -17.2), Vector3(1.0, 0.3, 28.2))
const EYE := MillGame.EYE
## Where the eye is, and what it looks at.
const VIEWS := {
	"a-door": [Vector3(39.7, EYE, 11.9), Vector3(40.4, 0.85, -14.0)], "b-aisle": [Vector3(39.3, EYE, -13.4), Vector3(41.6, 0.70, -19.0)], "c-sitter": [Vector3(40.55, 1.05, -17.0), Vector3(41.65, 0.72, -19.1)],
	"d-hand": [Vector3(41.35, 0.98, -17.75), Vector3(41.95, 0.62, -18.62)], "e-rail": [Vector3(40.35, 1.16, -7.4), Vector3(41.3, 0.70, -8.3)], "f-stool": [Vector3(40.7, 1.00, -10.2), Vector3(41.95, 0.42, -11.7)],
	"g-last": [Vector3(42.3, 1.08, -17.95), Vector3(42.74, 0.62, -18.2)], "h-foot": [Vector3(39.6, 0.52, -4.2), Vector3(41.4, 0.42, -5.6)], "i-back": [Vector3(41.6, EYE, -10.2), Vector3(37.0, 0.55, -13.6)], "j-boat": [Vector3(42.2, 0.98, -5.2), Vector3(42.85, 0.66, -5.62)],
}


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	root.size = Vector2i(1600, 900); root.positional_shadow_atlas_size = 8192; root.use_taa = true; root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X
	var world := Node3D.new(); root.add_child(world); var dark := OS.get_environment("DARK") != ""; _room(world)
	RenderingServer.directional_shadow_atlas_set_size(8192, false)
	for k in 4: var p := ReflectionProbe.new(); p.size = Vector3(ROOM.size.x, ROOM.size.y, ROOM.size.z / 4); p.position = Vector3(ROOM.get_center().x, ROOM.get_center().y, ROOM.position.z + p.size.z * (k + 0.5)); p.origin_offset = Vector3(-0.4, 0.5, 0); p.box_projection = true; p.interior = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.update_mode = ReflectionProbe.UPDATE_ALWAYS if dark else ReflectionProbe.UPDATE_ONCE; world.add_child(p)
	var set_ := WardSet.new(); set_.fill(world)
	# On its feet in the aisle, in each of the poses it has for that: STOOD=1, and SPOTS to look from.
	if OS.get_environment("STOOD") != "":
		for k in 3: var up := SitterModel.new(["stand_wrapped", "holds", "palm"][k], false); up.cape.visible = true; up.position = Vector3(38.7 + k * 1.05, 0, -5.0); up.rotation.y = PI; world.add_child(up)
	var env := WorldEnvironment.new(); var e := Hall.environment(not dark); env.environment = e; e.volumetric_fog_density = 0.0042; e.ambient_light_energy = 0.13 if dark else 0.14; e.tonemap_exposure = 1.52 if dark else 1.1; world.add_child(env)
	var eye := Camera3D.new(); eye.near = 0.03; world.add_child(eye); eye.current = true
	var glass := MillEye.new(); root.add_child(glass); glass.setup(env); glass.tune(0.0 if OS.get_environment("EYE") == "0" else 1.0, 1)
	var echo := OmniLight3D.new(); echo.omni_range = MillGame.ECHO_REACH; echo.omni_attenuation = 0.7; echo.light_specular = 0.0; echo.light_color = Color(0.92, 0.96, 1.0); echo.top_level = true
	var lamp := _lamp()
	if dark: eye.add_child(lamp); world.add_child(echo)
	else: _sun(world)
	var views := {}
	for k in OS.get_environment("SPOTS").split(";", false).size():
		var v := Array(OS.get_environment("SPOTS").split(";", false)[k].split(",")).map(func(s: String) -> float: return s.to_float()); views["z%d" % k] = [Vector3(v[0], v[1], v[2]), Vector3(v[3], v[4], v[5]), v[6] if v.size() > 6 else 72.0]
	if views.is_empty(): views = VIEWS
	var only := OS.get_environment("ONLY").split(",", false); RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	for n: String in views:
		if not only.is_empty() and not Array(only).any(func(o: String) -> bool: return n.contains(o)): continue
		var v: Array = views[n]; eye.fov = v[2] if v.size() > 2 else 72.0; eye.position = v[0]; eye.look_at(v[1])
		# The lamp turns itself down close to, as it does in the game.
		var far := (v[0] as Vector3).distance_to(v[1]); lamp.light_energy = MillGame.LAMP * MillGame.eased([far, far * 1.1, far * 1.2, far * 1.2, far * 0.9] as Array[float]); echo.position = (v[0] as Vector3).lerp(v[1], 0.5); echo.light_energy = MillGame.LAMP * MillGame.ECHO
		for k in 90: glass.show_as("walker", 1.0 / 60.0); await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/ward-%s.png" % [OS.get_environment("SHOTS"), n + ("-dark" if dark else "")]); print(n, " gpu ms ", snappedf(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()), 0.1))
	quit()


## Grey, and nothing on it: what stands there is what is to be judged.
func _room(world: Node3D) -> void:
	var grey := StandardMaterial3D.new(); grey.albedo_color = Color(0.36, 0.37, 0.36); grey.roughness = 0.8
	var a := ROOM.position; var b := ROOM.end; var t := 0.3
	for s: Array in [[Vector3(a.x - t, -t, a.z - t), Vector3(b.x + t, 0, b.z + t)], [Vector3(a.x - t, 0, a.z), Vector3(a.x, b.y, b.z)], [Vector3(b.x, 0, a.z), Vector3(b.x + t, b.y, b.z)], [Vector3(a.x, 0, a.z - t), Vector3(b.x, b.y, a.z)], [Vector3(a.x, 0, b.z), Vector3(b.x, b.y, b.z + t)],
		[Vector3(a.x - t, b.y, a.z - t), Vector3(SLOT.position.x, b.y + t, b.z + t)], [Vector3(SLOT.end.x, b.y, a.z - t), Vector3(b.x + t, b.y + t, b.z + t)], [Vector3(SLOT.position.x, b.y, a.z - t), Vector3(SLOT.end.x, b.y + t, SLOT.position.z)], [Vector3(SLOT.position.x, b.y, SLOT.end.z), Vector3(SLOT.end.x, b.y + t, b.z + t)]]:
		var m := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = s[1] - s[0]; m.mesh = x; m.position = (s[0] + s[1]) * 0.5; m.material_override = grey; world.add_child(m)


## The sun through the slot, leaning across the ward, and what comes back up off the deck where it lands.
func _sun(world: Node3D) -> void:
	var l := DirectionalLight3D.new(); l.basis = Basis.looking_at(Vector3(0.52, -1.0, -0.38)); l.light_color = Color(1.0, 0.95, 0.88); l.light_energy = 5.0; l.shadow_enabled = true; l.shadow_bias = 0.02; l.shadow_normal_bias = 0.6; l.shadow_blur = 0.6; l.directional_shadow_max_distance = 40.0; l.directional_shadow_split_1 = 0.10; l.directional_shadow_split_2 = 0.25; l.directional_shadow_split_3 = 0.5; world.add_child(l)
	# Off the deck, and again off the roof.
	for k in 10:
		for up: Array in [[0.35, 0.55], [2.6, 0.75]]:
			var o := OmniLight3D.new(); o.position = Vector3(40.6 if up[0] < 1.0 else 39.7, up[0], -16.4 + k * 3.0); o.light_color = Color(1.0, 0.93, 0.84); o.light_energy = up[1]; o.omni_range = 9.0; o.omni_attenuation = 0.8; o.light_specular = 0.0; o.shadow_enabled = up[0] > 1.0 and k % 2 == 0; world.add_child(o)


func _lamp() -> SpotLight3D:
	var l := SpotLight3D.new(); l.spot_angle = MillGame.LAMP_WIDE; l.spot_angle_attenuation = MillGame.LAMP_EDGE; l.spot_range = 24; l.spot_attenuation = MillGame.LAMP_FALLS; l.light_color = Color(0.92, 0.96, 1.0); l.shadow_enabled = true; l.position = Vector3(0.12, 0.10, 0.0); l.light_volumetric_fog_energy = 0.6; l.light_specular = 0.25
	var s := SpotLight3D.new(); s.spot_angle = 80; s.spot_angle_attenuation = 0.3; s.spot_range = 11; s.light_color = l.light_color; s.light_energy = 0.16; s.light_specular = 0.0; l.add_child(s); return l
