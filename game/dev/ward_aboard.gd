extends "res://dev/mill_stills.gd"
## The ward as it is aboard the ship at the Bright, in the light the game has there, lined by WardShell. What stands there in plain boxes is put out
## of sight first. ROUND: where the sun's shaft lies, in radians; FOIL=1: a sheet held up in the aisle that sends it to the Sitter;
## DARK=1: one's own lamp.
## SHUT=1: with its door closed.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [DARK=1] [ROUND=0.0] [FOIL=1] [EYE=0] godot -s dev/ward_aboard.gd
const AT := MillParasol.AT
const VIEWS := {
	"w-lobby": [38.0, 15.2, 40.0, 1.3, 4.0], "w-in": [39.7, 11.9, 40.0, 1.35, -19.3], "w-coats": [37.2, 14.6, 43.2, 1.2, 15.6], "w-slate": [40.4, 16.6, 38.6, 1.4, 12.8], "w-leaf": [38.6, 13.6, 36.2, 1.3, 14.6],
	"w-outside": [34.2, 14.0, 36.0, 1.25, 14.7], "w-wall": [39.0, 0.4, 36.1, 1.35, -1.0], "w-frame": [38.3, -3.6, 36.3, 1.35, -4.6], "w-roof": [39.9, 2.0, 39.2, 3.0, -4.0], "w-floor": [39.9, -3.6, 37.9, 0.1, -5.9], "w-end": [39.6, -15.2, 39.6, 1.2, -20.2], "w-back": [39.7, -16.0, 39.5, 1.4, 12.6],
	"w-door": [39.7, 11.0, 41.7, 0.9, -19.3], "w-half": [39.9, -4.0, 41.7, 0.85, -19.3], "w-near": [39.8, -14.6, 41.6, 0.75, -19.0], "w-row": [39.2, -2.0, 42.4, 0.4, -6.0], "w-last": [40.6, -16.9, 41.8, 0.7, -18.9],
}


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	g.dread.wait = 9999.0; g.hud.title = ""; g.hud.quiet = true; g.hud.visible = false; g.lamp.visible = OS.get_environment("DARK") != ""
	if OS.get_environment("EYE") == "0": g.eye.tune(0.0, 0)
	var p := g.sim.parasol; p.door = 0.0 if OS.get_environment("SHUT") != "" else 1.0; p.glare.turn = fposmod(OS.get_environment("ROUND").to_float(), TAU); p.glare.rate = 0.0; p.glare.brake = 1.0; p.held = true
	g.body.position = AT + Vector3(39.7, 0.05, 8.0); g._was_at = g.body.position; await wait(90)
	var shell := lined(g.parasol)
	var much := WardShell.on_aisle(p.glare)
	shell.thrown_back(much); print("on the aisle ", snappedf(much, 0.01))
	if OS.get_environment("FOIL") != "":
		var from := AT + Vector3(39.7, 1.2, -16.0); var chest := AT + MillParasol.SITS + MillParasol.PARTS_AT[0]; var faces := MillGlare.aimed(chest - from); var side := MillGlare.across(faces); var n := g.sim.add(MillParasol.FOIL, from); g.sim.items[n].fuel = 0.0; g._embody(n); g.things[n].stand(Transform3D(Basis(side, faces.cross(side), faces), from))
	await wait(30)
	for n: String in VIEWS: var v: Array = VIEWS[n]; await shot(n, AT + Vector3(v[0], 0.05, v[1]), AT + Vector3(v[2], v[3], v[4]))
	quit()


## What stands for walls, roof and floor until the ward has its own, put out of sight, and still in the way of bodies; and its own put in.
static func lined(room: Node3D) -> WardShell:
	for m: Node in room.get_children():
		if m is MeshInstance3D and (m as MeshInstance3D).mesh is BoxMesh and (m as MeshInstance3D).position.x > 35.9: (m as MeshInstance3D).visible = false
	var shell := WardShell.new(); shell.fill(room, room._leaf); return shell
