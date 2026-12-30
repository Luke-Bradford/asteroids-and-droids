class_name MillVoyage
extends RefCounted
## Going somewhere: where the ship lies, where she is bound, and how far along she is. What pushes her is the long fire, let straight out of
## its aft end, and no more than a ten-thousandth of what a thing weighs on Earth: at first nobody would know, and it goes on for a week.
## No pictures. See docs/superpowers/specs/2026-12-26-the-yards.md.

const PLACES: Array[String] = ["shoal", "yards", "cold", "bright", "gate"]
const NAMES := {"shoal": "The Shoal", "yards": "The Yards", "cold": "The Cold", "bright": "The Bright", "gate": "The Gate"}
## What has to be aboard before anybody knows of a place at all: the board from Long Tom says where its boats went, and
## with the bed at home green the ship thinks she could stand to go and look at a light that comes and goes.
const KNOWN := {"cold": "board", "bright": "m_green", "gate": "nurse"}
## From one to the next, in metres and days. Half the way she gains, then turns round, and half the way she slows.
const FAR := 1.0e8
const DAYS := 7.5
const LONG := DAYS * 86400.0
const GAINS := 4.0 * FAR / (LONG * LONG)
## How far each is from the sun, in what Earth is. The Cold is out where that is small, and the Bright so near that nothing bare can stand in
## it. Pushed no harder, to the one is a year, and from there to the other twenty months.
const OUTER := "cold"
const INNER := "bright"
const LAST := "gate"
const EARTHS := 1.496e11
const SUNWARD := {"shoal": 3.5, "yards": 3.5, "cold": 5.0, "bright": 0.3, "gate": 3.5}
const FAR_OUT := 1.5 * EARTHS
## How wide the ringed planet stands in the sky at each place, from its middle, in radians, and how far off it is where it is widest, in metres.
const PLANET := {"shoal": 0.42, "yards": 0.42, "cold": 0.0, "bright": 0.0, "gate": 0.035}
const PLANET_OFF := 1.5e8
## Beyond this nothing is drawn, nor told apart from what is farther.
const SEEN := 50000.0
## The hand wheel on the aft plug, which of MillLock.WHEELS it is and what that winds, and how long it takes.
const WHEEL := 13
const PLUG := 10
const HEAVES := 9.0
const THERE := "We are there."

var here := "shoal"
var bound := "shoal"
## 0 to 1: how much of the time has gone by, and how far the plug is open.
var gone := 0.0
var plug := 0.0


func going() -> bool: return plug >= 1.0 and here != bound
## Days still to go.
func left() -> float: return (1.0 - gone) * takes() if going() else 0.0
## How far it is from one place to another, and how many days she takes over it.
static func far(a: String, b: String) -> float: return maxf(FAR, absf(SUNWARD[a] - SUNWARD[b]) * EARTHS)
static func days(a: String, b: String) -> float: return 2.0 * sqrt(far(a, b) / GAINS) / 86400.0
func takes() -> float: return days(here, bound)
func _long() -> float: return takes() * 86400.0
## How many metres she has come.
func off() -> float:
	if not going(): return 0.0
	var t := minf(gone, 1.0 - gone) * _long(); var x := 0.5 * GAINS * t * t; return x if gone < 0.5 else far(here, bound) - x


## How far a place lies from where it is when she is there. What she leaves falls away aft. She comes in stern first, so what she makes for
## comes up from there too.
func _away(place: String) -> Vector3:
	if not going(): return Vector3.ZERO if place == here else Vector3(0, 0, SEEN)
	var far := off() if place == here else (far(here, bound) - off() if place == bound else SEEN); return Vector3(0, 0, minf(far, SEEN))
## The ringed planet as it is seen from where she is just now.
func planet() -> float:
	var a: float = PLANET[here]; var b: float = PLANET[bound]; if not going() or a == b: return a
	if a > 0.0 and b > 0.0: return lerpf(a, b, smoothstep(0.0, 1.0, gone))
	return maxf(a, b) / (1.0 + (off() if b == 0.0 else far(here, bound) - off()) / PLANET_OFF)
func rocks() -> Vector3: return _away("shoal")
## The rocks lie where she has left them, and she lies by whichever is where she is.
func tells(b: MillBelt) -> void:
	b.off = rocks(); for k in range(MillBelt.SHOAL, MillBelt.ROCKS.size()): b.aways[MillBelt.ROCKS[k].by] = _away(MillBelt.ROCKS[k].by)
	if not going(): b.settle(here)
func stands() -> Vector3: return _away("yards")
func kettle() -> Vector3: return _away(OUTER)
func parasol() -> Vector3: return _away(INNER)
func ring() -> Vector3: return _away(LAST)


func knows(s: MillSim, place: String) -> bool: return not KNOWN.has(place) or s.flags.has(KNOWN[place]) or s.flags.has(place)
## The next place there is to choose, round and round.
func next(s: MillSim) -> int:
	var k := PLACES.find(bound)
	for n in PLACES.size():
		k = (k + 1) % PLACES.size()
		if knows(s, PLACES[k]): return k
	return 0


## What keeps her where she is, or nothing.
func holds(s: MillSim) -> String:
	if not s.fire.lit: return "The fire is out."
	if here == bound: return "She has nowhere to go."
	if s.forty.phase in [MillForty.BOARDS, MillForty.WAITS, MillForty.GOES] or not s.forty.moored() and s.forty.phase != MillForty.GONE: return "The boat is not away yet."
	if s.belt.going(): return "She is on her way to a rock."
	if s.pot.where == MillPot.FLIES: return "The pot is still out there."
	var no := s.leaves(); if no != "": return no
	if s.intake.cutting(s): return "The lance is cutting."
	return "Something is still on its way in." if not s.intake.hung.is_empty() else ""


## Why the hand wheel on the plug will not turn, or nothing.
func why(s: MillSim) -> String: return MillLock.DONE if going() else holds(s)
func wind(s: MillSim, dt: float) -> String:
	var no := why(s); if no != "": return no
	plug = minf(1.0, plug + dt / HEAVES); if plug < 1.0: return ""
	gone = 0.0; s.picks.part(s); s.flags.sailed = true; s._say("sails"); return ""


## Another place to make for. Why not, or nothing.
func course(s: MillSim, k: int) -> String:
	if k < 0 or k >= PLACES.size() or not knows(s, PLACES[k]): return "There is nothing there."
	if not s.fire.lit: return "The fire is out."
	if going(): return "She is falling that way already."
	if plug > 0.0: plug = 0.0
	bound = PLACES[k]; s._say("course"); return ""


func step(s: MillSim, dt: float) -> void:
	if going() and s.fire.lit:
		gone = minf(1.0, gone + dt / _long())
		if gone >= 1.0: here = bound; plug = 0.0; gone = 0.0; s.flags[here] = true; tells(s.belt); s.picks.come(s); s.intake.fresh(); s.intake.faces(s.belt); s._say("arrived")
	tells(s.belt)


## What goes on by itself on a machine that only follows. That she has come is told of by the other.
func drift(s: MillSim, dt: float) -> void: if going() and s.fire.lit: gone = minf(0.9999, gone + dt / _long()); tells(s.belt)


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"here": here, "bound": bound, "gone": gone, "plug": plug}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("here") is String and d.here in PLACES and d.get("bound") is String and d.bound in PLACES and MillSim._num(d.get("gone")) and MillSim._num(d.get("plug"))


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void: here = d.here; bound = d.bound; gone = clampf(d.gone, 0.0, 1.0); plug = clampf(d.plug, 0.0, 1.0)
