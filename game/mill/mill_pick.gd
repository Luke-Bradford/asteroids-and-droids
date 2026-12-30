class_name MillPick
extends RefCounted
## Picks: boats for one, gripped to the asteroids they were boring. Which rocks have one, and how each ended, is dealt afresh for every
## game. All of one is steel by the hall's own rules, so it comes apart wherever it is cut and holds wherever it is still held.
## No pictures here. See docs/superpowers/specs/2026-12-26-the-open-system.md.

## How one can have ended: its tank burst; a foot let go; it was sold and swept clean; or it was switched off by hand, and waits.
const ENDS: Array[String] = ["tank", "foot", "sold", "waiting"]
const FEW := 3
const DRILLER := "foot"
## Where a thing is that lies on a rock the ship is not beside: this, and which rock. Its place is then told from the rock's middle.
const ON := "rock:"
## A droid this near has seen what became of it.
const NEAR := 7.0
## The cab lies on its side like a barrel, eight staves round, and stands this high. Metres.
const HIGH := 2.35
const ROUND := 1.06
const HALF := 1.02
const STANCE := 2.6
const SHOE := 0.14
const KNEE := Vector3(1.95, 2.0, 1.95)
const MAST := 1.8
## How far from the middle of an end its rounded planks lie.
const GORE := 0.62
## How long a gas bottle is, without its round ends; how far out it is strapped; and round which way, the two of them.
const FLASK := 1.3
const STRAPPED := 1.33
const BOTTLES: Array[float] = [4.6, 5.6]
## Shapes that only she is made of.
const HERS := ["stave", "plank", "gore", "shoe", "mast", "flask", "chuck", "bit", "pivot"]
## Where the seat stands on its post.
const SEAT := Vector3(0.52, -0.62, 0.20)
## How far the door stands open, in degrees up from shut: thrown right back, or as somebody left it who meant to come home.
const OPEN := 112.0
const AJAR := 88.0
## Which stave is the door. It swings up from its top edge.
const DOOR := 2
## How fast one lets go of its rock when the last foot is cut: the legs were holding it down against their own spring.
const SPRINGS := 0.22

static var _found := {}

var deals := 0


## Which rock has which: {rock: how it ended}. Never the first rock, whose light is already lit and whose boat is gone.
static func dealt(by: int) -> Dictionary:
	var rng := RandomNumberGenerator.new(); rng.seed = hash([by, "picks"]); var rocks := range(1, MillBelt.SHOAL); var ends := ENDS.duplicate(); var out := {}
	for k in FEW: out[rocks.pop_at(rng.randi_range(0, rocks.size() - 1))] = ends.pop_at(rng.randi_range(0, ends.size() - 1))
	# The one with the drill in it is always among them, for there is no other drill.
	if DRILLER in ends: out[out.keys().back()] = DRILLER
	return out


# --- where ------------------------------------------------------------------------------------------

## Metres down to the stone from a place, going `way`, or -1 if there is none within `reach`.
static func _down(g: MillGround, from: Vector3, way: Vector3, reach: float) -> float:
	var t := 0.0
	while t < reach:
		var d := g.shown(from + way * t)
		if d >= 0.0:
			var lo := t - 0.25; var hi := t
			for k in 5:
				var m := (lo + hi) * 0.5
				if g.shown(from + way * m) >= 0.0: hi = m
				else: lo = m
			return hi
		t += 0.25
	return -1.0


## How high the stone is at a place round one, in its own space.
static func ground(g: MillGround, t: Transform3D, x: float, z: float) -> float: var d := _down(g, t * Vector3(x, 3.5, z), -t.basis.y, 9.0); return 3.5 - d if d >= 0.0 else -9.0


## Where a leg set down near a place would find its hold: it feels about, and takes the spot with the most stone all round it, not the edge
## of a boulder.
static func hold(g: MillGround, t: Transform3D, x: float, z: float) -> Vector3:
	var best := Vector3(x, -9.0, z); var most := -INF
	for c: Vector2 in [Vector2.ZERO, Vector2(0.3, 0), Vector2(-0.3, 0), Vector2(0, 0.3), Vector2(0, -0.3), Vector2(0.45, 0.45), Vector2(0.45, -0.45), Vector2(-0.45, 0.45), Vector2(-0.45, -0.45)]:
		var p := Vector3(x + c.x, 0, z + c.y); p.y = ground(g, t, p.x, p.z) - 0.05; var least := INF
		for w: Vector2 in [Vector2(0.18, 0.18), Vector2(0.18, -0.18), Vector2(-0.18, 0.18), Vector2(-0.18, -0.18)]: least = minf(least, g.shown(t * (p + Vector3(w.x, 0, w.y))))
		if least > most: most = least; best = p
		if most > -0.12: break
	return best


## Which way the stone faces where a foot is, near enough: a shoe turns on its ball to lie flat, but no more than half way over.
static func slope(g: MillGround, t: Transform3D, at: Vector3) -> Vector3:
	var n := Vector3((g.shown(t * (at + Vector3(0.2, 0, 0))) - g.shown(t * (at - Vector3(0.2, 0, 0)))) * -1.0, (g.shown(t * (at + Vector3(0, 0.2, 0))) - g.shown(t * (at - Vector3(0, 0.2, 0)))) * -1.0, (g.shown(t * (at + Vector3(0, 0, 0.2))) - g.shown(t * (at - Vector3(0, 0, 0.2)))) * -1.0)
	if n.length() < 0.001: return Vector3.UP
	n = n.normalized(); var over := n.angle_to(Vector3.UP); return n if over < 0.75 else Vector3.UP.slerp(n, 0.75 / over)


## Where on a rock one sits, in the rock's own space: y is out of the stone, and the door, +z, is toward the ship. The flattest of a few
## places that the line reaches and the ship can see.
static func spot(k: int, by: int) -> Transform3D:
	var key := [k, by]; if _found.has(key): return _found[key]
	var g := MillGround.new(MillBelt.ROCKS[k]); var rng := RandomNumberGenerator.new(); rng.seed = hash([by, k, "spot"]); var size: float = MillBelt.ROCKS[k].size
	var eye := MillReel.EYE - Vector3(MillGround.HULL + MillBelt.GAP + size, MillBelt.HIGH, MillGround.MOUTH); var best := Transform3D.IDENTITY; var least := INF
	for tries in 90:
		# Off to one side of where the ship cuts.
		var a := rng.randf() * TAU; var off := deg_to_rad(rng.randf_range(30.0, 46.0)); var way := (Vector3.LEFT * cos(off) + (Vector3.UP * sin(a) + Vector3.BACK * cos(a)) * sin(off)).normalized()
		var far := _down(g, way * size * 1.25, -way, size); if far < 0.0: continue
		var p := way * (size * 1.25 - far); var n := -Vector3(g.shown(p + Vector3(2.5, 0, 0)) - g.shown(p - Vector3(2.5, 0, 0)), g.shown(p + Vector3(0, 2.5, 0)) - g.shown(p - Vector3(0, 2.5, 0)), g.shown(p + Vector3(0, 0, 2.5)) - g.shown(p - Vector3(0, 0, 2.5))).normalized()
		if n.dot((eye - p).normalized()) < 0.45 or p.distance_to(eye) > MillReel.LONG - 12.0 or Vector2(p.y, p.z).length() < 9.0: continue
		var z := eye - p; z = (z - n * z.dot(n)).normalized(); var t := Transform3D(Basis(n.cross(z), n, z), p); var high := -INF; var low := INF
		for c: Vector2 in [Vector2.ZERO, Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
			var h := ground(g, t, c.x * STANCE, c.y * STANCE)
			high = maxf(high, h); low = minf(low, h)
		# No boulder may stand where the cab is, whichever way it came to lie.
		if _filled(g, t.translated_local(Vector3(0, maxf(0.0, high - 0.5), 0))): continue
		if high - low < least: least = high - low; best = t.translated_local(Vector3(0, maxf(0.0, high - 0.5), 0))
		if least < 0.7: break
	_found[key] = best; return best


## Is there stone in the way of a cab here, or of its knees, as it stood or as it leans with two feet gone?
static func _filled(g: MillGround, t: Transform3D) -> bool:
	for lean: Transform3D in [Transform3D.IDENTITY, leaning()]:
		for x: float in [-1.0, 0.0, 1.0]: for a in 8: if g.shown(t * lean * (Vector3(x * (HALF + 0.2), HIGH, 0) + _out(PI / 4 * a) * (ROUND + 0.15))) > -0.1: return true
		for x: float in [-1.0, 1.0]:
			if g.shown(t * lean * Vector3(x, HIGH + 0.7, 2.0)) > -0.1: return true
			for z: float in [-1.0, 1.0]: if g.shown(t * lean * Vector3(KNEE.x * x, KNEE.y + 0.35, KNEE.z * z)) > -0.1: return true
	for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: for down: float in [0.3, 0.55, 0.75]: if g.shown(t * Vector3(lerpf(KNEE.x, STANCE, down) * x, lerpf(KNEE.y + 0.35, 0.0, down), lerpf(KNEE.z, STANCE, down) * z)) > -0.08: return true
	return false


## How she lies when the feet on one side have let go: heeled over about the two that have not.
static func leaning() -> Transform3D: var hold_ := Vector3(STANCE, 0, 0); var turn := Basis(Vector3.BACK, deg_to_rad(-19.0)); return Transform3D(turn, hold_ - turn * hold_)


## The loose stones of a rock without those that were in the way of a leg or a drill: whoever set one down there kicked them clear.
static func cleared(all: Array[Transform3D], k: int, by: int) -> Array[Transform3D]:
	var end: String = dealt(by).get(k, "")
	if end == "": return all
	var t := spot(k, by); var lines: Array = []
	for p: Dictionary in drawn(k, by, end).steel.parts: if p.p in ["tube", "pipe", "shoe", "chuck"]: var half: Vector3 = p.turn * Vector3(p.l * 0.5, 0, 0); lines.append([t * (p.at - half), t * (p.at + half)])
	return all.filter(func(e: Transform3D) -> bool:
		if e.origin.distance_to(t.origin) > 6.0: return true
		if Geometry3D.get_closest_point_to_segment(e.origin, t * Vector3(-HALF, HIGH, 0), t * Vector3(HALF, HIGH, 0)).distance_to(e.origin) < e.basis.x.length() * 0.8 + 1.5: return false
		return lines.all(func(l: Array) -> bool: return Geometry3D.get_closest_point_to_segment(e.origin, l[0], l[1]).distance_to(e.origin) > e.basis.x.length() * 0.8 + 0.2))


# --- what one is made of ------------------------------------------------------------------------------

## Parts and what joins them, put together one at a time.
class Frame:
	var parts: Array = []
	var joins: Array = []
	var pins: Array = []

	func add(p: Dictionary) -> int: parts.append(p); return parts.size() - 1
	func join(a: int, b: int, at: Vector3) -> void: joins.append([a, b, at])
	func pin(at: Vector3) -> void: for p: Dictionary in MillSteel.weld(at, Vector3.UP): p.at.y = at.y; pins.append(p)
	func turn(t: Transform3D) -> void:
		var q := t.basis.get_rotation_quaternion()
		for p: Dictionary in parts: p.at = t * p.at; p.turn = (q * p.turn).normalized()
		for j: Array in joins: j[2] = t * j[2]


static func _out(a: float) -> Vector3: return Vector3(0, cos(a), sin(a))


## One as it is now, in the space of its spot: its steel, and what lies in it and about it, each [kind, place, how it lies].
static func drawn(k: int, by: int, end: String) -> Dictionary:
	var rng := RandomNumberGenerator.new(); rng.seed = hash([by, k, end]); var g := MillGround.new(MillBelt.ROCKS[k]); var spot := spot(k, by); var f := Frame.new(); var mid := Vector3(0, HIGH, 0); var rings: Array = [[], []]
	# Two hoops, and the staves on them. Three of them are bent out like petals where the tank burst.
	for e in 2:
		for j in 8: var a := PI / 4 * j; rings[e].append(f.add(MillSteel.between("tube", mid + Vector3(HALF * (e * 2 - 1), 0, 0) + _out(a - PI / 8) * 1.028, mid + Vector3(HALF * (e * 2 - 1), 0, 0) + _out(a + PI / 8) * 1.028)))
		for j in 8: f.join(rings[e][j], rings[e][(j + 1) % 8], mid + Vector3(HALF * (e * 2 - 1), 0, 0) + _out(PI / 4 * (j + 0.5)) * 1.028)
	for j in 8:
		# Whoever bought her cargo had the door too.
		if j == DOOR and end == "sold": continue
		var a := PI / 4 * j; var out := _out(a); var bent := 0.0
		if j == DOOR:
			var edge := mid + _out(a - PI / 8) * ROUND; var swing := Quaternion(Vector3.RIGHT, -deg_to_rad(AJAR if end == "waiting" else OPEN)); var door := f.add(MillSteel.part("stave", HALF * 2.0 + 0.16, edge + swing * (mid + out * ROUND - edge), swing * Quaternion(Vector3.RIGHT, a)))
			for e in 2: f.join(door, rings[e][j], edge + Vector3(HALF * (e * 2 - 1), 0, 0))
			continue
		if end == "tank" and j in [6, 7]: bent = deg_to_rad([58.0, 34.0][j - 6])
		var lies := Quaternion(Vector3.RIGHT, a); var hinge := mid + out * ROUND + Vector3(-HALF, 0, 0); if bent > 0.0: lies = Quaternion(Vector3.RIGHT.cross(out).normalized(), bent) * lies
		var long := (HALF * 2.0 + 0.16) * (0.55 if bent > 0.0 else 1.0); var n := f.add(MillSteel.part("stave", long, hinge + lies * Vector3(long * 0.5 - 0.08, 0, 0), lies))
		if bent > 0.0:
			# Burst, it tore across and the end of it went on over.
			var tip := hinge + lies * Vector3(long - 0.09, 0, 0); var on := Quaternion(Vector3.RIGHT.cross(out).normalized(), deg_to_rad(38.0)) * lies; f.join(f.add(MillSteel.part("stave", long * 0.62, tip + on * Vector3(long * 0.31, 0, 0), on)), n, tip)
		f.join(n, rings[0][j], hinge - out * 0.04); if bent == 0.0: f.join(n, rings[1][j], hinge + Vector3(HALF * 2.0, 0, 0) - out * 0.04)
		if end != "sold" and j in [5, 6]:
			# Strapped under her at the back. Where one has burst, half of it has gone out with the stave it was on.
			var by_ := _out(PI / 4 * BOTTLES[j - 5]) * STRAPPED; var torn := bent > 0.0; var l := FLASK * 0.42 if torn else FLASK; var run := (l - FLASK) * 0.5; var pushed := Quaternion(Vector3.RIGHT.cross(out).normalized(), bent) if torn else Quaternion.IDENTITY
			var bottle := MillSteel.part("flask", l, hinge + pushed * (mid + by_ + Vector3(run, 0, 0) - hinge), pushed); bottle.run = run; var b := f.add(bottle); f.join(b, n, hinge + pushed * (mid + by_ * 0.85 + Vector3(-0.45, 0, 0) - hinge))
			if not torn: f.join(b, n, mid + by_ * 0.85 + Vector3(0.45, 0, 0))
		if j == 4 and end != "sold":
			var deep := 1.75 - ground(g, spot, 0, 0) if end == "waiting" else 0.0; var foot := mid + out * (ROUND + (deep if deep > 0.0 else 0.85)); var d := f.add(MillSteel.between("pipe", mid + out * (ROUND - 0.9 if end == "waiting" else ROUND - 0.7), foot)); f.join(d, n, mid + out * ROUND)
			var c := f.add(MillSteel.between("chuck", mid + out * (ROUND - 0.44), mid + out * (ROUND - 0.08))); f.join(c, d, mid + out * (ROUND - 0.26)); f.join(c, n, mid + out * (ROUND - 0.06)); if deep <= 0.0: f.join(f.add(MillSteel.between("bit", foot, foot + out * 0.22)), d, foot)
			if end == "waiting": f.pin(Vector3(0, ground(g, spot, 0, 0) - 0.1, 0))
		if j == 4:
			var under := mid + SEAT; f.join(f.add(MillSteel.between("tube", Vector3(under.x, mid.y - 0.985, under.z), under)), n, Vector3(under.x, mid.y - 0.98, under.z))
			if end == "sold": f.join(f.add(MillSteel.between("chuck", mid + out * (ROUND - 0.44), mid + out * (ROUND - 0.08))), n, mid + out * (ROUND - 0.06))
		if j == 0: var at := mid + out * ROUND + Vector3(0.6, 0, 0); f.join(f.add(MillSteel.between("mast", at, at + Vector3(0, MAST, 0), true)), n, at)
	# The ends: three planks across the back, two across the front, with a window between.
	var rounds: Array = []
	for r: Array in [[-1, GORE], [-1, 0.0], [-1, -GORE], [1, GORE], [1, -GORE]]:
		var at := mid + Vector3((HALF + 0.10) * r[0], r[1], 0); var up := -1.0 if r[1] < 0.0 else 1.0; var n := f.add(MillSteel.part("plank" if r[1] == 0.0 else "gore", 1.97, at, Basis(Vector3.BACK * up, Vector3.RIGHT, Vector3.UP * up).get_rotation_quaternion())); var on: Array = rings[int(r[0] > 0)]; if r[0] > 0: rounds.append([n, up])
		for s: float in [-1.0, 1.0]: f.join(n, on[(2 if s > 0 else 6) if r[1] == 0.0 else ((1 if s > 0 else 7) if r[1] > 0.0 else (3 if s > 0 else 5))], at + (Vector3(0, 0, s * 0.95) if r[1] == 0.0 else Vector3(0, up * 0.13, s * 0.71)))
	# Two bars across the window.
	for s: float in [-1.0, 1.0]: var at := mid + Vector3(HALF + 0.10, 0, s * 0.34); var n := f.add(MillSteel.between("rail", at - Vector3(0, 0.36, 0), at + Vector3(0, 0.36, 0))); for p: Array in rounds: f.join(n, p[0], at + Vector3(0, 0.33 * p[1], 0))
	# Where a foot let go she has heeled over about the two that did not.
	var heel := leaning() if end == "foot" else Transform3D.IDENTITY
	var legs: Array = []
	for s: Vector2 in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
		var root := mid + Vector3(HALF * s.x, 0, 0) + _out(PI / 4 * (3 if s.y > 0 else 5)) * 0.98; var hip := root + Vector3(0.24 * s.x, 0, 0); var knee := Vector3(KNEE.x * s.x, KNEE.y + 0.35, KNEE.z * s.y); var on: int = rings[int(s.x > 0)][3 if s.y > 0 else 5]; var n := f.add(MillSteel.between("beam", hip, knee)); var joint := f.add(MillSteel.between("pivot", root, root + Vector3(0.38 * s.x, 0, 0))); f.join(joint, on, root); f.join(n, joint, hip)
		var pin := (knee - hip).cross(Vector3.UP).normalized() * 0.15; var bends := f.add(MillSteel.between("pivot", knee - pin, knee + pin)); f.join(bends, n, knee); legs.append([bends, knee, s])
	f.turn(heel)
	for l: Array in legs:
		var s: Vector2 = l[2]; var knee: Vector3 = heel * l[1]; var holds: bool = end != "foot" or s.x > 0.0; var foot := hold(g, spot, STANCE * s.x, STANCE * s.y)
		if foot.y < -2.6: foot.y = -2.6; holds = false
		if not holds: foot = heel * (Vector3(STANCE * s.x, 0.1, STANCE * s.y))
		var sole := foot + (heel.basis.y if not holds else slope(g, spot, foot)) * SHOE; var n := f.add(MillSteel.between("tube", knee, sole)); f.join(n, l[0], knee); f.join(f.add(MillSteel.between("shoe", foot, sole)), n, sole); if holds: f.pin(foot)
	var things: Array = []
	for i: Array in _aboard(end, rng): things.append([i[0], heel * (mid + i[1]), heel.basis.get_rotation_quaternion() * Quaternion(Vector3.UP, i[2])])
	if end == "tank":
		# All one way from where the tank was: that is how it is known to have burst.
		var way := Vector3(rng.randf_range(-0.25, 0.25), 0.75, -1.0).normalized(); var far := 5.0
		for kind: String in ["JunkPipe", "JunkPanel", "JunkBox", "JunkPanel", "JunkPipe"]: things.append([kind, mid + way * far + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * far * 0.03, Quaternion(Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized(), rng.randf() * TAU)]); far += rng.randf_range(1.5, 4.0)
	return {"steel": MillSteel.whole(f.parts, f.joins, f.pins), "things": things}


## The days somebody spent in one, scratched on a plate and hung on the end wall, by the chair.
const TALLY: Array = ["Tally", Vector3(-1.066, 0.10, 0.16), PI / 2]
## What is still in the cab, from its middle.
static func _aboard(end: String, rng: RandomNumberGenerator) -> Array:
	match end:
		"waiting": return [["Cores", Vector3(-0.55, -0.45, -0.40), 0.0], ["Canister", Vector3(0.62, -0.36, -0.42), 0.3], ["Canister", Vector3(0.14, -0.36, -0.46), 1.1], ["JunkChair", SEAT + Vector3(0, 0.44, 0), PI / 2], ["Gloves", Vector3(-0.22, 0.40, 0.34), 0.5], ["Cup", Vector3(-0.42, -0.10, -0.62), 0.4], TALLY]
		"foot": return [["Cores", Vector3(0.40, -0.35, 0.10), rng.randf() * TAU], ["Canister", Vector3(0.62, -0.10, -0.40), rng.randf() * TAU], ["PartDrill", Vector3(0.55, 0.42, -0.20), rng.randf() * TAU], ["JunkBox", Vector3(-0.30, 0.10, -0.25), rng.randf() * TAU], ["Gloves", Vector3(-0.55, 0.45, 0.25), rng.randf() * TAU], TALLY]
		"tank": return [["Cores", Vector3(-0.42, -0.35, 0.05), rng.randf() * TAU], ["PartSounder", Vector3(0.50, -0.30, 0.15), rng.randf() * TAU]]
	return [["JunkChair", SEAT + Vector3(0, 0.44, 0), PI / 2], TALLY]


# --- in the game ------------------------------------------------------------------------------------------

func which() -> Dictionary: return dealt(deals)


## Which rock a thing lies on, by where the rules say it is, or -1.
static func rock_of(where: String) -> int:
	if not where.begins_with(ON): return -1
	var k := where.trim_prefix(ON); return int(k) if k.is_valid_int() and str(int(k)) == k and int(k) >= 0 and int(k) < MillBelt.ROCKS.size() else -1


## Set every one of them on its rock.
func lay(s: MillSim) -> void:
	var of := which()
	for k: int in of:
		var spot := spot(k, deals); var turn := spot.basis.get_rotation_quaternion(); var made := drawn(k, deals, of[k]); var n := s.add_steel(made.steel, spot.origin, turn); s.items[n].where = ON + str(k)
		for t: Array in made.things: n = s.add(t[0], spot * (t[1] as Vector3)); s.items[n].turn = (turn * (t[2] as Quaternion)).normalized(); s.items[n].where = ON + str(k); if t[0] == "Cores": s.items[n].of = k


## Is it out among the rocks, neither on the ship's deck nor by the tender?
static func out(p: Vector3) -> bool: return p.x > MillReel.OVER and not MillTender.HULL.grow(6.0).has_point(p - MillTender.AT)


## The ship goes: what is out there stays by the rock it is by. The other ships are thousands of metres off in the numbers, and what lies aboard
## one, or adrift by her, is hers and no rock's.
func part(s: MillSim) -> void:
	var rock := s.belt.middle(s.belt.here); var near := func(p: Vector3) -> bool: return p.length() < MillWire.FAR and p.distance_to(rock) < MillWire.FAR
	for i: Dictionary in s.items.values(): if i.where == "world" and out(i.at) and near.call(i.at): i.where = ON + str(s.belt.here); i.at -= rock


## The ship has come: what is on this rock can be got at. There are places with no rock, and the last of them is a long way off then.
func come(s: MillSim) -> void:
	if s.belt.middle(s.belt.here).length() > MillWire.FAR: return
	for i: Dictionary in s.items.values(): if i.where == ON + str(s.belt.here): i.where = "world"; i.at += s.belt.middle(s.belt.here)


func step(s: MillSim) -> void:
	if s.belt.going(): return
	var end: String = which().get(s.belt.here, ""); if end == "" or s.flags.has("pick_" + end): return
	var at := s.belt.middle(s.belt.here) + spot(s.belt.here, deals) * Vector3(0, HIGH, 0); if s.bodies.any(func(b: Dictionary) -> bool: return at.distance_to(b.me.at) < NEAR): s.flags["pick_" + end] = true


## What the cores from a rock say is in it.
static func reads(k: int) -> String:
	var r: Dictionary = MillBelt.ROCKS[k]; var much := "Thick veins" if r.rich > 0.8 else ("Fair veins" if r.rich > 0.45 else "Thin veins"); var of := "copper, nearly all" if r.copper > 0.7 else ("iron and copper" if r.copper > 0.28 else "iron, nearly all")
	return "Cores, numbered in chalk. %s: %s.%s" % [much, of, " A great deal of ice." if r.ice > 0.6 else (" A little ice." if r.ice > 0.15 else "")]
