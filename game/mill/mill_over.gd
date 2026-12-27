class_name MillOver
extends RefCounted
## Over to Long Tom and back by the ship's beam, or to the Kettle, which stands still and is the easier for it. Of the first: seen from the ship that turns; to whoever has hold of it, it stands still and the sky
## goes round. So one is turned with it on the way in, until the two are the same, and only then are places told from inside. Rules only.

const NOT := 0
const OUT := 1
const HOME := 2
## Seconds to get there, how many more it may be so as to come in when it lies less than a quarter turn over, and how long the turning takes.
const TAKES := 40.0
const MORE := 26.0
const TURNS := 12.0
const SHORTER := 32.0
## Where hands take hold, from the still point; and off the ship's side, where the beam has one as it has anybody.
const HOLD := Vector3(-4.6, -1.0, 0)
const GATE := Vector3(MillJets.LANE, 8.0, MillGround.PORT)

var on := NOT
var age := 0.0
var takes := TAKES
## Is it the Kettle at the other end?
var still := false
var _from := Vector3.ZERO
var _going := Vector3.ZERO
## How it lay at the start of the way home.
var _lay := 0.0


## Between two places, and leaving and coming so fast, over `long` seconds. `u` is how much of that is gone.
static func _between(a: float, av: float, b: float, bv: float, long: float, u: float) -> float:
	var c := u * u; var d := c * u; return a * (2.0 * d - 3.0 * c + 1.0) + av * long * (d - 2.0 * c + u) + b * (3.0 * c - 2.0 * d) + bv * long * (d - c)


## Set out from a place off the ship.
func out(t: MillTurn, from: Vector3, going: Vector3, to_kettle := false) -> void:
	on = OUT; age = 0.0; _from = from; _going = going; still = to_kettle; takes = SHORTER if still else TAKES; if still: return
	while takes < TAKES + MORE and absf(wrapf(t.angle + t.fast * takes, -PI, PI)) > PI * 0.5 and t.fast > 0.0: takes += 0.25


## Set out from somewhere in Long Tom, or fallen from it, told from inside.
func home(t: MillTurn, from: Vector3, going: Vector3, from_kettle := false) -> void:
	still = from_kettle; if still: on = HOME; age = 0.0; _from = MillKettle.outward(from); _going = MillKettle.LIES * going; _lay = 0.0; takes = SHORTER; return
	var o := t.outside(from, going); on = HOME; age = 0.0; _from = MillTurn.PLACE + o[0]; _going = o[1]; _lay = wrapf(t.lies(from), -PI, PI); takes = TAKES


func leave() -> void: on = NOT; age = 0.0


## Where one is now, as the ship sees it.
func at(t: MillTurn) -> Vector3:
	if on == NOT: return _from
	var u := clampf(age / takes, 0.0, 1.0); var to := GATE; var by := Vector3.ZERO
	if on == OUT and still: to = MillKettle.outward(MillKettle.AT + MillKettle.PORCH)
	elif on == OUT: var a := Basis(Vector3.BACK, t.angle + t.fast * (takes - age)); to = MillTurn.PLACE + a * HOLD; by = a * (Vector3(-HOLD.y, HOLD.x, 0) * t.fast)
	var p := Vector3.ZERO; for k in 3: p[k] = _between(_from[k], _going[k], to[k], by[k], takes, u)
	return p


## How far one is turned, about the line it turns about.
func roll(t: MillTurn) -> float:
	if still: return 0.0
	if on == OUT:
		var u := (age - takes + TURNS) / TURNS; return _between(0.0, 0.0, wrapf(t.angle + t.fast * (takes - age), -PI, PI), t.fast, TURNS, clampf(u, 0.0, 1.0)) if u > 0.0 else 0.0
	return _between(_lay, t.fast, 0.0, 0.0, TURNS, minf(1.0, age / TURNS)) if on == HOME else 0.0


## A moment on.
func step(t: MillTurn, dt: float) -> Vector3:
	if on == NOT: return _from
	age = minf(takes, age + dt); return at(t)
func done() -> bool: return on != NOT and age >= takes
