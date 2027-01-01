class_name MillWire
extends RefCounted
## What may be said down the line. Whatever comes from another machine is a stranger's until it has been through here: that it is
## of the right kind and size, and names only what there is. Whether a droid could do it from where it stands is asked after that.

## What a guest may ask for, and what goes with it, a letter each:
## m a machine, c a cable, e one of its ends, p a socket, i a thing, k something that can be made or worn, s a shape, w a wreck,
## r a rock, f something noticed, v a speed, a a place, t a place and a turn, l places to weld.
const VERBS := {"cab": "p", "bolt": "", "lean": "", "unstrap": "", "hook": "", "enter": "ptv", "reel_take": "", "reel_fast": "a", "reel_free": "", "reel_in": "", "reel_mind": "p", "lever": "m", "plug": "cemp", "unplug": "ce", "free": "", "fit": "mi", "stow": "i", "take": "i", "haul": "i", "dock": "imp", "pour": "wi", "wear": "i", "light": "i", "sow": "i", "pick": "", "rearm": "i", "become": "s", "make": "k", "cast": "q", "shed": "k", "uncoil": "imp", "wind": "", "drop": "itv", "fix": "itl", "rest": "", "go": "r", "notice": "f", "lie": "p", "link": "p", "tap": "p", "mast": "", "knock": "a", "lace": "", "wrist": "", "hook_on": "", "hook_off": "", "let_go_pot": "", "winch": "p", "rise": "", "span_to": "p", "doze": ""}
## These the guest has already done by the same rules, and heard and seen it happen.
const FORESEEN: Array[String] = ["lever", "plug", "unplug", "fit", "stow", "take", "dock", "pour", "wear", "rearm", "become", "make", "knock", "light"]
const NOTICED: Array[String] = ["shoot", "row", "door", "rock", "cabin", "gap", "crewlock", "dray", "under", "gallery", "fuel", "hand"]
## Far enough for anything aboard, all that is cut outside, and the way over to Long Tom. A saved game is held to the same.
const FAR := 1000.0

## What the host may tell of, and what must come with it: i a thing, n several things, q one that is no more, z several of those, c a
## cable, m a machine, w a wreck, v a place or a way, x a number, g what was got, y a kind of thing, s a shape, t a memory. A capital
## may be missing. u is a number up to fifteen.
const NEWS := {
	"plug": {"machine": "m", "cable": "c"}, "unplug": {"machine": "m", "cable": "c"}, "fit": {"machine": "m"}, "lever": {"machine": "m"}, "valve": {"machine": "m"}, "print": {}, "printed": {"item": "i"}, "casts": {}, "lifts": {}, "sinks_in": {}, "poured": {"item": "i"}, "melted": {"got": "g"}, "ground": {"got": "g"}, "stow": {}, "cut": {},
	"apart": {"item": "q", "got": "g", "made": "n"}, "sawn": {"item": "q", "made": "n", "at": "v"}, "burst": {"at": "v", "way": "v"}, "bang": {"at": "v"}, "joined": {"item": "i", "from": "z"}, "fixed": {}, "sprung": {}, "gave": {"at": "v"}, "ore": {"made": "n", "at": "v"},
	"wore": {"item": "q", "kind": "y"}, "chilled": {"wreck": "w"}, "settled": {"wreck": "w"}, "stopped": {"hard": "x", "at": "v"}, "filled": {}, "melt": {"machine": "m"}, "berthed": {}, "port": {}, "became": {"shape": "s"}, "learned": {"kind": "y"}, "disarmed": {"item": "i"}, "rearmed": {"item": "q"},
	"slipped": {"machine": "m"}, "stirs": {}, "trip": {"asked": "x", "had": "x", "cell": "B"}, "groan": {"machine": "M"}, "shed": {"machine": "m", "asked": "x", "had": "x"}, "ail": {"machine": "M", "cable": "C"}, "hot": {"machine": "M", "cable": "C"}, "eased": {"machine": "M", "cable": "C"},
	"drawn": {"item": "i", "machine": "m"}, "hatch": {}, "dock": {"machine": "m"}, "undock": {"machine": "m"}, "spent": {}, "clear": {}, "backwards": {}, "halted": {"why": "h"}, "mill": {}, "remember": {"id": "t"}, "ended": {}, "bottle": {"item": "i"}, "came": {"kind": "o", "much": "x"}, "jam": {"item": "i"}, "cabin": {}, "first": {"machine": "m"}, "opened": {},
	"drawn_stop": {"which": "o"}, "down": {}, "brim": {}, "lit": {"item": "i"}, "sank": {},
	"rolls": {}, "covered": {}, "vented": {}, "empty": {}, "cold": {}, "link": {"which": "u", "out": "b"}, "tap": {"which": "u", "out": "b"}, "dry": {}, "full": {}, "still": {}, "thaws": {}, "follows": {}, "sown": {}, "picked": {"item": "i"}, "soaked": {"item": "q"}, "struck": {}, "died": {}, "jaw": {"which": "u"}, "tuck": {}, "made": {}, "lastlock": {"cut": "b"}, "given": {}, "sinks": {}, "bar": {"which": "u"}, "hung": {"on": "b"}, "winch": {}, "snags": {}, "slips": {}, "latched": {"which": "u"}, "froze": {"which": "u"}, "freed": {"which": "u"}, "seized": {}, "hewn": {"at": "v"}, "landed": {}, "letting": {}, "thrown": {}, "missed": {}, "pot_home": {}, "course": {}, "sails": {}, "arrived": {},
	"knock": {"at": "v"}, "mast": {"on": "b"}, "bolt": {"on": "b"}, "unstrap": {}, "hook": {}, "heard": {"step": "i"}, "unwelded": {}, "roused": {"up": "i"}, "boards": {}, "think_again": {}, "in_boat": {}, "cast_off": {}, "went": {}, "came_back": {"n": "i"}, "stitch": {}, "snip": {"at": "v"}, "holed": {"at": "v"}, "cracks": {}, "wakes": {}, "wristed": {}, "led_home": {}, "raps": {"at": "v"}, "answered": {"at": "v"},
	"bite": {"at": "v", "along": "v", "wide": "x"},
}
## These happen to one body and not to the ship: only whoever's it is hears of them.
const OWN: Array[String] = ["became", "disarmed", "rearmed", "wore", "stow", "seized"]


static func num(v: Variant) -> bool: return (v is float or v is int) and is_finite(v)
static func whole(v: Variant, least: int, most: int) -> bool: return v is int and v >= least and v <= most
static func place(v: Variant) -> bool: return v is Vector3 and MillTurn.somewhere(v, FAR)
## A way or a push: a small thing, which stands nowhere.
static func small(v: Variant, most: float) -> bool: return v is Vector3 and (v as Vector3).is_finite() and (v as Vector3).length() < most
static func turned(v: Variant) -> bool: return v is Quaternion and (v as Quaternion).is_finite() and absf((v as Quaternion).length() - 1.0) < 0.05
static func stands(v: Variant) -> bool: return v is Transform3D and (v as Transform3D).is_finite() and MillTurn.somewhere((v as Transform3D).origin, FAR) and absf(absf((v as Transform3D).basis.determinant()) - 1.0) < 0.1
static func thing(v: Variant, sim: MillSim) -> bool: return v is int and sim.items.has(v)


## Is this something that can be asked for, of things that are there?
static func may_ask(verb: Variant, args: Variant, sim: MillSim) -> bool:
	if not verb is String or not VERBS.has(verb) or not args is Array or args.size() != (VERBS[verb] as String).length(): return false
	for k in args.size(): if not _fits(VERBS[verb][k], args[k], sim): return false
	return true


static func _fits(kind: String, v: Variant, sim: MillSim) -> bool:
	match kind:
		"m": return v is String and (MillMap.MACHINES.has(v) or v in ["ring", "phases"])
		"c": return v is int and sim.cables.has(v)
		"e": return whole(v, 0, 1)
		"p": return whole(v, 0, 15)
		"i": return thing(v, sim) and sim.items[v].where != "gone"
		"k": return v is String and (MillMap.RECIPES.has(v) or v in MillMap.WORN)
		"q": return v is String and MillHeart.CASTS.has(v)
		"s": return v is String and MillMap.SHAPES.has(v)
		"w": return v is String and v in MillMap.WRECKS
		"r": return whole(v, 0, MillBelt.ROCKS.size() - 1)
		"f": return v is String and v in NOTICED
		"v": return small(v, 12.0)
		"a": return place(v)
		"t": return stands(v)
		"l": return v is Array and v.size() <= 8 and v.all(func(s: Variant) -> bool: return s is Array and s.size() == 3 and place(s[0]) and small(s[1], 1.1) and s[1].length() > 0.9 and (s[2] is int and (s[2] == -1 or thing(s[2], sim))))
	return false


## Only those that make sense of what the host says has happened.
static func news(list: Variant, sim: MillSim) -> Array[Dictionary]:
	var out: Array[Dictionary] = []; if not list is Array or list.size() > 400: return out
	for e: Variant in list:
		if not e is Dictionary or not e.get("what") is String or not NEWS.has(e.what): continue
		var made := {"what": e.what, "by": 1 if e.get("by") is int and e.by == 1 else 0}; var ok := true
		for part: String in NEWS[e.what]:
			var kind: String = NEWS[e.what][part]; var v: Variant = e.get(part)
			if (v == null or v is String and v == "") and kind == kind.to_upper(): continue
			if not _is_news(kind.to_lower(), v, sim): ok = false; break
			made[part] = v
		if e.what == "remember" and ok: made.text = MillStory.LINES[made.id]
		if ok: out.append(made)
	return out


static func _is_news(kind: String, v: Variant, sim: MillSim) -> bool:
	match kind:
		"i": return thing(v, sim)
		"n": return v is Array and v.size() <= 64 and v.all(func(n: Variant) -> bool: return thing(n, sim))
		"q": return whole(v, 0, 1 << 30)
		"z": return v is Array and v.size() <= 64 and v.all(func(n: Variant) -> bool: return whole(n, 0, 1 << 30))
		"x": return num(v) and absf(v) < 1.0e6
		"v": return place(v)
		"b": return v is bool
		"g": return v is Dictionary and v.size() <= 4 and v.keys().all(func(m: Variant) -> bool: return sim.store.has(m) and whole(v[m], 0, 9999))
		"y": return v is String and MillMap.ITEMS.has(v)
		"o": return whole(v, 0, 3)
		"u": return whole(v, 0, 15)
		"t": return v is String and MillStory.LINES.has(v)
		"h": return v is String and v.length() < 160
	return _fits(kind, v, sim)


## How somebody stands and what they are at, as it is sent twenty times a second.
static func pose_of(at: Vector3, yaw: float, pitch: float, frame: Basis, lamp: bool) -> Dictionary: return {"k": "pose", "at": at, "yaw": yaw, "pitch": pitch, "up": frame.get_rotation_quaternion(), "lamp": lamp}
## What the torch is on: steel, a loose thing, a piece of a sled, or only the ship.
const CUTS: Array[String] = ["steel", "thing", "piece", "ship", "jaw", "bent", "leaf", "hoar", "floe", "skin"]


static func is_pose(m: Dictionary, sim: MillSim) -> bool:
	if not place(m.get("at")) or not num(m.get("yaw")) or not num(m.get("pitch")) or not turned(m.get("up")) or not m.get("lamp") is bool: return false
	if m.has("hold") and not (m.hold is Array and m.hold.size() == 2 and m.hold[0] is int and stands(m.hold[1])): return false
	if m.has("tow") and not (m.tow is Array and m.tow.size() == 2 and small(m.tow[0], 20.0) and place(m.tow[1])): return false
	if m.has("end") and not (m.end is Array and m.end.size() == 3 and m.end[0] is int and sim.cables.has(m.end[0]) and whole(m.end[1], 0, 1) and stands(m.end[2])): return false
	if m.has("cut") and not (m.cut is Array and m.cut.size() == 4 and m.cut[0] is String and m.cut[0] in CUTS and m.cut[1] is int and place(m.cut[2]) and whole(m.cut[3], 0, 63)): return false
	if m.has("grip") and not (m.grip is Array and m.grip.size() == 2 and whole(m.grip[0], 0, 2) and num(m.grip[1])): return false
	if m.has("wheel") and not whole(m.wheel, 0, MillLock.WHEELS.size() - 1): return false
	if m.has("push") and not (m.push is Array and m.push.size() == 3 and m.push[0] is int and small(m.push[1], 1.1) and num(m.push[2])): return false
	if m.has("lay") and not (m.lay is Vector2 and (m.lay as Vector2).is_finite()): return false
	return not m.has("sled") or (m.sled is Array and m.sled.size() == 2 and m.sled[0] is bool and num(m.sled[1]))


## What the rules say now that they did not say before: whole parts of them, but things and cables one by one.
static func changes(now: Dictionary, known: Dictionary) -> Dictionary:
	var d := {}
	for part: String in now:
		if part in ["time", "rocks"]: continue
		if part not in ["items", "cables"]:
			if now[part] != known.get(part): d[part] = now[part]
			continue
		var some := {}; for id: String in now[part]: if now[part][id] != known[part].get(id): some[id] = now[part][id]
		for id: String in known[part]: if not now[part].has(id): some[id] = null
		if not some.is_empty(): d[part] = some
	return d


## These run on by themselves, and it is enough to hear of them now and then.
const SLOW: Array[String] = ["dish", "spin", "open", "port", "lock", "tender", "raised", "print_left", "intake", "power", "sleds", "belt", "dug", "me", "hauler", "wheels", "fire", "turn", "pot", "voyage", "home", "heart"]
static func can_wait(d: Dictionary, known: Dictionary) -> bool:
	for part: String in d:
		if part == "items":
			for id: String in d.items:
				var now: Variant = d.items[id]; var was: Variant = known.items.get(id); if now == null or was == null or now.where != was.where or now.kind == MillLamps.KIND and now.fuel != was.fuel or now.has("steel") and now.steel.get("pins") != was.get("steel", {}).get("pins"): return false
		elif part == "reel":
			if d.reel.by != known.reel.by or d.reel.fast != known.reel.fast or d.reel.minds != known.reel.minds: return false
		elif part == "sleep":
			if ["lies", "willing", "asleep", "span"].any(func(k: String) -> bool: return d.sleep[k] != known.sleep[k]): return false
		elif part == "parasol":
			if d.parasol.held != known.parasol.held or d.parasol.glare.laced != known.parasol.glare.laced or d.parasol.glare.holes != known.parasol.glare.holes or d.parasol.sitter.awake != known.parasol.sitter.awake or d.parasol.nurse.what != known.parasol.nurse.what or d.parasol.nurse.who != known.parasol.nurse.who: return false
		elif part == "sleeve":
			if d.sleeve.ids != known.sleeve.ids or d.sleeve.bears != known.sleeve.bears or d.sleeve.set != known.sleeve.set or d.sleeve.coming.size() != known.sleeve.coming.size(): return false
		elif part == "gate":
			if d.gate.drawn != known.gate.drawn or d.gate.ring.strap != known.gate.ring.strap or d.gate.ring.rider != known.gate.ring.rider or d.gate.ring.posts != known.gate.ring.posts: return false
		elif part == "forty":
			if ["trust", "up", "phase", "stones"].any(func(k: String) -> bool: return d.forty[k] != known.forty[k]): return false
		elif part not in SLOW: return false
	return true


## Take changes into what is known. False if they make no sense.
static func merge(known: Dictionary, d: Variant) -> bool:
	if not d is Dictionary: return false
	for part: Variant in d:
		if not known.has(part) or part in ["rocks", "v"]: return false
		if part not in ["items", "cables"]: known[part] = d[part]; continue
		if not d[part] is Dictionary: return false
		for id: Variant in d[part]:
			if not id is String: return false
			if d[part][id] == null: (known[part] as Dictionary).erase(id)
			else: known[part][id] = d[part][id]
	return true


## Where things are: a code, a place and a turn, eight numbers to each. A thing's code is its number; a loose end of a cable has one
## below nothing.
static func end_code(c: int, e: int) -> int: return -1 - (c * 2 + e)
static func add_move(f: PackedFloat32Array, code: int, t: Transform3D) -> void: var q := t.basis.get_rotation_quaternion(); f.append_array([code, t.origin.x, t.origin.y, t.origin.z, q.x, q.y, q.z, q.w])
static func moves_in(f: Variant) -> Dictionary:
	var out := {}; if not f is PackedFloat32Array or f.size() % 8 != 0 or f.size() > 8 * 64: return out
	for k in range(0, f.size(), 8):
		var q := Quaternion(f[k + 4], f[k + 5], f[k + 6], f[k + 7]); var p := Vector3(f[k + 1], f[k + 2], f[k + 3])
		if is_finite(f[k]) and absf(f[k]) < 1.0e6 and place(p) and turned(q): out[int(f[k])] = Transform3D(Basis(q.normalized()), p)
	return out


## Sounds as they are passed on: which, where, how loud, how high and how far they carry.
static func sounds_in(list: Variant) -> Array:
	return (list as Array).filter(func(s: Variant) -> bool: return s is Array and s.size() == 5 and s[0] is String and (s[0] as String).is_valid_identifier() and (s[0] as String).length() < 24 and place(s[1]) and num(s[2]) and num(s[3]) and s[3] > 0.05 and s[3] < 8.0 and num(s[4]) and s[4] > 0.0) if list is Array and list.size() <= 200 else []
