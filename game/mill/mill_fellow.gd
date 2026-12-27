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
const WAITS := Vector3(48.85, 0, -15.0)
enum {HELD, SCRAPES, CARRYING, DONE}

var free := false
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
	return DONE if s.kettle.floe.left() == 0 else CARRYING if s.sleep.asleep else SCRAPES
## Where it stands, from her sill, and the yaw it faces with. A droid looks along its -z.
func stands(s: MillSim) -> Vector3:
	match does(s):
		DONE: return WAITS
		CARRYING: return CARRIES
	return Vector3(x, 0, MillAft.PLANT.get_center().z)
func faces(s: MillSim) -> float:
	match does(s):
		DONE: return PI * 0.5
		CARRYING: return -PI * 0.5
	return PI * 0.5 if way < 0.0 else -PI * 0.5


## So long by the ship's clock, hurried or not. How many kilograms it took off and carried away.
func step(s: MillSim, dt: float, hurry: float) -> float:
	var f := s.kettle.floe
	if not free:
		if round_it(f) > LETS: return 0.0
		free = true; s._say("thaws")
	if f.left() == 0: at = -1; return 0.0
	if s.sleep.asleep: return _nights(f, dt / SLOW)
	at = _ahead(f)
	if at < 0 and _clear(f): at = f.nearest(Vector3(x, 1.0, WAITS.z)); x = move_toward(x, clampf(MillFloe.middle(at).x - way * NEAR, ENDS.x, ENDS.y), WALKS * dt)
	elif at < 0:
		var to := x + way * WALKS * dt; if to < ENDS.x or to > ENDS.y: way = -way
		x = clampf(to, ENDS.x, ENDS.y)
	return _takes(f, at, dt * hurry / SLOW) if at >= 0 else 0.0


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


func save() -> Dictionary: return {"free": free, "x": snappedf(x, 0.01), "way": int(way), "at": at}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("free") is bool and MillSim._num(d.get("x")) and MillSim._num(d.get("way")) and MillSim._num(d.get("at"))
func restore(d: Dictionary) -> void: free = d.free; x = clampf(d.x, ENDS.x, ENDS.y); way = -1.0 if d.way < 0 else 1.0; at = clampi(int(d.at), -1, MillFloe.MANY.x * MillFloe.MANY.y * MillFloe.MANY.z - 1)
