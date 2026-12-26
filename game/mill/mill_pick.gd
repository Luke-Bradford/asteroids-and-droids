class_name MillPick
extends RefCounted
## Picks: boats for one, gripped to the asteroids they were boring. Which rocks have one, and how each ended, is dealt afresh for every
## game. All of one is steel by the hall's own rules, so it comes apart wherever it is cut and holds wherever it is still held.
## No pictures here. See docs/superpowers/specs/2026-12-26-the-open-system.md.

## How one can have ended: its tank burst; a foot let go; it was sold and swept clean; or it was switched off by hand, and waits.
const ENDS: Array[String] = ["tank", "foot", "sold", "waiting"]
const FEW := 3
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
const GORE := 0.58
## Which stave is left out, for a door.
const DOOR := 2
## How fast one lets go of its rock when the last foot is cut: the legs were holding it down against their own spring.
const SPRINGS := 0.22

static var _found := {}

var deals := 0


## Which rock has which: {rock: how it ended}. Never the first rock, whose light is already lit and whose boat is gone.
static func dealt(by: int) -> Dictionary:
	var rng := RandomNumberGenerator.new(); rng.seed = hash([by, "picks"]); var rocks := range(1, MillBelt.ROCKS.size()); var ends := ENDS.duplicate(); var out := {}
	for k in FEW: out[rocks.pop_at(rng.randi_range(0, rocks.size() - 1))] = ends.pop_at(rng.randi_range(0, ends.size() - 1))
	return out


# --- where ------------------------------------------------------------------------------------------

## Metres down to the stone from a place, going `way`, or -1 if there is none within `reach`.
static func _down(g: MillGround, from: Vector3, way: Vector3, reach: float) -> float:
	var t := 0.0
	while t < reach:
		var d := g.solid(from + way * t)
		if d >= 0.0:
			var lo := t - 0.25; var hi := t
			for k in 5:
				var m := (lo + hi) * 0.5
				if g.solid(from + way * m) >= 0.0: hi = m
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
		var p := Vector3(x + c.x, 0, z + c.y); p.y = ground(g, t, p.x, p.z) - 0.06; var least := INF
		for w: Vector2 in [Vector2(0.18, 0.18), Vector2(0.18, -0.18), Vector2(-0.18, 0.18), Vector2(-0.18, -0.18)]: least = minf(least, g.solid(t * (p + Vector3(w.x, 0, w.y))))
		if least > most: most = least; best = p
		if most > -0.12: break
	return best


## Where on a rock one sits, in the rock's own space: y is out of the stone, and the door, +z, is toward the ship. The flattest of a few
## places that the line reaches and the ship can see.
static func spot(k: int, by: int) -> Transform3D:
	var key := [k, by]; if _found.has(key): return _found[key]
	var g := MillGround.new(MillBelt.ROCKS[k]); var rng := RandomNumberGenerator.new(); rng.seed = hash([by, k, "spot"]); var size: float = MillBelt.ROCKS[k].size
	var eye := MillReel.EYE - Vector3(MillGround.HULL + MillBelt.GAP + size, MillBelt.HIGH, MillGround.MOUTH); var best := Transform3D.IDENTITY; var least := INF
	for tries in 60:
		# Off to one side of where the ship cuts.
		var a := rng.randf() * TAU; var off := deg_to_rad(rng.randf_range(30.0, 46.0)); var way := (Vector3.LEFT * cos(off) + (Vector3.UP * sin(a) + Vector3.BACK * cos(a)) * sin(off)).normalized()
		var far := _down(g, way * size * 1.25, -way, size); if far < 0.0: continue
		var p := way * (size * 1.25 - far); var n := -Vector3(g.solid(p + Vector3(2.5, 0, 0)) - g.solid(p - Vector3(2.5, 0, 0)), g.solid(p + Vector3(0, 2.5, 0)) - g.solid(p - Vector3(0, 2.5, 0)), g.solid(p + Vector3(0, 0, 2.5)) - g.solid(p - Vector3(0, 0, 2.5))).normalized()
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
		for x: float in [-1.0, 0.0, 1.0]: for a in 8: if g.solid(t * lean * (Vector3(x * (HALF + 0.2), HIGH, 0) + _out(PI / 4 * a) * (ROUND + 0.15))) > -0.1: return true
		for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: if g.solid(t * lean * Vector3(KNEE.x * x, KNEE.y + 0.35, KNEE.z * z)) > -0.1: return true
	return false


## How she lies when the feet on one side have let go: heeled over about the two that have not.
static func leaning() -> Transform3D: var hold_ := Vector3(STANCE, 0, 0); var turn := Basis(Vector3.BACK, deg_to_rad(-19.0)); return Transform3D(turn, hold_ - turn * hold_)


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
		if j == DOOR: continue
		var a := PI / 4 * j; var out := _out(a); var bent := 0.0
		if end == "tank" and j in [5, 6, 7]: bent = deg_to_rad([9.0, 58.0, 34.0][j - 5])
		var lies := Quaternion(Vector3.RIGHT, a); var hinge := mid + out * ROUND + Vector3(-HALF, 0, 0); if bent > 0.0: lies = Quaternion(Vector3.RIGHT.cross(out).normalized(), bent) * lies
		var long := HALF * 2.0 + 0.16; var n := f.add(MillSteel.part("stave", long, hinge + lies * Vector3(long * 0.5 - 0.08, 0, 0), lies)); f.join(n, rings[0][j], hinge - out * 0.04); if bent == 0.0: f.join(n, rings[1][j], hinge + Vector3(HALF * 2.0, 0, 0) - out * 0.04)
		if j == 4 and end != "sold":
			var deep := 1.75 - ground(g, spot, 0, 0) if end == "waiting" else 0.0; var foot := mid + out * (ROUND + (deep if deep > 0.0 else 0.85)); var d := f.add(MillSteel.between("pipe", mid + out * (ROUND - 0.9 if end == "waiting" else ROUND - 0.7), foot)); f.join(d, n, mid + out * ROUND)
			if end == "waiting": f.pin(Vector3(0, ground(g, spot, 0, 0) - 0.1, 0))
		if j == 0: var at := mid + out * ROUND + Vector3(0.6, 0, 0); f.join(f.add(MillSteel.between("mast", at, at + Vector3(0, MAST, 0), true)), n, at)
	# The ends: three planks across the back, two across the front, with a window between.
	for r: Array in [[-1, GORE], [-1, 0.0], [-1, -GORE], [1, GORE], [1, -GORE]]:
		var at := mid + Vector3((HALF + 0.10) * r[0], r[1], 0); var up := -1.0 if r[1] < 0.0 else 1.0; var n := f.add(MillSteel.part("plank" if r[1] == 0.0 else "gore", 1.97, at, Basis(Vector3.BACK * up, Vector3.RIGHT, Vector3.UP * up).get_rotation_quaternion())); var on: Array = rings[int(r[0] > 0)]
		for s: float in [-1.0, 1.0]: f.join(n, on[(2 if s > 0 else 6) if r[1] == 0.0 else ((1 if s > 0 else 7) if r[1] > 0.0 else (3 if s > 0 else 5))], at + (Vector3(0, 0, s * 0.95) if r[1] == 0.0 else Vector3(0, up * 0.13, s * 0.71)))
	# Where a foot let go she has heeled over about the two that did not.
	var heel := leaning() if end == "foot" else Transform3D.IDENTITY
	var legs: Array = []
	for s: Vector2 in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]:
		var hip := mid + Vector3(HALF * s.x, 0, 0) + _out(PI / 4 * (3 if s.y > 0 else 5)) * 1.0; var knee := Vector3(KNEE.x * s.x, KNEE.y + 0.35, KNEE.z * s.y); var on: int = rings[int(s.x > 0)][3 if s.y > 0 else 5]; var n := f.add(MillSteel.between("beam", hip, knee)); f.join(n, on, hip); legs.append([n, knee, s])
	f.turn(heel)
	for l: Array in legs:
		var s: Vector2 = l[2]; var knee: Vector3 = heel * l[1]; var holds: bool = end != "foot" or s.x > 0.0; var foot := hold(g, spot, STANCE * s.x, STANCE * s.y)
		if foot.y < -2.6: foot.y = -2.6; holds = false
		if not holds: foot = heel * (Vector3(STANCE * s.x, 0.1, STANCE * s.y))
		var sole := foot + (heel.basis.y if not holds else Vector3.UP) * SHOE; var n := f.add(MillSteel.between("tube", knee, sole)); f.join(n, l[0], knee); f.join(f.add(MillSteel.between("shoe", foot, sole)), n, sole); if holds: f.pin(foot)
	var things: Array = []
	for i: Array in _aboard(end, rng): things.append([i[0], heel * (mid + i[1]), heel.basis.get_rotation_quaternion() * Quaternion(Vector3.UP, i[2])])
	if end == "tank":
		# All one way from where the tank was: that is how it is known to have burst.
		var way := Vector3(rng.randf_range(-0.25, 0.25), 0.75, -1.0).normalized(); var far := 5.0
		for kind: String in ["JunkPipe", "JunkPanel", "JunkBox", "JunkPanel", "JunkPipe"]: things.append([kind, mid + way * far + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * far * 0.03, Quaternion(Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized(), rng.randf() * TAU)]); far += rng.randf_range(1.5, 4.0)
	return {"steel": MillSteel.whole(f.parts, f.joins, f.pins), "things": things}


## What is still in the cab, from its middle.
static func _aboard(end: String, rng: RandomNumberGenerator) -> Array:
	match end:
		"waiting": return [["Cores", Vector3(-0.55, -0.45, -0.40), 0.0], ["Canister", Vector3(0.62, -0.50, -0.45), 0.3], ["Canister", Vector3(0.20, -0.50, -0.50), 1.1], ["JunkChair", Vector3(0.35, -0.30, 0.25), PI / 2]]
		"foot": return [["Cores", Vector3(0.40, -0.35, 0.10), rng.randf() * TAU], ["Canister", Vector3(0.62, -0.10, -0.40), rng.randf() * TAU], ["PartDrill", Vector3(0.55, 0.42, -0.20), rng.randf() * TAU], ["JunkBox", Vector3(-0.30, 0.10, -0.25), rng.randf() * TAU]]
		"tank": return [["Cores", Vector3(-0.50, -0.45, 0.0), rng.randf() * TAU], ["PartSounder", Vector3(0.45, -0.45, 0.20), rng.randf() * TAU]]
	return [["JunkChair", Vector3(0.35, -0.30, 0.0), PI / 2]]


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


## The ship goes: what is out there stays by the rock it is by.
func part(s: MillSim) -> void:
	for i: Dictionary in s.items.values(): if i.where == "world" and out(i.at): i.where = ON + str(s.belt.here); i.at -= s.belt.middle(s.belt.here)


## The ship has come: what is on this rock can be got at.
func come(s: MillSim) -> void:
	for i: Dictionary in s.items.values(): if i.where == ON + str(s.belt.here): i.where = "world"; i.at += s.belt.middle(s.belt.here)


func step(s: MillSim) -> void:
	if s.belt.going(): return
	var end: String = which().get(s.belt.here, ""); if end == "" or s.flags.has("pick_" + end): return
	var at := s.belt.middle(s.belt.here) + spot(s.belt.here, deals) * Vector3(0, HIGH, 0); if s.bodies.any(func(b: Dictionary) -> bool: return at.distance_to(b.me.at) < NEAR): s.flags["pick_" + end] = true


## What the cores from a rock say is in it.
static func reads(k: int) -> String:
	var r: Dictionary = MillBelt.ROCKS[k]; var much := "Thick veins" if r.rich > 0.8 else ("Fair veins" if r.rich > 0.45 else "Thin veins"); var of := "copper, nearly all" if r.copper > 0.7 else ("iron and copper" if r.copper > 0.28 else "iron, nearly all")
	return "Cores, numbered in chalk. %s: %s.%s" % [much, of, " A great deal of ice." if r.ice > 0.6 else (" A little ice." if r.ice > 0.15 else "")]
