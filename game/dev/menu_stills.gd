extends "res://tests/deep_play.gd"
## Pictures of the menu: each page, and the page for two droids in every state it has. No real router is asked for anything.
## AAD_SANDBOX=1 SHOTS=<folder> godot -s dev/menu_stills.gd

class Router:
	var at := "81.2.69.142"
	func get_device_count() -> int: return 1
	func get_gateway() -> Variant: return self if at != "" else null
	func discover(_wait: int, _far: int, _what: String) -> int: return 0 if at != "" else 1
	func add_port_mapping(_port: int, _inside: int, _name: String, _kind: String, _long: int) -> int: return 0
	func query_external_address() -> String: OS.delay_msec(600); return at
	func delete_port_mapping(_port: int, _kind: String) -> int: return 0


func _initialize() -> void:
	MillLink.answers_on = "127.0.0.1"; MillLink.answers_at = 24990
	root.size = Vector2i(1600, 900); root.title = "CURRENT GAME, menu pictures"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); g.open_menu(); await frames(4); _still("menu"); g.menu._keys = true; g.menu._fill(); await frames(4); _still("menu-keys"); g.menu._keys = false; g.menu._company = true; g.menu._fill(); await frames(4); _still("menu-two")
	print("open: '", g.open_ship(), "'"); g.menu._fill(); await frames(4); _still("menu-open"); var w := g.net.link.widely(); var r := Router.new(); w.asks = r; g.open_widely(); await frames(4); _still("menu-asks")
	while w.state == MillWay.ASKS: await process_frame
	await frames(4); _still("menu-way"); w.free(); g.net.link.way = null; w = g.net.link.widely(); r.at = ""; w.asks = r; g.open_widely()
	while w.state == MillWay.ASKS: await process_frame
	await frames(4); _still("menu-no"); g.close_ship(); g.menu.boarded.emit("", "abc"); await frames(4); _still("menu-wrong"); MillLink.shut(); quit()
