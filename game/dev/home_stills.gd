extends "res://dev/crew_stills.gd"
## Pictures of the homes at Long Tom alone, from the same spots every time: the five of crew_stills, then along the bunks and close to them,
## the wash bay, the table, the lock. The sun is held where it stands, or no two sets would have it in the same place.
## AAD_SANDBOX=1 SHOTS=<folder> [ONLY=a,b] [SUN=0..1] [DARK=1] [BED=1] [EYE=0] godot -s dev/home_stills.gd
const SUN := 0.08
const VIEWS := {
	"ha-bunks": [-1.6, 0.9, -9.0, -0.6, 1.1], "hb-table": [4.9, 4.2, 9.4, -3.4, 0.6], "hc-stair": [4.4, 0.0, -2.0, 0.0, 2.6], "hd-lock": [13.0, 0.8, 17.2, -1.4, 1.3], "he-far": [-13.8, 0.4, -2.0, 0.0, 1.6],
	"hf-end": [-10.4, 0.6, -15.0, 0.0, 1.2], "hg-aisle": [-4.4, -4.9, -13.0, -5.1, 0.9], "hh-berth": [-7.6, -1.5, -7.0, -3.2, 0.9], "hi-aisle": [-4.4, 4.9, -13.0, 5.2, 0.9], "hj-last": [-5.6, 1.7, -7.3, 3.2, 0.8],
	"hk-wash": [2.2, 1.8, -2.0, -7.4, 1.2], "hl-plant": [1.9, 3.2, -0.6, 7.4, 0.8], "hm-window": [11.2, 1.0, 5.6, -0.4, 0.6], "hn-counter": [6.4, -3.6, 8.6, -7.4, 1.0], "ho-door": [9.4, 1.8, 12.4, 0.2, 1.2], "hp-hooks": [15.0, 0.2, 15.2, 7.4, 1.2], "hq-stall": [-0.6, -1.0, -3.6, 2.0, 1.0],
}


func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var dark := OS.get_environment("DARK") != ""; var s := g.sim; g.dread.wait = 9999.0
	for f: String in ["hall", "commons", "shoot", "row", "door", "under", "gallery", "balcony", "ground", "ended", "lit", "sailed", "board", "cold", "kettle", "rock", "moved", "gap", "crewlock", "home", "homes"]: s.flags[f] = true
	g.lamp.visible = dark; g.hud.title = ""; g.hud.quiet = true; g.hud.visible = false
	if OS.get_environment("EYE") == "0": g.eye.tune(0.0, 0)
	g.body.position = MillHome.at(2.9, -3.6, 0.1); g._was_at = g.body.position; await wait(90); s.on.lamp = not dark
	if OS.get_environment("BED") != "": s.home.bed = 1.0
	s.turn.fast = 0.0; s.turn.angle = TAU * (OS.get_environment("SUN").to_float() if OS.has_environment("SUN") else SUN); await wait(30)
	for n: String in VIEWS: var v: Array = VIEWS[n]; await shot(n, MillHome.at(v[0], v[1]), MillHome.at(v[2], v[3], v[4]))
	quit()
