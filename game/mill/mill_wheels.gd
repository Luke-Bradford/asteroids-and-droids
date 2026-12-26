class_name MillWheels
extends RefCounted
## The ship's store: three great wheels lying flat in pits under the garden. They take whatever power nobody else wants, over days, and
## give it back in a moment. The way down to them, what holds them up, and how much is in each. Rules only; MillDeep shows it.

## The middle of the room's floor, and all of the room and the way down to it.
const AT := Vector3(1.8, -9.0, 143.5)
const ROOM := AABB(Vector3(-5.6, -9.8, 133.4), Vector3(14.8, 9.7, 20.2))
## Where each lies, and how near its middle a thing is lying on it.
const PITS: Array[Vector3] = [Vector3(-1.1, -9.0, 137.2), Vector3(-1.1, -9.0, 143.3), Vector3(-1.1, -9.0, 149.4)]
const LID := 2.5
## Of MillLock.WHEELS: the first that is one of these, what the hatch's own wheel winds, and the first of the three stops.
const FIRST := 6
const HATCH := 3
const STOP := 4
## Seconds of winding: to open the hatch, and to draw a stop.
const HEAVES := 7.0
const DRAWS := 5.0
## kW-seconds in all three when they are full: ten thousand megajoules, a third in each. And the most they take or give, in kW.
const HOLDS := 1.0e7
const TAKES := 400.0
## What floats them: only these never stop, and they must give as much as the bearings draw.
const STEADY: Array[String] = ["cell", "cradle"]
## Seconds in which a wheel down on its stops loses half of what is in it.
const HALVES := 3600.0
const FULL := 0.999999
## Said of a stop there is nothing left to do to.
const DRAWN := "It is drawn."

var hatch := 0.0
## How far each stop is drawn, and how full each wheel is, all 0 to 1.
var loose: Array[float] = [0.0, 0.0, 0.0]
var held: Array[float] = [0.0, 0.0, 0.0]
## Whether they floated when the power was last worked out: the working out itself has to ask.
var up := false
var _sunk := false


static func within(p: Vector3) -> bool: return ROOM.has_point(p)
func turns(k: int) -> bool: return loose[k] >= 1.0
func kilojoules() -> float: return (held[0] + held[1] + held[2]) * HOLDS / 3.0
func spins() -> bool: return kilojoules() > 0.0
## Everything that may turn is as full as it gets.
func full() -> bool: return range(3).any(turns) and range(3).all(func(k: int) -> bool: return not turns(k) or held[k] >= FULL)


## Are the bearings on, and on something that does not stop when the mill does?
func floats(s: MillSim) -> bool:
	if not s.power.knows("bearings") or not s.working("bearings"): return false
	var kw := 0.0; for id: String in s.net_of("bearings").members: if id in STEADY: kw += s.gives(id)
	return kw >= MillMap.MACHINES.bearings.draws


## Whether the great switch has them on the bus, and so whether the bus is alive without a mill.
func joined(s: MillSim) -> bool: return s.on.wheels and up
func carries(s: MillSim) -> bool: return joined(s) and spins()
## kW they could take now, and kW they could give.
func wants(s: MillSim) -> float: return TAKES if joined(s) and range(3).any(func(k: int) -> bool: return turns(k) and held[k] < FULL) else 0.0
func offers(s: MillSim) -> float: return TAKES if carries(s) else 0.0
## kW going in just now, and seconds until they are full at that.
func taking(s: MillSim) -> float: return s.net_of("wheels").get("store", 0.0) if s.power.knows("wheels") else 0.0
func eta(s: MillSim) -> float:
	var kw := taking(s); if kw < 0.05: return INF
	var room := 0.0; for k in 3: if turns(k): room += 1.0 - held[k]
	return room * HOLDS / 3.0 / kw if room > 0.0 and not full() else INF


## Something lying on a wheel's lid, or -1.
func load_on(s: MillSim, k: int) -> int:
	for n: int in s.items:
		var i: Dictionary = s.items[n]; if i.where != "world": continue
		var off: Vector3 = i.at - PITS[k]; if off.y > -1.0 and off.y < 4.0 and Vector2(off.x, off.z).length() < LID: return n
	return -1


## Why a stop will not be drawn, or nothing.
func why(s: MillSim, k: int) -> String:
	if loose[k] >= 1.0: return DRAWN
	if not floats(s): return "The wheel stands on it. Nothing else is holding it up."
	return "Something is lying on it." if load_on(s, k) >= 0 else ""


func wind(s: MillSim, k: int, dt: float) -> String:
	var no := why(s, k); if no != "": return no
	loose[k] = minf(1.0, loose[k] + dt / DRAWS); if loose[k] >= 1.0: s._say("drawn_stop", {"which": k})
	return ""


func open(s: MillSim, dt: float) -> void: hatch = minf(1.0, hatch + dt / HEAVES); if hatch >= 1.0: s._say("down")


## Why the great switch will not close, or nothing.
func refuses(s: MillSim) -> String:
	if not s.power.knows("bearings") or not s.working("bearings"): return "The wheels stand on their stops. Nothing is holding them up."
	if not floats(s): return "What holds them up must never stop, and the mill can."
	return "" if range(3).any(turns) else "Every one of them has its stop in."


## `kw` is what the bus sends them, or takes from them if it is less than nothing.
func step(s: MillSim, dt: float) -> void:
	var net := s.net_of("wheels"); var each := HOLDS / 3.0; var kw: float = net.store - net.deep; var was := full()
	if kw > 0.0: var some := range(3).filter(func(k: int) -> bool: return turns(k) and held[k] < FULL); for k: int in some: held[k] = minf(1.0, held[k] + kw * dt / each / some.size())
	elif kw < 0.0: var all := held[0] + held[1] + held[2]; for k in 3: held[k] = maxf(0.0, held[k] + kw * dt / each * held[k] / all)
	for k in 3: if held[k] * each < 0.5 and kw <= 0.0: held[k] = 0.0
	if full() and not was: s.flags.brim = true; s._say("brim")
	if floats(s): _sunk = false; return
	if spins():
		for k in 3: held[k] *= pow(0.5, dt / HALVES)
		if not _sunk: _sunk = true; s._say("sank")
	if s.on.wheels: s.on.wheels = false; s.power.solve(s)


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"hatch": hatch, "loose": loose, "held": held}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and MillSim._num(d.get("hatch")) and ["loose", "held"].all(func(k: String) -> bool: return d.get(k) is Array and d[k].size() == 3 and d[k].all(MillSim._num))


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	hatch = clampf(d.hatch, 0.0, 1.0); _sunk = false
	for k in 3: loose[k] = clampf(d.loose[k], 0.0, 1.0); held[k] = clampf(d.held[k], 0.0, 1.0)
