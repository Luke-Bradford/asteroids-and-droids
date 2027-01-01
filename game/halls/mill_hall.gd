class_name MillHall
extends Hall
## The mill hall: 40 metres wide, 96 long, 32 high. Modelled in Blender by
## tools/blender/mill_hall.py, put together and lit here.

const BAY := 8.0
const BAYS := 12
const LEVEL := 8.0
const MILLS: Array[float] = [30.0, 54.0, 78.0]
const MILL_X := 3.0
## Where the two bridges cross, and how far down the lamp on the rail of each looks.
const BRIDGES: Array[float] = [43.0, 67.0]
const BENT := 58.0
## How high the middle of a drum is.
const DRUM_UP := 7.4
## Floor kept clear of ore, in x and z: the ship's two mouths, the altar beside the first, the coolant rack, all that belongs to the intake, and the run metal leaves by.
const CLEAR: Array[Rect2] = [Rect2(9.4, 38.6, 10.6, 16.8), Rect2(10.6, 28.4, 8.6, 12.4), Rect2(-20, 24.6, 9.2, 6.8), Rect2(-20, 31.4, 5.4, 8.2), Rect2(-20, 72.6, 9.2, 6.8), Rect2(4.4, 21.5, 5.2, 4.3), Rect2(-6.95, 20.6, 1.3, 65.0)]
## Where metal has been cut, dropped and oiled: the bays, the printer, the drive, the pilot, the landing.
const WORKS: Array[Vector3] = [Vector3(-10.6, 0, 28.0), Vector3(-14.6, 0, 25.4), Vector3(-10.6, 0, 76.0), Vector3(-14.6, 0, 73.4), Vector3(-15.6, 0, 35.4), Vector3(3.6, 0, 39.4), Vector3(-6.6, 0, 18.4), Vector3(7.0, 0, 23.6), Vector3(-5.0, 0, 62.6), Vector3(2.0, 0, 90.0)]
## Wall bays with a door in the middle, by side and number.
const DOORS := {-1.0: [5], 1.0: [8]}
## Bays of the right wall that open on the rock: the port the crew used, and the mouth the ship takes its ore in by.
const OUTWARD := {2: "WallPort", 5: "Mouth"}
## And the hull round each: tools/blender/sides.py.
const ROUND := {2: "PortWall", 5: "MouthWall"}
## Bays of the left wall that are the ship's own works: they are put in with the machines.
const WORKING: Array[int] = [3, 4, 9]
## The sets of pieces with skins of their own: tools/build_dressed.sh.
const SKINNED: Array[String] = ["mill_hall", "mill_props", "maw", "stations", "throat", "intake", "sled", "reel"]
## What hands are laid on: tools/blender/boards.py draws what is fixed to the ship, carried.py what is loose. They take the place of older pieces of
## the same name.
const HANDS: Array[String] = ["boards", "carried", "lamps"]
## Which piece goes in each bay. Written out by hand, so that no piece has its own kind beside it and no run comes round again.
## Walls 3 to 5 are 0 to 2 the other way about: 0 vessels, 1 pipes, 2 air plant. One bay was cleared (6), one was being mended (7, and 6 over it),
## and one is a store (8). Above, the same mains run through every bay, and what is on them differs: 0 and 3 a receiver, 1 a bellows, 2 a valve.
const DECKS: Array[int] = [2, 0, 3, 1, 0, 2, 1, 3, 2, 0, 1, 3]
const LOWER := {-1.0: [0, 1, 5, 3, 0, 2, 4, 0, 5, 1, 7, 2], 1.0: [4, 2, 0, 1, 3, 5, 4, 6, 0, 2, 8, 3]}
const UPPER := {-1.0: [0, 2, 4, 3, 5, 1, 0, 4, 2, 3, 6, 5], 1.0: [5, 3, 1, 2, 0, 4, 5, 1, 3, 2, 4, 0]}
## The lift rail over the aisle, tools/blender/over.py: bay by bay the two girders, then the magnets between them; and at which frames it is stayed to
## the wall. One joint is held by a clamp, the last bay stops against the girder over the door, and three magnets hang by their leads, others were taken.
const RAIL := Vector2(MILL_X - 10.4, 14.0)
const GIRDERS := {5: "BeltClamp", 11: "BeltEnd"}
const MAGNETS := {3: "MagnetsLoose", 7: "MagnetsFew", 11: "MagnetsFew"}
const STAYED: Array[int] = [3, 6, 9]
## Where along it the boards lie that somebody lay on, by the first bridge; and its two ends, each with a stop.
const BOARDS := 45.4
const STOPS := {1.2: 0.0, 94.2: 180.0}
## Which roof lies over each bay, and which way round; and what the slopes over the walls are, the left ones with their windows. Written out by hand:
## cloth lost over the crane, plate let in by the far bridge, a hole that was closed, two shutters that stuck. Its pipes run through all of them.
## tools/blender/over.py stands them the same way to see what of each can be seen.
const ROOF := [["Crown", 0], ["CrownOld", 180], ["Crown", 180], ["CrownTorn", 0], ["Crown", 0], ["CrownOld", 0], ["Crown", 180], ["CrownNew", 0], ["CrownOld", 180], ["Crown", 0], ["CrownTorn", 180], ["Crown", 180]]
const SLOPES := {-1.0: ["Cloth", "Window", "Shut", "Bare", "Window", "Window", "Patch", "Window", "Shut", "Cloth", "Window", "Solid"], 1.0: ["Solid", "Cloth", "Bare", "Cloth", "Solid", "Bare", "Cloth", "Solid", "Cloth", "Bare", "Solid", "Cloth"]}
## Lamps up there that went out for good, whole or in part. None of them is one of those that light the hall.
const SPENT := {-1.0: {2: "LightBarOut"}, 1.0: {7: "LightBarOut", 9: "LightBarOne"}}
## How much a roof lamp shines back out of bare metal. It is a strip of nearly five metres and the light stands in one point of it: any more, and the drums burn out.
const GLEAM := 0.045
## The bays in which the crane's cable hangs gathered up on its wire.
const GATHERED: Array[int] = [3, 4]
## The throat: the line through the middle of its rings, and where the two that stand clear of the wall are.
const HOLD := Vector3(15.4, 4.5, MillGround.MOUTH)
const BREAK := Vector3(11.4, 4.5, MillGround.MOUTH)
var banks: Array[Array] = []
var drums: Array[Node3D] = []
var leaves: Array[Node3D] = []
var names: Array[Node3D] = []
var stators: Array[MeshInstance3D] = []
## Where ore has been spilt, for the crumbs round it.
var spilt: Array[Vector3] = []
## The light that comes off everything in here, and where one has to be to see by it.
var air: Air
const INSIDE := AABB(Vector3(-21, -0.5, -1), Vector3(42, 33.5, 99))
## The sun as an eye in here has it: an eye open to the dark, and one shut down for the lamps. Its patches are a few metres of deck, and must not
## burn out; what it throws about the hall is what the walls are seen by, and is counted up by as much again.
const SUN_DARK := 1.7
const SUN_LIT := 3.0
const SUN_BOUNCE := 5.0
## With the lamps off the eye is wide open already, and it is one's own lamp that has to show the way: more than this and the far end of the hall
## stands brighter than what is an arm's length off.
const SUN_BOUNCE_DARK := 2.4
## What is left where not even that comes, of the cold glow an opened eye still finds.
const REST := 0.014
## And with the lamps off. An eye that is given time finds the wall it walks beside: there is dark in here, and nowhere nothing.
const REST_DARK := 0.11
## Glass with a lamp behind it, as in Hall.LAMPS: panes of the cabin, seen from the bridge, are not to burn out.
const CABIN := [Color(1.0, 0.76, 0.48), 1.0]


## Whatever is loaded after the hall may bring old pieces under those names (the crew's lock has its own wheels): call this again after it.
func hand_over() -> void: for f in _held: dress(f)


var _held: Array[Fitted] = []


## The two doors on the floor have a passage behind them, and a pane to look through. Both were drawn with a shallow box there; out it goes, and the
## plate of the wall with it, where the passage is.
const PANE := AABB(Vector3(-0.78, 0.90, -0.72), Vector3(1.56, 1.66, 0.26))
const PLATE := AABB(Vector3(-1.12, -0.10, -0.60), Vector3(2.24, 3.10, 0.26))
const WAY_LAMP := Vector3(-0.86, 2.20, -1.04)
func _see_through() -> void:
	pieces["DoorThrough"] = Lifted.cleared(pieces["Door"], PANE, []); dressed["DoorThrough"] = dressed["Door"]; (dressed["Door"] as Fitted).also("DoorThrough", "Door"); pieces["WallDoor"] = Lifted.cleared(pieces["WallDoor"], PLATE, [])
## One of them. Somebody hung up their coat in the one, and did not come back for it.
func _way(at: Vector3, yaw: float, left: bool) -> void:
	put("DoorThrough", at, yaw); put("Through", at, yaw).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for n: String in (["ThroughCoat", "ThroughHat"] if left else []): put(n, at, yaw).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_small(at + Basis(Vector3.UP, deg_to_rad(yaw)) * WAY_LAMP, Color(1.0, 0.80, 0.55), 0.55, 1.9)


func build(with_power := true) -> void:
	powered = with_power; filth = 1.0; tones = {"window": CABIN}; _load("res://assets/models/mill_hall/mill_hall.glb")
	air = Air.new("res://assets/models/mill_hall_skins/", Vector3.ZERO); air.rest = AIR * (REST if powered else REST_DARK); _load("res://assets/models/mill_props/mill_props.glb"); _load("res://assets/models/maw/maw.glb"); _load("res://assets/models/litter/litter.glb"); _load("res://assets/models/rock_side/rock_side.glb"); _load("res://assets/models/crew_lock/crew_lock.glb"); _load("res://assets/models/tender/tender.glb"); _load("res://assets/models/parasol/parasol.glb"); _load("res://assets/models/reel/reel.glb"); _load("res://assets/models/throat/throat.glb"); _load("res://assets/models/intake/intake.glb"); _load("res://assets/models/sled/sled.glb"); _load("res://assets/models/stations/stations.glb");
	if not OS.has_environment("OLD"): for n in SKINNED: dress(Fitted.new(n, n + "_skins"))
	for n: String in ["landing", "loose", "sides", "mills", "seats", "fronts", "lids", "decks", "over", "watch", "through"]: dress(Fitted.new(n, n))
	plain["MillBase"] = pieces["SeatPlain"]; _see_through()
	for n: String in pieces: if n.begins_with("Mound") or n.begins_with("Spill") or n.begins_with("Drift"): plain[n] = _felt(pieces[n])
	_caught()
	for n in HANDS: if ResourceLoader.exists("res://assets/models/%s/%s.glb" % [n, n]): _held.append(Fitted.new(n, n))
	hand_over(); _lift(MillMap.BOOT, "Lean", AABB(BOOT - Vector3(0.24, 0.02, 0.24), Vector3(0.48, 0.44, 0.48)), ["cloth", "rubber", "steel", "shadow"])
	pieces[MillCabin.BOOT] = pieces[MillMap.BOOT]; dressed[MillCabin.BOOT] = dressed[MillMap.BOOT]; (dressed["Lean"] as Fitted).also(MillCabin.BOOT, "Lean"); _lift(MillCabin.BREATHER, "LandingPort", AABB(SET - Vector3(0.19, 0.28, -0.014), Vector3(0.38, 0.66, 0.34)), ["skin_white", "strap", "steel", "rubber", "screen_dead", "alu"], 0.4, false)
	_rail_stops(); pieces["Cabin"] = Lifted.cleared(pieces["Cabin"], CAB_ROOM, ["glass"])
	for k in 2:
		var s := -1.0 if k == 0 else 1.0; var foot := Vector3(s * 3.0, CAB_LOW, CAB_FROM); var two := Lifted.door(pieces["Cabin"], AABB(Vector3(minf(s * 2.72, s * 3.30), CAB_LOW, CAB_FROM), Vector3(0.58, MillCabin.TALL, MillCabin.WIDE)), foot)
		pieces["Cabin"] = two[0]; pieces[CAB_DOORS[k]] = two[1]; (dressed["Cabin"] as Fitted).also(CAB_DOORS[k], "Cabin"); dressed[CAB_DOORS[k]] = dressed["Cabin"]
	_shell(); _walks(); _machines(); _lights(); Litter.strew(self, spilt, WORKS, 18.6, BAYS * BAY, 4)


## What was never blown out of the throat lies along the bottom of each of its rings: where the ring is, out of which heap of the deck's it is
## made, how wide the ring's bore is, and how much of the heap's height and depth there is room for.
const CAUGHT := {"Mouth": {"x": 19.9, "heap": "Drift3", "bore": 3.1, "high": 0.62, "deep": 0.66}, "RingHold": {"x": HOLD.x, "heap": "Drift5", "bore": 3.1, "high": 0.74, "deep": 1.0}, "RingBreak": {"x": BREAK.x, "heap": "Drift3", "bore": 2.95, "high": 0.9, "deep": 0.86}}
func _caught() -> void:
	for n: String in CAUGHT:
		var c: Dictionary = CAUGHT[n]; var whole: ArrayMesh = pieces[n]; var bare := ArrayMesh.new()
		for k in whole.get_surface_count():
			if whole.surface_get_material(k).resource_name == "ore": continue
			bare.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, whole.surface_get_arrays(k)); bare.surface_set_material(bare.get_surface_count() - 1, whole.surface_get_material(k))
		pieces[n] = bare; var name := "In" + n; var heap: String = c.heap; (dressed[heap] as Fitted).also(name, heap); dressed[name] = dressed[heap]; pieces[name] = _bent(pieces[heap], c); plain[name] = _felt(pieces[name])


## A heap as it lies in a round: along the deck becomes round the bore, and up becomes in towards its middle.
func _bent(heap: ArrayMesh, c: Dictionary) -> ArrayMesh:
	var out := ArrayMesh.new(); var bore: float = c.bore; var high: float = c.high; var deep: float = c.deep
	for k in heap.get_surface_count():
		var all := heap.surface_get_arrays(k); var at: PackedVector3Array = all[Mesh.ARRAY_VERTEX]; var up: PackedVector3Array = all[Mesh.ARRAY_NORMAL]; var along: PackedFloat32Array = all[Mesh.ARRAY_TANGENT] if all[Mesh.ARRAY_TANGENT] != null else PackedFloat32Array()
		for i in at.size():
			var v := at[i]; var a := v.x / bore; var s := sin(a); var o := cos(a); var r := bore - v.y * high; at[i] = Vector3(r * s, HOLD.y - r * o, v.z * deep); var n := up[i]; up[i] = Vector3(n.x * o - n.y * s, n.x * s + n.y * o, n.z)
			if i * 4 < along.size(): var x := along[i * 4]; var y := along[i * 4 + 1]; along[i * 4] = x * o - y * s; along[i * 4 + 1] = x * s + y * o
		all[Mesh.ARRAY_VERTEX] = at; all[Mesh.ARRAY_NORMAL] = up; if not along.is_empty(): all[Mesh.ARRAY_TANGENT] = along
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all); out.surface_set_material(k, heap.surface_get_material(k))
	return out


## Where tools/blender/maw.py stood it, on the mouth's sill.
const BOOT := Vector3(0.80, 0.030, 2.39)
## The first of the breathing sets on the landing's board, as tools/blender/landing.py hung it.
const SET := Vector3(0.40, 9.42, -0.211)
## The doors cut in the cabin's two ends: how high their sill is and how far from the ship's side, in its own space.
const CAB_DOORS: Array[String] = ["CabinDoorNear", "CabinDoorFar"]
const CAB_LOW := 0.19
const CAB_FROM := 0.27
## What stands on its floor, and is not to be lit through that by the lamps under the walk.
const OVER := 1 << 6
## All there is between its walls. What mill_hall.py drew there, and its glass, is made anew by tools/blender/watch.py.
const CAB_ROOM := AABB(Vector3(-2.86, 0.12, 0.03), Vector3(5.72, 2.50, 3.24))
## Something drawn as part of a piece that is to be a thing of its own.
## The walk's rail stops at either end of the cabin: the two lengths of walk it hangs over, without the rail that would run through it.
func _rail_stops() -> void:
	for e: Array in [["CatwalkTo", -1.15, 2.2], ["CatwalkFrom", -2.2, 1.35]]:
		pieces[e[0]] = Lifted.door(pieces["Catwalk"], AABB(Vector3(e[1], 0.04, 1.30), Vector3(e[2] - e[1], 1.4, 0.7)), Vector3.ZERO, Vector3.AXIS_Z)[0]
		for from: Dictionary in [dressed, fitted]: if from.has("Catwalk"): (from["Catwalk"] as Fitted).also(e[0], "Catwalk"); from[e[0]] = from["Catwalk"]


func _lift(name: String, from: String, where: AABB, paints: Array[String], near := Lifted.NEAR, gone := true) -> void:
	var two := Lifted.out_of(pieces[from], where, paints, near); pieces[name] = two[1]; if gone: pieces[from] = two[0]
	if dressed.has(from): (dressed[from] as Fitted).also(name, from); dressed[name] = dressed[from]
	elif fitted.has(from): (fitted[from] as Fitted).also(name, from); fitted[name] = fitted[from]


func _shell() -> void:
	_shade()
	var once := put("DeckOnce", Vector3.ZERO); once.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; once.layers = 8
	for k in BAYS + 1: put("Frame", Vector3(0, 0, k * BAY))
	for k in BAYS:
		var z := (k + 0.5) * BAY
		# tools/blender/decks.py: the plate is every bay's, what is let into it is one of four.
		for n: String in ["Plate", "Deck%d" % DECKS[k]]: var d := put(n, Vector3(0, 0, z)); d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; d.layers = 2 << (k / 3)
		put(ROOF[k][0], Vector3(0, 0, z), ROOF[k][1]); put("RoofPipes", Vector3(0, 0, z))
		if k in GATHERED: put("Festoon", Vector3(15.0, 22.83, z))
		for s: float in [-1.0, 1.0]:
			if s > 0 and k == 5: group = "m_intake"; _small(Vector3(19.4, 4.5, z), Color(0.42, 0.80, 1.0), 3.0, 7.0); _small(Vector3(13.3, 5.2, z), Color(0.42, 0.80, 1.0), 2.6, 6.0); _small(Vector3(13.3, 1.2, z), Color(1.0, 0.80, 0.56), 1.2, 4.0)
			if s > 0 or k not in WORKING: put(OUTWARD[k] if s > 0 and OUTWARD.has(k) else "WallDoor" if k in DOORS[s] else "WallLower%d" % LOWER[s][k], Vector3(s * 19.9, 0, z), -90 * s)
			if s < 0 and k in WORKING: put("BayLid", Vector3(-19.9, 0, z), 90)
			if s > 0 and ROUND.has(k): put(ROUND[k], Vector3(s * 19.9, 0, z), -90 * s)
			group = ""
			# The upper door, on the left at bay 7, and the flue at bay 2 need a wall with nothing running across it: 1 or 4.
			# The landings' own strip of floor lies a hair under the platform's: they are lit apart, and in one plane they would shimmer.
			put("WallUpper%d" % UPPER[s][k] if k > 0 else "LandingPort" if s < 0 else "LandingStar", Vector3(s * 19.9, 0.0 if k > 0 else -0.003, z), -90 * s); put("Runway", Vector3(s * 15.0, 22.83, z), 0 if s > 0 else 180)
			var slope := put("Shoulder" + SLOPES[s][k], Vector3(s * 20.0, 19.0, z))
			# Up the slope, facing in and down.
			var up := Vector3(-s * 8.0, 11.0, 0).normalized(); var along := Vector3(0, 0, s); slope.basis = Basis(along, up, along.cross(up))
	put("EndWallOpen", Vector3(0, 0, BAYS * BAY - 0.4), 180)
	for s: float in [-1.0, 1.0]: leaves.append(put("BlastLeaf", Vector3(0, 0, BAYS * BAY + 0.8), 180, true)); leaves[-1].scale.x = s
	# One leaf is the other in a mirror. What is on one of them only goes with it: what was scraped and written on the left, the small door in the right.
	var rubs := put("BlastRubs", Vector3.ZERO, 0, true); rubs.reparent(leaves[0], false); rubs.scale.x = -1.0
	put("BlastWicket", Vector3.ZERO, 0, true).reparent(leaves[1], false)
	# tools/blender/landing.py draws the wall behind the landing, what hangs on it, and the bay of hull at either end of it.
	put("EndWall", Vector3(0, 0, 0.4), 0); put("LandingWall", Vector3(0, LEVEL, 0.6)); put("LandingFit", Vector3(0, LEVEL, 0))
	# And under it what the mills wear out: tools/blender/mills.py.
	put("EndStore", Vector3(0, 0, 0.62))


func _walks() -> void:
	for k in 5: put("Platform", Vector3(-16 + k * 8, LEVEL, 3.4))
	for k in 10:
		if k not in [0, 1, 9]: put("Railing" if k != 2 else "RailingTorn", Vector3(-18 + k * 4, LEVEL, 5.8))
	# Short lengths close the gaps beside the stair, and leave the walkways open.
	for r: Array in [[-15.60, "RailingStub"], [-12.42, "RailingStub"], [-16.42, "RailingStub"], [16.42, "RailingStub"]]: put(r[1], Vector3(r[0], LEVEL, 5.8))
	put("Stairs", Vector3(-14.0, LEVEL, 5.9))
	for s: float in [-1.0, 1.0]:
		for k in 22: put("CatwalkTo" if s > 0 and k == 7 else "CatwalkFrom" if s > 0 and k == 8 else "Catwalk", Vector3(s * 18.45, LEVEL, 7.9 + k * 4), -90 * s)
	# Way lamps on cells of their own, one to a bay: with everything else dark they still say how long the hall is.
	for s: float in [-1.0, 1.0]:
		# But for one: where the starboard door is, its cell has died, and the door stands in the dark.
		for k in BAYS - 1: put("WayMark", Vector3(s * 16.80, LEVEL - 0.16, (k + 1.5) * BAY), -90 * s, false, k != 7 or s < 0)
	put("DoorStep", Vector3(-19.17, LEVEL, 60), 90)
	# Bridges across, between the mills: under the ore belt with room to stand, a ladder down to each wall walk.
	for z in BRIDGES:
		var y := LEVEL + 3.4
		for k in 8: put("Bridge", Vector3(-14.0 + k * 4.0, y, z)); put("BridgeUnder", Vector3(-14.0 + k * 4.0, y, z)); put("Railing", Vector3(-14.0 + k * 4.0, y, z + 0.05), 180)
		put("BridgeEnd", Vector3(16, y, z)); put("BridgeEnd", Vector3(-16, y, z + 1.62), 180)
		for x: float in [-11.97, -2.87, 2.87, 11.97]: put("BridgeHanger", Vector3(x, y, z))
		put("BridgeHead", Vector3(0, 0, z)); put("BridgeHead", Vector3(0, 0, z + 1.62), 180)
	put("FlueDuct", Vector3(-3.95, 0, 18.2))


## Along the drum's axle: where the two cradles are that a mill lies in. tools/blender/seats.py CRADLES.
const CRADLES := [-2.05, 3.55]
## What was mended on one mill and on no other, as [mill, cradle, which side]: the pad put in last, and the tray that is gone.
const NEW_PAD := [1, 0, -1]
const NO_TRAY := [2, 1, -1]


## What a mill lies in, under the drum and at both its ends: tools/blender/seats.py.
func _seat(k: int) -> void:
	var at := Vector3(MILL_X, 1.2, MILLS[k])
	for n: String in ["MillBase", "SeatCradles", "MillDies", "SeatSays%d" % (k + 1)]: put(n, at)
	for j in CRADLES.size():
		for s: int in [1, -1]:
			var here := at + Vector3(CRADLES[j], 0, 0); var yaw := 0.0 if s > 0 else 180.0
			put("SeatPadNew" if [k, j, s] == NEW_PAD else "SeatPad", here, yaw); put("SeatCan" if [k, j, s] == NO_TRAY else "SeatTray", here, yaw)
	if k == NEW_PAD[0]: put("SeatRib", at)
	if k == NO_TRAY[0]: put("SeatJacks", at)


func _machines() -> void:
	for z in MILLS:
		group = "mill%d" % MILLS.find(z)
		_seat(MILLS.find(z)); drums.append(put("MillDrum", Vector3(MILL_X, DRUM_UP, z), 0, true)); drums[-1].rotation.x = z; _still_shadow(drums[-1]); stators.append(put("Stator", Vector3(MILL_X, DRUM_UP, z)))
	_rail()
	put("Feed", Vector3.ZERO)
	group = "m_intake"; put("RingHold", Vector3(HOLD.x, 0, HOLD.z), -90); put("RingBreak", Vector3(BREAK.x, 0, BREAK.z), -90); for n: String in CAUGHT: MillSolid.like(put("In" + n, Vector3(CAUGHT[n].x, 0, MillGround.MOUTH), -90))
	put("Trunk", Vector3(19.9, 0, MillGround.MOUTH), -90); group = ""
	put("Crane", Vector3(0, 24.0, 44)); put("Hook", Vector3(-4, 23.4, 44))
	group = "cabin"; put("Cabin", MillCabin.AT, -90); group = ""; for n: String in ["WatchDesk", "WatchWall", "WatchSeat", "WatchPanes"]: put(n, MillCabin.AT, -90).layers = OVER
	# Over the log a lamp of its own, and what its light does once the page has thrown it back.
	group = MillCabin.LAMP; put("WatchLamp", MillCabin.AT, -90).layers = OVER
	if powered:
		var l := SpotLight3D.new(); l.position = MillCabin.room() * (MillCabin.LAMP_AT - Vector3(0, 0.02, 0)); l.light_color = Color(1.0, 0.86, 0.66); l.light_energy = 0.24; l.spot_range = 1.9; l.spot_angle = 58.0; l.spot_attenuation = 0.8; l.spot_angle_attenuation = 0.9; l.light_specular = 0.0; l.shadow_blur = Hall.SOFT; l.shadow_enabled = true; l.light_volumetric_fog_energy = 0.0; hang(l); l.look_at(MillCabin.room() * MillCabin.BOOK.origin, Vector3.RIGHT)
		_small(MillCabin.room() * (MillCabin.BOOK.origin + Vector3(0, 0.80, -0.45)), Color(1.0, 0.82, 0.60), 0.55, 3.6); (get_child(-1) as OmniLight3D).light_specular = 0.0
	group = ""
	# One lamp in the lintel of each bay does the work and throws the shadows; the rest is a glimmer to read by.
	for id: String in MillMap.BAYS + ["printer"]:
		group = "m_" + id; var eats := id != "printer"
		if powered:
			var l := SpotLight3D.new(); l.position = MillMap.place(id, Vector3(0, 5.2, 1.65) if eats else Vector3(0, 3.02, 2.30)); l.light_color = Color(1.0, 0.84, 0.64); l.light_energy = 9.0 if eats else 7.0; l.spot_range = 10.0 if eats else 4.5; l.spot_angle = 52.0 if eats else 64.0; l.spot_attenuation = 0.9; l.spot_angle_attenuation = 1.3; l.shadow_blur = Hall.SOFT; l.shadow_enabled = true; l.light_volumetric_fog_energy = 1.0; hang(l); l.look_at(MillMap.place(id, Vector3(0, 0, 5.0) if eats else Vector3(0.2, 0, 3.0)))
			_small(MillMap.place(id, Vector3(2.94, 2.3, 3.5) if eats else Vector3(1.52, 2.1, 2.7)), Color(1.0, 0.84, 0.64), 0.35, 2.2); (get_child(-1) as OmniLight3D).light_specular = 0.0
			# What a lamp as long as an arm throws on the frame round itself, which one point cannot.
			for x: float in ([-0.55, 0.55] if eats else [-0.45, 0.45]): _small(MillMap.place(id, Vector3(x, 5.0, 2.25) if eats else Vector3(x, 2.95, 2.50)), Color(1.0, 0.84, 0.64), 0.7 if eats else 0.3, 2.6 if eats else 1.6); (get_child(-1) as OmniLight3D).light_specular = 0.0
			if not eats: _small(MillMap.place(id, Vector3(0, 2.3, 1.2)), Color(0.86, 0.94, 1.0), 0.6, 2.2); (get_child(-1) as OmniLight3D).light_specular = 0.0
			if not eats: for g in MillMap.GLASSES: _small(MillMap.place(id, g + Vector3(0.0, 1.9, 0.24)), Color(1.0, 0.80, 0.55), 0.55, 2.3); (get_child(-1) as OmniLight3D).light_specular = 0.0
		_painted(("RECLAIM %d" % (MillMap.BAYS.find(id) + 1)) if eats else "FABRICATION", MillMap.place(id, Vector3(0, 6.36, 2.194) if eats else Vector3(0, 6.30, 2.094)), 90, 0.30).modulate = Color(0.50, 0.48, 0.42, 0.8)
	group = ""
	for d: Array in [[Vector3(-9, LEVEL, 0.95), 0], [Vector3(9, LEVEL, 0.95), 0], [Vector3(-19.6, LEVEL, 60), 90]]: put("Door", d[0], d[1])
	for k in 2: _way(Vector3(-19.6, 0, 44) if k == 0 else Vector3(19.6, 0, 68), 90 - 180 * k, k == 0)
	# A century of spillage: under every chute, along the walls, wherever nobody swept.
	for k in MILLS.size():
		var z := MILLS[k]; _ore("Mound%d" % ([2, 0, 3][k]), Vector3(MILL_X - 6.7, 0, z + 4.6), 90 + z * 180)
		if k > 0: _ore("Mound%d" % (3 - k), Vector3(MILL_X - 6.0, 0, z - 5.4), 90 + k * 180)
		_ore("Spill%d" % ((k + 2) % 4), Vector3(MILL_X + (1.5 if k else -1.6), 0, z - 6.8), z * 3); _ore("Mound%d" % ((k + 1) % 4), Vector3(MILL_X + 6.4, 0, z - 6.4), z * 5)
	# Under the throat, what shook loose and was never swept.
	for o: Array in [["Spill1", Vector3(13.4, 0, 45.6), 20.0], ["Spill2", Vector3(17.9, 0, 42.4), 200.0], ["Mound2", Vector3(9.0, 0, 47.6), 75.0], ["Spill3", Vector3(12.8, 0, 38.9), 130.0]]: MillSolid.like(put(o[0], o[1], o[2]))
	for k in BAYS:
		for s: float in [-1.0, 1.0]:
			# Along the walls each drift is turned end for end half the time, and never falls at the same step.
			var n := k * 5 + int(s > 0) * 3
			if s > 0 and OUTWARD.has(k): continue
			if s > 0 or k not in [4, 5]: _ore("Drift%d" % (n % 6), Vector3(s * 17.0, 0, (k + 0.5) * BAY + s + (n * 7 % 5 - 2) * 0.35), 90 + 180 * (n / 6 % 2) + (k * 37) % 24 - 12)
			if k % 3 == int(s > 0) and (s > 0 or k != 3): _ore("Mound%d" % ((k + int(s > 0) * 2) % 4), Vector3(s * 16.2, 0, (k + 0.2) * BAY), k * 77)
			if k % 4 == 2 and (s > 0 or k != 2): _ore("Spill%d" % ((k / 4 + int(s > 0) * 2) % 4), Vector3(s * 13.0, 0, (k + 0.6) * BAY), k * 70)
	for k in BAYS: put("Swag%d" % (k % 3), Vector3(0, 0, (k + 0.5) * BAY), 180 * (k % 2))
	for k in 3: _painted("%d" % (k + 1), Vector3(MILL_X - 2.05, 1.55, MILLS[k] - 4.45), 180, 1.25)
	_painted("MILL HALL", Vector3(0, 14.05, 0.62), 0, 1.7); names.append(_painted("METAL", Vector3(4.4, 9.0, BAYS * BAY + 0.42), 180, 2.1)); names.append(_painted("4", Vector3(-4.1, 9.0, BAYS * BAY + 0.42), 180, 5.0))
	for k in 4: _painted("F%d" % (k * 3 + 1), Vector3(-18.33, 5.3, (k * 3 + 1) * BAY), 90, 0.42)


func _rail() -> void:
	var at := func(z: float) -> Vector3: return Vector3(RAIL.x, RAIL.y, z)
	for k in BAYS:
		put(GIRDERS.get(k, "Belt"), at.call((k + 0.5) * BAY)); put(MAGNETS.get(k, "Magnets"), at.call((k + 0.5) * BAY))
		if k > 0: put("RailHang", at.call(k * BAY))
	for k in STAYED: put("RailSway", at.call(k * BAY))
	put("RailPlank", at.call(BOARDS)); for z: float in STOPS: put("RailStop", at.call(z), STOPS[z])


## What of a heap a foot can feel: its bed and the great lumps on it, and not the hundreds of small stones.
static func _felt(m: ArrayMesh) -> ArrayMesh:
	var out := ArrayMesh.new()
	for k in m.get_surface_count(): if m.surface_get_material(k).resource_name in ["dk_bed", "dk_lump"]: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, m.surface_get_arrays(k))
	return out


## Ore on the deck, unless it would lie where a machine stands.
func _ore(name: String, at: Vector3, yaw: float) -> void:
	spilt.append(at)
	var b := Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), at) * (pieces[name] as Mesh).get_aabb(); var on := Rect2(b.position.x, b.position.z, b.size.x, b.size.z)
	if CLEAR.any(func(r: Rect2) -> bool: return r.intersects(on)): return
	MillSolid.like(put(name, at, yaw))


## A turning drum would have every lamp near it redraw its shadows each frame. It is round, so
## a still cylinder can cast the same shadow.
func _still_shadow(drum: MeshInstance3D) -> void:
	drum.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var c := CylinderMesh.new(); c.top_radius = 5.65; c.bottom_radius = 5.65; c.height = 10.4; c.radial_segments = 48; c.material = StandardMaterial3D.new(); c.material.resource_name = "shadow"; var m := MeshInstance3D.new(); m.mesh = c; m.position = drum.position; m.rotation.z = PI / 2; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m)


## What keeps the sun, which is on the left of her, out of the hall but for the windows up in the slope. The wall itself cannot: whatever nobody
## in here can see of it is cut away, and the sun sees just that. Only a shadow; dev/tell.gd passes it on to what works out the light.
func _shade() -> void:
	var x := BoxMesh.new(); x.size = Vector3(0.1, 19.8, BAYS * BAY + 2.0); var m := MeshInstance3D.new(); m.mesh = x; m.position = Vector3(-20.45, 9.3, BAYS * BAY * 0.5)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(m)


func _lights() -> void:
	for k in BAYS:
		var bank: Array = []; var z := (k + 0.5) * BAY; group = "bank%d" % k
		for s: float in [-1.0, 1.0]:
			put(SPENT[s].get(k, "LightBar"), Vector3(s * 9.0, 26.0, z))
			if (k + int(s > 0)) % 2 == 0: continue
			var l := SpotLight3D.new(); l.position = Vector3(s * 9.0, 25.8, z); l.rotation_degrees.x = -90; l.spot_angle = 47; l.spot_range = 34; l.spot_attenuation = 0.7; l.spot_angle_attenuation = 1.4; l.light_color = Color(1.0, 0.90, 0.76); l.light_energy = 34.0; l.light_volumetric_fog_energy = 0.7; l.light_specular = GLEAM; l.shadow_enabled = true; l.shadow_normal_bias = 3.0; l.shadow_blur = 3.0; l.visible = powered; hang(l); bank.append(l)
		banks.append(bank)
		# Lamps under the side walks and the landing, straight off the hall's board: they come on as soon as it has a cable in it, whatever its fuse is like.
		if k % 2 == 0: continue
		group = "walks"
		for s: float in [-1.0, 1.0]:
			put("WalkLamp", Vector3(s * 17.7, LEVEL - 0.162, z + 1.0), -90 * s)
			if powered: _small(Vector3(s * 17.6, LEVEL - 0.42, z + 1.0), Color(1.0, 0.86, 0.68), 7.0, 12.0); (get_child(-1) as Light3D).light_cull_mask = ~OVER
	# One more where the supply fan is started, or its switches would stand in the dark between two of those.
	group = "walks"; put("WalkLamp", Vector3(-17.7, LEVEL - 0.162, 69.6), 90)
	if powered: _small(Vector3(-17.6, LEVEL - 0.42, 69.6), Color(1.0, 0.86, 0.68), 7.0, 12.0)
	# The rail over the aisle keeps the roof's lamps off the bridges where it crosses them: one hangs under it at each, from the same board.
	group = "walks"
	for z: float in [43.8, 67.8]:
		put("WalkLamp", Vector3(MILL_X - 9.1, 13.82, z), 90)
		if powered:
			_small(Vector3(MILL_X - 9.1, 13.56, z), Color(1.0, 0.86, 0.68), 2.2, 7.0); (get_child(-1) as OmniLight3D).omni_attenuation = 0.7
			# And its glass throws down past the bridge, on the aisle that the rail would keep black. That beam starts under the bridge: a metre above its hand rail it would burn it white.
			var l := SpotLight3D.new(); l.position = Vector3(MILL_X - 9.1, LEVEL + 3.0, z); l.rotation_degrees.x = -90; l.spot_angle = 56; l.spot_range = 24; l.spot_attenuation = 0.6; l.spot_angle_attenuation = 1.0; l.light_color = Color(1.0, 0.88, 0.72); l.light_energy = 7.0; l.light_specular = 0.4; l.light_volumetric_fog_energy = 0.2; hang(l)
	for x: float in [-16.6, -11.5, -5.0, 4.0, 11.0]:
		put("WalkLamp", Vector3(x, LEVEL - 0.162, 2.6))
		if powered: _small(Vector3(x, LEVEL - 0.42, 2.7), Color(1.0, 0.86, 0.68), 6.0, 10.0)
	group = ""
	for d: Vector3 in [Vector3(-9, LEVEL + 2.6, 2.0), Vector3(9, LEVEL + 2.6, 2.0), Vector3(19.0, 2.6, 20), Vector3(-19.0, 2.6, 40.4), Vector3(-19, LEVEL + 2.6, 60)]: _small(d, Color(1.0, 0.68, 0.40), 1.5, 7.0)
	# Over the far door, on its own cell: the first thing seen down the hall, and where it all leads.
	for x: float in [-10.6, 0.0]: put("WayMark", Vector3(x, 9.4, BAYS * BAY - 0.9), 180).scale = Vector3(4, 3, 2); _small(Vector3(x, 8.6, BAYS * BAY - 2.6), Color(1.0, 0.52, 0.22), 9.0, 17.0)
	group = "cabin"
	if powered: _small(Vector3(16.6, LEVEL + 2.2, 38), Color(1.0, 0.70, 0.42), 5.0, 9.0)
	# Work lights clamped to the rails, one to each end of each mill, thrown across the machine.
	for z in MILLS:
		group = "mill%d" % MILLS.find(z)
		for s: float in [-1.0, 1.0]:
			for side: float in [-1.0, 1.0]:
				var at := Vector3(s * 16.85, LEVEL + 1.05, z + side * (6.0 if s < 0 or side < 0 or z != MILLS[0] else 4.4)); var f := put("Flood", at); f.look_at_from_position(at, Vector3(MILL_X + s * 5.0, at.y, z), Vector3.UP, true)
				if not powered: continue
				var l := SpotLight3D.new(); l.position = at + Vector3(-s * 0.2, 0.35, 0); l.spot_angle = 42; l.spot_range = 26; l.spot_attenuation = 0.8; l.light_color = Color(1.0, 0.86, 0.68); l.light_energy = 13.0; l.light_specular = 0.2; l.light_volumetric_fog_energy = 0.3; l.shadow_enabled = side > 0; l.shadow_normal_bias = 2.5; l.shadow_blur = 2.5; hang(l); l.look_at(Vector3(MILL_X + s * 4.0, 5.0, z))
	# And one on the rail of each bridge, turned down on it to light the deck between two mills.
	for k in BRIDGES.size():
		group = "mill%d" % k; var at := Vector3(MILL_X + 1.0, LEVEL + 4.45, BRIDGES[k] + 0.05); var f := put("Flood", at, 180); f.rotate_object_local(Vector3.RIGHT, deg_to_rad(BENT - 24.0))
		if not powered: continue
		var l := SpotLight3D.new(); l.position = at + Vector3(0, 0.1, -0.35); l.spot_angle = 48; l.spot_range = 20; l.spot_attenuation = 0.8; l.light_color = Color(1.0, 0.86, 0.68); l.light_energy = 10.0; l.light_specular = 0.2; l.light_volumetric_fog_energy = 0.3; l.shadow_enabled = true; l.shadow_normal_bias = 2.5; l.shadow_blur = 2.5; hang(l); l.rotation.x = -deg_to_rad(BENT)
	# The stair has a lamp of its own.
	group = "balcony"; put("LampArm", Vector3(-14.0, LEVEL + 3.6, 2.4))
	if powered:
		var l := SpotLight3D.new(); l.position = Vector3(-13.4, LEVEL + 3.4, 2.4); l.spot_angle = 62; l.spot_range = 17; l.spot_attenuation = 0.8; l.light_color = Color(1.0, 0.88, 0.70); l.light_energy = 11.0; l.shadow_enabled = true; l.shadow_blur = Hall.SOFT; hang(l); l.look_at(Vector3(-13.6, 3.0, 9.6)); _small(Vector3(-9.6, LEVEL + 2.9, 3.7), Color(1.0, 0.88, 0.70), 3.2, 9.0)
	group = ""


## What the hall is mirrored in: three taken from high up for everything that stands in it, and for its deck eight of its own, taken from a man's height
## over the lanes. Those three end in the middle of the open floor, and past its box a mirror thinks there is a wall: from eleven metres up it then
## looked down at the deck and the back of the ore rail, and every wet place was brown. The deck's go from end to end of the hall, a pair to three bays
## (port of the mills and starboard of them), and each stretch of deck asks only its own: by layer, Hall.UNDERFOOT.
const MIRRORS: Array[Vector3] = [Vector3(-10.2, 1.5, 12.0), Vector3(-10.2, 1.5, 36.0), Vector3(-10.2, 1.5, 61.0), Vector3(-10.2, 1.5, 84.0), Vector3(11.4, 1.5, 15.0), Vector3(11.4, 1.5, 26.0), Vector3(11.8, 1.5, 62.0), Vector3(11.8, 1.5, 84.0)]
func probes() -> void:
	for k in 3:
		_mirror(Vector3(-6, 11, 16 + k * 32), AABB(Vector3(-26, -6, -1 + k * 32), Vector3(40, 34, 34)), 0xFFFFF & ~UNDERFOOT, 80.0)
	for k in MIRRORS.size():
		var port := k < 4; _mirror(MIRRORS[k], AABB(Vector3(-20.2 if port else MILL_X, -1.0, -0.2), Vector3(MILL_X + 20.2 if port else 20.2 - MILL_X, 27.0, BAYS * BAY + 0.6)), 2 << (k % 4), 110.0)


func _mirror(from: Vector3, room: AABB, whom: int, far: float) -> void:
	var p := ReflectionProbe.new(); p.position = room.get_center(); p.size = room.size; p.origin_offset = from - p.position; p.box_projection = true; p.interior = true; p.max_distance = far; p.update_mode = ReflectionProbe.UPDATE_ONCE; p.enable_shadows = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.reflection_mask = whom; add_child(p)


