extends "res://dev/mill_stills.gd"
## The ward's furniture and the Sitter where they belong, aboard the ship at the Bright, in the light the game has there. What stood there in plain
## boxes is put out of sight first. ROUND: where the sun's shaft lies, in radians; FOIL=1: a sheet held up in the aisle that sends it to the Sitter;
## DARK=1: one's own lamp.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [DARK=1] [ROUND=0.0] [FOIL=1] [EYE=0] godot -s dev/ward_aboard.gd
const AT := MillParasol.AT
const VIEWS := {
	"w-door": [39.7, 11.0, 41.7, 0.9, -19.3], "w-half": [39.9, -4.0, 41.7, 0.85, -19.3], "w-near": [39.8, -14.6, 41.6, 0.75, -19.0], "w-row": [39.2, -2.0, 42.4, 0.4, -6.0], "w-last": [40.6, -16.9, 41.8, 0.7, -18.9],
}


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.dread.wait = 9999.0; g.hud.title = ""; g.hud.quiet = true; g.hud.visible = false; g.lamp.visible = OS.get_environment("DARK") != ""
	if OS.get_environment("EYE") == "0": g.eye.tune(0.0, 0)
	var p := g.sim.parasol; p.door = 1.0; p.glare.turn = fposmod(OS.get_environment("ROUND").to_float(), TAU); p.glare.rate = 0.0; p.glare.brake = 1.0; p.held = true
	g.body.position = AT + Vector3(39.7, 0.05, 8.0); g._was_at = g.body.position; await wait(90)
	_clear(); var ward := Node3D.new(); g.parasol.add_child(ward); WardSet.new().fill(ward)
	if OS.get_environment("FOIL") != "":
		var from := AT + Vector3(39.7, 1.2, -16.0); var chest := AT + MillParasol.SITS + MillParasol.PARTS_AT[0]; var faces := MillGlare.aimed(chest - from); var side := MillGlare.across(faces); var n := g.sim.add(MillParasol.FOIL, from); g.sim.items[n].fuel = 0.0; g._embody(n); g.things[n].stand(Transform3D(Basis(side, faces.cross(side), faces), from))
	await wait(30)
	for n: String in VIEWS: var v: Array = VIEWS[n]; await shot(n, AT + Vector3(v[0], 0.05, v[1]), AT + Vector3(v[2], v[3], v[4]))
	quit()


## The plain boxes that stood for beds, stools and the Sitter.
func _clear() -> void:
	for m: Node in g.parasol.get_children():
		if m is MeshInstance3D and (m as MeshInstance3D).mesh is BoxMesh and AABB(Vector3(36.3, 0.01, -20.0), Vector3(7.0, 1.6, 32.5)).has_point((m as MeshInstance3D).position): (m as MeshInstance3D).visible = false
