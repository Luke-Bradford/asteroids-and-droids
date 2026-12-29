class_name MillOver
extends RefCounted
## Over to Long Tom and back by the ship's beam, or to a berth, which stands still and is the easier for it. Of the first: seen from the ship that turns; to whoever has hold of it, it stands still and the sky
## goes round. So one is turned with it on the way in, until the two are the same, and only then are places told from inside. Rules only.

const NOT := 0
const OUT := 1
const HOME := 2
## Seconds to get there, how many more it may be so as to come in when it lies less than a quarter turn over, and how long the turning takes.
const TAKES := 40.0
const MORE := 26.0
const TURNS := 12.0
## Where hands take hold, from the still point; and off the ship's side, where the beam has one as it has anybody.
const HOLD := Vector3(-4.6, -1.0, 0)
const GATE := Vector3(MillJets.LANE, 8.0, MillGround.PORT)

var on := NOT
var age := 0.0
var takes := TAKES
## What stands still at the other end, or null for Long Tom, which does not.
var berth: MillBerth
var _from := Vector3.ZERO
var _going := Vector3.ZERO
## How it lay at the start of the way home.
var _lay := 0.0


## Between two places, and leaving and coming so fast, over `long` seconds. `u` is how much of that is gone.
static func _between(a: float, av: float, b: float, bv: float, long: float, u: float) -> float:
	var c := u * u; var d := c * u; return a * (2.0 * d - 3.0 * c + 1.0) + av * long * (d - 2.0 * c + u) + b * (3.0 * c - 2.0 * d) + bv * long * (d - c)


## Set out from a place off the ship.
func out(t: MillTurn, from: Vector3, going: Vector3, to_berth: MillBerth = null) -> void:
	on = OUT; age = 0.0; _from = from; _going = going; berth = to_berth; takes = berth.takes if berth != null else TAKES; if berth != null: return
	while takes < TAKES + MORE and absf(wrapf(t.angle + t.fast * takes, -PI, PI)) > PI * 0.5 and t.fast > 0.0: takes += 0.25


## Set out from somewhere in Long Tom, or fallen from it, told from inside.
func home(t: MillTurn, from: Vector3, going: Vector3, from_berth: MillBerth = null) -> void:
	berth = from_berth; if berth != null: on = HOME; age = 0.0; _from = berth.outward(from); _going = berth.lies * going; _lay = 0.0; takes = berth.takes; return
	var o := t.outside(from, going); on = HOME; age = 0.0; _from = MillTurn.PLACE + o[0]; _going = o[1]; _lay = wrapf(t.lies(from), -PI, PI); takes = TAKES


func leave() -> void: on = NOT; age = 0.0


## Where one is now, as the ship sees it.
func at(t: MillTurn) -> Vector3:
	if on == NOT: return _from
	var u := clampf(age / takes, 0.0, 1.0); var to := GATE; var by := Vector3.ZERO
	if berth != null: return _by(GATE if on == HOME else berth.outward(berth.at + berth.porch), u)
	if on == OUT: var a := Basis(Vector3.BACK, t.angle + t.fast * (takes - age)); to = MillTurn.PLACE + a * HOLD; by = a * (Vector3(-HOLD.y, HOLD.x, 0) * t.fast)
	var p := Vector3.ZERO; for k in 3: p[k] = _between(_from[k], _going[k], to[k], by[k], takes, u)
	return p


## The way to or from a berth, past whatever has to be gone round, with no corner in it.
func _by(to: Vector3, u: float) -> Vector3:
	var all: Array = [[_from, 0.0, _going]]; var mids := berth.by.duplicate(); if on == HOME: mids.reverse()
	for m: Array in mids: all.append([m[0], m[1] if on == OUT else 1.0 - float(m[1]), Vector3.ZERO])
	all.append([to, 1.0, Vector3.ZERO]); for k in range(1, all.size() - 1): all[k][2] = (all[k + 1][0] - all[k - 1][0]) / ((all[k + 1][1] - all[k - 1][1]) * takes)
	var n := 1; while n < all.size() - 1 and u > all[n][1]: n += 1
	var a: Array = all[n - 1]; var b: Array = all[n]; var part: float = b[1] - a[1]; var p := Vector3.ZERO; for k in 3: p[k] = _between(a[0][k], a[2][k], b[0][k], b[2][k], part * takes, (u - a[1]) / part)
	return p


## How one lies, on the way: turned along with whatever that is.
func turned(t: MillTurn) -> Basis:
	if on == NOT: return Basis.IDENTITY
	if berth == null: return Basis(Vector3.BACK, roll(t))
	if not berth.turns: return Basis.IDENTITY
	var u := clampf(age / TURNS, 0.0, 1.0) if on == HOME else clampf((age - takes + TURNS) / TURNS, 0.0, 1.0); u = u * u * (3.0 - 2.0 * u); if on == HOME: u = 1.0 - u
	return Basis(Quaternion.IDENTITY.slerp(berth.lies.get_rotation_quaternion(), u))


## How far one is turned, about the line it turns about.
func roll(t: MillTurn) -> float:
	if berth != null: return 0.0
	if on == OUT:
		var u := (age - takes + TURNS) / TURNS; return _between(0.0, 0.0, wrapf(t.angle + t.fast * (takes - age), -PI, PI), t.fast, TURNS, clampf(u, 0.0, 1.0)) if u > 0.0 else 0.0
	return _between(_lay, t.fast, 0.0, 0.0, TURNS, minf(1.0, age / TURNS)) if on == HOME else 0.0


## A moment on.
func step(t: MillTurn, dt: float) -> Vector3:
	if on == NOT: return _from
	age = minf(takes, age + dt); return at(t)
func done() -> bool: return on != NOT and age >= takes
