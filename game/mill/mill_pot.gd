class_name MillPot
extends RefCounted
## The heart of the furnace at Long Tom: a cold pot, four tonnes with the last melt frozen in it. What still holds it, the hook it is hung
## on, how far it has been wound, and what becomes of it once it is let go of. All heights are from the still point. Rules only.

## Where it can be: in its seat, lying on the letting door, on the hook, falling, loose at the still point, flying to the ship, gone by her,
## and aboard.
const SEAT := "seat"
const LIES := "lies"
const ROPE := "rope"
const FALLS := "falls"
const LOOSE := "loose"
const FLIES := "flies"
const AWAY := "away"
const HOME := "home"
const PLACES: Array[String] = [SEAT, LIES, ROPE, FALLS, LOOSE, FLIES, AWAY, HOME]

const WEIGHS := 4000.0
## The line it goes up and down by, out from the shaft's own middle, and where the middle of it and its rim are as it stands in its seat.
const OUT := 2.35
const MIDDLE := -121.9
const RIM := -120.9
## How far it can go from its seat, in metres: up to where nothing weighs anything, down to the letting door, and out under that.
const TOP := 120.5
const RESTS := -3.5
const LOW := -13.0
## Where the hook was left hanging over it, and how near it must be to be put on.
const HANGS := 0.8
const NEAR := 0.5
## Three jaws hold it, two of them frozen in what slopped over. Seconds to cut one, and to cut away a bent bar.
const JAWS := 3
const SAWS := 5.0
const SHEARS := 4.0
## Bars that the break bent into the way of whatever comes up: how high each is. Both at chest height over a landing, or the pot itself would hide them.
const BENT: Array[float] = [-76.5, -40.5]
## kW the winch asks for, how much of that gets into the rope, and how fast it goes with nothing to lift, and down on its brake.
const DRAWS := 5.0
const TELLS := 0.85
const FASTEST := 1.2
const BRAKES := 1.0
## The cells on the outside: kW with the sun full on them, and how square to it they must be before the box lets any of it through.
const CELLS := 5.1
const SQUARE := 0.68
## Toward the sun, as seen from outside.
const SUN := Vector3(-0.757, 0.614, -0.225)
## The ship's mouth from the still point, as seen from outside; how near to it a thing must come for the beam to have it.
const MOUTH := MillIntake.GAPE - MillTurn.PLACE
const CATCHES := 34.0
## Seconds of winding to open the letting door, for the beam to fetch what hangs loose, and to go after what went by.
const OPENS := 14.0
const FETCHES := 70.0
const DAY := 86400.0

var where := SEAT
## How far it is from its seat, and the hook likewise. On the hook they go together.
var high := 0.0
var hook := HANGS
var hooked := false
var jaws: Array[float] = [0.0, 0.0, 0.0]
var bent: Array[float] = [0.0, 0.0]
var door := 0.0
## -1 down, 1 up.
var run := 0
## Why the winch let be, or nothing.
var stuck := ""
## Falling: how fast. Flying: from where and which way, as seen from outside, and for how long. Fetched or gone after: seconds still to go.
var fast := 0.0
var fly: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var flown := 0.0
var left := 0.0
## By how much it will pass the ship's mouth.
var miss := 0.0


func at() -> Vector3: return MillTurn.STILL + Vector3(OUT, MIDDLE + high, 0)
func down() -> float: return -(MIDDLE + high)
static func rim(up: float) -> float: return RIM + up
func held(k: int) -> bool: return jaws[k] < 1.0
func fast_held() -> bool: return range(JAWS).any(held)
func gone() -> bool: return where in [FLIES, AWAY, HOME]


static func sunlit(angle: float) -> float: return absf((Basis(Vector3.BACK, -angle) * SUN).x)
static func cells(angle: float) -> float: var k := sunlit(angle); return CELLS * k if k > SQUARE else 0.0
## What the winch asks for just now.
func draws() -> float: return DRAWS if run > 0 else 0.0


## Cut at a jaw for so long. True when it gives.
func saw(s: MillSim, k: int, dt: float) -> bool:
	if k < 0 or k >= JAWS or not held(k): return false
	jaws[k] = minf(1.0, jaws[k] + dt / SAWS); if held(k): return false
	s._say("jaw", {"which": k})
	if not fast_held() and where == SEAT:
		if hooked: where = ROPE
		else: where = FALLS; fast = 0.0; s._say("slips")
	return true


## And at a bent bar in the shaft.
func shear(s: MillSim, k: int, dt: float) -> bool:
	if k < 0 or k >= bent.size() or bent[k] >= 1.0: return false
	bent[k] = minf(1.0, bent[k] + dt / SHEARS); if bent[k] < 1.0: return false
	s._say("bar", {"which": k}); return true


func hang(s: MillSim) -> String:
	if hooked: return "The hook is on."
	if gone() or where == FALLS: return "There is nothing to hang on it."
	if absf(hook - high) > NEAR + (HANGS if where == SEAT else 0.0): return "The hook does not reach."
	hooked = true; hook = high; run = 0; stuck = ""; if where != SEAT: where = ROPE
	s._say("hung", {"on": true}); return ""


func unhook(s: MillSim) -> String:
	if not hooked: return "Nothing hangs on it."
	if where == ROPE and high < TOP: return "Four tonnes hang on it. It will not open."
	hooked = false; if where == ROPE: where = LOOSE; left = FETCHES
	s._say("hung", {"on": false}); return ""


## Up, down, or let be.
func wind(s: MillSim, way: int) -> String:
	stuck = ""; run = clampi(way, -1, 1); if run > 0 and not s.live("winch"): s._say("winch", {"way": run}); return "It waits for power."
	s._say("winch", {"way": run}); return ""


## A while at the wheel of the letting door.
func why() -> String: return "It is open." if door >= 1.0 else ("Four tonnes lie on it." if where == LIES else "")
func open(s: MillSim, dt: float) -> String:
	var no := why(); if no != "": return no
	door = minf(1.0, door + dt / OPENS); if door >= 1.0: s._say("letting")
	return ""


## Off it goes. The hook has a line of its own to be opened by, but only when what it holds hangs clear under the house.
func let_go(s: MillSim) -> String:
	if not hooked or where != ROPE: return "Nothing hangs on it."
	if high > LOW + 0.5: return "It opens only when that hangs clear, under the house."
	hooked = false; _off(s, Vector3.ZERO); return ""


func _off(s: MillSim, going: Vector3) -> void:
	fly = s.turn.outside(at(), going); where = FLIES; flown = 0.0; var way := MOUTH - fly[0]; var t := maxf(0.0, way.dot(fly[1]) / maxf(0.01, fly[1].length_squared())); miss = (way - fly[1] * t).length(); left = maxf(t, 12.0); s._say("thrown", {"miss": miss})


func _aboard(s: MillSim) -> void: where = HOME; left = 0.0; s.flags.pot = true; s._say("pot_home")


func step(s: MillSim, dt: float) -> void:
	match where:
		FALLS:
			fast += s.turn.pull(at()) * MillTurn.FALLS * dt; high -= fast * dt
			if door < 1.0 and high <= RESTS: high = RESTS; where = LIES; s._say("landed")
			elif high <= LOW: high = LOW; _off(s, Vector3(0, -fast, 0))
		FLIES:
			flown += dt; left -= dt
			if left <= 0.0:
				if miss < CATCHES and s.intake.pull(s) > 0.0: _aboard(s)
				else: where = AWAY; left = DAY; s._say("missed")
		AWAY:
			left -= dt; if left <= 0.0: _aboard(s)
		LOOSE:
			if s.intake.pull(s) > 0.0: left -= dt
			if left <= 0.0: _aboard(s)
	if run != 0: _wind(s, dt)


func _wind(s: MillSim, dt: float) -> void:
	var pace := s.pace("winch"); if run > 0 and pace <= 0.0: return
	if hooked and where == SEAT:
		if run > 0: _catch(s, "Something still holds it.")
		return
	var load := hooked and where == ROPE
	if run < 0:
		var least := LOW if door >= 1.0 else RESTS; if not load and where in [SEAT, LIES]: least = high
		hook = maxf(least, hook - (BRAKES if load else FASTEST) * dt); if hook <= least: run = 0; stuck = "The letting door is shut." if load and door < 1.0 else ""
	else:
		var pulls := WEIGHS * maxf(s.turn.pull(at()) * MillTurn.FALLS, 0.02); var was := hook
		hook = minf(TOP, hook + (minf(FASTEST, DRAWS * 1000.0 * TELLS * pace / pulls) if load else FASTEST) * dt); if hook >= TOP: run = 0
		if load:
			for k in BENT.size(): if bent[k] < 1.0 and rim(was) <= BENT[k] and rim(hook) > BENT[k]: hook = BENT[k] - RIM; _catch(s, "It has caught on something."); break
	if load: high = hook


func _catch(s: MillSim, said: String) -> void: run = 0; stuck = said; s._say("snags")


# --- saving ---------------------------------------------------------------------------------------

static func _a(v: Vector3) -> Array: return [v.x, v.y, v.z]
func save() -> Dictionary: return {"where": where, "high": high, "hook": hook, "hooked": hooked, "jaws": jaws.duplicate(), "bent": bent.duplicate(), "door": door, "run": run, "fast": fast, "fly": [_a(fly[0]), _a(fly[1])], "flown": flown, "left": left, "miss": miss}


static func _three(v: Variant) -> bool: return v is Array and v.size() == 3 and v.all(MillSim._num)
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	return d is Dictionary and d.get("where") is String and d.where in PLACES and d.get("hooked") is bool and ["high", "hook", "door", "run", "fast", "flown", "left", "miss"].all(func(k: String) -> bool: return MillSim._num(d.get(k))) and float(d.run) in [-1.0, 0.0, 1.0] \
		and d.get("jaws") is Array and d.jaws.size() == JAWS and d.jaws.all(MillSim._num) and d.get("bent") is Array and d.bent.size() == BENT.size() and d.bent.all(MillSim._num) and d.get("fly") is Array and d.fly.size() == 2 and d.fly.all(_three)


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	where = d.where; high = clampf(d.high, LOW, TOP); hook = clampf(d.hook, LOW, TOP); hooked = d.hooked; door = clampf(d.door, 0.0, 1.0); run = int(d.run); fast = clampf(d.fast, 0.0, 60.0); flown = clampf(d.flown, 0.0, DAY); left = clampf(d.left, 0.0, DAY); miss = clampf(d.miss, 0.0, 1e6)
	for k in JAWS: jaws[k] = clampf(d.jaws[k], 0.0, 1.0)
	for k in BENT.size(): bent[k] = clampf(d.bent[k], 0.0, 1.0)
	for k in 2: fly[k] = Vector3(d.fly[k][0], d.fly[k][1], d.fly[k][2]).limit_length(1e5)
