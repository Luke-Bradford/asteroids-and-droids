class_name MillBelt
extends RefCounted
## The rocks the ship lies among, which of them it is at, and how it gets to the next. The ship has engines enough to sidle
## along its own length and no more, so it is the rocks that are seen to go by. No pictures here.
## Everything is in the hall's own space, but for `at`, which is the belt's: across from the hull, up, and along it.

## How far off it stands from the skin of whatever it is cutting, and how high the middle of that lies.
const GAP := 95.0
const HIGH := 12.0
## Metres a second at the most, and never less than so long, in seconds, however near.
const PACE := 8.0
const LEAST := 20.0
## Each rock: what grows its shape, how big it is to its middle, where it lies, how much of its veins are copper and not iron,
## how thick they are, and how much ice there is. 0 to 1, the last three. `lode`, where it is said, is what lays its veins.
const ROCKS: Array[Dictionary] = [
	{"seed": 4101, "lode": 18, "size": 30.0, "at": Vector3(0, 0, 0), "copper": 0.30, "rich": 0.55, "ice": 0.25},
	{"seed": 5203, "size": 26.0, "at": Vector3(28, 34, 246), "copper": 0.10, "rich": 0.90, "ice": 0.0},
	{"seed": 6307, "size": 33.0, "at": Vector3(-14, -30, 530), "copper": 0.45, "rich": 0.30, "ice": 0.95},
	{"seed": 7411, "size": 24.0, "at": Vector3(40, 22, 770), "copper": 0.95, "rich": 0.70, "ice": 0.10},
	{"seed": 8513, "size": 28.0, "at": Vector3(20, -38, -252), "copper": 0.85, "rich": 0.50, "ice": 0.22},
	{"seed": 9601, "size": 22.0, "at": Vector3(-10, 30, -500), "copper": 0.20, "rich": 0.35, "ice": 0.80},
	{"seed": 1709, "size": 34.0, "at": Vector3(34, -8, -770), "copper": 0.50, "rich": 1.0, "ice": 0.40},
]

## Which it is at, and which it is bound for: the same, when it lies still.
var here := 0
var bound := 0
## Where the ship is among them, and how far through its going, 0 to 1.
var ship := berth(0)
var went := 1.0
## How far off all of them are, when the ship has gone somewhere else.
var off := Vector3.ZERO
var _from := berth(0)


## Where the ship must be for a rock to stand off its throat.
static func berth(k: int) -> Vector3: return (ROCKS[k].at as Vector3) - Vector3(MillGround.HULL + GAP + float(ROCKS[k].size), HIGH, MillGround.MOUTH)
## Where the middle of a rock is just now.
func middle(k: int) -> Vector3: return (ROCKS[k].at as Vector3) - ship + off
func going() -> bool: return here != bound
func long() -> float: return maxf(LEAST, _from.distance_to(berth(bound)) / PACE * 1.5)


## Leave this one for another. Why not, or nothing.
func go(k: int) -> String:
	if k < 0 or k >= ROCKS.size() or k == bound: return "It is already there."
	if going(): return "It is under way."
	bound = k; went = 0.0; _from = ship; return ""


## True when it has just come to rest.
func step(dt: float) -> bool:
	if not going(): return false
	went = minf(1.0, went + dt / long()); ship = _from.lerp(berth(bound), smoothstep(0.0, 1.0, went)); if went < 1.0: return false
	here = bound; ship = berth(here); return true


## The nearest rock along a line, and how far to its skin, as near as a ball tells it: {rock, far}, or nothing.
func along(from: Vector3, way: Vector3) -> Dictionary:
	var best := {}; if off.length() > 500.0: return best
	for k in ROCKS.size():
		var m := middle(k) - from; var b := m.dot(way); var r: float = ROCKS[k].size; var off := m.length_squared() - b * b
		if b > 0.0 and off < r * r and (best.is_empty() or b - sqrt(r * r - off) < best.far): best = {"rock": k, "far": b - sqrt(r * r - off)}
	return best


func save() -> Dictionary: return {"here": here, "bound": bound, "went": went}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not MillSim._num(d.get("went")): return false
	for k: String in ["here", "bound"]: if not MillSim._num(d.get(k)) or d[k] != floorf(d[k]) or d[k] < 0 or d[k] >= ROCKS.size(): return false
	return true


func restore(d: Dictionary) -> void:
	here = int(d.here); bound = int(d.bound); went = clampf(d.went, 0.0, 1.0); _from = berth(here); ship = _from
	if going(): ship = _from.lerp(berth(bound), smoothstep(0.0, 1.0, went))
