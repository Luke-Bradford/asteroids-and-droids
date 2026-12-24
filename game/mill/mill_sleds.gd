class_name MillSleds
extends RefCounted
## How finished metal leaves the hall: a rail of permanent magnets in the deck and a slab that hangs over it while it is cold.
## The slab locks to the rail where it was chilled, so it is chilled standing on its feet, square on the rail and a few centimetres up.
## Along the rail nothing holds it, and nothing slows it. The rail wants no power. Rules only; MillRun shows it.

## The run as tools/blender/sled.py draws it: up the aisle, then over to the middle of the door.
const LANE := -6.3
const FROM := 21.0
const BENDS := 80.0
const MEETS := 93.0
const TO := 95.3
## Half a sled and a hand, and how far back from the door one must be for the door to open.
const HALF := 1.42
const ROOM := 4.0
static var TURN := 2.0 * atan2(-LANE, MEETS - BENDS)
static var ROUND := (MEETS - BENDS) / (2.0 * sin(TURN))
static var LENGTH := (BENDS - FROM) + 2.0 * ROUND * TURN + (TO - MEETS)
## Seconds a full one stays cold; what is left of its go when it meets a stop; the most it is let do; what a warm one drags with.
const KEEPS := 240.0
const BACK := 0.22
const FASTEST := 7.0
## The sled itself, in kilograms, by the pieces it is cut into.
const WEIGHS := 248.0
const RUNS := "car2"

## Where on the run the middle of the one that is on it stands, and how fast it goes.
var along := LENGTH - HALF
var speed := 0.0
var cold := {"car1": 0.0, "car2": 0.0}


## A place on the run: x points along it, z to the side it is filled from.
static func on_run(s: float) -> Transform3D:
	var at := Vector3.ZERO; var t := 0.0; var straight := BENDS - FROM; var arc := ROUND * TURN
	if s <= straight: at = Vector3(LANE, 0, FROM + s)
	elif s <= straight + arc: t = (s - straight) / ROUND; at = Vector3(LANE + ROUND * (1.0 - cos(t)), 0, BENDS + ROUND * sin(t))
	elif s <= straight + arc * 2.0: t = TURN - (s - straight - arc) / ROUND; at = Vector3(-ROUND * (1.0 - cos(t)), 0, MEETS - ROUND * sin(t))
	else: at = Vector3(0, 0, MEETS + s - straight - arc * 2.0)
	return Transform3D(Basis(Vector3.UP, t - PI / 2.0), at)


static func whole(sim: MillSim, w: String) -> bool: return range(MillMap.CAR.size()).all(func(k: int) -> bool: return sim.attached(w, k))
## Does it hang clear of the deck?
func rides(sim: MillSim, w: String) -> bool: return w == RUNS and cold[w] > 0.0 and whole(sim, w)
func by_door() -> bool: return along > LENGTH - HALF - ROOM


## Push it along the run with so many newtons, it and its load weighing so much.
func shove(sim: MillSim, w: String, newtons: float, kilos: float, dt: float) -> void: if rides(sim, w): speed = clampf(speed + newtons / maxf(kilos, WEIGHS) * dt, -FASTEST, FASTEST)


## Something stood in the way: it is turned back with little of its go left.
func knock() -> float: var was := absf(speed); speed *= -BACK; return was


func step(sim: MillSim, dt: float) -> void:
	for w: String in cold:
		if cold[w] <= 0.0: continue
		cold[w] = maxf(0.0, cold[w] - dt / KEEPS) if whole(sim, w) else 0.0
		if cold[w] == 0.0: sim._say("settled", {"wreck": w})
	if not rides(sim, RUNS): speed = 0.0; return
	along += speed * dt; var held := clampf(along, HALF, LENGTH - HALF)
	if held == along: return
	along = held; var was := knock()
	if was > 0.05: sim._say("stopped", {"hard": was, "at": on_run(along).origin})
	if was < 0.3: speed = 0.0


func save() -> Dictionary: return {"along": along, "cold": cold}
static func sound(d: Variant) -> bool: return d is Dictionary and MillSim._num(d.get("along")) and d.get("cold") is Dictionary and MillMap.WRECKS.keys().all(func(w: String) -> bool: return MillSim._num(d.cold.get(w)))
func restore(d: Dictionary) -> void: along = clampf(d.along, HALF, LENGTH - HALF); speed = 0.0; for w: String in cold: cold[w] = clampf(d.cold[w], 0.0, 1.0)
