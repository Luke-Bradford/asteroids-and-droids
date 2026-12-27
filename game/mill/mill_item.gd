class_name MillItem
extends RigidBody3D
## One thing that can be picked up. It has weight, knocks against what it hits, and can be
## stood somewhere by the rules (a cradle, the tray, the printer) instead of lying about.

signal knocked(item: MillItem, speed: float)

## Things with holes one can see and reach through: solid only where their bars are, [middle, size].
const OPEN := {"SledKeel": [
	[Vector3(0, 0.262, 0.52), Vector3(2.40, 0.085, 0.12)], [Vector3(0, 0.262, -0.52), Vector3(2.40, 0.085, 0.12)],
	[Vector3(1.19, 0.265, 0), Vector3(0.10, 0.26, 1.22)], [Vector3(-1.19, 0.265, 0), Vector3(0.10, 0.26, 1.22)],
	[Vector3(-0.58, 0.255, 0), Vector3(0.12, 0.06, 1.02)], [Vector3(0, 0.255, 0), Vector3(0.12, 0.06, 1.02)], [Vector3(0.58, 0.255, 0), Vector3(0.12, 0.06, 1.02)]]}

static var _hulls := {}
var id := 0
var kind := ""
var model: MeshInstance3D
var size := 0.3
var carried := false
var wheel: MeshInstance3D
var _speed := 0.0
var _rang := 0.0
## How the hall's air and floor slow it.
var _damps := Vector2(0.15, 0.6)


func setup(hall: MillHall, n: int, what: Dictionary) -> void:
	id = n; kind = what.kind; var look := kind if kind != "Rubble" or n % 3 == 0 else "Rubble%d" % (n % 3); model = hall.put(look, Vector3.ZERO, 0, true); model.reparent(self, false); model.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if OPEN.has(look):
		for bar: Array in OPEN[look]: var s := BoxShape3D.new(); s.size = bar[1]; var part := CollisionShape3D.new(); part.shape = s; part.position = bar[0]; add_child(part)
	else:
		if not _hulls.has(look): _hulls[look] = model.mesh.create_convex_shape(true, true)
		var c := CollisionShape3D.new(); c.shape = _hulls[look]; add_child(c)
	size = model.mesh.get_aabb().size.length() * 0.5
	mass = MillMap.ITEMS[kind][1]; collision_layer = 2; collision_mask = 1 | 2 | 4; contact_monitor = true; max_contacts_reported = 2; continuous_cd = size < 0.25; linear_damp = 0.15; angular_damp = 0.6
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; center_of_mass = model.mesh.get_aabb().get_center(); var p := PhysicsMaterial.new(); p.friction = 0.75; p.bounce = 0.06; physics_material_override = p
	if kind == "Gyre": wheel = hall.put("GyreWheel", Vector3.ZERO, 0, true); wheel.reparent(model, false); wheel.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if kind == MillHome.BOARD: MillHomes.written(self)
	transform = Transform3D(Basis(what.turn as Quaternion), what.at); can_sleep = true; body_entered.connect(_touched); if MillPick.out(position): _lit(); afloat()


## Stand it somewhere, still, or let it go.
func stand(at: Transform3D, seen := true) -> void: freeze = true; transform = at; visible = seen; collision_layer = 2 if seen else 0; linear_velocity = Vector3.ZERO
func loose() -> void: freeze = false; visible = true; collision_layer = 2; sleeping = false


## What is new knows of no space it is in for a tick or two, and would be pulled down by the whole world's weight. Out there that is a push.
var _new := 0
func afloat() -> void: _new = 3; gravity_scale = 0.0


## What is out among the rocks is lit as they are, and nothing slows it.
var _out := false
func _lit() -> void:
	_out = MillPick.out(position) and not MillTurn.within(position); var aboard := MillKettle.within(position) or MillParasol.within(position); linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE if _out else RigidBody3D.DAMP_MODE_COMBINE; angular_damp_mode = linear_damp_mode as int as RigidBody3D.DampMode; linear_damp = 0.0 if _out else _damps.x; angular_damp = 0.02 if _out else _damps.y
	for m: Node in find_children("*", "GeometryInstance3D", true, false): (m as GeometryInstance3D).layers = MillRock.ADRIFT if _out and not aboard else 1


func _physics_process(dt: float) -> void:
	if _new > 0:
		_new -= 1; if _new == 0 and not carried: gravity_scale = 1.0
	if MillPick.out(position) != _out: _lit()
	_speed = maxf(linear_velocity.length(), _speed * 0.8); _rang -= dt


func _touched(_other: Node) -> void:
	if _rang > 0.0 or _speed < 0.7 or freeze: return
	_rang = 0.14; knocked.emit(self, _speed)
