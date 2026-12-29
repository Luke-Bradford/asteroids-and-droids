class_name MillForty
extends RefCounted
## The people behind the welded door: what they must see before they open it, how they are woken, and how they go. Rules only.

const MANY := 40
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
const TO_BOAT := 60.0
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
		SLIP: so = s.garden.ripe() > 0
	if so: trust += 1
	s._say("heard", {"step": trust})


func step(s: MillSim, dt: float) -> void:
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
func ready(s: MillSim) -> bool: return up == MANY and not s.gate.ring.strap and s.voyage.here == MillVoyage.LAST and not s.voyage.going() and s.fire.lit


func _to(now: int) -> void: phase = now; since = 0.0


func _going(s: MillSim, dt: float) -> void:
	since += dt; var feeds: bool = phase == WAITS and s.gate.ring.fed() and s.fire.lit or phase == GOES
	if phase != GOES or since > HOLDS: wide = minf(1.0, wide + dt / WIDENS) if feeds and phase != GOES else maxf(0.0, wide - dt / DRAWS_IN)
	match phase:
		HERE: if ready(s): _to(BOARDS); s._say("boards")
		BOARDS:
			if not ready(s): _to(HERE); s._say("think_again")
			elif since >= TO_BOAT: _to(WAITS); s._say("in_boat")
		WAITS:
			if not ready(s): _to(HERE); s._say("think_again")
			elif wide >= 1.0: _to(GOES); s._say("cast_off")
		GOES: if wide <= 0.0: up = 0; _to(GONE); s.flags.gone = true; s._say("went")
		GONE:
			if s.flags.has("gone") and since >= FIRST + EVERY * stones: stones += 1; s._say("came_back", {"n": stones})


## Between two words from the ship whose rules these are.
func drift(dt: float) -> void:
	since += dt
	if trust == OPENS and open < 1.0:
		if weld < 1.0: weld = minf(1.0, weld + dt / WELDS)
		else: open = minf(0.999, open + dt / SWINGS)
	if phase == GOES and since > HOLDS: wide = maxf(0.001, wide - dt / DRAWS_IN)


## How far the boat is on its way into the ring, 0 to 1, and whether it has come out over there.
func sails() -> float: return clampf(since / SAILS, 0.0, 1.0) if phase == GOES else float(phase == GONE)
func across() -> bool: return phase == GOES and since > SAILS + MillSleeve.LATE


const KEPT: Array[String] = ["stood", "weld", "open", "sat", "grows", "since", "wide"]
func save() -> Dictionary:
	var d := {"trust": trust, "up": up, "phase": phase, "stones": stones}; for k in KEPT: d[k] = get(k)
	return d
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary: return false
	for q: Array in [["trust", OPENS], ["up", MANY], ["phase", GONE], ["stones", 100000]]: if not MillSim._num(d.get(q[0])) or d[q[0]] != floorf(d[q[0]]) or d[q[0]] < 0 or d[q[0]] > q[1]: return false
	for k in KEPT: if not MillSim._num(d.get(k)) or d[k] < 0.0 or d[k] > (1.0 if k in ["weld", "open", "wide"] else 1.0e12): return false
	return true
func restore(d: Dictionary) -> void: trust = int(d.trust); up = int(d.up); phase = int(d.phase); stones = int(d.stones); for k in KEPT: set(k, float(d[k]))
