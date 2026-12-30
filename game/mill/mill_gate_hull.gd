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


func setup(g: MillGame) -> void:
	game = g; _sun = g.sun.basis; add_child(_all); _all.add_child(_far); visible = false; var ball := SphereMesh.new(); ball.radius = 9.0; ball.height = 18.0; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.86, 0.68)
	_speck = MeshInstance3D.new(); _speck.mesh = ball; _speck.material_override = m; _speck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _speck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_speck)


func _build() -> void:
	_built = true; var look := MillRingLook.new(_far); for k in MillRing.MANY: look.far_bays(k)
	var walk := Vector3(0, MillRing.WALK_Y, MillRing.WALK_Z); look._add("FarWalk", Transform3D(Basis.IDENTITY, walk)); look._add("FarBar", Transform3D(Basis.IDENTITY, MillRing.plate_at(0.0))); look._add("FarRoll", MillRing.length(0) * Transform3D(Basis.IDENTITY, Vector3(MillRingLook.ROLLER, MillRing.OFF, 0))); look._add("FarHouse", Transform3D.IDENTITY)
	MillRingRoom.yard(look, false); look.wire(MillGate.WIRE[0], MillGate.WIRE[1], 0.011); look.spread(); _paint = look.far_paint; _star = MillRingLook.star_made(); _far.add_child(_star)
	_ship = Harrow.new(game.sim.on.commons); _ship.transform = Transform3D(MillGate.LIE.inverse(), MillGate.LIE.inverse() * (MillYards.SHIP - MillGate.PLACE)); _all.add_child(_ship)


func step() -> void: if not _built and game.gate.anybody(): _build()


func show_as(_dt: float) -> void:
	var v := game.sim.voyage; var here := game.gate.here(); var off := v.ring(); visible = here or not game.yards.here() and not game.kettle.here() and not game.parasol.here() and off.length() < MillVoyage.SEEN
	if here != _here: _turned(here)
	_planet()
	if not visible: return
	var near := here or off.length() < FULL; if near and not _built: _build()
	transform = Transform3D(Basis.IDENTITY, MillGate.AT) if here else Transform3D(MillGate.LIE, MillGate.PLACE + off); _all.visible = near; _far.visible = not here; _speck.visible = not near
	var eye := game.camera.global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far)); _speck.scale = Vector3.ONE * maxf(1.0, far / 1500.0)
	if near and not here: _paint.set_shader_parameter("turn", basis.orthonormalized()); _paint.set_shader_parameter("scale", basis.get_scale().x); _paint.set_shader_parameter("middle", global_transform * MillRing.MIDDLE); _paint.set_shader_parameter("sun_way", MillGate.LIE.inverse() * _sun.z); MillRingLook.star_turned(_star, eye)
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
