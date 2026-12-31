class_name MillParasolLeft
extends RefCounted
## What the leaving left on the deck of the Parasol, and what the ward's big wall has on it: the pieces out of tools/blender/parasol_left.py. The card
## is in docs/superpowers/specs/2026-12-27-the-bright.md. What there is one of was drawn where it stands and is put at nought. Nothing here can be
## picked up, and none of it stands in a way that is walked.

const SET := "parasol_left"
## What was drawn where it stands. What is only paint throws no shadow.
const PLACED: Array[String] = ["BoardsLashed", "BoardLoose", "BoardStood", "TrolleyLash", "Hose", "Lead"]
## The line is thinner than a dot of what the light keeps its shadows on: thrown, its shadow came out in dashes, and a thicker one wriggled as the light went round.
const FLAT: Array[String] = ["Chalk", "HandLine"]
## The same places are in the script: the line was drawn over these.
const POSTS: Array[Vector2] = [Vector2(32.6, 13.0), Vector2(32.7, 9.8), Vector2(32.6, 6.6), Vector2(32.7, 2.0), Vector2(32.6, -3.2), Vector2(31.7, -6.4), Vector2(30.6, -9.4), Vector2(25.4, -10.2), Vector2(18.3, -10.9), Vector2(14.2, -11.0), Vector2(10.2, -11.9)]
## x, z and which way each looks.
const LAMPS: Array[Vector3] = [Vector3(7.2, -8.8, 170), Vector3(4.4, -21.9, 62), Vector3(19.3, -13.35, -118), Vector3(19.0, 4.6, 118)]
const TRACKS: Array[Vector3] = [Vector3(3.0, -14.75, 0), Vector3(3.0, -12.25, 0), Vector3(1.6, -14.75, 0), Vector3(1.6, -12.25, 0), Vector3(25.60, -9.25, 0), Vector3(25.60, -6.75, 0), Vector3(28.40, -9.25, 0), Vector3(28.40, -6.75, 0), Vector3(14.0, 6.0, 90), Vector3(16.5, 6.0, 90), Vector3(14.0, 7.4, 90), Vector3(16.5, 7.4, 90), Vector3(33.0, -16.0, 0), Vector3(34.3, -16.0, 0)]
const CLEATS: Array[Vector3] = [Vector3(13.2, -18.6, 20), Vector3(10.4, -7.4, 75), Vector3(24.3, -4.4, 90), Vector3(29.4, -11.0, 70)]
const STRAPS: Array[Vector3] = [Vector3(4.2, -12.1, 30), Vector3(15.4, 5.4, 75), Vector3(29.6, -4.6, -40), Vector3(24.6, 7.6, 200), Vector3(33.0, -14.9, 100)]
const REEL := Vector3(20.2, -4.6, 90)
const OPEN := Vector3(0.7, -8.6, 158)
const SHUT: Array[Vector3] = [Vector3(8.8, -11.2, 82), Vector3(13.7, -9.3, 0), Vector3(17.6, 2.6, 90), Vector3(27.2, -13.4, 90)]
## Along the ward's wall: how high, and how far along.
const DUCT := 2.83
const DUCTS: Array[Vector2] = [Vector2(-9.0, 5), Vector2(6.0, 4)] # where each run begins, and how many lengths it has
const BOXED: Array[int] = [2, 6]
const VENTS: Array[Vector2] = [Vector2(2.10, -9.35), Vector2(2.02, -0.35), Vector2(2.10, 7.40)]
const LADDER := -7.45
const WINDER := Vector2(1.36, -8.62)
const HOOKS := Vector3(12.66, 1.86, -17.35)
## What of it stops a body: the middle of each, how big, and how it is turned.
const SOLIDS: Array = [[Vector3(11.58, 0.26, -17.2), Vector3(1.55, 0.52, 2.15), 0.0], [Vector3(5.0, 1.12, -19.3), Vector3(2.0, 0.45, 0.65), -58.0], [Vector3(20.2, 0.52, -4.6), Vector3(0.86, 1.04, 0.72), 90.0], [Vector3(0.7, 0.10, -8.6), Vector3(1.05, 0.20, 1.05), 158.0], [Vector3(35.76, 1.2, 11.18), Vector3(0.40, 2.1, 0.62), 0.0]]

var skins := Fitted.new(SET)
var _room: Node3D


func _init(room: Node3D) -> void: _room = room


static func solids(on: Node3D) -> void:
	for s: Array in SOLIDS: MillSolid.box(on, s[1], s[0], Vector3(0, deg_to_rad(s[2]), 0))
	for l in LAMPS: MillSolid.box(on, Vector3(0.12, 2.2, 0.12), Vector3(l.x, 1.1, l.y))
	var lid := Basis(Vector3.UP, deg_to_rad(OPEN.z)); MillSolid.box(on, Vector3(0.12, 1.02, 1.02), Vector3(OPEN.x, 0.68, OPEN.y) + lid * Vector3(-0.76, 0, 0), Vector3(0, deg_to_rad(OPEN.z), 0))


func _put(piece: String, at: Vector3, yaw := 0.0, casts := GeometryInstance3D.SHADOW_CASTING_SETTING_ON) -> void:
	var m := skins.put(piece, at, yaw); m.layers = MillParasolDeck.LAYER; m.cast_shadow = casts; _room.add_child(m)


## `all`: x, z and which way it looks, of each that stands on the deck.
func _stand(piece: String, all: Array[Vector3], casts := GeometryInstance3D.SHADOW_CASTING_SETTING_ON) -> void: for a in all: _put(piece, Vector3(a.x, 0, a.y), a.z, casts)


func build() -> void:
	for n in PLACED: _put(n, Vector3.ZERO)
	for n in FLAT: _put(n, Vector3.ZERO, 0.0, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	for p in POSTS: _put("LinePost", Vector3(p.x, 0, p.y))
	_stand("LampPost", LAMPS)
	for t in TRACKS: _put("Track", Vector3(t.x, 0.0 if t.x > 25.0 and t.x < 29.0 else MillParasolDeck.ON_CLOTH, t.y), t.z, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	_stand("Cleat", CLEATS); _stand("StrapUp", STRAPS); _stand("Reel", [REEL]); _stand("HatchOpen", [OPEN]); _stand("HatchShut", SHUT)
	var wall := MillParasol.WALLS[0].position.x; var k := 0
	for d in DUCTS: for n in int(d.y): _put("DuctWallB" if k in BOXED else "DuctWall", Vector3(wall, DUCT, d.x + 1.98 * n), -90.0); k += 1
	for v in VENTS: _put("Vent", Vector3(wall, v.x, v.y), -90.0)
	_put("Ladder", Vector3(wall, 0, LADDER), -90.0); _put("Winder", Vector3(wall, WINDER.x, WINDER.y), -90.0); _put("StrapHooks", HOOKS, -90.0)
