class_name MillFirstSight
extends Node3D
## A droid that is given another body sees it made: the printer's ring goes up over the dish and there it stands, from its feet to its lamps. It tries
## itself, the ship blinks, and one looks out of its own eyes. The first time in full, and after that as fast as the ring will go. Whoever wants to be
## off presses anything at all, and is.

## How long the dark lasts that it begins in, how long the ring takes, and how long it then stands there: the first time, and every other.
const DARK := 0.75
const MAKES: Array[float] = [3.4, 1.3]
const TRIES: Array[float] = [3.0, 0.7]
## Where it is set down before the printer, and where one sees it from, in the printer's own space.
const STANDS := Vector3(0.0, 0.05, 4.5)
const EYE := Vector3(-1.75, 1.95, 4.35)
const WIDE := 46.0
## How tall each is, standing.
const TALL := {"walker": 1.62, "climber": 0.80}

var game: MillGame
var _left := 0.0
var _lasts := 1.0
var _makes := 1.0
var _done := -1.0
var _walker: DroidModel
var _skins := MillFold.new()
var _had := {}


func setup(g: MillGame) -> void: game = g
func on() -> bool: return _left > 0.0


func begin(what: String) -> void:
	var again := int(_had.has(what)); _had[what] = true; _makes = MAKES[again]; _lasts = DARK + _makes + TRIES[again]; _left = _lasts; _done = 0.0; game.arms.visible = false; game.camera.fov = WIDE
	if _walker != null: _walker.visible = false
	if what == "climber": game.climb.model.own_view(false)
	else:
		if _walker == null: _walker = DroidModel.make("repair"); _walker.scale = Vector3.ONE * MillArms.SIZE; add_child(_walker); _walker.wake(true); for l: Label3D in _walker.find_children("*", "Label3D", true, false): l.text = "M-1" if not game.follows() else "M-2"
		DroidModel.coat(_walker, game.sim.worn.has(MillMap.COAT)); _walker.visible = true
	var dish := MillMap.place("printer", MillMap.DISH); _skins.strip(_model(), what, dish.y - 0.02, TALL[what]); _skins.make(0.0); game.air.at("print", dish, 1.0, 0.8 if again == 0 else 1.3, 14.0)


func _model() -> Node3D: return _walker if _walker != null and _walker.visible else game.climb.model as Node3D


func end() -> void:
	if _left <= 0.0: return
	_left = 0.0; _skins.put_back(); game.view.draws = -1.0; game.camera.fov = 72.0; game.arms.visible = true; game.shut_eyes(0.55); game.air.at("servo", game.body.position, 0.4, 1.3, 8.0)
	if _walker != null: _walker.visible = false
	if game.climb.model.get_child_count() > 0: game.climb.model.own_view(true)


## One more picture of it. Made, it looks itself over, as anybody would: at one hand, and up at what it was made by.
func show_as(dt: float) -> void:
	if _left <= 0.0: return
	_left -= dt; if _left <= 0.0: _left = 0.001; end(); return
	var since := _lasts - _left; var made := clampf((since - DARK) / _makes, 0.0, 1.0); var u := clampf((since - DARK - _makes) / (_lasts - DARK - _makes), 0.0, 1.0); var what := "walker" if _model() == _walker else "climber"; var dish := MillMap.place("printer", MillMap.DISH)
	if _done < 1.0:
		_skins.make(made); game.view.draws = made * (TALL[what] as float)
		if made >= 1.0: _skins.put_back(); game.view.draws = (TALL[what] as float) + 0.25; game.air.at("servo", dish, 0.7, 0.9, 12.0); game.air.at("charge", dish, 0.35, 1.5, 12.0)
		_done = made
	var eye := MillMap.place("printer", EYE).lerp(dish, 0.10 * smoothstep(0.0, 1.0, since / _lasts)); game.camera.global_transform = Transform3D(Basis.IDENTITY, eye).looking_at(dish + Vector3(0, (TALL[what] as float) * 0.5, 0)); game.camera.position += Vector3(0, sin(game.sim.time * 0.9) * 0.006, 0)
	var faces := Basis(Vector3.UP, game.yaw + PI)
	if what == "climber":
		# It goes up and down once on its four legs, as if to try them.
		var m := game.climb.model; var tries := (smoothstep(0.20, 0.35, u) - smoothstep(0.45, 0.60, u)) * 0.10 * float(_lasts > 4.0); m.transform = Transform3D(faces * Basis(Vector3.UP, sin(u * 9.0) * 0.10 * float(_lasts > 4.0)), dish); m.body.position.y = ClimberModel.HEIGHT + tries
		for k in ClimberModel.LEGS: m.foot(k, m.transform.affine_inverse() * (Transform3D(faces, dish) * (m.rest(k) * 0.86)))
		game.climb.lit_torch(game.sim.armed and made >= 1.0); return
	_walker.transform = Transform3D(faces.scaled_local(Vector3.ONE * MillArms.SIZE), dish); _walker.pose(0.0, 0.0)
	var looks := smoothstep(0.15, 0.35, u) - smoothstep(0.45, 0.60, u); var up := smoothstep(0.60, 0.78, u); _walker.head.rotation = Vector3(-0.55 * looks + 0.30 * up, 0.5 * looks, 0)
