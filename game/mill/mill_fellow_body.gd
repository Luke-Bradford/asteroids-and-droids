class_name MillFellowBody
extends Node3D
## The Kettle's second droid as it is seen: still in the ice, scraping at it, carrying a block past somebody half asleep, or waiting for them to
## get up; or at home in the garden. What it does is MillFellow's business. There is one of these in either place, and only one is seen.

const NAME := "K-2"
## Its lamp, from where it stands: a little in front of its face. Where a block is carried.
const LAMP := Vector3(0, 1.02, -0.38)
const HOLDS := Vector3(0, 0.80, -0.92)
## Metres to a whole stride, seconds to a stroke of the scraper, and how near somebody must be for it to look at them.
const STRIDE := 0.62
const STROKE := 1.9
const LOOKS := 5.0
## How much of it has ice on it while it is held, and how fast that goes when it stirs.
const CRUST := 0.38
const SHEDS := 0.10

var game: MillGame
## From where its places are measured, and whether this is the one at home.
var _from := Vector3.ZERO
var _home := false
var _model := DroidModel.make("repair", [DroidModel.MAST, DroidModel.ICE])
var _block: MeshInstance3D
var _was := MillFellow.HELD
var _at := Vector3.ZERO
var _stride := 0.0
var _beat := 0.0
## What has set on its head, its hands and its feet, and how much of that there still is.
var _crust: ShaderMaterial
var _set := 0.0


func setup(g: MillGame, from: Vector3, home := false) -> void:
	game = g; _from = from; _home = home; _model.scale = Vector3.ONE * MillArms.SIZE; add_child(_model); _model.wake(false)
	for l: Label3D in _model.find_children("*", "Label3D", true, false): l.text = NAME
	_block = MeshInstance3D.new(); var x := BoxMesh.new(); x.size = Vector3(0.52, 0.46, 0.44); _block.mesh = x; _block.material_override = Hall.ice(); _block.position = HOLDS; _block.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _block.visible = false; _model.add_child(_block); _stand(g.sim)
	if not home and g.sim.kettle.fellow.does(g.sim) == MillFellow.HELD: _crusted()


func lamp() -> Vector3: return _model.transform * (LAMP / MillArms.SIZE)


## Where it looks from.
func eye() -> Transform3D: return _model.head.global_transform.orthonormalized()


func _stand(s: MillSim) -> void: _at = s.kettle.fellow.stands(s); _model.position = _at; _model.rotation.y = s.kettle.fellow.faces(s)


## A hundred years in the cold have left their mark on whatever of it sticks out.
func _crusted() -> void:
	_crust = ShaderMaterial.new(); _crust.shader = load("res://mill/crust.gdshader"); _crust.set_shader_parameter("lumps", Hall.ice().get_shader_parameter("lumps")); _set = CRUST; var on: Array[Node] = [_model.head]
	for a: Dictionary in _model.arms: on.append(a.fore)
	for l: Dictionary in _model.legs: on.append(l.thigh)
	for n in on: for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []): m.material_overlay = _crust


## Let go of, by hand or by heat.
func thaws() -> void:
	game.air.at("servo", _from + _at + Vector3(0, 0.8, 0), 0.9, 0.5, 30.0); game.air.at("crack", _from + _at, 0.8, 0.9, 26.0)


func _shed(dt: float) -> void:
	_set -= dt * SHEDS; if _set > 0.0: return
	_crust = null; for m: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false): m.material_overlay = null


func show_as(dt: float) -> void:
	var g := game; var s := g.sim; var f := s.kettle.fellow; visible = f.home == _home; if not visible: return
	var does := f.does(s)
	if does != _was:
		if _was == MillFellow.HELD: _model.wake(true)
		elif does == MillFellow.HELD: _model.wake(false)
		if does == MillFellow.CARRYING or does == MillFellow.DONE or dt == 0.0: _stand(s)
		_was = does
	if _crust != null: _crust.set_shader_parameter("much", _set); if does != MillFellow.HELD: _shed(dt)
	_block.visible = does == MillFellow.CARRYING; if does == MillFellow.HELD: _stand(s); return
	var to := f.stands(s); var walked := Vector2(_at.x - to.x, _at.z - to.z).length(); _at = _at.lerp(to, minf(1.0, dt * 9.0)); _model.position = _at; _model.rotation.y = rotate_toward(_model.rotation.y, f.faces(s), dt * 2.2)
	var goes := walked > 0.004 and does in [MillFellow.SCRAPES, MillFellow.HOME] and f.at < 0; _stride += MillFellow.WALKS * dt / STRIDE * float(goes); _model.pose(_stride if does != MillFellow.CARRYING else 0.3, 1.0 if goes or does == MillFellow.CARRYING else 0.0)
	var works := does in [MillFellow.SCRAPES, MillFellow.HOME] and f.at >= 0; _beat += dt / STROKE * float(works)
	for k in _model.arms.size():
		var up: Node3D = _model.arms[k].upper; var fore: Node3D = _model.arms[k].fore
		if works: var u := 0.5 - 0.5 * cos(_beat * TAU); up.rotation.x = lerpf(-0.35, 0.35, u) - 0.1 * k; fore.rotation.x = lerpf(1.25, 0.45, u)
		elif does == MillFellow.CARRYING: up.rotation.x = -0.75; fore.rotation.x = 0.95
	if works and not _home and fmod(_beat, 1.0) < dt / STROKE: g.air.at("scrape", _from + lamp(), 0.30, randf_range(0.8, 1.0), 14.0)
	# It looks at whoever is near.
	var eye := g.camera.global_position - _from; var off := _model.transform.affine_inverse() * eye; var near := eye.distance_to(_at) < LOOKS and off.z < 0.3 and does != MillFellow.CARRYING
	var look := Vector3(clampf(atan2(off.y - 0.80, Vector2(off.x, off.z).length()), -0.5, 0.6), clampf(atan2(-off.x, -off.z), -1.1, 1.1), 0) if near else Vector3(-0.15, 0, 0); _model.head.rotation = _model.head.rotation.lerp(look, minf(1.0, dt * 3.0))
