class_name MillSleep
extends RefCounted
## Days going by. A droid stands in its stall, says how long, and the ship goes on without it by the very same rules, only in longer
## strides. What needs hands stops, and wakes it. Rules only; MillDream shows it.

const DAY := 86400.0
## Where the stalls stand, along the wall behind the balcony. A droid in one looks out over the hall.
## The last two are slings aboard the Kettle, by her small plant, and look out into her hold. Which way each faces, in degrees.
const STALLS: Array[Vector3] = [Vector3(-5.4, 8.0, 1.2), Vector3(-2.0, 8.0, 1.2), MillKettle.AT + Vector3(47.05, 0.0, -15.42), MillKettle.AT + Vector3(47.05, 0.0, -14.56), Vector3(-1.85, 0.0, 161.30), Vector3(-1.85, 0.0, 162.02),
	MillFire.AT + Vector3(7.2, 0.02, -1.4), MillFire.AT + Vector3(7.2, 0.02, 0.1), MillFire.AT + Vector3(7.2, 0.02, 1.5)]
const FACING: Array[float] = [0.0, 0.0, 90.0, 90.0, -90.0, -90.0, 90.0, 114.0, 82.0]
const HERS := 2
## The last of them are two stools by a bed, for whoever sits with somebody.
const SITS := 4
## And three are the watch's chairs, by the great plant. Whoever looks after her rests there as well as in a stall.
const CHAIRS := 6
const BY_THEM := "Until they wake"
const SPANS: Array[float] = [1.0, 3.0, 10.0]
const NAMES: Array[String] = ["One day", "Three days", "Ten days", "Until the wheels are full", "Until it is green"]
const TILL_THERE := "Until we are there"
const TILL_DRY := "Until her ways are dry"
## Which of them has no length of its own, and the most days it may come to.
const TILL := 3
## And the last is for the garden, which takes a season.
const GREEN := 4
const GREENS := "Something in the garden is ready."
const LONGEST := 60.0
const HER_LONGEST := 200.0
const AWAY_LONGEST := 700.0
const BRIM := "The wheels are full."
## Seconds to a stride: while the lance is cutting, one bite of its; else two minutes.
const NEAR := 1.0
const FAR := 120.0
## And under way, with more than so many days still to go and nothing being cut.
const YEARS := 4.0 * 3600.0
## Whoever lets the days by does it in bits of at least so many seconds, or a whole stride, and looks up between them.
const BIT := 240.0
const LONG_AWAY := 1.0
## What a droid is woken for. The ship says what happened, and then that.
const WAKES: Array[String] = ["shed", "trip", "halted", "backwards", "slipped", "sank", "died", "arrived", "roused"]
const SAID := "I woke you."
## Aboard the Kettle nobody hears what goes on at home. These wake them there, and what is said of each.
const HER_WAKES := {"dry": MillAft.DRY, "full": MillAft.FULL, "arrived": MillVoyage.THERE}
## Seconds H-4 takes over one thing: to find it, fetch it, and see it swallowed.
const CLEARS := 600.0
## What walks about in the dark: how long it must have been dark, and how long between one thing taken and the next.
const DARES := 4.0 * 3600.0
const TAKES := 17.0 * 3600.0
const LIKES: Array[String] = ["Canister", "CableCoil", "PartFuse", "PartRelay"]
const BEARS := 30.0
## It has only so much room for them, and only so many it likes.
const MOST := 14
## Days of light until the shoot is as big as it gets.
const GROWN := 12.0

## Which stall each of the two is in, or -1, and which of them has said it would sleep.
var lies: Array[int] = [-1, -1]
var willing: Array[bool] = [false, false]
## How many droids are aboard, and whether H-4 has been told to stand down. Whoever runs the game says so.
var company := 1
var rests := false
var span := 0
var asleep := false
## Of this sleep: seconds still to go, and days gone.
var left := 0.0
var gone := 0.0
## Why it ended early, or nothing.
var why := ""
var cleared := 0
var moved := 0
## Blocks of ice that K-2 has brought over from the Kettle.
var carried := 0
## Was the hall dark all through it?
var dark := false
## Days of light the garden has had, and days slept in all.
var grown := 0.0
var days := 0.0
var _haul := 0.0
var _dark := 0.0
var _since := 0.0
var _luck := RandomNumberGenerator.new()


func lie(who: int, stall: int) -> String:
	if stall < 0 or stall >= STALLS.size(): return "There is no such stall."
	if lies[who] >= 0: return "You are in it."
	if stall in lies: return "Somebody is in it."
	lies[who] = stall; willing[who] = false; if stool(stall): span = 0
	return ""


## Where a stall stands and which way it faces, along its z.
static func stall(k: int) -> Transform3D: return Transform3D(Basis(Vector3.UP, deg_to_rad(FACING[k])), STALLS[k])
## Is it a stool by somebody's bed, or a chair of the watch's? One sits in either.
static func stool(k: int) -> bool: return k >= SITS and k < CHAIRS
static func chair(k: int) -> bool: return k >= CHAIRS
## Is anybody lying down aboard the Kettle?
func hers() -> bool: return lies.any(func(k: int) -> bool: return k >= HERS and k < SITS)
## Is time going by with somebody on a stool?
func sitting() -> bool: return lies.any(stool)
func longest(s: MillSim) -> float: return 1.0 if sitting() else HER_LONGEST if hers() else AWAY_LONGEST if s.voyage.going() else LONGEST
## Seconds until what the last of them waits for: dry ways, the end of the journey, if there is one, or full wheels.
func till(s: MillSim) -> float: return maxf(0.0, MillForty.WAKING - s.forty.sat) if sitting() else s.kettle.eta() if hers() else s.voyage.left() * DAY if s.voyage.going() else s.wheels.eta(s)
func named(s: MillSim) -> String: return BY_THEM if sitting() else NAMES[span] if span != TILL else TILL_DRY if hers() else TILL_THERE if s.voyage.going() else NAMES[TILL]


## Out of the stall. If anybody slept, everybody is awake.
func rise(who: int) -> String:
	if lies[who] < 0: return "You are on your feet."
	lies[who] = -1; willing[who] = false; if asleep: wake("")
	return ""


func doze(s: MillSim, who: int) -> String:
	if lies[who] < 0: return "You are on your feet."
	if s.belt.going(): return "The ship is under way."
	if span not in may(s): var was := span; span = 0; return "Nothing in the garden is growing." if was == GREEN else "The wheels are not filling." if not s.voyage.going() and not hers() else "Not now."
	willing[who] = true; if range(company).any(func(k: int) -> bool: return lies[k if company > 1 else who] < 0 or not willing[k if company > 1 else who]): return ""
	asleep = true; left = till(s) if sitting() else (longest(s) if span == TILL else HER_LONGEST if span == GREEN else SPANS[span]) * DAY; gone = 0.0; why = ""; cleared = 0; moved = 0; carried = 0; dark = true; _haul = 0.0; _since = 0.0; return ""


func wake(because: String) -> void: asleep = false; left = 0.0; why = because; willing = [false, false]


## How many lengths of sleep there are to choose from: the last only while the wheels are filling, and will be full before it is absurd.
func choices(s: MillSim) -> int: return may(s).size()
## Which lengths of sleep there are just now, from the shortest.
func may(s: MillSim) -> Array[int]:
	if sitting(): return [0]
	var out: Array[int] = [0, 1, 2]; if till(s) < longest(s) * DAY: out.append(TILL)
	if not hers() and not s.voyage.going() and s.garden.eta(s) < HER_LONGEST * DAY: out.append(GREEN)
	return out
## The next longer one, or the next shorter.
func other(s: MillSim, by: int) -> int: var all := may(s); return all[clampi(maxi(0, all.find(span)) + by, 0, all.size() - 1)]
## Days this one will last, as things stand.
func lasts(s: MillSim) -> float: return till(s) / DAY if span == TILL or sitting() else s.garden.eta(s) / DAY if span == GREEN else SPANS[span]


## How far the shoot has got, 0 to 1.
func leaf() -> float: return clampf(grown / GROWN, 0.0, 1.0)


## What goes on whoever is awake.
func step(s: MillSim, dt: float) -> void: if s.working("commons"): grown = minf(GROWN, grown + dt / DAY)


## How much of it to let by at a time. Less than a stride at once, and a year of night takes minutes to work out.
func bit(s: MillSim) -> float: return maxf(BIT, stride(s))
## Let up to so many seconds go by, or until something wakes them, or the lance wants to bite.
func pass_by(s: MillSim, seconds: float) -> void:
	var to := maxf(0.0, left - seconds); s.intake.due = false
	var ripe := s.garden.ripe()
	while asleep and left > to and not s.intake.due:
		var dt := minf(left - to, stride(s)); var from := s.events.size(); s.step(dt); left -= dt; gone += dt / DAY; days += dt / DAY
		if s.working("hall"): dark = false
		_clear(s, dt); _prowl(s, dt)
		for k in range(from, s.events.size()):
			var what: String = s.events[k].what
			if asleep and hers(): (wake(HER_WAKES[what]) if HER_WAKES.has(what) else null); continue
			if asleep and what in WAKES: wake(MillVoyage.THERE if what == "arrived" else "" if what == "roused" and sitting() else SAID) if what != "roused" or sitting() else null
			if asleep and span == TILL and not s.voyage.going() and what == "brim": wake(BRIM)
		if asleep and span == GREEN and s.garden.ripe() > ripe: wake(GREENS)
		if left <= 0.001 and asleep: wake("")
	if not asleep and span not in may(s): span = 0


## How long a stride may be: a bite of the lance, or until the next of what hangs out there comes in.
func stride(s: MillSim) -> float:
	# Nobody aboard the Kettle hears what goes on at home, so it need not be gone into so closely.
	if hers() and not s.intake.cutting(s): return FAR * 4.0
	var pull := s.intake.pull(s); if s.intake.cutting(s): return NEAR
	if (s.voyage.going() and s.voyage.left() > LONG_AWAY or span == GREEN) and s.intake.hung.is_empty(): return YEARS
	if s.intake.hung.is_empty() or pull <= 0.0: return FAR
	var soon := FAR; for h in s.intake.hung: soon = minf(soon, h.left / pull)
	return clampf(soon, NEAR, FAR)


func _clear(s: MillSim, dt: float) -> void:
	if not s.flags.has("hauler") or rests: return
	var bay := ""; for id in MillMap.BAYS: if s.working(id): bay = id; break
	if bay == "": return
	_haul += dt; if _haul < CLEARS: return
	_haul = 0.0
	for n: int in s.items: if s.items[n].where == "world" and MillHauler.wants(s.items[n].kind, s.items[n].at) and s.grind(n, bay): cleared += 1; return


func _prowl(s: MillSim, dt: float) -> void:
	_since += dt; if s.working("hall") or not s.flags.has("hall"): _dark = 0.0; return
	_dark += dt; if _dark < DARES or _since < TAKES or moved >= MOST: return
	_since = 0.0; var best := -1; var most := -1.0
	for n: int in s.items:
		var i: Dictionary = s.items[n]; var at: Vector3 = i.at; if i.where != "world" or i.has("steel") or i.kind == MillTender.PLANT or s.weight(n) > BEARS or at.z > 94.0 or at.z < 0.0 or absf(at.x) > 18.0 or at.distance_to(MillDread.NEST) < 6.0: continue
		var likes := _luck.randf() + 2.0 * float(i.kind in LIKES); if likes > most: most = likes; best = n
	if best >= 0: moved += 1; s.items[best].at = MillDread.NEST + Vector3(_luck.randf_range(-0.8, 0.8), 0.4 + 0.12 * moved, _luck.randf_range(-0.8, 0.8))


## What the ship says of how things stand, to whoever is about to leave it to itself.
func says(s: MillSim) -> String:
	if hers(): return s.kettle.says()
	if sitting(): return "One of them, and one of us. Nobody is to wake alone."
	var out: Array[String] = ["The hall is lit." if s.working("hall") else "The hall is dark."]
	if s.flags.has("open") or s.flags.has("crewlock") or s.flags.has("commons"): out.append("The garden is lit." if s.working("commons") else "The garden is dark.")
	if s.intake.cutting(s) and s.working("intake"): out.append("The lance is at work.")
	if s.wheels.full(): out.append(BRIM)
	elif s.wheels.eta(s) < INF: out.append("The wheels are filling: %s to go." % days_of(s.wheels.eta(s) / DAY))
	elif s.wheels.joined(s): out.append("Nothing is left over for the wheels.")
	if s.voyage.going(): out.append("We are bound for %s: %s to go." % [MillVoyage.NAMES[s.voyage.bound], days_of(s.voyage.left())])
	elif s.fire.lit: out.append("The long fire is burning.")
	elif s.fire.fed(s, 0): out.append("The hoops are cold." if s.fire.ready_hoops() else ("The hoops will not get colder as they are." if s.fire.eta(s) == INF else "The hoops are cold in %s." % days_of(s.fire.eta(s) / DAY)))
	if s.flags.has("hauler") and not rests: out.append("H-4 is at work." if MillMap.BAYS.any(s.working) else "H-4 has nowhere to take anything.")
	return " ".join(out)


static func days_of(d: float) -> String:
	var n := roundi(d); return "%d hours" % maxi(1, roundi(d * 24.0)) if d < 1.5 else "%d days" % n


# --- saving ---------------------------------------------------------------------------------------

func save() -> Dictionary: return {"grown": grown, "days": days, "lies": lies, "willing": willing, "span": span, "asleep": asleep, "left": left, "gone": gone}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not ["grown", "days", "span", "left", "gone"].all(func(k: String) -> bool: return MillSim._num(d.get(k))) or not d.get("asleep") is bool: return false
	if not d.get("willing") is Array or d.willing.size() != 2 or not d.willing.all(func(v: Variant) -> bool: return v is bool): return false
	return d.get("lies") is Array and d.lies.size() == 2 and d.lies.all(func(v: Variant) -> bool: return MillSim._num(v) and v == floorf(v) and v >= -1 and v < STALLS.size()) and (d.lies[0] < 0 or d.lies[0] != d.lies[1])


## Take up what `sound` has passed. From a file everybody wakes on their feet; `live` is a ship that goes on as it is told of.
func restore(d: Dictionary, live := false) -> void:
	grown = clampf(d.grown, 0.0, GROWN); days = maxf(0.0, d.days); span = clampi(int(d.span), 0, GREEN if live else TILL - 1); lies = [-1, -1]; willing = [false, false]; asleep = false; left = 0.0; if not live: return
	for k in 2: lies[k] = int(d.lies[k]); willing[k] = d.willing[k]
	asleep = d.asleep; left = clampf(d.left, 0.0, AWAY_LONGEST * DAY); gone = clampf(d.gone, 0.0, AWAY_LONGEST)
