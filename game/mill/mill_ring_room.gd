class_name MillRingRoom
extends Node3D
## The ring as one is at it: twelve black lengths with their blinds, the walk along the one that is warm, the bar one pushes, and the yard of
## stones between that and the weigh house. Told from the weigh house, whose child it is. How it looks is in mill_ring_look.gd.

const PLATE := "ring_plate"
## The numbers were drawn to be read with the ring's middle below; whoever reads them has it above: so half round, about the way they face on the tube.
static var NUMBERS := Basis(Vector3(0, cos(0.30), -sin(0.30)), PI)
## Rows of stones on their wires: how many, how far apart, how far off to the side of the wire that one goes by the middle of them is, and how far from
## either end of that the two looms stand. All of a loom is clear of the ring, the house and whoever goes by, and out of the shadow that the house throws along that wire.
const ROWS := Vector2i(5, 4)
const APART := Vector2(15.0, 9.0)
const EACH := 2.6
const ASIDE := 54.0
const LOOMS := Vector2(34.0, 24.0)
## Leaves of two metals along a length, and how warm the first and the last of them are when they lie down.
const LEAVES := 60
## How far round one is bent when it lies, and when it stands.
const LIES := -0.20
const STANDS := 1.55
## So many bays of either neighbour one can walk up to; and wires of stones that pass so near to the way one goes are drawn as they are.
const NEXT := 2
const CLOSE := 26.0
const STANDS_AT := Vector2(150.0, 90.0)
const TOLD := 0.25

var game: MillGame
var _built := false
var _bar: AnimatableBody3D
var _look: MillRingLook
var _breadths: Array[Node3D] = []
var _cloth: Array[ShaderMaterial] = []
var _roll: MeshInstance3D
var _leaves: MultiMeshInstance3D
var _strap: MeshInstance3D
var _star: MeshInstance3D
var _slack := 0.0
var _loose := 0.0
var _was := -1.0
var _out := -1.0
var _tells := 0.0


func setup(g: MillGame) -> void: game = g


func rules() -> MillRing: return game.sim.gate.ring


const LAID := Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1))


## Solid enough to stand against: the tubes, not every bar of their frame.
func _solids() -> void:
	for k in MillRing.MANY: var b := StaticBody3D.new(); b.transform = MillRing.length(k); add_child(b); var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = MillRing.ROUND; s.height = MillRing.SIDE; c.shape = s; c.transform = Transform3D(LAID, Vector3.ZERO); b.add_child(c); b.collision_mask = 0


func build() -> void:
	_solids(); _look = MillRingLook.new(self); _look.near_bays(0); await game.ahead.breath(); _look.near_bays(1, 0, NEXT); await game.ahead.breath(); _look.near_bays(MillRing.MANY - 1, 6 - NEXT, 6); await game.ahead.breath(); _look.far_bays(1, NEXT, 6); _look.far_bays(MillRing.MANY - 1, 0, 6 - NEXT)
	for k in range(2, MillRing.MANY - 1): _look.far_bays(k); await game.ahead.breath()
	_look.wrist(0); _look.wrist(MillRing.MANY - 1); for q: Array in [[0, "N12"], [1, "N1"], [MillRing.MANY - 1, "N11"]]: _look.put(q[1], MillRing.length(q[0]) * Transform3D(NUMBERS, Vector3({0: -14.4, 1: -26.8, MillRing.MANY - 1: 27.0}[q[0]], 0, 0)))
	_star = MillRingLook.star_made(true); add_child(_star); await game.ahead.breath(); _twelfth(); await game.ahead.breath(); yard(_look, true); await game.ahead.breath(); _look.wire(MillGate.WIRE[0], MillGate.WIRE[1], 0.011); _look.house(); await game.ahead.breath(); _look.spread(); await game.ahead.breath(); _put_away(); _stands(); _built = true


## What the weigh house's builder set outside its walls as plain boxes is drawn here now. What one stands on and bumps into stays.
func _put_away() -> void:
	var house := MillGate.HOUSE.grow(0.29); for m in get_parent().get_children(): if m is MeshInstance3D and m.mesh is BoxMesh and not house.has_point(m.position): m.visible = false


## What one can fly or stumble into besides: the shutter over the house's door (HOOD in tools/blender/ring_guard.py), the two bottles by it (TANK in ring.py), the beam over it, its shoes and its ends, the posts up its corners, what stands on its roof, and the posts that the handrail leaves off at.
func _stands() -> void:
	var b := MillRingLook.BEAM; var long: float = MillRingLook.GIRDER * b.many; var mid := Vector3(b.from + long * 0.5, b.at.x, b.at.y); var thick: float = 0.7 * b.thick; MillSolid.box(self, Vector3(long, thick, thick), mid)
	for s: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(1.0, 1.9, 1.9), mid + Vector3(s * (long * 0.5 + 0.5), 0, 0))
	for q: Array in [[-5.5, 2.9, 1.05], [-2.6, 2.9, 0.66], [1.7, 5.7, 0.36]]: # wrung as it is, in three pieces: where, how wide, how far let down
		var falls := atan2(q[2], 3.5); MillSolid.box(self, Vector3(q[1], 0.24, 3.55), Vector3(q[0], 4.92 - q[2] * 0.5, -10.08), Vector3(-falls, 0, 0))
	MillSolid.box(self, Vector3(4.3, 4.1, 2.2), Vector3(4.2, 7.45, -9.5))
	for x: float in MillRingLook.SHOES: MillSolid.box(self, Vector3(0.62, 1.7, 2.4), Vector3(x, MillRingLook.POST.head + 0.8, b.at.y))
	var p := MillRingLook.POST; var w := MillRingLook.HOUSE_WALLS; var out: float = p.out; for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: MillSolid.box(self, Vector3(out, p.head - p.foot, out), Vector3(x * (w.x + out * 0.5), (p.head + p.foot) * 0.5, z * (w.z + out * 0.5)))
	# On the roof (OXYGEN, COLD, LOCK_GAS and AERIAL in ring_guard.py): the two tanks, the cold plate, the rack of bottles, and what is left of the aerial.
	for q: Array in [[Vector3(3.6, 1.4, 2.8), Vector3(-4.1, 15.5, -5.58)], [Vector3(0.12, 2.5, 6.4), Vector3(1.05, 16.4, -4.05)], [Vector3(2.7, 2.1, 0.5), Vector3(4.35, 15.85, -6.86)], [Vector3(0.24, 2.4, 0.24), Vector3(-5.7, 16.0, 1.2)]]: MillSolid.box(self, q[0], q[1])
	for x: float in [MillRingLook.HAND_GAP.x, MillRingLook.HAND_GAP.y]: MillSolid.box(self, Vector3(0.07, MillRingLook.HIGH + 0.03, 0.07), Vector3(x, MillRing.WALK_Y + (MillRingLook.HIGH + 0.03) * 0.5, MillRing.WALK_Z + MillRingLook.HAND))


## A cable or a rod from one place to another, `wide` from its middle.
static func wire(on: Node3D, a: Vector3, b: Vector3, wide: float, paint: Material) -> void:
	var d := b - a; var c := CylinderMesh.new(); c.top_radius = wide; c.bottom_radius = wide; c.height = d.length(); c.radial_segments = 6; c.rings = 1; var m := MeshInstance3D.new(); m.mesh = c; m.transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), (a + b) * 0.5); m.material_override = paint; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; on.add_child(m)


## What hangs in the middle, as it is when it is so far open: 0 a fist, 1 wide enough for a boat.
static func star(it: Node3D, open: float) -> void: MillRingLook.star_opened(it as MeshInstance3D, open)


## The one that is warm: its walk, its bar with the plate, the blind behind that, and the strap that goes round it.
func _twelfth() -> void:
	var y := MillRing.WALK_Y; var z := MillRing.WALK_Z; MillSolid.box(self, Vector3(84, 0.12, 2.2), Vector3(0, y - 0.06, z)); for x: float in [-41.6, 41.6]: MillSolid.box(self, Vector3(0.2, 1.8, 2.2), Vector3(x, y + 0.9, z))
	_look.walk(); _bar = AnimatableBody3D.new(); _bar.sync_to_physics = false; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = MillRing.PLATE; c.shape = s; _bar.add_child(c); _bar.set_meta(PLATE, true); add_child(_bar); _look.put("Bar", Transform3D.IDENTITY, _bar)
	var foot := MillRing.length(0); _look.put("Roller", foot * Transform3D(Basis.IDENTITY, Vector3(MillRingLook.ROLLER, MillRing.OFF, 0))); _roll = _look.put("Roll", Transform3D.IDENTITY)
	# As many breadths as it takes when it is all out, hung from the bar; what is on the roller is not drawn: see ends_at in kit/skin.gdshaderinc.
	for k in MillRingLook.PANELS + 1:
		var n := Node3D.new(); add_child(n); _breadths.append(n)
		for m in _look.breadth(Transform3D.IDENTITY, ["ClothA", "ClothC", "ClothB"][k % 3], k == 4, n): _wound_up(m)
	_leaves = _put_leaves(foot); _strap = MeshInstance3D.new(); _strap.material_override = MillRingLook.plain("ring_strap"); _strap.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(_strap); for what: String in ON_STRAP: _worn.append(_look.put(what, Transform3D.IDENTITY)); _lay_strap(0.0)


## Each skin on the twelfth's blind is one of its own, that ends at the roller.
var _own := {}
func _wound_up(m: MeshInstance3D) -> void:
	for k in m.mesh.get_surface_count():
		var was := m.get_surface_override_material(k) as ShaderMaterial; if m.mesh.surface_get_material(k).resource_name == "mark": continue
		if not _own.has(was): var one := was.duplicate() as ShaderMaterial; one.set_shader_parameter("ends_at", MillRingLook.ENDS); _own[was] = one; _cloth.append(one)
		m.set_surface_override_material(k, _own[was])


## Leaves of two metals, in two rows on the side one sees from the walk. They stand up where it is warm; the cold lengths have them lying flat.
func _put_leaves(foot: Transform3D) -> MultiMeshInstance3D:
	var all: Array = []; for k in LEAVES * 2: all.append([foot * _leaf(k), Color(LIES, 0, 0, 0)])
	var m := _look._multi(MillRingLook.near().pieces["Leaf"], all); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; var own := m.multimesh.mesh.duplicate() as Mesh; m.multimesh.mesh = own; for k in own.get_surface_count(): own.surface_set_material(k, MillRingLook.near().clad("Leaf", own.surface_get_material(k).resource_name))
	return m
## How far one was bent by hands, or by whatever flew into it, past what warmth does to it: most are as they were made.
static func _bent(k: int) -> float: var luck := RandomNumberGenerator.new(); luck.seed = 7000 + k; return luck.randf_range(0.3, 1.0) if luck.randf() < 0.18 else luck.randf_range(-0.06, 0.10)
## Where one of them is held. There is none where a hoop goes round, and here and there one has gone. No two were cut to one length.
static func _leaf(k: int) -> Transform3D:
	var side := -1.0 if k < LEAVES else 1.0; var x := (float(k % LEAVES) + 0.5) / LEAVES * MillRing.LONG - MillRing.LONG * 0.5; var luck := RandomNumberGenerator.new(); luck.seed = 1900 + k; x += luck.randf_range(-0.3, 0.3); var gone := absf(x - roundf(x / MillRingLook.BAY) * MillRingLook.BAY) < 0.82 or luck.randf() < 0.13; var knocked := 5.0 if _bent(k) > 0.2 else 1.0; var own := Basis(Vector3.UP, luck.randf_range(-0.07, 0.07) * knocked) * Basis(Vector3.BACK, luck.randf_range(-0.03, 0.03) * knocked) * Basis.from_scale(Vector3(luck.randf_range(0.65, 1.3), 1.0, luck.randf_range(0.60, 1.08)))
	return Transform3D(Basis(Vector3.RIGHT, -0.7 * side - 0.25), Vector3.ZERO) * Transform3D(Basis.from_scale(Vector3.ONE * 0.001) if gone else own, Vector3(x, 3.945, 0))


## Hundreds of stones on wires, to one side of the way one goes. The wires are stretched between two looms; those pull at one another by them, and are
## held apart by what they are stayed to: one to the ring, the other to the beam and the keel of the house.
static func yard(look: MillRingLook, solid: bool) -> void:
	var a: Vector3 = MillGate.WIRE[0]; var b: Vector3 = MillGate.WIRE[1]; var d := (b - a).normalized(); var side := Vector3.UP.cross(d).normalized(); var up := d.cross(side); var luck := RandomNumberGenerator.new(); luck.seed = 41
	for i in ROWS.x: for j in ROWS.y:
		var off := side * ((i - ROWS.x * 0.5 + 0.5) * APART.x + ASIDE) + up * (j - ROWS.y * 0.5 + 0.5) * APART.y; var from := a + off + d * LOOMS.x; var to := b + off - d * LOOMS.y
		look.wire(from, to, 0.008); var n := int(from.distance_to(to) / EACH); var all: Array[Transform3D] = []; var body: StaticBody3D; if solid: body = StaticBody3D.new(); body.collision_mask = 0; look.on.add_child(body)
		for k in n:
			# It is threaded, so it can turn about the wire and no other way.
			var wide := luck.randf_range(0.28, 0.62); var turn := Vector3(luck.randf(), luck.randf(), luck.randf()) * TAU; var at := Transform3D((Basis(d, side.cross(d), side) * Basis(Vector3.RIGHT, turn.x)).orthonormalized().scaled_local(Vector3(wide, wide * luck.randf_range(0.7, 1.0), wide * luck.randf_range(0.8, 1.2))), from.lerp(to, (k + luck.randf_range(0.2, 0.8)) / n)); all.append(at)
			if not solid: continue
			var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = wide * 0.55; c.shape = s; c.position = at.origin; body.add_child(c)
		look.strung(all, solid and Geometry3D.get_closest_point_to_segment(from.lerp(to, 0.5), a, b).distance_to(from.lerp(to, 0.5)) < CLOSE)
	var beam := Vector3(MillRingLook.BEAM.from, MillRingLook.BEAM.at.x, MillRingLook.BEAM.at.y); var far := beam + Vector3(MillRingLook.GIRDER * MillRingLook.BEAM.many, 0, 0); var rail := Vector3(0, MillRing.OFF, MillRingLook.RAIL + 0.3); var one := MillRing.length(0); var next := MillRing.length(1)
	look.loom(_loom(true), ROWS, APART, {Vector2(-1, -1): Vector3(-5.2, -1.9, 8.6), Vector2(-1, 1): beam, Vector2(1, -1): Vector3(5.2, -1.9, 8.6), Vector2(1, 1): far})
	look.loom(_loom(false), ROWS, APART, {Vector2(-1, -1): one * (rail - Vector3(MillRingLook.BAY, 0, 0)), Vector2(-1, 1): one * rail, Vector2(1, -1): next * (rail - Vector3(MillRingLook.BAY * 2.0, 0, 0)), Vector2(1, 1): next * (rail - Vector3(MillRingLook.BAY, 0, 0))})
	var h := MillRing.length(MillRing.MANY - 1) * Vector3(20, -7.0, -11.0); look.net([h, h + Vector3(-9, 1, -11), h + Vector3(-11, 11, -9), h + Vector3(-2, 12, 1)])


## Where a loom stands: the one by the house, or the one by the ring. Its middle; x and y are the ways the rows lie.
static func _loom(first: bool) -> Transform3D:
	var a: Vector3 = MillGate.WIRE[0]; var b: Vector3 = MillGate.WIRE[1]; var d := (b - a).normalized(); var side := Vector3.UP.cross(d).normalized(); var up := d.cross(side)
	return Transform3D(Basis(side, up, d), (a + d * LOOMS.x if first else b - d * LOOMS.y) + side * ASIDE)


## What sits on the strap, and how far along it, 0 to 1. They go with it, however it lies.
const ON_STRAP := {"Splice": 0.062, "Clamp": 0.107}
var _worn: Array[MeshInstance3D] = []


## Drawn hard between its jaws, or standing in the slow curves of something that nothing pulls at. `loose`: the near end has been let go of.
func _lay_strap(slack: float, loose := 0.0) -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var many := 150; var sides := 14; var c := MillRing.CLAMP; var at := func(u: float) -> Vector3: var free := loose * pow(1.0 - u, 14.0); return Vector3(lerpf(c.x + 0.16, -c.x - 0.16, u) + free * 0.55, c.y + slack * sin(u * PI) * (sin(u * 9.0) * 0.8 - 0.3) + free * 0.42, c.z - slack * sin(u * PI) * (0.9 + sin(u * 13.0 + 1.0) * 0.5) - free * 0.60)
	for k in many + 1:
		var u := float(k) / many; var p: Vector3 = at.call(u); var d := ((at.call(minf(1.0, u + 0.004)) as Vector3) - (at.call(maxf(0.0, u - 0.004)) as Vector3)).normalized(); var x := d.cross(Vector3.UP).normalized(); var y := x.cross(d); var bound := 0.012 if k % 10 == 5 or k < 2 or k > many - 2 else 0.0
		for j in sides + 1: var a := TAU * j / sides; var n := x * cos(a) + y * sin(a); s.set_normal(n); s.set_color(Color(1, 0, 0.3 if bound > 0.0 else 0.6)); s.set_uv(Vector2.ZERO); s.set_uv2(Vector2(0.82 * j / sides, u * 78.5)); s.add_vertex(p + n * (0.13 + bound))
	for k in many: for j in sides: var i := k * (sides + 1) + j; for q: int in [i, i + 1, i + sides + 2, i, i + sides + 2, i + sides + 1]: s.add_index(q)
	s.generate_tangents(); _strap.mesh = s.commit()
	for i in _worn.size(): var u: float = ON_STRAP.values()[i]; var d := ((at.call(u + 0.004) as Vector3) - (at.call(u - 0.004) as Vector3)).normalized(); var x := d.cross(Vector3.UP).normalized(); _worn[i].transform = Transform3D(Basis(d, x.cross(d), d.cross(x.cross(d))), at.call(u))


# --- as it is lived in ------------------------------------------------------------------------------

func step(dt: float) -> void:
	if not _built: return
	var r := rules(); _bar.position = r.plate(); _tells = maxf(0.0, _tells - dt)
	# Whoever presses against the plate the right way leans on it.
	var b := game.body; if _tells > 0.0 or r.out() or game.sim.acting >= game.sim.about.size(): return
	for k in b.get_slide_collision_count():
		if b.get_slide_collision(k).get_collider() == _bar and b.get_slide_collision(k).get_normal().x < -0.7: _tells = TOLD; game.ask("lean", []); return


func offers() -> Array: return [["unstrap", MillGate.AT + MillRing.HANDLE, 0.34]] if _built and rules().strap else []


func show_as(dt: float) -> void:
	if not _built: return
	star(_star, MillRingLook.looks(game.sim.forty.wide, maxf(0.0, game.arch.freed))); for p: ShaderMaterial in [_look.far_paint, _look.lump()]: p.set_shader_parameter("way_light", MillRingLook.shines(game.sim.forty.wide))
	var r := rules(); var foot := MillRing.length(0); MillRingLook.star_turned(_star, game.camera.global_position); _look.parted(game.camera.global_position - MillGate.AT)
	if absf(r.along - _out) > 0.0005: _out = r.along; _draw_out(foot, MillRing.FROM_X + r.along, r.shade())
	if absf(r.kelvin - _was) > 0.2:
		_was = r.kelvin; for k in LEAVES * 2: var u := float(k % LEAVES) / LEAVES; var t := lerpf(STANDS_AT.x, STANDS_AT.y, u); _leaves.multimesh.set_instance_custom_data(k, Color(lerpf(LIES, STANDS, smoothstep(t - 4.0, t + 4.0, r.kelvin)) + _bent(k), 0, 0, 0))
	var want := 1.0 if r.cold() else 0.0; var off := 0.0 if r.strap else 1.0
	if _slack != want or _loose != off: _slack = move_toward(_slack, want, dt * 0.12); _loose = move_toward(_loose, off, dt * 0.35); _lay_strap(smoothstep(0.0, 1.0, _slack), smoothstep(0.0, 1.0, _loose))


## The blind goes with its bar, `x` along the twelfth, and what is left of it is on the roller.
func _draw_out(foot: Transform3D, x: float, shade: float) -> void:
	for k in _breadths.size(): var mid := x - MillRingLook.PANEL * (k + 0.5); _breadths[k].transform = foot * Transform3D(Basis.IDENTITY, Vector3(mid, 0, 0)); _breadths[k].visible = mid + MillRingLook.PANEL * 0.5 > MillRingLook.ENDS
	var wound := sqrt(maxf(0.35 * 0.35, 1.1 * 1.1 * (1.0 - shade * 0.9))); _roll.transform = foot * Transform3D(Basis(Vector3.BACK, -_out * 1.5) * Basis.from_scale(Vector3(wound, wound, 1)), Vector3(MillRingLook.ROLLER, MillRing.OFF, 0)); MillRingLook.near().tell("out_to", maxf(MillRingLook.ENDS, x)); for m in _cloth: m.set_shader_parameter("out_to", maxf(MillRingLook.ENDS, x))
	(_strap.material_override as ShaderMaterial).set_shader_parameter("out_to", maxf(MillRingLook.ENDS, x)); _look.far_paint.set_shader_parameter("out_share", shade)
