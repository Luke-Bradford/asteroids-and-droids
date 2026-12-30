class_name WardShell
extends RefCounted
## What the ward is lined with: walls, roof with its long light, floor, lobby, and the inner face of its door. The pieces and where each of them goes
## are tools/blender/ward_shell.py's. Nothing here can be walked into: MillParasol.ROOFS, WALLS and LEAF are what bodies meet.
## It keeps the light out by itself, for the wall behind the beds is thinner than its box, and what stood in that box would be in its shadow.

const SET := "ward_shell"
## Where the pieces have their nought: on the deck, in the middle of the aisle.
const MID := Vector3(39.7, 0, 0)
## What throws a shadow of its own. The rest is wall, floor and roof, and is backed by what `_dark` puts there.
const STANDS_OUT: Array[String] = ["Rib", "RoofLight", "RoofLightEnd", "RoofTie", "Board", "BoardOff", "BayWhole", "BaySplit", "BayShut", "BayGone", "NightLamp", "FarEnd", "Entry", "Lobby"]
## How thick a wall may be and still have all of the lining in front of it.
const THIN := 0.05

## Where light that has already been round the room once comes off a pale wall: at the far end of the ward, and in the lobby off the wall behind
## the bench, and off the floor to the foot of the wall with the slate. Each: where, how far it goes, how much of it.
const AGAIN: Array[Array] = [[Vector3(39.7, 1.5, -14.0), 9.0, 3.6], [Vector3(39.9, 1.3, 16.4), 5.5, 3.2], [Vector3(38.3, 0.7, 14.7), 3.6, 1.5]]
## The aisle, from its far end to the door, and at how many places on it the sun is asked after.
const FROM := -17.0
const TO := 9.4
const PLACES := 18
## The colour of it by then, for the lining is cream.
const WARM := Color(1.0, 0.93, 0.80)
## How bright the dust on the roof's glass is from below, with the sun behind all of it.
const PANES := 0.55

var skin := Fitted.new(SET)
var _again: Array[OmniLight3D] = []
var _panes: ShaderMaterial


## All of it under `into`, whose nought is the ward's; and the inner face of the door on `leaf`, whose nought is the same with the door shut.
func fill(into: Node3D, leaf: Node3D) -> void:
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/%s/%s.json" % [SET, SET]))
	for s: Array in told.stands:
		var m := _put(s[0], MID + Vector3(s[1], s[2], s[3]), s[4], into); m.scale.z = s[5]
		if s[0] == "RoofPanes": m.layers = MillParasolDeck.LAYER; _panes = m.get_active_material(0) as ShaderMaterial # the lamps that stand in for light off the floor would each show in the glass
	var f := MillParasol.LEAF.get_center(); _put("LeafInside", Vector3(f.x, 0, f.z), 90.0, leaf)
	for b in _dark(): var m := MeshInstance3D.new(); var box := BoxMesh.new(); box.size = b.size; m.mesh = box; m.position = b.get_center(); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; into.add_child(m)
	for a: Array in AGAIN:
		var l := OmniLight3D.new(); l.position = a[0]; l.omni_range = a[1]; l.omni_attenuation = 0.8; l.light_color = WARM; l.light_specular = 0.0; l.light_volumetric_fog_energy = 0.0; l.light_cull_mask = ~(MillParasolDeck.LAYER | MillParasolOutside.LAYER); l.visible = false; into.add_child(l); _again.append(l)


## How much sun lies on the aisle, all along it: 0 none, 1 when every place on it is lit. It is what `thrown_back` wants to know.
static func on_aisle(g: MillGlare) -> float:
	var much := 0.0
	for k in PLACES: much += g.falls(Vector3(MID.x, 0.02, lerpf(FROM, TO, (k + 0.5) / PLACES))) / PLACES
	return much


## Light off the lining, by how much sun lies on the aisle. Whoever turns the shade says so.
func thrown_back(much: float) -> void:
	if _panes != null: _panes.set_shader_parameter("lit", PANES * much)
	for k in _again.size(): _again[k].light_energy = AGAIN[k][2] * much; _again[k].visible = much > 0.01


func _put(piece: String, at: Vector3, yaw: float, on: Node3D) -> MeshInstance3D:
	var m := skin.put(piece, at, yaw); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if piece in STANDS_OUT else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(m); return m


## Her roof as it is, and her walls no thicker than keeps the light out, along their outer faces.
static func _dark() -> Array[AABB]:
	var all: Array[AABB] = []; var here := AABB(Vector3(36, -1, -20.5), Vector3(7.8, 5, 38.7)); var mid := here.get_center()
	for b in MillParasol.ROOFS: if here.encloses(b): all.append(b)
	for b in MillParasol.WALLS:
		if not here.has_point(b.get_center()): continue
		var thin := b; var a := 0 if b.size.x < b.size.z else 2
		if b.position.z > 12.0 and b.end.z < 13.0: all.append(b); continue # the one in the room is lined on both sides
		if b.get_center()[a] > mid[a]: thin.position[a] = b.end[a] - THIN
		thin.size[a] = THIN
		if a == 2: thin.position.x -= 0.3; thin.size.x += 0.6 # past the corner, to where the sides are thinned to
		all.append(thin)
	return all
