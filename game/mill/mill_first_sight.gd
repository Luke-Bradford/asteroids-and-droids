class_name MillFirstSight
extends Node3D
## A droid that has just been given another body is shown it once, by whoever made it: for a few seconds one sees what the printer sees, and then out of
## one's own eyes again. Whoever wants to be off presses anything at all, and is.

const LASTS := 4.4
## Where it stands before the printer and where the printer's eye is, in the printer's own space.
const STANDS := Vector3(0.0, 0.05, 4.5)
const EYE := Vector3(-1.25, 1.95, 2.35)
const WIDE := 52.0

var game: MillGame
var _left := 0.0
var _walker: DroidModel


func setup(g: MillGame) -> void: game = g
func on() -> bool: return _left > 0.0


## What it is now, standing where it was set down.
func begin(what: String) -> void:
	_left = LASTS; game.arms.visible = false; game.camera.fov = WIDE
	if _walker != null: _walker.visible = false
	if what == "climber": game.climb.model.own_view(false); return
	if _walker == null: _walker = DroidModel.make("repair"); _walker.scale = Vector3.ONE * MillArms.SIZE; add_child(_walker); _walker.wake(true); for l: Label3D in _walker.find_children("*", "Label3D", true, false): l.text = "M-1" if not game.follows() else "M-2"
	DroidModel.coat(_walker, game.sim.worn.has(MillMap.COAT)); _walker.visible = true


func end() -> void:
	if _left <= 0.0: return
	_left = 0.0; game.camera.fov = 72.0; game.arms.visible = true; game.shut_eyes(0.55); game.air.at("servo", game.body.position, 0.4, 1.3, 8.0)
	if _walker != null: _walker.visible = false
	if game.climb.model.get_child_count() > 0: game.climb.model.own_view(true)


## One more picture of it. It looks itself over, as anybody would: at one hand, and up at what it was made by.
func show_as(dt: float) -> void:
	if _left <= 0.0: return
	_left -= dt; if _left <= 0.0: _left = 0.001; end(); return
	var u := 1.0 - _left / LASTS; var at := game.body.position; var eye := MillMap.place("printer", EYE); game.camera.global_transform = Transform3D(Basis.IDENTITY, eye).looking_at(at + Vector3(0, 0.62 if _walker != null and _walker.visible else 0.28, 0) + Vector3(0, 0.10, 0) * u)
	game.camera.position += Vector3(0, sin(game.sim.time * 0.9) * 0.006, 0)
	if _walker == null or not _walker.visible:
		# The climber goes up and down once on its four legs, as if to try them.
		var tries := (smoothstep(0.20, 0.35, u) - smoothstep(0.45, 0.60, u)) * 0.10; game.climb.show_as(at + Vector3(0, tries, 0), game.climb.seen(dt) * Basis(Vector3.UP, game.yaw + sin(u * 9.0) * 0.10), 0.0, dt); game.climb.lit_torch(game.sim.armed); return
	_walker.transform = Transform3D(Basis(Vector3.UP, game.yaw).scaled_local(Vector3.ONE * MillArms.SIZE), at); _walker.pose(0.0, 0.0)
	var looks := smoothstep(0.15, 0.35, u) - smoothstep(0.45, 0.60, u); var up := smoothstep(0.60, 0.78, u); _walker.head.rotation = Vector3(-0.55 * looks + 0.30 * up, 0.5 * looks, 0)
