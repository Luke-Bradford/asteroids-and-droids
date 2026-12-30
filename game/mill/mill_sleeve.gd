class_name MillSleeve
extends RefCounted
## A pair of sleeves: two hoops that belong together, small enough to carry. What goes in at the front of one comes out at the front of the
## other, some seconds late. What went in weighs on the hoop it went in by, and the other is as much lighter once it has come out there. Out of
## balance a hoop's way in narrows, until as much has gone back. Rules only.

const KIND := "Sleeve"
## Where a thing is kept that is on its way.
const IN := "sleeve"
## Kilograms a hoop is by itself. A droid weighs what its shape does, and as a walker or a climber reaches so far from its middle.
const KG := 25.0
const WALKER := 0.44
const CLIMBER := 0.20
## Seconds from one to the other, and how far from its middle a hoop takes things when it is wide.
const LATE := 3.0
const RIM := 0.58
## Kilograms out of balance that would shut it, but for the least it can be.
const SHUTS := 400.0
const LEAST := 0.06
## Nothing comes out slower than this, or nearer to the hoop, and what is this near and going in is in.
const PUSH := 0.6
const CLEAR := 0.10
const NIGH := 0.05
const NARROW := "It is too narrow for that."
## Most that one of them can hold on its way, and how fast anything may be going. Beyond that a save makes no sense.
const MANY := 64
const FAST := 200.0

## Which things they are, or -1 where there are none.
var ids: Array[int] = [-1, -1]
## Where each stands. It is open to where its z points, and its back is shut.
var hoops: Array[Transform3D] = [Transform3D.IDENTITY, Transform3D(Basis.IDENTITY, Vector3(0, 0, 4))]
## Kilograms more that have gone in at each than have come out of it.
var bears: Array[float] = [0.0, 0.0]
## Do its feet, or the plate of its back, hold to steel where it was set? Then it neither falls nor rises.
var set_: Array[bool] = [false, false]
## On the way: {to, what, kg, left, at (from the hoop it comes out of), turn, speed (as that hoop has it)}. A droid is what -1 - which.
var coming: Array[Dictionary] = []
## What has come and has had no room to stand in yet: kept with the rest, so that it is not lost with the ship put away.
var waits: Array[Dictionary] = []


func there() -> bool: return ids[0] >= 0 and ids[1] >= 0
func which(id: int) -> int: return ids.find(id) if id >= 0 else -1
## Which of them has been set down just there, or -1.
func stands_at(p: Vector3) -> int:
	for k in 2: if set_[k] and hoops[k].origin.distance_to(p) < 0.3: return k
	return -1
## 1 wide open, and hardly anything when it is far out of balance.
func wide(k: int) -> float: return maxf(LEAST, 1.0 - absf(bears[k]) / SHUTS)
func rim(k: int) -> float: return RIM * wide(k)
## What a hoop weighs just now. Less than nothing falls upward.
func weighs(k: int) -> float: return KG + bears[k]


static func _flip() -> Basis: return Basis(Vector3.UP, PI)
## Something before the one, as it would be behind the other.
func through(k: int, t: Transform3D) -> Transform3D: return hoops[1 - k] * Transform3D(_flip(), Vector3.ZERO) * hoops[k].affine_inverse() * t
func turned(k: int, way: Vector3) -> Vector3: return hoops[1 - k].basis.orthonormalized() * (_flip() * (hoops[k].basis.orthonormalized().inverse() * way))


## Is something with its middle here, which reaches so far toward the hoop and goes this way (as the hoop sees it go), just going in?
func takes(k: int, at: Vector3, reach: float, speed: Vector3) -> bool:
	var p := hoops[k].affine_inverse() * at; return p.z > 0.0 and p.z < reach + NIGH and speed.dot(hoops[k].basis.z) < 0.0 and Vector2(p.x, p.y).length() < RIM


## Put something in at one of them: what it is, where it is, how fast it goes, how much there is of it and how far it reaches from its middle.
## Why not, or nothing.
func send(k: int, what: int, at: Transform3D, speed: Vector3, kg: float, big: float) -> String:
	if big > rim(k) or coming.size() + waits.size() >= MANY: return NARROW
	var here := Transform3D(_flip(), Vector3.ZERO) * hoops[k].affine_inverse() * at; var goes := _flip() * (hoops[k].basis.orthonormalized().inverse() * speed); var off := Vector2(here.origin.x, here.origin.y).limit_length(maxf(RIM - big, 0.0))
	coming.append({"to": 1 - k, "what": what, "kg": kg, "left": LATE, "at": Vector3(off.x, off.y, CLEAR + big), "turn": here.basis.get_rotation_quaternion(), "speed": Vector3(goes.x, goes.y, maxf(goes.z, PUSH)).limit_length(FAST)})
	bears[k] += kg; return ""


## What comes out in this time: {to, what, at, speed}, as the world has them.
func step(dt: float) -> Array[Dictionary]:
	var out: Array[Dictionary] = []; var still: Array[Dictionary] = []
	for c in coming:
		c.left -= dt; if c.left > 0.0: still.append(c); continue
		var h := hoops[c.to]; bears[c.to] -= c.kg; out.append({"to": c.to, "what": c.what, "at": h * Transform3D(Basis(c.turn as Quaternion), c.at), "speed": h.basis.orthonormalized() * (c.speed as Vector3)})
		waits.append(c.merged({"kg": 0.0, "left": 0.0}, true))
	coming = still; return out


## What came has been given its place.
func placed(what: int) -> void: waits = waits.filter(func(c: Dictionary) -> bool: return c.what != what)


static func reach_of(shape: String) -> float: return CLIMBER if shape == "climber" else WALKER


## Whoever is on the way: how much of the way is left, or -1.
func left(what: int) -> float:
	for c in coming: if c.what == what: return c.left
	return -1.0


func save() -> Dictionary:
	return {"ids": ids, "bears": bears, "set": set_, "coming": (coming + waits).map(func(c: Dictionary) -> Array: return [c.to, c.what, c.kg, c.left, [c.at.x, c.at.y, c.at.z], [c.turn.x, c.turn.y, c.turn.z, c.turn.w], [c.speed.x, c.speed.y, c.speed.z]])}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not _list(d.get("bears"), 2, 1.0e5) or not _list(d.get("ids"), 2, 1.0e9) or not d.get("coming") is Array or d.coming.size() > MANY or not d.get("set") is Array or d.set.size() != 2 or not d.set.all(func(b: Variant) -> bool: return b is bool): return false
	if d.ids.any(func(n: Variant) -> bool: return n != floorf(n) or n < -1) or (d.ids[0] == d.ids[1] and d.ids[0] != -1) or (d.ids[0] == -1) != (d.ids[1] == -1): return false
	return d.coming.all(func(c: Variant) -> bool:
		if not c is Array or c.size() != 7 or not _num(c[0]) or not int(c[0]) in [0, 1] or not _num(c[1]) or c[1] < -2 or not _num(c[2]) or absf(c[2]) > 1.0e4 or not _num(c[3]) or c[3] < 0.0 or c[3] > LATE: return false
		return _list(c[4], 3, 10.0) and _list(c[5], 4, 1.01) and Quaternion(c[5][0], c[5][1], c[5][2], c[5][3]).length() > 0.9 and _list(c[6], 3, FAST))
static func _num(v: Variant) -> bool: return (v is float or v is int) and is_finite(v)
static func _list(v: Variant, many: int, most: float) -> bool: return v is Array and v.size() == many and v.all(func(n: Variant) -> bool: return _num(n) and absf(n) <= most)
func restore(d: Dictionary) -> void:
	coming.clear(); waits.clear(); for k in 2: ids[k] = int(d.ids[k]); bears[k] = float(d.bears[k]); set_[k] = d.set[k]
	for c: Array in d.coming: coming.append({"to": int(c[0]), "what": int(c[1]), "kg": float(c[2]), "left": float(c[3]), "at": Vector3(c[4][0], c[4][1], c[4][2]), "turn": Quaternion(c[5][0], c[5][1], c[5][2], c[5][3]).normalized(), "speed": Vector3(c[6][0], c[6][1], c[6][2])})
