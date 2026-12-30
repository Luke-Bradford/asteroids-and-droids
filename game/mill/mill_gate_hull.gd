class_name MillGateHull
extends Node3D
## The ring and its weigh house as the ship sees them, and the ship as she is seen from there. Built when she first makes for it, or somebody
## comes to it.

## Within this all of it is drawn; beyond, it is a speck with the sun on it.
const FULL := 8000.0
## How wide the ringed planet stands in the sky where she has always been, and from out here, from its middle, in radians: the Gate is a long way off from it.
const PLANET := Vector2(0.42, 0.035)

var game: MillGame
var _built := false
var _all := Node3D.new()
var _far := Node3D.new()
var _ship: Harrow
var _speck: MeshInstance3D
var _sun := Basis.IDENTITY
var _here := false
var _wide := PLANET.x
var _paint: ShaderMaterial
var _star: MeshInstance3D
## How far the strap has let go of what hangs in the middle, 0 to 1; the ring's own room looks here as well.
var freed := -1.0
const FREES := 4.0
var _boat: Node3D
## The way the boat takes, told from the weigh house, from where she lay off the lock: out past the house, up over the ring, and down through it.
const UP_OVER := 170.0
const AWAY := Vector3(-60, 50, 130)
## How small she is once she has come out over there, and in how long she is out of sight.
const FAR_OFF := Vector2(0.9, 0.10)
const FADES := 40.0


func setup(g: MillGame) -> void:
	game = g; _sun = g.sun.basis; add_child(_all); _all.add_child(_far); visible = false; var ball := SphereMesh.new(); ball.radius = 9.0; ball.height = 18.0; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.86, 0.68)
	_speck = MeshInstance3D.new(); _speck.mesh = ball; _speck.material_override = m; _speck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _speck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_speck)


func _build() -> void:
	_built = true; var look := MillRingLook.new(_far); look.specks = true; for k in MillRing.MANY: look.far_bays(k)
	var walk := Vector3(0, MillRing.WALK_Y, MillRing.WALK_Z); look._add("FarWalk", Transform3D(Basis.IDENTITY, walk)); look._add("FarBar", Transform3D(Basis.IDENTITY, MillRing.plate_at(0.0))); look._add("FarRoll", MillRing.length(0) * Transform3D(Basis.IDENTITY, Vector3(MillRingLook.ROLLER, MillRing.OFF, 0))); look._add("FarHouse", Transform3D.IDENTITY); for t in MillRingLook.beam(): look._add("SpeckGirder", t)
	look.stayed()
	MillRingRoom.yard(look, false); look.wire(MillGate.WIRE[0], MillGate.WIRE[1], 0.011); look.spread(); _paint = look.far_paint; _star = MillRingLook.star_made(); _far.add_child(_star)
	_ship = Harrow.new(game.sim.on.commons); _ship.transform = Transform3D(MillGate.LIE.inverse(), MillGate.LIE.inverse() * (MillYards.SHIP - MillGate.PLACE)); _all.add_child(_ship)


## The boat's middle and how she lies, so far on her way.
static func goes(u: float) -> Transform3D:
	var a := MillGate.LIE.inverse() * (MillTender.STANDS_OFF - MillGate.PLACE); var d := MillRing.MIDDLE; var b := a + MillGate.LIE.inverse() * AWAY.rotated(Vector3.UP, PI * 0.5); var c := d + MillRing.FACES * UP_OVER; var at := func(t: float) -> Vector3: return a.bezier_interpolate(b, c, d, t)
	var t := u * u * (1.6 - 0.6 * u); var way: Vector3 = ((at.call(minf(1.0, t + 0.01)) as Vector3) - (at.call(maxf(0.0, t - 0.01)) as Vector3)).normalized(); var turn := Basis.looking_at(way, Vector3.UP) if absf(way.y) < 0.98 else Basis.looking_at(way, MillRing.FOOT)
	var was := MillGate.LIE.inverse(); return Transform3D(Basis(Quaternion(was).slerp(Quaternion(turn), smoothstep(0.0, 0.22, u))), at.call(t))


## She goes; and three seconds after she is in, small, she is there.
func _sails(eye: Vector3) -> void:
	var f := game.sim.forty; var on := f.phase == MillForty.GOES; if on and _boat == null: _boat = game.dray.like_her(); _all.add_child(_boat)
	if _boat == null: return
	var s := f.sails(); _boat.visible = on and (s < 1.0 or f.across()); if not _boat.visible: return
	if s < 1.0:
		var at := goes(s); var near := clampf(at.origin.distance_to(MillRing.MIDDLE) / maxf(MillRingLook.mouth(f.wide), 0.1), 0.0, 1.0); _boat.transform = at.scaled_local(Vector3.ONE * lerpf(FAR_OFF.x, 1.0, near)); return
	# What is seen in the open way is what lies beyond it: whoever looks sees her there, going on.
	var since := f.since - MillForty.SAILS - MillSleeve.LATE; var to := (_all.global_transform.affine_inverse() * eye - MillRing.MIDDLE).normalized(); var u := clampf(since / FADES, 0.0, 1.0); var side := Vector3.UP.cross(to).normalized(); var open := MillRingLook.mouth(f.wide)
	_boat.visible = open > 2.0; _boat.transform = Transform3D(Basis.looking_at((side * 0.8 - to * 0.6).normalized()).scaled(Vector3.ONE * lerpf(FAR_OFF.x, FAR_OFF.y, sqrt(u))), MillRing.MIDDLE + to * (open + 0.6) + (side * lerpf(0.34, 0.52, u) + Vector3.UP * lerpf(0.06, -0.04, u)) * open)


func step() -> void: if not _built and game.gate.anybody(): _build()


func show_as(dt: float) -> void:
	var loose := float(not game.sim.gate.ring.strap); freed = loose if freed < 0.0 else move_toward(freed, loose, dt / FREES)
	var v := game.sim.voyage; var here := game.gate.here(); var off := v.ring(); visible = here or not game.yards.here() and not game.kettle.here() and not game.parasol.here() and off.length() < MillVoyage.SEEN
	if here != _here: _turned(here)
	_planet()
	if not visible: return
	var near := here or off.length() < FULL; if near and not _built: _build()
	transform = Transform3D(Basis.IDENTITY, MillGate.AT) if here else Transform3D(MillGate.LIE, MillGate.PLACE + off); _all.visible = near; _far.visible = not here; _speck.visible = not near
	var eye := game.camera.global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far)); _speck.scale = Vector3.ONE * maxf(1.0, far / 1500.0)
	if near and not here: _paint.set_shader_parameter("turn", basis.orthonormalized()); _paint.set_shader_parameter("scale", basis.get_scale().x); _paint.set_shader_parameter("middle", global_transform * MillRing.MIDDLE); _paint.set_shader_parameter("sun_way", MillGate.LIE.inverse() * _sun.z); MillRingLook.star_turned(_star, eye)
	if near: MillRingRoom.star(_star, MillRingLook.looks(game.sim.forty.wide, freed)); _paint.set_shader_parameter("way_light", MillRingLook.shines(game.sim.forty.wide)); _sails(eye)
	if near: _ship.visible = here and v.here == MillVoyage.LAST and not v.going(); _ship.lit(game.sim.on.commons)


## She has days to get here, and all the while it grows smaller behind her.
func _planet() -> void:
	var v := game.sim.voyage; var far := float(v.here == MillVoyage.LAST); if v.going(): far = 1.0 - v.gone if v.here == MillVoyage.LAST else v.gone if v.bound == MillVoyage.LAST else 0.0
	var wide := lerpf(PLANET.x, PLANET.y, smoothstep(0.0, 1.0, far)); if is_equal_approx(wide, _wide): return
	_wide = wide; (game.world.environment.sky.sky_material as ShaderMaterial).set_shader_parameter("planet_size", wide)


## The sky and the sun are the ship's, and it lies a quarter turn round from her.
func _turned(here: bool) -> void:
	_here = here; var sky := game.world.environment.sky.sky_material as ShaderMaterial; sky.set_shader_parameter("turn", MillGate.LIE if here else Basis.IDENTITY)
	game.sun.basis = MillGate.LIE.inverse() * _sun if here else _sun; game.rock.visible = not here; game.boats.visible = not here
