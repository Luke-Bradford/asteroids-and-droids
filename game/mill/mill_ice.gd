class_name MillIce
extends RefCounted
## Ice that walks. Where there is no air ice never melts: what is warm lets it go as vapour, and what is colder in the same open space takes
## it. Driven off in a hurry it settles on all that is cold, and by a little warmth it goes to the coldest there is. Rooms, the ways between them, and the faces in them that ice can sit on: how warm each is, and how many kilograms are on it. It knows
## nothing of any one place and has no pictures. See docs/superpowers/specs/2026-12-27-the-cold.md.
##
## Vapour settles between faces in thousandths of a second and ice moves in hours, so it is not followed from moment to moment: each step finds
## the pressure at which what is given off and what is taken up agree, with every face as warm as that leaves it. Any length of step will do.

## The vapour pressure of ice is PRESSES * exp(-FALLS / T), in pascals: 611 where it melts, 2.6 at 220 K, and next to nothing at 125.
const PRESSES := 3.56e12
const FALLS := 6141.0
const MELTS := 273.16
## Joules a kilogram: to drive ice off, and to melt it.
const LATENT := 2.84e6
const THAWS := 3.34e5
const DENSE := 917.0
## How fast vapour goes through a square metre at one pascal is this over the root of how warm it is, in kilograms a second.
const FLIES := 0.01856
## How warm the vapour itself is taken to be, for how much of it a room holds: kilograms in a cubic metre at a pascal.
const THIN := 0.018 / (8.314 * 220.0)
## Ice laid down faster than this, in metres a second, is white. Slower, and one can see through it.
const CLEAR := 2.0e-7
const OUTSIDE := -1
const SWEEPS := 40
const NEAR := 1.0e-4


## Something ice can sit on. `holds` is joules a kelvin, `leaks` watts a kelvin to whatever is behind it, which is as warm as `behind`.
class Face:
	var room := 0
	var area := 1.0
	var warm := 125.0
	var ice := 0.0
	var wet := 0.0
	var white := 0.0
	var holds := 1.0e5
	var leaks := 0.0
	var behind := 125.0
	## Watts being put into it. Whoever does that says so before each step.
	var heat := 0.0
	## Kilograms a second that it gave off in the last step; less than nothing if it took them.
	var gives := 0.0
	func thick() -> float: return (ice + wet) / (area * DENSE)


class Room:
	var size := 30.0
	var presses := 0.0
	var faces: Array[Face] = []
	var ways: Array[Way] = []


## From one room to another, or to OUTSIDE. `on` is the face round it, if it can grow shut, and `half` how thick that must be to close it.
class Way:
	var a := 0
	var b := 0
	var area := 1.0
	var open := 1.0
	var on: Face = null
	var half := 0.5
	## Kilograms a second from a to b in the last step.
	var flows := 0.0
	func gap() -> float: var u := 1.0 if on == null else maxf(0.0, 1.0 - on.thick() / half); return area * open * u * u


var rooms: Array[Room] = []
var faces: Array[Face] = []
var ways: Array[Way] = []
## Kilograms gone out into the dark.
var lost := 0.0


func room(size: float) -> int: var r := Room.new(); r.size = size; rooms.append(r); return rooms.size() - 1


func face(where: int, area: float, warm := 125.0, ice := 0.0) -> Face:
	var f := Face.new(); f.room = where; f.area = area; f.warm = warm; f.behind = warm; f.ice = ice; faces.append(f); rooms[where].faces.append(f); return f


func way(a: int, b: int, area: float, open := 1.0) -> Way:
	var w := Way.new(); w.a = a; w.b = b; w.area = area; w.open = open; ways.append(w); rooms[a].ways.append(w)
	if b != OUTSIDE: rooms[b].ways.append(w)
	return w


static func pressure(warm: float) -> float: return PRESSES * exp(-FALLS / warm)
## All there is, wherever it has got to.
func total() -> float:
	var kg := lost
	for f in faces: kg += f.ice + f.wet
	for r in rooms: kg += r.presses * r.size * THIN
	return kg


## Take so much off a face as it is, in a block. How many kilograms that came to.
func cut(f: Face, kg: float) -> float: var got := minf(maxf(kg, 0.0), f.ice); f.ice -= got; return got


func step(dt: float) -> void:
	var before := total()
	var gaps := PackedFloat64Array(); gaps.resize(ways.size())
	for k in ways.size(): gaps[k] = ways[k].gap() * FLIES / sqrt(220.0); ways[k].flows = gaps[k]
	var was := PackedFloat64Array(); for r in rooms: was.append(r.presses)
	for n in SWEEPS:
		var moved := 0.0
		for k in rooms.size(): var to := _settles(k, was[k], dt); moved = maxf(moved, absf(to - rooms[k].presses) / (maxf(to, rooms[k].presses) + 1.0e-12)); rooms[k].presses = to
		if moved < NEAR: break
	_moves(before, dt)


## The pressure in a room at which what comes and what goes agree, the others being as they are.
func _settles(k: int, before: float, dt: float) -> float:
	var r := rooms[k]; var least := 0.0; var most := before; var holds := r.size * THIN / dt; var through := 0.0; var comes := 0.0
	for w in r.ways: var o := w.b if w.a == k else w.a; var p := rooms[o].presses if o != OUTSIDE else 0.0; through += w.flows; comes += w.flows * p; if w.flows > 0.0: most = maxf(most, p)
	# No face can get warmer in a step than all it is given would make it, and none can press harder than that.
	for f in r.faces: if f.ice + f.wet > 0.0: most = maxf(most, pressure(_bare(f, dt)))
	if most <= 0.0: return 0.0
	var p := clampf(r.presses, 0.0, most)
	for n in 60:
		var off := holds * (before - p) + comes - through * p; var falls := holds + through
		for f in r.faces: var e := _gives(f, p, dt); off += e.x; falls += e.y
		if off > 0.0: least = p
		else: most = p
		var to := p + off / falls if falls > 0.0 else p
		if to <= least or to >= most: to = (least + most) * 0.5
		if absf(to - p) <= NEAR * 0.01 * to + 1.0e-15: return to
		p = to
	return p


## How warm it would be at the end of a step if it gave nothing off.
static func _bare(f: Face, dt: float) -> float: return (f.holds * f.warm + (f.heat + f.leaks * f.behind) * dt) / (f.holds + f.leaks * dt)


## What a face gives off at this pressure, kilograms a second, and how much less for each pascal more.
static func _gives(f: Face, p: float, dt: float) -> Vector2:
	var t := _warms(f, p, dt).x; var a := f.area * FLIES / sqrt(t); var e := a * (pressure(t) - p); var has := (f.ice + f.wet) / dt
	if e >= has: return Vector2(has, 0.0)
	# The more it takes up the warmer it grows, and the less it wants: that is most of what steadies it.
	var stiff := a * LATENT * pressure(t) * FALLS / (t * t); var slack := f.holds / dt + f.leaks; return Vector2(e, a * slack / (slack + stiff) if absf(t - MELTS) > 0.001 else a)


## How warm a face is at the end of a step at this pressure, and how much of it melts in that time (or freezes, below nothing).
static func _warms(f: Face, p: float, dt: float) -> Vector2:
	var at := _left_over(f, MELTS, p, dt) * dt
	if at > 0.0 and f.ice > 0.0:
		if at < f.ice * THAWS: return Vector2(MELTS, at / THAWS)
		return Vector2(_finds(f, p, dt, -f.ice * THAWS / dt), f.ice)
	if at < 0.0 and f.wet > 0.0:
		if -at < f.wet * THAWS: return Vector2(MELTS, at / THAWS)
		return Vector2(_finds(f, p, dt, f.wet * THAWS / dt), -f.wet)
	return Vector2(_finds(f, p, dt, 0.0), 0.0)


## Watts to spare if it were to end the step this warm.
static func _left_over(f: Face, t: float, p: float, dt: float) -> float:
	return f.heat + f.leaks * (f.behind - t) - f.holds * (t - f.warm) / dt - LATENT * minf(f.area * FLIES / sqrt(t) * (pressure(t) - p), (f.ice + f.wet) / dt)


static func _finds(f: Face, p: float, dt: float, more: float) -> float:
	var least := 3.0; var most := 3000.0; var t := f.warm; var slack := f.holds / dt + f.leaks
	for n in 60:
		var off := _left_over(f, t, p, dt) + more
		if off > 0.0: least = t
		else: most = t
		var a := f.area * FLIES / sqrt(t); var press := pressure(t); var stiff := a * LATENT * press * FALLS / (t * t) if a * (press - p) < (f.ice + f.wet) / dt else 0.0
		var to := t + off / (slack + stiff)
		if to <= least or to >= most: to = (least + most) * 0.5
		if absf(to - t) < 1.0e-6: return to
		t = to
	return t


## Everything goes where the pressures say. Whatever the sums left over by a hair is put right in what was taken up, so that none is made or lost.
func _moves(before: float, dt: float) -> void:
	for f in faces:
		var p := rooms[f.room].presses; var w := _warms(f, p, dt); var kg := _gives(f, p, dt).x * dt
		f.ice -= w.y; f.wet += w.y; f.warm = w.x; f.gives = kg / dt
		if kg >= 0.0: var off := minf(kg, f.wet); f.wet -= off; f.ice = maxf(0.0, f.ice - (kg - off))
		elif f.warm >= MELTS: f.wet -= kg
		else: var new := -kg; f.white = (f.white * f.ice + new * float(new / (f.area * DENSE * dt) > CLEAR)) / (f.ice + new); f.ice += new
	for w in ways:
		var pa := rooms[w.a].presses; var pb := rooms[w.b].presses if w.b != OUTSIDE else 0.0; w.flows *= pa - pb
		if w.b == OUTSIDE: lost += w.flows * dt
	var took := 0.0; for f in faces: took += maxf(0.0, -f.gives) * dt
	var over := total() - before
	if took <= 0.0: lost = maxf(0.0, lost - over); return
	for f in faces:
		if f.gives >= 0.0: continue
		var share := over * -f.gives * dt / took
		if f.warm >= MELTS: f.wet = maxf(0.0, f.wet - share)
		else: f.ice = maxf(0.0, f.ice - share)
