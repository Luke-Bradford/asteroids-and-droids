class_name MillSim
extends RefCounted
## The rules of the mill hall: power, cables, fuel, scrap, parts and what stops the mill.
## Knows nothing of pictures or physics. Things that happen are left in `events` for the game.

const VERSION := 16
## Machines an older game does not know of.
const NEWER: Array[String] = ["bearings", "wheels", "post6", "chill", "lead", "coldline", "tanks", "strike", "suns", "winch", "keep", "lamp", "stall", "heart"]
## Seconds a flask takes to fill at the rack, and to boil dry away from it.
const FILLS := 10.0
const BOILS := 600.0
const TRAY := 4
const PILE := 90
## Litres of water a canister leaves behind it, and what the dish at the pilot's foot will hold. Eighteen megajoules out of a cell
## that makes good a little over half its gas is 0.27 kg of hydrogen, and that is 2.45 kg of water.
const WATERS := 2.45
const DISH := 2.4
const FULL := 18000.0
## How far each line's grip pulls out, and how quickly frost follows it.
const PULLS := 4.0
const FROSTS := 0.7
## Between which heights the frost on each window is scratched, out of ten.
const MARKS: Array = [Vector2(4.9, 6.3), Vector2(2.4, 3.5)]

var items: Dictionary = {}
var cables: Dictionary = {}
var store := {"metal": 0, "copper": 0, "chips": 0, "resin": 0}
## Switches: true is on.
var on := {}
var fitted := {}
var flags := {}
var tripped := false
## How far out the grip of each cold line stands: the near end of the drum, the far end, and one that has split.
var valves: Array[float] = [1.0, 4.0, 3.0]
## How high the frost stands on each window.
var frost: Array[float] = [0.0, 0.0]
## Water in the dish at the pilot's foot, litres.
var dish := 0.0
## Seconds the cutter has been on each thing so far.
var torn := {}
var spin := 0.0
var open := 0.0
var printing := ""
var print_left := 0.0
## Seconds of cutting done on each piece of each wreck.
var cuts := {}
## Whose body the rules speak of just now: 0 the droid whose ship this is, 1 a mate come aboard. What follows is of that one.
var acting := 0
var bodies: Array[Dictionary] = [_new_body(), _new_body()]
var me: Dictionary:
	get: return bodies[acting].me
	set(to): bodies[acting].me = to
var hauler := {"at": MillMap.H4_AT, "yaw": MillMap.H4_YAW}
## How far the port in the hull has rolled back.
var port := 0.0
## What is worn, of MillMap.WORN.
var worn: Array[String]:
	get: return bodies[acting].worn
	set(to): bodies[acting].worn = to
## How warm it is.
var chill: MillChill:
	get: return bodies[acting].chill
## Ore broken out and not yet enough for a lump, in cubic metres, as MillGround.ORES counts kinds.
var dug: Array[float] = [0.0, 0.0, 0.0, 0.0]
## Where the ship lies among the rocks, and what has been cut out of each, by number, as the rock itself writes it down.
var belt := MillBelt.new()
var rocks := {}
## The body you are in, and whether it still has its cutter.
var shape: String:
	get: return bodies[acting].shape
	set(to): bodies[acting].shape = to
var armed: bool:
	get: return bodies[acting].armed
	set(to): bodies[acting].armed = to
## How far the hoist has wound in, metres, and how long it has pulled at what will not come.
var raised := 0.0
var jammed := false
const ALIVE := "Something is alive under the wreck"
const LIES := "Nothing may lie on it."
var _pulling := 0.0
## Where the torch is on a length of steel, and how long it has been there: [thing, part, x, seconds].
var _saw: Array:
	get: return bodies[acting].saw
	set(to): bodies[acting].saw = to
var time := 0.0
var events: Array[Dictionary] = []
var power := MillPower.new()
var intake := MillIntake.new()
var sleds := MillSleds.new()
var lock := MillLock.new()
var tender := MillTender.new()
var reel := MillReel.new()
var story := MillStory.new()
var picks := MillPick.new()
var sleep := MillSleep.new()
var wheels := MillWheels.new()
var fire := MillFire.new()
var turn := MillTurn.new()
var pot := MillPot.new()
var voyage := MillVoyage.new()
var home := MillHome.new()
var heart := MillHeart.new()
var kettle := MillKettle.new()
var parasol := MillParasol.new()
var forty := MillForty.new()
var sleeve := MillSleeve.new()
var gate := MillGate.new()
## Which way the thing went that took something, and when: its wet feet tell (mill/mill_trail.gd).
var wet := MillTrail.none()
var garden := MillGarden.new()
## Where the droids that somebody walks about in are, for whatever has to go round them. Not saved.
var about: Array[Vector3] = []
## kW along each cable, from its first end to its second.
var flow: Dictionary:
	get: return power.flow
var _cell_rest := 0.0
var _next := 1
var _next_cable := 0
var _unwell := 0.0


static func new_game(gyre := MillMap.GYRE_READY, deals := 0) -> MillSim: var s := MillSim.new(); s.start(gyre, deals); return s


## `deals` is what is different from one game to the next.
func start(gyre := MillMap.GYRE_READY, deals := 0) -> void:
	for id: String in MillMap.MACHINES: on[id] = id in ["balcony", "commons", "dray", "lamp", "stall"] or id in MillMap.UNSWITCHED
	var c := new_cable("power", 9.0); cables[c].ends[0] = {"machine": "cell", "port": 0, "at": MillMap.port("cell", 0).origin}; cables[c].ends[1].at = Vector3(-8.6, 8.05, 3.4)
	for k in 3:
		var p := new_cable("phase", 7.0); cables[p].phase = k; cables[p].ends[0] = {"machine": "phases", "port": k, "at": MillMap.port("phases", k).origin}; cables[p].ends[1].at = Vector3(7.4 + k * 0.7, 0.05, 40.4 - k * 0.5)
	# Whoever was here last had got one of them in, and in the wrong place.
	plug(1, 1, "ring", 1)
	for l: Array in MillMap.LYING: add(l[0], l[1], l[2])
	for w: String in MillMap.WRECKS: cuts[w] = []; for k in MillMap.CAR.size(): cuts[w].append(0.0)
	add_steel(MillMap.wreck(), Vector3.ZERO); add("Husk", MillMap.HUSK_AT, 40.0)
	for l: Array in MillMap.LENGTHS: add_steel(MillSteel.whole([MillSteel.part(l[0], l[1])]), l[2], Quaternion(Vector3.UP, deg_to_rad(l[3])))
	var f := add("Flask", MillMap.place("coolant", MillMap.FLASK_AT)); items[f].where = "rack"; items[f].fuel = 0.0; for at in MillMap.LOADED: add("Bars", at, 90.0)
	for k: Array in MillMap.KEPT: var n := add(k[0], Vector3(0, 0, 108.0) + Commons.COUNTER + Basis(Vector3.UP, -PI / 2) * (k[1] as Vector3)); items[n].turn = Quaternion(Vector3.UP, -PI / 2 + deg_to_rad(k[2])) * (Quaternion.IDENTITY if k[0] == "Grip" else Quaternion(Vector3.RIGHT, -PI / 2))
	for l: Array in MillTender.ABOARD: add(l[0], MillTender.AT + l[1], l[2])
	var plant := add(MillTender.PLANT, MillMap.MACHINES.dray.at + MillTender.STANDS); items[plant].where = MillTender.seat("dray")
	if gyre: flags.gyre = true; items[add("Gyre", MillMap.GYRE_AT)].fuel = MillMap.GYRE_LEFT
	picks.deals = deals; picks.lay(self); _stock(); _left_there(); events.clear(); _solve()


## What lies at Long Tom: a coil by the winch, and up in the homes a lamp on its line, and what hangs over the last hooks.
func _stock() -> void:
	add("CableCoil", MillTurn.STILL + MillHome.COIL, 30.0); var c := new_cable("power", MillMap.CABLE); plug(c, 0, "keep", 0); plug(c, 1, "lamp", 0); on.lamp = true; on.stall = true
	var b := add(MillHome.BOARD, MillTurn.HEAD + Vector3(0, MillHome.DECK, 0) + MillHome.HANGS); items[b].where = MillHome.HUNG; items[b].turn = Quaternion(Vector3.UP, -PI * 0.5)


## What was strapped up by the Kettle's hold for whoever came next.
func _left_there() -> void: var n := add(MillGarden.SEED, MillKettle.AT + MillGarden.LEFT); items[n].where = MillGarden.KEPT; items[n].turn = Quaternion(Vector3.UP, PI * 0.5)


func _say(what: String, more := {}) -> void: more.what = what; more.by = acting; events.append(more)
static func _new_body() -> Dictionary: var none: Array[String] = []; return {"shape": "walker", "armed": true, "worn": none, "me": {"at": Vector3(-9.8, 8, 4.0), "yaw": PI - 0.05, "pitch": -0.07}, "saw": [-1, 0, 0.0, 0.0], "chill": MillChill.new()}


# --- things ------------------------------------------------------------------------------------

func add(kind: String, at: Vector3, yaw := 0.0) -> int:
	var n := _next; _next += 1; items[n] = {"kind": kind, "where": "world", "at": at, "turn": Quaternion(Vector3.UP, deg_to_rad(yaw)), "fuel": 1.0}; return n


## A steel, set about its own middle wherever that is. `at` and `turn` are of the space it was drawn in.
func add_steel(s: Dictionary, at: Vector3, turn := Quaternion.IDENTITY) -> int:
	var by := MillSteel.centre(s); var n := add("Steel", at + turn * by); items[n].turn = turn; items[n].steel = s; return n


## The tangle on top of H-4, while it is in one piece: whatever the hoist's chain is part of, or the biggest.
func wreck() -> int:
	var best := -1
	for n: int in items: if items[n].has("steel") and items[n].where == "world" and not MillPick.out(items[n].at) and (best < 0 or weight(n) > weight(best)): best = n
	return best


func weight(n: int) -> float: return MillSteel.weigh(items[n].steel) if items[n].has("steel") else sleeve.weighs(sleeve.which(n)) if sleeve.which(n) >= 0 else MillMap.ITEMS[items[n].kind][1]
func gets(n: int) -> Dictionary: return {"metal": maxi(1, roundi(weight(n) / 12.0))} if items[n].has("steel") else MillMap.ITEMS[items[n].kind][3]
func called(n: int) -> String: return MillSteel.NAMES[items[n].steel.parts[0].p] if items[n].has("steel") else MillMap.ITEMS[items[n].kind][0]
func lifts() -> float: return MillMap.SHAPES[shape].lifts


## The torch on a length of steel, at a place in the steel's own space. It goes through where it is held
## steady, so it can be cut anywhere. What was made of it, or nothing yet.
func saw(n: int, at: Vector3, dt: float) -> Array[int]:
	var made: Array[int] = []; if not mark(n, at, dt): return made
	var s: Dictionary = items[n].steel; var k: int = _saw[1]; var x: float = _saw[2]; var p: Dictionary = s.parts[k]; var turn: Quaternion = items[n].turn; var here: Vector3 = items[n].at + turn * (p.at + p.turn * Vector3(x, 0, 0)); var went: bool = p.full; _saw = [-1, 0, 0.0, 0.0]
	# One hole empties the whole run of pipe, and one short kills the whole lead.
	if went: for q: Dictionary in s.parts: if q.p == p.p: q.full = false
	items[n].where = "gone"; var tore := false
	for m in MillSteel.cut(s, k, x):
		# The last stub of a thing does not stay standing on its weld, in the air or on one corner: it comes away with the cut.
		if MillSteel.weigh(m.steel) < MillSteel.STUB and m.steel.pins.all(func(q: Dictionary) -> bool: return q.to == "hull"): m.steel.pins.clear()
		var i := add("Steel", items[n].at + turn * m.shift); items[i].turn = turn; items[i].steel = m.steel; made.append(i)
		for q: Dictionary in m.steel.parts: if m.tore and q.p == "lead": tore = tore or q.full; q.full = false
	_say("sawn", {"item": n, "made": made, "at": here}); _spring(n, made)
	if went and p.p == "pipe": _say("burst", {"at": here, "way": turn * (p.turn as Quaternion) * Vector3.RIGHT})
	if (tore or went and p.p == "lead") and working("hall"): on_bang(here)
	return made


## Whatever a boat is held to its rock by was holding it down. The last of it cut, the boat goes.
func _spring(n: int, made: Array[int]) -> void:
	var was: Array = items[n].steel.pins; if was.is_empty() or not adrift(n): return
	for i in made:
		if not (items[i].steel.pins as Array).is_empty() or weight(i) < 300.0: continue
		var feet := Vector3.ZERO; for p: Dictionary in was: feet += p.at / was.size()
		_say("sprung", {"item": i, "way": ((items[i].at as Vector3) - ((items[n].at as Vector3) + (items[n].turn as Quaternion) * feet)).normalized()})


## The torch held there a moment longer. True once it is through.
func mark(n: int, at: Vector3, dt: float) -> bool:
	if items[n].where != "world" or not items[n].has("steel"): return false
	var on := MillSteel.nearest(items[n].steel, at); if _saw[0] != n or _saw[1] != on[0] or absf(_saw[2] - on[1]) > 0.09: _saw = [n, on[0], on[1], 0.0]
	_saw[3] += dt; return _saw[3] >= MillSteel.takes(items[n].steel, on[0])


## How far through the steel the torch is, 0 to 1.
func sawn() -> float: return clampf(_saw[3] / MillSteel.takes(items[_saw[0]].steel, _saw[1]), 0.0, 1.0) if _saw[0] >= 0 and items[_saw[0]].where == "world" else 0.0
func rest_saw() -> void: _saw = [-1, 0, 0.0, 0.0]
func on_bang(at: Vector3) -> void: on.hall = false; _say("bang", {"at": at}); _solve()


## Fix a length to whatever it touches: the ship itself, or other steel. The one thing it is now, or -1.
func fix(n: int, at: Transform3D, where: Vector3, face: Vector3, other := -1) -> int:
	if items[n].where != "world" or not items[n].has("steel"): return -1
	var t := Transform3D(Basis(at.basis.get_rotation_quaternion()), at.origin); items[n].at = t.origin; items[n].turn = t.basis.get_rotation_quaternion()
	if other < 0:
		var into := t.affine_inverse(); var pins := MillSteel.weld(where, face); for p: Dictionary in pins: p.at = into * p.at
		if not takes_weld(n, [[where, face, -1]]) or not MillSteel.can_be_kept(MillSteel.whole(items[n].steel.parts, [], pins)): return -1
		items[n].steel.pins.append_array(pins)
		_say("fixed", {"item": n, "at": where}); return n
	if other == n or not items[other].has("steel") or items[other].where != "world": return -1
	var one := MillSteel.together(items[other].steel, Transform3D(Basis(items[other].turn as Quaternion), items[other].at), items[n].steel, t, where); if not MillSteel.can_be_kept(one.steel): return -1
	items[n].where = "gone"; items[other].where = "gone"
	var made := add("Steel", one.shift); items[made].steel = one.steel; _say("joined", {"item": made, "from": [n, other], "at": where}); return made


## Would a steel welded to all of these still be small enough to be kept? Each is a place, the way it faces, and the other steel or -1 for the ship.
func takes_weld(n: int, spots: Array) -> bool:
	var all := [n]; var pins := 0
	for f: Array in spots:
		if f[2] < 0: pins += 3
		elif items.has(f[2]) and items[f[2]].has("steel") and not f[2] in all: all.append(f[2])
	var parts := 0; var joins := all.size() - 1
	for i: int in all: parts += items[i].steel.parts.size(); joins += items[i].steel.joins.size(); pins += items[i].steel.pins.size()
	return MillSteel.fits(parts, joins, pins)


## A pin has given way.
func give(n: int, k: int) -> void:
	var s: Dictionary = items[n].steel; if k < 0 or k >= s.pins.size(): return
	var p: Dictionary = s.pins[k]; (s.pins as Array).remove_at(k); _say("gave", {"item": n, "at": items[n].at + (items[n].turn as Quaternion) * p.at})


# --- the rock -----------------------------------------------------------------------------------

## So much ore to a lump, and so many lumps lying about at once.
const LUMP := 0.32
const LUMPS := 40
const WEARS := 2
## How big a bite each tool takes, metres across the half, and how long it takes over one.
const CHIP := {"wide": 0.52, "every": 0.34}
const BORE := {"wide": 0.78, "every": 0.26}


func wears(kind: String) -> bool: return kind in worn
## A coat goes over everything. The rest go on the arms.
static func _on_arms(kinds: Array) -> int: return kinds.size() - kinds.count(MillMap.COAT)


## Put on something found.
func wear(n: int) -> String:
	var kind: String = items[n].kind
	if kind not in MillMap.WORN or items[n].where == "gone": return "That is no part of a droid."
	if wears(kind): return "One is enough."
	if kind != MillMap.COAT and _on_arms(worn) >= WEARS: return "Nowhere left to put it."
	items[n].where = "gone"; worn.append(kind); _say("wore", {"item": n, "kind": kind}); return ""


func shed(kind: String, at: Vector3) -> int:
	if not wears(kind): return -1
	worn.erase(kind); return add(kind, at)


## What there is to dig with: nothing at all, a cutter to chip with, or a drill.
func bite() -> Dictionary: return BORE if shape == "walker" and wears("PartDrill") else (CHIP if armed else {})


## Rock broken out, cubic metres of each kind. What lumps of ore that makes.
func dig(got: Array, at: Vector3) -> Array[int]:
	var made: Array[int] = []; var lying := items.values().filter(func(i: Dictionary) -> bool: return i.where == "world" and (i.kind as String).begins_with("Ore")).size()
	for k in range(1, 4):
		if is_finite(got[k]) and got[k] > 0.0: dug[k] += got[k]
		while dug[k] >= LUMP and lying < LUMPS: dug[k] -= LUMP; lying += 1; made.append(add(MillGround.ORES[k], at, randf() * 360.0))
	if not made.is_empty(): flags.ore = true; _say("ore", {"made": made, "at": at})
	return made


## Somebody has hold of one of the cabin's doors: shut if it is open, open if it is shut. Or of the lamp over its log, which with no current can
## be switched on, but not be seen to be.
func cab(k: int) -> String:
	if k < 0 or k >= MillCabin.HELD.size(): return "There is no such door."
	var f := MillCabin.HELD[k]; if flags.has(f) and (f != MillCabin.LAMP or live("hall")): flags.erase(f)
	else: flags[f] = true
	return ""


# --- bodies -------------------------------------------------------------------------------------

func shapes() -> Array[String]:
	var out: Array[String] = ["walker"]
	if flags.has("climber"): out.append("climber")
	return out


## Be made again in another shape, where the ship makes things.
func become(what: String) -> String:
	if what not in shapes(): return "The ship does not know that shape."
	if what == shape: return "That is what you are."
	if not live("printer"): return "The printer has no power."
	if printing != "" or in_place("tray_out") >= 0: return "It is busy."
	shape = what; _say("became", {"shape": what}); return ""


## Lose the cutter, and get it back or another like it.
func disarm(at: Vector3) -> int: armed = false; var n := add("PartArm", at); _say("disarmed", {"item": n}); return n
func rearm(n: int) -> bool:
	if armed or items[n].kind != "PartArm" or items[n].where == "gone": return false
	armed = true; items[n].where = "gone"; _say("rearmed", {"item": n}); return true


func in_place(where: String) -> int:
	for n: int in items:
		if items[n].where == where: return n
	return -1


## A place on the back: each body has its own.
func pocket(k: int) -> String: return "tray%d" % (acting * TRAY + k)


func tray() -> Array[int]:
	var out: Array[int] = []
	for k in TRAY:
		var n := in_place(pocket(k)); if n >= 0: out.append(n)
	return out


## Turn a lamp off, or on.
func light(n: int) -> String:
	if items[n].kind != MillLamps.KIND or items[n].where not in ["world", "tray_out"]: return "There is no switch on it."
	items[n].fuel = MillLamps.OUT if MillLamps.burns(self, n) else MillLamps.LIT; _say("lit", {"item": n}); return ""


func stow(n: int) -> String:
	if not MillMap.ITEMS[items[n].kind][2]: return "Too big for the tray."
	for k in TRAY:
		if in_place(pocket(k)) < 0: items[n].where = pocket(k); _say("stow", {"item": n}); return ""
	return "The tray is full."


## Take a thing out of the tray, a cradle or the printer, into the hand.
func take(n: int) -> String:
	if items[n].where == "gone": return "Gone."
	if items[n].has("steel") and not (items[n].steel.pins as Array).is_empty(): return _held_by(n)
	if weight(n) > lifts() and not adrift(n): return BEYOND if weight(n) <= MillMap.LIFTS else "Too heavy whole. Cut it up."
	var was: String = items[n].where; items[n].where = "world"
	if was.begins_with("dock:"): _say("undock", {"machine": was.get_slice(":", 1), "item": n}); _solve()
	return ""


## Stand a flywheel in a socket. It gives what is short there, and fills on what is spare.
func dock(n: int, id: String, port: int) -> String:
	if items[n].kind != "Gyre": return "That does not go in a socket."
	if items[n].where != "world": return "Take it in hand first."
	if not MillMap.MACHINES.has(id): return "It does not fit there."
	if port < 0 or port >= MillMap.ports(id): return "No such socket."
	if not in_port(id, port).is_empty() or docked(id, port) >= 0: return "That socket is taken."
	items[n].where = "dock:%s:%d" % [id, port]; items[n].at = MillMap.port(id, port).origin; _say("dock", {"machine": id, "item": n}); _solve(); return ""


## The flywheel standing in this socket, or -1.
func docked(id: String, port: int) -> int: return in_place("dock:%s:%d" % [id, port])


func fuel_in(k: int) -> int: return in_place("pilot%d" % k)


## Put a part where it belongs.
func fit(id: String, n: int) -> String:
	var kind: String = items[n].kind
	if items[n].where == "gone": return "Gone."
	if id in MillTender.SEATS:
		if kind != MillTender.PLANT: return "It was made for one thing, and that is not it."
		if items[n].where != "world" or in_place(MillTender.seat(id)) >= 0: return "There is one standing there."
		items[n].where = MillTender.seat(id); items[n].at = MillMap.place(id, MillTender.STANDS); if id == "cradle": flags.ticker = true
		_say("fit", {"machine": id}); _solve(); return ""
	if id == "pilot":
		if kind == "OreIce":
			for k in 2:
				var c := fuel_in(k); if c >= 0 and items[c].fuel <= 0.75: items[c].fuel = minf(1.0, items[c].fuel + 0.5); items[n].where = "gone"; _say("melt", {"machine": id}); return ""
			return "What burns in it needs a canister with room."
		if kind != "Canister": return "It takes canisters."
		for k in 2:
			if fuel_in(k) < 0: items[n].where = "pilot%d" % k; _say("fit", {"machine": id}); return ""
		return "Both mouths are full."
	if id == "coolant" and kind == "Flask":
		if in_place("rack") >= 0: return "There is one standing there."
		items[n].where = "rack"; _say("fit", {"machine": id}); return ""
	var needs: String = MillMap.MACHINES.get(id, {}).get("part", "")
	if needs == "" or fitted.get(id, false): return "Nothing to fit here."
	if kind != needs: return "It needs a %s." % (MillMap.ITEMS[needs][0] as String).to_lower()
	items[n].where = "gone"; fitted[id] = true; _say("fit", {"machine": id}); return ""


func lacks(id: String) -> String:
	var p: String = MillMap.MACHINES.get(id, {}).get("part", ""); return "" if p == "" or fitted.get(id, false) else p


func owned(kind: String) -> int: return items.values().filter(func(i: Dictionary) -> bool: return i.kind == kind and i.where != "gone" and not (i.where as String).begins_with("pilot")).size()


## Why the cutter should leave this alone, or "".
func uncuttable(n: int) -> String:
	var kind: String = items[n].kind
	if kind == "Canister": return "Hydride, under pressure. Not with a torch."
	if kind == "Bars": return "That is as good as metal gets. The ship would take it whole."
	if kind == "Husk" or MillMap.LEARNS.has(kind) and not flags.has(MillMap.LEARNS[kind]): return "The ship could learn from that, whole."
	if kind == "Steel": return ""
	if kind in MillGarden.SORTS: return "Somebody could eat that."
	if kind == MillFloe.BLOCK: return "Ice, and in nobody's way."
	if kind == MillGarden.SEED: return "Not that. Not after they left it."
	return "" if kind.begins_with("Junk") or kind.begins_with("Ore") or kind.begins_with("Sled") or kind == "Rubble" or MillMap.INTO.has(kind) else "That still works."


## The cutter on something lying about. True once it has come apart: into other things, or into
## half of what the grinder would have had from it.
## How long the cutter is at a thing before it gives way, in seconds.
func takes(n: int) -> float: return 0.6 + minf(MillMap.ITEMS[items[n].kind][1], 120.0) / 40.0
func apart(n: int, dt: float) -> bool:
	if not (items[n].where == "world" or (items[n].where as String).begins_with("grate:")) or uncuttable(n) != "" or items[n].has("steel"): return false
	torn[n] = torn.get(n, 0.0) + dt; var kind: String = items[n].kind; var what: Array = MillMap.ITEMS[kind]
	if torn[n] < takes(n): return false
	torn.erase(n); items[n].where = "gone"; var got := {}; var made: Array[int] = []
	if MillMap.INTO.has(kind):
		for k: int in MillMap.INTO[kind].size():
			var e: Variant = MillMap.INTO[kind][k]; made.append(add(e[n % (e as Array).size()] if e is Array else e, (items[n].at as Vector3) + Vector3((k - 1) * 0.35, 0.35 + k * 0.4, 0.1 * k), k * 70.0))
	else:
		var left := maxi(1, floori(what[3].values().reduce(func(a: int, b: int) -> int: return a + b, 0) * 0.5))
		for m: String in what[3]:
			var g := mini(left, ceili(what[3][m] * 0.5)); left -= g; if g > 0: got[m] = g; store[m] += g
	_say("apart", {"item": n, "got": got, "made": made}); return true


## Where a length is still held, for whoever has hold of some other part of it: it may be welded ten metres off.
func _held_by(n: int) -> String:
	var mid: Vector3 = items[n].at; var far := 0.0; var at := Vector3.ZERO; var turn: Quaternion = items[n].turn
	for p: Dictionary in items[n].steel.pins:
		if p.to == "winch": return "It hangs on the crane."
		var w := mid + turn * (p.at as Vector3); if w.distance_to(mid) >= far: far = w.distance_to(mid); at = w
	return "It is fixed." if far < 1.0 else "It is still held, up at its top." if at.y > mid.y + 1.0 else "It is still held, down at its foot." if at.y < mid.y - 1.0 else "It is still held, at one end."


## Too heavy to lift, light enough to drag. Why not, or "".
func haul(n: int) -> String:
	var from: String = items[n].where; if from != "world" and not from.begins_with("seat:"): return "It is not lying loose."
	if items[n].has("steel") and not (items[n].steel.pins as Array).is_empty(): return _held_by(n)
	if not MillMap.SHAPES[shape].drags and not adrift(n): return BEYOND
	if not heavy(n): return "That can be carried."
	if from != "world": items[n].where = "world"; _say("drawn", {"item": n, "machine": from.trim_prefix("seat:")}); _solve()
	return ""


## Why this body neither lifts nor drags it, or "".
const BEYOND := "Too heavy for this body."
func beyond(n: int) -> String: return "" if adrift(n) or (MillMap.SHAPES[shape].drags if heavy(n) else weight(n) <= lifts()) else BEYOND


func pick() -> String: return garden.pick(self)
func sow(n: int) -> String: return garden.sow(self, n)
func heavy(n: int) -> bool: return weight(n) > MillMap.LIFTS
## It is somewhere that nothing falls, and anybody can move it.
func adrift(n: int) -> bool: return tender.adrift(self, items[n].at)


## Into the rotors of one of the reclaim bays. False if they are still.
func grind(n: int, bay := "grinder") -> bool:
	if items[n].where == "gone" or bay not in MillMap.BAYS or not working(bay) or items[n].kind in MillMap.WHOLE: return false
	items[n].where = "gone"; var got := gets(n)
	if items[n].kind == "Husk" and not flags.has("climber"): flags.climber = true; _say("learned", {"kind": "Husk"})
	var was: String = MillMap.LEARNS.get(items[n].kind, ""); if was != "" and not flags.has(was): flags[was] = true; _say("learned", {"kind": items[n].kind})
	for m: String in got: store[m] += got[m]
	if items[n].kind == MillMap.BOOT: flags.boot = true
	if items[n].kind == MillCabin.BOOT: flags.boot2 = true
	flags.ground = true; _say("ground", {"item": n, "got": got}); return true


## Recipes, with those that something is waiting for first. It learns the flywheel from the first
## one found.
func wanted() -> Array[String]:
	var first: Array[String] = []; var rest: Array[String] = []
	for r: String in MillMap.RECIPES: if knows(r): (first if needed(r) != "" else rest).append(r)
	first.append_array(rest); return first


func knows(kind: String) -> bool: return MillMap.RECIPES.has(kind) and (not MillMap.LEARNS.has(kind) or flags.has(MillMap.LEARNS[kind])) and (kind != "Gyre" or flags.has("gyre")) and (kind not in ["PartLead", "PartPipe"] or flags.has("gallery")) and (kind != MillMap.COAT or voyage.knows(self, MillVoyage.OUTER))


## The machine that is waiting for this part, or "".
func needed(kind: String) -> String:
	for id: String in ["hall", "coolant", "drive"] + (["lead", "coldline"] if flags.has("gallery") else []):
		if lacks(id) == kind: return id
	if kind == "PartArm" and not armed: return "you"
	return ""


func affords(kind: String) -> bool:
	var cost: Dictionary = MillMap.RECIPES[kind][0]; return cost.keys().all(func(m: String) -> bool: return store[m] >= cost[m])


func cast(shape: String) -> String: return heart.cast(self, shape) if MillHeart.CASTS.has(shape) else "It has no mould for that."


## What there is too little of for one of these, and what it comes of; or "".
func lacking(kind: String) -> String:
	for m: String in MillMap.RECIPES[kind][0]: if store[m] < MillMap.RECIPES[kind][0][m]: return "Too little %s. It comes of %s." % [m, MillMap.COMES_OF[m]]
	return ""


func make(kind: String) -> String:
	if not knows(kind): return "It has no pattern for that."
	if printing != "": return "It is still making the last one."
	if in_place("tray_out") >= 0: return "Take the last one out first."
	if not affords(kind): return lacking(kind)
	if not live("printer"): return "The printer has no power."
	for m: String in MillMap.RECIPES[kind][0]: store[m] -= MillMap.RECIPES[kind][0][m]
	printing = kind; print_left = MillMap.RECIPES[kind][1]; _say("print"); return ""


## Cut at one piece of a wreck. True when it comes away.
func cut(wreck: String, piece: int, dt: float) -> bool:
	var need: float = MillMap.CAR[piece][2]
	if cuts[wreck][piece] >= need: return false
	cuts[wreck][piece] += dt
	if cuts[wreck][piece] < need: return false
	_say("cut", {"wreck": wreck, "piece": piece}); if MillMap.CLAMPS.has(piece): cuts[wreck][MillMap.CLAMPS[piece]] = MillMap.CAR[MillMap.CLAMPS[piece]][2]
	if clear(wreck): _say("clear", {"wreck": wreck})
	return true


func attached(wreck: String, piece: int) -> bool: return cuts[wreck][piece] < MillMap.CAR[piece][2]
## Is it out of the way, in pieces or moved?
func clear(wreck: String) -> bool: return range(MillMap.CAR.size()).all(func(k: int) -> bool: return not attached(wreck, k)) or (wreck == MillSleds.RUNS and not sleds.by_door())


## Fill a sled from the flask.
func pour(wreck: String, n: int) -> String:
	if items[n].kind != "Flask": return "It wants cold, not that."
	if not MillSleds.whole(self, wreck): return "It has been cut. It would run straight out."
	if items[n].fuel < 0.05: return "The flask is empty."
	if sleds.cold[wreck] > 0.9: return "It is as cold as it gets."
	sleds.cold[wreck] = minf(1.0, sleds.cold[wreck] + items[n].fuel); items[n].fuel = 0.0; _say("chilled", {"wreck": wreck}); return ""


# --- cables ------------------------------------------------------------------------------------

func new_cable(kind: String, length: float) -> int:
	var n := _next_cable; _next_cable += 1; cables[n] = {"kind": kind, "length": length, "phase": -1, "ends": [{"machine": "", "port": 0, "at": Vector3.ZERO}, {"machine": "", "port": 0, "at": Vector3.ZERO}]}; return n


## Whose plug is in this port: [cable, end], or [].
func in_port(id: String, port: int) -> Array:
	for c: int in cables:
		for e in 2:
			if cables[c].ends[e].machine == id and cables[c].ends[e].port == port: return [c, e]
	return []


func free_port(id: String) -> int:
	for k in MillMap.ports(id):
		if in_port(id, k).is_empty() and docked(id, k) < 0: return k
	return 99


func plug(c: int, end: int, id: String, port: int) -> String:
	var lead: bool = cables[c].kind == "phase"
	if id not in ["ring", "phases"] and not MillMap.MACHINES.has(id): return "Nothing there."
	if lead != (id in ["ring", "phases"]): return "That is a phase lead. It runs between the drive and the ring." if lead else "The ring takes phase leads, not power cable."
	if port < 0 or port >= MillMap.ports(id): return "No such socket."
	if not in_port(id, port).is_empty() or docked(id, port) >= 0: return "That socket is taken."
	if cables[c].ends[1 - end].machine == id: return "The other end is already in there."
	cables[c].ends[end] = {"machine": id, "port": port, "at": MillMap.port(id, port).origin}; _say("plug", {"machine": id, "cable": c}); _solve(); return ""


func unplug(c: int, end: int) -> void:
	if cables[c].ends[end].machine == "": return
	_say("unplug", {"machine": cables[c].ends[end].machine, "cable": c}); cables[c].ends[end].machine = ""; _solve()


func uncoil(n: int) -> int:
	if items[n].kind != "CableCoil": return -1
	items[n].where = "gone"; var c := new_cable("power", MillMap.CABLE)
	for e in 2: cables[c].ends[e].at = items[n].at
	# A coil remembers if the line was a tired one.
	if items[n].fuel < 0.5: power.tired[c] = true
	return c


func can_coil(c: int) -> bool: var k: Dictionary = cables[c]; return k.kind == "power" and k.length >= MillMap.CABLE and k.ends[0].machine == "" and k.ends[1].machine == ""
## Wind a loose cable up again. The new coil, or -1 if it cannot be.
func coil(c: int) -> int:
	var k: Dictionary = cables[c]; if not can_coil(c): return -1
	var n := add("CableCoil", k.ends[1].at); items[n].fuel = 0.0 if power.tired.has(c) else 1.0; cables.erase(c); power.forget(c); return n


## 1 when the leads run the ring forward, -1 backward, 0 when any is loose.
func phase() -> int:
	var order: Array[int] = []
	for p in 3:
		var e: Dictionary = cables[p + 1].ends[1]
		if e.machine != "ring" or cables[p + 1].ends[0].machine != "phases": return 0
		order.append((e.port as int) - (cables[p + 1].ends[0].port as int))
	# Every lead shifted by the same amount is only a late start. Two crossed is a reversal.
	return 1 if posmod(order[0], 3) == posmod(order[1], 3) and posmod(order[1], 3) == posmod(order[2], 3) else -1


# --- power ------------------------------------------------------------------------------------

func gives(id: String) -> float:
	match id:
		"cell": return 0.0 if _cell_rest > 0.0 else 2.0
		"pilot":
			if not on.pilot or tripped: return 0.0
			var kw := 0.0
			for k in 2:
				var n := fuel_in(k)
				if n >= 0: kw += 12.0 if items[n].fuel > 0.0 else 6.0
			return kw
		"drive": return MillMap.BUS_GIVES if bus() else 0.0
		"strike": return MillFire.GIVES if fire.lit else 0.0
		"suns": return MillPot.cells(turn.angle)
		"keep": return MillHome.GIVES
		"dray", "cradle": return MillTender.GIVES if in_place(MillTender.seat(id)) >= 0 else 0.0
	return 0.0


## The mill is turning and feeding the hall's own bus.
func bus() -> bool: return flags.has("mill") and on.drive and spin > 0.5


func draws(id: String) -> float:
	var kw: float = MillMap.MACHINES[id].get("draws", 0.0)
	if id == "printer": return kw if printing != "" else 0.0
	if id == "winch": return pot.draws()
	if id == MillHeart.ID: return heart.draws(self)
	if id == "commons": kw += garden.lamps()
	return kw if on[id] and lacks(id) == "" else 0.0


func _solve() -> void: power.solve(self)


## What hangs together here: supply and demand in kW, and its members.
func net_of(id: String) -> Dictionary: return power.net_of(id)
func load_of(id: String) -> float: var n := net_of(id); return n.demand / n.supply if n.supply > 0.0 else 0.0
func live(id: String) -> bool: return net_of(id).supply > 0.0
## How far below full strength the power is here: 0 is full, and lamps are dim by this much.
func sag(id: String) -> float: return 1.0 - power.full(id) if live(id) else 0.0
## How fast a machine goes, 0 to 1. Nothing if it is not working at all.
func pace(id: String) -> float: return power.full(id) if working(id) else 0.0
## How near the ship is to letting go of something here, 0 to 1.
func strain(id: String) -> float: return power.strain(id)
## How hot a cable runs, 0 to 1. What lies beyond a hot one is dim.
func heat(c: int) -> float: return power.heat.get(c, 0.0)
## How badly a machine sticks, 0 to 1.
func stuck(id: String) -> float: return power.stuck.get(id, 0.0)
## Switched on, complete and supplied.
func working(id: String) -> bool:
	if id == "printer": return printing != "" and live(id)
	if id == MillHeart.ID: return heart.draws(self) > 0.0 and live(id)
	return on[id] and lacks(id) == "" and live(id)


## Why no power comes to a thing, or "" when it does.
func dark(id: String) -> String:
	if live(id): return ""
	var line: Array = net_of(id).members
	if "pilot" in line: return "Its line goes to the generator, and the generator %s." % ("let go of everything" if tripped else "is out")
	if id != "drive" and MillMap.BUS.any(func(b: String) -> bool: return b in line): return "Mill 1 feeds it, and Mill 1 stands still."
	return "No power here. Nothing is plugged into it." if line.size() == 1 else "No power here, nor anywhere along its line."


## Throw a machine's switch. Says why not, or "".
func lever(id: String) -> String:
	if not on.has(id) or id in MillMap.UNSWITCHED: return ""  # Nor have the ring and the phases, which take cables.
	if on[id]:
		if id == "pilot" and tripped: tripped = false; _say("lever", {"machine": id, "on": true}); _solve(); return ""
		on[id] = false; _say("lever", {"machine": id, "on": false}); _solve(); return ""
	if (id == "blast" and open >= 1.0) or (id == "port" and port >= 1.0): return "It is open. Leave it."
	if id == "pilot" and fuel_in(0) < 0 and fuel_in(1) < 0: return "There is nothing in either mouth."
	if lacks(id) != "": return "It needs a %s." % (MillMap.ITEMS[lacks(id)][0] as String).to_lower()
	if id == "drive" and not faults().is_empty(): return faults()[0]
	if id != "pilot" and not live(id): return dark(id)
	if id == "strike": return course(voyage.next(self)) if fire.lit else fire.strike(self)
	if id == "wheels" and wheels.refuses(self) != "": return wheels.refuses(self)
	if id == "blast" and not clear("car2"): return "There is a sled standing at the door."
	on[id] = true
	if id == "pilot": tripped = false
	_say("lever", {"machine": id, "on": true}); _solve(); return ""


# --- the mill ---------------------------------------------------------------------------------

## Draw a line's grip out, or push it home. Heard only when it comes up against its end.
func slide(k: int, by: float) -> String:
	if k == 0 and lacks("coolant") != "": return "The grip is gone."
	var was := valves[k]; valves[k] = clampf(was + by, 0.0, PULLS)
	if valves[k] != was and (valves[k] == 0.0 or valves[k] == PULLS): _say("valve", {"valve": k, "machine": "coolant"})
	return ""


## Where each frost would settle. There is only so much cold, shared among whatever is open.
func aims() -> Array[float]: var all := valves[0] + valves[1] + valves[2] + 1.0; return [10.0 * valves[0] / all, 10.0 * valves[1] / all]
func _green(v: Array[float]) -> bool: return v[0] >= MARKS[0].x and v[0] <= MARKS[0].y and v[1] >= MARKS[1].x and v[1] <= MARKS[1].y
func settled() -> bool: return _green(aims())
func cool() -> bool: return pumping() and _green(frost)
func pumping() -> bool: return on.coolant and live("coolant")
func leaking() -> float: return valves[2] / PULLS if pumping() else 0.0


## Everything that keeps the mill from turning, in the order it is best met.
func faults() -> Array[String]:
	var out: Array[String] = []
	if not clear("car1"): out.append("A sled is jammed under the mill.")
	if lacks("drive") != "": out.append("The drive has lost its phase relay.")
	if not live("drive"): out.append("No power at the drive.")
	if phase() == 0: out.append("A phase lead is loose.")
	if not cool(): out.append("The magnets that float the drum are warm.")
	return out


func step(dt: float) -> void:
	time += dt; _solve(); power.step(self, dt); wheels.step(self, dt); fire.step(self, dt); turn.step(dt); pot.step(self, dt); voyage.step(self, dt); home.step(self, dt); heart.step(self, dt); kettle.step(self, dt); parasol.step(self, dt); gate.step(self, dt); garden.step(self, dt); forty.step(self, dt)
	_cell_rest = maxf(0.0, _cell_rest - dt)
	# Fuel goes by what is asked of it.
	var burns: float = gives("pilot")
	if burns > 0.0:
		var n := net_of("pilot"); var kw: float = (n.out - n.store) * burns / n.own; dish = minf(DISH, dish + kw * dt * WATERS / FULL)
		for k in 2:
			var c := fuel_in(k)
			if c >= 0 and items[c].fuel > 0.0:
				items[c].fuel = maxf(0.0, items[c].fuel - kw * 12.0 / burns * dt / FULL)
				if items[c].fuel == 0.0: _say("spent", {"item": c})
	if printing != "" and live("printer"):
		print_left -= dt * pace("printer")
		if print_left <= 0.0: var n := add(printing, Vector3.ZERO); items[n].where = "tray_out"; items[n].fuel = 0.0 if printing == "Gyre" else 1.0; _say("printed", {"item": n}); printing = ""; flags.printed = true
	var want: Array[float] = aims() if pumping() else ([0.0, 0.0] as Array[float])
	for k in 2: frost[k] = lerpf(frost[k], want[k], 1.0 - exp(-dt * FROSTS))
	reel.step(dt); _turn_mill(dt); intake.step(self, dt); _wind(dt); sleds.step(self, dt); picks.step(self); story.step(self); sleep.step(self, dt)
	for n: int in items:
		if items[n].kind != "Flask" or items[n].where == "gone" or not (items[n].fuel > 0.0 or items[n].where == "rack"): continue
		if items[n].where != "rack": items[n].fuel = maxf(0.0, items[n].fuel - dt / BOILS)
		elif pumping() and items[n].fuel < 1.0: items[n].fuel = minf(1.0, items[n].fuel + dt / FILLS); if items[n].fuel == 1.0: _say("filled", {"machine": "coolant"})
	if belt.step(dt): flags.moved = true; picks.come(self); intake.faces(belt); intake.fresh(); _say("berthed", {"rock": belt.here})
	for n: int in items: if items[n].has("steel") and items[n].where == "world": 
		MillSteel.thaw(items[n].steel, dt)
		# Aboard the Kettle time goes by hers, and she has seen to it.
		if not MillKettle.within(items[n].at): MillSteel.dims(items[n].steel, dt)
	if on.blast and live("blast") and open < 1.0:
		open = minf(1.0, open + dt / 14.0 * pace("blast"))
		if open >= 1.0: wide()
	if on.port and live("port") and port < 1.0:
		port = minf(1.0, port + dt / 9.0 * pace("port"))
		if port >= 1.0: on.port = false; flags.port = true; _say("port", {"machine": "port"}); _solve()
	for id: String in ["balcony", "hall", "commons"]:
		if working(id) and not flags.has(id): flags[id] = true; _say("first", {"machine": id})


## What goes on by itself between two words from the ship whose rules these are, on a machine that only follows them. Nothing is made
## or used up here, and nothing is decided.
func drift(dt: float) -> void:
	time += dt; _solve(); var want: Array[float] = aims() if pumping() else ([0.0, 0.0] as Array[float])
	for k in 2: frost[k] = lerpf(frost[k], want[k], 1.0 - exp(-dt * FROSTS))
	if printing != "" and live("printer"): print_left = maxf(0.05, print_left - dt * pace("printer"))
	if on.blast and live("blast"): open = minf(1.0, open + dt / 14.0 * pace("blast"))
	if on.port and live("port"): port = minf(1.0, port + dt / 9.0 * pace("port"))
	voyage.drift(self, dt); parasol.drift(self, dt); gate.ring.step(dt); forty.drift(self, dt); reel.step(dt); belt.step(dt); intake.drift(self, dt); sleds.along = clampf(sleds.along + sleds.speed * dt, MillSleds.HALF, MillSleds.LENGTH - MillSleds.HALF)


## What keeps the ship from leaving where it lies, or nothing.
func leaves() -> String:
	if not reel.is_home(): return "A line is out. The ship stays while it is."
	return "Somebody is still out there. The ship waits." if bodies.any(func(b: Dictionary) -> bool: return MillPick.out(b.me.at)) else ""
## Let go of this rock and make for another. Why not, or nothing.
func cast_off(k: int) -> String:
	if voyage.here != "shoal" or voyage.going(): return "There is no other rock here."
	var no := leaves(); if no == "" and k == belt.here: no = "It is already there."
	if no == "" and not belt.going(): picks.part(self)
	return belt.go(k) if no == "" else no
## The line that is carried: take its end, make it fast to the rock, let it loose, call it in. Why not, or nothing.
func reel_take() -> String: return reel.take(acting)
func reel_fast(p: Vector3) -> String: return reel.make_fast(p, belt.here) if reel.by == acting else "The line is not in your hand."
func reel_free() -> String:
	if reel.by != acting: return "The line is not in your hand."
	reel.let_go(reel.hand); return ""
func reel_in() -> String: return reel.call_in()
func reel_mind(what: int) -> String: return reel.mind(acting, what)


## Into a stall, out of it, for how long, and off to sleep. Why not, or nothing.
func lie(stall: int) -> String:
	var no := sleep.lie(acting, stall) if not MillSleep.stool(stall) or forty.waits() else "There is nobody to sit with."; if no == "" and (stall < MillSleep.HERS or MillSleep.chair(stall)): flags.lain = true; if voyage.going() and not sleep.asleep: sleep.span = MillSleep.TILL
	return no
func rise() -> String: return sleep.rise(acting)
func span_to(k: int) -> String:
	if sleep.asleep or sleep.lies[acting] < 0: return "Not now."
	var may := sleep.may(self).filter(func(one: int) -> bool: return one <= k); sleep.span = 0 if may.is_empty() else may.back(); sleep.willing = [false, false]; return ""
func doze() -> String: return sleep.doze(self, acting)
## Turn one of the taps at the Kettle's plant the other way.
func tap(k: int) -> String:
	if k < 0 or k > 1: return "There is no such tap."
	kettle.aft.ways[k] = not kettle.aft.ways[k]; _say("tap", {"which": k, "out": kettle.aft.ways[k]}); return ""
## Throw the lever at the foot of the Parasol's mast the other way.
## Strike the ship with a hand, so that whoever else is aboard hears where one is. It goes through metal, and so it is heard outside too.
func knock(p: Vector3) -> String: _say("knock", {"at": p}); return ""
func mast() -> String: parasol.held = not parasol.held; _say("mast", {"on": parasol.held}); return ""
## Put a stitch in her shade, from where one is. Why not, or nothing.
func lace() -> String:
	var no := parasol.lace(about[acting] - MillParasol.AT + Vector3(0, 0.75, 0)) if acting < about.size() else "Out of reach."
	if no == "": _say("stitch")
	return no
## Give whoever sat at her last bed a wrist, or have it back. Why not, or nothing.
func wrist() -> String: return parasol.nurse.wrist(self, acting)
## Draw the bolt of the pen in the weigh house, or shoot it. Why not, or nothing.
func bolt() -> String:
	var no := gate.bolt(about[acting]) if acting < about.size() else "Out of reach."
	if no == "": _say("bolt", {"on": gate.drawn})
	return no
## Lean on the bar of the ring's blind, a moment at a time; undo the strap; take a stone off the hook. Why not, or nothing.
func lean() -> String:
	if acting >= about.size() or not gate.ring.by(about[acting] - MillGate.AT + Vector3(0, 0.75, 0)): return "Out of reach."
	gate.ring.lean(acting); return ""
func unstrap() -> String:
	var no := gate.ring.undo() if acting < about.size() and about[acting].distance_to(MillGate.AT + MillRing.CLAMP) < MillGate.REACHES else "Out of reach."
	if no == "": _say("unstrap")
	return no
func hook() -> String:
	var no := gate.hook(self, about[acting] + Vector3(0, 0.75, 0)) if acting < about.size() else "Out of reach."
	if no == "": _say("hook")
	return no
## Go in at a hoop oneself, with what is on one's back: one's middle there, and so fast. Why not, or nothing.
func enter(k: int, at: Transform3D, speed: Vector3) -> String:
	if k < 0 or k > 1 or not sleeve.there() or sleeve.left(-1 - acting) >= 0.0: return "Not now."
	var kg: float = MillMap.SHAPES[shape].weighs; for n in tray(): kg += weight(n)
	return sleeve.send(k, -1 - acting, at, speed, kg, MillSleeve.reach_of(shape))
## Take one of the great hoops out of the string, or put it back. Why not, or nothing.
func link(k: int) -> String: return fire.link(self, k)
## At the watch's desk, with the fire lit: which place to make for.
func course(k: int) -> String: return voyage.course(self, k)
func hook_on() -> String: return pot.hang(self)
func hook_off() -> String: return pot.unhook(self)
func let_go_pot() -> String: return pot.let_go(self)
## 0 down, 1 let be, 2 up.
func winch(way: int) -> String: return pot.wind(self, way - 1)


## The great door stands open, whoever opened it.
func wide() -> void: on.blast = false; flags.open = true; _say("opened")


## The breaker itself, when there is nothing left that could be let go of.
func _trip(net: Dictionary) -> void:
	if "pilot" in net.members and on.pilot: tripped = true; _say("trip", {"asked": net.demand, "had": net.supply})
	elif "cell" in net.members: _cell_rest = 5.0; _say("trip", {"asked": net.demand, "had": net.supply, "cell": true})


## The hoist winds in until its chain is home. Against something that will not come it groans, then lets go.
const WINDS := 5.2
## What it pulls with, in kilograms, once its chain is tight. The wreck as it fell bears that, and bears it with any one of its feet cut; not with two.
const HAULS := 4500.0
const TIGHTENS := 2.0
const GIVES_UP := 5.0
func hauls() -> float: return HAULS * clampf(_pulling / TIGHTENS, 0.0, 1.0) if jammed and working("hoist") else 0.0
## Something gave: it goes on pulling.
func gains() -> void: _pulling = minf(_pulling, TIGHTENS)
func _wind(dt: float) -> void:
	if not working("hoist"): _pulling = 0.0; return
	if jammed:
		if _pulling == 0.0: _say("groan", {"machine": "hoist"})
		_pulling += dt
		if _pulling > GIVES_UP: on.hoist = false; _pulling = 0.0; _say("slipped", {"machine": "hoist"}); _solve()
		return
	_pulling = 0.0; raised = minf(WINDS, raised + dt * 0.36 * pace("hoist"))
	if raised >= WINDS: on.hoist = false; _solve()


func _turn_mill(dt: float) -> void:
	var way := phase() if working("drive") else 0
	if way < 0:
		spin = move_toward(spin, -0.12, dt * 0.05)
		if spin <= -0.12: on.drive = false; _say("backwards")
	elif way > 0: spin = move_toward(spin, 1.0, dt / 12.0 * pace("drive"))
	else: spin = move_toward(spin, 0.0, dt / 9.0)
	if spin >= 1.0 and not flags.has("mill"): flags.mill = true; _solve(); _say("mill")
	if on.drive and way >= 0:
		_unwell = _unwell + dt if not faults().is_empty() else 0.0
		if _unwell > 8.0: var why := faults()[0]; on.drive = false; _unwell = 0.0; _say("halted", {"why": why})
	if bus(): intake.mill(self, dt)


const MILL_OUT := Vector3(-7.6, 0.8, 24.6)


# --- what to do next --------------------------------------------------------------------------

## What is wanted, and a nudge for whoever asks. Never where to go and what to press.
## While nothing has been woken but the first droid, another that comes aboard wakes where it was left: on the floor below, by the dead
## pilot. What each needs is within reach of the other, and there is rubble in the stair between them.
const WAKES_BELOW := Vector3(-8.2, 0.05, 18.0)
const UP_THERE := 6.0
func first_night() -> bool: return gives("pilot") == 0.0 and not flags.has("ground") and not flags.has("printed")


func aim() -> Array[String]:
	if not flags.has("balcony") and (me.at as Vector3).y < UP_THERE:
		if gives("pilot") == 0.0: return ["Start the generator", "It is the pillar by you. It has burned all it had, and what it burns comes in orange bottles."]
		return ["Light the balcony", "Up the stair. What feeds its lamps has come out of its socket."]
	if not flags.has("balcony"): return ["Get some light", "One thing up here is still warm. Something used to be joined to it."]
	if gives("pilot") == 0.0 and not flags.has("ground"):
		if tripped: return ["Start the generator", "It was asked for more than it had."]
		return ["Start the generator", "It is a pillar on the floor below. It has burned all it had, and what it burns comes in orange bottles."]
	if not flags.has("ground"): return ["Feed the ship", "Its mouths are in the wall, with RECLAIM over them. They want power, and then anything at all."]
	if not flags.has("hall"):
		if lacks("hall") == "": return ["Light the hall", "Its panel is whole again. " + ("It is switched off." if live("hall") else "No power comes to it.")]
		var made := items.values().any(func(i: Dictionary) -> bool: return i.kind == lacks("hall") and i.where != "gone" and not (i.where == "world" and (i.at as Vector3).z > 94.0))
		return ["Light the hall", "You have what its panel lacks. HALL LIGHTS, it says on it, a few steps past the printer." if made else "Something is missing from its panel, past the printer. The ship can make what it has the stuff for."]
	if not armed and not flags.has("commons"): return ["Find your cutter", "Something has it, over on the dark side, and it is still calling. The ship could make you another."]
	if not flags.has("hauler") and not flags.has("mill"): return [ALIVE, LIES + " How is your own affair." if shape == "climber" or flags.has("climber") or items.values().all(func(i: Dictionary) -> bool: return i.kind != "Husk" or i.where == "gone") else "It was not the only one here. The other was built to climb, and the ship can learn a shape."]
	if not flags.has("mill"):
		if tripped: return ["Start Mill 1", "The generator was asked for more than it had."]
		if on.drive: return ["Start Mill 1", "It is coming round." if phase() > 0 else "That is the wrong way."]
		var n := net_of("drive"); if faults().is_empty() and n.asked + MillMap.MACHINES.drive.draws > n.supply * MillPower.STRETCH: return ["Start Mill 1", "There is less than it asks for. Something else must sleep."]
		return ["Start Mill 1", "Nothing ails it now." if faults().is_empty() else "Its drive has a screen, and the screen knows what ails it." if live("drive") else "Its drive has a screen that knows what ails it. No power comes to it."]
	if not flags.has("fed"): return ["Let the ship eat", _hungry()]
	if not flags.has("open"): return ["Open the far door", ("There is a wheel to it on the crew's side." if flags.has("crewlock") else "It wants power, and nothing on its track. The crew had another way round.") if open <= 0.0 else "It has not moved in a hundred years."]
	if not flags.has("commons"): return ["See who lived here", "It is dark in there too."]
	var told := story.aim(self); if not told.is_empty(): return told
	if not flags.has("hauler"): return [ALIVE, LIES]
	if not flags.has("rock"): return ["Go outside", "One tag by the last door was never turned. Whoever it was went out by the crew's own lock."]
	if not flags.has("gap") and not flags.has("moved"): return ["See how far they got", "The deck goes a long way along the hull."]
	if not flags.has("moved"): return ["Find a better rock", "The lance has eyes, and there are others out there." if live("lance") else "The lance has eyes, and they are dark. " + dark("lance")]
	if voyage.going() and fire.lit: return ["Sleep", "It is %s to %s, and nothing here needs a hand." % [MillSleep.days_of(voyage.left()), MillVoyage.NAMES[voyage.bound]]]
	if flags.has("lit") and not fire.lit: return ["Light the long fire again", "It went out, as they do."]
	if flags.has("lit"): return story.onward(self)
	if flags.has("under"):
		if not wheels.up: return ["Wake the wheels", "They float, or they stand. What floats them must never stop, and one thing aboard never does."]
		if wheels.loose.min() < 1.0 and not on.wheels: return ["Wake the wheels", "Each has its stop in."]
		if fire.door > 0.0 and not flags.has("gallery"): return ["See what they were for", "Something woke when the great switch closed, past the last of them."]
		var ails := fire.faults(self); if not ails.is_empty() and not fire.wants_only(self): return ["Light the long fire", ails[0]]
		if ails.is_empty(): return ["Light the long fire", "Nothing stands in its way now."]
		return ["Fill the wheels", "They take what nobody else wants. That is a matter of what is left on, and of days."]
	if flags.has("ticker"): return ["Put something by", "There is a wheel by the last door, and a length of floor there that rings hollow."]
	if not flags.has("dray"): return ["Something out there still runs", "A line goes up from the deck by the crew's lock. Lay a hand on it."]
	return ["Bring it home", "She has fed nobody for a hundred years, and there is a cradle in the garden made to fit."]


## What keeps the ship from its food, as seen by somebody watching.
func _hungry() -> String:
	if not working("lance"): return "There is ore a stone's throw from the hull, and a lance that has not moved in a century."
	if not working("intake"): return "It hangs out there with nothing to bring it in."
	if intake.jams(self) >= MillIntake.SLOTS: return "Its throat is full of stone."
	return "It is coming."


# --- saving -----------------------------------------------------------------------------------

static func _v(p: Vector3) -> Array: return [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)]


func save() -> Dictionary:
	var things := {}; for n: int in items: if items[n].where != "gone": things[str(n)] = {"kind": items[n].kind, "where": items[n].where, "at": _v(items[n].at), "turn": MillSteel.turned(items[n].turn), "fuel": items[n].fuel}; if items[n].has("steel"): things[str(n)].steel = MillSteel.packed(items[n].steel)
	for n: int in items: if items[n].where != "gone" and items[n].has("of"): things[str(n)].of = items[n].of
	var lines := {}; for c: int in cables: lines[str(c)] = {"kind": cables[c].kind, "length": cables[c].length, "phase": cables[c].phase, "ends": cables[c].ends.map(func(e: Dictionary) -> Array: return [e.machine, e.port, _v(e.at)])}
	return {"v": VERSION, "picks": picks.deals, "items": things, "cables": lines, "store": store, "on": on, "fitted": fitted.keys(), "flags": flags.keys().map(func(f: Variant) -> String: return str(f)), "tripped": tripped, "valves": valves, "dish": dish, "spin": spin, "open": open, "printing": printing, "print_left": print_left, "cuts": cuts, "shape": bodies[0].shape, "armed": bodies[0].armed, "raised": raised, "port": port, "worn": bodies[0].worn, "warm": snappedf(bodies[0].chill.warm, 0.1), "me": _stood(0), "mate": {"shape": bodies[1].shape, "armed": bodies[1].armed, "worn": bodies[1].worn, "warm": snappedf(bodies[1].chill.warm, 0.1), "me": _stood(1)}, "dug": dug, "rocks": _cut_rocks(), "belt": belt.save(), "hauler": [_v(hauler.at), hauler.yaw], "time": time, "power": power.save(), "intake": intake.save(), "sleds": sleds.save(), "lock": lock.wound, "tender": tender.hatch, "reel": reel.save(), "wheels": wheels.save(), "fire": fire.save(), "turn": turn.save(), "voyage": voyage.save(), "pot": pot.save(), "home": home.save(), "heart": heart.save(), "sleep": sleep.save(), "parasol": parasol.save(), "kettle": kettle.save(), "garden": garden.save(), "sleeve": sleeve.save(), "gate": gate.save(), "forty": forty.save(), "wet": MillTrail.packed(wet)}


func _stood(k: int) -> Array: var m: Dictionary = bodies[k].me; return [_v(m.at), m.yaw, m.pitch]


func _cut_rocks() -> Dictionary:
	var out := {}; for k: int in rocks: out[str(k)] = rocks[k]
	return out


static func _num(v: Variant) -> bool: return (v is float or v is int) and is_finite(v)
static func _place(v: Variant) -> bool: return v is Array and v.size() == 3 and v.all(_num) and MillTurn.somewhere(_at(v), MillWire.FAR)
static func _at(v: Array) -> Vector3: return Vector3(v[0], v[1], v[2])


## Is this a body as it is saved, whichever of the two it is?
static func _is_body(d: Variant) -> bool:
	if not d is Dictionary or not d.get("shape") is String or not MillMap.SHAPES.has(d.shape) or not d.get("armed") is bool or not d.get("worn") is Array or _on_arms(d.worn) > WEARS or (d.has("warm") and not _num(d.warm)): return false
	for k: int in d.worn.size(): if not d.worn[k] is String or d.worn[k] not in MillMap.WORN or d.worn.find(d.worn[k]) != k: return false
	return d.get("me") is Array and d.me.size() == 3 and _place(d.me[0]) and _num(d.me[1]) and _num(d.me[2])


static func _as_body(d: Dictionary) -> Dictionary: var b := _new_body(); b.shape = d.shape; b.armed = d.armed; (b.worn as Array[String]).assign(d.worn); (b.chill as MillChill).warm = clampf(d.get("warm", MillChill.FULL), MillChill.SEIZES, MillChill.FULL); b.me = {"at": _at(d.me[0]), "yaw": float(d.me[1]), "pitch": clampf(d.me[2], -1.4, 1.4)}; return b


## Which socket "dock:machine:port" means, written as the plugs are, or "" if there is no such one.
static func _socket(where: String) -> String:
	var part := where.split(":")
	if part.size() != 3 or part[0] != "dock" or not MillMap.MACHINES.has(part[1]) or not part[2].is_valid_int(): return ""
	var n := int(part[2]); return "%s%d" % [part[1], n] if str(n) == part[2] and n >= 0 and n < MillMap.ports(part[1]) else ""


## Take up a saved game. A save is a file anyone can edit, so nothing in it is trusted, and
## nothing here changes unless all of it makes sense.
func restore(d: Variant) -> bool:
	if not d is Dictionary or not _num(d.get("v")) or int(d.v) != VERSION: return false
	for part: String in ["items", "cables", "store", "on", "cuts"]: if not d.get(part) is Dictionary: return false
	for part: String in ["fitted", "flags", "valves", "hauler"]: if not d.get(part) is Array: return false
	var things := {}; var most := 0; var places := {}
	for key: Variant in d.items:
		var i: Variant = d.items[key]
		if not str(key).is_valid_int() or not i is Dictionary or not MillMap.ITEMS.has(i.get("kind")) or not i.get("where") is String or not _place(i.get("at")) or not _num(i.get("fuel")): return false
		var q: Variant = i.get("turn"); if not q is Array or q.size() != 4 or not q.all(_num): return false
		var turn := Quaternion(q[0], q[1], q[2], q[3]); if turn.length() < 0.5: return false
		var steel := {}
		if i.kind == "Steel":
			steel = MillSteel.unpacked(i.get("steel")); if steel.is_empty() or (i.where not in ["world", MillHeart.ID, MillSleeve.IN] and MillPick.rock_of(i.where) < 0): return false
		if i.has("of") and (i.kind != "Cores" or not _num(i.of) or i.of != floorf(i.of) or i.of < 0 or i.of >= MillBelt.ROCKS.size()): return false
		if i.where not in ["world", MillSleeve.IN] and MillPick.rock_of(i.where) < 0:
			if places.has(i.where) or not (i.where in ["tray0", "tray1", "tray2", "tray3", "tray4", "tray5", "tray6", "tray7", "tray_out"] or (i.where in ["pilot0", "pilot1"] and i.kind == "Canister") or (i.where == "rack" and i.kind == "Flask") or (i.where == MillHome.HUNG and i.kind == MillHome.BOARD) or (i.where == MillGarden.KEPT and i.kind == MillGarden.SEED) or i.where == MillHeart.ID or (i.kind == "Gyre" and _socket(i.where) != "") or (i.kind == MillTender.PLANT and i.where in MillTender.SEATS.map(MillTender.seat)) or (i.kind == "Rubble" and i.where in range(MillIntake.SLOTS).map(func(k: int) -> String: return "grate:%d" % k))): return false
			places[i.where] = true
		things[int(str(key))] = {"kind": i.kind, "where": i.where, "at": _at(i.at), "turn": turn if turn.is_normalized() else turn.normalized(), "fuel": clampf(i.fuel, 0.0, 1.0)}; if not steel.is_empty(): things[int(str(key))].steel = steel
		if i.has("of"): things[int(str(key))].of = int(i.of)
		most = maxi(most, int(str(key)))
	var lines := {}; var last := 0; var taken := {}
	for key: Variant in d.cables:
		var c: Variant = d.cables[key]
		if not str(key).is_valid_int() or not c is Dictionary or c.get("kind") not in ["power", "phase"] or not _num(c.get("length")) or not _num(c.get("phase")) or not c.get("ends") is Array or c.ends.size() != 2: return false
		var ends: Array = []
		for e: Variant in c.ends:
			if not e is Array or e.size() != 3 or not e[0] is String or not _num(e[1]) or not _place(e[2]): return false
			if e[0] != "":
				if (e[0] in ["ring", "phases"]) != (c.kind == "phase") or (c.kind == "power" and not MillMap.MACHINES.has(e[0])) or int(e[1]) < 0 or int(e[1]) >= MillMap.ports(e[0]) or taken.has("%s%d" % [e[0], int(e[1])]): return false
				taken["%s%d" % [e[0], int(e[1])]] = true
			ends.append({"machine": e[0], "port": int(e[1]), "at": _at(e[2])})
		lines[int(str(key))] = {"kind": c.kind, "length": clampf(c.length, 2.0, 60.0), "phase": clampi(int(c.phase), -1, 2), "ends": ends}; last = maxi(last, int(str(key)))
	for where: String in places: if taken.has(_socket(where)): return false
	for k in 3: if not lines.has(k + 1) or lines[k + 1].kind != "phase": return false
	for m: String in store: if not _num(d.store.get(m)): return false
	for id: String in MillMap.MACHINES: if not d.on.get(id, false if id in NEWER else null) is bool: return false
	for w: String in MillMap.WRECKS: if not d.cuts.get(w) is Array or d.cuts[w].size() != MillMap.CAR.size() or not d.cuts[w].all(_num): return false
	if d.valves.size() != 3 or not d.valves.all(_num) or not _is_body(d) or (d.has("mate") and not _is_body(d.mate)) or d.hauler.size() != 2 or not _place(d.hauler[0]) or not _num(d.hauler[1]): return false
	for part: String in ["spin", "open", "print_left", "time", "dish"]: if not _num(d.get(part)): return false
	if not _num(d.get("raised")) or not _num(d.get("port")) or not _num(d.get("lock")) or not _num(d.get("tender")) or not d.get("rocks") is Dictionary or not d.get("dug") is Array or d.dug.size() != 4 or not d.dug.all(_num): return false
	for k: Variant in d.rocks: if not str(k).is_valid_int() or int(str(k)) < 0 or int(str(k)) >= MillBelt.ROCKS.size() or not d.rocks[k] is String: return false
	if d.has("picks") and (not _num(d.picks) or d.picks != floorf(d.picks) or d.picks < 0 or d.picks > 0xffffffff): return false
	if not MillBelt.sound(d.get("belt")) or (d.has("reel") and not MillReel.sound(d.reel)) or (d.has("sleeve") and (not MillSleeve.sound(d.sleeve) or not d.sleeve.ids.all(func(n: Variant) -> bool: return n == -1 or things.has(int(n)) and things[int(n)].kind == MillSleeve.KIND))) or (d.has("gate") and not MillGate.sound(d.gate)) or (d.has("wet") and not MillTrail.sound(d.wet)) or (d.has("forty") and not MillForty.sound(d.forty)) or (d.has("sleep") and not MillSleep.sound(d.sleep)) or (d.has("wheels") and not MillWheels.sound(d.wheels)) or (d.has("fire") and not MillFire.sound(d.fire)) or (d.has("turn") and not MillTurn.sound(d.turn)) or (d.has("pot") and not MillPot.sound(d.pot)) or (d.has("voyage") and not MillVoyage.sound(d.voyage)) or (d.has("home") and not MillHome.sound(d.home, lines)) or not MillHeart.sound(d.get("heart", MillHeart.new().save()), things) or (d.has("kettle") and not MillKettle.sound(d.kettle)) or (d.has("parasol") and not MillParasol.sound(d.parasol)) or (d.has("garden") and not MillGarden.sound(d.garden)): return false
	if not d.get("tripped") is bool or not (d.get("printing") is String and (d.printing == "" or MillMap.RECIPES.has(d.printing))): return false
	if not MillPower.sound(d.get("power"), lines) or not MillIntake.sound(d.get("intake")) or not MillSleds.sound(d.get("sleds")): return false
	items = things; cables = lines; _next = most + 1; _next_cable = last + 1; _cell_rest = 0.0; power.restore(d.power); intake.restore(d.intake); sleds.restore(d.sleds)
	for m: String in store: store[m] = clampi(int(d.store[m]), 0, 9999)
	for id: String in MillMap.MACHINES: on[id] = d.on.get(id, false)
	for id in MillMap.UNSWITCHED: on[id] = true
	fitted = {}; for id: Variant in d.fitted: if id is String and MillMap.MACHINES.has(id): fitted[id] = true
	bodies[0] = _as_body(d); bodies[1] = _as_body(d.mate) if d.has("mate") else _new_body(); raised = clampf(d.raised, 0.0, WINDS)
	port = clampf(d.port, 0.0, 1.0); lock.wound = clampf(d.lock, -1.0, 1.0); tender.hatch = clampf(d.tender, 0.0, 1.0); reel = MillReel.new(); if d.has("reel"): reel.restore(d.reel)
	if d.has("sleep"): sleep.restore(d.sleep)
	wheels.restore(d.get("wheels", {"hatch": 0.0, "loose": [0.0, 0.0, 0.0], "held": [0.0, 0.0, 0.0]})); fire.restore(d.get("fire", MillFire.new().save())); turn.restore(d.get("turn", MillTurn.new().save())); pot.restore(d.get("pot", MillPot.new().save())); voyage.restore(d.get("voyage", MillVoyage.new().save()))
	home = MillHome.new(); if d.has("home"): home.restore(d.home)
	else: _stock()
	heart.restore(d.get("heart", MillHeart.new().save())); kettle.restore(d.get("kettle", MillKettle.new().save())); parasol.restore(d.get("parasol", MillParasol.new().save())); sleeve.restore(d.get("sleeve", MillSleeve.new().save())); gate.restore(d.get("gate", MillGate.new().save())); forty.restore(d.get("forty", MillForty.new().save()))
	wet = MillTrail.unpacked(d.wet) if d.has("wet") else MillTrail.none()
	garden = MillGarden.new(); if d.has("garden"): garden.restore(d.garden)
	else: _left_there()
	belt.restore(d.belt); voyage.tells(belt); rocks = {}; for k: Variant in d.rocks: rocks[int(str(k))] = d.rocks[k]
	for k in 4: dug[k] = clampf(d.dug[k], 0.0, 999.0)
	flags = {}; for f: Variant in d.flags: if f is String and (f as String).length() < 24: flags[f] = true
	for w: String in MillMap.WRECKS: cuts[w] = d.cuts[w].map(func(x: float) -> float: return clampf(x, 0.0, 99.0))
	for k in 3: valves[k] = clampf(d.valves[k], 0.0, PULLS)
	dish = clampf(d.dish, 0.0, DISH)
	tripped = d.tripped; spin = clampf(d.spin, -1.0, 1.0); open = clampf(d.open, 0.0, 1.0); printing = d.printing; print_left = clampf(d.print_left, 0.0, 60.0); time = maxf(0.0, d.time)
	hauler = {"at": _at(d.hauler[0]), "yaw": float(d.hauler[1])}
	picks.deals = int(d.get("picks", absi(int(time * 1000.0)) % 100000))
	if not d.has("picks"):
		picks.lay(self); if not belt.going(): picks.come(self)
	events.clear(); _solve(); if pumping(): frost = aims()
	return true
