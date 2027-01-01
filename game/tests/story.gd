extends SceneTree
## What the ship remembers, and how the demo ends, without any pictures. godot --headless -s tests/story.gd
var _bad := 0
var _good := 0

func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)

func run(s: MillSim, seconds: float) -> void: for k in int(seconds * 10.0): s.step(0.1)
func said(s: MillSim) -> Array: return s.events.filter(func(e: Dictionary) -> bool: return e.what == "remember").map(func(e: Dictionary) -> String: return e.text)
func link(s: MillSim, a: String, b: String) -> void: var c := s.new_cable("power", 15.0); s.plug(c, 0, a, s.free_port(a)); s.plug(c, 1, b, s.free_port(b))
func line(id: String) -> String: return MillStory.LINES[id]

func _initialize() -> void:
	_order(); _once(); _any_order(); _hush(); _ends(); _aims(); _cold(); _onward(); print("STORY RULES %d good, %d wrong" % [_good, _bad]); quit(1 if _bad else 0)


## Each thing made whole brings its own line back, when it is done and not before.
func _order() -> void:
	var s := MillSim.new_game(); run(s, 2); ok(said(s).is_empty(), "nothing is remembered in the dark")
	s.plug(0, 1, "balcony", 0); run(s, 0.5); ok(said(s) == [line("wake")], "light, and the first line: %s" % [said(s)])
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	run(s, 0.5); ok(said(s).size() == 1, "a cold pilot says nothing"); s.lever("pilot"); run(s, 0.5); ok(said(s).back() == line("crew"), "the pilot wakes"); var back := MillSim.new(); ok(back.restore(JSON.parse_string(JSON.stringify(s.save()))) and back.story.last(back) == line("crew"), "whoever comes back hears it once more"); var low := MillSim.new_game(); ok(low.first_night() and low.aim()[0] == "Get some light", "up there: %s" % [low.aim()]); low.me.at = MillSim.WAKES_BELOW; ok(low.aim()[0] == "Start the generator", "and below: %s" % [low.aim()]); ok(not s.first_night(), "which is only until something is woken"); ok(MillSim.new_game().story.last(MillSim.new_game()) == "", "and nothing, where nothing was said")
	s.fit("hall", s.add("PartFuse", Vector3.ZERO)); run(s, 0.5); ok(said(s).back() == line("fuse"), "the fuse"); s.fit("coolant", s.add("Grip", Vector3.ZERO)); run(s, 0.5); ok(said(s).back() == line("grip"), "the grip")
	s.fit("drive", s.add("PartRelay", Vector3.ZERO)); run(s, 0.5); ok(said(s).back() == line("relay"), "the relay")
	for k in MillMap.CAR.size(): s.cut("car1", k, 9.0)
	run(s, 0.5); ok(said(s).back() == line("sled"), "the sled")
	for k in 3: s.unplug(1 + k, 1)
	run(s, 0.5); var n := said(s).size(); for k in 3: s.plug(1 + k, 1, "ring", k)
	run(s, 0.5); ok(said(s).size() == n + 1 and said(s).back() == line("leads"), "the leads")
	for f: Array in [["hauler", "hauler"], ["mill", "mill"], ["fed", "eats"], ["commons", "feeds"], ["row", "row"]]: s.flags[f[0]] = true; run(s, 0.5); ok(said(s).back() == line(f[1]), "then %s: %s" % [f[1], said(s).back()])
	# Here the works never ran, so the last two come together. With the ship eating, the last one waits: see _hush.
	# What became of the boats is for whoever goes and looks: see tests/pick.gd.
	var lines := MillStory.LINES.keys().filter(func(id: String) -> bool: return not id.begins_with("pick_")).size()
	s.flags.gate = true; s.flags[MillGate.SEEN] = true; s.gate.ring.strap = false; s.forty.open = 1.0; s.forty.up = MillForty.MANY; s.about.append_array([MillGate.AT + Vector3(0, MillGate.GALLERY, 6.0), MillGate.AT + Vector3(0, MillRing.WALK_Y, MillRing.WALK_Z)])
	for f: String in ["boot", "boot2", "cab_in", "sets"]: s.flags[f] = true
	link(s, "pilot", "intake"); s.on.intake = true; run(s, 0.5); ok(line("rings") in said(s), "the throat"); s.on.intake = false
	s.flags.gap = true; s.flags.crewlock = true; s.flags.dray = true; s.flags.ticker = true; s.flags.lain = true; s.flags.under = true; s.flags.brim = true; s.flags.gallery = true; s.flags.fuel = true; s.flags.lit = true; s.flags.sailed = true; s.flags.yards = true; s.flags.aboard = true; s.pot.jaws[0] = 1.0; s.flags.tuck = true; s.flags.given = true; s.flags.board = true; s.flags.bright = true; s.flags[MillParasol.SEEN] = true; s.flags.sitter = true; s.flags.nurse = true; s.about.append(MillParasol.AT + Vector3(39.7, 0, 0)); s.on.lamp = false; s.fire.cover = 1.0; s.fitted.lead = true; s.fire.out[MillFire.SPLIT] = true; run(s, 0.5); _all_of_her(s); s.flags.door = true; run(s, 0.5); ok(said(s).slice(-2) == [line("door"), line("quiet")] and said(s).size() == lines, "and all of it is told: %d of %d" % [said(s).size(), lines])
	# The ship does not say "I" until it has eaten again. That is where it turns out who you are.
	var i_am := RegEx.create_from_string("\\b(I|me|my)\\b"); for t: String in MillStory.LINES: var early: bool = t in ["wake", "crew", "fuse", "grip", "relay", "sled", "leads", "hauler", "mill", "gap", "crewlock", "dray", "ticker"]; if early: ok(i_am.search(line(t)) == null, "no I in " + t)
	ok(i_am.search(line("eats")) != null, "and then there is")


func _once() -> void:
	var s := MillSim.new_game(); s.plug(0, 1, "balcony", 0); run(s, 1); s.events.clear(); s.unplug(0, 1); run(s, 1); s.plug(0, 1, "balcony", 0); run(s, 1); ok(said(s).is_empty(), "said once only")
	var t := MillSim.new(); ok(t.restore(JSON.parse_string(JSON.stringify(s.save()))), "saved"); run(t, 1); ok(said(t).is_empty(), "and not again after loading")


## Whatever comes first is remembered first, and nothing waits on anything else.
func _any_order() -> void:
	var s := MillSim.new_game(); s.fit("drive", s.add("PartRelay", Vector3.ZERO)); run(s, 0.5); ok(said(s) == [line("relay")], "the relay before there is any light")


## The works are quiet when nothing that eats is at work. Lamps and the mill itself are not loud.
func _hush() -> void:
	var s := _late(); ok(not s.story.hushed(s), "loud while the ship eats"); for id: String in ["lance", "intake", "grinder"]: ok(not s.story.hushed(s), "and still, with %s on" % id); s.lever(id)
	# Out of doors again with the mill still stopped, the word is that the lance is dark, and why.
	var away := _late(); for f: String in ["ended", "rock", "gap"]: away.flags[f] = true
	away.lever("lance"); ok(away.aim()[0] == "Find a better rock" and not "still" in away.aim()[1], "with power it is only to be looked through: %s" % [away.aim()]); away.on.drive = false; away.spin = 0.0; run(away, 1); ok(away.aim()[0] == "Find a better rock" and "Mill 1 stands still" in away.aim()[1], "and with none that is said: %s" % [away.aim()])
	run(s, 0.5); ok(s.story.hushed(s) and s.working("commons") and s.bus(), "quiet, with the mill turning and the garden lit")
	ok(said(s).count(line("quiet")) == 1, "it says so once: %s" % [said(s)]); ok(not s.story.may_come(s), "but not with the garden lit"); s.lever("commons"); ok(s.story.may_come(s), "in the dark it may come")
	s.lever("lance"); ok(not s.story.may_come(s), "not while anything eats")
	var early := MillSim.new_game(); run(early, 1); ok(early.story.hushed(early) and said(early).is_empty() and not early.story.may_come(early), "a ship that has never been woken is quiet, and that is not the same")


func _ends() -> void:
	var s := _late(); for id: String in ["lance", "intake", "grinder", "commons"]: s.lever(id)
	run(s, 0.5); s.events.clear(); s.story.end(s); ok(s.flags.has("ended"), "it ends"); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "ended"), "and is told"); ok(not s.story.may_come(s), "and does not end twice"); s.events.clear(); s.story.end(s); ok(s.events.is_empty(), "not even when asked")
	ok(s.lever("lance") == "" and s.working("lance"), "the works start up again")


func _aims() -> void:
	var s := _late(); s.flags.erase("row"); s.flags.erase("door"); var a := s.aim()[0]; s.flags.row = true; var b := s.aim()[0]; s.flags.door = true; var c := s.aim()[0]; ok(a != b and b != c and c == "Stop the works", "%s, %s, %s" % [a, b, c])
	# What the creature has made off with is asked for only while everything else waits on it.
	s.armed = false; ok(s.aim()[0] == c, "without a cutter it still says what comes next: %s" % s.aim()[0]); s.flags.erase("commons"); ok(s.aim()[0] == "Find your cutter", "but not before anybody has got through: %s" % s.aim()[0]); s.flags.commons = true; s.armed = true
	for id: String in ["lance", "intake", "grinder"]: s.lever(id)
	var d := s.aim()[0]; s.lever("commons"); ok(d != c and s.aim()[0] == "Keep still", "%s, %s" % [d, s.aim()[0]]); s.flags.ended = true; ok(s.aim()[0] not in [c, d, "Keep still"], "and on: " + s.aim()[0])


## Everything there is to be found out aboard the Kettle, one thing after another.
func _all_of_her(s: MillSim) -> void:
	s.flags.cold = true; for x: Vector3 in [Vector3(0, 0, 2.75), Vector3(0, 0, -15.0), Vector3(40, 0, -16.0), Vector3(50, 0, -16.0)]: s.about = [MillKettle.AT + x] as Array[Vector3]; run(s, 0.2)
	s.about = [] as Array[Vector3]; s.kettle.floe.full.fill(0); s.kettle.ice.faces[MillKettle.STEEL].ice = 0.0; run(s, 0.2)
	for n: int in s.items: if s.items[n].kind == MillGarden.SEED: s.items[n].where = "world"
	s.garden.plots[0] = 1.0; run(s, 0.2)


func wants(s: MillSim) -> Array[String]: s.fire.lit = true; return s.aim()


## The Cold: what the ship says as each thing there is come upon, and what is wanted next.
func _cold() -> void:
	var s := _late(); for f: String in ["ended", "rock", "moved", "lit", "sailed", "yards", "aboard", "cast"]: s.flags[f] = true
	s.fire.lit = true; ok(wants(s)[0] != "Follow the boats", "nothing is known of where they went: %s" % [wants(s)]); s.flags.board = true; ok(wants(s)[0] == "Follow the boats", "and then it is: %s" % [wants(s)])
	s.voyage.here = "yards"; s.voyage.bound = "yards"; s.pot.where = MillPot.HOME; ok(wants(s)[0] == "Follow the boats", "at the Yards too, with all done there: %s" % [wants(s)]); s.flags.erase("cast"); ok(wants(s)[0] == "Cast something", "but not before: %s" % [wants(s)]); s.flags.cast = true
	s.voyage.here = MillVoyage.OUTER; s.voyage.bound = MillVoyage.OUTER; s.flags.cold = true; run(s, 0.5); ok(said(s).has(line("cold")), "it knows her"); ok(not said(s).has(line("kettle")), "and has not been aboard"); var a := wants(s); ok(a[0] == "Get aboard the Kettle", "%s" % [a])
	s.worn.append(MillMap.COAT); ok(wants(s)[0] == a[0] and wants(s)[1] != a[1], "in a coat, that is not what is wanting: %s" % [wants(s)])
	s.about = [MillKettle.AT + MillKettle.PORCH] as Array[Vector3]; run(s, 0.2); ok(s.flags.has("kettle") and said(s).back() == line("kettle"), "somebody at her hatch, whoever it is: %s" % [said(s).back()]); a = wants(s); ok(a[0] == "Get in", "%s" % [a])
	s.about = [MillKettle.AT + Vector3(0, 0, -15.0)] as Array[Vector3]; run(s, 0.2); ok(said(s).back() == line("lamp"), "in her mess: %s" % [said(s).back()]); a = wants(s); ok(a[0] == "See whose lamp that is", "%s" % [a])
	s.about = [MillKettle.AT + Vector3(40, 0, -16.0)] as Array[Vector3]; run(s, 0.2); ok(said(s).back() == line("beds"), "where they slept: %s" % [said(s).back()])
	s.about = [MillKettle.AT + Vector3(50, 0, -16.0)] as Array[Vector3]; run(s, 0.2); ok(said(s).back() == line("rooms"), "at the valves: %s" % [said(s).back()])
	for n in s.kettle.floe.full.size(): if MillFloe.holds(n): s.kettle.floe.full[n] = 0
	s.kettle.floe.turns += 1; run(s, 0.2); ok(s.kettle.fellow.free and said(s).back() == line("thaws"), "it is let out: %s" % [said(s).back()]); a = wants(s); ok(a[0] == "Clear her ways", "%s" % [a])
	s.kettle.floe.full.fill(0); s.kettle.ice.faces[MillKettle.STEEL].ice = 0.0; run(s, 0.2); ok(s.kettle.dry() and said(s).back() == line("ways"), "her ways are dry: %s" % [said(s).back()]); a = wants(s); ok(a[0] not in ["Clear her ways", "Look around"], "%s" % [a])
	ok(said(s).size() == said(s).reduce(func(d: Dictionary, t: String) -> Dictionary: d[t] = true; return d, {}).size(), "none of it twice"); var t := MillSim.new(); ok(t.restore(JSON.parse_string(JSON.stringify(s.save()))) and t.flags.has("m_ways"), "and it is kept")
	# Asleep at home, for as long as it takes to get there, nothing changes aboard her.
	var far := MillSim.new_game(); var was := far.kettle.floe.left(); var had := far.kettle.ice.faces[MillKettle.HATCH].ice; far.sleep.asleep = true; for k in 24 * 355: far.kettle.step(far, 3600.0)
	ok(far.kettle.floe.left() == was and not far.kettle.fellow.free and absf(far.kettle.ice.faces[MillKettle.HATCH].ice - had) < 5.0, "a year of nobody there is like any other: %d, %.2f and %.2f" % [far.kettle.floe.left(), had, far.kettle.ice.faces[MillKettle.HATCH].ice])


## Wherever she lies, one true next thing: what is open here, then where nobody has been, then what was left half done.
func _onward() -> void:
	var s := _late(); for f: String in ["ended", "rock", "moved", "lit", "sailed", "yards", "aboard", "cast", "board"]: s.flags[f] = true
	s.pot.where = MillPot.HOME; s.voyage.here = "shoal"; s.voyage.bound = "shoal"; ok(wants(s)[0] == "Follow the boats", "from the Shoal: %s" % [wants(s)])
	_all_of_her(s); s.flags.kettle = true; s.kettle.fellow.free = true; s.garden.sown = true
	for at: String in ["shoal", "yards", MillVoyage.OUTER]:
		s.voyage.here = at; s.voyage.bound = at; ok(wants(s)[0] not in ["Follow the boats", "Get aboard the Kettle"], "no aim for what is done, at %s: %s" % [at, wants(s)])
	s.flags.m_green = true; for at: String in ["shoal", "yards", MillVoyage.OUTER]:
		s.voyage.here = at; s.voyage.bound = at; s.garden.wet = 1.0; ok(wants(s)[0] == MillStory.NEXT.bright[0], "the light, at %s: %s" % [at, wants(s)])
	run(s, 0.3); ok(said(s).has(line("winks")), "and it is told of when it is known of")
	s.flags[MillVoyage.INNER] = true; s.voyage.here = "yards"; ok(wants(s)[0] == "Go back to the Parasol", "left half done: %s" % [wants(s)])
	s.voyage.here = MillVoyage.INNER; ok(wants(s)[0] == "Get aboard the Parasol", "and there it says what: %s" % [wants(s)])
	s.flags[MillParasol.SEEN] = true; s.parasol.door = 1.0; s.parasol.sitter.awake = true; s.parasol.nurse.home = true; s.flags.nurse = true
	for at: String in ["shoal", MillVoyage.INNER]: s.voyage.here = at; ok(wants(s)[0] == MillStory.NEXT.gate[0], "the call, at %s: %s" % [at, wants(s)])
	s.flags[MillVoyage.LAST] = true; s.voyage.here = "shoal"; ok(wants(s)[0] == "Let it knock", "the door first: %s" % [wants(s)])
	s.forty.open = 1.0; ok(wants(s)[0] == "Sit with them", "then who is in there: %s" % [wants(s)]); s.forty.up = MillForty.MANY; ok(wants(s)[0] == "Go back to the Turnstile", "then the ring: %s" % [wants(s)])
	s.gate.ring.strap = false; s.gate.ring.kelvin = 20.0; ok(wants(s)[0] == "Go back to the Gate", "then all of them: %s" % [wants(s)])
	s.forty.phase = MillForty.GONE; ok(wants(s)[0] == "The garden wants water", "and after: %s" % [wants(s)])
	for place: String in MillStory.NEXT: ok(MillVoyage.PLACES.has(place) and MillStory.NEXT[place].size() == 2, "%s is a place there is" % place)


## The hall as it is once everything has been done but the last thing.
func _late() -> MillSim:
	var s := MillSim.new_game(); s.plug(0, 1, "balcony", 0); for id: String in ["hall", "coolant", "drive"]: s.fitted[id] = true
	for f: String in ["balcony", "ground", "hall", "hauler", "mill", "fed", "open", "commons", "shoot", "row", "door"]: s.flags[f] = true
	for w: String in MillMap.WRECKS: for k in MillMap.CAR.size(): s.cut(w, k, 9.0)
	for k in 3: s.unplug(1 + k, 1)
	for k in 3: s.plug(1 + k, 1, "ring", k)
	for k in 2: s.fit("pilot", s.add("Canister", Vector3.ZERO))
	s.lever("pilot"); link(s, "pilot", "coolant"); s.valves = [4.0, 2.0, 0.0]; s.lever("coolant"); link(s, "post1", "drive"); s.on.drive = true; s.spin = 1.0; s.open = 1.0; run(s, 4); link(s, "post5", "lance"); link(s, "post5", "intake"); link(s, "post1", "grinder"); link(s, "post4", "commons")
	ok(s.working("commons"), "the garden lights come on with the power"); for id: String in ["lance", "intake", "grinder"]: var no := s.lever(id); ok(no == "", "%s on %s" % [id, no])
	run(s, 1); return s
