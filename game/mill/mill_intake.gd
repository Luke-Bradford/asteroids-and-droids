class_name MillIntake
extends RefCounted
## How the ship feeds itself. A lance on the hull cuts the asteroid, the ship pulls what comes away in by the mouth in the
## wall, a ring holds it still and tells ore from rock, plain rock goes back out, and ore is shaken to sand for the hopper. Knows nothing of pictures, nor what the rock
## is made of: whoever does the cutting says what came away. Kinds count as MillGround.ORES does, 0 being plain rock.

## What the lance turns about, and the mouth it all comes in by.
const SEAT := Vector3(24.9, 10.4, MillGround.MOUTH)
const GAPE := Vector3(21.6, 4.5, MillGround.MOUTH)
## Where it was laid when everyone died: on iron.
const MARK := Vector3(124.92, 11.01, 39.15)
## How far it turns, each side and up and down.
const SIDE := 1.35
const UP := 0.40
const DOWN := -0.45
## Seconds to a bite, metres across the half of one, how fast the ship pulls, metres a second, and how much of what it cuts is worth the pull:
## the rest is vapour, and dust too fine to hold.
const EVERY := 1.1
const WIDE := 1.5
const PULLS := 15.0
const KEEPS := 0.035
## So much may hang out there before the lance waits for it.
const HANGS := 22
## Plain rock taken in, in cubic metres, for each piece that welds itself to the ring, and how many of those stop it altogether.
const GRIT := 11.0
const SLOTS := 6
## What the hopper holds of each kind, what the mill takes in a second, and how much of it makes one of anything, or a canister.
const HOLDS := 2.5
const MILLS := 0.011
const WORTH := 0.08
const GAS := 0.64
const CANS := 8
const MAKES: Array[String] = ["", "metal", "copper"]

## Which way the lance points: along the hull and up, from straight out.
var laid := aim_of(MARK)
## Set when it wants to bite. Whoever cuts clears it and calls `bit`.
var due := false
## In the air between the rock and the ship: {kind, much, from, left, whole}, the last two in seconds.
var hung: Array[Dictionary] = []
var hopper: Array[float] = [0.0, 0.0, 0.0, 0.0]
var grit := 0.0
var milled: Array[float] = [0.0, 0.0, 0.0, 0.0]
## Nothing it cuts is wanted.
var resting := false
var _beat := 0.0
var _missed := false
## Bites since each kind last came.
var _since: Array[int] = [99, 99, 99, 99]


static func aim_of(at: Vector3) -> Vector2: var d := at - SEAT; return Vector2(atan2(d.z, d.x), atan2(d.y, Vector2(d.x, d.z).length()))
## Turned on what she lies at, if there is anything.
func faces(b: MillBelt) -> void: if b.away(b.here).length() < 1.0: laid = aim_of(b.middle(b.here))
func way(off := Vector2.ZERO) -> Vector3: var a := laid + off; return Vector3(cos(a.x) * cos(a.y), sin(a.y), sin(a.x) * cos(a.y))


func turn(by: Vector2) -> void:
	laid = Vector2(clampf(laid.x + by.x, -SIDE, SIDE), clampf(laid.y + by.y, DOWN, UP)); fresh()


## Something else is in front of it.
func fresh() -> void: _since = [99, 99, 99, 99]; resting = false; _missed = false


## Where in the second ring a piece welds itself: low down, on the near face or the far one.
static func slot(k: int) -> Vector3: var a := deg_to_rad([11.0, -13.0, 27.0, -11.0, 13.0, -28.0][k]); return Vector3(14.75 if k < 3 else 16.05, 4.5 - 2.86 * cos(a), MillGround.MOUTH + 2.86 * sin(a))
func jams(s: MillSim) -> int: return s.items.values().filter(func(i: Dictionary) -> bool: return (i.where as String).begins_with("grate:")).size()
## How hard the ship pulls, 0 to 1.
func pull(s: MillSim) -> float: return s.pace("intake") * (1.0 - float(jams(s)) / SLOTS)
func cutting(s: MillSim) -> bool: return s.working("lance") and not resting and not _missed and not s.belt.going() and hung.size() < HANGS
## There is nothing where it points. It waits to be turned.
func wide() -> void: _missed = true


func step(s: MillSim, dt: float) -> void:
	_rest()
	if cutting(s): _beat += dt * s.pace("lance"); if _beat >= EVERY: _beat = 0.0; due = true
	if hung.is_empty(): return
	var by := dt * pull(s); if by <= 0.0: return
	for h in hung: h.left -= by
	for h: Dictionary in hung.filter(func(e: Dictionary) -> bool: return e.left <= 0.0): _arrive(s, h.kind, h.much)
	hung = hung.filter(func(e: Dictionary) -> bool: return e.left > 0.0)


## What is in the air goes on through it, on a machine that only follows the rules. What arrives is told of by the other.
func drift(s: MillSim, dt: float) -> void:
	if hung.is_empty(): return
	var by := dt * pull(s); for h in hung: h.left -= by
	hung = hung.filter(func(e: Dictionary) -> bool: return e.left > 0.0)


## When there is room for none of what it is cutting it stops, until there is a fair bit of room again.
func _rest() -> void:
	var some := false
	for k in range(1, 4):
		if _since[k] > 12: continue
		some = true; if hopper[k] < HOLDS * (0.6 if resting else 1.0): resting = false; return
	resting = some


## Rock cut loose, cubic metres of each kind, and where.
func bit(got: Array, from: Vector3) -> void:
	var far := from.distance_to(GAPE) / PULLS
	for k in 4:
		_since[k] += 1
		if not is_finite(got[k]) or got[k] <= 0.002: continue
		_since[k] = 0; var late := far * (1.0 + 0.12 * k); hung.append({"kind": k, "much": float(got[k]), "from": from, "left": late, "whole": late})


func _arrive(s: MillSim, kind: int, much: float) -> void:
	s._say("came", {"kind": kind, "much": much})
	if kind > 0: hopper[kind] = minf(HOLDS, hopper[kind] + much); return
	grit += much; if grit < GRIT: return
	grit = 0.0
	for k in SLOTS:
		if s.in_place("grate:%d" % k) >= 0: continue
		var n := s.add("Rubble", slot(k), k * 77.0); s.items[n].where = "grate:%d" % k; s._say("jam", {"item": n}); return


## Something thrown on the grate by hand. True if it was swallowed.
func feed(s: MillSim, n: int) -> bool:
	var k := MillGround.ORES.find(s.items[n].kind); if k < 1 or s.items[n].where != "world" or pull(s) <= 0.0: return false
	s.items[n].where = "gone"; hopper[k] = minf(HOLDS, hopper[k] + MillSim.LUMP); s._say("came", {"kind": k, "much": MillSim.LUMP}); return true


## The mill at work on what is in the hopper.
func mill(s: MillSim, dt: float) -> void:
	for k in [1, 2]:
		var what := MAKES[k]; if hopper[k] <= 0.0 or s.store[what] >= MillSim.PILE: continue
		_eat(k, dt); while milled[k] >= WORTH - 0.0001: milled[k] -= WORTH; s.store[what] += 1; s.flags.fed = true
	if hopper[3] <= 0.0 or s.owned("Canister") >= CANS: return
	_eat(3, dt); if milled[3] >= GAS: milled[3] -= GAS; s.flags.fed = true; s._say("bottle", {"item": s.add("Canister", MillSim.MILL_OUT)})


## Is the mill turning this kind into anything just now?
func making(s: MillSim, k: int) -> bool: return s.bus() and hopper[k] > 0.0 and s.store[MAKES[k]] < MillSim.PILE


func _eat(k: int, dt: float) -> void: var much := minf(hopper[k], MILLS * dt); hopper[k] -= much; milled[k] = maxf(0.0, milled[k] + much)


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"laid": [laid.x, laid.y], "hopper": hopper, "milled": milled, "grit": grit}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not MillSim._num(d.get("grit")): return false
	for p: Array in [["laid", 2], ["hopper", 4], ["milled", 4]]: if not d.get(p[0]) is Array or d[p[0]].size() != p[1] or not d[p[0]].all(MillSim._num): return false
	return true


func restore(d: Dictionary) -> void:
	laid = Vector2.ZERO; turn(Vector2(d.laid[0], d.laid[1])); hung = []; due = false; _beat = 0.0; grit = clampf(d.grit, 0.0, GRIT)
	for k in 4: hopper[k] = clampf(d.hopper[k], 0.0, HOLDS); milled[k] = clampf(d.milled[k], 0.0, GAS)
