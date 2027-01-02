extends "res://tests/pick_play.gd"
## Two machines and one ship, played for real: two of these side by side on one machine, which wait for each other through files.
## AAD_SANDBOX=1 PART=n ROLE=host|guest NET=<empty folder> AT=<port it answers at> CALLS=<port it is called at> godot --path game -s tests/net_play.gd

var _host := false
var _dir := ""

func _initialize() -> void:
	_host = OS.get_environment("ROLE") == "host"; _dir = OS.get_environment("NET"); MillLink.answers_on = "127.0.0.1"; if OS.has_environment("AT"): MillLink.answers_at = OS.get_environment("AT").to_int()
	OS.add_logger(_errors); root.size = Vector2i(960, 540); root.title = "CURRENT GAME, two droids, being tested on low graphics: %s" % OS.get_environment("ROLE"); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	await frames(20); var part := OS.get_environment("PART"); var t := Time.get_ticks_msec()
	if _host: await call("_host_%s" % part)
	else: await call("_guest_%s" % part)
	check(_errors.count == 0, "no script or shader errors"); print("NET PLAYED %s part %s, %d failed, in %d s" % [OS.get_environment("ROLE"), part, _failed, (Time.get_ticks_msec() - t) / 1000.0]); MillLink.shut(); g.queue_free(); current_scene = null; await frames(3); if Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) != 0: Node.print_orphan_nodes()
	check(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, "nothing left over"); quit(1 if _failed else 0)

func _still(name: String) -> void:
	if OS.has_environment("SHOTS"): root.get_texture().get_image().save_png("%s/net%s-%s-%s.png" % [OS.get_environment("SHOTS"), OS.get_environment("PART"), OS.get_environment("ROLE"), name])

# --- waiting for each other ---------------------------------------------------------------------------------------

## Two halls on one machine that has other work may run at a quarter of their pace, and the ship's seconds with them. What passes does not wait for it.
const SLACK := 4.0
func tell(name: String, what := "x") -> void: var f := FileAccess.open(_dir + "/" + name + ".new", FileAccess.WRITE); f.store_string(what); f.close(); DirAccess.rename_absolute(_dir + "/" + name + ".new", _dir + "/" + name)
func hear(name: String, seconds := 60.0) -> String:
	var t := Time.get_ticks_msec()
	# It may be there and not yet to be read, just as it is renamed.
	while not FileAccess.file_exists(_dir + "/" + name) or FileAccess.get_file_as_string(_dir + "/" + name) == "":
		if Time.get_ticks_msec() - t > seconds * SLACK * 1000.0: check(false, "waited for " + name); return ""
		await process_frame
	return FileAccess.get_file_as_string(_dir + "/" + name)
func real(what: Callable, seconds: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < seconds * SLACK * 1000.0:
		if what.call(): return true
		await process_frame
	return what.call()

## Until another hall stands here than the one there was, and can be played in.
func _elsewhere(was: int, follows: bool) -> bool:
	var ok: bool = await real(func() -> bool: return current_scene is MillGame and current_scene.get_instance_id() != was and (current_scene as MillGame).ready_to_play and (current_scene as MillGame).follows() == follows, 40.0)
	if current_scene is MillGame: g = current_scene
	return ok

func _open() -> void:
	check(g.open_ship() == "", "the ship is open"); tell("word", g.net.link.word); check(await real(func() -> bool: return not g.net.alone(), 50.0), "another droid is aboard"); await idle(0.5)
func _aboard(first := true, near := true) -> void:
	var word := await hear("word"); var was := g.get_instance_id(); check(g.board("127.0.0.1:%s" % (OS.get_environment("CALLS") if OS.has_environment("CALLS") else str(MillLink.PORT)), word) == "", "calling"); check(await _elsewhere(was, true), "the ship is handed over and built"); check(g.follows() and g.sim.acting == 1, "aboard as the other droid"); var id := g.get_instance_id(); await frames(20); if not is_instance_id_valid(id) or current_scene != instance_from_id(id): check(false, "sent home: %s" % MillGame._left); await _elsewhere(id, false); return
	if first and near: check(g.net.mate.here and g.net.mate.at.distance_to(g.body.position) < 3.0, "beside the first: %.1f m" % g.net.mate.at.distance_to(g.body.position))

const NOT_TOLD := ["time", "me", "mate", "hauler", "raised", "intake", "power", "spin", "open", "port", "print_left", "sleds", "belt", "dug", "dish", "sleep", "wheels", "fire", "turn", "home", "heart", "warm", "kettle", "garden", "parasol", "forty"]
func _said() -> Dictionary:
	g.keep(); var d := g.sim.save(); for part in NOT_TOLD: d.erase(part)
	d.gate.ring.erase("kelvin") # It cools a little every moment, by each one's own clock.
	return str_to_var(var_to_str(d))

## Does everything that lies loose lie still? What is let go of may slide on for seconds, and one ship must not be asked before it stops and the other after.
func _at_rest() -> bool: return g.things.values().all(func(t: MillItem) -> bool: return t.freeze or not t.visible or (t.linear_velocity.length() < 0.02 and t.angular_velocity.length() < 0.05))

## Both say how the ship is, once nothing in it moves; what differs, but for how things lie to the millimetre, and the lock and the hatch, which are
## told in short numbers many times a second, to a thousandth. The second hears of all of it a little later than the first knows it, and how much later is a
## matter of how busy the machine is: it has fifteen seconds to come to the same.
func _same(name: String) -> void:
	await idle(2.5)
	if _host:
		var still := [0]; await real(func() -> bool: still[0] = still[0] + 1 if _at_rest() else 0; return still[0] > 20, 15.0); tell(name, var_to_str(_said())); return
	var o: Dictionary = str_to_var(await hear(name, 90.0)); var found := [[], 0.0]
	await real(func() -> bool: found.assign(_differs(_said(), o)); return found[0].is_empty(), 15.0)
	check(found[0].is_empty(), "%s: both have the same ship, nothing lies more than %.3f m elsewhere %s" % [name, found[1], found[0].slice(0, 8)])

func _differs(d: Dictionary, o: Dictionary) -> Array:
	var out: Array = []; var far := 0.0
	for part: String in o:
		if part in ["lock", "tender"]: if absf(float(d[part]) - float(o[part])) < 0.001: continue
		if part not in ["items", "cables"]: if d[part] != o[part]: out.append([part, d[part], o[part]])
	for id: String in o.items:
		if not d.items.has(id): out.append(["missing", id, o.items[id].kind]); continue
		if d.items[id].where != o.items[id].where or d.items[id].kind != o.items[id].kind: out.append([id, d.items[id], o.items[id]])
		if o.items[id].where == "world": var a: Array = d.items[id].at; var b: Array = o.items[id].at; var off := Vector3(a[0], a[1], a[2]).distance_to(Vector3(b[0], b[1], b[2])); far = maxf(far, off); if off > 0.12: out.append(["lies elsewhere", id, o.items[id].kind, off])
	for id: String in d.items: if not o.items.has(id): out.append(["too much", id, d.items[id].kind])
	for c: String in o.cables: for e in 2: if not d.cables.has(c) or d.cables[c].ends[e][0] != o.cables[c].ends[e][0]: out.append(["cable", c, e])
	return [out, far]

# --- 1: hands, power, cable, torch --------------------------------------------------------------------------------

func _host_1() -> void:
	g.sim.plug(0, 1, "balcony", 0); g.sim.flags.ground = true; await put(Vector3(-9.0, 0.05, 15.0)); g.yaw = PI; await _open(); var n := g.net; check(n.mate.at.distance_to(g.body.position) < 2.5, "it stands beside: %.1f m" % n.mate.at.distance_to(g.body.position)); await face(n.mate.at + Vector3(0, 1.0, 0)); await idle(0.6); _still("met"); tell("met")
	var id := int(await hear("lifts")); check(await until(func() -> bool: return n.hands.item == id, 2.0), "it has the case in its hands"); await idle(0.5); var t: MillItem = g.things[id]; check(t.freeze and t.position.distance_to(n.mate.eye().origin) < 2.2, "and the case is there: %.1f m" % t.position.distance_to(n.mate.eye().origin)); await face(n.mate.at + Vector3(0, 0.9, 0)); await idle(0.4); _still("holds"); await put(n.mate.at + Vector3(-1.6, 0.05, 0.1)); await face(t.position); await idle(0.3); _still("holds-side"); await put(Vector3(-9.0, 0.05, 15.0)); print("  case at ", t.position, " seen ", t.visible, ", its eye ", n.mate.eye().origin, " looking ", -n.mate.eye().basis.z, ", me ", g.camera.position); check((t.position - n.mate.eye().origin).normalized().dot(-n.mate.eye().basis.z) > 0.5, "before its eyes"); g.grab(id); check(g.carrying != id, "which cannot be taken from it"); tell("held")
	await hear("threw"); check(n.hands.item < 0 and not t.freeze, "thrown, and loose"); await _same("first")
	await hear("fed"); check(g.sim.gives("pilot") > 0.0, "it has fed the pilot and woken it: %.0f kW" % g.sim.gives("pilot")); await face(n.mate.at + Vector3(0, 0.9, 0)); await idle(0.3); _still("pilot"); tell("seen")
	await hear("strung"); check(g.sim.live("grinder"), "it has strung a cable to the grinder"); await _same("second")
	await hear("cuts"); await face(n.mate.at + Vector3(0, 0.8, 0)); check(await until(func() -> bool: return n.mate.is_at("cut") != null, 3.0), "its torch is lit"); await frames(3); _still("torch"); await hear("cut"); await _same("third")
	# And the other way about: what is done here is seen there.
	await put(MillMap.place("grinder", Vector3(2.94, 0.05, 4.3))); if g.sim.lever("grinder") != "": check(false, "the grinder starts")
	var case := g.sim.add("JunkCase", Vector3(-12.6, 0.5, 28.0)); g._embody(case); tell("eats", str(case)); check(await until(func() -> bool: return g.sim.items[case].where == "gone", 25.0), "it eats"); await _same("fourth"); tell("done"); await hear("away"); check(await real(func() -> bool: return n.alone(), 15.0), "it has gone"); check(g.sim.items.values().all(func(i: Dictionary) -> bool: return not (i.where as String).begins_with("tray") or i.where == "tray_out"), "and what it had on its back is here"); check(not g.net.mate.visible and g.net.link.word != "", "the ship is open still")
	print("  %.1f kB/s out, %.1f in" % [n.link.sent / 1000.0 / maxf(g.sim.time, 1.0), n.link.heard / 1000.0 / maxf(g.sim.time, 1.0)]); await _again()

## It comes back.
func _again() -> void: tell("open again"); check(await real(func() -> bool: return not g.net.alone(), 40.0), "it comes back"); await hear("back aboard"); g.close_ship(); await idle(0.5); check(g.net == null and not g.follows(), "and the ship is shut"); check(await until(func() -> bool: return true, 0.5), "and goes on")

func _guest_1() -> void:
	await _aboard(); var n := g.net; await hear("met"); await face(n.mate.at + Vector3(0, 1.0, 0)); _still("met"); var id := near_item("JunkCase"); if not check(id >= 0, "a case"): return
	await put((g.things[id] as MillItem).position + Vector3(1.4, 0.05, 0.6)); check(await take(id), "take it"); await steer(n.mate.at, 2.2, 8.0); g.pitch = 0.0; await frames(8); tell("lifts", str(id)); await hear("held"); check(g.carrying == id, "still in hand"); g.yaw = -PI / 2; g.pitch = 0.1; await frames(4); await tap(KEY_SPACE); check(g.carrying < 0, "thrown"); await idle(1.5); tell("threw"); check(g.things[id].position.distance_to(g.body.position) > 1.2, "it went %.1f m" % g.things[id].position.distance_to(g.body.position)); await _same("first")
	for k in 1:
		var c := near_item("Canister"); if c < 0: c = g.sim.items.keys().filter(func(q: int) -> bool: return g.sim.items[q].kind == "Canister" and g.sim.items[q].where == "world")[0]
		await put((g.things[c] as MillItem).position + Vector3(1.2, 0.05, 0.3)); check(await take(c), "a canister"); await put(MillMap.place("pilot", Vector3(0.7, 0.05, 1.3))); check(await machine("pilot", Vector3(0.70, 1.15, -0.45), Vector3(0.7, 0, 1.0)), "the pilot"); await tap(KEY_E); check(g.carrying < 0, "in"); await idle(0.6)
	await tap(KEY_E); await idle(0.8); check(g.sim.gives("pilot") > 0.0, "and on"); tell("fed"); await hear("seen")
	var coil := near_item("CableCoil"); await put((g.things[coil] as MillItem).position + Vector3(1.2, 0.05, 0.0)); check(await take(coil), "a coil"); await put(Vector3(-8.0, 0.05, 14.0)); check(await port("pilot", 0), "the pilot's socket"); await tap(KEY_E); check(await until(func() -> bool: return g.holding.size() == 2, 2.0), "one end in, the other in hand, once the ship has made it a cable"); _still("cable"); await walk([Vector3(-10.4, 0, 21.0)]); check(await port("grinder", 0), "the grinder's socket"); await tap(KEY_E); check(await until(func() -> bool: return g.sim.live("grinder") and g.holding.is_empty(), 2.0), "the grinder has power"); await idle(0.5); tell("strung"); await _same("second")
	var junk := near_item("JunkMotor"); if junk < 0: junk = near_item("JunkCoil")
	await put((g.things[junk] as MillItem).position + Vector3(1.6, 0.05, 0.0)); await steer(g.things[junk].position, 1.6); await face(g.things[junk].to_global(g.things[junk].center_of_mass)); key(KEY_Q, true); tell("cuts"); check(await until(func() -> bool: return not g.sim.items.has(junk) or g.sim.items[junk].where == "gone", 9.0), "Q cuts it up, there and here"); key(KEY_Q, false); await idle(0.4); check(not g.things.has(junk), "and it is gone"); tell("cut"); await _same("third")
	var case := int(await hear("eats")); check(await until(func() -> bool: return g.view.bays[0].eating == case, 20.0), "the grinder has hold of it here too"); await put(Vector3(-10.0, 0.05, 25.0)); await face(MillMap.place("grinder", Vector3(0, 2.4, 0))); await idle(0.6); _still("eats"); await _same("fourth"); await hear("done")
	var c := near_item("CableCoil")
	check(c >= 0, "something small")
	if c >= 0: await put((g.things[c] as MillItem).position + Vector3(1.2, 0.05, 0.2)); check(await take(c), "take the %s" % g.sim.items[c].kind); await tap(KEY_F); var at_once := g.sim.tray().size(); await idle(0.6); check(g.sim.tray().size() == 1 and at_once == 1, "something on its back: %d, %d, %s %s" % [at_once, g.sim.tray().size(), g.sim.items[c].where, g.hud.lines]); await idle(1.0)
	var was := g.get_instance_id(); tell("away"); g.go_home("Back again."); check(await _elsewhere(was, false), "home"); check(not g.follows() and g.sim.acting == 0, "to its own ship"); await hear("open again"); await _aboard(false); var second := g.get_instance_id(); tell("back aboard"); check(await _elsewhere(second, false), "and is home once more when the ship shuts"); await frames(10)


# --- 2: H-4, whatever else is aboard, steel, shapes, the lance --------------------------------------------------------

func _lit() -> void:
	give("pilot", "Canister"); give("pilot", "Canister"); g.sim.plug(0, 1, "balcony", 0); g.sim.lever("pilot"); join("pilot", "grinder"); join("grinder", "printer"); join("printer", "hall"); give("hall", "PartFuse"); g.sim.lever("hall"); g.sim.flags.ground = true; g.sim.flags.climber = true; g.sim.lever("grinder"); await idle(0.5)

func _host_2() -> void:
	await _lit(); await put(Vector3(-9.6, 0.05, 40.0)); g.yaw = PI; await _open(); var n := g.net; g.sim.flags.hauler = true; for t in g.yard.weighs_on_hauler(): t.loose(); t.position = Vector3(-4.0, 0.6, 56.0)
	g.free_hauler(); g.hauler.position = Vector3(-9.6, 0, 50.0); tell("up"); await hear("sees it"); var way: Array = []; for k in 40: if k < 12 or (way[0][0] as Vector3).distance_to(g.hauler.position) < 0.5: way.append([g.hauler.position, g.hauler.state]); await idle(0.5)
	way.append([g.hauler.position, g.hauler.state])
	check((way[0][0] as Vector3).distance_to(way[-1][0]) > 0.5, "H-4 is about its work: %s" % [way.map(func(w: Array) -> String: return w[1])]); tell("worked", var_to_str([g.hauler.position, g.hauler.rotation.y, g.hauler.state]))
	# Something shows itself to the other droid, not to this one.
	await hear("looks"); g.dread._on = 1; var ok := false; for k in 6: if not ok: ok = g.dread.begin("glimpse"); await idle(0.3)
	check(ok, "something shows itself to the other one"); tell("shown", var_to_str(g.dread._still_at.origin)); await hear("saw"); check(g.sim.bodies[1].armed, "it has its cutter"); await until(func() -> bool: return g.dread.act == "", 12.0); g.dread._on = 1; g.dread.steal(); check(await until(func() -> bool: return not g.sim.bodies[1].armed, 6.0), "and then it has not"); check(g.sim.armed, "this one still has"); check(near_arm() >= 0, "it lies aboard"); await until(func() -> bool: return g.dread.act == "", 12.0); tell("robbed", str(near_arm())); await hear("rearmed"); check(g.sim.bodies[1].armed, "it has it back"); await _same("whole")
	var id := int(await hear("fixed")); check(g.yard.fixed(id), "it has fixed a strut: %d pins" % (g.sim.items[id].steel.pins as Array).size()); await _same("built"); tell("go on")
	await hear("small"); check(g.sim.bodies[1].shape == "climber" and g.sim.shape == "walker", "it is six feet, and this one two"); await face(n.mate.at + Vector3(0, 0.3, 0)); await idle(0.4); _still("small"); await hear("up the wall"); check(n.mate.at.y > 1.5, "it is up the wall: %.1f m" % n.mate.at.y); await put(Vector3(-12.6, 0.05, 45.0)); await face(n.mate.at); await idle(0.5); _still("wall"); tell("seen up there"); await hear("end")

func near_arm() -> int:
	for id: int in g.things: if g.sim.items[id].kind == "PartArm" and g.sim.items[id].where == "world": return id
	return -1

func _guest_2() -> void:
	await _aboard(); var n := g.net; await hear("up"); check(await until(func() -> bool: return g.hauler.awake, 8.0), "H-4 is up here too"); await put(Vector3(-7.0, 0.05, 46.0)); await face(g.hauler.position + Vector3(0, 1.0, 0)); tell("sees it"); await idle(2.0); _still("hauler"); var was: Array = str_to_var(await hear("worked")); check(g.hauler.position.distance_to(was[0]) < 1.6 and absf(wrapf(g.hauler.rotation.y - was[1], -PI, PI)) < 0.6, "and where it is there: %.2f m off, %s" % [g.hauler.position.distance_to(was[0]), was[2]])
	await put(Vector3(-9.6, 0.05, 42.0)); g.yaw = PI; g.pitch = 0.1; await idle(1.0); tell("looks"); var at: Vector3 = str_to_var(await hear("shown")); check(await until(func() -> bool: return g.dread.model.visible, 2.0), "it is there to be seen"); check(g.dread.model.global_position.distance_to(at) < 1.0, "in the same place: %.2f m" % g.dread.model.global_position.distance_to(at)); await face(at); _still("glimpse"); check(await until(func() -> bool: return not g.dread.model.visible, 12.0), "and off when it is looked at"); tell("saw")
	check(await until(func() -> bool: return not g.sim.armed, 25.0), "something has the cutter"); check(g.hud.lines.any(func(l: Dictionary) -> bool: return (l.text as String).begins_with("Your cutter is gone.")) or await until(func() -> bool: return g.hud.lines.any(func(l: Dictionary) -> bool: return (l.text as String).begins_with("Your cutter is gone.")), 3.0), "and that is felt"); _still("robbed"); var arm := int(await hear("robbed")); check(await until(func() -> bool: return g.trail.lying().size() > 8, 12.0), "and wet prints lead there, here too: %d" % g.trail.lying().size()); check(g.things.has(arm), "it lies here as well"); if not g.things.has(arm): return
	await idle(1.0); await put((g.things[arm] as MillItem).position * Vector3(1, 0, 1) + Vector3(-1.5, 0.05, 0.9)); check(await take(arm), "there it is"); await tap(KEY_E); await idle(0.8); check(g.sim.armed and g.carrying < 0, "and on again"); tell("rearmed"); await _same("whole")
	var id := -1
	for t in g.yard.lengths(): if not t.pinned() and t.mass < 30.0 and t.position.y < 1.5 and (id < 0 or t.mass > g.things[id].mass): id = t.id
	var t: MillLength = g.things[id]; await put(t.global_position + Vector3(1.4, 0.05 - t.global_position.y, 0.4)); await face(t.global_position); await click(); check(g.carrying == id, "a strut in hand"); g.pitch = -0.75; await idle(1.4); check(not g.yard.touching.is_empty(), "against the deck"); await tap(KEY_E); await idle(1.0); check(g.carrying < 0 and g.things[id].pinned() and g.things[id].held, "fixed"); _still("fixed"); tell("fixed", str(id)); await _same("built"); await hear("go on")
	await put(Vector3(-13.0, 0.05, 40.0)); check(await machine("printer", Vector3(1.52, 1.0, 2.12), Vector3(1.0, 0, 3.4)), "at the printer"); await tap(KEY_E); await frames(6); await tap(KEY_1); await idle(4.5); check(g.climbing() and g.climb.grips, "six feet"); tell("small"); await idle(1.5); await put(Vector3(-13.6, 0.05, 45.0)); await idle(0.6); g.yaw = PI / 2; g.pitch = 0.0; key(KEY_W, true); check(await until(func() -> bool: return g.body.position.y > 2.6, 9.0), "up the wall: %s" % g.body.position); key(KEY_W, false); await idle(0.5); tell("up the wall"); await hear("seen up there"); _still("wall"); tell("end")


# --- 3: the end, for two -------------------------------------------------------------------------------------------------

func _dark() -> void:
	for f: String in ["commons", "shoot", "row", "door"]: g.sim.flags[f] = true
	for id: String in ["lance", "intake", "commons"]: if g.sim.on[id]: g.sim.lever(id)

func _host_3() -> void:
	var s := g.sim; for id: String in ["hall", "coolant", "drive"]: s.fitted[id] = true
	for f: String in ["balcony", "ground", "hall", "mill", "fed", "open", "cabin", "hand"]: s.flags[f] = true
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): s.cut(w, k, 9.0); g.view.cut_away(w, k)
	s.open = 1.0; g.hud.memories.clear(); s.events.clear(); await put(Vector3(-0.4, 0.05, 124.6)); await _dark(); if g.lamp.visible: await tap(KEY_L)
	await _open(); var v := g.vigil; await face(Vector3(0.8, 1.6, 150.0)); await idle(12.0); check(v.act == "" and g.net.mate.lit, "it does not come while the other has a lamp lit"); tell("out"); v.wait = 0.0; check(await until(func() -> bool: return v.act == "comes", 16.0), "both dark and still, and it comes: %s, %s, waits %.1f, may %s" % [v._still, v._there().map(func(f: Dictionary) -> Array: return [f.lamp, f.pace, f.at]), v.wait, s.story.LOUD.filter(func(id: String) -> bool: return s.working(id)) + ["fed", "row", "door", "ended"].filter(func(f: String) -> bool: return s.flags.has(f))]); tell("comes"); check(await until(func() -> bool: return v.act == "looks", 40.0), "it comes to look"); tell("looks"); var near := v._whom(); print("  at the ", "other" if near.k == 1 else "first"); check(await until(func() -> bool: return v.act == "knocks", 60.0), "it knocks"); tell("knocks"); check(await until(func() -> bool: return g.sim.flags.has("ended"), 20.0), "the door answers"); tell("ended"); await hear("end")

func _guest_3() -> void:
	await _aboard(); var v := g.vigil; await put(Vector3(2.6, 0.05, 121.6)); await face(Vector3(0.8, 1.6, 150.0)); if not g.lamp.visible: await tap(KEY_L)
	await hear("out"); await tap(KEY_L); check(not g.lamp.visible, "lamp out"); await hear("comes"); check(await until(func() -> bool: return v.act == "comes" and v.model.visible, 3.0), "it is seen here too"); await face(v.model.global_position); await idle(3.0); _still("comes"); await hear("looks"); check(await real(func() -> bool: return v.act == "looks", 2.0), "looking: %s" % v.act); await face(v.model.global_position + Vector3(0, 0.3, 0)); await idle(0.8); _still("looks"); await hear("knocks", 90.0); check(await real(func() -> bool: return v.act == "knocks", 2.0), "at the door: %s" % v.act); await face(v.model.global_position + Vector3(0, 0.3, 0)); _still("knocks"); check(v.cup.visible, "the cup stands there"); await hear("ended"); check(await until(func() -> bool: return g.hud.title.begins_with("HARROW"), 8.0), "and the end is the same end: %s" % g.hud.title); _still("end"); tell("end")


# --- split: a length cut through while the other has it in its hands -------------------------------------------------------

func _beam() -> int:
	for n: int in g.sim.items: if g.sim.items[n].has("steel") and g.sim.items[n].steel.parts.size() == 1 and g.sim.items[n].steel.parts[0].p == "beam" and (g.sim.items[n].at as Vector3).z < 90.0: return n
	return -1
func _host_split() -> void:
	await put(Vector3(-3.0, 0.05, 66.0)); await _open(); var n := _beam(); var t: MillItem = g.things[n]; t.loose(); t.global_position = Vector3(-3.0, 0.3, 62.0); await idle(1.0); tell("there", str(n)); await hear("held")
	check(g.net.hands.item == n, "the other has it"); g.yard.cut(g.things[n] as MillLength, (g.things[n] as MillItem).global_position, 99.0); await frames(4); check(not g.things.has(n), "it is cut through"); tell("cut"); await hear("done")
func _guest_split() -> void:
	await _aboard(); var n := int(await hear("there")); var t: MillItem = g.things[n]; check(await real(func() -> bool: return Vector2(t.position.x + 3.0, t.position.z - 62.0).length() < 0.1, 6.0), "it lies here where it was laid there: %s" % t.position); await idle(0.5); await put(t.position + Vector3(0, 0.05 - t.position.y, 1.5)); await face(t.to_global(t.center_of_mass)); await idle(0.4); await click(); await idle(0.6);
	check(g.carrying == n, "it is in hand: %s" % g.look); tell("held"); await hear("cut"); check(await real(func() -> bool: return not g.things.has(n), 6.0), "and is gone"); await idle(0.5); check(g.carrying < 0, "the hands are empty"); tell("done")


# --- 4: the sled together, the coolant, a crate, the lance ---------------------------------------------------------------

func _running() -> void:
	var s := g.sim; for f: String in ["balcony", "ground", "hall", "hauler"]: s.flags[f] = true
	give("pilot", "Canister"); give("pilot", "Canister"); s.lever("pilot"); give("coolant", "Grip"); give("drive", "PartRelay"); join("pilot", "coolant"); join("pilot", "drive"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant")
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0); g.view.cut_away("car1", k)
	for k in 90: s.step(0.1)
	s.lever("drive"); for k in 200: s.step(0.1)
	check(s.bus(), "the mill turns"); s.sleds.cold.car2 = 1.0; join("post5", "lance"); join("post5", "intake"); s.lever("intake")

func _host_4() -> void:
	await _running(); await put(Vector3(-9.6, 0.05, 60.0)); await _open(); var run := g.sim.sleds; var was := run.along; check(g.run.rides(), "the sled hangs"); tell("hangs", str(was)); await hear("drew"); check(was - run.along > 0.5, "it has drawn the sled %.2f m, at %.2f m/s" % [was - run.along, run.speed])
	# And then both at once: one draws, and one shoves from behind.
	run.speed = 0.0; tell("again"); var own := run.along; await put((g.view.sleds.car2 as Node3D).to_global(Vector3(1.8, 0.05, 0))); await face((g.view.sleds.car2 as Node3D).to_global(Vector3(-4.0, 0.9, 0))); await hear("draws"); key(KEY_W, true); await idle(2.4); key(KEY_W, false); _still("sled"); print("  together %.2f m/s after %.2f m" % [run.speed, own - run.along]); check(run.speed < -0.5, "together it goes"); tell("both", str(run.speed)); await hear("slid"); check(absf(g.sim.valves[2] - 1.0) < 0.3, "it has slid a grip: %.2f" % g.sim.valves[2]); g.sim.valves = [4.0, 2.0, 0.0]; tell("grip")
	var crate := int(await hear("tows")); var t: MillItem = g.things[crate]; var stood := str_to_var(await hear("towed")) as Vector3; check(g.net.hands.item == -1 and t.position.distance_to(stood) > 0.5, "it has towed a crate %.2f m" % t.position.distance_to(stood)); await idle(1.0); tell("crate", var_to_str(t.position))
	# Both at one crate: hers is the far side, and it goes quicker than for one.
	await hear("alone"); await put(t.position * Vector3(1, 0, 1) + Vector3(0.2, 0.05, 1.5)); await face(t.to_global(t.center_of_mass + Vector3(0, 0.2, 0))); await click(); check(g.net.both(crate) and g._tow != null and not t.freeze, "both have hold of it: %s %s" % [g.carrying, g.net.hands.item]); tell("both hold"); await hear("pulls"); var lay := t.position; await _along(lay + Vector3(4.5, 0, 0)); print("  together %.2f m in the time" % t.position.distance_to(lay)); tell("moved", var_to_str(t.position)); check(t.position.distance_to(lay) > 1.2, "together it goes %.2f m" % t.position.distance_to(lay)); await click(); check(g.carrying < 0, "this one lets go"); await idle(0.4); check(t.freeze and g.net.hands.item == crate, "and the other has it still"); tell("one lets go"); await hear("down"); await idle(0.4); check(not t.freeze and g.net.hands.item < 0, "and then nobody")
	await hear("sights"); check(g.net.sight_taken(), "it is at the sight"); g._sight(true); check(not g.sighting, "and nobody else can be"); await hear("lays"); check(g.sim.intake.laid.length() > 0.1 or g.feed.laid.length() > 0.1, "it has turned the lance: %s" % g.sim.intake.laid); check(await until(func() -> bool: return g.sim.on.lance, 3.0), "and lit it"); await until(func() -> bool: return g.sim.intake.hopper.any(func(v: float) -> bool: return v > 0.0), 30.0); g.sim.lever("lance"); await idle(3.0); g.rock.keep(); tell("rock", g.sim.rocks.get(g.sim.belt.here, "")); check(g.sim.rocks.has(g.sim.belt.here), "the rock is cut"); await hear("end")

func _guest_4() -> void:
	await _aboard(); var run := g.sim.sleds; var from := float(await hear("hangs")); check(absf(run.along - from) < 0.02 and g.run.rides(), "the sled hangs here too"); var at := func(p: Vector3) -> Vector3: return (g.view.sleds.car2 as Node3D).to_global(p)
	await put(at.call(Vector3(-2.1, 0.05, 0))); await face(at.call(Vector3(-1.2, 0.3, 0.1))); button(true); await frames(4); check(g.run.held, "in hand"); key(KEY_S, true); await idle(2.6); key(KEY_S, false); button(false); await frames(3); check(from - run.along > 0.5, "drawn %.2f m" % (from - run.along)); tell("drew")
	await hear("again"); await idle(0.4); await put(at.call(Vector3(-2.1, 0.05, 0))); await face(at.call(Vector3(-1.2, 0.3, 0.1))); button(true); await frames(4); check(g.run.held, "again"); key(KEY_S, true); tell("draws"); await hear("both"); _still("sled"); key(KEY_S, false); button(false); await frames(4)
	await put(MillMap.place("coolant", Vector3(1.0, 0.05, 1.5))); for k in 5: if g.look.get("valve", -1) != 2: await face(g.view.windows.bar_at(2))
	check(g.look.get("valve", -1) == 2, "a grip"); button(true); await frames(4); check(g.grasp == 2, "in hand"); key(KEY_S, true); await until(func() -> bool: return g.sim.valves[2] >= 0.95, 6.0); key(KEY_S, false); button(false); await frames(4); check(absf(g.sim.valves[2] - 1.0) < 0.3, "slid: %.2f" % g.sim.valves[2]); await idle(0.4); tell("slid"); await hear("grip"); await idle(0.5); check(g.sim.valves[2] < 0.05, "and slid back by somebody else")
	var crate := -1
	for id: int in g.things: if g.sim.items[id].kind == "Crate" and g.things[id].position.distance_to(Vector3(-12.6, 0, 21.4)) < 1.5: crate = id
	await put(Vector3(-10.6, 0.05, 22.4)); await steer(g.things[crate].position, 1.35); await face(g.things[crate].to_global(g.things[crate].center_of_mass + Vector3(0, 0.2, 0))); await click(); check(g.carrying == crate and g._tow != null, "hold of a crate"); var stood: Vector3 = g.things[crate].position; tell("tows", str(crate)); await idle(0.5); key(KEY_S, true); await idle(1.8); key(KEY_S, false); check(g.things[crate].position.distance_to(stood) > 0.5, "it comes: %.2f m" % g.things[crate].position.distance_to(stood)); await click(); check(g.carrying < 0, "let go"); await idle(0.6); tell("towed", var_to_str(stood)); var lies: Vector3 = str_to_var(await hear("crate")); await idle(0.5); check(g.things[crate].position.distance_to(lies) < 0.03, "and lies in the same place: %.3f m" % g.things[crate].position.distance_to(lies))
	await put(g.things[crate].position * Vector3(1, 0, 1) + Vector3(0.2, 0.05, -1.5)); await face(g.things[crate].to_global(g.things[crate].center_of_mass + Vector3(0, 0.2, 0))); await click(); check(g.carrying == crate, "hold of it again"); await idle(0.3); tell("alone"); await hear("both hold"); await idle(0.3); check(g.net.both(crate) and g.things[crate].freeze, "and here too both have it"); _still("both"); tell("pulls"); var lay: Vector3 = g.things[crate].position; await _along(lay + Vector3(4.5, 0, 0)); check(g.things[crate].position.distance_to(lay) > 1.2, "it goes %.2f m here" % g.things[crate].position.distance_to(lay)); await hear("one lets go"); check(g.carrying == crate and not g.things[crate].freeze, "mine alone again"); await idle(0.4); await click(); await idle(0.5); tell("down")
	await put(Vector3(13.4, 0.05, 50.6)); check(await machine("sight", Vector3(0, 1.33, 0.1), Vector3(0, 0, 1.0)), "the sight"); await tap(KEY_E); check(g.sighting, "looking through the lance"); await idle(0.6); tell("sights"); await idle(1.5); key(KEY_D, true); await idle(1.0); key(KEY_D, false); check(g.sim.intake.laid.x > 0.1, "it turns: %s" % g.sim.intake.laid); await idle(0.5); await click(); await idle(0.4); check(g.sim.on.lance, "lit"); tell("lays"); await idle(2.5); _still("lance"); var rock := await hear("rock", 90.0); await idle(1.5); await tap(KEY_E); g.rock.keep(); var mine: String = g.sim.rocks.get(g.sim.belt.here, ""); check(mine != "" and mine == rock, "both cut the same rock: %d letters, %d there" % [mine.length(), rock.length()]); tell("end")


## Sideways, looking where one looks: what is held comes along.
func _along(to: Vector3) -> void: var side := KEY_D if (g.camera.basis.x).dot(to - g.body.position) > 0.0 else KEY_A; key(side, true); await idle(1.8); key(side, false); await frames(4)


# --- 5: the crew's lock and the great door, wound by two --------------------------------------------------------------------

func _hold(k: int) -> void: await face(MillLock.grip(k)); key(KEY_E, true); await frames(4)
func _drop() -> void: key(KEY_E, false); await frames(4)

func _host_5() -> void:
	var s := g.sim; var l := s.lock; for k in MillMap.CAR.size(): s.cut("car2", k, 9.0); g.view.cut_away("car2", k)
	s.port = 1.0; await put(Vector3(16.6, 0.05, 115.3)); await _open(); await hear("aboard"); tell("in")
	# The other has the wheel outside; this one is in the room, and goes from the sound of it.
	check(await until(func() -> bool: return l.outer() >= 1.0, 24.0), "it winds the outer door from the deck: %.2f" % l.wound); check(l.blocked == [false, false], "nobody in the way"); await hear("stands"); check(l.blocked[0], "it stands in the door"); await _hold(2); check(g.winding == -1 and l.outer() == 1.0, "which will not shut on it"); await _drop(); tell("mind"); await hear("inside"); check(not l.blocked[0], "it has come in")
	check(s.flags.has("crewlock"), "known"); await _hold(2); check(await until(func() -> bool: return l.inner() >= 1.0, 18.0), "wound through by this one: %.2f" % l.wound); await _drop(); tell("through")
	# The great door, one alone and then both.
	s.open = 0.0; await put(Vector3(5.0, 0.05, 100.2)); await hear("ready"); await _hold(4); var t := s.time; var was := s.open; await idle(3.0); var one := (s.open - was) / (s.time - t); tell("alone"); await hear("both"); t = s.time; was = s.open; await idle(3.0); var two := (s.open - was) / (s.time - t); await _drop(); print("  one %.4f a second, two %.4f" % [one, two]); check(two > one * 1.7, "with two on it, it goes twice as fast"); tell("done"); await hear("off"); await idle(0.4); was = s.open; await idle(0.6); check(s.open == was, "and stops when both let go"); s.open = 0.99; tell("nearly"); check(await until(func() -> bool: return s.flags.has("open"), 6.0), "the other winds it home"); await hear("end")

func _guest_5() -> void:
	var l: MillLock; await _aboard(); l = g.sim.lock; await put(Vector3(24.7, 0.05, 117.4)); tell("aboard"); await hear("in"); await _hold(0); check(g.winding == 0, "hands on the wheel"); check(await until(func() -> bool: return l.outer() >= 1.0, 24.0), "it winds here too: %.2f" % l.wound); await _drop(); check(l.air() == 0.0, "the air is out")
	await put(Vector3(21.1, 0.05, 115.5)); await idle(0.6); tell("stands"); await hear("mind"); check(l.outer() == 1.0, "it did not shut"); check(await walk([Vector3(19.2, 0, 115.6)]), "in"); await idle(0.4); tell("inside"); await hear("through"); await idle(0.4); check(l.inner() >= 1.0 and l.outer() == 0.0, "it shows the same doors: %.2f" % l.wound); _still("through")
	await put(Vector3(6.6, 0.05, 100.0)); tell("ready"); await hear("alone"); await _hold(4); await idle(0.5); tell("both"); _still("both"); await hear("done"); await _drop(); tell("off"); await hear("nearly"); await _hold(4); check(await until(func() -> bool: return g.sim.flags.has("open"), 6.0), "home, by this one's hands"); await _drop(); check(g.sim.open >= 1.0, "open"); tell("end")


# --- 6: the tender, with two: the line, the hatch, her pull gone for both, one plant in four hands ---------------------------

func _lit_up() -> bool: return g.sim.tender.alive(g.sim)

func _host_6() -> void:
	var s := g.sim; s.flags.ground = true; var n := plant(); await on_line(60.0); await _open(); var m := g.net.mate; await hear("aboard"); check(m.eye().origin.distance_to(MillTender.line(MillTender.nearest(m.eye().origin))) < 0.8, "it has the line: %s" % m.at); await face(m.at + Vector3(0, 1.0, 0)); await idle(0.6); _still("line"); tell("seen"); await hear("gone up"); check(MillTender.nearest(m.at) > 66.0, "it has gone on ahead: %.1f" % MillTender.nearest(m.at))
	# The hatch, by one and then by both.
	await put(at(Vector3(-4.7, 0.6, 2.3))); await idle(0.6); await hear("winds"); var t := s.time; var was := s.tender.hatch; await idle(1.5); var one := (s.tender.hatch - was) / (s.time - t); check(one > 0.0, "it winds her hatch"); await _hold(5); check(g.winding == 5, "both hands of both"); _still("wheel"); t = s.time; was = s.tender.hatch; await idle(1.0); var two := (s.tender.hatch - was) / (s.time - t); print("  one %.3f a second, two %.3f" % [one, two]); check(two > one * 1.7, "it goes twice as fast"); check(await until(func() -> bool: return s.tender.hatch >= 1.0, 14.0), "open"); await _drop(); tell("open")
	# Her pull goes for both of them when one draws the plant, and comes back.
	await put(at(Vector3(0.4, 0.05, 0.6))); await idle(1.0); check(g.body.is_on_floor(), "a floor: " + rel()); tell("stands"); await hear("drawn"); check(await until(func() -> bool: return not _lit_up() and g.floats.loose(), 3.0), "the other draws the plant, and the floor goes from under this one"); await face(m.at + Vector3(0, 0.9, 0)); await idle(0.8); _still("dark"); tell("dark"); await hear("back"); check(await until(func() -> bool: return _lit_up() and not g.floats.loose(), 3.0), "and back with it"); tell("lit")
	await hear("off"); check(await until(func() -> bool: return g.floats.loose(), 3.0) and _lit_up(), "off by its switch, with the lamps still lit")
	# One plant, four hands.
	await hear("out with it"); await put(at(Vector3(0.0, 0.5, 0.4))); await idle(0.3); var p: MillItem = g.things[n]; print("  the plant is at ", p.position - MillTender.AT, ", held by it: ", g.net.hands.item == n); await go(p.position + Vector3(0, 0.4, 0), KEY_W, func() -> bool: return g.camera.position.distance_to(p.position) < 1.9, 6.0); await face(p.to_global(p.center_of_mass))
	for k in 5:
		if g.look.get("item", -1) == n: break
		print("  in the way: ", g.look.get("item", -1), " ", g.sim.items.get(g.look.get("item", -1), {}).get("kind", "")); await put(p.position + Vector3([0.9, -0.9, 0.0, 0.7, -0.7][k], 0.7, 1.2)); await face(p.to_global(p.center_of_mass))
	await click(); await idle(0.4); check(g.net.both(n), "both have hold of it: %s %s" % [g.carrying, g.net.hands.item]); _still("both"); tell("both"); await hear("sees both")
	var lay := p.position; await go(at(Vector3(0.0, 1.3, 3.4)), KEY_W, func() -> bool: return p.position.distance_to(lay) > 1.2, 6.0); await idle(1.2); check(p.position.distance_to(lay) > 0.8, "it goes where this one goes: %.2f m" % p.position.distance_to(lay)); tell("moved", var_to_str(p.position)); await hear("lets go"); await idle(0.4); check(g.carrying == n and g.net.hands.item != n, "and is this one's alone"); await click(); await idle(0.3); check(s.fit("dray", n) == "", "put back"); if not s.on.dray: s.lever("dray")
	await idle(4.0); tell("settled"); await _same("tender"); tell("end"); await hear("bye")

func _guest_6() -> void:
	await _aboard(); var n := plant(); var s := g.sim; await idle(0.4); check(g.floats.on > 50.0, "come to on the line, by the other: %.1f" % g.floats.on); tell("aboard"); await hear("seen"); await face(g.net.mate.at + Vector3(0, 1.0, 0)); await idle(0.4); _still("line"); key(KEY_SHIFT, true); check(await go(at(Vector3.ZERO), KEY_W, func() -> bool: return g.floats.on > 70.0, 9.0), "up it: " + rel()); key(KEY_SHIFT, false); await idle(0.4); tell("gone up")
	await put(at(Vector3(-4.6, 0.8, 1.9))); await idle(0.6); await _hold(5); check(g.winding == 5, "hands on her wheel: %s" % [g.look]); tell("winds"); await hear("open", 40.0); await _drop(); check(await until(func() -> bool: return s.tender.hatch >= 0.999, 2.0), "open here too: %.3f" % s.tender.hatch)
	await hear("stands"); await put(at(Vector3(0.0, 0.05, -6.5))); await idle(0.8); await face(g.things[n].to_global(Vector3(0, 0.5, 0))); await click(); check(await until(func() -> bool: return not _lit_up() and g.carrying == n, 3.0), "drawn, once the ship has said so"); tell("drawn"); await idle(0.6); check(g.floats.loose(), "nothing falls"); _still("dark"); await hear("dark"); await face(MillMap.place("dray", Vector3(0.0, 0.5, 0.2))); await idle(0.4); check(word("Fit"), "it can go back: %s %s" % [g.look, g.hud.keys]); await tap(KEY_E); check(await until(func() -> bool: return _lit_up(), 3.0), "and does"); tell("back"); await hear("lit")
	await idle(0.8); await face(MillMap.place("dray", Vector3(0.72, 0.95, 0.12))); check(word("Off"), "its switch: %s %s" % [g.look, g.hud.keys]); await tap(KEY_E); check(await until(func() -> bool: return not s.on.dray and g.floats.loose(), 3.0), "off"); tell("off"); await idle(1.0)
	await face(g.things[n].to_global(Vector3(0, 0.45, 0.2))); await click(); check(await until(func() -> bool: return g.carrying == n and not _lit_up(), 3.0), "out it comes again"); check(await go(at(Vector3(0.0, 1.2, -2.0)), KEY_W, func() -> bool: return g.body.position.z > MillTender.AT.z - 4.4, 16.0), "and through the door with it: " + rel()); await idle(0.5); tell("out with it"); await hear("both"); await idle(0.3); check(g.net.both(n) and g.things[n].freeze, "both have it here too"); _still("both"); tell("sees both")
	var to: Vector3 = str_to_var(await hear("moved")); await idle(0.4); check((g.things[n] as MillItem).position.distance_to(to) < 0.6, "it went where the other took it: %.2f m off" % (g.things[n] as MillItem).position.distance_to(to)); if g.carrying == n: await click()
	await idle(0.3); tell("lets go"); await hear("settled"); await _same("tender"); await hear("end"); tell("bye")


# --- 7: the line that is carried, with two: one flies wide on it and the other stops them and winds them home; then across, for both ---

func _wide() -> float: return g.floats.middle().distance_to(MillReel.EYE)
func _skin() -> Vector3: var d := (g.rock.ground.position - MillReel.EYE).normalized(); return MillReel.EYE + d * g.rock.body.raycast(MillReel.EYE - g.rock.ground.position, d, 200.0)

func _host_7() -> void:
	var r: MillReel; await put(Vector3(25.3, 0.05, 68.0)); await _open(); r = g.sim.reel; await hear("off"); check(r.by == 1, "the other has the end of it: %d" % r.by); check(g.sim.leaves() != "", "and the ship stays")
	check(await until(func() -> bool: return r.hand.distance_to(MillReel.EYE) > 12.0, 10.0), "it is going out: %.1f m" % r.hand.distance_to(MillReel.EYE)); await face(MillReel.GRIP); await idle(0.3); check(_words() == [["LMB", "Brake"], ["E", "Haul"]], "two words at the reel: %s" % [g.hud.keys]); await click(); check(r.minds == MillReel.HOLDS, "held"); await idle(2.5); var far := r.hand.distance_to(MillReel.EYE); await idle(1.5); check(absf(r.hand.distance_to(MillReel.EYE) - far) < 0.5, "they are stopped, %.1f m out" % far); check(_words() == [["LMB", "Free"], ["E", "Haul"]], "and other words now: %s" % [g.hud.keys]); await face(g.net.mate.at); await idle(0.3); _still("held"); tell("held", str(far)); await hear("sees it")
	await face(MillReel.GRIP); await tap(KEY_E); check(r.minds == MillReel.HAULS, "winding"); check(["E", "Stop"] in g.hud.keys, "that can be stopped: %s" % [g.hud.keys]); check(await until(func() -> bool: return r.hand.distance_to(MillReel.EYE) < 4.5, 40.0), "home they come: %.1f m" % r.hand.distance_to(MillReel.EYE)); tell("home"); await hear("untied"); await idle(0.4); check(r.by == -1 and r.minds == MillReel.RUNS_OUT, "nobody has it and nobody minds it"); check(await until(func() -> bool: return r.is_home(), 8.0), "and it is back")
	# This one takes it over, and makes it fast; the other comes across by it, and calls it in from the ship.
	await face(MillReel.GRIP); await click(); check(g.floats.tied(), "in this one's hand"); tell("mine"); await hear("not theirs"); var p := _skin(); await put(p + (MillReel.EYE - p).normalized() * 1.6 - Vector3(0, MillGame.EYE, 0)); await idle(0.6); await face(p); await idle(0.3); check(["E", "Fasten"] in g.hud.keys, "at the rock with it: %s %s" % [g.look.get("what", ""), g.hud.keys]); await tap(KEY_E); check(r.fast, "made fast"); tell("fast", var_to_str(r.end)); await hear("comes"); await idle(0.4); var m := g.net.mate; check(r.span(Vector3.ZERO).at(r.span(Vector3.ZERO).nearest(m.waist())).distance_to(m.waist()) < 1.2, "the other comes along it: %s" % m.at); await face(m.at); await idle(0.4); _still("comes")
	await hear("back"); check(await until(func() -> bool: return not r.fast, 4.0), "called in from the ship"); check(await until(func() -> bool: return r.is_home(), 20.0), "it runs home"); await _same("reel"); tell("end"); await hear("bye")

func _guest_7() -> void:
	await _aboard(); var r := g.sim.reel; var t := 0.0
	# From here the end is out of reach: asking for it does nothing.
	await put(Vector3(25.3, 0.05, 90.0)); await idle(0.8); g.ask("reel_take", []); await idle(0.1); check(await until(func() -> bool: return g.sim.reel.by == -1, 5.0), "not from over there: %d" % g.sim.reel.by)
	await put(Vector3(25.3, 0.05, 67.4)); await idle(0.8); await face(MillReel.GRIP); check(["LMB", "Take"] in g.hud.keys, "the reel: %s" % [g.hud.keys]); await click(); check(await until(func() -> bool: return g.sim.reel.by == 1 and g.floats.tied(), 3.0), "its end is in hand, once the ship has said so")
	g.ask("reel_mind", [MillReel.HAULS]); await idle(0.6); check(g.sim.reel.minds == MillReel.RUNS_OUT, "nobody winds themselves in")
	await put(MillReel.EYE + Vector3(1.5, -0.4, 0)); g.floats.take(MillReel.JIB.last() - 0.1, MillReel.JIB); await frames(20); await face(MillReel.EYE + Vector3(40, 50, 30)); await tap(KEY_SPACE); await idle(0.4); check(g.floats.loose() and g.floats.on < 0.0 and g.body.velocity.length() > 2.5, "off, and wide of everything: %.1f" % g.body.velocity.length()); tell("off")
	var far := float(await hear("held")); await idle(0.4); check(g.body.velocity.length() < 0.5, "brought up short: %.2f" % g.body.velocity.length()); check(absf(_wide() - far) < 1.0, "where the other sees it: %.1f m and %.1f" % [_wide(), far]); await face(MillReel.EYE); await idle(0.3); _still("held"); tell("sees it"); t = g.sim.time; await hear("home"); await idle(0.3); print("  wound in from %.1f m in %.1f s" % [far, g.sim.time - t]); check(_wide() < 5.0, "home: %.1f m" % _wide()); await idle(3.0); check(_wide() > 0.8 and g.body.velocity.length() < 0.3, "and not into the jib: %.1f m, %.2f" % [_wide(), g.body.velocity.length()])
	await face(MillReel.JIB.at(MillReel.JIB.last() - 0.3)); check(["LMB", "Hold"] in g.hud.keys, "the jib is in reach: %s" % [g.hud.keys]); await click(); check(g.floats.on >= 0.0, "and held")
	await tap(KEY_F); check(await until(func() -> bool: return g.sim.reel.by == -1 and not g.floats.tied(), 3.0), "untied"); tell("untied"); await hear("mine"); await put(Vector3(25.3, 0.05, 67.0)); check(await until(func() -> bool: return g.sim.reel.by == 0, 3.0), "the other has it"); g.ask("reel_free", []); g.ask("reel_fast", [_skin()]); await idle(1.0); check(g.sim.reel.by == 0 and not g.sim.reel.fast, "and it is not this one's to let go, nor to fasten"); tell("not theirs")
	var end: Vector3 = str_to_var(await hear("fast")); check(await until(func() -> bool: return g.sim.reel.fast, 3.0) and g.sim.reel.end.distance_to(end) < 0.1, "fast to the same place here: %.2f m off" % g.sim.reel.end.distance_to(end)); var l := g.sim.reel.span(Vector3.ZERO); await put(l.at(l.long - 16.0) - Vector3(0, MillGame.EYE, 0)); g.floats.take(l.long - 16.0, l); await frames(20); await face(end); key(KEY_SHIFT, true); check(await go(end, KEY_W, func() -> bool: return g.floats.on > l.long - 9.0, 12.0), "along it by hand: %.1f" % g.floats.on); key(KEY_SHIFT, false); await idle(0.4); _still("along"); tell("comes"); await idle(1.5)
	await put(Vector3(25.3, 0.05, 68.0)); await idle(0.8); await face(MillReel.GRIP); check(["E", "Call in"] in g.hud.keys, "it can be called in from here: %s" % [g.hud.keys]); await tap(KEY_E); check(await until(func() -> bool: return not g.sim.reel.fast, 3.0), "it lets go"); tell("back"); check(await until(func() -> bool: return g.sim.reel.is_home(), 20.0), "and is home here too"); await _same("reel"); await hear("end"); tell("bye")

# --- 8: a boat on a rock, with two: each cuts a leg, she goes for both, and is left behind for both --------------------------------

func _by_foot() -> void: var k := g.sim.belt.here; boat = g.rock.lies(k) * MillPick.spot(k, g.sim.picks.deals)

func _host_8() -> void:
	var s := g.sim; s.flags.ground = true; await _open(); await hear("aboard"); var k := which("foot"); check(g.boats._on.size() == 3, "three of them to be seen"); check(g.rock.go(k) == "", "the ship goes to one"); s.belt.went = 0.97; check(await until(func() -> bool: return not s.belt.going(), 20.0), "and is there"); await frames(6); _by_foot(); check(steel() != null and steel().held, "a boat, held")
	s.reel.by = 0; s.reel.hand = on_boat(Vector3.ZERO); s.reel_fast(on_boat(Vector3(0, 0.1, 1.0))); tell("there"); await hear("sees her"); await by_leg(leg(1.0)); await idle(0.4); var b := steel(); var id := b.id; key(KEY_Q, true); check(await until(func() -> bool: return steel() != null and steel().id != id, 14.0), "one leg cut"); key(KEY_Q, false); await frames(4); check(steel().held, "she holds by the other"); tell("one")
	await hear("cuts"); await face(g.net.mate.at); _still("mate"); check(await until(func() -> bool: return steel() != null and not steel().freeze, 30.0), "the other cuts the last"); await idle(3.0); b = steel(); check(b.linear_velocity.length() > 0.04, "and she goes: %.2f" % b.linear_velocity.length()); tell("goes"); await aim(b.position); _still("goes"); await hear("saw")
	# How they are got out of the cab is told in pick_play: here they lie beside her.
	var n: int = g.things.values().filter(func(i: MillItem) -> bool: return i.kind == "Cores" and s.items[i.id].of == k)[0].id; var c: MillItem = g.things[n]; c.loose(); c.position = steel().position + Vector3(0, 0, 7.0); c.linear_velocity = Vector3.ZERO; c.angular_velocity = Vector3.ZERO; await idle(0.6); tell("beside", var_to_str(c.position)); await hear("has them"); check(await real(func() -> bool: return g.net.hands.item == n, 4.0), "it has the cores: %d" % g.net.hands.item)
	check(g.rock.go(0) != "", "the ship waits for them"); tell("home"); await put(Vector3(24.4, 0.05, 60.0)); await hear("on deck"); g.things[n].position = Vector3(24.4, 0.8, 58.0); g.things[n].linear_velocity = Vector3.ZERO; s.reel.let_go(s.reel.end); check(await until(func() -> bool: return s.reel.is_home(), 25.0), "the line is in"); await idle(0.5); check(g.rock.go(0) == "", "and the ship goes: " + s.leaves()); await idle(1.0); check(steel() == null and g.boats._on.has(k), "she is left behind"); tell("gone"); await _same("pick"); await hear("bye")

func _guest_8() -> void:
	await _aboard(); var s := g.sim; await idle(0.6); check(g.boats._on.size() == 3, "three of them to be seen here too: %d" % g.boats._on.size()); var k := which("foot"); tell("aboard"); await hear("there"); check(await until(func() -> bool: return s.belt.here == k and not s.belt.going() and steel() != null, 6.0), "the ship has come to it: at %d bound %d of %d, %s" % [s.belt.here, s.belt.bound, k, steel()]); await idle(0.6); _by_foot()
	check(steel() != null and steel().held and not g.boats._on.has(k), "a boat here too, and one of her"); tell("sees her"); await hear("one"); await idle(0.6); await by_leg(leg(-1.0)); await idle(0.4); tell("cuts"); var b := steel(); var id := b.id; key(KEY_Q, true); await until(func() -> bool: return steel() != null and steel().id != id, 14.0); key(KEY_Q, false); check(steel().id != id, "this one cuts the last: " + how())
	await hear("goes"); b = steel(); var was := b.position; await idle(3.0); check(b.position.distance_to(was) > 0.2, "she goes here too: %.2f m" % b.position.distance_to(was)); await aim(b.position); _still("goes"); tell("saw")
	var n: int = g.things.values().filter(func(i: MillItem) -> bool: return i.kind == "Cores" and s.items[i.id].of == k)[0].id; var c: MillItem = g.things[n]; var at: Vector3 = str_to_var(await hear("beside")); await real(func() -> bool: return c.position.distance_to(at) < 0.5, 4.0)
	# They drift, and nobody hangs out there untied for long before the ship fetches them: up to them again until they are in front of it.
	for tries in 6: if g.look.get("item", -1) != n: g.floats.jets.leave(); g.floats._idle = 0.0; await put(c.position + Vector3(0, -0.6, 1.4)); await frames(4); await aim(c.position); await frames(4)
	print("  cores: ", g.look.get("item", -1) == n, " ", how()); if g.look.get("item", -1) != n: g.grab(n); g.latch()
	else: await click()
	check(await until(func() -> bool: return g.carrying == n, 3.0), "the cores in hand"); await idle(0.6); tell("has them"); await hear("home"); await put(Vector3(24.4, 0.05, 62.0)); await idle(0.6); tell("on deck"); await hear("gone", 40.0); await idle(0.6); check(steel() == null and g.boats._on.has(k), "left behind here too"); check(g.things.has(n), "but not the cores"); await _same("pick"); tell("bye")

# --- 9: a sleep for two: both must lie down, days go by for both, and one who gets up wakes the other --------------------------------

func _stall(k: int) -> void: await put(MillSleep.STALLS[k] + Vector3(0.3, 0.05, 2.3)); await idle(0.6); await face(MillSleep.STALLS[k] + Vector3(0, 1.05, 0.2)); check(g.look.get("what", "") == "stall", "a stall"); await tap(KEY_E)

func _host_9() -> void:
	var s := g.sim; _running(); await idle(1.0); join("post2", "hall"); s.fitted["hall"] = true; s.lever("hall"); s.flags.hauler = true; g.hauler.awake = true; join("post1", "grinder"); s.lever("grinder"); await idle(1.0); check(s.working("hall") and s.bus(), "a hall at work"); await _open(); await hear("from afar"); check(s.sleep.lies[1] < 0, "nobody lies down from across the hall")
	await _stall(0); await tap(KEY_E); await idle(0.5); check(g.dream.lying() and not s.sleep.asleep, "one waits for the other"); check(g.hud.lines.any(func(l: Dictionary) -> bool: return l.text.contains("still up")), "and is told so"); tell("waits"); await hear("ready"); check(s.sleep.span == 1 and not s.sleep.willing[0], "the other would sleep longer: this one is asked again"); var t := s.time; await tap(KEY_E); check(await real(func() -> bool: return s.sleep.asleep, 30.0), "both would, and it begins"); check(await real(func() -> bool: return not s.sleep.asleep, 60.0), "awake"); check(absf((s.time - t) / 86400.0 - 3.0) < 0.1, "three days: %.2f" % ((s.time - t) / 86400.0)); check(s.sleep.cleared > 0, "H-4 cleared %d" % s.sleep.cleared); await idle(1.0); await face(g.net.mate.at + Vector3(0, 1.2, 0)); _still("beside"); await _same("slept"); await hear("seen")
	# Again, and this time the other gets up.
	await tap(KEY_E); check(await real(func() -> bool: return s.sleep.asleep, 30.0), "again"); check(await real(func() -> bool: return not s.sleep.asleep, 40.0), "woken"); check(s.sleep.gone < 2.9 and g.dream.lying(), "by the other, after %.2f days" % s.sleep.gone); await idle(1.0); check(g.dream.shut == 0.0, "eyes open"); await tap(KEY_SPACE); await idle(0.4); check(not g.dream.lying(), "up"); await _same("up"); tell("end"); await hear("bye")

func _guest_9() -> void:
	await _aboard(); var s := g.sim; await put(Vector3(0, 0.05, 80.0)); await idle(0.8); g.ask("lie", [1]); await idle(1.0); check(not g.dream.lying(), "not from here"); tell("from afar"); await hear("waits"); await _stall(1); check(g.dream.lying(), "in the other one"); await idle(0.6); check(s.sleep.lies == ([0, 1] as Array[int]), "both lie: %s" % [s.sleep.lies])
	await tap(KEY_W); await idle(0.5); check(s.sleep.span == 1, "three days"); tell("longer"); await tap(KEY_E); await idle(0.4); check(not s.sleep.asleep, "not before the other says so again"); tell("ready"); check(await real(func() -> bool: return s.sleep.asleep, 30.0), "asleep"); var shut := false; var opened := 0; var t := Time.get_ticks_msec()
	while s.sleep.asleep and Time.get_ticks_msec() - t < 60000:
		await process_frame; if g.dream.shut > 0.95: shut = true
		elif g.dream.shut < 0.05 and shut: shut = false; opened += 1; _still("day%d" % opened)
	check(opened >= 2, "eyes open between: %d" % opened); await idle(1.2); check(g.hud.title == "THREE DAYS", g.hud.title); check(g.dream.shut == 0.0, "and now"); await _same("slept"); tell("seen"); await tap(KEY_E); check(await real(func() -> bool: return s.sleep.asleep, 30.0), "again"); check(await real(func() -> bool: return g.dream.shut < 0.05 and s.sleep.gone > 0.5, 30.0), "a day on"); await tap(KEY_SPACE); check(not g.dream.lying(), "up"); check(await real(func() -> bool: return not s.sleep.asleep and g.dream.shut == 0.0, 6.0), "and awake"); await _same("up"); await hear("end"); tell("bye")


# --- 10: the wheels under the garden, by two ------------------------------------------------------------------------
func _host_10() -> void:
	var s := g.sim; _running(); await idle(1.0)
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	for n: int in s.items: if s.items[n].where == "world" and MillWheels.within(s.items[n].at): s.items[n].at = Vector3(3.6 + (n % 6) * 0.6, -8.4, 152.6); g.things[n].position = s.items[n].at
	s.flags.open = true; s.open = 1.0; s.flags.commons = true; join("cradle", "bearings"); join("post4", "commons"); join("commons", "cradle"); await idle(0.5); check(s.lever("bearings") == "" and s.bus(), "the mill turns, and the bearings are fed"); await _open(); check(await real(func() -> bool: return s.wheels.hatch >= 1.0, 40.0), "the other winds the floor back"); check(g.deep._leaf.position.x < 5.6, "and it goes")
	tell("open"); await put(Vector3(3.3, -8.95, 137.2)); await _turn_it(7, func() -> bool: return s.wheels.loose[0] >= 1.0); await hear("second"); check(s.wheels.loose[1] >= 1.0, "one each"); await _turn_it(9, func() -> bool: return s.wheels.loose[2] >= 1.0, Vector3(3.3, -8.95, 149.4)); tell("drawn"); check(await real(func() -> bool: return s.on.wheels, 40.0), "the other throws the switch"); await idle(4.0); check(s.wheels.held[0] > 0.0, "they turn"); tell("turning"); await hear("seen"); await _same("wheels")
	check(await real(func() -> bool: return not s.on.bearings, 30.0), "somebody turned the bearings off"); check(await real(func() -> bool: return not s.on.wheels, 5.0), "and the switch lets go"); tell("sunk"); await hear("bye")


func _turn_it(k: int, what: Callable, from := Vector3.INF) -> void:
	if from != Vector3.INF: await put(from)
	# The other may say a thing is done a moment before the news of it is here.
	var from_ := Time.get_ticks_msec(); check(await real(func() -> bool: return g.sim.lock.why(g.sim, k) == "", 6.0), "wheel %d can be wound: %s" % [k, g.sim.lock.why(g.sim, k)]); print("  the news took %d ms" % (Time.get_ticks_msec() - from_))
	await face(MillLock.grip(k)); check(g.look.get("wheel", -1) == k, "wheel %d in view" % k); key(KEY_E, true); check(await real(what, 20.0), "wound: %d" % k); key(KEY_E, false); await frames(3)


func _guest_10() -> void:
	await _aboard(); var s := g.sim; await put(Vector3(4.4, 0.05, 150.5)); await idle(0.8); await _turn_it(6, func() -> bool: return s.wheels.hatch >= 1.0); await hear("open"); _still("hatch"); await put(Vector3(7.7, 0.05, 154.0)); check(await walk([Vector3(7.7, 0, 153.0), Vector3(7.7, -4.5, 148.5), Vector3(7.6, -9, 143.0), Vector3(3.6, -9, 143.3)]), "down the stair, at %s" % g.body.position)
	await _turn_it(8, func() -> bool: return s.wheels.loose[1] >= 1.0); await face(g.net.mate.at + Vector3(0, 0.9, 0)); _still("mate"); tell("second"); await hear("drawn"); check(await walk([Vector3(3.9, -9, 140.5), Vector3(4.4, -9, 136.6)]), "to the switch"); await face(MillMap.place("wheels", Vector3(0, 1.5, 0.5))); await tap(KEY_E); check(await real(func() -> bool: return s.on.wheels, 10.0), "thrown"); await hear("turning")
	await idle(1.0); check(s.wheels.held[0] > 0.0 and s.wheels.taking(s) > 1.0, "seen to fill: %.1f kW, %.0f kJ" % [s.wheels.taking(s), s.wheels.kilojoules()]); check(s.wheels.up and g.view.hall._of("wheels").on, "and lit"); print("  sees ", (g.view.screens.wheels as Label3D).text.replace("\n", " | ")); await put(Vector3(3.4, -8.95, 141.0)); await face(Vector3(-2.6, -7.4, 138.0)); _still("turning"); tell("seen"); await _same("wheels")
	await put(Vector3(8.4, 0.05, 110.9)); await face(MillMap.place("bearings", Vector3(0.18, 1.02, 0.25))); check(g.look.get("machine", "") == "bearings", "the bearings' panel: %s" % [g.look.get("machine", "")]); await tap(KEY_E); await hear("sunk"); await idle(1.0); check(not s.on.wheels and not s.wheels.up, "and is told of it"); check(g.hud.lines.any(func(l: Dictionary) -> bool: return l.text.contains("stops")), "in so many words"); tell("bye")


# --- 11: the long fire, by two --------------------------------------------------------------------------------------
func _gallery(x: float, z: float) -> Vector3: return MillFire.AT + Vector3(x, 0.05, z)


func _link(k: int) -> void:
	await put(MillFire.hoop(k) + Vector3(4.0, 0.05, 0.5)); await face(g.gallery.grip(k)); check(g.look.get("link", -1) == k, "the link on hoop %d is seen: %s" % [k, g.look.get("what", "")]); await tap(KEY_E); check(await real(func() -> bool: return g.sim.fire.out[k], 5.0), "hoop %d is passed by" % k)


func _host_12() -> void:
	var s := g.sim; _running(); s.on.intake = true; s.on.lance = false; s.intake.hung.clear(); s.fitted["hall"] = true; await idle(1.0); s.voyage.here = "yards"; s.voyage.bound = "yards"; s.flags.yards = true; s.flags.sailed = true; await _open(); await hear("in"); check(s.intake.pull(s) > 0.5, "the throat pulls: %.2f" % s.intake.pull(s)); await put(Vector3(24.4, 0.05, 40.0)); tell("open")
	await hear("over"); check(await real(func() -> bool: return MillTurn.within(g.net.mate.at), 6.0), "who is there: %s" % (g.net.mate.at - MillTurn.STILL)); check(await real(func() -> bool: return g.yards._built and not g.yards.here(), 3.0), "it is solid here for the other's sake"); check(g.tom.visible, "and from here it still goes round"); _still("round")
	await hear("jaw"); check(s.pot.jaws[0] >= 1.0, "a jaw is cut: %s" % [s.pot.jaws]); s.pot.jaws[1] = 1.0; tell("free"); await hear("hooked"); check(await real(func() -> bool: return s.pot.hooked, 6.0), "and seen to be on, before the last is cut"); s.pot.saw(s, 2, 9.0); tell("loose"); await hear("low"); check(s.pot.where == MillPot.ROPE and s.pot.hook < MillPot.LOW + 1.0, "it hangs out under the house: %.1f" % s.pot.hook)
	check(await real(func() -> bool: return s.pot.where == MillPot.HOME, 200.0), "let go of, and caught by the ship: %s" % s.pot.where); tell("home"); await _same("pot"); await hear("back"); check(g.net.mate.at.x < 60.0, "the other is home, at %s" % g.net.mate.at); await hear("bye")


## Over there alone, with the other at the ship.
func _guest_12() -> void:
	await _aboard(); tell("in"); var s := g.sim; await hear("open"); check(s.voyage.here == "yards" and s.belt.middle(0).z > 1000.0, "she lies at the Yards here too"); await put(Vector3(24.4, 0.05, 36.0)); await face(MillTurn.PLACE); await idle(0.6); await tap(KEY_E); check(g.floats.over.on == MillOver.OUT, "over it goes"); check(await real(func() -> bool: return MillTurn.within(g.body.position), 80.0), "and is there"); await idle(1.0); tell("over")
	var ring := MillTurn.STILL + Vector3(3.8, MillPour.FLOOR + 0.05, 0.85); await put(MillTurn.STILL + Vector3(2.35, MillPour.FLOOR + 0.05, 3.4)); await idle(1.2); check(g.body.is_on_floor(), "in the furnace house, on its floor"); await face(MillTurn.STILL + MillPour._jaw_at(0)); key(KEY_Q, true); check(await real(func() -> bool: return s.pot.jaws[0] >= 1.0, 16.0), "a jaw is cut: %s" % [s.pot.jaws]); key(KEY_Q, false); tell("jaw"); await hear("free"); await idle(0.6)
	await put(ring); await idle(0.5); await face(MillPour.hook_at(s.pot)); check(g.look.get("what", "") == "hook", "the hook is seen: %s" % [g.look.get("what", "")]); await tap(KEY_E); check(await real(func() -> bool: return s.pot.hooked, 5.0), "and is on"); tell("hooked"); await hear("loose"); await put(MillTurn.STILL + Vector3(6.2, MillPour.FLOOR + 0.05, 2.9)); await idle(0.5); await _turn_it(12, func() -> bool: return s.pot.door >= 1.0)
	g.ask("winch", [0]); await idle(0.5); check(s.pot.run == 0.0, "not from here"); await put(MillTurn.STILL + Vector3(-2.2, MillPour.FLOOR + 0.05, -7.2)); await idle(0.5); await face(MillMap.place("winch", Vector3(0, 1.1, 0.25))); g.ask("winch", [0]); check(await real(func() -> bool: return s.pot.hook <= MillPot.LOW + 0.2, 60.0), "down it goes: %.1f" % s.pot.hook); tell("low")
	await put(MillTurn.STILL + Vector3(12.0, MillPour.FLOOR + 0.05, 2.0)); await idle(0.5); await face(MillPour.lever_at()); check(g.look.get("what", "") == "throw", "the lever is to hand: %s" % [g.look.get("what", "")]); check(await real(func() -> bool: var d := s.turn.due(MillPot.MOUTH, s.pot.down()); return d < 0.35 or d > s.turn.round_in() - 0.2, 120.0), "the ship comes round"); await tap(KEY_E); check(await real(func() -> bool: return s.pot.where != MillPot.ROPE, 3.0), "let go of"); await hear("home"); await idle(0.5); check(s.pot.where == MillPot.HOME, "and known to be home"); await _same("pot")
	await put(MillTurn.STILL + Vector3(-5.0, 0, 0)); await face(MillTurn.STILL + Vector3(-60, 0, 0)); await idle(0.5); await tap(KEY_E); check(g.floats.over.on == MillOver.HOME, "home again"); check(await real(func() -> bool: return g.floats.jets.brought == MillJets.NOT, 80.0), "and is there"); await idle(1.0); check(g.body.position.distance_to(g.floats.stood) < 3.0, "at %s" % g.body.position); tell("back"); await idle(1.0); tell("bye")


func _host_11() -> void:
	var s := g.sim; _running(); await idle(1.0)
	for n: int in s.items: if s.items[n].kind == MillTender.PLANT: s.items[n].where = MillTender.seat("cradle"); g._stand(n)
	for n: int in s.items: if s.items[n].where == "world" and MillWheels.within(s.items[n].at): s.items[n].at = Vector3(6.4, -8.4, 136.0 + (n % 6) * 0.6); g.things[n].position = s.items[n].at
	s.flags.open = true; s.open = 1.0; s.flags.commons = true; s.flags.under = true; s.wheels.hatch = 1.0; s.wheels.loose = [1.0, 1.0, 1.0]; join("cradle", "bearings"); join("post4", "commons"); join("commons", "cradle"); join("post6", "chill"); await idle(0.5)
	check(s.lever("bearings") == "" and s.lever("wheels") == "", "the wheels are on the bus"); check(await real(func() -> bool: return s.fire.door >= 1.0, 20.0), "and the way on stands open"); check(s.lever("chill") == "", "the pumps run"); await _open(); await hear("in"); tell("open")
	await _link(MillFire.BURNT); await hear("linked"); check(s.fire.out[MillFire.SPLIT], "the other did the second"); g.ask("link", [0]); await idle(0.5); check(not s.fire.out[0], "a third is refused")
	check(await real(func() -> bool: return s.fire.cover >= 1.0, 40.0), "the other winds the cover shut"); await _turn_it(11, func() -> bool: return s.fire.vent >= 1.0, _gallery(4.0, 30.1)); s.fire.air = 0.0; for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	for k in 3: s.wheels.held[k] = 1.0
	await put(_gallery(3.9, -2.4)); await face(_gallery(1.0, -12.0) + Vector3(0, 2.6, 0)); await idle(1.0); tell("ready"); check(await real(func() -> bool: return s.fire.lit, 40.0), "the other strikes it"); await idle(8.0); _still("lit"); check(g.gallery._glows[4].light_energy > MillGallery.GLOWS * 0.5 and s.net_of("post1").supply > 3999.0, "it burns, and feeds the ship"); tell("lit"); await _same("fire"); await hear("bye")


func _guest_11() -> void:
	await _aboard(); var s := g.sim; tell("in"); await hear("open"); await put(Vector3(4.1, -8.95, 149.6)); await idle(0.8); check(s.fire.door >= 1.0 and g.gallery._leaf.position.x < 2.0, "the door is open here too"); check(await walk([Vector3(4.1, -9, 155.4), _gallery(3.9, -30.0)]), "through, at %s" % g.body.position); g.ask("link", [MillFire.SPLIT]); await idle(0.8); check(not s.fire.out[MillFire.SPLIT], "not from here"); await _link(MillFire.SPLIT); tell("linked")
	await put(_gallery(3.3, -3.68)); await _turn_it(10, func() -> bool: return s.fire.cover >= 1.0); await idle(0.4); check(absf(g.gallery._lid.rotation.y) < 0.01, "the cover is seen to lie in the hole"); await put(_gallery(7.2, 0.7)); await hear("ready"); await idle(1.0); print("  sees ", (g.view.screens.strike as Label3D).text.replace("\n", " | ")); await face(MillMap.place("strike", MillGallery.HANGS)); check(g.look.get("machine", "") == "strike", "the desk is seen")
	await tap(KEY_E); check(await real(func() -> bool: return s.fire.lit, 10.0), "struck, by the second droid"); await put(_gallery(3.9, -1.0)); await face(g.net.mate.at + Vector3(0, 0.9, 0)); await idle(3.0); _still("catching"); await hear("lit"); check(g.gallery._glows[4].light_energy > MillGallery.GLOWS * 0.5, "it burns here too"); check(g.hud.title == "" or g.hud.title.contains("LONG FIRE"), g.hud.title); await _same("fire"); check(s.fire.out[MillFire.BURNT] and s.fire.out[MillFire.SPLIT] and s.fire.vent >= 1.0 and s.net_of("post1").supply > 3999.0, "and all the rest is as the first has it"); tell("bye")


# --- 13: the homes, by two -------------------------------------------------------------------------------------------
func _up(x: float, z: float, y := 0.05) -> Vector3: return MillHome.at(x, z, y)


func _host_13() -> void:
	var s := g.sim; var h := s.home; _running(); await idle(1.0); s.voyage.here = "yards"; s.voyage.bound = "yards"; s.flags.yards = true; s.flags.sailed = true; await _open(); await hear("in"); await put(MillTurn.STILL + Vector3(2.6, -7.0, 2.6)); tell("open")
	await hear("above"); await idle(1.0); var m: DroidModel = g.net.mate.walker; var way := MillTurn.other(g.net.mate.at) - m.global_position; check(m.global_basis.y.normalized().y < -0.9 and way.length() < 1.5, "the other hangs head down from here, %.2f m from where it says" % way.length()); await face(m.global_position); await idle(0.4); _still("above")
	await put(_up(2.9, -3.6)); await idle(1.0); check(g.yards._tops and g.body.is_on_floor(), "in the homes"); tell("up"); await hear("fed"); check(await real(func() -> bool: return s.working("stall") and not s.working("lamp"), 6.0), "the other has moved the line"); await put(_up(-6.6, -0.9)); await face(_up(-5.2, 1.7, 0.9)); h.charge = 0.92
	check(await real(func() -> bool: return h.awake, 12.0), "awake"); tell("awake"); await hear("cut", 80.0); check(h.cut >= 1.0, "the other cuts the door"); check(await real(func() -> bool: return h.bed >= 1.0, 40.0), "the bed is made"); tell("made"); check(await real(func() -> bool: return not h.carries.is_empty(), 60.0), "it takes its line out"); tell("takes"); check(await real(func() -> bool: return s.working("lamp"), 60.0), "and the lamp is lit"); tell("lit")
	await hear("board"); var n := -1; for id: int in s.items: if s.items[id].kind == MillHome.BOARD: n = id
	check(s.items[n].where != MillHome.HUNG, "the board is off its nail: %s, its hands %s, its eye %s" % [s.items[n].where, g.net.hands, g.net.mate.eye().origin - MillTurn.HEAD]); await _same("home"); await hear("bye")


func _guest_13() -> void:
	await _aboard(); var s := g.sim; tell("in"); await hear("open"); await put(MillTurn.HEAD + Vector3(2.0, -6.0, 2.0)); await idle(1.0); check(g.yards._tops, "on the homes' side"); tell("above"); await hear("up")
	await put(_up(4.55, 0.95)); await idle(0.6); check(s.working("lamp") and g.yards.homes._lamp.visible, "the lamp is lit here too"); var e: Array = s.in_port("lamp", 0); await face((g.ropes[e[0]] as MillRope).plugs[e[1]].position); await idle(0.4); await click(); check(await real(func() -> bool: return not s.working("lamp"), 4.0), "out it goes"); await walk([_up(3.9, 0.5), _up(2.8, 0.3), _up(2.6, -1.6), _up(-2.6, -1.6), _up(-3.4, 0.0), _up(-4.9, 0.55)]); await face(MillMap.port("stall", 0).origin); await idle(0.4); await click(); check(await real(func() -> bool: return s.working("stall"), 4.0), "it is fed"); tell("fed")
	await hear("awake"); check(await real(func() -> bool: return s.home.awake, 4.0), "awake here too"); await put(_up(11.5, 0.0)); await face(_up(12.4, 0.0, 1.2)); await idle(0.4); key(KEY_Q, true); check(await real(func() -> bool: return s.home.cut >= 1.0, 30.0), "cut, by the second droid"); key(KEY_Q, false); tell("cut"); check(await real(func() -> bool: return s.home.lock >= 1.0, 8.0), "and open")
	await walk([_up(12.4, 0.0), _up(15.6, 0.0)]); await face(_up(17.24, 0.0, 1.62)); await idle(0.4); g._press(); g._release(); check(await real(func() -> bool: return g.carrying >= 0 and s.items[g.carrying].kind == MillHome.BOARD, 5.0), "the board is in the hands"); await idle(1.5); check(g.carrying >= 0, "and stays there"); await hear("takes", 90.0); await put(_up(7.2, 3.2)); await face(s.home.stands() + Vector3(0, 0.8, 0)); await idle(0.6); var c: int = s.home.carries[0] if s.home.carries.size() == 2 else -1
	check(c >= 0 and (g.ropes[c] as MillRope).plugs[s.home.carries[1]].position.distance_to(s.home.hand()) < 0.8, "its line is seen in its hand"); _still("brings"); await hear("lit", 90.0); check(await real(func() -> bool: return s.working("lamp"), 4.0), "lit here too"); tell("board"); await _same("home"); await idle(0.5); tell("bye")


# --- 14: the cold pot, by two ------------------------------------------------------------------------------------------
func _host_14() -> void:
	# What lives aboard keeps to itself, or it may be stealing a cutter while the two ships are laid side by side.
	var s := g.sim; _running(); s.flags.gap = true; g.dread.wait = 9999.0; await idle(1.0); s.pot.where = MillPot.HOME; s.fire.lit = true; for k in MillFire.HOOPS: s.fire.cold[k] = 1.0
	s.on.strike = true; s.store.metal = 30; s._solve(); await _open(); await hear("in"); var n := s.add("JunkPipe", Vector3(24.6, 0.4, 54.0)); g._embody(n); await put(Vector3(23.7, 0.05, 58.4)); await idle(1.0); check(s.heart.strong, "the fire is behind it"); tell("open", str(n))
	await hear("holds"); check(g.net.hands.item == n and s.items[n].where != MillHeart.ID and s.heart.lifts.is_empty(), "what the other holds over the plate is left to them"); check(MillHeart.LAID.has_point((g.things[n] as MillItem).position), "and it is over it: %s" % (g.things[n] as MillItem).position); tell("held")
	check(await real(func() -> bool: return s.items[n].where == MillHeart.ID, 20.0), "let go of, it is taken"); check(await real(func() -> bool: return s.heart.casting == "tube", 240.0), "the other asks for a strut: %s" % s.heart.casting); check(await real(func() -> bool: return s.heart.in_bed(s) >= 0, 90.0), "poured"); await idle(1.0); tell("poured"); await hear("out"); check(await real(func() -> bool: return s.heart.in_bed(s) < 0 and s.heart.wants(s) == "", 5.0), "and the bed is free: %s" % s.heart.wants(s)); await _same("cast"); await hear("bye")


func _guest_14() -> void:
	await _aboard(); var s := g.sim; tell("in"); var n := int(await hear("open")); if not await real(func() -> bool: return g.things.has(n), 60.0): check(false, "it never came"); return
	check(true, "it is there"); s = g.sim; await put(Vector3(23.6, 0.05, 55.0)); await idle(0.5); await face((g.things[n] as MillItem).to_global((g.things[n] as MillItem).center_of_mass)); await idle(0.3); await click(); check(await real(func() -> bool: return g.carrying == n, 4.0), "in the hands: %s" % [g.look]); await walk([Vector3(24.75, 0.05, 54.9)]); await idle(0.4); await face(Vector3(27.0, 0.9, 54.9)); await idle(2.5); check(g.carrying == n, "and stays there"); _still("holds"); tell("holds")
	await hear("held"); await click(); check(await real(func() -> bool: return s.items[n].where != "world", 20.0), "the ship takes it"); _still("takes"); check(await real(func() -> bool: return s.heart.melts <= 0.0 and s.heart.lifts.is_empty(), 60.0), "melted")
	await put(Vector3(23.7, 0.05, 58.4)); await face(MillMap.place("heart", Vector3(0, 1.42, 0.2))); await idle(0.4); await tap(KEY_E); await idle(0.4); check(g.hud.list.size() == MillHeart.CASTS.size() and g.hud.list[0].has("cast"), "what for: %d" % g.hud.list.size()); g._make(2); check(await real(func() -> bool: return s.heart.casting == "tube", 4.0), "a strut"); _still("casts"); await hear("poured", 100.0); var made := s.heart.in_bed(s); check(made >= 0 and g.things.has(made), "it is seen in the bed")
	await put(Vector3(25.3, 0.05, 61.0)); await face((g.things[made] as MillItem).global_position); await idle(0.4); check(g.look.get("item", -1) == made, "and to hand: %s" % [g.look.get("what", "")]); g._press(); await idle(0.6); check(g.carrying == made, "taken hold of: %d of %d" % [g.carrying, made]); await face(Vector3(26.6, 1.7, 61.0)); await idle(0.8); key(KEY_S, true); for k in 5: await idle(0.5); print("   haul %d %s %s" % [g.carrying, (g.things[made] as MillItem).position - MillHeart.BED, g.body.position]); _still("hauls%d" % k)
	key(KEY_S, false); g._release(); await idle(1.0); _still("out"); tell("out"); await _same("cast"); await idle(0.5); tell("bye")


# --- 15: aboard the Kettle, by two -------------------------------------------------------------------------------------
func _pot(x: float, y: float, z: float) -> Vector3: return MillKettle.AT + Vector3(x, y, z)


func _host_15() -> void:
	var s := g.sim; g.dread.wait = 9999.0; s.kettle.leaf[0] = 1.0; s.kettle.idle[0] = -9999.0; s.kettle.ice.faces[MillKettle.DOOR].white = 1.0; await put(_pot(-0.4, 0.05, -8.0)); await _open(); await hear("in"); var c: MillChill = s.bodies[1].chill
	await face(_pot(0.2, 1.0, -2.5)); await idle(1.0); check(s.bodies[0].chill.warm < MillChill.FULL and c.warm < MillChill.FULL, "both cool: %.1f and %.1f" % [s.bodies[0].chill.warm, c.warm]); _still("bare"); s.bodies[0].worn.append(MillMap.COAT); g._dress(); c.warm = 250.0; tell("cold"); await hear("drags")
	c.warm = MillChill.SEIZES + 0.05; check(await real(func() -> bool: return g.net.mate.at.distance_to(MillKettleRoom.WAKES) < 0.6, 10.0), "the other stops, and is wound back to the sill: %s" % (g.net.mate.at - MillKettle.AT)); check(g.body.position.distance_to(_pot(-0.4, 0.05, -8.0)) < 0.5, "and nobody else is: %s" % (g.body.position - MillKettle.AT))
	var n := s.add(MillMap.COAT, _pot(0.1, 0.4, 0.55)); g._embody(n); tell("coat", str(n)); await hear("wears"); check(MillMap.COAT in s.bodies[1].worn and s.items[n].where == "gone", "the other has a coat on"); check(await real(func() -> bool: return g.net.mate._coated, 3.0), "and is seen in it")
	await hear("near"); await idle(0.6); _still("coated"); var had := s.kettle.ice.faces[MillKettle.DOOR].ice; tell("chip"); await hear("chipped", 90.0); var left := s.kettle.ice.faces[MillKettle.DOOR].ice; check(left < had - 0.2, "the other chips at the door: %.2f kg of %.2f" % [left, had])
	check(await real(func() -> bool: return s.kettle.leaf[1] > 0.95, 40.0), "and winds it aside: %.2f" % s.kettle.leaf[1]); _still("open"); var one := MillSteel.part("slug", 0.42); one.ours = true; one.hot = MillSteel.POURED; var m := s.add_steel(MillSteel.whole([one]), _pot(-0.4, 0.6, -6.5)); g._embody(m); await idle(4.0); tell("slug", "%d %.0f" % [m, MillSteel.hottest(s.items[m].steel)])
	await hear("seen"); check(s.bodies[1].chill.warm > 262.0, "and the other is warming: %.0f" % s.bodies[1].chill.warm); await _same("kettle"); await put(MillKettle.AT + MillKettle.PORCH + Vector3(0.0, 0.1, 0.0)); await face(_pot(3.2, 1.3, 1.0)); await idle(1.0); tell("porch"); await hear("bye")


func _guest_15() -> void:
	await _aboard(); var s := g.sim; await put(_pot(0.3, 0.05, -2.5)); await face(_pot(-0.4, 1.0, -8.0)); tell("in"); await hear("cold"); check(await real(func() -> bool: return g.hud.frost > 0.3, 8.0), "ice on its eye: %.2f" % g.hud.frost); check(s.chill.pace() < 1.0, "and its joints drag: %.2f" % s.chill.pace()); check(g.net.mate._coated, "the other shines"); _still("ice"); tell("drags")
	check(await real(func() -> bool: return g.body.position.distance_to(MillKettleRoom.WAKES) < 0.5, 12.0), "it stops, and comes to on the sill: %s" % (g.body.position - MillKettle.AT)); var n := int(await hear("coat")); check(await real(func() -> bool: return g.things.has(n), 5.0), "a coat"); await put(_pot(0.1, 0.05, 1.7)); await face((g.things[n] as MillItem).global_position); await idle(0.8); check(g.look.get("item", -1) == n, "seen"); await tap(KEY_E)
	check(await real(func() -> bool: return s.wears(MillMap.COAT), 4.0), "and put on"); await idle(1.0); tell("wears"); await put(_pot(-0.1, 0.05, -10.6)); await face(_pot(-0.1, 1.2, -12)); await idle(0.6); tell("near"); await hear("chip"); await face(_pot(0.0, 1.2, -12)); key(KEY_Q, true); check(await real(func() -> bool: return not s.kettle.shut(MillKettle.DOOR), 80.0), "the door is chipped free: %.2f" % s.kettle.over(MillKettle.DOOR)); _still("chips"); key(KEY_Q, false); tell("chipped")
	await put(_pot(-0.75, 0.05, -10.4)); await face(MillLock.grip(16)); await idle(0.4); check(g.look.get("wheel", -1) == 16, "its wheel: %s" % [g.look.get("what", "")]); key(KEY_E, true); check(await real(func() -> bool: return s.kettle.leaf[1] >= 0.95, 20.0), "wound aside"); key(KEY_E, false); _still("wound"); var told := (await hear("slug")).split(" "); n = int(told[0]); check(await real(func() -> bool: return s.items.has(n) and g.things.has(n), 5.0), "a slug")
	check(absf(MillSteel.hottest(s.items[n].steel) - float(told[1])) < 80.0, "as hot as the other says: %.0f of %s" % [MillSteel.hottest(s.items[n].steel), told[1]]); await put(_pot(0.4, 0.05, -5.2)); await face((g.things[n] as MillItem).global_position); await idle(1.0); _still("slug"); await idle(4.0); tell("seen"); await _same("kettle"); check(g.net.mate._left_of_it == 1.0, "in here its lamp is as it was: %.2f" % g.net.mate._left_of_it); await hear("porch"); await put(MillKettle.AT + MillKettle.PORCH + Vector3(0.0, 0.1, 0.0)); check(await real(func() -> bool: return g.net.mate.lamp.light_energy < MillMate.LAMP * 0.3, 8.0), "and out in the sun next to nothing: %.2f" % g.net.mate.lamp.light_energy); await idle(0.5); tell("bye")


# --- 16: her after half, by two ----------------------------------------------------------------------------------------
const LANE := MillLongWay.MID


## What both must agree on, and how closely: what is drawn from it is the same to the eye.
func _hers() -> Dictionary:
	var k := g.sim.kettle; return {"ways": k.aft.ways, "gate": k.aft.gate, "leaves": k.aft.leaves, "blocks": k.floe.left(), "free": k.fellow.free, "at": k.fellow.x, "ice": range(k.ice.faces.size()).map(func(n: int) -> float: return k.ice.faces[n].ice)}
func _hers_same(name: String) -> void:
	await idle(1.5); var d := _hers(); if _host: tell(name, var_to_str(d)); return
	var o: Dictionary = str_to_var(await hear(name)); var out: Array = []
	for part in ["ways", "blocks", "free"]: if d[part] != o[part]: out.append([part, d[part], o[part]])
	if absf(d.gate - o.gate) > 0.02: out.append(["gate", d.gate, o.gate])
	if absf(d.at - o.at) > 0.6: out.append(["at", d.at, o.at])
	for n in 8: if absf(d.leaves[n] - o.leaves[n]) > 0.02: out.append(["leaf", n, d.leaves[n], o.leaves[n]])
	for n: int in d.ice.size(): if absf(d.ice[n] - o.ice[n]) > maxf(0.5, o.ice[n] * 0.01): out.append(["ice", n, d.ice[n], o.ice[n]])
	check(out.is_empty(), "%s: both have the same Kettle %s" % [name, out])


func _host_16() -> void:
	var s := g.sim; var k := s.kettle; g.dread.wait = 9999.0; for b in s.bodies: if not MillMap.COAT in b.worn: b.worn.append(MillMap.COAT)
	g._dress(); k.leaf[0] = 1.0; k.leaf[1] = 1.0; await put(_pot(10.6, 0.05, LANE + 0.7)); await _open(); if not MillMap.COAT in s.bodies[1].worn: s.bodies[1].worn.append(MillMap.COAT)
	await hear("cuts"); await face(_pot(13.0, 1.0, LANE - 0.3)); await idle(1.0); _still("cuts"); var had := k.floe.left(); check(await real(func() -> bool: return k.floe.left() < had, 40.0), "the other cuts a block out"); await hear("cut")
	for x in 7: for y in 3: for z in [1, 2]: k.floe.full[MillFloe.number(Vector3i(x, y, z))] = 0
	k.floe.turns += 1; check(await real(func() -> bool: return k.fellow.free, 5.0), "the one in the ice is free"); tell("free"); await hear("seen")
	await put(_pot(50.4, 0.05, LANE)); await face(_pot(51.9, 1.3, -19.4)); await hear("tap"); await idle(0.4); _still("tap"); check(k.aft.ways[0], "the other turns a tap"); tell("tapped"); await hear("gate"); check(k.aft.gate >= 1.0, "and winds the gate"); await put(_pot(59.4, 0.05, -23.2)); await face(_pot(62.6, 1.3, -23.6)); tell("watches")
	check(await real(func() -> bool: return k.aft.leaves[0] > 0.4, 30.0), "a leaf goes out"); _still("leaf"); await hear("leaf"); check(k.aft.leaves[0] >= 1.0, "all the way: %.2f" % k.aft.leaves[0]); k.aft.leaves.fill(1.0); await _hers_same("wound")
	await put(_pot(48.6, 0.05, -15.42)); await face(MillSleep.stall(2) * MillDream.EYE); await idle(0.8); await tap(KEY_E); check(await real(func() -> bool: return g.dream.lying(), 3.0), "lain down"); tell("lies"); await hear("lies2"); check(s.sleep.lies == [2, 3], "both lie in the slings: %s" % [s.sleep.lies]); await idle(0.5); g.yaw -= 1.0; await idle(0.6); _still("beside")
	await tap(KEY_W); await idle(0.2); await tap(KEY_W); await idle(0.2); check(s.sleep.span == 2, "ten days"); await tap(KEY_E); await idle(0.5); check(not s.sleep.asleep, "not before the other will"); tell("will"); check(await real(func() -> bool: return s.sleep.asleep, 10.0), "both asleep"); check(await real(func() -> bool: return not s.sleep.asleep, 60.0), "and awake"); check(s.sleep.gone > 9.9, "after %.1f days" % s.sleep.gone); await idle(1.0); _still("woken")
	await _hers_same("slept"); await hear("up"); check(s.sleep.lies[1] == -1, "the other is up"); await tap(KEY_SPACE); await idle(0.5); check(not g.dream.lying(), "and so is this one"); tell("up2"); await hear("bye")


func _guest_16() -> void:
	await _aboard(); var s := g.sim; var k := s.kettle; await put(_pot(12.6, 0.05, LANE - 0.3)); await face(_pot(14.0, 0.9, LANE - 0.3)); await idle(1.5); var had := k.floe.left(); key(KEY_Q, true); await idle(0.5); tell("cuts"); check(await real(func() -> bool: return k.floe.left() < had, 40.0), "a block comes away"); key(KEY_Q, false); await idle(0.4); _still("away"); check(g.things.values().any(func(t: MillItem) -> bool: return s.items.has(t.id) and s.items[t.id].kind == MillFloe.BLOCK), "and is a thing here too"); tell("cut")
	await hear("free"); check(await real(func() -> bool: return k.fellow.free, 5.0), "it is seen to come free"); await put(_pot(11.0, 0.05, LANE + 0.5)); await face(_pot(16.0, 0.9, LANE)); await idle(2.0); _still("free"); tell("seen")
	await put(_pot(51.9, 0.05, -18.3)); await face(MillAftRoom.grip(0)); await idle(1.0); check(g.look.get("what", "") == "tap", "the tap is seen: %s" % [g.look]); await tap(KEY_E); check(await real(func() -> bool: return k.aft.ways[0], 4.0), "and turned"); tell("tap"); await hear("tapped")
	await put(_pot(52.6, 0.05, -17.62)); await face(MillLock.grip(18)); await idle(0.5); key(KEY_E, true); check(await real(func() -> bool: return k.aft.gate >= 1.0, 25.0), "the gate is aside: %.2f" % k.aft.gate); key(KEY_E, false); tell("gate"); await hear("watches")
	await put(_pot(63.0, 0.05, -23.3)); await face(MillLock.grip(19)); await idle(0.5); key(KEY_E, true); check(await real(func() -> bool: return k.aft.leaves[0] >= 1.0, 25.0), "the leaf is out: %.2f" % k.aft.leaves[0]); key(KEY_E, false); await idle(0.3); tell("leaf"); await _hers_same("wound")
	await hear("lies"); await put(_pot(48.6, 0.05, -14.56)); await face(_pot(47.05, 1.3, -15.42)); await idle(0.8); _still("lies"); await face(MillSleep.stall(3) * MillDream.EYE); await idle(0.6); check(g.look.get("stall", -1) == 3, "the other sling is seen: %s" % [g.look]); await tap(KEY_E); check(await real(func() -> bool: return g.dream.lying(), 4.0), "and lain down in"); tell("lies2")
	await hear("will"); await tap(KEY_E); check(await real(func() -> bool: return s.sleep.asleep, 5.0), "asleep"); check(await real(func() -> bool: return g.dream.shut > 0.9, 10.0), "its eyes shut too"); check(await real(func() -> bool: return not s.sleep.asleep, 60.0), "and awake"); check(await real(func() -> bool: return g.dream.shut < 0.1, 5.0), "with them open"); await idle(1.0); _still("woken"); await _hers_same("slept")
	await tap(KEY_SPACE); check(await real(func() -> bool: return not g.dream.lying(), 4.0), "up again: %s" % (g.body.position - MillKettle.AT)); tell("up"); await hear("up2"); tell("bye")


# --- 17: the bed in the garden, by two --------------------------------------------------------------------------------
func _bed(a: float, r: float, y := 0.05) -> Vector3: return MillGarden.MIDDLE + Vector3(cos(a) * r, y, sin(a) * r)
func _bed_same(name: String) -> void:
	await idle(1.5); var s := g.sim; var d := {"sown": s.garden.sown, "wet": s.garden.wet, "plots": Array(s.garden.plots), "home": s.kettle.fellow.home, "x": s.kettle.fellow.x}; if _host: tell(name, var_to_str(d)); return
	var o: Dictionary = str_to_var(await hear(name)); var out: Array = []; if d.sown != o.sown or d.home != o.home: out.append([d, o])
	if absf(d.wet - o.wet) > 12.0: out.append(["wet", d.wet, o.wet])
	if absf(angle_difference(d.x, o.x)) > 0.2: out.append(["x", d.x, o.x])
	for k in MillGarden.PLOTS: if absf(d.plots[k] - o.plots[k]) > 0.01: out.append(["piece", k, d.plots[k], o.plots[k]])
	check(out.is_empty(), "%s: both have the same bed %s" % [name, out])


func _host_17() -> void:
	var s := g.sim; g.dread.wait = 9999.0; for f: String in ["commons", "shoot", "row", "door", "ended", "lit", "sailed", "board", "cold", "kettle", "ground"]: s.flags[f] = true
	s.plug(0, 1, "balcony", 0); s.on.commons = true; s.power.solve(s); await put(_bed(-2.35, 7.0)); var n := -1; for i: int in s.items: if s.items[i].kind == MillGarden.SEED: n = i
	s.items[n].where = "world"; s.items[n].at = _bed(-0.6, 5.6, 0.3); g.things[n].loose(); (g.things[n] as MillItem).position = _bed(-0.6, 5.6, 0.3); var b := s.add(MillFloe.BLOCK, _bed(-2.6, 7.6, 0.4)); g._embody(b); await _open(); tell("case", str(n)); await hear("sown"); check(s.garden.sown, "the other has sown it"); await _bed_same("first")
	await put(_bed(-2.6, 8.8)); await face((g.things[b] as MillItem).position); await idle(0.5); g._press(); await idle(0.4); check(g.carrying == b, "hold of the ice"); await walk([_bed(-2.35, 8.0), _bed(-2.2, 6.0), _bed(-2.0, 4.7)]); g.let_go(); tell("ice", str(b)); check(await real(func() -> bool: return s.items[b].where == "gone", 90.0), "it melts"); tell("melted"); await _bed_same("wet"); await hear("wet_seen")
	s.kettle.fellow.free = true; s.kettle.fellow.home = true; s.kettle.fellow.x = 4.4; s.garden.wet = MillGarden.NEEDS; for k in MillGarden.PLOTS: s.garden.plots[k] = 1.0 - 0.09 * k
	tell("grown"); await idle(2.5); await _bed_same("green"); await put(_bed(-2.35, 6.0)); await face(_bed(-1.0, 2.0, 0.8)); await idle(0.5); _still("green"); await hear("bye")


func _guest_17() -> void:
	await _aboard(); var s := g.sim; var n := int(await hear("case")); await put(_bed(-0.6, 6.7)); await face((g.things[n] as MillItem).position); await idle(0.8); g._press(); await idle(0.8); check(g.carrying == n, "the case is in hand"); await put(_bed(-0.6, 4.35)); await face(_bed(-0.6, 1.5, 0.5)); await idle(0.8); await tap(KEY_E); check(await real(func() -> bool: return s.garden.sown, 4.0), "sown from here"); g._release(); await idle(0.5); tell("sown"); await _bed_same("first")
	var b := int(await hear("ice")); await put(_bed(-2.6, 6.6)); await face((g.things[b] as MillItem).position); await idle(1.0); _still("melts"); await hear("melted", 100.0); check(await real(func() -> bool: return not g.things.has(b), 4.0), "and is no longer there"); await _bed_same("wet"); tell("wet_seen")
	await hear("grown"); await idle(2.5); await _bed_same("green"); check(g.plot.fellow.visible, "K-2 is here"); await put(_bed(1.2, 6.5)); await face(MillGarden.MIDDLE + Vector3(0, 0.9, 0)); await idle(0.5); _still("green"); tell("bye")


# --- 18: a hand the ship says no to: it opens, and what it reached for is where the ship has it, from then on -----------------------------

## A loose thing to be held in one hand, well out of reach of a place.
func _far_thing(from: Vector3) -> int:
	for id: int in g.things: if g.sim.items[id].where == "world" and not g.sim.heavy(id) and not g.things[id] is MillLength and g.things[id].visible and g.things[id].position.distance_to(from) > 12.0 and g.things[id].position.distance_to(from) < 60.0: return id
	return -1
func _far_end(from: Vector3) -> Array:
	for c: int in g.ropes: for e in 2: if g.sim.cables[c].ends[e].machine == "" and (g.ropes[c] as MillRope).plugs[e].global_position.distance_to(from) > 8.0: return [c, e]
	return []

func _host_18() -> void:
	g.sim.flags.ground = true; await _open(); var id := int(await hear("reached")); check(g.net.hands.item == -1, "the ship says no"); var t: MillItem = g.things[id]; t.loose(); t.position += Vector3(0, 1.0, 0); t.linear_velocity = Vector3(0, 2.0, 1.0); await idle(3.0); tell("moved", var_to_str(t.position))
	var end: Array = str_to_var(await hear("pulled")); check(g.net.hands.end == [], "and no again"); if not end.is_empty(): tell("lies", var_to_str((g.ropes[end[0]] as MillRope).plugs[end[1]].global_position))
	await _same("no"); await hear("end")

func _guest_18() -> void:
	await _aboard(); await idle(1.0); var id := _far_thing(g.body.position); check(id >= 0, "something far off"); g.grab(id); g.latch(); check(g.carrying == id, "in hand, as far as this one knows"); check(await real(func() -> bool: return g.carrying < 0, 6.0), "until the ship says no"); tell("reached", str(id))
	var at: Vector3 = str_to_var(await hear("moved")); check(await real(func() -> bool: return g.things[id].position.distance_to(at) < 0.1, 4.0), "it is where the ship has it: %.2f m off" % g.things[id].position.distance_to(at))
	var end := _far_end(g.body.position); check(not end.is_empty(), "a plug far off")
	if not end.is_empty(): g._hold_cable(end[0], end[1]); g.latch(); check(await real(func() -> bool: return g.holding.is_empty(), 6.0), "no plug either")
	tell("pulled", var_to_str(end))
	if not end.is_empty(): var lies: Vector3 = str_to_var(await hear("lies")); var p := (g.ropes[end[0]] as MillRope).plugs[end[1]]; check(await real(func() -> bool: return p.global_position.distance_to(lies) < 0.15, 4.0), "and it lies where the ship has it: %.2f m off" % p.global_position.distance_to(lies))
	await _same("no"); tell("end")


# --- 19: aboard the Parasol, by two: one works the mast and the shade, the other sees it, and one carries light for the other's door ---------
func _hers_too(name: String) -> void:
	await idle(1.5); var p := g.sim.parasol; var d := {"held": p.held, "laced": p.glare.laced, "holes": p.glare.holes.duplicate(), "turn": p.glare.turn, "at": g.sim.time, "door": p.door, "warm": p.sitter.warm[0]}; if _host: tell(name, var_to_str(d)); return
	var o: Dictionary = str_to_var(await hear(name)); var out: Array = []; for part: String in ["held", "holes"]: if d[part] != o[part]: out.append([part, d[part], o[part]])
	for part: String in {"laced": 0.001, "door": 0.02, "warm": 3.0}: if absf(d[part] - o[part]) > {"laced": 0.001, "door": 0.02, "warm": 3.0}[part]: out.append([part, d[part], o[part]])
	# Each says it at a moment of its own: a second or two of turning between them is no difference.
	if absf(angle_difference(d.turn, o.turn)) > 0.06: out.append(["turn", d.turn, o.turn])
	check(out.is_empty(), "%s: both have the same Parasol %s" % [name, out])


func _pa(x: float, y: float, z: float) -> Vector3: return MillParasol.AT + Vector3(x, y, z)
func _host_19() -> void:
	var s := g.sim; var p := s.parasol; g.dread.wait = 9999.0; for b in s.bodies: if not MillMap.COAT in b.worn: b.worn.append(MillMap.COAT)
	g._dress(); p.glare.turn = 0.5; await put(_pa(2.6, 0.05, -5.6)); await _open(); if not MillMap.COAT in s.bodies[1].worn: s.bodies[1].worn.append(MillMap.COAT)
	await hear("braked"); check(p.held, "the other has thrown the lever"); check(await real(func() -> bool: return p.glare.rate == 0.0, 60.0), "and the shade stands"); p.glare.turn = 0.4; tell("stands"); await _hers_too("still")
	await hear("laced"); check(p.glare.laced > MillParasol.BEGUN + 0.04, "a stitch by the other: %.2f" % p.glare.laced); await hear("holed"); check(p.glare.holes.size() == 1, "and a hole"); await _hers_too("cut")
	p.glare.turn = 0.55; await put(_pa(31.0, 0.05, 12.0)); await face(_pa(36, 1.4, 15.0)); tell("light"); var n := s.add(MillParasol.FOIL, _pa(29.0, 1.2, 13.0)); g._embody(n); tell("sheet", str(n)); check(await real(func() -> bool: return p.door > 0.3, 60.0), "the other's light runs the door: %.2f" % p.door); await face(g.net.mate.at + Vector3(0, 1.0, 0)); await idle(0.5); _still("sends"); check(await real(func() -> bool: return p.door >= 1.0, 30.0), "all the way"); tell("wide"); await _hers_too("open")
	tell("free"); await hear("goes"); check(not p.held, "and it is let go again"); await idle(4.0); await _hers_too("turning"); await hear("bye")


func _guest_19() -> void:
	await _aboard(); var s := g.sim; var p := s.parasol; await idle(1.0); check(g.parasol._built, "it is built here too"); check(s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == MillParasol.FOIL).size() == MillParasol.LIES.size(), "with its sheets")
	await put(_pa(2.0, 0.05, -3.9)); await face(MillParasol.AT + MillParasol.LEVER); await idle(0.5); check(g.look.get("what", "") == "mast", "the lever is seen: %s" % [g.look]); await tap(KEY_E); await idle(1.0); check(p.held, "and thrown"); tell("braked"); await hear("stands", 80.0); await _hers_too("still")
	var by := MillParasol.AT + p.lace_at(); await put(by + Vector3(-1.2, -1.75, 0).rotated(Vector3.UP, -0.4)); await idle(0.5); await face(by); await idle(0.5); check(g.look.get("what", "") == "lace", "the tear: %s" % [g.look]); await tap(KEY_E); await idle(1.0); check(p.glare.laced > MillParasol.BEGUN + 0.04, "a stitch: %.2f" % p.glare.laced); tell("laced")
	var spot := MillParasol.AT + Vector3(cos(2.0) * 30.0, MillGlare.HIGH, sin(2.0) * 30.0); await put(spot + Vector3(-0.8, -1.8, 0)); await idle(0.6); await face(spot); key(KEY_Q, true); check(await real(func() -> bool: return p.glare.holes.size() == 1, 12.0), "a hole is cut: %s" % [g.cuts]); key(KEY_Q, false); await idle(0.5); _still("hole"); tell("holed"); await _hers_too("cut")
	await hear("light"); var n := int(await hear("sheet")); await idle(1.0)
	await put((g.things[n] as MillItem).position + Vector3(0, -1.2, 1.6)); await idle(0.5); await face((g.things[n] as MillItem).position); await idle(0.5); await click(); await idle(0.6); check(g.carrying == n, "a sheet in hand: %s" % [g.look]); check(await walk([_pa(29.0, 0, 17.4)]), "into the light"); await face(_pa(35.9, 1.45, 16.8)); await idle(1.0); _still("aims"); await hear("wide", 90.0); check(await real(func() -> bool: return p.door > 0.95, 5.0), "it is open here too: %.2f" % p.door); await _hers_too("open")
	await hear("free"); await click(); await idle(0.4); await put(_pa(2.0, 0.05, -3.9)); await face(MillParasol.AT + MillParasol.LEVER); await idle(0.5); await tap(KEY_E); await idle(1.0); tell("goes"); await _hers_too("turning"); tell("bye")


func key_look() -> Array: return g.hud.keys.map(func(q: Array) -> String: return q[1])


## Whoever sat at the last bed, woken with two there: it takes the other's wrist, is let go of, and takes one's own. Both see it stand in one place.
func _host_20() -> void:
	var s := g.sim; var n := s.parasol.nurse; g.dread.wait = 9999.0; for b in s.bodies: if not MillMap.COAT in b.worn: b.worn.append(MillMap.COAT)
	g._dress(); s.parasol.door = 1.0; s.parasol.glare.turn = PI; await put(_pa(39.7, 0.05, -10.0)); await _open(); if not MillMap.COAT in s.bodies[1].worn: s.bodies[1].worn.append(MillMap.COAT)
	await hear("by"); s.parasol.sitter.warm.assign([290.0, 270.0, 270.0, 265.0]); s.parasol.sitter.awake = true; s._say("wakes"); check(await real(func() -> bool: return n.what == MillNurse.HOLDS, 60.0) and n.who == 1, "it has the other's wrist: %d" % n.who); await put(n.at + Vector3(-1.5, 0.05, -0.2)); await face(n.at + Vector3(-0.3, 0.9, 0.2)); await hear("faces"); await idle(1.0); _still("theirs"); check(await real(func() -> bool: return g.net.mate.wrist().distance_to(g.nurse.palm()) < 0.14, 4.0), "and their arm is seen to be in its hand: %.2f m off" % g.net.mate.wrist().distance_to(g.nurse.palm())); tell("holds")
	await hear("away"); check(await real(func() -> bool: return n.at.distance_to(g.net.mate.at) < 1.8, 20.0), "and goes where they go: %.1f" % n.at.distance_to(g.net.mate.at)); await real(func() -> bool: return n.pace == 0.0 and n.counts > 1.5, 20.0); tell("nurse", var_to_str([n.what, n.who, n.at])); await hear("letgo"); check(n.what == MillNurse.WAITS, "they let go of it")
	await steer(n.at - Vector3(0, 0, 0.9), 0.35); await face(n.at + Vector3(0, 1.0, 0)); await idle(0.4); check("Wrist" in key_look(), "one may give one's own: %s" % [key_look()]); await tap(KEY_E); await idle(0.4); check(n.what == MillNurse.HOLDS and n.who == 0, "and it is taken"); tell("mine"); await hear("bye")


func _guest_20() -> void:
	await _aboard(); var n := g.sim.parasol.nurse; await idle(1.0); check(g.nurse.visible and g.nurse._up == 0.0, "it sits at the last bed here too"); await put(_pa(40.1, 0.05, -18.9)); await idle(0.5); tell("by"); await real(func() -> bool: return n.has(1), 90.0); await face(n.at + Vector3(0, 1, 0)); await idle(0.5); tell("faces")
	await hear("holds", 90.0); await idle(1.0); check(n.what == MillNurse.HOLDS and n.who == 1, "it has mine: %d, %d" % [n.what, n.who]); await face(n.at + Vector3(0, 1, 0)); await idle(3.0); check(g.nurse._up == 1.0, "it is on its feet"); _still("mine")
	await steer(_pa(39.7, 0, -14.0), 0.5); await steer(_pa(39.7, 0, -6.0), 0.5); tell("away"); var o: Array = str_to_var(await hear("nurse", 60.0)); check(await real(func() -> bool: return n.at.distance_to(o[2]) < 0.4 and g.nurse._at.distance_to(n.at) < 0.3, 6.0), "it stands in one place on both: %.2f and %.2f" % [n.at.distance_to(o[2]), g.nurse._at.distance_to(n.at)])
	await face(n.at + Vector3(0, 1, 0)); await idle(0.5); check("Let go" in key_look(), "it can be let go of: %s" % [key_look()]); await tap(KEY_E); check(await real(func() -> bool: return n.what == MillNurse.WAITS, 6.0), "and lets go"); tell("letgo"); await hear("mine"); await idle(1.0); check(n.who == 0 and not "Let go" in key_look(), "the other has it now, and it is not for me to say"); _still("other"); tell("bye")


## The weigh house with two in it: one goes through and opens the gate, a stone is handed over by way of the hoops, and one is lifted by what the
## other puts in.
func _wh(x: float, y: float, z: float) -> Vector3: return MillGate.AT + Vector3(x, y, z)
func _hoop(k: int) -> MillItem: return g.things[g.sim.sleeve.ids[k]]
func _hoops_too(name: String) -> void:
	await real(func() -> bool: return g.sim.sleeve.coming.is_empty() and g.sleeves._out.is_empty(), 12.0); await idle(1.5); var v := g.sim.sleeve; var d := [v.ids, v.bears, v.set_, _hoop(0).position, _hoop(1).position, g.sim.gate.drawn]; if _host: tell(name, var_to_str(d)); return
	var o: Array = str_to_var(await hear(name)); check(d[0] == o[0] and str(d[1]) == str(o[1]) and str(d[2]) == str(o[2]) and d[5] == o[5], "%s: the same hoops on both: %s and %s" % [name, d, o]); check(d[3].distance_to(o[3]) < 0.05 and d[4].distance_to(o[4]) < 0.05, "%s: in the same places" % name)
func _pushes(kind: String, from: float) -> int:
	for id: int in g.sim.items.keys():
		if g.sim.items[id].kind != kind or g.sim.items[id].where != "world" or g.things[id].position.z > MillGate.AT.z + from: continue
		await put(Vector3(g.things[id].position.x - 1.3, 0.05, g.things[id].position.z)); await face(g.things[id].position); await idle(0.4); await click(); await idle(0.5); if not check(g.carrying == id, "%s in hand: %s" % [kind, g.look]): return -1
		await steer(_wh(0.5, 0, -5.4), 0.6); await steer(_wh(-2.2, 0, -4.4), 0.3); await face(_hoop(0).position); await idle(0.4); key(KEY_W, true); var ok := await real(func() -> bool: return g.sim.items[id].where == MillSleeve.IN, 6.0); key(KEY_W, false); check(ok, "and in"); return id
	check(false, "no %s" % kind); return -1


func _host_21() -> void:
	var s := g.sim; var v := s.sleeve; g.dread.wait = 9999.0; await put(MillGate.WAKES + Vector3(3.0, 0, 0)); await _open(); check(v.there(), "two hoops"); await face(_hoop(0).position); tell("go")
	check(await real(func() -> bool: return v.left(-2) > 0.0, 60.0), "the other goes in"); await idle(1.0); check(not g.net.mate.visible, "and is nowhere to be seen on the way"); _still("gone"); await hear("through"); await idle(0.6); check(g.net.mate.visible and g.net.mate.at.z > MillGate.AT.z + MillGate.BARS, "behind the bars: %s" % (g.net.mate.at - MillGate.AT)); await face(g.net.mate.at + Vector3(0, 0.8, 0)); await idle(0.4); _still("there"); await _hoops_too("one")
	check(await real(func() -> bool: return s.gate.open >= 1.0, 60.0), "they open the gate"); var n := await _pushes("Stone40", 0.0); tell("stone", str(n)); await hear("got"); check(v.bears[1] < -170.0, "it weighs on this one: %s" % [v.bears]); await _hoops_too("two"); await hear("back"); check(await real(func() -> bool: return s.items[n].where == "world" and g.things[n].position.z < MillGate.AT.z, 12.0), "and it is handed back: %s" % (g.things[n].position - MillGate.AT)); await _hoops_too("again")
	tell("on"); await hear("out"); await idle(1.0); check(v.set_[1], "the other hoop stands out here now"); await _hoops_too("three"); for k in 2: await _pushes("Stone40", 0.0)
	await _hoops_too("four"); tell("light")
	check(await real(func() -> bool: return g.net.mate.at.y > MillGate.GALLERY, 60.0), "up they go: %.1f" % g.net.mate.at.y); await face(g.net.mate.at + Vector3(0, 0.6, 0)); _still("rides"); await hear("up"); await idle(1.0); check(absf(g.net.mate.at.y - MillGate.GALLERY) < 0.25, "and stand on the gallery: %.1f" % g.net.mate.at.y); await _same("end"); await hear("bye")


func _guest_21() -> void:
	await _aboard(); var s := g.sim; var v := s.sleeve; await idle(1.5); check(g.gate._built and v.there(), "the house is here too"); await hear("go"); await put(_wh(-2.2, 0.05, -4.2)); await face(_hoop(0).position); await idle(1.0); _still("before"); key(KEY_W, true); check(await real(func() -> bool: return g.sleeves.inside(), 6.0), "in"); key(KEY_W, false); await idle(1.0); _still("way"); check(await real(func() -> bool: return not g.sleeves.inside(), 10.0), "and out"); await idle(1.0); check(g.body.position.z > MillGate.AT.z + MillGate.BARS, "behind the bars: %s" % (g.body.position - MillGate.AT)); tell("through"); await _hoops_too("one")
	check(await steer(_wh(-5.2, 0, 6.6), 0.35), "to the bolt"); await face(MillGate.AT + MillGate.BOLT); await idle(0.5); await tap(KEY_E); check(await real(func() -> bool: return s.gate.drawn, 5.0), "the bolt: %s" % [g.look]); await put(_wh(1.6, 0.05, 6.8)); await face(_hoop(1).position); var n := int(await hear("stone")); check(await real(func() -> bool: return s.items[n].where == "world" and g.things[n].position.z > MillGate.AT.z + MillGate.BARS, 12.0), "the stone comes out here: %s" % (g.things[n].position - MillGate.AT)); await idle(0.3); _still("stone"); tell("got"); await _hoops_too("two")
	await put((g.things[n] as MillItem).position + _hoop(1).basis.z * 1.5 - Vector3(0, 0.1, 0)); await face(g.things[n].position); await idle(0.5); await click(); await idle(0.5); check(g.carrying == n, "it is taken up: %s" % [g.look]); await face(_hoop(1).position); await idle(0.5); key(KEY_W, true); check(await real(func() -> bool: return s.items[n].where == MillSleeve.IN, 8.0), "and handed back"); key(KEY_W, false); tell("back"); await _hoops_too("again")
	await hear("on"); await put(_hoop(1).position - Vector3(0, 0.62, 0) + _hoop(1).basis.z * 1.6); await face(_hoop(1).position); await idle(0.5); await click(); await idle(0.5); check(g.carrying == v.ids[1], "the hoop in hand: %s" % [g.look]); await steer(_wh(4.0, 0, 4.4), 0.4); check(await steer(_wh(4.0, 0, 0.0), 0.4), "and out by the gate: %s" % (g.body.position - MillGate.AT)); await steer(_wh(2.0, 0, -0.6), 0.4); g.yaw = PI; g.pitch = -0.55; await idle(1.0); await click(); check(await real(func() -> bool: return v.set_[1], 4.0), "it stands: %s" % (_hoop(1).position - MillGate.AT)); tell("out"); await _hoops_too("three"); await _hoops_too("four"); await hear("light")
	await put(_hoop(1).position - Vector3(0, 0.62, 0) - Vector3(0, 0, 1.6)); await face(_hoop(1).position); await idle(0.5); await click(); await idle(0.3); check(g.carrying == v.ids[1], "hold of it: %s" % [g.look]); await face(_wh(2.0, 7.0, 7.0)); check(await real(func() -> bool: return g.body.position.y > MillGate.GALLERY + 1.2, 15.0), "up: %.1f" % g.body.position.y); _still("up"); key(KEY_W, true); await real(func() -> bool: return g.body.position.z - MillGate.AT.z > MillGate.BARS + 1.2, 8.0); key(KEY_W, false); await click(); await idle(1.5); check(absf(g.body.position.y - MillGate.GALLERY) < 0.2, "on the gallery: %s" % (g.body.position - MillGate.AT)); tell("up"); await _same("end"); tell("bye")


# --- 22: both on the stools; a hoop each to its place; and both see them go ---------------------------------------------------------

func _stool(k: int) -> void: await put(MillFortyRoom.AT + Vector3(-0.55, 0.05, 3.3 + 0.72 * k)); await face(MillSleep.STALLS[MillSleep.SITS + k] + Vector3(0, 0.46, 0)); await idle(0.8); await tap(KEY_E); check(await real(func() -> bool: return g.dream.lying(), 4.0), "sits: %s" % [g.look])
func _lead_to(k: int) -> void:
	var to := MillRing.post(k); await put(to.origin + to.basis.z * 2.6 + to.basis.x * 0.4 - Vector3(0, 0.95, 0)); await idle(0.8); await face(g.things[g.sim.sleeve.ids[k]].position); await idle(0.5); await click(); await idle(0.6); check(g.carrying == g.sim.sleeve.ids[k], "hoop %d in hand: %s" % [k, g.look]); await steer(to.origin + to.basis.z * 1.7 - Vector3(0, to.origin.y - g.body.position.y, 0), 0.3, 5.0); await face(to.origin); await idle(1.0); await click(); check(await real(func() -> bool: return g.sim.gate.ring.posts[k] == k, 6.0), "in its place: %s" % [g.sim.gate.ring.posts])
func _host_22() -> void:
	var s := g.sim; var f := s.forty; g.dread.wait = 9999.0; s.flags[MillGate.SEEN] = true; s.flags.merge({"commons": true, "shoot": true, "row": true, "door": true, "ended": true, "lit": true, "sailed": true, "gate": true, "nurse": true, "under": true, "gallery": true, "forty": true, MillParasol.SEEN: true}, true)
	_running(); s.on.commons = true; f.trust = MillForty.OPENS; f.weld = 1.0; f.open = 1.0; f.up = 1; s.parasol.sitter.awake = true; var n := s.parasol.nurse; n.home = true; n.gone = MillNurse.long(); n.at = MillNurse.IN[-1]; n.what = MillNurse.TENDS
	s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; s.belt.off = s.voyage.rocks(); s.wheels.hatch = 1.0; s.wheels.loose.fill(1.0); s.fire.door = 1.0; s.fire.cover = 1.0; s.fire.vent = 1.0; s.fire.air = 0.0; s.gate.ring.strap = false; s.gate.ring.along = MillRing.LONG; s.gate.ring.kelvin = 80.0
	for k in 2: var to := MillRing.post(k); s.sleeve.ids[k] = s.add(MillSleeve.KIND, to.origin + to.basis.z * 1.1 + to.basis.x * 0.6 - Vector3(0, 0.10, 0), rad_to_deg(to.basis.get_euler().y)); g._embody(s.sleeve.ids[k]); s.sleeve.set_[k] = true
	await put(MillFortyRoom.AT + Vector3(-0.4, 0.05, 6.0)); await idle(0.5); check(MillSim.new().restore(JSON.parse_string(JSON.stringify(s.save()))), "a ship that can be handed over"); await _open(); await hear("here"); await _stool(0); await tap(KEY_E); await idle(0.6); check(not s.sleep.asleep, "one waits for the other"); tell("sits"); check(await real(func() -> bool: return f.up == 2, 90.0), "the two of them, and one more is awake: %d %.0f" % [f.up, f.sat]); check(await real(func() -> bool: return not s.sleep.asleep, 10.0), "and it is day"); await tap(KEY_SPACE); await idle(0.8); check(not g.dream.lying(), "up"); await _same("woken"); await hear("risen")
	f.up = 40; s.fire.lit = true; s.fire.cold.fill(1.0); s.power.solve(s); check(await real(func() -> bool: return f.phase == MillForty.BOARDS, 8.0), "they get up"); tell("boards"); check(await real(func() -> bool: s.fire.lit = true; s.fire.cold.fill(1.0); return f.berth >= 0.4, 60.0), "and she comes")
	f.berth = 1.0; f.cloth = 1.0; s.lock.wound = 1.0; f.crossed = 20.0; await hear("saw"); f.crossed = MillForty.CROSSES - 1.0; check(await real(func() -> bool: s.fire.lit = true; s.fire.cold.fill(1.0); return f.phase == MillForty.WAITS and f.berth <= MillForty.OFF, 30.0), "in her"); await _lead_to(0); tell("mine"); check(await real(func() -> bool: s.fire.lit = true; s.fire.cold.fill(1.0); return s.gate.ring.fed(), 60.0), "both hoops: %s" % [s.gate.ring.posts])
	check(await real(func() -> bool: s.fire.lit = true; s.fire.cold.fill(1.0); return f.phase == MillForty.GOES, 80.0), "wide"); await put(Vector3(24.6, 0.05, 92.0)); await face(MillGate.LIE * MillRing.MIDDLE + MillGate.PLACE); check(await real(func() -> bool: return f.across(), 80.0), "and over"); _still("across"); check(await real(func() -> bool: return f.phase == MillForty.GONE, 120.0), "gone"); await _same("gone"); f.since = MillForty.FIRST; check(await real(func() -> bool: return f.stones == 1, 5.0), "a stone"); tell("stone"); await hear("bye")


func _guest_22() -> void:
	await _aboard(); var s := g.sim; var f := s.forty; await idle(1.5); check(f.opened() and g.forty.folk.size() == 1, "somebody is up: %d" % g.forty.folk.size()); tell("here"); await hear("sits"); await _stool(1); _still("stools"); await tap(KEY_E); check(await real(func() -> bool: return f.up == 2, 90.0), "and then two are: %d" % f.up); check(await real(func() -> bool: return not s.sleep.asleep, 10.0), "day"); await tap(KEY_SPACE); await idle(0.8); await _same("woken"); tell("risen")
	await put(Vector3(6.4, 0.05, 110.0)); await face(Vector3(13.8, 1.2, 115.5)); await hear("boards"); check(await real(func() -> bool: return f.phase == MillForty.BOARDS and f.berth > 0.3, 90.0), "she comes in here too: %.2f" % f.berth); check(await real(func() -> bool: return f.crossed > 20.0 and f.cloth >= 1.0, 60.0), "her cloth is out: %.2f" % f.cloth); await idle(2.0); _still("crossing"); await put(Vector3(11.9, 0.05, 117.9)); await face(MillLock.grip(3)); await idle(0.5); check(s.lock.why(s, 3) != "" and s.lock.outer() == 1.0 and s.lock.inner() == 1.0, "and nobody shuts the lock on them: " + s.lock.why(s, 3)); tell("saw")
	await hear("mine"); await _lead_to(1); check(await real(func() -> bool: return f.wide > 0.3, 60.0), "it opens here: %.2f" % f.wide); await face(MillGate.AT + MillRing.MIDDLE); _still("opens"); check(await real(func() -> bool: return f.phase == MillForty.GOES, 80.0), "they go"); check(s.in_place(MillTender.seat("dray")) < 0, "with what was hers"); await real(func() -> bool: return f.sails() > 0.7, 60.0); await face(MillGate.AT + MillGateHull.goes(f.sails()).origin); await idle(0.2); _still("goes"); check(await real(func() -> bool: return f.phase == MillForty.GONE, 160.0), "gone"); await _same("gone"); await hear("stone"); check(await real(func() -> bool: return f.stones == 1, 10.0), "and one has come back"); await face(MillGate.AT + Vector3(34, MillRing.WALK_Y, MillRing.WALK_Z)); await idle(0.8); _still("stone"); tell("bye")

# --- 23: a new ship, and two who wake apart in it -----------------------------------------------------------------

func _host_23() -> void:
	var s := g.sim; check(s.first_night() and g.body.position.y > 7.0, "up on the balcony, in the dark"); await _open(); var n := g.net; check(n.mate.at.y < 1.0 and n.mate.at.distance_to(MillSim.WAKES_BELOW) < 1.5, "the other wakes below: %s" % n.mate.at); check(s.aim()[0] == "Get some light", s.aim()[0]); tell("in")
	await hear("fed"); check(s.gives("pilot") > 0.0, "it has woken the pilot by itself"); await put(Vector3(-6.0, 8.05, 5.0)); await face(n.mate.at + Vector3(0, 1.0, 0)); await idle(0.4); _still("down"); s.plug(0, 1, "balcony", 0); await idle(0.6); check(s.flags.has("balcony") and s.live("balcony"), "and there is light up here"); tell("light"); g.dread._raps = 0; await hear("knocked"); check(await real(func() -> bool: return g.dread._raps >= 2, 6.0), "it is heard knocking: %d" % g.dread._raps); check(g.dread._where.y < 2.5, "from below: %s" % g.dread._where); await _same("first"); tell("done"); await hear("away")
func _guest_23() -> void:
	await _aboard(true, false); await hear("in"); var s := g.sim; await idle(1.0); check(g.body.position.y < 1.0 and g.body.is_on_floor(), "on its feet below: %s" % g.body.position); check(s.aim()[0] == "Start the generator", s.aim()[0]); check(g.lamp.visible, "with its lamp lit"); _still("wakes")
	var c := near_item("Canister"); check(c >= 0 and (g.things[c] as MillItem).position.distance_to(g.body.position) < 6.0, "a canister close by"); await steer((g.things[c] as MillItem).position + Vector3(-1.2, 0, -0.3), 0.4); check(await take(c), "in hand")
	await put(MillMap.place("pilot", Vector3(0.7, 0.05, 1.3))); check(await machine("pilot", Vector3(0.70, 1.15, -0.45), Vector3(0.7, 0, 1.0)), "the pilot"); await tap(KEY_E); await idle(0.6); await tap(KEY_E); await idle(0.8); check(s.gives("pilot") > 0.0, "and it lives"); _still("lives"); check(s.aim()[0] == "Light the balcony", s.aim()[0]); tell("fed")
	await hear("light"); await idle(0.6); check(s.flags.has("balcony"), "the lamps above come on"); await face(Vector3(-6.0, 9.2, 5.0)); _still("above"); for k in 3: await tap(KEY_T); await idle(0.4)
	check(g.settings.knocked, "the key is found"); tell("knocked"); await _same("first"); await hear("done"); tell("away")


# --- 24: a machine so slow that it says nothing for most of a minute while it builds the ship (its clock then leaps on, so it waits for a word and not for seconds) -----------------------------

func _host_24() -> void: await _open(); check(await real(func() -> bool: return g.net.mate.here, 40.0), "it is here, however long it took"); await hear("in", 60.0); await idle(2.0); check(not g.net.alone(), "and stays"); tell("stays"); await hear("bye")
func _guest_24() -> void:
	var word := await hear("word"); var was := g.get_instance_id(); check(g.board("127.0.0.1:%s" % OS.get_environment("CALLS"), word) == "", "calling"); check(await real(func() -> bool: return MillLink.now != null and MillLink.now.up, 10.0), "let in")
	OS.delay_msec(55000); check(await _elsewhere(was, true), "the ship is handed over and built"); tell("in"); await hear("stays"); check(g.follows() and not g.net.alone(), "and it is still aboard"); tell("bye")


# --- 25: what each sees of the other: a cable's end in its hand, a case before it, and one body folding before the next stands up ---------------------------------------------

## The other changes: how long it is on its way from one whole body to the other, as it is seen here, and how low the old one had come before it went.
func _changes(to: String) -> void:
	var m := g.net.mate; check(await real(func() -> bool: return m._shape == to, 30.0), "the other becomes a %s" % to); var took := 0.0; var least := 9.0; var saw := 0 # By its own pictures: the ship's clock is the other's, and is set as word of it comes.
	while (m._old != "" or m.rising() > 0.0) and took < 3.5:
		await process_frame; took += g.get_process_delta_time(); saw += 1; if m._old == "walker": least = minf(least, m.walker.position.y - m._stood.origin.y)
		if saw % 12 == 0 and OS.has_environment("SHOTS"): _still("turns_%s_%02d" % [to, saw])
	check(took > 0.7 and took < 3.0 and saw > 3, "%s: it is to be seen changing for %.2f s, %d pictures" % [to, took, saw]); if to == "climber": check(least < -0.3, "its hull goes down by %.2f m first" % -least)
	await idle(0.5); check(m.at.distance_to(MillMap.place("printer", MillFirstSight.STANDS)) < 0.6 and (m.legs.visible if to == "climber" else m.walker.visible) and not (m.walker.visible if to == "climber" else m.legs.visible), "%s: one body, %.2f m from before the printer" % [to, m.at.distance_to(MillMap.place("printer", MillFirstSight.STANDS))]); _still("seen_" + to)
## And this one does.
func _turns(to: String) -> void: await put(MillMap.place("printer", Vector3(1.4, 0.05, 3.0))); await idle(0.5); g.ask("become", [to]); check(await real(func() -> bool: return g.sim.shape == to and g.shaping() <= 0.0 and g.climbing() == (to == "climber") and not g.first_sight.on(), 12.0), "a %s now" % to); await idle(0.5)
## The thing in the other's hands, as drawn here: each hand on it, and none of it in the hull.
func _bearing(t: MillItem) -> void:
	var m := g.net.mate; var worst := 0.0; for k in 2: if not m.grasp.holds[k].is_empty(): worst = maxf(worst, (m.walker.arms[k].fore as Node3D).to_global(Vector3(0, 0, -MillArms.FORE)).distance_to(m.grasp.wrist(k)[0]))
	check(m.grasp.thing == t and not m.grasp.holds[0].is_empty() and not m.grasp.holds[1].is_empty() and worst < 0.05, "both its hands are on it: %.3f m" % worst); var into := m._stands.affine_inverse() * t.model.global_transform; check(MillGrasp.clear_of(t.model.mesh.get_aabb(), into, MillGrasp.HULL, Vector3.FORWARD) <= 0.01, "and none of it is in its hull")

func _host_25() -> void:
	var s := g.sim; s.flags.climber = true; for id: String in ["pilot"]: give(id, "Canister")
	s.lever("pilot"); join("pilot", "printer"); var c: int = g.ropes.keys().back(); await _open(); await idle(1.0); await _turns("climber"); tell("one"); await hear("seen one"); await _turns("walker"); await hear("seen two")
	await put(MillMap.place("printer", Vector3(-2.2, 0.05, 6.6))); await face(MillMap.place("printer", MillFirstSight.STANDS) + Vector3(0, 0.6, 0)); tell("yours"); await _changes("climber"); tell("seen three"); await _changes("walker")
	# A case in the other's hands, and the end of a cable.
	var n: int = s.add("JunkCase", MillMap.place("printer", Vector3(1.0, 0.5, 6.5))); g._embody(n); await idle(1.0); tell("there", str(n)); await hear("case"); await idle(1.0); await face((g.things[n] as MillItem).global_position); await idle(0.3); _bearing(g.things[n]); _still("case"); tell("case seen"); s.unplug(c, 1); await idle(0.5); tell("end", str(c)); await hear("has end"); await idle(1.0); var m := g.net.mate; var plug: Node3D = (g.ropes[c] as MillRope).plugs[1]; var at := m._stands.affine_inverse() * plug.global_position
	check(at.z < -0.85 and at.y > 0.5 and at.y < 1.2, "the end is before its chest: %s" % at); await put(m.at - m._stands.basis.z * 2.6 + m._stands.basis.x * 0.5); await face(plug.global_position); await idle(0.3); _still("end"); tell("end seen"); await hear("bye")

func _guest_25() -> void:
	await _aboard(true, false); await put(MillMap.place("printer", Vector3(-2.5, 0.05, 6.0))); await face(MillMap.place("printer", MillFirstSight.STANDS)); await _changes("climber"); await hear("one"); tell("seen one"); await _changes("walker"); tell("seen two")
	await hear("yours"); await _turns("climber"); await hear("seen three"); await _turns("walker")
	var n := int(await hear("there")); await real(func() -> bool: return g.things.has(n), 8.0); await idle(0.5); await put((g.things[n] as MillItem).position + Vector3(0, 0.05 - (g.things[n] as MillItem).position.y, 1.4)); await face((g.things[n] as MillItem).to_global((g.things[n] as MillItem).center_of_mass)); await idle(0.4); await click(); await idle(0.8); check(g.carrying == n, "a case in hand: %s" % g.look); tell("case", str(n)); await hear("case seen"); g.let_go()
	var c := int(await hear("end")); await idle(1.5); var plug: Node3D = (g.ropes[c] as MillRope).plugs[1]; await put(plug.global_position * Vector3(1, 0, 1) + Vector3(0, 0.05, 1.3)); await face(plug.global_position); await idle(0.4); await click(); await idle(0.8); check(g.holding == [c, 1], "an end in hand: %s" % g.look); tell("has end"); await hear("end seen"); tell("bye")


# --- 26: the operator's cabin, with only the second droid in it: that it was there counts, and the set it hangs back up hangs ------------------------------------------------

func _host_26() -> void:
	await _open(); check(not g.sim.flags.has("cab_in"), "nobody has been in the cabin"); tell("go"); check(await real(func() -> bool: return g.sim.flags.has("cab_in"), 30.0), "the other is in the cabin, and the ship knows"); check(g.body.position.distance_to(MillCabin.AT) > 5.0, "this one is not")
	var n: int = g.things.keys().filter(func(id: int) -> bool: return (g.things[id] as MillItem).kind == MillCabin.BREATHER)[0]; var t: MillItem = g.things[n]; t.global_position = MillCabin.HOOK * Vector3(1, 0, 1) + Vector3(1.4, 8.35, 2.0); t.linear_velocity = Vector3.ZERO; await idle(2.0); tell("set", str(n)); # Carried along the walks, as it would be.
	await hear("has it"); check(not g.sim.flags.has("sets"), "it does not hang yet")
	tell("hang it"); check(await real(func() -> bool: return g.sim.flags.has("sets"), 30.0), "the other let go of it by its hook, and there it hangs: %s" % t.position); check(t.position.distance_to(MillCabin.HOOK) < 0.05, "on the hook"); await hear("bye")

func _guest_26() -> void:
	await _aboard(true, false); await hear("go"); await put(Vector3(17.2, 8.25, 38.6)); check(await real(func() -> bool: return g.sim.flags.has("cab_in"), 20.0), "told so")
	var n := int(await hear("set")); var t: MillItem = g.things[n]; await put(Vector3(-18.6, 8.05, 3.0)); await idle(2.0); await face(t.to_global(t.center_of_mass)); await idle(0.5); await click(); await idle(0.8); check(g.carrying == n, "the set in hand: %s, at %s" % [g.look, t.position]); tell("has it"); await hear("hang it")
	await face(MillCabin.HOOK + Vector3(0, 0.2, 0)); await idle(2.0); check(g.carrying == n, "still in hand: %s" % t.position); await click(); check(await real(func() -> bool: return g.sim.flags.has("sets"), 20.0), "it hangs"); check(await real(func() -> bool: return t.position.distance_to(MillCabin.HOOK) < 0.05, 10.0), "and is seen to: %s" % t.position); tell("bye")

# --- a lamp of one's own ------------------------------------------------------------------------------------------

func _burns(n: int) -> bool: return g.lamps._lights.has(n) and (g.lamps._lights[n] as OmniLight3D).is_visible_in_tree()
func _host_lamp() -> void:
	await _lit(); await put(Vector3(-9.0, 0.05, 44.0)); g.yaw = PI; await _open(); var n := g.sim.add(MillLamps.KIND, Vector3(-9.0, 0.02, 47.0)); g._embody(n); var t: MillItem = g.things[n]; tell("lamp", str(n))
	check(await real(func() -> bool: return not _burns(n), 20.0), "the other one has put it out"); tell("dark"); check(await real(func() -> bool: return _burns(n), 20.0), "and lit it")
	check(await real(func() -> bool: return g.net.hands.item == n, 20.0) and _burns(n), "it is in the other's hand, alight"); tell("seen in hand"); await hear("put down"); check(await real(func() -> bool: return g.net.hands.item < 0, 10.0) and _burns(n), "and down again")
	# Each can put out what the other has lit, and nobody from across the hall.
	g.net.hands.item = -1; var was: float = g.sim.items[n].fuel; await put(t.position + Vector3(0, 0.05, 1.5)); await face(t.to_global(MillLamps.GLASS)); await idle(0.3); await tap(KEY_E); check(await until(func() -> bool: return not _burns(n), 3.0), "this one puts it out: %s, %s" % [was, g.look]); tell("out"); await hear("asked from afar"); await idle(2.0); check(not _burns(n), "and it is not lit from across the hall"); tell("still out"); await _same("lamp there"); await hear("end")
func _guest_lamp() -> void:
	await _aboard(); var n := int(await hear("lamp")); check(await real(func() -> bool: return g.things.has(n) and _burns(n), 15.0), "it is there, alight"); var t: MillItem = g.things[n]; await put(t.position + Vector3(0, 0.05, 1.5)); await face(t.to_global(MillLamps.GLASS)); await idle(0.4)
	await tap(KEY_E); check(await until(func() -> bool: return not _burns(n), 0.5), "out at once: %s" % [g.look]); await hear("dark"); await idle(0.5); await tap(KEY_E); check(await until(func() -> bool: return _burns(n), 0.5), "and on"); await idle(1.0)
	await click(); await idle(0.5); check(g.carrying == n and _burns(n), "in hand"); await hear("seen in hand"); g.let_go(); await idle(1.5); tell("put down")
	await hear("out"); check(await real(func() -> bool: return not _burns(n), 10.0), "the first has put it out"); await put(Vector3(-9.0, 0.05, 80.0)); await idle(1.5); g.net.ask("light", [n]); tell("asked from afar"); await hear("still out"); check(await real(func() -> bool: return not _burns(n), 5.0), "nor does it seem so here"); await _same("lamp there"); tell("end")

# --- walked into ---------------------------------------------------------------------------------------------------

const TALL: Array[String] = ["JunkRack", "JunkDrum", "Canister"]
func _host_brush() -> void:
	await _lit(); await put(Vector3(-6.0, 0.05, 40.0)); await _open()
	for kind in TALL:
		var n := g.sim.add(kind, Vector3(-9.0, 0.02, 50.0)); g._embody(n); var t: MillItem = g.things[n]; await idle(1.0); var up := t.global_basis.y; var from := t.position; var least := 1.0; tell(kind, str(n))
		while not FileAccess.file_exists(_dir + "/" + kind + " walked"): least = minf(least, t.global_basis.y.dot(up)); await process_frame
		check(least > 0.93, "%s stays up when the other walks into it: %.2f" % [kind, least]); check(t.position.distance_to(from) > 0.25, "and goes along: %.2f m" % t.position.distance_to(from)); t.position = Vector3(-3.0, 0.5, 60.0); t.linear_velocity = Vector3.ZERO; tell(kind + " seen")
	await hear("end")
func _guest_brush() -> void:
	await _aboard()
	for kind in TALL:
		var n := int(await hear(kind)); check(await real(func() -> bool: return g.things.has(n), 15.0), kind + " is there"); var t: MillItem = g.things[n]; await put(Vector3(-9.0, 0.05, 51.6)); g.yaw = 0.0; await idle(0.4); var up := t.global_basis.y; var from := t.position; var least := 1.0
		key(KEY_W, true); for k in 25: await idle(0.1); least = minf(least, t.global_basis.y.dot(up))
		key(KEY_W, false); for k in 15: await idle(0.1); least = minf(least, t.global_basis.y.dot(up))
		check(least > 0.93, "%s is seen to stay up: %.2f" % [kind, least]); check(t.position.distance_to(from) > 0.25, "and to go along: %.2f m" % t.position.distance_to(from)); tell(kind + " walked"); await hear(kind + " seen")
	tell("end")

# --- what the other one sees ----------------------------------------------------------------------------------------

func _host_seen() -> void:
	await _lit(); await put(Vector3(-9.6, 0.05, 12.0)); g.yaw = 0.0; g.sim.flags.climber = true; await _open(); check(g.seen.why == "" and not g.seen.visible, "nothing is sent for nothing"); check(not "cutter" in g.hud.aim[1], "and nothing is said"); tell("go"); await hear("walks", 90.0)
	g.sim.lever("hall"); await idle(2.0); g.dread._on = 1; g.dread.steal(); check(await real(func() -> bool: return not g.sim.bodies[1].armed, 10.0), "it is robbed"); check(await real(func() -> bool: return g.seen.why == "robbed", 5.0) and g.sim.armed, "and this one sees it")
	await idle(3.0); check(g.seen.visible and g.seen._picture.size == MillSeen.DOTS, "the picture is on show"); check("cutter" in g.hud.aim[1] and g.hud.aim[0] == g.sim.aim()[0], "who asks what there is to do is told of it too: %s" % [g.hud.aim]); _still("robbed"); check(await real(func() -> bool: return not g.seen.visible, 20.0), "and goes again"); tell("robbed")
	g.sim.lever("hall"); await hear("up the wall", 90.0); await idle(2.5); check(g.seen.why == "robbed", "another so soon is not sent"); g.seen.age = 9999.0; check(await real(func() -> bool: return g.seen.why == "climbs", 10.0), "what it sees from up there comes here"); await idle(3.0); _still("climbs")
	g.seen.age = 9999.0; await idle(3.0); check(g.seen.had.climbs == 1, "once"); tell("seen"); await hear("down", 90.0)
	await put(Vector3(-9.6, 0.05, 41.0)); g.seen.had.clear(); g.seen.age = 9999.0; tell("near"); await hear("up again", 90.0); await idle(2.5); check(g.seen.had.is_empty(), "who stands by it looks for itself"); tell("end")
func _guest_seen() -> void:
	await _aboard(); await hear("go"); await put(Vector3(-9.0, 0.05, 62.0)); g.yaw = PI; g.lamp.visible = true; await idle(0.5); tell("walks"); await real(func() -> bool: return not g.sim.armed, 30.0); await idle(0.4); _still("robbed"); await hear("robbed", 90.0); check(g.seen.why == "", "the one it happens to gets no picture of it")
	await put(Vector3(-13.0, 0.05, 40.0)); check(await machine("printer", Vector3(1.52, 1.0, 2.12), Vector3(1.0, 0, 3.4)), "at the printer"); await tap(KEY_E); await frames(6); await tap(KEY_1); await idle(4.5); check(g.climbing() and g.climb.grips, "six feet"); await _scale(); tell("up the wall"); await hear("seen", 90.0); check(g.seen.why == "", "nor of this")
	await put(Vector3(-13.6, 0.05, 45.0)); tell("down"); await hear("near", 90.0); await _scale(); tell("up again"); await hear("end")
func _scale() -> void:
	await put(Vector3(-13.6, 0.05, 45.0)); await idle(0.6); g.yaw = PI / 2; g.pitch = 0.0; key(KEY_W, true); check(await until(func() -> bool: return g.body.position.y > 2.6, 9.0), "up the wall: %s" % g.body.position); key(KEY_W, false)
