class_name Sim
extends RefCounted
## Every rule of the game, with no graphics. The view calls the verbs below and step();
## it reads the state but never changes it.
##
## Nothing here drains, decays or counts down. The ship waits for the player.

signal said(text: String, kind: String)
signal happened(what: String, where: Vector3)

const SYSTEMS: Array[String] = ["reactor", "engines", "scanner", "network", "lasers", "tractor", "forge"]
const SYSTEM_NAMES := {"reactor": "Reactor", "engines": "Engines", "scanner": "Scanner", "network": "Cameras", "lasers": "Mining lasers", "tractor": "Tractor", "forge": "Forge"}
## Systems that take a share of the reactor's output.
const POWERED: Array[String] = ["engines", "scanner", "lasers", "tractor", "forge"]
const MAX_PIPS := 4
const ORES: Array[String] = ["iron", "nickel", "crystal", "gravel"]
const ORE_NAMES := {"iron": "Iron", "nickel": "Nickel", "crystal": "Crystal", "gravel": "Gravel"}
const ORE_COLOURS := {"iron": Color(1.0, 0.45, 0.2), "nickel": Color(0.55, 0.85, 0.5), "crystal": Color(0.45, 0.7, 1.0), "gravel": Color(0.6, 0.58, 0.55)}
const HOLD_LIMIT := 120.0
const OFFLINE_BELOW := 30.0
const LASER_RANGE := 260.0
const TRACTOR_RANGE := 320.0
const SCAN_RANGE := 750.0
const DEEP_RANGE := 2400.0
const FIELD := 1300.0

## name, cost, seconds to make, what it does
const RECIPES := {
	"optics": {"name": "Optics kit", "cost": {"iron": 8, "crystal": 2}, "seconds": 20.0, "about": "New lenses for every droid. Clearer sight."},
	"coils": {"name": "Laser coils", "cost": {"iron": 10, "nickel": 5}, "seconds": 25.0, "about": "Lasers cut half as fast again and run cooler."},
	"plates": {"name": "Reactor lining", "cost": {"iron": 14, "nickel": 6}, "seconds": 30.0, "about": "Reactor output up by three."},
	"droid": {"name": "Droid chassis", "cost": {"iron": 16, "nickel": 6, "crystal": 2}, "seconds": 40.0, "about": "Another pair of hands. Up to six droids."},
	"array": {"name": "Deep-range array", "cost": {"iron": 18, "nickel": 8, "crystal": 6}, "seconds": 45.0, "about": "Hears much further. Something is out there."},
}
const ORDERS: Array[String] = ["auto", "repair", "haul", "hold"]
const ORDER_NAMES := {"auto": "Own judgement", "repair": "Repairs only", "haul": "Haul only", "hold": "Stand by"}
const WALK_SPEED := 1.5
const LOAD := 6.0
const REPAIR_RATE := 5.0

var time := 0.0
var seed_value := 7
var pos := Vector2.ZERO
var heading := 0.0
var speed := 0.0
var throttle := 0.0
var wheel := 0.0
var course := -1
## -1 or 1 while the ship is circling its target, keeping its bow and lasers on it.
var circling := 0
var condition := {}
var power := {}
var heat := 0.0
var overheated := false
var firing := false
var aim := Vector3(0, 0, -1)
var rocks: Array[Dictionary] = []
var chunks: Array[Dictionary] = []
var hold := {}
var feed := {}
var queue: Array[Dictionary] = []
var built := {}
var droids: Array[Dictionary] = []
var player := 0
var scanning := 0.0
var scan_deep := false
var target := -1
var started := false
var flags := {}
var beam_hit := {"on": false, "point": Vector3.ZERO, "rock": -1, "ore": ""}
var _next_chunk := 1
var _rng := RandomNumberGenerator.new()


func _init(new_seed := 7) -> void:
	seed_value = new_seed
	_rng.seed = new_seed * 977 + 13
	for id in SYSTEMS: condition[id] = 100.0
	condition.merge({"reactor": 24.0, "network": 12.0, "scanner": 18.0, "lasers": 22.0, "engines": 41.0, "tractor": 26.0, "forge": 28.0}, true)
	for id in POWERED: power[id] = 0
	power["engines"] = 1
	for ore in ORES: hold[ore] = 0.0; feed[ore] = 0.0
	_make_field()
	_add_droid("M-1", "maintenance", "bay_1", true)
	_add_droid("K-2", "loader", "bay_2", false)
	_add_droid("T-3", "maintenance", "bay_3", false)


# --- the asteroid field ------------------------------------------------------

func _make_field() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = seed_value
	# The first rocks are placed by hand so the opening always works.
	_add_rock(rng, Vector2(-35, -330), -6.0, 34.0, "iron")
	_add_rock(rng, Vector2(150, -430), 14.0, 26.0, "nickel")
	_add_rock(rng, Vector2(-230, -190), 20.0, 42.0, "iron")
	_add_rock(rng, Vector2(330, -120), -18.0, 24.0, "crystal")
	var kinds: Array[String] = ["iron", "iron", "nickel", "nickel", "crystal", "gravel", "iron"]
	var tries := 0
	while rocks.size() < 30 and tries < 4000:
		tries += 1
		var at := Vector2.from_angle(rng.randf() * TAU) * FIELD * sqrt(rng.randf())
		var radius := rng.randf_range(15.0, 58.0)
		if at.length() < radius + 190.0: continue
		var clear := true
		for r in rocks:
			if (r.pos as Vector2).distance_to(at) < radius + r.radius + 130.0: clear = false
		if clear: _add_rock(rng, at, rng.randf_range(-24.0, 24.0), radius, kinds[rng.randi() % kinds.size()])
	# The other ship, silent and beyond ordinary scanner range.
	rocks.append({"id": rocks.size(), "kind": "wreck", "name": "UNKNOWN", "pos": Vector2(-880, -1720), "y": 6.0, "radius": 38.0, "shape": 0, "spin": Vector3.ZERO, "seams": [], "known": 0})


func _add_rock(rng: RandomNumberGenerator, at: Vector2, y: float, radius: float, kind: String) -> void:
	var seams: Array[Dictionary] = []
	var count := rng.randi_range(4, 6)
	for k in count:
		var ore := kind if rng.randf() < 0.72 or k == 0 else ORES[rng.randi() % 3]
		if ore == "gravel": ore = "iron"
		var dir := Vector3(rng.randfn(), rng.randfn() * 0.45, rng.randfn()).normalized()
		seams.append({"dir": dir, "ore": ore, "left": roundf(rng.randf_range(5.0, 10.0) * (0.5 + radius / 45.0)), "size": rng.randf_range(0.16, 0.27)})
	rocks.append({"id": rocks.size(), "kind": kind, "name": "%s-%03d" % [char(65 + rocks.size() % 26), rng.randi_range(100, 999)], "pos": at, "y": y, "radius": radius, "shape": rng.randi() % RockShape.VARIANTS, "spin": Vector3(rng.randf() * TAU, rng.randf() * TAU, 0), "seams": seams, "known": 0})


## A rock's centre as seen from the ship, which always faces -Z.
func rock_offset(rock: Dictionary) -> Vector3:
	return to_ship(Vector3(rock.pos.x, rock.y, rock.pos.y))


func to_ship(world: Vector3) -> Vector3:
	var flat := (Vector2(world.x, world.z) - pos).rotated(-heading)
	return Vector3(flat.x, world.y, flat.y)


func to_world(ship: Vector3) -> Vector3:
	var flat := Vector2(ship.x, ship.z).rotated(heading) + pos
	return Vector3(flat.x, ship.y, flat.y)


func rock_range(rock: Dictionary) -> float:
	return (rock.pos as Vector2).distance_to(pos) - rock.radius


# --- systems and power -------------------------------------------------------

func online(id: String) -> bool:
	return condition[id] >= OFFLINE_BELOW and (id == "reactor" or condition["reactor"] >= OFFLINE_BELOW)


## How well a system works, 0 to 1: its condition, and its share of power if it takes one.
func strength(id: String) -> float:
	if not online(id): return 0.0
	var fit := lerpf(0.55, 1.0, (condition[id] - OFFLINE_BELOW) / (100.0 - OFFLINE_BELOW))
	return fit * (power[id] / float(MAX_PIPS)) if POWERED.has(id) else fit


func supply() -> int:
	if not online("reactor"): return 1
	return int(lerpf(5.0, 10.0, (condition["reactor"] - OFFLINE_BELOW) / 70.0)) + (3 if built.has("plates") else 0)


func demand() -> int:
	var total := 0
	for id in POWERED: total += power[id]
	return total


func set_power(id: String, pips: int) -> bool:
	if not POWERED.has(id): return false
	pips = clampi(pips, 0, MAX_PIPS)
	if demand() - power[id] + pips > supply():
		_say("Not enough power. Turn something else down.", "warn")
		return false
	power[id] = pips
	return true


## The one job the player does by hand: bring the reactor back.
func restart_reactor() -> bool:
	if online("reactor"): return false
	condition["reactor"] = 55.0
	power.merge({"engines": 1, "scanner": 1, "lasers": 1, "tractor": 1, "forge": 1}, true)
	flags["reactor"] = true
	_say("Reactor critical. Main bus live.", "good")
	happened.emit("reactor", Vector3.ZERO)
	return true


## The player mending something with its own hands.
func mend(id: String, dt: float) -> bool:
	if not SYSTEMS.has(id) or condition[id] >= 100.0 or (id == "reactor" and not online("reactor")): return false
	var was := online(id)
	condition[id] = minf(100.0, condition[id] + REPAIR_RATE * 1.6 * dt)
	if not was and online(id): _say("%s back online." % SYSTEM_NAMES[id], "good"); happened.emit("online", Vector3.ZERO)
	return true


## How clearly the droids see: 0 is scan only, 1 is as good as their cameras get.
func sight() -> float:
	if not online("reactor"): return 0.0
	return clampf(0.25 + condition["network"] / 100.0 * 0.45 + (0.3 if built.has("optics") else 0.0), 0.0, 1.0)


# --- helm --------------------------------------------------------------------

func steer(new_throttle: float, new_wheel: float) -> void:
	throttle = clampf(new_throttle, -0.4, 1.0); wheel = clampf(new_wheel, -1.0, 1.0); course = -1; circling = 0


func set_course(id: int) -> bool:
	if id < 0 or id >= rocks.size() or rocks[id].known == 0: return false
	if not online("engines"):
		_say("Engines offline.", "warn"); return false
	course = id; target = id; circling = 0
	_say("Course laid in for %s." % rocks[id].name, "")
	return true


func all_stop() -> void:
	course = -1; circling = 0; throttle = 0.0; wheel = 0.0


## Swing round the target to bring its far side into reach. 0 stops.
func circle(way: int) -> bool:
	if way == 0: circling = 0; return true
	if target < 0 or not online("engines") or power["engines"] == 0: return false
	if rock_range(rocks[target]) > 160.0: return false
	course = -1; throttle = 0.0; wheel = 0.0; circling = signi(way)
	return true


## How far off the autopilot parks: close enough to cut, never touching.
func standoff(rock: Dictionary) -> float:
	return rock.radius * 1.4 + 60.0


func _move(dt: float) -> void:
	var drive := strength("engines")
	var want := throttle; var turn := wheel
	if course >= 0:
		var rock := rocks[course]
		var to: Vector2 = rock.pos - pos
		var gap := to.length() - standoff(rock)
		var way := _way_round(rock, to)
		var off := wrapf(atan2(way.x, -way.y) - heading, -PI, PI)
		turn = clampf(off * 2.2, -1.0, 1.0)
		want = clampf(gap / 70.0, 0.0, 1.0) * clampf(1.15 - absf(off) * 1.3, 0.0, 1.0)
		if gap < 3.0 and absf(off) < 0.03:
			course = -1; throttle = 0.0; wheel = 0.0
			_say("Holding station off %s." % rock.name, "good")
			flags["arrived"] = true
			if rock.kind == "wreck": flags["wreck"] = true
	if drive <= 0.0: want = 0.0; turn = 0.0; circling = 0
	if circling != 0:
		var rock := rocks[target]
		var arm: Vector2 = pos - rock.pos
		var want_arm := move_toward(arm.length(), standoff(rock), 8.0 * dt)
		arm = arm.normalized().rotated(circling * lerpf(5.0, 16.0, drive) / arm.length() * dt) * want_arm
		pos = rock.pos + arm
		speed = move_toward(speed, 0.0, 8.0 * dt)
		var face := atan2(-arm.x, arm.y)
		heading = wrapf(rotate_toward(heading, face, 0.5 * dt), -PI, PI)
		return
	heading = wrapf(heading + turn * (0.10 + 0.22 * drive) * dt, -PI, PI)
	speed = move_toward(speed, want * lerpf(9.0, 34.0, drive), (4.0 + 6.0 * drive) * dt)
	pos += Vector2(sin(heading), -cos(heading)) * speed * dt
	for rock in rocks:
		var away: Vector2 = pos - rock.pos
		var limit: float = rock.radius * 1.3 + 32.0
		if away.length() < limit:
			pos = rock.pos + away.normalized() * limit
			speed = minf(speed, 5.0)


## Head for a rock, bending round any other that is in the way.
func _way_round(goal: Dictionary, to: Vector2) -> Vector2:
	var dir := to.normalized(); var bend := Vector2.ZERO
	for rock in rocks:
		if rock.id == goal.id: continue
		var rel: Vector2 = rock.pos - pos
		var ahead := rel.dot(dir)
		if ahead < 0.0 or ahead > minf(to.length(), 320.0): continue
		var side := rel - dir * ahead
		var room: float = rock.radius * 1.3 + 75.0
		if side.length() < room:
			var out := -side.normalized() if side.length() > 0.5 else dir.orthogonal()
			bend += out * (room - side.length()) / room * 1.6
	return (dir + bend).normalized()


# --- scanning ----------------------------------------------------------------

func scan(deep := false) -> bool:
	if not online("scanner") or power["scanner"] == 0:
		_say("Scanner has no power." if online("scanner") else "Scanner offline.", "warn"); return false
	if scanning > 0.0: return false
	if deep and not built.has("array"): return false
	scanning = 0.001; scan_deep = deep
	happened.emit("ping", Vector3.ZERO)
	return true


func _scan(dt: float) -> void:
	if scanning <= 0.0: return
	scanning += dt * (0.12 + 0.35 * strength("scanner"))
	var reach := DEEP_RANGE if scan_deep else SCAN_RANGE
	var fresh := 0
	for rock in rocks:
		if rock.kind == "wreck" and not scan_deep: continue
		var d := (rock.pos as Vector2).distance_to(pos)
		if d < reach * scanning and rock.known < 2:
			rock.known = 2; fresh += 1
			if rock.kind == "wreck":
				rock.name = "TRANSPONDER"; flags["signal"] = true
				_say("Transponder. Fleet code. One of ours.", "alert")
	if scanning >= 1.0:
		scanning = 0.0; flags["scanned"] = true
		_say("Sweep complete.", "")


# --- mining ------------------------------------------------------------------

## Point the lasers along a direction from the ship, and hold or release the trigger.
func fire(direction: Vector3, on: bool) -> void:
	if direction.length() > 0.1: aim = direction.normalized()
	firing = on


func laser_ready() -> bool:
	return online("lasers") and power["lasers"] > 0 and not overheated


## Where a line from the ship first meets a rock: {rock, point, distance} or empty.
func trace(from: Vector3, dir: Vector3, reach := LASER_RANGE) -> Dictionary:
	var best := {}
	for rock in rocks:
		if rock.kind == "wreck" or rock_range(rock) > reach + 40.0: continue
		var centre := rock_offset(rock)
		var turn := rock_basis(rock)
		var local: Vector3 = turn.transposed() * (from - centre) / rock.radius
		var t := RockShape.variant(rock.shape).raycast(local, turn.transposed() * dir)
		if t < 0.0: continue
		var distance: float = t * rock.radius
		if distance <= reach and (best.is_empty() or distance < best.distance):
			best = {"rock": rock.id, "point": from + dir * distance, "distance": distance, "local": local + turn.transposed() * dir * t}
	return best


## A rock's turn as the ship sees it, so it keeps its place in space as the ship turns.
func rock_basis(rock: Dictionary) -> Basis:
	return Basis(Vector3.UP, heading) * Basis.from_euler(rock.spin)


## Which seam a point on a rock lies in, or -1.
func seam_at(rock: Dictionary, local: Vector3) -> int:
	var dir := (local / RockShape.variant(rock.shape).stretch).normalized()
	for k in rock.seams.size():
		var seam: Dictionary = rock.seams[k]
		if seam.left > 0.0 and dir.angle_to(seam.dir) < seam.size: return k
	return -1


func _mine(dt: float) -> void:
	var coils := built.has("coils")
	var cutting := firing and laser_ready()
	beam_hit = {"on": cutting, "point": aim * LASER_RANGE, "rock": -1, "ore": ""}
	if cutting:
		var push := strength("lasers")
		heat += dt * (0.05 + 0.10 * push) * (0.7 if coils else 1.0)
		if heat >= 1.0:
			heat = 1.0; overheated = true
			_say("Lasers overheated. Cooling.", "warn"); happened.emit("overheat", Vector3.ZERO)
		var hit := trace(Vector3(0, 0, -14), aim)
		if not hit.is_empty():
			var rock := rocks[hit.rock]
			beam_hit.point = hit.point; beam_hit.rock = hit.rock
			var k := seam_at(rock, hit.local)
			var ore: String = rock.seams[k].ore if k >= 0 else "gravel"
			beam_hit.ore = ore
			rock["cut"] = rock.get("cut", 0.0) + dt * (0.35 + 1.0 * push) * (1.5 if coils else 1.0) * (1.0 if k >= 0 else 0.3)
			if rock.cut >= 1.0:
				rock.cut = 0.0
				if k >= 0: rock.seams[k].left -= 1.0
				_break_off(hit.point, ore)
	else:
		heat = maxf(0.0, heat - dt * (0.09 if overheated else 0.07) * (1.4 if coils else 1.0))
		if overheated and heat < 0.3: overheated = false; _say("Lasers ready.", "")


func _break_off(at: Vector3, ore: String) -> void:
	var out := -at.normalized()
	var jitter := Vector3(_rng.randf_range(-1, 1), _rng.randf_range(-0.6, 1), _rng.randf_range(-1, 1))
	chunks.append({"id": _next_chunk, "ore": ore, "at": to_world(at + out * 2.0), "drift": (to_world(out + jitter * 0.7) - to_world(Vector3.ZERO)) * 3.0})
	_next_chunk += 1
	flags["cut"] = true
	happened.emit("chunk", at)


func hold_total() -> float:
	var total := 0.0
	for ore in ORES: total += hold[ore]
	return total


func _collect(dt: float) -> void:
	var pull := strength("tractor")
	for k in range(chunks.size() - 1, -1, -1):
		var c := chunks[k]
		c.at += c.drift * dt
		c.drift *= 1.0 - 0.35 * dt
		if pull <= 0.0 or hold_total() >= HOLD_LIMIT: continue
		var mouth := to_world(Vector3(0, -4, -20))
		var to: Vector3 = mouth - c.at
		if to.length() > TRACTOR_RANGE: continue
		c.drift = c.drift.lerp(to.normalized() * (10.0 + 34.0 * pull), minf(1.0, dt * (0.6 + pull)))
		if to.length() < 5.0:
			hold[c.ore] += 1.0
			chunks.remove_at(k)
			flags["collected"] = true
			happened.emit("collected", Vector3.ZERO)
			if hold_total() >= HOLD_LIMIT: _say("Hold full.", "warn")


## Throw one kind of ore overboard, so a hold full of the wrong thing is never a trap.
func dump(ore: String) -> void:
	if ORES.has(ore): hold[ore] = 0.0


# --- the forge ---------------------------------------------------------------

## What is still to be used, wherever it is: in the hold, at the forge, or being carried.
func stock(ore: String) -> float:
	var total: float = hold[ore] + feed[ore]
	for d in droids:
		if d.load.get("ore", "") == ore: total += d.load.amount
	return total


func spoken_for(ore: String) -> float:
	var total := 0.0
	for job in queue:
		if not job.paid: total += RECIPES[job.id].cost.get(ore, 0)
	return total


func can_order(id: String) -> bool:
	if id == "droid":
		if droids.size() + queue.filter(func(j: Dictionary) -> bool: return j.id == "droid").size() >= 6: return false
	elif built.has(id) or queue.any(func(j: Dictionary) -> bool: return j.id == id): return false
	for ore: String in RECIPES[id].cost:
		if stock(ore) - spoken_for(ore) < RECIPES[id].cost[ore]: return false
	return true


func order(id: String) -> bool:
	if not RECIPES.has(id) or not can_order(id): return false
	queue.append({"id": id, "paid": false, "done": 0.0})
	_say("%s queued. Droids will bring the ore." % RECIPES[id].name, "")
	return true


func _forge(dt: float) -> void:
	if queue.is_empty(): return
	var job := queue[0]; var recipe: Dictionary = RECIPES[job.id]
	if not job.paid:
		for ore: String in recipe.cost:
			if feed[ore] < recipe.cost[ore]: return
		if strength("forge") <= 0.0: return
		for ore: String in recipe.cost: feed[ore] -= recipe.cost[ore]
		job.paid = true
	job.done += dt * (0.35 + 1.3 * strength("forge")) if strength("forge") > 0.0 else 0.0
	if job.done < recipe.seconds: return
	queue.pop_front()
	built[job.id] = built.get(job.id, 0) + 1
	_say("%s complete." % recipe.name, "good")
	happened.emit("built", Vector3.ZERO)
	if job.id == "droid":
		_add_droid("%s-%d" % [["R", "V", "B"][droids.size() % 3], droids.size() + 1], "loader" if droids.size() % 2 else "maintenance", "forge_s", true)


# --- droids ------------------------------------------------------------------

func _add_droid(name: String, kind: String, node: String, awake: bool) -> void:
	droids.append({"id": droids.size(), "name": name, "kind": kind, "at": Layout.NODES[node], "facing": PI, "awake": awake, "order": "auto", "job": {}, "path": PackedVector2Array(), "load": {}, "doing": "Dormant" if not awake else "Ready", "idle": 0.0})


func wake(id: int) -> bool:
	if droids[id].awake: return false
	if not online("reactor"):
		_say("No power to the droid bay.", "warn"); return false
	droids[id].awake = true; droids[id].doing = "Starting up"; flags["woken"] = true
	_say("%s awake." % droids[id].name, "good")
	return true


func set_order(id: int, what: String) -> void:
	if not ORDERS.has(what): return
	droids[id].order = what
	_drop_job(droids[id])


## Send one droid to a particular system now, whatever its standing order.
func send(id: int, system: String) -> bool:
	if not droids[id].awake or not SYSTEMS.has(system): return false
	_drop_job(droids[id])
	_give(droids[id], {"do": "repair", "system": system, "told": true}, Layout.SYSTEM_NODES[system])
	return true


## Move the player's mind into another droid. The one left behind carries on by itself.
func take_over(id: int) -> bool:
	if id == player or id < 0 or id >= droids.size() or not droids[id].awake: return false
	_drop_job(droids[id])
	player = id
	flags["took_over"] = true
	return true


func _drop_job(d: Dictionary) -> void:
	d.job = {}; d.path = PackedVector2Array(); d.idle = 0.0
	d.doing = "Ready" if d.awake else "Dormant"


func _give(d: Dictionary, job: Dictionary, node: String) -> void:
	d.job = job
	d.path = Layout.route(Layout.nearest(d.at), node)
	d.idle = 0.0


## What a droid left to itself would do next. Repairs come first, then the forge's ore.
func _choose(d: Dictionary) -> void:
	if not d.load.is_empty():
		_give(d, {"do": "deliver"}, "forge_n"); return
	if d.order == "hold": d.doing = "Standing by"; return
	if d.order != "haul":
		var worst := ""; var need := 0.0
		for id in SYSTEMS:
			if id == "reactor" and not online("reactor"): continue
			var claimed := 0
			for other in droids:
				if other.id != d.id and other.job.get("system", "") == id: claimed += 1
			var want: float = (100.0 - condition[id]) * (1.8 if condition[id] < OFFLINE_BELOW else 1.0) - claimed * 90.0
			if condition[id] < 99.5 and want > need: need = want; worst = id
		if worst != "":
			_give(d, {"do": "repair", "system": worst}, Layout.SYSTEM_NODES[worst]); return
	if d.order != "repair":
		var ore := _wanted_ore(d.id)
		if ore != "":
			_give(d, {"do": "fetch", "ore": ore}, "hold_p"); return
	d.idle += 1.0
	if d.idle > 6.0:
		var places: Array[String] = ["bay_2", "s2", "quarters_e", "hold_m", "bridge", "core", "bay_3"]
		_give(d, {"do": "walk"}, places[_rng.randi() % places.size()])
	else: d.doing = "Waiting for work"


## An ore the forge is short of and the hold has, that nobody else is already bringing.
func _wanted_ore(who: int) -> String:
	for job in queue:
		if job.paid: continue
		for ore: String in RECIPES[job.id].cost:
			var coming := 0.0
			for d in droids:
				if d.id != who and d.job.get("ore", "") == ore: coming += _capacity(d)
				if d.load.get("ore", "") == ore: coming += d.load.amount
			if feed[ore] + coming < spoken_for(ore) and hold[ore] > 0.0: return ore
	return ""


func _capacity(d: Dictionary) -> float:
	return LOAD * (2.0 if d.kind == "loader" else 1.0)


func _run_droids(dt: float) -> void:
	for d in droids:
		if not d.awake or d.id == player: continue
		if d.job.is_empty():
			d["think"] = d.get("think", 0.0) - dt
			if d.think <= 0.0: d.think = 1.0; _choose(d)
			continue
		if not d.path.is_empty():
			_walk(d, dt); continue
		_work(d, dt)


func _walk(d: Dictionary, dt: float) -> void:
	var names := {"repair": "Going to repair: ", "fetch": "Going to the hold", "deliver": "Hauling ", "walk": "Patrolling"}
	d.doing = names[d.job.do] + (SYSTEM_NAMES[d.job.system].to_lower() if d.job.do == "repair" else "") + (ORE_NAMES[d.load.ore].to_lower() if d.job.do == "deliver" else "")
	var step := WALK_SPEED * dt
	while step > 0.0 and not d.path.is_empty():
		var to: Vector2 = d.path[0] - d.at
		if to.length() > 0.01: d.facing = lerp_angle(d.facing, atan2(-to.x, -to.y), minf(1.0, dt * 6.0))
		if to.length() <= step:
			step -= to.length(); d.at = d.path[0]; d.path.remove_at(0)
		else:
			d.at += to.normalized() * step; step = 0.0


func _work(d: Dictionary, dt: float) -> void:
	match d.job.do:
		"repair":
			var id: String = d.job.system
			if id == "reactor" and not online("reactor"): _drop_job(d); return
			d.doing = "Repairing " + SYSTEM_NAMES[id].to_lower()
			var was := online(id)
			condition[id] = minf(100.0, condition[id] + REPAIR_RATE * (1.0 if d.kind == "maintenance" else 0.55) * dt)
			if not was and online(id): _say("%s back online." % SYSTEM_NAMES[id], "good"); happened.emit("online", Vector3.ZERO)
			if condition[id] >= 100.0: _drop_job(d)
			elif not d.job.get("told", false) and condition[id] > 60.0 and _something_offline(id): _drop_job(d)
		"fetch":
			var ore: String = d.job.ore
			var amount := minf(_capacity(d), hold[ore])
			amount = minf(amount, maxf(0.0, spoken_for(ore) - feed[ore]))
			_drop_job(d)
			if amount <= 0.0: return
			hold[ore] -= amount; d.load = {"ore": ore, "amount": amount}
		"deliver":
			feed[d.load.ore] += d.load.amount
			d.load = {}; flags["hauled"] = true
			_drop_job(d)
		"walk":
			d.doing = "Looking about"
			d.idle += dt
			if d.idle > 4.0: _drop_job(d)


func _something_offline(except: String) -> bool:
	for id in SYSTEMS:
		if id == except or condition[id] >= OFFLINE_BELOW: continue
		if not droids.any(func(o: Dictionary) -> bool: return o.job.get("system", "") == id): return true
	return false


# --- time and purpose --------------------------------------------------------

func step(dt: float) -> void:
	time += dt
	_move(dt); _scan(dt); _mine(dt); _collect(dt); _forge(dt); _run_droids(dt)


## What to do next. It follows what has been achieved, so nothing has to be done in order.
func directive() -> Array[String]:
	if flags.has("ending"): return ["Free to work", "The belt is yours. Mine, build, explore."]
	if flags.has("wreck"): return ["Hail the other ship", "At the scan station, press HAIL."]
	if flags.has("signal"): return ["Reach the transponder", "Lay in a course from the helm. It is a long way out."]
	if built.has("array"): return ["Listen for the fleet", "At the scan station, run a DEEP SWEEP."]
	if not flags.has("reactor"): return ["Restart the reactor", "Aft, through the hold. Hold E at the control column."]
	if not flags.has("seated"): return ["Take the bridge", "Forward along the spine. Press E at the command chair."]
	if not flags.has("woken"): return ["Wake the other droids", "Droids station: WAKE. They will start repairs themselves."]
	if not online("scanner") or not online("lasers") or not online("tractor"): return ["Let the droids work", "They repair by themselves. Watch them on the droid cameras, or send one somewhere yourself."]
	if not flags.has("scanned"): return ["Find ore", "Scan station: SWEEP. Then pick a rock with iron."]
	if not flags.has("arrived") and not flags.has("cut"): return ["Move in on a rock", "Helm: choose a contact, then SET COURSE."]
	if not flags.has("cut"): return ["Cut the ore", "Mining station: aim at a glowing seam and hold the button. Watch the heat."]
	var short: Array[String] = []
	for ore: String in RECIPES.array.cost:
		if stock(ore) < RECIPES.array.cost[ore]: short.append("%d %s" % [ceili(RECIPES.array.cost[ore] - stock(ore)), ORE_NAMES[ore].to_lower()])
	if queue.any(func(j: Dictionary) -> bool: return j.id == "array"): return ["Build the deep-range array", "Droids carry the ore to the forge. More power to the forge speeds it up."]
	if short.is_empty(): return ["Build the deep-range array", "Forge station: order it."]
	return ["Gather ore for the deep-range array", "Still needed: " + ", ".join(short) + "."]


func hail() -> bool:
	if not flags.has("wreck") or flags.has("ending"): return false
	flags["ending"] = true
	happened.emit("ending", Vector3.ZERO)
	return true


func _say(text: String, kind: String) -> void:
	said.emit(text, kind)


# --- saving ------------------------------------------------------------------

const SAVED: Array[String] = ["time", "heading", "speed", "throttle", "wheel", "course", "condition", "power", "heat", "overheated", "hold", "feed", "queue", "built", "player", "target", "flags"]

func to_save() -> String:
	var out := {"version": 1, "seed": seed_value, "pos": [pos.x, pos.y], "rocks": [], "droids": []}
	for key in SAVED: out[key] = get(key)
	for r in rocks: out.rocks.append({"known": r.known, "name": r.name, "left": r.seams.map(func(s: Dictionary) -> float: return s.left)})
	for d in droids: out.droids.append({"name": d.name, "kind": d.kind, "at": [d.at.x, d.at.y], "facing": d.facing, "awake": d.awake, "order": d.order, "load": d.load})
	# Loose ore is counted as collected rather than lost.
	for c in chunks: out.hold[c.ore] = out.hold[c.ore] + 1.0
	return JSON.stringify(out)


## A game from saved text, or null when the text is not a save from this version.
static func from_save(text: String) -> Sim:
	var json := JSON.new()
	if json.parse(text) != OK: return null
	var raw: Variant = json.data
	if not raw is Dictionary or raw.get("version") != 1.0 or not raw.get("seed") is float: return null
	var s := Sim.new(int(raw.seed))
	if not _fits(raw, s): return null
	s.pos = Vector2(raw.pos[0], raw.pos[1])
	for key in ["time", "heading", "speed", "throttle", "wheel", "heat"]: s.set(key, float(raw[key]))
	for key in ["course", "player", "target"]: s.set(key, int(raw[key]))
	s.overheated = raw.overheated
	for id in SYSTEMS: s.condition[id] = clampf(raw.condition[id], 0.0, 100.0)
	for id in POWERED: s.power[id] = clampi(int(raw.power[id]), 0, MAX_PIPS)
	for ore in ORES: s.hold[ore] = clampf(raw.hold[ore], 0.0, 999.0); s.feed[ore] = clampf(raw.feed[ore], 0.0, 999.0)
	for job: Dictionary in raw.queue: s.queue.append({"id": job.id, "paid": job.paid, "done": float(job.done)})
	for id: String in raw.built: s.built[id] = int(raw.built[id])
	for id: String in raw.flags: s.flags[id] = true
	for k in s.rocks.size():
		s.rocks[k].known = int(raw.rocks[k].known); s.rocks[k].name = str(raw.rocks[k].name)
		for m in s.rocks[k].seams.size(): s.rocks[k].seams[m].left = maxf(0.0, raw.rocks[k].left[m])
	s.droids.clear()
	for d: Dictionary in raw.droids:
		s._add_droid(str(d.name), d.kind, "bay", d.awake)
		var made := s.droids[-1]
		made.at = Vector2(d.at[0], d.at[1]); made.facing = float(d.facing); made.order = d.order
		if not d.load.is_empty(): made.load = {"ore": d.load.ore, "amount": float(d.load.amount)}
	if s.demand() > s.supply():
		for id in POWERED: s.power[id] = 0
	return s


static func _fits(raw: Dictionary, s: Sim) -> bool:
	for key in SAVED:
		if not raw.has(key): return false
	for key in ["time", "heading", "speed", "throttle", "wheel", "heat", "course", "player", "target"]:
		if not raw[key] is float or not is_finite(raw[key]): return false
	var two := func(v: Variant) -> bool: return v is Array and v.size() == 2 and v[0] is float and v[1] is float
	var numbers := func(v: Variant, keys: Array) -> bool:
		return v is Dictionary and keys.all(func(k: String) -> bool: return v.get(k) is float)
	if not two.call(raw.get("pos")) or not raw.overheated is bool: return false
	if not numbers.call(raw.condition, SYSTEMS) or not numbers.call(raw.power, POWERED): return false
	if not numbers.call(raw.hold, ORES) or not numbers.call(raw.feed, ORES): return false
	if not raw.built is Dictionary or not raw.built.keys().all(func(k: String) -> bool: return RECIPES.has(k) and raw.built[k] is float): return false
	if not raw.flags is Dictionary or not raw.queue is Array: return false
	for job: Variant in raw.queue:
		if not job is Dictionary or not RECIPES.has(job.get("id")) or not job.get("paid") is bool or not job.get("done") is float: return false
	if not raw.get("rocks") is Array or raw.rocks.size() != s.rocks.size(): return false
	for k in s.rocks.size():
		var r: Variant = raw.rocks[k]
		if not r is Dictionary or not r.get("known") is float or not r.get("left") is Array or r.left.size() != s.rocks[k].seams.size(): return false
		if not r.left.all(func(n: Variant) -> bool: return n is float): return false
	if not raw.get("droids") is Array or raw.droids.size() < 3 or raw.droids.size() > 6: return false
	for d: Variant in raw.droids:
		if not d is Dictionary or not two.call(d.get("at")) or not d.get("awake") is bool or not d.get("facing") is float: return false
		if not d.get("kind") in ["maintenance", "loader"] or not ORDERS.has(d.get("order")) or not d.get("load") is Dictionary: return false
		if Layout.room_at(Vector2(d.at[0], d.at[1])) == "": return false
		if not d.load.is_empty() and (not ORES.has(d.load.get("ore")) or not d.load.get("amount") is float): return false
	var who := int(raw.player)
	return who >= 0 and who < raw.droids.size() and raw.droids[who].awake and int(raw.course) < s.rocks.size() and int(raw.target) < s.rocks.size()
