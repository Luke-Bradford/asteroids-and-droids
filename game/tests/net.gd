extends SceneTree
## Two droids in one set of rules, and what may be said between two machines, without any pictures. godot --headless -s tests/net.gd
var _bad := 0
var _good := 0

func ok(is_so: bool, what: String) -> void:
	if is_so: _good += 1
	else: _bad += 1; print("FAIL ", what)

func _initialize() -> void:
	_bodies(); _kept(); _asks(); _poses(); _news(); _moves(); _changes(); _packs(); await _line(); await _way(); print("NET RULES %d good, %d wrong" % [_good, _bad]); quit(1 if _bad else 0)


# --- two bodies, one ship -----------------------------------------------------------------------------------------

func _bodies() -> void:
	var s := MillSim.new_game(); var a := s.add("Canister", Vector3.ZERO); var b := s.add("PartFuse", Vector3.ZERO); ok(s.stow(b) == "", "the ship's own droid puts a fuse on its back"); s.acting = 1; ok(s.tray().is_empty(), "the other has nothing on its back"); ok(s.stow(a) == "" or s.items[a].where == "world", "and its own room"); var c := s.add("PartRelay", Vector3.ZERO); ok(s.stow(c) == "", "it can put a relay there"); ok(c in s.tray() and not b in s.tray(), "where only it can get at it"); s.acting = 0; ok(b in s.tray() and not c in s.tray(), "and the first still has its fuse")
	s.acting = 1; s.disarm(Vector3.ZERO); ok(not s.armed, "one loses its cutter"); s.acting = 0; ok(s.armed, "and the other does not"); ok(s.events.back().by == 1, "and it is said whose it was")
	s.acting = 1; s.worn.append("PartDrill"); s.shape = "climber"; s.acting = 0; ok(s.worn.is_empty() and s.shape == "walker", "nor do they share a shape or what they wear")
	var n := s.sawn(); s.acting = 1; ok(s.sawn() == n, "each cuts at its own cut"); s.acting = 0


## The other droid is in the saved game, and nonsense about it is not let in.
func _kept() -> void:
	var s := MillSim.new_game(); s.acting = 1; s.shape = "climber"; s.armed = false; s.me = {"at": Vector3(1, 2, 3), "yaw": 0.5, "pitch": 0.1}; var c := s.add("PartRelay", Vector3.ZERO); s.stow(c); s.acting = 0; var d := s.save(); var t := MillSim.new(); t.start(); ok(t.restore(JSON.parse_string(JSON.stringify(d))), "a game with two in it is read back"); ok(t.bodies[1].shape == "climber" and not t.bodies[1].armed and t.bodies[1].me.at.is_equal_approx(Vector3(1, 2, 3)), "and the other is as it was"); t.acting = 1; ok(t.tray() == [c], "with what it carried")
	var old := d.duplicate(true); old.erase("mate"); t = MillSim.new(); t.start(); ok(t.restore(old), "a game from before there were two is still read")
	for bad: Variant in [{}, 7, {"shape": "tank", "armed": true, "worn": [], "me": [[0, 0, 0], 0, 0]}, {"shape": "walker", "armed": 1, "worn": [], "me": [[0, 0, 0], 0, 0]}, {"shape": "walker", "armed": true, "worn": ["Rubble"], "me": [[0, 0, 0], 0, 0]}, {"shape": "walker", "armed": true, "worn": [], "me": [[0, NAN, 0], 0, 0]}]:
		var e := d.duplicate(true); e.mate = bad; t = MillSim.new(); t.start(); ok(not t.restore(e), "but not one with nonsense for a mate: %s" % [bad])


# --- what may be said ---------------------------------------------------------------------------------------------

func _asks() -> void:
	var s := MillSim.new_game(); var n := s.add("Canister", Vector3.ZERO); var here := Transform3D(Basis(), Vector3(1, 1, 20))
	for good: Array in [["lever", ["pilot"]], ["plug", [0, 1, "balcony", 0]], ["unplug", [0, 1]], ["free", []], ["fit", ["pilot", n]], ["stow", [n]], ["drop", [n, here, Vector3(0, 1, 4)]], ["become", ["climber"]], ["make", ["PartFuse"]], ["fix", [n, here, [[Vector3.ZERO, Vector3.UP, -1]]]], ["go", [0]], ["notice", ["row"]], ["reel_take", []], ["reel_fast", [Vector3(120, 10, 44)]], ["reel_free", []], ["reel_in", []], ["reel_mind", [MillReel.HAULS]]]: ok(MillWire.may_ask(good[0], good[1], s), "may be asked: %s" % good[0])
	for bad: Array in [["quit", []], ["free", [1]], [7, []], ["lever", "pilot"], ["lever", ["../x"]], ["lever", [4]], ["plug", [0, 2, "balcony", 0]], ["plug", [99, 0, "balcony", 0]], ["plug", [0, 1, "balcony", -1]], ["fit", ["pilot", 999999]], ["fit", ["pilot", 1.0]], ["drop", [n, Transform3D(Basis(), Vector3(NAN, 0, 0)), Vector3.ZERO]], ["drop", [n, Transform3D(Basis().scaled(Vector3.ONE * 5), Vector3.ZERO), Vector3.ZERO]], ["drop", [n, here, Vector3(0, 900, 0)]], ["become", ["god"]], ["make", ["Crate"]], ["go", [77]], ["notice", ["ended"]], ["fix", [n, here, [[Vector3.ZERO, Vector3.ZERO, -1]]]], ["fix", [n, here, [[Vector3.ZERO, Vector3.UP, 999999]]]], ["save", []], ["restore", [{}]], ["reel_take", [1]], ["reel_fast", []], ["reel_fast", [Vector3(NAN, 0, 0)]], ["reel_fast", [[1, 2, 3]]], ["reel_mind", [-1]], ["reel_mind", ["in"]], ["reel_mind", [1.5]]]: ok(not MillWire.may_ask(bad[0], bad[1], s), "may not: %s %s" % bad)


func _poses() -> void:
	var s := MillSim.new_game(); var p := MillWire.pose_of(Vector3(1, 0, 20), 0.4, 0.1, Basis.IDENTITY, true); ok(MillWire.is_pose(p, s), "a droid stands")
	for k: Array in [["at", Vector3(INF, 0, 0)], ["at", [1, 2, 3]], ["yaw", NAN], ["yaw", "north"], ["up", Quaternion(0, 0, 0, 0)], ["lamp", 1], ["hold", [1]], ["hold", ["x", Transform3D()]], ["end", [0, 5, Transform3D()]], ["end", [99, 0, Transform3D()]], ["cut", ["wall", 0, Vector3.ZERO, 0]], ["cut", ["steel", 0, Vector3(NAN, 0, 0), 0]], ["grip", [9, 1.0]], ["push", [1, Vector3(9, 0, 0), 1.0]], ["lay", Vector2(NAN, 0)], ["sled", [1, 2]]]: var q := p.duplicate(); q[k[0]] = k[1]; ok(not MillWire.is_pose(q, s), "but not with %s for %s" % [k[1], k[0]])


func _news() -> void:
	var s := MillSim.new_game(); var n := s.add("Canister", Vector3.ZERO); var told := MillWire.news([{"what": "lever", "machine": "pilot", "by": 1}, {"what": "apart", "item": 5000, "got": {"metal": 2}, "made": [n]}, {"what": "remember", "id": "wake", "text": "Anything at all"}, {"what": "trip", "asked": 9.0, "had": 6}], s); ok(told.size() == 4 and told[0].by == 1, "news is told: %d" % told.size()); ok(told[2].text == MillStory.LINES.wake, "and a memory is in the ship's own words, not in the other machine's")
	ok(MillWire.news([{"what": "format"}, {"what": "lever"}, {"what": "lever", "machine": "x"}, 4, {"what": "apart", "item": 1, "got": {"gold": 2}, "made": []}, {"what": "gave", "at": Vector3(NAN, 0, 0)}, {"what": "halted", "why": "x".repeat(9000)}], s).is_empty(), "nonsense is not")
	ok(MillWire.news("x", s).is_empty() and MillWire.sounds_in([["../../x", Vector3.ZERO, 1.0, 1.0, 9.0], ["clank1", Vector3.ZERO, 1.0, 0.0, 9.0]]).is_empty() and MillWire.sounds_in([["clank1", Vector3.ZERO, 1.0, 1.0, 9.0]]).size() == 1, "nor sounds that are none")
	# Whatever the rules may say has to be known to the line, or be known not to matter there.
	var said := {}; var r := RegEx.create_from_string("_say\\(\"(\\w+)\""); for f in ["mill_sim", "mill_power", "mill_belt", "mill_sleds", "mill_story", "mill_intake"]: for m in r.search_all(FileAccess.get_file_as_string("res://mill/%s.gd" % f)): said[m.get_string(1)] = true
	ok(said.size() > 30, "the rules have a good deal to say: %d" % said.size()); var shown := FileAccess.get_file_as_string("res://mill/mill_game.gd"); for what: String in said: if shown.contains("\t\t\t\"%s\"" % what) or shown.contains(", \"%s\"" % what): ok(MillWire.NEWS.has(what), "and the line can carry it: %s" % what)


func _moves() -> void:
	var f := PackedFloat32Array(); var t := Transform3D(Basis(Vector3(0.6, 0.8, 0), 1.1), Vector3(3, 4, 50)); MillWire.add_move(f, 41, t); MillWire.add_move(f, MillWire.end_code(7, 1), t); var got := MillWire.moves_in(f); ok(got.size() == 2 and got[41].is_equal_approx(t) and got.has(-16), "places go over as they are"); ok((-1 - -16) / 2 == 7 and (-1 - -16) % 2 == 1, "and an end is known by its code"); f[1] = NAN; ok(MillWire.moves_in(f).size() == 1 and MillWire.moves_in([1, 2]).is_empty() and MillWire.moves_in(PackedFloat32Array([1, 2, 3])).is_empty(), "nonsense does not")


## What one says in changes the other puts together again, whatever goes on.
func _changes() -> void:
	var s := MillSim.new_game(); var known := s.save().duplicate(true); var far := known.duplicate(true); var other := MillSim.new(); other.start(); var most := 0; var rng := RandomNumberGenerator.new(); rng.seed = 4
	var acts: Array[Callable] = [func() -> void: s.plug(0, 1, "balcony", 0), func() -> void: s.fit("pilot", s.add("Canister", Vector3.ZERO)), func() -> void: s.lever("pilot"), func() -> void: s.uncoil(s.add("CableCoil", Vector3.ZERO)), func() -> void: s.stow(s.add("PartFuse", Vector3.ZERO)), func() -> void: s.fit("hall", s.add("PartFuse", Vector3.ZERO)), func() -> void: s.apart(s.add("JunkCase", Vector3.ZERO), 9.0), func() -> void: s.cut("car1", 0, 9.0), func() -> void: s.unplug(0, 1), func() -> void: s.grind(s.add("JunkMotor", Vector3.ZERO))]
	for k in 60:
		acts[rng.randi_range(0, acts.size() - 1)].call(); for j in 5: s.step(0.1)
		var d := MillWire.changes(s.save(), known); d = bytes_to_var(var_to_bytes(d)); MillWire.merge(known, d.duplicate(true)); most = maxi(most, MillLink.pack({"k": "state", "d": d}).size()); if not MillWire.merge(far, d): ok(false, "changes make sense")
		far.rocks = s._cut_rocks(); far.time = s.time
		if k % 6 == 5: ok(other.restore(far), "what has been put together is a ship, %d" % k); var a := other.save(); var b := s.save(); a.erase("time"); b.erase("time"); ok(a == b, "and the same ship: %s" % [MillWire.changes(b, a)])
	ok(most < 8000, "a change is small: %d bytes at the most" % most)
	for bad: Variant in [5, {"v": 3}, {"rocks": {}}, {"nothing": 1}, {"items": 5}, {"items": {7: {}}}]: ok(not MillWire.merge(known.duplicate(true), bad), "nonsense is no change: %s" % [bad])
	var t := Time.get_ticks_usec(); for k in 20: s.save()
	var saves := (Time.get_ticks_usec() - t) / 20000.0; var whole := s.save().duplicate(true); whole.rocks = s._cut_rocks(); t = Time.get_ticks_usec(); for k in 20: other.restore(whole)
	print("  saying it all takes %.2f ms, taking it up %.2f ms" % [saves, (Time.get_ticks_usec() - t) / 20000.0])


# --- the line -----------------------------------------------------------------------------------------------------

func _packs() -> void:
	var big := {"k": "whole", "x": "abc".repeat(20000)}; var b := MillLink.pack(big); ok(b.size() < 3000 and MillLink.unpack(b, 1 << 20) == big, "a long message is squeezed and comes out the same"); ok(MillLink.unpack(b, 9000).is_empty(), "too long a one is not read: a small one cannot unfold into it either")
	ok(MillLink.unpack(PackedByteArray(), 999).is_empty() and MillLink.unpack(PackedByteArray([1, 2, 3, 4, 5, 6, 7, 8]), 999).is_empty() and MillLink.unpack(PackedByteArray([0]) + var_to_bytes([1, 2]), 999).is_empty() and MillLink.unpack(PackedByteArray([0]) + var_to_bytes({"x": 1}), 999).is_empty(), "nor what is no message")


func _until(what: Callable, seconds: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < seconds * 1000.0:
		if what.call(): return true
		await process_frame
	return what.call()


func _line() -> void:
	MillLink.answers_on = "127.0.0.1"
	var port := 24700 + randi() % 200; var host := MillLink.new(); root.add_child(host); ok(host.serve(port) == "" and host.word.length() == 6, "a ship is open"); var heard: Array = []; host.said.connect(func(m: Dictionary) -> void: heard.append(m)); var let_in := [0]; host.joined.connect(func() -> void: let_in[0] += 1)
	var bad := MillLink.new(); root.add_child(bad); var why := [""]; bad.lost.connect(func(w: String) -> void: why[0] = w); var told := [0]; bad.said.connect(func(_m: Dictionary) -> void: told[0] += 1); bad.call_up("127.0.0.1", "WRONG1", port); ok(await _until(func() -> bool: return why[0] != "", 5.0), "the wrong word is turned away: %s" % why[0]); bad.send({"k": "ask"}); ok(let_in[0] == 0 and heard.is_empty() and told[0] == 0 and not host.up, "and hears nothing, and is not heard"); bad.queue_free()
	var guest := MillLink.new(); root.add_child(guest); var got: Array = []; guest.said.connect(func(m: Dictionary) -> void: got.append(m)); guest.call_up("127.0.0.1", " %s " % host.word.to_lower(), port); ok(await _until(func() -> bool: return host.up, 5.0), "the right one is let in, however it is typed"); host.send({"k": "whole", "save": MillSim.new_game().save()}); ok(await _until(func() -> bool: return got.size() == 1, 5.0) and got[0].save.has("items"), "and is handed the ship"); guest.send({"k": "ask", "n": 1}); guest.send({"k": "pose"}, false); ok(await _until(func() -> bool: return heard.size() == 2, 5.0), "and can ask"); ok(guest.up, "and knows that it is in")
	var third := MillLink.new(); root.add_child(third); third.call_up("127.0.0.1", host.word, port); await _until(func() -> bool: return false, 1.0); ok(let_in[0] == 1, "there is no room for a third"); third._peer.close(); third.queue_free()
	guest.send({"k": "x", "x": var_to_bytes(range(20000))}); await _until(func() -> bool: return false, 0.5); ok(heard.size() == 2, "a guest cannot send too much at once")
	await _frozen(host, guest, got)
	var gone := [""]; host.lost.connect(func(w: String) -> void: gone[0] = w); guest._peer.close(); ok(await _until(func() -> bool: return gone[0] != "", 8.0), "and when it goes, that is noticed: %s" % gone[0]); ok(not host.up, "and the ship is on its own"); guest.queue_free()
	var again := MillLink.new(); root.add_child(again); again.call_up("127.0.0.1", host.word, port); ok(await _until(func() -> bool: return let_in[0] == 2, 5.0), "it can come back"); again._peer.close(); again.queue_free(); host._peer.close(); host.queue_free()


## A machine that stands still for some seconds (it builds something, or its owner drags the window) must not lose what it is told meanwhile, nor
## hear of it as long again after it goes on.
const STANDS := 6.0
const WORDS := 10
func _frozen(host: MillLink, guest: MillLink, got: Array) -> void:
	var was := MillLink.now; MillLink.now = guest; var chat := {"k": "moves", "x": PackedByteArray()}; chat.x.resize(300); host.set_process(false)
	var talk := func(seconds: float, both: bool) -> void:
		var t := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t < seconds * 1000.0:
			for k in 3: host.send(chat, false)
			if both: guest.send({"k": "pose"}, false)
			await process_frame; MillLink.now = host; host._process(0.016); MillLink.now = guest
	await talk.call(1.0, true); got.clear(); guest.set_process(false); await talk.call(STANDS * 0.5, false)
	for k in WORDS: host.send({"k": "word"}); await talk.call(STANDS * 0.5 / WORDS, false)
	guest.set_process(true); var from := Time.get_ticks_msec(); var there := func() -> bool: return got.filter(func(m: Dictionary) -> bool: return m.k == "word").size() == WORDS
	while not there.call() and Time.get_ticks_msec() - from < 20000: await talk.call(0.05, true)
	var took := Time.get_ticks_msec() - from; ok(there.call() and took < 1000, "what was said while it stood still is heard as soon as it goes on: %d ms" % took)
	got.clear(); await talk.call(1.0, true); ok(got.size() > 60, "and they talk as before: %d" % got.size())
	await talk.call(4.0, true); var patient := host._wait(); ok(patient < 500.0, "and what gets lost next is soon said again: after %d ms" % patient)
	host.set_process(true); MillLink.now = was


# --- a way in from another house -------------------------------------------------------------------------------------

## Something that answers as a router does. No test may ask a real one for anything.
class Router:
	var there := true
	var refuses := 0
	var only_for_good := false
	var at := "81.2.69.142"
	var held := {}
	var asked := 0
	func get_device_count() -> int: return 0
	func discover(_wait: int, _far: int, _what: String) -> int: return UPNP.UPNP_RESULT_SUCCESS if there else UPNP.UPNP_RESULT_NO_DEVICES
	func get_gateway() -> Variant: return self if there else null
	func add_port_mapping(port: int, inside: int, _name: String, kind: String, long: int) -> int:
		asked += 1; if refuses != 0: return refuses
		if only_for_good and long != 0: return UPNP.UPNP_RESULT_ONLY_PERMANENT_LEASE_SUPPORTED
		held["%d%s" % [port, kind]] = [inside, long]; return UPNP.UPNP_RESULT_SUCCESS
	func query_external_address() -> String: return at
	func delete_port_mapping(port: int, kind: String) -> int: held.erase("%d%s" % [port, kind]); return UPNP.UPNP_RESULT_SUCCESS


func _asked(r: Router) -> MillWay:
	var w := MillWay.new(); w.asks = r; root.add_child(w); w.ask(24642); ok(w.state == MillWay.ASKS, "it is being asked"); ok(await _until(func() -> bool: return w.state != MillWay.ASKS, 5.0), "and answers"); return w


func _way() -> void:
	var r := Router.new(); var w := await _asked(r); ok(w.state == MillWay.OPEN and w.says == r.at, "they are told where to call: %s" % w.says); ok(r.held == {"24642UDP": [24642, MillWay.LEASE]}, "one door, and for no longer than it is wanted: %s" % [r.held]); w.ask(24642); ok(r.asked == 1, "it is asked once")
	w._since = MillWay.AGAIN + 1.0; ok(await _until(func() -> bool: return r.asked == 2, 5.0) and w.state == MillWay.OPEN, "and again before it runs out"); w.free(); ok(r.held.is_empty(), "shut again with the ship")
	r = Router.new(); r.only_for_good = true; w = await _asked(r); ok(w.state == MillWay.OPEN and r.held["24642UDP"][1] == 0, "one that knows no end to it"); w.free(); ok(r.held.is_empty(), "is made to forget it")
	r = Router.new(); r.there = false; w = await _asked(r); ok(w.state == MillWay.SHUT and "24642" in w.says, "none there: it says what to do by hand"); r.there = true; w.ask(24642); ok(await _until(func() -> bool: return w.state == MillWay.OPEN, 5.0), "it can be asked again"); w.free()
	r = Router.new(); r.refuses = UPNP.UPNP_RESULT_NOT_AUTHORIZED; w = await _asked(r); ok(w.state == MillWay.SHUT and w.says == MillWay.REFUSED % 24642, "one that will not"); w.free(); r = Router.new(); r.refuses = UPNP.UPNP_RESULT_CONFLICT_WITH_OTHER_MAPPING; w = await _asked(r); ok(w.says == MillWay.TAKEN % 24642, "one that is spoken for"); w.free()
	r = Router.new(); r.at = "100.72.3.4"; w = await _asked(r); ok(w.state == MillWay.SHUT and w.says == MillWay.SHARED and r.held.is_empty(), "an address shared between houses is no use, and nothing is left open"); w.free()
	r = Router.new(); w = MillWay.new(); w.asks = r; root.add_child(w); w.ask(24642); w.free(); ok(r.held.is_empty(), "nor when the ship is shut before it has answered")
	for a: String in ["81.2.69.142", "100.63.1.1", "172.32.0.1", "192.169.1.1"]: ok(MillWay.outside(a), "%s can be called" % a)
	for a: String in ["", "x", "10.0.0.1", "192.168.1.1", "172.16.0.9", "100.64.0.1", "127.0.0.1", "169.254.1.1", "0.0.0.0", "300.1.1.1", "224.0.0.1"]: ok(not MillWay.outside(a), "'%s' cannot" % a)
