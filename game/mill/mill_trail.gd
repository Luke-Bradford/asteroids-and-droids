class_name MillTrail
extends Node3D
## The wet prints of the thing that took something: from where it was seen running, over the floor, to where it keeps things
## (docs/superpowers/specs/2027-01-01-the-trail.md). Which way it went is the ship's to know (MillSim.wet), so it is saved, and both who play are told of it;
## the prints along it are laid by each for their own eyes.

## Seconds until all of it is dry, and how long one print takes to go. The end of the way dries last.
const LASTS := 720.0
const DRIES := 90.0
## One picture of prints is a stride long.
## How many strides are drawn, tools/prints.py.
const PRINTS := 4
const STRIDE := 1.0
const WIDE := 0.64
## How far it has to have gone for another place on its way, and how many there may be.
const APART := 0.5
const MOST := 80
## What would come up under somebody's eyes, and nearer than this, waits until they look away. Further off it soaks in, in so long.
const CLOSE := 9.0
const SOAKS := 1.6
## It is heard for so long after it is out of sight, so quick, from so far off.
const HEARD := 5.5
const PACE := 6.0
const CARRIES := 22.0
## The floor it goes by, in squares of a metre, and the ball that has to have room there.
const FLOOR := Rect2i(-20, 6, 41, 89)
const ROOM := 0.28
const KNEE := 0.42

static var _wet: Array[Texture2D] = []
static var _film: Texture2D

var game: MillGame
## Each print that lies: the decal, how far along all of it, and since when.
var _prints: Array[Dictionary] = []
## Where one is still to come: a place and the way it points, and how far along.
var _waits: Array[Dictionary] = []
var _when := -1.0
var _laid := [0, 0]
var _heard := INF
var _tread := 0.0
var _slow := 0.0


func setup(g: MillGame) -> void: game = g


# --- the way it went ---------------------------------------------------------------------------------------------

static func none() -> Dictionary: return {"ran": PackedVector3Array(), "rest": PackedVector3Array(), "when": 0.0}
static func packed(w: Dictionary) -> Array: return [_flat(w.ran), _flat(w.rest), snappedf(w.when, 0.1)]
static func _flat(way_: PackedVector3Array) -> Array:
	var out: Array = []; for p in way_: out.append_array([snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)])
	return out
## What is read from a file or told by another machine.
static func sound(v: Variant) -> bool:
	return v is Array and v.size() == 3 and MillWire.num(v[2]) and [v[0], v[1]].all(func(w: Variant) -> bool: return w is Array and w.size() % 3 == 0 and w.size() <= MOST * 3 and w.all(func(x: Variant) -> bool: return MillWire.num(x) and absf(x) < 200.0))
static func unpacked(v: Array) -> Dictionary: return {"ran": _ways(v[0]), "rest": _ways(v[1]), "when": float(v[2])}
static func _ways(flat: Array) -> PackedVector3Array:
	var out := PackedVector3Array(); for k in range(0, flat.size(), 3): out.append(Vector3(flat[k], flat[k + 1], flat[k + 2]))
	return out


## It sets off. What lay there before is as good as dry.
func begins() -> void: game.sim.wet = none(); game.sim.wet.when = game.sim.time


## It runs, and here it has its feet on the floor.
func runs(at: Vector3) -> void:
	var ran: PackedVector3Array = game.sim.wet.ran; if ran.size() >= MOST or (not ran.is_empty() and ran[-1].distance_to(at) < APART): return
	ran.append(at); game.sim.wet.ran = ran


## Nobody sees it any more. It goes home from here, by the floor that is open.
func home(from: Vector3, to: Vector3) -> void: game.sim.wet.rest = way(from, to); _heard = 0.0; _tread = 0.0


## The shortest way over the open floor of the hall, cut straight wherever nothing stands between, and its corners rounded.
func way(from: Vector3, to: Vector3) -> PackedVector3Array:
	var space := get_world_3d().direct_space_state; var ball := SphereShape3D.new(); ball.radius = ROOM; var q := PhysicsShapeQueryParameters3D.new(); q.shape = ball; q.collision_mask = 1 | MillClimb.CLING
	var grid := AStarGrid2D.new(); grid.region = FLOOR; grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; grid.update(); var ends: Array[Vector2i] = [Vector2i.ZERO, Vector2i.ZERO]; var off := [INF, INF]; var wants: Array[Vector3] = [from, to]
	for z in range(FLOOR.position.y, FLOOR.end.y): for x in range(FLOOR.position.x, FLOOR.end.x):
		q.transform.origin = Vector3(x, KNEE, z); var at := Vector2i(x, z)
		if not space.intersect_shape(q, 1).is_empty(): grid.set_point_solid(at); continue
		for k in 2: var d := Vector2(wants[k].x - x, wants[k].z - z).length_squared(); if d < off[k]: off[k] = d; ends[k] = at
	var cells := grid.get_id_path(ends[0], ends[1]); if cells.size() < 2: return PackedVector3Array()
	var all: Array[Vector3] = []; for c in cells: all.append(Vector3(c.x, 0, c.y))
	all[-1] = Vector3(to.x, 0, to.z) if off[1] < 2.0 else all[-1]
	var out: Array[Vector3] = [all[0]]; var k := 0
	while k < all.size() - 1:
		var j := all.size() - 1; while j > k + 1 and not _open(q, space, all[k], all[j]): j -= 1
		out.append(all[j]); k = j
	for turn in 2:
		var round_: Array[Vector3] = [out[0]]; for n in out.size() - 1: var a := out[n]; var b := out[n + 1]; var by := minf(0.25, 1.2 / maxf(a.distance_to(b), 0.01)); round_.append(a.lerp(b, by)); round_.append(b.lerp(a, by))
		round_.append(out[-1]); out = round_
	return PackedVector3Array(out.slice(0, MOST))


func _open(q: PhysicsShapeQueryParameters3D, space: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3) -> bool:
	q.transform.origin = a + Vector3(0, KNEE, 0); q.motion = b - a; var far := space.cast_motion(q); q.motion = Vector3.ZERO; return far[1] >= 1.0


# --- what is seen of it -----------------------------------------------------------------------------------------

func lying() -> Array[Dictionary]: return _prints


func show_as(dt: float) -> void:
	var w: Dictionary = game.sim.wet; var age: float = game.sim.time - w.when
	if w.when != _when: _clear(); _when = w.when
	if w.ran.is_empty() and w.rest.is_empty(): return
	if age > LASTS or age < -5.0:
		_clear(); if not game.follows(): game.sim.wet = none()
		return
	_plan(0, w.ran); _plan(1, w.rest); _lay(age)
	_slow -= dt; if _slow > 0.0: return
	_slow = 0.1; var whole := _long(w.ran) + _long(w.rest)
	for p in _prints:
		var dry: float = LASTS - DRIES - (LASTS * 0.5) * (1.0 - p.along / maxf(whole, 1.0)); var much: float = 1.0 - smoothstep(0.0, DRIES, age - dry); if p.soaks: much *= smoothstep(0.0, SOAKS, age - p.since)
		(p.seen as Decal).modulate.a = much; (p.seen as Decal).visible = much > 0.01


## Feet going away, after it is out of sight.
func goes(dt: float) -> void:
	if _heard > HEARD: return
	_heard += dt; _tread -= dt; if _tread > 0.0: return
	_tread = 0.17; var at := _on(game.sim.wet.rest, minf(_heard * PACE, _long(game.sim.wet.rest)))
	if not at.is_empty(): game.air.at("tread%d" % randi_range(1, 4), at[0] + Vector3(0, 0.1, 0), lerpf(0.55, 0.12, _heard / HEARD), 1.6, CARRIES)


static func _long(way_: PackedVector3Array) -> float:
	var d := 0.0; for k in way_.size() - 1: d += way_[k].distance_to(way_[k + 1])
	return d
## The place so far along, and the way it goes there.
static func _on(way_: PackedVector3Array, far: float) -> Array:
	for k in way_.size() - 1:
		var d := way_[k].distance_to(way_[k + 1]); if far <= d and d > 0.001: return [way_[k].lerp(way_[k + 1], far / d), (way_[k + 1] - way_[k]) / d]
		far -= d
	return [way_[-1], (way_[-1] - way_[-2]).normalized()] if way_.size() > 1 else []


## Every whole stride of it that has no print yet.
func _plan(which: int, way_: PackedVector3Array) -> void:
	var long := _long(way_)
	while (_laid[which] + 1) * STRIDE <= long:
		var far: float = (_laid[which] + 0.5) * STRIDE; _laid[which] += 1; var at := _on(way_, far); var flat := Vector3(at[1].x, 0, at[1].z); if flat.length() < 0.5: continue
		_waits.append({"at": at[0], "way": flat.normalized(), "along": far + (_long(game.sim.wet.ran) if which == 1 else 0.0), "runs": which == 0, "n": _laid[which]})


func _lay(age: float) -> void:
	for k in mini(_waits.size(), 12):
		var w: Dictionary = _waits.pop_front(); var seen: bool = not w.runs and game.dread.sees(w.at + Vector3(0, 0.05, 0))
		if seen and game.camera.global_position.distance_to(w.at) < CLOSE: _waits.append(w); continue
		_prints.append({"seen": _print(w), "along": w.along, "since": age, "soaks": seen, "at": w.at}); _slow = 0.0


func _print(w: Dictionary) -> Decal:
	if _wet.is_empty(): _wet.assign(range(PRINTS).map(func(k: int) -> Texture2D: return load("res://mill/print_%d.png" % k))); _film = load("res://mill/print_film.png")
	var d := Decal.new(); d.texture_albedo = _wet[w.n * 7 % PRINTS if w.n % 8 < 4 else (w.n * 3 + 1) % PRINTS]; d.texture_orm = _film; d.size = Vector3(WIDE, 0.4, STRIDE); d.normal_fade = 0.6; d.upper_fade = 0.3; d.lower_fade = 0.3; d.cull_mask = 1 | Hall.UNDERFOOT; d.modulate.a = 0.0
	d.distance_fade_enabled = true; d.distance_fade_begin = 20.0; d.distance_fade_length = 6.0; d.basis = Basis.looking_at(w.way); d.position = w.at; add_child(d); return d


func _clear() -> void:
	for p in _prints: (p.seen as Node).queue_free()
	_prints.clear(); _waits.clear(); _laid = [0, 0]
