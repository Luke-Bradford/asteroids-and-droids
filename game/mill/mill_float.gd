class_name MillFloat
extends RefCounted
## Getting about where nothing falls. Within reach of anything the hands take you where you look, and never let you past that reach
## unless you push off. Out of reach you go on as you were going, and nothing you do changes that but a push or a throw. A line can be
## held, and gone along either way, whether or not there is weight: the tender's, the one that is carried, and the jib that leads out to it.

## How far hands reach for a hold, metres from the middle of the body.
const REACHES := 1.15
## Metres a second by hand over anything, along the line, and off from it: at ease and in a hurry.
const BY_HAND := Vector2(2.2, 3.4)
const ALONG := Vector2(3.0, 4.8)
const PUSH := 3.2
## How much faster along the two hundred metres of rope between the still point and the homes.
const QUICK := 1.7
## What a droid weighs. Whatever it holds has to be got moving and stopped with it.
const BODY := 75.0
## How far the eye is from the line, and a climber's feet.
const OFF := 0.44
const UNDER := 0.11
## How far apart the hands take hold.
const GRIPS := 0.80
## How far round a thick line from the top of it each hand lies, in radians.
const ROUND_IT := 0.75
## Adrift and as good as still for so long, with gas and without, or on the way to nowhere for so long without, the ship fetches a droid.
const STRANDED := 20.0
const HELPLESS := 3.0
const SPENT := 12.0
## A walker's feet are magnets. How near steel has to be for them to draw it in, how near they keep it, and how hard, metres a second each second.
const FEET := 0.8
const STANDS := 0.35
const GRIPS_AT := 5.0
## Looking this steeply up or down, whoever pulls itself along by hand does not want its feet to take hold of every sill it goes by.
const STEEP := 0.6
const SOLE := 0.16
## How near the still point the ship can take one from, and how squarely one must look at it to be sent there.
const NIGH := 13.0
const TOWARD := 0.80
## The places there are to be taken to, and where each stands off the ship.
const FAR_SIDE := {"yards": MillTurn.PLACE, "cold": MillKettle.PLACE, "bright": MillParasol.PLACE, "gate": MillGate.PLACE}
## Seconds something may lag far behind the hands before they lose it, where nothing weighs anything or it is heavy: it caught on an edge, no more.
const CLINGS := 4.0
const CREEPS := 0.25

var game: MillGame
## Where on a line the hands are, metres from the ship, or -1, and which line that is.
var on := -1.0
var rope: MillSpan = MillTender.ROPE
## How fast along it.
var pace := 0.0
## Something is in reach to take hold of, and nothing falls.
var near := false
## How far what is held is from where the hands want it.
var lags := Vector3.ZERO
## A walker's feet hold to steel where nothing falls.
var footed := false
## Where feet last held to the ship's own steel out there: where one is brought back to.
var stood := Vector3(24.4, 0.05, MillGround.PORT)
var jets := MillJets.new()
var over := MillOver.new()
var _way := 1.0
var _dry := 0.0
var _snag := 0.0
## How long hands keep off after a push, and how long it has been going nowhere.
var _off := 0.0
var _idle := 0.0
var _settles := 0.0
var _feels := PhysicsShapeQueryParameters3D.new()
var _sole := PhysicsShapeQueryParameters3D.new()


func _init(g: MillGame) -> void: game = g; var s := SphereShape3D.new(); s.radius = REACHES; _feels.shape = s; _feels.collision_mask = 1; var o := SphereShape3D.new(); o.radius = SOLE; _sole.shape = o; _sole.collision_mask = 1; _sole.margin = 0.02


## Does nothing fall at the middle of this body, nor its feet hold it?
func loose() -> bool: return not footed and at_loose(middle())
## Close to a hull hands carry a body no further than they reach, so with something in hand too it is oneself that is pushed off, and not the thing.
## But in the boat, where there is a wall all round, what is light is thrown across her.
func pushes() -> bool: return near and (game._burdened() or not _within(middle()))
func at_loose(p: Vector3) -> bool: return game.sim.tender.adrift(game.sim, p)
func middle() -> Vector3: return game.body.position + (game.climb.frame.y * MillClimb.HIGH if game.climbing() else Vector3(0, 0.75, 0))
## With a line in hand there is always a way back.
func stranded() -> bool: return not tied() and on < 0.0 and not near and loose() and (_idle > (STRANDED if jets.gas > 0.0 else HELPLESS) or _dry > SPENT)


## The steel under a place that magnets would hold to, or nothing. Rock is no use to them, nor the tender's lining.
func steel_under(p: Vector3, far: float) -> bool:
	if _within(p + Vector3(0, 0.75, 0)): return false
	# Felt with a sole and not at a point, which would slip between the bars of a grating.
	var space := game.get_world_3d().direct_space_state; _sole.transform.origin = p + Vector3(0, SOLE + 0.10, 0); _sole.motion = Vector3(0, -far - 0.10, 0); var on_way := space.cast_motion(_sole); if on_way[1] >= 1.0: return false
	_sole.transform.origin += _sole.motion * on_way[1]; _sole.motion = Vector3.ZERO; var h := space.get_rest_info(_sole); return not h.is_empty() and (h.normal as Vector3).y > 0.6 and not game.rock.is_stone(instance_from_id(h.collider_id))


## Each step, before anything else: what the feet are on, and gas taken on beside a way out.
func feet(go: Vector2, dt: float) -> void:
	jets.hiss = 0.0; var p := middle(); if jets.gas < MillJets.FULL and MillJets.fills_at(p): jets.fill(dt)
	if game.climbing(): footed = false
	elif on >= 0.0 or jets.brought != MillJets.NOT or _off > 0.0 or not at_loose(p) or (not footed and (game.body.velocity.y > 0.35 or (go.y != 0.0 and absf(game.pitch) > STEEP))): footed = false
	else: footed = steel_under(game.body.position, STANDS if footed else FEET)
	if (footed and p.x < MillReel.OVER) or (game.climbing() and climbs_ship()): stood = game.body.position
	if footed or not at_loose(p): _off = 0.0; _idle = 0.0; _dry = 0.0


func climbs_ship() -> bool: var p := game.body.position; return game.climb.grips and at_loose(middle()) and p.x < MillReel.OVER and p.y > -0.2 and p.y < 4.0 and game.climb.frame.y.y > 0.7


## A jump off the deck: where one looks, and clear of it. Feet do not take hold again at once.
func leap() -> void:
	var look := Basis(Vector3.UP, game.yaw) * Basis(Vector3.RIGHT, game.pitch) * Vector3.FORWARD; look.y = maxf(look.y, 0.06); var b := game.body; var ran := Vector3(b.velocity.x, 0, b.velocity.z)
	b.velocity = look.normalized() * maxf(PUSH * _share(), 0.9) + ran * 0.5; footed = false; _off = 0.6; game.air.at("pad1", b.position, 0.4, 0.8, 5.0)


## Out of hearing or out of gas, the ship comes for you: by the beam, if it has power, and else with a line.
func fetched() -> void:
	if jets.brought != MillJets.NOT: return
	if MillParasol.within(game.body.position): game.wake_at(MillParasolRoom.WAKES, "Your line wound you back."); return
	if MillGate.within(game.body.position): game.wake_at(MillGate.WAKES, "Your line wound you back."); return
	if MillKettle.within(game.body.position) or game.body.position.distance_to(MillTurn.STILL) < MillWire.FAR: _set_off(); jets.brought = MillJets.OVER; footed = false; game.climb.grips = false; game.hud.tell("You fell off it. The ship has you."); return
	var beam := game.sim.intake.pull(game.sim) > 0.0; leave(game.body.velocity); footed = false; _snag = 0.0; jets.bring(beam); game.climb.grips = false; game.air.at("motion" if beam else "servo", middle(), 0.6, 0.5, 10.0); game.hud.tell("Too far out for it to hear a droid with no line. The ship has you." if game.rock.lost(middle()) and not game.sim.reel.fast else "The ship has you." if beam or not game.sim.reel.is_home() else "A line from the ship has you.")


## Whether the ship could take one across from here: to Long Tom or the Kettle, looking that way from her deck, or home from the one's still
## point or the other's porch.
func crosses() -> int:
	var s := game.sim; var p := middle(); if s.voyage.here not in FAR_SIDE or s.voyage.going() or jets.brought != MillJets.NOT or on >= 0.0: return MillOver.NOT
	if MillTurn.within(p): return MillOver.HOME if p.distance_to(MillTurn.middle(p)) < NIGH and at_loose(p) else MillOver.NOT
	if MillKettle.within(p): return MillOver.HOME if MillKettle.lit(p) and at_loose(p) else MillOver.NOT
	if MillParasol.within(p): return MillOver.HOME if p.distance_to(MillParasol.AT + MillParasol.PORCH) < MillBerth.NIGH and at_loose(p) else MillOver.NOT
	if MillGate.within(p): return MillOver.HOME if p.distance_to(MillGate.AT + MillGate.PORCH) < MillBerth.NIGH and at_loose(p) else MillOver.NOT
	var to: Vector3 = FAR_SIDE[s.voyage.here]; return MillOver.OUT if game.rock.outside(p) and at_loose(p) and p.x < MillReel.OVER and (to - p).normalized().dot(-game.camera.global_basis.z) > TOWARD else MillOver.NOT


## Over, or home. Says why not, or nothing.
func cross() -> String:
	var way := crosses(); if way == MillOver.NOT: return "Not from here."
	if tied() or not game.holding.is_empty(): return "Not with a line in your hand."
	var hers := MillBerth.of(game.sim.voyage.here); if game.carrying >= 0 and game._burdened() and hers == null: return "That is too heavy to take along."
	if game.sim.intake.pull(game.sim) <= 0.0: return "The throat has no power. Nothing would draw you."
	leave(game.body.velocity); if way == MillOver.OUT: over.out(game.sim.turn, game.body.position, game.body.velocity, hers)
	else: _set_off()
	jets.brought = MillJets.OVER; footed = false; _snag = 0.0; game.climb.grips = false; game.air.at("motion", middle(), 0.6, 0.5, 10.0); return ""


## From here on one is where the ship sees one to be.
func _set_off() -> void:
	var b := MillBerth.round(game.body.position); if b != null: var at := game.body.position; var way := b.lies * game.body.velocity; over.home(game.sim.turn, at, game.body.velocity, b); _told_from(b, b.outward(at), b.lies); game.body.velocity = way; return
	var from := game.body.position; over.home(game.sim.turn, from, game.body.velocity); game.moved_to(over.at(game.sim.turn), Basis(Vector3.BACK, game.sim.turn.lies(from)))


## The same place told the other way, and everything about one with it: which way one looks as well.
func _told_as(p: Vector3, by: Basis) -> void:
	game.moved_to(p, by); if game.climbing(): game.climb.turned(by)
	else: game.yaw = wrapf(game.yaw + by.get_euler().y, -PI, PI)


## Over to a berth's way of telling it, or back. Where that is another way up, one has been turned already, and goes on looking as one did.
func _told_from(b: MillBerth, p: Vector3, by: Basis) -> void:
	if b.turns: game.moved_to(p, by)
	else: _told_as(p, by)


func _carried(hop: bool, dt: float) -> void:
	# How fast one goes is how fast the way does, wherever one was put meanwhile: a hop leaves with it.
	var b := game.body; var t := game.sim.turn; var was := over.at(t); var to := over.step(t, dt); b.velocity = (to - was) / dt; b.position = to
	if over.on == MillOver.HOME and (over.done() or hop and jets.gas > 0.0 and not game.rock.lost(to)): var done := over.done(); over.leave(); jets.brought = MillJets.NOT; _off = 0.8; if done: fetched(); return
	if not over.done(): return
	var hers := over.berth; over.leave(); jets.leave(); _off = 0.0; if hers != null: _told_from(hers, hers.at + hers.porch, hers.lies.inverse()); b.velocity = Vector3.ZERO; if hers == MillBerth.of(MillVoyage.OUTER): game.sim.flags.kettle = true
	if hers != null: return
	game.moved_to(MillTurn.STILL + MillOver.HOLD, Basis(Vector3.BACK, -t.angle)); b.velocity = Vector3.ZERO; game.sim.flags.aboard = true


## May one let go on the way home? With gas to go on with, and only where the ship can hear one.
func lets_go() -> bool: return jets.brought != MillJets.NOT and jets.gas > 0.0 and not game.rock.lost(game.body.position if jets.brought != MillJets.OVER else over.at(game.sim.turn))


## The ride home. Who still has gas may let go of it.
func ride(hop: bool, dt: float) -> void:
	if jets.brought == MillJets.OVER: _carried(hop, dt); return
	var b := game.body; feel(dt); _idle = 0.0; _dry = 0.0; if hop and jets.gas > 0.0 and not game.rock.lost(b.position): jets.leave(); b.velocity = b.velocity.limit_length(MillJets.LETS); _off = 0.8; return
	var body := game.rock.body; var at := game.rock.ground.position; var lumps: Array[Vector4] = [Vector4(at.x, at.y, at.z, body.radius * 1.1), Vector4(MillTender.AT.x, MillTender.AT.y, MillTender.AT.z, 9.0)]
	b.motion_mode = CharacterBody3D.MOTION_MODE_FLOATING; b.velocity = jets.drawn(b.position, b.velocity, stood, lumps, dt); var was := b.position; var asked := b.velocity.length() * dt; b.move_and_slide()
	# Caught on something, with no way round it: that is when the lights go out for a moment.
	_snag = _snag + dt if b.position.distance_to(was) < asked * 0.3 and b.position.distance_to(stood) > 1.0 else maxf(0.0, _snag - dt)
	if _snag > 3.0: jets.leave(); game.wake_at(stood)
	if jets.brought == MillJets.NOT: _off = 0.0


## How quickly hands bring it to the pace asked for: a load is slow to get going and to stop, but never gets away from them.
func _firmly() -> float: return 6.0 * maxf(_share(), 0.45)
## How much of what it could do alone a body does with what it holds. Two that hold it have half of it each.
func _share() -> float: return BODY / (BODY + (float((game.things[game.carrying] as MillItem).mass) * (0.5 if game.net != null and game.net.both(game.carrying) else 1.0) if game.carrying >= 0 else 0.0))


## Off the line at a right angle to it, as near to up as that goes.
static func side(t: float) -> Vector3: var d := MillTender.along(t); return (Vector3.UP - d * d.y).normalized()


## Is the end of the line that is carried in this droid's hand?
func tied() -> bool: return game.sim.reel.by == game.sim.acting
## Is it in the other's, so that whoever is at the reel can mind it for them?
func minds() -> bool: return game.sim.reel.by == 1 - game.sim.acting
## May it be untied? Not by anybody with nothing else to hold.
func unties() -> bool: return tied() and game.carrying < 0 and (on >= 0.0 or near or not loose())
## The lines there are to take hold of just now.
func lines() -> Array[MillSpan]:
	if MillParasol.within(middle()): return [MillParasol.LINE]
	if MillGate.within(middle()): return [MillGate.LINE]
	if MillTurn.within(middle()):
		if MillTurn.top(middle()): return MillYards.UP
		return [MillYards.HOIST]
	var out: Array[MillSpan] = [MillReel.JIB]; if game.sim.forty.moored(): out.push_front(MillTender.ROPE)
	if game.sim.reel.fast or tied(): out.append(game.sim.reel.span(middle()))
	return out


## The line nearest to a place, how far along that is, and how far off: [line, metre, metres].
func by_line(p: Vector3) -> Array:
	var best: Array = []
	for l in lines(): var t := l.nearest(p); var off := l.at(t).distance_to(p); if best.is_empty() or off < best[2]: best = [l, t, off]
	return best


## The line that is looked at and the metre of it: {rope, t}, or nothing.
func seen(p: Vector3, way: Vector3, far: float) -> Dictionary:
	if on >= 0.0 or p.x < MillRock.OUT_X: return {}
	var best := {}; var least := 0.22; var all := lines()
	for l in all:
		# One's own line is tied at the waist and always to be found, by anybody who has nothing else and looks about back along it.
		if l == all[-1] and tied() and not near and best.is_empty(): least = 0.80
		var t := l.nearest(p); if l.at(t).distance_to(p) > far: continue
		for k in range(-12, 13):
			var u := clampf(t + k * 0.2, 0.0, l.long); var q := l.at(u); var ahead := (q - p).dot(way); if ahead < 0.05 or ahead > far: continue
			var wide := (p + way * ahead).distance_to(q); if wide < least: least = wide; best = {"rope": l, "t": clampf(u, l.first(), l.last())}
	return best


func take(t: float, l: MillSpan = MillTender.ROPE) -> void:
	rope = l; on = clampf(t, l.first(), l.last()); _settles = 0.35; _idle = 0.0; pace = game.body.velocity.dot(l.along(on)); var look := -game.camera.global_basis.z
	_way = 1.0 if look.dot(l.along(on)) > -0.1 else -1.0; game.air.at("grab", l.at(on), 0.5, 0.7)


## From the end of one straight on to the next, with no letting go.
func _over_to(t: float, l: MillSpan) -> void: var was := pace; take(t, l); pace = was


## Let go of the line, going so fast.
func leave(going := Vector3.ZERO) -> void:
	if on < 0.0: return
	on = -1.0; _off = 0.5; game.body.velocity = going; if game.climbing(): game.climb.grips = false; game.climb._free = 0.3


## Somebody comes to: on the line, if that is where they were.
func woke() -> void:
	on = -1.0; pace = 0.0; _idle = 0.0; _off = 0.0; var p := middle(); if p.x < MillRock.OUT_X + 4.0: return
	var l := by_line(p); if l[1] > (l[0] as MillSpan).first() and l[2] < 1.0: take(l[1], l[0]); _settles = 0.0


## Where another droid comes to when this one hangs out here: on the line, a little way from it.
func berth() -> Vector3:
	var near_ := by_line(middle()); var l: MillSpan = near_[0]; var t: float = near_[1]; t += 1.8 if t < l.last() - 4.0 else -1.8; return l.at(t) + l.side(t) * OFF - Vector3(0, MillGame.EYE, 0)


## What is held and lags behind, caught on something or only slow to follow, holds the body back. Hands do not lose it for that.
func _held_back() -> void:
	if game.carrying < 0 or not game._burdened(): return
	var b := game.body; var way := lags.normalized(); b.velocity -= way * maxf(0.0, b.velocity.dot(way)) * clampf((lags.length() - 0.4) / 0.6, 0.0, 1.0)


## Along the line, for whichever body it is.
func climb_along(go: Vector2, hurry: bool, hop: bool, dt: float) -> void:
	var b := game.body; var d := rope.along(on); var look := -game.camera.global_basis.z; if absf(look.dot(d)) > 0.2: _way = signf(look.dot(d))
	if hop: leave(look * PUSH * _share() if loose() else Vector3.ZERO); return
	pace = lerpf(pace, -go.y * _way * (ALONG.y if hurry else ALONG.x) * (QUICK if MillTurn.top(b.position) else 1.0) * lerpf(1.0, _share(), 0.45), 1.0 - exp(-dt * 6.0 * _share())); on += pace * dt
	# At either end there is something better to stand on or hold to.
	var jib := MillReel.JIB; var far := rope == MillParasol.LINE or rope == MillGate.LINE or rope == MillYards.HOIST or rope in MillYards.UP; var carried := not far and rope != MillTender.ROPE and rope != jib
	if rope == MillParasol.LINE and on <= rope.first() and pace < -0.2: on = rope.first(); leave(d * -1.2); return
	if rope == MillYards.HOIST and on <= rope.first() and pace < -0.2: on = rope.first(); pace = 0.0; return
	if on <= rope.first() and pace < -0.2:
		if carried: _over_to(jib.last(), jib); return
		# From the jib one swings in over the rail, and down beside the reel.
		on = rope.first(); pace = 0.0; if MillTurn.top(b.position): leave(Vector3((MillTurn.HEAD.x - b.position.x) * 0.2, 1.4, (MillTurn.HEAD.z - b.position.z) * 0.2)); return
		leave(Vector3(-0.6, -0.3, 0) if rope != jib else Vector3(-1.3, -0.9, 2.7)); _off = 0.35; return
	if on >= rope.last():
		on = rope.last(); var over := pace > 0.4; if over: pace = 0.0
		if over and rope == jib and game.sim.reel.fast: var l := game.sim.reel.span(middle()); _over_to(l.first(), l); return
		# The end of the jib, and of a line that leads to nowhere but oneself, is where one stops.
		if over and rope != jib and not (carried and tied()): leave((d + Vector3.UP * 0.6 * float(not carried)).normalized() * 0.9 * _share()); return
	on = maxf(on, rope.first()); var up := rope.side(on); var to := rope.at(on) + up * UNDER
	if game.climbing(): game.climb.grips = true; game.yaw = game.climb._lean(up, 1.0 - exp(-dt * 9.0), game.yaw); game.climb._set_ball()
	else: to = rope.at(on) + up * OFF - Vector3(0, MillGame.EYE, 0)
	_settles -= dt; var was := b.position; b.position = to if _settles <= 0.0 else b.position.lerp(to, 1.0 - exp(-dt * 14.0)); b.velocity = (b.position - was) / dt


## Where the two hands are on it: each stays where it took hold until the body has gone by.
func hands() -> Array[Vector3]:
	var t := on + 0.28 * _way; return [_palm(snappedf(t, GRIPS), -1.0), _palm(snappedf(t + GRIPS * 0.5, GRIPS) - GRIPS * 0.5, 1.0)]


## A palm lies on the skin of it, a little round to its own side. Only the boat's cable is thicker than a hand closes on.
func _palm(t: float, right: float) -> Vector3:
	var m := minf(t, rope.long); var thick := MillDray.SKIN if rope == MillTender.ROPE else 0.0; var up := rope.side(m)
	return rope.at(m) + up.rotated(rope.along(m) * _way, right * ROUND_IT) * thick


## On two legs with nothing under them.
func drift(go: Vector2, hurry: bool, hop: bool, dt: float) -> void:
	var b := game.body; var look := Basis(Vector3.UP, game.yaw) * Basis(Vector3.RIGHT, game.pitch); feel(dt); b.motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	if near and hop: b.velocity = look * Vector3.FORWARD * maxf(PUSH * _share(), 0.9); _off = 0.8; game.air.at("pad1", b.position, 0.3, 0.8, 5.0)
	elif near and _off <= 0.0: var want := look * Vector3(go.x, 0, go.y) * (BY_HAND.y if hurry else BY_HAND.x) * lerpf(1.0, _share(), 0.75); b.velocity = b.velocity.lerp(want + MillTender.guided(b.position, want), 1.0 - exp(-dt * _firmly())); _keep_hold(dt)
	elif not near and _off <= 0.0: b.velocity = jets.burn(b.velocity, look * Vector3(go.x, 0, go.y), _share(), dt)
	_held_back(); _taut(dt); var asked := b.velocity; b.move_and_slide()
	# An edge or a rail in the way, that there is room to go over: arms draw one up.
	if near and _off <= 0.0 and go.y < -0.3 and b.get_slide_collision_count() > 0 and b.get_real_velocity().length() < asked.length() * 0.5:
		var up := Vector3(0, 1.1, 0); var ahead := Vector3(asked.x, 0, asked.z).normalized()
		for back: float in [0.08, 0.30, 0.55]:
			var by := b.global_transform.translated(-ahead * back); if b.test_move(by, up) or b.test_move(by.translated(up), ahead * (back + 0.4)): continue
			b.velocity = (Vector3.UP - ahead * (0.7 if back > 0.1 else 0.0)) * BY_HAND.x * _share(); return
		_round(asked.normalized())


## Any other lip: out and round it, whichever way there is room for.
func _round(way: Vector3) -> void:
	var b := game.body; var a := way.cross(Vector3.UP if absf(way.y) < 0.9 else Vector3.RIGHT).normalized(); var c := way.cross(a)
	for far: float in [0.45, 0.9]:
		for k in 8:
			var out := (a * cos(k * PI / 4) + c * sin(k * PI / 4)) * far
			if not b.test_move(b.global_transform, out) and not b.test_move(b.global_transform.translated(out), way * 0.4): b.velocity = out.normalized() * BY_HAND.x * _share(); return


## The same for six feet that have hold of nothing.
func paddle(go: Vector2, dt: float) -> void:
	if loose() and not game.climb.grips: _taut(dt)
	if game.climb.grips or game.climb._free > 0.0 or not loose() or go.length() < 0.05: return
	var b := game.body; if not near: b.velocity = jets.burn(b.velocity, game.camera.global_basis * Vector3(go.x, 0, go.y), _share(), dt); return
	b.velocity = b.velocity.lerp(game.camera.global_basis * Vector3(go.x, 0, go.y) * BY_HAND.x, 1.0 - exp(-dt * _firmly())); _keep_hold(dt)


## The line in one's own hand gives nothing past its end.
func _taut(dt: float) -> void: if tied(): game.body.velocity = game.sim.reel.held(middle(), game.body.velocity, dt)


## Where this droid has the end of it. Nobody takes it indoors.
func tether() -> void:
	if not tied(): return
	game.sim.reel.hand = middle(); if middle().x < MillRock.OUT_X: game.ask("reel_free", []); game.hud.tell("The line runs back to its reel.")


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
	_idle = _idle + dt if not near and game.body.velocity.length() < CREEPS else 0.0; _dry = _dry + dt if not near and jets.gas <= 0.0 else 0.0


## Throw a thing with nothing to stand on, and you go the other way.
func recoil(going: Vector3, mass: float) -> void: if on < 0.0 and loose() and not near: game.body.velocity -= going * mass / BODY
