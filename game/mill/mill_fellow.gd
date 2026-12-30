class_name MillFellow
extends RefCounted
## The Kettle's second droid. It was told to keep the long way clear, and was scraping when the ice met behind it. Let out, it goes back to
## scraping, and keeps at it while others sleep. When there is nothing left to scrape it comes and stands by them. Rules only.

## Along the long way from her sill: where it was caught, and between which it walks.
const CAUGHT := 18.0
const ENDS := Vector2(13.2, 22.8)
## It is free when no more than so many of the blocks it was frozen into are left.
const LETS := 6
## Seconds, by the ship's clock, that it takes with a scraper over one block: a kilogram every two minutes. How fast it walks, and how near it
## stands to what it is at.
const SLOW := 6.0 * 3600.0
const WALKS := 0.55
const NEAR := 0.80
## Where it is when somebody half wakes, with a block on its way to the hold; and where it waits when all is done, before the slings.
const CARRIES := Vector3(51.2, 0, -16.1)
## At home it goes round the garden's bed, this far out from the middle, and stops so many seconds at each piece of it.
const ROUND := 4.35
const TENDS := 11.0
const SHIES := 1.3
const WAITS := Vector3(48.85, 0, -15.0)
enum {HELD, SCRAPES, CARRYING, DONE, HOME}
## Seconds for it to bring a block over to the ship: out of the hold, across by the beam, and in by the crew's lock.
const BRINGS := 6.0 * 3600.0

var free := false
## Has it come over to the ship, after whoever let it out? And how much of the next block it has brought.
var home := false
var _load := 0.0
var _stops := 0.0
var x := CAUGHT
## Which way along the passage it is working: towards the mess first, as it was.
var way := -1.0
## The block it is at, or -1.
var at := -1


static func round_it(f: MillFloe) -> int:
	var many := 0
	for i in range(MillFloe.HOLDS[0].x, MillFloe.HOLDS[1].x + 1): for j in range(MillFloe.HOLDS[0].y, MillFloe.HOLDS[1].y + 1): for l in range(MillFloe.HOLDS[0].z, MillFloe.HOLDS[1].z + 1): many += int(f.has(Vector3i(i, j, l)))
	return many


func does(s: MillSim) -> int:
	if not free: return HELD
	if home: return HOME
	return DONE if s.kettle.floe.left() == 0 else CARRYING if s.sleep.asleep else SCRAPES
## Where it stands, from her sill or, once home, aboard the ship, and the yaw it faces with. A droid looks along its -z.
func stands(s: MillSim) -> Vector3:
	match does(s):
		DONE: return WAITS
		CARRYING: return CARRIES
		HOME: return MillGarden.MIDDLE + Vector3(cos(x), 0, sin(x)) * ROUND
	return Vector3(x, 0, MillAft.PLANT.get_center().z)
func faces(s: MillSim) -> float:
	match does(s):
		DONE: return PI * 0.5
		CARRYING: return -PI * 0.5
		HOME: return PI * 0.5 - x if at >= 0 else -x + (PI if way > 0.0 else 0.0)
	return PI * 0.5 if way < 0.0 else -PI * 0.5


## So long by the ship's clock, hurried or not. How many kilograms it took off and carried away.
func step(s: MillSim, dt: float, hurry: float) -> float:
	var f := s.kettle.floe
	if not free:
		if round_it(f) > LETS: return 0.0
		free = true; s._say("thaws")
	if home: _tends(s, dt); return -_brings(s, dt)
	if f.left() == 0: at = -1; _follows(s); return 0.0
	if s.sleep.asleep: return _nights(f, dt / SLOW)
	at = _ahead(f)
	if at < 0 and _clear(f): at = f.nearest(Vector3(x, 1.0, WAITS.z)); x = move_toward(x, clampf(MillFloe.middle(at).x - way * NEAR, ENDS.x, ENDS.y), WALKS * dt)
	elif at < 0:
		var to := x + way * WALKS * dt; if to < ENDS.x or to > ENDS.y: way = -way
		x = clampf(to, ENDS.x, ENDS.y)
	return _takes(f, at, dt * hurry / SLOW) if at >= 0 else 0.0


## When everybody has gone home and there is nothing to scrape, it goes after them. It needs the beam for that, as they did.
func _follows(s: MillSim) -> void:
	if home or s.voyage.here != MillVoyage.OUTER or s.intake.pull(s) <= 0.0 or s.about.is_empty() or s.about.any(MillKettle.within): return
	home = true; x = 0.0; at = -1; s._say("follows")


## Round the bed from piece to piece, with a stop at each. It waits for anybody in its way.
func _tends(s: MillSim, dt: float) -> void:
	if s.sleep.asleep: return
	if _stops > 0.0: _stops -= dt; return
	var ahead := x + way * (SHIES * 0.6 / ROUND); var to := MillGarden.MIDDLE + Vector3(cos(ahead), 0, sin(ahead)) * ROUND
	if s.about.any(func(p: Vector3) -> bool: return absf(p.y) < 1.5 and Vector2(p.x - to.x, p.z - to.z).length() < SHIES): return
	at = -1; var was := MillGarden.piece(x); x = wrapf(x + way * WALKS * dt / ROUND, 0.0, TAU); var now := MillGarden.piece(x)
	if now != was: at = now; _stops = TENDS


## It keeps on at what it has seen done: once there is any ice at the foot of the bed it brings more, while others sleep. What left the hold.
func _brings(s: MillSim, dt: float) -> float:
	var g := s.garden; if not home or not s.sleep.asleep or s.voyage.here != MillVoyage.OUTER or s.voyage.going() or s.intake.pull(s) <= 0.0 or g.wet <= 0.0 or g.wet >= MillGarden.NEEDS: return 0.0
	_load += dt / BRINGS; if _load < 1.0: return 0.0
	_load -= 1.0; var from := s.kettle.ice.faces[MillKettle.PLATES]; var hold := s.kettle.ice.faces[MillKettle.HOLD]; var some := minf(minf(MillFloe.KG, from.ice + hold.ice), MillGarden.NEEDS - g.wet); if some < 1.0: return 0.0
	var off := minf(from.ice, some); from.ice -= off; g.wet = minf(MillGarden.NEEDS, g.wet + some); s.sleep.carried += 1; return some - off


## So many blocks' worth of work with nobody looking.
func _nights(f: MillFloe, much: float) -> float:
	var got := 0.0
	while much > 1.0e-6 and f.left() > 0:
		var n := f.nearest(Vector3(x, 1.0, WAITS.z)); var some := minf(much, 1.0 - f.done(n).x + 1.0e-6); much -= some; got += _takes(f, n, some)
	return got


func _takes(f: MillFloe, n: int, much: float) -> float:
	var had := f.weighs(); f._wears(n, Vector2(much, 0.0)); return had - f.weighs()


## What is right in front of it, two across and three up, that it can get at.
func _ahead(f: MillFloe) -> int:
	var cx := floori((x + way * (NEAR + 0.05) - MillFloe.FROM.x) / MillFloe.SIZE)
	for j: int in [2, 1, 0]: for l: int in [1, 2]: var c := Vector3i(cx, j, l); if f.has(c) and f.bare(MillFloe.number(c)): return MillFloe.number(c)
	return -1
## Is there a way down the middle, so that what is left is only along the sides?
func _clear(f: MillFloe) -> bool:
	for i in MillFloe.MANY.x: for j in 3: for l: int in [1, 2]: if f.has(Vector3i(i, j, l)): return false
	return true


func save() -> Dictionary: return {"free": free, "x": snappedf(x, 0.01), "way": int(way), "at": at, "home": home}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("free") is bool and MillSim._num(d.get("x")) and MillSim._num(d.get("way")) and MillSim._num(d.get("at")) and d.get("home", false) is bool
func restore(d: Dictionary) -> void: free = d.free; home = free and d.get("home", false); x = clampf(d.x, 0.0, TAU) if home else clampf(d.x, ENDS.x, ENDS.y); way = -1.0 if d.way < 0 else 1.0; at = clampi(int(d.at), -1, MillFloe.MANY.x * MillFloe.MANY.y * MillFloe.MANY.z - 1)
