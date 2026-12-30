class_name MillTurn
extends RefCounted
## Long Tom, the refinery in two halves that turns end over end on four ropes: how it turns, what that makes things weigh, and where they go
## when nothing holds them. It is all told as from inside, where the station stands and the sky goes round. Rules only.
##
## It stands up and down: the furnace house at the foot, the homes at the head, and between them the one point that does not move.
## It turns about z, so weight is away from that point, in x and y, and there is none along z.

## The still point, a long way from the ship and from everything else.
const STILL := Vector3(3000, 0, 0)
## The same point again, for whoever is on the homes' side of it: told the other way up, so that there too what falls falls down.
const HEAD := STILL + Vector3(0, 0, 400)
## From the one way of telling to the other: half a turn.
const OVER := Basis(Vector3(-1, 0, 0), Vector3(0, -1, 0), Vector3(0, 0, 1))
## Where that point is from the ship when she lies beside it: straight out from her mouth.
const PLACE := Vector3(470, 40, 44)
## How far the furnace house and the homes are from it, in metres, and what each weighs, in kg.
const LOW := 117.0
const HIGH := 233.0
const HOUSE := 6.0e6
const HOMES := 3.0e6
## Radians a second, as it is found: a turn in 51 s.
const FAST := 0.1243
## How hard the ship's beam pulls on the far end, taken over a whole turn, in newtons.
const BEAM := 1530.0
## How far from the still point is still part of it, any way.
const REACH := Vector3(60, 260, 60)
const FALLS := 9.8

var fast := FAST
## How far round it is, seen from outside.
var angle := 0.0


## Is that a place at all: no further than so far from the ship or the still point, by the Kettle or by the Parasol? Saved games and what comes over the wire are held to it.
static func somewhere(p: Vector3, far: float) -> bool: return p.is_finite() and (p.length() < far or p.distance_to(STILL) < far or p.distance_to(MillKettle.AT) < MillKettle.REACH or p.distance_to(MillParasol.AT) < MillParasol.STRAYS or p.distance_to(MillGate.AT) < MillGate.STRAYS)
static func top(p: Vector3) -> bool: return p.z - STILL.z > (HEAD.z - STILL.z) * 0.5
static func middle(p: Vector3) -> Vector3: return HEAD if top(p) else STILL
## The same place told the other way.
static func other(p: Vector3) -> Vector3: return (STILL if top(p) else HEAD) + OVER * (p - middle(p))
static func within(p: Vector3) -> bool: var d := (p - middle(p)).abs(); return d.x < REACH.x and d.y < REACH.y and d.z < REACH.z
## Seconds for one turn.
func round_in() -> float: return TAU / fast if fast > 0.0 else INF
## How far round what is told from here is.
func lies(p: Vector3) -> float: return angle + (PI if top(p) else 0.0)


## What a thing at rest there feels, metres a second each second: outwards, and more the further out.
func weight(p: Vector3) -> Vector3: var d := p - middle(p); return Vector3(d.x, d.y, 0) * fast * fast
## How hard that is up and down, beside how things fall in the ship.
func pull(p: Vector3) -> float: return absf(weight(p).y) / FALLS
## And what whatever moves is pushed by besides: at a right angle to how it goes.
func sideways(v: Vector3) -> Vector3: return Vector3(v.y, -v.x, 0) * 2.0 * fast


## How fast it goes a moment later, with nothing holding it. The push to the side is taken half way through, or it would gain by it.
func fall(v: Vector3, p: Vector3, dt: float) -> Vector3:
	var half := v + (weight(p) + sideways(v)) * dt * 0.5; return v + (weight(p + v * dt * 0.5) + sideways(half)) * dt


func step(dt: float) -> void: angle = fposmod(angle + fast * dt, TAU)


## The same as seen from outside, where it is the station that turns: [where from the still point, how fast].
func outside(p: Vector3, v: Vector3) -> Array[Vector3]:
	var d := p - middle(p); var b := Basis(Vector3.BACK, lies(p)); return [b * d, b * (v + Vector3(-d.y, d.x, 0) * fast)]
func inside(d: Vector3, v: Vector3) -> Array[Vector3]:
	var b := Basis(Vector3.BACK, -angle); var p := b * d; return [STILL + p, b * v - Vector3(-p.y, p.x, 0) * fast]


## How near something hung so far down comes to a ship at `ship`, seen from outside, if it is let go of in so many seconds.
func misses(ship: Vector3, down: float, later: float) -> float:
	if fast <= 0.0: return INF
	var b := Basis(Vector3.BACK, angle + fast * later); var from := b * Vector3(0, -down, 0); var way := b * Vector3.RIGHT; return (ship - from - way * maxf(0.0, (ship - from).dot(way))).length()


## In how many seconds that is best done, or -1 if it never is.
func due(ship: Vector3, down: float) -> float:
	var far := Vector2(ship.x, ship.y).length(); if fast <= 0.0 or far <= down: return -1.0
	# It leaves at a right angle to where it hung, so the two and the still point make a square corner.
	var want := atan2(ship.y, ship.x) - acos(down / far) + PI * 0.5; return fposmod(want - angle, TAU) / fast


## Held back at the far end so hard, for so long.
func brake(hard: float, dt: float) -> void:
	var span := LOW + HIGH; var stiff := HOUSE * HOMES / (HOUSE + HOMES) * span * span; fast = maxf(0.0, fast - hard * HIGH / stiff * dt)


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"fast": fast, "angle": angle}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool: return d is Dictionary and MillSim._num(d.get("fast")) and MillSim._num(d.get("angle"))


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void: fast = clampf(d.fast, 0.0, FAST); angle = fposmod(d.angle, TAU)
