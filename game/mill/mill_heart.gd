class_name MillHeart
extends RefCounted
## The cold pot from Long Tom, stood by the ship's mouth where there is no air to spoil a melt. It takes steel whole that no grinder could,
## and casts it again in lengths to build with. Three thousand kilowatts, so it is only any use to a ship whose fire burns. Rules only.
##
## Steel takes 1.4 MJ a kilogram to bring from cold to well melted, and of what the coil is given four tenths reaches the metal (pots like
## it manage 26 to 53 in a hundred): the rest goes into the copper and is carried off. That is 1.17 seconds a kilogram.

const ID := "heart"
const DRAWS := 3000.0
const SECONDS := 1.17
## Where it stands, how high the middle of the pot is over the deck, the plate that things are laid on for it, and the bed it casts in.
const AT := Vector3(26.6, 0, 57.4)
const MIDDLE := 1.36
const PLATE := Vector3(26.6, 0, 54.9)
const LAID := AABB(PLATE + Vector3(-1.35, -0.2, -0.95), Vector3(2.7, 1.9, 1.9))
const BED := Vector3(26.6, 0.64, 61.3)
## Where the middle of a thing is while it is still in the bed.
const LIES := AABB(Vector3(26.15, 0.2, 60.1), Vector3(0.9, 0.9, 2.4))
## What it can cast, and how long. No longer than its bed.
const CASTS := {"beam": 4.0, "girder": 3.0, "tube": 4.0, "stave": 2.4}
const ABOUT := {"beam": "Carries a floor, or a door that wants to close.", "girder": "Carries anything there is aboard.", "tube": "Light. Props and braces.", "stave": "Closes a gap."}
## Kilograms of a melt that come to one of what the stores count.
const WORTH := 12.0
## Seconds for the ship to lift a thing from the plate into the pot, and the most that lies there waiting to be melted.
const LIFTS := 3.2
const HOLDS := 4000.0

## The length being cast, and the kilograms of it that are still to be melted.
var casting := ""
var left := 0.0
## What has been thrown in and is not melted yet: kilograms, and what the stores will have for it.
var melts := 0.0
var owes := {}
## What is on its way from the plate: [item, how far 0 to 1], or nothing. And whence.
var lifts: Array = []
## What somebody has hold of, for whoever knows to say: it is not taken out of their hands.
var hands: Array[int] = []
## There is enough behind it to melt with. Asked once a step, and not while the power is being shared out. It goes with the rest to a
## second droid, who works nothing out alone.
var strong := false


static func weighs(shape: String) -> float: return CASTS[shape] * MillSteel.SHAPES[shape][0]
static func costs(shape: String) -> int: return ceili(weighs(shape) / WORTH)
## Is it aboard, and in its ring?
func here(s: MillSim) -> bool: return s.pot.where == MillPot.HOME
func busy() -> bool: return casting != "" or melts > 0.0
func draws(s: MillSim) -> float: return DRAWS if strong and here(s) and busy() else 0.0
func hot(s: MillSim) -> float: return s.power.full(ID) if draws(s) > 0.0 else 0.0


## Why it cannot be used now, or "".
func wants(s: MillSim) -> String:
	if not here(s): return "A ring with nothing in it. It was made for a cold pot."
	if not s.live(ID): return "No power here."
	if not strong: return "It asks for three thousand kilowatts. Only the fire gives that."
	return ""


func cast(s: MillSim, shape: String) -> String:
	var no := wants(s); if no != "": return no
	if casting != "": return "It is still pouring the last."
	if in_bed(s) >= 0: return "The last one is still in the bed."
	if s.store.metal < costs(shape): return "Not enough metal."
	s.store.metal -= costs(shape); casting = shape; left = weighs(shape); s._say("casts"); s._solve(); return ""


## A length that nobody has taken out of the bed yet.
func in_bed(s: MillSim) -> int:
	for n: int in s.items: if s.items[n].has("steel") and s.items[n].where == "world" and LIES.has_point(s.items[n].at): return n
	return -1


## Would it have this, lying where it lies? Nothing under pressure, nothing that still works, and nothing that is fast to something.
func eats(s: MillSim, n: int) -> bool:
	var i: Dictionary = s.items[n]; if i.where != "world" or not LAID.has_point(i.at) or i.kind in MillMap.WHOLE or s.uncuttable(n) not in ["", "That is as good as metal gets. The ship would take it whole."]: return false
	return not i.has("steel") or (i.steel.pins as Array).is_empty()


func step(s: MillSim, dt: float) -> void:
	var had := strong; strong = s.net_of(ID).supply >= DRAWS; if had != strong and busy(): s._solve()
	if not lifts.is_empty():
		lifts[1] += dt / LIFTS; if lifts[1] >= 1.0: _swallows(s, lifts[0])
	elif wants(s) == "" and melts < HOLDS:
		for n: int in s.items: if eats(s, n) and n not in hands: lifts = [n, 0.0, s.items[n].at]; s.items[n].where = ID; s._say("lifts", {"item": n}); break
	if not busy() or draws(s) <= 0.0: return
	var kg := dt * s.power.full(ID) / SECONDS
	if casting != "":
		left -= kg; if left > 0.0: return
		var shape := casting; casting = ""; left = 0.0; var new := MillSteel.part(shape, CASTS[shape]); new.ours = true; var one := MillSteel.whole([new]); var n := s.add_steel(one, BED, Quaternion(Vector3.UP, PI * 0.5)); s.flags.cast = true; s._say("poured", {"item": n}); s._solve(); return
	melts -= kg
	if melts <= 0.0: melts = 0.0; for m: String in owes: s.store[m] += owes[m]
	if melts <= 0.0: s._say("melted", {"got": owes}); owes = {}; s._solve()


func _swallows(s: MillSim, n: int) -> void:
	lifts = []; if not s.items.has(n): return
	var got := s.gets(n); melts += s.weight(n); for m: String in got: owes[m] = owes.get(m, 0) + got[m]
	s.items[n].where = "gone"; s._say("sinks_in", {"item": n}); s._solve()


## Where a thing is on its way in: up off the plate, over, and down into the mouth of it.
static func on_way(from: Vector3, t: float) -> Vector3:
	var over := AT + Vector3(0, MIDDLE + 2.1, 0); var into := AT + Vector3(0, MIDDLE - 0.2, 0)
	return from.lerp(Vector3(from.x, over.y, from.z), smoothstep(0.0, 0.4, t)).lerp(over, smoothstep(0.25, 0.72, t)).lerp(into, smoothstep(0.72, 1.0, t))


# --- saving ------------------------------------------------------------------------------------

func save() -> Dictionary: return {"strong": strong, "casting": casting, "left": left, "melts": melts, "owes": owes.duplicate(), "lifts": [] if lifts.is_empty() else [lifts[0], lifts[1], [lifts[2].x, lifts[2].y, lifts[2].z]]}


## Does this part of a save make sense, given the things in it? Nothing in it is trusted.
static func sound(d: Variant, things: Dictionary) -> bool:
	if not d is Dictionary or not d.get("strong") is bool or not d.get("casting") is String or not (d.casting == "" or CASTS.has(d.casting)) or not MillSim._num(d.get("left")) or not MillSim._num(d.get("melts")) or not d.get("owes") is Dictionary or not d.get("lifts") is Array: return false
	for m: Variant in d.owes: if not m is String or m not in MillMap.MATERIALS or not MillSim._num(d.owes[m]): return false
	var going := things.values().filter(func(i: Dictionary) -> bool: return i.where == ID).size(); if d.lifts.is_empty(): return going == 0
	if going != 1: return false
	return d.lifts.size() == 3 and MillSim._num(d.lifts[0]) and things.has(int(d.lifts[0])) and things[int(d.lifts[0])].where == ID and MillSim._num(d.lifts[1]) and d.lifts[2] is Array and d.lifts[2].size() == 3 and d.lifts[2].all(MillSim._num)


func restore(d: Dictionary) -> void:
	strong = d.strong; casting = d.casting; left = clampf(d.left, 0.0, weighs(casting)) if casting != "" else 0.0; melts = clampf(d.melts, 0.0, HOLDS * 2.0); owes = {}
	for m: String in d.owes: owes[m] = clampi(int(d.owes[m]), 0, 999)
	lifts = [] if d.lifts.is_empty() else [int(d.lifts[0]), clampf(d.lifts[1], 0.0, 1.0), Vector3(d.lifts[2][0], d.lifts[2][1], d.lifts[2][2]).limit_length(200.0)]
