class_name MillTom
extends Node3D
## Long Tom as it is seen from the ship: the same pieces as one climbs about in, going round, and nothing in them. A long way off it is two
## lights that turn about nothing. Built when she first makes for it.

## The lights at its two ends, each its colour, and how far off one is drawn bigger so as to stay a speck.
const LIGHTS: Array = [[TomCoat.LAMP, TomCoat.GLOW, 1.0], [Vector3(-7.5, 232.8, 0), Color(1.0, 0.80, 0.55), 1.0]]
const SPECK := 260.0
const FULL := 3600.0
## Within this its four ropes are seen strand by strand: past it they are lines.
const ROPES_NEAR := 110.0
## Within this the bays themselves can be made out through its windows. Before that they are not drawn.
const BAYS_NEAR := 150.0

var game: MillGame
var _built := false
var _all := Node3D.new()
var _bulbs: Array[MeshInstance3D] = []
var _ropes: Array[Node3D] = []
var _head: MeshInstance3D
var _coat: TomCoat
var _bays: Array[Node3D] = []


func setup(g: MillGame) -> void:
	game = g; add_child(_all); visible = false; var ball := SphereMesh.new(); ball.radius = 0.6; ball.height = 1.2
	for e: Array in LIGHTS:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = (e[1] as Color) * 5.0; var b := MeshInstance3D.new(); b.mesh = ball; b.material_override = m; b.position = e[0]; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(b); _bulbs.append(b)


func _build() -> void:
	var hall := game.view.hall; if not hall.pieces.has("TomBay"): hall._load(MillYards.PATH)
	var was := hall.filth; hall.filth = 0.5; hall.aired = false
	for e: Array in MillYards.pieces():
		if e[0] == MillYards.FELT: continue
		await game.ahead.breath()
		_hang(e[0], e[1])
		if e[0] == "TomRopes": _ropes.append(_all.get_child(-1)); MillYards.laid(_all.get_child(-1))
		else: _bays.append(_all.get_child(-1))
	await game.ahead.breath(); _coat = TomCoat.new(); _all.add_child(_coat); await game.ahead.breath()
	_head = MillHomes.head(hall, _all, Transform3D(MillTurn.OVER, Vector3(0, -MillHome.DECK, 0)), true)
	# The rope hangs in it whether anybody is there or not.
	var top := Vector3(MillPot.OUT, MillPour.TOP_Y, 0); _hang("TomWheel", top); for k in int((MillPour.TOP_Y - MillPour.FLOOR) / MillPour.LENGTH): _hang("TomRope", top - Vector3(0, (k + 1) * MillPour.LENGTH, 0)); _bays.append(_all.get_child(-1)); MillYards.laid(_all.get_child(-1), true); await game.ahead.breath()
	hall.filth = was; hall.aired = true; _built = true


func _hang(name: String, at: Vector3) -> void: var m := game.view.hall.put(name, at, 0.0, true, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(_all, false)


## Each drawn frame.
func show_as(_dt: float) -> void:
	var v := game.sim.voyage; var off := v.stands(); visible = not game.yards.here() and off.length() < MillVoyage.SEEN; if not visible: return
	var near := off.length() < FULL - MillTurn.PLACE.length(); if near and not _built: game.ahead.now(self)
	transform = Transform3D(Basis(Vector3.BACK, game.sim.turn.angle), MillTurn.PLACE + off); _all.visible = near
	# Past what the eye is drawn to, along the same line and no farther.
	var eye := get_viewport().get_camera_3d().global_position; var far := position.distance_to(eye); var most := game.camera.far * 0.8
	if far > most: position = eye + (position - eye) * (most / far); basis = basis.scaled(Vector3.ONE * (most / far))
	var close := far < ROPES_NEAR
	for m in _ropes: m.visible = close
	if near: var bays := far < BAYS_NEAR; _coat.alone(not bays); _coat.strung(not close); _coat.lit(game.sun.global_basis.z, TomCoat.FILL); for m in _bays: m.visible = bays
	# Near by, the lower one is a lantern in a cage.
	_bulbs[0].visible = far > BAYS_NEAR
	# The upper one is somebody's lamp. It can be put out.
	_bulbs[1].visible = game.sim.working("lamp"); if _head != null: MillHomes.burn(_head, _bulbs[1].visible)
	for b in _bulbs: b.scale = Vector3.ONE * maxf(1.0, far / SPECK)
