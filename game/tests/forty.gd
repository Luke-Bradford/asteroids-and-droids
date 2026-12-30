extends SceneTree
## The people behind the welded door: what they look for, the first waking and the rest, the boat, and what comes back.

const DAY := 86400.0
var good := 0
var bad := 0
var said: Array[String] = []


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func _on(s: MillSim, seconds: float, by := 0.25) -> void:
	var left := seconds
	while left > 0.0: s.events.clear(); s.step(minf(by, left)); left -= by; for e: Dictionary in s.events: said.append(e.what)
## Let it knock, and whoever is there look.
func _knock(s: MillSim) -> void: s.parasol.nurse._do(MillNurse.KNOCKS); _on(s, 20.0)


class Lit extends MillSim:
	## What works and what does not is said here, and nothing else about the ship is asked.
	var runs := {}
	## While this is so the great plant burns, whatever its hoops say.
	var burns := false
	func step(dt: float) -> void:
		if burns: fire.lit = true; fire.cold.fill(1.0)
		super(dt)
	func working(id: String) -> bool: return runs.get(id, false)


func _init() -> void:
	var f := MillForty.new(); var s := Lit.new(); s.start(); s.flags.nurse = true; s.parasol.sitter.awake = true; var n := s.parasol.nurse; n.home = true; n.gone = MillNurse.long(); n.at = MillNurse.WAY[-1]; n.what = MillNurse.STAYS; s.about.assign([Vector3(5, 0, 140)]); f = s.forty
	# One look at a time, in this order, and nothing before its turn.
	s.runs = {"mill": true, "lance": true}; _knock(s); ok(f.trust == MillForty.KNOCKS_ONCE and "heard" in said, "in the dark they do not answer as one ought to"); s.runs.commons = true; f.stood = DAY * 2.0; _knock(s); ok(f.trust == MillForty.THREE, "the lamp is lit: %d" % f.trust); _knock(s); ok(f.trust == MillForty.THREE, "the lance is heard, and they wait")
	s.runs.erase("lance"); f.stood = 0.0; _knock(s); ok(f.trust == MillForty.LOWER, "it is quiet"); _knock(s); ok(f.trust == MillForty.LOWER, "but whoever that is has only just come"); f.stood = DAY; _knock(s); ok(f.trust == MillForty.SLIP, "a day and a night, and they ask"); _knock(s); ok(f.trust == MillForty.SLIP, "it is not green")
	s.garden.plots[0] = 1.0; _knock(s); ok(f.trust == MillForty.SLIP, "it is green, and how would they know"); s.about.assign([MillGarden.MIDDLE + Vector3(-3.0, 0, -3.4)]); s.events.clear(); ok(s.pick() == "", "a handful from where it is ripe"); var leaf: int = s.events.back().item; ok(s.items[leaf].kind == MillGarden.SORTS[0], s.items[leaf].kind); s.about[0] = MillGarden.MIDDLE + Vector3(3.0, 0, 3.4); ok(s.pick() != "", "not where it is not"); s.about[0] = Vector3(0, 0, 100); ok(s.pick() != "", "nor from afar")
	_on(s, 5.0); ok(f.trust == MillForty.SLIP, "in the garden nobody sees it"); s.items[leaf].at = MillForty.DOOR + Vector3(0.2, 1.3, -0.9); _on(s, 0.6); ok(f.trust == MillForty.SLIP, "they look twice"); _on(s, 2.0); ok(f.trust == MillForty.OPENS, "held to the hole, it is green"); ok(f.open == 0.0 and f.aboard() == 0, "and it is a while yet"); said.clear(); _on(s, MillForty.WELDS + MillForty.SWINGS + 2.0); ok(f.opened() and s.flags.has("forty") and said.count("unwelded") == 1, "the weld, and then the leaves"); ok(f.waits() and f.aboard() == 1, "one is up")
	ok(n.what >= MillNurse.STAYS, "the Sitter sees it: %d" % n.what); _on(s, 30.0); ok(n.what == MillNurse.TENDS and n.at.distance_to(MillNurse.IN[-1]) < 0.01, "and goes in to them: %d" % n.what)
	# Sitting with the first of them. Nobody else can do it, and it does not go on without one.
	_on(s, DAY * 3.0, 600.0); ok(f.up == 1 and f.sat == 0.0, "nobody is woken by leaving them"); ok(s.lie(MillSleep.SITS) == "" and s.sleep.sitting() and not s.sleep.hers(), "a stool"); ok(s.sleep.choices(s) == 1 and s.sleep.named(s) == MillSleep.BY_THEM, "with one thing to wait for: %s" % s.sleep.named(s)); ok(s.doze() == "" and s.sleep.asleep, "and time goes by"); s.sleep.pass_by(s, DAY * 0.5); ok(s.sleep.asleep and f.up == 1 and absf(f.sat - DAY * 0.5) < 200.0, "half a day of it: %.0f" % f.sat)
	s.sleep.rise(0); var sat := f.sat; _on(s, DAY, 600.0); ok(f.sat == sat and f.up == 1, "up, and they wait for one"); s.lie(MillSleep.SITS + 1); s.doze(); s.sleep.pass_by(s, DAY); ok(not s.sleep.asleep and f.up == 2, "the first is awake, and so is whoever sat there: %d" % f.up); ok(absf(f.sat - MillForty.WAKING) < 200.0, "after eighteen hours: %.0f" % f.sat); s.sleep.rise(0); ok(s.lie(MillSleep.SITS) != "", "nobody else has to be sat with")
	# After that they do it themselves.
	var ups: Array[int] = []; for k in 6: _on(s, DAY, 600.0); ups.append(f.up)
	ok(ups == ([4, 8, 16, 32, 40, 40] as Array[int]), "they do the rest: %s" % [ups]); ok(f.aboard() == 40, "forty aboard"); _on(s, DAY, 600.0); ok(f.phase == MillForty.HERE, "and here they stay, for there is nowhere to go")
	# Away. Every one of these has to be so.
	s.gate.ring.strap = false; s.voyage.here = MillVoyage.LAST; s.voyage.bound = MillVoyage.LAST; _on(s, 2.0); ok(f.phase == MillForty.HERE, "not with the great plant cold"); s.burns = true; s.fire.lit = true
	# Her plant was the first thing anybody took from her.
	var t := s.in_place(MillTender.seat("dray")); s.items[t].where = "world"; _on(s, 2.0); ok(f.phase == MillForty.HERE and not f.ready(s), "nobody gets into a cold boat"); s.items[t].where = MillTender.seat("dray"); ok(f.ready(s), "now it could be"); said.clear(); s.about.assign([MillTender.AT + Vector3(0, 1, 0)]); _on(s, 10.0); ok(f.phase == MillForty.BOARDS and f.aboard() == 0 and f.moored(), "they go, but she does not stir with a droid in her")
	s.about.assign([MillTender.line(60.0)]); _on(s, 5.0); ok(f.moored(), "or on her line"); s.about.assign([Vector3(23, 0, 115.5)]); _on(s, 5.0); ok(f.moored(), "or where she will lie"); s.about.assign([Vector3(23, 0, 90)]); _on(s, 20.0); ok(not f.moored() and f.berth > 0.4 and f.cloth == 0.0, "she hauls herself in: %.2f" % f.berth)
	s.lock.wound = -1.0; _on(s, 28.0); ok(f.berth == 1.0 and f.cloth == 0.0 and s.lock.outer() > 0.0, "she waits for the lock"); _on(s, 25.0); ok(f.cloth == 1.0 and s.lock.outer() == 1.0 and s.lock.inner() == 1.0, "they wind it, and run her cloth out: %.2f %.2f" % [f.cloth, s.lock.wound]); ok(s.lock.why(s, 0) != "" and s.lock.why(s, 1) != "" and s.lock.wound == 1.0, "and nobody winds it shut on them"); _on(s, 20.0); ok(f.crossed > 10.0 and f.phase == MillForty.BOARDS, "one after another")
	ok(s.voyage.holds(s) != "", "the ship does not leave now"); s.gate.ring.strap = true; _on(s, 1.0); ok(f.phase == MillForty.HERE and "think_again" in said and f.crossed > 5.0, "if it is no use they turn round"); _on(s, 48.0); ok(f.crossed == 0.0 and f.cloth == 0.0 and f.berth < 1.0 and s.lock.outer() == 0.0, "come back in, and let her go"); _on(s, 60.0); ok(f.moored(), "to where she lay"); s.gate.ring.strap = false; _on(s, 1.0); _on(s, MillForty.COMES + MillForty.CLOTH + MillForty.CROSSES + 20.0)
	ok(f.phase == MillForty.WAITS and f.wide == 0.0 and f.cloth == 0.0 and f.berth == MillForty.OFF, "in it they wait, a little way off: %d %.2f" % [f.phase, f.berth]); s.gate.ring.posts.assign([0, -1]); _on(s, 10.0); ok(f.wide == 0.0, "one hoop is not enough"); s.gate.ring.posts.assign([0, 1]); _on(s, 20.0); ok(f.wide > 0.3 and f.wide < 0.5, "with both of them it opens: %.2f" % f.wide); s.gate.ring.posts.assign([0, -1]); _on(s, 60.0); ok(f.wide == 0.0 and f.phase == MillForty.WAITS, "let go of, it draws in, and nobody was in it"); s.gate.ring.posts.assign([0, 1]); _on(s, MillForty.WIDENS + 1.0)
	ok(f.phase == MillForty.GOES and s.items[t].where == "gone", "wide, and they cast off, with what is hers"); ok(not f.across() and f.sails() < 0.1, "slowly"); var u := MillSim.new(); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); ok(u.restore(d) and u.forty.phase == MillForty.GOES and u.forty.save() == f.save(), "kept, half way over"); s.gate.ring.posts.assign([-1, -1]); _on(s, MillForty.SAILS + 1.0); ok(f.sails() == 1.0 and not f.across(), "in"); _on(s, MillSleeve.LATE + 0.5); ok(f.across(), "and there, late"); _on(s, MillForty.HOLDS + MillForty.DRAWS_IN); ok(f.phase == MillForty.GONE and s.flags.has("gone") and f.aboard() == 0 and f.wide == 0.0 and not f.moored(), "and nobody can take it from under them")
	# Where a hoop stands says by itself whether it feeds the ring.
	var h := s.sleeve; var g := MillSleeve.new(); s.sleeve = g; g.ids.assign([s.add(MillSleeve.KIND, Vector3.ZERO), s.add(MillSleeve.KIND, Vector3.ZERO)]); g.hoops[0] = MillRing.post(1); g.hoops[1] = MillRing.post(0); g.set_.assign([true, false]); _on(s, 0.5); ok(s.gate.ring.posts == ([-1, 0] as Array[int]), "one on the ring's post, one only leant there: %s" % [s.gate.ring.posts]); g.set_[1] = true; _on(s, 0.5); ok(s.gate.ring.posts == ([1, 0] as Array[int]) and s.gate.ring.fed(), "both"); s.sleeve = h
	# And then.
	said.clear(); _on(s, DAY * 2.9, 600.0); ok(f.stones == 0, "nothing for days"); _on(s, DAY * 0.2, 600.0); ok(f.stones == 1 and "came_back" in said, "a stone"); _on(s, DAY * 32.0, 600.0); ok(f.stones == 9, "one every four days: %d" % f.stones)
	for q: Array in [["trust", 9], ["trust", 0.5], ["up", 41], ["up", -1], ["phase", "x"], ["wide", 2.0], ["sat", INF], ["stones", NAN], ["open", null], ["berth", 1.5], ["cloth", -1.0], ["crossed", "a"]]: var w: Dictionary = f.save(); w[q[0]] = q[1]; ok(not MillForty.sound(w), "nonsense is not believed: %s" % [q])
	d.erase("forty"); ok(MillSim.new().restore(d), "an older ship knows of none of it")
	print("FORTY %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
