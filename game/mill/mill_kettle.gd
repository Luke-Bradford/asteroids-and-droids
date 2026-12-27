class_name MillKettle
extends RefCounted
## The Kettle, an ice hauler grown shut from the inside. What is padded for people to live among takes hardly any ice, for foam holds no cold.
## What is bare steel, and goes through to the hull, drinks it. Her after half, with the small plant and the leaves, is MillAft's business.
## Rules only. See docs/superpowers/specs/2026-12-27-the-cold.md.

## Where the sill of her hatch is, a long way from everything else; and all of her there is, from there.
const AT := Vector3(3000, 0, -3000)
const HULL := AABB(Vector3(-8, -10, -28), Vector3(130, 22, 36))
## All the room about her where a place is told from there, and nothing falls.
const SPACE := AABB(Vector3(-75, -45, -75), Vector3(250, 95, 125))
## Where her sill is as the ship sees it, when she lies beside her, and how her ways lie by the ship's: her hatch looks at the ship.
const PLACE := Vector3(230, 12, 20)
const LIES := Basis(Vector3(0, 0, 1), Vector3(0, 1, 0), Vector3(-1, 0, 0))
## Where the ship puts one down before the hatch, from her sill. The ship keeps its lance on that, turned down until it only warms, and so wide.
const PORCH := Vector3(0, 0.1, 2.75)
const LIT := 6.0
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
## While droids sleep nothing is hurried: her time is the ship's own, and is gone into once in so many seconds of it.
const NIGHT := 4.0 * 3600.0
enum {PADS, DECK, HATCH, DOOR, WALLS, WINDOW, STEEL, BLOCKS, BEDS, PLANT, HOLD, PLATES}
## (Of the great block only a patch warms while a slug cools: a metre and a half of the face, and ten centimetres into it.)
## Each thing ice can sit on: which room, where its middle is, which way it looks, how many square metres, how many joules a kelvin it holds, how
## many watts a kelvin go through it, to what, and the kilograms on it as she is found. The last is how many watts a kelvin it loses in the long
## run: in an hour what is behind a thing soaks up heat, but over weeks all that goes is what her outside can shine away into the dark.
const FACES: Array = [
	[0, Vector3(0, 1.4, -6), Vector3.ZERO, 92.0, 1.6e5, 30.0, STILL, 0.2, 5.0],
	[0, Vector3(0, 0, -6), Vector3.UP, 26.0, 3.5e5, 40.0, STILL, 0.2, 6.0],
	[0, Vector3(0, 1.15, 0), Vector3.FORWARD, 1.7, 3.0e5, 900.0, STILL, 0.1, 2.0],
	[0, Vector3(0, 1.10, -12), Vector3.BACK, 1.7, 3.0e4, 4.0, STILL, 0.0, 0.5],
	[1, Vector3(0, 1.4, -15.7), Vector3.ZERO, 150.0, 2.6e5, 50.0, STILL, 4.0, 8.0],
	[1, Vector3(0, 1.5, -19.2), Vector3.BACK, 2.6, 4.0e5, 1400.0, DARK, 6.0, 3.0],
	[2, Vector3(9, 1.2, -16.575), Vector3.ZERO, 180.0, 5.0e6, 700.0, STILL, 5.0, 12.0],
	[2, Vector3(14.1, 1.2, -16.575), Vector3.LEFT, 5.76, 1.6e5, 20.0, STILL, 0.0, 0.0],
	[3, Vector3(40.4, 1.5, -16.575), Vector3.ZERO, 260.0, 5.0e5, 12.0, MillAft.KEPT, 0.0, 12.0],
	[4, Vector3(50.3, 1.5, -16.575), Vector3.ZERO, 150.0, 5.0e5, 200.0, MillAft.OWN, 0.0, 200.0],
	[5, Vector3(84.2, 1.0, -16.575), Vector3.ZERO, 3800.0, 4.0e7, 4.0, STILL, 25.0, 4.0],
	[5, Vector3(84.2, 1.0, -16.575), Vector3.ZERO, 1.0, 4.0e6, 1.0, STILL, 0.0, 1.0],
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
## A skin on the steel of her ways that is no more than this, in metres, is nothing. Of the heat sent to them, so much goes into ice for good.
const BREATH := 0.0005
const USES := 0.9

var ice := MillIce.new()
var floe := MillFloe.new()
var aft := MillAft.new()
var fellow := MillFellow.new()
## How far aside each leaf is, the hatch and the door, and how long since anybody wound it.
var leaf: Array[float] = [0.0, 0.0]
var idle: Array[float] = [0.0, 0.0]
var _due := 0.0
## Joules that have fallen on each face since the ice was last gone into.
var _fell := PackedFloat64Array()


func _init() -> void:
	_fell.resize(FACES.size())
	for box: AABB in [PASSAGE, MESS, LONG_WAY, MillAft.BEDS, MillAft.PLANT, MillAft.HOLD]: ice.room(box.get_volume())
	for f: Array in FACES: var one := ice.face(f[0], f[3], STILL, f[7]); one.holds = f[4]; one.leaks = f[5]; one.behind = f[6]; one.warm = f[6]
	ice.way(0, MillIce.OUTSIDE, FACES[HATCH][3], SEAM); ice.way(0, 1, FACES[DOOR][3], SEAM); ice.faces[DOOR].ice = SKIN * FOUND * FACES[DOOR][3] * MillIce.DENSE
	ice.faces[HATCH].white = 1.0; ice.way(1, 2, MOUTH); ice.way(2, 3, MOUTH); ice.way(3, 4, MOUTH); ice.way(4, 5, MOUTH, SEAM); ice.faces[BLOCKS].ice = floe.weighs()


static func within(p: Vector3) -> bool: return SPACE.has_point(p - AT)
## The same place as the ship would tell it, and back.
static func outward(p: Vector3) -> Vector3: return PLACE + LIES * (p - AT)
static func inward(p: Vector3) -> Vector3: return AT + LIES.inverse() * (p - PLACE)
## All that is inside her, a little into the walls, with the hatch's own thickness: what is in none of these is out in the dark.
static var ROOMS: Array[AABB] = [AABB(Vector3(-1.6, -0.8, -12.2), Vector3(3.2, 4.0, 12.6)), AABB(Vector3(-4.2, -0.8, -19.8), Vector3(8.4, 4.4, 8.0)), LONG_WAY.grow(0.4), MillAft.BEDS.grow(0.45), MillAft.PLANT.grow(0.45), MillAft.HOLD.grow(0.4)]
const OUT := -1
## Which of her rooms a place is in, or OUT.
static func room_of(p: Vector3) -> int:
	if not inside(p): return OUT
	var x := p.x - AT.x
	if x > LONG_WAY.position.x: return 2 if x < LONG_WAY.end.x + 0.25 else 3 if x < MillAft.BEDS.end.x + 0.2 else 4 if x < MillAft.PLANT.end.x + 0.2 else 5
	return 1 if p.z - AT.z < PASSAGE.position.z else 0
## The face that has most of what there is in each room.
const ROUND: Array[int] = [PADS, WALLS, STEEL, BEDS, PLANT, HOLD]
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
	var out := PackedFloat64Array(); out.resize(FACES.size()); var room := room_of(at); if room == OUT: return out
	var p := at - AT; var left := 1.0
	for k in FACES.size():
		if k == BLOCKS and room == 2: out[k] = _seen_by(p); left -= out[k]; continue
		var f: Array = FACES[k]; if f[2] == Vector3.ZERO or (f[0] != room and k != DOOR): continue
		var d: Vector3 = p - f[1]; var far := maxf(d.length(), 0.05)
		# A long floor takes a good quarter of it from close by. The rest are seen as discs, whole or from the side.
		var sees := 0.28 / maxf(1.0, p.y) if k == DECK else absf((d / far).dot(f[2])) * 0.5 * (1.0 - far / sqrt(far * far + f[3] / PI)); out[k] = sees; left -= sees
	left = maxf(0.0, left)
	if room == 0: for k: int in WAYS: out[k] += left * FOILS
	out[ROUND[room]] += left * (1.0 - FOILS * 2.0 * float(room == 0)); return out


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
func _stirs(any_hot: bool) -> bool: return any_hot or leaf[0] > 0.0 or leaf[1] > 0.0 or aft.to_ways() > 0.0 or range(FACES.size()).any(func(k: int) -> bool: return absf(ice.faces[k].warm - ice.faces[k].behind) > RESTS)


## So long by the ship's clock.
func step(s: MillSim, dt: float) -> void:
	for w in 2:
		if leaf[w] <= 0.0: continue
		idle[w] += dt; if idle[w] > WAITS and not _barred(s, w): leaf[w] = maxf(0.0, leaf[w] - dt / SWINGS); if leaf[w] == 0.0: s._say("latched", {"which": w})
	if not s.sleep.asleep: ice.faces[HOLD].ice += fellow.step(s, dt, HASTE)
	if s.sleep.asleep: _due += dt; if _due >= NIGHT: _night(s, _due); _due = 0.0
	if s.sleep.asleep: return
	var any := false; var hot: Array[Array] = []
	for n: int in s.items:
		var i: Dictionary = s.items[n]; if not i.has("steel") or i.where != "world" or not within(i.at) or MillSteel.hottest(i.steel) <= 0.0: continue
		any = true; var spots := _along(i, true); var gave := MillSteel.dims(i.steel, dt * HASTE) / spots.size()
		for p in spots: var to := shares(p); hot.append([p, gave / (dt * HASTE)]); for k in to.size(): _fell[k] += to[k] * gave
	_cools(s, dt, hot)
	_leaks(false); if not _stirs(any): _due = 0.0; return
	_due += dt; if _due < EVERY: return
	var held: Array[bool] = [shut(HATCH), shut(DOOR)]
	for w in 2: ice.ways[w].open = maxf(leaf[w], SEAM * (1.0 - over(WAYS[w])))
	var time := _due * HASTE; for k in FACES.size(): ice.faces[k].heat = _fell[k] / time; _fell[k] = 0.0
	_heats()
	# What has been warmed warms the rest: padding holds little and soon glows at everything round it.
	for from: Array in [[PADS, [DECK, HATCH, DOOR]], [WALLS, [WINDOW, DOOR]], [STEEL, [BLOCKS]]]:
		var a := ice.faces[from[0]]
		for k: int in from[1]: var b := ice.faces[k]; var goes := GLOWS * 0.8 * b.area * (pow(a.warm, 4.0) - pow(b.warm, 4.0)); a.heat -= goes; b.heat += goes
	_goes(s, time, _hottest(hot)); _due = 0.0
	for w in 2: if shut(WAYS[w]) != held[w]: s._say("froze" if not held[w] else "freed", {"which": w})


## Let the ice move for so long. What has gone from the blocks has gone from the ones nearest to a place. What has settled on them is hoar like
## any other, and lies with the rest.
func _goes(s: MillSim, time: float, near: Vector3) -> void:
	var blocks := ice.faces[BLOCKS]; blocks.ice = floe.weighs(); var stood := blocks.ice; ice.step(time)
	var gone := stood - blocks.ice; if gone < 0.0: ice.faces[STEEL].ice -= gone
	elif gone > 0.0 and floe.melt(gone, near) > 0: s._say("hewn", {"at": AT + near})
	blocks.ice = floe.weighs(); if floe.left() == 0: blocks.warm = ice.faces[STEEL].warm


## What each thing loses and to what: as fast as in an hour, or as slowly as over weeks. Only the leaves shine into the dark by the fourth power
## of how warm they are, so theirs is found afresh each time, from where they stand.
func _leaks(night: bool) -> void:
	for k in FACES.size(): ice.faces[k].leaks = FACES[k][8 if night else 5]
	ice.faces[BEDS].behind = MillAft.KEPT if aft.rooms_kept() else STILL
	if aft.rooms_kept(): ice.faces[BEDS].leaks = FACES[PLANT][5]
	ice.ways[5].open = maxf(aft.gate, SEAM)
	var p := ice.faces[PLATES]; var many := aft.open(); var room := many * MillAft.FILLS - p.ice; p.holds = MillAft.HOLDS * maxf(1.0, many)
	if room <= 0.0 or many <= 0.0: p.area = 0.01; p.leaks = 1.0; p.behind = STILL; return
	p.area = many * MillAft.PLATES; p.leaks = 4.0 * GLOWS * MillAft.BLACK * many * MillAft.WIDE * pow(p.warm, 3.0); p.behind = p.warm * 0.75


## What the plant sends to her ways: a little to the seals of either door, and the rest to the ice that fills the long one, or to its steel.
func _heats() -> void:
	var w := aft.to_ways(); if w <= 0.0: return
	var into := MillAft.INTO if floe.left() > 0 else 0.0
	for e: Array in [[HATCH, MillAft.SEALS], [DOOR, MillAft.SEALS], [BLOCKS, (w - 2.0 * MillAft.SEALS) * into], [STEEL, (w - 2.0 * MillAft.SEALS) * (1.0 - into)]]:
		var f := ice.faces[e[0]]; f.heat += float(e[1]) * clampf((MillAft.CUTS - f.warm) / 10.0, 0.0, 1.0)


## So long gone by with everybody asleep. The ice goes from the after end first, where the plant is.
func _night(s: MillSim, time: float) -> void:
	_leaks(true); for k in FACES.size(): ice.faces[k].heat = 0.0
	for w in 2: leaf[w] = 0.0; ice.ways[w].open = SEAM * (1.0 - over(WAYS[w]))
	var was := dry(); var had := full(); ice.faces[HOLD].ice += fellow.step(s, time, 1.0); _heats(); _goes(s, time, Vector3(LONG_WAY.end.x, 1.2, FACES[BLOCKS][1].z)); if dry() and not was: s._say("dry")
	if full() and not had: s._say("full")


## Are her ways clear: nothing left of the blocks, and no more than a breath on the steel?
func dry() -> bool: return floe.left() == 0 and ice.faces[STEEL].thick() < BREATH
## How things stand with her, for somebody about to lie down.
func says() -> String:
	var n := floori(aft.open() + 0.001); var out: Array[String] = ["The plant's heat goes to her %s." % ("rooms" if aft.to_ways() <= 0.0 else "ways and her rooms" if aft.rooms_kept() else "ways")]
	out.append("Her leaves are folded." if n == 0 else "All her leaves are open." if n == MillAft.LEAVES else "%d of her leaves are open." % n)
	if full(): out.append(MillAft.FULL)
	if dry(): out.append(MillAft.DRY)
	elif eta() < INF: out.append("Her ways: %s." % MillSleep.days_of(eta() / MillSleep.DAY))
	return " ".join(out)


## Is there no more room between the plates of the leaves that are open?
func full() -> bool: return aft.open() > 0.0 and ice.faces[PLATES].ice >= aft.open() * MillAft.FILLS - 1.0
## Seconds until her ways are clear, if all is left as it is now; or never.
func eta() -> float:
	var w := aft.to_ways() - 2.0 * MillAft.SEALS; if w <= 0.0 or aft.open() <= 0.0 or aft.gate < 1.0 or dry() or full(): return INF
	return (floe.weighs() + ice.faces[STEEL].ice) * MillIce.LATENT / (w * USES)


static func inside(p: Vector3) -> bool: return ROOMS.any(func(r: AABB) -> bool: return r.has_point(p - AT))
## In the light the ship keeps on her porch.
static func lit(p: Vector3) -> bool: var q := p - AT; return q.z > 0.0 and q.z < 20.0 and Vector2(q.x, q.y - 1.3).length() < LIT


## Whoever is aboard gives off what warmth they have. `hot` is [where, watts] for all that is hot. When somebody stops, their line winds them in.
func _cools(s: MillSim, dt: float, hot: Array[Array]) -> void:
	for k in mini(s.about.size(), s.bodies.size()):
		var p: Vector3 = s.about[k]; var c: MillChill = s.bodies[k].chill
		if within(p) and not s.flags.has("kettle"): s.flags.kettle = true
		if MillParasol.within(p): continue
		if lit(p) or not within(p): c.in_air(dt); continue
		var room := room_of(p); var near: Array = []
		if room == OUT:
			for h in hot: if room_of(h[0]) == OUT: near.append([p.distance_to(h[0]), h[1]])
			c.out(dt * HASTE, DARK, near, MillMap.COAT in s.bodies[k].worn); if c.seized(): _seizes(s, k)
			continue
		for h in hot: if absi(room_of(h[0]) - room) <= int(room + room_of(h[0]) != 1) or leaf[1] > 0.0: near.append([p.distance_to(h[0]), h[1]])
		c.out(dt * HASTE, ice.faces[ROUND[room]].warm, near, MillMap.COAT in s.bodies[k].worn)
		if c.seized(): _seizes(s, k)


func _seizes(s: MillSim, k: int) -> void: s.bodies[k].chill.warm = MillChill.STIFF; var was := s.acting; s.acting = k; s._say("seized"); s.acting = was


## Where the most heat is, from her sill.
static func _hottest(hot: Array[Array]) -> Vector3:
	var best := MillFloe.FROM; var most := 0.0
	for h in hot: if h[1] > most: most = h[1]; best = (h[0] as Vector3) - AT
	return best


## Chip at what has grown over a way, for so long. It does not leave her: it lies about in the passage till something warms it.
func chip(k: int, dt: float) -> float:
	var f := ice.faces[k]; var keeps := SKIN * RIM * f.area * MillIce.DENSE; var got := ice.cut(f, minf(lerpf(CLEARS, CHIPS, f.white) * dt, maxf(0.0, f.ice - keeps))); ice.faces[PADS].ice += got; return got


func save() -> Dictionary: return {"floe": floe.save(), "aft": aft.save(), "fellow": fellow.save(), "leaf": leaf.map(func(v: float) -> float: return snappedf(v, 0.001)), "ice": ice.faces.map(func(f: MillIce.Face) -> Array: return [snappedf(f.ice, 0.001), snappedf(f.wet, 0.001), snappedf(f.warm, 0.1), snappedf(f.white, 0.01)]), "lost": snappedf(ice.lost, 0.001)}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	return d is Dictionary and MillFloe.sound(d.get("floe")) and MillAft.sound(d.get("aft")) and MillFellow.sound(d.get("fellow")) and d.get("leaf") is Array and d.leaf.size() == 2 and d.leaf.all(MillSim._num) and MillSim._num(d.get("lost")) and d.get("ice") is Array and d.ice.size() == FACES.size() \
		and d.ice.all(func(f: Variant) -> bool: return f is Array and f.size() == 4 and f.all(MillSim._num))


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	floe.restore(d.floe); aft.restore(d.aft); fellow.restore(d.fellow); for w in 2: leaf[w] = clampf(d.leaf[w], 0.0, 1.0)
	ice.lost = clampf(d.lost, 0.0, 1.0e5)
	for k in FACES.size(): var f := ice.faces[k]; f.ice = clampf(d.ice[k][0], 0.0, 1.0e5); f.wet = clampf(d.ice[k][1], 0.0, 1.0e5); f.warm = clampf(d.ice[k][2], 20.0, 1500.0); f.white = clampf(d.ice[k][3], 0.0, 1.0)
