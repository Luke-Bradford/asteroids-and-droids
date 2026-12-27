class_name MillFloe
extends RefCounted
## The clear ice that fills eight metres of the Kettle's long way. It took a hundred years to grow and is as hard as stone, but it is full of old
## flaws, and what is so cold cracks clean along them when one line of it is warmed. So it comes away in blocks, each as heavy as three people,
## and here that weighs nothing and still has to be stopped. Heat alone is no way through: see `melt`. Rules only.

## Blocks along the passage, up, and across; how wide one is; and where the first of them begins, from the sill of her hatch.
const MANY := Vector3i(13, 4, 4)
const SIZE := 0.6
const FROM := Vector3(14.1, 0.0, -17.775)
const KG := SIZE * SIZE * SIZE * MillIce.DENSE
const BLOCK := "IceBlock"
## Seconds of a cutter for each side by which a block is still held; and for one that is held by nothing.
const CLEFT := 1.3
const LEAST := 0.6
## The first and the last of the blocks that somebody is frozen into. Those come away in bits.
const HOLDS := [Vector3i(5, 0, 1), Vector3i(7, 2, 2)]
const SIDES: Array[Vector3i] = [Vector3i(-1, 0, 0), Vector3i(1, 0, 0), Vector3i(0, -1, 0), Vector3i(0, 1, 0), Vector3i(0, 0, -1), Vector3i(0, 0, 1)]
const HEX := "0123456789abcdef"

var full := PackedByteArray()
## What has been done already towards each, for those where anything has: how much of the way round it is cut, and how much of it heat has taken.
var worked := {}
## Goes up whenever a block goes, so that whoever draws them knows.
var turns := 0


func _init() -> void:
	full.resize(MANY.x * MANY.y * MANY.z); full.fill(1)
	# It did not grow flat. Along the roof and in the corners at either end some never came to be.
	for c: Vector3i in [Vector3i(0, 3, 0), Vector3i(0, 3, 1), Vector3i(0, 3, 2), Vector3i(0, 3, 3), Vector3i(0, 2, 3), Vector3i(1, 3, 2), Vector3i(1, 3, 3), Vector3i(12, 3, 0), Vector3i(12, 3, 1), Vector3i(12, 0, 0), Vector3i(12, 3, 2)]: full[number(c)] = 0


static func number(c: Vector3i) -> int: return c.x * MANY.y * MANY.z + c.y * MANY.z + c.z
static func cell(n: int) -> Vector3i: return Vector3i(n / (MANY.y * MANY.z), n / MANY.z % MANY.y, n % MANY.z)
static func is_one(c: Vector3i) -> bool: return c.x >= 0 and c.y >= 0 and c.z >= 0 and c.x < MANY.x and c.y < MANY.y and c.z < MANY.z
static func middle(n: int) -> Vector3: return FROM + (Vector3(cell(n)) + Vector3.ONE * 0.5) * SIZE
static func holds(n: int) -> bool: var c := cell(n); return c.clamp(HOLDS[0], HOLDS[1]) == c
## Which one is at a place, from her sill; -1 if none ever was there.
static func at(p: Vector3) -> int: var c := Vector3i(((p - FROM) / SIZE).floor()); return number(c) if is_one(c) else -1


func has(c: Vector3i) -> bool: return is_one(c) and full[number(c)] == 1
func left() -> int: return full.count(1)
## Can it be got at from anywhere? The ends of the passage are open. Its walls are not.
func bare(n: int) -> bool: var c := cell(n); return SIDES.any(func(d: Vector3i) -> bool: return _open(c + d))
func _open(c: Vector3i) -> bool: return c.y >= 0 and c.z >= 0 and c.y < MANY.y and c.z < MANY.z and not has(c)
## How many sides it is held by, ice or steel.
func held(n: int) -> int: var c := cell(n); return SIDES.filter(func(d: Vector3i) -> bool: return not _open(c + d)).size()


## A cutter at one for so long. True when it has come away.
func work(n: int, dt: float) -> bool:
	if n < 0 or n >= full.size() or full[n] == 0 or not bare(n): return false
	return _wears(n, Vector2(dt / maxf(LEAST, CLEFT * held(n)), 0.0))


func done(n: int) -> Vector2: return worked.get(n, Vector2.ZERO)
## Kilograms of it there are.
func weighs() -> float:
	var gone := 0.0; for n: int in worked: gone += worked[n].y
	return (left() - gone) * KG


func _wears(n: int, much: Vector2) -> bool:
	var to := done(n) + much; worked[n] = to; if to.x < 1.0 and to.y < 1.0 - 1.0e-9: return false
	worked.erase(n); full[n] = 0; turns += 1; return true


## So much driven off by heat from the ones nearest to a place. How many went altogether.
func melt(kg: float, near: Vector3) -> int:
	var went := 0; var more := kg
	while more > 1.0e-9:
		var n := nearest(near); if n < 0: break
		var some := minf(more, KG * (1.0 - done(n).y)); more -= some; if _wears(n, Vector2(0.0, some / KG)): went += 1
	return went
## The nearest that can be got at.
func nearest(p: Vector3) -> int:
	var best := -1; var far := INF
	for n in full.size(): if full[n] == 1 and bare(n): var d := middle(n).distance_squared_to(p); if d < far: far = d; best = n
	return best


## Is there a way through that is so many blocks high? One across is enough. It may wander.
func through(high: int) -> bool:
	var fits := func(c: Vector3i) -> bool: return range(high).all(func(j: int) -> bool: return c.y + j < MANY.y and not has(c + Vector3i(0, j, 0)))
	var seen := {}; var todo: Array[Vector3i] = []
	for y in MANY.y: for z in MANY.z: var c := Vector3i(0, y, z); if fits.call(c): todo.append(c); seen[c] = true
	while not todo.is_empty():
		var c: Vector3i = todo.pop_back(); if c.x == MANY.x - 1: return true
		for d in SIDES: var to := c + d; if is_one(to) and not seen.has(to) and fits.call(to): seen[to] = true; todo.append(to)
	return false


func save() -> Dictionary:
	var out := ""; for n in range(0, full.size(), 4): out += HEX[full[n] | full[n + 1] << 1 | full[n + 2] << 2 | full[n + 3] << 3]
	var some := {}; for n: int in worked: some[str(n)] = [snappedf(worked[n].x, 0.001), snappedf(worked[n].y, 0.00001)]
	return {"full": out, "worked": some}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not d.get("full") is String or (d.full as String).length() * 4 != MANY.x * MANY.y * MANY.z or not d.get("worked") is Dictionary: return false
	for c in d.full as String: if c not in HEX: return false
	for k: Variant in d.worked: if not str(k).is_valid_int() or int(str(k)) < 0 or int(str(k)) >= MANY.x * MANY.y * MANY.z or not d.worked[k] is Array or d.worked[k].size() != 2 or not d.worked[k].all(MillSim._num): return false
	return true


func restore(d: Dictionary) -> void:
	var was := full.duplicate(); for n in full.size(): full[n] = HEX.find(d.full[n / 4]) >> (n % 4) & 1
	worked = {}; for k: Variant in d.worked: var n := int(str(k)); if full[n] == 1: worked[n] = Vector2(clampf(d.worked[k][0], 0.0, 0.999), clampf(d.worked[k][1], 0.0, 0.999))
	if full != was: turns += 1
