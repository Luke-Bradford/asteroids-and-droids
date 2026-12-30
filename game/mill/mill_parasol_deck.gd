class_name MillParasolDeck
extends RefCounted
## How the deck of the Parasol looks: the pieces out of tools/blender/parasol_deck.py, stood where MillParasolRoom has its solids, and the light that
## what the shaft lies on throws back at them. Nothing here can be walked into and nothing is decided here.

const SET := "parasol_deck"
## My pieces work out for themselves what is thrown back, so the lamp that stands in for it on everything else passes them by.
const LAYER := 1 << 17
## The door's leaf has one face in the ward, and what the ward is lit by falls on that.
const INSIDE := 1 << 16
## One plate of either deck, and how many there are: from the corner of each.
const DARK := Vector2(3.1, 5.0)
const PALE := Vector2(3.5, 44.0 / 12.0)
const DARKS: Array[String] = ["DeckDarkA", "DeckDarkB", "DeckDarkC", "DeckDarkD", "DeckDarkE", "DeckDarkF"]
const PALES: Array[String] = ["DeckPaleA", "DeckPaleB", "DeckPaleC", "DeckPaleD", "DeckPaleE"]
## The round house from its first standing side to its last, and the ward's wall from its far end to the door.
const HOUSE: Array[String] = ["HouseBare", "HouseQuilt", "HouseSlate", "HouseBoard", "HouseBare", "HouseQuilt", "HouseBare", "HouseBoard"]
const BAYS: Array[String] = ["WardPlain", "WardPipes", "WardPlain", "WardNew", "WardPlain", "WardPlain", "WardPlain", "WardPlain", "WardGone", "WardPipes"]
const BAY := 3.44
const RAILS: Array[float] = [-18.6, -14.9, -8.3, -4.0, 0.2, 6.9, 10.5]
## The edges of her deck: from, to, and which way is off it. A length of rim is 2.5 m.
const EDGES: Array = [[Vector3(-9, 0, -26), Vector3(-9, 0, 14), Vector3.LEFT], [Vector3(-9, 0, 14), Vector3(22, 0, 14), Vector3.BACK], [Vector3(-9, 0, -26), Vector3(12.7, 0, -26), Vector3.FORWARD], [Vector3(22, 0, 22), Vector3(36, 0, 22), Vector3.BACK], [Vector3(22, 0, -22), Vector3(36, 0, -22), Vector3.FORWARD], [Vector3(22, 0, 14), Vector3(22, 0, 22), Vector3.LEFT], [Vector3(36, 0, 18.1), Vector3(36, 0, 22), Vector3.RIGHT], [Vector3(36, 0, -22), Vector3(36, 0, -20.5), Vector3.RIGHT]]
const RIM := 2.5
## Where people went: from x and z to x and z.
const WAYS: Array[Vector4] = [Vector4(6.6, -15.2, 2.9, -5.4), Vector4(2.9, -5.4, 1.9, -3.4), Vector4(6.6, -15.2, 16.2, -12.6), Vector4(16.2, -12.6, 16.2, -23.4), Vector4(16.2, -12.6, 22.5, -11.8), Vector4(22.5, -11.8, 34.8, -11.6), Vector4(2.9, -5.4, 22.2, -2.5), Vector4(22.2, -2.5, 34.8, 3.4), Vector4(34.8, 3.4, 33.6, 14.2), Vector4(33.6, 14.2, 35.8, 14.6), Vector4(22.2, 10.2, 33.6, 14.2), Vector4(32.2, 2.2, 29.2, -10.9)]
## What stands on the deck and keeps light off its foot: x, z, how wide, how high.
const STANDS: Array[Vector4] = [Vector4(0, 0, 0.95, 1.6), Vector4(1.9, -2.4, 0.16, 0.7), Vector4(8, -18, 1.1, 1.8), Vector4(27, -8, 0.7, 0.5), Vector4(11.6, -17.2, 0.7, 0.3), Vector4(20.2, -4.6, 0.42, 0.5), Vector4(0.7, -8.6, 0.62, 0.2), Vector4(5, -19.3, 0.5, 1.0)]
const LENGTHS := 12
const MAST_FROM := 3.45
const MAST_LONG := 53.4 / LENGTHS
const HEAD := 57.4
const DRUM := 1.4 # how tall the drum of the head is: its top is flat
## How far the shoes come up round the skirt when the drag is on.
const LIFTS := 0.40
## What a sunlit plate gives back of what falls on it, and what of that comes down again off the shade with all of the shaft on her.
const GIVES := 0.18
const FROM_SHADE := 0.30
const LEAST := 0.45

var skins := Fitted.new(SET)
## What was left on it: the light is the same on that.
var left: MillParasolLeft
var _room: Node3D
var _hub: Node3D
var _shoes: MeshInstance3D
var _film := ShaderMaterial.new()
var _told := []


func _init(room: Node3D, hub: Node3D) -> void: _room = room; _hub = hub; left = MillParasolLeft.new(room); _film.shader = load("res://kit/film_shaft.gdshader")


func _tell(what: String, value: Variant) -> void: skins.tell(what, value); left.skins.tell(what, value); _film.set_shader_parameter(what, value)


## Where in the world the foot of her stem is, and how she lies: her skins work out their light in her own metres.
func stands(at: Transform3D) -> void: _tell("ground", at.origin); _tell("lies", at.basis.inverse())


## A sheet of foil shows what is round it as long as it is here.
func shows(t: MillItem, dull: float) -> void:
	var here := MillParasol.within(t.position); var now := [here, dull]; if t.get_meta("shown", []) == now: return
	t.set_meta("shown", now)
	for m: MeshInstance3D in ([t.model] if t.model is MeshInstance3D else []) + t.model.find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name == "mirror": m.set_surface_override_material(k, _film if here else Hall.mirror()); m.set_instance_shader_parameter("dull", dull)


func _put(piece: String, at: Vector3, yaw := 0.0, on: Node3D = _room, casts := true) -> MeshInstance3D:
	var m := skins.put(piece, at, yaw); m.layers = LAYER; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if casts else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(m); return m


func build(ahead: MillAhead, lever: Node3D, leaf: Node3D, drum: Node3D) -> void:
	_stem(lever); await ahead.breath(); _plates(); await ahead.breath(); _side(leaf); await ahead.breath(); for n: String in ["LinenWalls", "LinenRoof", "LinenRacks", "Rails"]: _put(n, Vector3.ZERO)
	_put("LockDrum", Vector3.ZERO, 0.0, drum); await ahead.breath(); left.build(); await ahead.breath(); _tells()


func _stem(lever: Node3D) -> void:
	for n: String in ["StemFoot", "StemGuides"]: _put(n, Vector3.ZERO)
	_put("LeverRod", Vector3.ZERO, 0.0, _room, false); _shoes = _put("StemShoes", Vector3.ZERO); _put("LeverPost", lever.position); _put("LeverArm", Vector3.ZERO, 0.0, lever)
	for k in HOUSE.size(): var a := (k + 1.5) * TAU / 12.0; _put(HOUSE[k], Vector3(cos(a), 0, sin(a)) * 3.5, 90.0 - rad_to_deg(a))
	var end := 8.5 * TAU / 12.0; var on := Vector3(cos(end), 0, sin(end)) * 3.5 + Vector3(-sin(end), 0, cos(end)) * 0.943; _put("HousePost", on, 0.0)
	# All above turns.
	_put("StemRing", Vector3.ZERO, 0.0, _hub); _put("Head", Vector3(0, HEAD, 0), 0.0, _hub, false)
	for k in LENGTHS: var y := MAST_FROM + k * MAST_LONG; _put("MastLength", Vector3(0, y, 0), 0.0, _hub, k < 2); _put("MastNo%d" % (k + 1), Vector3(0, y, 0), 0.0, _hub, false)
	var o := MillParasol.CORD; _put("CordEnd", Vector3(o.x, o.y, 0), 0.0, _hub); for k in LENGTHS: _put("CordLength", Vector3(o.x, lerpf(o.y, o.z, float(k) / LENGTHS), 0), 0.0, _hub, k < 2)
	_put("CordEnd", Vector3(o.x, o.z, 0), 0.0, _hub, false).rotation.z = PI # and the same eye at the top, held by the last strut, whose band stands on the drum of the head
	for k in 6: _put("Standoff", Vector3(0, lerpf(4.0, HEAD + DRUM + 0.04, k / 5.0), 0), 0.0, _hub, k < 1)


func _plates() -> void:
	for i in 10: for j in 8: var n := (i * 5 + j * 3 + (i * j) % 4) % 11; _put(DARKS[[0, 1, 5, 3, 0, 4, 5, 0, 2, 1, 5][n]], Vector3(-9.0 + (i + 0.5) * DARK.x, 0, -26.0 + (j + 0.5) * DARK.y), 0.0, _room, false)
	for i in 4: for j in 12:
		var piece: String = PALES[[0, 2, 1, 0, 4, 3, 0][(i * 3 + j * 5 + (i * j) % 3) % 7]] if i != 2 else "DeckPaleLine" if j % 3 else "DeckPaleLineB"
		_put(piece, Vector3(22.0 + (i + 0.5) * PALE.x, 0, -22.0 + (j + 0.5) * PALE.y), 180.0 if (i + j) % 2 and i != 2 else 0.0, _room, false)
	for k in 22: _put("Duct", Vector3(1.9 + k * 1.55, 0, 0), 0.0, _room, false)
	for e: Array in EDGES:
		var long: float = (e[0] as Vector3).distance_to(e[1]); var n := maxi(1, roundi(long / RIM)); var off: Vector3 = e[2]
		for k in n: var m := _put("DeckRim", (e[0] as Vector3).lerp(e[1], (k + 0.5) / n), rad_to_deg(atan2(off.x, off.z)), _room, false); m.scale = Vector3(long / n / RIM, 1, 1)


func _side(leaf: Node3D) -> void:
	var wall := MillParasol.WALLS[0].position.x
	for k in BAYS.size(): var z := -20.4 + (k + 0.5) * BAY; _put(BAYS[k], Vector3(wall, 0, z), -90.0); _put("WardNo%d" % (k + 1), Vector3(wall - 0.054, 2.62, z - 1.22), -90.0, _room, false)
	_put("WardName", Vector3(wall - 0.055, 1.80, -4.0), -90.0, _room, false); for z in RAILS: _put("WardRail", Vector3(wall, 0, z), -90.0)
	_put("AlcoveA", Vector3(wall, 0, -11.5), -90.0); _put("AlcoveB", Vector3(wall, 0, 3.5), -90.0); _put("Eave", Vector3(wall, 0, 15.2), -90.0); _put("Trolley", Vector3(27, 0, -8)); _put("DoorWall", Vector3(wall, 0, 14.6), -90.0)
	var f := MillParasol.LEAF.get_center(); _put("DoorLeaf", Vector3(f.x, 0, f.z), -90.0, leaf).layers |= INSIDE


## What never changes: where roofs keep the sun off, and where people went.
func _tells() -> void:
	var r := MillParasol.ROOFS; var linen := r[0].merge(r[1]).merge(r[2]).merge(r[3]); var ward := r[7].merge(r[8]).merge(r[9]).merge(r[10]); var lids := PackedVector4Array(); var high := PackedFloat32Array(); var stands := PackedVector4Array(STANDS); var ways := PackedVector4Array(WAYS)
	for b: AABB in [linen, r[4], r[5], r[6], ward]: lids.append(Vector4(b.position.x, b.position.z, b.end.x + (0.4 if b.end.x == 36.0 else 0.0), b.end.z)); high.append(b.position.y)
	lids.append(Vector4(26.25, -8.88, 27.75, -7.12)); high.append(0.36); var many := lids.size(); lids.resize(8); high.resize(8); stands.resize(8); ways.resize(12)
	for t: Array in [["ground", MillParasol.AT], ["lids", lids], ["lid_at", high], ["lid_many", many], ["slit", Vector4(r[0].end.x, r[2].end.z, r[1].position.x, r[3].position.z)], ["room", Vector4(12.85, -26.15, 22.15, -14.15)], ["posts", stands], ["post_many", STANDS.size()], ["ways", ways], ["way_many", WAYS.size()], ["from_", MillGlare.IN], ["to_", MillGlare.OUT]]: _tell(t[0], t[1])


## What the shaft lies on now, and what sheets send on, throws light back. `lands`: where each of those comes down, and in watts how much.
func lit(g: MillGlare, bright: float, lands: Array) -> void:
	_shoes.position.y = LIFTS * smoothstep(0.0, 1.0, g.brake); var pools := PackedVector4Array(); var on := 0.0; var way := Vector2.from_angle(g.turn); var starts := lerpf(MillGlare.IN, MillGlare.OUT, g.laced)
	for k in 3:
		var a := lerpf(starts, MillGlare.OUT, k / 3.0); var b := lerpf(starts, MillGlare.OUT, (k + 1) / 3.0); var r := (a + b) * 0.5; var p := way * r; var area := 2.0 * MillGlare.WIDE * r * (b - a)
		var here := smoothstep(-3.0, 3.0, minf(minf(p.x + 9.0, 44.0 - p.x), minf(p.y + 26.0, 22.0 - p.y))); on += here * area
		if here * area > 0.5: pools.append(Vector4(p.x, 0.0 if p.x < 36.0 else 3.5, p.y, bright * GIVES * area * here / PI))
	for z: float in [-21.7, -20.0, -18.3]: var much := g.falls(Vector3(20.525, 0.0, z)); if much > 0.01: pools.append(Vector4(20.525, 0.01, z, bright * GIVES * 0.12 * much / PI * 2.0))
	for l: Array in lands: if pools.size() < 8: pools.append(Vector4(l[0].x, l[0].y, l[0].z, bright * GIVES * float(l[1]) / MillGlare.SUN * 1.6 / PI))
	var many := pools.size(); pools.resize(8); var now := [pools, many, snappedf(FROM_SHADE * lerpf(LEAST, 1.0, clampf(on / 300.0, 0.0, 1.0)), 0.0001), g.turn, g.laced]
	if now == _told: return
	_told = now; _tell("pools", pools); _tell("pooled", many); _tell("shade", now[2]); _tell("swung", g.turn); _tell("sewn", g.laced)
