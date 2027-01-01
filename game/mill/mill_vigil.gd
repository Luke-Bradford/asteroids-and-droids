class_name MillVigil
extends Node3D
## What happens in the garden. The things the crew left to be found there, and the last scene: once the works are stopped, the
## lights out, and nobody moves, whoever waters the garden comes down and does the rounds it was taught. It carries nothing: the air
## is damp, and the wet gathers on its feelers as it goes. It lets that run down on the shoot, and what is left into the one cup that is not on its hook,
## which stands full at the foot of the welded door. Then it knocks three times, and waits. Frightened off, it comes another time. Places are in the commons' own space.

## The end wall as it is seen, and the ground: what its feet find.
const WALL := 49.93
const R := StalkerModel.RIDE
const SHOOT := Vector3(-1.5, 0.6, 25.3)
## Where on the door it knocks: where the paint is worn away.
const PATCH := Vector3(0.62, 0.72, 49.6)
## The leaves of the door stand out from the wall this far down the room, and the cup stands at the foot of them.
const LEAF := 49.7
const CUP := Vector3(0.24, 0.004, 48.95)
## The garden's middle, and how high its white seat, its lip and its soil stand, by how far out: what it walks on there.
const BED := Vector3(0, 0, 27)
const SEAT := 0.49
const COMES: Array = [Vector3(11.8, 7.9, WALL - R), Vector3(9.4, 7.3, WALL - R), Vector3(8.3, 4.2, WALL - R), Vector3(8.0, 1.5, WALL - R), Vector3(7.7, R, WALL - 1.5), Vector3(4.2, R, 43.0), Vector3(-1.2, R, 37.4), Vector3(-3.6, R, 32.2), Vector3(-3.2, SEAT + R, 29.3), Vector3(-3.45, SEAT + R, 27.0), Vector3(-2.85, SEAT + R, 25.0), Vector3(-1.85, 1.10, 24.7)]
const REARS: Array = [Vector3(0.40, R, 48.3), Vector3(0.56, 0.46, 49.0), Vector3(0.62, 1.02, LEAF - R - 0.04)]
const LEAVES: Array = [Vector3(5.0, R, 45.6), Vector3(7.7, R, WALL - 1.5), Vector3(8.0, 1.5, WALL - R), Vector3(8.6, 4.4, WALL - R), Vector3(9.6, 7.4, WALL - R), Vector3(12.0, 8.0, WALL - R)]
## How long nobody must have moved, seconds, and how long it stays away once frightened.
const STILL := 9.0
const SHY := 35.0
## How near is too near, how near it comes of itself to have a look, and how fast somebody may move while it is looking.
const NEAR := 2.3
const LOOKS := 3.1
const HOLD := 0.5
## The widest it goes round the garden, and the part of the floor it keeps to: clear of whatever stands along the walls.
const ROUNDS := 5.3
const FLOOR := Rect2(-9.5, 9.0, 19.0, 37.0)
## What it cannot walk through, and how wide it wants the way: benches and tables get pushed about, so it looks each time it sets off.
const GIRTH := 0.55
const CELL := 0.5
## Where it may look for a way round: the floor, and up to the foot of the door.
const WAYS := Rect2(-9.5, 9.0, 19.0, 39.5)
const WALKS := 1.6
const RUNS := 5.0
const BACKS := 2.2
## How fast it can turn about, radians a second, going its rounds and in flight: no faster than it can get its feet under it.
const TURNS := 1.9
const WHIRLS := 5.5

var game: MillGame
var sim: MillSim
var model := StalkerModel.new()
## What it is about: "", comes, waters, nears, looks, round, fills, rears, knocks, waits, hears, leaves.
var act := ""
var wait := 0.0
## What last sent it off.
var why := ""
var _still := 0.0
var _since := 0.0
var _path := Curve3D.new()
var _gone := 0.0
## Where it goes once it has backed off: while there is anything here it goes backwards.
var _then: Array = []
var _pads := 0.0
var _beat := 0
var _at := Transform3D.IDENTITY
var _drops := GPUParticles3D.new()
var cup: MeshInstance3D
## How far it is leaning into a knock.
var _lean := 0.0
## Shown by somebody else's word: where it is to be next.
var _to := Transform3D.IDENTITY
const ACTS: Array[String] = ["", "comes", "waters", "nears", "looks", "round", "fills", "rears", "knocks", "waits", "hears", "leaves"]


func setup(g: MillGame) -> void:
	game = g; sim = g.sim; position = Vector3(0, 0, MillView.CREW); add_child(model); model.build(); model.visible = false
	var p := ParticleProcessMaterial.new(); p.direction = Vector3(0, -1, 0); p.spread = 10; p.initial_velocity_min = 0.2; p.initial_velocity_max = 0.5; p.gravity = Vector3(0, -9.8, 0); _drops.process_material = p; _drops.amount = 14; _drops.lifetime = 0.3; _drops.emitting = false; _drops.position = SHOOT + Vector3(0, 0.55, 0); _drops.visibility_aabb = AABB(Vector3.ONE * -2, Vector3.ONE * 4)
	var ball := SphereMesh.new(); ball.radius = 0.006; ball.height = 0.018; ball.radial_segments = 6; ball.rings = 3; var wet := StandardMaterial3D.new(); wet.albedo_color = Color(0.55, 0.62, 0.66); wet.roughness = 0.05; wet.metallic_specular = 0.9; ball.material = wet; _drops.draw_pass_1 = ball; add_child(_drops)
	cup = game.view.crew.put("Cup", Vector3.ZERO); cup.reparent(self, false); _settle(cup); cup.transform = Transform3D(Basis(Vector3.UP, 2.4), CUP)


## Water that stands quite still gives a lamp back as a point too bright to look at. It shows the room, and no more than that.
func _settle(c: MeshInstance3D) -> void:
	for k in c.mesh.get_surface_count():
		if c.mesh.surface_get_material(k).resource_name != "wet": continue
		var m := StandardMaterial3D.new(); m.albedo_color = Hall.PAINTS.wet[0]; m.roughness = 0.1; m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; c.set_surface_override_material(k, m)


## Whoever is in the commons, and which of them it has come to look at: the nearest.
func _there() -> Array[Dictionary]: return game.folk().filter(func(f: Dictionary) -> bool: return f.at.z > MillView.CREW and f.at.x < MillPorch.AT.x)
func _whom() -> Dictionary:
	var best := {}; for f in _there(): if best.is_empty() or model.global_position.distance_to(f.at) < model.global_position.distance_to(best.at): best = f
	return best if not best.is_empty() else game.folk()[0]


func tell() -> Dictionary: return {"act": act, "at": _at, "look": model._look if model._look != null else Vector3.INF, "lean": _lean, "wet": _drops.emitting, "shook": game.air.tremor if act == "hears" else 0.0}


## Show what it does elsewhere.
func shadow(d: Variant) -> void:
	if not d is Dictionary or not d.get("act") is String or not d.act in ACTS or not MillWire.stands(d.get("at")) or not MillWire.num(d.get("lean")) or not d.get("wet") is bool or not MillWire.num(d.get("shook")) or not d.get("look") is Vector3: return
	if act == "" and d.act != "": _to = d.at; _at = d.at; model.move(global_transform * _at, 0.016, _ground); model.visible = true
	elif d.act == "" and act != "": model.visible = false
	act = d.act; _to = d.at; _lean = clampf(d.lean, 0.0, 1.0); _drip(d.wet); model.still(act in ["waits", "hears"]); model.look_at_point(d.look); game.air.tremor = maxf(game.air.tremor, clampf(d.shook, 0.0, 0.2))


func step(dt: float) -> void:
	if act == "" and _there().is_empty(): return
	_notice(); wait -= dt
	if act == "":
		_still = _still + dt if sim.story.may_come(sim) and _hidden() and wait <= 0.0 else 0.0
		if _still > STILL: _begin()
		return
	_since += dt
	if act not in ["hears", "leaves"] and _startled(): _off(); return
	match act:
		"comes": if _walk(WALKS, dt): _do("waters")
		"waters":
			model.look_at_point(to_global(SHOOT)); _drip(_since > 1.2 and _since < 5.2); if _drops.emitting and _tick(0.9): _sound("drip", SHOOT, 0.5, randf_range(0.9, 1.2), 8.0)
			if _since > 6.0: _go(_to_see()); _do("nears"); model.look_at_point(_whom().eye.origin)
		"nears": if _walk(WALKS, dt): _do("looks")
		"looks": 
			model.look_at_point(_whom().eye.origin)
			if _since > 4.5: _go(_to_door()); _do("round"); sim.story.seen = true; model.look_at_point(null)
		"round": if _walk(WALKS, dt): _do("fills"); model.look_at_point(to_global(CUP))
		"fills":
			_drip(_since > 1.0 and _since < 3.0); if _beat == 0 and _since > 0.7: _beat = 1; _sound("cup", CUP, 0.35, 1.25, 14.0)
			if _beat > 0 and _since > 0.7 + _beat * 0.55 and _beat < 5: _beat += 1; _sound("drip", CUP, 0.6, randf_range(1.3, 1.6), 10.0)
			if _since > 3.6: _go(REARS); _do("rears")
		"rears": if _walk(WALKS * 0.6, dt): _do("knocks")
		"knocks": 
			model.look_at_point(to_global(PATCH)); _lean = move_toward(_lean, 0.0, dt * 4.0); if _tick(0.62): _knock(PATCH, 0.8, 1.0); _lean = 1.0
			if _beat == 3: _do("waits")
		"waits": if _since > 6.5: _do("hears")
		# From the other side. It has done this every day for sixty years, and nothing ever answered.
		"hears":
			if _beat < 3 and _tick(0.95): _knock(PATCH + Vector3(0, 0.6, 1.2), 1.0, 0.62); game.air.tremor = maxf(game.air.tremor, 0.10)
			if _beat == 3 and _since > 4.6: _flee([model.position] + LEAVES); _do("leaves"); _sound("tread2", PATCH, 0.7, 1.4, 16.0); sim.story.end(sim)
		"leaves": if _walk(RUNS, dt): act = ""; model.visible = false; model.still(false)


## What has gathered on it, let run down: on the shoot, or at the door into the cup.
func _drip(on: bool) -> void: _drops.emitting = on; _drops.position = (CUP + Vector3(0, 0.34, 0)) if act == "fills" else SHOOT + Vector3(0, 0.55, 0)


func _do(what: String) -> void: act = what; _since = 0.0; _beat = 0; _drops.emitting = false; model.still(what in ["waits", "hears"])


## True once each so many seconds of what it is doing.
func _tick(every: float) -> bool:
	if _since <= _beat * every + (1.0 if act == "knocks" else 0.0): return false
	_beat += 1; return true


# --- what is there to be found ---------------------------------------------------------------------------------

func _notice() -> void:
	if not sim.flags.has("row") and _sees(Commons.COUNTER + Vector3(-0.1, 0.95, 0), 3.2): sim.flags.row = true
	if not sim.flags.has("door") and _sees(Commons.LAST, 4.6): sim.flags.door = true


func _sees(p: Vector3, near: float) -> bool: var to := to_global(p) - game.camera.position; return to.length() < near and to.normalized().dot(-game.camera.basis.z) > 0.88


# --- coming and going --------------------------------------------------------------------------------------------

func lit() -> bool: return _there().any(func(f: Dictionary) -> bool: return f.lamp)


## Nobody showing a light, and nobody moving.
func _hidden() -> bool: var all := _there(); return not all.is_empty() and all.all(func(f: Dictionary) -> bool: return not f.lamp and f.pace < 0.15)


func _startled() -> bool:
	return not sim.story.may_come(sim) or _there().any(func(f: Dictionary) -> bool: return f.lamp or f.pace > (HOLD if act in ["nears", "looks"] else 4.0) or f.at.distance_to(model.global_position) < NEAR)


func _begin() -> void: _go(COMES); _do("comes"); _still = 0.0; model.look_at_point(null); _at = _pose(0.0); _lean = 0.0; model.move(global_transform * _at, 0.016, _ground); model.visible = true


## Down off the garden and across to whoever is there, round the garden and not over it, stopping short.
func _to_see() -> Array:
	var you := to_local(_whom().at); var way: Array = [model.position, Vector3(-2.3, SEAT + R, 24.0), Vector3(-3.4, R, 22.7)]; way.append_array(_about(way.back(), you)); var last: Vector3 = way.back(); var to := Vector3(you.x, R, you.z); var short := last.distance_to(to) - LOOKS
	if short > 0.5: var stop := last.move_toward(to, short); way.append(Vector3(clampf(stop.x, FLOOR.position.x, FLOOR.end.x), R, clampf(stop.z, FLOOR.position.y, FLOOR.end.y)))
	return way


func _to_door() -> Array: var way: Array = [model.position]; way.append_array(_about(model.position, Vector3(0, R, 41.0))); way.append_array([Vector3(0.0, R, 43.0), REARS[0]]); return way


## The corners to turn on the way from one place on the floor to another, so as to keep outside the garden: by the shorter way round it.
static func _about(from: Vector3, to: Vector3) -> Array:
	var a := Vector2(from.x - BED.x, from.z - BED.z); var b := Vector2(to.x - BED.x, to.z - BED.z); var out: Array = []
	if Geometry2D.get_closest_point_to_segment(Vector2.ZERO, a, b).length() > ROUNDS - 0.6: return out
	var turn := a.angle_to(b); var n := maxi(1, ceili(absf(turn) / 0.6))
	for k in range(1, n + 1):
		var q := a.normalized().rotated(turn * k / n) * ROUNDS; out.append(Vector3(q.x + BED.x, R, q.y + BED.z)); if Geometry2D.get_closest_point_to_segment(Vector2.ZERO, q, b).length() > ROUNDS - 0.6: break
	return out


## How it gets its feet on the floor before it goes anywhere else: over the edge of the garden. It does not fly.
static func _down(from: Vector3) -> Array:
	if from.y < R + 0.05 or from.z > BED.z + ROUNDS: return []
	var out := Vector2(from.x - BED.x, from.z - BED.z); out = out.normalized() if out.length() > 0.2 else Vector2(-1, 0); var lip := out * 3.25; var foot := out * 5.0; return [Vector3(BED.x + lip.x, SEAT + R, BED.z + lip.y), Vector3(BED.x + foot.x, R, BED.z + foot.y)]


## Off, by the way it came, round whichever side of the garden is nearer.
func _off() -> void:
	if act in ["", "leaves"]: return
	why = "stopped" if not sim.story.may_come(sim) else ("lamp" if _there().any(func(f: Dictionary) -> bool: return f.lamp) else ("moved" if _whom().at.distance_to(model.global_position) >= NEAR else "near"))
	sim.story.seen = false; _lean = 0.0; model.look_at_point(null)
	var from := model.position; var way: Array = [from]; if from.y > R + 0.3 and from.x > 6.0 and from.z > BED.z + ROUNDS: way.append_array(LEAVES.slice(2) if from.y < 4.0 else LEAVES.slice(4))
	else:
		way.append_array(_down(from))
		if from.z < 32.0: way.append(Vector3(-5.6 if from.x < 0.0 else 5.6, R, 27.0)); way.append(Vector3(-2.0 if from.x < 0.0 else 4.0, R, 37.5))
		way.append_array(LEAVES)
	_flee(way); _do("leaves"); wait = SHY; _sound("tread1", from, 0.7, 1.5, 16.0)


# --- walking ------------------------------------------------------------------------------------------------------

## Off, as fast as it can go. Up against the door it lets itself down backwards before it turns.
func _flee(way: Array) -> void:
	var from: Vector3 = way[0]; if from.y < R + 0.05 or from.z < REARS[0].z or from.x > 6.0: _go(way); return
	_go([from, REARS[1], REARS[0]] if from.z > REARS[1].z else [from, REARS[0]]); _then = [REARS[0]] + way.slice(1)


## To go back the way it is not facing it walks a small loop, as anything long and heavy does, on whichever side has the room.
func _loops(points: Array) -> Array:
	if points.size() < 2 or (points[0] as Vector3).y > R + 0.05 or (points[1] as Vector3).y > R + 0.05: return points
	var from: Vector3 = points[0]; var on := ((points[1] as Vector3) - from).normalized(); var faces := -_at.basis.z; faces = Vector3(faces.x, 0, faces.z).normalized(); if faces.dot(on) > -0.15: return points
	var side := faces.cross(Vector3.UP); if side.dot(on) < 0.0: side = -side
	for s: float in [1.0, -1.0]:
		var far := from + side * s * 1.5; if FLOOR.has_point(Vector2(far.x, far.z)) and Vector2(far.x - BED.x, far.z - BED.z).length() > 4.4 and _open(from + side * s * 0.5, far): side *= s; break
	return [from, from + faces * 0.34 + side * 0.42, from - faces * 0.10 + side * 0.98] + points.slice(1)


## Whether anything stands in its way there: a bench, a table, whatever has been left.
func _blocked(p: Vector3) -> bool:
	var ball := SphereShape3D.new(); ball.radius = GIRTH; var ask := PhysicsShapeQueryParameters3D.new(); ask.shape = ball; ask.collision_mask = 3; ask.transform = Transform3D(Basis.IDENTITY, to_global(Vector3(p.x, GIRTH + 0.1, p.z)))
	return get_world_3d().direct_space_state.intersect_shape(ask, 4).any(func(h: Dictionary) -> bool: return not h.collider is CharacterBody3D)


func _open(a: Vector3, b: Vector3) -> bool: var n := ceili(a.distance_to(b) / 0.25); return not range(1, n).any(func(k: int) -> bool: return _blocked(a.lerp(b, k / float(n))))


## The same way, but round whatever stands on it, and not up against anybody in going round.
func _round(points: Array) -> Array:
	var out: Array = [points[0]]; var grid: AStarGrid2D = null; var keep := WAYS.grow(0.3)
	for k in range(1, points.size()):
		var a: Vector3 = out.back(); var b: Vector3 = points[k]; var last := k == points.size() - 1
		if not last and is_equal_approx(b.y, R) and keep.has_point(Vector2(b.x, b.z)) and is_equal_approx((points[k + 1] as Vector3).y, R) and _blocked(b): continue
		if maxf(a.y, b.y) > R + 0.05 or not keep.has_point(Vector2(a.x, a.z)) or not keep.has_point(Vector2(b.x, b.z)) or (_open(a, b) and not (last and _blocked(b))): out.append(b); continue
		if grid == null: grid = _grid()
		var from := _cell(a); var to := _cell(b); grid.set_point_solid(from, false); var way := grid.get_point_path(from, to, true); var at := 0
		# Only the corners it must turn on.
		while at < way.size() - 1:
			var next := at + 1
			for j in range(way.size() - 1, at + 1, -1): if _open(Vector3(way[at].x, R, way[at].y), Vector3(way[j].x, R, way[j].y)): next = j; break
			at = next; if at < way.size() - 1 or (last and _blocked(b)): out.append(Vector3(way[at].x, R, way[at].y))
		if not (last and _blocked(b)): out.append(b)
	return out


static func _cell(p: Vector3) -> Vector2i: return Vector2i(roundi((clampf(p.x, WAYS.position.x, WAYS.end.x) - WAYS.position.x) / CELL), roundi((clampf(p.z, WAYS.position.y, WAYS.end.y) - WAYS.position.y) / CELL))


func _grid() -> AStarGrid2D:
	var g := AStarGrid2D.new(); g.region = Rect2i(0, 0, int(WAYS.size.x / CELL) + 1, int(WAYS.size.y / CELL) + 1); g.cell_size = Vector2(CELL, CELL); g.offset = WAYS.position; g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update()
	var folk := _there().map(func(f: Dictionary) -> Vector3: return to_local(f.at))
	for x in g.region.size.x:
		for y in g.region.size.y:
			var p := WAYS.position + Vector2(x, y) * CELL; var here := Vector3(p.x, R, p.y)
			if Vector2(p.x - BED.x, p.y - BED.z).length() < ROUNDS - 0.6 or folk.any(func(f: Vector3) -> bool: return Vector2(f.x - p.x, f.z - p.y).length() < NEAR + 0.3) or _blocked(here): g.set_point_solid(Vector2i(x, y))
	return g


func _go(points: Array) -> void:
	_then = []; points = _round(_loops(points)); _path = Curve3D.new(); _path.bake_interval = 0.1; _gone = 0.0
	for k in points.size():
		var before: Vector3 = points[maxi(0, k - 1)]; var after: Vector3 = points[mini(points.size() - 1, k + 1)]; var here: Vector3 = points[k]; var lean := (after - before).normalized() * minf(here.distance_to(before) if k > 0 else 1.0, here.distance_to(after) if k < points.size() - 1 else 1.0) * 0.33
		_path.add_point(here, -lean, lean)


## Up is out from the wall while it is on the wall, and comes round to plain up where the two meet.
static func up_at(p: Vector3) -> Vector3: return Vector3(0, 0, -1).slerp(Vector3.UP, smoothstep(0.0, 1.1, WALL - R - p.z)) if p.z > WALL - R - 1.1 else Vector3.UP


func _pose(d: float) -> Transform3D:
	var p := _path.sample_baked(d); var on := _path.sample_baked(minf(d + 0.3, _path.get_baked_length())) - _path.sample_baked(maxf(0.0, d - 0.3)); var up := up_at(p); if absf(on.normalized().dot(up)) > 0.98: on = Vector3.DOWN if up.y < 0.5 else Vector3.BACK
	return Transform3D(Basis.looking_at(on if _then.is_empty() else -on, up), p)


## Where it ought to be, but facing no further round from the way it faced than `most`.
func _turned(to: Transform3D, most: float) -> Transform3D:
	var was := Quaternion(_at.basis.orthonormalized()); var want := Quaternion(to.basis); var off := was.angle_to(want); return to if off <= most else Transform3D(Basis(was.slerp(want, most / off)), to.origin)


## On along the path. True at the end of it.
func _walk(pace: float, dt: float) -> bool:
	if not _then.is_empty(): pace = minf(pace, BACKS); if _gone >= _path.get_baked_length() - 0.01: _go(_then)
	var long := _path.get_baked_length(); var slow := clampf(minf(_gone + 0.25, long - _gone + 0.12) / 0.8, 0.15, 1.0)
	# It turns first and then goes: hardly at all while it still has its back to the way.
	var off := Quaternion(_at.basis.orthonormalized()).angle_to(Quaternion(_pose(_gone).basis)); slow *= lerpf(1.0, 0.10, smoothstep(0.5, 1.6, off))
	_gone = minf(long, _gone + pace * slow * dt); _pads += maxf(pace * slow, 0.35 if off > 0.3 else 0.0) * dt; _at = _turned(_pose(_gone), (WHIRLS if pace > WALKS else TURNS) * dt)
	if _pads > 0.62: _pads = 0.0; _sound("tread%d" % randi_range(1, 4), _at.origin, 0.16 if pace < 3.0 else 0.4, 1.7, 9.0)
	return _gone >= long - 0.01 and _then.is_empty()


## How high the ground is under a place: the floor, or the garden.
static func high_at(p: Vector3) -> float: var out := Vector2(p.x - BED.x, p.z - BED.z).length(); return 0.0 if out > 3.69 else (SEAT if out > 2.98 else (0.62 if out > 2.72 else lerpf(0.60, 0.42, out / 2.72)))


## A line from its feet to the garden, the floor, the end wall or the door in it, whichever it meets first.
func _ground(from: Vector3, way: Vector3) -> Variant:
	var p := to_local(from); var best := 2.0; var wall := LEAF if absf(p.x) < 1.2 and p.y < 2.6 else WALL
	if Vector2(p.x - BED.x, p.z - BED.z).length() < 5.5:
		for k in range(0, 25): var q := p + way * (k / 24.0); if q.y <= high_at(q): return to_global(Vector3(q.x, high_at(q), q.z))
		return null
	if way.y < -0.0001: best = minf(best, p.y / -way.y)
	if way.z > 0.0001: best = minf(best, (wall - p.z) / way.z)
	return from + way * best if best >= 0.0 and best <= 1.0 else null


## Drawn between the steps of the physics.
func show_as(dt: float) -> void:
	if act == "": return
	if game.follows(): _at = _at.interpolate_with(_to, 1.0 - exp(-dt * 9.0)) if _at.origin.distance_to(_to.origin) < 2.0 else _to
	model.move(global_transform * _at.translated_local(Vector3(0, -0.09 * _lean, -0.03 * _lean)), dt, _ground)


func _knock(at: Vector3, loud: float, pitch: float) -> void: _sound("knock", at, loud, pitch, 26.0)
func _sound(name: String, at: Vector3, loud: float, pitch: float, far: float) -> void: game.air.at(name, to_global(at), loud, pitch, far)
