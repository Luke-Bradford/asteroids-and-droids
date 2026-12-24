class_name MillGround
extends RefCounted
## The rock the ship is clamped to, worked out from nothing but numbers: the floor of the cut beside the
## hull, the benched wall beyond it, and what is inside. None of it comes past the ship's skin.
## Everywhere here is in the hall's own space.

const CELL := 0.5
const LOW := Vector3(21.0, -12.0, 0.0)
const SIZE := Vector3i(81, 81, 145)
const MIDDLE := LOW + Vector3(80, 80, 144) * 0.5 * CELL
## Where the hull's outer face is.
const HULL := 22.6
## The port, and the mouth the ship takes its ore in by, along the hall.
const PORT := 20.0
const MOUTH := 44.0
## The drift the crew cut, and where it ends.
const DRIFT: Array[Vector3] = [Vector3(35.0, 1.5, 30.0), Vector3(43.0, 1.5, 32.0), Vector3(50.0, 1.4, 37.5)]
const CHAMBER := Vector3(52.0, 1.7, 39.0)
## What something else dug on from there: too narrow for a walker, and not made with a drill.
const BURROW: Array[Vector3] = [Vector3(52.0, 3.0, 42.0), Vector3(50.0, 5.4, 49.0), Vector3(44.0, 7.2, 54.5), Vector3(35.0, 7.6, 57.0)]
## The ground under each claw.
const JAWS: Array[Vector3] = [Vector3(36.8, 5.9, 32.0), Vector3(36.8, 6.5, 60.0)]
const GEODE := Vector3(51.0, -5.0, 28.0)
## Dirty ice in a cleft high on the face, where the sun never gets. From the ship only the lance reaches it.
const FROST := Vector3(44.6, 16.4, 51.0)
const ORES: Array[String] = ["", "OreIron", "OreCopper", "OreIce"]

var _lumps := _noise(4101, 0.036, 3)
var _grit := _noise(4102, 0.17, 3)
var _veins := _noise(4103, 0.050, 2)
var _which := _noise(4104, 0.030, 1)
var _cold := _noise(4105, 0.085, 2)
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
	# The hull keeps it out.
	if p.x < HULL + 2.5: d = minf(d, p.x - HULL)
	if p.x < 33.0 or p.z < 14.0: return d
	# What has been dug: flat underfoot where the crew did it.
	d = minf(d, maxf(_run(p, DRIFT) - 1.95 + 0.35 * fine, -0.35 - p.y))
	var c := (p - CHAMBER) / Vector3(5.0, 3.6, 4.6); d = minf(d, maxf((c.length() - 1.0) * 3.8 + 0.8 * fine, -0.45 - p.y))
	d = minf(d, _run(p, BURROW) - 0.66 + 0.10 * fine); return minf(d, p.distance_to(GEODE) - 2.3 + 0.5 * fine)


## What it is made of there: a place in ORES.
func ore(p: Vector3) -> int:
	if p.distance_to(GEODE) < 3.5 or ((p - FROST) * Vector3(0.8, 1.15, 0.7)).length() < 2.3 + 1.2 * _grit.get_noise_3dv(p): return 3
	var v := absf(_veins.get_noise_3dv(p)); var near := smoothstep(14.0, 4.0, p.distance_to(CHAMBER))
	if v < 0.034 + 0.05 * near: return 1 if _which.get_noise_3dv(p) > -0.02 else 2
	return 3 if _cold.get_noise_3dv(p) > 0.62 - 0.004 * maxf(0.0, -p.y) else 0
