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
const RUST := Color(1.0, 0.42, 0.16)

var game: MillGame
var _built := false
var pour := MillPour.new()
var _far := Node3D.new()
var _sun := Basis.IDENTITY
var _here := false
var _field: Area3D
## What the sun throws about inside, once it has come in at a window: hung in the bay one is in, and the two next to it.
var _glow: Array[OmniLight3D] = []
var _kept := 1.0
## The hoist's own rope, down the open side of every landing: a way to go down, and the only one up.
static var HOIST := MillSpan.new(MillTurn.STILL + Vector3(MillPot.OUT, 4.4, 0), MillTurn.STILL + Vector3(MillPot.OUT, -118.6, 0))


func setup(g: MillGame) -> void: game = g; _sun = g.sun.basis; position = MillTurn.STILL; add_child(_far); add_child(pour)


## Every great piece of it and where that goes, from the still point: those that are solid first. MillTom hangs the same out for the ship to see.
static func pieces() -> Array:
	var out: Array = [["TomStill", Vector3(0, -BAY * 0.5, 0), true], ["TomTorn", Vector3(0, BAY * 0.5, 0), true]]
	for k in BAYS: var y := -BAY * (k + 1.5); out.append_array([["TomBay" if k % 2 == 0 else "TomBayB", Vector3(0, y, 0), true], ["TomDeck" if k < BAYS - 1 else "TomFoot", Vector3(0, y, 0), true]])
	return out + [["TomHouse", Vector3(0, -BAY * (BAYS + 0.5) - 0.6, 0), false], ["TomHomes", Vector3(0, 196, 0), false], ["TomRopes", Vector3(0, 6.5, 0), false], ["TomRopes", Vector3(0, 101.5, 0), false]]


func here() -> bool: return MillTurn.within(game.body.position)
## Somebody is, whichever of the two: then it is solid, and things there fall as they should.
func anybody() -> bool: return here() or game.net != null and game.net.mate.here and MillTurn.within(game.net.mate.at)


func _build() -> void:
	_built = true; var hall := game.view.hall; if not hall.pieces.has("TomBay"): hall._load(PATH)
	var was := hall.filth; hall.filth = 0.5; var had := hall.group; hall.group = LAMPS
	for e: Array in pieces():
		var m := _put(e[0], e[1]); if e[2]: MillSolid.like(m)
	for k in BAYS - 1: var l := OmniLight3D.new(); l.position = Vector3(-1.2, -BAY * (k + 1.5) - 1.0, 0); l.light_color = Color(0.93, 0.96, 1.0); l.light_energy = 3.4; l.omni_range = 11.5; l.omni_attenuation = 1.3; l.light_specular = 0.2; hall.hang(l); l.reparent(self, false)
	hall.filth = was; hall.group = had; var ship := _put("FarShip", SHIP - MillTurn.PLACE); ship.reparent(_far, false)
	_field = Area3D.new(); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = MillTurn.REACH * 2.0; c.shape = x; _field.add_child(c); _field.priority = 3; _field.gravity_space_override = Area3D.SPACE_OVERRIDE_REPLACE; _field.gravity = 0.0; _field.collision_mask = 2 | 8; _field.collision_layer = 0; add_child(_field)
	for k in 3: var o := OmniLight3D.new(); o.omni_range = 9.5; o.light_color = Color(0.86, 0.90, 1.0); o.light_specular = 0.0; add_child(o); _glow.append(o)
	for e: Vector2 in [Vector2(-137.0, 12.0), Vector2(194.0, 26.0)]: var l := OmniLight3D.new(); l.position = Vector3(0, e.x, 14); l.light_color = RUST; l.omni_range = e.y; l.light_energy = 5.0; add_child(l)
	pour.setup(game)


func _put(name: String, at: Vector3) -> MeshInstance3D: var m := game.view.hall.put(name, at); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); return m


## What falls here falls outwards, and is carried to the side as it goes.
func step(dt: float) -> void:
	if not anybody(): return
	if not _built: _build()
	var t := game.sim.turn
	for id: int in game.things:
		var i: MillItem = game.things[id]; if game.sim.items[id].where != "world" or i.freeze or not MillTurn.within(i.position): continue
		i.apply_central_force((t.weight(i.position) + t.sideways(i.linear_velocity)) * i.mass); i.sleeping = false
	if dt <= 0.0: return


func show_as(_dt: float) -> void:
	var now := here(); var sky := game.world.environment.sky.sky_material as ShaderMaterial
	if now:
		var round := Basis(Vector3.BACK, game.sim.turn.angle); game.sun.basis = round.inverse() * _sun; _far.basis = round.inverse(); _shine(_dt); sky.set_shader_parameter("turn", round)
	elif _here: game.sun.basis = _sun; sky.set_shader_parameter("turn", Basis.IDENTITY)
	if now != _here: game.rock.visible = not now; game.boats.visible = not now  # those are where the ship is
	_here = now; visible = now


## It comes in at the two sides, so there is most of it when it stands level with them.
func _shine(dt: float) -> void:
	if _glow.is_empty(): return
	var level := absf(game.sun.basis.z.x); var mid := roundf((game.body.position.y - MillTurn.STILL.y) / BAY) * BAY
	for k in 3: _glow[k].position = Vector3(0, mid + (k - 1) * BAY, 0); _glow[k].light_energy = 0.5 + 6.0 * smoothstep(0.35, 1.0, level)
	pour.show_as(dt); _kept = maxf(_kept * exp(-dt / KEEPS), smoothstep(0.3, 0.7, level)); game.view.hall.dim(LAMPS, snappedf(maxf(_kept, 0.12), 0.02))


func aim() -> Array[String]: return ["Find the furnace", "It let the dross float off. Nothing floats where nothing weighs."]
