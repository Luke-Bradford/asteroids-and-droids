class_name MillParasol
extends RefCounted
## The hospital ship at the Bright: her deck under the torn shade, what runs off the sun there, and who is standing in it. Told about the foot
## of her mast, with up towards the sun. How light goes is MillGlare's business. Rules only.

const AT := Vector3(3000, 0, 3000)
## Where the foot of her mast is as the ship sees it, when she has come in stern first behind her; how her side of things lies to the ship's, for
## up aboard her is aft; and where one comes to her, outside the lock.
const PLACE := Vector3(-12, -10, 840)
const LIE := Basis(Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0))
const PORCH := Vector3(9.2, 0.1, -21.2)
const SPACE := AABB(Vector3(-75, -14, -75), Vector3(150, 150, 150))
## Whoever has left it, and is no further off than this, was there last.
const STRAYS := 400.0
## How cold what is round one is, in her shade.
const DARK := 90.0
## A sheet of foil on a frame.
const FOIL := "Foil"
## What stands between the deck and the sun: the stores with a slot in their roof, two alcoves, the eave over the door, and the ward's roof with a
## long light in it. Then the walls, which stop what is sent along.
const ROOFS: Array[AABB] = [
	AABB(Vector3(13, 2.7, -26), Vector3(7.4, 0.3, 12)), AABB(Vector3(20.65, 2.7, -26), Vector3(1.35, 0.3, 12)), AABB(Vector3(20.4, 2.7, -26), Vector3(0.25, 0.3, 3.5)), AABB(Vector3(20.4, 2.7, -17.5), Vector3(0.25, 0.3, 3.5)),
	AABB(Vector3(34.6, 2.6, -13), Vector3(1.4, 0.3, 3)), AABB(Vector3(34.6, 2.6, 2), Vector3(1.4, 0.3, 3)), AABB(Vector3(34.4, 2.9, 12.4), Vector3(1.6, 0.3, 5.6)),
	AABB(Vector3(36, 3.1, -20.4), Vector3(3.2, 0.4, 38.4)), AABB(Vector3(40.2, 3.1, -20.4), Vector3(3.6, 0.4, 38.4)), AABB(Vector3(39.2, 3.1, -20.4), Vector3(1.0, 0.4, 3.2)), AABB(Vector3(39.2, 3.1, 11), Vector3(1.0, 0.4, 7.0)),
]
const WALLS: Array[AABB] = [
	AABB(Vector3(36, -0.3, -20.4), Vector3(0.3, 3.4, 34.4)), AABB(Vector3(36, -0.3, 15.2), Vector3(0.3, 3.4, 2.8)), AABB(Vector3(36, 2.2, 14.0), Vector3(0.3, 0.9, 1.2)), AABB(Vector3(43.4, -0.3, -20.4), Vector3(0.3, 3.4, 38.4)), AABB(Vector3(36, -0.3, -20.5), Vector3(7.4, 3.4, 0.3)), AABB(Vector3(36, -0.3, 17.8), Vector3(7.4, 3.4, 0.3)),
	AABB(Vector3(36, -0.3, 12.6), Vector3(2.6, 3.4, 0.2)), AABB(Vector3(40.8, -0.3, 12.6), Vector3(2.6, 3.4, 0.2)),
	AABB(Vector3(22, -0.3, -26), Vector3(0.3, 3.0, 12)), AABB(Vector3(13, -0.3, -26.3), Vector3(9.3, 3.0, 0.3)),
]
## The leaf of the ward's door, when it is shut.
const LEAF := AABB(Vector3(36.02, 0, 14.0), Vector3(0.16, 2.2, 1.2))
## Dark plates that run a motor while there is light on them: where, which way they face, how big, and the watts that takes.
const CELLS: Array = [[Vector3(35.96, 1.45, 16.8), Vector3.LEFT, 0.5, 900.0]]
## Seconds for the door to run aside, while its plate is lit. It stays where it stops.
const RUNS := 7.0
## The lever at the mast, and seconds for what it works to take hold; and the collar that the shade floats on, and square metres of it.
const LEVER := Vector3(1.9, 1.15, -2.4)
const TAKES := 3.0
const COLLAR := Vector3(0, 3.0, 0)
const BARE := 0.6
## How near one has to be to lace, how much of the tear a stitch shuts, how much had been done when whoever it was left off, and seconds to
## cut one stitch, or a hole through all five skins.
const REACHES := 2.6
const STITCH := 0.05
const BEGUN := 0.067
const SNIPS := 0.5
const BURNS := 2.5
## Where the Sitter sits, facing the door, and from there the middle of its trunk, its head, its arms and its legs; and how much light gets to
## each, for there is a blanket round it.
const SITS := Vector3(41.7, 0, -19.15)
const PARTS_AT: Array[Vector3] = [Vector3(0, 0.85, 0.13), Vector3(0, 1.16, 0.24), Vector3(0.29, 0.67, 0.50), Vector3(0, 0.47, 0.36)]
const COVERS: Array[float] = [1.0, 0.7, 0.30, 0.25]
## The sheets there are: five in the racks, bright as when they were packed, and an old one on the trolley. Where, how turned, how good.
const LIES: Array = [[Vector3(14.0, 1.25, -25.2), 0.0, 1.0], [Vector3(14.0, 1.25, -24.9), 0.0, 1.0], [Vector3(16.2, 1.25, -25.2), 0.0, 1.0], [Vector3(18.4, 1.25, -25.2), 0.0, 1.0], [Vector3(18.4, 1.25, -24.9), 0.0, 1.0], [Vector3(27.0, 1.05, -8.0), 90.0, 0.35]]
## The droids have been here.
const SEEN := "parasol"
## How near the back of the shade one has to be to be holding to it.
const HOLDS := 2.6
## The cord up the mast, made fast to what turns, so that it goes round with that: how far out from the middle, and from where to where.
const CORD := Vector3(1.5, 1.7, 59.0)
static var LINE := MillSpan.new(AT + Vector3(CORD.x, CORD.y, 0), AT + Vector3(CORD.x, CORD.z, 0))

var glare := MillGlare.new()
var sitter := MillSitter.new()
var nurse := MillNurse.new()
## How far aside the door stands.
var door := 0.0
## The lever is over.
var held := false
## Watts on each plate just now, and on the collar.
var gets: Array[float] = [0.0]
var on_collar := 0.0
var _snip := 0.0
var _burn := 0.0
var _burns_at := Vector2.INF


func _init() -> void: glare.laced = BEGUN; _stands()


## All that light is stopped by, as it stands now.
func _stands() -> void: glare.roofs.assign(ROOFS + WALLS); if door < 0.5: glare.roofs.append(LEAF)


static func within(p: Vector3) -> bool: return SPACE.has_point(p - AT)
static func warded(p: Vector3) -> bool: return within(p) and p.y - AT.y < 3.0 and MillNurse.WARD.has_point(Vector2(p.x - AT.x, p.z - AT.z))


## Sheets are wherever they are held, or were let go of.
func _gather(s: MillSim) -> void:
	glare.sheets.clear()
	for n: int in s.items: var i: Dictionary = s.items[n]; if i.kind == FOIL and i.where == "world" and within(i.at): glare.sheets.append(MillGlare.Sheet.new(i.at - AT, (i.turn as Quaternion) * Vector3.BACK, 1.0 - clampf(i.fuel, 0.0, 1.0)))


func _turns(dt: float) -> void:
	glare.brake = move_toward(glare.brake, float(held), dt / TAKES); glare.step(dt); var out := Vector2(CORD.x, 0).rotated(glare.turn); LINE.a = AT + Vector3(out.x, CORD.y, out.y); LINE.b = AT + Vector3(out.x, CORD.z, out.y)


## What runs on by itself where somebody else keeps the rules.
func drift(s: MillSim, dt: float) -> void: _turns(dt); _gather(s); _stands()


## How far whoever holds to the shade there is carried round in so long. Nowhere, if that is not at the shade.
func goes_round(p: Vector3, dt: float) -> Vector3:
	var q := p - AT; if absf(q.y - MillGlare.HIGH) > HOLDS or Vector2(q.x, q.z).length() > MillGlare.OVER + 1.0: return Vector3.ZERO
	var to := Vector2(q.x, q.z).rotated(glare.rate * dt); return Vector3(to.x - q.x, 0, to.y - q.z)


func step(s: MillSim, dt: float) -> void:
	_turns(dt); nurse.step(s, dt); if not s.about.any(within): return
	if not s.flags.has(SEEN): s.flags[SEEN] = true; for l: Array in LIES: s.items[s.add(FOIL, AT + l[0], l[1])].fuel = l[2]
	_gather(s); _stands(); var sent := glare.beams()
	for k in CELLS.size(): var c: Array = CELLS[k]; gets[k] = glare.gets(c[0], c[1], c[2], sent)
	if gets[0] >= CELLS[0][3] and door < 1.0: door = minf(1.0, door + dt / RUNS)
	on_collar = glare.shines(COLLAR, sent) * BARE; glare.warms(on_collar, dt); _warms(s, sent, dt)
	for k in mini(s.about.size(), s.bodies.size()):
		var p: Vector3 = s.about[k]; if not within(p): continue
		var c: MillChill = s.bodies[k].chill; c.basks(dt, DARK, glare.falls(p - AT + Vector3(0, 1.3, 0)), MillMap.COAT in s.bodies[k].worn)
		if c.cooked() or c.seized(): c.skin = 0.0; c.warm = MillChill.STIFF if c.seized() else c.warm; var was := s.acting; s.acting = k; s._say("seized"); s.acting = was


## What light there is on whoever sits at the last bed.
func _warms(s: MillSim, sent: Array[Dictionary], dt: float) -> void:
	if sitter.awake: return
	var light: Array[float] = [0.0, 0.0, 0.0, 0.0]; for k in MillSitter.PARTS: light[k] = glare.shines(SITS + PARTS_AT[k], sent) * COVERS[k]
	if sitter.step(light, dt): s._say("cracks")
	elif sitter.awake: s._say("wakes")


## Where the next stitch goes, as told from the foot of the mast.
func lace_at() -> Vector3: var r := lerpf(MillGlare.IN, MillGlare.OUT, glare.laced); return Vector3(cos(glare.turn) * r, MillGlare.HIGH, sin(glare.turn) * r)
## The hole within reach, on the shade itself, or nothing.
func hole_by(p: Vector3) -> Vector2:
	for h in glare.holes: var w := h.rotated(glare.turn); if Vector3(w.x, MillGlare.HIGH, w.y).distance_to(p) < REACHES + MillGlare.HOLE: return h
	return Vector2.INF


## A stitch: over a hole if there is one here, or the next in the tear. From where whoever does it is. Why not, or nothing.
func lace(from: Vector3) -> String:
	var h := hole_by(from); if h != Vector2.INF: glare.mend(h); return ""
	if glare.laced >= 1.0: return "It is shut."
	if lace_at().distance_to(from) > REACHES: return "Out of reach."
	glare.laced = minf(1.0, glare.laced + STITCH); return ""


## Cut at the shade, there, for so long: a stitch gives if that is what is there, and else there is a hole in the end.
func slit(s: MillSim, at: Vector3, dt: float) -> void:
	var p := at - AT; if absf(p.y - MillGlare.HIGH) > 2.0 or Vector2(p.x, p.z).length() > MillGlare.OVER: return
	var mine := Vector2(p.x, p.z).rotated(-glare.turn)
	if absf(mine.y) < 0.9 and mine.x > MillGlare.IN - 1.0 and mine.x < lerpf(MillGlare.IN, MillGlare.OUT, glare.laced) + 1.0 and glare.laced > 0.0:
		_snip += dt; if _snip >= SNIPS: _snip = 0.0; glare.laced = maxf(0.0, glare.laced - STITCH); s._say("snip", {"at": at})
		return
	if glare.holes.any(func(h: Vector2) -> bool: return h.distance_to(mine) < MillGlare.HOLE * 1.6): return
	if _burns_at == Vector2.INF or _burns_at.distance_to(mine) > 0.7: _burns_at = mine; _burn = 0.0
	_burn += dt; if _burn >= BURNS: _burn = 0.0; _burns_at = Vector2.INF; if glare.cut(mine): s._say("holed", {"at": at})


func save() -> Dictionary: return {"glare": glare.save(), "door": door, "held": held, "sitter": sitter.save(), "nurse": nurse.save()}
static func sound(d: Variant) -> bool: return d is Dictionary and MillGlare.sound(d.get("glare")) and MillSim._num(d.get("door")) and d.door >= 0.0 and d.door <= 1.0 and d.get("held") is bool and MillSitter.sound(d.get("sitter")) and (not d.has("nurse") or MillNurse.sound(d.nurse))
func restore(d: Dictionary) -> void: glare.restore(d.glare); door = d.door; held = d.held; sitter.restore(d.sitter); _stands(); if d.has("nurse"): nurse.restore(d.nurse)
