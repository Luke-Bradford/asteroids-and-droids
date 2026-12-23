class_name WorksSim
extends RefCounted
## The rules of the Works: salvage, power, fuel, repair, and several bodies to do it with.
## No graphics. Every act names the droid doing it, so more than one mind could play.
##
## Nothing is ever lost for good: cable comes back when unplugged, the isotope cell never
## dies, tanks always weep a little back, and any part can be broken down again.

signal said(text: String, kind: String)
signal happened(what: String, where: Vector3)

const PARTS := {
	"cable": {"name": "Cable, 20 m", "cost": {"metal": 1, "wire": 3}, "about": "Carries power between sockets."},
	"fuse": {"name": "Fuse", "cost": {"metal": 1, "wire": 1}, "about": "Junctions, pumps, generators."},
	"coil": {"name": "Motor coil", "cost": {"metal": 3, "wire": 5}, "about": "Doors, generators, cradles."},
	"cell": {"name": "Droid cell", "cost": {"metal": 4, "wire": 3, "chips": 3}, "about": "A heart for a dead droid."},
	"plate": {"name": "Hull plate", "cost": {"metal": 5}, "about": "Seals splits and breaches."},
	"board": {"name": "Relay board", "cost": {"wire": 3, "chips": 4}, "about": "Joins a section to your link."},
	"pipe": {"name": "Coolant pipe", "cost": {"metal": 3}, "about": "Pumps, plant, burst mains."},
	"sensor": {"name": "Sensor head", "cost": {"wire": 2, "chips": 2}, "about": "Doors and relays see with these."},
}
const RAW: Array[String] = ["metal", "wire", "chips"]
const RAW_NAMES := {"metal": "Metal", "wire": "Wire", "chips": "Chips"}
const REACH := 2.1
const MAX_CABLE := 90.0
const CUT_SECONDS := 2.2
const CUT_CHARGE := 1.0
const BURN := 0.012
const TANK_START := {"tram_tank": 90.0, "main_tank": 260.0}
const TANK_FLOOR := 25.0
const CAN := 60.0
const TANK_SIZE := 120.0
const ORDERS: Array[String] = ["follow", "gather", "stay"]
const ORDER_NAMES := {"follow": "Follow me", "gather": "Gather scrap", "stay": "Stay here"}

var time := 0.0
var bag := {"metal": 2, "wire": 3, "chips": 0}
## Pieces brought back whole but no good as they are: a bench grinds them to metal, wire and chips.
var items := {}
var parts := {"fuse": 0, "coil": 0, "cell": 0, "plate": 0, "board": 0, "pipe": 0, "sensor": 0}
var cable := 20.0
var can := 0.0
var things := {}
var cables: Array[Dictionary] = []
var scrap: Array[Dictionary] = []
var droids: Array[Dictionary] = []
var player := 0
var flags := {}
## The crusher's restart: lever 0 to 5, speed and shake 0 to 1.
var lever := 0
var spin := 0.0
var shake := 0.0
var steady := 0.0
var _live := {}
var _nets: Array[Dictionary] = []
var _dirty := true


func _init() -> void:
	for id: String in WorksMap.THINGS:
		var t: Dictionary = WorksMap.THINGS[id]
		things[id] = {"fitted": not t.has("parts"), "on": t.get("on", false) or t.kind == "source", "open": false, "done": false, "work": 0.0, "fuel": 0.0}
	for id: String in TANK_START: things[id].fuel = TANK_START[id]
	scrap = WorksMap.scrap()
	for id: String in WorksPieces.BLOCKS: scrap.append({"at": spec(id).at, "model": id, "thing": id, "gives": WorksPieces.yields(id)})
	for s in scrap:
		s["left"] = true; s["pieces"] = WorksPieces.of(s.model).map(func(_p: Dictionary) -> bool: return true); s["holds"] = WorksPieces.of(s.model).map(func(p: Dictionary) -> Array: return p.holds.map(func(_h: Dictionary) -> float: return 0.0))
	for i: String in WorksPieces.ITEMS: items[i] = 0
	_droid("M-1", "repair", "dock", true); _droid("H-4", "hauler", "shop_c", false); _droid("W-2", "welder", "nest", false); _droid("P-9", "canary", "gal_b", false)


func _droid(name: String, kind: String, node: String, awake: bool) -> void:
	droids.append({"id": droids.size(), "name": name, "kind": kind, "at": WorksMap.NODES[node], "yaw": 0.0, "awake": awake, "charge": 100.0, "order": "follow", "path": [] as Array[String], "work": 0.0, "goal": -1, "wait": 0.0})


func spec(id: String) -> Dictionary: return WorksMap.THINGS[id]
func kind_of(who: int) -> Dictionary: return WorksMap.KINDS[droids[who].kind]
func near(who: int, id: String) -> bool:
	var at: Vector3 = spec(id).get("at", Vector3.INF); var from: Vector3 = droids[who].at
	return Vector2(at.x - from.x, at.z - from.z).length() <= REACH + (0.8 if spec(id).kind == "door" else 0.0) and absf(at.y - from.y) < 3.0


func open_doors() -> Dictionary:
	var out := {}
	for id: String in things:
		if things[id].open or (spec(id).kind == "force" and things[id].done): out[id] = true
	return out


func carried() -> int:
	var n := 0
	for r in RAW: n += bag[r]
	for i: String in items:
		for r: String in WorksPieces.ITEMS[i].raw: n += items[i] * WorksPieces.ITEMS[i].raw[r]
	return n


func capacity() -> float:
	var total := 0.0
	for d in droids:
		if d.awake: total += WorksMap.KINDS[d.kind].carry
	return total


# --- power -------------------------------------------------------------------

## A thing gives or draws only once it has its parts, is switched on, and what it leans on
## is done.
func ready(id: String) -> bool:
	var t: Dictionary = things[id]
	if not t.fitted: return false
	for need: String in spec(id).get("needs", []):
		if not (things[need].done or (things[need].fitted and spec(need).kind == "junction")): return false
	return true


func output(id: String) -> float:
	var s := spec(id)
	if not things[id].on or not things[id].fitted: return 0.0
	if s.kind == "generator" and things[id].fuel <= 0.0: return 0.0
	return s.kw if s.kind in ["source", "generator"] else 0.0


func draw(id: String) -> float:
	var s := spec(id)
	if s.kind in ["source", "generator", "junction", "tank", "force", "fix"] or not ready(id): return 0.0
	if s.kind == "crusher": return s.kw * clampf(spin + 0.12, 0.0, 1.0) if lever > 0 else 0.0
	if s.kind == "door": return s.kw if things[id].on and not things[id].open else 0.0
	return s.kw if things[id].on else 0.0


func _solve() -> void:
	# Buses joined by a cable are one net. A bus only passes power once its box is fused.
	var group := {}
	for id: String in WorksMap.THINGS:
		if spec(id).has("bus"): group[spec(id).bus] = spec(id).bus
	for c in cables:
		if not (_passes(c.a) and _passes(c.b)): continue
		var from: String = group[spec(c.a).bus]; var to: String = group[spec(c.b).bus]
		for b: String in group:
			if group[b] == from: group[b] = to
	var nets := {}
	for id: String in WorksMap.THINGS:
		if not spec(id).has("bus"): continue
		var g: String = group[spec(id).bus]
		if not nets.has(g): nets[g] = {"supply": 0.0, "demand": 0.0, "members": [] as Array[String]}
		nets[g].supply += output(id); nets[g].demand += draw(id); nets[g].members.append(id)
	_nets.assign(nets.values()); _live.clear()
	for n in _nets:
		var ok: bool = n.supply > 0.0 and n.demand <= n.supply + 0.001
		for id: String in n.members: _live[id] = ok
	_dirty = false


func _passes(id: String) -> bool: return spec(id).kind != "junction" or things[id].fitted
func live(id: String) -> bool:
	if _dirty: _solve()
	return _live.get(id, false)
func net_of(id: String) -> Dictionary:
	if _dirty: _solve()
	for n in _nets:
		if n.members.has(id): return n
	return {"supply": 0.0, "demand": 0.0, "members": [] as Array[String]}
func working(id: String) -> bool: return live(id) and ready(id) and things[id].on


## A section's lights are on: colour comes back to it.
func lit(section: String) -> bool:
	if section == "veins": return live("hatch")
	return working({"street": "street_lights", "annex": "annex_lights", "crusher": "hall_lights"}[section])


## Sections that answer over the wireless link.
func joined() -> Array[String]:
	var out: Array[String] = ["veins"]
	if things.street_box.fitted: out.append("street")
	if things.relay.done: out.append("annex")
	if things.hall_relay.done: out.append("crusher")
	return out


func toggle(id: String) -> bool:
	if spec(id).kind in ["door", "junction", "tank", "force", "fix", "relay", "crusher"] or not things[id].fitted: return false
	if spec(id).kind == "source" and id == "rtg": return false
	if spec(id).kind == "generator" and not things[id].on and things[id].fuel <= 0.0: _say("%s has no fuel." % spec(id).name, "warn"); return false
	things[id].on = not things[id].on; _dirty = true
	happened.emit("switch", spec(id).get("at", Vector3.ZERO))
	var n := net_of(id)
	if things[id].on and n.demand > n.supply and n.supply > 0.0: _say("Overloaded: %.0f of %.0f kW. Nothing on this line will run." % [n.demand, n.supply], "warn")
	return true


# --- cable -------------------------------------------------------------------

func has_socket(id: String) -> bool: return spec(id).has("bus") and spec(id).has("at") and spec(id).kind in ["source", "generator", "junction", "door"]


func plug_length(a: String, b: String, who: int) -> float:
	var ways: Array = kind_of(who).ways.duplicate()
	if not ways.has("lane"): ways.append("lane")
	var path := WorksMap.route(spec(a).node, spec(b).node, ways, open_doors().merged({"hatch": true}))
	return INF if path.is_empty() else maxf(3.0, WorksMap.length(path) + 1.0)


func connect_cable(who: int, a: String, b: String) -> bool:
	if a == b or not has_socket(a) or not has_socket(b) or not near(who, b): return false
	if cables.any(func(c: Dictionary) -> bool: return (c.a == a and c.b == b) or (c.a == b and c.b == a)): return false
	var long := plug_length(a, b, who)
	if long > MAX_CABLE: _say("Too far for one line." if long < INF else "No way through for a line.", "warn"); return false
	if long > cable: _say("Needs %d m of cable. You have %d m." % [ceili(long), int(cable)], "warn"); return false
	cable -= long
	var ways: Array = kind_of(who).ways.duplicate(); ways.append("lane")
	cables.append({"a": a, "b": b, "long": long, "path": WorksMap.route(spec(a).node, spec(b).node, ways, open_doors().merged({"hatch": true}))})
	_dirty = true; flags["cabled"] = true; happened.emit("plug", spec(b).at)
	var n := net_of(b)
	if n.demand > n.supply and n.supply > 0.0: _say("Overloaded: %.0f of %.0f kW." % [n.demand, n.supply], "warn")
	return true


func unplug(who: int, id: String) -> bool:
	if not near(who, id): return false
	for k in range(cables.size() - 1, -1, -1):
		if cables[k].a == id or cables[k].b == id:
			cable += cables[k].long; cables.remove_at(k); _dirty = true; happened.emit("plug", spec(id).at); return true
	return false


# --- salvage and making --------------------------------------------------------

func scrap_near(who: int) -> int:
	var best := -1; var gap := REACH
	for k in scrap.size():
		var d: float = (scrap[k].at as Vector3).distance_to(droids[who].at)
		if scrap[k].left and d < gap: gap = d; best = k
	return best


## Whether anything still lies on a piece.
func covered(k: int, p: int) -> bool: return (WorksPieces.of(scrap[k].model)[p].on as Array).any(func(o: int) -> bool: return scrap[k].pieces[o])


## How many of a piece's fixings still hold.
func holding(k: int, p: int) -> int: return (scrap[k].holds[p] as Array).reduce(func(n: int, v: float) -> int: return n + (1 if v < 1.0 else 0), 0)


## Work at one fixing for a while. `effort` is seconds of steady work. True as it gives.
func undo(who: int, k: int, p: int, h: int, effort: float) -> bool:
	var d := droids[who]; var held: Array = scrap[k].holds[p]
	if not d.kind in ["repair", "hauler"] or not scrap[k].pieces[p] or held[h] >= 1.0: return false
	var fixing: Dictionary = WorksPieces.FIXINGS[WorksPieces.of(scrap[k].model)[p].holds[h].kind]
	if d.charge < fixing.charge: _say("Charge too low. Find a live socket.", "warn"); return false
	held[h] = minf(1.0, held[h] + effort / fixing.seconds)
	if held[h] < 1.0: return false
	d.charge -= fixing.charge; return true


## Why a piece cannot be lifted away yet, or "" if it can.
func stuck(who: int, k: int, p: int) -> String:
	if covered(k, p): return "Something is lying on it"
	if holding(k, p) > 0: return "Still held"
	if WorksPieces.of(scrap[k].model)[p].heavy and droids[who].kind != "hauler": return "Too heavy. It wants the hauler"
	if not droids[who].kind in ["repair", "hauler"]: return "Needs hands"
	return "No room to carry it" if carried() >= capacity() else ""


## Lift a freed piece away. Returns what it turned out to be: a part's id if it is still
## sound, an item's if it is only good for the bench, or "".
func lift(who: int, k: int, p: int) -> String:
	if not scrap[k].pieces[p] or stuck(who, k, p) != "": return ""
	var item: String = WorksPieces.of(scrap[k].model)[p].item; scrap[k].pieces[p] = false; flags["cut"] = true; var got := item
	if WorksPieces.sound(k, p, item): got = WorksPieces.ITEMS[item]["as"]; parts[got] += 1
	else: items[item] += 1
	happened.emit("lifted", scrap[k].at)
	if not (scrap[k].pieces as Array).has(true):
		scrap[k].left = false
		if scrap[k].has("thing"):
			things[scrap[k].thing].done = true; happened.emit("forced", scrap[k].at)
			_say({"grille": "Grille off.", "debris": "Way clear.", "jam": "The slab is out. The jaws are free."}[scrap[k].thing], "good")
	return got


## The next piece a droid could take off by itself, or -1.
func next_piece(who: int, k: int) -> int:
	for p in (scrap[k].pieces as Array).size():
		if scrap[k].pieces[p] and not covered(k, p) and (droids[who].kind == "hauler" or not WorksPieces.of(scrap[k].model)[p].heavy): return p
	return -1


## A droid working on its own takes wreckage apart a piece at a time. True as one comes off.
func cut(who: int, k: int, dt: float) -> bool:
	var d := droids[who]
	if k < 0 or not scrap[k].left or not d.kind in ["repair", "hauler"]: return false
	if carried() >= capacity(): _say("No room. Take it to a bench, or wake a hauler.", "warn"); d.work = 0.0; return false
	if d.charge < CUT_CHARGE: _say("Charge too low to cut. Find a live socket.", "warn"); return false
	var p := next_piece(who, k)
	if p < 0: d.goal = -1; return false
	if d.goal != k: d.goal = k; d.work = 0.0
	d.work += dt / CUT_SECONDS
	if d.work < 1.0: return false
	d.work = 0.0; d.charge -= CUT_CHARGE; (scrap[k].holds[p] as Array).fill(1.0); lift(who, k, p)
	if not scrap[k].left: d.goal = -1
	return true


## Where in the list of wreckage a blockage is.
func block(id: String) -> int: return scrap.find_custom(func(s: Dictionary) -> bool: return s.get("thing", "") == id)


## A bench within reach that is running, or the workshop over the link once it has joined.
func bench_for(who: int) -> String:
	for id: String in ["bench", "fab"]:
		if working(id) and near(who, id): return id
	return "fab" if joined().has("annex") and working("fab") else ""


## Put everything carried that is not a working part through the bench. Returns how many.
func feed(who: int) -> int:
	if bench_for(who) == "": return 0
	var n := 0
	for i: String in items:
		n += items[i]
		for r: String in WorksPieces.ITEMS[i].raw: bag[r] += items[i] * WorksPieces.ITEMS[i].raw[r]
		items[i] = 0
	if n > 0: flags["fed"] = true; happened.emit("fed", droids[who].at)
	return n


func can_make(id: String) -> bool:
	for r: String in PARTS[id].cost:
		if bag[r] < PARTS[id].cost[r]: return false
	return true


func make(who: int, id: String) -> bool:
	if not PARTS.has(id) or bench_for(who) == "" or not can_make(id): return false
	for r: String in PARTS[id].cost: bag[r] -= PARTS[id].cost[r]
	if id == "cable": cable += 20.0
	else: parts[id] += 1
	flags["made"] = true; happened.emit("made", droids[who].at)
	return true


## Break a part back down, for most of what went into it.
func unmake(who: int, id: String) -> bool:
	if not PARTS.has(id) or bench_for(who) == "": return false
	if id == "cable":
		if cable < 20.0: return false
		cable -= 20.0
	elif parts[id] < 1: return false
	else: parts[id] -= 1
	for r: String in PARTS[id].cost: bag[r] += PARTS[id].cost[r]
	return true


func missing(id: String) -> Dictionary:
	var out := {}
	if things[id].fitted: return out
	for p: String in spec(id).parts:
		if parts[p] < spec(id).parts[p]: out[p] = spec(id).parts[p] - parts[p]
	return out


func fit(who: int, id: String) -> bool:
	if things[id].fitted or not near(who, id): return false
	var only: String = spec(id).get("who", "")
	if (only != "" and droids[who].kind != only) or (only == "" and droids[who].kind != "repair") or not missing(id).is_empty(): return false
	for p: String in spec(id).parts: parts[p] -= spec(id).parts[p]
	things[id].fitted = true; _dirty = true
	if spec(id).kind == "fix": things[id].done = true; _say("%s sealed." % spec(id).name, "good")
	else: _say("%s repaired." % spec(id).name, "good")
	if spec(id).kind == "door": things[id].on = true
	if spec(id).kind == "cradle": things[id].on = true
	happened.emit("fitted", spec(id).at)
	return true


func recharge(who: int, dt: float) -> bool:
	for id: String in things:
		if spec(id).has("at") and spec(id).has("bus") and near(who, id) and net_of(id).supply > 0.0:
			droids[who].charge = minf(100.0, droids[who].charge + 45.0 * dt); return droids[who].charge < 100.0
	return false


# --- fuel --------------------------------------------------------------------

func drain(who: int, id: String, dt: float) -> bool:
	if spec(id).kind != "tank" or not near(who, id) or can >= CAN or things[id].fuel <= 0.0: return false
	var take := minf(minf(24.0 * dt, CAN - can), things[id].fuel)
	can += take; things[id].fuel -= take; flags["fuel"] = true
	return true


func refuel(who: int, id: String, dt: float) -> bool:
	if spec(id).kind != "generator" or not near(who, id) or can <= 0.0 or things[id].fuel >= TANK_SIZE: return false
	var give := minf(minf(24.0 * dt, can), TANK_SIZE - things[id].fuel)
	can -= give; things[id].fuel += give; _dirty = true
	return true


# --- droids ------------------------------------------------------------------

func become(id: int) -> bool:
	if id < 0 or id >= droids.size() or id == player or not droids[id].awake: return false
	droids[id].path = [] as Array[String]; player = id; return true


func give_order(id: int, what: String) -> void:
	if ORDERS.has(what): droids[id].order = what; droids[id].path = [] as Array[String]; droids[id].goal = -1


func _run(d: Dictionary, dt: float) -> void:
	var ways: Array = WorksMap.KINDS[d.kind].ways.filter(func(w: String) -> bool: return w != "climb")
	d.wait -= dt
	if d.path.is_empty() and d.wait <= 0.0:
		d.wait = 0.7
		var here := WorksMap.nearest(d.at)
		if d.order == "follow" and (droids[player].at as Vector3).distance_to(d.at) > 4.5:
			var to := WorksMap.nearest(droids[player].at)
			if to != here: d.path = WorksMap.route(here, to, ways, open_doors())
		elif d.order == "gather" and d.kind in ["repair", "hauler"] and d.goal < 0 and carried() < capacity() and d.charge >= CUT_CHARGE:
			var best := INF
			for k in scrap.size():
				if not scrap[k].left or scrap[k].has("thing") or next_piece(d.id, k) < 0 or droids.any(func(o: Dictionary) -> bool: return o.id != d.id and o.goal == k): continue
				var node := WorksMap.nearest(scrap[k].at); var path := WorksMap.route(here, node, ways, open_doors())
				if path.is_empty() or (scrap[k].at as Vector3).distance_to(WorksMap.NODES[node]) > 14.0: continue
				var far := WorksMap.length(path)
				if far < best: best = far; d.goal = k; d.path = path; d.work = 0.0
	if not d.path.is_empty(): _step(d, WorksMap.NODES[d.path[0]], dt, true); return
	if d.order == "gather" and d.goal >= 0:
		var k: int = d.goal
		if not scrap[k].left: d.goal = -1; return
		if (scrap[k].at as Vector3).distance_to(d.at) > 1.5: _step(d, scrap[k].at, dt, false)
		else: cut(d.id, k, dt * 0.6)
	elif d.charge < 60.0: d.charge = minf(60.0, d.charge + dt)


func _step(d: Dictionary, to: Vector3, dt: float, along: bool) -> void:
	if d.kind == "canary": to.y += 1.3
	var gap: Vector3 = to - d.at; var go: float = WorksMap.KINDS[d.kind].speed * 0.8 * dt
	if Vector2(gap.x, gap.z).length() > 0.05: d.yaw = lerp_angle(d.yaw, atan2(-gap.x, -gap.z), minf(1.0, dt * 6.0))
	if gap.length() <= go:
		d.at = to
		if along: d.path.pop_front()
	else: d.at += gap.normalized() * go


# --- time --------------------------------------------------------------------

func pull(by: int) -> void:
	if not working_crusher(): return
	lever = clampi(lever + by, 0, 5); _dirty = true
	happened.emit("switch", spec("crusher").at)


## Everything the crusher needs, and what is still wrong with it.
func crusher_faults() -> Array[String]:
	var out: Array[String] = []
	if not things.hall_box.fitted: out.append("Hall junction has no fuses")
	if not things.jam.done: out.append("Slab wedged in the jaws, port side catwalk")
	if not cables.any(func(c: Dictionary) -> bool: return c.a == "jaw_box" or c.b == "jaw_box"): out.append("Jaw drive has no line. The catwalk to it is gone")
	if not things.leak.done: out.append("Coolant main split, Annex 4 pump room")
	elif not working("pump"): out.append("Coolant pump not running")
	if out.is_empty() and net_of("jaw_box").supply <= 0.0: out.append("No power on the line")
	return out


func working_crusher() -> bool: return crusher_faults().is_empty()


func _trip(why: String) -> void:
	lever = 0; shake = 0.0; steady = 0.0; _dirty = true
	_say(why, "warn"); happened.emit("trip", spec("crusher").at)


func _crush(dt: float) -> void:
	if flags.has("crushing"): spin = move_toward(spin, 1.0, dt * 0.2); return
	if lever > 0:
		if not working_crusher(): _trip("Crusher tripped: %s." % crusher_faults()[0].to_lower()); return
		var n := net_of("jaw_box")
		if n.demand > n.supply: _trip("Breaker tripped at %.0f of %.0f kW. Shed some load and try again." % [n.demand, n.supply]); return
	spin = move_toward(spin, lever * 0.2, dt * (0.055 if lever * 0.2 > spin else 0.12)); _dirty = true
	# The jaws shake themselves apart near three-fifths speed. Go through it, not to it.
	var bad := clampf(1.0 - absf(spin - 0.6) / 0.09, 0.0, 1.0)
	shake = clampf(shake + (bad * 0.26 - 0.10) * dt, 0.0, 1.0)
	if shake >= 1.0: _trip("The jaws are shaking loose. Do not dwell at three-fifths."); return
	if spin >= 0.999:
		steady += dt
		if steady > 4.0: flags["crushing"] = true; _say("Crusher at speed. The Works is awake.", "good"); happened.emit("crushing", spec("crusher").at)


func step(dt: float) -> void:
	time += dt
	if _dirty: _solve()
	for id: String in things:
		var s := spec(id); var t: Dictionary = things[id]
		match s.kind:
			"generator":
				var out := output(id)
				if out > 0.0:
					var n := net_of(id)
					# Fuel goes only as fast as power is drawn. An idle generator sips nothing.
					if n.demand <= n.supply: t.fuel = maxf(0.0, t.fuel - BURN * n.demand * out / n.supply * dt)
					if t.fuel <= 0.0: t.on = false; _dirty = true; _say("%s has run dry." % s.name, "warn"); happened.emit("trip", s.at)
			"tank":
				if t.fuel < TANK_FLOOR: t.fuel = minf(TANK_FLOOR, t.fuel + 0.5 * dt)
			"door":
				if not t.open and t.fitted and t.on and live(id):
					t.work += dt / 2.5
					if t.work >= 1.0: t.open = true; _dirty = true; _say("%s open." % s.name, "good"); happened.emit("door", s.at)
			"cradle":
				if t.fitted and not t.done and working(id):
					t.work += dt / 3.0
					if t.work >= 1.0:
						t.done = true; t.on = false; _dirty = true
						for d in droids:
							if d.kind == s.wakes: d.awake = true; _say("%s awake: %s. %s" % [d.name, WorksMap.KINDS[d.kind].name.to_lower(), WorksMap.KINDS[d.kind].about], "good")
						happened.emit("woke", s.at)
			"relay":
				if t.fitted and not t.done and working(id): t.done = true; _say("%s has joined your link." % WorksMap.SECTIONS[s.section], "alert"); happened.emit("joined", s.at)
	for d in droids:
		if d.awake and d.id != player: _run(d, dt)
	_crush(dt)


## Switch a door's motor on. It then opens as soon as it has power.
func open_door(who: int, id: String) -> bool:
	if spec(id).kind != "door" or not near(who, id) or not things[id].fitted: return false
	things[id].on = true; _dirty = true
	if not live(id): _say("%s has no power." % spec(id).name, "warn")
	return true


# --- purpose -----------------------------------------------------------------

## What is worth doing next, from what has been achieved. Never insists on an order.
func directive() -> Array[String]:
	if flags.has("ending"): return ["The Works is yours", "Keep it running, or look around."]
	if flags.has("crushing"): return ["Look at what it is crushing", "From the gallery rail, crusher hall."]
	if not things.hatch.open: return ["Open the lane hatch", "Run a line from the isotope cell to the hatch: R at one, then R at the other."]
	if not things.grille.done: return ["Follow the droid lane", "The grille at the far end is held by four bolts."]
	if not things.street_box.fitted: return ["Mend the street junction", "It needs a fuse. Strip wreckage, feed the pieces to a bench, and make one."]
	if not lit("street"): return ["Light Main Street", "Fuel the generator cart from the tram, start it, and run a line to the junction."]
	if not things.annex_door.open: return ["Open Annex 4", "Its door needs a motor coil and a sensor."]
	if not things.annex_box.fitted or not net_of("annex_box").supply > 0.0: return ["Power the annex", "Fuse its junction, and bring a line in from the street."]
	if not things.relay.done: return ["Join the annex to your link", "The relay in the passage needs a board."]
	if not droids[1].awake: return ["Wake the hauler", "Workshop. Its cradle needs a cell."]
	if not things.plant.fitted: return ["Restart the plant generator", "Across from the workshop. A coil, a fuse and a pipe, then fuel from the main line."]
	if not things.hall_door.open: return ["Open the crusher hall", "Aft end of Main Street. The door needs a coil and 4 kW."]
	if flags.has("saw_crusher") and not crusher_faults().is_empty(): return ["Bring the crusher back", crusher_faults()[0] + "."]
	if not flags.has("saw_crusher"): return ["Find the crusher's controls", "On the gallery, at the rail."]
	return ["Start the crusher", "It wants 36 kW and the pump wants 10. Shed what you can spare, then bring the lever up."]


func _say(text: String, kind: String) -> void: said.emit(text, kind)


# --- saving ------------------------------------------------------------------

func to_save() -> String:
	var d2: Array = []
	for d in droids: d2.append({"at": [d.at.x, d.at.y, d.at.z], "yaw": d.yaw, "awake": d.awake, "charge": d.charge, "order": d.order})
	var c2: Array = cables.map(func(c: Dictionary) -> Dictionary: return {"a": c.a, "b": c.b, "long": c.long, "path": c.path})
	return JSON.stringify({"works": 2, "time": time, "bag": bag, "items": items, "parts": parts, "cable": cable, "can": can, "things": things, "cables": c2, "scrap": scrap.map(func(s: Dictionary) -> Array: return s.pieces), "droids": d2, "player": player, "flags": flags.keys()})


static func from_save(text: String) -> WorksSim:
	var json := JSON.new()
	if json.parse(text) != OK or not json.data is Dictionary: return null
	var r: Dictionary = json.data; var s := WorksSim.new()
	var num := func(v: Variant) -> bool: return v is float and is_finite(v) and v >= 0.0 and v < 1e7
	var same := func(v: Variant, like: Dictionary) -> bool: return v is Dictionary and v.size() == like.size() and like.keys().all(func(k: String) -> bool: return v.has(k))
	if r.get("works") != 2.0 or not same.call(r.get("items"), s.items) or not same.call(r.get("bag"), s.bag) or not same.call(r.get("parts"), s.parts) or not same.call(r.get("things"), s.things): return null
	if not (r.bag.values() + r.items.values() + r.parts.values() + [r.get("time"), r.get("cable"), r.get("can"), r.get("player")]).all(num): return null
	if not r.get("scrap") is Array or r.scrap.size() != s.scrap.size() or not r.get("droids") is Array or r.droids.size() != s.droids.size() or not r.get("cables") is Array or not r.get("flags") is Array: return null
	for id: String in r.things:
		var t: Variant = r.things[id]
		if not same.call(t, s.things[id]) or not ["fitted", "on", "open", "done"].all(func(k: String) -> bool: return t[k] is bool) or not num.call(t.work) or not num.call(t.fuel): return null
	for c: Variant in r.cables:
		if not c is Dictionary or not s.things.has(c.get("a")) or not s.things.has(c.get("b")) or not num.call(c.get("long")) or not c.get("path") is Array or not s.has_socket(c.a) or not s.has_socket(c.b): return null
		if not c.path.all(func(n: Variant) -> bool: return n is String and WorksMap.NODES.has(n)): return null
	for d: Variant in r.droids:
		if not d is Dictionary or not d.get("at") is Array or d.at.size() != 3 or not d.at.all(func(v: Variant) -> bool: return v is float and is_finite(v)) or not d.get("awake") is bool or not num.call(d.get("charge")) or not ORDERS.has(d.get("order")) or not d.get("yaw") is float: return null
		if WorksMap.section_at(Vector3(d.at[0], d.at[1], d.at[2])) == "": return null
	if int(r.player) >= s.droids.size() or not r.droids[int(r.player)].awake or not range(s.scrap.size()).all(func(k: int) -> bool: return r.scrap[k] is Array and r.scrap[k].size() == s.scrap[k].pieces.size() and r.scrap[k].all(func(v: Variant) -> bool: return v is bool)): return null
	s.time = r.time; s.cable = r.cable; s.can = minf(r.can, CAN); s.player = int(r.player)
	for k: String in s.bag: s.bag[k] = int(r.bag[k])
	for k: String in s.items: s.items[k] = int(r.items[k])
	for k: String in s.parts: s.parts[k] = int(r.parts[k])
	s.things = r.things
	for c: Dictionary in r.cables: var p: Array[String] = []; p.assign(c.path); s.cables.append({"a": c.a, "b": c.b, "long": c.long, "path": p})
	for k in s.scrap.size(): s.scrap[k].pieces = r.scrap[k]; s.scrap[k].left = r.scrap[k].has(true)
	for k in s.droids.size(): var d: Dictionary = r.droids[k]; s.droids[k].merge({"at": Vector3(d.at[0], d.at[1], d.at[2]), "yaw": d.yaw, "awake": d.awake, "charge": minf(d.charge, 100.0), "order": d.order}, true)
	for f: Variant in r.flags: s.flags[str(f)] = true
	if s.flags.has("crushing"): s.spin = 1.0
	return s
