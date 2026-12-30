extends "res://tests/deep_play.gd"
## Light carried by hand, at the Parasol, played for real.
## AAD_SANDBOX=1 PART=look|door|shade|stores|mast|lace|ward|woken|home godot --path game -s tests/parasol_play.gd

const AT := MillParasol.AT


func _initialize() -> void:
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, being tested on low graphics"; await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); await _late(); g.dread.wait = 9999.0
	match part:
		"look": await _look()
		"door": await _door()
		"shade": await _shade()
		"stores": await _stores()
		"mast": await _mast()
		"lace": await _lace()
		"ward": await _ward()
		"woken": await _woken()
		"home": await _home()
	check(_errors.count == 0, "no script or shader errors"); print("PARASOL PLAYED %s, %d failed" % [part, _failed]); g.queue_free(); current_scene = null; await frames(3); check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)


func at(x: float, y: float, z: float) -> Vector3: return AT + Vector3(x, y, z)
func glare() -> MillGlare: return g.sim.parasol.glare
## The shaft lies so far round, and stays there.
func lay(round_: float) -> void: glare().turn = fposmod(round_, TAU); glare().rate = 0.0; glare().brake = 1.0; g.sim.parasol.held = true
func foil(p: Vector3, fuel := 1.0) -> int: var n := g.sim.add(MillParasol.FOIL, p); g.sim.items[n].fuel = fuel; g._embody(n); return n
## A sheet that hangs there and sends the light so.
func hang(p: Vector3, faces: Vector3, fuel := 1.0) -> int: var n := foil(p, fuel); var side := MillGlare.across(faces); g.things[n].stand(Transform3D(Basis(side, faces.cross(side), faces), p)); return n


func _look() -> void:
	lay(0.0); await put(at(6.9, 0.05, -15.5)); await idle(1.5); await face(at(0, 2.0, 0)); await idle(0.6); _still("arrives"); await face(at(22, 1.0, -4)); await idle(0.6); _still("across"); await face(at(24, 60, 0)); await idle(0.6); _still("up")
	await put(at(24, 0.05, -14)); await idle(1.0); await face(at(33, 0.6, 4)); await idle(0.6); _still("shaft"); lay(0.35); await face(at(36, 1.4, 14.6)); await idle(0.6); _still("edge"); lay(PI); await idle(0.6); _still("dark")
	g.sim.parasol.door = 1.0; await put(at(39.7, 0.05, 11.0)); await face(at(41.7, 1.2, -19.3)); await idle(0.8); _still("ward"); lay(0.0); await idle(0.6); _still("ward-lit"); await put(at(39.7, 0.05, -14.5)); lay(atan2(-15.0, 39.7)); await face(at(41.7, 1.2, -19.3)); await idle(0.6); _still("last")


## A door that runs off the sun, under an eave where the sun never is.
func _door() -> void:
	var s := g.sim.parasol; lay(0.55); await put(at(30.0, 0.05, 15.0)); await idle(1.0); var n := foil(at(30.0, 1.2, 13.4)); check(g.floats.footed, "feet hold"); await face(g.things[n].position); await idle(0.3); await click(); await idle(0.3); check(g.carrying == n, "taken up: %s" % [g.look])
	check(await walk([at(29.0, 0, 17.4)]), "into the light: %s" % (g.body.position - AT)); await face(at(35.9, 1.45, 16.8)); await idle(1.0); _still("aim"); print("  plate gets %.0f W, falls %.2f, beams %d" % [s.gets[0], glare().falls((g.things[n] as MillItem).position - AT, glare().sheets[-1]), glare().beams().size()])
	check(await until(func() -> bool: return s.door > 0.3, 8.0), "the door runs while there is light on its plate: %.2f" % s.door); _still("runs"); await face(at(30, 1.4, -4)); await idle(0.5); var was := s.door; await idle(1.0); check(s.door == was, "and stops when there is not: %.2f" % s.door)
	await face(at(35.9, 1.45, 16.8)); await idle(0.6); await click(); await idle(1.5); check(g.carrying < 0 and s.gets[0] > 900.0, "let go of, it stays as it was held, and goes on: %.0f W" % s.gets[0]); _still("left"); check(await until(func() -> bool: return s.door >= 1.0, 12.0), "until the way is open")
	check(await walk([at(31.5, 0, 14.6), at(35.0, 0, 14.6), at(38.6, 0, 14.6)]), "and in: %s" % (g.body.position - AT)); check(await walk([at(39.7, 0, 13.4), at(39.7, 0, 6.0)]), "through the lobby to the ward"); await face(at(41.7, 1.2, -19.3)); await idle(0.5); _still("inside")


func _shade() -> void:
	lay(0.0); var c := g.sim.chill; g.sim.worn.erase(MillMap.COAT); await put(at(31, 0.05, 0)); await idle(6.0); var bare := c.heat(); check(bare > 0.1, "it gets hot in the light: %.2f" % bare); _still("hot")
	var n := foil(at(31, 1.2, -1.2)); await face(g.things[n].position); await idle(0.2); await click(); await idle(0.3); await tap(KEY_E); await idle(1.0); check(g.parasol.shades, "it is held overhead"); _still("overhead"); var was := c.heat(); await idle(4.0); check(c.heat() < was, "and under it one cools: %.2f to %.2f" % [was, c.heat()])
	check(await walk([at(31, 0, 5.0)]), "walking with it"); check(glare().falls(g.body.position - AT + Vector3(0, 1.3, 0)) < 0.05, "still in its shadow"); await tap(KEY_E); await idle(0.5); check(not g.parasol.shades, "and lowered again")
	await click(); await put(at(31, 0.05, 0)); check(await until(func() -> bool: return g.body.position.distance_to(MillParasolRoom.WAKES) < 2.0, 60.0), "stay in it and one is wound back: %.2f" % c.heat())


## From the lock to the racks, with a blade of light through the roof, and out again with a sheet.
func _stores() -> void:
	await put(MillParasolRoom.WAKES); await idle(1.5); var s := g.sim; var foils := s.items.keys().filter(func(n: int) -> bool: return s.items[n].kind == MillParasol.FOIL); check(foils.size() == MillParasol.LIES.size() and foils.all(func(n: int) -> bool: return g.things.has(n)), "the sheets are there: %d" % foils.size())
	lay(atan2(-20.0, 20.5)); check(await walk([at(12.0, 0, -12.6), at(16.2, 0, -12.8), at(16.2, 0, -16.0), at(16.2, 0, -21.8)]), "in at the stores: %s" % (g.body.position - AT)); await face(at(20.5, 0.4, -20)); await idle(0.5); _still("blade"); check(glare().falls(Vector3(20.52, 0.5, -20)) > 0.05 and glare().falls(Vector3(18, 0.5, -20)) < 0.01, "a blade of light: %.2f" % glare().falls(Vector3(20.52, 0.5, -20)))
	var n: int = foils[2]; await walk([at(16.2, 0, -23.3)]); await face(g.things[n].position); await idle(0.4); _still("racks"); check(g.look.get("item", -1) == n, "a sheet: %s" % [g.look]); await click(); await idle(0.4); check(g.carrying == n, "taken"); check(await walk([at(16.2, 0, -16.0), at(16.2, 0, -12.6), at(20.6, 0, -2.5), at(24.0, 0, -2.5)]), "and out on to her side: %s" % (g.body.position - AT)); check(g.carrying == n, "with it")


## The lever at the foot of the mast, and the way up to the shade, which goes round.
func _mast() -> void:
	var s := g.sim.parasol; await put(MillParasolRoom.WAKES); await idle(1.0); check(await walk([at(3.4, 0, -7.0), at(2.0, 0, -3.9)]), "into the round house: %s" % (g.body.position - AT)); await face(AT + MillParasol.LEVER); await idle(0.4); check(g.look.get("what", "") == "mast", "the lever: %s" % [g.look]); _still("lever")
	await tap(KEY_E); await idle(0.5); check(s.held, "over"); check(await until(func() -> bool: return glare().rate == 0.0, 40.0), "the shade comes to rest"); await tap(KEY_E); await idle(0.5); check(not s.held, "and is let go again"); check(await until(func() -> bool: return glare().rate > 0.01, 200.0), "and goes round")
	# Up the cord.
	await put(MillParasol.LINE.at(1.6) + Vector3(0.7, -1.2, 0).rotated(Vector3.UP, -glare().turn)); await face(MillParasol.LINE.at(2.4)); await idle(0.1); await face(MillParasol.LINE.at(2.4)); check(g.look.get("what", "") == "line", "the cord: %s" % [g.look]); await click(); await idle(0.4); check(g.floats.on >= 0.0, "held")
	g.pitch = 1.3; key(KEY_W, true); key(KEY_SHIFT, true); await idle(4.0); _still("up"); var ok := await until(func() -> bool: return g.body.position.y - AT.y > 56.5, 30.0); key(KEY_W, false); key(KEY_SHIFT, false); check(ok, "all the way: %.1f" % (g.body.position.y - AT.y)); await idle(1.0); _still("top"); check(g.floats.near or g.floats.on >= 0.0, "there is something to hold to")
	print("  at ", g.body.position - AT, " on ", g.floats.on)
	# Out along the back of it, carried round.
	if g.floats.on >= 0.0: await tap(KEY_SPACE); await idle(1.0)
	await put(AT + Vector3(cos(glare().turn + 0.6) * 12.0, 58.3, sin(glare().turn + 0.6) * 12.0)); await idle(1.0); check(g.floats.near, "hands hold to the shade"); var a := glare().turn; var here := Vector2(g.body.position.x - AT.x, g.body.position.z - AT.z); await idle(6.0); var now := Vector2(g.body.position.x - AT.x, g.body.position.z - AT.z); var went := angle_difference(here.angle(), now.angle()); check(absf(went - angle_difference(a, glare().turn)) < 0.03 and went > 0.05, "and it carries one round: %.3f of %.3f" % [went, angle_difference(a, glare().turn)])
	# Down again, and off the end of it on to the deck.
	g.floats.take(20.0, MillParasol.LINE); g.pitch = -1.3; key(KEY_W, true); ok = await until(func() -> bool: return g.body.position.y - AT.y < 0.6, 20.0); key(KEY_W, false); await idle(1.0); check(ok and g.floats.footed, "down on to the deck: %s" % (g.body.position - AT))


## Beside where the next stitch goes, with the shade lying so.
func _under() -> Vector3: return AT + g.sim.parasol.lace_at() + Vector3(-1.2, -1.75, 0).rotated(Vector3.UP, -0.4)


## The tear laced on from where somebody left off, cut open again, and a hole made and shut.
func _lace() -> void:
	var s := g.sim.parasol; lay(0.4); await put(_under()); await idle(1.0); check(g.floats.near, "holding on beside the tear"); await face(AT + s.lace_at()); await idle(0.4); _still("tear"); check(g.look.get("what", "") == "lace", "where the next one goes: %s" % [g.look]); var was := glare().laced; await tap(KEY_E); await idle(0.4); check(glare().laced > was, "a stitch"); await put(_under()); await face(AT + s.lace_at()); await idle(0.4); await tap(KEY_E); await idle(0.4); check(glare().laced > was + 0.07, "another: %.2f" % glare().laced); _still("laced")
	was = glare().laced; await put(_under()); await face(AT + s.lace_at() + Vector3(-0.7, 0, 0).rotated(Vector3.UP, -0.4)); await idle(0.4); key(KEY_Q, true); check(await until(func() -> bool: return glare().laced < was, 6.0), "cut, it gives: %.2f, %s" % [glare().laced, g.cuts]); key(KEY_Q, false); await idle(0.5)
	var spot := AT + Vector3(cos(2.0) * 30.0, MillGlare.HIGH, sin(2.0) * 30.0); await put(spot + Vector3(-0.8, -1.8, 0)); await idle(0.6); await face(spot); key(KEY_Q, true); check(await until(func() -> bool: return glare().holes.size() == 1, 8.0), "a hole: %s" % [g.cuts]); key(KEY_Q, false); await idle(0.6); _still("hole")
	await face(spot); await idle(0.3); check(g.look.get("what", "") == "lace", "which can be laced"); await tap(KEY_E); await idle(0.5); check(glare().holes.is_empty(), "and is"); _still("mended")
	# Out through the tear, it is as hot as it is anywhere.
	lay(0.4); await put(AT + Vector3(cos(0.4) * 40.0, 58.0, sin(0.4) * 40.0)); g.pitch = 1.4; key(KEY_W, true); var out_ := await until(func() -> bool: return g.floats.middle().y - AT.y > MillGlare.HIGH + 0.3, 6.0); key(KEY_W, false); check(out_, "there is a way through the tear: %.1f" % (g.floats.middle().y - AT.y)); check(await until(func() -> bool: return g.body.position.distance_to(MillParasolRoom.WAKES) < 2.0, 60.0), "from which one is wound back: %s" % (g.body.position - AT))


## Whoever sits at the last bed, brought round with an old sheet; and before that, cracked with a new one.
func _ward() -> void:
	var s := g.sim.parasol; s.door = 1.0; lay(atan2(-16.0, 39.7)); await put(at(39.7, 0.05, -12.0)); await idle(1.0); var chest: Vector3 = AT + MillParasol.SITS + MillParasol.PARTS_AT[0]; var from := at(39.7, 1.2, -16.0); await face(chest); _still("before")
	var n := hang(from, MillGlare.aimed(chest - from)); await idle(0.5); _still("bright"); check(await until(func() -> bool: return s.sitter.cracked(), 20.0), "too much, and it cracks"); g.things[n].position = at(5, 1.2, -8); await idle(0.5)
	s.sitter = MillSitter.new(); n = hang(from, MillGlare.aimed(chest - from), 0.0); await idle(0.5); _still("dull"); var cold := s.sitter.warm[0]; await idle(10.0); check(s.sitter.warm[0] > cold + 5.0 and not s.sitter.cracked(), "an old one warms it: %.0f to %.0f" % [cold, s.sitter.warm[0]])
	# The minutes between are gone through in the rules, with the light as it lies.
	for k in 6000: if s.sitter.warm[MillSitter.CHEST] < 270.0: s._warms(g.sim, glare().beams(), 0.1)
	print("  most of the way: ", s.sitter.warm); check(await until(func() -> bool: return s.sitter.awake, 90.0), "it wakes: %s" % [s.sitter.warm]); _still("awake")


## What it does once it wakes: the bed, the blanket, a wrist; out by the door behind one, and let go of, and taken again.
func _woken() -> void:
	var s := g.sim.parasol; var n := s.nurse; s.door = 1.0; lay(atan2(-6.0, 41.0)); await put(at(39.9, 0.05, -15.6)); await idle(1.0); var last := AT + MillNurse.STANDS + Vector3(0, 0.9, 0); await face(last); _still("cold")
	s.sitter.warm.assign([260.0, 250.0, 230.0, 220.0]); await idle(0.5); _still("stirs"); s.sitter.warm.assign([282.0, 270.0, 268.0, 262.0]); s.sitter.awake = true; g.sim._say("wakes"); await idle(4.0); _still("bed"); await idle(7.0); _still("blanket"); check(await until(func() -> bool: return n.what == MillNurse.WAITS, 12.0), "it has done looking"); await idle(1.2); _still("rises"); await idle(3.0); _still("stands")
	await steer(at(40.2, 0, -18.6), 0.3); await face(n.at + Vector3(0, 1.1, 0)); await idle(1.5); check(n.what == MillNurse.HOLDS and n.who == 0, "it takes one"); _still("holds"); var lies := g.arms.wrist() - g.nurse.palm(); check(Vector2(lies.x, lies.z).length() < 0.03 and lies.y > 0.05 and lies.y < 0.10, "one's own wrist lies in its hand, and not through it: %s" % lies); await idle(3.0); check(n.counts > 1.0, "and counts"); _still("counts")
	for p: Vector3 in [at(39.7, 0, -10), at(39.7, 0, 2)]: await steer(p, 0.6)
	await face(n.at + Vector3(0, 1.0, 0)); _still("follows"); await steer(at(39.7, 0, 13.8), 0.6); await steer(at(33.5, 0, 14.6), 0.6); await steer(at(28, 0, 8), 0.6); await face(n.at + Vector3(0, 1.0, 0)); _still("out"); check(await until(func() -> bool: return n.at.distance_to(g.body.position) < 1.6, 14.0), "it comes out by the door, behind: %.1f" % n.at.distance_to(g.body.position)); await face(n.at + Vector3(0, 1.0, 0)); await idle(0.6); _still("beside")
	check("Let go" in key_look(), "and can be let go of: %s" % [key_look()]); await tap(KEY_E); await idle(0.8); check(g.arms.wrist().distance_to(g.nurse.palm()) > 0.2, "one has one's arm back"); check(n.what == MillNurse.WAITS and "Wrist" in key_look(), "it lets go, and could have it back: %s" % [key_look()]); await steer(at(24, 0, 4), 0.6); await idle(1.0); check(n.at.distance_to(g.body.position) > 3.0, "and stays")


## Across with it, and to the welded door.
func _home() -> void:
	var s := g.sim; var n := s.parasol.nurse; s.voyage.here = MillVoyage.INNER; s.voyage.bound = MillVoyage.INNER; for f: String in ["commons", "shoot", "ended", "lit", "board", "cold", "kettle", "bright", "sailed", "row", "door", "hauler", "rock", "moved"]: s.flags[f] = true
	s.on.commons = true; s.power.solve(s); s.parasol.door = 1.0; await put(at(8.6, 0.05, -20.0)); await idle(1.0); s.parasol.sitter.awake = true; n.what = MillNurse.WAITS; n.took = false; n.at = at(9.1, 0, -20.6); await idle(1.0); check(n.what == MillNurse.HOLDS, "it has hold"); await put(AT + MillParasol.PORCH); await face(at(9.2, 1, -40)); await idle(0.6)
	check("Cross" in key_look(), "home: %s" % [key_look()]); await tap(KEY_E); check(await until(func() -> bool: return n.what == MillNurse.CROSSES, 90.0), "it goes too"); await until(func() -> bool: return g.floats.over.on == MillOver.NOT, 100.0); await put(Vector3(4.0, 0.05, 118.0)); check(await until(func() -> bool: return n.what == MillNurse.WALKS, 10.0), "and is aboard"); n.gone = 0.0
	await until(func() -> bool: return n.gone > 5.0, 20.0); await face(n.at + Vector3(0, 1, 0)); _still("aboard"); await put(Vector3(2.8, 0.05, 152.0)); n.gone = maxf(n.gone, 24.0); await until(func() -> bool: return n.gone > 28.0, 20.0); await face(n.at + Vector3(0, 1, 0)); _still("comes")
	await put(Vector3(-1.2, 0.05, 154.6)); check(await until(func() -> bool: return n.what == MillNurse.KNOCKS, 40.0), "it finds the door"); await face(n.at + Vector3(0, 1.1, 0)); await idle(0.95); _still("knocks"); check(await until(func() -> bool: return n.what == MillNurse.LISTENS, 10.0), "three"); await idle(3.0); _still("listens"); check(await until(func() -> bool: return s.flags.has("nurse"), 20.0), "and is answered"); await idle(1.0); _still("stays"); check(s.story.aim_bright(s).is_empty() and s.aim().size() == 2, "nothing more is wanted here, and something is elsewhere: %s" % [s.aim()]); await put(Vector3(-0.35, 0.05, 156.3)); await face(n.at + Vector3(0.1, 1.25, 0.3)); await idle(0.6); _still("palm"); await put(Vector3(2.2, 0.05, 155.6)); await face(n.at + Vector3(0, 1.1, 0.2)); await idle(0.6); _still("back")
