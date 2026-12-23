class_name Commons
extends Hall
## The crew's commons: 28 metres wide, 50 long, 15 high. Modelled by tools/blender/commons.py.

const BAY := 5.0
const BAYS := 10
## The ribs whose lights still work.
const LIT: Array[int] = [1, 4, 5, 8, 9]


func build(with_power := true) -> void:
	powered = with_power; group = "commons"; _load("res://assets/models/commons/commons.glb")
	for k in BAYS + 1: put("Rib", Vector3(0, 0, k * BAY), 0, false, k in LIT)
	for k in BAYS:
		var z := (k + 0.5) * BAY; put("ShellWindow" if k in [2, 3, 4, 5, 6, 7] else "ShellSolid", Vector3(0, 0, z)); put("Floor", Vector3(0, 0, z)); put("Balcony", Vector3(13.4, 5.2, z), 180, false, k % 3 != 1)
		if k > 1: put("Trail%d" % (k % 2), Vector3(13.4, 5.2, z), 180)
		if powered and k % 3 != 1: _small(Vector3(10.8, 4.0, z), Color(1.0, 0.80, 0.58), 1.5, 6.0)
		for s: float in ([-1.0, 1.0] if powered and k in LIT else []): _small(Vector3(s * 10.5, 8.5, k * BAY + 0.6), Color(0.92, 0.96, 1.0), 0.9, 7.0)
	put("EndOpen", Vector3(0, 0, 0.1)); put("End", Vector3(0, 0, BAYS * BAY - 0.1), 180)
	put("Halo", Vector3(0, 10.4, 27)); put("Garden", Vector3(0, 0, 27)); put("Litter", Vector3(0, 0, 27)); put("Creeper", Vector3(0, 0, 27))
	put("PortalFrame", Vector3(0, 0, 0.25)); put("Portal", Vector3(0, 0, BAYS * BAY - 0.25), 180)
	for c: Array in [[Vector3(-8.6, 0, 16), 0], [Vector3(-8.6, 0, 34), 4], [Vector3(6.6, 0, 18), 172], [Vector3(6.4, 0, 36), 200], [Vector3(-5.0, 0, 17.2), 176]]: put("Couch", c[0], c[1])
	for c: Array in [[Vector3(-6.8, 0, 16.4), 20], [Vector3(-6.9, 0, 34.2), 90], [Vector3(4.9, 0, 17.4), 0]]: put("Table", c[0], c[1])
	put("FallenPanel", Vector3(3.6, 0, 11.4), 30); put("Hanging", Vector3(3.2, 14.1, 11.6), 20)
	if powered:
		for k in 6: var a := k * TAU / 6; _small(Vector3(cos(a) * 4.2, 9.6, 27 + sin(a) * 4.2), Color(0.96, 0.98, 1.0), 0.8, 9.0)
		var l := SpotLight3D.new(); l.position = Vector3(0, 13.6, 27); l.rotation_degrees.x = -90; l.spot_angle = 50; l.spot_range = 18; l.light_color = Color(0.97, 0.98, 1.0); l.light_energy = 7.0; l.shadow_enabled = true; l.light_size = 0.6; hang(l)
	var w := SpotLight3D.new(); w.position = Vector3(3.2, 13.0, 11.6); w.rotation_degrees.x = -90; w.spot_angle = 24; w.spot_range = 16; w.light_color = Color(1.0, 0.6, 0.3); w.light_energy = 4.0 if powered else 0.0; hang(w); group = ""


func probes() -> void:
	for k in 2:
		var p := ReflectionProbe.new(); p.position = Vector3(0, 6, 13 + k * 25); p.size = Vector3(30, 18, 28); p.box_projection = true; p.interior = true; p.max_distance = 60; p.enable_shadows = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; add_child(p)
