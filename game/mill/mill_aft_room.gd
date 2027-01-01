class_name MillAftRoom
extends Node3D
## The Kettle's after half as it is seen: where sixty-six people slept, the plant that kept them warm, and the hold with its black plates and
## the leaves outside it. How the heat goes is MillAft's business. A child of MillKettleRoom, measured from the sill of her hatch.

const PATH := "res://assets/models/kettle_aft/kettle_aft.glb"
const MID := MillLongWay.MID
## The first of the wheels here in MillLock.WHEELS, and how many turns wind a leaf out or the gate aside.
const FIRST := 18
const TURNS := 5.0
## The plant, against her far side, and from there the shafts of its two taps. A handle's grip is so far out along it.
const STANDS := Vector3(48.9, 0, -19.60)
const TAPS: Array[Vector3] = [Vector3(2.65, 1.34, 0.27), Vector3(3.65, 1.34, 0.27)]
const GRIP := 0.30
const SIZES: Array[float] = [1.0, 0.76]
## The gate between the plant's room and the hold, and how far aside its leaf goes.
const GATE := Vector3(54.0, 0, MID)
const ASIDE := 1.14
## The hinge of a leaf, out from her side and down from her walks; how far one half stands off the other, folded.
const HINGE := Vector2(0.85, -0.35)
const HALF := 10.0
const APART := 0.24
## The cold plates that a block of ice went into once.
const HURT: Array[int] = [2, 5]
## The half of each leaf that lies outermost once they are folded: with the plates on it that kept stones off, or most of them gone, or with a
## corner of itself gone too.
const OUTER: Array[String] = ["GreatLeafOut", "GreatLeafTorn", "GreatLeafLoose", "GreatLeafBare", "GreatLeafBare", "GreatLeafMended", "GreatLeafTorn", "GreatLeafLoose"]
## The plates over each port, and how they lie: how many, how far apart, how tall and how deep.
const BANK := Vector3(0, 4.10, 0.14)
const PLATES := 10
const GAP := 0.40
const PLATE := Vector2(2.34, 1.44)
## The slings along her sides, so many to each cell; and on each line where a wall was taken out, so many to a face of it.
const ROW := 6
const LINE := 3
const ORDER := "KEEP THE CARGO COLD"
## They were run up out of whatever blankets there were.
const HUES: Array[Vector3] = [Vector3(0.20, 0.24, 0.26), Vector3(0.26, 0.20, 0.12), Vector3(0.17, 0.20, 0.14), Vector3(0.23, 0.12, 0.09), Vector3(0.31, 0.29, 0.24)]
## The lamps in the roof of the hold, two to a bay: which still burn. They hang on a switch in the gate, as in any cold store.
const BURNS: Array[bool] = [true, true, true, false, false, true, true, false]
const COLD_LIGHT := Color(0.80, 0.91, 1.0)
## How strong that is which comes back off the hold's floor, how high it seems to come from, and how far it goes.
const BOUNCE := Vector3(0.35, -3.0, 18.0)
const GLOW := Color(1.0, 0.66, 0.36)
## A lamp on one's head, in here: fifty metres off it has a white wall to fall on, further than a lamp goes in any other room, and what comes back off that is
## all there is. How strong it is at that length, how far it goes, how it falls off; and how strong what it throws back, and how far that goes.
const BEAM := Vector3(0.055, 72.0, 0.25)
const THROWN := Vector2(0.085, 34.0)
const FROM := Vector2(0.3, 16.0)  # as a share of the way to where the lamp falls, and never further: its walls are lit all along, and throw back as well
## What its glass sends to every side past the beam, as any lamp's does: how strong, how far, how it falls off, and how much of it a rail or a bolt head
## throws straight back. In any other room the walls are near enough to drown it. Here it is all that the plates beside one's own shoulder have.
const ROUND := Vector4(0.90, 18.0, 1.4, 0.4)
const BEHIND := 1.6  # and it is from this far behind the lamp, or a rail held at arm's length would burn white from end to end
const NEARLY := Vector2(5.0, 13.0)  # nearer than this what comes back is told already (MillGame._echoes)
## What the sun does to the whole of it, that comes in past an open leaf and through one port: to each bay from its own two. The far side has it only off the
## other wall. How strong with both open, how high it seems to come from (off the floor, where it falls), how far it goes.
const SUNNED := Vector3(1.15, -3.6, 24.0)
const SHADED := 0.25
const SUNLIGHT := Color(1.0, 0.955, 0.88)

var room: MillKettleRoom
var _rims: Array[Node3D] = []
var _handles: Array[Node3D] = []
var _door: AnimatableBody3D
var _leaves: Array[Array] = []
var _was: Array[float] = []
var _clicked: Array[int] = []
var _slabs := MultiMeshInstance3D.new()
var _ice: ShaderMaterial
var _thick := -1.0
## Everything in the sleeping places that ice can grow on, and how much there is.
var _skins: Array[Array] = []
var _own := {}
var _cased := -1.0
## The lamps in the roof: [what is seen, its light, which bay], and how long they have been on.
var _roof: Array[Array] = []
var _on := 0.0
var _beam := SpotLight3D.new()
var _thrown := OmniLight3D.new()
var _thrown_far := 20.0
var _round := OmniLight3D.new()
var _sunned: Array[OmniLight3D] = []


## Where a hand goes on a tap.
static func grip(k: int) -> Vector3: return MillKettle.AT + STANDS + TAPS[k] + Vector3(0, 0, 0.03)
func round_of(k: int) -> float: var a := room.game.sim.kettle.aft; return (a.gate if k == FIRST else a.leaves[k - FIRST - 1]) * TURNS


func setup(r: MillKettleRoom) -> void:
	room = r; var hall := r.game.view.hall
	var was := hall.filth; hall.filth = 0.18; hall.aired = false; var b := MillAft.BEDS; var p := MillAft.PLANT; var h := MillAft.HOLD
	var beds := _put("AftBeds", Vector3(b.position.x, 0, MID), -90.0); var first := _put("AftPartition", Vector3(b.position.x - 0.4, 0, MID), -90.0); var last := _put("AftPartition", Vector3(b.end.x, 0, MID), -90.0); _put("AftPlant", Vector3(p.position.x, 0, MID), -90.0); _put("AftGate", Vector3(p.end.x, 0, MID), -90.0)
	await room.game.ahead.breath(); MillSolid.like(_put("Ticker2", STANDS)); hall.filth = 0.35; _put("HoldHead", Vector3(h.position.x, 0, MID), -90.0); _put("HoldEnd", Vector3(h.end.x, 0, MID), -90.0)
	await room.game.ahead.breath()
	for k in 4: _put("HoldBay%d" % k, Vector3(h.position.x + MillAft.BAY * k, 0, MID), -90.0)
	for k in [1, 2, 3]: _put("HoldRail", Vector3(h.position.x + MillAft.BAY * k, 0, MID), -90.0)
	hall.filth = 0.0
	for k in 2: var n := Node3D.new(); n.position = STANDS + TAPS[k]; n.scale = Vector3.ONE * SIZES[k]; add_child(n); _put("Tap", Vector3.ZERO, 0.0, true).reparent(n, false); _handles.append(n)
	for k in 2: for s in 2: _says(MillAft.TO[s], STANDS + TAPS[k] + Vector3(0.215, 0.42 if s == 0 else -0.42, -0.174), 0.0, 0.040, Color(0.07, 0.07, 0.07))
	_says(ORDER, Vector3(p.end.x - 0.034, 2.62, MID), -90.0, 0.13, Color(0.74, 0.72, 0.64))
	_put("SeedRack", MillGarden.LEFT - Vector3(0.12, 0, 0), 90.0); for l: Array in [["FOR WHOEVER", 0.62, 0.075], ["COMES NEXT", 0.52, 0.075], ["PLANT HALF.", 0.39, 0.06], ["KEEP HALF.", 0.31, 0.06]]: _says(l[0], Vector3(MillGarden.LEFT.x - 0.108, MillGarden.LEFT.y + l[1], MillGarden.LEFT.z), 90.0, l[2], Color(0.07, 0.07, 0.07))
	await _hung(); await room.game.ahead.breath(); _wound(); await room.game.ahead.breath(); _outside(); _dark(); hall.filth = 0.18; await room.game.ahead.breath(); _plated(); _skins.clear()
	for m: Node in [beds, first, last] + get_tree().get_nodes_in_group("slings"): _whitens(m as MeshInstance3D); await room.game.ahead.breath()
	hall.filth = was; hall.aired = true; _solids(); _lit()


func _put(name: String, at: Vector3, yaw := 0.0, moves := false) -> MeshInstance3D: var m := room._put(name, at, yaw, moves); m.reparent(self, false); return m


func _says(text: String, at: Vector3, yaw: float, high: float, hue: Color) -> void:
	var l := Label3D.new(); l.text = text; l.font = load("res://assets/fonts/B612Mono-Bold.ttf"); l.font_size = 96; l.pixel_size = high / 96.0; l.shaded = true; l.outline_size = 0; l.modulate = hue; l.double_sided = false; l.position = at; l.rotation_degrees.y = yaw; add_child(l)


## Sixty slings, and two of them small and hung nearest to the plant; and the two by the way out that somebody left undone.
func _hung() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 21; var b := MillAft.BEDS; var cell := b.size.x / 3.0
	var hang := func(name: String, at: Vector3, yaw: float) -> void:
		var m := _put(name, at + Vector3(0, rng.randf_range(-0.03, 0.04), 0), yaw); m.rotation_degrees.z = rng.randfn(0.0, 1.3); m.rotation_degrees.x = rng.randf_range(-1.5, 0.5); m.add_to_group("slings"); m.set_meta("hue", rng.randi() % HUES.size())
	for s: float in [-1.0, 1.0]:
		await room.game.ahead.breath(); var wall := MID + s * (b.size.z * 0.5 - 0.06)
		for c in 3: for k in ROW: hang.call(["SlingOpen", "SlingLeft"][(k + c) % 2] if rng.randf() < 0.22 else "Sling", Vector3(b.position.x + c * cell + 0.42 + (k + 0.5) * (cell - 0.84) / ROW, 0.04, wall), 0.0 if s < 0.0 else 180.0)
		for c: int in [1, 2]: for face: float in [-1.0, 1.0]: for k in LINE: hang.call(["SlingOpen", "SlingLeft"][k % 2] if rng.randf() < 0.3 else "Sling", Vector3(b.position.x + c * cell + face * 0.03, 0.02, wall - s * (0.36 + 0.62 * k)), 90.0 * face)
	_put("SlingSmall", Vector3(MillAft.PLANT.position.x + 0.04, 0.55, -18.62), 90.0); _put("SlingLeast", Vector3(MillAft.PLANT.position.x + 0.04, 0.68, -18.10), 90.0)
	for k in range(MillSleep.HERS, MillSleep.SITS): _put("SlingOpen" if k == MillSleep.HERS else "SlingLeft", MillSleep.STALLS[k] - MillKettle.AT - Vector3(0.21, 0, 0), 90.0)


## The gate's leaf, and a wheel for it and for each of the great ones outside.
func _wound() -> void:
	_door = AnimatableBody3D.new(); _door.sync_to_physics = false; _door.collision_mask = 0; _door.position = GATE; add_child(_door); _put("KettleLeaf", Vector3.ZERO, 90.0, true).reparent(_door, false); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(0.09, 2.1, 1.10); c.shape = x; c.position.y = 1.06; _door.add_child(c)
	for k in range(FIRST, FIRST + 1 + MillAft.LEAVES):
		var n := Node3D.new(); n.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(MillLock.WHEELS[k][1])), MillLock.grip(k) - MillKettle.AT); add_child(n); _put("KettleHub", Vector3.ZERO).reparent(n, false); var rim := Node3D.new(); n.add_child(rim); _put("Wheel", Vector3.ZERO, 0.0, true).reparent(rim, false); _rims.append(rim)
	_was.resize(_rims.size()); _was.fill(-1.0); _clicked.resize(_rims.size()); _clicked.fill(0)


## Eight leaves, each in two halves, folded up against her side.
func _outside() -> void:
	for k in MillAft.LEAVES:
		var n := hinge(k); add_child(n)
		var near := Node3D.new(); n.add_child(near); _put("GreatLeaf", Vector3.ZERO, 0.0, true).reparent(near, false); var far := Node3D.new(); far.position = Vector3(0, 0, HALF); near.add_child(far); _put(OUTER[k], Vector3.ZERO, 0.0, true).reparent(far, false); _leaves.append([near, far])


## Where one of them is hung, and how far open it stands, 0 to 1: the near half goes down and the far one out.
static func hinge_turn(k: int) -> Basis: return Basis(Vector3.UP, 0.0 if MillAft.side(k) > 0.0 else PI)
static func hinge(k: int) -> Node3D: var at := MillAft.root(k); var s := MillAft.side(k); var n := Node3D.new(); n.position = Vector3(at.x, HINGE.y, at.z + s * HINGE.x); n.basis = hinge_turn(k); return n
## A leaf goes out until it is edge on to the sun and no further. Flat to it, it would take in more than it sheds.
static func edge(k: int) -> float: var sun := hinge_turn(k).inverse() * (MillKettle.LIES.inverse() * -Hall.SUN); return -atan(sun.y / sun.z)
static func unfold(k: int, near: Node3D, far: Node3D, v: float) -> void: var u := smoothstep(0.0, 1.0, v); near.rotation.x = lerpf(-PI * 0.5, edge(k), u); far.rotation.x = PI * (1.0 - u); far.position.y = -APART * (1.0 - u)


## What keeps the sun out of the hold but for the ports: only shadows of walls, for the walls themselves are plates with seams between them. They stand
## behind her ribs and before the cloth outside, or that would lie in a shadow nothing throws.
func _dark() -> void:
	var h := MillAft.HOLD; var shade := func(from: Vector3, to: Vector3) -> void: var b := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = (to - from).abs(); b.mesh = x; b.position = (from + to) * 0.5; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(b)
	var a := h.position - Vector3(0.35, 0.18, 0.43); var b := h.end + Vector3(0.6, 0.18, 0.43); shade.call(Vector3(a.x, b.y, a.z), Vector3(b.x, b.y + 0.02, b.z)); shade.call(Vector3(a.x, a.y - 0.02, a.z), Vector3(b.x, a.y, b.z)); shade.call(Vector3(b.x, a.y, a.z), Vector3(b.x + 0.1, b.y, b.z)); shade.call(Vector3(a.x - 0.02, 3.2, a.z), Vector3(a.x, b.y, b.z)); shade.call(Vector3(a.x - 0.02, a.y, a.z), Vector3(a.x, -0.2, b.z))
	for z: float in [a.z, b.z - 0.02]:
		shade.call(Vector3(a.x, 2.35, z), Vector3(b.x, b.y, z + 0.02)); shade.call(Vector3(a.x, a.y, z), Vector3(b.x, 0.88, z + 0.02)); shade.call(Vector3(a.x - 0.02, -0.2, z), Vector3(a.x, 3.2, MID + signf(z - MID) * 3.2))
		for k in 5: shade.call(Vector3(a.x if k == 0 else MillAft.ALONG + MillAft.BAY * (k - 1) + 1.15, 0.88, z), Vector3(b.x if k == 4 else MillAft.ALONG + MillAft.BAY * k - 1.15, 2.35, z + 0.02))


## The plates over each port, and the ice that comes to stand on both sides of every one.
func _plated() -> void:
	for k in MillAft.LEAVES: _put("ColdBankHurt" if k in HURT else "ColdBank", _bank(k).origin, 0.0 if MillAft.side(k) < 0.0 else 180.0)
	_ice = Hall.ice().duplicate(); _ice.set_shader_parameter("bends", 0.03); _ice.set_shader_parameter("fogs", 0.6); _ice.set_shader_parameter("throws", 0.30); _ice.set_shader_parameter("white", 0.42)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _slab(); mm.instance_count = MillAft.LEAVES * PLATES * 2; _slabs.multimesh = mm; _slabs.material_override = _ice; _slabs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _slabs.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _slabs.visible = false; add_child(_slabs)


static func _bank(k: int) -> Transform3D:
	var at := MillAft.root(k); var s := MillAft.side(k); return Transform3D(Basis(Vector3.UP, 0.0 if s < 0.0 else PI), Vector3(at.x, BANK.y, at.z - s * BANK.z))


## A slab a metre each way, thick along x from 0 to 1, bellied out in the middle and thin at its rim.
static func _slab() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); const N := 12; var lumps := FastNoiseLite.new(); lumps.frequency = 1.4; lumps.seed = 3
	var high := func(u: float, v: float) -> float: var rim := minf(minf(u, 1.0 - u), minf(v, 1.0 - v)); return smoothstep(0.0, 0.10, rim) * (0.88 + 0.35 * lumps.get_noise_2d(u * 2.0, v * 2.0))
	for j in N + 1: for i in N + 1:
		var u := float(i) / N; var v := float(j) / N; var x: float = high.call(u, v); var d := 0.02; st.set_normal(Vector3(1.0, -(high.call(minf(1, u + d), v) - high.call(maxf(0, u - d), v)) * 1.4, -(high.call(u, minf(1, v + d)) - high.call(u, maxf(0, v - d))) * 1.4).normalized()); st.set_color(Color(1, 0, 0)); st.add_vertex(Vector3(x, u - 0.5, v - 0.5))
	for j in N: for i in N: var a := j * (N + 1) + i; for k: int in [a, a + N + 1, a + 1, a + 1, a + N + 1, a + N + 2]: st.add_index(k)
	return st.commit()


## Metal and cloth of its own, for what the ice may come to, and how soon it does: metal takes it first and cloth never wholly. A sling is
## besides of whatever blanket there was.
const TAKES := {"kettle_bare": 1.0, "kettle_rib": 1.0, "kettle_shell": 1.0, "steel": 1.0, "alu": 1.0, "skin_pale": 0.9, "kettle_cloth": 0.7, "kettle_cloth_new": 0.7, "kettle_cloth_old": 0.7, "webbing": 0.7, "binding": 0.7, "sling_cloth": 0.7, "sling_inner": 0.7}
func _whitens(m: MeshInstance3D) -> void:
	for k in m.mesh.get_surface_count():
		var what := m.mesh.surface_get_material(k).resource_name; if not TAKES.has(what): continue
		var s := m.get_active_material(k) as ShaderMaterial; var hue: int = m.get_meta("hue", -1) if what == "sling_cloth" else -1; var key := ("s%s/%s/%d" % [what, s.get_instance_id(), hue]).md5_text()
		if not _own.has(key): var one: ShaderMaterial = s.duplicate(); _own[key] = one; _skins.append([one, TAKES[what]]); if hue >= 0: one.set_shader_parameter("colour", HUES[hue])
		m.set_surface_override_material(k, _own[key])


func _solids() -> void:
	var solid := func(from: Vector3, to: Vector3) -> void: MillSolid.box(self, (to - from).abs(), (from + to) * 0.5)
	var b := MillAft.BEDS; var p := MillAft.PLANT; var h := MillAft.HOLD; var from := b.position.x - 0.4; var to := p.end.x + 0.4
	solid.call(Vector3(from, -0.3, b.position.z - 0.3), Vector3(to, 0, b.end.z + 0.3)); solid.call(Vector3(from, b.end.y - 0.10, b.position.z - 0.3), Vector3(to, b.end.y + 0.3, b.end.z + 0.3))
	for s: float in [-1.0, 1.0]:
		var wall := MID + s * b.size.z * 0.5; solid.call(Vector3(from, 0, wall - s * 0.06), Vector3(to, 3.0, wall + s * 0.4)); solid.call(Vector3(b.position.x, 0.3, wall), Vector3(b.end.x, 2.4, wall - s * 0.24))
		for c: int in [1, 2]: var x := b.position.x + c * b.size.x / 3.0; solid.call(Vector3(x - 0.20, 0, wall), Vector3(x + 0.20, 2.4, wall - s * 2.02))
		for e: Array in [[from, from + 0.4, 0.62], [b.end.x, p.position.x, 0.62], [p.end.x, to, 0.51]]: solid.call(Vector3(e[0], 0, MID + s * e[2]), Vector3(e[1], 3.0, wall + s * 0.3))
		# The hold's walks, their rails, and her two sides.
		var side := MID + s * h.size.z * 0.5; solid.call(Vector3(h.position.x, -0.12, side - s * 0.02), Vector3(h.end.x, 0, side - s * 1.76)); solid.call(Vector3(h.position.x + 1.9, 0, side - s * 1.72), Vector3(h.end.x - 1.9, 1.08, side - s * 1.77)); solid.call(Vector3(h.position.x - 0.4, h.position.y - 0.4, side), Vector3(h.end.x + 0.4, h.end.y + 0.4, side + s * 0.4))
		solid.call(Vector3(h.position.x, -0.12, MID + s * 6.3), Vector3(h.position.x + 1.9, 0, MID)); solid.call(Vector3(h.end.x - 1.9, -0.12, MID + s * 6.3), Vector3(h.end.x, 0, MID))
	for e: Array in [[from, from + 0.4], [b.end.x, p.position.x], [p.end.x, to]]: solid.call(Vector3(e[0], 2.06, MID - 0.8), Vector3(e[1], 3.0, MID + 0.8))
	solid.call(Vector3(p.position.x + 2.3, 0.0, p.end.z), Vector3(p.end.x, 1.22, p.end.z - 0.34)); var wide := h.size.z * 0.5
	for x: float in [h.position.x + 1.86, h.end.x - 1.86]: solid.call(Vector3(x - 0.03, 0, MID - 6.3), Vector3(x + 0.03, 1.08, MID + 6.3))
	for y: float in [h.position.y, h.end.y]: solid.call(Vector3(h.position.x - 0.4, y, MID - wide), Vector3(h.end.x + 0.4, y + signf(y) * 0.4, MID + wide))
	solid.call(Vector3(h.end.x, h.position.y, MID - wide), Vector3(h.end.x + 0.4, h.end.y, MID + wide))
	for s: float in [-1.0, 1.0]: solid.call(Vector3(h.position.x - 0.4, h.position.y, MID + s * 3.0), Vector3(h.position.x, h.end.y, MID + s * wide))
	for y: Array in [[h.position.y, 0.0], [3.0, h.end.y]]: solid.call(Vector3(h.position.x - 0.4, y[0], MID - 3.0), Vector3(h.position.x, y[1], MID + 3.0))
	for k in MillAft.LEAVES: var t := _bank(k); MillSolid.box(self, Vector3(PLATES * GAP, PLATE.x, PLATE.y), t * Vector3(0, 0, 0.12 + PLATE.y * 0.5))


## The plant makes a little current of its own, and one lamp over it has burned on that ever since.
func _lit() -> void:
	var m := MeshInstance3D.new(); var x := BoxMesh.new(); x.size = Vector3(1.08, 0.008, 0.066); m.mesh = x; m.material_override = Hall.lamp("bulb"); m.position = STANDS + Vector3(2.2, 2.612, 0.20); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
	var l := OmniLight3D.new(); l.light_color = GLOW; l.light_energy = 1.7; l.omni_range = 9.0; l.omni_attenuation = 1.2; l.position = m.position + Vector3(0, -0.12, 0.25); l.shadow_blur = Hall.SOFT; l.light_specular = 0.0; l.shadow_enabled = room.game.settings.quality > 0; add_child(l)
	# It is a long tube, so its shadows are soft. But a light with a size is seen in a pane as a ball of fire: what shines in metal and glass comes from a second, of none.
	var sheen := OmniLight3D.new(); sheen.light_color = GLOW; sheen.light_energy = l.light_energy * 0.05; sheen.light_specular = 10.0; sheen.omni_range = 5.0; sheen.omni_attenuation = l.omni_attenuation; sheen.position = l.position; add_child(sheen)


	for n in BURNS.size():
		if not BURNS[n]: continue
		var at := Vector3(MillAft.HOLD.position.x + MillAft.BAY * (n / 2 + 0.5) + 1.6, MillAft.HOLD.end.y - 0.315, MID + (3.2 if n % 2 else -3.2)); var s := MeshInstance3D.new(); var z := BoxMesh.new(); z.size = Vector3(2.4, 0.02, 0.38); s.mesh = z; s.material_override = Hall.lamp("bulb").duplicate(); (s.material_override as StandardMaterial3D).emission = COLD_LIGHT; s.position = at; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(s)
		var d := SpotLight3D.new(); d.rotation.x = -PI * 0.5; d.position = at + Vector3(0, -0.1, 0); d.light_color = COLD_LIGHT; d.light_energy = 5.0; d.spot_range = 24.0; d.spot_angle = 68.0; d.spot_attenuation = 0.8; d.spot_angle_attenuation = 0.7; d.shadow_enabled = room.game.settings.quality > 0 and n in [0, 2, 5]; add_child(d)
		# What comes back off the white cloth under it: without that the crown of the hold is black, which no white room is.
		var back := OmniLight3D.new(); back.position = Vector3(at.x, BOUNCE.y, MID); back.light_color = COLD_LIGHT; back.light_energy = BOUNCE.x; back.omni_range = BOUNCE.z; back.omni_attenuation = 0.8; back.light_specular = 0.0; add_child(back); _roof.append([s, d, n / 2, back])


	for c: Light3D in [_beam, _thrown, _round]: c.top_level = true; c.light_specular = 0.0; c.light_volumetric_fog_energy = 0.0; c.visible = false; c.light_cull_mask = room.game.lamp.light_cull_mask; add_child(c)
	_beam.spot_range = BEAM.y; _beam.spot_attenuation = BEAM.z; _thrown.omni_range = THROWN.y; _thrown.omni_attenuation = 0.6; _round.omni_range = ROUND.y; _round.omni_attenuation = ROUND.z; _round.light_specular = ROUND.w
	for n in MillAft.LEAVES / 2:
		var o := OmniLight3D.new(); o.position = Vector3(MillAft.ALONG + MillAft.BAY * n, SUNNED.y, MID); o.light_color = SUNLIGHT; o.omni_range = SUNNED.z; o.omni_attenuation = 0.9; o.light_specular = 0.0; o.light_volumetric_fog_energy = 0.0; o.visible = false; add_child(o); _sunned.append(o)


## How much sun one bay of the hold has, 0 to 1, by how far its two leaves are open.
static func sun_in(leaves: Array, bay: int) -> float:
	var got := 0.0
	for k in [bay, bay + MillAft.LEAVES / 2]: got += float(leaves[k]) * (1.0 if MillAft.side(k) > 0.0 else SHADED) / (1.0 + SHADED)
	return got


## What the hold is seen by besides its own lamps: the droid's, a long way, and the sun, off its walls.
func _seen_by(dt: float) -> void:
	var game := room.game; var lamp := game.lamp; var within := MillAft.HOLD.grow(0.5).has_point(game.camera.global_position - MillKettle.AT)
	for n in _sunned.size(): var s := sun_in(game.sim.kettle.aft.leaves, n); _sunned[n].light_energy = SUNNED.x * s; _sunned[n].visible = within and s > 0.01
	_beam.visible = within and lamp.is_visible_in_tree(); _thrown.visible = _beam.visible; _round.visible = _beam.visible
	if not _beam.visible: return
	var strong := lamp.light_energy * game._held_down / maxf(game._turned_down, 0.01); _beam.global_transform = lamp.global_transform; _beam.spot_angle = lamp.spot_angle; _beam.spot_angle_attenuation = lamp.spot_angle_attenuation; _beam.light_color = lamp.light_color; _beam.light_energy = strong * BEAM.x
	var p := lamp.global_position; var way := -lamp.global_basis.z; _round.global_position = p - way * BEHIND; _round.light_color = lamp.light_color; _round.light_energy = strong * ROUND.x; var ask := PhysicsRayQueryParameters3D.create(p, p + way * BEAM.y, 1); ask.exclude = [game.body.get_rid()]; var hit := get_world_3d().direct_space_state.intersect_ray(ask)
	var far := p.distance_to(hit.position) if not hit.is_empty() else BEAM.y; _thrown_far = lerpf(_thrown_far, far, 1.0 - exp(-dt * 6.0)) if dt > 0.0 else far
	_thrown.global_position = p + way * minf(_thrown_far * FROM.x, FROM.y); _thrown.light_color = lamp.light_color; _thrown.light_energy = strong * THROWN.x * smoothstep(NEARLY.x, NEARLY.y, _thrown_far)


## They come on one after another down the hold, each with a stutter.
func _switched(dt: float, on: bool) -> void:
	_on = _on + dt if on else 0.0
	for l: Array in _roof:
		var t: float = _on - 0.35 - float(l[2]) * 0.45; var lit := on and (t > 0.55 or t > 0.0 and fmod(t, 0.16) < 0.07) or dt == 0.0 and on
		if (l[0] as Node3D).visible == lit: continue
		(l[0] as Node3D).visible = lit; (l[1] as Node3D).visible = lit; (l[3] as Node3D).visible = lit; if lit and t < 0.05 and dt > 0.0: room.game.air.at("breaker", (l[0] as Node3D).global_position, 0.6, 0.9, 40.0)


func show_as(dt: float) -> void:
	var k := room.game.sim.kettle; var a := k.aft; _switched(dt, a.gate > 0.15); _seen_by(dt)
	for n in 2: var to := PI if a.ways[n] else 0.0; _handles[n].rotation.z = move_toward(_handles[n].rotation.z, to, dt * 5.0) if dt > 0.0 else to
	for n in _rims.size():
		var v := a.gate if n == 0 else a.leaves[n - 1]; if v == _was[n]: continue
		_was[n] = v; _rims[n].rotation.z = -v * TURNS * TAU; var c := floori(v * TURNS * 3.0)
		if c != _clicked[n]: _clicked[n] = c; room.game.air.at("click", MillLock.grip(FIRST + n), 0.35, 0.5, 8.0)
		if n == 0: _door.position.z = MID + ASIDE * smoothstep(0.0, 1.0, v); continue
		unfold(n - 1, _leaves[n - 1][0], _leaves[n - 1][1], v)
	_grows(k)


func _grows(k: MillKettle) -> void:
	var beds := clampf(k.ice.faces[MillKettle.BEDS].thick() / 0.004, 0.0, 1.0); if absf(beds - _cased) > 0.004: _cased = beds; for s: Array in _skins: (s[0] as ShaderMaterial).set_shader_parameter("frost", beds * float(s[1]))
	if _slabs.visible: _ice.set_shader_parameter("torch", room._ice.get_shader_parameter("torch"))
	# By how much each leaf is open its plates have their share.
	var thick := k.ice.faces[MillKettle.PLATES].ice / (maxf(k.aft.open(), 0.001) * MillAft.PLATES * MillIce.DENSE) if k.aft.open() > 0.0 else 0.0; var key := thick + k.aft.open(); if absf(key - _thick) < 0.0005: return
	_thick = key; _slabs.visible = thick > 0.0008; if not _slabs.visible: return
	for n in MillAft.LEAVES:
		var on := _bank(n); var much := thick * k.aft.leaves[n]
		for j in PLATES: for s in 2:
			var way := 1.0 if s == 0 else -1.0; var at := on * Transform3D(Basis(Vector3.UP, 0.0 if s == 0 else PI), Vector3((j - (PLATES - 1) * 0.5) * GAP + way * 0.010, 0, 0.12 + 0.75)); _slabs.multimesh.set_instance_transform(n * PLATES * 2 + j * 2 + s, at * Transform3D(Basis.from_scale(Vector3(maxf(much, 0.0001), PLATE.x, PLATE.y)), Vector3.ZERO))
