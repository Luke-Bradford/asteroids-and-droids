class_name MillAhead
extends Node
## Great places far off are built before anybody comes to them: a little in every picture, from when she makes for one. Built all at once, on the first
## step aboard, each stopped the game for seconds, and for whoever had stayed on the ship as well. Whoever comes sooner than it is done has the rest of it
## done at once. dev/first_sight.gd measures both.
##
## What builds lends itself to it by saying `await game.ahead.breath()` wherever it could stop for a moment. Then the hall is as others left it: how
## dirty, on which switch and in what air it hangs things up is put aside, and taken up again after.

## How much of a picture's time it may take, in microseconds. What cannot be stopped in the middle takes longer.
const EACH := 4000
## What is read from the disk for each place, on other threads, before anything is made of it: folders under assets/models, and single files.
const READS := {
	"yards": ["yards", "tom", "shaft", "shaft_skins", "pour", "melt", "melt_skins", "casting", "homes", "homes_skins", "berths", "res://assets/marks/shaft.png", "res://assets/marks/melt.png", "res://assets/marks/casting.png", "res://assets/marks/casting_plan.png"],
	"cold": ["kettle", "kettle_aft", "mess", "aft", "kettle_out", "res://assets/marks/kettle_out.png", "res://assets/marks/aft.png", "res://assets/marks/mess.png", "res://mill/crust.png", "res://mill/crust_n.png", "res://mill/crust_orm.png"],
	"bright": ["parasol", "parasol_hull", "parasol_deck", "parasol_ground", "parasol_left", "ward", "ward_shell", "sitter", "res://assets/marks/parasol_deck.png", "res://assets/marks/parasol_left.png", "res://assets/marks/ward.png", "res://assets/marks/ward_shell.png", "res://assets/marks/sitter.png", "res://assets/textures/parasol_hull/light.webp", "res://assets/textures/parasol_hull/marks.png", "res://assets/textures/parasol_hull/page.webp"],
	"gate": ["ring", "weigh_house", "res://assets/marks/weigh.png"],
}

signal _go
var game: MillGame
var _todo: Array[Node3D] = []
var _done: Array[String] = []
var _asked: Array[String] = []
var _held: Array[Resource] = []
var _runs := false
## Whom somebody is waiting for.
var _till: Node3D
var _since := 0
var _lent: Array = []


func setup(g: MillGame) -> void: game = g


func _of(place: String) -> Array[Node3D]:
	match place:
		"yards": return [game.tom, game.yards]
		"cold": return [game.hull, game.kettle]
		"bright": return [game.lee, game.parasol, game.nurse]
		"gate": return [game.arch, game.gate]
	return []


func idle() -> bool: return not _runs and _asked.is_empty() and game.sim.voyage.bound in _done


func _process(_dt: float) -> void:
	_since = Time.get_ticks_usec()
	if _runs: _go.emit(); return
	if not _asked.is_empty():
		if _asked.all(func(f: String) -> bool: return ResourceLoader.load_threaded_get_status(f) != ResourceLoader.THREAD_LOAD_IN_PROGRESS): _take(); _run()
		return
	var place: String = game.sim.voyage.bound; if place in _done or not game.ready_to_play: return
	_done.append(place); _todo.assign(_of(place).filter(func(n: Node3D) -> bool: return not n._built))
	if _todo.is_empty(): return
	for from: String in READS.get(place, []):
		if from.begins_with("res://"): _ask(from); continue
		var at := "res://assets/models/%s/" % from; for f in ResourceLoader.list_directory(at): _ask(at + f)
	if _asked.is_empty(): _run()


## On low graphics a large picture is not read whole (halls/pages.gd), and never by way of here.
func _ask(f: String) -> void:
	if f.get_extension() == "glb" or (f.get_extension() in ["png", "webp"] and not Pages.small): if ResourceLoader.exists(f) and ResourceLoader.load_threaded_request(f) == OK: _asked.append(f)


func _take() -> void:
	for f in _asked: _held.append(ResourceLoader.load_threaded_get(f))
	_asked.clear()


func _run() -> void:
	_runs = true; _lend()
	while not _todo.is_empty():
		var who: Node3D = _todo[0]; await who._build(); _todo.pop_front(); if who == _till: _till = null
	_runs = false; _held.clear()


## Somebody is there, or can see it. When this comes back it stands.
func now(who: Node3D) -> void:
	if who._built: return
	_till = who
	if who not in _todo: who._build(); _till = null; return
	_since = Time.get_ticks_usec()
	if _runs: _go.emit()
	else: _take(); _run()


## Enough for this picture? Then on with it in the next.
func breath() -> void:
	if not _runs or _till != null or Time.get_ticks_usec() - _since < EACH: return
	var h := game.view.hall; var was := [h.filth, h.group, h.aired]; h.filth = _lent[0]; h.group = _lent[1]; h.aired = _lent[2]
	await _go
	_lend(); h.filth = was[0]; h.group = was[1]; h.aired = was[2]


func _lend() -> void: var h := game.view.hall; _lent = [h.filth, h.group, h.aired]


## What was asked for has to be taken, or the engine is left with it.
func _exit_tree() -> void: _take()
