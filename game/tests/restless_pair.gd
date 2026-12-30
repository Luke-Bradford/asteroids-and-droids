extends "res://tests/net_play.gd"
## Two who will not keep still, aboard one ship: whatever they do to it and to each other, it stays one ship. PART=wild; the rest as in net_play.gd,
## and AAD_SAVE=<a saved game> for the first, SEED=n. It needs no window.

const Hands := preload("res://tests/restless_hands.gd")
const ROUNDS := 4
const DEEDS := 24
const LAGS := 4.0 ## What still moves may be this many times as far behind for the second as it went since they were last asked.


func _host_wild() -> void: print("starts at: ", g.sim.aim()); await _open(); await _wild(1); await hear("off"); check(g.sim.aim().size() == 2, "there is still something to do")
func _guest_wild() -> void: await _aboard(true, false); var home := _sent_home; g.tree_exiting.connect(home); await _wild(2); g.tree_exiting.disconnect(home); tell("off")


## Whatever is done, nobody is put off the ship. If the second is, neither goes on as if nothing had been.
## What the ship said last is kept beside the test's other files, to be asked what was wrong with it.
func _sent_home() -> void:
	var f := FileAccess.open(_dir + "/refused.var", FileAccess.WRITE); if g.net != null: f.store_var(g.net._kept)
	f.close(); check(false, "sent home: %s (%s/refused.var)" % [MillGame._left, _dir]); tell("sent home"); quit(1)
func hear(name: String, seconds := 60.0) -> String:
	if _host: await real(func() -> bool: return FileAccess.file_exists(_dir + "/" + name) or FileAccess.file_exists(_dir + "/sent home"), seconds)
	if _host and FileAccess.file_exists(_dir + "/sent home"): check(false, "the other was sent home"); quit(1); await create_timer(1000.0).timeout
	return await super.hear(name, seconds)


func _wild(who: int) -> void:
	var hands := Hands.new(self, int(OS.get_environment("SEED")) * 10 + who)
	for n in ROUNDS:
		for k in DEEDS: await hands.deed()
		for k in 8:
			if g.dream.lying() or g.sleeves.inside() or g.sighting: await tap(KEY_E); await idle(1.0)
		var me := "host" if _host else "guest"; var other := "guest" if _host else "host"; tell("%s rests %d" % [me, n]); await hear("%s rests %d" % [other, n], 120.0)
		var was := _failed; await _one_ship(n); if _failed > was: print("  did: ", " | ".join(hands.did.slice(-60)))
	print("was offered %s" % [hands.offered.keys()])


## The ship goes on while the two are asked: a winch runs, ice drifts, somebody small makes off with a cutter. So they are asked again and again, and
## what counts is what they never once agreed on.
func _one_ship(n: int) -> void:
	await idle(2.5); var never: Array = []; var before := {}
	for k in 8:
		var name := "round %d.%d" % [n, k]
		if _host: tell(name, var_to_str(_said())); await hear(name + " seen", 90.0); continue
		var o: Dictionary = str_to_var(await hear(name, 90.0)); var mine := _said()
		# The hook on its way up or down is never told of twice alike.
		if absf(float(mine.pot.hook) - float(o.pot.hook)) < 2.0: mine.pot.hook = o.pot.hook
		var now: Array = _differs(mine, o)[0].filter(func(a: Array) -> bool: return a[0] != "lies elsewhere" or a[3] > LAGS * _went(before, o, a[1])); before = o
		never = now if k == 0 else never.filter(func(a: Array) -> bool: return now.any(func(b: Array) -> bool: return _about(a) == _about(b))); await real(func() -> bool: return false, 0.4); tell(name + " seen")
	if not _host: check(never.is_empty(), "round %d: one ship, but for %s" % [n, never.slice(0, 6)])


## How far a thing went by the first's own word, from one asking to the next.
func _went(before: Dictionary, now: Dictionary, id: String) -> float:
	if not before.get("items", {}).has(id) or before.items[id].where != "world": return 0.0
	var a: Array = before.items[id].at; var b: Array = now.items[id].at; return Vector3(a[0], a[1], a[2]).distance_to(Vector3(b[0], b[1], b[2]))


## What a difference is about: a part of the ship, or one thing.
func _about(d: Array) -> String: return "%s %s" % [d[0], d[1]] if d[0] in ["missing", "lies elsewhere", "too much", "cable"] else str(d[0])
