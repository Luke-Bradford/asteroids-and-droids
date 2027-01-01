class_name MillJets
extends RefCounted
## Getting about outside, where nothing falls and nothing is in reach: a little gas to push with, and being brought home by the ship. No
## pictures here. Each droid has its own.

## What a full bottle changes a droid's pace by, all told, metres a second; how hard its jets push, and how fast they are for going.
## 0.9 kg of cold nitrogen, let out at about 650 m/s, behind 75 kg.
const FULL := 8.0
const PUSH := 1.6
const PACE := 4.2  # faster than a droid can jump, or the jets would do nothing for one that has just leapt
## What draws a droid home slows it to this before it lets go of it.
const LETS := 2.4
## How much of that a second it takes on beside either way out, and how near it has to be.
const FILLS := 3.2
const BESIDE := 3.6
## Where the bottles stand that it is taken from, and which way each faces: by the port, and in the crew's lock.
const FILLERS: Array = [[Vector3(18.5, 0, 16.75), -90.0], [Vector3(17.2, 0, 116.96), 180.0]]
## How a droid is brought: not at all, by the beam that draws the ore, or on the end of a line. How fast, and how quickly it gets so.
const NOT := 0
const BEAM := 1
const LINE := 2
## Or over to Long Tom, or back from it, which is MillOver's business.
const OVER := 3
const DRAWS := 11.0
const WINDS := 5.5
const GAINS := 4.5
## How far out from the ship's side it is drawn along, clear of all that stands on the deck, and how far off any rock.
const LANE := 42.0
const CLEAR := 7.0
## How high over the edge of the deck it comes in.
const OVER_RAIL := 2.3

var gas := FULL
## How hard the jets blew just now, 0 to 1, and which way they push.
var hiss := 0.0
var way := Vector3.ZERO
var brought := NOT
var _in := false


## Going so, and asked to go that way: how fast it goes now. `share` is how much of what the jets move is the droid itself.
func burn(going: Vector3, want: Vector3, share: float, dt: float) -> Vector3:
	hiss = 0.0; if gas <= 0.0 or want.length() < 0.05: return going
	way = want.normalized(); var short := way * maxf(PACE, going.dot(way)) - going; var change := short.limit_length(PUSH * share * dt); var cost := change.length() / share
	if cost < 0.00001: return going
	if cost > gas: change *= gas / cost; cost = gas
	gas = maxf(0.0, gas - cost); hiss = clampf(cost / (PUSH * dt), 0.0, 1.0); return going + change


static func fills_at(p: Vector3) -> bool: return FILLERS.any(func(f: Array) -> bool: return p.distance_to(f[0] + Vector3(0, 0.8, 0)) < BESIDE)
func fill(dt: float) -> void: gas = minf(FULL, gas + FILLS * dt)


func bring(beam: bool) -> void: brought = BEAM if beam else LINE; _in = false
func leave() -> void: brought = NOT


## Brought along, from a place and going so, to where it is to stand: how fast it goes now. Out from the ship's side first, then along it and round
## whatever lies between, each a middle and how far round it, and in at the end.
func drawn(p: Vector3, going: Vector3, to: Vector3, lumps: Array[Vector4], dt: float) -> Vector3:
	var gate := Vector3(LANE, clampf(to.y + 4.0, 3.0, 12.0), to.z); var fast := DRAWS if brought == BEAM else WINDS
	if not _in and (p.distance_to(gate) < 3.0 or p.distance_to(to) < 6.0): _in = true
	var aim := to if _in else gate
	if not _in and p.x < LANE - 4.0: aim = Vector3(LANE, p.y, p.z)
	elif not _in:
		for l in lumps: aim = _round_it(p, gate, Vector3(l.x, l.y, l.z), l.w + CLEAR); if aim != gate: break
	if _in and p.distance_to(to) < 0.5: brought = NOT; return going.limit_length(1.0)
	# In over the rail, and only then down.
	if _in: aim.y += minf(OVER_RAIL, maxf(0.0, Vector2(p.x - to.x, p.z - to.z).length() - 0.4) * 1.4)
	var off := aim - p
	var pace := minf(fast, sqrt(2.0 * GAINS * 0.5 * off.length()) + 0.4) if _in or aim == gate or p.x < LANE - 4.0 else fast
	return going.move_toward(off.normalized() * pace, GAINS * dt)


## Where to make for, to pass a round thing on the way.
static func _round_it(p: Vector3, to: Vector3, middle: Vector3, wide: float) -> Vector3:
	var d := to - p; var t := (middle - p).dot(d) / maxf(d.length_squared(), 0.0001); if t <= 0.0 or t >= 1.0: return to
	var by := p + d * t - middle; if by.length() >= wide: return to
	var side := by.normalized() if by.length() > 0.5 else d.cross(Vector3.UP).normalized() if absf(d.normalized().y) < 0.9 else Vector3.RIGHT
	# Already close in: straight along its side.
	var out := p - middle; if out.length() < wide * 1.15: var along := (side - out.normalized() * side.dot(out.normalized())).normalized(); return p + (along + out.normalized() * clampf((wide * 1.1 - out.length()) * 0.3, 0.0, 1.5)) * 20.0
	return middle + side * wide * 1.12
