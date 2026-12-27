class_name MillKettle
extends RefCounted
## The Kettle, an ice hauler grown shut from the inside: as much of her as there is so far, a passage and the mess at the end of it. What is
## padded for people to live among takes hardly any ice, for foam holds no cold. What is bare steel, and goes through to the hull, drinks it.
## Rules only. See docs/superpowers/specs/2026-12-27-the-cold.md.

## Where the sill of her hatch is, a long way from everything else; and all of her there is, from there.
const AT := Vector3(3000, 0, -3000)
const HULL := AABB(Vector3(-8, -6, -26), Vector3(48, 14, 34))
const PASSAGE := AABB(Vector3(-1.2, 0, -12), Vector3(2.4, 2.5, 12))
const MESS := AABB(Vector3(-3.5, 0, -19.2), Vector3(7, 2.8, 7))
## Out of the side of the mess, along +x, always open: thirty metres of bare steel, some of it full of ice.
const LONG_WAY := AABB(Vector3(3.9, 0, -17.775), Vector3(30, 2.4, 2.4))
const MOUTH := 2.0
## How far from there anything can still be said to be somewhere.
const REACH := 200.0
## Her time runs so many times faster than the ship's, for hot steel and for ice alike. By the ship's own clock it would be most of an hour
## before a length from the mould had opened a door.
const HASTE := 16.0
const EVERY := 0.25
## What a square metre of anything gives off, watts, over how warm it is four times over.
const GLOWS := 5.67e-8
## How warm it all is, left to itself; and what looks out at nothing but the dark. Within so many degrees of that nothing goes on.
const STILL := 125.0
const DARK := 95.0
const RESTS := 3.0
enum {PADS, DECK, HATCH, DOOR, WALLS, WINDOW, STEEL, BLOCKS}
## (Of the great block only a patch warms while a slug cools: a metre and a half of the face, and ten centimetres into it.)
## Each thing ice can sit on: which room, where its middle is, which way it looks, how many square metres, how many joules a kelvin it holds, how
## many watts a kelvin go through it, to what, and the kilograms on it as she is found.
const FACES: Array = [
	[0, Vector3(0, 1.4, -6), Vector3.ZERO, 92.0, 1.6e5, 30.0, STILL, 0.2],
	[0, Vector3(0, 0, -6), Vector3.UP, 26.0, 3.5e5, 40.0, STILL, 0.2],
	[0, Vector3(0, 1.15, 0), Vector3.FORWARD, 1.7, 3.0e5, 900.0, STILL, 0.1],
	[0, Vector3(0, 1.10, -12), Vector3.BACK, 1.7, 3.0e4, 4.0, STILL, 0.0],
	[1, Vector3(0, 1.4, -15.7), Vector3.ZERO, 150.0, 2.6e5, 50.0, STILL, 4.0],
	[1, Vector3(0, 1.5, -19.2), Vector3.BACK, 2.6, 4.0e5, 1400.0, DARK, 6.0],
	[2, Vector3(9, 1.2, -16.575), Vector3.ZERO, 180.0, 5.0e6, 700.0, STILL, 5.0],
	[2, Vector3(14.1, 1.2, -16.575), Vector3.LEFT, 5.76, 1.6e5, 20.0, STILL, 0.0],
]
## The two ways through. A leaf slides across each, and hoar on it grows into the seam it slides in: a skin so thick fills that, and with more
## than so much of it there the leaf will not budge.
const WAYS: Array[int] = [HATCH, DOOR]
const SKIN := 0.006
const PASSES := 0.5
## How much of one is on the inner door as she is found.
const FOUND := 0.85
## How much of a way is open to vapour with the leaf home and nothing in the seam.
const SEAM := 0.02
## What her wheels wind, in MillLock.WHEELS.
const WINDS_HATCH := 11
const WINDS_DOOR := 12
## Seconds of winding to put a leaf aside. A spring brings it back, as on any ship, when nobody has touched the wheel for so long, and takes so
## long about it. It stops for whatever is in the way.
const OPENS := 4.0
const WAITS := 7.0
const SWINGS := 3.0
## A leaf is so wide and so high, and what is as near as this to the plane of it is in its way.
const LEAF := Vector2(0.5, 2.1)
const NEAR := 0.45
## The padding is faced with foil, and throws so much of what falls on it back at each door, wherever in the passage it came from.
const FOILS := 0.035
## What a cutter takes off a skin, kilograms a second, down to the last that is left round the rim. Hoar is mostly nothing and comes away in
## handfuls. What has had a hundred years to grow is clear, and as hard as stone.
const CHIPS := 0.3
const CLEARS := 0.04
const RIM := 0.25
const STUCK := "Frozen in."

var ice := MillIce.new()
var floe := MillFloe.new()
## How far aside each leaf is, the hatch and the door, and how long since anybody wound it.
var leaf: Array[float] = [0.0, 0.0]
var idle: Array[float] = [0.0, 0.0]
var _due := 0.0
## Joules that have fallen on each face since the ice was last gone into.
var _fell := PackedFloat64Array()


func _init() -> void:
	_fell.resize(FACES.size())
	for box: AABB in [PASSAGE, MESS, LONG_WAY]: ice.room(box.get_volume())
	for f: Array in FACES: var one := ice.face(f[0], f[3], STILL, f[7]); one.holds = f[4]; one.leaks = f[5]; one.behind = f[6]; one.warm = f[6]
	ice.way(0, MillIce.OUTSIDE, FACES[HATCH][3], SEAM); ice.way(0, 1, FACES[DOOR][3], SEAM); ice.faces[DOOR].ice = SKIN * FOUND * FACES[DOOR][3] * MillIce.DENSE
	ice.faces[HATCH].white = 1.0; ice.way(1, 2, MOUTH); ice.faces[BLOCKS].ice = floe.weighs()


static func within(p: Vector3) -> bool: return HULL.has_point(p - AT)
static func room_of(p: Vector3) -> int: return 2 if p.x - AT.x > LONG_WAY.position.x else 1 if p.z - AT.z < PASSAGE.position.z else 0
## How much of a way is grown over, 0 to 1.
func over(k: int) -> float: return clampf(ice.faces[k].thick() / SKIN, 0.0, 1.0)
## Is its leaf held by that?
func shut(k: int) -> bool: return over(k) > PASSES and leaf[WAYS.find(k)] <= 0.0


## Why the wheel of a way will not turn, or nothing.
func why(k: int) -> String:
	if shut(k): return STUCK
	return MillLock.DONE if leaf[WAYS.find(k)] >= 1.0 else ""
## What is still on a leaf is scraped off as it goes in between its plates.
func wind(k: int, dt: float) -> void:
	var w := WAYS.find(k); var much := dt / OPENS; ice.faces[PADS].ice += ice.cut(ice.faces[k], ice.faces[k].ice * minf(1.0, much / maxf(1.0 - leaf[w], 0.001))); idle[w] = 0.0; leaf[w] = minf(1.0, leaf[w] + much)
## The same, by what a wheel says that it winds.
static func way_of(winds: int) -> int: return HATCH if winds == WINDS_HATCH else DOOR


## Is anybody or anything in the way of a leaf?
func _barred(s: MillSim, w: int) -> bool:
	var at := AT + Vector3(0, 0, FACES[WAYS[w]][1].z); var gap := AABB(at - Vector3(LEAF.x, 0.2, NEAR), Vector3(LEAF.x * 2.0, LEAF.y + 0.2, NEAR * 2.0))
	if s.about.any(func(p: Vector3) -> bool: return gap.has_point(p)): return true
	for n: int in s.items:
		var i: Dictionary = s.items[n]; if i.where != "world" or not within(i.at): continue
		if gap.has_point(i.at): return true
		if i.has("steel"): for p: Vector3 in _along(i): if gap.has_point(p): return true
	return false


## Places along every part of a steel, half a metre apart at most.
static func _along(i: Dictionary, hot := false) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for p: Dictionary in i.steel.parts:
		if hot and not p.has("hot"): continue
		var many := maxi(1, ceili(p.l / 0.5)); var way: Vector3 = (p.turn as Quaternion) * Vector3.RIGHT * p.l
		for k in many: out.append((i.at as Vector3) + (i.turn as Quaternion) * ((p.at as Vector3) + way * ((k + 0.5) / many - 0.5)))
	return out


## How much of what a hot thing gives off falls on each face. What it does not fall on in particular goes into the padding round it.
func shares(at: Vector3) -> PackedFloat64Array:
	var out := PackedFloat64Array(); out.resize(FACES.size()); var room := room_of(at); var p := at - AT; var left := 1.0
	for k in FACES.size():
		if k == BLOCKS and room == 2: out[k] = _seen_by(p); left -= out[k]; continue
		var f: Array = FACES[k]; if f[2] == Vector3.ZERO or (f[0] != room and k != DOOR): continue
		var d: Vector3 = p - f[1]; var far := maxf(d.length(), 0.05)
		# A long floor takes a good quarter of it from close by. The rest are seen as discs, whole or from the side.
		var sees := 0.28 / maxf(1.0, p.y) if k == DECK else absf((d / far).dot(f[2])) * 0.5 * (1.0 - far / sqrt(far * far + f[3] / PI)); out[k] = sees; left -= sees
	left = maxf(0.0, left)
	if room == 0: for k: int in WAYS: out[k] += left * FOILS
	out[[PADS, WALLS, STEEL][room]] += left * (1.0 - FOILS * 2.0 * float(room == 0)); return out


## How much of what a hot thing gives off falls on the clear ice: by how near the nearest block is, and that there is a whole wall of them.
func _seen_by(p: Vector3) -> float:
	var n := floe.nearest(p); if n < 0: return 0.0
	var d := maxf(0.05, p.distance_to(MillFloe.middle(n)) - MillFloe.SIZE * 0.5); return 0.5 * (1.0 - d / sqrt(d * d + FACES[BLOCKS][3] / PI))


## A cutter at one of the blocks. When it comes away there is a block to be got out of the way, unless somebody was in it.
func hew(s: MillSim, n: int, dt: float) -> int:
	if not floe.work(n, dt): return -1
	ice.faces[BLOCKS].ice = floe.weighs(); var id := -1
	if not MillFloe.holds(n): id = s.add(MillFloe.BLOCK, AT + MillFloe.middle(n))
	s._say("hewn", {"at": AT + MillFloe.middle(n)}); return id


## Is there anything to work out: something hot, a leaf aside, or a face that has not cooled yet?
func _stirs(any_hot: bool) -> bool: return any_hot or leaf[0] > 0.0 or leaf[1] > 0.0 or range(FACES.size()).any(func(k: int) -> bool: return ice.faces[k].warm > FACES[k][6] + RESTS)


## So long by the ship's clock.
func step(s: MillSim, dt: float) -> void:
	for w in 2:
		if leaf[w] <= 0.0: continue
		idle[w] += dt; if idle[w] > WAITS and not _barred(s, w): leaf[w] = maxf(0.0, leaf[w] - dt / SWINGS); if leaf[w] == 0.0: s._say("latched", {"which": w})
	var any := false; var hot: Array[Array] = []
	for n: int in s.items:
		var i: Dictionary = s.items[n]; if not i.has("steel") or i.where != "world" or not within(i.at) or MillSteel.hottest(i.steel) <= 0.0: continue
		any = true; var spots := _along(i, true); var gave := MillSteel.dims(i.steel, dt * HASTE) / spots.size()
		for p in spots: var to := shares(p); hot.append([p, gave / (dt * HASTE)]); for k in to.size(): _fell[k] += to[k] * gave
	_cools(s, dt, hot)
	if not _stirs(any): _due = 0.0; return
	_due += dt; if _due < EVERY: return
	var held: Array[bool] = [shut(HATCH), shut(DOOR)]
	for w in 2: ice.ways[w].open = maxf(leaf[w], SEAM * (1.0 - over(WAYS[w])))
	var time := _due * HASTE; for k in FACES.size(): ice.faces[k].heat = _fell[k] / time; _fell[k] = 0.0
	# What has been warmed warms the rest: padding holds little and soon glows at everything round it.
	for from: Array in [[PADS, [DECK, HATCH, DOOR]], [WALLS, [WINDOW, DOOR]], [STEEL, [BLOCKS]]]:
		var a := ice.faces[from[0]]
		for k: int in from[1]: var b := ice.faces[k]; var goes := GLOWS * 0.8 * b.area * (pow(a.warm, 4.0) - pow(b.warm, 4.0)); a.heat -= goes; b.heat += goes
	var blocks := ice.faces[BLOCKS]; blocks.ice = floe.weighs(); var stood := blocks.ice; ice.step(time); _due = 0.0
	# What has gone from the blocks has gone from the nearest. What has settled on them is hoar like any other, and lies with the rest.
	var gone := stood - blocks.ice; if gone < 0.0: ice.faces[STEEL].ice -= gone
	elif gone > 0.0: var near := _hottest(hot); if floe.melt(gone, near) > 0: s._say("hewn", {"at": AT + near})
	blocks.ice = floe.weighs()
	for w in 2: if shut(WAYS[w]) != held[w]: s._say("froze" if not held[w] else "freed", {"which": w})


## Inside her, and past the sill of the hatch. Outside it there is a boat, and that is warm.
static func inside(p: Vector3) -> bool: return within(p) and p.z < AT.z


## Whoever is aboard gives off what warmth they have. `hot` is [where, watts] for all that is hot. When somebody stops, their line winds them in.
func _cools(s: MillSim, dt: float, hot: Array[Array]) -> void:
	for k in mini(s.about.size(), s.bodies.size()):
		var p: Vector3 = s.about[k]; var c: MillChill = s.bodies[k].chill
		if not inside(p): c.in_air(dt); continue
		var room := room_of(p); var near: Array = []; for h in hot: if room_of(h[0]) == room or room + room_of(h[0]) == 3 or leaf[1] > 0.0: near.append([p.distance_to(h[0]), h[1]])
		c.out(dt * HASTE, ice.faces[[PADS, WALLS, STEEL][room]].warm, near, MillMap.COAT in s.bodies[k].worn)
		if c.seized(): c.warm = MillChill.STIFF; var was := s.acting; s.acting = k; s._say("seized"); s.acting = was


## Where the most heat is, from her sill.
static func _hottest(hot: Array[Array]) -> Vector3:
	var best := MillFloe.FROM; var most := 0.0
	for h in hot: if h[1] > most: most = h[1]; best = (h[0] as Vector3) - AT
	return best


## Chip at what has grown over a way, for so long. It does not leave her: it lies about in the passage till something warms it.
func chip(k: int, dt: float) -> float:
	var f := ice.faces[k]; var keeps := SKIN * RIM * f.area * MillIce.DENSE; var got := ice.cut(f, minf(lerpf(CLEARS, CHIPS, f.white) * dt, maxf(0.0, f.ice - keeps))); ice.faces[PADS].ice += got; return got


func save() -> Dictionary: return {"floe": floe.save(), "leaf": leaf.map(func(v: float) -> float: return snappedf(v, 0.001)), "ice": ice.faces.map(func(f: MillIce.Face) -> Array: return [snappedf(f.ice, 0.001), snappedf(f.wet, 0.001), snappedf(f.warm, 0.1), snappedf(f.white, 0.01)]), "lost": snappedf(ice.lost, 0.001)}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	return d is Dictionary and MillFloe.sound(d.get("floe")) and d.get("leaf") is Array and d.leaf.size() == 2 and d.leaf.all(MillSim._num) and MillSim._num(d.get("lost")) and d.get("ice") is Array and d.ice.size() == FACES.size() \
		and d.ice.all(func(f: Variant) -> bool: return f is Array and f.size() == 4 and f.all(MillSim._num))


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	floe.restore(d.floe); for w in 2: leaf[w] = clampf(d.leaf[w], 0.0, 1.0)
	ice.lost = clampf(d.lost, 0.0, 1.0e5)
	for k in FACES.size(): var f := ice.faces[k]; f.ice = clampf(d.ice[k][0], 0.0, 1.0e5); f.wet = clampf(d.ice[k][1], 0.0, 1.0e5); f.warm = clampf(d.ice[k][2], 20.0, 1500.0); f.white = clampf(d.ice[k][3], 0.0, 1.0)
