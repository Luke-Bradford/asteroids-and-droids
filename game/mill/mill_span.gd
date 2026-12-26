class_name MillSpan
extends RefCounted
## A line between two places out there: where it is so many metres along, which way it goes, and how near its ends hands can go. No
## pictures here.

## How near its two ends hands go.
const SHORT := Vector2(0.9, 1.0)

var a: Vector3
var b: Vector3
## How far it hangs out of true half way.
var bow: Vector3
var long: float


func _init(from: Vector3, to: Vector3, slack := Vector3.ZERO, metres := -1.0) -> void:
	a = from; b = to; bow = slack; long = metres
	if long < 0.0: var d := a.distance_to(b); long = d + 8.0 / 3.0 * bow.length_squared() / d if d > 0.01 else 0.0


func at(t: float) -> Vector3: var u := t / long if long > 0.0 else 0.0; return a.lerp(b, u) + bow * 4.0 * u * (1.0 - u)
func along(t: float) -> Vector3: var d := at(t + 0.05) - at(t - 0.05); return d.normalized() if d.length_squared() > 1e-8 else Vector3.RIGHT
## Where hands can go on it.
func first() -> float: return minf(SHORT.x, long * 0.5)
func last() -> float: return maxf(long - SHORT.y, long * 0.5)


## Off it at a right angle, as near to up as that goes.
func side(t: float) -> Vector3: var d := along(t); var up := Vector3.UP - d * d.y; return up.normalized() if up.length_squared() > 1e-4 else Vector3.BACK


## The metre of it nearest to a place.
func nearest(p: Vector3) -> float:
	if long <= 0.0: return 0.0
	var t := clampf((p - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0) * long
	for k in 4: t = clampf(t + (p - at(t)).dot(along(t)), 0.0, long)
	return t
