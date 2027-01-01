class_name MillFooting
extends Node
## What is solid only to something that climbs: walls, beams, ducts and rails of the hall, each by its own mesh. That is a million faces and more, and all of
## it at once stopped the game for two or three seconds: when the lights first came on, for the thing in the dark, and when somebody first had six legs.
## So it is made ahead of time, piece after piece, from when the hall stands: the faces are read and the solid is made of them on another thread, and only
## hung up on this one. Whoever needs it sooner has the rest of it done at once.

## How much of a picture's time hanging them up may take, in microseconds.
const EACH := 2000

var game: MillGame
## All of it is there.
var done := false
var _listed := false
var _todo: Array[MeshInstance3D] = []
## What the other thread is at, if anything: first the faces of this mesh, then the solid made of them.
var _task := -1
var _of: Mesh
var _faces: Array[PackedVector3Array] = []
var _made: ConcavePolygonShape3D
## A place of its own with nothing in it. To ask there what a solid touches has the engine make it ready, and asking is the one thing that may be done from
## any thread: whatever else is told to the physics from there is put off, and done on this one.
var _nowhere: RID
var _asks: PhysicsDirectSpaceState3D


func setup(g: MillGame) -> void: game = g; process_mode = Node.PROCESS_MODE_ALWAYS


func _process(_dt: float) -> void:
	if done or not game.ready_to_play: return
	_list(); var since := Time.get_ticks_usec()
	while not _todo.is_empty() and Time.get_ticks_usec() - since < EACH:
		if _task >= 0:
			if not WorkerThreadPool.is_task_completed(_task): return
			_take(); continue
		var m := _todo[-1]
		if not is_instance_valid(m): _todo.pop_back()
		elif MillSolid.knows(m): _hang(_todo.pop_back())
		else: _of = MillSolid.felt(m); _faces.clear(); _task = WorkerThreadPool.add_task(_read.bind(_of, _faces), false, "footing: faces")
	if _todo.is_empty(): _end()


## Somebody climbs already. When this comes back it is all there.
func now() -> void:
	if done: return
	_list()
	while _task >= 0: _take()
	for m in _todo: if is_instance_valid(m): _hang(m)
	_todo.clear(); _end()


func _list() -> void:
	if not _listed: _listed = true; _todo = MillClimb.holds(game.view.hall)


func _hang(m: MeshInstance3D) -> void: MillSolid.like(m).collision_layer = MillClimb.CLING


## Until the other thread is done. To read a mesh it asks the renderer, which answers from this thread only: to do nothing but wait here would be for ever.
func _waits() -> void:
	while not WorkerThreadPool.is_task_completed(_task): RenderingServer.force_sync(); OS.delay_usec(200)
	WorkerThreadPool.wait_for_task_completion(_task); _task = -1


## It is done with what it was given.
func _take() -> void:
	_waits()
	if _made != null: MillSolid.learn(_of, _made); _made = null; return
	if not _nowhere.is_valid(): _nowhere = PhysicsServer3D.space_create(); _asks = PhysicsServer3D.space_get_direct_state(_nowhere)
	# The first node that is given a shape has the engine make it over again. This one is given it while there is nothing to it.
	_made = ConcavePolygonShape3D.new(); var first := CollisionShape3D.new(); first.shape = _made; first.free()
	_made.backface_collision = true; _made.set_faces(_faces[0]); _faces.clear()
	var ask := PhysicsShapeQueryParameters3D.new(); ask.shape_rid = _made.get_rid(); _task = WorkerThreadPool.add_task(_ready_it.bind(_asks, ask), false, "footing: solid")


static func _read(of: Mesh, into: Array[PackedVector3Array]) -> void: into.append(of.get_faces())
static func _ready_it(asks: PhysicsDirectSpaceState3D, ask: PhysicsShapeQueryParameters3D) -> void: asks.intersect_shape(ask, 1)


func _end() -> void: done = true; set_process(false); _leave()
func _leave() -> void:
	if _task >= 0: _waits()
	_asks = null; _made = null; _of = null
	if _nowhere.is_valid(): PhysicsServer3D.free_rid(_nowhere); _nowhere = RID()
func _exit_tree() -> void: _leave()
