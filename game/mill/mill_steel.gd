class_name MillSteel
extends RefCounted
## What holds what. Steel is lengths joined to one another and pinned to the ship. Cut a length
## anywhere and what is no longer joined parts company; what is no longer held comes down. Nothing
## here is marked as the place to cut: where the pins are is all there is to know.
##
## A steel is {parts, joins, pins}, about its own middle. A part runs along its own x. One poured aboard has "ours" set: it was never painted.

## kilograms a metre, high, wide, seconds to cut through
const SHAPES := {
	"girder": [46.0, 0.46, 0.30, 2.6],
	"beam": [22.0, 0.26, 0.17, 1.4],
	"tube": [9.0, 0.11, 0.11, 0.8],
	"pipe": [15.0, 0.21, 0.21, 1.1],
	"chain": [5.0, 0.07, 0.07, 0.5],
	"lead": [3.0, 0.06, 0.06, 0.35],
	# What a small boat is built of: a stave of its round side, a plank and a rounded plank of its ends, the bottles it burns from,
	# the clamp and the head of its drill, the joints of its legs, a rail to hold, the shoes it grips with, and the post its light is on.
	"stave": [22.0, 0.12, 0.86, 1.1],
	"plank": [15.0, 0.05, 0.585, 0.9],
	"gore": [16.5, 0.05, 0.66, 0.9],
	"flask": [14.0, 0.40, 0.40, 0.6],
	"chuck": [40.0, 0.46, 0.46, 0.8],
	"bit": [60.0, 0.24, 0.24, 0.8],
	"pivot": [26.0, 0.24, 0.24, 0.9],
	"rail": [3.0, 0.05, 0.05, 0.4],
	"shoe": [30.0, 0.44, 0.44, 0.3],
	"mast": [4.0, 0.07, 0.07, 0.5],
	"slug": [713.0, 0.34, 0.34, 7.0],
}
## What is lighter than this (kg) is no more than an end: no weld to the ship goes on holding it once it has been cut from the rest.
const STUB := 110.0
const NAMES := {"girder": "Girder", "beam": "Beam", "tube": "Strut", "pipe": "Coolant pipe", "chain": "Hoist chain", "lead": "Power lead", "stave": "Hull plate", "plank": "Bulkhead", "gore": "Bulkhead", "shoe": "Foot", "slug": "Slug", "flask": "Gas bottle", "chuck": "Drill clamp", "bit": "Drill head", "pivot": "Joint", "rail": "Rail", "mast": "Lamp post"}
## The width of a cut, and the shortest end worth keeping. Metres.
const KERF := 0.02
const SLIVER := 0.10
## What one pin of a good weld will bear, newtons, and how far apart the three of it are set.
const PIN := 9000.0
const SPREAD := 0.13
const G := 9.8
## Steel sprayed with coolant: how much of its strength is left, how much of the time to cut it, and seconds until it is itself again.
const COLD_HOLDS := 0.3
const COLD_CUTS := 0.25
const THAW := 90.0
## How warm it is out of the mould, in kelvin, and under how much it is no longer worth calling hot; what a kilogram of it holds for each degree,
## in joules; and what a square metre gives off, watts, over how warm it is four times over. There is nothing out there to cool it but the dark.
const POURED := 1700.0
const COOLED := 420.0
const HOLDS := 650.0
const GLOWS := 5.67e-8 * 0.8


static func part(shape: String, l: float, at := Vector3.ZERO, turn := Quaternion.IDENTITY, full := false) -> Dictionary:
	return {"p": shape, "l": l, "at": at, "turn": turn, "run": 0.0, "full": full, "cold": 0.0}


## A length from one place to another. Its flat side is kept as near upright as it can be.
static func between(shape: String, a: Vector3, b: Vector3, full := false) -> Dictionary:
	var x := (b - a).normalized(); var z := x.cross(Vector3.UP); z = z.normalized() if z.length() > 0.01 else Vector3.BACK
	return part(shape, a.distance_to(b), (a + b) * 0.5, Basis(x, z.cross(x), z).get_rotation_quaternion(), full)


static func whole(parts: Array, joins: Array = [], pins: Array = []) -> Dictionary: return {"parts": parts, "joins": joins, "pins": pins}


static func weigh(s: Dictionary) -> float:
	var kg := 0.0
	for p: Dictionary in s.parts: kg += SHAPES[p.p][0] * p.l
	return kg


static func middle(s: Dictionary) -> Vector3:
	var sum := Vector3.ZERO
	for p: Dictionary in s.parts: sum += p.at * SHAPES[p.p][0] * p.l
	return sum / maxf(0.001, weigh(s))


## Half the size of a part, in its own space.
static func half(p: Dictionary) -> Vector3: return Vector3(p.l, SHAPES[p.p][1], SHAPES[p.p][2]) * 0.5


## Which part a place is on, and how far along it: [part, x].
static func nearest(s: Dictionary, at: Vector3) -> Array:
	var best := [0, 0.0]; var least := INF
	for k: int in (s.parts as Array).size():
		var p: Dictionary = s.parts[k]; var q: Vector3 = (p.turn as Quaternion).inverse() * (at - p.at); var h := half(p); var d := (q.abs() - h).max(Vector3.ZERO).length() + 0.0001 * q.abs().dot(Vector3(0, 1, 1))
		if d < least: least = d; best = [k, clampf(q.x, -h.x, h.x)]
	return best


## Three pins set round a place on a face, so that it holds against turning as well as falling.
static func weld(at: Vector3, face: Vector3, holds := PIN) -> Array:
	var n := face.normalized(); var side := n.cross(Vector3.UP); side = side.normalized() if side.length() > 0.1 else Vector3.RIGHT; var up := side.cross(n); var out: Array = []
	for k in 3: var a := TAU * k / 3.0 + PI / 2; out.append({"at": at + (side * cos(a) + up * sin(a)) * SPREAD, "holds": holds, "to": "hull"})
	return out


# --- cutting ---------------------------------------------------------------------------------------

static func takes(s: Dictionary, k: int) -> float: return SHAPES[s.parts[k].p][3] * lerpf(1.0, COLD_CUTS, s.parts[k].cold)


## Cut through part `k` at `x` along it. What there is afterwards, each {steel, shift}: a steel about
## its own middle, and where that middle is in the space of the old one.
static func cut(s: Dictionary, k: int, x: float) -> Array[Dictionary]:
	var was: Dictionary = s.parts[k]; var parts: Array = []; var joins: Array = []; var pins: Array = []; var end: Array = [[-was.l * 0.5, x - KERF * 0.5], [x + KERF * 0.5, was.l * 0.5]]; var kept: Array[int] = [-1, -1]
	for i: int in (s.parts as Array).size(): if i != k: parts.append((s.parts[i] as Dictionary).duplicate())
	for e in 2:
		var l: float = end[e][1] - end[e][0]
		if l < SLIVER: continue
		var p := was.duplicate(); var mid: float = (end[e][0] + end[e][1]) * 0.5; p.l = l; p.at = was.at + was.turn * Vector3(mid, 0, 0); p.run = was.run + mid; kept[e] = parts.size(); parts.append(p)
	# Where a join or a pin was on the part that was cut says which end keeps it. Right in the cut, neither does.
	var side := func(at: Vector3) -> int:
		var q: float = ((was.turn as Quaternion).inverse() * (at - was.at)).x - x
		return -1 if absf(q) < 0.045 else kept[int(q > 0.0)]
	for j: Array in s.joins:
		var a: int = side.call(j[2]) if j[0] == k else j[0] - int(j[0] > k); var b: int = side.call(j[2]) if j[1] == k else j[1] - int(j[1] > k)
		if a >= 0 and b >= 0: joins.append([a, b, j[2]])
	for p: Dictionary in s.pins:
		var on := nearest(s, p.at); var q := p.duplicate(); q.on = side.call(p.at) if on[0] == k else on[0] - int(on[0] > k)
		if q.on >= 0: pins.append(q)
	return _apart(parts, joins, pins)


## Sort parts into bodies by what is still joined.
static func _apart(parts: Array, joins: Array, pins: Array) -> Array[Dictionary]:
	# A lead holds itself up and nothing else: of the things it runs between it stays with the first, and is torn from the rest.
	var body := _bodies(parts, joins.filter(func(j: Array) -> bool: return parts[j[0]].p != "lead" and parts[j[1]].p != "lead")); var goes := {}; var strands := _bodies(parts, joins.filter(func(j: Array) -> bool: return parts[j[0]].p == "lead" and parts[j[1]].p == "lead")); var tore := {}; var left: Array = []
	for j: Array in joins:
		if (parts[j[0]].p == "lead") == (parts[j[1]].p == "lead"): left.append(j); continue
		var lead: int = j[0] if parts[j[0]].p == "lead" else j[1]; var other: int = j[1] if lead == j[0] else j[0]; var strand := strands[lead]
		if not goes.has(strand): goes[strand] = body[other]
		if goes[strand] == body[other]: left.append(j)
		else: tore[strand] = true
	joins = left; body = _bodies(parts, joins); var count: int = 0 if body.is_empty() else (body.max() as int) + 1
	var out: Array[Dictionary] = []
	for b in count:
		var index := {}; var s := whole([])
		for k in parts.size(): if body[k] == b: index[k] = s.parts.size(); s.parts.append(parts[k])
		for j: Array in joins: if index.has(j[0]): s.joins.append([index[j[0]], index[j[1]], j[2]])
		for p: Dictionary in pins: if index.has(p.on): var q := p.duplicate(); q.erase("on"); s.pins.append(q)
		out.append({"steel": s, "shift": centre(s), "tore": range(parts.size()).any(func(k: int) -> bool: return body[k] == b and parts[k].p == "lead" and tore.has(strands[k]))})
	return out


## Which body each part is in, going by the joins given.
static func _bodies(parts: Array, joins: Array) -> Array[int]:
	var body: Array[int] = []; body.resize(parts.size()); body.fill(-1); var count := 0
	for k in parts.size():
		if body[k] >= 0: continue
		var todo: Array[int] = [k]
		while not todo.is_empty():
			var i: int = todo.pop_back()
			if body[i] >= 0: continue
			body[i] = count
			for j: Array in joins:
				if j[0] == i: todo.append(j[1])
				elif j[1] == i: todo.append(j[0])
		count += 1
	return body


## Move everything so that the middle is at nought. How far it was.
static func centre(s: Dictionary) -> Vector3:
	var by := middle(s)
	for p: Dictionary in s.parts: p.at -= by
	for j: Array in s.joins: j[2] -= by
	for p: Dictionary in s.pins: p.at -= by
	return by


## Two made one where they touch. `where` and the places are in the world; so is the middle, `shift`, of what is made.
static func together(a: Dictionary, at: Transform3D, b: Dictionary, bt: Transform3D, where: Vector3) -> Dictionary:
	var s := whole([]); var from: Array = [[a, at], [b, bt]]; var start: Array[int] = [0, (a.parts as Array).size()]
	for e in 2:
		var o: Dictionary = from[e][0]; var t: Transform3D = from[e][1]; var q := t.basis.get_rotation_quaternion()
		for p: Dictionary in o.parts: var n := p.duplicate(); n.at = t * p.at; n.turn = (q * p.turn).normalized(); s.parts.append(n)
		for j: Array in o.joins: s.joins.append([j[0] + start[e], j[1] + start[e], t * j[2]])
		for p: Dictionary in o.pins: var n := p.duplicate(); n.at = t * p.at; s.pins.append(n)
	s.joins.append([nearest(a, at.affine_inverse() * where)[0], start[1] + (nearest(b, bt.affine_inverse() * where)[0] as int), where])
	return {"steel": s, "shift": centre(s)}


# --- what it bears ------------------------------------------------------------------------------------

## What each pin bears, in newtons, turned as it is and with `extra` standing on it: [place, kilograms].
## `falls` is how hard things fall there. `held` is false if it could still swing or roll; `worst` is the hardest worked pin, 1 being all it can take.
## `strong` is what each pin bears, by one who has it already.
static func loads(s: Dictionary, turned := Basis.IDENTITY, extra: Array = [], falls := G, strong: Array[float] = []) -> Dictionary:
	var n: int = (s.pins as Array).size(); var each := PackedFloat32Array(); each.resize(n); var out := {"held": false, "each": each, "worst": 0.0}
	if n == 0: return out
	var kg := weigh(s); var push := Vector3(0, -kg * falls, 0); var twist := Vector3.ZERO
	for e: Array in extra: var f := Vector3(0, -e[1] * falls, 0); push += f; twist += (turned * (e[0] as Vector3)).cross(f)
	# The least effort that keeps it still, stronger pins doing more of it: six sums, one for each way it could go.
	var at: Array[Vector3] = []; var share: Array[float] = []; var holds: Array[float] = []
	for k in n: at.append(turned * (s.pins[k].at as Vector3)); holds.append(strong[k] if not strong.is_empty() else bears(s, s.pins[k])); share.append(holds[-1] / PIN)
	var m: Array = []
	for r in 6: var row: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]; row[6] = -(push[r] if r < 3 else twist[r - 3]); m.append(row)
	for k in n:
		var r := at[k]; var a: Array = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [0.0, -r.z, r.y], [r.z, 0.0, -r.x], [-r.y, r.x, 0.0]]
		for i in 6: for j in 6: m[i][j] += share[k] * (a[i][0] * a[j][0] + a[i][1] * a[j][1] + a[i][2] * a[j][2])
	var x := _solve(m)
	if x.is_empty():
		for k in n: each[k] = -push.y / n; out.worst = maxf(out.worst, each[k] / holds[k])
		out.each = each; return out
	for k in n:
		var r := at[k]; var f := (Vector3(x[0], x[1], x[2]) + Vector3(x[3], x[4], x[5]).cross(r)) * share[k]; each[k] = f.length(); out.worst = maxf(out.worst, each[k] / holds[k])
	out.held = true; out.each = each; return out


## Six sums in six unknowns, or [] if it can move some way without any pin minding.
static func _solve(m: Array) -> Array[float]:
	var big := 0.0
	for i in 6: big = maxf(big, m[i][i])
	for c in 6:
		var p := c
		for r in range(c + 1, 6): if absf(m[r][c]) > absf(m[p][c]): p = r
		if absf(m[p][c]) < maxf(0.0008, big * 0.00001): return []
		var t: Variant = m[c]; m[c] = m[p]; m[p] = t
		for r in 6:
			if r == c: continue
			var f: float = m[r][c] / m[c][c]
			if f != 0.0: for k in range(c, 7): m[r][k] -= f * m[c][k]
	var out: Array[float] = []
	for i in 6: out.append(m[i][6] / m[i][i])
	return out


## What one pin will bear now: less if the steel it is in is cold.
static func bears(s: Dictionary, p: Dictionary) -> float: return bears_in(s, p, nearest(s, p.at)[0])
## The same, by one who knows already which length it is in: that never changes, and looking for it is most of the work.
static func bears_in(s: Dictionary, p: Dictionary, part: int) -> float: return p.holds * lerpf(1.0, COLD_HOLDS, s.parts[part].cold)


static func chill(s: Dictionary, at: Vector3, reach: float) -> bool:
	var any := false
	for p: Dictionary in s.parts:
		var q: Vector3 = (p.turn as Quaternion).inverse() * (at - p.at); if (q.abs() - half(p)).max(Vector3.ZERO).length() < reach: p.cold = 1.0; any = true
	return any


## Square metres of a part that look out at something.
static func bare(p: Dictionary) -> float: var h: float = SHAPES[p.p][1]; var w: float = SHAPES[p.p][2]; return p.l * 2.0 * (h + w) + 2.0 * h * w
static func hottest(s: Dictionary) -> float: return s.parts.reduce(func(most: float, p: Dictionary) -> float: return maxf(most, p.get("hot", 0.0)), 0.0)


## Hot steel left alone for so long: how many joules it gave off.
static func dims(s: Dictionary, dt: float) -> float:
	var gave := 0.0
	for p: Dictionary in s.parts:
		if not p.has("hot"): continue
		# What it gives off goes by its heat four times over, and that can be summed over any length of time at once.
		var kg: float = SHAPES[p.p][0] * p.l; var t: float = pow(pow(p.hot, -3.0) + 3.0 * GLOWS * bare(p) / (kg * HOLDS) * dt, -1.0 / 3.0); gave += kg * HOLDS * (p.hot - t)
		if t > COOLED: p.hot = t
		else: p.erase("hot")
	return gave


static func thaw(s: Dictionary, dt: float) -> void: for p: Dictionary in s.parts: p.cold = maxf(0.0, p.cold - dt / THAW)


# --- keeping -------------------------------------------------------------------------------------------

## As much as one steel may be: lengths, joins, pins, and how far any of it is from its middle. What is over cannot be kept, so it is never made.
const MOST_PARTS := 200
const MOST_JOINS := 400
const MOST_PINS := 300
const REACH := 60.0
static func fits(parts: int, joins: int, pins: int) -> bool: return parts <= MOST_PARTS and joins <= MOST_JOINS and pins <= MOST_PINS
static func can_be_kept(s: Dictionary) -> bool:
	return fits(s.parts.size(), s.joins.size(), s.pins.size()) and s.parts.all(func(p: Dictionary) -> bool: return p.at.length() < REACH - 1.0) \
		and s.joins.all(func(j: Array) -> bool: return j[2].length() < REACH - 1.0) and s.pins.all(func(p: Dictionary) -> bool: return p.at.length() < REACH - 1.0)


static func _v(p: Vector3) -> Array: return [snappedf(p.x, 0.0001), snappedf(p.y, 0.0001), snappedf(p.z, 0.0001)]
static func _num(v: Variant) -> bool: return (v is float or v is int) and is_finite(v)
static func _place(v: Variant) -> bool: return v is Array and v.size() == 3 and v.all(_num) and Vector3(v[0], v[1], v[2]).length() < REACH


## A turn as it is saved. Rounded: a number next to nothing does not come back from a file as it went in.
static func turned(q: Quaternion) -> Array: return [snappedf(q.x, 0.000001), snappedf(q.y, 0.000001), snappedf(q.z, 0.000001), snappedf(q.w, 0.000001)]


static func _packed_part(p: Dictionary) -> Dictionary:
	var d := {"p": p.p, "l": snappedf(p.l, 0.0001), "at": _v(p.at), "turn": turned(p.turn), "run": snappedf(p.run, 0.0001), "full": p.full, "cold": snappedf(p.cold, 0.001)}
	if p.get("ours", false): d.ours = true
	if p.has("hot"): d.hot = snappedf(p.hot, 10.0)
	return d


static func packed(s: Dictionary) -> Dictionary:
	return {"parts": s.parts.map(_packed_part),
		"joins": s.joins.map(func(j: Array) -> Array: return [j[0], j[1], _v(j[2])]), "pins": s.pins.map(func(p: Dictionary) -> Dictionary: return {"at": _v(p.at), "holds": p.holds, "to": p.to})}


## A steel out of a saved game, or {} if any of it makes no sense.
static func unpacked(d: Variant) -> Dictionary:
	if not d is Dictionary or not d.get("parts") is Array or not d.get("joins") is Array or not d.get("pins") is Array or d.parts.is_empty() or not fits(d.parts.size(), d.joins.size(), d.pins.size()): return {}
	var s := whole([])
	for p: Variant in d.parts:
		if not p is Dictionary or not SHAPES.has(p.get("p")) or not _num(p.get("l")) or p.l < 0.05 or p.l > 30.0 or not _place(p.get("at")) or not _num(p.get("run")) or not p.get("full") is bool or not p.get("ours", false) is bool or not _num(p.get("hot", 0.0)) or not _num(p.get("cold")): return {}
		var q: Variant = p.get("turn"); if not q is Array or q.size() != 4 or not q.all(_num): return {}
		var turn := Quaternion(q[0], q[1], q[2], q[3]); if turn.length() < 0.5 or turn.length() > 2.0: return {}
		var n := part(p.p, p.l, Vector3(p.at[0], p.at[1], p.at[2]), turn if turn.is_normalized() else turn.normalized(), p.full); n.run = clampf(p.run, -40.0, 40.0); n.cold = clampf(p.cold, 0.0, 1.0); s.parts.append(n)
		if p.get("ours", false): n.ours = true
		if p.get("hot", 0.0) > COOLED: n.hot = minf(p.hot, POURED)
	for j: Variant in d.joins:
		if not j is Array or j.size() != 3 or not _num(j[0]) or not _num(j[1]) or int(j[0]) < 0 or int(j[1]) < 0 or int(j[0]) >= s.parts.size() or int(j[1]) >= s.parts.size() or not _place(j[2]): return {}
		s.joins.append([int(j[0]), int(j[1]), Vector3(j[2][0], j[2][1], j[2][2])])
	for p: Variant in d.pins:
		if not p is Dictionary or not _place(p.get("at")) or not _num(p.get("holds")) or p.holds <= 0.0 or p.holds > 200000.0 or p.get("to") not in ["hull", "winch"]: return {}
		s.pins.append({"at": Vector3(p.at[0], p.at[1], p.at[2]), "holds": float(p.holds), "to": p.to})
	return s
