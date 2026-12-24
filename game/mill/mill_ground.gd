class_name MillGround
extends RefCounted
## What an asteroid is, worked out from nothing but numbers: its shape, its scars, and what runs through it. One of these for
## each rock in MillBelt.ROCKS. Everywhere here is in the rock's own space, in metres from its middle.

const CELL := 1.0
## How far the grid reaches past what the rock calls its size.
const ROOM := 1.36
## Of the ship, in the hall's own space: where the hull's outer face is, and the port and the throat along it.
const HULL := 22.0
const PORT := 20.0
const MOUTH := 44.0
const ORES: Array[String] = ["", "OreIron", "OreCopper", "OreIce"]

var _size: float
var _copper: float
var _rich: float
var _ice: float
var _long: Vector3
var _turn: Basis
var _lumps: FastNoiseLite
var _slabs: FastNoiseLite
var _blocks: FastNoiseLite
var _grit: FastNoiseLite
var _veins: FastNoiseLite
var _which: FastNoiseLite
var _cold: FastNoiseLite
## Faces where a piece of it was once struck off, and bowls where something hit it: middle and radius.
var _faces: Array[Plane] = []
var _bowls: Array[Vector4] = []


func _init(rock: Dictionary) -> void:
	_size = rock.size; _copper = rock.copper; _rich = rock.rich; _ice = rock.ice; var s: int = rock.seed; var rng := RandomNumberGenerator.new(); rng.seed = s
	_lumps = _noise(s, 0.85 / _size, 3); _slabs = _broken(s + 1, 2.6 / _size); _blocks = _broken(s + 2, 0.17); _grit = _noise(s + 3, 0.16, 3); _veins = _noise(s + 4, 0.030, 2); _which = _noise(s + 5, 0.018, 1); _cold = _noise(s + 6, 0.040, 2)
	_long = Vector3(rng.randf_range(0.98, 1.12), rng.randf_range(0.62, 0.80), rng.randf_range(0.80, 0.98)); _turn = Basis.from_euler(Vector3(rng.randf_range(-0.5, 0.5), rng.randf() * TAU, rng.randf_range(-0.6, 0.6)))
	for k in 6: _faces.append(Plane(_way(rng), _size * rng.randf_range(0.60, 0.84)))
	for k in rng.randi_range(7, 11): var wide := _size * 0.52 * pow(rng.randf(), 1.7) + 2.5; var at := _way(rng) * (_size * 0.80 + wide * 0.52); _bowls.append(Vector4(at.x, at.y, at.z, wide))


static func _way(rng: RandomNumberGenerator) -> Vector3: return Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized()


static func _noise(s: int, f: float, octaves: int) -> FastNoiseLite:
	var n := FastNoiseLite.new(); n.seed = s; n.frequency = f; n.fractal_octaves = octaves; n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; return n


## How stone breaks: into blocks, with a step from one to the next.
static func _broken(s: int, f: float) -> FastNoiseLite:
	var n := _noise(s, f, 2); n.noise_type = FastNoiseLite.TYPE_CELLULAR; n.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE; n.cellular_distance_function = FastNoiseLite.DISTANCE_MANHATTAN; n.cellular_jitter = 0.9; n.fractal_gain = 0.45; return n


## A rock whole. `each` is how fine: CELL to be cut, more to be seen from far off. About a second for a fine one, on as many
## threads as there are; `quietly` leaves most of them to whoever else wants them.
static func make(k: int, each := CELL, quietly := false) -> VoxelRock:
	var g := MillGround.new(MillBelt.ROCKS[k]); var n := ceili(g._size * ROOM * 2.0 / each) + 1; var r := VoxelRock.blank(Vector3i(n, n, n), each); r.radius = g._size; var slabs: Array = []; slabs.resize(n)
	var slab := func(z: int) -> void: slabs[z] = g._slab(z, r)
	if quietly: for z in n: slab.call(z)
	else: WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(slab, n))
	for s: Array in slabs: r.depth.append_array(s[0]); r.ore.append_array(s[1])
	r.lone(); return r


func _slab(z: int, r: VoxelRock) -> Array:
	var d := PackedFloat32Array(); var o := PackedByteArray(); var n := r.wide.x; d.resize(n * n); o.resize(n * n); var i := 0
	for y in n:
		for x in n:
			var p := (Vector3(x, y, z) - r._half) * r.cell; d[i] = depth(p)
			if d[i] > -1.5 * r.cell: o[i] = ore(p)
			i += 1
	return [d, o]


## Metres inside the rock; below zero is empty.
func depth(p: Vector3) -> float:
	var d := _size - (_turn * p / _long).length(); if d < -_size * 0.36: return d
	d += 0.30 * _size * _lumps.get_noise_3dv(p); for f in _faces: d = minf(d, f.d - f.normal.dot(p) + 1.6 * _grit.get_noise_3dv(p * 0.4))
	d += 0.085 * _size * _slabs.get_noise_3dv(p) + 1.0 * _blocks.get_noise_3dv(p) + 0.9 * _grit.get_noise_3dv(p)
	for b in _bowls:
		var gap := Vector3(p.x - b.x, p.y - b.y, p.z - b.z).length() - b.w; d = minf(d, gap)
		if gap < b.w * 0.4: d += 0.10 * b.w * exp(-pow(gap / (b.w * 0.16), 2.0))
	return d


## What it is made of there: a place in ORES. Ore lies in sheets where the noise crosses its middle, so a vein can be followed.
func ore(p: Vector3) -> int:
	if absf(_veins.get_noise_3dv(p)) < 0.022 + 0.045 * _rich: return 2 if 0.5 + 1.1 * _which.get_noise_3dv(p) < _copper else 1
	return 3 if _cold.get_noise_3dv(p) > 0.62 - 0.40 * _ice else 0
