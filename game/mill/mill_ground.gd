class_name MillGround
extends RefCounted
## The rock the ship is clamped to, worked out from nothing but numbers: the floor of the cut beside the
## hull, the benched wall beyond it, the tongue that came in through the breach, and what is inside.
## Everywhere here is in the hall's own space.

const CELL := 0.5
const LOW := Vector3(5.0, -12.0, 0.0)
const SIZE := Vector3i(113, 81, 145)
const MIDDLE := LOW + Vector3(112, 80, 144) * 0.5 * CELL
## Where the hull's outer face is.
const HULL := 22.6
## The port and the breach, along the hall.
const PORT := 20.0
const TONGUE := 44.0
## The drift the crew cut, and where it ends.
const DRIFT: Array[Vector3] = [Vector3(35.0, 1.5, 30.0), Vector3(43.0, 1.5, 32.0), Vector3(50.0, 1.4, 37.5)]
const CHAMBER := Vector3(52.0, 1.7, 39.0)
## What something else dug on from there: too narrow for a walker, and not made with a drill.
const BURROW: Array[Vector3] = [Vector3(52.0, 3.0, 42.0), Vector3(50.0, 5.4, 49.0), Vector3(44.0, 7.2, 54.5), Vector3(35.0, 7.6, 57.0)]
## The ground under each claw.
const JAWS: Array[Vector3] = [Vector3(36.8, 5.9, 32.0), Vector3(36.8, 6.5, 60.0)]
const GEODE := Vector3(51.0, -5.0, 28.0)
const ORES: Array[String] = ["", "OreIron", "OreCopper", "OreIce"]

var _lumps := _noise(4101, 0.036, 3)
var _grit := _noise(4102, 0.17, 3)
var _veins := _noise(4103, 0.050, 2)
var _which := _noise(4104, 0.030, 1)
var _cold := _noise(4105, 0.085, 2)
## Slabs that broke off the front of it on the way in: where, which way they lean, half their size.
const SHARDS := [
	[Vector3(15.3, 1.3, 42.3), Vector3(0.35, 0.5, 0.62), Vector3(1.5, 1.7, 0.75)], [Vector3(14.6, 0.7, 45.3), Vector3(-0.3, -0.7, -0.5), Vector3(1.3, 1.25, 0.7)],
	[Vector3(16.4, 2.9, 45.0), Vector3(0.5, 0.2, -0.75), Vector3(1.7, 0.7, 1.3)], [Vector3(16.6, 3.4, 42.7), Vector3(-0.35, 0.9, 0.35), Vector3(1.2, 0.8, 1.4)],
	[Vector3(13.0, 0.25, 43.4), Vector3(0.2, 1.1, 0.3), Vector3(0.75, 0.5, 0.6)], [Vector3(15.6, 0.4, 47.2), Vector3(0.6, 0.2, 0.2), Vector3(0.9, 0.55, 0.7)],
	[Vector3(26.5, 1.4, 41.0), Vector3(0.2, 0.4, -0.6), Vector3(1.9, 2.0, 0.8)], [Vector3(27.2, 2.6, 47.6), Vector3(0.4, -0.5, 0.5), Vector3(1.6, 1.9, 0.9)]]
var _lean: Array = SHARDS.map(func(s: Array) -> Basis: return Basis.from_euler(s[1]).inverse())
var _blocks := _broken(4106)


static func _noise(s: int, f: float, octaves: int) -> FastNoiseLite:
	var n := FastNoiseLite.new(); n.seed = s; n.frequency = f; n.fractal_octaves = octaves; n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; return n


## How stone breaks: into blocks, with a step from one to the next.
static func _broken(s: int) -> FastNoiseLite:
	var n := _noise(s, 0.13, 2); n.noise_type = FastNoiseLite.TYPE_CELLULAR; n.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE; n.cellular_distance_function = FastNoiseLite.DISTANCE_MANHATTAN; n.cellular_jitter = 0.9; n.fractal_gain = 0.45; return n


static func make() -> VoxelRock:
	var r := VoxelRock.blank(SIZE, CELL); var g := MillGround.new(); var slabs: Array = []; slabs.resize(SIZE.z)
	var task := WorkerThreadPool.add_group_task(func(z: int) -> void: slabs[z] = g._slab(z), SIZE.z); WorkerThreadPool.wait_for_group_task_completion(task)
	for s: Array in slabs: r.depth.append_array(s[0]); r.ore.append_array(s[1])
	return r


func _slab(z: int) -> Array:
	var d := PackedFloat32Array(); var o := PackedByteArray(); d.resize(SIZE.x * SIZE.y); o.resize(SIZE.x * SIZE.y); var i := 0
	for y in SIZE.y:
		for x in SIZE.x:
			var p := LOW + Vector3(x, y, z) * CELL; d[i] = depth(p)
			if d[i] > -1.5: o[i] = ore(p)
			i += 1
	return [d, o]


## How high the floor of the cut lies.
func floor_at(x: float, z: float) -> float:
	var y := -0.42 + 0.75 * _grit.get_noise_2d(x * 0.55, z * 0.55) + 1.5 * smoothstep(33.0, 38.0, x) * (0.6 + _lumps.get_noise_2d(x, z))
	# A trodden way from the port to the drift, and rubble heaped at either end.
	var trod := smoothstep(4.0, 1.6, absf(z - lerpf(PORT, DRIFT[0].z, smoothstep(26.0, 35.0, x)))); y = lerpf(y, -0.38 + 0.10 * _grit.get_noise_2d(x, z), trod)
	return y + 15.0 * exp(-pow((z + 1.0) / 7.0, 2.0)) + 15.0 * exp(-pow((z - 74.0) / 7.5, 2.0)) - 0.006 * pow(maxf(0.0, absf(z - 36.0) - 46.0), 2.0)


## How far in the wall stands: cut in steps, each set back from the last.
func wall_at(y: float, z: float) -> float:
	var b := maxf(0.0, y - 0.8) / 5.2; var x := 37.0 + 2.1 * (floorf(b) + smoothstep(0.72, 1.0, b - floorf(b))); return x + 0.0035 * (pow(maxf(0.0, y - 24.0), 2.0) + pow(maxf(0.0, absf(z - 36.0) - 40.0), 2.0))


static func _run(p: Vector3, way: Array[Vector3]) -> float:
	var least := INF
	for k in way.size() - 1: least = minf(least, p.distance_to(Geometry3D.get_closest_point_to_segment(p, way[k], way[k + 1])))
	return least


## Metres inside the rock; below zero is empty.
func depth(p: Vector3) -> float:
	var big := _lumps.get_noise_3dv(p); var fine := _grit.get_noise_3dv(p)
	var d := maxf(floor_at(p.x, p.z) - p.y, (p.x - wall_at(p.y, p.z)) * 0.92 + 4.2 * big + 0.9 * fine + 1.15 * _blocks.get_noise_3dv(Vector3(p.x, p.y * 1.5, p.z)))
	# Where the jaws have hold of it.
	for j in JAWS: if absf(p.z - j.z) < 8.0 and p.y > 0.0 and p.y < 16.0 and p.x > 26.0: d = maxf(d, 2.3 - p.distance_to(Geometry3D.get_closest_point_to_segment(p, j, j + Vector3(12, -1.5, 0))) + 0.6 * fine + 0.5 * _blocks.get_noise_3dv(p))
	# The tongue: what pushed in when the ship came down on it.
	if absf(p.z - TONGUE) < 9.0 and p.x < 40.0 and p.y < 12.0:
		var a := Vector3(33.0, 0.4, 45.5); var b := Vector3(17.6, 0.7, 43.8); var q := Geometry3D.get_closest_point_to_segment(p, a, b); d = maxf(d, lerpf(3.55, 4.6, clampf((q.x - 17.6) / 15.0, 0.0, 1.0)) - p.distance_to(q) + 0.75 * fine + 0.5 * big + 0.9 * _blocks.get_noise_3dv(Vector3(p.x, p.y * 1.3, p.z) * 1.5))
		for k in SHARDS.size(): d = maxf(d, _shard(p, SHARDS[k], _lean[k]))
		# What it shed on the way in lies round its foot.
		if p.x < HULL: var off := Vector2(p.x - q.x, p.z - q.z).length() - 3.0; d = maxf(d, (0.95 - 0.46 * off + 0.55 * fine + 0.35 * _blocks.get_noise_3dv(p * 2.2) - p.y) * 0.85)
	# The hull keeps the rest out.
	if p.x < HULL + 2.5:
		var out := p.x - HULL
		if p.y > -1.8 or p.x > HULL: out = maxf(out, minf(lerpf(6.0, 3.3, smoothstep(16.6, 18.6, p.x)) - absf(p.z - TONGUE), 5.9 - p.y))
		d = minf(d, out)
	if p.x < 33.0 or p.z < 14.0: return d
	# What has been dug: flat underfoot where the crew did it.
	d = minf(d, maxf(_run(p, DRIFT) - 1.95 + 0.35 * fine, -0.35 - p.y))
	var c := (p - CHAMBER) / Vector3(5.0, 3.6, 4.6); d = minf(d, maxf((c.length() - 1.0) * 3.8 + 0.8 * fine, -0.45 - p.y))
	d = minf(d, _run(p, BURROW) - 0.66 + 0.10 * fine); return minf(d, p.distance_to(GEODE) - 2.3 + 0.5 * fine)


## How far inside one slab: flat faces, with the corners knocked off.
func _shard(p: Vector3, s: Array, lean: Basis) -> float:
	var q: Vector3 = (lean * (p - (s[0] as Vector3))).abs() - (s[2] as Vector3); return -maxf(maxf(q.x, maxf(q.y, q.z)), (q.x + q.y + q.z) * 0.577 + 0.62)


## What it is made of there: a place in ORES.
func ore(p: Vector3) -> int:
	if p.distance_to(GEODE) < 3.5: return 3
	var v := absf(_veins.get_noise_3dv(p)); var near := smoothstep(14.0, 4.0, p.distance_to(CHAMBER))
	if v < 0.034 + 0.05 * near: return 1 if _which.get_noise_3dv(p) > -0.02 else 2
	return 3 if _cold.get_noise_3dv(p) > 0.62 - 0.004 * maxf(0.0, -p.y) else 0
