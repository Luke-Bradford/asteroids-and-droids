class_name MillSleeve
extends RefCounted
## A pair of sleeves: two hoops that belong together, small enough to carry. What goes in at the front of one comes out at the front of the
## other, some seconds late. What went in weighs on the hoop it went in by, the other is as much lighter, and out of balance the way between
## them narrows until as much has gone back. Rules only.

## Seconds from one to the other, and how far from its middle a hoop takes things when it is wide.
const LATE := 3.0
const RIM := 0.58
## Kilograms out of balance that would shut it, but for the least it can be; and how the way goes with that.
const SHUTS := 170.0
const LEAST := 0.06
## Nothing comes out slower than this, or nearer to the hoop.
const PUSH := 0.6
const CLEAR := 0.10
const NARROW := "It is too narrow for that."
## Most that one of them can hold on its way, and how fast anything may be going. Beyond that a save makes no sense.
const MANY := 64
const FAST := 200.0

## Where each stands. It is open to where its z points, and its back is shut.
var hoops: Array[Transform3D] = [Transform3D.IDENTITY, Transform3D(Basis.IDENTITY, Vector3(0, 0, 4))]
## Kilograms more that have gone in at the first than have come out of it.
var owes := 0.0
## On the way: {to, what, left, at (from the hoop it comes out of), turn, speed (as that hoop has it)}.
var coming: Array[Dictionary] = []


## 1 wide open, and hardly anything when it is far out of balance.
func wide() -> float: return maxf(LEAST, 1.0 - absf(owes) / SHUTS)
func rim() -> float: return RIM * wide()
## Kilograms more, or less, that a hoop weighs than it does by itself.
func bears(k: int) -> float: return owes if k == 0 else -owes


static func _flip() -> Basis: return Basis(Vector3.UP, PI)
## Something before the one, as it would be behind the other.
func through(k: int, t: Transform3D) -> Transform3D: return hoops[1 - k] * Transform3D(_flip(), Vector3.ZERO) * hoops[k].affine_inverse() * t
func turned(k: int, way: Vector3) -> Vector3: return hoops[1 - k].basis.orthonormalized() * (_flip() * (hoops[k].basis.orthonormalized().inverse() * way))


## Which hoop something has just gone into, going from here to there, or -1.
func met(from: Vector3, to: Vector3) -> int:
	for k in 2:
		var into := hoops[k].affine_inverse(); var a := into * from; var b := into * to; if a.z <= 0.0 or b.z > 0.0: continue
		var p := a.lerp(b, a.z / maxf(a.z - b.z, 0.000001)); if Vector2(p.x, p.y).length() < rim(): return k
	return -1


## Put something in at one of them: what it is, where it is, how fast it goes, how much there is of it and how far it reaches from its middle.
## Why not, or nothing.
func send(k: int, what: Variant, at: Transform3D, speed: Vector3, kg: float, big: float) -> String:
	if big > rim() or coming.size() >= MANY: return NARROW
	var here := Transform3D(_flip(), Vector3.ZERO) * hoops[k].affine_inverse() * at; var goes := _flip() * (hoops[k].basis.orthonormalized().inverse() * speed)
	coming.append({"to": 1 - k, "what": what, "left": LATE, "at": Vector3(here.origin.x, here.origin.y, CLEAR + big), "turn": here.basis.get_rotation_quaternion(), "speed": Vector3(goes.x, goes.y, maxf(goes.z, PUSH)).limit_length(FAST)})
	owes += kg if k == 0 else -kg; return ""


## What comes out in this time: {to, what, at, speed}, as the world has them.
func step(dt: float) -> Array[Dictionary]:
	var out: Array[Dictionary] = []; var still: Array[Dictionary] = []
	for c in coming:
		c.left -= dt; if c.left > 0.0: still.append(c); continue
		var h := hoops[c.to]; out.append({"to": c.to, "what": c.what, "at": h * Transform3D(Basis(c.turn as Quaternion), c.at), "speed": h.basis.orthonormalized() * (c.speed as Vector3)})
	coming = still; return out


func save() -> Dictionary:
	return {"owes": snappedf(owes, 0.01), "coming": coming.map(func(c: Dictionary) -> Array: return [c.to, c.what, c.left, [c.at.x, c.at.y, c.at.z], [c.turn.x, c.turn.y, c.turn.z, c.turn.w], [c.speed.x, c.speed.y, c.speed.z]])}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not _num(d.get("owes")) or absf(d.owes) > 1.0e5 or not d.get("coming") is Array or d.coming.size() > MANY: return false
	return d.coming.all(func(c: Variant) -> bool:
		if not c is Array or c.size() != 6 or not _num(c[0]) or not c[0] in [0, 1, 0.0, 1.0] or not _num(c[1]) or not _num(c[2]) or c[2] < 0.0 or c[2] > LATE: return false
		return _list(c[3], 3, 10.0) and _list(c[4], 4, 1.01) and Quaternion(c[4][0], c[4][1], c[4][2], c[4][3]).length() > 0.9 and _list(c[5], 3, FAST))
static func _num(v: Variant) -> bool: return (v is float or v is int) and is_finite(v)
static func _list(v: Variant, many: int, most: float) -> bool: return v is Array and v.size() == many and v.all(func(n: Variant) -> bool: return _num(n) and absf(n) <= most)
func restore(d: Dictionary) -> void:
	owes = d.owes; coming.clear()
	for c: Array in d.coming: coming.append({"to": int(c[0]), "what": int(c[1]), "left": float(c[2]), "at": Vector3(c[3][0], c[3][1], c[3][2]), "turn": Quaternion(c[4][0], c[4][1], c[4][2], c[4][3]).normalized(), "speed": Vector3(c[5][0], c[5][1], c[5][2])})
