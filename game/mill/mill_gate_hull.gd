class_name MillGateHull
extends Node3D
## The ring and its weigh house as the ship sees them, and the ship as she is seen from there. Built when she first makes for it, or somebody
## comes to it. Plain so far.

## Within this all of it is drawn; beyond, it is a speck with the sun on it.
const FULL := 8000.0

var game: MillGame
var _built := false
var _all := Node3D.new()
var _far := Node3D.new()
var _ship: Harrow
var _speck: MeshInstance3D
var _sun := Basis.IDENTITY
var _here := false


func setup(g: MillGame) -> void:
	game = g; _sun = g.sun.basis; add_child(_all); _all.add_child(_far); visible = false; var ball := SphereMesh.new(); ball.radius = 9.0; ball.height = 18.0; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1.0, 0.86, 0.68)
	_speck = MeshInstance3D.new(); _speck.mesh = ball; _speck.material_override = m; _speck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _speck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_speck)


func _build() -> void:
	_built = true; var steel := Hall.paint("steel", false, 0.2, false); MillRingRoom.figure(_far, false); MillRingRoom.yard(_far, steel, false); MillRingRoom.wire(_far, MillGate.WIRE[0], MillGate.WIRE[1], 0.05, steel)
	var h := MillGate.HOUSE; MillRingRoom._mesh(MillRingRoom._bar_of(Vector3(h.size.x + 0.6, h.size.y, h.size.z + 0.6)), Transform3D(Basis.IDENTITY, h.get_center()), Hall.paint("liner", false, 0.2, false), _far); var sill := MillGate.SILL; MillRingRoom._mesh(MillRingRoom._bar_of(sill.size), Transform3D(Basis.IDENTITY, sill.get_center()), steel, _far)
	# The blind that is wound in, on its roller.
	var foot := MillRing.length(0); MillRingRoom._mesh(MillRingRoom._pipe(1.1, MillRing.ROUND * 1.96), foot * Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(-37.6, MillRing.OFF, 0)), Hall.paint("liner", false, 0.05, false), _far)
	_ship = Harrow.new(game.sim.on.commons); _ship.transform = Transform3D(MillGate.LIE.inverse(), MillGate.LIE.inverse() * (MillYards.SHIP - MillGate.PLACE)); _all.add_child(_ship)


func step() -> void: if not _built and game.gate.anybody(): _build()


func show_as(_dt: float) -> void:
	var v := game.sim.voyage; var here := game.gate.here(); var off := v.ring(); visible = here or not game.yards.here() and not game.kettle.here() and not game.parasol.here() and off.length() < MillVoyage.SEEN
	if here != _here: _turned(here)
	if not visible: return
	var near := here or off.length() < FULL; if near and not _built: _build()
	transform = Transform3D(Basis.IDENTITY, MillGate.AT) if here else Transform3D(MillGate.LIE, MillGate.PLACE + off); _all.visible = near; _far.visible = not here; _speck.visible = not near
	var eye := game.camera.global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far)); _speck.scale = Vector3.ONE * maxf(1.0, far / 1500.0)
	if near: _ship.visible = here and v.here == MillVoyage.LAST and not v.going(); _ship.lit(game.sim.on.commons)


## The sky and the sun are the ship's, and it lies a quarter turn round from her.
func _turned(here: bool) -> void:
	_here = here; var sky := game.world.environment.sky.sky_material as ShaderMaterial; sky.set_shader_parameter("turn", MillGate.LIE if here else Basis.IDENTITY)
	game.sun.basis = MillGate.LIE.inverse() * _sun if here else _sun; game.rock.visible = not here; game.boats.visible = not here
