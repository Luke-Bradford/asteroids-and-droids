class_name MillFloat
extends RefCounted
## Getting about where nothing falls. Within reach of anything the hands take you where you look, and never let you past that reach
## unless you push off. Out of reach you go on as you were going, and nothing you do changes that but a push or a throw. The tender's line can be held, and gone along either way, whether or not
## there is weight.

## How far hands reach for a hold, metres from the middle of the body.
const REACHES := 1.15
## Metres a second by hand over anything, along the line, and off from it: at ease and in a hurry.
const BY_HAND := Vector2(2.2, 3.4)
const ALONG := Vector2(3.0, 4.8)
const PUSH := 3.2
## What a droid weighs. Whatever it holds has to be got moving and stopped with it.
const BODY := 75.0
## How far the eye is from the line, and a climber's feet.
const OFF := 0.44
const UNDER := 0.11
## How far apart the hands take hold.
const GRIPS := 0.80
## Adrift and as good as still for so long, a droid is lost.
const STRANDED := 7.0
## Seconds something heavy may lag far behind the hands, with no weight, before they lose it.
const CLINGS := 4.0
const CREEPS := 0.25

var game: MillGame
## Where on the line the hands are, metres from the ship, or -1.
var on := -1.0
## How fast along it.
var pace := 0.0
## Something is in reach to take hold of, and nothing falls.
var near := false
## How far what is held is from where the hands want it.
var lags := Vector3.ZERO
var _way := 1.0
## How long hands keep off after a push, and how long it has been going nowhere.
var _off := 0.0
var _idle := 0.0
var _settles := 0.0
var _feels := PhysicsShapeQueryParameters3D.new()


func _init(g: MillGame) -> void: game = g; var s := SphereShape3D.new(); s.radius = REACHES; _feels.shape = s; _feels.collision_mask = 1


## Does nothing fall at the middle of this body?
func loose() -> bool: return at_loose(middle())
func at_loose(p: Vector3) -> bool: return game.sim.tender.adrift(game.sim, p)
func middle() -> Vector3: return game.body.position + (game.climb.frame.y * MillClimb.HIGH if game.climbing() else Vector3(0, 0.75, 0))
func stranded() -> bool: return _idle > STRANDED


## How quickly hands bring it to the pace asked for: a load is slow to get going and to stop, but never gets away from them.
func _firmly() -> float: return 6.0 * maxf(_share(), 0.45)
## How much of what it could do alone a body does with what it holds. Two that hold it have half of it each.
func _share() -> float: return BODY / (BODY + (float((game.things[game.carrying] as MillItem).mass) * (0.5 if game.net != null and game.net.both(game.carrying) else 1.0) if game.carrying >= 0 else 0.0))


## Off the line at a right angle to it, as near to up as that goes.
static func side(t: float) -> Vector3: var d := MillTender.along(t); return (Vector3.UP - d * d.y).normalized()


## The metre of the line that is looked at, or -1, and how far from the middle of the eye it is in `off`.
func seen(p: Vector3, way: Vector3, far: float) -> float:
	if on >= 0.0 or p.x < MillRock.OUT_X: return -1.0
	var t := MillTender.nearest(p); if MillTender.line(t).distance_to(p) > far: return -1.0
	var best := -1.0; var least := 0.22
	for k in range(-12, 13):
		var u := clampf(t + k * 0.2, MillTender.ENDS.x, MillTender.ENDS.y); var q := MillTender.line(u); var ahead := (q - p).dot(way); if ahead < 0.05 or ahead > far: continue
		var wide := (p + way * ahead).distance_to(q); if wide < least: least = wide; best = u
	return best


func take(t: float) -> void:
	on = clampf(t, MillTender.ENDS.x, MillTender.ENDS.y); _settles = 0.35; _idle = 0.0; pace = game.body.velocity.dot(MillTender.along(on)); var look := -game.camera.global_basis.z
	_way = 1.0 if look.dot(MillTender.along(on)) > -0.1 else -1.0; game.air.at("grab", MillTender.line(on), 0.5, 0.7)


## Let go of the line, going so fast.
func leave(going := Vector3.ZERO) -> void:
	if on < 0.0: return
	on = -1.0; _off = 0.5; game.body.velocity = going; if game.climbing(): game.climb.grips = false; game.climb._free = 0.3


## Somebody comes to: on the line, if that is where they were.
func woke() -> void:
	on = -1.0; pace = 0.0; _idle = 0.0; _off = 0.0; var p := middle(); if p.x < MillRock.OUT_X + 4.0: return
	var t := MillTender.nearest(p); if t > MillTender.ENDS.x and MillTender.line(t).distance_to(p) < 1.0: take(t); _settles = 0.0


## Where another droid comes to when this one hangs out here: on the line, a little way from it.
func berth() -> Vector3:
	var t := MillTender.nearest(middle()); t += 1.8 if t < MillTender.ENDS.y - 4.0 else -1.8; return MillTender.line(t) + side(t) * OFF - Vector3(0, MillGame.EYE, 0)


## What is held and lags behind, caught on something or only slow to follow, holds the body back. Hands do not lose it for that.
func _held_back() -> void:
	if game.carrying < 0 or not game._burdened(): return
	var b := game.body; var way := lags.normalized(); b.velocity -= way * maxf(0.0, b.velocity.dot(way)) * clampf((lags.length() - 0.4) / 0.6, 0.0, 1.0)


## Along the line, for whichever body it is.
func climb_along(go: Vector2, hurry: bool, hop: bool, dt: float) -> void:
	var b := game.body; var d := MillTender.along(on); var look := -game.camera.global_basis.z; if absf(look.dot(d)) > 0.2: _way = signf(look.dot(d))
	if hop: leave(look * PUSH * _share() if loose() else Vector3.ZERO); return
	pace = lerpf(pace, -go.y * _way * (ALONG.y if hurry else ALONG.x) * lerpf(1.0, _share(), 0.45), 1.0 - exp(-dt * 6.0 * _share())); on += pace * dt
	# At either end there is something better to stand on or hold to.
	if on <= MillTender.ENDS.x and pace < -0.2: on = MillTender.ENDS.x; pace = 0.0; leave(Vector3(-0.6, 0, 0)); return
	if on >= MillTender.ENDS.y: on = MillTender.ENDS.y; if pace > 0.4: pace = 0.0; leave((d + Vector3.UP * 0.6).normalized() * 0.9 * _share()); return
	on = maxf(on, MillTender.ENDS.x); var up := side(on); var to := MillTender.line(on) + up * UNDER
	if game.climbing(): game.climb.grips = true; game.yaw = game.climb._lean(up, 1.0 - exp(-dt * 9.0), game.yaw); game.climb._set_ball()
	else: to = MillTender.line(on) + up * OFF - Vector3(0, MillGame.EYE, 0)
	_settles -= dt; var was := b.position; b.position = to if _settles <= 0.0 else b.position.lerp(to, 1.0 - exp(-dt * 14.0)); b.velocity = (b.position - was) / dt


## Where the two hands are on it: each stays where it took hold until the body has gone by.
func hands() -> Array[Vector3]:
	var t := on + 0.28 * _way; return [MillTender.line(snappedf(t, GRIPS)), MillTender.line(snappedf(t + GRIPS * 0.5, GRIPS) - GRIPS * 0.5)]


## On two legs with nothing under them.
func drift(go: Vector2, hurry: bool, hop: bool, dt: float) -> void:
	var b := game.body; var look := Basis(Vector3.UP, game.yaw) * Basis(Vector3.RIGHT, game.pitch); feel(dt); b.motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	if near and hop: b.velocity = look * Vector3.FORWARD * maxf(PUSH * _share(), 0.9); _off = 0.8; game.air.at("pad1", b.position, 0.3, 0.8, 5.0)
	elif near and _off <= 0.0: var want := look * Vector3(go.x, 0, go.y) * (BY_HAND.y if hurry else BY_HAND.x) * lerpf(1.0, _share(), 0.75); b.velocity = b.velocity.lerp(want + MillTender.guided(b.position, want), 1.0 - exp(-dt * _firmly())); _keep_hold(dt)
	_held_back(); b.move_and_slide()


## The same for six feet that have hold of nothing.
func paddle(go: Vector2, dt: float) -> void:
	if game.climb.grips or game.climb._free > 0.0 or not near or not loose() or go.length() < 0.05: return
	var b := game.body; b.velocity = b.velocity.lerp(game.camera.global_basis * Vector3(go.x, 0, go.y) * BY_HAND.x, 1.0 - exp(-dt * _firmly())); _keep_hold(dt)


## Hands do not carry a body further than they reach.
func _keep_hold(dt: float) -> void:
	var b := game.body; var space := game.get_world_3d().direct_space_state; var held := space.get_rest_info(_feels); if held.is_empty(): return
	_feels.transform.origin = middle() + b.velocity * (dt * 4.0); if _within(_feels.transform.origin) or not space.intersect_shape(_feels, 1).is_empty(): return
	var out := (middle() - (held.point as Vector3)).normalized(); b.velocity -= out * (maxf(0.0, b.velocity.dot(out)) + 0.15)


## Inside the tender there is always a strap or a wall to be had, so nobody hangs in the middle of her for good.
static func _within(p: Vector3) -> bool: return MillTender.INSIDE.has_point(p - MillTender.AT)


## Is there anything to take hold of?
func feel(dt: float) -> void:
	_off -= dt; _feels.transform = Transform3D(Basis.IDENTITY, middle()); near = _within(middle()) or not game.get_world_3d().direct_space_state.intersect_shape(_feels, 1).is_empty()
	_idle = _idle + dt if not near and game.body.velocity.length() < CREEPS else 0.0


## Throw a thing with nothing to stand on, and you go the other way.
func recoil(going: Vector3, mass: float) -> void: if on < 0.0 and loose() and not near: game.body.velocity -= going * mass / BODY
