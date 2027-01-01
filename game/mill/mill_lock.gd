class_name MillLock
extends RefCounted
## The crew's own way in and out, and the wheel that winds the great door from their side. No power goes to any of it. One shaft works
## both of the lock's doors, cut so that one is home before the other starts, with the air let out or in between. No pictures here.

## Seconds of winding from one door wide open to the other.
const TAKES := 13.0
## The grease of a hundred years is worked through by the time somebody has been out: from then on it turns so much lighter.
const EASED := 2.0
## How far either way of the middle the shaft turns with both doors home: all that moves there is air.
const SHUT := 0.36
## Seconds to wind the great door the whole way, and how much of that it takes before the ship's own bolts are drawn.
const HEAVES := 34.0
## Every wheel: where it stands, which way it faces, and what it winds. -1 is the door to the outside, 1 the door to the garden, 0 the great
## door, 2 the tender's hatch, 9 the letting door at Long Tom, 10 the aft plug, and
## 11 and 12 the Kettle's hatch and her inner door, from either side, 13 the gate to her hold, and 14 to 21 her leaves.
const WHEELS: Array = [
	[Vector3(23.05, 0, 117.80), 90.0, -1], [Vector3(20.05, 0, 116.72), 180.0, -1], [Vector3(15.75, 0, 116.72), 180.0, 1], [Vector3(12.95, 0, 117.22), -90.0, 1], [Vector3(5.6, 0, 98.6), 0.0, 0],
	[Vector3(96.55, 138.03, 167.65), -90.0, 2],
	[Vector3(5.6, 0, 150.5), -90.0, 3], [Vector3(2.25, -9, 137.2), 90.0, 4], [Vector3(2.25, -9, 143.3), 90.0, 5], [Vector3(2.25, -9, 149.4), 90.0, 6],
	[Vector3(2.2, -9, 186.32), 90.0, 7], [Vector3(3.15, -9, 220.1), 90.0, 8],
	[MillTurn.STILL + Vector3(7.2, -122, 2.9), -90.0, 9],
	[Vector3(-3.2, -9, 220.1), -90.0, 10],
	[MillKettle.AT + Vector3(0.90, 0, 0.0), 0.0, 11], [MillKettle.AT + Vector3(-0.90, 0, 0.0), 180.0, 11], [MillKettle.AT + Vector3(-0.90, 0, -12.0), 0.0, 12], [MillKettle.AT + Vector3(-0.90, 0, -12.2), 180.0, 12],
	[MillKettle.AT + Vector3(53.76, 0, -17.62), -90.0, 13],
	[MillKettle.AT + Vector3(63.15, 0, -24.42), 0.0, 14], [MillKettle.AT + Vector3(77.15, 0, -24.42), 0.0, 15], [MillKettle.AT + Vector3(91.15, 0, -24.42), 0.0, 16], [MillKettle.AT + Vector3(105.15, 0, -24.42), 0.0, 17],
	[MillKettle.AT + Vector3(63.15, 0, -8.73), 180.0, 18], [MillKettle.AT + Vector3(77.15, 0, -8.73), 180.0, 19], [MillKettle.AT + Vector3(91.15, 0, -8.73), 180.0, 20], [MillKettle.AT + Vector3(105.15, 0, -8.73), 180.0, 21],
]
const LETTING := 9
## Said of a wheel that has nothing more to wind.
const DONE := "It is open."
## Where a hand goes on a wheel, from its foot.
const RIM := Vector3(0, 1.12, 0.30)

## -1 the outer door is open, 1 the inner. It was left with both shut and the air in.
var wound := SHUT
## Somebody stands in the way of the outer door, or of the inner.
var blocked: Array[bool] = [false, false]
## How far the boat's cloth is out over the outer door: with that on there is air on both sides of it, and it stands open behind a curtain.
var cloth := 0.0


static func grip(k: int) -> Vector3: return (WHEELS[k][0] as Vector3) + Basis(Vector3.UP, deg_to_rad(WHEELS[k][1])) * RIM
func outer() -> float: return maxf(clampf((-wound - SHUT) / (1.0 - SHUT), 0.0, 1.0), smoothstep(0.7, 1.0, cloth))
func inner() -> float: return clampf((wound - SHUT) / (1.0 - SHUT), 0.0, 1.0)
## How much of the garden's air is in the lock, 0 to 1.
func air() -> float: return clampf(wound / SHUT * 0.5 + 0.5, 0.0, 1.0)


## Why this wheel will not turn, or nothing.
func why(s: MillSim, k: int) -> String:
	var to: int = WHEELS[k][2]
	if to == 2: return s.tender.why()
	if to == MillWheels.HATCH: return DONE if s.wheels.hatch >= 1.0 else ""
	if to == LETTING: return s.pot.why()
	if to >= MillAft.WINDS_GATE: return s.kettle.aft.why(to)
	if to >= MillKettle.WINDS_HATCH: return s.kettle.why(MillKettle.way_of(to))
	if to == MillVoyage.PLUG: return s.voyage.why(s)
	if to >= MillFire.COVER: return s.fire.why(s, to)
	if to >= MillWheels.STOP: return s.wheels.why(s, to - MillWheels.STOP)
	if to == 0:
		if s.open >= 1.0: return DONE
		return "" if s.clear("car2") else "Something stands against it, on the other side."
	if to < 0 and cloth > 0.0: return "There is somebody's cloth over it."
	if wound == to: return DONE
	return "Something is in the doorway." if (to > 0 and outer() > 0.0 and blocked[0]) or (to < 0 and inner() > 0.0 and blocked[1]) else ""


## Wind a wheel for so long. Why not, or nothing.
func turn(s: MillSim, k: int, dt: float) -> String:
	var no := why(s, k); if no != "": return no
	var to: int = WHEELS[k][2]; if to == 2: return s.tender.wind(s, dt)
	if to == MillWheels.HATCH: s.wheels.open(s, dt); return ""
	if to == LETTING: return s.pot.open(s, dt)
	if to >= MillAft.WINDS_GATE: s.kettle.aft.wind(to, dt); return ""
	if to >= MillKettle.WINDS_HATCH: s.kettle.wind(MillKettle.way_of(to), dt); return ""
	if to == MillVoyage.PLUG: return s.voyage.wind(s, dt)
	if to >= MillFire.COVER: return s.fire.wind(s, to, dt)
	if to >= MillWheels.STOP: return s.wheels.wind(s, to - MillWheels.STOP, dt)
	if to != 0: wound = move_toward(wound, to, dt * 2.0 / TAKES * (EASED if s.flags.has("rock") else 1.0)); return ""
	s.open = minf(1.0, s.open + dt / HEAVES); if s.open >= 1.0: s.wide()
	return ""
