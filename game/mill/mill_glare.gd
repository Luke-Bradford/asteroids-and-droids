class_name MillGlare
extends RefCounted
## The light at the Bright. A torn shade turns overhead, up being towards the sun, and one shaft falls through the tear and goes round. Light
## goes straight down until something stops it, and a mirror sends it on. All of it is worked out about the mast, on the deck. Rules only.

## Watts on a square metre at three tenths of Earth's distance from the sun, and half of how wide the sun looks from there.
const SUN := 15000.0
const BLURS := 0.0155
## The shade: how far over the deck it hangs and how far it reaches, then the tear, in metres from the mast and half its width in radians.
const HIGH := 60.0
const OVER := 60.0
const IN := 20.0
const OUT := 50.0
const WIDE := 0.178
## Seconds for the sun to push it once round; how slowly it gets up to that; and what a brake, or a dry mast, takes off its pace each second.
const ROUND := 300.0
const PUSHES := 120.0
const BRAKES := 0.001
const DRAGS := 0.002
## It floats on its mast only while the bearing is colder than this, and takes hold again when it is a little colder yet. How cold it is in
## the shade back there, the joules that warm it by a degree, and how slowly it loses them.
const GIVES := 92.0
const TAKES := 88.0
const DARK := 80.0
const HOLDS := 18000.0
const COOLS := 250.0
## A hole somebody cut: how far across the half of it is, and how many the skins will stand.
const HOLE := 1.3
const HOLES := 12
## A sheet of foil on its frame; how much of the light it sends on, new and old; and how much wider that gets with each metre.
const SHEET := Vector2(1.1, 0.9)
const GOOD := 0.88
const WORN := 0.25
const SPREADS := 0.04
## So many turns light is followed round, and no more.
const MOST := 8


## A sheet, wherever it is and whichever way it faces. Both sides are bright.
class Sheet:
	extends RefCounted
	var at: Vector3
	var faces: Vector3
	var dull := 0.0
	func _init(at_: Vector3, faces_: Vector3, dull_ := 0.0) -> void: at = at_; faces = faces_.normalized(); dull = dull_
	func sends() -> float: return lerpf(GOOD, WORN, dull)
	## Is it met on the way from here to there?
	func stops(from: Vector3, to: Vector3) -> bool:
		var way := to - from; var over := way.dot(faces); if absf(over) < 0.0001 * way.length(): return false
		var u := (at - from).dot(faces) / over; if u <= 0.001 or u >= 0.999: return false
		var q := from + way * u - at; var side := MillGlare.across(faces); return absf(q.dot(side)) < SHEET.x * 0.5 and absf(q.dot(faces.cross(side))) < SHEET.y * 0.5


var turn := 0.0
var rate := TAU / ROUND
var brake := 0.0
## How far the tear has been laced shut, 0 to 1, from the middle out.
var laced := 0.0
var bearing := DARK
var _sunk := false
## Where holes are, on the shade itself: they go round with it.
var holes: Array[Vector2] = []
## What stands in the way, and what sheets there are. Put here by whoever knows, and not kept.
var roofs: Array[AABB] = []
var sheets: Array[Sheet] = []


## The way across a sheet, level if it can be.
static func across(faces: Vector3) -> Vector3: var s := Vector3.UP.cross(faces); return s.normalized() if s.length() > 0.001 else Vector3.RIGHT
## Which way to face for the sun to be sent that way.
static func aimed(way: Vector3) -> Vector3: var n := Vector3.UP + way.normalized(); return n.normalized() if n.length() > 0.01 else across(way)
static func _soft(inside: float, blur: float) -> float: return smoothstep(-maxf(blur, 0.0001), maxf(blur, 0.0001), inside)


## How much of the sun gets to a place, 0 to 1. `but` is a sheet that does not count, for nothing is in its own shadow.
func falls(p: Vector3, but: Sheet = null) -> float:
	if p.y > HIGH: return 1.0
	var much := _through(Vector2(p.x, p.z), BLURS * (HIGH - p.y))
	if much <= 0.0: return 0.0
	for r in roofs:
		if r.position.y < p.y: continue
		var c := r.get_center(); much *= 1.0 - _soft(minf(r.size.x * 0.5 - absf(p.x - c.x), r.size.z * 0.5 - absf(p.z - c.z)), BLURS * (r.position.y - p.y))
	for s in sheets: if s != but and s.at.y > p.y and s.stops(p, p + Vector3.UP * HIGH): return 0.0
	return much


## What the shade lets by.
func _through(p: Vector2, blur: float) -> float:
	var r := p.length(); var much := _soft(r - OVER, blur); var mine := p.rotated(-turn)
	if laced < 1.0: var off := absf(mine.angle()); much += _soft(minf(minf(r - lerpf(IN, OUT, laced), OUT - r), r * sin(clampf(WIDE - off, -PI * 0.5, PI * 0.5))), blur)
	for h in holes: much += _soft(HOLE - mine.distance_to(h), blur)
	return minf(much, 1.0)


## All the light that sheets send on, in the order it is sent: {from, way, watts, side, up, wide, high, by}.
func beams() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for s in sheets:
		var n := s.faces if s.faces.y >= 0.0 else -s.faces; var much := falls(s.at, s); if much > 0.01 and n.y > 0.02: out.append(_sent(s, Vector3.DOWN, SUN * SHEET.x * SHEET.y * n.y * much))
	var k := 0
	while k < out.size() and out.size() < MOST:
		var b := out[k]; k += 1; var first: Sheet = null; var far := INF
		for s in sheets:
			var d := (s.at - (b.from as Vector3)).dot(b.way); if s != b.by and d > 0.05 and d < far and _share(b, s.at) > 0.0 and not _stopped(b.from, s.at, [b.by, s]): first = s; far = d
		if first == null: continue
		var takes := SHEET.x * SHEET.y * absf((b.way as Vector3).dot(first.faces)); if takes > 0.02: out.append(_sent(first, b.way, float(b.watts) * minf(1.0, takes / spread(b, far))))
	return out


func _sent(s: Sheet, way: Vector3, watts: float) -> Dictionary:
	# Seen along the way it goes, a sheet is narrower than it is, and what it sends is as wide as that.
	var to := way.bounce(s.faces); var side := across(s.faces).slide(to); var wide := maxf(SHEET.x * side.length(), 0.05); if side.length() < 0.05: side = across(to)
	return {"from": s.at, "way": to, "watts": watts * s.sends(), "side": side.normalized(), "up": to.cross(side).normalized(), "wide": wide, "high": SHEET.x * SHEET.y * absf(way.dot(s.faces)) / wide, "by": s}


## Square metres it covers so far on.
static func spread(b: Dictionary, far: float) -> float: return (b.wide + SPREADS * far) * (b.high + SPREADS * far)


## Watts on a square metre at a place, if nothing were in the way.
func _share(b: Dictionary, p: Vector3) -> float:
	var q: Vector3 = p - b.from; var far := q.dot(b.way); if far <= 0.0: return 0.0
	return b.watts / spread(b, far) if absf(q.dot(b.side)) < (b.wide + SPREADS * far) * 0.5 and absf(q.dot(b.up)) < (b.high + SPREADS * far) * 0.5 else 0.0


func _stopped(from: Vector3, to: Vector3, but: Array) -> bool:
	return roofs.any(func(r: AABB) -> bool: return not r.has_point(from) and not r.has_point(to) and r.intersects_segment(from, to) != null) or sheets.any(func(s: Sheet) -> bool: return s not in but and s.stops(from, to))


## Watts on a flat thing: where it is, which way it faces, and its size. From overhead, and from every sheet that is turned on it.
func gets(p: Vector3, faces: Vector3, area: float, sent: Array[Dictionary] = beams()) -> float:
	var much := falls(p) * SUN * area * maxf(0.0, faces.y)
	for b in sent: var on := -(b.way as Vector3).dot(faces); if on > 0.0: var w := _share(b, p); if w > 0.0 and not _stopped(b.from, p, [b.by]): much += w * area * on
	return much


## Watts to a square metre at a place, from whatever side.
func shines(p: Vector3, sent: Array[Dictionary] = beams()) -> float:
	var much := falls(p) * SUN
	for b in sent: var w := _share(b, p); if w > 0.0 and not _stopped(b.from, p, [b.by]): much += w
	return much


func floats() -> bool: return not _sunk
## Sun on the bearing.
func warms(watts: float, dt: float) -> void: bearing += watts * dt / HOLDS


## The tear hangs askew, so the sun pushes it round like a sail; the less of it is open, the less there is to push on.
func step(dt: float) -> void:
	bearing = DARK + (bearing - DARK) * exp(-dt / COOLS); if bearing > GIVES: _sunk = true
	if bearing < TAKES: _sunk = false
	if _sunk: rate = move_toward(rate, 0.0, DRAGS * dt)
	elif brake > 0.0: rate = move_toward(rate, 0.0, BRAKES * brake * dt)
	else: rate += (TAU / ROUND * (1.0 - laced) - rate) * (1.0 - exp(-dt / PUSHES))
	turn = fposmod(turn + rate * dt, TAU)


## A hole in the shade, or one laced up again: where, on the shade itself, from the mast.
func cut(at: Vector2) -> bool:
	if holes.size() >= HOLES or at.length() > OVER - HOLE: return false
	holes.append(at); return true
func mend(at: Vector2) -> bool:
	for k in holes.size(): if holes[k].distance_to(at) < HOLE: holes.remove_at(k); return true
	return false


func save() -> Dictionary: return {"turn": turn, "rate": rate, "brake": brake, "laced": laced, "bearing": bearing, "sunk": _sunk, "holes": holes.map(func(h: Vector2) -> Array: return [h.x, h.y])}
static func sound(d: Variant) -> bool:
	if not (d is Dictionary and ["turn", "rate", "brake", "laced", "bearing"].all(func(k: String) -> bool: return MillSim._num(d.get(k))) and d.get("sunk") is bool and d.get("holes") is Array): return false
	if d.rate < 0.0 or d.rate > 1.0 or d.brake < 0.0 or d.brake > 1.0 or d.laced < 0.0 or d.laced > 1.0 or d.bearing < 0.0 or d.bearing > 2000.0 or absf(d.turn) > 100.0: return false
	return d.holes.size() <= HOLES and d.holes.all(func(h: Variant) -> bool: return h is Array and h.size() == 2 and h.all(MillSim._num) and Vector2(h[0], h[1]).length() <= OVER)
func restore(d: Dictionary) -> void:
	turn = d.turn; rate = d.rate; brake = d.brake; laced = d.laced; bearing = d.bearing; _sunk = d.sunk; holes.clear(); for h: Array in d.holes: holes.append(Vector2(h[0], h[1]))
