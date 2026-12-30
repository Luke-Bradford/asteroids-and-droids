class_name MillRing
extends RefCounted
## The switch of the Turnstile's ring, its twelfth length: a stretch that lets current in while it is warm and shuts it in when it is cold.
## The sun warms it; a blind on a bar keeps the sun off. The bar is pushed out along its rail and does not go back. Rules only.

## How far the bar goes, what it weighs with its blind, and how it slows by itself, metres a second a second.
const LONG := 72.0
const KG := 900.0
const DRAGS := 0.034
## How fast one droid that leans on it walks it along, how quickly it takes to that, and for how long a lean counts once told of.
const WALKS := 0.65
const TAKES := 0.6
const LEANS := 0.45
## What kicks it harder than this is not believed.
const HARDEST := 4000.0
## How warm it is in full sun where it lies, and below what it carries current with no loss; and seconds, in full shade, from the one to 90 K.
const SUNNY := 163.0
const COLD := 92.0
const NIGHTS := 1.3 * 86400.0
const FEW := 600.0

## Where it is, told from the weigh house: the middle of the ring, which way its foot is, which way it faces the sun, and how far out its twelve
## straight lengths lie. The twelfth is the foot, and runs along x.
const MIDDLE := Vector3(0, 55, 187)
const FOOT := Vector3(0, -0.7733, -0.6340)
const FACES := Vector3(0, 0.6340, -0.7733)
const MANY := 12
const OUT_BY := 144.9
const SIDE := 77.6
const ROUND := 4.5
## The blinds stand so far off, toward the sun; the bar's lower end has a plate to push at, over a walk.
const OFF := 6.0
const FROM_X := -35.0
const PLATE := Vector3(0.16, 1.5, 1.5)
## Where one stands to push: how near the plate, and how high the walk is.
const BY := 1.3
const WALK_Y := -57.0
const WALK_Z := 86.3
## The strap's clamp, at the end where the roller is.
const CLAMP := Vector3(-39.4, WALK_Y + 1.15, 85.0)
## What one takes hold of to let it go: the red handle on top, clear of the seat for a hoop that stands before it.
const HANDLE := CLAMP + Vector3(-0.22, 0.56, 0)
## Where hoops go so that what the ship gives gets here: out from the great plant's last coil, below its leads, and on the post the strap was made fast to.
static func post(k: int) -> Transform3D:
	if k == 0: return Transform3D(Basis(Vector3(0, 0, -1), Vector3.UP, Vector3(1, 0, 0)), MillFire.hoop(MillFire.HOOPS - 1) + Vector3(3.05, 1.02, 0))
	return Transform3D(Basis.IDENTITY, MillGate.AT + Vector3(CLAMP.x, CLAMP.y - 0.20, CLAMP.z + 0.46))
## What on it is a hoop, and which way its mouth looks along the rail.
const NOBODY := -1

var along := 0.0
var fast := 0.0
var kelvin := SUNNY
## What carries the current round it meanwhile, until somebody undoes it.
var strap := true
var rider := NOBODY
## Which hoop stands on the great plant's last coil, and which on the post where the strap was.
var posts: Array[int] = [NOBODY, NOBODY]
var looks := -1.0
var _leans: Array[float] = [0.0, 0.0]


## One of the lengths, from the foot round: its middle, the way it runs, and the way out from the ring's middle.
static func length(k: int) -> Transform3D:
	var a := TAU * k / MANY; var out := FOOT * cos(a) + Vector3.RIGHT * sin(a); var runs := Vector3.RIGHT * cos(a) - FOOT * sin(a); return Transform3D(Basis(runs, FACES, runs.cross(FACES)), MIDDLE + out * OUT_BY)


## The middle of the plate just now; and where a hoop sits on it.
static func plate_at(far: float) -> Vector3: return Vector3(FROM_X + far, WALK_Y + 0.15 + PLATE.y * 0.5, WALK_Z)
func plate() -> Vector3: return plate_at(along)
func seat() -> Transform3D: return Transform3D(Basis(Vector3(0, 0, -looks), Vector3.UP, Vector3(looks, 0, 0)), plate() + Vector3(looks * (PLATE.x * 0.5 + 0.142), 0, 0))
## Is that before the plate, on the side one pushes from?
func by(p: Vector3) -> bool: var d := p - plate(); return d.x < 0.0 and d.x > -BY and absf(d.z) < 1.2 and absf(d.y) < 1.6


func shade() -> float: return along / LONG
func out() -> bool: return along >= LONG
## Cold enough to carry: then the strap has nothing to carry, and hangs.
func cold() -> bool: return kelvin < COLD


## Somebody leans on the bar, and is believed for a moment.
func lean(who: int) -> void: _leans[who] = LEANS
## Something is thrown off it, or against it: so much along the rail, in newton seconds.
func kick(by: float) -> void: if is_finite(by): fast = maxf(0.0, fast + clampf(by, -HARDEST, HARDEST) / KG)


## What the ship gives comes out where it is wanted.
func fed() -> bool: return posts[0] >= 0 and posts[1] >= 0


## Undo the strap. Why not, or nothing.
func undo() -> String:
	if not strap: return "It is off."
	if not cold(): return "It does not stir."
	strap = false; return ""


func step(dt: float) -> void:
	var pace := 0.0; var left := minf(dt, 1.0)
	for k in 2: pace += WALKS * float(_leans[k] > 0.0); _leans[k] = maxf(0.0, _leans[k] - dt)
	fast = move_toward(fast, pace, TAKES * left) if fast < pace else maxf(pace, fast - DRAGS * left)
	along = minf(LONG, along + fast * left); if out(): fast = 0.0
	# What the sun gives it less what it gives the dark, which goes by the fourth power of how warm it is.
	var by := 3.0 * NIGHTS / (pow(90.0, -3.0) - pow(SUNNY, -3.0)); var rest := dt
	while rest > 0.0: var a := minf(rest, FEW); kelvin += (pow(SUNNY, 4.0) * (1.0 - shade()) - pow(kelvin, 4.0)) / by * a; rest -= a
	kelvin = clampf(kelvin, 20.0, SUNNY)


func save() -> Dictionary: return {"along": along, "fast": fast, "kelvin": kelvin, "strap": strap, "rider": rider, "looks": looks, "posts": posts.duplicate()}
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not d.get("strap") is bool or not MillSim._num(d.get("rider")) or not int(d.rider) in [-1, 0, 1] or not MillSim._num(d.get("looks")) or absf(d.looks) != 1.0 or not d.get("posts") is Array or d.posts.size() != 2 or not d.posts.all(func(n: Variant) -> bool: return MillSim._num(n) and int(n) in [-1, 0, 1]) or (d.posts[0] == d.posts[1] and d.posts[0] >= 0): return false
	for q: Array in [["along", 0.0, LONG], ["fast", 0.0, 50.0], ["kelvin", 20.0, SUNNY]]: if not MillSim._num(d.get(q[0])) or d[q[0]] < q[1] or d[q[0]] > q[2]: return false
	return true
func restore(d: Dictionary) -> void: along = d.along; fast = d.fast; kelvin = d.kelvin; strap = d.strap; rider = int(d.rider); looks = float(d.looks); for k in 2: posts[k] = int(d.posts[k])
