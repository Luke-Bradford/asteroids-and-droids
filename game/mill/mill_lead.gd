class_name MillLead
extends Node3D
## How what the ship gives gets to the ring with no cable that long: a place for a hoop by the great plant's last coil, and one on the post at the
## ring's foot. And what comes back that way once they are gone: stones, with names cut in them. Plain so far.

## A hoop set down against this goes square onto it.
const POST := "hoop_post"
## Whose the first stones are, and after those, what they have been doing.
const TOLD: Array[String] = ["IT RAINED\nWE STOOD IN IT", "THE COFFEE IS REAL", "LAMB HAS A GARDEN\nBIGGER THAN YOURS", "TWO WEDDINGS", "NOVAK PLAYS AGAIN\nBADLY", "HOW IS THE TREE", "KIM'S GIRL ASKED\nWHAT A HARROW IS", "NOBODY WEIGHS US\nHERE", "WE KNOCK ON\nDOORS STILL", "ANOTHER GIRL", "PRICE DIED\nOLD AND IN BED", "THE CHILDREN ASK\nIF YOU MIND THE DARK", "WE LOOK UP"]
## Along the walk, on the side of the ring: from where, how far apart, and how many there is room for.
const FROM_X := 34.0
const EACH := 1.15
const ROOM := 30
const KG := 60

var game: MillGame
var _stones := Node3D.new()
var _many := -1
var _built := false


func setup(g: MillGame) -> void: game = g; add_child(_stones); _aboard()


static func _plate(on: Node3D, k: int, at: Transform3D, deep: float) -> void:
	if k == 0: # the one at the ring is drawn with the stand it is on: MillRingLook.walk
		var c := CylinderMesh.new(); c.top_radius = 0.50; c.bottom_radius = 0.56; c.height = deep; c.radial_segments = 36; var m := MeshInstance3D.new(); m.mesh = c; m.material_override = Hall.paint("accent", false, 0.25); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.transform = at * Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, -0.142 - deep * 0.5)); on.add_child(m)
	var b := MillSolid.box(on, Vector3.ONE, Vector3.ZERO); b.transform = at * Transform3D(Basis.IDENTITY, Vector3(0, 0, -0.142 - deep * 0.5)); ((b.get_child(0) as CollisionShape3D).shape as BoxShape3D).size = Vector3(1.0, 1.0, deep); b.set_meta(POST, k)


## The last coil's two leads come down to it, and two feet hold it up.
func _aboard() -> void:
	var at := MillRing.post(0); _plate(self, 0, at, 0.10); var coil := MillFire.hoop(MillFire.HOOPS - 1); var skin := Hall.paint("cable", false, 0.4); var steel := Hall.paint("steel", false, 0.3); var back := at.origin.x - 0.26
	for s: float in [-1.0, 1.0]:
		var path := Curve3D.new(); path.add_point(coil + Vector3(2.50, 1.573, s * 0.27), Vector3.ZERO, Vector3(0.22, 0.10, 0)); path.add_point(Vector3(back - 0.03, at.origin.y + 0.26, at.origin.z + s * 0.20), Vector3(-0.02, 0.24, 0), Vector3.ZERO)
		var p := path.get_baked_points(); for k in range(0, p.size() - 1): MillRingRoom.wire(self, p[k], p[k + 1], 0.045, skin)
		MillRingRoom.wire(self, Vector3(back + 0.02, at.origin.y + 0.1, at.origin.z + s * 0.36), Vector3(back - 0.10, coil.y, at.origin.z + s * 0.46), 0.035, steel)
	var l := Label3D.new(); l.text = "FEED, OUT"; l.font_size = 64; l.pixel_size = 0.0010; l.modulate = Color(0.85, 0.82, 0.74); l.outline_size = 0; l.shaded = true; l.double_sided = false; l.transform = at * Transform3D(Basis.IDENTITY, Vector3(0, 0.30, -0.139)); add_child(l)


func step(_dt: float) -> void:
	if not _built and game.gate.anybody(): _built = true; _plate(self, 1, MillRing.post(1), 0.143)
	var n := game.sim.forty.stones; if not _built or n == _many: return
	_many = n; for c in _stones.get_children(): c.queue_free()
	for k in range(maxi(0, n - ROOM), n): _stone(k)


## What is cut in the k-th of them.
static func says(k: int) -> String:
	var each := MillForty.NAMES; if k * each < MillForty.MANY: return "\n".join(MillHomes.NAMES.slice(k * each, (k + 1) * each))
	var j := k - MillForty.MANY / each; return TOLD[j] if j < TOLD.size() else "|".repeat(1 + j % 5)


func _stone(k: int) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 900 + k; var big := Vector3(0.36, 0.30, 0.22); var at := MillGate.AT + Vector3(FROM_X - EACH * (k % ROOM), MillRing.WALK_Y + big.y * 0.5, MillRing.WALK_Z - 0.72); var n := Node3D.new(); n.transform = Transform3D(Basis(Vector3.UP, r.randf_range(-0.22, 0.22)), at); _stones.add_child(n)
	var m := MillRingLook.near().put("StoneNamed"); m.position.y = -big.y * 0.5; m.set_instance_shader_parameter("which", float(k)); n.add_child(m); MillSolid.box(n, big, Vector3.ZERO)
	for f: Array in [[says(k), Transform3D(Basis.IDENTITY, Vector3(0, 0, big.z * 0.5 + 0.002)), 0.00074], [str(KG), Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(0, big.y * 0.5 + 0.002, 0)), 0.0018]]:
		var l := Label3D.new(); l.text = f[0]; l.font_size = 64; l.pixel_size = f[2]; l.modulate = Color(0.05, 0.05, 0.05); l.outline_size = 0; l.shaded = true; l.double_sided = false; l.line_spacing = -6; l.transform = f[1]; n.add_child(l)
