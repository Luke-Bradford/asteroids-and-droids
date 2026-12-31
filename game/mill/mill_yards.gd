class_name MillYards
extends Node3D
## Long Tom as one is aboard it: the shaft one climbs down, the ends far above and below, and everything outside going round once in every
## turn, for it is the station that stands still here. How it turns is MillTurn's business. Built the first time anybody comes near.

const PATH := "res://assets/models/yards/yards.glb"
const BAY := 12.0
const BAYS := 8
## How much one can steer in the air: next to nothing, or the push to the side would never be felt.
const STEERS := 0.25
## Where the middle of the ship is, from her own mouth's side of things: she lies with that toward the still point.
const SHIP := Vector3(-24, -10, 100)
## The lamps under the landings have cells on the outside and next to nothing to keep it in: how many seconds they last in the dark.
const KEEPS := 9.0
const LAMPS := "tom"
## The torn bay is felt as it was first made, and seen as TomCoat has it.
const FELT := "TomTorn"
## What is seen of it from within: skins of its own (tools/blender/shaft.py, which also says where each piece stands), the light in its air, and that
## there are so many places on the sun's way round it was followed in from (halls/dress.json), and how finely it is told between two of them.
const SEEN := "shaft"
const STANDS := "res://assets/models/shaft/stands.json"
const SKINS := "res://assets/models/shaft_skins/"
const SUNS := 24
const FINE := 1.0 / 32.0
## What lies in no light at all has the lit rings to shine on it here, and those are not blue as the air at home is.
const RINGS := Color(0.82, 0.77, 0.69)
## In the Pour the sun comes in by one window on to dark iron, and an eye that has opened to that sees no more of it than it does in the hall at home.
const SUN_LOW := 0.27
## A shadow's edge goes over the plate all the time as she turns: as hard as it is on the ship, it would go in steps.
const SOFT := 4.0
const ROPES := 2.7
## A length of them, as it is modelled: two reach from the torn end into the sockets on the roof of the homes, and not out at the top of them.
const ROPE := 109.25
## How far from the middle line each of the four hangs, both ways.
const SPREAD := 2.7
## How thick the works' own rope is to its middle, and how often its strands go round in a length of it.
const THIN := 0.055
const LAID := 14.0

var game: MillGame
var _built := false
var pour := MillPour.new()
var homes := MillHomes.new()
## What is drawn for whoever is on the works' side of the still point, and for whoever is on the homes'.
var _low := Node3D.new()
var _high := Node3D.new()
## What lies over all that on the outside, on either side of the still point.
var _coats: Array[TomCoat] = []
var _tops := false
## The roof of the homes, as whoever is still on the works' side sees it.
var _head: MeshInstance3D
## How far past the middle one goes before the place is told the other way.
const PAST := 2.2
var _far := Node3D.new()
## The ship herself, seen from here.
var _ship: Harrow
var _sun := Basis.IDENTITY
var _here := false
var _kept := 1.0
## How brightly the lamps under the landings burn, 0 to 1.
var _lamps := 1.0
var _air: Air
## The hoist's own rope, down the open side of every landing: a way to go down, and the only one up.
static var HOIST := MillSpan.new(MillTurn.STILL + Vector3(MillPot.OUT, 4.4, 0), MillTurn.STILL + Vector3(MillPot.OUT, -118.6, 0))


## The four ropes the homes hang by, for whoever goes down to them: told from MillTurn.HEAD.
static var UP: Array[MillSpan] = _up()


static func _up() -> Array[MillSpan]:
	var out: Array[MillSpan] = []
	for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: var side := Vector3(x * ROPES, 0, z * ROPES); out.append(MillSpan.new(MillTurn.HEAD + side - Vector3(0, 6.5, 0), MillTurn.HEAD + side + Vector3(0, MillHome.DECK + MillHome.ROOF + 0.4, 0)))
	return out


func setup(g: MillGame) -> void: game = g; _sun = g.sun.basis; position = MillTurn.STILL; add_child(_far); add_child(_low); add_child(_high); _low.add_child(pour); _high.position = MillTurn.HEAD - MillTurn.STILL; _high.add_child(homes); homes.position.y = MillHome.DECK


## Every great piece of it and where that goes, from the still point, and whether it is solid. MillTom hangs the same out for the ship to see.
static func pieces() -> Array:
	var out: Array = [["TomStill", Vector3(0, -BAY * 0.5, 0), true], [FELT, Vector3(0, BAY * 0.5, 0), true]]
	for k in BAYS: var y := -BAY * (k + 1.5); out.append_array([["TomBay" if k % 2 == 0 else "TomBayB", Vector3(0, y, 0), true], ["TomDeck" if k < BAYS - 1 else "TomFoot", Vector3(0, y, 0), true]])
	return out + [["TomRopes", Vector3(0, 6.5, 0), false], ["TomRopes", Vector3(0, 6.5 + ROPE, 0), false]]


## What the four ropes look like, and the works' own (`thin`): round, and their strands laid on them by a shader.
static var _laid: Array[ShaderMaterial] = [null, null, null]
static func laid(m: MeshInstance3D, thin := false, wound := false) -> void:
	var k := int(thin) + int(wound)
	if _laid[k] == null:
		var r := ShaderMaterial.new(); r.shader = load("res://kit/rope.gdshader"); r.set_shader_parameter("grime", Hall._dirt()); _laid[k] = r
		r.set_shader_parameter("lay", MillPour.LENGTH / LAID if thin else ROPE / 52.0)
		if thin: r.set_shader_parameter("spread", 0.0); r.set_shader_parameter("thick", THIN); r.set_shader_parameter("wound", wound)
	m.set_surface_override_material(0, _laid[k])


func here() -> bool: return MillTurn.within(game.body.position)
## Somebody is, whichever of the two: then it is solid, and things there fall as they should.
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillTurn.within(game.net.mate.at)


func _build() -> void:
	var hall := game.view.hall; if not hall.pieces.has("TomBay"): hall._load(PATH)
	# It parted a hundred years ago, and the shaft has had no air in it since: bare metal and primer there, and no rust.
	var was := hall.filth; hall.filth = 0.5; var had := hall.group; hall.group = LAMPS; hall.aired = false
	for e: Array in pieces():
		await game.ahead.breath(); var m := _put(e[0], e[1])
		if e[2]: await MillSolid.slowly(m, game.ahead)
		if e[2]: m.visible = false
		if e[0] == "TomRopes": laid(m)
		# And the whole of it again from the other side.
		var n := _put(e[0], MillTurn.OVER * (e[1] as Vector3)); n.basis = MillTurn.OVER; n.reparent(_high, false); if e[0] == "TomRopes": laid(n)
		if e[0] in ["TomStill", FELT]: await MillSolid.slowly(n, game.ahead)
		if e[2]: n.visible = false
	await _seen(hall)
	for k in BAYS - 1: for side: Node3D in [_low, _high]:
		var l := OmniLight3D.new(); l.position = Vector3(-1.86, -BAY * (k + 1.5) - 1.0, 0) * (1.0 if side == _low else -1.0); l.light_color = Color(0.93, 0.96, 1.0); l.light_energy = 3.4; l.omni_range = 11.5; l.omni_attenuation = 1.3; l.light_specular = 0.2; hall.hang(l); l.reparent(side, false)
	for k in 2: var c := TomCoat.new(); (_low if k == 0 else _high).add_child(c); c.basis = Basis.IDENTITY if k == 0 else MillTurn.OVER; _coats.append(c); await game.ahead.breath()
	hall.filth = was; hall.group = had; _head = MillHomes.head(hall, _low, Transform3D(MillTurn.OVER, Vector3(0, -MillHome.DECK, 0))); await game.ahead.breath(); _ship = Harrow.new(game.sim.on.commons); _ship.position = SHIP - MillTurn.PLACE; _far.add_child(_ship)
	for at: Vector3 in [Vector3.ZERO, MillTurn.HEAD - MillTurn.STILL]: _weightless(at)
	if Air.kept(SKINS): _air = Air.new(SKINS, MillTurn.STILL); _air.rest = RINGS * 0.16
	var lamp := OmniLight3D.new(); lamp.position = TomCoat.LAMP; lamp.light_color = TomCoat.GLOW; lamp.omni_range = 14.0; lamp.light_energy = 5.0; _low.add_child(lamp)
	await game.ahead.breath(); await pour.setup(game); await game.ahead.breath(); await homes.setup(game)
	hall.aired = true; for c: int in game.ropes: homes.strings(c)
	# The homes' plain shell is what one stands on and bumps into there. What is seen of it from outside is the coat's.
	for m: MeshInstance3D in homes.find_children("*", "MeshInstance3D", true, false): if m.mesh == game.view.hall.pieces.HomeShell: m.visible = false
	_coats[1].lived(true); TomCoat.shut_out(self, [lamp] + homes.find_children("Burns", "", true, false) + _head.find_children("Burns", "", true, false)); _built = true
	for id: int in game.things: _hold(id, false)


## What is seen of the shaft, over what is felt of it: once from this side of the still point and once from the other.
func _seen(hall: Hall) -> void:
	hall.dress(Fitted.new(SEEN, SEEN)); await game.ahead.breath(); var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STANDS))
	for n: String in all: for p: Array in all[n]:
		await game.ahead.breath(); var at := Vector3(p[0], p[1], p[2]); _put(n, at, p[3]); var o := _put(n, MillTurn.OVER * at, p[3]); o.basis = MillTurn.OVER * o.basis; o.reparent(_high, false)


## Until there is a floor there, what lies there is held.
func _hold(id: int, on: bool) -> void:
	var t: MillItem = game.things[id]; if game.follows() or t.carried or game.sim.items[id].where != "world" or not MillTurn.within(t.position) or t.freeze == on: return
	t.freeze = on


## Does a line lie where there is no floor yet?
func waits(r: MillRope) -> bool: return not _built and MillTurn.within(r.at[0])


## Nothing there falls as it does in the ship.
func _weightless(at: Vector3) -> void:
	var _field := Area3D.new(); _field.position = at; var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = MillTurn.REACH * 2.0; c.shape = x; _field.add_child(c); _field.priority = 3; _field.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; _field.gravity = 0.0; _field.collision_mask = 2 | 8; _field.collision_layer = 0; add_child(_field)


func _put(name: String, at: Vector3, yaw := 0.0) -> MeshInstance3D: var m := game.view.hall.put(name, at, yaw); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(_low, false); return m


## What falls here falls outwards, and is carried to the side as it goes.
func step(dt: float) -> void:
	_who(); if not game.follows(): _tells()
	if not anybody():
		if not _built: for id: int in game.things: _hold(id, true)
		return
	if not _built: game.ahead.now(self)
	var t := game.sim.turn; _turn_over(); homes.step()
	for id: int in game.things:
		var i: MillItem = game.things[id]; if game.sim.items[id].where != "world" or i.freeze or not MillTurn.within(i.position): continue
		# Past the middle, by itself, it is told the other way as one is oneself.
		if i.position.y > MillTurn.middle(i.position).y + PAST and not i.carried: var p := i.position; i.transform = Transform3D(MillTurn.OVER * i.basis, MillTurn.other(p)); i.linear_velocity = MillTurn.OVER * i.linear_velocity; i.angular_velocity = MillTurn.OVER * i.angular_velocity; i.reset_physics_interpolation()
		i.apply_central_force((t.weight(i.position) + t.sideways(i.linear_velocity)) * i.mass); i.sleeping = false


## Where everybody is, in the order the rules know them by: whoever's ship it is, and then the guest.
func _who() -> void:
	var at := game.sim.about; var own := game.body.position; var other := game.net != null and game.net.mate.here; at.clear()
	if game.follows(): at.append(game.net.mate.at if other else own); at.append(own)
	else: at.append(own); if other: at.append(game.net.mate.at)


## What only the ship can say for certain, for it may be the other droid that is there: that somebody is, and that the board has come aboard.
func _tells() -> void:
	var s := game.sim
	if anybody() and s.about.any(MillTurn.within): s.flags.aboard = true
	if s.flags.has("board"): return
	for id: int in game.things: if game.things[id].kind == MillHome.BOARD: var p: Vector3 = game.things[id].position; if p.x < MillReel.OVER and not MillTurn.within(p) and p.length() < 300.0: s.flags.board = true


## Over the middle: up is down from here. It is the same place, told so that feet are low, and the head comes round after.
func _turn_over() -> void:
	var g := game; if not here() or g.floats.on >= 0.0 or g.floats.jets.brought != MillJets.NOT: return
	var b := g.body; var from := g.floats.middle() if g.climbing() else b.position + Vector3(0, MillGame.EYE, 0); if from.y < MillTurn.middle(from).y + PAST: return
	if g.climbing(): g.moved_to(MillTurn.other(b.position), MillTurn.OVER); g.climb.turned(MillTurn.OVER)
	else: g.moved_to(MillTurn.other(from) - Vector3(0, MillGame.EYE, 0), MillTurn.OVER); g.lolled(MillTurn.OVER)
	b.velocity = MillTurn.OVER * b.velocity


func show_as(_dt: float) -> void:
	if _ship != null: _ship.lit(game.sim.on.commons)
	var now := here(); var sky := game.world.environment.sky.sky_material as ShaderMaterial
	if now:
		var top := MillTurn.top(game.body.position); _low.visible = not top; _high.visible = top; _far.position = _high.position if top else Vector3.ZERO; if top != _tops or not _here: _tops = top; _fits(top)
		game.sun.shadow_blur = SOFT; var round := Basis(Vector3.BACK, game.sim.turn.lies(game.body.position)); game.sun.basis = round.inverse() * _sun; _far.basis = round.inverse(); _shine(_dt); sky.set_shader_parameter("turn", round)
		if not _coats.is_empty(): _coats[1 if top else 0].lit(game.sun.global_basis.z, round.inverse() * TomCoat.FILL)
	elif _here: Hall.reach(game.sun, false); game.sun.basis = _sun; sky.set_shader_parameter("turn", Basis.IDENTITY)
	if now != _here: game.rock.visible = not now; game.boats.visible = not now  # those are where the ship is
	if now and _tops and _built: homes.show_as(_dt)
	else:
		homes.leave()
		if now and _built: MillHomes.burn(_head, game.sim.working("lamp"))
	if _air != null:
		if now:
			var on := _burning(); _air.tell(MillTurn.HEAD if _tops else MillTurn.STILL, _tops); _air.throw(on)
			if _tops: pour.unlit()
			else: pour.lit(on)
		else: _air.leave(); pour.unlit()
	if _here and not now: _fits(false)
	if _here != now: game.world.environment.ambient_light_color = RINGS if now else Hall.AIR
	_here = now; visible = now


## What the ship's own machines have standing up there is not to be seen from anywhere else.
func _fits(on: bool) -> void: for n: Node3D in get_tree().get_nodes_in_group("homes"): n.visible = on


## It comes in at the two sides, so there is most of it when it stands level with them.
func _shine(dt: float) -> void:
	if not _built: return
	var level := absf(game.sun.basis.z.x)
	pour.show_as(dt); _kept = maxf(_kept * exp(-dt / KEEPS), smoothstep(0.3, 0.7, level)); _lamps = snappedf(maxf(_kept, 0.12), 0.02); game.view.hall.dim(LAMPS, _lamps)


## How much of the sun is seen, where one is.
func sunny() -> float: return lerpf(1.0, SUN_LOW, smoothstep(MillPour.FOOT + 4.0, MillPour.FOOT, game.camera.position.y - position.y)) if _here and not _tops else 1.0


## How far each thing that lights the shaft and the Pour is on: their lamps, and the sun from the two places on its way that it is between, as those were
## worked out: told from the works' side of the still point.
func _burning() -> Dictionary:
	var round := fposmod(game.sim.turn.angle, TAU) / TAU * SUNS; var k := int(round) % SUNS; var past := snappedf(round - int(round), FINE)
	return {"": Color.WHITE, LAMPS: Hall.dimmed(_lamps), "sun%d" % k: Color.WHITE * (1.0 - past), "sun%d" % ((k + 1) % SUNS): Color.WHITE * past}


func aim() -> Array[String]:
	if MillTurn.top(game.body.position):
		if game.sim.flags.has("board"): return ["Nobody is left", "They went where they said they would."]
		return ["See who is left", "Somebody left a light on."]
	return ["Find the furnace", "It let the dross float off. Nothing floats where nothing weighs."]
