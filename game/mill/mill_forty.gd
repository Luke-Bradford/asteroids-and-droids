class_name MillForty
extends RefCounted
## The people behind the welded door: what they must see before they open it, how they are woken, and how they go. Rules only.

const MANY := 40
## Where the door stands.
const DOOR := Vector3(0, 0, 158)
## What comes back when the Sitter has knocked, step by step.
enum {KNOCKS_ONCE, THREE, LOWER, SLIP, OPENS}
## How long it has to have stood at the door; and seconds the torch takes round the weld, and the leaves to open.
const STANDS := 86400.0
const WELDS := 40.0
const SWINGS := 6.0
## The first waking, with somebody there for all of it; and in how long those who are up have each woken one more.
const WAKING := 18.0 * 3600.0
const DOUBLES := 86400.0
## How they go: they are here, they go to the boat, the boat waits, it is under way, they are gone.
enum {HERE, BOARDS, WAITS, GOES, GONE}
## Seconds the boat takes to haul herself in on her line, and her cloth to be run out to the lock; and all of them to go through it.
const COMES := 45.0
const CLOTH := 6.0
const CROSSES := 72.0
## How far along she lies off again, once they are in her.
const OFF := 0.93
const SAILS := 45.0
const WIDENS := 50.0
const HOLDS := 60.0
const DRAWS_IN := 40.0
## Days until the first stone comes back through, and from one to the next; and how many names there are on each.
const FIRST := 3.0 * 86400.0
const EVERY := 4.0 * 86400.0
const NAMES := 5

var trust := KNOCKS_ONCE
## Seconds the Sitter has stood at the door.
var stood := 0.0
var weld := 0.0
var open := 0.0
## How many are up. One always was.
var up := 1
var sat := 0.0
var grows := 0.0
var phase := HERE
var since := 0.0
## How far she has come in, how far her cloth is out, and for how many seconds people have gone through it.
var berth := 0.0
var cloth := 0.0
var crossed := 0.0
## How far open the way is, from a fist to wide enough for a boat.
var wide := 0.0
var stones := 0


func opened() -> bool: return open >= 1.0
## Is there somebody to be sat with?
func waits() -> bool: return opened() and up == 1 and phase == HERE
func aboard() -> int: return up if opened() and phase == HERE else 0


## Whoever has the day has heard it knock, and looks out. At most one step at a time, and never back.
func looks(s: MillSim) -> void:
	if trust >= OPENS: return
	var so := false
	match trust:
		KNOCKS_ONCE: so = s.working("commons")
		THREE: so = s.story.hushed(s)
		LOWER: so = stood >= STANDS
	if so: trust += 1
	s._say("heard", {"step": trust})


## They have asked for the one thing they cannot see from in there. Somebody has to bring it to the hole and hold it there a moment.
const EYE := Vector3(0, 1.45, -0.5)
const SEES := 1.7
const LOOKS := 1.6
var _shown := 0.0
static func shown(s: MillSim) -> bool: return s.items.values().any(func(i: Dictionary) -> bool: return i.kind in MillGarden.SORTS and i.where == "world" and (i.at as Vector3).distance_to(DOOR + EYE) < SEES)
func _asks(s: MillSim, dt: float) -> void: _shown = _shown + dt if shown(s) else 0.0; if _shown >= LOOKS: trust = OPENS; s._say("heard", {"step": trust})


func step(s: MillSim, dt: float) -> void:
	if trust == SLIP: _asks(s, dt)
	if s.parasol.nurse.what >= MillNurse.KNOCKS: stood += dt
	if trust == OPENS and open < 1.0:
		if weld < 1.0: weld = minf(1.0, weld + dt / WELDS)
		else:
			open = minf(1.0, open + dt / SWINGS); if opened(): s.flags.forty = true; s._say("unwelded")
	if waits() and s.sleep.sitting():
		sat += dt; if sat >= WAKING: up = 2; grows = 0.0; s._say("roused", {"up": up})
	elif opened() and up >= 2 and up < MANY and phase == HERE:
		grows += dt; var was := up
		while grows >= DOUBLES and up < MANY: grows -= DOUBLES; up = mini(MANY, up * 2)
		if up != was: s._say("roused", {"up": up})
	_going(s, dt)


## Everything there has to be before they go, but for what the ship gives.
func ready(s: MillSim) -> bool: return up == MANY and not s.gate.ring.strap and s.voyage.here == MillVoyage.LAST and not s.voyage.going() and s.fire.lit and s.tender.alive(s)
## Does she lie where she always lay, with her line slack?
func moored() -> bool: return berth <= 0.0 and phase < GOES
## Is nobody in her, on her line, or where she will lie?
static func clear(s: MillSim) -> bool: return s.about.all(func(p: Vector3) -> bool: var t := MillTender.nearest(p); return not MillTender.INSIDE.grow(0.6).has_point(p - MillTender.AT) and not MillTender.BERTH.has_point(p) and (t < 5.0 or p.distance_to(MillTender.line(t)) > 1.8))


func _to(now: int) -> void: phase = now; since = 0.0


## The boat, and what is run out from her. `led`: the lock is another ship's business.
func _boat(s: MillSim, dt: float, led: bool) -> void:
	if phase == GONE: berth = 0.0; cloth = 0.0; crossed = 0.0; s.lock.cloth = 0.0; return
	var comes := phase == BOARDS or phase == HERE and crossed > 0.0; var to := 1.0 if comes else OFF if phase in [WAITS, GOES] else 0.0
	if comes and berth >= 1.0:
		# They wind the lock to themselves first, and there is air behind it by then.
		if not led and s.lock.wound < 1.0 and not s.lock.blocked[0]: s.lock.wound = move_toward(s.lock.wound, 1.0, dt * 2.0 / MillLock.TAKES)
		if cloth < 1.0:
			if s.lock.wound > -MillLock.SHUT and (led or clear(s)): cloth = minf(1.0, cloth + dt / CLOTH)
		elif s.lock.wound >= 1.0: crossed = clampf(crossed + (dt if phase == BOARDS else -dt), 0.0, CROSSES)
	elif cloth > 0.0: cloth = maxf(0.0, cloth - dt / CLOTH)
	elif berth < to:
		if led or clear(s): berth = minf(to, berth + dt / COMES)
	else: berth = maxf(to, berth - dt / COMES)
	s.lock.cloth = cloth


func _going(s: MillSim, dt: float) -> void:
	_boat(s, dt, false); since += dt; var feeds: bool = phase == WAITS and s.gate.ring.fed() and s.fire.lit or phase == GOES
	if phase != GOES or since > HOLDS: wide = minf(1.0, wide + dt / WIDENS) if feeds and phase != GOES else maxf(0.0, wide - dt / DRAWS_IN)
	match phase:
		HERE: if ready(s): _to(BOARDS); s._say("boards")
		BOARDS:
			if not ready(s): _to(HERE); s._say("think_again")
			elif crossed >= CROSSES: _to(WAITS); s._say("in_boat")
		WAITS:
			if not ready(s): _to(HERE); s._say("think_again")
			elif wide >= 1.0 and cloth <= 0.0 and berth <= OFF: s.items[s.in_place(MillTender.seat("dray"))].where = "gone"; _to(GOES); s._say("cast_off")
		GOES: if wide <= 0.0: up = 0; _to(GONE); s.flags.gone = true; s._say("went")
		GONE:
			if s.flags.has("gone") and since >= FIRST + EVERY * stones: stones += 1; s._say("came_back", {"n": stones})


## Between two words from the ship whose rules these are.
func drift(s: MillSim, dt: float) -> void:
	since += dt; _boat(s, dt, true)
	if trust == OPENS and open < 1.0:
		if weld < 1.0: weld = minf(1.0, weld + dt / WELDS)
		else: open = minf(0.999, open + dt / SWINGS)
	if phase == GOES and since > HOLDS: wide = maxf(0.001, wide - dt / DRAWS_IN)


## How far the boat is on its way into the ring, 0 to 1, and whether it has come out over there.
func sails() -> float: return clampf(since / SAILS, 0.0, 1.0) if phase == GOES else float(phase == GONE)
func across() -> bool: return phase == GOES and since > SAILS + MillSleeve.LATE


const KEPT: Array[String] = ["stood", "weld", "open", "sat", "grows", "since", "wide", "berth", "cloth", "crossed"]
func save() -> Dictionary:
	var d := {"trust": trust, "up": up, "phase": phase, "stones": stones}; for k in KEPT: d[k] = get(k)
	return d
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary: return false
	for q: Array in [["trust", OPENS], ["up", MANY], ["phase", GONE], ["stones", 100000]]: if not MillSim._num(d.get(q[0])) or d[q[0]] != floorf(d[q[0]]) or d[q[0]] < 0 or d[q[0]] > q[1]: return false
	for k in KEPT: if not MillSim._num(d.get(k)) or d[k] < 0.0 or d[k] > (1.0 if k in ["weld", "open", "wide", "berth", "cloth"] else 1.0e12): return false
	return true
func restore(d: Dictionary) -> void: trust = int(d.trust); up = int(d.up); phase = int(d.phase); stones = int(d.stones); for k in KEPT: set(k, float(d[k]))
