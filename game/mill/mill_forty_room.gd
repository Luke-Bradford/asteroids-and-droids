class_name MillFortyRoom
extends Node3D
## The room behind the welded door, as one is in it, and those who come out of it: the weld going, the leaves, forty beds, whoever has the day, and
## where they all are once they are up. What is so is MillForty's business. What the room is made of: tools/blender/forty_room.py; how it is lit: Fitted.

const AT := Vector3(0, 0, 158)
## Half its width, how high it is, from where to where, and the way in.
const HALF := 3.5
const HIGH := 3.3
const FROM := 0.75
const TO := 20.6
const DOOR := Vector2(1.36, 3.05)
## The beds, along both walls in two tiers: from where, how far apart, how high.
const FIRST := 0.90
const EACH := 1.94
const IN_ROW := 10
const TIERS: Array[float] = [0.52, 1.72]
const BED_X := 3.05
## The leaves go back this far out of their frame, and then aside into the dark between the two walls.
const BACK := 0.47
const PLATE := -0.110
const POCKET := Vector2(0.09, 0.38)
const TABLE := Vector3(1.45, 0, 3.0)
## Whose bed is the one with the stools by it: along the left, below, the second.
const SECOND := 1
## The way to the boat: across the commons and out by the crew's own lock.
const OUT: Array[Vector3] = [Vector3(13.6, 0, 115.5), Vector3(17.5, 0, 115.5), Vector3(22.0, 0, 115.5)]
## Two by two before the lock; after how many seconds of the boat's cloth the first goes through it, and each after that; and where nobody sees them any more.
const WAITS_AT := Vector3(12.4, 0, 115.5)
const ABREAST := Vector2(0.72, 0.44)
const THROUGH_BY := Vector2(1.0, 1.42)
const BEHIND := 21.5
const LEAVES := "leaves"
const THROUGH := Vector3(0, 0, 156.6)
## Where people are when they are up: where, which way they look, and whether they sit. The first six are in here.
const PLACES: Array = [[Vector3(0.62, 0, 160.6), -90, true], [Vector3(0.62, 0, 161.5), -90, true], [Vector3(2.26, 0, 161.0), 90, true], [Vector3(-1.2, 0, 167.0), 90, false], [Vector3(1.4, 0, 170.2), -90, false], [Vector3(-0.4, 0, 174.5), 0, false],
	[Vector3(12.2, 0, 125.0), 90, true], [Vector3(12.2, 0, 126.1), 90, true], [Vector3(12.2, 0, 140.1), 90, true], [Vector3(12.2, 0, 141.2), 90, true], [Vector3(-12.2, 0, 150.1), -90, true], [Vector3(-12.2, 0, 151.1), -90, true],
	[Vector3(12.18, 0, 129.15), -132, false], [Vector3(12.24, 0, 130.05), -34, false], [Vector3(12.255, 0, 131.20), -90, false], [Vector3(-4.6, 0, 137.4), -65, false], [Vector3(-3.3, 0, 131.2), -130, false], [Vector3(4.9, 0, 133.6), 100, false], [Vector3(3.6, 0, 138.8), 45, false], [Vector3(0.4, 0, 140.2), 5, false],
	[Vector3(-11.6, 0, 125.2), 122, false], [Vector3(-11.4, 0, 126.25), 58, false], [Vector3(-11.6, 0, 140.0), 90, false], [Vector3(-11.4, 0, 135.4), 75, false], [Vector3(-11.4, 0, 120.4), 100, false], [Vector3(7.4, 0, 146.2), 150, false], [Vector3(8.2, 0, 147.0), 100, false], [Vector3(6.9, 0, 147.3), -20, false],
	[Vector3(-7.0, 0, 145.0), 76, false], [Vector3(-7.75, 0, 144.2), 188, false], [Vector3(2.4, 0, 154.4), 200, false], [Vector3(-3.0, 0, 154.9), 160, false], [Vector3(6.2, 0, 122.3), 30, false], [Vector3(7.1, 0, 121.6), 80, false], [Vector3(-5.6, 0, 122.6), 330, false], [Vector3(-6.6, 0, 121.7), 290, false], [Vector3(9.6, 0, 135.2), 95, false], [Vector3(-9.0, 0, 130.0), 85, false], [Vector3(4.6, 0, 150.4), 170, false], [Vector3(-4.2, 0, 149.8), 185, false]]
## Which of them is by the hot plate, where whoever stands leans on the counter.
const LEANS_AT := 14
const WARM := Color(1.0, 0.75, 0.50)
const ROOM := "forty_room"
## What stops the light that is outside from coming in, and is not seen: none of this room's own lamps is to throw a shadow by it.
const SHUTS := MillGateRoom.SHUTS
## The lamp on the table, what comes out of its open end and what comes through the sleeve; and the one clipped to a post, where the writing goes on.
const LAMP := Vector3(1.63, 1.12, 3.55)
const CLIP := Vector3(1.79, 2.71, 1.22)
const WRITES := Vector3(2.44, 2.33, 0.75)
## How brightly the room's own lamps burn with one up, and with all of them.
const NIGHT := Vector2(2.4, 2.9)
## How far off talk is heard, and how often there is any; and between one breath of the room and the next.
const TALKS := 17.0
const BREATHES := 3.4
const CUT := "welded"
const HARD := 7.0

var game: MillGame
var sim: MillSim
var folk: Array[MillPeople] = []
var _built := false
var _shut: Array[Node3D] = []
var _leaves: Array[AnimatableBody3D] = []
var _plate: MeshInstance3D
var _covers: Array[MeshInstance3D] = []
var _order: Array[int] = []
var _glows: MultiMeshInstance3D
var _path: PackedVector3Array = []
var _torch: MeshInstance3D
var _lit: OmniLight3D
var _fit: Fitted
var _lamps: Node3D
var _day_bright := 0.0
var _slip: Node3D
var _day := -1
var _was := -1
var _stirs := false
var _breath := 2.0
var _talk := 6.0
var _hard := 0.0
var _says: Array = []
## Who goes first: whoever has the shortest way.
var _rank: Array[int] = []


func setup(g: MillGame) -> void: game = g; sim = g.sim; position = AT; _door()


## In the room itself.
static func within(p: Vector3) -> bool: return absf(p.x) < HALF + 0.3 and p.y > -0.5 and p.y < HIGH + 0.3 and p.z > AT.z + 0.2 and p.z < AT.z + TO + 0.3
## Which bed: its foot, on the floor. Even ones left, first the lower ten and then the upper.
static func bed(k: int) -> Vector3: return Vector3(-BED_X if k < IN_ROW * 2 else BED_X, TIERS[(k / IN_ROW) % 2], FIRST + EACH * (k % IN_ROW))


func _box(from: Vector3, to: Vector3, paint: String, solid := true, on: Node3D = self) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = (to - from).abs(); m.mesh = b; m.position = (from + to) * 0.5; m.material_override = Hall.paint(paint, false, 0.05); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)
	if solid: MillSolid.box(on, b.size, m.position)
	return m


# --- the door ---------------------------------------------------------------------------------------

## So much of a mesh as `keeps` says of the middle of each of its triangles, with everything it is painted with.
static func _part(m: Mesh, keeps: Callable) -> ArrayMesh:
	var out := ArrayMesh.new()
	for k in m.get_surface_count():
		var a := m.surface_get_arrays(k); var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var by: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(at.size())); var left := PackedInt32Array()
		for i in range(0, by.size(), 3): if keeps.call((at[by[i]] + at[by[i + 1]] + at[by[i + 2]]) / 3.0): left.append_array([by[i], by[i + 1], by[i + 2]])
		if left.is_empty(): continue
		a[Mesh.ARRAY_INDEX] = left; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, m.surface_get_format(k) & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); out.surface_set_material(out.get_surface_count() - 1, m.surface_get_material(k))
	return out


## The same mesh with the way in cut out of it: what of a triangle lies beside the opening stays, and what lies over it.
static func _holed(m: Mesh, w: float, h: float) -> ArrayMesh:
	var out := ArrayMesh.new()
	for k in m.get_surface_count():
		var a := m.surface_get_arrays(k); var had: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var by: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(had.size())); var left := PackedInt32Array()
		for i in range(0, by.size(), 3):
			var t: Array[int] = [by[i], by[i + 1], by[i + 2]]; var low := had[t[0]].min(had[t[1]]).min(had[t[2]]); var top := had[t[0]].max(had[t[1]]).max(had[t[2]])
			if low.x >= w or top.x <= -w or low.y >= h: left.append_array(t); continue
			var amid := _side(a, _side(a, t, 0, w, -1.0), 0, -w, 1.0)
			for piece: Array[int] in [_side(a, t, 0, w, 1.0), _side(a, t, 0, -w, -1.0), _side(a, amid, 1, h, 1.0)]: for j in range(2, piece.size()): left.append_array([piece[0], piece[j - 1], piece[j]])
		if left.is_empty(): continue
		a[Mesh.ARRAY_INDEX] = left; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, m.surface_get_format(k) & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); out.surface_set_material(out.get_surface_count() - 1, m.surface_get_material(k))
	return out


## What of a flat piece lies past `at` along one axis, the way `way` points. Corners that are new are added to the mesh's own.
static func _side(a: Array, piece: Array[int], axis: int, at: float, way: float) -> Array[int]:
	var out: Array[int] = []
	for i in piece.size():
		var p := piece[i]; var q := piece[(i + 1) % piece.size()]; var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var here := (points[p][axis] - at) * way; var there := (points[q][axis] - at) * way
		if here >= 0.0: out.append(p)
		if (here > 0.0 and there < 0.0) or (here < 0.0 and there > 0.0): out.append(_between(a, p, q, here / (here - there)))
	return out


static func _between(a: Array, p: int, q: int, t: float) -> int:
	var many: int = a[Mesh.ARRAY_VERTEX].size()
	for k in Mesh.ARRAY_INDEX:
		if a[k] == null: continue
		var all: Variant = a[k]; var each: int = all.size() / many
		for j in each: var from: Variant = all[p * each + j]; all.append(from if from is int else lerp(from, all[q * each + j], t))
		a[k] = all
	return many


## The leaves as they have stood since the commons were built, taken out of their frame so that they can go. Behind them nothing is made yet.
func _door() -> void:
	var crew: Commons = game.view.crew; var last := Commons.BAYS * Commons.BAY
	for s: float in [-1.0, 1.0]:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_mask = 0; b.set_meta(CUT, true); var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3(DOOR.x, DOOR.y, 0.12); c.shape = x; c.position = Vector3(s * DOOR.x * 0.5, DOOR.y * 0.5, -0.25); b.add_child(c); add_child(b); _leaves.append(b)
	var in_leaf := func(p: Vector3) -> bool: return absf(p.x) < 1.352 and p.z < 0.110 and p.z > -0.135 and p.y < 3.052 and p.y > 0.0125
	for m: MeshInstance3D in crew.find_children("*", "MeshInstance3D", false, false):
		if m.position.z < last - 1.0: continue
		var name := ""; for n: String in ["Portal", "Weld", "End", "EndLow"]: if m.mesh == crew.pieces.get(n): name = n
		if name == "": continue
		var whole := m.mesh; var paints := range(whole.get_surface_count()).map(func(k: int) -> Material: return m.get_surface_override_material(k))
		if name in ["End", "EndLow"]: _shut.append(m); m.set_meta("whole", whole); continue
		for k in 2:
			var side := 1.0 if k == 0 else -1.0  # it hangs turned about
			var half := _part(whole, func(p: Vector3) -> bool: return (name == "Weld" or in_leaf.call(p) and p.z > PLATE) and p.x * side < 0.0); var l := _dressed(half, whole, paints, m); _leaves[1 - k].add_child(l); l.global_transform = m.global_transform
		if name == "Weld": m.visible = false; continue
		# Between the leaves and the wall there is one dark plate, wider than either of them: it does not go with them.
		if name == "Portal": _plate = _dressed(_part(whole, func(p: Vector3) -> bool: return in_leaf.call(p) and p.z <= PLATE), whole, paints, m); add_child(_plate); _plate.global_transform = m.global_transform
		m.mesh = _part(whole, func(p: Vector3) -> bool: return not in_leaf.call(p)); _paint(m, whole, paints)
	_way_round(); _glow()


## A piece of `whole` with the skins of the thing it was taken from.
func _dressed(part: ArrayMesh, whole: Mesh, paints: Array, from: MeshInstance3D) -> MeshInstance3D:
	var l := MeshInstance3D.new(); l.mesh = part; l.layers = from.layers; l.cast_shadow = from.cast_shadow; l.gi_mode = from.gi_mode; _paint(l, whole, paints); return l
func _paint(m: MeshInstance3D, whole: Mesh, paints: Array) -> void:
	for k in m.mesh.get_surface_count(): for j in whole.get_surface_count(): if whole.surface_get_material(j) == m.mesh.surface_get_material(k) and paints[j] != null: m.set_surface_override_material(k, paints[j]); break


## The way the torch takes: up where the leaves meet, and then all round the outside of them.
func _way_round() -> void:
	var r := 0.695; var turn: Array[Vector3] = [Vector3(0, 0.03, 0), Vector3(0, DOOR.y, 0)]
	for k in 9: var a := PI * 0.5 * (1.0 - k / 8.0); turn.append(Vector3(DOOR.x - r + cos(a) * r, DOOR.y - r + sin(a) * r, 0))
	turn.append(Vector3(DOOR.x, 0.03, 0)); turn.append(Vector3(-DOOR.x, 0.03, 0))
	for k in 9: var a := PI - PI * 0.5 * (k / 8.0); turn.append(Vector3(-DOOR.x + r + cos(a) * r, DOOR.y - r + sin(a) * r, 0))
	turn.append(Vector3(0, DOOR.y, 0)); var left := 0.0
	for k in turn.size() - 1:
		var l := turn[k].distance_to(turn[k + 1]); while left < l: _path.append(turn[k].lerp(turn[k + 1], left / l) + Vector3(0, 0, -0.305)); left += 0.045
		left -= l


func _glow() -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; var b := SphereMesh.new(); b.radius = 0.5; b.height = 1.0; b.radial_segments = 6; b.rings = 3; m.mesh = b; m.instance_count = _path.size()
	var hot := StandardMaterial3D.new(); hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hot.vertex_color_use_as_albedo = true; hot.albedo_color = Color.WHITE; hot.disable_fog = true
	for k in _path.size(): m.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3(0.052, 0.052, 0.010)), _path[k]))
	_glows = MultiMeshInstance3D.new(); _glows.multimesh = m; _glows.material_override = hot; _glows.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _glows.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _glows.visible = false; add_child(_glows)
	_torch = MillSparks.glint(Color(1.0, 0.95, 0.90) * 9.0); _torch.visible = false; add_child(_torch); _lit = OmniLight3D.new(); _lit.light_color = Color(0.86, 0.92, 1.0); _lit.omni_range = 7.0; _lit.omni_attenuation = 1.4; _lit.visible = false; add_child(_lit)


## Nothing has been cut away behind the leaves until they are about to go.
func _open_wall() -> void:
	for m: MeshInstance3D in _shut:
		var whole: Mesh = m.get_meta("whole"); var paints := range(whole.get_surface_count()).map(func(k: int) -> Material: return m.get_surface_override_material(k)); m.mesh = _holed(whole, DOOR.x + 0.03, DOOR.y + 0.03); _paint(m, whole, paints)
	_shut.clear()


# --- the room ---------------------------------------------------------------------------------------

func _build() -> void:
	_built = true; _open_wall(); var w := DOOR.x + 0.02; var h := DOOR.y + 0.02
	# What can be bumped into, and keeps the light out: the way through, and the shell.
	_shut_in(Vector3(-w, -0.3, -0.30), Vector3(w, 0.0, FROM)); for s: float in [-1.0, 1.0]: for z: Vector2 in [Vector2(-0.10, POCKET.x), Vector2(POCKET.y, FROM)]: _shut_in(Vector3(s * w, 0, z.x), Vector3(s * (w + 0.2), h, z.y))
	_shut_in(Vector3(-w - 0.2, h, -0.10), Vector3(w + 0.2, h + 0.2, FROM))
	_shut_in(Vector3(-HALF, -0.3, FROM), Vector3(HALF, 0, TO)); _shut_in(Vector3(-HALF, HIGH, FROM), Vector3(HALF, HIGH + 0.2, TO)); _shut_in(Vector3(-HALF - 0.2, 0, FROM), Vector3(-HALF, HIGH, TO)); _shut_in(Vector3(HALF, 0, FROM), Vector3(HALF + 0.2, HIGH, TO)); _shut_in(Vector3(-HALF, 0, TO), Vector3(HALF, HIGH, TO + 0.2))
	_shut_in(Vector3(-HALF, 0, FROM - 0.05), Vector3(-w, HIGH, FROM)); _shut_in(Vector3(w, 0, FROM - 0.05), Vector3(HALF, HIGH, FROM)); _shut_in(Vector3(-w, h, FROM - 0.05), Vector3(w, HIGH, FROM))
	# Beds in two tiers, and the table of whoever has the day.
	for s: float in [-1.0, 1.0]: for t: float in TIERS: _solid(Vector3(s * (BED_X - 0.45), t - 0.24, FIRST - 0.04), Vector3(s * HALF, t - 0.02, FIRST + EACH * IN_ROW - 0.06))
	var t := TABLE; _solid(t + Vector3(-0.40, 0.70, -0.95), t + Vector3(0.40, 0.74, 0.95)); for z: float in [-0.85, 0.85]: _solid(t + Vector3(-0.05, 0, z - 0.05), t + Vector3(0.05, 0.70, z + 0.05))
	for k in IN_ROW * 4:
		var c := MeshInstance3D.new(); c.position = bed(k); add_child(c); _covers.append(c)
	_dress(); _sleepers()


func _solid(from: Vector3, to: Vector3) -> void: MillSolid.box(self, (to - from).abs(), (from + to) * 0.5)
## A side of the room as the light outside finds it. Nobody sees it: what they see is drawn.
func _shut_in(from: Vector3, to: Vector3) -> void: var m := _box(from, to, "liner"); m.layers = SHUTS; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


## Every piece of it where the drawing says it goes, and its lamps.
func _dress() -> void:
	_fit = Fitted.new(ROOM); var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/%s/%s.json" % [ROOM, ROOM])).stands
	for n: String in _fit.pieces:
		if not n.begins_with("Forty"): continue
		for q: Array in told.get(n, [[0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]]):
			var m := _fit.put(n); m.transform = Transform3D(Vector3(q[3], q[4], q[5]), Vector3(q[6], q[7], q[8]), Vector3(q[9], q[10], q[11]), Vector3(q[0], q[1], q[2])); m.layers = MillGateRoom.UNSUNNED
			# What is never seen of it was not drawn, so its shadow is thrown by either side of what was. The shell throws none on itself, and nor does cloth as thin as a sheet, whose one side would lie in the shade of the other.
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if n in ["FortyFloor", "FortyEnd", "FortyFront", "FortyTally", "FortySleeve", "FortyWay", "FortyHung", "FortyLine"] or n.begins_with("FortyWall") or n.begins_with("FortyCeil") else GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			m.set_instance_shader_parameter("which", float(absi(hash(m.position)) % 97)); add_child(m)
			if n == "FortySleeve": for k in m.mesh.get_surface_count(): if m.mesh.surface_get_material(k).resource_name == "forty_sleeve": m.set_surface_override_material(k, _glowing())
	_lamps = Node3D.new(); add_child(_lamps); _fit.light_up(_lamps, AABB(Vector3(-HALF, 0, FROM), Vector3(HALF * 2.0, HIGH, TO - FROM)), AT, 5.0)
	# What the lamp on the table throws down through its open end, and what comes through the sleeve; and the writing lamp, that is turned to the wall.
	var down := SpotLight3D.new(); down.position = LAMP; down.rotation_degrees.x = -90; down.spot_angle = 44; down.spot_angle_attenuation = 0.6; down.spot_range = 5.0; down.light_energy = 2.8
	var round := OmniLight3D.new(); round.position = LAMP + Vector3(0, 0.02, 0); round.light_energy = 2.2; round.omni_range = 15.0; round.omni_attenuation = 1.0; round.light_specular = 0.35
	var over := SpotLight3D.new(); _lamps.add_child(over); over.position = CLIP; over.look_at_from_position(CLIP, WRITES, Vector3.UP); over.spot_angle = 62; over.spot_angle_attenuation = 0.8; over.spot_range = 5.0; over.light_energy = 1.6
	for l: Light3D in [down, round, over]: l.light_color = WARM; l.shadow_enabled = true; l.shadow_blur = Hall.SOFT; l.shadow_bias = 0.03; if l.get_parent() == null: _lamps.add_child(l)
	for l: Node in _lamps.get_children(): if l is Light3D: (l as Light3D).shadow_caster_mask &= ~SHUTS
	game.sun.light_cull_mask &= ~MillGateRoom.UNSUNNED


## Knitted wool with a lamp behind it: light where it is thin and near the lamp, and dark in its folds.
static func _glowing() -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://kit/wool_lit.gdshader"); m.set_shader_parameter("diff", load("res://assets/textures/Fabric063/diff.jpg")); m.set_shader_parameter("lamp", LAMP); return m


## Who is still under their cover: nobody in the first bed for a hundred years, and then the second, and the rest as it falls.
func _sleepers() -> void:
	if _order.is_empty():
		var rng := RandomNumberGenerator.new(); rng.seed = 7; for k in IN_ROW * 4: if k > SECOND: _order.append(k)
		for k in range(_order.size() - 1, 0, -1): var j := rng.randi_range(0, k); var was := _order[k]; _order[k] = _order[j]; _order[j] = was
		_order.push_front(SECOND); _order.push_front(0)
	var up := MillForty.MANY if sim.forty.phase == MillForty.GONE else sim.forty.up
	for k in _order.size(): MillPeople.lies(_covers[_order[k]], k >= up, _order[k], signf(bed(_order[k]).x), _stirs and _order[k] == SECOND)


# --- as it is lived in ------------------------------------------------------------------------------

## Is anybody where they could see any of it?
func _near(p: Vector3) -> bool: return p.z > MillView.CREW - 6.0 and p.x < MillRock.OUT_X and p.y > -4.0 and p.z < AT.z + TO + 3.0


func step(dt: float) -> void:
	_hard = maxf(0.0, _hard - dt); var f := sim.forty
	if f.trust >= MillForty.OPENS and not _built: _build()
	var u := f.open; var way := 0.0
	# Back out of the frame; then aside a hand's width, and it sticks; and then somebody puts a shoulder to it.
	if u >= 1.0: way = 1.0
	elif u > 0.0: way = 0.09 * smoothstep(0.20, 0.30, u) if u < 0.50 else lerpf(0.09, 1.0, smoothstep(0.50, 1.0, u))
	for k in 2: _leaves[k].position = Vector3((-1.0 if k == 0 else 1.0) * way * (DOOR.x + 0.04), 0, BACK * smoothstep(0.0, 0.20, u))
	if _plate != null: _plate.visible = u <= 0.0
	if not _built: return
	var stirs := f.up == 1 and f.sat > MillForty.WAKING * 0.9
	if _was != f.up or _stirs != stirs: _stirs = stirs; _sleepers(); _was = f.up
	_people(dt)


func _place(k: int, day: int) -> Array:
	# The one who had the day always keeps to the table; and each day everybody else is somewhere else.
	if k == 0: return PLACES[0]
	var by := _leaner(day)
	if k == by: return PLACES[LEANS_AT]
	return PLACES[_turn_of(by if by > 0 and _turn_of(k, day) == LEANS_AT else k, day)]
func _turn_of(k: int, day: int) -> int: return 1 + (k - 1 + day * 11) % (PLACES.size() - 1) if sim.forty.up > 8 else 1 + (k - 1 + day * 3) % 14
## Only some of them can lean, so whoever's turn it is there changes with one of those: nobody, while none of them is up.
func _leaner(day: int) -> int:
	var can := MillPeople.LEANERS.filter(func(k: int) -> bool: return k < sim.forty.up); return can[posmod(day, can.size())] if not can.is_empty() else -1


func _way_to(from: Vector3, to: Vector3) -> Array[Vector3]:
	var way: Array[Vector3] = []; if (from.z > AT.z) != (to.z > AT.z): way.append(Vector3(0, 0, AT.z + FROM + 0.3) if from.z > AT.z else THROUGH); way.append(THROUGH if from.z > AT.z else Vector3(0, 0, AT.z + FROM + 0.3))
	# Round the bed in the garden, and not over it.
	var a: Vector3 = way[-1] if way else from; var g := MillGarden.MIDDLE; var by := to - a; var t := clampf((g - a).dot(by) / maxf(0.01, by.length_squared()), 0.0, 1.0); var off := a + by * t - g; off.y = 0
	if off.length() < 5.6 and t > 0.02 and t < 0.98: way.append(g + (off.normalized() if off.length() > 0.2 else Vector3(1, 0, 0)) * 7.0)
	way.append(to); return way


func _people(dt: float) -> void:
	var f := sim.forty; var many := f.up if f.phase in [MillForty.HERE, MillForty.BOARDS] else 0; var day := int(floorf(sim.sleep.days)); var seen := _near(game.camera.position)
	while folk.size() > many: folk.pop_back().queue_free()
	while folk.size() < many:
		var p := MillPeople.new(folk.size()); add_child(p); p.top_level = true; var to := _place(folk.size(), day); folk.append(p); p.is_at(to[0], deg_to_rad(to[1]), to[2])
		# The one whose bed it is by the stools sits up on the edge of it, that first day. The one with the torch stands at the leaves.
		if folk.size() == 2: p.is_at(AT + bed(SECOND) * Vector3(1, 0, 1) + Vector3(0.42, 0.04, 0.95), -PI * 0.5, true)
		if folk.size() == 1 and f.open < 1.0: p.is_at(AT + Vector3(0.75, 0, FROM + 0.5), 0.15, false)
	if many == 0: return
	if f.phase == MillForty.BOARDS:
		if _rank.size() != many: _rank.assign(range(many)); var far := folk.map(func(p: MillPeople) -> float: return p.position.distance_to(WAITS_AT)); _rank.sort_custom(func(a: int, b: int) -> bool: return far[a] < far[b])
		for r in many: _leaves_by(r, folk[_rank[r]], f)
	elif f.crossed > 0.0 or folk.any(func(p: MillPeople) -> bool: return p.has_meta(LEAVES)):
		for r in many: _comes_back(r, _rank[r] if r < _rank.size() else r, f, day)
	else:
		_rank.clear()
		if day != _day and _day >= 0 and many > 1: for k in many: var to := _place(k, day); folk[k].is_at(to[0], deg_to_rad(to[1]), to[2]) if not seen or dream_time() else folk[k].goes(_way_to(folk[k].position, to[0]), deg_to_rad(to[1]), to[2])
		elif not folk[0].sits and not folk[0].going() and sim.parasol.nurse.what == MillNurse.TENDS: folk[0].goes([PLACES[0][0]] as Array[Vector3], deg_to_rad(PLACES[0][1]), true)
	# The Sitter comes in, and whoever opened to it holds out a wrist.
	var nurse := sim.parasol.nurse; folk[0].offers(nurse.what == MillNurse.GOES_IN and not folk[0].going() and folk[0].position.distance_to(nurse.at) < 3.2)
	var leans := _leaner(day) if f.phase == MillForty.HERE and f.crossed <= 0.0 else -1; for p in folk: p.leans(p.n == leans and p.position.distance_to(PLACES[LEANS_AT][0]) < 0.1)
	_day = day; if not seen and f.phase == MillForty.HERE and f.crossed <= 0.0: return
	var lamps := game.folk().map(func(w: Dictionary) -> Vector3: return w.at); for p in folk: p.step(dt, lamps)


## Up from the table when it is their turn to think of it; two by two before the lock; and through.
func _leaves_by(k: int, p: MillPeople, f: MillForty) -> void:
	var turn := _turn(k); var went := clampi(ceili((f.crossed - THROUGH_BY.x) / THROUGH_BY.y), 0, folk.size()) if f.crossed > 0.0 else 0; var now: int = p.get_meta(LEAVES, -1)
	if f.crossed > turn:
		if now == -1 and f.crossed > turn + 25.0: p.is_at(OUT[-1], -PI * 0.5, false)
		elif now != 99: var way := _way_to(p.position, OUT[0]); way.append_array(OUT.slice(1)); p.goes(way, -PI * 0.5)
		p.set_meta(LEAVES, 99)
	elif f.since > k * 0.6 and now != k - went: p.set_meta(LEAVES, k - went); p.goes(_way_to(p.position, WAITS_AT + Vector3(-ABREAST.x * ((k - went) / 2), 0, ABREAST.y * (1.0 if k % 2 else -1.0))), -PI * 0.5)
	p.visible = p.position.x < BEHIND
static func _turn(k: int) -> float: return THROUGH_BY.x + THROUGH_BY.y * k


## It was no use: whoever was through comes back through it, and all of them go and sit down again.
func _comes_back(r: int, k: int, f: MillForty, day: int) -> void:
	var p := folk[k]; if not p.has_meta(LEAVES) and f.crossed <= _turn(r): return
	if f.crossed > _turn(r): p.is_at(OUT[-1], PI * 0.5, false); p.visible = false; p.set_meta(LEAVES, 99); return
	var to := _place(k, day); var way: Array[Vector3] = []; if p.position.x > OUT[0].x - 0.5: way.assign([OUT[1], OUT[0]] if p.position.x > OUT[1].x else [OUT[0]])
	way.append_array(_way_to(way[-1] if way else p.position, to[0])); p.goes(way, deg_to_rad(to[1]), to[2]); p.visible = true; p.remove_meta(LEAVES)


## Is it a night that is going by, so that nobody is seen to go from one place to another?
func dream_time() -> bool: return game.dream.shut > 0.5


# --- what is heard and seen -------------------------------------------------------------------------

## The cutter on the weld: whoever is behind it says what they think of that, once.
func cut() -> void: if _hard <= 0.0: _hard = HARD; game.air.at("knock", AT + Vector3(0.4, 1.3, 0.4), 1.3, 0.55, 40.0); game.air.tremor = maxf(game.air.tremor, 0.35)


## Somebody has knocked who is not the one they will open to. As often as the door asks for, and they do not knock back: a chair goes over the floor
## in there, close by, and a cup is set down.
const ASKED := 3
const LISTENS := 3.0
var heard := 0
var _raps := 0
var _rap_at := 0.0
func rapped() -> void:
	_raps = _raps + 1 if game._clock - _rap_at < LISTENS else 1; _rap_at = game._clock
	if _raps == ASKED and not game.sim.forty.opened() and _says.is_empty(): heard += 1; _says = [[2.4, "scrape", 0.7, 0.6, 0.3], [4.0, "cup", 0.6, 0.8, 0.8]]


func hears(e: Dictionary) -> void:
	match e.what:
		"heard":
			match int(e.step):
				MillForty.KNOCKS_ONCE: _says = [[0.0, "knock", 1.0, 0.62, 1.5]]
				MillForty.THREE: _says = [[0.0, "knock", 1.0, 0.62, 1.5], [0.95, "knock", 1.0, 0.62, 1.5], [1.9, "knock", 1.0, 0.60, 1.5]]
				MillForty.LOWER: _says = [[0.0, "knock", 0.8, 0.52, 0.45], [1.3, "scrape", 0.6, 0.55, 0.2]]
				MillForty.SLIP: _says = [[0.0, "knock", 0.5, 0.7, 0.45]]
				MillForty.OPENS: _says = [[0.0, "knock", 0.5, 0.7, 0.45], [1.0, "breaker", 0.4, 1.4, 0.4]]
		"unwelded": game.air.at("thump", AT + Vector3(0, 1.5, 0), 0.8, 0.6, 40.0)
		"roused": game.air.at("grab", AT + bed(SECOND) + Vector3(0, 0.6, 1), 0.4, 0.7, 10.0)
		"cast_off": game.air.at("clank2", MillPorch.AT + Vector3(7, 1, 0), 1.0, 0.5, 60.0)
		"went": game.air.at("bank", game.camera.position + Vector3(0, 3, 0), 0.7, 0.6, 30.0)
		"came_back": for k in 3: _says.append([0.4 + 0.95 * k, "knock", 1.4, 0.42, 1.5, true]); game.air.tremor = maxf(game.air.tremor, 0.12)
		"boards": game.air.at("cup", Vector3(11.4, 1.2, 130.5), 0.7, 0.8, 30.0)


func show_as(dt: float) -> void:
	while not _says.is_empty() and _says[0][0] <= 0.0: var s: Array = _says.pop_front(); game.air.at(s[1], game.camera.position + Vector3(0.5, -1.0, 1.5) if s.size() > 5 else AT + Vector3(0.3, s[4], 0.2), s[2], s[3], 26.0)
	for s: Array in _says: s[0] -= dt
	var f := sim.forty
	if f.trust >= MillForty.SLIP and _slip == null: _paper()
	if _slip != null: _slip.visible = f.trust >= MillForty.SLIP
	var hot := f.weld > 0.0 and f.open < 1.0 and f.trust == MillForty.OPENS; _glows.visible = hot; var burns := hot and f.weld < 1.0; _torch.visible = burns; _lit.visible = burns
	if hot: _burn(f, dt)
	if not _built: return
	# As more of them are up the room's own lamps are turned up, one notch after another.
	var near := _near(game.camera.position) and f.open > 0.0; _lamps.visible = near; var bright := lerpf(NIGHT.x, NIGHT.y, clampf(f.up / 40.0, 0.0, 1.0)) if f.phase != MillForty.GONE else NIGHT.x; _day_bright = bright if _day_bright == 0.0 or dream_time() else move_toward(_day_bright, bright, dt * 0.05)
	if near: _fit.shine(1.0, snappedf(_day_bright, 0.02))
	else: _fit.leave()
	if not _near(game.camera.position): return
	_breath -= dt
	if _breath <= 0.0 and within(game.camera.position) and f.up < MillForty.MANY and f.phase == MillForty.HERE: _breath = BREATHES * randf_range(0.5, 1.4); var b := bed(_order[randi_range(f.up, MillForty.MANY - 1)]); game.air.at("breath", AT + b + Vector3(0, 0.1, 1.7), 0.35, randf_range(0.72, 0.95), 7.0)
	_talk -= dt
	if _talk <= 0.0 and f.phase == MillForty.HERE and folk.size() > 2:
		_talk = randf_range(9.0, 24.0) * lerpf(1.0, 0.35, folk.size() / 40.0); var p := folk[randi_range(1, folk.size() - 1)].position; if p.distance_to(game.camera.position) > 5.0: game.air.at("talk", p + Vector3(0, 1.3, 0), 0.5, randf_range(0.9, 1.1), TALKS)


## What the torch has been over is still hot behind it, and goes dark from the far end.
func _burn(f: MillForty, dt: float) -> void:
	var now := f.weld * (_path.size() - 1); var per := MillForty.WELDS / _path.size(); var since := f.open * MillForty.SWINGS
	for k in _path.size():
		var age := (now - k) * per + since; if age < 0.0: _glows.multimesh.set_instance_color(k, Color(0, 0, 0)); _glows.multimesh.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), _path[k])); continue
		var heat := exp(-age / 3.2); _glows.multimesh.set_instance_color(k, Color(1.0, 0.42, 0.10) * 6.0 * heat * heat + Color(0.9, 0.85, 0.8) * 6.0 * exp(-age / 0.5)); _glows.multimesh.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3(0.052, 0.052, 0.012) * (0.35 + 0.65 * heat) if heat > 0.03 else Vector3.ONE * 0.0001), _path[k]))
	if f.weld < 1.0: var at := _path[int(now)]; _torch.position = at + Vector3(0, 0, -0.03); _torch.scale = Vector3.ONE * randf_range(0.10, 0.17); _lit.position = at + Vector3(0, 0, -0.25); _lit.light_energy = randf_range(2.0, 4.6); if randf() < dt * 5.0: game.air.at("spark", AT + at, 0.22, randf_range(0.6, 0.9), 14.0)


## What came through the little hole. It asks for the one thing that cannot be seen from in there.
func _paper() -> void:
	_slip = Node3D.new(); add_child(_slip); _slip.position = Vector3(-0.34, 0.021, -0.78); _slip.rotation.y = 0.35; var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(0.20, 0.0012, 0.095); m.mesh = b; var paper := StandardMaterial3D.new(); paper.albedo_color = Color(0.62, 0.58, 0.48); paper.roughness = 1.0; m.material_override = paper; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _slip.add_child(m)
	var l := Label3D.new(); l.text = "IS IT GREEN"; l.font_size = 48; l.pixel_size = 0.00052; l.modulate = Color(0.05, 0.05, 0.07); l.outline_size = 0; l.shaded = true; l.rotation = Vector3(-PI / 2, PI, 0); l.position = Vector3(0, 0.0016, 0); _slip.add_child(l)
