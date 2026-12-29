class_name WardSet
extends RefCounted
## The ward's furniture, ready to stand: a bed with its hood, its bedding as it was left, its number and its chalk; the stool beside it; and S-1 at
## the last of them. The pieces are tools/blender/ward.py's. How the beds stand is said here once, so that whoever lays out the room says only
## where the ward's nought is.

const BEDS := 24
## The middle of each pair of beds along the ward, from the door in, and where the two rows' head ends are.
const FIRST := 9.3
const APART := 2.5
const HEADS := {"inner": 36.1, "outer": 43.3}
## From the middle of a bed to its stool, away from the door; and how far that is from the bed's head end.
const STOOL := Vector2(1.0, 1.32)
## S-1 sits nearer the foot, so that its hand comes down where a wrist would lie.
const SITS := Vector2(0.95, 1.60)

## As each was left, from the first bed to the last: the bedding, whether it is turned left for right, the wool, how the hood was pushed up, the stool.
const LEFT: Array[Array] = [
	["BedMade", false, "wool_grey", "WardCover", "WardStoolWorn"], ["BedThrown", false, "wool_blue", "WardCover", "WardStool"],
	["BedStripped", false, "wool_moss", "WardCover", "WardStool"], ["BedThrown", true, "wool_grey", "WardCoverOut", "WardStool"],
	["BedThrown", false, "wool_moss", "WardCover", "WardStoolWorn"], ["BedChild", false, "wool_grey", "WardCover", "WardStool"],
	["BedMade", true, "wool_blue", "WardCoverOut", "WardStoolBare"], ["BedChild", true, "wool_moss", "WardCover", "WardStool"],
	["BedThrown", true, "wool_grey", "WardCover", "WardStool"], ["BedStripped", true, "wool_grey", "WardCover", "WardStoolWorn"],
	["BedStripped", false, "wool_blue", "WardCoverOut", "WardStool"], ["BedThrown", false, "wool_grey", "WardCover", "WardStoolBare"],
	["BedMade", false, "wool_moss", "WardCover", "WardStool"], ["BedChild", false, "wool_blue", "WardCover", "WardStoolWorn"],
	["BedThrown", false, "wool_blue", "WardCoverOut", "WardStool"], ["BedMade", true, "wool_grey", "WardCover", "WardStool"],
	["BedStripped", true, "wool_moss", "WardCover", "WardStoolBare"], ["BedThrown", true, "wool_moss", "WardCover", "WardStoolWorn"],
	["BedThrown", true, "wool_blue", "WardCover", "WardStool"], ["BedStripped", false, "wool_grey", "WardCoverOut", "WardStool"],
	["BedChild", true, "wool_grey", "WardCover", "WardStoolWorn"], ["BedMade", false, "wool_blue", "WardCover", "WardStool"],
	["BedThrown", false, "wool_grey", "WardCover", "WardStool"], ["BedLast", false, "wool_oat", "WardCoverOut", "WardStoolWorn"],
]
## Which bed the seven-year-old's was, and where on its pillow the boat stands; and the chalk on the last.
const BOAT_ON := 14
const BOAT := Transform3D(Basis(Vector3.UP, 0.62), Vector3(0.085, 0.6475, 0.470))
const CHALK := Transform3D(Basis(Vector3.UP, 0.40), Vector3(0.015, 0.6140, 0.560))

var skin := Fitted.new("ward")


static func is_outer(n: int) -> bool: return n % 2 == 0


## Where bed `n` (1 to 24, the first at the door, odd ones inner) stands: its nought is on the deck in the middle of its head end, and it runs along +z to its foot.
static func place(n: int) -> Transform3D:
	var z := FIRST - APART * ((n - 1) / 2); return Transform3D(Basis(Vector3.UP, -PI * 0.5 if is_outer(n) else PI * 0.5), Vector3(HEADS.outer if is_outer(n) else HEADS.inner, 0, z))


## The stool of bed `n`: on the side away from the door, its front to the door.
static func beside(n: int, at := STOOL) -> Transform3D:
	var bed := place(n); return Transform3D(Basis(Vector3.UP, PI), Vector3(bed.origin.x + (-at.y if is_outer(n) else at.y), 0, bed.origin.z - at.x))


## Bed `n` with everything on it, round its own nought.
func bed(n: int) -> Node3D:
	var b := Node3D.new(); b.name = "Bed%02d" % n; var left := LEFT[n - 1]; b.add_child(skin.put("WardBed")); b.add_child(skin.put(left[3])); b.add_child(skin.put("Chalk%02d" % n))
	var on := skin.put(left[0]); if left[1]: on.scale.x = -1.0
	_dye(on, left[2]); b.add_child(on)
	if n == BOAT_ON: var m := skin.put("FoilBoat"); m.transform = BOAT; b.add_child(m)
	if n == BEDS: var m := skin.put("LastChalk"); m.transform = CHALK; b.add_child(m)
	return b


func stool(n: int) -> MeshInstance3D: return skin.put(LEFT[n - 1][4])


## All of it under `into`, whose nought is the ward's. Gives back S-1, sitting at the last bed.
func fill(into: Node3D) -> SitterModel:
	for n in range(1, BEDS + 1):
		var b := bed(n); b.transform = place(n); into.add_child(b)
		var s := stool(n); s.transform = beside(n, SITS if n == BEDS else STOOL); into.add_child(s)
	var who := SitterModel.new("sit"); who.transform = beside(BEDS, SITS); into.add_child(who); return who


## The same blanket out of another wool.
func _dye(m: MeshInstance3D, wool: String) -> void:
	for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name == "wool_grey": m.set_surface_override_material(k, skin.of(wool, skin._on[String(m.name)][0], skin._on[String(m.name)][1]))
