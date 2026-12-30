class_name MillGarden
extends RefCounted
## The round bed in the crew's garden. Its soil has been dry for a hundred years. It drinks from a drain about its foot, so ice laid by it is
## in it before long; and what is sown there comes up where it is wet, by lamps, over a season. One such bed keeps one person. Rules only.

## Its middle aboard the ship, and how near to that whatever melts still runs to the drain.
const MIDDLE := Vector3(0, 0, 135)
const DRINKS := 5.4
## Whoever sows stands within this of the middle.
const SOWS := 5.0
## It is wetted a piece at a time, each by a block from the Kettle: two tonnes for all of it, a fifth of what the soil takes up.
const PLOTS := 9
const NEEDS := MillFloe.KG * PLOTS
## Days of light from seed to food, and kilowatts for the lamps over it, which is what one person's food costs.
const SEASON := 100.0
const LAMPS := 8.0
## Seconds for a block to run away in a warm room, hurried as the ice aboard the Kettle is.
const MELTS := 45.0
## What the seed is in, where it was left, and how it hangs there.
const SEED := "SeedCase"
const KEPT := "kept"
const LEFT := Vector3(54.39, 1.16, -12.85)

var sown := false
## Kilograms of water in the soil.
var wet := 0.0
## How far on each piece of it is, 0 to 1. The first is by the shoot, and they go round from there.
var plots: Array[float] = []


func _init() -> void: plots.resize(PLOTS); plots.fill(0.0)


## How wet a piece of it is, 0 to 1.
func damp(k: int) -> float: return clampf(wet / MillFloe.KG - k, 0.0, 1.0)
func grows() -> bool: return sown and wet > 0.0
func ripe() -> int: return plots.count(1.0)
## Seconds until another piece of it is ready, as its lamps are now; or never.
func eta(s: MillSim) -> float:
	if not grows() or not s.working("commons"): return INF
	var soon := INF; for k in PLOTS: if plots[k] < 1.0 and damp(k) > 0.0: soon = minf(soon, (1.0 - plots[k]) / damp(k))
	return soon * SEASON * MillSleep.DAY / maxf(s.pace("commons"), 0.01)
## What its lamps ask for besides the light people see by.
func lamps() -> float: return LAMPS if grows() else 0.0
static func by_it(p: Vector3, near: float) -> bool: return absf(p.y - MIDDLE.y) < 3.0 and Vector2(p.x - MIDDLE.x, p.z - MIDDLE.z).length() < near


## Seed from the case, over all of it. Why not, or nothing.
func sow(s: MillSim, n: int) -> String:
	if s.items[n].kind != SEED or s.items[n].where != "world": return "There is no seed in that."
	if sown: return "It is sown already."
	if not by_it(s.items[n].at, SOWS): return "Not here."
	sown = true; s._say("sown"); return ""


func step(s: MillSim, dt: float) -> void:
	for n: int in s.items:
		var i: Dictionary = s.items[n]; if i.kind != MillFloe.BLOCK or i.where != "world" or wet >= NEEDS or not by_it(i.at, DRINKS): continue
		var goes := minf(minf(dt / MELTS, i.fuel), (NEEDS - wet) / MillFloe.KG); i.fuel -= goes; wet = minf(NEEDS, wet + goes * MillFloe.KG)
		if i.fuel <= 1.0e-6: i.fuel = 0.0; i.where = "gone"; s._say("soaked", {"item": n})
	if not grows() or not s.working("commons"): return
	var light := dt / MillSleep.DAY / SEASON * s.pace("commons")
	for k in PLOTS: if plots[k] < 1.0 and damp(k) > 0.0: plots[k] = minf(1.0, plots[k] + light * damp(k))


func save() -> Dictionary: return {"sown": sown, "wet": snappedf(wet, 0.01), "plots": plots.map(func(v: float) -> float: return snappedf(v, 0.0001))}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("sown") is bool and MillSim._num(d.get("wet")) and d.get("plots") is Array and d.plots.size() == PLOTS and d.plots.all(MillSim._num)
func restore(d: Dictionary) -> void:
	sown = d.sown; wet = clampf(d.wet, 0.0, NEEDS); for k in PLOTS: plots[k] = clampf(d.plots[k], 0.0, 1.0)
