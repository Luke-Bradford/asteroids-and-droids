class_name MillKettleHull
extends Node3D
## The Kettle from outside: seen across the dark from the ship, and close to by whoever is there. It is the same hull either way, told from
## the ship's side of things or from her own. Built when the ship first makes for her, or somebody comes to her.

## What she is made of, out here: tools/blender/kettle_out.py.
const SKINS := "kettle_out"
const PIECES: Array[String] = ["HullPorch", "HullHead", "HullTrunk", "HullTanks", "HullWaist", "HullHold", "HullFrame", "HullNeck", "HullTent", "HullStern", "HullRime"]
## From this far off all of her is drawn; beyond, she is a speck with the sun on it.
const FULL := 6000.0
## The light the ship keeps on her porch: how far off it is hung, along the line to the ship, and what colour it is there.
const HANGS := 70.0
const GLOW := Color(1.0, 0.70, 0.44)
## Where the ship's own lance is, that it comes from.
const LANCE := Vector3(30, 14, 44)
## Where the light the tent throws back seems to come from, how far it goes, and how much of it there is.
const TENT := Vector3(124.0, 4.0, MID + 6.0)
const TENT_REACH := 26.0
const TENT_THROWS := 20.0
const MID := MillLongWay.MID
## How soft the edge of a shadow is while somebody is out here: there is no air, and what throws it stands a hand's breadth off.
const SHARP := 1.2
## And how finely it is worked out, nearest first, as shares of how far off that goes at all: a rail a metre from one's eye has to throw a straight line.
const CLOSE := Vector3(0.03, 0.075, 0.24)

var game: MillGame
var _built := false
var _all := Node3D.new()
var _ship: Harrow
var _lamp: SpotLight3D
var _pale: OmniLight3D
var _speck: MeshInstance3D
var _leaves: Array[Array] = []
var _was: Array[float] = []
var _sun := Basis.IDENTITY
var _here := false


func setup(g: MillGame) -> void:
	game = g; _sun = g.sun.basis; add_child(_all); visible = false; var ball := SphereMesh.new(); ball.radius = 6.0; ball.height = 12.0; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(0.9, 0.95, 1.0) * 2.0
	_speck = MeshInstance3D.new(); _speck.mesh = ball; _speck.material_override = m; _speck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _speck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_speck)


func _put(name: String, at: Vector3, on: Node3D, moves := false) -> MeshInstance3D: var m := game.view.hall.put(name, at, 0.0, moves, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(on, false); return m


## The skins of all this. The great leaves wear them too, that are seen from her hold as well: so her rooms ask for them again, once they have loaded
## the leaves as they are without.
static func worn(hall: Hall) -> void:
	var was: Fitted = hall.fitted.get(PIECES[0]); hall.wear(was if was != null else Fitted.new(SKINS))


func _build() -> void:
	var hall := game.view.hall
	worn(hall)
	await game.ahead.breath(); var was := hall.filth; hall.filth = 0.15; hall.aired = false
	for name in PIECES: _put(name, Vector3.ZERO, _all); await game.ahead.breath()
	_ship = Harrow.new(game.sim.on.commons); _ship.transform = Transform3D(MillKettle.LIES.inverse(), MillKettle.LIES.inverse() * (MillYards.SHIP - MillKettle.PLACE)); _all.add_child(_ship); await game.ahead.breath()
	hall.filth = 0.0
	for k in MillAft.LEAVES:
		var n := MillAftRoom.hinge(k); _all.add_child(n); var near := Node3D.new(); n.add_child(near); _put("GreatLeaf", Vector3.ZERO, near, true); var far := Node3D.new(); far.position = Vector3(0, 0, MillAftRoom.HALF); near.add_child(far); _put(MillAftRoom.OUTER[k], Vector3.ZERO, far, true); _leaves.append([near, far, n]); _was.append(-1.0)
	hall.filth = was; hall.aired = true
	var way := (MillKettle.LIES.inverse() * (LANCE - MillKettle.PLACE)).normalized(); _lamp = SpotLight3D.new(); _lamp.position = MillKettle.PORCH + way * HANGS; _lamp.basis = Basis.looking_at(-way); _lamp.spot_range = HANGS * 1.5; _lamp.spot_angle = rad_to_deg(atan(MillKettle.LIT * 1.15 / HANGS)); _lamp.spot_angle_attenuation = 0.35; _lamp.spot_attenuation = 0.2; _lamp.light_color = GLOW; _lamp.light_energy = 5.0; _lamp.light_specular = 0.3; _lamp.shadow_enabled = game.settings.quality > 0; _all.add_child(_lamp)
	# The torn tent stands in the sun, forty metres of pale cloth, right before the end of her hold that has none: that is what lights it.
	_pale = OmniLight3D.new(); _pale.position = TENT; _pale.omni_range = TENT_REACH; _pale.omni_attenuation = 0.7; _pale.light_color = Color(1.0, 0.95, 0.86); _pale.light_energy = TENT_THROWS; _pale.light_specular = 0.0; _pale.light_volumetric_fog_energy = 0.0; _all.add_child(_pale)
	_solids(); _built = true


## What is bumped into and walked on, all of it plain. Nothing of it stands where her rooms are.
func _solids() -> void:
	var solid := func(from: Vector3, to: Vector3) -> void: MillSolid.box(_all, (to - from).abs(), (from + to) * 0.5)
	# Her head, but for the porch; and what goes on from it.
	for s: float in [-1.0, 1.0]:
		solid.call(Vector3(s * 1.96, -1.3, 0.75), Vector3(s * 5.0, 4.1, 1.28)); solid.call(Vector3(s * 4.55, -1.3, 1.0), Vector3(s * 5.15, 4.1, -13.6)); solid.call(Vector3(s * 1.1, -1.3, -20.2), Vector3(s * 5.0, 4.1, -20.7))
		solid.call(Vector3(5.0, -0.9, MID + s * 1.95), Vector3(34.0, 3.6, MID + s * 2.35)); solid.call(Vector3(34.0, -0.9, MID + s * 3.45), Vector3(53.8, 4.0, MID + s * 3.95))
		solid.call(Vector3(53.7, -7.5, MID + s * 8.44), Vector3(111.0, 9.6, MID + s * 8.62)); solid.call(Vector3(53.6, -7.5, MID + s * 3.7), Vector3(53.9, 9.5, MID + s * 8.6)); solid.call(Vector3(110.9, -7.5, MID + s * 5.0), Vector3(111.2, 9.5, MID + s * 8.6))
		# The frames between the leaves, as far out as they go. Where one is broken it is let be.
		for k in 5: solid.call(Vector3(minf(54.5 + 14.0 * k, 110.3) - 0.6, -7.4, MID + s * 8.62), Vector3(minf(54.5 + 14.0 * k, 110.3) + 0.6, STANDS.get(Vector2i(int(s), k), 9.5), MID + s * 11.15))
		for x: float in [6.3, 20.4]: _drum(Vector3(x + 6.6, -4.9, MID + s * 4.0), 3.6, 13.0)
	solid.call(Vector3(-4.6, -1.3, -13.6), Vector3(-5.1, 4.1, -20.4)); solid.call(Vector3(4.6, 3.7, -13.6), Vector3(5.1, 4.1, -20.4)); solid.call(Vector3(-2.0, 3.0, 0.75), Vector3(2.0, 4.1, 1.28)); solid.call(Vector3(-2.0, -1.3, 0.75), Vector3(2.0, -0.35, 1.28))
	solid.call(Vector3(-1.2, -1.3, -20.2), Vector3(1.2, 0.6, -20.7)); solid.call(Vector3(-1.2, 2.4, -20.2), Vector3(1.2, 4.1, -20.7)); solid.call(Vector3(-1.2, 0.6, -20.3), Vector3(1.2, 2.4, -20.45))
	for y: Array in [[3.75, 4.24], [-1.45, -1.0]]: solid.call(Vector3(-4.9, y[0], 1.2), Vector3(4.9, y[1], -20.6))
	for y: Array in [[3.2, 3.62], [-0.92, -0.55]]: solid.call(Vector3(5.0, y[0], MID - 2.0), Vector3(34.0, y[1], MID + 2.0))
	for y: Array in [[3.6, 4.08], [-1.08, -0.65]]: solid.call(Vector3(34.0, y[0], MID - 3.6), Vector3(53.8, y[1], MID + 3.6))
	for y: Array in [[9.42, 9.60], [-7.60, -7.42]]: solid.call(Vector3(53.7, y[0], MID - 8.6), Vector3(111.0, y[1], MID + 8.6))
	solid.call(Vector3(53.6, 4.0, MID - 3.7), Vector3(53.9, 9.5, MID + 3.7)); solid.call(Vector3(53.6, -7.5, MID - 3.7), Vector3(53.9, -1.1, MID + 3.7)); solid.call(Vector3(47.5, 4.1, MID - 2.8), Vector3(53.1, 6.7, MID + 2.8))
	# What stands on her top.
	for k: float in [0.0, 2.0, 4.0]: var x := minf(54.5 + 14.0 * k, 109.7); var high: float = STANDS[Vector2i(1, int(k))]; solid.call(Vector3(x - 0.7, high - 0.7, MID - 11.1), Vector3(x + 0.7, high - 0.2, MID + 11.1))
	_drum(Vector3(102.3, 12.45, MID - 5.2), 2.45, 11.0); _drum(Vector3(89.9, 12.45, MID + 5.2), 2.45, 11.0)
	# The neck, the tent's ribs, the shield, the boom and the engine.
	_drum(Vector3(113.2, 1.0, MID), 5.0, 4.4); _drum(Vector3(120.0, 1.0, MID), 3.4, 9.6); _drum(Vector3(-8.0, 1.4, MID + 6.8), 4.5, 5.6); _drum(Vector3(-41.2, 1.4, MID + 6.8), 3.4, 8.6); solid.call(Vector3(-37.0, -0.2, MID + 5.2), Vector3(-10.9, 3.0, MID + 8.4))
	for k in RIBS: for i in 5: if RIBS_WHOLE[k] > i * 0.2: _rod(rib(k, i * 0.2), rib(k, minf((i + 1) * 0.2, RIBS_WHOLE[k])), 0.2)


const RIBS := 12
## Which of the frames down her sides is broken, and how high it still stands (BROKEN in tools/blender/kettle_out.py).
const STANDS := {Vector2i(1, 1): 1.2, Vector2i(-1, 3): 3.4, Vector2i(1, 0): 13.8, Vector2i(-1, 0): 13.8, Vector2i(1, 2): 16.0, Vector2i(-1, 2): 16.0, Vector2i(1, 4): 12.6, Vector2i(-1, 4): 12.6}
const RIBS_WHOLE: Array[float] = [1.0, 1.0, 1.0, 1.0, 0.55, 1.0, 1.0, 1.0, 1.0, 0.35, 1.0, 1.0]
## A place on rib k of the tent, as the model has it.
static func rib(k: int, u: float) -> Vector3: var a := deg_to_rad(360.0 / RIBS * k + 11.0); var out := 3.6 + 16.4 * pow(sin(u * PI * 0.5), 0.9); return Vector3(124.0 + 30.0 * pow(u, 1.35), 1.0 + out * sin(a), MID + out * cos(a))


func _round(at: Transform3D, wide: float, long: float) -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = wide; s.height = long; c.shape = s; b.add_child(c); b.transform = at; b.collision_mask = 0; _all.add_child(b)
func _drum(at: Vector3, wide: float, long: float) -> void: _round(Transform3D(Basis(Vector3.BACK, PI * 0.5), at), wide, long)
func _rod(a: Vector3, b: Vector3, wide: float) -> void: _round(Transform3D(Basis(Quaternion(Vector3.UP, (b - a).normalized())), (a + b) * 0.5), wide, a.distance_to(b))


## On the clock of the physics: there has to be something to stand on before anybody does.
func step() -> void: if not _built and game.kettle.anybody(): game.ahead.now(self)


func show_as(_dt: float) -> void:
	var v := game.sim.voyage; var here := game.kettle.here(); var off := v.kettle(); visible = here or not game.yards.here() and off.length() < MillVoyage.SEEN
	if here != _here: _turned(here)
	if not visible: return
	if here and not MillKettle.inside(game.camera.global_position): game.sun.shadow_blur = SHARP; game.sun.directional_shadow_split_1 = CLOSE.x; game.sun.directional_shadow_split_2 = CLOSE.y; game.sun.directional_shadow_split_3 = CLOSE.z
	var near := here or off.length() < FULL; if near and not _built: game.ahead.now(self)
	transform = Transform3D(Basis.IDENTITY, MillKettle.AT) if here else Transform3D(MillKettle.LIES, MillKettle.PLACE + off); _all.visible = near; _speck.visible = not near
	var eye := game.camera.global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far)); _speck.scale = Vector3.ONE * maxf(1.0, far / 1500.0)
	if not near: return
	var there := v.here == MillVoyage.OUTER and not v.going(); _ship.visible = here and there; _ship.lit(game.sim.on.commons); _lamp.visible = there and game.sim.intake.pull(game.sim) > 0.0
	_pale.visible = not (here and MillKettle.inside(eye))  # it casts no shadows: her own rooms are not to see it
	for k in _leaves.size():
		# Those one can touch are drawn by the rooms they are wound from.
		(_leaves[k][2] as Node3D).visible = not here; if _was[k] != game.sim.kettle.aft.leaves[k]: _was[k] = game.sim.kettle.aft.leaves[k]; MillAftRoom.unfold(k, _leaves[k][0], _leaves[k][1], _was[k])


## The sky and the sun are the ship's, and she lies a quarter turn round from her.
func _turned(here: bool) -> void:
	if not here: Hall.reach(game.sun, false)
	_here = here; var sky := game.world.environment.sky.sky_material as ShaderMaterial; sky.set_shader_parameter("turn", MillKettle.LIES if here else Basis.IDENTITY)
	game.sun.basis = MillKettle.LIES.inverse() * _sun if here else _sun; game.rock.visible = not here; game.boats.visible = not here
