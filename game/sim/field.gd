class_name Field
extends RefCounted
## The dark round the ship: asteroids as solid matter, the ship moving among them in three
## dimensions, the instruments that find them and the lasers that cut them. No graphics.
##
## The ship knows only what its instruments have told it. Radar finds things and how fast
## they close, not what they are. Lidar measures the side it can see. Weight tells solid
## from hollow. What a rock is made of shows only in the light it gives off when it burns.

signal said(text: String, kind: String)
signal happened(what: String, where: Vector3)
## Ore brought in by the tractor.
signal landed(ore: String, amount: float)

const COUNT := 26
const SPREAD := 1500.0
const TALL := 420.0
const LASER_RANGE := 260.0
const TRACTOR_RANGE := 340.0
const RADAR_RANGE := 900.0
const SWEEP_RANGE := 1300.0
const DEEP_RANGE := 3000.0
const LIDAR_RANGE := 450.0
const LAMP_RANGE := 320.0
const MUZZLE := Vector3(0, 0, -14)
const CLOUD := 7000                  # most lidar points kept for one rock
const BINS := Vector2i(20, 10)       # sky round a rock, cut into equal areas
const STEEP := 1.2                   # under way, she is never stood on her tail
## Loads won from each tonne: burning throws nearly all of it away as vapour.
const BURNT := 1.0 / 700.0
## A load of crystal is far lighter than a load of metal, so it is counted as if it were heavier.
const WORTH: Array[float] = [2.6, 7.4, 8.1, 7.0]
const CUT_WIDTH := 1.9                 # metres, whatever the rock
const FREED := 1.0 / 80.0

var seed_value := 7
var time := 0.0
var pos := Vector3.ZERO
var vel := Vector3.ZERO
## Which way she lies. Heading, pitch and roll are read off it for the helm.
var att := Basis.IDENTITY
var heading := 0.0
var pitch := 0.0
var roll := 0.0
## What the helm asks for: ahead, turn, nose up, and rise, each -1 to 1.
var throttle := 0.0
var wheel := 0.0
var nose := 0.0
var lift := 0.0
var course := -1
## The rock the ship is keeping station on, and how it is being moved round it.
var holding := -1
var circling := Vector2i.ZERO
## Whether the ship goes round with a rock's own spin, so one face stays in front.
var keep_face := true
var target := -1
var rocks: Array[Dictionary] = []
var matter: Dictionary[int, VoxelRock] = {}
var chunks: Array[Dictionary] = []
var sweeping := 0.0
var sweep_deep := false
var lidar := false
var lamps := false
var aim := Vector3(0, 0, -1)
var firing := false
## The lasers' capacitors wind up before anything leaves the muzzle.
var charge := 0.0
var heat := 0.0
var overheated := false
## Grit hanging in front of the ship, thrown up by cutting. It is what makes a beam show.
var grit := 0.0
var beam := {"on": false, "point": Vector3.ZERO, "rock": -1, "ore": "", "normal": Vector3.BACK}
var flags := {}
## Tests set this, so matter is there the moment it is needed instead of when a thread is done.
var wait := false
var _rng := RandomNumberGenerator.new()
var _next := 1
var _ping := 0.0
var _bite := 0.0
var _kept := {}
var _taste := 0.0
var _making: Dictionary[int, Array] = {}
var _sifting: Array = []
var _cut_since_sift: Dictionary[int, bool] = {}
var _sift_wait := 0.0


func _init(new_seed := 7) -> void:
	seed_value = new_seed; _rng.seed = new_seed * 977 + 13
	var rng := RandomNumberGenerator.new(); rng.seed = new_seed
	# The first few are placed by hand so the opening always works.
	_add(rng, Vector3(-40, -18, -360), 36.0, "iron", "solid"); _add(rng, Vector3(190, 95, -470), 30.0, "nickel", "solid"); _add(rng, Vector3(-300, -140, -180), 46.0, "iron", "rubble"); _add(rng, Vector3(340, 60, -90), 34.0, "crystal", "hollow")
	var kinds: Array[String] = ["iron", "iron", "nickel", "nickel", "crystal", "gravel", "iron"]; var builds: Array[String] = ["solid", "solid", "rubble", "hollow", "solid", "rubble"]; var tries := 0
	while rocks.size() < COUNT and tries < 6000:
		tries += 1
		var flat := Vector2.from_angle(rng.randf() * TAU) * SPREAD * sqrt(rng.randf()); var at := Vector3(flat.x, rng.randf_range(-TALL, TALL), flat.y); var radius := rng.randf_range(18.0, 60.0)
		if at.length() < radius + 230.0 or rocks.any(func(r: Dictionary) -> bool: return (r.home as Vector3).distance_to(at) < radius + r.radius + 190.0): continue
		_add(rng, at, radius, kinds[rng.randi() % kinds.size()], builds[rng.randi() % builds.size()])
	# The other ship, silent and beyond ordinary radar.
	_add(rng, Vector3(-880, 210, -1720), 38.0, "wreck", "solid"); rocks[-1].name = "UNKNOWN"; rocks[-1].drift = Vector3.ZERO; rocks[-1].rate = 0.004


func _add(rng: RandomNumberGenerator, at: Vector3, radius: float, kind: String, build: String) -> void:
	var rich := rng.randf_range(0.25, 1.0)
	rocks.append({"id": rocks.size(), "kind": kind, "build": build, "name": "%s-%03d" % [char(65 + rocks.size() % 26), rng.randi_range(100, 999)], "home": at, "drift": Vector3(rng.randfn(), rng.randfn() * 0.5, rng.randfn()).limit_length(2.0) * 22.0, "sway": rng.randf_range(0.008, 0.015), "phase": rng.randf() * TAU,
		"radius": radius, "seed": rng.randi() % 100000, "rich": rich, "axis": Vector3(rng.randfn() * 0.5, 1.0, rng.randfn() * 0.5).normalized(), "rate": rng.randf_range(0.006, 0.03) * (1.0 if rng.randf() < 0.5 else -1.0), "shape_id": rng.randi() % 8,
		"known": false, "fix": 0.0, "shape": 0.0, "weighed": 0.0, "tonnes": 0.0, "tasted": {}, "cloud": PackedVector3Array(), "shine": PackedFloat32Array(), "bins": PackedByteArray()})


# --- where things are --------------------------------------------------------

func facing() -> Basis: return att


func _lie(new_heading: float, new_pitch: float, new_roll: float) -> void:
	heading = wrapf(new_heading, -PI, PI); pitch = new_pitch; roll = new_roll
	att = Basis(Vector3.UP, -heading) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)


func _read() -> void:
	att = att.orthonormalized(); var f := -att.z; heading = atan2(f.x, -f.z); pitch = asin(clampf(f.y, -1, 1)); var level := Basis(Vector3.UP, -heading) * Basis(Vector3.RIGHT, pitch); roll = atan2(att.x.dot(level.y), att.x.dot(level.x))


func ahead() -> Vector3: return facing() * Vector3.FORWARD
func to_ship(world: Vector3) -> Vector3: return facing().transposed() * (world - pos)
func to_world(ship: Vector3) -> Vector3: return facing() * ship + pos
func place(r: Dictionary) -> Vector3: return r.home + r.drift * sin(time * r.sway + r.phase)
func pace(r: Dictionary) -> Vector3: return r.drift * cos(time * r.sway + r.phase) * r.sway
func turn_of(r: Dictionary) -> Basis: return Basis(r.axis, wrapf(r.rate * time + r.phase, 0.0, TAU))
func distance(r: Dictionary) -> float: return place(r).distance_to(pos) - r.radius
func speed() -> float: return vel.length()
## How fast it is coming nearer, in metres a second.
func closing(r: Dictionary) -> float: return -(pace(r) - vel).dot((place(r) - pos).normalized())
## A rock as the ship sees it.
func pose(r: Dictionary) -> Transform3D: var f := facing().transposed(); return Transform3D(f * turn_of(r), f * (place(r) - pos))


## Where radar puts a contact: out by up to sixty metres until it has had a good look.
func seen_at(r: Dictionary) -> Vector3: return place(r) + (place(r) - pos).normalized() * sin(r.phase * 7.0) * 60.0 * (1.0 - r.fix)
## How loud its echo is. Metal answers louder than stone of the same size.
func echo(r: Dictionary) -> float: return clampf(r.radius / 60.0 * (1.35 if r.kind in ["iron", "nickel"] else (1.6 if r.kind == "wreck" else 0.75)), 0.1, 1.0)


## Whether something nearer is in the way of radar.
func shadowed(r: Dictionary) -> bool:
	var to := place(r) - pos; var far := to.length(); var dir := to / far
	for o in rocks:
		if o.id == r.id: continue
		var rel := place(o) - pos; var along := rel.dot(dir)
		if along > 0.0 and along < far - r.radius and (rel - dir * along).length() < o.radius * 0.85: return true
	return false


# --- matter ------------------------------------------------------------------

static func _generate(make: Dictionary, box: Array) -> void: box.append(VoxelRock.generate(make))
static func _sift(depth: PackedFloat32Array, box: Array) -> void: box.append(VoxelRock.loose(depth))


## The stuff of a rock, or null while it is still being worked out on a thread.
func stuff(id: int) -> VoxelRock:
	if matter.has(id): return matter[id]
	var r := rocks[id]
	if r.kind == "wreck": return null
	var make := {"seed": r.seed, "radius": r.radius, "kind": r.kind, "build": r.build, "rich": r.rich}
	if wait: _keep(id, VoxelRock.generate(make)); return matter[id]
	if not _making.has(id):
		if _making.size() < 2: var box := []; _making[id] = [WorkerThreadPool.add_task(Field._generate.bind(make, box)), box]
	elif WorkerThreadPool.is_task_completed(_making[id][0]):
		WorkerThreadPool.wait_for_task_completion(_making[id][0]); _keep(id, _making[id][1][0]); _making.erase(id); return matter[id]
	return null


func _keep(id: int, m: VoxelRock) -> void:
	if rocks[id].has("cuts"): m.restore(rocks[id].cuts); rocks[id].erase("cuts")
	matter[id] = m


## Wait for any threads. Must be called before the game closes or this is thrown away.
func close() -> void:
	for id in _making: WorkerThreadPool.wait_for_task_completion(_making[id][0])
	_making.clear()
	if not _sifting.is_empty(): WorkerThreadPool.wait_for_task_completion(_sifting[1]); _sifting = []


# --- helm --------------------------------------------------------------------

func steer(new_throttle: float, new_wheel: float, new_nose := 0.0, new_lift := 0.0) -> void:
	throttle = clampf(new_throttle, -0.4, 1.0); wheel = clampf(new_wheel, -1, 1); nose = clampf(new_nose, -1, 1); lift = clampf(new_lift, -1, 1); course = -1; _let_go()


func _let_go() -> void: holding = -1; circling = Vector2i.ZERO
func all_stop() -> void: steer(0.0, 0.0)


func set_course(id: int) -> bool:
	if id < 0 or id >= rocks.size() or not rocks[id].known: return false
	steer(0.0, 0.0); course = id; target = id; said.emit("Course laid in for %s." % rocks[id].name, ""); return true


## Move round the rock being held: x to port or starboard, y over or under. Zero stops.
func circle(way: Vector2i) -> bool:
	if holding < 0: return false
	circling = way.clampi(-1, 1); return true


## How far off the autopilot parks: close enough to cut, never touching.
func standoff(r: Dictionary) -> float: return r.radius * 1.35 + 62.0


func _move(dt: float, drive: float) -> void:
	if drive <= 0.0: circling = Vector2i.ZERO
	if holding >= 0: _keep_station(dt, drive); return
	var want := throttle; var turn := wheel; var tip := nose; var goal := Vector3.ZERO; var base := Vector3.ZERO; var top := lerpf(9.0, 34.0, drive)
	if course >= 0:
		var r := rocks[course]; var to := place(r) - pos; var gap := to.length() - standoff(r); var way := _way_round(r, to)
		var off := wrapf(atan2(way.x, -way.z) - heading, -PI, PI); var up := clampf(asin(clampf(way.y, -1, 1)), -STEEP, STEEP) - pitch
		turn = clampf(off * 2.2, -1, 1); tip = clampf(up * 2.2, -1, 1); base = pace(r)
		want = clampf(gap / 70.0, 0.0, 1.0) * clampf(1.15 - (absf(off) + absf(up)) * 1.3, 0.0, 1.0)
		if gap < 4.0 and absf(off) < 0.05 and drive > 0.0:
			course = -1; throttle = 0.0; holding = r.id; flags["arrived"] = true; said.emit("Holding station off %s." % r.name, "good")
			if r.kind == "wreck": flags["wreck"] = true
			return
	if drive <= 0.0: want = 0.0; turn = 0.0; tip = 0.0; base = vel if course >= 0 else Vector3.ZERO
	# Out of a rock's company she rights herself, and only then is there an up again.
	var tilt := pitch + tip * (0.08 + 0.18 * drive) * dt
	if absf(tilt) > STEEP: tilt = move_toward(pitch, signf(pitch) * STEEP, 0.3 * dt)
	_lie(heading + turn * (0.10 + 0.22 * drive) * dt, tilt, move_toward(roll, 0.0, 0.25 * dt) if drive > 0.0 else roll)
	goal = base + ahead() * want * top + Vector3.UP * lift * top * 0.4 * (1.0 if drive > 0.0 else 0.0)
	# With no drive there is nothing to stop her: she coasts.
	if drive > 0.0: vel = vel.move_toward(goal, (4.0 + 6.0 * drive) * dt)
	pos += vel * dt
	for r in rocks:
		var away := pos - place(r); var limit: float = r.radius * 1.3 + 32.0
		if away.length() < limit: pos = place(r) + away.normalized() * limit; vel = pace(r) + (vel - pace(r)).slide(away.normalized()).limit_length(5.0)


func _keep_station(dt: float, drive: float) -> void:
	var r := rocks[holding]; var at := place(r); var arm := pos - at; var far := arm.length(); var swing := lerpf(5.0, 17.0, drive) / far * dt; var by := Basis.IDENTITY
	# She turns as one piece with the rock, so a cut once begun stays where it was put.
	if keep_face and drive > 0.0: by = Basis(r.axis, r.rate * dt)
	if circling.x != 0: by = Basis(att.y, circling.x * swing) * by
	if circling.y != 0: by = Basis(att.x, -circling.y * swing) * by
	var was := pos; var out := by * (arm / far); att = by * att; pos = at + pace(r) * dt + out * move_toward(far, standoff(r), 8.0 * dt); vel = (pos - was) / dt
	var off := (-att.z).cross(-out)
	if off.length() > 1e-5: att = Basis(off.normalized(), minf((-att.z).angle_to(-out), 0.5 * dt)) * att
	_read()


## Head for a rock, bending round any other in the way.
func _way_round(goal: Dictionary, to: Vector3) -> Vector3:
	var dir := to.normalized(); var bend := Vector3.ZERO
	for r in rocks:
		if r.id == goal.id: continue
		var rel := place(r) - pos; var along := rel.dot(dir)
		if along < 0.0 or along > minf(to.length(), 340.0): continue
		var off := rel - dir * along; var room: float = r.radius * 1.3 + 75.0
		if off.length() < room: bend += (-off.normalized() if off.length() > 0.5 else dir.cross(Vector3.UP).normalized()) * (room - off.length()) / room * 1.6
	return (dir + bend).normalized()


# --- instruments -------------------------------------------------------------

func sweep(deep := false) -> bool:
	if sweeping > 0.0: return false
	sweeping = 0.001; sweep_deep = deep; happened.emit("ping", Vector3.ZERO); return true


func _hear(r: Dictionary, much: float) -> void:
	if not r.known: r.known = true; happened.emit("contact", to_ship(place(r)))
	r.fix = minf(1.0, r.fix + much)


func _radar(dt: float, power: float) -> void:
	if sweeping > 0.0:
		var was := sweeping; var reach := DEEP_RANGE if sweep_deep else SWEEP_RANGE; sweeping += dt * (0.12 + 0.35 * power)
		for r in rocks:
			var d := place(r).distance_to(pos)
			if d >= reach * sweeping or d < reach * was - 1.0 or (r.kind == "wreck" and not sweep_deep) or shadowed(r): continue
			_hear(r, 0.55)
			if r.kind == "wreck": r.name = "TRANSPONDER"; flags["signal"] = true; said.emit("Transponder. Fleet code. One of ours.", "alert")
		if sweeping >= 1.0: sweeping = 0.0; flags["scanned"] = true; said.emit("Sweep complete. %d contacts." % rocks.filter(func(r: Dictionary) -> bool: return r.known).size(), "")
	if power <= 0.0: return
	# Between sweeps it keeps listening, and what is near comes clearer by itself.
	_ping -= dt
	if _ping > 0.0: return
	_ping = 3.0
	for r in rocks:
		var d := place(r).distance_to(pos)
		if r.kind != "wreck" and d < RADAR_RANGE * lerpf(0.6, 1.0, power) and (r.known or flags.has("scanned") or d < 300.0) and not shadowed(r): _hear(r, 0.06 + 0.3 * clampf(1.0 - d / RADAR_RANGE, 0, 1))


func can_range() -> bool: return target >= 0 and rocks[target].kind != "wreck" and distance(rocks[target]) < LIDAR_RANGE


## Fire rays at the target and keep what comes back, in the rock's own space, so its spin
## slowly shows every side.
func _range(power: float) -> void:
	if not lidar or power <= 0.0 or not can_range(): return
	var r := rocks[target]; var m := stuff(target)
	if m == null: return
	if r.bins.is_empty(): r.bins.resize(BINS.x * BINS.y)
	var turn := turn_of(r); var from: Vector3 = turn.transposed() * (pos - place(r)); var to := -from.normalized(); var side := to.cross(Vector3.UP if absf(to.y) < 0.9 else Vector3.RIGHT).normalized(); var up := side.cross(to)
	var cloud: PackedVector3Array = r.cloud; var shine: PackedFloat32Array = r.shine; var bins: PackedByteArray = r.bins; var wide: float = r.radius * 1.2 / from.length()
	for k in int(lerpf(50.0, 150.0, power)):
		var off := Vector2.from_angle(_rng.randf() * TAU) * sqrt(_rng.randf()) * wide; var dir := (to + side * off.x + up * off.y).normalized(); var t := m.raycast(from, dir, LIDAR_RANGE + r.radius)
		if t < 0.0: continue
		var p := from + dir * t; var back: float = [0.22, 1.0, 0.9, 0.62][m.ore_at(p + dir * m.cell * 0.4)]
		if cloud.size() < CLOUD: cloud.append(p); shine.append(back)
		else: var i := _rng.randi() % CLOUD; cloud[i] = p; shine[i] = back
		var n := p.normalized(); bins[mini(int((atan2(n.z, n.x) / TAU + 0.5) * BINS.x), BINS.x - 1) + BINS.x * mini(int((n.y * 0.5 + 0.5) * BINS.y), BINS.y - 1)] = 1
	r.cloud = cloud; r.shine = shine; r.bins = bins; var was: float = r.shape; r.shape = minf(1.0, bins.count(1) / float(bins.size()) / 0.92)
	if was < 0.45 and r.shape >= 0.45: flags["ranged"] = true; said.emit("%s: this side is mapped. Go round it for the rest." % r.name, "")


## Feel how hard the target pulls. Needs to be near and holding, and takes patience.
func _weigh(dt: float) -> void:
	if holding < 0 or rocks[holding].kind == "wreck" or rocks[holding].weighed >= 1.0: return
	var r := rocks[holding]; var m := stuff(holding)
	if m == null: return
	r.weighed = minf(1.0, r.weighed + dt / 24.0)
	if r.weighed >= 1.0: r.tonnes = VoxelRock.tonnes(m.volumes()); flags["weighed"] = true; said.emit("%s weighs %s. %s" % [r.name, mass_text(r.tonnes), verdict(r)], "")


static func mass_text(t: float) -> String: return "%.2f million tonnes" % (t / 1e6) if t > 1e6 else "%d thousand tonnes" % roundi(t / 1000.0)


## What its weight says, once its size is known.
func verdict(r: Dictionary) -> String:
	if r.weighed < 1.0: return "Not weighed. Hold station near it."
	if r.shape < 0.35: return "Map its shape to know what that means."
	if r.build == "solid": return "Right for its size: solid right through."
	return "Too light for its size: loose rubble, or hollow inside."


# --- cutting -----------------------------------------------------------------

func fire(direction: Vector3, on: bool) -> void:
	if direction.length() > 0.1: aim = direction.normalized()
	firing = on


## Where a line from the ship first meets a rock, in the ship's space, or empty.
func trace(from: Vector3, dir: Vector3, reach := LASER_RANGE) -> Dictionary:
	var best := {}
	for r in rocks:
		if r.kind == "wreck" or distance(r) > reach + 40.0: continue
		var m := stuff(r.id)
		if m == null: continue
		var xf := pose(r); var local := xf.affine_inverse() * from; var ray := xf.basis.transposed() * dir; var t := m.raycast(local, ray, reach)
		if t < 0.0 or (not best.is_empty() and t >= best.distance): continue
		var p := local + ray * t; best = {"rock": r.id, "distance": t, "local": p, "ray": ray, "ore": VoxelRock.KINDS[m.ore_at(p + ray * m.cell * 0.5)]}
	if not best.is_empty(): best["point"] = from + dir * best.distance; best["normal"] = pose(rocks[best.rock]).basis * matter[best.rock].normal_at(best.local)
	return best


func _cut(dt: float, power: float, coils: bool) -> void:
	var ready := power > 0.0 and not overheated; var was := charge
	charge = move_toward(charge, 1.0 if firing and ready else 0.0, dt * (1.5 if firing else 3.0))
	if was == 0.0 and charge > 0.0: happened.emit("charge", Vector3.ZERO)
	if was < 1.0 and charge >= 1.0: happened.emit("fire", Vector3.ZERO)
	var on := charge >= 1.0 and firing and ready; beam = {"on": on, "point": aim * LASER_RANGE, "rock": -1, "ore": "", "normal": Vector3.BACK}; grit = maxf(0.0, grit - dt * 0.05)
	if not on:
		heat = maxf(0.0, heat - dt * (0.09 if overheated else 0.07) * (1.4 if coils else 1.0)); _taste = 0.0
		if overheated and heat < 0.3: overheated = false; said.emit("Lasers ready.", "")
		return
	heat += dt * (0.045 + 0.075 * power) * (0.7 if coils else 1.0)
	if heat >= 1.0: heat = 1.0; overheated = true; said.emit("Lasers overheated. Cooling.", "warn"); happened.emit("overheat", Vector3.ZERO)
	var hit := trace(MUZZLE, aim)
	if hit.is_empty(): return
	var r := rocks[hit.rock]; beam.merge({"point": hit.point, "rock": hit.rock, "ore": hit.ore, "normal": hit.normal, "local": hit.local}, true); flags["cut"] = true
	_taste = _taste + dt if hit.ore != "gravel" else maxf(0.0, _taste - dt * 0.3)
	if hit.ore != "gravel" and _taste > 0.25 and not r.tasted.has(hit.ore): r.tasted[hit.ore] = true; happened.emit("taste", hit.point); said.emit("The glow has %s in it." % (hit.ore as String), "good")
	_bite += dt * (0.5 + 1.2 * power) * (1.5 if coils else 1.0)
	if _bite < 0.55: return
	_bite = 0.0; var m := matter[hit.rock]; var wide := maxf(CUT_WIDTH, m.cell * 1.55) * (1.0 if r.build != "rubble" else 1.25); var got := m.carve(hit.local - hit.ray * m.cell * 0.5, wide); r.tonnes = maxf(0.0, r.tonnes - VoxelRock.tonnes(got))
	_cut_since_sift[hit.rock] = true; grit = minf(1.0, grit + (0.05 if r.build != "rubble" else 0.12)); happened.emit("bite", hit.point)
	for k in 4:
		var ore := VoxelRock.KINDS[k]; _kept[ore] = _kept.get(ore, 0.0) + got[k] * WORTH[k] * BURNT
		if _kept[ore] >= 1.0: _kept[ore] -= 1.0; _throw(to_world(hit.point), facing() * hit.normal, ore, 1.0, 1.6)


func _throw(at: Vector3, out: Vector3, ore: String, amount: float, size: float) -> void:
	var jitter := Vector3(_rng.randf_range(-1, 1), _rng.randf_range(-1, 1), _rng.randf_range(-1, 1))
	chunks.append({"id": _next, "ore": ore, "amount": amount, "size": size, "at": at + out * 2.5 + jitter * size * 0.4, "drift": (out + jitter * 0.6) * _rng.randf_range(1.2, 3.4)}); _next += 1; happened.emit("chunk", to_ship(at))


## Look for pieces cut right through. Flood-filling the grid is slow, so a thread does it.
func _free(dt: float) -> void:
	if not _sifting.is_empty():
		if not WorkerThreadPool.is_task_completed(_sifting[1]): return
		WorkerThreadPool.wait_for_task_completion(_sifting[1]); var id: int = _sifting[0]; var groups: Array[PackedInt32Array] = _sifting[2][0]; _sifting = []; _let_loose(id, groups)
	_sift_wait -= dt
	if _cut_since_sift.is_empty() or _sift_wait > 0.0: return
	_sift_wait = 0.7; var k: int = _cut_since_sift.keys()[0]; _cut_since_sift.erase(k)
	if wait: _let_loose(k, VoxelRock.loose(matter[k].depth)); return
	var box := []; _sifting = [k, WorkerThreadPool.add_task(Field._sift.bind(matter[k].depth, box)), box]


func _let_loose(id: int, groups: Array[PackedInt32Array]) -> void:
	var r := rocks[id]; var m := matter[id]
	for g in groups:
		var piece := m.release(g)
		if piece.is_empty() or piece.size < m.cell * 1.3: continue
		var at := place(r) + turn_of(r) * (piece.at as Vector3); var out: Vector3 = turn_of(r) * (piece.at as Vector3).normalized(); var total := 0.0; r.tonnes = maxf(0.0, r.tonnes - VoxelRock.tonnes(piece.got))
		for k in 4:
			var ore := VoxelRock.KINDS[k]; var loads: float = roundf(piece.got[k] * WORTH[k] * FREED); total += loads if k > 0 else 0.0
			if loads < 1.0: continue
			var many := clampi(ceili(loads / 4.0), 1, 9)
			for n in many: _throw(at, out * 0.5, ore, maxf(1.0, roundf(loads / many)), clampf((piece.size as float) * 0.55 / pow(many, 1.0 / 3.0), 1.4, 7.0))
		flags["freed"] = true; happened.emit("freed", to_ship(at)); said.emit("A piece %d metres across is loose%s." % [roundi(piece.size), ", with %d loads of ore in it" % int(total) if total >= 1.0 else ""], "good")


func _collect(dt: float, pull: float, room: float) -> void:
	for k in range(chunks.size() - 1, -1, -1):
		var c := chunks[k]; c.at += c.drift * dt; c.drift *= 1.0 - 0.3 * dt
		if pull <= 0.0 or room < c.amount: continue
		var to := to_world(Vector3(0, -4, -20)) - (c.at as Vector3)
		if to.length() > TRACTOR_RANGE: continue
		# Big pieces are slow to start and slow to stop.
		c.drift = (c.drift as Vector3).lerp(to.normalized() * (10.0 + 34.0 * pull) + vel, minf(1.0, dt * (0.6 + pull) / maxf(1.0, c.size * 0.4)))
		if to.length() < 5.0 + c.size: chunks.remove_at(k); room -= c.amount; flags["collected"] = true; landed.emit(c.ore, c.amount); happened.emit("collected", Vector3.ZERO)


## `gear` is what the ship can give: drive, radar, laser and tractor 0 to 1, coils, and room.
func step(dt: float, gear: Dictionary) -> void:
	time += dt; _move(dt, gear.drive); _radar(dt, gear.radar); _range(gear.radar); _weigh(dt); _cut(dt, gear.laser, gear.coils); _free(dt); _collect(dt, gear.tractor, gear.room)
	if wait: return
	for r in rocks:
		if r.kind != "wreck" and not matter.has(r.id) and distance(r) < 700.0: stuff(r.id)


# --- saving ------------------------------------------------------------------

static func _three(v: Vector3) -> Array: return [v.x, v.y, v.z]


func to_save() -> Dictionary:
	var out := {"time": time, "pos": _three(pos), "vel": _three(vel), "heading": heading, "pitch": pitch, "roll": roll, "target": target, "holding": holding, "heat": heat, "overheated": overheated, "lamps": lamps, "rocks": []}
	for r in rocks: out.rocks.append({"known": r.known, "fix": r.fix, "shape": r.shape, "weighed": r.weighed, "tonnes": r.tonnes, "tasted": r.tasted.keys(), "name": r.name, "cuts": matter[r.id].cuts() if matter.has(r.id) else r.get("cuts", "")})
	return out


static func fits(raw: Variant) -> bool:
	if not raw is Dictionary: return false
	var number := func(v: Variant) -> bool: return v is float and is_finite(v)
	for key: String in ["time", "heading", "pitch", "roll", "target", "holding", "heat"]:
		if not number.call(raw.get(key)): return false
	for key: String in ["pos", "vel"]:
		var v: Variant = raw.get(key)
		if not v is Array or v.size() != 3 or not v.all(number): return false
	if not raw.get("overheated") is bool or not raw.get("lamps") is bool or not raw.get("rocks") is Array or raw.rocks.size() != COUNT + 1: return false
	if int(raw.target) < -1 or int(raw.target) > COUNT or int(raw.holding) < -1 or int(raw.holding) > COUNT or raw.time < 0.0: return false
	for r: Variant in raw.rocks:
		if not r is Dictionary or not r.get("known") is bool or not r.get("name") is String or not r.get("cuts") is String or not r.get("tasted") is Array: return false
		for key: String in ["fix", "shape", "weighed", "tonnes"]:
			if not number.call(r.get(key)): return false
		if not r.tasted.all(func(o: Variant) -> bool: return o is String and VoxelRock.KINDS.has(o)): return false
	return true


## `raw` must have passed fits().
func restore(raw: Dictionary) -> void:
	time = raw.time; pos = Vector3(raw.pos[0], raw.pos[1], raw.pos[2]); vel = Vector3(raw.vel[0], raw.vel[1], raw.vel[2]).limit_length(40.0); _lie(raw.heading, clampf(raw.pitch, -PI / 2, PI / 2), wrapf(raw.roll, -PI, PI))
	target = int(raw.target); holding = int(raw.holding); heat = clampf(raw.heat, 0, 1); overheated = raw.overheated; lamps = raw.lamps
	for k in rocks.size():
		var r := rocks[k]; var s: Dictionary = raw.rocks[k]; r.known = s.known; r.name = (s.name as String).left(16); r.tonnes = maxf(0.0, s.tonnes)
		for key: String in ["fix", "shape", "weighed"]: r[key] = clampf(s[key], 0, 1)
		for o: String in s.tasted: r.tasted[o] = true
		if s.cuts != "": r["cuts"] = s.cuts
