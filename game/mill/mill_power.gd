class_name MillPower
extends RefCounted
## The mill hall's power: who feeds whom, what happens when more is asked than there is, lines
## that run hot, machines that stick, and wheels that carry power by hand. MillSim owns one of
## these and hands itself in; everything here is there to be asked for through MillSim.

## The old gear stretches: asked for this many times what there is, it only slows and dims. Past
## that the ship lets go of the last thing that came on, after a groan, and then of the next.
const STRETCH := 1.5
const GRACE := 4.0
const NEXT := 1.0
## kW a line carries without warming. A tired one is still good for something small.
const SOUND := 12.0
const TIRED := 3.0
const TIRED_MOST := 2
## Seconds to run fully hot, and to cool. What lies beyond a hot line loses this much.
const WARMS := 60.0
const COOLS := 20.0
const DROP := 0.4
const STICKS: Array[String] = ["grinder", "coolant"]
const STUCK_ASKS := 3.0
## Seconds of quiet before the first trouble, counted from when the hall is lit, and between
## one trouble mended and the next. It never counts while something is still wrong.
const FIRST := 240.0
const CALM := 600.0
## A flywheel: kW-seconds in a full one, kW it gives, kW it takes, and only from what is spare.
const WHEEL_HOLDS := 180.0
const WHEEL_GIVES := 8.0
const WHEEL_TAKES := 4.0

## kW along each cable, from its first end to its second.
var flow := {}
## cable -> 0 to 1. Only those that are at all warm.
var heat := {}
var tired := {}
## machine -> 0 to 1, how badly it sticks.
var stuck := {}
## What is switched on, in the order it came on. The last is the first let go.
var order: Array[String] = []
var calm := FIRST
var luck := RandomNumberGenerator.new()
var _nets: Array[Dictionary] = []
var _net := {}
## What is left of full strength at each machine, 0 to 1.
var _full := {}
var _over := 0.0
var _groaning := -1
var _last := ""


func net_of(id: String) -> Dictionary: return _nets[_net[id]]
## Has it been worked out yet who feeds this?
func knows(id: String) -> bool: return _net.has(id)
func full(id: String) -> float: return _full.get(id, 1.0)
func strain(id: String) -> float: return clampf(_over / GRACE, 0.0, 1.0) if _groaning >= 0 and _net[id] == _groaning else 0.0
func _wheel(s: MillSim, n: int) -> bool: return s.items[n].kind == "Gyre" and (s.items[n].where as String).begins_with("dock:")
func _asks_more(s: MillSim, id: String) -> float: return stuck[id] * STUCK_ASKS if stuck.has(id) and s.draws(id) > 0.0 else 0.0
static func _pair(a: String, b: String) -> String: return a + "|" + b if a < b else b + "|" + a


## Everything the ship is suffering from just now: [{"cable": c}] or [{"machine": id}].
func ailing(s: MillSim) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in stuck: out.append({"machine": id})
	for c: int in tired: if s.cables.has(c) and heat.get(c, 0.0) > 0.0: out.append({"cable": c})
	return out


# --- who feeds whom ----------------------------------------------------------------------------

func solve(s: MillSim) -> void:
	var next := {}; var pairs := {}; var wheels := {}
	for id: String in MillMap.MACHINES: next[id] = []
	# The bus is thicker than any cable, so it comes first.
	if s.bus() or s.wheels.carries(s) or s.fire.lit:
		for id in MillMap.BUS:
			if id != "drive" and (id not in MillMap.BELOW or s.on.wheels or s.fire.lit): next.drive.append([id, ""]); next[id].append(["drive", ""])
	for c: int in s.cables:
		var e: Array = s.cables[c].ends; flow[c] = 0.0
		if s.cables[c].kind != "power" or e[0].machine == "" or e[1].machine == "": continue
		var key := _pair(e[0].machine, e[1].machine)
		if pairs.has(key): pairs[key].append(c); continue
		pairs[key] = [c]; next[e[0].machine].append([e[1].machine, key]); next[e[1].machine].append([e[0].machine, key])
	for n: int in s.items:
		if _wheel(s, n): var id: String = (s.items[n].where as String).get_slice(":", 1); wheels[id] = wheels.get(id, []) + [n]
	_nets.clear(); _net.clear(); _full.clear()
	# Start each net from its strongest source, so the current runs outward from there.
	var force := {}
	for id: String in MillMap.MACHINES: force[id] = s.gives(id); for n: int in wheels.get(id, []): force[id] += 0.001 + s.items[n].fuel * 0.001
	var first: Array = MillMap.MACHINES.keys(); first.sort_custom(func(a: String, b: String) -> bool: return force[a] > force[b])
	for root: String in first: if not _net.has(root): _one_net(s, root, next, pairs, wheels)
	s.wheels.up = s.wheels.floats(s)
	for id: String in stuck.keys(): if not s.on[id]: stuck.erase(id); s._say("eased", {"machine": id})
	for id: String in s.on:
		if not s.on[id]: order.erase(id)
		elif id != "printer" and not order.has(id) and s.working(id): order.append(id)


func _one_net(s: MillSim, root: String, next: Dictionary, pairs: Dictionary, wheels: Dictionary) -> void:
	var net := {"supply": 0.0, "demand": 0.0, "members": [root], "own": 0.0, "asked": 0.0, "lean": 0.0, "fill": 0.0, "out": 0.0, "turning": [], "hungry": [], "store": 0.0, "deep": 0.0}
	var from := {root: []}; var mine := _nets.size(); var members: Array = net.members; _net[root] = mine; _nets.append(net); var k := 0
	while k < members.size():
		var id: String = members[k]; k += 1; net.own += s.gives(id); net.asked += s.draws(id); net.demand += s.draws(id) + _asks_more(s, id)
		for n: int in wheels.get(id, []):
			if s.items[n].fuel > 0.0: net.turning.append(n)
			if s.items[n].fuel < 1.0: net.hungry.append(n)
		for n: Array in next[id]:
			if not from.has(n[0]): from[n[0]] = [id, n[1]]; _net[n[0]] = mine; members.append(n[0])
	# A wheel gives only what the sources cannot, and takes only what nothing else wants.
	# The great wheels come before those carried by hand, both ways: a ship that leans leans on them.
	var great := "wheels" in members; var deep := s.wheels.offers(s) if great else 0.0; net.supply = net.own + WHEEL_GIVES * net.turning.size() + deep
	if net.supply <= 0.0: return
	net.lean = clampf(net.demand - net.own, 0.0, net.supply - net.own); net.deep = minf(net.lean, deep); net.lean -= net.deep; net.fill = clampf(net.own - net.demand, 0.0, WHEEL_TAKES * net.hungry.size())
	# What the pilot could still burn is not spare.
	if great: net.store = clampf(net.own - (s.gives("pilot") if "pilot" in members else 0.0) - net.demand - net.fill, 0.0, s.wheels.wants(s))
	net.out = minf(net.demand, net.own) + net.fill + net.store
	var share := minf(1.0, net.supply / net.demand) if net.demand > 0.0 else 1.0; _full[root] = share
	for id: String in members:
		var up: Array = from[id]
		if up.is_empty(): continue
		var warm := 0.0; for c: int in pairs.get(up[1], []): warm += heat.get(c, 0.0) / pairs[up[1]].size()
		_full[id] = _full[up[0]] * (1.0 - DROP * warm)
	var part := {}
	for j in range(members.size() - 1, 0, -1):
		var id: String = members[j]; var up: Array = from[id]; var kw: float = part.get(id, 0.0) + share * (s.draws(id) + _asks_more(s, id))
		if net.own > 0.0: kw -= net.out * s.gives(id) / net.own
		if id == "wheels": kw += net.store - net.deep
		for n: int in wheels.get(id, []):
			if n in net.turning: kw -= net.lean / net.turning.size()
			if n in net.hungry: kw += net.fill / net.hungry.size()
		part[up[0]] = part.get(up[0], 0.0) + kw
		for c: int in pairs.get(up[1], []): flow[c] = kw / pairs[up[1]].size() * (1.0 if s.cables[c].ends[0].machine == up[0] else -1.0)


# --- as time goes by ---------------------------------------------------------------------------

func step(s: MillSim, dt: float) -> void:
	_let_go(s, dt); _turn_wheels(s, dt); _warm(s, dt); _ail(s, dt)


## Too much by half: groan, then let go of one thing. What ails the ship is not counted, so it
## never costs more than a dimmer lamp.
func _let_go(s: MillSim, dt: float) -> void:
	var worst := -1
	for k in _nets.size():
		if _nets[k].supply > 0.0 and _nets[k].asked > _nets[k].supply * STRETCH + 0.01: worst = k; break
	if worst < 0: _over = 0.0; _groaning = -1; return
	if _groaning < 0: s._say("groan", {"machine": _last_on(s, _nets[worst])})
	_groaning = worst; _over += dt
	if _over < GRACE: return
	var net := _nets[worst]; var id := _last_on(s, net); _over = GRACE - NEXT
	# The winch has no switch to put it on again with: what it is let go of is the hook.
	if id == "winch": s.pot.run = 0
	elif id != "": s.on[id] = false
	if id != "": s._say("shed", {"machine": id, "asked": net.asked, "had": net.supply})
	else: _over = 0.0; s._trip(net)
	s._solve()


## What would be let go of next, or "". Never the mill once it is what feeds everything.
func _last_on(s: MillSim, net: Dictionary) -> String:
	for k in range(order.size() - 1, -1, -1):
		var id := order[k]
		if id in net.members and s.draws(id) > 0.0 and not (id == "drive" and s.bus()): return id
	return ""


func _turn_wheels(s: MillSim, dt: float) -> void:
	for net in _nets:
		if net.lean > 0.0:
			for n: int in net.turning:
				s.items[n].fuel = maxf(0.0, s.items[n].fuel - net.lean / net.turning.size() * dt / WHEEL_HOLDS)
				if s.items[n].fuel == 0.0: s._say("still", {"item": n})
		elif net.fill > 0.0:
			for n: int in net.hungry:
				s.items[n].fuel = minf(1.0, s.items[n].fuel + net.fill / net.hungry.size() * dt / WHEEL_HOLDS)
				if s.items[n].fuel == 1.0: s._say("full", {"item": n})


## A line settles at the warmth its load deserves, and stays there. It never burns through.
func _warm(s: MillSim, dt: float) -> void:
	for c: int in s.cables:
		var can := TIRED if tired.has(c) else SOUND; var was: float = heat.get(c, 0.0); var want := clampf((absf(flow.get(c, 0.0)) - can) / can, 0.0, 1.0)
		if s.cables[c].kind != "power" or (was == 0.0 and want < 0.001): continue
		var now := move_toward(was, want, dt / (WARMS if want > was else COOLS)); heat[c] = now
		if now >= 0.4 and was < 0.4: s._say("hot", {"cable": c})
		if now <= 0.0: heat.erase(c); if tired.has(c): s._say("eased", {"cable": c})


## The ship's own troubles. One at a time, never before the hall is lit, and gone for a good
## while once seen to. Nor does one begin while everybody is asleep: there would be no hands to mend it.
func _ail(s: MillSim, dt: float) -> void:
	for id: String in stuck: if s.working(id): stuck[id] = minf(1.0, stuck[id] + dt / WARMS)
	if s.sleep.asleep or not s.flags.has("hall") or not ailing(s).is_empty() or (s.on.drive and not s.flags.has("mill")): return
	calm -= dt
	if calm > 0.0: return
	var could: Array[Dictionary] = []; var worn := tired.size() + s.items.values().filter(func(i: Dictionary) -> bool: return i.kind == "CableCoil" and i.where != "gone" and i.fuel < 0.5).size()
	for id in STICKS: if s.working(id) and id != _last: could.append({"machine": id})
	if worn < TIRED_MOST:
		for c: int in s.cables: if s.cables[c].kind == "power" and s.cables[c].length >= MillMap.CABLE and not tired.has(c) and absf(flow[c]) > TIRED + 0.5: could.append({"cable": c})
	if could.is_empty(): calm = 20.0; _last = ""; return
	var it := could[luck.randi() % could.size()]; calm = CALM * luck.randf_range(1.0, 1.5); _last = it.get("machine", "")
	if it.has("machine"): stuck[it.machine] = 0.0
	else: tired[it.cable] = true
	s._say("ail", it.duplicate())


func forget(c: int) -> void: flow.erase(c); heat.erase(c); tired.erase(c)


# --- saving ------------------------------------------------------------------------------------

func save() -> Dictionary:
	var warm := {}; for c: int in heat: warm[str(c)] = heat[c]
	return {"heat": warm, "tired": tired.keys(), "stuck": stuck, "order": order, "calm": calm}


## Does this part of a save make sense, given the cables in it? Nothing in it is trusted.
static func sound(d: Variant, lines: Dictionary) -> bool:
	if not d is Dictionary or not d.get("heat") is Dictionary or not d.get("stuck") is Dictionary or not d.get("tired") is Array or not d.get("order") is Array or not MillSim._num(d.get("calm")): return false
	for key: Variant in d.heat: if not str(key).is_valid_int() or not _line(int(str(key)), lines) or not MillSim._num(d.heat[key]): return false
	for c: Variant in d.tired: if not MillSim._num(c) or c != floorf(c) or not _line(int(c), lines): return false
	for id: Variant in d.stuck: if not id in STICKS or not MillSim._num(d.stuck[id]): return false
	var seen := {}
	for id: Variant in d.order:
		if not id is String or not MillMap.MACHINES.has(id) or seen.has(id): return false
		seen[id] = true
	return true


static func _line(c: int, lines: Dictionary) -> bool: return lines.has(c) and lines[c].kind == "power"


## Take up what `sound` has passed.
func restore(d: Dictionary) -> void:
	flow = {}; heat = {}; tired = {}; stuck = {}; order = []; _over = 0.0; _groaning = -1; _last = ""; calm = clampf(d.calm, 0.0, CALM * 2.0)
	for key: Variant in d.heat: if d.heat[key] > 0.0: heat[int(str(key))] = clampf(d.heat[key], 0.0, 1.0)
	for c: Variant in d.tired: tired[int(c)] = true
	for id: String in d.stuck: stuck[id] = clampf(d.stuck[id], 0.0, 1.0)
	for id: String in d.order: order.append(id)
