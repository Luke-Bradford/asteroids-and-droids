class_name MillReel
extends RefCounted
## The line that is carried: on its reel on the deck, in somebody's hand, or made fast to whatever it was taken to. No pictures here.

## Where the reel stands on the deck, what a hand takes the end from, and the eye the line leaves by. The eye is at the tip of a jib, out
## where the deck pulls no longer: who pushes off from there goes straight.
const AT := Vector3(26.4, 0, 68.0)
const GRIP := AT + Vector3(-0.30, 1.02, 0)
const EYE := Vector3(38.5, 4.2, 68.0)
static var JIB := MillSpan.new(AT + Vector3(0.10, 1.50, 0), EYE)
## Past here a droid is over the side.
const OVER := 30.0
## How much there is of it, and how fast the spring in the reel takes back a loose end, metres a second.
const LONG := 130.0
const RUNS := 9.0
## Within how far of it the ship hears its droids.
const HEARS := 18.0
## What whoever stands at the reel does while somebody else has the end: lets it run out, holds it, or winds it in, so many metres a
## second and to how near.
const RUNS_OUT := 0
const HOLDS := 1
const HAULS := 2
const WINDS := 2.4
const HOME := 1.6
## How soon whoever is held or wound in stops swinging about the jib, a part of it a second: they draw their weight in to the line.
const STEADIES := 1.5
## How far it hangs out of true for each metre there is of it, when it is fast at both ends.
const SLACK := 0.012

## Whose hand it is in: 0 or 1, or -1.
var by := -1
## Made fast, to which rock. Its end, when nobody has it: loose, that is on its way home.
var fast := false
var rock := 0
var end := EYE
## What is being done at the reel, and how much line that leaves out.
var minds := RUNS_OUT
var stop := LONG
## Where whoever has it has it, as last heard.
var hand := EYE


func is_home() -> bool: return by < 0 and not fast and end == EYE


## Take the end, off the reel or off what it is fast to. Why not, or nothing.
func take(who: int) -> String:
	if by >= 0: return "Somebody has it."
	if not fast and not is_home(): return "It is running in."
	by = who; fast = false; minds = RUNS_OUT; return ""


## Let go of, at a place.
func let_go(p: Vector3) -> void: by = -1; fast = false; end = p; minds = RUNS_OUT


## A hard pull from the deck opens the grip at the far end. Why not, or nothing.
func call_in() -> String:
	if not fast: return "There is nothing to call in."
	fast = false; return ""


## Why not, or nothing.
func make_fast(p: Vector3, k: int) -> String:
	if by < 0: return "It is on the reel."
	if EYE.distance_to(p) > LONG: return "It does not reach."
	by = -1; fast = true; rock = k; end = p; minds = RUNS_OUT; return ""


## Somebody at the reel holds it, winds it in, or lets it run. Why not, or nothing.
func mind(who: int, what: int) -> String:
	if by < 0 or by == who: return "There is nobody on the end of it."
	if what < RUNS_OUT or what > HAULS: return "That is nothing it does."
	if minds == RUNS_OUT: stop = clampf(EYE.distance_to(hand), HOME, LONG)
	minds = what; return ""


## Where it runs, `hand` being where whoever holds it has it. Nothing while it is on the reel.
func span(hand: Vector3) -> MillSpan:
	if is_home(): return null
	var to := hand if by >= 0 else end; return MillSpan.new(EYE, to, Vector3(0, -SLACK * EYE.distance_to(to), 0) if fast else Vector3.ZERO)


## Going so at a place with the end in hand: how fast it leaves one going. It gives nothing past its end, and draws back what is over. While somebody
## minds it, they are eased to a stop where it ends, and not sent sailing on by the pull.
func held(p: Vector3, going: Vector3, dt: float) -> Vector3:
	if by < 0: return going
	var most := stop if minds != RUNS_OUT else LONG; var out := p - EYE; var far := out.length(); if far < most: return going
	out /= far; var was := going.dot(out); var now := lerpf(minf(was, 0.0), -minf((far - most) * 1.5, WINDS * 1.25), minf(1.0, dt * 6.0)); if minds == RUNS_OUT: return going + out * (minf(was, now) - was)
	return out * now + (going - out * was) * maxf(0.0, 1.0 - dt * STEADIES)


func step(dt: float) -> void:
	if by < 0 and not fast and end != EYE: end = end.move_toward(EYE, RUNS * dt)
	if by >= 0 and minds == HAULS: stop = maxf(HOME, minf(stop, EYE.distance_to(hand) + 0.5) - WINDS * dt)


## Does the ship hear a droid at this place, for being near it?
func heard(p: Vector3) -> bool:
	if p.x < OVER: return false
	if by >= 0: return p.distance_to(EYE) < LONG + 2.0
	var s := span(end); return s != null and p.distance_to(s.at(s.nearest(p))) < HEARS


func save() -> Dictionary: var e := EYE if by >= 0 else end; return {"by": by, "minds": minds, "stop": snappedf(stop, 0.1) if minds != RUNS_OUT else LONG, "fast": fast, "rock": rock, "end": [e.x, e.y, e.z]}


## Does this part of a save make sense? Nothing in it is trusted.
static func sound(d: Variant) -> bool:
	if not d is Dictionary or not d.get("fast") is bool or not MillSim._num(d.get("rock")) or d.rock != floorf(d.rock) or d.rock < 0 or d.rock >= MillBelt.ROCKS.size() or not MillSim._num(d.get("by")) or d.by not in [-1, 0, 1, -1.0, 0.0, 1.0] or (d.fast and d.by >= 0) or not MillSim._num(d.get("minds")) or d.minds not in [0, 1, 2, 0.0, 1.0, 2.0] or not MillSim._num(d.get("stop")): return false
	var e: Variant = d.get("end"); return e is Array and e.size() == 3 and e.all(MillSim._num) and Vector3(e[0], e[1], e[2]).distance_to(EYE) <= LONG + 0.01


## Read from a file, what was in somebody's hand or loose is on the reel again. Told by the ship as it goes, it is as it is.
func restore(d: Dictionary, live := false) -> void:
	minds = int(d.minds) if live else RUNS_OUT; stop = clampf(d.stop, HOME, LONG); by = int(d.by) if live else -1; fast = d.fast; rock = int(d.rock); end = Vector3(d.end[0], d.end[1], d.end[2]) if fast or live else EYE
