extends "res://tests/run.gd"
## Rule tests for the Works. Run: godot --headless --path game -s tests/works.gd

func _initialize() -> void:
	OS.add_logger(_errors)
	for m in get_method_list():
		if not (m.name as String).begins_with("works_"): continue
		var before := _failed; var checked := _checks; var errors := _errors.count
		call(m.name)
		if _errors.count > errors or _checks == checked: _failed += 1
		print("%s %s" % ["ok  " if _failed == before else "FAIL", m.name.trim_prefix("works_").replace("_", " ")])
	print("WORKS %d checks, %d failed" % [_checks, _failed]); quit(1 if _failed else 0)


## Walks a body along the routes open to it, at its own speed. False when there is no way.
func go(s: WorksSim, who: int, node: String) -> bool:
	if s.player != who and not s.become(who): return false
	var path := WorksMap.route(WorksMap.nearest(s.droids[who].at), node, s.kind_of(who).ways, s.open_doors())
	if path.is_empty(): return false
	for n in path:
		var gap: float = (WorksMap.NODES[n] as Vector3).distance_to(s.droids[who].at); s.droids[who].at = WorksMap.NODES[n]
		tick(s, gap / s.kind_of(who).speed)
	return true


func tick(s: WorksSim, seconds: float, until := Callable()) -> bool:
	var t := 0.0
	while t < seconds:
		s.step(0.1); t += 0.1
		if until.is_valid() and until.call(): return true
	return not until.is_valid()


func to_thing(s: WorksSim, who: int, id: String) -> bool:
	if not go(s, who, s.spec(id).node): return false
	var at: Vector3 = s.droids[who].at; var to: Vector3 = s.spec(id).at
	if at.distance_to(to) > 1.5: s.droids[who].at = to + (at - to).normalized() * 1.5; tick(s, at.distance_to(to) / 3.0)
	return true


## Gather until there is enough to make something, cutting the nearest reachable wreckage.
func gather(s: WorksSim, cost: Dictionary) -> bool:
	for tries in 60:
		if cost.keys().all(func(r: String) -> bool: return s.bag[r] >= cost[r]): return true
		if s.items.keys().any(func(i: String) -> bool: return s.items[i] > 0) and (s.carried() >= s.capacity() or cost.keys().all(func(r: String) -> bool: return s.bag[r] + s.items.keys().reduce(func(n: int, i: String) -> int: return n + s.items[i] * WorksPieces.ITEMS[i].raw.get(r, 0), 0) >= cost[r])):
			if s.bench_for(0) == "" and not to_thing(s, 0, "bench"): return false
			s.feed(0); continue
		if s.droids[0].charge < 5.0:
			if not go(s, 0, "dock_r"): return false
			while s.recharge(0, 0.1): tick(s, 0.1)
		var best := -1; var far := INF
		for k in s.scrap.size():
			if not s.scrap[k].left or s.scrap[k].has("thing"): continue
			if not cost.keys().any(func(r: String) -> bool: return s.bag[r] < cost[r] and s.scrap[k].gives.has(r)): continue
			var path := WorksMap.route(WorksMap.nearest(s.droids[0].at), WorksMap.nearest(s.scrap[k].at), s.kind_of(0).ways, s.open_doors())
			if not path.is_empty() and WorksMap.length(path) < far: far = WorksMap.length(path); best = k
		if best < 0 or not go(s, 0, WorksMap.nearest(s.scrap[best].at)): return false
		s.droids[0].at = s.scrap[best].at
		while s.scrap[best].left:
			s.cut(0, best, 0.1); tick(s, 0.1)
			if s.carried() >= s.capacity() or s.droids[0].charge < 3.0: break
	return false


func need(s: WorksSim, part: String, count: int) -> bool:
	while (s.cable if part == "cable" else float(s.parts[part])) < count:
		if not s.can_make(part) and not gather(s, WorksSim.PARTS[part].cost): return false
		if s.bench_for(0) == "" and not to_thing(s, 0, "bench"): return false
		if not s.make(0, part): return false
	return true


func mend(s: WorksSim, id: String, who := 0) -> bool:
	for p: String in s.spec(id).get("parts", {}):
		if not need(s, p, s.spec(id).parts[p]): return false
	return to_thing(s, who, id) and s.fit(who, id)


func line(s: WorksSim, a: String, b: String, who := 0) -> bool:
	var long := s.plug_length(a, b, who)
	return long < WorksSim.MAX_CABLE and need(s, "cable", ceili(long)) and to_thing(s, who, a) and to_thing(s, who, b) and s.connect_cable(who, a, b)


func fuel(s: WorksSim, tank: String, gen: String, want: float) -> bool:
	for k in 40:
		if s.things[gen].fuel >= want: break
		if not to_thing(s, 0, tank): return false
		tick(s, 60.0, func() -> bool: s.drain(0, tank, 0.1); return s.can >= minf(59.0, want))
		if not to_thing(s, 0, gen): return false
		while s.refuel(0, gen, 0.1): tick(s, 0.1)
	return s.things[gen].on or s.toggle(gen)


func to_street(s: WorksSim) -> bool:
	return line(s, "rtg", "hatch") and s.open_door(0, "hatch") and tick(s, 8, func() -> bool: return s.things.hatch.open) and go(s, 0, "grille") and hold(s, 0, "grille")


func hold(s: WorksSim, who: int, id: String) -> bool:
	return tick(s, 90, func() -> bool: s.cut(who, s.block(id), 0.1); return s.things[id].done)


func test_none() -> void: pass


func works_the_whole_stretch_can_be_brought_back() -> void:
	var s := WorksSim.new()
	check(to_street(s), "out of the dock, along the lane, into Main Street")
	check(mend(s, "street_box") and fuel(s, "tram_tank", "cart", 50) and line(s, "cart", "street_box") and s.lit("street"), "Main Street is lit")
	check(mend(s, "annex_door") and tick(s, 8, func() -> bool: return s.things.annex_door.open), "Annex 4 opens")
	check(mend(s, "annex_box") and line(s, "annex_door", "annex_box") and s.lit("annex"), "the annex has power")
	check(mend(s, "relay") and tick(s, 3, func() -> bool: return s.joined().has("annex")), "and joins the link")
	check(mend(s, "hauler_dock") and tick(s, 8, func() -> bool: return s.droids[1].awake), "the hauler wakes")
	check(mend(s, "plant") and fuel(s, "main_tank", "plant", 100) and s.net_of("plant").supply > 40.0, "the plant runs")
	check(to_thing(s, 1, "debris") and hold(s, 1, "debris"), "the hauler clears the passage")
	check(mend(s, "welder_dock") and tick(s, 8, func() -> bool: return s.droids[2].awake), "the welder wakes")
	check(need(s, "plate", 1) and need(s, "pipe", 1) and to_thing(s, 2, "leak") and s.fit(2, "leak"), "and seals the main, out of anyone else's reach")
	check(mend(s, "pump") and s.toggle("pump") and s.working("pump"), "the pump runs")
	check(mend(s, "hall_door") and tick(s, 8, func() -> bool: return s.things.hall_door.open), "the hall opens")
	check(mend(s, "hall_box") and line(s, "hall_door", "hall_box") and s.live("hall_box"), "the hall has power")
	check(mend(s, "hall_relay") and mend(s, "canary_dock") and tick(s, 8, func() -> bool: return s.droids[3].awake), "the probe wakes")
	check(to_thing(s, 0, "jam") and hold(s, 0, "jam"), "the slab is cut free")
	check(line(s, "hall_box", "jaw_box", 3), "the probe carries a line across the broken catwalk")
	check(s.working_crusher(), "nothing is left wrong: %s" % str(s.crusher_faults()))
	s.pull(5); check(tick(s, 60, func() -> bool: return s.lever == 0) and not s.flags.has("crushing"), "starting it with everything else on trips the breaker")
	check(mend(s, "tram_pack") and line(s, "tram_pack", "street_box"), "the tram's pack is wired in")
	for id: String in ["street_lights", "annex_lights", "fab"]: s.toggle(id)
	fuel(s, "main_tank", "plant", 100); fuel(s, "tram_tank", "cart", 60)
	s.pull(5); check(tick(s, 60, func() -> bool: return s.flags.has("crushing")), "with load shed, it comes up to speed (%.0f of %.0f kW)" % [s.net_of("crusher").demand, s.net_of("crusher").supply])
	print("     brought back in %.0f simulated minutes, %d of %d pieces of wreckage used" % [s.time / 60.0, s.scrap.filter(func(k: Dictionary) -> bool: return not k.left).size(), s.scrap.size()])


func works_dwelling_at_the_bad_speed_trips_the_crusher() -> void:
	var s := WorksSim.new()
	for id: String in s.things: s.things[id].merge({"fitted": true, "done": true, "open": true, "on": true}, true)
	for id: String in ["cart", "plant"]: s.things[id].fuel = 120.0
	for id: String in ["street_lights", "annex_lights", "fab", "hall_lights"]: s.things[id].on = false
	for c: Array in [["cart", "street_box"], ["tram_pack", "street_box"], ["annex_door", "annex_box"], ["hall_door", "hall_box"], ["hall_box", "jaw_box"]]: s.cables.append({"a": c[0], "b": c[1], "long": 1.0, "path": [] as Array[String]})
	s._dirty = true; s.pull(3)
	check(tick(s, 60, func() -> bool: return s.lever == 0 and s.spin > 0.4), "three-fifths shakes it loose")
	check(tick(s, 30) and s.spin == 0.0 and s.working_crusher(), "nothing is broken by it")
	s.pull(5); check(tick(s, 60, func() -> bool: return s.flags.has("crushing")), "and going straight through works")


func works_it_never_becomes_impossible() -> void:
	# Spend everything as foolishly as possible, then check it can all be got back.
	var s := WorksSim.new(); to_street(s); fuel(s, "tram_tank", "cart", 60)
	for k in 400:
		if not s.can_make("cable") and not gather(s, WorksSim.PARTS.cable.cost): break
		go(s, 0, "dock_b"); s.make(0, "cable")
	check(s.cable > 200.0, "everything was turned into cable (%d m)" % int(s.cable))
	go(s, 0, "dock_b"); s.unmake(0, "cable"); check(s.can_make("fuse") and s.make(0, "fuse"), "cable can be broken down into what is needed")
	s.things.tram_tank.fuel = 0.0; s.things.cart.fuel = 0.0; s.can = 0.0; s.droids[0].charge = 0.0
	tick(s, 60); check(s.things.tram_tank.fuel >= 20.0, "an empty tank seeps back")
	go(s, 0, "dock_r"); check(s.recharge(0, 1.0), "and the isotope cell always gives charge")


func works_there_is_plenty_of_wreckage() -> void:
	var want := {"metal": 0, "wire": 0, "chips": 0}; var have := want.duplicate()
	for id: String in WorksMap.THINGS:
		for p: String in WorksMap.THINGS[id].get("parts", {}):
			for r: String in WorksSim.PARTS[p].cost: want[r] += WorksSim.PARTS[p].cost[r] * WorksMap.THINGS[id].parts[p]
	for s in WorksMap.scrap():
		for r: String in s.gives: have[r] += s.gives[r]
	for r: String in want: check(have[r] >= want[r] * 1.6, "%s: %d for a need of %d" % [r, have[r], want[r]])


func works_overload_stops_the_line_and_shedding_restores_it() -> void:
	var s := WorksSim.new(); to_street(s); mend(s, "street_box"); fuel(s, "tram_tank", "cart", 60); line(s, "cart", "street_box")
	check(s.lit("street"), "14 kW carries the street"); s.things.annex_box.fitted = true; s.things.pump.fitted = true; s.things.leak.done = true; s.things.pump.on = true
	s.cables.append({"a": "annex_door", "b": "annex_box", "long": 5.0, "path": [] as Array[String]}); s._dirty = true
	check(not s.live("street_lights"), "the pump is too much for it"); s.toggle("pump"); check(s.live("street_lights"), "switching it off brings the lights back")
	var before: float = s.things.cart.fuel; tick(s, 60); check(s.things.cart.fuel < before, "power burns fuel")
	s.toggle("street_lights"); s.toggle("annex_lights"); s.things.fab.on = false; s._dirty = true; before = s.things.cart.fuel; tick(s, 60); check(s.things.cart.fuel == before, "but nothing drawn, nothing burned")


func works_each_body_can_do_what_the_others_cannot() -> void:
	var all := {}
	for id: String in WorksMap.THINGS: all[id] = true
	for t: Array in [["debris", 1, 0], ["leak", 2, 0], ["jaw_box", 3, 0], ["lane_c", 0, 1]]:
		var node: String = WorksMap.THINGS[t[0]].node if WorksMap.THINGS.has(t[0]) else t[0]; var s := WorksSim.new()
		check(not WorksMap.route("sp_c", node, s.kind_of(t[1]).ways, all).is_empty(), "%s can get to %s" % [s.droids[t[1]].name, t[0]])
	var s := WorksSim.new()
	for d in s.droids: d.awake = true
	check(WorksMap.route("st_60", "lane_c", s.kind_of(1).ways, all).is_empty(), "the hauler does not fit the lanes")
	check(WorksMap.route("gal", "deck", s.kind_of(0).ways, all).is_empty(), "only the probe crosses the gap")
	s.droids[0].at = WorksMap.NODES.sp_d; check(not hold(s, 0, "debris") and s.scrap[s.block("debris")].pieces.count(false) >= 3, "the repair unit strips the ceiling, but cannot shift its beams"); s.droids[1].at = WorksMap.NODES.sp_d; check(hold(s, 1, "debris"), "and the hauler can")
	s.droids[1].at = WorksMap.NODES.st_70; s.parts.fuse = 1; check(not s.fit(1, "street_box"), "the hauler cannot fit a fuse")


func works_droids_left_alone_are_useful() -> void:
	var s := WorksSim.new(); to_street(s); s.droids[1].awake = true; s.droids[1].at = WorksMap.NODES.st_80; s.give_order(1, "gather")
	var before := s.carried(); tick(s, 120); check(s.carried() > before + 10, "a hauler told to gather brings in scrap (%d)" % (s.carried() - before))
	s.give_order(1, "follow"); go(s, 0, "st_137"); tick(s, 90); check((s.droids[1].at as Vector3).distance_to(s.droids[0].at) < 22.0, "and follows when told")


func works_cable_comes_back_when_unplugged() -> void:
	var s := WorksSim.new(); var had := s.cable; line(s, "rtg", "hatch"); check(s.cable < had, "a line uses cable")
	check(s.unplug(0, "hatch") and is_equal_approx(s.cable, had) and not s.live("hatch"), "unplugging returns all of it")


func works_saves_come_back_and_broken_ones_do_not() -> void:
	var s := WorksSim.new(); to_street(s); mend(s, "street_box"); fuel(s, "tram_tank", "cart", 60); line(s, "cart", "street_box"); s.become(0)
	var text := s.to_save(); var b := WorksSim.from_save(text); check(b != null and b.lit("street") and JSON.stringify(JSON.parse_string(b.to_save())) == JSON.stringify(JSON.parse_string(text)), "a real save comes back the same")
	for bad: String in ["", "{}", "[]", text.left(400), WorksSim.new().to_save().replace("\"works\":2", "\"works\":3")]: check(WorksSim.from_save(bad) == null, "refused: %s" % bad.left(14))
	for edit: Callable in [func(d: Dictionary) -> void: d.player = 3, func(d: Dictionary) -> void: d.bag.metal = -5, func(d: Dictionary) -> void: d.things.erase("cart"), func(d: Dictionary) -> void: d.cables = [{"a": "x"}], func(d: Dictionary) -> void: d.droids[0].at = [0], func(d: Dictionary) -> void: d.scrap = []]:
		var d: Dictionary = JSON.parse_string(text); edit.call(d); check(WorksSim.from_save(JSON.stringify(d)) == null, "an edited save is refused")


func works_things_come_apart_a_piece_at_a_time() -> void:
	for model: String in WorksPieces.MODELS:
		var list := WorksPieces.of(model); var off := {}
		for turn in list.size():
			for p in list.size():
				if not off.has(p) and (list[p].on as Array).all(func(o: int) -> bool: return off.has(o)): off[p] = true
		check(off.size() == list.size(), "%s can be taken apart completely (%d pieces, %d fixings)" % [model, list.size(), list.reduce(func(n: int, p: Dictionary) -> int: return n + p.holds.size(), 0)])
	var s := WorksSim.new(); var k := s.scrap.find_custom(func(w: Dictionary) -> bool: return w.model == "rack"); s.droids[0].at = s.scrap[k].at
	check(s.lift(0, k, 0) == "" and s.stuck(0, k, 0) == "Still held", "a clipped loom does not just lift off"); check(s.lift(0, k, 1) == "" and s.stuck(0, k, 1) == "Something is lying on it", "nor does what is under it")
	check(not s.undo(0, k, 0, 0, 0.1), "a fixing takes work"); check(s.undo(0, k, 0, 0, 5.0) and s.undo(0, k, 0, 1, 5.0), "then gives")
	var before := s.carried(); var got := s.lift(0, k, 0); check(got == "loom" and s.items.loom == 1 and s.carried() == before + 3, "and the loom is in hand, whole"); check(not s.covered(k, 1), "which uncovers the rest")
	s.droids[0].at = WorksMap.NODES.st_80; check(s.feed(0) == 0, "nothing is ground up away from a bench"); s.droids[0].at = WorksMap.NODES.dock_b; check(s.feed(0) == 1 and s.items.loom == 0 and s.carried() == before + 3, "a bench turns it to wire")
	var whole := 0
	for j in s.scrap.size():
		for p in WorksPieces.of(s.scrap[j].model).size():
			if WorksPieces.sound(j, p, WorksPieces.of(s.scrap[j].model)[p].item): whole += 1
	check(whole > 12 and whole < 50, "some pieces are still sound and can be used as they are (%d)" % whole)
	var back := WorksSim.from_save(s.to_save()); check(back != null and not back.scrap[k].pieces[0] and back.scrap[k].pieces[1] and back.scrap[k].left, "half-stripped wreckage is saved as it stands")
