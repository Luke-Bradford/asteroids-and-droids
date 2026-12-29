extends SceneTree
## What the Sitter does once it is awake: the bed, the blanket, a wrist, and after whoever's it is; home, and to the door.

var good := 0
var bad := 0
var said: Array = []


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


## So long, with whoever is there standing still, or until it is so.
func on(s: MillSim, most: float, till := Callable()) -> float:
	var t := 0.0
	while t < most and not (till.is_valid() and till.call()):
		s.parasol.nurse.step(s, 0.05); t += 0.05
		for e: Dictionary in s.events: said.append(e.what)
		s.events.clear()
	return t


func fresh() -> MillSim:
	var s := MillSim.new(); s.start(); s.voyage.here = MillVoyage.INNER; s.voyage.bound = MillVoyage.INNER; s.flags[MillParasol.SEEN] = true; s.about.assign([MillParasol.AT + Vector3(39.7, 0.0, -10.0)]); s.events.clear(); said.clear(); return s


## Walk somebody about, at a pace, through these places.
func walk(s: MillSim, k: int, way: Array, pace := 2.0) -> float:
	var far := 0.0
	for p: Vector3 in way:
		var to := MillParasol.AT + p
		while s.about[k].distance_to(to) > 0.01: s.about[k] = s.about[k].move_toward(to, pace * 0.05); on(s, 0.05); far = maxf(far, s.parasol.nurse.at.distance_to(s.about[k]))
	return far


func _init() -> void:
	var s := fresh(); var n := s.parasol.nurse
	on(s, 5.0); ok(n.what == MillNurse.COLD, "nothing while it is cold")
	s.parasol.sitter.awake = true; on(s, 1.0); ok(n.what == MillNurse.BED, "first it looks at the bed"); on(s, 7.0); ok(n.what == MillNurse.BLANKET, "then at the blanket"); on(s, 10.0); ok(n.what == MillNurse.WAITS, "and then there is nobody by it")
	s.about[0] = n.at + Vector3(-1.0, 0, 0.3); on(s, 0.3); ok(n.what == MillNurse.HOLDS and n.who == 0 and "wristed" in said, "who comes near has their wrist taken: %s" % [said]); ok(s.flags.has("sitter"), "and that is remembered")
	on(s, 5.0); ok(n.counts > 3.0, "it counts, while they stand: %.1f" % n.counts); var was := n.at; on(s, 5.0); ok(n.at.distance_to(was) < 0.05, "and does not walk about")
	# Out of the ward, by the way they went and not through the wall.
	var far := walk(s, 0, [Vector3(39.7, 0, -18), Vector3(39.7, 0, 14.4), Vector3(33.0, 0, 14.6), Vector3(28.0, 0, 2.0)]); on(s, 8.0)
	ok(far < 9.0, "never far behind: %.1f" % far); ok(n.at.distance_to(s.about[0]) < 1.4, "and it comes up with them: %.2f" % n.at.distance_to(s.about[0])); ok(n.counts < 8.0 and n.counts > 0.0, "and starts again from one")
	was = n.at; s.about[0] += Vector3(0, 30, 0); on(s, 4.0); ok(n.at.y == MillParasol.AT.y and n.at.distance_to(was) < 3.0, "it does not go up the mast after anybody"); s.about[0] -= Vector3(0, 30, 0)
	# Let go of, it stays. Taken again, by whoever reaches for it.
	ok(n.wrist(s, 0) == "" and n.what == MillNurse.WAITS, "it lets go when that is wanted"); s.about[0] += Vector3(-6, 0, 0); on(s, 5.0); ok(n.what == MillNurse.WAITS and n.at.distance_to(was) < 3.0, "and stays where it is"); ok(n.wrist(s, 0) != "", "nobody can give it a wrist from over there")
	s.about.append(n.at + Vector3(0.8, 0, 0)); on(s, 2.0); ok(n.what == MillNurse.WAITS, "it asks nobody twice"); ok(n.wrist(s, 1) == "" and n.who == 1, "but takes one that is given")
	ok(n.wrist(s, 0) != "" and n.who == 1, "one at a time")
	# Whoever has it is put back at the lock: it goes round by the door, and not through the ward's wall.
	s = fresh(); n = s.parasol.nurse; s.parasol.sitter.awake = true; n.what = MillNurse.HOLDS; n.who = 0; n.at = MillParasol.AT + Vector3(39.7, 0, -16); s.about[0] = n.at; on(s, 1.0); s.about[0] = MillParasol.AT + Vector3(8, 0, -16); var through := false
	for k in 1600:
		var before := n.at - MillParasol.AT; on(s, 0.05); var after := n.at - MillParasol.AT; if before.x > 36.0 and after.x <= 36.0 and (after.z < 13.9 or after.z > 15.3): through = true
	ok(not through and n.at.distance_to(s.about[0]) < 1.4, "out by the door: %s" % (n.at - MillParasol.AT))
	# Home, when they go.
	said.clear(); s.about[0] = Vector3(100, 20, 400); on(s, 2.0); ok(n.what == MillNurse.CROSSES and not n.home, "it goes when they go"); on(s, MillNurse.OVER); ok(n.home and n.what == MillNurse.WALKS, "and is aboard"); var t := on(s, 200.0, func() -> bool: return n.what == MillNurse.KNOCKS)
	ok(t < 120.0 and n.at.distance_to(MillNurse.WAY[-1]) < 0.1, "it finds the door by itself, in %.0f s" % t); on(s, 5.0); ok(said.count("raps") == 3, "three knocks: %s" % [said]); ok(n.what == MillNurse.LISTENS, "and it waits"); on(s, 20.0); ok(said.count("answered") == 3 and n.what == MillNurse.STAYS and s.flags.has("nurse"), "and somebody answers: %s" % [said])
	said.clear(); on(s, MillNurse.REST + 10.0); ok(said.count("raps") == 3, "and it does it again, later"); on(s, 20.0); ok(said.count("answered") == 0, "it is not always answered"); ok(n.wrist(s, 0) != "", "it is where it wants to be")
	# In somebody's way, it waits for them.
	s = fresh(); n = s.parasol.nurse; s.parasol.sitter.awake = true; n.home = true; n.what = MillNurse.WALKS; n.gone = 5.0; on(s, 0.1); s.about[0] = MillNurse.along(6.0); was = n.at; on(s, 10.0); ok(n.at.distance_to(was) < 0.4, "it walks into nobody"); s.about[0] = Vector3(0, 0, 40); on(s, 3.0); ok(n.at.distance_to(was) > 1.0, "and goes on")
	# A ship that sails with it on the way over has it aboard.
	# Kept.
	for what: int in MillNurse.MANY:
		n.what = what; n.home = what >= MillNurse.WALKS; n.gone = 5.0 if what == MillNurse.GOES_IN else 9.0; n.at = MillNurse.IN[-1] if what == MillNurse.TENDS else MillNurse._way(MillNurse.IN, 5.0) if what == MillNurse.GOES_IN else MillNurse.along(9.0) if n.home else MillParasol.AT + Vector3(30, 0, 3); var d := n.save(); var other := MillNurse.new(); ok(MillNurse.sound(d), "what it was at makes sense: %d" % what); other.restore(d); ok(other.at.distance_to(n.at) < 0.02 and other.home == n.home and other.what == n.what, "and is kept: %d, %s and %s" % [what, other.at, n.at])
	for wrong: Variant in [null, {}, {"what": 99, "x": 0, "z": 0, "yaw": 0, "who": 0, "gone": 0, "took": false}, {"what": 4, "x": INF, "z": 0, "yaw": 0, "who": 0, "gone": 0, "took": false}, {"what": 4, "x": 900.0, "z": 0, "yaw": 0, "who": 0, "gone": 0, "took": false}, {"what": "4", "x": 0, "z": 0, "yaw": 0, "who": 0, "gone": 0, "took": false}, {"what": 4, "x": 0, "z": 0, "yaw": 0, "who": 7.5, "gone": 0, "took": 1}]: ok(not MillNurse.sound(wrong), "nonsense is not believed: %s" % [wrong])
	var whole := s.parasol.save(); ok(MillParasol.sound(whole), "it is part of what is kept of the place"); whole.erase("nurse"); ok(MillParasol.sound(whole), "and an older save without it will do")
	print("NURSE %d checks, %d failed" % [good + bad, bad]); quit(1 if bad else 0)
