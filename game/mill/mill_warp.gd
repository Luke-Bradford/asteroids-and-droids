class_name MillWarp
extends Node3D
## The boat's line while she hauls herself in on it: straight from the post by the lock to the ring under her hatch, and past her rollers a long loose
## end that goes out behind her. The same line as hangs slack on other days (MillDray), with the same torn lengths of skin on it: one can count them in.

## From the middle of its pinch, which way the loose end leaves her, and how it wanders after that.
const DOWN := 2.6
const STEP := 0.30
## Where along it the skin is left, to so many metres.
const EVERY := 32.0
const LONG := MillTender.LONG

var _taut := Node3D.new()
var _loose := Node3D.new()
var _paints: Array[ShaderMaterial] = [] # taut line, taut skin, loose line, loose skin
var _beads := MultiMesh.new()
var _path: Array[Vector3] = []
var _hauled := -1.0
var _slack := 0.0
var _now := 0.0
const SWAYS := 0.35
## From so far before the ring it is bent round it: runs.gdshaderinc's.
const BENDS := 0.30
## Where the last turn on the post ends (tools/blender/tender.py, `bollard`), and which way it points there.
const TURN := Vector3(-0.03, -0.039, -0.505)
const TURNS_TO := Vector3(0.38, 0, 0)


## Which lengths of it have their skin: from, to.
static func skins() -> Array[Vector2]:
	var r := RandomNumberGenerator.new(); r.seed = 61; for k in 3: r.randf()
	var out: Array[Vector2] = []; var t := 0.0
	while t < LONG - 1.6: var to := minf(LONG - 1.4, t + r.randf_range(0.9, 3.8)); out.append(Vector2(t, to)); t = to + r.randf_range(0.5, 2.0 + 6.0 * sin(PI * minf(1.0, t / LONG)))
	return out


func _init() -> void:
	add_child(_taut); add_child(_loose); var bits := Image.create(int(LONG * EVERY), 1, false, Image.FORMAT_R8)
	for s in skins(): for k in range(int(s.x * EVERY), int(s.y * EVERY)): bits.set_pixel(k, 0, Color.WHITE)
	var there := ImageTexture.create_from_image(bits); var straight: Array[Vector3] = []; for k in 30: straight.append(Vector3(0, k * 0.04, 0))
	for k in range(2, int(LONG / 0.6) + 1): straight.append(Vector3(0, k * 0.6, 0))
	_path = _wander(); var fine: Array[Vector3] = []; for k in 20: fine.append(Vector3.DOWN * (k * 0.03))
	fine.append_array(_path.slice(2)); for lot: Array in [[_taut, straight], [_loose, fine]]:
		for thick: float in [MillDray.CORE, MillDray.SKIN]:
			var p := ShaderMaterial.new(); p.shader = load("res://mill/rope.gdshader" if thick == MillDray.CORE else "res://mill/rope_skin.gdshader"); _paints.append(p); if thick == MillDray.CORE: p.set_shader_parameter("fresh", Vector3(0.100, 0.086, 0.064)); p.set_shader_parameter("bleached", Vector3(0.270, 0.240, 0.185)); p.set_shader_parameter("thrown_at", 0.20) # drawn through her rollers it is wrung clean
			if thick == MillDray.SKIN: p.set_shader_parameter("skinned", there); p.set_shader_parameter("all_", LONG); p.set_shader_parameter("age", load("res://assets/marks/age.png")); p.set_shader_parameter("nor", load("res://assets/textures/Rubber004/nor.jpg"))
			var m := MillDray.round_(lot[1], func(a: float, t: float, _k: int) -> float: return thick + (MillDray._bulge(a, t) if thick == MillDray.CORE else 0.004 * sin(t * 2.7)), MillDray._flat, p, 0.0); m.extra_cull_margin = 6.0; (lot[0] as Node3D).add_child(m)
	for k in [2, 3]: _paints[k].set_shader_parameter("sways", SWAYS)
	_beads.transform_format = MultiMesh.TRANSFORM_3D; _beads.mesh = MillDray.bead(); _beads.instance_count = int(LONG / MillDray.BEADS); var i := MultiMeshInstance3D.new(); i.multimesh = _beads; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.custom_aabb = AABB(Vector3.ONE * -260.0, Vector3.ONE * 520.0); add_child(i); i.top_level = true


## Down out of the rollers, in under her tanks and away, and then wherever it was let go of: long bends, none like the last.
func _wander() -> Array[Vector3]:
	var out: Array[Vector3] = [Vector3.ZERO]; var p := Vector3.ZERO; var s := 0.0
	while s < LONG:
		var u := smoothstep(DOWN - 1.6, DOWN + 2.6, s); var far := smoothstep(6.0, 40.0, s); var yaw := far * (0.95 * sin(s / 13.0) + 0.42 * sin(s / 7.9 + 1.0)); var lift := far * (0.42 * sin(s / 9.0 + 0.8) - 0.10)
		var d := Vector3.DOWN.slerp(Vector3(cos(yaw) * cos(lift), sin(lift), sin(yaw) * cos(lift)), u).normalized(); p += d * STEP; s += STEP; out.append(p)
	return out


## As in runs.gdshaderinc.
func _sway(s: float) -> Vector3: return Vector3(sin(s * 0.11 - _now * 0.21), 0.7 * sin(s * 0.083 + 1.7 + _now * 0.16), sin(s * 0.137 + 0.6 + _now * 0.13)) * SWAYS * smoothstep(2.0, 60.0, s)


## Hauled in so far that its ring is at `ring`, `line` from the post. `idle`: nobody holds that end any longer.
func lies(ring: Vector3, idle: float, dt: float) -> void:
	_now += dt; for k in [2, 3]: _paints[k].set_shader_parameter("now", _now)
	var d := ring - MillTender.FROM; var long := d.length(); _taut.transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), MillTender.FROM); _loose.position = ring
	var hangs := Vector3(0.6, -0.5, 0.4) * idle
	if not (is_equal_approx(long, _hauled) and is_equal_approx(idle, _slack)): _tell(long, idle, _taut.basis.inverse() * hangs)
	for k in _beads.instance_count:
		var m := (k + 0.6) * MillDray.BEADS; var way := d / long; var at := MillTender.FROM + way * m + hangs * sin(PI * minf(1.0, m / long))
		if m > long - BENDS: var s := m - long + BENDS; var j := clampi(int(s / STEP), 0, _path.size() - 2); way = (_path[j + 1] - _path[j]).normalized(); at = ring + _path[j].lerp(_path[j + 1], fposmod(s / STEP, 1.0)) + _sway(s)
		_beads.set_instance_transform(k, Transform3D(Basis(Quaternion(Vector3.UP, way)), at))


## Where it goes through an upright plane so far out from the ship: the place.
func through(x: float) -> Vector3:
	var way := _taut.basis.y; var t := (x - MillTender.FROM.x) / way.x; return MillTender.FROM + way * t + Vector3(0, -0.5, 0) * _slack * sin(PI * t / _hauled)


func _tell(long: float, idle: float, sag: Vector3) -> void:
	_hauled = long; _slack = idle
	var to := _taut.basis.inverse(); for k in 2: _paints[k].set_shader_parameter("turn_at", to * TURN); _paints[k].set_shader_parameter("turn_way", to * TURNS_TO)
	for k in 2: _paints[k].set_shader_parameter("shown", Vector2(0.0, long - BENDS)); _paints[k].set_shader_parameter("long_", long); _paints[k].set_shader_parameter("sags", sag)
	# One line, though it is two pieces: a strand of the one goes on in the other.
	var way := _taut.basis.y; var after := Basis(Quaternion(Vector3.DOWN, way)); var strand := _taut.basis * Vector3.FORWARD; var turn := atan2(strand.dot(after.x), strand.dot(after.z)) / TAU
	for k in [2, 3]: _paints[k].set_shader_parameter("comes", way); _paints[k].set_shader_parameter("round_by", -turn); _paints[k].set_shader_parameter("slid", long - BENDS); _paints[k].set_shader_parameter("shown", Vector2(0.0, LONG))
