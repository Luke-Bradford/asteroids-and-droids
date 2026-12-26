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
## What broke off it, or something like it, and came to rest: blocks as big as a droid or a house, part sunk.
var boulders: Array[Boulder] = []

## One of them: its middle, how far it reaches, and the flat faces that shut it in, from its middle.
class Boulder:
	var at := Vector3.ZERO
	var size := 1.0
	var faces: Array[Plane] = []
	## Metres inside it.
	func depth(p: Vector3) -> float:
		var q := p - at; var d := INF
		for f in faces: d = minf(d, f.d - f.normal.dot(q))
		return d


func _init(rock: Dictionary) -> void:
	_size = rock.size; _copper = rock.copper; _rich = rock.rich; _ice = rock.ice; var s: int = rock.seed; var rng := RandomNumberGenerator.new(); rng.seed = s
	_lumps = _noise(s, 0.85 / _size, 3); _slabs = _broken(s + 1, 2.6 / _size); _blocks = _broken(s + 2, 0.17); _grit = _noise(s + 3, 0.16, 3); _veins = _noise(int(rock.get("lode", s + 4)), 0.030, 2); _which = _noise(s + 5, 0.018, 1); _cold = _noise(s + 6, 0.040, 2)
	_long = Vector3(rng.randf_range(0.98, 1.12), rng.randf_range(0.62, 0.80), rng.randf_range(0.80, 0.98)); _turn = Basis.from_euler(Vector3(rng.randf_range(-0.5, 0.5), rng.randf() * TAU, rng.randf_range(-0.6, 0.6)))
	# Stone splits along its joints: three ways across each other, and whatever else has struck it.
	var joints := Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU)
	for k in 16:
		var n := (joints[k % 3] * (1.0 if k % 6 < 3 else -1.0) + _way(rng) * (0.22 if k < 6 else 0.5)).normalized() if k < 9 else _way(rng); _faces.append(Plane(n, _reach(n) * rng.randf_range(0.62, 0.90)))
	for k in rng.randi_range(9, 14): var wide := _size * 0.24 * pow(rng.randf(), 2.0) + 2.2; var way := _way(rng); var at := way * (_skin(way) + wide * 0.70); _bowls.append(Vector4(at.x, at.y, at.z, wide))
	# Many small and few big, as broken things are.
	for k in int(_size * 3.0):
		var b := Boulder.new(); b.size = minf(1.5 * pow(rng.randf() * 0.985 + 0.015, -0.46), _size * 0.26); var way := _way(rng); b.at = way * (_skin(way) + b.size * rng.randf_range(-0.10, 0.30)); b.faces = shard(rng, b.size); boulders.append(b)


## How far the whole of it would reach one way, had nothing been knocked off.
func _reach(n: Vector3) -> float: return _size * (_long * (_turn * n)).length()


## How far out its skin is, one way from its middle.
func _skin(way: Vector3) -> float:
	var lo := _size * 0.2; var hi := lo; while hi < _size * ROOM and depth(way * hi) > 0.0: lo = hi; hi += 1.5
	for k in 5:
		var mid := (lo + hi) * 0.5
		if depth(way * mid) > 0.0: lo = mid
		else: hi = mid
	return lo


## The faces of a broken stone: a few big ones, never two alike.
static func shard(rng: RandomNumberGenerator, size: float) -> Array[Plane]:
	var turn := Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU); var thick := Vector3(1.0, rng.randf_range(0.62, 0.95), rng.randf_range(0.45, 0.80)); var out: Array[Plane] = []
	for k in 13:
		var n := (Vector3.ZERO + ([Vector3.RIGHT, Vector3.UP, Vector3.BACK][k % 3] as Vector3) * (1.0 if k < 3 else -1.0) + _way(rng) * 0.50).normalized() if k < 6 else _way(rng)
		out.append(Plane(turn * n, size * (thick * n).length() * (rng.randf_range(0.70, 0.95) if k < 6 else rng.randf_range(0.74, 1.05))))
	return out


## A stone by itself, a metre from its middle to its farthest, to be drawn many times over.
static func stone(s: int) -> VoxelRock:
	var rng := RandomNumberGenerator.new(); rng.seed = s; var b := Boulder.new(); b.faces = shard(rng, 1.0); var n := 15; var r := VoxelRock.blank(Vector3i(n, n, n), 0.17); r.ore.resize(r.count())
	for z in n: for y in n: for x in n: r.depth.append(b.depth((Vector3(x, y, z) - r._half) * r.cell))
	r.lone(); return r


## The small stuff that lies on it: how each lies and how big. They gather in drifts and leave other places bare. `r` is the rock before
## anybody has cut it, so that they lie the same whoever asks.
func stones(r: VoxelRock) -> Array[Transform3D]:
	var rng := RandomNumberGenerator.new(); rng.seed = int(_size * 100.0) + 7; var out: Array[Transform3D] = []; var tries := int(_size * _size * 11.0)
	for k in tries:
		var way := _way(rng); var size := minf(0.10 * pow(rng.randf() * 0.99 + 0.01, -0.55), 0.95); var luck := rng.randf(); var turn := Basis.from_euler(Vector3(rng.randf(), rng.randf(), rng.randf()) * TAU); var sunk := rng.randf_range(-0.1, 0.35)
		if luck > 0.25 + 1.6 * _cold.get_noise_3dv(way * _size * 1.7) + 0.35: continue
		var far := r.raycast(way * _size * 2.0, -way); if far < 0.0: continue
		var p := way * (_size * 2.0 - far); out.append(Transform3D(turn.scaled(Vector3.ONE * size), p + r.normal_at(p) * size * sunk))
	return out


## Is there still ground under this stone?
static func rests(r: VoxelRock, e: Transform3D) -> bool: return r.depth_at(e.origin) > -0.45 * e.basis.x.length() - 0.12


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
	var high := z * r.cell - r._half.z * r.cell
	for b in boulders:
		if absf(high - b.at.z) > b.size * 1.1: continue
		var lo := Vector3i(((b.at - Vector3.ONE * b.size * 1.1) / r.cell + r._half).floor()).clampi(0, n - 1); var hi := Vector3i(((b.at + Vector3.ONE * b.size * 1.1) / r.cell + r._half).ceil()).clampi(0, n - 1)
		for y in range(lo.y, hi.y + 1):
			for x in range(lo.x, hi.x + 1):
				var p := (Vector3(x, y, z) - r._half) * r.cell; var e := b.depth(p); var j := x + n * y
				if e > d[j]:
					d[j] = e
					if e > -1.5 * r.cell: o[j] = ore(p)
	return [d, o]


## Metres inside the rock; below zero is empty.
func depth(p: Vector3) -> float:
	var d := _size - (_turn * p / _long).length(); if d < -_size * 0.36: return d
	d += 0.13 * _size * _lumps.get_noise_3dv(p); for f in _faces: d = minf(d, f.d - f.normal.dot(p))
	d += 0.035 * _size * _slabs.get_noise_3dv(p) + 0.35 * _blocks.get_noise_3dv(p) + 0.22 * _grit.get_noise_3dv(p)
	for b in _bowls:
		var gap := Vector3(p.x - b.x, p.y - b.y, p.z - b.z).length() - b.w; d = minf(d, gap)
		if gap < b.w * 0.4: d += 0.06 * b.w * exp(-pow(gap / (b.w * 0.14), 2.0))
	return d


## The same, with the great stones that lie on it.
func solid(p: Vector3) -> float:
	var d := depth(p)
	for b in boulders: if p.distance_squared_to(b.at) < b.size * b.size * 1.6: d = maxf(d, b.depth(p))
	return d


## The same as it is drawn and walked on: worked out at the corners of the rock's own grid and evened between them, which rounds off
## whatever is smaller than that. What must stand on the stone goes by this one.
var _corners := {}
func shown(p: Vector3) -> float:
	var at_ := p / CELL + Vector3.ONE * (ceilf(_size * ROOM * 2.0 / CELL) * 0.5); var lo := at_.floor(); var f := at_ - lo; var d: Array[float] = []
	for k in 8:
		var c := Vector3i(lo) + Vector3i(k & 1, k >> 1 & 1, k >> 2); if not _corners.has(c): _corners[c] = solid((Vector3(c) - Vector3.ONE * (ceilf(_size * ROOM * 2.0 / CELL) * 0.5)) * CELL)
		d.append(_corners[c])
	return lerpf(lerpf(lerpf(d[0], d[1], f.x), lerpf(d[2], d[3], f.x), f.y), lerpf(lerpf(d[4], d[5], f.x), lerpf(d[6], d[7], f.x), f.y), f.z)


## What it is made of there: a place in ORES. Ore lies in sheets where the noise crosses its middle, so a vein can be followed.
func ore(p: Vector3) -> int:
	if absf(_veins.get_noise_3dv(p)) < 0.022 + 0.045 * _rich: return 2 if 0.5 + 1.1 * _which.get_noise_3dv(p) < _copper else 1
	return 3 if _cold.get_noise_3dv(p) > 0.62 - 0.40 * _ice else 0
