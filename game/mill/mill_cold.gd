class_name MillCold
extends Node3D
## The cold end of a drum, where metal is drawn out through a plate as bars. One bar is one of what the mill makes: they all grow
## together, each a little further on than the next, and the longest lets go as the count goes up. The rest is for show and changes nothing.

## Where the dies are, as tools/blender/mill_hall.py makes them: radius and how many. The last ring is copper.
const RINGS: Array[Vector2i] = [Vector2i(446, 24), Vector2i(305, 24)]
const FACE := -6.20
const PROUD := 0.12
## How long a bar gets, how thick an iron one is, and copper beside it. Iron is cast thick and copper thin, as they are ashore.
const LONG := 0.45
const THICK := 0.08
const THIN := 0.62
## The gutters bars roll down by, and how long one takes to the bottom from the top.
const GUTTER: Array[float] = [5.18, 2.72]
const DOWN := 3.4
const LOOSE := 14
var _dies: Array[Vector3] = []
var _bars := MultiMesh.new()
var _frost := ShaderMaterial.new()
var _chance := RandomNumberGenerator.new()
## Which die lets go next, of iron and of copper; how far each metal was; how hot; what is on its way down: [metal, from, time].
var _next: Array[int] = [0, 0]
var _was: Array[float] = [0.0, 0.0]
var _hot: Array[float] = [0.0, 0.0]
var _going: Array[Array] = []
var _order: Array[Array] = [[], []]
var _cold := 0.0
var _still := false
## Is the last metal it drew still dull red, though nobody has set this drum going?
var left_warm := false
## How many bars it has let go since the game began, of iron and of copper.
var dropped: Array[int] = [0, 0]
const LAST := 5
const DULL := 0.42
var _warm := OmniLight3D.new()
var _melt := ShaderMaterial.new()
var _turn := 0.0
signal fell(at: Vector3, metal: int)


static func of(hall: MillHall, k: int) -> MillCold:
	var c := MillCold.new(); hall.add_child(c); c.position = Vector3(MillHall.MILL_X, MillHall.DRUM_UP, MillHall.MILLS[k]); c._chance.seed = 4000 + k; c._make(); return c


func _make() -> void:
	for ring in RINGS.size():
		for k in RINGS[ring].y:
			var a := -PI / 2 + (k + 0.5) * TAU / RINGS[ring].y; var r := RINGS[ring].x * 0.01; _order[1 if ring == RINGS.size() - 1 else 0].append(_dies.size()); _dies.append(Vector3(FACE - PROUD, r * sin(a), r * cos(a)))
	# The next to go is never the one beside the last.
	for list in _order:
		for k in range(list.size() - 1, 0, -1): var j := _chance.randi_range(0, k); var held: int = list[k]; list[k] = list[j]; list[j] = held
	var rod := CylinderMesh.new(); rod.top_radius = THICK * 0.46; rod.bottom_radius = THICK * 0.5; rod.height = 1.0; rod.radial_segments = 12; rod.rings = 6; var m := ShaderMaterial.new(); m.shader = preload("res://mill/bar.gdshader"); rod.material = m
	_bars.transform_format = MultiMesh.TRANSFORM_3D; _bars.use_custom_data = true; _bars.mesh = rod; _bars.instance_count = _dies.size() + LOOSE; _bars.custom_aabb = AABB(Vector3(FACE - 0.8, -6, -6), Vector3(1.2, 12, 12))
	var i := MultiMeshInstance3D.new(); i.multimesh = _bars; i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; i.name = "Bars"; add_child(i)
	for k in 2: _next[k] = _chance.randi_range(0, _order[k].size() - 1)
	for metal in 2: for k in _order[metal]: _bars.set_instance_transform(k, Transform3D(_lie(metal), _dies[k]))
	for k in LOOSE: _bars.set_instance_custom_data(_dies.size() + k, Color(0, 0, 0, 0))
	var plate := CylinderMesh.new(); plate.top_radius = 5.0; plate.bottom_radius = 5.0; plate.height = 0.001; plate.radial_segments = 72; plate.rings = 0; plate.cap_bottom = false; _frost.shader = preload("res://mill/frost.gdshader"); _frost.set_shader_parameter("grain", Hall._dirt()); plate.material = _frost
	var ice := MeshInstance3D.new(); ice.mesh = plate; ice.position.x = FACE - 0.048; ice.rotation.z = PI / 2; ice.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ice.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; ice.name = "Frost"; add_child(ice)
	var eye := CylinderMesh.new(); eye.top_radius = 0.84; eye.bottom_radius = 0.84; eye.height = 0.001; eye.radial_segments = 40; eye.rings = 0; eye.cap_bottom = false; _melt.shader = preload("res://mill/melt.gdshader"); eye.material = _melt; var pool := MeshInstance3D.new(); pool.mesh = eye; pool.position.x = FACE - 0.13; pool.rotation.z = PI / 2; pool.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; pool.name = "Eye"; add_child(pool)
	_warm.position = Vector3(FACE - 1.1, -2.4, 0); _warm.light_color = Color(1.0, 0.44, 0.16); _warm.omni_range = 7.0; _warm.light_specular = 0.2; _warm.visible = false; add_child(_warm); _lengths([0.0, 0.0])


## Nobody has woken this one. Its newest bars say otherwise.
func leave_warm() -> void: left_warm = true; _melt.set_shader_parameter("hot", 0.05); _lengths([0.0, 0.0])


## How far on each metal is with its next one, from 0 to 1; whether the drum is working each; and how cold the plate is.
func show_as(far: Array[float], works: Array[bool], cold: float, dt: float) -> void:
	_cold = move_toward(_cold, cold, dt * 0.05); _frost.set_shader_parameter("cold", _cold)
	for k in 2:
		_hot[k] = move_toward(_hot[k], 1.0 if works[k] else 0.0, dt * (0.5 if works[k] else 0.12))
		if far[k] < _was[k] - 0.25 and works[k]: _let_go(k)
		_was[k] = far[k]
	if _hot[0] + _hot[1] > 0.0 or not _still: _lengths(far); _still = _hot[0] + _hot[1] == 0.0
	_turn = fposmod(_turn + dt * 1.1 * maxf(_hot[0], _hot[1]), TAU * 200.0); _melt.set_shader_parameter("turn", _turn); _melt.set_shader_parameter("hot", maxf(_hot[0], _hot[1])); _warm.light_energy = 1.6 * maxf(_hot[0], _hot[1]); _warm.visible = _warm.light_energy > 0.02; _roll(dt)


func _lengths(far: Array[float]) -> void:
	for metal in 2:
		var many: int = _order[metal].size()
		for k in many:
			var on := (float(posmod(_next[metal] - k - 1, many)) + clampf(far[metal], 0.0, 1.0)) / many; var die: int = _order[metal][k]; var hot := _hot[metal]
			# The shortest are the newest.
			if left_warm and metal == 0 and posmod(_next[metal] - k - 1, many) < LAST: hot = maxf(hot, DULL)
			_bars.set_instance_custom_data(die, Color(0.012 + LONG * on, hot, metal, fposmod(die * 0.618, 1.0)))


## The longest is let go. It drops into the gutter and goes round with it to the bottom.
func _let_go(metal: int) -> void:
	dropped[metal] += 1; var die: int = _order[metal][_next[metal]]; _next[metal] = (_next[metal] + 1) % _order[metal].size()
	if _going.size() < LOOSE: _going.append([metal, _dies[die], 0.0, _hot[metal]])


static func _lie(metal: int) -> Basis: return Basis(Vector3(0, 0, 1), PI / 2) * Basis.from_scale(Vector3(THIN, 1, THIN) if metal == 1 else Vector3.ONE)


func _roll(dt: float) -> void:
	for k in range(_going.size() - 1, -1, -1):
		_going[k][2] += dt
		if _going[k][2] > DOWN: fell.emit(to_global(Vector3(FACE - 0.3, -5.6, 0)), _going[k][0]); _going.remove_at(k)
	for k in LOOSE:
		var i := _dies.size() + k
		if k >= _going.size(): _bars.set_instance_custom_data(i, Color(0, 0, 0, 0)); _bars.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(FACE + 0.3, 0, 0))); continue
		var g: Array = _going[k]; _bars.set_instance_transform(i, Transform3D(_lie(g[0]), _on_way(g[1], g[0], g[2] / DOWN))); _bars.set_instance_custom_data(i, Color(LONG, g[3] * (1.0 - g[2] / DOWN) * 0.8, g[0], 0.4))


## Out to the gutter, round it, quicker the further it goes, and down at the bottom.
func _on_way(from: Vector3, metal: int, t: float) -> Vector3:
	var a := atan2(from.y, from.z); var low := -PI / 2; var turn := wrapf(low - a, -PI, PI); var r := Vector2(from.y, from.z).length(); var out := smoothstep(0.0, 0.16, t); var way := pow(clampf((t - 0.10) / 0.70, 0.0, 1.0), 2.0)
	r = lerpf(r, GUTTER[metal], out); a += turn * way; var at := Vector3(FACE - PROUD - 0.02, r * sin(a), r * cos(a)); at.y = lerpf(at.y, -6.9, pow(clampf((t - 0.80) / 0.20, 0.0, 1.0), 1.5)); return at
