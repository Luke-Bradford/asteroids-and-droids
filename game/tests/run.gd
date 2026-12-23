extends SceneTree
## Rule tests. Run: godot --headless --path game -s tests/run.gd

## A test that crashes must count as failed, not quietly pass.
class ErrorCounter extends Logger:
	var count := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, type: int, _trace: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING: count += 1

var _failed := 0
var _checks := 0
var _errors := ErrorCounter.new()

func _initialize() -> void:
	OS.add_logger(_errors)
	for m in get_method_list():
		if (m.name as String).begins_with("test_"):
			var before := _failed; var checked := _checks; var errors := _errors.count
			call(m.name)
			if _errors.count > errors or _checks == checked: _failed += 1
			print("%s %s" % ["ok  " if _failed == before else "FAIL", m.name.trim_prefix("test_").replace("_", " ")])
	print("%d checks, %d failed" % [_checks, _failed])
	quit(1 if _failed else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok: _failed += 1; printerr("  failed: ", what)


func run(s: Sim, seconds: float, until := Callable(), dt := 0.1) -> bool:
	var t := 0.0
	while t < seconds:
		s.step(dt); t += dt
		if until.is_valid() and until.call(): return true
	return not until.is_valid()


func awake() -> Sim:
	var s := Sim.new(); s.restart_reactor(); s.wake(1); s.wake(2)
	return s


func fixed() -> Sim:
	var s := awake()
	for id in Sim.SYSTEMS: s.condition[id] = 100.0
	for id in Sim.POWERED: s.power[id] = 2
	return s


## Aim at any seam the lasers can reach and cut until the hold has what is wanted.
func cut(s: Sim, rock: Dictionary, ore: String, want: float) -> void:
	var waited := 0.0
	while s.stock(ore) < want and waited < 900.0:
		var aimed := false
		if not s.overheated and s.heat < 0.9:
			var muzzle := Vector3(0, 0, -14)
			for k in rock.seams.size():
				if rock.seams[k].left <= 0.0 or rock.seams[k].ore != ore: continue
				var p: Vector3 = s.rock_offset(rock) + s.rock_basis(rock) * RockShape.variant(rock.shape).surface(rock.seams[k].dir) * rock.radius
				var hit := s.trace(muzzle, (p - muzzle).normalized())
				if hit.get("rock", -1) == rock.id and s.seam_at(rock, hit.local) >= 0:
					s.circle(0); s.fire(p - muzzle, true); aimed = true; break
			if not aimed: s.fire(s.aim, false); s.circle(1)
		else: s.fire(s.aim, false)
		run(s, 0.5); waited += 0.5
	s.fire(s.aim, false); s.circle(0)
	run(s, 40.0)


func test_the_whole_demo_can_be_played_to_its_end() -> void:
	var s := Sim.new()
	check(s.directive()[0] == "Restart the reactor", "starts at the reactor")
	check(s.restart_reactor(), "reactor restarts")
	s.flags["seated"] = true
	check(s.wake(1) and s.wake(2), "droids wake")
	check(run(s, 240, func() -> bool: return s.online("scanner") and s.online("lasers") and s.online("tractor")), "droids repair everything offline by themselves")
	check(s.scan() and run(s, 30, func() -> bool: return s.flags.has("scanned")), "sweep completes")
	for need: Array in [["iron", 20.0], ["nickel", 10.0], ["crystal", 8.0]]:
		var tries := 0
		while s.stock(need[0]) < need[1] and tries < 6:
			tries += 1
			var best := {}
			for r in s.rocks:
				if r.known == 2 and r.kind != "wreck" and r.seams.any(func(m: Dictionary) -> bool: return m.ore == need[0] and m.left > 2.0):
					if best.is_empty() or s.rock_range(r) < s.rock_range(best): best = r
			if best.is_empty(): break
			s.set_power("engines", 3)
			check(s.set_course(best.id), "course to %s" % best.name)
			check(run(s, 400, func() -> bool: return s.course < 0), "arrives at %s" % best.name)
			cut(s, best, need[0], need[1])
		check(s.stock(need[0]) >= need[1], "enough %s" % need[0])
	check(s.order("array"), "array can be ordered")
	s.set_power("forge", 2)
	check(run(s, 600, func() -> bool: return s.built.has("array")), "droids haul the ore and the forge builds it")
	check(s.scan(true) and run(s, 30, func() -> bool: return s.flags.has("signal")), "deep sweep finds the transponder")
	check(s.set_course(s.rocks[-1].id) and run(s, 900, func() -> bool: return s.flags.has("wreck")), "reaches the other ship")
	check(s.hail() and s.flags.has("ending"), "hail ends the demo")
	print("     whole demo in %.0f simulated minutes" % (s.time / 60.0))


func test_nothing_changes_for_the_worse_while_the_player_does_nothing() -> void:
	var s := Sim.new(); var before := s.to_save()
	run(s, 1800, Callable(), 0.5)
	var a: Dictionary = JSON.parse_string(before); var b: Dictionary = JSON.parse_string(s.to_save())
	for key: String in ["condition", "hold", "power", "pos", "heat"]: check(str(a[key]) == str(b[key]), "%s unchanged after half an hour" % key)


func test_power_never_exceeds_what_the_reactor_gives() -> void:
	var s := awake()
	for id in Sim.POWERED: s.set_power(id, 4)
	check(s.demand() <= s.supply(), "demand %d within supply %d" % [s.demand(), s.supply()])
	check(not s.set_power("nonsense", 1), "unknown system refused")


func test_dormant_droids_need_the_reactor() -> void:
	var s := Sim.new()
	check(not s.wake(1), "cannot wake a droid with the reactor down")
	run(s, 30)
	check(s.droids[1].at == Layout.NODES["bay_2"], "dormant droids stay put")


func test_every_place_on_the_ship_can_be_reached() -> void:
	for id: String in Layout.NODES:
		check(Layout.route("bay_1", id).size() > 0, "route to %s" % id)
	for id: String in Layout.NODES:
		check(Layout.room_at(Layout.NODES[id]) != "" or id.begins_with("d_"), "%s is inside the ship" % id)
	for id in Sim.SYSTEMS: check(Layout.NODES.has(Layout.SYSTEM_NODES[id]), "%s has a work place" % id)


func test_droids_share_out_the_work() -> void:
	var s := awake(); run(s, 3)
	var a: String = s.droids[1].job.get("system", ""); var b: String = s.droids[2].job.get("system", "")
	check(a != "" and b != "" and a != b, "two droids pick different repairs (%s, %s)" % [a, b])


func test_orders_are_obeyed() -> void:
	var s := awake(); s.set_order(1, "hold"); run(s, 60)
	check(s.droids[1].job.is_empty(), "a droid told to stand by does nothing")
	check(s.send(1, "engines"), "but can still be sent"); run(s, 80)
	check(s.condition["engines"] >= 99.0, "and does the job it was sent for")
	s.set_order(1, "nonsense"); check(s.droids[1].order == "hold", "unknown order ignored")


func test_taking_over_a_droid_leaves_the_old_one_working() -> void:
	var s := awake()
	check(not Sim.new().take_over(1), "a dormant droid cannot be taken over")
	check(s.take_over(1) and s.player == 1, "player moves")
	run(s, 5)
	check(s.droids[1].job.is_empty() and not s.droids[0].job.is_empty(), "old body works, new one waits for the player")


func test_walking_the_spine_opens_no_side_doors() -> void:
	for z in range(40, 225, 5):
		for facing: float in [0.0, PI]:
			for id: String in Layout.DOORS:
				if not Layout.DOORS[id][2]: check(not Ship.wants_door(id, Vector2(0, z / 10.0), facing), "%s stays shut for someone walking past" % id)
	check(Ship.wants_door("forge", Vector2(-0.2, 16.0), PI / 2), "but opens for someone turning to it")
	check(Ship.wants_door("forge", Vector2(-2.2, 16.0), -PI / 2), "and for someone coming back out")


func test_ore_is_never_created_or_lost() -> void:
	var s := fixed(); s.set_power("forge", 0)
	s.hold["iron"] = 30.0; s.hold["nickel"] = 12.0; s.hold["crystal"] = 8.0
	s.order("array"); s.order("optics")
	for k in 200:
		run(s, 1.0)
		if absf(s.stock("iron") - 30.0) > 0.001: check(false, "iron is %.2f, not 30" % s.stock("iron")); return
	check(s.feed["iron"] >= 26.0, "enough was hauled for both orders (%.0f)" % s.feed["iron"])
	s.set_order(1, "hold"); check(absf(s.stock("iron") - 30.0) < 0.001, "still 30 after changing orders mid-haul")


func test_orders_cannot_promise_the_same_ore_twice() -> void:
	var s := fixed(); s.hold["iron"] = 19.0; s.hold["nickel"] = 9.0; s.hold["crystal"] = 9.0
	check(s.order("array"), "first order accepted")
	check(not s.order("optics") and not s.order("array"), "second refused: the iron is spoken for")


func test_lasers_overheat_and_recover_without_damage() -> void:
	var s := fixed(); s.fire(Vector3(0, 0, -1), true)
	check(run(s, 60, func() -> bool: return s.overheated), "holding the trigger overheats")
	check(run(s, 60, func() -> bool: return not s.overheated), "they cool even with the trigger held")
	check(s.condition["lasers"] == 100.0, "no damage done")


func test_the_laser_hits_exactly_what_is_drawn() -> void:
	for v in RockShape.VARIANTS:
		var shape := RockShape.variant(v)
		for k in 40:
			var d := Vector3(sin(k * 1.7), cos(k * 2.3), sin(k * 0.9 + 1.0)).normalized()
			var p := shape.surface(d)
			var from := p.normalized() * 4.0
			var t := shape.raycast(from, -p.normalized())
			if t < 0.0: check(false, "ray missed variant %d" % v); continue
			var hit := from - p.normalized() * t
			check(hit.length() >= p.length() - 0.02, "hit at or outside the drawn surface")
	check(RockShape.variant(0).raycast(Vector3(0, 0, 5), Vector3(0, 0, 1)) < 0.0, "a ray pointing away misses")


func test_the_ship_cannot_fly_into_a_rock() -> void:
	var s := fixed(); var r := s.rocks[0]; s.pos = r.pos + Vector2(0, 300); s.heading = 0.0; s.steer(1.0, 0.0)
	run(s, 60)
	check((s.pos - r.pos).length() >= r.radius * 1.3 + 31.0, "stopped short of the rock")


func test_circling_goes_all_the_way_round_facing_the_rock() -> void:
	var s := fixed(); s.rocks[0].known = 2; s.set_course(0); run(s, 200, func() -> bool: return s.course < 0)
	check(s.circle(1), "circling starts"); run(s, 12)
	var arm: Vector2 = s.pos - s.rocks[0].pos
	check(absf(wrapf(atan2(-arm.x, arm.y) - s.heading, -PI, PI)) < 0.1, "bow stays on the rock")
	var a := arm.angle(); run(s, 20)
	check(absf(wrapf((s.pos - s.rocks[0].pos).angle() - a, -PI, PI)) > 0.5, "and the ship moves round it")


func test_a_full_hold_can_always_be_emptied() -> void:
	var s := fixed(); s.hold["iron"] = Sim.HOLD_LIMIT; s.dump("iron")
	check(s.hold_total() == 0.0, "iron dumped"); s.dump("nonsense")


func test_a_save_comes_back_the_same() -> void:
	var s := fixed(); s.scan(); run(s, 20); s.hold["iron"] = 30.0; s.hold["crystal"] = 4.0; s.order("optics"); s.set_course(0); run(s, 25); s.take_over(2)
	var text := s.to_save(); var back := Sim.from_save(text)
	check(back != null, "save loads")
	if back == null: return
	var a: Dictionary = JSON.parse_string(text); var b: Dictionary = JSON.parse_string(back.to_save())
	for key: String in a: check(str(a[key]) == str(b[key]), "%s is unchanged: %s / %s" % [key, str(a[key]).left(300), str(b[key]).left(300)])


func test_broken_saves_are_refused() -> void:
	var good := awake().to_save()
	check(Sim.from_save(good) != null, "the untouched save is good")
	for bad: String in ["", "{", "[]", "null", "5", good.left(300)]: check(Sim.from_save(bad) == null, "refused: %s" % bad.left(12))
	var edits: Array[Callable] = [
		func(d: Dictionary) -> void: d.version = 2, func(d: Dictionary) -> void: d.erase("hold"), func(d: Dictionary) -> void: d.pos = ["a", 1],
		func(d: Dictionary) -> void: d.player = 9, func(d: Dictionary) -> void: d.course = 500, func(d: Dictionary) -> void: d.droids[0].at = [99, 99],
		func(d: Dictionary) -> void: d.droids[0].order = "dance", func(d: Dictionary) -> void: d.rocks.pop_back(), func(d: Dictionary) -> void: d.queue = [{"id": "gun"}],
		func(d: Dictionary) -> void: d.condition.erase("reactor"), func(d: Dictionary) -> void: d.droids = []]
	for k in edits.size():
		var d: Dictionary = JSON.parse_string(good); edits[k].call(d)
		check(Sim.from_save(JSON.stringify(d)) == null, "edit %d refused" % k)


## Godot draws only the side of a face whose corners run clockwise. Anything wound the
## other way shows its inside, which looks nearly right and is wrong everywhere.
func faces_out(mesh: ArrayMesh) -> bool:
	for k in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(k); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var i: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var wrong := 0
		for t in range(0, i.size(), 3):
			var face := (v[i[t + 2]] - v[i[t]]).cross(v[i[t + 1]] - v[i[t]])
			if face.length() > 0.000001 and face.dot(n[i[t]] + n[i[t + 1]] + n[i[t + 2]]) < 0.0: wrong += 1
		if wrong > 0: printerr("   %d of %d faces wrong" % [wrong, i.size() / 3]); return false
	return true


func test_every_shape_is_the_right_way_out() -> void:
	var m := StandardMaterial3D.new()
	var shapes := {"box": func(b: Batch) -> void: b.box(m, Kit.at(1, 2, 3, 20, 30, 40), Vector3(1, 2, 3), Color.WHITE),
		"cylinder": func(b: Batch) -> void: b.cyl(m, Kit.at(0, 1, 0, 0, 90), 0.5, 1.0, Color.WHITE),
		"pipe": func(b: Batch) -> void: b.pipe(m, PackedVector3Array([Vector3.ZERO, Vector3(0, 0, 2), Vector3(1, 1, 3)]), 0.1, Color.WHITE),
		"turned": func(b: Batch) -> void: b.lathe(m, Transform3D.IDENTITY, PackedVector2Array([Vector2(0.2, 0), Vector2(0.5, 0.3), Vector2(0.5, 1), Vector2(0.1, 1.2)]), Color.WHITE),
		"extrusion": func(b: Batch) -> void: b.extrude(m, Transform3D.IDENTITY, PackedVector2Array([Vector2(0, 0), Vector2(0, 1), Vector2(1, 1), Vector2(1, 0)]), 0.0, 1.0, Color.WHITE)}
	for name: String in shapes:
		var b := Batch.new(); (shapes[name] as Callable).call(b); var node := b.build(name)
		check(faces_out(node.mesh as ArrayMesh), name); node.free()
	for k in RockShape.VARIANTS:
		var mesh := RockView.mesh_of(k); check(faces_out(mesh), "rock %d" % k)
		var a := mesh.surface_get_arrays(0); var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var out := 0
		for i in p.size(): out += 1 if n[i].dot(p[i]) > 0.0 else 0
		check(out > p.size() * 0.97, "rock %d faces outward" % k)
