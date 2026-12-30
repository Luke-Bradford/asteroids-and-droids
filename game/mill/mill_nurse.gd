class_name MillNurse
extends RefCounted
## What the Sitter does once it is awake. It looks at the bed, which is empty, and at the blanket. It takes the wrist of whoever comes near and
## counts, and there is nothing to count, and it goes on holding it: so it goes where they go, home as well. There it finds the welded door by
## itself, knocks three times, and waits. Rules only.

enum {COLD, BED, BLANKET, WAITS, HOLDS, CROSSES, WALKS, KNOCKS, LISTENS, STAYS, GOES_IN, TENDS}
const MANY := TENDS + 1
## Seconds it looks at the one and at the other; and how near somebody has to be for it to take their wrist, or to give it.
const LOOKS := 6.0
const AFTER := 9.0
const NEAR := 1.5
const GIVES := 2.4
## How far behind whoever it holds it walks, how fast at most, and how much of that for each metre further it is behind.
const KEEPS := 0.75
const PACE := 1.1
const HURRIES := 0.9
const MOST := 3.2
## A step in the way they went, in metres; what is more than one step was no walk at all; and above this they are off the deck.
const STEP := 0.5
const JUMP := 4.0
const OFF := 0.7
## Seconds from her porch to the crew's lock: it holds on to whoever it came with.
const OVER := 82.0
## Aboard: from the crew's lock to the welded door, round the garden and clear of the tables. How fast, and how near anybody may be in front.
const WAY: Array[Vector3] = [Vector3(12.2, 0, 115.5), Vector3(8.6, 0, 117.5), Vector3(6.8, 0, 126.0), Vector3(6.6, 0, 141.0), Vector3(3.4, 0, 149.5), Vector3(0.74, 0, 157.32)]
const HOME := 0.8
const SHIES := 1.2
## Seconds between one knock and the next, how long it listens, when the answer comes, and how long until it knocks again.
const KNOCK := 0.8
const LISTEN := 14.0
const ANSWER := 6.5
const REST := 260.0
## Once the door is open: in by it, and to the stool by the second bed.
const IN: Array[Vector3] = [Vector3(0.74, 0, 157.32), Vector3(0.0, 0, 157.6), Vector3(0.0, 0, 159.2), Vector3(-0.5, 0, 160.4), Vector3(-0.8, 0, 162.75), Vector3(-2.0, 0, 162.75)]
## How long before it knocks again, when somebody has slept.
const MORNING := 14.0
## The ward, its door, and the way through that: from its aisle out on to the deck.
const WARD := Rect2(36.0, -20.4, 7.6, 34.6)
const OUT: Array[Vector3] = [Vector3(39.7, 0, 13.6), Vector3(37.0, 0, 14.6), Vector3(33.6, 0, 14.6)]
## Where it stands up, beside its stool, and what it faces: the bed, and then down the ward.
const STANDS := Vector3(40.9, 0, -19.35)

var what := COLD
## Seconds of that.
var since := 0.0
## Where it stands, in the ship's space, and the yaw it faces with. A droid looks along its -z.
var at := MillParasol.AT + STANDS
var yaw := PI
## Whose wrist it has, or nobody's; and whether it has once had one.
var who := -1
var took := false
## Seconds it has been counting, with them standing still.
var counts := 0.0
## How far along the way to the door it is.
var gone := 0.0
var home := false
## How fast it is walking, for whoever draws it.
var pace := 0.0
var _trail: Array[Vector3] = []
var _was := Vector3.INF
var _beat := 0
var _slept := 0.0


static func _length(way: Array[Vector3]) -> float:
	var m := 0.0; for k in way.size() - 1: m += way[k].distance_to(way[k + 1])
	return m
static func _way(way: Array[Vector3], m: float) -> Vector3:
	for k in way.size() - 1:
		var l := way[k].distance_to(way[k + 1]); if m <= l: return way[k].lerp(way[k + 1], m / l)
		m -= l
	return way[-1]
static func long() -> float: return _length(WAY)
static func along(m: float) -> Vector3: return _way(WAY, m)


func _do(now: int) -> void: what = now; since = 0.0; _beat = 0; pace = 0.0
func _turn(to: Vector3, dt: float) -> void: var d := to - at; if Vector2(d.x, d.z).length() > 0.05: yaw = rotate_toward(yaw, atan2(-d.x, -d.z), dt * 2.6)


func step(s: MillSim, dt: float) -> void:
	since += dt
	match what:
		COLD: if s.parasol.sitter.awake: _do(BED)
		BED: if since > LOOKS: _do(BLANKET)
		BLANKET: if since > AFTER: _do(WAITS)
		WAITS:
			var k := _nearest(s); if k < 0: return
			_turn(s.about[k], dt); if not took and s.about[k].distance_to(at) < NEAR: _take(s, k)
		HOLDS: _holds(s, dt)
		CROSSES: if since > OVER or s.voyage.going(): home = true; gone = 0.0; at = WAY[0]; _do(WALKS); s._say("led_home")
		WALKS: _walks(s, dt)
		KNOCKS:
			_turn(at + Vector3.BACK, dt)
			if since > KNOCK * (_beat + 1): _beat += 1; s._say("raps", {"at": at})
			if _beat == 3: _do(LISTENS)
		LISTENS:
			# The first time there is an answer. After that whoever it is saves their strength.
			if not s.flags.has("nurse") and _beat < 3 and since > ANSWER + _beat * 0.95: _beat += 1; s._say("answered", {"at": at})
			elif s.flags.has("nurse") and _beat < 3 and since > ANSWER: _beat = 3; s.forty.looks(s)
			if since > LISTEN: s.flags.nurse = true; _do(STAYS)
		STAYS:
			if s.sleep.days != _slept and not s.sleep.asleep: _slept = s.sleep.days; since = maxf(since, REST - MORNING)
			if s.forty.opened(): gone = 0.0; _do(GOES_IN)
			elif since > REST and not s.sleep.asleep and s.forty.trust < MillForty.OPENS: _do(KNOCKS)
		GOES_IN:
			pace = 0.0; var ahead := _way(IN, minf(gone + SHIES * 0.6, _length(IN))); if s.about.any(func(p: Vector3) -> bool: return absf(p.y) < 1.5 and Vector2(p.x - ahead.x, p.z - ahead.z).length() < SHIES * 0.7): return
			pace = HOME; gone = minf(_length(IN), gone + HOME * dt); at = _way(IN, gone); _turn(ahead, dt); if gone >= _length(IN): _do(TENDS)
		TENDS: _turn(at + Vector3(-1, 0, 0), dt)


func _nearest(s: MillSim) -> int:
	var best := -1
	for k in s.about.size(): if MillParasol.within(s.about[k]) and (best < 0 or s.about[k].distance_to(at) < s.about[best].distance_to(at)): best = k
	return best


## Has it hold of that droid's wrist?
func has(k: int) -> bool: return what == HOLDS and who == k
func _take(s: MillSim, k: int) -> void: who = k; took = true; counts = 0.0; _trail.clear(); _was = Vector3.INF; _do(HOLDS); s.flags.sitter = true; s._say("wristed")


## Give it a wrist, or have it back. Why not, or nothing.
func wrist(s: MillSim, k: int) -> String:
	if has(k): who = -1; _trail.clear(); _do(WAITS); return ""
	if home: return "It is where it wants to be."
	if what != WAITS: return "It has hold of somebody." if what == HOLDS else "Not yet."
	if k < 0 or k >= s.about.size() or s.about[k].distance_to(at) > GIVES: return "Out of reach."
	_take(s, k); return ""


func _holds(s: MillSim, dt: float) -> void:
	if who < 0 or who >= s.about.size(): who = -1; _trail.clear(); _do(WAITS); return
	var them := s.about[who]
	if not MillParasol.within(them): who = -1; _trail.clear(); _do(CROSSES); return
	# Where they went on their feet, it goes. Where they flew, it waits below.
	var foot := Vector3(them.x, MillParasol.AT.y, them.z); var last: Vector3 = _trail[-1] if not _trail.is_empty() else at
	if them.y - MillParasol.AT.y < OFF:
		if last.distance_to(foot) > JUMP: _trail.append_array(_round(last, foot)); _trail.append(foot)
		elif last.distance_to(foot) > STEP: _trail.append(foot)
	var behind := at.distance_to(foot); for k in _trail.size(): behind = maxf(behind, at.distance_to(_trail[k]))
	pace = 0.0
	if at.distance_to(foot) > KEEPS + 0.15 and not _trail.is_empty():
		pace = minf(PACE + maxf(0.0, behind - 1.5) * HURRIES, MOST); var left := pace * dt
		while left > 0.0 and not _trail.is_empty():
			var to := _trail[0]; var d := at.distance_to(to); if at.distance_to(foot) <= KEEPS: break
			_turn(to, dt); at = at.move_toward(to, left); left -= d; if left >= 0.0: _trail.pop_front()
	else: _turn(them, dt)
	if _trail.size() > 1 and at.distance_to(foot) <= KEEPS: _trail.clear()
	counts = counts + dt if _was.distance_to(them) < 0.02 and pace == 0.0 else 0.0; _was = them


## The corners to turn between two places a long way apart: in and out of the ward it is by the door.
static func _round(a: Vector3, b: Vector3) -> Array[Vector3]:
	var p := a - MillParasol.AT; var q := b - MillParasol.AT; var inside := WARD.has_point(Vector2(p.x, p.z)); var to := WARD.has_point(Vector2(q.x, q.z)); var way: Array[Vector3] = []; if inside == to: return way
	if inside: way.append(MillParasol.AT + Vector3(OUT[0].x, 0, p.z))
	for v in OUT: way.append(MillParasol.AT + v)
	if to: way.reverse(); way.append(MillParasol.AT + Vector3(OUT[0].x, 0, q.z))
	return way


func _walks(s: MillSim, dt: float) -> void:
	var ahead := along(minf(gone + SHIES * 0.6, long())); pace = 0.0
	if s.about.any(func(p: Vector3) -> bool: return absf(p.y) < 1.5 and Vector2(p.x - ahead.x, p.z - ahead.z).length() < SHIES): return
	pace = HOME; gone = minf(long(), gone + HOME * dt); at = along(gone); _turn(ahead, dt); if gone >= long(): _do(KNOCKS)


func save() -> Dictionary: return {"what": what, "x": snappedf(at.x, 0.01), "z": snappedf(at.z, 0.01), "yaw": snappedf(yaw, 0.01), "who": who, "gone": snappedf(gone, 0.01), "took": took}
## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not ["what", "x", "z", "yaw", "who", "gone"].all(func(k: String) -> bool: return MillSim._num(d.get(k)) and is_finite(d[k])) or not d.get("took") is bool: return false
	if d.what != floorf(d.what) or d.what < 0 or d.what >= MANY or d.who != floorf(d.who) or d.who < -1 or d.who > 7 or d.gone < 0.0 or d.gone > long() + 0.1: return false
	return d.what >= WALKS or MillParasol.within(Vector3(d.x, MillParasol.AT.y + 0.5, d.z))
func restore(d: Dictionary) -> void:
	var now := int(d.what); if now != what: _do(now)
	home = what >= WALKS; gone = d.gone; at = (_way(IN, gone) if what == GOES_IN else IN[-1] if what == TENDS else along(gone)) if home else Vector3(d.x, MillParasol.AT.y, d.z); yaw = d.yaw; who = int(d.who); took = d.took; _trail.clear(); _was = Vector3.INF
