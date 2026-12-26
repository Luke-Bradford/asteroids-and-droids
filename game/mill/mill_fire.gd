class_name MillFire
extends RefCounted
## The long fire: the plant that ran the ship and pushed her, one straight bottle of magnets under the crew's quarters. What has to be so
## before it can be lit, how cold each hoop is, and what is left in the vessel. Rules only; MillGallery shows it.

## The middle of the gallery's floor, all of the room, and how the hoops stand along it.
const AT := Vector3(0.2, -9.0, 190.0)
const ROOM := AABB(Vector3(-5.9, -9.8, 153.4), Vector3(15.2, 8.6, 69.8))
const HOOPS := 11
const EVERY := 5.0
## The hoop whose lead burnt through, and the one whose cold line was cut. Each is a machine too, for the part it wants.
const BURNT := 3
const SPLIT := 7
const MENDS := {BURNT: "lead", SPLIT: "coldline"}
## Of MillLock.WHEELS: the first that is one of these, and what the two of them wind: the cover on the vessel, and the way out to the dark.
const FIRST := 10
const COVER := 7
const VENT := 8
const HEAVES := 8.0
const OPENS := 6.0
## Seconds for the door to roll back once there is power for it, and for the vessel to empty itself into space.
const ROLLS := 7.0
const EMPTIES := 45.0
## Seconds to bring a hoop down to where it works, and in which a cold one gives half of that up again with nothing cooling it.
const CHILLS := 1.6 * 86400.0
const WARMS := 5.0 * 86400.0
## With air in the vessel the cold runs away through it as fast as it is brought: they come down this far and no farther.
const AIRED := 0.3
const COLD := 0.999
## Warmer than this while it burns, a hoop lets go of it.
const WEAK := 0.9
## Megajoules to light it with every hoop in the string, and how many more for each that is out of it.
const SHOVE := 7000.0
const MORE := 1500.0
const LEAST := 9
## From the foot of a hoop: what the link that passes it by turns on, and where a hand goes on that.
const HINGE := Vector3(2.667, 1.873, 0)
const GRIP := Vector3(2.90, 2.20, 0)
## kW it gives once it burns.
const GIVES := 4000.0

var door := 0.0
var cover := 0.0
var vent := 0.0
## How much air is left in the vessel, and how cold each hoop is, 0 to 1.
var air := 1.0
var cold: Array[float] = []
## Which hoops have been taken out of the string.
var out: Array[bool] = []
var lit := false
var _was_cold := false


func _init() -> void:
	for k in HOOPS: cold.append(0.0); out.append(false)


static func within(p: Vector3) -> bool: return ROOM.has_point(p)
static func hoop(k: int) -> Vector3: return AT + Vector3(0, 0, (k - (HOOPS - 1) / 2) * EVERY)
static func grip(k: int) -> Vector3: return hoop(k) + GRIP
func short() -> int: return out.count(true)
func shove() -> float: return SHOVE + MORE * short()
func empty() -> bool: return air < 0.001
## Has this hoop everything it needs, whatever its warmth?
func whole(s: MillSim, k: int) -> bool: return not MENDS.has(k) or s.fitted.get(MENDS[k], false)
## Is anything reaching it that would cool it? The burnt one has its cold still; it is the other that was cut off.
func fed(s: MillSim, k: int) -> bool: return s.power.knows("chill") and s.working("chill") and (k != SPLIT or whole(s, k))
func ready_hoops() -> bool: return range(HOOPS).all(func(k: int) -> bool: return out[k] or cold[k] >= COLD)
## Seconds until every hoop in the string is cold, or INF if that will not come.
func eta(s: MillSim) -> float:
	if ready_hoops(): return 0.0
	if not empty() or range(HOOPS).any(func(k: int) -> bool: return not out[k] and cold[k] < COLD and not fed(s, k)): return INF
	return range(HOOPS).reduce(func(most: float, k: int) -> float: return maxf(most, 0.0 if out[k] else (1.0 - cold[k]) * CHILLS), 0.0) / maxf(0.05, s.pace("chill"))


## Take a hoop out of the string, or put it back. Its neighbours reach across the gap, at a price.
func link(s: MillSim, k: int) -> String:
	if k < 0 or k >= HOOPS: return "Nothing there."
	if lit: return "Not while it burns."
	if not out[k] and short() >= HOOPS - LEAST: return "Two out is all the bottle will stand."
	out[k] = not out[k]; s._say("link", {"which": k, "out": out[k]}); return ""


## Why one of the two hand wheels will not turn, or nothing.
func why(_s: MillSim, what: int) -> String:
	if what == COVER: return "It is shut." if cover >= 1.0 else ""
	if vent >= 1.0: return "It is open to the dark."
	return "The vessel stands open. All the air down here would go with it." if cover < 1.0 else ""


func wind(s: MillSim, what: int, dt: float) -> String:
	var no := why(s, what); if no != "": return no
	if what == COVER:
		cover = minf(1.0, cover + dt / HEAVES)
		if cover >= 1.0: s._say("covered")
	else:
		vent = minf(1.0, vent + dt / OPENS)
		if vent >= 1.0: s._say("vented")
	return ""


## Everything that stands between here and a fire, in the order it is best met.
func faults(s: MillSim) -> Array[String]:
	var no: Array[String] = []
	if lit: no.append("It is burning."); return no
	if cover < 1.0: no.append("The vessel stands open.")
	elif not empty(): no.append("There is air in the vessel.")
	for k in HOOPS:
		if out[k]: continue
		if k == BURNT and not whole(s, k): no.append("Hoop %d breaks the string. Its lead is burnt through." % (k + 1))
		elif k == SPLIT and not whole(s, k): no.append("Hoop %d is warm. Nothing reaches it." % (k + 1))
	if no.is_empty() and not ready_hoops(): no.append("The hoops are not cold." if s.working("chill") else "The hoops are warm.")
	if not s.wheels.joined(s): no.append("The wheels are not on the bus.")
	elif s.wheels.kilojoules() < shove() * 1000.0: no.append("It wants %d megajoules at once. The wheels hold %d." % [roundi(shove()), floori(s.wheels.kilojoules() / 1000.0)])
	return no


## Is it only the wheels that are not ready?
func wants_only(s: MillSim) -> bool: return faults(s).size() == 1 and (not s.wheels.joined(s) or s.wheels.kilojoules() < shove() * 1000.0)


## Give it everything the wheels have. Why not, or nothing.
func strike(s: MillSim) -> String:
	var no := faults(s); if not no.is_empty(): return no[0]
	var left := s.wheels.kilojoules() - shove() * 1000.0; var share := left / s.wheels.kilojoules()
	for k in 3: s.wheels.held[k] *= share
	lit = true; s.flags.lit = true; s._say("struck"); s.power.solve(s); return ""


func step(s: MillSim, dt: float) -> void:
	if door < 1.0 and (door > 0.0 or s.power.knows("post6") and s.live("post6")):
		if door == 0.0: s._say("rolls")
		door = minf(1.0, door + dt / ROLLS)
	if vent >= 1.0 and air > 0.0:
		air = maxf(0.0, air - dt / EMPTIES)
		if air <= 0.0: s._say("empty")
	var pace := s.pace("chill")
	for k in HOOPS:
		if fed(s, k):
			var most := 1.0 if empty() else AIRED
			cold[k] = minf(most, cold[k] + dt * pace / CHILLS) if cold[k] <= most else most + (cold[k] - most) * pow(0.5, dt / WARMS)
		elif cold[k] > 0.0: cold[k] *= pow(0.5, dt / WARMS); cold[k] = 0.0 if cold[k] < 0.0001 else cold[k]
	if lit and range(HOOPS).any(func(k: int) -> bool: return not out[k] and cold[k] < WEAK): lit = false; s._say("died"); s.power.solve(s)
	var now := ready_hoops(); if now and not _was_cold: s._say("cold")
	_was_cold = now


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"door": door, "cover": cover, "vent": vent, "air": air, "cold": cold, "out": out, "lit": lit}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	return d is Dictionary and ["door", "cover", "vent", "air"].all(func(k: String) -> bool: return MillSim._num(d.get(k))) and d.get("lit") is bool \
		and d.get("cold") is Array and d.cold.size() == HOOPS and d.cold.all(MillSim._num) and d.get("out") is Array and d.out.size() == HOOPS and d.out.all(func(o: Variant) -> bool: return o is bool) and d.out.count(true) <= HOOPS - LEAST


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	door = clampf(d.door, 0.0, 1.0); cover = clampf(d.cover, 0.0, 1.0); vent = clampf(d.vent, 0.0, 1.0); air = clampf(d.air, 0.0, 1.0); lit = d.lit
	for k in HOOPS: cold[k] = clampf(d.cold[k], 0.0, 1.0); out[k] = d.out[k]
	_was_cold = ready_hoops()
