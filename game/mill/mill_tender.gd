class_name MillTender
extends RefCounted
## The tender, still on her mooring line: how far her hatch has been wound, what her plant does for her, and what it does once it is
## home. Where she lies, and where the line runs, are here too, for the rules ask about both. No pictures here.

## The middle of her hold's floor. She lies level with the ship, her nose along the ship's own length and her hatch towards it.
const AT := Vector3(100, 138, 165)
## What she was built round, and how high it stands in a seat.
const PLANT := "Ticker"
const STANDS := Vector3(0, 0.13, 0)
## What is loose in her: kind, place, yaw. Somebody cut the straps, and the load slid back against the plant's door.
const ABOARD: Array = [
	["Pallet", Vector3(0.03, 0.02, -5.22), 7.0], ["Pallet", Vector3(0.12, 0.76, -5.10), -19.0], ["Pallet", Vector3(1.62, 0.02, -4.60), 33.0],
	["JunkCase", Vector3(1.9, 0.25, 2.9), 30.0], ["Canister", Vector3(-2.0, 0.36, -4.6), 0.0], ["CableCoil", Vector3(2.1, 0.1, 1.4), 0.0], ["JunkBox", Vector3(1.6, 0.25, 7.4), 160.0],
]
## The ways through in her: the middle of the sill, and which way one goes over it.
const WAYS: Array = [[Vector3(-3.0, 0.12, 1.30), Vector3.RIGHT], [Vector3(0, 0.12, -6.0), Vector3.BACK], [Vector3(0, 0.12, 4.20), Vector3.BACK]]
## Everything of her there is, and how much of that has a floor under it.
const HULL := AABB(Vector3(-4.6, -2.4, -16), Vector3(9.2, 8.2, 30))
const INSIDE := AABB(Vector3(-2.95, -0.4, -9.4), Vector3(5.9, 4.0, 17.8))
## The line, from the post on the ship's deck to the cleat below her hatch, and how far it hangs out of true half way: it is slack.
const FROM := Vector3(26.35, 1.02, 119.0)
const CLEAT := Vector3(-3.46, -0.68, 1.3)
const BOW := Vector3(3.2, -4.6, 2.4)
const LONG := 162.0
static var ROPE := MillSpan.new(FROM, AT + CLEAT, BOW, LONG)
## Where she lies with her hatch to the crew's lock, and a little way off from there. How she gets there: hauled in on her own line, and round.
const SIDE := Vector3(33.6, 0, 114.2)
const STANDS_OFF := Vector3(43.0, 1.6, 114.2)
const SWINGS := Vector3(16, 0, 0)
## All the room she and her cloth take up there.
const BERTH := AABB(Vector3(21.4, -2.8, 97.8), Vector3(17.2, 9.0, 30.8))
## How near its ends hands can go.
const ENDS := Vector2(0.9, 161.0)
## Seconds of winding to open her, and the wheel that does it, of MillLock.WHEELS.
const OPENS := 9.0
const WHEEL := 5
## What her plant gives, kW, and how hard her floor pulls while it feeds her.
const GIVES := 5.0
const PULL := 0.2
## The two places her plant can stand: aboard her, and in the garden by the crew's lock, where it was drawn for servicing.
const SEATS: Array[String] = ["dray", "cradle"]
## Between which places the ship's floors let go of who goes out through her side, and from where on a thing is no longer beside her.
const FADES := Vector2(22.4, 24.0)
const AWAY := 36.0
## How far off the line, and off her, the ship still hears its droids.
const HEARS := 18.0

## How far the hatch stands open.
var hatch := 0.0


## Where the line is, so many metres along it from the ship.
static func line(t: float) -> Vector3: return ROPE.at(t)
static func along(t: float) -> Vector3: return ROPE.along(t)


## The metre of the line nearest to a place.
static func nearest(p: Vector3) -> float: return ROPE.nearest(p)


## Her middle, so far in.
static func lies(berth: float) -> Vector3:
	if berth > MillForty.OFF: return STANDS_OFF.lerp(SIDE, smoothstep(MillForty.OFF, 1.0, berth))
	var u := smoothstep(0.0, MillForty.OFF, berth); return AT.lerp(STANDS_OFF, u) + SWINGS * sin(PI * u)


static func aboard(p: Vector3) -> bool: return INSIDE.has_point(p - AT)
## Near enough to her or to her line to be heard by the ship.
static func heard(p: Vector3) -> bool: return HULL.grow(HEARS).has_point(p - AT) or p.distance_to(line(nearest(p))) < HEARS


## Her plant is in its seat.
func alive(s: MillSim) -> bool: return s.in_place(seat("dray")) >= 0
## Her floor pulls.
func holds(s: MillSim) -> bool: return s.on.dray and alive(s)
## How hard things fall at a place, beside how they fall in the ship. `near` is what her own floors do close by: out of her, nothing falls.
func pull(s: MillSim, p: Vector3, near: float) -> float:
	if aboard(p): return PULL if holds(s) else 0.0
	if MillGate.within(p): return MillGate.pull(p)
	if MillTurn.within(p): return s.turn.pull(p) if p.y < MillTurn.middle(p).y else 0.0
	var out := p.x + (MOUTH_IN if in_mouth(p) else 0.0); return near * (1.0 - smoothstep(FADES.x, FADES.y, out))
## Nothing falls here at all.
func adrift(s: MillSim, p: Vector3) -> bool: return p.x + (MOUTH_IN if in_mouth(p) else 0.0) > FADES.x and pull(s, p, 1.0) < 0.05
## Straight in front of the ship's throat weight takes hold only past its rim: who drifts at it drifts in, and is not dropped at its foot.
const MOUTH_IN := 5.2
const MOUTH := Vector2(4.5, MillGround.MOUTH)
const MOUTH_WIDE := 3.0
static func in_mouth(p: Vector3) -> bool: return p.x < FADES.y and Vector2(p.y, p.z).distance_to(MOUTH) < MOUTH_WIDE


## Going so at a way through her, how fast to be drawn to the middle of it, as hands on its rim would: for feet at a place.
static func guided(feet: Vector3, going: Vector3) -> Vector3:
	for w: Array in WAYS:
		var to: Vector3 = AT + w[0] - feet; var way: Vector3 = w[1]; var off := to - way * to.dot(way); if absf(to.dot(way)) > 1.7 or off.length() > 1.6 or absf(going.dot(way)) < 0.55 * going.length() or going.length() < 0.2: continue
		return (off * 2.6).limit_length(1.5)
	return Vector3.ZERO


static func seat(id: String) -> String: return "seat:" + id


## Wind the hatch for so long. Why not, or nothing.
func why() -> String: return MillLock.DONE if hatch >= 1.0 else ""
func wind(s: MillSim, dt: float) -> String:
	if hatch >= 1.0: return MillLock.DONE
	hatch = minf(1.0, hatch + dt / OPENS); if hatch >= 1.0: s._say("hatch")
	return ""
