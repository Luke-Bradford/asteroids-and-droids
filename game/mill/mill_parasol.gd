class_name MillParasol
extends RefCounted
## The hospital ship at the Bright: her deck under the torn shade, what runs off the sun there, and who is standing in it. Told about the foot
## of her mast, with up towards the sun. How light goes is MillGlare's business. Rules only.

const AT := Vector3(3000, 0, 3000)
const SPACE := AABB(Vector3(-75, -14, -75), Vector3(150, 90, 150))
## No further than this from there is part of the place.
const REACH := 140.0
## How cold what is round one is, in her shade.
const DARK := 90.0
## A sheet of foil on a frame.
const FOIL := "Foil"
## What stands between the deck and the sun.
const ROOFS: Array[AABB] = [AABB(Vector3(22, 2.7, -26), Vector3(6.4, 0.3, 7)), AABB(Vector3(42.4, 3.1, -22), Vector3(12, 0.4, 44))]
## Dark plates that run a motor while there is light on them: where, which way they face, how big, and the watts that takes.
const CELLS: Array = [[Vector3(43.90, 1.45, 10.2), Vector3.LEFT, 0.5, 900.0]]
## Seconds for the door to run aside, while its plate is lit. It stays where it stops.
const RUNS := 7.0

var glare := MillGlare.new()
## How far aside the door stands.
var door := 0.0
## Watts on each plate just now.
var gets: Array[float] = [0.0]


func _init() -> void: glare.roofs = ROOFS.duplicate()


static func within(p: Vector3) -> bool: return SPACE.has_point(p - AT)


## Sheets are wherever they are held, or were let go of.
func _gather(s: MillSim) -> void:
	glare.sheets.clear()
	for n: int in s.items: var i: Dictionary = s.items[n]; if i.kind == FOIL and i.where == "world" and within(i.at): glare.sheets.append(MillGlare.Sheet.new(i.at - AT, (i.turn as Quaternion) * Vector3.BACK, 1.0 - clampf(i.fuel, 0.0, 1.0)))


func step(s: MillSim, dt: float) -> void:
	glare.step(dt); if not s.about.any(within): return
	_gather(s); var sent := glare.beams()
	for k in CELLS.size(): var c: Array = CELLS[k]; gets[k] = glare.gets(c[0], c[1], c[2], sent)
	if gets[0] >= CELLS[0][3] and door < 1.0: door = minf(1.0, door + dt / RUNS)
	for k in mini(s.about.size(), s.bodies.size()):
		var p: Vector3 = s.about[k]; if not within(p): continue
		var c: MillChill = s.bodies[k].chill; c.basks(dt, DARK, glare.falls(p - AT + Vector3(0, 1.3, 0)), MillMap.COAT in s.bodies[k].worn)
		if c.cooked() or c.seized(): c.skin = 0.0; c.warm = MillChill.STIFF if c.seized() else c.warm; var was := s.acting; s.acting = k; s._say("seized"); s.acting = was


func save() -> Dictionary: return {"glare": glare.save(), "door": door}
static func sound(d: Variant) -> bool: return d is Dictionary and MillGlare.sound(d.get("glare")) and MillSim._num(d.get("door")) and d.door >= 0.0 and d.door <= 1.0
func restore(d: Dictionary) -> void: glare.restore(d.glare); door = d.door
