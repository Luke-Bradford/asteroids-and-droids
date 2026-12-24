extends SceneTree
## Plays the Works through real key presses and clicks, walking every body through the real
## walls and doors. Materials are given at the start; the rule tests gather them for real.
## Run: AAD_SANDBOX=1 PART=n godot --path game -s tests/works_play.gd   for n = 1 to 5, side
## by side if wanted: each starts from the state the one before ends in. Without PART all are played.

class ErrorCounter extends Logger:
	var count := 0
	func _log_error(_f: String, _file: String, _line: int, code: String, why: String, _n: bool, type: int, trace: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT or type == ERROR_TYPE_SHADER: count += 1; print("  error: ", code, " ", why, " ", trace[0].format() if trace.size() else "")

var g: WorksGame
var _errors := ErrorCounter.new()
var _failed := 0

func check(ok: bool, what: String) -> bool:
	print("%s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		_failed += 1
		if _failed >= 3 and not OS.has_environment("ALL"): print("WORKS PLAYED stopped after 3 failures"); quit(1)
	return ok

func key(code: Key, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = code; e.keycode = code; e.pressed = down; Input.parse_input_event(e)
func frames(n: int) -> void: for k in n: await process_frame
func tap(code: Key) -> void: key(code, true); await frames(2); key(code, false); await frames(2)
func click(at: Vector2) -> void:
	var m := InputEventMouseMotion.new(); m.position = at; m.global_position = at; Input.parse_input_event(m); await frames(2)
	for down: bool in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at; Input.parse_input_event(e); await frames(2)

func press(label: String, nth := 0) -> bool:
	await frames(3); var hits := g.panel._hot.filter(func(h: Dictionary) -> bool: return h.label == label)
	if hits.size() <= nth: return check(false, "found no working button %s" % label)
	var r := g.hud.panel(); await click(r.position + (hits[nth].rect as Rect2).get_center() / Vector2(1008, 656) * r.size); return true

func until(what: Callable, seconds: float) -> bool:
	var t := g.sim.time
	while g.sim.time - t < seconds:
		if what.call(): return true
		await process_frame
	return what.call()

## Walk toward a place. Held up by something, step to one side and then the other, as a person would.
func steer(p: Vector3, close: float, seconds := 16.0) -> bool:
	var t := g.sim.time; var best := INF; var since := t; var side := KEY_A; key(KEY_W, true)
	while Vector2(g.body.position.x - p.x, g.body.position.z - p.z).length() > close:
		g.yaw = atan2(-(p.x - g.body.position.x), -(p.z - g.body.position.z)); await process_frame
		var left := Vector2(g.body.position.x - p.x, g.body.position.z - p.z).length()
		if left < best - 0.05: best = left; since = g.sim.time
		elif g.sim.time - since > 0.6 and close < 6.0:
			key(side, true); await until(func() -> bool: return false, 0.7); key(side, false); side = KEY_D if side == KEY_A else KEY_A; since = g.sim.time; best = INF
		if g.sim.time - t > seconds: key(KEY_W, false); print("  stuck at ", g.body.position.snappedf(0.1), " heading for ", p, " against ", range(g.body.get_slide_collision_count()).map(func(i: int) -> String: var c := g.body.get_slide_collision(i); return "%s of %s at %s" % [c.get_collider().get_class(), (c.get_collider() as Node).get_parent().name, c.get_position().snappedf(0.1)])); return false
	key(KEY_W, false); return true

func go(node: String) -> bool:
	for n in WorksMap.route(WorksMap.nearest(g.me().at), node, g.sim.kind_of(g.sim.player).ways, g.sim.open_doors()):
		if not await steer(WorksMap.NODES[n], 0.5): return false
	return true

## Walk up to a machine until the game says it is in reach and in view.
func up_to(id: String) -> bool:
	if not await go(g.sim.spec(id).node): return false
	var at: Vector3 = g.sim.spec(id).at; key(KEY_W, true); var t := g.sim.time
	while g._look.get("thing", "") != id and g.sim.time - t < 6.0: g.yaw = atan2(-(at.x - g.body.position.x), -(at.z - g.body.position.z)); await process_frame
	key(KEY_W, false); g.yaw = atan2(-(at.x - g.body.position.x), -(at.z - g.body.position.z)); await frames(4)
	if g._look.get("thing", "") != id: print("  cannot reach ", id, " from ", g.body.position.snappedf(0.1), " sees ", g._look); return false
	return true

func fit(id: String) -> bool:
	g.sim.parts.merge(g.sim.spec(id).get("parts", {}), true)
	if not await up_to(id): return false
	# Seating a part is handwork and takes about a second.
	for n in 6:
		await tap(KEY_E); await until(func() -> bool: return g._fitting == "", 3)
		if g.sim.things[id].fitted: return true
	return false

func line(a: String, b: String) -> bool:
	g.sim.cable = maxf(g.sim.cable, 90.0)
	if not await up_to(a): return false
	await tap(KEY_R)
	if not await up_to(b): return false
	await tap(KEY_R); return g.sim.cables.any(func(c: Dictionary) -> bool: return c.a == a and c.b == b)

## Turn to look straight at a point.
func look(at: Vector3) -> void: var to := at - g.camera.position; g.yaw = atan2(-to.x, -to.z); g.pitch = atan2(to.y, Vector2(to.x, to.z).length()); await frames(3)

## Take something apart by hand, piece by piece: every bolt, weld, clip and crack of it.
func strip(k: int) -> bool:
	var s := g.sim
	for n in 40:
		var p := s.next_piece(s.player, k)
		if p < 0: g.pitch = 0.0; return not s.scrap[k].left
		for turn in 40:
			if s.holding(k, p) == 0: break
			var h: int = (s.scrap[k].holds[p] as Array).find_custom(func(v: float) -> bool: return v < 1.0); await look(g.view.wrecks[k].where(p, h))
			if g._look.get("scrap", -1) != k: await steer(g.view.wrecks[k].where(p, h), 1.3, 3.0); await look(g.view.wrecks[k].where(p, h))
			if g._look.get("scrap", -1) != k: print("  cannot see fixing %d of piece %d of %s from %s" % [h, p, s.scrap[k].model, g.body.position.snappedf(0.1)]); g.pitch = 0.0; return false
			var on: Dictionary = g._look; var kind: String = WorksPieces.of(s.scrap[k].model)[on.piece].holds[on.hold].kind if on.hold >= 0 else ""; await look(on.where); key(KEY_E, true)
			if kind == "clip": key(KEY_S, true)
			await until(func() -> bool: return on.hold < 0 or s.scrap[k].holds[on.piece][on.hold] >= 1.0, 6); key(KEY_E, false); key(KEY_S, false); await frames(2)
			if kind == "clip": await steer(s.scrap[k].at, 1.45, 2.0)
		await look(g.view.wrecks[k].where(p, -1))
		if g._look.is_empty(): await steer(g.view.wrecks[k].where(p, -1), 1.3, 3.0); await look(g.view.wrecks[k].where(p, -1))
		if g._look.get("piece", -1) == p: await tap(KEY_E)
		elif g._look.has("scrap"): p = g._look.piece; await tap(KEY_E)
	return false

func hold(id: String, done: Callable, seconds := 14.0) -> bool:
	if not await up_to(id): return false
	key(KEY_E, true); var ok := await until(done, seconds); key(KEY_E, false); return ok


func _initialize() -> void:
	OS.add_logger(_errors); root.title = "OLD DEMO (the Works), being tested"; await process_frame; g = (load("res://works/works.tscn") as PackedScene).instantiate() as WorksGame; root.add_child(g); await frames(8); var s := g.sim
	await click((g.menu.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.text == "Wake up")[0] as Button).get_global_rect().get_center()); check(g.playing, "the menu starts the game")
	Engine.time_scale = 3.0; var part := OS.get_environment("PART")
	if part in ["", "1"]: await to_the_annex(s)
	else: mended(s, int(part))
	if part in ["", "2"]: await through_the_annex(s)
	if part in ["", "3"]: await to_the_hall(s)
	if part in ["", "4"]: await to_the_jaws(s)
	if part in ["", "5"]: await to_the_crusher(s)
	# A node left out of the tree is only a leak here, but corrupts memory as the released build closes.
	var stray := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT); check(stray == 0.0, "no node is left out of the tree"); if stray > 0.0: Node.print_orphan_nodes()
	check(_errors.count == 0, "no script or shader errors"); print("WORKS PLAYED %s %d failed" % [part, _failed]); quit(1 if _failed else 0)


## The Works as the first part leaves it.
func mended(s: WorksSim, stage: int) -> void:
	var hall := stage >= 4
	for id: String in ["street_box", "annex_door"] + (["annex_box", "relay", "hauler_dock", "plant", "welder_dock"] if stage > 2 else []): s.things[id].fitted = true
	for id: String in ["hatch", "annex_door"]: s.things[id].open = true
	for id: String in ["grille", "debris"] if stage > 2 else ["grille"]: s.things[id].done = true; var w := s.scrap[s.block(id)]; w.left = false; (w.pieces as Array).fill(false)
	for id: String in ["cart", "plant"] if stage > 2 else ["cart"]: s.things[id].fuel = 55.0; s.things[id].on = true
	for c: Array in [["rtg", "hatch"], ["cart", "street_box"], ["annex_door", "annex_box"]].slice(0, 3 if stage > 2 else 2): s.cables.append({"a": c[0], "b": c[1], "long": 1.0, "path": WorksMap.route(s.spec(c[0]).node, s.spec(c[1]).node, ["", "lane"], s.open_doors())})
	for k in 3 if stage > 2 else 1: s.droids[k].awake = true
	if hall:
		for id: String in ["pump", "hall_door", "hall_box", "hall_relay"]: s.things[id].fitted = true
		s.things.leak.done = true; s.things.leak.fitted = true; s.things.pump.on = true; s.things.hall_door.open = true; s.cables.append({"a": "hall_door", "b": "hall_box", "long": 1.0, "path": WorksMap.route("hall_door", "gal", [""], s.open_doors())})
	if stage == 5:
		s.things.canary_dock.fitted = true; s.droids[3].awake = true; s.things.jam.done = true; var slab := s.scrap[s.block("jam")]; slab.left = false; (slab.pieces as Array).fill(false)
		s.cables.append({"a": "hall_box", "b": "jaw_box", "long": 1.0, "path": [] as Array[String]})
	s.droids[0].at = WorksMap.NODES["gal" if hall else ("sp_d" if stage == 3 else "st_80")]; s.droids[1].at = WorksMap.NODES["sp_b" if stage > 2 else "shop_c"]; s.droids[2].at = WorksMap.NODES["nest"]; s.parts.plate = 2; s._dirty = true; g._place()


func to_the_annex(s: WorksSim) -> void:
	check(await line("rtg", "hatch") and await until(func() -> bool: return s.live("hatch"), 2), "a cable from the isotope cell powers the hatch"); await tap(KEY_E); check(await until(func() -> bool: return s.things.hatch.open, 8), "and it opens")
	var before := s.carried(); await go("dock"); await steer(s.scrap[3].at, 1.2); check(await strip(3) and s.carried() > before, "a stack of plate comes apart by hand"); await go("dock"); await steer(s.scrap[0].at, 1.3); check(await strip(0), "and so does a dead motor: %s" % str(s.items))
	await up_to("bench"); await tap(KEY_E); check(g.linked and g.panel.page == WorksPanel.MAKE, "E at the bench opens it"); var had: int = s.parts.fuse; await press("MAKE", 1); check(s.parts.fuse == had + 1, "MAKE makes a fuse"); await tap(KEY_ESCAPE)
	check(await go("lane_d"), "crawls the length of the lane"); check(await go("lane_d") and await steer(Vector3(-5.9, 0, 56), 0.3) and await strip(s.block("grille")), "undoes the grille"); check(await go("st_60"), "and steps into Main Street")
	check(await fit("street_box"), "fits the street's fuse"); check(await hold("tram_tank", func() -> bool: return s.can > 55.0), "drains the tram"); check(await hold("cart", func() -> bool: return s.things.cart.fuel > 50.0), "fuels the cart"); await tap(KEY_F); check(s.output("cart") > 0.0, "F starts it")
	check(await line("cart", "street_box") and await until(func() -> bool: return s.lit("street"), 3), "Main Street lights up"); await frames(20)
	check(await go("st_5"), "can walk to the sealed end"); check(await fit("annex_door"), "mends the annex door"); await tap(KEY_E); check(await until(func() -> bool: return s.things.annex_door.open, 8), "which opens")


func through_the_annex(s: WorksSim) -> void:
	check(await fit("annex_box") and await line("annex_door", "annex_box") and await until(func() -> bool: return s.lit("annex"), 3), "the annex lights up"); check(await fit("relay") and await until(func() -> bool: return s.joined().has("annex"), 4), "its relay joins the link")
	check(await fit("hauler_dock") and await until(func() -> bool: return s.droids[1].awake, 8), "the hauler wakes"); check(await go("mess_b"), "the mess can be walked round")
	check(await fit("plant") and await hold("main_tank", func() -> bool: return s.can > 55.0) and await hold("plant", func() -> bool: return s.things.plant.fuel > 50.0), "the plant is mended and fuelled"); await tap(KEY_F); check(s.output("plant") > 0.0, "and runs")
	await tap(KEY_2); check(s.player == 1, "2 becomes the hauler"); check(await go("sp_d") and await strip(s.block("debris")), "which drives round and takes down the fallen ceiling")
	await tap(KEY_1); check(await fit("welder_dock") and await until(func() -> bool: return s.droids[2].awake, 8), "the welder wakes");


func to_the_hall(s: WorksSim) -> void:
	# Other droids are solid, but can never pen the player in.
	var home: Vector3 = s.droids[1].at; var from: Vector3 = s.droids[0].at; s.droids[1].order = "stay"
	s.droids[0].at = Vector3(-1.5, 0, 90); g._place(); s.droids[1].at = Vector3(-1.5, 0, 93.5); await frames(4)
	key(KEY_W, true); await until(func() -> bool: g.yaw = PI; return g._shoved > 0.05, 4); check(g._shoved > 0.0 and g.body.position.z < 93.0, "another droid is solid"); key(KEY_W, false); check(await steer(Vector3(-1.5, 0, 97), 0.5, 8.0), "leaned on, it lets you by")
	s.droids[1].at = g.body.position + Vector3(0.1, 0, 0.1); await frames(4); check(await steer(Vector3(-1.5, 0, 101), 0.5, 5.0), "one that drives into you does not hold you")
	s.droids[1].at = home; s.droids[1].order = "auto"; s.droids[0].at = from; g._place(); await frames(4)
	s.parts.plate = 2; s.parts.pipe = 2; await tap(KEY_3); check(await go("pumps_b"), "it walks to the pump room"); await tap(KEY_E); await frames(4); check(s.droids[2].at.y > 4.0, "climbs"); for n in 2: await tap(KEY_E); await until(func() -> bool: return g._fitting == "", 3)
	check(s.things.leak.done, "and seals the main"); await tap(KEY_F)
	await tap(KEY_1); check(await fit("pump"), "the pump is mended"); await tap(KEY_F); check(s.working("pump"), "and runs")
	check(await fit("hall_door"), "the hall door is mended"); await tap(KEY_E); check(await until(func() -> bool: return s.things.hall_door.open, 8), "and opens"); check(await fit("hall_box") and await line("hall_door", "hall_box") and s.live("hall_box"), "the hall has power"); check(await fit("hall_relay"), "and a relay")


func to_the_jaws(s: WorksSim) -> void:
	check(await fit("canary_dock") and await until(func() -> bool: return s.droids[3].awake, 8), "the probe wakes"); check(await go("cat_c") and await strip(s.block("jam")), "the slab is worked loose, lump by lump")
	s.cable = 200.0; await go("gal"); await up_to("hall_box"); await tap(KEY_R); await tap(KEY_4); check(s.player == 3, "4 becomes the probe")
	key(KEY_SPACE, true); await until(func() -> bool: return g.body.position.y > 3.0, 6); key(KEY_SPACE, false); check(await steer(WorksMap.NODES.deck, 1.6, 40.0), "which flies the gap"); key(KEY_CTRL, true); await until(func() -> bool: return g.body.position.y < 1.6, 8); key(KEY_CTRL, false); check(await up_to("jaw_box"), "finds the jaw drive"); await tap(KEY_R); check(s.working_crusher(), "and brings it the line: %s" % str(s.crusher_faults()))


func to_the_crusher(s: WorksSim) -> void:
	await tap(KEY_1); check(await fit("tram_pack") and await line("tram_pack", "street_box"), "the tram's pack is wired in"); check(await up_to("crusher"), "reaches the crusher's controls"); await tap(KEY_E); check(g.linked and g.panel.page == WorksPanel.CRUSHER, "and takes them")
	s.things.cart.fuel = 100.0; s.things.plant.fuel = 100.0
	for label: String in ["Street lights 4", "Annex lights 2", "Fabricator 3"]: await press(label)
	for k in 5: await press("UP")
	Engine.time_scale = 5.0; check(await until(func() -> bool: return s.flags.has("crushing"), 60), "with load shed, the crusher comes to speed"); Engine.time_scale = 2.0; await tap(KEY_ESCAPE)
	await go("gal"); await steer(Vector3(-8, 0, 156.6), 0.6); g.yaw = PI; await frames(6); await tap(KEY_E); check(g.hud.speech == WorksNotes.JAWS, "looking into the jaws shows what is there"); await tap(KEY_E); await tap(KEY_E); check(s.flags.has("ending"), "and that is the end of the build")
	await tap(KEY_TAB); check(g.linked and g.panel.page == WorksPanel.POWER, "Tab opens the link"); await click(g.hud.tab_rect(1).get_center()); check(g.panel.page == WorksPanel.DROIDS, "its tabs work"); await press("BECOME"); check(s.player == 1 and not g.linked, "BECOME moves the player")
	var back := WorksSim.from_save(s.to_save()); check(back != null and back.flags.has("ending"), "the finished game saves and loads");
