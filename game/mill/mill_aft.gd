class_name MillAft
extends RefCounted
## The after half of the Kettle: the rooms sixty-six people were kept warm in, the small plant that did it and has never stopped, and beyond
## them the hold, with eight black leaves folded against her side. Which way the heat goes, and whether her cold end is cold, is all there is to
## set. Rules only, and only what is hers alone: how ice moves is MillIce's business, and where it all is MillKettle's.

## The three places, from the sill of her hatch.
const BEDS := AABB(Vector3(34.4, 0, -19.6), Vector3(12.0, 3.0, 6.05))
const PLANT := AABB(Vector3(46.8, 0, -19.6), Vector3(7.0, 3.0, 6.05))
const HOLD := AABB(Vector3(54.2, -7.0, -24.6), Vector3(56.2, 16.0, 16.05))
## What the plant gives, watts, by the greater tap and the lesser; and what the seals of her two doors are given out of that, each.
const GIVES: Array[float] = [10000.0, 4000.0]
const SEALS := 150.0
## Of what is sent to the ways, how much goes into the ice that fills them while there is any. The rest warms the steel.
const INTO := 0.9
## How warm the rooms are kept while either tap is to them, and the plant's own room always. What they do not need goes out by a fin of its own.
const KEPT := 268.0
## Nothing in her ways is ever warmed past this. Ice that melts in a shut ship runs, and freezes again where it does harm.
const CUTS := 240.0
const OWN := 286.0
## Along her, where the middle of each leaf is, and of the port that looks out over it: four to a side, the first four on the far one from her
## hatch. The bays of the hold are as long as from one to the next.
const ALONG := 61.5
const BAY := 14.0
## The leaves: how many, how much of each there is with both its sides, how black, and the plates in the hold that hang from it.
const LEAVES := 8
const WIDE := 400.0
const BLACK := 0.9
const PLATES := 60.0
## Joules a kelvin in one leaf's plates, and the kilograms that fill the room between them.
const HOLDS := 5.0e5
const FILLS := 5500.0
const FULL := "Her plates are full."
const DRY := "Her ways are dry."
## Seconds of winding for one leaf, and for the gate between the plant's room and the hold.
const UNFOLDS := 9.0
const HEAVES := 6.0
## What her wheels wind, in MillLock.WHEELS: the gate, and from there on the leaves.
const WINDS_GATE := 13
const WINDS_LEAF := 14
const TO: Array[String] = ["ROOMS", "WAYS"]

## Which way each tap is: false to the rooms, as they were left.
var ways: Array[bool] = [false, false]
var gate := 0.0
var leaves: Array[float] = []


func _init() -> void: leaves.resize(LEAVES); leaves.fill(0.0)


## Which side of her a leaf is on, along z, and where it is hinged, from her sill.
static func side(k: int) -> float: return -1.0 if k < LEAVES / 2 else 1.0
static func root(k: int) -> Vector3: return Vector3(ALONG + BAY * (k % (LEAVES / 2)), 0.0, HOLD.position.z if side(k) < 0.0 else HOLD.end.z)
## How many leaves stand open, a part of one for one that is half wound.
func open() -> float:
	var many := 0.0; for v in leaves: many += v
	return many
func to_ways() -> float: return GIVES[0] * float(ways[0]) + GIVES[1] * float(ways[1])
func rooms_kept() -> bool: return not (ways[0] and ways[1])


func why(winds: int) -> String:
	return MillLock.DONE if (gate if winds == WINDS_GATE else leaves[winds - WINDS_LEAF]) >= 1.0 else ""
func wind(winds: int, dt: float) -> void:
	if winds == WINDS_GATE: gate = minf(1.0, gate + dt / HEAVES)
	else: var k := winds - WINDS_LEAF; leaves[k] = minf(1.0, leaves[k] + dt / UNFOLDS)


func save() -> Dictionary: return {"ways": ways.duplicate(), "gate": snappedf(gate, 0.001), "leaves": leaves.map(func(v: float) -> float: return snappedf(v, 0.001))}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	return d is Dictionary and d.get("ways") is Array and d.ways.size() == 2 and d.ways.all(func(v: Variant) -> bool: return v is bool) and MillSim._num(d.get("gate")) and d.get("leaves") is Array and d.leaves.size() == LEAVES and d.leaves.all(MillSim._num)
func restore(d: Dictionary) -> void:
	for k in 2: ways[k] = d.ways[k]
	gate = clampf(d.gate, 0.0, 1.0); for k in LEAVES: leaves[k] = clampf(d.leaves[k], 0.0, 1.0)
