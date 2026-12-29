extends SceneTree
## The light at the Bright, by itself: where the shaft is, what stands in it, where a mirror sends it, and what it does to a droid.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func near(a: float, b: float, by: float) -> bool: return absf(a - b) <= by
## A place so far out from the mast, so far round.
func out(r: float, round_: float, y := 0.0) -> Vector3: return Vector3(cos(round_) * r, y, sin(round_) * r)


func _init() -> void:
	_shaft(); _shade(); _mirror(); _chain(); _skin(); _stops(); _kept(); _aboard(); _mast(); _skins(); _stock(); _ward()
	print("GLARE %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


func _shaft() -> void:
	var g := MillGlare.new(); var r := (MillGlare.IN + MillGlare.OUT) * 0.5
	ok(g.falls(out(r, g.turn)) > 0.99, "in the middle of it, all of it"); ok(g.falls(out(r, g.turn + PI)) == 0.0, "across from it, none"); ok(g.falls(out(5.0, g.turn)) == 0.0, "by the mast it is always dark")
	ok(g.falls(out(80.0, g.turn)) > 0.99, "and past the edge of the shade it is always light"); ok(near(g.falls(out(r, g.turn + MillGlare.WIDE)), 0.5, 0.02), "half of it at its edge")
	var once := 0.0; var t := 0.0; var p := out(r, 1.0)
	while t < MillGlare.ROUND: g.step(0.25); t += 0.25; if g.falls(p) > 0.5: once += 0.25
	ok(near(once, MillGlare.ROUND * MillGlare.WIDE / PI, 1.0), "it goes over a place once in each round, for %.1f s" % once); ok(near(MillGlare.ROUND * MillGlare.WIDE / PI, 17.0, 3.0), "which is about as long as it takes to cross it")
	# The further behind the shade, the softer the edge.
	var width := func(y: float) -> float:
		var from := 0.0; var a := 0.0
		while a < 0.4: a += 0.0005; var f := g.falls(out(r, g.turn + a, y)); if f > 0.05 and f < 0.95: from += 0.0005 * r
		return from
	ok(width.call(0.0) > 1.0 and width.call(0.0) < 2.5, "its edge is soft, for the shade is far above: %.2f m" % width.call(0.0)); ok(width.call(MillGlare.HIGH - 5.0) < 0.25, "and hard close under it: %.2f m" % width.call(MillGlare.HIGH - 5.0))


func _shade() -> void:
	var g := MillGlare.new(); var p := out(35.0, g.turn); g.roofs = [AABB(p + Vector3(-1, 3, -1), Vector3(2, 0.2, 2))]
	ok(g.falls(p) == 0.0, "under a roof it is dark"); ok(g.falls(p + Vector3(0, 4, 0)) > 0.99, "on it, it is not"); ok(g.falls(p + Vector3(1.6, 0, 0)) > 0.9, "nor beside it")
	g.roofs = []; var held := MillGlare.Sheet.new(p + Vector3(0, 2, 0), Vector3.UP); g.sheets = [held]
	ok(g.falls(p) == 0.0, "nor is it light under a sheet held up"); ok(g.falls(p + Vector3(1.5, 0, 0)) > 0.9, "though it is beside it"); held.faces = Vector3.RIGHT; ok(g.falls(p) > 0.5, "and a sheet on edge keeps nothing off")


func _mirror() -> void:
	var g := MillGlare.new(); var at := out(35.0, g.turn, 1.2); var m := MillGlare.Sheet.new(at, MillGlare.aimed(Vector3.RIGHT)); g.sheets = [m]
	var b := g.beams(); ok(b.size() == 1 and (b[0].way as Vector3).dot(Vector3.RIGHT) > 0.9999, "a mirror half over sends it out level"); ok(near(b[0].watts, MillGlare.SUN * MillGlare.SHEET.x * MillGlare.SHEET.y * sqrt(0.5) * MillGlare.GOOD, 30.0), "as much as falls on it, less a little: %.0f W" % b[0].watts)
	ok(near(g.gets(at + Vector3(6, 0, 0), Vector3.LEFT, 0.25), b[0].watts * 0.25 / MillGlare.spread(b[0], 6.0), 1.0), "and what stands in the way gets its share"); ok(g.gets(at + Vector3(6, 2.5, 0), Vector3.LEFT, 0.25) == 0.0, "above it, none"); ok(g.gets(at + Vector3(6, 0, 0), Vector3.RIGHT, 0.25) == 0.0, "nor on its back")
	ok(g.gets(at + Vector3(6, 0, 0), Vector3.LEFT, 0.25) > g.gets(at + Vector3(30, 0, 0), Vector3.LEFT, 0.25), "less from further off"); g.roofs = [AABB(at + Vector3(3, -1, -1), Vector3(0.2, 2, 2))]; ok(g.gets(at + Vector3(6, 0, 0), Vector3.LEFT, 0.25) == 0.0, "and none through a wall")
	g.roofs = []; m.dull = 1.0; ok(g.beams()[0].watts < 0.35 * b[0].watts, "an old one sends little"); m.dull = 0.0
	m.at = out(35.0, g.turn + PI, 1.2); ok(g.beams().is_empty(), "and in the dark there is nothing to send")
	for way: Vector3 in [Vector3(1, 0, 0), Vector3(0.6, -0.5, 0.3).normalized(), Vector3(-0.2, 0.7, 0.5).normalized()]: var n := MillGlare.aimed(way); ok(Vector3.DOWN.bounce(n).dot(way) > 0.9999, "it can be aimed at %s" % way)


## Two of them go round a corner. Two face to face do not go on for ever.
func _chain() -> void:
	var g := MillGlare.new(); var a := MillGlare.Sheet.new(out(35.0, g.turn, 1.2), MillGlare.aimed(Vector3.RIGHT)); var far := a.at + Vector3(8, 0, 0); var b := MillGlare.Sheet.new(far, (Vector3.LEFT + Vector3.BACK).normalized())
	g.sheets = [a, b]; g.roofs = [AABB(far + Vector3(-1, 2, -1), Vector3(2, 0.2, 2))]; var l := g.beams(); ok(l.size() == 2 and (l[1].way as Vector3).dot(Vector3.BACK) > 0.999 and l[1].watts < l[0].watts, "round a corner: %d" % l.size()); ok(g.gets(far + Vector3(0, 0, 5), Vector3.FORWARD, 0.25) > 100.0, "and there is enough to be of use")
	b.faces = Vector3.LEFT; ok(g.beams().size() <= MillGlare.MOST, "back and forth it comes to an end"); b.at += Vector3(0, 0, 3); ok(g.beams().size() == 1, "one that is missed does nothing")


func lasts(coat: bool, falls: float) -> float:
	var c := MillChill.new(); var t := 0.0
	while t < 3600.0 and not c.cooked(): c.basks(0.1, 90.0, falls, coat); t += 0.1
	return t


func _skin() -> void:
	var bare := lasts(false, 1.0); var coat := lasts(true, 1.0); ok(bare > 25.0 and bare < 50.0, "bare, about half a minute in the light: %.0f s" % bare); ok(coat > 90.0 and coat < 180.0, "two minutes in a coat: %.0f s" % coat); ok(lasts(false, 0.0) >= 3600.0, "and in the dark it never cooks")
	var c := MillChill.new(); for n in 170: c.basks(0.1, 90.0, 1.0, false)
	ok(not c.cooked() and c.heat() > 0.3, "one pass of the shaft is lived through, and felt: %.2f" % c.heat()); var t := 0.0; while c.heat() > 0.05 and t < 600.0: c.basks(0.1, 90.0, 0.0, false); t += 0.1
	ok(t > 20.0 and t < 180.0, "and it goes off in the shade: %.0f s" % t); ok(c.cold() > 0.0, "where it is cold")
	c = MillChill.new(); c.warm = 240.0; for n in 300: c.basks(0.1, 90.0, 0.4, false)
	ok(c.warm > 250.0, "a little sun warms one who is stiff: %.0f K" % c.warm); c = MillChill.new(); for n in 200: c.basks(0.1, 90.0, 1.0, false)
	var was := c.heat(); c.in_air(5.0); ok(c.heat() < was, "and so does air cool one")


func _stops() -> void:
	var g := MillGlare.new(); ok(g.floats(), "it floats on its mast"); g.brake = 1.0; var at := g.turn; g.step(1.0); ok(g.turn > at, "a brake does not stop it at once"); for n in 600: g.step(0.1)
	at = g.turn; g.step(5.0); ok(g.rate == 0.0 and g.turn == at, "but it does stop it"); g.brake = 0.0; for n in 6000: g.step(0.1)
	ok(near(g.rate, TAU / MillGlare.ROUND, 0.001), "let off, the sun gets it going again")
	# Sun on the bearing.
	var t := 0.0; while g.floats() and t < 600.0: g.warms(MillGlare.SUN * 0.7 * 0.5, 0.1); g.step(0.1); t += 0.1
	ok(t > 15.0 and t < 120.0, "with sun on it the bearing gives up: %.0f s" % t); for n in 300: g.warms(MillGlare.SUN * 0.35, 0.1); g.step(0.1)
	ok(g.rate == 0.0, "and it drags, and stops"); t = 0.0; while not g.floats() and t < 3600.0: g.step(0.5); t += 0.5
	ok(t > 60.0 and t < 900.0, "left alone it takes cold again, and floats: %.0f s" % t); ok(g.bearing >= MillGlare.DARK, "no colder than what is round it")
	# Laced, and cut.
	var p := out(35.0, g.turn); g.laced = 1.0; ok(g.falls(p) == 0.0, "laced shut it is dark everywhere"); g.laced = 0.5; ok(g.falls(out(MillGlare.IN + 2.0, g.turn)) == 0.0 and g.falls(out(MillGlare.OUT - 2.0, g.turn)) > 0.9, "half laced, from the middle out"); ok(g.falls(out(80.0, 0.0)) > 0.99, "but not beyond its edge")
	g.laced = 1.0; ok(g.cut(Vector2(30, 0)) and g.falls(out(30.0, g.turn)) > 0.9, "a hole cut in it lets it in"); for n in 100: g.step(0.1)
	ok(g.falls(out(30.0, g.turn)) > 0.9, "and goes round with it"); ok(not g.cut(Vector2(500, 0)), "there is nothing to cut out there"); while g.cut(Vector2(10, 10)): pass
	ok(g.holes.size() == MillGlare.HOLES, "and only so many"); ok(g.mend(Vector2(30, 0.5)) and g.falls(out(30.0, g.turn)) == 0.0, "one can be laced up again"); ok(not g.mend(Vector2(-30, 0)), "if it is there")


## The deck there: a door that runs off a plate, and those who stand about on it.
func _aboard() -> void:
	var s := MillSim.new_game(); var p := s.parasol; var at := MillParasol.AT; s.about.assign([at + Vector3(29, 0, 11.6)]); p.glare.turn = PI; p.glare.rate = 0.0; p.glare.brake = 1.0; p.held = true
	var plate: Vector3 = MillParasol.CELLS[0][0]; var from := Vector3(30.0, 0.9, 13.4); var n := s.add(MillParasol.FOIL, at + from); var faces := MillGlare.aimed(plate - from); s.items[n].turn = Quaternion(Vector3.BACK, faces)
	for k in 100: p.step(s, 0.1)
	ok(p.door == 0.0 and p.gets[0] == 0.0, "in the dark a sheet opens nothing"); p.glare.turn = 0.41; for k in 30: p.step(s, 0.1)
	ok(p.gets[0] > 900.0 and p.door > 0.3, "in the shaft it sends enough to run the door: %.0f W, %.2f" % [p.gets[0], p.door]); s.items[n].at = Vector3(5, 1, 40); var was := p.door; for k in 30: p.step(s, 0.1)
	ok(p.door == was, "taken home it does nothing, and the door stands where it stopped"); ok(s.chill.heat() > 0.05, "whoever stands in it gets hot: %.2f" % s.chill.heat())
	s.events.clear(); for k in 1200: p.step(s, 0.1)
	ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "seized"), "and in the end stops"); s.about.assign([Vector3(5, 0, 40)]); for k in 1200: s.kettle.step(s, 0.1)
	ok(s.chill.heat() == 0.0, "at home it goes off"); var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(d) and absf(u.parasol.door - was) < 0.001, "the door is kept")
	for junk: Variant in [1, {}, {"glare": d.parasol.glare, "door": 3}, {"glare": 1, "door": 0}]: var b := d.duplicate(true); b.parasol = junk; ok(not MillSim.new().restore(b), "junk is refused: %s" % [str(junk).left(40)])
	d.erase("parasol"); ok(MillSim.new().restore(d), "a game saved before there was one is not")


## The lever at the mast, and light on what it floats by.
func _mast() -> void:
	var s := MillSim.new_game(); var p := s.parasol; var at := MillParasol.AT; s.about.assign([at + MillParasol.LEVER]); for k in 6000: p.glare.step(0.1)
	ok(p.glare.rate > 0.018, "it goes round by itself: %.4f" % p.glare.rate); s.mast(); ok(p.held, "the lever is over"); var t := 0.0
	while p.glare.rate > 0.0 and t < 90.0: p.step(s, 0.1); t += 0.1
	ok(t > 12.0 and t < 40.0, "it comes to a stop: %.0f s" % t); s.mast(); ok(not p.held, "and back"); for k in 1200: p.step(s, 0.1)
	ok(p.glare.rate > 0.008, "and it is off again: %.4f" % p.glare.rate)
	# A sheet turned on the bearing, from the edge of the dark.
	p.glare.turn = 0.0; p.glare.rate = 0.0; p.glare.brake = 1.0; p.held = true; var from := Vector3(26.0, 1.2, 0.0); var n := s.add(MillParasol.FOIL, at + from); s.items[n].turn = Quaternion(Vector3.BACK, MillGlare.aimed(MillParasol.COLLAR - from)); t = 0.0
	while p.glare.floats() and t < 400.0: p.step(s, 0.1); t += 0.1
	ok(t > 20.0 and t < 240.0, "light on the bearing drops it: %.0f s" % t); s.items[n].at = Vector3(5, 1, 40); t = 0.0
	while not p.glare.floats() and t < 900.0: p.step(s, 0.1); t += 0.1
	ok(t < 600.0, "in the dark it takes hold again: %.0f s" % t)


## What lies there is there when somebody first comes, and not again.
func _stock() -> void:
	var s := MillSim.new_game(); var foils := func() -> Array: return s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == MillParasol.FOIL)
	s.about.assign([Vector3(0, 0, 40)]); s.parasol.step(s, 0.1); ok(foils.call().is_empty(), "none while nobody is there"); s.about.assign([MillParasol.AT + Vector3(6, 0, -15)]); s.parasol.step(s, 0.1)
	var all: Array = foils.call(); ok(all.size() == MillParasol.LIES.size() and all.all(func(i: Dictionary) -> bool: return MillParasol.within(i.at)), "%d sheets" % all.size()); ok(all.filter(func(i: Dictionary) -> bool: return i.fuel < 0.5).size() == 1, "one of them old"); s.items.clear(); s.parasol.step(s, 0.1); ok(foils.call().is_empty(), "and only once")


## The tear laced and unlaced, a hole cut and mended.
func _skins() -> void:
	var s := MillSim.new_game(); var p := s.parasol; var at := MillParasol.AT; ok(absf(p.glare.laced - MillParasol.BEGUN) < 0.001, "somebody had begun on it"); p.glare.turn = 0.7; p.glare.rate = 0.0; p.held = true
	ok(s.lace() != "", "not from down here"); s.about.assign([at + p.lace_at() - Vector3(0, 1.2, 0)]); var was := p.glare.laced; ok(s.lace() == "" and p.glare.laced > was, "a stitch"); ok(s.lace() == "", "and the next, from the same place"); var n := 0
	while p.glare.laced < 1.0 and n < 60: s.about.assign([at + p.lace_at() - Vector3(0, 1.2, 0)]); s.lace(); n += 1
	ok(p.glare.laced >= 1.0 and n < 30, "all of it, in %d" % n); ok(p.glare.falls(out(40, 0.7)) < 0.01, "and it is dark"); ok(s.lace() != "", "with nothing left to lace")
	var end := at + p.lace_at(); for k in 12: p.slit(s, end, 0.1)
	ok(p.glare.laced < 1.0, "cut, it opens again: %.2f" % p.glare.laced); was = p.glare.laced
	# Away from the lacing a hole is burnt through all five skins.
	var spot := at + Vector3(cos(2.2) * 33.0, MillGlare.HIGH, sin(2.2) * 33.0); for k in 10: p.slit(s, spot, 0.1)
	ok(p.glare.holes.is_empty(), "not at once"); for k in 40: p.slit(s, spot, 0.1)
	ok(p.glare.holes.size() == 1 and p.glare.laced == was, "a hole"); ok(p.glare.falls(out(33, 2.2)) > 0.9, "and light under it"); for k in 60: p.slit(s, spot, 0.1)
	ok(p.glare.holes.size() == 1, "not two in one place"); s.about.assign([spot - Vector3(0, 1.4, 0)]); ok(s.lace() == "" and p.glare.holes.is_empty(), "laced over, it is gone"); p.slit(s, at + Vector3(500, 60, 0), 9.0); ok(p.glare.holes.is_empty(), "nothing out where there is no shade")
	# In front of it there is nothing in the way; and whoever holds to the back of it goes round with it.
	ok(p.glare.falls(Vector3(30, 61.0, 20)) == 1.0, "all of the sun, in front"); ok(p.goes_round(at + Vector3(30, 40, 0), 1.0) == Vector3.ZERO, "nothing carries one half way up"); p.glare.rate = TAU / MillGlare.ROUND; var by := p.goes_round(at + Vector3(30, 59, 0), 1.0); ok(absf(by.length() - 0.628) < 0.01 and by.z > 0.6, "and at the shade it does: %s" % by); p.glare.rate = 0.0
	var d: Dictionary = JSON.parse_string(JSON.stringify(s.save())); d.parasol.held = 3; ok(not MillSim.new().restore(d), "junk is refused")


## Waking the one at the last bed with what light there is: too much from near by, a little from far off, and none from behind a wall.
func _ward() -> void:
	var s := MillSim.new_game(); var p := s.parasol; var at := MillParasol.AT; s.about.assign([at + Vector3(39.0, 0, 5.0)]); p.held = true; p.glare.brake = 1.0; p.glare.rate = 0.0; p.glare.laced = 0.0; var chest: Vector3 = MillParasol.SITS + MillParasol.PARTS_AT[0]
	ok(p.glare.falls(chest) < 0.01, "it is never in the sun itself"); p.glare.turn = atan2(-16.0, 39.7); ok(p.glare.falls(Vector3(39.7, 1.2, -16.0)) > 0.9, "but two steps from it one can be"); ok(p.glare.falls(Vector3(37.4, 1.2, -16.0)) < 0.1, "and not beside the roof light")
	var set_ := func(from: Vector3, fuel: float) -> int: var n := s.add(MillParasol.FOIL, at + from); s.items[n].fuel = fuel; s.items[n].turn = Quaternion(Vector3.BACK, MillGlare.aimed(chest - from)); return n
	var run := func(most: float) -> float:
		var t := 0.0
		while t < most and not p.sitter.awake and not p.sitter.cracked(): p.step(s, 0.1); t += 0.1
		return t
	var n: int = set_.call(Vector3(39.7, 1.2, -16.0), 1.0); var t: float = run.call(60.0); ok(p.sitter.cracked(), "a new sheet from close by cracks it: %.0f s" % t); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "cracks"), "aloud"); s.items[n].at = Vector3(5, 1, 40)
	p.sitter = MillSitter.new(); n = set_.call(Vector3(39.7, 1.2, -16.0), 0.0); t = run.call(900.0); ok(p.sitter.awake, "an old dull one wakes it: %.0f s, %s" % [t, p.sitter.warm]); ok(s.events.any(func(e: Dictionary) -> bool: return e.what == "wakes"), "and it is told"); s.items[n].at = Vector3(5, 1, 40)
	p.sitter = MillSitter.new(); p.glare.turn = atan2(9.0, 39.7); n = set_.call(Vector3(39.7, 1.2, 9.0), 1.0); t = run.call(900.0); ok(p.sitter.awake, "and so does a new one from the far end: %.0f s, %s" % [t, p.sitter.warm]); s.items[n].at = Vector3(5, 1, 40)
	p.sitter = MillSitter.new(); p.glare.turn = atan2(-16.0, 32.0); n = set_.call(Vector3(32.0, 1.2, -16.0), 0.0); run.call(120.0); ok(p.sitter.warm[0] < 91.0, "through a wall, nothing: %.0f" % p.sitter.warm[0]); s.items[n].at = Vector3(5, 1, 40)
	# In at the door, once it stands open, and down the room from a second sheet.
	p.glare.turn = atan2(14.6, 31.0); var d := Vector3(39.7, 1.3, 14.6); var a: int = s.add(MillParasol.FOIL, at + Vector3(31.0, 1.2, 14.6)); s.items[a].turn = Quaternion(Vector3.BACK, MillGlare.aimed(d - Vector3(31.0, 1.2, 14.6))); var b: int = s.add(MillParasol.FOIL, at + d); s.items[b].turn = Quaternion(Vector3.BACK, ((chest - d).normalized() - Vector3(1, 0, 0)).normalized())
	run.call(60.0); ok(p.sitter.warm[0] < 91.0, "the door is shut"); p.door = 1.0; run.call(60.0); ok(p.sitter.warm[0] > 100.0, "and with it open, in by two sheets: %.0f" % p.sitter.warm[0])
	var kept: Dictionary = JSON.parse_string(JSON.stringify(s.save())); var u := MillSim.new(); ok(u.restore(kept) and absf(u.parasol.sitter.warm[0] - p.sitter.warm[0]) < 0.01, "how far on it is, is kept"); kept.parasol.sitter = {}; ok(not MillSim.new().restore(kept), "junk is refused")


func _kept() -> void:
	var g := MillGlare.new(); g.turn = 2.0; g.rate = 0.01; g.brake = 0.4; g.laced = 0.3; g.bearing = 95.0; g.cut(Vector2(12, 5)); var d: Dictionary = JSON.parse_string(JSON.stringify(g.save())); ok(MillGlare.sound(d), "it can be kept"); var u := MillGlare.new(); u.restore(d); ok(u.save() == g.save(), "and is as it was")
	for junk: Variant in [null, 1, {}, {"turn": "a"}, d.merged({"rate": NAN}, true), d.merged({"rate": 9.0}, true), d.merged({"holes": [1]}, true), d.merged({"holes": [[1, 2], [3, "x"]]}, true), d.merged({"holes": range(50).map(func(_k: int) -> Array: return [1, 1])}, true), d.merged({"laced": -4}, true), d.merged({"bearing": INF}, true)]: ok(not MillGlare.sound(junk), "junk is not: %s" % [junk])
