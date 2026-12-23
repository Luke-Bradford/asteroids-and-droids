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
## Everything outside the hull.
var field: Field
var condition := {}
var power := {}
var hold := {}
var feed := {}
var queue: Array[Dictionary] = []
var built := {}
var droids: Array[Dictionary] = []
var player := 0
var started := false
var flags := {}
var _rng := RandomNumberGenerator.new()


func _init(new_seed := 7) -> void:
	seed_value = new_seed
	_rng.seed = new_seed * 977 + 13
	for id in SYSTEMS: condition[id] = 100.0
	condition.merge({"reactor": 24.0, "network": 12.0, "scanner": 18.0, "lasers": 22.0, "engines": 41.0, "tractor": 26.0, "forge": 28.0}, true)
	for id in POWERED: power[id] = 0
	power["engines"] = 1
	for ore in ORES: hold[ore] = 0.0; feed[ore] = 0.0
	field = Field.new(new_seed); field.said.connect(_say); field.happened.connect(func(what: String, where: Vector3) -> void: happened.emit(what, where)); field.landed.connect(_land)
	_add_droid("M-1", "maintenance", "bay_1", true)
	_add_droid("K-2", "loader", "bay_2", false)
	_add_droid("T-3", "maintenance", "bay_3", false)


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


# --- outside -----------------------------------------------------------------

func scan(deep := false) -> bool:
	if not online("scanner") or power["scanner"] == 0:
		_say("Scanner has no power." if online("scanner") else "Scanner offline.", "warn"); return false
	if deep and not built.has("array"): return false
	return field.sweep(deep)


func set_course(id: int) -> bool:
	if not online("engines"): _say("Engines offline.", "warn"); return false
	return field.set_course(id)


func laser_ready() -> bool: return online("lasers") and power["lasers"] > 0 and not field.overheated


## What the ship can give the work outside.
func gear() -> Dictionary:
	return {"drive": strength("engines"), "radar": strength("scanner"), "laser": strength("lasers"), "tractor": strength("tractor"), "coils": built.has("coils"), "room": HOLD_LIMIT - hold_total()}


func _land(ore: String, amount: float) -> void:
	hold[ore] += amount
	if hold_total() >= HOLD_LIMIT - 1.0: _say("Hold full.", "warn")


func hold_total() -> float:
	var total := 0.0
	for ore in ORES: total += hold[ore]
	return total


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
	field.step(dt, gear()); _forge(dt); _run_droids(dt)


## What to do next. It follows what has been achieved, so nothing has to be done in order.
func directive() -> Array[String]:
	if flags.has("ending"): return ["Free to work", "The belt is yours. Mine, build, explore."]
	if field.flags.has("wreck"): return ["Hail the other ship", "At the scan station, press HAIL."]
	if field.flags.has("signal"): return ["Reach the transponder", "Lay in a course from the helm. It is a long way out, and above you."]
	if built.has("array"): return ["Listen for the fleet", "At the scan station, run a DEEP SWEEP."]
	if not flags.has("reactor"): return ["Restart the reactor", "Aft, through the hold. Hold E at the control column."]
	if not flags.has("seated"): return ["Take the bridge", "Forward along the spine. Press E at the command chair."]
	if not flags.has("woken"): return ["Wake the other droids", "Droids station: WAKE. They will start repairs themselves."]
	if not online("scanner") or not online("lasers") or not online("tractor"): return ["Let the droids work", "They repair by themselves. Watch them on the droid cameras, or send one somewhere yourself."]
	if not field.flags.has("scanned"): return ["Find out what is out there", "Scanner: SWEEP. Radar hears where things are, not what they are."]
	if not field.flags.has("arrived") and not field.flags.has("cut"): return ["Move in on a rock", "Helm: choose a contact, then SET COURSE. Metal answers radar louder than stone."]
	if not field.flags.has("ranged"): return ["Map the rock", "Scanner: LIDAR. It measures the side it can see. Bright points are metal."]
	if not field.flags.has("cut"): return ["Taste the rock", "Mining: LAMPS on, and hold the button on a vein. The colour of the glow says what is burning."]
	if not field.flags.has("freed"): return ["Slice a piece off", "Burning ore wastes nearly all of it. Cut across an edge of the rock, right through, and the tractor takes the piece whole."]
	var short: Array[String] = []
	for ore: String in RECIPES.array.cost:
		if stock(ore) < RECIPES.array.cost[ore]: short.append("%d %s" % [ceili(RECIPES.array.cost[ore] - stock(ore)), ORE_NAMES[ore].to_lower()])
	if queue.any(func(j: Dictionary) -> bool: return j.id == "array"): return ["Build the deep-range array", "Droids carry the ore to the forge. More power to the forge speeds it up."]
	if short.is_empty(): return ["Build the deep-range array", "Forge station: order it."]
	return ["Gather ore for the deep-range array", "Still needed: " + ", ".join(short) + "."]


func hail() -> bool:
	if not field.flags.has("wreck") or flags.has("ending"): return false
	flags["ending"] = true
	happened.emit("ending", Vector3.ZERO)
	return true


func _say(text: String, kind: String) -> void:
	said.emit(text, kind)


# --- saving ------------------------------------------------------------------

const SAVED: Array[String] = ["time", "condition", "power", "hold", "feed", "queue", "built", "player", "flags"]

func to_save() -> String:
	var out := {"version": 2, "seed": seed_value, "field": field.to_save(), "outside": field.flags, "droids": []}
	for key in SAVED: out[key] = get(key)
	for d in droids: out.droids.append({"name": d.name, "kind": d.kind, "at": [d.at.x, d.at.y], "facing": d.facing, "awake": d.awake, "order": d.order, "load": d.load})
	# Loose ore is counted as collected rather than lost.
	out.hold = hold.duplicate()
	for c in field.chunks: out.hold[c.ore] = out.hold[c.ore] + c.amount
	return JSON.stringify(out)


## A game from saved text, or null when the text is not a save from this version.
static func from_save(text: String) -> Sim:
	var json := JSON.new()
	if json.parse(text) != OK: return null
	var raw: Variant = json.data
	if not raw is Dictionary or raw.get("version") != 2.0 or not raw.get("seed") is float: return null
	var s := Sim.new(int(raw.seed))
	if not _fits(raw): return null
	s.field.restore(raw.field)
	for id: String in raw.outside: s.field.flags[id] = true
	s.time = float(raw.time)
	s.player = int(raw.player)
	for id in SYSTEMS: s.condition[id] = clampf(raw.condition[id], 0.0, 100.0)
	for id in POWERED: s.power[id] = clampi(int(raw.power[id]), 0, MAX_PIPS)
	for ore in ORES: s.hold[ore] = clampf(raw.hold[ore], 0.0, 999.0); s.feed[ore] = clampf(raw.feed[ore], 0.0, 999.0)
	for job: Dictionary in raw.queue: s.queue.append({"id": job.id, "paid": job.paid, "done": float(job.done)})
	for id: String in raw.built: s.built[id] = int(raw.built[id])
	for id: String in raw.flags: s.flags[id] = true
	s.droids.clear()
	for d: Dictionary in raw.droids:
		s._add_droid(str(d.name), d.kind, "bay", d.awake)
		var made := s.droids[-1]
		made.at = Vector2(d.at[0], d.at[1]); made.facing = float(d.facing); made.order = d.order
		if not d.load.is_empty(): made.load = {"ore": d.load.ore, "amount": float(d.load.amount)}
	if s.demand() > s.supply():
		for id in POWERED: s.power[id] = 0
	return s


static func _fits(raw: Dictionary) -> bool:
	for key in SAVED:
		if not raw.has(key): return false
	for key in ["time", "player"]:
		if not raw[key] is float or not is_finite(raw[key]): return false
	var two := func(v: Variant) -> bool: return v is Array and v.size() == 2 and v[0] is float and v[1] is float
	var numbers := func(v: Variant, keys: Array) -> bool:
		return v is Dictionary and keys.all(func(k: String) -> bool: return v.get(k) is float)
	if not Field.fits(raw.get("field")) or not raw.get("outside") is Dictionary: return false
	if not numbers.call(raw.condition, SYSTEMS) or not numbers.call(raw.power, POWERED): return false
	if not numbers.call(raw.hold, ORES) or not numbers.call(raw.feed, ORES): return false
	if not raw.built is Dictionary or not raw.built.keys().all(func(k: String) -> bool: return RECIPES.has(k) and raw.built[k] is float): return false
	if not raw.flags is Dictionary or not raw.queue is Array: return false
	for job: Variant in raw.queue:
		if not job is Dictionary or not RECIPES.has(job.get("id")) or not job.get("paid") is bool or not job.get("done") is float: return false
	if not raw.get("droids") is Array or raw.droids.size() < 3 or raw.droids.size() > 6: return false
	for d: Variant in raw.droids:
		if not d is Dictionary or not two.call(d.get("at")) or not d.get("awake") is bool or not d.get("facing") is float: return false
		if not d.get("kind") in ["maintenance", "loader"] or not ORDERS.has(d.get("order")) or not d.get("load") is Dictionary: return false
		if Layout.room_at(Vector2(d.at[0], d.at[1])) == "": return false
		if not d.load.is_empty() and (not ORES.has(d.load.get("ore")) or not d.load.get("amount") is float): return false
	var who := int(raw.player)
	return who >= 0 and who < raw.droids.size() and raw.droids[who].awake
