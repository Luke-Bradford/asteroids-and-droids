class_name MillRingRoom
extends Node3D
## The ring as one is at it: twelve black lengths with their blinds, the walk along the one that is warm, the bar one pushes, and the yard of
## stones between that and the weigh house. Told from the weigh house, whose child it is. Plain so far.

const PLATE := "ring_plate"
## Rows of stones on their wires, and how far they keep off the way one goes.
const ROWS := Vector2i(9, 5)
const APART := Vector2(15.0, 9.0)
const EACH := 2.6
const KEEPS := 5.0
## Leaves of two metals along a length, and how warm the first and the last of them are when they lie down.
const LEAVES := 60
const STANDS_AT := Vector2(150.0, 90.0)
const TOLD := 0.25

var game: MillGame
var _built := false
var _bar: AnimatableBody3D
var _blind: MeshInstance3D
var _roll: MeshInstance3D
var _leaves: MultiMeshInstance3D
var _strap: MeshInstance3D
var _star: MeshInstance3D
var _slack := 0.0
var _was := -1.0
var _tells := 0.0


func setup(g: MillGame) -> void: game = g


func rules() -> MillRing: return game.sim.gate.ring


static func _mesh(mesh: Mesh, at: Transform3D, paint: Material, on: Node3D) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.transform = at; m.material_override = paint; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m); return m
static func _bar_of(size: Vector3) -> BoxMesh: var b := BoxMesh.new(); b.size = size; return b
static func _pipe(wide: float, long: float, sides := 24) -> CylinderMesh: var c := CylinderMesh.new(); c.top_radius = wide; c.bottom_radius = wide; c.height = long; c.radial_segments = sides; c.rings = 1; return c
const LAID := Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1))


## All twelve, and what hangs in the middle, as they are from near and far. Gives back the leaves of the warm one.
static func figure(on: Node3D, solid: bool) -> MultiMeshInstance3D:
	var leaves: MultiMeshInstance3D; var black := Hall.paint("liner_dark", false, 0.1, false); var frame := Hall.paint("frame", false, 0.2, false); var steel := Hall.paint("steel", false, 0.2, false); var pale := Hall.paint("liner", false, 0.05, false)
	var tube := _pipe(MillRing.ROUND - 0.6, MillRing.SIDE - 1.0); var hoop := TorusMesh.new(); hoop.inner_radius = MillRing.ROUND - 0.65; hoop.outer_radius = MillRing.ROUND; hoop.rings = 32; hoop.ring_segments = 6; var long := _bar_of(Vector3(MillRing.SIDE, 0.3, 0.3)); var strip := _bar_of(Vector3(MillRing.LONG, 0.03, MillRing.ROUND * 2.0))
	for k in MillRing.MANY:
		var n := Node3D.new(); n.transform = MillRing.length(k); on.add_child(n); _mesh(tube, Transform3D(LAID, Vector3.ZERO), black, n); for x in 7: _mesh(hoop, Transform3D(LAID, Vector3((x - 3) * MillRing.SIDE / 6.2, 0, 0)), frame, n)
		for s: float in [-1.0, 1.0]:
			_mesh(long, Transform3D(Basis.IDENTITY, Vector3(0, MillRing.OFF, s * (MillRing.ROUND + 0.2))), steel, n); for x: float in [-38.0, -19.0, 0.0, 19.0, 38.0]: _mesh(_bar_of(Vector3(0.25, MillRing.OFF, 0.25)), Transform3D(Basis.IDENTITY, Vector3(x, MillRing.OFF * 0.5, s * (MillRing.ROUND + 0.2))), steel, n)
		_mesh(_pipe(0.35, MillRing.ROUND * 2.0), Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(-37.6, MillRing.OFF, 0)), frame, n)
		if k > 0: _mesh(strip, Transform3D(Basis.IDENTITY, Vector3(0.5, MillRing.OFF, 0)), pale, n)
		var m := _put_leaves(n); if k == 0: leaves = m
		if not solid: continue
		# Solid enough to stand against: the tube, not every bar of its frame.
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = MillRing.ROUND; s.height = MillRing.SIDE; c.shape = s; c.transform = Transform3D(LAID, Vector3.ZERO); b.add_child(c); b.collision_mask = 0; n.add_child(b)
	var ball := SphereMesh.new(); ball.radius = 0.9; ball.height = 1.8; var glow := StandardMaterial3D.new(); glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; glow.albedo_color = Color(1.0, 0.72, 0.42) * 3.0; var star := _mesh(ball, Transform3D(Basis.IDENTITY, MillRing.MIDDLE), glow, on); star.name = "Star"; star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return leaves


## How far open the way is, from a fist on a pillar of nothing to wide enough for a boat: what hangs in the middle, and how it is seen.
const WIDE := 12.0
static func star(it: Node3D, open: float) -> void: it.scale = Vector3.ONE * lerpf(1.0, WIDE / 0.9, pow(clampf(open, 0.0, 1.0), 1.6))


func build() -> void:
	_built = true; var steel := Hall.paint("steel", false, 0.2, false); _leaves = figure(self, true); _star = get_node("Star"); _twelfth(Hall.paint("liner", false, 0.05, false), Hall.paint("frame", false, 0.2, false), steel); yard(self, steel, true); wire(self, MillGate.WIRE[0], MillGate.WIRE[1], 0.02, steel)


## The one that is warm: its walk, its bar with the plate, the blind behind that, and the strap that goes round it.
func _twelfth(pale: Material, frame: Material, steel: Material) -> void:
	var y := MillRing.WALK_Y; var z := MillRing.WALK_Z; var walk := _bar_of(Vector3(84, 0.12, 2.2)); _mesh(walk, Transform3D(Basis.IDENTITY, Vector3(0, y - 0.06, z)), Hall.paint("deck", false, 0.2, false), self); MillSolid.box(self, walk.size, Vector3(0, y - 0.06, z))
	for x: float in [-38.0, -19.0, 0.0, 19.0, 38.0]: _mesh(_bar_of(Vector3(0.2, 0.2, 3.4)), Transform3D(Basis.IDENTITY, Vector3(x, y - 0.22, z + 1.1)), steel, self)
	for x: float in [-41.6, 41.6]: MillSolid.box(self, Vector3(0.2, 1.8, 2.2), Vector3(x, y + 0.9, z)); _mesh(_bar_of(Vector3(0.2, 1.8, 2.2)), Transform3D(Basis.IDENTITY, Vector3(x, y + 0.9, z)), frame, self)
	_bar = AnimatableBody3D.new(); _bar.sync_to_physics = false; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = MillRing.PLATE; c.shape = s; _bar.add_child(c); _bar.set_meta(PLATE, true); add_child(_bar); _mesh(_bar_of(MillRing.PLATE), Transform3D.IDENTITY, Hall.paint("accent", true, 0.2, false), _bar)
	# From the plate an arm up to the bar proper, which lies across the blind's edge.
	var foot := MillRing.length(0); var low := foot * Vector3(0, MillRing.OFF, 0) + MillRing.FOOT * (MillRing.ROUND + 0.2); var high := foot * Vector3(0, MillRing.OFF, 0) - MillRing.FOOT * (MillRing.ROUND + 0.2); var off := MillRing.plate_at(0.0)
	_rod(Vector3(0, 0, MillRing.PLATE.z * 0.5 - 0.1), low - off, 0.09, _bar); _rod(low - off, high - off, 0.12, _bar)
	_blind = _mesh(_bar_of(Vector3(1, 0.03, MillRing.ROUND * 2.0)), Transform3D.IDENTITY, pale, self); _roll = _mesh(_pipe(1.0, MillRing.ROUND * 1.96), Transform3D.IDENTITY, pale, self)
	for x: float in [-1.0, 1.0]: _mesh(_bar_of(Vector3(0.35, 1.9, 0.35)), Transform3D(Basis.IDENTITY, Vector3(x * absf(MillRing.CLAMP.x), y + 0.95, MillRing.CLAMP.z)), frame, self)
	_mesh(_bar_of(Vector3(0.12, 0.5, 0.12)), Transform3D(Basis(Vector3.BACK, 0.5), MillRing.CLAMP + Vector3(0.1, 0.1, -0.24)), Hall.paint("accent", false, 0.2, false), self); _strap = _mesh(ArrayMesh.new(), Transform3D.IDENTITY, Hall.paint("liner_dark", true, 0.2, false), self); _lay_strap(0.0)


func _rod(a: Vector3, b: Vector3, wide: float, on: Node3D) -> void:
	var d := b - a; _mesh(_pipe(wide, d.length(), 10), Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), (a + b) * 0.5), Hall.paint("steel", true, 0.2, false), on)
static func wire(on: Node3D, a: Vector3, b: Vector3, wide: float, paint: Material) -> void: var d := b - a; _mesh(_pipe(wide, d.length(), 6), Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), (a + b) * 0.5), paint, on)


## Leaves that stand up where it is warm. The cold lengths have them lying flat.
static func _put_leaves(on: Node3D) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _bar_of(Vector3(0.5, 0.02, 0.9)); mm.instance_count = LEAVES * 2; var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = Hall.paint("steel", false, 0.1, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)
	for k in LEAVES * 2: mm.set_instance_transform(k, _leaf(k, 0.0))
	return m
## One of them, so far up. They are on the side one sees from the walk.
static func _leaf(k: int, up: float) -> Transform3D:
	var side := -1.0 if k < LEAVES else 1.0; var x := (float(k % LEAVES) + 0.5) / LEAVES * MillRing.LONG - MillRing.LONG * 0.5; var round_ := Basis(Vector3.RIGHT, -0.7 * side - 0.25); var lies := Transform3D(round_, round_ * Vector3(0, MillRing.ROUND + 0.02, 0) + Vector3(x, 0, 0)); return lies * Transform3D(Basis(Vector3.RIGHT, -up * 1.3), Vector3.ZERO) * Transform3D(Basis.IDENTITY, Vector3(0, 0, 0.45))


## Thousands of stones on wires, side by side with the way one goes, and none in it.
static func yard(on: Node3D, paint: Material, solid: bool) -> void:
	var a: Vector3 = MillGate.WIRE[0]; var b: Vector3 = MillGate.WIRE[1]; var d := (b - a).normalized(); var side := Vector3.UP.cross(d).normalized(); var up := d.cross(side); var all: Array[Transform3D] = []; var luck := RandomNumberGenerator.new(); luck.seed = 41
	for i in ROWS.x: for j in ROWS.y:
		var off := side * (i - ROWS.x * 0.5 + 0.5) * APART.x + up * (j - ROWS.y * 0.5 + 0.5) * APART.y + Vector3(26, 0, 0); if off.slide(d).length() < KEEPS + 2.0: continue
		var from := a + off + d * 34.0; var to := b + off - d * 9.0; if from.z < 14.0 and absf(from.x) < 12.0: from += d * 16.0
		wire(on, from, to, 0.015, paint); var n := int(from.distance_to(to) / EACH); var body := StaticBody3D.new(); body.collision_mask = 0; on.add_child(body)
		for k in n:
			var wide := luck.randf_range(0.28, 0.62); var at := Transform3D(Basis.from_euler(Vector3(luck.randf(), luck.randf(), luck.randf()) * TAU).scaled_local(Vector3(wide, wide * luck.randf_range(0.7, 1.0), wide * luck.randf_range(0.8, 1.2))), from.lerp(to, (k + luck.randf_range(0.2, 0.8)) / n)); all.append(at)
			if not solid: continue
			var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = wide * 0.55; c.shape = s; c.position = at.origin; body.add_child(c)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _bar_of(Vector3.ONE); mm.instance_count = all.size(); for k in all.size(): mm.set_instance_transform(k, all[k])
	var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = Hall.paint("liner", false, 0.4, false); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


## Drawn hard between its posts, or hanging in the slow curves of something that nothing pulls at.
func _lay_strap(slack: float) -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var many := 72; var sides := 10; var at := func(u: float) -> Vector3: return Vector3(lerpf(MillRing.CLAMP.x, -MillRing.CLAMP.x, u), MillRing.CLAMP.y + slack * sin(u * PI) * (sin(u * 9.0) * 0.8 - 0.3), MillRing.CLAMP.z - slack * sin(u * PI) * (0.9 + sin(u * 13.0 + 1.0) * 0.5))
	for k in many + 1:
		var p: Vector3 = at.call(float(k) / many); var d := ((at.call(minf(1.0, (k + 0.5) / many)) as Vector3) - (at.call(maxf(0.0, (k - 0.5) / many)) as Vector3)).normalized(); var x := d.cross(Vector3.UP).normalized(); var y := x.cross(d)
		for j in sides + 1: var a := TAU * j / sides; var n := x * cos(a) + y * sin(a); s.set_normal(n); s.set_uv(Vector2(float(j) / sides, k * 0.5)); s.add_vertex(p + n * 0.13)
	for k in many: for j in sides: var i := k * (sides + 1) + j; for q: int in [i, i + 1, i + sides + 2, i, i + sides + 2, i + sides + 1]: s.add_index(q)
	_strap.mesh = s.commit()


# --- as it is lived in ------------------------------------------------------------------------------

func step(dt: float) -> void:
	if not _built: return
	var r := rules(); _bar.position = r.plate(); _tells = maxf(0.0, _tells - dt)
	# Whoever presses against the plate the right way leans on it.
	var b := game.body; if _tells > 0.0 or r.out() or game.sim.acting >= game.sim.about.size(): return
	for k in b.get_slide_collision_count():
		if b.get_slide_collision(k).get_collider() == _bar and b.get_slide_collision(k).get_normal().x < -0.7: _tells = TOLD; game.ask("lean", []); return


func offers() -> Array: return [["unstrap", MillGate.AT + MillRing.CLAMP, 0.4]] if _built and rules().strap else []


func show_as(dt: float) -> void:
	if not _built: return
	star(_star, game.sim.forty.wide); var r := rules(); var x := MillRing.FROM_X + r.along; var foot := MillRing.length(0); var long := maxf(0.05, r.along + 2.4)
	_blind.transform = foot * Transform3D(Basis.from_scale(Vector3(long, 1, 1)), Vector3(x - long * 0.5, MillRing.OFF, 0)); var wound := sqrt(maxf(0.35 * 0.35, 1.1 * 1.1 * (1.0 - r.shade() * 0.9))); _roll.transform = foot * Transform3D(Basis(Vector3.RIGHT, PI * 0.5) * Basis(Vector3.UP, r.along * 1.5).scaled(Vector3(wound, 1, wound)), Vector3(-37.6, MillRing.OFF, 0))
	if absf(r.kelvin - _was) > 0.2:
		_was = r.kelvin; for k in LEAVES * 2: var u := float(k % LEAVES) / LEAVES; var t := lerpf(STANDS_AT.x, STANDS_AT.y, u); _leaves.multimesh.set_instance_transform(k, _leaf(k, smoothstep(t - 4.0, t + 4.0, r.kelvin)))
	var want := 1.0 if r.cold() else 0.0; if _slack != want: _slack = move_toward(_slack, want, dt * 0.12); _lay_strap(smoothstep(0.0, 1.0, _slack))
