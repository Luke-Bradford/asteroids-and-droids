class_name MillHome
extends RefCounted
## The homes at Long Tom: one small plant that never goes out, the lamp it was left to burn, the droid of the house, and the lock the boats
## hung under. There is power for the lamp or for the droid, and not for both. Rules only.
##
## Told from MillTurn.HEAD, with the deck so far under that. Whoever is up there weighs a third of what they do in the ship.

const DECK := -231.0
const ROOF := 4.0
## kW: what the plant gives, and what the lamp and the droid's stall ask of it.
const GIVES := 1.0
const LAMP := 0.6
const STALL := 1.0
## Seconds in its stall until it wakes, and how long it goes on with nothing to feed it.
const WAKES := 24.0
const LASTS := 240.0
const PACE := 0.8
## Seconds to lay a blanket, for the lock to know its hand, and for a droid with a cutter to do without that.
const LAYS := 7.0
const KNOWS := 2.0
const OPENS := 2.6
const SAWS := 15.0
## The way it goes, from the far end of the bunks to the lock: it is never anywhere else. Then where along that it has anything to do.
const WAY: Array[Vector2] = [Vector2(-13.6, 0.3), Vector2(-6.98, 1.72), Vector2(-4.55, 1.85), Vector2(-4.35, 0.5), Vector2(-3.4, 0.1), Vector2(-2.9, 1.5), Vector2(2.75, 1.5), Vector2(3.4, 0.4), Vector2(4.6, 0.75), Vector2(5.35, 0.85), Vector2(5.8, 2.55), Vector2(11.0, 2.55), Vector2(11.5, 1.42)]
const END := 0
const BED := 1
const REST := 2
const SHINES := 9
const PALM := 12
## Which way it stands at each, as a yaw.
const FACES := {BED: PI, REST: PI * 0.5, SHINES: 0.0, PALM: -PI * 0.5}
const NOTHING := -1
## How far before it its hands hold what they have.
const AHEAD := 0.84
## The item that says where the boats went, and where it hangs.
const BOARD := "Board"
const HUNG := "hung"
const HANGS := Vector3(17.24, 1.62, 0.0)
const COIL := Vector3(-9.2, -121.6, -6.0)

var charge := 0.0
var awake := false
var bed := 0.0
## How far aside the last door is, how long the droid's hand has been on it, and how far it has been cut.
var lock := 0.0
var knows := 0.0
var cut := 0.0
## Metres along its way, and the place on it that it makes for.
var along := 0.0
var goes := REST
## The end of a line that it carries: [cable, end].
var carries: Array[int] = []
var moves := false


func _init() -> void: along = metre(REST)


static func at(x: float, z: float, y := 0.0) -> Vector3: return MillTurn.HEAD + Vector3(x, DECK + y, z)
static func metre(k: int) -> float:
	var m := 0.0; for j in k: m += WAY[j].distance_to(WAY[j + 1])
	return m
## Where on the deck so many metres of its way is, and which way that leads.
static func spot(m: float) -> Array[Vector2]:
	for j in WAY.size() - 1:
		var far := WAY[j].distance_to(WAY[j + 1]); if m <= far or j == WAY.size() - 2: return [WAY[j].lerp(WAY[j + 1], clampf(m / far, 0.0, 1.0)), (WAY[j + 1] - WAY[j]) / far]
		m -= far
	return [WAY[0], Vector2.RIGHT]


func stands() -> Vector3: var p := spot(along)[0]; return at(p.x, p.y)
func there(k: int) -> bool: return absf(along - metre(k)) < 0.02
## As a yaw: the way it goes, or what it has to do with where it has got to.
func facing() -> float:
	if not moves and FACES.has(goes) and there(goes): return FACES[goes]
	var d := spot(along)[1] * signf(metre(goes) - along + 0.001); return atan2(-d.x, -d.y)
## Where its hand is, with a line in it.
func hand() -> Vector3: var f := facing(); return stands() + Vector3(-sin(f) * AHEAD, 0.80, -cos(f) * AHEAD)
## Is it so near that somebody has to be let by?
func shut() -> bool: return lock < 1.0


func has_end(c: int, e: int) -> bool: return carries.size() == 2 and carries[0] == c and carries[1] == e


func step(s: MillSim, dt: float) -> void:
	if cut >= 1.0 or knows >= KNOWS: lock = minf(1.0, lock + dt / OPENS)
	var fed := s.working("stall")
	if not awake:
		if fed and there(REST): charge = minf(1.0, charge + dt / WAKES)
		if charge >= 1.0 and fed: awake = true; s.flags.tuck = true; s._say("tuck")
		return
	charge = minf(1.0, charge + dt / WAKES) if fed else maxf(0.0, charge - dt / LASTS)
	if charge <= 0.0 and there(REST): awake = false; moves = false; s._say("sinks"); return
	_does(s, dt, fed)
	var to := metre(goes); moves = absf(to - along) > 0.001 and not _barred(s); if moves: along = move_toward(along, to, PACE * dt)


## Somebody stands in its way: it waits.
func _barred(s: MillSim) -> bool:
	var d := spot(along)[1] * signf(metre(goes) - along); var here := stands()
	for b: Vector3 in s.about: var off := Vector2(b.x - here.x, b.z - here.z); if absf(b.y - here.y) < 1.5 and off.length() < 0.95 and off.dot(d) > 0.15: return true
	return false


## The bed first, then the door that was never opened again, and then whatever is right for the lamp.
func _does(s: MillSim, dt: float, fed: bool) -> void:
	if bed < 1.0:
		goes = BED; if not there(BED): return
		bed = minf(1.0, bed + dt / LAYS); if bed >= 1.0: s._say("made")
	elif lock < 1.0 and cut < 1.0:
		goes = PALM; if there(PALM): knows = minf(KNOWS, knows + dt); if knows >= KNOWS and lock <= 0.0: s._say("lastlock", {"cut": false})
	elif not carries.is_empty(): _gives(s)
	elif not s.working("lamp") and s.net_of("stall").supply > 0.0:
		goes = REST; if there(REST): _takes(s)
	elif fed and s.working("lamp"):
		if there(goes) or goes not in [END, SHINES]: goes = END if goes == SHINES else SHINES
	else: goes = REST


## There is only so much. It takes its own line out, or if the lamp has one already, only turns itself off.
func _takes(s: MillSim) -> void:
	if s.net_of("lamp").supply > 0.0: s.on.stall = false; s.on.lamp = true; s._solve(); s.flags.given = true; s._say("given"); return
	for port in MillMap.ports("stall"): var e := s.in_port("stall", port); if not e.is_empty() and s.cables[e[0]].ends[1 - e[1]].machine != "": s.unplug(e[0], e[1]); carries = [e[0], e[1]]; return


func _gives(s: MillSim) -> void:
	if not s.cables.has(carries[0]) or s.cables[carries[0]].ends[carries[1]].machine != "": carries = []; return
	goes = SHINES; s.cables[carries[0]].ends[carries[1]].at = hand(); if not there(SHINES): return
	var port := s.free_port("lamp"); var e := carries; carries = []; if port == 99 or s.plug(e[0], e[1], "lamp", port) != "": return
	s.on.lamp = true; s._solve(); s.flags.given = true; s._say("given")


## Cut at the last door for so long. True when it gives.
func saw(s: MillSim, dt: float) -> bool:
	if lock > 0.0 or cut >= 1.0: return false
	cut = minf(1.0, cut + dt / SAWS); if cut < 1.0: return false
	s._say("lastlock", {"cut": true}); return true


# --- saving ------------------------------------------------------------------------------------

func save() -> Dictionary: return {"charge": charge, "awake": awake, "bed": bed, "lock": lock, "knows": knows, "cut": cut, "along": along, "goes": goes, "carries": carries.duplicate()}


## Does this part of a save make sense, given the cables in it? Nothing in it is trusted.
static func sound(d: Variant, lines: Dictionary) -> bool:
	if not d is Dictionary or not d.get("awake") is bool or not ["charge", "bed", "lock", "knows", "cut", "along", "goes"].all(func(k: String) -> bool: return MillSim._num(d.get(k))): return false
	if float(d.goes) not in [0.0, 1.0, 2.0, 9.0, 12.0] or not d.get("carries") is Array or d.carries.size() not in [0, 2] or not d.carries.all(MillSim._num): return false
	return d.carries.is_empty() or (lines.has(int(d.carries[0])) and lines[int(d.carries[0])].kind == "power" and float(d.carries[1]) in [0.0, 1.0])


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	charge = clampf(d.charge, 0.0, 1.0); awake = d.awake; bed = clampf(d.bed, 0.0, 1.0); lock = clampf(d.lock, 0.0, 1.0); knows = clampf(d.knows, 0.0, KNOWS); cut = clampf(d.cut, 0.0, 1.0); along = clampf(d.along, 0.0, metre(WAY.size() - 1)); goes = int(d.goes)
	carries = []; for k: Variant in d.carries: carries.append(int(k))
