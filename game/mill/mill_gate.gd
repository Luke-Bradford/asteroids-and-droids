class_name MillGate
extends RefCounted
## The Turnstile, as far as one gets by its weigh house: a room whose floor pulls, so that things can be weighed in it. Two hoops, stones with
## their weight cut in them, a pen behind bars, and a gallery nobody ever needed a stair to. Rules only.

const AT := Vector3(3000, 0, 6000)
const SPACE := AABB(Vector3(-90, -40, -60), Vector3(180, 140, 200))
const STRAYS := 400.0
## Inside: from the floor to the roof, and the lock's door at the near end.
const HOUSE := AABB(Vector3(-7, -0.4, -8), Vector3(14, 14.4, 16))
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

## The bolt is drawn, and how far open the gate stands.
var drawn := false
var open := 0.0


static func within(p: Vector3) -> bool: return SPACE.has_point(p - AT)
static func housed(p: Vector3) -> bool: return HOUSE.has_point(p - AT)
static func pull(p: Vector3) -> float: return 1.0 if housed(p) else 0.0


func step(s: MillSim, dt: float) -> void:
	open = move_toward(open, float(drawn), dt / RUNS)
	if s.flags.has(SEEN) or not s.about.any(within): return
	s.flags[SEEN] = true; for l: Array in LIES: s.add(l[0], AT + l[1])
	for k in 2: s.sleeve.ids[k] = s.add(MillSleeve.KIND, AT + HOOPS[k][0], HOOPS[k][1]); s.sleeve.set_[k] = true


## Draw the bolt, or shoot it, from there. Why not, or nothing.
func bolt(from: Vector3) -> String:
	if (from + Vector3(0, 1.0, 0)).distance_to(AT + BOLT) > REACHES: return "Out of reach."
	drawn = not drawn; return ""


func save() -> Dictionary: return {"drawn": drawn, "open": open}
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("drawn") is bool and MillSim._num(d.get("open")) and d.open >= 0.0 and d.open <= 1.0
func restore(d: Dictionary) -> void: drawn = d.drawn; open = d.open
