class_name MillGate
extends RefCounted
## The Turnstile, as far as one gets by its weigh house: a room whose floor pulls, so that things can be weighed in it. Two hoops, stones with
## their weight cut in them, a pen behind bars, and a gallery nobody ever needed a stair to. Rules only.

const AT := Vector3(3000, 0, 6000)
## Where that is as the ship sees it, off her starboard side with the ring beyond it; how it lies to her; and where hands take hold there.
const PLACE := Vector3(260, -20, 20)
const LIE := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))
const PORCH := Vector3(-4.5, 1.2, -12.2)
const SPACE := AABB(Vector3(-190, -100, -60), Vector3(380, 300, 400))
const STRAYS := 400.0
## Inside: from the floor to the roof, and the lock's door at the near end.
const HOUSE := AABB(Vector3(-7, -0.4, -8), Vector3(14, 14.4, 16))
## The door, which stands open, and what one stands on before it; and the wire from there to the walk at the ring's foot.
const DOOR := Vector2(0.9, 2.3)
const SILL := AABB(Vector3(-9.6, -0.25, -11.4), Vector3(11.2, 0.25, 3.4))
const WIRE: Array[Vector3] = [Vector3(-9.0, 1.5, -10.2), Vector3(-37.0, MillRing.WALK_Y + 1.7, 85.9)]
## Stones hang by the door as well, as many as there are hands for: one more whenever there are fewer than so many about.
const HOOK := Vector3(0.95, 1.3, -10.9)
const SPARE := 14
const WAKES := AT + Vector3(0, 0.05, -6.6)
## Bars across it, so far down the room and so high, with the gallery's floor on top of them; and the gate in them.
const BARS := 2.0
const GALLERY := 5.0
## The pen's own roof is no higher than can be reached, so that a hoop let go of in there is not lost; and the great roof rises from the lock to
## where the gallery begins, so that one let go of out here slides up to over the gallery. Neither leaves anybody without a way on.
const PEN := 3.0
const LOW := 11.0
const LEVEL_AT := 3.0
const GATE := Vector2(3.0, 5.0)
const GATE_HIGH := 2.6
## What holds that gate is worked from inside, on the far wall.
const BOLT := Vector3(-5.2, 1.25, 7.8)
const REACHES := 2.4
const RUNS := 4.0
const SEEN := "turnstile"
## A hoop on either side of the bars: where, and turned how far.
const HOOPS: Array = [[Vector3(-2.2, 0.67, -1.6), 180.0], [Vector3(-0.4, 0.67, 5.4), 180.0]]
## The stones there are, by weight, and where they lie: on the rack this side, and in the pen.
const STONES := {"Stone20": 20.0, "Stone40": 40.0, "Stone60": 60.0}
const LIES: Array = [
	["Stone20", Vector3(5.9, 0.62, -5.6)], ["Stone20", Vector3(5.9, 0.62, -5.1)], ["Stone40", Vector3(5.9, 0.62, -4.4)], ["Stone40", Vector3(5.9, 0.62, -3.8)], ["Stone60", Vector3(5.9, 0.62, -3.0)], ["Stone60", Vector3(5.9, 0.62, -2.2)],
	["Stone20", Vector3(5.6, 0.12, 6.6)], ["Stone40", Vector3(4.9, 0.15, 6.9)], ["Stone60", Vector3(4.0, 0.17, 6.5)],
]

static var LINE := MillSpan.new(AT + WIRE[0], AT + WIRE[1])

var ring := MillRing.new()
## The bolt is drawn, and how far open the gate stands.
var drawn := false
var open := 0.0


## How big a stone of that kind was cut: as it lies, falls and goes through.
static func cut(kind: String) -> BoxMesh: var wide := pow(STONES[kind] / 2800.0, 1.0 / 3.0); var b := BoxMesh.new(); b.size = Vector3(wide * 1.12, wide * 0.90, wide); return b


static func within(p: Vector3) -> bool: return SPACE.has_point(p - AT)
static func housed(p: Vector3) -> bool: return HOUSE.has_point(p - AT)
## At the window, by the slate; and at the ring's foot.
static func watched(p: Vector3) -> bool: var d := p - AT; return d.y > GALLERY - 0.3 and d.y < GALLERY + 1.0 and d.z > BARS and housed(p)
static func at_ring(p: Vector3) -> bool: var d := p - AT; return absf(d.y - MillRing.WALK_Y) < 4.0 and absf(d.z - MillRing.WALK_Z) < 5.0 and absf(d.x) < 42.0
static func pull(p: Vector3) -> float: return 1.0 if housed(p) else 0.0


func step(s: MillSim, dt: float) -> void:
	open = move_toward(open, float(drawn), dt / RUNS); ring.step(dt); if s.sleeve.there(): for j in 2: ring.posts[j] = MillRing.NOBODY if j == 1 and ring.strap else s.sleeve.stands_at(MillRing.post(j).origin)
	if s.flags.has(SEEN) or not s.about.any(within): return
	s.flags[SEEN] = true; for l: Array in LIES: s.add(l[0], AT + l[1])
	for k in 2: s.sleeve.ids[k] = s.add(MillSleeve.KIND, AT + HOOPS[k][0], HOOPS[k][1]); s.sleeve.set_[k] = true


## Draw the bolt, or shoot it, from there. Why not, or nothing.
func bolt(from: Vector3) -> String:
	if (from + Vector3(0, 1.0, 0)).distance_to(AT + BOLT) > REACHES: return "Out of reach."
	drawn = not drawn; return ""


## Take a stone off the hook by the door. Why not, or nothing.
func hook(s: MillSim, from: Vector3) -> String:
	if from.distance_to(AT + HOOK) > REACHES: return "Out of reach."
	var n := 0; for i: Dictionary in s.items.values(): n += int(STONES.has(i.kind) and i.where != "gone" and within(i.at))
	if n >= SPARE: return "There are enough lying about."
	s.add("Stone60", AT + HOOK + Vector3(-0.1, -0.15, 0.55)); return ""


func save() -> Dictionary: return {"drawn": drawn, "open": open, "ring": ring.save()}
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("drawn") is bool and MillSim._num(d.get("open")) and d.open >= 0.0 and d.open <= 1.0 and MillRing.sound(d.get("ring"))
func restore(d: Dictionary) -> void: drawn = d.drawn; open = d.open; ring.restore(d.ring)
