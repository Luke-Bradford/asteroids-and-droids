class_name WorksArms
extends Node3D
## The player's own limbs, as seen from behind its eyes. They reach for whatever is being
## worked on, hold what is being fitted, and carry the end of a cable.

const UPPER := 0.36
const OWN := 1 << 9
const FORE := 0.40
var kind := ""
var busy := 0.0
var _arms: Array[Dictionary] = []
var _held: Node3D
var _held_what := ""
var _beam: MeshInstance3D
var _sparks: GPUParticles3D
var _flash: OmniLight3D
var _clock := 0.0
var _sway := Vector3.ZERO


func setup(what: String) -> void:
	for c in get_children(): remove_child(c); c.queue_free()
	kind = what; _arms.clear(); _held = null; _held_what = ""
	match kind:
		"repair": _arm(Vector3(0.30, -0.34, -0.02), Vector3(0.21, -0.27, -0.52), 1.0); _arm(Vector3(-0.30, -0.34, -0.02), Vector3(-0.21, -0.27, -0.50), 1.0)
		"welder": _arm(Vector3(0.0, -0.22, 0.0), Vector3(0.10, -0.24, -0.50), 0.85)
		"hauler":
			var b := Batch.new()
			for x: float in [-0.5, 0.5]: b.box(Kit.joint(), Kit.at(x, -0.92, -1.25), Vector3(0.16, 0.08, 1.2), Kit.STEEL, 0.02); b.box(Kit.skin(), Kit.at(x, -0.75, -0.72), Vector3(0.2, 0.5, 0.12), Hull.SAFETY, 0.03)
			b.box(Kit.skin(), Kit.at(0, -0.62, -0.72), Vector3(1.3, 0.12, 0.1), Hull.SAFETY, 0.03); add_child(b.build("Forks", false))
	_beam = Look.beam(Vector3.ZERO, Vector3(0, 0, -1)); _beam.visible = false; add_child(_beam)
	_sparks = GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = Vector3(0, 0.4, 1); m.spread = 60; m.initial_velocity_min = 0.8; m.initial_velocity_max = 4.5; m.gravity = Vector3(0, -6, 0); m.scale_min = 0.4; m.scale_max = 1.4; m.collision_mode = ParticleProcessMaterial.COLLISION_DISABLED
	var ramp := Gradient.new(); ramp.colors = PackedColorArray([Color(1, 0.95, 0.8), Color(1, 0.5, 0.12), Color(0.25, 0.03, 0)]); var tex := GradientTexture1D.new(); tex.gradient = ramp; m.color_ramp = tex
	_sparks.process_material = m; _sparks.amount = 110; _sparks.lifetime = 0.8; _sparks.local_coords = false; _sparks.emitting = false; var bit := BoxMesh.new(); bit.size = Vector3(0.006, 0.006, 0.02); var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.vertex_color_use_as_albedo = true; bm.albedo_color = Color(6, 6, 6); bit.material = bm; _sparks.draw_pass_1 = bit; add_child(_sparks)
	_flash = OmniLight3D.new(); _flash.light_color = Color(0.65, 0.85, 1); _flash.omni_range = 5; _flash.visible = false; add_child(_flash)
	# A little light of its own, falling on nothing else, so the hands are never lost.
	var own := OmniLight3D.new(); own.position = Vector3(0.1, 0.25, -0.1); own.omni_range = 1.6; own.light_energy = 0.8; own.light_specular = 0.25; own.light_color = Color(1, 0.86, 0.68); own.light_cull_mask = OWN; own.light_volumetric_fog_energy = 0.0; add_child(own)
	for part: Node in find_children("*", "GeometryInstance3D", true, false): (part as GeometryInstance3D).layers = OWN


func _arm(shoulder: Vector3, rest: Vector3, s: float) -> void:
	var parts: Array[Node3D] = []
	for k in 2:
		var b := Batch.new(); var long := (UPPER if k == 0 else FORE) * s; var r := 0.042 if k == 0 else 0.032
		b.lathe(Kit.skin(), Kit.at(0, 0, 0, 0, -90), PackedVector2Array([Vector2(r * 0.6, 0.02), Vector2(r, 0.05), Vector2(r * 0.86, long - 0.07), Vector2(r * 0.5, long - 0.03)]), [Color(0.42, 0.40, 0.33), Hull.FRAME * 1.3][k], 12)
		b.cyl(Kit.joint(), Kit.at(0, 0, 0, 0, 0, 90), r * 1.25, r * 2.3, Kit.STEEL * 0.8, 14); b.pipe(Kit.tyre(), PackedVector3Array([Vector3(r * 0.9, r * 0.8, -0.04), Vector3(r * 1.3, r * 1.2, -long * 0.5), Vector3(r * 0.8, r * 0.8, -long + 0.05)]), 0.008, Kit.BLACK * 1.4, 6, 0.05); b.cyl(Kit.joint(), Kit.at(0, -r * 1.05, -long * 0.45, 0, 90), 0.012, long * 0.5, Kit.STEEL * 1.4, 8)
		var n := b.build("Arm", false); add_child(n); parts.append(n)
	var hand := Node3D.new(); add_child(hand); var palm := Batch.new(); palm.cyl(Kit.joint(), Kit.at(0, 0, 0.0, 0, 90), 0.036 * s, 0.05, Kit.STEEL, 14); palm.box(Kit.skin(), Kit.at(0, 0, -0.035), Vector3(0.062, 0.05, 0.045) * s, Hull.FRAME * 1.4, 0.012); hand.add_child(palm.build("Palm", false))
	var fingers: Array[Node3D] = []
	for k in 3:
		var turn := Node3D.new(); turn.position = Vector3(0, 0, -0.05); turn.rotation.z = k * TAU / 3 + PI / 2; hand.add_child(turn); var f := Node3D.new(); f.position = Vector3(0.022 * s, 0, 0); turn.add_child(f); var b := Batch.new(); b.box(Kit.joint(), Kit.at(0.006, 0, -0.03, 14), Vector3(0.014, 0.018, 0.065), Kit.STEEL, 0.004); b.box(Kit.joint(), Kit.at(0.006, 0, -0.082, -18), Vector3(0.012, 0.015, 0.055), Kit.STEEL * 1.2, 0.004); f.add_child(b.build("Finger", false)); fingers.append(f)
	_arms.append({"shoulder": shoulder, "rest": rest, "at": rest, "upper": parts[0], "fore": parts[1], "hand": hand, "fingers": fingers, "grip": 0.4, "s": s})


## Put something in the left hand, or take it away. "" holds nothing.
func hold(what: String) -> void:
	if what == _held_what: return
	_held_what = what
	if _held != null: _held.queue_free(); _held = null
	if what == "" or _arms.is_empty(): return
	_held = Props.part_node(what); _held.position = Vector3(0, 0, -0.10 if what != "can" else -0.12); (_arms.back().hand as Node3D).add_child(_held)


## Where the held thing is in the world, for a cable to hang from.
func hand_at() -> Vector3: return (_arms.back().hand as Node3D).global_position if not _arms.is_empty() else global_position


## `target` is a world point being reached for (INF for none). `cutting` runs the torch at
## it; `turn` is how much the body has moved, which the arms lag behind.
func follow(target: Vector3, cutting: bool, both: bool, pace: float, turn: Vector2, dt: float) -> void:
	_clock += dt; busy = maxf(0.0, busy - dt); _sway = _sway.lerp(Vector3(clampf(turn.x * 1.6, -0.09, 0.09), clampf(-turn.y * 1.6, -0.07, 0.07), 0), minf(1, dt * 9))
	var seen := to_local(target) if target != Vector3.INF else Vector3.INF
	for k in _arms.size():
		var a := _arms[k]; var side := 1.0 if k == 0 else -1.0
		var want: Vector3 = a.rest + _sway + Vector3(sin(_clock * 1.1 + k * 2) * 0.006, sin(_clock * 1.7 + k) * 0.006 + sin(_clock * 9.5 + k * PI) * 0.016 * pace, cos(_clock * 9.5 + k * PI) * 0.03 * pace)
		var reaching := seen != Vector3.INF and seen.z < -0.15 and (k == 0 or both or busy > 0.0)
		if reaching:
			var from: Vector3 = a.shoulder; var to := seen - from; var far: Variant = 0.70 * a.s
			# A torch works from a little way off; a hand goes all the way in.
			want = from + to.normalized() * minf(to.length() - (0.34 if cutting else 0.10), far) + Vector3(0.03 * side, 0, 0)
			if cutting: want += Vector3(sin(_clock * 3.1) * 0.02, cos(_clock * 2.3) * 0.02, 0)
			elif busy > 0.0: want += Vector3(0, sin(_clock * 13.0 + k) * 0.012, sin(_clock * 11.0) * 0.012)
		a.at = (a.at as Vector3).lerp(want, minf(1.0, dt * (8.0 if reaching else 6.0))); _pose(a, side, seen if reaching else Vector3.INF)
		var grip := 0.05 if (k == _arms.size() - 1 and _held != null) else (0.55 if reaching and busy <= 0.0 else (0.12 if busy > 0.0 else 0.35 + sin(_clock * 0.8 + k) * 0.05))
		a.grip = lerpf(a.grip, grip, minf(1, dt * 10))
		for f: Node3D in a.fingers: f.rotation.y = -a.grip
	var on := cutting and seen != Vector3.INF and not _arms.is_empty() and randf() > 0.06
	_beam.visible = on; _sparks.emitting = cutting and seen != Vector3.INF; _flash.visible = on
	if on:
		var tip: Vector3 = (_arms[0].hand as Node3D).position; Look.place_beam(_beam, tip + (seen - tip).normalized() * 0.1, seen, 0.006 + randf() * 0.004); _sparks.position = seen; _flash.position = seen + Vector3(0, 0.1, 0.15); _flash.light_energy = randf_range(0.8, 3.0)


## Two bones from shoulder to hand, elbow dropped and out.
func _pose(a: Dictionary, side: float, look: Vector3) -> void:
	var s: float = a.s; var from: Vector3 = a.shoulder; var to: Vector3 = a.at; var gap := to - from; var l1 := UPPER * s; var l2 := FORE * s; var far := clampf(gap.length(), 0.08, l1 + l2 - 0.002)
	var dir := gap.normalized(); var along := (far * far + l1 * l1 - l2 * l2) / (2.0 * far); var out := sqrt(maxf(0.0, l1 * l1 - along * along)); var hint := Vector3(0.55 * side, -1, 0.1); hint = (hint - dir * hint.dot(dir)).normalized()
	var elbow := from + dir * along + hint * out; to = from + dir * far
	_aim(a.upper, from, elbow); _aim(a.fore, elbow, to); var hand := a.hand as Node3D; _aim(hand, to, look if look != Vector3.INF and look.distance_to(to) > 0.02 else to + (to - elbow).normalized().lerp(Vector3.FORWARD, 0.5))


func _aim(n: Node3D, from: Vector3, to: Vector3) -> void:
	var d := (to - from).normalized(); n.transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT), from)
