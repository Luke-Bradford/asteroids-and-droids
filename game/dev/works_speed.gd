extends SceneTree
## Frames a second in the Works' heaviest views, fully lit, at the quality in AAD_QUALITY.
func _initialize() -> void:
	root.size = Vector2i(1920, 1080); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await process_frame
	var g := (load("res://works/works.tscn") as PackedScene).instantiate() as WorksGame; root.add_child(g); g._resume(); var s := g.sim
	for id: String in s.things: s.things[id].merge({"fitted": true, "open": true, "done": true}, true)
	for id: String in ["cart", "plant"]: s.things[id].fuel = 119.0; s.things[id].on = true
	for c: Array in [["cart", "street_box"], ["annex_door", "annex_box"], ["hall_door", "hall_box"], ["rtg", "hatch"]]: s.cables.append({"a": c[0], "b": c[1], "long": 1.0, "path": [] as Array[String]})
	for d in s.droids: d.awake = true
	s._dirty = true; var out: Array[String] = []
	for v: Array in [["lane", Vector3(-6.2, 0, 14), PI], ["street", Vector3(-2, 0, 4), PI], ["workshop", Vector3(13, 0, 83), PI], ["hall", Vector3(3, 0, 155), PI]]:
		s.droids[0].at = v[1]; s.droids[0].yaw = v[2]; g._place()
		for k in 90: g.view.follow(s, 0.1)
		for k in 40: await process_frame
		var t := Time.get_ticks_usec(); var n := 0
		while Time.get_ticks_usec() - t < 2000000: await process_frame; n += 1
		out.append("%s %d (%.1fM)" % [v[0], n * 1000000 / (Time.get_ticks_usec() - t), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
	print("WORKS QUALITY ", OS.get_environment("AAD_QUALITY"), " fps: ", ", ".join(out)); quit()
