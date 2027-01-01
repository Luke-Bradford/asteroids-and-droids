class_name MillRingLook
extends RefCounted
## Puts out what tools/blender/ring.py and ring_far.py drew of the Gate's ring: lengths as they are from near and from far, the walk, the yard, the
## outside of the weigh house, the star. It knows where everything goes and nothing of how it is played. Sizes are those of tools/blender/ring.py.

const BAY := 12.4
const PANEL := 6.0
const PANELS := 12
const RAIL := 4.7
## The roller's middle along a length, and how far its cloth reaches past that.
const ROLLER := -37.6
const ENDS := -37.4
const SIX := 6.0
## How far from its middle a wrist is, and how far each length is turned from the next.
const CORNER := 150.01
const HAND_GAP := Vector2(-38.2, -35.8); const HAND := -1.0; const HIGH := 1.0 # the opening in the handrail; how far out from the walk it stands and how high, as in tools/blender/ring.py
const HOUSE_WALLS := Vector3(7.3, -0.4, 8.3)
const CELL := Vector2(2.92, 5.03)
## The window's panes in its far side: from how high to how high.
const NAME_WIDE := 13.6
const NAME_HIGH := 4.7
const HOUSE_PANES := Vector2(5.46, 9.24)
const NO_LENGTH := -1.0
## Beyond this a wire of the yard has stones that are only lumps.
const LUMPS := 18.0
## So near a bay of the twelfth, or a wall of the house, is drawn as it is; past that as it is from far off.
const NEARBY := 34.0
## What throws no shadow that anybody could see: it falls on the dark, or is thinner than the shadow is sharp, or what lies behind throws the same.
const QUIET := ["Girth", "Post", "Cap", "Wrist", "Stone", "N1", "Girder", "Eye", "House", "Quilt", "Plate", "Tube", "Rack", "Spreader", "Bearer", "Leaf"]
const GIRDER := 7.5
const HALF_TURN := Basis(Vector3(-1, 0, 0), Vector3(0, -1, 0), Vector3(0, 0, 1))
const ABOUT := Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1))

static var _near: Fitted
static var _far := {}

var on: Node3D
var far_paint := ShaderMaterial.new()
## Seen from the ship and from no nearer: what stands in the yard is dots.
var specks := false
var _many := {}
var _rods: Array = []
## [where, the node of it near by, the node of it far off]
var _both: Array = []
var _under: Node3D
var _lump: ShaderMaterial


static func near() -> Fitted:
	if not _near: _near = Fitted.new("ring")
	return _near


static func far(piece: String) -> Mesh:
	if _far.is_empty():
		var root := (load("res://assets/models/ring/ring_far.glb") as PackedScene).instantiate(); for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false): _far[String(m.name)] = m.mesh
		root.free()
	return _far[piece]


## A skin for what is made in the game and not modelled: its UV2 are metres, and nothing is written about its corners.
static func plain(what: String) -> ShaderMaterial:
	var m := near().of(what, "walk", 1.0).duplicate() as ShaderMaterial; var i := Image.create_empty(4, 4, false, Image.FORMAT_RGB8); i.fill(Color(0.0, 0.12, 1.0)); m.set_shader_parameter("marks", ImageTexture.create_from_image(i)); m.set_shader_parameter("across", 1.0); return m


func _init(node: Node3D) -> void: on = node; far_paint.shader = load("res://kit/ring_far.gdshader")


func put(piece: String, at: Transform3D, under: Node3D = null) -> MeshInstance3D:
	var m := near().put(piece); m.transform = at; m.set_instance_shader_parameter("which", float(absi(hash(at.origin)) % 97)); if QUIET.any(func(q: String) -> bool: return piece.begins_with(q)): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(under if under else _under if _under else on).add_child(m); return m


## Two of the same place, one for near by and one for far off. What is put out after this belongs to the near one, until `_under` is let go of.
func _pair(at: Vector3) -> void: var n := Node3D.new(); var f := Node3D.new(); on.add_child(n); on.add_child(f); f.visible = false; _both.append([at, n, f]); _under = n
func _afar(piece: String, at: Transform3D, paint: Material = null) -> void:
	var m := MeshInstance3D.new(); m.mesh = far(piece); m.transform = at; m.material_override = paint if paint else far_paint; m.layers = FAR_LAYER; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (_both[-1][2] as Node3D).add_child(m)


## Which of the two it is just now, for an eye at `eye`, told from the house.
func parted(eye: Vector3) -> void:
	for q: Array in _both:
		var close := eye.distance_to(q[0]) < NEARBY + (1.5 if q[1].visible else 0.0); if close != q[1].visible: q[1].visible = close; q[2].visible = not close


## The far paint for one thing by itself, that is on no length.
func lump() -> ShaderMaterial:
	if not _lump: _lump = far_paint.duplicate(); _lump.set_shader_parameter("alone", true)
	return _lump


## A far piece, one of many: they are gathered, and put out all together by `spread`.
func _add(piece: String, at: Transform3D, tone := 0.5, length := NO_LENGTH) -> void:
	if not _many.has(piece): _many[piece] = []
	_many[piece].append([at, Color(tone, length, 0, 0)])


func spread() -> void:
	for piece: String in _many: _multi(far(piece), _many[piece], far_paint)
	_many.clear(); if _rods.is_empty(): return
	var m := _multi(_tube(), _rods, _wire_paint(0.030)); m.extra_cull_margin = 0.5; _rods.clear()


func _multi(mesh: Mesh, all: Array, paint: Material = null) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh; mm.instance_count = all.size(); for k in all.size(): mm.set_instance_transform(k, all[k][0]); mm.set_instance_custom_data(k, all[k][1])
	var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; if paint: m.material_override = paint; m.layers = FAR_LAYER; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	on.add_child(m); return m


# --- lengths ------------------------------------------------------------------------------------------------

static func _x(x: float, y := 0.0, z := 0.0) -> Transform3D: return Transform3D(Basis.IDENTITY, Vector3(x, y, z))
static func bay(i: int) -> float: return (i - 2.5) * BAY
static func panel(j: int) -> float: return 0.5 - MillRing.LONG * 0.5 + (j + 0.5) * PANEL


## Two lengths that are not as the rest. On one, two breadths are sewn in back to front, by somebody tired: foil to the sun, and it keeps it off as well as
## the cloth does. On the other four were burnt through, and what was put in is canvas, brown, off some ship. Which breadth of which length, and what it is.
const FOIL := -1.0
const CANVAS := 2.0
const ODD := {3: {4: FOIL, 5: FOIL}, 8: {6: CANVAS, 7: CANVAS, 8: CANVAS, 9: CANVAS}}


## The bays of one length that are seen from far off, `from` one up `to` another, with their blinds; and its ends where they are among them.
func far_bays(k: int, from := 0, to := 6) -> void:
	var l := MillRing.length(k); var luck := RandomNumberGenerator.new(); luck.seed = 700 + k; var n := float(k)
	for i in range(from, to):
		_add("FarBay", l * (_x(bay(i)) if i > 2 else _x(bay(i)) * Transform3D(ABOUT, Vector3.ZERO)), 0.5, n); var g := absi(2 * i - 5) >> 1; _add("FarGirth%d" % g, l * (Transform3D.IDENTITY if i > 2 else Transform3D(HALF_TURN, Vector3.ZERO)), 0.5, n)
	if from <= 2 and to > 3: _add("FarMid", l, 0.5, n)
	if to == 6: _add("FarEnd", l, 0.5, n)
	if from == 0: _add("FarEnd", l * Transform3D(HALF_TURN, Vector3.ZERO), 0.5, n); _add("FarRoller", l * _x(ROLLER, MillRing.OFF), 0.5, n)
	if k == 0: return
	for j in PANELS: var x := panel(j); var tone := luck.randf_range(0.25, 0.6) if luck.randf() < 0.88 else 0.95; tone = (ODD[k] as Dictionary).get(j, tone) if ODD.has(k) else tone; if x > bay(from) - BAY * 0.5 and x < bay(to - 1) + BAY * 0.5: _add("FarBlind", l * _x(x, 0.0), tone, n)
	if to == 6: _add("FarBar", _bar_on(k), 0.5, n)


## A blind's bar and its plate on a length whose blind is out. It is drawn as it stands on the twelfth, and turned from there.
static func _bar_on(k: int) -> Transform3D: return MillRing.length(k) * MillRing.length(0).affine_inverse() * Transform3D(Basis.IDENTITY, MillRing.plate_at(MillRing.LONG))


## The bays one can stand beside. Which of its sixths have a hatch, or a panel gone, goes by the length and the bay.
func near_bays(k: int, from := 0, to := 6) -> void:
	var l := MillRing.length(k); var luck := RandomNumberGenerator.new(); luck.seed = 300 + k
	for i in range(from, to):
		var at := l * _x(bay(i)); _pair(at.origin); put("Bay", at); _afar("FarBay", at * (Transform3D.IDENTITY if i > 2 else Transform3D(ABOUT, Vector3.ZERO)))
		for q in 6:
			var kind := "TubePlain"; var roll := luck.randf(); if roll < 0.10: kind = "TubeHatch"
			elif roll < 0.20: kind = "TubeNew"
			if k == 0 and (i * 10 + q) in [15, 30]: kind = "TubeGone"
			elif k == 0 and (i * 10 + q) in [5, 40]: kind = "TubeHatch"
			put(kind, at * Transform3D(Basis(Vector3.RIGHT, q * TAU / 6.0) * (ABOUT if luck.randf() < 0.5 else Basis.IDENTITY), Vector3.ZERO))
		for s: float in [-1.0, 1.0]: put("Rail", at * Transform3D(Basis.IDENTITY if s < 0.0 else ABOUT, Vector3(0, MillRing.OFF, s * RAIL)))
		var g := absi(2 * i - 5) >> 1; var half := l * (Transform3D.IDENTITY if i > 2 else Transform3D(HALF_TURN, Vector3.ZERO)); put("Girth%d" % g, half); _afar("FarGirth%d" % g, half)
		# The hoop at its outer end goes with it, but for the one where the far bays begin, which is theirs.
		var h := i + 1 if i > 2 else i; if (h == from and from > 0) or (h == to and to < 6): continue
		_hoop(l, h); if h == 0 or h == 6: var end := l * Transform3D(HALF_TURN if h == 0 else Basis.IDENTITY, Vector3.ZERO); put("Cap", end); put("Girth3", end); _afar("FarEnd", end)
	if from <= 2 and to > 3: _pair(l.origin); _hoop(l, 3); _afar("FarMid", l)
	_under = null
	if k == 0: return
	var some := RandomNumberGenerator.new(); some.seed = 700 + k
	for j in PANELS:
		var x := panel(j); var new := some.randf() >= 0.88; if x > bay(from) - BAY * 0.5 and x < bay(to - 1) + BAY * 0.5: breadth(l * _x(x), "ClothA" if j % 3 == 0 else "ClothB" if j % 3 == 1 else "ClothC", new, on)
	if from == 0: put("Roller", l * _x(ROLLER, MillRing.OFF)); var r := put("Roll", l * _x(ROLLER, MillRing.OFF)); r.scale = Vector3(0.36, 0.36, 1.0)
	if to == 6: put("Bar", _bar_on(k))


func _hoop(l: Transform3D, h: int) -> void: var x := (h - 3) * BAY; put("Hoop", l * _x(x)); put("Outrigger", l * _x(x)); put("Post%d" % absi(h - 3), l * Transform3D(Basis.IDENTITY if h > 2 else HALF_TURN, Vector3(x, 0, 0)))


## One breadth of blind with the tube at its far edge.
func breadth(at: Transform3D, kind: String, new: bool, parent: Node3D) -> Array[MeshInstance3D]:
	var m := put(kind, at, parent); if new: _swap(m, "ring_cloth", "ring_cloth2")
	return [m, put("Spreader", at * _x(PANEL * 0.5), parent)]


func _swap(m: MeshInstance3D, was: String, now: String) -> void:
	for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name == was: m.set_surface_override_material(k, near().of(now, "cloth", near()._on["ClothA"][1]))


## The corner between a length and the one after it.
static func joint(k: int) -> Vector3: var a := TAU * (k + 0.5) / MillRing.MANY; return MillRing.MIDDLE + (MillRing.FOOT * cos(a) + Vector3.RIGHT * sin(a)) * CORNER
func wrist(k: int) -> void:
	var a := TAU * (k + 0.5) / MillRing.MANY; var runs := Vector3.RIGHT * cos(a) - MillRing.FOOT * sin(a); put("Wrist", Transform3D(Basis(runs, MillRing.FACES, runs.cross(MillRing.FACES)), joint(k)))


# --- the walk -----------------------------------------------------------------------------------------------

func walk() -> void:
	var y := MillRing.WALK_Y; var z := MillRing.WALK_Z; var along := Basis(Vector3.UP, PI * 0.5)
	for k in 14: put("Walk", Transform3D(along, Vector3(-39.0 + SIX * k, y, z)))
	for h in 7: put("Bearer", Transform3D(Basis.IDENTITY, Vector3((h - 3) * BAY, y, z)))
	var short := (HAND_GAP.x + 42.0) / SIX; put("Hand", Transform3D(Basis.from_scale(Vector3(short, 1, 1)), Vector3(-42.0 + SIX * short * 0.5, y, z))); var many := 13; var each := (42.0 - HAND_GAP.y) / many
	for k in many: put("Hand", Transform3D(Basis.from_scale(Vector3(each / SIX, 1, 1)), Vector3(HAND_GAP.y + each * (k + 0.5), y, z)))
	for x: float in [HAND_GAP.x, HAND_GAP.y]: _ends(Vector3(x, y, z + HAND))
	put("Gate11", Transform3D(Basis.IDENTITY, Vector3(-41.6, y, z))); put("Gate1", Transform3D(Basis.IDENTITY, Vector3(41.6, y, z))); put("Tally", Transform3D(Basis.IDENTITY, Vector3(-40.25, y, z + 1.02)))
	var c := MillRing.CLAMP; put("Jaw", Transform3D(Basis.IDENTITY, Vector3(c.x, y, c.z))); put("Jaw", Transform3D(Basis(Vector3.LEFT, Vector3.UP, Vector3.FORWARD) * Basis.from_scale(Vector3(1, 1, -1)), Vector3(-c.x, y, c.z)))
	put("Seat", Transform3D(Basis.IDENTITY, MillRing.post(1).origin - MillGate.AT)); var w: Vector3 = MillGate.WIRE[1]; var back: Vector3 = MillGate.WIRE[0] - w; put("WirePost", Transform3D(Basis(Vector3.UP, atan2(-back.z, back.x)), Vector3(w.x, y, w.z)))
	for i in 6: put("Rack", MillRing.length(0) * Transform3D(Basis.IDENTITY, Vector3(bay(i), MillRing.OFF, -RAIL - 0.152)))

## Where the handrail leaves off for the bar it ends on a post, and the cord under it is tied round that.
func _ends(foot: Vector3) -> void:
	for a: Array in [[-0.12, HIGH + 0.032, 0.031, "ring_frame"], [0.485, 0.555, 0.052, "ring_twine"]]:
		var c := CylinderMesh.new(); c.top_radius = a[2]; c.bottom_radius = a[2]; c.height = a[1] - a[0]; c.radial_segments = 10; c.rings = 1; var m := MeshInstance3D.new(); m.mesh = c; m.position = foot + Vector3.UP * (a[0] + a[1]) * 0.5; m.material_override = plain(a[3]); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


# --- the yard -----------------------------------------------------------------------------------------------

## A wire, thin as it is and never thinner than a dot.
func wire(a: Vector3, b: Vector3, thick: float) -> void:
	var m := MeshInstance3D.new(); m.mesh = _tube(); m.transform = _along(a, b); m.material_override = _wire_paint(thick); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 0.5; on.add_child(m)
static func _tube() -> Mesh: var c := CylinderMesh.new(); c.top_radius = 1.0; c.bottom_radius = 1.0; c.height = 1.0; c.radial_segments = 6; c.rings = 1; c.cap_top = false; c.cap_bottom = false; return c
static func _wire_paint(thick: float) -> ShaderMaterial: var p := ShaderMaterial.new(); p.shader = load("res://kit/ring_wire.gdshader"); p.set_shader_parameter("thick", thick); return p


## Where the ship lies, as the place has it.
static var SHIP_LIES := MillGate.LIE.inverse() * (MillYards.SHIP - MillGate.PLACE)


## The five shapes a stone comes in, as tools/blender/ring.py has them (FORMS).
const FORMS := ["A", "B", "C", "D", "E"]


## One wire of stones. `all`: where each is, along x as it is threaded. No two beside one another are alike: which shape, how large within what it is to
## whoever runs into it, and how pale.
func strung(all: Array[Transform3D], close: bool) -> void:
	# A row that the ship looks along is one heap of dots, and says nothing of a wire.
	if specks and all.size() > 1 and absf((all[-1].origin - all[0].origin).normalized().dot((all[0].origin - SHIP_LIES).normalized())) > 0.985: return
	var luck := RandomNumberGenerator.new(); luck.seed = hash(all[0].origin.snappedf(0.01)) if all else 0; var form := 0
	for k in all.size():
		if specks: _add("SpeckStone", all[k]); continue
		form = (form + luck.randi_range(1, FORMS.size() - 1)) % FORMS.size(); var is_: String = FORMS[form]; var at := all[k].scaled_local(Vector3(luck.randf_range(0.9, 1.1), luck.randf_range(0.8, 1.15), luck.randf_range(0.8, 1.15)) * lerpf(0.68, 1.16, pow(luck.randf(), 1.2)))
		if not close: _add("FarStone" + is_, at, luck.randf())
		else:
			var m := put("Stone" + is_, at); m.visibility_range_end = LUMPS; var f := MeshInstance3D.new(); f.mesh = far("Lump" + is_); f.transform = at; f.material_override = lump(); f.layers = FAR_LAYER; f.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.visibility_range_begin = LUMPS; on.add_child(f)


## A frame of light girder that the wires are stretched on: one across at every row of them, and three that hold those together. `at`: its middle, its x
## and y the ways the rows lie. `held`: what its corners are stayed to, as (x, y) goes from (-1, -1), or it would go where the wires pull it.
func loom(at: Transform3D, rows: Vector2i, apart: Vector2, held: Dictionary) -> void:
	if specks: return # from the ship a frame of girder is thinner than a dot, and a line that is there now and then is worse than none
	var half := Vector2(rows.x - 1, rows.y - 1) * apart * 0.5
	for j in rows.y: var y := j * apart.y - half.y; truss(at * Vector3(-half.x, y, 0), at * Vector3(half.x, y, 0))
	for x: float in [-half.x, 0.0, half.x]: truss(at * Vector3(x, -half.y, 0), at * Vector3(x, half.y, 0))
	for c: Vector2 in held: _rod(at * Vector3(c.x * half.x, c.y * half.y, 0), held[c])


## Girders from one place to another, end to end.
func truss(a: Vector3, b: Vector3) -> void: var many := maxi(1, roundi(a.distance_to(b) / GIRDER)); _girders(Transform3D(Basis.looking_at((b - a).cross(Vector3(0.3, 0.2, 1.0))), a), a, b, many, many, Vector3.INF)


## So `many` girders from `a` to `b`, or the first `upto` of them.
func _girders(at: Transform3D, a: Vector3, b: Vector3, many: int, upto: int, near_to: Vector3) -> void:
	var x := (b - a).normalized(); var turned := Basis(x, at.basis.z.cross(x), at.basis.z)
	for k in upto:
		var w := Transform3D(turned.scaled_local(Vector3(a.distance_to(b) / GIRDER / many, 1, 1)), a.lerp(b, (k + 0.5) / many))
		if w.origin.distance_to(near_to) < 26.0: put("Girder", w)
		else: _rods_of(w)


## A girder further off: its three long ones and one that goes to and fro, each never thinner than a dot, or it would come to pieces in the eye.
func _rods_of(w: Transform3D) -> void:
	var c := range(3).map(func(k: int) -> Vector3: var a := deg_to_rad(90.0 + 120.0 * k); return Vector3(0, cos(a), sin(a)) * 0.34)
	for p: Vector3 in c: _rod(w * (p + Vector3.LEFT * GIRDER * 0.5), w * (p + Vector3.RIGHT * GIRDER * 0.5))
	for k in 4: _rod(w * (c[k % 3] + Vector3.RIGHT * GIRDER * (k / 4.0 - 0.5)), w * (c[(k + 1) % 3] + Vector3.RIGHT * GIRDER * ((k + 1) / 4.0 - 0.5)))


func _rod(a: Vector3, b: Vector3) -> void: _rods.append([_along(a, b), Color()])
static func _along(a: Vector3, b: Vector3) -> Transform3D: var d := b - a; return Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())) * Basis.from_scale(Vector3(1, d.length(), 1)), (a + b) * 0.5)


## What gets away ends here, or did: a net hung slack across the end of the yard, with a few stones that nobody has come for.
func net(corners: Array[Vector3]) -> void:
	if specks: return # it lets the dark through, and from the ship is a grey pane
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var many := Vector2i(16, 12); var a := corners[0]; var u := corners[1] - a; var v := corners[3] - a; var out := u.cross(v).normalized(); var spot := func(x: float, y: float) -> Vector3: return a.lerp(corners[1], x).lerp(corners[3].lerp(corners[2], x), y) + out * (2.6 * pow(sin(PI * x) * sin(PI * y), 0.7) + 0.35 * sin(x * 11.0 + 2.0) * sin(y * 8.0) * sin(PI * x) * sin(PI * y))
	for j in many.y + 1: for i in many.x + 1: var x := float(i) / many.x; var y := float(j) / many.y; s.set_uv(Vector2(x * u.length(), y * v.length())); s.add_vertex(spot.call(x, y))
	for j in many.y: for i in many.x: var k := j * (many.x + 1) + i; for q: int in [k, k + 1, k + many.x + 2, k, k + many.x + 2, k + many.x + 1]: s.add_index(q)
	s.generate_normals(); var m := MeshInstance3D.new(); m.mesh = s.commit(); var p := ShaderMaterial.new(); p.shader = load("res://kit/ring_net.gdshader"); m.material_override = p; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(m)
	wire(corners[1], corners[2], 0.012); for q: Vector2i in [Vector2i(3, 0), Vector2i(3, 2), Vector2i(0, 1)]: truss(corners[q.x], corners[q.y]) # it hangs on two booms, and those on a post that stands on the ring
	var luck := RandomNumberGenerator.new(); luck.seed = 12; for k in 6: var x := luck.randf_range(0.3, 0.7); var y := luck.randf_range(0.25, 0.6); var wide := luck.randf_range(0.3, 0.55); put(["StoneA", "StoneD", "StoneB"][k % 3], Transform3D(Basis.from_euler(Vector3(luck.randf(), luck.randf(), luck.randf()) * TAU).scaled_local(Vector3.ONE * wide), (spot.call(x, y) as Vector3) - out * wide * 0.45))


# --- the weigh house from outside --------------------------------------------------------------------------

## What the bays of each side are, from its left as one stands before it, a row at a time from the foot. Nothing where something else is, or where one of
## those that go over two bays (TWO_WIDE) has begun to the left of it.
const WALLS := {
	"front": [["QuiltA", "", "", "Pipes", "QuiltTwin"], ["Plate", "QuiltC", "Plate", "SlackQuilt", ""], ["QuiltTwin", "QuiltA", "QuiltWide", "", "QuiltA"]],
	"back": [["QuiltPatched", "", "Pipes", "QuiltTwin", "QuiltA"], ["", "", "", "", ""], ["QuiltA", "QuiltB", "QuiltWide", "", "QuiltTwin"]],
	"left": [["Pipes", "Pipes", "QuiltPatched", "", "Plate"], ["QuiltWide", "", "Plate", "QuiltA", "QuiltTwin"], ["QuiltA", "QuiltWide", "", "QuiltB", "Plate"]],
	"right": [["QuiltC", "Plate", "Pipes", "Pipes", "QuiltA"], ["QuiltWide", "", "QuiltA", "Plate", "QuiltTwin"], ["Plate", "QuiltPatched", "", "QuiltA", "QuiltA"]]}
const TWO_WIDE := ["SlackQuilt", "QuiltWide", "QuiltPatched"]
const PIPES_IN := [[PI, 1.46, -1], [PI, 4.38, 1], [-PI * 0.5, -1.66, 1], [PI * 0.5, -1.66, -1], [PI * 0.5, 4.98, 1], [0.0, -1.46, -1], [0.0, 1.46, 1]]
## Its frame, which is all outside it (tools/blender/ring_guard.py): from under the floor to over the roof, how far it stands out, and the beams between.
const POST := {"foot": -1.90, "head": 15.06, "out": 0.50, "in": 0.12}
const EDGE := {"high": 0.50, "long": 14.36, "under": -1.86}
const GRATED := Vector3(1.8667, 0.0, 3.0) ## a panel of the porch, and how near its bars are told apart
const BARS_SEEN := 5.0
## The lamp on the post by the wire: where its glass is, and what it is turned to (LAMP in ring_guard.py).
const PORCH_LAMP: Array[Vector3] = [Vector3(-8.62, 4.05, -8.30), Vector3(-8.45, 0.0, -4.2)]


func house() -> void:
	var w := HOUSE_WALLS; _pair(MillGate.HOUSE.get_center()); _afar("FarHouse", Transform3D.IDENTITY, lump())
	for q: Array in [["front", Transform3D(Basis(Vector3.UP, PI), Vector3(0, w.y, -w.z)), w.x], ["back", Transform3D(Basis.IDENTITY, Vector3(0, w.y, w.z)), w.x], ["left", Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(-w.x, w.y, 0)), w.z], ["right", Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(w.x, w.y, 0)), w.z]]:
		var wide: float = q[2] * 2.0 / 5.0; for j in 3: for i in 5: var piece: String = WALLS[q[0]][j][i]; if piece != "": put(piece, (q[1] as Transform3D) * Transform3D(Basis.from_scale(Vector3(wide / CELL.x, 1, 1)), Vector3((i - (1.5 if piece in TWO_WIDE else 2.0)) * wide, j * CELL.y, 0.004)))
	for k in 4:
		var turn := Basis(Vector3.UP, k * PI * 0.5); put("GuardPost", Transform3D(turn, (turn * Vector3(1, 0, 1)).sign() * Vector3(w.x, 0, w.z)))
		var side := Transform3D(turn, turn.z.abs() * Vector3(w.x, 0, w.z) * turn.z.sign()); var long := (w.z if k % 2 else w.x) * 2.0 - POST.in * 2.0; var fits := Basis.from_scale(Vector3(long / EDGE.long, 1, 1))
		put("GuardEdge", side * Transform3D(fits, Vector3(0, POST.head - EDGE.high, 0))); put("GuardEdgeMended" if k == 2 else "GuardEdge", side * Transform3D(fits, Vector3(0, EDGE.under, 0)))
		if k > 0: put("GuardGirt", side * Transform3D(fits, Vector3(0, w.y + CELL.y * 2.0, 0)))
		if k % 2: put("GuardGirt", side * Transform3D(fits, Vector3(0, w.y + CELL.y, 0)))
	for i in 5: for j in 3: put(["QuiltA", "QuiltTwin", "Plate", "QuiltA"][(i * 2 + j) % 4], Transform3D(Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(1, 16.6 / 3.0 / CELL.y, 1)), Vector3((i - 2) * CELL.x, 14.72, 8.3 - j * 16.6 / 3.0)))
	for piece: String in ["HouseDoor", "HouseWindow", "HouseKeel", "GasBottles", "GuardHangers", "GuardShutter", "GuardPorch", "GuardRoof", "GuardPlates"]: put(piece, Transform3D.IDENTITY)
	_grating(); _porch_lamp()
	# Where the pipes along its walls go in: [how the wall lies, where along it, which way the run was going].
	for q: Array in PIPES_IN: var turn := Basis(Vector3.UP, q[0]); put("PipesInA" if q[2] > 0 else "PipesInB", Transform3D(turn, turn.z * (w.z if absf(turn.z.z) > 0.5 else w.x) + turn.x * q[1] + Vector3.UP * w.y))
	# The stones by the door are those that lie on the bench inside, one on the other on their bar as weights are on a stand, and none laid square.
	var set_ := MillSleeves.fitted(); var stone: String = MillGate.STONES.keys()[-1]; var high := MillGate.cut(stone).size.y + 0.012
	for k in 3: var m := set_.put(stone); m.transform = Transform3D(Basis(Vector3.UP, [0.16, PI - 0.22, 0.05][k]), MillGate.HOOK + Vector3(-0.27, -1.04 + high * (k + 0.5), 0)); (_under if _under else on).add_child(m)
	for t in beam(): put("Girder", t); _afar("FarGirder", t, lump())
	for s: float in [-1.0, 1.0]: put("Head", Transform3D(Basis.IDENTITY if s > 0.0 else Basis(Vector3.UP, PI), Vector3(BEAM.from if s < 0.0 else BEAM.from + BEAM.many * GIRDER, BEAM.at.x, BEAM.at.y)))
	for k in 3: put("Bush", Transform3D(Basis.IDENTITY, MillGate.HOOK + Vector3(-0.27, -1.04 + high * (k + 1.0) - 0.010, 0)))
	_shine_back(); _under = null; _shades(); stayed()


## What the sun lights over against the house (the planet's face, the ship's side, the porch's own floor) lights its dark side: a fourteenth of the sun and
## no more, from below and before it, and nothing but the house takes it. The far one has the same in kit/ring_far.gdshader.
const BACK_LIGHT := 1 << 8
const BACK_FROM := Vector3(-0.72, -0.35, -0.60)
func _shine_back() -> void:
	for m: Node in _under.find_children("*", "GeometryInstance3D", true, false): (m as GeometryInstance3D).layers |= BACK_LIGHT
	var l := DirectionalLight3D.new(); l.basis = Basis.looking_at(-BACK_FROM.normalized()); l.light_color = Color(1.0, 0.95, 0.88); l.light_energy = Hall.SUNLIGHT / 14.0; l.light_specular = 0.35; l.shadow_enabled = false; l.light_cull_mask = BACK_LIGHT; l.light_volumetric_fog_energy = 0.0; l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; _under.add_child(l)


func _porch_lamp() -> void:
	var way := (PORCH_LAMP[1] - PORCH_LAMP[0]).normalized(); var l := SpotLight3D.new(); l.light_color = Color(1.0, 0.84, 0.62); l.light_energy = 5.0; l.shadow_blur = Hall.SOFT; l.spot_range = 13.0; l.spot_angle = 68.0; l.spot_attenuation = 1.1; l.shadow_enabled = true; l.transform = Transform3D(Basis.looking_at(way, Vector3.RIGHT), PORCH_LAMP[0]); _under.add_child(l)
	var glass := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.19, 0.155); glass.mesh = q; var p := StandardMaterial3D.new(); p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; p.albedo_color = Color(1.0, 0.88, 0.70); p.emission_enabled = true; p.emission = Color(1.0, 0.86, 0.66); p.emission_energy_multiplier = 3.0; glass.material_override = p; glass.transform = Transform3D(Basis.looking_at(-way, Vector3.RIGHT), PORCH_LAMP[0] - way * 0.008); glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _under.add_child(glass)


## The porch's floor, a panel at a time: its bars for whoever is near it, and a sheet that is reckoned to look the same from further off.
func _grating() -> void:
	var sheet := ShaderMaterial.new(); sheet.shader = load("res://kit/ring_grating.gdshader"); sheet.set_shader_parameter("grime", Hall._dirt()); var all: Array[Transform3D] = []
	for k in 6: all.append(_x(-9.6 + GRATED.x * (k + 0.5), 0.0, -9.885))
	for k in 3: all.append(Transform3D(Basis.from_scale(Vector3(2.195 / GRATED.x, 1, 3.458 / GRATED.z)), Vector3(-8.4875, 0, -8.39 + 3.458 * (k + 0.5))))
	for t in all:
		var bars := put("GuardBars", t); bars.visibility_range_end = BARS_SEEN; bars.visibility_range_end_margin = 0.2; bars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var one := put("GuardSheet", t); one.visibility_range_begin = BARS_SEEN; one.visibility_range_begin_margin = 0.2; one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; one.set_surface_override_material(0, sheet)


## The beam it hangs from, longer to the one side than to the other, and the stays from its ends to the ring's joints: nothing else keeps a house in
## its place out here. Where they are, for both the near and the far one.
## How thick a girder comes to from the ship, rods and gaps together, metres from its middle.
const FROM_AFAR := 0.15
const ROOF := 14.76
const SHOES: Array[float] = [-7.52, 7.52] ## where the beam lies on the house's own frame
const STAY := 0.07
const BEAM := {"from": -16.5, "many": 6, "at": Vector2(15.6, 5.5), "thick": 2.4}
static func beam() -> Array[Transform3D]:
	var all: Array[Transform3D] = []; for k: int in BEAM.many: all.append(Transform3D(Basis.from_scale(Vector3(1, BEAM.thick, BEAM.thick)), Vector3(BEAM.from + (k + 0.5) * GIRDER, BEAM.at.x, BEAM.at.y)))
	return all


## Its stays, and what is painted on it, as high as a floor of it, for ships.
func stayed() -> void:
	for k: Array in [[BEAM.from + 0.2, 9], [BEAM.from + BEAM.many * GIRDER - 0.2, 2]]: wire(Vector3(k[0], BEAM.at.x, BEAM.at.y), joint(k[1]), STAY)
	if specks: # the two long ones of it: what goes between them is finer than a dot
		var from := Vector3(BEAM.from, BEAM.at.x, BEAM.at.y); var deep := Vector3(0, 0.34 * BEAM.thick, 0); var along := Vector3(GIRDER * BEAM.many, 0, 0)
		for s: float in [-1.0, 1.0]: wire(from + deep * s, from + along + deep * s, FROM_AFAR * 2.0)
		for k in BEAM.many * 2: wire(from + along * (k / (BEAM.many * 2.0)) + deep * (1.0 if k % 2 else -1.0), from + along * ((k + 1) / (BEAM.many * 2.0)) - deep * (1.0 if k % 2 else -1.0), FROM_AFAR)
	var d := Decal.new(); d.texture_albedo = load("res://assets/marks/weigh.png"); d.size = Vector3(NAME_WIDE, 1.4, NAME_HIGH); d.albedo_mix = 0.85; d.upper_fade = 0.02; d.lower_fade = 0.02
	d.transform = Transform3D(Basis(Vector3.LEFT, Vector3.FORWARD, Vector3.DOWN), Vector3(0, HOUSE_WALLS.y + CELL.y * 2.5, -HOUSE_WALLS.z)); on.add_child(d)


## What is hung on the house is put away for whoever stands on the walk, and is too fine to draw twice: so plain slabs in its place throw its shadow down on the walk.
func _shades() -> void:
	var w := HOUSE_WALLS; var tall := CELL.y * 3.0; var mid := w.y + tall * 0.5; for q: Array in [[Vector3(w.x * 2.0, HOUSE_PANES.x - w.y, 0.04), Vector3(0, (w.y + HOUSE_PANES.x) * 0.5, w.z)], [Vector3(w.x * 2.0, w.y + tall - HOUSE_PANES.y, 0.04), Vector3(0, (w.y + tall + HOUSE_PANES.y) * 0.5, w.z)], [Vector3(0.04, tall, w.z * 2.0), Vector3(-w.x, mid, 0)], [Vector3(0.04, tall, w.z * 2.0), Vector3(w.x, mid, 0)], [Vector3(w.x * 2.0, 0.04, w.z * 2.0), Vector3(0, w.y + tall, 0)], [Vector3(w.x * 2.0, 0.04, w.z * 2.0), Vector3(0, w.y - 0.1, 0)], [Vector3(w.x * 2.0, CELL.y * 2.0, 0.04), Vector3(0, w.y + CELL.y * 2.0, -w.z)]]:
		var b := BoxMesh.new(); b.size = q[0]; var m := MeshInstance3D.new(); m.mesh = b; m.position = q[1]; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.layers = 1 | SHADES; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


# --- the star ----------------------------------------------------------------------------------------------

## How wide the hole is, metres from its middle, shut and open; and how far about it anything is bent.
const FIST := 0.06
const OPEN := 28.0
## With the strap off it is as wide as a head, before anything is fed to it.
const HEAD := 0.15
const SPREADS := 1.6
const AROUND := Vector2(22.0, 104.0)
## Their sun shines out through it. A round mouth sends what goes in at one side out to every side: four tenths of our own sun at the
## ring, and more than our sun beside the boat. A stretch: it should fall off with the square of the way, and the boat would then be burnt white.
const SHINES := 260.0
const THEIR_SUN := Color(0.86, 1.0, 0.92)
const REACHES := 270.0
## What is far off is lit by its own sums and not by that lamp.
const FAR_LAYER := 1 << 15
## What throws a shadow in the light out of the way: the house, so that it shines in by the window and not through the walls. The rest lets it by.
const SHADES := 1 << 18
## From where that other sky was drawn: between the weigh house's window and the ship's deck, which see it from nearly the same side.
const DRAWN_FROM := Vector3(-3, -40, -300)


## How wide it is, metres from its middle, so far open.
static func mouth(open: float) -> float: return lerpf(FIST, OPEN, pow(clampf(open, 0.0, 1.0), SPREADS))
## How far open it looks: as far as the rules have it, and no less than the strap lets it. `freed`: 0 held, 1 let go of.
static func looks(open: float, freed: float) -> float: return maxf(open, pow((HEAD - FIST) / (OPEN - FIST) * smoothstep(0.0, 1.0, freed), 1.0 / SPREADS))
static func shines(open: float) -> Vector3: return Vector3(THEIR_SUN.r, THEIR_SUN.g, THEIR_SUN.b) * SHINES * pow(mouth(open) / OPEN, 2.0)


static func star_made(shaded := false) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.name = "Star"; m.mesh = QuadMesh.new(); m.position = MillRing.MIDDLE; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; var p := ShaderMaterial.new(); p.shader = load("res://kit/ring_star.gdshader"); p.render_priority = -1; m.material_override = p
	var lamp := OmniLight3D.new(); lamp.name = "Shines"; lamp.light_color = THEIR_SUN; lamp.omni_range = REACHES; lamp.omni_attenuation = 1.0; lamp.shadow_enabled = shaded; lamp.shadow_caster_mask = SHADES; lamp.light_cull_mask = 0xFFFFFFFF & ~FAR_LAYER; lamp.light_specular = 0.6; m.add_child(lamp); star_opened(m, 0.0); return m


## From a fist to fifty-six metres across, 0 to 1: as MillForty.wide counts it.
static func star_opened(m: MeshInstance3D, open: float) -> void:
	var p := m.material_override as ShaderMaterial; var now := mouth(open); if p.get_shader_parameter("mouth") == now: return
	var wide := lerpf(AROUND.x, AROUND.y, clampf(open * 1.6, 0.0, 1.0)); (m.mesh as QuadMesh).size = Vector2.ONE * wide * 2.0; p.set_shader_parameter("wide", wide); p.set_shader_parameter("mouth", now); var lamp := m.get_node("Shines") as OmniLight3D; lamp.light_energy = shines(open).y; lamp.visible = open > 0.05; p.set_shader_parameter("bends", maxf(4.0, now))


## It is a round hole from every side, so what stands for it turns to whoever looks. That other sky stays where it is.
static func star_turned(m: MeshInstance3D, eye: Vector3) -> void:
	var from := eye - m.global_position; if from.length() < 0.1: return
	var up := Vector3.UP if absf(from.normalized().y) < 0.98 else Vector3.RIGHT; var size := m.global_basis.get_scale(); m.global_basis = Basis.looking_at(-from, up).scaled(size); (m.material_override as ShaderMaterial).set_shader_parameter("elsewhere", Basis.looking_at(-DRAWN_FROM, Vector3.UP).inverse() * (m.get_parent() as Node3D).global_basis.orthonormalized().inverse() * Basis.looking_at(-from, up))
