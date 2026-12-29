class_name MillBerth
extends RefCounted
## A place that lies still beside the ship, and how one gets over to it and back: where its own space is, where the ship sees it, how it lies to
## her, where hands take hold there, and what is gone round on the way. Rules only.

## How near its porch the ship's beam has one.
const NIGH := 6.0

var at: Vector3
var place: Vector3
var lies: Basis
var porch: Vector3
var takes: float
## One comes to it with the head another way up than aboard, and is turned with it on the way.
var turns := false
## Told from the ship: what is passed by on the way there, and when, as a part of the time.
var by: Array = []
var _inside: Callable

static var ALL := {
	MillVoyage.OUTER: MillBerth.new(MillKettle.AT, MillKettle.PLACE, MillKettle.LIES, MillKettle.PORCH, 32.0, MillKettle.within),
	MillVoyage.LAST: MillBerth.new(MillGate.AT, MillGate.PLACE, MillGate.LIE, MillGate.PORCH, 45.0, MillGate.within),
	MillVoyage.INNER: MillBerth.new(MillParasol.AT, MillParasol.PLACE, MillParasol.LIE, MillParasol.PORCH, 80.0, MillParasol.within, true, [[Vector3(110, 20, 430), 0.46], [MillParasol.PLACE + MillParasol.LIE * Vector3(10, 11, -38), 0.82]]),
}


func _init(at_: Vector3, place_: Vector3, lies_: Basis, porch_: Vector3, takes_: float, inside: Callable, turns_ := false, by_ := []) -> void: at = at_; place = place_; lies = lies_; porch = porch_; takes = takes_; _inside = inside; turns = turns_; by = by_


static func of(name: String) -> MillBerth: return ALL.get(name)
## The one a place is in, or null.
static func round(p: Vector3) -> MillBerth:
	for b: MillBerth in ALL.values(): if b._inside.call(p): return b
	return null


func outward(p: Vector3) -> Vector3: return place + lies * (p - at)
func inward(p: Vector3) -> Vector3: return at + lies.inverse() * (p - place)
