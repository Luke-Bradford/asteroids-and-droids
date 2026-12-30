extends SceneTree
## How much of the graphics card's memory the game takes once it is built, and how long that took.
## AAD_SANDBOX=1 AAD_QUALITY=0 godot --path game -s dev/memory.gd
const MB := 1048576.0

func _initialize() -> void:
	root.size = Vector2i(1600, 900); await process_frame; var began := Time.get_ticks_msec(); var g: MillGame = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	var took := Time.get_ticks_msec() - began; for k in 90: await process_frame
	var so := func(what: RenderingServer.RenderingInfo) -> float: return RenderingServer.get_rendering_info(what) / MB
	print("MEMORY quality %d: %.0f MB in all, %.0f of it pictures, %.0f shapes and lists; built in %.1f s" % [g.settings.quality, so.call(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED), so.call(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), so.call(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED), took / 1000.0])
	g.queue_free(); await process_frame; quit()
